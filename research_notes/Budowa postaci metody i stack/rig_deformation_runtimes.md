# Rig deformation methods and headless-capable runtimes for 2D cutout characters (state: 11 December 2026)

Legend for every bullet: **[V]** = read on the linked page (or in the installed npm package) during this research; **[S]** = taken from a search-result summary of the linked page, page itself not opened; **[I]** = my inference, not stated by a source. Version numbers from npm were read with `npm view` on 2026-12-11.

Sources that could not be fetched (not bypassed): `docs.toonboom.com` "about-deformer" URLs (HTTP 404 on two guessed paths; search summaries used instead), `remotion.dev/docs/rive/rive` (404; the correct page `/docs/rive/remotionrivecanvas` was read), the SIGGRAPH 2014 skinning course PDF (binary, unreadable by the fetch tool), GitHub REST API (not enabled in this session, so last-commit dates of repos are unknown).

---

## 1. How do the professional tools actually bend a limb or turn a head (LBS, FFD, ARAP, bone-weighted vector points)?

### Takeaway
None of the professional tools bends a limb by rotating a rigid shape. They all move the *points* of the artwork (mesh vertices over a texture, or the vector path's own control points and bezier handles) as a weighted blend of several bone transforms, and then correct the result with a second layer (deform keys, smart-bone/corrective actions, lattice or envelope deformers, drawing substitution). Our "capsule plus rigid rotation" rig is missing both layers, which is exactly why arms read as tubes and joints as hinges.

### Cited Findings

**Spine (Esoteric Software)**
- [V] A mesh attachment "is a polygon that is textured with an image"; "Where vertices are placed and how they are connected by edges determines how the mesh deforms." — [Spine User Guide: Meshes](https://esotericsoftware.com/spine-meshes)
- [V] "Meshes can be deformed automatically when bones are transformed by using weights." — [Spine: Meshes](https://esotericsoftware.com/spine-meshes)
- [V] Weights: "Weights are used to bind attachment vertices to bones so when the bones are transformed, the vertices are also transformed." "Each vertex has a weight for each bone that determines the influence of the bone." "if the weight for a bone is 100%, the vertices will move with the bone exactly." — [Spine: Weights](https://esotericsoftware.com/spine-weights)
- [V] Auto weights consider mesh topology, not only vertex-to-bone distance; a Smooth button averages each vertex's weights with its neighbours; a Bones slider caps the number of bones per vertex. — [Spine: Weights](https://esotericsoftware.com/spine-weights)
- [V] Per-vertex animation exists but is discouraged as the main tool: "Mesh vertex positions can be keyed in animations." "Using deform keys should be avoided or kept to a minimum." — [Spine: Meshes](https://esotericsoftware.com/spine-meshes)
- [V] Constraint types present in the export format: `ik` (fields `bones`, `target`, `mix`, `softness`, `bendPositive`, `compress`, `stretch`, `uniform`), `transform`, `path` (`positionMode`, `spacingMode`, `rotateMode`). — [Spine JSON format](https://esotericsoftware.com/spine-json-format)
- [V] Spine 4.3 added sliders (a constraint that applies an animation, driven manually or by a bone), an overhauled transform constraint with clamping, and volume-preserving scaleY for physics and IK constraints. — [Spine 4.3 released](https://en.esotericsoftware.com/blog/Spine-4.3-released)

**Rive**
- [V] Bones bind directly to vector geometry: "Bind the vertices and Bézier handles of a vector path to one or more bones." A vertex and its bezier handles can be weighted separately. — [Rive docs: Bones](https://rive.app/docs/editor/manipulating-shapes/bones)
- [V] "A vertex can be influenced by one or more bound bones, but its combined weights always equal 100%." Auto-weights has an Influences setting that "controls the maximum number of bones, from 1 to 4, that can influence each vertex." — [Rive docs: Bones](https://rive.app/docs/editor/manipulating-shapes/bones)
- [V] Raster images are deformed by adding a mesh to the image and binding the mesh vertices to bones. — [Rive docs: Bones](https://rive.app/docs/editor/manipulating-shapes/bones)

**Live2D Cubism**
- [V] ArtMesh vertices are deformed through containers: "Deforming a deformer with a mesh in a warp deformer also deforms the mesh inside." "By placing the mesh in a rotation deformer, it can be rotated by specifying an angle." "Use deformers to edit vertices together and create shapes with less effort." — [Cubism Editor manual: Deformer](https://docs.live2d.com/en/cubism-editor-manual/deformer/)
- [V] Known weakness of blending vertex positions linearly: "If you try to rotate the ArtMesh or warp deformer significantly, the interpolation will create a shrunken shape"; "If you want to rotate an object without changing its shape, use a rotation deformer." — [Cubism Editor manual: Deformer](https://docs.live2d.com/en/cubism-editor-manual/deformer/)

**Toon Boom Harmony** (official pages returned 404 to the fetcher; the lines below are search summaries of docs.toonboom.com)
- [S] Bone deformer: "allows you to create a bone-like structure in which each part is solid, but with articulations that are flexible." Game Bone is the same without Bias and Region of Influence properties. — [Harmony 22 Premium: How to Use Deformers](https://docs.toonboom.com/help/harmony-22/premium/getting-started/deformation.html)
- [S] Curve deformer: "A drawing rigged with a curve deformation does not merely bend, it will deform along its entire length to match the curve deformation's shape." — [Harmony 24: About Curve Deformations](https://docs.toonboom.com/help/harmony-24/premium/deformation/about-curve-deformation.html)
- [S] Envelope deformer: like a curve deformer whose last point connects to the first to make a closed shape; all points move independently. — [Toon Boom Learn: About envelope deformation](https://learn.toonboom.com/modules/deformation-rigging/topic/about-envelope-deformation)
- [S] Free Form deformer points can sit on the contour or inside the artwork, intended for textured shapes; the Weighted Deform node behaves as a hybrid of Free Form and Envelope deformation. — [Harmony 20: About Weighted Deformations](https://docs.toonboom.com/help/harmony-20/premium/deformation/about-weighted-deformations.html)
- [S] Harmony 25 Premium lists an additional Shape-Aware Deformer. — [Harmony 25 Premium: How to Use Deformers](https://docs.toonboom.com/help/harmony-25/premium/getting-started/deformation.html)

**Moho** (no official Smart Bones manual page was retrieved; forum and manual-tools summaries only)
- [S] Flexible binding (default): every bone influences every point, quick but "rubbery"; region binding limits each point to bones whose influence region contains it; Bone Strength tool edits the region of influence. — [Moho manual: Bone Tools](https://www.lostmarble.com/moho/manual/bone_tools.html)
- [S] Manual point binding is described by the manual as mostly for compatibility and labour-intensive; automatic binding can warp image layers while manual binding cannot. — [Moho manual: Bone Tools](https://www.lostmarble.com/moho/manual/bone_tools.html)
- [S] Smart Bones are bones with a pre-set action; a forum post likens them to a blend of corrective deformations and driven keys from 3D rigging. — [Lester Banks: Working with Moho's Smart Bone actions](https://lesterbanks.com/2016/11/working-mohos-smart-bone-actions/); [Lost Marble forum](https://www.lostmarble.com/forum/viewtopic.php?p=171792)
- [S] Practitioner alternative for clean elbows without a Smart Bone: an extra elbow bone that rotates at half the forearm's angle, with the inner and outer joint points bound to it. — [Lost Marble forum](https://lostmarble.com/forum/viewtopic.php?p=201939)

**After Effects Puppet tool / Character Animator**
- [S] "When you place the first pin, the area within an outline is automatically divided into a mesh of triangles." "When you move one or more Deform pins, the mesh changes shape to accommodate this movement while keeping the overall mesh as rigid as possible." Starch pins stiffen regions; Overlap pins set front/back order when the mesh folds; "Use as few pins as possible". — [Adobe: Animating with Puppet tools](https://helpx.adobe.com/en/after-effects/using/animating-puppet-tools.html)
- [S] Character Animator: Stick tool creates a "Stick"-tagged handle, "For example, to bend an arm or leg. Avoid crossing sticks."; mesh boundary is Contour (wraps opaque pixels) or Rectangle; Dragger/Pin/Dangle tools add Draggable/Fixed/Dangle tags. Page last updated May 24, 2023. — [Adobe: Mesh, attachments, and handles](https://helpx.adobe.com/adobe-character-animator/using/attachment-and-handles.html)

**ARAP (as-rigid-as-possible)**
- [V] Igarashi, Moscovich, Hughes, "As-Rigid-As-Possible Shape Manipulation", ACM Transactions on Graphics 24(3), SIGGRAPH 2005. "The shape is represented by a triangle mesh and the user moves several vertices of the mesh as constrained handles." Free vertices are placed by minimizing per-triangle distortion in a two-step closed-form algorithm (step 1 rotation, step 2 scale); "The key idea is to use quadratic error metrics so that each minimization problem becomes a system of linear equations." No skeleton or FFD domain has to be authored. — [Igarashi project page](https://www-ui.is.s.u-tokyo.ac.jp/~takeo/research/rigid/index.html)

### Inferences
- [I] Definitions, from general graphics knowledge (the skinning course PDF could not be read, so no page citation):
  - **Linear blend skinning (LBS):** each point keeps a bind position p and weights w_i that sum to 1; deformed position = Σ w_i · (M_i · B_i⁻¹ · p), where B_i is bone i's bind matrix and M_i its current matrix. This is exactly what Spine weights, Rive bone binding, DragonBones mesh weights and Moho flexible/region binding compute. Spine JSON even stores the per-bone bind-space position per vertex (see section 4), which is the precomputed B_i⁻¹·p.
  - **Free-form deformation (FFD):** the artwork is embedded in a lattice or cage; moving lattice points moves everything inside by interpolation. Live2D warp deformers, Harmony envelope/free-form deformers are of this family. Note that Spine and DragonBones use the word "deform"/"ffd" for a different thing: per-vertex offset keyframes.
  - **ARAP:** an optimisation over a triangulated shape driven by a few pins; AE Puppet's "as rigid as possible" wording and Character Animator's handle-driven mesh match this family (Adobe does not name the algorithm on the pages read).
  - **Bone-weighted vector points:** LBS applied to bezier anchors and handles instead of texture mesh vertices (Rive, Moho). Output stays a clean vector path, so no texture seams.
- [I] What gives a smooth elbow: at least 2 bones per point with weights that ramp across the joint over a zone roughly as long as the limb is wide, and enough points (3 to 5 cross-sections) inside that zone. With only an "upper" and a "lower" rigid part there is nothing to ramp, hence the hinge look.
- [I] Pure LBS shrinks the limb on the inside of a bend (Live2D documents the same shrink for linear interpolation, cited above). The industry fixes are: (a) a helper bone at half the joint angle (Moho forum, cited), (b) corrective shapes keyed to the joint angle (Moho Smart Bones, Spine deform keys or 4.3 sliders, Live2D parameter keyforms), (c) rotation-specific containers (Live2D rotation deformer).
- [I] "Puffy sleeves" and cloth volume are not produced by skinning. They come from the drawn silhouette (the artwork itself carries the puff) plus secondary deformation: lattice/envelope deformers, deform keys, or physics constraints. For our case the correct route is to take the designer's drawing as the source (image or traced path), triangulate or point-sample it, and skin *that*; the silhouette then matches the reference by construction.
- [I] Head turns in cutout animation are not bone bends: Live2D does them with warp deformers driven by angle parameters, Harmony and Moho largely by drawing substitution or smart-bone actions that swap or reshape facial parts. A code rig needs an equivalent "parameter drives several shape offsets and layer swaps" mechanism.

### Gaps
- Moho's official Smart Bones manual text and Toon Boom's official deformer overview page were not readable; statements about them rest on search summaries and forum posts.
- No page read states which algorithm After Effects Puppet or Character Animator use internally, or whether AE's newer pin types (advanced/bend pins) exist as I asked; the search returned only Deform/Starch/Overlap.
- No source with an LBS formula, "candy-wrapper"/volume-loss artifact description or dual-quaternion comparison could be read in this session.
- DUIK (bones on top of AE puppet pins) was not researched.
- Live2D parameter/keyform interpolation details were not on the page read.

---

## 2. Which runtimes can be driven deterministically per frame from JavaScript, and which need WebGL vs Canvas 2D?

### Takeaway
On Canvas 2D without WebGL the realistic choices are: Rive via `@rive-app/canvas-advanced` (full bone/mesh support, MIT runtime, already wrapped by `@remotion/rive`, but `.riv` is a binary that in practice comes from the Rive editor), Spine via `spine-canvas` with experimental triangle rendering or `spine-canvaskit` (needs a paid Spine Editor licence), and Lottie (no bones). Live2D, DragonBones' official JS renderers, Inochi2D and PixiJS v8 meshes are WebGL/GPU paths and are blocked until WebGL renders in the container.

### Cited Findings

**Spine runtimes (spine-ts)**
- [V] npm: `@esotericsoftware/spine-core`, `spine-canvas`, `spine-canvaskit` all at 4.3.13, modified 2026-08-30; npm licence field `LicenseRef-LICENSE`. — [npm: @esotericsoftware/spine-canvas](https://www.npmjs.com/package/@esotericsoftware/spine-canvas)
- [V] "spine-ts works with data exported from Spine 4.3.xx." Modules: spine-core, spine-webgl, spine-canvas, spine-canvaskit, spine-player, spine-webcomponents, spine-threejs, spine-phaser-v3/v4, spine-pixi-v7/v8. — [spine-ts README, branch 4.3](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.3/spine-ts/README.md)
- [V] "spine-ts Canvas does not support mesh attachments, clipping attachments, or two-color tinting." "Only the alpha channel from tint colors is applied." "Experimental support for mesh attachments can be enabled by setting `spine.SkeletonRenderer.useTriangleRendering` to true." "Note that this experimental mesh rendering is slow and render with artifacts on some browsers." — [spine-ts README 4.3](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.3/spine-ts/README.md)
- [V] Conflict between README and code: in the published 4.3.13 package and in the 4.2 source the switch is an *instance* property `triangleRendering = false` on `SkeletonRenderer`, not a static `useTriangleRendering`. `draw()` calls `drawTriangles` when it is true. `drawTriangles` handles `RegionAttachment` and `MeshAttachment` only. — [spine-canvas SkeletonRenderer.ts, 4.2](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.2/spine-ts/spine-canvas/src/SkeletonRenderer.ts) (4.3.13 confirmed by unpacking the npm tarball: `dist/SkeletonRenderer.js` line 35)
- [V] `spine-canvaskit` "supports all Spine features except two-color tinting" and supports "both NodeJS for headless rendering, and browsers". spine-webgl and spine-player "support all Spine features." — [spine-ts README 4.3](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.3/spine-ts/README.md)
- [V] Spine Runtimes License Agreement (web page): "Last updated November 14, 2026. Replaces all prior versions." Integration is permitted provided "each user of the Products obtains their own Spine Editor license, unless you have licensed the Spine Editor" and comply with Section 2 of the Editor licence; products may not substitute for the Spine Editor; "redistribution of the Products in any form includes this license and copyright notice." "A user is any person or entity that uses a Product other than to integrate or evaluate the Spine Runtimes." — [Spine Runtimes License](https://esotericsoftware.com/spine-runtimes-license)
- [V] The LICENSE file inside npm package 4.3.13 is an older text: "Last updated April 5, 2025" with the same structure (Section 2 of the Editor licence, otherwise each user needs their own Spine Editor licence). — [npm: @esotericsoftware/spine-canvas](https://www.npmjs.com/package/@esotericsoftware/spine-canvas)
- [V] Spine Editor License Section 2: 2.1(b) "You have a valid Spine Editor license at the time each Product or its content is created or modified"; 2.1(c) "no Product made available to others substitutes for the Spine Editor in creating or editing skeletons"; 2.2(b) "You had a valid Spine Editor license at the time each Product or its content was last modified"; 2.4 "a valid Spine Editor license is required to" integrate the Runtimes or create derivative works. Education-licence materials "may not be used for any commercial purpose". Last updated November 14, 2026. — [Spine Editor License](https://esotericsoftware.com/spine-editor-license)
- [V] README plain-language version: "You are welcome to evaluate the Spine Runtimes and the examples we provide in this repository free of charge." "You can integrate the Spine Runtimes into your software free of charge, but users of your software must have their own" Spine licence. — [spine-ts README 4.3](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.3/spine-ts/README.md)
- [V] Prices (USD) as extracted from the purchase page: Essential shows $99 and $69; Professional shows $449 and $379 (the page shows two figures each; which is list and which is current was not unambiguous in the extracted text); Enterprise $2,499 base plus $379 per user per year, required above $500,000 annual revenue; Education from $850 per year for 10 computers. Essential "can't save or export projects that use Professional features such as meshes or IK." "Your Spine license also grants you permission to use the Spine Runtimes in your games and applications." After expiry you can keep distributing existing products but not integrate the runtimes into new ones. — [Spine purchase page](https://esotericsoftware.com/spine-purchase)

**Rive**
- [V] `@rive-app/canvas-advanced` 2.59.0, MIT, modified 2026-12-09. — [npm: @rive-app/canvas-advanced](https://www.npmjs.com/package/@rive-app/canvas-advanced)
- [V] `@rive-app/canvas-advanced` "will create a Canvas2D rendering context"; `@rive-app/webgl2-advanced` "will create a WebGL rendering context." — [Rive docs: Low-level API usage](https://rive.app/docs/runtimes/web/low-level-api-usage)
- [V] Exact low-level API: `const rive = await RiveCanvas({ locateFile })`, `rive.makeRenderer(canvas)`, `await rive.load(new Uint8Array(bytes))`, `file.artboardByName(name)`, `new rive.LinearAnimationInstance(...)` (the doc page misspells it "LinearAnimationInstnace"), `new rive.StateMachineInstance(...)`, `animation.advance(elapsedTimeSec)`, `animation.apply(1)`, `artboard.advance(elapsedTimeSec)`, `artboard.draw(renderer)`, `rive.requestAnimationFrame(renderLoop)`, `rive.resolveAnimationFrame()`. — [Rive docs: Low-level API usage](https://rive.app/docs/runtimes/web/low-level-api-usage)
- [V] `@remotion/rive` 4.0.549 (modified 2026-12-07) depends on `@rive-app/canvas-advanced` 2.31.5 (pinned, older than the current 2.59.0) and `remotion` 4.0.549. — [npm: @remotion/rive](https://www.npmjs.com/package/@remotion/rive)
- [V] `<RemotionRiveCanvas>` "synchronizes with Remotion's time". Props: `src`, `fit`, `alignment`, `artboard` (name or index), `animation` (name or index), `onLoad` (v4.0.58+, receives the Rive `File`), `enableRiveAssetCdn` and `assetLoader` (v4.0.181+). Ref methods (v4.0.180+): `getAnimationInstance()`, `getArtboard()`, `getRenderer()`, `getCanvas()`. State machines are not mentioned on the page. — [Remotion docs: RemotionRiveCanvas](https://www.remotion.dev/docs/rive/remotionrivecanvas)
- [V] `.riv` is "the binary runtime format exported from the Rive Editor": fingerprint bytes "RIVE", varuint major/minor version (current major 7; "Runtimes are compatible with only a single major Rive export format version"), file ID, a table of contents of property keys with 2-bit backing types, then "simply a list of objects, each containing a list of their properties and values". Type and property keys are defined in JSON "core defs" in the rive-cpp repository. No JSON form of a `.riv` file is described. — [Rive docs: Runtime format](https://rive.app/docs/runtimes/advanced-topic/format)

**Lottie**
- [V] `@remotion/lottie` `<Lottie>`: `animationData` is "A JSON object that adheres to the Lottie schema"; `renderer` prop (v4.0.105+) is `"svg"` (default), `"canvas"` or `"html"`; `playbackRate`, `direction`, `loop`, `onAnimationLoaded`, `assetsPath`. "If the identity of the object changes, the animation will be re-initialized". — [Remotion docs: Lottie](https://www.remotion.dev/docs/lottie/lottie)
- [V] `lottie-web` 5.13.0, MIT, npm last modified 2025-05-21. — [npm: lottie-web](https://www.npmjs.com/package/lottie-web)
- [S] Lottie spec v1.0 shape types: Rectangle, Ellipse, Path, PolyStar; a Path is a bezier with `v` (vertices), `i` and `o` (in/out tangents, relative to the vertex) and closed flag; an animated property's `k` becomes an array of keyframes. The spec is a formalised subset of what players support. — [Lottie spec 1.0](https://lottie.github.io/lottie-spec/1.0/single-page)

**DragonBones**
- [V] DragonBonesJS repository: MIT licence; footer "Copyright (c) 2012-2025 The DragonBones team and other contributors"; 416 commits, no releases listed, not marked archived; supported engines listed: Egret, PixiJS, Phaser, Hilo, Cocos Creator (a ThreeJS folder exists). No Canvas 2D renderer is mentioned. README recommends the "LoongBones" editor (loongbones.app). — [DragonBonesJS](https://github.com/DragonBones/DragonBonesJS)

**Live2D Cubism SDK for Web**
- [V] "License agreement required for business entities publishing a content using Live2D SDK"; agreement must be completed at least one month before release. Individuals and small-scale enterprises are exempt from the licence and payment except for "Expandable Applications". The SDK is free to download for development; the licence is "only required upon releasing your content". For content "provided to end users in video format" the page points to a running-royalty plan for video content. A JPY 20 million annual revenue figure appears for VTuber streaming businesses. Fees are not on this page; no date other than "© 2010-2026 Live2D Inc." — [Live2D SDK licence](https://www.live2d.com/en/sdk/license/)
- [S] Rendering in the Web SDK goes through `CubismRenderer_WebGL`; from Cubism 5 SDK for Web R2 each canvas is a separate `WebGLRenderingContext`; textures require `UNPACK_PREMULTIPLY_ALPHA_WEBGL`. — [Cubism SDK manual: Multiple canvases](https://docs.live2d.com/en/cubism-sdk-manual/multiple-canvas/); [Notes specific to the Web version](https://docs.live2d.com/en/cubism-sdk-manual/point-to-note)

**Inochi2D**
- [V] BSD-2-Clause; written in D with a C FFI; "Inochi2D may be used on the web via WebAssembly" but it "currently requires a patched `druntime` source tree"; loads `inx` and `inp` model files; GPU "Depends on renderer backend". — [Inochi2D repository](https://github.com/Inochi2D/inochi2d)

**PixiJS / Paper.js / Two.js**
- [V] `pixi.js` 8.23.0, MIT, modified 2026-12-10. `MeshRope` is "A specialized mesh that renders a texture along a path defined by points"; options `points`, `texture`, `textureScale` (0 stretches, positive repeats), `width`. The same docs note filters are WebGL/WebGPU only and ignored by the Canvas renderer. — [PixiJS docs: MeshRope](https://pixijs.download/release/docs/scene.MeshRope.html); [npm: pixi.js](https://www.npmjs.com/package/pixi.js)
- [V] The separate legacy package `@pixi/canvas-renderer` is at 7.4.3 (last modified 2025-03-06), i.e. the v7 line. — [npm: @pixi/canvas-renderer](https://www.npmjs.com/package/@pixi/canvas-renderer)
- [V] `paper` 0.17.0 (MIT, modified 2026-12-10) and `two.js` 0.8.26 (MIT, modified 2026-12-08) are current on npm. — [npm: paper](https://www.npmjs.com/package/paper); [npm: two.js](https://www.npmjs.com/package/two.js)

### Inferences
- [I] Determinism per Remotion frame: anything with an explicit "set pose at time t" works. Spine: build `Skeleton` + `AnimationState`, and for frame f either `animation.apply(skeleton, lastTime, t, ...)` directly or re-create state and `update(t)`; then `updateWorldTransform` and draw. Rive low-level: `advance(dt)` is incremental, so for random-access frames (Remotion renders frames out of order across tabs) reset the instance and advance to `frame / fps`, which is presumably what `@remotion/rive` does ("synchronizes with Remotion's time" is all the docs say). Lottie: `@remotion/lottie` seeks by frame. Spine physics constraints and Rive state machines are history-dependent, so they are not safe for out-of-order frame rendering unless simulated from t=0 each frame.
- [I] Spine licence for our use: hand-writing Spine JSON does not avoid the licence, because Section 2.4 ties *integrating the runtimes* to a valid Editor licence regardless of where the data came from. One Professional licence (meshes/IK are Professional features) would cover integrating spine-ts into our Remotion pipeline. Viewers of a rendered YouTube video do not run the runtime, so they are not "users of the Product" in the licence's sense; the licence pages read have no clause about videos. This reading is mine; confirm with Esoteric before relying on it. A product that lets an AI agent author skeletons for the runtimes and is "made available to others" would collide with 2.1(c); an in-house pipeline is not made available to others.
- [I] Rive is the only stack where runtime licence (MIT) and Canvas 2D support line up with no fee, but authoring is the catch: writing `.riv` from code means implementing a binary writer against the rive-cpp core defs, with no official writer or JSON form documented. Practical only if a human rigs in the Rive editor and the agent just drives named animations/inputs. Rive editor plan terms and pricing were not checked.
- [I] Lottie can be fully authored as JSON by code and renders in SVG or Canvas 2D, but it has no bone or weight concept in the spec pages found; a bend has to be baked as per-frame path keyframes (`v`/`i`/`o` arrays), which means we would compute the skinning ourselves and use Lottie only as a container. That adds nothing over drawing our own SVG path each frame.
- [I] DragonBones is free (MIT) and has an open JSON format with meshes and weights, but its official JS renderers target WebGL-first engines (Pixi, Phaser, Egret, Hilo, Cocos) and the project shows no releases; using it on Canvas 2D means writing our own renderer for its data, at which point the format is the only thing borrowed.
- [I] Paper.js and Two.js are vector scene-graph libraries (Paper has an SVG/canvas backend and runs in Node via paper-jsdom; Two.js has svg/canvas/webgl renderers). Neither has bones or skinning; they would only be drawing back ends. This is from general knowledge, their docs were not opened.
- [I] PixiJS v8 core is WebGL/WebGPU; Canvas support for meshes in v8 was not confirmed, and the v7 canvas renderer is a legacy package. Treat Pixi meshes as WebGL-dependent for now.
- [I] `spine-canvaskit` (Skia compiled to WASM, CPU raster surface) is the most promising Spine path that avoids WebGL and still renders meshes and clipping correctly, either in Node (render PNG frames, feed Remotion as an image sequence) or in the page. Whether CanvasKit's software surface works inside Remotion's headless Chromium was not tested.

### Gaps
- Last commit dates and archive status via API for DragonBonesJS, Inochi2D, spine-runtimes, rive-wasm: GitHub API was not available in this session.
- Whether `@rive-app/canvas-advanced` Canvas2D renderer supports every Rive feature (feathering, vector meshes, Rive Renderer-only effects) was not checked.
- Rive editor licensing/pricing and whether Rive output may be used commercially on YouTube on the free plan: not researched.
- Live2D fee amounts and the exact threshold that defines "small-scale enterprise" (commonly cited as JPY 10 million annual sales, but the page read did not show that number): not verified.
- Lottie "no bones" is absence of evidence in the search results, not a statement read in the spec.
- Paper.js, Two.js, PixiJS canvas-mesh capabilities: only npm metadata was verified.
- Spine price ambiguity ($69 vs $99, $379 vs $449): the page showed both numbers; check the live page for the current one.

---

## 3. Remotion and WebGL in headless Linux: `--gl` values, what works without a GPU, blank output

### Takeaway
Remotion 4 leaves the GL backend to Chrome by default (`null`), which on a GPU-less Linux container typically yields no usable WebGL; the documented no-GPU value is `swangle`, and `angle` is documented to fail on GPU-less CI. So the blank WebGL in our container is most likely a configuration issue worth one test (`--gl=swangle`), but Canvas 2D and SVG paths remain the safe baseline.

### Cited Findings
- [V] Accepted values for `--gl`, `chromiumOptions.gl` and `Config.setChromiumOpenGlRenderer()`: `null`, `angle`, `egl`, `swiftshader`, `swangle`, `vulkan` (from v4.0.41), `angle-egl` (from v4.0.52). — [Remotion docs: gl options](https://www.remotion.dev/docs/gl-options)
- [V] Defaults: Remotion 4.0 uses `null` locally (Chrome decides) and `swangle` on Lambda and Cloud Run. Remotion 5.0 defaults to `angle`, with Chromium falling back to software rendering through SwiftShader when no compatible GPU exists; Lambda/Cloud Run keep `swangle`. — [Remotion docs: gl options](https://www.remotion.dev/docs/gl-options)
- [V] Recommendations: desktop WebGL/WebGPU/Three.js use `angle`; Linux cloud instance with a GPU use `angle-egl`; no GPU use `swangle` (may be slow); if no WebGL is used keep the default. — [Remotion docs: gl options](https://www.remotion.dev/docs/gl-options)
- [V] Warnings: `angle` has known memory leaks (split long renders); in Remotion 4.0, GitHub Actions fails with `angle` because runners have no GPU. — [Remotion docs: gl options](https://www.remotion.dev/docs/gl-options)
- [V] "In Remotion 4.0, enable WebGL and WebGPU when rendering from the CLI: `npx remotion render --gl=angle`"; `Config.setChromiumOpenGlRenderer('angle')` in `remotion.config.ts` for Studio and CLI. "In Remotion 5.0, you don't need to specify any option for `--gl`." "The renderer does automatically enable WebGL and WebGPU if possible and uses software fallbacks otherwise." — [Remotion docs: WebGL](https://www.remotion.dev/docs/webgl)
- [V] `Config.setChromiumOpenGlRenderer()` applies to CLI commands only; Node APIs (`renderMedia()` etc.) need `chromiumOptions.gl`. — [Remotion docs: gl options](https://www.remotion.dev/docs/gl-options)
- [S] Remotion's troubleshooting page for WebGL context errors recommends `--gl=angle`, and `--gl=swangle` on machines without a GPU such as Lambda. — [Remotion docs: webgl2-context troubleshooting](https://www.remotion.dev/docs/troubleshooting/webgl2-context)
- [S] Chromium-level precedent: a Launchpad bug reports the default ANGLE renderer failing in headless mode in the snap build, with swiftshader making WebGL work. — [Launchpad bug 1959416](https://bugs.launchpad.net/bugs/1959416)

### Inferences
- [I] Order to test in our container (Remotion 4.0.x): `--gl=swangle`, then `--gl=swiftshader`, then `--gl=angle`; and pass `chromiumOptions: { gl: 'swangle' }` if rendering through `renderMedia()`, since the config-file setter does not reach the Node API.
- [I] A WebGL canvas can also read back blank when the frame is captured after the drawing buffer was cleared; libraries usually need `preserveDrawingBuffer: true` or to draw synchronously inside the frame's render. The Remotion pages read do not discuss this, so it is a general WebGL caveat, not a documented Remotion issue.
- [I] Software GL (SwiftShader) is slow per frame; for a single skinned character Canvas 2D or SVG is likely faster and has no GL risk.

### Gaps
- No Remotion page or issue found that documents "blank WebGL output in Docker/Linux" specifically, nor which Chrome Headless Shell build our container uses.
- `egl` and `vulkan` behaviour without a GPU is not described on the pages read.
- Not tested in the container during this research.

---

## 4. Is there a JSON rig format an agent can write by hand, with mesh vertices and bone weights?

### Takeaway
Yes, two: Spine JSON (well documented, weights embedded in the `vertices` array, but usable with the official runtimes only under a Spine Editor licence) and DragonBones JSON 5.5 (MIT tooling, separate `weights`/`bonePose`/`slotPose` arrays, thinly documented). Both are plain enough for an agent to emit; an own minimal schema modelled on them is equally feasible if we write the renderer ourselves.

### Cited Findings

**Spine JSON** — all from [Spine JSON format](https://esotericsoftware.com/spine-json-format) unless noted
- [V] Top level: `skeleton` (`hash`, `spine`/version, `x`, `y`, `width`, `height`, `fps`, `images`, `audio`), `bones`, `slots`, `ik`, `transform`, `path`, `skins`, `animations`.
- [V] `bones[]` (parents before children): `name`, `parent`, `length`, `transform`, `skin`, `x`, `y`, `rotation`, `scaleX`, `scaleY`, `shearX`, `shearY`, `color`.
- [V] `slots[]` (draw order): `name`, `bone`, `color`, `dark`, `attachment`, `blend`.
- [V] `ik[]`: `name`, `order`, `skin`, `bones`, `target`, `mix`, `softness`, `bendPositive`, `compress`, `stretch`, `uniform`. `transform[]`: `name`, `order`, `bones`, `target`, offsets, `rotateMix`, `translateMix`, `scaleMix`, `shearMix`, `local`, `relative`. `path[]`: `bones`, `target`, `positionMode`, `spacingMode`, `rotateMode`, `rotation`, `position`, `spacing`, `rotateMix`, `translateMix`.
- [V] `skins[]`: `name`, `attachments` as slot name → attachment name → attachment; `type` defaults to `"region"`.
- [V] Mesh attachment: `path`; `uvs` "A list of number pairs that are the texture coordinates for each vertex."; `triangles` "A list of vertex indices that define each triangle for the mesh."; `vertices`; `hull` "The number of vertices that make up the polygon hull. The hull vertices are always first in the vertices list."; `edges` (nonessential); `color`, `width`, `height`.
- [V] Weights encoding: "A mesh is weighted if the number of vertices > number of UVs." For each vertex the list holds the number of influencing bones, then for each bone: bone index, bind position X, bind position Y, weight.
- [V] Other attachment types: `linkedmesh` (`path`, `skin`, `parent`, `deform`), `clipping` (`end`, `vertexCount`, `vertices`).
- [V] Animations: `bones` → `rotate` (`angle`), `translate`, `scale`, `shear`, each key with `time` and `curve`; `slots` → `attachment`, `color`, `twoColor`; `ik`, `transform`, `path` timelines; `deform` nested skin → slot → mesh name → keys with `time`, `offset`, `vertices` (offsets added to setup positions), `curve`; `events`; `draworder`.
- [V] Caveat: the page's example shows `"spine": "3.8.24"` and the fetched text uses older key names (`rotateMix`, `translateMix`), so the page may lag behind 4.x. Spine 4.3 states skeletons must be re-exported with 4.3 for the 4.3 runtimes and mentions "Improved JSON readability, size, and numeric precision" without documenting the schema change. — [Spine JSON format](https://esotericsoftware.com/spine-json-format); [Spine 4.3 released](https://en.esotericsoftware.com/blog/Spine-4.3-released)

**DragonBones JSON 5.5** — all from [DragonBones Tools: dragonbones_json_format_5.5.md](https://raw.githubusercontent.com/DragonBones/Tools/master/doc/dragonbones_json_format_5.5.md)
- [V] The document is an annotated example, not a formal schema. Top level: `name`, `version` (`"5.5"`), `compatibleVersion`, `frameRate` (default 24), `userData`, `armature[]`.
- [V] `armature[]`: `name`, `frameRate`, `type`, `defaultActions`, and lists `bone`, `slot`, `skin`, `ik`, `animation`.
- [V] `bone[]`: `name`, `parent`, `transform` {`x`, `y`, `skX`, `skY`, `scX`, `scY`}. `slot[]`: `name`, `parent`, `displayIndex`, `blendMode`, `color` {`aM`,`rM`,`gM`,`bM`,`aO`,`rO`,`gO`,`bO`}.
- [V] `skin[].slot[].display[]`: `name`, `type` (`image` default, `armature`, `mesh`, `boundingBox`), `path`, `share`, `inheritDeform`, `transform`, `pivot`.
- [V] Mesh display fields shown in the example: `vertices` (flat x,y list), `uvs` (0..1), `triangles` (index list), `weights` (example `[1, 0, 1.0, 2, 0, 0.5, 1, 0.5]`), `slotPose` (6 numbers), `bonePose` (example `[0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0]`). The document gives no description of the encoding of `weights`, `slotPose`, `bonePose`.
- [V] `ik[]`: `name`, `bone`, `target`, `bendPositive`, `chain`, `weight`.
- [V] `animation[]`: `name`, `playTimes`, `duration`; `bone[]` timelines with `translateFrame`, `rotateFrame` (`rotate`, `skew`, `clockwise`), `scaleFrame`; `slot[]` with `displayFrame`, `colorFrame`; `ffd[]` with `name` (mesh), `skin`, `slot`, `frame[]` {`offset`, `vertices` (pairs added to setup vertex positions), `duration`, `tweenEasing`, `curve`}; `zOrder`.
- [V] The document contains errors (an `ik` timeline example named "meshName", full-width commas in an example).

### Inferences
- [I] DragonBones `weights` reads as: per vertex, bone count, then (bone index, weight) pairs; `bonePose` as (bone index, 6-number bind matrix) per bone and `slotPose` as the mesh's bind matrix. This matches the example numbers but is not stated in the document; verify against the DragonBonesJS parser before relying on it.
- [I] Spine's weighted `vertices` stores each vertex's position in each influencing bone's local space, so the runtime computes world = Σ w · (boneWorld · local) with no inverse bind matrix at runtime. An agent generating this must compute those local positions from the setup pose; that is a small, testable function.
- [I] Because the documented Spine JSON page may predate 4.3 and 4.3 runtimes require 4.3 exports, hand-written JSON should be validated by loading it with `SkeletonJson.readSkeletonData` from `@esotericsoftware/spine-core@4.3.13` in a unit test, or the pipeline should pin a 4.2.x runtime whose format matches the documented fields more closely.
- [I] A minimal own schema is enough for our need: `bones[] {name, parent, x, y, rotation, length}`, `parts[] {name, z, path: [{x, y, hIn, hOut, weights: [[bone, w], ...]}], fill, stroke}`, `poses/animations {bone → rotation/translation keys}`, plus optional `correctives {driverBone, angle → point offsets}`. This copies the concepts of Spine/DragonBones/Rive without their runtimes or licences.

### Gaps
- The exact current (4.2/4.3) Spine JSON key names for constraints and mix values, and the 4.3 schema changes (constraints, sliders, physics), were not verified; the public format page appears partly outdated.
- No official textual specification of DragonBones `weights`/`bonePose`/`slotPose` was found.
- Whether Esoteric's licence treats hand-authored Spine-format data differently from editor exports is not addressed on the pages read (see section 2 inference).

---

## 5. Deforming SVG paths directly with bones; path morphing libraries; textured triangle warping on Canvas 2D

### Takeaway
The cleanest fit for Remotion with SVG/Canvas 2D only is to do what Rive and Moho do: apply bone weights to the path's own anchor points and bezier handles and re-emit the `d` string every frame. Textured triangle warping on Canvas 2D works (Spine's own canvas back end does it with clip plus affine transform) but is slow and shows seams; morphing libraries interpolate between whole shapes and are not a rigging method.

### Cited Findings
- [V] Rive binds "the vertices and Bézier handles of a vector path to one or more bones", weights per vertex sum to 100%, up to 4 influences per vertex, and vertex and handles can be weighted separately. This is the reference design for bone-weighted vector points. — [Rive docs: Bones](https://rive.app/docs/editor/manipulating-shapes/bones)
- [V] Canvas 2D textured-triangle technique as implemented in `spine-canvas` `drawTriangle`: build the triangle path with `moveTo`/`lineTo`/`closePath`; compute the affine map from UV space to screen space (`const a = (v2 * x1 - v1 * x2) * det;` ... `const e = x0 - a * u0 - c * v0;`); then inside `save()`/`restore()` call `ctx.transform(a, b, c, d, e, f)`, `ctx.clip()`, `ctx.drawImage(img, 0, 0)`. Degenerate triangles (zero UV determinant) are skipped. The whole image is drawn once per triangle and clipped. — [spine-canvas SkeletonRenderer.ts](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.2/spine-ts/spine-canvas/src/SkeletonRenderer.ts)
- [V] Esoteric's own assessment of that technique: "this experimental mesh rendering is slow and render with artifacts on some browsers." — [spine-ts README 4.3](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/4.3/spine-ts/README.md)
- [V] flubber: "Some best-guess methods for smoothly interpolating between 2-D shapes." API: `interpolate(from, to, options)`, `toCircle`, `toRect`, `fromCircle`, `fromRect`, `separate`, `combine`, `interpolateAll`, helpers `toPathString`, `splitPathString`; option `maxSegmentLength` (default 10). Limits: only the first outer shape is used, holes ignored; curves are converted to polygons (keeping original vertices is a to-do); unclosed lines unsupported. MIT. — [flubber README](https://github.com/veltman/flubber)
- [V] flubber on npm is 0.4.2, last modified 2022-06-18. — [npm: flubber](https://www.npmjs.com/package/flubber)
- [V] Live2D documents the generic failure of interpolating point positions linearly through a large rotation: "the interpolation will create a shrunken shape". The same applies to morphing between two drawn poses of a limb. — [Cubism Editor manual: Deformer](https://docs.live2d.com/en/cubism-editor-manual/deformer/)
- [V] ARAP gives pin-driven deformation of a triangulated shape with two linear solves and no skeleton. — [Igarashi project page](https://www-ui.is.s.u-tokyo.ac.jp/~takeo/research/rigid/index.html)

### Inferences
- [I] Recommended method for our pipeline (SVG output, no WebGL, no licence): (1) take the designer's drawing and trace each body part as a closed bezier path (or import the designer's SVG); (2) keep limbs as *one* path spanning shoulder to wrist rather than two capsules; (3) give every anchor and handle weights to 1 to 3 bones, ramping across joints (weights can be computed automatically from distance along the bone chain with a smoothstep falloff, then smoothed as Spine's Smooth does); (4) per frame compute bone world matrices from the pose (FK plus a 2-bone analytic IK for arms/legs), skin the points with LBS, and write the `d` attribute; (5) add a half-angle helper bone or angle-driven corrective offsets at elbows/knees to stop inner-bend collapse; (6) keep fills/strokes as SVG so there are no texture seams and output is resolution independent. All of this is pure functions of the frame number, so it is deterministic in Remotion.
- [I] Skinning bezier control points is not identical to skinning the curve (a bezier is not invariant under a non-affine blend), so paths need enough anchors near joints (add 2 to 4 extra anchors around each elbow/knee/shoulder) for the curve to follow the bend smoothly. Rive's separate handle weights exist for the same reason.
- [I] If the designer's art is raster or heavily textured (shading, line texture), use a triangle mesh over the image instead. Canvas 2D seam artifacts come from anti-aliased clip edges of adjacent triangles leaving hairline gaps; the usual mitigations are expanding each triangle by about half a pixel before clipping, rendering at 2x and downscaling, or drawing onto an opaque backing of the part's flat colour. These mitigations are general practice, not from a source read here. Cost is one `drawImage` of the full texture per triangle per frame, acceptable for a few hundred triangles in offline rendering.
- [I] Morphing libraries (flubber and, by reputation, d3-interpolate-path, polymorph, KUTE.js SVG morph) interpolate between two complete path shapes point by point. They suit shape-to-shape transitions (mouth shapes, hand pose swaps, blink) but not limb articulation: straight-line interpolation of points through a rotation shrinks the shape mid-way, point correspondence is guessed, and flubber flattens curves to polylines. Use them, if at all, for drawing substitution blends, not for bending.
- [I] ARAP is the right tool only when no skeleton is wanted (pin a few points on a triangulated silhouette). It needs a sparse linear solver and a triangulation step; for a humanoid with a clear bone chain, weighted skinning is simpler to author as code and easier to control.

### Gaps
- d3-interpolate-path, polymorph and KUTE.js were not opened; their limits above are not verified.
- No published benchmark or write-up of Canvas 2D triangle-seam mitigation was read; the mitigations are unverified practice.
- No existing open-source JS library that performs bone-weighted skinning of SVG path control points was searched for or found in this session; the recommended method assumes we implement the roughly 200 lines ourselves.
- Nothing here was prototyped or rendered in the container; the recommendation is untested.
