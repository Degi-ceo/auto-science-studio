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


FADE_MS = 5       # crossfade across a cut, so it does not click


def quiet_runs(x: np.ndarray, sr: int, rms: float = config.PAUSE_RMS, frame_ms: int = 10) -> list[tuple[int, int]]:
    """Stretches (start, end) in samples, whole frames of `frame_ms`, quieter than `rms`."""
    n = sr * frame_ms // 1000
    frames = x[: len(x) // n * n].reshape(-1, n)
    quiet = np.sqrt((frames.astype(np.float64) ** 2).mean(axis=1)) < rms
    out, start = [], None
    for i, q in enumerate(np.append(quiet, False)):
        if q and start is None:
            start = i
        elif not q and start is not None:
            out.append((start * n, min(i * n, len(x))))
            start = None
    return out


def tighten_pauses(x: np.ndarray, sr: int, above_ms: int = config.PAUSE_ABOVE_MS,
                   to_ms: int = config.PAUSE_TO_MS) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """Shorten every pause inside the speech that is longer than `above_ms` to `to_ms`, cutting its middle with a
    short crossfade. Silence before the first sound and after the last is left alone. Returns the samples and the
    cuts as (start, end) in samples of the input."""
    runs = quiet_runs(x, sr)
    above, keep, fade = sr * above_ms // 1000, sr * to_ms // 1000, sr * FADE_MS // 1000
    cuts = []
    for a, b in runs:
        if a == 0 or b >= len(x) or b - a <= above:
            continue
        half = keep // 2
        cuts.append((a + half, b - (keep - half) - fade))   # the fade overlaps, so the pause comes out at to_ms
    if not cuts:
        return x, []
    parts, pos = [], 0
    for a, b in cuts:
        head, tail = x[pos:a].astype(np.float64), x[b:b + fade].astype(np.float64)
        n = min(fade, len(tail), len(head))
        if n:
            ramp = np.linspace(0, 1, n)
            head[-n:] = head[-n:] * (1 - ramp) + tail[:n] * ramp
        parts.append(head)
        pos = b + n
    parts.append(x[pos:].astype(np.float64))
    return np.concatenate(parts), cuts


def _read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise AudioError(f"{path}: expected 16-bit mono WAV")
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    return x, sr


def normalize_voice(src: Path, dest: Path, tighten: bool = False) -> list[tuple[int, int]]:
    """Loudness-normalise the voice to `dest`; with `tighten` (FORMATS tighten_pauses), shorten its long inner
    pauses too. This happens before alignment, so the transcript cache keys on the tightened file.
    Returns the cuts in ms of the normalised recording."""
    _loudnorm(src, dest, 1)
    if not tighten:
        return []
    x, sr = _read_wav(dest)
    y, cuts = tighten_pauses(x, sr)
    if cuts:
        pcm = (np.clip(y, -1, 32767 / 32768) * 32768).astype("<i2")
        with wave.open(str(dest), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(pcm.tobytes())
    return [(a * 1000 // sr, b * 1000 // sr) for a, b in cuts]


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
