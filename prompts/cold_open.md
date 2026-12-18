# Cold open (blackfiles profile)

A cold open is the first 10–20 seconds of a film, before any title. Write it for the narrator, then fill
`cold_open` in the chapter's `scenes.json`; `studio/blender/pipeline.py` checks the profile before rendering.

## The four beats

1. **Place**: a named place, said first. Not "somewhere in Ireland": "Valentia Island, Ireland."
2. **Date**: day, month, year when the source gives them. A date is a number: it needs a claim with a quote.
3. **Stakes**: what happens if this works, or fails, in one plain sentence. No adjectives doing the work
   ("incredible", "unthinkable"): say the consequence.
4. **Cut before the answer**: end on the open question. The outcome is in `withheld` and must not be said
   anywhere in the chapter (the check reads every block).

## Rules

- 30–45 words for 15–20 s of voice. Short sentences; a full stop where the picture should cut.
- Every fact has a claim with a quote in `script.json`, like any other block; the cold open is not exempt.
- One shot per beat at most, and each shot starts on a word (`at`). The map names the place; a document
  shows the evidence; a hero object carries the stakes.
- Do not tease with a lie: the question must be one the film answers.

## Profile in scenes.json

```json
"cold_open": {
  "place": "Valentia Island",
  "date": "5 August 1858",
  "stakes": "Europe and America can talk in minutes",
  "withheld": ["failed", "dead", "September"]
}
```

`place` and `date` must appear verbatim in the first block's narration; no `withheld` word may appear in
any block.

## Prompt for the script writer

> Write a cold open of 30–45 words for a documentary about {story}. Open with the place, then the date
> ({date}), then what is at stake ({stakes}). Stop on a question before the outcome; do not say any of:
> {withheld}. Use only these sourced facts, each one once: {claims}. Plain words, no superlatives, no
> "imagine", no address to the viewer in the first sentence.
