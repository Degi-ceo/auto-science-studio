"""Sound mix after the render: voice, music that ducks under it, effects, then loudness to target.

The picture is rendered silent; this step builds the sound from the timeline and joins the two
without re-encoding the picture, so music or levels can change without a new render.
"""
import re
from pathlib import Path

from studio.audio import AudioError, SR, _run

FORMAT = f"aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo"
MUSIC_DB = -6      # music (already at the voice's loudness) in pauses
SFX_DB = -18
# threshold about -30 dBFS so ordinary speech triggers it; slow release so pauses inside a sentence do not pump
DUCK = "sidechaincompress=threshold=0.03:ratio=3:attack=20:release=500:makeup=1"
FADE_OUT_S = 1.2
TARGET_I = -14.0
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


def sfx_events(timeline: dict) -> list[tuple[int, str]]:
    if "sfx" in timeline:  # timeline v4 (storyboard)
        return [(e["at_ms"], e["src"]) for e in timeline["sfx"]]
    return [(e["at_ms"], e["src"]) for b in timeline["blocks"] for e in b["events"]
            if e["action"] == "sfx" and e.get("src")]


def drop_gain(drops: list[list[int]]) -> str | None:
    """ffmpeg volume expression: 1 normally, lower inside each still, with short ramps."""
    if not drops:
        return None
    r = DROP_RAMP_S
    ramps = [f"clip(min((t-{a / 1000:.3f}+{r})/{r}\\,({b / 1000:.3f}+{r}-t)/{r})\\,0\\,1)" for a, b in drops]
    expr = ramps[0]
    for x in ramps[1:]:
        expr = f"max({expr}\\,{x})"
    return f"volume='1-{DROP_DEPTH}*{expr}':eval=frame"


def filter_graph(timeline: dict) -> tuple[list[str], str]:
    """Input files (relative to the episode folder) and the ffmpeg filter graph of the premix."""
    voice, music = timeline["audio"]["voice"], timeline["audio"]["music"]
    if not voice:
        raise AudioError("the timeline has no voice; nothing to mix")
    dur = timeline["duration_ms"] / 1000
    inputs = [voice]
    parts = [f"[0:a]{FORMAT},asplit=2[sc][vox]"]
    mixed = ["[vox]"]
    if music:
        inputs.append(music)
        parts.append(f"[{len(inputs) - 1}:a]{FORMAT},aloop=loop=-1:size=2e9,atrim=0:{dur:.3f},volume={MUSIC_DB}dB,"
                     f"afade=t=in:d=0.4,afade=t=out:st={max(0, dur - FADE_OUT_S):.3f}:d={FADE_OUT_S}"
                     + (f",{g}" if (g := drop_gain(timeline["audio"].get("drops", []))) else "") + "[music]")
        parts.append(f"[music][sc]{DUCK}[duck]")
        mixed.append("[duck]")
    else:
        parts.append("[sc]anullsink")
    for at_ms, src in sfx_events(timeline):
        inputs.append(src)
        n = len(inputs) - 1
        parts.append(f"[{n}:a]{FORMAT},adelay={at_ms}:all=1,volume={SFX_DB}dB[s{n}]")
        mixed.append(f"[s{n}]")
    parts.append(f"{''.join(mixed)}amix=inputs={len(mixed)}:normalize=0:duration=first,apad,atrim=0:{dur:.3f},"
                 "alimiter=limit=0.84:attack=2:release=50:level=false[pre]")
    return inputs, ";".join(parts)


def mix(timeline: dict, ep_dir: Path, silent_video: Path, dest: Path) -> dict:
    """Premix, bring to the target loudness and join with the silent picture. Returns the measurements."""
    inputs, graph = filter_graph(timeline)
    premix = dest.with_suffix(".premix.wav")
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
    for src in inputs:
        if not (ep_dir / src).exists():
            raise AudioError(f"missing sound file: {src}")
        cmd += ["-i", str(ep_dir / src)]
    _run([*cmd, "-filter_complex", graph, "-map", "[pre]", "-c:a", "pcm_s24le", str(premix)])
    first = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(premix), "-af",
                  "ebur128=peak=true", "-f", "null", "-"])
    before = _summary(first.stderr)
    # One fixed gain to the target, then a limiter for the few peaks the gain pushes over the ceiling.
    # (loudnorm's second pass silently turns into a compressor when a single peak is in the way.)
    gain = TARGET_I - before["i"]
    _run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(silent_video), "-i", str(premix),
          "-af", f"volume={gain:.2f}dB,alimiter=limit={CEILING}:attack=2:release=50:level=false",
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-ar", str(SR),
          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(dest)])
    premix.unlink()
    after = _summary(_run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dest), "-af",
                           "ebur128=peak=true", "-f", "null", "-"]).stderr)
    if abs(after["i"] - TARGET_I) > 1.0 or after["tp"] > -1.0:
        raise AudioError(f"final sound is {after['i']} LUFS, true peak {after['tp']} dBTP "
                         f"(target {TARGET_I} ± 1 LUFS, peak at most -1 dBTP)")
    return {"premix": before, "final": after, "gain_db": round(gain, 2)}
