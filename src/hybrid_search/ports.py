"""Ports: the interfaces (typing.Protocol) that ingestion, retrieval and services depend on.

Adapters in adapters/ implement them. This module must stay free of heavy imports
(model libraries, qdrant_client), so depending on a port never loads an implementation.
"""

from typing import Protocol


class TokenCounter(Protocol):
    """Counts the tokens a text takes in the embedding model's input."""

    def count(self, text: str) -> int:
        """Return the number of tokens in text, special tokens included, without truncation."""
        ...
