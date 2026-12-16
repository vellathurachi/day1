import logging

from atlas_copilot.config import IngestSettings
from atlas_copilot.ingest.loaders import CsvTicketLoader, MarkdownLoader, RestApiLoader
from atlas_copilot.ingest.quality import CorpusQualityGate, IngestionReport
from atlas_copilot.ingest.schemas import NormalizedDocument

logger = logging.getLogger(__name__)


def run_ingestion(
    settings: IngestSettings,
) -> tuple[list[NormalizedDocument], IngestionReport]:
    report = IngestionReport()

    md_docs = MarkdownLoader(settings.docs_dir).load(report)
    csv_docs = CsvTicketLoader(settings.tickets_csv).load(report)
    api_docs = RestApiLoader(
        base_url=settings.api_base_url,
        token=settings.api_token.get_secret_value(),
        timeout_s=settings.request_timeout_s,
    ).load(report)

    all_docs = [*md_docs, *csv_docs, *api_docs]
    gate = CorpusQualityGate(max_error_rate=settings.max_error_rate)
    clean_docs = gate.validate_and_dedupe(all_docs, report)

    settings.output_corpus_path.parent.mkdir(parents=True, exist_ok=True)
    with settings.output_corpus_path.open("w", encoding="utf-8") as out:
        for doc in clean_docs:
            out.write(doc.model_dump_json() + "\n")

    for err in report.errors:
        logger.warning("Skipped record: %s", err)

    return clean_docs, report
