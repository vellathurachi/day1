import asyncio
from pathlib import Path

from atlas_copilot.api.schemas import CallTelemetry


def _write_record(path: Path, record: CallTelemetry) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(record.model_dump_json() + "\n")


async def persist_telemetry(path: Path, record: CallTelemetry) -> None:
    await asyncio.to_thread(_write_record, path, record)
