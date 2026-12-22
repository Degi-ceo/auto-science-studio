"""An archive print split into planes at different depths, for a parallax shot (`parallax_scene`).

Works on any engraving, lithograph or painting, on the CPU, with no paid service and no new model:

1. noir grade: most of the colour taken out, shadows pushed to the world's near-black, a pool of light
   around the point of interest;
2. depth bands: an old print is a stage set seen from the front, far at the top and near at the bottom.
   The cuts between bands are minimum-energy seams (dynamic programming over the image gradient): they run
   along the quietest strip of the band (the sky above a skyline, flat water), never through a house or a
   face, so the sliding of the planes does not tear a drawn object;
3. the subject: u2net (Apache-2.0, the project's background-removal model) finds the main shape inside an
   optional box; it becomes the nearest plane;
4. holes: where a nearer plane will slide away, a farther plane needs picture. It is filled by
   normalised convolution from the surrounding paper (push-pull), and each plane's alpha reaches a little
   past its lower seam.

Every layer is an RGBA PNG the size of the (shrunk) print, so all planes share image coordinates.
"""
from __future__ import annotations

import hashlib
import io
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

MAX_W = 2000            # layers are textures: more than this is wasted on a 1080p frame
SEAM_W = 480            # the seam search runs at this width
FILL_W = 400            # the hole fill runs at this size
DEFAULT_SPLITS = {2: [0.62], 3: [0.5, 0.74], 4: [0.42, 0.6, 0.78]}
SUBJECT_AREA = (0.015, 0.4)   # a subject mask outside this share of the print is not a subject


VERSION = 3             # bump when the split changes: cached layers of an older split are not reused


class LayerError(Exception):
    pass


@dataclass
class Layer:
    path: str
    kind: str           # "band" or "subject"
    order: int          # 0 = farthest
    top: float          # band: mean seam height above it (0..1 of the print height)
    bottom: float


# --- grade ------------------------------------------------------------------------------------------

def _rgb(hex_color: str) -> np.ndarray:
    h = hex_color.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def noir(img: Image.Image, spec: dict, focus: tuple[float, float] | None = None) -> Image.Image:
    """Desaturate, map the tones between the world's shadow and highlight colours, darken away from `focus`
    (x, y in 0..1) so the print reads as lit by one lamp."""
    a = np.asarray(img.convert("RGB"), np.float32) / 255
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    keep = 1 - spec.get("desaturate", 0.75)
    lo, hi = np.percentile(lum, 2), np.percentile(lum, 98)
    if hi - lo < 0.05:              # a flat picture: no contrast to stretch
        lo, hi = 0.0, 1.0
    t = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1) ** spec.get("gamma", 1.25)
    # the colours come from the world (worlds/<id>.json parallax.grade); plain black and white without one
    lo_c = _rgb(spec["shadow"]) if "shadow" in spec else np.zeros(3, np.float32)
    hi_c = _rgb(spec["highlight"]) if "highlight" in spec else np.ones(3, np.float32)
    tone = lo_c + t[..., None] * (hi_c - lo_c)
    out = tone * (1 - keep) + (a * t[..., None] / np.maximum(lum, 1e-3)[..., None]).clip(0, 1) * keep
    if focus is not None:
        h, w = lum.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx / w - focus[0]) * (w / h), yy / h - focus[1])
        pool = spec.get("pool", 0.55)
        out *= (1 - spec.get("pool_dark", 0.55) * np.clip((d - 0.15) / pool, 0, 1) ** 1.5)[..., None]
    return Image.fromarray((out.clip(0, 1) * 255).astype(np.uint8))


# --- seams ------------------------------------------------------------------------------------------

def energy(gray: np.ndarray) -> np.ndarray:
    g = ndimage.gaussian_filter(gray, 1.0)
    e = np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1))
    return ndimage.gaussian_filter(e, 2.0)


def seam(e: np.ndarray, target: float, window: float = 0.12, pull: float = 0.15, follow: str = "calm") -> np.ndarray:
    """Row of the cheapest left-to-right path near `target` (0..1 of the height), one row per column.
    Each step moves at most one row; `pull` keeps it near the target in flat regions.
    follow="calm": the path avoids drawn lines (a cut through continuous ground or water);
    follow="edge": the path rides the strongest line (a skyline: where the real depth step is)."""
    h, w = e.shape
    lo, hi = max(1, int((target - window) * h)), min(h - 2, int((target + window) * h))
    rows = np.arange(lo, hi + 1)
    scale = float(np.percentile(e, 75)) + 1e-6
    band = e[lo:hi + 1] / scale
    base = band if follow == "calm" else 1 / (band + 0.15)
    local = base + pull * ((rows - target * h) / (window * h))[:, None] ** 2
    cost = local[:, 0].copy()
    back = np.zeros(local.shape, np.int8)
    for x in range(1, w):
        up = np.r_[np.inf, cost[:-1]]
        down = np.r_[cost[1:], np.inf]
        stack = np.stack([up, cost, down])
        k = np.argmin(stack, axis=0)
        cost = stack[k, np.arange(len(cost))] + local[:, x]
        back[:, x] = k - 1
    path = np.zeros(w, int)
    path[-1] = int(np.argmin(cost))
    for x in range(w - 1, 0, -1):
        path[x - 1] = path[x] + back[path[x], x]
    return (rows[0] + path).astype(np.float32) / h


def band_masks(seams: list[np.ndarray], size: tuple[int, int], feather: float) -> list[np.ndarray]:
    """Soft masks, far (top) to near (bottom), from seams sampled at the search width."""
    w, h = size
    xs = np.linspace(0, len(seams[0]) - 1, w) if seams else None
    ys = np.arange(h, dtype=np.float32)[:, None] / h
    cuts = [np.interp(xs, np.arange(len(s)), s)[None, :] for s in seams]
    edges = [None] + cuts + [None]
    out = []
    for k in range(len(edges) - 1):
        m = np.ones((h, w), np.float32)
        if edges[k] is not None:
            m *= np.clip((ys - edges[k]) / feather + 0.5, 0, 1)
        if edges[k + 1] is not None:
            m *= np.clip((edges[k + 1] - ys) / feather + 0.5, 0, 1)
        out.append(m)
    return out


def reach_down(mask: np.ndarray, px: int, step: int = 4) -> np.ndarray:
    """The mask stretched `px` rows downwards: picture under the nearer plane, shown when it slides."""
    out = mask.copy()
    for s in range(step, px + 1, step):
        out[s:] = np.maximum(out[s:], mask[:-s])
    return out


# --- fill -------------------------------------------------------------------------------------------

def fill(rgb: np.ndarray, known: np.ndarray) -> np.ndarray:
    """Holes (known < 0.5) filled from the surrounding picture by normalised convolution, coarse to fine."""
    k = (known >= 0.5).astype(np.float32)
    if k.all():
        return rgb
    if not k.any():
        raise LayerError("nothing left to fill a hole from")
    out = rgb.copy()
    hole = k < 0.5
    h, w = k.shape
    f = max(1, round(max(h, w) / FILL_W))          # the fill is smooth: work small, scale up
    hs, ws = max(1, h // f), max(1, w // f)
    ks = np.asarray(Image.fromarray(k).resize((ws, hs), Image.BILINEAR))
    rs = np.stack([np.asarray(Image.fromarray(rgb[..., c] * k).resize((ws, hs), Image.BILINEAR)) for c in range(3)], -1)
    filled = np.broadcast_to((rgb * k[..., None]).sum((0, 1)) / k.sum(), (hs, ws, 3)).copy()
    sig = max(hs, ws) / 4
    while sig >= 0.75:
        wsum = ndimage.gaussian_filter(ks, sig)
        est = np.stack([ndimage.gaussian_filter(rs[..., c], sig) for c in range(3)], -1) / np.maximum(wsum, 1e-6)[..., None]
        filled = np.where((wsum > 0.02)[..., None], est, filled)
        sig /= 2
    big = np.stack([np.asarray(Image.fromarray(filled[..., c].astype(np.float32)).resize((w, h), Image.BILINEAR))
                    for c in range(3)], -1)
    out[hole] = big[hole]
    return out


# --- subject ----------------------------------------------------------------------------------------

def subject_mask(img: Image.Image, box: dict | None) -> np.ndarray:
    """u2net on the print (or on the box of it), largest shape only; 0..1 float, the print's size."""
    from rembg import new_session, remove

    from studio.assets import largest_shape

    w, h = img.size
    x0, y0, x1, y1 = 0, 0, w, h
    if box:
        x0, y0 = int(box["x"] * w), int(box["y"] * h)
        x1, y1 = int((box["x"] + box["w"]) * w), int((box["y"] + box["h"]) * h)
    crop = img.crop((x0, y0, x1, y1))
    buf = io.BytesIO()
    crop.save(buf, "PNG")
    # u2net is Apache-2.0. Do not switch to rembg's default (BRIA RMBG), which is non-commercial.
    fg = Image.open(io.BytesIO(remove(buf.getvalue(), session=new_session("u2net"), only_mask=True))).convert("L")
    a = np.asarray(fg, np.uint8)
    a = np.where(a < 96, 0, a)
    a = largest_shape(a)
    full = np.zeros((h, w), np.float32)
    full[y0:y1, x0:x1] = a.astype(np.float32) / 255
    return full


# --- the whole split --------------------------------------------------------------------------------

def spec_key(src: Path, spec: dict) -> str:
    h = hashlib.sha1(src.read_bytes())
    h.update(json.dumps({**spec, "_v": VERSION}, sort_keys=True).encode())
    return h.hexdigest()[:12]


def split(src: Path, dest: Path, spec: dict, grade: dict) -> dict:
    """Write the layers of `src` into `dest` (cached by content and spec). Returns
    {"size": [w, h], "layers": [Layer...], "seams": [[...]], "subject": {"area": a} | None, "notes": [...]}.

    spec: bands (2-4, default 3), splits (seam targets, 0..1 of the height), subject ("auto", "none" or
    "required"), subject_box ({x, y, w, h}), focus ({x, y}: centre of the light pool), reveal (how far a
    plane's alpha reaches past its seam, 0..1 of the height)."""
    key = spec_key(src, {**spec, "grade": grade})
    index = dest / f"layers_{key}.json"
    if index.exists():
        data = json.loads(index.read_text(encoding="utf-8"))
        if all(Path(l["path"]).exists() for l in data["layers"]):
            data["layers"] = [Layer(**l) for l in data["layers"]]
            return data
    dest.mkdir(parents=True, exist_ok=True)
    img = Image.open(src).convert("RGB")
    if img.width > MAX_W:
        img = img.resize((MAX_W, round(img.height * MAX_W / img.width)), Image.LANCZOS)
    w, h = img.size
    bands = spec.get("bands", 3)
    splits = spec.get("splits") or DEFAULT_SPLITS[bands]
    if len(splits) != bands - 1 or splits != sorted(splits):
        raise LayerError(f"{bands} bands need {bands - 1} rising splits, got {splits}")
    notes = []

    small = img.resize((SEAM_W, round(h * SEAM_W / w)), Image.BILINEAR)
    e = energy(np.asarray(small.convert("L"), np.float32) / 255)
    # the top cut is the skyline (sky against land is a true depth step); the lower ones cross the ground
    follows = spec.get("follow") or (["edge"] + ["calm"] * (len(splits) - 1))
    seams = [seam(e, t, window=0.15 if f == "edge" else 0.12, follow=f) for t, f in zip(splits, follows)]
    for i in range(1, len(seams)):   # keep them in order
        seams[i] = np.maximum(seams[i], seams[i - 1] + 0.03)
    masks = band_masks(seams, (w, h), feather=4 / h)

    subj = None
    mode = spec.get("subject", "auto")
    if mode != "none":
        sm = subject_mask(img, spec.get("subject_box"))
        area = float((sm > 0.5).mean())
        if SUBJECT_AREA[0] <= area <= SUBJECT_AREA[1]:
            subj = ndimage.gaussian_filter(sm, 1.0)
        elif mode == "required":
            raise LayerError(f"{src.name}: the subject mask covers {area:.1%} of the print (needs "
                             f"{SUBJECT_AREA[0]:.1%}-{SUBJECT_AREA[1]:.0%}); set subject_box round the subject")
        else:
            notes.append(f"no subject plane: the mask covers {area:.1%} of the print")

    fc = spec.get("focus")
    graded = np.asarray(noir(img, grade, (fc["x"], fc["y"]) if fc else None), np.float32) / 255
    reveal = int(spec.get("reveal", 0.06) * h)
    layers = []
    order = list(range(len(masks)))
    for k in order:
        nearer = np.zeros((h, w), np.float32)
        for j in order[k + 1:]:
            nearer = np.maximum(nearer, masks[j])
        if subj is not None:
            nearer = np.maximum(nearer, subj)
        hole = ndimage.maximum_filter(nearer > 0.5, size=5)
        rgb = fill(graded, (~hole).astype(np.float32)) if k < len(masks) - 1 or subj is not None else graded
        if k == 0:
            alpha = np.ones((h, w), np.float32)
        else:
            alpha = reach_down(masks[k], reveal)
        out = dest / f"layer_{key}_{k}.png"
        rgba = np.dstack([rgb, alpha])
        Image.fromarray((rgba.clip(0, 1) * 255).astype(np.uint8), "RGBA").save(out)
        top = float(seams[k - 1].mean()) if k else 0.0
        bottom = float(seams[k].mean()) if k < len(seams) else 1.0
        layers.append(Layer(str(out), "band", k, top, bottom))
    if subj is not None:
        out = dest / f"layer_{key}_subject.png"
        rgba = np.dstack([graded, subj])
        Image.fromarray((rgba.clip(0, 1) * 255).astype(np.uint8), "RGBA").save(out)
        ys = np.nonzero(subj.max(1) > 0.5)[0]
        layers.append(Layer(str(out), "subject", len(layers), float(ys[0] / h), float(ys[-1] / h)))
    data = {"size": [w, h], "layers": layers, "seams": [s.tolist() for s in seams],
            "subject": {"area": round(float((subj > 0.5).mean()), 4)} if subj is not None else None, "notes": notes}
    index.write_text(json.dumps({**data, "layers": [vars(l) for l in layers]}), encoding="utf-8")
    return data


def layer_at(data: dict, x: float, y: float) -> int:
    """Index (in data['layers']) of the plane that shows the point (x, y) of the print: the subject if it
    covers the point, else the band between the seams round it."""
    layers = data["layers"]
    w, h = data["size"]
    for i, l in enumerate(layers):
        if l.kind == "subject":
            a = np.asarray(Image.open(l.path).getchannel("A"))
            if a[min(h - 1, int(y * h)), min(w - 1, int(x * w))] > 127:
                return i
    seams = data["seams"]
    k = 0
    for s in seams:
        if y > np.interp(x * (len(s) - 1), np.arange(len(s)), s):
            k += 1
    return k
