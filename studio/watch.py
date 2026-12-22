"""Turn a rendered video into something a model can review: timestamped contact sheets,
frozen stretches, cuts and shot lengths, a loudness curve and integrated loudness (EBU R128).
Exits with code 1 when a gate in the report fails.

    python -m studio.watch episodes/<slug>/output/final_short_9x16_draft.mp4 [--fps 2]
    python -m studio.watch --episode <slug> [--chapter <id>] [--draft] [--format long_16x9]

Writes <video dir>/watch/sheet_NN.jpg and report.md.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

from studio import config, reaction

COLS, ROWS, THUMB_W = 6, 3, 300
FROZEN_DIFF = 0.6     # mean pixel change (0-255) under which two samples count as identical
FROZEN_MIN_S = config.FROZEN_MIN_S   # the storyboard compiler keeps every gap between changes under this
QUIET_DB = -45.0
CUT_SCENE = 0.30      # ffmpeg scene score above which a frame change counts as a cut
SPIKE_SCENE = 0.18    # ...or above this as a lone spike: a hard cut between two similar grey film shots
SPIKE_QUIET = 0.09    # the frames on both sides of a spike stay under this (film grain and pans stay near 0.05)
MAX_SHOT_S = 6.0      # gate: no single shot (cut to cut) longer than this
TARGET_LUFS = -14.0   # YouTube/TikTok playback target
LUFS_TOLERANCE = 1.0
MAX_TRUE_PEAK = -1.0
EPS_S = 0.001         # a frame stamped a hair before its slot (29.97 fps rounding) still belongs to it


def frame_filter(fps: float) -> str:
    """Keep the first frame at or after each k / fps seconds: the frame shown at the time printed on its tile.

    ffmpeg's `fps` filter rounds to the nearest output slot and keeps the last frame that falls in it, so at
    fps=2 each tile showed the picture about a quarter of a second after its label (7 frames at 30 fps).
    """
    return (f"select='eq(n\\,0)+gt(floor((t+{EPS_S})*{fps:g})\\,floor((prev_t+{EPS_S})*{fps:g}))',"
            f"scale={THUMB_W}:-2")


def _frames(video: Path, fps: float, tmp: Path) -> list[Path]:
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", frame_filter(fps), "-fps_mode", "passthrough",
                    "-q:v", "4", str(tmp / "f%05d.jpg")], check=True)
    return sorted(tmp.glob("f*.jpg"))


def _loudness(video: Path) -> list[float]:
    """RMS level in dBFS for every second of audio (empty when there is no audio)."""
    run = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "f32le", "-ac", "1",
                          "-ar", "8000", "-"], capture_output=True)
    pcm = np.frombuffer(run.stdout, dtype=np.float32)
    out = []
    for i in range(0, len(pcm), 8000):
        rms = float(np.sqrt(np.mean(pcm[i:i + 8000] ** 2))) if len(pcm[i:i + 8000]) else 0.0
        out.append(20 * np.log10(max(rms, 1e-6)))
    return out


def _cuts(video: Path) -> list[float]:
    """Times (s) where the picture changes hard enough to count as a cut."""
    run = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf",
                          "select='gte(scene,0)',metadata=print:key=lavfi.scene_score", "-an", "-f", "null", "-"],
                         capture_output=True, text=True)
    return cuts_from_scores(parse_scores(run.stderr))


def parse_scores(log: str) -> list[tuple[float, float]]:
    """(time, scene score) for every frame of an ffmpeg metadata=print log."""
    times = [float(m) for m in re.findall(r"pts_time:\s*([0-9.]+)", log)]
    scores = [float(m) for m in re.findall(r"lavfi\.scene_score=([0-9.]+)", log)]
    return list(zip(times, scores))


def cuts_from_scores(scores: list[tuple[float, float]]) -> list[float]:
    """A cut is a frame scoring over CUT_SCENE, or a lone spike over SPIKE_SCENE with quiet frames on both sides.

    Two grey, grainy newsreel shots can differ by only 0.2-0.3 (PLAN §10, hindenburg_1937 round 2); a pan or a
    flicker raises several frames in a row instead.
    """
    out = []
    for i, (t, s) in enumerate(scores):
        before = scores[i - 1][1] if i else 0.0
        after = scores[i + 1][1] if i + 1 < len(scores) else 0.0
        if s > CUT_SCENE or (s > SPIKE_SCENE and before < SPIKE_QUIET and after < SPIKE_QUIET):
            out.append(t)
    return out


def shot_lengths(cuts: list[float], duration: float) -> list[tuple[float, float]]:
    edges = [0.0, *sorted(c for c in cuts if 0 < c < duration), duration]
    return [(a, b) for a, b in zip(edges, edges[1:]) if b > a]


def _ebur128(video: Path) -> tuple[float | None, float | None]:
    run = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True)
    return parse_ebur128(run.stderr)


def parse_ebur128(log: str) -> tuple[float | None, float | None]:
    """Integrated loudness (LUFS) and true peak (dBTP) from the ebur128 summary."""
    summary = log[log.rfind("Summary:"):] if "Summary:" in log else ""
    i = re.search(r"I:\s*(-?[0-9.]+|-inf) LUFS", summary)
    tp = re.search(r"Peak:\s*(-?[0-9.]+|-inf) dBFS", summary)
    val = lambda m: None if not m or m.group(1) == "-inf" else float(m.group(1))
    return val(i), val(tp)


def parse_gaps(log: str, duration: float) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Black stretches and silent stretches from ffmpeg's blackdetect and silencedetect lines."""
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", log)]
    starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    # a silence that runs to the end of the file has a start and no end
    silent = [(max(0.0, a), ends[i] if i < len(ends) else duration) for i, a in enumerate(starts)]
    return black, silent


def _gaps(video: Path, duration: float, has_audio: bool):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0.5:pix_th=0.10"]
    if has_audio:
        cmd += ["-af", "silencedetect=n=-50dB:d=2.0"]
    p = subprocess.run([*cmd, "-f", "null", "-"], capture_output=True, text=True)
    return parse_gaps(p.stderr, duration)


def silent_draft(video: Path) -> bool:
    """A draft built without a voiceover: assemble.py left its effects at their own level and said so
    ("normalized": false in the film's .json). Loudness and silence are not the draft's to pass."""
    side = video.with_suffix(".json")
    if not video.stem.endswith("_draft") or not side.is_file():
        return False
    return json.loads(side.read_text(encoding="utf-8")).get("normalized") is False


def reaction_rows(video: Path) -> dict[str, dict]:
    """reaction.json of the chapters in this video: every chapter for a film in <episode>/output/,
    the one chapter for a render in <episode>/chapters/<id>/output/."""
    own = video.parent / "reaction.json"
    if own.is_file():
        return {video.parent.parent.name: json.loads(own.read_text(encoding="utf-8"))}
    found = sorted((video.parent.parent / "chapters").glob("*/output/reaction.json"))
    return {p.parent.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in found}


def watch(video: Path, fps: float = 2.0, continuous: bool = False) -> tuple[Path, list[str]]:
    out_dir = video.parent / "watch"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("sheet_*.jpg"):
        old.unlink()
    font = ImageFont.load_default(size=20)
    with tempfile.TemporaryDirectory() as tmp:
        files = _frames(video, fps, Path(tmp))
        if not files:
            sys.exit(f"no frames read from {video}")
        thumbs = [Image.open(f).convert("RGB") for f in files]
    diffs = [float(np.asarray(ImageChops.difference(a, b)).mean()) for a, b in zip(thumbs, thumbs[1:])]

    th = thumbs[0].height
    per = COLS * ROWS
    sheets = []
    for n in range(0, len(thumbs), per):
        sheet = Image.new("RGB", (COLS * THUMB_W, ROWS * th), (40, 40, 40))
        draw = ImageDraw.Draw(sheet)
        for k, im in enumerate(thumbs[n:n + per]):
            x, y = (k % COLS) * THUMB_W, (k // COLS) * th
            sheet.paste(im, (x, y))
            draw.rectangle((x, y, x + 78, y + 26), fill=(0, 0, 0))
            draw.text((x + 5, y + 2), f"{(n + k) / fps:5.1f}s", fill=(255, 230, 0), font=font)
        path = out_dir / f"sheet_{n // per + 1:02d}.jpg"
        sheet.save(path, quality=85)
        sheets.append((path, n / fps, min(n + per, len(thumbs)) / fps))

    frozen, start = [], None
    for i, d in enumerate(diffs + [99.0]):
        if d < FROZEN_DIFF and start is None:
            start = i
        elif d >= FROZEN_DIFF and start is not None:
            if (i - start) / fps >= FROZEN_MIN_S:
                frozen.append((start / fps, i / fps))
            start = None

    loud = _loudness(video)
    duration = len(thumbs) / fps
    shots = shot_lengths(_cuts(video), duration)
    lengths = [b - a for a, b in shots]
    failures: list[str] = []
    # a storyboard film is one continuous set: its limit is time without change (above), not time between cuts
    long_shots = [] if continuous else [(a, b) for a, b in shots if b - a > MAX_SHOT_S]
    failures += [f"shot {a:.1f}-{b:.1f} s lasts {b - a:.1f} s (limit {MAX_SHOT_S:g} s)" for a, b in long_shots]
    failures += [f"picture frozen {a:.1f}-{b:.1f} s" for a, b in frozen]
    lufs, peak = _ebur128(video) if loud else (None, None)
    no_voice = silent_draft(video)
    if not no_voice and lufs is not None and abs(lufs - TARGET_LUFS) > LUFS_TOLERANCE:
        failures.append(f"integrated loudness {lufs:.1f} LUFS (target {TARGET_LUFS:g} ± {LUFS_TOLERANCE:g})")
    if peak is not None and peak > MAX_TRUE_PEAK:
        failures.append(f"true peak {peak:.1f} dBTP (limit {MAX_TRUE_PEAK:g})")
    black, silent = _gaps(video, duration, bool(loud))
    failures += [f"black picture {a:.1f}-{b:.1f} s" for a, b in black]
    if not no_voice:
        failures += [f"silence {a:.1f}-{b:.1f} s" for a, b in silent]
    lines = [f"# Watch report: {video.name}", "",
             f"{len(thumbs) / fps:.1f} s, sampled at {fps:g} frames per second.", "", "## Contact sheets", ""]
    lines += [f"- {p.name}: {a:.1f}-{b:.1f} s" for p, a, b in sheets]
    lines += ["", "## Stretches where the picture does not change", ""]
    lines += [f"- {a:.1f}-{b:.1f} s ({b - a:.1f} s)" for a, b in frozen] or ["- none"]
    lines += ["", "## Cuts and shots", ""]
    lines.append(f"- {len(shots)} shots, mean {np.mean(lengths):.1f} s, longest {max(lengths):.1f} s "
                 f"(cuts at scene score > {CUT_SCENE:g}, or a lone spike > {SPIKE_SCENE:g}; punch-ins and overlays are not cuts)")
    lines += [f"- {a:5.1f}-{b:5.1f} s  {b - a:4.1f} s" for a, b in shots]
    lines += ["", "## Audio", ""]
    if loud:
        quiet = [i for i, v in enumerate(loud) if v < QUIET_DB]
        lines.append(f"- mean level {np.mean(loud):.1f} dBFS, loudest second {max(loud):.1f} dBFS")
        lines.append("- silent seconds: " + (", ".join(map(str, quiet)) if quiet else "none"))
        lines.append(f"- integrated {lufs:.1f} LUFS, true peak {peak:.1f} dBTP" if lufs is not None and peak is not None
                     else "- integrated loudness not measured")
    else:
        lines.append("- no audio track")
    if no_voice:
        lines.append("- silent draft (no voiceover, not normalized): loudness and silence checks skipped")
    rows = reaction_rows(video)
    if rows:   # measured by build_video at the timeline stage (chapters/<id>/output/reaction.json)
        lines += ["", "## Picture against voice (studio/reaction.py)", "", reaction.table(rows)]
        failures += [f"{cid}: {p}" for cid, m in rows.items() for p in reaction.problems(m)]
    lines += ["", "## Gate", ""]
    lines += [f"- FAIL: {f}" for f in failures] or ["- pass"]
    report = out_dir / "report.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report, failures


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video", type=Path, nargs="?", help="a video file; or name it with --episode")
    ap.add_argument("--episode", help="watch this episode's film (output/final_<format>[_draft].mp4)")
    ap.add_argument("--chapter", help="with --episode: watch one chapter's render instead of the film")
    ap.add_argument("--format", help="with --episode: the frame format (default: the episode's)")
    ap.add_argument("--draft", action="store_true", help="with --episode: the draft render")
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--continuous", action="store_true",
                    help="storyboard film (PLAN.md 4.4): no cut-to-cut limit; frozen picture is still a failure")
    args = ap.parse_args()
    if args.episode:
        import json
        from studio import config
        ep_dir = config.episode_dir(args.episode)
        fmt = args.format or json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))["meta"]["format"]
        tail = f"{fmt}{'_draft' if args.draft else ''}.mp4"
        args.video = (ep_dir / "chapters" / args.chapter / "output" / f"chapter_{tail}" if args.chapter
                      else ep_dir / "output" / f"final_{tail}")
    elif args.video is None or args.chapter:
        ap.error("give a video file, or --episode (and optionally --chapter)")
    if not args.video.is_file():
        sys.exit(f"no such file: {args.video}")
    rep, failures = watch(args.video, args.fps, continuous=args.continuous)
    print(rep.read_text())
    sys.exit(1 if failures else 0)
