"""Fetch every visual asset a script needs. A missing asset is an error, never a placeholder."""
import io
import json
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from studio import config
from studio.sources import europepmc, wikimedia
from studio.script import block_shots
from studio.sources.http import FetchError

MAX_SIDE = 2400
MAX_HAZE = 0.25  # share of half-transparent pixels that marks a failed cutout


class AssetError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


@dataclass
class AssetRecord:
    block_id: int
    type: str
    target: str
    path: str          # relative to the episode directory
    width: int
    height: int
    author: str
    license: str
    license_url: str
    source_url: str
    credit: str        # short line shown on screen
    citation: str = ""  # paper figures and videos only
    duration_ms: int = 0  # videos only
    shot: int = 1       # which shot of the block (1 = the block's `visual`)


def credit_line(author: str, license_name: str, limit: int = 60) -> str:
    line = f"{author} / {license_name}" if license_name else author
    if len(line) > limit:
        keep = limit - len(license_name) - 4
        line = f"{author[:max(keep, 8)].rstrip()}… / {license_name}"
    return line


def _save_image(raw: bytes, dest: Path, crop: dict | None = None) -> tuple[int, int]:
    img = Image.open(io.BytesIO(raw))
    if crop:
        w, h = img.size
        box = (round(crop["x"] * w), round(crop["y"] * h),
               round(min(crop["x"] + crop["w"], 1) * w), round(min(crop["y"] + crop["h"], 1) * h))
        img = img.crop(box)
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    if dest.suffix == ".png":
        img.convert("RGBA").save(dest, "PNG")
    else:
        img.convert("RGB").save(dest, "JPEG", quality=92)
    return img.size


def largest_shape(alpha: "np.ndarray") -> "np.ndarray":
    """Zero every opaque island except the biggest: scraps of tank or plant the model kept."""
    from scipy import ndimage

    labels, n = ndimage.label(alpha > 0)
    if n <= 1:
        return alpha
    sizes = ndimage.sum(np.ones_like(alpha), labels, range(1, n + 1))
    keep = 1 + int(np.argmax(sizes))
    return np.where(labels == keep, alpha, 0).astype(alpha.dtype)


def make_cutout(src: Path, dest: Path) -> tuple[int, int]:
    """Remove the background; keep the subject only (largest solid shape), no outline."""
    from rembg import new_session, remove

    # u2net is Apache-2.0. Do not switch to rembg's default (BRIA RMBG), which is non-commercial.
    session = new_session("u2net")
    fg = Image.open(io.BytesIO(remove(src.read_bytes(), session=session))).convert("RGBA")
    box = fg.getbbox()
    if box is None:
        raise FetchError(f"{src.name}: background removal left nothing")
    fg = fg.crop(box)
    hist = fg.getchannel("A").histogram()
    solid, hazy = sum(hist[245:]), sum(hist[10:245])
    if solid == 0 or hazy / solid > MAX_HAZE:
        raise FetchError(f"{src.name}: cutout is not clean (the subject does not separate from the "
                         "background); pick a photo with a clear subject")
    # Drop the faint halo the model leaves around the subject.
    fg.putalpha(fg.getchannel("A").point(lambda a: 0 if a < 96 else a))
    fg.putalpha(Image.fromarray(largest_shape(np.asarray(fg.getchannel("A")))))
    out = fg.crop(fg.getbbox())
    out.save(dest, "PNG")
    return out.size


def transcode_video(src: Path, dest: Path) -> tuple[int, int, int]:
    """Re-encode to silent H.264 at the project frame rate. Returns (width, height, duration_ms)."""
    run = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an",
         "-vf", f"fps={config.FPS},scale=trunc(iw/2)*2:trunc(ih/2)*2",
         "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(dest)], capture_output=True, text=True)
    if run.returncode != 0:
        raise FetchError(f"{src.name}: ffmpeg could not read this video: {run.stderr.strip()[-200:]}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:format=duration", "-of", "json", str(dest)],
        capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout)
    st = info["streams"][0]
    return st["width"], st["height"], int(float(info["format"]["duration"]) * 1000)


def _check_segments(visual: dict, duration_ms: int) -> None:
    for seg in visual.get("segments", []):
        if seg["end"] * 1000 > duration_ms + 100:
            raise FetchError(f"segment {seg['start']}-{seg['end']}s runs past the end of the video "
                             f"({duration_ms / 1000:.1f}s)")


def _fetch_paper_video(block_id: int, visual: dict, assets_dir: Path, stem: str) -> AssetRecord:
    target = visual["target"]
    pmcid, filename = target.split("/", 1)
    art = europepmc.get_article(pmcid)
    dest = assets_dir / f"{stem}.mp4"
    tmp = assets_dir / f"{stem}_raw{Path(filename).suffix}"
    europepmc.fetch_figure(pmcid, filename, tmp)
    try:
        w, h, dur = transcode_video(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)
    _check_segments(visual, dur)
    url = f"https://europepmc.org/article/PMC/{pmcid}"
    return AssetRecord(block_id, "paper_video", target, f"assets/{dest.name}", w, h, art.authors,
                       art.license, "", url, credit_line(art.short_citation, art.license, 80),
                       citation=art.short_citation, duration_ms=dur)


def _fetch_commons(block_id: int, vtype: str, target: str, assets_dir: Path,
                   crop: dict | None = None, stem: str = "") -> AssetRecord:
    f = wikimedia.lookup(target)
    raw = assets_dir / f"{stem}_raw.jpg"
    wikimedia.download(f, raw)
    try:
        if vtype == "cutout":
            dest = assets_dir / f"{stem}.png"
            w, h = make_cutout(raw, dest)
        else:
            dest = assets_dir / f"{stem}.jpg"
            w, h = _save_image(raw.read_bytes(), dest, crop)
    finally:
        raw.unlink(missing_ok=True)
    return AssetRecord(block_id, vtype, target, f"assets/{dest.name}", w, h, f.author, f.license,
                       f.license_url, f.page_url, credit_line(f.author, f.license))


def _fetch_figure(block_id: int, target: str, assets_dir: Path, crop: dict | None = None,
                  stem: str = "") -> AssetRecord:
    pmcid, filename = target.split("/", 1)
    art = europepmc.get_article(pmcid)
    dest = assets_dir / f"{stem}.jpg"
    tmp = assets_dir / f"{stem}_raw"
    europepmc.fetch_figure(pmcid, filename, tmp)
    w, h = _save_image(tmp.read_bytes(), dest, crop)
    tmp.unlink()
    url = f"https://europepmc.org/article/PMC/{pmcid}"
    return AssetRecord(block_id, "paper_figure", target, f"assets/{dest.name}", w, h, art.authors,
                       art.license, "", url, credit_line(art.short_citation, art.license, 80),
                       citation=art.short_citation)


def _manual(block_id: int, visual: dict, ep_dir: Path, assets_dir: Path, stem: str) -> AssetRecord:
    src = ep_dir / "manual" / visual["target"]
    if not src.is_file():
        raise FetchError(f"manual file not found: manual/{visual['target']}")
    dur = 0
    if src.suffix.lower() in config.VIDEO_EXTENSIONS:
        dest = assets_dir / f"{stem}.mp4"
        w, h, dur = transcode_video(src, dest)
        _check_segments(visual, dur)
    else:
        dest = assets_dir / f"{stem}{src.suffix.lower()}"
        shutil.copyfile(src, dest)
        w, h = Image.open(dest).size
    return AssetRecord(block_id, "manual", visual["target"], f"assets/{dest.name}", w, h,
                       visual["credit"], visual["license"], "", "",
                       credit_line(visual["credit"], visual["license"]), duration_ms=dur)


def shot_stem(block_id: int, shot: int) -> str:
    """File name stem: b03 for a block's first shot, b03s2 for its second."""
    return f"b{block_id:02d}" if shot == 1 else f"b{block_id:02d}s{shot}"


def fetch_visual(block_id: int, v: dict, ep_dir: Path, stem: str, cache: dict) -> AssetRecord:
    """Fetch one visual (or reuse it from `cache`, which is updated). Raises FetchError."""
    assets_dir = ep_dir / "assets"
    vt = v["type"]
    crop = v.get("crop")
    key = f"{stem}|{vt}|{v['target']}|{json.dumps(crop, sort_keys=True)}"
    if "segments" in v:
        key += "|" + json.dumps(v["segments"], sort_keys=True)
    hit = cache.get(key)
    if hit and (ep_dir / hit["path"]).exists():
        return AssetRecord(**hit)
    print(f"[assets] {stem} {vt}: {v['target']}")
    if vt in ("commons_photo", "cutout"):
        rec = _fetch_commons(block_id, vt, v["target"], assets_dir, crop, stem)
    elif vt == "paper_figure":
        rec = _fetch_figure(block_id, v["target"], assets_dir, crop, stem)
    elif vt == "paper_video":
        rec = _fetch_paper_video(block_id, v, assets_dir, stem)
    else:
        rec = _manual(block_id, v, ep_dir, assets_dir, stem)
    cache[key] = asdict(rec)
    return rec


def fetch_cast(cast: list[dict], ep_dir: Path) -> dict[str, AssetRecord]:
    """Assets of a storyboard's cast (prints and footage), keyed by element id. Files are cast_<id>.*"""
    assets_dir = ep_dir / "assets"
    assets_dir.mkdir(exist_ok=True)
    meta_path = assets_dir / "_meta.json"
    cache = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    records: dict[str, AssetRecord] = {}
    problems: list[str] = []
    for i, el in enumerate(cast, start=1):
        if "source" not in el:
            continue
        v = dict(el["source"])
        if el.get("segments"):
            v["segments"] = [{"start": s["start"], "end": s["end"]} for s in el["segments"]]
        try:
            rec = fetch_visual(0, v, ep_dir, f"cast_{el['id']}", cache)
        except FetchError as e:
            problems.append(f"cast '{el['id']}': {e}")
            continue
        rec.shot = i
        records[el["id"]] = rec
        meta_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False))
    if problems:
        raise AssetError(problems)
    return records


def fetch_all(script: dict, ep_dir: Path) -> dict[tuple[int, int], AssetRecord]:
    """Fetch (or reuse) the asset of every shot that needs one. Keys are (block id, shot number)."""
    assets_dir = ep_dir / "assets"
    assets_dir.mkdir(exist_ok=True)
    meta_path = assets_dir / "_meta.json"
    cache = json.loads(meta_path.read_text()) if meta_path.exists() else {}

    records: dict[tuple[int, int], AssetRecord] = {}
    problems: list[str] = []
    for b in script["blocks"]:
        for n, (_, v) in enumerate(block_shots(b), start=1):
            if v["type"] not in ("commons_photo", "cutout", "paper_figure", "paper_video", "manual"):
                continue
            try:
                rec = fetch_visual(b["id"], v, ep_dir, shot_stem(b["id"], n), cache)
            except FetchError as e:
                problems.append(f"block {b['id']} shot {n}: {e}")
                continue
            rec.shot = n
            records[(b["id"], n)] = rec
            meta_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False))

    if problems:
        raise AssetError(problems)
    remove_stale(assets_dir, {Path(r.path).name for r in records.values()})
    return records


def remove_stale(assets_dir: Path, keep: set[str]) -> list[str]:
    """Delete asset files no block uses any more (left over after a script edit)."""
    gone = []
    for f in assets_dir.iterdir():
        if f.is_file() and f.name[:1] == "b" and f.name not in keep and "_raw" not in f.name:
            f.unlink()
            gone.append(f.name)
    return sorted(gone)
