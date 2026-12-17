"""Caption pages and speech spans from timed words (shared by the storyboard compiler and the mix).

Captions are short pages of 1-3 spoken words. A page that only repeats what a stamp shows at that
moment is left out. Speech spans are stretches of continuous speech; the music is turned down under them.
"""
from studio.align import Word, norm

PAGE_MAX_WORDS = 3
PAGE_MAX_CHARS = 18
PAGE_GAP_MS = 250
PAGE_TAIL_MS = 300
FILLER = {"in", "the", "a", "an", "of", "to"}  # small words that may ride along with a stamped word
STAMP_LEAD_MS = 400  # the page holding the stamped word starts a little before the stamp lands
SPEECH_GAP_MS = 450  # a shorter pause does not let the music come up


def caption_pages(words: list[Word]) -> list[dict]:
    pages: list[list[Word]] = []
    cur: list[Word] = []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        chars = sum(len(x.text) for x in cur) + len(cur) - 1
        close = (
            nxt is None
            or nxt.block_id != w.block_id
            or w.text.rstrip("\"'”)")[-1:] in ".,?!;:—"
            or nxt.start_ms - w.end_ms > PAGE_GAP_MS
            or len(cur) >= PAGE_MAX_WORDS
            or chars + 1 + len(nxt.text) > PAGE_MAX_CHARS
        )
        if close:
            pages.append(cur)
            cur = []
    out = []
    for i, page in enumerate(pages):
        end = page[-1].end_ms + PAGE_TAIL_MS
        if i + 1 < len(pages):
            end = min(end, pages[i + 1][0].start_ms)
        out.append({
            "start_ms": page[0].start_ms,
            "end_ms": max(end, page[-1].end_ms),
            "words": [{"text": w.text.replace(" —", "—"), "start_ms": w.start_ms, "end_ms": w.end_ms}
                      for w in page],
        })
    return out


def on_a_stamp(page: dict, stamps: list[tuple[int, int, set[str]]]) -> bool:
    """A caption page that only repeats what a stamp is showing at that moment is left out."""
    said = {norm(w["text"]) for w in page["words"]}
    return any(a - STAMP_LEAD_MS <= page["start_ms"] < z and said <= on and said - FILLER for a, z, on in stamps)


def speech_spans(words: list[Word]) -> list[list[int]]:
    """Stretches of continuous speech; the music is turned down under them."""
    spans: list[list[int]] = []
    for w in words:
        if spans and w.start_ms - spans[-1][1] < SPEECH_GAP_MS:
            spans[-1][1] = w.end_ms
        else:
            spans.append([w.start_ms, w.end_ms])
    return spans
