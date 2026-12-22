import json

import pytest

from studio import tts_text as t


@pytest.mark.parametrize("y,said", [(1858, "eighteen fifty-eight"), (1066, "ten sixty-six"), (1900, "nineteen hundred"),
                                    (1805, "eighteen oh five"), (2000, "two thousand"), (2007, "two thousand seven"),
                                    (2024, "twenty twenty-four")])
def test_years_are_read_in_pairs(y, said):
    assert t.year(y) == said


@pytest.mark.parametrize("n,said", [(1, "first"), (5, "fifth"), (12, "twelfth"), (22, "twenty-second"), (30, "thirtieth")])
def test_ordinals(n, said):
    assert t.ordinal(n) == said


@pytest.mark.parametrize("text,said", [
    ("Valentia Island, Ireland. 5 August 1858.", "Valentia Island, Ireland. The fifth of August, eighteen fifty-eight."),
    ("On August 5, 1858 the cable landed.", "On August fifth, eighteen fifty-eight the cable landed."),
    ("the 1st of May 1805", "The first of May eighteen oh five"),
    ("In 1858 and 1866 they tried.", "In eighteen fifty-eight and eighteen sixty-six they tried."),
    ("The 1850s were busy.", "The eighteen fifties were busy."),
    ("By 2007, it was gone.", "By two thousand seven, it was gone."),
])
def test_dates_and_years_are_spoken(text, said):
    assert t.spoken(text) == said


@pytest.mark.parametrize("text", ["He carried 1858 miles of wire.", "Seven copper strands", "It cost 2,500 pounds."])
def test_numbers_that_are_not_years_stay(text):
    assert t.spoken(text) == text


def test_lexicon_words_are_spliced_in_as_ipa():
    fake = lambda s: f"<{s.strip()}>"
    out = t.with_lexicon("Valentia Island, Ireland.", {"Valentia": "vəlˈɛnʃə"}, fake)
    assert out == "vəlˈɛnʃə <Island, Ireland.>"
    assert t.with_lexicon("no names here", {}, fake) == "<no names here>"


def test_lexicon_load_and_checks(tmp_path):
    assert t.load_lexicon(tmp_path / "none.json") == {}
    p = tmp_path / "pronunciation.json"
    p.write_text(json.dumps({"Valentia": "vəlˈɛnʃə"}), encoding="utf-8")
    assert t.load_lexicon(p) == {"Valentia": "vəlˈɛnʃə"}
    p.write_text(json.dumps({"two words": "x", "Ok": ""}), encoding="utf-8")
    with pytest.raises(t.LexiconError):
        t.load_lexicon(p)
    assert t.unused_entries(["Valentia Island"], {"Valentia": "a", "Heart's": "b"}) == ["Heart's"]
