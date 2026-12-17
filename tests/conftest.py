import copy
import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).parent.parent


@pytest.fixture
def good_script() -> dict:
    """A frozen script that passes every structural rule (the first axolotl pilot)."""
    return copy.deepcopy(json.loads((FIXTURES / "script_sample.json").read_text()))


@pytest.fixture(autouse=True)
def _fresh_source_texts():
    """verify keeps fetched source texts for the length of a run; tests must not share them."""
    from studio import verify
    verify._FETCHED.clear()
    yield
    verify._FETCHED.clear()


@pytest.fixture(autouse=True)
def _no_real_network(monkeypatch, tmp_path_factory):
    """No test reaches the network: the one HTTP session refuses every call, so an adapter a test forgot to fake
    fails loudly. The OpenAlex, Crossref and Wikipedia caches point at an empty folder, so a test never passes
    because of what a live run left in .cache/."""
    from studio import config
    from studio.sources import http

    def refuse(url, *a, **k):
        raise AssertionError(f"a test tried to reach the network: {url}")
    monkeypatch.setattr(http._session, "get", refuse)
    root = tmp_path_factory.mktemp("cache")
    for name in ("OPENALEX_CACHE", "CROSSREF_CACHE", "WIKIPEDIA_CACHE"):
        monkeypatch.setattr(config, name, root / name.lower())
