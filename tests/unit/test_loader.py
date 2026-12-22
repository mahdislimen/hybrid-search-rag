"""Unit tests for ingestion.loader.iter_corpus (tiny fixture, no network)."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from hybrid_search.domain import Document
from hybrid_search.ingestion.loader import CorpusFormatError, iter_corpus

FIXTURE = Path(__file__).parent.parent / "fixtures" / "fiqa_corpus_tiny.jsonl"


def test_maps_beir_fields_to_document() -> None:
    docs = list(iter_corpus(FIXTURE))
    assert [d.doc_id for d in docs] == ["3", "31", "56"]
    assert docs[1] == Document(
        doc_id="31", title="ETF basics", text="An ETF is a fund that trades on an exchange."
    )
    assert docs[2].title == ""  # missing title defaults to empty
    assert "—" in docs[2].text  # read as UTF-8


def test_is_lazy_iterator() -> None:
    docs = iter_corpus(FIXTURE)
    assert isinstance(docs, Iterator)
    assert next(docs).doc_id == "3"


def test_blank_lines_are_skipped(tmp_path: Path) -> None:
    path = tmp_path / "corpus.jsonl"
    path.write_text('{"_id": "1", "text": "a"}\n\n   \n{"_id": "2", "text": "b"}\n', "utf-8")
    assert [d.doc_id for d in iter_corpus(path)] == ["1", "2"]


@pytest.mark.parametrize(
    "bad_line",
    [
        "{not json",  # invalid JSON
        '{"title": "t", "text": "no id"}',  # missing _id
        '{"_id": "", "text": "empty id"}',  # empty doc_id (Document validation)
        '["a", "list"]',  # valid JSON, wrong shape
    ],
)
def test_malformed_line_names_line_number(tmp_path: Path, bad_line: str) -> None:
    path = tmp_path / "corpus.jsonl"
    path.write_text(f'{{"_id": "1", "text": "ok"}}\n{bad_line}\n', "utf-8")
    docs = iter_corpus(path)
    assert next(docs).doc_id == "1"  # lines before the bad one are still yielded
    with pytest.raises(CorpusFormatError, match=r"corpus\.jsonl:2:"):
        next(docs)
