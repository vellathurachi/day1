from pydantic import BaseModel, Field

from atlas_copilot.ingest.schemas import NormalizedDocument


class QualityGateError(RuntimeError):
    """Raised when the ingested corpus fails trustworthiness checks."""


class IngestionReport(BaseModel):
    total_seen: int = 0
    valid_count: int = 0
    skipped_count: int = 0
    duplicates_removed: int = 0
    errors: list[str] = Field(default_factory=list)

    @property
    def error_rate(self) -> float:
        return 0.0 if self.total_seen == 0 else self.skipped_count / self.total_seen

    def record_success(self) -> None:
        self.total_seen += 1
        self.valid_count += 1

    def record_skip(self, source_ref: str, reason: str) -> None:
        self.total_seen += 1
        self.skipped_count += 1
        self.errors.append(f"[{source_ref}] {reason}")


class CorpusQualityGate:
    def __init__(self, max_error_rate: float = 0.10) -> None:
        self.max_error_rate = max_error_rate

    def validate_and_dedupe(
        self,
        docs: list[NormalizedDocument],
        report: IngestionReport,
    ) -> list[NormalizedDocument]:
        if report.error_rate > self.max_error_rate:
            raise QualityGateError(
                f"Error rate {report.error_rate:.1%} exceeds threshold {self.max_error_rate:.1%}"
            )

        deduped: dict[str, NormalizedDocument] = {}
        for doc in docs:
            existing = deduped.get(doc.doc_id)
            if existing is None:
                deduped[doc.doc_id] = doc
            else:
                report.duplicates_removed += 1
                if doc.updated_at >= existing.updated_at:
                    deduped[doc.doc_id] = doc

        final_docs = list(deduped.values())
        if not final_docs:
            raise QualityGateError("Corpus is empty after validation; aborting write.")

        return final_docs
