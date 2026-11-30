"""Typed contracts between pipeline stages. Every boundary is a pydantic model."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

Channel = Literal["email", "chat", "docs_comment", "forum", "unknown"]
Action = Literal["auto_respond", "escalate", "block"]


class Ticket(BaseModel):
    """The single internal representation every channel is normalised into (FR-01)."""

    ticket_id: str
    channel: Channel
    channel_raw: str = ""
    subject: str = ""
    body: str = ""
    text: str = ""  # cleaned text used by models (channel noise removed)
    received_at: Optional[datetime] = None
    customer_id: str = ""
    customer_name: str = ""
    customer_tier: str = "unknown"
    customer_region: str = "unknown"
    language_fluency: str = "unknown"
    is_empty: bool = False
    ingest_warnings: list[str] = Field(default_factory=list)
    original: dict[str, Any] = Field(default_factory=dict)  # raw record, preserved verbatim


class Scored(BaseModel):
    value: str
    confidence: float = Field(ge=0, le=1)


class Classification(BaseModel):
    intent: str
    intent_confidence: float = Field(ge=0, le=1)
    intent_alternatives: list[Scored] = Field(default_factory=list)
    urgency: str
    urgency_confidence: float = Field(ge=0, le=1)
    urgency_alternatives: list[Scored] = Field(default_factory=list)
    must_escalate_probability: float = Field(default=0.0, ge=0, le=1)
    model_name: str = ""
    model_version: str = ""
    fallback_used: bool = False
    fallback_reason: str = ""


class Passage(BaseModel):
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str
    score: float  # final ranking score
    dense_score: float = 0.0
    lexical_score: float = 0.0
    prior_score: float = 0.0


class Retrieval(BaseModel):
    passages: list[Passage] = Field(default_factory=list)
    backend: str = ""
    relevance_threshold: float = 0.0
    top_raw_score: float = 0.0
    degraded: bool = False
    note: str = ""


class RouteDecision(BaseModel):
    action: Action
    reason: str
    rule: str
    threshold_applied: float
    requirement_ids: list[str] = Field(default_factory=list)


class Draft(BaseModel):
    can_answer: bool
    answer: str = ""
    citations: list[str] = Field(default_factory=list)  # chunk_ids, resolved from retrieval
    uncertainty: str = ""
    model_name: str = ""
    prompt_version: str = ""
    cached: bool = False
    error: str = ""
    raw: str = ""


class GuardrailCheck(BaseModel):
    name: str
    status: Literal["pass", "fail", "skip"]
    blocking: bool = True
    detail: str = ""
    findings: list[str] = Field(default_factory=list)


class Validation(BaseModel):
    passed: bool
    checks: list[GuardrailCheck] = Field(default_factory=list)

    def summary(self) -> dict[str, str]:
        return {c.name: c.status for c in self.checks}


class Outcome(BaseModel):
    """What leaves the system for one ticket: a sent answer or an escalation package."""

    run_id: str
    decision_id: str = ""
    ticket_id: str
    channel: str
    action: Action  # final action: auto_respond or escalate (block => escalate + blocked=True)
    blocked: bool = False
    reason: str
    response: str = ""  # customer-facing text when auto_respond
    citations: list[dict[str, str]] = Field(default_factory=list)
    classification: Optional[Classification] = None
    retrieval: Optional[Retrieval] = None
    route: Optional[RouteDecision] = None
    draft: Optional[Draft] = None
    validation: Optional[Validation] = None
    handoff: dict[str, Any] = Field(default_factory=dict)  # escalation package for a human agent
    received_at: Optional[str] = None
    processed_at: str = ""
    latency_ms: float = 0.0
    error: str = ""
