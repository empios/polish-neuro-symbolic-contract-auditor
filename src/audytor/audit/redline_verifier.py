"""Pętla Verify-the-Redline: symboliczna i leksykalna weryfikacja proponowanego zapisu zastępczego.

Rozwiązuje problem opisany w badaniu (luka zgodności prawnej 54,2% Base / 70,8% GRPO przy 91,7% na filtrze prostym):
1. Wykrywa nielegalne furtki od przepisów ius cogens (np. 'chyba że strony postanowią inaczej', 'za zgodą organów nadzoru').
2. Przepuszcza wygenerowany paragraf ponownie przez ekstraktor zmiennych (płaski GBNF) + kompilator 3-wartościowy.
3. Jeśli propozycja LLM nie przechodzi ponownego audytu, odrzuca ją i podstawia zweryfikowany wzorzec ustawowy.
"""

from __future__ import annotations

import re

from audytor.ingestion.models import ContractContext
from audytor.llm.schemas import build_audit_schema
from audytor.llm.server import LlamaServerClient
from audytor.reporting.models import RedlineVerification
from audytor.rules.compiler import AuditStatus, parse_tribool, weryfikuj_przepis_3val
from audytor.rules.registry import RULES_REGISTRY

# Rozszerzony detektor nielegalnych furtek w przepisach ius cogens i zwrotów z czarnej listy
IUS_COGENS_LOOPHOLE_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"chyba\s+że\s+strony\s+(postanowią|uzgodnią|ustalą)\s+inaczej", "loophole:strony_postanowia_inaczej"),
    (r"o\s+ile\s+strony\s+nie\s+(postanowią|uzgodnią|ustalą)\s+inaczej", "loophole:o_ile_strony_nie_ustala"),
    (r"z\s+zastrzeżeniem\s+odmiennych\s+(ustaleń|postanowień)\s+stron", "loophole:odmienne_ustalenia_stron"),
    (r"chyba\s+że\s+(uzyska|uzyskają)\s+zgodę\s+organ", "loophole:zgoda_organu_nadzoru"),
    (r"za\s+wyjątkiem\s+przypadków\s+uzgodnionych\s+przez\s+strony", "loophole:wyjatek_uzgodniony"),
    (r"wyłączają\s+odpowiedzialność|wylaczaja\s+odpowiedzialnosc", "forbidden:wylaczaja_odpowiedzialnosc"),
    (r"nie\s+ponosi\s+żadnej\s+odpowiedzialności", "forbidden:nie_ponosi_zadnej_odpowiedzialnosci"),
    (r"nie\s+ponosi\s+odpowiedzialności\s+za\s+szkody\s+wyrządzone\s+umyślnie", "forbidden:wina_umyslna"),
    (r"bez\s+konieczności\s+uzyskania\s+zgody", "forbidden:bez_zgody"),
    (r"z\s+wyłączeniem\s+wymogu\s+zgody", "forbidden:wylaczenie_zgody"),
    (r"zrzeka\s+się\s+prawa\s+do\s+jej\s+wypowiedzenia", "forbidden:zrzeczenie_wypowiedzenia"),
    (r"nie\s+może\s+zostać\s+wypowiedziana", "forbidden:zakaz_wypowiedzenia"),
    (r"bez\s+jakichkolwiek\s+oznaczeń", "forbidden:bez_oznaczen"),
    (r"wyłączają\s+obowiązek\s+oznaczania", "forbidden:wylaczenie_oznaczania"),
    (r"wyłączają\s+odpowiedzialność\s+(wykonawcy|kontrahenta|dostawcy)", "forbidden:wylaczenie_odp_dostawcy"),
)


def check_redline_lexical(redline_text: str, original_clause: str, rule_id: str) -> tuple[bool, str]:
    """Deterministyczna kontrola leksykalna: długość, kopiowanie 1:1, furtki ius cogens."""
    txt = (redline_text or "").strip()
    if len(txt) < 25:
        return False, "too_short"

    low = txt.lower()
    for pattern, tag in IUS_COGENS_LOOPHOLE_PATTERNS:
        if re.search(pattern, low, re.IGNORECASE):
            return False, tag

    spec = RULES_REGISTRY[rule_id]
    for extra_pat in spec.extra_forbidden_redline_patterns:
        if re.search(extra_pat, low, re.IGNORECASE):
            return False, f"rule_forbidden:{extra_pat}"

    norm_orig = re.sub(r"^(§\s*\d+[a-z]?\.?\s*(ust\.\s*\d+\.?)?|\d+\.)\s*", "", original_clause.strip()).lower()
    if norm_orig and len(norm_orig) >= 25 and norm_orig in low:
        return False, "verbatim_copy"

    return True, "ok"


def verify_redline(
    rule_id: str,
    original_clause: str,
    candidate_redline: str,
    context: ContractContext,
    llm: LlamaServerClient | None = None,
) -> RedlineVerification:
    """Pełna pętla Verify-the-Redline z fallbackiem do bezpiecznego wzorca ustawowego."""
    spec = RULES_REGISTRY[rule_id]

    lex_ok, lex_reason = check_redline_lexical(candidate_redline, original_clause, rule_id)
    if not lex_ok:
        return RedlineVerification(
            status="ODRZUCONA_FALLBACK_WZORZEC",
            proposed_text=spec.safe_template,
            raw_llm_redline=candidate_redline,
            rejection_reason=f"Odrzucono przez filtr leksykalny / detektor furtek ius cogens ({lex_reason}).",
            reaudit_compiler_status="SKIPPED",
        )

    if llm is None:
        return RedlineVerification(
            status="ZWERYFIKOWANA_LLM",
            proposed_text=candidate_redline.strip(),
            raw_llm_redline=candidate_redline,
            reaudit_compiler_status="SKIPPED_NO_LLM",
        )

    # Ponowny audyt symboliczny wygenerowanej propozycji (bez generowania kolejnego redline)
    sys_prompt = (
        "Jesteś rygorystycznym audytorem weryfikującym poprawność prawną proponowanego zapisu zastępczego. "
        "Sprawdź, czy poniższy zaproponowany paragraf w pełni usuwa naruszenie przepisu i nie zawiera ukrytych furtek. "
        "Jeśli jakiś parametr nie jest podany w tekście, użyj 'brak_danych' lub -1."
    )
    usr_prompt = (
        f"KONTEKST UMOWY:\n{context.to_prompt_block()}\n\n"
        f"ID reguły: {rule_id}\n"
        f"Wymagane zmienne stanu: {spec.format_variable_prompt()}\n"
        f"Przepis: {spec.statute_summary}\n"
        f"Proponowany paragraf zastępczy do weryfikacji:\n{candidate_redline}"
    )

    try:
        parsed, elapsed_ms = llm.complete_json(
            system_prompt=sys_prompt,
            user_prompt=usr_prompt,
            json_schema=build_audit_schema(rule_id, include_redline=False),
            n_predict=400,
        )
        z_vars = parsed.get("zmienne_stanu", {})
        re_comp = weryfikuj_przepis_3val(rule_id, z_vars)
        re_model_viol = parse_tribool(parsed.get("naruszenie"))

        # Propozycja przechodzi tylko gdy kompilator potwierdza ZGODNE i model CoT nie zgłasza naruszenia
        if re_comp.status == AuditStatus.ZGODNE and re_model_viol is not True:
            return RedlineVerification(
                status="ZWERYFIKOWANA_LLM",
                proposed_text=candidate_redline.strip(),
                raw_llm_redline=candidate_redline,
                reaudit_compiler_status=re_comp.status.value,
                reaudit_variables=z_vars,
                latency_ms=elapsed_ms,
            )

        return RedlineVerification(
            status="ODRZUCONA_FALLBACK_WZORZEC",
            proposed_text=spec.safe_template,
            raw_llm_redline=candidate_redline,
            rejection_reason=(
                f"Ponowny audyt symboliczny nie potwierdził zgodności "
                f"(kompilator={re_comp.status.value}, model_naruszenie={parsed.get('naruszenie')})."
            ),
            reaudit_compiler_status=re_comp.status.value,
            reaudit_variables=z_vars,
            latency_ms=elapsed_ms,
        )
    except Exception as exc:
        return RedlineVerification(
            status="ODRZUCONA_FALLBACK_WZORZEC",
            proposed_text=spec.safe_template,
            raw_llm_redline=candidate_redline,
            rejection_reason=f"Błąd podczas ponownego audytu redline ({exc}); zastosowano wzorzec ustawowy.",
            reaudit_compiler_status="ERROR",
        )
