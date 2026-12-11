# Art direction and visual systems ("scenography") in faceless short-form explainer video

Evidence labels used below: **[policy]** = platform's own documentation or statement; **[practitioner]** = one named working editor/art director/designer; **[consensus]** = repeated across several independent how-to sources; **[vendor]** = blog of a tool seller (self-interested, treat as opinion); **[data]** = measured numbers (rare; none are controlled experiments). Search-snippet-only items are flagged "(snippet only, page not retrieved)".

## 1. What makes a video look like "AI slop" or a slideshow, to viewers and to YouTube?

### Takeaway
YouTube's written rule targets template-looking output: "image slideshows ... or scrolling text with minimal or no narrative, commentary, or educational value" and content with "minimal variation across videos"; it judges at channel level and concerns monetisation, not hosting. The visual tells named by commentators are (a) picture that does not match the specific thing the narration names, (b) generic stock or generated imagery, (c) one template repeated across uploads, and (d) generative artefacts (over-saturation, flat lighting, floaty camera, gibberish in-scene text).

### Cited Findings
- **[policy]** YouTube's monetisation policy section "Generic or Repetitive Content" (renamed from "repetitious" to "inauthentic content" on 15 July 2025) defines it as "content that looks like it's made with a template". Listed as not allowed: "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value"; "Similar or repetitive content with low educational value, commentary, narratives, or minimal variation across videos"; "AI-generated content made with generic or unoriginal templates". — [YouTube Help: channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- **[policy]** Explicitly allowed: reusing the same intro and outro when the bulk of the content differs; series where each video has its own storyline, focus or concept. — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)
- **[policy]** Reused-content rule (separate, unchanged in 2025): not allowed is "Content downloaded or copied from another online source without any substantive modifications" and clips "edited together with little or no narrative"; edited footage that adds a storyline or commentary is allowed. — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)
- **[policy, reported]** The July 2025 change was described by YouTube as a clarification, not a new rule; it restricts monetisation, not hosting. YouTube's cited examples included channels uploading slideshows that all have the same narration and narrated stories with only superficial differences. — [TechCrunch, 9 Jul 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows); [Search Engine Journal](https://www.searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/)
- **[policy, reported]** Gizmodo reported the scope as including "slideshow compilations" with "reused clips" and "highly repetitive formats, especially in Shorts", and noted it is unclear what counts as a "highly repetitive format". — [Gizmodo](https://gizmodo.com/youtube-cant-put-pandoras-ai-slop-back-in-the-box-2000626819)
- **[policy, reported]** On 16 July 2026 YouTube rolled out further clarification with three categories of inauthentic content; category 1 is "generic, repetitive, or template-based content" that is easy to produce with AI, CGI or templates "with little variation between videos". Trust-and-safety head Matt Halprin said the problem videos are "very generic and don't really have a narrative arc and don't really show your creativity", while AI use itself is not banned ("Sometimes those videos are great"). A channel with too much content in these categories cannot monetise. — [TechCrunch, 20 Jul 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
- **[vendor]** Twelve named "tells" of generated video: hand-morph frames; background/lighting that changes between cuts of the same scene; flat diffuse lighting with few hard shadows; over-saturated colour (reds, teals, yellows; "video game color grade"); unnaturally smooth, floaty camera motion; lip-sync errors; broken reflections; gibberish in-scene text; background figures with bad gait; repeating texture tiling; voice without breaths; "TTS plateau" (every sentence at the same prosodic level). — [OpusClip blog, Derek Coleman, 17 Apr 2026](https://www.opus.pro/blog/ai-slop-aesthetic-12-tells)
- **[consensus, from search summaries of several commentary pieces; individual pages not retrieved]** Format-level tells: a synthetic voice reading a script over a slideshow of stock images; visuals that do not match the narration (specific topic paired with generic imagery); one thumbnail template and one synthetic voice making videos blur together. — [Artlist blog](https://artlist.io/blog/what-is-ai-slop-and-why-it-matters-for-video-creators/); [NPR, 28 Aug 2025](https://www.npr.org/2025/08/28/nx-s1-5493485/ai-slop-videos-youtube-tiktok); [Overseer blog](https://www.overseeros.com/blog/ai-slop-vs-ai-assisted-youtube)
- **[practitioner]** Documentary-edit guide: match each shot to the line ("a named city at night gets that city at night"); never place a look-alike stock face beside a real person's name; use stock only for generic scenes and never label or imply it is archive; do not recycle one portrait every few seconds, change the shot type instead (object, room, street, document with the name). — [Umbrella Creators, Kevin Tabares, 27 Sep 2026](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[vendor]** Presenting a generated image as archival material is described as the fastest way to lose a history audience (snippet only, page not retrieved). — [async.com blog](https://async.com/blog/faceless-history-youtube-channe/)
- **[practitioner]** Vox art director Joey Sendaydiego warns in the other direction too: an overly polished look "can resemble an ad rather than editorial content". — [Storybench, 18 Apr 2024](https://www.storybench.org/?p=21229)

### Inferences
- The policy wording is about the absence of narrative/educational value and about variation across a channel, not about still images as such. A 60 s video built from stills is within policy if each video has its own storyline and the pictures are specific to it; the risk is a visibly identical template (same layout, same motion, same beat structure) repeated upload after upload. A pipeline should therefore vary per-video art direction inside a fixed brand frame (see section 6).
- "Mismatch" is the tell a programmatic pipeline can test for: every shot should be justifiable as the specific noun in that sentence (place, date, object, document), and generic "atmosphere" stock should be a counted, capped category.
- The generative-artefact list matters less for a pipeline using real archival photos and code-drawn diagrams, but two items transfer: over-saturated uniform colour and identical motion on every shot (the same slow zoom on every still reads as automated).

### Gaps
- YouTube publishes no visual criteria or thresholds for "looks like it's made with a template"; how classifiers or reviewers judge this is not documented.
- I found no viewer survey or retention dataset isolating which visual tells make audiences abandon a Short. All "tells" lists are opinion.
- The Hollywood Reporter piece on faceless creators caught by the crackdown could not be retrieved (paywall redirect); r/NewTubers and r/editors threads did not surface in search.

## 2. How do the best channels unify heterogeneous source material?

### Takeaway
The documented mechanism is a small set of rules decided per video before production: one anchor motif kept throughout, a handful of shared textures laid over everything, a deliberately small set of element types each with a fixed job, and a background-tone code for story sections. No source gives a numeric palette or typeface rule for these channels.

### Cited Findings
- **[practitioner]** Vox art director Joey Sendaydiego sets a distinct style per video tailored to the subject, enters at the scriptwriting stage to decide "what the essential image is", and keeps one unique element as an anchor through the whole video (flying words in the AI-writing video, with other visuals built on top). — [Storybench, 18 Apr 2024](https://www.storybench.org/?p=21229)
- **[practitioner]** Same source: a style can be borrowed from the subject's own visual culture. For the Fred Hampton video the team translated Black Panther-era protest posters into animation; for a teaching video everything was made of construction paper. — [Storybench](https://www.storybench.org/?p=21229)
- **[practitioner]** Animator Rohan Patrick McDonald (courtroom sequences for the documentary "Admissions Granted") fixed four rules to hold a collage style together under changing source material: (1) simple, colourful, rough-edged cut-out shapes and silhouettes; (2) five or six textures (paper, cement, ink smudges) layered over the cut-outs; (3) ink drawings reserved for characters and objects that must be recognisable and expressive; (4) light textured backgrounds for one setting, dark textured backgrounds for another. He chose collage because the subject (news clips, editorial excerpts) demanded it: "Anything else would have felt empty and not related to the subject matter." — [Thoughts on Threes (Substack)](https://thoughtsonthrees.substack.com/p/directing-in-my-anti-style-part-1)
- **[practitioner]** McDonald also notes that cut-out silhouettes avoid photo-licensing and resolution problems when the available images keep changing. — [Thoughts on Threes](https://thoughtsonthrees.substack.com/p/directing-in-my-anti-style-part-1)
- **[practitioner]** Vox-look breakdown: a still held for about 15 s is kept alive by a looping texture layer (five or six distressed textures cycling two or three per second; with one texture, flip and rotate it); a single adjustment layer above everything adds edge-only chromatic aberration and blur (centre masked out, feather 50), suited to 2D images and news clippings and "shouldn't be used constantly". — [PremiumBeat, Lewis McGregor, 8 Mar 2021](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- **[practitioner, snippet only, page returned 403]** Johnny Harris-style guide: texture "plays a huge role", with most graphics and photos carrying textured overlays, film burns, light leaks and noise/grain. — [Motion Array](https://motionarray.com/learn/premiere-pro/edit-documentary-in-premiere-pro/)
- **[practitioner]** Paper texture is applied to maps through displacement maps and blend modes (After Effects, PQ Grit Kit); Esri's cartography guide does the same with a watercolour-paper or parchment texture and a Color Burn blend. — [aescripts](https://aescripts.com/learn/give-your-maps-a-paper-texture-in-adobe-after-effects); [Esri ArcGIS Blog](https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/mapping/how-to-make-map-textures-for-arcgis-and-stuff)
- **[practitioner]** Each element type has one job: maps carry geography and movement, date cards carry chronology, drawn cards carry concepts, documents appear as what they are. — [Umbrella Creators](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[data, single agency's own measurement of two channels, not a study]** Shot-type mix measured on a client history channel: archival photos 66%, video b-roll 24%, drawn cards 3.6%, maps and diagrams 3%, date cards 1.8%. A reference channel: moving footage about 20.6% of runtime, archival footage about 12.5%, the rest mostly stills and text. — [Umbrella Creators](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[vendor]** Write a style sheet per channel (visual style, voice, caption font and highlight colour, music mood, aspect ratio) and treat captions as core identity because they are on screen almost the whole time: fix font, size, position and active-word highlight colour. — [Faceless Lab blog, 4 Aug 2026](https://facelesslab.video/blog/en/faceless-video-visual-style)
- **[vendor, snippet only]** Keep one "style bible" for colour, lighting, lens language and motion, unchanged "unless the story intentionally moves to a new visual chapter". — [seeddance.io blog](https://www.seeddance.io/blog/faceless-youtube-videos-ai-generated-scenes)
- **[channel's own page]** Kurzgesagt combines vector illustration, pixel-based illustration and infographics, 2D flat animation with 3D elements, and chooses "the best visual metaphors and ideas for each scene in the sketching phase"; the page gives no palette or style-guide detail. — [Kurzgesagt: our video process](https://kurzgesagt.org/youtube/)

### Inferences
- Unification in the documented cases is done by a shared overlay stack applied to every source (same paper/grain textures, same edge treatment, same shadow), not by finding sources that already match. For a Remotion pipeline this maps to one global "treatment" wrapper component (grain + paper multiply + edge vignette) through which every photo, engraving, clip and diagram passes.
- McDonald's light-background/dark-background rule is a cheap, codeable way to mark a story section change without introducing a new style.
- A per-video anchor motif (Sendaydiego) plus a per-channel caption system (vendor advice) gives two levels: the caption/type system is the channel constant, the anchor and palette are the per-video variable. This also answers the YouTube "template" concern.
- Duotone/limited-palette grading of mixed-era photos is widely practised but I found no retrievable source stating it as a rule for these channels; treat it as my inference from the texture-overlay logic, not a cited finding.

### Gaps
- No primary source from Vox, Johnny Harris, Fern, Neo, Polymatter or Kurzgesagt states a palette size, number of typefaces or layout grid. The "limited palette, one or two typefaces" rule is standard design teaching but I could not attach it to a source specific to these channels.
- No Fern or Neo behind-the-scenes source was found; search returned only freelancer listings describing "Fern-style" Blender work.
- Johnny Harris's own "How I Make My Maps" video and the Motion Array breakdown could not be read in full.

## 3. The documentary collage / paper cut-out / mixed-media style: how it is built and why it works

### Takeaway
The look is assembled from cut-out subjects with visible (rough or white-bordered) edges, drop shadows, stacked scanned textures, reduced frame rate (12 fps and below) for a stop-motion stutter, and a slow 3D camera move through layers separated in depth. Practitioners justify it as handmade and imperfect, hence the opposite of generated polish, and as a way to turn stills into shots when no footage exists.

### Cited Findings
- **[consensus, described in several tool/tutorial pages]** Ingredients of the "Vox style": layered paper collage, archival photos, annotated maps, kinetic typography and charts; halftone cut-outs with a white scissor border, torn paper, aged paper grain, stop-motion moves, slow camera push-in. — [anijam.ai tool description](https://www.anijam.ai/tools/vox-style-animation/); [lilys.ai note](https://lilys.ai/notes/ms/ai-coding-20260813/vox-style-animation) (both are tool descriptions, not analyses)
- **[practitioner]** Digital paper cut-out: visible edges and subtle textures resembling cut paper or cardboard, sometimes with shadows for depth, so elements look glued together and keep handmade imperfection. Layered textures: scanned paper, film grain, fabric, paint strokes, noise, then animated so flat visuals do not look dull. Photomontage: cut, composite and animate stills using contrast, juxtaposition, scale shifts and rhythmic motion rather than realism. — [Storyblocks, Tammy Danan, 26 Jan 2026](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- **[practitioner]** Frame-rate reduction is part of the look: one artist reduces 24 fps footage to 12, 10 or 8 fps before printing and reworking frames ("kind of like a flipbook"). — [Storyblocks](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- **[practitioner]** Vox breakdown: build motion graphics in a 12 fps composition and drop them into a 24 fps edit so they stutter; this adds "personality" to simple elements such as lower thirds or graphics scaling up from 0%. Lower thirds use a rough texture with jagged edges revealed by a mask that expands frame by frame, skipping frames, with the text following a few frames later. — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- **[practitioner]** Vox "tracking transition": two sequences as 3D layers, a 3D camera pushes forward or back with eased keyframes peaking at the edit point, with a blur that rises at the cut and is shorter than the camera move. — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- **[consensus, long-standing tutorials]** 2.5D parallax: separate foreground subject from background (fill the hole behind it), place layers in z-space, animate a 3D camera; the effect "relies on an adequate distance between the 3D layers in z space". It is used in documentaries when only stills of an event exist; also called "The Kid Stays in the Picture" effect; presented as an alternative to the Ken Burns pan. — [Adobe After Effects tutorial](https://www.adobe.com/learn/after-effects/web/animate-picture); [Envato Tuts+](https://photography.tutsplus.com/tutorials/create-a-realistic-camera-move-with-parallax--ae-453); [PetaPixel, 2017](https://petapixel.com/2017/08/09/give-still-photos-2-5d-parallax-effect-photoshop/)
- **[practitioner]** Why it works, in practitioners' words: imperfection is the point; collage works best "when [it's] used for storytelling, not just quick visuals" (Frahan Butt); one artist links the style's rise to AI because it "feels more human". — [Storyblocks](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- **[practitioner]** Collage fits subjects that are themselves made of documents, clippings and editorial excerpts. — [Thoughts on Threes](https://thoughtsonthrees.substack.com/p/directing-in-my-anti-style-part-1)
- **[practitioner]** Vox works at a speed that requires a repeatable kit: one to two videos a week, "two to three weeks max" per video; success is judged on retention (about four minutes average watch time on long-form). — [Storybench](https://www.storybench.org/?p=21229)

### Inferences
- A code recipe consistent with the sources: (1) background plate = paper/desk texture; (2) each photo or engraving is a cut-out or a "print" with a border and a soft drop shadow; (3) two to four depth layers with different translate/scale rates under one virtual camera move; (4) a looping texture layer (several textures cycling at a few per second) over the full frame; (5) graphic elements animated "on twos" (update every second frame at 24/30 fps, i.e. quantise the animation clock) while the camera move stays smooth; (6) edge-only blur/aberration as an occasional accent.
- In Remotion the 12 fps stutter is a time-quantisation of the frame value passed to element animations, which is cheap and deterministic; the camera can keep the full frame rate.
- The style suits a pipeline built on archival photos and engravings because its premise is that the material is physical paper. It gives a diegetic reason for different eras and print qualities to sit together (they are all "prints on the same table").
- Engravings and paper footage already carry texture; heavy overlay on top can double up. Calibrating overlay strength per asset class is my inference, not sourced.

### Gaps
- No source quantifies shadow offsets, layer counts, parallax ratios or camera speeds for vertical 9:16; the PremiumBeat figures (blur 3.5, feather 50) are for 16:9 After Effects comps.
- No retention data comparing collage treatment against plain Ken Burns stills was found.
- Fern/Neo-style 3D "mini-doc" construction is undocumented by the channels themselves.

## 4. Recurring motifs and persistent on-screen elements versus a new image per sentence

### Takeaway
Named practitioners from Vox and Johnny Harris describe choosing one anchor per video (a motif, a place, a map) and returning to it; maps and date cards are the standard persistent carriers of geography and chronology. I found no measured comparison against one-image-per-sentence cutting.

### Cited Findings
- **[practitioner]** Sendaydiego (Vox): choose one unique element as an anchor and keep it throughout; in the AI-writing video the flying-words motif recurs and other visuals are built on top of it. — [Storybench](https://www.storybench.org/?p=21229)
- **[practitioner, via secondary summary of his Storybench interview]** Johnny Harris looks for a "visual anchor", such as a place, journey or person, to make an abstract issue concrete (examples: a Hong Kong cage home, people crossing a border). — [DocumentaryTube, 13 Oct 2026](https://www.documentarytube.com/blog/johnny-harris-vs-vox-how-their-documentary-styles-differ/)
- **[practitioner]** Sam Ellis (Vox Atlas): the map is the home base; alternating between the map and footage from the ground helps viewers follow the story. "You want to get the concept from a bird's eye view." He kept "pushing more and more on what we could show on a map". — [Storybench, 1 Nov 2022](https://www.storybench.org/vox-atlas-producer-sam-ellis-on-his-map-animations/)
- **[secondary]** Maps are the one tool Harris uses regardless of subject. — [Study Breaks](https://studybreaks.com/college/johnny-harris-mapping-history)
- **[practitioner]** Fixed roles for recurring elements: maps for journeys, borders and routes; date cards for chronology; drawn cards for concepts. — [Umbrella Creators](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[practitioner]** Show what the narration names "one step removed" (the place, date, object or document rather than the unfilmed moment), and work down a priority list: event archive, place-and-era archive, dated documents, animated maps, era-matched objects, labelled recreation last. — [Umbrella Creators](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[practitioner]** A single still can be held around 15 s if the texture layer keeps moving. — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- **[vendor, unverified rule of thumb]** A retention guide claims a "freeze" feeling when the same frame holds for more than 3-4 seconds. This conflicts in spirit with the 15 s hold above; the resolution in the sources is that something inside the frame must keep changing. — [fluxnote.io](https://fluxnote.io/guides/faceless-channel-retention-strategies-2026) (snippet only)

### Inferences
- A workable structure for 45-70 s: one persistent "stage" (map table, timeline strip or hero object) that stays on screen or is returned to at least three times, with photos and diagrams arriving onto it as inserts. The Ellis pattern (overview, ground detail, back to overview) is the simplest version.
- "Change of state" on a persistent element (a route extending, a counter advancing, a specimen being annotated) satisfies the vendor's every-few-seconds change rule without a cut, which keeps the world coherent.
- The anchor should be chosen at script stage (Sendaydiego), so the shot contract should carry an `anchor` field and each shot should declare whether it is "on stage" or an insert.

### Gaps
- No data on the retention effect of persistent elements versus per-sentence cuts in Shorts.
- No source on Zack D. Films, Half as Interesting, Polymatter or TED-Ed short-form motif practice was retrieved.

## 5. Visual hierarchy and composition for vertical 9:16 with burned-in captions

### Takeaway
The only concrete, sourced numbers are platform-UI safe margins, and even those are editorial recommendations rather than official specifications: keep essentials out of roughly the top 15%, the bottom 25-35% and 10-15% at each side of a 1080x1920 frame. Rules about a single focal point are general design teaching that I could not tie to a short-form-specific source.

### Cited Findings
- **[vendor, explicitly "not official universal specifications"]** Conservative shared margins for 1080x1920: top about 15% (about 288 px), bottom 25-35% (480-672 px), left and right 10-15% each (108-162 px); the centre is the working area. Avoid the lowest quarter for essential text on TikTok. Captions start in the lower-middle area and are raised when they cover a face, hands or product. — [reap.video, Usama Abid, 7 Sep 2026](https://reap.video/blog/short-form-video-safe-zones)
- **[vendor]** Same source: the platforms publish safe-zone resources mainly for ads, not organic posts; Google's ad safe-zone document says device differences prevent a full guarantee; interfaces change (YouTube added a viewer-controlled Clear Screen option in June 2026, which creators should not assume is on); preview a private upload in each app. — [reap.video](https://reap.video/blog/short-form-video-safe-zones)
- **[consensus across tool docs]** The right-side engagement column and the bottom strip (account, caption, audio) are obstructed on all three platforms; exact heights differ by platform; lower thirds designed for 16:9 must be moved up. — [Tella docs](https://www.tella.com/docs/help/editing/social-safe-zones); [Flavio Copes tutorial](https://flaviocopes.com/apps/tutorials/tiktok-reels-shorts-safe-zones-text/); [Kapwing safe-zone tool](https://www.kapwing.com/video-editor/youtube-shorts/safe-zone)
- **[vendor]** Captions are on screen for nearly the whole video, so font, size, position and active-word highlight colour should be fixed across videos. — [Faceless Lab](https://facelesslab.video/blog/en/faceless-video-visual-style)
- **[practitioner]** Decide the one "essential image" at script stage. — [Storybench (Sendaydiego)](https://www.storybench.org/?p=21229)
- **[practitioner]** Text graphics and their backing plates animate with a few frames' offset between plate and text. — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)

### Inferences
- Derived working frame on 1080x1920: content-safe box roughly x 130-950, y 290-1340; a caption band at about y 1250-1440 (the reap.video-derived range); nothing essential below y 1440 or in the right 130 px column. With captions in that band, the focal image lives in the upper-middle of the frame (roughly y 300-1200).
- Because the caption band is always present, it should be designed as part of the set (for example a paper label or strip on the table) and never overlap the focal subject; diagram labels should not compete with the caption, so in-image text should be minimal while a caption line is on screen.
- One focal point per shot follows from "essential image" planning, but the short-form-specific rule is my inference.

### Gaps
- No official organic safe-zone pixel specification from YouTube, TikTok or Meta was found.
- No sourced rule on caption words per line, font size or contrast for Shorts, and no eye-tracking evidence on where viewers look in captioned vertical video.
- General gestalt/visual-hierarchy sources applied to vertical explainers were not located.

## 6. How many distinct visual treatments does a strong 60 s video use, and how are style changes motivated?

### Takeaway
No source gives a number. The documented practice is one art direction per video with a small closed set of element types, and changes of look tied to story structure (a new setting or chapter, or a switch between overview and detail).

### Cited Findings
- **[practitioner]** Vox: one style and one anchor per video, style chosen to suit the subject, different from video to video. — [Storybench (Sendaydiego)](https://www.storybench.org/?p=21229)
- **[practitioner]** McDonald's whole sequence set runs on three element classes (cut-out shapes, texture overlays, ink drawings) and two background tones; the tone switch is motivated by setting (state court versus Supreme Court). — [Thoughts on Threes](https://thoughtsonthrees.substack.com/p/directing-in-my-anti-style-part-1)
- **[practitioner]** Ellis: the change between map and ground footage is motivated by the switch between overview and what it looks like on the ground. — [Storybench (Ellis)](https://www.storybench.org/vox-atlas-producer-sam-ellis-on-his-map-animations/)
- **[practitioner]** Umbrella Creators' typology has five shot classes (archival photo, video b-roll, drawn card, map/diagram, date card), each with a single function. — [Umbrella Creators](https://umbrellacreators.com/blog/documentary-visuals-when-no-footage-exists)
- **[vendor]** Keep the style block fixed "unless the story intentionally moves to a new visual chapter" (snippet only). — [seeddance.io](https://www.seeddance.io/blog/faceless-youtube-videos-ai-generated-scenes)
- **[vendor]** One locked style per channel; change it deliberately and all at once, not video by video; variety channels still keep captions and voice fixed. — [Faceless Lab](https://facelesslab.video/blog/en/faceless-video-visual-style)
- **[policy]** The opposite constraint: YouTube penalises "minimal variation across videos" and content that "looks like it's made with a template", while allowing a shared intro/outro and series whose episodes each have their own concept. — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)
- **[practitioner]** Accent effects (edge aberration) "shouldn't be used constantly". — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)

### Inferences
- A defensible rule for a 45-70 s video: one world (one set, one texture stack, one palette, one type system) and at most three or four element classes (photo/print, engraving, diagram, map or timeline), each with one job; at most one tonal switch (light to dark or the reverse), placed on the script's turn. This is my synthesis; no source states a count.
- The vendor advice (lock one style per channel) and YouTube's policy (avoid template sameness) pull in opposite directions. The Vox model reconciles them: channel-level constants (captions, type, motion grammar, shared intro/outro) with per-video art direction (anchor motif, palette, set dressing drawn from the subject's own visual culture).
- A style change should be declared in the shot contract with a reason (new chapter, overview/detail, past/present); an unmotivated change is what reads as "randomly assembled files".

### Gaps
- No count of treatments per video from any practitioner or dataset; no shot-by-shot analysis of high-performing Shorts from the named channels was found or performed in this research.
- No data linking number of styles to retention.
