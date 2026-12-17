"""OpenAlex (api.openalex.org, PLAN.md 5): a paper's abstract and open versions, for papers Europe PMC lacks.

Only lookups by DOI. Every request carries STUDIO_CONTACT as `mailto` (OpenAlex's polite pool) and in the
User-Agent. Replies are cached in .cache/openalex/; offline, an uncached DOI is None.
"""
import re

from studio import config
from studio.sources import contact, diskcache
from studio.sources.http import FetchError, get

API = "https://api.openalex.org"


def norm_doi(doi: str) -> str:
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi.strip(), flags=re.I).lower()


def work(doi: str, offline: bool = False) -> dict | None:
    """The OpenAlex work for a DOI; {} when OpenAlex does not know it; None offline when not cached."""
    doi = norm_doi(doi)

    def fetch() -> dict:
        resp = get(f"{API}/works/doi:{doi}", params={"mailto": contact.require("OpenAlex")}, ok=(200, 404),
                   min_interval=0.2)
        if resp.status_code == 404:
            return {}
        try:
            return resp.json()
        except ValueError as e:
            raise FetchError(f"{resp.url}: reply is not JSON") from e
    return diskcache.cached_json(config.OPENALEX_CACHE, "works", doi, fetch, offline)


def abstract_text(w: dict) -> str | None:
    """The abstract, rebuilt from OpenAlex's inverted index (word -> positions)."""
    inv = w.get("abstract_inverted_index")
    if not inv:
        return None
    at = sorted((p, word) for word, places in inv.items() for p in places)
    return " ".join(word for _, word in at)


def open_versions(w: dict) -> list[str]:
    """Landing pages and PDFs of the work's open-access copies (for a person to read; not fetched here)."""
    out = []
    for loc in w.get("locations") or []:
        if loc.get("is_oa"):
            out += [u for u in (loc.get("pdf_url"), loc.get("landing_page_url")) if u and u not in out]
    return out


def abstract(doi: str, offline: bool = False) -> str | None:
    w = work(doi, offline)
    return abstract_text(w) if w else None
