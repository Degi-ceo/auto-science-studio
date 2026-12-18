import json

import numpy as np
import pytest
from PIL import Image

from studio import depth_layers as dl

W, H = 320, 200


def toy(tmp_path):
    """Sky on top, a dark hill with a wavy skyline at ~0.4-0.65, a ruled field below 0.7."""
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.full((H, W, 3), 210, np.uint8)
    skyline = 105 + 25 * np.sin(xx / 40)
    a[yy > skyline] = 90
    a[(yy > 140) & (xx % 12 < 2)] = 30
    p = tmp_path / "print.png"
    Image.fromarray(a).save(p)
    return p, skyline / H


def test_the_top_cut_rides_the_skyline(tmp_path):
    p, skyline = toy(tmp_path)
    e = dl.energy(np.asarray(Image.open(p).convert("L"), np.float32) / 255)
    s = dl.seam(e, 0.5, window=0.15, follow="edge")
    assert np.abs(s - skyline).mean() < 0.03


def test_a_calm_cut_does_not_cross_drawn_lines_when_it_can_avoid_them(tmp_path):
    a = np.full((H, W), 0.8, np.float32)
    a[100, :] = 0.0                        # a ruled line right on the target
    a[60:140, 150:152] = 0.0               # and a post across the band
    e = dl.energy(a)
    s = dl.seam(e, 0.5, window=0.15, follow="calm")
    assert np.abs(s * H - 100).min() > 2   # not along the line


def test_holes_are_filled_from_round_them():
    rgb = np.zeros((60, 80, 3), np.float32)
    rgb[...] = [0.2, 0.4, 0.6]
    known = np.ones((60, 80), np.float32)
    known[20:40, 30:50] = 0
    rgb[20:40, 30:50] = 1.0                 # what was there must not survive
    out = dl.fill(rgb, known)
    assert np.allclose(out[30, 40], [0.2, 0.4, 0.6], atol=0.02)
    with pytest.raises(dl.LayerError):
        dl.fill(rgb, np.zeros((60, 80), np.float32))


def test_split_gives_aligned_planes_far_to_near_and_is_cached(tmp_path):
    p, _ = toy(tmp_path)
    data = dl.split(p, tmp_path / "out", {"bands": 3, "subject": "none"}, {})
    assert data["size"] == [W, H] and [l.kind for l in data["layers"]] == ["band"] * 3
    alphas = [np.asarray(Image.open(l.path).getchannel("A")) for l in data["layers"]]
    assert all(a.shape == (H, W) for a in alphas)
    assert alphas[0].min() == 255                          # the farthest plane is solid
    assert alphas[2][: H // 3].max() == 0                  # the nearest has no sky
    assert alphas[1][int(data["layers"][1].bottom * H) + 5].mean() > 200   # reaches under the nearer one
    assert dl.layer_at(data, 0.5, 0.1) == 0 and dl.layer_at(data, 0.5, 0.95) == 2
    again = dl.split(p, tmp_path / "out", {"bands": 3, "subject": "none"}, {})
    assert [l.path for l in again["layers"]] == [l.path for l in data["layers"]]
    assert len(list((tmp_path / "out").glob("layers_*.json"))) == 1


def test_split_refuses_bad_splits_and_a_required_subject_it_cannot_find(tmp_path, monkeypatch):
    p, _ = toy(tmp_path)
    with pytest.raises(dl.LayerError, match="rising splits"):
        dl.split(p, tmp_path / "a", {"bands": 3, "splits": [0.7, 0.5], "subject": "none"}, {})
    monkeypatch.setattr(dl, "subject_mask", lambda img, box: np.zeros((img.height, img.width), np.float32))
    with pytest.raises(dl.LayerError, match="subject mask covers"):
        dl.split(p, tmp_path / "b", {"bands": 2, "subject": "required"}, {})
    data = dl.split(p, tmp_path / "c", {"bands": 2, "subject": "auto"}, {})
    assert data["subject"] is None and "no subject plane" in data["notes"][0]


def test_noir_keeps_size_and_darkens_away_from_the_lamp():
    img = Image.new("RGB", (100, 60), (200, 180, 150))
    img.putpixel((0, 0), (0, 0, 0))
    out = np.asarray(dl.noir(img, {"desaturate": 0.8}, focus=(0.5, 0.5)), np.float32)
    assert out.shape == (60, 100, 3)
    assert out[30, 50].mean() > out[5, 95].mean()
    assert abs(out[30, 50, 0] - out[30, 50, 2]) < 25      # mostly grey
    json.dumps({"ok": True})
