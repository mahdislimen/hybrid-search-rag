"""Unit tests for ingestion.length_stats: percentile method, stats, measure, report."""

from datetime import date
from pathlib import Path

import pytest

# tests/ has no __init__.py: pytest puts this folder on sys.path, so fakes imports directly.
from fakes import FakeTokenCounter

from hybrid_search.ingestion.length_stats import (
    LengthStats,
    compute_length_stats,
    measure,
    percentile,
    render_report,
)
from hybrid_search.ingestion.loader import iter_corpus
from hybrid_search.ports import TokenCounter

FIXTURE = Path(__file__).parent.parent / "fixtures" / "fiqa_corpus_tiny.jsonl"


def test_percentile_on_known_list() -> None:
    values = list(range(1, 21))  # 1..20
    assert percentile(values, 0.5) == 10.5  # even n: mean of the two middle values
    assert percentile(values, 0.95) == pytest.approx(19.05)  # pos = 19 * 0.95 = 18.05


def test_percentile_single_value() -> None:
    assert percentile([7], 0.5) == percentile([7], 0.95) == 7


def test_stats_sort_their_input() -> None:
    assert compute_length_stats([5, 1, 3]) == compute_length_stats([1, 3, 5])


def test_share_over_limit_is_strict() -> None:
    stats = compute_length_stats([511, 512, 513, 100])
    assert (stats.count, stats.max, stats.over_limit) == (4, 513, 1)  # 512 fits, 513 does not
    assert stats.share_over_limit == 0.25
    assert stats.median == 511.5


def test_empty_input_raises() -> None:
    with pytest.raises(ValueError, match="no token counts"):
        compute_length_stats([])


def test_measure_counts_title_and_text() -> None:
    counter: TokenCounter = FakeTokenCounter()  # also checks the fake matches the port
    counts = measure(iter_corpus(FIXTURE), counter)
    # doc 31: title "ETF basics" (2 words) + a 10-word text = 12; docs 3 and 56 have no title
    assert counts == [12, 12, 14]


def _stats(share: float) -> LengthStats:
    return LengthStats(
        count=100,
        median=120.0,
        p95=480.5,
        max=2000,
        limit=512,
        over_limit=round(share * 100),
        share_over_limit=share,
    )


@pytest.mark.parametrize(
    ("share", "verdict"),
    [(0.04, "no chunking"), (0.05, "recursive chunking")],
)
def test_report_has_numbers_verdict_and_credit(share: float, verdict: str) -> None:
    report = render_report(
        _stats(share), tokenizer="BAAI/bge-small-en-v1.5", today=date(2026, 12, 23)
    )
    assert "2026-12-23" in report
    assert "| p95 tokens | 480.5 |" in report
    assert f"({share:.2%})" in report
    assert verdict in report
    assert "BEIR" in report and "FiQA-2018" in report and "non-commercial" in report
