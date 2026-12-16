from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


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
