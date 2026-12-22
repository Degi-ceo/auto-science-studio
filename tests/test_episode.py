"""Chapters (PLAN_v5 Etap 4): episode.json, chapter scripts, input_hash, joining the film."""
import json
import shutil
import subprocess

import pytest

from studio import align, assemble, config, episode
from studio.align import Word
from studio.episode import Chapter

PILOT = config.EPISODES_DIR / "axolotl"


@pytest.fixture
def ep_dir(tmp_path, good_script):
    """A two-chapter science episode built from the fixture script (blocks 1-4 and 5-8)."""
    d = tmp_path / "demo"
    meta = {k: v for k, v in good_script["meta"].items()}
    data = {"version": 5, "meta": meta,
            "sources": {s["id"]: {k: v for k, v in s.items() if k != "id"} for s in good_script["sources"]},
            "chapters": [{"id": "ch01_a", "title": "First"},
                         {"id": "ch02_b", "title": "Second", "transition_in": "crossfade_400ms"}]}
    blocks = good_script["blocks"]
    half = len(blocks) // 2
    for cid, part in (("ch01_a", blocks[:half]), ("ch02_b", blocks[half:])):
        (d / "chapters" / cid).mkdir(parents=True)
        renumbered = [{**b, "id": i} for i, b in enumerate(part, start=1)]
        (d / "chapters" / cid / "script.json").write_text(json.dumps({"blocks": renumbered}))
    (d / "episode.json").write_text(json.dumps(data))
    return d


def _edit(d, fn):
    data = json.loads((d / "episode.json").read_text())
    fn(data)
    (d / "episode.json").write_text(json.dumps(data))


def _errors(d):
    with pytest.raises(episode.EpisodeError) as e:
        episode.load_episode(d, draft=True)
    return e.value.errors


def test_an_episode_loads_with_its_chapters(ep_dir):
    ep = episode.load_episode(ep_dir, draft=True)
    assert [c.id for c in ep.chapters] == ["ch01_a", "ch02_b"]
    assert ep.chapters[1].crossfade_ms == 400 and ep.chapters[0].crossfade_ms == 0
    view = ep.chapters[1].view
    assert view["meta"]["domain"] == "science" and view["blocks"][0]["id"] == 1
    assert {s["id"] for s in view["sources"]} == {s["id"] for s in ep.sources()}


def test_the_pilot_is_two_chapters_sharing_one_source_list():
    ep = episode.load_episode(PILOT, draft=True)
    assert ep.format == "short_9x16" and len(ep.chapters) == 2
    assert all(ch.view["sources"] is ep.chapters[0].view["sources"] for ch in ep.chapters)
    assert not (PILOT / "script.json").exists()


def test_domain_is_required(ep_dir):
    _edit(ep_dir, lambda d: d["meta"].pop("domain"))
    assert any("domain" in e for e in _errors(ep_dir))


def test_share_alike_is_an_explicit_episode_switch(ep_dir):
    _edit(ep_dir, lambda d: d["meta"].update(allow_share_alike="yes"))
    assert any("allow_share_alike" in e for e in _errors(ep_dir))


def test_a_listed_chapter_needs_its_folder(ep_dir):
    shutil.rmtree(ep_dir / "chapters" / "ch02_b")
    assert any("ch02_b/script.json: missing" in e for e in _errors(ep_dir))


def test_a_chapter_script_holds_only_blocks(ep_dir):
    p = ep_dir / "chapters" / "ch01_a" / "script.json"
    doc = json.loads(p.read_text())
    doc["sources"] = []
    p.write_text(json.dumps(doc))
    assert any("a chapter script holds blocks" in e for e in _errors(ep_dir))
    del doc["sources"]
    doc["people"] = [{"name": "Cyrus Field"}]      # the cast pool's lists are allowed (studio/cast_pool.py)
    p.write_text(json.dumps(doc))
    assert episode.load_episode(ep_dir, draft=True).chapters


def test_claims_point_at_the_episode_sources(ep_dir):
    p = ep_dir / "chapters" / "ch02_b" / "script.json"
    doc = json.loads(p.read_text())
    doc["blocks"][0]["claims"][0]["source_id"] = "nowhere"
    p.write_text(json.dumps(doc))
    assert any(e.startswith("chapter ch02_b: block 1") and "episode's sources" in e for e in _errors(ep_dir))


def test_chapter_music_must_be_a_listed_track(ep_dir):
    _edit(ep_dir, lambda d: d["chapters"][0].update(music="calm"))
    assert any("music 'calm' is not in audio.music_tracks" in e for e in _errors(ep_dir))
    _edit(ep_dir, lambda d: d.update(audio={"music_tracks": {"calm": "manual/nope.mp3"}}))
    assert any("manual/nope.mp3 is not in the episode folder" in e for e in _errors(ep_dir))


def test_chapter_ids_are_unique_and_named(ep_dir):
    _edit(ep_dir, lambda d: d["chapters"].append(dict(d["chapters"][0])))
    assert any("listed twice" in e for e in _errors(ep_dir))
    _edit(ep_dir, lambda d: d["chapters"][0].update(id="intro"))
    assert any("chapters/0/id" in e for e in _errors(ep_dir))


def test_the_old_single_script_layout_is_named(tmp_path):
    (tmp_path / "script.json").write_text("{}")
    assert any("old one-script layout" in e for e in _errors(tmp_path))


def test_length_counts_every_chapter_together(ep_dir):
    p = ep_dir / "chapters" / "ch02_b" / "script.json"
    doc = json.loads(p.read_text())
    doc["blocks"][0]["narration"] += " word" * 200
    p.write_text(json.dumps(doc))
    assert any(e.startswith("episode:") and "words of narration" in e for e in _errors(ep_dir))


# --- reuse of a chapter's render --------------------------------------------------------------------

def test_input_hash_changes_only_for_the_chapter_that_changed(ep_dir):
    world = config.ROOT_DIR / "worlds" / "naturalist_table.json"

    def hashes():
        ep = episode.load_episode(ep_dir, draft=True)
        return [episode.input_hash(ep, ch, world, [], "short_9x16", True, "code") for ch in ep.chapters]

    a1, b1 = hashes()
    p = ep_dir / "chapters" / "ch02_b" / "script.json"
    doc = json.loads(p.read_text())
    doc["blocks"][0]["narration"] = doc["blocks"][0]["narration"].replace(".", "!", 1)
    p.write_text(json.dumps(doc))
    a2, b2 = hashes()
    assert a1 == a2 and b1 != b2
    ep = episode.load_episode(ep_dir, draft=True)
    ch = ep.chapters[0]
    assert episode.input_hash(ep, ch, world, [], "short_9x16", False, "code") != a2    # draft or final
    assert episode.input_hash(ep, ch, world, [], "long_16x9", True, "code") != a2      # frame format
    assert episode.input_hash(ep, ch, world, [], "short_9x16", True, "code2") != a2    # renderer code
    (ch.dir / "voiceover.wav").write_bytes(b"new take")
    assert episode.input_hash(ep, ch, world, [], "short_9x16", True, "code") != a2     # a new recording


# --- film time ---------------------------------------------------------------------------------------

def _ch(cid, music="main", xf=0, title=None):
    return Chapter(cid, title or cid, None, music, f"crossfade_{xf}ms" if xf else "none", {})


def _part(ch, dur, tl=None):
    return assemble.Part(ch, None, None, tl or {"audio": {}, "captions": []}, dur)


def test_crossfades_overlap_chapters():
    parts = [_part(_ch("ch01"), 10.0), _part(_ch("ch02", xf=500), 8.0), _part(_ch("ch03"), 5.0)]
    assert assemble.place(parts) == 22.5
    assert [p.start_s for p in parts] == [0.0, 9.5, 17.5]


def test_music_runs_on_and_crossfades_where_it_changes():
    parts = [_part(_ch("ch01", "calm"), 10.0), _part(_ch("ch02", "calm"), 10.0),
             _part(_ch("ch03", "tense"), 10.0), _part(_ch("ch04", None), 10.0)]
    length = assemble.place(parts)
    assert assemble.music_runs(parts, length) == [("calm", 0.0, 20.5, True, True),
                                                  ("tense", 19.5, 30.0, True, True)]


def test_subtitles_and_youtube_chapters_are_in_film_time():
    tl = lambda text, a, b: {"audio": {}, "captions": [
        {"start_ms": a, "end_ms": b, "words": [{"text": w} for w in text.split()]}]}
    parts = [_part(_ch("ch01", title="The myth"), 61.2, tl("Can a baby", 0, 620)),
             _part(_ch("ch02", title="The ledger"), 30.0, tl("have babies?", 500, 1500))]
    assemble.place(parts)
    srt = assemble.srt(parts)
    assert "1\n00:00:00,000 --> 00:00:00,620\nCan a baby\n" in srt
    assert "2\n00:01:01,700 --> 00:01:02,700\nhave babies?\n" in srt
    assert assemble.chapters_yt(parts) == "0:00 The myth\n1:01 The ledger\n"


# --- alignment against the recording's pauses ---------------------------------------------------------

def test_a_word_after_a_sentence_starts_where_the_pause_ends():
    words = [Word("know.", 1, 0, 300, True), Word("So,", 1, 320, 700, True), Word("can", 1, 1500, 1700, True)]
    moved = align.snap_to_pauses(words, [(330, 960), (1100, 1480)])
    assert (words[1].start_ms, words[2].start_ms) == (960, 1480) and moved == 2


def test_one_pause_goes_to_the_nearest_word():
    # "problem, right? Larvae": the pause after "right?" belongs to "Larvae", not to "right?"
    words = [Word("problem,", 1, 0, 400, True), Word("right?", 1, 500, 660, True),
             Word("Larvae", 1, 660, 1800, True)]
    align.snap_to_pauses(words, [(850, 1220)])
    assert (words[1].start_ms, words[2].start_ms) == (500, 1220)


def test_words_inside_a_sentence_are_not_moved():
    words = [Word("the", 1, 0, 100, True), Word("switch", 1, 150, 400, True)]
    assert align.snap_to_pauses(words, [(110, 600)]) == 0


# --- the real join, on two tiny chapters ----------------------------------------------------------------

def _clip(path, seconds, colour, tone):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={colour}:s=64x96:r=30:d={seconds}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=f={tone}:d={seconds}:r=48000",
                    "-af", "volume=0.3", "-ac", "2", "-c:a", "pcm_s24le", str(path.with_suffix(".wav"))], check=True)


@pytest.mark.parametrize("xf", [0, 400])
def test_assemble_joins_pictures_and_sound(tmp_path, xf):
    ep_dir = tmp_path / "ep"
    (ep_dir / "manual").mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=2:r=48000",
                    "-ac", "2", str(ep_dir / "manual" / "music.mp3")], check=True)
    ep = episode.Episode(ep_dir, {"meta": {}, "audio": {"music_tracks": {"main": "manual/music.mp3"}}}, {}, [])
    parts = []
    for i, (colour, tone) in enumerate((("red", 440), ("blue", 660))):
        video = tmp_path / f"ch{i}.mp4"
        _clip(video, 3, colour, tone)
        tl = {"audio": {"drops": [], "voice": f"audio/ch{i}.wav"}, "captions": [{"start_ms": 100, "end_ms": 900, "words": [{"text": f"w{i}"}]}]}
        parts.append(assemble.Part(_ch(f"ch0{i + 1}", "main", xf if i else 0, f"Part {i + 1}"), video,
                                   video.with_suffix(".wav"), tl, 3.0))
    out = ep_dir / "output" / "final.mp4"
    figures = assemble.assemble(ep, parts, out)
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "json", str(out)], capture_output=True, text=True).stdout)
    assert abs(float(probe["format"]["duration"]) - (6.0 - xf / 1000)) < 0.1
    assert abs(figures["final"]["i"] - (-14.0)) <= 1.0
    assert (out.parent / "subtitles.srt").read_text().count("-->") == 2
    assert (out.parent / "chapters_yt.txt").read_text().startswith("0:00 Part 1\n")


def test_a_silent_draft_keeps_its_effect_levels(tmp_path):
    """No voice in any chapter: the effects are not pushed up to -14 LUFS (they were, by some 33 dB)."""
    ep_dir = tmp_path / "ep"
    ep_dir.mkdir()
    ep = episode.Episode(ep_dir, {"meta": {}, "audio": {}}, {}, [])
    video = tmp_path / "ch.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x96:r=30:d=3",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
    # a quiet rustle, like world foley at about -24 dB
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=3:c=pink:r=48000:a=0.05",
                    "-ac", "2", "-c:a", "pcm_s24le", str(video.with_suffix(".wav"))], check=True)
    tl = {"audio": {"drops": [], "voice": None}, "captions": []}
    part = assemble.Part(_ch("ch01", None, 0, "Part 1"), video, video.with_suffix(".wav"), tl, 3.0)
    figures = assemble.assemble(ep, [part], ep_dir / "output" / "final.mp4")
    assert figures["normalized"] is False and figures["gain_db"] == 0
    assert abs(figures["final"]["i"] - figures["premix"]["i"]) < 1.0
    assert figures["final"]["i"] < -20


def test_code_hash_follows_only_the_render_code(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    (root / "studio").mkdir(parents=True)
    for m in episode.RENDER_MODULES + ("package.py", "watch.py"):
        (root / "studio" / m).write_text(f"# {m}\n")
    (root / "remotion" / "src").mkdir(parents=True)
    (root / "remotion" / "src" / "Stage.tsx").write_text("export {}\n")
    monkeypatch.setattr(config, "ROOT_DIR", root)
    monkeypatch.setattr(config, "REMOTION_DIR", root / "remotion")
    base = episode.code_hash()
    (root / "studio" / "package.py").write_text("# changed\n")             # a tool around the render
    (root / "studio" / "watch.py").write_text("# changed\n")
    assert episode.code_hash() == base
    (root / "studio" / "storyboard.py").write_text("# changed\n")          # the compiler
    assert episode.code_hash() != base
    base = episode.code_hash()
    (root / "remotion" / "src" / "Stage.tsx").write_text("export const x = 1\n")   # the stage
    assert episode.code_hash() != base


def test_real_render_modules_exist():
    for m in episode.RENDER_MODULES:
        assert (config.ROOT_DIR / "studio" / m).is_file(), m


def _probe(path, kind):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries",
                        "stream=duration", "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def test_a_cut_after_a_crossfade_keeps_every_chapter(tmp_path):
    """Regression (longform_test_atlantic_cable): ch01 -xfade-> ch02 -cut-> ch03 -cut-> ch04. Cuts were 1 ms
    xfades at the exact end of the chain, and ffmpeg dropped ch04: 189.7 s of a planned 258.6 s, reported as
    a success. Chapter lengths are whole frames at 30 fps, as Remotion renders them."""
    ep_dir = tmp_path / "ep"
    (ep_dir / "manual").mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=8:r=48000",
                    "-ac", "2", str(ep_dir / "manual" / "music.mp3")], check=True)
    ep = episode.Episode(ep_dir, {"meta": {}, "audio": {"music_tracks": {"main": "manual/music.mp3"}}}, {}, [])
    frames = (71, 80, 37, 58)          # 2.367 s, 2.667 s, 1.233 s, 1.933 s
    xfs = (0, 600, 0, 0)
    parts = []
    for i, (n, colour) in enumerate(zip(frames, ("red", "blue", "green", "white"))):
        video = tmp_path / f"ch{i}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={colour}:s=64x96:r=30",
                        "-frames:v", str(n), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anoisesrc=d={n / 30:.4f}:c=pink:r=48000:a=0.05",
                        "-ac", "2", "-c:a", "pcm_s24le", str(video.with_suffix(".wav"))], check=True)
        tl = {"audio": {"drops": [], "voice": None}, "captions": [{"start_ms": 0, "end_ms": 300, "words": [{"text": f"c{i}"}]}]}
        parts.append(assemble.Part(_ch(f"ch0{i + 1}", "main", xfs[i], f"Part {i + 1}"), video,
                                   video.with_suffix(".wav"), tl, _probe(video, "v")))
    out = ep_dir / "output" / "final.mp4"
    figures = assemble.assemble(ep, parts, out)
    planned = sum(n / 30 for n in frames) - 0.6
    assert abs(figures["length_s"] - planned) < 0.01
    assert abs(_probe(out, "v") - planned) < 0.05
    assert abs(_probe(out, "a") - planned) < 0.05
    # the last chapter is really there: its colour (white) in the film's last frame
    px = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.1", "-i", str(out), "-frames:v", "1", "-vf", "scale=1:1",
                         "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    assert px[0] > 200


def test_the_cuts_are_concat_and_only_crossfades_are_xfade():
    parts = [_part(_ch("a"), 10.0), _part(_ch("b", xf=600), 10.0), _part(_ch("c"), 10.0), _part(_ch("d"), 10.0)]
    assemble.place(parts)
    graph, last = assemble.video_graph(parts)
    assert graph.count("xfade") == 1 and "duration=0.600:offset=9.400" in graph
    assert graph.count("concat=n=2") == 2 and "0.001" not in graph
    assert last == "[v3]"


def test_a_film_shorter_than_planned_fails(tmp_path):
    video = tmp_path / "short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x96:r=30:d=3",
                    "-f", "lavfi", "-i", "sine=d=3", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", str(video)], check=True)
    assert abs(assemble.check_length(video, 3.0)["video"] - 3.0) < 0.05
    with pytest.raises(assemble.AudioError, match="planned 4.000s"):
        assemble.check_length(video, 4.0)


def test_subtitles_do_not_overlap_at_a_crossfade():
    """The last page of ch01 ran 265 ms into ch02's first page at a 600 ms crossfade."""
    tl1 = {"audio": {}, "captions": [{"start_ms": 61000, "end_ms": 61900, "words": [{"text": "What could go"}]},
                                     {"start_ms": 61900, "end_ms": 63032, "words": [{"text": "wrong?"}]}]}
    tl2 = {"audio": {}, "captions": [{"start_ms": 0, "end_ms": 936, "words": [{"text": "The first try,"}]}]}
    parts = [_part(_ch("a"), 63.367, tl1), _part(_ch("b", xf=600), 65.667, tl2)]
    assemble.place(parts)
    cues = assemble.srt_cues(parts)
    assert cues[2][0] == 62767
    assert cues[1][1] == 62767 - assemble.SRT_GAP_MS
    assert all(cues[i][1] <= cues[i + 1][0] for i in range(len(cues) - 1))
    assert "00:01:02,737 --> " not in assemble.srt(parts) and "--> 00:01:02,737" in assemble.srt(parts)


def test_subtitles_do_not_overlap_inside_a_chapter():
    """ch04 of the Atlantic test: Whisper gave 'perfect' an end 20 ms after 'communication' starts."""
    tl = {"audio": {}, "captions": [{"start_ms": 14900, "end_ms": 15300, "words": [{"text": "perfect"}]},
                                    {"start_ms": 15280, "end_ms": 15900, "words": [{"text": "communication"}]}]}
    parts = [_part(_ch("a"), 20.0, tl)]
    assemble.place(parts)
    cues = assemble.srt_cues(parts)
    assert cues[0][1] == 15280 - assemble.SRT_GAP_MS and cues[1][0] == 15280


def _ch_with_script(cid, narration, xf=0):
    view = {"meta": {}, "sources": [], "blocks": [{"id": 1, "narration": narration, "claims": []}]}
    return Chapter(cid, cid, None, "main", f"crossfade_{xf}ms" if xf else "none", view)


def test_a_word_left_out_for_a_stamp_is_back_in_the_subtitles():
    """longform_test_atlantic_cable ch01: the page 'tons.' was left out under the stamp '1.1 TONS' and the
    .srt read 'weighed nearly 1.1' with nothing after it."""
    tl = {"audio": {}, "captions": [
        {"start_ms": 47340, "end_ms": 49040, "words": [{"text": "weighed"}, {"text": "nearly"}, {"text": "1.1"}]},
        {"start_ms": 50480, "end_ms": 51090, "words": [{"text": "The"}, {"text": "plan"}, {"text": "needed"}]}]}
    parts = [_part(_ch_with_script("a", "weighed nearly 1.1 tons. The plan needed"), 60.0, tl)]
    assemble.place(parts)
    cues = assemble.srt_cues(parts)
    assert cues[0][2] == "weighed nearly 1.1 tons." and cues[0][1] > 49040
    assert cues[0][1] <= cues[1][0] - assemble.SRT_GAP_MS


def test_no_cue_is_shorter_than_the_minimum():
    """The last word of ch01 under a crossfade lasted 23 ms ('wrong?'); it joins the cue before it."""
    tl1 = {"audio": {}, "captions": [{"start_ms": 65500, "end_ms": 66050, "words": [{"text": "What could go"}]},
                                     {"start_ms": 66080, "end_ms": 66620, "words": [{"text": "wrong?"}]}]}
    tl2 = {"audio": {}, "captions": [{"start_ms": 0, "end_ms": 1000, "words": [{"text": "The first try,"}]}]}
    parts = [_part(_ch("a"), 66.72, tl1), _part(_ch("b", xf=600), 60.0, tl2)]
    assemble.place(parts)
    cues = assemble.srt_cues(parts)
    assert all(b - a >= assemble.MIN_CUE_MS for a, b, _ in cues)
    assert cues[0][2] == "What could go wrong?"
    assert all(cues[i][1] <= cues[i + 1][0] for i in range(len(cues) - 1))
