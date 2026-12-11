"""Build timeline.json, the only thing Remotion reads (PLAN.md 4.2)."""
import shutil
from pathlib import Path

from studio import audio, config
from studio.align import Word, norm
from studio.assets import AssetRecord
from studio.script import block_shots, scene_spec

MOTIONS = ["push_in", "pan_right", "pull_out", "pan_left"]
IMAGE_TYPES = ("commons_photo", "cutout", "paper_figure", "paper_video", "manual")
PAGE_MAX_WORDS = 3
PAGE_MAX_CHARS = 18
PAGE_GAP_MS = 250
PAGE_TAIL_MS = 300
FILLER = {"in", "the", "a", "an", "of", "to"}  # small words that may ride along with a stamped word
STAMP_LEAD_MS = 400  # the page holding the stamped word starts a little before the stamp lands
SPEECH_GAP_MS = 450  # a shorter pause does not let the music come up


def block_times(script: dict, words: list[Word], duration_ms: int) -> dict[int, tuple[int, int]]:
    starts: dict[int, int] = {}
    prev_end = 0
    for w in words:
        if w.block_id not in starts:
            starts[w.block_id] = 0 if not starts else max(prev_end, w.start_ms - config.BLOCK_LEAD_MS)
        prev_end = w.end_ms
    ids = [b["id"] for b in script["blocks"]]
    out = {}
    for i, bid in enumerate(ids):
        end = starts[ids[i + 1]] if i + 1 < len(ids) else duration_ms
        out[bid] = (starts[bid], max(end, starts[bid] + 1))
    return out


def anchor_time(anchor: str, block_words: list[Word]) -> int | None:
    """Start time of the first word of `anchor` inside a block."""
    want = [norm(t) for t in anchor.replace("—", " ").split() if norm(t)]
    have = [norm(w.text) for w in block_words]
    if not want:
        return None
    for i in range(len(have) - len(want) + 1):
        window = have[i:i + len(want)]
        if window[:-1] == want[:-1] and window[-1].startswith(want[-1]) and (
                len(want) > 1 or window[0] == want[0] or window[0].startswith(want[0])):
            return block_words[i].start_ms
    for i, h in enumerate(have):  # anchor is part of one hyphenated word
        if "".join(want) in h:
            return block_words[i].start_ms
    return None


def caption_pages(words: list[Word]) -> list[dict]:
    pages: list[list[Word]] = []
    cur: list[Word] = []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        chars = sum(len(x.text) for x in cur) + len(cur) - 1
        close = (
            nxt is None
            or nxt.block_id != w.block_id
            or w.text.rstrip("\"'”)")[-1:] in ".,?!;:—"
            or nxt.start_ms - w.end_ms > PAGE_GAP_MS
            or len(cur) >= PAGE_MAX_WORDS
            or chars + 1 + len(nxt.text) > PAGE_MAX_CHARS
        )
        if close:
            pages.append(cur)
            cur = []
    out = []
    for i, page in enumerate(pages):
        end = page[-1].end_ms + PAGE_TAIL_MS
        if i + 1 < len(pages):
            end = min(end, pages[i + 1][0].start_ms)
        out.append({
            "start_ms": page[0].start_ms,
            "end_ms": max(end, page[-1].end_ms),
            "words": [{"text": w.text.replace(" —", "—"), "start_ms": w.start_ms, "end_ms": w.end_ms}
                      for w in page],
        })
    return out


def _on_a_stamp(page: dict, stamps: list[tuple[int, int, set[str]]]) -> bool:
    """A caption page that only repeats what a stamp is showing at that moment is left out."""
    said = {norm(w["text"]) for w in page["words"]}
    return any(a - STAMP_LEAD_MS <= page["start_ms"] < z and said <= on and said - FILLER for a, z, on in stamps)


def speech_spans(words: list[Word]) -> list[list[int]]:
    """Stretches of continuous speech; the music is turned down under them."""
    spans: list[list[int]] = []
    for w in words:
        if spans and w.start_ms - spans[-1][1] < SPEECH_GAP_MS:
            spans[-1][1] = w.end_ms
        else:
            spans.append([w.start_ms, w.end_ms])
    return spans


def _visual(block: dict, v: dict, rec: AssetRecord | None, sources: dict, motion: str) -> dict:
    vt = v["type"]
    out: dict = {"type": vt}
    if vt in IMAGE_TYPES:
        if rec is None:
            raise ValueError(f"block {block['id']}: no asset record")
        out.update(src=rec.path, width=rec.width, height=rec.height, credit=rec.credit)
        if rec.duration_ms:
            out["type"] = "video"
            out["label"] = "Footage from the paper" if vt == "paper_video" else None
            if rec.citation:
                out["figure"] = {"citation": rec.citation, "license": rec.license}
        elif vt == "paper_figure":
            out["figure"] = {"citation": rec.citation, "license": rec.license}
        else:
            focus = {"x": 0.5, "y": 0.5, "zoom": 1.12, **v.get("focus", {})}
            out.update(focus=focus, motion=v.get("motion", motion))
    elif vt == "scene":
        out["scene"] = v["target"]
        if "params" in v:
            out["params"] = v["params"]
        out["caption"] = "; ".join(dict.fromkeys(
            sources[c["source_id"]]["citation"] for c in block["claims"]))
    elif vt == "quote_card":
        out["quote"] = {"text": v["quote"], "highlight": v.get("highlight"),
                        "citation": sources[v["target"]]["citation"]}
    elif vt == "chart":
        c = v["chart"]
        out["chart"] = {"kind": c["kind"], "title": c.get("title"), "unit": c.get("unit"),
                        "points": c["points"], "source": sources[c["source_id"]]["citation"]}
    return out


def shot_times(block: dict, block_words: list[Word], start: int, end: int) -> list[tuple[int, int]]:
    """Start and end of every shot of a block: later shots cut in when their anchor is spoken."""
    cuts = [start]
    for anchor, _ in block_shots(block)[1:]:
        at = anchor_time(anchor, block_words)
        if at is None or at <= cuts[-1]:
            raise ValueError(f"block {block['id']}: cannot place the shot at '{anchor}' "
                             "(it must be spoken after the previous shot's anchor)")
        cuts.append(at)
    cuts.append(end)
    return list(zip(cuts, cuts[1:]))


def video_segments(block: dict, visual: dict, block_words: list[Word], start: int, end: int) -> list[dict]:
    """Place each segment of a video on the shot's clock and fit its speed to its screen time."""
    segs = visual["segments"]
    cuts = [start]
    for seg in segs[1:]:
        at = anchor_time(seg["anchor"], block_words)
        if at is None or at <= cuts[-1]:
            raise ValueError(f"block {block['id']}: cannot place video segment at '{seg['anchor']}' "
                             "(it must be spoken after the previous cut and inside this shot)")
        cuts.append(at)
    cuts.append(end)
    out = []
    for seg, a, b in zip(segs, cuts, cuts[1:]):
        have = (seg["end"] - seg["start"]) * 1000
        rate = min(1.0, have / (b - a))
        if rate < config.MIN_VIDEO_RATE:
            raise ValueError(
                f"block {block['id']}: video segment {seg['start']}-{seg['end']}s is too short for "
                f"{(b - a) / 1000:.1f}s on screen; give it at least {(b - a) * config.MIN_VIDEO_RATE / 1000:.1f}s")
        out.append({"at_ms": a, "from_ms": round(seg["start"] * 1000), "rate": round(rate, 3)})
    return out


def build(script: dict, records: dict[tuple[int, int], AssetRecord], words: list[Word], duration_ms: int,
          has_voice: bool, draft: bool, ep_dir: Path) -> tuple[dict, list[str]]:
    warnings: list[str] = []
    fmt = config.FORMATS[script["meta"]["format"]]
    sources = {s["id"]: s for s in script["sources"]}
    times = block_times(script, words, duration_ms)
    by_block: dict[int, list[Word]] = {}
    for w in words:
        by_block.setdefault(w.block_id, []).append(w)

    sfx_used: set[str] = set()
    muted: list[tuple[int, int]] = []  # shots that show the spoken words themselves
    stamps: list[tuple[int, int, set[str]]] = []  # (from, block end, words on the stamp)
    blocks = []
    motion_i = 0
    for b in script["blocks"]:
        start, end = times[b["id"]]
        block_words = by_block[b["id"]]
        cuts = shot_times(b, block_words, start, end)
        shots = []
        for n, ((_, v), (s_start, s_end)) in enumerate(zip(block_shots(b), cuts), start=1):
            motion = MOTIONS[motion_i % len(MOTIONS)]
            visual = _visual(b, v, records.get((b["id"], n)), sources, motion)
            if visual["type"] == "video":
                visual["segments"] = video_segments(b, v, block_words, s_start, s_end)
                visual.pop("motion", None)
                visual.pop("focus", None)
            if "motion" in visual:
                prev = shots[-1]["visual"] if shots else (blocks[-1]["shots"][-1]["visual"] if blocks else {})
                if prev.get("motion") == visual["motion"]:
                    motion_i += 1
                    visual["motion"] = v.get("motion") or MOTIONS[motion_i % len(MOTIONS)]
                motion_i += 1
            shots.append({"start_ms": s_start, "end_ms": s_end, "visual": visual})

        events = []
        cues = b.get("cues", [])
        for cue in cues:
            at = anchor_time(cue["anchor"], block_words)
            if at is None:
                warnings.append(f"block {b['id']}: could not place cue '{cue['anchor']}', using block start")
                at = start
            ev = {"at_ms": max(at, start), "action": cue["action"]}
            if cue["action"] == "sfx":
                ev["src"] = f"audio/sfx/{cue['name']}.wav"
                sfx_used.add(cue["name"])
            elif cue["action"] == "stamp":
                ev.update(label=cue["label"], x=cue["x"], y=cue["y"])
                shot_end = next((z for a, z in cuts if a <= ev["at_ms"] < z), end)
                stamps.append((ev["at_ms"], shot_end, {norm(t) for t in cue["label"].split()} | FILLER))
            elif cue["action"] == "annotate":
                ev.update(shape=cue["shape"], x=cue["x"], y=cue["y"], label=cue.get("label"))
            events.append(ev)
        if b.get("on_screen_text") and not any(c["action"] == "show_text" for c in cues):
            events.append({"at_ms": start, "action": "show_text"})
        events.sort(key=lambda e: e["at_ms"])

        for n, shot in enumerate(shots, start=1):
            if shot["visual"]["type"] != "scene":
                continue
            spec = scene_spec(shot["visual"]["scene"]) or {}
            per = spec.get("x-steps-per")
            need = len(shot["visual"]["params"][per]) if per else spec.get("x-steps-min", 0)
            have = sum(1 for e in events if e["action"] == "reveal" and shot["start_ms"] <= e["at_ms"] < shot["end_ms"])
            if have < need:
                raise ValueError(f"block {b['id']} shot {n}: scene '{shot['visual']['scene']}' needs {need} "
                                 f"reveal cue(s) spoken during the shot, found {have}")
            if spec.get("x-mute-captions"):
                muted.append((shot["start_ms"], shot["end_ms"]))

        blocks.append({"id": b["id"], "chapter": b.get("chapter"), "start_ms": start, "end_ms": end, "shots": shots,
                       "on_screen_text": b.get("on_screen_text"), "events": events})
        for n, shot in enumerate(shots, start=1):
            moving = shot["visual"]["type"] in ("video", "scene")
            inside = [e["at_ms"] for e in events if shot["start_ms"] < e["at_ms"] < shot["end_ms"]]
            marks = [shot["start_ms"], *inside, shot["end_ms"]]
            still = max(b2 - a2 for a2, b2 in zip(marks, marks[1:]))
            where = f"block {b['id']}" + (f" shot {n}" if len(shots) > 1 else "")
            if still > config.MAX_SHOT_MS and not moving:
                warnings.append(f"{where}: {still / 1000:.1f}s with nothing new on screen "
                                f"(limit {config.MAX_SHOT_MS / 1000:.1f}s); add a shot or a cue")

    lengths = [s["end_ms"] - s["start_ms"] for b in blocks for s in b["shots"]]
    mean = sum(lengths) / len(lengths)
    if len(lengths) > 3 and all(abs(x - mean) <= 0.2 * mean for x in lengths):
        warnings.append("all shots have nearly the same length; the edit will feel like a slideshow")

    sfx_dir = ep_dir / "audio" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    for name in sfx_used:
        shutil.copyfile(config.SFX_DIR / f"{name}.wav", sfx_dir / f"{name}.wav")
    music = ep_dir / "manual" / "music.mp3"
    if music.exists():
        audio.normalize_music(music, ep_dir / "audio" / "music.wav")

    timeline = {
        "version": 3,
        "format": script["meta"]["format"],
        "fps": config.FPS, "width": fmt["width"], "height": fmt["height"],
        "duration_ms": duration_ms,
        "draft": draft,
        "audio": {"voice": "audio/voice.wav" if has_voice else None,
                  "music": "audio/music.wav" if music.exists() else None,
                  "speech": speech_spans(words)},
        "blocks": blocks,
        "captions": [p for p in caption_pages(words)
                     if not any(a <= p["start_ms"] < z for a, z in muted) and not _on_a_stamp(p, stamps)],
    }
    return timeline, warnings
