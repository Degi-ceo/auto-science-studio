"""The channel's own sound library: music by mood and effects by event, no generation and no credits.

    library/music/<mood>/*.{wav,mp3,flac,ogg}     a chapter with `mood` and no `music` gets one of these
    library/sfx/<event>/*.wav                     played on these timeline events:
        document_enter   a print, cutout or footage enters the table
        title_card       a title card comes up
        stamp            a stamp lands
        chart            a chart is drawn

Picks are deterministic (a hash of the episode, chapter and event time), so a rebuild sounds the same.
An empty or missing folder does not stop the build: the chapter goes without, and the build lists the files
it needs (output/library_needs.md). Nothing is invented and nothing is downloaded here: the owner fills it.
"""
import hashlib
import shutil
from pathlib import Path

from studio import config

LIBRARY_DIR = config.ROOT_DIR / "library"
MUSIC_DIR = LIBRARY_DIR / "music"
SFX_DIR = LIBRARY_DIR / "sfx"
AUDIO_EXT = (".wav", ".mp3", ".flac", ".ogg")
MOODS = ("tension", "wonder", "triumph", "melancholy", "investigation", "calm")
SFX_GAIN_DB = {"document_enter": -24.0, "title_card": -16.0, "stamp": -14.0, "chart": -22.0}
SFX_EVENTS = tuple(SFX_GAIN_DB)
REAL_KINDS = ("print", "cutout", "footage")


def files(folder: Path, ext: tuple[str, ...] = AUDIO_EXT) -> list[Path]:
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in ext) if folder.is_dir() else []


def pick(options: list[Path], key: str) -> Path | None:
    if not options:
        return None
    return options[int(hashlib.sha256(key.encode()).hexdigest(), 16) % len(options)]


def music_for_mood(mood: str, key: str) -> Path | None:
    return pick(files(MUSIC_DIR / mood), key)


def manifest() -> str:
    """What is in the library (names and sizes): part of a chapter's input hash, so a new file re-renders."""
    if not LIBRARY_DIR.is_dir():
        return "library:none"
    return "\n".join(f"{p.relative_to(LIBRARY_DIR)}:{p.stat().st_size}"
                     for p in sorted(LIBRARY_DIR.rglob("*")) if p.is_file())


def event_hits(tl: dict) -> list[tuple[str, int]]:
    """(library event, at_ms) for every timeline event the library has a sound for."""
    kind = {el["id"]: el["kind"] for el in tl["cast"]}
    hits = []
    for e in tl["events"]:
        k = kind.get(e.get("on"))
        if e["do"] == "enter" and k in REAL_KINDS:
            hits.append(("document_enter", e["at_ms"]))
        elif e["do"] == "enter" and k == "title_card":
            hits.append(("title_card", e["at_ms"]))
        elif e["do"] == "stamp":
            hits.append(("stamp", e["at_ms"]))
        elif e["do"] == "draw" and k == "chart":
            hits.append(("chart", e["at_ms"]))
    return hits


def add_event_sfx(tl: dict, ep_dir: Path, key: str) -> list[str]:
    """Lay a library sound on each event that has one (it takes the place of the world's foley at the same
    moment). Copies the files into the episode's audio/sfx/library/. Returns the events with no files."""
    missing = []
    for event, at in event_hits(tl):
        src = pick(files(SFX_DIR / event, (".wav",)), f"{key}/{event}/{at}")
        if src is None:
            missing.append(event)
            continue
        rel = Path("audio/sfx/library") / event / src.name
        (ep_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        if not (ep_dir / rel).exists() or (ep_dir / rel).stat().st_size != src.stat().st_size:
            shutil.copyfile(src, ep_dir / rel)
        tl["sfx"] = [s for s in tl["sfx"] if not (s.get("foley") and s["at_ms"] == at)]
        tl["sfx"].append({"at_ms": at, "src": rel.as_posix(), "gain_db": SFX_GAIN_DB[event]})
    tl["sfx"].sort(key=lambda s: s["at_ms"])
    return sorted(set(missing))


def needs_report(moods: dict[str, list[str]], events: dict[str, list[str]]) -> str:
    """Markdown: which library folders the episode wanted and found empty (mood -> chapters, event -> chapters)."""
    lines = ["# Sound library: files this episode needs", "",
             "The build went on without them. Put your own licensed files in these folders and build again;",
             "picks are deterministic, so the film sounds the same on every rebuild.", ""]
    if moods:
        lines += ["## Music (library/music/<mood>/, .wav .mp3 .flac .ogg, at least one track each)", ""]
        lines += [f"- `library/music/{m}/` for {', '.join(chs)}" for m, chs in sorted(moods.items())]
        lines.append("")
    if events:
        lines += ["## Effects (library/sfx/<event>/, .wav, 2-4 variants each so repeats differ)", ""]
        lines += [f"- `library/sfx/{e}/` ({_what(e)}) for {', '.join(chs)}" for e, chs in sorted(events.items())]
        lines.append("")
    return "\n".join(lines)


def _what(event: str) -> str:
    return {"document_enter": "paper or photo laid on the desk, short, soft",
            "title_card": "a low hit or whoosh under a title, 0.5-1.5 s",
            "stamp": "a rubber stamp thump, dry",
            "chart": "a pencil or marker line, 0.5-1 s"}[event]
