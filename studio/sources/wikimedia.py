"""Wikimedia Commons: fetch a file by its exact title, with licence and author."""
import html
import json
import re
from dataclasses import dataclass
from pathlib import Path

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json

API = "https://commons.wikimedia.org/w/api.php"
_META = "LicenseShortName|LicenseUrl|Artist|Credit|AttributionRequired"


@dataclass
class CommonsFile:
    title: str
    width: int
    height: int
    download_url: str
    page_url: str
    author: str
    license: str
    license_url: str
    license_rank: int | None



def dedupe(text: str) -> str:
    """Commons templates often render the author twice ("Unknown author Unknown author")."""
    m = re.fullmatch(r"(.+?)\s+\1", text.strip())
    return m.group(1) if m else text

def clean_html(value: str | None) -> str:
    """Commons metadata fields contain HTML; return plain single-line text."""
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_page(page: dict, thumb: bool = False) -> CommonsFile:
    """Turn one page of an imageinfo API response into a CommonsFile. An original wider than THUMB_ABOVE is taken
    as the THUMB_WIDTH thumbnail the query asked for; a narrower one as the original file."""
    title = page.get("title", "?")
    infos = page.get("imageinfo")
    if not infos:
        raise FetchError(f"{title}: file not found on Wikimedia Commons")
    info = infos[0]
    meta = {k: v.get("value", "") for k, v in info.get("extmetadata", {}).items()}
    author = dedupe(clean_html(meta.get("Artist")) or clean_html(meta.get("Credit")))
    license_name = clean_html(meta.get("LicenseShortName"))
    width, height = int(info.get("width") or 0), int(info.get("height") or 0)
    url = info.get("url") or ""
    if (thumb or width > config.THUMB_ABOVE) and "/thumb/" in (info.get("thumburl") or ""):
        width, height = int(info.get("thumbwidth") or 0), int(info.get("thumbheight") or 0)
        url = info["thumburl"]
    return CommonsFile(
        title=title,
        width=width,
        height=height,
        download_url=url,
        page_url=info.get("descriptionurl") or "",
        author=author,
        license=license_name,
        license_url=meta.get("LicenseUrl", ""),
        license_rank=config.license_rank(license_name),
    )


def check_usable(f: CommonsFile) -> None:
    if not f.license:
        raise FetchError(f"{f.title}: no machine-readable licence; check the file page by hand")
    if f.license_rank is None:
        raise FetchError(f"{f.title}: licence '{f.license}' is not allowed by the licence policy")
    if not f.author:
        raise FetchError(f"{f.title}: no author recorded; check the file page by hand")
    if not f.download_url:
        raise FetchError(f"{f.title}: no download URL")


# --- disk cache (.cache/wikimedia/) -------------------------------------------------------------------
# API replies and downloaded files are kept on disk, so a rebuild or a second episode with the same picture makes
# no request at all. A reply is cached only when every page in it was found. Delete the folder to refresh.

def _cache_path(kind: str, key: str, suffix: str) -> Path:
    return diskcache.path(config.WIKIMEDIA_CACHE, kind, key, suffix)


_write_atomic = diskcache.write_atomic


def _require_contact() -> None:
    """Wikimedia's User-Agent policy asks for a way to reach the operator; without one we do not call them."""
    if not config.CONTACT:
        raise FetchError("STUDIO_CONTACT is not set: Wikimedia's User-Agent policy needs an e-mail address or web "
                         "page of the operator in every request. Set it in .env (see .env.example).")


# Wikimedia asks automated clients for these thumbnail widths (https://w.wiki/GHai). Originals on
# upload.wikimedia.org answer this cloud with HTTP 429 (Retry-After 600), so a file no wider than THUMB_ABOVE is
# fetched as the largest standard thumbnail narrower than it (PLAN.md 5; removed by mistake in PR 1, restored).
STANDARD_WIDTHS = [3840, 1920, 1280, 960, 500, 330, 250]


def _query(extra: dict, width: int | None = None) -> list[dict]:
    params = {
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": width or config.THUMB_WIDTH,
        "iiextmetadatafilter": _META, **extra,
    }
    path = _cache_path("api", json.dumps(params, sort_keys=True), ".json")
    if path.exists():
        return list(json.loads(path.read_text()).get("query", {}).get("pages", {}).values())
    _require_contact()
    data = get_json(API, params=params)
    pages = list(data.get("query", {}).get("pages", {}).values())
    if pages and all(p.get("imageinfo") for p in pages):
        _write_atomic(path, json.dumps(data).encode())
    return pages


# what a claim about a file may be checked against (studio/facts.py): more fields than an asset lookup needs
_FACTS_META = "ImageDescription|ObjectName|DateTimeOriginal|DateTime|Artist|Credit|LicenseShortName|Categories"


def file_metadata(title: str, offline: bool = False) -> dict[str, str] | None:
    """The file page's description, object name, date, author, credit, licence and categories, as plain text.
    Cached in .cache/wikimedia/api like every query; offline, None when it is not cached."""
    params = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata",
              "iiextmetadatafilter": _FACTS_META, "titles": title}
    path = _cache_path("api", json.dumps(params, sort_keys=True), ".json")
    if path.exists():
        data = json.loads(path.read_text())
    elif offline:
        return None
    else:
        _require_contact()
        data = get_json(API, params=params)
    pages = list(data.get("query", {}).get("pages", {}).values())
    if not pages or not pages[0].get("imageinfo"):
        raise FetchError(f"{title}: file not found on Wikimedia Commons")
    if not path.exists():
        _write_atomic(path, json.dumps(data).encode())
    meta = pages[0]["imageinfo"][0].get("extmetadata", {})
    return {k: clean_html(v.get("value", "")) for k, v in meta.items()}


def lookup(title: str) -> CommonsFile:
    pages = _query({"titles": title})
    if not pages:
        raise FetchError(f"{title}: file not found on Wikimedia Commons")
    info = (pages[0].get("imageinfo") or [{}])[0]
    f = parse_page(pages[0], thumb="/thumb/" in (info.get("thumburl") or ""))   # a real thumbnail: always take it
    if "/thumb/" not in f.download_url:
        # the original itself (not wider than THUMB_ABOVE, or Commons answered "thumbnail_unscaled"): ask for the
        # largest standard thumbnail below it; originals answer this cloud with 429
        for w in [w for w in STANDARD_WIDTHS if w < int(info.get("width") or 0) and w != config.THUMB_WIDTH][:2]:
            again = _query({"titles": title}, width=w)
            if again and "/thumb/" in ((again[0].get("imageinfo") or [{}])[0].get("thumburl") or ""):
                return parse_page(again[0], thumb=True)
    return f


def search(query: str, limit: int = 8, allow_share_alike: bool = config.ALLOW_SHARE_ALIKE) -> list[CommonsFile]:
    """Candidates for a search query, best licence first. Used by find_assets only."""
    pages = _query({
        "generator": "search", "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6, "gsrlimit": min(limit * 3, 50),
    })
    out = []
    for page in sorted(pages, key=lambda p: p.get("index", 0)):
        try:
            f = parse_page(page)
        except FetchError:
            continue
        if f.license_rank is None or not f.author:
            continue
        if f.license_rank == config.SHARE_ALIKE_RANK and not allow_share_alike:
            continue
        original_width = page["imageinfo"][0].get("width", 0)
        if original_width < config.MIN_IMAGE_WIDTH:
            continue
        out.append(f)
    out.sort(key=lambda f: f.license_rank)
    return out[:limit]


def download(f: CommonsFile, dest: Path) -> None:
    check_usable(f)
    cached = _cache_path("files", f.download_url, Path(f.download_url.split("?")[0]).suffix.lower())
    if not cached.exists():
        _require_contact()
        resp = get(f.download_url, timeout=120)
        if not resp.headers.get("content-type", "").startswith("image/"):
            raise FetchError(f"{f.title}: download did not return an image")
        _write_atomic(cached, resp.content)
    dest.write_bytes(cached.read_bytes())
