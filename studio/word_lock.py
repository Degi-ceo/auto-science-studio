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
    # a name or number on the table underlined as the voice goes on about it (a hand-drawn stroke under the words)
    under = [{"do": "mark", "on": x, "shape": "underline", "point": {"x": 0.5, "y": 0.92}, "size": 0.8}
             for x in on if cast[x]["kind"] == "label" and cast[x].get("style") != "source"]
    return (pull + push if _closer(camera, t) else push + pull) + under


def faces(sb: dict, script: dict, args: tuple, pool: dict, fetch, known: set[str], log=print) -> list[str]:
    """A name on a label becomes the person's picture: each label with style 'name' whose text a portrait in
    the cast pool names (cast_pool.portraits: the whole name, nobody else of that name) turns into a print of
    it, same id, same place, same actions. Kept only when the storyboard still compiles with no new error
    (often with fewer: a beat of bare words now has a picture)."""
    records = args[2]
    done = []
    for n, el in enumerate(sb["cast"]):
        if el["kind"] != "label" or el.get("style") != "name":
            continue
        for c in portraits_for(pool, el["text"])[:3]:
            face = {"id": el["id"], "kind": "print", "source": dict(c["source"]), "caption": el["text"],
                    "layout": copy.deepcopy(el.get("layout", {"zone": "center"}))}
            try:
                records.update(fetch([face]))
            except Exception as e:   # licence, download: try the next candidate, say why
                log(f"[word_lock] {el['text']}: {c['source']['target']} not usable ({e})")
                continue
            sb["cast"][n] = face
            errs, tl = errors_of(sb, script, args)
            if tl is not None and set(errs) <= known:
                known.intersection_update(errs)
                done.append(f"face   {el['id']:14s} '{el['text']}' -> {c['source']['target']}")
                break
            sb["cast"][n] = el
            log(f"[word_lock] {el['text']}: {c['source']['target']} does not fit: "
                + "; ".join(e for e in errs if e not in known)[:300])
    return done


INSERT_MS = 2200          # a cut-in shows for about this long before the picture before it comes back


def _source_key(el: dict) -> tuple:
    src = el.get("source", {})
    return (src.get("type"), str(src.get("target")))


def _caption(c: dict) -> str:
    t = re.sub(r"^File:", "", c.get("title", ""))
    t = re.sub(r"\.(jpe?g|png|tiff?|gif|webp)$", "", t, flags=re.I)
    t = re.sub(r"\s*\((IA|LCCN)[^)]*\)|\s+(RMG|MET|LCCN)\s*\S+$", "", t)
    return (t[:77] + "...") if len(t) > 80 else t


def inserts(text: str, i: int, words: list[Word], tl: dict, sb: dict, cast: dict, on: list[str], pool: dict,
            fetch, used: set, log=print) -> list[dict]:
    """Cut-ins for a name the voice says: a picture from the cast pool whose title names it (cast_pool.
    pictures_of) takes the main picture's place on the word, and the main picture comes back about INSERT_MS
    later, on a word of the same beat. Each pool picture is used once."""
    from studio import cast_pool

    main = _main(cast, on)
    if not main or cast[main]["kind"] not in ("print", "footage", "cutout", "drawing"):
        return []
    t = words[i].start_ms
    beat_end = next((b["end_ms"] for b in tl["beats"] if b["start_ms"] <= t < b["end_ms"]), t)
    back = next((j for j, w in enumerate(words) if t + INSERT_MS <= w.start_ms < beat_end - 300), None)
    out = []
    for c in cast_pool.pictures_of(pool, text):
        key = (c["source"]["type"], str(c["source"]["target"]))
        if key in used or len(out) >= 2:
            continue
        eid = "ins_" + re.sub(r"[^a-z0-9]+", "_", _caption(c).lower())[:24].strip("_")
        new = {"id": eid, "kind": "print", "source": dict(c["source"]), "caption": _caption(c),
               "layout": copy.deepcopy(cast[main].get("layout", {"zone": "center"}))}
        try:
            recs = fetch([new])
        except Exception as e:
            log(f"[word_lock] {text}: {c['source']['target']} not usable ({e})")
            continue
        steps = [(i, {"do": "exit", "on": main, "dur": 0}), (i, {"do": "enter", "on": eid, "dur": 0})]
        if back is not None:
            steps += [(back, {"do": "exit", "on": eid, "dur": 0}), (back, {"do": "enter", "on": main, "dur": 0})]
        out.append({"steps": steps, "_new": new, "_records": recs})
    return out


def portraits_for(pool: dict, name: str) -> list[dict]:
    from studio import cast_pool
    return cast_pool.portraits(pool, name)


def lock(sb: dict, script: dict, world: dict, words: list[Word], records: dict, duration: int, fmt: str,
         names: list[str] | None = None, log=print, pool: dict | None = None,
         fetch=None) -> tuple[dict, list[str], dict, dict]:
    """A copy of the storyboard with word-locked actions added; what was added; reaction before and after.
    With a cast pool (cast_pool.json) and a `fetch` for new elements' records, names on labels become faces
    first (faces())."""
    records = dict(records)
    args = (world, words, records, duration, fmt)
    sb = copy.deepcopy(sb)
    base, tl = errors_of(sb, script, args)
    before = reaction.measure(tl, words, names) if tl is not None else None
    known = set(base)
    added: list[str] = []
    if pool and fetch and tl is not None:
        added += faces(sb, script, args, pool, fetch, known, log)
        base, tl = errors_of(sb, script, args)
    cast = {el["id"]: el for el in sb["cast"]}
    used_sources = {_source_key(el) for el in sb["cast"] if el.get("source")}
    if tl is None:
        raise storyboard.StoryboardError(base + ["word lock needs a storyboard that compiles; fix the errors above "
                                                 "first (or run it from draft_storyboard, which repairs them)"])
    known = set(base)
    timed = [(i, w) for i, w in enumerate(words) if w.start_ms >= 0]

    def word_index(t0: int) -> int | None:
        return next((i for i, w in timed if w.start_ms >= t0), None)

    def attempt(i: int, opts: list, what: str, lo: int, hi: int) -> bool:
        """Add the first option that breaks no new rule and really changes the frame in [lo, hi]. An option is
        one action (on word i) or a list of (word index, action) for an insert; an insert may bring a new
        element ('_new': the cast element, '_records': its asset records)."""
        nonlocal tl
        for o in opts:
            steps = o["steps"] if "steps" in o else [(i, o)]
            placed, ok = [], True
            if "_new" in o:
                sb["cast"].append(o["_new"])
                cast[o["_new"]["id"]] = o["_new"]
                records.update(o["_records"])
            for j, act in steps:
                anchor = anchor_for(words, j)
                beat = _beat_of(sb, tl["beats"], words[j].start_ms) if anchor else None
                if beat is None:
                    ok = False
                    break
                a = {"at": anchor, **act, "why": f"{WHY}: {what}"}
                beat["actions"].append(a)
                placed.append((beat, a))
            if ok:
                errs, new_tl = errors_of(sb, script, args)
                seen = set(reaction.visual_times(tl))
                if (new_tl is not None and set(errs) <= known
                        and any(lo <= v <= hi and v not in seen for v in reaction.visual_times(new_tl))):
                    tl = new_tl
                    for beat, a in placed:
                        added.append(f"{words[i].start_ms / 1000:6.2f}s  {a['do']:6s} {a.get('on', ''):14s} {what}")
                    if "_new" in o:
                        used_sources.add(_source_key(o["_new"]))
                    return True
            for beat, a in placed:
                beat["actions"].remove(a)
            if "_new" in o:
                sb["cast"].remove(o["_new"])
                cast.pop(o["_new"]["id"], None)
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
        opts = options(kind, miss["text"], cast, on, tl["camera"], t)
        if pool and fetch and kind in ("name", "topic"):   # cut to a picture of the place or thing, and back
            n_carriers = sum(1 for o in opts if o.get("on") in cast and _carries(cast[o["on"]], miss["text"]))
            opts[n_carriers:n_carriers] = inserts(miss["text"], i, words, tl, sb, cast, on, pool, fetch,
                                                  used_sources, log)
        if not attempt(i, opts, f"'{miss['text']}' ({kind})", lo, hi):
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
    pool_path = ch.dir / "cast_pool.json"
    pool = json.loads(pool_path.read_text(encoding="utf-8")) if pool_path.exists() else None
    if pool is None:
        print(f"[word_lock] no {pool_path.name}: names stay words (python -m studio.cast_pool --episode "
              f"{args.episode} --chapter {ch.id})")
    fetch = lambda els: assets.fetch_cast(els, ep.dir, fmt=ep.format, allow_share_alike=True)
    try:
        locked, added, before, after = lock(sb, ch.view, world, words, records, duration, ep.format,
                                            cast_pool.named_people(ch), pool=pool, fetch=fetch)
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
