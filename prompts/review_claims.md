# Review prompt — do the claims match their sources?

Open `episodes/<slug>/review.md`. Each row is one **claim** with its **quote**. Compare the claim,
and the part of the narration that states it, with the quote, and write one verdict in the last column:

- `OK` — the narration states this fact no more strongly than the quote does.
- `OVERSTATED` — stronger, broader or more certain than the quote.
- `CONTRADICTS` — says something the quote denies.
- `UNSUPPORTED` — the narration states a fact about the world that no claim of this script covers.
- `BAD_ANALOGY` — a comparison that misrepresents the mechanism the quote describes.

What is not a claim and needs no quote: the narrator's reactions and opinions ("I love this",
"which is a problem"), questions, plainly figurative comparisons that are true to the mechanism,
and logical steps from one quoted fact to the next. Do not mark those `UNSUPPORTED`.
A first-person statement that something happened to the narrator is a factual claim: it is
`UNSUPPORTED` unless it appears in `episodes/<slug>/owner_notes.md`.

Judge only what is written. Do not use outside knowledge to rescue a claim. For anything other
than `OK`, add one sentence saying what to change. Rows whose quote check is `UNVERIFIED_QUOTE`
also need a person to look the quote up in the paper itself; list them at the end.

Then read the whole narration aloud once and list, under "Voice", every sentence that could open
an encyclopedia entry or that no particular person would say.

Do not edit `script.json` and do not set `meta.reviewed`.
