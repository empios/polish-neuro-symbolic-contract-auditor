"""Testy ingestion (DOCX / PDF / segmenter), routera leksykalnego oraz eksportu DOCX/HTML/JSON."""

from pathlib import Path

import pymupdf
from docx import Document

from audytor.ingestion.context_extractor import extract_context_heuristic
from audytor.ingestion.segmenter import ingest_contract
from audytor.reporting.exporter import export_docx_with_comments, export_html, export_json
from audytor.reporting.models import AuditSummary, ClauseFinding, ContractAuditReport, RedlineVerification
from audytor.rules.compiler import AuditStatus
from audytor.rules.router import RuleRouter


def test_docx_ingestion_and_comment_export(tmp_path: Path):
    docx_path = tmp_path / "umowa_b2b.docx"
    doc = Document()
    doc.add_heading("UMOWA O WDROŻENIE SYSTEMU IT", level=1)
    doc.add_paragraph(
        'Zawarta pomiędzy Korporacja Alfa S.A. (posiadającą status dużego przedsiębiorcy), zwaną dalej „Zamawiającym”, '
        'a Studio Dev Sp. z o.o. (posiadającą status MŚP), zwaną dalej „Wykonawcą”.'
    )
    doc.add_paragraph("§ 1. Wynagrodzenie i płatności")
    doc.add_paragraph("1. Zamawiający zapłaci fakturę w terminie 90 dni od jej doręczenia.")
    doc.add_paragraph("2. Za każdy dzień opóźnienia w zapłacie faktury Zamawiający zapłaci karę umowną 500 PLN.")
    doc.add_paragraph("§ 2. Postanowienia końcowe")
    doc.add_paragraph("1. Wszelkie zmiany umowy wymagają formy pisemnej pod rygorem nieważności.")
    doc.save(str(docx_path))

    contract = ingest_contract(docx_path)
    assert contract.source_format == "docx"
    assert len(contract.clauses) == 3
    ctx = extract_context_heuristic(contract)
    assert ctx.status_msp_vs_duzy == "msp_vs_duzy"

    router = RuleRouter(llm=None, use_llm_verification=False)
    assert "TERMINY_ZAPLATY_B2B_60_DNI" in router.lexical_prefilter(contract.clauses[0], ctx)
    assert "KC_483_KARA" in router.lexical_prefilter(contract.clauses[1], ctx)
    assert router.lexical_prefilter(contract.clauses[2], ctx) == []

    report = ContractAuditReport(
        source_path=str(docx_path),
        source_format="docx",
        contract_title=contract.title,
        context=ctx,
        summary=AuditSummary(total_clauses=3, not_applicable_clauses=1, audited_rule_checks=1, violations=1),
        findings=[
            ClauseFinding(
                clause_id=contract.clauses[1].clause_id,
                clause_label=contract.clauses[1].display_header(),
                clause_text=contract.clauses[1].text,
                docx_paragraph_indices=contract.clauses[1].docx_paragraph_indices,
                rule_id="KC_483_KARA",
                rule_name="Kara umowna za zobowiązanie pieniężne",
                legal_basis="Art. 483 § 1 k.c.",
                domain="B2B / Kodeks cywilny",
                severity="WYSOKIE",
                status=AuditStatus.NARUSZENIE,
                compiler_status=AuditStatus.NARUSZENIE,
                model_verdict="tak",
                eval_mode="LOGIC",
                analiza_prawna="Zastrzeżono karę umowną za opóźnienie w zapłacie faktury.",
                redline=RedlineVerification(
                    status="ZWERYFIKOWANA_LLM",
                    proposed_text="W razie opóźnienia w zapłacie przysługują odsetki ustawowe.",
                ),
            )
        ],
    )

    out_json = export_json(report, tmp_path / "raport.json")
    out_html = export_html(report, tmp_path / "raport.html")
    out_docx = export_docx_with_comments(report, tmp_path / "umowa_komentarze.docx")

    assert out_json.exists()
    assert "ZASTRZEŻENIE PRAWNE" in out_html.read_text(encoding="utf-8")
    assert out_docx.exists()

    commented_doc = Document(str(out_docx))
    assert len(list(commented_doc.comments)) >= 2


def test_pdf_ingestion(tmp_path: Path):
    pdf_path = tmp_path / "umowa_saas.pdf"
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text(
        (50, 50),
        "UMOWA SAAS\n"
        "Zawarta miedzy Dostawca a Klientem.\n"
        "§ 1. Odpowiedzialnosc\n"
        "1. Dostawca nie ponosi odpowiedzialnosci za szkody wyrzadzone umyslnie.\n",
    )
    pdf.save(str(pdf_path))
    pdf.close()

    contract = ingest_contract(pdf_path)
    assert contract.source_format == "pdf"
    assert len(contract.clauses) >= 1
    assert contract.clauses[0].page_number == 1
