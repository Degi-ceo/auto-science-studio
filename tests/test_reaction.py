import json

from studio import reaction, watch


def W(text, start, end=None):
    return {"text": text, "start_ms": start, "end_ms": end if end is not None else start + 300}


WORDS = [W("In", 0), W("1858", 300), W("William", 700), W("Thomson", 1000), W("tested", 1400), W("the", 1700),
         W("cable.", 1900), W("The", 2400), W("cable", 2600), W("failed.", 2900), W("A", 3400), W("cable", 3600),
         W("again.", 3900)]


def tl(at, duration=4500, camera=()):
    return {"duration_ms": duration, "events": [{"at_ms": t, "do": "enter", "on": "x"} for t in at],
            "camera": list(camera)}


def test_key_phrases_join_names_and_count_topics_once():
    ph = reaction.key_phrases(WORDS)
    assert [(p["text"], p["kind"]) for p in ph] == [("1858 William Thomson", "name"), ("cable", "topic")]
    assert ph[0]["start_ms"] == 300 and ph[0]["end_ms"] == 1300


def test_sentence_start_is_not_a_name_but_a_declared_name_is():
    flags = reaction.key_flags(["The", "cable.", "Whitehouse", "spoke."])
    assert flags[0] is None and flags[2] is None     # sentence-initial and never seen mid-sentence
    assert reaction.key_flags(["The", "cable.", "Whitehouse", "spoke."], ["Wildman Whitehouse"])[2] == "name"


def test_reaction_counts_events_near_the_words_and_gaps():
    m = reaction.measure(tl([350, 2000, 3500]), WORDS)
    assert m["rate"] == 1.0 and m["gaps"] == [] and m["max_gap_s"] == 1.65
    m = reaction.measure(tl([4400]), WORDS)
    assert m["rate"] == 0.0 and m["misses"][0]["text"] == "1858 William Thomson"
    assert m["gaps"][0]["s"] == 4.4
    probs = reaction.problems(m)
    assert "answers 0% of the key words" in probs[0] and "'1858 William Thomson' 0.3s" in probs[0]
    assert "stretches without any change on screen" in probs[1]


def test_exits_slow_drifts_and_moves_that_change_nothing_are_not_reactions():
    K = lambda at, dur, scale, x=960, cut=False: {"at_ms": at, "dur_ms": dur, "cut": cut, "x": x, "y": 540,
                                                  "scale": scale}
    t = {"duration_ms": 3000, "width": 1920,
         "events": [{"at_ms": 400, "do": "exit", "on": "x"}, {"at_ms": 1200, "do": "push", "on": "x"},
                    {"at_ms": 2500, "do": "pull"}],
         "camera": [K(0, 0, 1.0, cut=True), K(900, 5000, 1.3), K(1200, 600, 1.4),
                    K(2500, 600, 1.4)]}           # the pull ends where the camera already is: no change
    assert reaction.visual_times(t) == [1200]


def test_watch_reads_the_chapter_measures(tmp_path):
    ep = tmp_path / "ep"
    for cid in ("ch01", "ch02"):
        (ep / "chapters" / cid / "output").mkdir(parents=True)
        (ep / "chapters" / cid / "output" / "reaction.json").write_text(
            json.dumps(reaction.measure(tl([350, 2000, 3500]), WORDS)))
    (ep / "output").mkdir()
    rows = watch.reaction_rows(ep / "output" / "final_long_16x9.mp4")
    assert list(rows) == ["ch01", "ch02"]
    assert list(watch.reaction_rows(ep / "chapters" / "ch02" / "output" / "chapter_long_16x9.mp4")) == ["ch02"]
    assert "| ch01 |" in reaction.table(rows)
