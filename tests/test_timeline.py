import pytest

from studio import align, timeline


def _script(cues):
    return {
        "meta": {"format": "short"},
        "sources": [{"id": "s1", "citation": "Duméril 1866"}],
        "blocks": [{
            "id": 1, "chapter": "A",
            "narration": "Nobody was planning any science. Then it happened anyway.",
            "claims": [{"text": "t", "source_id": "s1", "quote": "q"}],
            "visual": {"type": "scene", "target": "kinetic_headline", "params": {
                "lines": [{"text": "Nobody"}, {"text": "was planning any", "size": "m", "tone": "dim"},
                          {"text": "science", "size": "xl", "tone": "accent"}], "strike": 2}},
            "cues": cues,
        }],
    }


def _build(script, tmp_path):
    words = align.script_words(script)
    duration = align.estimate_words(words)
    return timeline.build(script, {}, words, duration, False, True, tmp_path)[0]


def test_scene_params_reach_the_timeline_and_captions_are_muted(tmp_path):
    cues = [{"anchor": a, "action": "reveal"} for a in ("Nobody", "was planning", "science")]
    tl = _build(_script(cues), tmp_path)
    shot = tl["blocks"][0]["shots"][0]
    assert shot["visual"]["scene"] == "kinetic_headline"
    assert len(shot["visual"]["params"]["lines"]) == 3
    assert tl["captions"] == []  # the scene shows the spoken words itself


def test_scene_without_its_reveal_cues_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="needs 3 reveal"):
        _build(_script([{"anchor": "Nobody", "action": "reveal"}]), tmp_path)


def test_speech_spans_merge_short_pauses():
    w = [align.Word("a", 1, 0, 300), align.Word("b", 1, 500, 900), align.Word("c", 1, 1600, 2000)]
    assert timeline.speech_spans(w) == [[0, 900], [1600, 2000]]


def test_mix_graph_ducks_music_and_places_effects():
    from studio import mix
    tl = {"duration_ms": 5000, "audio": {"voice": "audio/voice.wav", "music": "audio/music.wav"},
          "blocks": [{"events": [{"at_ms": 1200, "action": "sfx", "src": "audio/sfx/hit.wav"},
                                 {"at_ms": 900, "action": "reveal"}]}]}
    inputs, graph = mix.filter_graph(tl)
    assert inputs == ["audio/voice.wav", "audio/music.wav", "audio/sfx/hit.wav"]
    assert "[music][sc]sidechaincompress" in graph      # the voice is the key, the music is what gets turned down
    assert "adelay=1200:all=1" in graph
    assert "amix=inputs=3:normalize=0" in graph
