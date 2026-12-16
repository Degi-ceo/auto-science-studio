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
PROBE_BYTES = 65536      # enough of a JPEG for its size, read with a Range request


@dataclass
class MetObject:
    object_id: int
    title: str
    author: str
    date: str
    page_url: str
    license: str
    image_url: str           # primaryImage, or primaryImageSmall when the original is wider than THUMB_ABOVE
    width: int = 0           # of the original, when its header could be read (0: not known)
    height: int = 0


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


def probe_size(url: str) -> tuple[int, int]:
    """Width and height of an image from its first bytes (HTTP Range), cached; (0, 0) when the header does
    not tell (the caller then takes the original, which assets.py shrinks to MAX_SIDE)."""
    _check_host(url)
    path = diskcache.path(config.MET_CACHE, "size", url, ".json")
    if path.exists():
        w, h = json.loads(path.read_text())
        return w, h
    resp = get(url, headers={"Range": f"bytes=0-{PROBE_BYTES - 1}"}, ok=(200, 206), min_interval=MIN_INTERVAL)
    try:
        w, h = Image.open(io.BytesIO(resp.content[:PROBE_BYTES])).size
    except Exception:
        return 0, 0
    diskcache.write_atomic(path, json.dumps([w, h]).encode())
    return w, h


def parse_object(data: dict, size: tuple[int, int] = (0, 0)) -> MetObject:
    """One object record -> MetObject. Raises FetchError unless it is public domain with a primary image."""
    oid = data.get("objectID", "?")
    if data.get("isPublicDomain") is not True:
        raise FetchError(f"Met object {oid}: not public domain (isPublicDomain is not true); not usable")
    original = (data.get("primaryImage") or "").strip()
    if not original:
        raise FetchError(f"Met object {oid}: no primary image")
    small = (data.get("primaryImageSmall") or "").strip()
    width, height = size
    url = small if width > config.THUMB_ABOVE and small else original
    return MetObject(
        object_id=int(oid), title=(data.get("title") or "").strip() or f"Met object {oid}",
        author=(data.get("artistDisplayName") or "").strip() or UNKNOWN_ARTIST,
        date=(data.get("objectDate") or "").strip(), page_url=(data.get("objectURL") or "").strip(),
        license=LICENSE, image_url=url, width=width, height=height)


def _object(object_id: int | str) -> dict:
    data = _cached_json("objects", f"{API}/objects/{int(object_id)}",
                        keep=lambda d: bool(d.get("objectID")))
    if not data.get("objectID"):
        raise FetchError(f"Met object {object_id}: not found")
    return data


def lookup(object_id: int | str, probe: bool = True) -> MetObject:
    """Title, artist, date, object page, licence (CC0) and the image URL to download for one object."""
    data = _object(object_id)
    size = probe_size(data["primaryImage"]) if probe and data.get("primaryImage") and \
        data.get("isPublicDomain") is True else (0, 0)
    return parse_object(data, size)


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


def download(url: str, dest: Path) -> None:
    """The image at `url` (a Met image host only) to `dest`, through the disk cache."""
    _check_host(url)
    cached = diskcache.path(config.MET_CACHE, "files", url, Path(url.split("?")[0]).suffix.lower() or ".jpg")
    if not cached.exists():
        resp = get(url, timeout=180, min_interval=MIN_INTERVAL)
        if not resp.headers.get("content-type", "").startswith("image/"):
            raise FetchError(f"{url}: download did not return an image")
        diskcache.write_atomic(cached, resp.content)
    dest.write_bytes(cached.read_bytes())
