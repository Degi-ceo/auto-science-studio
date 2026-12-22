# Sound library

The channel's own music and effects (studio/library.py). Only files you have the right to use:
your own recordings, bought licences, or CC0. Nothing here is generated or downloaded by the build.

- `music/<mood>/` — tracks for a chapter's `mood` in episode.json (tension, wonder, triumph, melancholy,
  investigation, calm). A chapter's explicit `music` wins over its mood.
- `sfx/<event>/` — short .wav effects laid on timeline events: `document_enter` (a print, cutout or footage
  enters), `title_card`, `stamp`, `chart` (a chart is drawn). 2-4 variants per folder so repeats differ.

Picks are deterministic. An empty folder does not stop a build: it goes without and lists the files it
needs in `episodes/<slug>/output/library_needs.md`. Put a note of each file's licence next to it.
