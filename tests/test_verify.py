import json

from conftest import FIXTURES
from studio import lint, verify


def test_quote_status():
    full = "Adult axolotls are capable of life‐long regeneration of limbs."
    assert verify.quote_status("capable of life-long  regeneration", full, None) == verify.OK_FULLTEXT
    assert verify.quote_status("capable of flight", full, None) == verify.NOT_FOUND
    assert verify.quote_status("grow rapidly", None, "Heads grow rapidly.") == verify.OK_ABSTRACT
    assert verify.quote_status("grow slowly", None, "Heads grow rapidly.") == verify.UNVERIFIED
    assert verify.quote_status("anything", None, None) == verify.UNVERIFIED


def test_unsupported_number_in_narration(good_script):
    block = good_script["blocks"][6]
    assert verify.unsupported_numbers(block) == []
    block["narration"] = block["narration"].replace("32 billion", "64 billion")
    assert verify.unsupported_numbers(block) == ["64"]


def test_flat_script_is_flagged(good_script):
    """The first pilot was correct and speakerless; the linter must say so."""
    problems = lint.lint_script(good_script)
    assert any("unnamed authority" in p for p in problems)
    assert any("citation read aloud" in p for p in problems)
    assert any("no first person" in p for p in problems)
    assert any("never addressed" in p for p in problems)
    assert any("no question" in p for p in problems)


def test_real_pilot_passes_lint():
    from studio import config, episode
    ep = episode.load_episode(config.episode_dir("axolotl"), draft=True)
    assert lint.lint_voice(ep.all_blocks()) == []
    for ch in ep.chapters:
        assert lint.lint_blocks(ch.view) == [], ch.id


def test_voice_rules_look_at_the_whole_episode():
    # a chapter without "you" is fine when another chapter addresses the viewer
    blocks = [{"id": 1, "narration": "Why would I care?", "claims": []},
              {"id": 1, "narration": "You would.", "claims": []}]
    assert lint.lint_voice(blocks) == []
    assert any("never addressed" in p for p in lint.lint_voice(blocks[:1]))


def test_echo_of_source_quote_is_flagged():
    block = {"id": 1, "narration": "Then each tissue produces progenitor cells with restricted potential, I think?",
             "claims": [{"quote": "we find that each tissue produces progenitor cells with restricted potential."}]}
    assert any("repeats its source quote" in p for p in lint.lint_script({"blocks": [block]}))


def test_number_claimed_elsewhere_may_be_said_again(good_script):
    late = good_script["blocks"][7]
    late["narration"] += " Remember 1968?"
    assert verify.unsupported_numbers(late) == ["1968"]
    assert verify.unsupported_numbers(late, good_script) == []


def test_gemini_script_is_flagged():
    old = json.loads((FIXTURES / "axolotl_gemini.json").read_text())
    blocks = [{"id": b["block_id"], "narration": b["narration"]} for b in old]
    problems = lint.lint_script({"blocks": blocks})
    assert problems


def test_verdicts_survive_rebuild_until_text_changes(tmp_path):
    row = {"block": 1, "narration": "A | B", "claim": "c", "quote": "q", "source": "s", "status": verify.OK_ABSTRACT}
    path = verify.write_review([row], [], [], tmp_path)
    path.write_text(path.read_text().replace("| QUOTE_IN_ABSTRACT |  |", "| QUOTE_IN_ABSTRACT | OK |"))
    assert "| OK |" in verify.write_review([row], [], [], tmp_path).read_text()
    changed = dict(row, narration="A | B and more")
    assert "| OK |" not in verify.write_review([changed], [], [], tmp_path).read_text()
