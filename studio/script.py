"""Load and validate script.json (PLAN.md 4.1).

`check_script` returns (errors, warnings). Nothing here touches the network.
"""
import json
import re
from pathlib import Path

from jsonschema import Draft7Validator

from studio import config

TODO = "TODO"
_NUM_RX = re.compile(r"\d[\d,]*(?:\.\d+)?")
_WORD_RX = re.compile(r"\S+")


class ScriptError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def numbers(text: str) -> set[str]:
    """Numbers in a text, normalised: '6,000' -> '6000', '3.20' -> '3.2'."""
    out = set()
    for m in _NUM_RX.findall(text or ""):
        n = m.replace(",", "").rstrip(".")
        if "." in n:
            n = n.rstrip("0").rstrip(".")
        out.add(n)
    return out


def word_count(text: str) -> int:
    return len([w for w in _WORD_RX.findall(text) if re.search(r"\w", w)])


def _fmt_number(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else str(v).rstrip("0").rstrip(".")


def is_video(target: str) -> bool:
    return target.lower().endswith(config.VIDEO_EXTENSIONS)


def scene_names() -> set[str]:
    """Scenes registered in remotion/src/scenes/index.ts (keys of the `scenes` map)."""
    if not config.SCENES_INDEX.exists():
        return set()
    body = config.SCENES_INDEX.read_text(encoding="utf-8").split("export const scenes", 1)[-1]
    return set(re.findall(r"^\s*([a-z][a-z0-9_]*)\s*:", body, flags=re.M))


def scene_spec(name: str) -> dict | None:
    """The parameter schema of a scene (schemas/scenes/<name>.json), or None if it takes none."""
    path = config.SCENE_SCHEMAS_DIR / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def check_script(data: dict, draft: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    schema = json.loads(config.SCHEMA_PATH.read_text(encoding="utf-8"))
    for e in sorted(Draft7Validator(schema).iter_errors(data), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path) or "(root)"
        errors.append(f"schema: {where}: {e.message}")
    if errors:
        return errors, warnings  # the rules below assume a well-formed document

    source_ids = {s["id"] for s in data["sources"]}
    if len(source_ids) != len(data["sources"]):
        errors.append("sources: duplicate source id")
    pmcids = {s.get("pmcid") for s in data["sources"] if s.get("pmcid")}
    blocks = data["blocks"]

    # 1. ids unique and increasing from 1
    ids = [b["id"] for b in blocks]
    if ids != list(range(1, len(blocks) + 1)):
        errors.append(f"blocks: ids must be 1..{len(blocks)} in order, got {ids}")

    sfx_total = 0
    jobs: list[str | None] = []
    punches = 0
    for b in blocks:
        tag = f"block {b['id']}"
        shots = block_shots(b)
        narration_l = b["narration"].lower()

        # 2/3. claims and their sources
        if not b["claims"] and "no_claim_reason" not in b:
            errors.append(f"{tag}: no claims; add claims or no_claim_reason")
        if b["claims"] and "no_claim_reason" in b:
            errors.append(f"{tag}: has both claims and no_claim_reason")
        for c in b["claims"]:
            if c["source_id"] not in source_ids:
                errors.append(f"{tag}: claim source_id '{c['source_id']}' is not in sources")
            if c["quote"].strip() == TODO:
                (warnings if draft else errors).append(f"{tag}: claim quote is TODO: {c['text'][:60]}")

        # 4. cue anchors are literal substrings of the narration
        cues = b.get("cues", [])
        for cue in cues:
            if cue["anchor"].lower() not in narration_l:
                errors.append(f"{tag}: cue anchor '{cue['anchor']}' is not in the narration")
            if cue["action"] == "sfx":
                sfx_total += 1
                if "name" not in cue:
                    errors.append(f"{tag}: sfx cue needs 'name'")
            if cue["action"] == "annotate" and not {"shape", "x", "y"} <= cue.keys():
                errors.append(f"{tag}: annotate cue needs shape, x and y")
            if cue["action"] == "stamp":
                x0, x1, y0, y1 = config.STAMP_ZONE
                if not {"label", "x", "y"} <= cue.keys() or not 1 <= len(cue.get("label", "")) <= config.STAMP_MAX_CHARS:
                    errors.append(f"{tag}: stamp cue needs x, y and a label of 1-{config.STAMP_MAX_CHARS} characters")
                elif not (x0 <= cue["x"] <= x1 and y0 <= cue["y"] <= y1):
                    errors.append(f"{tag}: stamp cue centre must be inside x {x0}-{x1}, y {y0}-{y1} "
                                  "(clear of the app's buttons and of the captions)")
            if cue["action"] == "show_text" and not b.get("on_screen_text"):
                errors.append(f"{tag}: show_text cue but on_screen_text is empty")

        # 5. on-screen text length
        ost = b.get("on_screen_text")
        if ost and word_count(ost) > config.MAX_ON_SCREEN_WORDS:
            errors.append(f"{tag}: on_screen_text has more than {config.MAX_ON_SCREEN_WORDS} words")

        # 8. numbers shown on screen are backed by a claim of this block
        backed = set()
        for c in b["claims"]:
            backed |= numbers(c["quote"]) | numbers(c["text"])
        shown = numbers(ost or "")
        for _, v in shots:
            chart = v.get("chart")
            if chart:
                shown |= {_fmt_number(p["value"]) for p in chart["points"]}
                for p in chart["points"]:
                    shown |= numbers(p.get("display", ""))
                if chart["source_id"] not in source_ids:
                    errors.append(f"{tag}: chart source_id '{chart['source_id']}' is not in sources")
        missing = sorted(shown - backed)
        if missing:
            errors.append(f"{tag}: numbers shown on screen without a claim: {', '.join(missing)}")

        # shots: anchors in the narration, in spoken order
        last = -1
        for n, (anchor, _) in enumerate(shots[1:], start=2):
            pos = narration_l.find(anchor.lower(), last + 1)
            if pos < 0:
                errors.append(f"{tag}: shot {n} anchor '{anchor}' is not in the narration after the previous shot")
            else:
                last = pos

        for n, (_, v) in enumerate(shots, start=1):
            stag = tag if len(shots) == 1 else f"{tag} shot {n}"
            errors += _check_visual(stag, v, b, source_ids, pmcids, ost)
            errors += _check_plan(stag, v, first=(b["id"] == 1 and n == 1), cut=(n > 1))
            jobs.append(v.get("job"))
            punches += v.get("motion") == "punch"

    # 8. the plan: mood is rare, the punch-in is the one surprise
    moods = jobs.count("mood")
    if moods > max(1, len(jobs) // 6):
        errors.append(f"script: {moods} of {len(jobs)} shots are only mood; at most one in six")
    if punches > config.MAX_PUNCH:
        errors.append(f"script: {punches} punch-ins; the hard punch-in marks the one surprise (limit {config.MAX_PUNCH})")

    # 7. sfx budget
    if sfx_total > config.MAX_SFX:
        errors.append(f"script: {sfx_total} sfx cues, the limit is {config.MAX_SFX}")

    # 6. length
    if data["meta"]["format"] == "short":
        total = sum(word_count(b["narration"]) for b in blocks)
        lo, hi = config.SHORT_WORDS
        if not lo <= total <= hi:
            errors.append(f"script: {total} words of narration, a short needs {lo}-{hi}")
        lo, hi = config.SHORT_BLOCKS
        if not lo <= len(blocks) <= hi:
            errors.append(f"script: {len(blocks)} blocks, a short needs {lo}-{hi}")

    # Editing rules (PLAN.md M6)
    if blocks and blocks[0]["visual"]["type"] not in config.FIRST_BLOCK_TYPES:
        errors.append("block 1: the opening must show a real object (photo, cutout, figure or manual file)")
    if not any(c["action"] == "annotate" for b in blocks for c in b.get("cues", [])):
        warnings.append("script: no annotate cue anywhere; add at least one hand-drawn annotation")

    return errors, warnings


def block_shots(block: dict) -> list[tuple[str | None, dict]]:
    """The block's shots as (anchor, visual): the first visual has no anchor, later shots cut in on theirs."""
    return [(None, block["visual"]), *((s["anchor"], s) for s in block.get("shots", []))]


def _check_plan(tag: str, v: dict, first: bool, cut: bool) -> list[str]:
    """Every shot is planned: it has a job, a reason for its cut, and motion only with a meaning (PLAN.md 4.1c)."""
    errors: list[str] = []
    if "job" not in v:
        errors.append(f"{tag}: no job; say what the picture does (identify, prove, consequence, question, mood)")
    elif v["job"] == "mood" and first:
        errors.append(f"{tag}: the first shot is the hook; it cannot be mood only")
    if cut and "why" not in v:
        errors.append(f"{tag}: no 'why' for the cut; say what the viewer now wants to see")
    motion = v.get("motion", "static")
    if motion in ("push_in", "pull_out") and "focus" not in v:
        errors.append(f"{tag}: {motion} needs a focus: the detail it moves to or away from")
    return errors


def _check_visual(tag: str, v: dict, b: dict, source_ids: set, pmcids: set, ost: str | None) -> list[str]:
    errors: list[str] = []
    vt = v["type"]
    narration_l = b["narration"].lower()
    chart = v.get("chart")
    # 9 and per-type requirements
    target = v.get("target", "")
    if vt != "scene" and "params" in v:
        errors.append(f"{tag}: params are only for scene visuals")
    if vt in ("commons_photo", "cutout"):
        if not target.startswith("File:"):
            errors.append(f"{tag}: {vt} target must be an exact Commons title starting with 'File:'")
    elif vt == "paper_figure":
        m = re.fullmatch(r"(PMC\d+)/([^/]+)", target)
        if not m:
            errors.append(f"{tag}: paper_figure target must be 'PMC123/filename.jpg'")
        elif m.group(1) not in pmcids:
            errors.append(f"{tag}: paper_figure {m.group(1)} has no matching entry in sources")
    elif vt == "paper_video":
        m = re.fullmatch(r"(PMC\d+)/([^/]+)", target)
        if not m or not is_video(target):
            errors.append(f"{tag}: paper_video target must be 'PMC123/filename' with a video extension")
        elif m.group(1) not in pmcids:
            errors.append(f"{tag}: paper_video {m.group(1)} has no matching entry in sources")
    elif vt == "scene":
        known = scene_names()
        if target not in known:
            errors.append(f"{tag}: scene '{target}' is not registered in remotion/src/scenes/index.ts "
                          f"(known: {', '.join(sorted(known)) or 'none'})")
        if not b["claims"]:
            errors.append(f"{tag}: a scene is a drawn explanation and needs at least one claim")
        spec = scene_spec(target) if target in known else None
        params = v.get("params")
        if spec is None and params is not None:
            errors.append(f"{tag}: scene '{target}' takes no params")
        elif spec is not None and params is None:
            errors.append(f"{tag}: scene '{target}' needs visual.params (schemas/scenes/{target}.json)")
        elif spec is not None:
            for e in sorted(Draft7Validator(spec).iter_errors(params), key=lambda e: list(e.path)):
                where = "/".join(str(p) for p in e.path) or "(root)"
                errors.append(f"{tag}: scene params: {where}: {e.message}")
            for key in ("highlight", "strike"):
                limit = params.get("total") if key == "highlight" else len(params.get("lines", []))
                if isinstance(params.get(key), int) and isinstance(limit, int) and params[key] >= limit:
                    errors.append(f"{tag}: scene params: {key} must be below {limit}")
    elif vt == "quote_card":
        if target not in source_ids:
            errors.append(f"{tag}: quote_card target must be a source id")
        q = v.get("quote")
        if not q:
            errors.append(f"{tag}: quote_card needs visual.quote")
        else:
            if len(q) > config.MAX_QUOTE_CARD_CHARS:
                errors.append(f"{tag}: quote_card quote is longer than {config.MAX_QUOTE_CARD_CHARS} characters")
            own = [c["quote"] for c in b["claims"] if c["source_id"] == target]
            if not any(_squash(q) in _squash(c) for c in own):
                errors.append(f"{tag}: quote_card quote must be part of a claim quote from '{target}'")
            hl = v.get("highlight")
            if hl and hl.lower() not in q.lower():
                errors.append(f"{tag}: quote_card highlight is not part of the quote")
    elif vt == "chart":
        if not chart:
            errors.append(f"{tag}: chart visual needs visual.chart")
    elif vt == "title_card":
        if not ost:
            errors.append(f"{tag}: title_card needs on_screen_text")
    elif vt == "manual":
        if not target or not v.get("credit") or not v.get("license"):
            errors.append(f"{tag}: manual visual needs target, credit and license")

    # video segments
    segs = v.get("segments")
    video = vt == "paper_video" or (vt == "manual" and is_video(target))
    if segs and not video:
        errors.append(f"{tag}: segments are only for video visuals")
    if video and not segs:
        errors.append(f"{tag}: a video needs visual.segments (which seconds of the file to show)")
    for i, seg in enumerate(segs or []):
        if seg["end"] <= seg["start"]:
            errors.append(f"{tag}: segment {i + 1} ends before it starts")
        if i == 0 and "anchor" in seg:
            errors.append(f"{tag}: the first segment starts with the block and takes no anchor")
        if i > 0 and "anchor" not in seg:
            errors.append(f"{tag}: segment {i + 1} needs an anchor (the words it cuts in on)")
        if "anchor" in seg and seg["anchor"].lower() not in narration_l:
            errors.append(f"{tag}: segment anchor '{seg['anchor']}' is not in the narration")
    return errors


def _squash(s: str) -> str:
    s = s.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def load_script(path: Path, draft: bool = False) -> tuple[dict, list[str]]:
    """Read and validate. Raises ScriptError listing every problem at once."""
    if not path.exists():
        raise FileNotFoundError(f"Missing script: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ScriptError([f"{path.name}: invalid JSON: {e}"]) from e
    errors, warnings = check_script(data, draft=draft)
    if errors:
        raise ScriptError(errors)
    return data, warnings
