"""Token length statistics for a corpus, used to decide D8 (chunking or not)."""

import math
from collections.abc import Iterable, Sequence
from datetime import date

from pydantic import BaseModel, ConfigDict

from hybrid_search.domain import Document
from hybrid_search.ports import TokenCounter

TOKEN_LIMIT = 512  # D8: bge-small's max input length
CHUNKING_THRESHOLD = 0.05  # D8: chunk only if at least 5 % of documents exceed the limit


class LengthStats(BaseModel):
    """Summary of token counts; share_over_limit is a fraction in [0, 1]."""

    model_config = ConfigDict(frozen=True)

    count: int
    median: float
    p95: float
    max: int
    limit: int
    over_limit: int
    share_over_limit: float


def percentile(sorted_values: Sequence[int], q: float) -> float:
    """Percentile q (0..1) of an ascending, non-empty sequence.

    Method: linear interpolation between the closest ranks (numpy's default "linear",
    Excel PERCENTILE.INC, Hyndman-Fan type 7). pos = (n - 1) * q; the result lies between
    the values at floor(pos) and ceil(pos). q = 0.5 gives the usual median.
    """
    pos = (len(sorted_values) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def compute_length_stats(counts: Sequence[int], limit: int = TOKEN_LIMIT) -> LengthStats:
    """Count, median, p95, max and share strictly over the limit. Raises ValueError if empty."""
    if not counts:
        raise ValueError("no token counts")
    ordered = sorted(counts)
    over = sum(1 for c in ordered if c > limit)  # D8: "exceed 512", so 512 itself fits
    return LengthStats(
        count=len(ordered),
        median=percentile(ordered, 0.5),
        p95=percentile(ordered, 0.95),
        max=ordered[-1],
        limit=limit,
        over_limit=over,
        share_over_limit=over / len(ordered),
    )


def document_text(doc: Document) -> str:
    """The text that is measured (and later embedded): title on its own line, then the text."""
    return f"{doc.title}\n{doc.text}" if doc.title else doc.text


def measure(docs: Iterable[Document], counter: TokenCounter) -> list[int]:
    """Token count of each document, in input order."""
    return [counter.count(document_text(doc)) for doc in docs]


def d8_verdict(stats: LengthStats) -> str:
    """What the numbers mean for decision D8."""
    if stats.share_over_limit < CHUNKING_THRESHOLD:
        return "below 5 %: no chunking (each document is one chunk)"
    return "5 % or more: recursive chunking for long documents (~400 tokens, overlap ~50)"


def render_report(stats: LengthStats, *, tokenizer: str, today: date | None = None) -> str:
    """Markdown report with the numbers, the D8 verdict and the dataset credit."""
    day = (today or date.today()).isoformat()
    return f"""# FiQA token length stats

Generated {day} by `python -m hybrid_search.commands.fiqa_length_stats`.
Tokenizer: `{tokenizer}`, special tokens counted, no truncation.
Percentiles: linear interpolation between closest ranks (numpy "linear").

| Metric | Value |
|---|---|
| Documents | {stats.count:,} |
| Median tokens | {stats.median:.1f} |
| p95 tokens | {stats.p95:.1f} |
| Max tokens | {stats.max:,} |
| Over {stats.limit} tokens | {stats.over_limit:,} ({stats.share_over_limit:.2%}) |

**D8:** {stats.share_over_limit:.2%} of documents exceed {stats.limit} tokens,
{d8_verdict(stats)}.

## Source
FiQA-2018 (Maia et al., 2018) via the BEIR benchmark (Thakur et al., 2021),
https://github.com/beir-cellar/beir. Used for non-commercial, educational purposes only.
The dataset is downloaded by a script and is not part of this repository.
"""
