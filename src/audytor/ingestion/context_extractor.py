"""Ekstrakcja globalnego kontekstu umowy (komparycja, role stron, status MŚP/duży, definicje)."""

from __future__ import annotations

import re

from audytor.ingestion.models import ContractContext, ParsedContract
from audytor.llm.schemas import build_context_schema
from audytor.llm.server import LlamaServerClient

_DEF_SECTION_RE = re.compile(r"\b(definicj|słowniczek|oświadczeni[ae]\s+stron|status\s+przedsiębiorc|przedmiot\s+umowy)", re.IGNORECASE)

_DUZY_RE = re.compile(r"\bstatus(ie|em|u)?\s+dużego\s+przedsiębiorc|\bjest\s+dużym\s+przedsiębiorc|\bdużego\s+przedsiębiorcy\b", re.IGNORECASE)
_MSP_RE = re.compile(r"\b(mikro|mał(ego|ym|y)|średni(ego|m)?)\s+przedsiębiorc|\bstatus(ie|u)?\s+mśp\b|\bmśp\b", re.IGNORECASE)
_HIGH_RISK_AI_RE = re.compile(r"\bsystem(u|em|ów)?\s+ai\s+wysokiego\s+ryzyka|\bwysokiego\s+ryzyka\b.{0,40}\bai\b", re.IGNORECASE)
_DEEPFAKE_RE = re.compile(r"\bdeepfake|\btreści\s+syntetyczn|\bgenerowan(ia|e|ych)\s+obrazów.{0,30}ai", re.IGNORECASE)


def _gather_context_source(contract: ParsedContract, max_chars: int = 3200) -> str:
    parts: list[str] = []
    if contract.preamble:
        parts.append("[KOMPARYCJA / WSTĘP]\n" + contract.preamble)

    # Dodaj sekcje definicji, przedmiotu umowy oraz akapity zawierające oświadczenia o statusie dużego przedsiębiorcy / AI
    for c in contract.clauses:
        header = f"{c.label} {c.section_title}".strip()
        if (
            _DEF_SECTION_RE.search(header)
            or _DUZY_RE.search(c.text)
            or _MSP_RE.search(c.text)
            or _HIGH_RISK_AI_RE.search(c.text)
        ):
            parts.append(f"[{header}]\n{c.text}")

    joined = "\n\n".join(parts)
    return joined[:max_chars]


def extract_context_heuristic(contract: ParsedContract) -> ContractContext:
    """Szybka deterministyczna ekstrakcja kontekstu (działa bez LLM i jako bezpiecznik)."""
    full_text = contract.preamble + "\n" + "\n".join(c.text for c in contract.clauses)
    title_low = (contract.title + " " + contract.preamble[:600]).lower()

    if "umowa o pracę" in title_low or "pracodawca" in title_low and "pracownik" in title_low:
        typ = "Umowa o pracę"
    elif "powierzenia przetwarzania danych" in title_low or "dpa" in title_low:
        typ = "Umowa powierzenia przetwarzania danych (DPA / RODO)"
    elif "saas" in title_low or "oprogramowani" in title_low or "wdrożeni" in title_low or "it" in title_low:
        typ = "Umowa B2B / IT / SaaS"
    elif "licencj" in title_low:
        typ = "Umowa licencyjna / Prawa autorskie"
    else:
        typ = "Umowa B2B / cywilnoprawna"

    has_duzy = bool(_DUZY_RE.search(full_text))
    has_msp = bool(_MSP_RE.search(full_text))
    if has_duzy and has_msp:
        status_msp = "msp_vs_duzy"
    else:
        status_msp = "brak_danych"

    ai_high = "tak" if _HIGH_RISK_AI_RE.search(full_text) else "brak_danych"
    ai_synth = "tak" if _DEEPFAKE_RE.search(full_text) else "brak_danych"

    # Wyciągnij role z cudzysłowów / „zwaną dalej ...”
    roles = re.findall(r"zwan[yąe]\s+dalej\s+[„\"']([^„\"'\n]{2,45})[”\"']", contract.preamble, re.IGNORECASE)
    strony = ", ".join(dict.fromkeys(r.strip() for r in roles)) if roles else "Strony określone w komparycji"

    return ContractContext(
        typ_umowy=typ,
        strony_i_role=strony,
        status_msp_vs_duzy=status_msp,
        dotyczy_ai_wysokiego_ryzyka=ai_high,
        dotyczy_tresci_syntetycznych_ai=ai_synth,
        kluczowe_definicje="",
        preamble_excerpt=contract.preamble[:500],
    )


def extract_contract_context(
    contract: ParsedContract,
    llm: LlamaServerClient | None = None,
) -> ContractContext:
    """Łączy heurystykę z ekstrakcją przez lokalnego Bielika (płaski GBNF)."""
    heur = extract_context_heuristic(contract)
    if llm is None:
        contract.context = heur
        return heur

    ctx_source = _gather_context_source(contract)
    if not ctx_source.strip():
        contract.context = heur
        return heur

    sys_prompt = (
        "Jesteś asystentem prawnym analizującym wstęp i definicje polskiej umowy. "
        "Wyciągnij wyłącznie fakty wprost wynikające z tekstu. Jeśli fakt nie wynika wprost z tekstu, "
        "zwróć 'brak_danych' — nigdy nie zgaduj."
    )
    usr_prompt = (
        "Na podstawie poniższych fragmentów umowy (komparycja, definicje, oświadczenia) "
        "wypełnij pola kontekstu globalnego.\n\n"
        f"{ctx_source}"
    )
    try:
        parsed, _ = llm.complete_json(
            system_prompt=sys_prompt,
            user_prompt=usr_prompt,
            json_schema=build_context_schema(),
            n_predict=llm.config.max_predict_context,
        )
        # Twarde uziemienie faktów prawnych (nie pozwalamy LLM halucynować statusu MŚP/duży bez dowodu w tekście)
        status_msp = heur.status_msp_vs_duzy
        ai_high = "tak" if heur.dotyczy_ai_wysokiego_ryzyka == "tak" else parsed.get("dotyczy_ai_wysokiego_ryzyka", "brak_danych")
        ai_synth = "tak" if heur.dotyczy_tresci_syntetycznych_ai == "tak" else parsed.get("dotyczy_tresci_syntetycznych_ai", "brak_danych")

        raw_defs = str(parsed.get("kluczowe_definicje", "")).strip()
        # Ochrona przed pętlą powtórzeń małego modelu
        if len(raw_defs) > 220 and raw_defs.count(",") > 8:
            raw_defs = ", ".join(dict.fromkeys(p.strip() for p in raw_defs.split(",") if p.strip())[:8])

        ctx = ContractContext(
            typ_umowy=parsed.get("typ_umowy") or heur.typ_umowy,
            strony_i_role=parsed.get("strony_i_role") or heur.strony_i_role,
            status_msp_vs_duzy=status_msp,
            dotyczy_ai_wysokiego_ryzyka=ai_high,
            dotyczy_tresci_syntetycznych_ai=ai_synth,
            kluczowe_definicje=raw_defs,
            preamble_excerpt=contract.preamble[:500],
        )
        contract.context = ctx
        return ctx
    except Exception:
        contract.context = heur
        return heur
