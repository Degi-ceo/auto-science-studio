"""Check claims against their sources, as the episode's domain asks, and write review.md (PLAN.md M5).

strict_quote (science): every quote is looked up in the Europe PMC full text or abstract; a quote
missing from an open full text blocks the build. source_required (history) and editorial (essay):
no network; each claim's source is listed in review.md for a person to check. In every mode a
number said in the narration needs a claim behind it when the domain says so.
"""
import re
from pathlib import Path

from studio import domain as domains
from studio.script import numbers
from studio.sources import europepmc
from studio.sources.http import FetchError, get, get_json

OK_FULLTEXT = "QUOTE_IN_FULLTEXT"
OK_ABSTRACT = "QUOTE_IN_ABSTRACT"
UNVERIFIED = "UNVERIFIED_QUOTE"
NOT_FOUND = "QUOTE_NOT_IN_SOURCE"
NOT_CHECKED = "SOURCE_NOT_CHECKED"   # source_required / editorial: a person checks the source
NO_QUOTE = "NO_QUOTE"                # a claim without a quote; a person checks the source
MISSING_FILE = "SOURCE_FILE_MISSING"
NEEDS_PERSON = (UNVERIFIED, NOT_CHECKED, NO_QUOTE)


def squash(s: str) -> str:
    s = (s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
         .replace("\u2013", "-").replace("\u2014", "-").replace("\u2010", "-").replace("\u2011", "-")
         .replace("\u00a0", " "))
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_status(quote: str, fulltext: str | None, abstract: str | None) -> str:
    q = squash(quote)
    if fulltext is not None:
        return OK_FULLTEXT if q in squash(fulltext) else NOT_FOUND
    if abstract:
        return OK_ABSTRACT if q in squash(abstract) else UNVERIFIED
    return UNVERIFIED


def abstract_for_doi(doi: str) -> str | None:
    """Title and abstract of a paper that has no open full text."""
    data = get_json(f"{europepmc.REST}/search", params={
        "query": f'DOI:"{doi}"', "format": "json", "resultType": "core", "pageSize": 1})
    results = data.get("resultList", {}).get("result", [])
    if not results:
        return None
    r = results[0]
    return europepmc.clean_text(f"{r.get('title', '')} {r.get('abstractText', '')}")


def unsupported_numbers(block: dict, script: dict | None = None) -> list[str]:
    """Numbers said in a block that no claim backs. A number claimed anywhere in the script may be
    said again later (a callback); with no script given, only the block's own claims count."""
    backed = set()
    for b in (script["blocks"] if script else [block]):
        for c in b["claims"]:
            backed |= numbers(c.get("quote", "")) | numbers(c["text"])
    return sorted(numbers(block["narration"]) - backed)


_FETCHED: dict[tuple, tuple[str | None, str | None]] = {}


CHECKED = (OK_FULLTEXT, OK_ABSTRACT, NOT_FOUND)   # results of a lookup, which offline cannot redo


def verify_script(script: dict, domain: dict, offline: bool = False,
                  ep_dir: Path | None = None, review: Path | None = None) -> tuple[list[dict], list[str]]:
    """Returns (rows for review.md, blocking problems). Contacts Europe PMC only in strict_quote mode.

    Offline, a quote check from the last online run (in `review`) is kept while the narration, claim and
    quote are unchanged; it is not lowered to UNVERIFIED because the source could not be fetched now."""
    v = domain["verification"]
    earlier = previous_statuses(review) if offline and review is not None else {}
    kept = 0
    texts: dict[str, tuple[str | None, str | None]] = {}
    missing: set[str] = set()
    for s in script["sources"]:
        full = abstract = None
        kind = domains.source_type(s)
        if v["require_quote_match"] and not offline and kind in ("europepmc", "doi"):
            key = (s.get("pmcid"), s.get("doi"))
            if key not in _FETCHED:  # chapters share the episode's sources: fetch each once per run
                try:
                    if s.get("pmcid"):
                        _FETCHED[key] = (europepmc.fulltext(s["pmcid"]), None)
                    elif s.get("doi"):
                        _FETCHED[key] = (None, abstract_for_doi(s["doi"]))
                except FetchError as e:
                    print(f"[verify] {s['id']}: {e}")
            full, abstract = _FETCHED.get(key, (None, None))
        if kind == "local_pdf" and ep_dir is not None and not (ep_dir / s.get("path", "")).is_file():
            missing.add(s["id"])
        texts[s["id"]] = (full, abstract)

    rows, problems = [], []
    for sid in sorted(missing):
        problems.append(f"source {sid}: local_pdf file is not in the episode folder")
    for b in script["blocks"]:
        if v["require_claim_for_numbers"]:
            for n in unsupported_numbers(b, script):
                problems.append(f"block {b['id']}: number '{n}' in the narration has no claim behind it")
        for c in b["claims"]:
            quote = c.get("quote", "")
            if c["source_id"] in missing:
                status = MISSING_FILE
            elif v["require_quote_match"]:
                full, abstract = texts.get(c["source_id"], (None, None))
                status = quote_status(quote, full, abstract)
                before = earlier.get((str(b["id"]), _cell(b["narration"]), _cell(c["text"]), _cell(quote)))
                if offline and before in CHECKED:
                    status, kept = before, kept + 1
            else:
                status = NOT_CHECKED if quote.strip() else NO_QUOTE
            if status == NOT_FOUND:
                problems.append(f"block {b['id']}: quote is not in the full text of '{c['source_id']}': "
                                f"{quote[:70]}")
            rows.append({"block": b["id"], "narration": b["narration"], "claim": c["text"],
                         "quote": quote, "source": c["source_id"], "status": status})
    if kept:
        print(f"[verify] offline: {kept} quote checks kept from the last online run in {review.name}")
    return rows, problems


def _cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def previous_verdicts(path: Path) -> dict[tuple, str]:
    """Verdicts already written in review.md, keyed by the text they were given for.

    A verdict survives a rebuild only while the narration, claim and quote are unchanged.
    """
    out: dict[tuple, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 7 and cells[0].isdigit() and cells[6]:
            out[(cells[0], cells[1], cells[2], cells[3])] = cells[6]
    return out


OK_VERDICT = re.compile(r"OK(\s*\([^()]+\))?")   # `OK`, or `OK (the owner's note)`


def rows_not_ok(path: Path) -> list[str]:
    """Rows of review.md whose verdict is not `OK` or `OK (note)` (empty included): a release needs every
    claim approved."""
    out = []
    if not path.exists():
        return [f"{path.name} is missing"]
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 7 and cells[0].isdigit():
            n += 1
            if not OK_VERDICT.fullmatch(cells[6]):
                out.append(f"review.md row {n} (block {cells[0]}): verdict "
                           f"{repr(cells[6]) if cells[6] else 'missing'}, needs OK")
    return out


def previous_statuses(path: Path) -> dict[tuple, str]:
    """Quote checks already written in review.md, keyed like previous_verdicts."""
    out: dict[tuple, str] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 7 and cells[0].isdigit():
            out[(cells[0], cells[1], cells[2], cells[3])] = cells[5]
    return out


def write_review(rows: list[dict], lint: list[str], problems: list[str], ep_dir: Path) -> Path:
    cell = _cell
    out = ep_dir / "review.md"
    kept = previous_verdicts(out)

    lines = ["# Review", "",
             "Verdict per row: `OK`, `OVERSTATED`, `CONTRADICTS` or `UNSUPPORTED` "
             "(does the narration say more than, or something different from, the quote?).",
             f"Rows marked {', '.join(f'`{x}`' for x in NEEDS_PERSON)} must be checked against the source "
             "by a person.", "",
             "| Block | Narration | Claim | Quote | Source | Quote check | Verdict |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        key = (str(r["block"]), cell(r["narration"]), cell(r["claim"]), cell(r["quote"]))
        lines.append(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} "
                     f"| {r['source']} | {r['status']} | {kept.get(key, '')} |")
    lines += ["", "## Automatic problems", ""]
    lines += [f"- {p}" for p in lint + problems] or ["- none"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
