"""The Metropolitan Museum of Art Collection API: open-access (public-domain, CC0) objects with their images.

    https://collectionapi.metmuseum.org/public/collection/v1.1/search?q=...&hasImages=true&isPublicDomain=true&limit=..&offset=0
    https://collectionapi.metmuseum.org/public/collection/v1/objects/<id>

The v1 search (all matching ids in one reply) was retired on 2026-10-01 (HTTP 410); v1.1 is paginated with
limit/offset and returns {"total", "objectIDs"}. Objects stay on v1.

No API key. Only objects with isPublicDomain true and a primaryImage are used: the Met releases those under CC0.
API replies and images are kept in .cache/met/ (config.MET_CACHE), so a rebuild makes no request.
"""
import io
import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json

API = "https://collectionapi.metmuseum.org/public/collection/v1"
SEARCH = "https://collectionapi.metmuseum.org/public/collection/v1.1/search"   # v1/search: 410 since 2026-10-01
HOSTS = ("collectionapi.metmuseum.org", "images.metmuseum.org")
LICENSE = "CC0"
UNKNOWN_ARTIST = "Unknown artist"
MIN_INTERVAL = 0.1       # the Met asks for at most 80 requests a second
MAX_SIDE = config.THUMB_ABOVE   # the downloaded original is scaled down to this on its longer side (Pillow)
JPEG_QUALITY = 92


@dataclass
class MetObject:
    object_id: int
    title: str
    author: str
    date: str
    page_url: str
    license: str
    image_url: str           # primaryImage (the original); download() scales it to MAX_SIDE


def _cached_json(kind: str, url: str, params: dict | None = None, keep=lambda data: True) -> dict:
    path = diskcache.path(config.MET_CACHE, kind, json.dumps([url, params or {}], sort_keys=True), ".json")
    if path.exists():
        return json.loads(path.read_text())
    data = get_json(url, params=params, min_interval=MIN_INTERVAL)
    if keep(data):
        diskcache.write_atomic(path, json.dumps(data).encode())
    return data


def _check_host(url: str) -> None:
    host = url.split("/")[2] if "://" in url else ""
    if host not in HOSTS:
        raise FetchError(f"{url}: not a Met host ({', '.join(HOSTS)}); PLAN.md 5 lists the hosts we may call")


def parse_object(data: dict) -> MetObject:
    """One object record -> MetObject. Raises FetchError unless it is public domain with a primary image."""
    oid = data.get("objectID", "?")
    if data.get("isPublicDomain") is not True:
        raise FetchError(f"Met object {oid}: not public domain (isPublicDomain is not true); not usable")
    original = (data.get("primaryImage") or "").strip()
    if not original:
        raise FetchError(f"Met object {oid}: no primary image")
    return MetObject(
        object_id=int(oid), title=(data.get("title") or "").strip() or f"Met object {oid}",
        author=(data.get("artistDisplayName") or "").strip() or UNKNOWN_ARTIST,
        date=(data.get("objectDate") or "").strip(), page_url=(data.get("objectURL") or "").strip(),
        license=LICENSE, image_url=original)


def _object(object_id: int | str) -> dict:
    data = _cached_json("objects", f"{API}/objects/{int(object_id)}",
                        keep=lambda d: bool(d.get("objectID")))
    if not data.get("objectID"):
        raise FetchError(f"Met object {object_id}: not found")
    return data


def object_record(object_id: int | str) -> dict:
    """The object's full record (title, artist, dates, medium, inscription...), from the cache or the Met."""
    return _object(object_id)


def cached_object(object_id: int | str) -> dict | None:
    """The object's record if it is in .cache/met/, else None. Never calls the network (offline checks)."""
    path = diskcache.path(config.MET_CACHE, "objects", json.dumps([f"{API}/objects/{int(object_id)}", {}],
                                                                  sort_keys=True), ".json")
    return json.loads(path.read_text()) if path.exists() else None


def lookup(object_id: int | str) -> MetObject:
    """Title, artist, date, object page, licence (CC0) and the original image URL for one object."""
    return parse_object(_object(object_id))


def search(query: str, limit: int = 10) -> list[MetObject]:
    """Public-domain objects with an image for a query, in the Met's order. Used by find_assets."""
    found = _cached_json("search", SEARCH,
                         {"q": query, "hasImages": "true", "isPublicDomain": "true", "limit": limit * 3, "offset": 0},
                         keep=lambda d: "objectIDs" in d)
    out: list[MetObject] = []
    for oid in (found.get("objectIDs") or [])[: limit * 3]:
        try:
            out.append(parse_object(_object(oid)))
        except FetchError:
            continue
        if len(out) == limit:
            break
    return out


def shrink(data: bytes, max_side: int = MAX_SIDE) -> bytes:
    """The image scaled down (Lanczos) so its longer side is at most max_side, as JPEG; smaller ones unchanged.
    primaryImageSmall is only ~500-600 px, too small for a print in a 16:9 frame, so the original is fetched and
    scaled here (PLAN.md 10, 2026-12-16)."""
    img = Image.open(io.BytesIO(data))
    if max(img.size) <= max_side:
        return data
    img.thumbnail((max_side, max_side), Image.LANCZOS)
    out = io.BytesIO()
    img.convert("RGB").save(out, "JPEG", quality=JPEG_QUALITY, optimize=True)
    return out.getvalue()


def download(url: str, dest: Path) -> None:
    """The image at `url` (a Met image host only) to `dest`, at most MAX_SIDE px, through the disk cache (the
    scaled file is what is cached)."""
    _check_host(url)
    cached = diskcache.path(config.MET_CACHE, "files", f"{url}|{MAX_SIDE}", ".jpg")
    if not cached.exists():
        resp = get(url, timeout=180, min_interval=MIN_INTERVAL)
        if not resp.headers.get("content-type", "").startswith("image/"):
            raise FetchError(f"{url}: download did not return an image")
        try:
            data = shrink(resp.content)
        except Exception as e:
            raise FetchError(f"{url}: not a readable image ({e})") from e
        diskcache.write_atomic(cached, data)
    dest.write_bytes(cached.read_bytes())
