# Motion design and animation craft for code-built explainer shorts (Remotion/React, 1080x1920, 45-70 s)

Reading guide for the report writer:
- "Cited Findings" contain only what I read on the linked page (or, where marked "search snippet", what the search engine summarised from that page without me opening it; treat those as weaker).
- "Inferences" are my own translation of those findings into React/CSS/SVG recipes. They are not sourced and contain no measured numbers except arithmetic conversions (ms to frames at 30 fps).
- Source quality overall is mixed. Strong: Remotion docs, IBM Carbon, Nielsen Norman Group, Videomaker, PremiumBeat, No Film School. Weak (vendor/marketing or course-notes blogs): Cursa, Opus, Reap, Designer Daily, Storyblocks. I could NOT open School of Motion, Ben Marriott, ECAbrams, Jake In Motion, Motion Science, Ukramedia, Material Design 3 (page renders empty), IBM "classic principles" (empty), Envato Tuts+ (403), Adobe's parallax tutorial (404). YouTube tutorials (where most of this craft is actually taught) were not transcribed. This is the main limitation of these notes.

## 1. Animating still photos and engravings (2.5D parallax, purposeful camera, DOF, light, grain, masks)

### Takeaway
The documented professional method is: cut the still into 2-3+ depth layers, repair the hole behind the subject, then move layers at different rates with small, subtle motion for roughly three seconds per shot; depth of field, grain and soft shadows are added afterwards. Sources agree the prep (cutting/filling) is the expensive part and that subtlety is what separates it from a cheap effect.

### Cited Findings
- Layer structure used on a real production (Polar Classic): each PSD has Original (hidden), BG, and one FG layer per animated object; FG above BG; consistent layer naming so it imports cleanly — [Videomaker, "Tutorial: 2.5D Animation"](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Cutting: polygon lasso with 1 px feather and anti-aliasing; erase the object from the BG layer leaving a hole; fill the hole with clone stamp (from the same photo, another photo, a newly inserted object, or a separately shot background plate) — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Photoshop prep took 35-40% of total project hours on that production (one production's figure, not an industry statistic) — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Shot length: compositions were about three seconds each "since the Polar Classic animations mostly ran that length" (one production's practice) — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Motion rule: keep it subtle — small relative movements, soft shadows, gradual depth-of-field changes — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Simulated camera move without a 3D camera: keyframe X/Y position on FG and BG separately for parallax; animate scale equally on both for a zoom; mind each layer's anchor point. For many layers or complex moves, switch to real 3D layers and a camera — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Depth of field is done by animating blur keyframes on FG and BG layers; source photos should be sharp everywhere (large depth of field) because blur can be added later but not removed — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- High-resolution originals are needed to have "spare pixels" for moves — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Rotating a cut-out limb: put the anchor point at the joint (wrists for a putter swing) — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Avoid dissolves between 2.5D clips; sequence them with cuts and let music and sound effects tie them together — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- (Search snippet) Adobe's tutorial says parallax depends on keeping adequate distance between the 3D layers in z space, and recommends a two-view layout to see how camera moves affect the result. I could not open the page (404), so no z values — [Adobe, "Animate a picture"](https://www.adobe.com/learn/after-effects/web/animate-picture)
- (Search snippet) Documentary use: a filmmaker isolated a figure and gave the figure a simple scale move and the background a small position move — [No Film School, 2018](https://nofilmschool.com/2018/03/how-bring-photograph-life-premiere-pro)
- (Search snippet) Two-layer quick method: cut out subject, keyframe the two layers in opposite directions; fix the cut-out before keyframing; scale the background slightly above frame size so edges never show — [CapCut resource](https://www.capcut.com/resource/choose-a-photo-parallax-workflow-quick-effect-or-depth-control)
- (Search snippet) 2.5D is described as an extension of multiplane animation: flat layers on separate planes under a camera — [Contently](https://contently.com/?p=530504073)
- Period/archival look for WWII map footage: desaturate, add an adjustment layer with vignette and subtle colour/contrast change, apply Posterize Time at 10 fps to that adjustment layer, overlay 16 mm film grain in Overlay blend mode at 35% opacity — [No Film School, "Vox-style map animations"](https://nofilmschool.com/how-create-vox-style-map-animations-after-effects)
- Lens imperfection recipe (PremiumBeat's Vox replication): slight RGB channel split (chromatic aberration) plus Gaussian Blur 3.5, restricted to the frame edges by subtracting a central circular mask with feather radius 50; author says it is "not for constant use" — [PremiumBeat, "Replicating Vox motion graphics"](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- Stuttered/handmade feel: build the graphics comp at 12 fps and place it in a 24 fps edit — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- Mixed-media practitioners lower frame rate from 24 fps to 12 or 8 fps (some use 10 fps); "your choice of frame rate depends on the look you want" (individual creators' preference) — [Storyblocks blog](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- Hand-stepped reveal mask (Vox lower third): mask a rough-edged textured PNG and expand the mask unevenly frame by frame, skipping a few frames here and there; repeat for the text with an offset so it appears later — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- Living background texture: five or six paper textures cycling so two or three appear each second; with one texture, flip/rotate it for variation — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)

### Inferences (my implementation translation, not sourced)
- Remotion parallax recipe: put each cut-out PNG in an absolutely positioned `<Img>`; assign each a depth factor `d` (e.g. BG smallest, FG largest); drive one "camera" value per shot with `interpolate(frame, [0, dur], [a, b], {easing, extrapolateRight: 'clamp'})` and apply `translate(cam.x * d, cam.y * d) scale(1 + cam.z * d)`. This is the code equivalent of Videomaker's "X/Y on FG and BG separately, scale on both". Oversize BG beyond the frame (CapCut snippet) so edges never appear.
- Alternative using real perspective: wrap layers in a div with CSS `perspective` and give layers `translateZ()`; then a single container translate/rotate produces parallax automatically (equivalent to the After Effects 3D camera path the sources recommend for complex shots). Needs compensating scale per layer so layers at different z still fill the frame.
- "Directed vs cheap" as a rule the sources imply: every move has a start framing and an end framing chosen for a reason (reveal, push to detail, pull to context), amplitude is small, and shots are joined by cuts, not dissolves. A uniform slow zoom on every image has none of these. The explicit statement "uniform Ken Burns looks cheap" was NOT found in a citable source; it is my reading.
- Depth of field in CSS: `filter: blur()` on BG and/or FG layers, interpolated over the shot ("gradual", per Videomaker). Rack focus = cross-interpolating blur between two layers.
- 12 fps stepped look in a 30 fps Remotion comp: quantise the frame used for a layer, `const f = Math.floor(frame / 2.5) * 2.5` (or simply `/3*3` for 10 fps, matching the 10 fps Posterize Time in the No Film School recipe). Apply to texture jitter and hand-made elements, not to camera moves or captions.
- Grain/dust: a looping grain video or an SVG `feTurbulence` layer with `mix-blend-mode: overlay` at about the 35% opacity cited; change the noise seed on stepped frames.
- Edge-only aberration/blur: a full-frame overlay with `backdrop-filter: blur()` masked by a radial-gradient `mask-image` (transparent centre, opaque edges) reproduces the PremiumBeat recipe.
- Light sweep: a wide soft linear-gradient div in `mix-blend-mode: screen/soft-light`, masked to the photo's alpha, translated across once. No source gave values.

### Gaps
- No citable numeric values for z-spacing, camera travel (px or %), or zoom range per shot were found; tutorials that give them are mostly YouTube videos I could not transcribe.
- No source found for "light sweep" or "photo placed on a table" physics specifics (drop, slight rotation settle, shadow growth) beyond the paper-lift note in section 2.
- No citable professional statement that uniform Ken Burns on every image reads as cheap (widely held, but unsourced here).

## 2. Scene-building: persistent set, collage scenes (Vox, Johnny Harris, Fern, Neo)

### Takeaway
The collage look is defined in sources by tactile cues (visible cut edges, paper texture multiplied over the image, drop shadows that make pieces look glued or lifted, off-white paper, halftone, lowered frame rate) rather than by any specific layout. I found almost nothing citable on a persistent "desk/corkboard" set or on Fern/Neo workflows; that part of the question is largely a gap.

### Cited Findings
- Digital paper cut-outs should show visible edges and subtle textures resembling cut paper or cardboard; shadows suggest depth and make elements look glued together — [Storyblocks blog](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- Texture sources: scanned paper, film grain, fabric, paint strokes, noise; one studio (Frahan Butt, Studio BXK) prints work, cuts it by hand with an X-Acto knife, scans it back, reassembles in Photoshop, animates in After Effects — [Storyblocks blog](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- "Embrace imperfection rather than chasing perfect cuts"; use collage for storytelling, not just quick visuals (practitioner opinion) — [Storyblocks blog](https://www.storyblocks.com/resources/blog/collage-and-mixed-media-animation-in-video)
- (Search snippet) Paper-lift effect: add a drop shadow for depth and animate Scale and Drop Shadow Distance in sync; keep it rough to preserve the handcrafted style. Page returned 403, so no values — [Envato Tuts+, "Collage animation in After Effects"](https://photography.tutsplus.com/articles/collage-animation-in-after-effects--cms-93666)
- (Search snippet) Paper texture: photograph a crumpled sheet, set the layer to Multiply and lower opacity; the "tells" of the Vox newspaper look are halftone dot texture instead of flat black, off-white (not pure white) paper, and a slow camera move instead of a fast zoom — [AutoAE blog](https://autoae.online/blog/how-to-make-newspaper-animation-effect) (vendor blog, low authority)
- Vox-look ingredients listed by PremiumBeat: 12 fps stuttered graphics, camera-push "tracking" transitions, step-revealed textured lower thirds, cycling paper-texture backgrounds, subtle edge lens artefacts — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- Johnny Harris's maps are made mainly in After Effects; older workflow used layered Illustrator country outlines, newer one uses the GEOlayers plugin (search snippets summarising his "How I Make My Maps" video and aescripts interviews; not opened) — [Rosetta transcript summary](https://rosetta.to/u/johnnyharris/how-i-make-my-maps), [aescripts](https://aescripts.com/learn/how-johnny-harris-makes-maps)
- Kurzgesagt: narration is recorded first and sets animation timing; visual metaphors and transitions between ideas are planned at the sketch stage; a video takes roughly 1,200 hours (search snippets) — [Kurzgesagt, "Our video process"](https://kurzgesagt.org/youtube/), [Kottke](https://kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours)
- Consistency rule for explainers: one colour palette, one typeface set, one animation style, a limited recurring icon set, and the same transition types throughout, defined in a style guide — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110) (blog; note it cites some unsourced statistics elsewhere)

### Inferences (not sourced)
- Paper-lift in CSS: animate `transform: scale(1 → ~1.0x)` together with `box-shadow`/`filter: drop-shadow()` offset and blur (shadow gets larger, softer and lighter as the object "rises"), then reverse on landing. One global light direction constant (e.g. shadow always falls down-right) should feed every object's shadow so lighting stays consistent across the set.
- A persistent set can be implemented as one large "table" canvas (bigger than 1080x1920) that all shots share; the camera (a transform on the canvas container) travels between objects instead of cutting to new backgrounds. Objects enter by being placed (lift state → drop), stay as context, and leave by being slid off or covered. This is my design proposal consistent with the tactile cues above; I found no source documenting it as a named practice.
- Paper texture: a full-frame texture image with `mix-blend-mode: multiply` at reduced opacity over the collage (matches the cited Multiply recipe); swap between 2-3 flipped/rotated variants on stepped frames for the "living paper" effect from PremiumBeat.
- Off-white background and non-pure-black ink are cheap, high-value defaults drawn from the cited "tells".

### Gaps
- No citable source found on Fern or Neo production methods, or on how Vox/Harris teams structure a persistent set (enter/stay/leave rules, lighting consistency). Searches returned only third-party imitations and AI-tool landing pages.
- No citable shadow parameter values (offset, blur, opacity) for cut-outs.

## 3. Transitions that carry meaning

### Takeaway
The only transition documented in detail is the Vox-style camera-push "tracking" transition (camera moves through the cut with peak speed on the edit point plus a short blur). Sources otherwise agree on restraint: avoid dissolves, use one consistent transition vocabulary, and in Remotion remember that transitions overlap scenes and shorten the timeline.

### Cited Findings
- Vox tracking transition: both shots as 3D layers, camera keyframed from several frames before the edit to several frames after, moving forward or backward; ease the keyframes and shape the speed graph so the midpoint (peak velocity) sits on the edit point; add a blur that ramps up just before the edit, peaks at the edit and falls a few frames later; keep the blur shorter than the camera move — [PremiumBeat](https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/)
- Avoid dissolves between animated-photo shots; use cuts carried by music and sound effects — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Keep the same transition types throughout a video (style-guide level decision) — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Map reveal in Johnny Harris style: an Adobe forum user's guess is a shape animation revealing the map, scaled to mimic a zoom-out (community guess, not his own account; search snippet) — [Adobe Community thread](https://community.adobe.com/t5/after-effects-discussions/how-does-johnny-harris-do-this-mask-reveal-animation-in-after-effects/td-p/15191636)
- Remotion `<TransitionSeries>`: a transition makes both adjacent scenes play at once, so total duration is shortened by the transition length (40 + 60 with a 30-frame transition = 70 frames). Named presentations on that page: `fade()`, `wipe()`, `slide()` (slide is the default). Timings shown: `springTiming({config: {damping: 200}})`, `linearTiming({durationInFrames: 30})`. A transition cannot be longer than either neighbour; two transitions cannot be adjacent — [Remotion docs, TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- Remotion overlays (v4.0.415+) render on top of a cut point (centred on it by default) without shortening the timeline, e.g. a light leak; children get no progress value and must animate themselves — [Remotion docs, TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- For spring-timed transitions Remotion recommends `durationRestThreshold: 0.001`; the default 0.005 ends at 99.5% progress and "can cause a noticeable cutoff" — [Remotion docs, springTiming](https://www.remotion.dev/docs/transitions/timings/springtiming)
- Easing an element that leaves the view: use an accelerating exit curve; an element that stays visible start-to-finish uses a standard (ease-in-out-like) curve — [IBM Carbon motion](https://carbondesignsystem.com/elements/motion/overview/)

### Inferences (not sourced)
- Because narration timing is fixed, the overlap behaviour of `TransitionSeries` matters: either add the transition length to scene durations or use overlays/internal camera moves so audio sync is not shifted.
- Code version of the tracking transition: outgoing scene scales up (or translates) with ease-in, incoming scene continues the same direction with ease-out, so velocity is continuous and maximal at the cut; add `filter: blur()` peaking at the cut over fewer frames than the move.
- Direction as meaning (time forward = consistent axis, geography = compass-true pushes) and match cuts on shape (circle of a lens → circle of a planet; hold position/size constant across the cut) are standard film/motion grammar, but I found no citable page stating them; treat as my recommendation.
- Likely "amateur" markers, by contrast with the cited advice: dissolves everywhere, a different preset transition at each cut, blur longer than the move, transitions that change story direction arbitrarily.

### Gaps
- No citable source on match cuts, object-to-object morphs, zoom-through, or whip pans in explainer context, nor an authoritative list of "amateur" transitions.
- Remotion's full presentation list (flip, clockWipe, iris, etc.) was not confirmed from the page I could read.

## 4. Animation principles for motion graphics: easing, overshoot, timing, spring values

### Takeaway
Hard numbers that I could verify come from UI motion systems (IBM Carbon, NN/g) and Remotion's defaults, not from motion-design educators: enter with deceleration, exit with acceleration, scale duration with distance/size, and keep entrances slightly longer than exits. UI durations (100-500 ms) are a floor for functional moves; frame counts used by broadcast motion designers were not found in a citable source.

### Cited Findings
- Most UI animations should last 100-500 ms depending on complexity and distance; simple feedback about 100 ms; substantial changes 200-300 ms; 400 ms only for big movements across large screens; 500 ms+ "start to feel like a real drag"; a 250 vs 300 ms difference is perceptible — [Nielsen Norman Group, "Animation duration"](https://www.nngroup.com/articles/animation-duration/)
- Entering animations should run slightly longer than exits (e.g. 300 ms in, 200-250 ms out) — [NN/g](https://www.nngroup.com/articles/animation-duration/)
- Linear motion looks unnatural; ease-out for entering elements (most common choice, lets the eye settle), ease-in for leaving elements (sometimes replaced with ease-in-out because ease-in can feel sluggish) — [NN/g](https://www.nngroup.com/articles/animation-duration/)
- IBM Carbon duration tokens: 70, 110, 150, 240, 400, 700 ms; duration should scale with distance travelled or amount of scaling — [IBM Carbon motion](https://carbondesignsystem.com/elements/motion/overview/)
- IBM Carbon easing curves. Productive: standard `cubic-bezier(0.2, 0, 0.38, 0.9)`, entrance `cubic-bezier(0, 0, 0.38, 0.9)`, exit `cubic-bezier(0.2, 0, 1, 0.9)`. Expressive: standard `cubic-bezier(0.4, 0.14, 0.3, 1)`, entrance `cubic-bezier(0, 0, 0.3, 1)`, exit `cubic-bezier(0.4, 0.14, 1, 1)`. Expressive is for occasional significant moments; productive is subtle and efficient — [IBM Carbon motion](https://carbondesignsystem.com/elements/motion/overview/)
- Match animation to density: sparse compositions can carry expansive motion; dense ones need smaller, subtler movement (attributed by the blog to IBM guidance) — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Remotion `spring()` defaults: mass 1, damping 10, stiffness 100, overshootClamping false; "To disable the default bounce, increase the damping parameter"; lower mass = faster; `durationInFrames` stretches the curve to an exact length; `delay` offsets the start — [Remotion docs, spring](https://www.remotion.dev/docs/spring)
- Remotion's own transition example uses `damping: 200` (a non-bouncy spring) — [Remotion docs, TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- Remotion `Easing`: `bezier(x1,y1,x2,y2)` (same as CSS), `back(s)` (anticipation: moves slightly backward first), `elastic(bounciness)` (default 1 = one slight overshoot; 0 = none), `bounce`, `poly(n)`, `sin`, `circle`, `exp`, modifiers `in/out/inOut`; `Easing.spring()` exists from 4.0.476 — [Remotion docs, Easing](https://www.remotion.dev/docs/easing)
- Overshoot defined as moving slightly past the final position before settling; springs give an overshoot-and-settle that bezier curves cannot (search snippet, UI wiki) — [userinterface-wiki, 12 principles](https://mintlify.com/raphaelsalaja/userinterface-wiki/animation/12-principles-of-animation)
- Caption/label micro-motion values from a course text: pop-in scale 95% → 100%; emphasis pop to 105% and back; subtle pop lasts 6-10 frames at 30 fps (one author's recommendation) — [Cursa, "Caption systems and kinetic text"](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Typical 2.5D photo shot about 3 s; explainer scenes 3-5 s (two separate sources' rules of thumb) — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation), [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)

### Inferences (arithmetic and synthesis, not sourced)
- Conversions at 30 fps (1 frame = 33.3 ms): 100 ms = 3 f; 150 ms ≈ 4-5 f; 200-300 ms = 6-9 f; 400 ms = 12 f; 500 ms = 15 f; 700 ms = 21 f. Enter 300 ms / exit 200-250 ms = 9 f in / 6-8 f out.
- These are interactive-UI figures; in narrated video, element entrances can sit at the upper end (roughly 9-15 f) and camera moves run the whole shot. That upward adjustment is my judgment, not a cited number.
- Mapping principles to code: easing = `Easing.bezier` with Carbon curves (entrance curve for things arriving, exit curve for things leaving); anticipation = `Easing.back` or a short counter-move keyframe; overshoot/follow-through = `spring()` with default-ish damping for "paper/physical" objects and `damping: 200` for camera, text and diagrams; secondary action = delayed children via `delay`; staging = only one element in fast motion at a time; timing = duration proportional to distance (Carbon).
- A project-level motion token table (durations in frames, 3-4 named easings, 2 spring configs) enforces the "one animation style" rule from section 2.

### Gaps
- Material Design 3 easing/duration tokens: page could not be read (client-rendered); not reported to avoid quoting from memory.
- IBM "classic principles" page (their adaptation of Disney's 12 principles) returned empty.
- No School of Motion / Ben Marriott / Jake In Motion / ECAbrams material could be retrieved, so there are no cited practitioner frame counts, overshoot percentages, stagger offsets or "hold" lengths. The LottieFiles motion-design skill mentions a "1/3 Rule" and stagger patterns but the detail was not accessible ([skills.sh listing](https://skills.sh/LottieFiles/motion-design-skill/motion-design)).

## 5. Kinetic typography and captions (hierarchy, emphasis, sizes, safe areas)

### Takeaway
Guidance converges on a maximum of three text levels, 1-3 emphasised words per beat, two lines maximum, one family in two weights, and one consistent contrast method; safe-area numbers for vertical platforms conflict between sources and none are official for organic posts, so a conservative centre box plus in-app preview is the only defensible rule.

### Cited Findings
- Hierarchy, three levels max: A primary (main spoken line, largest, highest contrast); B emphasis (bold and/or colour on 1-3 words); C support (smaller, lower weight; labels, step numbers) — [Cursa, "Caption systems and kinetic text"](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Two-line maximum as default; one font family, two weights, no ultra-thin weights; choose one separation method (thin-to-medium outline, subtle non-blurry shadow, or semi-opaque box) — [Cursa](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Timing: minimum on-screen time 0.8-1.2 s for short phrases; keep most captions under about 12-15 characters per second; add 0.2-0.5 s hold for numbers; start a caption a few frames before the word is spoken, especially names and numbers — [Cursa](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Animation vocabulary: pop-in 95% → 100%; emphasis pop 105%; slide-in from the side reserved for contrasts ("A vs B"); underline sweep/highlight wipe for emphasis words only; word-by-word reveal for short lines of 3-7 words — [Cursa](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Coverage modes: full, selective, or hybrid (full for the first 1-2 lines of a segment, then selective); checks: mute test and squint test — [Cursa](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Placement rule: keep captions off faces, hands and the object of focus; if the action is in the lower third move captions to the upper third — [Cursa](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Animate text in natural reading order (left to right, top to bottom); keep it on long enough to read; never stretch letterforms; simple fades, typewriter and slide-ins are safer than complex text animation — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Vendor figures: max 42 characters per line; each caption 1-6 s; 2-frame gap between captions; 0.3 s fade-in; contrast minimum 4.5:1 (WCAG AA), 7:1 preferred; keep text in the middle 80% of width and at least 60 px from edges; font size given only as "18-24 pt" without a px mapping for 1080x1920 (the page is internally inconsistent on some statistics; low reliability) — [Opus, "Video caption design & placement"](https://www.opus.pro/blog/video-caption-design-placement)
- Safe zones: Meta, Google and TikTok publish safe-zone resources mainly for ads; no official universal spec for organic posts. Conservative working margins: about 15% top (≈288 px), 10-15% each side (≈108-162 px), 25-35% bottom (≈480-672 px) on 1080x1920; preview a draft/private upload in each app; test the longest two-line caption — [Reap, "Short-form video safe zones"](https://reap.video/blog/short-form-video-safe-zones)
- Conflicting pixel figures from other tools (search snippets, exact page per number not verified): TikTok 108 top / 320 bottom / 120 right versus 220 top / 480 bottom / 60 left / 140 right; Reels/Shorts bottom cited from ~300 px up to ~670 px; Shorts right rail ~192 px; a common "universal" compromise is a centred 900x1400 box — candidates: [Socialync](https://www.socialync.io/tools/safe-zones), [AdaptlyPost](https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide), [Kapwing](https://www.kapwing.com/video-editor/tiktok/safe-zone)
- Captions transcribe speech; kinetic typography shapes attention; sources recommend combining both (search snippet) — [CapCut](https://www.capcut.com/features/how-to-make-kinetic-typography-capcut-workflow)
- One vendor claims a "sweet spot" about 60% from the top and that bottom-third placement performs worse on short-form (single vendor claim, unverified; contradicts Opus's bottom-25% rule) — search snippet, likely [dev.to post](https://dev.to/clamper_ai/how-ai-caption-styles-affect-watch-time-and-engagement-409i); contradicted by [Opus](https://www.opus.pro/blog/video-caption-design-placement)

### Inferences (not sourced)
- For this format: narration captions = level A in a fixed band inside the safe box (lower-middle, above the bottom ~25-35%); on-screen labels attached to objects = level C; a big number/date/name card = the moment where on-screen text replaces the caption (hide the caption line for that beat so two texts never compete). "When should on-screen text replace captions" had no direct source; this follows from the three-level and one-idea rules.
- 12-15 characters/second at 30 fps means a 30-character caption needs roughly 60-75 frames on screen.
- Safe box as a single constant in code (e.g. the 900x1400 centred box, or Reap's percentage margins) with a debug overlay toggle in Remotion Studio.

### Gaps
- No authoritative minimum font size in px for 1080x1920 was found. Sizes in "pt" from vendor blogs are not convertible reliably.
- No independent data on words-per-line or on caption position versus retention; all figures are vendor claims.

## 6. Data and explanation graphics (step-by-step diagrams, counters, timelines, maps with routes)

### Takeaway
Cited guidance is structural: one idea per scene, show the visual with or slightly before the narration names it, reveal in the order you want people to think, and choose the form by content type (process → diagram, comparison → two columns, number → big number). Map technique sources cover camera-tracked labels and mask reveals; I found no citable material on code-driven persistent diagrams specifically.

### Cited Findings
- One idea per scene with simple visuals; cramming multiple ideas into a scene is a listed common mistake; motion added "everywhere because it's easy" rather than where it supports the message is another — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Roles of motion in explanation: data representation, interpolation between data points, storytelling device for guidance/emphasis, aesthetic "captivator" — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Pacing: script about 150 words per minute; 3-5 s per scene; storyboard voiceover, element motion and sound cues per scene before animating — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- (Search snippets) Form follows content: "a process gets a diagram, a comparison gets two columns, a number gets a big number"; "show it before you say it"; whiteboard logic: draw in one spot at a time, in the order you want viewers thinking — [Scrimba](https://scrimba.com/articles/how-to-make-an-explainer-video-2026/), [CapCut](https://www.capcut.com/create/ai-video-generator/explain-one-idea-visuals) (attribution of each quote to a specific page not verified)
- (Search snippet, conflicting) Another source says there is no evidence-based universal seconds-per-scene figure — [CapCut pacing article](https://www.capcut.com/create/ai-video-generation-explainer-content-pacing-metaphors)
- Numbers need extra hold time: +0.2-0.5 s — [Cursa captions](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Maps (Vox-style): storyboard the move first (example: start close on Paris, slowly pull out to wider context); labels are text layers attached to tracked points so they stay pinned as the camera moves; flags revealed with an animated mask; event graphics timed to trigger as the map passes — [No Film School, Vox-style maps](https://nofilmschool.com/how-create-vox-style-map-animations-after-effects)
- Kurzgesagt plans visual metaphors and transitions at the sketch stage, with narration recorded first to set timing (search snippet) — [Kurzgesagt process](https://kurzgesagt.org/youtube/)
- Remotion primitives: `interpolate` over frame ranges with per-segment easing arrays and clamped extrapolation; `spring` with `delay` for sequenced builds (search snippet plus docs) — [Remotion docs, animating properties](https://www.remotion.dev/docs/animating-properties), [Remotion docs, spring](https://www.remotion.dev/docs/spring)

### Inferences (not sourced)
- Persistent diagram as a state machine: one SVG component with props `step` and `progress`, where narration word timestamps define the frame at which each step starts; each step only adds/changes one element (draws a line, highlights a node, dims the rest). The diagram never unmounts between steps; the camera may push to the active part. This applies "one idea", "order you want them thinking" and "show slightly before you say" to code.
- Line/route drawing in SVG: `stroke-dasharray = pathLength`, `stroke-dashoffset` interpolated from pathLength to 0 (the web equivalent of After Effects Trim Paths); a marker follows via `getPointAtLength`. Not found in a cited source; standard SVG technique.
- Counters: interpolate the value with ease-out, render with tabular figures (`font-variant-numeric: tabular-nums`) to avoid jitter, then hold (per the cited +0.2-0.5 s rule).
- Timelines: move the timeline under a fixed playhead (consistent direction = time), reuse the same axis all video.
- Focus by subtraction: dim non-active parts (opacity/desaturate) instead of adding arrows and glows; follows the cited density rule.

### Gaps
- No citable write-up by someone building explainer diagrams in Remotion/code; no sourced values for line-draw speed, counter duration, or route animation.
- Johnny Harris/Vox route-line specifics (stroke styles, dashed routes, highlight fills) not covered by the pages I could read.

## 7. Sound design tied to motion

### Takeaway
Rules found are consistent across sources: reserve SFX for state changes, match the sound to the motion's speed/direction/stop, put the sound's strongest transient on the key visual frame with whooshes leading slightly, and keep narration on top. Exact frame offsets and dB levels were not given by any source.

### Cited Findings
- "Reserve SFX for moments that change state" (transitions, reveals, impacts, key emphasis); when several elements move together one shared accent is enough; if a sound can be removed and the piece still works, remove it — [Cursa, "Audio and final rhythm"](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- Sync: "whoosh starts slightly before the transition; impact lands exactly on the new state"; place the key visual event on the strongest transient of the sound; if sync feels late move the visual earlier by a few frames — [Cursa](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- Minimal kit: 1 transition whoosh, 1 impact hit, 1 accent tick, optional 1 riser; exercise budget of 3-5 accent SFX total (course exercise for a short piece, not an industry standard) — [Cursa](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- Rhythm: major transitions on bars, smaller accents on beats; leave some beats without motion so accents stand out; one main music track per piece — [Cursa](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- Mix priority: voiceover loudest, SFX brief accents, music supportive and ducked under narration, raised slightly in pauses; check at low volume — [Cursa](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- (Search snippet) A whoosh should track the movement's speed, direction and stopping point rather than being a generic sweep on every cut; compare the edit with and without it when motion already reads — [Sonilo whoosh guide](https://sonilo.com/ai-music/whoosh-sound-effect-guide) (vendor)
- Cuts between animated stills should be tied together by music and sound effects rather than dissolves — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Storyboard should list sound cues per scene alongside voiceover and motion — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)

### Inferences (not sourced)
- In code, each motion event should emit a cue `{frame, type}`; SFX `<Audio>` start frame = eventFrame minus the sample's time-to-transient, so the transient lands on the visual hit automatically. Whoosh length should be tied to the move's duration.
- Material-true sounds for this visual world (paper slide, stamp, pencil tick) fit the tactile collage cues of section 2; a small fixed palette mirrors the "1 whoosh / 1 hit / 1 tick" kit.

### Gaps
- No sourced frame offsets for whoosh lead, no dB/LUFS targets for SFX versus narration, and no School of Motion/Sono Sanctus content could be retrieved ([page listed but not readable](https://www.schoolofmotion.com/tutorials/making-giants-sound-design)).

## 8. Review checklists professionals use

### Takeaway
I found no published professional checklist from a named studio; what exists are scattered rules (consistency, one idea per scene, sequence-before-polish feedback, mute and squint tests). The checklist below is assembled from cited rules across this document.

### Cited Findings
- Give feedback on sequence first; easing and polish notes are premature while the sequence is wrong (search snippet of an Editframe motion-design skill; page 404 when opened) — [Editframe motion design process](https://editframe.com/skills/motion-design/4-process)
- Consistency: one palette, one type set, one animation style, one transition vocabulary, limited recurring icon set — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- One idea per scene; no motion that does not support the message; readability never sacrificed for effect; music/SFX must not drown narration; do not animate before the core message is settled — [Designer Daily](https://www.designer-daily.com/motion-graphics-that-actually-communicate-lessons-from-explainer-videos-213110)
- Mute test (message followable without audio) and squint test (key words stand out at small size) — [Cursa captions](https://cursa.app/en/page/caption-systems-and-kinetic-text-for-clarity)
- Low-volume mix check; "if you can remove a sound and the piece still works, remove it" — [Cursa audio](https://cursa.app/en/page/audio-and-final-rhythm-using-sound-to-support-motion)
- Enter decelerating, exit accelerating; nothing linear; duration scales with distance — [NN/g](https://www.nngroup.com/articles/animation-duration/), [IBM Carbon](https://carbondesignsystem.com/elements/motion/overview/)
- Subtle motion, soft shadows, no dissolves for animated stills — [Videomaker](https://www.videomaker.com/article/f2/13742-tutorial-25d-animation)
- Preview in each destination app for UI overlap; test the longest two-line caption — [Reap](https://reap.video/blog/short-form-video-safe-zones)
- Remotion can render single frames for inspection: `npx remotion still [composition-id] --scale=0.25 --frame=30` (search snippet of Remotion guidance) — [Remotion docs](https://www.remotion.dev/docs/animating-properties)

### Inferences: assembled review checklist (my synthesis of the cited rules)
1. Sequence pass (before any polish): does each shot carry exactly one idea, and does the visual arrive with or just before the narration names it?
2. Camera: does every move have a reason (reveal / push to detail / pull to context) and a deliberate end framing? Is any image just drifting?
3. Staging: is only one thing in fast motion at a time? Is motion amplitude smaller where the frame is dense?
4. Consistency: one easing/spring token set, one transition vocabulary, one light direction for all shadows, one palette, one type family in two weights.
5. Easing: no linear moves; entrances decelerate, exits accelerate; entrances slightly longer than exits; durations scale with distance.
6. Text: max three levels; 1-3 emphasised words per beat; two lines max; on-screen long enough (12-15 chars/s; extra hold for numbers); captions never cover the subject; all text inside the safe box.
7. Transitions: none are dissolves by default; direction matches story direction; transition overlap has not shifted audio sync.
8. Texture: grain/paper/stepped frame rate applied consistently and not to captions.
9. Sound: SFX only on state changes; transient on the hit frame; narration always on top; removable sounds removed.
10. Tests: mute test, squint test (or quarter-scale still), low-volume test, in-app preview on a phone.

### Gaps
- No verifiable published checklist from Vox, Kurzgesagt, School of Motion or a broadcast studio was found; the list above is a synthesis, not an industry artifact.
- "Rhythm" criteria (shot-length variation, holds) had no citable quantitative guidance.
