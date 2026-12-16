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
    api_token: SecretStr
    request_timeout_s: float = 10.0
    max_retries: int = 3
    max_error_rate: float = 0.10
    output_corpus_path: Path = Path("data/processed/corpus.jsonl")
