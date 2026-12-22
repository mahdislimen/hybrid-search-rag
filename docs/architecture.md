# Architecture — Hybrid Search RAG (P1 Design)

Status: Approved 2026-12-21 (built from approved decisions P5-D1 to P5-D8)

## Decisions summary
| # | Decision | Choice |
|---|---|---|
| D1 | Dataset | BEIR FiQA (non-commercial, not committed, credited) |
| D2 | Scope | Retrieval only, no LLM |
| D3 | Metrics | recall@10, nDCG@10, MRR, p50/p95 latency |
| D4 | NFRs | p95 < 300 ms (no rerank), < 1.5 s (rerank), < 2-3 GB RAM on the VPS |
| D5 | Search stack | Qdrant (dense + sparse), own RRF, Qdrant fusion as cross-check |
| D6 | Embeddings | bge-small-en-v1.5 (384), challenger arctic-embed-m-v2.0 |
| D7 | Reranker | ms-marco-MiniLM-L-6-v2, challenger mxbai-rerank-xsmall-v1, depth 20 vs 50 |
| D8 | Chunking | Measure first; none if < 5 % docs > 512 tokens, else recursive (~400 / overlap ~50); doc_id + chunk_id from day one |

## Two paths
1. Offline ingestion (laptop GPU): load FiQA -> measure lengths -> chunk -> embed dense + compute sparse BM25-style -> upsert into Qdrant -> snapshot.
2. Online query (VPS CPU): API -> SearchService -> mode router -> retrievers (dense, sparse) -> RRF -> optional rerank -> doc-level dedup -> response.

```mermaid
flowchart TB
    subgraph OFF["Offline ingestion (laptop GPU)"]
        L[loader] --> S[length_stats] --> C[Chunker]
        C --> E[Embedder: dense 384]
        C --> SP[SparseEncoder: BM25-style]
        E & SP --> U[upsert] --> QD1[(Qdrant: fiqa)] --> SNAP[snapshot]
    end
    SNAP -. restore .-> QD2
    subgraph ON["Online query (VPS CPU)"]
        UI[Angular UI] --> API[POST /search] --> SVC[SearchService]
        SVC --> D[dense retriever] & B[sparse retriever]
        D & B --> QD2[(Qdrant)]
        D & B --> F[RRF fusion] --> R[Reranker top 20/50] --> DD[dedup by doc_id] --> RESP[JSON response]
    end
```

## Package layout (src/hybrid_search/)
- main.py — FastAPI app factory
- config.py — pydantic-settings (EMBEDDING_MODEL, RERANKER_MODEL, QDRANT_URL, RRF_K, RERANK_DEPTH, DATA_DIR, ...)
- ports.py — every port (typing.Protocol), no heavy imports
- commands/ — CLI composition roots (python -m ...), e.g. fiqa_length_stats.py
- api/ — routes: POST /search, GET /health
- services/search_service.py — orchestrates a search for a given mode, measures stage latencies
- domain/ — Pydantic models: Document, Chunk, SearchRequest, SearchResult, SearchResponse
- ingestion/ — download.py, loader.py, length_stats.py, chunker.py (Chunker: NoChunker, RecursiveChunker), pipeline.py
- retrieval/ — dense.py, sparse.py, fusion.py (own RRF), rerank.py, dedup.py
- adapters/ — implementations of the ports in ports.py: hf_tokenizer.py (TokenCounter), embedder (bge), reranker (cross-encoder), qdrant_store.py
- eval/ (repo root) — load queries + qrels, run each mode through SearchService, write the metrics table (CSV + Markdown)

## Ports (typing.Protocol)
Embedder.embed_documents / embed_query · SparseEncoder.encode · Reranker.rerank(query, candidates) · VectorStore.upsert / search_dense / search_sparse / search_fused · Chunker.split(document) · TokenCounter.count(text)

## Qdrant data model
Collection `fiqa`: named dense vector `dense` (384, cosine) + sparse vector `bm25` (IDF modifier).
Point payload: doc_id, chunk_id, text, n_tokens. Point id is derived from chunk_id (idempotent re-ingestion).

## API contract
POST /search
- Request: { query: str, mode: "bm25" | "dense" | "hybrid" | "hybrid_rerank", top_k: int = 10, rerank_depth: int = 50, filters?: { max_tokens?: int } }
- Response: { mode, results: [ { doc_id, chunk_id, text, score, ranks: { bm25?: int, dense?: int } } ], timings_ms: { embed, dense, sparse, fusion, rerank, total } }

GET /health -> { status, qdrant, models_loaded }

## RRF
score(d) = sum over retrievers of 1 / (k + rank(d)), with k = 60 by default (configurable).

## Runtime topology
docker-compose: qdrant + api (models cached in a volume). Frontend: Angular static hosting calling the API. VPS: Caddy reverse proxy + rate limit. The index is built on the laptop and moved as a Qdrant snapshot.

## Evaluation outputs
One table: bm25, dense, hybrid, hybrid+rerank@20, hybrid+rerank@50 (+ optional OpenSearch BM25 stretch and embedding/reranker challengers): recall@10, nDCG@10, MRR, p50/p95 per stage.
