"""Modele danych raportu kancelaryjnego."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from audytor.ingestion.models import ContractContext
from audytor.rules.compiler import AuditStatus

LEGAL_DISCLAIMER_PL = (
    "ZASTRZEŻENIE PRAWNE: Niniejszy raport został wygenerowany automatycznie w środowisku lokalnym (offline) "
    "przez system neuro-symboliczny (Bielik-4.5B + deterministyczny kompilator ustawowy). "
    "Wynik stanowi wyłącznie wstępne wsparcie techniczne (triaging ryzyk) i NIE stanowi porady prawnej. "
    "Każda diagnoza, brakująca informacja faktyczna oraz proponowany zapis zastępczy wymagają "
    "samodzielnej weryfikacji i akceptacji radcy prawnego lub adwokata przed włączeniem do umowy."
)

RedlineStatus = Literal[
    "NIE_WYMAGANA",
    "ZWERYFIKOWANA_LLM",
    "ODRZUCONA_FALLBACK_WZORZEC",
]


class RedlineVerification(BaseModel):
    status: RedlineStatus = "NIE_WYMAGANA"
    proposed_text: str = ""
    raw_llm_redline: str = ""
    rejection_reason: str = ""
    reaudit_compiler_status: str = ""
    reaudit_variables: dict[str, Any] = Field(default_factory=dict)
    latency_ms: float = 0.0


class ClauseFinding(BaseModel):
    clause_id: str
    clause_label: str
    section_title: str = ""
    clause_text: str
    docx_paragraph_indices: list[int] = Field(default_factory=list)
    page_number: int | None = None

    rule_id: str
    rule_name: str
    legal_basis: str
    domain: str
    severity: str

    status: AuditStatus
    compiler_status: AuditStatus
    model_verdict: str
    eval_mode: str
    neuro_symbolic_consistent: bool = True
    neuro_symbolic_note: str = ""

    analiza_prawna: str = ""
    zmienne_stanu: dict[str, Any] = Field(default_factory=dict)
    missing_variables: list[str] = Field(default_factory=list)
    control_questions: list[str] = Field(default_factory=list)

    redline: RedlineVerification = Field(default_factory=RedlineVerification)
    latency_ms: float = 0.0


class AuditSummary(BaseModel):
    total_clauses: int = 0
    not_applicable_clauses: int = 0
    audited_rule_checks: int = 0
    violations: int = 0
    needs_verification: int = 0
    compliant: int = 0
    redlines_verified_llm: int = 0
    redlines_fallback_template: int = 0
    total_wall_s: float = 0.0


class ContractAuditReport(BaseModel):
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    source_path: str
    source_format: str
    contract_title: str
    context: ContractContext
    summary: AuditSummary
    findings: list[ClauseFinding] = Field(default_factory=list)
    disclaimer: str = LEGAL_DISCLAIMER_PL
