"""Load and validate script.json (PLAN.md 4.1): narration, claims and sources only.

What the viewer sees is planned in storyboard.json (studio/storyboard.py). `check_script` returns
(errors, warnings). Nothing here touches the network.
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
    blocks = data["blocks"]

    # 1. ids unique and increasing from 1
    ids = [b["id"] for b in blocks]
    if ids != list(range(1, len(blocks) + 1)):
        errors.append(f"blocks: ids must be 1..{len(blocks)} in order, got {ids}")

    for b in blocks:
        tag = f"block {b['id']}"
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

    # 6. length
    if data["meta"]["format"] == "short":
        total = sum(word_count(b["narration"]) for b in blocks)
        lo, hi = config.SHORT_WORDS
        if not lo <= total <= hi:
            errors.append(f"script: {total} words of narration, a short needs {lo}-{hi}")
        lo, hi = config.SHORT_BLOCKS
        if not lo <= len(blocks) <= hi:
            errors.append(f"script: {len(blocks)} blocks, a short needs {lo}-{hi}")

    return errors, warnings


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
