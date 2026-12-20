"""Shots drawn in Python, not in Blender: the archive picture itself, full frame.

- print_move: a camera over a print or photograph, from one framing to the next on the words that name what it
  shows, with a slow drift in between and a little hand-held unsteadiness. Colour is kept (a watercolour stays a
  watercolour), only warmed and calmed by the world's `flat.grade`.
- telegram: the text of a real message (a claim quote, word for word) typed onto a paper tape that slides past
  the lens. Labelled as a reconstruction.
- black: nothing, for a beat of silence.
- footage: a stretch of a real archive film (a newsreel), full frame: cut from the cast film at `in_s`, played at
  `speed`, filling the frame (cropped around `focus_y`) or pillarboxed, with an optional slow push. Every shot is
  levelled to the same black and white points and turned grey, so films from different reels cut together.

Every frame is a function of (shot, frame), so a still is the same picture as that frame of the clip.
"""
from __future__ import annotations

import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from studio.blender import geom

TYPES = ("print_move", "telegram", "black", "footage", "profile")
MOVE_S = 1.1            # a reframe on a word takes this long
TAPE_CPS = 11.0         # letters per second on the tape


class FlatError(Exception):
    pass


def frame_h(rect: dict, img_w: int, img_h: int, aspect: float) -> float:
    """Height of a framing (as a fraction of the picture height) for its width and the film's aspect."""
    return rect["w"] * img_w / aspect / img_h


def rect_problems(rects: list[dict], img_w: int, img_h: int, aspect: float) -> list[str]:
    out = []
    for i, r in enumerate(rects):
        h = frame_h(r, img_w, img_h, aspect)
        if r["x"] < 0 or r["y"] < 0 or r["x"] + r["w"] > 1.0001 or r["y"] + h > 1.0001:
            out.append(f"framing {i} (x {r['x']}, y {r['y']}, w {r['w']}) runs off the picture "
                       f"(its height is {h:.3f} of the picture)")
    return out


def shake(t: float, seed: int, amount: float) -> tuple[float, float, float]:
    """Hand-held unsteadiness: a few slow sines with seeded phases (x, y as a fraction of the frame, degrees)."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * math.pi, 9)
    fx = (0.31, 0.53, 0.97)
    sx = sum(math.sin(2 * math.pi * f * t + p) / (k + 1) for k, (f, p) in enumerate(zip(fx, ph[:3])))
    sy = sum(math.sin(2 * math.pi * f * 1.13 * t + p) / (k + 1) for k, (f, p) in enumerate(zip(fx, ph[3:6])))
    sr = sum(math.sin(2 * math.pi * f * 0.7 * t + p) / (k + 1) for k, (f, p) in enumerate(zip(fx, ph[6:])))
    return amount * sx / 1.8, amount * sy / 1.8, amount * 40 * sr / 1.8


def framing_at(t: float, keys: list[tuple[float, dict]], W: int, H: int, aspect: float, drift: float,
               move_s: float = MOVE_S) -> tuple[float, float, float]:
    """Centre x, centre y (fractions of the picture) and width (fraction) of the framing t seconds into the shot.
    keys: [(time, {x, y, w})] with x, y the framing's top left, the first key at 0. A reframe eases over move_s;
    while a framing holds, it closes in by `drift` of its width every 4 s, round its centre."""
    def centre(r):
        return r["x"] + r["w"] / 2, r["y"] + frame_h(r, W, H, aspect) / 2, r["w"]
    cx, cy, cw = centre(keys[0][1])
    since = t
    for at, r in keys[1:]:
        if t < at:
            break
        k = geom.smooth((t - at) / move_s)
        nx, ny, nw = centre(r)
        cx, cy, cw = cx + (nx - cx) * k, cy + (ny - cy) * k, cw + (nw - cw) * k
        since = t - at
    return cx, cy, cw * (1 - drift * since / 4.0)


def grade_print(img: Image.Image, spec: dict) -> Image.Image:
    """A watercolour or photograph kept in colour: a little less saturation, a little warmth, blacks lifted."""
    img = ImageEnhance.Color(img).enhance(spec.get("saturation", 0.85))
    a = np.asarray(img, dtype=np.float32) / 255
    warm = np.array(spec.get("warm", [1.03, 1.0, 0.94]), np.float32)
    lift = spec.get("lift", 0.04)
    a = np.clip(lift + (1 - lift) * a * warm, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


def render_print_move(picture: Image.Image, keys: list[tuple[float, dict]], size: tuple[int, int], t: float,
                      seed: int, drift: float, hand: float) -> Image.Image:
    W, H = picture.size
    w, h = size
    fx, fy, fwf = framing_at(t, keys, W, H, w / h, drift)
    fw = fwf * W
    fh = fw * h / w
    sx, sy, rot = shake(t, seed, hand)
    cx = min(max(fx * W + sx * fw, fw / 2), W - fw / 2)
    cy = min(max(fy * H + sy * fh, fh / 2), H - fh / 2)
    a = math.radians(rot)
    s = fw / w
    ca, sa = math.cos(a) * s, math.sin(a) * s
    # output (u, v) -> input: centre + R * S * (u - w/2, v - h/2)
    coeffs = (ca, -sa, cx - ca * w / 2 + sa * h / 2, sa, ca, cy - sa * w / 2 - ca * h / 2)
    return picture.transform(size, Image.AFFINE, coeffs, resample=Image.BICUBIC)


def _rgb(hex_or_name: str) -> np.ndarray:
    return np.asarray(Image.new("RGB", (1, 1), hex_or_name), np.float32)[0, 0]


class Tape:
    """A paper tape across the frame. The paper (fibres, uneven edges, lamp falloff) is made once per shot;
    each frame prints the first n letters, the newest a little right of centre, so the tape slides left as
    it is typed. Each letter sits and inks a little differently, like a real printer."""

    def __init__(self, text: str, size: tuple[int, int], spec: dict, font_path: str, seed: int):
        w, h = size
        self.text, self.size = text, size
        k = h / 1080
        self.fsize = int(86 * k)
        self.font = ImageFont.truetype(font_path, self.fsize)
        self.adv = self.font.getlength("M") * 1.02
        self.tape_h = int(self.fsize * 1.9)
        self.y0 = int(h * 0.46 - self.tape_h / 2)
        self.head_x = w * 0.62
        rng = np.random.default_rng(seed)
        n = len(text)
        self.jit = rng.normal(0, 0.035 * self.fsize, n)
        self.ink = rng.uniform(0.72, 1.0, n)
        self.margin = int(w / self.adv) + 2
        pw = int(self.adv * (n + 2 * self.margin))
        desk, paper, self.ink_rgb = _rgb(spec["desk"]), _rgb(spec["paper"]), _rgb(spec["ink"])
        self.paper_rgb = paper
        fib = rng.normal(0, 6, (self.tape_h, pw))
        fib = (fib + np.roll(fib, 1, 1) + np.roll(fib, 2, 1)) / 3
        arr = np.clip(paper + fib[..., None], 0, 255)
        top = (np.abs(np.cumsum(rng.normal(0, 0.5, pw))) % 4).astype(int)
        bot = (np.abs(np.cumsum(rng.normal(0, 0.5, pw))) % 4).astype(int)
        yy = np.arange(self.tape_h)[:, None]
        cut = (yy < top[None, :]) | (yy >= self.tape_h - bot[None, :])
        arr[cut] = desk
        self.paper = Image.fromarray(arr.astype(np.uint8))
        self.desk = Image.new("RGB", size, spec["desk"])
        yy = np.arange(h)[:, None]
        self.lamp = (0.55 + 0.45 * np.exp(-((yy - h * 0.46) / (h * 0.42)) ** 2))[..., None].astype(np.float32)

    def frame(self, shown: int) -> Image.Image:
        paper = self.paper.copy()
        d = ImageDraw.Draw(paper)
        for i, ch in enumerate(self.text[:shown]):
            col = tuple(int(p + (q - p) * self.ink[i]) for p, q in zip(self.paper_rgb, self.ink_rgb))
            d.text((self.adv * (self.margin + i), self.tape_h / 2 - self.fsize * 0.62 + self.jit[i]), ch,
                   font=self.font, fill=col)
        img = self.desk.copy()
        img.paste(paper, (int(self.head_x - self.adv * (self.margin + max(shown, 0))), self.y0))
        arr = np.asarray(img, np.float32) * self.lamp
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def letters_shown(t: float, n: int, start_s: float = 0.25, cps: float = TAPE_CPS) -> int:
    return int(max(0, min(n, (t - start_s) * cps)))


def render(shot: dict, frames: int, fps: int, size: tuple[int, int], world: dict, dest: Path,
           picture: Path | None = None, keys: list[tuple[float, dict]] | None = None,
           only: list[int] | None = None, clip_ms: int = 0) -> None:
    """Writes frames NNNNN.png into dest, like the Blender builder does."""
    dest.mkdir(parents=True, exist_ok=True)
    spec = world["flat"]
    seed = sum(map(ord, shot["id"]))
    todo = only if only is not None else list(range(frames))
    if shot["type"] == "black":
        img = Image.new("RGB", size, (0, 0, 0))
        for f in todo:
            img.save(dest / f"{f:05d}.png")
        return
    if shot["type"] == "telegram":
        text = shot["text"].upper()
        tape = Tape(text, size, spec, world["type"]["mono_font"], seed)
        for f in todo:
            tape.frame(letters_shown(f / fps, len(text), cps=shot.get("cps", TAPE_CPS))).save(
                dest / f"{f:05d}.png", compress_level=1)
        return
    if shot["type"] == "footage":
        if picture is None:
            raise FlatError(f"shot '{shot['id']}': a footage shot needs its film")
        render_footage(shot, frames, fps, size, picture, clip_ms, dest, todo, spec.get("tint"))
        return
    if shot["type"] == "profile":
        prof = Profile(size, spec["profile"], shot["show"])
        for f in todo:
            prof.frame(f / max(1, frames - 1)).save(dest / f"{f:05d}.png", compress_level=1)
        return
    if shot["type"] != "print_move":
        raise FlatError(f"'{shot['type']}' is not a flat shot type ({', '.join(TYPES)})")
    if picture is None or not keys:
        raise FlatError(f"shot '{shot['id']}': a print_move needs its picture and framings")
    pic = grade_print(Image.open(picture).convert("RGB"), spec["grade"])
    for f in todo:
        img = render_print_move(pic, keys, size, f / fps, seed, shot.get("drift", 0.05),
                                shot.get("hand", spec.get("hand", 0.004)))
        img.save(dest / f"{f:05d}.png", compress_level=1)


# --- footage ----------------------------------------------------------------------------------------

FOOTAGE_TAIL_S = 0.05   # a shot must end this far before the end of its film


def footage_problems(shot: dict, frames: int, fps: int, clip_ms: int) -> list[str]:
    """The stretch a footage shot plays must lie inside its film."""
    need = shot["in_s"] + frames / fps * shot.get("speed", 1.0)
    if clip_ms <= 0:
        return [f"shot '{shot['id']}': its film has no known length"]
    if need > clip_ms / 1000 - FOOTAGE_TAIL_S:
        return [f"shot '{shot['id']}': plays the film up to {need:.2f}s, but the film is {clip_ms / 1000:.2f}s long "
                f"(start earlier than in_s {shot['in_s']}, or cut sooner)"]
    return []


def fit_frame(img: Image.Image, size: tuple[int, int], frame: str, focus_x: float, focus_y: float,
              zoom: float) -> Image.Image:
    """The film frame in a size frame: `fill` crops it to the frame around the focus, `pillar` keeps its whole
    height (black at the sides); `zoom` (>= 1) pushes in around the focus."""
    W, H = size
    iw, ih = img.size
    scale = (max(W / iw, H / ih) if frame == "fill" else H / ih) * zoom
    cw, ch = W / scale, H / scale                      # the part of the film that is on screen
    x0 = focus_x * iw - cw / 2
    y0 = focus_y * ih - ch / 2
    x0 = min(max(x0, 0.0), iw - cw) if cw <= iw else (iw - cw) / 2
    y0 = min(max(y0, 0.0), ih - ch) if ch <= ih else (ih - ch) / 2
    return img.transform(size, Image.AFFINE, (1 / scale, 0, x0, 0, 1 / scale, y0), resample=Image.BICUBIC,
                         fillcolor=(0, 0, 0))


LEVEL_MAX_LO, LEVEL_MIN_HI = 0.3, 0.7   # a shot is never stretched more than this (a white sky stays a sky)


def tint(img: Image.Image, shadow: str, highlight: str) -> Image.Image:
    """A grey picture printed on warm stock: black becomes `shadow`, white `highlight`, the greys between."""
    g = np.asarray(img.convert("L"), np.float32)[..., None] / 255
    lo, hi = _rgb(shadow), _rgb(highlight)
    return Image.fromarray(np.clip(lo + (hi - lo) * g + 0.5, 0, 255).astype(np.uint8))


# --- profile: the airship drawn side-on (LZ 129: 245 m long, 41.2 m across, 15 ring frames, 16 gas cells) ---
HULL_RATIO = 41.2 / 245
CELLS = 16
FLUTTER_X = 0.80          # "the fabric ahead of the upper fin"


def hull_r(x: float) -> float:
    """Half-height of the hull at x (0 bow .. 1 stern), as a share of the largest."""
    if x <= 0 or x >= 1:
        return 0.0
    if x < 0.36:
        return math.sqrt(max(0.0, 1 - ((0.36 - x) / 0.36) ** 2))
    return max(0.0, 1 - ((x - 0.36) / 0.64) ** 2.1)


class Profile:
    """Ink on paper: the outline draws itself, the ring frames come in, then either the 16 hydrogen cells
    fill red bow to stern ('cells') or a red ring marks where the fabric was seen to flutter ('fin')."""
    SS = 2

    def __init__(self, size: tuple[int, int], spec: dict, show: str):
        if show not in ("cells", "fin"):
            raise FlatError(f"a profile shows 'cells' or 'fin', not '{show}'")
        self.size, self.spec, self.show = size, spec, show
        W, H = size[0] * self.SS, size[1] * self.SS
        self.W, self.H = W, H
        self.L = 0.84 * W
        self.R = self.L * HULL_RATIO / 2
        self.x0, self.cy = (W - self.L) / 2, H * 0.47
        self.lw = max(1, int(spec["line_w"] * W))
        try:
            self.small = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", max(8, int(H * 0.022)))
        except OSError:
            self.small = ImageFont.load_default()

    def pt(self, x: float, side: float) -> tuple[float, float]:
        return self.x0 + x * self.L, self.cy - side * self.R * hull_r(x)

    def outline(self, share: float) -> list[tuple[float, float]]:
        xs = [i / 400 for i in range(401)]
        loop = [self.pt(x, 1) for x in xs] + [self.pt(x, -1) for x in reversed(xs)]
        return loop[: max(2, int(len(loop) * share))]

    def fin(self, side: float) -> list[tuple[float, float]]:
        top = lambda x: self.pt(x, side)[1]  # noqa: E731
        h = side * 0.62 * self.R
        return [(self.x0 + 0.83 * self.L, top(0.83)), (self.x0 + 0.925 * self.L, top(0.95) - h),
                (self.x0 + 0.985 * self.L, top(0.95) - h), (self.x0 + 0.985 * self.L, top(0.985))]

    def frame(self, t: float) -> Image.Image:
        sp = self.spec
        ink, faint, red = tuple(_rgb(sp["ink"]).astype(int)), tuple(_rgb(sp["faint"]).astype(int)), _rgb(sp["cell"])
        img = Image.new("RGB", (self.W, self.H), tuple(_rgb(sp["paper"]).astype(int)))
        d = ImageDraw.Draw(img, "RGBA")
        ramp = lambda a, b: min(1.0, max(0.0, (t - a) / (b - a)))  # noqa: E731
        bounds = [0.04 + i * (0.955 - 0.04) / CELLS for i in range(CELLS + 1)]
        # the cells: red ('cells', bow to stern) or a faint outline ('fin')
        for i in range(CELLS):
            a, b = bounds[i], bounds[i + 1]
            xs = [a + (b - a) * k / 12 for k in range(13)]
            poly = [self.pt(x, 0.86) for x in xs[1:-1]] + [self.pt(x, -0.86) for x in reversed(xs[1:-1])]
            if self.show == "cells":
                k = ramp(0.42 + 0.025 * i, 0.5 + 0.025 * i)
                if k > 0:
                    d.polygon(poly, fill=(*red.astype(int), int(255 * sp["cell_alpha"] * k)))
            elif ramp(0.25, 0.45) > 0:
                d.line(poly + poly[:1], fill=(*faint, int(255 * ramp(0.25, 0.45))), width=max(1, self.lw // 2))
        # ring frames
        rk = ramp(0.22, 0.42)
        if rk > 0:
            for x in bounds[1:-1]:
                d.line([self.pt(x, 1), self.pt(x, -1)], fill=(*ink, int(200 * rk)), width=max(1, self.lw // 2))
        # outline, fins, control car, engine cars
        d.line(self.outline(ramp(0.0, 0.3)), fill=ink, width=self.lw, joint="curve")
        fk = ramp(0.28, 0.4)
        if fk > 0:
            for side in (1, -1):
                d.line(self.fin(side), fill=(*ink, int(255 * fk)), width=self.lw)
            cx, cy = self.pt(0.12, -1)
            d.rounded_rectangle([cx - 0.018 * self.L, cy - 2, cx + 0.018 * self.L, cy + 0.16 * self.R],
                                radius=self.lw * 2, outline=(*ink, int(255 * fk)), width=self.lw)
            for x in (0.53, 0.67):
                px, py = self.pt(x, -0.55)
                d.line([(px, py), (px, py + 0.55 * self.R)], fill=(*ink, int(255 * fk)), width=max(1, self.lw // 2))
                d.ellipse([px - 0.016 * self.L, py + 0.45 * self.R, px + 0.016 * self.L, py + 0.75 * self.R],
                          outline=(*ink, int(255 * fk)), width=self.lw)
        # the place the fabric fluttered: a red ring that settles
        if self.show == "fin":
            k = ramp(0.45, 0.6)
            if k > 0:
                mx, my = self.pt(FLUTTER_X, 1)
                r = self.R * (0.75 - 0.3 * k)
                d.ellipse([mx - r, my - r, mx + r, my + r], outline=(*red.astype(int), int(255 * k)), width=self.lw * 2)
                d.ellipse([mx - self.lw * 2.5, my - self.lw * 2.5, mx + self.lw * 2.5, my + self.lw * 2.5],
                          fill=(*red.astype(int), int(255 * k)))
        label = "SCHEMATIC"
        tw = d.textlength(label, font=self.small)
        d.text((self.W * 0.955 - tw, self.H * 0.9), label, font=self.small, fill=(*faint, 255))
        # a slow push towards what the shot is about
        z = 1 + 0.06 * t
        fx = (self.x0 + FLUTTER_X * self.L) / self.W if self.show == "fin" else 0.5
        cw, ch = self.W / z, self.H / z
        left = min(max(0, fx * self.W - cw / 2), self.W - cw)
        top = (self.H - ch) * 0.45
        return img.resize(self.size, Image.LANCZOS, box=(left, top, left + cw, top + ch))


def levels_of(*imgs: Image.Image) -> tuple[float, float]:
    """Black and white points (0..1) of a stretch of film: the 1st and 99.5th percentile of the brightness of
    the frames given, held to at most LEVEL_MAX_LO / at least LEVEL_MIN_HI."""
    a = np.concatenate([np.asarray(i.convert("L"), dtype=np.float32).ravel() / 255 for i in imgs])
    lo, hi = np.percentile(a, [1.0, 99.5])
    return float(min(lo, LEVEL_MAX_LO)), float(max(hi, LEVEL_MIN_HI))


def level(img: Image.Image, lo: float, hi: float, black: float = 0.02, white: float = 0.96) -> Image.Image:
    a = np.asarray(img.convert("L"), dtype=np.float32) / 255
    a = np.clip((a - lo) / (hi - lo), 0, 1) * (white - black) + black
    g = (a * 255).astype(np.uint8)
    return Image.fromarray(np.stack([g, g, g], axis=-1))


def extract(picture: Path, in_s: float, speed: float, frames: int, fps: int, dest: Path) -> list[Path]:
    """`frames` frames of the film from in_s, at `speed`, on the output frame grid."""
    dur = frames / fps * speed + 0.25
    # -t before -i: it limits the film read, not the (slowed) output
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{in_s:.3f}", "-t", f"{dur:.3f}", "-i", str(picture),
                    "-vf", f"setpts=PTS/{speed},fps={fps}", "-frames:v", str(frames), "-start_number", "0",
                    str(dest / "%05d.png")], check=True)
    out = sorted(dest.glob("*.png"))
    if len(out) < frames:
        raise FlatError(f"{picture.name}: got {len(out)} of {frames} frames from {in_s:.2f}s on")
    return out


CUT_SCORE = 0.3   # ffmpeg scene score that counts as a cut in an archive film (as in studio.watch)
SOFT_CUT = 0.24   # ...or this much over three frames in a row: a short dissolve, spread over its frames
SOFT_FRAME = 0.06  # a frame of a dissolve moves at least this much (film grain alone stays near 0.02)


def film_span(shot: dict, frames: int, fps: int) -> tuple[float, float]:
    """The stretch of the film a footage shot plays: (in_s, out_s) in film seconds."""
    return shot["in_s"], shot["in_s"] + frames / fps * shot.get("speed", 1.0)


def cuts_in(scores: list[tuple[float, float]]) -> list[float]:
    """Times of cuts and short dissolves in a list of (time, scene score), one per frame."""
    out = []
    for i, (t, s) in enumerate(scores):
        run = scores[i:i + 3]
        soft = len(run) == 3 and all(v >= SOFT_FRAME for _, v in run) and sum(v for _, v in run) >= SOFT_CUT
        if (s > CUT_SCORE or soft) and (not out or t - out[-1] > 0.2):
            out.append(t)
    return out


def film_cuts(picture: Path, start: float, end: float) -> list[float]:
    """Hard cuts and short dissolves in the film between start and end (film seconds)."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(picture),
                          "-vf", "select='gte(scene,0)',metadata=print:key=lavfi.scene_score", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    scores = [(float(t), float(s)) for t, s in re.findall(r"pts_time:([0-9.]+)\s.*?lavfi\.scene_score=([0-9.]+)", log, re.S)]
    # the first frame of the stretch has no previous frame to compare with
    return [round(start + t, 2) for t in cuts_in([x for x in scores if x[0] > 0.05])]


def render_footage(shot: dict, frames: int, fps: int, size: tuple[int, int], picture: Path, clip_ms: int,
                   dest: Path, todo: list[int], tint_spec: dict | None = None) -> None:
    bad = footage_problems(shot, frames, fps, clip_ms)
    if bad:
        raise FlatError("; ".join(bad))
    speed = shot.get("speed", 1.0)
    push = shot.get("push", 1.0)
    tmp = Path(tempfile.mkdtemp(prefix="footage_"))
    try:
        src = extract(picture, shot["in_s"], speed, frames, fps, tmp)
        # one set of levels for the whole shot (from five frames across it), so the picture does not pump
        lo, hi = levels_of(*(Image.open(src[min(frames - 1, k * frames // 4)]) for k in range(5)))
        for f in todo:
            z = 1.0 + (push - 1.0) * (f / max(1, frames - 1))
            img = fit_frame(Image.open(src[f]).convert("RGB"), size, shot.get("frame", "fill"),
                            shot.get("focus_x", 0.5), shot.get("focus_y", 0.5), z)
            out = level(img, lo, hi)
            if tint_spec:
                out = tint(out, tint_spec["shadow"], tint_spec["highlight"])
            out.save(dest / f"{f:05d}.png", compress_level=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
