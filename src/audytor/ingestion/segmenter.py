"""Segmenter polskich umów: podział na komparycję, sekcje (§ / Art.) i jednostki redakcyjne."""

from __future__ import annotations

import re
from pathlib import Path

from audytor.ingestion.docx_parser import parse_docx
from audytor.ingestion.models import ContractClause, ParsedContract, RawBlock
from audytor.ingestion.pdf_parser import parse_pdf

# Wzorce nagłówków głównych sekcji / paragrafów
_SECTION_RE = re.compile(
    r"^(§\s*\d+[a-z]?\.?|Artykuł\s+\d+\.?|Art\.\s*\d+\.?|Rozdział\s+[IVXLCDM\d]+\.?)\s*(.*)$",
    re.IGNORECASE,
)
# Wzorzec ustępu / punktu (np. "1.", "2.", "5.1.", "ust. 2.") — także gdy numer stoi sam w linii (PDF z Worda)
_SUBCLAUSE_RE = re.compile(r"^(\d+(?:\.\d+)*\.|\bust\.\s*\d+\.?)\s+(.+)$", re.IGNORECASE)
_STANDALONE_SUBNUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2})?)\.$")
# Wzorzec podpunktu literowego / wyliczenia, który powinien zostać przyklejony do rodzica
_LIST_ITEM_RE = re.compile(r"^([a-z]\)|[ivx]+\)|[-•–]|\d+\))\s+", re.IGNORECASE)


def parse_plain_text(path: Path) -> list[RawBlock]:
    text = path.read_text(encoding="utf-8")
    blocks: list[RawBlock] = []
    for line in text.splitlines():
        cleaned = " ".join(line.split()).strip()
        if cleaned:
            blocks.append(RawBlock(text=cleaned))
    return blocks


def load_raw_blocks(path: Path) -> tuple[list[RawBlock], str]:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return parse_docx(path), "docx"
    if suffix == ".pdf":
        return parse_pdf(path), "pdf"
    if suffix in {".txt", ".md"}:
        return parse_plain_text(path), suffix.lstrip(".")
    raise ValueError(f"Nieobsługiwany format pliku: {suffix} (obsługiwane: .docx, .pdf, .txt, .md)")


def segment_blocks(blocks: list[RawBlock], source_path: str, source_format: str) -> ParsedContract:
    """Dzieli bloki tekstu na tytuł, komparycję (preambułę) oraz listę jednostek redakcyjnych."""
    title = ""
    preamble_parts: list[str] = []
    clauses: list[ContractClause] = []

    current_section_num = ""
    current_section_title = ""
    seen_first_section = False

    pending_label = ""
    pending_section = ""
    pending_texts: list[str] = []
    pending_docx_indices: list[int] = []
    pending_page: int | None = None

    def flush_pending() -> None:
        nonlocal pending_label, pending_section, pending_texts, pending_docx_indices, pending_page
        if pending_texts:
            full_text = "\n".join(pending_texts).strip()
            clause_idx = len(clauses) + 1
            clauses.append(
                ContractClause(
                    clause_id=f"C{clause_idx:03d}",
                    label=pending_label or f"Jednostka {clause_idx}",
                    section_title=pending_section,
                    text=full_text,
                    docx_paragraph_indices=list(pending_docx_indices),
                    page_number=pending_page,
                )
            )
        pending_label = ""
        pending_section = ""
        pending_texts = []
        pending_docx_indices = []
        pending_page = None

    for i, block in enumerate(blocks):
        txt = block.text.strip()
        if not txt:
            continue

        sec_match = _SECTION_RE.match(txt)
        if sec_match:
            flush_pending()
            seen_first_section = True
            sec_prefix = sec_match.group(1).rstrip(".")
            sec_rest = sec_match.group(2).strip()
            current_section_num = sec_prefix

            # Jeśli reszta jest krótka (< 90 znaków i nie kończy się kropką zdaniową lub jest nagłówkiem),
            # traktujemy ją jako tytuł sekcji; w przeciwnym razie to od razu treść paragrafu (np. "§ 5. Wykonawca...")
            is_just_title = (
                block.is_heading
                or (len(sec_rest) <= 90 and not re.search(r"[.;:]\s*$", sec_rest) and len(sec_rest.split()) <= 10)
            )
            if not sec_rest:
                current_section_title = ""
            elif is_just_title:
                current_section_title = sec_rest
            else:
                current_section_title = ""
                pending_label = sec_prefix
                pending_section = ""
                pending_texts = [txt]
                if block.docx_paragraph_index is not None:
                    pending_docx_indices = [block.docx_paragraph_index]
                pending_page = block.page_number
            continue

        if not seen_first_section:
            if not title and (i == 0 or block.is_heading or txt.isupper()):
                title = txt
            preamble_parts.append(txt)
            continue

        # Samotny numer ustępu w osobnej linii (częste przy eksporcie Word -> PDF, np. "2.\nPrzeniesienie...")
        standalone_m = _STANDALONE_SUBNUM_RE.match(txt)
        if standalone_m:
            flush_pending()
            sub_num = standalone_m.group(1)
            pending_label = f"{current_section_num} ust. {sub_num}" if current_section_num else f"ust. {sub_num}"
            pending_section = current_section_title
            pending_texts = [f"{sub_num}."]
            if block.docx_paragraph_index is not None:
                pending_docx_indices = [block.docx_paragraph_index]
            pending_page = block.page_number
            continue

        # Wyliczenia (a), b), 1), -) doklejamy do bieżącej klauzuli, aby nie rozrywać np. pól eksploatacji
        if _LIST_ITEM_RE.match(txt) and pending_texts:
            pending_texts.append(txt)
            if block.docx_paragraph_index is not None:
                pending_docx_indices.append(block.docx_paragraph_index)
            continue

        sub_match = _SUBCLAUSE_RE.match(txt)
        if sub_match:
            flush_pending()
            sub_num = sub_match.group(1).rstrip(".")
            if current_section_num and not sub_num.startswith(current_section_num):
                pending_label = f"{current_section_num} ust. {sub_num}"
            else:
                pending_label = sub_num
            pending_section = current_section_title
            pending_texts = [txt]
            if block.docx_paragraph_index is not None:
                pending_docx_indices = [block.docx_paragraph_index]
            pending_page = block.page_number
            continue

        # Zwykły akapit wewnątrz sekcji
        if not pending_texts:
            pending_label = current_section_num or f"Akapit {len(clauses) + 1}"
            pending_section = current_section_title
            pending_texts = [txt]
            if block.docx_paragraph_index is not None:
                pending_docx_indices = [block.docx_paragraph_index]
            pending_page = block.page_number
        else:
            # Jeśli poprzedni akapit był już pełną klauzulą (> 180 znaków) i kończy się kropką,
            # a nowy zaczyna wielką literą, rozdzielamy jako kolejną jednostkę
            if len("\n".join(pending_texts)) > 180 and pending_texts[-1].endswith(".") and txt[0].isupper():
                flush_pending()
                pending_label = current_section_num or f"Akapit {len(clauses) + 1}"
                pending_section = current_section_title
                pending_texts = [txt]
                if block.docx_paragraph_index is not None:
                    pending_docx_indices = [block.docx_paragraph_index]
                pending_page = block.page_number
            else:
                pending_texts.append(txt)
                if block.docx_paragraph_index is not None:
                    pending_docx_indices.append(block.docx_paragraph_index)

    flush_pending()

    # Fallback: jeśli dokument nie miał nagłówków § / Art., potraktuj niepuste bloki po preambule jako klauzule
    if not clauses and blocks:
        for idx, b in enumerate(blocks, 1):
            clauses.append(
                ContractClause(
                    clause_id=f"C{idx:03d}",
                    label=f"Akapit {idx}",
                    section_title="",
                    text=b.text,
                    docx_paragraph_indices=[b.docx_paragraph_index] if b.docx_paragraph_index is not None else [],
                    page_number=b.page_number,
                )
            )

    return ParsedContract(
        source_path=source_path,
        source_format=source_format,
        title=title or Path(source_path).stem,
        preamble="\n".join(preamble_parts),
        clauses=clauses,
    )


def ingest_contract(path: str | Path) -> ParsedContract:
    p = Path(path)
    blocks, fmt = load_raw_blocks(p)
    return segment_blocks(blocks, source_path=str(p), source_format=fmt)
