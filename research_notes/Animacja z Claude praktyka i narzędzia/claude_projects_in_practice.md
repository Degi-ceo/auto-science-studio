# What people actually build with Claude / Claude Code for animated character video (2025-2026), and how

Research date: 2026-12-11. Evidence labels: **[source]** = I read the repo files themselves (shallow clone, reading only, nothing executed); **[page]** = I read the web page through a fetch tool that summarises it; **[snippet]** = search-result snippet only, page not opened. I watched no video and listened to no audio: every statement about how an output looks comes from the authors' own text or code.

GitHub links are pinned to the commit I read. Star counts are from the GitHub API on 2026-12-11.

## 1. What does `kelano86/what-if-animation` do (rig, faces, walks, checklist, shots)?

### Takeaway
It is a cut-driven, cinematography-first system: a deliberately simple stick rig (two-segment stroked limbs, mitten hands, nine swap-only faces, no lip sync at all) placed in dark, practically-lit perspective rooms, with 9-14 shots per 15-25 s, a storyboard of stills that must pass an 11-point check before any animation, and a frame-grid "flipbook" check after. The author states outright that the acting is simple and "the look carries it".

### Cited Findings

**Project facts**
- [source] Skill for Claude Code / OpenCode. One topic line produces a 15-25 s episode in a "dusk-lit stick-figure style"; "Every frame is drawn in code: the AI writes the scenes as SVG and Remotion renders them. The voice and the sound effects come from ElevenLabs. No image model, no video model, no drawing." World is 1920x1080 (landscape, not vertical). Last commit 2026-10-30. — [README.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/README.md)
- [source] Author's own "Honest limits": "Walk cycles and acting are simple next to a hand-animated channel; the look carries it." / "Painted, textured styles (the ink-and-paper explainers) aren't realistic in pure code; they need an image model." / "It's not one prompt: the storyboard step is where the episode gets good. Look at it." — [README.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/README.md)
- [source] Pipeline is 8 steps, each ending "on something you look at before the next": script, voice, shot list, storyboard, self-check the stills, animate, sound, master. Hard rule: "**Storyboard before animation.** No video render until the stills pass the self-check (step 5) and, when the person is in the loop, they've seen the board." — [SKILL.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/SKILL.md)
- [source] Why stills first: "A still renders in about two seconds, a full 23 s episode in about two and a half minutes. Iterate on stills." — [references/traps.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/traps.md)

**How limbs are drawn and bent** (`studio/src/engine/rig.tsx`)
- [source] A limb is `{ a, b }`: "a: upper segment angle, b: bend of the lower segment (degrees)". Forward kinematics only: `joints(pose)` computes root, mid and end points from fixed lengths (`UPPER_ARM = 62`, `FORE_ARM = 58`, `THIGH = 72`, `SHIN = 68`). There is no IK solver and no skinning; `reachAngle()` gives only a straight-arm angle toward a target. — [rig.tsx](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/studio/src/engine/rig.tsx)
- [source] Each limb is one three-point polyline `M root L mid L end`, stroked twice: a dark outline at `strokeWidth={w + 7}`, then the limb colour at `w` (11 for arms, 12 for legs), both with round caps and joins. The elbow is just the round line join. Code comment: "limbs are light with a dark outline, so they read on the dark sets (navy limbs vanished on navy walls)". — [rig.tsx](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/studio/src/engine/rig.tsx)
- [source] Hands are mittens (`'open'` with a thumb, or `'point'`), rotated to the forearm direction. Draw order depends on `yaw`: "the far side is drawn first, so a turned body overlaps itself the right way"; far arm, torso, near arm, then the head last.
- [source] Turning is faked with a `yaw` value from -1 to 1: `turnWidth = 1 - 0.4*|yaw|` narrows the torso, `limbSpread = 1 - 0.85*|yaw|` closes shoulders and hips, and the face group is translated `yaw * 30` and squeezed.
- [source] Other pose fields: `tilt`, `spin`, `headTilt`, `squash` ("+ squashes (landing), - stretches (jump), about the feet"), `sway` ("secondary motion: how far loose things (the hood's drawstrings) swing").
- [source] Known rig limit, from the traps list: "**A hand can't touch the head.** The head is drawn after the arms, so a mitten raised to a temple or a mouth disappears behind it... In a close-up, leave the rig's arms down and draw the arm yourself after the character: a sleeve path from off frame and a mitten at the prop". Inserts draw a big custom arm (stroke 52-66 wide) instead of reusing the rig. — [references/traps.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/traps.md)

**Faces, mouths, eyes**
- [source] Nine whole-face expressions: `neutral, happy, smug, shock, worried, oops, cool, dizzy, tired`. Each is a fixed set of SVG paths for eyes, brows and mouth. There are no visemes and no talking mouth: the narrator speaks, the character never does.
- [source] "Faces swap, they don't morph." `faceAt()` comment: "Face swaps happen through a blink: two frames shut either side of each change, as in the genre." In `poseAt`, numbers interpolate but `expr` holds: "a face swaps when its own key lands, so hold the earlier one".
- [source] Eyes: ink ellipses shifted by `look * 7`; `blink` scales the eye height and draws a lid curve at 0.95 or more; heavy-lid states for smug/cool/tired; in profile the far eye is hidden when `|yaw| > 0.72`; an optional `glint` lights the eyes in the "power" colour.

**Motion authoring**
- [source] Every shot is "a pure function of its own clock `t`" so the edit can hold or reverse it. "No `Math.random`, no state, no global frame inside a shot". — [references/traps.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/traps.md)
- [source] Sparse pose keys with per-key easing; the documented example is a three-key reach with overshoot: `{ f: 6, p: { armR: { a: 70, b: 0 } }, ease: easeOut }, // the reach` then `{ f: 9, p: { armR: { a: 62, b: -4 } } }, // overshoot, settle`. Default ease is cubic ease-in-out. Helpers: `easeOut`, `easeIn`, `backOut`, `settle(t, amp, speed, decay)` ("A wobble that dies away"), `shake`. — [references/kit.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/kit.md), [anim.ts](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/studio/src/engine/anim.ts)
- [source] Stated philosophy: characters "animate very little: holds are near-still, with small hand changes"; "Life comes from around them: a one-frame flash on an impact, focus rings, a timer, floating labels, dust, steam, a swaying lamp, a slow push-in." — [references/look.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/look.md)

**Walk cycle** (`walkPose`, profile only)
- [source] Fully procedural from one `phase` ("advances about 0.6 a frame for a normal walk"): hips bob `Math.abs(Math.cos(phase)) * 7`, lean `tilt: 5 * facing`, head `2 * Math.sin(phase * 2)`, thighs `28 * sin(phase)`, knees `-max(0, 40 * sin(phase + 1.2))`, arms `24 * s` with elbow `12 + 14*|s|`, drawstrings lag via `sway: 10 * Math.sin(phase + 0.8)`. No foot planting. Stairs need a ground function: "A walk on stairs uses `hipGround`, not `stepTop`, or the hips jump step by step."

**Shots, camera, backgrounds**
- [source] `episode.json` holds `shots` (id, size, set, key frame, note), `edit` (cuts cued on spoken words, with `reverse`, `from`, `to`, `look`) and `fx` (one-frame flash, shake). `plan.py` "lands each cut 2 frames before its cue word". The 18.7 s example has 12 shots on four sets with sizes such as "macro insert, high angle", "top-down", "over the shoulder", "extreme close-up", "low angle, slow push in".
- [source] Pace targets: "27 or more [cuts per minute]; the cold open can run 40-70", median shot "0.7 to 3 s", "nothing static over about 3 s". "Cuts come from **changing shot size**, not from motion... No two neighbouring shots share a size and angle." Measured by the author from one reference episode with ffmpeg scene detection. — [references/look.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/look.md)
- [source] Camera is one transform, `camT(cx, cy, zoom)`: "Wides about 0.75 to 1.1, mediums 1.6 to 2, close-ups 3 to 4.5. Move it with `kf` for a push-in or a follow". Nearly every example shot has a slow push (e.g. zoom 0.86 to 0.93 over 22 frames).
- [source] Sets are perspective rooms built from a kit: `makeRoom(vp, backWallBox, depth)` gives `R.P(u, v, w)`; then shell, visible light sources (`BackWindow`, `Pendant`, `WallLight`), furniture boxes with floor shadows, dressing, and a `LightVeil` darkening pass with holes at each light, glows, dust. `stand(R, u, w)` returns hip point and scale so characters sit correctly in depth.
- [source] Compositing layers per shot: set, things behind, character with a rim-light filter (`rimR`/`rimL`), things in front, blurred dark `Foreground`; then a global grade: vignette plus grain "that changes on twos, to take the vector edge off".
- [source] "Light does most of the work... **Every light comes from something you can see**... A warm rim light on every character edge... Depth of field: foreground objects blurred dark, the middle sharp, the background soft on close-ups."

**The 11-point storyboard self-check, verbatim** — [references/look.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/look.md)
1. "**One read in a second.** At phone size the subject and the action are clear. If it needs the voice to make sense, reframe it."
2. "**Sizes change.** No two neighbours share a size and angle; the board has wides, inserts, mediums, close-ups and at least one high or low angle."
3. "**Light from a source.** Every shot has a visible practical or sunlight, and the subject sits in or against a pool of it. Mid-tones are dark; nothing is evenly lit."
4. "**The character pops.** The face is the brightest, sharpest thing in its area; the rim light is on the lit side; no dark limb on a dark wall."
5. "**Depth.** A blurred dark foreground in about a third of the shots; soft backgrounds on close-ups."
6. "**The world is full.** Wides show 20 or more designed objects; no empty wall, no floating furniture. Everything that stands has legs and a contact shadow."
7. "**Perspective holds.** Objects sit on their surfaces, at the right scale for the character, toward the room's vanishing point."
8. "**Acting matches the line.** The expression and pose say the line without the voice; the hand that moves is the near one (with `yaw < 0` the far arm hides behind the body)."
9. "**Continuity.** Same costume, same set layout, same props in the same places across shots of one place."
10. "**Only the title and readouts as text,** spelled right, inside the frame."
11. "**Ours.** Nothing resembles a famous character, a channel's hero or a brand."

**The motion check, verbatim** — same file
- "Anticipation before a big move (a crouch before a step, a wind-up before a grab), a hold of 2 frames on the beat where the character realises, overshoot and settle on landings and catches."
- "Nothing static for more than about a second: something always moves (dust, steam, a sway, a push-in)."
- "The action lands on its word, within about 3 frames."
- "No pops: a prop never jumps between frames unless it's meant to (a paste, a flash)."

**How the agent reviews itself**
- [source] `stills.mjs` renders one still per shot at its key frame from a `<Id>Board` composition (bundle once, `renderStill` per shot, default scale 0.5); `board.py` makes a captioned sheet. Failing shots are re-rendered alone (`stills.mjs <slug> S3 S7`).
- [source] `motiongrid.py` pulls every second frame of a shot from the draft render with ffmpeg, scales each to 480x270, stamps the frame number in yellow, and tiles 6 per row into `out/<slug>/motion/<shot>.jpg`: "so a walk, a fall, a catch or a reversal can be read at a glance without scrubbing". — [scripts/motiongrid.py](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/scripts/motiongrid.py)

**Sound** — [references/sound.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/sound.md)
- [source] "every visible action has its own effect, ambience fills every gap, a light music bed runs under the cold open and cuts out at the turn."
- [source] "**A hit that illustrates a word lands in the pause after it, never on it.**" Align by the clip's attack, not the file start. "Silence is a tool: cut the music a beat before the title boom or the turn". `mixcheck.py` lists moments where effects or music come within 3 dB of the voice. Final mix -14 LUFS, peaks under -1 dBTP.

### Inferences
- This project gets its perceived quality almost entirely from things other than limb deformation: many short shots with changing size and angle, dark directional lighting with rim light, depth layers, a full set, dense sound, and action on the word. Its rig is cruder than the one in our project (FK stick limbs, no lip sync).
- Its character never talks. A talking host held in one framing is a harder problem than anything this repo attempts, so its recipe transfers to us as "cut away from the host more, and light and stage each shot", not as a better arm rig.
- The two review artefacts are cheap to copy on a CPU-only container: a per-shot key-frame board and numbered frame grids per action shot.

### Gaps
- I did not watch the two bundled example episodes, so I cannot say how good they look.
- The repo's star count and any author write-up outside the repo were not retrieved; a web search for "kelano86 what-if-animation" returned nothing about it.

## 2. What other repos and skills exist, how do they represent characters and motion, and which have real demos?

### Takeaway
A cluster of Claude Code skills appeared in August-December 2026 that draw cartoon characters in code. The more developed ones converge on the same design: hands and feet as IK targets (not joint angles), whole-pose keyframes with per-key easing, automatic rig-level life (blink, breathing, talk flap), layered sets with parallax, cuts on spoken words, and contact-sheet review. The clearest alternatives to hand-keyed motion are retargeted mocap (OpenMontage's Ink Theater) and swapping whole drawn poses (claude-talking-avatar).

### Cited Findings

**Comparison (all [source] unless marked)**

| Project | Output | Character representation | Motion authoring | Self-review |
|---|---|---|---|---|
| [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts/tree/e3b817b6afc6cd413466d43f11ba31209e034bbf) (6,771 stars) | 55-70 s vertical story shorts | Flat 2D characters drawn on canvas cards inside a three.js 3D world, rendered in Remotion | Procedural march/stroll cycles, expression swaps, Hermite camera keys | Stills per shot, side-by-side sheets against 38 reference frames, seven measured reports |
| [kayvox/storyworld-shorts](https://github.com/kayvox/storyworld-shorts/tree/7a170b70ed4c9e729baeb4df77bb4c99ce01b60d) (2 stars) | 45-60 s, 1080x1920, 30 fps | Same lineage as above (its `motion.md` report is byte-identical) | Adds v2 rules: live camera, explicit contact frames | Stills at 0.4 scale, contact sheet, "usually 2-4 rounds", `short_qa.py` for black/white/frozen frames |
| [rkstory1/tooncast](https://github.com/rkstory1/tooncast/tree/d87cd7833aae6e3e4954365769814629972744ae) (2 stars) | 8-10 min 16:9 story videos | SVG figure; arms and legs solved by a two-bone `ik()` from hand/foot targets | `kfPose` whole-pose keys with easing; rig adds breathing, auto-blink, talk flap | Stills every 2 s into contact sheets, `checkcues.py`, `flicker.py` |
| [generalizingai/claude-animated-documentary-skill](https://github.com/generalizingai/claude-animated-documentary-skill/tree/70419b110a39fd0c646acfebf75363672c508bce) (15 stars) | 3-12 min 16:9 documentaries | Canvas-drawn "capsule head" rig `drawHisto(pen, outfit, opts)` with 15 expressions, `talk` 0..1, modes stand/stroll/sit | Per-shot `act(...)`, spline camera with parallax | One still per shot, an audit render that logs text collisions, a contact sheet |
| [nocodehack/make-short](https://github.com/nocodehack/make-short/tree/5a17d351343c2b5422d3ebda244c349c98ea9397) (93 stars) | Vertical shorts | 2D/3D "bean" hero; Blender route plus an HTML engine | Named poses and expressions, acting rules with frame counts | Numeric gate plus a fresh critic agent with reference sheets |
| [Griff2325/cartoon-motion](https://github.com/Griff2325/cartoon-motion/tree/96ea1b04f2512698ae9faf0a1e110a5a426a4570) (1 star) | Guidance skill, no engine | `drawCharacter(pose) → SVG string`; limbs as `{S, E, W}` points drawn as tapered tubes | Sparse keyframes plus procedural layers | Playwright stills, 8-12 key frames per sheet, "2-4 rounds per moment" |
| [calesthio/OpenMontage](https://github.com/calesthio/OpenMontage/tree/d56b9ab8d55af571f53b13f74257dd8e2929bc74) | Multi-pipeline video system | `character-animation` pipeline: SVG rig parts with pivots and pose libraries; Ink Theater: stick puppet | GSAP timelines; Ink Theater plays CMU mocap clips | `character_qa_report` schema, HyperFrames lint and snapshot |
| [naveenslog/claude-talking-avatar](https://github.com/naveenslog/claude-talking-avatar/tree/d256495027b7316cacc3c01e1f39f31f34058126) | Lip-synced talking head | Up to 20 whole-pose raster drawings from an image model; mouth and eyelids drawn in code on measured positions | Pose swaps on a timeline; Rhubarb viseme x loudness | Check sheets of measured mouths and eyes; frame grabs mid-word |
| [FireAmun/remotion-dev-video-kit](https://github.com/FireAmun/remotion-dev-video-kit/tree/c2d0bec7cc6ba00c536f6256306269da4fa23808) | 30-60 s vertical dev tips, 1080x1920 30 fps | Raster head (two mouth frames) on a vector body with shoulder/elbow/wrist rotations | Named poses plus motions; loudness lip sync | One still per scene, then human preview in Studio |
| [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director/tree/cec72bfbcbbf1a2efb5e46232c53223612fe23d9) (11,196 stars) | Stickman videos in 20 styles | "Model Engine" styles: prompts for video models. "Code Engine" styles: local code rendering via FFmpeg | Per style; one style rule says "Avoid default code-jointed limbs" | Per-style acceptance gates against bundled approved sample films |

**Details worth copying**

*tooncast* — [references/shots.md](https://github.com/rkstory1/tooncast/blob/d87cd7833aae6e3e4954365769814629972744ae/references/shots.md), [references/lessons.md](https://github.com/rkstory1/tooncast/blob/d87cd7833aae6e3e4954365769814629972744ae/references/lessons.md), [Figure.tsx](https://github.com/rkstory1/tooncast/blob/d87cd7833aae6e3e4954365769814629972744ae/templates/remotion/src/toon/Figure.tsx)
- [source] "Hands (`lhx lhy rhx rhy`) and feet are targets relative to the figure; arms and legs follow by themselves." Implemented as `ik(sx, sy, hx, hy, l1, l2, bend, side)` with upper/lower lengths 68/66 for arms.
- [source] Three-part shot recipe: "1. the camera... as keyframes", "2. the acting: whole poses on key frames; the rig blends between them", "3. the picture: planes from far to near, then labels on their words".
- [source] "Reactions sell the story: a look before a move, a gasp on the bad news, a shrug, a slow blink. Use `E.back` on the key where something surprises the character."
- [source] Rig-level life in code: breathing `Math.sin(t * 1.9 + seed) * 0.012`, "automatic blink every 2.5 to 5 s, 4 frames long", a nod while talking.
- [source] Lip sync lesson: "**Lips too fast.** A mouth that flaps 9 times a second looks wrong. The rig flaps about 4 times a second and holds each shape for two frames, like hand-drawn lip sync. Do not speed it up."
- [source] "Always move the camera a little: a slow push over the whole shot, a pan to the thing that is named." Depth via `<Plane depth={n}>`: "sky 3, far buildings 2.2, walls 1.6", foreground 0.8-0.9.
- [source] "A new shot every 3 to 7 seconds, and something new inside every shot about every 2 seconds, on its word." "Cut about 0.1 to 0.3 s before the word that belongs to the new picture."
- [source] "**A subject drawn too small.** If the slip, the drawer or the button is what the voice is talking about, it fills about a third of the frame."
- [source] "Nothing moves more than half its own spacing per frame... it strobes." Fast camera moves go in `<Plane blur={...}>` "with the blur tied to the speed".
- [source] "Cartoons live on sound effects: a pop when a label appears, a whoosh on a cut, coins, a stamp, an alarm." Effects are placed "on the same cue words as the animation".

*claude-animated-documentary-skill* — [SKILL.md](https://github.com/generalizingai/claude-animated-documentary-skill/blob/70419b110a39fd0c646acfebf75363672c508bce/animated-documentary/SKILL.md)
- [source] Look rules: "thick dark-brown ink that swells on the shadow side, a hard cel shadow plus a soft gradient, a warm rim light"; sets "layered back to front, drawn past the frame edges (overscan) so the camera can move, painted light..., contact shadows".
- [source] Edit rule: "hard cuts on narration words, shots 2-6 s, every shot a slow eased camera move (never a locked frame), the first 7 seconds cut fast (3-4 shots)."
- [source] "No flicker: nothing switches on/off in a single frame. Never use `Math.random()`..., never step things with `Math.floor(f / n)`."
- [source] Layers carry a parallax factor: "0.8 far sky, 1.0 the character plane, 1.1-1.25 foreground".
- [source] QA command: `ffmpeg -i out/episode.mp4 -vf fps=1/3,scale=480:-1,tile=6x6 out/sheet.jpg`.

*cartoon-motion* — [references/code-drawn-svg.md](https://github.com/Griff2325/cartoon-motion/blob/96ea1b04f2512698ae9faf0a1e110a5a426a4570/skills/cartoon-motion/references/code-drawn-svg.md)
- [source] The file says it "records a workflow that produced an approved result after several rejected rounds".
- [source] Construction rules: "Arms and legs start *inside* the body and are drawn *behind* it, so the joint is hidden"; multi-part shapes "get one outline around the whole silhouette. Draw every part stroked in the outline colour first, then every part filled, so there are no inner seams."
- [source] Limbs: "`{ S, E, W }` shoulder, elbow and wrist... draw each as a tapered tube through the elbow".
- [source] Finish recipe per surface: radial-gradient base lit from upper left, a blurred-mask cel shadow, ambient occlusion where parts meet, a rim light, a highlight streak plus one specular dot, light `feTurbulence` grain at "about 15-20% opacity", inner lines "tinted to a darker shade of the surface's own colour", outline only on the silhouette.
- [source] Procedural layers on top of keys: "follow-through from velocity (a cap trailing travel and lift)", breathing, "blinks, with expression changes hidden inside a blink", and "syllable lip sync, with one opening per vowel group sized by the vowel and the stressed syllable lifting the brows".
- [source] "Motion numbers that read well": "Entrances ease out; exits ease in and run 40-50% shorter"; "Damped springs at 0.4-0.6 damping read as playful; 0.8 reads as premium"; "Anticipation is a 10-14 frame squash (sx ≈ 1.12, sy ≈ 0.88) before a jump; land with the same squash, then spring back" (at 60 fps); "Ban linear moves except for constant mechanical motion."
- [source] From its SKILL.md: "a large turn may need another pose rather than deforming one drawing. Do not select a complex rig for motion a pose swap handles well." and "A flattened pose is not a layer source. Cropping visible limbs out of it leaves holes and hidden overlaps unresolved."

*make-short* — [references/character-rules.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/character-rules.md), [references/lessons.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/lessons.md)
- [source] Acting rules: "Key poses with eases, never a slide from A to B. He is drawn on twos (a new drawing every 2 frames); the camera and the world move on ones." "The eyes lead the head by 3 frames, then the brows, then the mouth." Every big move gets "an anticipation of 4-8 frames", "an overshoot of 10-20%", "a settle of 8-14 frames". "A bonk holds 3 frames (the hit-stop) before the recoil." "After every gag, a reaction: at least 0.5 s on his face."
- [source] Character design: head "about 45% of his body height", "The face is never smaller than 1/8 of the 9:16 frame height", one colour anchor (a red scarf) whose "tails trail 2-4 frames behind his moves".
- [source] README claim: "The first full render passed every automatic check and still looked like a horror movie. A fresh critic scored it **4.2 / 10**. After critic-driven fix rounds the same Short scored **7.9 / 10**." Links a tutorial video: https://www.youtube.com/watch?v=gH__ujN5Joo (not watched).

*OpenMontage Ink Theater* — [ink-theater/README.md](https://github.com/calesthio/OpenMontage/blob/d56b9ab8d55af571f53b13f74257dd8e2929bc74/ink-theater/README.md), [skills/creative/ink-theater.md](https://github.com/calesthio/OpenMontage/blob/d56b9ab8d55af571f53b13f74257dd8e2929bc74/skills/creative/ink-theater.md)
- [source] "The right way to animate a doodle *character* (walk / dance / wave / jump) is **not** hand-tuned math — it is **real motion-capture retargeted onto a stick figure**. An agent should only choose the character and choreograph named moves; it must never hand-tune motion."
- [source] `mocap/bvh2clip.mjs` converts a 3D BVH file to a compact 2D clip (per-frame joint tracks, hips-relative pose plus root motion). Twelve clips ship, all from the CMU Motion Capture Database, described as "free for all uses, research and commercial". "**NEVER loop one clip** (looping is what makes videos feel repetitive)."
- [source] Other primitives: closed-form damped-spring eases ("pure functions of progress, seek-safe"), 2D FABRIK IK for arms reaching a target, and line "boil" by stepping a `feTurbulence` seed at about 9 fps.
- [source] Method rule: "*If you can delete the mascot and the metaphor survives, it's decoration — redo it.*"
- [source] OpenMontage's generic `character-animation` pipeline is marked `stability: beta`, version 0.1; its QA schema checks only booleans such as `pivots_defined`, `poses_defined`, `motion_detected`, `frame_samples_checked`. — [pipeline_defs/character-animation.yaml](https://github.com/calesthio/OpenMontage/blob/d56b9ab8d55af571f53b13f74257dd8e2929bc74/pipeline_defs/character-animation.yaml)

*claude-talking-avatar* — [SKILL.md](https://github.com/naveenslog/claude-talking-avatar/blob/d256495027b7316cacc3c01e1f39f31f34058126/SKILL.md)
- [source] Uses our exact lip-sync tool differently: "**Mouth** = Rhubarb viseme (A-H, X) for shape × narration loudness for how open, smoothed over 3 frames. It closes as the voice fades. It is drawn in the lip line's own frame (rotated by tilt, bent by smile sag) and opens **downward** (jaw drop). Teeth show only on clearly open shapes, the tongue only on wide ones."
- [source] "**Life**: uneven deterministic blinks (some double), a head tilt alternating sides at each phrase start, a nod with loudness, a slow bob, a spring hop and a 0.15 s crossfade on every pose change."
- [source] Body acting is whole-pose swapping: "Match each phrase's meaning to a pose's `use`... Change pose about every 2-5 s." Passing the script text to Rhubarb makes "mouth shapes get more accurate".
- [source] Measuring lesson: "**Tilted faces need the tilt.**... A flat mouth on a slanted lip line... reads as a second, crooked mouth."

*remotion-dev-video-kit* — [.claude/CLAUDE.md](https://github.com/FireAmun/remotion-dev-video-kit/blob/c2d0bec7cc6ba00c536f6256306269da4fa23808/.claude/CLAUDE.md), [mouth.ts](https://github.com/FireAmun/remotion-dev-video-kit/blob/c2d0bec7cc6ba00c536f6256306269da4fa23808/src/components/mouth.ts)
- [source] Direction rule in its CLAUDE.md: "the whole video is animated scenes, not cards next to a mascot. One sentence = one scene with its own set; the character acts out what is being said (searching with a magnifier, typing on a laptop, celebrating...), and props/items land on the exact spoken word. A visual change every 1.5 to 3 seconds."
- [source] Lip sync is a two-state mouth driven by per-frame RMS with hysteresis (open above 0.55, close below 0.4) and `MIN_HOLD = 2` frames, "prevents single-frame flicker"; "talk gestures follow the voice loudness".
- [source] Process rule: "Daily runs only produce JSON for existing components. Do NOT write new component code during a daily run."

*stickman-video-director*
- [source] Its headline styles split in two: a "Model Engine" that "delivers storyboards & video-model prompts/clips" and a "Code Engine" that "renders voiced, captioned, SFX-mixed videos locally via FFmpeg". One style instruction reads "Draw whole contact poses with layered scenes, motivated changes and finite camera moves... Avoid default code-jointed limbs." — [SKILL.md](https://github.com/kaomei/stickman-video-director/blob/cec72bfbcbbf1a2efb5e46232c53223612fe23d9/skills/directing-stickman-videos/SKILL.md)

*HyperFrames (HeyGen)* — [README.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/README.md), [types/character.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/skills/hyperframes/references/types/character.md)
- [source] "a free, open-source framework (Apache 2.0) for turning HTML, CSS, JavaScript, media and seekable animations into deterministic MP4 videos"; installed with `npx skills add heygen-com/hyperframes`; needs Node 22.19 or newer. Showcase links include a "cartoon... 3D one-take trailer" MP4 (not watched).
- [source] Its character guidance: "Mood changes go through a take: anticipation, a squash, the new face, a settle. A face never snaps from one state to the next." / "Code moves every part at once, on one curve, by the same amount. Offset the parts (head leads, arms follow), vary the amounts, and never move both arms, both eyes or a crowd in unison." / "Contact sells it: feet on the ground, props held by the hand, eyes on what they look at." / "Lead the eye to where it will happen, play the action fast, and let its meaning land slowly: hold the reaction."
- [source] It says After Effects characters "come in through Lottie".

**Other named tools**
- [page] A November 2026 tools round-up describes a Piper + Rhubarb + Remotion + FFmpeg character pipeline; its one reported failure: "At viewing size, I could barely see its mouth move." The fix was bigger, more distinct mouth art ("distinct teeth and tongue shapes") with unchanged timing. — [proflead.dev](https://proflead.dev/posts/github-tools-for-ai-agent-video/)
- [snippet] Other repos surfaced but not opened: `thuann-vn/claude-3d-animated-shorts` (152 stars, three.js 3D characters), `qualixar/brief2mp4` (114 stars), `Matteoikarieth96/cartoon-shorts-skill` (38 stars, SVG + headless Chrome + ffmpeg), `chydevit/create-animation-2d`, `rajendrakrdangi/anima`, `uzi-090/cartoon-3d-short`, `digitalsamba/claude-code-video-toolkit`. — [GitHub search](https://github.com/search?q=claude+code+skill+cartoon+character+animation&type=repositories)

### Inferences
- The consistent difference from our setup is where the effort goes. These projects use cheaper rigs than a traced, bone-skinned SVG, and spend the effort on staging: a set per sentence, a camera that always moves, cuts on words, props that land on words, dense sound.
- Three of the independent projects (tooncast, cartoon-motion, Ink Theater) author arms by hand target with IK or by point triples rather than by joint angle. That makes "point at this object" or "hold this prop" a one-line statement and guarantees contact.
- Two projects that started with pose-hold-and-face-swap acting recorded that it read as stiff (make-short lesson 10) and moved life into the rig layer (lesson 45: automatic idle sway plus word-driven head bobs). That is a concrete, low-cost candidate for our host.
- For a talking host specifically, claude-talking-avatar's recipe is the closest match to our stack: Rhubarb shape multiplied by loudness, a 3-frame smooth, plus phrase-start head tilts and loudness nods.
- Star counts track marketing more than craft: the most technically careful write-ups here (cartoon-motion, tooncast) have 1-2 stars.

### Gaps
- No demo video was watched, so I cannot rank output quality. Demo GIFs/MP4s exist in the READMEs of stickman-video-director, make-short, HyperFrames and claude-talking-avatar.
- I found no Claude skill that authors Rive state machines or Lottie characters end to end; Lottie appears only as an import path (Remotion's `lottie.md`, HyperFrames). Searches for "stick-motion", "CharAI", "claude manim skill", "claude motion canvas" and "revideo" were not run separately; OpenMontage ships a `manim-usage.md` skill that I did not read.
- `claude-animated-shorts` source files beyond the README and the shared motion report were not read.

## 3. What do the viral Claude-made animation examples show, and what did authors share about process?

### Takeaway
The widely shared material falls into two waves: motion-graphics launch videos (Remotion + Claude Code, from January 2026) and code-drawn story shorts (October-November 2026). Where authors describe process at all, it is the same loop: measure a reference video frame by frame, lock the voice first, build stills, read contact sheets, fix, repeat for several rounds. I found no first-hand X, Reddit or Hacker News thread with process detail.

### Cited Findings
- [snippet] Remotion released Agent Skills in early January 2026, and a demo posted by the official Remotion X account on January 20, 2026 "racked up over 6 million views in days", per secondary coverage. — [ngram.com](https://www.ngram.com/blog/industry-news/remotion-skills-sh-ai-video-creation)
- [page] Remotion's prompt gallery entry "Launch Video on X" was made with Claude Code and Opus 4.6: a roughly 37 s, 1080x700, 30 fps product video specified as eight sequential scenes with palette, fonts, spring transitions and a named music track. The page gives no iteration history. — [remotion.dev/prompts](https://www.remotion.dev/prompts/launch-video-on-x)
- [page] A component vendor's write-up of a 55 s launch video lists three failure modes and fixes: scenes starting at local frame 0 "arrived as empty cards" ("No scene is allowed to arrive blank"; sliding scenes pre-roll their clocks 12-20 frames); a slide across a big tonal jump produced flat grey frames; and opacity and transform on one curve felt mechanical, so they were given different curves. "Transitions are chosen by tone, not by variety." — [dev.to/remocn](https://dev.to/remocn/making-a-launch-video-for-claude-opus-5-2jlo)
- [page] A vendor blog (Atlas Cloud, 2026-11-25, promotional) describes the October-November 2026 "What If" shorts trend: creators stating "3D code, not AI video"; one workflow video claiming an example "built 100% in code by Claude Opus 5.5"; techniques of blocky six-box characters, word timestamps for cuts and captions, "contact sheets of 15-20 stills to catch errors before a full render", and audio synthesised in numpy. It reports its own town "took six rounds of stills". View counts and model attributions are the creators' own claims. — [atlascloud.ai](https://www.atlascloud.ai/blog/tips/can-claude-make-animations)
- [source] The what-if-animation skill itself warns: "It never claims the viral channels are made with Claude or any other tool; nobody has said how they're made." — [README.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/README.md)
- [source] `claude-animated-shorts` says it is "The free Claude skill from the video 'How to Make Viral Animated Shorts Using Claude (Full Workflow)'" and ships "Seven measured reports", "38 full-size reference frames" and "20 contact sheets, one per reference short, 60 frames each (1,200 frames)". Its process is reference measurement, not prompting. — [README.md](https://github.com/mromidev/claude-animated-shorts/blob/e3b817b6afc6cd413466d43f11ba31209e034bbf/README.md)
- [source] That project's style bible measured 20 reference shorts: voice "3.5-4.1 words/s", loudness -14 LUFS, "Every sentence is illustrated literally; props carry the joke", lighting that "changes with story beats", characters that "receive scene light/shadow... cast ground shadows". — [STYLE_BIBLE.md](https://github.com/kayvox/storyworld-shorts/blob/7a170b70ed4c9e729baeb4df77bb4c99ce01b60d/references/STYLE_BIBLE.md)
- [page] A Codrops article reverse-engineering Anthropic's own Claude mascot animations found they are built "entirely from `<rect>` elements, no paths, no curves", animated with GSAP. Method: source clips slowed to 0.3x and every frame screenshotted. Findings: only the walk is fully tweened; the others are hand-drawn frame swaps ("You can't tween between pixel art shapes. You just draw them all."); a jump has a 0.1 s crouch, 0.42 s `sine.out` up and 0.2 s `power3.in` down ("The easing difference between up and down is what gives it natural gravity"); frame holds vary (85 ms default, 270 ms and 400 ms on key frames, 1.5 s on the last): "A flat rate makes it feel like a slideshow. Dynamic delays give it rhythm." — [Codrops, 2026-05-05](https://tympanus.net/codrops/2026/05/05/reverse-engineering-claude-ais-mascot-animations-with-svg-and-gsap/)

### Inferences
- "Other people get much better animation out of Claude" most plausibly refers to these story shorts. Their advantage is format, not rig: narrator-led stories with no talking host, many locations, constant camera movement and literal illustration of every sentence. None of the examples I could inspect shows a smoothly deforming illustrated character.
- The shared process element across every documented case is a reference to measure against plus several rounds of still review. Projects that publish a number report 2-6 rounds.
- The Codrops findings suggest that even Anthropic's own character animations rely on hand-authored frames with uneven holds rather than uniform tweening.

### Gaps
- No primary X, Reddit or Hacker News threads were found by search; x.com was not fetched. The 6-million-view figure is from secondary coverage only.
- I found no Anthropic-authored post about using Claude Code for video. The only Anthropic-adjacent item is a July 2025 gist titled "Remotion Claude.MD" by GitHub user ThariqS (357 stars) containing basic rules such as "Always use frame-based animations" and "it is forbidden to use the Math.random() API"; I did not verify the author's affiliation. — [gist](https://gist.github.com/ThariqS/3d446e7c7aa9eb94f468194deb73028f)
- "Made with Claude" SVG/CSS character animations from chat artifacts were not researched.

## 4. What does official guidance say (Remotion agent docs and skills, Anthropic)?

### Takeaway
Remotion's official skills are about correct, editable Remotion code, not character animation: they contain no guidance on rigs, acting, anticipation or lip sync. The relevant rules are frame-driven animation, `Easing.bezier`/`Easing.spring` inside `interpolate`, `perceptual-scale` for scale, and optional posterization. The skill version I read is 4.0.549, the same as our Remotion version.

### Cited Findings
- [page] Remotion's agent docs cover setup only: `npx create-video@latest --yes --blank`, `npx remotion skills add`, keep Studio running, start prompts with `/remotion-best-practices`. Sub-pages: Agent Skills, Plugins, WebMCP, Chatbot, Skills over MCP. Docs pages return Markdown if `.md` is appended. — [remotion.dev/docs/ai](https://www.remotion.dev/docs/ai/)
- [source] `remotion-dev/skills` contains one router skill, `remotion-best-practices` (version 4.0.549), with sub-skills: create, markup, interactivity, elements, maps, multimedia, captions, docs, license (the router also references studio, render, saas and upgrade). — [SKILL.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/SKILL.md)
- [source] Rule files under `remotion-markup/` relevant to animation quality: `timing.md`, `timing-props.md`, `sequencing.md`, `transitions.md`, `multi-scene-video.md`, `motion-blur.md`, `effects.md`, `light-leaks.md`, `color-correction.md`, `audio.md`, `sfx.md`, `audio-visualization.md`, `lottie.md`, `3d.md`, `text-highlights.md`, `measuring-text.md`, `google-fonts.md`, `local-fonts.md`, `gifs.md`, `images.md`. — [remotion-markup](https://github.com/remotion-dev/skills/tree/main/skills/remotion-best-practices/remotion-markup)
- [source] General rule: "Drive animations using `useCurrentFrame()` and `interpolate()`. CSS `transition` or `animation` will not render correctly". "Use `Easing.bezier()` and `Easing.spring()` to customize timing." Also: "Keep `useCurrentFrame()` in the smallest component that needs it." — [remotion-markup/REFERENCE.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-markup/REFERENCE.md)
- [source] `timing.md`: clamp both ends; example easings `Easing.spring({damping: 200})` ("A nice push movement with no bounce") and `Easing.bezier(0.16, 1, 0.3, 1)`; "When animating scale, if the output is linear, the perceived scale would be smaller the larger the scale gets" so use `output: 'perceptual-scale'`; multiple keyframes take an array of `n - 1` easings; `posterize: 3` samples "Only every 3rd frame" for an intentional lower frame rate. — [timing.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-markup/timing.md)
- [source] `sfx.md` lists 32 ready sound effects hosted at `https://remotion.media/` (whoosh, whip, page-turn, switch, ding, and meme sounds) for use with `<Audio>` from `@remotion/media`. — [sfx.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-markup/sfx.md)
- [source] `lottie.md` covers only loading and displaying a Lottie JSON with `@remotion/lottie` inside `delayRender`/`continueRender`. — [lottie.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-markup/lottie.md)
- [source] `3d.md`: wrap in `<ThreeCanvas>` with width and height; "No animations are allowed unless they are driven by `useCurrentFrame()`"; "Using `useFrame()` from `@react-three/fiber` is forbidden"; a `<Sequence>` inside needs `layout="none"`. — [3d.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/remotion-markup/3d.md)
- [source] The router says "Only render if the user is very explicit in asking for it" and prefers preview in Studio. — [SKILL.md](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/SKILL.md)
- [source] HyperFrames' official motion reference is the most specific vendor guidance on avoiding a generated look. "The same `power2.out` at 0.5 s on everything is the flat default that makes a film feel generated." "Exits are 40-50% shorter than their entrances." "Overlap: the next element starts when the previous is 30-50% done; fully sequential looks robotic, all at once looks cheap." Springs by damping ratio: "0.7-0.85 reads premium, 0.4-0.6 playful, under 0.3 a cartoon." "Cut at the fastest frame of a move." Listed "Defaults that look generated" include "breathing, floating or pulsing loops standing in for motion on titles and UI" and "every scene entering the same way", with the exception "A character's idle and overshoot are acting, not these". — [references/motion.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/skills/hyperframes/references/motion.md)
- [source] HyperFrames' review procedure: write notes as "`t=4.2s · where · problem → exact change · what stays`", rank P0/P1/P2, check a 360 px phone-width sheet, and "Never score the film out of 10: a score finds nothing to fix." It suggests a fresh sub-agent that sees only the storyboard and the sheets. Tooling warns on measurable craft faults such as more than 3 s with nothing changing and an empty first frame. — [references/review.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/skills/hyperframes/references/review.md)

### Inferences
- The official Remotion skills will not close the owner's gap: they make code correct and Studio-editable, and say nothing on character performance. The useful official-grade craft text is in HyperFrames' references, which are renderer-agnostic and can be applied in Remotion.
- Our stack already matches the Remotion skill version, so `interpolate` with `Easing.spring`, `perceptual-scale` and `posterize` should be available as documented (not verified against our installed package).

### Gaps
- I did not read `transitions.md`, `motion-blur.md`, `effects.md`, `audio.md` or `light-leaks.md` in full, so their rules are listed by name only.
- The skills repo was read at its default branch on 2026-12-11; I did not record its commit hash.

## 5. What failure modes do practitioners report for agent-made animation, and what fixes?

### Takeaway
The failure modes are consistent across sources and mostly not about the rig: everything on one curve at once, pose-hold plus face-swap acting, no anticipation or reaction hold, snapping or absent camera, flat even lighting with no depth, sparse sound, subjects too small, and self-review that passes numeric checks while the picture looks wrong. The best-evidenced fixes are measured targets taken from a reference video and an independent critic reading numbered frame sheets.

### Cited Findings

**Stiffness and uniform motion**
- [source] "Code moves every part at once, on one curve, by the same amount. Offset the parts (head leads, arms follow), vary the amounts". — [HyperFrames character.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/skills/hyperframes/references/types/character.md)
- [source] "**Holding poses and swapping faces reads stiff (6.5/10).** The reference beans squash and stretch, lean, anticipate and hold their reactions, and their mouths flap on dialogue." Later: "'Characters go still between beats' is a rig-layer fix (an automatic idle sway plus word-driven head bobs), not 6 directors keying it by hand." — [make-short lessons.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/lessons.md)
- [source] "Ban linear moves except for constant mechanical motion." — [cartoon-motion code-drawn-svg.md](https://github.com/Griff2325/cartoon-motion/blob/96ea1b04f2512698ae9faf0a1e110a5a426a4570/skills/cartoon-motion/references/code-drawn-svg.md)
- [source] Counter-rule against over-correcting: "Avoid applying all principles mechanically or endlessly floating the whole character." — [cartoon-motion SKILL.md](https://github.com/Griff2325/cartoon-motion/blob/96ea1b04f2512698ae9faf0a1e110a5a426a4570/skills/cartoon-motion/SKILL.md)
- [page] Emil Kowalski (updated 2026-12-11) on agents' default UI motion: an element scaling in from `scale(0)` "looks like the element comes out of nowhere"; "Start from `scale(0.95)`, not `scale(0)`"; entering or exiting uses ease-out, on-screen moves use ease-in-out, linear only for constant motion; "Exit animations can be ~20% faster than entrance"; his method is to write the reasoning into a strict skill. These are UI rules, not character rules. — [aiforui.dev](https://aiforui.dev/agents-with-taste)

**Measured gaps between an agent's film and a professional reference** — [motion.md](https://github.com/kayvox/storyworld-shorts/blob/7a170b70ed4c9e729baeb4df77bb4c99ce01b60d/references/reports/motion.md) (identical file in mromidev/claude-animated-shorts). All [source]; numbers are the author's measurements of one reference channel.
- Camera: "Our camera moves are 3-frame snaps; the reference glides"; reference moves are "symmetric ease-in-out: ~10 f in, ~10 f out, ~23 f total". "The reference camera is almost never dead still. 65 % of frames move. Even in quiet frames it keeps pushing in (0.14 %/f median)." Ranked the top fix: "This is the biggest 'cheap' tell in our film."
- Walks: reference body bob "3-7 % of height; ours is 1.7 %"; lean "swings from 1° to 7° every step"; a step takes "9-12 f; ours takes 15 f"; "The stance foot sticks to the ground; ours skate 13-60 % in side views."
- Blinks: reference "every 0.5-2.3 s, 4 frames (half / shut / shut / half), plus one on every expression swap. Ours blink every 4 s and only open/shut."
- Reaction timing: expression or action change lands "0-3 f **before** the word onset"; theirs was "about 2 f late".
- Anticipation and impact: reference spear throw "3 f to lower, **~6 f held back, a 1-frame thrust**, impact flash + 4-5 f ring, contact on the word onset"; their hammer had "no held wind-up, strike too slow, burst too long".
- Idle: the reference has no idle loops: "frozen to 0.01-0.8 px over 32 f"; their background extras waving continuously were "too busy". Also "No line boil, no squash/stretch, no smears" in that reference.
- Talking mouth in the reference: "smooth shapes changing on ones (line, rect with teeth, open with tongue, wide); r ≈ 0.47 with the voice RMS; the mouth leads by 0-1 f".
- A measurement warning: an earlier camera conclusion "came from an integer phase correlation that cannot see motion below ~4 px/f. It is wrong."

**Camera, staging, depth**
- [source] "'Shot size every 2-3 s' got over-applied into constant whips and dutch close-ups. The reference camera is mostly calm and eased; the variety comes from the cut points, not from motion everywhere." / "Wide shots with tiny characters are dead air in 9:16. Faces should be 30-40% of the frame height in close-ups, and a wide shot lasts 1 s at most." / "Only about 9 of 22 beats were visible at their word. Build the shot list FROM the beat list: one beat, one readable frame." — [make-short lessons.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/lessons.md)
- [source] "A thin or empty set is the main giveaway of a cheap short." Bar: "Three depth layers in every frame", "20+ kinds of props per location, tied to the story", "The world reacts to every event." — [storyworld-shorts SKILL.md](https://github.com/kayvox/storyworld-shorts/blob/7a170b70ed4c9e729baeb4df77bb4c99ce01b60d/SKILL.md)
- [source] Contact: "When a character hammers, welds, pushes, knocks or grabs something, the tool or hand meets the object on an explicit contact frame. On that same frame the object reacts... and an SFX plays. No miming in the air next to a prop." — same file
- [source] Hook rule for shorts, called "the biggest retention lever": "Frame 0 is physical action already going wrong... Never a calm establishing shot, a still pose or a slow reveal", with a sound effect on frame 0. — same file
- [source] "Never cut to an empty frame... (start a pop at `t + 3`, not `t - 1`)"; tooncast: "The main picture of a shot must be there on its first frame". — [what-if traps.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/traps.md), [tooncast lessons.md](https://github.com/rkstory1/tooncast/blob/d87cd7833aae6e3e4954365769814629972744ae/references/lessons.md)

**Flat compositing and the vector look**
- [source] "Why code-drawn characters usually look bad": "Code invites shapes that are easy to compute: ellipses, circles, single-width strokes and symmetric everything"; "Everything outlined in the same weight of pure black"; "Flat fills with no light, or a single gradient"; "Cute-by-default proportions". — [cartoon-motion code-drawn-svg.md](https://github.com/Griff2325/cartoon-motion/blob/96ea1b04f2512698ae9faf0a1e110a5a426a4570/skills/cartoon-motion/references/code-drawn-svg.md)
- [source] what-if fixes: rim light on every character, `LightVeil` contrast pass ("nothing is evenly lit"), blurred foreground, grain on twos "to take the vector edge off", "Nothing bright competes with the face... props sit a step darker than the character". — [look.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/look.md), [traps.md](https://github.com/kelano86/what-if-animation/blob/8092fb5e825e55456d1d47fec0ebf595cb93cc0d/references/traps.md)
- [source] Projects disagree on grain: what-if adds it; make-short records "Grain hurts the look. The reference is clean."; storyworld-shorts says "No grain." Each matches its own reference style.

**Sound**
- [source] "An SFX on every event. -14 LUFS"; SFX timed "to the visible impact, not the word start"; "Drive the SFX from data... so a re-cut never breaks the sound." — [storyworld-shorts SKILL.md](https://github.com/kayvox/storyworld-shorts/blob/7a170b70ed4c9e729baeb4df77bb4c99ce01b60d/SKILL.md), [make-short lessons.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/lessons.md)
- [source] Agents cannot hear: "The critic can't hear audio from frames, so verify the sound separately"; HyperFrames: "the sound was measured, not heard"; talking-avatar: "say 'audio measured, not heard' unless someone listened." — same make-short file, [HyperFrames review.md](https://github.com/heygen-com/hyperframes/blob/5d7283867153d4841e0371d36b732186931147c6/skills/hyperframes/references/review.md), [talking-avatar SKILL.md](https://github.com/naveenslog/claude-talking-avatar/blob/d256495027b7316cacc3c01e1f39f31f34058126/SKILL.md)

**Self-review**
- [source] "Passing the numbers doesn't mean it looks right. The gate passed 37/37 while the night insert was a magenta wash". "Always get an independent critic with side-by-side reference sheets. My own eye graded 2 points too high." "Verify the critic too" (it mis-estimated caption size). "A defect that shows up in many beats is a RIG bug, not a shot bug." "When gains drop to about 0.3 a round, look for a systemic lever, not more shot fixes" (theirs was rendering at 720x1280 and upscaling). — [make-short lessons.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/lessons.md)
- [source] The same repo's QA checklist takes the opposite line on scoring: "pass/fail, never scores... Never give marks like '8/10'", with automatic checks for single-frame pops and frozen stretches over 1 s. — [qa-checklist.md](https://github.com/nocodehack/make-short/blob/5a17d351343c2b5422d3ebda244c349c98ea9397/references/qa-checklist.md)
- [source] Lip sync readability: mouth flapping "9 times a second looks wrong" (tooncast); a correctly synced mouth too small to see at viewing size (proflead, [page]).

### Inferences
- Mapped onto our pipeline, the most likely sources of "something is still missing", in order of evidence strength: (1) the host is on screen in one framing for long stretches instead of the picture changing every 2-3 s with the sentence; (2) acting keyed as pose-to-pose on one curve with no part offsets, held wind-ups or reaction holds; (3) camera static or linear; (4) flat lighting with no rim, pool or foreground layer; (5) too few sound effects tied to visible actions; (6) blinks too rare and only open/shut. These are inferences from other people's reports; I have not seen our renders.
- A reference-measurement step is the practice most associated with large gains: pick one professional short in the target style, extract contact sheets, and measure cut rate, camera speed, blink rate and reaction lead, then set our numbers to those.
- An independent critic (a fresh sub-agent given only numbered frame sheets and the reference sheets) is supported by one detailed case (4.2 to 7.9 over six rounds, self-reported). The same author warns that the critic's claims need checking at full resolution.
- Advice conflicts on idle motion: one measured reference has none, while tooncast, make-short and talking-avatar add breathing and sway. The reconcilable reading is that idle life suits a host who is talking to camera, and background or non-speaking figures should stay still until cued.

### Gaps
- All quality claims are self-reported by repo authors; no independent evaluation exists for any of them.
- The measured numbers in `motion.md` describe one reference channel's style (narrated story shorts, no talking characters) and may not suit a talking popular-science host.
- I found no practitioner write-up that specifically covers a traced-illustration SVG character with bone-skinned arms, so there is no direct evidence on whether that rig choice itself helps or hurts.
