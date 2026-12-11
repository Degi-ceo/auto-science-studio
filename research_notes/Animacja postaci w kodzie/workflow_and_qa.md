# Production workflow and QA for 2D animated explainer Shorts, adapted to a solo code pipeline (Remotion)

Research date: 2026-12-11. Evidence-quality note for the report writer: the session's network blocked many primary hosts (support.google.com, blog.youtube, kurzgesagt.org, kottke.org, tubefilter.com, inkscape.org, readthedocs, remotion.dev, ffmpeg.org, blog.cg-wire.com). For those, findings below come from search-result summaries of the pages, not from a full read; they are marked "(search snippet)". Pages actually fetched and read: vtracer README (GitHub raw), potrace home page, autotrace GitHub repo page. Anything under "Inferences" is my synthesis and is not sourced.

## 1. Standard pre-production documents (style bible, model sheets, turnaround, expression/mouth charts, colour, props) and what each must contain

### Takeaway
A "model sheet" package is a turnaround (5 standard views), a proportion/height line-up, an expression sheet, a pose sheet, a mouth/phoneme chart, a colour palette and detail callouts; the wider show bible adds backgrounds, colour guides, fonts and logos. "On-model" literally means "matches the turnaround", so the turnaround is the reference every later check is measured against.

### Cited Findings
- A complete character design sheet contains: a turnaround, a height and proportion line-up, an expression sheet, a set of poses, a colour palette, and callouts for important details (search snippet) — [Adobe, What is a character design sheet](https://www.adobe.com/uk/products/firefly/discover/character-design-sheet.html)
- Standard turnaround views are front, side, 3/4 front, 3/4 back and back (search snippet) — [BINUS, Character Turnarounds](https://binus.ac.id/bandung/dkv/2025/11/04/character-turnarounds-understanding-form-in-2d-space/)
- Deviations from the model sheet/turnaround, intentional or not, are called "off-model" (search snippet) — [Wikipedia, Model sheet](https://www.wikipedia.org/wiki/Model_sheet)
- Expression sheets should cover at least the basic emotions (joy, sadness, anger, surprise) and show specifically how eyes, mouth and eyebrows change while the character stays recognisable (search snippet) — [Clip Studio, Model Sheets for Character Designers](https://www.clipstudio.net/how-to-draw/archives/164740)
- Some sheets add a phoneme chart; the classic reference is the Preston Blair set of about ten mouth shapes for dialogue (search snippet) — [Tropedia, Model Sheet](https://tropedia.fandom.com/wiki/Model_Sheet)
- A pose sheet defines the character's typical postures in full-length view; a colour sheet fixes all colours used for the character; a construction sheet shows the underlying shapes used to build the character (search snippet) — [Where Creativity Works, Model Sheets](https://wherecreativityworks.com/model-sheets/)
- A character bible gathers design, turnaround, biography, hero poses, colour schemes, props and worlds into one package (search snippet) — [Creative Bloq, How to make your own character bible](https://creativebloq.com/how-to/make-your-own-character-bible)
- Show style guides also collect backgrounds, colour guides, and the specific logos and fonts for title cards and promotional material (search snippet) — [Wikipedia, Model sheet](https://www.wikipedia.org/wiki/Model_sheet)
- For cut-out rigs, Toon Boom advises one drawing layer per body part, each built with as few points as possible, and keeping head, hands, feet and facial features on layers separate from body, arms and legs (search snippet) — [Toon Boom Harmony, How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html); [Toon Boom, Character Preparation for a Multi-pose Deformation Rig](https://docs.toonboom.com/help/harmony-20/premium/deformation/about-character-prep-multi-pose-deformation-rig.html)

### Inferences
Suggested code equivalents for a Remotion pipeline (my mapping, not sourced):

| Studio document | Must contain | Code-pipeline equivalent |
|---|---|---|
| Style bible | Line weight, outline colour, corner style, palette, fonts, shadow/light rule, do/don't examples | `style.ts` design tokens (navy outline hex, stroke widths at 1080x1920, palette, radii, light direction vector, shadow opacity) plus a rendered "style sheet" still |
| Turnaround | Front, 3/4 front, side, 3/4 back, back at equal height with guide lines | One React component per view (a Shorts host likely needs front + 3/4 only), rendered side by side on a grid as a regression still |
| Proportion line-up | Head-height units, size vs props/other characters | Constants in the rig (`HEAD_H`, body = N heads); a "line-up" composition |
| Expression sheet | 6 to 10 named expressions; brows, eyes, mouth per expression | `expression` prop enum; a contact-sheet composition rendering every enum value |
| Mouth chart | Roughly 8 to 10 visemes (Preston Blair style) | `viseme` prop enum mapped from phoneme timings; contact sheet |
| Pose sheet | 5 to 10 hero poses with clear silhouettes | Named pose presets (joint-angle dictionaries); contact sheet rendered also as black silhouettes |
| Colour script | One colour swatch/thumbnail per scene showing mood progression | Per-shot palette field in `shots[]`; one-row strip of mid-frames from each shot |
| Prop/background sheets | Each recurring prop at scale with the character | Asset library folder with a gallery composition |

- The contact sheets double as automated golden images: any later change to the rig can be pixel-diffed against the approved sheet to catch off-model drift.
- A recurring host that mostly faces camera in a 45 to 60 s Short probably does not need the back and 3/4-back views; this is a scope cut, not something the sources state.

### Gaps
- I could not read a full professional series bible (the cg-wire character-sheet article and Toon Boom pages were only seen as snippets). No source gave a canonical minimum number of expressions or poses.
- No source found on formal "colour script" contents for short explainers specifically; the colour-script row above is general animation practice from my own knowledge, unsourced.

## 2. Standard production stages for short animated explainers, time split, and what Kurzgesagt / TED-Ed / Vox-style channels say

### Takeaway
The stage order is consistent everywhere: research, script, voiceover, storyboard, animatic, design/style frames, illustration/rig, animation, compositing, sound design. Each approved stage "locks" a layer (script locks words, animatic locks timing). Hard numbers on time split are scarce: agencies quote 4 to 8 weeks for 60 s with pre-production at 25 to 30 percent; Kurzgesagt quotes about 1,200 hours for a roughly 9-minute video.

### Cited Findings
- Kurzgesagt states one video takes about 1,200 hours across research, script, illustration, animation, narration and music; a finished video is about 9 minutes (search snippet of their video summary) — [GIGAZINE summary of "How to Make a Kurzgesagt Video in 1200 Hours"](https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/); official page (blocked for me): [kurzgesagt.org/youtube](https://kurzgesagt.org/youtube/)
- Kurzgesagt prepares a source sheet per video to back its claims; scripting is the bottleneck and can take weeks to years; after sketching they work out visual metaphors and transitions and decide which scenes get the most attention; they combine flat 2D with some 3D; "every single thing that's moving on screen has been moved manually" (search snippets) — [kurzgesagt.org/youtube](https://kurzgesagt.org/youtube/); [Glasp summary](https://glasp.co/youtube/uFk0mgljtns)
- A TED-Ed animator reports the whole process from pre-production to posting takes about a month to a month and a half (single 2013 blog, anecdotal; search snippet) — [Marked Animation blog, PEMDAS process](https://markedanimation.blogspot.com/2013/01/pemdas-process-part-i.html)
- TED-Ed scripts run roughly 800 to 900 words; TED-Ed fact-checks, then engages a narrator and an animator (search snippet) — [MIT OCW transcript, "Becoming the Next Bill Nye"](https://ocw.mit.edu/courses/20-219-becoming-the-next-bill-nye-writing-and-hosting-the-educational-show-january-iap-2015/cfafb82400258a5800d8c770bbe1dcfa_VHyCh1mDneE.pdf)
- For a TED-Ed lesson the studio received script and finished voiceover first, drew a rough storyboard, then lined it up with the audio track (i.e. an animatic) (search snippet) — [Steff Lee, Making of the Silk Road animation](https://steff-lee.squarespace.com/news/2014/06/making-of-the-silk-road-animation.html)
- An animatic is "a slide show of the storyboard synchronised to the voiceover"; audio is recorded first because it gives all the timings; sign-off on the animatic is typically the point after which there are no more script changes (search snippets) — [University of Warwick animation guide](https://warwick.ac.uk/wie/studentsengage/wieskillsfestival-ug/practicalskills/animations/part2/); [University of Southampton, Animation production](https://www.southampton.ac.uk/digital-learning/media/services/animation-production.page)
- Agency timelines for a 60 s custom 2D explainer: 4 to 8 weeks; 6 to 8 weeks including review; 3 to 4 weeks minimum (vendor blogs; search snippets) — [Yum Yum Videos](https://www.yumyumvideos.com/blog/explainer-video-production-process/); [Yans Media timeline](https://www.yansmedia.com/blog/explainer-video-production-timeline); [Blue Carrot](https://bluecarrot.io/blog/essential-animation-process-steps-and-timeline/)
- Per-stage figures from one studio for 60 to 90 s: research/kick-off 1 day, script 2 to 3 days, storyboard about 1 week; storyboard plus style frames 5 to 7 days; pre-production is typically 25 to 30 percent of the total timeline (search snippets) — [Yans Media, Animation production process](https://www.yansmedia.com/blog/animation-production-process); [Yans Media timeline](https://www.yansmedia.com/blog/explainer-video-production-timeline)
- "A revision at the script stage costs 10 minutes, while the same revision during animation costs 10 hours" (vendor claim; search snippet) — [Yans Media timeline](https://www.yansmedia.com/blog/explainer-video-production-timeline)
- Typical stage list: research, script, storyboard, art direction, voiceover, illustration, animation, sound design, integration/post (search snippet) — [Yum Yum Videos](https://www.yumyumvideos.com/blog/explainer-video-production-process/)
- Gate logic: "brief locks scope, script locks words, boards lock structure, styleframes lock look, animatic locks timing, picture lock locks motion"; feedback against a locked layer is a change request (search snippet) — [Art of Styleframe, Motion graphics production workflow](https://artofstyleframe.com/blog/motion-graphics-production-workflow/)
- Common explainer tool stack: Illustrator, Photoshop, After Effects (search snippet) — [Skillshare course listing](https://www.skillshare.com/en/classes/intro-to-motion-graphics-explainer-videos-from-storyboard-to-animation/1829131241)

### Inferences
Proposed stage-by-stage workflow for the solo + agent Remotion pipeline (deliverable, gate, automation). This is my translation of the cited studio practice:

| # | Stage | Deliverable | Review gate (who) | Code-pipeline form |
|---|---|---|---|---|
| 0 | One-time: style bible + model sheets | Tokens, turnaround, expression/mouth/pose contact sheets | Human approves stills once; becomes golden reference | `style.ts`, rig components, golden PNGs in repo |
| 1 | Research | Source sheet (claims mapped to archival sources) | Human fact check | JSON/MD per episode; every claim has a source id |
| 2 | Script | 45 to 60 s narration (about 110 to 160 words) with shot list | Human approval; locks words | `shots[]` contract with text, type (archival / story / host aside), duration |
| 3 | Voiceover | Final audio + word timestamps | Listen-through; locks timing source | Audio file + forced-alignment JSON |
| 4 | Storyboard | One still per shot | Agent self-check + human skim | Render frame at mid-point of each shot with placeholder poses |
| 5 | Animatic | Low-res video: stills cut to the VO, captions in place | Human approval; locks timing and structure. Most important gate | Remotion render at reduced scale with posing only, no in-betweens |
| 6 | Layout | Final framing, safe zones, backgrounds, camera per shot | Automated safe-zone and overlap checks | Layout props per shot; bounding-box assertions |
| 7 | Key posing (blocking) | Stepped/held key poses per beat | "Pose test": contact sheet of keys + silhouettes | Pose keyframes with stepped interpolation |
| 8 | In-between / polish | Eases, arcs, overlap, blinks, moving holds | Half-speed and frame-step review of flagged shots | Switch interpolation to springs/eases; add secondary motion layers |
| 9 | Lip-sync | Visemes on host | Spot-check of 2 to 3 lines | Phoneme timings to viseme enum, mouth leads audio slightly |
| 10 | Compositing | Shadows, rim, depth blur, parallax, grade, grain | A/B still vs ungraded | Wrapper components and CSS/SVG filters |
| 11 | Sound | Music ducked under VO, SFX on beats, loudness normalised | Loudness meter + listen on phone | ffmpeg loudness pass |
| 12 | Final QC | Full render + automated report + human watch | Checklist sign-off | Script over rendered frames (see section 3) |

- For a solo pipeline the cheap-to-expensive ordering argues for spending disproportionate effort on gates 2 and 5: everything before the animatic is text and stills that an agent can regenerate in minutes; everything after is render time and human watch time.
- Because VO precedes storyboard in the TED-Ed style workflow, shot durations should be derived from VO timestamps, not guessed.
- Kurzgesagt's 1,200 hours for 9 minutes is about 130 hours per finished minute at top-tier quality with a team; not a target for a solo pipeline but a useful ceiling reference for where the craft cost sits (script and manual animation).

### Gaps
- Could not read Kurzgesagt's own process page or video transcript (hosts blocked), so their tool list and per-stage hour split are not verified here. I found no public per-stage hour breakdown from Kurzgesagt, TED-Ed or Vox.
- Found nothing specific on Vox's animation process or on short-form animated channels' own workflow statements.
- The only percentage for time split is the 25 to 30 percent pre-production figure from one vendor blog; no reliable split for design vs rig vs animation vs comp vs sound.
- The "110 to 160 words" figure in the table is my estimate from normal narration pace, unsourced.

## 3. Review practice: animatic approval, pose tests, dailies, review checklists, and automated checks on rendered frames

### Takeaway
Studios gate animation behind an approved animatic and an approved blocking (key pose) pass, and review the same shot in several modes: real time, half speed, frame by frame, and silhouette. Most classic checklist items (silhouette, arcs, spacing, hold variety, lip-sync lead) can be turned into either a contact sheet for a human or a numeric check on rendered frames with ffmpeg filters and pixel diffs.

### Cited Findings
- Once the animatic is approved, the animation department starts; before inking, a key animator makes a pencil test (rough filmed version with soundtrack) to catch mistakes early (search snippet) — [RemNote, Traditional animation production workflow](https://www.remnote.com/learn/arts-and-humanities/animation/traditional-animation-production-workflow-study-deck)
- The finalized animatic becomes the master reference track for all later departments (search snippet) — [BINUS Animation, Animatic Creation and Pacing Lock](https://animation.binus.ac.id/2025/12/09/animatic-creation-and-pacing-lock/)
- "Once a blocking pass is approved by the director, it is the task of the animator to refine the animation to a final state" (search snippet) — [Blender Studio artist guide, Animation](https://studio.blender.org/tools/artist-guide/shot-production/animation)
- Review in several modes: real time, half speed for spacing and eases, frame by frame for contacts, and a silhouette/flat-lit view; the same animation can look fine in real time yet show major problems at half speed or in silhouette (search snippet) — [Cursa, Polish workflow: evaluation, playblasts and targeted fixes](https://cursa.app/en/page/polish-workflow-evaluation-playblasts-and-targeted-fixes)
- Staging in silhouette: a pose should be interpretable as a black-and-white silhouette (search snippet) — [University of Washington CSE animation checklist](https://courses.cs.washington.edu/courses/cse459/03wi/HelpEtc/animCheck.html)
- Checklist items: arcs are tracked ("everything curves unless intentionally broken"); spacing is varied, bunched at the ends and spread in the middle for slow-in/slow-out; a dull shot often has holds and transitions that are all the same length, so mix fast flurries with longer holds (search snippets) — [Animation principles refresher skill](https://skills.sh/dylantarre/animation-principles/animation-principles-refresher); [UW checklist](https://courses.cs.washington.edu/courses/cse459/03wi/HelpEtc/animCheck.html)
- Moving holds: keep life in a held pose through breathing, eye darts and slight momentum (search snippet) — [AnimSchool blog, animation tips](https://blog.animschool.edu/tag/animation-tips/page/4)
- Lip-sync: avoid mouths that go too wide or too narrow; one Pixar animator offsets lip-sync about two frames early so the mouth shape arrives before the sound; mouth shapes should be posed together with the main poses and expression, not bolted on later (search snippets) — [80.lv, 7 tips for animation beginners](https://80.lv/articles/7-tips-for-animation-beginners/); [Game Developer, More than movements](https://gamedeveloper.com/art/more-than-movements-solving-animation-problems)
- Versioned review lets reviewers step back from final to blocking to animatic for the same shot (search snippet) — [Foundry, efficient review for animation studios](https://www.foundry.com/insights/film-tv/efficient-review-animation-studios)
- ffmpeg `freezedetect` flags frozen/repeated frames; its noise tolerance default is 0.001 in the source, with community starting values like `n=0.003:d=2` (search snippets; ffmpeg.org blocked) — [FFmpeg freezedetect source](https://ffmpeg.org/doxygen/trunk/vf__freezedetect_8c_source.html); [community ffmpeg analysis guide](https://agent-skills.md/skills/josiahsiegel/claude-plugin-marketplace/ffmpeg-video-analysis)
- ffmpeg `blackdetect` finds black segments (community baseline `d=0.5:pic_th=0.98:pix_th=0.10`); `scdet` detects scene changes from frame-to-frame difference (threshold about 10 as a start); `ssim` reports per-frame structural similarity and can log to a stats file (search snippets) — [community ffmpeg analysis guide](https://agent-skills.md/skills/josiahsiegel/claude-plugin-marketplace/ffmpeg-video-analysis)
- PySceneDetect offers content-aware cut detection in Python (search snippet) — [PySceneDetect on GitHub](https://github.com/Breakthrough/PySceneDetect)
- pixelmatch is a small JS pixel-level image comparison library made for screenshot tests; takes a threshold and outputs a diff image; runs in Node and the browser (search snippet) — [mapbox/pixelmatch README](https://raw.githubusercontent.com/mapbox/pixelmatch/main/README.md)

### Inferences
Human review checklist (per shot), assembled from the cited items:
1. Silhouette: does each key pose read as a black shape? One clear idea per shot?
2. Arcs: do hands/head travel on curves between keys?
3. Spacing: eased in/out, not linear; no even spacing unless mechanical.
4. Holds: varied lengths; no dead hold without a moving hold (blink, breath, eye dart).
5. Lip-sync: mouth leads audio by about 2 frames at 30 fps; shapes not extreme; jaw/expression pose agrees with the line.
6. Eye line: host looks at camera for asides, at the object/source when pointing (unsourced, see Gaps).
7. On-model: proportions, palette and stroke width match the model sheet.
8. Layout: nothing important in UI-covered zones; captions do not cover faces or the archival source's key detail.

Automated checks an agent can run on rendered frames (my design; thresholds need calibration on the project's own footage):

| Check | Method | Fail signal |
|---|---|---|
| Static-frame / dead-air | `freezedetect`, or mean absolute difference between consecutive frames | Unintended freeze longer than about 0.5 to 1 s inside an animated shot (intentional archival holds whitelisted via `shots[]`) |
| Motion amount per frame | Per-frame mean abs diff (ffmpeg `tblend=difference` + `signalstats`, or numpy); plot per shot | Shot with near-zero motion for its whole length; or a single-frame spike not at a cut (a pop/teleport) |
| Flicker | Frame-to-frame mean luma delta alternating in sign; diff of frame N vs N+2 small while N vs N+1 large | 1-frame flashes, z-order popping, nondeterministic render (e.g. unseeded random) |
| Cut map vs plan | `scdet`/PySceneDetect cut times compared with `shots[]` boundaries | Cut missing or off by more than 1 frame; unplanned hard change |
| Shot length distribution | From `shots[]` | Any shot longer than the chosen ceiling without internal motion event |
| Safe zones | Compute bounding boxes of captions/host face/key props from layout props (or alpha masks of those layers) against the safe rectangle | Any overlap with UI zones |
| Caption overlap | Intersection of caption bbox with face bbox and with declared "region of interest" of archival image | Non-zero intersection |
| Text overflow / legibility | Measure text width vs container; minimum font px; contrast ratio | Overflow, tiny text, low contrast |
| On-model regression | Render model-sheet contact sheets; pixelmatch vs golden | Any diff outside tolerance after rig code changes |
| Silhouette sheet | Render key poses with all fills black | Human glance, or flag poses where arm bbox lies wholly inside torso bbox |
| Black/blank frames | `blackdetect`; first and last frame non-empty | Any hit |
| Audio | Integrated loudness, true peak, silence detection; VO vs caption timing drift | Out of target range; silence gap longer than planned |
| Lip-sync alignment | Compare viseme-change timestamps with phoneme timestamps | Mouth lagging audio |

- In a code pipeline many checks are cheaper on the scene graph (bounding boxes from props, known keyframe times) than on pixels; pixel checks are the backstop for things the code does not know (render glitches, font fallback, filter artefacts).
- "Dailies" for a solo creator maps to an auto-generated review page per render: animatic vs current side by side, contact sheet of key poses, motion graph, and the list of failed checks.

### Gaps
- No source found describing eye-line review rules; item 6 is from general knowledge.
- No published thresholds for "enough motion per frame" or flicker metrics for 2D animation; all thresholds must be calibrated empirically.
- ffmpeg official filter docs were unreachable, so exact option names/defaults (other than freezedetect noise default) should be verified locally with `ffmpeg -h filter=<name>`. Flicker detection via luma statistics is a general-knowledge approach, not confirmed by a source here.

## 4. Short-form specifics: retention drivers and safe zones for 1080x1920

### Takeaway
Published safe-zone numbers for YouTube Shorts are third-party and disagree; the most commonly repeated set is top 288 px, bottom 672 px, left 48 px, right 192 px (a central 840 x 960 box), which is also the most conservative. Retention advice (hook within 1 to 3 s, visual change every 1 to 2.5 s, burned-in captions) comes almost entirely from creator-tool blogs with weak or absent primary data; the only official metric anchors are "viewed vs swiped away" and average view duration in YouTube Studio.

### Cited Findings
- Shorts safe-zone margins on a 1080x1920 canvas: 288 px top, 672 px bottom, 48 px left, 192 px right (AdWave labels these "Official"; not confirmed against Google's own docs) (search snippets) — [Socialync](https://www.socialync.io/tools/safe-zones/youtube-shorts); [AdWave safe zones](https://adwave.com/tools/safe-zones)
- Keep 672 px clear at the bottom (channel name, Subscribe, title) and 192 px on the right (engagement buttons) (search snippet) — [Revid, Shorts safe zone checker](https://www.revid.ai/youtube-shorts-safe-zone)
- Google is said to publish an official vertical safe-zone PNG template for advertisers; resulting safe area reported as 840 x 960 px (search snippet) — [Somake, Shorts aspect ratio](https://www.somake.ai/blog/youtube-shorts-aspect-ratio)
- Conflicting, looser estimates: 984 x 1500 px safe area with bottom 300 px and right 96 px blocked — [AdaptlyPost 2026 guide](https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide); central 900 x 1160 px — [Poster.ly checker](https://www.poster.ly/tools/youtube-shorts-safe-zone-checker) (search snippets)
- Paid Shorts ads need extra bottom margin because of the CTA button (search snippet) — [AdManage](https://admanage.ai/youtube-shorts-safe-zone)
- YouTube Studio reports "viewed vs swiped away" and average view duration for Shorts; these two are described as the numbers that drive distribution (search snippet) — [vidIQ, Get more views on Shorts](https://vidiq.com/blog/post/get-more-views-youtube-shorts/); [ContentStudio Shorts analytics guide](https://contentstudio.io/blog/youtube-shorts-analytics-guide)
- There is no official universal retention threshold; compare against your own Shorts of similar length (search snippet) — [ByteCap, Shorts retention benchmarks](https://www.bytecap.io/research/youtube-shorts-retention-benchmarks)
- Vendor benchmarks (unverified): viewed-vs-swiped 70 to 90 percent performed best in an analysis attributed to Paddy Galloway of 3.3 billion Shorts views (secondary citation); another blog sets 75 percent+ as target and under 50 percent as hook failure (search snippets) — [Shortimize](https://www.shortimize.com/blog/youtube-shorts-retention-rate); [OpusClip hook formulas](https://www.opus.pro/blog/youtube-shorts-hook-formulas)
- Hook window: sources vary between "first second", "first 1 to 2 seconds" and "first 3 seconds" (search snippets) — [OpusClip](https://www.opus.pro/blog/youtube-shorts-hook-formulas); [TubeBuddy](https://www.tubebuddy.com/blog/youtube-shorts-engagement-tips/)
- Pacing advice: cuts/scene changes every 1.5 to 2.5 s, or every 1 to 2 s; slow pacing and dead air named as drop-off causes (blog advice; search snippets) — [OpusClip, ideal Shorts length and format](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention); [Fluxnote](https://fluxnote.io/guides/increase-audience-retention-youtube-shorts)
- Burned-in captions are universally recommended, but the "15 to 25 percent retention lift" figure circulates without a cited source (search snippet) — [Virvid](https://virvid.ai/blog/shorts-retention-blueprint-ai-data-signals)

### Inferences
- Recommended working safe rectangle for this project: x from 48 to 888, y from 288 to 1248 (840 x 960) for anything that must be read (captions, source citations, host face). Full-frame archival images can bleed to the edges, but their key detail and any citation label must sit inside the rectangle. The same conservative box also covers TikTok/Reels reasonably, though that is not verified here.
- Captions therefore sit in the middle-lower third (roughly y 1000 to 1240), not at the bottom edge as in landscape video.
- Because numbers conflict, verify once by uploading an unlisted test Short with a pixel grid and screenshotting on a phone; then freeze the constants in `style.ts`.
- "Visual change every 1 to 2.5 s" need not mean a cut: in animation, a pose change, camera push, caption swap or prop entrance counts as a motion event. A code pipeline can enforce "no interval longer than N seconds without a declared motion event" from the `shots[]` data.
- First frame matters as the de facto thumbnail in the feed: it should already contain the host or the most striking archival image plus the hook text, never a fade from black.

### Gaps
- Could not reach support.google.com to confirm any official Google safe-zone figures or the template; treat all pixel margins as third-party.
- No peer-reviewed or first-party data on shot length, motion density or caption style versus retention for animated Shorts. Nothing found specific to animated (as opposed to live-action) Shorts.
- TikTok safe-zone margins were not researched in depth.

## 5. Vectorising raster character art into a clean layered SVG rig

### Takeaway
Auto-tracers (potrace, vtracer, autotrace, Inkscape Trace Bitmap, Illustrator Image Trace) give a flat picture made of colour regions, not a rig: no named parts, no hidden geometry behind overlaps, no pivots, and usually too many nodes. Professional practice (Toon Boom) is to trace the model by hand part by part, completing hidden lines and using as few points as possible. Hand-coding SVG over a semi-transparent reference with a pixel-diff loop is a documented practice for AI agents, and is the better fit for a simple flat-colour, navy-outline host; auto-trace is useful as a measuring aid.

### Cited Findings
- Potrace: traces a bitmap into smooth scalable vectors; input is PBM/PGM/PPM/BMP only, effectively black-and-white (no colour tracing); outputs SVG, PDF, EPS, PostScript, DXF, GeoJSON and others; licence GNU GPL v2 or later, with a commercial "Potrace Professional" dual licence from Icosasoft; latest version 1.16 released 17 Sep 2019; key options `--turdsize` (speckle suppression, default 2), `--alphamax` (corner threshold, default 1), `--opttolerance` (curve optimisation, default 0.2); companion `mkbitmap` pre-processes greyscale/colour images (page fetched) — [Potrace home page](https://potrace.sourceforge.net/)
- vtracer: open-source raster to SVG converter that handles colour images, photos and pixel art; compared to Potrace it adds a colour pipeline and replaces Potrace's optimal-polygon search with a faster linear pipeline; compared to Illustrator Image Trace its output is more compact because it stacks shapes instead of producing shapes with holes (README fetched) — [vtracer README](https://raw.githubusercontent.com/visioncortex/vtracer/master/README.md)
- vtracer options: `--hierarchical stacked` (default) or `cutout` (seam-free mosaic with shared boundaries); `--mode pixel|polygon|spline`; `--filter-speckle`; `--color-precision` (bits per channel); `--gradient-step`; `--corner-threshold` (60), `--segment-length` (4), `--splice-threshold` (45); `--path-precision`; `--simplify` tolerance in px (1 to 2.5 suggested) as the main size/smoothness control; bindings for Python (`pip install vtracer`), Node/wasm (`@visioncortex/vtracer`) and Rust (README fetched; some of these flags may be newer than older releases) — [vtracer README](https://raw.githubusercontent.com/visioncortex/vtracer/master/README.md)
- vtracer licence: MIT (search snippet from package index; the README text I fetched did not state it) — [ecosyste.ms listing](https://awesome.ecosyste.ms/projects/github.com%2Fvisioncortex%2Fvtracer); repo: [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- AutoTrace: program GPL v2+, library LGPL v2.1+; outline and centerline tracing; colour reduction before tracing (e.g. `-color-count 4`); despeckling; inputs PNG/BMP/TGA/PNM (more via ImageMagick); outputs SVG, EPS, PDF, AI, DXF and others (page fetched) — [autotrace on GitHub](https://github.com/autotrace/autotrace)
- Inkscape Trace Bitmap is built on Potrace; the official tutorial recommends Path > Simplify afterwards to make the output much easier to edit (search snippet; inkscape.org blocked) — [Inkscape tutorial: Tracing bitmaps](https://inkscape.org/doc/tutorials/tracing/tutorial-tracing.html)
- User-reported limits: Simplify may cut nodes by about 60 percent but deforms the path; traced imports can have thousands of nodes; Trace Bitmap outlines both edges of a dark line rather than its centre (so an outlined cartoon becomes an outline-shaped blob, not a stroke) (forum posts; search snippets) — [Inkscape forum, combining nodes](https://inkscape.org/forums/questions/combining-nodes-in-multiple-traced-paths); [Easel forum, thousands of nodes](https://forum.easel.com/t/inkscape-svg-import-thousands-of-nodes/81007); [Inkscape forum, accurate result with trace bitmap](https://inkscape.org/forums/questions/difficulty-getting-an-accurate-result-with-trace-bitmap)
- Studio rig-building method: "trace your model, completing the hidden lines and filling the gaps", one layer per body part, as few points as possible; hierarchy for each arm and leg; a master peg above the whole rig; limbs, head, hands, feet and facial features on separate layers (search snippets) — [Toon Boom Harmony, How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html); [Toon Boom, multi-pose deformation rig prep](https://docs.toonboom.com/help/harmony-20/premium/deformation/about-character-prep-multi-pose-deformation-rig.html)
- Draw order can be controlled independently of the parent hierarchy, which matters when an arm crosses the torso; pivots are set per part at the joint (search snippet) — [Godot docs, Cutout animation](https://docs.godotengine.org/en/latest/tutorials/animation/cutout_animation.html)
- Moho workflow likewise imports the sketch and redraws it as vectors (search snippet) — [Toon Boom/Moho-related search result via Skillshare rigging class](https://www.skillshare.com/en/classes/quick-and-easy-2d-character-rigging/1741281823)
- Hand-coded SVG against a reference is documented for AI agents: set the SVG viewBox to the reference image's pixel dimensions, place the reference as a semi-transparent overlay to calibrate, keep coordinates in reference-pixel space and scale once at the end; the project page includes an overlay toggle (search snippet) — [Claude Draws a Birb, lessons learnt](https://ghost---shadow.github.io/claude-draws-a-birb/lessons-learnt.html)
- An image-to-SVG agent skill advises isolating each feature, comparing it with a cropped reference, building it as a standalone SVG, then compositing (search snippet) — [image-to-svg skill](https://www.skills.sh/shhac/skills/image-to-svg)
- Hand-writing SVG paths is an established craft with published recipes (search snippet) — [Smashing Magazine, SVG coding examples](https://smashingmagazine.com/2024/09/svg-coding-examples-recipes-writing-vectors-by-hand/)

### Inferences
Trade-off summary (my assessment from the cited capabilities):

| Approach | Strength | Weakness for a rig | Licence |
|---|---|---|---|
| potrace / Inkscape Trace Bitmap | Very smooth curves on clean B/W shapes | B/W only; one blob per colour pass; outline becomes a filled ring; no parts | GPL v2+ (output SVGs are not affected by the tool's licence, in my understanding; only embedding the code is) |
| vtracer | Colour, fast, stacked layers, MIT, Python/Node bindings | Layers are by colour region, not by body part; anti-aliased edges produce sliver shapes; still no hidden geometry | MIT |
| autotrace | Centerline mode can recover strokes from line art | Older, quality varies; colour by reduction only | GPL / LGPL |
| Adobe Image Trace | Good presets, GUI | Proprietary, not scriptable in this pipeline; shapes with holes | Commercial |
| Manual / hand-coded Bezier per part | Minimal nodes, named parts, true strokes (`stroke` attribute instead of filled outline), hidden joint areas drawn, pivots chosen | Slow per character; fidelity depends on review loop | n/a |

Recommended hybrid for a flat-colour, navy-outline host:
1. Crop the front view (and each expression) from the character sheet; set SVG `viewBox` to the crop's pixel size.
2. Run vtracer (and/or potrace per colour mask) only to extract measurements: palette hex values, bounding boxes of head/eyes/torso, key anchor coordinates, outline thickness. Do not ship its paths.
3. Hand-code each part as a separate `<g>` with few-node paths: fill shape + `stroke` in navy with round joins, so the outline is a real stroke that can keep constant width when parts scale.
4. Extend every limb under its parent (round joint caps, overlap patches) so rotation never reveals a gap; set `transform-origin` at joints; define draw order separately from hierarchy.
5. Verification loop: render the assembled neutral pose at reference resolution; produce (a) a 50 percent overlay, (b) a difference image, (c) a blink/onion-skin toggle; iterate on the largest diff region. Metrics: pixelmatch mismatch ratio or SSIM on the whole figure, plus IoU of the silhouette masks (IoU is my suggestion).
6. Repeat the diff for each expression and mouth shape on the sheet; then freeze these renders as golden images.
- Expect the diff never to reach zero (anti-aliasing, hand-drawn wobble in the source). A human "looks like the same character" sign-off is still the gate; the diff is for finding where to look.
- Node-count discipline matters for animation: fewer control points make shape interpolation between poses or mouth shapes stable; auto-traced paths with differing node counts cannot be morphed directly.

### Gaps
- Could not read Inkscape's docs directly; mode list (brightness cutoff, edge detection, colour quantisation, multiple scans, autotrace/centerline options in newer versions) is not verified here.
- Adobe Image Trace capabilities were not researched from Adobe sources.
- No source found that treats "difference image / onion-skin comparison of hand-coded SVG against reference" as an established studio practice; the evidence is agent/hobby projects plus general visual-regression tooling. Tracing over a reference layer is standard in the Toon Boom docs, which is the closest professional analogue.
- No quantitative comparison of node counts or fidelity between tracers for cartoon art was found.
- The statement that GPL does not attach to a tool's output is my understanding, not sourced; check if it matters.

## 6. Compositing polish that raises perceived quality cheaply, and what is cheap in SVG/CSS

### Takeaway
I found little directly sourced material ranking compositing tricks by perceived-quality gain; what is sourced concerns feasibility in Remotion/CSS: blur, drop-shadow, brightness/contrast filters and same-document SVG filters (feGaussianBlur, feOffset, feColorMatrix) are supported, and Remotion's current motion blur recommendation is the HTML-in-canvas component rather than Trail / CameraMotionBlur. The ranking below is therefore mostly inference.

### Cited Findings
- Remotion docs now describe `Trail` and `CameraMotionBlur` as "not recommended anymore" and point to `HtmlInCanvasMotionBlur` as the state-of-the-art implementation; `shutterAngle` controls exposure length and `samples` controls smoothness (CameraMotionBlur default shutter angle 180, 5 to 10 samples suggested; HTML-in-canvas default 8 samples, max 64) (search snippets; remotion.dev blocked) — [Remotion motion blur guide](https://www.remotion.dev/docs/motion-blur-guide); [CameraMotionBlur](https://remotion.dev/docs/motion-blur/camera-motion-blur); [HTML-in-canvas motion blur](https://www.remotion.dev/docs/motion-blur/html-in-canvas-motion-blur)
- `Trail` duplicates its children with a time offset per layer (props `layers`, `lagInFrames`) and does not simulate a real camera exposure; CameraMotionBlur can make colours and opacity inaccurate (search snippets) — [Remotion Trail](https://www.remotion.dev/docs/motion-blur/trail); [CameraMotionBlur](https://remotion.dev/docs/motion-blur/camera-motion-blur)
- A Remotion limitations page (for client-side rendering) lists supported CSS filter functions including `blur()`, `brightness()`, `contrast()`, `drop-shadow()`, and `url()` references to same-document SVG filters using feColorMatrix, feGaussianBlur and feOffset; feTurbulence is not in that list (search snippet; applies to the client-side renderer, standard server rendering in headless Chrome is broader) — [Remotion client-side rendering limitations](https://www.remotion.dev/docs/client-side-rendering/limitations)
- The standard SVG drop-shadow recipe is: offset the source alpha, blur it, composite under the graphic; CSS `drop-shadow()` with zero offset gives a glow (search snippets) — [MDN, Applying effects with SVG filters](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/Filters); [MDN, Using filter effects](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_filter_effects/Using_filter_effects)
- Multiple feGaussianBlur filters on moving SVG elements have caused real-time jank in some browsers (old Firefox bug; Chromium smooth) (search snippet) — [Mozilla bug 925025](https://bugzilla.mozilla.org/show_bug.cgi?id=925025)

### Inferences
Cheapness ranking for a Remotion (headless Chromium, offline render) pipeline. Real-time jank does not matter for offline rendering; only render time per frame does. All of this is my judgement:

| Technique | How in SVG/CSS | Cost | Notes |
|---|---|---|---|
| Consistent light direction | A single `LIGHT_DIR` token; every shade shape and shadow offset derived from it | Free | Biggest consistency win; pure discipline |
| Contact shadow | Flattened dark ellipse under feet/props, opacity about 0.15 to 0.3, scales with height off the ground | Free | Grounds characters; animate with jumps |
| Cel shade / rim light | Second path clipped to the body (`clipPath`) offset toward/away from light; thin lighter stroke on the lit edge | Cheap | Keep it as one shape per part to stay on style |
| Parallax layers | 3 to 4 background groups translated at different rates under a camera transform | Free | Works with subtle camera moves |
| Subtle camera move | Wrapper `transform: scale() translate()` eased over the shot (2 to 5 percent push-in) | Free | Adds motion to archival full-frame stills too (Ken Burns) |
| Depth-of-field | CSS `filter: blur(Npx)` on background group only | Moderate | Blur is the costliest common filter; pre-render static blurred backgrounds to PNG once |
| Colour grade | Full-frame overlay with `mix-blend-mode` (soft-light/multiply) or feColorMatrix; vignette via radial gradient | Cheap | One grade for animated shots helps archival and cartoon shots sit together |
| Grain / paper texture | Tiled pre-made noise PNG overlay at low opacity, offset per frame using a seeded random; avoid live feTurbulence | Cheap | Must be deterministic per frame to avoid flicker-check failures |
| Smears / motion blur | Hand-authored smear frames (stretched shape for 1 to 2 frames) or Remotion motion-blur component on fast elements only | Smear free; sampled blur multiplies render time by sample count | For flat cartoon style, smears and squash/stretch fit better than photographic blur |
| Drop shadow on cards/captions | CSS `drop-shadow()` or `box-shadow` | Cheap | Helps captions and source cards separate from busy archival images |

- For the hybrid format, a shared treatment across archival and animated shots (same caption style, same subtle grain and vignette, same camera drift language) is what makes it feel like one film rather than a slideshow plus cartoon.

### Gaps
- No authoritative source found that measures perceived-quality gain per technique; the ranking is judgement.
- Remotion docs could not be read directly; verify the motion-blur component names/props and filter support against the installed Remotion version. `mix-blend-mode` and feTurbulence behaviour in Remotion renders was not confirmed.
- No render-time benchmarks for CSS blur or SVG filters at 1080x1920 were found.

## 7. YouTube policies: AI-assisted / synthetic content disclosure and "inauthentic (repetitive) content" monetisation rules

### Takeaway
Animation and other clearly unrealistic content, and AI used for production assistance (scripts, etc.), do not require YouTube's altered/synthetic disclosure; realistic content a viewer could mistake for real does. For monetisation, AI use is not itself a violation: the risk is "inauthentic content", i.e. mass-produced, templated or repetitive videos with only superficial differences. The policy was renamed on 15 July 2025 and reportedly clarified again in July 2026 into three explicit categories. A templated, agent-authored Shorts series is exactly the pattern reviewers look for, so per-episode variation and visible human editorial input matter.

### Cited Findings
- On 15 July 2025 YouTube updated YPP guidelines "to better identify mass-produced and repetitious content"; "repetitious content" was renamed "inauthentic content" with the definition unchanged; YouTube called it a minor update to long-standing policy; such content was already ineligible (search snippets) — [TechCrunch, 9 Jul 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows); [Search Engine Journal](https://www.searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/); [Social Media Today](https://www.socialmediatoday.com/news/youtube-clarifies-monetization-update-inauthentic-repeated-content/752892/)
- The 2025 update did not change the separate reused-content policy; reaction, commentary and clip videos with analysis are unaffected (search snippets) — [Engadget](https://www.engadget.com/entertainment/youtube/never-fear-reaction-videos-are-still-allowed-under-youtubes-new-inauthentic-content-policy-222401009.html); [Search Engine Journal](https://www.searchenginejournal.com/youtube-clarifies-monetization-update-targeting-spam-not-reaction-channels/550123/)
- Help Center examples of non-monetisable inauthentic content: channels uploading multiple narrated stories with only superficial differences; multiple slideshow presentations with identical narration; image slideshows or scrolling text with minimal or no narrative, commentary or educational value (search snippet of the Help page) — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- Enforcement is channel-wide: if videos violate the guidelines, "or if we cannot clearly tell that you made the content, monetization may be removed from your entire channel" (search snippet) — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- Reused content not allowed: content copied from another online source without substantive modification; allowed when clips are used for critical review/commentary (search snippet) — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en); [vidIQ reused content guide](https://vidiq.com/blog/post/youtube-reused-content-policy-guide/)
- AI use alone is not a monetisation violation; the test is meaningful creator input; a template supplying script, visuals and narration without creator insight is the problem (secondary summary; search snippet) — [Search Engine Journal, what can stop a channel getting paid](https://www.searchenginejournal.com/youtube-explains-what-can-stop-a-channel-getting-paid); [PPC Land](https://ppc.land/youtube-clarifies-inauthentic-content-policy-changes/)
- July 2026: YouTube reworked the guidance under the inauthentic-content policy into three specific categories that lead to demonetisation (first: "Generic or Repetitive Content"); Tubefilter says it is not a new policy; TechCrunch dates the clarification to 16 July 2026 and says it affects all YPP members; coverage mentions repetitive AI-generated videos, synthetic personas and low-effort content, and a ban on monetising AI-generated personas (synthetic representations of real people) giving advice on finance, health or legal topics (search snippets; I could not open the articles) — [Tubefilter, 13 Jul 2026](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/); [TechCrunch, 20 Jul 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/); [TechRepublic](https://techrepublic.com/article/news-youtube-ai-video-monetization-rules)
- Disclosure: creators must disclose altered or synthetic content that a viewer could easily mistake for a real person, place, scene or event; not required for clearly unrealistic content "such as animation or someone riding a unicorn through a fantastical world", for special effects, minor edits (colour adjustment, background blur), or generative AI used for production assistance such as scripts; YouTube may add a label itself where content could mislead; the Help page's example list is explicitly non-exhaustive (search snippets) — [YouTube Help, Disclosing altered or synthetic content](https://support.google.com/youtube/answer/14328491?hl=en); [YouTube blog, March 2024](https://blog.youtube/news-and-events/disclosing-ai-generated-content); [The Register](https://www.theregister.com/2024/03/18/youtube_ai_tagging/)

### Inferences
- For this project: the cartoon host and animated story scenes are "clearly unrealistic" and would not need the altered-content label. The risk points are (a) any AI-generated image or video presented as, or mistakable for, real archival footage (must disclose, and it would undermine the "real sources for facts" premise, so avoid), and (b) a synthetic voice that imitates a real person. A generic TTS narrator for a cartoon host appears to fall under production assistance, but I could not confirm the Help page's exact wording on synthetic voices.
- Monetisation risk is about series sameness, not tooling. Practical mitigations: each episode has a distinct topic, script, source set and story scenes; avoid identical intro/outro blocks and identical shot templates across uploads; make the human editorial role evident (original research, source sheet in description, host commentary/asides that carry opinion or interpretation); keep archival material transformed by commentary and cite it, to stay clear of reused-content issues.
- A recurring host, consistent style and consistent caption design are normal series branding and are not what the cited examples describe; the examples target near-duplicate content. This distinction is my reading, not an official statement.
- Automated safeguard: a "similarity to previous episodes" check (share of reused shot templates, text similarity of scripts) could be added to final QC.

### Gaps
- support.google.com, blog.youtube and tubefilter.com were blocked, so I could not read the current Help Center wording, the three July 2026 categories in full, or the exact disclosure rules for synthetic voices. These should be read directly before relying on them.
- No official statement found on how the inauthentic-content policy is applied specifically to Shorts or to animated educational series.
- Could not confirm whether YouTube treats fully TTS-narrated content differently in monetisation review; claims on this in creator blogs were not sourced to YouTube.
