"""Read a BEIR corpus.jsonl file into Document objects, one line at a time."""

import json
from collections.abc import Iterator
from pathlib import Path

from pydantic import ValidationError

from hybrid_search.domain import Document


class CorpusFormatError(ValueError):
    """A line of corpus.jsonl could not be parsed into a Document."""


# What a bad line can raise: invalid JSON, a missing key, JSON that is not an object
# (a list has no .get, a string index fails), or a field that Document rejects.
_LINE_ERRORS = (json.JSONDecodeError, KeyError, TypeError, AttributeError, ValidationError)


def iter_corpus(path: Path) -> Iterator[Document]:
    """Yield one Document per line of a BEIR corpus.jsonl (_id -> doc_id, title, text).

    A generator, so the whole corpus is never held in memory. Blank lines are skipped.
    Raises CorpusFormatError naming the file and line number of the first bad line.
    """
    with path.open(encoding="utf-8") as lines:
        for lineno, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                doc = Document(doc_id=raw["_id"], title=raw.get("title", ""), text=raw["text"])
            except _LINE_ERRORS as exc:
                raise CorpusFormatError(f"{path}:{lineno}: {exc!r}") from exc
            # Yield outside the try: errors raised by the caller's code are not relabelled.
            yield doc
