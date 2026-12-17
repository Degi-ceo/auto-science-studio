"""Europe PMC: open-access article metadata, full text and figure files."""
import html
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from studio import config
from studio.sources.http import FetchError, get, get_json

REST = "https://www.ebi.ac.uk/europepmc/webservices/rest"
ALLOWED = {"cc by": "CC BY", "cc0": "CC0"}


@dataclass
class Article:
    pmcid: str
    title: str
    authors: str
    journal: str
    year: str
    doi: str
    license: str  # display name, e.g. "CC BY"

    @property
    def short_citation(self) -> str:
        first = self.authors.split(",")[0].strip()
        etal = " et al." if "," in self.authors else ""
        journal = self.journal.split(" : ")[0]
        return f"{first}{etal}, {journal} ({self.year})"


def parse_article(result: dict) -> Article:
    lic = (result.get("license") or "").strip().lower()
    if lic not in ALLOWED:
        raise FetchError(f"{result.get('pmcid')}: licence '{lic or 'unknown'}' is not CC BY or CC0")
    journal = (result.get("journalInfo", {}).get("journal", {}).get("title")
               or result.get("journalTitle") or "")
    return Article(
        pmcid=result.get("pmcid", ""),
        title=clean_text(result.get("title", "")),
        authors=result.get("authorString", "").rstrip("."),
        journal=journal,
        year=str(result.get("pubYear", "")),
        doi=result.get("doi") or "",
        license=ALLOWED[lic],
    )


def clean_text(value: str) -> str:
    text = re.sub(r"<[^>]+>", "", html.unescape(value or ""))
    return re.sub(r"\s+", " ", text).strip()


def get_article(pmcid: str) -> Article:
    data = get_json(f"{REST}/search", params={
        "query": f"PMCID:{pmcid}", "format": "json", "resultType": "core", "pageSize": 1,
    })
    results = data.get("resultList", {}).get("result", [])
    if not results:
        raise FetchError(f"{pmcid}: not found in Europe PMC")
    return parse_article(results[0])


def xml_to_text(xml: str) -> str:
    """Plain text of a JATS document, for checking that a quote really appears in it."""
    return clean_text(re.sub(r"<[^>]+>", " ", xml))


def fulltext(pmcid: str) -> str:
    cache = config.CACHE_DIR / "epmc" / f"{pmcid}.xml"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(get(f"{REST}/{pmcid}/fullTextXML", timeout=120).text, encoding="utf-8")
    return xml_to_text(cache.read_text(encoding="utf-8"))


def _files_zip(pmcid: str) -> Path:
    cache = config.CACHE_DIR / "epmc" / f"{pmcid}.zip"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        resp = get(f"{REST}/{pmcid}/supplementaryFiles", params={"includeInlineImage": "true"}, timeout=180)
        if not resp.content.startswith(b"PK"):
            raise FetchError(f"{pmcid}: Europe PMC has no downloadable figure files for this article")
        cache.write_bytes(resp.content)
    return cache


def list_figures(pmcid: str) -> list[str]:
    with zipfile.ZipFile(_files_zip(pmcid)) as z:
        return sorted(n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg", ".png")))


def list_videos(pmcid: str) -> list[str]:
    with zipfile.ZipFile(_files_zip(pmcid)) as z:
        return sorted(n for n in z.namelist() if n.lower().endswith(config.VIDEO_EXTENSIONS))


def fetch_figure(pmcid: str, filename: str, dest: Path) -> None:
    with zipfile.ZipFile(_files_zip(pmcid)) as z:
        if filename not in z.namelist():
            have = ", ".join(list_figures(pmcid)[:8])
            raise FetchError(f"{pmcid}: no file '{filename}' (available: {have})")
        dest.write_bytes(z.read(filename))
