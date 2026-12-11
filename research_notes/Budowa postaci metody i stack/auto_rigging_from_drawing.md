# Auto-rigging a single finished 2D character illustration into an animatable puppet

Research date: 2026-12-11. Legend used in every bullet: **[V]** = verified on the cited page during this session (page fetched and read); **[S]** = taken from a search-result snippet of the cited page (page itself not opened); anything not sourced is confined to "Inferences" or "Gaps".

Fetch refusals noted (not bypassed): `helpx.adobe.com` (Character Animator "Prepare artwork", Mixamo FAQ) returned HTTP 403; `docs.toonboom.com/help/harmony-22/advanced/getting-started/character-building.html` returned 404; the GitHub REST API was not available in this session, so repository licences were read from repo web pages or search snippets only.

---

## 1. Meta "Animated Drawings": pipeline, configs, CPU feasibility, licence, outputs, manual annotations, limits

### Takeaway
Animated Drawings is MIT-licensed, runs its animation stage without any ML model if you hand it `texture.png` + `mask.png` + `char_cfg.yaml` (a plain joint list), and renders headless via OSMesa to `.mp4` or transparent `.gif` only. The repo was archived on 2025-09-03, it treats the character as one single-layer mesh with no face animation, so it is a quick "whole-body wobble" tool rather than a production puppet rig.

### Cited Findings
- **[V]** The repository is archived and read-only since Sep 3, 2025; the owner states it can no longer be maintained. — [facebookresearch/AnimatedDrawings](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Licence: code, model weights and the Amateur Drawings dataset are MIT; the ChildlikeSHAPES dataset is CC-BY 4.0; the `.mar` weight files were built with OpenMMDet / OpenMMPose (Apache 2.0). — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Install: Python 3.8.13 in conda, `pip install -e .`; tested on macOS Ventura 13.2.1 and Ubuntu 18.04. The README states no GPU requirement. — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** The ML part (detection, segmentation, pose) is a separate TorchServe service in Docker (`torchserve/`, health check `http://localhost:8080/ping`); the README warns Docker may need about 16 GB RAM. It is only needed for `image_to_animation.py`. — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Stages as described by the README: the drawing is "detected, segmented, and rigged", then animated with BVH motion data. `image_to_animation.py drawings/garlic.png garlic_out` writes `mask.png` (segmentation mask), `texture.png` (character texture), `char_cfg.yaml` (joint annotations) and `video.gif`. — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Manual correction path: edit `mask.png` in any image editor; run `python fix_annotations.py garlic_out/` and drag joints in a browser UI at `http://127.0.0.1:5050`; then re-render with `python annotations_to_animation.py garlic_out` (no model call). — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Character config format (`char_cfg.yaml`): `height`, `width` (pixels of `texture.png`/`mask.png`, which must sit in the same directory) and `skeleton`: a list of joints each with `loc` (2 ints, image-space pixels, origin top-left), `name`, `parent` (the `root` joint has parent `null`). — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** Four config kinds: MVC (top-level; override only what you need, do not edit `mvc_base_cfg.yaml`), character, motion, retarget. Scene config holds `ANIMATED_CHARACTERS`, a list of `{character_cfg, motion_cfg, retarget_cfg}` (multiple characters allowed), plus `ADD_FLOOR`, `ADD_AD_RETARGET_BVH`. — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** View config: `CLEAR_COLOR` (RGBA), `WINDOW_DIMENSIONS`, `DRAW_AD_RIG / DRAW_AD_TXTR / DRAW_AD_COLOR / DRAW_AD_MESH_LINES`, `CAMERA_POS`, `CAMERA_FWD`, `BACKGROUND_IMAGE`, and `USE_MESA`: when true, "uses osmesa to render straight to a file without a window", required for headless rendering and incompatible with interactive mode. — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** Controller config: `MODE` = `interactive` or `video_render`; `OUTPUT_VIDEO_PATH`: "Currently, only `.gif` and `.mp4` video formats are supported"; `OUTPUT_VIDEO_CODEC` for mp4 only; "Transparency is only available for `.gif` videos." No PNG-sequence output is documented. — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** Motion config: `filepath` (BVH, single skeleton only), `start_frame_idx`, `end_frame_idx`, `frame_time` override, `groundplane_joint`, `forward_perp_joint_vectors`, `scale`, `up` (`+y` or `+z`). — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** Retarget config: `bvh_projection_bodypart_groups` (each group of BVH joints is projected to a 2D plane by `frontal`, `sagittal` or `pca`, where PCA chooses between the two automatically); `char_bodypart_groups` (`char_joints` rendered in one pass, `bvh_depth_drivers` whose average depth decides render order); `char_bvh_root_offset`; `char_joint_bvh_joints_mapping` (each character joint maps to a pair of BVH joints; each frame the bone is rotated to match the 2D direction between them); `char_runtime_checks` (only the `above` test exists). — [examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** Any BVH can be used if its skeleton is compatible or you write new motion + retarget configs; the author's own banner clip was made by filming a video, exporting BVH with Rokoko and using the Mixamo skeleton preset. — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Stated scope: built for human-like figures with two arms and two legs; other skeletons need manual configuration (a quadruped example exists). — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** Paper abstract: the Amateur Drawings Dataset has over 178,000 drawings with user-accepted bounding boxes, masks and joint locations; the retargeting technique is named "twisted perspective" and was rated appealing in a perceptual study. — [Smith et al., arXiv 2303.12741](https://arxiv.org/abs/2303.12741)

### Inferences
- "No ML model needed" is confirmed by design: `annotations_to_animation.py` consumes only the three annotation files, so an agent can write `char_cfg.yaml` by hand (or from its own joint guesses) and produce `mask.png` directly from the PNG alpha channel. For a clean transparent PNG this removes Docker/TorchServe entirely.
- CPU feasibility: rendering uses OpenGL through OSMesa (software rasteriser), so a CPU-only container is workable; no GPU statement exists in the docs. Speed was not measured here.
- The per-bodypart `frontal/sagittal/pca` projection is the documented mechanism behind "twisted perspective": limbs and torso may each be projected from a different view. On a three-quarter-view cartoon this tends to produce a flat, paper-doll look, because the texture is a single front-facing sheet.
- Single-layer limitation follows from the data model: one `texture.png` + one `mask.png`, with body-part groups only re-ordering triangles of the same mesh. There is no hidden-area inpainting, so an arm drawn across the torso cannot be lifted away without a hole; no face, mouth, or blink parameters exist anywhere in the config schema.
- Integration with Remotion: output is a finished video file, not per-frame data. Options are (a) render transparent GIF and decode frames (GIF transparency is 1-bit, so dark outlines get jagged edges), (b) render mp4 on a chroma `CLEAR_COLOR` and key it, or (c) patch the Python renderer to dump RGBA frames. None is documented upstream.
- Because the repo is archived on Python 3.8, expect dependency rot; pin an old environment or treat the code as a reference implementation of ARAP + BVH retargeting.

### Gaps
- The mesh/ARAP implementation details and joint names of the default 17-joint skeleton were not read from source (README does not document them); the term ARAP for the deformation step comes from the task brief and the paper, not from a page fetched here.
- No measured CPU render time per frame; no confirmation that the archived code still installs on a 2026 Linux image.
- The paper's own limitations section was not read (only the abstract was fetched).

---

## 2. Other systems: commercial puppet tools, layer-decomposition models, research rigging, generative video

### Takeaway
The only 2026 system that solves the hard part (separating one flat illustration into fully inpainted, depth-ordered layers) with open code is **See-through** (Apache-2.0 code, SIGGRAPH 2026), but it is anime-trained and needs an 8-16 GB GPU. Commercial puppet tools (Spine, Character Animator, Cartoon Animator, Live2D) all assume a layered PSD as input and do not separate a flat image for you; research systems such as DrawingSpinUp are GPU-bound and train a model per character.

### Cited Findings

**See-through (layer decomposition)**
- **[V]** See-through takes one anime illustration and decomposes it into up to 23 semantic layers, "fully inpainted", with inferred drawing order, exported as a layered `.psd` plus depth maps and segmentation masks. Code licence: Apache-2.0. The README does not state a licence for the model weights. — [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through)
- **[V]** Hardware: about 12-16 GB VRAM at 1280 px by default; group offload about 10 GB (roughly 1.5x slower); NF4-quantised or block-swap pipelines about 8 GB. CPU-only inference is not mentioned. The Hugging Face demo takes roughly 2-3 minutes per extraction at 1280 px. — [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through)
- **[V]** Components: "LayerDiff 3D" (SDXL-based transparent layer generation), an anime-fine-tuned Marigold depth model, and a SAM-based body-parsing model (19-part demo). Training data preparation is Live2D-based. — [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through)
- **[V]** The authors state it is not yet image-to-Live2D: rigging, deformation meshes, physics and motion curves are out of scope; layer splits favour semantic correctness and artists may want different splits for motion. — [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through)
- **[S]** The paper was submitted to arXiv on 3 Feb 2026 (2602.03749); a fork describes it as conditionally accepted to ACM SIGGRAPH 2026; a ComfyUI wrapper and a Docker image with PSD export exist. — [arXiv 2602.03749](https://arxiv.org/abs/2602.03749); [ComfyUI-See-through](https://github.com/jtydhr88/ComfyUI-See-through)

**rig-parts / rig-c (See-through layers to a compiled rig, no Spine runtime)**
- **[V]** `firejune/spine-parts` (rig-parts, MIT) turns one painting into rig-ready parts: See-through is run twice (full figure and a square head crop, because eyes are too small in the full-figure run); `assemble` merges the runs into cropped part PNGs and reports uncovered holes; `propose` drafts bones, meshes, regions and motion for human correction against an overlay; `build` compiles, gates, packs, renders and checks. — [firejune/spine-parts](https://github.com/firejune/spine-parts)
- **[V]** Input requirement: one front-view anime-style character with arms clear of the body, hands open, legs apart, plain light background. Output: `skeleton.json`, `skeleton.atlas`, `skeleton.png` described as Spine 4.3 skeleton data plus a `skeleton.model.json` for a browser player; optional idle loop as APNG/GIF. Requires Bun 1.4+; ships no weights. — [firejune/spine-parts](https://github.com/firejune/spine-parts)
- **[V]** Stated limits: occluded pixels are the model's synthesis, not the artist's; the mouth is one layer with no lip-sync or expression axis; head turns use one depth order per layer; unusual poses need a keypoint file; "no success rate is claimed" (ten characters passed). — [firejune/spine-parts](https://github.com/firejune/spine-parts)
- **[V]** `rig-c/play` (MIT) renders the compiled model in a browser without any Esoteric Software code ("links nothing from Esoteric Software"): DOM mode (one `<img>` per rigid slot with a CSS `matrix()` per frame, meshes on small canvases) or single-canvas mode, meshes via WebGL by default since 1.9; API has `player.frame(delta)`, `seek(time, ...)`, and the demo accepts `?time=1.2`. Maturity: 5 stars, 0 forks, empty Releases section. — [rig-c/play](https://github.com/rig-c/play)

**Spine (Esoteric Software)**
- **[V]** Spine's built-in "Import PSD" offers functionality similar to the PhotoshopToSpine script "but is faster and doesn't require Photoshop"; PSDs may come from Affinity, Clip Studio Paint, GIMP, Krita, Paint Tool SAI, Photopea or Procreate. — [Spine: Import PSD](https://esotericsoftware.com/spine-import-psd)
- **[V]** Tag convention (square brackets anywhere in a layer/group name): `[bone]`/`[bone:name]` (new bone at the centre of the first visible layer, nestable), `[slot]`/`[slot:name]`, `[skin]`/`[skin:name]`, `[mesh]`/`[mesh:name]` (mesh or linked mesh), `[merge]` (group collapsed to one image), `[ignore]`, `[folder]`, `[path:name]`, `[scale:n]`, `[rotate:deg]`, `[pad:n]`, `[overlay]` (clipping mask), `[trim]` (`true|ws`, `false|canvas`, `mask`), `[origin]`, group-level `[bones]`/`[slots]`, and negations `[!bone]`, `[!slot]`, `[!name]`, `[!path]`. — [Spine: Import PSD](https://esotericsoftware.com/spine-import-psd)
- **[V]** Origin: first horizontal guide sets y and first vertical guide sets x; without guides the canvas centre is used; an `[origin]` layer can also set it. Draw order follows PSD layer order. — [Spine: Import PSD](https://esotericsoftware.com/spine-import-psd)
- **[S]** Forum notes: `[bone]` needs a name to work in the script; a 0 %-opacity layer is not ignored (hide it or tag `[ignore]`); attachment names must be unique within a skin; a slash in a name changes behaviour. — [Spine forum: PSD export naming](https://ko.esotericsoftware.com/forum/d/17025-psd-export-naming); [Spine forum: layer names](https://ko.esotericsoftware.com/forum/d/18170-photoshop-to-spine-layer-names)
- **[V]** Spine Runtimes licence: integration is allowed for anyone, but "each user of the Products obtains their own Spine Editor license"; a "user" is anyone who uses a product "other than to integrate or evaluate the Spine Runtimes". — [Spine Runtimes License](https://esotericsoftware.com/spine-runtimes-license)

**Adobe Character Animator**
- **[S]** Rigging is automatic when layers of a Photoshop/Illustrator file are structured and named in a specific way: tags are auto-assigned from layer names. In Photoshop `Head` and `Mouth` must be groups. Mouth shape names: `Ah, D, Ee, F, L, M, Oh, R` (audio-driven) plus `Neutral, Smile, Surprised` (camera-driven). Page last updated May 24, 2023. — [Adobe: Prepare artwork](https://helpx.adobe.com/adobe-character-animator/using/prepare-artwork.html)
- **[S]** The `+` prefix marks a layer that warps independently (for example pupils independent of the eyeball); a later localised version says not to type `+` but to set independence in the Puppet panel. The two versions conflict; the live English page refused automated fetch (403). — [Adobe: Prepare artwork (UK)](https://helpx.adobe.com/uk/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html)

**Reallusion Cartoon Animator 5**
- **[S]** A G3 human character PSD consists of three main folders: `RL_Bone_Human`, `RL_Talking_Head`, `RL_Image`; facial bones are in a `HeadBone` sub-folder and bones are positioned by moving points. — [Reallusion manual: PSD structures for G3 characters](https://manual.reallusion.com/Cartoon-Animator/Content/Resources/5.1/07-PSD-Out/PSD-Structure-Character.htm)
- **[S]** Image folders must be named exactly as the bone they bind to; the wiki advises a T-pose for assembly and warns that image separation "do[es] not follow a consistent pattern", so inspect the template; community advice is to use the official template unchanged. — [Reallusion wiki: CTA5 G3 Character Creation](https://wiki.reallusion.com/Content_Dev:CTA5_G3_Character_Creation); [Reallusion forum](https://discussions.reallusion.com/t/ask-custom-character-rig-not-working-properly-in-cartoon-animator/12883)

**Live2D Cubism**
- **[S]** On PSD import each layer is automatically converted to an ArtMesh "with a minimal number of vertices", by default with a one-pixel margin; vertex detail is refined by hand. Material separation (cutting the illustration into layers) is a manual preparation step documented separately. — [Live2D manual: Import PSDs](https://docs.live2d.com/en/cubism-editor-manual/psd-import)

**Toon Boom Harmony**
- **[S]** Cut-out joints are covered either by a manually drawn "patch" layer (for example an elbow patch parented to the arm and placed in front of the forearm) or by the Auto Patch node, for which "you can draw your two pieces with their complete lines overlapping each other in semi-circles". — [Toon Boom: Patch Articulation](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/patch-articulation.html); [Toon Boom: Fixing the Articulations](https://docs.toonboom.com/help/harmony-11/workflow-network/Content/_CORE/_Workflow/020_Character_Building/028_H2_Fixing_the_Articulations.html)

**Monster Mash**
- **[S]** Monster Mash (Google, SIGGRAPH Asia 2020; Dvoroznak, Sykora, Curtis, Curless, Sorkine-Hornung, Salesin) lets a user draw region outlines that are stitched and inflated to 3D and animated with a layered ARAP variant (ARAP-L). The repo holds the web demo source (emscripten build; simplified desktop build with clang/gcc). A SourceForge mirror lists Apache-2.0. — [Google Research blog](https://research.google/blog/monster-mash-a-sketch-based-tool-for-casual-3d-modeling-and-animation/); [google/monster-mash](https://github.com/google/monster-mash); [SourceForge mirror](https://sourceforge.net/mirror/monster-mash/)

**Research systems**
- **[V]** DrawingSpinUp (SIGGRAPH Asia 2024): removes the contour with an FFC-ResNet (LaMa), generates multi-view images and a textured 3D character, rigs via Mixamo (or Rokoko's Blender add-on offline), then trains a per-character two-stage network to restore stylised contours. Needs CUDA 11.8, Blender 3.6.14, tiny-cuda-nn; run on an RTX 4090, "a single RTX 2080 Ti GPU is also OK". Output is rendered frames combined into GIF. — [LordLiang/DrawingSpinUp](https://github.com/LordLiang/DrawingSpinUp)
- **[S]** The DrawingSpinUp project website is CC BY-NC-SA 4.0 (applies to the site; the code licence was not visible). — [DrawingSpinUp project page](https://lordliang.github.io/DrawingSpinUp/)
- **[S]** AniDoc (CVPR 2025) official repo is listed as Apache-2.0; CharacterGen (SIGGRAPH 2024) repo is listed as Apache-2.0. — [AniDoc](https://github.com/yihao-meng/AniDoc); [CharacterGen](https://github.com/zjp-shadow/CharacterGen)

**Generative video / hosted tools**
- **[S]** Viggle: the terms of use permit commercial use of API outputs; a third-party reading says free accounts are non-commercial only and free-plan uploads may be used for training; Viggle's own FAQ claims all generated content is cleared for commercial use. Sources disagree. — [Viggle Terms of Use](https://viggle.ai/terms-of-use); [Flowith blog on Viggle 2.5](https://flowith.io/blog/viggle-2-5-faq-motion-transfer-custom-characters-commercial-rights/)
- **[S]** Hosted "AI Spine" services exist (Scenario "2D Animation Rigging Sheet", Layer.ai "create spine components", godmodeai "AI Spine Animation"); these are vendor marketing pages, not independent tests. — [Scenario](https://www.scenario.com/apps/2d-animation-rigging-sheet); [Layer.ai](https://layer.ai/tools/layer--create-spine-components); [godmodeai](https://www.godmodeai.co/ai-spine-animation)

### Inferences
- Comparison for this project (CPU-only, code-rendered, must keep exact artwork):

| System | Needs | Output | Render from code | Fit |
|---|---|---|---|---|
| Animated Drawings | CPU ok; no model if annotations supplied; MIT; archived | mp4 / transparent gif | Python CLI, then import video | Fast test only; single layer, no face |
| See-through | 8-16 GB GPU; Apache-2.0 code; weights licence unstated | 23-layer inpainted PSD | Layers feed any rig | Best separation, but anime-trained and off-box (HF demo / rented GPU) |
| rig-parts + rig-play | See-through layers; Bun; MIT | Spine-4.3-shaped JSON + own model JSON | Browser player with seek-by-time | Closest to a code-only pipeline; very young (5 stars) |
| Spine | Paid editor licence per user; PSD with tags | JSON/binary + atlas | spine-ts in Chromium | Mature runtime; licence and human editor step |
| Character Animator | Adobe subscription; named PSD | Video / PNG sequence from desktop app | Not headless | Human-operated only |
| Cartoon Animator 5 | Paid desktop app; template PSD | Video / image sequence | Not headless | Human-operated only |
| Live2D | Layered PSD, manual meshing | moc3 runtime model | Web SDK (licence not checked) | Strong head-turn/face; heavy manual work |
| DrawingSpinUp | GPU, Blender, per-character training | GIF frames | Offline batch | Not feasible on CPU |

- None of the commercial puppet tools accepts a flat PNG and returns a rig; every one starts from a layered file. The separation + hidden-area fill is therefore the real bottleneck, and it must be solved either by the image generator (parts sheet), by See-through-class models (GPU), or by a human.
- See-through's training domain (Live2D anime) means results on a flat-colour Western cartoon boy with thick outline are unverified; expect the semantic layer vocabulary (hair front/back, irises, etc.) to fit only partly.
- For Remotion the practical rendering targets are: (1) plain rigid cut-out in React/SVG/CSS transforms with `<img>` parts (no licence, deterministic by frame); (2) a WebGL mesh runtime driven by `frame / fps` (rig-play `seek`, or spine-ts with an explicit time). Rigid cut-out with overlapping joint caps is the same technique Toon Boom documents and needs no mesh at all.
- Spine's runtime licence wording means a pipeline that ships videos made with Spine runtimes needs a Spine Editor licence for the user; only integration/evaluation is exempt.

### Gaps
- Adobe Character Animator "Puppet Maker" and Adobe Express "Animate from audio / Animate characters": no page could be fetched (403) and no snippet described them; nothing reliable recorded here about their current feature set or export options.
- Licences not confirmed: Toon3D, Puppet-Master (no results), DrawingSpinUp code, Monster Mash (only via mirror), See-through model weights, Live2D Cubism SDK for Web terms and revenue threshold.
- Wan-Animate, Animate Anyone 2, MimicMotion and similar pose-driven video models were not researched in this session; no licence or capability claims are made.
- Whether the PhotoshopToSpine script still outputs JSON + PNGs was not stated on the Import PSD page.
- No independent evaluation of See-through or rig-parts on non-anime flat cartoon art was found.

---

## 3. Part segmentation and inpainting; how professionals prepare a cut-out-ready character

### Takeaway
SAM 2/2.1 is Apache-2.0 including checkpoints, but segmentation alone does not give a puppet: the hidden areas must be drawn. Professional practice (Toon Boom, Spine, Character Animator, Reallusion) is to draw every part complete on its own layer, extend it under its neighbour, and close joints with rounded overlaps or patches; that structure should be requested from the designer or generator instead of being reverse-engineered from a flat image.

### Cited Findings
- **[V]** SAM 2 checkpoints, demo code and training code are Apache 2.0. SAM 2.1 checkpoints (released 2024-09-30) come in tiny 38.9 M, small 46 M, base+ 80.8 M, large 224.4 M parameters. Requirements: Python 3.10+, torch 2.5.1+, torchvision 0.20.1+. The README gives no CPU statement; examples use CUDA autocast and speeds are quoted on an A100. — [facebookresearch/sam2](https://github.com/facebookresearch/sam2)
- **[V]** See-through's own stack shows what a full separation needs beyond segmentation: body parsing (SAM-based), depth ordering (Marigold) and generative fill of occluded regions (LayerDiff 3D), with LaMa and Grounding DINO acknowledged. — [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through)
- **[S]** Toon Boom joint practice: overlapping semicircular ends on both pieces (Auto Patch) or a dedicated patch layer per articulation; a Toon Boom trainer advises avoiding patterns or designs running through an elbow or knee, since a sleeve ending near the elbow makes it unclear which piece it moves with. — [Toon Boom: Patch Articulation](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/patch-articulation.html); [Toon Boom: Deconstructing the Punk rig](https://www.toonboom.com/?p=11879)
- **[V]** Guidance for AI/artist parts sheets: "Ask for overlap at the joints. Extra material at the shoulder, elbow, and hip helps parts rotate without gaps"; start from a clean T-pose or A-pose on a plain background because "crossed limbs hide the areas you need"; name every part including independently moving accessories. Example part lists: body rig = head, torso, upper arm, lower arm, hand, upper leg, lower leg, foot; face rig = face base, eyes, eyebrows, mouth, hair front, hair back, ears. — [GenieLabs: character rig breakdown](https://www.genielabs.tech/learn/prompts/character-rig-breakdown)
- **[S]** Character Animator's mouth set is 11 shapes (`Neutral, Smile, Surprised` + `Ah, D, Ee, F, L, M, Oh, R`), organised as a `Mouth` group inside a `Head` group. — [Adobe: Prepare artwork](https://helpx.adobe.com/adobe-character-animator/using/prepare-artwork.html)
- **[S]** Cartoon Animator separates body bones (`RL_Bone_Human`), a talking head (`RL_Talking_Head`) and sprite images (`RL_Image`), with facial features in their own layer groups. — [Reallusion manual: PSD 2.0 structure](https://manual.reallusion.com/Cartoon-Animator/Content/Resources/5.1/07-PSD-Out/PSD-2.0-Structure-Character.htm)
- **[V]** rig-parts requires the source painting to have arms clear of the body, hands open and legs apart; this is a precondition for clean separation even with a generative decomposer. — [firejune/spine-parts](https://github.com/firejune/spine-parts)

### Inferences
- Recommended layer list for a three-quarter cartoon humanoid, synthesised from the Spine, Adobe, Reallusion, Toon Boom and GenieLabs conventions above (back to front): far arm (upper, lower, hand), far leg (upper, lower, foot), hair back, torso/pelvis (optionally split chest/hips), neck, near leg (upper, lower, foot), head base (no features), ears, eyes (white, pupil, upper lid as separate pieces), eyebrows, nose, mouth, hair front, near arm (upper, lower, hand). Each limb segment ends in a full round cap centred on the joint pivot; the neck extends well into head and torso; torso is drawn complete under the arms.
- Recommended extra drawings: mouth set matching the Adobe viseme list (11 shapes covers lip-sync from phoneme timings); blink set (open, half, closed) or separate lids; a hand set (relaxed, fist, point, open palm, grip), since hands are swapped, not deformed, in cut-out; head angles (front, three-quarter, profile) if a head turn is required, because a head turn in cut-out is a drawing swap or a layered parallax (Live2D style), not a bone rotation.
- For a flat-colour, dark-outline design, hidden-area filling is far easier than for painted art: fills are solid colours bounded by outlines, so classical operations (extend the fill colour, redraw the outline arc as a round cap) can be done deterministically in Python (OpenCV/Pillow) without a diffusion model. This is an inference from the art style, not a documented method.
- SAM on CPU: nothing in the README forbids it and the tiny model is small (38.9 M parameters), so single-image prompts on CPU are plausible, but for an RGBA cartoon with flat colours, colour/outline-based region splitting plus manual joint lines may be more reliable than SAM. Unverified.

### Gaps
- No current Toon Boom page with a canonical layer list was fetched (the Harmony 22 URL returned 404; older-version snippets only).
- No documented CPU timings for SAM 2.1 were found on the official page.
- SAM 3 status and licence were not checked.
- No source was found that prescribes an exact overlap size (pixels or percent) for joint caps.

---

## 4. Prompting an image model for a rig-ready parts sheet

### Takeaway
There is documented practice (prompt guides and an open-source Gemini-based skill) for generating an exploded parts sheet on a flat white background and cutting it by connected components, but the same sources list the failures: parts that do not line up on reassembly, missing hidden areas, proportion drift, and parts left attached. No source was found documenting reliable consistency across mouth or hand sets.

### Cited Findings
- **[V]** Documented prompt pattern: "Break down the attached character into separate parts for rigging ... each separated from each other with spacing, in one single image", with the part list in brackets and the instruction to keep style and proportions consistent with the original. The guide advises testing several models because "some fill hidden areas much better than others". — [GenieLabs: character rig breakdown](https://www.genielabs.tech/learn/prompts/character-rig-breakdown)
- **[V]** Listed pitfalls: parts may not line up when reassembled; hidden areas (under the arm, behind the hair) can come out missing; proportions can drift from the original; the prompt returns one sheet so layer separation is an extra step. The sheet "is only the art input"; rigging still happens in the animation tool. — [GenieLabs: character rig breakdown](https://www.genielabs.tech/learn/prompts/character-rig-breakdown)
- **[V]** Open-source implementation: `split_character.py` sends the reference image to Gemini (`gemini-3.1-flash-image-preview`) asking for isolated parts on a flat layout with the same art style, face and palette on a "Clean solid white background"; the negative prompt excludes 3D/realistic styles, overlapping or connected limbs, dynamic poses, scenery and text. — [GenielabsOpenSource/spine-animation-ai SKILL.md](https://github.com/GenielabsOpenSource/spine-animation-ai/blob/main/SKILL.md)
- **[V]** Cut-out step in that skill: grayscale threshold (default 240) for background, `connectedComponentsWithStats` with 8-connectivity, drop components under 500 px area, crop with 12 px padding, set outside pixels transparent. — [spine-animation-ai SKILL.md](https://github.com/GenielabsOpenSource/spine-animation-ai/blob/main/SKILL.md)
- **[V]** Re-registration step: each generated part is matched back to the original reference with SIFT + FLANN + Lowe ratio + RANSAC and a similarity transform (`estimateAffinePartial2D`) giving position, scale and rotation; failures fall back to multi-scale template matching; z-order comes from pairwise occlusion voting and a topological sort. Output is a Spine 4.2 JSON built by `build_spine_json.py` with generated idle/walk keyframes. — [spine-animation-ai SKILL.md](https://github.com/GenielabsOpenSource/spine-animation-ai/blob/main/SKILL.md)
- **[V]** The alternative philosophy, stated by rig-parts: it "generates no images"; parts are decomposed layers of the original painting, so the visible pixels remain the artist's and only occluded pixels are synthesised. — [firejune/spine-parts](https://github.com/firejune/spine-parts)

### Inferences
- The two approaches trade off differently for "keep the designer's exact artwork": a regenerated parts sheet redraws every pixel (risk: face and proportions drift, which is the failure already seen with hand-written SVG), whereas decomposition keeps visible pixels and invents only hidden ones. For fidelity, decomposition of the approved image, or cutting the approved image and generating only the missing caps, is the safer order.
- A hybrid that follows from the cited mechanics: use the generated sheet only as a donor for hidden regions; register each donor part onto the original with the SIFT/RANSAC similarity transform, then composite original pixels on top wherever they exist. This is a design inference, not a documented workflow.
- White background plus threshold 240 will fail for a character with white shirt, eye whites or teeth; a saturated chroma colour absent from the palette, or direct RGBA output, avoids that. Thick dark outlines help connected-component separation as long as parts do not touch.
- Consistency of mouth and hand sets is best protected by generating them as edits of the approved head/hand crop (same canvas, same registration) instead of new images, and by checking pixel bounding boxes and palette against the reference; no source confirmed a success rate for this.

### Gaps
- No documented, model-specific evidence (Gemini image models, GPT image models, FLUX Kontext) on how often parts sheets keep identity, nor on mouth-set or hand-set consistency; the searches returned vendor guides only.
- Licence of the `spine-animation-ai` repo was not visible in the fetched portion.
- No independent benchmark comparing "regenerate parts" against "decompose original" was found.

---

## 5. Motion sources: BVH libraries, pose estimation, retargeting 3D motion to a 2D puppet

### Takeaway
CMU's mocap FAQ states the data "may be copied, modified, or redistributed without permission"; Mixamo animations are reported royalty-free for commercial projects with a ban on redistributing raw files and on ML training (Adobe's own page refused fetch). Animated Drawings documents a concrete, reusable recipe for 3D-to-2D retargeting: project each body-part group to a frontal or sagittal plane and copy 2D bone directions.

### Cited Findings
- **[V]** CMU Graphics Lab Motion Capture Database FAQ, "How can I use this data?": "The motion capture data may be copied, modified, or redistributed without permission." The FAQ page does not mention commercial use or resale explicitly. — [CMU mocap FAQ](https://mocap.cs.cmu.edu/faqs.php)
- **[S]** Derived packages carry their own terms: a 2024 FBX conversion of the CMU database is published under CC BY-NC 4.0 (non-commercial). — [4TU: FBX conversion of the CMU database](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df)
- **[S]** Mixamo: Adobe's FAQ says characters and animations can be used "royalty free for personal, commercial, and non-profit projects"; forum answers quoting Adobe's terms say redistribution of raw character/animation files and training AI models on Mixamo content are prohibited; assets may be shared within a project team but not distributed to outsiders. — [Adobe Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html); [Adobe community: Mixamo licensing FAQ](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775)
- **[S]** MediaPipe Pose Landmarker outputs 33 3D landmarks in image space and in world space (metres, origin at the hip midpoint); lite, full and heavy model variants exist (224x224 detector, 256x256 landmarker input). The docs page licences its content CC BY 4.0 and code samples Apache 2.0; the model's own licence was not shown. — [Google AI Edge: Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker)
- **[V]** 3D-to-2D retargeting recipe (Animated Drawings): group BVH joints; project each group onto the skeleton's frontal or sagittal plane (or let PCA pick); for each character bone, rotate it each frame to match the 2D direction between a mapped pair of BVH joints; scale root translation by the ratio of BVH limb length to character limb length; order body-part rendering by the average depth of chosen "depth driver" joints. — [AnimatedDrawings examples/config/README.md](https://raw.githubusercontent.com/facebookresearch/AnimatedDrawings/main/examples/config/README.md)
- **[V]** A practical capture route used by the Animated Drawings author: film a person, export BVH with Rokoko, use the Mixamo skeleton preset. — [AnimatedDrawings README](https://github.com/facebookresearch/AnimatedDrawings)
- **[V]** rig-parts accepts an optional joint file "from a pose estimator or written by hand" for figures whose pose cannot be inferred, showing pose estimators are also used on the drawing itself for joint placement. — [firejune/spine-parts](https://github.com/firejune/spine-parts)

### Inferences
- The Animated Drawings retarget maths is small and renderer-independent: BVH parsing plus per-bone 2D angle extraction can be precomputed in Python into a JSON of `{frame: {bone: angle, root: [x, y], zOrder: [...]}}` and consumed by a Remotion component with `useCurrentFrame()`. This gives mocap-driven motion on a multi-layer cut-out puppet without using the Animated Drawings renderer.
- MediaPipe's world landmarks give the same kind of 3D joint data as BVH, so reference video filmed by the team can drive the same angle-extraction step on CPU; smoothing is needed because per-frame estimates jitter.
- For a three-quarter-view character, depth-driven z-order swapping (near arm in front or behind torso) is the main thing a 2D puppet needs from the 3D motion beyond angles; foreshortening is not reproduced by rigid cut-out parts, so motions with limbs pointing at the camera will look wrong and should be avoided or replaced by drawing swaps.
- Mixamo clips used only as a motion source inside rendered video fit the "embedded, not redistributed" condition reported in the snippets; committing raw Mixamo FBX/BVH files to a public repository would not.

### Gaps
- Adobe's Mixamo FAQ page returned 403; exact current wording, export formats and any 2026 changes were not verified on the page.
- CMU's page gives no explicit commercial-use sentence; aggregator sites disagree (some say unrestricted, some say research). The quoted FAQ sentence is the only primary statement recorded.
- MediaPipe model-weight licence and CPU frame rates were not confirmed from a model card.
- No source was found for a ready-made, permissively licensed 2D-puppet motion library (walk, gesture, idle as 2D bone angles).
