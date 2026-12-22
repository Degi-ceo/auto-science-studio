"""Auto-Science Studio: build one episode, chapter by chapter, and join the chapters into the film.

    python build_video.py --episode axolotl --draft
    python build_video.py --episode axolotl --stage validate
    python build_video.py --episode axolotl --draft --chapter ch02_metamorphosis
    python build_video.py --episode axolotl --draft --stills 0,3.5,40      (times in the film)
    python build_video.py --episode axolotl --draft --chapter ch02_metamorphosis --stills 2.5   (in the chapter)

A chapter whose inputs have not changed since its last render (episode.input_hash) is not rendered again;
the film is joined from the chapters' renders (studio/assemble.py).

An episode with `meta.renderer: "blender"` (world blackfiles) is built by studio/blender/pipeline.py after
the validate stage: there `--stills <anything>` renders only the stills sheet of every shot.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
from pathlib import Path

from studio import (align, animatic, assemble, assets, audio, cast_pool, config, credits, domain, episode,
                    library, lint, mix, reaction, shotplan, storyboard, verify)

ANIMATIC_WORKERS = 4  # Remotion stills rendered at once
STAGES = ["validate", "assets", "align", "timeline", "render"]


def fail(title: str, items: list[str]) -> None:
    print(f"\n[ERROR] {title}")
    for it in items:
        print(f"  - {it}")
    sys.exit(1)


def warn(items: list[str]) -> None:
    for it in items:
        print(f"[warn] {it}")


def remotion(args: list[str]) -> None:
    cmd = ["npx", "remotion", *args, f"--browser-executable={config.BROWSER}", "--log=error"]
    if subprocess.run(cmd, cwd=config.REMOTION_DIR).returncode != 0:
        fail("Remotion failed", [" ".join(cmd)])


def rel(p: Path) -> str:
    return str(p.relative_to(config.ROOT_DIR))


def chapter_paths(ch: episode.Chapter, fmt: str, default_fmt: str, draft: bool) -> dict[str, Path]:
    """Where a chapter's build goes. Another format than the episode's never replaces its timeline.json."""
    out = ch.dir / "output"
    other = fmt != default_fmt
    return {"timeline": out / f"timeline_{fmt}.json" if other else ch.dir / "timeline.json",
            "props": out / (f"props_{fmt}.json" if other else "props.json"),
            "stills": out / (f"stills_{fmt}" if other else "stills"),
            "video": out / f"chapter_{fmt}{'_draft' if draft else ''}.mp4"}


def same_cast_sources(boards: dict[str, dict]) -> list[str]:
    """Chapters share assets/cast_<id>.*: an id used in two chapters must name the same file."""
    seen: dict[str, tuple[str, dict]] = {}
    errors = []
    for cid, board in boards.items():
        for el in board["cast"]:
            if "source" not in el:
                continue
            if el["id"] in seen and seen[el["id"]][1] != el["source"]:
                errors.append(f"cast '{el['id']}' has a different source in {seen[el['id']][0]} and {cid}; "
                              "give one of them another id")
            seen.setdefault(el["id"], (cid, el["source"]))
    return errors


def blender_build(ep: episode.Episode, chosen: list, args) -> None:
    from studio.blender import pipeline
    if args.stage in ("validate",):
        return
    if args.format and args.format != ep.format or args.animatic:
        fail("not for a Blender episode", ["--format and --animatic are Remotion options"])
    try:
        pipeline.build(ep, chosen, draft=args.draft, stills_only=bool(args.stills))
    except pipeline.PipelineError as e:
        fail("the Blender build stopped", e.problems)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True, help="folder name under episodes/")
    ap.add_argument("--chapter", action="append",
                    help="build only this chapter (repeatable); the film is joined from the others' last renders")
    ap.add_argument("--draft", action="store_true", help="skip the review gate; output is watermarked")
    ap.add_argument("--stage", choices=STAGES, default="render", help="stop after this stage")
    ap.add_argument("--stills", help="comma-separated times in seconds (in the film, or in the chapter with "
                                     "--chapter); render PNG frames instead of video")
    ap.add_argument("--animatic", action="store_true",
                    help="one frame per beat with the plan under it, instead of a video")
    ap.add_argument("--format", choices=sorted(config.FORMATS),
                    help="frame format to compile for (default: the episode's); another format writes "
                         "output/timeline_<format>.json in each chapter and keeps timeline.json")
    ap.add_argument("--force", action="store_true", help="render chapters even when their inputs are unchanged")
    ap.add_argument("--offline", action="store_true", help="do not contact sources when verifying quotes")
    args = ap.parse_args()

    ep_dir = config.episode_dir(args.episode)
    print(f"=== {args.episode} | {'DRAFT' if args.draft else 'FINAL'} ===")

    # validate ---------------------------------------------------------------
    try:
        ep = episode.load_episode(ep_dir, draft=args.draft)
    except episode.EpisodeError as e:
        fail("the episode is not valid", e.errors)
    warn(ep.warnings)
    fmt = args.format or ep.format
    try:
        chosen = [ep.chapter(c) for c in args.chapter] if args.chapter else ep.chapters
    except episode.EpisodeError as e:
        fail("unknown chapter", e.errors)
    gate: list[str] = []
    for ch in chosen:
        lint_problems = lint.lint_blocks(ch.view)
        rows, problems = verify.verify_script(ch.view, ep.domain, offline=args.offline, ep_dir=ep_dir,
                                              review=ch.dir / "review.md")
        review = verify.write_review(rows, lint_problems, problems, ch.dir, ep.sources())
        unverified = sum(r["check"] == verify.NEEDS_HUMAN for r in rows)
        print(f"[validate] {ch.id}: {len(ch.view['blocks'])} blocks, {len(rows)} claims, "
              f"{len(rows) - unverified} {verify.AUTO_OK}, {unverified} {verify.NEEDS_HUMAN} -> {rel(review)}")
        gate += [f"{ch.id}: {p}" for p in lint_problems + problems]
        if not args.draft:
            gate += [f"{ch.id}: {p}" for p in verify.rows_not_ok(review)]
    gate += lint.lint_voice(ep.all_blocks())
    for w in lint.voice_warnings(ep.all_blocks()):
        print(f"[warn] {w}")
    print(f"[validate] domain {ep.domain['id']} ({ep.domain['verification']['mode']}), "
          f"{len(ep.chapters)} chapters, format {fmt}")
    if args.draft:
        warn(gate)
    else:
        if ep.domain["verification"]["require_human_review_for_release"] and not ep.meta["reviewed"]:
            gate.append("meta.reviewed is false: read each chapter's review.md, then set it to true yourself")
        if gate:
            fail("the episode does not pass the review gate (use --draft for a preview)", gate)
    if ep.meta.get("renderer") == "blender":   # 3D shots from scenes.json, not Remotion (studio/blender)
        blender_build(ep, chosen, args)
        return
    boards: dict[str, dict] = {}
    worlds: dict[str, dict] = {}
    problems = []
    for ch in ep.chapters:
        try:
            boards[ch.id], worlds[ch.id] = storyboard.load_storyboard(ch.dir / "storyboard.json", ch.view)
        except FileNotFoundError:
            problems.append(f"{ch.id}: no storyboard.json (it plans what is on screen, PLAN.md 4.4)")
        except storyboard.StoryboardError as e:
            problems += [f"{ch.id}: {x}" for x in e.errors]
    problems += same_cast_sources(boards)
    problems += storyboard.asset_repeats(boards)
    for cid, b in boards.items():   # pictures only from the domain's providers; stock only where allowed
        problems += [f"{cid}: {x}" for x in domain.check_visual_sources(b["cast"], ep.domain)]
        problems += [f"{cid}: {x}" for x in assets.required_keys(b["cast"])]
    if problems:
        fail("a storyboard breaks the plan rules", problems)
    for ch in chosen:   # someone the story keeps naming and never shows (a warning: not everyone has a portrait)
        for w in cast_pool.unshown(ch.view["blocks"], boards[ch.id], cast_pool.named_people(ch)):
            print(f"[warn] {ch.id}: {w}")
    for ch in chosen:
        b = boards[ch.id]
        print(f"[validate] {ch.id} storyboard: {len(b['beats'])} beats, {len(b['cast'])} elements, "
              f"world {worlds[ch.id]['id']}")
    if args.stage == "validate":
        return

    # assets (shared by every chapter) ----------------------------------------
    cast_all: dict[str, dict] = {}
    for b in boards.values():
        for el in b["cast"]:
            cast_all.setdefault(el["id"], el)
    policy = domain.licence_policy(ep.domain, ep.meta)
    try:
        records = assets.fetch_cast(list(cast_all.values()), ep_dir, allow_share_alike=policy.allow_share_alike,
                                    allowed=policy.allowed, fmt=fmt)
    except assets.AssetError as e:
        fail("missing assets", e.problems)
    credits.write_credits(records, ep_dir)
    whole = {"meta": ep.meta, "sources": ep.sources(), "blocks": ep.all_blocks()}
    credits.write_description(whole, records, ep_dir)
    print(f"[assets] {len(records)} files, credits.json and output/description.txt written")
    if args.stage == "assets":
        return

    # each chapter: align, timeline, render --------------------------------------
    code = episode.code_hash()
    timelines: dict[str, dict] = {}
    sfx_needs: dict[str, list[str]] = {}   # library event -> chapters that had no sound for it
    for ch in chosen:
        paths = chapter_paths(ch, fmt, ep.format, args.draft)
        board = boards[ch.id]
        recs = {k: r for k, r in records.items() if any(el["id"] == k for el in board["cast"])}
        h = episode.input_hash(ep, ch, storyboard.WORLDS_DIR / f"{board['world']['id']}.json",
                               [ep_dir / r.path for r in recs.values()], fmt, args.draft, code)
        hash_file = paths["video"].with_suffix(".hash")
        wants_frames = args.stills or args.animatic
        if (args.stage == "render" and not wants_frames and not args.force and paths["video"].exists()
                and paths["video"].with_suffix(".wav").exists() and paths["timeline"].exists()
                and hash_file.exists() and hash_file.read_text() == h):
            timelines[ch.id] = json.loads(paths["timeline"].read_text(encoding="utf-8"))
            print(f"[{ch.id}] unchanged since its last render: kept {rel(paths['video'])}")
            continue

        voice = ch.voice_source()
        if voice:
            wav = ch.dir / "audio" / "voice.wav"
            try:
                cuts = audio.normalize_voice(voice, wav, tighten=config.FORMATS[fmt]["tighten_pauses"])
                words, coverage = align.align(ch.view, wav)
            except (audio.AudioError, align.AlignError) as e:
                fail(f"{ch.id}: voice alignment failed", [str(e)])
            if cuts:
                saved = sum(b - a for a, b in cuts)
                print(f"[{ch.id}] pauses: {len(cuts)} tightened to {config.PAUSE_TO_MS} ms, {saved / 1000:.1f}s shorter")
            duration = max(audio.duration_ms(wav), words[-1].end_ms + 300)
            print(f"[{ch.id}] align: {coverage:.0%} of words matched, {duration / 1000:.1f}s")
        else:
            if not args.draft:
                fail("no voice recording", [f"add voiceover.wav or .mp3 to {rel(ch.dir)}/, or use --draft"])
            words = align.script_words(ch.view)
            duration = align.estimate_words(words)
            print(f"[{ch.id}] align: no voiceover file, estimated timing, {duration / 1000:.1f}s, silent")
        if args.stage == "align":
            continue

        try:
            tl, tl_warnings = storyboard.compile_timeline(
                board, worlds[ch.id], ch.view, words, recs, duration,
                str((ch.dir / "audio" / "voice.wav").relative_to(ep_dir)) if voice else None, args.draft, fmt)
        except storyboard.StoryboardError as e:
            fail(f"{ch.id}: the storyboard does not fit the recorded timing", e.errors)
        # does the picture answer the voice? (studio/reaction.py; measured on recorded or estimated timing)
        react = reaction.measure(tl, words, cast_pool.named_people(ch))
        (ch.dir / "output").mkdir(parents=True, exist_ok=True)
        (ch.dir / "output" / "reaction.json").write_text(json.dumps(react, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{ch.id}] reaction: {react['rate']:.0%} of key words answered, {react['events_per_10s']} changes / 10 s, "
              f"longest gap {react['max_gap_s']:.1f}s")
        if reaction.problems(react):
            fail(f"{ch.id}: the picture does not follow the voice", reaction.problems(react))
        for event in library.add_event_sfx(tl, ep_dir, f"{ep.meta['slug']}/{ch.id}"):
            sfx_needs.setdefault(event, []).append(ch.id)
        tl["input_hash"] = h
        if tl["world"].get("slate"):   # case-file metadata in the corner: the chapter's number and title
            tl["slate"] = f"{ep.chapters.index(ch) + 1:02d} · {ch.title}"
        storyboard.prepare_audio(tl, ep_dir)
        plan = shotplan.write(tl, words, f"{ep.meta['title']} — {ch.title}", ch.dir / "output")
        print(f"[{ch.id}] shot plan: {rel(plan)}")
        warn(tl_warnings)
        paths["timeline"].parent.mkdir(parents=True, exist_ok=True)
        paths["timeline"].write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
        paths["props"].write_text(json.dumps({"timeline": tl}), encoding="utf-8")
        timelines[ch.id] = tl
        print(f"[{ch.id}] timeline: {rel(paths['timeline'])}")
        if args.stage == "timeline" or wants_frames:
            continue

        common = [f"--props={paths['props']}", f"--public-dir={ep_dir}"]
        silent = paths["video"].with_suffix(".silent.mp4")
        remotion(["render", "src/index.ts", "Stage", str(silent), "--muted", *common])
        try:
            mix.chapter_sound(tl, ep_dir, silent, paths["video"])
        except audio.AudioError as e:
            fail(f"{ch.id}: chapter sound failed", [str(e)])
        silent.unlink()
        hash_file.write_text(h)
        print(f"[{ch.id}] render: {rel(paths['video'])}")
    if ep.music_needs or sfx_needs:   # the build goes on without them; the owner fills the library
        needs = ep_dir / "output" / "library_needs.md"
        needs.parent.mkdir(parents=True, exist_ok=True)
        needs.write_text(library.needs_report(ep.music_needs, sfx_needs), encoding="utf-8")
        print(f"[audio] sound library: {len(ep.music_needs)} mood folders and {len(sfx_needs)} effect folders "
              f"empty -> {rel(needs)}")
    if args.stage in ("align", "timeline"):
        return

    # frames for checking ------------------------------------------------------
    if args.animatic:
        for ch in chosen:
            tl, paths = timelines[ch.id], chapter_paths(ch, fmt, ep.format, args.draft)
            frames_dir = ch.dir / "output" / "animatic"
            frames_dir.mkdir(parents=True, exist_ok=True)
            common = [f"--props={paths['props']}", f"--public-dir={ep_dir}"]

            def frame(job: tuple[int, int]) -> Path:
                n, ms = job
                out = frames_dir / f"beat{n:02d}.png"
                remotion(["still", "src/index.ts", "Stage", str(out), f"--frame={round(ms / 1000 * config.FPS)}",
                          "--scale=0.5", *common])
                return out

            with ThreadPoolExecutor(ANIMATIC_WORKERS) as pool:
                stills = list(pool.map(frame, enumerate(animatic.frame_times(tl), start=1)))
            words = align.script_words(ch.view)
            for p in animatic.sheets(stills, tl, boards[ch.id], words, ch.dir / "output"):
                print(f"[animatic] {rel(p)}")
        return
    if args.stills:
        # without --chapter the times are in the film: find the chapter each one falls in
        starts, t = {}, 0.0
        for i, ch in enumerate(chosen):
            if i and not args.chapter:
                t -= ch.crossfade_ms / 1000
            starts[ch.id] = 0.0 if args.chapter else t
            t += timelines[ch.id]["duration_ms"] / 1000
        for x in [float(v) for v in args.stills.split(",")]:
            ch = chosen[0] if args.chapter and len(chosen) == 1 else \
                [c for c in chosen if starts[c.id] <= x][-1]
            tl, paths = timelines[ch.id], chapter_paths(ch, fmt, ep.format, args.draft)
            local = x - starts[ch.id]
            last = round(tl["duration_ms"] / 1000 * config.FPS) - 1
            frame = min(max(round(local * config.FPS), 0), last)
            paths["stills"].mkdir(parents=True, exist_ok=True)
            out = paths["stills"] / f"t{x:06.2f}.png"
            remotion(["still", "src/index.ts", "Stage", str(out), f"--frame={frame}",
                      f"--props={paths['props']}", f"--public-dir={ep_dir}"])
            print(f"[still] {ch.id} {local:.2f}s -> {rel(out)}")
        return

    # join the chapters ----------------------------------------------------------
    parts = []
    missing = []
    for ch in ep.chapters:
        paths = chapter_paths(ch, fmt, ep.format, args.draft)
        if not (paths["video"].exists() and paths["timeline"].exists()):
            missing.append(f"{ch.id} has no render in this format; build it (without --chapter, or with "
                           f"--chapter {ch.id})")
            continue
        tl = timelines.get(ch.id) or json.loads(paths["timeline"].read_text(encoding="utf-8"))
        parts.append(assemble.Part(ch, paths["video"], paths["video"].with_suffix(".wav"), tl,
                                   mix._probe_duration(paths["video"])))
    if missing:
        fail("cannot join the film", missing)
    out = ep_dir / "output" / f"final_{fmt}{'_draft' if args.draft else ''}.mp4"
    try:
        figures = assemble.assemble(ep, parts, out)
    except audio.AudioError as e:
        fail("joining the chapters failed", [str(e)])
    print(f"[assemble] {rel(out)}: {figures['length_s']:.1f}s, {figures['final']['i']} LUFS, "
          f"peak {figures['final']['tp']} dBTP; subtitles.srt, chapters_yt.txt")


if __name__ == "__main__":
    main()
