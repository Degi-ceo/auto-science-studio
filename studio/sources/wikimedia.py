"""Wikimedia Commons: fetch a file by its exact title, with licence and author."""
import html
import re
from dataclasses import dataclass
from pathlib import Path

from studio import config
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


def parse_page(page: dict) -> CommonsFile:
    """Turn one page of an imageinfo API response into a CommonsFile."""
    title = page.get("title", "?")
    infos = page.get("imageinfo")
    if not infos:
        raise FetchError(f"{title}: file not found on Wikimedia Commons")
    info = infos[0]
    meta = {k: v.get("value", "") for k, v in info.get("extmetadata", {}).items()}
    author = dedupe(clean_html(meta.get("Artist")) or clean_html(meta.get("Credit")))
    license_name = clean_html(meta.get("LicenseShortName"))
    return CommonsFile(
        title=title,
        width=int(info.get("thumbwidth") or info.get("width") or 0),
        height=int(info.get("thumbheight") or info.get("height") or 0),
        download_url=info.get("thumburl") or info.get("url") or "",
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


# Wikimedia asks automated clients to use these thumbnail widths (https://w.wiki/GHai).
# Originals on upload.wikimedia.org are rate-limited hard, so we always fetch a scaled thumbnail.
STANDARD_WIDTHS = [3840, 1920, 1280, 960, 500, 330, 250]


def _query(extra: dict, width: int | None = None) -> list[dict]:
    params = {
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": width or config.THUMB_WIDTH,
        "iiextmetadatafilter": _META, **extra,
    }
    data = get_json(API, params=params)
    return list(data.get("query", {}).get("pages", {}).values())


def lookup(title: str) -> CommonsFile:
    pages = _query({"titles": title})
    if not pages:
        raise FetchError(f"{title}: file not found on Wikimedia Commons")
    f = parse_page(pages[0])
    if "/thumb/" not in f.download_url and pages[0].get("imageinfo"):
        # The original is not wider than the requested size, so the API handed back the
        # original file. Ask again for the largest standard width below it.
        original = pages[0]["imageinfo"][0].get("width", 0)
        smaller = [w for w in STANDARD_WIDTHS if w < original]
        if smaller:
            f = parse_page(_query({"titles": title}, width=smaller[0])[0])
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
    resp = get(f.download_url, timeout=120)
    if not resp.headers.get("content-type", "").startswith("image/"):
        raise FetchError(f"{f.title}: download did not return an image")
    dest.write_bytes(resp.content)
