"""The blackfiles film, from a chapter's scenes.json to an MP4 with four sound layers (PLAN.md §10 2026-12-18).

build_video.py hands an episode here after its validate stage when `meta.renderer` is "blender". Per chapter:

    1. scenes   scenes.json against schemas/scenes.schema.json, anchors, per-type fields, cold-open profile
    2. assets   the archive prints (assets.fetch_cast, the same providers and licence policy as Remotion)
    3. audit    audit_scene.audit: every asset has a source and licence, every number on screen a claim;
                CREDITS.md + credits_manifest.json. Any problem stops here, before Blender starts.
    4. voice    voiceover.* in the chapter; in --draft without one, the local Kokoro voice (marked DRAFT)
    5. plan     shot spans from the aligned words, transitions, hit times
    6. stills   one frame of every shot, with its dossier label, on one sheet (output/stills_sheet.jpg)
    7. clips    every shot rendered by Blender (scene_builder.py), graded (grain, vignette), labelled
    8. join     ffmpeg xfade between the shots
    9. sound    voice + music + ambience + hits (sound_gen), ducked under the voice, -14 LUFS (mix.finish)
   10. thumbs   four 16:9 thumbnails from the strongest hero frames
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import time
import zlib
from pathlib import Path

import numpy as np
from jsonschema import Draft7Validator
from PIL import Image, ImageDraw, ImageFont

from studio import align, assets, audio, config, depth_layers, domain, mix, sound_gen, tts_text
from studio.blender import audit_scene, flat, geom, threejs

SCHEMA = config.ROOT_DIR / "schemas" / "scenes.schema.json"
WORLDS = config.ROOT_DIR / "worlds"
BUILDER = Path(__file__).with_name("scene_builder.py")
BLENDER = shutil.which("blender") or "blender"
TAIL_S = 1.2            # the film runs on after the last word
LEAD_S = 0.15           # a shot starts this much before its word
STILL_AT = 0.6          # where in a shot the stills sheet samples it
MAP_ASPECT = 0.62
KOKORO_DIR = config.CACHE_DIR / "kokoro"
KOKORO_FILES = {"model": "kokoro-v1.0.int8.onnx", "voices": "voices-v1.0.bin"}
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
TYPE_FIELDS = {"map": ["map"], "document": ["cast"], "hero": ["title"], "cutaway": ["layers"],
               "parallax_scene": ["cast"], "card": ["title"], "print_move": ["cast", "keys"],
               "telegram": ["text"], "black": [], "set": ["models"],
               "footage": ["cast", "in_s"], "profile": ["show"], "threejs": ["scene3d"]}
FOOTAGE_FIELDS = ("in_s", "speed", "frame", "focus_x", "focus_y", "push", "through_cuts", "film_sound_db",
                  "film_sound_until")
PUNCH_S = 0.18          # a punch-in closes in this fast
HIT_RANK = {"click": 0, "whoosh": 1, "boom": 2}
XFADE = {"fade": "fade", "wipe": "wipeleft", "cut": "fade", "black": "fadeblack", "flash": "fadewhite"}


class PipelineError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def load_world(world_id: str) -> dict:
    path = WORLDS / f"{world_id}.json"
    if not path.exists():
        raise PipelineError([f"world '{world_id}' is not in worlds/"])
    w = json.loads(path.read_text(encoding="utf-8"))
    if w.get("renderer") != "blender":
        raise PipelineError([f"worlds/{world_id}.json is not a Blender world (renderer: {w.get('renderer')})"])
    return w


# --- 1. scenes --------------------------------------------------------------------------------------

def _anchor_index(anchor: str, view: dict) -> tuple[int, str]:
    b, word = anchor.split(":", 1)
    return int(b), align.norm(word)


def check_scenes(scenes: dict, view: dict) -> list[str]:
    """Schema, then what a schema cannot say: anchors name real words in order, each type has its fields,
    a cutaway has exactly one red layer, a document shows a print and a hero a cutout."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if any(sh.get("type") == "place" for sh in scenes.get("shots", [])):
        return ["shot type 'place' was removed: people, ships and buildings are not built from bpy shapes; "
                "show an archive print of the place in depth with 'parallax_scene'"]
    errs = [f"scenes.json {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
            for e in sorted(Draft7Validator(schema).iter_errors(scenes), key=lambda e: list(e.path))]
    if errs:
        return errs
    words = align.script_words(view)
    seq = [(w.block_id, align.norm(w.text)) for w in words]
    cast = {c["id"]: c for c in scenes["cast"]}
    for p in scenes.get("pauses", []):
        if _anchor_index(p["after"], view) not in seq:
            errs.append(f"pause after '{p['after']}': not a word of the script")
    last = -1
    seen = set()
    for i, sh in enumerate(scenes["shots"]):
        name = f"shot '{sh['id']}'"
        if sh["id"] in seen:
            errs.append(f"{name}: the id is used twice")
        seen.add(sh["id"])
        for f in TYPE_FIELDS[sh["type"]]:
            if f not in sh:
                errs.append(f"{name}: a {sh['type']} shot needs '{f}'")
        if i == 0 and "at" in sh:
            errs.append(f"{name}: the first shot starts with the film; drop its 'at'")
        if i > 0 and "at" not in sh:
            errs.append(f"{name}: every shot after the first needs 'at' (the word it starts on)")
        anchors = ([sh["at"]] if "at" in sh else []) + [h["at"] for h in sh.get("hits", [])] + \
            [p["at"] for p in sh.get("punches", [])] + [k["at"] for k in sh.get("keys", [])[1:] if "at" in k] + \
            list(sh.get("beats", []))
        for j, a in enumerate(anchors):
            key = _anchor_index(a, view)
            idx = [k for k, s in enumerate(seq) if s == key]
            if not idx:
                errs.append(f"{name}: '{a}' is not a word of block {key[0]}")
            elif j == 0 and "at" in sh:     # a hit or punch on the shot's own first word is not a second start
                if idx[0] <= last:
                    errs.append(f"{name}: starts on '{a}', not after the shot before it")
                last = idx[0]
        if sh["type"] == "cutaway" and "layers" in sh:
            red = [ly["name"] for ly in sh["layers"] if ly.get("accent")]
            if len(red) != 1:
                errs.append(f"{name}: exactly one layer carries the red accent (has {len(red)})")
            rs = [ly["r"] for ly in sh["layers"]]
            if rs != sorted(rs) or len(set(rs)) != len(rs):
                errs.append(f"{name}: layers go from the inside out, each wider than the one before")
        if sh["type"] == "map" and "map" in sh:
            targets = [p for p in sh["map"]["places"] if p.get("target")]
            if len(targets) != 1:
                errs.append(f"{name}: exactly one place is the target (has {len(targets)})")
        if sh["type"] == "print_move" and sh.get("keys"):
            if "at" in sh["keys"][0]:
                errs.append(f"{name}: the first framing is where the shot starts; drop its 'at'")
            if any("at" not in k for k in sh["keys"][1:]):
                errs.append(f"{name}: every framing after the first moves on a word ('at')")
        if sh["type"] == "telegram" and "text" in sh:
            quotes = [_squash(c.get("quote", "")) for b in view["blocks"] for c in b["claims"]]
            if not any(_squash(sh["text"]) in q for q in quotes):
                errs.append(f"{name}: the tape text is not, word for word, in any claim quote of this chapter")
        if sh["type"] in ("document", "hero", "parallax_scene", "print_move") and sh.get("cast"):
            el = cast.get(sh["cast"])
            want = "cutout" if sh["type"] == "hero" else "print"
            if el and el["kind"] != want:
                errs.append(f"{name}: a {sh['type']} shot shows a {want}, cast '{el['id']}' is a {el['kind']}")
        if sh["type"] == "footage" and sh.get("cast"):
            el = cast.get(sh["cast"])
            if el and el["kind"] != "footage":
                errs.append(f"{name}: a footage shot plays a film, cast '{el['id']}' is a {el['kind']}")
        elif any(k in sh for k in FOOTAGE_FIELDS):
            errs.append(f"{name}: {', '.join(k for k in FOOTAGE_FIELDS if k in sh)} belong to a footage shot")
        if "film_sound_until" in sh and ("film_sound_db" not in sh or sh["film_sound_until"] <= sh.get("in_s", 0)):
            errs.append(f"{name}: film_sound_until goes with film_sound_db and lies after in_s")
        if sh["type"] == "footage" and "film_sound_db" in sh and sh.get("speed", 1.0) != 1.0:
            errs.append(f"{name}: film_sound_db plays the film's sound in sync, so the shot runs at speed 1")
        if sh["type"] == "set":
            errs += set_problems(sh, cast)
        elif any(k in sh for k in ("models", "wire", "view", "title_at")):
            errs.append(f"{name}: models, wire, view and title_at belong to a set shot")
        if sh["type"] != "threejs" and any(k in sh for k in ("scene3d", "beats", "corner")):
            errs.append(f"{name}: scene3d, beats and corner belong to a threejs shot")
    if any(sh["type"] == "threejs" for sh in scenes["shots"]):
        errs += threejs.check()
    errs += cold_open_problems(scenes, view)
    return errs


def set_problems(sh: dict, cast: dict) -> list[str]:
    """A set shows models only (pictures go on the floor as a document shot), each sized one way, and looks
    at one of its own models."""
    name = f"shot '{sh['id']}'"
    errs = []
    ids = []
    for m in sh.get("models", []):
        el = cast.get(m["cast"])
        ids.append(m["cast"])
        if el is None:
            errs.append(f"{name}: model '{m['cast']}' is not in the cast")
        elif el["kind"] != "model":
            errs.append(f"{name}: a set shows 3D models, cast '{m['cast']}' is a {el['kind']}")
        if ("height_m" in m) == ("length_m" in m):
            errs.append(f"{name}: model '{m['cast']}' needs exactly one of height_m or length_m")
        if m.get("copies", 1) > 1 and "gap_m" not in m:
            errs.append(f"{name}: model '{m['cast']}' has copies but no gap_m")
    look = (sh.get("view") or {}).get("look")
    if look and look not in ids:
        errs.append(f"{name}: view.look '{look}' is not one of the shot's models")
    if (sh.get("camera") or {}).get("move") == "hold":
        errs.append(f"{name}: a set never holds still; the camera keeps moving through the cut")
    if "cast" in sh:
        errs.append(f"{name}: a set lists its models in 'models', not 'cast'")
    return errs


def _squash(text: str) -> str:
    return " ".join(text.lower().split())


def repetition_problems(chapters: list[tuple[str, dict]]) -> list[str]:
    """What makes an edit look made by a template: the same kind of shot twice in a row, the same picture shown
    the same way twice, the same procedural scene twice in a film, more than one card or map in a chapter, the
    same camera move three shots running."""
    errs = []
    seen: dict[tuple, str] = {}
    for ch_id, scenes in chapters:
        shots = scenes["shots"]
        for a, b in zip(shots, shots[1:]):
            if a["type"] == b["type"] == "footage":
                # cutting film to film is the newsreel format; what must change is the stretch of film
                if a["cast"] == b["cast"] and abs(a["in_s"] - b["in_s"]) < 1.0:
                    errs.append(f"{ch_id}: '{a['id']}' and '{b['id']}' play the same stretch of film in a row")
            elif a["type"] == b["type"] == "set":
                # one world of sets is the format; what must change between two sets is the models on show
                if _set_models(a) == _set_models(b):
                    errs.append(f"{ch_id}: '{a['id']}' and '{b['id']}' are sets of the same models in a row")
            elif a["type"] == b["type"]:
                errs.append(f"{ch_id}: '{a['id']}' and '{b['id']}' are both {a['type']} shots in a row")
        for kind in ("card", "map"):
            n = [sh["id"] for sh in shots if sh["type"] == kind]
            if len(n) > 1:
                errs.append(f"{ch_id}: {len(n)} {kind} shots ({', '.join(n)}); one per chapter")
        moves = [(sh.get("camera") or {}).get("move") for sh in shots]
        for i in range(len(moves) - 2):
            if moves[i] and moves[i] == moves[i + 1] == moves[i + 2]:
                errs.append(f"{ch_id}: three shots running use the camera move '{moves[i]}' "
                            f"({', '.join(sh['id'] for sh in shots[i:i + 3])})")
        for sh in shots:
            if sh["type"] in ("black", "card", "telegram", "map"):
                continue
            if sh["type"] == "footage":
                key = ("footage", sh["cast"], round(sh["in_s"]))
            elif sh["type"] == "profile":
                key = ("profile", sh["show"])
            elif sh["type"] == "threejs":
                # a scene may come back to carry on after a cut away (its beats then lie partly before it starts),
                # but never twice from the same word
                key = ("threejs", sh["scene3d"], sh.get("at"))
            elif sh["type"] == "set":
                key = ("set", _set_models(sh), round((sh.get("view") or {}).get("azimuth_deg", 0) / 30))
            else:
                key = (sh["type"], sh.get("cast") or json.dumps(sh.get("layers"), sort_keys=True))
            if key in seen:
                errs.append(f"{ch_id}: '{sh['id']}' repeats {seen[key]} ({sh['type']} of the same "
                            f"{'picture' if sh.get('cast') else 'scene'})")
            else:
                seen[key] = f"{ch_id}/{sh['id']}"
    return errs


def _set_models(sh: dict) -> tuple:
    return tuple(sorted({m["cast"] for m in sh.get("models", [])}))


def cold_open_problems(scenes: dict, view: dict) -> list[str]:
    """The cold-open profile (prompts/cold_open.md): place, date and stakes said in the opening, the answer
    held back for the whole chapter."""
    co = scenes.get("cold_open")
    if not co:
        return []
    errs = []
    first = view["blocks"][0]["narration"].lower()
    whole = " ".join(b["narration"] for b in view["blocks"]).lower()
    for key in ("place", "date"):
        if co[key].lower() not in first:
            errs.append(f"cold open: the first block does not name the {key} ('{co[key]}')")
    for w in co["withheld"]:
        if w.lower() in whole:
            errs.append(f"cold open: the narration gives away '{w}', which the profile holds back")
    return errs


# --- 4. voice ---------------------------------------------------------------------------------------

def draft_voice(view: dict, dest: Path, spec: dict, lexicon: dict | None = None) -> Path:
    """A local, free voice (Kokoro-82M, Apache 2.0, ONNX on the CPU) so a draft has a natural read and real
    timing: one take per block, a short breath between blocks. 0 credits. Missing model = error.
    Dates and years are spelled out first (tts_text.spoken); words in the episode's pronunciation.json are
    spliced in as IPA."""
    lexicon = lexicon or {}
    unused = tts_text.unused_entries([b["narration"] for b in view["blocks"]], lexicon)
    if unused:
        raise PipelineError([f"pronunciation.json has words the narration never says: {', '.join(unused)}"])
    paths = {k: KOKORO_DIR / v for k, v in KOKORO_FILES.items()}
    missing = [p.name for p in paths.values() if not p.exists()]
    if missing:
        raise PipelineError([f"the Kokoro voice model is missing ({', '.join(missing)}): download "
                             + " and ".join(KOKORO_URL + f for f in KOKORO_FILES.values()) + f" into {KOKORO_DIR}, "
                             "or add a voiceover file to the chapter"])
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        raise PipelineError(["kokoro-onnx is not installed (.venv/bin/pip install -r requirements.txt)"])
    k = Kokoro(str(paths["model"]), str(paths["voices"]))
    parts, sr = [], 24000
    lang = spec.get("lang", "en-us")
    for b in view["blocks"]:
        text = tts_text.spoken(b["narration"])
        if lexicon:
            phon = tts_text.with_lexicon(text, lexicon, lambda s: k.tokenizer.phonemize(s, lang))
            x, sr = k.create(phon, voice=spec["voice"], speed=spec.get("speed", 1.0), lang=lang, is_phonemes=True)
        else:
            x, sr = k.create(text, voice=spec["voice"], speed=spec.get("speed", 1.0), lang=lang)
        parts += [np.asarray(x, np.float32), np.zeros(int(spec.get("gap_s", 0.3) * sr), np.float32)]
    pcm = (np.clip(np.concatenate(parts), -1, 32767 / 32768) * 32768).astype("<i2")
    dest.parent.mkdir(parents=True, exist_ok=True)
    import wave
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return dest


def pad_front(wav: Path, seconds: float) -> None:
    """Silence before the first word, for a sting at the head of a chapter."""
    tmp = wav.with_suffix(".pad.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"adelay={int(round(seconds * 1000))}:all=1",
                    str(tmp)], check=True)
    tmp.replace(wav)


def read_stereo(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar",
                          str(audio.SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


# --- 5. plan ----------------------------------------------------------------------------------------

def anchor_ms(anchor: str, view: dict, words: list) -> int:
    """When the anchor's word starts; 'N:word+' is when it ends (a shot that opens a pause)."""
    b, w = _anchor_index(anchor, view)
    for x in words:
        if x.block_id == b and align.norm(x.text) == w and x.start_ms >= 0:
            return x.end_ms if anchor.endswith("+") else x.start_ms
    raise PipelineError([f"'{anchor}' has no time in the aligned voice"])


def insert_pauses(voice: np.ndarray, words: list, pauses: list[dict], view: dict) -> tuple[np.ndarray, list]:
    """Silence opened in the voice after each pause's word; the words after it move later by as much.
    Works on any voice (draft or final), so the archive's own sound always gets its room."""
    import dataclasses
    words = [dataclasses.replace(w) for w in words]
    for p in sorted(pauses, key=lambda p: anchor_ms(p["after"] + "+", view, words)):
        at_ms = anchor_ms(p["after"] + "+", view, words)
        add_ms = int(round(p["s"] * 1000))
        i = int(round(at_ms / 1000 * audio.SR))
        voice = np.concatenate([voice[:i], np.zeros((int(round(p["s"] * audio.SR)), voice.shape[1]), voice.dtype),
                                voice[i:]])
        for w in words:
            if w.start_ms >= at_ms:
                w.start_ms += add_ms
                w.end_ms += add_ms
    return voice, words


def pauses_end_ms(words: list, pauses: list[dict], view: dict) -> int:
    """Where the last pause ends (a pause after the final word runs past the voice)."""
    return max((anchor_ms(p["after"] + "+", view, words) + int(round(p["s"] * 1000)) for p in pauses), default=0)


def plan(scenes: dict, view: dict, words: list, voice_ms: int, world: dict) -> dict:
    """Shot spans (s), frames to render (with the overlap the next transition needs), and hit times."""
    fps = world["render"]["fps"]
    tr = world["transition"]["ms"] / 1000
    dur = voice_ms / 1000 + scenes.get("outro_s", TAIL_S)  # voice_ms already counts the intro (padded by it)
    starts = [0.0] + [max(0.0, anchor_ms(sh["at"], view, words) / 1000 - (0 if sh["at"].endswith("+") else LEAD_S))
                      for sh in scenes["shots"][1:]]
    shots = []
    for i, sh in enumerate(scenes["shots"]):
        end = starts[i + 1] if i + 1 < len(starts) else dur
        kind = sh.get("transition_in", world["transition"]["kind"]) if i else "cut"
        nxt = scenes["shots"][i + 1].get("transition_in", world["transition"]["kind"]) if i + 1 < len(starts) else "cut"
        flash = world["transition"].get("flash_frames", 4) / fps
        over = ({"cut": 1 / fps, "flash": flash}.get(nxt, tr)) if i + 1 < len(starts) else 0.0
        shots.append({"id": sh["id"], "type": sh["type"], "start_s": round(starts[i], 3), "end_s": round(end, 3),
                      "transition_in": kind, "overlap_s": over,
                      "frames": geom.frames_for(end - starts[i] + over, fps), "ambience": sh.get("ambience")})
    for a, b in zip(shots, shots[1:]):
        if b["start_s"] - a["start_s"] < 1.0:
            raise PipelineError([f"shot '{b['id']}' starts {b['start_s'] - a['start_s']:.2f}s after "
                                 f"'{a['id']}'; a shot lasts at least 1 s"])
    hits = []
    for sh, sp in zip(scenes["shots"], shots):
        span = sp["end_s"] - sp["start_s"] + sp["overlap_s"]
        if sp["start_s"] > 0 and sp["transition_in"] == "flash":
            hits.append({"at_s": max(0.0, sp["start_s"] - 0.04), "kind": "whoosh", "why": f"{sh['id']}: flash"})
        elif sp["start_s"] > 0 and sp["transition_in"] != "cut":
            hits.append({"at_s": max(0.0, sp["start_s"] - 0.25), "kind": "whoosh", "why": f"{sh['id']}: cut"})
        if sh["type"] == "document" and sh.get("mark"):
            hits.append({"at_s": sp["start_s"] + span * sh.get("mark_at", 0.35), "kind": "click", "why": f"{sh['id']}: mark"})
        if sh["type"] == "map":
            hits.append({"at_s": sp["start_s"] + span * sh.get("route_draw", [0.08, 0.6])[1], "kind": "click",
                         "why": f"{sh['id']}: target"})
        if sh["type"] == "hero":
            hits.append({"at_s": sp["start_s"] + 0.05, "kind": "boom", "why": f"{sh['id']}: reveal"})
        if sh["type"] == "parallax_scene":
            if sp["transition_in"] == "cut":
                hits.append({"at_s": sp["start_s"] + 0.05, "kind": "whoosh", "why": f"{sh['id']}: arrival"})
            if sh.get("mark"):
                hits.append({"at_s": sp["start_s"] + span * sh.get("mark_at", 0.4), "kind": "click",
                             "why": f"{sh['id']}: mark"})
        for k in sh.get("keys", [])[1:]:
            t = anchor_ms(k["at"], view, words) / 1000
            if not sp["start_s"] <= t < sp["end_s"]:
                raise PipelineError([f"shot '{sh['id']}': framing on '{k['at']}' at {t:.2f}s is outside the shot "
                                     f"({sp['start_s']:.2f}–{sp['end_s']:.2f}s)"])
        if sh["type"] == "black" or sh.get("hush") or "film_sound_db" in sh:
            sp["hush"] = True
        if sh["type"] == "card":
            hits.append({"at_s": sp["start_s"] + 0.05, "kind": sh.get("impact", "click"), "why": f"{sh['id']}: card"})
        for p in sh.get("punches", []):
            t = anchor_ms(p["at"], view, words) / 1000
            if not sp["start_s"] <= t < sp["end_s"]:
                raise PipelineError([f"shot '{sh['id']}': punch '{p['at']}' at {t:.2f}s is outside the shot "
                                     f"({sp['start_s']:.2f}–{sp['end_s']:.2f}s)"])
            hits.append({"at_s": t, "kind": "click", "why": f"{sh['id']}: punch {p['at']}"})
        if sh["type"] == "cutaway":
            hits.append({"at_s": sp["start_s"] + span * sh.get("reveal", [0.1, 0.55])[0], "kind": "whoosh",
                         "why": f"{sh['id']}: reveal"})
        for h in sh.get("hits", []):
            hits.append({"at_s": anchor_ms(h["at"], view, words) / 1000, "kind": h["kind"], "why": f"{sh['id']}: {h['at']}"})
    hits.sort(key=lambda h: h["at_s"])
    kept: list[dict] = []
    for h in hits:  # two hits closer than 0.25 s blur into one: keep the stronger (boom > whoosh > click)
        h = {**h, "at_s": round(h["at_s"], 3)}
        if kept and h["at_s"] - kept[-1]["at_s"] < 0.25:
            if HIT_RANK[h["kind"]] > HIT_RANK[kept[-1]["kind"]]:
                kept[-1] = {**h, "at_s": kept[-1]["at_s"]}
            continue
        kept.append(h)
    return {"fps": fps, "duration_s": round(dur, 3), "shots": shots, "hits": kept}


# --- parallax planes --------------------------------------------------------------------------------

PARALLAX_KEYS = ("bands", "splits", "subject", "subject_box", "focus")


def parallax_layers(sh: dict, rec: dict, world: dict, dest: Path) -> dict:
    """The print of a parallax_scene split into planes (cached); which plane carries the red mark."""
    spec = {k: sh[k] for k in PARALLAX_KEYS if k in sh}
    if "overlap" in sh:
        spec["reveal"] = sh["overlap"]
    if "focus" not in spec and sh.get("mark"):
        a = sh["mark"]
        spec["focus"] = {"x": a["x"] + a["w"] / 2, "y": a["y"] + a["h"] / 2}
    try:
        data = depth_layers.split(Path(rec["abs_path"]), dest, spec, world.get("parallax", {}).get("grade", {}))
    except depth_layers.LayerError as e:
        raise PipelineError([f"shot '{sh['id']}': {e}"])
    out = {"size": data["size"], "layers": [vars(l) for l in data["layers"]], "notes": data["notes"]}
    if sh.get("mark"):
        a = sh["mark"]
        out["accent_layer"] = depth_layers.layer_at(data, a["x"] + a["w"] / 2, a["y"] + a["h"])
    return out


# --- map geometry -----------------------------------------------------------------------------------

def map_geometry(places: list[dict], aspect: float = MAP_ASPECT, labels: list[dict] | None = None) -> dict:
    """Land rings (clipped to the plate), the route, the places and the big country labels, in geo.py box
    units. Labels do not widen the region: it is fitted to the places only."""
    from studio import geo
    reg = geo.fit_region([(p["lon"], p["lat"]) for p in places], aspect)
    box_h = geo.BOX_W * aspect
    rings = []
    for ring in geo._rings():
        lons, lats = [p[0] for p in ring], [p[1] for p in ring]
        if max(lons) < reg.lon0 or min(lons) > reg.lon1 or max(lats) < reg.lat0 or min(lats) > reg.lat1:
            continue
        pts, last = [], None
        for lon, lat in ring:
            x, y = geo.project(reg, lon, lat)
            if last is None or abs(x - last[0]) + abs(y - last[1]) >= 3:
                pts.append((x, y))
                last = (x, y)
        pts = geom.clip_ring(pts, 0, 0, geo.BOX_W, box_h)
        if len(pts) >= 3:
            rings.append([[round(x, 1), round(y, 1)] for x, y in pts])
    pp = [{**{k: v for k, v in p.items() if k not in ("lon", "lat")},
           "x": geo.project(reg, p["lon"], p["lat"])[0], "y": geo.project(reg, p["lon"], p["lat"])[1]} for p in places]
    lb = [{**{k: v for k, v in x.items() if k not in ("lon", "lat")},
           "x": geo.project(reg, x["lon"], x["lat"])[0], "y": geo.project(reg, x["lon"], x["lat"])[1]} for x in labels or []]
    return {"box_h": box_h, "rings": rings, "route": [[p["x"], p["y"]] for p in pp], "places": pp, "labels": lb}


# --- 6/7. Blender -----------------------------------------------------------------------------------

def render_settings(world: dict, draft: bool) -> dict:
    q = world["render"]["draft" if draft else "final"]
    return {"width": q["width"], "height": q["height"], "fps": world["render"]["fps"], "samples": q["samples"]}


def run_blender(job: dict, job_path: Path) -> float:
    """Render a job; returns seconds per frame. Raises PipelineError with Blender's last lines on failure."""
    job_path.parent.mkdir(parents=True, exist_ok=True)
    job_path.write_text(json.dumps(job), encoding="utf-8")
    t0 = time.time()
    p = subprocess.run([BLENDER, "--background", "--factory-startup", "--python", str(BUILDER), "--", str(job_path)],
                       capture_output=True, text=True)
    n = len(job["render"].get("only") or range(job["render"]["frames"]))
    if p.returncode != 0:
        tail = [ln for ln in (p.stdout + p.stderr).splitlines() if ln.strip()][-12:]
        raise PipelineError([f"Blender failed on shot '{job['shot']['id']}' (exit {p.returncode})", *tail])
    return (time.time() - t0) / max(1, n)


def punch_track(sh: dict, sp: dict, view: dict, words: list) -> list[tuple[float, float, float, float]]:
    """The shot's punch-ins as (seconds into the shot, zoom, x, y), in order."""
    track = [((anchor_ms(p["at"], view, words) / 1000) - sp["start_s"], p["zoom"], p.get("x", 0.5), p.get("y", 0.5))
             for p in sh.get("punches", [])]
    return sorted(track)


def punch_at(t: float, track: list[tuple[float, float, float, float]]) -> tuple[float, float, float]:
    """Zoom and centre at t seconds into the shot: each punch closes in over PUNCH_S from where the last one
    left the frame, then holds (a cut-like jump on the word, not a slow drift)."""
    z, x, y = 1.0, 0.5, 0.5
    for at, z2, x2, y2 in track:
        if t < at:
            break
        k = geom.smooth((t - at) / PUNCH_S)
        z, x, y = z + (z2 - z) * k, x + (x2 - x) * k, y + (y2 - y) * k
    return z, x, y


def punch(img: Image.Image, z: float, x: float, y: float) -> Image.Image:
    """The frame zoomed by z round (x, y), kept inside the picture."""
    if z <= 1.0001:
        return img
    w, h = img.size
    cw, ch = w / z, h / z
    left = min(max(0.0, x * w - cw / 2), w - cw)
    top = min(max(0.0, y * h - ch / 2), h - ch)
    return img.resize((w, h), Image.BICUBIC, box=(left, top, left + cw, top + ch))


def hud_layer(size: tuple[int, int], world: dict, hud: dict | None) -> Image.Image | None:
    """The dossier label, bottom left: a thin red line, a white upper-case heading, one small grey line."""
    if not hud:
        return None
    w, h = size
    hu, ty = world["hud"], world["type"]
    k = h / 1080
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = int(hu["margin"] * w)
    title_f = ImageFont.truetype(ty["label_font"], max(10, int(hu["title_size"] * h)))
    sub_f = ImageFont.truetype(ty["small_font"], max(8, int(hu["sub_size"] * h)))
    bottom = h - int(hu["margin"] * h)
    sub_h = int(hu["sub_size"] * h * 1.3) if hud.get("sub") else 0
    title_h = int(hu["title_size"] * h * 1.25)
    y_title = bottom - sub_h - title_h
    y_line = y_title - int(14 * k)
    # a soft shadow behind the label, so it reads on a pale print (snow, sky) as well as on the dark room
    tw = max(d.textlength(hud["title"].upper(), font=title_f), d.textlength(hud.get("sub", "").upper(), font=sub_f))
    pad = int(40 * k)
    box_w, box_h = int(x + tw + 3 * pad), int(h - y_line + 2 * pad)
    yy, xx = np.mgrid[0:box_h, 0:box_w].astype(np.float32)
    fall = np.clip(1 - np.maximum(xx / box_w - 0.55, 0) / 0.45, 0, 1) * np.clip(yy / (2 * pad), 0, 1)
    shade = Image.fromarray((fall * 255 * hu.get("shade", 0.65)).astype(np.uint8), "L")
    img.paste(Image.new("RGBA", (box_w, box_h), (0, 0, 0, 255)), (0, h - box_h), shade)
    d.rectangle([x, y_line, x + int(hu["line_w"] * k), y_line + max(1, int(hu["line_h"] * k))], fill=hu["line_color"])
    d.text((x, y_title), hud["title"].upper(), font=title_f, fill=ty["title_color"])
    if hud.get("sub"):
        d.text((x, y_title + title_h + int(2 * k)), hud["sub"].upper(), font=sub_f, fill=ty["small_color"])
    return img


def _vignette(size: tuple[int, int], amount: float) -> np.ndarray:
    w, h = size
    y, x = np.ogrid[:h, :w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    return (1 - amount * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[..., None].astype(np.float32)


def rain_layer(size: tuple[int, int], spec: dict, seed: int) -> Image.Image:
    """Falling rain as thin bright slanted streaks, new positions every frame (rain moves faster than a
    frame), drawn at two depths: long faint ones near the lens, short ones further off."""
    w, h = size
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for near in (False, True):
        n = spec["drops"] // (3 if near else 1)
        ln = spec["length"] * h * (2.2 if near else 1.0)
        a = int(255 * spec["alpha"] * (0.55 if near else 1.0))
        width = max(1, round(h / 720 * (2 if near else 1)))
        for x, y, j in zip(rng.uniform(-0.1 * w, w, n), rng.uniform(-ln, h, n), rng.uniform(0.6, 1.0, n)):
            d.line([(x, y), (x + spec["slant"] * ln * j, y + ln * j)], fill=(215, 225, 240, int(a * j)), width=width)
    return img


def grade(frame: Image.Image, world: dict, seed: int, vig: np.ndarray, hud: Image.Image | None,
          hud_alpha: float, stamp: Image.Image | None, rain: bool = False) -> Image.Image:
    """Rain (if the shot has it), contrast, vignette and film grain (seeded per frame), then the label and
    the draft stamp on top."""
    post = world["post"]
    if rain:
        frame = frame.convert("RGBA")
        frame.alpha_composite(rain_layer(frame.size, post["rain"], seed))
    a = np.asarray(frame.convert("RGB"), dtype=np.float32) / 255
    a = np.clip((a - 0.5) * post["contrast"] + 0.5, 0, 1) * vig
    g = np.random.default_rng(seed).normal(0, post["grain"] / 255, a.shape[:2])[..., None]
    out = Image.fromarray((np.clip(a + g, 0, 1) * 255).astype(np.uint8))
    for layer, alpha in ((hud, hud_alpha), (stamp, 1.0)):
        if layer is not None and alpha > 0:
            lay = layer
            if alpha < 1:
                lay = layer.copy()
                lay.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
            out.paste(lay, (0, 0), lay)
    return out


def draft_stamp(size: tuple[int, int], text: str) -> Image.Image:
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", max(10, size[1] // 48))
    tw = d.textlength(text, font=f)
    d.text((size[0] - tw - size[0] * 0.03, size[1] * 0.035), text, font=f, fill=(255, 255, 255, 110))
    return img


def hud_alpha(t_s: float, start_s: float = 0.3, fade_s: float = 0.35) -> float:
    return float(min(1.0, max(0.0, (t_s - start_s) / fade_s)))


def encode(frames_dir: Path, fps: int, dest: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(frames_dir / "%05d.png"),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(dest)], check=True)


def join(clips: list[Path], pl: dict, dest: Path) -> None:
    """Shots joined with ffmpeg xfade at each shot's start time."""
    if len(clips) == 1:
        shutil.copy(clips[0], dest)
        return
    fps = pl["fps"]
    parts, prev = [], "[0:v]"
    for i, sp in enumerate(pl["shots"][1:], start=1):
        kind = XFADE[sp["transition_in"]]
        d = pl["shots"][i - 1]["overlap_s"]
        out = f"[v{i}]" if i < len(clips) - 1 else "[vout]"
        # on the frame grid: an offset between two frames blends one frame, and a cut becomes a smear
        off = round(sp["start_s"] * fps) / fps
        parts.append(f"{prev}[{i}:v]xfade=transition={kind}:duration={d:.4f}:offset={off:.4f}{out}")
        prev = out
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for c in clips:
        cmd += ["-i", str(c)]
    cmd += ["-filter_complex", ";".join(parts), "-map", "[vout]", "-r", str(fps), "-c:v", "libx264", "-crf", "20",
            "-pix_fmt", "yuv420p", str(dest)]
    subprocess.run(cmd, check=True)


# --- 10. thumbnails ---------------------------------------------------------------------------------

def frame_score(img: Image.Image) -> float:
    """Contrast plus a bonus for the red accent: the frames that read at thumbnail size."""
    a = np.asarray(img.convert("RGB").resize((320, 180)), dtype=np.float32) / 255
    lum = a.mean(axis=2)
    red = ((a[..., 0] > 0.55) & (a[..., 1] < 0.35) & (a[..., 2] < 0.35)).mean()
    bright = (lum > 0.7).mean()
    return float(lum.std() + 2.0 * min(red, 0.08) + 0.5 * min(bright, 0.15))


def thumbnail(img: Image.Image, text: str | None, world: dict) -> Image.Image:
    """16:9, 1280x720. A hero frame already carries its title in the scene: it gets no second one."""
    out = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
    if not text:
        return out
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(world["type"]["title_font"], 104)
    x, y = 64, 720 - 64 - 120
    for dx, dy in ((4, 4), (2, 2)):
        d.text((x + dx, y + dy), text.upper(), font=f, fill=(0, 0, 0))
    d.text((x, y), text.upper(), font=f, fill=world["type"]["title_color"])
    d.rectangle([x, y - 22, x + 160, y - 14], fill=world["accent"]["color"])
    return out


def pick_thumbnails(candidates: list[tuple[str, int, Path]], n: int = 4) -> list[tuple[str, int, Path]]:
    """The n best frames: first the best frame of each shot (so the four differ), then the next best,
    never two frames of one shot closer than a second (24 frames)."""
    scored = sorted(candidates, key=lambda c: -frame_score(Image.open(c[2])))
    out: list[tuple[str, int, Path]] = []
    for c in scored:
        if c[0] not in {o[0] for o in out}:
            out.append(c)
    out = out[:n]
    for c in scored:
        if len(out) >= n:
            break
        if c in out or any(o[0] == c[0] and abs(o[1] - c[1]) < 24 for o in out):
            continue
        out.append(c)
    return out


def write_thumbnails(candidates: list[tuple[str, int, Path]], shots: dict, title: str, world: dict,
                     dest: Path) -> list[Path]:
    out = []
    for i, (sid, f, p) in enumerate(pick_thumbnails(candidates), start=1):
        text = None if shots[sid]["type"] == "hero" else title
        path = dest / f"thumb_{i}_{sid}_{f:05d}.jpg"
        thumbnail(Image.open(p), text, world).save(path, quality=92)
        out.append(path)
    return out


# --- the whole chapter ------------------------------------------------------------------------------

def model_assets(cast: list[dict]) -> dict[str, dict]:
    """3D models from Sketchfab or Poly Haven, licence checked before download (CC0 or CC BY only)."""
    from studio.sources import polyhaven, sketchfab
    fetchers = {"sketchfab": sketchfab.fetch, "polyhaven": polyhaven.fetch}
    out, problems = {}, []
    for el in cast:
        src = el["source"]
        fetch = fetchers.get(src["type"])
        if fetch is None:
            problems.append(f"cast '{el['id']}': a model comes from {' or '.join(fetchers)}, not {src['type']}")
            continue
        try:
            r = fetch(src["target"])
        except sketchfab.ModelError as e:
            problems.append(f"cast '{el['id']}': {e}")
            continue
        out[el["id"]] = {"model": True, "abs_path": r.path, "path": f"{r.source}:{r.id}", "title": r.title,
                         "author": r.author, "license": r.license, "source_url": r.source_url}
    if problems:
        raise PipelineError(problems)
    return out


def gated_rms(x: np.ndarray, win_s: float = 0.4) -> float:
    """RMS over the 0.4 s windows within 20 dB of the loudest one: the level of the talking, not the gaps."""
    w = int(win_s * audio.SR)
    k = len(x) // w
    if k == 0:
        return float(np.sqrt((x ** 2).mean())) if len(x) else 0.0
    r = np.sqrt((x[: k * w].reshape(k, w, -1) ** 2).mean(axis=(1, 2)))
    keep = r[r >= r.max() / 10]
    return float(np.sqrt((keep ** 2).mean())) if keep.size else 0.0


def film_sound_bed(pl: dict, shots: dict, recs: dict, n: int, ref_rms: float) -> np.ndarray:
    """The films' own sound: each shot with film_sound_db plays its own stretch of its film's track
    (cast_<id>.wav beside the picture) from the shot's start to its end, with 30 ms fades. Each stretch is
    first brought to the narrator's level (ref_rms, gated), so film_sound_db 0 is as loud as our voice and
    a quiet 1937 track is not lost. (n, 2) at audio.SR."""
    bed = np.zeros((n, 2), np.float32)
    fade = int(0.03 * audio.SR)
    for sp in pl["shots"]:
        sh = shots[sp["id"]]
        if "film_sound_db" not in sh:
            continue
        wav = Path(recs[sh["cast"]]["abs_path"]).with_suffix(".wav")
        if not wav.exists():
            raise PipelineError([f"shot '{sh['id']}': film_sound_db, but {sh['cast']} has no sound track "
                                 f"({wav.name}); fetch the film again, or drop film_sound_db"])
        dur = sp["end_s"] - sp["start_s"]
        if "film_sound_until" in sh:                   # the film's line ends here; the picture may run on silent
            dur = min(dur, sh["film_sound_until"] - sh["in_s"])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sh['in_s']:.3f}", "-t", f"{dur:.3f}", "-i", str(wav),
                              "-f", "f32le", "-ac", "2", "-ar", str(audio.SR), "-"], check=True, capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
        level = gated_rms(x)
        if level <= 1e-5:
            raise PipelineError([f"shot '{sh['id']}': film_sound_db, but {sh['cast']} is silent from {sh['in_s']:.2f}s"])
        x *= ref_rms / level * 10 ** (sh["film_sound_db"] / 20)
        k = min(len(x), fade)
        x[:k] *= np.linspace(0, 1, k)[:, None]
        x[len(x) - k:] *= np.linspace(1, 0, k)[:, None]
        i = int(round(sp["start_s"] * audio.SR))
        m = max(0, min(len(x), n - i))
        bed[i:i + m] += x[:m]
    return bed


def footage_cut_problems(scenes: dict, pl: dict, recs: dict) -> list[str]:
    """Every footage shot stays inside one shot of its film, unless it says through_cuts (the newsreel's own
    montage). Checked on the plan, before any frame is rendered."""
    frames = {s["id"]: s["frames"] for s in pl["shots"]}
    errs = []
    for sh in scenes["shots"]:
        if sh["type"] != "footage" or sh.get("through_cuts"):
            continue
        rec = recs[sh["cast"]]
        a, b = flat.film_span(sh, frames[sh["id"]], pl["fps"])
        clip_ms = rec.get("duration_ms", 0)
        if clip_ms and b > clip_ms / 1000:
            continue                                   # footage_problems names a shot past the end of its film
        cuts = flat.film_cuts(Path(rec["abs_path"]), a, b)
        if cuts:
            errs.append(f"footage shot '{sh['id']}' plays {sh['cast']} {a:.2f}-{b:.2f}s and crosses a cut in the film "
                        f"at {cuts[0]:.2f}s; move in_s, lower speed, or set through_cuts for the film's own montage")
    return errs


def chapter_assets(ep, ch, scenes: dict) -> dict[str, dict]:
    models = [c for c in scenes["cast"] if c["kind"] == "model"]
    pictures = [c for c in scenes["cast"] if c["kind"] != "model"]
    out = model_assets(models) if models else {}
    if not pictures:
        return out
    problems = domain.check_visual_sources(pictures, ep.domain)
    if problems:
        raise PipelineError(problems)
    policy = domain.licence_policy(ep.domain, ep.meta)
    try:
        recs = assets.fetch_cast(pictures, ep.dir, allow_share_alike=policy.allow_share_alike,
                                 allowed=policy.allowed, fmt=ep.format)
    except assets.AssetError as e:
        raise PipelineError(e.problems)
    for cid, r in recs.items():
        row = dict(vars(r))
        row["abs_path"] = str(ep.dir / r.path)
        out[cid] = row
    return out


def load_scenes(ch) -> dict:
    path = ch.dir / "scenes.json"
    if not path.exists():
        raise PipelineError([f"{ch.id}: no scenes.json (a Blender chapter plans its shots there)"])
    return json.loads(path.read_text(encoding="utf-8"))


def audit_only(slug: str) -> list[str]:
    from studio import episode
    ep = episode.load_episode(config.episode_dir(slug), draft=True)
    problems = []
    for ch in ep.chapters:
        scenes = load_scenes(ch)
        world = load_world(scenes["world"])
        problems += check_scenes(scenes, ch.view)
        try:
            recs = chapter_assets(ep, ch, scenes)
        except PipelineError as e:
            problems += e.problems
            continue
        problems += audit_scene.audit(scenes, recs, world, ch.view, ch.voice_source(),
                                      ep.data.get("publish", {}).get("synthetic"))[0]
    return problems


def build_chapter(ep, ch, draft: bool, stills_only: bool = False, log=print) -> dict:
    scenes = load_scenes(ch)
    world = load_world(scenes["world"])
    problems = check_scenes(scenes, ch.view)
    if problems:
        raise PipelineError(problems)
    out = ch.dir / "output"
    out.mkdir(parents=True, exist_ok=True)
    recs = chapter_assets(ep, ch, scenes)
    problems, manifest = audit_scene.audit(scenes, recs, world, ch.view, ch.voice_source(),
                                           ep.data.get("publish", {}).get("synthetic"))
    if problems:
        raise PipelineError(["audit_scene: " + p for p in problems])
    credits = audit_scene.write_credits(manifest, out, f"{ep.meta['title']} — {ch.title}")
    log(f"[{ch.id}] audit: {len(manifest)} credit rows, nothing without a source -> {credits.relative_to(config.ROOT_DIR)}")

    # review.md: two sources, two numbers -> the owner decides
    conflicts = audit_scene.number_conflicts(ch.view)
    review = ch.dir / "review.md"
    text = review.read_text(encoding="utf-8") if review.exists() else "# Review\n"
    text = text.split("\n## Sources disagree", 1)[0].rstrip("\n") + "\n" + "\n".join(audit_scene.conflicts_section(conflicts)) + "\n"
    review.write_text(text, encoding="utf-8")
    open_rows = audit_scene.open_conflicts(text)
    if open_rows:
        msg = f"{open_rows} number(s) where two sources disagree; decide in {review.relative_to(config.ROOT_DIR)}"
        if not draft:
            raise PipelineError([msg])
        log(f"[warn] {msg}")

    # voice and timing
    src = ch.voice_source()
    draft_voice_used = False
    if src is None:
        if not draft:
            raise PipelineError([f"{ch.id}: no voiceover file; add one, or build with --draft (local Kokoro voice)"])
        try:
            lexicon = tts_text.load_lexicon(ep.dir / "pronunciation.json")
        except tts_text.LexiconError as e:
            raise PipelineError([str(e)])
        # the episode's lexicon is checked against the whole episode (build); a chapter uses its own words
        unused = set(tts_text.unused_entries([b["narration"] for b in ch.view["blocks"]], lexicon))
        lexicon = {k: v for k, v in lexicon.items() if k not in unused}
        src = draft_voice(ch.view, ch.dir / "audio" / "voice_kokoro.wav", world["voice"], lexicon)
        draft_voice_used = True
    wav = ch.dir / "audio" / "voice.wav"
    try:
        audio.normalize_voice(src, wav)
        if scenes.get("intro_s"):
            pad_front(wav, scenes["intro_s"])
        words, coverage = align.align(ch.view, wav)
    except (audio.AudioError, align.AlignError) as e:
        raise PipelineError([f"{ch.id}: voice alignment failed: {e}"])
    voice = read_stereo(wav)
    if scenes.get("pauses"):
        voice, words = insert_pauses(voice, words, scenes["pauses"], ch.view)
    voice_ms = max(max(w.end_ms for w in words if w.end_ms >= 0), pauses_end_ms(words, scenes.get("pauses", []), ch.view))
    pl = plan(scenes, ch.view, words, voice_ms, world)
    (out / "plan.json").write_text(json.dumps(pl, indent=2), encoding="utf-8")
    problems = footage_cut_problems(scenes, pl, recs)
    if problems:
        raise PipelineError(problems)
    log(f"[{ch.id}] voice: {'Kokoro ' + world['voice']['voice'] + ' DRAFT' if draft_voice_used else src.name}, {coverage:.0%} aligned, "
        f"film {pl['duration_s']:.1f}s, {len(pl['shots'])} shots, {len(pl['hits'])} hits")

    rs = render_settings(world, draft)
    size = (rs["width"], rs["height"])
    vig = _vignette(size, world["post"]["vignette"])
    stamp = draft_stamp(size, "DRAFT · Kokoro voice" if draft_voice_used else "DRAFT") if draft else None
    by_id = {s["id"]: s for s in scenes["shots"]}
    work = config.CACHE_DIR / "blender" / ep.meta["slug"] / ch.id

    def job(sh: dict, frames: int, only: list[int] | None, dest: Path) -> dict:
        j = {"world": world, "shot": sh, "assets": {k: ({"path": v["abs_path"], "model": True} if v.get("model") else
                                                         {"path": v["abs_path"], "w": v["width"], "h": v["height"]})
                                                     for k, v in recs.items()},
             "render": {**rs, "frames": frames, "only": only, "out": str(dest)}}
        if sh["type"] == "map":
            j["map"] = map_geometry(sh["map"]["places"], labels=sh["map"].get("labels"))
        if sh["type"] == "parallax_scene":
            j["parallax"] = parallax_layers(sh, recs[sh["cast"]], world, work / "layers" / sh["id"])
        return j

    def render_shot(sh: dict, sp: dict, only: list[int] | None, dest: Path, job_path: Path) -> float:
        """Blender for the built scenes, Python for the flat ones (studio/blender/flat.py); seconds per frame."""
        if sh["type"] == "threejs":
            t0 = time.time()
            beats = [anchor_ms(a, ch.view, words) / 1000 - sp["start_s"] for a in sh.get("beats", [])]
            try:
                threejs.render(sh["scene3d"], sp["frames"], pl["fps"], size, dest, beats, sh.get("corner"), only=only)
            except threejs.ThreeError as e:
                raise PipelineError([f"shot '{sh['id']}': {e}"])
            return (time.time() - t0) / max(1, len(only) if only else sp["frames"])
        if sh["type"] not in flat.TYPES:
            return run_blender(job(sh, sp["frames"], only, dest), job_path)
        t0 = time.time()
        pic, keys, clip_ms = None, None, 0
        if sh["type"] == "footage":
            pic, clip_ms = Path(recs[sh["cast"]]["abs_path"]), recs[sh["cast"]].get("duration_ms", 0)
        if sh["type"] == "print_move":
            rec = recs[sh["cast"]]
            raw_keys = [{c: k[c] for c in ("x", "y", "w")} for k in sh["keys"]]
            bad = flat.rect_problems(raw_keys, rec["width"], rec["height"], size[0] / size[1])
            if bad:
                raise PipelineError([f"shot '{sh['id']}': {b}" for b in bad])
            keys = [(0.0, raw_keys[0])] + [(anchor_ms(k["at"], ch.view, words) / 1000 - sp["start_s"], r)
                                           for k, r in zip(sh["keys"][1:], raw_keys[1:])]
            pic = Path(rec["abs_path"])
        try:
            flat.render(sh, sp["frames"], pl["fps"], size, world, dest, picture=pic, keys=keys, only=only,
                        clip_ms=clip_ms)
        except flat.FlatError as e:
            raise PipelineError([str(e)])
        return (time.time() - t0) / max(1, len(only) if only else sp["frames"])

    # 6. stills sheet
    tiles = []
    timing = {}
    for sp in pl["shots"]:
        sh = by_id[sp["id"]]
        f = int((sp["frames"] - 1) * STILL_AT)
        d = work / "stills" / sp["id"]
        shutil.rmtree(d, ignore_errors=True)
        timing[sp["id"]] = render_shot(sh, sp, [f], d, work / f"job_still_{sp['id']}.json")
        img = grade(Image.open(d / f"{f:05d}.png"), world, f, vig, hud_layer(size, world, sh.get("hud")), 1.0, stamp,
                    rain=bool(sh.get("rain")))
        tiles.append((sp, img))
    sheet = stills_sheet(tiles, world)
    sheet_path = out / "stills_sheet.jpg"
    sheet.save(sheet_path, quality=90)
    log(f"[{ch.id}] stills: {sheet_path.relative_to(config.ROOT_DIR)} ({', '.join(f'{k} {v:.1f}s' for k, v in timing.items())})")
    if stills_only:
        return {"stills": sheet_path, "plan": pl}

    # 7. clips
    clips, spf, candidates = [], [], []
    for sp in pl["shots"]:
        sh = by_id[sp["id"]]
        raw = work / "frames" / sp["id"]
        graded = work / "graded" / sp["id"]
        for d in (raw, graded):
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
        t0 = time.time()
        spf.append(render_shot(sh, sp, None, raw, work / f"job_{sp['id']}.json"))
        hud = hud_layer(size, world, sh.get("hud"))
        track = punch_track(sh, sp, ch.view, words)
        for f in range(sp["frames"]):
            img = grade(punch(Image.open(raw / f"{f:05d}.png"), *punch_at(f / pl["fps"], track)), world, zlib.crc32(f"{sp['id']}:{f}".encode()), vig, hud,
                        hud_alpha(f / pl["fps"]), stamp, rain=bool(sh.get("rain")))
            img.save(graded / f"{f:05d}.png", compress_level=1)
            if f % 6 == 0 and f > 0.3 * sp["frames"]:
                candidates.append((sp["id"], f, raw / f"{f:05d}.png"))
        clip = work / f"{sp['id']}.mp4"
        encode(graded, pl["fps"], clip)
        clips.append(clip)
        log(f"[{ch.id}] shot {sp['id']} ({sp['type']}): {sp['frames']} frames in {time.time() - t0:.0f}s "
            f"({spf[-1]:.2f} s/frame)")
    picture = work / "picture.mp4"
    join(clips, pl, picture)

    # 9. sound
    beds = sound_gen.layers_for_film(pl["duration_s"], [{**s} for s in pl["shots"]], pl["hits"], world["sound"])
    n = int(round(pl["duration_s"] * audio.SR))
    v = np.zeros((n, 2), np.float32)
    v[: min(n, len(voice))] = voice[:n]
    if any("film_sound_db" in s for s in scenes["shots"]):
        beds["film"] = film_sound_bed(pl, by_id, recs, n, ref_rms=gated_rms(v))
    premix = mix.duck_layers(v, beds, world["sound"]["duck_db"])
    stems = work / "stems"
    for name, arr in {"voice": v, **beds}.items():
        sound_gen.write_wav(stems / f"{name}.wav", arr)
    premix_path = sound_gen.write_wav(work / "premix.wav", np.clip(premix, -1, 1))
    film = out / f"film{'_draft' if draft else ''}.mp4"
    try:
        levels = mix.finish(premix_path, picture, film, world["sound"]["target_lufs"], voiced=True)
    except audio.AudioError as e:
        raise PipelineError([f"{ch.id}: {e}"])
    log(f"[{ch.id}] sound: voice + music + ambience + hits, ducked {world['sound']['duck_db']} dB, "
        f"{levels['final']['i']} LUFS, peak {levels['final']['tp']} dBTP -> {film.relative_to(config.ROOT_DIR)}")

    # 10. thumbnails
    thumbs = out / "thumbnails"
    shutil.rmtree(thumbs, ignore_errors=True)
    thumbs.mkdir()
    title = next((s["title"] for s in scenes["shots"] if s["type"] == "hero"), ch.title)
    write_thumbnails(candidates, {s["id"]: s for s in scenes["shots"]}, title, world, thumbs)
    report = {"film": str(film.relative_to(config.ROOT_DIR)), "plan": pl, "levels": levels,
              "seconds_per_frame": round(sum(spf) / len(spf), 2), "engine": world["render"]["engine"],
              "size": size, "draft_voice": draft_voice_used, "conflicts": len(conflicts)}
    (out / "render_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def stills_sheet(tiles: list[tuple[dict, Image.Image]], world: dict) -> Image.Image:
    """Every shot on one sheet, two to a row, each with its type and its time in the film."""
    tw, th = 960, 540
    cols = 2
    rows = math.ceil(len(tiles) / cols)
    pad, cap = 16, 44
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + cap) + (rows + 1) * pad), (18, 19, 22))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(world["type"]["label_font"], 24)
    for i, (sp, img) in enumerate(tiles):
        x = pad + (i % cols) * (tw + pad)
        y = pad + (i // cols) * (th + cap + pad)
        d.text((x, y + 8), f"{i + 1}. {sp['type'].upper()} · {sp['id']} · {sp['start_s']:.1f}–{sp['end_s']:.1f} s",
               font=f, fill=(230, 232, 236))
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y + cap))
    return sheet


def build(ep, chapters, draft: bool, stills_only: bool = False, log=print) -> list[dict]:
    """All chosen chapters; with more than one, their films are joined in order."""
    try:
        lexicon = tts_text.load_lexicon(ep.dir / "pronunciation.json")
    except tts_text.LexiconError as e:
        raise PipelineError([str(e)])
    unused = tts_text.unused_entries([b["narration"] for ch in ep.chapters for b in ch.view["blocks"]], lexicon)
    if unused:
        raise PipelineError([f"pronunciation.json has words the narration never says: {', '.join(unused)}"])
    rep = repetition_problems([(ch.id, load_scenes(ch)) for ch in chapters])
    if rep:
        raise PipelineError(["repetition: " + r for r in rep])
    reports = [build_chapter(ep, ch, draft, stills_only, log) for ch in chapters]
    if stills_only:
        return reports
    out = ep.dir / "output"
    out.mkdir(exist_ok=True)
    films = [config.ROOT_DIR / r["film"] for r in reports]
    dest = out / f"final_blackfiles{'_draft' if draft else ''}.mp4"
    if len(films) == 1:
        shutil.copy(films[0], dest)
    else:
        lst = out / "_concat.txt"
        lst.write_text("".join(f"file '{f}'\n" for f in films), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(dest)], check=True)
        lst.unlink()
    log(f"[film] {dest.relative_to(config.ROOT_DIR)}")
    return reports
