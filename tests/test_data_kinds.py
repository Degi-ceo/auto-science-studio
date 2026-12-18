"""The drawn-data kinds (PLAN_v5 Stage 5): map_route, timeline_bar, quote_card, chart."""
import copy
import json

import pytest
from jsonschema import Draft7Validator

from studio import align, gen_types, geo, storyboard
from studio.storyboard import StoryboardError

SCRIPT = {
    "meta": {"format": "long_16x9"},
    "sources": [{"id": "reiss", "citation": "Reiß, Frontiers in Cell and Developmental Biology (2022)"}],
    "blocks": [
        {"id": 1, "narration": "In 1864 the animals left Mexico City and sailed from Veracruz to Paris.",
         "claims": [{"text": "34 axolotls left in 1864; six bred in 1865; 1866 brought more.", "source_id": "reiss",
                     "quote": "The axolotls kept in Paris bred for the first time in 1865, and the eggs hatched."}]},
        {"id": 2, "narration": "Some bred in 1865, and by 1866 there were hundreds, counted 34, 6 and 240.",
         "claims": [{"text": "34, then 6, then 240 animals.", "source_id": "reiss", "quote": "34 animals, 6 breeders, 240 young"}]},
        {"id": 3, "narration": "As the paper put it, the axolotls kept in Paris bred for the first time, and the eggs hatched.",
         "claims": []},
    ],
}
STOPS = [{"place": "Mexico City", "lon": -99.13, "lat": 19.43}, {"place": "Veracruz", "lon": -96.13, "lat": 19.17},
         {"place": "Paris", "lon": 2.35, "lat": 48.86}]
BOARD = {
    "version": 1, "world": {"id": "naturalist_table"},
    "opening": {"camera": {"on": "table", "fit": "whole"}},
    "cast": [
        {"id": "map", "kind": "map_route", "layout": {"zone": "center"}, "stops": STOPS},
        {"id": "years", "kind": "timeline_bar", "layout": {"zone": "center"},
         "dates": [{"year": 1864, "text": "they leave"}, {"year": 1865, "text": "first eggs"},
                   {"year": 1866, "text": "hundreds"}]},
        {"id": "count", "kind": "chart", "layout": {"zone": "center"},
         "chart": {"type": "bar", "unit": "animals", "points": [
             {"label": "arrived", "value": 34}, {"label": "bred", "value": 6}, {"label": "young", "value": 240}]}},
        {"id": "quote", "kind": "quote_card", "layout": {"zone": "center"}, "source_id": "reiss",
         "quote": "The axolotls kept in Paris bred for the first time in 1865"},
    ],
    "beats": [
        {"id": "trip", "at": "1:In", "question": "Where did they go?", "job": "identify", "actions": [
            {"at": "1:In", "do": "enter", "on": "map"},
            {"at": "1:left", "do": "draw", "on": "map", "dur": 2600}]},
        {"id": "time", "at": "2:Some", "question": "When?", "job": "prove", "cut": {"why": "time_or_place_jumps"},
         "actions": [
             {"at": "2:Some", "do": "exit", "on": "map"},
             {"at": "2:Some", "do": "enter", "on": "years"},
             {"at": "2:Some", "do": "draw", "on": "years", "dur": 1200},
             {"at": "2:by", "do": "exit", "on": "years"},
             {"at": "2:by", "do": "enter", "on": "count"},
             {"at": "2:counted", "do": "draw", "on": "count", "dur": 1300}]},
        {"id": "said", "at": "3:As", "question": "Who says so?", "job": "prove", "actions": [
            {"at": "3:As", "do": "exit", "on": "count"},
            {"at": "3:As", "do": "enter", "on": "quote"},
            {"at": "3:axolotls", "do": "draw", "on": "quote", "dur": 2000},
            {"at": "3:eggs", "do": "push", "on": "quote", "zoom": 1.2}]},
    ],
}
for _a in (x for b in BOARD["beats"] for x in b["actions"]):
    _a["why"] = "the story says so"


def _cast(board, cid):
    return next(el for el in board["cast"] if el["id"] == cid)


def _errors(board, script=SCRIPT):
    return storyboard.check(board, script)[1]


def _compile(board=BOARD, fmt=None):
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    return storyboard.compile_timeline(board, world, SCRIPT, words, {}, align.estimate_words(words), None, True, fmt)[0]


@pytest.mark.parametrize("fmt", ["long_16x9", "short_9x16"])
def test_the_four_kinds_compile_and_fit_the_contract(fmt):
    tl = _compile(fmt=fmt)
    schema = json.loads(gen_types.SCHEMA.read_text(encoding="utf-8"))
    assert [e.message for e in Draft7Validator(schema).iter_errors(tl)] == []
    cast = {el["id"]: el for el in tl["cast"]}
    assert cast["map"]["land"].startswith("M") and cast["map"]["route"].count("Q") == 2
    assert [d["at"] for d in cast["years"]["dates"]] == [0, 0.5, 1]
    assert [p["share"] for p in cast["count"]["chart"]["points"]] == [0.1417, 0.025, 1]
    assert cast["quote"]["citation"].startswith("Reiß") and "source_id" not in cast["quote"]
    # drawing them is pencil work
    assert sum(1 for e in tl["sfx"] if "pencil" in e["src"]) == 4


def test_a_quote_card_quotes_a_claim_word_for_word():
    board = copy.deepcopy(BOARD)
    _cast(board, "quote")["quote"] = "The axolotls in Paris bred for the first time"
    assert any("not, word for word, in a claim" in e for e in _errors(board))
    _cast(board, "quote")["quote"] = "the  AXOLOTLS kept in Paris bred"  # case and spacing do not matter
    assert _errors(board) == []
    _cast(board, "quote")["source_id"] = "nobody"
    assert any("source 'nobody' is not in the episode's sources" in e for e in _errors(board))


def test_numbers_on_charts_and_timelines_need_a_claim():
    board = copy.deepcopy(BOARD)
    _cast(board, "count")["chart"]["points"][2]["value"] = 250
    _cast(board, "years")["dates"][2]["year"] = 1867
    errors = _errors(board)
    assert any("number 250" in e for e in errors) and any("number 1867" in e for e in errors)


def test_timeline_dates_go_forward():
    board = copy.deepcopy(BOARD)
    _cast(board, "years")["dates"].reverse()
    assert any("dates go forward in time" in e for e in _errors(board))


def test_map_names_keep_off_each_other_and_the_route():
    fig = geo.map_figure(STOPS, 0.6)
    sides = {s["place"]: s["side"] for s in fig["stops"]}
    boxes = [geo._label_box(s["x"], s["y"], s["place"], s["side"]) for s in fig["stops"]]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], sides
    assert all(0 <= s["x"] <= 1000 and 0 <= s["y"] <= 600 for s in fig["stops"])


def test_a_given_region_frames_the_map():
    fig = geo.map_figure(STOPS[:2], 0.6, region=[-110, 10, -80, 30])
    xs = [s["x"] for s in fig["stops"]]
    assert 300 < xs[0] < xs[1] < 500   # both a little left of the middle of [-110, -80] (its middle is -95)


def test_draw_works_on_the_new_kinds_only_where_it_means_something():
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"][1]["do"] = "count"
    board["beats"][0]["actions"][1]["to"] = 6
    with pytest.raises((StoryboardError, AssertionError)):
        _compile(board)


def test_dates_close_in_time_are_pushed_apart_on_the_bar():
    from studio.storyboard import DATE_MIN_GAP, date_positions
    at = date_positions([1559, 1634, 1636, 1637])
    assert at[0] == 0 and at[-1] == 1
    gap = DATE_MIN_GAP / 3
    assert all(b - a >= gap - 1e-3 for a, b in zip(at, at[1:]))
    assert date_positions([1600, 1700, 1800]) == [0, 0.5, 1]  # far apart: in proportion to time


def test_a_map_name_stays_inside_the_map_rather_than_avoid_the_route():
    from studio import geo
    stops = [{"place": "Leiden", "x": 100, "y": 80}, {"place": "Augsburg", "x": 350, "y": 250},
             {"place": "Constantinople", "x": 900, "y": 520}]
    for s, side in zip(stops, geo.place_labels(stops, 600)):
        x0, y0, x1, y1 = geo._label_box(s["x"], s["y"], s["place"], side)
        assert x0 >= 0 and x1 <= geo.BOX_W and y0 >= 0 and y1 <= 600, (s["place"], side)


# --- long_16x9 framing (longform_test_atlantic_cable, PLAN §10 2026-12-17) ------------------------------------
ATLANTIC = [{"place": "Valentia", "lon": -10.3, "lat": 51.9}, {"place": "Trinity Bay", "lon": -53.5, "lat": 47.8}]


def test_a_wide_map_shows_the_whole_route_and_both_names_with_room_around_them():
    aspect = storyboard.KIND_ASPECT["map_route"]
    fig = geo.map_figure(ATLANTIC, aspect)
    h = geo.BOX_W * aspect
    for s in fig["stops"]:
        x0, y0, x1, y1 = geo._label_box(s["x"], s["y"], s["place"], s["side"])
        assert x0 >= 0 and x1 <= geo.BOX_W and y0 >= 0 and y1 <= h, (s["place"], s["side"])
        assert 0.15 * geo.BOX_W <= s["x"] <= 0.85 * geo.BOX_W, s   # a margin, not a stop at the edge
    for x, y in geo._route_samples(fig["stops"]):
        assert 0 <= x <= geo.BOX_W and 0 <= y <= h


def _pushed_on_the_map(cut: bool) -> dict:
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"].append({"at": "1:Veracruz", "do": "push", "on": "map", "zoom": 2.0, "why": "the port"})
    if not cut:
        del board["beats"][1]["cut"]
    return board


def test_a_cut_after_the_pushed_element_left_brings_the_camera_back_to_the_table():
    tl = _compile(_pushed_on_the_map(cut=True), fmt="long_16x9")
    years_in = next(e["at_ms"] for e in tl["events"] if e["do"] == "enter" and e["on"] == "years")
    x, y, s = storyboard.camera_at(tl["camera"], years_in + 1)
    assert s == pytest.approx(1.0) and x == pytest.approx(tl["width"] / 2) and y == pytest.approx(tl["height"] / 2)


def test_an_element_entering_under_a_close_up_of_one_that_left_is_an_error():
    board = _pushed_on_the_map(cut=False)
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    with pytest.raises(StoryboardError, match="still pushed in on 'map'.*pull to the table or cut first"):
        storyboard.compile_timeline(board, world, SCRIPT, words, {}, align.estimate_words(words), None, True,
                                    "long_16x9")


def test_a_timeline_bar_in_the_center_zone_is_centred_on_a_wide_frame():
    tl = _compile(fmt="long_16x9")
    years = next(el for el in tl["cast"] if el["id"] == "years")
    l, t, r, b = tl["safe"]
    assert years["home"]["x"] * tl["width"] == pytest.approx((l + r) / 2, abs=1)
    assert years["home"]["y"] * tl["height"] == pytest.approx((t + b) / 2, abs=1)


def test_beats_with_only_texts_and_data_glide_on_a_wide_frame_unless_the_board_says_otherwise():
    wide = _compile(fmt="long_16x9")
    assert {b["camera_drift"] for b in wide["beats"]} == {"glide"}       # map, timeline, chart, quote: no picture
    tall = _compile(fmt="short_9x16")
    assert {b["camera_drift"] for b in tall["beats"]} == {"subtle"}
    board = copy.deepcopy(BOARD)
    board["beats"][0]["camera_drift"] = "none"
    assert _compile(board, fmt="long_16x9")["beats"][0]["camera_drift"] == "none"
