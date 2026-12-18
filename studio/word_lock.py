"""Cut to the word: make the picture answer the voice.

    python -m studio.word_lock --episode <slug> --chapter <id> [--write] [--estimate]

Takes a chapter's storyboard as it is, compiles it with the voice timing and measures it (studio/reaction.py):
which key words (names, numbers, dates, topic words) get no visual event, and where the picture stands still
longer than reaction.GAP_MAX_MS. Then, in time order, it puts an action on each of them, from the vocabulary
the compiler knows, and keeps an action only when storyboard.check() and compile_timeline() report no error
they did not report before:

- a name or topic word: the element that carries it (its id, caption, text or source) enters on the word if
  it is not on the table, or the camera pushes on it if it is;
- a number or date: a label with it on the picture on the table (the compiler refuses a number no claim backs),
  for a date first a stamp;
- anything else, and every stretch without change: the camera pushes on the main thing on the table, or pulls
  back to the context when it is already close (a push zooms in from wherever the camera is, so the two take
  turns).

Every action it adds says why ("word lock: ..."). Nothing is invented: it only moves the camera and shows
elements, numbers and dates the storyboard and script already have. Material that is missing (a portrait for a
name, studio/cast_pool.py) stays missing and is listed. Without --write it prints what it would add.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

from studio import config, reaction, storyboard
from studio.align import Word, norm

PUSH_ZOOM = 1.12
WHY = "word lock"
SHOWABLE = ("print", "footage", "cutout", "drawing", "map_route", "chart", "tally", "timeline_bar", "quote_card",
            "label")
LABEL_ON = ("print", "footage", "drawing", "tally", "cutout")
STAMP_ON = ("print", "cutout")
DATE = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")


def anchor_for(words: list[Word], i: int) -> str | None:
    """An anchor ("block:word#n") that find_anchor resolves to word i, or None."""
    w = words[i]
    token = norm(w.text)
    if not token:
        return None
    for n in range(1, 50):
        a = f"{w.block_id}:{token}" + (f"#{n}" if n > 1 else "")
        j = storyboard.find_anchor(a, words)
        if j == i:
            return a
        if j is None or j > i:
            return None
    return None


def errors_of(sb: dict, script: dict, compile_args: tuple) -> tuple[list[str], dict | None]:
    """check() and compile_timeline() errors of a storyboard, and a timeline to measure: the real one when it
    compiles, else one compiled without the words-only limit (TEXT_ONLY_MAX_MS), so that a storyboard whose only
    fault is too few pictures can still be locked to the voice (the error stays and is reported)."""
    _, errs = storyboard.check(sb, script)
    if errs:
        return errs, None
    world, words, records, duration, fmt = compile_args
    try:
        tl, _ = storyboard.compile_timeline(sb, world, script, words, records, duration, None, True, fmt)
        return [], tl
    except storyboard.StoryboardError as e:
        errs = list(e.errors)
    try:
        tl, _ = storyboard.compile_timeline(sb, world, script, words, records, duration, None, True, fmt,
                                            text_only_ms=None)
    except storyboard.StoryboardError:
        tl = None
    return errs, tl


def _visible(tl_events: list[dict], t: int) -> list[str]:
    """Ids on the table at t, most recently entered first."""
    on: list[str] = []
    for e in sorted(tl_events, key=lambda e: e["at_ms"]):
        if e["at_ms"] > t:
            break
        if e["do"] == "enter":
            on = [e["on"]] + [x for x in on if x != e["on"]]
        elif e["do"] == "exit" and e.get("on") in on:
            on.remove(e["on"])
    return on


def _beat_of(sb: dict, beats_ms: list[dict], t: int) -> dict | None:
    for b, m in zip(sb["beats"], beats_ms):
        if m["start_ms"] <= t < m["end_ms"]:
            return b
    return None


def _carries(el: dict, phrase: str) -> bool:
    """Does this element show the thing the phrase names?"""
    words = {norm(x) for x in phrase.split() if len(norm(x)) >= 4}
    hay = " ".join(str(v) for v in (el.get("id"), el.get("caption"), el.get("text"), el.get("title"),
                                    el.get("source", {}).get("target"), el.get("figure"))).lower()
    return any(re.search(rf"\b{re.escape(w)}", hay) for w in words)


def _main(cast: dict, on: list[str]) -> str | None:
    """The thing the eye is on: the newest picture on the table, else the newest anything."""
    for kinds in (("print", "footage", "cutout", "drawing", "map_route", "chart", "quote_card"), SHOWABLE):
        for x in on:
            if cast[x]["kind"] in kinds:
                return x
    return None


def _closer(camera: list[dict], t: int) -> bool:
    """Is the camera closer at t than at the opening (so the next move should be a pull)?"""
    before = [k for k in camera if k["at_ms"] <= t]
    return bool(before) and before[-1]["scale"] > camera[0]["scale"] * 1.05


def options(kind: str, text: str, cast: dict, on: list[str], camera: list[dict], t: int) -> list[dict]:
    """Actions that would answer a key phrase at t, best first (anchor and why added by the caller)."""
    out: list[dict] = []
    if kind in ("name", "topic"):
        for eid, el in cast.items():
            if el["kind"] in SHOWABLE and _carries(el, text):
                out.append({"do": "push", "on": eid, "zoom": PUSH_ZOOM, "dur": 600} if eid in on
                           else {"do": "enter", "on": eid})
    main = _main(cast, on)
    if kind in ("number", "name") and main:
        if DATE.search(text) and cast[main]["kind"] in STAMP_ON and len(text) <= config.STAMP_MAX_CHARS:
            out.append({"do": "stamp", "on": main, "text": text.upper()})
        if re.search(r"\d", text) and cast[main]["kind"] in LABEL_ON:
            out.append({"do": "label", "on": main, "text": text})
    out += moves(cast, on, camera, t)
    return out


def moves(cast: dict, on: list[str], camera: list[dict], t: int) -> list[dict]:
    """Camera moves that keep the eye busy, best first: push on the main thing (then on the others on the
    table), or pull back to the context first when the camera is already close."""
    main = _main(cast, on)
    others = [x for x in on if x != main and cast[x]["kind"] in SHOWABLE]
    push = [{"do": "push", "on": x, "zoom": z, "dur": 600} for x in ([main] if main else []) + others
            for z in (PUSH_ZOOM, 1.06, 1.2)]
    pull = [{"do": "pull", "dur": 600}]
    return pull + push if _closer(camera, t) else push + pull


def lock(sb: dict, script: dict, world: dict, words: list[Word], records: dict, duration: int, fmt: str,
         names: list[str] | None = None, log=print) -> tuple[dict, list[str], dict, dict]:
    """A copy of the storyboard with word-locked actions added; what was added; reaction before and after."""
    args = (world, words, records, duration, fmt)
    sb = copy.deepcopy(sb)
    cast = {el["id"]: el for el in sb["cast"]}
    base, tl = errors_of(sb, script, args)
    if tl is None:
        raise storyboard.StoryboardError(base + ["word lock needs a storyboard that compiles; fix the errors above "
                                                 "first (or run it from draft_storyboard, which repairs them)"])
    known = set(base)
    before = reaction.measure(tl, words, names)
    added: list[str] = []
    timed = [(i, w) for i, w in enumerate(words) if w.start_ms >= 0]

    def word_index(t0: int) -> int | None:
        return next((i for i, w in timed if w.start_ms >= t0), None)

    def attempt(i: int, opts: list[dict], what: str, lo: int, hi: int) -> bool:
        """Add the first option that breaks no new rule and really changes the frame in [lo, hi]."""
        nonlocal tl
        anchor = anchor_for(words, i)
        if not anchor:
            return False
        beat = _beat_of(sb, tl["beats"], words[i].start_ms)
        if beat is None:
            return False
        for o in opts:
            a = {"at": anchor, **o, "why": f"{WHY}: {what}"}
            beat["actions"].append(a)
            errs, new_tl = errors_of(sb, script, args)
            seen = set(reaction.visual_times(tl))
            if (new_tl is not None and set(errs) <= known
                    and any(lo <= v <= hi and v not in seen for v in reaction.visual_times(new_tl))):
                tl = new_tl
                added.append(f"{words[i].start_ms / 1000:6.2f}s  {a['do']:6s} {a.get('on', ''):14s} {what}")
                return True
            beat["actions"].pop()
        return False

    # 1. every key phrase the picture does not answer
    m = reaction.measure(tl, words, names)
    for miss in m["misses"]:
        t = int(miss["at_s"] * 1000)
        i = word_index(t)
        if i is None:
            continue
        on = _visible(tl["events"], t)
        kind = miss["kind"]
        lo, hi = t - reaction.REACT_BEFORE_MS, t + reaction.REACT_AFTER_MS
        if not attempt(i, options(kind, miss["text"], cast, on, tl["camera"], t), f"'{miss['text']}' ({kind})",
                       lo, hi):
            log(f"[word_lock] nothing fits '{miss['text']}' at {miss['at_s']:.1f}s")
    # 2. every stretch without change: a move on a word near the middle, until none is left or none fits
    for _ in range(40):
        m = reaction.measure(tl, words, names)
        if not m["gaps"]:
            break
        progress = False
        for g in m["gaps"]:
            a0, a1 = int(g["from_s"] * 1000), int((g["from_s"] + g["s"]) * 1000)
            mid = (a0 + a1) // 2
            cands = sorted((i for i, w in timed if a0 + 500 <= w.start_ms <= a1 - 500),
                           key=lambda i: (abs(words[i].start_ms - mid), -len(norm(words[i].text))))
            for i in cands[:6]:
                t = words[i].start_ms
                if attempt(i, moves(cast, _visible(tl["events"], t), tl["camera"], t),
                           f"{g['s']:.1f}s without change from {g['from_s']:.1f}s", a0 + 1, a1 - 1):
                    progress = True
                    break
            if progress:
                break
        if not progress:
            break
    after = reaction.measure(tl, words, names)
    return sb, added, before, after


def main(argv: list[str] | None = None) -> None:
    from studio import align, assets, audio, cast_pool, episode

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--episode", required=True)
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--write", action="store_true", help="write the locked storyboard.json (else only report)")
    ap.add_argument("--estimate", action="store_true", help="estimated timing instead of the recorded voice")
    args = ap.parse_args(argv)
    ep = episode.load_episode(config.episode_dir(args.episode), draft=True)
    ch = next((c for c in ep.chapters if c.id == args.chapter), None)
    if ch is None:
        sys.exit(f"no chapter {args.chapter}")
    path = ch.dir / "storyboard.json"
    sb, world = storyboard.load_storyboard(path, ch.view)
    wav = ch.dir / "audio" / "voice.wav"
    if wav.exists() and not args.estimate:
        words, _ = align.align(ch.view, wav)
        duration = max(audio.duration_ms(wav), words[-1].end_ms + 300)
    else:
        words = align.script_words(ch.view)
        duration = align.estimate_words(words)
    records = assets.fetch_cast(sb["cast"], ep.dir, fmt=ep.format, allow_share_alike=True)
    try:
        locked, added, before, after = lock(sb, ch.view, world, words, records, duration, ep.format,
                                            cast_pool.named_people(ch))
    except storyboard.StoryboardError as e:
        sys.exit("[word_lock] " + "\n  - ".join(e.errors))
    print("\n".join(added) or "[word_lock] nothing to add")
    print(reaction.table({f"{ch.id} before": before, f"{ch.id} after": after}))
    for p in reaction.problems(after):
        print(f"[word_lock] still: {p}")
    if args.write:
        path.write_text(json.dumps(locked, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[word_lock] wrote {path}")


if __name__ == "__main__":
    main()
