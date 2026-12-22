"""Voice lint for narration (prompts/voice_profile.md).

Two kinds of problem: stock model phrasing, and a script nobody is speaking in
(no question, no "you", no first person, unnamed authorities, narration copied from its quotes).
"""
import re

STOCK_WORDS = [
    "delve", "tapestry", "testament", "realm", "symphony", "unleash", "game-changer",
    "mind-blowing", "beacon", "moreover", "furthermore",
]
STOCK_SHAPES = [
    (r"\bit['’]?s not\b[^.?!]*[—,;-]\s*it['’]?s\b", "'it's not X, it's Y' reveal"),
    (r"\bwhether you['’]?re\b", "'whether you're A, B or C' construction"),
    (r"\bin a world\b", "movie-trailer opening"),
    (r"\bdeep beneath\b", "movie-trailer opening"),
]
# Stock lines of generated narration (PLAN §10, 2026-12-18; found in longform_test_atlantic_cable): each one
# reads as a template, not a person. prompts/script_generator.md lists them for the writer as well.
CLICHES = [
    (r"\bremember (?:his|her|their|this|that) name\b", "Remember his name"),
    (r"\bwhat could (?:possibly )?go wrong\b", "What could go wrong?"),
    (r"\b(?:america|britain|europe|the world|the country|the city|the nation|everyone|people) went (?:wild|crazy|mad)\b",
     "X went wild"),
    (r"\bthe (?:trouble|problem|catch|answer|culprit|reason) had a name\b", "The trouble had a name"),
    (r"\bnot bad for\b", "Not bad for..."),
    (r"(?:^|[.!?]\s+)and the (?:\w+)\?", "And the X? (a one-word question set-up)"),
    (r"\blittle did (?:he|she|they|anyone|we) know\b", "Little did they know"),
    (r"\bbuckle up\b", "Buckle up"),
    (r"\bspoiler(?: alert)?:", "Spoiler:"),
    (r"\bplot twist\b", "Plot twist"),
    (r"\bhere['’]s the (?:thing|kicker|catch|twist)\b", "Here's the thing/kicker"),
    (r"\bthe rest is history\b", "The rest is history"),
    (r"\b(?:it|this|that) changed everything\b", "It changed everything"),
    (r"\bfast[- ]forward (?:to|a few)\b", "Fast forward to"),
    (r"\bbut (?:there was|there's) (?:just )?one (?:problem|catch)\b", "But there was one problem"),
    (r"\bthe answer (?:may|might) surprise you\b", "The answer may surprise you"),
]
# Sentence rhythm: a narrator varies the length of sentences; a run of same-length sentences is a machine tell.
MONOTONY_RUN = 5          # this many sentences in a row ...
MONOTONY_SPREAD = 3       # ... within this many words of each other
MONOTONY_CV = 0.35        # or the whole episode's sentence lengths vary less than this (std / mean)
NAMELESS = re.compile(
    r"\b(?:a|one|some) (?:scientist|researcher|biologist|team|group of (?:scientists|researchers))\b"
    r"|\b(?:scientists|researchers|experts|biologists) (?:say|said|found|believe|think|discovered|were|have)\b")
SPOKEN_CITATION = re.compile(r"\b(?:from|in) (?:a|the) (?:paper|study|article) (?:in|published|from)\b")
DEFINITION_OPENING = re.compile(r"^\W*(?:the |an? )?[\w-]+(?: [\w-]+)? (?:is|are) (?:an? |the )?[\w-]+(?: [\w-]+)? (?:that|which|who)\b")
ECHO_WORDS = 6  # this many consecutive words shared with a source quote counts as copying it


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))


def echoes(narration: str, quote: str, n: int = ECHO_WORDS) -> bool:
    a, b = _words(narration), _words(quote)
    grams = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    return any(tuple(a[i:i + n]) in grams for i in range(len(a) - n + 1))


def lint_script(script: dict) -> list[str]:
    """Both kinds of lint on one script (all of an episode's blocks)."""
    return lint_blocks(script) + lint_voice(script["blocks"])


def lint_blocks(script: dict) -> list[str]:
    """Rules about each block on its own (run per chapter)."""
    problems = []
    for b in script["blocks"]:
        low = b["narration"].lower()
        tag = f"block {b['id']}"
        for w in STOCK_WORDS:
            if re.search(rf"\b{re.escape(w)}", low):
                problems.append(f"{tag}: stock word '{w}'")
        for rx, label in STOCK_SHAPES:
            if re.search(rx, low):
                problems.append(f"{tag}: {label}")
        for rx, label in CLICHES:
            if re.search(rx, low):
                problems.append(f"{tag}: cliché '{label}'; say the specific thing that happened instead")
        m = NAMELESS.search(low)
        if m:
            problems.append(f"{tag}: unnamed authority '{m.group(0)}'; name the person or the lab")
        if SPOKEN_CITATION.search(low):
            problems.append(f"{tag}: a citation read aloud; show the source on screen instead")
        if any(echoes(b["narration"], c.get("quote", "")) for c in b.get("claims", []) if not c.get("read_aloud")):
            problems.append(f"{tag}: the narration repeats its source quote; say it in your own words")
    return problems


def lint_voice(blocks: list[dict]) -> list[str]:
    """Rules about the narrator's voice over the whole episode (every chapter's blocks, in order)."""
    problems = []
    if not blocks:
        return problems
    whole = " ".join(b["narration"] for b in blocks)
    low = whole.lower().replace("’", "'")
    if DEFINITION_OPENING.search(blocks[0]["narration"].lower()):
        problems.append("the opening block: opens on a definition; open on a reaction, a question or a wrong belief")
    if "?" not in whole:
        problems.append("voice: no question anywhere; ask the viewer's objection for them")
    if not re.search(r"\byou(?:r|'re|'ve|'d)?\b", low):
        problems.append("voice: the viewer is never addressed ('you')")
    if not re.search(r"\b(?:i|i'm|i've|i'd|my|me)\b", low):
        problems.append("voice: no first person; add the narrator's reaction or opinion")
    return problems


def sentence_lengths(blocks: list[dict]) -> list[int]:
    text = " ".join(b["narration"] for b in blocks)
    return [len(_words(x)) for x in re.split(r"(?<=[.!?])\s+", text) if _words(x)]


def voice_warnings(blocks: list[dict]) -> list[str]:
    """Warnings, not errors: the rhythm of the narration (sentence lengths over the whole episode)."""
    n = sentence_lengths(blocks)
    out = []
    if len(n) >= 6:
        mean = sum(n) / len(n)
        cv = (sum((x - mean) ** 2 for x in n) / len(n)) ** 0.5 / mean
        if cv < MONOTONY_CV:
            out.append(f"voice: sentence lengths hardly vary (mean {mean:.0f} words, spread {cv:.2f} < "
                       f"{MONOTONY_CV}); mix short punches with longer sentences")
    for i in range(len(n) - MONOTONY_RUN + 1):
        run = n[i:i + MONOTONY_RUN]
        if max(run) - min(run) <= MONOTONY_SPREAD:
            out.append(f"voice: sentences {i + 1}-{i + MONOTONY_RUN} are all {min(run)}-{max(run)} words long; "
                       "break the rhythm")
            break
    return out
