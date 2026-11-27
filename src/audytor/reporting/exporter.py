"""Eksportery raportu kancelaryjnego: JSON, HTML oraz DOCX z komentarzami na marginesie."""

from __future__ import annotations

import csv
from pathlib import Path

from docx import Document
from jinja2 import Template

from audytor.reporting.models import LEGAL_DISCLAIMER_PL, ClauseFinding, ContractAuditReport
from audytor.rules.compiler import AuditStatus

_HTML_TEMPLATE = Template(
    """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Raport audytu umowy — {{ report.contract_title }}</title>
<style>
  :root {
    --bg: #f6f8fb;
    --card: #ffffff;
    --text: #1c2430;
    --muted: #5a667a;
    --border: #dce3ec;
    --red: #b42318;
    --red-bg: #fef3f2;
    --amber: #b54708;
    --amber-bg: #fffaeb;
    --green: #067647;
    --green-bg: #ecfdf3;
    --navy: #1d3557;
  }
  body { font-family: "Segoe UI", system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 28px; line-height: 1.5; }
  .container { max-width: 1120px; margin: 0 auto; }
  header { background: var(--navy); color: #fff; padding: 24px 28px; border-radius: 10px; margin-bottom: 20px; }
  header h1 { margin: 0 0 6px 0; font-size: 22px; }
  header .meta { font-size: 13px; opacity: 0.88; }
  .disclaimer { background: #fff8e6; border-left: 4px solid var(--amber); padding: 14px 18px; border-radius: 6px; margin-bottom: 20px; font-size: 13px; color: #5c3a00; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 22px; }
  .stat { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; }
  .stat .label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  .stat .val { font-size: 26px; font-weight: 700; margin-top: 4px; }
  .stat.red .val { color: var(--red); }
  .stat.amber .val { color: var(--amber); }
  .stat.green .val { color: var(--green); }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 18px 20px; margin-bottom: 18px; }
  .card h2 { margin: 0 0 12px 0; font-size: 17px; color: var(--navy); border-bottom: 1px solid var(--border); padding-bottom: 8px; }
  .ctx-list { display: grid; grid-template-columns: 220px 1fr; gap: 6px 14px; font-size: 14px; }
  .ctx-list dt { font-weight: 600; color: var(--muted); }
  .ctx-list dd { margin: 0; }
  table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  th, td { text-align: left; padding: 10px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
  th { background: #f0f4f9; font-weight: 600; color: var(--navy); }
  .badge { display: inline-block; padding: 3px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 700; white-space: nowrap; }
  .badge.NARUSZENIE { background: var(--red-bg); color: var(--red); border: 1px solid #fecdca; }
  .badge.WYMAGA_UZUPELNIENIA_FAKTOW { background: var(--amber-bg); color: var(--amber); border: 1px solid #fedf89; }
  .badge.ZGODNE { background: var(--green-bg); color: var(--green); border: 1px solid #abefc6; }
  .sev { font-size: 11px; font-weight: 700; color: var(--muted); }
  .sev.KRYTYCZNE { color: var(--red); }
  .sev.WYSOKIE { color: var(--amber); }
  .finding { border: 1px solid var(--border); border-radius: 8px; padding: 16px 18px; margin-bottom: 14px; background: #fff; }
  .finding.NARUSZENIE { border-left: 5px solid var(--red); }
  .finding.WYMAGA_UZUPELNIENIA_FAKTOW { border-left: 5px solid var(--amber); }
  .finding.ZGODNE { border-left: 5px solid var(--green); }
  .finding-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 10px; }
  .quote { background: #f8fafc; border-left: 3px solid #94a3b8; padding: 10px 14px; margin: 10px 0; font-style: italic; font-size: 13.5px; white-space: pre-wrap; }
  .box-redline { background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 6px; padding: 12px 14px; margin-top: 10px; font-size: 13.5px; }
  .box-questions { background: var(--amber-bg); border: 1px solid #fedf89; border-radius: 6px; padding: 10px 14px; margin-top: 10px; font-size: 13.5px; }
  .small { font-size: 12.5px; color: var(--muted); }
  code { background: #eef2f6; padding: 1px 5px; border-radius: 4px; font-size: 12px; }
  @media print { body { background: #fff; padding: 0; } .card, .finding { break-inside: avoid; } }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>Raport wstępnego audytu prawnego umowy</h1>
    <div class="meta">
      Dokument: <strong>{{ report.contract_title }}</strong> ({{ report.source_format | upper }}) &nbsp;|&nbsp;
      Wygenerowano: {{ report.generated_at }} &nbsp;|&nbsp;
      Czas audytu: {{ report.summary.total_wall_s }} s (100% lokalnie / offline)
    </div>
  </header>

  <div class="disclaimer">
    <strong>UWAGA:</strong> {{ report.disclaimer }}
  </div>

  <div class="grid">
    <div class="stat red"><div class="label">Naruszenia</div><div class="val">{{ report.summary.violations }}</div></div>
    <div class="stat amber"><div class="label">Do weryfikacji</div><div class="val">{{ report.summary.needs_verification }}</div></div>
    <div class="stat green"><div class="label">Zgodne (zbadane)</div><div class="val">{{ report.summary.compliant }}</div></div>
    <div class="stat"><div class="label">Jednostki umowy</div><div class="val">{{ report.summary.total_clauses }}</div></div>
    <div class="stat"><div class="label">Neutralne (NIE_DOTYCZY)</div><div class="val">{{ report.summary.not_applicable_clauses }}</div></div>
  </div>

  <div class="card">
    <h2>Kontekst globalny umowy (komparycja i definicje)</h2>
    <dl class="ctx-list">
      <dt>Typ umowy:</dt><dd>{{ report.context.typ_umowy }}</dd>
      <dt>Strony i role:</dt><dd>{{ report.context.strony_i_role }}</dd>
      <dt>Status MŚP vs duży:</dt><dd><code>{{ report.context.status_msp_vs_duzy }}</code></dd>
      <dt>AI wysokiego ryzyka:</dt><dd><code>{{ report.context.dotyczy_ai_wysokiego_ryzyka }}</code></dd>
      <dt>Treści syntetyczne AI:</dt><dd><code>{{ report.context.dotyczy_tresci_syntetycznych_ai }}</code></dd>
      {% if report.context.kluczowe_definicje %}
      <dt>Kluczowe definicje:</dt><dd>{{ report.context.kluczowe_definicje }}</dd>
      {% endif %}
    </dl>
  </div>

  <div class="card">
    <h2>Tabela ryzyk według ważności</h2>
    {% if report.findings %}
    <table>
      <thead>
        <tr>
          <th>Jednostka</th>
          <th>Status</th>
          <th>Waga</th>
          <th>Przepis / Reguła</th>
          <th>Podstawa prawna</th>
          <th>Redline</th>
        </tr>
      </thead>
      <tbody>
      {% for f in report.findings %}
        <tr>
          <td><strong>{{ f.clause_label }}</strong>{% if f.page_number %}<br><span class="small">str. {{ f.page_number }}</span>{% endif %}</td>
          <td><span class="badge {{ f.status.value }}">{{ f.status.value }}</span></td>
          <td><span class="sev {{ f.severity }}">{{ f.severity }}</span></td>
          <td>{{ f.rule_name }}<br><span class="small"><code>{{ f.rule_id }}</code></span></td>
          <td>{{ f.legal_basis }}</td>
          <td class="small">{{ f.redline.status }}</td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
    {% else %}
    <p>Nie wykryto paragrafów podlegających skodyfikowanym regułom ustawowym.</p>
    {% endif %}
  </div>

  <div class="card">
    <h2>Szczegółowe ustalenia i propozycje zapisów</h2>
    {% for f in report.findings %}
    <div class="finding {{ f.status.value }}">
      <div class="finding-head">
        <div>
          <strong>{{ f.clause_label }}</strong> &mdash; {{ f.rule_name }}
          <span class="small">({{ f.legal_basis }})</span>
        </div>
        <div>
          <span class="sev {{ f.severity }}">{{ f.severity }}</span> &nbsp;
          <span class="badge {{ f.status.value }}">{{ f.status.value }}</span>
        </div>
      </div>

      <div class="quote">{{ f.clause_text }}</div>

      <p><strong>Analiza prawna:</strong> {{ f.analiza_prawna }}</p>
      <p class="small">
        <strong>Zmienne stanu:</strong> <code>{{ f.zmienne_stanu }}</code> &nbsp;|&nbsp;
        <strong>Kompilator:</strong> <code>{{ f.compiler_status.value }}</code> &nbsp;|&nbsp;
        <strong>Tryb:</strong> <code>{{ f.eval_mode }}</code>
        {% if f.neuro_symbolic_note %}<br><strong>Uwaga N-S:</strong> {{ f.neuro_symbolic_note }}{% endif %}
      </p>

      {% if f.control_questions %}
      <div class="box-questions">
        <strong>Pytania kontrolne dla prawnika (brakujące fakty / weryfikacja):</strong>
        <ul>
          {% for q in f.control_questions %}<li>{{ q }}</li>{% endfor %}
        </ul>
      </div>
      {% endif %}

      {% if f.status.value == "NARUSZENIE" and f.redline.proposed_text %}
      <div class="box-redline">
        <strong>Proponowany bezpieczny zapis zastępczy</strong>
        <span class="small">({{ f.redline.status }})</span>:<br>
        {{ f.redline.proposed_text }}
        {% if f.redline.rejection_reason %}
        <div class="small" style="margin-top:6px;">
          <em>Uwaga weryfikatora Verify-the-Redline: {{ f.redline.rejection_reason }}</em>
        </div>
        {% endif %}
      </div>
      {% endif %}
    </div>
    {% endfor %}
  </div>
</div>
</body>
</html>
"""
)


def export_json(report: ContractAuditReport, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return out_path


def export_html(report: ContractAuditReport, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html = _HTML_TEMPLATE.render(report=report)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def _format_comment_text(finding: ClauseFinding) -> str:
    lines = [
        f"[{finding.status.value} | {finding.severity}] {finding.rule_name}",
        f"Podstawa prawna: {finding.legal_basis} ({finding.rule_id})",
        f"Analiza: {finding.analiza_prawna}",
    ]
    if finding.control_questions:
        lines.append("Pytania kontrolne dla prawnika:")
        for q in finding.control_questions:
            lines.append(f"- {q}")
    if finding.status == AuditStatus.NARUSZENIE and finding.redline.proposed_text:
        tag = (
            "Zweryfikowana propozycja zapisu (Verify-the-Redline OK)"
            if finding.redline.status == "ZWERYFIKOWANA_LLM"
            else "Wzorzec ustawowy (propozycja LLM odrzucona przez Verify-the-Redline)"
        )
        lines.append(f"{tag}:\n{finding.redline.proposed_text}")
    lines.append("Uwaga: wsparcie techniczne AI — wymaga akceptacji radcy prawnego/adwokata.")
    return "\n\n".join(lines)


def export_docx_with_comments(report: ContractAuditReport, out_path: Path) -> Path:
    """Generuje plik .docx z natywnymi komentarzami Worda na marginesie.

    - Jeśli źródłem był plik .docx: kopiuje oryginalną umowę i przypina komentarze bezpośrednio do akapitów.
    - Jeśli źródłem był .pdf / .txt: tworzy czytelny dokument .docx z tabelą ryzyk i komentarzami przy klauzulach.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    src = Path(report.source_path)

    flagged = [
        f
        for f in report.findings
        if f.status in {AuditStatus.NARUSZENIE, AuditStatus.WYMAGA_UZUPELNIENIA_FAKTOW}
    ]

    if report.source_format == "docx" and src.exists():
        doc = Document(str(src))

        # Przypnij zastrzeżenie prawne do pierwszego niepustego akapitu
        for p in doc.paragraphs:
            if p.runs and p.text.strip():
                doc.add_comment(
                    runs=p.runs,
                    text=(
                        f"PODSUMOWANIE AUDYTU: Naruszenia: {report.summary.violations}, "
                        f"Do weryfikacji: {report.summary.needs_verification}, "
                        f"Zgodne: {report.summary.compliant}.\n\n{report.disclaimer}"
                    ),
                    author="Audytor Neuro-Symboliczny",
                    initials="AI",
                )
                break

        for finding in flagged:
            target_para = None
            for idx in finding.docx_paragraph_indices:
                if 0 <= idx < len(doc.paragraphs):
                    cand = doc.paragraphs[idx]
                    if cand.text.strip():
                        target_para = cand
                        break
            if target_para is not None:
                if not target_para.runs:
                    target_para.add_run(target_para.text)
                doc.add_comment(
                    runs=target_para.runs,
                    text=_format_comment_text(finding),
                    author="Audytor Neuro-Symboliczny",
                    initials="AI",
                )

        doc.save(str(out_path))
        return out_path

    # Tryb dla PDF / TXT: utwórz nowy DOCX z raportem i komentarzami przy wykrytych klauzulach
    doc = Document()
    doc.add_heading(f"Raport audytu umowy: {report.contract_title}", level=1)
    disc_p = doc.add_paragraph(report.disclaimer)
    disc_p.runs[0].italic = True

    doc.add_heading("Podsumowanie", level=2)
    doc.add_paragraph(
        f"Naruszenia: {report.summary.violations} | "
        f"Wymaga uzupełnienia faktów: {report.summary.needs_verification} | "
        f"Zgodne: {report.summary.compliant} | "
        f"Neutralne (NIE_DOTYCZY): {report.summary.not_applicable_clauses}"
    )

    doc.add_heading("Wykryte ryzyka i punkty do weryfikacji", level=2)
    for finding in flagged:
        doc.add_heading(f"{finding.clause_label} — {finding.rule_name} [{finding.status.value}]", level=3)
        p_clause = doc.add_paragraph(finding.clause_text)
        doc.add_comment(
            runs=p_clause.runs,
            text=_format_comment_text(finding),
            author="Audytor Neuro-Symboliczny",
            initials="AI",
        )

    doc.save(str(out_path))
    return out_path


_BATCH_HTML_TEMPLATE = Template(
    """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<title>Zbiorczy raport audytu sprawy ({{ reports | length }} dokumentów)</title>
<style>
  body { font-family: "Segoe UI", system-ui, sans-serif; background: #f6f8fb; color: #1c2430; margin: 0; padding: 28px; }
  .container { max-width: 1120px; margin: 0 auto; }
  header { background: #1d3557; color: #fff; padding: 22px 26px; border-radius: 10px; margin-bottom: 18px; }
  header h1 { margin: 0 0 6px 0; font-size: 22px; }
  .disclaimer { background: #fff8e6; border-left: 4px solid #b54708; padding: 12px 16px; border-radius: 6px; margin-bottom: 18px; font-size: 13px; color: #5c3a00; }
  .card { background: #fff; border: 1px solid #dce3ec; border-radius: 8px; padding: 18px 20px; margin-bottom: 18px; }
  table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  th, td { text-align: left; padding: 10px; border-bottom: 1px solid #dce3ec; }
  th { background: #f0f4f9; color: #1d3557; }
  .num-red { color: #b42318; font-weight: 700; }
  .num-amber { color: #b54708; font-weight: 700; }
  .num-green { color: #067647; font-weight: 700; }
  a { color: #1d3557; text-decoration: none; font-weight: 600; }
  a:hover { text-decoration: underline; }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>Zbiorczy raport audytu pakietu umów ({{ reports | length }} dokumentów)</h1>
    <div>Przetworzono w 100% lokalnie (offline) przy użyciu Bielik-4.5B + kompilatora 3-wartościowego</div>
  </header>
  <div class="disclaimer"><strong>UWAGA:</strong> {{ disclaimer }}</div>
  <div class="card">
    <table>
      <thead>
        <tr>
          <th>Dokument</th>
          <th>Typ umowy</th>
          <th>Naruszenia</th>
          <th>Do weryfikacji</th>
          <th>Zgodne</th>
          <th>Neutralne</th>
          <th>Czas (s)</th>
          <th>Raport HTML</th>
        </tr>
      </thead>
      <tbody>
      {% for item in items %}
        <tr>
          <td><strong>{{ item.file_name }}</strong></td>
          <td>{{ item.report.context.typ_umowy }}</td>
          <td class="num-red">{{ item.report.summary.violations }}</td>
          <td class="num-amber">{{ item.report.summary.needs_verification }}</td>
          <td class="num-green">{{ item.report.summary.compliant }}</td>
          <td>{{ item.report.summary.not_applicable_clauses }}</td>
          <td>{{ item.report.summary.total_wall_s }}</td>
          <td><a href="{{ item.html_rel }}">Otwórz raport</a></td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>
</div>
</body>
</html>
"""
)


def export_batch_summary(
    items: list[tuple[ContractAuditReport, Path]],
    out_dir: Path,
) -> tuple[Path, Path]:
    """Eksportuje zbiorczy raport sprawy (podsumowanie_sprawy.html + podsumowanie_sprawy.csv)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "podsumowanie_sprawy.html"
    csv_path = out_dir / "podsumowanie_sprawy.csv"

    view_items = [
        {
            "file_name": Path(rep.source_path).name,
            "report": rep,
            "html_rel": html_file.name,
        }
        for rep, html_file in items
    ]
    html_path.write_text(
        _BATCH_HTML_TEMPLATE.render(
            reports=[rep for rep, _ in items],
            items=view_items,
            disclaimer=LEGAL_DISCLAIMER_PL,
        ),
        encoding="utf-8",
    )

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "dokument",
                "typ_umowy",
                "jednostki_ogolem",
                "neutralne_nie_dotyczy",
                "naruszenia",
                "do_weryfikacji",
                "zgodne",
                "redline_llm_ok",
                "redline_fallback",
                "czas_s",
            ],
        )
        writer.writeheader()
        for rep, _ in items:
            s = rep.summary
            writer.writerow(
                {
                    "dokument": Path(rep.source_path).name,
                    "typ_umowy": rep.context.typ_umowy,
                    "jednostki_ogolem": s.total_clauses,
                    "neutralne_nie_dotyczy": s.not_applicable_clauses,
                    "naruszenia": s.violations,
                    "do_weryfikacji": s.needs_verification,
                    "zgodne": s.compliant,
                    "redline_llm_ok": s.redlines_verified_llm,
                    "redline_fallback": s.redlines_fallback_template,
                    "czas_s": s.total_wall_s,
                }
            )
    return html_path, csv_path
