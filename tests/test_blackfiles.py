"""The blackfiles Blender backend: geometry, scenes contract, plan, audit, sound and grading."""
import copy
import json
import math
import shutil
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from studio import align, config, episode, mix, sound_gen
from studio.audio import SR
from studio.blender import audit_scene, geom, pipeline

PILOT = config.ROOT_DIR / "episodes" / "blackfiles_pilot_cable"
WORLD = pipeline.load_world("blackfiles")
R6_CH01 = config.ROOT_DIR / "tests" / "fixtures" / "blackfiles_r6_ch01_scenes.json"


@pytest.fixture(scope="module")
def pilot():
    ep = episode.load_episode(PILOT, draft=True)
    ch = ep.chapters[0]
    # the contract tests run on the round-6 montage of chapter 1 (frozen; same narration), so a new edit of the
    # pilot does not move them; the pilot itself is checked by test_the_live_pilot_scenes_are_valid
    return ep, ch, json.loads(R6_CH01.read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def sfx_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(sound_gen, "CACHE", tmp_path / "sfx")


def timed_words(view: dict, step_ms: int = 400) -> list:
    words = align.script_words(view)
    for i, w in enumerate(words):
        w.start_ms, w.end_ms = i * step_ms, i * step_ms + step_ms - 50
    return words


# --- geometry ---------------------------------------------------------------------------------------

def test_smooth_is_clamped_and_symmetric():
    assert geom.smooth(-1) == 0 and geom.smooth(2) == 1
    assert geom.smooth(0.5) == pytest.approx(0.5)


def test_push_moves_the_camera_closer_and_hold_does_not_move():
    base = {"eye": (0, -10, 5), "target": (0, 0, 0)}
    dist = lambda e: math.dist(e, base["target"])  # noqa: E731
    e0, _ = geom.camera_pose("push", 0.3, 0.0, base)
    e1, _ = geom.camera_pose("push", 0.3, 1.0, base)
    assert dist(e1) == pytest.approx(dist(e0) * 0.7)
    assert geom.camera_pose("hold", 1, 0.7, base)[0] == (0, -10, 5)
    with pytest.raises(ValueError):
        geom.camera_pose("zoom", 0.1, 0.5, base)


def test_look_rotation_points_a_level_camera_along_plus_y():
    pitch, _, yaw = geom.look_rotation((0, 0, 1), (0, 5, 1))
    assert pitch == pytest.approx(math.pi / 2) and yaw == pytest.approx(0)


def test_fly_goes_from_the_wide_view_to_the_close_up():
    base = {"eye": (0, -20, 12), "target": (0, 0, 0), "eye2": (3, -2, 2), "target2": (3, 0, 0)}
    assert geom.camera_pose("fly", 1.0, 0.0, base) == ((0, -20, 12), (0, 0, 0))
    eye, tgt = geom.camera_pose("fly", 1.0, 1.0, base)
    assert eye == pytest.approx((3, -2, 2)) and tgt == pytest.approx((3, 0, 0))
    with pytest.raises(ValueError):
        geom.camera_pose("fly", 1.0, 0.5, {"eye": (0, -1, 1), "target": (0, 0, 0)})


def test_open_paths_drop_the_edges_the_clip_made():
    # a square of land cut by the box's left edge: the cut (x = 0) must not become coastline
    ring = [(0, 10), (50, 10), (50, 60), (0, 60)]
    assert geom.open_paths(ring, 1000, 620) == [[(0, 10), (50, 10), (50, 60), (0, 60)]]
    whole = [(10, 10), (50, 10), (50, 60)]
    assert geom.open_paths(whole, 1000, 620) == [[(10, 10), (50, 10), (50, 60), (10, 10)]]


def test_map_labels_are_projected_without_widening_the_map():
    places = [{"name": "A", "lon": -10.3, "lat": 51.9, "target": True}, {"name": "B", "lon": -53.6, "lat": 47.9}]
    plain = pipeline.map_geometry(places)
    lab = pipeline.map_geometry(places, labels=[{"name": "Ireland", "lon": -7.4, "lat": 53.9}])
    assert plain["route"] == lab["route"] and plain["labels"] == []
    assert lab["labels"][0]["name"] == "Ireland" and "lon" not in lab["labels"][0]


def test_clip_ring_keeps_land_on_the_plate():
    ring = [(-50, -50), (500, -50), (500, 300), (-50, 300)]
    out = geom.clip_ring(ring, 0, 0, 1000, 620)
    assert all(0 <= x <= 1000 and 0 <= y <= 620 for x, y in out)
    assert geom.clip_ring([(2000, 2000), (2100, 2000), (2100, 2100)], 0, 0, 1000, 620) == []


def test_map_geometry_projects_places_inside_the_box():
    g = pipeline.map_geometry([{"name": "A", "lon": -10.3, "lat": 51.9, "target": True},
                               {"name": "B", "lon": -53.6, "lat": 47.9}])
    assert g["rings"] and len(g["route"]) == 2
    for p in g["places"]:
        assert 0 <= p["x"] <= 1000 and 0 <= p["y"] <= g["box_h"]
    assert all(0 <= x <= 1000 for r in g["rings"] for x, _ in r)


# --- the scenes contract ----------------------------------------------------------------------------

def test_the_pilot_scenes_are_valid(pilot):
    _, ch, scenes = pilot
    assert pipeline.check_scenes(scenes, ch.view) == []


@pytest.mark.parametrize("change, expect", [
    (lambda s: s["shots"][0].update(at="1:Valentia"), "first shot starts with the film"),
    (lambda s: s["shots"][1].pop("at"), "needs 'at'"),
    (lambda s: s["shots"][1].update(at="2:Titanic"), "is not a word of block 2"),
    (lambda s: s["shots"][3]["layers"][1].update(accent=True), "exactly one layer carries the red accent"),
    (lambda s: s["shots"][2].update(cast="cable"), "shows a print"),
    (lambda s: s["shots"][4].pop("title"), "a hero shot needs 'title'"),
    (lambda s: s["shots"][0].update(type="tunnel"), "scenes.json shots/0/type"),
    (lambda s: s["shots"].reverse(), "not after the shot before it"),
])
def test_bad_scenes_are_refused(pilot, change, expect):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    change(s)
    errs = pipeline.check_scenes(s, ch.view)
    assert any(expect in e for e in errs), errs


def test_cold_open_profile_holds_back_the_answer(pilot):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["cold_open"]["withheld"] = ["minutes"]
    s["cold_open"]["date"] = "12 August 1858"
    errs = pipeline.cold_open_problems(s, ch.view)
    assert any("gives away 'minutes'" in e for e in errs)
    assert any("does not name the date" in e for e in errs)


def test_test_clip_is_built_only_as_a_draft():
    with pytest.raises(episode.EpisodeError) as e:
        episode.load_episode(PILOT, draft=False)
    assert any("test_clip" in x for x in e.value.errors)


# --- plan -------------------------------------------------------------------------------------------

def test_plan_starts_shots_on_their_words_and_overlaps_for_transitions(pilot):
    _, ch, scenes = pilot
    words = timed_words(ch.view)
    voice_ms = words[-1].end_ms
    pl = pipeline.plan(scenes, ch.view, words, voice_ms, WORLD)
    shots = pl["shots"]
    assert shots[0]["start_s"] == 0
    first = next(w for w in words if w.block_id == 2 and w.text == "At")
    assert shots[1]["start_s"] == pytest.approx(first.start_ms / 1000 - pipeline.LEAD_S)
    assert shots[-1]["end_s"] == pytest.approx(voice_ms / 1000 + pipeline.TAIL_S)
    assert shots[0]["overlap_s"] == WORLD["transition"]["ms"] / 1000 and shots[-1]["overlap_s"] == 0
    assert shots[0]["frames"] == geom.frames_for(shots[0]["end_s"] + shots[0]["overlap_s"], 24)
    times = [h["at_s"] for h in pl["hits"]]
    assert times == sorted(times) and all(b - a >= 0.25 for a, b in zip(times, times[1:]))
    assert {"boom", "whoosh", "click"} <= {h["kind"] for h in pl["hits"]}


def test_plan_refuses_a_shot_under_one_second(pilot):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["shots"][1]["at"] = "1:Island"
    words = timed_words(ch.view, step_ms=200)
    with pytest.raises(pipeline.PipelineError):
        pipeline.plan(s, ch.view, words, words[-1].end_ms, WORLD)


# --- audit ------------------------------------------------------------------------------------------

def record(tmp_path, **over):
    p = tmp_path / "cast_x.jpg"
    Image.new("RGB", (40, 30)).save(p)
    r = {"path": "assets/cast_x.jpg", "abs_path": str(p), "license": "Public domain", "author": "RMG",
         "source_url": "https://commons.wikimedia.org/wiki/File:X.tiff", "width": 40, "height": 30}
    r.update(over)
    return r


def test_audit_passes_a_sourced_scene_and_lists_every_credit(pilot, tmp_path):
    _, ch, scenes = pilot
    recs = {"agamemnon": record(tmp_path), "cable": record(tmp_path, license="CC0", author="The Met"),
            "harbour": record(tmp_path, license="CC0", author="Robert Charles Dudley")}
    problems, manifest = audit_scene.audit(scenes, recs, WORLD, ch.view)
    assert problems == []
    whats = " ".join(m["what"] for m in manifest)
    assert "agamemnon" in whats and "cable" in whats and "harbour" in whats and "Inter" in whats and "land outlines" in whats
    assert "procedural" in " ".join(m["author"] for m in manifest)
    out = audit_scene.write_credits(manifest, tmp_path / "out", "Pilot")
    assert "| typeface Inter |" in out.read_text()
    assert json.loads((tmp_path / "out" / "credits_manifest.json").read_text()) == manifest


def test_audit_stops_on_a_missing_licence_an_unused_asset_and_an_unsourced_number(pilot, tmp_path):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["cast"].append({"id": "spare", "kind": "print", "source": {"type": "met_object", "target": "1"}})
    s["shots"][0]["hud"]["sub"] = "3 September 1858"
    recs = {"agamemnon": record(tmp_path, license=""), "cable": record(tmp_path)}
    problems, _ = audit_scene.audit(s, recs, WORLD, ch.view)
    text = "\n".join(problems)
    assert "cast 'agamemnon'" in text and "no license" in text
    assert "cast 'spare' is listed but no shot uses it" in text
    assert "shows 3" in text


def test_audit_stops_when_a_shot_asset_was_never_fetched(pilot):
    _, ch, scenes = pilot
    problems, _ = audit_scene.audit(scenes, {}, WORLD, ch.view)
    assert any("has no fetched asset" in p for p in problems)


def test_two_sources_with_two_numbers_are_flagged_for_a_decision():
    view = {"blocks": [
        {"id": 1, "narration": "", "claims": [
            {"text": "The Queen's message took 67 minutes to send.", "source_id": "wiki", "quote": "took 67 minutes"},
            {"text": "The cable failed in September 1858.", "source_id": "wiki"}]},
        {"id": 2, "narration": "", "claims": [
            {"text": "The Queen's message took 16 hours to send.", "source_id": "times", "quote": "took 16 hours"},
            {"text": "The Queen's message took 67 minutes to send.", "source_id": "book", "quote": "67 minutes"}]}]}
    conflicts = audit_scene.number_conflicts(view)
    assert len(conflicts) == 2   # wiki vs times, times vs book; wiki and book agree
    assert all("16" in c["numbers_b"] or "16" in c["numbers_a"] for c in conflicts)
    md = "\n".join(audit_scene.conflicts_section(conflicts))
    assert audit_scene.open_conflicts(md) == 2
    assert audit_scene.open_conflicts(md.replace("| DECIDE |", "| times (owner) |")) == 0
    assert audit_scene.open_conflicts("\n".join(audit_scene.conflicts_section([]))) == 0


# --- sound ------------------------------------------------------------------------------------------

def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


@pytest.mark.parametrize("make", [
    lambda: sound_gen.music(4.0),
    *[(lambda k=k: sound_gen.ambience(k, 3.0)) for k in sound_gen.AMBIENCES],
    *[(lambda k=k: sound_gen.hit(k)) for k in sound_gen.HITS],
])
def test_every_layer_has_sound_and_no_clipping(make):
    x = make()
    assert x.ndim == 2 and x.shape[1] == 2
    assert rms(x) > 0.005
    assert np.max(np.abs(x)) < 0.99
    # no stretch of more than half a second of silence inside a bed
    if len(x) > SR:
        win = SR // 2
        quiet = [rms(x[i:i + win]) < 1e-4 for i in range(SR // 2, len(x) - SR, win)]
        assert not any(quiet)


def test_layers_are_deterministic_and_cached():
    a = sound_gen.ambience("ocean", 2.0)
    assert list(sound_gen.CACHE.glob("amb_ocean_*.wav"))
    assert np.array_equal(a, sound_gen.ambience("ocean", 2.0))


def test_unknown_layers_are_errors():
    with pytest.raises(sound_gen.SoundGenError):
        sound_gen.ambience("jungle", 1.0)
    with pytest.raises(sound_gen.SoundGenError):
        sound_gen.hit("laser")


def test_layers_for_film_and_ducking_pull_the_beds_under_the_voice():
    dur = 6.0
    beds = sound_gen.layers_for_film(dur, [{"start_s": 0, "end_s": 2, "ambience": "ocean"},
                                           {"start_s": 2, "end_s": 6, "ambience": "hall"}],
                                     [{"at_s": 1.0, "kind": "click"}], WORLD["sound"])
    n = int(dur * SR)
    assert set(beds) == {"music", "ambience", "hits"} and all(len(b) == n for b in beds.values())
    voice = np.zeros((n, 2), np.float32)
    t = np.arange(SR) / SR
    voice[2 * SR:3 * SR] = (0.3 * np.sin(2 * np.pi * 220 * t))[:, None]   # speech from 2 s to 3 s
    out = mix.duck_layers(voice, beds, duck_db=10)
    bg = sum(beds.values())
    under = out[int(2.4 * SR):int(2.9 * SR)] - voice[int(2.4 * SR):int(2.9 * SR)]
    free = out[int(5.0 * SR):int(5.4 * SR)]   # after the release
    assert rms(under) / rms(bg[int(2.4 * SR):int(2.9 * SR)]) == pytest.approx(10 ** (-10 / 20), rel=0.15)
    assert rms(free) / rms(bg[int(5.0 * SR):int(5.4 * SR)]) == pytest.approx(1.0, rel=0.05)
    assert np.isfinite(out).all()


# --- picture post -----------------------------------------------------------------------------------

def test_dossier_label_sits_bottom_left():
    img = pipeline.hud_layer((640, 360), WORLD, {"title": "Valentia", "sub": "5 August 1858"})
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.nonzero(a)
    assert xs.max() < 640 * 0.6 and ys.min() > 360 * 0.6
    red = np.asarray(img)[..., :3][a > 0]
    assert ((red[:, 0] > 200) & (red[:, 1] < 90)).any()   # the thin red line
    assert pipeline.hud_layer((640, 360), WORLD, None) is None


def test_grade_is_deterministic_and_darkens_the_corners():
    frame = Image.new("RGB", (320, 180), (128, 128, 128))
    vig = pipeline._vignette((320, 180), WORLD["post"]["vignette"])
    a = np.asarray(pipeline.grade(frame, WORLD, 7, vig, None, 0, None), dtype=float)
    b = np.asarray(pipeline.grade(frame, WORLD, 7, vig, None, 0, None), dtype=float)
    assert np.array_equal(a, b)
    assert a[:10, :10].mean() < a[85:95, 155:165].mean() - 20
    assert pipeline.hud_alpha(0.0) == 0 and pipeline.hud_alpha(2.0) == 1


def test_thumbnails_take_one_frame_per_shot_first(tmp_path):
    cands = []
    for sid in ("a", "b", "c"):
        for f in range(0, 120, 12):
            p = tmp_path / f"{sid}{f}.png"
            img = Image.new("RGB", (320, 180), (10, 10, 10))
            if sid == "a":
                img.paste((229, 57, 53), (100, 60, 100 + f, 120))
            img.save(p)
            cands.append((sid, f, p))
    picked = pipeline.pick_thumbnails(cands, 4)
    assert len(picked) == 4
    assert {s for s, _, _ in picked} == {"a", "b", "c"}
    for sid in ("a", "b", "c"):
        same = sorted(f for s, f, _ in picked if s == sid)
        assert all(b - a >= 24 for a, b in zip(same, same[1:]))
    shots = {"a": {"type": "hero"}, "b": {"type": "map"}, "c": {"type": "document"}}
    paths = pipeline.write_thumbnails(cands, shots, "Atlantic", WORLD, tmp_path)
    assert len(paths) == 4 and all(Image.open(p).size == (1280, 720) for p in paths)
    hero = next(p for p in paths if "_a_" in p.name)
    raw = next(c[2] for c in cands if f"_a_{c[1]:05d}" in hero.name)
    # the hero frame keeps its picture: no title laid over it
    assert np.abs(np.asarray(Image.open(hero), dtype=int)
                  - np.asarray(Image.open(raw).convert("RGB").resize((1280, 720)), dtype=int)).mean() < 4


# --- Blender itself (skipped where it is not installed) ---------------------------------------------

@pytest.mark.skipif(not shutil.which("blender"), reason="Blender is not installed")
def test_scene_builder_renders_a_still(tmp_path):
    shot = {"id": "t", "type": "cutaway", "camera": {"move": "orbit", "amount": 0.3},
            "layers": [{"name": "core", "r": 0.2, "accent": True}, {"name": "jacket", "r": 0.4}]}
    job = {"world": WORLD, "shot": shot, "assets": {},
           "render": {"width": 160, "height": 90, "fps": 24, "samples": 1, "frames": 10, "only": [5],
                      "out": str(tmp_path / "f")}}
    spf = pipeline.run_blender(job, tmp_path / "job.json")
    img = Image.open(tmp_path / "f" / "00005.png")
    assert img.size == (160, 90) and spf > 0
    a = np.asarray(img.convert("RGB"), dtype=int)
    assert ((a[..., 0] - a[..., 1] > 60) & (a[..., 0] > 120)).any()   # the red core


@pytest.mark.skipif(not shutil.which("blender"), reason="Blender is not installed")
def test_scene_builder_refuses_an_unknown_shot_type(tmp_path):
    job = {"world": WORLD, "shot": {"id": "t", "type": "tunnel"}, "assets": {},
           "render": {"width": 64, "height": 36, "fps": 24, "samples": 1, "frames": 1, "out": str(tmp_path)}}
    with pytest.raises(pipeline.PipelineError):
        pipeline.run_blender(job, tmp_path / "job.json")


# --- round 2: voice, rain, place --------------------------------------------------------------------

def test_the_draft_voice_is_kokoro_and_a_missing_model_is_an_error(pilot, tmp_path, monkeypatch):
    assert WORLD["voice"]["engine"] == "kokoro"
    monkeypatch.setattr(pipeline, "KOKORO_DIR", tmp_path / "none")
    with pytest.raises(pipeline.PipelineError, match="Kokoro voice model is missing"):
        pipeline.draft_voice(pilot[1].view, tmp_path / "v.wav", WORLD["voice"])


def test_rain_is_seeded_and_only_where_the_shot_asks():
    img = Image.new("RGB", (320, 180), (40, 40, 40))
    vig = pipeline._vignette((320, 180), 0.0)
    dry = pipeline.grade(img, WORLD, 3, vig, None, 0, None)
    wet = pipeline.grade(img, WORLD, 3, vig, None, 0, None, rain=True)
    again = pipeline.grade(img, WORLD, 3, vig, None, 0, None, rain=True)
    assert np.asarray(wet).mean() > np.asarray(dry).mean()
    assert np.array_equal(np.asarray(wet), np.asarray(again))


def test_place_shots_are_gone_and_a_parallax_scene_shows_a_print(pilot):
    ep, ch, scenes = pilot
    old = copy.deepcopy(scenes)
    old["shots"][1] = {"id": "shore", "type": "place", "at": old["shots"][1]["at"], "title": "Valentia"}
    errs = pipeline.check_scenes(old, ch.view)
    assert len(errs) == 1 and "parallax_scene" in errs[0]
    bad = copy.deepcopy(scenes)
    shore = next(s for s in bad["shots"] if s["type"] == "parallax_scene")
    shore["cast"] = "cable"
    assert any("shows a print" in e for e in pipeline.check_scenes(bad, ch.view))
    del shore["cast"]
    assert any("needs 'cast'" in e for e in pipeline.check_scenes(bad, ch.view))


def test_parallax_scene_whooshes_once_and_clicks_on_its_mark(pilot):
    ep, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    shore = next(x for x in s["shots"] if x["type"] == "parallax_scene")
    shore["mark"], shore["mark_at"] = {"x": 0.1, "y": 0.6, "w": 0.5, "h": 0.08, "kind": "underline"}, 0.45
    shore["transition_in"] = "fade"
    pl = pipeline.plan(s, ch.view, timed_words(ch.view), 30000, WORLD)
    sp = next(x for x in pl["shots"] if x["id"] == shore["id"])
    near = [h for h in pl["hits"] if h["kind"] == "whoosh" and abs(h["at_s"] - sp["start_s"]) < 0.5]
    assert len(near) == 1                                  # the fade's whoosh, no second one on arrival
    assert any(h["why"] == f"{sp['id']}: mark" for h in pl["hits"])
    shore["transition_in"] = "cut"
    pl = pipeline.plan(s, ch.view, timed_words(ch.view), 30000, WORLD)
    assert any(h["why"] == f"{shore['id']}: arrival" for h in pl["hits"])


def _toy_print(path: Path) -> Path:
    """Sky on top, a dark hill with a sharp skyline, a ruled field below."""
    w, h = 320, 200
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.full((h, w, 3), 210, np.uint8)
    hill = yy > 80 + 25 * np.sin(xx / 40)
    a[hill] = 90
    a[(yy > 140) & (xx % 12 < 2)] = 30
    Image.fromarray(a).save(path)
    return path


@pytest.mark.skipif(not shutil.which("blender"), reason="Blender is not installed")
def test_scene_builder_renders_a_print_in_depth_with_its_title_and_red_mark(tmp_path):
    from studio import depth_layers
    src = _toy_print(tmp_path / "print.png")
    data = depth_layers.split(src, tmp_path / "layers", {"bands": 3, "subject": "none"}, WORLD["parallax"]["grade"])
    shot = {"id": "p", "type": "parallax_scene", "cast": "x", "title": "Test", "haze": 0.0, "beam": False,
            "mark": {"x": 0.3, "y": 0.75, "w": 0.4, "h": 0.1, "kind": "underline"}, "mark_at": 0.0,
            "camera": {"move": "truck", "amount": 1.0}}
    px = {"size": data["size"], "layers": [vars(l) for l in data["layers"]],
          "accent_layer": depth_layers.layer_at(data, 0.5, 0.85)}
    job = {"world": WORLD, "shot": shot, "assets": {}, "parallax": px,
           "render": {"width": 192, "height": 108, "fps": 24, "samples": 1, "frames": 10, "only": [9],
                      "out": str(tmp_path / "f")}}
    pipeline.run_blender(job, tmp_path / "job.json")
    a = np.asarray(Image.open(tmp_path / "f" / "00009.png").convert("RGB"), dtype=int)
    assert ((a[..., 0] - a[..., 1] > 60) & (a[..., 0] > 120)).any()   # the red mark
    assert (a.mean(-1) > 150).any() and (a.mean(-1) < 60).any()       # sky and hill both on screen


# --- round 3: render speed ---------------------------------------------------------------------------

@pytest.mark.skipif(not shutil.which("blender"), reason="Blender is not installed")
def test_a_run_of_frames_renders_as_one_animation_with_the_same_pictures(tmp_path):
    """Contiguous frames go through one render(animation=True) call (about 4x faster on the CPU); the
    pictures must match frames rendered one by one."""
    shot = {"id": "t", "type": "cutaway", "camera": {"move": "orbit", "amount": 0.3},
            "layers": [{"name": "core", "r": 0.2, "accent": True}, {"name": "jacket", "r": 0.4}]}
    base = {"width": 160, "height": 90, "fps": 24, "samples": 1, "frames": 10}
    run = {"world": WORLD, "shot": shot, "assets": {}, "render": {**base, "only": [3, 4, 5], "out": str(tmp_path / "a")}}
    one = {"world": WORLD, "shot": shot, "assets": {}, "render": {**base, "only": [5], "out": str(tmp_path / "s")}}
    pipeline.run_blender(run, tmp_path / "run.json")
    pipeline.run_blender(one, tmp_path / "one.json")
    assert all((tmp_path / "a" / f"{f:05d}.png").exists() for f in (3, 4, 5))
    a = np.asarray(Image.open(tmp_path / "a" / "00005.png").convert("RGB"), dtype=int)
    s = np.asarray(Image.open(tmp_path / "s" / "00005.png").convert("RGB"), dtype=int)
    assert np.abs(a - s).mean() < 2


# --- editing: cards, punch-ins on words, intro, dip to black ------------------------------------------

def test_a_punch_in_jumps_on_its_word_and_holds():
    track = [(1.0, 1.2, 0.3, 0.5), (2.0, 1.4, 0.5, 0.5)]
    assert pipeline.punch_at(0.99, track) == (1.0, 0.5, 0.5)
    assert pipeline.punch_at(1.0 + pipeline.PUNCH_S, track) == pytest.approx((1.2, 0.3, 0.5))
    assert pipeline.punch_at(1.8, track)[0] == pytest.approx(1.2)          # holds until the next word
    assert pipeline.punch_at(3.0, track)[0] == pytest.approx(1.4)
    assert 1.0 < pipeline.punch_at(1.0 + pipeline.PUNCH_S / 2, track)[0] < 1.2


def test_punch_crops_inside_the_frame_and_keeps_its_size():
    img = Image.new("RGB", (200, 100), (0, 0, 0))
    img.paste((255, 0, 0), (0, 0, 20, 100))                                 # a red strip on the left edge
    out = pipeline.punch(img, 1.5, 0.0, 0.5)                                # centre past the edge: clamped
    assert out.size == (200, 100)
    a = np.asarray(out)
    assert a[50, 5, 0] > 200 and a[50, 26, 0] > 200 and a[50, 34, 0] < 30  # the strip, magnified 1.5x
    assert pipeline.punch(img, 1.0, 0.5, 0.5) is img


def test_cards_and_punches_are_planned_on_their_words(pilot):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["shots"][2]["punches"] = [{"at": "2:Newfoundland", "zoom": 1.15}]
    s["shots"][3] = {"id": "minutes", "type": "card", "at": "3:Inside", "title": "Copper", "kicker": "Case file",
                     "impact": "boom", "transition_in": "black"}
    assert pipeline.check_scenes(s, ch.view) == []
    pl = pipeline.plan(s, ch.view, timed_words(ch.view), 30000, WORLD)
    card = next(sp for sp in pl["shots"] if sp["id"] == "minutes")
    assert card["transition_in"] == "black"
    assert any(h["why"] == "minutes: card" and h["kind"] == "boom" for h in pl["hits"])
    t = pipeline.anchor_ms("2:Newfoundland", ch.view, timed_words(ch.view)) / 1000
    assert any(abs(h["at_s"] - t) < 0.25 for h in pl["hits"])               # its click, or a stronger hit there
    s["shots"][2]["punches"] = [{"at": "1:Island", "zoom": 1.15}]           # a word before the shot
    with pytest.raises(pipeline.PipelineError, match="outside the shot"):
        pipeline.plan(s, ch.view, timed_words(ch.view), 30000, WORLD)
    s["shots"][2]["punches"] = [{"at": "2:Nowhere", "zoom": 1.15}]
    assert any("not a word of block 2" in e for e in pipeline.check_scenes(s, ch.view))


def test_a_card_number_needs_a_claim(pilot, tmp_path):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["shots"].append({"id": "n", "type": "card", "at": "4:Will", "title": "9 minutes"})
    recs = {"agamemnon": record(tmp_path), "cable": record(tmp_path), "harbour": record(tmp_path)}
    problems, manifest = audit_scene.audit(s, recs, WORLD, ch.view)
    assert any("shows 9" in p for p in problems)
    s["shots"][-1]["title"] = "67 minutes"                                   # in the claim's quote
    problems, manifest = audit_scene.audit(s, recs, WORLD, ch.view)
    assert problems == [] and any("title lettering, red rule" in m["what"] for m in manifest)


def test_intro_pads_the_voice_with_silence(tmp_path):
    wav = tmp_path / "v.wav"
    sound_gen.write_wav(wav, np.full((SR, 2), 0.25, np.float32))
    pipeline.pad_front(wav, 0.5)
    x = pipeline.read_stereo(wav)
    assert len(x) == pytest.approx(1.5 * SR, abs=10)
    assert np.abs(x[: int(0.45 * SR)]).max() < 1e-4 and np.abs(x[int(0.55 * SR):]).min() > 0.2


@pytest.mark.skipif(not shutil.which("blender"), reason="Blender is not installed")
def test_scene_builder_renders_a_card_with_its_red_rule(tmp_path):
    shot = {"id": "c", "type": "card", "title": "Case 001", "kicker": "The black files", "sub": "The Atlantic cable",
            "camera": {"move": "push", "amount": 0.1}}
    job = {"world": WORLD, "shot": shot, "assets": {},
           "render": {"width": 320, "height": 180, "fps": 24, "samples": 1, "frames": 30, "only": [29],
                      "out": str(tmp_path / "f")}}
    pipeline.run_blender(job, tmp_path / "job.json")
    a = np.asarray(Image.open(tmp_path / "f" / "00029.png").convert("RGB"), dtype=int)
    assert ((a[..., 0] - a[..., 1] > 60) & (a[..., 0] > 120)).any()       # the red rule / kicker
    assert (a.min(axis=2) > 200).sum() > 200                                # white title lettering


def test_a_cut_between_shots_has_no_blended_frame(tmp_path):
    clips = []
    for name, colour in (("a", "red"), ("b", "blue")):
        clips.append(tmp_path / f"{name}.mp4")
        import subprocess
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={colour}:s=64x36:r=24:d=1.5",
                        "-pix_fmt", "yuv420p", str(clips[-1])], check=True)
    pl = {"fps": 24, "shots": [{"start_s": 0.0, "overlap_s": 1 / 24, "transition_in": "cut"},
                               {"start_s": 0.889, "overlap_s": 0.0, "transition_in": "cut"}]}
    dest = tmp_path / "j.mp4"
    pipeline.join(clips, pl, dest)
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(dest), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    n = 64 * 36 * 3
    reds = [raw[i] for i in range(0, len(raw), n)]
    assert all(r > 200 or r < 40 for r in reds)                              # every frame is one shot or the other


def test_a_punch_click_on_a_boom_word_keeps_the_boom(pilot):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    s["shots"][-1]["punches"] = [{"at": "4:Will", "zoom": 1.16}]
    pl = pipeline.plan(s, ch.view, timed_words(ch.view), 30000, WORLD)
    will = [h for h in pl["hits"] if "4:Will" in h["why"]]
    assert len(will) == 1 and will[0]["kind"] == "boom"


# --- flat shots (round 6) ---------------------------------------------------------------------------

from studio.blender import flat  # noqa: E402


def test_framing_eases_to_the_next_key_and_drifts_in_while_it_holds():
    a, b = {"x": 0.0, "y": 0.0, "w": 1.0}, {"x": 0.5, "y": 0.5, "w": 0.4}
    keys = [(0.0, a), (2.0, b)]
    x0, y0, w0 = flat.framing_at(0.0, keys, 1600, 900, 16 / 9, drift=0.0)
    assert (x0, w0) == (0.5, 1.0)
    assert flat.framing_at(1.9, keys, 1600, 900, 16 / 9, drift=0.0) == (x0, y0, w0)
    xe, _, we = flat.framing_at(2.0 + flat.MOVE_S, keys, 1600, 900, 16 / 9, drift=0.0)
    assert xe == pytest.approx(0.7) and we == pytest.approx(0.4)
    assert flat.framing_at(4.0, [(0.0, a)], 1600, 900, 16 / 9, drift=0.1)[2] == pytest.approx(0.9)


def test_a_framing_off_the_picture_is_refused():
    assert flat.rect_problems([{"x": 0.0, "y": 0.0, "w": 1.0}], 1600, 900, 16 / 9) == []
    errs = flat.rect_problems([{"x": 0.0, "y": 0.5, "w": 1.0}], 1600, 900, 16 / 9)
    assert errs and "runs off the picture" in errs[0]


def test_the_tape_types_letter_by_letter_and_is_the_same_frame_twice():
    assert flat.letters_shown(0.0, 10) == 0
    assert flat.letters_shown(100.0, 10) == 10
    assert flat.letters_shown(0.25 + 3 / flat.TAPE_CPS + 1e-6, 10) == 3
    font = WORLD["type"]["mono_font"]
    t1 = flat.Tape("UNITED", (320, 180), WORLD["flat"], font, seed=3)
    t2 = flat.Tape("UNITED", (320, 180), WORLD["flat"], font, seed=3)
    f1, f2 = np.asarray(t1.frame(4)), np.asarray(t2.frame(4))
    assert f1.shape == (180, 320, 3) and np.array_equal(f1, f2)
    assert not np.array_equal(f1, np.asarray(t1.frame(1)))


def test_print_move_and_telegram_rules(pilot):
    _, ch, scenes = pilot
    s = copy.deepcopy(scenes)
    pm = next(sh for sh in s["shots"] if sh["type"] == "print_move")
    pm["keys"][0]["at"] = "2:the"
    pm["keys"][1].pop("at")
    s["shots"].insert(1, {"id": "tape", "type": "telegram", "at": "1:Ireland", "text": "Glory to the cable"})
    errs = pipeline.check_scenes(s, ch.view)
    assert any("first framing is where the shot starts" in e for e in errs)
    assert any("every framing after the first moves on a word" in e for e in errs)
    assert any("not, word for word, in any claim quote" in e for e in errs)


def test_repetition_gate_catches_template_edits():
    sh = lambda i, t, **k: {"id": i, "type": t, **k}  # noqa: E731
    a = {"shots": [sh("a", "parallax_scene", cast="x", camera={"move": "truck"}),
                   sh("b", "parallax_scene", cast="y", camera={"move": "truck"}),
                   sh("c", "card", title="t", camera={"move": "truck"}),
                   sh("d", "card", title="u")]}
    b = {"shots": [sh("e", "parallax_scene", cast="x"), sh("f", "black")]}
    errs = pipeline.repetition_problems([("c1", a), ("c2", b)])
    assert any("both parallax_scene shots in a row" in e for e in errs)
    assert any("2 card shots" in e for e in errs)
    assert any("three shots running use the camera move 'truck'" in e for e in errs)
    assert any("'e' repeats c1/a" in e for e in errs)


def test_the_pilot_passes_the_repetition_gate():
    ep = episode.load_episode(PILOT, draft=True)
    assert pipeline.repetition_problems([(c.id, pipeline.load_scenes(c)) for c in ep.chapters]) == []


@pytest.mark.parametrize("kind", ["telegraph", "crowd", "fire"])
def test_new_ambiences_have_sound(kind):
    a = sound_gen.ambience(kind, 2.0)
    assert a.shape[1] == 2 and np.abs(a).max() > 0.01 and np.abs(a).max() <= 1.0


def test_a_hush_drops_the_music_for_the_black_shot():
    spans = [{"start_s": 0.0, "end_s": 2.0}, {"start_s": 2.0, "end_s": 4.0, "hush": True},
             {"start_s": 4.0, "end_s": 6.0}]
    lay = sound_gen.layers_for_film(6.0, spans, [], WORLD["sound"])
    m = lay["music"]
    assert np.abs(m[int(2.5 * SR):int(3.5 * SR)]).max() == 0
    assert np.abs(m[int(0.5 * SR):int(1.5 * SR)]).max() > 0


# --- round 7: real models, sets, flash cuts ---------------------------------------------------------

def live_scenes(i: int):
    ep = episode.load_episode(PILOT, draft=True)
    return ep.chapters[i], pipeline.load_scenes(ep.chapters[i])


def test_the_live_pilot_scenes_are_valid_and_built_from_sets():
    for i in (0, 1):
        ch, scenes = live_scenes(i)
        assert pipeline.check_scenes(scenes, ch.view) == []
        sets = [s for s in scenes["shots"] if s["type"] == "set"]
        assert len(sets) >= len(scenes["shots"]) / 2
        assert not any(s["type"] == "print_move" for s in scenes["shots"])


def test_only_cc0_and_cc_by_models_are_allowed():
    from studio.sources import sketchfab
    assert sketchfab.license_problem("cc0", "x") is None and sketchfab.license_problem("by", "x") is None
    for slug in ("by-nc", "by-nd", "by-sa", "by-nc-sa", "st", "ed", ""):
        assert "not allowed" in sketchfab.license_problem(slug, "x")


def test_polyhaven_refuses_a_path_outside_the_model_folder():
    from studio.sources import polyhaven, sketchfab
    with pytest.raises(sketchfab.ModelError):
        polyhaven._safe_rel("../../etc/passwd", "x")
    assert str(polyhaven._safe_rel("textures/a.jpg", "x")) == "textures/a.jpg"


@pytest.mark.parametrize("change, expect", [
    (lambda sh: sh["models"][0].update(cast="cable"), "a set shows 3D models"),
    (lambda sh: sh["models"][0].update(height_m=2.0), "exactly one of height_m or length_m"),
    (lambda sh: sh["models"][0].update(copies=3), "has copies but no gap_m"),
    (lambda sh: sh.update(view={"look": "nobody"}), "view.look 'nobody'"),
    (lambda sh: sh.update(camera={"move": "hold"}), "never holds still"),
    (lambda sh: sh["models"][0].update(cast="ghost"), "is not in the cast"),
])
def test_bad_sets_are_refused(change, expect):
    ch, scenes = live_scenes(0)
    s = copy.deepcopy(scenes)
    sh = next(x for x in s["shots"] if x["type"] == "set" and "length_m" in x["models"][0])
    change(sh)
    errs = pipeline.check_scenes(s, ch.view)
    assert any(expect in e for e in errs), errs


def test_set_fields_belong_to_a_set():
    ch, scenes = live_scenes(0)
    s = copy.deepcopy(scenes)
    s["shots"][0]["wire"] = {"points": [[0, 0, 0], [1, 1, 0]]}
    assert any("belong to a set shot" in e for e in pipeline.check_scenes(s, ch.view))


def test_two_sets_in_a_row_must_change_the_models():
    sh = lambda i, m, az=0: {"id": f"s{i}", "type": "set", "models": [{"cast": m, "length_m": 2}],  # noqa: E731
                             "camera": {"move": ["push", "orbit", "truck"][i % 3]}, "view": {"azimuth_deg": az}}
    ok = {"shots": [sh(0, "a"), sh(1, "b"), sh(2, "a", 120)]}
    assert pipeline.repetition_problems([("c", ok)]) == []
    again = {"shots": [sh(0, "a"), sh(1, "b"), sh(2, "a")]}       # same model from the same side: a repeat
    assert any("repeats c/s0" in e for e in pipeline.repetition_problems([("c", again)]))
    bad = {"shots": [sh(0, "a"), sh(1, "a")]}
    assert any("same models in a row" in e for e in pipeline.repetition_problems([("c", bad)]))


def test_flash_overlaps_a_few_frames_and_joins_through_white():
    ch, scenes = live_scenes(0)
    pl = pipeline.plan(scenes, ch.view, timed_words(ch.view), 30000, WORLD)
    shots = {s["id"]: s for s in pl["shots"]}
    flashed = [s for s in scenes["shots"][1:] if s.get("transition_in") == "flash"]
    assert flashed
    i = [s["id"] for s in scenes["shots"]].index(flashed[0]["id"])
    before = pl["shots"][i - 1]
    assert before["overlap_s"] == pytest.approx(WORLD["transition"]["flash_frames"] / WORLD["render"]["fps"])
    assert shots[flashed[0]["id"]]["transition_in"] == "flash" and pipeline.XFADE["flash"] == "fadewhite"
    assert any(h["why"].endswith(": flash") for h in pl["hits"])


def test_a_set_camera_moves_at_constant_speed():
    base = {"eye": (0, -10, 5), "target": (0, 0, 0)}
    x = [geom.camera_pose("truck", 2.0, t, base, ease=False)[0][0] for t in (0.0, 0.5, 1.0)]
    assert x[1] - x[0] == pytest.approx(x[2] - x[1]) and x[2] != x[0]


def test_audit_credits_a_model_with_author_licence_and_link(tmp_path):
    f = tmp_path / "m.glb"
    f.write_bytes(b"glTF")
    scenes = {"cast": [{"id": "ship", "kind": "model", "source": {"type": "sketchfab", "target": "u"}}],
              "shots": [{"id": "a", "type": "set", "models": [{"cast": "ship", "length_m": 3}], "title": "Valentia"}]}
    rec = {"model": True, "abs_path": str(f), "path": "sketchfab:u", "title": "A ship", "author": "someone",
           "license": "CC BY 4.0", "source_url": "https://sketchfab.com/3d-models/u"}
    view = {"blocks": [{"id": 1, "narration": "x", "claims": []}]}
    problems, manifest = audit_scene.audit(scenes, {"ship": rec}, WORLD, view)
    assert problems == []
    row = next(m for m in manifest if "3D model 'ship'" in m["what"])
    assert row["author"] == "someone" and row["license"] == "CC BY 4.0" and row["url"].startswith("https://")
    problems, _ = audit_scene.audit(scenes, {"ship": {**rec, "license": ""}}, WORLD, view)
    assert any("has no license" in p for p in problems)
