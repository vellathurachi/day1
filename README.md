# Atlas Copilot

An enterprise support-and-knowledge copilot that ingests tickets and documents, answers questions with citations, and acts through a team of agents behind a React front end.

## Prerequisites
- Python 3.12+
- [uv](https://astral.sh) package and project manager

## Setup
Clone the repository and sync the reproducible environment:

```bash
git clone <your-repo-url>
cd atlas-copilot
uv sync
```

## Usage
Verify the CLI entrypoint:

```bash
uv run atlas --version
```

## Development & Quality Checks
Run the linter, formatter, and test suite before committing:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## Architecture (Placeholder)
The codebase is structured under `src/atlas_copilot/` to separate upcoming layers:
- `api/` — HTTP/REST endpoints for client applications *(upcoming)*
- `ingestion/` — Ticket and document loaders and chunking pipelines *(upcoming)*
- `models/` — Typed domain models and schemas *(Day 2)*
- `agents/` — Multi-agent orchestration and citation workflows *(upcoming)*

## Day 3 — Ingestion Pipeline (`atlas.ingest`)
Loads Markdown docs, CSV tickets, and paginated REST records into a validated JSONL corpus.

- **Configure:** Copy `.env.example` to `.env` and set `ATLAS_API_BASE_URL` and `ATLAS_API_TOKEN`.
- **Run:** `uv run atlas ingest`
- **Output:** Normalized records written to `data/processed/corpus.jsonl`.

## Day 4 — Async API Service

Atlas Copilot exposes its ingestion and document catalog layer over HTTP via an asynchronous FastAPI service (`atlas_copilot.api:app`) with bounded concurrency (`asyncio.Semaphore`), exponential backoff retries, and validated Pydantic contracts.

### Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service liveness check returning status, package version, and UTC timestamp |
| `POST` | `/ingest` | Trigger bounded async ingestion for remote URLs and/or local Day 3 sources |
| `GET` | `/documents` | List ingested document summaries and metadata |
| `GET` | `/docs` | Interactive Swagger UI (OpenAPI schema available at `/openapi.json`) |

### Run Locally

```powershell
uv run uvicorn atlas_copilot.api:app --host 127.0.0.1 --port 8000 --reload
```

Verify the service:

```powershell
curl.exe http://127.0.0
```

### Run with Docker

Build the container image and run the service on port `8000`:

```powershell
docker build -t atlas-copilot:day4 .
docker run -d -p 8000:8000 --name atlas-api atlas-copilot:day4
```

Verify the containerized service and stop it when finished:

```powershell
curl.exe http://localhost:8000/health
docker stop atlas-api
docker rm atlas-api
```
