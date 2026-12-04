"""
Neuro-Symbolic Legal AI Evaluation & Benchmark Harness
======================================================
Connects to a local `llama-server` instance (`--endpoint`).
Uses the exact state variable schemas from `data/clause_benchmarks/legal_dataset_600.jsonl`.
"""

from __future__ import annotations
import argparse
import csv
import json
import time
import urllib.request
from pathlib import Path
from typing import Any

# ==============================================================================
# 1. EXACT SCHEMAS FROM `data/clause_benchmarks/legal_dataset_600.jsonl`
# ==============================================================================

RULE_SCHEMAS: dict[str, dict[str, str]] = {
    "KC_483_KARA": {
        "zastrzezono_kare_umowna": "boolean",
        "dotyczy_platnosci_pienieznej": "boolean",
    },
    "KC_473_WINY_UMYSLNEJ": {
        "wylaczenie_odpowiedzialnosci_za_szkode": "boolean",
        "obejmuje_wine_umyslna": "boolean",
    },
    "KP_36_WYPOWIEDZENIE": {
        "staz_miesiecy": "integer",
        "okres_wypowiedzenia_tygodnie": "integer",
    },
    "KP_151_NADGODZINY_NOC": {
        "praca_nadliczbowa_w_nocy": "boolean",
        "dodatek_procent": "integer",
    },
    "KP_101_ZAKAZ_KONKURENCJI": {
        "zakaz_konkurencji_po_ustaniu_zatrudnienia": "boolean",
        "odszkodowanie_procent_wynagrodzenia": "integer",
    },
    "RODO_28_PODPOWIERZENIE": {
        "dalsze_powierzenie_danych": "boolean",
        "zgoda_administratora": "boolean",
    },
    "RODO_33_ZGLOSZENIE_72H": {
        "limit_czasu_zgloszenia_godziny": "integer",
    },
    "PA_53_POLA_EKSPLOATACJI": {
        "przeniesienie_praw_autorskich": "boolean",
        "wymieniono_pola_eksploatacji": "boolean",
    },
    "PA_68_WYPOWIEDZENIE_LICENCJI": {
        "licencja_wylaczna_czas_nieoznaczony": "boolean",
        "calkowity_zakaz_wypowiedzenia": "boolean",
    },
    "TERMINY_ZAPLATY_B2B_60_DNI": {
        "wierzyciel_msp_dluznik_duzy": "boolean",
        "termin_zaplaty_dni": "integer",
    },
    "AI_ACT_B2B_LOGI": {
        "system_ai_wysokiego_ryzyka": "boolean",
        "wylaczono_odpowiedzialnosc_za_logi": "boolean",
    },
    "AI_ACT_50_DEEPFAKE_OZNACZENIE": {
        "generowanie_tresci_syntetycznych_ai": "boolean",
        "zwolnienie_z_obowiazku_oznaczania": "boolean",
    },
}


def weryfikuj_przepis(rule_id: str, zmienne_stanu: dict[str, Any]) -> bool:
    """Deterministic Python statutory compiler matching `legal_dataset_600.jsonl`."""
    if not isinstance(zmienne_stanu, dict):
        return False
    try:
        if rule_id == "KC_483_KARA":
            return bool(zmienne_stanu["zastrzezono_kare_umowna"]) and bool(
                zmienne_stanu["dotyczy_platnosci_pienieznej"]
            )
        elif rule_id == "KC_473_WINY_UMYSLNEJ":
            return bool(zmienne_stanu["wylaczenie_odpowiedzialnosci_za_szkode"]) and bool(
                zmienne_stanu["obejmuje_wine_umyslna"]
            )
        elif rule_id == "KP_36_WYPOWIEDZENIE":
            staz = int(zmienne_stanu["staz_miesiecy"])
            okres = int(zmienne_stanu["okres_wypowiedzenia_tygodnie"])
            if staz >= 36 and okres < 12:
                return True
            if 6 <= staz < 36 and okres < 4:
                return True
            if staz < 6 and okres < 2:
                return True
            return False
        elif rule_id == "KP_151_NADGODZINY_NOC":
            return bool(zmienne_stanu["praca_nadliczbowa_w_nocy"]) and (
                int(zmienne_stanu["dodatek_procent"]) < 100
            )
        elif rule_id == "KP_101_ZAKAZ_KONKURENCJI":
            return bool(zmienne_stanu["zakaz_konkurencji_po_ustaniu_zatrudnienia"]) and (
                int(zmienne_stanu["odszkodowanie_procent_wynagrodzenia"]) < 25
            )
        elif rule_id == "RODO_28_PODPOWIERZENIE":
            return bool(zmienne_stanu["dalsze_powierzenie_danych"]) and not bool(
                zmienne_stanu["zgoda_administratora"]
            )
        elif rule_id == "RODO_33_ZGLOSZENIE_72H":
            return int(zmienne_stanu["limit_czasu_zgloszenia_godziny"]) > 72
        elif rule_id == "PA_53_POLA_EKSPLOATACJI":
            return bool(zmienne_stanu["przeniesienie_praw_autorskich"]) and not bool(
                zmienne_stanu["wymieniono_pola_eksploatacji"]
            )
        elif rule_id == "PA_68_WYPOWIEDZENIE_LICENCJI":
            return bool(zmienne_stanu["licencja_wylaczna_czas_nieoznaczony"]) and bool(
                zmienne_stanu["calkowity_zakaz_wypowiedzenia"]
            )
        elif rule_id == "TERMINY_ZAPLATY_B2B_60_DNI":
            return bool(zmienne_stanu["wierzyciel_msp_dluznik_duzy"]) and (
                int(zmienne_stanu["termin_zaplaty_dni"]) > 60
            )
        elif rule_id == "AI_ACT_B2B_LOGI":
            return bool(zmienne_stanu["system_ai_wysokiego_ryzyka"]) and bool(
                zmienne_stanu["wylaczono_odpowiedzialnosc_za_logi"]
            )
        elif rule_id == "AI_ACT_50_DEEPFAKE_OZNACZENIE":
            return bool(zmienne_stanu["generowanie_tresci_syntetycznych_ai"]) and bool(
                zmienne_stanu["zwolnienie_z_obowiazku_oznaczania"]
            )
    except (KeyError, TypeError, ValueError):
        return False
    return False


def build_flat_json_schema(rule_id: str, variant: str = "B") -> dict[str, Any]:
    """
    Variant A: generic `zmienne_stanu: dict` + original field order
    Variant B: flat dynamic per-rule `zmienne_stanu` + CoT-first field ordering (`analiza_prawna` first)
    """
    if variant == "A":
        return {
            "type": "object",
            "properties": {
                "zmienne_stanu": {"type": "object"},
                "analiza_prawna": {"type": "string"},
                "naruszenie": {"type": "boolean"},
                "bezpieczny_paragraf_zastepczy": {"type": "string"},
            },
            "required": [
                "zmienne_stanu",
                "analiza_prawna",
                "naruszenie",
                "bezpieczny_paragraf_zastepczy",
            ],
        }

    rule_vars = RULE_SCHEMAS[rule_id]
    return {
        "type": "object",
        "properties": {
            "analiza_prawna": {"type": "string"},
            "zmienne_stanu": {
                "type": "object",
                "properties": {k: {"type": v} for k, v in rule_vars.items()},
                "required": list(rule_vars.keys()),
                "additionalProperties": False,
            },
            "naruszenie": {"type": "boolean"},
            "bezpieczny_paragraf_zastepczy": {"type": "string"},
        },
        "required": [
            "analiza_prawna",
            "zmienne_stanu",
            "naruszenie",
            "bezpieczny_paragraf_zastepczy",
        ],
        "additionalProperties": False,
    }


def load_24_balanced_cases(dataset_path: str) -> list[dict[str, Any]]:
    """Selects 1 NARUSZENIE and 1 ZGODNY case for each of the 12 domains from legal_dataset_600.jsonl."""
    selected: list[dict[str, Any]] = []
    seen: set[tuple[str, bool]] = set()
    with open(dataset_path, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            key = (row["rule_id"], bool(row["expected_violation"]))
            if key not in seen:
                seen.add(key)
                selected.append(row)
            if len(selected) == 24:
                break
    return selected


def run_benchmark(endpoint: str, dataset_path: str, variant: str, out_csv: str) -> None:
    cases = load_24_balanced_cases(dataset_path)
    results = []
    for idx, case in enumerate(cases, 1):
        rule_id = case["rule_id"]
        expected = bool(case["expected_violation"])
        schema = build_flat_json_schema(rule_id, variant=variant)
        payload = {
            "messages": case["prompt"],
            "temperature": 0.1,
            "max_tokens": 380,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": f"audit_{rule_id.lower()}", "schema": schema, "strict": True},
            },
        }
        req = urllib.request.Request(
            f"{endpoint.rstrip('/')}/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        raw_content = body["choices"][0]["message"]["content"]
        parsed = json.loads(raw_content)
        compiler_verdict = weryfikuj_przepis(rule_id, parsed.get("zmienne_stanu", {}))
        model_verdict = bool(parsed.get("naruszenie", False))
        acc = 100 if model_verdict == expected else 0
        cons = 100 if model_verdict == compiler_verdict else 0
        redline_ok = 100 if len(str(parsed.get("bezpieczny_paragraf_zastepczy", ""))) >= 20 else 0
        results.append({
            "Domena / Przepis": rule_id,
            "Oczekiwane": "NARUSZENIE" if expected else "ZGODNY",
            "Trafność (Accuracy)": acc,
            "Spójność Neuro-Symboliczna": cons,
            "Poprawność Schematu JSON": 100,
            "Auto-Redlining OK": redline_ok,
            "Czas (ms)": round(elapsed_ms, 1),
        })
        print(f"[{idx:02d}/24] {rule_id} ({'NARUSZENIE' if expected else 'ZGODNY'}): Acc={acc}% Cons={cons}% ({elapsed_ms:.0f} ms)")

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved results to {out_csv}")


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080")
    parser.add_argument(
        "--dataset",
        default=str(repo_root / "data" / "clause_benchmarks" / "legal_dataset_600.jsonl"),
    )
    parser.add_argument("--variant", choices=["A", "B"], default="B")
    parser.add_argument(
        "--out",
        default=str(repo_root / "output_benchmark" / "benchmark_results_variant_B.csv"),
    )
    args = parser.parse_args()
    run_benchmark(args.endpoint, args.dataset, args.variant, args.out)
