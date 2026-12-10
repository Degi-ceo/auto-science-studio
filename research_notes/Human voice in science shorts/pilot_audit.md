# Pilot audit: axolotl script and writing prompts versus the project's own reference material

Scope: `/home/user/auto-science-studio`, read-only. Local citations are `path:line`. Web findings come from
search-engine result summaries only: `forsal.pl`, `demagog.org.pl` and `www.youtube.com` are outside this
session's network allowlist, so no page could be opened and read in full. No TikTok scrape was run (the Apify
scraper would spend the owner's credits). Nothing in the repository was modified.

Measured facts about the current narration (`episodes/axolotl/script.json`, 8 blocks):
169 words (cap is 170), 20 sentences, 0 questions, 0 uses of "you/your", 0 uses of "I/we/my", 2 contractions,
0 named people, 0 analogies, 0 blocks without claims, 6 topics. `studio.lint.lint_script` returns `[]` and
`studio.script.check_script` returns no errors or warnings on it: the script the owner calls "zero human"
passes every automatic check.

---

## What exactly does the reference format do that the current script does not?

### Takeaway
The reference, as documented, is one mechanism per Short told by a visible, named person ("chill PhD friend over
coffee") who reacts on camera, uses everyday analogies, names specific experiments and busts a myth; the pilot is a
six-topic encyclopedia tour with no speaker, no viewer, no analogy and no reaction. The repository holds no verbatim
words from the reference creator at all, so his voice was never specified, only his visuals.

### Cited Findings

**What `docs/format_notes.md` documents**
- Positioning: "hard science told by a chill PhD friend over coffee" — `docs/format_notes.md:7`.
- Shorts are 60–70 s, "fast-paced single-mechanism hooks designed to funnel viewers into long-form episodes" — `docs/format_notes.md:10`.
- A person is on screen: ~35–45% talking head overall, and in Shorts a circular talking-head PiP "during the hook and key reactions" — `docs/format_notes.md:20`, `:31`.
- Captions "with zero dead air between sentences" — `docs/format_notes.md:32`.
- Five devices, documented for long-form only (heading at `:34`): scale or contrast hook / "perspective flip" (`:35`); debunking popular myths early (`:36`); core mechanism through "vivid analogies ... everyday metaphors", with two examples: "Li-ion battery = pumped-storage hydropower plant; mosquito proboscis = 6 surgical needles" (`:37`); "specific universities, sample sizes, and unexpected experimental setups" (`:38`); "nuanced conclusion ... without sensationalist panic" (`:39`).
- The file is explicitly demoted to a visual note: "Kept only as a reference for layout and pacing ideas ... wording of episodes are our own; this file is not a specification" — `docs/format_notes.md:1-2`; same in `PLAN.md:32-33` and `PLAN.md:483-484` ("tylko obserwacje o formacie wizualnym").
- It contains no transcript, no quoted sentence and no opening line from any of the creator's videos (whole file, 39 lines). The topic percentages (`:13-17`) and timings carry no method or sample.

**What the web adds about @doktorztiktoka (search summaries only, pages not opened)**
- He is dr inż. Konrad Skotnicki, a chemist and science populariser; he says he did engineering and master's degrees in chemistry and then a doctorate — [Forsal, Oct 2025](https://forsal.pl/kraj/aktualnosci/artykuly/10498262,nauka-w-epoce-scrollowania-doktor-z-tiktoka-o-tym-jak-wychowywac.html).
- He has a chemistry doctorate and worked for years at a research institute on potential anticancer drugs; topics are exact sciences, space, climate education and ecology — [Demagog podcast page](https://demagog.org.pl/podcast/fake-newsy-medyczne-w-internecie-rozmowa-z-doktorem-z-tiktoka/).
- Reach: over half a million followers and up to 10 million views a month; he says he was among the first to make science content on Polish TikTok — [Forsal](https://forsal.pl/kraj/aktualnosci/artykuly/10498262,nauka-w-epoce-scrollowania-doktor-z-tiktoka-o-tym-jak-wychowywac.html).
- Self-introduction: "Cześć, jestem Konrad i lubię naukę" (first name, first person, a liking stated as an opinion) — [Forsal](https://forsal.pl/kraj/aktualnosci/artykuly/10498262,nauka-w-epoce-scrollowania-doktor-z-tiktoka-o-tym-jak-wychowywac.html); the same sentence opens his YouTube channel description, which also states an opinion: Polish school destroys curiosity about science — [vling channel tracker](https://vling.net/channel/UC6CceWXsggPbNu8gTI6DWng/channel-info).
- YouTube: about 221,000 subscribers, 674 videos, channel created 2022-02-19 (third-party tracker, date of snapshot unknown) — [vling](https://vling.net/channel/UC6CceWXsggPbNu8gTI6DWng/channel-info). Instagram `@doktor_z_tiktoka`: about 357K followers (third-party estimate) — [HypeAuditor](https://hypeauditor.com/fr/instagram/doktor_z_tiktoka/).
- He also has a podcast feed named "Doktor z TikToka", including an interview with the Polish astronaut — [Podcast Republic](https://podcastrepublic.net/podcast/1698967229).

**Device-by-device comparison with the pilot**

| Reference device | Where documented | Pilot |
|---|---|---|
| One mechanism per Short | `docs/format_notes.md:10` | Six chapters in 68 s: head graft, neoteny, regeneration list, lineage experiment, genome size, conservation (`chapter` fields, `episodes/axolotl/script.json` blocks 1–8). About 28 words per topic. |
| A named person speaking, reacting on camera | `docs/format_notes.md:7`, `:31` | No speaker. 0 first-person words, 0 reactions. Talking head is out of scope (`PLAN.md:490`), so words had to carry it and do not. |
| Hook by scale or contrast | `docs/format_notes.md:35` | Right fact (1968 head graft) but never paid off: the video does not return to the grafted head. The cold open is an orphan. |
| Myth-busting | `docs/format_notes.md:36` | Present in structure (blocks 5–6: assumed vs found) but phrased as a review article ("Biologists widely assumed"). The viewer is never told they believe it too. |
| Everyday analogies | `docs/format_notes.md:37` | Zero. The Gemini draft had four ("minor software reboot", "aquatic teenagers forever", "cellular amnesia", "never threw away the embryonic instruction manual" — `docs/axolotl_gemini_voiceover.txt:5`, `:7`, `:9`, `:15`). One was factually wrong (`PLAN.md:497-499`); the rewrite removed all four. |
| Specific labs, sample sizes, unexpected setups | `docs/format_notes.md:38` | "a scientist" (`script.json:63`), "a team" (`script.json:214`). The claim text knows the name de Both (`script.json:66`); the narration does not say it. |
| Nuance and limits | `docs/format_notes.md:39`; `prompts/voice_profile.md:10` | No limitation stated anywhere, although the project has one ready (`PLAN.md:537-538`: the paper does not caption the before/after video). |
| Viewer address | implied by "friend over coffee" `:7` | 0 "you", 0 questions. |

### Inferences
- The owner asked for the reference creator's humanity, but the only file about him was reduced to a layout note, and the voice profile substitutes two American YouTubers (`prompts/voice_profile.md:4`). Nothing in the pipeline describes how Skotnicki actually talks.
- His one verifiable verbal habit is the opposite of the pilot: he opens as a person with a name and a stated liking. The pilot has no "I" anywhere.
- The reference carries much of its humanity in a face (PiP during hook and "key reactions"). With talking head out of scope, every reaction has to be written and spoken; the pilot wrote none. The test voice was espeak-ng (`PLAN.md:543-544`), which will have made the flatness worse on listening.
- Six topics in 169 words is the structural cause of the flat sentences: there is no room for anything but one stated fact per topic.

### Gaps
- How his videos open in practice, his sentence rhythm, his humour, typical Short length and what commenters praise: nothing verifiable found. No transcript or comment data was reachable. To close this: the owner pastes transcripts of 5–10 of his Shorts into the repo, or allows `www.youtube.com`/`www.tiktok.com` in the session network settings, or approves a paid TikTok scrape.
- The 60–70 s length, 35–45% talking-head share and topic percentages come only from `docs/format_notes.md` (written by an earlier model, no sample stated); not confirmed externally.
- Follower and subscriber numbers are from an interview summary and third-party trackers, not from the platforms.

---

## Which specific sentences are the weakest and why?

### Takeaway
Five of eight blocks are near-verbatim paraphrases of the abstract quote they cite, which is why they read as generated. The worst single sentences are "It reacted to things.", "That is from a paper in Science.", "Axolotls are salamanders that never grow up.", "Each tissue made a limited set of cell types." and "The genome is a monster too."

### Cited Findings

**Paraphrase of the abstract, block by block** (narration and quote side by side in `episodes/axolotl/review.md:8-20`)
- Block 1: quote "grow rapidly and show many reactions characteristic of normal axolotl heads" → narration "The extra head grew. It reacted to things."
- Block 2: quote "The behavior of the transplants is independent of that of the host animals." → "The second head behaved on its own, whatever its host did."
- Block 4: quote "life-long regeneration of ... limbs, brain, spinal cord, heart, and tail" → "Limbs, tail, spinal cord, heart. Even brain. For their whole lives."
- Block 5: quote "wide acceptance that limb tissues dedifferentiate to form pluripotent cells" → "Biologists widely assumed the cells at a wound wipe their identity".
- Block 6: quotes "each tissue produces progenitor cells with restricted potential" and "Cells keep a memory of their tissue origin" → "Each tissue made a limited set of cell types. The cells keep a memory of where they came from."

**Line-by-line critique**

Block 1 — `script.json:63`
> "In 1968, a scientist grafted the head of one axolotl onto the back of another. The extra head grew. It reacted to things."
- Flat: "a scientist" is nameless although the claim names de Both (`script.json:66`). "It reacted to things" is the vaguest sentence in the script; it compresses "many reactions characteristic of normal axolotl heads" into nothing. "grew" drops the source's own "rapidly" (`script.json:68`).
- Missing device: a concrete image (which reactions) and a speaker's reaction to the most disturbing fact in the video. The hook states the event and moves on.

Block 2 — `script.json:100`
> "That is from a paper in Science. The second head behaved on its own, whatever its host did."
- Flat: the first sentence is a footnote read aloud; the quote card on screen already shows the citation (visual `quote_card`, target `deboth1968`). It spends 7 words in seconds 5–8, the part of a Short that decides retention. The second sentence delivers "two wills in one body" in the grammar of a lab report.
- Missing device: translation into plain picture plus reaction. Also the pay-off: the head graft is never mentioned again after this block.

Block 3 — `script.json:125`
> "Axolotls are salamanders that never grow up. They keep their gills and stay underwater for life, unless a lab doses them with thyroid hormone."
- Flat: "X are Y that Z" is a Wikipedia lead sentence. The only surprising part (one hormone dose turns it into a different-looking animal, and the real footage is on screen) is buried in an "unless" clause.
- Missing device: pointing at the picture. The visual is real before/after video with hand labels "gills" / "gills gone" (cues in block 3), and the narration never says "look" or "watch". A present human narrates what is on screen. Also missing: the analogy slot (the Gemini draft's "aquatic teenagers forever", `docs/axolotl_gemini_voiceover.txt:7`).

Block 4 — `script.json:186`
> "And they rebuild themselves. Limbs, tail, spinal cord, heart. Even brain. For their whole lives."
- Flat: a list in four fragments, reordered from the quote. The fragment rule (`prompts/voice_profile.md:7`) applied mechanically; 8 of the script's 20 sentences have six words or fewer, so the rhythm is telegraphic rather than spoken. On-screen text "LIFELONG REGENERATION" is a slogan.
- Missing device: contrast with the viewer's own body (the reference's "scale or contrast" hook, `docs/format_notes.md:35`). A list has no stakes until it is set against what a human does with the same injury.

Block 5 — `script.json:214`
> "Biologists widely assumed the cells at a wound wipe their identity and start from zero. In 2009, a team tagged those cells with a glowing protein to check."
- Flat: "widely assumed" is the abstract's "wide acceptance"; "a team" is nameless and placeless. Longest block (28 words) with no breath.
- Missing device: this is the myth-bust (`docs/format_notes.md:36`) and the "unexpected experimental setup" (`:38`) in one, and neither is played. No question to the viewer, no name, no lab, no "here is the clever part" for glowing cells.

Block 6 — `script.json:250`
> "They don't. Each tissue made a limited set of cell types. The cells keep a memory of where they came from."
- "They don't." is the best beat in the script. Then: "Each tissue made a limited set of cell types" is abstract-speak with no example, and the last sentence is the paper's title almost word for word (`review.md:18`). The source itself says "Surprisingly" (`review.md:17`) and the narration drops the only emotion the paper offered.
- Missing device: one concrete example of the restriction, and jargon-then-translation (`prompts/voice_profile.md:8`): "dedifferentiation", "blastema" never appear.

Block 7 — `script.json:280`
> "The genome is a monster too. 32 billion letters of DNA, read in 2018."
- Flat: "too" refers to nothing (nothing earlier was called a monster). A big number with no yardstick is noise; the fact sheet has the yardstick, 10× the human genome (`episodes/axolotl/fact_sheet.md:6`). "read in 2018" is a date nobody needs. The block has no link to regeneration; it is a listicle item, and it takes the episode's only chart.
- Missing device: comparison, and a reason for being in this video. Candidate for deletion under a single-mechanism rule.

Block 8 — `script.json:319`
> "The catch: in the wild it comes from one lake, Xochimilco, and it is critically endangered. An animal that regrows its heart can't regrow its lake."
- "can't regrow its lake" is the only authored line in the script. But: "The catch:" is a label instead of a turn; "it is critically endangered" is Red List wording with on-screen text repeating it; no cause is given. The closing aphorism has the same shape as the Gemini draft's ending ("you can regrow a brain, but you still can't out-regenerate polluted water", `docs/axolotl_gemini_voiceover.txt:19`) and collides with the project's own ban on neat summary endings (`prompts/voice_profile.md:19`), which nothing checks.
- Missing device: the numbers that make the collapse felt, and the nuanced close (`docs/format_notes.md:39`).

**Ranking, weakest first**
1. "It reacted to things." (`script.json:63`) — vague where the source is specific.
2. "That is from a paper in Science." (`script.json:100`) — citation as dialogue.
3. "Axolotls are salamanders that never grow up." (`script.json:125`) — encyclopedia lead.
4. "Each tissue made a limited set of cell types." (`script.json:250`) — abstract paraphrase, no example.
5. "The genome is a monster too. 32 billion letters of DNA, read in 2018." (`script.json:280`) — dangling "too", number without scale, off-topic.
6. "Biologists widely assumed ... In 2009, a team ..." (`script.json:214`) — nameless actors.

**Vivid facts available but unused**

In `episodes/axolotl/fact_sheet.md` (an unverified Gemini "clean room" sheet; `PLAN.md:495` requires each point to be checked in the source before use):
- Grafted heads "lived up to 65 weeks" — `fact_sheet.md:3`. Unverified, paper not open access (`PLAN.md:505-506`).
- "one two-headed female reproduced" — `fact_sheet.md:3`. The strongest unused fact in the project. Unverified.
- Forced metamorphosis "shortens lifespan and impairs regeneration" — `fact_sheet.md:4`. Gives block 3 a consequence.
- Regeneration "without scar tissue"; also liver and eyes — `fact_sheet.md:5`. Gives the human contrast block 4 lacks.
- Genome is "10x human genome" — `fact_sheet.md:6`.
- "Macrophages are essential for scar-free healing; repeated amputation >5x causes fibrosis" — `fact_sheet.md:6`. A limit of the superpower: exactly the "nuance" the voice profile asks for (`prompts/voice_profile.md:10`).
- Wild density "~6,000/km² (1998) to ~100/km² (2008), ~36/km² (2014)", "50–1,000 wild adults today due to urbanization and invasive carp/tilapia" — `fact_sheet.md:7`. Block 8 uses none of it; the primary source is still to be found (`PLAN.md:501-503`).

Already inside the script's own claims but not spoken:
- The name de Both — `script.json:66`. "grow rapidly" — `script.json:68`. "Surprisingly" — `review.md:17`. "GFP" as the glowing protein's name — `review.md:16`. "endemic to Lake Xochimilco" — `review.md:20`.
- The honest caveat that the paper does not caption the before/after video — `PLAN.md:537-538`.

In `docs/fact_sheets/` (no episode uses them yet; all unverified, no sources or quotes attached):
- `li_ion_fires.md:4`: the fire makes its own oxygen above 200 °C, so blankets and foam cannot smother it. `:6`: Hume recycling plant, Canberra, 26 Dec 2022, 150 tons burned, 80% of the facility destroyed. `:8`: "black mass" is 3–4% lithium, four times richer than Greenbushes ore.
- `roman_telescope.md:3`: the mirror was a gift from a cancelled spy-satellite programme. `:5`: Hubble's 411-shot Andromeda mosaic in two exposures; a 186 kg mirror versus Hubble's 828 kg; one image fills 36 4K monitors. `:6`: rogue planets possibly up to 20 times more numerous than stars.

### Inferences
- The rewrite that fixed the Gemini draft's factual errors (`PLAN.md:493-508`) removed every analogy and reaction along with the errors and put nothing back. The Gemini draft (233 words, `docs/axolotl_gemini_voiceover.txt`) had voice and wrong facts; the current script has right facts and no voice.
- The safest sentence under this pipeline is a paraphrase of the quote, and that is what the writer produced.
- Cutting block 7 and the definition in block 3 would free about 35 words for the head graft and the lineage experiment, which are the two things only this video has.

### Gaps
- Which reactions de Both's grafted heads showed, the 65 weeks and the reproducing two-headed female cannot be used until someone reads the 1968 paper (not open access).
- A concrete example for block 6 (which tissue makes what) and the names and institute behind the 2009 experiment are not in the fact sheet; they need quotes from Kragl et al.
- No primary source yet for the Xochimilco density numbers.

---

## Which pipeline rules cause this, file and line?

### Takeaway
No rule asks for voice and several make it costly: the review standard "says what the quote says, no more", the block model where anything that is not a fact needs its own block and its own evidence image, and a script prompt with zero lines about writing. Lint and validators check only the absence of 16 words and 6 shapes, so flat text passes clean.

### Cited Findings

**1. Review standard punishes anything beyond the quote**
- `prompts/review_claims.md:6`: "`OK` — the narration says what the quote says, no more." `:9`: "`UNSUPPORTED` — part of the narration has no quote behind it." The verdict is on the whole block narration (`studio/verify.py:74`), so a fact plus an analogy or a reaction in the same block is `UNSUPPORTED`. `PLAN.md:451` requires zero non-`OK` verdicts.
- Change: judge each claim against its quote, not the whole narration. State that reactions, opinions and clearly figurative comparisons are not claims. Add a separate verdict for an analogy that misstates the mechanism (the "cellular amnesia" case, `PLAN.md:497-499`).
- Note: `build_video.py:63-67` gates only on lint, verify problems and `meta.reviewed`; it does not read the verdict column, so `PLAN.md:451` is enforced by the owner alone.

**2. Block model: non-fact speech needs a separate block, and every block needs evidence**
- `prompts/script_generator.md:8-10`, `studio/script.py:85-88`, `PLAN.md:199`: a block has claims, or `"claims": []` with `no_claim_reason`.
- `schemas/script.schema.json:141-146`: the reason is limited to `transition | joke | question`. No `reaction`, `opinion`, `analogy` or owner anecdote.
- `prompts/script_generator.md:21` ("The picture shows exactly what the sentence is about"), `PLAN.md:26`, `PLAN.md:28`: a joke block needs its own real asset. `studio/script.py:152-153`: a `scene` block must have a claim.
- Result: the pilot has 0 no-claim blocks out of 8.
- Change: let a no-claim beat sit inside a claim block or hold the previous visual; extend the enum (`reaction`, `opinion`, `analogy`, `owner_anecdote`); record the schema change in `PLAN.md` section 10 as `CLAUDE.md:9` requires.

**3. Numbers**
- `prompts/script_generator.md:11`, `studio/verify.py:42-46`, `:66-67`, `PLAN.md:446`: every digit in a narration must appear in a claim of the same block. A no-claim block therefore cannot contain any number ("2 AM", "five seconds"), and a later block cannot call back to "1968" without re-claiming it.
- Change: accept numbers claimed anywhere in the script, and exempt beats marked as owner anecdote or figure of speech.

**4. Length and topic count**
- 110–170 words: `prompts/script_generator.md:4`, `studio/config.py:17`, `studio/script.py:200-205`, `PLAN.md:202`, locked by `tests/test_script.py:58-59`. 6–12 blocks: `studio/config.py:18`. Estimator 150 wpm: `studio/config.py:31`.
- Target length 45–70 s (`PLAN.md:21`); the reference is 60–70 s (`docs/format_notes.md:10`). The pilot is at 169 of 170, so not one reaction line fits.
- Nothing anywhere limits a Short to one mechanism, although the reference is described that way (`docs/format_notes.md:10`).
- Change: add the single-mechanism rule to `prompts/script_generator.md` first; then set the ceiling from the owner's measured speaking rate (about 200 words if he speaks near 175 wpm for 68 s). The cap matters less than the six topics.

**5. `prompts/script_generator.md` contains no writing instruction**
- Lines `:6-18` are JSON, claims, assets, sfx and anchors; `:20-27` are editing. The only pointer to voice is `:3` ("Read `prompts/voice_profile.md`"). No hook, no pay-off, no viewer address, no analogy, no reaction, no limit, no structure.
- Change: add a writing section ahead of the hard rules: one mechanism; the hook must be paid off by the end; at least one sourced yardstick comparison; at least one beat of reaction or opinion; one stated limit; name the people and the place of the experiment; refer to what is on screen.

**6. `prompts/voice_profile.md` describes a pastiche and contradicts itself**
- `:4`: the persona is a blend of Hank Green and Casual Geographic. Neither is the reference creator or the owner.
- `:7` and `:9` hand out canned connectors and catchphrases ("Look,", "Here's the wild part,", "Honestly, iconic behavior", "Nature is completely unhinged"). The pilot uses none of them and nothing replaced them.
- `:11` forbids invented first-person anecdotes; `:23`, the "GOOD (Human)" calibration example, is one ("at 2 AM when one decides my ear is a runway"). Git history shows why: rule 5 used to read "Relatable Micro-Anecdotes: Include brief, grounded first-person moments" in commit `223c746` (`prompts/02_claude_human_voice_profile.md:11`) and was replaced, while the example stayed.
- `:19` bans neat summary endings; block 8 ends on one.
- Change: replace the persona with the owner's own speech (a transcript of him explaining something unscripted) and with transcripts of the reference; delete the catchphrases; fix the example at `:23`; separate first-person opinion (allowed, owner signs off) from first-person events (only real ones).

**7. `studio/lint.py` measures the wrong thing**
- `:4-7` bans 16 words, `:8-15` six shapes; it returns `[]` on the pilot. It has no check that fires on flat text.
- `:9` blocks ordinary speech: `lint_script` on "It's not just me who finds that creepy" returns "'not just X' construction" (tested in memory). `:5` bans "landscape", including a literal one.
- Change: keep the list as warnings. Add warnings for: no "you" and no question in the whole script; zero non-claim beats; no named person; a sentence of the form "X are Y that"; a citation as a sentence ("That is from a paper in"); narration that overlaps its own quote almost word for word.

**8. `prompts/research.md` collects claims, not material for telling**
- `:16-20` wants claim | source | exact quote. `:22-23` asks for limits, which the script then ignores. `:30-31` asks for hooks.
- No section for people, place, sample size and setup (`docs/format_notes.md:38`), for what people wrongly believe (`:36`), or for sourced yardstick comparisons (`:37`). `:7` forbids borrowing jokes, which is right, and offers nothing in their place.
- Change: add sections "People and setup", "What people get wrong", "Yardsticks (each with a quote)" and an empty "Owner's take" for the owner to fill.

**9. `PLAN.md` treats text voice as out of scope**
- Section 1 (`PLAN.md:24-33`) lists what the code enforces: evidence image, source and quote, assets, licences, cuts on words, voice recording, own topics. Nothing about how the text reads. "nie wygląda jak automat" (`PLAN.md:22`) is about the picture.
- Section 8 (`PLAN.md:493-508`) lists six pilot fixes, all corrections or removals. The M5 acceptance test (`PLAN.md:455-456`) is satisfied by a script that passes lint and verification.
- Talking head is out of scope (`PLAN.md:490`).
- Change: add a product rule for voice to section 1 and a voice review step to M5 (read aloud; flag every sentence that could open a Wikipedia article), with the owner's acceptance as the test.

### Inferences
- Ranked by effect: (1) review standard plus block model, (2) no writing instruction and no single-mechanism rule, (3) voice profile that describes nobody real, (4) word cap, (5) banned-word list. The banned words did not cause the flatness; they are just the only thing checked.
- Every incentive points one way: a sentence copied from an abstract passes all gates; a sentence with a reaction risks `UNSUPPORTED`, a new block, a new asset and a blown word cap.
- An analogy rule needs care. The one analogy that was removed for cause ("cellular amnesia") said the opposite of the paper, so analogies must stay reviewable.

### Gaps
- The owner's actual speaking rate is unknown (only an espeak-ng test voice exists, `PLAN.md:543-544`), so the right word ceiling cannot be fixed yet.
- Whether the owner wants numbers inside jokes or anecdotes exempt from the claim rule is a policy decision, not something the files answer.

---

## Is the first-person/opinion/anecdote question handled anywhere?

### Takeaway
Only as a prohibition. Invented first-person anecdotes are banned in two places; the allowance for real ones is a half-sentence with no file, field, prompt input or workflow step behind it, and opinion is not addressed at all. The current script has zero first-person words.

### Cited Findings
- The prohibition: "No invented experiences: Never write first-person anecdotes that did not happen. If the narrator is a real person, they add their own." — `prompts/voice_profile.md:11`; planned in `PLAN.md:480` ("bez zmyślonych anegdot z pierwszej osoby; reszta zasad zostaje").
- The contradiction: the "GOOD (Human)" example is an invented first-person anecdote — `prompts/voice_profile.md:23`.
- No intake for real anecdotes: `prompts/script_generator.md:29-30` takes only a fact sheet; `prompts/research.md` has no owner section; `schemas/script.schema.json:141-146` has no reason for an anecdote or an opinion; `README.md:37-45` goes from script prompt to voice recording with no step where the owner adds his own material.
- Opinion and reaction: the only mention is `prompts/voice_profile.md:9` (react "like a nerd who genuinely respects the engineering"), delivered as two stock phrases. No rule says whether "I think" is allowed.
- Review treats first person as unsupported text: `prompts/review_claims.md:9`, `:11` ("Judge only what is written").
- Who speaks: the plan says the final voice is the owner's own (`PLAN.md:31`) and only the owner sets `meta.reviewed` (`CLAUDE.md:18`, `prompts/script_generator.md:12`), so an owner sign-off already exists and could cover first-person lines.
- Outcome: 0 occurrences of I/we/my/our in 169 words (measured on `episodes/axolotl/script.json`); the Gemini draft had 1 ("the same vertebrate toolkit we do", `docs/axolotl_gemini_voiceover.txt:15`).
- The reference creator introduces himself in the first person by name and states what he likes and what he thinks is wrong with school — [Forsal](https://forsal.pl/kraj/aktualnosci/artykuly/10498262,nauka-w-epoce-scrollowania-doktor-z-tiktoka-o-tym-jak-wychowywac.html), [vling](https://vling.net/channel/UC6CceWXsggPbNu8gTI6DWng/channel-info) (search summaries only).

### Inferences
- The rule was written to stop fabrication and, with no channel for real material, it removed the speaker entirely. A writer who may not invent an anecdote and is given no real one writes no "I".
- Three kinds of first person need separate treatment: invented events (forbidden, keep); the owner's real events (allowed, need an input file such as `episodes/<slug>/owner_notes.md` and a marked beat); reactions and opinions (no event is claimed, so nothing is fabricated, but they are the owner's words and need his sign-off, which `meta.reviewed` can carry).
- Until the owner supplies notes, a script can still say "I" for reaction and opinion; it cannot say "last summer I".

### Gaps
- The owner has not said whether he will narrate as himself by name, what he actually thinks about this topic, or whether he has any real experience with axolotls. None of that is in the repository.
- No evidence was found on how often the reference creator uses personal anecdotes as opposed to opinions; that needs his transcripts.
