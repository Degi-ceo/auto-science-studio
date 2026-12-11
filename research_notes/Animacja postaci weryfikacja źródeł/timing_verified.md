# Verified timing and acting rules for cutout / limited 2D animation (24 and 30 fps)

> **How to read this file.** Every item under "Cited Findings" was read by me on the fetched page itself (full HTML/PDF/source downloaded and searched, not a search snippet) and is tagged **(a)**. Short quotes are verbatim. Anything tagged **(b)** is still unsourced: either my own conversion/recommendation, or a claim whose page I could not open.
> All frame counts in sources are at **24 fps** unless stated. 30 fps conversions (x1.25) are mine and are always listed under "Inferences".
> **Sites that refused automated fetches (not bypassed):** animationmentor.com (Cloudflare block, HTTP 403), helpx.adobe.com (Akamai "Access Denied", 403), awn.com (Cloudflare challenge, 403), design.tutsplus.com (403), oreilly.com book chapters (403). adobe.com/learn returned an empty JavaScript shell. learn.toonboom.com redirects to a login. evl.uic.edu and the Dartmouth lip-sync PDF now return 404. Nothing from those pages is cited as verified below.
> Richard Williams' *Animator's Survival Kit*, Preston Blair, Aaron Blaise, AnimSchool and 11 Second Club: no page with frame counts from them could be read. No number below is attributed to them.

---

## 1. Blink timing and eye darts

### Takeaway
The one readable primary source with full frame counts (Bloop Animation) gives a regular blink as 2 frames closing, 1 closed, 3 opening at 24 fps: closing is faster than opening. Eye darts are 1-2 frames of travel (a "3-frame" dart counts the start pose), popped with at most a one-frame cushion.

### Cited Findings
- (a) Regular blink: "Closing lids (2 frames) hold eyes closed (1 frame) opening lids (3 frames)." Fast blink: "Closing lids (2 frames) opening lids (3 frames)". Long blink: "Closing lids (3 frames) hold eyes closed (2 frames) opening lids (4 frames)". Eye batting: "Close lids 3/4 (1 frame) opening lids (2)". — [Bloop Animation, 4 Blinks Every Animator Should Know](https://www.bloopanimation.com/blinking-animation/)
- (a) Uses per type: regular = staring, head movement, bored, keeping alive; fast = anxious, angry, something passed the face; long = long head movement, change of thought. — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- (a) Reasons to blink: "A head turn (or any fast head movement) would almost always get us to blink"; a change of thought; "After a long lingering look a blink can help keep things alive." — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- (a) Eye darts "usually take 3 frames: The original position of the pupil, a transitional frame, and the ending position." Changing point of interest "should take 3-4 frames." Three dart patterns: left-right (looking between a partner's eyes), up-down (sizing up), triangle (examining a room). — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- (a) "These micro-darts are often very fast, just one or two frames - rarely three." "If the eyes move too much they look soft and floaty. But…too little movement and they seem dead and lifeless." — [Escape Studios Animation Blog (Alexander Williams)](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html)
- (a) "Eye darts should be super quick – ideally with no in-betweens at all." "you simply pop from one pose to another, with a one frame cushion to ease in to the final pose." — [Animation Apprentice](https://www.animationapprentice.org/blog/how-to-animate-eye-darts.html)
- (a) Keith Lango: "I like to keep eye shifts quick. Usually 2 frames with a favor on the inbetween toward the end." Clarified in his own comment: "if you count the first key it's a 3 frame deal. Frame 1, start pose. Frame 2, ease to new pose. Frame 3, new eye position 100%." And: "the trick is to keep it smaller rather than larger. Not too small or else it feels like a mistake". — [Keith Lango, Saccadic Eye Movement](https://keithlango.blogspot.com/2005/12/saccadic-eye-movement.html)
- (a) Lango on pacing: fast darts in quick succession read as "a great flurry of thought"; "Slower pace indicates a more methodical, more pondering state of mind." When the eyeball moves, the lids should move with it. — [Keith Lango](https://keithlango.blogspot.com/2005/12/saccadic-eye-movement.html)
- (a) Physiology: blink duration "on average 100–150 milliseconds" (UCL) and "between 100 and 400 ms" (Harvard BioNumbers); "between each blink is an interval of 2–10 seconds", "averaging around 17 blinks per minute in a laboratory setting", dropping to "about 4 to 5 times per minute" when focused, e.g. reading. — [Wikipedia, Blinking](https://en.wikipedia.org/wiki/Blinking)
- (a) Physiology: saccades "last from about 20–200 ms, depending on their amplitude". — [Wikipedia, Saccade](https://en.wikipedia.org/wiki/Saccade)

### Inferences
- 30 fps blink defaults (mine, x1.25 rounded): regular 2-3 close / 1 closed / 4 open (7-8 f); fast 2 / 0 / 3-4; long 4 / 2-3 / 5. Keep the asymmetry: opening always at least 1 frame longer than closing.
- Animated blinks (6 f at 24 fps = 250 ms) are longer than the physiological average (100-150 ms) but inside the 100-400 ms range; this is a readability choice, so do not shorten them to "realistic" values.
- 30 fps eye dart: start pose, 1 transitional frame placed about 70-90 % of the way ("favor toward the end"), final pose. Stepped, no easing. A 20-200 ms saccade is 1-6 frames at 30 fps, which matches 1-2 frames for small darts and 3-4 (Bloop) to 4-5 at 30 fps for a full change of gaze target.
- Blink interval 2-10 s (60-300 f at 30 fps) is sourced physiology; the earlier "2-6 s" was a narrower guess inside that range.

### Gaps
- Animation Mentor's blink article (the "3–5 frames down ... 2–4 frames to open" sentence from the earlier notes) could not be opened; that claim stays unverified, and it is the only source that suggested closing slower than opening.
- No readable source gives the "80 % of travel on the first frame" figure; Lango only says "a favor on the inbetween toward the end".
- No source read states when to add a blink to a large eye shift (the earlier note attributed this to a group of pages; none of the three I read says it).

---

## 2. Anticipation, action, overshoot, settle

### Takeaway
The only instructor-level frame counts I could read are School of Motion's character "take" recipe: 4 frames anticipation, 7 frames to the accent, 7 frames settle at 24 fps, with a "pop" variant of 6 frames anticipation and 1 frame to the accent. No readable page gives a general overshoot percentage or a general settle length.

### Cited Findings
- (a) Basic take: "About a 90% ease in to pose #2 (anticipation). 4 frames @ 24FPS." "Into a linear keyframe at pose #3 (accent). 7 frames @ 24FPS." "About a 70% ease in to pose #4 (settle). 7 frames @ 24FPS." — [School of Motion, How to Animate Character Takes](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) "Warner Brothers" pop variant: anticipation "6 frames @ 24FPS - note that we spend more time on the anticipation due to the 'pop' to the accent"; "Pop to pose #3 (accent). 1 frame @ 24FPS."; settle 7 frames. — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) Double anticipation variant: "anticipation to the anticipation ... 12 frames @ 24FPS", then anticipation 4, accent 7, settle 7. — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) Held accent: "Alternate between pose #3 and pose #4 4X (or more) with linear keyframes and 2 frames between each pose" (a vibrating moving hold on the accent). — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) "the longer you hold an antic, the faster the action can be" (quoted from animator Jay Falkner). — [Animworks, Art of the Hold](https://anim.works/?p=25924)
- (a) Wikipedia on timing: "Timing refers to the number of drawings or frames for a given action"; "a lightweight object will react faster than a heavy one." No frame counts given. — [Wikipedia, Twelve basic principles of animation](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)

### Inferences
- 30 fps take template (mine, x1.25): anticipation 5 f (ease-in about 90 %), move to accent 9 f linear-in (or 1 f pop after an 8 f anticipation), settle 9 f (ease-in about 70 %). Total about 23 f, or 18 f for the pop version.
- The School of Motion numbers are for a full-body reaction "take", the biggest acting beat there is. Smaller gestures should be shorter, but no page I read says by how much.
- In the SoM recipe the accent is the overshoot: the pose goes past the settle pose and eases back over 7 frames. That supports modelling overshoot as an explicit extreme key rather than only as a spring.

### Gaps
- No page read gives overshoot as a percentage of travel, a "2-3 frames after arrival" peak, or a settle length for light versus heavy parts. Those numbers in the earlier notes remain recommendations.
- The "heavy impact: 2 f contact, 12+ f settle" figure came from a community playbook that I did not re-open; treat as unverified.
- Williams, Blair, Animation Mentor, AnimSchool, 11 Second Club and Aaron Blaise: nothing readable with frame counts.

---

## 3. Overlapping action and offset keys

### Takeaway
Readable sources describe the technique (parts start and stop at different times, hips usually lead, then chest, then head) but none states per-part frame delays. The per-part delay table in the earlier notes has no source.

### Cited Findings
- (a) "'Follow through' means that loosely tied parts of a body should continue moving after the character has stopped ... only to be subsequently 'pulled back' towards the center of mass or exhibiting various degrees of oscillation damping. 'Overlapping action' is the tendency for parts of the body to move at different rates". "drag", where "a character starts to move and parts of them take a few frames to catch up." — [Wikipedia, Twelve basic principles](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)
- (a) "Each of these elements are offset in time." "The hips reach their peak (or valley) first followed by the chest and the head. It's common for the hips to lead the action, but there are plenty of exceptions to the rule!" "'Offset your keys.' Translation: Different parts of the body need to move at different times." (animator's breakdown of a 16-frame run cycle; no frame offsets stated in text). — [Thread Reader, "OVERLAP #animtip"](https://threadreaderapp.com/thread/1036999704096124929.html)
- (a) Twinning: Johnston and Thomas "warned against ... creating 'twins': characters whose left and right sides mirrored each other, and looked lifeless and dull." — [Wikipedia, Twelve basic principles](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)
- (a) South Park house rule on lead order: "your head always turns before the body". — [Game Informer interview](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)
- (a) Secondary parts carry a hold: "Hair, clothing, ribbons, capes, loose fabric, anything with physical follow-through keeps moving even after the character has stopped." — [Animworks, Art of the Hold](https://anim.works/?p=25924)

### Inferences
- Sourced order only: hips, then chest, then head for body-driven moves; head before body for turns (South Park). "A few frames" (Wikipedia) is the only magnitude given anywhere.
- Keep the earlier table (torso 1, head 2-3, forearm 3, hand 4-5, hair 4-8 frames at 30 fps) as tunable defaults, labelled as unsourced.

### Gaps
- (b) Every per-part delay number, the "1-2 frames per joint" rule and the "4-8 frames total spread" rule are still unsourced.
- The Animation Mentor overlap tutorial that a search summary describes as offsetting joints "a couple of frames" could not be opened.
- Tony White's and the Tradigital Blender chapters on overlap returned 403.

---

## 4. Holds and moving holds

### Takeaway
No readable source gives a maximum number of frames for a dead hold. What is sourced is the technique: a held pose "two seconds" long is treated as normal if the pose is strong; life comes from secondary motion, breathing, eye darts, or a moving hold made by arriving slightly short of the extreme and drifting into it.

### Cited Findings
- (a) "A weak pose held for two seconds is just an awkward freeze. A powerful pose held for two seconds is a bold statement." — [Animworks, Art of the Hold](https://anim.works/?p=25924)
- (a) Dead holds are a 2D budget device: "Holding a pose, literally drawing one image and keeping it on screen for several frames, was a practical solution." In anime, "A single frame, one drawing, held for the duration of a pause or sometimes the entire tail end of a shot before the cut." — [Animworks](https://anim.works/?p=25924)
- (a) Why holds die: "everything freezes uniformly. The head, the hands, the chest, the fingers, all of them locked in place at exactly the same time. In budget 2D animation, this is fine ... But real bodies don't do that. ... they're breathing. Their eyes are darting." — [Animworks](https://anim.works/?p=25924)
- (a) Moving hold recipe, attributed by the author to Williams' book: have "the character reach this key pose, but only just slightly before the extreme 'shape' of the pose", i.e. arrive a little short and creep to the extreme at the end of the hold. — [Animworks](https://anim.works/?p=25924)
- (a) Breathing hold: "subtle chest movement, a gentle rise and fall"; "The shoulders will drift slightly with it." It is the opposite of the moving hold: "you would hit the extreme before the end of the hold. The final keyframe of the hold would be the slightly relaxed pose." — [Animworks](https://anim.works/?p=25924)
- (a) Weight-release hold: after a tense pose, "slowly bringing the arms downwards ... during the hold shows weight"; "don't deviate too far from it." — [Animworks](https://anim.works/?p=25924)
- (a) Timing contrast: "One reason holds feel flat is that the timing of the holds match the surrounding animation." — [Animworks](https://anim.works/?p=25924)
- (a) School of Motion defines a moving hold as "a pose 'held' with just a small amount of movement to keep it alive" and builds one by alternating two near-identical poses every 2 frames. — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) South Park, a digital cutout show, describes its process as "almost the exact same process as stop motion, it's just done digitally", with characters and props moved "every 2 frames". Neither page says how holds are kept alive. — [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation); [South Park Studios FAQ](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene)

### Inferences
- For a cutout rig the three sourced hold types map to: (1) creep: arrive at about 95 % of the pose and ease the last few percent over the hold; (2) breathing: chest scale plus shoulder drift, pose relaxes slightly toward the end; (3) secondary-only: body locked, hair/accessory spring and eyes keep going.
- A fully locked body for up to about 2 s (60 f at 30 fps) is defensible if the pose is strong and something secondary (eyes, hair) moves. The earlier "no more than 8-12 frames frozen" limit is stricter than anything a source says.

### Gaps
- (b) Maximum dead-hold length in frames: no source. The 8-12 f figure remains my recommendation.
- (b) Drift amount (2-4 % of travel) is unsourced; Animworks says only "very slightly".
- Animation Mentor's moving-hold article could not be opened; the "overshoot hold / long ease-in hold" wording from the earlier notes is unverified.

---

## 5. Lip-sync: lead, minimum hold, required shapes, viseme sets

### Takeaway
The only readable page that states a lead says to open the jaw "one to two frames before the audio"; the "1/8 second" figure could not be verified. Closed-lip B, M, P must always be shown and held 2 frames. Rhubarb's 6+3 shapes and Toon Boom Harmony's 8-letter chart are the same Hanna-Barbera-derived set and are fully documented; Adobe Character Animator's set is 11 audio visemes plus 3 silent mouths, but Adobe's own reference page refused the fetch.

### Cited Findings
- (a) Lead: "you'll want to offset the jaw opening one to two frames before the audio is actually heard." — [Pluralsight, Proven Tips for Animating Believable Lip Sync](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- (a) Do not animate every syllable: it "will cause your character's jaw to open and close way more than it needs to. Instead, focus on the most important mouth shapes in the audio and blend over the rest." — [Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- (a) Must-hit shapes and minimum hold: "some of the most important ones to hit properly are when the mouth is closed, like B, M, and P. You can't blend over these"; "hold the 'B' shape for 2 frames and then pop open to 'ut.'" — [Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- (a) "A mouth that's a few frames out of sync with the audio reads as off"; "Hold key mouth shapes a few frames longer than feels natural, since animation reads slower than real speech". (Vendor guide, no direction of offset given.) — [Figma resource library, Lip sync animation](https://www.figma.com/resource-library/lip-sync-animation/)
- (a) Rhubarb Lip Sync: "can use between six and nine different mouth positions. The first six mouth shapes (A-F) are the basic mouth shapes and the absolute minimum ... These six mouth shapes were invented at the Hanna-Barbera studios". Shapes, verbatim summaries: **A** "Closed mouth for the 'P', 'B', and 'M' sounds"; **B** "Slightly open mouth with clenched teeth ... used for most consonants ('K', 'S', 'T', etc.)" and "EE"; **C** "Open mouth ... vowels like 'EH' as in men and 'AE' as in bat"; **D** "Wide open mouth ... 'AA' as in father"; **E** "Slightly rounded mouth ... 'AO' as in off and 'ER' as in bird"; **F** "Puckered lips ... 'UW' as in you, 'OW' as in show, and 'W' as in way"; **G** (optional) "Upper teeth touching the lower lip for 'F' ... and 'V'"; **H** (optional) "long 'L' sounds, with the tongue raised behind the upper teeth"; **X** (optional) "Idle position ... pauses in speech". — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)
- (a) Rhubarb to Preston Blair names: A=MBP, B=etc, C=E, D=AI, E=O, F=U, G=FV, H=L, X=rest. — [Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)
- (a) Rhubarb output: timestamps in seconds at 0.01 s resolution ("truncated to a multiple of 0.01s"); example for "Hi.": `0.00 X / 0.05 D / 0.27 C / 0.31 B / 0.43 X`, i.e. shapes lasting 0.22, 0.04 and 0.12 s. Recognizers: `pocketSphinx` (English only, default) and `phonetic` (language-independent, "usually less precise"). `--extendedShapes` selects which of G, H, X to use. `--dialogFile` supplies the script text for better recognition. — [Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)
- (a) Toon Boom Harmony automatic lip-sync uses "a standard mouth chart in the animation industry": "A: m, b, p, h / B: s, d, j, i, k, t / C: e, a / D: A, E / E: o / F: u, oo / G: f, ph / X: Silence, undetermined sound". "Harmony analyzes the selected sound clips and assigns a lip-sync letter to each frame." — [Toon Boom Harmony 24 docs, About Lip-Sync](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html); [Generating lip-sync detection](https://docs.toonboom.com/help/harmony-24/premium/sound/generate-lip-sync-detection.html)
- (a) Adobe Character Animator, from Adobe's release note as quoted in an Adobe Community thread: "the number of visemes has increased from 10 to 11": "'R' added", "'Th' merged with the existing 'L'", "'Oh–Uh' split into 'Oh' and 'Uh'", "'K' renamed as 'S'". A user's mapping in the same thread (not official): "Ah" = A/E as in "Acid"; "Uh" as in "Under"; "Ee" as in "Eagle"; "W-Oo" as in "Woody"/"United"; "K" is handled by "S", "Th" by "L". — [Adobe Community, "Visemes sound like this"](https://community.adobe.com/questions-571/visemes-sound-like-this-254615)

### Inferences
- At 30 fps use a lead of 2 frames (67 ms; the sourced 1-2 frames at 24 fps is 42-83 ms). Shift only openings; Pluralsight's rule is about the jaw opening, not about every shape.
- Minimum shape length: 2 frames for closed shapes is sourced (24 fps = 83 ms, so 2-3 frames at 30 fps). Rhubarb's own example contains a 0.04 s cue (about 1 frame), so Rhubarb output needs a post-pass that enforces the minimum and never drops A (MBP) or G (FV).
- Rhubarb A-F plus G, H, X and Harmony A-G plus X are the same chart; one set of 8-9 mouth drawings serves both. For Polish narration use Rhubarb's `phonetic` recognizer (PocketSphinx is English-only) or map phonemes from TTS alignment onto this chart directly.
- Adobe's 11 audio visemes implied by the thread: Ah, D, Ee, F, L, M, Oh, R, S, Uh, W-Oo; plus silent Neutral, Smile, Surprised. The list itself is (b): assembled from the release note and a search summary of an Adobe tutorial, not read on Adobe's reference page.

### Gaps
- helpx.adobe.com (Character Animator lip-sync / behaviors reference) refused the fetch; adobe.com/learn rendered no text. The official viseme list, its phoneme mapping and Auto Blink / Breathe default values are unverified.
- The "eighth of a second" lead (AWN, *Inspired 3D*) and the "keep M, S and F for two frames" line could not be verified: awn.com blocks automated fetches. The 1-2 frame rule is the only verified one.
- "Never go from wide open to closed in one frame" and "tongue moves no longer than two frames" from the earlier notes: no readable source.
- No statement from Williams or Blair about lead frames was readable.

---

## 6. Head turn timing, blink on head turn, eyes lead

### Takeaway
Verified: a head turn or any fast head move almost always carries a blink, a regular blink (2/1/3) is the type to use, and in a School of Motion take the head-turn poses are spaced 3 frames apart at 24 fps. South Park's rule set adds "blink before you speak" and "head always turns before the body". No readable source states a total head-turn length or that the eyes lead the head by N frames.

### Cited Findings
- (a) "A head turn (or any fast head movement) would almost always get us to blink." Regular blink use: "Head movement"; long blink use: "Long head movement". — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- (a) Take with a head turn: "insert head turn poses #3 & #4 spaced 3 frames apart. About 33% ease out on the head turn out of #2 ... about 33% ease in on the head turn into #5"; the move into the accent then takes "9 frames @ 24FPS". — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- (a) "we have this very restricted set of rules – very specific things like you blink before you speak and your head always turns before the body". — [Game Informer, South Park animator interview](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)
- (a) Arcs: "when animating a pointing finger ... the fingertip follows a logical arc from one extreme to the next." — [Wikipedia, Twelve basic principles](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)

### Inferences
- 30 fps head turn inside a reaction: about 11 f (9 f x 1.25) with two intermediate poses about 4 f apart, light ease-out/ease-in (about 33 %), blink 2-3 / 1 / 4 centred on the turn.
- Lead order for a turn, combining the two sourced rules: blink starts, head turns, body follows.

### Gaps
- (b) "Eyes lead the head by 2-4 frames": no readable source.
- (b) Total length of a slow head turn (24 f) and the 10-15 f flipbook figure: Tuts+ refused the fetch; unverified.
- (b) Head dip of 2-4 % of head height on the arc: unsourced.

---

## 7. Ones vs twos; stepped timing in cutout shows

### Takeaway
South Park Studios states first-hand that the show is animated on twos at 24 fps. General references agree twos is the default, ones for fast action and for anything that pans every frame, threes for slow moves.

### Cited Findings
- (a) "they move the characters and props every 2 frames (we animate at 24 frames per second), just like most other animated shows." — [South Park Studios FAQ, 10 March 2016](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene)
- (a) "Only very fast movements require 24 drawings per second ... 'on ones'. Most movements can be done with 12 drawings per second—called animating 'on twos'". "Slow movements may be animated on threes or fours." "a character in a panning shot might be animated 'on twos', while everything in the shot is shifted every frame ('on ones') to accomplish a panning effect." "Computer-generated animation is usually animated 'on ones'." — [Wikipedia, Inbetweening](https://en.wikipedia.org/wiki/Inbetweening)
- (a) On 2s "is the most common type of animation ... best for doing simple everyday motions"; on 1s "most often in action sequences or any fast motion"; on 3s (8 drawings/s) "good for slow scenes but is also often used in anime"; "You can mix these differing timing as needed". — [iD Tech](https://www.idtech.com/blog/what-does-animating-on-ones-twos-and-threes-mean)

### Inferences
- South Park's rate is 12 poses per second. At 30 fps the nearest stepped rates are 15 poses/s (hold 2 frames) or 10 poses/s (hold 3 frames); 12/s cannot be hit evenly at 30 fps (it needs a 2-3-2-3 pattern).
- Sourced mixing rule for code: step the character's pose evaluation, but keep camera moves and pans on ones.

### Gaps
- The Richard Williams quote ("twos for normal actions, ones for very fast actions") was not found on any page I read; the idea is confirmed by Wikipedia and iD Tech but the attribution to Williams is unverified.
- No readable Toon Boom page on stepped versus interpolated timing in Harmony cutout productions.

---

## 8. Spring / damper follow-through: formulas, Remotion defaults, overshoot

### Takeaway
Remotion's `spring()` defaults (mass 1, damping 10, stiffness 100, overshootClamping false) are confirmed in docs and source. That is damping ratio 0.5; the source's closed form gives a peak of 1.163 (16.3 % overshoot) at frame 11 at 30 fps, back within 0.5 % by frame 28. Remotion's code has no over-damped branch: any damping ratio of 1 or more uses the critically damped formula. Holden's article gives exact frame-rate-independent springs parameterised by half-life and frequency or damping ratio.

### Cited Findings
- (a) Remotion defaults: `damping: 10, mass: 1, stiffness: 100, overshootClamping: false`. Docs: mass "Default: 1 ... If you reduce the mass, the animation becomes faster!"; damping "Default: 10"; stiffness "Default: 100"; "To disable the default bounce, increase the damping parameter."; `to`: "spring animations may overshoot the target a bit, before they bounce back". — [Remotion source, spring-utils.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/spring-utils.ts); [Remotion docs, spring()](https://www.remotion.dev/docs/spring)
- (a) Remotion formulas (source): `zeta = c / (2 * Math.sqrt(k * m))`; `omega0 = Math.sqrt(k / m)`; `omega1 = omega0 * Math.sqrt(1 - zeta ** 2)`; under-damped position `toValue - exp(-zeta*omega0*t) * (sin(omega1*t) * ((v0 + zeta*omega0*x0) / omega1) + x0 * cos(omega1*t))`; critically damped position `toValue - exp(-omega0*t) * (x0 + (v0 + omega0*x0) * t)`; selection is `zeta < 1 ? underDampedPosition : criticallyDampedPosition`. Time per frame is `(f / fps) * 1000` ms, advanced frame by frame from frame 0, so the result is a pure function of frame. — [spring-utils.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/spring-utils.ts)
- (a) `overshootClamping`: "if the animation goes over to, it returns the value of to" (source: `Math.min(spr.current, 1)`). `durationInFrames`: "Stretches the animation curve so it is exactly as long as you specify." `durationRestThreshold` example: 0.001 with 30 frames means 99.9 % reached after 30 frames. `delay`: "frames 0-24 will return the initial value" for delay 25. Order: stretch, then reverse, then delay. — [Remotion docs, spring()](https://www.remotion.dev/docs/spring); [spring/index.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/index.ts)
- (a) `measureSpring()`: threshold "Default: 0.005. 0.01 means that the animation is finished when it always stays within 1% of the to value"; the docs example with `damping: 200` at 30 fps returns 23. "Theoretically, a spring animation never ends." — [Remotion docs, measureSpring()](https://www.remotion.dev/docs/measure-spring)
- (a) Remotion `Easing`: `back()` "goes slightly back before moving forward"; `elastic(bounciness)` "Default bounciness is 1, which overshoots a little bit once. 0 bounciness doesn't overshoot at all"; `bezier()`; `in()`, `out()`, `inOut()` modifiers; `Easing.spring(config?)` (v4.0.476) "Creates a spring easing function for interpolate()" and "is measured as if it takes 30 frames". — [Remotion docs, Easing](https://www.remotion.dev/docs/easing)
- (a) Holden, exact damper: `lerp(x, g, 1.0f - expf(-(0.69314718056f * dt) / (halflife + eps)))`, where half-life is the time to cover half the remaining distance. — [The Orange Duck, Spring-It-On: The Game Developer's Spring-Roll-Call](https://theorangeduck.com/page/spring-roll-call)
- (a) Holden, exact spring-damper (unit mass, stiffness `s`, damping `d`, goal `g`, goal velocity `q`): `c = g + (d*q)/s`, `y = d/2`. Under-damped (`s - d*d/4 > 0`): `w = sqrt(s - d*d/4)`, `x = j*exp(-y*dt)*cos(w*dt + p) + c`. Critically damped: `j0 = x - c; j1 = v + j0*y; x = exp(-y*dt)*(j0 + j1*dt) + c`. Over-damped: sum of two exponentials `j0*exp(-y0*dt) + j1*exp(-y1*dt) + c`. — [The Orange Duck](https://theorangeduck.com/page/spring-roll-call)
- (a) Holden, friendlier parameters: `halflife_to_damping = (4 * 0.69314718056) / halflife` ("a bit of a fudge factor"); `frequency_to_stiffness = (2*pi*frequency)^2`; damping ratio `r = d / (2*sqrt(s))`, "a value of 1 means a critically damped spring, a value < 1 means an under-damped spring"; `damping_ratio_to_stiffness = (damping / (ratio*2))^2`. Caveat: "the position will not be exactly half way toward the goal in halflife time". — [The Orange Duck](https://theorangeduck.com/page/spring-roll-call)
- (a) Holden also describes a critical spring (fastest approach with no oscillation, fewest parameters), a "double spring" for an S-shaped start, a "timed spring", and inertialization (fading out an offset between two animation streams). — [The Orange Duck](https://theorangeduck.com/page/spring-roll-call)

### Inferences
Computed by me from the Remotion source formulas (step response from rest, mass 1, stiffness 100), not stated on any page:

| damping | zeta | peak value | peak frame @30 fps | peak frame @24 fps | within 0.5 % from frame (30 / 24 fps) |
|---|---|---|---|---|---|
| 10 (default) | 0.50 | 1.163 (16.3 %) | 11 | 9 | 28 / 23 |
| 12 | 0.60 | 1.095 (9.5 %) | 12 | 9 | 28 / 22 |
| 15 | 0.75 | 1.028 (2.8 %) | 14 | 11 | 22 / 18 |
| 20 and above | 1 or more | no overshoot | - | - | 23 / 18 |

- My 23-frame result for damping 200 at 30 fps equals the number in Remotion's `measureSpring` docs, which checks the reimplementation.
- Because Remotion has no over-damped branch, damping 20, 50 and 200 all give the identical curve at stiffness 100 and mass 1. To make a no-bounce spring slower or faster, change stiffness or mass (or use `durationInFrames`), not damping.
- Default spring first 12 frames at 30 fps: 0, 0.05, 0.17, 0.34, 0.52, 0.70, 0.85, 0.97, 1.07, 1.12, 1.16, 1.16.
- For follow-through on hair or accessories, Holden's half-life plus damping-ratio parameterisation is easier to tune than Remotion's mass/damping/stiffness: half-life sets how fast it settles, ratio sets bounciness, and the closed forms are exact for any dt, so sampling at frame/30 is deterministic.

### Gaps
- (b) The Penner "back" constant 1.70158 and its "10 % overshoot", the bezier presets `(0.175, 0.885, 0.32, 1.275)` and `(0.34, 1.56, 0.64, 1)`: not re-checked on any page in this pass. Remotion's Easing page does not state the default `back()` constant.
- No animation-instructor source ties a damping ratio to a body part; the "zeta 0.6-0.8 for body, 0.3-0.5 for hair" guidance remains a recommendation.

---

## 9. Co-speech gesture timing

### Takeaway
A readable primary study of lecture-style speech found 83.1 % of gesture strokes overlap a pitch-accented syllable. A conference abstract by Bosker summarises the literature as: beat-gesture apex aligns with the pitch peak of the stressed syllable with mean asynchrony near zero but a standard deviation above 400 ms. No readable paper gives a fixed lead in milliseconds.

### Cited Findings
- (a) In 20 minutes of academic-lecture speech with 1,334 stroke-defined gestures, "the proportion of strokes in gestures perceived as Non-Referential ... that overlap in time with accented syllables is very high: 83.1%"; alignment was defined as "any degree of overlap between ... an accented syllable and ... the gestural stroke". 94.6 % of the gestures were non-referential (beat-like, not depicting anything). 17 % of strokes fell on unaccented speech, and "many pitch-accented syllables are not accompanied by a co-speech gesture." — [Shattuck-Hufnagel & Ren 2018, Frontiers in Psychology](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full)
- (a) Only 32 % of perceived gesture groups (138 of 431) were judged "beat-like"; 51.9 % of gesture groups fell within a single full intonational phrase. — [Shattuck-Hufnagel & Ren 2018](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full)
- (a) "the apex of beat gestures tends to be aligned to the pitch peak of stressed syllables (Leonard & Cummins 2011). However, although the average asynchrony between apex and pitch peak approximates zero, the standard deviation is reported to be greater than 400 ms (Pouw & Dixon 2019)". Speakers differ: "Talker A is generally 'late', but B is generally 'early'". In Mandarin and Cantonese gestures time "to vowel onsets instead". — [Bosker, DGfS 2026 abstract (PDF)](https://www.uni-trier.de/fileadmin/fb2/DGF/AGs/AG01/DGfS2026_AG1_01_Bosker.pdf)
- (a) Head nods in Catalan: "the most prominent part of gestures typically being aligned with prosodically prominent syllables"; "the speech-anchoring site for the gesture peak (or apex) depends both on the location of the accented syllable and the distance to the upcoming intonational phrase boundary"; the left edge of the focused word "determines where the interval of gesture prominence starts". — [Esteve-Gibert et al. 2017, JASA (UPF repository PDF)](https://repositori.upf.edu/server/api/core/bitstreams/35c60503-71f3-45ff-acb1-115509e6309b/content)

### Inferences
- Codeable rule with sourced backing: put the stroke so that it overlaps the stressed syllable of the emphasised word, apex on the syllable's pitch peak (use the vowel midpoint from TTS alignment), mean offset zero. A jitter of a frame or two is harmless given the natural spread.
- Start the preparation no earlier than the start of the emphasised word (head-nod finding), and do not gesture on every accent: the lecture data show many accents without gestures.
- Polish has fixed penultimate stress, so the "stressed syllable" is computable from syllable counts without a pitch tracker. This is my reasoning, not from a source.

### Gaps
- Leonard & Cummins 2011 and Pouw & Dixon 2019 were read only as cited in the Bosker abstract, not directly.
- (b) "Gesture onset leads speech by about 0.2 s" from the earlier notes: no readable source.
- No study of animated presenters or of Polish was found.

---

## 10. First-hand statements from Kurzgesagt, TED-Ed and South Park

### Takeaway
South Park has published concrete rules (twos at 24 fps, about 10 animators, Maya, scanned construction-paper textures; blink before speaking, head before body). Kurzgesagt's own site states only the pipeline and that the voiceover sets the animation timing. TED-Ed publishes behind-the-scenes lessons but no timing rules in readable text.

### Cited Findings
- (a) Kurzgesagt, own site: "His voiceover provides the timing for the animation team, who bring scenes and characters to life through meticulous handiwork. We combine classic 2D flat animation with 3D elements – whatever is needed to make our puppets dance and planets turn." Illustration uses "vector illustration, pixel-based illustration and infographics"; trademark is "quirky and relatable characters". — [kurzgesagt.org, About our YouTube channel](https://kurzgesagt.org/youtube/)
- (a) Secondary write-up of Kurzgesagt's own video "How to Make a Kurzgesagt Video in 1200 Hours": illustration in Adobe Illustrator, "8 to 12 weeks with two to three illustrators"; animation in "Adobe After Effects and CINEMA 4D", "eight to twelve weeks with two to three animators"; a video of "about 9 minutes" can reach 1200 hours. — [GIGAZINE](https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/)
- (a) South Park Studios: "most of the animation is done in Maya"; the pilot's construction paper "was scanned into a computer database"; "All the animation is done by our team of animators (about 10 people) and they move the characters and props every 2 frames (we animate at 24 frames per second)"; the pilot "took over 3 months to complete". — [South Park Studios FAQ](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene)
- (a) South Park animator interview: "Oh, it's exactly like stop-motion. ... It's almost the exact same process as stop motion, it's just done digitally."; "Traditional 2D animators do the best with the South Park style"; rules "like you blink before you speak and your head always turns before the body". — [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)
- (a) Wikipedia: episodes after the pilot are made "primarily [with] Autodesk Maya"; early seasons used CorelDRAW and PowerAnimator, Maya from season five; "episodes are typically completed in one week" with a staff of about 70. — [Wikipedia, South Park](https://en.wikipedia.org/wiki/South_Park)
- (a) TED-Ed publishes a behind-the-scenes lesson with educator George Zaidan, animation director Biljana Labovic and animator Lisa LaBracio, and an "Animation basics: The art of timing and spacing" lesson; the pages contain only the video description, no rules in text. — [TED-Ed, Making a TED-Ed Lesson: Animation](https://ed.ted.com/lessons/making-a-ted-ed-lesson-animation)

### Inferences
- The only studio rule set that is both first-hand and specific enough to code is South Park's: 12 poses/s, blink before each line, head leads body, stop-motion-style pose replacement instead of tweening.
- Kurzgesagt's statement that the voiceover provides the timing supports driving all acting beats from narration timestamps.

### Gaps
- Kurzgesagt's "every single thing that's moving on-screen has been moved manually" quote, rigging details, frame rate and easing conventions: not on kurzgesagt.org and not in the GIGAZINE text I read; unverified. The video itself was not transcribed.
- TED-Ed's videos were not transcribed; no first-hand TED-Ed timing rule was found.
- The "six days per episode" claim was not re-checked beyond Wikipedia's "one week".

---

## 11. Status of every number in the earlier notes

### Takeaway
Of the earlier numbers, the blink, eye-dart, take-timing, lip-sync lead, Remotion and South Park figures are now confirmed or corrected from pages read in full. Everything about per-part delays, overshoot percentages, dead-hold limits, breathing rates, idle amplitudes and gesture phase lengths is still the earlier researcher's recommendation with no source.

### Cited Findings
**Confirmed (read on the page)**
- Fast blink 2 close / 3 open; long blink 3 / 2 / 4. — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- Eye darts "one or two frames - rarely three"; pop with a one-frame cushion; ideally no in-betweens. — [Escape Studios](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html); [Animation Apprentice](https://www.animationapprentice.org/blog/how-to-animate-eye-darts.html)
- Change of gaze target 3-4 frames. — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- Take: 4-frame anticipation; head-turn poses 3 frames apart. — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- Lip-sync lead of 1-2 frames; hold "B" 2 frames; do not pose every syllable. — [Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- Remotion defaults mass 1, damping 10, stiffness 100, overshootClamping false; measureSpring threshold 0.005; damping 200 at 30 fps gives 23 frames. — [Remotion docs](https://www.remotion.dev/docs/measure-spring)
- South Park: Maya, scanned construction paper, "exactly like stop-motion", blink before speaking. — [South Park Studios FAQ](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene); [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)
- Twos = 12 drawings/s as the default, ones for fast action, ones for pans. — [Wikipedia, Inbetweening](https://en.wikipedia.org/wiki/Inbetweening)
- Gesture stroke aligns with the pitch-accented syllable. — [Shattuck-Hufnagel & Ren 2018](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full)
- Kurzgesagt: After Effects, two to three animators, eight to twelve weeks, about 1200 hours for about 9 minutes (secondary write-up). — [GIGAZINE](https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/)

**Corrected**
- Normal blink: earlier "2 close / 0-1 closed / 3 open" becomes exactly 2 / 1 / 3 (the 2 / 0 / 3 version is the *fast* blink). Direction conflict resolved in favour of fast close, slow open. — [Bloop](https://www.bloopanimation.com/blinking-animation/)
- The "3 frames: start, transitional, end" dart description belongs to Bloop, and Lango's "2 frames" is the same thing counted without the start pose; there is no real conflict between "2" and "3". — [Keith Lango](https://keithlango.blogspot.com/2005/12/saccadic-eye-movement.html)
- "Main move: poses 3 f apart" was only the head-turn sub-poses; the sourced move from anticipation to accent is 7 frames (9 with a head turn), or 1 frame for a pop, and the settle is 7 frames. — [School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)
- "Whether South Park animates on twos ... was not confirmed": it is confirmed, twos at 24 fps. — [South Park Studios FAQ](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene)
- Remotion default overshoot "about 16 %, peak about frame 11": confirmed by computation from the source formula as 16.3 % at frame 11 (30 fps). Added correction: damping ratios above 1 are computed with the critical formula, so raising damping past the critical value changes nothing. — [spring-utils.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/spring-utils.ts)
- Blink interval "2-6 s": the sourced physiological range is 2-10 s, about 17 per minute, fewer when concentrating. — [Wikipedia, Blinking](https://en.wikipedia.org/wiki/Blinking)
- theorangeduck.com "could not be reached": now read; half-life, frequency and damping-ratio formulas are in section 8. — [The Orange Duck](https://theorangeduck.com/page/spring-roll-call)
- Gesture apex "1-2 frames before the stressed syllable": the literature summary says mean asynchrony is about zero with a very wide spread, so aim at the syllable itself. — [Bosker abstract](https://www.uni-trier.de/fileadmin/fb2/DGF/AGs/AG01/DGfS2026_AG1_01_Bosker.pdf)

### Inferences
**Still unverified (b), keep only as tunable defaults**
- Animation Mentor claims: "3–5 frames down, 2–4 to open" blink; overshoot hold / ease-in hold; offsetting joints "a couple of frames"; twinning definition; breathing wave from belly upward; hand-gesture advice.
- Lip-sync: 1/8 s lead; "M, S, F for two frames"; no open-to-closed in one frame; tongue moves max two frames; the 8-12 viseme reduction list; 10-15 shapes/s ceiling.
- Adobe Character Animator: official viseme list and mapping, Breathe 95-110 % example, Auto Blink parameters.
- All per-part delays (torso 1, head 2-3, forearm 3, hand 4-5, hair 4-8 f), "1-2 f per joint", total spread 4-8 f, arm twin offset 2-3 f at 85-90 % amplitude.
- Anticipation amplitude 10-25 %; overshoot 5-15 % peaking 2-3 f after arrival; settle 6-10 f light and 12-18 f heavy; smear 2-3 f at 115-130 % stretch; squash 3-8 % / 15-25 %.
- Dead-hold limit 8-12 f; moving-hold drift 2-4 %; "one third moving, two thirds holding".
- Head turn: 24 f slow turn, 10-15 f flipbook, eyes fully closed at mid-turn, eyes lead by 2-4 f, 2-4 % dip.
- Easing constants: 1.70158 and "10 % overshoot", both cubic-bezier presets, the spring cheat-sheet rows other than the Remotion default.
- Breathing 0.25 Hz with 40/60 inhale/exhale, all idle-noise amplitudes, weight-shift interval, look-at gains, hold between darts 8-40 f, double-blink probability.
- Gesture phases (prep 5-8 f, stroke 3-5 f, retract 8-12 f), accent density, gesture onset lead of about 0.2 s.
- Walk cycle 12 f per step at 24 fps.
- Richard Williams attribution for the ones/twos rule; any number attributed to Williams, Blair, AnimSchool, 11 Second Club or Aaron Blaise.
- Kurzgesagt "moved manually" quote and the 60 fps Skillshare statement.

### Gaps
- To close the remaining gaps the session network would need working access to animationmentor.com, helpx.adobe.com, awn.com and design.tutsplus.com (all reachable by DNS now, but they reject automated clients), or the user would need to paste the relevant passages. Williams' and Blair's books would have to be consulted in print.
