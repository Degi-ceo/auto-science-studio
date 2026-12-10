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
