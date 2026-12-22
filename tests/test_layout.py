import pytest

from studio import layout
from studio.layout import Change, Look

TALL = layout.geometry("short_9x16")
WIDE = layout.geometry("long_16x9")
PRINT = Look(aspect=0.75, border=14, strip="Axolotl, 2010 · A / CC BY 4.0")


def _px(place, geo):
    return place["x"] * geo.width, place["y"] * geo.height, place["w"] * geo.width


def _inside(boxes, geo):
    l, t, r, b = geo.safe
    return all(l - 0.5 <= x0 and x1 <= r + 0.5 and t - 0.5 <= y0 and y1 <= b + 0.5 for x0, y0, x1, y1 in boxes)


@pytest.mark.parametrize("geo", [TALL, WIDE], ids=["9x16", "16x9"])
@pytest.mark.parametrize("zone", list(layout.ZONES["portrait"]))
def test_every_zone_keeps_the_element_and_its_strip_inside_the_safe_frame(geo, zone):
    place = layout.resolve({"zone": zone}, PRINT, geo)
    assert _inside(layout.boxes(place, PRINT, None, geo), geo)


def test_a_zone_fits_the_element_by_its_own_aspect():
    tall_print = Look(aspect=1.5, border=14)
    _, _, w = _px(layout.resolve({"zone": "center"}, tall_print, WIDE), WIDE)
    h = layout.body_h(w, tall_print)
    l, t, r, b = WIDE.safe
    assert h <= (b - t) and w < (r - l) / 2  # height-bound on a wide frame
    _, _, w2 = _px(layout.resolve({"zone": "center", "scale": 0.5}, tall_print, WIDE), WIDE)
    assert w2 == pytest.approx(w / 2, abs=1)


def test_a_two_up_grid_follows_the_orientation():
    look = Look(aspect=0.6)
    a, b = (layout.resolve({"zone": z}, look, WIDE) for z in ("grid_2x1_a", "grid_2x1_b"))
    assert a["x"] < b["x"] and a["y"] == b["y"]  # side by side on 16:9
    a, b = (layout.resolve({"zone": z}, look, TALL) for z in ("grid_2x1_a", "grid_2x1_b"))
    assert a["y"] < b["y"] and a["x"] == b["x"]  # stacked on 9:16


def test_beside_sits_next_to_the_other_element():
    look = Look(aspect=0.6)
    other = layout.resolve({"zone": "left_half"}, look, WIDE)
    me = layout.resolve({"beside": "other"}, look, WIDE, {"other": other})
    assert me["x"] > other["x"] and me["y"] == other["y"]
    assert not layout.overlap(layout.boxes(me, look, None, WIDE), layout.boxes(other, look, None, WIDE))


def test_a_legacy_home_passes_through_unchanged():
    home = {"x": 0.5, "y": 0.36, "w": 0.62}
    assert layout.resolve(home, PRINT, TALL) == home


def test_tilt_and_strip_grow_the_box():
    place = {"x": 0.5, "y": 0.4, "w": 0.5}
    flat = layout.boxes(place, Look(aspect=0.75), None, TALL)
    tilted = layout.boxes(place, Look(aspect=0.75, rotate=6), None, TALL)
    assert tilted[0][2] - tilted[0][0] > flat[0][2] - flat[0][0]
    assert len(layout.boxes(place, PRINT, None, TALL)) == 2  # the source strip under it


def _homes(**zones):
    look = Look(aspect=0.6)
    return {k: layout.resolve({"zone": z}, look, TALL) for k, z in zones.items()}, {k: look for k in zones}


def test_two_elements_on_one_spot_stop_the_build_with_a_zone_to_try():
    homes, looks = _homes(a="grid_2x1_a", b="grid_2x1_a")
    changes = [Change(0, "hook", "enter", "a"), Change(1200, "proof", "enter", "b")]
    errors = layout.check_overlaps(changes, homes, looks, set(), TALL)
    assert len(errors) == 1
    assert "beat 'proof' at 1.20s" in errors[0] and "'b' and 'a' overlap" in errors[0]
    zone = errors[0].split("try layout zone '")[1].split("'")[0]
    assert layout.ZONES["portrait"][zone][1] >= 0.5  # a free zone: the bottom half, away from 'a' on top


def test_allow_overlap_and_a_swap_in_one_spot_are_fine():
    homes, looks = _homes(a="center", b="center")
    both = [Change(0, "hook", "enter", "a"), Change(1200, "proof", "enter", "b")]
    assert layout.check_overlaps(both, homes, looks, {"b"}, TALL) == []
    swap = [Change(0, "hook", "enter", "a"), Change(1200, "proof", "exit", "a"), Change(1200, "proof", "enter", "b")]
    assert layout.check_overlaps(swap, homes, looks, set(), TALL) == []


def test_a_move_is_checked_where_it_lands():
    homes, looks = _homes(a="grid_2x1_a", b="grid_2x1_b")
    changes = [Change(0, "hook", "enter", "a"), Change(0, "hook", "enter", "b")]
    assert layout.check_overlaps(changes, homes, looks, set(), TALL) == []
    onto = Change(900, "move", "move", "a", place=homes["b"])
    errors = layout.check_overlaps(changes + [onto], homes, looks, set(), TALL)
    assert len(errors) == 1 and "beat 'move'" in errors[0]


def test_a_label_written_under_an_element_counts():
    look = Look(aspect=0.6, label_size=46)
    homes = {"a": {"x": 0.5, "y": 0.2, "w": 0.8}, "b": {"x": 0.5, "y": 0.5, "w": 0.8}}
    looks = {"a": look, "b": look}
    shown = [Change(0, "x", "enter", "a"), Change(0, "x", "enter", "b")]
    assert layout.check_overlaps(shown, homes, looks, set(), TALL) == []
    named = shown + [Change(500, "x", "label", "a", text="A LONG NAME HERE")]
    assert layout.check_overlaps(named, homes, looks, set(), TALL)


def test_unknown_format_is_an_error():
    with pytest.raises(ValueError, match="long_16x9"):
        layout.geometry("square")


def test_a_picture_alone_on_a_wide_frame_must_dominate_it():
    look = Look(aspect=0.72, border=14, strip="Great Eastern laying the cable · RMG BHC3380 · Public domain")
    full = layout.resolve({"zone": "center"}, look, WIDE)
    assert layout.too_small({"zone": "center"}, full, look, WIDE) is None
    small = layout.resolve({"zone": "center", "scale": 0.6}, look, WIDE)
    assert "raise its scale" in layout.too_small({"zone": "center", "scale": 0.6}, small, look, WIDE)
    half = layout.resolve({"zone": "grid_2x1_a"}, look, WIDE)
    assert layout.too_small({"zone": "grid_2x1_a"}, half, look, WIDE) is None
    # a 3-up grid and a tall frame are small on purpose
    third = layout.resolve({"zone": "grid_3x1_a"}, look, WIDE)
    assert layout.too_small({"zone": "grid_3x1_a"}, third, look, WIDE) is None
    assert layout.too_small({"zone": "center", "scale": 0.6}, small, look, TALL) is None
