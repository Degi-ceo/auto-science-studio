"""Check that every claim's quote really is in its source, and write review.md (PLAN.md M5)."""
import re
from pathlib import Path

from studio.script import numbers
from studio.sources import europepmc
from studio.sources.http import FetchError, get, get_json

OK_FULLTEXT = "QUOTE_IN_FULLTEXT"
OK_ABSTRACT = "QUOTE_IN_ABSTRACT"
UNVERIFIED = "UNVERIFIED_QUOTE"
NOT_FOUND = "QUOTE_NOT_IN_SOURCE"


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
            backed |= numbers(c["quote"]) | numbers(c["text"])
    return sorted(numbers(block["narration"]) - backed)


def verify_script(script: dict, offline: bool = False) -> tuple[list[dict], list[str]]:
    """Returns (rows for review.md, blocking problems)."""
    texts: dict[str, tuple[str | None, str | None]] = {}
    for s in script["sources"]:
        full = abstract = None
        if not offline:
            try:
                if s.get("pmcid"):
                    full = europepmc.fulltext(s["pmcid"])
                elif s.get("doi"):
                    abstract = abstract_for_doi(s["doi"])
            except FetchError as e:
                print(f"[verify] {s['id']}: {e}")
        texts[s["id"]] = (full, abstract)

    rows, problems = [], []
    for b in script["blocks"]:
        for n in unsupported_numbers(b, script):
            problems.append(f"block {b['id']}: number '{n}' in the narration has no claim behind it")
        for c in b["claims"]:
            full, abstract = texts.get(c["source_id"], (None, None))
            status = quote_status(c["quote"], full, abstract)
            if status == NOT_FOUND:
                problems.append(f"block {b['id']}: quote is not in the full text of '{c['source_id']}': "
                                f"{c['quote'][:70]}")
            rows.append({"block": b["id"], "narration": b["narration"], "claim": c["text"],
                         "quote": c["quote"], "source": c["source_id"], "status": status})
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


def write_review(rows: list[dict], lint: list[str], problems: list[str], ep_dir: Path) -> Path:
    cell = _cell
    out = ep_dir / "review.md"
    kept = previous_verdicts(out)

    lines = ["# Review", "",
             "Verdict per row: `OK`, `OVERSTATED`, `CONTRADICTS` or `UNSUPPORTED` "
             "(does the narration say more than, or something different from, the quote?).",
             "Rows marked `UNVERIFIED_QUOTE` must be checked against the source by a person.", "",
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
