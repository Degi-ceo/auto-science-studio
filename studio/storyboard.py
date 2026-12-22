"""storyboard.json: the plan of what is on screen, compiled to timeline v5 (PLAN.md 4.4, PLAN_v5 5-6).

The script says what is spoken and proves it. The storyboard says what the viewer sees: one world,
a cast of elements with a home on the table, and beats anchored on spoken words. Every beat names
the viewer's question and the picture's job; every cut names its reason; every effect comes from
one closed vocabulary in which it has exactly one meaning. A storyboard that breaks a rule does not
compile.
"""
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from jsonschema import Draft7Validator

from studio import citation, config, geo, layout
from studio.align import Word, norm, script_words
from studio.captions import FILLER, caption_pages, on_a_stamp, speech_spans

SCHEMA_PATH = config.ROOT_DIR / "schemas" / "storyboard.schema.json"
WORLD_SCHEMA_PATH = config.ROOT_DIR / "schemas" / "world.schema.json"
WORLDS_DIR = config.ROOT_DIR / "worlds"

# The effect vocabulary. One meaning each; the animatic prints the meaning next to every use.
VOCAB: dict[str, dict] = {
    "enter": {"means": "a new thing is put on the table", "kinds": "*", "sound": True},
    "exit": {"means": "it has done its job and leaves", "kinds": "*", "sound": True},
    "move": {"means": "it changes place in the story", "kinds": "*", "sound": True, "need": ["to"]},
    "state": {"means": "the subject itself changed", "kinds": ["drawing"], "sound": True, "need": ["to"]},
    "draw": {"means": "a journey, a span of time, a chain of reasoning or the data drawn out",
             "kinds": ["route", "chain", "map_route", "timeline_bar", "chart", "quote_card"], "sound": True},
    "stamp": {"means": "fixed fact: place and date", "kinds": ["print", "cutout"], "sound": True, "need": ["text"]},
    "mark": {"means": "this mark is the evidence (on a label: an underline, the word said again)",
             "kinds": ["print", "footage", "drawing", "cutout", "label"], "need": ["shape", "point"]},
    "label": {"means": "a name, date or number", "kinds": ["print", "footage", "drawing", "tally", "cutout"],
              "need": ["text"]},
    "count": {"means": "a number to keep", "kinds": ["tally"], "sound": True, "need": ["to"]},
    "push": {"means": "look closer at this detail", "kinds": "*", "need": ["on"]},
    "pull": {"means": "here is the context", "kinds": "*"},
    "punch": {"means": "this is the surprise", "kinds": "*", "sound": True, "need": ["on"]},
    "still": {"means": "this is the question (music drops)", "kinds": []},
    "hush": {"means": "the music stops; the words land alone", "kinds": []},
}
JOBS = {
    "identify": "show what is being named",
    "prove": "show the evidence for what is said",
    "consequence": "show what follows",
    "question": "hold the question open",
    "mood": "set a feeling (at most 1 beat in 6, never in the first 10 s)",
}
CUT_REASONS = {
    "question_changes": "the viewer's question changes",
    "viewer_wants_to_see": "the words made the viewer want to see it",
    "time_or_place_jumps": "time or place jumps",
    "return_to_opening": "back to the opening picture with a new meaning",
}

# Drawn figures the renderer knows. aspect = height / width.
FIGURES: dict[str, dict] = {
    "axolotl": {"states": ["gilled", "small_gills", "land", "cut"], "aspect": 0.42},
    "tadpole": {"states": [], "aspect": 0.45},
    "eggs": {"states": [], "aspect": 0.6},
    "tank": {"states": [], "aspect": 0.62},
    "drop": {"states": [], "aspect": 1.3},
    "tulip": {"states": ["plain", "broken"], "aspect": 1.5},
    "bulb": {"states": [], "aspect": 0.9},
}
KIND_ASPECT = {"tally": 0.55, "route": 0.4, "chain": 0.3, "label": 0.14,
               "map_route": 0.6, "timeline_bar": 0.24, "quote_card": 0.46, "chart": 0.6}
VIDEO_SOURCES = ("paper_video", "pexels_video", "archive_video")
ID_SOURCES = ("met_object", "pexels_photo", "pexels_video")   # the target is a numeric id
REAL_KINDS = ("print", "footage", "cutout")   # real material: a source, a caption and a credit strip
OVERLAY_KINDS = ("title_card",)               # over the whole safe frame, off the table: no place, no collisions
TITLE_WORDS = 6
TEXT_KINDS = ("label", "route", "chain", "map_route", "timeline_bar", "quote_card", "chart")  # kinds that are on-screen text by themselves
MAX_TEXTS = 2          # on-screen texts at once, besides captions and source strips
MAX_STILL_MS = 4000    # longest stretch with nothing changing on screen while a picture is on the table (its drift moves it)
# ... and while only texts and drawn data are (a dark table with a few words): strictly under what studio/watch.py
# calls frozen, since no drift shows there (longform_test_atlantic_cable: 16 freezes of 2.5-11 s, PLAN §10 2026-12-18)
MAX_BARE_STILL_MS = round(config.FROZEN_MIN_S * 1000) - 1
# Anti-slop (PLAN §10, 2026-12-18): a beat may show nothing but words (labels, a route or chain of words, no
# picture, no data) for at most this long in total; title and quote cards are their own kinds and exempt.
# A beat's `text_only: {why}` is the explicit exception.
TEXT_ONLY_MAX_MS = 3000
BARE_TEXT_KINDS = ("label", "route", "chain")
EXEMPT_TEXT_KINDS = ("title_card", "quote_card")
MAX_ASSET_SHOWINGS = 2   # the same picture at most twice an episode, unless its cast element is a `motif`
MAX_EMPTY_MS = 400     # longest stretch with nothing but the bare table (and captions) on screen
MAX_SOUNDS = 5         # sound effects per film (accents; the world's foley does not count)
FOLEY_DIR = config.SFX_DIR / "foley"
CAMERA_ACTIONS = ("push", "pull", "punch", "still")  # the camera is not on the table: no foley under these
MOOD_SHARE = 6         # at most one mood beat in this many
NO_MOOD_MS = 10_000
FIT_MARGIN = 0.92
STAMP_HOLD_MS = 1200
HUSH_MS = 1500         # a hush without 'dur': the music is out this long (mix.py ramps it out and back)
LAND_SLACK_MS = 150    # a change may run this far into the next beat
STACK_MS = 600         # a loud change holds the eye at least this long, or for as long as it moves
# Changes that pull the eye. Labels, counts, exits and source credits are quiet; a 0 ms swap belongs to its cut.
LOUD = {"enter", "move", "state", "draw", "stamp", "mark", "push", "pull", "punch"}
COVER_OVERSCAN = 1.02  # a little extra so no edge pixel of the print shows
# Captions (burned, 9:16) stay off the subject (PLAN 13 Etap 3): where each page would cover a drawing, print or
# footage at any moment it is shown, it goes to the nearest free height. Sizes follow theme.ts (size.caption,
# Captions OUTLINE); CAPTION_Y is layout.captionY there (a test keeps them equal).
CAPTION_Y = 1290
CAPTION_PX = 88
CAPTION_HALF_H = 66            # half the height of one line with its outline
CAPTION_CHAR_W = 0.58          # average glyph width, in em, of Inter 800
CAPTION_YS = (1290, 1410, 1170, 330)  # tried in this order; 1410 keeps the bottom 420 px clear
CAPTION_STEP_MS = 100
CAPTION_HIDDEN = 0.2           # mean share of the caption box on a subject before the page moves
CAPTION_GAIN = 0.4             # ... and it moves only where that drops to this fraction or less
STRIP_GAP = 12                 # px a caption keeps from a source strip
STRIP_TOUCH = 0.0              # a caption never touches a strip or label, not even while it slides in (owner's review)
STRIP_HIDDEN_AT = 1.5          # Stage.tsx stripFade: a source strip is below a quarter of its opacity from this zoom
FRAME_MS = 1000 / config.FPS   # strips and labels are checked on every frame of a page
MARK_GAP = 16                  # px a caption keeps from an evidence mark
MARK_TOUCH = 0.15              # share of a page a caption may touch a mark (the mark drawing on or the camera arriving)
MARK_R_MAX = 260               # Stage.tsx: a mark is at most this many px on screen ...
MARK_STROKE_MAX = 26           # ... and its stroke at most this many
# a mark's `size` (its width as a share of the element's width, 0.03-0.8) is range-checked by the schema
# how wide each shape is in its radius r (Stage.tsx Marks): an underline runs from -1.6r to +1.6r
MARK_SPAN = {"underline": 3.2, "circle": 2.0, "cross": 2.0, "arrow": 2.4}
SUBJECT_KINDS = ("drawing", "print", "footage", "cutout")
FREEZE_HOLD_MS = 300   # footage holds its frame this long after a mark on it is drawn


class StoryboardError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


# --- loading ------------------------------------------------------------------------------------

def load_world(world_id: str) -> dict:
    path = WORLDS_DIR / f"{world_id}.json"
    if not path.exists():
        known = sorted(p.stem for p in WORLDS_DIR.glob("*.json"))
        raise StoryboardError([f"world '{world_id}' is not in worlds/ (known: {', '.join(known)})"])
    world = json.loads(path.read_text(encoding="utf-8"))
    errs = [f"worlds/{world_id}.json {'/'.join(map(str, e.path))}: {e.message}"
            for e in Draft7Validator(json.loads(WORLD_SCHEMA_PATH.read_text())).iter_errors(world)]
    if errs:
        raise StoryboardError(errs)
    return world


def parse_anchor(anchor: str) -> tuple[int, list[str], int]:
    block, rest = anchor.split(":", 1)
    nth = 1
    if "#" in rest:
        rest, n = rest.rsplit("#", 1)
        nth = int(n)
    return int(block), [norm(t) for t in rest.replace("—", " ").split() if norm(t)], nth


def find_anchor(anchor: str, words: list[Word]) -> int | None:
    """Index into `words` of the first word of the anchor, or None."""
    block, want, nth = parse_anchor(anchor)
    if not want:
        return None
    idx = [i for i, w in enumerate(words) if w.block_id == block]
    have = [norm(words[i].text) for i in idx]
    seen = 0
    for i in range(len(have) - len(want) + 1):
        win = have[i:i + len(want)]
        if win[:-1] == want[:-1] and win[-1].startswith(want[-1]) and (len(want) > 1 or win[0] == want[0]
                                                                        or win[0].startswith(want[0])):
            seen += 1
            if seen == nth:
                return idx[i]
    return None


def _is_text(t: str) -> list[str]:
    out = []
    if len(t.split()) > 4:
        out.append("more than 4 words (names, dates, numbers and labels only, never a sentence)")
    if t.rstrip().endswith("."):
        out.append("ends with a full stop (a label, not a sentence)")
    return out


_NUMBER_WORDS = {w: str(n) for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}


def _claimed_numbers(script: dict) -> set[str]:
    """Numbers the script's claims back, written as digits or as words (six -> 6)."""
    from studio.script import numbers
    out: set[str] = set()
    for b in script["blocks"]:
        for c in b.get("claims", []):
            for t in (c.get("quote", ""), c["text"]):
                out |= numbers(t) | {_NUMBER_WORDS[w] for w in re.findall(r"[a-z]+", t.lower()) if w in _NUMBER_WORDS}
    return out


def _shown_numbers(sb: dict) -> list[tuple[str, str]]:
    """(where, number) for every number the storyboard puts on screen, credits and source strips aside."""
    from studio.script import numbers
    out = []
    for el in sb["cast"]:
        if el.get("style") == "source":
            continue
        texts = [el.get("text"), el.get("title"), el.get("from"), el.get("to"), *el.get("items", []),
                 *(s["place"] for s in el.get("stops", [])), *(d["text"] for d in el.get("dates", [])),
                 *(p["label"] for p in el.get("chart", {}).get("points", [])), el.get("chart", {}).get("unit")]
        for t in texts:
            out += [(f"cast '{el['id']}'", n) for n in numbers(t or "")]
        out += [(f"cast '{el['id']}'", str(d["year"])) for d in el.get("dates", [])]
        out += [(f"cast '{el['id']}'", _num(p["value"])) for p in el.get("chart", {}).get("points", [])]
        if el["kind"] == "tally":
            out.append((f"cast '{el['id']}'", str(el.get("count"))))
    for beat in sb["beats"]:
        for a in beat["actions"]:
            where = f"beat '{beat['id']}' {a['do']}"
            out += [(where, n) for n in numbers(a.get("text") or "")]
            if a["do"] == "count":
                out += [(where, str(a[k])) for k in ("to", "highlight") if isinstance(a.get(k), int) and a[k]]
    return out


def _num(v: float) -> str:
    """A value as it is written on screen: 34, 1.5."""
    return f"{v:g}"


def _squash(t: str) -> str:
    return " ".join(t.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"').split()).lower()


def _check_figure_kind(el: dict, script: dict, where: str) -> list[str]:
    """Rules of the drawn-data kinds that the schema cannot say."""
    errors = []
    if el["kind"] == "quote_card" and el.get("quote") and el.get("source_id"):
        sources = {s["id"] for s in script.get("sources", [])}
        if el["source_id"] not in sources:
            errors.append(f"{where}: source '{el['source_id']}' is not in the episode's sources")
        quotes = [c["quote"] for b in script["blocks"] for c in b.get("claims", [])
                  if c.get("source_id") == el["source_id"] and c.get("quote")]
        if not any(_squash(el["quote"]) in _squash(q) for q in quotes):
            errors.append(f"{where}: the quote is not, word for word, in a claim of this chapter "
                          f"from '{el['source_id']}'")
    if el["kind"] == "timeline_bar" and el.get("dates"):
        years = [d["year"] for d in el["dates"]]
        if years != sorted(years) or len(set(years)) < len(years):
            errors.append(f"{where}: dates go forward in time, one per year")
    if el["kind"] == "map_route" and el.get("region"):
        w, s_, e, n = el["region"]
        if not (-180 <= w < e <= 180 and -80 <= s_ < n <= 84):
            errors.append(f"{where}: region is [west, south, east, north] in degrees")
    return errors


def check_foley(world: dict) -> list[str]:
    """Every foley key names a hand on the table (not the camera) and a kind it acts on; every name is a file."""
    errors = []
    kinds = json.loads(SCHEMA_PATH.read_text())["properties"]["cast"]["items"]["properties"]["kind"]["enum"]
    for key, names in world.get("foley", {}).get("on", {}).items():
        do, _, kind = key.partition(".")
        spec = VOCAB.get(do)
        if not spec or do in CAMERA_ACTIONS:
            errors.append(f"world foley '{key}': {do} is not something done on the table")
        elif kind and (kind not in kinds or (spec["kinds"] != "*" and kind not in spec["kinds"])):
            errors.append(f"world foley '{key}': {do} does not happen to a {kind}")
        errors += [f"world foley '{key}': no studio/sfx/foley/{n}.wav" for n in names
                   if not (FOLEY_DIR / f"{n}.wav").exists()]
    return errors


def foley_for(world: dict):
    """A picker: (action, kind) -> the next foley sound for it, in turn, or None."""
    on = world.get("foley", {}).get("on", {})
    turns: dict[str, int] = {}

    def pick(do: str, kind: str) -> str | None:
        key = f"{do}.{kind}" if f"{do}.{kind}" in on else do
        if key not in on:
            return None
        i = turns.get(key, 0)
        turns[key] = i + 1
        return on[key][i % len(on[key])]
    return pick


def check(sb: dict, script: dict) -> tuple[dict, list[str]]:
    """Rules that need no timing. Returns (world, errors)."""
    errors = [f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
              for e in Draft7Validator(json.loads(SCHEMA_PATH.read_text())).iter_errors(sb)]
    if errors:
        return {}, errors
    try:
        world = load_world(sb["world"]["id"])
    except StoryboardError as e:
        return {}, e.errors

    errors += check_foley(world)
    words = script_words(script)
    cast = {}
    for el in sb["cast"]:
        where = f"cast '{el['id']}'"
        if el["id"] in cast:
            errors.append(f"{where}: id used twice")
        cast[el["id"]] = el
        k = el["kind"]
        need = {"print": ["source"], "footage": ["source", "segments"], "drawing": ["figure"], "tally": ["count"],
                "route": ["from", "to"], "chain": ["items"], "label": ["text"], "map_route": ["stops"],
                "timeline_bar": ["dates"], "quote_card": ["quote", "source_id"], "chart": ["chart"],
                "cutout": ["source"], "title_card": ["title"]}[k]
        errors += [f"{where}: a {k} needs '{n}'" for n in need if n not in el]
        errors += _check_figure_kind(el, script, where)
        stype = el.get("source", {}).get("type")
        if k == "footage" and stype not in (None, *VIDEO_SOURCES, "manual"):
            errors.append(f"{where}: footage comes from paper_video, pexels_video, archive_video or manual")
        if k in ("print", "cutout") and stype in VIDEO_SOURCES:
            errors.append(f"{where}: a {stype} is footage, not a {k}")
        if stype in ID_SOURCES and not str(el["source"].get("target", "")).isdigit():
            errors.append(f"{where}: a {stype} target is the object's numeric id, not "
                          f"'{el['source'].get('target')}' (python -m studio.find_assets --source ...)")
        if "title" in el and k != "title_card":
            errors.append(f"{where}: only a title_card has a title")
        if k == "title_card":
            if len(el.get("title", "").split()) > TITLE_WORDS:
                errors.append(f"{where}: a title card holds at most {TITLE_WORDS} words")
            if el.get("layout") or "home" in el or el.get("hero"):
                errors.append(f"{where}: a title card fills the safe frame; it takes no layout, home or hero")
        if el.get("source", {}).get("type") == "manual" and not {"credit", "license"} <= set(el["source"]):
            errors.append(f"{where}: a manual source needs credit and license")
        if k in REAL_KINDS and not el.get("caption"):
            errors.append(f"{where}: real material needs a caption saying what it is and when")
        if el.get("hero") and k not in ("drawing", "print", "cutout"):
            errors.append(f"{where}: the hero is a drawing, a print or a cutout")
        lay = el.get("layout", {})
        positioned = [k for k in ("zone", "rel", "beside", *layout.ORIENTATIONS) if k in lay]
        if "home" in el and positioned:
            errors.append(f"{where}: a place is either 'home' or layout {positioned[0]}, not both")
        elif "home" not in el and k not in OVERLAY_KINDS:
            for o in layout.ORIENTATIONS:
                here = [k for k in ("zone", "rel", "beside") if k in layout.for_orientation(lay, o)]
                if len(here) != 1:
                    errors.append(f"{where}: needs one place in {o}: layout zone, rel or beside "
                                  f"(or a '{o}' override, or a legacy 'home')")
        if any(layout.for_orientation(lay, o).get("beside") == el["id"] for o in layout.ORIENTATIONS):
            errors.append(f"{where}: cannot sit beside itself")
        if "rotate" in el and "tilt_deg" in lay:
            errors.append(f"{where}: rotate and layout tilt_deg say the same thing; keep tilt_deg")
        if abs(lay.get("tilt_deg", el.get("rotate", 0))) > world["print"]["max_rotate"]:
            errors.append(f"{where}: tilt is beyond the world's {world['print']['max_rotate']} degrees")
        if k == "drawing" and "figure" in el:
            fig = FIGURES.get(el["figure"])
            if not fig:
                errors.append(f"{where}: unknown figure '{el['figure']}' (known: {', '.join(FIGURES)})")
            elif fig["states"] and el.get("state", fig["states"][0]) not in fig["states"]:
                errors.append(f"{where}: unknown state '{el['state']}' for {el['figure']}")
        for t in [el.get("text"), el.get("from"), el.get("to"), *el.get("items", [])]:
            if t:
                errors += [f"{where}: '{t}' {p}" for p in _is_text(t)]
        for n, seg in enumerate(el.get("segments", [])):
            if seg["end"] <= seg["start"]:
                errors.append(f"{where}: segment {n + 1} ends before it starts")
            if n > 0 and "at" not in seg:
                errors.append(f"{where}: segment {n + 1} needs 'at' (the word it cuts in on)")
    for el in sb["cast"]:
        for o in layout.ORIENTATIONS:
            b = layout.for_orientation(el.get("layout", {}), o).get("beside")
            if b and b not in cast:
                errors.append(f"cast '{el['id']}': beside unknown element '{b}'")
            elif b and "beside" in layout.for_orientation(cast[b].get("layout", {}), o):
                errors.append(f"cast '{el['id']}': beside '{b}', which is itself placed beside something in {o}")
    heroes = [el["id"] for el in sb["cast"] if el.get("hero")]
    if len(heroes) > 1:
        errors.append(f"only one hero per film, found {', '.join(heroes)}")

    sets = world["sets"]

    def camera_ok(cam: dict, where: str) -> None:
        if cam["on"] != "table" and cam["on"] not in cast:
            errors.append(f"{where}: camera on unknown element '{cam['on']}'")
        elif cam["on"] in cast and cast[cam["on"]]["kind"] in OVERLAY_KINDS:
            errors.append(f"{where}: the camera frames the table; a title card is over it, not on it")

    def anchor_ok(a: str, where: str) -> None:
        if not any(b["id"] == int(a.split(":")[0]) for b in script["blocks"]):
            errors.append(f"{where}: anchor '{a}' names a block that does not exist")
        elif find_anchor(a, words) is None:
            errors.append(f"{where}: anchor '{a}' is not in that block's narration")

    camera_ok(sb["opening"]["camera"], "opening")
    if sb["opening"].get("set", "light") not in sets:
        errors.append(f"opening: set '{sb['opening']['set']}' is not in the world (has {', '.join(sets)})")
    for el in sb["cast"]:
        for seg in el.get("segments", []):
            if "at" in seg:
                anchor_ok(seg["at"], f"cast '{el['id']}'")

    ids = set()
    punches = sounds = moods = 0
    for i, beat in enumerate(sb["beats"]):
        where = f"beat '{beat['id']}'"
        if beat["id"] in ids:
            errors.append(f"{where}: id used twice")
        ids.add(beat["id"])
        anchor_ok(beat["at"], where)
        if i == 0 and beat["job"] == "mood":
            errors.append(f"{where}: the first beat cannot be mood; it is the hook")
        moods += beat["job"] == "mood"
        if i == 0 and "cut" in beat:
            errors.append(f"{where}: the first beat has no cut; its picture is the opening")
        cut = beat.get("cut")
        if cut:
            if cut.get("camera"):
                camera_ok(cut["camera"], where)
            if cut.get("set") and cut["set"] not in sets:
                errors.append(f"{where}: set '{cut['set']}' is not in the world")
        for j, a in enumerate(beat["actions"]):
            aw = f"{where} action {j + 1} ({a['do']})"
            anchor_ok(a["at"], aw)
            if not a.get("why", "").strip():
                errors.append(f"{aw}: needs 'why': what in the story makes this happen now")
            spec = VOCAB[a["do"]]
            for n in spec.get("need", []):
                if n not in a:
                    errors.append(f"{aw}: needs '{n}'")
            on = a.get("on")
            if a["do"] in ("still", "hush"):
                if on:
                    errors.append(f"{aw}: {a['do']} is about the whole film, it takes no 'on'")
            elif a["do"] == "pull" and on in (None, "table"):
                pass
            elif on not in cast:
                errors.append(f"{aw}: 'on' must name a cast element, got {on!r}")
            else:
                el = cast[on]
                if el["kind"] in OVERLAY_KINDS and a["do"] not in ("enter", "exit"):
                    errors.append(f"{aw}: a title card only enters and leaves")
                elif spec["kinds"] != "*" and el["kind"] not in spec["kinds"]:
                    errors.append(f"{aw}: {a['do']} works on {', '.join(spec['kinds'])}, not on a {el['kind']}")
                if a["do"] == "move" and el.get("hero"):
                    errors.append(f"{aw}: the hero keeps its place; change its state instead")
                if a["do"] == "state" and el["kind"] == "drawing":
                    states = FIGURES.get(el.get("figure"), {}).get("states", [])
                    if a.get("to") not in states:
                        errors.append(f"{aw}: {el.get('figure')} has states {states}, not {a.get('to')!r}")
                if a["do"] == "count" and not (isinstance(a.get("to"), int) and 0 < a["to"] <= el.get("count", 0)):
                    errors.append(f"{aw}: 'to' must be a whole number from 1 to the tally's {el.get('count')}")
                if a["do"] == "count" and a.get("highlight", 0) > (a.get("to") or 0):
                    errors.append(f"{aw}: highlight is larger than the count")
                if a["do"] == "move" and not _is_position(a.get("to")):
                    errors.append(f"{aw}: 'to' must be a position (zone, rel or beside) or a place {{x, y, w}}")
                if "size" in a and a["do"] != "mark":
                    errors.append(f"{aw}: 'size' only applies to a mark")
                if "freeze_frame" in a and not (a["do"] == "mark" and el["kind"] == "footage"):
                    errors.append(f"{aw}: freeze_frame only applies to a mark on footage")
                if a["do"] == "mark" and el["kind"] == "label" and a.get("shape") != "underline":
                    errors.append(f"{aw}: a label is only underlined (shape underline), never circled or crossed")
                if a["do"] == "mark" and el["kind"] == "drawing" and not el.get("hero"):
                    errors.append(f"{aw}: evidence marks go on real material or on the hero only")
            if a["do"] == "stamp" and len(a.get("text", "")) > config.STAMP_MAX_CHARS:
                errors.append(f"{aw}: stamp text over {config.STAMP_MAX_CHARS} characters")
            if a.get("text"):
                errors += [f"{aw}: '{a['text']}' {p}" for p in _is_text(a["text"])]
            punches += a["do"] == "punch"
            if a.get("sound"):
                sounds += 1
                if not spec.get("sound"):
                    errors.append(f"{aw}: sound follows a visible change; {a['do']} takes no sound")
                elif not (config.SFX_DIR / f"{a['sound']}.wav").exists():
                    known = sorted(p.stem for p in config.SFX_DIR.glob("*.wav"))
                    errors.append(f"{aw}: no sound '{a['sound']}' (have {', '.join(known)})")
    claimed = _claimed_numbers(script)
    for where, n in _shown_numbers(sb):
        if n not in claimed:
            errors.append(f"{where}: shows the number {n} on screen, but no claim in script.json backs it")
    if punches > config.MAX_PUNCH:
        errors.append(f"{punches} punch-ins; the surprise gets {config.MAX_PUNCH}")
    if sounds > MAX_SOUNDS:
        errors.append(f"{sounds} sound effects; at most {MAX_SOUNDS} per film, only on visible changes")
    if moods * MOOD_SHARE > len(sb["beats"]):
        errors.append(f"{moods} mood beats in {len(sb['beats'])}; at most one in {MOOD_SHARE}")
    return world, errors


def _is_position(to) -> bool:
    if not isinstance(to, dict):
        return False
    if {"x", "y", "w"} == set(to):
        return True
    if set(to) & set(layout.ORIENTATIONS):
        return set(to) <= set(layout.POSITION_KEYS + layout.ORIENTATIONS) and all(
            _is_position(layout.for_orientation(to, o)) for o in layout.ORIENTATIONS)
    keys = [k for k in ("zone", "rel", "beside") if k in to]
    return len(keys) == 1 and set(to) <= {"zone", "rel", "beside", "scale"} and (
        to.get("zone") in layout.ZONES["portrait"] if "zone" in to else True)


def load_storyboard(path: Path, script: dict) -> tuple[dict, dict]:
    """Read and check. Raises StoryboardError listing every problem at once."""
    try:
        sb = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise StoryboardError([f"{path.name} is not valid JSON: {e}"])
    world, errors = check(sb, script)
    if errors:
        raise StoryboardError(errors)
    return sb, world


# --- compiling ----------------------------------------------------------------------------------

@dataclass
class Timed:
    t: int
    beat: int
    a: dict
    dur: int = 0
    extra: dict = field(default_factory=dict)


def _aspect(el: dict, rec) -> float:
    if rec is not None and rec.width:
        return rec.height / rec.width
    if el["kind"] == "drawing":
        return FIGURES[el["figure"]]["aspect"]
    return KIND_ASPECT.get(el["kind"], 0.6)


def _rect(place: dict, aspect: float, geo: layout.Geometry, border: float = 0) -> tuple[float, float, float, float]:
    """Centre and size in table pixels, as Stage.tsx draws it (a print's border is outside its picture)."""
    w = place["w"] * geo.width
    return place["x"] * geo.width, place["y"] * geo.height, w, (w - 2 * border) * aspect + 2 * border


def _camera(cam: dict, rects: dict, geo: layout.Geometry, zoom: float = 1.0, frame: dict | None = None) -> dict:
    """`frame` maps element id -> (border, rotation in degrees) for prints and footage."""
    W, H, PICTURE_Y = geo.width, geo.height, geo.picture_y
    if cam["on"] == "table":
        return {"x": W / 2, "y": H / 2, "scale": 1.0}
    x, y, w, h = rects[cam["on"]]
    fit = cam.get("fit", "whole")
    if fit == "cover":  # fill the frame with the picture itself: not its border, not its tilted corners
        border, rot = (frame or {}).get(cam["on"], (0, 0))
        wi, hi = w - 2 * border, h - 2 * border
        tilt = math.sin(math.radians(abs(rot))) * max(wi / hi, hi / wi)
        s = max(W / wi, H / hi) * (1 + tilt) * COVER_OVERSCAN
    elif fit == "width":
        s = FIT_MARGIN * W / w
    else:
        s = FIT_MARGIN * min(W / w, H / h)
    f = cam.get("focus")
    if f:
        x, y = x - w / 2 + f["x"] * w, y - h / 2 + f["y"] * h
    s *= zoom
    if fit != "cover":  # keep what we look at clear of the caption band
        y += (H / 2 - PICTURE_Y) / s
    return {"x": round(x, 1), "y": round(y, 1), "scale": round(s, 4)}


# The text area of a quote card inside its box, as Stage.tsx pads it (QuoteCard: padding h*0.1, w*0.08).
CARD_TEXT_W, CARD_TEXT_H = 0.84, 0.8


def card_text_off_safe(rect: tuple, cam: dict, geo: layout.Geometry) -> tuple[str, float] | None:
    """(edge, largest camera scale that keeps it in) when a camera at `cam` puts a quote card's text outside the safe
    frame, else None. A push on a card must never cut its words (longform_test_atlantic_cable: the Gooch card
    at zoom 1.3 lost the start of every line at the left edge)."""
    W, H = geo.width, geo.height
    l, t, r, b = geo.safe
    x, y, w, h = rect
    s = cam["scale"]
    tw, th = w * CARD_TEXT_W / 2, h * CARD_TEXT_H / 2
    edges = {"left": (x - tw - cam["x"]) * s + W / 2 - l, "right": r - ((x + tw - cam["x"]) * s + W / 2),
             "top": (y - th - cam["y"]) * s + H / 2 - t, "bottom": b - ((y + th - cam["y"]) * s + H / 2)}
    edge = min(edges, key=edges.get)
    if edges[edge] >= -0.5:
        return None
    # the largest scale at which the text fits the safe frame, centred on the card: what the author can ask for
    fit = min((r - l) / (2 * tw), (b - t) / (2 * th))
    return edge, fit


LEAN_KINDS = ("label",)  # a push on these leans in on the table (zoom relative to the frame), it does not fill it
LEAN_MARGIN = 0.0        # share of the frame every element box keeps clear of its edge during a lean-in
                         # (a label's box is its zone width: the words sit well inside it)


def _lean_in(cam: dict, rect: tuple, zoom: float, shown: list[tuple], geo: layout.Geometry) -> tuple[dict, bool]:
    """Camera `zoom` times closer than `cam`, its centre moved as far towards `rect` as keeps every rect in
    `shown` inside the frame (at most half way). Returns (camera, whether something still leaves the frame).
    (longform_test_atlantic_cable: a push on a 2-up label filled the frame with one name and cut the other.)"""
    W, H = geo.width, geo.height
    s = round(cam["scale"] * zoom, 4)
    mx, my = W * LEAN_MARGIN, H * LEAN_MARGIN

    def inside(cx: float, cy: float) -> bool:
        for x, y, w, h in shown:
            l, r = (x - w / 2 - cx) * s + W / 2, (x + w / 2 - cx) * s + W / 2
            t, b = (y - h / 2 - cy) * s + H / 2, (y + h / 2 - cy) * s + H / 2
            if l < mx or r > W - mx or t < my or b > H - my:
                return False
        return True

    for k in (0.5, 0.4, 0.3, 0.2, 0.1, 0.0):
        cx, cy = cam["x"] + k * (rect[0] - cam["x"]), cam["y"] + k * (rect[1] - cam["y"])
        if inside(cx, cy):
            return {"x": round(cx, 1), "y": round(cy, 1), "scale": s}, False
    return {"x": cam["x"], "y": cam["y"], "scale": s}, True


def _subject_spans(events: list[dict], cast: dict, home_rects: dict, looks: dict, border: dict,
                   geo: layout.Geometry, end_ms: int, easing: str = "smooth_cubic") -> dict:
    """When each drawing, print or footage is on the table, and where: id -> [(from, to, rect_from, rect_to)].
    Also its source strip ("<id>#strip") and each label written under it, text a caption must not touch."""
    spans: dict[str, list] = {}
    where = dict(home_rects)
    since: dict[str, int] = {}
    labels: dict[str, list] = {}   # id -> [(from, to or None, text)]
    for ev in sorted(events, key=lambda e: e["at_ms"]):
        on = ev.get("on")
        if on not in cast or cast[on]["kind"] not in SUBJECT_KINDS:
            continue
        t = ev["at_ms"]
        if ev["do"] in ("label", "exit") and labels.get(on) and labels[on][-1][1] is None:
            # a label holds until the next label or the end of the exit (state.ts elementAt)
            la, _, text = labels[on][-1]
            labels[on][-1] = (la, t + (ev["dur_ms"] if ev["do"] == "exit" else 0), text)
        if ev["do"] == "label":
            labels.setdefault(on, []).append((t, None, ev["text"]))
        if ev["do"] == "enter" and on not in since:
            # the element slides in from its side (Stage.tsx Element): the rect along the slide, in short steps
            side = ev.get("from") or ("bottom" if cast[on]["kind"] in REAL_KINDS else "fade")
            dx, dy = ENTER_SLIDE.get(side, (0, 0))
            if ev["dur_ms"] > 0 and (dx or dy):
                x, y, w, h = where[on]
                for a in range(t, t + ev["dur_ms"], ENTER_STEP_MS):
                    k = 1 - APPEAR[easing]((a - t) / ev["dur_ms"])
                    r = (x + dx * k, y + dy * k, w, h)
                    spans.setdefault(on, []).append((a, min(a + ENTER_STEP_MS, t + ev["dur_ms"]), r, r))
                t += ev["dur_ms"]
            since[on] = t
        elif ev["do"] == "exit" and on in since:
            spans.setdefault(on, []).append((since.pop(on), t + ev["dur_ms"], where[on], where[on]))
        elif ev["do"] == "move" and on in since:
            new = _rect(ev["to"], looks[on].aspect, geo, border[on])
            spans.setdefault(on, []).append((since[on], t, where[on], where[on]))
            spans[on].append((t, t + ev["dur_ms"], where[on], new))
            where[on], since[on] = new, t + ev["dur_ms"]
    for on, t in since.items():
        spans.setdefault(on, []).append((t, end_ms, where[on], where[on]))
    # the source strip under (or beside) a print, footage or cutout moves with it: "<id>#strip"
    for on in list(spans):
        if looks[on].strip:
            spans[on + STRIP_KEY] = [(a, b, _strip_rect(r0, looks[on], geo), _strip_rect(r1, looks[on], geo))
                                     for a, b, r0, r1 in spans[on]]
    # the label Stage.tsx writes as the last line under the element: text a caption must not touch either
    for on, ls in labels.items():
        for la, lb, text in ls:
            lb = end_ms if lb is None else lb
            parts = [(max(a, la), min(b, lb), _label_rect(r0, looks[on], text, geo), _label_rect(r1, looks[on], text, geo))
                     for a, b, r0, r1 in spans.get(on, []) if a < lb and b > la]
            spans.setdefault(f"{on}{LABEL_KEY}{len(spans)}{STRIP_KEY}", []).extend(parts)
    return spans


STRIP_KEY = "#strip"
LABEL_KEY = "#label"
ENTER_STEP_MS = 40
ENTER_SLIDE = {"bottom": (0, 700), "top": (0, -700), "left": (-900, 0), "right": (900, 0)}  # Stage.tsx Element


# state.ts EASE[easing].appear: how an element eases onto the table
APPEAR = {"smooth_cubic": lambda p: 1 - (1 - p) ** 3, "editorial_snap": lambda p: 1 - (1 - p) ** 5}


def _label_rect(rect: tuple, look: layout.Look, text: str, geo: layout.Geometry) -> tuple[float, float, float, float]:
    """Centre and size of a label Stage.tsx writes under an element drawn at `rect`: the text block's last line."""
    x, y, w, _ = rect
    x0, _, x1, y1 = layout.boxes({"x": x / geo.width, "y": y / geo.height, "w": w / geo.width}, look, text, geo)[-1]
    lw, lh = min(x1 - x0, layout._text_w(text, look.label_size)), look.label_size * layout.LINE_H
    return (x0 + x1) / 2, y1 - lh / 2, lw, lh


def _strip_rect(rect: tuple, look: layout.Look, geo: layout.Geometry) -> tuple[float, float, float, float]:
    """Centre and size of the source strip Stage.tsx writes with an element drawn at `rect` (layout.boxes)."""
    x, y, w, _ = rect
    boxes = layout.boxes({"x": x / geo.width, "y": y / geo.height, "w": w / geo.width}, look, None, geo)
    x0, y0, x1, y1 = boxes[-1]
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


def _smooth(p: float) -> float:
    """Easing.inOut(Easing.cubic), as Remotion moves the camera."""
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def _snap(p: float) -> float:
    """Easing.out(Easing.poly(4)): leaves at once, settles quickly."""
    return 1 - (1 - p) ** 4


# The world's motion.easing: how moves and camera moves ease. state.ts EASE holds the same curves.
EASINGS = {"smooth_cubic": _smooth, "editorial_snap": _snap}


def _frame_times(start: int, end: int) -> list[int]:
    return [round(start + i * FRAME_MS) for i in range(max(1, math.ceil((end - start) / FRAME_MS)))]


DRIFT = 0.015            # state.ts: the camera creeps this much closer in a 'subtle' beat ...
DRIFT_MS = 5000          # ... easing in over this long
GLIDE_PER_MS = 0.006 / 1000
GLIDE_MAX = 0.1


def _drifting(beats: list[dict], drops: list[list[int]], a: float, b: float, mode: str = "subtle") -> float:
    total = 0.0
    for beat in beats:
        if beat.get("camera_drift", "subtle") != mode:
            continue
        s, e = max(a, beat["start_ms"]), min(b, beat["end_ms"])
        if e > s:
            total += e - s - sum(max(0, min(e, d1) - max(s, d0)) for d0, d1 in drops)
    return max(0.0, total)


def drift_at(keys: list[dict], beats: list[dict], drops: list[list[int]], ms: int,
             easing: str = "smooth_cubic") -> float:
    """The drift's extra zoom at `ms`, as state.ts driftAt computes it (1 without beats)."""
    if not beats:
        return 1.0
    def at(t: float, upto: int) -> float:
        i = -1
        for j in range(upto):
            if keys[j]["at_ms"] > t:
                break
            i = j
        if i < 0:
            return 1.0
        k = keys[i]
        moving = not k["cut"] and k["dur_ms"] > 0
        if moving and t < k["at_ms"] + k["dur_ms"]:
            return at(k["at_ms"], i) + (1 - at(k["at_ms"], i)) * _smooth(min(1.0, (t - k["at_ms"]) / k["dur_ms"]))
        since = k["at_ms"] + k["dur_ms"] if moving else k["at_ms"]
        settle = 1 + DRIFT * (1 - math.exp(-_drifting(beats, drops, since, t) / DRIFT_MS))
        return settle * (1 + min(GLIDE_MAX, GLIDE_PER_MS * _drifting(beats, drops, since, t, "glide")))
    return at(ms, len(keys))


def camera_at(keys: list[dict], ms: int, easing: str = "smooth_cubic") -> tuple[float, float, float]:
    """The camera at `ms`, as state.ts cameraAt computes it (without the small drift). A move starts from
    wherever the camera is when it begins; those starts are worked out once, in order (linear, not a
    recursion per move: a word-locked edit has dozens of moves)."""
    ease = EASINGS[easing]
    starts: list[tuple[float, float, float]] = []

    def at(t: int, upto: int) -> tuple[float, float, float]:
        v = (keys[0]["x"], keys[0]["y"], keys[0]["scale"])
        for i in range(1, upto):
            k = keys[i]
            if k["at_ms"] > t:
                break
            if k["cut"] or k["dur_ms"] <= 0:
                v = (k["x"], k["y"], k["scale"])
                continue
            x0, y0, s0 = starts[i]
            p = ease(min(1.0, max(0.0, (t - k["at_ms"]) / k["dur_ms"])))
            v = (x0 + (k["x"] - x0) * p, y0 + (k["y"] - y0) * p,
                 math.exp(math.log(s0) + (math.log(k["scale"]) - math.log(s0)) * p))
        return v
    for i, k in enumerate(keys):
        starts.append(at(k["at_ms"], i) if i else (k["x"], k["y"], k["scale"]))
    return at(ms, len(keys))


def _subjects_at(ms: int, spans: dict[str, list[tuple[int, int, tuple, tuple]]],
                 easing: str = "smooth_cubic", strips: bool = False, hide_strips: bool = False) -> list[tuple]:
    """Table rects of the subjects (or, with `strips`, of their source strips) on screen at `ms`;
    spans: id -> [(from, to, rect_from, rect_to)]."""
    out = []
    for key, parts in spans.items():
        if key.endswith(STRIP_KEY) != strips:
            continue
        if hide_strips and LABEL_KEY not in key:   # a push-in fades the source strips out; labels stay
            continue
        for a, b, r0, r1 in parts:
            if a <= ms < b:
                p = 1.0 if r0 == r1 else EASINGS[easing](min(1.0, (ms - a) / max(1, b - a)))
                out.append(tuple(u + (v - u) * p for u, v in zip(r0, r1)))
    return out



def mark_spans(events: list[dict], beat_ends: dict[str, int]) -> list[tuple[int, int, str, str, dict, float | None]]:
    """Evidence marks on screen: (from, to, element, shape, point, size). state.ts draws a mark from its action
    to the end of its beat."""
    return [(ev["at_ms"], beat_ends[ev["beat"]], ev["on"], ev["shape"], ev["point"], ev.get("size"))
            for ev in events if ev["do"] == "mark" and ev["beat"] in beat_ends]


def mark_radius(shape: str, size: float | None, w: float, h: float, scale: float) -> float:
    """r of a mark in element units, as Stage.tsx Marks computes it. With `size` the mark is exactly that share
    of the element's width; without, the default: a sixth of the element, at most MARK_R_MAX px on screen."""
    if size is not None:
        return size * w / MARK_SPAN[shape]
    return min(max(60.0, min(w, h) * 0.16), MARK_R_MAX / scale)


def _mark_box(shape: str, point: dict, rect: tuple, scale: float,
              size: float | None = None) -> tuple[float, float, float, float]:
    """Centre and size, in table units, of a mark as Stage.tsx Marks draws it over an element at `rect`."""
    cx, cy, w, h = rect
    x, y = cx - w / 2 + point["x"] * w, cy - h / 2 + point["y"] * h
    r = mark_radius(shape, size, w, h, scale)
    if shape == "circle":
        x0, y0, x1, y1 = x - r, y - 0.8 * r, x + r, y + 0.8 * r
    elif shape == "underline":
        x0, y0, x1, y1 = x - 1.6 * r, y - 0.05 * r, x + 1.6 * r, y + 0.12 * r
    elif shape == "cross":
        x0, y0, x1, y1 = x - r, y - 0.6 * r, x + r, y + 0.6 * r
    else:  # arrow, from the side of the element with more room
        sx = x - (-1 if point["x"] > 0.5 else 1) * r * 2.4
        x0, y0, x1, y1 = min(x, sx), y - 1.6 * r, max(x, sx), y
    pad = min(11.0, MARK_STROKE_MAX / scale) / 2
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad


def _marks_at(ms: int, marks: list[tuple], spans: dict, scale: float, easing: str) -> list[tuple]:
    out = []
    for a, b, on, shape, point, size in marks:
        if a <= ms < b and on in spans and (rect := _rect_at(spans[on], ms, easing)) is not None:
            out.append(_mark_box(shape, point, rect, scale, size))
    return out


# average glyph width, in em, of each caption font at caption weights (Captions.tsx draws them)
CAPTION_CHAR_WS = {"sans": 0.58, "display": 0.54, "serif": 0.52}
UPPER_WIDER = 1.12


@dataclass(frozen=True)
class CaptionMetrics:
    """The size of a caption page on the frame, from the world's caption style."""
    px: float = CAPTION_PX
    half_h: float = CAPTION_HALF_H
    char_w: float = CAPTION_CHAR_W


def caption_metrics(style: dict) -> CaptionMetrics:
    """One line at `size`, line height 1.12, grown by its halo or the pill round the spoken word."""
    size = style["size"]
    char_w = CAPTION_CHAR_WS[style["font"]] * (UPPER_WIDER if style["case"] == "upper" else 1)
    return CaptionMetrics(size, round(size * 0.56 + max(style["halo_px"], size * 0.18)), char_w)


def _covered(cy: float, width: float, rects: list[tuple], W: int, half_h: float = CAPTION_HALF_H) -> float:
    """Share of a caption box centred at (W/2, cy) covered by the screen rects."""
    x0, x1, y0, y1 = W / 2 - width / 2, W / 2 + width / 2, cy - half_h, cy + half_h
    area = (x1 - x0) * (y1 - y0)
    worst = 0.0
    for cx, ry, w, h in rects:
        ix = max(0.0, min(x1, cx + w / 2) - max(x0, cx - w / 2))
        iy = max(0.0, min(y1, ry + h / 2) - max(y0, ry - h / 2))
        worst = max(worst, ix * iy / area)
    return worst


def place_captions(pages: list[dict], camera: list[dict], spans: dict, geo: layout.Geometry,
                   metrics: CaptionMetrics = CaptionMetrics(), easing: str = "smooth_cubic",
                   marks: list[tuple] = (), beats: list[dict] = (), drops: list[list[int]] = ()) -> list[dict]:
    """Give a page `y` (its centre in frame pixels) when the default height would cover a subject, or touch the
    source strip of one or an evidence mark (both are thin, so any contact counts, within STRIP_GAP / MARK_GAP).
    A page with no height clear of the marks is an error: the caption would hide the evidence. So is a page with
    no height clear of the source strips and labels: text over text. Strips are sampled every frame, with the
    camera's drift (state.ts driftAt; `beats` and `drops` give it), so a strip crossing the caption for a few
    frames while the camera pulls out is caught (the owner's review of south_sea_1720 at 0:41)."""
    W, H, m = geo.width, geo.height, metrics
    errors = []
    for page in pages:
        chars = sum(len(w["text"]) for w in page["words"]) + len(page["words"]) - 1
        width = min(W - 2 * 64, chars * m.char_w * m.px * 1.08 + 24)
        samples, strips, drawn = [], [], []
        end = max(page["end_ms"], page["start_ms"] + 1)
        for t in range(page["start_ms"], end, CAPTION_STEP_MS):
            cx, cy, s = camera_at(camera, t, easing)
            s *= drift_at(camera, beats, drops, t, easing)
            on_frame = lambda rects: [((x - cx) * s + W / 2, (y - cy) * s + H / 2, w * s, h * s)
                                      for x, y, w, h in rects]
            samples.append(on_frame(_subjects_at(t, spans, easing)))
            drawn.append(on_frame(_marks_at(t, list(marks), spans, s, easing)))
        for t in _frame_times(page["start_ms"], end):
            cx, cy, s = camera_at(camera, t, easing)
            s *= drift_at(camera, beats, drops, t, easing)
            texts = _subjects_at(t, spans, easing, strips=True, hide_strips=s >= STRIP_HIDDEN_AT)
            strips.append([((x - cx) * s + W / 2, (y - cy) * s + H / 2, w * s, h * s) for x, y, w, h in texts])
        # how much of each caption box, on average over the page, sits on a subject
        hidden = {y: sum(_covered(y, width, r, W, m.half_h) for r in samples) / len(samples) for y in CAPTION_YS}
        # in what share of the page the caption box (grown by STRIP_GAP) touches a source strip
        touched = {y: sum(_covered(y, width + 2 * STRIP_GAP, r, W, m.half_h + STRIP_GAP) > 0 for r in strips)
                   / len(strips) for y in CAPTION_YS}
        on_mark = {y: sum(_covered(y, width + 2 * MARK_GAP, r, W, m.half_h + MARK_GAP) > 0 for r in drawn)
                   / len(drawn) for y in CAPTION_YS}
        free = [y for y in CAPTION_YS if on_mark[y] <= MARK_TOUCH]
        if not free:
            text = " ".join(w["text"] for w in page["words"])
            errors.append(f"{page['start_ms'] / 1000:.2f}s: the caption '{text}' covers an evidence mark at every "
                          f"height; move the mark, end its beat sooner, or frame the element so the mark sits "
                          f"away from the caption band")
            continue
        clear = [y for y in free if touched[y] <= STRIP_TOUCH]
        if not clear:
            text = " ".join(w["text"] for w in page["words"])
            hit = next(t for t, r in zip(_frame_times(page["start_ms"], end), strips)
                       if _covered(CAPTION_Y, width + 2 * STRIP_GAP, r, W, m.half_h + STRIP_GAP) > 0)
            errors.append(f"{page['start_ms'] / 1000:.2f}s: the caption '{text}' touches a source strip or label at "
                          f"every height (first at {hit / 1000:.2f}s at the usual height); end the element's time "
                          f"on the table sooner, let it fade in, or move the camera away from the caption band")
            continue
        if hidden[CAPTION_Y] <= CAPTION_HIDDEN and CAPTION_Y in clear:
            continue
        if CAPTION_Y not in free:
            # the default height hides the evidence: move, to the height that hides the least
            page["y"] = min(clear or free, key=lambda y: (hidden[y], CAPTION_YS.index(y)))
            continue
        best = min(clear or free, key=lambda y: (hidden[y], CAPTION_YS.index(y)))
        covers = sorted(_covered(best, width, r, W, m.half_h) for r in samples)
        mostly = covers[int(0.8 * (len(covers) - 1))]   # ignore a frame or two at the edges of the page
        better = hidden[best] <= hidden[CAPTION_Y] * CAPTION_GAIN or (
            CAPTION_Y not in clear and best in clear and hidden[best] <= CAPTION_HIDDEN)
        if best != CAPTION_Y and better and mostly <= CAPTION_HIDDEN:
            page["y"] = best
    if errors:
        raise StoryboardError(errors)
    return pages


STAMP_TOP = 0.12   # Stage.tsx draws an element's stamp at the middle of its width, this far down its height
STAMP_DEFAULT = {"x": 0.5, "y": STAMP_TOP, "w": 0.62}   # unless the world says where (world.stamp_place)


def _rect_at(parts: list[tuple], ms: int, easing: str) -> tuple | None:
    for a, b, r0, r1 in parts:
        if a <= ms < b:
            p = 1.0 if r0 == r1 else EASINGS[easing](min(1.0, (ms - a) / max(1, b - a)))
            return tuple(u + (v - u) * p for u, v in zip(r0, r1))
    return None


STAMP_SCREEN_MAX = 110  # Stage.tsx StampMark: a stamp is never more than this many px tall on screen


def stamp_corners(x: float, y: float, w: float, h: float, text: str, scale: float,
                  place: dict | None = None) -> dict:
    """The corners of a stamp drawn on an element at (x, y, w, h) in table px, as Stage.tsx StampMark sizes it
    (upright box; its -7 degree tilt is inside the 6% slack)."""
    p = place or STAMP_DEFAULT
    n = max(1, len(text))
    size = min(120, (w * p["w"]) / (0.62 * n + 0.7), STAMP_SCREEN_MAX / scale)
    bw, bh = size * (0.62 * n + 0.7) * 1.06, size * 1.4
    top, mid = y - h / 2 + h * p["y"], x - w / 2 + w * p["x"]
    return {"top left": (mid - bw / 2, top), "top right": (mid + bw / 2, top),
            "bottom left": (mid - bw / 2, top + bh), "bottom right": (mid + bw / 2, top + bh)}


MAP_NAME_EM = 1 / 24      # Stage.tsx MapRoute: names are w/24 px tall
MAP_NAME_CHAR = 0.56      # width of a letter in em (body font)


def map_name_boxes(fig: dict, rect: tuple) -> list[tuple[str, tuple[float, float, float, float]]]:
    """(place, box in table px) for each stop name of a map_route figure at `rect`, as Stage.tsx places it."""
    x0, y0, w, h = rect[0] - rect[2] / 2, rect[1] - rect[3] / 2, rect[2], rect[3]
    size = w * MAP_NAME_EM
    gap = size * 0.6
    vh = 1000 * (h / w)
    out = []
    for st in fig["stops"]:
        sx, sy = x0 + st["x"] / 1000 * w, y0 + st["y"] / vh * h
        tw = len(st["place"]) * size * MAP_NAME_CHAR
        side = st.get("side", "right")
        if side == "above":
            box = (sx - tw / 2, sy - gap - size * 1.2, sx + tw / 2, sy - gap)
        elif side == "below":
            box = (sx - tw / 2, sy + gap, sx + tw / 2, sy + gap + size * 1.2)
        elif side == "right":
            box = (sx + gap, sy - size * 0.6, sx + gap + tw, sy + size * 0.6)
        else:
            box = (sx - gap - tw, sy - size * 0.6, sx - gap, sy + size * 0.6)
        out.append((st["place"], box))
    return out


def map_names_off_frame(events: list[dict], camera: list[dict], maps: dict, duration_ms: int,
                        geo: layout.Geometry, easing: str = "smooth_cubic") -> list[str]:
    """A map's stop name is never sliced by the frame edge while the map is on the table (wholly in or wholly out): checked at the end of every
    camera move and when each name is written (`maps`: id -> (figure, rect))."""
    W, H = geo.width, geo.height
    errors = []
    for on, a, z in shown_spans(events, duration_ms):
        if on not in maps:
            continue
        fig, rect = maps[on]
        names = map_name_boxes(fig, rect)
        n = len(names)
        draws = [e for e in events if e["do"] == "draw" and e.get("on") == on]

        def drawn(t: int) -> float:
            p = 0.0
            for d in draws:
                if t >= d["at_ms"]:
                    p = max(p, min(1.0, (t - d["at_ms"]) / max(1, d["dur_ms"])))
            return p

        times = {k["at_ms"] + k.get("dur_ms", 0) for k in camera if a <= k["at_ms"] + k.get("dur_ms", 0) < z}
        times |= {d["at_ms"] + d["dur_ms"] for d in draws if a <= d["at_ms"] + d["dur_ms"] < z}
        times.add(a)
        seen = set()
        for t in sorted(times):
            cx, cy, s = camera_at(camera, t, easing)
            p = drawn(t)
            for i, (place, (l, tp, r, b)) in enumerate(names):
                if place in seen or not (i == 0 or p * (n - 1) > i - 1):
                    continue
                fl, ft = (l - cx) * s + W / 2, (tp - cy) * s + H / 2
                fr, fb = (r - cx) * s + W / 2, (b - cy) * s + H / 2
                outside = fr <= 0 or fb <= 0 or fl >= W or ft >= H   # wholly off: a push chose not to show it
                if not outside and (fl < 0 or ft < 0 or fr > W or fb > H):
                    seen.add(place)
                    errors.append(f"map '{on}': the name '{place}' is cut by the frame edge at {t / 1000:.2f}s "
                                  "(the camera is too close or off to one side); push less, or on another stop")
    return errors


def texts_off_frame(events: list[dict], camera: list[dict], spans: dict, looks: dict, geo: layout.Geometry,
                    easing: str = "smooth_cubic", stamp_place: dict | None = None) -> list[str]:
    """A label or stamp written where the camera is not looking: under an element that fills the frame, or on
    the part of a print that a push has left. It would be drawn and never seen; say so instead."""
    W, H = geo.width, geo.height
    errors = []
    for ev in events:
        if ev["do"] not in ("label", "stamp") or ev.get("on") not in spans:
            continue
        t = ev["at_ms"] + ev["dur_ms"]
        rect = _rect_at(spans[ev["on"]], t, easing)
        if rect is None:
            continue
        x, y, w, h = rect
        if ev["do"] == "stamp":
            p = stamp_place or STAMP_DEFAULT
            tx, ty = x - w / 2 + w * p["x"], y - h / 2 + h * p["y"]
            # the whole stamp, not only its anchor: a stamp half off the frame reads as a mistake
            cx, cy, s = camera_at(camera, t, easing)
            for edge, (bx, by) in stamp_corners(x, y, w, h, ev["text"], s, stamp_place).items():
                fx, fy = (bx - cx) * s + W / 2, (by - cy) * s + H / 2
                if not (0 <= fx <= W and 0 <= fy <= H):
                    errors.append(f"beat '{ev['beat']}': stamp '{ev['text']}' on '{ev['on']}' at "
                                  f"{ev['at_ms'] / 1000:.2f}s runs off the frame at its {edge} corner; "
                                  "the camera is too close: pull back or stamp before the push")
                    break
        else:
            box = layout.boxes({"x": x / W, "y": y / H, "w": w / W}, looks[ev["on"]], ev["text"], geo)[-1]
            # the label is the last line of the text block under the element: its middle
            tx, ty = (box[0] + box[2]) / 2, box[3] - looks[ev["on"]].label_size * 0.6
        cx, cy, s = camera_at(camera, t, easing)
        fx, fy = (tx - cx) * s + W / 2, (ty - cy) * s + H / 2
        if not (0 <= fx <= W and 0 <= fy <= H):
            errors.append(f"beat '{ev['beat']}': {ev['do']} '{ev['text']}' on '{ev['on']}' at "
                          f"{ev['at_ms'] / 1000:.2f}s is drawn off the frame ({fx:.0f}, {fy:.0f}); "
                          f"the camera is elsewhere: drop it, or show the element whole first")
    return errors


def empty_stretches(events: list[dict], duration_ms: int, limit: int = MAX_EMPTY_MS) -> list[tuple[int, int]]:
    """Stretches longer than `limit` with no element on the table: an exit, then nothing until the next enter.
    An element counts from its enter to the end of its exit."""
    shown: dict[str, int] = {}
    spans: list[tuple[int, int]] = []
    for ev in sorted(events, key=lambda e: (e["at_ms"], e["do"] != "enter")):
        on = ev.get("on")
        if ev["do"] == "enter" and on not in shown:
            shown[on] = ev["at_ms"]
        elif ev["do"] == "exit" and on in shown:
            spans.append((shown.pop(on), ev["at_ms"] + ev["dur_ms"]))
    spans += [(a, duration_ms) for a in shown.values()]
    return _gaps(spans, duration_ms, limit)


PICTURE_KINDS = ("print", "footage", "cutout", "drawing")   # what a 'subtle' drift is made for


def shown_spans(events: list[dict], duration_ms: int) -> list[tuple[str, int, int]]:
    """(element, from, to) for every stay on the table."""
    shown: list[tuple[str, int, int]] = []
    since: dict[str, int] = {}
    for e in events:
        if e["do"] == "enter":
            since[e["on"]] = e["at_ms"]
        elif e["do"] == "exit" and e["on"] in since:
            shown.append((e["on"], since.pop(e["on"]), e["at_ms"]))
    return shown + [(on, t, duration_ms) for on, t in since.items()]


def glide_text_beats(beats: list[dict], board_beats: list[dict], events: list[dict], cast: dict,
                     duration_ms: int) -> None:
    """On a wide frame a beat with only texts and drawn data on the table (labels, a map, a chart, a title card)
    glides instead of the settling 'subtle' drift, unless the storyboard chose its drift: a dark table with a
    few words on it stood still for 2.5-11 s in longform_test_atlantic_cable (PLAN §10, 2026-12-18)."""
    shown = shown_spans(events, duration_ms)
    for b, src in zip(beats, board_beats):
        if "camera_drift" in src:
            continue
        on_table = {on for on, a, z in shown if a < b["end_ms"] and z > b["start_ms"]}
        if not any(cast[on]["kind"] in PICTURE_KINDS for on in on_table):
            b["camera_drift"] = "glide"


def text_only_time(shown: list[tuple[str, int, int]], cast: dict, a: int, z: int) -> int:
    """Milliseconds of [a, z) when the table holds something, all of it bare words (BARE_TEXT_KINDS), and no
    title or quote card is up."""
    cuts = sorted({a, z} | {t for _, f, e in shown for t in (f, e) if a < t < z})
    total = 0
    for p, q in zip(cuts, cuts[1:]):
        kinds = {cast[on]["kind"] for on, f, e in shown if f <= p and e >= q}
        if kinds and kinds <= set(BARE_TEXT_KINDS):
            total += q - p
    return total


def asset_repeats(boards: dict[str, dict]) -> list[str]:
    """The same picture (source type and target) entering more than MAX_ASSET_SHOWINGS times across an
    episode's chapters, unless one of its cast elements says `motif: true`."""
    count: dict[tuple, list[str]] = {}
    motif: set[tuple] = set()
    for cid, board in boards.items():
        keys = {el["id"]: (el["source"]["type"], el["source"]["target"]) for el in board["cast"] if "source" in el}
        motif |= {keys[el["id"]] for el in board["cast"] if el.get("motif") and el["id"] in keys}
        for beat in board["beats"]:
            for act in beat["actions"]:
                if act["do"] == "enter" and act.get("on") in keys:
                    count.setdefault(keys[act["on"]], []).append(f"{cid}/{beat['id']}")
    return [f"{t} '{target}' is shown {len(where)} times ({', '.join(where)}); at most {MAX_ASSET_SHOWINGS} "
            "an episode: find another picture of the subject (studio/cast_pool.py), or mark it motif: true"
            for (t, target), where in count.items() if len(where) > MAX_ASSET_SHOWINGS and (t, target) not in motif]


def _gaps(spans: list[tuple[int, int]], end: int, limit: int) -> list[tuple[int, int]]:
    out, reach = [], 0
    for a, b in sorted(spans):
        if a - reach > limit:
            out.append((reach, a))
        reach = max(reach, b)
    if end - reach > limit:
        out.append((reach, end))
    return out


def short_credit(rec) -> str:
    """The on-screen credit under a print: the licence, and the author where the licence asks for one.

    The licence is always the last part (after " · "): Stage.tsx keeps it on one line.
    """
    lic = rec.license
    if rec.type in ("paper_video", "paper_figure"):
        return lic  # the caption already names the paper
    if lic.lower() in ("public domain", "cc0", "no restrictions") or lic.lower().startswith("pd"):
        return lic
    author = rec.author.split(",")[0].split("(")[0].strip()
    return f"{author[:28]} · {lic}"


def freeze_clips(clips: list[dict], holds: list[tuple[int, int]]) -> list[dict]:
    """Split footage clips so the picture holds still from each mark's start for `hold` ms, then plays on.

    A clip plays from its `at_ms` and keeps its last frame until the next clip starts (Stage.tsx), so a
    hold is the clip cut at the mark, and the rest of it starting again when the hold ends.
    """
    out = [dict(c) for c in clips]
    for t, hold in sorted(holds):
        for i, c in enumerate(out):
            nxt = out[i + 1]["at_ms"] if i + 1 < len(out) else None
            if c["at_ms"] <= t and (nxt is None or t < nxt):
                pos = c["from_ms"] + (t - c["at_ms"])
                if pos >= c["to_ms"]:
                    break  # already holding its last frame
                rest = {"at_ms": t + hold, "from_ms": pos, "to_ms": c["to_ms"]}
                c["to_ms"] = pos
                if nxt is None or rest["at_ms"] < nxt:
                    out.insert(i + 1, rest)
                break
    return out


DATE_MIN_GAP = 0.8  # share of an even spacing that two dates on a timeline_bar keep at least, so names never collide


def date_positions(years: list[int]) -> list[float]:
    """Places along the bar, 0..1: in proportion to time, but dates close in time are pushed apart
    to at least DATE_MIN_GAP of an even spacing (1634, 1636 and 1637 after 1559 stay readable)."""
    y0, y1 = years[0], years[-1]
    at = [(y - y0) / (y1 - y0) for y in years]
    gap = DATE_MIN_GAP / (len(years) - 1)
    for i in range(1, len(at)):
        at[i] = max(at[i], at[i - 1] + gap)
    at[-1] = 1.0
    for i in range(len(at) - 2, -1, -1):
        at[i] = min(at[i], at[i + 1] - gap)
    at[0] = 0.0
    return [round(a, 4) for a in at]


def _figure(el: dict, aspect: float, script: dict) -> dict:
    """What Stage.tsx needs to draw a data kind, worked out here so the picture only draws."""
    k = el["kind"]
    if k == "map_route":
        return geo.map_figure(el["stops"], aspect, el.get("region"))
    if k == "timeline_bar":
        return {"dates": [{**d, "at": a} for d, a in zip(el["dates"], date_positions([d["year"] for d in el["dates"]]))]}
    if k == "quote_card":
        src = next(s for s in script["sources"] if s["id"] == el["source_id"])
        return {"citation": citation.display_source(src) or el["source_id"]}  # on screen: the clean credit
    if k == "chart":
        top = max(p["value"] for p in el["chart"]["points"]) or 1
        return {"chart": {**el["chart"], "points": [{**p, "share": round(p["value"] / top, 4)}
                                                     for p in el["chart"]["points"]]}}
    return {}


def strip_text(el: dict, rec) -> str:
    """The source strip Stage.tsx writes under real material: caption, then the short credit."""
    if el["kind"] not in REAL_KINDS:
        return ""
    return " · ".join(t for t in (el.get("caption"), short_credit(rec) if rec is not None else "") if t)


# --- focus: where the eye goes (depth of field) ---------------------------------------------------
# One thing at a time is sharp. When a new thing arrives or the camera points at one (enter, push, punch,
# mark, stamp), it takes the eye and everything else on the table steps back: blurred and dimmed by the
# world's `depth`. Any other change on a thing brings it forward again. A pull (the context) or a still
# (the question) brings everything back to normal. A map or route under the story is a backdrop and never
# steps back; a source credit and a title card are not part of it.
FOCUS_TAKERS = ("enter", "push", "punch", "mark", "stamp")
FOCUS_RESET = ("pull", "still")
BACKDROP_KINDS = ("map_route", "route")


def _in_focus_play(el: dict) -> bool:
    return el["kind"] not in OVERLAY_KINDS and el.get("style") != "source"


def focus_track(events: list[dict], cast: dict) -> list[dict]:
    """Focus changes in time order: {at_ms, on, state} with state active, normal or background.

    An element has no entry until it first enters; Stage.tsx shows it normal until then and eases each
    change over the world's depth.ms.
    """
    out: list[dict] = []
    state: dict[str, str] = {}   # element on the table -> its focus now

    def put(on: str, t: int, new: str) -> None:
        if state.get(on) != new:
            state[on] = new
            out.append({"at_ms": t, "on": on, "state": new})

    for ev in sorted(events, key=lambda e: e["at_ms"]):   # stable: same-instant events keep their order
        t, do, on = ev["at_ms"], ev["do"], ev.get("on")
        if do in FOCUS_RESET:
            for other in list(state):
                put(other, t, "normal")
            continue
        if on not in cast or not _in_focus_play(cast[on]):
            continue
        if do == "exit":
            state.pop(on, None)
            continue
        put(on, t, "active")
        if do in FOCUS_TAKERS:
            for other in list(state):
                if other != on and cast[other]["kind"] not in BACKDROP_KINDS:
                    put(other, t, "background")
    return out


def title_card_exits(timed: list["Timed"], cast: dict, world: dict, geo: layout.Geometry) -> list["Timed"]:
    """A title card the storyboard does not take off leaves after the world's hold for this orientation."""
    hold = world["title_card"]["hold_ms"][geo.orientation]
    out = []
    for x in timed:
        on = x.a.get("on")
        if x.a["do"] != "enter" or cast.get(on, {}).get("kind") not in OVERLAY_KINDS:
            continue
        if any(y.a["do"] == "exit" and y.a.get("on") == on and y.t > x.t for y in timed):
            continue
        out.append(Timed(x.t + max(x.dur, 0) + hold, x.beat,
                         {"do": "exit", "on": on, "why": f"a title card holds {hold} ms (world title_card)"},
                         world["motion"]["dur_ms"]["exit"]))
    return out


def compile_timeline(sb: dict, world: dict, script: dict, words: list[Word], records: dict, duration_ms: int,
                     voice: str | None, draft: bool, fmt: str | None = None,
                     empty_limit_ms: int | None = MAX_EMPTY_MS,
                     bare_still_ms: int | None = MAX_BARE_STILL_MS,
                     text_only_ms: int | None = TEXT_ONLY_MAX_MS) -> tuple[dict, list[str]]:
    """Storyboard + timed words -> timeline v5 for one frame format (default: the script's).

    `voice` is the recording's path inside the render's public folder (the episode folder), or None.

    Raises StoryboardError for every broken timing or layout rule.
    """
    errors: list[str] = []
    geo = layout.geometry(fmt or script["meta"]["format"])
    W, H, PICTURE_Y = geo.width, geo.height, geo.picture_y
    cast = {el["id"]: el for el in sb["cast"]}

    def at(anchor: str) -> int:
        i = find_anchor(anchor, words)
        return words[i].start_ms

    beats = []
    for i, beat in enumerate(sb["beats"]):
        start = 0 if i == 0 else at(beat["at"])
        beats.append({"id": beat["id"], "start_ms": start, "job": beat["job"], "question": beat["question"],
                      "cut": beat.get("cut"), "camera_drift": beat.get("camera_drift", "subtle")})
    for i, b in enumerate(beats):
        b["end_ms"] = beats[i + 1]["start_ms"] if i + 1 < len(beats) else duration_ms
        if b["end_ms"] <= b["start_ms"]:
            errors.append(f"beat '{b['id']}' starts at {b['start_ms'] / 1000:.2f}s, not after the beat before it")
        if b["job"] == "mood" and b["start_ms"] < NO_MOOD_MS:
            errors.append(f"beat '{b['id']}': mood in the first {NO_MOOD_MS // 1000} s")

    timed: list[Timed] = []
    for i, beat in enumerate(sb["beats"]):
        for a in beat["actions"]:
            t = at(a["at"])
            if i == 0 and t == words[0].start_ms:
                t = 0
            if not beats[i]["start_ms"] <= t < beats[i]["end_ms"]:
                errors.append(f"beat '{beat['id']}' {a['do']} at '{a['at']}' ({t / 1000:.2f}s) falls outside "
                              f"its beat ({beats[i]['start_ms'] / 1000:.2f}-{beats[i]['end_ms'] / 1000:.2f}s)")
            dur = a.get("dur", HUSH_MS if a["do"] == "hush" else world["motion"]["dur_ms"][a["do"]])
            if a["do"] not in ("still", "hush") and t + dur > beats[i]["end_ms"] + LAND_SLACK_MS and i + 1 < len(beats):
                errors.append(f"beat '{beat['id']}' {a['do']} at '{a['at']}' is still moving when the next beat "
                              f"starts ({(t + dur - beats[i]['end_ms']) / 1000:.2f}s over); shorten 'dur'")
            timed.append(Timed(t, i, a, dur))
    timed += title_card_exits(timed, cast, world, geo)
    timed.sort(key=lambda x: (x.t, x.beat))
    loud = [x for x in timed if x.a["do"] in LOUD and x.dur > 0
            and cast.get(x.a.get("on"), {}).get("style") != "source"]
    for n, q in enumerate(loud):
        for p in loud[:n]:
            if p.a.get("on", "table") != q.a.get("on", "table") and q.t < p.t + max(p.dur, STACK_MS):
                errors.append(f"beat '{beats[q.beat]['id']}': {q.a['do']} on '{q.a.get('on', 'table')}' at "
                              f"{q.t / 1000:.2f}s starts while {p.a['do']} on '{p.a.get('on', 'table')}' "
                              f"({p.t / 1000:.2f}s) is still moving; one change at a time, let the story lead")

    edge = {"print": world["print"]["border"], "footage": world["print"]["border"],
            "cutout": world["cutout"]["outline_px"]}   # a cutout's paper edge lies outside its shape
    border = {cid: edge.get(el["kind"], 0) for cid, el in cast.items()}
    tilt = {cid: el.get("layout", {}).get("tilt_deg", el.get("rotate", 0)) for cid, el in cast.items()}
    frame = {cid: (border[cid], tilt[cid]) for cid, el in cast.items() if border[cid]}
    sl, st, sr, sb_ = geo.safe
    overlay_place = {"x": round((sl + sr) / 2 / W, 4), "y": round((st + sb_) / 2 / H, 4), "w": round((sr - sl) / W, 4)}
    looks = {cid: layout.Look((sb_ - st) / (sr - sl) if el["kind"] in OVERLAY_KINDS else _aspect(el, records.get(cid)),
                              border[cid], tilt[cid], strip_text(el, records.get(cid)), world["source_strip"]["size"],
                              world["label"]["size"])
             for cid, el in cast.items()}
    homes: dict[str, dict] = {}
    for cid, el in sorted(cast.items(),  # beside comes last
                          key=lambda kv: "beside" in layout.for_orientation(kv[1].get("layout", {}), geo.orientation)):
        homes[cid] = (dict(overlay_place) if el["kind"] in OVERLAY_KINDS
                      else layout.resolve(el.get("home") or el["layout"], looks[cid], geo, homes))
    for cid, el in cast.items():
        if el["kind"] in layout.PICTURE_KINDS and "layout" in el and "home" not in el:
            if why := layout.too_small(el["layout"], homes[cid], looks[cid], geo):
                errors.append(f"cast '{cid}' ({el['kind']}) {why}")
    rects = {cid: _rect(homes[cid], looks[cid].aspect, geo, border[cid]) for cid in cast}
    home_rects = dict(rects)
    places = dict(homes)  # where each element is now, as the film goes
    visible: set[str] = set()
    entered_at: dict[str, int] = {}
    texts: list[tuple[int, int, str]] = []   # (from, to, what)
    open_text: dict[str, tuple[int, str]] = {}  # element id or label key -> (since, what)
    stamps: list[tuple[int, int, set[str]]] = []
    camera = [{"at_ms": 0, "dur_ms": 0, "cut": True, **_camera(sb["opening"]["camera"], rects, geo, frame=frame)}]
    # what the camera is framing (None: the table); a push stays where it is until a pull or a cut moves it,
    # so once its subject has left, the next cut goes back to the table (longform_test_atlantic_cable: a map
    # entered under a 2x push on a print that had gone, and showed one coast of the ocean)
    shot = {"on": None if sb["opening"]["camera"]["on"] == "table" else sb["opening"]["camera"]["on"], "left": None}
    sets = [{"at_ms": 0, "set": sb["opening"].get("set", "light")}]
    events, sfx, drops, hushes, changes = [], [], [], [], []
    still_until = -1
    foley = foley_for(world)
    foley_db = world.get("foley", {}).get("gain_db")

    def close_text(key: str, t: int) -> None:
        if key in open_text:
            since, what = open_text.pop(key)
            texts.append((since, t, what))

    cut_beats = {i for i, b in enumerate(beats) if b["cut"]}
    pending_cuts = sorted(cut_beats)

    def do_cut(i: int) -> None:
        b, cut = beats[i], beats[i]["cut"]
        if cut.get("set"):
            sets.append({"at_ms": b["start_ms"], "set": cut["set"]})
        cam = cut.get("camera")
        if cam:
            if cam["on"] != "table" and cam["on"] not in visible:
                errors.append(f"beat '{b['id']}': the cut frames '{cam['on']}', which is not on the table then")
            else:
                camera.append({"at_ms": b["start_ms"], "dur_ms": 0, "cut": True, **_camera(cam, rects, geo, frame=frame)})
                shot.update(on=None if cam["on"] == "table" else cam["on"], left=None)
        elif shot["on"] is not None and shot["on"] not in visible:
            camera.append({"at_ms": b["start_ms"], "dur_ms": 0, "cut": True, **_camera({"on": "table"}, rects, geo)})
            shot.update(on=None, left=None)
        changes.append((b["start_ms"], b["start_ms"] + 1))

    for x in timed:
        while pending_cuts and beats[pending_cuts[0]]["start_ms"] < x.t:  # same instant: actions first
            do_cut(pending_cuts.pop(0))
        a, t, do, on = x.a, x.t, x.a["do"], x.a.get("on")
        where = f"beat '{beats[x.beat]['id']}' {do}" + (f" on '{on}'" if on else "") + f" at {t / 1000:.2f}s"
        if do == "hush":   # sound only: the picture goes on
            hushes.append([t, t + x.dur])
            continue
        if t < still_until:
            errors.append(f"{where}: happens during a still; the question must hold")
        ev = {"at_ms": t, "dur_ms": x.dur, "do": do, "beat": beats[x.beat]["id"]}
        if on:
            ev["on"] = on
        for k in ("to", "text", "shape", "point", "size", "focus", "zoom", "highlight", "from", "why", "sound"):
            if k in a:
                ev[k] = a[k]
        if do == "enter":
            if on in visible:
                errors.append(f"{where}: already on the table")
            cut_now = bool(pending_cuts) and beats[pending_cuts[0]]["start_ms"] == t  # it reframes at this instant
            if shot["left"] is not None and not cut_now:
                errors.append(f"{where}: the camera is still pushed in on '{shot['on']}', which left the table at "
                              f"{shot['left'] / 1000:.2f}s, so '{on}' would be seen through that close-up; "
                              f"pull to the table or cut first")
            visible.add(on)
            entered_at.setdefault(on, t)
            el = cast[on]
            if el["kind"] in TEXT_KINDS and el.get("style") != "source":
                open_text[on] = (t, el.get("text") or el["kind"])
        elif do == "still":
            still_until = t + x.dur
            drops.append([t, t + x.dur])
        elif do == "pull" and on in (None, "table"):
            pass
        elif on not in visible:
            errors.append(f"{where}: '{on}' is not on the table (enter it first)")
        if do == "exit":
            visible.discard(on)
            if on == shot["on"]:
                shot["left"] = t
            for key in [k for k in open_text if k == on or k.startswith(on + "/")]:
                close_text(key, t)
        elif do == "move":
            places[on] = layout.resolve(a["to"], looks[on], geo, places)
            ev["to"] = places[on]
            rects[on] = _rect(places[on], looks[on].aspect, geo, border[on])
        elif do == "label":
            close_text(f"{on}/label", t)
            open_text[f"{on}/label"] = (t, a["text"])
        elif do == "stamp":
            open_text[f"{on}/stamp"] = (t, a["text"])
            stamps.append((t, beats[x.beat]["end_ms"], {norm(w) for w in a["text"].split()} | FILLER))
        elif do == "count":
            close_text(f"{on}/count", t)
            open_text[f"{on}/count"] = (t, str(a["to"]))
        elif do in ("push", "punch"):
            zoom = a.get("zoom", 1.6 if do == "push" else 1.3)
            if do == "punch":  # a jolt closer from where the camera is, centred on the surprise
                target = _camera({"on": on, "fit": "whole", "focus": a.get("focus")}, rects, geo)
                s0 = camera[-1]["scale"] * zoom
                target = {"x": target["x"], "y": round(target["y"] - (H / 2 - PICTURE_Y) / target["scale"]
                                                      + (H / 2 - PICTURE_Y) / s0, 1), "scale": round(s0, 4)}
            elif cast[on]["kind"] in LEAN_KINDS:  # a text: lean in on the table, never fill the frame with it
                target, cut_off = _lean_in(camera[-1], rects[on], zoom,
                                           [rects[v] for v in visible | {on} if cast[v]["kind"] not in OVERLAY_KINDS], geo)
                if cut_off:
                    errors.append(f"beat '{beats[x.beat]['id']}': push on '{on}' at {t / 1000:.2f}s (zoom {zoom:g}) "
                                  f"takes part of the table off the frame; use a smaller zoom")
            else:  # closer than where the camera already is, never further away
                target = _camera({"on": on, "fit": "whole", "focus": a.get("focus")}, rects, geo, zoom)
                if camera[-1]["scale"] * zoom > target["scale"]:
                    target = _camera({"on": on, "fit": "cover", "focus": a.get("focus")}, rects, geo, frame=frame)
                    target["scale"] = round(camera[-1]["scale"] * zoom, 4)
                if cast[on]["kind"] == "quote_card" and (off := card_text_off_safe(rects[on], target, geo)):
                    errors.append(f"beat '{beats[x.beat]['id']}': push on quote card '{on}' at {t / 1000:.2f}s "
                                  f"(zoom {zoom:g}) cuts its text at the {off[0]} edge of the safe frame; "
                                  f"zoom {zoom * off[1] / target['scale']:.2f} at most, or push on another element")
            camera.append({"at_ms": t, "dur_ms": x.dur, "cut": False, **target})
            shot.update(on=on, left=None)
        elif do == "pull":
            camera.append({"at_ms": t, "dur_ms": x.dur, "cut": False,
                           **_camera({"on": on or "table", "fit": "whole"}, rects, geo)})
            shot.update(on=None if on in (None, "table") else on, left=None)
        if a.get("sound"):
            sfx.append({"at_ms": t, "src": f"audio/sfx/{a['sound']}.wav"})
        elif on in cast and do not in CAMERA_ACTIONS and (name := foley(do, cast[on]["kind"])):
            sfx.append({"at_ms": t, "src": f"audio/sfx/foley/{name}.wav", "gain_db": foley_db, "foley": True})
        events.append(ev)
        # a still holds the picture: studio/watch.py sees it as frozen, so only its start is a change
        changes.append((t, t + (1 if do == "still" else max(x.dur, 1))))
    for i in pending_cuts:
        do_cut(i)
    if geo.orientation == "landscape":
        glide_text_beats(beats, sb["beats"], events, cast, duration_ms)
    for key in list(open_text):
        close_text(key, duration_ms)

    easing = world["motion"]["easing"]
    captions = [p for p in caption_pages(words) if not on_a_stamp(p, stamps)]
    spans = _subject_spans(events, cast, home_rects, looks, border, geo, duration_ms, easing)
    off = texts_off_frame(events, camera, spans, looks, geo, easing, world.get("stamp_place"))
    maps = {cid: (_figure(el, looks[cid].aspect, script), rects[cid]) for cid, el in cast.items()
            if el["kind"] == "map_route"}
    off += map_names_off_frame(events, camera, maps, duration_ms, geo, easing)
    if off:   # with the errors found so far: one run lists every problem, not the first kind of them
        raise StoryboardError(errors + off)
    if geo.captions == "burned":
        ends = {b["id"]: b["end_ms"] for b in beats}
        captions = place_captions(captions, camera, spans, geo, caption_metrics(world["captions"]), easing,
                                  mark_spans(events, ends), beats, drops)

    # footage plays its segments: the first when it enters, the others on their words
    cast_out = []
    for cid, el in cast.items():
        rec = records.get(cid)
        out = {k: v for k, v in el.items() if k not in ("source", "segments", "layout", "rotate", "region",
                                                         "source_id")}
        out.update(_figure(el, _aspect(el, rec), script))
        out["home"] = homes[cid]
        if tilt[cid]:
            out["rotate"] = tilt[cid]
        out["aspect"] = round(_aspect(el, rec), 4)
        if rec is not None:
            out.update(src=rec.path, width=rec.width, height=rec.height, credit=short_credit(rec))
        if el["kind"] == "footage" and el.get("segments"):
            if cid not in entered_at:
                errors.append(f"cast '{cid}': footage that never enters")
            else:
                clips = []
                for n, seg in enumerate(el["segments"]):
                    start = entered_at[cid] if n == 0 else at(seg["at"])
                    if clips and start <= clips[-1]["at_ms"]:
                        errors.append(f"cast '{cid}': segment {n + 1} starts before segment {n}")
                    clips.append({"at_ms": start, "from_ms": round(seg["start"] * 1000),
                                  "to_ms": round(seg["end"] * 1000)})
                    changes.append((start, start + round((seg["end"] - seg["start"]) * 1000)))
                marks = [x for x in timed if x.a["do"] == "mark" and x.a.get("on") == cid
                         and x.a.get("freeze_frame", True)]
                out["clips"] = freeze_clips(clips, [(x.t, x.dur + FREEZE_HOLD_MS) for x in marks])
        cast_out.append(out)
    if not entered_at:
        errors.append("nothing ever enters the table")
    for cid in cast:
        if cid not in entered_at:
            errors.append(f"cast '{cid}' never enters; remove it or use it")

    allow = {cid for cid, el in cast.items() if el.get("layout", {}).get("allow_overlap")}
    moves = [layout.Change(e["at_ms"], e["beat"], e["do"], e["on"], e.get("to"), e.get("text"))
             for e in events if e["do"] in ("enter", "exit", "move", "label")
             and cast[e["on"]]["kind"] not in OVERLAY_KINDS]   # a title card covers the table on purpose
    errors += layout.check_overlaps(moves, homes, looks, allow, geo)

    # None only for draft_storyboard's own compile: it reports the stretches instead (PLAN §10, 2026-12-17)
    for a0, b0 in (empty_stretches(events, duration_ms, empty_limit_ms) if empty_limit_ms is not None else []):
        errors.append(f"{a0 / 1000:.2f}-{b0 / 1000:.2f}s: the table is empty for {(b0 - a0) / 1000:.1f}s "
                      f"(limit {MAX_EMPTY_MS / 1000:.1f}s); let the next element enter on the word of the cut")
    shown = shown_spans(events, duration_ms)
    # None only for draft_storyboard's own compile: it lists the bare stretches instead (PLAN §10, 2026-12-18)
    bare = MAX_STILL_MS if bare_still_ms is None else bare_still_ms
    for a0, b0 in _gaps(changes, duration_ms, min(bare, MAX_STILL_MS)):
        pictured = any(cast[on]["kind"] in PICTURE_KINDS and a <= a0 and z >= b0 for on, a, z in shown)
        limit = MAX_STILL_MS if pictured else bare
        if b0 - a0 > limit:
            errors.append(f"{a0 / 1000:.1f}-{b0 / 1000:.1f}s: nothing changes on screen for {(b0 - a0) / 1000:.1f}s "
                          f"(limit {(limit + 1) / 1000:.1f}s" + ("" if pictured else " with only texts on the table, "
                          "as studio/watch.py") + "); add an action or a still")
    if text_only_ms is not None:
        for b, src in zip(beats, sb["beats"]):
            ms = text_only_time(shown, cast, b["start_ms"], b["end_ms"])
            if ms > text_only_ms and "text_only" not in src:
                errors.append(f"beat '{b['id']}': {ms / 1000:.1f}s with only words on the table (labels, no picture, "
                              f"no data; limit {text_only_ms / 1000:.1f}s a beat); show the thing the words name, "
                              "or give the beat text_only: {why}")
    for t0 in sorted({a0 for a0, _, _ in texts}):
        now = [w for a0, b0, w in texts if a0 <= t0 < b0]
        if len(now) > MAX_TEXTS:
            errors.append(f"{t0 / 1000:.2f}s: {len(now)} texts on screen at once ({', '.join(now)}); "
                          f"at most {MAX_TEXTS} besides captions")
    if errors:
        raise StoryboardError(errors)

    timeline = {
        "version": 5,
        "format": geo.name,
        "fps": config.FPS, "width": W, "height": H,
        "safe": list(geo.safe),
        "captions_mode": geo.captions,
        "duration_ms": duration_ms,
        "draft": draft,
        # sounds are in sfx and timing in events; of the motion only the curve goes to the renderer
        "world": {k: v for k, v in world.items() if k not in ("foley", "motion")} | {"motion": {"easing": easing}},
        "audio": {"voice": voice, "music": None,
                  "speech": speech_spans(words), "drops": drops,
                  "hushes": hushes},
        "sets": sets,
        "camera": camera,
        "cast": cast_out,
        "beats": [{k: v for k, v in b.items() if k != "cut"} | {
            "cut": b["cut"]["why"] if b["cut"] else None} for b in beats],
        "events": events,
        "focus": focus_track(events, cast),
        "sfx": sfx,
        "captions": captions,
    }
    return timeline, []


def prepare_audio(tl: dict, ep_dir: Path) -> None:
    """Copy the sound effects the timeline uses into the episode's audio/sfx (music is added by assemble.py)."""
    import shutil

    sfx_dir = ep_dir / "audio" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    for rel in {Path(e["src"]).relative_to("audio/sfx") for e in tl["sfx"]} - {None}:
        if rel.parts[0] == "library":   # the channel's library: studio/library.py copied it already
            continue
        (sfx_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(config.SFX_DIR / rel, sfx_dir / rel)
