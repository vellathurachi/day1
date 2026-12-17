from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


# --- Day 4 Schemas ---
class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    version: str
    timestamp: datetime


class IngestRequest(BaseModel):
    urls: list[HttpUrl] = Field(
        default_factory=list, description="Remote URLs to fetch"
    )
    include_local: bool = Field(
        default=False, description="Also run Day 3 local Markdown/CSV loaders"
    )


class IngestItemError(BaseModel):
    source: str
    reason: str


class IngestResponse(BaseModel):
    ingested_count: int
    skipped_count: int
    errors: list[IngestItemError] = Field(default_factory=list)


class DocumentSummary(BaseModel):
    id: str
    source_type: str
    title: str
    created_at: datetime | None = None


class DocumentsResponse(BaseModel):
    total: int
    items: list[DocumentSummary]


# --- Day 5 Schemas ---
class TicketSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SummarizeRequest(BaseModel):
    ticket_id: str | None = None
    text: str = Field(
        ..., min_length=5, max_length=20_000, description="Raw support ticket text"
    )


class TicketSummaryOutput(BaseModel):
    severity: TicketSeverity
    category: str = Field(..., min_length=2, max_length=64)
    entities: list[str] = Field(default_factory=list)
    summary: str = Field(..., min_length=10, max_length=500)


class CallTelemetry(BaseModel):
    request_id: str
    model: str
    attempts: int
    prompt_tokens: int
    completion_tokens: int
    total_cost_usd: float
    latency_ms: float
    status: Literal[
        "success", "validation_failed", "cost_cap_exceeded", "provider_error"
    ]


class SummarizeResponse(BaseModel):
    ticket_id: str | None = None
    result: TicketSummaryOutput
    telemetry: CallTelemetry
