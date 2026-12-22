"""Text a local TTS engine reads aloud, from the narration as written (PLAN.md §10 2026-12-18, round 3).

Kokoro reads digits word by word: "5 August 1858" came out as "five August one thousand eight hundred
fifty-eight". `spoken` rewrites dates and years the way a narrator says them; the script itself is not
changed (on-screen text, claims and alignment keep "5 August 1858").

    5 August 1858      -> the fifth of August, eighteen fifty-eight
    August 5, 1858     -> August fifth, eighteen fifty-eight
    in 1858 / 1858.    -> eighteen fifty-eight   (years 1000-2099 after in/since/by/... or before punctuation)
    the 1850s          -> the eighteen fifties

`with_lexicon` applies an episode's pronunciation dictionary (episodes/<slug>/pronunciation.json:
{"Valentia": "vəlˈɛnʃə"}, IPA as the engine's phonemizer writes it): the text is phonemized around the
listed words and their IPA is put in as given. A dictionary entry that never occurs is an error, so a typo
cannot silently do nothing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
        "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
       "twelve": "twelfth"}
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
_M = "(" + "|".join(MONTHS) + ")"
YEAR_BEFORE = ("in", "since", "by", "until", "till", "from", "to", "of", "year", "between", "before", "after",
               "circa", "c.", "around", "and", "early", "late", "mid", "spring", "summer", "autumn", "winter")


class LexiconError(Exception):
    pass


def cardinal(n: int) -> str:
    """0..99 in words."""
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("-" + ONES[o] if o else "")


def ordinal(n: int) -> str:
    """1..31 as an ordinal word: 5 -> fifth, 21 -> twenty-first."""
    words = cardinal(n)
    head, _, last = words.rpartition("-")
    if last in ORD:
        last = ORD[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last += "th"
    return (head + "-" if head else "") + last


def year(y: int) -> str:
    """A year as said aloud: 1858 eighteen fifty-eight, 1800 eighteen hundred, 1805 eighteen oh five,
    2000 two thousand, 2007 two thousand seven, 2024 twenty twenty-four."""
    if not 1000 <= y <= 2099:
        raise ValueError(f"year {y} is outside 1000-2099")
    hi, lo = divmod(y, 100)
    if y == 2000 or (y % 1000 == 0):
        return cardinal(y // 1000) + " thousand"
    if 2001 <= y <= 2009:
        return "two thousand " + ONES[lo]
    if lo == 0:
        return cardinal(hi) + " hundred"
    if lo < 10:
        return cardinal(hi) + " oh " + ONES[lo]
    return cardinal(hi) + " " + cardinal(lo)


def decade(y: int) -> str:
    """1850 -> eighteen fifties."""
    hi, lo = divmod(y, 100)
    if lo == 0:
        return cardinal(hi) + " hundreds"
    w = cardinal(lo)
    return cardinal(hi) + " " + (w[:-1] + "ies" if w.endswith("y") else w + "s")


def spoken(text: str) -> str:
    """Dates, years and decades rewritten as a narrator says them; everything else unchanged."""
    def dmy(m: re.Match) -> str:
        out = f"the {ordinal(int(m.group(1)))} of {m.group(2)}"
        return out + (f", {year(int(m.group(3)))}" if m.group(3) else "")

    def mdy(m: re.Match) -> str:
        out = f"{m.group(1)} {ordinal(int(m.group(2)))}"
        return out + (f", {year(int(m.group(3)))}" if m.group(3) else "")

    text = re.sub(rf"\b([1-9]|[12][0-9]|3[01])(?:st|nd|rd|th)? {_M}(?:,? (1[0-9]{{3}}|20[0-9]{{2}}))?\b", dmy, text)
    text = re.sub(rf"\b([1-9]|[12][0-9]|3[01])(?:st|nd|rd|th) of {_M}\b",
                  lambda m: f"{ordinal(int(m.group(1)))} of {m.group(2)}", text)
    text = re.sub(rf"\b{_M} ([1-9]|[12][0-9]|3[01])(?:st|nd|rd|th)?(?:,? (1[0-9]{{3}}|20[0-9]{{2}}))?\b", mdy, text)
    text = re.sub(r"\b(1[0-9]{3}|20[0-9]{2})0?'?s\b", lambda m: decade(int(m.group(1))) if m.group(1)[-1] == "0" else m.group(0), text)
    before = "|".join(re.escape(w) for w in YEAR_BEFORE)
    text = re.sub(rf"(?i)\b({before}) (1[0-9]{{3}}|20[0-9]{{2}})\b(?!,\d)",
                  lambda m: f"{m.group(1)} {year(int(m.group(2)))}", text)
    text = re.sub(r"\b(1[0-9]{3}|20[0-9]{2})(?=[.;:!?)\u2014]|,\s|\s*$)", lambda m: year(int(m.group(1))), text)
    text = re.sub(rf"(^|[.!?]\s+)the (?=\w+ of {_M})", lambda m: m.group(1) + "The ", text)
    return text


def load_lexicon(path: Path) -> dict[str, str]:
    """episodes/<slug>/pronunciation.json, or {} when there is none."""
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    bad = [k for k, v in data.items() if not re.fullmatch(r"[A-Za-z][A-Za-z'\-]*", k) or not isinstance(v, str) or not v.strip()]
    if bad:
        raise LexiconError(f"{path.name}: entries need one word as key and IPA as value: {', '.join(bad)}")
    return data


def with_lexicon(text: str, lexicon: dict[str, str], phonemize: Callable[[str], str]) -> str:
    """The whole text as phonemes: phonemize() on the plain stretches, the lexicon's IPA for its words."""
    if not lexicon:
        return phonemize(text)
    pat = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(lexicon, key=len, reverse=True)) + r")\b",
                     re.IGNORECASE)
    keys = {k.lower(): v for k, v in lexicon.items()}
    out, pos = [], 0
    for m in pat.finditer(text):
        if text[pos:m.start()].strip():
            out.append(phonemize(text[pos:m.start()]).strip())
        out.append(keys[m.group(1).lower()])
        pos = m.end()
    tail = text[pos:]
    if tail.strip():
        out.append(phonemize(tail).strip() if re.search(r"\w", tail) else tail.strip())
    return " ".join(p for p in out if p).replace(" ,", ",").replace(" .", ".")


def unused_entries(texts: list[str], lexicon: dict[str, str]) -> list[str]:
    joined = " ".join(texts)
    return [k for k in lexicon if not re.search(rf"\b{re.escape(k)}\b", joined, re.IGNORECASE)]
