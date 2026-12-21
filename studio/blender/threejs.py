"""The threejs shot type: a schematic scene drawn with Three.js (studio/threejs/, r181, MIT), rendered frame by frame
in headless Chromium (Playwright, SwiftShader) and graded like every other shot.

A scene is a name in studio/threejs/scenes*.js. It gets the shot's length (`dur`, seconds) and its beats: the
times, in seconds from the shot's start, of the narration words listed in the shot's `beats` (anchors 'N:word'),
so what moves in the scene moves on the word that names it. Scenes that draw coastlines get them from
studio/data/land-50m.json (Natural Earth, public domain) for the box in COAST.
"""
import functools
import http.server
import json
import shutil
import subprocess
import threading
from pathlib import Path

from studio import config, geo

DIR = config.ROOT_DIR / "studio" / "threejs"
NODE = shutil.which("node") or "node"
COAST = {   # scene -> (lon0, lat0, lon1, lat1)
    "route": (-75.4, 39.45, -72.9, 41.25),
    "atlantic1936": (-82.0, -28.0, 16.0, 60.0),
    "p_atl36": (-82.0, -28.0, 16.0, 60.0),
    "atlantic1937": (-80.0, 30.0, 16.0, 60.0),
}


LAND = {   # scene -> box: whole land rings that reach into it, for filled (painted) maps
    "t_atl36": (-82.0, -28.0, 16.0, 60.0),
}


class ThreeError(Exception):
    pass


def coast(box: tuple[float, float, float, float]) -> dict:
    """Coastlines inside the box as polylines of (lon, lat); a ring is cut where it leaves the box."""
    lon0, lat0, lon1, lat1 = box
    lines = []
    for ring in geo._rings():
        cur = []
        for lon, lat in ring:
            if lon0 <= lon <= lon1 and lat0 <= lat <= lat1:
                if not cur or abs(cur[-1][0] - lon) + abs(cur[-1][1] - lat) > 0.02:
                    cur.append((round(lon, 3), round(lat, 3)))
            elif cur:
                if len(cur) > 1:
                    lines.append(cur)
                cur = []
        if len(cur) > 1:
            lines.append(cur)
    return {"bbox": list(box), "lines": lines}


def land(box: tuple[float, float, float, float]) -> list:
    """Every land ring with a point inside the box, whole (so it can be filled), thinned to ~0.15 degree steps."""
    lon0, lat0, lon1, lat1 = box
    out = []
    for ring in geo._rings():
        if not any(lon0 <= lo <= lon1 and lat0 <= la <= lat1 for lo, la in ring):
            continue
        pts = [ring[0]]
        for lo, la in ring[1:]:
            if abs(pts[-1][0] - lo) + abs(pts[-1][1] - la) > 0.15:
                pts.append((round(lo, 2), round(la, 2)))
        if len(pts) > 3:
            out.append(pts)
    return out


def check() -> list[str]:
    """What the shot type needs on this machine."""
    out = []
    if not (DIR / "node_modules" / "three" / "build" / "three.module.js").exists():
        out.append("threejs: three is not installed; run `npm ci` in studio/threejs")
    if not shutil.which("node"):
        out.append("threejs: node is not on PATH")
    if not Path(config.BROWSER).exists():
        out.append(f"threejs: no browser at {config.BROWSER}")
    return out


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@functools.lru_cache(maxsize=1)
def _server() -> int:
    """One local file server for the scene pages (ES modules do not load from file://)."""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(DIR)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def render(scene: str, frames: int, fps: int, size: tuple[int, int], dest: Path, beats: list[float],
           corner: str | None, only: list[int] | None = None) -> None:
    """Frames dest/00000.png ... of one scene; `only` renders just those frame numbers."""
    problems = check()
    if problems:
        raise ThreeError("; ".join(problems))
    dest.mkdir(parents=True, exist_ok=True)
    job = {"url": f"http://127.0.0.1:{_server()}/page.html", "browser": str(config.BROWSER),
           "scene": scene, "w": size[0], "h": size[1], "fps": fps, "frames": frames, "only": only,
           "dur": frames / fps, "beats": beats, "corner": corner, "out": str(dest),
           "coast": coast(COAST[scene]) if scene in COAST else None,
           "land": {"bbox": list(LAND[scene]), "rings": land(LAND[scene])} if scene in LAND else None}
    job_path = dest / "job.json"
    job_path.write_text(json.dumps(job), encoding="utf-8")
    r = subprocess.run([NODE, str(DIR / "render.js"), str(job_path)], capture_output=True, text=True, cwd=DIR)
    errors = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.startswith(("pageerror", "Error", "error"))]
    if r.returncode != 0 or errors:
        raise ThreeError(f"threejs scene '{scene}': " + ("; ".join(errors) or r.stderr.strip()[-400:]))
    want = only if only is not None else range(frames)
    missing = [f for f in want if not (dest / f"{f:05d}.png").exists()]
    if missing:
        raise ThreeError(f"threejs scene '{scene}': {len(missing)} frame(s) not written")
