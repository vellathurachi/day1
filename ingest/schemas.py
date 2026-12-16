from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class NormalizedDocument(BaseModel):
    """Unified corpus schema ready for Day 4 API and retrieval."""

    doc_id: str = Field(min_length=1)
    source: Literal["markdown", "csv_ticket", "rest_api"]
    title: str = Field(min_length=1)
    content: str = Field(min_length=10)
    metadata: dict[str, str] = Field(default_factory=dict)
    updated_at: datetime

    @field_validator("title", "content", mode="before")
    @classmethod
    def clean_text(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Expected text string")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Text cannot be empty or whitespace only")
        return cleaned


class RawMarkdownDoc(BaseModel):
    relative_path: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=10)
    tags: list[str] = Field(default_factory=list)
    updated_at: datetime

    def to_normalized(self) -> NormalizedDocument:
        return NormalizedDocument(
            doc_id=f"md:{self.relative_path.replace('\\', '/')}",
            source="markdown",
            title=self.title,
            content=self.body,
            metadata={
                "tags": ",".join(t.strip().lower() for t in self.tags if t.strip())
            },
            updated_at=self.updated_at.astimezone(UTC),
        )


class RawCsvTicket(BaseModel):
    ticket_id: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    description: str = Field(min_length=10)
    status: str = "open"
    priority: str = "normal"
    created_at: datetime

    def to_normalized(self) -> NormalizedDocument:
        return NormalizedDocument(
            doc_id=f"ticket:{self.ticket_id.strip()}",
            source="csv_ticket",
            title=self.subject,
            content=self.description,
            metadata={
                "status": self.status.strip().lower(),
                "priority": self.priority.strip().lower(),
            },
            updated_at=self.created_at.astimezone(UTC),
        )


class RawApiRecord(BaseModel):
    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=10)
    category: str = "general"
    updated_at: datetime

    def to_normalized(self) -> NormalizedDocument:
        return NormalizedDocument(
            doc_id=f"api:{self.id.strip()}",
            source="rest_api",
            title=self.title,
            content=self.body,
            metadata={"category": self.category.strip().lower()},
            updated_at=self.updated_at.astimezone(UTC),
        )
