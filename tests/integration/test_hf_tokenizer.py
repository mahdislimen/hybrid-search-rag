"""Integration tests for HFTokenCounter with the real bge-small tokenizer (needs network once)."""

import pytest

from hybrid_search.adapters.hf_tokenizer import HFTokenCounter
from hybrid_search.config import get_settings

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def counter() -> HFTokenCounter:
    return HFTokenCounter(get_settings().embedding_model)


def test_counts_special_tokens(counter: HFTokenCounter) -> None:
    assert counter.count("hello world") == 4  # [CLS] hello world [SEP]


def test_long_text_is_not_truncated(counter: HFTokenCounter) -> None:
    # bge's tokenizer.json truncates at 512 by default: this guards the D8 measurement.
    assert counter.count("finance " * 2000) > 512
