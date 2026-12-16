"""A first storyboard.json for a chapter, written from its script.json and the timing of its words.

    python -m studio.draft_storyboard --episode tulips --chapter ch01_bulb --world modern_dossier --draft
    python -m studio.draft_storyboard --episode axolotl --chapter ch01_paris --overwrite

What it does, all in Python and all checked by the same compiler that builds the film:

1. Timing: the recorded voice aligned to the script (audio/voice.wav, cached transcript) or, with --draft or
   without a recording, the estimate (align.estimate_words).
2. Beats of about 3.5-5.5 s, cut at sentence ends, each with the viewer's question, the picture's job, a word to
   anchor it on and a `why` for every action.
3. Content from the script only: a claimed number or year as a label, a name (a run of capitalised words), a
   key word; a claim's quote as a quote_card; a claim listing values ("four oxen (480 florins)") as a chart; a
   claimed count of 2-60 as a tally. Nothing is invented: every number on screen is one a claim backs.
4. Zones that vary from beat to beat (top_center, grid_2x1_a / b, left_half, right_half), and every 15-20 s a
   break in rhythm: a title_card where the script's section heading changes, otherwise a pull to the table.
5. A repair loop (at most MAX_ROUNDS): storyboard.check() and compile_timeline(); a collision moves the element
   to the zone the compiler suggests (or another free one), too many texts drops the second text of that beat,
   a still stretch over 4 s gets a micro-change (a new key word, or the quote or chart drawn out), and an
   action that stacks on another moves to a later word or goes. It stops at 0 errors, or exits non-zero with
   the errors left.

The draft has no real material (prints, footage, cutouts): those need a chosen file. The skill
.claude/skills/plan-storyboard/SKILL.md says how to go on: find_assets -> replace or add real material ->
direct the edit -> build_video.
"""
import argparse
import copy
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from studio import align, audio, config, episode, storyboard
from studio.align import Word, norm
from studio.script import numbers

MAX_ROUNDS = 5
PUSH_ZOOM = 1.15             # the micro push of a still stretch with nothing new to show
BEAT_MIN_MS, BEAT_MAX_MS = 3500, 5500
MERGE_BELOW_MS = 2000        # a block shorter than this joins the beat before it
BREAK_EVERY_MS = (15_000, 20_000)
QUOTE_MAX = 180
ZONE_PAIRS = [("grid_2x1_a", "grid_2x1_b"), ("left_half", "right_half"), ("top_center", "bottom_center")]
ALT_ZONES = ["grid_2x1_a", "grid_2x1_b", "left_half", "right_half", "top_center", "bottom_center", "center"]
STOP = set("""a an the and or but so of to in on at by for from with as is was were be been are it its it's this
that these those there here then than he she they we you i i'm i've i'd me my his her their our your them him us
not no yes all any some one just very really about into over out up down after before because when what which
who whom whose how why where while also only even still now said says say like well have has had do does did
done can could would should will shall may might must thing things way ways two three four five six seven
eight nine ten eleven twelve twenty thirty forty fifty hundred hundreds thousand thousands million millions
billion first second third""".split())


class DraftError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


# --- the plan (mutable while repairing) -------------------------------------------------------------

@dataclass
class El:
    id: str
    kind: str
    fields: dict              # cast fields besides id, kind, layout
    zone: str
    enter: int                # word index of its entrance
    role: str                 # key | more | quote | chart | tally | card
    why: str
    draw_at: int | None = None  # word index of a draw (quote_card, chart)


@dataclass
class Beat:
    id: str
    start: int                # word index (first word)
    end: int                  # word index after the last word
    job: str = "identify"
    question: str = ""
    heading: str = ""
    brk: str | None = None    # "card" | "pull"
    brk_why: str = ""
    els: list[El] = field(default_factory=list)
    push: tuple[int, str] | None = None   # (word index, element id): a small push in, pulled back next beat
    pull_at: int | None = None            # word index of a pull back inside this beat (when the next can't)


@dataclass
class Ctx:
    script: dict
    words: list[Word]
    duration: int
    world: dict
    fmt: str
    anchors: list[str | None]
    claimed: set[str]
    sources: set[str]

    def t(self, i: int) -> int:
        return self.words[min(i, len(self.words) - 1)].start_ms

    def dur(self, do: str) -> int:
        return self.world["motion"]["dur_ms"][do]


# --- words and anchors ------------------------------------------------------------------------------

def anchors_for(words: list[Word]) -> list[str | None]:
    """An anchor ("block:word#n") for every word that resolves back to itself, else None."""
    seen: dict[tuple[int, str], int] = {}
    out: list[str | None] = []
    for i, w in enumerate(words):
        tok = norm(w.text)
        n = seen.get((w.block_id, tok), 0) + 1
        seen[(w.block_id, tok)] = n
        text = re.sub(r"[#:]", "", w.text.strip(".,;:!?\"'()[]—“”‘’"))
        a = f"{w.block_id}:{text}" + (f"#{n}" if n > 1 else "")
        ok = tok and text and n <= 9 and storyboard.find_anchor(a, words) == i
        out.append(a if ok else None)
    return out


def _ends_sentence(w: Word) -> bool:
    return w.text.rstrip("\"'”’)").endswith((".", "?", "!"))


def split_beats(ctx: Ctx) -> list[Beat]:
    """Beats of BEAT_MIN-BEAT_MAX ms, cut after a sentence (or a comma when a sentence runs long), new at each
    block unless the block is very short."""
    words, beats = ctx.words, []
    start = 0
    for i, w in enumerate(words):
        last = i + 1 == len(words)
        nxt = None if last else words[i + 1]
        length = (nxt.start_ms if nxt else ctx.duration) - ctx.t(start)
        block_ends = nxt is not None and nxt.block_id != w.block_id
        if last:
            cut = True
        elif block_ends:
            cut = length >= MERGE_BELOW_MS
        elif length >= BEAT_MIN_MS and _ends_sentence(w):
            cut = True
        elif length >= BEAT_MAX_MS and (w.text.endswith((",", ";", ":", "—")) or length >= BEAT_MAX_MS + 1500):
            cut = True
        else:
            cut = False
        if not cut or i < start:
            continue
        if ctx.anchors[start] is None and not beats:
            continue
        if ctx.anchors[start] is None:      # no anchor at the start: join the beat before
            beats[-1].end = i + 1
        else:
            beats.append(Beat(f"beat{len(beats) + 1:02d}", start, i + 1))
        # the next beat starts on the first word with an anchor (an unanchorable "He" stays behind)
        nxt_start = next((k for k in range(i + 1, min(i + 4, len(words)))
                          if ctx.anchors[k] is not None and words[k].block_id == words[i + 1].block_id), i + 1) \
            if not last else i + 1
        if nxt_start > i + 1:
            beats[-1].end = nxt_start
        start = nxt_start
    if start < len(words) and beats:
        beats[-1].end = len(words)
    return beats


# --- what to show -----------------------------------------------------------------------------------

def _clean(tok: str) -> str:
    return tok.strip(".,;:!?\"'()[]—“”‘’").replace("’", "'")


def key_phrases(ctx: Ctx, b: Beat, used: set[str]) -> list[tuple[int, str, str]]:
    """(word index, label text, kind of phrase) for a beat, best first: a claimed number, a name, a key word."""
    out: list[tuple[int, str, str]] = []
    ws = ctx.words
    for i in range(b.start, b.end):
        tok = _clean(ws[i].text)
        nums = numbers(tok)
        if nums and nums <= ctx.claimed and tok.lower() not in used:
            out.append((i, tok, "number"))
    i = b.start
    while i < b.end:
        tok = _clean(ws[i].text)
        sentence_start = i == 0 or _ends_sentence(ws[i - 1]) or ws[i - 1].block_id != ws[i].block_id
        if tok[:1].isupper() and not sentence_start and tok.lower() not in STOP and not numbers(tok):
            j, run = i, []
            while j < b.end and len(run) < 3:
                t2 = _clean(ws[j].text)
                if not (t2[:1].isupper() and t2.lower() not in STOP) or numbers(t2):
                    break
                run.append(t2)
                if ws[j].text.rstrip().endswith((",", ".", "?", "!", ";", ":")):
                    j += 1
                    break
                j += 1
            text = " ".join(run)
            if text.lower() not in used and len(text) <= 24:
                out.append((i, text, "name"))
            i = max(j, i + 1)
            continue
        i += 1
    content = [(i, _clean(ws[i].text)) for i in range(b.start, b.end)]
    content = [(i, t) for i, t in content if len(t) >= 6 and t.lower() not in STOP and t.isalpha()
               and t.lower() not in used]
    content.sort(key=lambda x: (-len(x[1]), x[0]))
    out += [(i, t.lower(), "word") for i, t in content[:3]]
    return [(i, t, k) for i, t, k in out if ctx.anchors[i] is not None and not storyboard._is_text(t)]


def chart_from(claim: dict, ctx: Ctx) -> dict | None:
    """A claim listing values, "four fat oxen (480 florins), eight fat swine (240)", as a bar chart."""
    pts = re.findall(r"([A-Za-z][A-Za-z ]{2,22}?)\s*\((\d[\d,]*)(?:\s+([a-z]+))?\)", claim["text"])
    if len(pts) < 3:
        return None
    unit = next((u for _, _, u in pts if u), "")
    points = []
    for label, value, _ in pts[:8]:
        v = value.replace(",", "")
        label = re.sub(r"^(and|or|of|with|included|including)\s+", "", label.strip(), flags=re.I)
        if v not in ctx.claimed or numbers(label) - ctx.claimed or not label or len(label) > 24:
            return None
        points.append({"label": label, "value": int(v)})
    chart = {"type": "bar", "points": points}
    if unit and len(unit) <= 24:
        chart["unit"] = unit
    return chart


def quote_of(claim: dict) -> str | None:
    """The claim's quote, cut at a word to fit a card (still word for word from the source)."""
    q = " ".join((claim.get("quote") or "").split())
    if len(q) < 8:
        return None
    if len(q) > QUOTE_MAX:
        q = q[:QUOTE_MAX].rsplit(" ", 1)[0].rstrip(",;:")
    return q


def _question(ctx: Ctx, b: Beat, label: str | None, kind: str = "name") -> str:
    text = " ".join(w.text for w in ctx.words[b.start:b.end])
    if b.job == "question":
        q = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip().endswith("?")]
        if q:
            return q[0][:80] if len(q[0]) >= 4 else "What is the question?"
    ident = (f"Who or what is {label}?" if kind == "name" else
             f"Why does '{label}' matter here?" if kind == "word" else
             f"What does {label} mark?" if kind == "number" else "What are we looking at?") if label else \
        "What are we looking at?"
    return {"identify": ident,
            "prove": "How do we know?",
            "consequence": "What happened next?",
            "question": "What is the question?"}[b.job][:80]


def plan(ctx: Ctx) -> list[Beat]:
    """The first plan: beats, their content, zones and breaks."""
    beats = split_beats(ctx)
    used: set[str] = set()
    blocks = {b["id"]: b for b in ctx.script["blocks"]}
    claims_left = {bid: list(b.get("claims", [])) for bid, b in blocks.items()}
    last_break = 0
    last_heading = None
    pair_i = 0
    for n, b in enumerate(beats):
        block = blocks[ctx.words[b.start].block_id]
        b.heading = block.get("chapter", "")
        start_t, end_t = ctx.t(b.start), (ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration)
        zones = ZONE_PAIRS[pair_i % len(ZONE_PAIRS)]
        pair_i += 1
        first = b.start                              # word the first element enters on
        # a break in rhythm every 15-20 s: a title card where the section changes, otherwise a pull
        since = start_t - last_break
        heading_changes = n > 0 and b.heading and b.heading != last_heading
        if n > 0 and (heading_changes and since >= BREAK_EVERY_MS[0] // 2 or since >= BREAK_EVERY_MS[1]
                      or (since >= BREAK_EVERY_MS[0] and heading_changes)):
            title = b.heading.upper()
            hold = ctx.world["title_card"]["hold_ms"]["portrait" if ctx.fmt == "short_9x16" else "landscape"]
            wait = ctx.dur("enter") + hold
            if heading_changes and len(title.split()) <= storyboard.TITLE_WORDS and \
                    not (numbers(title) - ctx.claimed) and end_t - start_t >= wait + 1500:
                b.brk, b.brk_why = "card", f"a new part of the story: {b.heading}"
                b.els.append(El(f"{b.id}_card", "title_card", {"title": title}, "", b.start, "card",
                                b.brk_why))
                first = _word_at(ctx, b, start_t + wait)
            elif end_t - start_t >= max(ctx.dur("pull"), storyboard.STACK_MS) + 1500:
                b.brk, b.brk_why = "pull", "a breath between ideas: back to the whole table"
                first = _word_at(ctx, b, start_t + max(ctx.dur("pull"), storyboard.STACK_MS))
            if b.brk:
                last_break = start_t
        last_heading = b.heading or last_heading
        if first is None:
            continue
        # content: a chart, a quote or a tally from this block's claims, else key phrases
        phrases = key_phrases(ctx, b, used)
        main: El | None = None
        main_kind = "name"
        claims = claims_left.get(block["id"], [])
        long_enough = end_t - ctx.t(first) >= 3000
        for c in list(claims):
            chart = chart_from(c, ctx)
            if chart and long_enough:
                main = El(f"{b.id}_chart", "chart", {"chart": chart}, zones[0], first, "chart",
                          "the values the source lists, as they are read out")
            elif c.get("source_id") in ctx.sources and quote_of(c) and long_enough and \
                    not any(k == "number" for _, _, k in phrases) and len(claims) >= 1 and n % 2 == 1:
                main = El(f"{b.id}_quote", "quote_card", {"quote": quote_of(c), "source_id": c["source_id"]},
                          "center", first, "quote", "the source says it in its own words")
            if main:
                claims.remove(c)
                break
        if main is None:
            tally = next(((i, int(t)) for i, t, k in phrases if k == "number" and t.isdigit()
                          and 2 <= int(t) <= 60), None)
            if tally:
                main = El(f"{b.id}_tally", "tally", {"count": tally[1]}, zones[0], max(first, tally[0]), "tally",
                          f"{tally[1]}: a number to keep, counted out")
                used.add(str(tally[1]))
        if main is None and phrases:
            i, text, kind = phrases[0]
            main_kind = kind
            main = El(f"{b.id}_key", "label", {"text": text, "style": "name"}, zones[0], max(first, i), "key",
                      {"number": "the number lands on its word", "name": "the name, as it is said",
                       "word": "the word the sentence turns on"}[kind])
            used.add(text.lower())
        if main is None:                         # nothing named or claimed: the longest plain word
            plain = [p for p in _plain_words(ctx, b, used) if p[0] >= first]
            if plain:
                i, text, kind = max(plain, key=lambda p: (len(p[1]), -p[0]))
                main_kind = kind
                main = El(f"{b.id}_key", "label", {"text": text, "style": "name"}, zones[0], i, "key",
                          "the word the sentence turns on")
                used.add(text)
        if main is None:
            continue
        if main.enter < first:
            main.enter = first
        b.els.append(main)
        # a second thing mid-beat (a key word or name), or the quote / chart drawn out
        mid_t = (ctx.t(main.enter) + end_t) // 2
        if main.kind in ("quote_card", "chart"):
            main.draw_at = _word_at(ctx, b, max(mid_t - 600, ctx.t(main.enter) + storyboard.STACK_MS + 100))
        else:
            rest = [(i, t, k) for i, t, k in key_phrases(ctx, b, used)
                    if ctx.t(i) >= ctx.t(main.enter) + max(ctx.dur("enter"), storyboard.STACK_MS) + 100]
            if rest:
                i, text, kind = min(rest, key=lambda r: abs(ctx.t(r[0]) - mid_t))
                b.els.append(El(f"{b.id}_more", "label", {"text": text, "style": "name"}, zones[1], i, "more",
                                "the next name or word, as it is said"))
                used.add(text.lower())
        label = next((e.fields.get("text") for e in b.els if e.kind == "label"), None)
        b.job = ("prove" if main.kind in ("quote_card", "chart", "tally") or main.role == "key"
                 and any(k == "number" for _, t, k in phrases if t == main.fields.get("text")) else
                 "question" if "?" in " ".join(w.text for w in ctx.words[b.start:b.end]) else
                 "identify" if n == 0 or main.role == "key" else "consequence")
        b.question = _question(ctx, b, label, main_kind if main.role == "key" else "name")
    for b in beats:
        if not b.question:
            b.job = "question" if "?" in " ".join(w.text for w in ctx.words[b.start:b.end]) else "consequence"
            b.question = _question(ctx, b, None)
    return beats


def _word_at(ctx: Ctx, b: Beat, t: int) -> int | None:
    """The first word of the beat with an anchor at or after `t`, or None."""
    for i in range(b.start, b.end):
        if ctx.t(i) >= t and ctx.anchors[i] is not None:
            return i
    return None


# --- the plan as storyboard.json --------------------------------------------------------------------

def render(beats: list[Beat], ctx: Ctx, world_id: str) -> dict:
    cast, out_beats = [], []
    on_table: list[El] = []
    for n, b in enumerate(beats):
        actions = []
        a0 = ctx.anchors[b.start]
        for e in on_table:                           # clear the table for the next question
            if e.kind != "title_card":
                actions.append({"at": a0, "do": "exit", "on": e.id, "why": "it has done its job; next question",
                                "dur": 0})
        on_table = []
        if b.brk == "pull":
            actions.append({"at": a0, "do": "pull", "why": b.brk_why})
        for e in b.els:
            el = {"id": e.id, "kind": e.kind, **e.fields}
            if e.kind != "title_card":
                el["layout"] = {"zone": e.zone}
            cast.append(el)
            actions.append({"at": ctx.anchors[e.enter], "do": "enter", "on": e.id, "why": e.why})
            if e.draw_at is not None:
                actions.append({"at": ctx.anchors[e.draw_at], "do": "draw", "on": e.id,
                                "why": "drawn out while it is read", "dur": _fit_dur(ctx, b, e.draw_at, "draw")})
            on_table.append(e)
        if b.push:
            actions.append({"at": ctx.anchors[b.push[0]], "do": "push", "on": b.push[1], "zoom": PUSH_ZOOM,
                            "why": "a small push in: the eye stays on what is being said",
                            "dur": _fit_dur(ctx, b, b.push[0], "push")})
        if b.pull_at is not None:
            actions.append({"at": ctx.anchors[b.pull_at], "do": "pull", "why": "back to the whole table",
                            "dur": _fit_dur(ctx, b, b.pull_at, "pull")})
        beat = {"id": b.id, "at": a0, "question": b.question, "job": b.job, "actions": actions}
        if b.brk == "card" and n > 0:
            beat["cut"] = {"why": "question_changes", "note": b.heading[:60]}
        out_beats.append(beat)
    return {"version": 1,
            "world": {"id": world_id, "why": "drafted by studio.draft_storyboard: replace with the world's reason"},
            "opening": {"set": "light", "camera": {"on": "table", "fit": "whole"}},
            "cast": cast, "beats": out_beats}


def _fit_dur(ctx: Ctx, b: Beat, i: int, do: str) -> int:
    """The world's duration of `do`, shortened to land before the next beat."""
    end_t = ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration
    return max(300, min(ctx.dur(do), end_t - ctx.t(i) - 100))


# --- repairs ------------------------------------------------------------------------------------------

def _el(beats: list[Beat], eid: str) -> tuple[Beat, El] | None:
    for b in beats:
        for e in b.els:
            if e.id == eid:
                return b, e
    return None


def _beat_at(beats: list[Beat], ctx: Ctx, t: float) -> Beat:
    for b in beats:
        end_t = ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration
        if ctx.t(b.start) <= t < end_t:
            return b
    return beats[-1]


def repair(beats: list[Beat], ctx: Ctx, errors: list[str], used: set[str]) -> list[str]:
    """Change the plan for each error it knows; return the errors it could not act on."""
    left = []
    for err in errors:
        m = re.search(r"'([a-z0-9_]+)' and '([a-z0-9_]+)' overlap.*?(?:try layout zone '([a-z0-9_]+)' for "
                      r"'([a-z0-9_]+)')?$", err)
        if m:
            a, b_, zone, who = m.groups()
            target = who or a
            found = _el(beats, target)
            if found:
                _, e = found
                if zone:
                    e.zone = zone
                else:
                    alts = [z for z in ALT_ZONES if z != e.zone]
                    e.zone = alts[(ALT_ZONES.index(e.zone) if e.zone in ALT_ZONES else 0) % len(alts)]
                continue
        m = re.search(r"^([\d.]+)s: \d+ texts on screen at once", err)
        if m:
            b = _beat_at(beats, ctx, float(m.group(1)) * 1000)
            more = [e for e in b.els if e.role == "more"]
            if more:
                b.els.remove(more[0])
                continue
        m = re.search(r"^([\d.]+)-([\d.]+)s: nothing changes on screen", err)
        if m:
            a0, b0 = float(m.group(1)) * 1000, float(m.group(2)) * 1000
            if _micro_change(beats, ctx, (a0 + b0) / 2, a0, used):
                continue
        m = re.search(r"beat '(\w+)': \w+ on '([a-z0-9_]+)' at ([\d.]+)s starts while", err)
        if m:
            found = _el(beats, m.group(2))
            if found:
                b, e = found
                later = _word_at(ctx, b, ctx.t(e.enter) + storyboard.STACK_MS + 50)
                if e.role in ("more",) or later is None:
                    b.els.remove(e)
                else:
                    e.enter = later
                continue
        m = re.search(r"beat '(\w+)' (\w+) at '([^']+)' is still moving", err)
        if m:
            b = next((x for x in beats if x.id == m.group(1)), None)
            if b:
                for e in list(b.els):
                    if e.role == "more" and ctx.anchors[e.enter] == m.group(3):
                        b.els.remove(e)
                        break
                else:
                    for e in b.els:
                        if e.draw_at is not None and ctx.anchors[e.draw_at] == m.group(3):
                            e.draw_at = None
                continue
        left.append(err)
    return left


def _micro_change(beats: list[Beat], ctx: Ctx, mid: float, a0: float, used: set[str]) -> bool:
    """A small change in a still stretch: a new key word in a free zone, or a quote / chart drawn out."""
    b = _beat_at(beats, ctx, mid)
    for e in b.els:
        if e.kind in ("quote_card", "chart") and e.draw_at is None:
            e.draw_at = _word_at(ctx, b, max(mid - 400, ctx.t(e.enter) + storyboard.STACK_MS + 100))
            if e.draw_at is not None:
                return True
    texts = [e for e in b.els if e.kind in storyboard.TEXT_KINDS]
    if len(texts) >= storyboard.MAX_TEXTS or any(e.kind in ("quote_card", "title_card") for e in b.els):
        return _micro_push(beats, ctx, b, mid)
    busy = {e.zone for e in b.els}
    zone = next((z for pair in ZONE_PAIRS for z in pair if z not in busy), None)
    room = max(ctx.dur("enter"), storyboard.STACK_MS) + 100
    moments = [ctx.t(e.enter) for e in b.els] + [ctx.t(e.draw_at) for e in b.els if e.draw_at is not None]
    if b.brk:                                    # the pull or the title card at the start of the beat
        moments.append(ctx.t(b.start) + max(ctx.dur("pull"), ctx.dur("enter")))
    end_t = ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration
    for i, text, _ in sorted(key_phrases(ctx, b, used) + _plain_words(ctx, b, used),
                             key=lambda r: abs(ctx.t(r[0]) - mid)):
        t = ctx.t(i)
        if zone and t >= a0 and t + ctx.dur("enter") < end_t and all(abs(t - m) >= room for m in moments):
            b.els.append(El(f"{b.id}_more{len(b.els)}", "label", {"text": text, "style": "name"}, zone, i, "more",
                            "the next word that matters, as it is said"))
            used.add(text.lower())
            return True
    return _micro_push(beats, ctx, b, mid)


def _plain_words(ctx: Ctx, b: Beat, used: set[str]) -> list[tuple[int, str, str]]:
    """Any content word of 4+ letters, for a still stretch with no name, number or long word left."""
    out = []
    for i in range(b.start, b.end):
        t = _clean(ctx.words[i].text)
        if len(t) >= 4 and t.isalpha() and t.lower() not in STOP and t.lower() not in used and ctx.anchors[i]:
            out.append((i, t.lower(), "word"))
    return out


def _micro_push(beats: list[Beat], ctx: Ctx, b: Beat, mid: float) -> bool:
    """A small push in on what is on the table, pulled back at the start of the next beat (whose entrances
    wait for the pull)."""
    if b.push or not b.els:
        return False
    n = beats.index(b)
    nxt = beats[n + 1] if n + 1 < len(beats) else None
    gap = max(ctx.dur("pull"), storyboard.STACK_MS) + 50
    on = next((e for e in reversed(b.els) if e.kind != "title_card"), None)
    if on is None:
        return False
    after = max(ctx.t(e.enter) for e in b.els) + max(ctx.dur("enter"), storyboard.STACK_MS) + 50
    i = _word_at(ctx, b, max(mid - 300, after))
    if i is None:
        return False
    end_t = ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration
    later = None
    if nxt is not None and nxt.brk != "pull":
        later = _word_at(ctx, nxt, ctx.t(nxt.start) + gap)
        if nxt.brk == "card" or (nxt.els and later is None):
            # the next beat cannot open with the pull: push and pull back inside this beat, if there is room
            i = _word_at(ctx, b, after)
            back = None if i is None else _word_at(ctx, b, ctx.t(i) + max(ctx.dur("push"), storyboard.STACK_MS) + 50)
            if back is None or ctx.t(back) + ctx.dur("pull") > end_t - 100:
                return False
            b.push, b.pull_at = (i, on.id), back
            return True
    b.push = (i, on.id)
    if nxt is not None and nxt.brk != "pull":
        nxt.brk, nxt.brk_why = "pull", "back to the whole table after the push in"
        for e in nxt.els:
            if ctx.t(e.enter) < ctx.t(nxt.start) + gap:
                e.enter = later
    return True


# --- driver -------------------------------------------------------------------------------------------

def draft(script: dict, words: list[Word], duration: int, world_id: str, fmt: str,
          rounds: int = MAX_ROUNDS, log=print) -> tuple[dict, dict]:
    """Plan, then check and compile up to `rounds` times, repairing between. Returns (storyboard, timeline).
    Raises DraftError with the errors left."""
    world = storyboard.load_world(world_id)
    ctx = Ctx(script, words, duration, world, fmt, anchors_for(words), storyboard._claimed_numbers(script),
              {s["id"] for s in script.get("sources", [])})
    beats = plan(ctx)
    used = {e.fields.get("text", "").lower() for b in beats for e in b.els}
    errors: list[str] = []
    for n in range(1, rounds + 1):
        sb = render(beats, ctx, world_id)
        wd, errors = storyboard.check(sb, script)
        if not errors:
            try:
                tl, _ = storyboard.compile_timeline(sb, wd, script, words, {}, duration, None, True, fmt)
                log(f"[draft] round {n}: 0 errors ({len(sb['beats'])} beats, {len(sb['cast'])} elements)")
                return sb, tl
            except storyboard.StoryboardError as e:
                errors = e.errors
        log(f"[draft] round {n}: {len(errors)} errors" + ("; repairing" if n < rounds else ""))
        if n == rounds:
            break
        left = repair(beats, ctx, errors, used)
        if len(left) == len(errors):
            break                                    # nothing it knows how to fix
    raise DraftError(errors)


def timing(ch: episode.Chapter, fmt: str, use_estimate: bool) -> tuple[list[Word], int, str]:
    """Word times: the aligned recording when there is one (and not use_estimate), else the estimate."""
    voice = None if use_estimate else ch.voice_source()
    if voice:
        wav = ch.dir / "audio" / "voice.wav"
        audio.normalize_voice(voice, wav, tighten=config.FORMATS[fmt]["tighten_pauses"])
        words, _ = align.align(ch.view, wav)
        return words, max(audio.duration_ms(wav), words[-1].end_ms + 300), "aligned voice"
    words = align.script_words(ch.view)
    return words, align.estimate_words(words), "estimated (no recording or --draft)"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--world", default="naturalist_table", help="worlds/<id>.json (naturalist_table, modern_dossier)")
    ap.add_argument("--format", choices=sorted(config.FORMATS), help="frame format (default: the episode's)")
    ap.add_argument("--draft", action="store_true", help="estimate word times instead of aligning the recording")
    ap.add_argument("--overwrite", action="store_true", help="replace an existing storyboard.json")
    ap.add_argument("--out", help="write here instead of the chapter's storyboard.json")
    args = ap.parse_args(argv)

    ep_dir = config.EPISODES_DIR / args.episode if not Path(args.episode).is_dir() else Path(args.episode)
    try:
        ep = episode.load_episode(ep_dir, draft=True)
        ch = ep.chapter(args.chapter)
    except (episode.EpisodeError, FileNotFoundError) as e:
        sys.exit(f"[ERROR] {e}")
    out = Path(args.out) if args.out else ch.dir / "storyboard.json"
    if out.exists() and not args.overwrite:
        sys.exit(f"[ERROR] {out} exists; pass --overwrite to replace it, or --out to write elsewhere")
    fmt = args.format or ep.format
    words, duration, how = timing(ch, fmt, args.draft)
    print(f"[draft] {ch.id}: {len(words)} words, {duration / 1000:.1f}s ({how}), world {args.world}, {fmt}")
    try:
        sb, tl = draft(ch.view, words, duration, args.world, fmt)
    except (DraftError, storyboard.StoryboardError) as e:
        print("[ERROR] the draft still breaks the plan rules after repairs:", file=sys.stderr)
        for x in e.errors:
            print(f"  - {x}", file=sys.stderr)
        sys.exit(1)
    out.write_text(json.dumps(sb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    kinds: dict[str, int] = {}
    for el in sb["cast"]:
        kinds[el["kind"]] = kinds.get(el["kind"], 0) + 1
    print(f"[draft] wrote {out}: {len(sb['beats'])} beats; "
          + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())))
    print("[draft] next: real material (python -m studio.find_assets), then direct the edit "
          "(.claude/skills/plan-storyboard/SKILL.md)")


if __name__ == "__main__":
    main()
