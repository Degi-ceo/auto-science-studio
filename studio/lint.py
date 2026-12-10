"""Style lint for narration: banned words and sentence shapes (prompts/voice_profile.md)."""
import re

BANNED_WORDS = [
    "delve", "tapestry", "testament", "intricate", "realm", "landscape", "symphony", "lurking",
    "unseen", "unleash", "game-changer", "mind-blowing", "beacon", "crucial", "moreover", "furthermore",
]
BANNED_SHAPES = [
    (r"(?:\bnot|n['\u2019]t) just\b", "'not just X' construction"),
    (r"\bnot only\b", "'not only X' construction"),
    (r"\bit['\u2019]?s not\b[^.?!]*[\u2014,;-]\s*it['\u2019]?s\b", "'it's not X, it's Y' construction"),
    (r"\bwhether you['\u2019]?re\b", "'whether you're A, B or C' construction"),
    (r"\bin a world\b", "movie-trailer opening"),
    (r"\bdeep beneath\b", "movie-trailer opening"),
]


def lint_script(script: dict) -> list[str]:
    problems = []
    for b in script["blocks"]:
        low = b["narration"].lower()
        for w in BANNED_WORDS:
            if re.search(rf"\b{re.escape(w)}", low):
                problems.append(f"block {b['id']}: banned word '{w}'")
        for rx, label in BANNED_SHAPES:
            if re.search(rx, low):
                problems.append(f"block {b['id']}: {label}")
    return problems
