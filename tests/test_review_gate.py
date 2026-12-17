from studio import lint, verify


def _review(tmp_path, verdicts):
    rows = "\n".join(f"| {b} | narration {b} | claim {b} | | src | NO_QUOTE | {v} |" for b, v in verdicts)
    path = tmp_path / "review.md"
    path.write_text("# Review\n\n| Block | Narration | Claim | Quote | Source | Quote check | Verdict |\n"
                    "|---|---|---|---|---|---|---|\n" + rows + "\n\n## Automatic problems\n\n- none\n")
    return path


def test_a_release_needs_ok_in_every_row(tmp_path):
    assert verify.rows_not_ok(_review(tmp_path, [(1, "OK"), (2, "OK")])) == []
    bad = verify.rows_not_ok(_review(tmp_path, [(1, "OK"), (2, ""), (3, "OVERSTATED")]))
    assert bad == ["review.md row 2 (block 2): verdict missing, needs OK (NO_QUOTE)",
                   "review.md row 3 (block 3): verdict 'OVERSTATED', needs OK"]


def test_a_missing_review_is_not_approved(tmp_path):
    assert verify.rows_not_ok(tmp_path / "review.md") == ["review.md is missing"]


def test_the_release_gate_survives_a_rebuild_of_review_md(tmp_path):
    rows = [{"block": 1, "narration": "n", "claim": "c", "quote": "", "source": "s", "status": "NO_QUOTE"}]
    path = verify.write_review(rows, [], [], tmp_path)
    assert verify.rows_not_ok(path) == ["review.md row 1 (block 1): verdict missing, needs OK (NO_QUOTE)"]
    path.write_text(path.read_text().replace("| NO_QUOTE |  |", "| NO_QUOTE | OK |"))
    assert verify.rows_not_ok(verify.write_review(rows, [], [], tmp_path)) == []


def test_a_quote_read_aloud_on_purpose_is_not_linted():
    quote = "THIS MONUMENT WAS ERECTED IN MEMORY OF THE DESTRUCTION OF THIS CITY"
    block = {"id": 1, "narration": "Read it: erected in memory of the destruction of this city.",
             "claims": [{"text": "x", "source_id": "s", "quote": quote}]}
    assert any("repeats its source quote" in p for p in lint.lint_blocks({"blocks": [block]}))
    block["claims"][0]["read_aloud"] = True
    assert not any("repeats its source quote" in p for p in lint.lint_blocks({"blocks": [block]}))


def test_an_ok_with_the_owners_note_passes_the_gate(tmp_path):
    from studio.verify import rows_not_ok
    head = "| Block | Narration | Claim | Quote | Source | Quote check | Verdict |\n|---|---|---|---|---|---|---|\n"
    p = tmp_path / "review.md"
    p.write_text(head + "| 1 | n | c | q | s | OK | OK (a short description of the print) |\n"
                 "| 2 | n | c | q | s | OK | OK, sort of |\n", encoding="utf-8")
    assert rows_not_ok(p) == ["review.md row 2 (block 2): verdict 'OK, sort of', needs OK"]
