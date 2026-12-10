"""Turn a rendered video into something a model can review: timestamped contact sheets,
a list of frozen stretches and a loudness curve.

    python -m studio.watch episodes/<slug>/output/final_short_draft.mp4 [--fps 2]

Writes <video dir>/watch/sheet_NN.jpg and report.md.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

COLS, ROWS, THUMB_W = 6, 3, 300
FROZEN_DIFF = 0.6     # mean pixel change (0-255) under which two samples count as identical
FROZEN_MIN_S = 2.5
QUIET_DB = -45.0


def _frames(video: Path, fps: float, tmp: Path) -> list[Path]:
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={THUMB_W}:-2",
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


def watch(video: Path, fps: float = 2.0) -> Path:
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
    lines = [f"# Watch report: {video.name}", "",
             f"{len(thumbs) / fps:.1f} s, sampled at {fps:g} frames per second.", "", "## Contact sheets", ""]
    lines += [f"- {p.name}: {a:.1f}-{b:.1f} s" for p, a, b in sheets]
    lines += ["", "## Stretches where the picture does not change", ""]
    lines += [f"- {a:.1f}-{b:.1f} s ({b - a:.1f} s)" for a, b in frozen] or ["- none"]
    lines += ["", "## Audio", ""]
    if loud:
        quiet = [i for i, v in enumerate(loud) if v < QUIET_DB]
        lines.append(f"- mean level {np.mean(loud):.1f} dBFS, loudest second {max(loud):.1f} dBFS")
        lines.append("- silent seconds: " + (", ".join(map(str, quiet)) if quiet else "none"))
    else:
        lines.append("- no audio track")
    report = out_dir / "report.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video", type=Path)
    ap.add_argument("--fps", type=float, default=2.0)
    args = ap.parse_args()
    if not args.video.is_file():
        sys.exit(f"no such file: {args.video}")
    rep = watch(args.video, args.fps)
    print(rep.read_text())
