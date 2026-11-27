"""Parser plików .docx z zachowaniem indeksów akapitów dla komentarzy na marginesie."""

from __future__ import annotations

from pathlib import Path

from docx import Document

from audytor.ingestion.models import RawBlock


def parse_docx(path: Path) -> list[RawBlock]:
    doc = Document(str(path))
    blocks: list[RawBlock] = []

    for idx, para in enumerate(doc.paragraphs):
        text = " ".join(para.text.split()).strip()
        if not text:
            continue
        style_name = (para.style.name if para.style else "").lower()
        is_heading = (
            "heading" in style_name
            or "nagłówek" in style_name
            or "title" in style_name
            or "tytuł" in style_name
        )
        blocks.append(
            RawBlock(
                text=text,
                is_heading=is_heading,
                docx_paragraph_index=idx,
                page_number=None,
            )
        )

    # Tabele (np. metryczka umowy, załączniki z definicjami/stawkami)
    for t_idx, table in enumerate(doc.tables, 1):
        rows_text: list[str] = []
        for row in table.rows:
            cells = [" ".join(c.text.split()).strip() for c in row.cells]
            non_empty = [c for c in cells if c]
            if non_empty:
                rows_text.append(" | ".join(non_empty))
        if rows_text:
            blocks.append(
                RawBlock(
                    text=f"[Tabela {t_idx}] " + " ; ".join(rows_text),
                    is_heading=False,
                    docx_paragraph_index=None,
                    page_number=None,
                )
            )

    return blocks
