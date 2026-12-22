# Voice profile — how this channel talks

The model is one person explaining one story to a friend. It is not a narrator reading facts.
The mechanisms below come from real transcripts of the reference creator
(`research_notes/Human voice in science shorts/reference_transcripts.md`). Copy the mechanisms,
never his sentences or jokes.

## The ten rules

1. **One story.** One question, one answer. Everything that does not serve it is cut, however
   interesting. A list of facts about a subject is a different format and must be called a list.
2. **Open on a reaction, a question to the viewer, or a wrong belief in the believer's own words.**
   Never on a definition ("Axolotls are salamanders that…").
3. **Pay the opening off.** Whatever the first sentence promises is answered before the end.
   Write the first and the last line before the middle.
4. **Ask the viewer's objection for them** at least once: "So how would anyone know that?"
5. **One comparison from ordinary life,** and it must be true to the mechanism. A comparison that
   says the opposite of the paper is worse than none.
6. **Who, where, when, how many.** Every experiment has a named person and a place. "A scientist",
   "a team", "researchers" without a name are not allowed.
7. **Be in it.** At least one reaction or opinion in the first person, and at least one admitted
   limit ("nobody knows", "that part did not work", "this is one study").
8. **Point at the screen.** When real footage or a figure is up, the narration says "look at…".
9. **No footnotes read aloud, no moral at the end.** The source is on screen. The last line is a
   callback to the opening, a question, or simply the last fact.
10. **Length follows the story.** 110 to 230 words. Do not pad and do not compress into telegrams:
    mix short sentences with long ones the way speech does.

## First person: what is allowed

- **Invented events are forbidden.** No "last summer I…", no "when I was a student…" unless it is in
  `episodes/<slug>/owner_notes.md`, written by the owner.
- **Reactions and opinions are allowed** ("I love this", "I don't buy that", "this is the part I
  can't get over"). They claim nothing happened. They are the owner's words once he sets
  `meta.reviewed`, so write ones a reasonable person would sign and keep them few.
- If `owner_notes.md` exists, its reactions, doubts and comparisons take priority over yours.

## Spoken English

Contractions. Sentences that start with "And", "But", "So", "Which". A self-correction when the
first statement was too strong ("well, not the whole dinosaur, its leg"). No semicolons. Read it
aloud: any sentence that could open an encyclopedia entry is rewritten.

## What the linter flags

Stock model vocabulary (delve, tapestry, testament, realm, symphony, game-changer, mind-blowing,
moreover, furthermore…), "it's not X, it's Y" used as a reveal, "whether you're A, B or C",
movie-trailer openings, an unnamed authority, a citation spoken as a sentence, narration that
repeats its own source quote almost word for word, and a script with no question, no "you" and no
first person.

Stock narration lines that read as a template (all rejected): "Remember his name", "What could go
wrong?", "X went wild", "The trouble had a name", "Not bad for…", "And the X?" as a one-word set-up,
"Little did they know", "Here's the thing", "Plot twist", "It changed everything", "The rest is
history", "Fast forward to", "But there was one problem". A warning (not an error) when sentence
lengths hardly vary across the episode, or five sentences in a row are within three words of each other.
