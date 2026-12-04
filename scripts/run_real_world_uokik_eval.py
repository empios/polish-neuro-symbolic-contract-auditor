"""Ewaluacja na autentycznych polskich klauzulach z publicznego zbioru UOKiK/PAC (laugustyniak/abusive-clauses-pl).

Pobiera z splitu `test` (3453 realnych klauzul z polskich umów i rejestru SOKiK/UOKiK) klauzule
dotyczące skodyfikowanych reguł (jednostronna zmiana umowy/cennika, automatyczne przedłużenie,
wyłączenie odpowiedzialności, kara umowna) — zarówno ABUZYWNE (label=0), jak i BEZPIECZNE (label=1) —
i sprawdza nasz 100% lokalny pipeline na RTX 3090.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audytor.audit.engine import ContractAuditor
from audytor.config import AuditorConfig
from audytor.ingestion.models import ContractClause, ContractContext
from audytor.llm.server import LlamaServerClient
from audytor.rules.compiler import AuditStatus
from audytor.rules.router import RuleRouter

TARGET_RULES = [
    "UOKIK_385_JEDNOSTRONNA_ZMIANA",
    "UOKIK_385_AUTO_PRZEDLUZENIE",
    "KC_473_WINY_UMYSLNEJ",
    "KC_483_KARA",
]


def fetch_pac_sample(cache_path: Path) -> list[dict]:
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))

    # W splicie test (3453) początek to label=0 (KLAUZULA_ABUZYWNA), koniec to label=1 (BEZPIECZNE)
    rows: list[dict] = []
    offsets = [0, 100, 200, 300, 400, 500, 2800, 2900, 3000, 3100, 3200, 3300]
    for off in offsets:
        url = (
            "https://datasets-server.huggingface.co/rows?"
            f"dataset=laugustyniak%2Fabusive-clauses-pl&config=abusive-clauses-pl&split=test&offset={off}&length=100"
        )
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=25) as r:
                    data = json.loads(r.read().decode("utf-8"))
                rows.extend(x["row"] for x in data.get("rows", []))
                break
            except Exception as exc:
                if attempt == 3:
                    print(f"Pominięto offset={off} po błędzie HF API: {exc}")
                else:
                    time.sleep(1.5 * (attempt + 1))

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    return rows


def main(
    model: str | None = None,
    server_exe: str | None = None,
    endpoint: str | None = None,
    port: int = 8089,
) -> None:
    cache_path = ROOT / "data" / "real_world_eval" / "pac_uokik_balanced_1200.json"
    out_path = ROOT / "output_real_world" / "uokik_pac_eval.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = fetch_pac_sample(cache_path)
    pre_router = RuleRouter(llm=None, enabled_rules=TARGET_RULES, use_llm_verification=False)

    # Wybierz do 15 realnych klauzul ABUZYWNYCH (label=0) i do 15 BEZPIECZNYCH (label=1) trafiających w nasze reguły
    abusive_pool: list[tuple[dict, list[str]]] = []
    safe_pool: list[tuple[dict, list[str]]] = []

    for row in rows:
        txt = str(row.get("text", "")).strip()
        if len(txt) < 35 or len(txt) > 900:
            continue
        cl = ContractClause(clause_id="TMP", label="Klauzula", text=txt)
        cands = pre_router.lexical_prefilter(cl)
        if not cands:
            continue
        if row["label"] == 0 and len(abusive_pool) < 15:
            abusive_pool.append((row, cands))
        elif row["label"] == 1 and len(safe_pool) < 15:
            safe_pool.append((row, cands))

    selected = abusive_pool + safe_pool
    print(f"Wybrano {len(abusive_pool)} realnych klauzul ABUZYWNYCH + {len(safe_pool)} BEZPIECZNYCH ze zbioru PAC/UOKiK.")

    ctx = ContractContext(
        typ_umowy="Umowa / regulamin usług (B2C / JDG na prawach konsumenta — art. 385^5 k.c.)",
        strony_i_role="Przedsiębiorca (Dostawca) i Klient (Konsument / JDG)",
        status_msp_vs_duzy="brak_danych",
    )

    cfg = AuditorConfig(port=port, verify_redline=True)
    if model:
        cfg.model_path = Path(model)
    if server_exe:
        cfg.server_exe = Path(server_exe)
    results = []
    tp = fp = tn = fn = flagged_verify_abusive = flagged_verify_safe = 0

    with LlamaServerClient(
        config=cfg,
        external_endpoint=endpoint,
        log_path=None if endpoint else out_path.parent / "llama_server_uokik.log",
    ) as llm:
        auditor = ContractAuditor(
            llm=llm,
            enabled_rules=TARGET_RULES,
            use_llm_router=True,
            verify_redlines=True,
        )
        for idx, (row, lex_cands) in enumerate(selected, 1):
            is_abusive = row["label"] == 0
            cl = ContractClause(clause_id=f"U{idx:02d}", label=f"PAC #{idx}", text=row["text"])
            routing = auditor.router.route(cl, ctx)
            findings = [auditor.audit_clause_rule(cl, rid, ctx) for rid in routing.matched_rules]

            statuses = [f.status for f in findings]
            has_violation = AuditStatus.NARUSZENIE in statuses
            has_verify = AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW in statuses

            if is_abusive:
                if has_violation:
                    tp += 1
                    tag = "TP"
                elif has_verify:
                    flagged_verify_abusive += 1
                    tag = "VERIFY_ABU"
                else:
                    fn += 1
                    tag = "FN"
            else:
                if has_violation:
                    fp += 1
                    tag = "FP"
                elif has_verify:
                    flagged_verify_safe += 1
                    tag = "VERIFY_SAFE"
                else:
                    tn += 1
                    tag = "TN"

            print(
                f"[{idx:02d}/{len(selected)}] gt={'ABUZYWNA' if is_abusive else 'BEZPIECZ':8s} | {tag:11s} | "
                f"rules={routing.matched_rules} | {row['text'][:85]}..."
            )
            results.append(
                {
                    "idx": idx,
                    "gt_label": "KLAUZULA_ABUZYWNA" if is_abusive else "BEZPIECZNE_POSTANOWIENIE_UMOWNE",
                    "tag": tag,
                    "lex_candidates": lex_cands,
                    "routed_rules": routing.matched_rules,
                    "text": row["text"],
                    "findings": [
                        {
                            "rule_id": f.rule_id,
                            "status": f.status.value,
                            "redline_status": f.redline.status,
                            "analiza": f.analiza_prawna[:220],
                        }
                        for f in findings
                    ],
                }
            )

    n_abu = len(abusive_pool)
    n_safe = len(safe_pool)
    summary = {
        "n_abusive_tested": n_abu,
        "n_safe_tested": n_safe,
        "abusive_detected_as_violation_tp": tp,
        "abusive_flagged_for_lawyer_verify": flagged_verify_abusive,
        "abusive_total_caught_pct": round(100.0 * (tp + flagged_verify_abusive) / max(1, n_abu), 1),
        "abusive_missed_fn": fn,
        "safe_clean_tn": tn,
        "safe_flagged_for_verify": flagged_verify_safe,
        "safe_false_violation_fp": fp,
        "safe_no_false_violation_pct": round(100.0 * (tn + flagged_verify_safe) / max(1, n_safe), 1),
        "results": results,
    }
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== PODSUMOWANIE REALNYCH KLAUZUL PAC / UOKiK ===")
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ewaluacja PAC/UOKiK dla audytor_kancelaryjny.")
    parser.add_argument("--model", help="Ścieżka do pliku GGUF (lub zmienna AUDYTOR_MODEL_PATH).")
    parser.add_argument("--server-exe", help="Ścieżka do llama-server (lub zmienna AUDYTOR_SERVER_EXE).")
    parser.add_argument("--endpoint", help="URL działającego już llama-server.")
    parser.add_argument("--port", type=int, default=8089, help="Port lokalnego llama-server.")
    cli_args = parser.parse_args()
    main(
        model=cli_args.model,
        server_exe=cli_args.server_exe,
        endpoint=cli_args.endpoint,
        port=cli_args.port,
    )
