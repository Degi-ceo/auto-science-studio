from studio import align
from studio.captions import caption_pages, on_a_stamp, speech_spans

SCRIPT = {"blocks": [
    {"id": 1, "narration": "In 1968, a head grew — fast."},
    {"id": 2, "narration": "It has 32 billion letters."},
]}


def test_caption_pages_break_on_punctuation_and_stay_short():
    words = align.script_words(SCRIPT)
    align.estimate_words(words)
    pages = caption_pages(words)
    assert all(1 <= len(p["words"]) <= 4 for p in pages)
    assert pages[0]["words"][-1]["text"] == "1968,"
    assert all(a["end_ms"] <= b["start_ms"] for a, b in zip(pages, pages[1:]))


def test_speech_spans_merge_short_pauses():
    w = [align.Word("a", 1, 0, 300), align.Word("b", 1, 500, 900), align.Word("c", 1, 1600, 2000)]
    assert speech_spans(w) == [[0, 900], [1600, 2000]]


def test_a_page_that_repeats_a_stamp_is_dropped():
    page = {"start_ms": 1000, "words": [{"text": "in"}, {"text": "Paris,"}]}
    stamp = [(1200, 3000, {"paris", "1865", "in", "the", "a", "an", "of", "to"})]
    assert on_a_stamp(page, stamp)
    assert not on_a_stamp({"start_ms": 1000, "words": [{"text": "Paris"}, {"text": "fell"}]}, stamp)


def test_mix_graph_ducks_music_and_places_effects():
    from studio import mix
    tl = {"duration_ms": 5000, "audio": {"voice": "audio/voice.wav", "music": "audio/music.wav", "drops": []},
          "sfx": [{"at_ms": 1200, "src": "audio/sfx/hit.wav"}]}
    inputs, graph = mix.filter_graph(tl)
    assert inputs == ["audio/voice.wav", "audio/music.wav", "audio/sfx/hit.wav"]
    assert "[music][sc]sidechaincompress" in graph      # the voice is the key, the music is what gets turned down
    assert "adelay=1200:all=1" in graph
    assert "amix=inputs=3:normalize=0" in graph
