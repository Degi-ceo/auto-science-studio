# Auto-Science Studio — rules for every agent (Claude Code and Antigravity CLI `agy`)

The source of truth is `PLAN.md`. Claude Code also reads `CLAUDE.md`; this file repeats the hard rules for other agents.

## What we make
Vertical science Shorts in English, 1080x1920, 30 fps, 45-60 s, one story per video, told by a person (see
`prompts/voice_profile.md`). Every fact on screen or in the narration has a source with a verbatim quote.

## Hard rules
- No generated video or generated images for factual content (animals, people, places, experiments, data).
  Real footage, archival images, paper figures and drawn diagrams only. Generated art is allowed only for a
  thumbnail or cover that shows no facts.
- Images and footage: CC0, public domain, CC BY or CC BY-SA, with author and licence recorded.
- No invented quotes, numbers, names or events. If a fact cannot be quoted from a source, leave it out.
- Do not copy another creator's script, jokes or structure. Learn patterns from many videos; vary them per episode.
- Never print, request or store passwords, tokens or API keys in files or chat.

## Division of work
- Claude Code: files, code, rendering, verification of quotes, final quality decisions.
- `agy -p`: web research with sources, analysis of YouTube links and video files, drafts returned as JSON.
  Its output is a draft: Claude checks every fact against the cited source before it enters `script.json`.

## Output format for `agy -p`
- JSON when a schema is given, otherwise Markdown with a source URL after every factual line.
- Timestamps as MM:SS. Say plainly what you could not see, hear or verify.
