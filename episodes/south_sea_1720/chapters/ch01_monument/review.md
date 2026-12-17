# Review

Verdict per row: `OK`, `OK (note)`, `OVERSTATED`, `CONTRADICTS` or `UNSUPPORTED` (does the narration say more than, or something different from, the quote?).
`AUTO_OK`: the machine confirmed the claim (quote in the open text, or the Met / Commons record); a release takes it without a verdict, and an owner's verdict still overrides it. `NEEDS_HUMAN`: the reason is in brackets; a person checks the source and writes the verdict.

| Block | Narration | Claim | Quote | Source | Check | Verdict |
|---|---|---|---|---|---|---|
| 1 | This is London losing its mind, drawn by William Hogarth. And he hid the punchline on a monument. Read it: erected in memory of the destruction of this city. Not by fire. By the South Sea, in 1720. | Hogarth's print The South Sea Scheme shows a monument inscribed as erected in memory of the destruction of the city by the South Sea in 1720. | THIS MONUMENT WAS ERECTED IN MEMORY OF THE DESTRUCTION OF THIS CITY BY THE SOUTH SEA IN 1720 | met_396205 | NEEDS_HUMAN (number(s) 1720 not in Met 396205) | OK |
| 2 | The South Sea Company was a trading company with one big trick: it swapped the nation's debt for its own shares. | In 1720 the South Sea Company converted British government debt into its own shares. |  | wiki_south_sea | NEEDS_HUMAN (NO_QUOTE: wiki_south_sea is not a catalogue record the machine can read) | OK |
| 2 | The South Sea Company was a trading company with one big trick: it swapped the nation's debt for its own shares. | South Sea House in London was the company's headquarters; The Microcosm of London shows its Dividend Hall. |  | commons_dividend_hall | NEEDS_HUMAN (the claim says more than Commons File:Microcosm of London Plate 101 - South Sea House, Dividend Hall.jpg (90% of it is there; not in it: headquarter)) | OK |
| 3 | In January a share cost about 128 pounds. By the end of May, 550. That summer it touched a thousand. | South Sea stock was about 128 pounds in January 1720, 550 at the end of May (550 pounds) and close to 1000 pounds that summer; January (128 pounds), May (550 pounds), summer (1000 pounds). |  | wiki_south_sea | NEEDS_HUMAN (NO_QUOTE: wiki_south_sea is not a catalogue record the machine can read) | OK |
| 4 | Would you have stayed off? Almost nobody did. Look at the middle of the picture: a merry-go-round, packed with riders, going nowhere. | At the centre of the print a merry-go-round labelled 'Who'l Ride' carries a crowd of riders. |  | met_396205 | NEEDS_HUMAN (the claim does not name Met 396205's title ('The South Sea Scheme')) | OK |
| 5 | Down on the left, the Devil cuts up Fortune and throws the pieces to the crowd. | The verses under the print describe the crowd swarming about the Devil's shop, who cuts out Fortune's golden haunches. | Who Cuts out (B) Fortunes Golden Haunches | met_396205 | NEEDS_HUMAN (the claim does not name Met 396205's title ('The South Sea Scheme')) | OK (skrótowy opis sceny na rycinie) |
| 6 | Then the music stopped. By the end of September a share was worth about 150 pounds. | By the end of September 1720 South Sea stock had fallen to about 150 pounds; September (150 pounds). |  | wiki_south_sea | NEEDS_HUMAN (NO_QUOTE: wiki_south_sea is not a catalogue record the machine can read) | OK |
| 7 | And here's what gets me: what went in was real. Gold like this coin of George the First, traded for a promise on paper. | A gold two-guinea coin of George I, struck in 1717. |  | met_211376 | AUTO_OK (matches Met 211376) | OK |
| 8 | Hogarth's joke outlived the bubble. Decades later the same picture was engraved again, and the Met keeps both. So which ride are you on now? | A later engraving after Hogarth's design, An Emblematic Print on the South Sea, dates from the late 18th century. |  | met_396202 | AUTO_OK (matches Met 396202) | OK |

## Automatic problems

- none
