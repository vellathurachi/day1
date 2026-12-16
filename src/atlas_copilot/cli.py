import argparse
import sys

from atlas_copilot import __version__
from atlas_copilot.config import IngestSettings
from atlas_copilot.ingest.loaders import FatalIngestError
from atlas_copilot.ingest.pipeline import run_ingestion
from atlas_copilot.ingest.quality import QualityGateError


def _cmd_ingest() -> int:
    try:
        settings = IngestSettings()
        docs, report = run_ingestion(settings)
    except (FatalIngestError, QualityGateError) as exc:
        print(f"Ingestion failed: {exc}", file=sys.stderr)
        return 1

    print(
        f"Ingestion complete: {len(docs)} documents written to {settings.output_corpus_path} "
        f"(skipped={report.skipped_count}, duplicates={report.duplicates_removed})"
    )
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="atlas", description="Atlas Copilot CLI")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("ingest", help="Run the multi-source ingestion pipeline")

    args = parser.parse_args()
    if args.command == "ingest":
        sys.exit(_cmd_ingest())

    parser.print_help()


if __name__ == "__main__":
    main()
