"""Unit tests for ingestion.download.ensure_fiqa: a local zip via file:// URL, no network."""

import hashlib
import zipfile
from pathlib import Path

import pytest

from hybrid_search.ingestion import download
from hybrid_search.ingestion.download import ChecksumError, ensure_fiqa


@pytest.fixture
def fake_zip(tmp_path: Path) -> tuple[str, str]:
    """A zip shaped like BEIR's fiqa.zip; returns (file:// url, md5)."""
    zip_path = tmp_path / "remote" / "fiqa.zip"
    zip_path.parent.mkdir()
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("fiqa/corpus.jsonl", '{"_id": "1", "text": "a"}\n')
        archive.writestr("fiqa/queries.jsonl", '{"_id": "q1", "text": "q"}\n')
    return zip_path.as_uri(), hashlib.md5(zip_path.read_bytes()).hexdigest()


def test_downloads_verifies_and_extracts(tmp_path: Path, fake_zip: tuple[str, str]) -> None:
    url, md5 = fake_zip
    data_dir = tmp_path / "data"
    dataset_dir = ensure_fiqa(data_dir, url, md5)
    assert dataset_dir == data_dir / "fiqa"
    assert (dataset_dir / "corpus.jsonl").read_text("utf-8").startswith('{"_id": "1"')
    assert not (data_dir / "fiqa.zip.part").exists()


def test_second_call_does_not_download(
    tmp_path: Path, fake_zip: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    url, md5 = fake_zip
    data_dir = tmp_path / "data"
    ensure_fiqa(data_dir, url, md5)

    def no_network(*args: object, **kwargs: object) -> None:
        raise AssertionError("urlopen must not be called when the dataset is present")

    monkeypatch.setattr(download, "urlopen", no_network)
    assert ensure_fiqa(data_dir, url, md5) == data_dir / "fiqa"


def test_checksum_mismatch_leaves_nothing(tmp_path: Path, fake_zip: tuple[str, str]) -> None:
    url, _ = fake_zip
    data_dir = tmp_path / "data"
    with pytest.raises(ChecksumError, match="expected 0{32}"):
        ensure_fiqa(data_dir, url, "0" * 32)
    assert list(data_dir.iterdir()) == []  # no .part, no zip, no extracted corpus
