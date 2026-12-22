"""An episode is chapters (PLAN_v5 2, 4): episode.json holds what they share, chapters/<id>/ what each says.

episodes/<slug>/
  episode.json              meta (title, domain, frame format), audio (music tracks), sources, chapter order
  manual/, assets/          files every chapter draws from; credits.json and output/description.txt
  chapters/<id>/
    script.json             the chapter's blocks (narration and claims)
    storyboard.json         what is on screen in this chapter
    voiceover.(wav|mp3|…)   the chapter's recording; audio/voice.wav is its normalised copy
    review.md, timeline.json, output/  (written by the build)
  output/final_<format>[_draft].mp4, subtitles.srt, chapters_yt.txt  (written by studio/assemble.py)

`load_episode` checks everything that needs no network at once and raises EpisodeError with every problem.
Each chapter is built on its own; `input_hash` says when its render can be reused.
"""
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from jsonschema import Draft7Validator

from studio import config, domain as domains, library, script

VOICE_EXTENSIONS = ("wav", "mp3", "m4a", "ogg", "flac")


class EpisodeError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


@dataclass
class Chapter:
    id: str
    title: str
    dir: Path
    music: str | None
    transition_in: str          # "none" or "crossfade_<n>ms"
    view: dict                  # {"meta", "sources", "blocks"}: what script/verify/storyboard read

    @property
    def crossfade_ms(self) -> int:
        return int(self.transition_in.removeprefix("crossfade_").removesuffix("ms")) \
            if self.transition_in.startswith("crossfade_") else 0

    def voice_source(self) -> Path | None:
        for ext in VOICE_EXTENSIONS:
            p = self.dir / f"voiceover.{ext}"
            if p.exists():
                return p
        return None


@dataclass
class Episode:
    dir: Path
    data: dict
    domain: dict
    chapters: list[Chapter]
    warnings: list[str] = field(default_factory=list)
    music_needs: dict[str, list[str]] = field(default_factory=dict)   # mood -> chapters with no track for it

    @property
    def meta(self) -> dict:
        return self.data["meta"]

    @property
    def format(self) -> str:
        return self.meta["format"]

    def sources(self) -> list[dict]:
        return [{"id": k, **v} for k, v in self.data["sources"].items()]

    def chapter(self, cid: str) -> Chapter:
        for ch in self.chapters:
            if ch.id == cid:
                return ch
        raise EpisodeError([f"no chapter '{cid}' (chapters: {', '.join(c.id for c in self.chapters)})"])

    def all_blocks(self) -> list[dict]:
        return [b for ch in self.chapters for b in ch.view["blocks"]]

    def target_lufs(self) -> float:
        return self.data.get("audio", {}).get("target_lufs", -14.0)

    def music_tracks(self) -> dict[str, str]:
        return self.data.get("audio", {}).get("music_tracks", {})


def _show(path: Path) -> str:
    """A path as messages and hashes name it: inside the repo, relative to it."""
    return str(path.relative_to(config.ROOT_DIR)) if path.is_relative_to(config.ROOT_DIR) else str(path)


def _read_json(path: Path, errors: list[str]) -> dict | None:
    if not path.exists():
        errors.append(f"{_show(path)}: missing")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"{_show(path)}: invalid JSON: {e}")
        return None


def load_episode(ep_dir: Path, draft: bool = False) -> Episode:
    """Read episode.json and every chapter's script, check them together. Raises EpisodeError."""
    errors: list[str] = []
    data = _read_json(ep_dir / "episode.json", errors)
    if data is None:
        if (ep_dir / "script.json").exists():
            errors.append("this episode is in the old one-script layout; v5 needs episode.json and "
                          "chapters/<id>/ (PLAN_v5 2)")
        raise EpisodeError(errors)
    schema = json.loads(config.EPISODE_SCHEMA_PATH.read_text(encoding="utf-8"))
    errors += [f"episode.json {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
               for e in sorted(Draft7Validator(schema).iter_errors(data), key=lambda e: list(e.path))]
    if errors:
        raise EpisodeError(errors)
    try:
        dom = domains.load_domain(data["meta"]["domain"])
    except domains.DomainError as e:
        raise EpisodeError([f"meta.domain: {m}" for m in e.errors]) from e

    sources = [{"id": k, **v} for k, v in data["sources"].items()]
    errors += script.check_sources(sources, dom)
    tracks = data.get("audio", {}).get("music_tracks", {})
    for name, path in tracks.items():
        if not (ep_dir / path).is_file():
            errors.append(f"audio.music_tracks.{name}: {path} is not in the episode folder")

    warnings: list[str] = []
    needs: dict[str, list[str]] = {}
    chapters: list[Chapter] = []
    seen: set[str] = set()
    for entry in data["chapters"]:
        cid = entry["id"]
        if cid in seen:
            errors.append(f"chapter '{cid}' is listed twice")
            continue
        seen.add(cid)
        if entry.get("music") and entry["music"] not in tracks:
            errors.append(f"chapter {cid}: music '{entry['music']}' is not in audio.music_tracks")
        ch_dir = ep_dir / "chapters" / cid
        doc = _read_json(ch_dir / "script.json", errors)
        if doc is None:
            continue
        view = {"meta": data["meta"], "sources": sources, "blocks": doc.get("blocks")}
        e, w = script.check_script(view, draft=draft, domain=dom)
        if not isinstance(doc, dict) or set(doc) - {"blocks", "people", "objects"}:
            e.append("schema: (root): a chapter script holds blocks (and people/objects for the cast pool); "
                     "meta and sources are in episode.json")
        errors += [f"chapter {cid}: {x}" for x in e]
        warnings += [f"chapter {cid}: {x}" for x in w]
        music = entry.get("music")
        if not music and entry.get("mood"):   # music by mood from the channel's library (studio/library.py)
            track = library.music_for_mood(entry["mood"], f"{data['meta']['slug']}/{cid}")
            if track is not None:
                music = f"mood_{entry['mood']}"
                data.setdefault("audio", {}).setdefault("music_tracks", {})[music] = str(track)
            else:
                needs.setdefault(entry["mood"], []).append(cid)
        chapters.append(Chapter(cid, entry["title"], ch_dir, music, entry.get("transition_in", "none"), view))
    if not errors:
        length = script.check_length([b for ch in chapters for b in ch.view["blocks"]], dom, data["meta"]["format"])
        if data["meta"].get("test_clip"):
            # an engine test (e.g. a 15 s pilot): shorter than any episode, and never a release
            warnings += [f"test_clip: {x}" for x in length]
            if not draft:
                errors.append("meta.test_clip is true: a test clip is built only with --draft")
        else:
            errors += length
    if errors:
        raise EpisodeError(errors)
    return Episode(ep_dir, data, dom, chapters, warnings, needs)


# --- reuse of a chapter's render -------------------------------------------------------------------

def _hash_files(h: "hashlib._Hash", paths: list[Path]) -> None:
    for p in sorted(paths):
        h.update(_show(p).encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())


# The studio modules a chapter's frames depend on. Tools around the render (watch, package, lint, find_assets...)
# are left out, so editing them does not throw away every rendered chapter.
RENDER_MODULES = ("storyboard.py", "layout.py", "geo.py", "captions.py", "config.py", "episode.py", "domain.py",
                  "citation.py", "reaction.py")


def code_hash() -> str:
    """The code that turns a chapter into pictures: the compiler modules and the Remotion stage."""
    h = hashlib.sha256()
    _hash_files(h, [config.ROOT_DIR / "studio" / m for m in RENDER_MODULES])
    _hash_files(h, [p for p in (config.REMOTION_DIR / "src").rglob("*") if p.is_file()])
    return h.hexdigest()


def input_hash(ep: Episode, ch: Chapter, world_path: Path, asset_paths: list[Path], fmt: str,
               draft: bool, code: str) -> str:
    """SHA256 of everything a chapter's render depends on (PLAN_v5 6.3): its view (episode meta, sources,
    blocks), storyboard, world, recording, the files of its cast, the frame format, draft, and the code."""
    h = hashlib.sha256()
    h.update(json.dumps({"view": ch.view, "format": fmt, "draft": draft}, sort_keys=True).encode())
    files = [ch.dir / "storyboard.json", world_path, *asset_paths]
    if (voice := ch.voice_source()) is not None:
        files.append(voice)
    _hash_files(h, [p for p in files if p.exists()])
    h.update(code.encode())
    h.update(library.manifest().encode())   # a new sound in the library changes the chapter
    return h.hexdigest()
