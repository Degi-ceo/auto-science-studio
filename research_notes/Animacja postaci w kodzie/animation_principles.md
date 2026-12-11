# Classic animation principles applied to limited / cutout 2D animation, implemented procedurally (30 fps, frame-deterministic)

> **Read this first — evidence quality.** Direct page fetches were blocked in this session (animationmentor.com, pluralsight.com, theorangeduck.com, learn.toonboom.com, adobe.com, anim.works all failed DNS resolution as outside the allowed network). Every item under "Cited Findings" therefore comes from **web-search result summaries/snippets, not from reading the full page**. Where the search summary did not say which page a sentence came from, I list the candidate URL and mark it "(attribution from search summary)". No primary text of Williams' *Animator's Survival Kit*, Thomas & Johnston's *Illusion of Life*, or Preston Blair was reachable; nothing below is quoted from those books.
> Everything under "Inferences" is my own synthesis: frame counts converted to 30 fps (24 fps value x 1.25), recommended defaults, formulas and code. The math (spring closed forms, overshoot percentages) I computed myself; none of it was rendered or tested in this project. Treat the inference tables as starting values to tune by eye.

---

## 1. The 12 principles — which matter most for cutout/limited animation, and how each maps to rig transforms

### Takeaway
For a rigged cutout puppet the drawing-dependent principles (solid drawing, straight-ahead) mostly drop out, and quality comes from timing, slow-in/slow-out, anticipation, follow-through/overlap, arcs, and staging, all of which are expressible as rotate/translate/scale curves per rig part. The explicitly documented failure of cutout work is the puppet being "stuck in one pose", and of tweened work being "floaty / tweeny".

### Cited Findings
- The principles come from Ollie Johnston and Frank Thomas's 1981 book *The Illusion of Life: Disney Animation*. — [Wikipedia, Twelve basic principles of animation](https://en.wikipedia.com/wiki/Timing_(animation))
- Squash and stretch exists to give "a sense of weight and flexibility"; staging directs the audience's attention and is akin to staging in theatre and film; anticipation is the preparation before the action; secondary action supplements the primary movement without distracting from it; appeal is the twelfth principle. — [Wikipedia](https://en.wikipedia.com/wiki/Timing_(animation)) (search summary; the summary could not confirm the definitions of arcs, slow in/out, timing, exaggeration)
- A cutout rig is "a template where all movable parts are broken down into different layers, and arranged in a hierarchy"; Toon Boom recommends a parent peg per drawing layer; bone deformers deform a drawing "to make it look articulated". — [Toon Boom Harmony docs, How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html); [How to Use Deformers](https://docs.toonboom.com/help/harmony-24/advanced/getting-started/deformation.html)
- A production team using Harmony rigs says that when cutout animation is static "because it's stuck in one pose, that is definitely noticeable". — [Toon Boom interview, Floyd County Productions](https://toonboom.com/?p=11015)
- Overused computer tweens produce "floaty, amateurish animation often derided as 'tweeny' or 'Flashy'", while properly used tweens save time and can look as good as hand work. — [Foundation Flash Cartoon Animation, ch. 7 (O'Reilly)](https://www.oreilly.com/library/view/foundation-flash-cartoon/9781590599129/Chapter07.html) (attribution from search summary)
- Overlap: "not everything in an action ... will move (or stop) at the same time"; follow-through: as one part stops, another "might overlap or follow through the main action, slowly settling to a stop". Heavier objects drag farther behind; the lighter the object, the smaller the drag and the quicker the stop. — [Wikipedia, Follow through and overlapping action](https://Www.wikipedia.org/wiki/Follow_through_and_overlapping_action); [Tony White's Animator's Notebook, ch. 10 (O'Reilly)](https://www.oreilly.com/library/view/tony-whites-animators/9780240813073/xhtml/18_Chapter10.xhtml); [UIC notes on Follow Through and Overlapping Action](https://www.evl.uic.edu/ralph/508S99/follow.html) (attribution from search summary)
- Many actions go slightly past their final position and then ease/settle back, paired with an anticipation before the action. — [Lynda, 21 Foundations of Animation: Overshoot & settle](https://origin-www.lynda.com/3D-Animation-tutorials/Overshoot-settle/2811343/2923305-4.html)
- Head turns should follow a soft arc, not a straight line. — [Tuts+, How to Animate a Head Turn](https://design.tutsplus.com/tutorials/animation-for-beginners-how-to animate-a-head-turn--cms-26487)

### Inferences
Ranking for a code-driven cutout host (my judgement, built on the findings above), with the transform that expresses each:

| Rank | Principle | Rig expression (deterministic) |
|---|---|---|
| 1 | Timing (incl. holds) | Segment list per part: `{startFrame, durFrames, fromPose, toPose, ease}`; most frames should be holds or moving holds, transitions short (4–10 f at 30 fps). |
| 2 | Slow in / slow out | Non-linear ease on every segment; never linear except for constant-speed mechanical things. |
| 3 | Anticipation | Extra key before the move: 10–25 % of the move amplitude in the opposite direction (rotate back, translate down, scaleY < 1). |
| 4 | Follow-through / overlap | Per-part frame delay (`pose(f - delay)`) plus per-part overshoot amount; or a spring driven by the parent. |
| 5 | Arcs | Never lerp x and y of a hand/head with the same ease in a straight line: rotate around the parent joint, or add a perpendicular offset `sin(pi*t) * arcHeight` to translations (head dips 2–4 % of head height mid-turn). |
| 6 | Staging | One idea per shot; silhouette of the gesture clear of the body; only one thing "leading" at a time; dim/still the rest. In 1080x1920 keep the host's gesture hand inside the safe middle band. |
| 7 | Squash & stretch | `scaleY = s`, `scaleX = 1/s` (area-preserving) on body/head, pivot at feet or neck; 3–8 % for acting, up to 15–25 % for cartoon pops; 1–3 frames only. |
| 8 | Exaggeration | Push key poses 20–30 % further than feels right at design time; cutout loses subtlety. |
| 9 | Secondary action | Blinks, eye darts, breathing, hair/accessory dangle, layered on top and lower amplitude than the primary. |
| 10 | Appeal / solid drawing | Asset-design problem (clear silhouette, asymmetry), not an animation-code problem. |
| 11 | Pose-to-pose vs straight-ahead | Code is inherently pose-to-pose; straight-ahead only appears as simulated springs/noise. |

- "Volume" in squash/stretch: with a pure 2D scale the constraint is `scaleX * scaleY = 1`.

### Gaps
- No source reached that discusses the 12 principles specifically for cutout rigs; the mapping table is my synthesis.
- Could not open the Toon Boom Learn "animation principles" modules (learn.toonboom.com blocked).

---

## 2. Typical frame counts (24 / 30 fps): anticipation, action, overshoot, settle, blink, head turn, eye dart, gesture, holds

### Takeaway
Reachable sources give firm numbers only for blinks (about 2 f close, 0–2 f closed, 3–4 f open at 24 fps), eye darts (1–3 f, usually 2), and a few worked examples (4 f anticipation, 3 f pose spacing, 2 f contact + 12+ f settle for heavy impacts, 24 f for a slow head turn). No source gave a number of frames after which a dead hold needs a moving hold; that must be judged by playback.

### Cited Findings
- Blink, fast: closing lids 2 frames, opening lids 3 frames. Blink, long: 3 frames to close, 2 frames held shut, 4 frames to open. — [Bloop Animation, How to Animate Blinks and Eye Movement](https://www.bloopanimation.com/blinking-animation/)
- "Most blinks take 3–5 frames down, a brief hold, and 2–4 frames to open"; vary blink speed with emotion (slower for fatigue/sadness, quicker for excitement/nerves). — [Animation Mentor, Animate Blinks & Eye Movement](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/) (search summary). Note this **conflicts in direction** with Bloop (which opens slower than it closes) and with a Clip Studio tutorial describing "open slow, close fast" with one half-closed in-between — [Clip Studio Tips](https://tips.clip-studio.com/en-us/articles/6096).
- A community timing guide lists blink as 2–4 frames total, advises holding key poses 2–4 frames longer with a slower ease-out so actions settle, and gives heavy impacts 2 frames of contact and 12+ frames of settle. Community playbook, not a production standard. — [playbooks.com timing-mastery skill](https://playbooks.com/skills/dylantarre/animation-principles/timing-mastery) (attribution from search summary)
- Eye darts are "typically two frames", "rarely" three; another guide says 2–3 frames with about 80 % of the movement in one frame; another: 3 frames (start, one transitional, end), with a large left-to-right shift taking 3–4 frames. Method: pop from one pose to the other with a one-frame cushion into the final pose; ideally no in-betweens. Keep darts frequent; add a blink on very large eye shifts; keep darts small or they look detached from the body. — [Escape Studios, How to Animate Eye Darts](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html); [Animation Apprentice](https://www.animationapprentice.org/blog/how-to-animate-eye-darts.html); [80.lv](https://80.lv/articles/learn-how-to-make-eyes-dart-in-animation); [Keith Lango, Saccadic eye movement](https://keithlango.blogspot.com/2005/12/saccadic-eye-movement.html) (the summary did not attribute each number to a specific one of these pages)
- Head turn: eyes fully closed at the middle pose of the turn; a blink can cover the change of eye direction (flexible rule); an eye blink before a head turn is an example of anticipation. One course example uses a one-second (24-frame) head turn; a flipbook exercise suggests 10–15 frames. — [Tuts+ head turn](https://design.tutsplus.com/tutorials/animation-for-beginners-how-to animate-a-head-turn--cms-26487); [Lynda, Head turns](https://www.lynda.com/Animation-tutorials/Head-turns-head-motion/134617/159448-4.html); [Animation Mentor, Anticipation](https://animationmentor.com/blog/anticipation-the-12-basic-principles-of-animation/); [DIY.org](https://www.diy.org/challenges/animate-a-head-turn---part-2)
- A "take" (double take) breakdown uses a 4-frame anticipation at 24 fps before the accent, with head-turn poses spaced 3 frames apart. — [School of Motion, How to Animate Character Takes](https://schoolofmotion.com/blog/how-to-animate-character-takes)
- At 24 fps a keyframe often falls every 6 frames in a timing chart guide. — [Payhip, Animation Timing Charts / 24 FPS](https://payhip.com/b/oQUHF) (attribution from search summary)
- Moving hold: a way to keep a character on a key pose for a long stretch without a dead look; eyes alone can keep a nearly frozen body alive; two approaches are an overshoot hold and a long ease-in hold. — [Animation Mentor, Why all animators need to master the moving hold](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold)
- Holding a single drawing freezes every part at the same moment (a "parking spot" hold); the pose itself should carry the moment. — [anim.works, Art of the Hold](https://anim.works/?p=25924)
- South Park's digital cutout process has strict house rules, e.g. characters blink before speaking. — [Game Informer, The secrets behind South Park's painstaking animation](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)

### Inferences
Working defaults at 30 fps (24 fps numbers x 1.25, rounded; where no source exists the value is my recommendation and marked R):

| Action | 24 fps | 30 fps default | Notes |
|---|---|---|---|
| Blink, normal | 2 close / 0–1 closed / 3 open | 2 close / 1–2 closed / 3–4 open (6–8 f total) | Asymmetric. With swap-art lids: open, half, closed, closed, half, open-ish, open. |
| Blink, slow/tired | 3 / 2 / 4 | 4 / 3 / 5 | From Bloop "long blink". |
| Blink interval | not sourced | R: random 60–180 f (2–6 s), never periodic; force one on head turns, big eye shifts, and just before a line starts | South Park "blink before speaking" supports the last rule. |
| Eye dart | 1–3 (usually 2) | 2 f (80 % of travel on frame 1, cushion on frame 2); 3–4 f for full left-right | Stepped, not eased. |
| Hold between darts | not sourced | R: 8–40 f, randomised | |
| Anticipation (gesture, take) | 4 | 4–6 f, 10–25 % amplitude opposite | R for amplitude. |
| Main move (gesture, pose change) | poses 3 f apart in a take | 4–8 f (snappy), 8–12 f (normal) | R; anything over ~15 f reads as floaty for a small cartoon host. |
| Overshoot | not sourced | R: peak 2–3 f after arrival, 5–15 % past target | |
| Settle | 12+ for heavy impacts | 6–10 f light parts, 12–18 f heavy/body | |
| Head turn, snappy | 10–15 | 8–12 f, blink closed on middle frames, 2–4 % dip arc | Slow/thoughtful turn: 24–30 f. |
| Pop/"smear" pose change | not sourced | R: 2–3 f with 1 stretched in-between frame (scale 115–130 % along the motion direction), then 6–10 f settle | |
| Dead hold limit | not sourced | R: no more than 8–12 f (about 0.3–0.4 s) of zero change on the whole character; eyes/breath/drift must continue | See moving hold below. |

- Moving-hold recipe (from the AM "overshoot hold" / "ease-in hold" idea): after arriving at pose P, keep drifting 2–4 % further in the direction of travel over the entire hold (e.g. `rot = P + 0.03*delta*easeOutCubic(holdT)`), plus breathing and eye life. In a 1.5–4 s shot this usually means: 1 pose change in the first 12–15 frames, then a moving hold to the cut, optionally one accent gesture.
- Budget check for a 2 s (60 f) shot: 5 f antic + 7 f move + 10 f settle = 22 f of "action", 38 f of moving hold. That ratio (roughly one third moving, two thirds holding) is the limited-animation look.

### Gaps
- No reachable source states how long a held pose may last before it reads as dead; the 8–12 f figure is my recommendation.
- No sourced frame counts for anticipation/overshoot/settle as a general table (only isolated examples). Williams' and Blair's own charts could not be accessed.
- Human blink rate/duration physiology was not sourced in this session.
- The two blink sources disagree on whether close or open is the slower half; I chose fast-close/slow-open (Bloop, Clip Studio) as the default.

---

## 3. Pose-to-pose: key poses, breakdowns, and per-part offsets ("offset keys")

### Takeaway
The documented technique is to animate the main action first, then shift the keys of appendages later in time, progressively down the chain, so each section "responds in turn to the movement's energy"; heavier parts lag more and lighter parts stop sooner. Sources reached give the method but no canonical per-part delay values, so the table below is a recommended starting point.

### Cited Findings
- Offset technique: select tail/appendage controls and offset them behind the main action, shifting keys to gradually offset groups of controls so each section responds in turn. — [Animation Mentor (overlap tutorial)](https://www.animationmentor.com/?p=87279) (search summary)
- You can either offset the keyframes in time or rotate the curve handles to delay the extreme poses. — [CG Cookie, Delaying Keyframes](https://cgcookie.com/community/20795-delaying-keyframes)
- Heavier objects drag farther behind; lighter ones have smaller drag and stop quicker. — [Tony White's Animator's Notebook ch. 10](https://www.oreilly.com/library/view/tony-whites-animators/9780240813073/xhtml/18_Chapter10.xhtml) / [UIC notes](https://www.evl.uic.edu/ralph/508S99/follow.html) (attribution from search summary)
- Traditional pipeline: lead artists draw the key moments, juniors the in-betweens; "tweens [are] the frames between your keys and breakdowns, coldly calculated by the computer". — [Foundation Flash Cartoon Animation ch. 7](https://www.oreilly.com/library/view/foundation-flash-cartoon/9781590599129/Chapter07.html); [Adobe Animate, Animation basics](https://helpx.adobe.com/ie/animate/using/animation-basics.html)
- Twinning is defined as "a lacking of correct overlap and contrast"; fix by breaking symmetry between hands and using offset timing. — [Animation Mentor, twinning article (Shawn Kelly)](https://animationmentor.com/?p=3848); [Animation Mentor, How to Animate Hand Gestures](https://www.animationmentor.com/blog/tutorial-how-to-animate-hand-gestures/) (search summary)

### Inferences
Data model that reproduces the hand workflow deterministically:

```ts
type Pose = Record<PartId, {rot:number; x:number; y:number; sx:number; sy:number}>;
type Beat = { frame:number; pose:Pose; dur:number; ease:EaseId;
              antic?:{frames:number; amount:number};      // fraction of delta, opposite direction
              overshoot?:{amount:number; settle:number};  // fraction of delta, settle frames
              breakdown?:{t:number; pose:Partial<Pose>} }; // optional mid pose (arc / favouring)
// evaluation for one part:
value(part, f) = evalTrack(part, f - delay[part]) // offset keys = time shift
```

Recommended per-part delays at 30 fps relative to the lead (hips/torso lead for body moves; hand may lead for a pointing gesture, then reverse the order). R = my recommendation:

| Part | Delay (frames) | Extra overshoot vs torso | Settle |
|---|---|---|---|
| Hips / root | 0 | 1x | 8–10 f |
| Torso / chest | 1 | 1x | 8–10 f |
| Head | 2–3 | 1.2x | 10 f |
| Upper arm | 1–2 | 1x | 8 f |
| Forearm | 3 | 1.3x | 8 f |
| Hand | 4–5 | 1.5x | 8–10 f |
| Hair / ears / antenna / tie | 4–8 | 2–3x (spring, zeta 0.3–0.5) | 15–25 f |
| Eyes | **lead** by 2–4 f | none (stepped) | — |
| Brows | lead body by 1–2 f | small | 4 f |

- Rule of thumb: add 1–2 frames per joint down a chain; total spread of a pose change should be about 4–8 frames. Less reads as robotic "everything at once"; more reads as rubbery.
- Breakdown: do not place the breakdown at the 50 % lerp. Favour one pose (t = 0.3 or 0.7) and displace it off the straight line (arc), e.g. head dips, hand drops; wrist "drag" = hand rotation lags opposite to travel by 10–20 degrees at the breakdown and flips at arrival.
- Anti-twinning in code: for two-arm gestures give the second arm a 2–3 f delay, 85–90 % amplitude, and a different end rotation by 5–10 degrees; tilt head and shoulders in opposite directions (contrapposto) in every key pose.
- Determinism: time-shift offsets are pure functions of frame. Clamp `f - delay` at beat boundaries so a delayed part still finishes before the shot cut (or let delay shrink to 0 over the last 6 frames).

### Gaps
- No reachable source provides numeric per-part delays; the table is a recommendation to tune.
- Could not read the full Animation Mentor overlap tutorial (host blocked).

---

## 4. Easing: curves, springs, overshoot values; ones/twos/threes vs smooth interpolation

### Takeaway
Sourced constants: Penner "back" overshoot constant 1.70158 gives about 10 % overshoot; the common CSS approximations are `cubic-bezier(0.175, 0.885, 0.32, 1.275)` (Flutter's easeOutBack) and `cubic-bezier(0.34, 1.56, 0.64, 1)`; Remotion's spring defaults are mass 1, damping 10, stiffness 100. On twos vs ones, the sourced rule (attributed to Richard Williams) is twos for normal actions and ones for very fast actions, mixed within a shot.

### Cited Findings
- The default back-easing value 1.70158 "produces 10 % overshoot"; 0 gives a plain cubic with no overshoot. Phaser and anime.js use the same default (anime.js: 1.7; higher overshoots more). — [Apple Motion User Guide](https://support.apple.com/guide/motion/motn0c60c821/mac) / [Phaser Math.Easing.Back](https://docs.phaser.io/api-documentation/namespace/math-easing-back) / [anime.js built-in easings](https://www.mintlify.com/juliangarnier/anime/easings/built-in) (the summary did not say which page states the 10 % figure)
- Flutter's `easeOutBack` is `Cubic(0.175, 0.885, 0.32, 1.275)` (a bezier approximation, not the exact Penner formula). — [Flutter API](https://api.flutter.dev/flutter/animation/Curves/easeOutBack-constant.html)
- In cubic-bezier, a control-point Y above 1 produces overshoot and a negative Y produces anticipation; `cubic-bezier(0.34, 1.56, 0.64, 1)` is cited as a gentle spring. Unofficial reference. — [skill-wiki, Animation Curve Overshoot](https://skill-wiki.github.io/atom/frontend-design/fact-animation-curve-overshoot); [web.dev, Custom easing](https://web.dev/articles/custom-easing)
- After Effects has no native overshoot/bounce tool; overshoot is built with a middle keyframe past the target, by pulling graph-editor handles past the end value, or by expression. — [Mt. Mograph](https://mtmograph.com/blogs/tools/the-bounce-and-overshoot-animation-trick-every-motion-designer-should-know)
- Remotion `spring()` defaults: mass 1, damping 10, stiffness 100, overshootClamping off; raise damping to remove the bounce; `measureSpring()` returns the frames to settle within a threshold (default 0.005), e.g. damping 200 at 30 fps returns 23 frames; `durationInFrames` can stretch a spring to a fixed length. — [Remotion source](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/index.ts); [Remotion spring docs](https://www.remotion.dev/docs/spring); [measureSpring docs](https://www.remotion.dev/docs/measure-spring)
- A critically damped spring "converges as fast as possible towards equilibrium without overshooting or oscillating". — [Unreal Engine CriticalSpringDamper docs](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Core/SpringMath/CriticalSpringDamper)
- Closed-form damped-spring solutions (separate branches for over-, under-, and critically damped) with ready-to-use code exist in Ryan Juckett's article and ports. — [Ryan Juckett, Damped Springs](https://www.ryanjuckett.com/damped-springs/); [C# port gist](https://gist.github.com/FleshMobProductions/7b523b81d7595e685410be11b24aac3f)
- Apple describes its "snappy" spring preset as slightly underdamped with a small overshoot, and "smooth" as no overshoot. — [Nil Coalescing, Animation timing in SwiftUI](https://nilcoalescing.com/blog/AnimationTimingInSwiftUI) (attribution from search summary)
- Twos = each drawing held two frames (12 drawings/s at 24 fps). Williams is quoted: twos for normal actions, ones for very fast actions. Ones also fix strobing when a moving object and moving background are both on twos. Typical mix: hold and gesture on twos, hit a fast turn on ones, settle back on twos. Stylised 3D that holds poses typically goes only as far as twos. — [iD Tech](https://www.idtech.com/blog/what-does-animating-on-ones-twos-and-threes-mean); [Animation Podcast notes, Ones and Twos](https://animationpodcast.com/?p=34); [CG Cookie](https://blog.cgcookie.com/?p=21210) (attribution from search summary)
- A Kurzgesagt-branded Skillshare course teaches animating in After Effects at 60 fps (course statement, not a production statement). — [Skillshare, Motion Graphics with Kurzgesagt Part 1](https://www.skillshare.com/en/classes/motion-graphics-with-kurzgesagt-part-1/631970755)

### Inferences
Which curve for what (my recommendations; bezier values other than the two sourced above are standard easing-library values that I did not verify against a source in this session):

| Use | Curve |
|---|---|
| Anticipation (slow pull-back) | ease-in-out, slow; `cubic-bezier(0.45, 0, 0.55, 1)` over 4–6 f |
| Main move out of antic into pose | fast-out: easeOutCubic `1-(1-t)^3` or easeOutQuart; most travel in first 2–3 frames |
| Arrive with overshoot | easeOutBack (Penner, c1 = 1.70158 for about 10 %; c1 about 1.0 for about 4 %; c1 about 2.6 for about 20 %, values other than 1.70158 are my estimates) or an underdamped spring |
| Settle / moving hold drift | easeOutCubic or easeOutExpo over long duration |
| Camera / background / UI cards | critically damped or `cubic-bezier(0.4, 0, 0.2, 1)`; no overshoot |
| Eye darts, mouth shapes, blink lids (swap art) | stepped |
| Loose secondary (hair, tie) | underdamped spring, zeta 0.3–0.5 |

Exact formulas (deterministic, t in [0,1]):
```ts
const easeOutBack = (t:number, c1=1.70158) => { const c3=c1+1; return 1 + c3*(t-1)**3 + c1*(t-1)**2; };
const easeInBack  = (t:number, c1=1.70158) => { const c3=c1+1; return c3*t**3 - c1*t**2; }; // built-in anticipation
// Under-damped unit step response, t in seconds, w = sqrt(k/m), z = c/(2*sqrt(k*m)) < 1
const spring = (t:number, w:number, z:number) => {
  const wd = w*Math.sqrt(1-z*z);
  return 1 - Math.exp(-z*w*t) * (Math.cos(wd*t) + (z*w/wd)*Math.sin(wd*t));
};
// Critically damped: 1 - Math.exp(-w*t)*(1 + w*t)
```
Spring cheat sheet (computed by me from the standard second-order formulas: overshoot = exp(-pi*z/sqrt(1-z^2)), peak time = pi/(w*sqrt(1-z^2)); mass 1):

| stiffness k | damping c | zeta | overshoot | peak at (30 fps) | feel |
|---|---|---|---|---|---|
| 100 | 10 (Remotion default) | 0.50 | about 16 % | about 11 f | bouncy, slow; too loose for a host body |
| 180 | 16 | 0.60 | about 9.5 % | about 9 f | cartoony arm/hand |
| 300 | 21 | 0.60 | about 9.5 % | about 7 f | snappy gesture |
| 300 | 24 | 0.70 | about 4.6 % | about 8 f | head / torso |
| 300 | 28 | 0.80 | about 1.5 % | about 10 f | subtle, "premium" |
| any | 2*sqrt(k) | 1.00 | 0 | — | camera, layout |

- Remotion's default (zeta 0.5, about 16 % overshoot peaking around frame 11) is the classic source of "everything wobbles" explainer motion; use zeta 0.6–0.8 with higher stiffness for body parts.
- Stepped timing: at 30 fps "on twos" = 15 poses/s, "on threes" = 10 poses/s. Implement as `fq = Math.floor(f/2)*2` fed into the pose function. Recommended hybrid: evaluate **pose/acting tracks on twos** during holds and settles for a hand-made texture, switch to ones for the 3–6 fast frames of a pose change, and always keep camera moves, pans, text, and lip-sync on ones (sourced strobing issue applies to stepped characters over smooth-moving backgrounds, so do not step a character that is translating across a moving camera).
- Smooth interpolation looks better for slow continuous motion (drift, breathing, camera); stepped looks better for snappy acting where the pose is the message. Mixing both in one character (stepped limbs, smooth breathing) is acceptable if the stepped parts are those with larger travel.

### Gaps
- theorangeduck.com (Daniel Holden, "Spring-It-On: The Game Developer's Spring-Roll-Call") could not be reached or confirmed by search; half-life parameterisation is not cited here.
- No GDC talk ("Math for Game Programmers" series) content was retrieved.
- No source reached gives a studio-standard mapping of curve to action; the table is a recommendation.
- Whether Kurzgesagt production renders at 60 fps is unconfirmed (course statement only).

---

## 5. Procedural techniques: spring follow-through, idle noise, breathing, weight shift, eye darts, look-at, lip-sync

### Takeaway
Sourced guidance supports: noise rather than a sine for idle variation, breathing as a wave that starts low and travels up with different rhythms per body part, stepped eye darts of about 2 frames, and lip-sync that leads the audio by 1–2 frames, holds closed consonants (M/B/P, F, S) for 2 frames, and skips non-essential phonemes. All of these can be implemented as pure functions of frame number using seeded hashes and closed-form springs.

### Cited Findings
- Lip-sync, don't pose every syllable: doing so makes the jaw open and close far more than needed; hit the important shapes and blend through the rest. Example: in "but", hold the "B" shape for 2 frames then pop open to "ut". — [Pluralsight, Proven Tips for Animating Believable Lip Sync](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- Animating literally to every sound is called a common failure; you need the right shapes on the right beats. — [Figma resource library, Lip sync animation](https://www.figma.com/resource-library/lip-sync-animation/)
- Keep M, S and F shapes for two frames; do not hold a mouth shape static (an "Ah" should shift slightly while held); most sources suggest holding the M pose an extra frame. — [UAL thesis blog, Lip Sync Animation](https://mafmpthesis.myblog.arts.ac.uk/2022/10/21/lip-sync-animation/) / [High On Films](https://www.highonfilms.com/lip-sync-animation-techniques-every-character-animator-should-know/) (attribution from search summary)
- Lead the audio: shapes placed exactly on waveform peaks read as late; most experienced animators offset key shapes one or two frames ahead; another guide says hit the shape at least two frames before the sound; another suggests leading lips and jaw by about an eighth of a second. — [High On Films](https://www.highonfilms.com/lip-sync-animation-techniques-every-character-animator-should-know/) / [AWN, Inspired 3D: Lip-Sync and Facial Animation Part 2](https://www.awn.com/print/vfxworld/inspired-3d-lip-sync-and-facial-animation-part-2) / [RMCAD](https://www.rmcad.edu/?p=88329) (attribution from search summary; note the 1/8 s figure is 3–4 frames at 30 fps and conflicts with the 1–2 frame rule)
- Going from wide open to closed (or the reverse) in one frame is described as a mistake; tongue moves should not take longer than two frames; hitting the opens, closes and wide shapes on time gets most of the way. — same group of lip-sync sources as above (attribution from search summary)
- Noise vs sine: noise gives "variation that isn't repetitive like a sine wave and isn't chaotic like pure randomness". — [DEV Community, noise animation for the DOM](https://dev.to/andresclua/let-it-flow-effortless-noise-animation-for-the-dom-4aca) (attribution from search summary)
- Two-layer Perlin noise with separately adjustable intensity and frequency per layer was used for character animation in a 1999 UW project. — [UW-Madison CS838, Perlin Noise in Animation](https://research.cs.wisc.edu/graphics/Courses/cs-838-1999/Students/fruit/final_writeup.html)
- Breathing often begins in the belly and moves up through the chest like a wave; belly, chest, shoulders and head move at different rhythms; add sway, slight head turns or blinks. — [Animation Mentor, breathing loop tutorial](https://www.animationmentor.com/?p=87282) (search summary)
- Adobe Character Animator's built-in life behaviours: Breathe scales a chest area around a handle (example range 95 %–110 %, with offset/direction that can produce a shoulder shrug); Auto Blink has a Randomness setting (0 % = regular intervals) and a Blink Duration in ms; Eye Gaze moves pupils independently of the face and is added to every new puppet; Dangle/Physics make parts sway; Walk moves legs and swings arms. — [Adobe, Behaviors in Character Animator](https://helpx.adobe.com/adobe-character-animator/using/behavior.html); [Behaviors: body (auto-animating)](https://helpx.adobe.com/adobe-character-animator/desktop/behaviors/learn-more-about-behaviors/body--auto-animating-.html)
- Eye darts: see section 2 (2 frames, pop + one-frame cushion, blink on big shifts, keep them small and frequent). — [Escape Studios](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html)

### Inferences
All recipes below are deterministic; `hash(seed, n)` is any integer hash to [0,1), `noise1(x, seed)` is 1D value/simplex noise.

**Follow-through without live physics state.** Three options, in order of preference:
1. *Time-shifted parent*: `child(f) = k * (parent(f - d) - parent(f - d - 1))` style drag — rotate the child opposite to the parent's velocity sampled a few frames ago: `drag = -gain * (P(f-d) - P(f-d-2))`. Pure function, no state.
2. *Closed-form spring per beat*: because pose changes are discrete beats, each beat's response is a step response; sum `delta_i * spring((f - f_i - d)/fps, w, z)` over past beats. Pure function.
3. *Deterministic simulation*: integrate a spring from frame 0 to f with fixed dt = 1/30 (semi-implicit Euler, 2–4 substeps), memoised per shot. Same frame always yields the same value because the loop always restarts at 0. Needed only for continuous drivers (e.g. hair following noise-driven head motion).

**Idle / moving hold stack** (amplitudes are my recommendations for a host about 900 px tall):
```ts
const t = f/30;
// breathing: asymmetric, about 0.25 Hz (4 s) calm; 0.35–0.5 Hz excited. Inhale 40 %, exhale 60 %.
const ph = (t*0.25 + seedPhase) % 1;
const breath = ph < 0.4 ? easeInOutSine(ph/0.4) : 1 - easeInOutSine((ph-0.4)/0.6);
chest.sy = 1 + 0.02*breath;  chest.sx = 1 - 0.006*breath;
shoulders.y = -3*breathAt(t-0.10);   // wave travels upward: lag 3 f
head.y      = -2*breathAt(t-0.17);   // lag 5 f
// drift: two noise octaves, not sine
head.rot  += 1.2*noise1(t*0.30, s1) + 0.4*noise1(t*0.9, s2);   // degrees
torso.rot += 0.6*noise1(t*0.20, s3);
// weight shift: every 3–6 s (seeded), hips x +-6..10 px over 10–14 f easeInOut,
// shoulders counter-rotate 1–2 deg, head delays 3 f; then hold.
```
- Modulate the breathing rate itself by +-10 % with slow noise so it never loops exactly.
- Blink scheduler: `nextBlink_i = prev + 60 + floor(hash(seed,i)*120)` frames; 15 % chance of a double blink (second blink 6–8 f later); forced blinks on head turns over 15 degrees and at line starts. Suppress blinks during the 4 frames of a key accent.
- Eye darts: schedule fixations of 8–40 f from a seeded list; each dart is 2 f stepped (80 % then 100 %); amplitude 5–15 % of eye width; larger shifts (over 40 %) get a blink and the head follows 2–4 f later with 30–50 % of the angle (look-at with head lag). Look-at target for a presenter: camera 70 % of the time, the on-screen object being discussed during deictic gestures, brief "thinking" glance up/side at clause boundaries.
- Look-at math: `pupilOffset = clampLen((target - eyeCenter) * 0.08, maxPupilTravel)`; head rot = `clamp(dx*0.02, -8, 8)` degrees with easeOut over 8–10 f and 2–3 f delay after eyes.
- Lip-sync pipeline from word/phoneme timestamps (e.g. TTS alignment):
  1. Map phonemes to a small viseme set (about 8–12: rest, MBP, FV, AI, E, O, U/W, L/Th, consonant-default, plus smile variant).
  2. Shift every viseme start **2 frames earlier** at 30 fps (sourced rule is 1–2 f at 24 fps = 1.25–2.5 f at 30).
  3. Enforce **minimum hold of 2 frames** (3 at 30 fps is safer for MBP/FV); drop visemes shorter than 2 f unless they are closed-lip MBP/FV, which must always show.
  4. Collapse runs: at most one mouth change every 2–3 frames (10–15 shapes/s ceiling); merge neighbouring similar vowels; never open to wide and back to closed in 1 frame (insert a mid-open frame).
  5. Add jaw/head accents on stressed syllables (head nod 1–2 degrees down, leading by 2 f) and slightly vary long-held vowels (scale mouth 3–5 % with noise) so held shapes are not static.
  6. Stepped (no interpolation) for swap-art mouths; ones, not twos.
- Walk cycle for a simple cutout host (not sourced; common convention, verify): 12-frame-per-step march at 24 fps is the textbook "natural walk", i.e. about 15 f per step / 30 f per cycle at 30 fps; brisk 10 f per step; body lowest at the "down" just after contact and highest at the passing-up; arms oppose legs with hands delayed 2–3 f; head bob lags hips by 2 f. For short vertical shots prefer a 2–3 pose "pop walk" or slide-in with bounce over a full cycle.

### Gaps
- No Disney Research spring paper or GDC procedural-animation talk content was retrieved; follow-through recipes are standard engineering practice, not cited.
- The walk-cycle frame counts (12 f per step at 24 fps) are from memory of standard teaching, not from a source reached in this session.
- Adobe's exact default parameter values (blink duration ms, breathe rate) were not retrieved.
- The lip-sync lead sources disagree (1–2 frames vs "an eighth of a second"); 2 frames at 30 fps is a compromise to test against the actual TTS audio.
- Breathing rate numbers are my recommendation, not sourced.

---

## 6. Acting for a host/presenter: gesture vocabulary, beats, emphasis, avoiding floatiness and twinning

### Takeaway
Sourced guidance: gestures must be motivated by intent rather than illustrating every word, hands must not mirror each other (offset timing, broken symmetry), and research on co-speech gesture shows the gesture stroke/apex aligns with the stressed, pitch-accented syllable. That gives a codeable rule: schedule the stroke of each gesture so its apex lands on (or 1–2 frames before) the stressed syllable of the emphasised word, with preparation before it and a hold after.

### Cited Findings
- Hand-gesture advice: break symmetry so hands don't twin, use offset timing, and make each gesture motivated by the character's intent rather than just illustrating the dialogue. — [Animation Mentor, How to Animate Hand Gestures](https://www.animationmentor.com/blog/tutorial-how-to-animate-hand-gestures/) (search summary)
- Twinning is "less a tangible something than a lacking of correct overlap and contrast"; mostly avoid it, with room to break the rule. — [Animation Mentor, twinning (Shawn Kelly)](https://animationmentor.com/?p=3848) (search summary)
- The stroke phase of non-referential gestures in lecture speech tends to align with a pitch-accented syllable; gesture strokes and apexes are aligned with stressed syllables. — [Frontiers in Psychology 2018, 10.3389/fpsyg.2018.01514](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full); [PMC6137092](https://pmc.ncbi.nlm.nih.gov/articles/PMC6137092) (attribution from search summary)
- More precisely the gesture apex aligns with the pitch peak inside the stressed syllable (end of the syllable for trochees, mid-syllable for iambs and monosyllables). Findings vary with gesture type, language, speaker and the definition of alignment. — [UPF repository paper](https://repositori.upf.edu/server/api/core/bitstreams/35c60503-71f3-45ff-acb1-115509e6309b/content); [Rusiewicz 2013](https://sites.pitt.edu/~icl/publications/Rusiewicz%202013.pdf) (attribution from search summary)
- South Park house rule: blink before speaking. — [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)
- Eyes keep a character alive during a hold even when the body is nearly frozen. — [Animation Mentor, moving hold](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold)
- Limited animation relies on many holds and focuses heavily on dialogue (low-quality source). — [blog post found via search](https://woodendrythilite.blogspot.com/2022/06/how-many-frames-moving-hold-3d-animation.html)

### Inferences
- Gesture phases in code (prep, stroke, hold, retract), 30 fps: prep 5–8 f starting before the stressed word; stroke 3–5 f with apex on the stressed syllable's frame minus 1–2; post-stroke hold (moving hold) until the phrase ends or at least 10–15 f; retract 8–12 f, slower than the stroke, or go straight into the next gesture's prep. Never return to the neutral rest pose between every gesture; that "reset" is what makes procedural hosts look like a slot machine.
- Beats per sentence: one main body pose per sentence/clause (per shot of 1.5–4 s: usually exactly one pose change), plus at most one accent (head nod, brow raise, hand beat) per emphasised word, max about 1 accent per 20–30 frames. Pick the 1–2 stressed words per sentence from the script (numbers, negations, contrast words, the "payoff" noun) rather than accenting every word.
- Small gesture vocabulary for an explainer host (recommendation): (1) open palm "present" toward content; (2) point (deictic) at the on-screen object, eyes go there 3 f first; (3) beat/chop on stress; (4) count on fingers / list; (5) shrug (shoulders up 6–10 px, palms out, head tilt) for questions/uncertainty; (6) "small vs big" two-hand size gesture (offset hands by 2–3 f to avoid twinning); (7) thinking pose (hand to chin, eyes up-side); (8) lean-in for secrets/emphasis (torso scale 1.03–1.05, rot 2–3 degrees); (9) surprise take (4 f squash antic, 3 f stretch pop, 10 f settle); (10) nod / head shake. Store each as key poses plus the timing template above; vary by seeded amplitude +-15 % and mirrored side so repeats do not look identical.
- Emphasis layering order on a stressed word: eyes/brows lead (2–3 f before), head accent on the syllable, hand stroke apex on the syllable, body settle after. Brows up for questions/new information, down for emphasis/negation.
- Avoiding floatiness: transitions short (4–10 f) with strong ease-out, then long holds; do not let every channel be perpetually interpolating; amplitude of idle noise at most about 10–15 % of gesture amplitude; overshoot settle finishes in under 12 f for the body.
- Avoiding twinning: asymmetric key poses by design (one shoulder higher, head tilted against the shoulders, weight on one leg), arm delays of 2–3 f, different amplitudes; when both hands gesture, make one the lead and the other a smaller echo.
- Staging in 9:16: host in lower third or one side when content is on screen; gestures should point into the frame toward the content; cut on action (start the new pose 2–3 f before the cut lands or right after it) so each shot opens with motion and settles.

### Gaps
- The specific lead of gesture onset before speech (often cited as roughly 0.2 s) could not be confirmed from the search results; treat the prep timing as a recommendation.
- No sourced "gestures per sentence" count or presenter gesture taxonomy from an animation studio was found; the vocabulary list is my own.
- Animation Mentor acting articles could not be opened in full.

---

## 7. How limited-animation studios and explainer channels get quality with few drawings; common procedural failure modes and fixes

### Takeaway
What the reachable sources confirm: South Park is a digital recreation of stop-motion cutout (pre-made parts assembled and posed in Maya, strict simple rules), Kurzgesagt rigs illustrated scene parts in After Effects and moves nearly everything by hand over 8–12 weeks of animation per video, and the Flash-era lesson is that keys/breakdowns carry the quality while naive tweens look "floaty". The procedural failure modes (constant sine bob, linear easing, simultaneous motion, no holds) map one-to-one onto violated principles and have mechanical fixes.

### Cited Findings
- South Park: the pilot and the "Spirit of Christmas" shorts were stop-motion paper cutout; all later episodes are computer animated to keep that look; Maya has been the main tool since about season 5; the palette is based on scanned construction paper; the process is "almost the exact same process as stop motion, it's just done digitally", with strict rules such as blinking before speaking. — [South Park Studios FAQ](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene); [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation); [AWN, Using computers to simulate cut-out animation: South Park and Blue's Clues](https://www.awn.com/animationworld/dig-using-computers-simulate-cut-out-animation-techniques-south-park-and-blues-clues) (attribution from search summary)
- Claim that an average South Park episode takes about 6 days from idea to final edit, enabled by the cutout style. Unverified blog source. — [ANZ bluenotes](https://bluenotes.anz.com/posts/2016/03/six-productivity-lessons-from-south-park) (attribution from search summary)
- Kurzgesagt: animation is done mainly in After Effects; illustrated scenes are taken apart and organised, characters are rigged so they move more naturally; "aside from a few plugins that help us save time, every single thing that's moving on-screen has been moved manually"; two to three animators animate scene after scene for about eight to ten (another write-up: eight to twelve) weeks; total about 1,200 hours for a roughly 9-minute video. — [Kurzgesagt, Our video process](https://kurzgesagt.org/youtube/); [GIGAZINE summary of "How to Make a Kurzgesagt Video in 1200 Hours"](https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/); [kottke.org](https://kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours) (figures from secondary write-ups)
- Flash-era: tweens between keys and breakdowns are "coldly calculated by the computer"; overuse gives "floaty", "tweeny" results; designers combine frame-by-frame with interpolation. — [Foundation Flash Cartoon Animation ch. 7](https://www.oreilly.com/library/view/foundation-flash-cartoon/9781590599129/Chapter07.html); [EduTech Wiki, Flash animation overview](https://edutechwiki.unige.ch/en/Flash_animation_overview)
- Static cutout "stuck in one pose" is noticeable. — [Toon Boom, Floyd County Productions](https://toonboom.com/?p=11015)
- Limited animation as a tradition is covered in Animation Obsessive ("When Two Drawings Are Plenty") — found but not readable in this session. — [Animation Obsessive](https://animationobsessive.substack.com/p/when-two-drawings-are-plenty)

### Inferences
Why few drawings can still look expensive (synthesis): (a) strong, asymmetric, readable key poses and swap-art (hands, mouths, eyes) instead of bending one drawing; (b) snappy pose changes with anticipation and overshoot, then long moving holds; (c) eyes and mouth carry the acting during holds; (d) consistent strict house rules (South Park style) applied everywhere; (e) polish spent on staging, colour, camera, and sound sync rather than in-betweens.

Failure mode to fix table:

| Looks cheap | Why (principle violated) | Fix (deterministic) |
|---|---|---|
| Constant sine bobbing on everything | No timing contrast; periodic and synchronous | Replace with asymmetric breathing + 2-octave noise; different frequencies and phase lags per part; amplitude 1–2 degrees / 2–4 px; gate it down during gestures |
| Linear interpolation | No slow in/out | easeOut (fast arrive) for actions, easeInOut for slow moves, stepped for eyes/mouth |
| Everything starts and stops on the same frame | No overlap/follow-through | Per-part delays 1–5 f, different settle lengths, eyes lead |
| No holds; always tweening ("floaty") | No pose readability | Moves 4–10 f, then moving hold; about one third moving, two thirds holding |
| Dead frozen holds | No life | Breath + blink + eye darts + 2–4 % drift continue through every hold |
| Same overshoot spring on every property | Uniform texture, jelly look | Overshoot only on light/extremity parts; zeta 0.7–0.8 on body; none on camera/UI |
| Symmetric arms/pose (twinning) | No contrast | Asymmetric keys, 2–3 f arm offset, 85–90 % echo amplitude |
| Straight-line limb moves | No arcs | Rotate about joints; add perpendicular arc offset; favoured breakdowns |
| Mouth flaps on every phoneme / late sync | Over-articulation, lag | Viseme reduction, 2 f min hold, lead audio 2 f |
| Periodic blinks | Mechanical | Seeded random intervals 2–6 s plus event-driven blinks |
| Gestures unrelated to speech | Unmotivated action | Stroke apex on stressed syllable; one pose per clause |
| Returns to rest pose after every gesture | "Slot machine" reset | Chain gesture to gesture; hold until next beat |
| Identical repeats of a cycle | Pattern detection | Seeded +-15 % amplitude/timing variation, mirror variants |
| Uniform scale squash that changes area | Rubber look | `sx = 1/sy`, 1–3 frames only, pivot at contact point |
| Motion starts exactly on the cut and never settles | No staging rhythm in 1.5–4 s shots | Shot template: f0–12 entrance/pose change, hold with life, optional accent on the key word, last 6–8 f clean hold for the cut |

- Suggested house rules for this project (in the South Park spirit of a strict small rule set): blink before each line; eyes lead every head move; one pose per shot; accent only stressed words; no part moves linearly; nothing is ever fully frozen for more than about 10 frames; host and camera never both make a large move in the same 10 frames.

### Gaps
- No primary Kurzgesagt statement on frame rate, easing conventions, or character rig specifics was reachable; the 60 fps figure is only from their Skillshare course listing.
- Nothing retrieved about TED-Ed's or Cartoon Network Flash-era shows' (e.g. Foster's Home for Imaginary Friends) specific timing conventions, smear usage, or symbol libraries; the search returned only generic Flash tutorials.
- Whether South Park animates on twos or at what frame rate was not confirmed.
- Blocked hosts in this session (would need to be allowed in the session network settings to verify quotes): animationmentor.com, pluralsight.com, theorangeduck.com, learn.toonboom.com, adobe.com, anim.works. After six consecutive DNS failures I stopped attempting direct fetches and relied on search summaries only.
