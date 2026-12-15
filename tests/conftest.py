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
