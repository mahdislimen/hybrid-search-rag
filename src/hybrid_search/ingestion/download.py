"""Download and unzip the BEIR FiQA dataset into the data directory (standard library only)."""

import hashlib
import logging
import zipfile
from pathlib import Path
from urllib.request import urlopen

logger = logging.getLogger(__name__)

_CHUNK_BYTES = 1024 * 1024
_TIMEOUT_S = 60


class ChecksumError(Exception):
    """The downloaded file does not match the MD5 published by BEIR."""

    def __init__(self, expected: str, actual: str) -> None:
        super().__init__(f"MD5 mismatch: expected {expected}, got {actual}")
        self.expected = expected
        self.actual = actual


def ensure_fiqa(data_dir: Path, url: str, md5: str) -> Path:
    """Make sure FiQA is unzipped in data_dir/fiqa and return that directory.

    Idempotent: if corpus.jsonl is already there, nothing is downloaded.
    """
    dataset_dir = data_dir / "fiqa"
    if (dataset_dir / "corpus.jsonl").exists():
        logger.info("FiQA already present in %s, skipping download", dataset_dir)
        return dataset_dir

    data_dir.mkdir(parents=True, exist_ok=True)
    zip_path = data_dir / "fiqa.zip"
    _download_verified(url, zip_path, md5)
    logger.info("Extracting %s", zip_path)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(data_dir)  # the zip contains a top-level fiqa/ folder
    return dataset_dir


def _download_verified(url: str, target: Path, md5: str) -> None:
    # Write to .part first and rename only after the checksum matches,
    # so an interrupted or corrupt download never looks like a valid file.
    part = target.with_name(target.name + ".part")
    digest = hashlib.md5()  # integrity check against BEIR's published value, not security
    logger.info("Downloading %s", url)
    with urlopen(url, timeout=_TIMEOUT_S) as response, part.open("wb") as out:
        while chunk := response.read(_CHUNK_BYTES):
            digest.update(chunk)
            out.write(chunk)
    actual = digest.hexdigest()
    if actual != md5:
        part.unlink()
        raise ChecksumError(md5, actual)
    part.replace(target)
