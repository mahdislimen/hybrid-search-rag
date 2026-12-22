# Task 001 — Project scaffold

Status: Approved
Branch: chore/project-scaffold
Mode: DELEGATE (boilerplate) — the Tech Lead reviews every file at map level.

## Goal
Create the empty skeleton of the project, so every later task has a clear place to go
and the quality tools (tests, lint, types) work from day one. No business logic yet.

## In scope
1. Python project managed by uv, package layout under src/hybrid_search/, Python pinned to 3.12 (.python-version).
2. Empty packages (each with an __init__.py that has a one-line docstring describing its role):
   api, services, domain, ingestion, retrieval, adapters.
3. Folders: tests/unit/, tests/integration/, eval/ (with a short README.md saying what goes there).
4. Dev dependencies only: pytest, ruff, mypy. No runtime dependency in this task.
5. Tool configuration in pyproject.toml:
   - ruff: line length 100, a sensible default rule set.
   - mypy: strict mode on src/.
   - pytest: testpaths = tests, register an "integration" marker, and skip it by default (-m "not integration").
6. One smoke test in tests/unit/ that imports hybrid_search and checks that __version__ exists.
7. .gitignore for Python, uv, IDE files, .env, data/ and model caches.
8. .env.example with placeholder keys only (no real values), commented.
9. Update CLAUDE.md section 8 (Commands) so the commands are real and tested.
10. Update docs/status.md: "Project scaffold" -> Implemented (and Tested if all checks pass).

## Out of scope
- Any runtime dependency (FastAPI, pydantic, qdrant-client, sentence-transformers...): later tasks.
- config.py, Docker, CI: later tasks.
- Any business logic.

## Acceptance criteria
- uv sync works on a clean clone.
- uv run pytest passes (1 test), and integration tests are skipped by default.
- uv run ruff check . and uv run ruff format --check . are clean.
- uv run mypy src is clean.
- Diff is small (target < 150 lines, uv.lock excluded).

## PR description
Follow CLAUDE.md section 4 (Where, Data flow, Key decision, Key snippet, How to verify, two questions).
