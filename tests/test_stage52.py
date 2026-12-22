"""Stage v5.2 (PR 2): cutout and title_card kinds, focus (depth of field), the world's look (easing, texture,
captions, cutout edge) and a second world, modern_dossier. All decisions are made here, in Python, and carried by
timeline.json; these tests need no render."""
import copy
import dataclasses
import json
import re

import pytest
from jsonschema import Draft7Validator
from PIL import Image

from studio import align, animatic, assets, config, gen_types, layout, storyboard
from studio.assets import AssetRecord
from tests.test_storyboard import PHOTO, SCRIPT

WORLDS = ("naturalist_table", "modern_dossier")
CUTOUT = AssetRecord(0, "cutout", "File:Axolotl-2193331 1280.webp", "assets/cast_axo.png", 482, 450,
                     "A", "CC0", "", "", "A / CC0")
TIMELINE_SCHEMA = json.loads(gen_types.SCHEMA.read_text(encoding="utf-8"))

BOARD = {
    "version": 1,
    "world": {"id": "naturalist_table"},
    "opening": {"camera": {"on": "photo", "fit": "cover"}},
    "cast": [
        {"id": "photo", "kind": "print", "layout": {"zone": "center"},
         "source": {"type": "commons_photo", "target": "File:Axolotl.jpg"}, "caption": "Axolotl, 2010"},
        {"id": "card", "kind": "title_card", "title": "6 MONTHS LATER"},
        {"id": "axo", "kind": "cutout", "hero": True, "layout": {"zone": "grid_2x1_a"},
         "source": {"type": "commons_photo", "target": "File:Axolotl-2193331 1280.webp"},
         "caption": "Axolotl, cut from a photo"},
        {"id": "marks", "kind": "tally", "count": 34, "layout": {"zone": "grid_2x1_b"}},
    ],
    "beats": [
        {"id": "hook", "at": "1:Can", "question": "What is this?", "job": "identify", "actions": [
            {"at": "1:Can", "do": "enter", "on": "photo", "dur": 0},
            {"at": "1:Paris", "do": "pull", "on": "table", "dur": 500},
            {"at": "1:1865", "do": "stamp", "on": "photo", "text": "PARIS 1865"},
        ]},
        {"id": "break", "at": "2:Six", "question": "How?", "job": "prove",
         "cut": {"why": "time_or_place_jumps", "camera": {"on": "table"}},
         "actions": [
             {"at": "2:Six", "do": "exit", "on": "photo"},
             {"at": "2:Six", "do": "enter", "on": "card"},
             {"at": "2:larvae", "do": "enter", "on": "axo"},
             {"at": "2:babies", "do": "mark", "on": "axo", "shape": "circle", "point": {"x": 0.6, "y": 0.3}},
             {"at": "2:Nobody", "do": "enter", "on": "marks"},
             {"at": "2:why", "do": "pull", "on": "table", "dur": 600},
         ]},
    ],
}


def _why(board):
    board = copy.deepcopy(board)
    for beat in board["beats"]:
        for a in beat["actions"]:
            a.setdefault("why", "the story says so")
    return board


def _board(world="naturalist_table", change=None):
    board = _why(BOARD)
    board["world"]["id"] = world
    if change:
        change(board)
    return board


def _errors(board):
    return storyboard.check(board, SCRIPT)[1]


def _compile(board, fmt="short_9x16", cutout=CUTOUT):
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    duration = align.estimate_words(words)
    return storyboard.compile_timeline(board, world, SCRIPT, words, {"photo": PHOTO, "axo": cutout}, duration,
                                       None, True, fmt)[0]


def _cast(tl, cid):
    return next(c for c in tl["cast"] if c["id"] == cid)


# --- the worlds --------------------------------------------------------------------------------------

@pytest.mark.parametrize("world", WORLDS)
def test_every_world_fits_the_world_schema(world):
    assert storyboard.load_world(world)["id"] == world


def test_the_dossier_is_a_different_look_not_a_recolour():
    nat, dos = (storyboard.load_world(w) for w in WORLDS)
    assert dos["sets"]["light"]["surface"] == "#14171C" and dos["sets"]["dark"]["surface"] == "#0B0D10"
    assert (dos["accent"], dos["stamp"]) == ("#6FA3BF", "#F43F5E")   # an editorial accent, not neon cyan
    assert dos["print"]["border_color"] == dos["cutout"]["outline_color"] == "#F1ECE1"   # warm paper
    assert dos["lift"]["pool"] > 0 and "lift" not in nat     # depth under prints and cutouts on the dark desk
    assert dos["stamp_place"]["x"] > 0.6                       # stamps the corner, not the object's centre
    assert dos["label"]["font"] == "display" and nat["label"]["font"] == "serif"
    assert (nat["motion"]["easing"], dos["motion"]["easing"]) == ("smooth_cubic", "editorial_snap")
    assert dos["motion"]["dur_ms"]["enter"] < nat["motion"]["dur_ms"]["enter"]
    assert nat["cutout"]["boil"] and dos["cutout"]["boil"] is None


# --- one storyboard, two worlds ---------------------------------------------------------------------

@pytest.mark.parametrize("world", WORLDS)
@pytest.mark.parametrize("fmt", ["short_9x16", "long_16x9"])
def test_the_same_storyboard_compiles_in_both_worlds_and_fits_the_contract(world, fmt):
    tl = _compile(_board(world), fmt)
    problems = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft7Validator(TIMELINE_SCHEMA).iter_errors(tl)]
    assert problems == []
    w = storyboard.load_world(world)
    assert tl["world"]["id"] == world and tl["world"]["motion"] == {"easing": w["motion"]["easing"]}
    for k in ("texture", "captions", "cutout", "depth", "title_card"):
        assert tl["world"][k] == w[k]
    assert "foley" not in tl["world"] and "dur_ms" not in tl["world"]["motion"]


def test_the_world_sets_the_pace_of_the_same_storyboard():
    enter = {w: next(e for e in _compile(_board(w))["events"] if e["do"] == "enter" and e["on"] == "axo")
             for w in WORLDS}
    assert enter["naturalist_table"]["dur_ms"] == 500 and enter["modern_dossier"]["dur_ms"] == 320


def test_snap_leaves_at_once_and_settles_like_remotion():
    keys = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 0.0, "y": 0.0, "scale": 1.0},
            {"at_ms": 0, "dur_ms": 1000, "cut": False, "x": 100.0, "y": 0.0, "scale": 1.0}]
    smooth = storyboard.camera_at(keys, 250, "smooth_cubic")[0]
    snap = storyboard.camera_at(keys, 250, "editorial_snap")[0]
    assert smooth == pytest.approx(100 * 4 * 0.25 ** 3)          # Easing.inOut(Easing.cubic)
    assert snap == pytest.approx(100 * (1 - 0.75 ** 4))          # Easing.out(Easing.poly(4))
    assert snap > 5 * smooth
    state_ts = (config.REMOTION_DIR / "src" / "stage" / "state.ts").read_text()
    assert "editorial_snap: {move: Easing.out(Easing.poly(4))" in state_ts
    assert set(storyboard.EASINGS) == set(json.loads(storyboard.WORLD_SCHEMA_PATH.read_text())
                                          ["properties"]["motion"]["properties"]["easing"]["enum"])


def test_caption_size_comes_from_the_world():
    nat, dos = (storyboard.caption_metrics(storyboard.load_world(w)["captions"]) for w in WORLDS)
    assert nat.px == 88 and dos.px == 86
    assert nat.half_h >= 88 * 0.56 and dos.char_w < nat.char_w   # Inter Tight is narrower than Inter


# --- cutout -----------------------------------------------------------------------------------------

def test_a_cutout_is_real_material_with_a_paper_edge():
    tl = _compile(_board())
    axo = _cast(tl, "axo")
    assert axo["kind"] == "cutout" and axo["src"] == "assets/cast_axo.png" and axo["credit"] == "CC0"
    assert axo["aspect"] == pytest.approx(450 / 482, abs=1e-4)
    assert any(e["do"] == "mark" and e["on"] == "axo" for e in tl["events"])


@pytest.mark.parametrize("change, message", [
    (lambda b: b["cast"][2].pop("source"), "a cutout needs 'source'"),
    (lambda b: b["cast"][2].pop("caption"), "real material needs a caption"),
    (lambda b: b["cast"][2].update(source={"type": "paper_video", "target": "PMC1/v.mp4"}),
     "a paper_video is footage, not a cutout"),
])
def test_cutout_rules(change, message):
    assert any(message in e for e in _errors(_board(change=change)))


def test_a_cutout_box_includes_its_paper_edge():
    world = storyboard.load_world("naturalist_table")
    geo = layout.geometry("short_9x16")
    edge = world["cutout"]["outline_px"]
    look = layout.Look(450 / 482, edge)
    place = layout.resolve({"zone": "grid_2x1_a"}, look, geo)
    w = place["w"] * geo.width
    (x0, y0, x1, y1), *_ = layout.boxes(place, look, None, geo)
    assert y1 - y0 == pytest.approx((w - 2 * edge) * 450 / 482 + 2 * edge)


def test_a_cutout_on_top_of_a_print_does_not_compile():
    def clash(b):
        b["cast"][2]["layout"] = {"zone": "center"}
        b["beats"][0]["actions"].append({"at": "1:happened", "do": "enter", "on": "axo", "why": "w"})
        b["beats"][1]["actions"] = [a for a in b["beats"][1]["actions"] if a.get("on") != "axo"]
    with pytest.raises(storyboard.StoryboardError, match="'axo' and 'photo' overlap|'photo' and 'axo' overlap"):
        _compile(_board(change=clash))


def test_the_asset_pipeline_cuts_a_cutout_from_any_picture(tmp_path, monkeypatch):
    ep = tmp_path / "ep"
    (ep / "manual").mkdir(parents=True)
    Image.new("RGB", (40, 30), "white").save(ep / "manual" / "fox.jpg")
    cut = []

    def fake_cutout(src, dest):
        cut.append(src.name)
        Image.new("RGBA", (20, 10)).save(dest)
        return 20, 10
    monkeypatch.setattr(assets, "make_cutout", fake_cutout)
    cast = [{"id": "fox", "kind": "cutout", "caption": "A fox",
             "source": {"type": "manual", "target": "fox.jpg", "credit": "Me", "license": "CC0"}}]
    rec = assets.fetch_cast(cast, ep)["fox"]
    assert cut == ["cast_fox.jpg"] and rec.type == "cutout" and rec.path == "assets/cast_fox.png"
    assert (rec.width, rec.height) == (20, 10) and not (ep / "assets" / "cast_fox.jpg").exists()
    assert any(k.endswith("|cutout") for k in json.loads((ep / "assets" / "_meta.json").read_text()))
    assets.fetch_cast(cast, ep)
    assert cut == ["cast_fox.jpg"]                                   # the second build reuses it


def test_a_commons_cutout_uses_the_commons_cutout_path(tmp_path, monkeypatch):
    seen = []

    def fake_commons(block_id, vtype, target, assets_dir, crop=None, stem=""):
        seen.append(vtype)
        return AssetRecord(block_id, vtype, target, f"assets/{stem}.png", 10, 10, "A", "CC0", "", "", "A / CC0")
    monkeypatch.setattr(assets, "_fetch_commons", fake_commons)
    cast = [{"id": "axo", "kind": "cutout", "caption": "x", "source": {"type": "commons_photo", "target": "File:A.jpg"}}]
    assert assets.fetch_cast(cast, tmp_path)["axo"].type == "cutout" and seen == ["cutout"]


# --- title card -------------------------------------------------------------------------------------

@pytest.mark.parametrize("fmt, hold", [("short_9x16", 1000), ("long_16x9", 2500)])
def test_a_title_card_leaves_after_the_world_hold(fmt, hold):
    tl = _compile(_board(), fmt)
    enter, leave = ([e for e in tl["events"] if e.get("on") == "card" and e["do"] == d][0] for d in ("enter", "exit"))
    assert leave["at_ms"] == enter["at_ms"] + enter["dur_ms"] + hold
    card = _cast(tl, "card")
    l, t, r, b = tl["safe"]
    assert card["title"] == "6 MONTHS LATER"
    assert card["home"]["w"] == pytest.approx((r - l) / tl["width"], abs=1e-4)


def test_a_title_card_covers_the_table_without_a_collision():
    def over_photo(b):   # the card arrives while the photo is still on the table, in the same centre zone
        b["beats"][1]["actions"][0]["at"] = "2:later"
    tl = _compile(_board(change=over_photo))
    assert {e["on"] for e in tl["events"] if e["do"] == "enter"} >= {"photo", "card"}


def test_a_storyboard_exit_wins_over_the_hold():
    def exit_early(b):
        b["beats"][1]["actions"].insert(2, {"at": "2:later", "do": "exit", "on": "card", "why": "w"})
    tl = _compile(_board(change=exit_early))
    assert len([e for e in tl["events"] if e.get("on") == "card" and e["do"] == "exit"]) == 1


@pytest.mark.parametrize("change, message", [
    (lambda b: b["cast"][1].update(title="ONE TWO THREE FOUR FIVE SIX SEVEN"), "at most 6 words"),
    (lambda b: b["cast"][1].update(layout={"zone": "center"}), "takes no layout"),
    (lambda b: b["cast"][1].update(title="7 MONTHS LATER"), "shows the number 7"),
    (lambda b: b["beats"][1]["actions"].insert(2, {"at": "2:later", "do": "push", "on": "card", "why": "w"}),
     "only enters and leaves"),
    (lambda b: b["beats"][1]["cut"].update(camera={"on": "card"}), "a title card is over it"),
    (lambda b: b["cast"][2].update(title="AXOLOTL"), "only a title_card has a title"),
])
def test_title_card_rules(change, message):
    assert any(message in e for e in _errors(_board(change=change)))


def test_title_cards_allow_full_stops_and_six_words():
    assert _errors(_board(change=lambda b: b["cast"][1].update(title="NO GILLS. NO CHOICE."))) == []


# --- focus (depth of field) -------------------------------------------------------------------------

def test_focus_follows_the_story():
    tl = _compile(_board())
    words = align.script_words(SCRIPT)
    align.estimate_words(words)
    at = {}
    for w in words:
        at.setdefault(f"{w.block_id}:{w.text.strip('.,?')}", w.start_ms)
    assert [(f["at_ms"], f["on"], f["state"]) for f in tl["focus"]] == [
        (0, "photo", "active"),
        (at["1:Paris"], "photo", "normal"),                 # pull: the context, all back to normal
        (at["1:1865"], "photo", "active"),                  # stamp takes the eye
        (at["2:larvae"], "axo", "active"),                  # the title card is not part of it
        (at["2:Nobody"], "marks", "active"),                # a new thing arrives ...
        (at["2:Nobody"], "axo", "background"),              # ... and the hero steps back
        (at["2:why"], "axo", "normal"),
        (at["2:why"], "marks", "normal"),
    ]


def _ev(t, do, on=None):
    return {"at_ms": t, "do": do, **({"on": on} if on else {})}


def test_backdrops_never_step_back_and_any_change_brings_a_thing_forward():
    cast = {"map": {"kind": "map_route"}, "a": {"kind": "print"}, "b": {"kind": "drawing"},
            "src": {"kind": "label", "style": "source"}}
    track = storyboard.focus_track([_ev(0, "enter", "map"), _ev(10, "enter", "src"), _ev(100, "enter", "a"),
                                    _ev(200, "push", "b"), _ev(200, "enter", "b"), _ev(300, "label", "a"),
                                    _ev(400, "exit", "a"), _ev(500, "still")], cast)
    states = [(f["at_ms"], f["on"], f["state"]) for f in track]
    assert (100, "map", "background") not in states and all(f["on"] != "src" for f in track)
    assert (200, "a", "background") in states and (300, "a", "active") in states
    assert (500, "b", "normal") in states and (500, "a", "normal") not in states   # a left at 400


def test_focus_is_drawn_from_the_world_depth():
    stage = (config.REMOTION_DIR / "src" / "stage" / "Stage.tsx").read_text()
    assert "backgroundAt(tl.focus, el.id, ms, tl.world.depth.ms)" in stage
    assert "d.blur_px" in stage and "d.brightness" in stage and "d.opacity" in stage


# --- nothing of one world is hard-coded in the renderer --------------------------------------------

RENDERER = ["stage/Stage.tsx", "stage/state.ts", "stage/components/Captions.tsx", "stage/components/Grain.tsx"]


@pytest.mark.parametrize("path", RENDERER)
def test_the_renderer_takes_colours_and_sizes_from_the_timeline(path):
    text = (config.REMOTION_DIR / "src" / path).read_text()
    assert re.findall(r"#[0-9A-Fa-f]{6}\b", text) == []
    assert "Math.random" not in text
    assert "WebkitTextStroke" not in text           # captions: no hard outline any more


def test_no_world_colour_is_hard_coded_in_python():
    colours = {c.upper() for w in WORLDS for c in re.findall(r"#[0-9A-Fa-f]{6}", (storyboard.WORLDS_DIR / f"{w}.json").read_text())}
    for path in (config.ROOT_DIR / "studio").glob("*.py"):
        found = {c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}", path.read_text())}
        assert not found & colours, f"{path.name}: {found & colours}"


@pytest.mark.parametrize("world", WORLDS)
def test_the_animatic_card_is_written_on_the_world_paper(world):
    w = storyboard.load_world(world)
    p = animatic.palette(w)
    assert (p["paper"], p["ink"], p["cut"]) == (w["print"]["border_color"], w["print"]["ink"], w["stamp"])


def test_texts_beside_a_small_element_wrap_inside_the_safe_frame():
    geo = layout.geometry("short_9x16")
    look = layout.Look(2.0, 12, strip="Auguste Duméril, cut from a carte de visite · Nadar · CC0")
    for x in (0.4, 0.62):
        place = {"x": x, "y": 0.3, "w": 120 / geo.width}
        body, text = layout.boxes(place, look, None, geo)
        assert geo.safe[0] <= text[0] and text[2] <= geo.safe[2]
        assert text[3] - text[1] > look.strip_size * layout.LINE_H        # it wrapped, it did not run off
    stage = (config.REMOTION_DIR / "src" / "stage" / "Stage.tsx").read_text()
    assert f"Math.min({layout.BESIDE_TEXT_W}," in stage


# --- captions keep clear of source strips (PR 3) -----------------------------------------------------

def test_a_caption_moves_off_a_source_strip_it_would_touch():
    geo = layout.geometry("short_9x16")
    look = layout.Look(3.26, 8, strip="Auguste Duméril, cut from a photo · CC0")
    w = 342.0
    body = (300.0, 655.0, w, (w - 16) * 3.26 + 16)                       # a tall cutout, its foot at ~1194
    strip = storyboard._strip_rect(body, look, geo)
    spans = {"axo": [(0, 10_000, body, body)], "axo" + storyboard.STRIP_KEY: [(0, 10_000, strip, strip)]}
    still = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    page = {"start_ms": 1000, "end_ms": 1800, "words": [{"text": "babies.", "start_ms": 1000, "end_ms": 1800}]}
    top = storyboard.CAPTION_Y - storyboard.CAPTION_HALF_H
    assert strip[1] + strip[3] / 2 > top - storyboard.STRIP_GAP                # the strip would touch the caption
    assert body[1] + body[3] / 2 < top                                         # ... the body would not
    moved = storyboard.place_captions([dict(page)], still, spans, geo)[0]
    assert moved.get("y") not in (None, storyboard.CAPTION_Y)
    del spans["axo" + storyboard.STRIP_KEY]
    assert "y" not in storyboard.place_captions([dict(page)], still, spans, geo)[0]


def test_the_dossier_demo_caption_no_longer_touches_the_cutout_strip():
    """The PR 2 demo frame at 6.4 s: a tall cutout (Duméril, 531 x 1731) in left_half, its strip just above
    the caption."""
    def big(b):
        b["cast"][2]["layout"] = {"zone": "left_half"}
        b["cast"][3]["layout"] = {"zone": "right_half"}
        b["beats"][1]["actions"][3]["point"] = {"x": 0.5, "y": 0.14}
    tall = dataclasses.replace(CUTOUT, width=531, height=1731)
    tl = _compile(_board("modern_dossier", big), cutout=tall)
    page = next(p for p in tl["captions"] if p["start_ms"] <= 6400 < p["end_ms"])
    assert page.get("y", storyboard.CAPTION_Y) != storyboard.CAPTION_Y


@pytest.mark.parametrize("change, message", [
    (lambda b: b["cast"][0].update(source={"type": "pexels_video", "target": "2001"}), "is footage, not a print"),
    (lambda b: b["cast"][0].update(source={"type": "met_object", "target": "Still life"}), "numeric id"),
    (lambda b: b["cast"][0].update(source={"type": "pexels_photo", "target": "File:A.jpg"}), "numeric id"),
])
def test_new_source_types_are_checked(change, message):
    assert any(message in e for e in _errors(_board(change=change)))


def test_a_met_print_passes_the_rules():
    assert _errors(_board(change=lambda b: b["cast"][0].update(
        source={"type": "met_object", "target": "436121"}))) == []
