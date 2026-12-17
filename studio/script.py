"""Check the narration of one chapter (PLAN.md 4.1, PLAN_v5 4): blocks, claims and their sources.

A chapter's script.json holds only blocks; the episode's meta and its shared sources are in episode.json
(studio/episode.py). The functions here take a chapter *view*: {"meta": episode meta, "sources": [the
episode's sources, each with its id], "blocks": the chapter's blocks}, the shape every later step reads.
The rules that depend on the kind of episode come from its domain profile (studio/domain.py).
Nothing here touches the network.
"""
import json
import re

from jsonschema import Draft7Validator

from studio import config, domain as domains

TODO = "TODO"
_NUM_RX = re.compile(r"\d[\d,]*(?:\.\d+)?")
_WORD_RX = re.compile(r"\S+")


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


def check_script(view: dict, draft: bool = False, domain: dict | None = None) -> tuple[list[str], list[str]]:
    """Check one chapter view against the chapter schema and the domain's rules for claims.

    The domain is loaded from meta.domain unless given. Sources and length are checked for the whole
    episode (check_sources, check_length)."""
    errors: list[str] = []
    warnings: list[str] = []

    schema = json.loads(config.CHAPTER_SCHEMA_PATH.read_text(encoding="utf-8"))
    for e in sorted(Draft7Validator(schema).iter_errors({"blocks": view.get("blocks")}), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path) or "(root)"
        errors.append(f"schema: {where}: {e.message}")
    if errors:
        return errors, warnings  # the rules below assume a well-formed document
    if domain is None:
        try:
            domain = domains.load_domain(view["meta"]["domain"])
        except domains.DomainError as e:
            return [f"meta.domain: {m}" for m in e.errors], warnings
    v = domain["verification"]
    mode = v["mode"]
    source_ids = {s["id"] for s in view["sources"]}
    blocks = view["blocks"]

    # 1. ids increasing from 1 within the chapter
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
                errors.append(f"{tag}: claim source_id '{c['source_id']}' is not in the episode's sources")
            quote = c.get("quote", "").strip()
            if v["require_quote_match"] and not quote:
                errors.append(f"{tag}: the {domain['id']} domain needs a verbatim quote for: {c['text'][:60]}")
            if quote == TODO:
                (warnings if draft else errors).append(f"{tag}: claim quote is TODO: {c['text'][:60]}")
    if v.get("require_quote_for_numbers"):
        errors += numbers_without_quote(view)
    return errors, warnings


def numbers_without_quote(view: dict) -> list[str]:
    """Numbers said in the narration whose only backing is a claim without a quote (domain flag
    require_quote_for_numbers).

    A number is sourced by a claim that carries it (in its text or quote) and either has a verbatim quote, or
    points at a catalogue record (Met, Wikimedia Commons), whose own fields verify checks the claim against.
    A claim with no quote on any other source (a web page, a book) is the writer's paraphrase, and a number in
    a paraphrase is where a script goes wrong. A number no claim carries at all is require_claim_for_numbers'
    business (verify). A callback may repeat a number sourced elsewhere in the chapter."""
    from studio.facts import record_ref   # facts imports this module
    sources = {s["id"]: s for s in view["sources"]}
    sourced: set[str] = set()
    bare: dict[str, set[str]] = {}
    for b in view["blocks"]:
        for c in b["claims"]:
            carried = numbers(c["text"]) | numbers(c.get("quote", ""))
            if c.get("quote", "").strip() or record_ref(sources.get(c["source_id"], {})) is not None:
                sourced |= carried
            else:
                for n in carried:
                    bare.setdefault(n, set()).add(c["source_id"])
    errors = []
    for b in view["blocks"]:
        for n in sorted((numbers(b["narration"]) & set(bare)) - sourced):
            errors.append(f"block {b['id']}: number '{n}' in the narration rests on a claim without a quote "
                          f"(on {', '.join(sorted(bare[n]))}); add the source's own words that carry it as the "
                          "claim's quote (prompts/research.md)")
    return errors


def check_sources(sources: list[dict], domain: dict) -> list[str]:
    """Every source is of a kind the domain accepts; a local PDF names its file."""
    errors = []
    providers = domain["verification"]["providers"]
    for s in sources:
        kind = domains.source_type(s)
        if kind not in providers:
            errors.append(f"source {s['id']}: a {kind} source is not accepted in the {domain['id']} domain "
                          f"(accepts {', '.join(providers)})")
        if kind == "local_pdf" and not s.get("path"):
            errors.append(f"source {s['id']}: a local_pdf source needs path")
    return errors


def check_length(blocks: list[dict], domain: dict, fmt: str) -> list[str]:
    """The whole episode's narration (every chapter's blocks) against the domain's limits for the format."""
    try:
        lim = domains.limits(domain, fmt)
    except domains.DomainError as e:
        return e.errors
    errors = []
    total = sum(word_count(b["narration"]) for b in blocks)
    lo, hi = lim["words"]
    if not lo <= total <= hi:
        errors.append(f"episode: {total} words of narration, a {fmt} episode needs {lo}-{hi}")
    lo, hi = lim["blocks"]
    if not lo <= len(blocks) <= hi:
        errors.append(f"episode: {len(blocks)} blocks, a {fmt} episode needs {lo}-{hi}")
    return errors
