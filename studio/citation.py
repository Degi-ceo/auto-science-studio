"""What a source is called on screen (`display_source`) and what stays in the paperwork.

A source's `citation` is for checking: it may carry a Wikipedia revision, an accession number, a tier
("a secondary source"), an access date. The viewer gets a clean credit, its author or title and date:
the source's own `display_source` when the episode gives one, otherwise the citation with the checking
metadata taken out. The full citation goes to review.md, description.txt and upload.md, never on screen.
(longform_test_atlantic_cable: a quote card read "— Transatlantic telegraph cable, English Wikipedia
(revision 1389817533), a secondary source".)"""
import re

# words that only mean something to whoever checks the source
VERIFICATION_WORDS = re.compile(
    r"\b(revision|oldid|rev\.|accessed|retrieved|secondary source|primary source|tier|doi:|pmcid|pmid|isbn)\b",
    re.IGNORECASE)
_PAREN = re.compile(r"\s*\(([^()]*)\)")
_TAIL = re.compile(r",?\s*\b(an?|the)\s+(secondary|primary|tertiary)\s+source\b\.?", re.IGNORECASE)


def _drop_paren(m: re.Match) -> str:
    """A bracket with checking words or a long id number (revision, accession) goes; a date stays."""
    inner = m.group(1)
    return "" if VERIFICATION_WORDS.search(inner) or re.search(r"\d{5,}", inner) else m.group(0)


def display_source(src: dict) -> str:
    """The on-screen credit of a source (see the module note)."""
    if src.get("display_source"):
        return src["display_source"].strip()
    text = _PAREN.sub(_drop_paren, src.get("citation", ""))
    text = _TAIL.sub("", text)
    text = re.sub(r"\bEnglish Wikipedia\b", "Wikipedia", text)
    text = re.sub(r",?\s*\b(accessed|retrieved)\b[^,;]*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s{2,}", " ", text).strip(" ,;.")
    return text


def display_problems(src_id: str, src: dict) -> list[str]:
    """An explicit display_source that still carries checking metadata is an error."""
    shown = src.get("display_source")
    if shown and VERIFICATION_WORDS.search(shown):
        return [f"source {src_id}: display_source '{shown}' carries checking metadata "
                f"('{VERIFICATION_WORDS.search(shown).group(0)}'); keep that in citation"]
    return []
