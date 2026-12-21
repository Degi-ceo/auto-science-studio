"""Before any Blender render: every thing on screen has a source, a licence and a link.

    python -m studio.blender.audit_scene --episode blackfiles_pilot_cable

`audit` returns the problems (any problem stops the build: no silent fallback) and the credits manifest:
one row per external asset (archive prints, fonts, map data) and one row naming the procedural models,
which are code and have no outside source. `write_credits` turns the manifest into CREDITS.md and
credits_manifest.json next to the film.

`number_conflicts` finds claims from two different sources that say the same thing with different
numbers. They go into review.md as a decision for the owner; the pipeline never picks one.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from studio.blender import flat
from studio.script import numbers

PROCEDURAL = {
    "map": "map plate, land relief, route tube, place markers (bpy code)",
    "document": "spotlit floor, red frame mark (bpy code)",
    "hero": "plinth, title lettering (bpy code)",
    "cutaway": "stripped cross-section layers and strands (bpy code)",
    "parallax_scene": "planes in depth cut from the print, fog, lamp beam, title lettering (bpy code; the picture is the cast print)",
    "card": "standing title lettering, red rule (bpy code)",
    "print_move": "camera moves over the cast picture (Python; the picture is the cast print)",
    "telegram": "paper tape and typed letters (Python; reconstruction, the text is a sourced quote)",
    "black": "black frames",
    "footage": "archive film cut, levelled and reframed (Python; the film is the cast)",
    "profile": "side elevation of the airship in ink, gas cells, fin mark (Python; schematic, labelled SCHEMATIC)",
    "set": "black floor, grid, lights, red wire, standing title lettering (bpy code; the models are the cast)",
    "threejs": "drawn 3D schematics of the airship, maps and timelines (JavaScript on three.js; labelled SCHEMATIC)",
}
THREE = {"what": "three.js r181 (renders the threejs schematics)", "author": "three.js authors",
         "license": "MIT", "url": "https://github.com/mrdoob/three.js"}
MAP_DATA = {
    "what": "land outlines (studio/data/land-50m.json)",
    "author": "Natural Earth; TopoJSON by world-atlas (Mike Bostock)",
    "license": "Public domain (Natural Earth); ISC (world-atlas packaging)",
    "url": "https://www.naturalearthdata.com/ ; https://github.com/topojson/world-atlas",
}
RECORD_FIELDS = ("license", "source_url", "author")


def _screen_texts(shot: dict) -> list[str]:
    """Every piece of text a shot puts on screen."""
    out = []
    hud = shot.get("hud") or {}
    out += [hud.get("title", ""), hud.get("sub", "")]
    if shot["type"] in ("hero", "parallax_scene", "card", "set") and shot.get("title"):
        out.append(shot.get("title", ""))
    if shot["type"] == "card":
        out += [shot.get("kicker", ""), shot.get("sub", "")]
    if shot["type"] == "telegram":
        out.append(shot.get("text", ""))
    if shot["type"] == "map":
        out += [p["name"] for p in shot["map"]["places"]]
        out += [lb["name"] for lb in shot["map"].get("labels", [])]
    if shot["type"] == "cutaway":
        out += [ly.get("label", "") for ly in shot["layers"]]
    return [t for t in out if t]


def _backed_numbers(view: dict) -> set[str]:
    backed: set[str] = set()
    for b in view["blocks"]:
        for c in b["claims"]:
            backed |= numbers(c.get("quote", "")) | numbers(c["text"])
    return backed


def audit(scenes: dict, records: dict[str, dict], world: dict, view: dict,
          voiceover: Path | None = None, synthetic: list[dict] | None = None) -> tuple[list[str], list[dict]]:
    """Problems and the credits manifest. `records` are the fetched assets by cast id (assets._meta rows).

    With a recorded `voiceover`, its credit row comes from the episode's `publish.synthetic` entry whose `what`
    starts with "narration voice"; without one the world's draft voice is credited.
    """
    problems: list[str] = []
    manifest: list[dict] = []
    cast = {c["id"]: c for c in scenes["cast"]}
    used = set()
    for sh in scenes["shots"]:
        refs = [sh["cast"]] if sh.get("cast") else []
        refs += [m["cast"] for m in sh.get("models", [])]
        for ref in refs:
            used.add(ref)
            if ref not in cast:
                problems.append(f"shot '{sh['id']}' uses cast '{ref}', which scenes.json does not list")
    for cid in sorted(used & set(cast)):
        rec = records.get(cid)
        if not rec:
            problems.append(f"cast '{cid}' has no fetched asset (run the assets stage)")
            continue
        missing = [f for f in RECORD_FIELDS if not str(rec.get(f, "")).strip()]
        if missing:
            problems.append(f"cast '{cid}' ({rec.get('path', '?')}) has no {', '.join(missing)}")
            continue
        if not Path(rec["abs_path"]).exists():
            problems.append(f"cast '{cid}': file {rec['path']} is missing")
            continue
        what = (f"3D model '{cid}': {rec.get('title', '')} ({rec['path']})" if rec.get("model")
                else f"archive film '{cid}' ({rec['path']})" if cast[cid]["kind"] == "footage"
                else f"archive image '{cid}' ({rec['path']})")
        manifest.append({"what": what, "author": rec["author"],
                         "license": rec["license"], "url": rec["source_url"]})
    for cid in sorted(set(cast) - used):
        problems.append(f"cast '{cid}' is listed but no shot uses it (drop it, so the credits stay true)")

    ty = world["type"]
    for key in ("title_font", "label_font", "small_font"):
        if not Path(ty[key]).exists():
            problems.append(f"font {ty[key]} ({key} in worlds/{world['id']}.json) is not installed")
    manifest.append({"what": "typeface Inter", "author": "Rasmus Andersson", "license": ty["font_license"],
                     "url": ty["font_url"]})
    types = sorted({sh["type"] for sh in scenes["shots"]})
    if "telegram" in types:
        if not Path(ty.get("mono_font", "")).exists():
            problems.append(f"font {ty.get('mono_font')} (mono_font in worlds/{world['id']}.json) is not installed")
        manifest.append({"what": "typeface GNU FreeMono (telegraph tape)", "author": "GNU FreeFont",
                         "license": ty.get("mono_license", ""), "url": ty.get("mono_url", "")})
    if "map" in types or any(sh.get("scene3d", "").startswith(("atlantic", "route", "p_atl", "t_atl")) for sh in scenes["shots"]):
        manifest.append(dict(MAP_DATA))
    if "threejs" in types:
        manifest.append(dict(THREE))
    code = [f for f, used in (("studio/blender/scene_builder.py", any(t not in flat.TYPES and t != "threejs" for t in types)),
                              ("studio/threejs/scenes3.js", "threejs" in types),
                              ("studio/threejs/scenes4.js and presenter.js",
                               any(sh.get("scene3d", "").startswith("p_") for sh in scenes["shots"])),
                              ("studio/threejs/toon.js and scenes5.js",
                               any(sh.get("scene3d", "").startswith("t_") for sh in scenes["shots"])),
                              ("studio/blender/flat.py", any(t in flat.TYPES for t in types))) if used]
    manifest.append({"what": "made by project code: " + "; ".join(PROCEDURAL[t] for t in types),
                     "author": "procedural, " + " and ".join(code), "license": "project code",
                     "url": "(no external asset)"})
    if voiceover is not None:
        rows = [r for r in (synthetic or []) if r.get("what", "").startswith("narration voice")]
        if not rows:
            problems.append(f"the chapter has {voiceover.name} but episode.json publish.synthetic has no "
                            "'narration voice ...' entry naming who made it")
        for r in rows:
            manifest.append({"what": f"{r['what']} ({voiceover.name})", "author": r.get("tool", ""),
                             "license": "synthetic voice, generated for this episode", "url": "(no external asset)"})
    elif world.get("voice", {}).get("engine") == "kokoro":
        manifest.append({"what": f"draft voice {world['voice']['voice']} (only when the chapter has no voiceover file)",
                         "author": "Kokoro-82M (hexgrad); ONNX runtime by thewh1teagle", "license": "Apache-2.0",
                         "url": "https://huggingface.co/hexgrad/Kokoro-82M ; https://github.com/thewh1teagle/kokoro-onnx"})
    manifest.append({"what": "music, ambience and hits", "author": "procedural, studio/sound_gen.py",
                     "license": "project code", "url": "(no external asset)"})

    backed = _backed_numbers(view)
    for sh in scenes["shots"]:
        for txt in _screen_texts(sh):
            loose = sorted(numbers(txt) - backed)
            if loose:
                problems.append(f"shot '{sh['id']}' shows {', '.join(loose)} ('{txt}') but no claim in the "
                                "script carries that number")
    return problems, manifest


def write_credits(manifest: list[dict], out_dir: Path, title: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "credits_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                                   encoding="utf-8")
    lines = [f"# Credits — {title}", "", "| What | Author | Licence | Link |", "|---|---|---|---|"]
    lines += [f"| {m['what']} | {m['author']} | {m['license']} | {m['url']} |" for m in manifest]
    path = out_dir / "CREDITS.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


# --- two sources, two numbers -----------------------------------------------------------------------

STOP = set("a an the of in on at to for and or but is was were be been by with from as that this it its "
           "their there than then into after before about over under some".split())


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 2}


def number_conflicts(view: dict, min_overlap: float = 0.6) -> list[dict]:
    """Pairs of claims from different sources about the same thing (most of their words shared) whose
    numbers differ. Each item: {"a": claim, "b": claim, "numbers_a", "numbers_b"}."""
    claims = [(b["id"], c) for b in view["blocks"] for c in b["claims"]]
    out = []
    for i, (bi, a) in enumerate(claims):
        na = numbers(a.get("quote", "")) | numbers(a["text"])
        if not na:
            continue
        wa = _words(a["text"])
        for bj, b in claims[i + 1:]:
            if b["source_id"] == a["source_id"]:
                continue
            nb = numbers(b.get("quote", "")) | numbers(b["text"])
            if not nb or na == nb:
                continue
            wb = _words(b["text"])
            if not wa or not wb or len(wa & wb) / min(len(wa), len(wb)) < min_overlap:
                continue
            out.append({"a": {**a, "block": bi}, "b": {**b, "block": bj},
                        "numbers_a": sorted(na), "numbers_b": sorted(nb)})
    return out


DECIDE = "DECIDE"


def conflicts_section(conflicts: list[dict]) -> list[str]:
    """Markdown for review.md. Each row waits for the owner's choice; the build gate counts open rows."""
    lines = ["", "## Sources disagree (decide, do not guess)", ""]
    if not conflicts:
        return lines + ["- none"]
    lines += ["| Block | Source A says | Source B says | Decision |", "|---|---|---|---|"]
    for c in conflicts:
        a, b = c["a"], c["b"]
        lines.append(f"| {a['block']}/{b['block']} | {a['source_id']}: {a['text']} ({', '.join(c['numbers_a'])}) "
                     f"| {b['source_id']}: {b['text']} ({', '.join(c['numbers_b'])}) | {DECIDE} |")
    return lines


def open_conflicts(review_md: str) -> int:
    """Rows of the 'Sources disagree' table still marked DECIDE."""
    if "## Sources disagree" not in review_md:
        return 0
    part = review_md.split("## Sources disagree", 1)[1]
    return sum(1 for line in part.splitlines() if line.startswith("|") and line.rstrip().endswith(f"| {DECIDE} |"))


def main() -> None:
    from studio.blender import pipeline
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True)
    args = ap.parse_args()
    problems = pipeline.audit_only(args.episode)
    if problems:
        print("[audit_scene] problems:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("[audit_scene] every asset has a source and a licence")


if __name__ == "__main__":
    main()
