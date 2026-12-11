# Constructing 2D cutout character rigs in code (SVG / React, Remotion 4)

Research date: 2026-12-11. Target: SVG characters in React, rendered frame by frame in Remotion 4, 1080x1920, 30 fps, headless Linux, no GPU/WebGL.

**Access note (important for the report writer).** The session's network allowlist blocked direct fetches of most primary documentation hosts: `helpx.adobe.com`, `www.remotion.dev`, `docs.toonboom.com`, `battleaxe.co`, `esotericsoftware.com`, `www.ryanjuckett.com`, `courses.ideate.cmu.edu`, `www.schoolofmotion.com`. Only `github.com` pages were read in full (Rhubarb README + LICENSE + releases, flubber README, d3-interpolate-path README, Remotion's `interpolate-path.mdx` doc source). For the blocked hosts, findings below come from **search-engine result summaries of those pages**, not from reading the full page. Those items are marked "(via search summary)". Anything I could not source at all is in Gaps or explicitly labelled as an inference / general practitioner knowledge.

---

## 1. Standard part hierarchy, pivot placement, and how joints are hidden

### Takeaway
All cutout pipelines use the same tree: a root/master transform, then hips/torso, with neck->head and each limb chain (upper->lower->hand/foot) parented down the tree, and every part rotating about a pivot placed at the centre of its joint. Joints are hidden in one of four ways: overlapping circular ends with the pivot at the circle centre, a colour "patch" layer over the seam, a single stroked path for the whole limb (rubber hose), or mesh/vertex weighting across the joint.

### Cited Findings
- Toon Boom Harmony defines pegs as layers with no drawing, "used strictly to offset and transform drawings that are under their hierarchy"; the suggested hierarchy runs torso -> neck -> head, with arms rigged to the torso and legs rigged to the hips. (via search summary) — [Toon Boom Harmony 24, How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html)
- Harmony's documented rigging sequence is: Adding Pegs -> Rigging the Head -> Rigging the Body -> Creating a Hierarchy -> Adding the Master Peg -> Creating the Keyframes -> Setting the Pivots. (via search summary) — [Harmony 12.2 rigging docs index / Anchors and Props](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/anchors-props.html)
- Harmony docs: when placing rotation pivots, "make sure they are positioned at the centre of the articulation". (via search summary) — [Toon Boom, Fixing the Articulations](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/fix-articulations.html)
- Patch articulation (Harmony): a colour-fill patch drawn on a third layer covers the joint lines; it is cut from the part's drawing leaving a small overlapping zone, and the patch node is placed in front of the piece it covers. Documented example: the elbow patch is parented to the (upper) arm and connected in front of the forearm. (via search summary) — [Toon Boom, Patch Articulation](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/patch-articulation.html)
- Auto-Patch (Harmony): outline is drawn on the Line Art layer and colour on the Colour Art layer; "you can draw your two pieces with their complete lines overlapping each other in semi-circles and the Auto-patch module will create a perfect articulation". It works by cutting away overlapping colour art with the part's own line art. (via search summary) — [Toon Boom, About Auto-Patch Articulations](https://docs.toonboom.com/help/harmony-22/premium/rigging/about-auto-patch-articulation.html); [Toon Boom Help Centre, How does the Auto-Patch node work?](https://helpcentre.toonboom.com/hc/en-ca/articles/45598439632275-How-does-the-Auto-Patch-node-work)
- For angular (non-round) knees, a Toon Boom forum answer suggests using an Underlay cutter on the outside of the knee so the corner stays sharp while auto-patch is kept. Community advice, not official docs. (via search summary) — [Toon Boom forum](https://forums.toonboom.com/t/rigg-solutions-for-angular-knees-that-are-easy-to-animate/21978)
- The "most universal" cutout joint is two overlapping circles: rotation pivots at the circle's centre "and therefore the joint never breaks". Variants exist where the overlapping circles occupy only part of the limb width, which can look more organic. (via search summary; forum post, not vendor docs) — [Adobe community, types of joints used in digital cutout animation](https://community.adobe.com/questions-540/types-of-joints-used-in-digital-cutout-animation-106544)
- Duik (After Effects): the "structures" system lets a rig be built independently from the artwork; practical instruction is to move each part's anchor point to the centre of its round joint. (via search summary of course descriptions) — [Skillshare, Character Rigging With Duik Bassel (Jake Bartlett)](https://www.skillshare.com/en/classes/character-rigging-with-duik-bassel/1265117639); [Skillshare, Complete Beginner's Guide on Duik Angela Rigging](https://www.skillshare.com/en/classes/complete-beginners-guide-on-duik-angela-rigging/1473176362)
- Rive: vector paths can be bound to bones through their vertices and Bezier handles; raster images are bound through mesh vertices. Rive assigns initial weights automatically; weights are editable per vertex; blending weights on vertices near a joint gives a smoother bend. Auto-Weights uses the nearest bone, with Blend and Influence (max bones per vertex) settings. (via search summary) — [Rive docs, Bones](https://rive.app/docs/editor/manipulating-shapes/bones)
- Rive: joints are where bones connect and are not separate objects in the hierarchy; moving a joint changes the length and rotation of the connected bones. (via search summary) — [Rive docs, Bones](https://rive.app/docs/editor/manipulating-shapes/bones)
- Rive IK constraint: applied to the last bone in a chain with a target; "Bone Count" sets how far up the chain it reaches; "Strength" blends FK/IK; with multiple IK constraints at 100% the lower one in the list wins. (via search summary) — [Rive docs, IK Constraint](https://rive.app/docs/editor/constraints/ik-constraint)
- Spine IK constraint options: **Bend direction** (flips which way the child bone rotates; keyable), **Stretch** (bones scale when target is beyond combined length), **Softness** (two-bone only; bones slow down approaching full extension so they do not snap straight; value = distance from max reach where slowing starts), **Compress/Uniform**, and **Mix** (0-100; intermediate mixes can flip rotation direction). Stretch does not apply when softness > 0. (via search summary) — [Spine User Guide, IK constraints](https://en.esotericsoftware.com/spine-ik-constraints)
- Adobe Character Animator puppet structure: a Head group and Body group; head views `Frontal`, `Left Quarter`, `Left Profile`, `Right Quarter`, `Right Profile` sit at the top of the Head group for the Head & Body Turner behaviour; each eye is its own group (`Left Eye`, `Right Eye`) containing eyeball, pupil, blink and eyelid layers; a `+` prefix on a layer name makes it warp independently of its parent. (via search summary) — [Adobe, Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html)
- Moho: a switch layer is a specialised bone layer (shows one child at a time); "Interpolate sub-layers" in switch layer properties gives smooth transitions between e.g. mouth shapes; smart bones cannot influence layers nested inside a switch layer, so head-turn and mouth-switch controls must be structured deliberately. (via search summary) — [Moho manual, Switch Layers](https://www.lostmarble.com/moho/manual/switch_layers.html); [Lost Marble forum](https://www.lostmarble.com/forum/viewtopic.php?p=217899)

### Inferences
- **SVG/React mapping of the standard tree** (my synthesis of the Harmony/Duik/Spine structure; each node = a `<g transform="translate(px,py) rotate(a)">` whose local origin IS the pivot, so children are positioned relative to the parent's joint):
  ```
  Root (master peg: position, scale, flip)
  └─ Hips (pivot: pelvis centre)            ← legs hang here, so torso lean does not drag the feet
     ├─ Leg.Far:  Thigh (pivot hip) → Shin (pivot knee) → Foot (pivot ankle)
     ├─ Torso (pivot: waist / bottom-centre of ribcage)
     │  ├─ Arm.Far:  UpperArm (pivot shoulder) → Forearm (pivot elbow) → Hand (pivot wrist)
     │  ├─ Neck (pivot: base of neck, inside torso shape)
     │  │  └─ Head (pivot: base of skull / chin-neck contact, NOT head centre)
     │  │     ├─ Face plane (eyes, brows, nose, mouth; slides for head turn)
     │  │     ├─ Hair back / hair front, ears
     │  └─ Arm.Near: UpperArm → Forearm → Hand
     └─ Leg.Near: Thigh → Shin → Foot
  ```
  Draw order is separate from parent order (as in Spine's slots and Harmony's composite/Z-nudge): the far arm and far leg must paint *behind* the torso while still being transformed *by* the torso. In SVG there is no z-index, so either (a) render the far limbs in an earlier sibling `<g>` that receives the same accumulated torso transform, or (b) compute world matrices in JS (forward kinematics) and emit a flat, depth-sorted list of parts. Option (b) is the most robust for code rigs and also yields world joint positions for IK and rubber-hose paths.
- **Unbreakable joint recipe in SVG:** draw each limb segment as a "capsule" (a line with `stroke-linecap="round"`, or a rect with `rx = width/2`); put the pivot at the centre of the end-cap circle; make both segments the same width at the joint. Because both parts contain the same full circle centred on the pivot, any rotation keeps the silhouette closed. This is exactly the overlapping-circles joint cited above.
- **Outlined characters:** a stroke outline on each capsule will show the seam where the parts overlap. Three fixes that mirror the Harmony techniques: (1) patch: draw a fill-only circle (no stroke) at the joint on top, parented to the upper segment, i.e. Harmony's patch articulation; (2) "outline-behind" pass: render all limb parts twice, first a pass with thick dark stroke, then a pass with fill only on top, so interior seams vanish (equivalent to auto-patch cutting colour art over line art); (3) single stroked path limb (rubber hose) drawn twice: thick dark stroke under a thinner coloured stroke.
- **Mesh deformation (Spine/Rive weights) has no native SVG equivalent**; the code analogue is recomputing path control points per frame (e.g. limb outline as a Bezier whose control points follow the bones). For a Remotion SVG rig, rubber-hose paths and capsule joints cover almost every case that meshes are used for in Spine/Rive.
- Pivot at the *base* of the head (not centre) makes nods and tilts read as neck motion; this is standard practitioner guidance but I did not capture a direct quote for it.

### Gaps
- Could not read the Toon Boom, Adobe, Spine or Duik documentation pages in full (hosts blocked); exact wording on pivot positions for each named body part was not retrieved.
- No official Duik documentation (rxlab.guide / duik docs) was retrieved; Duik findings rest on course descriptions only.
- Spine meshes/weights/slots/draw-order pages were not retrieved; the slot/draw-order statement in Inferences is from general knowledge of Spine, not a fetched source.

---

## 2. Rubber-hose limbs and 2-bone IK: the maths

### Takeaway
Two-bone IK is a closed-form law-of-cosines solve (elbow angle from the shoulder-target distance, shoulder angle from atan2 minus an offset), with two mirror solutions selected by a bend-direction sign. A rubber-hose limb is one stroked path from shoulder to hand whose bend point is the IK elbow; a "bend radius" parameter rounds the corner from sharp to a full arc.

### Cited Findings
- Core formula (same across sources): `cos(theta2) = (x^2 + y^2 - L1^2 - L2^2) / (2 * L1 * L2)`, with the shoulder angle recovered using atan2 of the target minus an offset depending on the elbow angle. Reach limits are `|L1 - L2|` and `L1 + L2`; out-of-range targets show up as the cosine falling outside [-1, 1]. (via search summary) — [Ryan Juckett, Analytic Two-Bone IK in 2D](https://www.ryanjuckett.com/analytic-two-bone-ik-in-2d/)
- The CMU reference gives the same closed form and returns both the elbow-up and elbow-down solutions; shoulder = atan2 direction +/- a law-of-cosines/sines correction; `theta1 = theta - alpha`, `theta2 = pi - beta`. (via search summary) — [CMU 16-375, two-link IK sample](https://courses.ideate.cmu.edu/16-375/f2024/text/code/lecture-samples/two-link-ik.html); [CMU two-link kinematics reference](https://courses.ideate.cmu.edu/16-375/f2023/text/reference/two-link-kinematics.html)
- atan2 is preferred over arctan because its range (-pi, pi] resolves the quadrant; the two IK solutions correspond to "elbow-up" and "elbow-down". (via search summary) — [Modern Robotics, Inverse Kinematics (Cambridge)](https://www.cambridge.org/core/books/modern-robotics/inverse-kinematics/C98C1958551678B2C1ECE911C9CDA745)
- RubberHose (Battle Axe) controls: **Hose Length** = the pixel distance between the two controllers at which the hose is pulled straight; closer than that, the hose bends; it can be stretched past that length. **Bend Radius**: at 0 the hose has a single sharp bend point, at 100 the curve is spread across the whole hose; below 0 creates an overlapping loop, above 100 exaggerates roundness. **Realism**: acts as a foreshortening effect / preserves limb length when turned up; **Bend Direction** flips the side of the bend and acts like a multiplier; **Auto Rotate** can rotate the hand/foot controller according to the bend. (via search summary) — [Battle Axe, RubberHose controls](https://battleaxe.co/docs/rubberhose-controls); [RubberHose 2 help, controls](https://help.battleaxe.co/rubberhose2/controls); [School of Motion, Duik vs RubberHose](https://schoolofmotion.com/blog/duik-vs-rubberhose)
- RubberHose builds limbs from shape layers (a stroked path between two controllers) rather than from traditional IK bone chains. (via search summary) — [School of Motion, RubberHose 2 review](https://www.schoolofmotion.com/blog/rubberhose-2-review)
- Spine's "softness" exists because plain two-bone IK snaps visibly when the limb reaches full extension; softness makes the bones slow as they approach straight. (via search summary) — [Spine User Guide, IK constraints](https://en.esotericsoftware.com/spine-ik-constraints)

### Inferences
- **Ready-to-code 2-bone IK** (derived from the cited law-of-cosines form; standard, but the code below is my own and should be unit-tested). S = shoulder, T = target hand, L1/L2 = bone lengths, `bend` = +1 or -1:
  ```ts
  function twoBoneIK(S:{x:number,y:number}, T:{x:number,y:number}, L1:number, L2:number, bend:1|-1) {
    const dx = T.x - S.x, dy = T.y - S.y;
    const dRaw = Math.hypot(dx, dy);
    const d = Math.min(Math.max(dRaw, Math.abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4); // clamp reach
    const base = Math.atan2(dy, dx);
    const cosA = (L1*L1 + d*d - L2*L2) / (2 * L1 * d);   // angle at shoulder between S->T and upper bone
    const a = Math.acos(Math.min(1, Math.max(-1, cosA)));
    const shoulder = base + bend * a;                     // world angle of upper bone
    const E = { x: S.x + L1*Math.cos(shoulder), y: S.y + L1*Math.sin(shoulder) }; // elbow
    const forearm = Math.atan2(T.y - E.y, T.x - E.x);     // world angle of lower bone
    return { shoulder, elbowLocal: forearm - shoulder, E, forearm };
  }
  ```
  Equivalent closed form for the elbow position without trig: with `a = (L1^2 - L2^2 + d^2) / (2d)` and `h = sqrt(max(0, L1^2 - a^2))`, unit vector `u = (T - S)/d` and perpendicular `n = (-u.y, u.x)`: `E = S + a*u + bend*h*n` (circle-circle intersection). In SVG's y-down coordinate system the visual sense of `bend` is mirrored; pick the sign empirically per limb (elbows bend back, knees bend forward) and flip it when the character is mirrored with `scale(-1,1)`.
- **Clamping and stretch:** clamp `d` (as above) to avoid NaN from `acos`. For "stretchy" cartoon limbs, when `dRaw > L1+L2` scale both bones by `dRaw/(L1+L2)` (Spine's Stretch). For soft extension, remap `d` near the limit with a smooth curve (Spine's Softness) so the elbow does not pop when the arm straightens.
- **Rubber-hose path from the IK result:**
  - Sharp-to-round corner: `M S L E L T` rendered with `stroke-linejoin="round"` and `stroke-linecap="round"` gives a jointed limb with no seam (bend radius = 0).
  - Rounded hose: quadratic Bezier `M S Q C T`. A quadratic Bezier with control point C passes through `(S + 2C + T)/4` at t = 0.5, so to make the curve pass through the IK elbow E use `C = 2E - (S + T)/2`. That is the "bend radius = 100" look (curve spread over the whole hose).
  - Intermediate bend radius r in [0,1]: fillet the corner. Take points `P1 = E + (S - E) * r` and `P2 = E + (T - E) * r` and emit `M S L P1 Q E P2 L T`. r = 0 is the sharp joint; r = 1 is the single quadratic through S, E-controlled, T. (This is my construction to reproduce the RubberHose control, not Battle Axe's actual expression, which I could not read.)
  - Note that a quadratic through E is longer/shorter than L1 + L2, so hose length is not exactly preserved; RubberHose's "Realism" control addresses the same issue. If constant length matters, solve for the bend offset `h` numerically so that `getLength()` of the path (available in `@remotion/paths`) equals L1 + L2.
  - Style: one `<path fill="none" stroke={skin} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round">`; for an outline, draw the same path underneath with a darker stroke of width `w + 2*outline`. Sleeves = a second path over part of the same curve (use `stroke-dasharray` with the sleeve length, or evaluate a sub-curve).
  - Tapered limbs (thick upper arm, thin wrist) cannot be done with a single SVG stroke (stroke width is constant). Options: build a filled outline polygon by offsetting the centre curve by a varying half-width along the normal, or stack two or three strokes of different widths over sub-ranges.
- Hand orientation: default to the forearm angle (RubberHose "auto rotate"), plus an animatable offset.

### Gaps
- Juckett's article, the CMU sample code and the Battle Axe docs could not be fetched in full (hosts blocked); only search summaries were available. The code above is derived, not copied, and was not executed in this session.
- I found no source describing RubberHose's internal path expression; the fillet construction is an approximation of the documented behaviour.

---

## 3. Head turns and 2.5D parallax faces

### Takeaway
Cutout head turns are built either by interpolating a small set of drawn extreme poses with a 2D controller (Joysticks 'n Sliders, Moho smart bones) or by swapping discrete views (Character Animator's Frontal/Quarter/Profile) optionally combined with parallax offsets of the face features. In code, the same effect is a `(turnX, turnY)` pair in [-1, 1] that translates face layers by depth-weighted amounts inside a clip of the head shape.

### Cited Findings
- Joysticks 'n Sliders creates a joystick controller on the stage that interpolates between extreme poses; it is used for head turns, head tilts and other facial rigging such as mouth selectors. (via search summary) — [School of Motion, Facial Rigging Techniques in After Effects](https://www.schoolofmotion.com/blog/facial-rigging-after-effects)
- A full head-turn tutorial using Joysticks 'n Sliders (Chris Koelsch) covers head turn plus mouth, eye and eyebrow rigs. (via search summary) — [aescripts, Advanced head rig with Joysticks 'n Sliders](https://aescripts.com/learn/tnt-tuts---advanced-head-rig-in-after-effects-using-joysticks-n-sliders)
- Character Animator: discrete head views named `Frontal`, `Left Quarter`, `Left Profile`, `Right Quarter`, `Right Profile` are switched by the Head & Body Turner behaviour. (via search summary) — [Adobe, Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html)
- Character Animator also has a face "Parallax Strength" parameter in the Face behaviour that shifts facial features for a pseudo-3D turn; users have asked for manual per-view feature positions because the automatic parallax is limited. (via search summary; forum threads) — [Adobe community, head turn parallax](https://community.adobe.com/questions-571/head-turn-parallax-253291); [Adobe community, manual parallax setup request](https://community.adobe.com/feature-requests-572/manual-parallax-setup-1427957)
- Moho approach: head turns are driven by smart bones (a control bone whose rotation plays back a stored set of point/layer deformations); mouth poses are split into Mouth/Teeth/Tongue layers so teeth and tongue can be offset during the turn for depth; reference layers can replace duplicated layers for turned views. (via search summary; forum posts) — [Lost Marble forum, head rotation and movement](https://www.lostmarble.com/forum/viewtopic.php?p=190577); [Lost Marble forum, Face Planes for Accurate Turns](https://www.lostmarble.com/forum/viewtopic.php?p=215992)

### Inferences
- **Joystick interpolation model** (my description of how such tools are commonly set up: a neutral pose plus right/left/up/down extremes; I could not verify the exact five-pose statement in a source): every animatable property p is `p = p0 + max(x,0)*(pR - p0) + max(-x,0)*(pL - p0) + max(y,0)*(pU - p0) + max(-y,0)*(pD - p0)`. In code this is trivial: store per-feature offsets for the four extremes and blend.
- **Procedural parallax head (recommended for code):** treat the head as a sphere of radius R seen from the front. Give each feature a depth weight k (how far in front of the rotation centre it sits):
  - nose k ~ 1.0 (moves most), mouth ~ 0.85, eyes ~ 0.8, brows ~ 0.8, cheeks/blush ~ 0.6, head outline 0, ears ~ -0.3 to -0.5 (move opposite), back hair ~ -0.6, front hair/fringe ~ 0.9. (Values are starting points of mine, to be tuned by eye.)
  - `dx = turnX * k * R * s`, `dy = turnY * k * R * s` with s ~ 0.25-0.35 for a 3/4 turn.
  - Foreshortening: scale features horizontally by roughly `cos(theta)` where `theta = turnX * maxAngle`; the far eye should narrow more than the near eye (`scaleX_far = 1 - 0.35*|turnX|`, `scaleX_near = 1 - 0.1*|turnX|`), and the far eye can slide partially outside the head clip.
  - Clip the whole face group with `<clipPath>` of the head shape so features slide "around" the head instead of off it.
  - Shift the head outline itself asymmetrically (jaw/chin moves toward the turn direction, back of skull bulges the other way) by blending two or three path variants with `interpolatePath` (see section 6); keep the same command structure in all variants.
  - Swap discrete assets at thresholds where interpolation cannot work (nose shape front vs. 3/4, ear visibility), as Character Animator does with named views.
- Range advice: parallax-only turns hold up to roughly a 3/4 view; a true profile needs dedicated artwork (consistent with Character Animator shipping separate Profile views).

### Gaps
- School of Motion and aescripts pages were not readable in full; I could not confirm the precise number of poses Joysticks 'n Sliders requires or its interpolation maths from a primary source.
- No fetched source gives numeric parallax depth ratios; the k values above are my starting estimates.

---

## 4. Mouth shapes / viseme sets and mapping audio or timestamps to mouths; Rhubarb on Linux

### Takeaway
Three de facto standards cover almost all cutout work: Preston Blair / Papagayo (about 9-10 shapes), Adobe Character Animator (14 named mouths = 11 audio visemes + Neutral/Smile/Surprised), and Rhubarb Lip Sync (6 basic shapes A-F + optional G, H, X). Rhubarb is MIT-licensed, ships Linux binaries, runs as a CLI on WAV/OGG and emits JSON `mouthCues` with start/end seconds, which maps directly onto Remotion frames.

### Cited Findings
**Rhubarb Lip Sync** (read in full from GitHub):
- Mouth shapes: **A** closed mouth for P, B, M; **B** slightly open with clenched teeth, used for most consonants (K, S, T etc.) and the EE sound; **C** open mouth for vowels like EH, AE, also used as an in-between; **D** wide open for AA as in "father"; **E** slightly rounded for AO ("off") and ER ("bird"); **F** puckered lips for UW, OW, W; **G** upper teeth on lower lip for F, V (extended); **H** long L with tongue raised behind upper teeth (extended); **X** idle/rest position for pauses (extended). The six basic shapes A-F are the minimum to draw. — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)
- "Rhubarb Lip Sync is currently available for Windows, macOS, and Linux", distributed as prebuilt releases. — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)
- Latest release listed: **1.14.0** (page shows "03 Apr", year not shown in fetched content; five release assets). — [Rhubarb releases](https://github.com/DanielSWolf/rhubarb-lip-sync/releases)
- Licence: "Rhubarb Lip Sync is released under the MIT License (MIT)". Bundled dependencies (PocketSphinx/sphinxbase, CMU acoustic model, Boost, WebRTC, libogg/libvorbis, Flite, etc.) are all under MIT, BSD-style or similarly permissive licences. — [Rhubarb LICENSE.md](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/LICENSE.md)
- Input formats: WAVE (.wav) and Ogg Vorbis (.ogg) only. — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)
- Recognizers: `pocketSphinx` (default; English only, generally good results) and `phonetic` (language-independent, recognises sounds rather than words, less precise; recommended for non-English recordings). — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)
- CLI options: `-r/--recognizer pocketSphinx|phonetic`; `-f/--exportFormat tsv|xml|json|dat` (default tsv); `-d/--dialogFile <txt>` (plain text of the spoken dialog, ASCII/UTF-8; the README recommends always supplying it); `--extendedShapes` (default `GHX`; empty string = basic shapes only); `--datFrameRate` (dat only, default 24); `--datUsePrestonBlair` (dat output with Preston Blair names); `-o/--output`; also `--machineReadable`, `--quiet`, `--threads`, logging options. — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)
- JSON output: top-level `metadata` (`soundFile`, `duration`) and `mouthCues` array of `{ "start": 0.00, "end": 0.05, "value": "X" }` (seconds). — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)

**Adobe Character Animator:**
- The standard template's Mouth group has 14 mouth shapes: three camera-driven expression shapes (`Neutral`, `Smile`, `Surprised`) and eleven audio-driven visemes. Layer names must match exactly. Only Neutral/Smile/Surprised come from the webcam; everything else is driven from audio. (via search summary) — [Adobe Learn, Lip sync mouth shapes](https://www.adobe.com/learn/adobe-character-animator/web/lip-sync-mouth-shapes)
- The eleven viseme names are `Aa` (often written "Ah"), `D`, `Ee`, `F`, `L`, `M`, `Oh`, `R`, `S`, `Uh`, `W-Oo`. (via search summary) — [Adobe community, standard list of Ch mouth positions](https://community.adobe.com/questions-571/what-is-the-standard-list-of-ch-mouth-positions-254561). Note: the search summary of the Adobe Learn page rendered two names as "O" and "W-Ow", which conflicts with the community/export-doc list (`L`, `W-Oo`); the `Aa, D, Ee, F, L, M, Oh, R, S, Uh, W-Oo` list is the one consistent with Adobe's export documentation and should be treated as correct.
- The viseme set changed historically: it grew from 10 to 11, with `R` added and `Th` merged into `L`; names are hard-coded. (via search summary; forum) — [Adobe community, visemes sound like this](https://community.adobe.com/questions-571/visemes-sound-like-this-254615)

**Preston Blair / Papagayo:**
- Papagayo's output phoneme set is `AI`, `E`, `O`, `U`, `MBP`, `FV`, `WQ`, `L`, `etc`, `rest`. (via search summary; partly the search tool's own general knowledge: the issue thread confirms AI, E, O, U, MBP, FV, WQ, rest, etc; `L` is from general knowledge of the Blair set) — [Diffeomorphic import_daz issue: better Papagayo lipsync](https://bitbucket.org/Diffeomorphic/import_daz/issues/507/better-papagayo-lipsync)
- Clean-up heuristics used when applying Papagayo output: treat `etc` as a hold of the neighbouring shape rather than its own pose; drop intermediate `rest` poses until real silence; soften open vowels between closed consonants (e.g. AI/E/O at 50% between FV/MBP/W). Removing every `etc` can make repeated identical phonemes stop reading as separate. (via search summary; issue thread) — [Diffeomorphic import_daz issue](https://bitbucket.org/Diffeomorphic/import_daz/issues/507/better-papagayo-lipsync)
- Rhubarb can emit Preston Blair names directly (`--datUsePrestonBlair`). — [Rhubarb Lip Sync README](https://github.com/DanielSWolf/rhubarb-lip-sync)

### Inferences
- **Recommended pipeline for this project:** TTS/voice-over audio -> convert to 16-bit WAV (ffmpeg) -> `rhubarb -f json -r phonetic --extendedShapes GHX -d dialog.txt -o cues.json voice.wav` -> in Remotion: `const t = frame / fps; const cue = cues.find(c => t >= c.start && t < c.end); <Mouth shape={cue?.value ?? 'X'} />`. For Polish narration use `-r phonetic` since PocketSphinx is English-only (README); whether `--dialogFile` helps the phonetic recognizer is not stated in what I read.
- **Approximate cross-mapping of the three sets** (my mapping, built from the shape descriptions above, not from a source):

  | Rhubarb | Sounds (README) | Preston Blair / Papagayo | Character Animator |
  |---|---|---|---|
  | A | P, B, M | MBP | M |
  | B | K, S, T, EE (teeth) | etc / E | S, D, Ee |
  | C | EH, AE | E / AI (small) | Uh (approx.) |
  | D | AA | AI | Aa |
  | E | AO, ER | O | Oh, R (approx.) |
  | F | UW, OW, W | U / WQ | W-Oo |
  | G | F, V | FV | F |
  | H | L | L | L |
  | X | silence | rest | Neutral |

- **Without audio analysis (word timestamps only, e.g. from TTS alignment or captions):** split each word's time span across its letters/graphemes, map graphemes to shapes with a small table (p/b/m -> A; f/w(Polish "w" = /v/) -> G; a -> D; e -> C; o -> E; u/ó/ł -> F; l -> H; i/y and other consonants -> B), enforce a closed shape (A/X) in gaps longer than ~120 ms. This is my design, lower quality than Rhubarb but fully deterministic and dependency-free.
- **Timing rules at 30 fps (practitioner conventions, unsourced here):** hold each mouth at least 2 frames; do not change shape every frame; Rhubarb already inserts C as an in-between; quantise cue boundaries to frames by sampling at the frame's start time.
- **Drawing the mouths in SVG:** two workable approaches: (a) discrete swap: 9 separate `<g>` mouths, render only the active one (classic cutout "switch layer"; robust, snappy, the look viewers expect from cutout); (b) parametric mouth: one path whose control points are functions of `open` (0-1), `width` (0-1), `round` (0-1), with teeth/tongue clipped by the mouth interior via `<clipPath>`; each Rhubarb shape becomes a parameter preset and transitions can be eased over 1-2 frames (equivalent to Moho's "Interpolate sub-layers").
- Always keep the mouth interior (dark fill), teeth (top strip) and tongue as separate elements clipped to the lip opening; it is what makes simple shapes read as a mouth.

### Gaps
- Adobe's official phoneme-to-viseme table (which sounds each of the 11 visemes covers) was not retrieved (helpx.adobe.com blocked; search summaries did not include it).
- No canonical Preston Blair chart (original 1947 "Advanced Animation" source) was retrieved; the list above relies on Papagayo conventions.
- Rhubarb 1.14.0 release year and exact Linux asset filename were not visible in the fetched page. Rhubarb was not installed or executed in this session, so behaviour in this specific container (glibc compatibility of the prebuilt binary) is unverified.
- Quality of the `phonetic` recognizer on Polish speech is not documented in what I read.

---

## 5. Eye rigs: clipped pupils, eyelids, blink timing, eye darts

### Takeaway
The standard eye is a stack: eye white (also the clip shape) -> pupil/iris moving inside the clip -> upper and lower lids -> optional dedicated "blink" drawing that replaces the open eye. Blinks are fast and asymmetric (close in about 2-3 frames, open in about 3-4 at 24 fps, with an optional 1-2 frame closed hold); gaze shifts take about 3-4 frames.

### Cited Findings
- Character Animator eye structure: each eye is its own group (`Left Eye`, `Right Eye`) with eyeball, pupil and blink layers, plus optional top and bottom eyelid layers. (via search summary) — [Adobe, Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html); [Adobe Learn, Creating eyes and eyebrows](https://www.adobe.com/learn/adobe-character-animator/web/create-animated-eyes-eyebrows)
- If Blink artwork is included, it replaces the Eye artwork completely when the eye closes; if neither Blink nor Eyelid artwork exists, the eyes are simply scaled vertically with the tracked eyelids. (via search summary) — [Adobe, Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html)
- If Eyelid artwork is included, non-blank Eye artwork must also exist; eyelid movement is based on the initial distance between eyelid and eye. The pupil layer must be independent (`+` prefix) and moves according to eye-gaze direction. (via search summary) — [Adobe, Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html)
- Blink timing guidance (frame counts at film rate, sources disagree in detail):
  - "Most blinks take 3-5 frames down, a brief hold, and 2-4 frames to open"; the top lid does most of the travel and the lower lid follows. (via search summary; attributed by the search tool to an animation-school blog) — [Animation Mentor, tutorial: animate blinks and eye movement](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/)
  - Fast blink: close in 2 frames, open in 3. Long blink: close in 3, hold closed 2, open in 4. A gaze shift should take 3-4 frames. (via search summary; the search tool did not state which of the listed tutorials this came from; the candidates are the two below) — [Clip Studio Tips, Blink Animation Tips](https://tips.clip-studio.com/en-us/articles/2643); [Bloop Animation, How to animate blinks and eye movement](https://www.bloopanimation.com/blinking-animation/)
  - A student course recipe: 2 frames closing, 1 frame held closed, then open, with squash and stretch on the frames around the closed pose. (via search summary; low-authority student blog) — [UAL student blog](https://tyang.myblog.arts.ac.uk/?p=312)
- Disney Research / CMU study: simple ease-in/ease-out curves do not accurately mimic human eyelid motion (real blinks close fast and open more slowly), and blinks animated with fully closing lids following measured dynamics were consistently judged more natural than textbook-style blink dynamics. (via search summary) — [Disney Research, Modeling and Animating Eye Blinks](https://la.disneyresearch.com/publication/modeling-and-animating-eye-blinks/)
- "The timing and direction of your eye darts will communicate more than almost any other thing in your scene"; holding gaze with minimal blinking conveys fear or intense focus. (via search summary) — [Animation Mentor blog](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/)

### Inferences
- **Frame conversion to 30 fps** (my arithmetic from the cited 24 fps counts): fast blink 2 down / 3 up at 24 fps = ~83 ms / 125 ms -> about 2-3 frames down and 4 frames up at 30 fps. Long blink 3/2/4 at 24 fps = 125/83/167 ms -> about 4 down, 2-3 hold, 5 up at 30 fps. Practical 30 fps default: frames `[open, 60% closed, closed, closed, 50% open, 85% open, open]` = 2 down, 1-2 hold, 3 up (~200-230 ms total). Make closing faster than opening, per the Disney/CMU finding.
- **SVG eye construction:**
  ```jsx
  <clipPath id={`eye-${id}`}><ellipse cx={0} cy={0} rx={22} ry={26}/></clipPath>
  <g transform={`translate(${ex},${ey})`}>
    <ellipse rx={22} ry={26} fill="#fff"/>                         {/* white */}
    <g clipPath={`url(#eye-${id})`}>
      <circle cx={gazeX*maxX} cy={gazeY*maxY} r={11} fill="#222"/>  {/* pupil */}
      <circle cx={gazeX*maxX-4} cy={gazeY*maxY-4} r={3} fill="#fff"/>{/* highlight: keep fixed-ish */}
      <rect x={-30} y={-60 + blink*56} width={60} height={34} fill={skin}/> {/* upper lid slides down */}
      <rect x={-30} y={26 - blink*8} width={60} height={20} fill={skin}/>   {/* lower lid rises a little */}
    </g>
    <ellipse rx={22} ry={26} fill="none" stroke={line} strokeWidth={3}/>  {/* outline on top */}
  </g>
  ```
  Clamp pupil travel so the pupil stays mostly inside the white: `maxX = rx - r - margin`. Use unique clipPath ids per eye/character instance (React `useId`) because SVG ids are global in the document; duplicate ids are a common source of clipping bugs when a rig is instanced twice.
  Lids as skin-coloured shapes clipped to the eye also give expressions for free: half-lid (bored/tired) = blink 0.4; angry = rotate upper lid inward; sad = rotate outward. A lash/lid line drawn on the lid's lower edge sells the closed pose.
- **Blink scheduling (deterministic, required by Remotion's frame-by-frame rendering; no `Math.random()`):** use Remotion's seeded `random(seed)` to pre-compute blink start frames at intervals of roughly 2-6 s, occasionally a double blink; add blinks deliberately on head turns and gaze changes (a blink during a gaze shift hides the pupil jump) and suppress them during intense stares (per the Animation Mentor point).
- **Eye darts:** move the pupil in 2-3 frames at 30 fps (cited 3-4 frames at film rate), hold 10-40 frames, small amplitude (10-25% of travel); both pupils move together; lead a head turn with the eyes by 2-4 frames. Avoid continuous drifting; darts are snap-and-hold.

### Gaps
- The exact per-source attribution of the "2 down / 3 up" recipe could not be verified because the tutorial pages were only seen through search summaries.
- No sourced human blink-rate figure (blinks per minute) was retrieved; the 2-6 s interval is a practitioner default of mine.
- Adobe's "Pupil Range" naming was not confirmed in retrieved material.

---

## 6. SVG path morphing: flubber, d3-interpolate-path, @remotion/paths

### Takeaway
`@remotion/paths` `interpolatePath()` is essentially d3-interpolate-path: it pads the two paths to the same number of commands and linearly interpolates coordinates, so it is fast, pure and deterministic but only looks good when both paths have matching structure. flubber is the "arbitrary shape to arbitrary shape" option: it resamples shapes to polygons and gives a best-guess morph, at the cost of losing curves and not supporting holes or open paths.

### Cited Findings
- `interpolatePath(value, firstPath, secondPath)` from `@remotion/paths`: value 0 returns the first path, 1 the second; values in between (or outside) return an interpolated path; both arguments must be valid SVG paths. Example: `interpolatePath(0.5, 'M 0 0 L 100 0', 'M 100 0 L 0 0')` -> `"M 50 0 L 50 0"`. The docs state the source is "mostly taken from d3-interpolate-path" by pbeshai. A sibling `interpolatePaths()` exists for multiple keyframes, easing and posterization. — [Remotion docs source, paths/interpolate-path.mdx](https://github.com/remotion-dev/remotion/blob/main/packages/docs/docs/paths/interpolate-path.mdx)
- d3-interpolate-path: "extends a and b to have the same number of points before applying linear interpolation on the values"; uses De Casteljau's algorithm to split Bezier curves when adding points; supports command types M, L, H, V, C, S, Q, T, A, Z; zero dependencies; API `interpolatePath(a, b, excludeSegment)`, `interpolatePathCommands(aCommands, bCommands, excludeSegment)`, `pathCommandsFromString(d)`; example `interpolatePath('M0,0 L10,10', 'M10,10 L20,20 L30,30')(0.5)` -> `'M5,5 L15,15 L20,20'`. Licence: BSD-3-Clause. — [pbeshai/d3-interpolate-path](https://github.com/pbeshai/d3-interpolate-path)
- flubber: "best-guess methods for smoothly interpolating between 2-D shapes" for arbitrary inputs; inputs are SVG path strings or rings of `[x, y]` points; `flubber.interpolate(from, to, options)` returns a function of t in [0,1]; other API: `toCircle`, `toRect`, `fromCircle`, `fromRect`, `separate` (one -> many), `combine` (many -> one), `interpolateAll` (list -> list, same length), helpers `toPathString`, `splitPathString`. Options: `string` (default true: return path string; false: return points), `maxSegmentLength` (default 10 px; lower = smoother but slower; `false`/`Infinity` disables added points), `single`. Licence: MIT. — [veltman/flubber](https://github.com/veltman/flubber)
- flubber limitations stated in its README: curves are converted to polygons (keeping original vertices is a to-do); holes are not supported; for a path string with multiple shapes only the first outer shape is used; unclosed lines are not supported; `separate` "isn't terribly performant and has some quirks". Dependencies: earcut, svg-path-properties, svgpath. — [veltman/flubber](https://github.com/veltman/flubber)

### Inferences
- **Rule for rig parts (head outlines, mouths, eyelids, hands):** author every variant of a shape with the *same number and type of path commands in the same order and same start point/winding*. Then `interpolatePath` degenerates to clean per-coordinate lerp with no surprises, curves stay curves, and output is exact at t = 0 and 1. This is the code equivalent of Moho point-morphing / Joysticks 'n Sliders pose blending, and is the right tool for mouth shapes and head-turn outlines.
- When structures differ, d3-style padding inserts extra points by splitting segments; it will not produce semantically meaningful correspondences (e.g. a corner may slide along an edge). Results are acceptable for similar shapes, poor for dissimilar ones.
- Use flubber only for genuinely different silhouettes (object A -> object B transformation gags), not for facial animation: output is a dense polygon (at `maxSegmentLength: 10` on a ~300 px shape, on the order of 100+ points) with no Beziers, stroke joins may look faceted at large stroke widths, and shapes with holes (e.g. an open mouth ring, the letter "O") need to be split into separate non-hole shapes.
- Both libraries are pure functions of `t`, so they are safe in Remotion's deterministic, possibly multi-threaded frame rendering: derive `t` from `useCurrentFrame()` via `interpolate()`/`spring()`; create flubber interpolators inside `useMemo` because building them is the expensive step.
- Often morphing is unnecessary: parametric shapes (compute the `d` string from a handful of numbers such as mouth openness, lid position, limb bend) give the same continuous deformation with fewer failure modes and are the closest code analogue to a bone/mesh rig.
- Other `@remotion/paths` utilities (from general knowledge of the package; the docs site was blocked so not re-verified today): `getLength`, `getPointAtLength`, `getTangentAtLength`, `evolvePath`, `getSubpaths`, `translatePath`, `scalePath`, `resetPath`, `parsePath`/`serializeInstructions`, `reduceInstructions`, `getBoundingBox`, `extendViewBox`, `cutPath`, `warpPath` (in `@remotion/paths`), and `@remotion/shapes` for primitives (`makeCircle`, `makeRect`, `makeTriangle`, `makeStar`, `makePie`, `makePolygon`, `makeEllipse`). `getPointAtLength`/`getTangentAtLength` are useful to attach a hand or sleeve cuff to a point along a rubber-hose path.

### Gaps
- `www.remotion.dev` was blocked; only the `interpolatePath` doc source on GitHub was read. The list of other `@remotion/paths` / `@remotion/shapes` functions is from memory and should be checked against the installed package version before use.
- The flubber README does not describe its point-matching algorithm in detail; no claim is made here about how it aligns rings.
- flubber's maintenance status (last release date) was not checked.

---

## 7. Design rules that make code-drawn characters look professional rather than stiff

### Takeaway
Readability comes first: a clear silhouette built from a deliberate shape language, a curved line of action, and avoidance of symmetry and parallel lines. The retrieved sources support silhouette, shape language and line of action directly; guidance on line-weight variation, asymmetry and clip-path shading below is practitioner knowledge that I could not tie to a fetched source.

### Cited Findings
- Silhouette: the character's outline filled solid should still communicate personality; a character should be recognisable from the silhouette alone. (via search summary) — [StudioBinder, What is character design](https://www.studiobinder.com/blog/what-is-character-design/); [BINUS, Designing Characters with Personality](https://binus.ac.id/bandung/dkv/2025/11/04/designing-characters-with-personality-from-sketch-to-screen)
- Shape language: basic shapes carry meaning and can be combined, e.g. a square body for strength with a round face for friendliness. (via search summary) — [BINUS, Designing Characters with Personality](https://binus.ac.id/bandung/dkv/2025/11/04/designing-characters-with-personality-from-sketch-to-screen); [Creative Bloq, How shape can make or break your character art](https://www.creativebloq.com/art/digital-art/how-shape-can-make-or-break-your-character-art)
- Too many complicated shapes in one design dilute its focus. (via search summary) — [Walt Disney Family Museum, Tips & Techniques: Silhouette (PDF)](https://www.waltdisney.org/sites/default/files/2020-05/T%26T_Silhouette-final2.pdf)
- Line of action: an imaginary line through the main thrust of the pose, usually drawn first; a curved line reads as energetic while a stiff one reads as rigid or weak; a soft C-curve suits a friendly hero, a sharp jagged line suggests villainy. (via search summary) — [BINUS, Line, Shape, and Motion: Visual Language in Animation](https://binus.ac.id/bandung/dkv/2025/11/04/line-shape-and-motion-visual-language-in-animation/)
- Avoid parallel lines: tilt them to create new shapes, because repetition reduces contrast. (via search summary) — [Creative Bloq, How to simplify figures for animation](https://creativebloq.com/how-to/simplfy-figures-for-animation)

### Inferences
All of the following are practitioner rules translated to SVG code; none is backed by a fetched source in this session.
- **Shape language in code:** choose one dominant primitive per character (circle = friendly, square = solid, triangle = sharp/dynamic) and echo it in head, torso, hands and props. Use big/medium/small proportion contrast (e.g. large head, medium torso, small legs) rather than equal thirds. Characters that need to read at phone size in a 1080x1920 frame should have head height about 1/3 to 1/2 of total height.
- **Silhouette test in code:** render the whole character with every `fill` and `stroke` forced to black (a debug prop that overrides the palette, or an SVG `feColorMatrix` filter). Poses and key features (hands, nose, hair) should still read; move arms away from the torso so they do not merge into it.
- **Straights against curves; no parallels:** taper limbs and torso (wider at one end), make one side of a form straighter and the other curved. In SVG, avoid pure `<rect>`/`<ellipse>` primitives for major forms; use paths with slightly offset control points. Perfect geometric primitives are the main reason code-drawn characters look like diagrams.
- **Asymmetry:** offset the hair part, tilt the head 2-5 degrees at rest, shift weight onto one leg (hips tilt one way, shoulders the other: contrapposto), give the two arms different poses, make the two eyes differ slightly in a 3/4 view. Never animate both arms or both brows with identical curves on identical frames ("twinning"); offset one by 2-4 frames.
- **Line of action:** drive spine lean, head tilt and hip offset from a single "bend" parameter so the torso, neck and head form one C or S curve instead of a vertical stack. A torso drawn as a path with a bendable centre line beats a rigid rectangle.
- **Line weight:** SVG strokes are uniform, so emulate variation: thicker outer contour (e.g. 5-6 px at 1080 wide) and thinner interior lines (2-3 px); use the "duplicate shape scaled/offset behind" trick or a filled offset outline for tapering lines; always `stroke-linecap="round"` and `stroke-linejoin="round"`; consider coloured lines (a darker shade of the fill) instead of pure black for a softer, more modern look; or go lineless and separate forms by value contrast. Keep stroke width constant in screen space when scaling the character (`vector-effect="non-scaling-stroke"`, or divide stroke width by scale).
- **Overlap of forms:** depth in 2D comes from overlap: head overlaps neck and shoulders, near arm overlaps torso, hair overlaps forehead, feet overlap the ground shadow. Order parts back-to-front deliberately and let pieces intrude on each other rather than just touch (tangents flatten the drawing).
- **Shading with clip paths:** for each major form, define its shape once in `<defs>`, reuse it with `<use>`, and clip a shadow shape to it: `<clipPath id="torsoClip"><use href="#torsoShape"/></clipPath>` then `<g clipPath="url(#torsoClip)"><path d={shadowCrescent} fill="#000" opacity={0.15}/></g>`. One consistent light direction (e.g. top-left); a single cel-shadow tone plus an optional rim highlight is enough. Add a cast shadow under the chin onto the neck, under the hair fringe onto the forehead, and a soft ground ellipse under the feet; these three contact shadows do most of the work. `mix-blend-mode: multiply` with a cool colour looks richer than black with opacity. Prefer clip paths, masks and plain fills over heavy SVG filters (`feGaussianBlur`, `feDropShadow`) in a GPU-less container: they are rasterised in software for every frame and slow renders.
- **Palette:** limited (3-5 hues), one accent colour reserved for the focal point (usually face or a prop); skin, clothes and background separated by value so the character reads in greyscale.
- **Motion rules that prevent stiffness** (closely tied to the rig): nothing fully still (breathing: torso scaleY 1-2% with shoulders rising, on a 3-4 s sine); ease everything (`spring()` or `Easing.bezier`, never linear for body parts); overlap and follow-through (child parts lag the parent by 2-4 frames: head after torso, forearm after upper arm, hair after head); arcs rather than straight-line hand paths (IK target moved along a curve); anticipation before big moves; squash and stretch of the head/body by a few percent on fast moves; hold poses and move between them quickly rather than drifting continuously.

### Gaps
- No retrieved source addressed line-weight variation, asymmetry/twinning, straights-versus-curves, or shading with clip paths specifically; those subsections are unsourced practitioner knowledge and should be presented as such.
- No source was found that evaluates these rules specifically for programmatically drawn (SVG/code) characters.
- Performance of SVG filters versus clip paths in headless Chromium without GPU was not measured or sourced here; it is a reasoned caution, not a benchmark.
