"""Smoke test: the package can be imported and exposes its version."""

import hybrid_search


def test_package_has_version() -> None:
    assert isinstance(hybrid_search.__version__, str)
    assert hybrid_search.__version__ != ""
