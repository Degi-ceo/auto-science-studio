# Script prompt — fact sheet to script.json

Read `prompts/voice_profile.md` and `schemas/script.schema.json` first.
Write one short (110–170 words of narration, 6–12 blocks) from the fact sheet below.

## Hard rules (the build rejects the script otherwise)
- Output a single JSON object matching `schemas/script.schema.json`. No Markdown fences, no commentary.
- Every block that states a fact has `claims`, each with a `source_id` and an exact `quote`
  taken from the fact sheet. Do not write a claim the quote does not support.
  A block without facts (a joke, a question, a transition) has `"claims": []` and a `no_claim_reason`.
- Every number said or shown must appear in a claim of the same block.
- `meta.reviewed` is always `false`. Only the channel owner sets it to `true`.
- `commons_photo` and `cutout` targets are exact `File:` titles chosen from the output of
  `python -m studio.find_assets "<query>"`. `paper_figure` targets come from
  `python -m studio.find_assets --figures <PMCID>`. Never invent a file name.
- Block 1 shows a real object (photo, cutout, figure), never a title card or a chart.
- At most 3 `sfx` cues. `on_screen_text` is a number, a name or a date, at most 6 words.
- Cue `anchor` is copied literally from that block's narration.

## Editing guidance
- The picture shows exactly what the sentence is about. If nothing real can be shown, use a
  `quote_card` with the source's own sentence.
- Put cues on the word where the thing should appear. Give long blocks (over 6 seconds) a cue
  partway through: an `annotate`, a `reveal` or a `show_text`.
- Use at least one `annotate` cue with a short hand-written label.
- Vary block length. Three-second blocks next to eight-second ones read as edited; equal
  blocks read as slides.

## Fact sheet
[PASTE FACT SHEET HERE]
