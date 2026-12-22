# Task 002 — Config + domain models

Status: Approved 2026-12-22 (Tech Lead approved the Claude Code plan as this brief)
Split into two PRs to keep each diff small:
- 002a — branch feat/config: dependencies + config.py
- 002b — branch feat/domain-models: domain Pydantic models

## Goal
Add the two foundations every later layer imports: typed settings from env vars, and the
domain models from docs/architecture.md. No retrieval logic, no Qdrant, no API routes.

## Dependencies (approved)
- pydantic>=2: validated models for data that crosses boundaries (rejected: dataclasses, no validation).
- pydantic-settings>=2: typed settings from env vars / .env (rejected: os.environ + manual casts).
- mypy plugin pydantic.mypy (ships with pydantic).

## 002a — config.py
Settings(BaseSettings), env_file=".env", extra="ignore":
qdrant_url, qdrant_api_key (SecretStr | None, empty string -> None), qdrant_collection="fiqa",
embedding_model, reranker_model, rrf_k (>0, default 60), rerank_depth (>0, default 50).
Defaults equal .env.example. get_settings() cached with lru_cache.
Tests: defaults, env override + cast, invalid values rejected, key hidden in repr, cache.

## 002b — domain/models.py (frozen models)
- SearchMode (StrEnum): bm25, dense, hybrid, hybrid_rerank
- Document(doc_id non-empty, text, title="")
- Chunk(doc_id, chunk_id non-empty, text, n_tokens >= 0)
- SearchFilters(max_tokens > 0 | None)
- SearchRequest(query stripped, length 1..500; mode=hybrid; top_k 1..50 = 10;
  rerank_depth 1..100 = 50; filters | None), extra="forbid"
  query max_length=500 is a security limit: it protects the embedding model from huge inputs.
- RetrieverRanks(bm25, dense: 1-based int | None)
- SearchResult(doc_id, chunk_id, text, score, ranks)
- StageTimings(embed, dense, sparse, fusion, rerank: float >= 0 | None; total: float >= 0)
- SearchResponse(mode, results, timings_ms)
Tests: defaults, query validation (empty, whitespace-only, 501 chars rejected; 500 accepted),
enum/bounds/extra rejected (top_k 0 and 51), Chunk validation, frozen,
JSON dump matches the API contract shape.
Tech Lead review 2026-12-22: query max 500 and top_k 1..50 confirmed; SearchFilters,
extra="forbid", StageTimings None for stages not run, and the JSON contract test accepted.

## Out of scope
chunk_id format, point-id derivation, ports, routes, services.
Open for later (service task): request rerank_depth default duplicates RERANK_DEPTH.

## Acceptance criteria
uv run pytest, uv run ruff check ., uv run ruff format --check ., uv run mypy: all clean.
