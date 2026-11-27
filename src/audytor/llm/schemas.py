"""Generator płaskich schematów JSON (GBNF) bezpiecznych dla llama.cpp Q4_K_M.

Zasady wynikające z badania:
1. ZERO zagnieżdżonych `$defs` ani `anyOf` (powodują błędy alokacji w C++).
2. Wyłącznie nazwy kluczy ASCII (brak polskich znaków diakrytycznych i dryfu fleksyjnego).
3. Kolejność CoT-first: `analiza_prawna` -> `zmienne_stanu` -> `naruszenie` -> `bezpieczny_paragraf_zastepczy`.
4. Trójwartościowość kodowana płasko: enum ["tak", "nie", "brak_danych"] dla bool oraz integer (-1 = brak danych) dla liczb.
"""

from __future__ import annotations

from typing import Any

from audytor.rules.registry import RULES_REGISTRY

TRIBOOL_ENUM = ["tak", "nie", "brak_danych"]


def build_audit_schema(rule_id: str, include_redline: bool = True) -> dict[str, Any]:
    """Buduje płaski schemat GBNF dla konkretnej reguły."""
    spec = RULES_REGISTRY[rule_id]
    var_props: dict[str, Any] = {}
    for var in spec.variables:
        if var.var_type == "tribool":
            var_props[var.name] = {"type": "string", "enum": TRIBOOL_ENUM}
        else:
            var_props[var.name] = {"type": "integer"}

    props: dict[str, Any] = {
        "analiza_prawna": {"type": "string", "minLength": 40, "maxLength": 750},
        "zmienne_stanu": {
            "type": "object",
            "properties": var_props,
            "required": spec.variable_names,
            "additionalProperties": False,
        },
        "naruszenie": {"type": "string", "enum": TRIBOOL_ENUM},
    }
    req = ["analiza_prawna", "zmienne_stanu", "naruszenie"]

    if include_redline:
        props["bezpieczny_paragraf_zastepczy"] = {"type": "string", "minLength": 20, "maxLength": 550}
        req.append("bezpieczny_paragraf_zastepczy")

    return {
        "type": "object",
        "properties": props,
        "required": req,
        "additionalProperties": False,
    }


def build_router_schema(candidate_rule_ids: list[str]) -> dict[str, Any]:
    """Buduje płaski schemat GBNF dla 2. etapu routera przepisów (multi-label + NIE_DOTYCZY)."""
    match_props = {rid: {"type": "boolean"} for rid in candidate_rule_ids}
    return {
        "type": "object",
        "properties": {
            "uzasadnienie": {"type": "string", "minLength": 15, "maxLength": 350},
            "dopasowane_reguly": {
                "type": "object",
                "properties": match_props,
                "required": list(candidate_rule_ids),
                "additionalProperties": False,
            },
        },
        "required": ["uzasadnienie", "dopasowane_reguly"],
        "additionalProperties": False,
    }


def build_context_schema() -> dict[str, Any]:
    """Buduje płaski schemat GBNF do ekstrakcji globalnego kontekstu umowy (komparycja + definicje)."""
    return {
        "type": "object",
        "properties": {
            "typ_umowy": {"type": "string", "minLength": 3, "maxLength": 120},
            "strony_i_role": {"type": "string", "minLength": 5, "maxLength": 400},
            "status_msp_vs_duzy": {"type": "string", "enum": ["msp_vs_duzy", "rownorzedne", "brak_danych"]},
            "dotyczy_ai_wysokiego_ryzyka": {"type": "string", "enum": TRIBOOL_ENUM},
            "dotyczy_tresci_syntetycznych_ai": {"type": "string", "enum": TRIBOOL_ENUM},
            "kluczowe_definicje": {"type": "string", "maxLength": 450},
        },
        "required": [
            "typ_umowy",
            "strony_i_role",
            "status_msp_vs_duzy",
            "dotyczy_ai_wysokiego_ryzyka",
            "dotyczy_tresci_syntetycznych_ai",
            "kluczowe_definicje",
        ],
        "additionalProperties": False,
    }
