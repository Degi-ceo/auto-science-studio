"""Check claims against their sources, as the episode's domain asks, and write review.md (PLAN.md M5).

strict_quote (science): every quote is looked up in the Europe PMC full text or abstract; a quote
missing from an open full text blocks the build. source_required (history) and editorial (essay):
no full-text lookup. In every mode a number said in the narration needs a claim behind it when the
domain says so.

Each row also gets a machine check (`studio/facts.py`): AUTO_OK when the machine confirmed the claim (a quote
found in an open full text or abstract that carries the claim's numbers; or a Met / Wikimedia Commons record
that names the object, its maker, date and licence as the claim does), NEEDS_HUMAN with the reason otherwise.
A release accepts AUTO_OK without a verdict; NEEDS_HUMAN needs the owner's OK.
"""
import re
from pathlib import Path

from studio import domain as domains
from studio import facts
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
AUTO_OK, NEEDS_HUMAN = facts.AUTO_OK, facts.NEEDS_HUMAN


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


def _raw_status(cell: str) -> str:
    """The quote status inside a review.md check cell (`AUTO_OK (QUOTE_IN_FULLTEXT)` -> QUOTE_IN_FULLTEXT)."""
    return next((t for t in CHECKED if t in cell), cell)


def machine_check(status: str, claim: dict, source: dict | None, record: facts.Record | None,
                  ) -> tuple[str, str]:
    """(AUTO_OK or NEEDS_HUMAN, the reason) for one claim, from its quote status and its source's record."""
    sid = claim["source_id"]
    if status in (NOT_FOUND, MISSING_FILE):
        return NEEDS_HUMAN, status
    if status in (OK_FULLTEXT, OK_ABSTRACT):
        quote = claim.get("quote", "")
        if missing := sorted(numbers(claim["text"]) - numbers(quote)):
            return NEEDS_HUMAN, f"{status}, but the claim's number(s) {', '.join(missing)} are not in the quote"
        return AUTO_OK, status
    if status == UNVERIFIED:
        return NEEDS_HUMAN, f"{status}: no open full text or abstract to look the quote up in"
    ref = facts.record_ref(source or {})
    if ref is None:
        return NEEDS_HUMAN, f"{status}: {sid} is not a catalogue record the machine can read"
    where = f"Met {ref[1]}" if ref[0] == "met" else f"Commons {ref[1]}"
    check, why = facts.check_claim(claim, record, where=where)
    return check, why or f"matches {where}"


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

    sources = {s["id"]: s for s in script["sources"]}
    records: dict[str, facts.Record | None] = {}
    if not v["require_quote_match"]:   # catalogue records (Met, Commons): PLAN.md 5 hosts, cached
        for s in script["sources"]:
            if facts.record_ref(s) is not None:
                records[s["id"]] = facts.load_record(s, offline)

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
                before = _raw_status(earlier.get((str(b["id"]), _cell(b["narration"]), _cell(c["text"]),
                                                  _cell(quote)), ""))
                if offline and before in CHECKED:
                    status, kept = before, kept + 1
            else:
                status = NOT_CHECKED if quote.strip() else NO_QUOTE
            if status == NOT_FOUND:
                problems.append(f"block {b['id']}: quote is not in the full text of '{c['source_id']}': "
                                f"{quote[:70]}")
            check, why = machine_check(status, c, sources.get(c["source_id"]), records.get(c["source_id"]))
            rows.append({"block": b["id"], "narration": b["narration"], "claim": c["text"],
                         "quote": quote, "source": c["source_id"], "status": status, "check": check, "why": why})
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
    """Rows of review.md a release cannot go out with. A row passes with the owner's `OK` / `OK (note)`, or
    with no verdict when the machine check is AUTO_OK. Any other verdict (OVERSTATED, CONTRADICTS, ...)
    blocks, and so does an empty verdict on a NEEDS_HUMAN row."""
    out = []
    if not path.exists():
        return [f"{path.name} is missing"]
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 7 and cells[0].isdigit():
            n += 1
            if OK_VERDICT.fullmatch(cells[6]) or (not cells[6] and cells[5].startswith(AUTO_OK)):
                continue
            if cells[6]:
                out.append(f"review.md row {n} (block {cells[0]}): verdict {cells[6]!r}, needs OK")
            else:
                out.append(f"review.md row {n} (block {cells[0]}): verdict missing, needs OK "
                           f"({cells[5] or 'no machine check'})")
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


def check_cell(row: dict) -> str:
    """What review.md shows in the check column: `AUTO_OK (how)` or `NEEDS_HUMAN (why)`."""
    if "check" not in row:   # a row built by hand (tests, old callers): only the quote status is known
        return row["status"]
    return f"{row['check']} ({row['why']})" if row.get("why") else row["check"]


def write_review(rows: list[dict], lint: list[str], problems: list[str], ep_dir: Path) -> Path:
    cell = _cell
    out = ep_dir / "review.md"
    kept = previous_verdicts(out)

    lines = ["# Review", "",
             "Verdict per row: `OK`, `OK (note)`, `OVERSTATED`, `CONTRADICTS` or `UNSUPPORTED` "
             "(does the narration say more than, or something different from, the quote?).",
             f"`{AUTO_OK}`: the machine confirmed the claim (quote in the open text, or the Met / Commons record); "
             "a release takes it without a verdict, and an owner's verdict still overrides it. "
             f"`{NEEDS_HUMAN}`: the reason is in brackets; a person checks the source and writes the verdict.", "",
             "| Block | Narration | Claim | Quote | Source | Check | Verdict |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        key = (str(r["block"]), cell(r["narration"]), cell(r["claim"]), cell(r["quote"]))
        lines.append(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} "
                     f"| {r['source']} | {cell(check_cell(r))} | {kept.get(key, '')} |")
    lines += ["", "## Automatic problems", ""]
    lines += [f"- {p}" for p in lint + problems] or ["- none"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
