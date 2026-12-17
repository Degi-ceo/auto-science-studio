# Script prompt — fact sheet to episode.json and chapter scripts

Read `prompts/voice_profile.md`, `schemas/episode.schema.json` and `schemas/chapter_script.schema.json` first.
Read `episodes/<slug>/owner_notes.md` if it exists: the owner's reactions and doubts go in first.
Write one short (110–230 words of narration, 5–12 blocks) from the fact sheet below.

## Writing (do this before any JSON)
1. Pick ONE story from the fact sheet: a question and its answer, with a person, a place and a date.
   Leave every other fact out.
2. Write the first line and the last line. The first is a reaction, a question to the viewer or a
   wrong belief; the last pays the first off.
3. Write the middle as you would tell it aloud, following all ten rules of the voice profile.
4. Only then split it into blocks. A block is one thought, not one sentence: a reaction or a
   question normally lives inside a fact block, next to the fact it reacts to.
5. Group the blocks into chapters: a chapter is a stretch the story could pause on (a new question,
   a jump in time or place). A short may be one chapter. Pictures are not part of the script: they
   are planned afterwards in each chapter's `storyboard.json`.

## Hard rules (the build rejects the script otherwise)
- Output a single JSON object `{"episode": <episode.json>, "chapters": {"<chapter id>": {"blocks": [...]}}}`:
  `episode` matches `schemas/episode.schema.json` (meta with `domain` and `format`, the shared
  `sources` keyed by id, the `chapters` in order), each chapter matches `schemas/chapter_script.schema.json`
  and numbers its blocks from 1. No Markdown fences, no commentary.
- Every block that states a fact has `claims`, each with a `source_id` and an exact `quote`
  taken from the fact sheet. Do not write a claim the quote does not support.
  Reactions, opinions, questions and comparisons need no claim. A block made only of those has
  `"claims": []` and a `no_claim_reason` (`transition`, `joke`, `question`, `reaction`, `opinion`,
  `analogy`, `owner_anecdote`). `owner_anecdote` is allowed only for events written in `owner_notes.md`.
- Every number said must appear in a claim somewhere in the script; every number shown on screen
  must appear in a claim of the same block.
- `meta.reviewed` is always `false`. Only the channel owner sets it to `true`.
- `commons_photo` and `cutout` targets are exact `File:` titles chosen from the output of
  `python -m studio.find_assets "<query>"`. `paper_figure` targets come from
  `python -m studio.find_assets --figures <PMCID>`. Never invent a file name.
- Block 1 shows a real object (photo, cutout, figure), never a title card or a chart.
- At most 3 `sfx` cues. `on_screen_text` is a number, a name or a date, at most 6 words.
- Cue `anchor` is copied literally from that block's narration.
- `shots[].anchor` is copied literally from the narration, and shots are listed in spoken order.

## Editing guidance
- The picture shows exactly what the sentence is about. If nothing real can be shown, use a
  `quote_card` with the source's own sentence.
- Something new appears on screen at least every 3.5 seconds (about 9 spoken words): a new shot,
  an `annotate`, a `reveal` or a `show_text`. Prefer a new shot; the build warns otherwise.
- Put cues on the word where the thing should appear.
- Use at least one `annotate` cue with a short hand-written label.
- Vary block length. Three-second blocks next to eight-second ones read as edited; equal
  blocks read as slides.

## Fact sheet
[PASTE FACT SHEET HERE]
