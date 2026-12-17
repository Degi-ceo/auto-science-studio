"""Join rendered chapters into the film (PLAN_v5 6.4).

Each chapter leaves chapters/<id>/output/chapter_<format>[_draft].mp4 (its picture, with a preview sound)
and .wav (voice and effects). This step, with ffmpeg only:
  - joins the pictures: a plain cut copies them without re-encoding; a crossfade (`transition_in`)
    re-encodes the film once;
  - joins the dialogue the same way, lays music under it (one track runs on over consecutive chapters
    that chose it and crossfades into the next), dips it at stills and ducks it under the voice;
  - brings the whole film to the episode's loudness (-14 LUFS by default);
  - writes subtitles.srt and chapters_yt.txt from the chapters' timelines, moved to film time.
"""
import json
import tempfile
from dataclasses import dataclass
from pathlib import Path

from studio import audio, mix
from studio.audio import AudioError, _run
from studio.episode import Chapter, Episode

MUSIC_CROSSFADE_S = 1.0     # one track into the next where the chapters' music changes
VIDEO_CODEC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]


@dataclass
class Part:
    chapter: Chapter
    video: Path
    wav: Path
    timeline: dict
    duration_s: float       # of the rendered picture
    start_s: float = 0.0    # in the film


def place(parts: list[Part]) -> float:
    """Set each part's start in the film (a crossfade overlaps the part before). Returns the film length."""
    t = 0.0
    for i, p in enumerate(parts):
        if i:
            xf = p.chapter.crossfade_ms / 1000
            if xf >= min(p.duration_s, parts[i - 1].duration_s):
                raise AudioError(f"chapter {p.chapter.id}: a {xf}s crossfade is longer than a chapter")
            t -= xf
        p.start_s = t
        t += p.duration_s
    return t


def music_runs(parts: list[Part], length: float) -> list[tuple[str, float, float, bool, bool]]:
    """(track, start s, end s, fades in, fades out) for every stretch of consecutive chapters with the
    same music. A change crossfades MUSIC_CROSSFADE_S, centred on the cut between the chapters."""
    runs: list[list] = []
    for i, p in enumerate(parts):
        name = p.chapter.music
        if runs and runs[-1][0] == name:
            continue
        runs.append([name, p.start_s, None])
        if len(runs) > 1:
            runs[-2][2] = p.start_s
    if runs:
        runs[-1][2] = length
    out = []
    h = MUSIC_CROSSFADE_S / 2
    for i, (name, a, b) in enumerate(runs):
        if name is None:
            continue
        prev_music = i > 0 and runs[i - 1][0] is not None
        next_music = i < len(runs) - 1 and runs[i + 1][0] is not None
        out.append((name, max(0.0, a - h) if prev_music else a, min(length, b + h) if next_music else b,
                    True, True))
    return out


def film_drops(parts: list[Part], key: str = "drops") -> list[list[int]]:
    """The chapters' music dips (`drops`, or `hushes`), in film time."""
    return [[round(p.start_s * 1000) + a, round(p.start_s * 1000) + b]
            for p in parts for a, b in p.timeline["audio"].get(key, [])]


def _srt_time(ms: int) -> str:
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(parts: list[Part]) -> str:
    """Caption pages of every chapter, in film time, as SubRip."""
    out, n = [], 0
    for p in parts:
        off = round(p.start_s * 1000)
        for page in p.timeline["captions"]:
            n += 1
            text = " ".join(w["text"] for w in page["words"])
            out.append(f"{n}\n{_srt_time(off + page['start_ms'])} --> {_srt_time(off + page['end_ms'])}\n{text}\n")
    return "\n".join(out)


def chapters_yt(parts: list[Part]) -> str:
    """Timestamps for the YouTube description; the first is always 0:00."""
    lines = []
    for p in parts:
        s = 0 if not lines else round(p.start_s)
        m, s = divmod(s, 60)
        lines.append(f"{m}:{s:02d} {p.chapter.title}")
    return "\n".join(lines) + "\n"


def _join_video(parts: list[Part], dest: Path, tmp: Path) -> None:
    if all(p.chapter.crossfade_ms == 0 for p in parts[1:]):
        lst = tmp / "concat.txt"
        lst.write_text("".join(f"file '{p.video.resolve()}'\n" for p in parts))
        _run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
              "-map", "0:v:0", "-c:v", "copy", "-an", str(dest)])
        return
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
    for p in parts:
        cmd += ["-i", str(p.video)]
    graph, last = [], "[0:v]"
    for i, p in enumerate(parts[1:], start=1):
        xf = p.chapter.crossfade_ms / 1000
        dur = xf or 0.001  # a plain cut inside a film that also crossfades: a one-millisecond fade
        graph.append(f"{last}[{i}:v]xfade=transition=fade:duration={dur:.3f}:offset={p.start_s:.3f}[v{i}]")
        last = f"[v{i}]"
    _run([*cmd, "-filter_complex", ";".join(graph), "-map", last, *VIDEO_CODEC, "-an", str(dest)])


def _join_dialogue(parts: list[Part], dest: Path) -> None:
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
    for p in parts:
        cmd += ["-i", str(p.wav)]
    graph, last = [], "[0:a]"
    for i, p in enumerate(parts[1:], start=1):
        xf = p.chapter.crossfade_ms / 1000
        if xf:
            graph.append(f"{last}[{i}:a]acrossfade=d={xf:.3f}:c1=tri:c2=tri[a{i}]")
        else:
            graph.append(f"{last}[{i}:a]concat=n=2:v=0:a=1[a{i}]")
        last = f"[a{i}]"
    if not graph:
        graph.append("[0:a]anull[a0]")
        last = "[a0]"
    _run([*cmd, "-filter_complex", ";".join(graph), "-map", last, "-c:a", "pcm_s24le", str(dest)])


def music_file(ep: Episode, name: str) -> Path:
    """The track normalised to the voice's loudness (audio/music_<name>.wav), made again when the source changes."""
    src = ep.dir / ep.music_tracks()[name]
    out = ep.dir / "audio" / f"music_{name}.wav"
    stamp = out.with_suffix(".src")
    key = f"{src.stat().st_size}:{src.stat().st_mtime_ns}"
    if not out.exists() or not stamp.exists() or stamp.read_text() != key:
        audio.normalize_music(src, out)
        stamp.write_text(key)
    return out


def assemble(ep: Episode, parts: list[Part], dest: Path) -> dict:
    """Write the film to `dest`, and subtitles.srt and chapters_yt.txt next to it. Returns loudness figures."""
    for p in parts:
        for f in (p.video, p.wav):
            if not f.exists():
                raise AudioError(f"chapter {p.chapter.id} has no render ({f.name}); build it first")
    length = place(parts)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as t:
        tmp = Path(t)
        picture, dialogue, premix = tmp / "picture.mp4", tmp / "dialogue.wav", tmp / "premix.wav"
        _join_video(parts, picture, tmp)
        _join_dialogue(parts, dialogue)
        runs = music_runs(parts, length)
        inputs = [dialogue]
        indexed = []
        for name, a, b, fi, fo in runs:
            inputs.append(music_file(ep, name))
            indexed.append((len(inputs) - 1, a, b, fi, fo))
        graph = mix.music_graph(indexed, length, film_drops(parts), MUSIC_CROSSFADE_S,
                                 film_drops(parts, "hushes"))
        cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
        for f in inputs:
            cmd += ["-i", str(f)]
        _run([*cmd, "-filter_complex", graph, "-map", "[pre]", "-c:a", "pcm_s24le", str(premix)])
        voiced = any((p.timeline.get("audio") or {}).get("voice") for p in parts)
        figures = mix.finish(premix, picture, dest, ep.target_lufs(), voiced=voiced)
    (dest.parent / "subtitles.srt").write_text(srt(parts), encoding="utf-8")
    (dest.parent / "chapters_yt.txt").write_text(chapters_yt(parts), encoding="utf-8")
    figures["length_s"] = round(length, 3)
    figures["chapters"] = [{"id": p.chapter.id, "start_s": round(p.start_s, 3)} for p in parts]
    (dest.with_suffix(".json")).write_text(json.dumps(figures, indent=2), encoding="utf-8")
    return figures
