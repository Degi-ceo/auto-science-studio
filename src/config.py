import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

INPUT_DIR = ROOT_DIR / "input"
ASSETS_DIR = ROOT_DIR / "assets"
BUILD_DIR = ROOT_DIR / "build"
OUTPUT_DIR = ROOT_DIR / "output"
SCHEMAS_DIR = ROOT_DIR / "schemas"
REMOTION_DIR = ROOT_DIR / "remotion"

for d in (INPUT_DIR, ASSETS_DIR, BUILD_DIR, OUTPUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "").strip()
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base").strip()
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu").strip()

PALETTE = {
    "background": "#0B151E",
    "amber": "#F59E0B",
    "cyan": "#38BDF8",
    "white": "#F8FAFC",
    "highlight_rgba": (255, 230, 0, 115),
}

FORMATS = {
    "short": {"width": 1080, "height": 1920, "fps": 30, "composition": "ScienceShort"},
    "long": {"width": 1920, "height": 1080, "fps": 30, "composition": "ScienceLong"},
}
