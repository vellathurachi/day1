from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class IngestSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ATLAS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    docs_dir: Path = Path("data/docs")
    tickets_csv: Path = Path("data/tickets.csv")
    api_base_url: str = "https://example.com"
    api_token: SecretStr = SecretStr("")
    request_timeout_s: float = 10.0
    max_retries: int = 3
    max_error_rate: float = 0.10
    output_corpus_path: Path = Path("data/processed/corpus.jsonl")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ATLAS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Day 4 API settings ---
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    ingest_concurrency: int = 5
    ingest_max_retries: int = 3
    ingest_timeout_seconds: float = 10.0

    # --- Day 5 LLM settings ---
    llm_api_key: str = ""
    llm_base_url: str = "https://openai.com"
    llm_model: str = "gpt-4o-mini"
    llm_timeout_seconds: float = 15.0
    llm_max_retries: int = 2
    llm_max_tokens: int = 300
    llm_max_cost_usd: float = 0.02
    llm_input_cost_per_1k: float = 0.00015
    llm_output_cost_per_1k: float = 0.00060
    telemetry_path: Path = Path("data/telemetry/llm_calls.jsonl")
