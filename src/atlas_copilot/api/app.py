import asyncio
from datetime import UTC, datetime

import httpx
from fastapi import FastAPI, HTTPException

from atlas_copilot import __version__
from atlas_copilot.api.schemas import (
    DocumentsResponse,
    DocumentSummary,
    HealthResponse,
    IngestItemError,
    IngestRequest,
    IngestResponse,
)
from atlas_copilot.api.service import fetch_url_bounded
from atlas_copilot.config import Settings

settings = Settings()

app = FastAPI(
    title="Atlas Copilot API",
    version=__version__,
    description="Async ingestion and document service for Atlas Copilot.",
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        timestamp=datetime.now(UTC),
    )


@app.post("/ingest", response_model=IngestResponse)
async def ingest(payload: IngestRequest) -> IngestResponse:
    if not payload.urls and not payload.include_local:
        raise HTTPException(
            status_code=422,
            detail="Provide at least one URL or set include_local=True.",
        )

    semaphore = asyncio.Semaphore(settings.ingest_concurrency)
    errors: list[IngestItemError] = []
    ingested = 0

    async with httpx.AsyncClient() as client:
        tasks = [
            fetch_url_bounded(
                client=client,
                url=str(url),
                semaphore=semaphore,
                max_retries=settings.ingest_max_retries,
                timeout=settings.ingest_timeout_seconds,
            )
            for url in payload.urls
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    for url, result in zip(payload.urls, results, strict=True):
        if isinstance(result, Exception):
            errors.append(IngestItemError(source=str(url), reason=str(result)))
        else:
            # TODO: Pass `result` into your Day 3 normalizer & append to corpus.jsonl
            ingested += 1

    if payload.include_local:
        # Offload synchronous Day 3 disk pipeline to a worker thread
        # local_result = await asyncio.to_thread(run_day3_pipeline, settings)
        pass

    return IngestResponse(
        ingested_count=ingested,
        skipped_count=len(errors),
        errors=errors,
    )


@app.get("/documents", response_model=DocumentsResponse)
async def get_documents() -> DocumentsResponse:
    # TODO: Read records from your Day 3 corpus.jsonl via asyncio.to_thread()
    items: list[DocumentSummary] = []
    return DocumentsResponse(total=len(items), items=items)
