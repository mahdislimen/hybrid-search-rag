"""Application settings, read from environment variables and an optional .env file.

This is the only module allowed to hold default URLs and model names (CLAUDE.md section 5).
"""

from functools import lru_cache

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings. Each field maps to the upper-case env var of the same name."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    qdrant_url: str = "http://localhost:6333"
    # SecretStr hides the value in repr() and logs, so the key cannot leak by accident.
    qdrant_api_key: SecretStr | None = None
    qdrant_collection: str = "fiqa"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    rrf_k: int = Field(default=60, gt=0)
    rerank_depth: int = Field(default=50, gt=0)

    @field_validator("qdrant_api_key", mode="before")
    @classmethod
    def _empty_key_is_none(cls, value: object) -> object:
        # .env.example ships "QDRANT_API_KEY=" (empty): treat it as "no key", not as "".
        return None if value == "" else value


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings, built once on first call."""
    return Settings()
