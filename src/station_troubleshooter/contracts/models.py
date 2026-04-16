from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


UrgencyLevel = Literal["low", "medium", "high", "critical"]
DocType = Literal["manual", "schematic", "procedure_sheet", "other"]
EscalationStatus = Literal[
    "none",
    "caution",
    "supervisor_review",
    "manual_consult_required",
    "insufficient_evidence",
]


class FaultInput(BaseModel):
    report_id: str = "ad-hoc-report"
    timestamp: datetime | None = None
    station_area: str | None = None
    subsystem: str | None = None
    free_text: str
    observed_symptoms: list[str] = Field(default_factory=list)
    urgency_level: UrgencyLevel = "medium"
    max_downtime_minutes: int | None = None
    safety_critical: bool = False
    operator_notes: str | None = None
    attachments: list[str] = Field(default_factory=list)


class DocumentMetadata(BaseModel):
    doc_id: str
    source_path: str
    doc_type: DocType
    title: str
    version: str | None = None
    source_format: str
    parser_name: str
    parser_version: str = "builtin-0.1"
    parse_status: Literal["success", "partial", "failed"] = "success"
    page_count: int = 0
    language: str = "en"
    subsystems: list[str] = Field(default_factory=list)
    quality_flags: list[str] = Field(default_factory=list)


class ParsedPage(BaseModel):
    page_number: int
    raw_text: str
    normalized_text: str


class ParsedDocument(BaseModel):
    metadata: DocumentMetadata
    pages: list[ParsedPage]


class SchematicReference(BaseModel):
    value: str
    ref_type: Literal["tag", "component", "panel", "signal", "unknown"] = "unknown"


class PageRecord(BaseModel):
    page_id: str
    doc_id: str
    page_number: int
    section_path: list[str] = Field(default_factory=list)
    raw_text: str
    normalized_text: str
    layout_blocks: list[dict[str, Any]] = Field(default_factory=list)
    procedure_markers: list[str] = Field(default_factory=list)
    schematic_refs: list[SchematicReference] = Field(default_factory=list)
    quality_flags: list[str] = Field(default_factory=list)


class ChunkRecord(BaseModel):
    chunk_id: str
    doc_id: str
    page_id: str
    doc_type: DocType
    section_path: list[str] = Field(default_factory=list)
    text: str
    tokens: list[str] = Field(default_factory=list)
    procedure_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class StepRecord(BaseModel):
    step_id: str
    procedure_id: str
    order: int
    instruction: str
    expected_observation: str | None = None
    estimated_minutes: int = 5
    requires_shutdown: bool = False
    risk_level: Literal["low", "medium", "high", "critical"] = "medium"
    prerequisites: list[str] = Field(default_factory=list)
    stop_conditions: list[str] = Field(default_factory=list)
    citation_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class CandidateProcedure(BaseModel):
    procedure_id: str
    doc_id: str
    title: str
    section_path: list[str] = Field(default_factory=list)
    trigger_terms: list[str] = Field(default_factory=list)
    applicable_subsystems: list[str] = Field(default_factory=list)
    estimated_total_minutes: int = 15
    step_ids: list[str] = Field(default_factory=list)
    source_page_ids: list[str] = Field(default_factory=list)
    steps: list[StepRecord] = Field(default_factory=list)


class RetrievalResult(BaseModel):
    query_id: str
    result_id: str
    doc_id: str
    page_id: str
    chunk_id: str
    doc_type: DocType
    text_snippet: str
    lexical_score: float
    semantic_score: float
    fused_score: float
    rank: int
    citation: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class IssueHypothesis(BaseModel):
    label: str
    score: float


class RankedTroubleshootingResponse(BaseModel):
    response_id: str
    report_id: str
    issue_hypotheses: list[IssueHypothesis] = Field(default_factory=list)
    selected_procedure_id: str | None = None
    procedure_confidence: float = 0.0
    time_budget_minutes: int | None = None
    estimated_resolution_minutes: int | None = None
    immediate_steps: list[StepRecord] = Field(default_factory=list)
    follow_up_steps: list[StepRecord] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)
    escalation_status: EscalationStatus = "insufficient_evidence"
    escalation_reason: str | None = None
    notes: list[str] = Field(default_factory=list)


class EvaluationCase(BaseModel):
    case_id: str
    fault_input: FaultInput
    expected_relevant_doc_ids: list[str] = Field(default_factory=list)
    expected_procedure_ids: list[str] = Field(default_factory=list)
    expected_top_k_contains: bool = True
    expected_escalation_status: EscalationStatus = "none"
    expected_time_bucket: Literal["fits_budget", "exceeds_budget", "escalate"] = "fits_budget"
    notes: str | None = None


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    temperature: float | None = None
    stream: bool = False


class ChatCompletionChoice(BaseModel):
    index: int
    message: ChatMessage
    finish_reason: str = "stop"


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[ChatCompletionChoice]
    metadata: dict[str, Any] = Field(default_factory=dict)

