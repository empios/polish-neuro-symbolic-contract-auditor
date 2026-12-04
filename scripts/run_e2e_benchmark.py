"""Benchmark End-to-End (bez podawania rule_id na wejściu) na realistycznych umowach DOCX, PDF i TXT."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "data" / "benchmark_contracts"))

from audytor.audit.engine import ContractAuditor
from audytor.config import AuditorConfig
from audytor.llm.server import LlamaServerClient
from audytor.reporting.exporter import (
    export_batch_summary,
    export_docx_with_comments,
    export_html,
    export_json,
)
from build_benchmark_docs import build_all


def run_benchmark(
    model: str | None = None,
    server_exe: str | None = None,
    endpoint: str | None = None,
    port: int = 8089,
) -> None:
    bench_dir = ROOT / "data" / "benchmark_contracts"
    out_dir = ROOT / "output_benchmark"
    out_dir.mkdir(parents=True, exist_ok=True)

    gt_path = build_all(bench_dir)
    gt_all = json.loads(gt_path.read_text(encoding="utf-8"))

    cfg = AuditorConfig(port=port, verify_redline=True)
    if model:
        cfg.model_path = Path(model)
    if server_exe:
        cfg.server_exe = Path(server_exe)
    metrics_rows = []
    total_expected = 0
    total_routed_hits = 0
    total_status_exact = 0
    total_neutral_expected = 0
    total_neutral_clean = 0
    total_redlines_llm = 0
    total_redlines_fb = 0
    batch_items = []

    print("Uruchamianie lokalnego llama-server (Bielik-4.5B GGUF)...")
    with LlamaServerClient(
        config=cfg,
        external_endpoint=endpoint,
        log_path=None if endpoint else out_dir / "llama_server.log",
    ) as llm:
        auditor = ContractAuditor(
            llm=llm,
            use_llm_router=True,
            verify_redlines=True,
            progress_callback=lambda m: print(f"  {m}"),
        )

        for fname, gt in gt_all.items():
            fpath = bench_dir / fname
            print(f"\n=== AUDYT E2E: {fname} ===")
            report = auditor.audit_file(fpath)

            stem = fpath.stem
            html_file = out_dir / f"{stem}_raport.html"
            export_json(report, out_dir / f"{stem}_raport.json")
            export_html(report, html_file)
            export_docx_with_comments(report, out_dir / f"{stem}_z_komentarzami.docx")
            batch_items.append((report, html_file))

            total_redlines_llm += report.summary.redlines_verified_llm
            total_redlines_fb += report.summary.redlines_fallback_template

            doc_hits = 0
            doc_exact = 0
            for exp in gt["expected_findings"]:
                total_expected += 1
                sub = " ".join(exp["clause_contains"].lower().split())
                rid = exp["rule_id"]
                exp_st = exp["status"]

                matched = [
                    f for f in report.findings
                    if f.rule_id == rid and sub in " ".join(f.clause_text.lower().split())
                ]
                if matched:
                    total_routed_hits += 1
                    doc_hits += 1
                    got_st = matched[0].status.value
                    ok_st = got_st == exp_st
                    if ok_st:
                        total_status_exact += 1
                        doc_exact += 1
                    print(
                        f"  [{'OK' if ok_st else 'DIFF':4s}] {rid:28s} | exp={exp_st:26s} | got={got_st:26s} | redline={matched[0].redline.status}"
                    )
                else:
                    print(f"  [MISS] {rid:28s} | exp={exp_st:26s} | NIE WYROUTOWANO ({exp['clause_contains']})")

            for neut in gt["expected_neutral_contains"]:
                total_neutral_expected += 1
                fp = [
                    f for f in report.findings
                    if neut.lower() in f.clause_text.lower() and f.status.value == "NARUSZENIE"
                ]
                if not fp:
                    total_neutral_clean += 1
                else:
                    print(f"  [FP  ] Neutralna klauzula oznaczona jako NARUSZENIE: {neut}")

            metrics_rows.append({
                "file": fname,
                "expected_rules": len(gt["expected_findings"]),
                "routed_hits": doc_hits,
                "status_exact": doc_exact,
                "wall_s": report.summary.total_wall_s,
                "redline_llm_ok": report.summary.redlines_verified_llm,
                "redline_fallback": report.summary.redlines_fallback_template,
            })

    summary = {
        "router_recall_pct": round(100.0 * total_routed_hits / max(1, total_expected), 1),
        "e2e_3val_accuracy_pct": round(100.0 * total_status_exact / max(1, total_expected), 1),
        "neutral_no_false_violation_pct": round(100.0 * total_neutral_clean / max(1, total_neutral_expected), 1),
        "routed_hits": f"{total_routed_hits}/{total_expected}",
        "status_exact": f"{total_status_exact}/{total_expected}",
        "neutral_clean": f"{total_neutral_clean}/{total_neutral_expected}",
        "redlines_verified_llm": total_redlines_llm,
        "redlines_fallback_template": total_redlines_fb,
        "per_document": metrics_rows,
    }
    export_batch_summary(batch_items, out_dir)
    (out_dir / "benchmark_e2e_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\n=== PODSUMOWANIE BENCHMARKU E2E (BEZ ORAKULA rule_id) ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark End-to-End dla audytor_kancelaryjny.")
    parser.add_argument("--model", help="Ścieżka do pliku GGUF (lub zmienna AUDYTOR_MODEL_PATH).")
    parser.add_argument("--server-exe", help="Ścieżka do llama-server (lub zmienna AUDYTOR_SERVER_EXE).")
    parser.add_argument("--endpoint", help="URL działającego już llama-server.")
    parser.add_argument("--port", type=int, default=8089, help="Port lokalnego llama-server.")
    cli_args = parser.parse_args()
    run_benchmark(
        model=cli_args.model,
        server_exe=cli_args.server_exe,
        endpoint=cli_args.endpoint,
        port=cli_args.port,
    )
