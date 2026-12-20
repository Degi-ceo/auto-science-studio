"""Pure helpers shared by the host pipeline and the Blender scene builder (no bpy, no numpy).

Everything here is plain arithmetic so it can be unit-tested without Blender and imported inside it.
Units: metres in the 3D scene, map boxes in geo.py's units (0..1000 wide).
"""
from __future__ import annotations

import math

MAP_W_M = 16.0       # the map plate's width in the scene
MAP_LIFT_M = 0.004   # land sits this far above the plate so it never z-fights


def smooth(t: float) -> float:
    """Ease in and out on 0..1 (smootherstep), clamped."""
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def hex_rgb(color: str) -> tuple[float, float, float]:
    """'#RRGGBB' to linear RGB (Blender's colour inputs are scene-linear)."""
    c = color.lstrip("#")
    srgb = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in srgb)  # type: ignore[return-value]


MOVES = ("push", "pull", "orbit", "truck", "rise", "hold", "fly")


def camera_pose(move: str, amount: float, t: float, base: dict,
                ease: bool = True) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """Camera location and look-at point at progress t (0..1) of a shot.

    `base` holds 'eye' and 'target' (x, y, z). push/pull dolly along the line of sight by `amount` of the
    distance; orbit turns round the target's vertical axis by `amount` radians; truck slides sideways by
    `amount` metres; rise lifts the eye by `amount` metres; hold does not move; fly travels from 'eye'/'target'
    to the builder's close-up 'eye2'/'target2' (amount = how far along, 1 = all the way), easing in late so
    the wide view holds first."""
    if move not in MOVES:
        raise ValueError(f"unknown camera move '{move}' (known: {', '.join(MOVES)})")
    # ease=False: constant speed from the first frame to the last, so the move does not stop at a cut and the
    # next shot (a flash away) picks it up already moving (round 7 sets)
    s = smooth(t) if ease else min(1.0, max(0.0, t))
    ex, ey, ez = base["eye"]
    tx, ty, tz = base["target"]
    dx, dy, dz = ex - tx, ey - ty, ez - tz
    if move == "push":
        k = 1 - amount * s
        return (tx + dx * k, ty + dy * k, tz + dz * k), (tx, ty, tz)
    if move == "pull":
        k = 1 - amount * (1 - s)
        return (tx + dx * k, ty + dy * k, tz + dz * k), (tx, ty, tz)
    if move == "orbit":
        a = amount * (s - 0.5)
        ca, sa = math.cos(a), math.sin(a)
        return (tx + dx * ca - dy * sa, ty + dx * sa + dy * ca, ez), (tx, ty, tz)
    if move == "truck":
        n = math.hypot(dx, dy) or 1.0
        sx, sy = -dy / n, dx / n          # sideways, on the floor
        o = amount * (s - 0.5)
        return (ex + sx * o, ey + sy * o, ez), (tx + sx * o, ty + sy * o, tz)
    if move == "rise":
        return (ex, ey, ez + amount * s), (tx, ty, tz)
    if move == "fly":
        if "eye2" not in base:
            raise ValueError("camera move 'fly' needs a close-up pose (eye2/target2) from the shot type")
        k = amount * smooth((t - 0.15) / 0.85)
        lerp = lambda a, b: tuple(a[i] + (b[i] - a[i]) * k for i in range(3))  # noqa: E731
        return lerp(base["eye"], base["eye2"]), lerp(base["target"], base["target2"])
    return (ex, ey, ez), (tx, ty, tz)


def look_rotation(eye: tuple[float, float, float], target: tuple[float, float, float]) -> tuple[float, float, float]:
    """Euler XYZ (radians) that points a Blender camera (looking down its -Z, up +Y) from eye at target."""
    dx, dy, dz = (target[0] - eye[0], target[1] - eye[1], target[2] - eye[2])
    dist = math.hypot(dx, dy)
    pitch = math.atan2(dist, -dz)          # 0 = looking straight down, pi/2 = level
    yaw = math.atan2(dy, dx) - math.pi / 2
    return (pitch, 0.0, yaw)


def box_to_plate(x: float, y: float, box_h: float) -> tuple[float, float]:
    """A point in geo.py box units (x right, y down, 1000 wide) onto the map plate centred at the origin."""
    s = MAP_W_M / 1000.0
    return ((x - 500.0) * s, (box_h / 2 - y) * s)


def arc_points(a: tuple[float, float], b: tuple[float, float], height: float, n: int = 48) -> list[tuple[float, float, float]]:
    """A route from a to b on the plate, lifted into a low arc (height in metres at the middle)."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, MAP_LIFT_M * 3 + height * 4 * t * (1 - t)))
    return out


def frames_for(dur_s: float, fps: int) -> int:
    """Whole frames that cover dur_s (at least one)."""
    return max(1, math.ceil(dur_s * fps - 1e-9))


def pulse(t_s: float, period_s: float = 1.2) -> float:
    """0..1..0 breathing for a target marker, starting at 0."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * t_s / period_s)


def clip_ring(ring: list[tuple[float, float]], x0: float, y0: float, x1: float, y1: float) -> list[tuple[float, float]]:
    """A polygon clipped to the box (Sutherland–Hodgman), so land never spills off the map plate."""
    def clip(pts, inside, cross):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cross(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cross(prev, cur))
        return out

    def at_x(x):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

    def at_y(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

    pts = list(ring)
    for inside, cross in ((lambda p: p[0] >= x0, at_x(x0)), (lambda p: p[0] <= x1, at_x(x1)),
                          (lambda p: p[1] >= y0, at_y(y0)), (lambda p: p[1] <= y1, at_y(y1))):
        if not pts:
            break
        pts = clip(pts, inside, cross)
    return pts


def open_paths(ring: list, w: float, h: float, eps: float = 0.5) -> list[list]:
    """The parts of a clipped ring that are real coastline: edges lying on the clip box's border are
    dropped, so an outline does not draw a straight line where the map was cut."""
    def on_edge(a, b) -> bool:
        return any(abs(a[i] - v) < eps and abs(b[i] - v) < eps for i, v in ((0, 0), (0, w), (1, 0), (1, h)))
    n = len(ring)
    keep = [not on_edge(ring[i], ring[(i + 1) % n]) for i in range(n)]
    if all(keep):
        return [list(ring) + [ring[0]]]
    start = keep.index(False)
    paths, cur = [], []
    for k in range(1, n + 1):
        i = (start + k) % n
        if keep[i]:
            if not cur:
                cur = [ring[i]]
            cur.append(ring[(i + 1) % n])
        elif cur:
            paths.append(cur)
            cur = []
    if cur:
        paths.append(cur)
    return [p for p in paths if len(p) >= 2]
