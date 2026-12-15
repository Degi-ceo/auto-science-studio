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
    good_script["blocks"][5]["visual"] = {"type": "title_card"}
    good_script["blocks"][5]["on_screen_text"] = "THEY DON'T"
    good_script["blocks"][5]["cues"] = []
    assert any("no claims" in e for e in errs(good_script))
    good_script["blocks"][5]["no_claim_reason"] = "transition"
    assert not any("no claims" in e for e in errs(good_script))


def test_rule4_anchor_must_be_in_narration(good_script):
    good_script["blocks"][0]["cues"][0]["anchor"] = "nineteen sixty-eight"
    assert any("cue anchor" in e for e in errs(good_script))


def test_rule5_on_screen_text_length(good_script):
    good_script["blocks"][7]["on_screen_text"] = "this is far too long for the screen"
    assert any("on_screen_text has more than" in e for e in errs(good_script))


def test_rule6_length_limits(good_script):
    good_script["blocks"][0]["narration"] += " word" * 80
    assert any("words of narration" in e for e in errs(good_script))


def test_rule7_sfx_budget(good_script):
    good_script["blocks"][7]["cues"].append({"anchor": "lake", "action": "sfx", "name": "pop"})
    assert any("sfx cues" in e for e in errs(good_script))


def test_rule8_numbers_need_a_claim(good_script):
    good_script["blocks"][6]["visual"]["chart"]["points"][0]["value"] = 99
    assert any("without a claim: 99" in e for e in errs(good_script))


def test_rule9_commons_target_is_exact_title(good_script):
    good_script["blocks"][0]["visual"]["target"] = "wikimedia:axolotl"
    assert any("exact Commons title" in e for e in errs(good_script))


def test_quote_card_quote_must_come_from_a_claim(good_script):
    good_script["blocks"][1]["visual"]["quote"] = "Heads are fun."
    assert any("must be part of a claim quote" in e for e in errs(good_script))


def test_opening_must_show_a_real_object(good_script):
    good_script["blocks"][0]["visual"] = {"type": "title_card"}
    good_script["blocks"][0]["cues"] = []
    assert any("opening must show" in e for e in errs(good_script))


def test_todo_quote_is_error_unless_draft(good_script):
    good_script["blocks"][0]["claims"][0]["quote"] = "TODO"
    assert any("TODO" in e for e in errs(good_script))
    errors, warnings = check_script(good_script, draft=True)
    assert not any("TODO" in e for e in errors) and any("TODO" in w for w in warnings)


# --- video and scene visuals -------------------------------------------------

def _first_errors(data):
    errors, _ = check_script(data, draft=True)
    return errors


def _pilot():
    import json
    from studio import config
    return json.loads((config.ROOT_DIR / "tests" / "fixtures" / "script_sample.json").read_text())


def test_pilot_with_video_and_scene_is_valid():
    assert _first_errors(_pilot()) == []


def test_video_needs_segments():
    data = _pilot()
    del data["blocks"][2]["visual"]["segments"]
    assert any("needs visual.segments" in e for e in _first_errors(data))


def test_later_segment_needs_anchor_in_narration():
    data = _pilot()
    data["blocks"][2]["visual"]["segments"][1]["anchor"] = "words that are not spoken"
    assert any("segment anchor" in e for e in _first_errors(data))
    del data["blocks"][2]["visual"]["segments"][1]["anchor"]
    assert any("needs an anchor" in e for e in _first_errors(data))


def test_unknown_scene_is_rejected():
    data = _pilot()
    data["blocks"][4]["visual"]["target"] = "does_not_exist"
    assert any("is not registered" in e for e in _first_errors(data))


def test_segments_on_a_photo_are_rejected():
    data = _pilot()
    data["blocks"][0]["visual"]["segments"] = [{"start": 0, "end": 2}]
    assert any("only for video" in e for e in _first_errors(data))


def test_real_pilot_is_valid():
    import json
    from studio import config
    data = json.loads((config.ROOT_DIR / "episodes" / "axolotl" / "script.json").read_text())
    assert check_script(data, draft=True)[0] == []


def test_shots_are_checked_like_visuals(good_script):
    from studio.script import check_script
    data = json.loads(json.dumps(good_script))
    b = data["blocks"][0]
    b["shots"] = [{"type": "commons_photo", "target": "not a file title", "anchor": b["narration"].split()[-1]}]
    errors, _ = check_script(data)
    assert any("shot 2" in e and "File:" in e for e in errors)


def test_shot_anchor_must_be_in_narration(good_script):
    from studio.script import check_script
    data = json.loads(json.dumps(good_script))
    data["blocks"][0]["shots"] = [{"type": "title_card", "anchor": "zebra crossing"}]
    data["blocks"][0]["on_screen_text"] = data["blocks"][0].get("on_screen_text") or "X"
    errors, _ = check_script(data)
    assert any("zebra crossing" in e for e in errors)


# --- scenes with parameters ---------------------------------------------------

def _with_scene(target, params=None):
    data = _pilot()
    v = {"type": "scene", "target": target, "job": "prove"}
    if params is not None:
        v["params"] = params
    data["blocks"][4]["visual"] = v
    return data


def test_parameterised_scene_is_valid():
    data = _with_scene("dot_count", {"total": 34, "highlight": 6, "title": "34 axolotls", "label": "Auguste Duméril"})
    assert _first_errors(data) == []


def test_scene_params_are_checked_against_its_schema():
    assert any("needs visual.params" in e for e in _first_errors(_with_scene("dot_count")))
    bad = _with_scene("dot_count", {"total": 34, "highlight": 6, "title": "x", "label": "y", "colour": "red"})
    assert any("scene params" in e for e in _first_errors(bad))
    over = _with_scene("dot_count", {"total": 4, "highlight": 6, "title": "x", "label": "y"})
    assert any("highlight must be below 4" in e for e in _first_errors(over))
    strike = _with_scene("kinetic_headline", {"lines": [{"text": "Nobody"}], "strike": 1})
    assert any("strike must be below 1" in e for e in _first_errors(strike))


def test_params_only_where_a_scene_takes_them():
    assert any("takes no params" in e for e in _first_errors(_with_scene("lineage_memory", {"a": 1})))
    data = _pilot()
    data["blocks"][0]["visual"]["params"] = {"a": 1}
    assert any("only for scene visuals" in e for e in _first_errors(data))


# --- the plan ----------------------------------------------------------------

def test_every_shot_needs_a_job_and_every_cut_a_reason():
    data = _pilot()
    del data["blocks"][0]["visual"]["job"]
    assert any("no job" in e for e in _first_errors(data))
    data = _pilot()
    b = data["blocks"][0]
    word = b["narration"].split()[-1].strip(".,?!")
    b["shots"] = [{"type": "title_card", "anchor": word, "job": "identify"}]
    assert any("no 'why'" in e for e in _first_errors(data))


def test_motion_needs_a_meaning():
    data = _pilot()
    v = data["blocks"][0]["visual"]
    v.pop("focus", None)
    v["motion"] = "push_in"
    assert any("needs a focus" in e for e in _first_errors(data))
    data = _pilot()
    data["blocks"][0]["visual"]["job"] = "mood"
    assert any("cannot be mood" in e for e in _first_errors(data))


def test_one_punch_in_per_episode():
    data = _pilot()
    stills = [b["visual"] for b in data["blocks"] if b["visual"]["type"] == "commons_photo"]
    for v in stills[:2]:
        v["motion"] = "punch"
    assert any("punch-ins" in e for e in _first_errors(data))
