"""Auto-Science Studio: build one episode.

    python build_video.py --episode axolotl --draft
    python build_video.py --episode axolotl --stage validate
    python build_video.py --episode axolotl --draft --stills 0,3.5,12
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
from pathlib import Path

from studio import align, animatic, assets, audio, config, credits, domain, lint, mix, script, shotplan, storyboard, verify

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


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True, help="folder name under episodes/")
    ap.add_argument("--draft", action="store_true", help="skip the review gate; output is watermarked")
    ap.add_argument("--stage", choices=STAGES, default="render", help="stop after this stage")
    ap.add_argument("--stills", help="comma-separated times in seconds; render PNG frames instead of video")
    ap.add_argument("--animatic", action="store_true",
                    help="one frame per beat with the plan under it, instead of a video")
    ap.add_argument("--format", choices=sorted(config.FORMATS),
                    help="frame format to compile for (default: the script's); another format than the "
                         "default writes output/timeline_<format>.json and keeps timeline.json")
    ap.add_argument("--offline", action="store_true", help="do not contact sources when verifying quotes")
    args = ap.parse_args()

    ep = config.episode_dir(args.episode)
    print(f"=== {args.episode} | {'DRAFT' if args.draft else 'FINAL'} ===")

    # validate ---------------------------------------------------------------
    try:
        data, warnings = script.load_script(ep / "script.json", draft=args.draft)
    except script.ScriptError as e:
        fail("script.json is not valid", e.errors)
    warn(warnings)
    dom = domain.load_domain(data["meta"]["domain"])  # check_script already proved it loads
    lint_problems = lint.lint_script(data)
    rows, problems = verify.verify_script(data, dom, offline=args.offline, ep_dir=ep)
    review = verify.write_review(rows, lint_problems, problems, ep)
    unverified = sum(r["status"] in verify.NEEDS_PERSON for r in rows)
    print(f"[validate] domain {dom['id']} ({dom['verification']['mode']}): {len(data['blocks'])} blocks, "
          f"{len(rows)} claims, {unverified} need a human check -> {review.relative_to(config.ROOT_DIR)}")
    if args.draft:
        warn(lint_problems + problems)
    else:
        gate = lint_problems + problems
        if dom["verification"]["require_human_review_for_release"] and not data["meta"]["reviewed"]:
            gate.append("meta.reviewed is false: read review.md, then set it to true yourself")
        if gate:
            fail("the script does not pass the review gate (use --draft for a preview)", gate)
    if not (ep / "storyboard.json").exists():
        fail("no storyboard.json", [f"{ep.name}/storyboard.json plans what is on screen (PLAN.md 4.4)"])
    try:
        board, world = storyboard.load_storyboard(ep / "storyboard.json", data)
    except storyboard.StoryboardError as e:
        fail("storyboard.json breaks the plan rules", e.errors)
    print(f"[validate] storyboard: {len(board['beats'])} beats, {len(board['cast'])} elements, "
          f"world {world['id']}")
    if args.stage == "validate":
        return

    # assets -----------------------------------------------------------------
    try:
        policy = domain.licence_policy(dom, data["meta"])
        records = assets.fetch_cast(board["cast"], ep, allow_share_alike=policy.allow_share_alike,
                                    allowed=policy.allowed)
    except assets.AssetError as e:
        fail("missing assets", e.problems)
    credits.write_credits(records, ep)
    credits.write_description(data, records, ep)
    print(f"[assets] {len(records)} files, credits.json and output/description.txt written")
    if args.stage == "assets":
        return

    # align ------------------------------------------------------------------
    voice = audio.find_voice(ep)
    if voice:
        wav = ep / "audio" / "voice.wav"
        try:
            audio.normalize_voice(voice, wav)
            words, coverage = align.align(data, wav)
        except (audio.AudioError, align.AlignError) as e:
            fail("voice alignment failed", [str(e)])
        duration = max(audio.duration_ms(wav), words[-1].end_ms + 300)
        print(f"[align] {coverage:.0%} of words matched, {duration / 1000:.1f}s")
    else:
        if not args.draft:
            fail("no voice recording", [f"add voiceover.wav or .mp3 to {ep.name}/, or use --draft"])
        words = align.script_words(data)
        duration = align.estimate_words(words)
        print(f"[align] no voiceover file: estimated timing, {duration / 1000:.1f}s, silent")
    if args.stage == "align":
        return

    # timeline ---------------------------------------------------------------
    try:
        tl, tl_warnings = storyboard.compile_timeline(board, world, data, words, records, duration,
                                                      bool(voice), args.draft, args.format)
    except storyboard.StoryboardError as e:
        fail("the storyboard does not fit the recorded timing", e.errors)
    storyboard.prepare_audio(tl, ep)
    plan = shotplan.write(tl, words, data["meta"]["title"], ep / "output")
    print(f"[timeline] shot plan: {plan.relative_to(config.ROOT_DIR)}")
    warn(tl_warnings)
    default_fmt = config.SCRIPT_FORMATS[data["meta"]["format"]]
    other = tl["format"] != default_fmt  # a trial in another format never replaces the episode's timeline
    tl_path = ep / "output" / f"timeline_{tl['format']}.json" if other else ep / "timeline.json"
    tl_path.write_text(json.dumps(tl, indent=2, ensure_ascii=False), encoding="utf-8")
    props = ep / "output" / (f"props_{tl['format']}.json" if other else "props.json")
    props.write_text(json.dumps({"timeline": tl}), encoding="utf-8")
    print(f"[timeline] {tl_path.relative_to(config.ROOT_DIR)}")
    if args.stage == "timeline":
        return

    # render -----------------------------------------------------------------
    comp = "Stage"
    common = [f"--props={props}", f"--public-dir={ep}"]
    if args.animatic:
        frames_dir = ep / "output" / "animatic"
        frames_dir.mkdir(parents=True, exist_ok=True)
        def frame(job: tuple[int, int]) -> Path:
            n, ms = job
            out = frames_dir / f"beat{n:02d}.png"
            remotion(["still", "src/index.ts", comp, str(out), f"--frame={round(ms / 1000 * config.FPS)}",
                      "--scale=0.5", *common])
            return out

        with ThreadPoolExecutor(ANIMATIC_WORKERS) as pool:
            stills = list(pool.map(frame, enumerate(animatic.frame_times(tl), start=1)))
        for p in animatic.sheets(stills, tl, board, words, ep / "output"):
            print(f"[animatic] {p.relative_to(config.ROOT_DIR)}")
        return
    if args.stills:
        stills = ep / "output" / (f"stills_{tl['format']}" if other else "stills")
        stills.mkdir(exist_ok=True)
        last = round(duration / 1000 * config.FPS) - 1
        for t in [float(x) for x in args.stills.split(",")]:
            frame = min(max(round(t * config.FPS), 0), last)
            out = stills / f"t{t:06.2f}.png"
            remotion(["still", "src/index.ts", comp, str(out), f"--frame={frame}", *common])
            print(f"[still] {out.relative_to(config.ROOT_DIR)}")
        return
    out = ep / "output" / f"final_{tl['format']}{'_draft' if args.draft else ''}.mp4"
    if not tl["audio"]["voice"]:
        remotion(["render", "src/index.ts", comp, str(out), *common])
        print(f"[render] {out.relative_to(config.ROOT_DIR)} (silent draft)")
        return
    # the picture is rendered silent; the sound is mixed afterwards (studio/mix.py)
    silent = out.with_suffix(".silent.mp4")
    remotion(["render", "src/index.ts", comp, str(silent), "--muted", *common])
    try:
        mix.mix(tl, ep, silent, out)
    except audio.AudioError as e:
        fail("sound mix failed", [str(e)])
    silent.unlink()
    print(f"[render] {out.relative_to(config.ROOT_DIR)}")


if __name__ == "__main__":
    main()
