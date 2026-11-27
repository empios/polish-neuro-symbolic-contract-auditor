"""Modele danych dla warstwy ingestion i segmentacji umów."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RawBlock(BaseModel):
    text: str
    is_heading: bool = False
    docx_paragraph_index: int | None = None
    page_number: int | None = None


class ContractClause(BaseModel):
    clause_id: str
    label: str
    section_title: str = ""
    text: str
    docx_paragraph_indices: list[int] = Field(default_factory=list)
    page_number: int | None = None

    def display_header(self) -> str:
        if self.section_title and self.section_title not in self.label:
            return f"{self.label} ({self.section_title})"
        return self.label


class ContractContext(BaseModel):
    typ_umowy: str = "Umowa cywilnoprawna / B2B"
    strony_i_role: str = "Nie rozpoznano jednoznacznie"
    status_msp_vs_duzy: str = "brak_danych"  # msp_vs_duzy | rownorzedne | brak_danych
    dotyczy_ai_wysokiego_ryzyka: str = "brak_danych"  # tak | nie | brak_danych
    dotyczy_tresci_syntetycznych_ai: str = "brak_danych"  # tak | nie | brak_danych
    kluczowe_definicje: str = ""
    preamble_excerpt: str = ""

    def to_prompt_block(self) -> str:
        lines = [
            f"- Typ umowy: {self.typ_umowy}",
            f"- Strony i role: {self.strony_i_role}",
            f"- Status MŚP vs duży przedsiębiorca (ustawa o terminach zapłaty): {self.status_msp_vs_duzy}",
            f"- System AI wysokiego ryzyka (AI Act): {self.dotyczy_ai_wysokiego_ryzyka}",
            f"- Treści syntetyczne / deepfake (AI Act): {self.dotyczy_tresci_syntetycznych_ai}",
        ]
        if self.kluczowe_definicje:
            lines.append(f"- Kluczowe definicje / oświadczenia: {self.kluczowe_definicje}")
        return "\n".join(lines)


class ParsedContract(BaseModel):
    source_path: str
    source_format: str
    title: str = ""
    preamble: str = ""
    clauses: list[ContractClause] = Field(default_factory=list)
    context: ContractContext = Field(default_factory=ContractContext)
