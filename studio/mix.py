"""Sound after the render, in two steps (PLAN_v5 6.4).

A chapter's picture is rendered silent; `chapter_sound` lays its voice and effects under it
(chapter.wav for the assembly, and a preview mp4). Music, which runs on across chapters, and the
loudness of the whole film are added when the chapters are joined (studio/assemble.py, `music_graph`).
"""
import re
from pathlib import Path

from studio.audio import AudioError, SR, _run

FORMAT = f"aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo"
MUSIC_DB = -5      # music (already at the voice's loudness) in pauses
SFX_DB = -18
# threshold about -30 dBFS so ordinary speech triggers it; slow release so pauses inside a sentence do not pump.
# Ratio 2 (was 3) with MUSIC_DB -5 (was -6): about 3.5 dB more music under the voice (owner's review, south_sea).
DUCK = "sidechaincompress=threshold=0.03:ratio=2:attack=20:release=500:makeup=1"
FADE_OUT_S = 1.2
CEILING = 0.79  # about -2 dBFS, leaves room for the peaks AAC encoding adds


def _summary(log: str) -> dict:
    """Integrated loudness and true peak from ffmpeg's ebur128 summary."""
    tail = log[log.rindex("Summary:"):]
    i = re.search(r"I:\s*(-?[0-9.]+) LUFS", tail)
    tp = re.search(r"Peak:\s*(-?[0-9.]+) dBFS", tail)
    if not i or not tp:
        raise AudioError("could not read the loudness summary from ffmpeg")
    return {"i": float(i.group(1)), "tp": float(tp.group(1))}


DROP_DEPTH = 0.75   # a still takes the music down by this share (about -12 dB)
DROP_RAMP_S = 0.35


def sfx_events(timeline: dict) -> list[tuple[int, str, float]]:
    """(at_ms, src, gain_db): an accent plays at SFX_DB, a foley sound at the level its world gave it."""
    return [(e["at_ms"], e["src"], e.get("gain_db", SFX_DB)) for e in timeline["sfx"]]


def drop_gain(drops: list[list[int]], depth: float = DROP_DEPTH) -> str | None:
    """ffmpeg volume expression: 1 normally, lower by `depth` inside each span (a still; a hush at depth 1 is
    silence), with short ramps."""
    if not drops:
        return None
    r = DROP_RAMP_S
    ramps = [f"clip(min((t-{a / 1000:.3f}+{r})/{r}\\,({b / 1000:.3f}+{r}-t)/{r})\\,0\\,1)" for a, b in drops]
    expr = ramps[0]
    for x in ramps[1:]:
        expr = f"max({expr}\\,{x})"
    return f"volume='1-{depth:g}*{expr}':eval=frame"


def chapter_graph(timeline: dict) -> tuple[list[str], str]:
    """Input files (relative to the episode folder) and the ffmpeg graph of a chapter's dialogue:
    the voice and the effects, no music, trimmed to the chapter. A silent draft gets silence."""
    dur = timeline["duration_ms"] / 1000
    voice = timeline["audio"]["voice"]
    inputs = [voice] if voice else []
    parts = [f"[0:a]{FORMAT}[vox]" if voice else f"anullsrc=r={SR}:cl=stereo,atrim=0:{dur:.3f}[vox]"]
    mixed = ["[vox]"]
    for at_ms, src, gain_db in sfx_events(timeline):
        inputs.append(src)
        n = len(inputs) - 1
        parts.append(f"[{n}:a]{FORMAT},adelay={at_ms}:all=1,volume={gain_db}dB[s{n}]")
        mixed.append(f"[s{n}]")
    parts.append(f"{''.join(mixed)}amix=inputs={len(mixed)}:normalize=0:duration=first,apad,atrim=0:{dur:.3f},"
                 "alimiter=limit=0.84:attack=2:release=50:level=false[pre]")
    return inputs, ";".join(parts)


def music_graph(runs: list[tuple[int, float, float, bool, bool]], dur: float, drops: list[list[int]],
                fade_s: float, hushes: list[list[int]] = ()) -> str:
    """The ffmpeg graph that lays music under the dialogue of the whole film.

    Input 0 is the dialogue (voice and effects); each run is (input index, start s, end s, fades in,
    fades out): one track playing on over consecutive chapters that chose it, crossfading `fade_s`
    into the next. The music dips at stills (`drops`, in film time), stops at hushes and ducks under the
    dialogue."""
    parts = [f"[0:a]{FORMAT},asplit=2[sc][dlg]"]
    if not runs:
        parts.append("[sc]anullsink")
        parts.append(f"[dlg]alimiter=limit=0.84:attack=2:release=50:level=false[pre]")
        return ";".join(parts)
    labels = []
    for n, (idx, a, b, fade_in, fade_out) in enumerate(runs):
        length = b - a
        fi = (0.4 if a == 0 else fade_s) if fade_in else 0
        fo = (FADE_OUT_S if b >= dur else fade_s) if fade_out else 0
        chain = f"[{idx}:a]{FORMAT},aloop=loop=-1:size=2e9,atrim=0:{length:.3f},volume={MUSIC_DB}dB"
        if fi:
            chain += f",afade=t=in:d={fi:.3f}"
        if fo:
            chain += f",afade=t=out:st={max(0.0, length - fo):.3f}:d={fo:.3f}"
        chain += f",adelay={round(a * 1000)}:all=1[m{n}]"
        parts.append(chain)
        labels.append(f"[m{n}]")
    bed = f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{dur:.3f}"
    if g := drop_gain(drops):
        bed += f",{g}"
    if g := drop_gain(list(hushes), 1.0):
        bed += f",{g}"
    parts.append(bed + "[music]")
    parts.append(f"[music][sc]{DUCK}[duck]")
    parts.append(f"[dlg][duck]amix=inputs=2:normalize=0:duration=first,"
                 "alimiter=limit=0.84:attack=2:release=50:level=false[pre]")
    return ";".join(parts)


def _probe_duration(path: Path) -> float:
    p = _run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
              "-of", "default=nw=1:nk=1", str(path)])
    return float(p.stdout.strip())


def chapter_sound(timeline: dict, ep_dir: Path, silent_video: Path, dest: Path) -> Path:
    """Dialogue of one chapter as `dest` with .wav (lossless, for the assembly) and `dest` itself: the
    picture with that sound, a preview to watch. The sound is cut to the picture's exact length."""
    inputs, graph = chapter_graph(timeline)
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
    for src in inputs:
        if not (ep_dir / src).exists():
            raise AudioError(f"missing sound file: {src}")
        cmd += ["-i", str(ep_dir / src)]
    length = _probe_duration(silent_video)
    wav = dest.with_suffix(".wav")
    _run([*cmd, "-filter_complex", graph + f";[pre]apad,atrim=0:{length:.3f}[out]", "-map", "[out]",
          "-c:a", "pcm_s24le", str(wav)])
    _run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(silent_video), "-i", str(wav),
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
          "-movflags", "+faststart", str(dest)])
    return wav


def loudness(path: Path) -> dict:
    """Integrated loudness and true peak of a file."""
    return _summary(_run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                          "ebur128=peak=true", "-f", "null", "-"]).stderr)


def finish(premix: Path, picture: Path, dest: Path, target_i: float, voiced: bool = True) -> dict:
    """One gain to the target loudness, a limiter for the peaks it pushes over, joined with the picture
    without re-encoding it. Raises AudioError when the result misses the target. Returns measurements.

    A film with no voice at all (a silent `--draft`) keeps its levels: the effects stay where their
    world put them (e.g. -24 dB) instead of being pushed some 30 dB up to the voice's target loudness."""
    before = loudness(premix)
    # (loudnorm's second pass silently turns into a compressor when a single peak is in the way.)
    gain = target_i - before["i"] if voiced else 0.0
    _run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(picture), "-i", str(premix),
          "-af", f"volume={gain:.2f}dB,alimiter=limit={CEILING}:attack=2:release=50:level=false",
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-ar", str(SR),
          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(dest)])
    after = loudness(dest)
    if voiced and (abs(after["i"] - target_i) > 1.0 or after["tp"] > -1.0):
        raise AudioError(f"final sound is {after['i']} LUFS, true peak {after['tp']} dBTP "
                         f"(target {target_i} ± 1 LUFS, peak at most -1 dBTP)")
    return {"premix": before, "final": after, "gain_db": round(gain, 2), "normalized": voiced}


# --- blackfiles: four layers mixed in Python (studio/sound_gen.py) ------------------------------------

DUCK_THRESHOLD = 0.02     # voice RMS (about -34 dBFS) at which the beds are fully ducked
DUCK_ATTACK_S = 0.04
DUCK_RELEASE_S = 0.45


def voice_envelope(voice: "np.ndarray", sr: int = SR) -> "np.ndarray":
    """0..1 per sample: how much the voice is speaking (RMS over 30 ms, fast attack, slow release)."""
    import numpy as np
    mono = np.abs(voice.mean(axis=1) if voice.ndim == 2 else voice)
    win = max(1, int(0.03 * sr))
    rms = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, mode="same"))
    target = np.clip(rms / DUCK_THRESHOLD, 0, 1)
    hop = max(1, int(0.005 * sr))       # follow the envelope every 5 ms, then hold between steps
    a = 1 - np.exp(-hop / (DUCK_ATTACK_S * sr))
    r = 1 - np.exp(-hop / (DUCK_RELEASE_S * sr))
    steps = target[::hop]
    out = np.empty_like(steps)
    level = 0.0
    for i, x in enumerate(steps):
        level += (x - level) * (a if x > level else r)
        out[i] = level
    return np.repeat(out, hop)[: len(mono)]


def duck_layers(voice: "np.ndarray", beds: dict, duck_db: float, sr: int = SR) -> "np.ndarray":
    """Voice plus the background layers, each pulled down by up to duck_db while the voice speaks.
    All arrays are (n, 2) floats at `sr`; beds are trimmed or padded to the voice's length."""
    import numpy as np
    n = len(voice)
    env = voice_envelope(voice, sr)
    gain = (1 - env * (1 - 10 ** (-duck_db / 20)))[:, None]
    out = voice.astype(np.float32).copy()
    for bed in beds.values():
        b = np.zeros((n, 2), np.float32)
        m = min(n, len(bed))
        b[:m] = bed[:m]
        out += b * gain
    return out
