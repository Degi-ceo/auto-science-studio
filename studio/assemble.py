"""Join rendered chapters into the film (PLAN_v5 6.4).

Each chapter leaves chapters/<id>/output/chapter_<format>[_draft].mp4 (its picture, with a preview sound)
and .wav (voice and effects). This step, with ffmpeg only:
  - joins the pictures: plain cuts only copy them without re-encoding; a film with a crossfade
    (`transition_in`) is re-encoded once, with `xfade` at the crossfades and `concat` at the cuts;
  - joins the dialogue the same way, lays music under it (one track runs on over consecutive chapters
    that chose it and crossfades into the next), dips it at stills and ducks it under the voice;
  - brings the whole film to the episode's loudness (-14 LUFS by default);
  - writes subtitles.srt and chapters_yt.txt from the chapters' timelines, moved to film time;
  - checks with ffprobe that the film's video and audio last the planned length, or fails.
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


SRT_GAP_MS = 30            # a page that runs into the next chapter's first page ends this much before it
LENGTH_TOLERANCE_S = 0.25  # the joined film's video and audio streams against the planned length


MIN_CUE_MS = 250           # a subtitle shorter than this cannot be read: it joins its neighbour
RECOVER_MAX_MS = 1500      # how far a cue may grow to carry words recovered from the script


def _recover_words(cues: list[list], view: dict) -> list[str]:
    """Put back into the chapter's cues every script word no caption page carries (a page left out because a
    stamp showed the same word, longform_test_atlantic_cable: 'tons.', '1865,'). A missing word joins the
    cue before it (or the first cue); that cue grows towards the next one. Returns the recovered words."""
    from studio.align import norm, script_words
    tokens = [w.text.replace(" —", "—") for w in script_words(view)]
    recovered, i = [], 0
    for k, c in enumerate(cues):
        first = norm(c[3][0]) if c[3] else None
        j = i
        while j < len(tokens) and norm(tokens[j]) != first:
            j += 1
        if j == len(tokens):   # the page is not where we expected it: leave the rest alone
            break
        if j > i:
            missing = tokens[i:j]
            recovered += missing
            if k:
                prev = cues[k - 1]
                prev[2] += " " + " ".join(missing)
                prev[1] = max(prev[1], min(c[0] - SRT_GAP_MS, prev[1] + RECOVER_MAX_MS))
            else:
                c[2] = " ".join(missing) + " " + c[2]
        i = j + len(c[3])
    if cues and i < len(tokens):
        recovered += tokens[i:]
        cues[-1][2] += " " + " ".join(tokens[i:])
        cues[-1][1] += min(RECOVER_MAX_MS, 400 * len(tokens[i:]))
    return recovered


def _merge_short(cues: list[list]) -> None:
    """No cue shorter than MIN_CUE_MS: it joins the cue before it (or the next one, if it is the first)."""
    k = 0
    while k < len(cues):
        c = cues[k]
        if c[1] - c[0] >= MIN_CUE_MS or len(cues) == 1:
            k += 1
            continue
        if k:
            prev = cues[k - 1]
            prev[2] += " " + c[2]
            prev[1] = max(prev[1], c[1])
            del cues[k]
            k -= 1          # the merged cue may still be short
        else:
            nxt = cues[1]
            nxt[2] = c[2] + " " + nxt[2]
            nxt[0] = c[0]
            del cues[0]


def srt_cues(parts: list[Part]) -> list[tuple[int, int, str]]:
    """Caption pages of every chapter in film time, (start ms, end ms, text). Where a crossfade lays one
    chapter over the next, a page of the first that runs into the second's first page is cut short
    SRT_GAP_MS before it; inside a chapter any page that runs into the next is cut the same way:
    subtitles never overlap. Script words no page carries are put back (_recover_words), and a cue left
    shorter than MIN_CUE_MS joins its neighbour (a chapter's last word under a crossfade lasted 23 ms)."""
    cues: list[list] = []
    for p in parts:
        off = round(p.start_s * 1000)
        first = len(cues)
        mine = [[off + page["start_ms"], off + page["end_ms"], " ".join(w["text"] for w in page["words"]),
                 [w["text"] for w in page["words"]]] for page in p.timeline["captions"]]
        if (p.chapter.view or {}).get("blocks"):
            _recover_words(mine, p.chapter.view)
        cues += mine
        if first and first < len(cues):
            nxt = cues[first][0]
            for c in cues[:first]:
                if c[1] > nxt - SRT_GAP_MS:
                    c[1] = max(c[0] + 1, nxt - SRT_GAP_MS)
                    if c[0] >= nxt:
                        raise AudioError(f"chapter {p.chapter.id}: a caption page of the chapter before starts "
                                         f"after this chapter's first page ({c[2]!r}); the crossfade is too long")
    # inside a chapter, word times from alignment can overlap by a few ms (a page ends after the next starts)
    for c, n in zip(cues, cues[1:]):
        if c[0] < n[0] and c[1] > n[0] - SRT_GAP_MS:
            c[1] = max(c[0] + 1, n[0] - SRT_GAP_MS)
    _merge_short(cues)
    return [(a, b, t) for a, b, t, *_ in cues]


def srt(parts: list[Part]) -> str:
    """Caption pages of every chapter, in film time, as SubRip (srt_cues)."""
    return "\n".join(f"{n}\n{_srt_time(a)} --> {_srt_time(b)}\n{t}\n"
                     for n, (a, b, t) in enumerate(srt_cues(parts), start=1))


def chapters_yt(parts: list[Part]) -> str:
    """Timestamps for the YouTube description; the first is always 0:00."""
    lines = []
    for p in parts:
        s = 0 if not lines else round(p.start_s)
        m, s = divmod(s, 60)
        lines.append(f"{m}:{s:02d} {p.chapter.title}")
    return "\n".join(lines) + "\n"


def video_graph(parts: list[Part]) -> tuple[str, str]:
    """The filter graph that joins the chapters' pictures: `xfade` only where a chapter crossfades in,
    `concat` at every plain cut. (A cut must not be a very short xfade: ffmpeg drops the second input when
    the fade would end even a fraction of a frame after the end of the first, which lost a whole chapter.)
    Returns (graph, output label)."""
    graph = [f"[{i}:v]settb=AVTB,setpts=PTS-STARTPTS[s{i}]" for i in range(len(parts))]
    last = "[s0]"
    for i, p in enumerate(parts[1:], start=1):
        xf = p.chapter.crossfade_ms / 1000
        if xf:
            graph.append(f"{last}[s{i}]xfade=transition=fade:duration={xf:.3f}:offset={p.start_s:.3f}[v{i}]")
        else:
            graph.append(f"{last}[s{i}]concat=n=2:v=1:a=0[v{i}]")
        last = f"[v{i}]"
    return ";".join(graph), last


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
    graph, last = video_graph(parts)
    _run([*cmd, "-filter_complex", graph, "-map", last, *VIDEO_CODEC, "-an", str(dest)])


def stream_lengths(path: Path) -> dict[str, float]:
    """Length in seconds of the first video and the first audio stream (ffprobe)."""
    out = {}
    for kind in ("v", "a"):
        r = _run(["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries", "stream=duration",
                  "-of", "default=nw=1:nk=1", str(path)])
        text = r.stdout.strip().splitlines()
        out["video" if kind == "v" else "audio"] = float(text[0]) if text and text[0] != "N/A" else 0.0
    return out


def check_length(path: Path, planned_s: float, tolerance_s: float = LENGTH_TOLERANCE_S,
                 streams: tuple[str, ...] = ("video", "audio")) -> dict[str, float]:
    """Raises AudioError unless the file's streams (video and audio by default; a missing one counts as 0 s)
    last the planned length (± tolerance)."""
    got = {k: v for k, v in stream_lengths(path).items() if k in streams}
    bad = {k: v for k, v in got.items() if abs(v - planned_s) > tolerance_s}
    if bad:
        raise AudioError(f"{path.name}: " + ", ".join(f"{k} stream {v:.3f}s" for k, v in bad.items())
                         + f", planned {planned_s:.3f}s (± {tolerance_s}s); a chapter was lost or cut in the join")
    return got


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
        check_length(picture, length, streams=("video",))
        figures = mix.finish(premix, picture, dest, ep.target_lufs(), voiced=voiced)
    figures["streams_s"] = check_length(dest, length)
    (dest.parent / "subtitles.srt").write_text(srt(parts), encoding="utf-8")
    (dest.parent / "chapters_yt.txt").write_text(chapters_yt(parts), encoding="utf-8")
    figures["length_s"] = round(length, 3)
    figures["chapters"] = [{"id": p.chapter.id, "start_s": round(p.start_s, 3)} for p in parts]
    (dest.with_suffix(".json")).write_text(json.dumps(figures, indent=2), encoding="utf-8")
    return figures
