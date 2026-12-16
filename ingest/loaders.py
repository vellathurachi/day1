import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import yaml
from pydantic import ValidationError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from atlas_copilot.ingest.quality import IngestionReport
from atlas_copilot.ingest.schemas import (
    NormalizedDocument,
    RawApiRecord,
    RawCsvTicket,
    RawMarkdownDoc,
)


class FatalIngestError(RuntimeError):
    """Systemic failure that must stop the pipeline immediately."""


class TransientRestError(RuntimeError):
    """Temporary network/HTTP error eligible for retry."""


class MarkdownLoader:
    def __init__(self, docs_dir: Path) -> None:
        self.docs_dir = docs_dir

    def load(self, report: IngestionReport) -> list[NormalizedDocument]:
        if not self.docs_dir.exists() or not self.docs_dir.is_dir():
            raise FatalIngestError(f"Markdown directory not found: {self.docs_dir}")

        results: list[NormalizedDocument] = []
        for md_path in sorted(self.docs_dir.rglob("*.md")):
            rel_path = str(md_path.relative_to(self.docs_dir))
            try:
                raw_text = md_path.read_text(encoding="utf-8")
                meta, body = self._parse_frontmatter(raw_text)
                title = str(meta.get("title") or md_path.stem.replace("-", " ").title())
                mtime = datetime.fromtimestamp(md_path.stat().st_mtime, tz=timezone.utc)

                raw_doc = RawMarkdownDoc(
                    relative_path=rel_path,
                    title=title,
                    body=body,
                    tags=meta.get("tags", []) if isinstance(meta.get("tags"), list) else [],
                    updated_at=meta.get("updated_at") or mtime,
                )
                results.append(raw_doc.to_normalized())
                report.record_success()
            except (UnicodeDecodeError, yaml.YAMLError, ValidationError, ValueError) as exc:
                report.record_skip(f"md:{rel_path}", str(exc))

        return results

    @staticmethod
    def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
        stripped = text.lstrip()
        if not stripped.startswith("---"):
            return {}, text
        parts = stripped.split("---", 2)
        if len(parts) < 3:
            raise ValueError("Unclosed YAML frontmatter delimiter")
        loaded = yaml.safe_load(parts[1]) or {}
        if not isinstance(loaded, dict):
            raise ValueError("Frontmatter must be a YAML mapping")
        return loaded, parts[2]


class CsvTicketLoader:
    REQUIRED_COLUMNS = {"ticket_id", "subject", "description", "created_at"}

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def load(self, report: IngestionReport) -> list[NormalizedDocument]:
        if not self.csv_path.exists():
            raise FatalIngestError(f"Tickets CSV not found: {self.csv_path}")

        results: list[NormalizedDocument] = []
        with self.csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = set(reader.fieldnames or [])
            missing = self.REQUIRED_COLUMNS - headers
            if missing:
                raise FatalIngestError(f"CSV missing required columns: {sorted(missing)}")

            for row_num, row in enumerate(reader, start=2):
                try:
                    raw_ticket = RawCsvTicket.model_validate(row)
                    results.append(raw_ticket.to_normalized())
                    report.record_success()
                except ValidationError as exc:
                    report.record_skip(f"csv:row-{row_num}", exc.errors()[0]["msg"])

        return results


class RestApiLoader:
    def __init__(self, base_url: str, token: str, timeout_s: float = 10.0) -> None:
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout_s,
        )

    @retry(
        retry=retry_if_exception_type(TransientRestError),
        stop=stop_after_attempt(4),
        wait=wait_exponential_jitter(initial=0.5, max=8.0),
        reraise=True,
    )
    def _fetch_page(self, page: int) -> dict[str, Any]:
        try:
            response = self._client.get("/records", params={"page": page, "limit": 100})
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            raise TransientRestError(f"Network error on page {page}: {exc}") from exc

        if response.status_code in (401, 403):
            raise FatalIngestError(f"REST API auth failed ({response.status_code})")
        if response.status_code == 429 or response.status_code >= 500:
            raise TransientRestError(f"Transient HTTP {response.status_code} on page {page}")

        try:
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPStatusError, ValueError) as exc:
            raise FatalIngestError(f"Invalid REST response on page {page}: {exc}") from exc

        if not isinstance(payload, dict) or "items" not in payload or "has_more" not in payload:
            raise FatalIngestError(f"Malformed REST pagination contract on page {page}")

        return payload

    def load(self, report: IngestionReport) -> list[NormalizedDocument]:
        results: list[NormalizedDocument] = []
        page = 1
        while True:
            payload = self._fetch_page(page)
            for idx, item in enumerate(payload["items"]):
                try:
                    raw_rec = RawApiRecord.model_validate(item)
                    results.append(raw_rec.to_normalized())
                    report.record_success()
                except ValidationError as exc:
                    report.record_skip(f"api:page-{page}:item-{idx}", exc.errors()[0]["msg"])

            if not payload["has_more"]:
                break
            page += 1

        return results
