# AI tells and platform policy: what makes a short video script and edit read as "AI slop" (state as of Dec 2026)

Research-method note for the report writer: in this session direct page fetches were blocked by the network allowlist (en.wikipedia.org, support.google.com, www.tubefilter.com, www.businesswire.com all failed to resolve). Everything below therefore rests on search-result extracts of the cited pages, not on full-text reads. Items marked **[snippet only]** were seen only as a search extract; items marked **[recalled, not re-verified]** come from my prior knowledge of the cited page and could not be re-checked today. Nothing was invented, but exact wording and numbers should be re-checked against the primary page before they are quoted publicly.

---

## 1. Which word choices, sentence shapes and rhetorical patterns are documented as typical of LLM text?

### Takeaway
The best-supported tells are statistical rather than absolute: an excess of a small "style" vocabulary (delve, underscore, showcase, pivotal, tapestry, testament...), heavy use of present-participle clauses and nominalizations, and "corrective framing" / definition-by-contrast ("not X, but Y") at many times the human rate, plus triads, vague attribution, significance-inflation and summary endings. Every serious source warns that single signs prove nothing and that named tells decay once they become famous (em dashes are the example), so lint rules should score density and co-occurrence, not ban words.

### Cited Findings

**Excess vocabulary (peer-reviewed)**
- Kobak et al., "Delving into LLM-assisted writing in biomedical publications through excess vocabulary", Science Advances 11(27), 2025: analysed over 15 million PubMed abstracts 2010-2024, comparing 2024 word frequencies with a projected counterfactual. — [arXiv 2406.07016v5](https://arxiv.org/abs/2406.07016v5)
- They estimate at least 13.5% of 2024 abstracts were processed with LLMs, up to 40% in some sub-corpora (earlier preprint versions said at least 10% / up to 30%). — [arXiv 2406.07016v5](https://arxiv.org/abs/2406.07016v5); earlier figure in [arXiv v4](https://arxiv.org/abs/2406.07016v4)
- Excess-frequency ratios for marker words: "delves" r=28.0, "underscores" r=10.9, "showcasing" r=10.2. — [arXiv html v5](https://arxiv.org/html/2406.07016v5)
- The authors say the vocabulary shift exceeds the effect of major world events such as the Covid pandemic. — [arXiv html v5](https://arxiv.org/html/2406.07016v5)
- The authors publish a machine-readable list of about 900 excess words for 2013-2024, with an update through July 2025. This is directly usable as a lint word list. — [github.com/berenslab/llm-excess-vocab](https://github.com/berenslab/llm-excess-vocab)
- **[recalled, not re-verified]** The same paper reports that the 2024 excess words were overwhelmingly style words (mostly verbs and adjectives) rather than content nouns, unlike earlier vocabulary shifts such as Covid terms. — [arXiv 2406.07016](https://arxiv.org/abs/2406.07016v5)

**Grammar and rhetoric (peer-reviewed)**
- Reinhart et al., "Do LLMs write like humans? Variation in grammatical and rhetorical styles", PNAS, published 25 Feb 2025 (DOI 10.1073/pnas.2422455122): parallel corpora of human and LLM text from the same prompts, Llama 3 variants and GPT-4o, Biber-style feature set. — [PNAS PDF](https://www.pnas.org/doi/pdf/10.1073/pnas.2422455122); [arXiv 2410.16107](https://arxiv.org/pdf/2410.16107)
- LLMs used present-participle clauses at two to five times the human rate, nominalizations at 1.5 to 2 times the human rate, and the agentless passive at about half the human rate. — [TechXplore summary, Feb 2025](https://techxplore.com/news/2025-02-differences-human-ai-generated-text.html)
- A random-forest classifier on these features separated sources well; in one result only 4.2% of LLM texts were misclassified as human. Instruction-tuned models have distinctive vocabularies, using some words far more often than humans in the same genre. — [PNAS PDF](https://www.pnas.org/doi/pdf/10.1073/pnas.2422455122)
- A 2025 follow-up argues that cataloguing individual quirks is less useful than a holistic corpus-linguistic view of LLM style. — [arXiv 2509.10179](https://arxiv.org/pdf/2509.10179)

**"Not X, but Y" / corrective framing**
- Druck et al. (2026), as described in a later arXiv paper: compared 10,000 pre-ChatGPT human web articles with 90,000 LLM-generated articles, found thousands of model-specific lexical and phrasal tells, and identified "definition by contrast" as a recurrent theme. The corrective-framing category includes "not just", "rather than", "does not"; one model's corrective-framing rate was roughly 12 times the human rate. **[snippet only, secondary description]** — [arXiv 2610.10092](https://arxiv.org/pdf/2610.10092)
- The same paper ("The rise of antithesis in NLP papers") cautions that the linguistics literature gives good reason not to treat every antithesis marker as suspect. — [arXiv 2610.10092](https://arxiv.org/pdf/2610.10092)
- A 2026 paper on the Mandarin equivalent ("bushi X, ershi Y") classifies each use as substantive, optional or defective, i.e. the construction is a tell when the negated X was never a live assumption. It notes the English form is regularly cited as a hallmark of chatbot writing. — [arXiv 2610.22249](https://arxiv.org/html/2610.22249v1)
- A paper titled "Beyond 'AI Language': The case for the idiolectal nature of LLM output" argues tells are model-specific rather than one generic AI dialect. **[title/snippet only]** — [arXiv 2608.06589](https://arxiv.org/pdf/2608.06589)
- The Conversation's analysis argues the "it's not X, it's Y" negation is both annoying and counter-productive, since naming X plants the idea it denies. — [The Conversation](https://theconversation.com/slanguage-why-ais-stylistic-negation-its-not-x-its-y-is-both-annoying-and-doesnt-work-278967)
- Canonical example in commentary on the Wikipedia list: "It's not a product launch. It's a paradigm shift." — [Matt Paige, Substack](https://mattpaige68.substack.com/p/wikipedia-updated-its-signs-of-ai)

**Wikipedia: "Signs of AI writing" (WikiProject AI Cleanup)**
- It is a field guide, not policy; "descriptive, not prescriptive"; signs must be read in combination because LLMs are trained on human writing. — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing); coverage: [TechCrunch, 20 Nov 2025](https://techcrunch.com/2025/11/20/the-best-guide-to-spotting-ai-writing-comes-from-wikipedia/), [Boing Boing, 20 Aug 2025](https://boingboing.net/2025/08/20/wikipedia-publishes-list-of-ai-writing-tells.html)
- It lists negative parallelisms: constructions with "not", "but", "however" such as "Not only ... but ..." and "not X, but Y". — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
- It lists the rule of three, ranging from "adjective, adjective, adjective" to "short phrase, short phrase, and short phrase". Talk-page editors object that humans use triplets too, so overuse is the signal. — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing); [Talk archive 4](https://en.wikipedia.org/wiki/Wikipedia_talk:Signs_of_AI_writing/Archive_4)
- It lists vague attribution to unnamed experts, promotional language, editorial commentary, and section-ending summaries. — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing); [TechCrunch](https://techcrunch.com/2025/11/20/the-best-guide-to-spotting-ai-writing-comes-from-wikipedia/)
- Em dashes are treated as a superficial sign that models began using less once it was publicised; structural signs last longer. — [Wikipedia article: Signs of AI writing](https://en.wikipedia.org/wiki/Signs_of_AI_writing)
- Word list repeated in commentary on the page: delve, intricate, tapestry, pivotal, underscore, landscape, foster, testament, enhance, crucial. — [Matt Paige, Substack](https://mattpaige68.substack.com/p/wikipedia-updated-its-signs-of-ai)
- A search extract of the live page says that "as of October 2026" the most common signs of newly generated text on Wikipedia were leftover Markdown, AI-style edit summaries and hedging disclaimers about sources. **[snippet only]** — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
- **[recalled, not re-verified]** Other entries on the page: undue emphasis on significance and legacy ("stands as a testament", "plays a pivotal role", "leaves a lasting legacy"); copula avoidance ("serves as", "stands as", "boasts" instead of "is/has"); trailing "-ing" pseudo-analysis ("highlighting...", "underscoring...", "reflecting..."); "elegant variation" (cycling synonyms for one thing); false ranges ("from X to Y"); formulaic "Despite its..., it faces challenges" sections; "In summary / In conclusion / Overall" closers; chatbot residue ("I hope this helps", "Certainly!", "It's important to note"); title-case headings, heavy bold, emoji bullets, curly quotes. — [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

**Why the vocabulary exists, and its leakage into speech**
- Juzek and Ward, "Why Does ChatGPT 'Delve' So Much?" (COLING 2025): tested whether reinforcement learning from human feedback drives the overuse; results are consistent with a role for human preference data but not conclusive. — [FSU summary](https://artsandsciences.fsu.edu/node/14001); [arXiv 2412.11385](https://arxiv.org/abs/2412.11385v1)
- Yakura et al. (Max Planck Institute for Human Development): in 360,445 YouTube academic talks and 771,591 podcast episodes, use of ChatGPT-preferred words (delve, comprehend, boast, swift, meticulous) rose abruptly after ChatGPT's release. — [arXiv 2409.01754](https://arxiv.org/html/2409.01754v3); [Scientific American](https://www.scientificamerican.com/article/chatgpt-is-changing-the-words-we-use-in-conversation/)
- Juzek's follow-up on unscripted podcast speech found a moderate but significant post-2022 increase; he describes conversational results as more mixed than scripted speech. — [arXiv 2508.00238](https://arxiv.org/pdf/2508.00238v1); [Science Friday](https://www.sciencefriday.com/segments/chatgpt-ai-word-choice/)
- A well-argued essay on the Wikipedia list characterises LLM prose as "shallow and superficial": the surface is fluent but claims lack specifics. — [D. Hicks, 7 Sep 2025](https://dhicks.github.io/posts/2025-09-07-llms-shallow.html)

### Inferences
- A lint should be a density score, not a blocklist. Suggested checks, each traceable to a source above: (1) count of Kobak excess-list words per 100 words; (2) "not/isn't/aren't ... but/it's" and "not just/not only/rather than" frames per script, flagging any where the negated claim is not something a viewer would actually believe; (3) three-item lists per script; (4) sentence-final "-ing" clauses; (5) "serves as / stands as / a testament to / plays a ... role"; (6) unnamed authorities ("scientists", "experts", "researchers say", "studies show") without a name, institution, year or journal in the same or adjacent sentence; (7) last line that restates the video.
- Because the PNAS study finds nominalizations high and LLM style noun-dense and informational, spoken-register rewrites (verbs, short clauses, "I/we/you") move text away from the LLM cluster on measured features.
- The requested items "colon reveals", "here's the thing", "hedged superlatives", "uniform sentence length", "absence of first person" and "scientists were shocked" hooks were not found as measured features in the sources reached. Vague attribution and significance-inflation (which cover "scientists were shocked" and hedged superlatives such as "one of the most...") are documented by Wikipedia; the others are plausible practitioner lore only.
- Tells are model- and year-specific (idiolect paper; em-dash decay), so the word list needs a dated refresh, e.g. from the berenslab repository.
- Since humans in scripted talks now use these words more, a script can trip the lint with no AI involved; the rule's purpose is "does not read as AI", not authorship detection.

### Gaps
- No peer-reviewed measurement found for sentence-length uniformity ("burstiness") in narration, colon reveals, "here's the thing", or summary last lines in video scripts specifically. All studies reached cover written prose (abstracts, essays, web articles), not spoken short-form scripts.
- Could not read the live Wikipedia page or the Druck et al. primary paper (no URL surfaced); the 12x figure is second-hand.
- No source found quantifying absence of first person or absence of named people/places/dates as an LLM marker.

---

## 2. What do viewers say gives away AI-made shorts?

### Takeaway
In the one survey that asked directly, viewers name delivery before script: robotic gestures, unnatural voice and missing emotional tone. Guides for viewers add channel-level patterns: voiceover over loosely matched stock or AI images, no human ever appearing, generic channel identity and implausibly high upload frequency.

### Cited Findings
- Animoto survey (fielded Sept 2025, published 21 Jan 2026): 82.6% of consumers say they have watched a video they suspected was AI-generated. Tells cited: robotic gestures 67%, unnatural voices 55%, lack of emotional tone 51%. About 36% say AI video lowers their trust in a brand; 77.9% trust videos with real people; over a third trust AI video as much as human-made. Vendor survey with commercial interest. **[snippet only]** — [Business Wire](https://www.businesswire.com/news/home/20260121875037/en/83-of-Consumers-Can-Spot-AI-Videos-36-Say-It-Lowers-Brand-Trust-According-to-Animotos-New-Report); [Adweek wire](https://www.adweek.com/adweek-wire/83-of-consumers-can-spot-ai-videos-36-say-it-hurts-brand-trust-new-animoto-report/)
- eMarketer: consumer enthusiasm for AI-generated creator content fell from 60% in 2023 to 26% in 2025. **[snippet only]** — [eMarketer](https://www.emarketer.com/content/exclusive--ai-slop-threat-creator-economy)
- Pew Research Center, report of 17 Sep 2025 (5,023 US adults, surveyed 9-15 June 2025): 76% say it is extremely or very important to be able to tell whether pictures, videos and text were made by AI or people; many do not trust their own ability to spot it. — [Pew](https://www.pewresearch.org/science/2025/09/17/how-americans-view-ai-and-its-impact-on-people-and-society/)
- A secondary summary puts the share confident they can tell at 12%; not confirmed in Pew's own text. — [Search Engine Journal](https://www.searchenginejournal.com/pew-most-americans-want-ai-labels-few-trust-detection/)
- Viewer-facing guide: listen for unnatural cadence and phrasing; AI voices still struggle with emotional range; channels show generic names, no credentials, links or social profiles; upload frequency is unusually high. — [Ledger blog](https://www.ledgerapp.app/blog/how-to-tell-youtube-video-ai-generated)
- Viewer-facing guide: generic visuals (stock clips, AI images, slideshow footage loosely matched to the script); "if every video is voiceover over stock images, AI-generated visuals, or B-roll, with no human appearance, you are looking at a probable AI channel". — [Blokari](https://blokari.com/blog/block-ai-generated-youtube)
- TikTok itself says AI-generated spam "crowds out original creators" and in 2026 ran user education on how to spot AI. — [TechRadar](https://techradar.com/tech/tiktok-says-ai-generated-spam-crowds-out-original-creators-so-its-teaching-users-how-to-spot-ai); [Tubefilter, 14 Jul 2026](https://www.tubefilter.com/2026/07/14/tiktok-ai-transparency-tools-content-labels/)
- In the JMIR AI narration experiment (see section 4), participants told the narrator was AI often described the voice as "monotone" or "unnatural". — [JMIR AI 2025](https://ai.jmir.org/2025/1/e72987)

### Inferences
- The top three cited tells are all performance, so a pipeline with a good script and a flat TTS read will still be flagged. Prosody variation and emotional emphasis matter at least as much as wording.
- Visual-script mismatch ("loosely matched" stock) is a named tell; each shot should show the specific thing the line mentions (the actual paper, instrument, place, person).
- Channel-level signals (no person, no links, daily identical uploads) are judged across videos, so per-script lint cannot fix them; an about page, a named author and source links are cheap counter-signals.
- The existence of ad-blocker-style tools and guides for blocking AI channels suggests a segment of viewers acts on suspicion alone, without proof.

### Gaps
- No Reddit or creator-forum threads surfaced in search; the "community discussion" evidence here comes from blogs and guides, which are low-authority and often sell a product. Caption style (word-by-word animated captions) and specific script clichés as viewer-cited tells remain unevidenced.
- No independent (non-vendor) survey found that ranks tells for short-form video specifically.
- Reuters Institute Digital News Report 2026 was located but its AI-content comfort findings were not in the extracts; only general figures (trust in news 37%; trust in chatbot news 20%; 46% get some news from creators) were seen. — [Reuters Institute DNR 2026 summary](https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/dnr-executive-summary)

---

## 3. How do YouTube and TikTok treat such content: what is penalised and what is safe?

### Takeaway
Neither platform bans AI use. YouTube penalises templated, interchangeable, mass-produced output (monetization loss under "inauthentic content", effective 15 July 2025, and from 2026 outright termination of spam networks) and requires disclosure only for realistic altered or synthetic content. TikTok requires a label on realistic AI content, auto-labels what it detects, and separately keeps low-quality, unoriginal or minimally edited content out of the For You feed.

### Cited Findings

**YouTube: inauthentic content (monetization)**
- On 15 July 2025 the YouTube Partner Program "repetitious content" policy was renamed "inauthentic content" and clarified to cover content that is repetitive or mass-produced. — [YouTube Help: channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- Official wording seen in extract: channels where content feels interchangeable from video to video are not allowed to monetize; a channel should not have content that appears to be produced using a template. **[snippet only]** — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)
- YouTube called it a "minor update" to long-standing YPP policy to better identify mass-produced or repetitive content; the definition is content often perceived as spam by viewers. — [TechCrunch, 9 Jul 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows); [Search Engine Journal](https://www.searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/)
- The reused-content policy (commentary, clips, compilations, reactions) is separate and was not changed; YouTube said reaction and clip channels were not specifically targeted. — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en); [Search Engine Journal](https://www.searchenginejournal.com/youtube-clarifies-monetization-update-targeting-spam-not-reaction-channels/550123/)
- The consequence in 2025 was loss of or removal from the Partner Program, not removal of videos from the platform. — [Social Media Today](https://www.socialmediatoday.com/news/youtube-clarifies-monetization-update-inauthentic-repeated-content/752892/); [gHacks, 15 Jul 2025](https://www.ghacks.net/2025/07/15/youtube-wont-allow-inauthentic-videos-to-be-monetized-no-more-ai-trash/)
- YouTube's public position: AI is fine as long as the content is "authentic". — [eWeek](https://www.eweek.com/de/news/youtube-responds-to-ai-concerns/)
- One third-party guide claims that in mid-July 2026 YouTube split the rule into three named ineligible categories. Not confirmed against YouTube's own page; treat as unverified. — [Miles Insights](https://milesinsights.com/youtube-inauthentic-content-policy/)
- Third-party example of high risk: hundreds of AI-voiced slideshows built from one template. Not YouTube's own text. — [Vidmyth guide](https://www.vidmyth.com/guides/youtube-inauthentic-content-policy)

**YouTube: 2026 enforcement and terminations**
- CEO Neal Mohan's early-2026 letter made reducing low-quality AI content a top priority for 2026, building on existing anti-spam and anti-clickbait systems. — [Tubefilter, 29 Jan 2026](https://tubefilter.com/2026/01/29/youtube-ai-slop-channel-crackdown-bans/)
- Kapwing's tally, reported January 2026: YouTube removed or wiped content from 16 leading AI-driven channels with over 35 million subscribers and 4.7 billion views combined (other reports say 18 deleted or hidden). Named: Three Minute Wisdom (most content wiped), Imperio de Jesus (5.8M+ subscribers). Not all lucrative slop channels in the report were penalised. Figures are Kapwing's, not an official YouTube total. — [IBTimes UK](https://www.ibtimes.co.uk/youtube-cracks-down-ai-generated-content-1800213); [Tubefilter](https://tubefilter.com/2026/01/29/youtube-ai-slop-channel-crackdown-bans/); [Boing Boing, 28 Jan 2026](https://boingboing.net/2026/01/28/slop.html)
- Mohan quoted on the shutdowns: YouTube "doesn't allow spam, scams or other deceptive practices". — [AOL](https://www.aol.com/articles/youtube-doesnt-allow-spam-scams-023122642.html)
- A July 2026 report describes an automated Google system that terminated about 50,000 clusters comprising 130,000 channels in six months, targeting coordinated AI spam networks rather than individual videos. **[snippet only]** — [Fstoppers](https://fstoppers.com/artificial-intelligence/how-google-machine-terminated-130000-ai-slop-youtube-channels-six-months-903645)
- Claim that "thousands of faceless AI channels had monetization suspended" in early 2026, and that YouTube clarified faceless channels are not banned as such, comes from third-party guides only. — [Mark Studios](https://www.markstudios.com/blog/faceless-youtube-channels-2026-what-works-what-gets-demonetized)

**YouTube: altered or synthetic content disclosure**
- Disclosure is required for realistic content a viewer could mistake for a real person, place or event; clearly unrealistic content, animation-style fantasy and minor edits are exempt. In force since the March 2024 Creator Studio tool. — [YouTube Help: disclosing altered or synthetic content](https://support.google.com/youtube/answer/14328491?hl=en); [YouTube Blog, Mar 2024](https://blog.youtube/news-and-events/disclosing-ai-generated-content)
- Needs disclosure (examples): AI-generated music; AI-generated extra footage of a real location. Does not need it: a rider on a unicorn, green screen, colour and lighting filters, background blur, beauty filters. — [YouTube Help en-GB](https://support.google.com/youtube/answer/14328491?hl=en-GB); [YouTube Blog](https://blog.youtube/news-and-events/disclosing-ai-generated-content)
- The help page is now titled "Disclosing use of GenAI content" in some locales. — [YouTube Help en-GB](https://support.google.com/youtube/answer/14328491?hl=en-GB)
- Mechanics: yes/no question at upload; "yes" adds a label in the description; YouTube may add the label itself if the creator does not and viewers could be misled. — [Google blog](https://blog.google/intl/en-africa/company-news/outreach-and-initiatives/how-were-helping-creators-disclose-altered-or-synthetic-content/)
- Third-party reading (2026): generic AI voiceover over stock footage generally does not need disclosure, but cloning a real person's voice does, and so does AI music. — [air.io guide](https://air.io/en/youtube-hacks/youtube-ai-disclosure-in-2026-label-it-yourself-or-youtube-will)
- **[recalled, not re-verified]** YouTube's 2024 launch material said using generative AI for productivity (scripts, ideas, captions) needs no disclosure, and that persistent non-disclosure can lead to content removal or YPP suspension. — [YouTube Blog](https://blog.youtube/news-and-events/disclosing-ai-generated-content)
- YouTube is simultaneously promoting generative tools (e.g. Shorts with the creator's own AI likeness, Jan 2026). — [TechCrunch, 21 Jan 2026](https://techcrunch.com/2026/01/21/youtube-will-soon-let-creators-make-shorts-with-their-own-ai-likeness)

**TikTok**
- TikTok encourages labelling content fully generated or significantly edited by AI and requires a label on AI content with realistic images, audio or video; it may auto-apply the "AI-generated" label, which the creator cannot remove; TikTok AI effects are auto-labelled. — [TikTok Support: About AI-generated content](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)
- Unlabelled realistic AI content "may be removed, restricted, or labeled by our team, depending on the harm it could cause". — [TikTok Integrity and Authenticity](https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity)
- Updated Community Guidelines were released 25 Aug 2026, effective 24 Sep 2026; one commentary says AI labelling rules carried over unchanged. **[third-party]** — [fastlane.ai](https://www.fastlane.ai/blog/tiktok-community-guidelines)
- 24 Nov 2025: TikTok announced invisible watermarking, continued C2PA Content Credentials reading, and a test of an AI-content control in "Manage topics" letting viewers turn the amount of AI content in For You up or down. — [TikTok Newsroom](https://newsroom.tiktok.com/more-ways-to-spot-shape-and-understand-ai-generated-content?lang=en-GB)
- July 2026: TikTok said it had labelled more than 3 billion videos as AI-generated, and coverage noted labels may not be effective, hence user education. — [Tubefilter, 14 Jul 2026](https://www.tubefilter.com/2026/07/14/tiktok-ai-transparency-tools-content-labels/)
- For You feed ineligibility covers "reused or unoriginal content posted without creative edits" and "low-quality or minimally edited content" (examples given: split screens, meaningless reactions, low-quality images, slide videos); accounts posting a lot of FYF-ineligible content can become ineligible as a whole. **[third-party summary of guidelines; exact wording unconfirmed]** — [post2all](https://www.post2all.com/blog/tiktok-not-eligible-for-for-you); [TikTok Integrity and Authenticity](https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity)
- Third-party summary: switching on the AI label does not itself affect distribution if the video follows the guidelines. — [easyvid](https://easyvid.app/blog/label-ai-video-tiktok-youtube)

### Inferences
- The risk for a script pipeline on YouTube is sameness across videos, not AI assistance in one video. Guard against a fixed template: vary structure, hook type, length and visual treatment episode to episode, and make each video non-interchangeable (specific study, named people, own analysis).
- Realistic generated footage of real places, people or events triggers disclosure on both platforms; diagrams, animation and obviously stylised visuals do not. A science short that shows the real paper and real footage, with stylised explanatory graphics, stays outside the disclosure requirement on YouTube; a synthetic voice alone appears not to require it unless it clones a real person (third-party reading).
- On TikTok the label is safe to apply but a viewer-side AI slider now exists, so labelled AI content can be dialled down by users; realistic AI audio falls within the "must label" wording, which argues for a human-recorded voice if the label is unwanted.
- Enforcement in 2026 moved from demonetization to termination for network-scale spam, detected by cluster, so running many near-identical channels is the highest-risk configuration.

### Gaps
- Could not read the official YouTube Help text in full; the exact examples lists for inauthentic and reused content, and the reported July 2026 three-category change, need checking at [support.google.com/youtube/answer/1311392](https://support.google.com/youtube/answer/1311392?hl=en).
- No official YouTube figure for channels terminated; Kapwing and Fstoppers numbers are third-party.
- No source found on whether YouTube's or TikTok's ranking systems demote AI-voiced content as such, nor on TikTok Creator Rewards treatment of AI content beyond blog claims.

---

## 4. Evidence on audience trust and retention for AI voice vs human voice in educational video

### Takeaway
For learning outcomes, voice quality matters more than voice origin: good synthetic voices match human ones on recall, while poor ones distract. For trust, the label matters more than the sound: the same recording is trusted less when called AI in one study, though other experiments find no credibility difference, so the evidence is mixed and no study reached tests science shorts or platform retention directly.

### Cited Findings
- TechSmith study (768 full-time workers aged 18-64 in US, UK, Canada, Australia, identical instructional videos differing only in narration): quiz results rose with voice quality; a high-quality AI voice supported learning as well as or better than a mediocre human recording; learners often could not tell a high-quality AI voice from a human; low-quality synthetic voices are "unmistakable" and pull attention from content. Vendor study. — [TechSmith](https://techsmith.com/blog/ai-voices-avatars-in-training-videos)
- British Journal of Educational Technology 2025 (DOI 10.1111/bjet.13530): AI-generated vs recorded instructional video for English word learning; AI video gave better retention; no significant differences in satisfaction, motivation, trust, cognitive load, emotions or parasocial interaction, though the AI group reported slightly lower values. **[snippet only, as reported in search extract]** — [arXiv 2511.20660 literature review](https://arxiv.org/pdf/2511.20660v1)
- A two-course pilot's literature review cites work finding high-quality synthesized voices as effective as human voices for learning outcomes, retention and cognitive load. — [arXiv 2511.20660](https://arxiv.org/pdf/2511.20660v1)
- A 2025 Education and Information Technologies paper compares engagement and cognitive load for AI-generated vs human short videos in language learning; findings not seen. — [Springer](https://link.springer.com/article/10.1007/s10639-025-13654-x)
- JMIR AI 2025 (tobacco policy video, all conditions used the same AI voice; narrator described as AI, human, unknown or not mentioned): perceived credibility and effectiveness did not differ significantly; those told it was AI more often called the voice "monotone" or "unnatural". — [JMIR AI](https://ai.jmir.org/2025/1/e72987)
- Cognitive Science Society proceedings 2025: with the identical recording, participants told the speaker was "human" reported significantly higher trust, empathy and compliance than those told it was "AI". — [eScholarship](https://escholarship.org/content/qt8vr8s6h8/qt8vr8s6h8.pdf)
- Athens Journal 2026 (educational podcasts): listeners told content was AI-generated reported a lower need to fact-check and tended to rate synthetic hosts as more trustworthy and knowledgeable; authors note this partly contradicts the wider disclosure literature. — [Athens Journal](https://www.athensjournals.gr/reviews/2026-7195-AJMMC.pdf)
- Journal of Science Communication 2025 (German study, voice AI explaining nutritional supplements): humour was linked to short-term drops in rated trustworthiness. — [JCOM](https://jcom.sissa.it/article/pubid/JCOM_2406_2025_A04/)
- A 2026 paper cites aggregate human accuracy at detecting synthetic speech of about 55.5%, close to chance; context is fraud, not education. — [arXiv 2605.28064](https://arxiv.org/pdf/2605.28064)
- HeyGen vendor survey 2025: 54.2% said trust increased with high-quality AI video, 10.3% said it declined with low-quality AI video. Vendor with strong commercial interest. — [HeyGen](https://www.heygen.com/2025-ai-sentiment-report)

### Inferences
- In controlled settings a top-tier synthetic voice does not hurt comprehension, so the case for a human voice rests on trust, labelling and distinctiveness rather than learning.
- The label effect (same audio, lower trust when called AI) implies that anything that makes viewers believe a human is speaking, and being right about it, is worth more than marginal audio polish.
- Controlled studies use forced viewing; they say nothing about swipe-away behaviour in a feed, where a recognisable TTS timbre may be judged in the first second.

### Gaps
- No study found measuring retention curves, swipe rate or watch time for AI-voiced vs human-voiced Shorts or TikToks.
- No study found on AI vs human narration specifically for science explainers aimed at a general audience.
- BJET result was seen only through a search extract; sample size and effect sizes not verified.

---

## 5. Which human signals are hardest to fake and most valued?

### Takeaway
The strongest evidence points to visible real people: 77.9% of surveyed consumers trust videos with real people, and the absence of any human appearance is the main channel-level heuristic viewers are told to use. Platform policy rewards the same things from the other side: non-interchangeable videos, original footage and creative transformation. Direct ranking evidence for opinion, personal stake or showing the source is thin.

### Cited Findings
- 77.9% trust videos with real people; robotic gestures, unnatural voice and missing emotional tone are the leading tells. — [Animoto via Adweek wire](https://www.adweek.com/adweek-wire/83-of-consumers-can-spot-ai-videos-36-say-it-hurts-brand-trust-new-animoto-report/)
- "No human appearance" across all of a channel's videos, no real-world credentials, no external links or social profiles are listed as markers of a probable AI channel. — [Blokari](https://blokari.com/blog/block-ai-generated-youtube); [Ledger blog](https://www.ledgerapp.app/blog/how-to-tell-youtube-video-ai-generated)
- YouTube's monetization standard is that videos must not feel interchangeable or template-produced. — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)
- TikTok excludes unoriginal content "posted without creative edits" from the For You feed and says AI spam crowds out original creators. — [TikTok Integrity and Authenticity](https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity); [TechRadar](https://techradar.com/tech/tiktok-says-ai-generated-spam-crowds-out-original-creators-so-its-teaching-users-how-to-spot-ai)
- 76% of US adults say knowing whether content is AI- or human-made is extremely or very important. — [Pew, 17 Sep 2025](https://www.pewresearch.org/science/2025/09/17/how-americans-view-ai-and-its-impact-on-people-and-society/)
- Same recording earns higher trust, empathy and compliance when attributed to a human. — [eScholarship](https://escholarship.org/content/qt8vr8s6h8/qt8vr8s6h8.pdf)
- Reuters Institute Digital News Report 2026: 46% get some news from creators of any type, 27% from news-focused individual creators; the landscape is described as video-led and creator-shaped. — [Reuters Institute](https://reutersinstitute.politics.ox.ac.uk/digital-news-report/2026/dnr-executive-summary); [GIJN summary](https://gijn.org/stories/2026-reuters-institute-digital-news-report/)
- Counterpoint: YouTube's "Human Creativity and AI" report (Google/NRG, US, April 2026, N=694 online people aged 14-44; published about 20 Oct 2026) says 72% of video posters already use AI tools, 61% are interested in using AI to put themselves into videos and 66% say AI-using videos inspire them to try the tools. Tubefilter notes YouTube has an interest in promoting its own generative products. — [YouTube Blog](https://blog.youtube/culture-and-trends/youtube-generative-ai-video-creativity-report/); [Tubefilter, 22 Oct 2026](https://www.tubefilter.com/2026/10/22/youtube-culture-and-trends-nrg-survey-generative-ai/)
- LLM prose is characterised as fluent but lacking specifics, with vague attribution a listed sign. — [D. Hicks](https://dhicks.github.io/posts/2025-09-07-llms-shallow.html); [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

### Inferences
- Ranked by evidence strength: (1) a real person visibly or audibly present with natural emotional variation; (2) a recognisable, verifiable identity around the channel (name, credentials, links); (3) per-video specificity that a template cannot produce: the named researcher, institution, date, the paper shown on screen; (4) original footage or original analysis rather than loosely matched stock.
- Specific names, dates, numbers with units and on-screen sources counter two documented tells at once: vague attribution in the text and script-visual mismatch in the edit. A writing rule such as "every claim names who found it, where and when, and the edit shows the source" is supported by both.
- First-person stake and stated opinion ("I checked the supplement and the sample was 12 mice; I think the headline oversells it") are supported only indirectly: they are the opposite of the neutral, significance-inflating, summary-ending register that the stylometry and Wikipedia sources describe. Worth adopting, but as a reasoned bet rather than a measured effect.
- Because creators themselves widely use AI tools (72% in YouTube's own survey), audiences are likely penalising a recognisable slop pattern, not tool use; the goal is distinctiveness and accountability, not AI abstinence.

### Gaps
- No survey or experiment found that ranks on-camera presence vs personal stake vs opinion vs showing sources vs original footage by effect on trust or retention.
- No evidence found on whether a human voice without a visible face captures most of the trust benefit of on-camera presence.
- The Pew short read on how Americans would react on learning AI was involved in specific works (speeches, songs) was located but its figures were not seen. — [Pew short read](https://www.pewresearch.org/short-reads/2025/09/17/from-political-speeches-to-songs-how-would-americans-react-if-they-found-out-ai-was-involved/markdown)
