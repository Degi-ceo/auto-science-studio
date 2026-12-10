import json

from conftest import FIXTURES
from studio import lint, verify


def test_quote_status():
    full = "Adult axolotls are capable of life‐long regeneration of limbs."
    assert verify.quote_status("capable of life-long  regeneration", full, None) == verify.OK_FULLTEXT
    assert verify.quote_status("capable of flight", full, None) == verify.NOT_FOUND
    assert verify.quote_status("grow rapidly", None, "Heads grow rapidly.") == verify.OK_ABSTRACT
    assert verify.quote_status("grow slowly", None, "Heads grow rapidly.") == verify.UNVERIFIED
    assert verify.quote_status("anything", None, None) == verify.UNVERIFIED


def test_unsupported_number_in_narration(good_script):
    block = good_script["blocks"][6]
    assert verify.unsupported_numbers(block) == []
    block["narration"] = block["narration"].replace("32 billion", "64 billion")
    assert verify.unsupported_numbers(block) == ["64"]


def test_pilot_script_passes_lint(good_script):
    assert lint.lint_script(good_script) == []


def test_gemini_script_is_flagged():
    old = json.loads((FIXTURES / "axolotl_gemini.json").read_text())
    blocks = [{"id": b["block_id"], "narration": b["narration"]} for b in old]
    problems = lint.lint_script({"blocks": blocks})
    assert any("block 1:" in p and "not just" in p for p in problems)
    assert any("block 6:" in p and "not just" in p for p in problems)
