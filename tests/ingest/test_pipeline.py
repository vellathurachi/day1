from pathlib import Path

import httpx
import pytest
import respx
from pydantic import SecretStr

from atlas_copilot.config import IngestSettings
from atlas_copilot.ingest.loaders import FatalIngestError
from atlas_copilot.ingest.pipeline import run_ingestion
from atlas_copilot.ingest.quality import QualityGateError


@pytest.fixture
def sample_sources(tmp_path: Path) -> tuple[Path, Path, Path]:
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "guide.md").write_text(
        "---\ntitle: API Auth Guide\ntags: [auth, api]\nupdated_at: 2026-12-10T10:00:00Z\n---\n"
        "Use Bearer tokens in the Authorization header for all internal endpoints.",
        encoding="utf-8",
    )

    csv_path = tmp_path / "tickets.csv"
    csv_path.write_text(
        "ticket_id,subject,description,status,priority,created_at\n"
        "T-1,Valid ticket,Full detailed description of the issue.,OPEN,High,2026-12-11T10:00:00Z\n"
        "T-2,Malformed ticket,short,open,low,2026-12-11T11:00:00Z\n",
        encoding="utf-8",
    )

    out_path = tmp_path / "processed" / "corpus.jsonl"
    return docs_dir, csv_path, out_path


@respx.mock
def test_pipeline_recovers_from_429_and_skips_bad_csv_row(
    sample_sources: tuple[Path, Path, Path],
) -> None:
    docs_dir, csv_path, out_path = sample_sources

    route = respx.get("https://test.local")
    route.side_effect = [
        httpx.Response(429, json={"detail": "Rate limited"}),
        httpx.Response(
            200,
            json={
                "items": [
                    {
                        "id": "REC-9",
                        "title": "Service Runbook",
                        "body": "Restart worker pods if queue depth exceeds 5000 messages.",
                        "category": "Ops",
                        "updated_at": "2026-12-12T09:00:00Z",
                    }
                ],
                "has_more": False,
            },
        ),
    ]

    settings = IngestSettings(
        docs_dir=docs_dir,
        tickets_csv=csv_path,
        api_base_url="https://test.local",
        api_token=SecretStr("secret-token"),
        max_error_rate=0.30,
        output_corpus_path=out_path,
    )

    docs, report = run_ingestion(settings)

    assert route.call_count == 2
    assert len(docs) == 3
    assert report.valid_count == 3
    assert report.skipped_count == 1
    assert out_path.exists()
    assert len(out_path.read_text(encoding="utf-8").splitlines()) == 3


@respx.mock
def test_pipeline_halts_immediately_on_401_auth_error(
    sample_sources: tuple[Path, Path, Path],
) -> None:
    docs_dir, csv_path, out_path = sample_sources
    respx.get("https://test.local").mock(
        return_value=httpx.Response(401, json={"detail": "Unauthorized"})
    )

    settings = IngestSettings(
        docs_dir=docs_dir,
        tickets_csv=csv_path,
        api_base_url="https://test.local",
        api_token=SecretStr("bad-token"),
        output_corpus_path=out_path,
    )

    with pytest.raises(FatalIngestError, match="401"):
        run_ingestion(settings)

    assert not out_path.exists()


@respx.mock
def test_quality_gate_aborts_when_error_rate_exceeds_limit(
    sample_sources: tuple[Path, Path, Path],
) -> None:
    docs_dir, csv_path, out_path = sample_sources
    respx.get("https://test.local").mock(
        return_value=httpx.Response(200, json={"items": [], "has_more": False})
    )

    # 1 bad row out of 3 total records = 33.3% > 10% max_error_rate
    settings = IngestSettings(
        docs_dir=docs_dir,
        tickets_csv=csv_path,
        api_base_url="https://test.local",
        api_token=SecretStr("secret-token"),
        max_error_rate=0.10,
        output_corpus_path=out_path,
    )

    with pytest.raises(QualityGateError, match="exceeds threshold"):
        run_ingestion(settings)

    assert not out_path.exists()
