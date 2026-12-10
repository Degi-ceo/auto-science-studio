import copy
import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).parent.parent


@pytest.fixture
def good_script() -> dict:
    """The pilot episode: a script that passes every rule."""
    return copy.deepcopy(json.loads((ROOT / "episodes" / "axolotl" / "script.json").read_text()))
