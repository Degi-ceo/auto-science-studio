"""Wycinanie postaci z jednolitego tła magenta (#FF00FF) do PNG z kanałem alfa.

Użycie: python -m studio.chroma <wejście.png> <wyjście.png> [--max-h 1600]
Brak tła magenta w rogach obrazu to błąd (kod wyjścia != 0).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LO, HI = 24.0, 215.0


def key_magenta(img: Image.Image) -> Image.Image:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h, w = r.shape
    corners = np.array([a[2, 2], a[2, w - 3], a[h - 3, 2], a[h - 3, w - 3]])
    if not ((corners[:, 0] > 235) & (corners[:, 1] < 30) & (corners[:, 2] > 235)).all():
        raise ValueError("rogi obrazu nie są magenta #FF00FF")
    m = np.minimum(r, b) - g  # 255 dla czystej magenty, <=0 dla kolorów postaci
    t = np.clip((m - LO) / (HI - LO), 0.0, 1.0)  # udział tła w pikselu
    alpha = 1.0 - t
    # odjęcie domieszki tła z pikseli krawędzi
    safe = np.maximum(alpha, 0.05)
    out = np.empty_like(a)
    out[..., 0] = (r - t * 255.0) / safe
    out[..., 1] = g / safe
    out[..., 2] = (b - t * 255.0) / safe
    out = np.clip(out, 0, 255)
    out[alpha <= 0.0] = 0
    rgba = np.dstack([out, alpha * 255.0]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("src", type=Path)
    p.add_argument("dst", type=Path)
    p.add_argument("--max-h", type=int, default=1600)
    p.add_argument("--no-crop", action="store_true", help="zachowaj kadr (klatki do podmiany)")
    args = p.parse_args(argv)
    try:
        im = key_magenta(Image.open(args.src))
    except (OSError, ValueError) as e:
        print(f"chroma: {args.src}: {e}", file=sys.stderr)
        return 1
    if not args.no_crop:
        box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if box is None:
            print(f"chroma: {args.src}: pusty obraz po wycięciu", file=sys.stderr)
            return 1
        im = im.crop(box)
    if im.height > args.max_h:
        im = im.resize((round(im.width * args.max_h / im.height), args.max_h), Image.LANCZOS)
    args.dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.dst, optimize=True)
    print(f"{args.dst} {im.width}x{im.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
