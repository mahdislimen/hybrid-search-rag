"""Fake port implementations for unit tests: deterministic, no network, no model download."""


class FakeTokenCounter:
    """TokenCounter that counts whitespace-separated words."""

    def count(self, text: str) -> int:
        """Return the number of words in text."""
        return len(text.split())
