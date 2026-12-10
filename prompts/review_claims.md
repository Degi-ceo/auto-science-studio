# Review prompt — does the narration match its sources?

Open `episodes/<slug>/review.md`. For every row, compare the **Narration** with the **Quote**
and write one verdict in the last column:

- `OK` — the narration says what the quote says, no more.
- `OVERSTATED` — the narration is stronger, broader or more certain than the quote.
- `CONTRADICTS` — the narration says something the quote denies.
- `UNSUPPORTED` — part of the narration has no quote behind it.

Judge only what is written. Do not use outside knowledge to rescue a claim: if the quote does
not carry it, it is not `OK`. For anything other than `OK`, add one sentence saying what to
change. Rows whose quote check is `UNVERIFIED_QUOTE` also need a person to look the quote up
in the paper itself; list them at the end.

Do not edit `script.json` and do not set `meta.reviewed`.
