"""Voice normalisation and sound effects."""
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

from studio import config

TARGET = "I=-14:TP=-1.5:LRA=11"
SR = 48000


class AudioError(Exception):
    pass


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise AudioError(f"{cmd[0]} failed: {p.stderr.strip()[-400:]}")
    return p


def _loudnorm(src: Path, dest: Path, channels: int) -> None:
    """Two-pass loudness normalisation to -14 LUFS, 48 kHz WAV."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    first = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                  f"loudnorm={TARGET}:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", first.stderr, re.S)
    if not m:
        raise AudioError("could not read loudness measurement from ffmpeg")
    s = json.loads(m.group(0))
    measured = (f"measured_I={s['input_i']}:measured_TP={s['input_tp']}:measured_LRA={s['input_lra']}"
                f":measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=true")
    _run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(src), "-af",
          f"loudnorm={TARGET}:{measured}", "-ar", str(SR), "-ac", str(channels), str(dest)])


def normalize_voice(src: Path, dest: Path) -> None:
    _loudnorm(src, dest, 1)


def normalize_music(src: Path, dest: Path) -> None:
    """Music at the same loudness as the voice, so the render's music gains mean dB under the voice."""
    _loudnorm(src, dest, 2)


def duration_ms(path: Path) -> int:
    p = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
              "-of", "default=nw=1:nk=1", str(path)])
    return int(float(p.stdout.strip()) * 1000)


def _write_wav(path: Path, samples: np.ndarray) -> None:
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def synth_sfx(out_dir: Path = config.SFX_DIR) -> None:
    """Generate the three effects once. The WAV files are committed to the repo."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)

    t = np.arange(int(SR * 0.6)) / SR  # hit: low thump with a soft click
    hit = np.sin(2 * np.pi * (48 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
    hit += 0.25 * rng.standard_normal(t.size) * np.exp(-t * 90)
    _write_wav(out_dir / "hit.wav", 0.8 * hit)

    t = np.arange(int(SR * 0.09)) / SR  # pop: short rising blip
    pop = np.sin(2 * np.pi * (420 * t + 2800 * t * t)) * np.exp(-t * 38)
    _write_wav(out_dir / "pop.wav", 0.7 * pop)

    t = np.arange(int(SR * 0.4)) / SR  # whoosh: band-limited noise swell
    noise = rng.standard_normal(t.size)
    kernel = np.hanning(96)
    noise = np.convolve(noise, kernel / kernel.sum(), mode="same")
    env = np.sin(np.pi * t / t[-1]) ** 2
    _write_wav(out_dir / "whoosh.wav", 2.2 * noise * env)


def _bandnoise(rng, n: int, width: int) -> np.ndarray:
    k = np.hanning(width)
    return np.convolve(rng.standard_normal(n), k / k.sum(), mode="same")


def _swell(n: int, power: float) -> np.ndarray:
    return np.sin(np.pi * np.linspace(0, 1, n)) ** power  # exact zero at both ends, never negative


def _peak(samples: np.ndarray, dbfs: float) -> np.ndarray:
    return samples * (10 ** (dbfs / 20) / np.max(np.abs(samples)))


FOLEY_PEAK_DBFS = -6.0  # files sit at one peak level; the world's gain_db sets how loud they play


def synth_foley(out_dir: Path = config.SFX_DIR / "foley") -> None:
    """Quiet sounds of a desk, made once and committed: paper sliding, pencil strokes, a stamp, a tick.
    Worlds name them in their `foley` map (PLAN_v5 5.3); the compiler lays them under the matching actions."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    sounds: dict[str, np.ndarray] = {}
    for i, (dur, width) in enumerate(((0.45, 9), (0.38, 12)), start=1):  # paper slide: soft hiss swell
        n = int(SR * dur)
        hiss = _bandnoise(rng, n, width) - 0.6 * _bandnoise(rng, n, 60)
        sounds[f"paper_slide_{i}"] = hiss * _swell(n, 1.5)
    for i, strokes in enumerate((3, 4), start=1):  # pencil: short scratchy strokes
        total = int(SR * 0.7)
        sig = np.zeros(total)
        for k in range(strokes):
            a = k * total // strokes
            n = total // strokes - int(SR * 0.03)
            wobble = 1 + 0.5 * np.sin(2 * np.pi * 37 * np.arange(n) / SR)
            sig[a:a + n] += _bandnoise(rng, n, 3) * _swell(n, 2) * wobble
        sounds[f"pencil_{i}"] = sig
    t = np.arange(int(SR * 0.25)) / SR  # stamp: dull thump with a paper slap
    thump = np.sin(2 * np.pi * (90 + 40 * np.exp(-t * 40)) * t) * np.exp(-t * 28)
    sounds["stamp"] = thump + 0.9 * _bandnoise(rng, t.size, 4) * np.exp(-t * 120)
    t = np.arange(int(SR * 0.05)) / SR  # tick: a soft wooden click
    sounds["tick"] = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 160)
    for name, samples in sounds.items():
        _write_wav(out_dir / f"{name}.wav", _peak(samples, FOLEY_PEAK_DBFS))


if __name__ == "__main__":
    synth_sfx()
    synth_foley()
    print("wrote", ", ".join(str(p.relative_to(config.SFX_DIR)) for p in sorted(config.SFX_DIR.rglob("*.wav"))))
