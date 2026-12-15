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


def test_chapter_sound_is_voice_and_effects_only():
    from studio import mix
    tl = {"duration_ms": 5000, "audio": {"voice": "chapters/ch01/audio/voice.wav", "music": None, "drops": []},
          "sfx": [{"at_ms": 1200, "src": "audio/sfx/hit.wav"}]}
    inputs, graph = mix.chapter_graph(tl)
    assert inputs == ["chapters/ch01/audio/voice.wav", "audio/sfx/hit.wav"]
    assert "adelay=1200:all=1" in graph and "amix=inputs=2:normalize=0" in graph
    assert "sidechaincompress" not in graph  # music is laid under the whole film, not a chapter
    assert f"volume={mix.SFX_DB}dB" in graph


def test_foley_plays_at_its_worlds_level():
    from studio import mix
    tl = {"duration_ms": 3000, "audio": {"voice": None, "drops": []},
          "sfx": [{"at_ms": 400, "src": "audio/sfx/foley/tick.wav", "gain_db": -24, "foley": True}]}
    inputs, graph = mix.chapter_graph(tl)
    assert inputs == ["audio/sfx/foley/tick.wav"] and "[0:a]" in graph and "volume=-24dB" in graph


def test_silent_draft_chapter_gets_silence():
    from studio import mix
    inputs, graph = mix.chapter_graph({"duration_ms": 2000, "sfx": [], "audio": {"voice": None, "drops": []}})
    assert inputs == [] and graph.startswith("anullsrc=") and "atrim=0:2.000" in graph


def test_music_ducks_under_the_dialogue_and_crossfades():
    from studio import mix
    graph = mix.music_graph([(1, 0.0, 30.5, True, True), (2, 29.5, 60.0, True, True)], 60.0, [[1000, 2000]], 1.0)
    assert "[music][sc]sidechaincompress" in graph      # the dialogue is the key, the music is what gets turned down
    assert "adelay=29500:all=1" in graph and "afade=t=in:d=1.000" in graph
    assert "volume='1-0.75*clip(" in graph
    assert "[dlg][duck]amix=inputs=2" in graph
    no_music = mix.music_graph([], 10.0, [], 1.0)
    assert "anullsink" in no_music and "[pre]" in no_music
