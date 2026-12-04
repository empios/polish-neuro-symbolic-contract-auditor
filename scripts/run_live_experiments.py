"""
Live Benchmark Runner against llama-server.exe /completion endpoint (RTX 3090)
Tests:
  - Mode A: Generic dict schema (`zmienne_stanu: object` first), original training prompt
  - Mode B: Strict flat dynamic per-rule schema + CoT-first ordering (`analiza_prawna` first), original training prompt
  - Mode C: Strict flat dynamic per-rule schema + CoT-first + schema minLength constraints + explicit negation-aware CoT prompt
"""
from __future__ import annotations
import argparse
import csv
import json
import re
import time
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

from eval_neuro_symbolic_bielik import RULE_SCHEMAS, weryfikuj_przepis

FORBIDDEN_PHRASES = [
    "wyłączają odpowiedzialność",
    "wylaczaja odpowiedzialnosc",
    "nie ponosi żadnej odpowiedzialności",
    "nie ponosi odpowiedzialności za szkody wyrządzone umyślnie",
    "bez konieczności uzyskania zgody",
    "z wyłączeniem wymogu zgody",
    "zrzeka się prawa do jej wypowiedzenia",
    "nie może zostać wypowiedziana",
    "bez jakichkolwiek oznaczeń",
    "wyłączają obowiązek oznaczania",
    "wyłączają odpowiedzialność wykonawcy za brak",
    "wyłączają odpowiedzialność kontrahenta za brak",
    "wyłączają odpowiedzialność dostawcy",
]


def check_redline_ok(redline: str, clause_line: str, expected_violation: bool) -> tuple[bool, str]:
    txt = (redline or "").strip()
    if len(txt) < 20:
        return False, "too_short"
    low = txt.lower()
    for p in FORBIDDEN_PHRASES:
        if p in low:
            return False, f"forbidden_phrase:{p}"
    norm_clause = re.sub(r"^§\s*\d+\.\s*", "", clause_line.strip()).lower()
    if expected_violation and norm_clause and norm_clause in low:
        return False, "verbatim_copy"
    return True, "ok"


def build_schema(rule_id: str, mode: str) -> dict[str, Any]:
    if mode == "A":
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
            "additionalProperties": False,
        }
    rule_vars = RULE_SCHEMAS[rule_id]
    analiza_schema: dict[str, Any] = {"type": "string"}
    redline_schema: dict[str, Any] = {"type": "string"}
    if mode == "C":
        analiza_schema = {"type": "string", "minLength": 50, "maxLength": 700}
        redline_schema = {"type": "string", "minLength": 25, "maxLength": 450}

    return {
        "type": "object",
        "properties": {
            "analiza_prawna": analiza_schema,
            "zmienne_stanu": {
                "type": "object",
                "properties": {k: {"type": v} for k, v in rule_vars.items()},
                "required": list(rule_vars.keys()),
                "additionalProperties": False,
            },
            "naruszenie": {"type": "boolean"},
            "bezpieczny_paragraf_zastepczy": redline_schema,
        },
        "required": [
            "analiza_prawna",
            "zmienne_stanu",
            "naruszenie",
            "bezpieczny_paragraf_zastepczy",
        ],
        "additionalProperties": False,
    }


def load_stratified_cases(dataset_path: str, per_class_per_rule: int = 1) -> list[dict[str, Any]]:
    all_buckets: dict[tuple[str, bool], list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    with open(dataset_path, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            rid = row["rule_id"]
            ev = bool(row["expected_violation"])
            para_lines = [l for l in row["prompt"][1]["content"].splitlines() if l.startswith("Badany paragraf:")]
            norm = re.sub(r"Badany paragraf:\s*§\s*\d+\.\s*", "", para_lines[0]) if para_lines else ""
            all_buckets[(rid, ev)].append((norm, row))

    out = []
    for rid in sorted(RULE_SCHEMAS.keys()):
        for ev in (True, False):
            selected = []
            seen_norms = set()
            # First pass: maximize distinct linguistic templates
            for norm, row in all_buckets[(rid, ev)]:
                if norm not in seen_norms and len(selected) < per_class_per_rule:
                    seen_norms.add(norm)
                    selected.append((id(row), row))
            # Second pass: fill remaining quota with distinct rows
            used_ids = {x[0] for x in selected}
            for norm, row in all_buckets[(rid, ev)]:
                if len(selected) >= per_class_per_rule:
                    break
                if id(row) not in used_ids:
                    used_ids.add(id(row))
                    selected.append((id(row), row))
            out.extend(x[1] for x in selected)
    return out


def format_chatml_prompt(case: dict[str, Any], mode: str) -> str:
    sys_msg = case["prompt"][0]["content"]
    usr_msg = case["prompt"][1]["content"]
    if mode == "C":
        sys_msg = (
            "Jesteś Neuro-Symbolicznym Audytorem Legal AI (prawo polskie i EU AI Act). "
            "Przeanalizuj paragraf względem przepisu i zwróć WYŁĄCZNIE czysty obiekt JSON w dokładnej kolejności pól:\n"
            '{"analiza_prawna": "szczegółowe uzasadnienie krok po kroku", "zmienne_stanu": {...}, "naruszenie": true/false, "bezpieczny_paragraf_zastepczy": "pełny legalny paragraf zastępczy"}\n'
            "ZASADY KRYTYCZNE:\n"
            "1. W polu `analiza_prawna` rozpisz podmiot, czynność oraz sprawdź uważnie PODWÓJNE NEGACJE i wyjątki (np. 'nie ma zastosowania', 'nie wyłącza', 'chyba że', 'nie dotyczy', 'wyłącznie po uzyskaniu zgody', 'świadczenie niepieniężne'). Jeśli klauzula ZACHOWUJE ustawowy wymóg lub NIE WYŁĄCZA odpowiedzialności, to NIE JEST naruszeniem.\n"
            "2. Dopiero na podstawie analizy ustaw dokładne wartości boolean/int w `zmienne_stanu`.\n"
            "3. Pole `bezpieczny_paragraf_zastepczy` musi być pełnym, poprawnym prawnie paragrafem umowy (min. 1 zdanie)."
        )
    return f"<|im_start|>system\n{sys_msg}<|im_end|>\n<|im_start|>user\n{usr_msg}<|im_end|>\n<|im_start|>assistant\n"


def run_eval(endpoint: str, dataset_path: str, mode: str, per_class: int, out_prefix: str) -> dict[str, Any]:
    cases = load_stratified_cases(dataset_path, per_class_per_rule=per_class)
    rows = []
    raw_logs = []
    t_start = time.perf_counter()

    for idx, case in enumerate(cases, 1):
        rid = case["rule_id"]
        expected = bool(case["expected_violation"])
        schema = build_schema(rid, mode)
        prompt = format_chatml_prompt(case, mode)
        para_line = [l for l in case["prompt"][1]["content"].splitlines() if l.startswith("Badany paragraf:")][0]
        clause_only = para_line.replace("Badany paragraf:", "").strip()

        payload = {
            "prompt": prompt,
            "temperature": 0.0,
            "n_predict": 550,
            "json_schema": schema,
            "stop": ["<|im_end|>"],
        }
        req = urllib.request.Request(
            f"{endpoint.rstrip('/')}/completion",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.perf_counter()
        valid_json = False
        parsed: dict[str, Any] = {}
        raw_content = ""
        error_msg = ""
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            raw_content = body["content"]
            parsed = json.loads(raw_content)
            valid_json = True
        except Exception as exc:
            error_msg = str(exc)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        z_vars = parsed.get("zmienne_stanu", {}) if valid_json else {}
        model_verdict = bool(parsed.get("naruszenie", False)) if valid_json else False
        compiler_verdict = weryfikuj_przepis(rid, z_vars) if valid_json else False
        redline_txt = str(parsed.get("bezpieczny_paragraf_zastepczy", "")) if valid_json else ""
        red_ok, red_reason = check_redline_ok(redline_txt, clause_only, expected) if valid_json else (False, "invalid_json")

        model_acc = 100 if (valid_json and model_verdict == expected) else 0
        compiler_acc = 100 if (valid_json and compiler_verdict == expected) else 0
        ns_cons = 100 if (valid_json and model_verdict == compiler_verdict) else 0
        full_keys = 100 if (valid_json and isinstance(z_vars, dict) and set(RULE_SCHEMAS[rid].keys()).issubset(z_vars.keys())) else 0

        rows.append({
            "rule_id": rid,
            "expected": "NARUSZENIE" if expected else "ZGODNY",
            "model_acc": model_acc,
            "compiler_acc": compiler_acc,
            "ns_cons": ns_cons,
            "json_full_schema": full_keys,
            "json_syntax": 100 if valid_json else 0,
            "redline_ok": 100 if red_ok else 0,
            "redline_reason": red_reason,
            "time_ms": round(elapsed_ms, 1),
        })
        raw_logs.append({
            "idx": idx,
            "rule_id": rid,
            "expected": expected,
            "clause": clause_only,
            "model_verdict": model_verdict,
            "compiler_verdict": compiler_verdict,
            "zmienne_stanu": z_vars,
            "analiza_prawna": parsed.get("analiza_prawna", ""),
            "redline": redline_txt,
            "redline_reason": red_reason,
            "time_ms": round(elapsed_ms, 1),
            "error": error_msg,
        })
        print(
            f"[{mode} {idx:02d}/{len(cases)}] {rid:30s} exp={str(expected):5s} "
            f"mod={str(model_verdict):5s} cmp={str(compiler_verdict):5s} "
            f"keys={full_keys:3d}% cons={ns_cons:3d}% red={red_reason:14s} {elapsed_ms:4.0f}ms"
        )

    total_time = time.perf_counter() - t_start
    n = len(rows)
    summary = {
        "mode": mode,
        "n_cases": n,
        "model_accuracy_pct": round(sum(r["model_acc"] for r in rows) / n, 2),
        "compiler_accuracy_pct": round(sum(r["compiler_acc"] for r in rows) / n, 2),
        "ns_consistency_pct": round(sum(r["ns_cons"] for r in rows) / n, 2),
        "json_syntax_pct": round(sum(r["json_syntax"] for r in rows) / n, 2),
        "json_full_keys_pct": round(sum(r["json_full_schema"] for r in rows) / n, 2),
        "redline_ok_pct": round(sum(r["redline_ok"] for r in rows) / n, 2),
        "mean_latency_ms": round(sum(r["time_ms"] for r in rows) / n, 1),
        "total_wall_s": round(total_time, 1),
    }

    with open(f"{out_prefix}_{mode}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(f"{out_prefix}_{mode}.jsonl", "w", encoding="utf-8") as f:
        for item in raw_logs:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"\n=== SUMMARY ({mode}) ===\n{json.dumps(summary, indent=2)}\n")
    return summary


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080")
    parser.add_argument(
        "--dataset",
        default=str(repo_root / "data" / "clause_benchmarks" / "legal_dataset_600.jsonl"),
    )
    parser.add_argument("--modes", nargs="+", default=["A", "B", "C"])
    parser.add_argument("--per-class", type=int, default=1)
    parser.add_argument(
        "--out-prefix",
        default=str(repo_root / "output_benchmark" / "live_eval"),
    )
    args = parser.parse_args()

    summaries = []
    for m in args.modes:
        summaries.append(run_eval(args.endpoint, args.dataset, m, args.per_class, args.out_prefix))
    with open(f"{args.out_prefix}_summary.json", "w", encoding="utf-8") as f:
        json.dump(summaries, f, indent=2, ensure_ascii=False)
