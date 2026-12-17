"""Machine fact checks (studio/facts.py), the release gate on AUTO_OK, the quote gate on numbers, and captions
sampled through a camera move. Offline: the catalogue records are fixtures, as the adapters' caches hold them."""
import copy

import pytest

from studio import domain, facts, layout, storyboard, verify
from studio.script import check_script, numbers_without_quote
from studio.sources import met, wikimedia

COIN = {"objectID": 211376, "title": "Two guineas coin of George I", "objectName": "Coin",
        "artistDisplayName": "John Croker", "artistDisplayBio": "German, Dresden 1670–1741 London",
        "objectDate": "1717", "objectBeginDate": 1717, "objectEndDate": 1717, "medium": "Gold",
        "culture": "British", "department": "European Sculpture and Decorative Arts",
        "isPublicDomain": True, "inscription": None}
PRINT = {"objectID": 396205, "title": "The South Sea Scheme", "artistDisplayName": "William Hogarth",
         "objectDate": "1722", "objectBeginDate": 1721, "objectEndDate": 1724, "medium": "Etching and engraving",
         "isPublicDomain": True, "inscription": None}
HALL = {"ImageDescription": "South Sea House, Dividend Hall", "DateTimeOriginal": "1810",
        "Artist": "Thomas Rowlandson and Augustus Charles Pugin", "LicenseShortName": "Public domain",
        "Categories": "Microcosm of London|South Sea House"}
COMMONS_URL = "https://commons.wikimedia.org/wiki/File:Microcosm_of_London_Plate_101_-_South_Sea_House,_Dividend_Hall.jpg"


@pytest.fixture
def cache(monkeypatch):
    """The Met and Commons caches, as a first online run leaves them."""
    objects = {"211376": COIN, "396205": PRINT}
    monkeypatch.setattr(met, "cached_object", lambda oid: objects.get(str(oid)))
    monkeypatch.setattr(wikimedia, "file_metadata",
                        lambda title, offline=False: dict(HALL) if "Dividend_Hall" in title.replace(" ", "_") else None)
    return objects


def met_source(oid):
    return {"id": f"met_{oid}", "citation": "x", "type": "url",
            "url": f"https://www.metmuseum.org/art/collection/search/{oid}"}


def claim(text, source_id, quote=""):
    return {"text": text, "source_id": source_id, **({"quote": quote} if quote else {})}


def test_a_met_claim_that_says_what_the_record_says_is_auto_ok(cache):
    rec = facts.load_record(met_source(211376), offline=True)
    ok = claim("A gold two guineas coin of George I by John Croker, struck in 1717.", "met_211376")
    assert facts.check_claim(ok, rec) == (facts.AUTO_OK, "")


@pytest.mark.parametrize("text,why", [
    ("A gold two guineas coin of George I by John Croker, struck in 1720.", "number(s) 1720 not in"),
    ("A gold coin by John Croker, struck in 1717.", "does not name"),
    ("A gold two guineas coin of George I by John Croker, struck in 1717 and paid as a dividend.", "says more than"),
])
def test_a_met_claim_beyond_the_record_needs_a_human(cache, text, why):
    rec = facts.load_record(met_source(211376), offline=True)
    status, reason = facts.check_claim(claim(text, "met_211376"), rec)
    assert status == facts.NEEDS_HUMAN and why in reason


def test_an_inscription_read_off_the_image_needs_a_human(cache):
    rec = facts.load_record(met_source(396205), offline=True)
    c = claim("Hogarth's The South Sea Scheme shows a monument.", "met_396205",
              quote="THIS MONUMENT WAS ERECTED IN MEMORY OF THE DESTRUCTION OF THIS CITY")
    status, reason = facts.check_claim(c, rec)
    assert status == facts.NEEDS_HUMAN and "quote is not in" in reason


def test_a_commons_claim_is_checked_against_author_date_description_and_licence(cache):
    src = {"id": "hall", "citation": "x", "type": "url", "url": COMMONS_URL}
    rec = facts.load_record(src, offline=True)
    ok = claim("Rowlandson and Pugin's South Sea House, Dividend Hall, published in 1810.", "hall")
    assert facts.check_claim(ok, rec) == (facts.AUTO_OK, "")
    status, reason = facts.check_claim(claim("South Sea House, Dividend Hall, the company's headquarters.",
                                             "hall"), rec)
    assert status == facts.NEEDS_HUMAN and "headquarter" in reason
    rec.licence = ""
    assert facts.check_claim(ok, rec)[0] == facts.NEEDS_HUMAN


def test_an_uncached_record_offline_needs_a_human(cache):
    rec = facts.load_record(met_source(999), offline=True)
    status, reason = facts.check_claim(claim("Anything.", "met_999"), rec)
    assert rec is None and status == facts.NEEDS_HUMAN and "not cached" in reason


def essay_view(blocks, sources):
    return {"meta": {"domain": "essay"}, "sources": sources, "blocks": blocks}


def test_verify_marks_catalogue_rows_auto_ok_and_the_rest_needs_human(cache, tmp_path):
    sources = [met_source(211376), {"id": "wiki", "citation": "x", "type": "url", "url": "https://example.org/w"}]
    blocks = [{"id": 1, "narration": "A coin from 1717.", "claims": [
        claim("A gold two guineas coin of George I by John Croker, struck in 1717.", "met_211376"),
        claim("The company sold shares.", "wiki")]}]
    rows, problems = verify.verify_script(essay_view(blocks, sources), domain.load_domain("essay"), offline=True)
    assert problems == []
    assert [r["check"] for r in rows] == [verify.AUTO_OK, verify.NEEDS_HUMAN]
    assert "wiki is a page on example.org" in rows[1]["why"]
    review = verify.write_review(rows, [], [], tmp_path)
    text = review.read_text()
    assert "AUTO_OK (primary: matches Met 211376)" in text and "NEEDS_HUMAN (NO_QUOTE: " in text
    assert verify.rows_not_ok(review) == [
        "review.md row 2 (block 1): verdict missing, needs OK (NEEDS_HUMAN (NO_QUOTE: wiki is a page on "
        "example.org, which no lookup reads (not a PLAN.md 5 host)))"]


def _review(tmp_path, rows):
    head = "| Block | Narration | Claim | Quote | Source | Check | Verdict |\n|---|---|---|---|---|---|---|\n"
    p = tmp_path / "review.md"
    p.write_text(head + "".join(f"| {i} | n | c | q | s | {check} | {verdict} |\n"
                                for i, (check, verdict) in enumerate(rows, 1)), encoding="utf-8")
    return p


def test_the_release_gate_takes_auto_ok_and_stops_on_the_rest(tmp_path):
    passes = _review(tmp_path, [("AUTO_OK (QUOTE_IN_FULLTEXT)", ""), ("AUTO_OK (matches Met 1)", ""),
                                ("NEEDS_HUMAN (NO_QUOTE: w)", "OK"), ("NEEDS_HUMAN (x)", "OK (owner's note)")])
    assert verify.rows_not_ok(passes) == []
    stops = verify.rows_not_ok(_review(tmp_path, [
        ("NEEDS_HUMAN (NO_QUOTE: w)", ""), ("AUTO_OK (matches Met 1)", "OVERSTATED"),
        ("AUTO_OK (QUOTE_IN_FULLTEXT)", "CONTRADICTS"), ("NEEDS_HUMAN (x)", "")]))
    assert [s.split(":")[0] for s in stops] == [f"review.md row {n} (block {n})" for n in (1, 2, 3, 4)]


def test_a_science_quote_that_lacks_the_claims_number_needs_a_human():
    c = claim("In 1865 the axolotls reproduced.", "p", quote="The axolotls had reproduced.")
    assert verify.machine_check(verify.OK_FULLTEXT, c, None, None)[0] == verify.NEEDS_HUMAN
    c["quote"] = "In 1865 the axolotls had reproduced."
    assert verify.machine_check(verify.OK_FULLTEXT, c, None, None) == (verify.AUTO_OK, "primary: QUOTE_IN_FULLTEXT")


def test_a_number_on_a_claim_without_a_quote_stops_validate(cache):
    sources = [{"id": "wiki", "citation": "x", "type": "url", "url": "https://example.org/w"}, met_source(211376)]
    blocks = [{"id": 1, "narration": "In January a share cost 128 pounds.", "claims": [
        claim("South Sea stock was about 128 pounds in January 1720.", "wiki")]}]
    view = essay_view(blocks, sources)
    assert numbers_without_quote(view) == ["block 1: number '128' in the narration rests on a claim without a quote (on wiki); add "
                      "the source's own words that carry it as the claim's quote (prompts/research.md)"]
    quoted = copy.deepcopy(view)
    quoted["blocks"][0]["claims"][0]["quote"] = "the stock stood at 128 in January"
    assert numbers_without_quote(quoted) == []
    on_record = copy.deepcopy(view)   # a catalogue record's date is checked by machine: no quote needed
    on_record["blocks"][0] = {"id": 1, "narration": "Struck in 1717.", "claims": [
        claim("A gold two guineas coin of George I by John Croker, struck in 1717.", "met_211376")]}
    assert numbers_without_quote(on_record) == []


def test_check_script_runs_the_quote_gate(good_script):
    """The same rule inside check_script, the validate stage, on a real chapter shape."""
    view = copy.deepcopy(good_script)
    view["meta"]["domain"] = "essay"
    b = view["blocks"][0]
    b["narration"] = b["narration"] + " It cost 777 francs."
    b["claims"].append({"text": "The animals cost 777 francs.", "source_id": b["claims"][0]["source_id"]})
    errors, _ = check_script(view, domain=domain.load_domain("essay"))
    assert any("number '777' in the narration rests on a claim without a quote" in e for e in errors)
    lenient = domain.load_domain("essay")
    lenient["verification"]["require_quote_for_numbers"] = False
    assert not any("777" in e for e in check_script(view, domain=lenient)[0])


def test_every_domain_asks_for_a_quote_behind_a_number():
    for name in ("science", "history", "essay"):
        assert domain.load_domain(name)["verification"]["require_quote_for_numbers"] is True


def test_a_strip_swept_through_the_caption_band_by_a_camera_move_is_caught():
    """The camera pans past a coin and back while a caption is up: the coin's source strip crosses the caption
    band for a few hundred ms only (south_sea_1720 at 0:41). Sampled through the move, the caption moves off it;
    with a still camera it stays where it is."""
    geo = layout.geometry("short_9x16")
    look = layout.Look(1.0, 8, strip="Two guineas · CC0")
    spans = storyboard._subject_spans([{"at_ms": 0, "dur_ms": 0, "do": "enter", "on": "coin"}],
                                      {"coin": {"kind": "cutout"}}, {"coin": (540.0, 500.0, 360.0, 360.0)},
                                      {"coin": look}, {"coin": 8}, geo, 5000)

    def key(at, dur, y, cut=False):
        return {"at_ms": at, "dur_ms": dur, "cut": cut, "x": 540.0, "y": y, "scale": 1.0}
    still = [key(0, 0, 960.0, True)]
    pan = still + [key(1000, 400, 400.0), key(1400, 400, 960.0)]
    page = {"start_ms": 900, "end_ms": 2000, "words": [{"text": "crowd.", "start_ms": 900, "end_ms": 2000}]}
    assert "y" not in storyboard.place_captions([dict(page)], still, spans, geo)[0]
    moved = storyboard.place_captions([dict(page)], pan, spans, geo)[0]
    assert moved["y"] != storyboard.CAPTION_Y
    # no height left clear of it (a caption in every band): the compiler stops instead of hiding the text
    band = (540.0, 1400.0, 1000.0, 600.0)
    top = (540.0, 330.0, 1000.0, 160.0)
    wide = {**spans, "low#strip": [(0, 5000, band, band)], "top#strip": [(0, 5000, top, top)]}
    with pytest.raises(storyboard.StoryboardError, match="touches a source strip or label at every height"):
        storyboard.place_captions([dict(page)], pan, wide, geo)


def test_the_drift_port_matches_the_stage_at_rest_and_in_a_move():
    cam = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 1.0}]
    beats = [{"id": "a", "start_ms": 0, "end_ms": 10000}]
    assert storyboard.drift_at(cam, beats, [], 0) == pytest.approx(1.0)
    assert storyboard.drift_at(cam, beats, [], 5000) > 1.0      # the slow push of state.ts driftAt
