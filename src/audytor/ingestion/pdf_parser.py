"""Parser plików .pdf (PyMuPDF / fitz) z zachowaniem numeracji stron i struktury akapitów."""

from __future__ import annotations

import re
from pathlib import Path

import pymupdf

from audytor.ingestion.models import RawBlock

_PAGE_NUM_RE = re.compile(r"^(strona\s*)?\d+(\s*(z|/)\s*\d+)?$", re.IGNORECASE)


def parse_pdf(path: Path) -> list[RawBlock]:
    blocks: list[RawBlock] = []
    with pymupdf.open(str(path)) as doc:
        for page_idx, page in enumerate(doc, 1):
            raw_blocks = page.get_text("blocks")
            # Sortuj top-to-bottom, left-to-right
            raw_blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))
            for b in raw_blocks:
                if b[6] != 0:  # tylko tekst (pomijamy obrazy)
                    continue
                raw_text = str(b[4]).strip()
                if not raw_text:
                    continue
                # Usuń łamanie wyrazów z myślnikiem na końcu linii
                raw_text = re.sub(r"-\s*\n\s*", "", raw_text)
                for line in raw_text.splitlines():
                    cleaned = " ".join(line.split()).strip()
                    if not cleaned or _PAGE_NUM_RE.match(cleaned):
                        continue
                    blocks.append(
                        RawBlock(
                            text=cleaned,
                            is_heading=False,
                            docx_paragraph_index=None,
                            page_number=page_idx,
                        )
                    )
    return blocks
