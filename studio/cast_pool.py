"""Cast pool: pictures of the people and objects a chapter is about, found before the storyboard is planned.

    python -m studio.cast_pool --episode <slug> [--chapter ch03_dead] [--limit 4] [--offline]

1. Entities: the chapter script's `people` and `objects` lists (schemas/chapter_script.schema.json). Without
   them, names are taken from the narration: runs of two or more capitalised words not at a sentence start
   ("Cyrus Field", "Great Eastern"). Those are marked `guessed`: put the real list in the script.
2. Each entity is searched in the providers the episode's domain allows (visual_policy.providers): The Met
   (CC0 objects), Wikimedia Commons (free licences only) and the Internet Archive (films, curated collections).
3. Output: chapters/<id>/cast_pool.json (entity -> candidate `source` blocks ready for a cast element) and a
   list of entities with no candidate (a person named in the story and never shown is the commonest gap).

The plan-storyboard skill reads cast_pool.json in its first step. `unshown()` is also the validate stage's
check of a finished storyboard: someone the narration names twice or more who never appears in a picture.
Nothing here downloads a file or chooses a picture; the planner chooses, the build fetches and checks licences.
"""
import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from studio import config, episode
from studio.sources.http import FetchError

SENTENCE_START = re.compile(r"(?:^|[.!?]\s+|[—:]\s*)$")
NAME_RUN = re.compile(r"\b(?:[A-Z][a-z]+|[A-Z]\.)(?:\s+(?:of|de|van|von|the)?\s*[A-Z][a-z]+)+\b")
NOT_NAMES = {"The", "A", "An", "And", "But", "In", "On", "At", "By", "It", "This", "That", "Then", "So", "When"}
MIN_MENTIONS_UNSHOWN = 2
PICTURE_KINDS = ("print", "cutout", "footage", "drawing")


@dataclass
class Entity:
    name: str
    kind: str                     # person | object | name (guessed from the narration: a person or a place)
    query: str
    guessed: bool = False
    candidates: list[dict] = field(default_factory=list)


def guess_names(blocks: list[dict]) -> list[str]:
    """Capitalised word runs (two words or more) from the narration, most mentioned first."""
    seen: dict[str, int] = {}
    for b in blocks:
        text = b["narration"]
        for m in NAME_RUN.finditer(text):
            words = m.group(0).split()
            while words and words[0] in NOT_NAMES:
                words = words[1:]
            if len(words) < 2:
                continue
            name = " ".join(words)
            seen[name] = seen.get(name, 0) + 1
    return sorted(seen, key=lambda n: (-seen[n], n))


def entities(doc: dict) -> list[Entity]:
    out = []
    for kind, key in (("person", "people"), ("object", "objects")):
        for e in doc.get(key, []):
            q = e.get("query") or " ".join(x for x in (e["name"], e.get("years", "")) if x)
            out.append(Entity(e["name"], kind, q))
    if not out:
        out = [Entity(n, "name", n, guessed=True) for n in guess_names(doc.get("blocks", []))]
    return out


def _met(query: str, limit: int) -> list[dict]:
    from studio.sources import met
    return [{"source": {"type": "met_object", "target": str(o.object_id)}, "title": o.title,
             "date": o.date, "licence": o.license, "provider": "met"} for o in met.search(query, limit)]


def _commons(query: str, limit: int) -> list[dict]:
    from studio.sources import wikimedia
    return [{"source": {"type": "commons_photo", "target": f.title}, "title": f.title, "licence": f.license,
             "size": [f.width, f.height], "provider": "wikimedia"} for f in wikimedia.search(query, limit)]


def _archive(query: str, limit: int) -> list[dict]:
    from studio.sources import archive
    return [{"source": {"type": "archive_video", "target": it.identifier}, "title": it.title, "date": it.date,
             "licence": it.license, "provider": "archive"} for it in archive.search(query, limit=limit)]


SEARCHERS = {"met": _met, "wikimedia": _commons, "archive": _archive}


def search(ents: list[Entity], providers: list[str], limit: int, offline: bool) -> list[str]:
    """Fill each entity's candidates from the allowed providers. Returns the lookup errors (not fatal)."""
    errors = []
    for ent in ents:
        for name in providers:
            if name not in SEARCHERS or offline:
                continue
            if name == "archive" and ent.kind == "person":
                continue          # films are for events and machines, not portraits
            try:
                ent.candidates += SEARCHERS[name](ent.query, limit)
            except FetchError as e:
                errors.append(f"{ent.name} ({name}): {e}")
    return errors


def unshown(blocks: list[dict], board: dict, people: list[str] | None = None,
            min_mentions: int = MIN_MENTIONS_UNSHOWN) -> list[str]:
    """People with no picture in the cast (print, cutout, footage, drawing, matched by id, caption or source)
    whom the chapter either names at least `min_mentions` times (full name or surname) or puts on screen as
    words: a label or title card with their name standing in for their face (longform_test_atlantic_cable:
    beats 'thomson' and 'white' showed only the names THOMSON and WHITEHOUSE)."""
    text = " ".join(b["narration"] for b in blocks)
    names = people if people is not None else guess_names(blocks)
    pictured = " ".join(" ".join(str(x) for x in (el["id"], el.get("caption", ""), el.get("source", {}).get("target", "")))
                        for el in board["cast"] if el["kind"] in PICTURE_KINDS).lower()
    written = " ".join(str(el.get("text", "")) for el in board["cast"] if el["kind"] not in PICTURE_KINDS).lower()
    out = []
    for name in names:
        surname = name.split()[-1].lower()
        if surname in pictured:
            continue
        n = len(re.findall(rf"\b{re.escape(name.split()[-1])}\b", text))
        if surname in written:
            out.append(f"'{name}' is on screen only as words (a label or title with the name), never as a "
                       "picture; find a portrait (python -m studio.cast_pool)")
        elif n >= min_mentions:
            out.append(f"'{name}' is named {n} times and never shown; find a portrait (python -m studio.cast_pool)")
    return out


def named_people(ch: episode.Chapter) -> list[str] | None:
    """The script's `people` names, or None when it has no list (then names are guessed)."""
    doc = json.loads((ch.dir / "script.json").read_text(encoding="utf-8"))
    return [p["name"] for p in doc["people"]] if "people" in doc else None


def write(ch: episode.Chapter, ents: list[Entity], errors: list[str]) -> Path:
    out = ch.dir / "cast_pool.json"
    out.write_text(json.dumps({"entities": [e.__dict__ for e in ents], "lookup_errors": errors},
                              indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--chapter", action="append")
    ap.add_argument("--limit", type=int, default=4, help="candidates per entity and provider")
    ap.add_argument("--offline", action="store_true", help="list the entities and queries, search nothing")
    a = ap.parse_args()
    ep = episode.load_episode(config.ROOT_DIR / "episodes" / a.episode, draft=True)
    providers = ep.domain["visual_policy"]["providers"]
    empty = 0
    for ch in ep.chapters:
        if a.chapter and ch.id not in a.chapter:
            continue
        doc = json.loads((ch.dir / "script.json").read_text(encoding="utf-8"))
        ents = entities(doc)
        errors = search(ents, providers, a.limit, a.offline)
        path = write(ch, ents, errors)
        print(f"[cast_pool] {ch.id}: {len(ents)} entities -> {path.relative_to(config.ROOT_DIR)}")
        for e in ents:
            mark = " (guessed from the narration)" if e.guessed else ""
            print(f"  {e.kind:6} {e.name}{mark}: " + ("not searched" if a.offline else f"{len(e.candidates)} candidates"))
            empty += not e.candidates and not a.offline
        for err in errors:
            print(f"  [lookup] {err}")
    if empty:
        print(f"[cast_pool] {empty} entities with no candidate: widen the query in the script's people/objects, "
              "or add a manual source")
    sys.exit(0)


if __name__ == "__main__":
    main()
