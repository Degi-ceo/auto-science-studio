import wave
import math
import struct
import random
from pathlib import Path
from src.config import ASSETS_DIR

SAMPLE_RATE = 44100


def _write_wav(path: Path, samples: list[float]):
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(frames)


def ensure_sfx_assets():
    """Creates clean procedural SFX (whoosh, pop, bass_hit) if custom WAVs are not provided."""
    sfx_dir = ASSETS_DIR / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)

    whoosh_path = sfx_dir / "whoosh.wav"
    if not whoosh_path.exists():
        dur = 0.28
        n = int(SAMPLE_RATE * dur)
        samples = []
        lp = 0.0
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 1.5
            noise = random.uniform(-1.0, 1.0)
            alpha = 0.05 + 0.35 * math.sin(math.pi * t)
            lp = lp + alpha * (noise - lp)
            samples.append(lp * env * 0.45)
        _write_wav(whoosh_path, samples)

    pop_path = sfx_dir / "pop.wav"
    if not pop_path.exists():
        dur = 0.11
        n = int(SAMPLE_RATE * dur)
        samples = []
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-t * 42.0)
            freq = 320.0 + 950.0 * (i / n)
            samples.append(math.sin(2 * math.pi * freq * t) * env * 0.5)
        _write_wav(pop_path, samples)

    bass_path = sfx_dir / "bass_hit.wav"
    if not bass_path.exists():
        dur = 0.55
        n = int(SAMPLE_RATE * dur)
        samples = []
        for i in range(n):
            t = i / SAMPLE_RATE
            env = math.exp(-t * 6.5)
            freq = 95.0 * math.exp(-t * 2.2) + 38.0
            samples.append(math.sin(2 * math.pi * freq * t) * env * 0.65)
        _write_wav(bass_path, samples)

    print(f"[OK] SFX verified in {sfx_dir}")
