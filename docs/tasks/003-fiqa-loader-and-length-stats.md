# Task 003 — FiQA download, corpus loader and token length stats

Status: Approved 2026-12-23 (P5-D12, P5-D13)
Branch: feat/fiqa-loader-and-stats (you may split into 003a / 003b if the diff is over 150 lines)
Mode: Plan first, then Manual. The Tech Lead reviews the data flow and the key blocks.

## Goal
Start the offline ingestion path and measure FiQA document lengths in bge-small tokens,
so decision D8 (chunking or not) is made from real numbers.

## In scope
1. Download (src/hybrid_search/ingestion/download.py)
   - Download the official BEIR FiQA zip
     (https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/fiqa.zip) into data/
     and unzip it. Use the Python standard library (no new dependency for this).
   - Idempotent: if the files are already there, do nothing.
   - If BEIR publishes a checksum for this file, verify it; otherwise say so in the PR.
   - data/ is gitignored: the dataset is never committed (license rule in docs/PRD.md).
   - Add data_dir to config.py (default "data").
2. Loader (src/hybrid_search/ingestion/loader.py)
   - A generator that reads corpus.jsonl one line at a time and yields Document
     (_id -> doc_id, title, text). A malformed line raises an error that names the line number.
3. Token counting
   - A TokenCounter port (typing.Protocol): count(text) -> int.
   - An adapter in adapters/ that uses the bge-small-en-v1.5 tokenizer through the
     `tokenizers` library (approved in P5-D12). Count special tokens; no truncation.
     If loading the tokenizer needs another package, ask before adding it.
4. Length stats (src/hybrid_search/ingestion/length_stats.py)
   - A pure function: list of token counts + limit (512) -> stats: count, median, p95, max,
     share over the limit. Document the percentile method so results are deterministic.
   - A command (python -m ...) that runs download + loader + counter + stats, prints the
     report, and writes it to docs/data/fiqa-length-stats.md (numbers + dataset source credit).
5. Tests
   - Unit tests with a tiny corpus.jsonl fixture and a fake token counter: no network,
     no model download. Cover: field mapping, malformed line, stats on a known list,
     share over the limit, empty input.
   - The real tokenizer test, if any, is marked @pytest.mark.integration.
6. docs/status.md updated.

## Out of scope
Embeddings, Qdrant, chunking (only if the measured numbers require it, in a later task),
queries and qrels loading (evaluation task).

## Acceptance criteria
- uv run pytest · uv run ruff check . · uv run ruff format --check . · uv run mypy: all clean.
- The command runs on the Tech Lead's machine and writes docs/data/fiqa-length-stats.md.
- The PR states the measured share over 512 tokens and what it means for D8
  (< 5 %: no chunking; >= 5 %: recursive chunking for long documents).
