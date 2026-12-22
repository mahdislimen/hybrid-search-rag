"""Measure FiQA document lengths in embedding-model tokens and write the D8 report.

Usage: uv run python -m hybrid_search.commands.fiqa_length_stats [--output PATH]
"""

import argparse
import logging
from pathlib import Path

from hybrid_search.adapters.hf_tokenizer import HFTokenCounter
from hybrid_search.config import get_settings
from hybrid_search.ingestion.download import ensure_fiqa
from hybrid_search.ingestion.length_stats import compute_length_stats, measure, render_report
from hybrid_search.ingestion.loader import iter_corpus

logger = logging.getLogger(__name__)

DEFAULT_OUTPUT = Path("docs/data/fiqa-length-stats.md")


def main(argv: list[str] | None = None) -> None:
    """Download FiQA if needed, count tokens per document, print and write the report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    settings = get_settings()
    dataset_dir = ensure_fiqa(settings.data_dir, settings.fiqa_url, settings.fiqa_md5)
    counter = HFTokenCounter(settings.embedding_model)
    logger.info("Counting tokens with %s", settings.embedding_model)
    counts = measure(iter_corpus(dataset_dir / "corpus.jsonl"), counter)
    report = render_report(compute_length_stats(counts), tokenizer=settings.embedding_model)

    print(report)  # CLI output
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    logger.info("Report written to %s", args.output)


if __name__ == "__main__":
    main()
