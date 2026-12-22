"""The sound library (studio/library.py): music by mood, effects by event, deterministic, graceful when empty."""
import pytest

from studio import library


@pytest.fixture
def lib(tmp_path, monkeypatch):
    monkeypatch.setattr(library, "LIBRARY_DIR", tmp_path / "library")
    monkeypatch.setattr(library, "MUSIC_DIR", tmp_path / "library" / "music")
    monkeypatch.setattr(library, "SFX_DIR", tmp_path / "library" / "sfx")
    return tmp_path / "library"


def _tl():
    return {"cast": [{"id": "p", "kind": "print"}, {"id": "t", "kind": "title_card"}, {"id": "c", "kind": "chart"},
                     {"id": "l", "kind": "label"}],
            "events": [{"do": "enter", "on": "p", "at_ms": 100}, {"do": "enter", "on": "t", "at_ms": 900},
                       {"do": "stamp", "on": "p", "at_ms": 1500}, {"do": "draw", "on": "c", "at_ms": 2500},
                       {"do": "enter", "on": "l", "at_ms": 3000}],
            "sfx": [{"at_ms": 100, "src": "audio/sfx/foley/paper_slide_1.wav", "gain_db": -26, "foley": True}]}


def test_events_that_get_a_sound():
    assert library.event_hits(_tl()) == [("document_enter", 100), ("title_card", 900), ("stamp", 1500), ("chart", 2500)]


def test_an_empty_library_leaves_the_timeline_alone_and_names_what_is_missing(lib, tmp_path):
    tl = _tl()
    missing = library.add_event_sfx(tl, tmp_path / "ep", "ep/ch01")
    assert missing == ["chart", "document_enter", "stamp", "title_card"]
    assert tl["sfx"] == _tl()["sfx"]
    report = library.needs_report({"tension": ["ch01"]}, {e: ["ch01"] for e in missing})
    assert "library/music/tension/" in report and "library/sfx/stamp/" in report


def test_library_sounds_are_deterministic_and_replace_the_foley(lib, tmp_path):
    for n in ("a", "b", "c"):
        (lib / "sfx" / "document_enter").mkdir(parents=True, exist_ok=True)
        (lib / "sfx" / "document_enter" / f"{n}.wav").write_bytes(n.encode() * 10)
    one, two = _tl(), _tl()
    library.add_event_sfx(one, tmp_path / "ep", "ep/ch01")
    library.add_event_sfx(two, tmp_path / "ep", "ep/ch01")
    assert one["sfx"] == two["sfx"]
    at100 = [s for s in one["sfx"] if s["at_ms"] == 100]
    assert len(at100) == 1 and at100[0]["src"].startswith("audio/sfx/library/document_enter/")
    assert (tmp_path / "ep" / at100[0]["src"]).exists()


def test_music_by_mood(lib):
    assert library.music_for_mood("tension", "x") is None
    (lib / "music" / "tension").mkdir(parents=True)
    for n in ("one.mp3", "two.wav", "notes.txt"):
        (lib / "music" / "tension" / n).write_bytes(b"x")
    pick = library.music_for_mood("tension", "ep/ch01")
    assert pick.name in ("one.mp3", "two.wav") and library.music_for_mood("tension", "ep/ch01") == pick
