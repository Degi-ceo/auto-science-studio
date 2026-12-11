# What separates "a rigged cutout puppet that moves" from animation that feels alive

Scope: one recurring cartoon host, full-body, centre frame, static painted background, single 6.7 s shot, voice only, Remotion (React/SVG), 1080x1920 at 30 fps. Researched 2026-12-11.

**Evidence tags used on every claim**

- **[P]** read on the fetched page (or in the PDF text extracted locally).
- **[S]** seen only in a search-result snippet; the page itself was not read. Treat as a lead, not a fact.
- **[C]** general craft knowledge from my training (Williams, Thomas & Johnston, studio practice). No page was checked in this session. All pixel, degree and frame values in "Implementation hint" lines are my own starting values to tune by eye, not sourced numbers.

**Sources that refused automated fetch (not bypassed):** animationmentor.com blog (403), helpx.adobe.com Character Animator behaviours (403), studio.blender.org (403), animatorisland.com (bot-check page). YouTube watch pages were not attempted. Their content appears below only as [S].

**Headline diagnosis.** The rig already has the "motor" layers (blink, visemes, breathing, anticipation, settle). What the sources point to as missing is mostly not more motion on the same parts: it is (1) acting structure, meaning distinct asymmetric poses changed on thought beats with the hips starting the move; (2) a lower body that carries weight; (3) staging, meaning a full-body figure in one locked 6.7 s frame is the most expensive and least forgiving framing there is; (4) compositing that ties him to the painting; (5) sound for the movements.

---

## 1. Acting and performance

### Takeaway
A pose should change when the thought changes, the face should change before the body, and the move should start at the hips and spread outwards; a rig that moves all parts together on every word reads as a puppet however good its easing is. Gestures may arrive early but must never land late: delayed strokes measurably hurt comprehension, early ones do not.

### Cited Findings
- [P] "Rarely will every limb involved in a motion start and stop at the same time." A normal succession starts at the base of the torso and spreads to the extremities; a reverse succession starts at the extremities. — [Neff, "Lessons from the Arts", UC Davis](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Thomas & Johnston, quoted in Neff: "almost all actions start with the hips; and, ordinarily, there is a drop -- as if gravity were being used to get things going", then a turn, tilt or wind-up, then a whiplash follow-through. "Any person starting to move from a still, standing position ... always began the move with the hips." — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Lasseter (1987) recommends avoiding perfect symmetry (twinning), "particularly true with regards to how the pose reads in the 2D image". Grotowski: "if something is symmetric it is not organic!" Asymmetric poses generate tension through opposition; symmetric poses give balance. — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Delsarte: the torso is the main instrument of emotional expression. Expansion reads as excitement and will, contraction as timidity or effort. Raised shoulders strengthen any action. Elbows away from the body read as assertion, elbows in as humility. Stiff arms and legs give the body a "wooden" quality (Stanislavski). — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Recoil: first a movement opposite to the intended one; it "creates a negative space into which the motion can travel". — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Extent: near (close to body), mid, far (full reach, for dramatic extremes). Thought and concentration contract a gesture; excitement expands it. — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] A paused motion keeps its intensity and intention; a stopped one loses them. Phrases are often preceded and followed by momentary pauses. Gaze behaviour "can contribute significantly to making a character appear as though he is thinking". — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Gesture strokes "tend to start before or simultaneously with semantically associated words". McNeill (1992): the stroke "precedes or ends at, but does not follow" the peak syllable. — [Nirme et al. 2024, Frontiers in Psychology](https://frontiersin.org/articles/10.3389/fpsyg.2024.1345906/full)
- [P] Motion-capture experiment, same paper. Verbatim recall: synchronised gesture 0.551, gesture advanced 500 ms 0.539 (no significant difference), gesture delayed 500 ms 0.460, no gesture 0.443. Delayed was about as bad as none, with "a sharp decline after 400 ms". Mean stroke duration 0.38 s (SD 0.14). — [Nirme et al. 2024](https://frontiersin.org/articles/10.3389/fpsyg.2024.1345906/full)
- [P] Prior work as cited there: automatic gesture-speech integration only within about ±200 ms (Obermeier & Gunter 2015); beat strokes starting 520 ms before the word were judged most natural (Dimitrova et al. 2016); viewers tolerated offsets up to 600 ms either way in 60% of trials (Kirchhof 2014). — [Nirme et al. 2024](https://frontiersin.org/articles/10.3389/fpsyg.2024.1345906/full)
- [S] Loehr (2012): pitch accents were on average only 17 ms away from the nearest gesture apex in conversation. — [search result for the PMC motion-capture study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11002957/)
- [P] Take timing at 24 fps: anticipation 4 frames (about 90% ease-in), accent 7 frames arriving linear, settle 7 frames (about 70% ease-in). Snappier variant: anticipation 6 frames, then a 1-frame pop to the accent. Head turn: dip the head and close the eyes as anticipation, pop slightly past the pose, settle. — [School of Motion, "How to Animate Character Takes"](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- [P] Rig vocabulary: a five-pose turnaround; "most TV animation" uses front to three-quarter-front angles, and profile and back views can be drawn separately when needed. Hands are named by rotation (000/090/180/270). On other shows "there have been over a hundred swaps for the hands". — [Toon Boom, "Deconstructing the Punk rig with Matt Watts"](https://www.toonboom.com/?p=11879)
- [S] One readable pose change per beat, a beat being a change in the character's thought or intention. — [Cursa, acting beats](https://cursa.app/en/page/character-animation-starter-kit-basic-acting-beats-with-clear-poses-and-transitions)
- [S] If a body pose change happens at the same time as a facial change, the audience tends to miss the facial cue that signals the thought. — [Animation Mentor blog](https://www.animationmentor.com/?p=4866)
- [S] A head turn can take 2–4 frames for a fast character (Hammy) and 10–12 for a heavy, worried one (Verne); avoid the stock double blink as closing punctuation. — [Animation Mentor blog](https://animationmentor.com/?p=3848)

### Layers (what, why, cheap method, code hint)

**1.1 Pose-per-thought, not motion-per-word.** [C]
- What: 2–4 authored "storytelling poses" for a 6.7 s line, each held, with a fast transition between them.
- Why: continuous small motion on every syllable is the signature of an auto-driven puppet. Limited animation is alive because it commits to a pose and holds it.
- Cheap: a pose library of whole-body presets (explain, point, think, shrug, emphasise, open-palm offer). Shows reuse them constantly.
- Hint: `Pose = {hipX, hipRot, chestRot, shoulderL/R, elbowL/R, wristL/R, handShapeL/R, headRot, headX, gaze, brows, mouthMood}`. Author 8–12. Segment the transcript into phrases (pauses over 150 ms, punctuation, sentence stress) and assign one pose per phrase. Check: no more than one pose change per phrase; each pose held at least 12 frames.

**1.2 Silhouette and line of action.** [C]
- What: the pose reads as a black shape; hands are outside the torso outline; the spine makes a C or S, not a vertical bar.
- Hint: render every pose preset filled `#000` to a contact sheet. Reject any pose where a hand overlaps the torso bounding box or where chest and hip rotation are both under 2 degrees.

**1.3 Asymmetry, anti-twinning.** [P for the principle, C for values]
- Hint: lint every pose: `|shoulderL − mirror(shoulderR)| > 8°`, brows differ by 2 px or more in at least half the poses, head tilt never exactly 0, weight never 50/50. Offset left and right arm timing by 2–4 frames ([S] tutkit: "usually two to four frames" — [tutkit](https://www.tutkit.com/en/text-tutorials/28479-avoid-twinning-bring-animations-to-life-with-offset)). Mirrored two-hand gestures are allowed once, deliberately, for a strong accent ([S] [Animator Island](https://www.animatorisland.com/defining-the-art-twinning/)).

**1.4 Hip-first succession and counter-rotation.** [P principle, C values]
- Hint: one transition clock `t`; each part reads `t − delay`. Delays in frames at 30 fps: hips 0, chest 2, head 3–4, upper arm 3, forearm 5, hand 7, hair and strap 8–10. Hips get a 3–6 px drop at the start of each transition. Chest rotation = −0.5 × hip rotation, head tilt opposes chest. This one table is the cheapest way to remove the "all parts move as one" look.

**1.5 Eyes, lids and face lead the body ("thinking before speaking").** [S principle, C values]
- Hint: on each pose change, in order: gaze shift (frame 0), blink over the shift, brows (+2), head (+4), body (+6). Before the first word, add 8–12 frames of look-away, small inhale (chest up 3 px), then look to camera and speak. Lid shape is the emotion channel: upper lid lowered 20–30% reads confident or sly, raised with brows reads surprise, lower lid raised reads a smile (squint). Change lid shape per phrase, not per frame.

**1.6 Brow accents on stress.** [C]
- Hint: on the 1–2 strongest stressed syllables per phrase, raise the brows 4–8 px over 3 frames, hold 6–10, ease down. Drive from audio RMS or pitch peaks at vowel onsets from the Rhubarb or word-timing track.

**1.7 Beat gestures locked to prosody.** [P]
- Hint: for each stressed syllable chosen for a beat, the stroke *ends* (apex) at the vowel onset or up to 3 frames before; preparation starts 6–10 frames earlier; stroke length about 11 frames (0.38 s) for a full gesture, 4–6 frames for a small beat. Hard rule for the linter: no apex later than 2 frames after its syllable; nothing later than 12 frames (400 ms). 1–2 beats per phrase, not one per word.

**1.8 Hand vocabulary.** [C; only the "over a hundred swaps" figure is sourced]
- A workable minimum for dialogue is 6–8 shapes per hand, each drawn at 2 rotations: relaxed, open palm (offer), point, fist, pinch or "precise", spread (stop or emphasis), counting 1-2-3, and a hand-on-hip or pocket rest. Relaxed plus open palm plus point cover most explainer dialogue.
- Hint: swap the hand drawing at the frame of fastest wrist motion (mid-transition) so the pop is hidden; add 10–15° of wrist drag opposite to travel during the move and a flick past the pose on arrival.

**1.9 Head-angle swaps.** [P for "front to 3/4 front"]
- Hint: add at minimum 3/4-left and 3/4-right heads to the existing front head. Swap on the fastest frame of a head turn, under a blink. Three heads is the largest single jump from "paper cutout" to "character with volume".

**1.10 Holds and moving holds.** See section 8.

### Inferences
- With mean stroke 0.38 s and a 6.7 s line, the shot has room for roughly 3 poses and 3–5 beat gestures; more will read as flailing.
- Because early gestures cost nothing and late ones cost a lot, the scheduler should bias every gesture 2–3 frames early rather than aim at exact sync.

### Gaps
- No source read gave a count of hand shapes or head angles for a named TV cutout show (Bluey, South Park, Hilda, Rick and Morty). The Toon Boom article gives only "five poses of the turnaround" and "over a hundred swaps" across unnamed shows.
- The Animation Mentor pages on thought process and head-turn timing could not be opened (403); those items are snippets only.

---

## 2. Secondary and overlapping action

### Takeaway
Everything attached to the body should arrive late and settle after it; in a cutout rig this is a per-part delay plus a damped spring, and it is nearly free in code.

### Cited Findings
- [P] Tension control via a damped controller gives "floppy motion, for example as a wrist follows the movement of an arm, and pendular movement when an arm drops to a character's side". — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Squash and stretch "is also particularly important for facial animation (Lasseter 1987)". — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Rigging practice: give each hair tuft its own piece; avoid running patterns through an elbow or knee joint. — [Toon Boom, Punk rig](https://www.toonboom.com/?p=11879)
- [P] Smears originate in Chuck Jones's *The Dover Boys* (1942), where characters "either stand still or move so quickly that the actual motion appears to be a blur". — [Wikipedia, Limited animation](https://en.wikipedia.org/wiki/Limited_animation)
- [S] Adobe Character Animator gives new puppets Physics (dangle) and Eye Gaze behaviours by default, and a Breathe behaviour that scales the chest. — [Adobe behaviours page](https://helpx.adobe.com/adobe-character-animator/using/behavior.html) (page itself returned 403)

### Layers
**2.1 Spring chains on dangling parts (goggle strap, hair tufts, hood, jacket hem).** [C]
- Hint: each dangle part is a 2–3 link chain. Per frame: `target = parentAngle(t − k·2 frames)`; integrate a spring toward it with stiffness about 120–180 and damping ratio 0.35–0.5 so it overshoots once. Remotion renders frames independently, so do not keep state between frames: compute the spring analytically from a keyframe list, or pre-simulate the whole shot once in `useMemo` into an array indexed by frame.
- Check: when the head stops, hair keeps moving for 6–10 more frames.

**2.2 Squash and stretch on head and torso.** [C]
- Hint: volume-preserving scale: `sy = 1 + s`, `sx = 1/sy`, pivot at neck (head) or hips (torso). Use s = −0.04 to −0.06 on the anticipation dip, +0.05 to +0.08 on the fast frames, back to 0 on settle. Also scale the head 1–2% with jaw opening on wide visemes.

**2.3 Drag and breaking joints.** [C]
- Hint: during a fast arm move let the wrist trail by 10–20° and allow the elbow to bend 5–8° "the wrong way" for 1–2 frames; resolve on arrival.

**2.4 Smears for moves faster than about 4 frames.** [C; origin sourced]
- Hint: on the 1–2 middle frames of a fast arm swing, replace the forearm and hand with a stretched copy (scale along the motion vector 1.6–2.2x) or draw 2–3 ghost copies at 40% opacity. Do not use generic motion blur on line art; it softens the outline and breaks the cutout look.

**2.5 Arcs.** [C]
- Hint: interpolate wrist and head positions in polar coordinates around the shoulder or neck, or add a perpendicular offset `sin(pi·t)·k`, never straight-line lerp of x and y.

### Gaps
- No numeric spring constants from a studio source were found; the values above are my own starting points.

---

## 3. Lower body

### Takeaway
Feet planted symmetrically with straight, motionless legs is exactly a cardboard standee. The fix is weight on one leg, a hip drop that starts every move, a knee flex on accents and at most one small foot adjustment per shot. The cheaper fix is to stop showing the legs.

### Cited Findings
- [P] "The main sources of variation in the legs are the width of the stance, the bend in either knee, whether the legs are turned out, in or straight and whether there is a twist in the pelvis." Legs should be turned slightly out (Stanislavski). — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Balance: moving from stable on both feet to one foot to the edge of balance is "fundamental to expressive movement"; a balance adjustment "can even give a static pose a sense of motion". Balance suggests security, imbalance suggests indecision or worry (Delsarte). — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] All moves from standing begin with the hips and a drop (Thomas & Johnston via Neff). — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Hanna-Barbera relied on "character close-ups and dialogue-based humor"; early cost savers were cycles, mirror-image drawings and still characters. — [Wikipedia, Limited animation](https://en.wikipedia.org/wiki/Limited_animation)
- [P] Rig design for cheap feet: a shoe that needed "about 4 different deformer pieces" was redesigned to rotate simply at the ankle. — [Toon Boom, Punk rig](https://www.toonboom.com/?p=11879)
- [S] South Park characters have no traditional walk cycles and move on tweens of pre-made assets. — [student blog on South Park's process](https://jfoster259956-studio-practice.blogspot.com/2015/11/identify-south-park-and-process-of.html) (low-authority source)

### Layers
**3.1 Contrapposto rest pose.** [P principle, C values]
- Hint: default stance = hips shifted 10–18 px over the support foot, hip line tilted 3–5° (high on the support side), shoulder line tilted the opposite way 2–4°, free knee bent 8–12°, free foot turned out 15–25°. Feet stay fixed; solve knees with 2-bone IK from hip to ankle so the legs follow every hip move automatically.

**3.2 Weight shift between poses.** [C]
- Hint: once per shot (on a thought change, around the midpoint) transfer weight to the other leg over 10–14 frames: hips travel on a shallow U arc (down 6–10 px mid-way), old support knee bends, shoulders counter-tilt 2 frames later. Check: hip x differs between first and last pose.

**3.3 Knee bounce on accents.** [C]
- Hint: on each beat gesture, drop the hips 4–8 px for 3 frames and return over 6 with one small overshoot. IK does the knees.

**3.4 One foot adjustment.** [C]
- Hint: lift the free foot 6–10 px, move it 15–30 px, plant over 5–6 frames, with a 2 px squash of the shoe on contact and a soft thud in the audio. One per shot is enough.

**3.5 Do not show the legs.** [C]
- Frame the host from mid-thigh up (cowboy) or waist up (medium). In 9:16 a centred full-body figure spends about a third of the frame on legs that carry no information and puts the face, the main acting channel, small in frame. Keep full body for the entrance or an establishing beat, then punch in.

### Gaps
- No source read explicitly states "limited-animation shows prefer medium shots to avoid legs"; this is common craft knowledge, not verified here. The "ring around the collar" technique appeared only as a snippet naming it ([TV Tropes](https://tvtropes.org:443/pmwiki/pmwiki.php/Creator/HannaBarbera)), without a description.

---

## 4. Cinematography and staging for Shorts

### Takeaway
A locked-off 6.7 s frame is the hardest thing to make feel alive. Professional 2D shows cut or move the camera to change scale on emphasis and reserve long single takes for deliberate effect. No rigorous public data ties cut frequency to Shorts retention.

### Cited Findings
- [P] Bluey: characters usually staged on a single plane; close-ups for important detail, wides to establish geography before cutting in; creator's aim is single shots "for as long as possible" because the audience is four-year-olds learning film grammar. — [Australian Cinematographer magazine, "The Art and Cinematography of Bluey"](https://acmag.com.au/2021/09/01/bluey/)
- [P] Bluey fakes depth of field by blurring separate layers and uses a 3D camera for multiplane effects; elements are rendered on alpha and recomposited in After Effects. — [AC mag](https://acmag.com.au/2021/09/01/bluey/)
- [S] "High-performing Shorts average one cut every 2–4 seconds" and a new visual or story beat every 5–7 s. The blog says only "data suggests" and names no dataset. — [Opus Pro blog](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention)
- [S] Metricool's 2026 YouTube study reports falling average view duration for Shorts; no shot-level method found. — [Tubefilter](https://www.tubefilter.com/2026/08/03/youtube-shorts-long-form-study-metricool/amp/)

### Layers
**4.1 Punch-in on emphasis.** [C] Hint: wrap the whole scene in one camera transform. On the key word, jump scale 1.0 to 1.12–1.2 in 0–2 frames (a cut, not a zoom), centred on the face. In a 6.7 s shot do it once, around 2.5–4 s. Background scales with a smaller factor (see 4.3).

**4.2 Constant slow push or drift.** [C] Hint: scale 1.00 to 1.04 linearly over the shot plus 4–8 px of lateral drift. A frame that is never fully static hides a lot.

**4.3 Parallax.** [C; multiplane use sourced from Bluey] Hint: split the painting into 2–3 depth layers (far, mid, foreground element). Camera translate multipliers 0.3, 0.6, 1.0, foreground 1.3. Blur the foreground layer 3–6 px.

**4.4 Scale and safe zones.** [C] Hint: eyes on the upper third (y about 550–700 of 1920). Keep face and hands out of the top ~250 px and bottom ~400–480 px and the right ~120–190 px strip where the Shorts UI sits (verify against the current YouTube overlay; I did not check a source for exact pixels today). Captions go below the chest, never over the mouth.

**4.5 Enter, do not just exist.** [C] Hint: first 8–12 frames: host slides or hops in with a squash on landing and hair overshoot, or starts already mid-gesture. Motion in frame 1 is the hook.

**4.6 Look and point at inserts.** [C] Hint: when a graphic appears, gaze goes to it 3–5 frames *before* it pops in, head follows, then a point. Compute the pointing arm by IK to the graphic's actual coordinates and the pupil offset from the vector head-to-target, so eye-line and finger are geometrically correct. Then look back to camera to deliver the point.

### Inferences
- For a seven-year-old-and-up Shorts audience the Bluey "long single shot" rationale does not apply; one scale change inside 6.7 s is consistent with both the craft norm and the (weak) 2–4 s claim.

### Gaps
- No reliable study of cut frequency versus retention for animated Shorts was found. The only number is an unsourced marketing claim.
- No source read gives current pixel values for Shorts UI safe zones.

---

## 5. Integration with the background

### Takeaway
"Pasted on" is cured by four things in order of gain: a contact shadow, a colour and value match to the painting's light, a rim or wrap from the background, and one shared texture pass over everything.

### Cited Findings
- [P] Bluey renders afternoon shadows in "noticeably saturated cool blues" and does no separate colour grade; colour is decided in the artwork. — [AC mag](https://acmag.com.au/2021/09/01/bluey/)
- [P] Depth of field by blurring separate layers (Bluey). — [AC mag](https://acmag.com.au/2021/09/01/bluey/)
- [S] Light wrap "wraps or spills" background light onto foreground edges to help integrate objects. — [Foundry Nuke LightWrap reference](https://learn.foundry.com/NUKE/content/reference_guide/draw_nodes/lightwrap.html)
- [S] Blender Studio's *Wing It!*: "there was almost always some kind of rim light on the characters to lift them off the backgrounds"; outlines were on their own layer so they could be lit separately; the sun key was generally the only shadow-casting light. — [Blender Studio](https://studio.blender.org/blog/wing-it-from-concept-to-render/) (403 on fetch)
- [S] Compositing finish on *Danse Macabre*: extract highlights for soft glows, then apply "unifying film grain" as the final step. — [Creative Bloq](https://www.creativebloq.com/3d/vfx-cgi/how-fusion-studio-and-expert-compositing-skills-brought-the-striking-animation-danse-macabre-to-life)
- [S] Make the shadow colour slightly darker than the background colour rather than black. — [Envato Tuts+](https://photography.tutsplus.com/tutorials/how-to-add-glow-effects-animation-in-after-effects--cms-37077)

### Layers
**5.1 Contact shadow and ground plane.** [C] Hint: two shadows. (a) Tight occlusion ellipse under each shoe: ground hue at about 35–45% value, opacity 0.5–0.6, blur 4–6 px, width about 1.1x the shoe. (b) Soft cast blob: ellipse about 1.3x stance width, opacity 0.2–0.3, blur 18–30 px, offset away from the painting's light. Shadow hue from the painting's own shadow colour (cool if the light is warm), `mix-blend-mode: multiply`. The blob follows hip x and shrinks and darkens as the hips drop. Feet must sit on the painting's ground line; check the horizon implied by the painting against the character's eye height.

**5.2 Value and colour match.** [C] Hint: sample the painting's darkest and lightest values and its mean hue. Lift the character's blacks to the painting's black (no pure `#000` line if the painting has none) and tint with an `feColorMatrix` or a multiply overlay of the ambient colour at 8–15%. Tint the outline towards a dark version of the local fill instead of black where the background line work is coloured.

**5.3 Light direction, form shadow, rim.** [C] Hint: one shading layer clipped to the character: a linear-gradient multiply (shadow side, 12–20%) and a 3–6 px inner rim on the light side made by offsetting the character's alpha mask (`feOffset` + `feComposite` with operator `out`) filled with the painting's light colour in `screen` mode. This also gives the flat cutout apparent volume.

**5.4 Light wrap and edge softness.** [C] Hint: blur the background 20–30 px, clip it to a 4–8 px inner edge band of the character alpha, add at 15–25%. Add a 0.3–0.5 px blur to the character edge if the painting is soft.

**5.5 Depth cues.** [C] Hint: blur the background 1.5–3 px, or only the far layer; add a faint atmospheric gradient (lighter, less saturated with distance) behind the host.

**5.6 Unifying texture.** [C] Hint: one full-frame grain or paper layer above everything: `feTurbulence` baseFrequency about 0.8, overlay at 4–7%, reseeded every 2 frames; optional vignette at 10–15%. Because it sits on both character and background it is the cheapest "same world" cue.

**5.7 Line weight consistency.** [C] Hint: measure the painting's typical line or edge width at 1080 px and match the character's stroke within ±25%. When the camera punches in, keep `vector-effect: non-scaling-stroke` off so lines scale together with the painting.

### Gaps
- Foundry, Blender Studio and Toon Boom compositing pages were not read in full; the layer recipe is craft knowledge.

---

## 6. Sound

### Takeaway
No source gives a measured percentage for sound's share of perceived animation quality; the evidence is practitioner testimony. Productions treat foley as a standard pipeline step even for simple cutout shows.

### Cited Findings
- [P] George Lucas: "That's where you really make or break a movie — I feel that sound is half the experience." Interview by Larry Blake, *Mix*, November 2004. — [Mix](https://www.mixonline.com/?p=91641)
- [P] Bluey lists foley, music and final mix among about twelve major production steps for a seven-minute cutout episode. — [AC mag](https://acmag.com.au/2021/09/01/bluey/)
- [S] Explainer SFX vocabulary as sold in packs: pops when an item appears, whooshes when a shape slides in, clicks on cursor landings, risers; rotate several takes of the same sound because a repeated identical click becomes noticeable. — [ende.app free explainer pack listing](https://ende.app/en/song/13876-250-free-explainer-video-sound-effects-clicks-pops-whooshes-more)
- [S] Wyzowl's kit lists riser loudness of −20 LUFS (strong) and −24 LUFS (soft). — [Wyzowl SFX kit](https://wyzowl.com/sfx-kit/)

### Layers
**6.1 Movement foley keyed to animation events.** [C] Hint: emit an event list from the same pose scheduler: `whoosh_soft` on arm moves faster than a threshold (start 2 frames before the fastest frame), `cloth_rustle` on weight shifts, `thud_soft` on foot plant and landing, `pop` on graphic appear and hand-shape snap, `tick` on blink only if stylised. Mix 12–18 dB under the voice. Three variants per sound, chosen by a seeded random.

**6.2 Room tone or ambience.** [C] Hint: a constant low bed that matches the painting (room hum, outdoor birds) at about −35 to −40 LUFS so silence between words is not digital zero.

**6.3 Music ducking.** [C] Hint: music 15–20 dB under the voice during speech, rising 4–6 dB in gaps with 150–250 ms ramps.

**6.4 Sync rule.** [C] Hint: impact sounds on the contact frame or one frame early; whooshes peak on the fastest frame.

### Gaps
- No controlled study or quotable editor or animator statement quantifying the effect of SFX on perceived animation quality was found in this session. Walter Murch and Ben Burtt were not consulted directly.
- Ducking depth and SFX level values are craft defaults, not sourced.

---

## 7. Face detail

### Takeaway
Eight neutral visemes give sync but no feeling. The standard step up is the same viseme set redrawn per mood, a jaw that moves the chin and head, and lids, brows and pupils that change shape with emotion.

### Cited Findings
- [P] Best practice from a Toon Boom rigger: build the mouth "with separate layers for the teeth, tongue and lips"; "it is best to have the default position of the mouth closed"; otherwise "you just draw custom mouth shapes when you need them". — [Toon Boom, Punk rig](https://www.toonboom.com/?p=11879)
- [P] Squash and stretch is particularly important for facial animation (Lasseter 1987). — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Eye gaze indicates a character's interests and personality and makes it appear to think. — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [S] As long as the eyes are alive, the body can be nearly frozen and the character still feels present (Shawn Kelly). — [Animation Mentor](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold)
- [S] South Park's early seasons used two different default mouth designs, one narrower and one larger and more exaggerated. — [South Park fan wiki](https://southpark.fandom.com/wiki/File:VisitorsGoCows.png)

### Layers
**7.1 Mood variants of visemes.** [C] Hint: do not draw 24 mouths. Apply a mood transform to the 8 existing paths: corner y-offset (+ for smile, − for frown), width scale 1.1 for smile, and a skew of 4–8° or a 3–6 px sideways offset for an asymmetric "smirk" mouth. Select mood per phrase.

**7.2 Teeth and tongue.** [P principle] Hint: upper teeth as a fixed strip clipped by the mouth shape; tongue visible on the L and "th" shapes only. Dark mouth interior with a slightly lighter tongue.

**7.3 Jaw drives chin and head.** [C] Hint: `jawOpen` (0–1 from viseme) translates the chin and lower face down 4–10 px, stretches the head by 1–2%, and nods the head 0.5–1.5° on stressed open vowels. Low-pass over 2 frames so it does not jitter.

**7.4 Cheeks and lower lids.** [C] Hint: on smile moods and wide visemes raise the lower lid 2–3 px and push a cheek line up.

**7.5 Pupils and highlights.** [C] Hint: a fixed specular dot that does not move with the pupil (it belongs to the light). Pupil scale 1.1–1.15 on surprise or interest, 0.9 on a squint.

**7.6 Blink variants.** [C; exact timings are in the team's existing verified notes] Hint: add half-blink (lid to 50%) on small gaze shifts, a full blink on every head turn and pose change, a slow blink for "obviously", and lid overshoot (opens 5% wider for 2 frames after a blink). Use double blinks rarely ([S] Animation Mentor warns against the stock double blink).

**7.7 Eye shape changes.** [C] Hint: 4 lid presets by a top-lid and bottom-lid bezier pair: neutral, happy (bottom lid arched up), sceptical (one top lid lowered, asymmetric), wide.

### Gaps
- No source read gives the number of mouth shapes or mood sets in named production rigs.

---

## 8. Polish passes

### Takeaway
The studio polish list is short and checkable: nothing stops on the same frame, nothing is ever fully still, everything travels on arcs, and every hold drifts in the direction of the last move.

### Cited Findings
- [P] Moving-hold advice by AnimSchool instructor Scott McWhinnie: "the 'drift' follows the direction of the most recent momentum shift"; keep it to one directional and one rotational shift; "Be careful not to start the drifting too early into the next movement"; "Even in stillness, small movements like chest or shoulder shifts suggest breathing"; eye darts signal awareness; the head "should follow the same momentum as the rest of the body". — [AnimSchool blog](https://blog.animschool.edu/?p=858)
- [S] Shawn Kelly: a moving hold lets a character "hold a key pose for a long time without looking dead"; too much motion gives a floaty "CG" feel, too little freezes; it helps "if everything doesn't stop on the same frame". — [Animation Mentor](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold)
- [P] Easing envelope: the usual transition is fastest mid-move and slow at both ends, but ease-in-only or ease-out-only envelopes are also used for character; spline tension, continuity and bias give further control. — [Neff](https://www.cs.ucdavis.edu/~neff/papers/LessonsFromTheArts.pdf)
- [P] Rig acceptance test: pose the rig in "at least 2 or 3 special poses" before calling it done; "Only build what is necessary." — [Toon Boom, Punk rig](https://www.toonboom.com/?p=11879)

### Layers (as lint rules an agent can run)
- **8.1 Offset stops.** No two body parts may end a transition on the same frame; minimum 1-frame stagger, typical 2–4. [S/C]
- **8.2 Moving hold.** During any hold, every pose channel continues 3–6% further in its last direction over the hold length, with ease-out. Breathing and eyes continue independently. Never zero velocity on all channels for more than 6 frames. [P principle, C values]
- **8.3 Not too much.** Sum of idle amplitudes (breath + sway + drift) stays small: head travel under about 6 px during a hold, otherwise it reads floaty. [S principle, C value]
- **8.4 Spacing variety.** Not every move uses the same spring. Use three classes: snap (3–5 frames, overshoot), normal (8–12), slow drift (20+). At least two classes must appear in each shot. [C]
- **8.5 Arcs.** Plot wrist, head and hip paths across the shot as a debug overlay; reject straight segments and kinks. [C]
- **8.6 Breaking joints, drag, overshoot.** See 2.3. [C]
- **8.7 Asymmetric timing.** Fast in, slow out for emphatic gestures; slow in, fast out for anticipation into a snap. [P]
- **8.8 Plussing pass.** After the shot works, add exactly one specific, character-revealing detail (adjusting goggles, a glance at his own hand, a small self-satisfied nod at the end). [C]
- **8.9 End of shot.** Do not end on a neutral reset; end on a held pose with an eye action. [C]

### Gaps
- No published list of "common supervisor notes on cutout shots" was found; the lint rules combine the cited principles with craft knowledge.

---

## 9. Benchmarks

### Takeaway
I found no source that counts poses, cuts or expression changes per 5 seconds for any named show. What sources do give is production context, and it points one way: even "simple" cutout shows spend heavily on boards, staging, compositing and sound, not on rig complexity.

### Cited Findings
- [P] Bluey: about 12 production steps per 7-minute episode, 3–4 months per episode, three weeks of storyboarding per episode (thumbnails, rough panels, clean-up), compositing in After Effects, foley as its own step. — [AC mag](https://acmag.com.au/2021/09/01/bluey/)
- [S] Bluey rigs "have controls on their faces and joints"; the show is made in CelAction2D by about 50 people at Ludo in Brisbane. — [bluey.tv behind the scenes](https://www.bluey.tv/blog/bluey-behind-the-scenes), [Animation Magazine](https://animationmagazine.net/2023/09/bluey-software-celaction2d-launches-version-4-1)
- [S] Kurzgesagt: about 1,200 hours per video, animated in After Effects, voice-over sets the timing for animation. — [Kottke summary of Kurzgesagt's own video](https://kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours)
- [S] South Park: a 22-minute episode in six days in Maya; no traditional walk cycles; mouth shapes are auto-assigned then reviewed and swapped by animators. — [Wikipedia, 6 Days to Air](https://www.wikipedia.org/wiki/6_Days_to_Air), [ANZ Bluenotes](https://bluenotes.anz.com/posts/2016/03/six-productivity-lessons-from-south-park) (secondary business blog)
- [P] TV rigs: five-pose turnaround, front to 3/4 front used most, hand swaps can exceed a hundred across a show. — [Toon Boom, Punk rig](https://www.toonboom.com/?p=11879)

### Inferences (my own target for a 6.7 s host shot, derived from sections 1–8, not a measured benchmark)
- 3 body poses, 1 weight shift, 3–5 beat gestures, 2–3 hand-shape swaps, 2–3 expression (brow, lid, mouth-mood) changes, 1 head-angle swap, 2–4 gaze shifts besides darts, 1 camera scale change, 3–6 movement sounds. Per 5 s: roughly two thirds of each.

### Gaps
- Per-5-second counts for Kurzgesagt, TED-Ed, Bluey, South Park, Hilda, Cartoon Saloon, Rick and Morty and popular Shorts hosts: not found. Getting them needs frame-by-frame viewing of reference clips, which this session did not do (video pages not fetched).
- No head-angle, hand or mouth library counts for those specific shows.

---

## Prioritised checklist: top 15 by visible gain per implementation effort

Ordering is my judgement from the findings above. "Check" is something an agent can assert in code or see in a rendered frame.

1. **Contact shadow + foot occlusion** (5.1). Two ellipses, multiply. Check: shadow visible under both shoes on every frame, follows hip x.
2. **Reframe to cowboy or medium, plus slow push and one punch-in** (3.5, 4.1, 4.2). One wrapper transform. Check: face height at least 18% of frame height; scale never constant for more than 60 frames; one scale jump on the key word.
3. **Per-part delay table with hip-first succession** (1.4, 8.1). Check: no two parts end a move on the same frame; hips lead every transition by 2 or more frames and dip 3–6 px.
4. **Contrapposto default + IK legs + knee bounce on accents** (3.1, 3.3). Check: hip line and shoulder line tilts have opposite signs; hips never centred between the feet; knees bend when hips drop.
5. **Pose-per-phrase scheduler with an 8–12 pose library** (1.1). Check: 2–4 pose changes in 6.7 s, each held at least 12 frames, changes land on phrase boundaries.
6. **Asymmetry lint** (1.3). Check: no mirrored arm pose unless flagged; L/R timing offset 2–4 frames; head tilt never 0; brows uneven in half the poses.
7. **Face leads body; think before speaking** (1.5). Check: gaze and brow change precede body pose change by 4–6 frames; 8–12 frames of look-away and inhale before the first word.
8. **Beat gestures and brow raises locked to stressed syllables, never late** (1.6, 1.7). Check: apex at 0–3 frames before the vowel onset; none more than 2 frames after; 1–2 per phrase.
9. **Moving holds** (8.2). Check: during holds each channel drifts 3–6% in its last direction; no all-zero velocity for more than 6 frames; head travel under about 6 px.
10. **Movement foley + room tone + music ducking** (6.1–6.3). Check: every fast arm move, foot plant and graphic pop has a sound event; no digital silence; music 15–20 dB under voice.
11. **Spring chains on strap, hair, hood, hem** (2.1). Check: dangle parts still moving 6–10 frames after the head stops; computed statelessly per frame.
12. **Colour integration: ambient tint, form-shadow gradient, rim light, shared grain** (5.2, 5.3, 5.6). Check: character black level equals painting black level; rim on the light side only; grain layer above both.
13. **Hand-shape set (6–8 shapes) swapped mid-move with wrist drag** (1.8, 2.3). Check: at least 2 hand-shape changes per shot; swap frame coincides with peak wrist speed.
14. **Mouth mood transforms, jaw-to-chin-to-head link, teeth** (7.1–7.3). Check: mouth mood changes with phrase; chin moves with open visemes; head nods 0.5–1.5° on stressed vowels.
15. **3/4 head swaps, squash and stretch, smear frames, parallax layers** (1.9, 2.2, 2.4, 4.3). Highest art cost, so last. Check: at least one head-angle swap hidden under a blink; volume-preserving scale on anticipation and fast frames; background split into 2 or more layers with different camera multipliers.

**Suggested order of work:** items 1–4 are transform and layout changes with no new artwork and address the three most likely causes of "something is still missing" (floating figure, dead frame, standee legs). Items 5–9 are scheduling logic on the existing rig. Items 10–12 need assets or shaders but no new character drawings. Items 13–15 need new drawings.
