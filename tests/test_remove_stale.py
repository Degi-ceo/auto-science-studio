from studio.assets import remove_stale


def test_remove_stale(tmp_path):
    for n in ("b01.jpg", "b02s2.png", "b06.mp4", "_meta.json"):
        (tmp_path / n).write_text("x")
    assert remove_stale(tmp_path, {"b01.jpg", "b02s2.png"}) == ["b06.mp4"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["_meta.json", "b01.jpg", "b02s2.png"]
