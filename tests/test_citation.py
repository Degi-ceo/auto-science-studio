"""On-screen credit versus the full citation (studio/citation.py) and the quote card's camera margin."""
import copy

import pytest

from studio import citation, layout, storyboard, verify
from tests.test_data_kinds import BOARD, SCRIPT

WIKI = {"id": "wiki_cable", "citation": "Transatlantic telegraph cable, English Wikipedia (revision 1389817533), "
                                         "a secondary source", "tier": "secondary"}


def test_checking_metadata_never_reaches_the_screen():
    shown = citation.display_source(WIKI)
    assert shown == "Transatlantic telegraph cable, Wikipedia"
    assert "revision" not in shown and "secondary" not in shown


@pytest.mark.parametrize("text", ["Specimen of the Atlantic Cable (1856–65), The Metropolitan Museum of Art",
                                  "Mackay, C. (1841). Extraordinary Popular Delusions"])
def test_a_date_in_brackets_stays(text):
    assert citation.display_source({"citation": text}) == text


def test_an_explicit_display_source_wins_and_must_be_clean():
    assert citation.display_source({**WIKI, "display_source": "James Buchanan, 1858"}) == "James Buchanan, 1858"
    assert citation.display_problems("x", {"display_source": "Wikipedia (revision 12345)"})
    assert citation.display_problems("x", {"display_source": "James Buchanan, 1858"}) == []


def test_the_quote_card_shows_the_clean_credit():
    script = {"sources": [WIKI]}
    fig = storyboard._figure({"kind": "quote_card", "source_id": "wiki_cable"}, 1.0, script)
    assert fig["citation"] == "Transatlantic telegraph cable, Wikipedia"


def test_review_md_keeps_the_full_citation(tmp_path):
    out = verify.write_review([], [], [], tmp_path, [WIKI])
    text = out.read_text(encoding="utf-8")
    assert "## Sources" in text and "revision 1389817533" in text
    assert "| Transatlantic telegraph cable, Wikipedia |" in text


def _compile_errors(board):
    from studio import align
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    w = align.script_words(SCRIPT)
    try:
        storyboard.compile_timeline(board, world, SCRIPT, w, {}, align.estimate_words(w), None, True, "long_16x9")
    except storyboard.StoryboardError as e:
        return e.errors
    return []


def test_a_push_that_cuts_a_quote_cards_text_is_an_error():
    board = copy.deepcopy(BOARD)
    next(a for b in board["beats"] for a in b["actions"] if a["do"] == "push")["zoom"] = 1.8
    errors = _compile_errors(board)
    assert any("quote card 'quote'" in e and "cuts its text" in e for e in errors), errors
    assert _compile_errors(BOARD) == []   # zoom 1.1 keeps the words inside


def test_the_card_text_check_measures_the_safe_frame():
    geo = layout.geometry("long_16x9")
    rect = (geo.width / 2, geo.height / 2, geo.width * 0.6, geo.height * 0.4)
    assert storyboard.card_text_off_safe(rect, {"x": rect[0], "y": rect[1], "scale": 1.0}, geo) is None
    edge, fit = storyboard.card_text_off_safe(rect, {"x": rect[0] - 300, "y": rect[1], "scale": 1.6}, geo)
    assert edge == "right" and fit > 1.0
