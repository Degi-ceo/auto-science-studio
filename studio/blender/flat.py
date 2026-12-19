"""Shots drawn in Python, not in Blender: the archive picture itself, full frame.

- print_move: a camera over a print or photograph, from one framing to the next on the words that name what it
  shows, with a slow drift in between and a little hand-held unsteadiness. Colour is kept (a watercolour stays a
  watercolour), only warmed and calmed by the world's `flat.grade`.
- telegram: the text of a real message (a claim quote, word for word) typed onto a paper tape that slides past
  the lens. Labelled as a reconstruction.
- black: nothing, for a beat of silence.

Every frame is a function of (shot, frame), so a still is the same picture as that frame of the clip.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from studio.blender import geom

TYPES = ("print_move", "telegram", "black")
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
           only: list[int] | None = None) -> None:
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
    if shot["type"] != "print_move":
        raise FlatError(f"'{shot['type']}' is not a flat shot type ({', '.join(TYPES)})")
    if picture is None or not keys:
        raise FlatError(f"shot '{shot['id']}': a print_move needs its picture and framings")
    pic = grade_print(Image.open(picture).convert("RGB"), spec["grade"])
    for f in todo:
        img = render_print_move(pic, keys, size, f / fps, seed, shot.get("drift", 0.05),
                                shot.get("hand", spec.get("hand", 0.004)))
        img.save(dest / f"{f:05d}.png", compress_level=1)
