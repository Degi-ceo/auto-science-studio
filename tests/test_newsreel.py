"""The newsreel world: archive film as `footage` shots in the blackfiles pipeline (PLAN.md §10, 2026-12-20)."""
import copy
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from studio import config, episode
from studio.blender import audit_scene, flat, pipeline
from studio.sources import archive

EPISODE = config.ROOT_DIR / "episodes" / "hindenburg_1937"
WORLD = pipeline.load_world("newsreel")


@pytest.fixture(scope="module")
def ep_ch():
    ep = episode.load_episode(EPISODE, draft=True)
    ch = ep.chapters[0]
    return ep, ch, pipeline.load_scenes(ch)


def test_the_episode_is_valid_film_and_schematics(ep_ch):
    _, ch, scenes = ep_ch
    assert pipeline.check_scenes(scenes, ch.view) == []
    assert pipeline.repetition_problems([(ch.id, scenes)]) == []
    assert {sh["type"] for sh in scenes["shots"]} == {"footage", "threejs"}   # film, and drawn 3D schematics
    assert {c["kind"] for c in scenes["cast"]} == {"footage"}


def test_the_newsreel_world_cuts_straight_without_whooshes(ep_ch):
    from studio import align
    _, ch, scenes = ep_ch
    words, t, block = align.script_words(ch.view), int(scenes.get("intro_s", 0) * 1000), None   # the voice is padded
    for w in words:                     # a narrator's pace: 330 ms a word, 600 ms between blocks
        t += 600 if block is not None and w.block_id != block else 0
        w.start_ms, w.end_ms, block = t, t + 300, w.block_id
        t += 330
    from studio import audio
    _, words = pipeline.insert_pauses(np.zeros((audio.SR, 2), np.float32), words, scenes["pauses"], ch.view)
    end = max(words[-1].end_ms, pipeline.pauses_end_ms(words, scenes["pauses"], ch.view))
    pl = pipeline.plan(scenes, ch.view, words, end, WORLD)
    assert {sp["transition_in"] for sp in pl["shots"][1:]} == {"cut"}
    spans = {sp["id"]: sp["end_s"] - sp["start_s"] for sp in pl["shots"]}
    by_id = {s["id"]: s for s in scenes["shots"]}
    for sid in ("newsreel",):                    # the 1937 narrator gets his whole line, and no more
        sh = by_id[sid]
        assert sh["in_s"] + spans[sid] >= sh["film_sound_until"] > sh["in_s"]
    assert pl["hits"] == []                                     # no whoosh on a cut; the fire has its own sound


@pytest.mark.parametrize("change, expect", [
    (lambda s: s["shots"][2].pop("in_s"), "needs 'in_s'"),
    (lambda s: s["shots"][2].update(cast="nope"), None),
    (lambda s: s["cast"].append({"id": "pic", "kind": "print", "source": {"type": "met_object", "target": "1"}})
     or s["shots"][2].update(cast="pic"), "plays a film"),
    (lambda s: s["shots"][2].update(speed=3), "speed"),
    (lambda s: s["shots"][2].update(frame="stretch"), "frame"),
])
def test_bad_footage_shots_are_refused(ep_ch, change, expect):
    _, ch, scenes = ep_ch
    s = copy.deepcopy(scenes)
    change(s)
    errs = pipeline.check_scenes(s, ch.view)
    if expect is None:      # an unknown cast id is the audit's job (it names the shot); the contract passes
        assert all("plays a film" not in e for e in errs)
    else:
        assert any(expect in e for e in errs), errs


def test_footage_fields_belong_to_footage_shots(ep_ch):
    _, ch, scenes = ep_ch
    s = copy.deepcopy(scenes)
    s["shots"][2] = {"id": "x", "type": "black", "at": s["shots"][2]["at"], "push": 1.1}
    assert any("belong to a footage shot" in e for e in pipeline.check_scenes(s, ch.view))


def test_film_after_film_is_the_format_but_not_the_same_stretch_twice(ep_ch):
    _, ch, scenes = ep_ch
    s = copy.deepcopy(scenes)
    s["shots"][3].update(cast=s["shots"][2]["cast"], in_s=s["shots"][2]["in_s"] + 0.4)
    errs = pipeline.repetition_problems([(ch.id, s)])
    assert any("same stretch of film in a row" in e for e in errs)
    s = copy.deepcopy(scenes)
    s["shots"][10].update(cast=s["shots"][2]["cast"], in_s=s["shots"][2]["in_s"])
    assert any("repeats" in e for e in pipeline.repetition_problems([(ch.id, s)]))


def test_fill_crops_to_the_frame_and_pillar_keeps_the_whole_height():
    img = Image.new("RGB", (640, 480), (255, 255, 255))
    fill = np.asarray(flat.fit_frame(img, (320, 180), "fill", 0.5, 0.5, 1.0))
    assert fill.min() == 255                                     # no black: the film covers the frame
    pillar = np.asarray(flat.fit_frame(img, (320, 180), "pillar", 0.5, 0.5, 1.0))
    assert pillar[:, :30].max() == 0 and pillar[:, 160].min() == 255   # 4:3 in 16:9: black at the sides


def test_fill_follows_the_focus_and_a_push_closes_in():
    img = Image.new("RGB", (400, 400), (0, 0, 0))
    img.paste((255, 255, 255), (0, 0, 400, 100))                 # a white band at the top
    top = np.asarray(flat.fit_frame(img, (160, 90), "fill", 0.5, 0.0, 1.0))
    bottom = np.asarray(flat.fit_frame(img, (160, 90), "fill", 0.5, 1.0, 1.0))
    assert top.mean() > bottom.mean()
    wide = np.asarray(flat.fit_frame(img, (160, 90), "fill", 0.5, 0.1, 1.0))
    close = np.asarray(flat.fit_frame(img, (160, 90), "fill", 0.5, 0.1, 1.4))
    assert close.mean() != wide.mean()


def test_levels_stretch_a_washed_out_film_to_one_grey():
    washed = Image.fromarray(np.tile(np.linspace(90, 170, 256, dtype=np.uint8), (64, 1)))
    lo, hi = flat.levels_of(washed)
    out = np.asarray(flat.level(washed.convert("RGB"), lo, hi))
    assert out.min() < 50 and out.max() > 210          # 80 levels of grey become about 190
    assert (out[..., 0] == out[..., 1]).all() and (out[..., 1] == out[..., 2]).all()


def test_a_shot_that_runs_past_the_end_of_its_film_is_refused():
    shot = {"id": "late", "in_s": 9.0, "speed": 1.0}
    assert flat.footage_problems(shot, 24, 24, 12_000) == []
    assert "film is 9.50s long" in flat.footage_problems(shot, 24, 24, 9_500)[0]
    assert flat.footage_problems({**shot, "speed": 0.5}, 24, 24, 9_600) == []


def test_render_cuts_the_right_stretch_of_the_film(tmp_path):
    film = tmp_path / "film.mp4"
    # a 4 s film: black for 2 s, then white
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=160x120:d=2:r=24",
                    "-f", "lavfi", "-i", "color=c=white:s=160x120:d=2:r=24", "-filter_complex",
                    "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]", "-pix_fmt", "yuv420p", str(film)], check=True)
    shot = {"id": "s", "type": "footage", "cast": "f", "in_s": 1.0}
    flat.render(shot, 48, 24, (160, 90), WORLD, tmp_path / "out", picture=film, clip_ms=4000)
    frames = sorted((tmp_path / "out").glob("*.png"))
    assert len(frames) == 48
    first = np.asarray(Image.open(frames[2]).convert("L")).mean()
    last = np.asarray(Image.open(frames[-3]).convert("L")).mean()
    assert first < 60 < 200 < last                               # from the black second into the white one
    slow = tmp_path / "slow"
    flat.render({**shot, "in_s": 1.5, "speed": 0.5}, 48, 24, (160, 90), WORLD, slow, picture=film, clip_ms=4000)
    frames = sorted(slow.glob("*.png"))
    assert len(frames) == 48                                     # 2 s of screen from 1 s of film
    assert np.asarray(Image.open(frames[5]).convert("L")).mean() < 60 < 200 < \
        np.asarray(Image.open(frames[-3]).convert("L")).mean()
    with pytest.raises(flat.FlatError, match="film is 4.00s long"):
        flat.render({**shot, "in_s": 3.0}, 48, 24, (160, 90), WORLD, tmp_path / "x", picture=film, clip_ms=4000)


def test_the_audit_names_archive_films(ep_ch, tmp_path):
    _, ch, scenes = ep_ch
    recs = {c["id"]: {"path": f"assets/cast_{c['id']}.mp4", "abs_path": str(tmp_path / f"{c['id']}.mp4"),
                      "author": "Universal Studios", "license": "Public Domain",
                      "source_url": f"https://archive.org/details/{c['source']['target']}"} for c in scenes["cast"]}
    for r in recs.values():
        Path(r["abs_path"]).write_bytes(b"x")
    problems, manifest = audit_scene.audit(scenes, recs, WORLD, ch.view)
    assert problems == []
    films = [m for m in manifest if m["what"].startswith("archive film")]
    assert len(films) == len(scenes["cast"])
    code = next(m for m in manifest if "archive film cut" in m["what"])
    assert "scene_builder" not in code["author"]                     # no Blender models: film and drawn schematics
    assert "studio/blender/flat.py" in code["author"] and "studio/threejs/scenes3.js" in code["author"]
    assert any(m["what"].startswith("three.js") and m["license"] == "MIT" for m in manifest)
    assert any(m["what"].startswith("draft voice") for m in manifest)       # no recording: the draft voice


def test_a_recorded_voice_is_credited_from_publish_synthetic(ep_ch, tmp_path):
    _, ch, scenes = ep_ch
    recs = {c["id"]: {"path": f"assets/cast_{c['id']}.mp4", "abs_path": str(tmp_path / f"{c['id']}.mp4"),
                      "author": "Universal Studios", "license": "Public Domain",
                      "source_url": "https://archive.org/details/x"} for c in scenes["cast"]}
    for r in recs.values():
        Path(r["abs_path"]).write_bytes(b"x")
    vo = tmp_path / "voiceover.mp3"
    synthetic = [{"what": "narration voice (ElevenLabs, voice Adrian)", "tool": "ElevenLabs"}]
    problems, manifest = audit_scene.audit(scenes, recs, WORLD, ch.view, vo, synthetic)
    assert problems == []
    voice = [m for m in manifest if "voice" in m["what"]]
    assert [m["author"] for m in voice] == ["ElevenLabs"] and "voiceover.mp3" in voice[0]["what"]
    problems, _ = audit_scene.audit(scenes, recs, WORLD, ch.view, vo, [])
    assert any("narration voice" in p for p in problems)                     # nobody named for the recording


def test_below_720_the_taller_derivative_wins_over_the_container():
    files = [{"name": "reel_512kb.mp4", "size": "40000000", "height": "240"},
             {"name": "reel.ogv", "size": "50000000", "height": "300"},
             {"name": "reel.mpeg", "size": "490000000", "height": "480"}]
    assert archive.pick_file(files)["name"] == "reel.ogv"


def _black_then_white(path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=160x120:d=2:r=24",
                    "-f", "lavfi", "-i", "color=c=white:s=160x120:d=2:r=24", "-filter_complex",
                    "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def test_film_cuts_finds_the_cut_inside_a_stretch(tmp_path):
    film = _black_then_white(tmp_path / "film.mp4")
    assert flat.film_cuts(film, 0.2, 1.5) == []
    cuts = flat.film_cuts(film, 1.0, 2.5)
    assert len(cuts) == 1 and cuts[0] == pytest.approx(2.0, abs=0.05)


def test_a_footage_shot_may_not_run_into_the_next_shot_of_its_film(tmp_path):
    """Regression (hindenburg_1937): 'skin' ran 1.7 s into a Pathé title card, 'below' and 'look_up' flashed
    a frame of another shot; they were found by eye on the contact sheets, after a 25-minute render."""
    film = _black_then_white(tmp_path / "film.mp4")
    recs = {"f": {"abs_path": str(film), "duration_ms": 4000}}
    pl = {"fps": 24, "shots": [{"id": "a", "frames": 24}, {"id": "b", "frames": 24}]}
    scenes = {"shots": [{"id": "a", "type": "footage", "cast": "f", "in_s": 0.2},
                        {"id": "b", "type": "footage", "cast": "f", "in_s": 1.5}]}
    errs = pipeline.footage_cut_problems(scenes, pl, recs)
    assert len(errs) == 1 and "'b'" in errs[0] and "cut in the film at 2.00s" in errs[0]
    scenes["shots"][1]["speed"] = 0.4                            # 1 s of screen from 0.4 s of film: stops short
    assert pipeline.footage_cut_problems(scenes, pl, recs) == []
    scenes["shots"][1] = {**scenes["shots"][1], "speed": 1.0, "through_cuts": True}   # the newsreel's own montage
    assert pipeline.footage_cut_problems(scenes, pl, recs) == []


def test_a_short_dissolve_counts_as_a_cut_but_grain_and_motion_do_not():
    grain = [(i / 30, 0.02) for i in range(30)]
    assert flat.cuts_in(grain) == []
    dissolve = grain[:10] + [(10 / 30, 0.07), (11 / 30, 0.13), (12 / 30, 0.13)] + grain[13:]   # univ 77.0 s
    assert flat.cuts_in(dissolve) == [pytest.approx(10 / 30)]
    hard = grain[:10] + [(10 / 30, 0.57)] + grain[11:]
    assert flat.cuts_in(hard) == [pytest.approx(10 / 30)]
    busy = [(i / 30, 0.05) for i in range(30)]                    # smoke and flames: every frame moves a bit
    assert flat.cuts_in(busy) == []


def _words(view, step_ms=400):
    from studio import align
    words = align.script_words(view)
    for i, w in enumerate(words):
        w.start_ms, w.end_ms = i * step_ms, i * step_ms + step_ms - 50
    return words


def test_a_pause_opens_silence_after_its_word_and_moves_what_follows():
    from studio import audio
    view = {"blocks": [{"id": 1, "narration": "One two three."}, {"id": 2, "narration": "Four five."}]}
    words = _words(view)                                   # one 750 ms .. two 1150 ms .. three 1150-1550
    voice = np.ones((int(2.0 * audio.SR), 2), np.float32)
    out, moved = pipeline.insert_pauses(voice, words, [{"after": "1:two", "s": 1.5}], view)
    assert len(out) == len(voice) + int(1.5 * audio.SR)
    gap = out[int(0.75 * audio.SR) + 10: int(2.25 * audio.SR) - 10]
    assert np.abs(gap).max() == 0                          # silence right after 'two' ends (750 ms)
    t = {w.text.strip(".,").lower(): (w.start_ms, w.end_ms) for w in moved}
    assert t["one"] == (0, 350) and t["two"] == (400, 750)
    assert t["three"] == (800 + 1500, 1150 + 1500) and t["five"][0] == 1600 + 1500
    assert words[2].start_ms == 800                        # the aligned words themselves are not changed


def test_an_anchor_with_plus_starts_when_its_word_ends():
    view = {"blocks": [{"id": 1, "narration": "One two three."}]}
    words = _words(view)
    assert pipeline.anchor_ms("1:two", view, words) == 400
    assert pipeline.anchor_ms("1:two+", view, words) == 750


def test_a_pause_must_follow_a_real_word(ep_ch):
    _, ch, scenes = ep_ch
    bad = copy.deepcopy(scenes)
    bad["pauses"] = [{"after": "6:zeppelin", "s": 2}]
    assert any("pause" in e and "6:zeppelin" in e for e in pipeline.check_scenes(bad, ch.view))


def _film_with_tone(path, seconds=4.0, hz=440):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=gray:s=160x120:d={seconds}:r=24",
                    "-f", "lavfi", "-i", f"sine=frequency={hz}:duration={seconds}:sample_rate=48000",
                    "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True)
    return path


def test_an_archive_film_keeps_its_sound_beside_the_silent_picture(tmp_path):
    from studio import assets
    src = _film_with_tone(tmp_path / "src.mp4")
    assert assets.extract_sound(src, tmp_path / "cast_x.wav") is True
    assert (tmp_path / "cast_x.wav").stat().st_size > 48000 * 2 * 2 * 3
    mute = tmp_path / "mute.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-c", "copy", str(mute)], check=True)
    assert assets.extract_sound(mute, tmp_path / "cast_y.wav") is False
    assert not (tmp_path / "cast_y.wav").exists()


def test_a_shot_with_film_sound_lays_its_own_stretch_at_its_start(tmp_path):
    from studio import assets, audio
    film = _film_with_tone(tmp_path / "f.mp4", seconds=6.0)
    assets.extract_sound(film, tmp_path / "f.wav")
    recs = {"f": {"abs_path": str(film)}}
    shots = {"a": {"id": "a", "type": "footage", "cast": "f", "in_s": 2.0, "film_sound_db": 0}}
    pl = {"fps": 24, "shots": [{"id": "a", "start_s": 1.0, "end_s": 3.0}]}
    bed = pipeline.film_sound_bed(pl, shots, recs, int(5 * audio.SR), ref_rms=0.1)
    assert bed.shape == (5 * audio.SR, 2)
    assert np.abs(bed[: int(0.95 * audio.SR)]).max() == 0          # nothing before the shot
    mid = bed[int(1.5 * audio.SR): int(2.5 * audio.SR)]
    assert np.sqrt((mid ** 2).mean()) == pytest.approx(0.1, rel=0.05)   # brought to the narrator's level
    assert np.abs(bed[int(3.05 * audio.SR):]).max() == 0          # stops with the shot
    quiet = pipeline.film_sound_bed(pl, {"a": {**shots["a"], "film_sound_db": -20}}, recs, int(5 * audio.SR),
                                    ref_rms=0.1)
    assert np.abs(quiet).max() == pytest.approx(np.abs(bed).max() / 10, rel=0.05)


def test_film_sound_needs_a_footage_shot_at_its_own_speed(ep_ch):
    _, ch, scenes = ep_ch
    bad = copy.deepcopy(scenes)
    bad["shots"][2].update(film_sound_db=0, speed=0.5)
    assert any("film_sound_db" in e and "speed 1" in e for e in pipeline.check_scenes(bad, ch.view))


def test_gated_rms_ignores_the_silence_between_words():
    from studio import audio
    x = np.zeros((4 * audio.SR, 2), np.float32)
    x[: int(1.2 * audio.SR)] = 0.2                        # three windows of "speech", the rest silence
    assert pipeline.gated_rms(x) == pytest.approx(0.2, rel=0.01)


def test_tint_turns_the_grey_film_warm_without_moving_its_values():
    grey = Image.fromarray(np.tile(np.linspace(0, 255, 256, dtype=np.uint8), (8, 1))).convert("RGB")
    out = np.asarray(flat.tint(grey, "#14110D", "#F1E6D2")).astype(int)
    assert tuple(out[0, 0]) == (0x14, 0x11, 0x0D) and tuple(out[0, -1]) == (0xF1, 0xE6, 0xD2)
    mid = out[0, 128]
    assert mid[0] > mid[1] > mid[2]                        # warm: more red than blue in the middle greys
    assert np.all(np.diff(out[0].sum(axis=1)) >= 0)        # brighter stays brighter
    assert WORLD["flat"]["tint"]["shadow"].startswith("#")  # colours live in the world, not in code


@pytest.mark.parametrize("show", ["cells", "fin"])
def test_the_profile_draws_the_airship_in_colour(tmp_path, show):
    shot = {"id": "p", "type": "profile", "show": show}
    flat.render(shot, 24, 24, (320, 180), WORLD, tmp_path)
    frames = sorted(tmp_path.glob("*.png"))
    assert len(frames) == 24
    first = np.asarray(Image.open(frames[0]).convert("RGB")).astype(int)
    last = np.asarray(Image.open(frames[-1]).convert("RGB")).astype(int)
    red = (last[..., 0] - last[..., 2] > 60) & (last[..., 0] > 140)
    assert red.sum() > 50                                  # the red: hydrogen cells, or the mark at the fin
    assert (first[..., 0] - first[..., 2] > 60).sum() < red.sum()   # it arrives during the shot
    ys, xs = np.nonzero(red)
    if show == "fin":                                      # one place: on top of the hull, near the tail
        assert xs.mean() > 0.65 * 320 and ys.mean() < 0.5 * 180
    else:                                                  # all along the hull
        assert xs.min() < 0.3 * 320 and xs.max() > 0.7 * 320
    paper = last[2, 2].sum()
    ink = last.sum(axis=2) < paper - 150                   # darker than the paper
    assert (ink & ~red).sum() > 300                        # the hull, frames and fins are drawn in ink


def test_a_profile_says_what_it_shows(ep_ch):
    _, ch, scenes = ep_ch
    bad = copy.deepcopy(scenes)
    bad["shots"][1] = {"id": "p", "type": "profile", "at": bad["shots"][1]["at"]}
    assert any("needs 'show'" in e for e in pipeline.check_scenes(bad, ch.view))


def test_two_profiles_repeat_only_when_they_show_the_same_thing():
    p = lambda i, show: {"id": f"p{i}", "type": "profile", "show": show}  # noqa: E731
    f = {"id": "f", "type": "footage", "cast": "a", "in_s": 1.0}
    assert pipeline.repetition_problems([("c", {"shots": [p(0, "fin"), f, p(1, "cells")]})]) == []
    assert pipeline.repetition_problems([("c", {"shots": [p(0, "fin"), f, p(1, "fin")]})])


def test_film_sound_stops_where_the_film_line_ends(tmp_path):
    from studio import assets, audio
    film = _film_with_tone(tmp_path / "f.mp4", seconds=6.0)
    assets.extract_sound(film, tmp_path / "f.wav")
    shots = {"a": {"id": "a", "type": "footage", "cast": "f", "in_s": 1.0, "film_sound_db": 0, "film_sound_until": 2.5}}
    pl = {"fps": 24, "shots": [{"id": "a", "start_s": 0.0, "end_s": 3.0}]}
    bed = pipeline.film_sound_bed(pl, shots, {"f": {"abs_path": str(film)}}, int(4 * audio.SR), ref_rms=0.1)
    assert np.abs(bed[: int(1.4 * audio.SR)]).max() > 0.1
    assert np.abs(bed[int(1.55 * audio.SR):]).max() == 0          # 1.5 s of film, then the picture runs on silent


def test_a_threejs_shot_names_its_scene_and_its_fields_stay_with_it(ep_ch):
    _, ch, scenes = ep_ch
    i = next(i for i, sh in enumerate(scenes["shots"]) if sh["type"] == "threejs")
    bad = copy.deepcopy(scenes)
    del bad["shots"][i]["scene3d"]
    assert any("needs 'scene3d'" in e for e in pipeline.check_scenes(bad, ch.view))
    bad = copy.deepcopy(scenes)
    j = next(j for j, sh in enumerate(bad["shots"]) if sh["type"] == "footage" and j > 0)
    bad["shots"][j]["beats"] = [bad["shots"][j]["at"]]
    assert any("belong to a threejs shot" in e for e in pipeline.check_scenes(bad, ch.view))
    bad = copy.deepcopy(scenes)
    bad["shots"][i]["beats"] = ["1:nosuchword"]
    assert any("not a word of block 1" in e for e in pipeline.check_scenes(bad, ch.view))


def test_two_threejs_shots_never_follow_each_other_and_a_scene_comes_back_only_on_a_new_word():
    t = lambda i, sc, at: {"id": f"t{i}", "type": "threejs", "scene3d": sc, "at": at}  # noqa: E731
    f = {"id": "f", "type": "footage", "cast": "a", "in_s": 1.0}
    assert pipeline.repetition_problems([("c", {"shots": [t(0, "trim", "1:a"), t(1, "moor", "1:b")]})])
    assert pipeline.repetition_problems([("c", {"shots": [t(0, "trim", "1:a"), f, t(1, "trim", "1:b")]})]) == []


def test_coastlines_are_cut_to_the_box():
    from studio.blender import threejs
    c = threejs.coast(threejs.COAST["atlantic1937"])
    pts = [p for line in c["lines"] for p in line] if isinstance(c, dict) and "lines" in c else [p for line in c for p in line]
    assert len(pts) > 100
    lon0, lat0, lon1, lat1 = threejs.COAST["atlantic1937"]
    assert all(lon0 - 1e-6 <= x <= lon1 + 1e-6 and lat0 - 1e-6 <= y <= lat1 + 1e-6 for x, y in pts)


@pytest.mark.skipif(bool(__import__("studio.blender.threejs", fromlist=["check"]).check()),
                    reason="three.js, node or the browser is not installed")
def test_a_threejs_scene_renders_its_frames(tmp_path):
    from studio.blender import threejs
    threejs.render("scale", 4, 4, (320, 180), tmp_path, [0.2, 0.6], None, only=[0, 3])
    a = np.asarray(Image.open(tmp_path / "00000.png").convert("RGB")).astype(int)
    b = np.asarray(Image.open(tmp_path / "00003.png").convert("RGB")).astype(int)
    assert a.shape == (180, 320, 3) and np.abs(a - b).mean() > 0.5   # it moves


@pytest.mark.skipif(bool(__import__("studio.blender.threejs", fromlist=["check"]).check()),
                    reason="three.js, node or the browser is not installed")
def test_the_presenter_stands_in_his_scene_and_his_badge_counts(tmp_path):
    from studio.blender import threejs
    # p_atl36: the crossings badge counts up between the frames, and the drawn man is in the picture (his blue coat)
    threejs.render("p_atl36", 48, 8, (320, 180), tmp_path, [2.2, 4.0], None, only=[10, 47])
    a = np.asarray(Image.open(tmp_path / "00010.png").convert("RGB")).astype(int)
    b = np.asarray(Image.open(tmp_path / "00047.png").convert("RGB")).astype(int)
    coat = (np.abs(b - [79, 99, 120]).sum(axis=2) < 40).sum()
    assert coat > 15 and np.abs(a - b).mean() > 0.5


@pytest.mark.skipif(bool(__import__("studio.blender.threejs", fromlist=["check"]).check()),
                    reason="three.js, node or the browser is not installed")
def test_a_toon_scene_is_coloured_outlined_and_moves(tmp_path):
    from studio.blender import threejs
    threejs.render("t_helium", 48, 8, (320, 180), tmp_path, [0.2, 2.6, 4.0], None, only=[4, 47])
    a = np.asarray(Image.open(tmp_path / "00004.png").convert("RGB")).astype(int)
    b = np.asarray(Image.open(tmp_path / "00047.png").convert("RGB")).astype(int)
    navy = (np.abs(b - [31, 37, 71]).sum(axis=2) < 45).sum()   # the inverted-hull outline
    red = ((b[..., 0] > 170) & (b[..., 1] < 110) & (b[..., 2] < 100)).sum()   # the bag turned hydrogen-red
    assert navy > 100 and red > 300 and np.abs(a - b).mean() > 1.0


def test_land_rings_reaching_into_the_box_come_whole():
    from studio.blender import threejs
    rings = threejs.land((-82.0, -28.0, 16.0, 60.0))
    assert len(rings) > 20 and all(len(r) > 3 for r in rings)
    big = max(rings, key=len)
    assert abs(big[0][0] - big[-1][0]) + abs(big[0][1] - big[-1][1]) < 1.0   # a closed ring, not cut at the box
