"""Dwuetapowy router przepisów bez orakula rule_id (multi-label + NIE_DOTYCZY).

Etap 1: Szybki pre-filtr leksykalny/regex o wysokim recall (0 ms kosztu LLM dla paragrafów neutralnych).
Etap 2: Weryfikacja kandydatów przez lokalny model Bielik-4.5B pod płaskim schematem GBNF.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from audytor.ingestion.models import ContractClause, ContractContext
from audytor.llm.schemas import build_router_schema
from audytor.llm.server import LlamaServerClient
from audytor.rules.registry import RULES_REGISTRY


@dataclass(slots=True)
class RoutingDecision:
    clause_id: str
    lexical_candidates: list[str]
    matched_rules: list[str]
    rationale: str = ""
    latency_ms: float = 0.0

    @property
    def is_not_applicable(self) -> bool:
        return len(self.matched_rules) == 0


class RuleRouter:
    def __init__(
        self,
        llm: LlamaServerClient | None = None,
        enabled_rules: list[str] | None = None,
        use_llm_verification: bool = True,
    ) -> None:
        self.llm = llm
        self.enabled_rules = list(enabled_rules) if enabled_rules else list(RULES_REGISTRY.keys())
        self.use_llm_verification = use_llm_verification
        self._compiled_patterns: dict[str, list[re.Pattern[str]]] = {
            rid: [re.compile(pat, re.IGNORECASE | re.DOTALL) for pat in RULES_REGISTRY[rid].keyword_patterns]
            for rid in self.enabled_rules
            if rid in RULES_REGISTRY
        }

    def lexical_prefilter(self, clause: ContractClause, context: ContractContext | None = None) -> list[str]:
        """Etap 1: zwraca listę kandydackich rule_id pasujących leksykalnie (0, 1 lub wiele)."""
        search_text = f"{clause.section_title}\n{clause.text}"
        candidates: list[str] = []
        for rid, patterns in self._compiled_patterns.items():
            if any(p.search(search_text) for p in patterns):
                candidates.append(rid)

        # Wzbogacenie kontekstem globalnym: jeśli umowa dotyczy AI wysokiego ryzyka, a klauzula mówi o logach
        if (
            context
            and context.dotyczy_ai_wysokiego_ryzyka == "tak"
            and "AI_ACT_B2B_LOGI" in self._compiled_patterns
            and "AI_ACT_B2B_LOGI" not in candidates
            and re.search(r"\blog(i|ów|ach|owania)\b", search_text, re.IGNORECASE)
        ):
            candidates.append("AI_ACT_B2B_LOGI")

        return candidates

    def route(self, clause: ContractClause, context: ContractContext) -> RoutingDecision:
        candidates = self.lexical_prefilter(clause, context)
        if not candidates:
            return RoutingDecision(
                clause_id=clause.clause_id,
                lexical_candidates=[],
                matched_rules=[],
                rationale="Brak sygnałów leksykalnych dla skodyfikowanych reguł (NIE_DOTYCZY).",
                latency_ms=0.0,
            )

        if not self.use_llm_verification or self.llm is None:
            return RoutingDecision(
                clause_id=clause.clause_id,
                lexical_candidates=candidates,
                matched_rules=candidates,
                rationale="Dopasowanie na podstawie pre-filtra leksykalnego.",
                latency_ms=0.0,
            )

        rules_desc = "\n".join(
            f"- {rid}: {RULES_REGISTRY[rid].name} ({RULES_REGISTRY[rid].legal_basis})"
            for rid in candidates
        )
        sys_prompt = (
            "Jesteś klasyfikatorem przepisów prawa polskiego i EU AI Act dla kancelarii prawnej. "
            "Wskaż, KTÓRE z poniższych reguł tematycznie dotyczą badanego paragrafu — ustaw true ZAWSZE, "
            "gdy paragraf reguluje daną kwestię (np. termin zgłoszenia naruszenia RODO, wypowiedzenie licencji, "
            "karę umowną, odpowiedzialność za szkodę, termin zapłaty faktury), NIEZALEŻNIE od tego, czy zapis jest legalny, czy nielegalny. "
            "Ustaw false wyłącznie wtedy, gdy paragraf dotyczy zupełnie innego tematu (np. poufność, siła wyższa, sąd właściwy)."
        )
        usr_prompt = (
            f"KONTEKST UMOWY:\n{context.to_prompt_block()}\n\n"
            f"KANDYDACKIE REGUŁY DO SPRAWDZENIA:\n{rules_desc}\n\n"
            f"BADANY PARAGRAF ({clause.display_header()}):\n{clause.text}"
        )
        schema = build_router_schema(candidates)
        try:
            parsed, elapsed_ms = self.llm.complete_json(
                system_prompt=sys_prompt,
                user_prompt=usr_prompt,
                json_schema=schema,
                n_predict=self.llm.config.max_predict_router,
            )
            match_map = parsed.get("dopasowane_reguly", {})
            matched = [rid for rid in candidates if bool(match_map.get(rid, False))]

            # Bezpiecznik recallu dla reguł z jednoznacznym wzorcem ustawowym + liczbą (nie pozwalamy routerowi 4.5B pominąć RODO 72h)
            if (
                "RODO_33_ZGLOSZENIE_72H" in candidates
                and "RODO_33_ZGLOSZENIE_72H" not in matched
                and re.search(r"naruszeni[aeu]\s+ochrony\s+danych", clause.text, re.IGNORECASE)
                and re.search(r"\b\d+\s*(godzin|godz\.|h|dni)\b", clause.text, re.IGNORECASE)
            ):
                matched.append("RODO_33_ZGLOSZENIE_72H")

            return RoutingDecision(
                clause_id=clause.clause_id,
                lexical_candidates=candidates,
                matched_rules=matched,
                rationale=str(parsed.get("uzasadnienie", "")),
                latency_ms=elapsed_ms,
            )
        except Exception as exc:
            # Bezpieczny fallback do kandydatów leksykalnych (lepiej sprawdzić niż pominąć ryzyko)
            return RoutingDecision(
                clause_id=clause.clause_id,
                lexical_candidates=candidates,
                matched_rules=candidates,
                rationale=f"Fallback do pre-filtra leksykalnego po błędzie routera LLM: {exc}",
                latency_ms=0.0,
            )
