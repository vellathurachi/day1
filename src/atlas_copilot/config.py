from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ATLAS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Keep your existing Day 3 settings below ---
    # e.g., corpus_path: Path = Path("data/processed/corpus.jsonl")

    # --- Day 4 API settings ---
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    ingest_concurrency: int = 5
    ingest_max_retries: int = 3
    ingest_timeout_seconds: float = 10.0
