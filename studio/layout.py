"""Where elements sit on the frame, for any format (PLAN_v5 5.1 and 6.1).

A storyboard element says where it goes with a named zone of the safe frame, a place relative to the
safe frame, or `beside` another element; this module turns that into a place in frame pixels for one
format (9:16 or 16:9), fitting the element into its zone with its own aspect and the source strip and
label under it. Legacy `home` places (fractions of the frame width and height) pass through unchanged.

Then the AABB gate: at every change in the film, two elements on screen at once may not overlap
(boxes grown by the print border, the tilt and the text under them, 16 px apart), unless one of them
allows it. A collision stops the build with the beat, the two ids and a free zone to try.
"""
import math
from dataclasses import dataclass

from studio import config

MARGIN = 16          # px between two elements' boxes
TEXT_GAP = 14        # px between an element and its source strip (Stage.tsx)
LABEL_GAP = 10       # px between the strip and a written label (Stage.tsx)
BESIDE_W = 0.3       # default width of a `beside` element, as a share of the safe width
SMALL_W = 200        # px: an element narrower than this gets its texts beside it (Stage.tsx)
BESIDE_TEXT_W = 700  # px: the widest text block beside a small element, cut to the safe frame (Stage.tsx)
CHAR_W = 0.55        # average glyph width as a share of the font size (Inter / Source Serif)
LINE_H = 1.25

# On a wide frame a picture alone in its zone must dominate it (longform_test_atlantic_cable: prints at a
# third of the width read as small objects on a dark table). The floor is a share of the safe frame's width
# OR of its height, whichever the picture's shape lets it reach; the source strip stays under it.
PICTURE_KINDS = ("print", "footage", "cutout")
MIN_PICTURE = {"center": (0.55, 0.78), "grid_2x1_a": (0.42, 0.58), "grid_2x1_b": (0.42, 0.58)}


# Zone boxes as fractions of the safe frame: (x0, y0, x1, y1). Grids and the sidebar follow the
# orientation, so one storyboard reads the same way on a tall and on a wide frame: a 2-up grid is side
# by side on 16:9 and stacked on 9:16.
_COMMON = {
    "left_half": (0, 0, 0.5, 1),
    "right_half": (0.5, 0, 1, 1),
}
ZONES: dict[str, dict[str, tuple[float, float, float, float]]] = {
    "landscape": {
        "center": (0.1, 0.04, 0.9, 0.96),
        **_COMMON,
        "top_center": (0.2, 0, 0.8, 0.5),
        "bottom_center": (0.2, 0.5, 0.8, 1),
        "grid_2x1_a": (0, 0, 0.5, 1),
        "grid_2x1_b": (0.5, 0, 1, 1),
        "grid_3x1_a": (0, 0, 1 / 3, 1),
        "grid_3x1_b": (1 / 3, 0, 2 / 3, 1),
        "grid_3x1_c": (2 / 3, 0, 1, 1),
        "sidebar_right": (0.7, 0, 1, 1),
    },
    "portrait": {
        "center": (0.03, 0.1, 0.97, 0.9),
        **_COMMON,
        "top_center": (0.05, 0, 0.95, 0.5),
        "bottom_center": (0.05, 0.5, 0.95, 1),
        "grid_2x1_a": (0, 0, 1, 0.5),
        "grid_2x1_b": (0, 0.5, 1, 1),
        "grid_3x1_a": (0, 0, 1, 1 / 3),
        "grid_3x1_b": (0, 1 / 3, 1, 2 / 3),
        "grid_3x1_c": (0, 2 / 3, 1, 1),
        "sidebar_right": (0.62, 0, 1, 1),
    },
}


@dataclass(frozen=True)
class Geometry:
    name: str
    width: int
    height: int
    safe: tuple[int, int, int, int]  # left, top, right, bottom
    picture_y: int
    captions: str

    @property
    def orientation(self) -> str:
        return "landscape" if self.width > self.height else "portrait"


def geometry(name: str) -> Geometry:
    if name not in config.FORMATS:
        raise ValueError(f"format '{name}' is not one of {', '.join(config.FORMATS)}")
    f = config.FORMATS[name]
    return Geometry(name, f["width"], f["height"], tuple(f["safe"]), f["picture_y"], f["captions"])


@dataclass
class Look:
    """What decides an element's size on screen besides its place."""
    aspect: float            # height / width of its picture
    border: float = 0        # print border, outside the picture
    rotate: float = 0        # degrees
    strip: str = ""          # source strip under a print or footage
    strip_size: float = 26
    label_size: float = 46


def body_h(w: float, look: Look) -> float:
    return (w - 2 * look.border) * look.aspect + 2 * look.border


def _text_w(text: str, size: float) -> float:
    return len(text) * CHAR_W * size


def text_block(w: float, look: Look, label: str | None, geo: Geometry,
               beside_w: float | None = None) -> tuple[float, float]:
    """Width and height of the strip (and label) Stage.tsx writes under an element `w` px wide.

    The strip is at most 300 px wider than the element and never wider than the safe frame; beside a small
    element it wraps in `beside_w` (BESIDE_TEXT_W, or less: the room to the safe frame's edge).
    """
    width = height = 0.0
    if look.strip:
        strip_w = max(1.0, beside_w) if beside_w is not None else min(w + 300, geo.safe[2] - geo.safe[0])
        lines = max(1, math.ceil(_text_w(look.strip, look.strip_size) / strip_w))
        width, height = min(strip_w, _text_w(look.strip, look.strip_size)), lines * look.strip_size * LINE_H
    if label:
        width = max(width, _text_w(label, look.label_size))
        height += (LABEL_GAP if height else 0) + look.label_size * LINE_H
    return width, height


def _fit(box: tuple[float, float, float, float], look: Look, scale: float, geo: Geometry,
         label: str | None) -> tuple[float, float, float]:
    """The biggest element (with its texts under it) that fits the pixel box, centred; scaled down by `scale`."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    w = bw
    for _ in range(4):  # the strip's line count depends on the width
        _, th = text_block(w, look, label, geo)
        under = TEXT_GAP + th if th else 0
        w = min(bw, ((bh - under - 2 * look.border) / look.aspect + 2 * look.border)) if look.aspect else bw
    w *= scale
    _, th = text_block(w, look, label, geo)
    under = TEXT_GAP + th if th else 0
    h = body_h(w, look)
    cy = y0 + (bh - (h + under)) / 2 + h / 2
    return (x0 + x1) / 2, cy, w


def _zone_box(zone: str, geo: Geometry) -> tuple[float, float, float, float]:
    l, t, r, b = geo.safe
    zx0, zy0, zx1, zy1 = ZONES[geo.orientation][zone]
    sw, sh = r - l, b - t
    return (l + zx0 * sw + MARGIN, t + zy0 * sh + MARGIN, l + zx1 * sw - MARGIN, t + zy1 * sh - MARGIN)


def _place(cx: float, cy: float, w: float, geo: Geometry) -> dict:
    return {"x": round(cx / geo.width, 4), "y": round(cy / geo.height, 4), "w": round(w / geo.width, 4)}


POSITION_KEYS = ("zone", "rel", "beside", "scale")
ORIENTATIONS = ("portrait", "landscape")


def for_orientation(spec: dict, orientation: str) -> dict:
    """The position a layout (or a move's `to`) gives in one orientation: its `portrait` or `landscape`
    override when it has one (flags like allow_overlap stay), otherwise its own zone / rel / beside."""
    if orientation in spec:
        flags = {k: v for k, v in spec.items() if k not in POSITION_KEYS + ORIENTATIONS}
        return {**flags, **spec[orientation]}
    return {k: v for k, v in spec.items() if k not in ORIENTATIONS}


def resolve(spec: dict, look: Look, geo: Geometry, placed: dict[str, dict] | None = None,
            label: str | None = None) -> dict:
    """A position (zone / rel / beside, or per orientation) or a legacy place -> place {x, y, w} as
    fractions of the frame."""
    spec = for_orientation(spec, geo.orientation)
    if {"x", "y", "w"} <= set(spec):  # legacy home / move target: already in frame fractions
        return {"x": spec["x"], "y": spec["y"], "w": spec["w"]}
    scale = spec.get("scale", 1.0)
    l, t, r, b = geo.safe
    if "zone" in spec:
        cx, cy, w = _fit(_zone_box(spec["zone"], geo), look, scale, geo, label)
        return _place(cx, cy, w, geo)
    if "rel" in spec:
        rel = spec["rel"]
        cx, cy = l + rel["x"] * (r - l), t + rel["y"] * (b - t)
        w = rel["w"] * (r - l) * scale
        if body_h(w, look) > b - t:  # never taller than the safe frame
            w = ((b - t) - 2 * look.border) / look.aspect + 2 * look.border
        return _place(cx, cy, w, geo)
    if "beside" in spec:
        other = (placed or {}).get(spec["beside"])
        if other is None:
            raise ValueError(f"beside '{spec['beside']}': that element has no place yet")
        ow = other["w"] * geo.width
        ox, oy = other["x"] * geo.width, other["y"] * geo.height
        w = BESIDE_W * (r - l) * scale
        right = ox + ow / 2 + 2 * MARGIN + w / 2
        left = ox - ow / 2 - 2 * MARGIN - w / 2
        cx = right if right + w / 2 <= r or left - w / 2 < l else left
        cx = min(max(cx, l + w / 2), r - w / 2)
        return _place(cx, oy, w, geo)
    raise ValueError(f"a position needs zone, rel or beside: {spec}")


# --- the AABB gate ---------------------------------------------------------------------------------

Box = tuple[float, float, float, float]  # x0, y0, x1, y1


def boxes(place: dict, look: Look, label: str | None, geo: Geometry) -> list[Box]:
    """The element's body (grown by its tilt) and the texts Stage.tsx writes under or beside it."""
    w = place["w"] * geo.width
    h = body_h(w, look)
    cx, cy = place["x"] * geo.width, place["y"] * geo.height
    a = math.radians(abs(look.rotate))
    bw, bh = w * math.cos(a) + h * math.sin(a), w * math.sin(a) + h * math.cos(a)
    out = [(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)]
    small, right = w < SMALL_W, cx > geo.width / 2
    room = (cx - w / 2 - 24 - geo.safe[0]) if right else (geo.safe[2] - (cx + w / 2 + 24))
    tw, th = text_block(w, look, label, geo, min(BESIDE_TEXT_W, room) if small else None)
    if th:
        if small:  # texts beside, on the side with more room, wrapped inside the safe frame
            if right:
                out.append((cx - w / 2 - 24 - tw, cy - th / 2, cx - w / 2 - 24, cy + th / 2))
            else:
                out.append((cx + w / 2 + 24, cy - th / 2, cx + w / 2 + 24 + tw, cy + th / 2))
        else:
            x0 = min(max(cx - tw / 2, geo.safe[0]), geo.safe[2] - tw)
            y0 = cy + h / 2 + TEXT_GAP
            out.append((x0, y0, x0 + tw, y0 + th))
    return out


def overlap(a: list[Box], b: list[Box], margin: float = MARGIN) -> tuple[float, float] | None:
    """The biggest overlap (width, height) between two box lists closer than `margin`, or None."""
    best = None
    for p in a:
        for q in b:
            ox = min(p[2], q[2]) - max(p[0], q[0]) + margin
            oy = min(p[3], q[3]) - max(p[1], q[1]) + margin
            if ox > 0 and oy > 0 and (best is None or ox * oy > best[0] * best[1]):
                best = (ox, oy)
    return best


@dataclass
class Change:
    """One change of what is on screen, in time order: enter, exit, move or label."""
    at_ms: int
    beat: str
    do: str
    on: str
    place: dict | None = None
    text: str | None = None


def too_small(spec: dict, place: dict, look: Look, geo: Geometry) -> str | None:
    """Why a picture placed by `spec` is too small for a wide frame, or None. Only zones with a floor count;
    a 3-up grid, a sidebar or a picture beside another is small on purpose."""
    spec = for_orientation(spec, geo.orientation)
    if geo.orientation != "landscape" or spec.get("zone") not in MIN_PICTURE:
        return None
    l, t, r, b = geo.safe
    w = place["w"] * geo.width
    share_w, share_h = w / (r - l), body_h(w, look) / (b - t)
    min_w, min_h = MIN_PICTURE[spec["zone"]]
    if share_w >= min_w - 1e-3 or share_h >= min_h - 1e-3:
        return None
    return (f"is {share_w:.0%} of the safe width and {share_h:.0%} of its height in zone '{spec['zone']}'; "
            f"a picture there needs {min_w:.0%} of the width or {min_h:.0%} of the height: raise its scale")


def check_overlaps(changes: list[Change], homes: dict[str, dict], looks: dict[str, Look],
                   allow: set[str], geo: Geometry) -> list[str]:
    """Every collision of two elements on screen at once, each pair reported once with a zone to try.

    An element counts from the moment it enters and stops counting when its exit starts (a swap in one
    spot is not a collision). A move is checked where it lands.
    """
    errors: list[str] = []
    seen: set[frozenset] = set()
    on: dict[str, dict] = {}         # visible element -> current place
    labels: dict[str, str] = {}
    places = dict(homes)
    i = 0
    while i < len(changes):
        t = changes[i].at_ms
        moved: list[str] = []
        while i < len(changes) and changes[i].at_ms == t:
            c = changes[i]
            if c.do == "enter":
                on[c.on] = places[c.on]
                labels.pop(c.on, None)
                moved.append(c.on)
            elif c.do == "exit":
                on.pop(c.on, None)
            elif c.do == "move":
                places[c.on] = c.place
                if c.on in on:
                    on[c.on] = c.place
                    moved.append(c.on)
            elif c.do == "label":
                labels[c.on] = c.text
                moved.append(c.on)
            i += 1
        beat = changes[i - 1].beat
        for a in moved:
            if a not in on or a in allow:
                continue
            ba = boxes(on[a], looks[a], labels.get(a), geo)
            for b, pb in on.items():
                if b == a or b in allow or frozenset((a, b)) in seen:
                    continue
                hit = overlap(ba, boxes(pb, looks[b], labels.get(b), geo))
                if hit:
                    seen.add(frozenset((a, b)))
                    others = {k: v for k, v in on.items() if k != a}
                    errors.append(
                        f"beat '{beat}' at {t / 1000:.2f}s: '{a}' and '{b}' overlap by {hit[0]:.0f}x{hit[1]:.0f} px "
                        f"on the {geo.name} frame; {suggest(a, looks[a], labels.get(a), others, looks, labels, geo)}")
    return errors


def suggest(el: str, look: Look, label: str | None, others: dict[str, dict], looks: dict[str, Look],
            labels: dict[str, str], geo: Geometry) -> str:
    """A zone where `el` would not touch anything else on screen, or what to do instead."""
    for zone in ZONES[geo.orientation]:
        place = resolve({"zone": zone}, look, geo, label=label)
        mine = boxes(place, look, label, geo)
        if not any(overlap(mine, boxes(p, looks[o], labels.get(o), geo)) for o, p in others.items()):
            return f"try layout zone '{zone}' for '{el}', or allow_overlap if it is meant to cover"
    return "no zone is free: take something off first, or allow_overlap if it is meant to cover"
