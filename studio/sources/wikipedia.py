"""English Wikipedia (en.wikipedia.org, PLAN.md 5), through the official API only: the plain text of one
article, to look a quote up in. A SECONDARY source: a quote found here is `AUTO_OK (secondary)`, never primary,
and the science domain does not accept Wikipedia at all (domain.py, script.check_sources).

The reply (text, revision id, timestamp) is cached in .cache/wikipedia/, so a check can be repeated offline
against the same revision; delete the cache to read the article again.
"""
import re
from urllib.parse import unquote, urlparse

from studio import config
from studio.sources import contact, diskcache
from studio.sources.http import FetchError, get_json

API = "https://en.wikipedia.org/w/api.php"
HOST = "en.wikipedia.org"


def is_article_url(url: str | None) -> bool:
    if not url:
        return False
    u = urlparse(url)
    return u.netloc.endswith("wikipedia.org") and u.path.startswith("/wiki/")


def title_from_url(url: str) -> str:
    u = urlparse(url)
    if u.netloc != HOST:
        raise FetchError(f"{url}: only {HOST} is an allowed host (PLAN.md 5)")
    return unquote(u.path.removeprefix("/wiki/")).replace("_", " ")


def article(title: str, offline: bool = False) -> dict | None:
    """{"title", "text", "revid", "timestamp", "url"} of the article; None offline when not cached."""
    params = {"action": "query", "format": "json", "formatversion": 2, "prop": "extracts|revisions|info",
              "explaintext": 1, "redirects": 1, "rvprop": "ids|timestamp", "inprop": "url", "titles": title}

    def fetch() -> dict:
        contact.require("Wikipedia")
        return get_json(API, params=params, min_interval=1.0)
    data = diskcache.cached_json(config.WIKIPEDIA_CACHE, "articles", title, fetch, offline)
    if data is None:
        return None
    pages = (data.get("query") or {}).get("pages") or []
    if not pages or pages[0].get("missing") or not pages[0].get("extract"):
        raise FetchError(f"{title}: no such article on {HOST}")
    p = pages[0]
    rev = (p.get("revisions") or [{}])[0]
    return {"title": p["title"], "text": re.sub(r"\n{2,}", "\n", p["extract"]), "revid": rev.get("revid"),
            "timestamp": rev.get("timestamp"), "url": p.get("fullurl")}
