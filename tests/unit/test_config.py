"""Unit tests for config.Settings: defaults, env overrides, validation, secrets."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from hybrid_search.config import Settings, get_settings

ENV_VARS = [
    "QDRANT_URL",
    "QDRANT_API_KEY",
    "QDRANT_COLLECTION",
    "EMBEDDING_MODEL",
    "RERANKER_MODEL",
    "RRF_K",
    "RERANK_DEPTH",
    "DATA_DIR",
    "FIQA_URL",
    "FIQA_MD5",
]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Isolate each test from the developer's shell env and from the settings cache."""
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def make_settings() -> Settings:
    # _env_file=None: ignore any local .env so tests only see what they set.
    return Settings(_env_file=None)  # type: ignore[call-arg]


def test_defaults_without_env() -> None:
    s = make_settings()
    assert s.qdrant_url == "http://localhost:6333"
    assert s.qdrant_api_key is None
    assert s.qdrant_collection == "fiqa"
    assert s.embedding_model == "BAAI/bge-small-en-v1.5"
    assert s.reranker_model == "cross-encoder/ms-marco-MiniLM-L-6-v2"
    assert s.rrf_k == 60
    assert s.rerank_depth == 50
    assert s.data_dir == Path("data")
    assert s.fiqa_url.endswith("/BEIR/datasets/fiqa.zip")
    assert s.fiqa_md5 == "17918ed23cd04fb15047f73e6c3bd9d9"


def test_env_overrides_and_casts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RRF_K", "30")
    monkeypatch.setenv("QDRANT_URL", "http://qdrant:6333")
    s = make_settings()
    assert s.rrf_k == 30
    assert s.qdrant_url == "http://qdrant:6333"


@pytest.mark.parametrize(("name", "value"), [("RRF_K", "0"), ("RERANK_DEPTH", "abc")])
def test_invalid_values_rejected(monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError):
        make_settings()


def test_empty_api_key_is_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QDRANT_API_KEY", "")
    assert make_settings().qdrant_api_key is None


def test_api_key_hidden_in_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QDRANT_API_KEY", "super-secret")
    s = make_settings()
    assert "super-secret" not in repr(s)
    assert s.qdrant_api_key is not None
    assert s.qdrant_api_key.get_secret_value() == "super-secret"


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()
