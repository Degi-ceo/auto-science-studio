"""Internet Archive: public-domain and CC BY films (newsreels, sponsored and educational films, home movies).

    https://archive.org/advancedsearch.php?q=...&fl[]=identifier&...&output=json     search
    https://archive.org/metadata/<identifier>                                      one item: licence, files
    https://archive.org/download/<identifier>/<file>   -> 302 to ia*/dn*.us|ca.archive.org (the file itself)

No API key. The licence is what the uploader set in the item's `licenseurl`; it is checked strictly here:
public domain (Public Domain Mark, the old "licenses/publicdomain"), CC0 and CC BY pass; NC and ND never;
BY-SA only with an explicit override (the episode's meta.allow_share_alike); no licenseurl is no licence.
The Archive does not check what uploaders claim: open uploads hold feature films and platform rips marked
"CC0" or "CC BY" by whoever uploaded them. So search() looks only in curated collections (TRUSTED_COLLECTIONS:
the Prelinger Archives, Universal Newsreels, FedFlix) unless asked for any collection, re-uploads of platform
videos are refused outright, and a human still looks at the item page before release (PLAN.md 10, 2026-12-17).

A film is used through one derivative file: MP4 first, then WebM or Ogg, preferably 720-1080 px high, never
over MAX_BYTES. API replies and files are kept in .cache/archive/ (config.ARCHIVE_CACHE).
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from studio import config
from studio.sources import diskcache
from studio.sources.http import FetchError, get, get_json

SEARCH = "https://archive.org/advancedsearch.php"
METADATA = "https://archive.org/metadata"
DOWNLOAD = "https://archive.org/download"
# archive.org itself, and the storage servers a /download/ URL redirects to (PLAN.md 5)
HOST_RX = re.compile(r"^(archive\.org|(ia|dn)\d+\.(us|ca)\.archive\.org)$")
MIN_INTERVAL = 1.0
MAX_BYTES = 150 * 1024 * 1024
PREFERRED_HEIGHT = (720, 1080)
VIDEO_SUFFIXES = (".mp4", ".webm", ".ogv")
# search filter: only items whose licenceurl can pass (the exact check is in licence_of)
LICENSE_FILTER = r"licenseurl:(*publicdomain* OR *licenses\/by\/*)"
LICENSE_FILTER_SA = r"licenseurl:(*publicdomain* OR *licenses\/by\/* OR *licenses\/by-sa\/*)"
# re-uploads of platform videos (YouTube rips and the like): the licence is the uploader's claim about someone
# else's video, so they are refused whatever licenseurl says
REUPLOAD_RX = re.compile(r"(youtube|youtu\.be|\byt\b|yt-|ytdl|videoplayback|tiktok|vimeo|instagram|facebook|twitter)", re.I)
# curated collections whose licences are checked by the collection, not claimed by an anonymous uploader
TRUSTED_COLLECTIONS = ("prelinger", "universal_newsreels", "FedFlix")
YEAR_RX = re.compile(r"^(1[89]\d|20\d)(\d|0s)$")       # 1925 or 1920s


@dataclass
class ArchiveItem:
    identifier: str
    title: str
    author: str
    date: str
    page_url: str
    license: str             # short name for the licence policy: "Public Domain", "CC0", "CC BY 4.0", ...
    license_url: str
    file_name: str           # the chosen video file
    download_url: str
    width: int
    height: int
    size: int
    duration_s: float
    collections: tuple[str, ...] = ()

    @property
    def trusted(self) -> bool:
        return any(c in TRUSTED_COLLECTIONS for c in self.collections)


def licence_of(url: str | None, allow_share_alike: bool = False) -> str:
    """The item's licenseurl -> a short licence name the policy knows. Raises FetchError for anything else."""
    u = (url or "").strip().lower()
    if not u:
        raise FetchError("no licence (licenseurl is empty); not usable")
    if "creativecommons.org" not in u:
        raise FetchError(f"licence {url}: not a Creative Commons or public-domain licence; not usable")
    if "/publicdomain/zero/" in u:
        return "CC0"
    if "/publicdomain/mark/" in u or "/licenses/publicdomain" in u:
        return "Public Domain"
    m = re.search(r"/licenses/([a-z-]+)/(\d(?:\.\d)?)?", u)
    if not m:
        raise FetchError(f"licence {url}: not recognised; not usable")
    kind, version = m.group(1), m.group(2) or ""
    if "nc" in kind.split("-") or "nd" in kind.split("-"):
        raise FetchError(f"licence {url}: non-commercial or no-derivatives ({kind.upper()}); not usable")
    if kind == "by":
        return f"CC BY {version}".strip()
    if kind == "by-sa":
        if not allow_share_alike:
            raise FetchError(f"licence {url}: share-alike (CC BY-SA), off unless the episode sets "
                             "meta.allow_share_alike")
        return f"CC BY-SA {version}".strip()
    raise FetchError(f"licence {url}: {kind} is not allowed")


def _int(v) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def _length(v) -> float:
    """A file's length: seconds, or "mm:ss" / "h:mm:ss"."""
    if v is None:
        return 0.0
    s = str(v)
    if ":" in s:
        total = 0.0
        for part in s.split(":"):
            total = total * 60 + float(part or 0)
        return total
    try:
        return float(s)
    except ValueError:
        return 0.0


def pick_file(files: list[dict]) -> dict:
    """The best video derivative: no larger than MAX_BYTES; 720-1080 px high first, then below 720, then above
    1080; between 720 and 1080 MP4 before WebM before Ogg, then the larger; below 720 the larger first (an old
    newsreel is often a 320 px MP4 next to a 400 px Ogg), then the container; above 1080 the smaller. Raises
    FetchError when none fits."""
    videos = [f for f in files
              if (f.get("name") or "").lower().endswith(VIDEO_SUFFIXES) and not (f.get("name") or "").startswith("__")]
    if not videos:
        raise FetchError("no MP4, WebM or Ogg video file in this item")
    small = [f for f in videos if 0 < _int(f.get("size")) <= MAX_BYTES]
    if not small:
        biggest = min(_int(f.get("size")) for f in videos) / 1024 / 1024
        raise FetchError(f"every video file is over {MAX_BYTES // 1024 // 1024} MB (smallest {biggest:.0f} MB)")
    lo, hi = PREFERRED_HEIGHT

    def rank(f):
        h = _int(f.get("height"))
        band = 0 if lo <= h <= hi else 1 if h < lo else 2
        suffix = VIDEO_SUFFIXES.index(Path(f["name"].lower()).suffix)
        if band == 1:
            return (band, -h, suffix, _int(f.get("size")))
        return (band, suffix, -h if band < 2 else h, _int(f.get("size")))
    return min(small, key=rank)


def parse_item(identifier: str, data: dict, allow_share_alike: bool = False) -> ArchiveItem:
    """One /metadata reply -> ArchiveItem. Raises FetchError for a missing item, a licence that does not pass,
    or no usable video file."""
    meta = data.get("metadata") or {}
    if not meta:
        raise FetchError(f"Internet Archive item {identifier}: not found")
    if meta.get("mediatype") not in (None, "movies"):
        raise FetchError(f"Internet Archive item {identifier}: a {meta.get('mediatype')} item, not a film")
    if REUPLOAD_RX.search(f"{identifier} {meta.get('title') or ''} {meta.get('source') or ''}"):
        raise FetchError(f"Internet Archive item {identifier}: a re-upload of a platform video; its licence is "
                         "the uploader's claim, not the author's; not usable")
    try:
        lic = licence_of(meta.get("licenseurl"), allow_share_alike)
    except FetchError as e:
        raise FetchError(f"Internet Archive item {identifier}: {e}") from None
    try:
        f = pick_file(data.get("files") or [])
    except FetchError as e:
        raise FetchError(f"Internet Archive item {identifier}: {e}") from None

    def text(v):
        return (", ".join(v) if isinstance(v, list) else (v or "")).strip()
    return ArchiveItem(
        identifier=identifier, title=text(meta.get("title")) or identifier,
        author=text(meta.get("creator")) or text(meta.get("publisher")) or "Unknown",
        date=text(meta.get("date")) or text(meta.get("year")),
        page_url=f"https://archive.org/details/{identifier}", license=lic, license_url=meta["licenseurl"],
        file_name=f["name"], download_url=f"{DOWNLOAD}/{identifier}/{quote(f['name'])}",
        width=_int(f.get("width")), height=_int(f.get("height")), size=_int(f.get("size")),
        duration_s=_length(f.get("length")),
        collections=tuple(meta["collection"] if isinstance(meta.get("collection"), list)
                          else [meta["collection"]] if meta.get("collection") else []))


def _cached_json(kind: str, url: str, params: dict | None, keep) -> dict:
    path = diskcache.path(config.ARCHIVE_CACHE, kind, json.dumps([url, params or {}], sort_keys=True), ".json")
    if path.exists():
        return json.loads(path.read_text())
    data = get_json(url, params=params, min_interval=MIN_INTERVAL)
    if keep(data):
        diskcache.write_atomic(path, json.dumps(data).encode())
    return data


def lookup(identifier: str, allow_share_alike: bool = False) -> ArchiveItem:
    """Title, creator, date, item page, checked licence and the chosen video file of one item."""
    if not re.fullmatch(r"[A-Za-z0-9._-]+", identifier or ""):
        raise FetchError(f"'{identifier}': not an Internet Archive identifier")
    data = _cached_json("metadata", f"{METADATA}/{identifier}", None, keep=lambda d: bool(d.get("metadata")))
    return parse_item(identifier, data, allow_share_alike)


def search_query(query: str, allow_share_alike: bool = False, use_years: bool = True,
                 any_collection: bool = False) -> str:
    """The advancedsearch query: the words in title, subject or description; a year or decade ("1920s") as a
    year range; only films; only licences that can pass; only the curated collections unless `any_collection`."""
    words, years = [], None
    for w in query.split():
        m = YEAR_RX.match(w)
        if m:
            start = int(w[:4])
            years = (start, start + 9) if w.endswith("s") else (start, start)
        else:
            words.append(re.sub(r"[^\w'-]", "", w))
    words = [w for w in words if w]
    if not words:
        raise FetchError(f"'{query}': no words to search for")
    terms = " ".join(words)
    q = f"(title:({terms}) OR subject:({terms}) OR description:({terms}))"
    if years and use_years:
        q += f" AND year:[{years[0]} TO {years[1]}]"
    if not any_collection:
        q += f" AND collection:({' OR '.join(TRUSTED_COLLECTIONS)})"
    return f"{q} AND mediatype:(movies) AND {LICENSE_FILTER_SA if allow_share_alike else LICENSE_FILTER}"


def _search_ids(q: str, rows: int) -> list[str]:
    params = {"q": q, "fl[]": "identifier", "rows": rows, "page": 1, "output": "json",
              "sort[]": "downloads desc"}
    data = _cached_json("search", SEARCH, params, keep=lambda d: "response" in d)
    if "response" not in data:
        raise FetchError(f"Internet Archive search failed: {data.get('error') or 'no response'}")
    return [d["identifier"] for d in data["response"].get("docs", []) if d.get("identifier")]


def search(query: str, media_type: str = "movies", limit: int = 10,
           allow_share_alike: bool = False, any_collection: bool = False) -> list[ArchiveItem]:
    """Films for a query whose licence and file pass lookup(), most downloaded first, from the curated
    collections (all of the Archive with `any_collection`). A year or decade in the query narrows to it; when
    nothing passes inside it, the search runs again without it."""
    if media_type != "movies":
        raise FetchError(f"media_type '{media_type}': only films (movies) are used")
    out: list[ArchiveItem] = []
    seen: set[str] = set()
    for use_years in (True, False):
        for ident in _search_ids(search_query(query, allow_share_alike, use_years, any_collection), limit * 3):
            if ident in seen:
                continue
            seen.add(ident)
            try:
                out.append(lookup(ident, allow_share_alike))
            except FetchError:
                continue
            if len(out) == limit:
                return out
        if out:
            break
    return out


def _check_host(url: str) -> None:
    host = url.split("/")[2] if "://" in url else ""
    if not HOST_RX.match(host):
        raise FetchError(f"{url}: not an Internet Archive host (archive.org, ia*/dn*.us|ca.archive.org); "
                         "PLAN.md 5 lists the hosts we may call")


def download(url: str, dest: Path) -> None:
    """The file at `url` (archive.org/download/...) to `dest`, through the disk cache. The redirect target must
    be an Internet Archive storage host; the reply must be a video no larger than MAX_BYTES."""
    _check_host(url)
    cached = diskcache.path(config.ARCHIVE_CACHE, "files", url, Path(url.split("?")[0]).suffix.lower() or ".mp4")
    if not cached.exists():
        resp = get(url, timeout=600, min_interval=MIN_INTERVAL)
        _check_host(resp.url)
        ctype = resp.headers.get("content-type", "")
        if not (ctype.startswith("video/") or ctype in ("application/ogg", "application/octet-stream")):
            raise FetchError(f"{url}: download did not return a video ({ctype or 'no content type'})")
        if len(resp.content) > MAX_BYTES:
            raise FetchError(f"{url}: {len(resp.content) / 1024 / 1024:.0f} MB, over the "
                             f"{MAX_BYTES // 1024 // 1024} MB limit")
        diskcache.write_atomic(cached, resp.content)
    dest.write_bytes(cached.read_bytes())
