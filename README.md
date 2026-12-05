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
