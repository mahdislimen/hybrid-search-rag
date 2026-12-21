# PRD — Hybrid Search RAG (P0 Discovery)

Status: Approved 2026-12-18 (P5-D1 to P5-D4)

## Problem
A fintech knowledge base (tens of thousands of finance answers). Keyword search (BM25) fails on paraphrases; vector search fails on exact terms and codes. Goal: hybrid search (BM25-style sparse + dense, fused with RRF, then reranked) measured on a labeled test set.

## Dataset (P5-D1)
BEIR FiQA-2018: ~57.6k documents, test queries with relevance labels (qrels). Fallback: SciFact.
License note: the original FiQA source states the data is for non-commercial use; the BEIR paper does not report a license. Our use is non-commercial (learning + portfolio demo). Rules: do not commit the dataset to the repo (download script instead), credit the source in README and UI, label the demo "non-commercial / educational".

## User stories
- US1 Support agent: type a question, get the top 10 answers (text, score, source) within the latency target.
- US2 Support agent: find answers with different words; hybrid beats BM25 on recall@10.
- US3 Engineer: choose mode bm25 / dense / hybrid / hybrid_rerank (API parameter + UI selector).
- US4 Engineer: see why a result was returned (its rank in BM25 and in dense).
- US5 Tech Lead: one command produces the comparison table (recall@10, nDCG@10, MRR, p50/p95 latency).
- US6 Visitor: live demo URL, example questions, rate limit.

## Scope (P5-D2)
In: ingestion (load -> chunk -> embed -> index), 4 query modes, evaluation script, FastAPI endpoint, simple Angular UI, simple metadata filter, Docker Compose, tests, CI, deployment, README with numbers.
Out: LLM generation (later project), auth / multi-tenant, query rewriting.
Reason for no LLM: evaluate retrieval in isolation; $0 runtime cost.

## Metrics (P5-D3)
Main: recall@10, nDCG@10. Also: MRR, p50/p95 latency per mode and per stage.

## NFR targets (P5-D4, to confirm by measurement)
- p95 < 300 ms without rerank; p95 < 1.5 s with rerank (top 20-50 only), on the VPS (CPU).
- Ingestion on the laptop GPU (GTX 1650); the index snapshot is moved to the VPS.
- Reproducible: docker compose up + one ingestion command.
- < 2-3 GB RAM for the whole project on the VPS.

## Done when
Comparison table for all modes · live demo · one-command Docker · green tests + CI · README with architecture, numbers, trade-offs and what failed · interview kit.

## Risks
Slow reranker on CPU · VPS RAM · dataset license (see above).

## Design decisions (P1)
- P5-D5 Search stack — Approved 2026-12-18: Qdrant only (dense + sparse BM25-style vectors). RRF implemented in our own code (retrieval/fusion.py); Qdrant built-in fusion used as a cross-check. OpenSearch BM25 as a laptop-only stretch benchmark. Reason: VPS RAM budget (10 demos on ~8 GB); RRF must be visible for learning.
- P5-D6 Embedding model — Approved 2026-12-21: bge-small-en-v1.5 (384 dims) by default, behind an Embedder interface. Challenger: snowflake-arctic-embed-m-v2.0, kept only if the measured gain on FiQA is clear and p95 stays < 300 ms without rerank.
- P5-D7 Reranker model — Approved 2026-12-21: ms-marco-MiniLM-L-6-v2 by default, behind a Reranker interface. Challenger: mxbai-rerank-xsmall-v1. Measure rerank depth top 20 vs top 50. Rule: p95 with rerank < 1.5 s on CPU and a visible nDCG@10 gain over hybrid.
- P5-D8 Chunking — Approved 2026-12-21: measure token lengths first; no chunking if < 5 % of docs exceed 512 tokens, else recursive chunking (~400 tokens, overlap ~50) for long docs. Data model carries doc_id + chunk_id from day one; doc-level dedup before metrics.
- P5-D9 CLAUDE.md — Approved 2026-12-21.
- Full architecture: docs/architecture.md (Approved 2026-12-21).
