"""Publication package: upload.md and editor_notes.md from what the build wrote."""
import copy
import json
import shutil

import pytest

from studio import config, package
from studio.episode import load_episode

TULIPS = config.EPISODES_DIR / "tulips"
FIGURES = {"final": {"i": -14.0, "tp": -2.0}, "length_s": 163.1,
           "chapters": [{"id": "ch01_bulb", "start_s": 0.0}, {"id": "ch02_archives", "start_s": 90.0}]}
YT = "0:00 The onion that cost a fortune\n1:30 What the archives say\n"
SRC = "The tulip crash that wasn't\n\nSources\n- Mackay (1841) https://www.gutenberg.org/ebooks/24518\n"


@pytest.fixture
def ep():
    return load_episode(TULIPS, draft=True)


def _sheet(ep, gate="pass", draft=True, figures=FIGURES):
    film = TULIPS / "output" / "final_long_16x9_draft.mp4"
    return package.upload_md(ep, film, figures, YT, SRC, gate, draft)


def test_the_description_holds_summary_chapters_sources_and_generated_parts(ep):
    text, errors = _sheet(ep)
    assert errors == []
    desc = text.split("```")[1]
    assert desc.strip().startswith(ep.data["publish"]["summary"][:30])
    assert "0:00 The onion that cost a fortune" in desc
    assert "Sources\n- Mackay" in desc and "The tulip crash that wasn't" not in desc
    assert "narration voice (ElevenLabs)" in desc


def test_two_chapters_are_too_few_for_youtube_to_show_them(ep):
    text, _ = _sheet(ep)
    assert "## Not ready" in text and "only from 3 timestamps" in text


def test_a_draft_an_unreviewed_script_and_a_failed_gate_are_not_ready(ep):
    text, _ = _sheet(ep, gate="FAIL: picture frozen 1.0-5.0 s")
    assert "draft render" in text and "`meta.reviewed` is false" in text and "picture frozen" in text
    text, _ = _sheet(ep, gate=None)
    assert "no watch report" in text


def test_youtube_limits_stop_the_package(ep):
    ep.data["meta"]["title"] = "x" * 101
    ep.data["publish"]["tags"] = ["tag" * 20] * 10
    _, errors = _sheet(ep)
    assert any("title" in e for e in errors) and any("tags" in e for e in errors)


def test_the_pinned_comment_counts_claims_per_source_and_chapter(ep):
    text, _ = _sheet(ep)
    pinned = text.split("## Pinned comment")[1]
    n = sum(1 for ch in ep.chapters for b in ch.view["blocks"] for c in b.get("claims", [])
            if c["source_id"] == "mackay1841" and ch.id == "ch01_bulb")
    assert f"The onion that cost a fortune ({n})" in pinned


def test_the_gate_is_read_only_from_the_report_of_this_film(tmp_path):
    film = tmp_path / "final_long_16x9.mp4"
    report = "# Watch report: final_long_16x9_draft.mp4\n\n## Gate\n\n- pass\n"
    assert package._gate(report, film) is None
    assert package._gate(report.replace("_draft", ""), film) == "pass"


def test_a_missing_publish_block_or_render_is_an_error(tmp_path):
    d = tmp_path / "tulips"
    shutil.copytree(TULIPS, d, ignore=shutil.ignore_patterns("output", "*.mp3", "audio", "stills"))
    shutil.copy(TULIPS / "manual" / "music.mp3", d / "manual" / "music.mp3")
    shutil.copy(TULIPS / "manual" / "archives.mp3", d / "manual" / "archives.mp3")
    data = json.loads((d / "episode.json").read_text())
    data.pop("publish")
    (d / "episode.json").write_text(json.dumps(data))
    with pytest.raises(package.PackageError) as e:
        package.package(d, draft=True)
    msg = "\n".join(e.value.errors)
    assert "no `publish` block" in msg and "build the film first" in msg


def test_editor_notes_give_each_chapter_its_start_and_music(ep):
    plans = {"ch01_bulb": "# Shot plan: a\n\n## 1. beat\n", "ch02_archives": "# Shot plan: b\n\n## 1. beat\n"}
    notes = package.editor_notes(ep, copy.deepcopy(FIGURES), plans)
    assert "Starts at 90.00 s" in notes and "`manual/archives.mp3`" in notes
    assert "### 1. beat" in notes and "# Shot plan" not in notes


def test_what_must_be_settled_before_a_public_upload_stays_out_of_the_description(ep):
    ep = copy.copy(ep)
    ep.data = copy.deepcopy(ep.data)
    ep.data["publish"]["before_public"] = ["confirm the music licence"]
    text, errors = _sheet(ep)
    assert errors == []
    not_ready = text.split("## Not ready", 1)[1].split("## Files", 1)[0]
    assert "before a public upload: confirm the music licence" in not_ready
    assert "music licence" not in text.split("```")[1]   # the description


def test_rows_of_review_md_without_ok_are_not_ready(ep):
    text, _ = _sheet(ep)
    rows = package.rows_not_ok(ep.chapters[0].dir / "review.md")
    assert rows and all(f"{ep.chapters[0].id}: {r}" in text for r in rows)
