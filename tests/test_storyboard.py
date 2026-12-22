import copy

import pytest

from studio import align, layout, storyboard
from studio.assets import AssetRecord
from studio.storyboard import StoryboardError

SCRIPT = {
    "meta": {"format": "short_9x16"},
    "sources": [],
    "blocks": [
        {"id": 1, "narration": "Can a baby have babies? In Paris, in 1865, it happened.",
         "claims": [{"text": "34 axolotls reached Paris; they bred there in 1865.", "source_id": "s", "quote": "q"}]},
        {"id": 2, "narration": "Six months later, his larvae had babies. Nobody knew why.",
         "claims": [{"text": "Six of them went to Duméril.", "source_id": "s", "quote": "q"}]},
    ],
}

BOARD = {
    "version": 1,
    "world": {"id": "naturalist_table"},
    "opening": {"camera": {"on": "photo", "fit": "cover"}},
    "cast": [
        {"id": "photo", "kind": "print", "home": {"x": 0.5, "y": 0.4, "w": 0.7},
         "source": {"type": "commons_photo", "target": "File:Axolotl.jpg"}, "caption": "Axolotl, 2010"},
        {"id": "hero", "kind": "drawing", "figure": "axolotl", "hero": True, "home": {"x": 0.5, "y": 0.4, "w": 0.8}},
        {"id": "marks", "kind": "tally", "count": 34, "home": {"x": 0.5, "y": 0.75, "w": 0.8}},
    ],
    "beats": [
        {"id": "hook", "at": "1:Can", "question": "What is this?", "job": "identify", "actions": [
            {"at": "1:Can", "do": "enter", "on": "photo", "dur": 0},
            {"at": "1:Paris", "do": "pull", "on": "table", "dur": 500},
            {"at": "1:1865", "do": "stamp", "on": "photo", "text": "PARIS 1865", "sound": "hit"},
        ]},
        {"id": "break", "at": "2:Six", "question": "How?", "job": "prove",
         "cut": {"why": "time_or_place_jumps", "camera": {"on": "table"}},
         "actions": [
             {"at": "2:Six", "do": "exit", "on": "photo"},
             {"at": "2:Six", "do": "enter", "on": "hero"},
             {"at": "2:larvae", "do": "label", "on": "hero", "text": "LARVA"},
             {"at": "2:babies", "do": "punch", "on": "hero", "focus": {"x": 0.3, "y": 0.4}},
             {"at": "2:Nobody", "do": "enter", "on": "marks"},
             {"at": "2:knew", "do": "count", "on": "marks", "to": 6},
         ]},
    ],
}

PHOTO = AssetRecord(0, "commons_photo", "File:Axolotl.jpg", "assets/cast_photo.jpg", 1600, 1200,
                    "A", "CC BY 4.0", "", "", "A / CC BY 4.0")


def _why(board):
    """Every action needs a reason in the story; tests that are not about that give one."""
    board = copy.deepcopy(board)
    for beat in board["beats"]:
        for a in beat["actions"]:
            a.setdefault("why", "the story says so")
    return board


def _compile(board, fmt=None):
    board = _why(board)
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    duration = align.estimate_words(words)
    return storyboard.compile_timeline(board, world, SCRIPT, words, {"photo": PHOTO}, duration, None, True,
                                       fmt)[0]


def _errors(board):
    return storyboard.check(_why(board), SCRIPT)[1]


def test_valid_board_compiles_to_timeline_v5():
    tl = _compile(BOARD)
    assert tl["version"] == 5
    assert (tl["format"], tl["width"], tl["height"], tl["captions_mode"]) == ("short_9x16", 1080, 1920, "burned")
    assert all(b["camera_drift"] == "subtle" for b in tl["beats"])
    assert [b["id"] for b in tl["beats"]] == ["hook", "break"]
    assert tl["beats"][0]["start_ms"] == 0
    assert tl["beats"][1]["cut"] == "time_or_place_jumps"
    # opening frames the photo edge to edge, the pull goes back to the whole table
    assert tl["camera"][0]["scale"] > 1.5 and tl["camera"][0]["cut"]
    pull = next(c for c in tl["camera"] if not c["cut"])
    assert pull["scale"] == 1.0
    assert [e for e in tl["sfx"] if not e.get("foley")] == [{"at_ms": tl["events"][2]["at_ms"],
                                                             "src": "audio/sfx/hit.wav"}]
    assert "foley" not in tl["world"]
    photo = next(c for c in tl["cast"] if c["id"] == "photo")
    assert photo["src"] == "assets/cast_photo.jpg" and photo["aspect"] == 0.75


def test_the_world_lays_foley_under_what_happens_on_the_table():
    tl = _compile(BOARD)
    foley = [e for e in tl["sfx"] if e.get("foley")]
    # the photo slides on and off, the hero is drawn, its label written, the tally slides on and ticks
    assert [e["src"].split("/")[-1] for e in foley] == [
        "paper_slide_1.wav", "paper_slide_2.wav", "pencil_2.wav", "pencil_1.wav", "tick.wav"]
    assert all(e["gain_db"] == -24 for e in foley)
    # the stamp has its own accent and gets no foley; the camera's pull and punch make no sound
    stamp_at = next(e["at_ms"] for e in tl["events"] if e["do"] == "stamp")
    assert [e["src"] for e in tl["sfx"] if e["at_ms"] == stamp_at] == ["audio/sfx/hit.wav"]
    camera_at = {e["at_ms"] for e in tl["events"] if e["do"] in ("pull", "punch")}
    assert not camera_at & {e["at_ms"] for e in foley}


def test_foley_takes_turns_and_falls_back_from_kind_to_action():
    pick = storyboard.foley_for(storyboard.load_world("naturalist_table"))
    assert [pick("enter", "print") for _ in range(3)] == ["paper_slide_1", "paper_slide_2", "paper_slide_1"]
    assert pick("draw", "route") == "pencil_1"          # no draw.route: the action's own list
    assert pick("enter", "tally") is None                 # nothing for it: silence, not a guess


def test_a_world_foley_must_name_real_sounds_and_actions():
    world = storyboard.load_world("naturalist_table")
    world["foley"]["on"] = {"push": ["tick"], "stamp.drawing": ["stamp"], "enter": ["nope"]}
    errors = storyboard.check_foley(world)
    assert any("push is not something done on the table" in e for e in errors)
    assert any("stamp does not happen to a drawing" in e for e in errors)
    assert any("no studio/sfx/foley/nope.wav" in e for e in errors)


def test_prepare_audio_copies_foley_into_its_folder(tmp_path):
    tl = {"sfx": [{"at_ms": 0, "src": "audio/sfx/hit.wav"},
                  {"at_ms": 10, "src": "audio/sfx/foley/tick.wav", "gain_db": -24, "foley": True}]}
    storyboard.prepare_audio(tl, tmp_path)
    assert (tmp_path / "audio/sfx/hit.wav").exists() and (tmp_path / "audio/sfx/foley/tick.wav").exists()


def test_anchor_picks_the_nth_occurrence():
    words = align.script_words(SCRIPT)
    first = storyboard.find_anchor("1:babies", words)
    assert words[first].text.startswith("babies")
    assert storyboard.find_anchor("2:babies", words) > first
    assert storyboard.find_anchor("1:babies#2", words) is None
    assert storyboard.find_anchor("2:had babies", words) == storyboard.find_anchor("2:had", words)


@pytest.mark.parametrize("mutate, message", [
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "punch", "on": "hero"}), "punch-ins"),
    (lambda b: b["beats"][1]["cut"].update(why="because"), "cut/why"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "zoom", "on": "hero"}), "do"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "move", "on": "hero",
                                                "to": {"x": 0.2, "y": 0.2, "w": 0.3}}), "hero keeps its place"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "mark", "on": "marks", "shape": "circle",
                                                "point": {"x": 0.5, "y": 0.5}}), "mark works on"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "state", "on": "hero", "to": "dead"}),
     "has states"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:unicorn", "do": "exit", "on": "hero"}), "not in that"),
    (lambda b: b["beats"][0].update(job="mood"), "first beat cannot be mood"),
    (lambda b: b["beats"][1]["actions"][2].update(text="It is a larva."), "not a sentence"),
    (lambda b: b["beats"][1]["actions"][2].update(sound="hit"), "takes no sound"),
    (lambda b: b["beats"][1]["actions"][1].update(sound="trumpet"), "no sound 'trumpet'"),
    (lambda b: b["cast"][0].pop("caption"), "needs a caption"),
    (lambda b: b["cast"][2].update(hero=True), "only one hero"),
    (lambda b: b["world"].update(id="space_station"), "not in worlds/"),
    (lambda b: b["cast"][2].update(layout={"zone": "center"}), "either 'home' or layout zone"),
    (lambda b: b["cast"][2].pop("home"), "needs one place in portrait"),
    (lambda b: (b["cast"][2].pop("home"), b["cast"][2].update(layout={"beside": "ghost"})), "beside unknown"),
    (lambda b: b["cast"][0].update(rotate=2, layout={"tilt_deg": 2}), "keep tilt_deg"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "move", "on": "marks",
                                                "to": {"zone": "middle"}}), "must be a position"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "mark", "on": "hero", "shape": "circle",
                                                "point": {"x": 0.5, "y": 0.5}, "freeze_frame": True}),
     "freeze_frame only applies"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "mark", "on": "hero", "shape": "underline",
                                                "point": {"x": 0.5, "y": 0.5}, "size": 0.9}), "maximum of 0.8"),
    (lambda b: b["beats"][1]["actions"].append({"at": "2:why", "do": "push", "on": "hero", "size": 0.2}),
     "'size' only applies to a mark"),
])
def test_rules_without_timing(mutate, message):
    board = copy.deepcopy(BOARD)
    mutate(board)
    assert any(message in e for e in _errors(board)), _errors(board)


def _compile_errors(board):
    with pytest.raises(StoryboardError) as e:
        _compile(board)
    return e.value.errors


def test_action_on_an_element_not_on_the_table():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].insert(0, {"at": "2:Six", "do": "label", "on": "photo", "text": "X"})
    board["beats"][1]["actions"][1]["at"] = "2:months"  # photo exits later than the label is fine...
    board["beats"][1]["actions"][3]["on"] = "photo"   # ...but labelling it after it left is not
    board["beats"][1]["actions"][3]["at"] = "2:later"
    errs = _compile_errors(board)
    assert any("'photo' is not on the table" in e for e in errs), errs


def test_action_outside_its_beat():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"].append({"at": "2:Nobody", "do": "pull", "on": "table"})
    assert any("falls outside its beat" in e for e in _compile_errors(board))


def test_nothing_happening_for_too_long_is_an_error(monkeypatch):
    monkeypatch.setattr(storyboard, "MAX_STILL_MS", 1500)
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"] = board["beats"][1]["actions"][:2]
    board["cast"].pop()  # the tally would never enter
    errs = _compile_errors(board)
    assert any("nothing changes on screen" in e for e in errs), errs


def test_too_many_texts_at_once():
    board = copy.deepcopy(BOARD)
    board["cast"].append({"id": "where", "kind": "label", "text": "MEXICO CITY", "home": {"x": 0.5, "y": 0.9, "w": 0.5}})
    board["beats"][1]["actions"][0]["do"] = "label"   # the photo stays, labelled, with its stamp
    board["beats"][1]["actions"][0]["text"] = "1865"
    board["beats"][1]["actions"].append({"at": "2:why", "do": "enter", "on": "where"})
    errs = _compile_errors(board)
    assert any("texts on screen at once" in e for e in errs), errs


def test_action_during_a_still_is_an_error():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].insert(4, {"at": "2:babies", "do": "still", "dur": 3000})
    errs = _compile_errors(board)
    assert any("during a still" in e for e in errs), errs


def test_still_drops_the_music():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"][-1]["at"] = "2:Nobody"
    board["beats"][1]["actions"].append({"at": "2:knew", "do": "still", "dur": 800})
    tl = _compile(board)
    assert len(tl["audio"]["drops"]) == 1


def test_stills_in_film_time_lower_the_music():
    from studio import assemble
    from studio.episode import Chapter
    ch = lambda cid, xf=0: Chapter(cid, cid, None, "main", f"crossfade_{xf}ms" if xf else "none", {})
    parts = [assemble.Part(ch("ch01"), None, None, {"audio": {"drops": [[1000, 2000]]}}, 10.0),
             assemble.Part(ch("ch02", 500), None, None, {"audio": {"drops": [[300, 900]]}}, 8.0)]
    assert assemble.place(parts) == 17.5
    assert assemble.film_drops(parts) == [[1000, 2000], [9800, 10400]]


def test_a_change_must_land_inside_its_beat():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"][1]["dur"] = 6000
    assert any("still moving when the next beat starts" in e for e in _compile_errors(board))


def test_short_credit():
    assert storyboard.short_credit(PHOTO) == "A · CC BY 4.0"
    pd = AssetRecord(0, "commons_photo", "x", "p", 1, 1, "Someone, long name", "Public domain", "", "", "")
    assert storyboard.short_credit(pd) == "Public domain"


def test_animatic_card_lists_meanings(tmp_path):
    from PIL import Image
    from studio import animatic
    tl = _compile(BOARD)
    words = align.script_words(SCRIPT)
    for w, t in zip(words, range(0, 10_000, 400)):
        w.start_ms = t
    img = tmp_path / "f.png"
    Image.new("RGB", (540, 960), "white").save(img)
    paths = animatic.sheets([img, img], tl, BOARD, words, tmp_path)
    assert len(paths) == 1 and paths[0].exists()


def test_every_action_needs_a_reason_in_the_story():
    board = copy.deepcopy(BOARD)
    errors = storyboard.check(board, SCRIPT)[1]
    assert any("needs 'why'" in e for e in errors)
    assert storyboard.check(_why(board), SCRIPT)[1] == []


def test_two_loud_changes_on_different_things_cannot_overlap():
    board = copy.deepcopy(BOARD)
    # the marks enter while the hero is still being punched in on: a stack of effects
    board["beats"][1]["actions"].insert(4, {"at": "2:babies", "do": "enter", "on": "marks"})
    board["beats"][1]["actions"] = [a for a in board["beats"][1]["actions"] if a["at"] != "2:Nobody"]
    with pytest.raises(StoryboardError) as e:
        _compile(board)
    assert any("one change at a time" in x for x in e.value.errors)


def test_changes_on_the_same_thing_are_one_gesture():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].insert(2, {"at": "2:later", "do": "push", "on": "hero", "zoom": 1.2, "dur": 300})
    _compile(board)  # enter then push on the hero: no stack


def test_shot_plan_lists_every_change_with_its_second_and_reason():
    from studio import shotplan
    board = _why(copy.deepcopy(BOARD))
    board["beats"][0]["actions"][1]["why"] = "the photo settles onto the table"
    tl = _compile(board)
    words = align.script_words(SCRIPT)
    align.estimate_words(words)
    text = shotplan.shot_plan(tl, words, "Test")
    assert "## 1." in text and "## 2." in text
    assert "the photo settles onto the table" in text
    assert "“1865,”" in text and "PARIS 1865" in text
    assert text.count("\n| ") == len(tl["events"]) + len(tl["beats"])  # one row per change + a header per beat


def test_a_number_on_screen_needs_a_claim():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"][2]["text"] = "1866"
    assert any("number 1866" in e and "no claim" in e for e in _errors(board))
    board["beats"][1]["actions"][2]["text"] = "LARVA"
    assert _errors(board) == []  # the count to 6 is backed by "Six" written as a word in a claim
    board["cast"][2]["count"] = 35
    assert any("number 35" in e for e in _errors(board))


def _zoned(board):
    """The test board placed by zones, so it can go on any frame."""
    board = copy.deepcopy(board)
    zones = {"photo": "center", "hero": "grid_2x1_a", "marks": "grid_2x1_b"}
    for el in board["cast"]:
        el.pop("home")
        el["layout"] = {"zone": zones[el["id"]]}
    return board


@pytest.mark.parametrize("fmt", ["short_9x16", "long_16x9"])
def test_one_storyboard_compiles_for_a_tall_and_a_wide_frame(fmt):
    tl = _compile(_zoned(BOARD), fmt)
    geo = layout.geometry(fmt)
    assert (tl["width"], tl["height"]) == (geo.width, geo.height)
    l, t, r, b = tl["safe"]
    for el in tl["cast"]:
        x, y, w = el["home"]["x"] * geo.width, el["home"]["y"] * geo.height, el["home"]["w"] * geo.width
        h = w * el["aspect"]
        assert l <= x - w / 2 and x + w / 2 <= r and t <= y - h / 2 and y + h / 2 <= b, el["id"]
    hero, marks = (next(c["home"] for c in tl["cast"] if c["id"] == k) for k in ("hero", "marks"))
    if fmt == "long_16x9":
        assert hero["x"] < marks["x"] and tl["captions_mode"] == "srt_only"
    else:
        assert hero["y"] < marks["y"]


def test_elements_that_collide_do_not_compile():
    board = _zoned(BOARD)
    board["cast"][2]["layout"] = {"zone": "grid_2x1_a"}  # the tally onto the hero
    errors = _compile_errors(board)
    assert any("'marks' and 'hero' overlap" in e and "beat 'break'" in e for e in errors), errors
    board["cast"][2]["layout"]["allow_overlap"] = True
    _compile(board)


def test_a_move_can_go_to_a_zone():
    board = _zoned(BOARD)
    board["beats"][1]["actions"].append({"at": "2:why", "do": "move", "on": "marks", "to": {"zone": "bottom_center"},
                                         "dur": 300})
    tl = _compile(board)
    move = next(e for e in tl["events"] if e["do"] == "move")
    assert set(move["to"]) == {"x", "y", "w"} and move["to"]["y"] > 0.5


def test_footage_holds_its_frame_while_a_mark_is_drawn():
    clips = [{"at_ms": 1000, "from_ms": 0, "to_ms": 4000}, {"at_ms": 9000, "from_ms": 20000, "to_ms": 21000}]
    out = storyboard.freeze_clips(clips, [(2500, 900)])
    assert out == [{"at_ms": 1000, "from_ms": 0, "to_ms": 1500},
                   {"at_ms": 3400, "from_ms": 1500, "to_ms": 4000},
                   {"at_ms": 9000, "from_ms": 20000, "to_ms": 21000}]
    assert storyboard.freeze_clips(clips, [(6000, 900)]) == clips  # already on its last frame: nothing to hold
    assert clips[0]["to_ms"] == 4000  # the input is not changed


def test_a_layout_can_be_set_apart_for_one_orientation():
    board = _zoned(BOARD)
    board["cast"][2]["layout"] = {"zone": "grid_2x1_b", "landscape": {"zone": "sidebar_right", "scale": 0.8}}
    tl9, tl16 = _compile(board, "short_9x16"), _compile(board, "long_16x9")
    marks9 = next(c for c in tl9["cast"] if c["id"] == "marks")["home"]
    marks16 = next(c for c in tl16["cast"] if c["id"] == "marks")["home"]
    zoned16 = next(c for c in _compile(_zoned(BOARD), "long_16x9")["cast"] if c["id"] == "marks")["home"]
    assert marks9["y"] > 0.5 and marks9["x"] == 0.5     # the shared zone: the lower half of the tall frame
    assert marks16["x"] > zoned16["x"] and marks16["w"] < zoned16["w"]  # the sidebar, smaller


def test_an_override_for_one_orientation_still_needs_a_place_in_the_other():
    board = copy.deepcopy(BOARD)
    board["cast"][2].pop("home")
    board["cast"][2]["layout"] = {"landscape": {"zone": "sidebar_right"}}
    errors = _errors(board)
    assert any("needs one place in portrait" in e for e in errors)
    assert not any("needs one place in landscape" in e for e in errors)


def test_a_move_can_go_somewhere_else_per_orientation():
    assert storyboard._is_position({"rel": {"x": 0.2, "y": 0.1, "w": 0.3}, "landscape": {"zone": "grid_3x1_a"}})
    assert not storyboard._is_position({"landscape": {"zone": "grid_3x1_a"}})


def test_a_beat_can_glide_instead_of_settling():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["camera_drift"] = "glide"
    tl = _compile(board)
    assert [b["camera_drift"] for b in tl["beats"]] == ["glide", "subtle"]
    board["beats"][0]["camera_drift"] = "wobble"
    assert _errors(board)


def _compile_with_world(board, change):
    board = _why(board)
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    change(world)
    words = align.script_words(SCRIPT)
    return storyboard.compile_timeline(board, world, SCRIPT, words, {"photo": PHOTO}, align.estimate_words(words),
                                       None, True, None)[0]


def test_the_world_sets_how_long_a_change_takes():
    board = copy.deepcopy(BOARD)
    tl = _compile_with_world(board, lambda w: w["motion"]["dur_ms"].update(enter=1234))
    hero = [e for e in tl["events"] if e.get("on") == "hero" and e.get("do") == "enter"]
    assert hero and hero[0]["dur_ms"] == 1234


def test_a_slow_world_turns_neighbouring_changes_into_a_stack():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"][1].pop("dur")     # the pull takes the world's pace
    with pytest.raises(StoryboardError) as e:
        _compile_with_world(board, lambda w: w["motion"]["dur_ms"].update(pull=3000))
    assert any("one change at a time" in x for x in e.value.errors)


def test_a_change_holds_the_eye_for_the_stack_window():
    assert storyboard.STACK_MS == 600  # PLAN 13 Etap 3: one loud change in 600 ms


def test_the_caption_height_matches_the_theme():
    theme = (layout.config.ROOT_DIR / "remotion" / "src" / "theme.ts").read_text()
    assert f"captionY: {storyboard.CAPTION_Y}," in theme


def _page(start, end, text="babies."):
    return {"start_ms": start, "end_ms": end, "words": [{"text": text, "start_ms": start, "end_ms": end}]}


def test_a_caption_moves_off_a_subject_the_camera_brings_under_it():
    geo = layout.geometry("short_9x16")
    hero = (540.0, 806.0, 929.0, 390.0)  # a drawing above the caption band
    spans = {"hero": [(0, 10_000, hero, hero)]}
    still = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    punched = still + [{"at_ms": 900, "dur_ms": 160, "cut": False, "x": 540.0, "y": 525.0, "scale": 1.25}]
    assert "y" not in storyboard.place_captions([_page(1000, 1800)], still, spans, geo)[0]
    page = storyboard.place_captions([_page(1000, 1800)], punched, spans, geo)[0]
    assert page["y"] != storyboard.CAPTION_Y and page["y"] + storyboard.CAPTION_HALF_H <= geo.height - 420


def _on_a_mark(point_y, until=10_000):
    geo = layout.geometry("short_9x16")
    # a print that fills the frame, 1080 x 1920, with the camera still on it
    rect = (540.0, 960.0, 1080.0, 1920.0)
    spans = {"print": [(0, 10_000, rect, rect)]}
    camera = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    marks = [(0, until, "print", "underline", {"x": 0.5, "y": point_y}, None)]
    return storyboard.place_captions([_page(1000, 1800, "Sea,")], camera, spans, geo, marks=marks)[0]


def test_a_caption_moves_off_an_underline_at_its_height():
    # the underline sits on the default caption line (1290 / 1920): the page moves, and not onto the mark
    page = _on_a_mark(1290 / 1920)
    assert page["y"] != storyboard.CAPTION_Y and abs(page["y"] - 1290) > storyboard.CAPTION_HALF_H


def test_a_mark_that_has_ended_does_not_move_the_caption():
    assert "y" not in _on_a_mark(1290 / 1920, until=900)


def test_a_caption_with_marks_at_every_height_is_an_error():
    geo = layout.geometry("short_9x16")
    rect = (540.0, 960.0, 1080.0, 1920.0)
    spans = {"print": [(0, 10_000, rect, rect)]}
    camera = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    marks = [(0, 10_000, "print", "underline", {"x": 0.5, "y": y / 1920}, None) for y in storyboard.CAPTION_YS]
    with pytest.raises(StoryboardError) as e:
        storyboard.place_captions([_page(1000, 1800, "Sea,")], camera, spans, geo, marks=marks)
    assert any("covers an evidence mark" in x for x in e.value.errors)


def test_a_mark_without_size_keeps_the_default_and_with_size_is_that_share_of_the_width():
    w, h = 600.0, 450.0
    # default: a sixth of the element (at least 60), at most MARK_R_MAX px on screen
    assert storyboard.mark_radius("underline", None, w, h, 1.0) == pytest.approx(72.0)
    assert storyboard.mark_radius("underline", None, w, h, 10.0) == pytest.approx(26.0)
    # size: the mark is exactly that share of the width, whatever the camera
    for shape, span in storyboard.MARK_SPAN.items():
        assert span * storyboard.mark_radius(shape, 0.05, w, h, 10.0) == pytest.approx(30.0)
    _, _, bw, _ = storyboard._mark_box("underline", {"x": 0.5, "y": 0.5}, (300.0, 300.0, w, h), 1.0, 0.05)
    assert bw - 2 * 5.5 == pytest.approx(30.0)   # plus half the stroke on each side


def test_a_short_underline_leaves_room_for_the_caption_beside_it():
    # an underline on the caption line, far to the right: at the default size it reaches under the caption,
    # with a size that fits its word it does not
    assert _on_a_mark_at(0.8, None)["y"] != storyboard.CAPTION_Y
    assert "y" not in _on_a_mark_at(0.8, 0.06)


def _on_a_mark_at(x, size):
    geo = layout.geometry("short_9x16")
    rect = (540.0, 960.0, 1080.0, 1920.0)
    spans = {"print": [(0, 10_000, rect, rect)]}
    camera = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    marks = [(0, 10_000, "print", "underline", {"x": x, "y": 1290 / 1920}, size)]
    return storyboard.place_captions([_page(1000, 1800, "Sea,")], camera, spans, geo, marks=marks)[0]


def test_compile_carries_a_mark_size_into_the_timeline():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].append({"at": "2:why", "do": "mark", "on": "hero", "shape": "underline",
                                         "point": {"x": 0.5, "y": 0.5}, "size": 0.2})
    marks = [e for e in _compile(board)["events"] if e["do"] == "mark"]
    assert [m.get("size") for m in marks if m.get("size") is not None] == [0.2]


def test_the_camera_moves_like_remotion():
    keys = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 0.0, "y": 0.0, "scale": 1.0},
            {"at_ms": 1000, "dur_ms": 1000, "cut": False, "x": 100.0, "y": 0.0, "scale": 4.0}]
    assert storyboard.camera_at(keys, 500) == (0.0, 0.0, 1.0)
    x, _, s = storyboard.camera_at(keys, 1500)
    assert x == pytest.approx(50.0) and s == pytest.approx(2.0)  # half way, scale moves in log space
    assert storyboard.camera_at(keys, 3000) == pytest.approx((100.0, 0.0, 4.0))


def _off_frame(camera_scale, at_ms=1000):
    geo = layout.geometry("short_9x16")
    # a print in the middle of the table, 600 px wide, 450 tall
    spans = {"print": [(0, 10_000, (540.0, 900.0, 600.0, 450.0), (540.0, 900.0, 600.0, 450.0))]}
    looks = {"print": layout.Look(aspect=0.75)}
    camera = [{"at_ms": 0, "x": 540.0, "y": 900.0, "scale": camera_scale, "dur_ms": 0, "cut": True}]
    events = [{"at_ms": at_ms, "dur_ms": 300, "do": "label", "beat": "b", "on": "print", "text": "Hogarth"},
              {"at_ms": at_ms, "dur_ms": 180, "do": "stamp", "beat": "b", "on": "print", "text": "LONDON 1720"}]
    return storyboard.texts_off_frame(events, camera, spans, looks, geo)


def test_a_label_and_stamp_in_view_pass():
    assert _off_frame(1.0) == []


def test_a_label_under_a_print_that_fills_the_frame_is_an_error():
    errors = _off_frame(6.0)
    assert any("label 'Hogarth'" in e and "off the frame" in e for e in errors)
    assert any("stamp 'LONDON 1720'" in e for e in errors)


def test_an_empty_table_after_a_cut_is_found():
    ev = lambda t, do, on, dur=0: {"at_ms": t, "do": do, "on": on, "dur_ms": dur}
    events = [ev(0, "enter", "a"), ev(5000, "exit", "a"), ev(5300, "enter", "b"),   # 0.3 s: a breath
              ev(9000, "exit", "b", 400), ev(10_200, "enter", "c")]                 # 0.8 s after the fade
    assert storyboard.empty_stretches(events, 12_000) == [(9400, 10_200)]
    assert storyboard.empty_stretches([ev(600, "enter", "a")], 3000) == [(0, 600)]


# --- owner's review of south_sea_1720: hush, labels and slides that captions avoid -------------------------

def test_a_hush_silences_the_music_and_lets_the_picture_go_on():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].insert(0, {"at": "2:Six", "do": "hush", "dur": 1500})
    tl = _compile(board)
    (a, b), = tl["audio"]["hushes"]
    assert b - a == 1500 and tl["audio"]["drops"] == []
    assert all(e["do"] != "hush" for e in tl["events"])           # sound only: nothing on the table
    assert any(a <= e["at_ms"] < b for e in tl["events"])         # ... and the picture keeps changing under it


def test_a_hush_takes_no_element():
    board = copy.deepcopy(BOARD)
    board["beats"][1]["actions"].insert(0, {"at": "2:Six", "do": "hush", "on": "hero"})
    assert any("takes no 'on'" in e for e in _errors(board))


def test_hushes_in_film_time_go_silent_in_the_mix():
    from studio import assemble, mix
    from studio.episode import Chapter
    ch = Chapter("ch01", "ch01", None, "main", "none", {})
    parts = [assemble.Part(ch, None, None, {"audio": {"drops": [], "hushes": [[1000, 2500]]}}, 10.0)]
    assert assemble.film_drops(parts, "hushes") == [[1000, 2500]]
    graph = mix.music_graph([(1, 0.0, 10.0, True, True)], 10.0, [], 1.0, [[1000, 2500]])
    assert "volume='1-1*clip(" in graph                          # all the way down, not the still's -12 dB


def test_an_element_sliding_in_moves_its_strip_through_the_frame():
    geo = layout.geometry("short_9x16")
    look = layout.Look(1.0, 8, strip="Two guineas · CC0")
    cast = {"coin": {"kind": "cutout"}}
    rect = (540.0, 940.0, 360.0, 360.0)
    events = [{"at_ms": 1000, "dur_ms": 320, "do": "enter", "on": "coin"}]
    spans = storyboard._subject_spans(events, cast, {"coin": rect}, {"coin": look}, {"coin": 8}, geo, 5000)
    first = storyboard._rect_at(spans["coin"], 1000, "smooth_cubic")
    assert first[1] == rect[1] + 700                              # Stage.tsx: from the bottom, 700 px below
    assert storyboard._rect_at(spans["coin"], 2000, "smooth_cubic") == rect
    faded = [dict(events[0], **{"from": "fade"})]
    spans = storyboard._subject_spans(faded, cast, {"coin": rect}, {"coin": look}, {"coin": 8}, geo, 5000)
    assert storyboard._rect_at(spans["coin"], 1000, "smooth_cubic") == rect


def test_a_caption_moves_off_a_label_written_under_an_element():
    geo = layout.geometry("short_9x16")
    look = layout.Look(1.0, 8, strip="Two guineas · CC0")
    cast = {"coin": {"kind": "cutout"}}
    rect = (540.0, 940.0, 360.0, 360.0)
    events = [{"at_ms": 0, "dur_ms": 0, "do": "enter", "on": "coin"},
              {"at_ms": 1200, "dur_ms": 350, "do": "label", "on": "coin", "text": "debt for shares"}]
    spans = storyboard._subject_spans(events, cast, {"coin": rect}, {"coin": look}, {"coin": 8}, geo, 5000)
    label = [k for k in spans if "#label" in k]
    assert len(label) == 1 and spans[label[0]][0][0] == 1200      # from the label on, to the end
    still = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    page = {"start_ms": 1100, "end_ms": 2000, "words": [{"text": "nation's", "start_ms": 1100, "end_ms": 2000}]}
    moved = storyboard.place_captions([dict(page)], still, spans, geo)[0]
    assert moved.get("y") not in (None, storyboard.CAPTION_Y)
    del spans[label[0]]
    assert "y" not in storyboard.place_captions([dict(page)], still, spans, geo)[0]


# --- stillness against studio/watch.py (PLAN §10, 2026-12-18) -------------------------------------------------
def _held_hook(first: str) -> dict:
    """The hook shows one thing and does nothing else until the cut."""
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"] = [{"at": "1:Can", "do": "enter", "on": first, "dur": 0},
                                    {"at": "1:baby", "do": "pull", "on": "table", "dur": 300}]  # then 3.4 s of nothing
    if first == "marks":
        board["opening"]["camera"] = {"on": "table"}
        board["cast"] = [el for el in board["cast"] if el["id"] != "photo"]
        board["beats"][1]["actions"] = [a for a in board["beats"][1]["actions"]
                                        if a.get("on") != "photo" and a["do"] not in ("count",)
                                        and not (a["do"] == "enter" and a.get("on") == "marks")]
    return board


def _compile_or_errors(board):
    try:
        _compile(board)
        return []
    except StoryboardError as e:
        return e.errors


def test_the_still_limit_follows_watch_where_only_texts_are_on_the_table():
    hold = None
    assert storyboard.MAX_BARE_STILL_MS < storyboard.MAX_STILL_MS
    pictured = _compile_or_errors(_held_hook("photo"))
    bare = _compile_or_errors(_held_hook("marks"))
    assert not any("nothing changes" in e for e in pictured), pictured
    assert any("nothing changes" in e and "with only texts on the table" in e for e in bare), (bare, hold)


def test_the_compilers_frozen_limit_is_watchs():
    from studio import config, watch
    assert watch.FROZEN_MIN_S == config.FROZEN_MIN_S
    assert storyboard.MAX_BARE_STILL_MS < watch.FROZEN_MIN_S * 1000


def test_a_still_is_not_a_change_on_screen():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"] = [{"at": "1:Can", "do": "enter", "on": "photo", "dur": 0},
                                    {"at": "1:Can", "do": "still", "dur": 3000}]
    board["opening"]["camera"] = {"on": "table"}
    board["cast"][0] = {**board["cast"][0], "kind": "label", "text": "AXOLOTL"}
    board["cast"][0].pop("source"); board["cast"][0].pop("caption")
    assert any("nothing changes" in e for e in _compile_or_errors(board))


def _label_push(zoom: float) -> dict:
    board = copy.deepcopy(BOARD)
    board["opening"]["camera"] = {"on": "table"}
    board["cast"][0] = {**board["cast"][0], "kind": "label", "text": "AXOLOTL"}
    board["cast"][0].pop("source"); board["cast"][0].pop("caption")
    board["beats"][0]["actions"] = [{"at": "1:Can", "do": "enter", "on": "photo", "dur": 0},
                                    {"at": "1:baby", "do": "push", "on": "photo", "zoom": zoom, "dur": 300}]
    return board


def test_a_push_on_a_label_leans_in_on_the_table_instead_of_filling_the_frame():
    """longform_test_atlantic_cable: push zoom 1.15 on a name filled the frame with it and cut the other name."""
    board = _why(_label_push(1.08))
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    tl = storyboard.compile_timeline(board, world, SCRIPT, words, {"photo": PHOTO}, align.estimate_words(words),
                                     None, True, None, bare_still_ms=None, text_only_ms=None)[0]
    push = [c for c in tl["camera"] if not c["cut"]][0]
    assert push["scale"] == pytest.approx(1.08)
    assert any("push on 'photo'" in e and "off the frame" in e for e in _compile_or_errors(_label_push(4)))
