"""The camera never slices a stamp or a map's stop name at the frame edge (studio/storyboard.py)."""
import copy

import pytest

from studio import align, layout, storyboard
from tests.test_data_kinds import BOARD, SCRIPT


def _compile_errors(board):
    world, errors = storyboard.check(board, SCRIPT)
    assert errors == []
    w = align.script_words(SCRIPT)
    try:
        storyboard.compile_timeline(board, world, SCRIPT, w, {}, align.estimate_words(w), None, True, "long_16x9")
    except storyboard.StoryboardError as e:
        return e.errors
    return []


def _map_push(zoom):
    board = copy.deepcopy(BOARD)
    board["beats"][0]["actions"].append({"at": "1:Veracruz", "do": "push", "on": "map", "zoom": zoom, "why": "port"})
    return board


def test_a_push_that_slices_a_map_name_is_an_error():
    errors = _compile_errors(_map_push(2.0))
    assert any("the name 'Mexico City' is cut by the frame edge" in e for e in errors), errors


def test_a_gentle_push_on_a_map_keeps_every_name_whole():
    assert _compile_errors(_map_push(1.2)) == []


def test_a_name_wholly_off_the_frame_is_not_sliced():
    geo = layout.geometry("long_16x9")
    fig = {"stops": [{"place": "Far", "x": 500, "y": 300, "side": "right"}]}
    rect = (5000, 5000, 1000, 600)  # nowhere near the camera
    events = [{"do": "enter", "on": "m", "at_ms": 0, "dur_ms": 0}]
    cam = [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 960, "y": 540, "scale": 1.0}]
    assert storyboard.map_names_off_frame(events, cam, {"m": (fig, rect)}, 1000, geo) == []


def test_stamp_corners_follow_stage_sizes():
    c = storyboard.stamp_corners(0, 0, 800, 600, "FAILED", 1.0)
    w = c["top right"][0] - c["top left"][0]
    assert 400 < w < 520                     # about 0.62 of the element, the way StampMark fits it
    assert c["top left"][1] == pytest.approx(-300 + 600 * storyboard.STAMP_TOP)
    deep = storyboard.stamp_corners(0, 0, 800, 600, "FAILED", 4.0)
    assert deep["top right"][0] < c["top right"][0]   # never over 110 px on screen, however deep the push


def test_a_dossier_stamp_lands_in_the_corner_off_the_central_detail():
    world = storyboard.load_world("modern_dossier")
    c = storyboard.stamp_corners(0, 0, 800, 600, "DEAD", 1.0, world["stamp_place"])
    assert c["top left"][0] > 0          # wholly right of the element's middle
    assert c["bottom left"][1] < -150    # in the top quarter
