"""Claims checked by machine against a catalogue record (The Met, Wikimedia Commons), not only against a text.

A claim about an object ("a gold two-guinea coin of George I, struck in 1717") can be confirmed from the
object's own record: its title, maker, date, medium, description and licence. `check_claim` says AUTO_OK when

  - the record exists (in the local cache; online, the adapter fetches it from a PLAN.md 5 host) and gives
    a licence (Met open access, or Commons' licence field),
  - the claim names the record's title (every content word of it), so it is about this object,
  - every number in the claim and its quote is in the record (dates included),
  - a quote, if any, is in the record's text,
  - the claim says nothing the record does not: every content word of it is in the record (COVER).

Anything else is NEEDS_HUMAN with the reason: what the picture shows, an inscription read off the image, a
number the record does not have, a record that is not cached. Nothing here judges whether the narration
overstates the claim; that is the claim's job, and lint and the owner's review see the narration.
"""
import json
import re
from dataclasses import dataclass

from studio.script import numbers
from studio.sources import met, wikimedia
from studio.sources.http import FetchError

AUTO_OK = "AUTO_OK"
NEEDS_HUMAN = "NEEDS_HUMAN"
COVER = 1.0    # share of a claim's content words the record must contain: all of them

_MET_URL = re.compile(r"metmuseum\.org/art/collection/search/(\d+)")
_COMMONS_URL = re.compile(r"commons\.wikimedia\.org/wiki/(File:[^?#]+)")
_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")

# Words that carry no fact a record could contradict: grammar, and the verbs a catalogue entry is described with
# ("dates from", "struck in", "shows"). A word outside this list must be in the record.
STOP = set("""
a an the of in on at to for from by with and or as is was were be been are it its this that these those which who
whose there here than then into onto over under about around also one's s
shows show showing depicts depicting made struck minted printed published dates dated date from later earlier
after before design designed version copy kept keeps held now today
""".split())


@dataclass
class Record:
    """What a catalogue says about one object: its title and its other fields as one text."""
    source: str     # "met" or "commons"
    key: str
    title: str
    text: str       # title, maker, date, medium, description, licence: everything the claim may lean on
    extra_numbers: set[str]
    licence: str = ""   # "Public Domain" (Met open access) or Commons' LicenseShortName; empty: none given


def _words(text: str) -> list[str]:
    return [_stem(w) for w in _WORD.findall(text.lower().replace("\u2019", "'").replace("-", " "))]


def _stem(w: str) -> str:
    w = w.removesuffix("'s")
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def record_ref(source: dict) -> tuple[str, str] | None:
    """("met", object id) or ("commons", "File:...") for a source that points at a catalogue record."""
    if source.get("type") == "met_object" and source.get("target"):
        return "met", str(source["target"])
    url = source.get("url") or ""
    if m := _MET_URL.search(url):
        return "met", m.group(1)
    if m := _COMMONS_URL.search(url):
        return "commons", m.group(1).replace("_", " ")
    if source.get("type") == "commons_photo" and source.get("target"):
        return "commons", source["target"]
    return None


def _met_record(object_id: str, offline: bool) -> Record | None:
    if offline:
        data = met.cached_object(object_id)
        if data is None:
            return None
    else:
        try:
            data = met.object_record(object_id)
        except FetchError:
            return None
    fields = ["title", "objectName", "artistDisplayName", "artistDisplayBio", "objectDate", "medium", "culture",
              "period", "dynasty", "reign", "classification", "department", "inscription", "marks", "creditLine"]
    text = " ".join(str(data.get(f) or "") for f in fields)
    years = {str(data[k]) for k in ("objectBeginDate", "objectEndDate") if isinstance(data.get(k), int)}
    licence = "Public Domain" if data.get("isPublicDomain") else ""
    return Record("met", object_id, data.get("title") or "", text, years, licence)


def _commons_record(title: str, offline: bool) -> Record | None:
    try:
        meta = wikimedia.file_metadata(title, offline=offline)
    except FetchError:
        return None
    if meta is None:
        return None
    name = title.removeprefix("File:").rsplit(".", 1)[0]
    text = " ".join([name, *meta.values()])
    # the file's own description names the object ("South Sea House, Dividend Hall"); the file name adds
    # catalogue numbers ("Plate 101") that a claim has no reason to repeat
    return Record("commons", title, meta.get("ImageDescription") or meta.get("ObjectName") or name, text, set(),
                  meta.get("LicenseShortName", ""))


def load_record(source: dict, offline: bool) -> Record | None:
    ref = record_ref(source)
    if ref is None:
        return None
    kind, key = ref
    return _met_record(key, offline) if kind == "met" else _commons_record(key, offline)


def check_claim(claim: dict, record: Record | None, where: str = "the record") -> tuple[str, str]:
    """(AUTO_OK, "") or (NEEDS_HUMAN, why) for one claim against its object's record."""
    if record is None:
        return NEEDS_HUMAN, f"{where} is not available (not cached; run without --offline once)"
    if not record.licence:
        return NEEDS_HUMAN, f"{where} gives no licence for the object's image"
    text, quote = claim["text"], claim.get("quote", "").strip()
    have = set(_words(record.text))
    title_words = [w for w in _words(record.title) if w not in STOP]
    said = set(_words(text + " " + quote))
    if title_words and not all(w in said for w in title_words):
        return NEEDS_HUMAN, f"the claim does not name {where}'s title ({record.title!r})"
    record_numbers = numbers(record.text) | record.extra_numbers
    missing = sorted((numbers(text) | numbers(quote)) - record_numbers)
    if missing:
        return NEEDS_HUMAN, f"number(s) {', '.join(missing)} not in {where}"
    if quote and not _contains(record.text, quote):
        return NEEDS_HUMAN, f"the quote is not in {where} (read off the image?)"
    content = [w for w in _words(text) if w not in STOP and not w.isdigit()]
    if content:
        covered = sum(w in have for w in content) / len(content)
        if covered < COVER:
            extra = sorted({w for w in content if w not in have})
            return NEEDS_HUMAN, (f"the claim says more than {where} ({covered:.0%} of it is there; not in it: "
                                 f"{', '.join(extra[:6])})")
    return AUTO_OK, ""


def _contains(text: str, quote: str) -> bool:
    return " ".join(_words(quote)) in " ".join(_words(text))


def describe(record: Record | None) -> str:
    return json.dumps({"source": record.source, "key": record.key, "title": record.title}) if record else "null"
