"""Paths and constants shared by the whole pipeline."""
import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EPISODES_DIR = ROOT_DIR / "episodes"
SCHEMA_PATH = ROOT_DIR / "schemas" / "script.schema.json"
REMOTION_DIR = ROOT_DIR / "remotion"
CACHE_DIR = ROOT_DIR / ".cache"
SFX_DIR = Path(__file__).resolve().parent / "sfx"

FPS = 30
FORMATS = {"short": {"width": 1080, "height": 1920}}

# Short-form limits (PLAN.md 4.1)
SHORT_WORDS = (110, 230)
SHORT_BLOCKS = (5, 12)
STAMP_MAX_CHARS = 12
MAX_PUNCH = 1  # the hard punch-in is kept for the one surprise of an episode
VIDEO_EXTENSIONS = (".mp4", ".mov", ".webm", ".m4v", ".wmv", ".avi", ".ogv")

# Alignment
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
MIN_ALIGN_COVERAGE = 0.85
BLOCK_LEAD_MS = 80
EST_WPM = 165
EST_BLOCK_PAUSE_MS = 250

# Network
CONTACT = os.getenv("STUDIO_CONTACT", "educational video pipeline")
USER_AGENT = f"AutoScienceStudio/2.0 ({CONTACT})"
THUMB_WIDTH = 1920
MIN_IMAGE_WIDTH = 1200

# Browser used by Remotion. Override with STUDIO_BROWSER on other machines.
BROWSER = os.getenv("STUDIO_BROWSER", "/opt/pw-browsers/chromium_headless_shell")

# Licence policy: lower rank is preferred. Anything not matched is rejected.
# Share-alike (CC BY-SA) is recognised but off by default: an episode turns it on with
# meta.allow_share_alike in its script.json (PLAN_v5.md section 3).
SHARE_ALIKE_RANK = 2
ALLOW_SHARE_ALIKE = False
_LICENSE_RULES = [
    (0, re.compile(r"^(cc0|cc0 1\.0|public domain|pd[- ].*|pdm.*|no restrictions)$", re.I)),
    # The version is optional: Europe PMC gives the open-access licence as plain "CC BY".
    (1, re.compile(r"^cc by( \d(\.\d)?( [a-z-]+)?)?$", re.I)),
    (2, re.compile(r"^cc by-sa( \d(\.\d)?( [a-z-]+)?)?$", re.I)),
]


def license_rank(short_name: str | None) -> int | None:
    """Rank of an allowed licence, or None when the licence is not allowed."""
    if not short_name:
        return None
    name = short_name.strip().replace("CC-BY", "CC BY")
    for rank, rx in _LICENSE_RULES:
        if rx.match(name):
            return rank
    return None


def episode_dir(slug: str) -> Path:
    d = EPISODES_DIR / slug
    if not d.is_dir():
        raise FileNotFoundError(f"No such episode: {d}")
    return d
