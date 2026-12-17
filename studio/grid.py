"""A coordinate grid over a cast element, to read a mark's `point` off the picture instead of guessing it.

    python -m studio.grid --episode south_sea_1720 --chapter ch01_monument --cast scheme \\
        [--time 3.5] [--region 0.75,0.35,0.95,0.6] [--with-marks] --out grid.png

The box is drawn as Stage.tsx draws the element: the asset the timeline names (a print, cutout, or a frame of
footage at --time seconds into its source file), in the element's real proportions, inside its paper border.
`point` is a fraction of that whole box, border included, so the grid is too: read a value off the grid and
write it into storyboard.json as it is.

--with-marks draws the marks of the current storyboard.json on the element, sized as Stage.tsx sizes them at
the moment the timeline plays them (so compile the timeline after editing the storyboard). --region crops to a
part of the box with a finer grid. Lines every 0.05 (0.01 in a region), stronger every 0.10 (0.05).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from studio import config, storyboard

OUT_LONG = 2000          # px of the longer side of the written grid
MARGIN = 64              # px round the box for the axis labels
MARK_COLOUR = (40, 190, 255)
POINT_COLOUR = (255, 70, 70)


class GridError(Exception):
    pass


def _load(path: Path) -> dict:
    if not path.exists():
        raise GridError(f"{path} not found")
    return json.loads(path.read_text())


def element_width(timeline: dict, cid: str, ms: int) -> float:
    """The element's width on the table (px) at `ms`: its home, or where the last move before `ms` took it."""
    member = next(c for c in timeline["cast"] if c["id"] == cid)
    w = member["home"]["w"]
    for ev in sorted(timeline["events"], key=lambda e: e["at_ms"]):
        if ev["at_ms"] > ms:
            break
        if ev.get("on") == cid and ev["do"] == "move" and isinstance(ev.get("to"), dict) and "w" in ev["to"]:
            w = ev["to"]["w"]
    return w * timeline["width"]


def border_px(timeline: dict, kind: str) -> float:
    world = timeline["world"]
    if kind in ("print", "footage"):
        return world["print"]["border"]
    if kind == "cutout":
        return world["cutout"]["outline_px"]
    return 0


def picture(ep_dir: Path, member: dict, time_s: float | None) -> Image.Image:
    """The file Stage shows for the element; for footage, the frame `time_s` seconds into the source file."""
    if "src" not in member:
        raise GridError(f"cast '{member['id']}' ({member['kind']}) has no picture to put a grid on")
    src = ep_dir / member["src"]
    if not src.exists():
        raise GridError(f"{src} not found: run the assets stage first")
    if member["kind"] != "footage":
        return Image.open(src).convert("RGBA")
    if time_s is None:
        raise GridError(f"cast '{member['id']}' is footage: give --time, seconds into {src.name}")
    with tempfile.TemporaryDirectory() as tmp:
        frame = Path(tmp) / "frame.png"
        run = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{time_s}", "-i", str(src),
                              "-frames:v", "1", str(frame)], capture_output=True, text=True)
        if run.returncode or not frame.exists():
            raise GridError(f"no frame at {time_s}s in {src.name}: {run.stderr.strip()}")
        return Image.open(frame).convert("RGBA")


def box_image(pic: Image.Image, aspect: float, w_px: float, b_px: float, border_rgb: tuple | None,
              scale: float) -> Image.Image:
    """The element's box as Stage draws it at width `w_px`, scaled by `scale`: the picture fills the inside
    (object-fit: cover), `b_px` in from each edge; a print's or footage's paper border is `border_rgb`, a
    cutout's margin (its outline) is left clear."""
    inner_w = (w_px - 2 * b_px) * scale
    inner_h = inner_w * aspect
    b = b_px * scale
    W, H = round(inner_w + 2 * b), round(inner_h + 2 * b)
    # cover: scale the picture to fill inner_w x inner_h and crop the middle
    k = max(inner_w / pic.width, inner_h / pic.height)
    fitted = pic.resize((max(1, round(pic.width * k)), max(1, round(pic.height * k))), Image.LANCZOS)
    left, top = (fitted.width - round(inner_w)) // 2, (fitted.height - round(inner_h)) // 2
    fitted = fitted.crop((left, top, left + round(inner_w), top + round(inner_h)))
    box = Image.new("RGBA", (W, H), border_rgb + (255,) if border_rgb else (0, 0, 0, 0))
    box.alpha_composite(fitted, (round(b), round(b)))
    return box


def _hex(colour: str) -> tuple:
    c = colour.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _fmt(v: float, step: float) -> str:
    return f"{v:.2f}" if step >= 0.01 else f"{v:.3f}"


def draw_grid(box: Image.Image, region: tuple[float, float, float, float]) -> tuple[Image.Image, callable]:
    """Crop `box` to `region` (fractions), scale to OUT_LONG, and draw the grid with labels on all four edges.
    Returns the image and a function mapping a box fraction (u, v) to pixels on it."""
    x0, y0, x1, y1 = region
    crop = box.crop((round(x0 * box.width), round(y0 * box.height), round(x1 * box.width), round(y1 * box.height)))
    k = OUT_LONG / max(crop.width, crop.height)
    crop = crop.resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (crop.width + 2 * MARGIN, crop.height + 2 * MARGIN), (24, 24, 28, 255))
    out.alpha_composite(crop, (MARGIN, MARGIN))
    to_px = lambda u, v: (MARGIN + (u - x0) / (x1 - x0) * crop.width, MARGIN + (v - y0) / (y1 - y0) * crop.height)

    span = max(x1 - x0, y1 - y0)
    minor, major = (0.05, 0.10) if span > 0.5 else (0.01, 0.05) if span > 0.1 else (0.005, 0.01)
    lines = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    font = ImageFont.load_default(size=26)
    n0, n1 = int(min(x0, y0) / minor) - 1, int(max(x1, y1) / minor) + 2
    for i in range(n0, n1):
        v = round(i * minor, 4)
        strong = abs(v / major - round(v / major)) < 1e-6
        dark, light = ((0, 0, 0, 200), (255, 255, 255, 235)) if strong else ((0, 0, 0, 110), (255, 255, 255, 130))
        wd, wl = (5, 2) if strong else (3, 1)
        if x0 <= v <= x1:
            px, _ = to_px(v, y0)
            for colour, width in ((dark, wd), (light, wl)):
                d.line([(px, MARGIN), (px, MARGIN + crop.height)], fill=colour, width=width)
            if strong or span <= 0.5:
                for y in (MARGIN / 2, MARGIN + crop.height + MARGIN / 2):
                    d.text((px, y), _fmt(v, minor), font=font, fill="white", anchor="mm",
                           stroke_width=4, stroke_fill="black")
        if y0 <= v <= y1:
            _, py = to_px(x0, v)
            for colour, width in ((dark, wd), (light, wl)):
                d.line([(MARGIN, py), (MARGIN + crop.width, py)], fill=colour, width=width)
            if strong or span <= 0.5:
                for x in (MARGIN / 2, MARGIN + crop.width + MARGIN / 2):
                    d.text((x, py), _fmt(v, minor), font=font, fill="white", anchor="mm",
                           stroke_width=4, stroke_fill="black")
    out.alpha_composite(lines)
    return out, to_px


def mark_radius(w_px: float, h_px: float, camera_scale: float) -> float:
    """Stage.tsx Marks: r in element units."""
    return min(max(60.0, min(w_px, h_px) * 0.16), storyboard.MARK_R_MAX / camera_scale)


def planned_marks(sb: dict, timeline: dict, cid: str) -> list[dict]:
    """The storyboard's marks on `cid`, each with the camera scale at the time the timeline plays it."""
    marks = [a for beat in sb["beats"] for a in beat.get("actions", []) if a["do"] == "mark" and a.get("on") == cid]
    played = [e for e in timeline["events"] if e["do"] == "mark" and e.get("on") == cid]
    if len(marks) != len(played):
        raise GridError(f"storyboard has {len(marks)} marks on '{cid}', the timeline {len(played)}: "
                        f"compile the timeline first (build_video.py --stage timeline)")
    easing = timeline["world"]["motion"]["easing"]
    return [{**m, "at_ms": e["at_ms"], "scale": storyboard.camera_at(timeline["camera"], e["at_ms"], easing)[2]}
            for m, e in zip(marks, played)]


def draw_marks(img: Image.Image, to_px, marks: list[dict], w_px: float, h_px: float, region: tuple) -> None:
    """Each mark's shape (as Stage.tsx draws it) and a cross on its exact point, with the word it lands on."""
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=26)
    u_per_px, v_per_px = 1 / w_px, 1 / h_px
    for m in marks:
        u, v = m["point"]["x"], m["point"]["y"]
        r = mark_radius(w_px, h_px, m["scale"])
        ru, rv = r * u_per_px, r * v_per_px
        if m["shape"] == "underline":
            # the quadratic curve of Stage.tsx: from (-1.6r, 0) through control (0, 0.12r) to (1.6r, -0.05r)
            pts = [to_px(u - 1.6 * ru + 3.2 * ru * t, v + rv * (0.24 * t * (1 - t) - 0.05 * t * t))
                   for t in (i / 20 for i in range(21))]
            d.line(pts, fill=MARK_COLOUR, width=6)
        elif m["shape"] == "circle":
            a, b = to_px(u - ru, v - 0.8 * rv), to_px(u + ru, v + 0.8 * rv)
            d.ellipse([a, b], outline=MARK_COLOUR, width=6)
        elif m["shape"] == "cross":
            for s in (1, -1):
                d.line([to_px(u - ru, v - s * 0.6 * rv), to_px(u + ru, v + s * 0.6 * rv)], fill=MARK_COLOUR, width=6)
        else:  # arrow
            su = u - (-1 if u > 0.5 else 1) * 2.4 * ru
            d.line([to_px(su, v - 1.6 * rv), to_px(u, v)], fill=MARK_COLOUR, width=6)
        px, py = to_px(u, v)
        d.line([(px - 14, py), (px + 14, py)], fill=POINT_COLOUR, width=3)
        d.line([(px, py - 14), (px, py + 14)], fill=POINT_COLOUR, width=3)
        d.text((px + 18, py - 18), f"{m['at']} ({u:.3f}, {v:.3f})", font=font, fill=POINT_COLOUR, anchor="ls",
               stroke_width=4, stroke_fill="black")


def make_grid(ep_dir: Path, chapter: str, cid: str, out: Path, time_s: float | None = None,
              region: tuple = (0.0, 0.0, 1.0, 1.0), with_marks: bool = False) -> Path:
    ch_dir = ep_dir / "chapters" / chapter
    timeline = _load(ch_dir / "timeline.json")
    member = next((c for c in timeline["cast"] if c["id"] == cid), None)
    if member is None:
        raise GridError(f"no cast '{cid}' in {ch_dir / 'timeline.json'}")
    x0, y0, x1, y1 = region
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise GridError(f"region {region}: need 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
    marks = planned_marks(_load(ch_dir / "storyboard.json"), timeline, cid) if with_marks else []
    ms = marks[0]["at_ms"] if marks else round((time_s or 0) * 1000) if member["kind"] != "footage" else 0
    w_px = element_width(timeline, cid, ms)
    b_px = border_px(timeline, member["kind"])
    h_px = (w_px - 2 * b_px) * member["aspect"] + 2 * b_px
    scale = 2400 / w_px   # draw the box sharp before cropping
    box = box_image(picture(ep_dir, member, time_s), member["aspect"], w_px, b_px,
                    _hex(timeline["world"]["print"]["border_color"]) if member["kind"] in ("print", "footage") else None, scale)
    img, to_px = draw_grid(box, region)
    if marks:
        draw_marks(img, to_px, marks, w_px, h_px, region)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--episode", required=True)
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--cast", required=True, help="the cast id of the element")
    ap.add_argument("--time", type=float, help="footage: seconds into its source file")
    ap.add_argument("--region", help="x0,y0,x1,y1 in box fractions: crop with a finer grid")
    ap.add_argument("--with-marks", action="store_true", help="draw the storyboard's marks on the element")
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    try:
        region = tuple(float(v) for v in a.region.split(",")) if a.region else (0.0, 0.0, 1.0, 1.0)
        if len(region) != 4:
            raise GridError("--region takes four numbers: x0,y0,x1,y1")
        out = make_grid(config.EPISODES_DIR / a.episode, a.chapter, a.cast, a.out, a.time, region, a.with_marks)
    except (GridError, ValueError) as e:
        print(f"[grid] error: {e}", file=sys.stderr)
        return 1
    print(f"[grid] {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
