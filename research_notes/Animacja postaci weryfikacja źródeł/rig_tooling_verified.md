# Cutout rig construction and Remotion tooling, verified against primary documentation

Verification date: 2026-12-11. Target: hand-coded 2D SVG character rig in React, Remotion 4.0.549, headless Linux, no GPU.

How to read this file:

- Every item under "Cited Findings" was read on the linked page itself in this session (page downloaded and converted to text; Remotion pages read as the site's own `.md` versions, e.g. `https://www.remotion.dev/docs/paths/cut-path.md`). Nothing here comes from a search-result summary unless it says so.
- Sites that could not be read: `helpx.adobe.com` answered "Access Denied" (HTTP 403 from the site's CDN) to a direct request and was not resolvable through the second fetch tool; `www.adobe.com/learn/...` returned a JavaScript shell with no article text; `tympanus.net` (Codrops) returned 403; the GitHub API was not enabled for third-party repositories (raw files were readable). No bypass was attempted. All Adobe Character Animator claims therefore remain unverified.
- Nothing was rendered or executed. Statements about what works in the container are from documentation only.
- The last section lists which claims in the earlier notes (`rig_construction.md`, `tooling_stack.md`) are confirmed, corrected or still unverified.

---

## 1. Toon Boom Harmony: breakdown, pivots, peg hierarchy, articulations, deformers, master controllers, drawing substitution, lip-sync

### Takeaway
Harmony 24's documentation confirms the standard cutout model: one layer per movable part, a parent peg per drawing, limb chains parented shoulder-to-hand, legs on the hips, a master peg at the root, pivots at the centre of each articulation, and draw order kept separate from hierarchy (Z-nudge). Mouths and hands are drawing banks swapped per frame; the built-in lip-sync uses an eight-shape chart (A to G plus X) and only writes letters into the mouth column.

### Cited Findings

Breakdown and hierarchy
- A rig is "a template based on your character's model, but in which all movable parts are broken down into different layers, and arranged in a hierarchy". — [Harmony 24: How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html)
- Pegs "do not contain any drawing. They are used strictly to offset and transform drawings that are under their hierarchy". Harmony recommends a parent peg for each drawing layer, which keeps keyframes and drawings on separate layers. — [same page](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html)
- Suggested hierarchy: forearm is a child of the arm and the hand a child of the forearm; "You can make a hierarchy going from the torso, the neck and the head, and rig the arms to the torso, and you can rig the legs to the hips." — [same page](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html)
- "Your character rig should always have a master peg which connects to all of its parts", used for positioning, scaling and the character's trajectory. — [same page](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html)
- Parenting a drawing to a peg splits motion into two levels: scale the part on the drawing layer (children are not affected), translate and rotate on the peg (children follow). — [About Peg Hierarchy Rigs](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-peg-hierarchy-rig.html)
- Draw order is independent of hierarchy: layer order sets render order, and a layer can be nudged on the Z-axis "to override the layer order and force it to appear beneath or over other layers". Z-nudge exists so that, for example, a hand can appear in front of its parent arm without breaking the hierarchy. — [How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html); [About Z Nudging](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-z-nudge.html)
- Eyes: "you can split them into three layers: the eyeball, the pupil and the eyelid. The eyelid layer is used for the blink and to cut the pupil when it gets too close to the side of the eyeball." A more advanced breakdown gives each eye its own three-layer set. — [About Character Breakdown](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)
- Mouth: the jaw can be separated from the head, and "the mouth shape, teeth, tongue and interior" from one another. — [same page](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)
- Hands: fingers are usually not separated; "The full hand is a single layer with a bank of different hands stored inside. This technique ... produces a less mechanical effect." — [same page](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)
- Pieces "must be properly overlapping and complete. A common mistake is to trace the part just as it appears on the model." — [same page](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)

Pivots
- "The arm needs to rotate from the shoulder and stay attached to the torso ... position the pivot point exactly in the center of the articulation." The master peg's pivot "is often best positioned between the character's feet." — [About Pivots](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-pivot.html)
- Two pivot kinds: a permanent (peg) pivot for the whole layer, recommended for simple rigs, and a drawing (embedded) pivot stored per drawing, for layers that hold several views with different rotation points. — [About Permanent Pivots](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-permanent-pivot.html); [About Drawing Pivots](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-drawing-pivot.html)

Articulations
- Classical articulation: the joint overlaps the other part "in a half-circle shape"; done "by erasing a part of the line ..., leaving the colour overlapping the bottom layer". Stated limits: "there may be a gap in the articulation if the part is bent too far. Joint design is usually a circle; the overlapping part cannot be sent behind without showing the joint." Rotation pivots go "at the centre of the articulation". — [Creating Classical Articulations](https://docs.toonboom.com/help/harmony-24/premium/rigging/create-classical-articulation.html)
- Auto-patch: "You can draw your two pieces with their complete lines overlapping each other in semicircles and the Auto-patch node will create a perfect articulation from it." Requirements: outlines in pencil lines on the Line Art layer, fills on the Colour Art layer. The node "will automatically extract the Colour Art and clip it to the right size. Then, you can connect it in front of the piece to be covered." No parameters. Extra lines on the Overlay layer can fake a fold at a bent elbow. — [About Auto-Patch Articulations](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-auto-patch-articulation.html); [Auto-Patch Node](https://docs.toonboom.com/help/harmony-24/premium/reference/node/filter/auto-patch-node.html)
- "If you are using deformations to animate the limbs, your articulations don't need to overlap. The deformer effect will create the joint for you." — [About Articulations](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-articulation.html)

Deformers
- "The 4 types of deformers are: Bone, Game Bone, Curve and Envelope." — [About Deformation Types](https://docs.toonboom.com/help/harmony-24/premium/deformation/about-deformer-type.html)
- Bone: "each part is solid, but with articulations that are flexible"; lets one arm drawing bend at the elbow "without having to worry about parts detaching, pivot points, or clipping outlines"; parts can be rotated, extended and shortened. — [About Bone Deformations](https://docs.toonboom.com/help/harmony-24/premium/deformation/about-bone-deformation.html)
- Curve: deforms along a Bezier curve; used for hair, mouths, eyebrows, torsos, and "to animate limbs in a rubber hose style, where arms and legs are animated like extensible, flexible tubes". The drawing "will deform along its entire length to match the curve". — [About Curve Deformations](https://docs.toonboom.com/help/harmony-24/premium/deformation/about-curve-deformation.html)
- Envelope: a closed curve around a drawing whose points move independently; used for hair, cloaks, shoulders, chins, and "to deform rigid parts of a characters so as to make them look like they are seen from different angles ... to make character rigs rotate without swapping drawings". — [About Envelope Deformations](https://docs.toonboom.com/help/harmony-24/premium/deformation/about-envelope-deformation.html)

Inverse kinematics
- Harmony's IK uses "the connection between each of the parts' pivots" in the existing hierarchy rather than separate bones, and "only works on a hierarchy where the pivots are properly set". Forward kinematics (Transform tool) is "the main tool to use for cut-out animation". — [About Inverse Kinematics](https://docs.toonboom.com/help/harmony-24/premium/cut-out-animation/about-inverse-kinematic.html)

Master controllers (head turns)
- A Master Controller node generates on-screen widgets by script, for example "a slider widget that rotates your character's rig in 360°, or a point widget ... which determines the direction your character's head is facing". Widget types include Slider, 2D Point, Button, Checkbox, 3D Rotation and others; the wizards generate only slider and 2D point widgets. — [About the Master Controller](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-master-controller.html)
- Slider Wizard: feed it key poses (the example is front, 3/4 front, side, 3/4 back, back) and it produces a slider that applies a pose or "an intermediary between two of these poses". — [About the Slider Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-slider-wizard.html)
- Grid Wizard: a rectangular grid of key poses (every row and column the same length) drives a 2D point widget; "you only have to create poses in key angles (ie: 0°, 45° and 90°)" and intermediate poses are interpolated. It also works for four or more facial expressions, or for positioning a wrist from a 2 x 2 grid of arm poses. — [About the Grid Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-grid-wizard.html); [Preparing a Character's Poses for the Grid Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-poses-grid-wizard.html)
- Hard requirement for both wizards: poses "must use the same layers and the same drawings, and must rely exclusively on deformations and geometric transformations". — [About the Slider Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-slider-wizard.html)

Drawing substitution
- "it is typical to have several drawings in the mouth layer so that you can animate the character's mouth by swapping its drawings, since it is complicated to animate a mouth with deformations and transformations alone", and several hand drawings "to avoid having to animate the hand's fingers individually". Each layer has a pool of drawings (an element); which one shows at a frame is its exposure. — [About Swapping Drawings](https://docs.toonboom.com/help/harmony-24/premium/cut-out-animation/about-swap-drawing.html)
- Recommended naming by view: "f" front, "s" side, "q" three-quarter, giving f1, f2, s1 and so on. — [Naming Drawings Substitutions](https://docs.toonboom.com/help/harmony-24/premium/rigging/name-draw-substitution.html)

Lip-sync
- Automatic detection "analyzes the content of a sound track ... and associates each phoneme it detects with one of the mouth shapes" in "a standard mouth chart in the animation industry". The letters "do NOT correspond to the sound they are meant to produce". Approximate English phonemes per shape: **A**: m, b, p, h. **B**: s, d, j, i, k, t. **C**: e, a. **D**: A, E. **E**: o. **F**: u, oo. **G**: f, ph. **X**: silence, undetermined sound. — [About Lip-sync](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html)
- Harmony "does not create mouth drawings. It simply fills the drawing column of your character's mouth layer" with the letter for each cell, so the mouth layer must already hold one drawing per chart letter, named by that letter. — [same page](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html)
- A Lip-Sync Mapping dialog maps each chart letter to a drawing name or symbol frame on a destination layer; no mapping is needed if drawings are named with the letters. — [Mapping the Lip-Sync Detection](https://docs.toonboom.com/help/harmony-24/premium/sound/map-lip-sync-detection.html); [Generating a Lip-sync Detection](https://docs.toonboom.com/help/harmony-24/premium/sound/generate-lip-sync-detection.html)
- Manual lip-sync is sound scrubbing plus drawing substitution, frame by frame. — [Manual Lip-syncing](https://docs.toonboom.com/help/harmony-24/premium/sound/manual-lip-sync.html)

### Inferences
- Harmony's A to G + X chart has the same letters and nearly the same meanings as Rhubarb's A to G + X (Rhubarb adds H for "L"). A mouth bank named A, B, C, D, E, F, G, X therefore serves both conventions, and Rhubarb's JSON output plays the role of Harmony's filled mouth column.
- Auto-patch is, in SVG terms, "draw every part's outline first, then draw the upper part's fill again on top of the joint". The two-pass render (all strokes, then fills) suggested in the earlier notes is the same idea.
- The Master Controller's interpolation rule (same layers, same drawings, only transforms and deformations differ) is exactly the constraint for `interpolatePath()`/pose blending in code: a head turn can be a blend of key poses only if every pose uses the same parts and path structure; anything else has to be a swap.
- Harmony names rubber-hose limbs as a use of Curve deformers, which supports treating a limb as one stroked Bezier path in SVG.

### Gaps
- Harmony 24's help has no page called "patch articulation"; the Harmony 12.2 URL cited in the earlier notes now returns 404. The manual colour-patch technique (elbow patch parented to the upper arm, placed in front of the forearm) could not be re-read.
- Harmony's docs give no numbers for joint overlap size or for how many head-turn poses a production rig uses beyond the 0°/45°/90° example.
- The detection algorithm behind auto lip-sync and its language support are not described on the pages read.

---

## 2. Adobe Character Animator: layer names, visemes, eyes, head turner, limb IK, physics, breathing, walk

### Takeaway
None of this could be verified: Adobe's help site refused automated requests and the Adobe Learn pages serve no article text without running JavaScript. Every Character Animator statement in the earlier notes keeps its "search summary only" status.

### Cited Findings
- No finding. `helpx.adobe.com/adobe-character-animator/using/prepare-artwork.html` and `.../behavior.html` returned "Access Denied" (HTTP 403). `www.adobe.com/learn/adobe-character-animator/web/lip-sync-mouth-shapes` returned HTTP 200 with only site chrome; the embedded page data contained no tutorial text.

### Inferences
- For a code rig the Character Animator naming scheme is not needed as a dependency; Harmony's chart (section 1) and Rhubarb's shapes (earlier notes, read first-hand from GitHub) already give a verified mouth set. Character Animator matters only as a second opinion on viseme granularity.

### Gaps
- Unverified: required layer names (Head, Body, Left Eye, Right Eye, pupil, blink, eyelids), the `+` independence prefix, the 14-mouth list (Neutral, Smile, Surprised + 11 visemes Aa, D, Ee, F, L, M, Oh, R, S, Uh, W-Oo) and the sounds each covers, head-turner view names, Eye Gaze and pupil clipping, Limb IK, Physics/dangle, Breathe and Walk behaviour parameters.
- To verify, `helpx.adobe.com` has to be allowed in the session's network settings and the page read in a normal browser session; the site's CDN rejected the scripted request.

---

## 3. Duik and RubberHose: how IK and rubber-hose limbs are parameterised

### Takeaway
RubberHose reduces a limb to a hose with a length, a realism (softness of the straightening snap), a bend roundness and a signed bend direction; Duik rigs a separate bone layer per segment and exposes side, FK/IK weight, stretch and auto-stretch on one controller. Both treat intermediate bend-direction values as a way to fake foreshortening.

### Cited Findings

RubberHose 3 (current docs)
- Controls live on the end controller (hand, foot) and are split into two effects: "Rubberhose 3 defines the way a hose bends", "RH Bend defines the characteristics of each bend point"; the bend effect can be duplicated to add more bend points. — [Battle Axe: Rubberhose, Hose controls](https://battleaxe.co/rubberhose/docs/controls)
- **Hose length**: "the pixel distance between the controllers at which the hose will be pulled straight". It can be stretched beyond that (controllers change colour); "when the distance between controllers is less than the Hose length value, the hose will bend." — [same page](https://battleaxe.co/rubberhose/docs/controls)
- **Realism**: "When Realism is at 100% it a hose will behave similar to a snappy IK rig. Decreasing Realism will introduce softness to how the hose straightens out. Something between these extremes is recommended". — [same page](https://battleaxe.co/rubberhose/docs/controls)
- **Roundness**: "works like a path's tangent handle. Increasing its value softens the bend by extending its tangent handles. 0% creates a sharp bend, 100% creates a soft/smooth bend." Each bend point can have its own value. — [same page](https://battleaxe.co/rubberhose/docs/controls)
- **Direction**: defines which way the hose bends; "setting the value to less than 100% ... can create an appearance of depth as if the hose is bending toward or away from the camera." — [same page](https://battleaxe.co/rubberhose/docs/controls)
- **Simple bend** (new in 3.2.0): speeds renders "by up to 50%" by removing Slide, multiple bend points and Autoflop. — [same page](https://battleaxe.co/rubberhose/docs/controls)
- RubberRig (the layer-based variant) uses "stretchy bones": straight bone layers between bend points that stretch with the hose and ignore roundness. — [same page](https://battleaxe.co/rubberhose/docs/controls)

RubberHose 2 (archived docs, marked "no longer maintained")
- **Bend radius**: "0: straight lines with a single bend point. 100: fully curved line with the bend spread across the whole hose." It "can be pushed into negative numbers to create an overlapped loop, or past 100 to exaggerate roundness." — [RubberHose 2: Controls](https://help.battleaxe.co/rubberhose2/controls)
- **Realism**: traditional IK has a "snap that happens when a limb goes from bent to straight. This is 100% physically accurate"; Realism dials "how true to reality or soft and squishy you want the hose to straighten". — [same page](https://help.battleaxe.co/rubberhose2/controls)
- **Bend direction**: animatable between -100 and 100; intermediate values help "when a character's move must be pushed into perspective. This foreshortening effect could be accomplished with a reduction of the Hose Length, but is easier controlled by thinking of the Bend Direction as a kind of multiplier." — [same page](https://help.battleaxe.co/rubberhose2/controls)
- **Auto rotate**: the end controller can rotate with the bend so a parented hand follows; the automatic value is added to keyframed rotation. **Stretch feedback**: controllers change colour when stretched past Hose Length. — [same page](https://help.battleaxe.co/rubberhose2/controls)

Duik Ángela
- Bones are "After Effects Shape layers used to drive the artwork layers", so the artwork carries no expressions and can be replaced or the rig reused. Bones come with "envelops, which are references to help you design perfectly shaped joints for your cut-out characters, and their noodles to quickly design nice, bendy, smoothly-curved limbs". — [Duik Ángela guide: Bones](https://duik.org/guide/Angela/guide/bones/index.html)
- Auto-rig: predefined armatures (arm, leg, spine, tail and others) are rigged completely; custom bone chains get IK chosen by layer count and position; plain layers are rigged from their parenting and anchor points, best selected "from the tip to the root of the limb". — [Duik Ángela guide: Auto-rig](https://duik.org/guide/Angela/guide/bones/autorig/index.html)
- Standard IK/FK works on chains of one to three layers plus a tip. With two layers, "both layer rotations are automated to form a triangle between the two joints and the controller". In 2D with two joints "there are only two solutions" (the middle joint on one side or the other of the root-to-controller line). — [Duik Ángela guide: Kinematics](https://duik.org/guide/Angela/guide/constraints/kinematics.html)
- Controller parameters for 2-layer IK: **IK / FK** switch (animatable); **Weight** (blend, 0% disables IK); **Side** ("100 % is on one side, -100 % is the other side. Values in between allow for a smooth transition, to animate a foreshortening or fake 3D rotation of the limb"); **Auto swing** (flips the side at a set angle); **FK** values Upper, Lower, End, with a Parent rotation toggle; **FK Overlap** (one Animation value drives the whole limb, with Flexibility and Resistance); **Stretch** group: Auto-Stretch ("makes the limb stretch if it's too short to reach the location of the controller"), Stretch (both segments, keeping relative lengths), Upper stretch, Lower stretch. The tip layer (hand, foot) rotates with the controller's rotation. — [same page](https://duik.org/guide/Angela/guide/constraints/kinematics.html)
- Three-layer chains are not solved as true 3-bone IK ("there's an infinity of solutions"); Duik combines a 1-layer and a 2-layer IK under one controller: "1+2-layer IK" suits arms with shoulders, "2+1-layer IK" suits legs where the last segment's angle matters. Longer chains use Bezier IK or FK with overlap. — [same page](https://duik.org/guide/Angela/guide/constraints/kinematics.html)

### Inferences
- A code limb needs the same small parameter set: `length` (sum of segments), `bend` in [-1, 1] rather than a boolean (multiply the elbow's perpendicular offset by it, which gives the Side/Direction foreshortening and a smooth flip), `roundness` in [0, 1] (tangent-handle length at the bend), `softness` (RubberHose Realism inverted, Spine Softness), `autoStretch`, per-segment stretch, and `handRotation` = auto rotation + offset.
- Both vendors treat the sharp bent-to-straight snap as a known defect of plain 2-bone IK and ship a softening control, so the code solver should include one from the start.
- Duik's separation of bones from artwork maps to keeping the skeleton (joint positions, lengths, angles) as plain data and drawing the SVG parts from it.

### Gaps
- Neither vendor publishes the expressions behind these controls; the formulas for Realism and Roundness are not documented.
- The RubberHose 3 page shows the Roundness text under the "Slide" heading as well, so what Slide does could not be read.
- Duik's envelope and noodle pages were downloaded but not read in detail.

---

## 4. Rive: bones, IK, meshes, clipping, state machines, pricing, CLI, and what @remotion/rive supports

### Takeaway
Rive's bone, weight, IK, clipping, Solo and Joystick features are a close match to what a code rig needs and are a good reference model; as a dependency it stays unattractive here because `<RemotionRiveCanvas>` plays one linear animation only and the Free plan stamps exports with a splash screen. Rive's pricing page settles the earlier conflict: the third-party figures were annual-billing equivalents.

### Cited Findings

Rigging model
- Bones deform a vector by binding "the vertices and Bézier handles of a vector path to one or more bones", or an image through a mesh. A vertex's "combined weights always equal 100%". "Vertices near a joint often benefit from being influenced by both neighboring bones. Blending their weights creates a smoother bend". Auto-Weights assigns weights "based on each vertex's nearest bone, blending where neighboring bone regions meet". — [Rive docs: Bones](https://rive.app/docs/editor/manipulating-shapes/bones.md)
- "Joints do not appear as separate objects in the Hierarchy. Moving a joint changes properties such as the length and rotation of the bones connected to it." — [same page](https://rive.app/docs/editor/manipulating-shapes/bones.md)
- IK constraint: added to the last bone, with a target (usually a group with Style set to Target). Properties: **Bone Count** (how far up the chain), **Invert Direction** ("swap the angle used to solve the IK chain"), **Strength** (0% = no effect; animatable, used to blend FK and IK or between targets). "If a bone has two IK constraints and both have a Strength of 100%, the lower constraint overrides the one above it." — [Rive docs: IK Constraint](https://rive.app/docs/editor/constraints/ik-constraint.md)
- Meshes "deform raster images and components"; they apply to images and to component instances in Node mode, not to vector shapes directly. — [Rive docs: Meshes](https://rive.app/docs/editor/manipulating-shapes/meshes.md)
- Clipping: a clip source is a shape or group; "The clip follows the filled area of each shape ... and ignores strokes. A shape with only a stroke doesn't clip anything." Several clips intersect. Each clip has its own fill rule (non-zero default, even-odd to cut holes); inverse clipping hides the inside. — [Rive docs: Clipping](https://rive.app/docs/editor/manipulating-shapes/clipping.md)
- Solo: a group where "only one of its children is visible at a time"; inactive children "aren't drawn or updated at all". Documented uses: skins, "Rig a character from several angles, put each rig in a Solo, and switch between them as the character turns", and frame-by-frame mouth images. — [Rive docs: Solos](https://rive.app/docs/editor/manipulating-shapes/solos.md)
- Joystick: "Each joystick axis controls the playback position of an assigned timeline", for example "moving a character's eyes and head together". — [Rive docs: Joysticks](https://rive.app/docs/editor/manipulating-shapes/joysticks.md)
- State machine: states (a timeline or blend of timelines), transitions with conditions, and layers that play at once; driven by data binding and listeners. — [Rive docs: State Machine Overview](https://rive.app/docs/editor/state-machine/state-machine.md)

Runtimes
- `@rive-app/webgl2` (recommended by Rive) draws with the Rive Renderer; `@rive-app/canvas` "uses the browser's own 2D renderer" and "does not yet support every Editor feature"; it matches "for nearly all content", with a documented difference in fill rules (Rive's clockwise rule draws as non-zero) and in additive blending. — [Rive docs: Canvas vs WebGL2](https://rive.app/docs/runtimes/web/canvas-vs-webgl.md)

Pricing and licence terms today
- Plans: **Free** $0; **Cadet** $17 per seat per month or $108 per seat per year, 3 seats max; **Voyager** $49 per seat per month or $384 per seat per year, 25 seats max; **Enterprise** $1,440 per seat per year, for organisations with $10M+ annual revenue. — [Rive docs: Pricing](https://rive.app/docs/account-admin/pricing.md)
- Free includes "Exports for runtime, with a Rive splash screen", 3 collaborative files, state machines, data binding, scripting, and the CLI at 50 publishes and pushes a month. Cadet adds "Exports for runtime without the splash screen", unlimited files and 500 CLI publishes/pushes. — [same page](https://rive.app/docs/account-admin/pricing.md)

Rive CLI
- The CLI builds `.riv` and `.rev` files from Rive Markup Language (`.rml`) text projects; it "runs on macOS with Apple Silicon, on Linux x86_64, and on Windows". It can "Capture frames as images" and test "without a window". — [Rive docs: CLI overview](https://rive.app/docs/cli/overview.md); [Getting started](https://rive.app/docs/cli/getting-started.md)
- "You don't need to sign in to create, preview, or build projects locally. Sign in when you need to publish a file or export a `.rev`". The windowless build path is `rive myproject --publish`, "which creates a signed `.riv`". Publishes and pushes count against the monthly allowance. — [Getting started](https://rive.app/docs/cli/getting-started.md); [Monthly CLI Allowance](https://rive.app/docs/cli/monthly-allowance.md)

@remotion/rive
- The package "provides a component for rendering Rive animations in Remotion"; its only API is `<RemotionRiveCanvas>`; licence: Remotion License. — [remotion.dev: @remotion/rive](https://www.remotion.dev/docs/rive)
- `<RemotionRiveCanvas>` props: `src`, `effects?` (v4.0.464), `effectsOutputSize?` (v4.0.536), `fit?`, `alignment?`, `artboard?`, `animation?`, `onLoad?` (v4.0.58), `enableRiveAssetCdn?` (v4.0.181), `assetLoader?` (v4.0.181), `className?`, `style?` (v4.0.464), `cropLeft?`/`cropRight?`/`cropTop?`/`cropBottom?` (v4.0.500). Ref methods: `getAnimationInstance()` (a `LinearAnimationInstance`), `getArtboard()`, `getRenderer()` (a `CanvasRenderer`), `getCanvas()` (a `RiveCanvas`). The page contains no mention of state machines. — [remotion.dev: RemotionRiveCanvas](https://www.remotion.dev/docs/rive/remotionrivecanvas)

### Inferences
- The earlier third-party prices ($9 Cadet; $32 Voyager; $120 Enterprise) are the annual prices divided by twelve ($108, $384, $1,440). There is no real conflict; month-to-month prices are higher ($17, $49).
- Because the ref exposes a `CanvasRenderer` and a `LinearAnimationInstance`, the earlier reading stands: Canvas 2D, no WebGL, one linear animation, no state-machine or data-binding input from Remotion props.
- A free-plan `.riv` would show Rive's splash screen in a rendered video, so real use needs at least Cadet. Combined with the binary format, this keeps hand-coded SVG the simpler route for this project.
- Three Rive ideas transfer directly to code: Solo = render exactly one child (mouth bank, hand bank, view switch); Joystick = a 2D value that scrubs two pose timelines (head turn X/Y); clip sources ignore strokes, which is also true of SVG `<clipPath>` (section 6).

### Gaps
- Whether a `.riv` can be built on headless Linux without signing in is unclear: local builds need no sign-in, but the documented windowless path is `--publish`, which does.
- Whether the Free-plan splash screen applies to CLI-built files was not stated on the pages read.
- The `rive.app/pricing` marketing page was downloaded (1.5 MB) but not parsed; figures come from the docs pricing page.
- The licence of `@rive-app/canvas-advanced` was not checked in this pass; the unpkg WASM download noted earlier was not re-read (it is in package source, not on the docs page).

---

## 5. Spine: skeleton data model and licence

### Takeaway
Spine's model is the cleanest reference for a code rig: bones form the transform tree, slots form a separate flat draw-order list, attachments are what a slot currently shows, and skins swap attachment sets. Its runtimes cannot be used without a Spine Editor licence for each user.

### Cited Findings
- "A skeleton has a hierarchy of bones. Each bone has a rotation, translation, scale, and shear ... When a bone is transformed, its children are affected." — [Spine User Guide: Basic concepts](https://en.esotericsoftware.com/spine-basic-concepts)
- "attachments are not attached directly to a bone. Instead, attachments are attached to a 'slot' and the slot is attached to a bone." — [same page](https://en.esotericsoftware.com/spine-basic-concepts)
- "Slots exist to facilitate flexible draw order. The draw order for a skeleton is a list of slots, where attachments for slots higher in the list are drawn on top of those below." "Slots decouple bones from the draw order, allowing attachments on the same bone to be drawn above and below an attachment on a different bone." Example: torso bone with slots belly and shirt, hip bone with slot pants; belly draws under pants and shirt above. — [same page](https://en.esotericsoftware.com/spine-basic-concepts); [Slots](https://en.esotericsoftware.com/spine-slots)
- A slot groups alternative attachments (a weapon slot holding knife, sword, axe); the draw order can be keyed; slot colour (tint and alpha) can be keyed, attachment colour cannot. — [Slots](https://en.esotericsoftware.com/spine-slots)
- Attachment types: region (rectangular image), mesh (textured polygon), bounding box, clipping (a polygon that clips region and mesh attachments), path (Bezier curves for placing bones), point. — [Attachments](https://en.esotericsoftware.com/spine-attachments)
- "Skins allow a skeleton's animations to be reused with different sets of attachments", through skin placeholders under slots. — [Skins](https://en.esotericsoftware.com/spine-skins)
- IK constraints handle one or two bones: one bone rotates to point at the target; with two, "the bones will rotate so the tip of the child bone is at the target bone". "Constraining three or more bones is not supported because it is nondeterministic". — [IK constraints](https://en.esotericsoftware.com/spine-ik-constraints)
- IK properties: **Positive** bend direction ("the child bone rotates in the positive direction (counterclockwise) relative to the parent bone"; keyable); **Compress** (bone scaled smaller when the target is nearer than its length); **Stretch** (bones scaled larger when the target is beyond their lengths; "not applied when softness is greater than 0"); **Uniform** (scale both axes); **Softness** ("slows down the bones as the constrained bones straighten. With 0 softness, IK bones may move very quickly just before the target goes out of range"; the value is the distance from maximum reach where slowing starts, and the bones are not fully straight until the target is that far past maximum reach); **Mix** (0 = FK only, 100 = IK only). — [IK constraints](https://en.esotericsoftware.com/spine-ik-constraints)
- Runtimes licence (last updated 14 November 2026): the runtimes may be integrated into products provided "each user of the Products obtains their own Spine Editor license" (or the integrator has licensed the editor under Section 2), the product does not substitute for the Spine Editor, and the licence notice is included. — [Spine Runtimes License Agreement](https://esotericsoftware.com/spine-runtimes-license)
- Editor prices as displayed: Essential $69 (list $99), "Meshes and other advanced features are not included"; Professional $379 (list $449); Enterprise, required at $500,000 USD or more annual revenue, $2,499 base plus $379 per user, per year. — [Spine: Purchase](https://esotericsoftware.com/spine-purchase)

### Inferences
- Recommended data model for the code rig, taken from Spine: `bones[]` (id, parent, pivot/translation, rotation, scale, length), `slots[]` in draw order (id, bone, current attachment), `attachments` per slot (SVG fragments, e.g. mouth A to X, hand poses), optional `skins`. Rendering = compute world matrices from the bone tree, then emit slots in list order. This solves "far arm behind torso but moved by torso" without duplicating transform groups.
- Spine's softness definition gives a concrete algorithm target: start easing when the target is within `softness` of maximum reach and reach full extension only at `maxReach + softness`.
- Spine's "positive = counterclockwise" is defined in a y-up space; SVG is y-down, so the sign flips, as the earlier notes already warn.

### Gaps
- The JSON format page was downloaded but not read in detail; exact field names for bones, slots and IK in exported JSON are not quoted here.
- The Spine Editor licence text (Section 2) was not read.

---

## 6. remotion.dev: exact APIs relevant to an SVG rig (paths, shapes, noise, animation-utils, motion blur, GSAP, flicker, performance, GL, licence)

### Takeaway
`@remotion/paths` at 4.0.549 has 21 documented functions, including newer ones the earlier notes lacked (`interpolatePaths`, `centerPath`, `cutPath`, `getInstructionIndexAtLength`), and one behaviour change that affects rig code: since v4.0.498 `getPointAtLength()` and `getTangentAtLength()` return `null` past the end of the path. Remotion's GL guidance for a GPU-less machine is unchanged (`swangle` only if WebGL is used, otherwise leave the default), and `<CameraMotionBlur>` and `<Trail>` are now labelled "not recommended anymore" in favour of `<HtmlInCanvasMotionBlur>`.

### Cited Findings

@remotion/paths (MIT; "can be used outside a Remotion composition") — [index](https://www.remotion.dev/docs/paths)

| Function | Signature and behaviour as documented | Since | Page |
|---|---|---|---|
| `getLength(path)` | returns a number; throws on invalid path | | [link](https://www.remotion.dev/docs/paths/get-length) |
| `cutPath(d, length)` | returns the path from the start to `length`; longer than the path returns it whole; 0 returns only the initial move | v4.0.315 | [link](https://www.remotion.dev/docs/paths/cut-path) |
| `getInstructionIndexAtLength(path, length)` | returns `{index, lengthIntoInstruction}`; throws if `length` exceeds the path length | v4.0.84 | [link](https://www.remotion.dev/docs/paths/get-instruction-index-at-length) |
| `getPointAtLength(path, length)` | returns `{x, y}`; "From v4.0.498, the function returns `null` if the requested length is greater than the length of the path. Previously, it returned the end point" | | [link](https://www.remotion.dev/docs/paths/get-point-at-length) |
| `getTangentAtLength(path, length)` | returns `{x, y}` tangent; same `null` rule from v4.0.498 | | [link](https://www.remotion.dev/docs/paths/get-tangent-at-length) |
| `reversePath(path)` | swaps start and end | | [link](https://www.remotion.dev/docs/paths/reverse-path) |
| `normalizePath(path)` | converts relative to absolute coordinates | | [link](https://www.remotion.dev/docs/paths/normalize-path) |
| `interpolatePath(value, firstPath, secondPath)` | 0 returns the first, 1 the second, other values (also outside 0 to 1) interpolate; from d3-interpolate-path | | [link](https://www.remotion.dev/docs/paths/interpolate-path) |
| `interpolatePaths(input, inputRange, outputRange, options?)` | multi-keyframe morph; options `easing` (function or one per segment), `extrapolateLeft`/`extrapolateRight` (`'extend'` default, `'clamp'`, `'wrap'`), `posterize` | v4.0.529 | [link](https://www.remotion.dev/docs/paths/interpolate-paths) |
| `evolvePath(progress, path)` | returns `{strokeDasharray, strokeDashoffset}` | | [link](https://www.remotion.dev/docs/paths/evolve-path) |
| `centerPath(path, target?)` | moves the bounding-box centre to `target`, default `{x: 0, y: 0}` | v4.0.486 | [link](https://www.remotion.dev/docs/paths/center-path) |
| `translatePath(path, x, y)` | returns the translated path | | [link](https://www.remotion.dev/docs/paths/translate-path) |
| `warpPath(path, fn, options?)` | `fn: WarpPathFn = ({x, y}) => ({x, y})`; option `interpolationThreshold` (default 1% of the larger bounding-box side); splits instructions, so output is much longer | v3.3.43 | [link](https://www.remotion.dev/docs/paths/warp-path) |
| `scalePath(path, xScale, yScale)` | origin is the path's top-left corner | v3.3.43 | [link](https://www.remotion.dev/docs/paths/scale-path) |
| `getBoundingBox(path)` | returns `{x1, y1, x2, y2, width, height, viewBox}` | v3.3.40 | [link](https://www.remotion.dev/docs/paths/get-bounding-box) |
| `resetPath(path)` | moves the bounding box's top-left to 0, 0 | v3.3.40 | [link](https://www.remotion.dev/docs/paths/reset-path) |
| `extendViewBox(viewBox, scale)` | widens a viewBox string; docs note `overflow: 'visible'` may make it unnecessary | v3.2.25 | [link](https://www.remotion.dev/docs/paths/extend-viewbox) |
| `getSubpaths(path)` | splits at each `M`/`m` | v3.3.6 | [link](https://www.remotion.dev/docs/paths/get-subpaths) |
| `parsePath(path)` | returns `Instruction[]` (typed union of M, L, H, V, C, S, Q, T, A, Z and relative forms) | v3.3.40 | [link](https://www.remotion.dev/docs/paths/parse-path) |
| `serializeInstructions(instructions)` | returns a path string; does not validate input | v3.3.40 | [link](https://www.remotion.dev/docs/paths/serialize-instructions) |
| `reduceInstructions(instructions)` | returns `ReducedInstruction[]` with only M, L, C, Z (Q reduced since v4.0.168) | v3.3.40 | [link](https://www.remotion.dev/docs/paths/reduce-instructions) |

- `interpolatePaths()` rules: `inputRange` strictly increasing; "Paths may have different numbers of points"; "Interpolated paths must have matching move and close commands in their subpaths after normalization. When interpolating between a curve and a line, the curve gradually straightens into the line." `posterize: 3` "updates the animation every three frames". — [interpolatePaths()](https://www.remotion.dev/docs/paths/interpolate-paths)

@remotion/shapes (MIT) — [index](https://www.remotion.dev/docs/shapes)
- Eleven shapes, each as a component and a `make*()` function: `<Arrow>`/`makeArrow()` (v4.0.432), `<Callout>`/`makeCallout()` (v4.0.477), `<Circle>`/`makeCircle()`, `<Ellipse>`/`makeEllipse()`, `<Heart>`/`makeHeart()`, `<Pie>`/`makePie()`, `<Polygon>`/`makePolygon()`, `<Rect>`/`makeRect()`, `<Spark>`/`makeSpark()`, `<Star>`/`makeStar()`, `<Triangle>`/`makeTriangle()`. — [shapes index (link list)](https://www.remotion.dev/docs/shapes); [makeArrow](https://www.remotion.dev/docs/shapes/make-arrow); [makeCallout](https://www.remotion.dev/docs/shapes/make-callout)
- `make*()` take one options object and return `{path, width, height, transformOrigin}` (polygon, star and spark examples also return `instructions`). Examples: `makeCircle({radius: 50})`; `makeEllipse({rx: 100, ry: 50})`; `makeRect({width: 100, height: 100})`; `makeTriangle({length: 100, direction: 'right'})`; `makePie({radius: 100, progress: 0.5})`; `makePolygon({points: 5, radius: 80})`; `makeStar({innerRadius: 150, outerRadius: 200, points: 5})`. — [makeCircle](https://www.remotion.dev/docs/shapes/make-circle); [makeEllipse](https://www.remotion.dev/docs/shapes/make-ellipse); [makeRect](https://www.remotion.dev/docs/shapes/make-rect); [makeTriangle](https://www.remotion.dev/docs/shapes/make-triangle); [makePie](https://www.remotion.dev/docs/shapes/make-pie); [makePolygon](https://www.remotion.dev/docs/shapes/make-polygon); [makeStar](https://www.remotion.dev/docs/shapes/make-star)
- Option names per shape, from the docs' parameter table source: Rect `width`, `height`, `cornerRadius`; Triangle `length`, `direction`, `cornerRadius`; Pie `radius`, `progress`, `counterClockwise`, `closePath`, `rotation`; Star `points`, `innerRadius`, `outerRadius`, `edgeRoundness`, `cornerRadius`; Polygon `points`, `radius`, `edgeRoundness`, `cornerRadius`; Heart `height`, `aspectRatio`, `bottomRoundnessAdjustment`, `depthAdjustment`. Components also accept `fill`, `stroke`, `strokeWidth`, `style`, `pathStyle`, `strokeDasharray`, `strokeDashoffset`, `debug`. — [docs component source: shapes-info.tsx](https://github.com/remotion-dev/remotion/blob/main/packages/docs/components/shapes/shapes-info.tsx)

@remotion/noise (MIT, from v3.2.32) — [index](https://www.remotion.dev/docs/noise)
- `noise2D(seed, x, y)`, `noise3D(seed, x, y, z)`, `noise4D(seed, x, y, z, w)`; `seed` is a string or number; each returns "A value between `-1` and `1`"; same seed and coordinates give the same result; built on `simplex-noise`. — [noise2D](https://www.remotion.dev/docs/noise/noise-2d); [noise3D](https://www.remotion.dev/docs/noise/noise-3d); [noise4D](https://www.remotion.dev/docs/noise/noise-4d)

@remotion/animation-utils (MIT, from v4.0.92) — [index](https://www.remotion.dev/docs/animation-utils)
- `makeTransform(transforms: string[])` joins helper outputs into one CSS `transform` string, e.g. `makeTransform([rotate(45), translate(50, 50)])` gives `"rotate(45deg) translate(50px, 50px)"`. Helpers: `matrix`, `matrix3d`, `perspective`, `rotate`, `rotate3d`, `rotateX/Y/Z`, `scale`, `scale3d`, `scaleX/Y/Z`, `skew`, `skewX/Y`, `translate`, `translate3d`, `translateX/Y/Z`. Numbers default to `deg` and `px`; `scale(2)` gives `"scale(2, 2)"`. — [makeTransform()](https://www.remotion.dev/docs/animation-utils/make-transform)
- `interpolateStyles(input, inputRange, outputStylesRange, options?)`; options as in `interpolate()` (`extrapolateLeft`, `extrapolateRight`, `easing`, `posterize` from v4.0.470; per-segment easing arrays from v4.0.462). — [interpolateStyles()](https://www.remotion.dev/docs/animation-utils/interpolate-styles)

Motion blur — [guide](https://www.remotion.dev/docs/motion-blur); [@remotion/motion-blur](https://www.remotion.dev/docs/motion-blur/api) (MIT)
- "`<HtmlInCanvasMotionBlur>` is Remotion's state-of-the-art implementation of motion blur." Required `width`, `height`; `samples?` default 8, min 1, max 64; `shutterAngle?` 0 to 360, default 180 ("At `180`, samples span half a frame centered on the current frame"); `disabled?` (v4.0.530); `disabledInPreview?` (v4.0.545); `style?` (v4.0.546); plus `from`, `durationInFrames`, `trimBefore`, `playbackRate`, `loop` and premount props. Available from v4.0.529, marked experimental. "Previewing it requires Chrome. Rendering always works." — [HtmlInCanvasMotionBlur](https://www.remotion.dev/docs/motion-blur/html-in-canvas-motion-blur)
- Exposure time is `(shutterAngle / 360) / fps`; at 30 fps and 180° that is 1/60 s. "In regular rendering and server-side rendering, motion blur is supported." — [guide](https://www.remotion.dev/docs/motion-blur)
- "There are 2 more ways motion blur can be achieved in Remotion, but they are not recommended anymore": `<CameraMotionBlur>` "works in browsers that don't have HTML-in-canvas enabled, but colors and opacity can be inaccurate"; `<Trail>` "repeats earlier positions behind the current one, it does not blend frames." — [guide](https://www.remotion.dev/docs/motion-blur)
- `<CameraMotionBlur shutterAngle? samples?>`: defaults 180 and 10, recommended samples 5 to 10, children must be absolutely positioned, "destructive to colors". `<Trail layers lagInFrames trailOpacity>`. Both change the time context, so `useCurrentFrame()` must be called inside a child component. — [CameraMotionBlur](https://www.remotion.dev/docs/motion-blur/camera-motion-blur); [Trail](https://www.remotion.dev/docs/motion-blur/trail); [Common mistake](https://www.remotion.dev/docs/motion-blur/common-mistake)
- Transitions accept `motionBlur={{shutterAngle, samples}}` on `<TransitionSeries.Transition>` from v4.0.545. — [guide](https://www.remotion.dev/docs/motion-blur)
- HTML-in-canvas (from v4.0.455) is "an experimental browser API available in Chrome"; "Remotion's bundled Chrome version for rendering also support it"; "The API is unstable - Chrome may change the API or even remove it". Nesting needs Chrome 157.0.8080.0 or newer; server-side rendering supports nesting from v4.0.534, "which uses Chromium 157.0.8080.0". — [HTML-in-canvas](https://www.remotion.dev/docs/html-in-canvas); [HtmlInCanvasMotionBlur](https://www.remotion.dev/docs/motion-blur/html-in-canvas-motion-blur)

@remotion/gsap (page exists; MIT; from v4.0.517) — [index](https://www.remotion.dev/docs/gsap)
- `useGsapTimeline<T>(build, options?)`: `build` receives `{timeline, scope, selector}`; option `dependencies`; returns a ref to attach to the scope element. It "Builds a paused GSAP timeline and seeks it to the current frame". Rule headings: no playback or seeking, no callbacks, synchronous builders only, only element targets, no unseeded randomness, no stray animations. `gsap` is a peer dependency. — [useGsapTimeline()](https://www.remotion.dev/docs/gsap/use-gsap-timeline)

Flicker and determinism — [Flickering](https://www.remotion.dev/docs/flickering)
- "Remotion opens multiple tabs to render the video ... Tabs don't share state and animations that run independent of `useCurrentFrame()` will break." Checklist: same visual when called multiple times; no reliance on frame order; no animation while paused; no randomness except `random()`.
- `--concurrency=1` is "a viable path if the effort of refactoring is too big" but slower, "the correct timing of the animations is still not guaranteed", and it blocks Lambda.
- Asset rules: use the Remotion media tags, `delayRender()`, wait for fonts, and "Avoid using the `background-image` and `mask-image` CSS properties".

Performance — [Performance Tips](https://www.remotion.dev/docs/performance); [Using the GPU](https://www.remotion.dev/docs/gpu)
- GPU-dependent content: "WebGL content (Three.JS, Skia, P5.js, Mapbox etc.)", "2D Canvas graphics", and "`box-shadow`, `text-shadow`, `background-image: linear-gradient()`, `background-image: radial-gradient()`, `filter: blur()`, `filter: drop-shadow()`". The GPU page also lists `transform` and video decoding. "Compute instances in the cloud do not have a GPU and may take a long time to render these effects ... Consider replacing those effects with a precomputed image".
- Use `useMemo()`/`useCallback()`; `png` is slower than `jpeg` (needed only for transparency); `--scale` lowers resolution; `--log=verbose` lists the slowest frames; `npx remotion benchmark` finds the best `--concurrency`.

GL renderer and Chromium flags — [--gl flag](https://www.remotion.dev/docs/gl-options); [Chromium flags](https://www.remotion.dev/docs/chromium-flags); [WebGL and WebGPU](https://www.remotion.dev/docs/webgl)
- Backends: `null` ("default in Remotion 4.0, lets Chrome decide"), `angle` ("default in Remotion 5.0"), `egl`, `swiftshader`, `vulkan` (v4.0.41), `angle-egl`, `swangle` ("default on Lambda and Cloud Run").
- Remotion 4.0 recommendation: with WebGL/WebGPU/Three.js use `angle` on a desktop, `angle-egl` on a cloud GPU instance, `swangle` on Lambda, and "On a machine with no GPU, `swangle` is recommended. Rendering might be slow." Without WebGL, "the default renderer (`null` on local, `swangle` on Lambda and Cloud Run) is the best choice."
- "Memory leaks are a known problem with `angle`"; in 4.0 GitHub Actions fail with `angle` because runners have no GPU. `swangle` is "Swiftshader on Angle", default on Lambda since v3.0.8.
- Remotion 5.0: `angle` by default; "Chromium automatically falls back to software rendering through SwiftShader otherwise. No renderer option is needed".
- WebGL-dependent packages named: "`@remotion/effects`, `@remotion/three`, Skia and map libraries"; in 4.0 enable with `--gl=angle` or `Config.setChromiumOpenGlRenderer('angle')`.
- Custom flags from v4.0.543: `chromiumOptions.flags` (keys without `--`; `true` adds, a string sets, `false` removes), `features`, `blinkFeatures`; CLI `--chromium-flags='{...}'`, `--chromium-features`, `--chromium-blink-features`; config `Config.setChromiumFlags()`, `Config.setChromiumFeatures()`, `Config.setChromiumBlinkFeatures()`. The docs' own example sets `'disable-gpu-rasterization': true` and `'disable-gpu-compositing': true`. "Remotion's default Chrome flags ... can change between patch versions."

Licence — [License & Pricing](https://www.remotion.dev/docs/license/pricing); [5.0 License changes](https://www.remotion.dev/docs/license/5-0-changes)
- Free License: "For individuals and companies of up to 3 people ... all features included, unlimited commercial use."
- Company License: Remotion for Automators at $0.01 per render, minimum $100 per month; Remotion for Creators at $25 per month per seat (covers local motion-design work "including using AI agents and Remotion Studio"). Enterprise from $500 per month.
- Remotion 5.0 will count contractors, freelancers and founders toward the headcount of 4 that triggers a Company License, and require usage reporting from Automators customers.

Snippets
- `https://www.remotion.dev/docs/miscellaneous/snippets/` and its `.md` form returned 404; no snippet pages were read.

### Inferences
- With every package pinned to 4.0.549, code that attaches a hand or cuff with `getPointAtLength(path, len)` must clamp `len` to `getLength(path)` or handle `null`; the pre-4.0.498 behaviour (returning the end point) is gone.
- `interpolatePaths()` with `posterize` gives stepped ("on twos") mouth or expression morphs in one call and accepts per-segment easing; it still requires matching move/close structure, so the "same command structure in every variant" rule from the earlier notes holds.
- `cutPath()` gives a sleeve or glove as a sub-length of the limb path without dash-array tricks; `getTangentAtLength()` gives the hand angle at the hose end.
- For this rig no WebGL is involved, so by Remotion's own rule the default GL setting is correct and `--gl` should be left unset. The Chromium flag overrides (v4.0.543+) are available at 4.0.549 if software rasterisation needs tuning.
- `<HtmlInCanvasMotionBlur>` is the documented recommendation, but "Rendering always works" is stated for Remotion's bundled Chrome (Chromium 157 from v4.0.534). This project renders with a Playwright headless shell, so support there is untested; `<CameraMotionBlur>` remains the fallback that needs no browser feature, at the cost of colour accuracy.
- `@remotion/gsap` only tweens DOM/SVG elements, so it does not suit a rig whose pose is computed as numbers and passed as props.

### Gaps
- The docs give no guidance on SVG node counts, clip-path or filter cost per frame.
- `Interactive.Svg`/`Interactive.Path` appear in the `interpolatePaths()` example (Studio keyframe editing); their page was not read.
- The two docs pages disagree on when `angle-egl` arrived (v4.0.52 on the `--gl` page, v4.0.51 on the Chromium flags page).
- `@remotion/shapes` and `@remotion/noise` are not installed in this project's `node_modules` (only `paths` and `effects` among those discussed), so signatures were checked against docs, not local type files.

---

## 7. MDN / W3C / React: clipPath versus mask, paint-order, non-scaling stroke, unique SVG ids

### Takeaway
The specifications confirm the structural difference (a clip path is conceptually a 1-bit geometric mask that ignores fill and stroke; a mask uses luminance or alpha of rendered content and groups its target like opacity does), but neither MDN nor the spec states a performance cost. `paint-order="stroke"` and `vector-effect="non-scaling-stroke"` behave as the earlier notes assumed. React documents `useId` for accessibility attributes, not SVG ids.

### Cited Findings
- `<clipPath>`: "A clipping path restricts the region to which paint can be applied." It "is conceptually equivalent to a custom viewport for the referencing element. Thus, it affects the rendering of an element, but not the element's inherent geometry"; the clipped element's bounding box is unchanged. `clipPathUnits` is `userSpaceOnUse` (default) or `objectBoundingBox`. — [MDN: clipPath](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/clipPath)
- "The raw geometry of each child element exclusive of rendering properties such as fill, stroke, stroke-width within a clipPath conceptually defines a 1-bit mask (with the possible exception of anti-aliasing along the edge of the geometry)". An invisible child does not contribute. — [W3C CSS Masking Module Level 1](https://www.w3.org/TR/css-masking-1/)
- A `clip-path` or `mask` value other than none "results in the creation of a stacking context ... the same way that CSS opacity does"; for masks on CSS boxes "all the element's descendants are rendered together as a group with the masking applied to the group as a whole." — [W3C CSS Masking Module Level 1](https://www.w3.org/TR/css-masking-1/)
- `<mask>`: `mask-type` is `alpha | luminance`, default `luminance`. In the MDN tutorial's example the target's pixels "use the luminance value of the mask content as the alpha value". — [MDN: mask](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/mask); [MDN: Clipping and masking](https://developer.mozilla.org/en-US/docs/Web/SVG/Tutorials/SVG_from_scratch/Clipping_and_masking)
- `paint-order` "specifies the order that the fill, stroke, and markers of a given shape or text element are painted"; default `normal`; omitted components follow in default order, so "using `stroke` is equivalent to `stroke fill markers`". The MDN example labels the result "stroke under". — [MDN: paint-order](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/paint-order)
- `vector-effect="non-scaling-stroke"`: "the stroke width is not dependent on the transformations of the element (including non-uniform scaling and shear transformations) and zoom level." The other values (`non-scaling-size`, `non-rotation`, `fixed-position`) "have no implementations and are considered at-risk". — [MDN: vector-effect](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/vector-effect)
- "`useId` is a React Hook for generating unique IDs that can be passed to accessibility attributes." It "returns a unique ID string associated with this particular `useId` call in this particular component"; it must not be used for list keys or cache keys. — [React: useId](https://react.dev/reference/react/useId)

### Inferences
- Because a clip path uses raw geometry only, the eye-white ellipse used as a clip keeps pupils inside the fill edge regardless of the outline's stroke width; the outline must be drawn again on top after the clipped group. Soft or semi-transparent edges need a mask.
- "Clip is cheaper than mask" is a reasonable reading of 1-bit geometry versus per-pixel luminance of rendered content, but it is an inference; no page read states it or measures it.
- With `paint-order="stroke"` the fill covers the inner half of the stroke, so the visible outline is half the stroke width and sits outside the shape; double `strokeWidth` to keep the intended weight.
- `useId` is a sound source of per-instance uniqueness for `clipPath`/`mask`/gradient ids when a character is mounted twice, although React documents it only for accessibility attributes. The generated string's exact character set is not shown on the page read, so test that `url(#id)` references resolve under the project's React version, or derive ids from an explicit `rigId` prop instead.

### Gaps
- No MDN, web.dev or Chromium source read here quantifies clipPath versus mask versus filter cost, in software or GPU mode. A local benchmark is still required.
- web.dev was not consulted.
- The React page was not searched for guidance on `useId` values inside `url(#...)`.

---

## 8. First-hand examples (2024 to 2026) of code-built, rigged, lip-synced 2D characters

### Takeaway
One first-hand source was found and read: the OpenMontage repository's two agent skills, which describe a data-driven SVG rig package animated with GSAP. No published Remotion or Motion Canvas project combining a code-built rig with lip-sync was found.

### Cited Findings
- OpenMontage "character-rigging" skill: "Keep runtime code generic; make each character a data package"; split into independently transformable parts; "Define pivots in the same coordinate space as the artwork"; "Store constraints on moving parts to prevent impossible rotations"; "Keep layer order explicit; do not rely on SVG source order after generation"; "Start with one view and add views only when the shot list requires them." — [calesthio/OpenMontage: character-rigging SKILL.md](https://github.com/calesthio/OpenMontage/blob/main/.agents/skills/character-rigging/SKILL.md)
- Its rig package example: `parts[]` with `id`, `kind` (torso, head, limb), numeric `layer` (10, 30, 40) and `parent`; `joints` keyed by part id with `pivot: [x, y]` and a `rotation: [min, max]` limit (head -20 to 20, arm -70 to 95). Checklist: every moving part has a pivot; "Mouth shapes are separate assets or separate path groups"; eyes and pupils separate when gaze changes; props separate. — [same file](https://github.com/calesthio/OpenMontage/blob/main/.agents/skills/character-rigging/SKILL.md)
- OpenMontage "svg-character-animation" skill: animate transforms, not layout; use stable pivots (GSAP `svgOrigin`, e.g. `gsap.set("#arm_right", { svgOrigin: "390 310" })`); in Remotion "drive a paused timeline from the current frame" (`timeline.progress(frame / durationInFrames)`). Checklist: "Parts stay connected at pivots during motion"; "Frame sampling shows meaningful deltas, not frozen animation." — [calesthio/OpenMontage: svg-character-animation SKILL.md](https://github.com/calesthio/OpenMontage/blob/main/.agents/skills/svg-character-animation/SKILL.md)
- The project's README says its character animation runs on "SVG rigs, pose libraries, GSAP timelines, and HyperFrames", lists "rigged SVG character animation" under its HTML/GSAP runtime rather than Remotion, and shows an AGPLv3 licence badge (the two skill files declare MIT). — [OpenMontage README](https://github.com/calesthio/OpenMontage/blob/main/README.md)

### Inferences
- The OpenMontage package (parts with explicit layer numbers and parents, joints with pivots and rotation limits) is a small independent arrival at the Spine model in section 5, which supports using that shape for the rig data.
- Its Remotion pattern calls `timeline.progress()` by hand, which `@remotion/gsap` forbids inside `useGsapTimeline()` builders; the two approaches should not be mixed.
- The skills contain no lip-sync mapping, IK or head-turn method, so they do not answer how to structure those.

### Gaps
- Two web searches (Remotion + Rhubarb; code-built rig + IK + lip-sync in Motion Canvas or Remotion) returned no project, blog post or showcase entry with a rigged, lip-synced character built in code. Search results did mention a Rive lip-sync write-up and a Codrops article on rebuilding a mascot animation in SVG and GSAP; the Codrops page returned 403 and neither was read.
- OpenMontage's actual rig renderer code and sample rigs were not read (GitHub API access to the repository was not enabled; only raw files at guessed paths were fetched).
- The Remotion showcase and Motion Canvas examples were not browsed.

---

## 9. Status of claims in the earlier notes

### Takeaway
Most structural claims in `rig_construction.md` and `tooling_stack.md` hold up against the primary pages. Four items needed correction (RubberHose Realism, the `@remotion/shapes` and `@remotion/paths` lists, Rive pricing, the motion-blur recommendation), and all Adobe Character Animator material is still unverified.

### Cited Findings

Confirmed
- Harmony peg definition, torso/neck/head with arms on torso and legs on hips, master peg, pivots at the centre of the articulation, auto-patch wording and requirements. — [character-building](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html); [about-pivot](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-pivot.html); [auto-patch](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-auto-patch-articulation.html)
- Draw order separate from hierarchy in both Harmony (Z-nudge) and Spine (slots), previously an unsourced inference. — [about-z-nudge](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-z-nudge.html); [spine-slots](https://en.esotericsoftware.com/spine-slots)
- RubberHose Hose Length, Bend Radius (0 sharp, 100 spread, below 0 loops, above 100 exaggerates), Bend Direction as a multiplier, Auto Rotate: confirmed for RubberHose 2. — [RubberHose 2 controls](https://help.battleaxe.co/rubberhose2/controls)
- Rive bones, joints, auto-weights, IK Bone Count and Strength, "lower constraint overrides". — [bones](https://rive.app/docs/editor/manipulating-shapes/bones.md); [ik-constraint](https://rive.app/docs/editor/constraints/ik-constraint.md)
- Spine IK Bend direction, Stretch, Softness, Compress, Uniform, Mix, and "Stretch is not applied when softness is greater than 0"; runtimes need a Spine Editor licence. — [spine-ik-constraints](https://en.esotericsoftware.com/spine-ik-constraints); [runtimes licence](https://esotericsoftware.com/spine-runtimes-license)
- Remotion: `--gl` values and the `swangle` recommendation for GPU-less machines; WebGL-dependent package list; GPU-accelerated CSS list; flicker rules; `@remotion/gsap` from v4.0.517 and its rules; `<RemotionRiveCanvas>` prop list with no state-machine prop; MIT for paths, shapes, noise, animation-utils; `<HtmlInCanvasMotionBlur>` details; Chromium flags from v4.0.543; Free License for up to 3 people. The live site matches what was read from the repo. — pages in section 6
- Rive CLI builds `.riv`/`.rev` from `.rml`; no sign-in to build locally, sign-in to publish or export `.rev`; Free plan has a splash screen and 50 CLI publishes a month. — [CLI getting started](https://rive.app/docs/cli/getting-started.md); [pricing](https://rive.app/docs/account-admin/pricing.md)
- SVG: `paint-order="stroke"` and `vector-effect="non-scaling-stroke"` behaviour; clip paths are geometric. — section 7

Corrected
- RubberHose **Realism** is not a foreshortening or length-preserving control. It sets how sharply the hose snaps straight (100% = like plain IK, lower = softer). Foreshortening comes from intermediate **Bend Direction** values. — [RubberHose 3 controls](https://battleaxe.co/rubberhose/docs/controls); [RubberHose 2 controls](https://help.battleaxe.co/rubberhose2/controls)
- RubberHose 3 renames the controls: Bend Radius is now per-bend-point **Roundness** (0 to 100%), Bend Direction is **Direction**, and there are new Slide and Simple bend controls. The cited URL `battleaxe.co/docs/rubberhose-controls` redirects to `battleaxe.co/rubberhose/docs/controls`. — [RubberHose 3 controls](https://battleaxe.co/rubberhose/docs/controls)
- `@remotion/paths`: the remembered list missed `interpolatePaths`, `centerPath`, `getInstructionIndexAtLength`, `reversePath`, `normalizePath`; and `getPointAtLength`/`getTangentAtLength` now return `null` beyond the path length (v4.0.498+). — [paths index](https://www.remotion.dev/docs/paths)
- `@remotion/shapes`: also has Arrow, Callout, Heart and Spark, each with a `make*()` function. — [shapes](https://www.remotion.dev/docs/shapes)
- Motion blur: `@remotion/motion-blur` is MIT (was "not checked"), and `<CameraMotionBlur>`/`<Trail>` are now "not recommended anymore". — [motion-blur api](https://www.remotion.dev/docs/motion-blur/api); [guide](https://www.remotion.dev/docs/motion-blur)
- `--gl`: `angle` becomes the default in Remotion 5.0 with automatic SwiftShader fallback (new information). — [--gl flag](https://www.remotion.dev/docs/gl-options)
- Rive pricing: Cadet $17 monthly or $108 yearly per seat; Voyager $49 or $384; Enterprise $1,440 yearly. The earlier $9/$32/$120 figures are annual prices per month. Rive meshes apply to images and components, not vector paths (vectors bind to bones directly), consistent with the earlier note. — [Rive pricing](https://rive.app/docs/account-admin/pricing.md); [meshes](https://rive.app/docs/editor/manipulating-shapes/meshes.md)
- Harmony lip-sync: the earlier notes had no Harmony chart; it is A to G plus X, with no H shape. — [about-lip-sync](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html)
- Duik: earlier findings rested on course descriptions; the official guide now supplies the structure (bones as shape layers driving artwork, auto-rig, IK controller parameters). — [Duik guide](https://duik.org/guide/Angela/guide/constraints/kinematics.html)

Still unverified
- Everything about Adobe Character Animator (section 2).
- Harmony's manual patch articulation page and the Harmony 12.2 rigging sequence list (pages gone or not re-read).
- The 2-bone IK articles (Juckett, CMU), School of Motion, aescripts, Moho, blink-timing tutorials, Disney Research, and the design-rule sources: outside this task's list and not re-fetched.
- Lottie, Skia, PixiJS, Theatre.js, Motion Canvas/Revideo, GSAP licence, and the LLM-animation papers in `tooling_stack.md`: not re-checked in this pass.
- The `unpkg.com` WASM download in `@remotion/rive`: read earlier from package source, not re-read.

### Inferences
- The rig design in the earlier notes (bone tree with world-matrix forward kinematics, flat depth-sorted draw list, capsule joints, 2-bone IK with bend sign, stroked-path hose limbs, mouth bank keyed A to X) is consistent with every vendor model verified here; the changes are refinements: make `bend` continuous in [-1, 1], add a softness term, store rotation limits per joint, and guard `getPointAtLength()` against `null`.

### Gaps
- No source in this pass measured SVG rendering cost in this container; the earlier call for a local benchmark stands.
