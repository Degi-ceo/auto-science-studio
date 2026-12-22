"""Cast pool: pictures of the people and objects a chapter is about, found before the storyboard is planned.

    python -m studio.cast_pool --episode <slug> [--chapter ch03_dead] [--limit 4] [--offline]

1. Entities: the chapter script's `people` and `objects` lists (schemas/chapter_script.schema.json). Without
   them, names are taken from the narration: runs of two or more capitalised words not at a sentence start
   ("Cyrus Field", "Great Eastern"). Those are marked `guessed`: put the real list in the script. One-word
   names the voice says (places, ships: "Ireland") are searched with the episode's title as context
   (kind `place`), so that the edit can cut to them (studio/word_lock.py).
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


CALENDAR = set("""january february march april may june july august september october november december
monday tuesday wednesday thursday friday saturday sunday""".split())


def single_names(blocks: list[dict], taken: list[str]) -> list[str]:
    """One-word proper names the narration says (places, ships, institutions: "Ireland", "Newfoundland") that
    no longer name already covers, from the same key-word rule as the reaction gate (studio/reaction.py)."""
    from studio import reaction

    words = [w for b in blocks for w in b["narration"].split()]
    covered = {t.lower() for n in taken for t in n.split()}
    seen: dict[str, int] = {}
    for w, f in zip(words, reaction.key_flags(words, taken)):
        bare = re.sub(r"[^\w-]", "", w).removesuffix("s") if w.endswith("'s") else re.sub(r"[^\w-]", "", w)
        if (f == "name" and bare[:1].isupper() and bare.lower() not in covered and len(bare) >= 4
                and bare.lower() not in CALENDAR):
            seen[bare] = seen.get(bare, 0) + 1
    return sorted(seen, key=lambda n: (-seen[n], n))


def entities(doc: dict, context: str = "") -> list[Entity]:
    """People and objects of the script, or names guessed from the narration; with `context` (the episode's
    subject, e.g. "Atlantic telegraph cable") one-word names too, searched together with the context
    ("Ireland Atlantic telegraph cable"), so that a place said on the voice can be cut to."""
    out = []
    for kind, key in (("person", "people"), ("object", "objects")):
        for e in doc.get(key, []):
            q = e.get("query") or " ".join(x for x in (e["name"], e.get("years", "")) if x)
            out.append(Entity(e["name"], kind, q))
    if not out:
        out = [Entity(n, "name", n, guessed=True) for n in guess_names(doc.get("blocks", []))]
    if context:
        out += [Entity(n, "place", f"{n} {context}", guessed=True)
                for n in single_names(doc.get("blocks", []), [e.name for e in out])]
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
            if name == "archive" and ent.kind in ("person", "place"):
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


HONORIFICS = {"sir", "lord", "lady", "dr", "dr.", "professor", "prof", "prof.", "captain", "capt", "general",
              "president", "queen", "king", "mr", "mr.", "mrs", "mrs.", "miss", "rev", "rev.", "saint", "st"}


def names_person(title: str, name: str) -> bool:
    """Does a picture's title name this person and no one else of the same name? All the words of the name,
    in order, and not straight after another given name ("Robert William Thomson" is not "William Thomson");
    a title or honorific before it is fine ("Sir William Thomson, Baron Kelvin")."""
    toks = re.findall(r"[\w'’.-]+", title.replace("File:", "").replace("_", " "))
    want = [t.lower() for t in name.split() if t.lower() not in HONORIFICS]
    low = [t.lower().strip(".") for t in toks]
    for i in range(len(low) - len(want) + 1):
        if low[i:i + len(want)] == want:
            before = toks[i - 1] if i else ""
            if before[:1].isupper() and before.lower().strip(".") not in HONORIFICS and before.lower() != "of":
                continue
            return True
    return False


def names_thing(title: str, name: str) -> bool:
    """Does a picture's title name this place or thing (all its words, whole words)?"""
    low = title.lower()
    return all(re.search(rf"\b{re.escape(t.lower())}\b", low) for t in name.split() if len(t) >= 3)


def pictures_of(pool: dict, name: str) -> list[dict]:
    """Picture candidates (no footage) anywhere in the pool whose title names this place or thing."""
    seen, out = set(), []
    for e in pool.get("entities", []):
        for c in e.get("candidates", []):
            key = (c["source"]["type"], c["source"]["target"])
            if c["source"]["type"] != "archive_video" and key not in seen and names_thing(c.get("title", ""), name):
                seen.add(key)
                out.append(c)
    return out


def portraits(pool: dict, name: str) -> list[dict]:
    """Picture candidates (no footage) in a chapter's cast_pool.json whose title names this person."""
    out = []
    for e in pool.get("entities", []):
        for c in e.get("candidates", []):
            if c["source"]["type"] != "archive_video" and names_person(c.get("title", ""), name):
                out.append(c)
    return out


def write(ch: episode.Chapter, ents: list[Entity], errors: list[str]) -> Path:
    out = ch.dir / "cast_pool.json"
    out.write_text(json.dumps({"entities": [e.__dict__ for e in ents], "lookup_errors": errors},
                              indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def subject(ep: episode.Episode) -> str:
    """What the episode is about, in search words: its first publish tag, else its title."""
    tags = json.loads((ep.dir / "episode.json").read_text(encoding="utf-8")).get("publish", {}).get("tags", [])
    return tags[0] if tags else ep.meta.get("title", "")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--chapter", action="append")
    ap.add_argument("--limit", type=int, default=4, help="candidates per entity and provider")
    ap.add_argument("--offline", action="store_true", help="list the entities and queries, search nothing")
    ap.add_argument("--context", help="words searched with one-word names (default: the first publish tag, else the title; '' = none)")
    a = ap.parse_args()
    ep = episode.load_episode(config.ROOT_DIR / "episodes" / a.episode, draft=True)
    providers = ep.domain["visual_policy"]["providers"]
    empty = 0
    for ch in ep.chapters:
        if a.chapter and ch.id not in a.chapter:
            continue
        doc = json.loads((ch.dir / "script.json").read_text(encoding="utf-8"))
        ents = entities(doc, a.context if a.context is not None else subject(ep))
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
