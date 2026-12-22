"""Deterministic sound beds for the blackfiles films: music, ambience and hits made from code.

No samples and no paid generation: every layer is synthesised with numpy/scipy from a fixed seed, so the
same request always gives the same file. Results are cached as 48 kHz stereo WAV in `.cache/sfx/`, keyed
by the layer's name and parameters.

    music(dur_s)                 dark drone with a slow pulse
    ambience(kind, dur_s)        street_rain | tunnel | vault_hum | ocean | hall
    hit(kind)                    boom (sub-boom) | whoosh | click

`layers_for_film` turns a film's plan (shot spans, ambiences, hit times) into three full-length stereo
arrays; studio/mix.py ducks them under the voice.
"""
from __future__ import annotations

import hashlib
import json
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

from studio import config
from studio.audio import SR

CACHE = config.CACHE_DIR / "sfx"
AMBIENCES = ("street_rain", "tunnel", "vault_hum", "ocean", "hall", "telegraph", "crowd", "fire")
HITS = ("boom", "whoosh", "click")


class SoundGenError(Exception):
    pass


# --- io ---------------------------------------------------------------------------------------------

def write_wav(path: Path, x: np.ndarray) -> Path:
    """Stereo (n, 2) or mono (n,) float in -1..1 to 16-bit PCM."""
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != SR or w.getsampwidth() != 2:
            raise SoundGenError(f"{path}: expected 16-bit {SR} Hz")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32767
        return x.reshape(-1, w.getnchannels())


def _cached(name: str, params: dict, make) -> np.ndarray:
    key = hashlib.sha256(json.dumps([name, params, SR], sort_keys=True).encode()).hexdigest()[:16]
    path = CACHE / f"{name}_{key}.wav"
    if path.exists():
        return read_wav(path)
    x = make()
    write_wav(path, x)
    return read_wav(path)


# --- building blocks --------------------------------------------------------------------------------

def _rng(*seed) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(repr(seed).encode()).hexdigest()[:8], 16))


def _band(x: np.ndarray, lo: float | None, hi: float | None, order: int = 2) -> np.ndarray:
    if lo and hi:
        sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, btype="highpass", fs=SR, output="sos")
    else:
        sos = butter(order, hi, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)


def _norm(x: np.ndarray, peak: float = 0.5) -> np.ndarray:
    m = float(np.max(np.abs(x))) or 1.0
    return x / m * peak


def _brown(n: int, rng) -> np.ndarray:
    b = np.cumsum(rng.standard_normal(n))
    b -= _band(b, None, 0.5, 1)  # remove the drift
    return _norm(b, 1.0)


def _stereo(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    return np.stack([left, right], axis=1).astype(np.float32)


def _fade(x: np.ndarray, in_s: float = 0.5, out_s: float = 0.8) -> np.ndarray:
    n = len(x)
    env = np.ones(n, dtype=np.float32)
    a, b = min(n, int(in_s * SR)), min(n, int(out_s * SR))
    if a:
        env[:a] = np.linspace(0, 1, a)
    if b:
        env[n - b:] = np.minimum(env[n - b:], np.linspace(1, 0, b))
    return x * (env[:, None] if x.ndim == 2 else env)


# --- layers -----------------------------------------------------------------------------------------

def music(dur_s: float, root_hz: float = 55.0, pulse_s: float = 1.6, seed: int = 1) -> np.ndarray:
    """A dark drone (root, fifth, a minor third above, slow beating) with a soft low pulse."""
    def make():
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        rng = _rng("music", seed)
        lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)
        tones = (np.sin(2 * np.pi * root_hz * t) + 0.6 * np.sin(2 * np.pi * root_hz * 1.5 * t + 0.3)
                 + 0.35 * np.sin(2 * np.pi * root_hz * 2.4 * t) * lfo
                 + 0.25 * np.sin(2 * np.pi * (root_hz * 2 + 0.4) * t))
        air = _band(rng.standard_normal(n), 200, 900) * (0.15 + 0.1 * lfo)
        beat = np.zeros(n)
        k = int(pulse_s * SR)
        thump = np.sin(2 * np.pi * 48 * np.arange(int(0.35 * SR)) / SR) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.09)
        for i in range(int(0.8 * SR), n, k):
            beat[i:i + len(thump)] += thump[:n - i]
        mono = _band(tones * 0.5 + air, None, 1800) + 0.8 * beat
        left = mono + 0.1 * _band(rng.standard_normal(n), 300, 700)
        right = mono + 0.1 * _band(rng.standard_normal(n), 300, 700)
        return _fade(_norm(_stereo(left, right), 0.5), 1.5, 1.5)
    return _cached("music", {"dur": round(dur_s, 3), "root": root_hz, "pulse": pulse_s, "seed": seed}, make)


def ambience(kind: str, dur_s: float, seed: int = 1) -> np.ndarray:
    if kind not in AMBIENCES:
        raise SoundGenError(f"unknown ambience '{kind}' (known: {', '.join(AMBIENCES)})")

    def make():
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        rng = _rng("amb", kind, seed)
        ch = []
        for c in range(2):
            w = rng.standard_normal(n)
            if kind == "street_rain":
                x = _band(w, 1500, 9000) * 0.6
                drops = np.zeros(n)
                for i in rng.integers(0, n, int(dur_s * 40)):
                    m = min(n - i, 240)
                    drops[i:i + m] += rng.uniform(0.2, 1) * np.exp(-np.arange(m) / 30) * rng.standard_normal(m)
                x += _band(drops, 2000, 8000) * 0.8 + _band(_brown(n, rng), 40, 200) * 0.3
            elif kind == "tunnel":
                x = _band(_brown(n, rng), 25, 160) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * t + c))
                x += _band(w, 400, 1200) * 0.05
            elif kind == "vault_hum":
                x = (0.5 * np.sin(2 * np.pi * 50 * t) + 0.25 * np.sin(2 * np.pi * 100 * t + c)
                     + 0.12 * np.sin(2 * np.pi * 150 * t)) * 0.5 + _band(w, 2000, 6000) * 0.04
            elif kind == "ocean":
                swell = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + c * 0.7) ** 2
                x = _band(_brown(n, rng), 60, 900) * swell + _band(w, 600, 3000) * swell ** 3 * 0.25
            elif kind == "telegraph":
                # a printing telegraph: dry clicks in uneven bursts over a low room tone
                x = _band(_brown(n, rng), 40, 300) * 0.15
                tick = np.exp(-np.arange(int(0.02 * SR)) / (0.0025 * SR))
                at = 0.0
                while at < dur_s:
                    burst = rng.integers(2, 7)
                    for _ in range(burst):
                        i = int(at * SR)
                        if i >= n:
                            break
                        m = min(n - i, len(tick))
                        body = np.sin(2 * np.pi * rng.uniform(1800, 2600) * np.arange(m) / SR)
                        x[i:i + m] += tick[:m] * body * rng.uniform(0.5, 1.0)
                        at += rng.uniform(0.07, 0.13)
                    at += rng.uniform(0.15, 0.5)
            elif kind == "crowd":
                # many voices far off: formant-band noise with slow swells and the odd cheer
                swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + c) * np.sin(2 * np.pi * 0.05 * t + 2 * c)
                x = (_band(w, 300, 900) * 0.6 + _band(rng.standard_normal(n), 1000, 2600) * 0.3) * swell
                for i in rng.integers(0, n, max(1, int(dur_s / 2.5))):
                    m = min(n - i, int(0.9 * SR))
                    env = np.sin(np.pi * np.arange(m) / m) ** 2
                    x[i:i + m] += _band(rng.standard_normal(m), 500, 2000) * env * 0.8
            elif kind == "fire":
                # a roar and crackle
                x = _band(_brown(n, rng), 30, 250) * 0.6
                for i in rng.integers(0, n, int(dur_s * 25)):
                    m = min(n - i, 300)
                    x[i:i + m] += rng.uniform(0.2, 1) * np.exp(-np.arange(m) / 25) * rng.standard_normal(m)
                x = x + _band(w, 2000, 7000) * 0.05
            else:  # hall
                x = _band(w, 120, 900) * 0.25 + _band(_brown(n, rng), 30, 120) * 0.4
            ch.append(x)
        return _fade(_norm(_stereo(*ch), 0.5), 1.0, 1.0)
    return _cached(f"amb_{kind}", {"dur": round(dur_s, 3), "seed": seed}, make)


def hit(kind: str, seed: int = 1) -> np.ndarray:
    if kind not in HITS:
        raise SoundGenError(f"unknown hit '{kind}' (known: {', '.join(HITS)})")

    def make():
        rng = _rng("hit", kind, seed)
        if kind == "boom":
            n = int(1.6 * SR)
            t = np.arange(n) / SR
            f = 32 + 58 * np.exp(-t / 0.12)
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
            x += _band(rng.standard_normal(n), None, 400) * np.exp(-t / 0.05) * 0.6
            x = np.tanh(1.6 * x)
        elif kind == "whoosh":
            n = int(0.7 * SR)
            t = np.arange(n) / SR
            env = np.sin(np.pi * np.clip(t / 0.7, 0, 1)) ** 2
            lo = _band(rng.standard_normal(n), 300, 1500)
            hi = _band(rng.standard_normal(n), 1500, 6000)
            mixk = np.clip(t / 0.7, 0, 1)
            x = (lo * (1 - mixk) + hi * mixk) * env
        else:  # click
            n = int(0.12 * SR)
            t = np.arange(n) / SR
            x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.004) + _band(rng.standard_normal(n), 3000, 9000) * np.exp(-t / 0.002) * 0.5
        return _norm(_stereo(x, x), 0.7)
    return _cached(f"hit_{kind}", {"seed": seed}, make)


# --- a film's beds ----------------------------------------------------------------------------------

def place(bed: np.ndarray, clip: np.ndarray, at_s: float, gain: float = 1.0) -> None:
    i = int(round(at_s * SR))
    if i >= len(bed) or i < 0:
        return
    m = min(len(clip), len(bed) - i)
    bed[i:i + m] += clip[:m] * gain


def db(x: float) -> float:
    return 10 ** (x / 20)


def layers_for_film(dur_s: float, spans: list[dict], hits: list[dict], levels: dict) -> dict[str, np.ndarray]:
    """Music, ambience and hits for a film of dur_s.

    spans: [{"start_s", "end_s", "ambience"}] one per shot; neighbouring shots with the same ambience share
    one bed, a change crossfades over 0.6 s. hits: [{"at_s", "kind"}]. levels: the world's sound block (dB).
    """
    n = int(round(dur_s * SR))
    mus = np.zeros((n, 2), np.float32)
    place(mus, music(dur_s), 0.0, db(levels["music_db"]) / 0.5)
    for sp in spans:  # a hush: the music drops out for the shot (a beat of quiet), fading 0.25 s each way
        if sp.get("hush"):
            env = np.ones(n, np.float32)
            a, b = int(sp["start_s"] * SR), int(sp["end_s"] * SR)
            f = int(0.25 * SR)
            env[max(0, a - f):a] = np.linspace(1, 0, a - max(0, a - f))
            env[a:b] = 0
            env[b:min(n, b + f)] = np.linspace(0, 1, min(n, b + f) - b)
            mus *= env[:, None]
    amb = np.zeros((n, 2), np.float32)
    xf = 0.6
    for sp in spans:
        if not sp.get("ambience"):
            continue
        a, b = max(0.0, sp["start_s"] - xf / 2), min(dur_s, sp["end_s"] + xf / 2)
        bed = _fade(ambience(sp["ambience"], b - a)[: int((b - a) * SR)], xf, xf)
        place(amb, bed, a, db(levels["ambience_db"]) / 0.5)
    hit_bed = np.zeros((n, 2), np.float32)
    for h in hits:
        place(hit_bed, hit(h["kind"]), h["at_s"], db(levels["hit_db"]) / 0.7)
    return {"music": mus, "ambience": amb, "hits": hit_bed}
