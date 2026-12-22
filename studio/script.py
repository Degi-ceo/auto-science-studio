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

from studio import citation, config, domain as domains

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


_UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split())}
_TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if i > 1}
_SCALES = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9, "trillion": 10 ** 12}
_FOLD = re.compile(r"^(\w+?)-?fold$")
_TOKEN_RX = re.compile(r"\d[\d,]*(?:\.\d+)?|[a-z]+(?:-[a-z]+)*")


def _small(word: str) -> int | None:
    """one..ninety-nine as a word ("twenty-eight"), else None."""
    if word in _UNITS:
        return _UNITS[word]
    if word in _TENS:
        return _TENS[word]
    head, _, tail = word.partition("-")
    if head in _TENS and tail in _UNITS and 0 < _UNITS[tail] < 10:
        return _TENS[head] + _UNITS[tail]
    return None


def spoken_numbers(text: str) -> set[str]:
    """Numbers said in words that a reader would hear as a quantity: anything with a scale word ("a thousand",
    "two hundred and fifty", "3 million", "hundreds of"), "a dozen" / "two dozen", and "tenfold". Normalised like
    numbers(): "a thousand" -> "1000". A bare plural ("thousands of") becomes "~1000": any number from 1000 up
    to (not including) 1000000 carries it. Small words alone ("six") are not counted: they are not where a
    script goes wrong, and every "one" would be a number."""
    toks = _TOKEN_RX.findall((text or "").lower().replace("\u2019", "'"))
    out: set[str] = set()
    i = 0
    while i < len(toks):
        t = toks[i]
        if m := _FOLD.match(t):
            base = _small(m.group(1)) or _SCALES.get(m.group(1))
            if base:
                out.add(str(base))
            i += 1
            continue
        if t in ("hundreds", "thousands", "millions", "billions", "dozens"):
            out.add("~" + str(_SCALES.get(t[:-1], 12)))
            i += 1
            continue
        # a run of number words and digits: [a|an|<small>|<digits>] (hundred|thousand|...|dozen) ...
        total, current, saw_scale, j = 0, None, False, i
        while j < len(toks):
            w = toks[j]
            if w in ("a", "an") and current is None and j + 1 < len(toks) and (
                    toks[j + 1] in _SCALES or toks[j + 1] == "dozen"):
                current = 1
            elif w[0].isdigit():
                if current is not None:
                    break
                current = float(w.replace(",", ""))
            elif _small(w) is not None:
                current = (current or 0) + _small(w)
            elif w == "dozen":
                current, saw_scale = (current or 1) * 12, True
            elif w in _SCALES:
                saw_scale = True
                if _SCALES[w] == 100:
                    current = (current or 1) * 100
                else:
                    total, current = total + (current or 1) * _SCALES[w], None
            elif w == "and" and current is not None and toks[j + 1:j + 3] == ["a", "half"]:
                current, j = current + 0.5, j + 3      # "two and a half thousand"
                continue
            elif w == "half" and current is None and len(toks) > j + 2 and toks[j + 1] in ("a", "an") and (
                    toks[j + 2] in _SCALES):
                current, j = 0.5, j + 2                # "half a million"
                continue
            elif w == "and" and current is not None and j + 1 < len(toks) and _small(toks[j + 1]) is not None:
                pass
            else:
                break
            j += 1
        if saw_scale:
            value = total + (current or 0)
            out.add(str(int(value)) if value == int(value) else str(value))
            i = j
        else:
            i += 1
    return out


def _carries(carried: set[str], said: str) -> bool:
    """A said number ("128", or "~1000" for "thousands") is carried by the numbers a claim carries."""
    if not said.startswith("~"):
        return said in carried
    low = int(said[1:])
    return said in carried or any(low <= float(n) < low * 1000 for n in carried if not n.startswith("~"))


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
    require_quote_for_numbers). Numbers in digits and in words count ("a thousand", "tenfold": spoken_numbers).

    A number is sourced by a claim that carries it (in its text or quote, in digits or words) and either has a
    verbatim quote, or points at a catalogue record (Met, Wikimedia Commons), whose own fields verify checks the
    claim against. A claim with no quote on any other source (a web page, a book) is the writer's paraphrase, and
    a number in a paraphrase is where a script goes wrong. A number said in words that no claim carries at all is
    an error too (verify's require_claim_for_numbers sees digits only). A callback may repeat a number sourced
    elsewhere in the chapter."""
    from studio.facts import record_ref   # facts imports this module
    sources = {s["id"]: s for s in view["sources"]}
    sourced: set[str] = set()
    bare: dict[str, set[str]] = {}
    for b in view["blocks"]:
        for c in b["claims"]:
            both = c["text"] + " " + c.get("quote", "")
            carried = numbers(both) | spoken_numbers(both)
            if c.get("quote", "").strip() or record_ref(sources.get(c["source_id"], {})) is not None:
                sourced |= carried
            else:
                for n in carried:
                    bare.setdefault(n, set()).add(c["source_id"])
    errors = []
    for b in view["blocks"]:
        said_digits = numbers(b["narration"])
        said = said_digits | spoken_numbers(b["narration"])
        for n in sorted(said):
            if _carries(sourced, n):
                continue
            on = sorted({sid for m, sids in bare.items() if _carries({m}, n) for sid in sids})
            word = "" if n in said_digits else " (said in words)"
            if on:
                errors.append(f"block {b['id']}: number '{n}'{word} in the narration rests on a claim without a "
                              f"quote (on {', '.join(on)}); add the source's own words that carry it as the "
                              "claim's quote (prompts/research.md)")
            elif word:
                errors.append(f"block {b['id']}: number '{n}'{word} in the narration has no claim behind it; add "
                              "a claim with the source's own words that carry it")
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
        if domains.is_wikipedia(s):
            if kind not in ("wikipedia", "url"):
                errors.append(f"source {s['id']}: a Wikipedia article is type wikipedia, not {kind}")
            if "wikipedia" not in providers or domain["verification"]["mode"] == domains.STRICT:
                errors.append(f"source {s['id']}: Wikipedia is a secondary source, not accepted in the "
                              f"{domain['id']} domain; cite the paper, book or archive it rests on")
            if s.get("tier") == domains.PRIMARY:
                errors.append(f"source {s['id']}: Wikipedia cannot be a primary source (tier)")
        errors += citation.display_problems(s["id"], s)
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
