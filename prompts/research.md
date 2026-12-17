# Research prompt — fact sheet for one episode

Topic: [TOPIC]

Build a fact sheet for an original short science video. Work from primary sources
(peer-reviewed papers, agency reports). Use at least three independent sources.
Do not summarise, restructure or borrow jokes from anyone else's video.

Output a Markdown file with these sections.

## 1. Sources
One row per source: `id | full citation | DOI | PMCID (if any) | open access? | licence`.
Prefer open-access papers under CC BY or CC0: their full text can be checked automatically
and their figures can be shown on screen.

## 2. Claims
One row per claim: `claim in plain English | source id | exact quote`.
- The quote must be copied character for character from the paper's title, abstract or body.
- One claim per row. A number, a date or a name always needs its own quoted support.
- If you cannot find a quote, leave the claim out. Do not paraphrase into the quote column.
- Every number the narration will say (a price, a year, a count, a percentage) must be in the
  quote of the claim that backs it. The build checks this before any voice is made
  (`require_quote_for_numbers` in every domain) and stops on a number backed only by a claim
  without a quote. The one exception is a claim about a museum object (The Met, Wikimedia
  Commons): its date, maker and title are checked by machine against the catalogue record, so
  write the claim with the record's own words (title as catalogued, maker, date).
- A secondary page (Wikipedia, a news summary) is a lead, not a source for a number: follow it to
  the paper, book or archive it cites and quote that.

## 3. What is uncertain or contested
Limits of the studies, small samples, results that were later challenged.

## 4. Visual leads
- Wikimedia Commons search terms for the organism, place or object.
- Figures in the open-access papers that show the result (figure number and what it shows).
- Numbers that would make a clear chart, each with its claim row.

## 5. Angle
Two or three possible hooks, each one a concrete fact from section 2, not a slogan.

## 6. People and setup
For every experiment in section 2: who did it (full name), where, when, on how many animals or
people, and what they expected to see before they saw it. Each row needs its quote like any claim.
A script may not say "a scientist" or "a team", so a claim without a name here cannot be used.

## 7. What people get wrong
Beliefs a viewer is likely to hold about the topic, written the way the believer would say them,
and the claim row that corrects each.

## 8. Yardsticks
Sizes, weights, times and counts from section 2 that could be compared with something in a
kitchen, a street or a body. Give the number and its claim row; do not write the comparison.

## 9. Owner's take
Leave empty. The owner fills `episodes/<slug>/owner_notes.md` with his own reactions and doubts.
