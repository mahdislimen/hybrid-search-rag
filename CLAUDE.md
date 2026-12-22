# CLAUDE.md — hybrid-search-rag

## 1. Project
Hybrid search (dense + sparse BM25-style + RRF fusion + cross-encoder rerank) on BEIR FiQA.
Retrieval only: there is NO LLM in this project.
Source of truth: docs/PRD.md (requirements) and docs/architecture.md (design). Read them before any task.

## 2. Roles
- Tech Lead (human): owns every decision, approves every plan, reviews every PR.
  He is learning AI engineering: understanding matters as much as working code.
- Claude Code (you): implements approved tasks only.

## 3. Workflow (mandatory)
1. Start every task in Plan Mode: list files to create/change, the approach, and the tests. Wait for approval.
2. One task = one branch (feat/..., fix/..., docs/..., test/..., chore/...) = one PR. Never commit to main.
3. Keep each diff small (target < 150 lines, lockfiles excluded). If bigger, propose to split the task.
4. Use Conventional Commits: feat:, fix:, docs:, test:, refactor:, chore:.
5. Task briefs live in docs/tasks/NNN-name.md. Implement only what the brief says. For anything else, ask.
6. At the end of each task, update docs/status.md (Proposed / Approved / Implemented / Tested / Deployed).

## 4. PR description: explain at map level
- Where: which layer (api, services, domain, ingestion, retrieval, adapters).
- Data flow: inputs and outputs, with types.
- Key decision: why this approach, which alternative was rejected.
- Key snippet: the 1-2 most important lines only.
- How to verify: exact commands.
- Two short questions for the Tech Lead to check understanding.

## 5. Architecture rules
- Layout: src/hybrid_search/{api,services,domain,ingestion,retrieval,adapters,commands}, plus
  config.py, ports.py, tests/ and eval/.
- Dependency direction: api -> services -> retrieval/ingestion -> ports (typing.Protocol).
  adapters/ implement the ports. retrieval/ and services/ never import qdrant_client or model libraries.
- ports.py holds every port and imports nothing heavy (no model libraries, no qdrant_client).
- Composition roots wire adapters to ports: main.py (API) and commands/ (CLI, python -m ...).
  Nothing else imports adapters/.
- Ports: Embedder, SparseEncoder, VectorStore, Reranker, Chunker, TokenCounter.
- All settings go through config.py (pydantic-settings, env vars). No hard-coded URLs, model names or secrets.
- Every stored point has doc_id and chunk_id. Point IDs are derived from chunk_id (idempotent ingestion).
- Metrics are computed at document level: deduplicate chunks by doc_id first.

## 6. Code style
- Python 3.12, type hints everywhere.
- Docstrings on public functions and classes. Comments explain WHY, not what.
- Pydantic models for data that crosses boundaries (API, domain).
- Use logging, not print (except CLI output).
- Prefer small, pure functions: they are easy to test.

## 7. Tests
- pytest. Unit tests use fake implementations of the ports: no network, no model download, no Qdrant.
- Tests that need real Qdrant or real models are marked @pytest.mark.integration and are not run by default.
- Every new behavior gets a test. Run the tests before opening a PR.

## 8. Commands
- Sync the environment: uv sync
- Unit tests: uv run pytest
- Integration tests (need Qdrant or real models): uv run pytest -m integration
- Lint: uv run ruff check .
- Format: uv run ruff format .   (check only: uv run ruff format --check .)
- Types: uv run mypy

## 9. Never
- Never commit secrets, .env files, tokens, datasets or model weights. FiQA is downloaded by a script.
- Never add a dependency without asking first (which one, why, and the alternative).
- Never change an approved decision in docs/ without the Tech Lead's approval.
- Never run destructive commands (rm -rf, git push --force, docker system prune) without asking.
- Never introduce a paid service.
