from studio import align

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
