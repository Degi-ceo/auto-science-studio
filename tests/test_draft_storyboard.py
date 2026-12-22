"""studio.draft_storyboard: a first storyboard from a chapter's script, checked by the real compiler. Offline:
word times are the estimate (align.estimate_words), no recording, no network."""
import json
import shutil

import pytest

from studio import align, config, draft_storyboard as ds, episode, storyboard
from studio.script import numbers

CHAPTERS = [("tulips", "ch01_bulb"), ("tulips", "ch02_archives"), ("axolotl", "ch01_paris"),
            ("axolotl", "ch02_metamorphosis")]


def _chapter(ep_id, ch_id):
    """A real chapter as storyboard material. The source-quality gate (require_quote_for_numbers) is off here:
    south_sea_1720 still has share prices on a source without a quote, which validate rightly stops, and these
    tests are about beats and pictures, not sources (test_script covers the gate)."""
    real = episode.domains.load_domain

    def lenient(name):
        dom = real(name)
        dom["verification"]["require_quote_for_numbers"] = False
        return dom
    episode.domains.load_domain = lenient
    try:
        ep = episode.load_episode(config.EPISODES_DIR / ep_id, draft=True)
    finally:
        episode.domains.load_domain = real
    ch = ep.chapter(ch_id)
    words = align.script_words(ch.view)
    return ep, ch, words, align.estimate_words(words)


def _ctx(view, words, duration, world="modern_dossier", fmt="long_16x9"):
    return ds.Ctx(view, words, duration, storyboard.load_world(world), fmt, ds.anchors_for(words),
                  storyboard._claimed_numbers(view), {s["id"] for s in view.get("sources", [])})


@pytest.mark.parametrize("ep_id,ch_id", CHAPTERS)
@pytest.mark.parametrize("world,fmt", [("modern_dossier", "long_16x9"), ("naturalist_table", "short_9x16")])
def test_a_draft_passes_check_and_compiles(ep_id, ch_id, world, fmt):
    _, ch, words, duration = _chapter(ep_id, ch_id)
    sb, tl = ds.draft(ch.view, words, duration, world, fmt, log=lambda *_: None)
    wd, errors = storyboard.check(sb, ch.view)
    assert errors == []
    # raises on AABB etc.; the empty-table rule is not met by drafts yet (PLAN §10, 2026-12-17): the draft
    # lists those stretches for the author instead
    tl2, _ = storyboard.compile_timeline(sb, wd, ch.view, words, {}, duration, None, True, fmt, empty_limit_ms=None,
                                         bare_still_ms=None, text_only_ms=None)
    assert tl2["beats"] == tl["beats"]
    # every action says why; every beat has a question and a job
    for b in sb["beats"]:
        assert b["question"] and b["job"] in storyboard.JOBS
        assert all(a.get("why") for a in b["actions"])


def test_beats_have_the_planned_length_and_vary_their_zones():
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    ctx = _ctx(ch.view, words, duration)
    beats = ds.split_beats(ctx)
    lengths = [((ctx.t(b.end) if b.end < len(words) else duration) - ctx.t(b.start)) for b in beats]
    inner = lengths[:-1]
    assert sum(ds.BEAT_MIN_MS - 1500 <= n <= ds.BEAT_MAX_MS + 2500 for n in inner) >= 0.8 * len(inner)
    assert all(ctx.anchors[b.start] for b in beats)
    sb, _ = ds.draft(ch.view, words, duration, "modern_dossier", "long_16x9", log=lambda *_: None)
    zones = {el["layout"]["zone"] for el in sb["cast"] if "layout" in el}
    assert len(zones) >= 3


def test_a_break_in_rhythm_comes_every_15_to_20_seconds():
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    sb, tl = ds.draft(ch.view, words, duration, "modern_dossier", "long_16x9", log=lambda *_: None)
    starts = {b["id"]: b["start_ms"] for b in tl["beats"]}
    breaks = [starts[b["id"]] for b in sb["beats"]
              if any(a["do"] == "pull" for a in b["actions"])
              or any(c["kind"] == "title_card" for c in sb["cast"] if c["id"].startswith(b["id"] + "_"))]
    assert breaks
    marks = [0] + breaks + [duration]
    assert max(b - a for a, b in zip(marks, marks[1:])) <= ds.BREAK_EVERY_MS[1] + ds.BEAT_MAX_MS + 3000


def test_claims_become_quote_cards_and_charts_and_numbers_are_claimed():
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    sb, _ = ds.draft(ch.view, words, duration, "modern_dossier", "long_16x9", log=lambda *_: None)
    kinds = {c["kind"] for c in sb["cast"]}
    assert "quote_card" in kinds
    quotes = {" ".join(c["quote"].split()) for b in ch.view["blocks"] for c in b.get("claims", []) if c.get("quote")}
    for el in sb["cast"]:
        if el["kind"] == "quote_card":
            assert any(q.startswith(el["quote"]) for q in quotes)      # word for word from the source
    claimed = storyboard._claimed_numbers(ch.view)
    for el in sb["cast"]:
        if el["kind"] == "label":
            assert numbers(el["text"]) <= claimed


def test_chart_from_a_claim_listing_values():
    view = {"blocks": [{"id": 1, "text": "x", "claims": [{"text": "four oxen (480 florins), eight swine "
                                                          "(240 florins), twelve sheep (120 florins)", "quote": "q"}]}]}
    claim = view["blocks"][0]["claims"][0]
    ctx = _ctx(view, [], 1000)
    ctx.claimed = {"480", "240", "120"}
    chart = ds.chart_from(claim, ctx)
    assert chart and [p["value"] for p in chart["points"]] == [480, 240, 120]
    assert chart["unit"] == "florins"
    ctx.claimed = {"480", "240"}
    assert ds.chart_from(claim, ctx) is None      # an unclaimed value: no chart


def test_quote_of_cuts_at_a_word():
    q = ds.quote_of({"quote": "word " * 80})
    assert len(q) <= ds.QUOTE_MAX and not q.endswith(" ")
    assert ds.quote_of({"quote": "short"}) is None


def _planned(world="modern_dossier"):
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    ctx = _ctx(ch.view, words, duration, world)
    return ctx, ds.plan(ctx)


def test_repair_moves_an_element_to_the_zone_the_compiler_suggests():
    ctx, beats = _planned()
    b = next(b for b in beats if len([e for e in b.els if e.kind == "label"]) == 2)
    a, c = [e for e in b.els if e.kind == "label"]
    err = f"beat '{b.id}' at 3.10s: '{a.id}' and '{c.id}' overlap by 40x20 px; try layout zone 'top_center' for '{c.id}'"
    assert ds.repair(beats, ctx, [err], set()) == []
    assert c.zone == "top_center"
    err = f"beat '{b.id}' at 3.10s: '{a.id}' and '{c.id}' overlap by 40x20 px"
    before = a.zone
    assert ds.repair(beats, ctx, [err], set()) == []
    assert a.zone != before


def test_repair_drops_a_second_text_and_fixes_a_still_stretch():
    ctx, beats = _planned()
    b = next(b for b in beats if any(e.role == "more" for e in b.els))
    t = (ctx.t(b.start) + 200) / 1000
    assert ds.repair(beats, ctx, [f"{t:.1f}s: 3 texts on screen at once (limit 2)"], set()) == []
    assert not any(e.role == "more" for e in b.els)
    # a still stretch in that beat: a new label in a free zone, or a micro push
    end = ctx.t(b.end) if b.end < len(ctx.words) else ctx.duration
    a0, b0 = ctx.t(b.start) / 1000, end / 1000
    left = ds.repair(beats, ctx, [f"{a0:.1f}-{b0:.1f}s: nothing changes on screen for {b0 - a0:.1f}s (limit 4s)"],
                     set())
    assert left == [] and (any(e.role == "more" for e in b.els) or b.push)


def test_micro_push_is_pulled_back_at_the_next_beat():
    ctx, beats = _planned()
    n, b = next((n, b) for n, b in enumerate(beats[:-1]) if b.els and beats[n + 1].brk is None
                and not b.push and beats[n + 1].brk != "card")
    assert ds._micro_push(beats, ctx, b, (ctx.t(b.start) + ctx.t(b.end)) / 2)
    nxt = beats[n + 1]
    assert nxt.brk == "pull"
    sb = ds.render(beats, ctx, "modern_dossier")
    acts = {x["id"]: x["actions"] for x in sb["beats"]}
    assert any(a["do"] == "push" and a["zoom"] == ds.PUSH_ZOOM for a in acts[b.id])
    assert any(a["do"] == "pull" for a in acts[nxt.id])


def test_unrepairable_errors_raise_a_draft_error(monkeypatch):
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    monkeypatch.setattr(storyboard, "check", lambda sb, script: (None, ["something it cannot fix"]))
    with pytest.raises(ds.DraftError) as e:
        ds.draft(ch.view, words, duration, "modern_dossier", "long_16x9", log=lambda *_: None)
    assert e.value.errors == ["something it cannot fix"]


def test_cli_writes_a_draft_and_never_overwrites_without_asking(tmp_path, capsys):
    shutil.copytree(config.EPISODES_DIR / "tulips", tmp_path / "tulips",
                    ignore=shutil.ignore_patterns("output", "audio", "voiceover*"))
    sb_path = tmp_path / "tulips" / "chapters" / "ch01_bulb" / "storyboard.json"
    original = sb_path.read_text()
    with pytest.raises(SystemExit) as e:
        ds.main(["--episode", str(tmp_path / "tulips"), "--chapter", "ch01_bulb", "--draft"])
    assert "exists" in str(e.value.code) and sb_path.read_text() == original
    out = tmp_path / "draft.json"
    ds.main(["--episode", str(tmp_path / "tulips"), "--chapter", "ch01_bulb", "--draft",
             "--world", "modern_dossier", "--out", str(out)])
    sb = json.loads(out.read_text())
    assert sb["world"]["id"] == "modern_dossier" and sb["beats"]
    ds.main(["--episode", str(tmp_path / "tulips"), "--chapter", "ch01_bulb", "--draft", "--overwrite"])
    assert sb_path.read_text() != original
    assert "0 errors" in capsys.readouterr().out


def test_claims_without_a_quote_are_fine_where_the_domain_needs_none():
    """essay / editorial: a claim may have no quote; its numbers still count as claimed, and a draft builds."""
    _, ch, words, duration = _chapter("tulips", "ch01_bulb")
    view = {**ch.view, "blocks": [{**b, "claims": [{k: v for k, v in c.items() if k != "quote"}
                                                    for c in b.get("claims", [])]} for b in ch.view["blocks"]]}
    assert "1559" in storyboard._claimed_numbers(view)
    sb, _ = ds.draft(view, words, duration, "modern_dossier", "long_16x9", log=lambda *_: None)
    assert not any(c["kind"] == "quote_card" for c in sb["cast"])      # no quote, no quote card


# --- --fetch-candidates: real material for some beats, with a fake finder (no network) ---------------

def _fake_finder(calls, film_s=600.0):
    def find(query, provider):
        calls.append((query, provider))
        if provider == "archive":
            return ds.Candidate({"type": "archive_video", "target": "WhatMake1952"}, "footage", "What Makes Us Tick, 1952",
                                "Sutherland", "Public Domain", "https://archive.org/details/WhatMake1952", 640, 480,
                                film_s)
        if provider == "met":
            return ds.Candidate({"type": "met_object", "target": "436121"}, "print", "Tulips · Unknown artist",
                                "Unknown artist", "CC0", "https://www.metmuseum.org/art/collection/search/436121")
        return None
    return find


@pytest.mark.parametrize("ep_id,ch_id", [("tulips", "ch01_bulb"), ("south_sea_1720", "ch01_monument")])
@pytest.mark.parametrize("fmt", ["long_16x9", "short_9x16"])
def test_candidates_replace_bare_key_words_every_few_beats_and_still_compile(ep_id, ch_id, fmt):
    _, ch, words, duration = _chapter(ep_id, ch_id)
    calls = []
    sb, _ = ds.draft(ch.view, words, duration, "modern_dossier", fmt, log=lambda *_: None,
                     finder=_fake_finder(calls), providers=["wikimedia", "met", "archive"])
    media = [el for el in sb["cast"] if el.get("source")]
    assert media and calls
    assert {el["kind"] for el in media} <= {"print", "footage"}
    beat_of = {el["id"]: el["id"].rsplit("_", 1)[0] for el in media}
    order = [b["id"] for b in sb["beats"]]
    idx = sorted(order.index(beat_of[el["id"]]) for el in media)
    assert all(b - a >= ds.CANDIDATE_EVERY for a, b in zip(idx, idx[1:]))      # every 2-3 beats, not every beat
    for el in media:
        assert el["caption"] and "layout" in el
        if el["kind"] == "footage":
            seg = el["segments"][0]
            assert seg["start"] == 60.0 and seg["end"] > seg["start"]           # a tenth into a 10-minute film
    wd, errors = storyboard.check(sb, ch.view)
    assert errors == []


def test_candidates_come_only_from_the_domains_providers_and_rotate():
    _, ch, words, duration = _chapter("south_sea_1720", "ch01_monument")
    calls = []
    ds.draft(ch.view, words, duration, "modern_dossier", "short_9x16", log=lambda *_: None,
             finder=_fake_finder(calls), providers=["wikimedia", "met"])          # science-like: no archive
    assert calls and {p for _, p in calls} <= {"met", "wikimedia"}
    firsts = [p for (q, p), prev in zip(calls, [None] + calls) if prev is None or prev[0] != q]
    assert len(set(firsts)) == 2 or len(firsts) == 1                            # beats start on different sources


def test_a_film_shorter_than_its_beat_and_a_finder_error_leave_the_key_word():
    _, ch, words, duration = _chapter("south_sea_1720", "ch01_monument")
    logs = []

    def broken(query, provider):
        raise ds.FetchError("HTTP 503")
    sb, _ = ds.draft(ch.view, words, duration, "modern_dossier", "short_9x16", log=logs.append,
                     finder=broken, providers=["archive"])
    assert not any(el.get("source") for el in sb["cast"])
    assert any("HTTP 503" in x for x in logs) and any("the key word stays" in x for x in logs)
    sb, _ = ds.draft(ch.view, words, duration, "modern_dossier", "short_9x16", log=lambda *_: None,
                     finder=_fake_finder([], film_s=1.0), providers=["archive"])
    assert not any(el.get("source") for el in sb["cast"])


def test_the_search_words_are_the_beats_key_word_and_names():
    _, ch, words, duration = _chapter("south_sea_1720", "ch01_monument")
    ctx = _ctx(ch.view, words, duration, fmt="short_9x16")
    beats = ds.plan(ctx)
    b = next(b for b in beats if any(e.role == "key" and e.kind == "label" for e in b.els))
    main = next(e for e in b.els if e.role == "key")
    q = ds.beat_query(ctx, b, main)
    assert q.startswith(main.fields["text"]) and len(q) <= 80 and not numbers(q)
