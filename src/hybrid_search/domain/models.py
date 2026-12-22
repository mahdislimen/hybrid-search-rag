"""Domain models shared by ingestion, retrieval, services and the API (docs/architecture.md)."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NonEmptyStr = Annotated[str, StringConstraints(min_length=1)]
# Strip first, then check length: "   " is empty, and the 500-char cap protects the embedder
# from huge inputs (security limit approved by the Tech Lead).
QueryStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Millis = Annotated[float, Field(ge=0)]


class _Frozen(BaseModel):
    """Base for immutable models: values passed between stages cannot be changed by accident."""

    model_config = ConfigDict(frozen=True)


class SearchMode(StrEnum):
    """Retrieval mode chosen by the client."""

    bm25 = "bm25"
    dense = "dense"
    hybrid = "hybrid"
    hybrid_rerank = "hybrid_rerank"


class Document(_Frozen):
    """A source document from the corpus (one FiQA answer)."""

    doc_id: NonEmptyStr
    text: str
    title: str = ""


class Chunk(_Frozen):
    """A piece of a document that is indexed and retrieved; mirrors the Qdrant payload."""

    doc_id: NonEmptyStr
    chunk_id: NonEmptyStr
    text: str
    n_tokens: int = Field(ge=0)


class SearchFilters(_Frozen):
    """Optional metadata filters for a search."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_tokens: int | None = Field(default=None, gt=0)


class SearchRequest(_Frozen):
    """Body of POST /search."""

    # forbid: a misspelled field (e.g. "topk") fails loudly instead of being silently ignored.
    model_config = ConfigDict(frozen=True, extra="forbid")

    query: QueryStr
    mode: SearchMode = SearchMode.hybrid
    top_k: int = Field(default=10, ge=1, le=50)
    rerank_depth: int = Field(default=50, ge=1, le=100)
    filters: SearchFilters | None = None


class RetrieverRanks(_Frozen):
    """1-based rank of a result in each retriever; None if that retriever did not return it."""

    bm25: int | None = Field(default=None, ge=1)
    dense: int | None = Field(default=None, ge=1)


class SearchResult(_Frozen):
    """One ranked hit returned to the client."""

    doc_id: NonEmptyStr
    chunk_id: NonEmptyStr
    text: str
    score: float
    ranks: RetrieverRanks = RetrieverRanks()


class StageTimings(_Frozen):
    """Latency per stage in milliseconds; None means the stage did not run in this mode."""

    embed: Millis | None = None
    dense: Millis | None = None
    sparse: Millis | None = None
    fusion: Millis | None = None
    rerank: Millis | None = None
    total: Millis


class SearchResponse(_Frozen):
    """Body returned by POST /search."""

    mode: SearchMode
    results: list[SearchResult]
    timings_ms: StageTimings
