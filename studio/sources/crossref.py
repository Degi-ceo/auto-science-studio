"""Crossref (api.crossref.org, PLAN.md 5): a DOI's registered metadata (title, authors, year, journal) and,
when the publisher deposited one, its abstract.

Every request carries STUDIO_CONTACT as `mailto` and in the User-Agent. Replies are cached in .cache/crossref/;
offline, an uncached DOI is None. A DOI Crossref does not know is {} (cached too).
"""
import re

from studio import config
from studio.sources import contact, diskcache
from studio.sources.http import FetchError, get
from studio.sources.openalex import norm_doi

API = "https://api.crossref.org"


def work(doi: str, offline: bool = False) -> dict | None:
    doi = norm_doi(doi)

    def fetch() -> dict:
        resp = get(f"{API}/works/{doi}", params={"mailto": contact.require("Crossref")}, ok=(200, 404),
                   min_interval=0.5)
        if resp.status_code == 404:
            return {}
        try:
            return resp.json().get("message", {})
        except ValueError as e:
            raise FetchError(f"{resp.url}: reply is not JSON") from e
    return diskcache.cached_json(config.CROSSREF_CACHE, "works", doi, fetch, offline)


def years(w: dict) -> set[int]:
    """Every year Crossref gives for the work (issued, print, online): a citation may name any of them."""
    out = set()
    for k in ("issued", "published", "published-print", "published-online", "created"):
        for parts in (w.get(k) or {}).get("date-parts") or []:
            if parts and isinstance(parts[0], int):
                out.add(parts[0])
    return out


def abstract(w: dict) -> str | None:
    """The deposited abstract without its JATS tags."""
    raw = w.get("abstract")
    if not raw:
        return None
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip()


def describe(w: dict) -> str:
    authors = ", ".join(a.get("family", "") for a in w.get("author", [])[:3])
    title = (w.get("title") or [""])[0]
    return f"{authors} ({min(years(w)) if years(w) else '?'}), {title}"
