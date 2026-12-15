"""The timeline contract (PLAN_v5 6.2): the compiler's output fits schemas/timeline.v5.schema.json, and
remotion/src/stage/types.ts is exactly what the schema generates."""
import json

import pytest
from jsonschema import Draft7Validator

from studio import config, gen_types
from tests.test_storyboard import BOARD, _compile, _zoned

SCHEMA = json.loads(gen_types.SCHEMA.read_text(encoding="utf-8"))


def _problems(tl):
    return [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft7Validator(SCHEMA).iter_errors(tl)]


def test_the_schema_is_valid():
    Draft7Validator.check_schema(SCHEMA)


@pytest.mark.parametrize("board, fmt", [(BOARD, None), (_zoned(BOARD), "short_9x16"), (_zoned(BOARD), "long_16x9")])
def test_compiled_timelines_fit_the_schema(board, fmt):
    assert _problems(_compile(board, fmt)) == []


@pytest.mark.parametrize("chapter", ["ch01_paris", "ch02_metamorphosis"])
def test_the_pilot_timelines_fit_the_schema(chapter):
    path = config.EPISODES_DIR / "axolotl" / "chapters" / chapter / "timeline.json"
    tl = json.loads(path.read_text(encoding="utf-8"))
    assert _problems(tl) == []
    assert len(tl["input_hash"]) == 64


def test_the_schema_catches_a_field_the_renderer_does_not_know():
    tl = _compile(BOARD)
    tl["events"][0]["glow"] = True
    assert any("glow" in p for p in _problems(tl))


def test_types_ts_is_generated_from_the_schema():
    assert gen_types.TYPES.read_text(encoding="utf-8") == gen_types.generate(SCHEMA), \
        "remotion/src/stage/types.ts is out of date: run `npm run gen:types` in remotion/"


def test_the_generator_covers_the_schema_shapes():
    out = gen_types.ts({"type": "array", "items": {"anyOf": [{"type": "string"}, {"$ref": "#/definitions/Place"}]}})
    assert out == "(string | Place)[]"
    assert gen_types.ts({"type": ["string", "null"]}) == "string | null"
    assert gen_types.ts({"type": "array", "items": [{"type": "integer"}, {"type": "integer"}]}) == "[number, number]"
    assert gen_types.ts({"type": "object", "additionalProperties": {"type": "number"}}) == "Record<string, number>"
