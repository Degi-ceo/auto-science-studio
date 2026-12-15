"""Load and validate script.json (PLAN.md 4.1): narration, claims and sources only.

What the viewer sees is planned in storyboard.json (studio/storyboard.py). The rules that depend on
the kind of episode (what counts as proof, which sources are accepted, how long a script may be) come
from its domain profile, domains/<meta.domain>.json (studio/domain.py). `check_script` returns
(errors, warnings). Nothing here touches the network.
"""
import json
import re
from pathlib import Path

from jsonschema import Draft7Validator

from studio import config, domain as domains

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


def check_script(data: dict, draft: bool = False, domain: dict | None = None) -> tuple[list[str], list[str]]:
    """Check a script against the schema and the rules of its domain (loaded from meta.domain unless given)."""
    errors: list[str] = []
    warnings: list[str] = []

    schema = json.loads(config.SCHEMA_PATH.read_text(encoding="utf-8"))
    for e in sorted(Draft7Validator(schema).iter_errors(data), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path) or "(root)"
        errors.append(f"schema: {where}: {e.message}")
    if errors:
        return errors, warnings  # the rules below assume a well-formed document
    if domain is None:
        try:
            domain = domains.load_domain(data["meta"]["domain"])
        except domains.DomainError as e:
            return [f"meta.domain: {m}" for m in e.errors], warnings
    v = domain["verification"]
    mode = v["mode"]

    source_ids = {s["id"] for s in data["sources"]}
    if len(source_ids) != len(data["sources"]):
        errors.append("sources: duplicate source id")
    for s in data["sources"]:
        kind = domains.source_type(s)
        if kind not in v["providers"]:
            errors.append(f"source {s['id']}: a {kind} source is not accepted in the {domain['id']} domain "
                          f"(accepts {', '.join(v['providers'])})")
        if kind == "local_pdf" and not s.get("path"):
            errors.append(f"source {s['id']}: a local_pdf source needs path")
    blocks = data["blocks"]

    # 1. ids unique and increasing from 1
    ids = [b["id"] for b in blocks]
    if ids != list(range(1, len(blocks) + 1)):
        errors.append(f"blocks: ids must be 1..{len(blocks)} in order, got {ids}")

    for b in blocks:
        tag = f"block {b['id']}"
        # 2/3. claims and their sources; an editorial block may stand on its own
        if not b["claims"] and "no_claim_reason" not in b and mode != domains.EDITORIAL:
            errors.append(f"{tag}: no claims; add claims or no_claim_reason")
        if b["claims"] and "no_claim_reason" in b:
            errors.append(f"{tag}: has both claims and no_claim_reason")
        for c in b["claims"]:
            if c["source_id"] not in source_ids:
                errors.append(f"{tag}: claim source_id '{c['source_id']}' is not in sources")
            quote = c.get("quote", "").strip()
            if v["require_quote_match"] and not quote:
                errors.append(f"{tag}: the {domain['id']} domain needs a verbatim quote for: {c['text'][:60]}")
            if quote == TODO:
                (warnings if draft else errors).append(f"{tag}: claim quote is TODO: {c['text'][:60]}")

    # 6. length, per frame format
    try:
        lim = domains.limits(domain, config.SCRIPT_FORMATS[data["meta"]["format"]])
    except domains.DomainError as e:
        return errors + e.errors, warnings
    total = sum(word_count(b["narration"]) for b in blocks)
    lo, hi = lim["words"]
    if not lo <= total <= hi:
        errors.append(f"script: {total} words of narration, a {data['meta']['format']} needs {lo}-{hi}")
    lo, hi = lim["blocks"]
    if not lo <= len(blocks) <= hi:
        errors.append(f"script: {len(blocks)} blocks, a {data['meta']['format']} needs {lo}-{hi}")

    return errors, warnings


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
