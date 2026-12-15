from studio import align
from studio.timeline import anchor_time, block_times, caption_pages

SCRIPT = {"blocks": [
    {"id": 1, "narration": "In 1968, a head grew — fast."},
    {"id": 2, "narration": "It has 32 billion letters."},
]}


def spoken(words, start=0.5, step=0.4):
    return [{"word": w, "start": start + i * step, "end": start + i * step + 0.3} for i, w in enumerate(words)]


def test_script_words_merge_bare_dash():
    words = align.script_words(SCRIPT)
    assert [w.text for w in words][:6] == ["In", "1968,", "a", "head", "grew —", "fast."]
    assert [w.block_id for w in words] == [1] * 6 + [2] * 5


def test_exact_match_takes_spoken_times():
    words = align.script_words(SCRIPT)
    cov = align.align_words(words, spoken("in 1968 a head grew fast it has 32 billion letters".split()))
    assert cov == 1.0
    assert words[0].start_ms == 500 and words[6].start_ms == 500 + 6 * 400


def test_number_spoken_as_words_is_interpolated():
    words = align.script_words(SCRIPT)
    said = "in 1968 a head grew fast it has thirty two billion letters".split()
    cov = align.align_words(words, spoken(said))
    assert 0.85 <= cov < 1.0
    w32 = next(w for w in words if w.text == "32")
    assert not w32.matched
    assert said.index("thirty") * 400 + 500 <= w32.start_ms <= said.index("billion") * 400 + 500


def test_skipped_word_fits_between_neighbours():
    words = align.script_words(SCRIPT)
    align.align_words(words, spoken("in 1968 a grew fast it has 32 billion letters".split()))
    head = words[3]
    assert not head.matched and words[2].end_ms <= head.start_ms <= words[4].start_ms


def test_times_never_run_backwards():
    words = align.script_words(SCRIPT)
    align.align_words(words, spoken("in 1968 uh a head head grew fast so it has 32 billion letters".split()))
    starts = [w.start_ms for w in words]
    assert starts == sorted(starts)


def test_estimator_gives_increasing_times_and_block_pause():
    words = align.script_words(SCRIPT)
    total = align.estimate_words(words)
    assert total > words[-1].end_ms and words[6].start_ms - words[5].end_ms >= 250


def test_block_times_touch_and_cover_duration():
    words = align.script_words(SCRIPT)
    total = align.estimate_words(words)
    times = block_times(SCRIPT, words, total)
    assert times[1][0] == 0 and times[1][1] == times[2][0] and times[2][1] == total


def test_anchor_time_finds_phrase_and_partial_word():
    words = align.script_words(SCRIPT)
    align.estimate_words(words)
    block2 = [w for w in words if w.block_id == 2]
    assert anchor_time("32 billion", block2) == block2[2].start_ms
    assert anchor_time("letters", block2) == block2[4].start_ms
    assert anchor_time("missing words", block2) is None


def test_caption_pages_break_on_punctuation_and_stay_short():
    words = align.script_words(SCRIPT)
    align.estimate_words(words)
    pages = caption_pages(words)
    assert all(1 <= len(p["words"]) <= 4 for p in pages)
    assert pages[0]["words"][-1]["text"] == "1968,"
    assert all(a["end_ms"] <= b["start_ms"] for a, b in zip(pages, pages[1:]))


def test_video_segments_fit_screen_time():
    import pytest
    from studio.align import Word
    from studio.timeline import video_segments

    words = [Word("stay", 1, 1000, 1200), Word("unless", 1, 5000, 5300), Word("dosed", 1, 5400, 5800)]
    block = {"id": 1, "visual": {"segments": [{"start": 1, "end": 9}, {"start": 20, "end": 21, "anchor": "unless"}]}}
    segs = video_segments(block, block["visual"], words, 0, 7000)
    assert segs[0] == {"at_ms": 0, "from_ms": 1000, "rate": 1.0}
    assert segs[1]["at_ms"] == 5000 and segs[1]["rate"] == 0.5  # 1 s of footage over 2 s
    block["visual"]["segments"][1]["end"] = 20.2
    with pytest.raises(ValueError, match="too short"):
        video_segments(block, block["visual"], words, 0, 7000)


def test_shot_times_cut_on_anchors():
    import pytest
    from studio.align import Word
    from studio.timeline import shot_times

    words = [Word("six", 1, 0, 300), Word("months", 1, 300, 700), Word("babies", 1, 1500, 2000)]
    block = {"id": 1, "visual": {"type": "title_card"},
             "shots": [{"type": "title_card", "anchor": "babies"}]}
    assert shot_times(block, words, 0, 3000) == [(0, 1500), (1500, 3000)]
    block["shots"].append({"type": "title_card", "anchor": "months"})
    with pytest.raises(ValueError, match="months"):
        shot_times(block, words, 0, 3000)


def test_transcript_is_cached_per_recording(tmp_path, monkeypatch):
    from studio import align as al
    calls = []
    monkeypatch.setattr(al, "transcribe", lambda wav, lang: calls.append(1) or [{"word": "hi", "start": 0, "end": 0.2}])
    wav = tmp_path / "voice.wav"
    wav.write_bytes(b"one")
    assert al.transcript_cached(wav, "en") == [{"word": "hi", "start": 0, "end": 0.2}]
    al.transcript_cached(wav, "en")
    assert len(calls) == 1
    wav.write_bytes(b"two")  # a new recording is transcribed again
    al.transcript_cached(wav, "en")
    assert len(calls) == 2
