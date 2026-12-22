"""Fetch the real material of a storyboard's cast. A missing asset or a licence the policy does not allow
is an error, never a placeholder."""
import io
import json
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from studio import config
from studio.sources import archive, europepmc, met, pexels, wikimedia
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
    shot: int = 1       # position of the element in the storyboard's cast (1-based)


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


def transcode_video(src: Path, dest: Path, limit_s: float | None = None) -> tuple[int, int, int]:
    """Re-encode to silent H.264 at the project frame rate. Returns (width, height, duration_ms).
    `limit_s`: keep only the first seconds (a long archive film whose storyboard uses its start)."""
    run = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), *(["-t", f"{limit_s:.3f}"] if limit_s else []), "-an",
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


def extract_sound(src: Path, dest: Path, limit_s: float | None = None) -> bool:
    """The film's own sound track as a 48 kHz stereo WAV beside its silent picture (an archive narrator,
    the crowd, the fire). False, and no file, when the film is silent."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                            "-of", "csv=p=0", str(src)], capture_output=True, text=True)
    if not probe.stdout.strip():
        dest.unlink(missing_ok=True)
        return False
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *(["-t", f"{limit_s:.3f}"] if limit_s else []),
                    "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(dest)], check=True)
    return True


def _fetch_archive(v: dict, assets_dir: Path, stem: str, allow_share_alike: bool) -> AssetRecord:
    """An Internet Archive film: its chosen derivative, made silent H.264 at the project frame rate, its sound
    kept beside it as cast_<id>.wav (when it has any). Only the
    part up to the last segment's end (plus a second) is kept, so a 12-minute film is not transcoded whole."""
    item = archive.lookup(v["target"], allow_share_alike)
    tmp = assets_dir / f"{stem}_raw{Path(item.file_name).suffix.lower()}"
    dest = assets_dir / f"{stem}.mp4"
    archive.download(item.download_url, tmp)
    until = max((s["end"] for s in v.get("segments", [])), default=None)
    try:
        w, h, dur = transcode_video(tmp, dest, until + 1 if until else None)
        extract_sound(tmp, dest.with_suffix(".wav"), until + 1 if until else None)
    finally:
        tmp.unlink(missing_ok=True)
    _check_segments(v, dur)
    return AssetRecord(0, "archive_video", v["target"], f"assets/{dest.name}", w, h, item.author, item.license,
                       item.license_url, item.page_url, credit_line(f"Internet Archive: {item.author}", item.license),
                       duration_ms=dur)


def _fetch_met(target: str, assets_dir: Path, crop: dict | None, stem: str) -> AssetRecord:
    """A Met open-access object (CC0): its primary image, shrunk to MAX_SIDE."""
    obj = met.lookup(target)
    raw = assets_dir / f"{stem}_raw.jpg"
    met.download(obj.image_url, raw)
    dest = assets_dir / f"{stem}.jpg"
    try:
        w, h = _save_image(raw.read_bytes(), dest, crop)
    finally:
        raw.unlink(missing_ok=True)
    who = f"{obj.author}, The Met" + (f" ({obj.date})" if obj.date else "")
    return AssetRecord(0, "met_object", target, f"assets/{dest.name}", w, h, obj.author, obj.license, "",
                       obj.page_url, credit_line(who, obj.license))


def _fetch_pexels(v: dict, assets_dir: Path, stem: str, size: tuple[int, int]) -> AssetRecord:
    """A Pexels photo (shrunk to MAX_SIDE) or video (the HD MP4 closest to `size`, made silent H.264)."""
    target, crop = v["target"], v.get("crop")
    if v["type"] == "pexels_video":
        item = pexels.video(target, size)
        tmp = assets_dir / f"{stem}_raw.mp4"
        dest = assets_dir / f"{stem}.mp4"
        pexels.download(item, tmp)
        try:
            w, h, dur = transcode_video(tmp, dest)
        finally:
            tmp.unlink(missing_ok=True)
        _check_segments(v, dur)
    else:
        item = pexels.photo(target)
        raw = assets_dir / f"{stem}_raw.jpg"
        pexels.download(item, raw)
        dest = assets_dir / f"{stem}.jpg"
        try:
            w, h = _save_image(raw.read_bytes(), dest, crop)
        finally:
            raw.unlink(missing_ok=True)
        dur = 0
    return AssetRecord(0, v["type"], target, f"assets/{dest.name}", w, h, item.author, item.license,
                       item.license_url, item.page_url, credit_line(f"{item.author} / Pexels", item.license),
                       duration_ms=dur)


def required_keys(cast: list[dict]) -> list[str]:
    """API keys the cast's sources need and the environment lacks, as errors with what to do."""
    if any(el.get("source", {}).get("type", "").startswith("pexels_") for el in cast):
        try:
            pexels.api_key()
        except pexels.MissingKey as e:
            return [str(e)]
    return []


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



def check_license(rec: AssetRecord, allow_share_alike: bool, allowed: frozenset[str] | None = None) -> None:
    """The licence policy, applied to every file, fetched or cached. Raises FetchError.

    `allowed` is the domain's set of licence classes (studio/domain.py); share-alike is governed by
    `allow_share_alike` alone, since a domain lists only the classes it takes without asking."""
    rank = config.license_rank(rec.license)
    if rank is None:
        raise FetchError(f"{rec.target}: licence '{rec.license}' is not allowed by the licence policy")
    cls = config.license_class(rec.license)
    if allowed is not None and rank != config.SHARE_ALIKE_RANK and cls not in allowed:
        raise FetchError(f"{rec.target}: licence '{rec.license}' ({cls}) is not allowed in this domain "
                         f"(allows {', '.join(sorted(allowed))})")
    if rank == config.PEXELS_RANK and (allowed is None or "Pexels" not in allowed):
        raise FetchError(f"{rec.target}: the Pexels License is not CC0; only a domain whose licensing lists "
                         "\"Pexels\" (stock b-roll) takes it")
    if rank == config.SHARE_ALIKE_RANK and not allow_share_alike:
        raise FetchError(f"{rec.target}: licence '{rec.license}' is share-alike, which is off by default "
                         "(risk in monetised videos); allow it for this episode with "
                         "meta.allow_share_alike in episode.json")


def _cut_out(rec: AssetRecord, ep_dir: Path) -> AssetRecord:
    """A fetched image -> the subject alone (u2net, largest shape) as PNG; the picture it came from is removed."""
    src = ep_dir / rec.path
    if src.suffix.lower() == ".mp4":
        raise FetchError(f"{rec.target}: a cutout is cut from a picture, not from a video")
    dest = src.with_suffix(".png") if src.suffix.lower() != ".png" else src.with_name(src.stem + "_cut.png")
    w, h = make_cutout(src, dest)
    if dest != src:
        src.unlink(missing_ok=True)
    rec.path, rec.width, rec.height, rec.type = str(dest.relative_to(ep_dir)), w, h, "cutout"
    return rec


def fetch_visual(block_id: int, v: dict, ep_dir: Path, stem: str, cache: dict,
                 allow_share_alike: bool = config.ALLOW_SHARE_ALIKE,
                 allowed: frozenset[str] | None = None, cutout: bool = False,
                 size: tuple[int, int] = (1080, 1920)) -> AssetRecord:
    """Fetch one file (or reuse it from `cache`, which is updated). Raises FetchError.

    `cutout`: the storyboard element is a cutout, so the picture (from Commons, a paper or manual/) is cut
    from its background with u2net. A Commons photo uses the type `cutout` the script visuals already know."""
    assets_dir = ep_dir / "assets"
    if cutout and v["type"] == "commons_photo":
        v = {**v, "type": "cutout"}
    vt = v["type"]
    crop = v.get("crop")
    key = f"{stem}|{vt}|{v['target']}|{json.dumps(crop, sort_keys=True)}" + ("|cutout" if cutout and vt != "cutout" else "")
    if "segments" in v:
        key += "|" + json.dumps(v["segments"], sort_keys=True)
    if vt == "pexels_video":
        key += f"|{size[0]}x{size[1]}"   # the file is chosen for the frame size
    hit = cache.get(key)
    if hit and (ep_dir / hit["path"]).exists():
        rec = AssetRecord(**hit)
        check_license(rec, allow_share_alike, allowed)
        return rec
    print(f"[assets] {stem} {vt}: {v['target']}")
    if vt in ("commons_photo", "cutout"):
        rec = _fetch_commons(block_id, vt, v["target"], assets_dir, crop, stem)
    elif vt == "paper_figure":
        rec = _fetch_figure(block_id, v["target"], assets_dir, crop, stem)
    elif vt == "paper_video":
        rec = _fetch_paper_video(block_id, v, assets_dir, stem)
    elif vt == "met_object":
        rec = _fetch_met(v["target"], assets_dir, crop, stem)
    elif vt in ("pexels_photo", "pexels_video"):
        rec = _fetch_pexels(v, assets_dir, stem, size)
    elif vt == "archive_video":
        rec = _fetch_archive(v, assets_dir, stem, allow_share_alike)
    elif vt == "manual":
        rec = _manual(block_id, v, ep_dir, assets_dir, stem)
    else:
        raise FetchError(f"unknown source type {vt}")
    if cutout and rec.type != "cutout":
        rec = _cut_out(rec, ep_dir)
    check_license(rec, allow_share_alike, allowed)
    cache[key] = asdict(rec)
    return rec


def fetch_cast(cast: list[dict], ep_dir: Path,
               allow_share_alike: bool = config.ALLOW_SHARE_ALIKE,
               allowed: frozenset[str] | None = None, fmt: str = "short_9x16") -> dict[str, AssetRecord]:
    """Assets of a storyboard's cast (prints and footage), keyed by element id. Files are cast_<id>.*

    `fmt` is the frame format: stock video is chosen for its size. A source that needs an API key the
    environment lacks (Pexels) stops the whole fetch before any download."""
    missing = required_keys(cast)
    if missing:
        raise AssetError(missing)
    size = (config.FORMATS[fmt]["width"], config.FORMATS[fmt]["height"])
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
            rec = fetch_visual(0, v, ep_dir, f"cast_{el['id']}", cache, allow_share_alike, allowed,
                               cutout=el["kind"] == "cutout", size=size)
        except FetchError as e:
            problems.append(f"cast '{el['id']}': {e}")
            continue
        rec.shot = i
        records[el["id"]] = rec
        meta_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False))
    if problems:
        raise AssetError(problems)
    return records
