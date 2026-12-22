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

## Rule for the shots (scenes.json)

What is on screen says no more than the sources. For every shot, name the claim quote that each visible
thing comes from: the place, the ship, the building, what people do, the time of day, the weather.
People, ships and buildings are never built from bpy shapes: a place with people in it is a
`parallax_scene` of an archive print of that place (Met, Commons, RMG, Archive), split into planes in
depth; the Blender scenes themselves are only maps, technical cutaways, documents in perspective and an
object on a plinth. Choose a print made at the time or of the event; if none exists, show the nearest
document instead of inventing a scene. Built scenes (cutaways) say "schematic" in the label. A print or an object is
labelled with what its record says (title, maker, date), never with the date of the story when the record
gives another. The shot must show what the voice says at that moment: check each `at` word against the
picture.

## Rule for the edit (scenes.json, any chapter)

The screen reacts to the words. Each shot changes something on a word the voice says: a cut (`at`), a
mark, a hit, or a punch-in (`punches`, zoom 1.1–1.3 on the noun that matters). A number the voice says
can be a `card` (one number, a short kicker and sub line, all of it backed by a claim); never two cards
in a row. Hard cuts (`transition_in: "cut"`) on "But", "Then" and on a verdict; a dip through `black`
only where the story changes act. A chapter after the first may open on a `card` sting with `intro_s`
(about 2 s) before the first word. Vary shot length (about 1.5 to 5 s); no shot longer than 6 s without a
punch-in or a mark inside it.

Made by a person, not a template (the build checks it, `repetition_problems`): never the same kind of shot
twice in a row; at most one `card` and one `map` per chapter; no camera move three shots running; never the
same picture in the same kind of shot twice in an episode. Keep the archive in colour where it is colour
(`print_move`), let the camera go to what the word names (`keys` with `at`), and use one `black` beat of
silence where the story dies, not a card that says so. A real message on screen is a `telegram` tape with the
quote word for word.
