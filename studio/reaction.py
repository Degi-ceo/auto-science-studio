"""Does the picture answer the voice? Key words of the narration against the visual events of the timeline.

A key word is something the viewer can be shown the moment it is said: a name, a number or date, or a topic
word the chapter keeps coming back to (said TOPIC_MIN times or more). Neighbouring key words make one key phrase
("William Thomson", "15 July 1865"). A phrase has a reaction when a visual event (an element enters, a mark,
stamp, label, count, punch, push or pull, a camera cut or a quick camera move) starts between REACT_BEFORE_MS
before it and REACT_AFTER_MS after its last word.

The gate (`problems`): at least REACTION_MIN of the key phrases get a reaction and the picture never goes
longer than GAP_MAX_MS without a visual event. Measured on longform_test_atlantic_cable before this gate:
42% of key words with a reaction, gaps up to 6.5 s.
"""
from __future__ import annotations

import math
import re

REACTION_MIN = 0.8
GAP_MAX_MS = 2000
REACT_BEFORE_MS = 250
REACT_AFTER_MS = 400
QUICK_CAMERA_MS = 1200      # a camera move this short is an edit; a longer one is a drift
PHRASE_JOIN_MS = 250        # key words closer than this make one phrase
NOT_VISUAL = {"exit", "still", "hush"}
CAMERA_DOS = {"push", "pull", "punch"}   # counted through the camera keys they make, if the frame moves
CAMERA_MIN_ZOOM = 0.04
CAMERA_MIN_SHIFT = 0.03
HOLD_MAX_MS = 3500        # a still (the question held open) may stand this long without change

STOP = set("""a an the and or but nor so yet of to in on at by for with from into onto over under after before
about above below between through during without within against among across upon off out up down
is are was were be been being am do does did done have has had having will would shall should can could may
might must it its it's this that these those there here then than as if when where which who whom whose what
why how all any both each few more most other some such no not only own same too very just also even still
again once ever never always often he she they them his her their hers theirs him we us our you your i me my
one's said says say get got make made take took come came go went gone know knew seen see saw thing things
way ways time times something nothing anything everything someone anyone nobody everybody because while
until since though although however enough much many little less least lot lots back now well like
look looks looked name names better near end ends part parts kind sort same next last""".split())
TOPIC_MIN = 3              # a topic word is said this many times in the chapter

NUMBER_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred hundreds
thousand thousands million millions billion billions half dozen dozens first second third fourth fifth tenth
hundredth thousandth twice""".split())

SENTENCE_END = re.compile(r"[.!?:;\"”]$")


def _bare(text: str) -> str:
    return re.sub(r"[^\w'’-]", "", text).strip("'’-")


def _stem(word: str) -> str:
    w = word.lower().replace("’", "'")
    w = re.sub(r"'s$", "", w)
    return w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w


def key_flags(texts: list[str], names: list[str] | None = None) -> list[str | None]:
    """For each word: 'name', 'number', 'topic' or None. `names` are people and objects the script declares."""
    bare = [_bare(t) for t in texts]
    starts = [i == 0 or bool(SENTENCE_END.search(texts[i - 1])) for i in range(len(texts))]
    mid_caps = {b for b, s in zip(bare, starts) if b[:1].isupper() and not s}
    stems: dict[str, int] = {}
    for b in bare:
        s = _stem(b)
        if len(s) >= 4 and s not in STOP and not b[:1].isdigit():
            stems[s] = stems.get(s, 0) + 1
    named = set()
    for n in names or []:
        named.update(_bare(x) for x in n.split() if _bare(x).lower() not in STOP)
    out: list[str | None] = []
    said: set[str] = set()     # a topic word asks for a picture the first time only: the cable stays on screen
    for b, s in zip(bare, starts):
        low = b.lower()
        if not b:
            out.append(None)
        elif re.search(r"\d", b) or low in NUMBER_WORDS:
            out.append("number")
        elif b in named or (b[:1].isupper() and low not in STOP and (not s or b in mid_caps)):
            out.append("name")
        elif low not in STOP and stems.get(_stem(b), 0) >= TOPIC_MIN and len(_stem(b)) >= 4:
            out.append(None if _stem(b) in said else "topic")
            said.add(_stem(b))
        else:
            out.append(None)
    return out


def key_phrases(words: list, names: list[str] | None = None) -> list[dict]:
    """Timed key phrases: {text, kind, start_ms, end_ms}. `words` have .text/.start_ms/.end_ms (align.Word)
    or are dicts with the same keys; untimed words (start < 0) are left out."""
    get = (lambda w, k: w[k]) if words and isinstance(words[0], dict) else (lambda w, k: getattr(w, k))
    timed = [w for w in words if get(w, "start_ms") >= 0]
    flags = key_flags([get(w, "text") for w in timed], names)
    phrases: list[dict] = []
    for w, f in zip(timed, flags):
        if not f:
            continue
        last = phrases[-1] if phrases else None
        if (last and last["open"] and get(w, "start_ms") - last["end_ms"] <= PHRASE_JOIN_MS):
            last["text"] += " " + _bare(get(w, "text"))
            last["end_ms"] = get(w, "end_ms")
            last["kind"] = "name" if "name" in (last["kind"], f) else last["kind"]
        else:
            phrases.append({"text": _bare(get(w, "text")), "kind": f, "start_ms": get(w, "start_ms"),
                            "end_ms": get(w, "end_ms"), "open": True})
        phrases[-1]["open"] = not SENTENCE_END.search(get(w, "text")) and not get(w, "text").endswith(",")
    for p in phrases:
        p.pop("open")
    return phrases


def visual_spans(tl: dict) -> list[tuple[int, int]]:
    """(start, end) of everything the eye registers as a change: events on the table (not exits, holds,
    hushes or camera actions; an entrance or a line drawn out moves for its dur_ms) and camera keys that
    really move the frame (a cut, or a quick move that changes the zoom by CAMERA_MIN_ZOOM or shifts the view
    by CAMERA_MIN_SHIFT of the frame width). A pull when the camera already shows the whole table changes
    nothing and is not a reaction; a slow drift is not an edit."""
    from studio.storyboard import camera_at

    spans = {(e["at_ms"], e["at_ms"] + max(0, e.get("dur_ms", 0))) for e in tl["events"]
             if e["do"] not in NOT_VISUAL and e["do"] not in CAMERA_DOS}
    keys = tl.get("camera", [])
    width = tl.get("width", 1920)
    for i, k in enumerate(keys):
        if k["at_ms"] <= 0 or (not k.get("cut") and k.get("dur_ms", 0) > QUICK_CAMERA_MS):
            continue
        x0, y0, s0 = camera_at(keys, k["at_ms"] - 1)
        zoom = abs(k["scale"] / s0 - 1)
        shift = math.hypot(k["x"] - x0, k["y"] - y0) * s0 / width
        if zoom >= CAMERA_MIN_ZOOM or shift >= CAMERA_MIN_SHIFT:
            spans.add((k["at_ms"], k["at_ms"] + (0 if k.get("cut") else k.get("dur_ms", 0))))
    return sorted(spans)


def visual_times(tl: dict) -> list[int]:
    """Start times of visual_spans: the moments the picture answers something."""
    return sorted({a for a, _ in visual_spans(tl)})


def still_gaps(tl: dict) -> list[tuple[int, int]]:
    """(length, start) of the stretches where nothing on screen changes, longest first. A stretch with a
    deliberate hold in it (still: the question stays open, the music drops) may stand up to HOLD_MAX_MS."""
    holds = [e["at_ms"] for e in tl["events"] if e["do"] == "still"]
    out, cursor = [], 0
    for a, z in visual_spans(tl) + [(tl["duration_ms"], tl["duration_ms"])]:
        if a > cursor:
            hold = a - cursor <= HOLD_MAX_MS and any(cursor - 50 <= h < a for h in holds)
            if not hold:
                out.append((a - cursor, cursor))
        cursor = max(cursor, z)
    return sorted(out, reverse=True)


def measure(tl: dict, words: list, names: list[str] | None = None) -> dict:
    """Reaction rate, misses and gaps of one chapter timeline."""
    vis = visual_times(tl)
    phrases = key_phrases(words, names)
    misses = [p for p in phrases
              if not any(p["start_ms"] - REACT_BEFORE_MS <= v <= p["end_ms"] + REACT_AFTER_MS for v in vis)]
    gaps = still_gaps(tl)
    dur_s = tl["duration_ms"] / 1000
    return {"duration_s": round(dur_s, 1), "events": len(vis),
            "events_per_10s": round(len(vis) / dur_s * 10, 1) if dur_s else 0.0,
            "phrases": len(phrases), "reacted": len(phrases) - len(misses),
            "rate": round((len(phrases) - len(misses)) / len(phrases), 3) if phrases else 1.0,
            "misses": [{"text": p["text"], "kind": p["kind"], "at_s": round(p["start_ms"] / 1000, 2)} for p in misses],
            "max_gap_s": round(gaps[0][0] / 1000, 2) if gaps else 0.0,
            "gaps": [{"from_s": round(a / 1000, 2), "s": round(g / 1000, 2)} for g, a in gaps if g > GAP_MAX_MS]}


def problems(m: dict, rate_min: float = REACTION_MIN) -> list[str]:
    """Gate messages for one chapter's measure()."""
    out = []
    if m["rate"] < rate_min:
        shown = ", ".join(f"'{x['text']}' {x['at_s']:.1f}s" for x in m["misses"][:10])
        more = f" and {len(m['misses']) - 10} more" if len(m["misses"]) > 10 else ""
        out.append(f"the picture answers {m['rate']:.0%} of the key words ({m['reacted']}/{m['phrases']}); at least "
                   f"{rate_min:.0%}. Nothing happens on screen at: {shown}{more}. Put an action on each "
                   "(a portrait enters on a name, a count on a number, a stamp or label on a date, a mark or push "
                   "on the thing named)")
    if m["gaps"]:
        shown = ", ".join(f"{g['s']:.1f}s from {g['from_s']:.1f}s" for g in m["gaps"][:8])
        more = f" and {len(m['gaps']) - 8} more" if len(m["gaps"]) > 8 else ""
        out.append(f"{len(m['gaps'])} stretches without any change on screen longer than {GAP_MAX_MS / 1000:.1f}s: "
                   f"{shown}{more}; give the voice a picture to follow there")
    return out


def table(rows: dict[str, dict]) -> str:
    """Markdown table of measure() per chapter, for reports."""
    lines = ["| Chapter | Length | Changes / 10 s | Key words answered | Longest gap |", "|---|---|---|---|---|"]
    for cid, m in rows.items():
        lines.append(f"| {cid} | {m['duration_s']:.1f} s | {m['events_per_10s']:.1f} | {m['rate']:.0%} "
                     f"({m['reacted']}/{m['phrases']}) | {m['max_gap_s']:.1f} s |")
    return "\n".join(lines)
