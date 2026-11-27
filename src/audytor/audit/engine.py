"""Główny silnik audytu całych umów (End-to-End Neuro-Symbolic Pipeline)."""

from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Any, Callable

from audytor.audit.redline_verifier import verify_redline
from audytor.ingestion.context_extractor import extract_contract_context
from audytor.ingestion.models import ContractClause, ContractContext, ParsedContract
from audytor.ingestion.segmenter import ingest_contract
from audytor.llm.schemas import build_audit_schema
from audytor.llm.server import LlamaServerClient
from audytor.reporting.models import (
    AuditSummary,
    ClauseFinding,
    ContractAuditReport,
    RedlineVerification,
)
from audytor.rules.compiler import AuditStatus, parse_tribool, weryfikuj_przepis_3val
from audytor.rules.registry import RULES_REGISTRY
from audytor.rules.router import RuleRouter

_SEVERITY_ORDER = {"KRYTYCZNE": 0, "WYSOKIE": 1, "SREDNIE": 2}
_STATUS_ORDER = {
    AuditStatus.NARUSZENIE: 0,
    AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW: 1,
    AuditStatus.ZGODNE: 2,
    AuditStatus.NIE_DOTYCZY: 3,
}

_AUDIT_SYSTEM_PROMPT = (
    "Jesteś Neuro-Symbolicznym Audytorem Legal AI (prawo polskie i EU AI Act) wspierającym kancelarię prawną. "
    "Przeanalizuj paragraf w kontekście całej umowy względem podanego przepisu i zwróć WYŁĄCZNIE czysty obiekt JSON.\n"
    "ZASADY KRYTYCZNE:\n"
    "1. W polu `analiza_prawna` rozpisz podmiot, czynność oraz sprawdź uważnie PODWÓJNE NEGACJE i wyjątki "
    "(np. 'nie ma zastosowania', 'nie wyłącza', 'wyłącznie po uzyskaniu zgody', 'świadczenie niepieniężne'). "
    "Jeśli klauzula ZACHOWUJE ustawowy wymóg lub NIE WYŁĄCZA odpowiedzialności, to NIE JEST naruszeniem.\n"
    "2. NIE ZGADUJ BRAKUJĄCYCH FAKTÓW: jeśli z tekstu paragrafu ani z kontekstu umowy nie wynika konkretna dana "
    "(np. staż pracy pracownika albo status MŚP vs duży przedsiębiorca), wpisz 'brak_danych' dla zmiennych tak/nie "
    "lub -1 dla liczb całkowitych.\n"
    "3. W polu `bezpieczny_paragraf_zastepczy` zaproponuj pełny, legalny zapis bez bezprawnych furtek "
    "(NIE dopisuj 'chyba że strony postanowią inaczej' przy przepisach bezwzględnie obowiązujących)."
)


_XREF_SECTION_RE = re.compile(r"§\s*(\d+[a-z]?)(?:\s*ust\.\s*(\d+))?", re.IGNORECASE)
_XREF_UST_RE = re.compile(r"\bust\.\s*(\d+)", re.IGNORECASE)
_POLA_ENUM_RE = re.compile(
    r"(utrwalani|zwielokrotniani|wprowadzani[ae]\s+do\s+obrotu|rozpowszechniani|publiczn(e|ego)\s+udostępniani|tłumaczeni|przystosowywani)",
    re.IGNORECASE,
)


def _extract_section_num(label: str) -> str:
    m = re.match(r"^(§\s*\d+[a-z]?)", label.strip(), re.IGNORECASE)
    return re.sub(r"\s+", " ", m.group(1)) if m else ""


def _resolve_cross_references(
    clause: ContractClause,
    all_clauses: list[ContractClause],
    rule_id: str,
    max_chars: int = 1100,
) -> tuple[str, bool]:
    """Wyszukuje przywołane w klauzuli ustępy/paragrafy (np. 'wskazanych w ust. 4 i ust. 5', '§ 4 ust. 1').

    Zwraca (tekst_kontekstu_odwolan, czy_w_sekcji_sa_pola_eksploatacji).
    """
    cur_sec = _extract_section_num(clause.label)
    snippets: list[str] = []
    seen_ids: set[str] = {clause.clause_id}
    has_section_pola = bool(_POLA_ENUM_RE.search(clause.text))

    # 1. Jawne odwołania do innego § (np. "§ 4 ust. 1")
    for sec_num, ust_num in _XREF_SECTION_RE.findall(clause.text):
        target_sec = f"§ {sec_num}".lower()
        for other in all_clauses:
            if other.clause_id in seen_ids:
                continue
            ol = other.label.lower()
            if ol.startswith(target_sec) and (not ust_num or f"ust. {ust_num}" in ol):
                seen_ids.add(other.clause_id)
                snippets.append(f"[{other.label}] {other.text[:350]}")
                if _POLA_ENUM_RE.search(other.text):
                    has_section_pola = True
                break

    # 2. Odwołania wewnątrz tego samego paragrafu (np. "w ust. 4 i ust. 5" lub "w niniejszym paragrafie")
    ust_refs = _XREF_UST_RE.findall(clause.text)
    same_sec_ref = bool(re.search(r"niniejsz(ym|ego)\s+paragraf", clause.text, re.IGNORECASE))
    if cur_sec and (ust_refs or same_sec_ref or rule_id == "PA_53_POLA_EKSPLOATACJI"):
        for other in all_clauses:
            if other.clause_id in seen_ids:
                continue
            if _extract_section_num(other.label).lower() != cur_sec.lower():
                continue
            is_referenced_ust = any(f"ust. {u}" in other.label.lower() for u in ust_refs)
            has_pola = bool(_POLA_ENUM_RE.search(other.text))
            if has_pola:
                has_section_pola = True
            if is_referenced_ust or (rule_id == "PA_53_POLA_EKSPLOATACJI" and has_pola):
                seen_ids.add(other.clause_id)
                snippets.append(f"[{other.label}] {other.text[:400]}")

    joined = "\n".join(snippets)[:max_chars]
    return joined, has_section_pola


def _ground_variables_with_context(
    rule_id: str,
    z_vars: dict[str, Any],
    clause_text: str,
    context: ContractContext,
    section_has_pola_eksploatacji: bool = False,
) -> dict[str, Any]:
    """Deterministyczne uziemienie zmiennych z kontekstu globalnego i jawnych liczb w klauzuli.

    Zapobiega gubieniu przez 4.5B model oczywistych liczb (np. 90 dni, 24 h), statusu MŚP z komparycji
    oraz myleniu klauzul technicznych/odwołań z naruszeniami.
    """
    grounded = dict(z_vars) if isinstance(z_vars, dict) else {}
    low = clause_text.lower()

    if rule_id == "KC_483_KARA":
        is_procedural_penalty = bool(
            re.search(
                r"(potrącan\w*\s+.*z\s+wynagrodzenia|obowiązują\s+niezależnie|odszkodowani[ae]\s+uzupełniając|łączna\s+wysokość\s+kar|suma\s+kar\s+umownych|limit\s+kar)",
                low,
            )
        )
        explicit_monetary_delay = bool(
            re.search(
                r"(opóźnieni\w*|zwłok\w*|nieterminow\w*|uchybieni\w*).{0,45}(zapłat|płatnoś|uiszczeni|regulowani|faktur|czynsz|rat)",
                low,
            )
        )
        if is_procedural_penalty and not explicit_monetary_delay:
            grounded["dotyczy_platnosci_pienieznej"] = "nie"

    elif rule_id == "PA_53_POLA_EKSPLOATACJI":
        explicit_defective_catchall = bool(
            re.search(r"bez\s+konieczności\s+ich\s+(odrębnego\s+)?wyliczania", low)
        )
        if section_has_pola_eksploatacji and not explicit_defective_catchall:
            grounded["wymieniono_pola_eksploatacji"] = "tak"

    elif rule_id == "TERMINY_ZAPLATY_B2B_60_DNI":
        if context.status_msp_vs_duzy == "msp_vs_duzy":
            grounded["wierzyciel_msp_dluznik_duzy"] = "tak"
        elif context.status_msp_vs_duzy == "brak_danych" and not re.search(r"\b(mśp|duż(y|ego|ym)\s+przedsiębiorc)", low):
            grounded["wierzyciel_msp_dluznik_duzy"] = "brak_danych"
        if grounded.get("termin_zaplaty_dni", -1) in (None, -1):
            m = re.search(r"\b(\d{1,3})\s*dni\b", low)
            if m:
                grounded["termin_zaplaty_dni"] = int(m.group(1))

    elif rule_id == "RODO_33_ZGLOSZENIE_72H":
        if grounded.get("limit_czasu_zgloszenia_godziny", -1) in (None, -1):
            m_h = re.search(r"\b(\d{1,3})\s*(godzin|godz\.|h)\b", low)
            if m_h:
                grounded["limit_czasu_zgloszenia_godziny"] = int(m_h.group(1))
            else:
                m_d = re.search(r"\b(\d{1,2})\s*dni\b", low)
                if m_d:
                    grounded["limit_czasu_zgloszenia_godziny"] = int(m_d.group(1)) * 24

    elif rule_id == "KP_36_WYPOWIEDZENIE":
        if grounded.get("okres_wypowiedzenia_tygodnie", -1) in (None, -1):
            m_w = re.search(r"\b(\d{1,2})\s*-?\s*tygodni", low)
            if m_w:
                grounded["okres_wypowiedzenia_tygodnie"] = int(m_w.group(1))

    elif rule_id == "TERMINY_ZAKAZ_CESJI_MSP":
        if context.status_msp_vs_duzy == "msp_vs_duzy":
            grounded["wierzyciel_msp_dluznik_duzy"] = "tak"
        elif context.status_msp_vs_duzy == "brak_danych" and not re.search(r"\b(mśp|duż(y|ego|ym)\s+przedsiębiorc)", low):
            grounded["wierzyciel_msp_dluznik_duzy"] = "brak_danych"

    elif rule_id == "AI_ACT_B2B_LOGI":
        if context.dotyczy_ai_wysokiego_ryzyka == "tak" and grounded.get("system_ai_wysokiego_ryzyka") == "brak_danych":
            grounded["system_ai_wysokiego_ryzyka"] = "tak"

    elif rule_id == "KC_473_WINY_UMYSLNEJ":
        # Uziemienie jednoznacznych konstrukcji językowych (ochrona przed odwracaniem podwójnych negacji przez 4.5B)
        if re.search(
            r"(nie\s+znajduje\s+zastosowania|nie\s+ma\s+zastosowania|nie\s+dotyczy|nie\s+wyłącza|nie\s+uchyla).{0,60}(win[ayęą]\s+umyśln|umyślni[ea])",
            low,
        ):
            grounded["obejmuje_wine_umyslna"] = "nie"
        elif re.search(
            r"(nie\s+ponosi\s+(żadnej\s+)?odpowiedzialnoś|wyłącza.{0,40}odpowiedzialnoś|znosi.{0,40}odpowiedzialnoś).{0,90}(nawet\s+jeżeli.{0,30}umyśln|również.{0,30}umyśln|w\s+tym.{0,30}umyśln|bez\s+względu\s+na\s+stopień\s+win)",
            low,
        ):
            grounded["wylaczenie_odpowiedzialnosci_za_szkode"] = "tak"
            grounded["obejmuje_wine_umyslna"] = "tak"

    return grounded


class ContractAuditor:
    def __init__(
        self,
        llm: LlamaServerClient,
        enabled_rules: list[str] | None = None,
        use_llm_router: bool = True,
        verify_redlines: bool = True,
        progress_callback: Callable[[str], None] | None = None,
    ) -> None:
        self.llm = llm
        self.router = RuleRouter(
            llm=llm,
            enabled_rules=enabled_rules,
            use_llm_verification=use_llm_router,
        )
        self.verify_redlines = verify_redlines
        self.progress_callback = progress_callback

    def _log(self, msg: str) -> None:
        if self.progress_callback:
            self.progress_callback(msg)

    def audit_clause_rule(
        self,
        clause: ContractClause,
        rule_id: str,
        context: ContractContext,
        all_clauses: list[ContractClause] | None = None,
    ) -> ClauseFinding:
        spec = RULES_REGISTRY[rule_id]
        xref_text, has_section_pola = _resolve_cross_references(clause, all_clauses or [], rule_id)
        xref_block = (
            f"\nPOWIĄZANE POSTANOWIENIA Z UMOWY (ODWOŁANIA KRZYŻOWE):\n{xref_text}\n"
            if xref_text
            else ""
        )
        usr_prompt = (
            f"KONTEKST GLOBALNY UMOWY:\n{context.to_prompt_block()}\n"
            f"{xref_block}\n"
            f"ID reguły: {rule_id}\n"
            f"Wymagane zmienne stanu: {spec.format_variable_prompt()}\n"
            f"Przepis: {spec.statute_summary}\n"
            f"Badany paragraf ({clause.display_header()}):\n{clause.text}"
        )

        try:
            parsed, elapsed_ms = self.llm.complete_json(
                system_prompt=_AUDIT_SYSTEM_PROMPT,
                user_prompt=usr_prompt,
                json_schema=build_audit_schema(rule_id, include_redline=True),
                n_predict=self.llm.config.max_predict_audit,
            )
        except Exception as exc:
            return ClauseFinding(
                clause_id=clause.clause_id,
                clause_label=clause.display_header(),
                section_title=clause.section_title,
                clause_text=clause.text,
                docx_paragraph_indices=clause.docx_paragraph_indices,
                page_number=clause.page_number,
                rule_id=rule_id,
                rule_name=spec.name,
                legal_basis=spec.legal_basis,
                domain=spec.domain,
                severity=spec.severity,
                status=AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW,
                compiler_status=AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW,
                model_verdict="brak_danych",
                eval_mode=spec.eval_mode,
                neuro_symbolic_consistent=False,
                neuro_symbolic_note=f"Błąd parsowania odpowiedzi LLM ({exc}) — przekazano paragraf do ręcznej weryfikacji prawnika.",
                analiza_prawna="Nie udało się automatycznie sparsować pełnej odpowiedzi JSON dla tego paragrafu.",
                control_questions=[
                    "Prosimy o ręczną weryfikację paragrafu pod kątem zgodności z " + spec.legal_basis + "."
                ],
                redline=RedlineVerification(status="NIE_WYMAGANA"),
                latency_ms=0.0,
            )

        raw_vars = parsed.get("zmienne_stanu", {})
        z_vars = _ground_variables_with_context(
            rule_id,
            raw_vars,
            clause.text,
            context,
            section_has_pola_eksploatacji=has_section_pola,
        )
        analiza = str(parsed.get("analiza_prawna", "")).strip()
        model_raw = str(parsed.get("naruszenie", "brak_danych"))
        model_bool = parse_tribool(model_raw)
        raw_redline = str(parsed.get("bezpieczny_paragraf_zastepczy", "")).strip()

        # Deterministyczny kompilator 3-wartościowy
        comp = weryfikuj_przepis_3val(rule_id, z_vars)

        # Routing hybrydowy:
        # - NUMERIC: kompilator 3-wartościowy ma pierwszeństwo (98-100% trafności)
        # - LOGIC: jeśli zmienna została deterministycznie uziemiona (odwołanie krzyżowe / klauzula techniczna / jednoznaczna negacja) -> kompilator ma pierwszeństwo;
        #   jeśli kompilator wykrył brak faktów -> zasadniczo zachowujemy WYMAGA_UZUPELNIENIA_FAKTOW (bez fałszywych alarmów!),
        #   z wyjątkiem ewidentnego naruszenia bez odesłań w PA_53;
        #   w przeciwnym razie przy rozbieżności decyduje CoT z uwagą dla prawnika.
        final_status = comp.status
        ns_consistent = True
        ns_note = ""
        questions = list(comp.control_questions)
        was_grounded = z_vars != raw_vars

        if comp.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW and spec.eval_mode == "LOGIC" and model_bool is True:
            explicit_pa53_defect = (
                rule_id == "PA_53_POLA_EKSPLOATACJI"
                and not xref_text
                and bool(re.search(r"wszelkich\s+znanych\s+polach|bez\s+konieczności\s+ich\s+.*wyliczania", clause.text, re.IGNORECASE))
            )
            if explicit_pa53_defect:
                final_status = AuditStatus.NARUSZENIE
                ns_consistent = False
                ns_note = (
                    "Klauzula posługuje się wadliwym ogólnikiem bez wyliczenia pól eksploatacji i bez odesłań — "
                    "oznaczono jako NARUSZENIE z pytaniem kontrolnym."
                )
        elif comp.status != AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW and model_bool is not None:
            comp_bool = comp.status == AuditStatus.NARUSZENIE
            ns_consistent = comp_bool == model_bool
            if not ns_consistent:
                if spec.eval_mode == "LOGIC" and not was_grounded:
                    final_status = AuditStatus.NARUSZENIE if model_bool else AuditStatus.ZGODNE
                    ns_note = (
                        f"Rozbieżność neuro-symboliczna (reguła logiczna): kompilator={comp.status.value}, "
                        f"analiza CoT={'NARUSZENIE' if model_bool else 'ZGODNE'}. Przyjęto wynik CoT — zalecana uwaga prawnika."
                    )
                    questions.append(
                        "Wykryto rozbieżność między ekstrakcją zmiennych a analizą językową (możliwa podwójna negacja) — prosimy o weryfikację zapisu."
                    )
                else:
                    ns_note = (
                        f"Rozbieżność neuro-symboliczna: przyjęto deterministyczny wynik kompilatora "
                        f"({comp.status.value}) zamiast werdyktu modelu ({'NARUSZENIE' if model_bool else 'ZGODNE'})."
                    )

        # Pętla Verify-the-Redline wyłącznie dla wykrytych naruszeń
        redline_ver = RedlineVerification(status="NIE_WYMAGANA")
        if final_status == AuditStatus.NARUSZENIE:
            if self.verify_redlines:
                redline_ver = verify_redline(
                    rule_id=rule_id,
                    original_clause=clause.text,
                    candidate_redline=raw_redline,
                    context=context,
                    llm=self.llm,
                )
            else:
                redline_ver = RedlineVerification(
                    status="ZWERYFIKOWANA_LLM",
                    proposed_text=raw_redline,
                    raw_llm_redline=raw_redline,
                    reaudit_compiler_status="DISABLED",
                )

        return ClauseFinding(
            clause_id=clause.clause_id,
            clause_label=clause.display_header(),
            section_title=clause.section_title,
            clause_text=clause.text,
            docx_paragraph_indices=clause.docx_paragraph_indices,
            page_number=clause.page_number,
            rule_id=rule_id,
            rule_name=spec.name,
            legal_basis=spec.legal_basis,
            domain=spec.domain,
            severity=spec.severity,
            status=final_status,
            compiler_status=comp.status,
            model_verdict=model_raw,
            eval_mode=spec.eval_mode,
            neuro_symbolic_consistent=ns_consistent,
            neuro_symbolic_note=ns_note,
            analiza_prawna=analiza,
            zmienne_stanu=z_vars,
            missing_variables=comp.missing_variables,
            control_questions=questions,
            redline=redline_ver,
            latency_ms=round(elapsed_ms + redline_ver.latency_ms, 1),
        )

    def audit_contract(self, contract: ParsedContract) -> ContractAuditReport:
        t0 = time.perf_counter()
        self._log(f"Ekstrakcja kontekstu globalnego umowy: {contract.title} ({len(contract.clauses)} jednostek)...")
        context = extract_contract_context(contract, llm=self.llm)

        findings: list[ClauseFinding] = []
        not_applicable = 0

        for idx, clause in enumerate(contract.clauses, 1):
            routing = self.router.route(clause, context)
            if routing.is_not_applicable:
                not_applicable += 1
                continue

            self._log(
                f"[{idx}/{len(contract.clauses)}] {clause.label} -> reguły: {', '.join(routing.matched_rules)}"
            )
            for rid in routing.matched_rules:
                finding = self.audit_clause_rule(clause, rid, context, all_clauses=contract.clauses)
                findings.append(finding)

        # Sortowanie: najpierw NARUSZENIA wg wagi, potem DO WERYFIKACJI, potem ZGODNE
        findings.sort(
            key=lambda f: (
                _STATUS_ORDER.get(f.status, 9),
                _SEVERITY_ORDER.get(f.severity, 9),
                f.clause_id,
            )
        )

        wall_s = round(time.perf_counter() - t0, 2)
        summary = AuditSummary(
            total_clauses=len(contract.clauses),
            not_applicable_clauses=not_applicable,
            audited_rule_checks=len(findings),
            violations=sum(1 for f in findings if f.status == AuditStatus.NARUSZENIE),
            needs_verification=sum(1 for f in findings if f.status == AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW),
            compliant=sum(1 for f in findings if f.status == AuditStatus.ZGODNE),
            redlines_verified_llm=sum(1 for f in findings if f.redline.status == "ZWERYFIKOWANA_LLM"),
            redlines_fallback_template=sum(
                1 for f in findings if f.redline.status == "ODRZUCONA_FALLBACK_WZORZEC"
            ),
            total_wall_s=wall_s,
        )

        return ContractAuditReport(
            source_path=contract.source_path,
            source_format=contract.source_format,
            contract_title=contract.title,
            context=context,
            summary=summary,
            findings=findings,
        )

    def audit_file(self, path: str | Path) -> ContractAuditReport:
        contract = ingest_contract(path)
        return self.audit_contract(contract)
