"""Testy płaskich schematów GBNF (zero $defs, ASCII-only) oraz detektora furtek Verify-the-Redline."""

import json

from audytor.audit.redline_verifier import check_redline_lexical, verify_redline
from audytor.ingestion.models import ContractContext
from audytor.llm.schemas import build_audit_schema, build_context_schema, build_router_schema
from audytor.rules.registry import RULES_REGISTRY


def _assert_flat_ascii_schema(schema: dict) -> None:
    dumped = json.dumps(schema)
    assert "$defs" not in dumped
    assert "$ref" not in dumped
    assert "anyOf" not in dumped
    assert "oneOf" not in dumped
    for key in schema.get("properties", {}):
        assert key.isascii(), f"Non-ASCII key: {key}"


def test_all_rule_schemas_are_flat_and_cot_first():
    for rid in RULES_REGISTRY:
        s = build_audit_schema(rid, include_redline=True)
        _assert_flat_ascii_schema(s)
        keys = list(s["properties"].keys())
        assert keys == [
            "analiza_prawna",
            "zmienne_stanu",
            "naruszenie",
            "bezpieczny_paragraf_zastepczy",
        ]
        for vkey in s["properties"]["zmienne_stanu"]["properties"]:
            assert vkey.isascii()


def test_router_and_context_schemas_flat():
    _assert_flat_ascii_schema(build_router_schema(["KC_483_KARA", "AI_ACT_B2B_LOGI"]))
    _assert_flat_ascii_schema(build_context_schema())


def test_redline_loophole_detector_catches_ius_cogens_tricks():
    ok, reason = check_redline_lexical(
        "Dostawca ponosi odpowiedzialność za logi, chyba że strony postanowią inaczej na piśmie.",
        "Wyłączają odpowiedzialność za logi.",
        "AI_ACT_B2B_LOGI",
    )
    assert not ok
    assert "loophole" in reason

    ok2, reason2 = check_redline_lexical(
        "Naruszenie danych zgłasza się w terminie nie krótszym niż 72 godziny od zdarzenia.",
        "Zgłoszenie w 96h.",
        "RODO_33_ZGLOSZENIE_72H",
    )
    assert not ok2

    ver = verify_redline(
        rule_id="AI_ACT_B2B_LOGI",
        original_clause="Dostawca wyłącza odpowiedzialność za logi.",
        candidate_redline="Dostawca prowadzi logi, chyba że uzyska zgodę organów nadzoru na ich wyłączenie.",
        context=ContractContext(),
        llm=None,
    )
    assert ver.status == "ODRZUCONA_FALLBACK_WZORZEC"
    assert "art. 12" in ver.proposed_text
