"""Shot plan: the compiled storyboard as a second-by-second table, for reading and approval.

Written from timeline.json (v5), so every time in it is the time the film will use. One section per beat:
the spoken words, the viewer's question, the cut and its reason, then every change on screen with
its exact second, the word it lands on, what it means in the vocabulary and why the story needs it.
"""
from pathlib import Path

from studio.align import Word
from studio.storyboard import CUT_REASONS, JOBS, VOCAB


def _s(ms: int) -> str:
    return f"{ms / 1000:.2f}"


def _word_at(words: list[Word], ms: int) -> str:
    hit = [w.text for w in words if w.start_ms == ms]
    return f"“{hit[0]}”" if hit else "—"


def _what(ev: dict) -> str:
    do = ev["do"]
    if do == "move":
        return "moves"
    if do in ("label", "stamp"):
        return f"{do} “{ev['text']}”"
    if do == "count":
        hl = f", {ev['highlight']} lit" if ev.get("highlight") else ""
        return f"count to {ev['to']}{hl}"
    if do == "state":
        return f"becomes {ev['to']}"
    if do == "mark":
        return f"mark: {ev['shape']}"
    if do in ("push", "punch"):
        return f"{do} ×{ev.get('zoom', 1.6 if do == 'push' else 1.3)}"
    if do == "enter" and ev.get("from"):
        return f"enter from {ev['from']}"
    if do in ("enter", "exit") and ev["dur_ms"] == 0:
        return f"{do} at once"
    return do


def shot_plan(tl: dict, words: list[Word], title: str) -> str:
    clips = [(c["at_ms"], c, el["id"]) for el in tl["cast"] for c in el.get("clips", [])]
    sets = {s["at_ms"]: s["set"] for s in tl["sets"][1:]}
    out = [f"# Shot plan: {title}", "",
           f"{len(tl['beats'])} beats, {tl['duration_ms'] / 1000:.2f} s. Every time below is the second the "
           "film uses (from the recorded voice). One change at a time; every change has a reason in the story.",
           ""]
    shown: list[str] = []
    for n, b in enumerate(tl["beats"], start=1):
        a, z = b["start_ms"], b["end_ms"]
        spoken = " ".join(w.text for w in words if a <= w.start_ms < z)
        out += [f"## {n}. {_s(a)}–{_s(z)} s · {b['id']}", "",
                f"- **Voice:** {spoken}",
                f"- **Viewer asks:** {b['question']}",
                f"- **Picture's job:** {b['job']} ({JOBS[b['job']]})"]
        if b["cut"]:
            out.append(f"- **Cut at {_s(a)} s:** {CUT_REASONS[b['cut']]}"
                       + (f"; set changes to {sets[a]}" if a in sets else ""))
        else:
            out.append("- **Cut:** none, the camera keeps moving on the same table")
        out += ["", "| second | on the word | change | on | means | why now | lasts | sound |",
                "|---:|---|---|---|---|---|---:|---|"]
        rows = []
        for ev in tl["events"]:
            if ev["beat"] != b["id"]:
                continue
            rows.append((ev["at_ms"], f"| {_s(ev['at_ms'])} | {_word_at(words, ev['at_ms'])} | {_what(ev)} | "
                        f"{ev.get('on', 'whole frame')} | {VOCAB[ev['do']]['means']} | {ev.get('why', '')} | "
                        f"{ev['dur_ms'] / 1000:.2f} s | {ev.get('sound', '')} |"))
        for t, c, cid in clips:
            if a <= t < z:
                rows.append((t, f"| {_s(t)} | {_word_at(words, t)} | footage plays {c['from_ms'] / 1000:.1f}–"
                            f"{c['to_ms'] / 1000:.1f} s of the source | {cid} | real recording | "
                            f"the words describe what it shows | {(c['to_ms'] - c['from_ms']) / 1000:.2f} s | |"))
        for ev in tl["events"]:
            if ev["beat"] == b["id"] and ev["do"] == "enter":
                shown.append(ev["on"])
            elif ev["beat"] == b["id"] and ev["do"] == "exit" and ev["on"] in shown:
                shown.remove(ev["on"])
        out += [r for _, r in sorted(rows, key=lambda r: r[0])]
        out += ["", f"On screen when the beat ends: {', '.join(shown) or 'nothing'}.", ""]
    return "\n".join(out)


def write(tl: dict, words: list[Word], title: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "shot_plan.md"
    path.write_text(shot_plan(tl, words, title), encoding="utf-8")
    return path
