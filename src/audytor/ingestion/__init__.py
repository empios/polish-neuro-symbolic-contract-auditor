"""Warstwa wczytywania i segmentacji całych umów (DOCX / PDF / TXT)."""

from audytor.ingestion.context_extractor import extract_contract_context, extract_context_heuristic
from audytor.ingestion.models import ContractClause, ContractContext, ParsedContract, RawBlock
from audytor.ingestion.segmenter import ingest_contract

__all__ = [
    "ContractClause",
    "ContractContext",
    "ParsedContract",
    "RawBlock",
    "extract_contract_context",
    "extract_context_heuristic",
    "ingest_contract",
]
