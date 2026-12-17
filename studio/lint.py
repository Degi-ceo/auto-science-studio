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
