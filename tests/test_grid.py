import json

import pytest
from PIL import Image

from studio import grid

WORLD = {"print": {"border": 20, "border_color": "#F5F7FA"}, "cutout": {"outline_px": 8},
         "motion": {"easing": "smooth_cubic"}}


def _episode(tmp_path, marks_in_timeline=1, size=None):
    """A chapter with one print, 400 x 200, black with a red square round the picture point (0.75, 0.25)."""
    ep = tmp_path / "ep"
    (ep / "assets").mkdir(parents=True)
    ch = ep / "chapters" / "ch01"
    ch.mkdir(parents=True)
    pic = Image.new("RGB", (400, 200), "black")
    pic.paste((255, 0, 0), (290, 40, 310, 60))
    pic.save(ep / "assets" / "cast_p.png")
    timeline = {"width": 1080, "height": 1920, "world": WORLD,
                "camera": [{"at_ms": 0, "dur_ms": 0, "cut": True, "x": 540.0, "y": 960.0, "scale": 2.0}],
                "cast": [{"id": "p", "kind": "print", "aspect": 0.5, "src": "assets/cast_p.png",
                          "home": {"x": 0.5, "y": 0.5, "w": 0.5}}],
                "events": [{"at_ms": 1000, "dur_ms": 400, "do": "mark", "on": "p", "beat": "b",
                            "shape": "underline", "point": {"x": 0.7, "y": 0.3}}] * marks_in_timeline}
    sb = {"beats": [{"id": "b", "actions": [{"at": "1:here", "do": "mark", "on": "p", "shape": "underline",
                                             "point": {"x": 0.7, "y": 0.3}, **({"size": size} if size else {})}]}]}
    (ch / "timeline.json").write_text(json.dumps(timeline))
    (ch / "storyboard.json").write_text(json.dumps(sb))
    return ep


def test_the_grid_reads_points_as_stage_places_them(tmp_path):
    # Stage: point is a fraction of the whole box, paper border included
    w_px, b_px, aspect = 540.0, 20.0, 0.5
    pic = Image.new("RGBA", (400, 200), (0, 0, 0, 255))
    pic.paste((255, 0, 0, 255), (290, 40, 310, 60))    # picture fraction (0.75, 0.25)
    box = grid.box_image(pic, aspect, w_px, b_px, (245, 247, 250), scale=2.0)
    h_px = (w_px - 2 * b_px) * aspect + 2 * b_px
    assert box.size == (round(w_px * 2), round(h_px * 2))
    u = (b_px + 0.75 * (w_px - 2 * b_px)) / w_px          # the red square, in box fractions
    v = (b_px + 0.25 * (h_px - 2 * b_px)) / h_px
    img, to_px = grid.draw_grid(box, (0.0, 0.0, 1.0, 1.0))
    x, y = to_px(u, v)
    r, g, b, _ = img.getpixel((round(x) + 6, round(y) + 6))   # beside the grid lines
    assert r > 200 and g < 60 and b < 60
    # the corner of the box is the paper border, not the picture
    r, g, b, _ = img.getpixel(tuple(round(c) + 3 for c in to_px(0.0, 0.0)))
    assert min(r, g, b) > 200


def test_a_region_maps_its_corners_to_the_crop(tmp_path):
    box = Image.new("RGBA", (1000, 500), (0, 0, 0, 255))
    img, to_px = grid.draw_grid(box, (0.5, 0.2, 0.7, 0.4))
    assert to_px(0.5, 0.2) == (grid.MARGIN, grid.MARGIN)
    x, y = to_px(0.7, 0.4)
    assert x == pytest.approx(img.width - grid.MARGIN, abs=1) and y == pytest.approx(img.height - grid.MARGIN, abs=1)


def test_make_grid_with_marks_writes_an_image(tmp_path):
    out = grid.make_grid(_episode(tmp_path), "ch01", "p", tmp_path / "g.png", with_marks=True)
    img = Image.open(out)
    assert max(img.size) == grid.OUT_LONG + 2 * grid.MARGIN


def test_marks_need_a_timeline_compiled_from_the_storyboard(tmp_path):
    with pytest.raises(grid.GridError, match="compile the timeline"):
        grid.make_grid(_episode(tmp_path, marks_in_timeline=0), "ch01", "p", tmp_path / "g.png", with_marks=True)


def test_footage_needs_a_time_and_a_missing_cast_is_an_error(tmp_path):
    ep = _episode(tmp_path)
    with pytest.raises(grid.GridError, match="no cast 'x'"):
        grid.make_grid(ep, "ch01", "x", tmp_path / "g.png")
    member = {"id": "f", "kind": "footage", "src": "assets/cast_p.png"}
    with pytest.raises(grid.GridError, match="--time"):
        grid.picture(ep, member, None)


def test_the_cli_fails_with_a_message_not_a_trace(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(grid.config, "EPISODES_DIR", tmp_path)
    assert grid.main(["--episode", "nope", "--chapter", "c", "--cast", "p", "--out", str(tmp_path / "g.png")]) == 1
    assert "[grid] error" in capsys.readouterr().err


def _blue_columns(path):
    img = Image.open(path).convert("RGB")
    cols = {x for x in range(img.width) for y in range(0, img.height, 2)
            if img.getpixel((x, y)) == grid.MARK_COLOUR}
    return max(cols) - min(cols)


def test_the_preview_draws_a_mark_at_its_size(tmp_path):
    default = _blue_columns(grid.make_grid(_episode(tmp_path / "a"), "ch01", "p", tmp_path / "a.png",
                                           with_marks=True))
    sized = _blue_columns(grid.make_grid(_episode(tmp_path / "b", size=0.1), "ch01", "p", tmp_path / "b.png",
                                         with_marks=True))
    # the box is OUT_LONG px wide: a 0.1 underline is 200 px (plus its line width), the default is wider
    assert sized == pytest.approx(0.1 * grid.OUT_LONG, abs=8)
    assert default > sized * 1.5
