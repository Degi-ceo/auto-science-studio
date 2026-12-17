import pytest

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


# --- pause tightening (PR 1) ------------------------------------------------------------------------

def _speech(parts, sr=48000):
    """Alternating silence and tone: parts = [silence_ms, tone_ms, silence_ms, ...]."""
    import numpy as np
    out = []
    for i, ms in enumerate(parts):
        n = sr * ms // 1000
        t = np.arange(n) / sr
        out.append(np.zeros(n) if i % 2 == 0 else 0.3 * np.sin(2 * np.pi * 220 * t))
    return np.concatenate(out)


def _pauses_ms(x, sr=48000):
    from studio import audio
    return [round((b - a) * 1000 / sr) for a, b in audio.quiet_runs(x, sr)]


def test_inner_pauses_over_320ms_become_180ms_edges_kept():
    from studio import audio
    x = _speech([200, 300, 500, 300, 250, 300, 900, 300, 400])
    y, cuts = audio.tighten_pauses(x, 48000)
    assert len(cuts) == 2
    assert _pauses_ms(x) == [200, 500, 250, 900, 400]
    assert _pauses_ms(y) == [200, 180, 250, 180, 400]
    assert abs(len(x) - len(y) - 48 * (500 - 180 + 900 - 180)) <= 48 * 10


def _wav(path, x, sr=48000):
    import wave

    import numpy as np
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())


@pytest.mark.parametrize("fmt", ["short_9x16", "long_16x9"])
def test_tightening_runs_for_shorts_only(tmp_path, fmt):
    from studio import audio, config
    src = tmp_path / "raw.wav"
    _wav(src, _speech([200, 800, 700, 800, 300]))
    dest = tmp_path / "voice.wav"
    cuts = audio.normalize_voice(src, dest, tighten=config.FORMATS[fmt]["tighten_pauses"])
    before, after = audio.duration_ms(src), audio.duration_ms(dest)
    if fmt == "short_9x16":
        assert len(cuts) == 1 and 500 <= before - after <= 540
    else:
        assert cuts == [] and abs(before - after) <= 5
