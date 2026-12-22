"""Paths and constants shared by the whole pipeline."""
import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def load_dotenv(path: Path = ROOT_DIR / ".env") -> None:
    """KEY=VALUE lines of .env into the environment; a variable already set wins. No quoting rules beyond
    stripping one pair of quotes; lines starting with # are comments. Values are never printed."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        os.environ.setdefault(key.strip(), value)


load_dotenv()
EPISODES_DIR = ROOT_DIR / "episodes"
CHAPTER_SCHEMA_PATH = ROOT_DIR / "schemas" / "chapter_script.schema.json"
EPISODE_SCHEMA_PATH = ROOT_DIR / "schemas" / "episode.schema.json"
REMOTION_DIR = ROOT_DIR / "remotion"
CACHE_DIR = ROOT_DIR / ".cache"
SFX_DIR = Path(__file__).resolve().parent / "sfx"

FPS = 30
# Frame geometry per format (PLAN_v5 4). `safe`: where elements may sit (left, top, right, bottom in pixels),
# inside the frame margins and clear of burned-in captions; `picture_y`: where a framed element is centred
# when the camera looks at it. A 9:16 short burns captions in at y 1290, under the picture band and above
# the platform's own buttons; a 16:9 video ships them as subtitles.srt.
# `tighten_pauses`: a short shortens the pauses inside the recording before alignment (audio.normalize_voice);
# a long video keeps the speaker's own pace.
FORMATS = {
    "short_9x16": {"width": 1080, "height": 1920, "captions": "burned",
                   "safe": [60, 100, 1020, 1260], "picture_y": 700, "tighten_pauses": True},
    "long_16x9": {"width": 1920, "height": 1080, "captions": "srt_only",
                  "safe": [96, 72, 1824, 1008], "picture_y": 540, "tighten_pauses": False},
}

# Script length limits live in domains/<id>.json (PLAN_v5 3).
STAMP_MAX_CHARS = 12
FROZEN_MIN_S = 2.5   # studio/watch.py: a picture unchanged this long is frozen; the compiler keeps every gap under it
MAX_PUNCH = 1  # the hard punch-in is kept for the one surprise of an episode
VIDEO_EXTENSIONS = (".mp4", ".mov", ".webm", ".m4v", ".wmv", ".avi", ".ogv")

# Pause tightening (FORMATS tighten_pauses): a pause inside the recording longer than PAUSE_ABOVE_MS becomes
# PAUSE_TO_MS; the silence before the first word and after the last is kept as recorded.
PAUSE_ABOVE_MS = 320
PAUSE_TO_MS = 180
PAUSE_RMS = 0.01          # about -40 dBFS on the normalised voice, as align.SILENCE_RMS

# Alignment
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
MIN_ALIGN_COVERAGE = 0.85
BLOCK_LEAD_MS = 80
EST_WPM = 165
EST_BLOCK_PAUSE_MS = 250

# Network
# Wikimedia's User-Agent policy (https://meta.wikimedia.org/wiki/User-Agent_policy): name the bot, give a way to
# reach its operator (an e-mail address or a web page) and the library. STUDIO_CONTACT holds that contact; without
# it the pipeline makes no live request to Wikimedia (sources/wikimedia.py), only cache hits.
CONTACT = os.getenv("STUDIO_CONTACT", "").strip()


def user_agent(contact: str = CONTACT) -> str:
    import requests
    who = f" ({contact})" if contact else ""
    return f"AutoScienceStudioBot/2.0{who} python-requests/{requests.__version__}"


USER_AGENT = user_agent()
# Originals wider than THUMB_ABOVE are fetched as a THUMB_WIDTH thumbnail; narrower ones as they are.
THUMB_WIDTH = 1920      # a standard Wikimedia width: a non-standard one now comes back as the original (2026-12)
THUMB_ABOVE = 2400
WIKIMEDIA_CACHE = CACHE_DIR / "wikimedia"
MET_CACHE = CACHE_DIR / "met"          # The Met Collection API (CC0 open access), sources/met.py
PEXELS_CACHE = CACHE_DIR / "pexels"    # Pexels API (Pexels License, needs PEXELS_API_KEY), sources/pexels.py
ARCHIVE_CACHE = CACHE_DIR / "archive"  # Internet Archive films (PD, CC0, CC BY), sources/archive.py
OPENALEX_CACHE = CACHE_DIR / "openalex"    # OpenAlex works: abstracts, open versions (sources/openalex.py)
CROSSREF_CACHE = CACHE_DIR / "crossref"    # Crossref DOI metadata (sources/crossref.py)
WIKIPEDIA_CACHE = CACHE_DIR / "wikipedia"  # en.wikipedia.org article text, a secondary source (sources/wikipedia.py)
MIN_IMAGE_WIDTH = 1200

# Browser used by Remotion. Override with STUDIO_BROWSER on other machines.
BROWSER = os.getenv("STUDIO_BROWSER", "/opt/pw-browsers/chromium_headless_shell")

# Licence policy: lower rank is preferred. Anything not matched is rejected.
# Share-alike (CC BY-SA) is recognised but off by default: an episode turns it on with
# meta.allow_share_alike in its episode.json (PLAN_v5.md section 3).
SHARE_ALIKE_RANK = 2
ALLOW_SHARE_ALIKE = False
_LICENSE_RULES = [
    (0, re.compile(r"^(cc0|cc0 1\.0|public domain|pd[- ].*|pdm.*|no restrictions)$", re.I)),
    # The version is optional: Europe PMC gives the open-access licence as plain "CC BY".
    (1, re.compile(r"^cc by( \d(\.\d)?( [a-z-]+)?)?$", re.I)),
    (2, re.compile(r"^cc by-sa( \d(\.\d)?( [a-z-]+)?)?$", re.I)),
    # Pexels: free to use, no attribution required, but not CC0 (no selling unaltered copies, no implied
    # endorsement by people shown). Only a domain that lists "Pexels" takes it (stock b-roll, essays).
    (3, re.compile(r"^pexels license$", re.I)),
]
PEXELS_RANK = 3


def license_rank(short_name: str | None) -> int | None:
    """Rank of an allowed licence, or None when the licence is not allowed."""
    if not short_name:
        return None
    name = short_name.strip().replace("CC-BY", "CC BY")
    for rank, rx in _LICENSE_RULES:
        if rx.match(name):
            return rank
    return None


def license_class(short_name: str | None) -> str | None:
    """The class a domain profile names a licence by: "PD", "CC0", "CC BY", "CC BY-SA", or None."""
    rank = license_rank(short_name)
    if rank == 0:
        return "CC0" if short_name.strip().lower().startswith("cc0") else "PD"
    return {1: "CC BY", SHARE_ALIKE_RANK: "CC BY-SA", PEXELS_RANK: "Pexels"}.get(rank)


def episode_dir(slug: str) -> Path:
    d = EPISODES_DIR / slug
    if not d.is_dir():
        raise FileNotFoundError(f"No such episode: {d}")
    return d
