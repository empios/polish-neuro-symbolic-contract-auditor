"""Interfejs wiersza poleceń (CLI) dla lokalnego audytora umów."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from audytor.audit.engine import ContractAuditor
from audytor.config import AuditorConfig
from audytor.llm.server import LlamaServerClient
from audytor.reporting.exporter import (
    export_batch_summary,
    export_docx_with_comments,
    export_html,
    export_json,
)
from audytor.rules.registry import RULES_REGISTRY


def _cmd_rules() -> int:
    print(f"Skodyfikowane reguły ustawowe ({len(RULES_REGISTRY)}):\n")
    for rid, spec in RULES_REGISTRY.items():
        b2b = "[B2B/IT]" if spec.priority_b2b else "[KP]    "
        print(f"  {b2b} {rid:30s} | {spec.eval_mode:7s} | {spec.severity:9s} | {spec.legal_basis}")
    return 0


def _cmd_audit(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Błąd: plik nie istnieje: {input_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve() if args.out_dir else input_path.parent / "raport_audytu"
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg = AuditorConfig(
        port=args.port,
        verify_redline=not args.no_verify_redline,
    )
    if args.model:
        cfg.model_path = Path(args.model)
    if args.server_exe:
        cfg.server_exe = Path(args.server_exe)

    enabled_rules = None
    if args.priority_b2b_only:
        enabled_rules = [rid for rid, spec in RULES_REGISTRY.items() if spec.priority_b2b]

    log_path = out_dir / "llama_server.log"
    print(f"Start lokalnego audytu (100% offline): {input_path.name}")
    with LlamaServerClient(
        config=cfg,
        external_endpoint=args.endpoint,
        log_path=None if args.endpoint else log_path,
    ) as llm:
        auditor = ContractAuditor(
            llm=llm,
            enabled_rules=enabled_rules,
            use_llm_router=not args.no_llm_router,
            verify_redlines=not args.no_verify_redline,
            progress_callback=lambda m: print(f"  {m}"),
        )
        report = auditor.audit_file(input_path)

    stem = input_path.stem
    generated: list[Path] = []
    if "json" in args.formats:
        generated.append(export_json(report, out_dir / f"{stem}_raport.json"))
    if "html" in args.formats:
        generated.append(export_html(report, out_dir / f"{stem}_raport.html"))
    if "docx" in args.formats:
        generated.append(export_docx_with_comments(report, out_dir / f"{stem}_z_komentarzami.docx"))

    s = report.summary
    print("\n=== PODSUMOWANIE AUDYTU ===")
    print(f"  Jednostki redakcyjne:        {s.total_clauses} (neutralne NIE_DOTYCZY: {s.not_applicable_clauses})")
    print(f"  Sprawdzone reguły:           {s.audited_rule_checks}")
    print(f"  NARUSZENIA:                  {s.violations}")
    print(f"  WYMAGA_UZUPELNIENIA_FAKTOW:  {s.needs_verification}")
    print(f"  ZGODNE:                      {s.compliant}")
    print(f"  Redline LLM OK / Fallback:   {s.redlines_verified_llm} / {s.redlines_fallback_template}")
    print(f"  Czas łączny:                 {s.total_wall_s} s")
    print("\nWygenerowane pliki:")
    for p in generated:
        print(f"  - {p}")
    return 0


def _cmd_batch(args: argparse.Namespace) -> int:
    in_dir = Path(args.input_dir).resolve()
    if not in_dir.is_dir():
        print(f"Błąd: katalog nie istnieje: {in_dir}", file=sys.stderr)
        return 1

    files = sorted(
        p for p in in_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".docx", ".pdf", ".txt", ".md"} and not p.name.startswith("~$")
    )
    if not files:
        print(f"Brak obsługiwanych plików (.docx, .pdf, .txt) w katalogu: {in_dir}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve() if args.out_dir else in_dir / "raporty_sprawy"
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg = AuditorConfig(port=args.port, verify_redline=not args.no_verify_redline)
    if args.model:
        cfg.model_path = Path(args.model)
    if args.server_exe:
        cfg.server_exe = Path(args.server_exe)

    enabled_rules = (
        [rid for rid, spec in RULES_REGISTRY.items() if spec.priority_b2b]
        if args.priority_b2b_only
        else None
    )

    print(f"Start zbiorczego audytu pakietu ({len(files)} dokumentów, 100% offline)...")
    batch_items = []
    with LlamaServerClient(
        config=cfg,
        external_endpoint=args.endpoint,
        log_path=None if args.endpoint else out_dir / "llama_server.log",
    ) as llm:
        auditor = ContractAuditor(
            llm=llm,
            enabled_rules=enabled_rules,
            use_llm_router=not args.no_llm_router,
            verify_redlines=not args.no_verify_redline,
            progress_callback=lambda m: print(f"  {m}"),
        )
        for idx, fpath in enumerate(files, 1):
            print(f"\n[{idx}/{len(files)}] Audyt: {fpath.name}")
            report = auditor.audit_file(fpath)
            stem = fpath.stem
            html_file = out_dir / f"{stem}_raport.html"
            if "json" in args.formats:
                export_json(report, out_dir / f"{stem}_raport.json")
            if "html" in args.formats:
                export_html(report, html_file)
            if "docx" in args.formats:
                export_docx_with_comments(report, out_dir / f"{stem}_z_komentarzami.docx")
            batch_items.append((report, html_file))

    summary_html, summary_csv = export_batch_summary(batch_items, out_dir)
    print("\n=== ZBIORCZY AUDYT SPRAWY ZAKOŃCZONY ===")
    print(f"  Podsumowanie HTML: {summary_html}")
    print(f"  Podsumowanie CSV:  {summary_csv}")
    return 0


def _add_common_audit_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--out-dir", help="Katalog docelowy raportów.")
    p.add_argument(
        "--formats",
        nargs="+",
        choices=["html", "json", "docx"],
        default=["html", "json", "docx"],
        help="Formaty wyjściowe (domyślnie: html json docx).",
    )
    p.add_argument("--endpoint", help="URL działającego już llama-server (np. http://127.0.0.1:8089).")
    p.add_argument("--port", type=int, default=8089, help="Port lokalnego llama-server (domyślnie 8089).")
    p.add_argument(
        "--model",
        help="Ścieżka do pliku GGUF (domyślnie: AUDYTOR_MODEL_PATH lub ./models/bielik_neuro_audytor_q4_k_m.gguf).",
    )
    p.add_argument(
        "--server-exe",
        help="Ścieżka do pliku binarnego llama-server (domyślnie: AUDYTOR_SERVER_EXE lub llama-server w PATH).",
    )
    p.add_argument(
        "--priority-b2b-only",
        action="store_true",
        help="Ogranicza audyt do priorytetowych reguł B2B / IT / SaaS / RODO / UOKiK.",
    )
    p.add_argument("--no-llm-router", action="store_true", help="Pomija 2. etap routera LLM (tylko pre-filtr).")
    p.add_argument("--no-verify-redline", action="store_true", help="Wyłącza pętlę Verify-the-Redline.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="audytor-umow",
        description="100% lokalny neuro-symboliczny audytor polskich umów (Bielik-4.5B + kompilator 3-wartościowy).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("rules", help="Wyświetla listę skodyfikowanych reguł ustawowych.")

    p_audit = sub.add_parser("audit", help="Przeprowadza audyt pojedynczego pliku umowy (.docx, .pdf, .txt).")
    p_audit.add_argument("input", help="Ścieżka do pliku umowy (.docx, .pdf, .txt).")
    _add_common_audit_args(p_audit)

    p_batch = sub.add_parser("batch", help="Audytuje cały katalog umów (jeden ciepły serwer LLM + raport zbiorczy).")
    p_batch.add_argument("input_dir", help="Katalog z plikami umów (.docx, .pdf, .txt).")
    _add_common_audit_args(p_batch)

    args = parser.parse_args(argv)
    if args.command == "rules":
        return _cmd_rules()
    if args.command == "audit":
        return _cmd_audit(args)
    if args.command == "batch":
        return _cmd_batch(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
