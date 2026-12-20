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


def test_the_episode_is_valid_and_only_film(ep_ch):
    _, ch, scenes = ep_ch
    assert pipeline.check_scenes(scenes, ch.view) == []
    assert pipeline.repetition_problems([(ch.id, scenes)]) == []
    assert {sh["type"] for sh in scenes["shots"]} == {"footage"}
    assert {c["kind"] for c in scenes["cast"]} == {"footage"}


def test_the_newsreel_world_cuts_straight_without_whooshes(ep_ch):
    from studio import align
    _, ch, scenes = ep_ch
    words, t, block = align.script_words(ch.view), 0, None
    for w in words:                     # a narrator's pace: 330 ms a word, 600 ms between blocks
        t += 600 if block is not None and w.block_id != block else 0
        w.start_ms, w.end_ms, block = t, t + 300, w.block_id
        t += 330
    pl = pipeline.plan(scenes, ch.view, words, words[-1].end_ms, WORLD)
    assert {sp["transition_in"] for sp in pl["shots"][1:]} == {"cut"}
    assert [h["kind"] for h in pl["hits"]] == ["boom"]          # only the fire, no whoosh on a cut


@pytest.mark.parametrize("change, expect", [
    (lambda s: s["shots"][1].pop("in_s"), "needs 'in_s'"),
    (lambda s: s["shots"][1].update(cast="nope"), None),
    (lambda s: s["cast"].append({"id": "pic", "kind": "print", "source": {"type": "met_object", "target": "1"}})
     or s["shots"][1].update(cast="pic"), "plays a film"),
    (lambda s: s["shots"][1].update(speed=3), "speed"),
    (lambda s: s["shots"][1].update(frame="stretch"), "frame"),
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
    s["shots"][1] = {"id": "x", "type": "black", "at": s["shots"][1]["at"], "push": 1.1}
    assert any("belong to a footage shot" in e for e in pipeline.check_scenes(s, ch.view))


def test_film_after_film_is_the_format_but_not_the_same_stretch_twice(ep_ch):
    _, ch, scenes = ep_ch
    s = copy.deepcopy(scenes)
    s["shots"][2].update(cast=s["shots"][1]["cast"], in_s=s["shots"][1]["in_s"] + 0.4)
    errs = pipeline.repetition_problems([(ch.id, s)])
    assert any("same stretch of film in a row" in e for e in errs)
    s = copy.deepcopy(scenes)
    s["shots"][10].update(cast=s["shots"][1]["cast"], in_s=s["shots"][1]["in_s"])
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
    assert "3D" not in code["what"] and "scene_builder" not in code["author"]   # a film-only episode has no models
    assert code["author"].endswith("studio/blender/flat.py")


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
