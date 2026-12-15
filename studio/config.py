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
MAX_SFX = 3
# A stamp is placed by its centre, in fractions of the frame: clear of the app's buttons and of the captions.
STAMP_ZONE = (0.25, 0.65, 0.16, 0.6)
STAMP_MAX_CHARS = 12
MAX_PUNCH = 1  # the hard punch-in is kept for the one surprise of an episode
MAX_ON_SCREEN_WORDS = 6
MAX_QUOTE_CARD_CHARS = 220
FIRST_BLOCK_TYPES = {"commons_photo", "cutout", "paper_figure", "paper_video", "manual"}
VIDEO_EXTENSIONS = (".mp4", ".mov", ".webm", ".m4v", ".wmv", ".avi", ".ogv")
MIN_VIDEO_RATE = 0.4  # slowest playback allowed when a clip is shorter than its screen time
MAX_SHOT_MS = 3500  # longest stretch with nothing new on screen (PLAN.md 12, until the pattern set says otherwise)
SCENES_INDEX = ROOT_DIR / "remotion" / "src" / "scenes" / "index.ts"
SCENE_SCHEMAS_DIR = ROOT_DIR / "schemas" / "scenes"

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
_LICENSE_RULES = [
    (0, re.compile(r"^(cc0|cc0 1\.0|public domain|pd[- ].*|pdm.*|no restrictions)$", re.I)),
    (1, re.compile(r"^cc by \d(\.\d)?( [a-z-]+)?$", re.I)),
    (2, re.compile(r"^cc by-sa \d(\.\d)?( [a-z-]+)?$", re.I)),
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
