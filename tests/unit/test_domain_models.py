"""Unit tests for the domain models: validation rules and the POST /search JSON contract."""

from typing import Any

import pytest
from pydantic import ValidationError

from hybrid_search.domain import (
    Chunk,
    RetrieverRanks,
    SearchFilters,
    SearchMode,
    SearchRequest,
    SearchResponse,
    SearchResult,
    StageTimings,
)


def test_search_request_defaults() -> None:
    req = SearchRequest(query="what is an ETF?")
    assert req.mode is SearchMode.hybrid
    assert (req.top_k, req.rerank_depth, req.filters) == (10, 50, None)


def test_query_is_stripped() -> None:
    assert SearchRequest(query="  etf fees  ").query == "etf fees"


def test_query_max_length_500_accepted() -> None:
    assert len(SearchRequest(query="a" * 500).query) == 500


@pytest.mark.parametrize("query", ["", "   ", "a" * 501])
def test_invalid_query_rejected(query: str) -> None:
    with pytest.raises(ValidationError):
        SearchRequest(query=query)


@pytest.mark.parametrize("top_k", [1, 50])
def test_top_k_bounds_accepted(top_k: int) -> None:
    assert SearchRequest(query="q", top_k=top_k).top_k == top_k


@pytest.mark.parametrize(
    "fields",
    [
        {"top_k": 0},
        {"top_k": 51},
        {"rerank_depth": 0},
        {"rerank_depth": 101},
        {"mode": "keyword"},
        {"topk": 5},  # unknown field: extra="forbid"
        {"filters": {"max_tokens": 0}},
        {"filters": {"min_tokens": 5}},  # unknown filter field
    ],
)
def test_invalid_request_fields_rejected(fields: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        SearchRequest.model_validate({"query": "q", **fields})


def test_mode_string_is_parsed() -> None:
    req = SearchRequest.model_validate({"query": "q", "mode": "hybrid_rerank"})
    assert req.mode is SearchMode.hybrid_rerank


def test_filters_max_tokens_optional() -> None:
    assert SearchFilters().max_tokens is None


@pytest.mark.parametrize(
    "fields",
    [{"doc_id": ""}, {"chunk_id": ""}, {"n_tokens": -1}],
)
def test_invalid_chunk_rejected(fields: dict[str, Any]) -> None:
    base = {"doc_id": "d1", "chunk_id": "d1#0", "text": "t", "n_tokens": 3}
    with pytest.raises(ValidationError):
        Chunk.model_validate({**base, **fields})


def test_models_are_frozen() -> None:
    req = SearchRequest(query="q")
    with pytest.raises(ValidationError):
        req.top_k = 5  # type: ignore[misc]


def test_search_response_json_matches_api_contract() -> None:
    response = SearchResponse(
        mode=SearchMode.dense,
        results=[
            SearchResult(
                doc_id="d1",
                chunk_id="d1#0",
                text="An ETF is a fund.",
                score=0.83,
                ranks=RetrieverRanks(dense=1),
            )
        ],
        timings_ms=StageTimings(embed=4.2, dense=11.0, total=16.5),
    )
    # Literal copy of the response shape in docs/architecture.md (API contract).
    assert response.model_dump(mode="json") == {
        "mode": "dense",
        "results": [
            {
                "doc_id": "d1",
                "chunk_id": "d1#0",
                "text": "An ETF is a fund.",
                "score": 0.83,
                "ranks": {"bm25": None, "dense": 1},
            }
        ],
        "timings_ms": {
            "embed": 4.2,
            "dense": 11.0,
            "sparse": None,
            "fusion": None,
            "rerank": None,
            "total": 16.5,
        },
    }
