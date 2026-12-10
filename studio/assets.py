"""Fetch every visual asset a script needs. A missing asset is an error, never a placeholder."""
import io
import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

from PIL import Image, ImageFilter

from studio.sources import europepmc, wikimedia
from studio.sources.http import FetchError

MAX_SIDE = 2400
OUTLINE_PX = 6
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
    citation: str = ""  # paper figures only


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


def make_cutout(src: Path, dest: Path) -> tuple[int, int]:
    """Remove the background and add a white sticker outline."""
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
    fg = fg.crop(fg.getbbox())
    pad = OUTLINE_PX * 3
    canvas = Image.new("RGBA", (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(fg, (pad, pad))
    grown = canvas.getchannel("A").filter(ImageFilter.MaxFilter(OUTLINE_PX * 2 + 1))
    outline = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    outline.putalpha(grown)
    out = Image.alpha_composite(outline, canvas)
    out.save(dest, "PNG")
    return out.size


def _fetch_commons(block_id: int, vtype: str, target: str, assets_dir: Path,
                   crop: dict | None = None) -> AssetRecord:
    f = wikimedia.lookup(target)
    raw = assets_dir / f"b{block_id:02d}_raw.jpg"
    wikimedia.download(f, raw)
    try:
        if vtype == "cutout":
            dest = assets_dir / f"b{block_id:02d}.png"
            w, h = make_cutout(raw, dest)
        else:
            dest = assets_dir / f"b{block_id:02d}.jpg"
            w, h = _save_image(raw.read_bytes(), dest, crop)
    finally:
        raw.unlink(missing_ok=True)
    return AssetRecord(block_id, vtype, target, f"assets/{dest.name}", w, h, f.author, f.license,
                       f.license_url, f.page_url, credit_line(f.author, f.license))


def _fetch_figure(block_id: int, target: str, assets_dir: Path, crop: dict | None = None) -> AssetRecord:
    pmcid, filename = target.split("/", 1)
    art = europepmc.get_article(pmcid)
    dest = assets_dir / f"b{block_id:02d}.jpg"
    tmp = assets_dir / f"b{block_id:02d}_raw"
    europepmc.fetch_figure(pmcid, filename, tmp)
    w, h = _save_image(tmp.read_bytes(), dest, crop)
    tmp.unlink()
    url = f"https://europepmc.org/article/PMC/{pmcid}"
    return AssetRecord(block_id, "paper_figure", target, f"assets/{dest.name}", w, h, art.authors,
                       art.license, "", url, credit_line(art.short_citation, art.license, 80),
                       citation=art.short_citation)


def _manual(block_id: int, visual: dict, ep_dir: Path, assets_dir: Path) -> AssetRecord:
    src = ep_dir / "manual" / visual["target"]
    if not src.is_file():
        raise FetchError(f"manual file not found: manual/{visual['target']}")
    dest = assets_dir / f"b{block_id:02d}{src.suffix.lower()}"
    shutil.copyfile(src, dest)
    w, h = Image.open(dest).size
    return AssetRecord(block_id, "manual", visual["target"], f"assets/{dest.name}", w, h,
                       visual["credit"], visual["license"], "", "",
                       credit_line(visual["credit"], visual["license"]))


def fetch_all(script: dict, ep_dir: Path) -> dict[int, AssetRecord]:
    """Fetch (or reuse) the asset of every block that needs one."""
    assets_dir = ep_dir / "assets"
    assets_dir.mkdir(exist_ok=True)
    meta_path = assets_dir / "_meta.json"
    cache = json.loads(meta_path.read_text()) if meta_path.exists() else {}

    records: dict[int, AssetRecord] = {}
    problems: list[str] = []
    for b in script["blocks"]:
        v = b["visual"]
        vt = v["type"]
        if vt not in ("commons_photo", "cutout", "paper_figure", "manual"):
            continue
        crop = v.get("crop")
        key = f"{b['id']}|{vt}|{v['target']}|{json.dumps(crop, sort_keys=True)}"
        hit = cache.get(key)
        if hit and (ep_dir / hit["path"]).exists():
            records[b["id"]] = AssetRecord(**hit)
            continue
        print(f"[assets] block {b['id']:02d} {vt}: {v['target']}")
        try:
            if vt in ("commons_photo", "cutout"):
                rec = _fetch_commons(b["id"], vt, v["target"], assets_dir, crop)
            elif vt == "paper_figure":
                rec = _fetch_figure(b["id"], v["target"], assets_dir, crop)
            else:
                rec = _manual(b["id"], v, ep_dir, assets_dir)
        except FetchError as e:
            problems.append(f"block {b['id']}: {e}")
            continue
        records[b["id"]] = rec
        cache[key] = asdict(rec)
        meta_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False))

    if problems:
        raise AssetError(problems)
    return records
