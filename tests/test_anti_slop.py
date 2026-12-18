"""Anti-slop gates (PLAN §10, 2026-12-18): words alone on the table, a picture shown again and again, stock
narration lines and a flat sentence rhythm."""
import copy

import pytest

from studio import align, lint, storyboard
from tests.test_storyboard import BOARD, PHOTO, SCRIPT, _why


def _label_only(seconds_of_words: bool = True) -> dict:
    board = copy.deepcopy(BOARD)
    board["opening"]["camera"] = {"on": "table"}
    board["cast"][0] = {"id": "photo", "kind": "label", "text": "AXOLOTL", "home": {"x": 0.5, "y": 0.4, "w": 0.7}}
    board["beats"][0]["actions"] = [{"at": "1:Can", "do": "enter", "on": "photo", "dur": 0}]
    return _why(board)


def _errors(board):
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    words = align.script_words(SCRIPT)
    try:
        storyboard.compile_timeline(board, world, SCRIPT, words, {"photo": PHOTO}, align.estimate_words(words),
                                    None, True, None, bare_still_ms=None)
    except storyboard.StoryboardError as e:
        return e.errors
    return []


def test_a_beat_of_words_alone_is_an_error():
    assert any("with only words on the table" in e and "'hook'" in e for e in _errors(_label_only()))


def test_text_only_with_a_reason_is_the_exception():
    board = _label_only()
    board["beats"][0]["text_only"] = {"why": "the name itself is the point here"}
    assert not any("with only words on the table" in e for e in _errors(board))


def test_text_only_time_counts_only_bare_words():
    cast = {"l": {"kind": "label"}, "p": {"kind": "print"}, "q": {"kind": "quote_card"}}
    assert storyboard.text_only_time([("l", 0, 5000)], cast, 0, 5000) == 5000
    assert storyboard.text_only_time([("l", 0, 5000), ("p", 1000, 4000)], cast, 0, 5000) == 2000
    assert storyboard.text_only_time([("l", 0, 5000), ("q", 0, 5000)], cast, 0, 5000) == 0   # a quote card is exempt
    assert storyboard.text_only_time([], cast, 0, 5000) == 0                                  # empty is another rule


def _board_showing(target: str, times: int, motif: bool = False) -> dict:
    el = {"id": "p", "kind": "print", "source": {"type": "met_object", "target": target}}
    if motif:
        el["motif"] = True
    return {"cast": [el], "beats": [{"id": f"b{i}", "actions": [{"do": "enter", "on": "p"}]} for i in range(times)]}


def test_the_same_picture_at_most_twice_an_episode():
    boards = {"ch01": _board_showing("7708", 2), "ch02": _board_showing("7708", 1)}
    errs = storyboard.asset_repeats(boards)
    assert len(errs) == 1 and "shown 3 times" in errs[0] and "ch02/b0" in errs[0]
    assert storyboard.asset_repeats({"ch01": _board_showing("7708", 2)}) == []


def test_a_motif_may_come_back():
    boards = {"ch01": _board_showing("7708", 2, motif=True), "ch02": _board_showing("7708", 2)}
    assert storyboard.asset_repeats(boards) == []


@pytest.mark.parametrize("line", ["Remember his name.", "What could go wrong?", "America went wild.",
                                  "The trouble had a name.", "Not bad for a sheet of copper.", "And the speed? Slow."])
def test_stock_lines_are_flagged(line):
    problems = lint.lint_blocks({"blocks": [{"id": 1, "narration": f"In 1858 the cable worked. {line}", "claims": []}]})
    assert any("cliché" in p for p in problems), problems


def test_plain_narration_is_not_flagged():
    text = "Cyrus Field had no engineering training. He raised the money in London, and the cable failed in weeks."
    assert not any("cliché" in p for p in lint.lint_blocks({"blocks": [{"id": 1, "narration": text, "claims": []}]}))


def test_a_flat_rhythm_is_a_warning():
    flat = [{"narration": "The ship left the port at dawn today. " * 7}]
    assert any("break the rhythm" in w or "hardly vary" in w for w in lint.voice_warnings(flat))
    varied = [{"narration": "It broke. The engineers argued for three weeks about whose fault it was and who "
                            "would pay. Nobody did. Then Thomson, quietly, built a better galvanometer. It worked. "
                            "By August the first message crossed the ocean in sixteen hours, and London cheered."}]
    assert lint.voice_warnings(varied) == []
