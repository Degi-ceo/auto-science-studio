import json
import pytest

from studio.script import check_script, numbers, word_count


def errs(data, draft=False):
    return check_script(data, draft=draft)[0]


def test_pilot_script_is_valid(good_script):
    assert errs(good_script) == []


def test_numbers_normalised():
    assert numbers("6,000 per km2 and 3.20 or 32-gigabase") == {"6000", "2", "3.2", "32"}


def test_word_count_ignores_bare_punctuation():
    assert word_count("One — two, three.") == 3


def test_schema_rejects_unknown_field(good_script):
    good_script["blocks"][0]["sfx_cue"] = "pop"
    assert any("schema" in e for e in errs(good_script))


def test_rule1_ids_in_order(good_script):
    good_script["blocks"][1]["id"] = 7
    assert any("ids must be" in e for e in errs(good_script))


def test_rule2_unknown_source(good_script):
    good_script["blocks"][0]["claims"][0]["source_id"] = "nope"
    assert any("is not in sources" in e for e in errs(good_script))


def test_rule3_block_without_claims_needs_reason(good_script):
    good_script["blocks"][5]["claims"] = []
    assert any("no claims" in e for e in errs(good_script))
    good_script["blocks"][5]["no_claim_reason"] = "transition"
    assert not any("no claims" in e for e in errs(good_script))


def test_rule6_length_limits(good_script):
    good_script["blocks"][0]["narration"] += " word" * 80
    assert any("words of narration" in e for e in errs(good_script))


def test_todo_quote_is_error_unless_draft(good_script):
    good_script["blocks"][0]["claims"][0]["quote"] = "TODO"
    assert any("TODO" in e for e in errs(good_script))
    errors, warnings = check_script(good_script, draft=True)
    assert not any("TODO" in e for e in errors) and any("TODO" in w for w in warnings)


def test_real_pilot_is_valid():
    import json
    from studio import config
    data = json.loads((config.ROOT_DIR / "episodes" / "axolotl" / "script.json").read_text())
    assert check_script(data, draft=True)[0] == []


def test_the_script_holds_no_picture_plan(good_script):
    good_script["blocks"][0]["visual"] = {"type": "commons_photo", "target": "File:Axolotl.jpg"}
    assert any("schema" in e and "visual" in e for e in errs(good_script))


def test_share_alike_is_an_explicit_episode_switch(good_script):
    good_script["meta"]["allow_share_alike"] = True
    assert errs(good_script) == []
    good_script["meta"]["allow_share_alike"] = "yes"
    assert any("allow_share_alike" in e for e in errs(good_script))

