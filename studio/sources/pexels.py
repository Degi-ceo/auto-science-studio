"""Pexels: stock photos and videos (Pexels License: free to use, no attribution required, not CC0).

    https://api.pexels.com/v1/search?query=...&orientation=portrait     photos
    https://api.pexels.com/videos/search?query=...&orientation=portrait  videos
    https://api.pexels.com/v1/photos/<id>, https://api.pexels.com/videos/videos/<id>

Needs PEXELS_API_KEY (in .env, see .env.example); it goes in the Authorization header only and is never printed.
Without it any use of Pexels is an error. Only domains whose visual_policy allows stock b-roll take Pexels
(domains/*.json). API replies (keyed without the key) and files are kept in .cache/pexels/ (config.PEXELS_CACHE).
"""
import json
import os
from dataclasses import dataclass
from pathlib import Path

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json

API = "https://api.pexels.com"
HOSTS = ("api.pexels.com", "images.pexels.com", "videos.pexels.com")
LICENSE = "Pexels License"
LICENSE_URL = "https://www.pexels.com/license/"
ORIENTATIONS = ("portrait", "landscape", "square")
KEY_HELP = ("PEXELS_API_KEY is not set: Pexels needs an API key (free at https://www.pexels.com/api/). "
            "Put PEXELS_API_KEY=<key> in .env (see .env.example), or use another source.")


class MissingKey(FetchError):
    pass


@dataclass
class PexelsItem:
    kind: str                # "photo" | "video"
    item_id: int
    author: str
    page_url: str
    license: str
    license_url: str
    download_url: str        # photo: the original; video: the chosen MP4 file
    width: int
    height: int
    duration_s: int = 0
    alt: str = ""


def api_key() -> str:
    key = os.getenv("PEXELS_API_KEY", "").strip()
    if not key:
        raise MissingKey(KEY_HELP)
    return key


def orientation_of(fmt: str) -> str:
    return "portrait" if fmt == "short_9x16" else "landscape"


def _check_host(url: str) -> None:
    host = url.split("/")[2] if "://" in url else ""
    if host not in HOSTS:
        raise FetchError(f"{url}: not a Pexels host ({', '.join(HOSTS)}); PLAN.md 5 lists the hosts we may call")


def _api(path: str, params: dict | None = None) -> dict:
    """GET an API path through the disk cache. The key is checked first: no key, no Pexels, even cached."""
    key = api_key()
    cached = diskcache.path(config.PEXELS_CACHE, "api", json.dumps([path, params or {}], sort_keys=True), ".json")
    if cached.exists():
        return json.loads(cached.read_text())
    data = get_json(f"{API}{path}", params=params, headers={"Authorization": key}, min_interval=0.5)
    diskcache.write_atomic(cached, json.dumps(data).encode())
    return data


def pick_video_file(files: list[dict], target: tuple[int, int]) -> dict:
    """The HD MP4 whose size is closest to `target` (width, height). Raises FetchError when there is none."""
    hd = [f for f in files if f.get("file_type") == "video/mp4" and f.get("quality") == "hd"
          and f.get("width") and f.get("height") and f.get("link")]
    if not hd:
        raise FetchError("no HD MP4 file in this Pexels video")
    # long and short side, so a file is judged by its size (the search already asked for the orientation)
    tl, ts = max(target), min(target)
    return min(hd, key=lambda f: (abs(max(f["width"], f["height"]) - tl) + abs(min(f["width"], f["height"]) - ts),
                                  -f["width"]))


def parse_photo(p: dict) -> PexelsItem:
    src = p.get("src") or {}
    url = src.get("original") or ""
    if not url:
        raise FetchError(f"Pexels photo {p.get('id')}: no original file")
    return PexelsItem("photo", int(p["id"]), (p.get("photographer") or "").strip() or "Pexels",
                      p.get("url", ""), LICENSE, LICENSE_URL, url, int(p.get("width") or 0),
                      int(p.get("height") or 0), alt=(p.get("alt") or "").strip())


def parse_video(v: dict, target: tuple[int, int]) -> PexelsItem:
    f = pick_video_file(v.get("video_files") or [], target)
    user = v.get("user") or {}
    return PexelsItem("video", int(v["id"]), (user.get("name") or "").strip() or "Pexels", v.get("url", ""),
                      LICENSE, LICENSE_URL, f["link"], int(f["width"]), int(f["height"]),
                      duration_s=int(v.get("duration") or 0))


def _check_orientation(orientation: str) -> None:
    if orientation not in ORIENTATIONS:
        raise FetchError(f"orientation '{orientation}': use one of {', '.join(ORIENTATIONS)}")


def search_photos(query: str, orientation: str, limit: int = 10) -> list[PexelsItem]:
    _check_orientation(orientation)
    data = _api("/v1/search", {"query": query, "orientation": orientation, "per_page": min(limit, 80)})
    out = []
    for p in data.get("photos", []):
        try:
            out.append(parse_photo(p))
        except (FetchError, KeyError, ValueError):
            continue
    return out[:limit]


def search_videos(query: str, orientation: str, limit: int = 10,
                  target: tuple[int, int] | None = None) -> list[PexelsItem]:
    _check_orientation(orientation)
    target = target or ((1080, 1920) if orientation == "portrait" else (1920, 1080))
    data = _api("/videos/search", {"query": query, "orientation": orientation, "per_page": min(limit, 80)})
    out = []
    for v in data.get("videos", []):
        try:
            out.append(parse_video(v, target))
        except (FetchError, KeyError, ValueError):
            continue
    return out[:limit]


def photo(photo_id: int | str) -> PexelsItem:
    return parse_photo(_api(f"/v1/photos/{int(photo_id)}"))


def video(video_id: int | str, target: tuple[int, int]) -> PexelsItem:
    return parse_video(_api(f"/videos/videos/{int(video_id)}"), target)


def download(item: PexelsItem, dest: Path) -> None:
    """The item's file to `dest`, through the disk cache (no key needed for the file hosts)."""
    _check_host(item.download_url)
    suffix = Path(item.download_url.split("?")[0]).suffix.lower() or (".mp4" if item.kind == "video" else ".jpg")
    cached = diskcache.path(config.PEXELS_CACHE, "files", item.download_url, suffix)
    if not cached.exists():
        resp = get(item.download_url, timeout=300, min_interval=0.5)
        ctype = resp.headers.get("content-type", "")
        want = "video/" if item.kind == "video" else "image/"
        if not ctype.startswith(want):
            raise FetchError(f"Pexels {item.kind} {item.item_id}: download did not return a {item.kind}")
        diskcache.write_atomic(cached, resp.content)
    dest.write_bytes(cached.read_bytes())
