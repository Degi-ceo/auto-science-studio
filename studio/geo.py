"""Maps without a map library: the land of the world from a local TopoJSON file, projected in Python.

`studio/data/land-50m.json` is Natural Earth's land (public domain), version 4.1.0 as TopoJSON from the
world-atlas package (ISC, Copyright 2013-2019 Michael Bostock). A `map_route` gets its land as SVG path
data in box units (0..1000 wide, 0..1000*aspect high) and its stops as points in the same units, so
Stage.tsx only draws what it is given.

The projection is equirectangular with longitudes shrunk by the cosine of the region's middle latitude:
for a region a few thousand kilometres across that keeps shapes honest, and it needs no dependencies.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

LAND = Path(__file__).parent / "data" / "land-50m.json"
BOX_W = 1000.0
PAD = 0.22          # room around the stops, as a share of their span
MIN_SPAN_DEG = 6.0  # a route between two nearby towns still shows its country
MIN_STEP = 2.5      # box units: points closer than this to the last kept one are dropped


@lru_cache(maxsize=1)
def _rings() -> tuple[tuple[tuple[float, float], ...], ...]:
    """Every land ring as (lon, lat) points, decoded from the quantized, delta-encoded TopoJSON arcs."""
    topo = json.loads(LAND.read_text())
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(ids: list[int]) -> tuple[tuple[float, float], ...]:
        out: list[tuple[float, float]] = []
        for i in ids:
            pts = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(pts[1:] if out else pts)  # arcs share their end points
        return tuple(out)

    rings = []
    for g in topo["objects"]["land"]["geometries"]:
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        rings += [ring(r) for poly in polys for r in poly]
    return tuple(rings)


@dataclass(frozen=True)
class Region:
    lon0: float
    lat0: float
    lon1: float
    lat1: float

    @property
    def k(self) -> float:  # how much a degree of longitude is worth against one of latitude
        return math.cos(math.radians((self.lat0 + self.lat1) / 2))


def fit_region(points: list[tuple[float, float]], aspect: float) -> Region:
    """The smallest region around the points (lon, lat), padded, that fills a box of this aspect (h / w)."""
    lons, lats = [p[0] for p in points], [p[1] for p in points]
    cx, cy = (min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2
    k = math.cos(math.radians(cy))
    w = max((max(lons) - min(lons)) * k, MIN_SPAN_DEG) * (1 + 2 * PAD)   # in "latitude degrees"
    h = max(max(lats) - min(lats), MIN_SPAN_DEG) * (1 + 2 * PAD)
    if h / w > aspect:
        w = h / aspect
    else:
        h = w * aspect
    return Region(cx - w / k / 2, cy - h / 2, cx + w / k / 2, cy + h / 2)


def project(region: Region, lon: float, lat: float) -> tuple[float, float]:
    """(lon, lat) to box units: x from the west edge, y down from the north edge."""
    s = BOX_W / ((region.lon1 - region.lon0) * region.k)
    return (round((lon - region.lon0) * region.k * s, 1), round((region.lat1 - lat) * region.k * s / region.k, 1))


def land_paths(region: Region) -> str:
    """SVG path data for the land inside the region (rings that miss it are left out; the box clips the rest)."""
    out = []
    for ring in _rings():
        lons, lats = [p[0] for p in ring], [p[1] for p in ring]
        if max(lons) < region.lon0 or min(lons) > region.lon1 or max(lats) < region.lat0 or min(lats) > region.lat1:
            continue
        pieces, pts, last, prev_lon = [], [], None, None
        for lon, lat in ring:
            if prev_lon is not None and abs(lon - prev_lon) > 180:  # the ring wraps round the 180th meridian
                pieces.append(pts)
                pts, last = [], None
            prev_lon = lon
            x, y = project(region, lon, lat)
            if last is None or abs(x - last[0]) + abs(y - last[1]) >= MIN_STEP:
                pts.append((x, y))
                last = (x, y)
        pieces.append(pts)
        out += ["M" + "L".join(f"{x:g},{y:g}" for x, y in p) + "Z" for p in pieces if len(p) >= 3]
    return "".join(out)


BEND = 0.18  # how far a leg bows, as a share of its length


def route_path(points: list[tuple[float, float]], bend: float = BEND) -> str:
    """A path through the stops (box units), each leg a gentle arc bowing to its left, as a hand would draw it."""
    d = f"M{points[0][0]:g},{points[0][1]:g}"
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx, cy = mx + (y1 - y0) * bend, my - (x1 - x0) * bend
        d += f"Q{cx:.1f},{cy:.1f} {x1:g},{y1:g}"
    return d


LABEL_EM = 1000 / 24   # label size in box units: Stage.tsx MapRoute writes names at the box width / 24
LABEL_GAP = 0.6       # em between a stop and its name (Stage.tsx MapRoute)
CHAR_W = 0.72          # upper-case serif with letter spacing, in em per character
SIDES = ("above", "below", "right", "left")
OUT_WEIGHT = 20  # a name cut off by the map's edge is worse than a name over the route line


def _label_box(x: float, y: float, text: str, side: str) -> tuple[float, float, float, float]:
    # Stage.tsx sets each name in a line box 1.2 em high, GAP em from the stop; the letters fill about 1 em of it
    w, h, gap = len(text) * CHAR_W * LABEL_EM, LABEL_EM, LABEL_GAP * LABEL_EM
    cx, cy = {"above": (x, y - gap - 0.6 * LABEL_EM), "below": (x, y + gap + 0.6 * LABEL_EM),
              "right": (x + gap + w / 2, y), "left": (x - gap - w / 2, y)}[side]
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2


def _route_samples(stops: list[dict], n: int = 24) -> list[tuple[float, float]]:
    """Points along the drawn route (the same arcs as route_path), so names keep off the line."""
    out = []
    for a, b in zip(stops, stops[1:]):
        (x0, y0), (x1, y1) = (a["x"], a["y"]), (b["x"], b["y"])
        cx, cy = (x0 + x1) / 2 + (y1 - y0) * BEND, (y0 + y1) / 2 - (x1 - x0) * BEND
        for i in range(1, n):
            t = i / n
            out.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                        (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    return out


def place_labels(stops: list[dict], height: float) -> list[str]:
    """A side for every stop's name, so that no name covers another name or a stop, inside the map if it can be.
    Greedy in order: the first side that fits wins; if none does, the side that overlaps least."""
    dots = [(x - 14, y - 14, x + 14, y + 14) for x, y in [(s["x"], s["y"]) for s in stops] + _route_samples(stops)]
    taken: list[tuple[float, float, float, float]] = []
    sides = []

    def cost(b) -> float:
        over = sum(max(0, min(b[2], o[2]) - max(b[0], o[0])) * max(0, min(b[3], o[3]) - max(b[1], o[1]))
                   for o in taken + dots)
        out = max(0, -b[0]) + max(0, b[2] - BOX_W) + max(0, -b[1]) + max(0, b[3] - height)
        return over + out * LABEL_EM * OUT_WEIGHT
    for s in stops:
        boxes = {side: _label_box(s["x"], s["y"], s["place"], side) for side in SIDES}
        side = min(SIDES, key=lambda k: (cost(boxes[k]) > 0, cost(boxes[k]), SIDES.index(k)))
        sides.append(side)
        taken.append(boxes[side])
    return sides


def map_figure(stops: list[dict], aspect: float, region: list[float] | None = None) -> dict:
    """Everything Stage needs for a map_route: land, the route and the projected stops."""
    r = Region(*region) if region else fit_region([(s["lon"], s["lat"]) for s in stops], aspect)
    if region:  # a given region keeps its centre and grows to the box's aspect
        r = fit_region([(r.lon0, r.lat0), (r.lon1, r.lat1)], aspect)
        r = Region(*_unpad(r))
    pts = [project(r, s["lon"], s["lat"]) for s in stops]
    out = [{"place": s["place"], "x": x, "y": y} for s, (x, y) in zip(stops, pts)]
    for stop, side in zip(out, place_labels(out, BOX_W * aspect)):
        stop["side"] = side
    return {"land": land_paths(r), "route": route_path(pts), "stops": out}


def _unpad(r: Region) -> tuple[float, float, float, float]:
    """fit_region pads by PAD on each side; a region the storyboard gave is already the frame it wants."""
    cx, cy = (r.lon0 + r.lon1) / 2, (r.lat0 + r.lat1) / 2
    hw, hh = (r.lon1 - r.lon0) / 2 / (1 + 2 * PAD), (r.lat1 - r.lat0) / 2 / (1 + 2 * PAD)
    return cx - hw, cy - hh, cx + hw, cy + hh
