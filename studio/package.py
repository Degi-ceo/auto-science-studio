"""Publication package (PLAN 12 Etap 6, 13 Etap 8): output/upload.md and output/editor_notes.md.

    python -m studio.package --episode tulips [--draft]

Reads what the build already wrote (the film's .json from assemble, chapters_yt.txt, description.txt, each
chapter's shot_plan.md) and the `publish` block of episode.json, which the author writes: summary, tags, the
generated parts of the film, the answer to YouTube's altered-content question. Nothing is guessed: a missing
input is an error. Problems that do not stop the package (a draft render, `meta.reviewed` false, too few
chapters for YouTube to show them) are listed at the top of upload.md under "Not ready".
"""
import argparse
import json
import re
import sys
from pathlib import Path

from studio import config
from studio.episode import Episode, EpisodeError, load_episode
from studio.verify import rows_not_ok

TITLE_MAX = 100          # YouTube title limit, characters
DESCRIPTION_MAX = 5000   # YouTube description limit, characters
TAGS_MAX = 500           # YouTube tags limit, characters together
YT_CHAPTERS_MIN = 3      # YouTube shows chapters from three timestamps
YT_CHAPTER_MIN_S = 10    # ... each at least 10 s long


class PackageError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def _show(path: Path) -> str:
    return str(path.relative_to(config.ROOT_DIR)) if path.is_relative_to(config.ROOT_DIR) else str(path)


def _read(path: Path, errors: list[str]) -> str | None:
    if not path.is_file():
        errors.append(f"{_show(path)} is missing; build the film first")
        return None
    return path.read_text(encoding="utf-8")


def _gate(report: str | None, film: Path) -> str | None:
    """The watch gate line for this film, or None when the report is for another file or absent."""
    if report is None or f"# Watch report: {film.name}" not in report.splitlines()[0]:
        return None
    lines = report.split("## Gate", 1)[1].strip().splitlines() if "## Gate" in report else []
    return "; ".join(x.lstrip("- ").strip() for x in lines if x.strip()) or None


def description(ep: Episode, chapters_yt: str, sources_txt: str) -> str:
    pub = ep.data["publish"]
    parts = [pub["summary"].strip(), "", chapters_yt.strip()]
    body = sources_txt.strip().split("\n", 1)
    parts += ["", body[1].strip() if len(body) > 1 else ""]
    if pub["synthetic"]:
        made = "; ".join(f"{s['what']} ({s['tool']})" for s in pub["synthetic"])
        parts += ["", f"Made with generative tools: {made}."]
    return "\n".join(parts).strip() + "\n"


def upload_md(ep: Episode, film: Path, figures: dict, chapters_yt: str, sources_txt: str,
              gate: str | None, draft: bool) -> tuple[str, list[str]]:
    """The upload sheet and the list of hard errors (limits YouTube enforces)."""
    meta, pub = ep.meta, ep.data["publish"]
    errors, not_ready = [], []
    desc = description(ep, chapters_yt, sources_txt)
    tags = ", ".join(pub["tags"])
    if len(meta["title"]) > TITLE_MAX:
        errors.append(f"meta.title is {len(meta['title'])} characters; YouTube allows {TITLE_MAX}")
    if len(desc) > DESCRIPTION_MAX:
        errors.append(f"description is {len(desc)} characters; YouTube allows {DESCRIPTION_MAX}")
    if len(tags) > TAGS_MAX:
        errors.append(f"publish.tags are {len(tags)} characters together; YouTube allows {TAGS_MAX}")
    if any(c in t for t in pub["tags"] for c in "<>"):
        errors.append("publish.tags: YouTube refuses < and >")

    if draft:
        not_ready.append("the film is a draft render (`--draft`); build it without `--draft` for upload")
    if not meta["reviewed"]:
        not_ready.append("`meta.reviewed` is false: the owner has not approved the script")
    for ch in ep.chapters:
        not_ready += [f"{ch.id}: {p}" for p in rows_not_ok(ch.dir / "review.md")]
    not_ready += [f"before a public upload: {x}" for x in pub.get("before_public", [])]
    if gate is None:
        not_ready.append(f"no watch report for {film.name}: run `python -m studio.watch {_show(film)}`")
    elif gate != "pass":
        not_ready.append(f"watch gate: {gate}")
    starts = [c["start_s"] for c in figures["chapters"]] + [figures["length_s"]]
    shortest = min(b - a for a, b in zip(starts, starts[1:]))
    if len(figures["chapters"]) < YT_CHAPTERS_MIN or shortest < YT_CHAPTER_MIN_S:
        not_ready.append(f"YouTube shows chapters only from {YT_CHAPTERS_MIN} timestamps of at least "
                         f"{YT_CHAPTER_MIN_S} s; this film has {len(figures['chapters'])} (shortest {shortest:.0f} s). "
                         "The timestamps stay in the description but will not show as chapters.")

    m, s = divmod(round(figures["length_s"]), 60)
    out = [f"# Upload: {meta['title']}", ""]
    out += ["## Not ready", ""] + [f"- {x}" for x in not_ready] if not_ready else ["## Ready", ""]
    out += ["", "## Files", "",
            f"- Video: `{_show(film)}` ({m}:{s:02d}, {figures['final']['i']} LUFS, "
            f"{figures['final']['tp']} dBTP)"]
    if ep.format == "long_16x9":
        out.append(f"- Subtitles ({meta['language']}): `{_show((film.parent / 'subtitles.srt'))}`")
    out += ["", f"## Title ({len(meta['title'])}/{TITLE_MAX})", "", meta["title"],
            "", f"## Description ({len(desc)}/{DESCRIPTION_MAX})", "", "```", desc.rstrip(), "```",
            "", f"## Tags ({len(tags)}/{TAGS_MAX})", "", tags,
            "", "## Pinned comment", "", "```", _pinned(ep), "```",
            "", "## Settings", "",
            f"- Language: {meta['language']}",
            f"- Altered or synthetic content: {'Yes' if pub['altered_content'] else 'No'}"]
    for item in pub["synthetic"]:
        out.append(f"- Generated: {item['what']} — {item['tool']}")
    return "\n".join(out) + "\n", errors


def _pinned(ep: Episode) -> str:
    """Where each source is used: chapters and the number of quoted claims."""
    use: dict[str, dict[str, int]] = {}
    for ch in ep.chapters:
        for b in ch.view["blocks"]:
            for c in b.get("claims", []):
                use.setdefault(c["source_id"], {}).setdefault(ch.title, 0)
                use[c["source_id"]][ch.title] += 1
    lines = ["Every claim in this video is quoted from its source. Where they come from:"]
    for s in ep.sources():
        if s["id"] not in use:
            continue
        where = ", ".join(f"{t} ({n})" for t, n in use[s["id"]].items())
        link = f"https://doi.org/{s['doi']}" if s.get("doi") else s.get("url", "")
        lines.append(f"- {s['citation']} {link}: {where}".replace("  ", " "))
    return "\n".join(lines)


def editor_notes(ep: Episode, figures: dict, plans: dict[str, str]) -> str:
    start = {c["id"]: c["start_s"] for c in figures["chapters"]}
    out = [f"# Editor notes: {ep.meta['title']}", "",
           "One section per chapter. Times in each shot plan are chapter times: add the chapter's start "
           "to get the second in the film.", ""]
    for ch in ep.chapters:
        music = ch.music or "none"
        out += [f"## {ch.title} (`{ch.id}`)", "",
                f"- Starts at {start[ch.id]:.2f} s in the film; transition in: {ch.transition_in}",
                f"- Music: {music}" + (f" (`{ep.music_tracks()[music]}`)" if music in ep.music_tracks() else ""),
                ""]
        plan = plans[ch.id].split("\n", 1)[1] if "\n" in plans[ch.id] else plans[ch.id]
        out += [re.sub(r"^## ", "### ", plan.strip(), flags=re.M), ""]
    return "\n".join(out)


def package(ep_dir: Path, draft: bool) -> tuple[Path, Path]:
    ep = load_episode(ep_dir, draft=draft)
    errors: list[str] = []
    if "publish" not in ep.data:
        errors.append("episode.json has no `publish` block (summary, tags, synthetic, altered_content)")
    film = ep_dir / "output" / f"final_{ep.format}{'_draft' if draft else ''}.mp4"
    if not film.is_file():
        errors.append(f"{_show(film)} is missing; build the film first")
    fig_txt = _read(film.with_suffix(".json"), errors)
    chapters_yt = _read(ep_dir / "output" / "chapters_yt.txt", errors)
    sources_txt = _read(ep_dir / "output" / "description.txt", errors)
    plans = {ch.id: _read(ch.dir / "output" / "shot_plan.md", errors) for ch in ep.chapters}
    if errors:
        raise PackageError(errors)
    figures = json.loads(fig_txt)
    if [c["id"] for c in figures["chapters"]] != [ch.id for ch in ep.chapters]:
        raise PackageError([f"{film.with_suffix('.json').name} lists other chapters than episode.json; "
                            "assemble the film again"])
    report = ep_dir / "output" / "watch" / "report.md"
    gate = _gate(report.read_text(encoding="utf-8") if report.is_file() else None, film)
    text, errors = upload_md(ep, film, figures, chapters_yt, sources_txt, gate, draft)
    if errors:
        raise PackageError(errors)
    up, notes = ep_dir / "output" / "upload.md", ep_dir / "output" / "editor_notes.md"
    up.write_text(text, encoding="utf-8")
    notes.write_text(editor_notes(ep, figures, plans), encoding="utf-8")
    return up, notes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--draft", action="store_true", help="package the draft render")
    args = ap.parse_args(argv)
    try:
        up, notes = package(config.EPISODES_DIR / args.episode, args.draft)
    except (EpisodeError, PackageError) as e:
        print("package failed:\n" + "\n".join(f"- {x}" for x in e.errors), file=sys.stderr)
        return 1
    print(f"[package] {_show(up)}, {_show(notes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
