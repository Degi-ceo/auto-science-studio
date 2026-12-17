"""credits.json and the video description text."""
import json
from dataclasses import asdict
from pathlib import Path

from studio.assets import AssetRecord


def write_credits(records: dict[tuple[int, int], AssetRecord], ep_dir: Path) -> Path:
    out = ep_dir / "credits.json"
    out.write_text(json.dumps([asdict(r) for r in records.values()], indent=2, ensure_ascii=False))
    return out


def description_text(script: dict, records: dict[tuple[int, int], AssetRecord]) -> str:
    lines = [script["meta"]["title"], "", "Sources"]
    for s in script["sources"]:
        link = f"https://doi.org/{s['doi']}" if s.get("doi") else (s.get("url") or "")
        lines.append(f"- {s['citation']} {link}".rstrip())
    if records:
        lines += ["", "Image and footage credits"]
        seen = set()
        for r in records.values():
            entry = f"- {r.author}, {r.license}"
            if r.license_url:
                entry += f" ({r.license_url})"
            if r.source_url:
                entry += f" — {r.source_url}"
            if entry not in seen:
                seen.add(entry)
                lines.append(entry)
    return "\n".join(lines) + "\n"


def write_description(script: dict, records: dict[tuple[int, int], AssetRecord], ep_dir: Path) -> Path:
    out_dir = ep_dir / "output"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "description.txt"
    out.write_text(description_text(script, records), encoding="utf-8")
    return out
