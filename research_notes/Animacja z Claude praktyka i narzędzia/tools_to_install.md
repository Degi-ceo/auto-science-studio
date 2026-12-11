# Tools to install for high-quality 2D character animation (CPU-only, headless Linux)

Date of checks: 2026-12-11. Container: 4 CPU cores, 15 GB RAM, no GPU, Python 3.13.18, Node 22.23.5, ffmpeg 6.1.1, Ubuntu 24.04 packages, Remotion 4.0.549.

Evidence labels used on every line:
- **[RUN]** = I ran it in this container (scratch folder `/tmp/claude-0/s/179003710054/scratchpad/toolcheck`). No URL exists for these; the command and result are given.
- **[DOC]** = read on the fetched page.
- **[SNIPPET]** = only a search-result summary was seen; the page itself was not opened. Treat as a lead.

One side effect to know about: my first Remotion test (run from a scratch folder whose `node_modules` was a symlink to the project's `remotion/node_modules`) made Remotion download its own Chrome Headless Shell (243 MB) into `remotion/node_modules/.remotion`. That folder did not exist before. I moved it out to `/tmp/claude-0/s/179003710054/scratchpad/toolcheck/remotion-gl/remotion-chrome`; the project folder is back to its earlier state. Any `npx remotion` call without `--browser-executable` will repeat this download.

GitHub API access to third-party repos (godotengine, rhubarb, synfig, rive) is refused in this session, so release tags, star counts and LICENSE files on GitHub were not read directly.

## 1. 3D route with a toon look: Blender headless, driven by the agent

### Takeaway
Blender works here today with one `pip install bpy` (5.3.1, 428 MB wheel, 912 MB installed): Cycles on CPU needs nothing else, and EEVEE, Workbench and Grease Pencil Line Art work on software Vulkan (Mesa lavapipe) after adding 17.6 MB of Mesa packages. It is a real path to better body animation than SVG skinning, but EEVEE costs about 7.4 s per 1080×1920 frame on 4 cores, and the Blender MCP servers are built for a desktop Blender with a window, so here the agent should write `bpy` scripts instead.

### Cited Findings
- **[RUN]** `pip install bpy` in a venv took 52 s; PyPI metadata: version 5.3.1, uploaded 2026-12-08, licence GPL-3.0, requires Python ==3.13.*, manylinux x86_64 wheel 427.6 MB; installed size 912 MB. — [PyPI bpy](https://pypi.org/project/bpy/)
- **[RUN]** `import bpy` failed at first with `ImportError: libtbb.so.12`. The library is inside the wheel; setting `LD_LIBRARY_PATH=<venv>/lib/python3.13/site-packages/bpy/lib` fixed it.
- **[RUN]** Cycles, CPU, 540×960, 16 samples, transparent film, RGBA PNG, Freestyle outlines on, Toon BSDF: 1.8 s per frame. Output had a correct alpha channel and black outlines. No GPU library was needed.
- **[RUN]** Without extra libraries, Workbench and EEVEE abort: `gpu.vulkan WARNING Unable to initialize a Vulkan 1.1 instance` then `Couldn't open libEGL.so.1`. In `bpy` 5.3.1 the engine list is `['BLENDER_EEVEE']` plus Workbench and Cycles; all GPU engines need Vulkan or EGL.
- **[RUN]** Chromium's bundled SwiftShader Vulkan driver is not enough for Blender: `Device [SwiftShader Device (Subzero)] does not meet minimum requirements. Missing features are [VK_KHR_buffer_device_address, geometry shaders, dual source blending]`.
- **[RUN]** Mesa lavapipe is enough. `apt-get download libegl1 libegl-mesa0 mesa-vulkan-drivers` (17.6 MB total, version 25.2.8-0ubuntu0.24.04.5), unpacked with `dpkg -x` into the scratch folder (nothing installed system-wide), then `VK_ICD_FILENAMES=<dir>/usr/share/vulkan/icd.d/lvp_icd.json` and `LD_LIBRARY_PATH` pointing at it. Results, simple scene (one mesh, cel shader built from Diffuse → Shader to RGB → constant colour ramp, plus a Grease Pencil `LINEART_SCENE` object): Workbench 540×960 = 0.55–0.6 s per frame (first frame 7.2 s for shader compile); EEVEE 540×960, 8 samples = 3.8–4.1 s per frame (first 15.8 s); EEVEE 1080×1920 = 7.4 s per frame (first 9.5 s). PNGs are RGBA with alpha 0–255; the cel bands and Line Art strokes are visible.
- **[DOC]** Blender's command-line `--gpu-backend` accepts `vulkan`, `metal`, `opengl`. — [Blender 5.0 manual, command line arguments](https://docs.blender.org/manual/it/5.0/advanced/command_line/arguments.html) **[SNIPPET]**
- **[SNIPPET]** Blender 5.3 release notes: "Vulkan backend is now default on Windows (not ARM) and Linux." — [Blender 5.3 EEVEE & Viewport notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)
- **[SNIPPET]** Limits of the `bpy` module: only one .blend can be edited at a time; `importlib.reload(bpy)` raises; command-line-only options such as `--threads` have no Python equivalent; starts from factory settings; several instances can run as separate processes. — [Blender as a Python Module, API 5.3](https://docs.blender.org/api/5.3/info_advanced_blender_as_bpy.html)
- **[SNIPPET]** Old tracker reports say Grease Pencil objects made command-line renders fail when no display was available (2.82–2.90). — [Blender issue #75952](https://projects.blender.org/blender/blender/issues/75952). My run above shows this no longer applies once lavapipe is present.
- **[SNIPPET]** A render-farm vendor page says headless EEVEE on Linux has worked since Blender 3.4 through an EGL backend, and that a log line with "Mesa" or "llvmpipe" means software rendering. Marketing page; consistent with my run. — [iRender guide](https://irendering.net/eevee-next-headless-dilemma-cloud-render-farm-guide/)
- **[SNIPPET]** The main Blender MCP (Siddharth Ahuja) has been renamed: new installs use `mcp-for-blender`; the old PyPI name `blender-mcp` carries the same code. It is a third-party project, MIT licence. It connects the MCP client to a running Blender through a socket add-on; tools include `get_scene_info`, `execute_blender_code`, viewport screenshots, Sketchfab search and download, Hyper3D Rodin and Hunyuan3D model generation. — [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp); [PyPI blender-mcp](https://pypi.org/project/blender-mcp)
- **[SNIPPET]** A fork, `naab007/blender_mcp`, claims 92 tools in 26 categories against about 20 in the original. Star counts for the original differ between aggregators (about 13,700 to about 34,400). — [naab007/blender_mcp](https://github.com/naab007/blender_mcp)
- **[RUN]** `apt` offers Blender 4.0.2 (120 MB download, 4 packages). It is two major versions behind the pip wheel.

### Inferences
- Cost estimate from my timings: a 45 s Short at 30 fps is 1,350 frames. EEVEE at 1080×1920 ≈ 7.4 s × 1,350 ≈ 2 h 46 min single process on this machine; animating on twos (15 unique fps) halves it; rendering the character at 540×960 and upscaling 2× in Remotion gives about 3.9 s per frame. Cycles with a Toon BSDF and Freestyle at 16 samples may be competitive with EEVEE on CPU (1.8 s at 540×960), and it needs no Vulkan libraries at all. These are simple-scene numbers; a real rig with many Line Art sources will be slower.
- "Agent drives Blender" is realistic here only as "agent writes a `bpy` script and runs it", not through Blender MCP. The MCP needs a Blender process with the add-on listening on a socket and is designed around viewport screenshots; in a container without a display that adds a moving part and no capability beyond `execute_blender_code`.
- What 3D buys over SVG skinning: correct turning of head and body, real foreshortening, IK, reuse of BVH/Mixamo motion, automatic consistent outlines. What it costs: the approved PNG illustration cannot be used directly; someone must model and rig a 3D character that matches it, and the result will look like cel-shaded 3D, not like the illustration. For a channel whose look is an approved 2D drawing this is a style change, not an upgrade of the current pipeline.
- A cheaper middle route: keep the 2D art, use Blender only as a "2.5D" rig (textured planes with armature and mesh deform, or Grease Pencil), render RGBA PNG sequences, composite in Remotion with `<Img>` per frame or a ProRes 4444 / WebM-alpha video.

### Gaps
- Rigify generation, BVH and Mixamo FBX import, and Grease Pencil frame-by-frame authoring through Python were not run. They are standard `bpy` operators (`bpy.ops.import_anim.bvh`, `bpy.ops.pose.rigify_generate`), but I did not fetch the docs pages or test them in 5.3.1.
- Whether Blender's licence (GPL) restricts commercial use of renders: no fetched source. The common understanding is that renders are not covered by GPL; confirm on blender.org's licence page.
- Mixamo's terms for use of its motions in YouTube videos were not checked.
- Blender MCP details come from search summaries; the README was not opened.

## 2. 2D rig and animation engines that an agent can script without a GUI

### Takeaway
Two engines are verified or documented as fully text-authorable and headless: Godot 4.7 (verified: skinned `Polygon2D` on a `Skeleton2D`, RGBA PNG sequence through Movie Maker on software OpenGL, 30 frames in 1.6 s) and the new Rive CLI with Rive Markup Language (documented: Linux x86_64, builds `.riv` and renders a frame without a window, no account for local builds). Lottie tools install trivially but Lottie has no mesh deformation, so it cannot replace the arm skinning; Synfig is the only free tool with a documented raster skeleton-deformation layer and a CLI, but its format has no schema.

### Cited Findings

Godot
- **[RUN]** Godot 4.7-stable Linux x86_64, single 75.7 MB zip from `https://downloads.godotengine.org/?version=4.7&flavor=stable&slug=linux.x86_64.zip&platform=linux.64`; no install step. Version string `4.7.stable.official.5b4e0cb0f`.
- **[RUN]** Project written entirely as text (a `project.godot`, a 4-line `main.tscn`, a GDScript that builds `Skeleton2D` → two `Bone2D`, a 22-point `Polygon2D` with per-vertex weights via `add_bone`, and rotates bones per frame). Command: `xvfb-run -a env LIBGL_ALWAYS_SOFTWARE=1 godot --path proj --write-movie out/f.png --fixed-fps 30 --quit-after 30 --resolution 540x960 --rendering-driver opengl3`. Result: 30 PNG files, 540×960, mode RGBA, alpha 0–255, frames differ (the limb bends), "recorded in 00:00:01 (100% of real-time speed)". Renderer line: `OpenGL API 4.5 (Core Profile) Mesa 25.2.8 - Compatibility - Using Device: Mesa - llvmpipe`. This used only packages already in the container (Xvfb and Mesa llvmpipe are present).
- **[RUN]** Same project with `--rendering-driver vulkan` and the unpacked lavapipe: `Vulkan 1.4.318 - Forward+ - Using Device #0: Unknown - llvmpipe`, 30 frames in 2 s.
- **[RUN]** `--headless` does not work for Movie Maker: no frames, `ERROR: Parameter "t" is null.` A virtual display (Xvfb) is required.
- **[DOC]** Movie Maker writers: OGV (editor only), AVI with MJPEG, and "PNG image sequence for video and WAV for audio". "Transparency is supported, but the root viewport must have its `transparent_bg` property set to `true`." `--quit-after N` renders N frames then quits; `--fixed-fps` overrides the recording rate; "the window size is clamped by your display's resolution". — [Godot docs: Creating movies](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html)
- **[SNIPPET]** Forum report that in Godot 4 `--headless` uses a "Dummy" rendering server and produces no image. Matches my run. — [Godot Q&A](https://ask.godotengine.org/150510/godot-headless-not-same-godot-window-cant-render-the-backend)

Rive
- **[DOC]** Rive now ships a CLI: "The CLI runs on macOS with Apple Silicon, on Linux x86_64, and on Windows." Install: `curl -fsSL https://releases.rive.app/cli/install.sh | sh`, binary in `~/.rive/bin`, check with `rive doctor`. "You don't need to sign in to create, preview, or build projects locally." "An account is required for `--publish`, which signs the file through Rive's API, and `--rev`, which exports a `.rev`." — [Rive CLI: getting started](https://rive.app/docs/cli/getting-started.md)
- **[DOC]** "Build entire Rive scenes using Rive Markup Language (RML)." The CLI "parses this to compile a local preview, and can build `.riv` assets from it." `rive create myproject` scaffolds `rive.yaml`, `scene.rml`, `AGENTS.md`; saving rebuilds `build/myproject.riv`. — [Rive CLI overview](https://rive.app/docs/cli/overview.md)
- **[DOC]** Headless modes: `--screenshot[=<path>]` "Build, render one frame without a window, write a PNG"; `--advance=<N|Ns|Nms>` steps the scene; `--viewport=<WxH>`; `--data=<path=value>` sets view-model values; `--bench=<frames>`; `--verify`; `--compare=<png>` counts differing pixels; `--probe=<x,y>` prints a pixel colour. `--publish` writes a signed `.riv` "with no watermark when the Workspace ... is on the Cadet plan or higher", otherwise "it adds a watermark". Exit code 9 = "Monthly CLI allowance used up". The reference mentions no frame-sequence or video export. — [Rive CLI command reference](https://rive.app/docs/cli/reference/commands.md)
- **[SNIPPET]** The official Rive MCP server needs the desktop app: "you must have the Rive desktop app open". Its tools manage Luau scripts and WGSL shaders. — [Rive docs: MCP](https://rive.app/docs/editor/ai/mcp)
- **[RUN + SNIPPET]** Third-party `rive-mcp-server` on npm, version 0.13.1, licence field "SEE LICENSE IN LICENSE", description: "Free, editor-less MCP server for Rive: create, edit, inspect, render and live-preview .riv animations from Claude or any MCP client". It serialises the binary format itself. — [socket.dev listing](https://socket.dev/npm/package/rive-mcp-server); [README](https://raw.githubusercontent.com/odu33104/rive-mcp/HEAD/README.md)
- **[RUN]** `@rive-app/canvas` 2.59.0 (MIT) and `@remotion/rive` 4.0.549 exist on npm; not rendered.

Lottie
- **[RUN]** `pip install lottie` → python-lottie 0.7.2, licence AGPL (PyPI metadata), pure Python, last upload 2025-05-01. I built a 60-frame shape animation in 6 lines, exported JSON (869 bytes) and rendered a PNG frame through its Cairo exporter (needs `cairosvg`, installed 2.9.1). The package contains `lottie.utils.ik` (an IK helper) and importers/exporters, but nothing that deforms a raster image by a mesh. — [PyPI lottie](https://pypi.org/project/lottie/)
- **[RUN]** `pip install glaxnimate` (0.6.0.3, GPLv3, 54.9 MB wheel) installs but `import glaxnimate` fails: `ImportError: libQt6Widgets.so.6`. It needs Qt 6 system libraries that are not in the container. — [PyPI glaxnimate](https://pypi.org/project/glaxnimate/)
- **[RUN]** npm: `lottie-web` 5.13.0 (MIT), `@lottiefiles/dotlottie-web` 0.83.2 (MIT), `@remotion/lottie` 4.0.549 all install; `rlottie-python` 1.3.8 (LGPL) has manylinux wheels. Not rendered.

Synfig
- **[RUN]** `apt` candidate `synfig` 1.5.1 (CLI only), 58 MB download with dependencies. Not installed (system-wide install was out of bounds).
- **[SNIPPET]** "Synfig stores its animations in its own XML file format ... `.sif` (uncompressed), `.sifz` (compressed) or `.sfg` (zip container)". The wiki says the source of truth for the format is `loadcanvas.cpp` and there are no plans to freeze it; a forum thread asking for a formal schema got none. — [Synfig wiki: Sif Format](https://wiki.synfig.org/Sif_Format); [forum thread](https://forums.synfig.org/t/synfig-sif-file-format-specification/2600)
- **[SNIPPET]** The Skeleton Deformation layer is a raster deformation "like other raster layers such as Blur or Warp"; bones have Origin, Angle, Bone Width, Z Depth. A sample rigged `.sif` is linked from the docs. — [Synfig docs: Skeleton Deformation Layer](https://synfig.readthedocs.io/en/latest/layers/skeleton_deformation.html); [Skeleton Layer](https://synfig.readthedocs.io/en/stable/layers/skeleton.html)
- **[SNIPPET]** The `synfig` CLI is a separate program from Synfig Studio and renders numbered image sequences (PNG, BMP, PPM, OpenEXR); a per-frame form is `synfig -t png -o out.png --begin-time Nf --end-time Nf file.sif` (forum post from 2009). — [Synfig CLI syntax](https://wiki.synfig.org/Synfig_CLI_syntax); [Synfig Studio vs Synfig](https://wiki.synfig.org/Doc:Synfig_Studio_vs_Synfig)
- **[SNIPPET]** A 2017 forum post: "the skeleton layer produces awful render for Cairo". Old; unverified against 1.5. — [Synfig forum](https://forums.synfig.org/t/development-snapshots-for-0-64-1-bones-branch-included/2487/44)

Others (availability only)
- **[RUN]** `apt` candidates and download sizes: Inkscape 1.2.2 (28 MB), Krita 5.2.2 (142 MB), Pencil2D 0.6.6 (12 MB), Godot 3.5.2 as `godot3` (34 MB). None installed.

### Inferences
- Ranking for "agent writes text, gets frames":
  1. Stay in Remotion and add a WebGL or CanvasKit mesh (question 3). No new renderer, no compositing step, and it deforms the approved raster art directly.
  2. Godot 4.7: proven here, fast, has real 2D bones, per-vertex weights, IK modifiers (`SkeletonModification2D`), `AnimationPlayer`, and RGBA PNG output. Cost: a second runtime, GDScript, and frame-accurate sync with Remotion has to be done through fixed fps and frame counts.
  3. Rive CLI: the most promising "designed for agents" option (it scaffolds an `AGENTS.md`), but it is new, has a monthly allowance and plan-based watermark on published files, and outputs one frame per invocation. For video, either loop `--advance=N --screenshot` per frame or load the built `.riv` in `@remotion/rive`. Needs a test before any commitment.
  4. Synfig: possible but high risk: undocumented XML vocabulary, uncertain render quality of the skeleton layer.
- Lottie is not worth installing for characters. It is a vector shape and transform format without mesh warp or skin weights; it helps only for icon-like motion graphics. python-lottie's AGPL licence applies to the tool, which runs offline here, so it does not affect the videos, but it adds nothing the current TypeScript rig lacks.
- The official Rive MCP and Glaxnimate both assume a desktop GUI and are not usable in this container.

### Gaps
- Rive CLI was not installed or run: unknown whether `--screenshot` needs a GPU or display on Linux, what RML covers (bones, meshes, constraints), and the size of the free allowance. The RML reference page was not opened.
- OpenToonz / Tahoma2D (`tcomposer`, plastic mesh deform), Pencil2D CLI export, Krita `kritarunner`, Inkscape `--actions`, Moho scripting, DragonBones, and Spine: no page was fetched in this session. From prior knowledge only (unsourced, so treat as leads): Spine has a JSON format and a paid CLI export; Moho is commercial with Lua scripting and a GUI; DragonBones is unmaintained; `tcomposer` renders existing scenes but OpenToonz scene files are not practical to hand-write.
- Synfig was not run, so the Cairo quality remark and the CLI flags are unconfirmed for 1.5.1.

## 3. Mesh and warp of raster art in the browser without a GPU

### Takeaway
WebGL is not broken in this container: a raw WebGL triangle renders correctly in Remotion 4.0.549 with the project's own browser under the default setting and under `--gl=angle`, `swangle`, `swiftshader` and `vulkan`; only `--gl=egl` and `--gl=angle-egl` give a blank canvas. PixiJS 8 mesh deformation, three.js toon shading and CanvasKit `drawVertices` (pure CPU, no WebGL at all) all produced correct pixels in the same headless Chromium, so mesh-warping the approved PNG inside Remotion is available now.

### Cited Findings
- **[RUN]** Remotion still test. Composition: a 256×256 `<canvas>` with a WebGL1 context (`preserveDrawingBuffer: true`), blue clear, red triangle, drawn once in `useEffect`. Command: `npx remotion still src/index.tsx GL o.png --image-format=png [--gl=X] --browser-executable=B`. Pixel checks at the triangle centre and a corner:

| `--gl` | Project browser `/opt/pw-browsers/chromium_headless_shell` (Chrome for Testing 158.0.8127.88) | Remotion's own download (Chromium 158.0.8127.2) |
|---|---|---|
| not set (default) | correct | correct |
| `angle` | correct | blank (white) |
| `swangle` | correct | correct |
| `swiftshader` | correct | blank |
| `vulkan` | correct | blank |
| `egl` | blank | blank |
| `angle-egl` | blank | blank |

- **[RUN]** Plain Playwright 1.63 with the same headless shell: WebGL1 and WebGL2 triangles read back `[255,0,0,255]` under every flag set tried (default, `--use-gl=angle --use-angle=swiftshader`, `--enable-unsafe-swiftshader`, `--use-gl=egl`, `--use-angle=gl-egl`, `--use-angle=vulkan`). Reported renderer in all cases: `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), SwiftShader driver)`.
- **[RUN]** Library test page in the project's headless shell, 1080×1920 canvases, default flags (`npm install three pixi.js canvaskit-wasm` in a scratch folder; three 0.187.0 MIT, pixi.js 8.23.0 MIT, canvaskit-wasm 0.42.0 BSD-3-Clause):
  - PixiJS 8 `MeshPlane` 20×20 vertices with a 512×512 texture, vertices moved every frame, WebGL renderer: non-blank, 166 distinct colour buckets. (Per-frame time measured with `gl.finish()` was 0.8 ms; that number is not trustworthy because `finish` may not block under SwiftShader.)
  - PixiJS 8 with `preference: 'canvas'`: the canvas renderer initialised but the mesh drew nothing (0 opaque samples). Do not plan on Pixi's Canvas 2D renderer for meshes.
  - three.js `MeshToonMaterial` torus knot with an inverted-hull outline: non-blank, 11 colour buckets.
  - CanvasKit `MakeSWCanvasSurface` (software raster, no WebGL) + `MakeVertices` + `drawVertices` with an image shader, 20×20 grid covering about 900×900 px: correct output, 63 ms per frame. `MakeWebGLCanvasSurface` also returned a surface.
- **[DOC]** Remotion `--gl` values: `null` (default in 4.0, "lets Chrome decide"), `angle`, `egl`, `swiftshader`, `vulkan` (v4.0.41+), `angle-egl` (v4.0.52+), `swangle` (default on Lambda and Cloud Run). "On a machine with no GPU, `swangle` is recommended. Rendering might be slow." "Memory leaks are a known problem with `angle`." From Remotion 5.0 `angle` is the default and "Chromium automatically falls back to software rendering through SwiftShader otherwise." — [Remotion: --gl options](https://www.remotion.dev/docs/gl-options)
- **[SNIPPET]** Chromium: automatic SwiftShader WebGL fallback is deprecated; the opt-in switch is `--enable-unsafe-swiftshader`; SwANGLE is `--use-gl=angle --use-angle=swiftshader`. — [Chromium docs: Using Chromium with SwiftShader](https://chromium.googlesource.com/chromium/src/+/da170c2267b2201954efe1c8fa5d2d89ab09f7bf/docs/gpu/swiftshader.md)
- **[SNIPPET]** Remotion custom Chromium flags (`chromiumOptions.flags`, CLI `--chromium-flags`) exist from v4.0.543; default flags "may change between patch versions". — [Remotion: Chromium flags](https://www.remotion.dev/docs/options/chromium-flags)
- **[RUN]** `@remotion/skia` 4.0.549 is MIT and needs peer `@shopify/react-native-skia >=0.1.191`; `@remotion/three` 4.0.549 exists. Neither was rendered.
- Project record that conflicts with the above: `@remotion/effects` gave an empty image here with both `--gl=angle` and `--gl=swangle`. — local file `/home/user/auto-science-studio/PLAN.md` lines 570–571, as quoted in `/home/user/auto-science-studio/research_notes/Animacja postaci w kodzie/tooling_stack.md` line 49.

### Inferences
- The earlier conclusion "WebGL renders blank in this container" is too broad. Basic WebGL1/WebGL2 works. The `@remotion/effects` failure is therefore specific to what that package needs (not identified here; candidates are a WebGL feature SwiftShader lacks, or its HTML-in-canvas path), and should not block Pixi, three or Skia.
- Safest setting for this project: keep the project browser and pass `--gl=swangle` explicitly. It is the only value that worked with both browser builds, it is Remotion's own recommendation for GPU-less machines, and it protects against Chromium removing the automatic fallback.
- For the character, the lowest-risk upgrade is CanvasKit `drawVertices` or a small raw-WebGL/Pixi mesh: bind a triangulated grid over each PNG part to the existing bones with weights, and keep the rest of the pipeline. This removes the VTracer step (and its path-tracing artefacts) for deforming parts, because the original pixels are warped instead of re-drawn vector paths. CanvasKit software mode at 63 ms per mesh is acceptable for offline rendering and has zero GPU dependency; WebGL is faster but ties the render to SwiftShader.
- With WebGL in Remotion, each frame must be drawn synchronously for the current `useCurrentFrame()` value and the canvas needs `preserveDrawingBuffer: true` (my test used it); otherwise screenshots can catch an empty buffer.

### Gaps
- Only a single still was tested. A multi-frame `remotion render` with a per-frame WebGL redraw, JPEG frames, and concurrency above 1 was not tested; flicker or blank frames under load are possible.
- Real per-frame cost of SwiftShader WebGL at 1080×1920 was not measured reliably.
- `@remotion/skia`, `@remotion/three`, `@remotion/effects`, regl and WebGPU were not rendered.
- Why Playwright shows SwiftShader for every flag while Remotion goes blank for `egl`/`angle-egl` was not investigated.

## 4. Lip-sync and face

### Takeaway
The cheapest quality gain is not a new recogniser but exact timing from the voice vendor: ElevenLabs returns per-character start and end times with the audio, which with a grapheme-to-phoneme step (espeak-ng is already installed, `phonemizer` works for English and Polish) gives visemes without any audio recognition. Pitch and loudness curves from Praat (parselmouth, 5 ms for a 3.5 s clip) are a near-free way to drive head nods, brow raises and emphasis from the same voice file.

### Cited Findings
- **[SNIPPET]** ElevenLabs `POST /v1/text-to-speech/{voice_id}/with-timestamps` returns base64 audio plus an `alignment` object with three arrays (characters, start times, end times in seconds) and a `normalized_alignment` object when text normalisation applies. A separate Forced Alignment endpoint aligns existing audio to a transcript. — [ElevenLabs: convert with timestamps](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps/llms.txt); [ElevenLabs: forced alignment](https://elevenlabs.io/docs/api-reference/forced-alignment/create.md)
- **[RUN]** `espeak-ng` is already at `/usr/bin/espeak-ng` (apt 1.51). `pip install phonemizer` (3.6.0, GPL, pure Python): `phonemize("this is a quick test", language="en-us")` → `ðɪs ɪz ɐ kwɪk tɛst`; Polish `"to jest szybki test"` → `tɔ jɛst ʃɨpki tɛst`. — [PyPI phonemizer](https://pypi.org/project/phonemizer/)
- **[RUN]** `pip install praat-parselmouth` (0.4.7, GPLv3, 10.7 MB cp313 wheel): pitch and intensity tracks for a 3.48 s wav in 0.005 s. — [PyPI praat-parselmouth](https://pypi.org/project/praat-parselmouth/)
- **[RUN]** `pip install librosa` (1.0.1, ISC, needs Python ≥3.12, pulls numba 0.68.1): RMS envelope and onset detection ran; first call took 4.1 s because of numba compilation. — [PyPI librosa](https://pypi.org/project/librosa/)
- **[SNIPPET]** Rhubarb Lip Sync: latest release found is 1.14.0 (others still cite 1.13.0); secondary sources say MIT. Shapes: six basic (A–F) plus three extended (G, H, X), "between six and nine different mouth positions"; A is the closed mouth for P, B, M; F is puckered lips for UW, OW, W. — [Rhubarb releases](https://github.com/DanielSWolf/rhubarb-lip-sync/releases); [repo index](https://awesome.ecosyste.ms/projects/github.com%2Fdanielswolf%2Frhubarb-lip-sync)
- **[SNIPPET]** Meta/Oculus viseme set, 15 targets: sil, PP, FF, TH, DD, kk, CH, SS, nn, RR, aa, E, ih, oh, ou (PP = p, b, m; FF = f, v; and so on). Meta states the Oculus Lipsync plugin is end-of-life; the same 15 visemes continue in the Movement SDK. — [Meta: viseme reference](https://developers.meta.com/horizon/documentation/unity/audio-ovrlipsync-viseme-reference/)
- **[SNIPPET]** WhisperX (PyPI 3.8.6, BSD-2-Clause, Python <3.14): CPU run uses `--compute_type int8 --device cpu`; alignment uses a language-specific wav2vec2 phoneme model picked from torchaudio or Hugging Face, and the code is borrowed from the PyTorch forced-alignment tutorial. A third-party guide calls CPU diarisation impractical. — [WhisperX README v3.8.6](https://raw.githubusercontent.com/m-bain/whisperX/v3.8.6/README.md); [PyPI whisperx](https://pypi.org/project/whisperx/)
- **[SNIPPET]** Montreal Forced Aligner: PyPI 3.4.5 (MIT); the docs recommend conda: `conda create -n aligner -c conda-forge montreal-forced-aligner`; Kaldi is built on conda-forge. — [MFA installation](https://montreal-forced-aligner.readthedocs.io/en/latest/installation.html); [PyPI](https://pypi.org/project/montreal-forced-aligner/)
- **[SNIPPET]** `rhubarb-lip-sync-wasm` and `lip-sync-engine` are npm ports that output 9 Preston-Blair-style shapes in JS. — [rhubarb-lip-sync-wasm README](https://unpkg.com/rhubarb-lip-sync-wasm@0.1.8/README.md)

### Inferences
- Recommended lip-sync chain for this project: ElevenLabs `with-timestamps` → characters grouped into words → `phonemizer`/espeak-ng phonemes per word → distribute phonemes inside each word's time span (weight vowels longer) → map to 9 Rhubarb shapes or to the 15 Oculus visemes → smoothing. This removes Rhubarb's recognition errors (Rhubarb's main recogniser is tuned for English; Polish narration is the weak case) because the text and its timing are known, not guessed.
- If phoneme-accurate timing inside words is wanted, MFA is the accuracy reference but needs a conda environment (Kaldi); WhisperX/wav2vec2 alignment needs PyTorch on CPU (hundreds of MB). Both are heavier than the gain justifies when character-level timestamps already come free with the audio.
- Coarticulation rules worth implementing in code (no tool needed): minimum hold of 2 frames per mouth; drop a viseme shorter than about 40 ms unless it is a bilabial closure (P, B, M must always show); start vowels 1–2 frames before the sound; blend or cross-dissolve between neighbouring shapes instead of hard swaps; open the jaw in proportion to the loudness envelope.
- Acting from audio: parselmouth pitch (F0) and intensity → low-pass at about 4–6 Hz → map pitch rises to brow raise and small head lift, loudness peaks to head nods and body squash, pauses longer than about 250 ms to blinks and gaze changes. All libraries needed are verified on this machine.
- More visemes (15 vs 9) only help if the artist draws them; with a traced PNG mouth set, timing and blending improve perceived quality more than the count.

### Gaps
- Rhubarb's licence and its non-English behaviour were not read from the repo (GitHub access blocked). Gentle was not researched.
- No source was fetched for coarticulation rules or for prosody-to-gesture mappings; the rules above are practice-based inferences.
- torchaudio `forced_align` / MMS_FA on CPU: no source found and not run. `ctc-forced-aligner` 1.0.2 exists on PyPI (sdist only); not tested.
- ElevenLabs timestamp details come from a search summary of the docs page; whether the project's current voice model returns alignment was not tested.

## 5. Motion sources

### Takeaway
MediaPipe (1.3.0, Apache-2.0, 45 MB wheel) installs on this Python and exposes pose, hand, face and holistic landmarkers, so "act it out on a reference video, extract joints, retarget to the 2D bones" is feasible on CPU. Text-to-motion models are a poor fit: one community fork reports MoMask running on CPU, but they output 3D SMPL-style motion that needs retargeting, and the training-data licences for commercial use are unresolved.

### Cited Findings
- **[RUN]** `pip install mediapipe` → 1.3.0 (uploaded 2026-12-03, Apache 2.0, `py3` manylinux wheel 44.6 MB, 128 MB installed). `mediapipe.tasks.python.vision` lists `PoseLandmarker`, `HandLandmarker`, `FaceLandmarker`, `HolisticLandmarker`, `ImageSegmenter`, `InteractiveSegmenter`. Import only; no model file was downloaded and no inference was run. — [PyPI mediapipe](https://pypi.org/project/mediapipe/)
- **[SNIPPET]** MoMask: a Hugging Face mirror states "This code is distributed under an MIT LICENSE"; a community fork says the WebUI demo runs on CPU and "No GPU is required". — [MoMask mirror](https://huggingface.co/andrewatef/MoMask-test); [centersymmetry/momask](https://github.com/centersymmetry/momask); [official repo](https://github.com/EricGuo5513/momask-codes)
- **[SNIPPET]** HumanML3D contains 14,616 motion sequences taken from AMASS, so models trained on it inherit AMASS terms. — [SnapMoGen paper](https://arxiv.org/html/2507.09122v1)
- **[RUN]** PyPI `bvh` 0.3 (2017, sdist) is the only plain BVH parser checked; old but the format is static.

### Inferences
- Best value: record or find a short reference clip of the gesture, run MediaPipe Pose (33 landmarks) and Hands (21 per hand), convert 2D joint positions to bone angles for the existing rig, then clean up (low-pass filter, hold key poses, exaggerate). This gives human timing and arcs, which is what hand-keyed procedural motion usually lacks.
- The face landmarker's blendshape output can drive brows, blinks and mouth openness from a reference performance, as an alternative to audio-driven acting.
- Text-to-motion (MDM, MoMask, T2M-GPT) is not worth installing now: PyTorch on CPU plus checkpoints, 3D joint output for a realistic human skeleton that does not match a cartoon 2D rig, and unclear commercial rights. A library of 10–20 reusable hand-tuned gesture clips for this one character is cheaper and more on-style.

### Gaps
- MediaPipe inference speed and accuracy on CPU here were not measured (model download not attempted). MoveNet was not researched.
- Licences of MDM, T2M-GPT, HumanML3D, AMASS, the CMU mocap set and Mixamo for monetised YouTube use: no authoritative page fetched.
- CPU runtime of any text-to-motion model: one unverified fork claim only.

## 6. Segmentation and inpainting on CPU for part separation and hidden-area fill

### Takeaway
OpenCV inpainting already works in the project (Telea 0.15 s, Navier-Stokes 0.006 s on a 60×60 hole at 540×960) but only smears colour; LaMa is the realistic CPU upgrade (about 93 MB ONNX file, Apache-2.0 code, but a training-data caveat). The purpose-built "See-through" layer-decomposition model for anime characters exists but is GPU-oriented, so on this machine it is an API or external-GPU job, not an install.

### Cited Findings
- **[RUN]** Project Python already has opencv-python-headless 5.1.0, scikit-image 0.26.0, onnxruntime 1.29.0, vtracer 1.0.0. `cv2.inpaint` Telea 0.146 s and NS 0.006 s for a 60×60 mask on a 540×960 image. `cv2.xphoto` (contrib inpainting) is not in this build.
- **[RUN]** rembg on PyPI is 2.0.91 (MIT, uploaded 2026-12-09, Python ≥3.11); installing plain `rembg` is not enough, it asks for `pip install "rembg[cpu]"`. — [PyPI rembg](https://pypi.org/project/rembg/)
- **[SNIPPET]** LaMa: code Apache-2.0; ONNX exports inherit it. One export (`inpainting_lama_2025jan.onnx`) is 92,591,623 bytes; it uses opset 21, OpenCV 4.x cannot execute it and ONNX Runtime ≥1.18 is required. Training data: one card says Places2 (CC-BY 4.0), another says Places365-Challenge whose image terms are limited to non-commercial research and education. — [opencv/inpainting_lama model card](https://huggingface.co/opencv/inpainting_lama/raw/main/README.md); [Carve/LaMa-ONNX](https://huggingface.co/Carve/LaMa-ONNX/blob/fd2eee97dfb2a241238e0e2475008c41feddb86a/README.md?code=true); [LibreLaMab-restore](https://huggingface.co/LibreYOLO/LibreLaMab-restore)
- **[RUN]** `simple-lama-inpainting` 0.1.2 on PyPI (2023, pulls PyTorch); `sam2` 1.1.0 on PyPI (Apache 2.0 per metadata, sdist, 2024-12-21); there is no `mobile-sam` package on PyPI (404). — [PyPI sam2](https://pypi.org/project/sam2/)
- **[SNIPPET]** "See-through: Single-image Layer Decomposition for Anime Characters", arXiv 2602.03749 (3 Feb 2026), listed as conditionally accepted to SIGGRAPH 2026; repo `shitagaki-lab/see-through`; a Japanese news item says Apache-2.0, a ComfyUI wrapper is MIT. The pipeline uses a layer diffusion model and a fine-tuned Marigold depth model; setup instructions specify CUDA; a community WebUI is "Windows + NVIDIA GPU only" and the Docker image requires an NVIDIA card. — [arXiv 2602.03749](https://arxiv.org/abs/2602.03749v1); [shitagaki-lab/see-through](https://github.com/shitagaki-lab/see-through); [ComfyUI-See-through](https://github.com/jtydhr88/ComfyUI-See-through); [CGWORLD news](https://cgworld.jp/flashnews/01-202604-See-through.html)
- **[SNIPPET]** A public Hugging Face Space demo of See-through exists. — [see-through-demo](https://huggingface.co/spaces/24yearsold/see-through-demo/blob/main/README.md)

### Inferences
- Since onnxruntime 1.29 is already in the project, LaMa via ONNX is a file download plus about 30 lines of Python, with no PyTorch. That is the single best install for "fill what the arm was covering". Expect seconds per 512×512 crop on 4 cores (not measured).
- For flat-colour cartoon art, a hand-rolled fill often beats LaMa: extend the part's outline under the occluder and flood with the sampled flat colour, because LaMa was trained on photographs and can add texture. Test both on one real part.
- Better than any inpainting: have the image model draw the hidden areas. The project already has image-generation connectors; asking for "the same character, arm removed, torso complete" or for a layered sheet avoids inpainting artefacts. See-through is the research-grade version of this idea and should be tried through a hosted GPU (Replicate, a HF Space) before considering anything local.
- SAM-family models help only when part boundaries must be clicked automatically; with one approved character whose parts are cut once, manual or prompt-based masks are enough. Low priority.

### Gaps
- SAM 2 / SAM 2.1 tiny and MobileSAM: licence, checkpoint size and CPU speed were not confirmed from primary sources.
- LaMa CPU timing and quality on flat cartoon art not measured. PatchMatch libraries not researched.
- Whether rembg models other than `u2net` (for example `isnet-anime`, `birefnet`) segment this art better was not tested; the model list could not be printed because onnxruntime was not in the test venv.
- See-through licence text and any CPU mode were not read from the main repo.

## 7. QA tooling

### Takeaway
The measuring tools are already installed (OpenCV optical flow, scikit-image SSIM); what is missing is a script that turns them into a pass/fail gate, plus a video-capable reviewer. Dense Inverse Search flow runs in 0.03 s per 540×960 frame pair here, so a per-frame "jerk" and "pop" detector over a whole Short costs under a minute.

### Cited Findings
- **[RUN]** With the project's OpenCV 5.1.0: `calcOpticalFlowFarneback` on a 540×960 pair = 0.83 s (window 25); `DISOpticalFlow` (medium preset) = 0.032 s; scikit-image SSIM on the same pair = 0.17 s.
- **[RUN]** PyPI: `lpips` 0.1.4 (2021) and `piq` 0.8.0 (2023) are pure-Python wheels that depend on PyTorch; not installed.
- **[DOC]** Rive CLI has built-in visual regression helpers: `--compare=<png>` "Counts pixels that differ from an earlier capture" and `--probe=<x,y>`. — [Rive CLI command reference](https://rive.app/docs/cli/reference/commands.md)
- **[SNIPPET]** Gemini API video understanding samples video at 1 frame per second by default, adjustable through the API; Gemini 2.5 and later accept up to 10 videos per request; the Files API is recommended for large inputs; a "low" media resolution setting exists. An opt-in "agentic video understanding" mode is described for newer Flash models. — [Gemini API: video understanding](https://ai.google.dev/gemini-api/docs/generate-content/video-understanding); [Google blog on agentic video](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-agentic-video-in-gemini/)
- Already present in this session: a `gemini-agy-research` skill and a `video_analysis_create` tool on the Higgsfield connector (tool list of this session; not exercised).

### Inferences
- A useful automatic gate, all with installed libraries: (1) per-joint or per-part position from the rig data itself → velocity, acceleration, jerk; flag frames where jerk exceeds a threshold (pops) and stretches where velocity is exactly constant (robotic linear motion) or exactly zero for the whole body (dead holds); (2) DIS optical flow between consecutive rendered frames to catch pops the rig data does not explain (texture swaps, z-order flips); (3) SSIM between consecutive frames to detect accidental duplicate or blank frames; (4) mouth-shape track versus audio loudness cross-correlation to detect lip-sync offset.
- Because a 1 fps default sample misses most animation defects, a video model should be given either a higher fps setting or, more reliably, contact sheets: 12 consecutive frames per sheet from ffmpeg `tile` filter around each flagged moment, plus a 2× slow-motion clip. Claude can read the sheets directly as images, with no extra install.
- LPIPS and RAFT are not worth a PyTorch install here: SSIM plus DIS flow cover the defects that matter in flat-colour animation.

### Gaps
- RAFT on CPU: not researched. No source was fetched on established "animation smoothness" metrics; the gate above is an engineering proposal.
- Gemini limits (tokens per frame, maximum fps, file size) were not confirmed on the English docs page; some model names in the search summary could not be verified.

## 8. Claude Code extensions: MCP servers, plugins, skills

### Takeaway
The session already has the official Remotion plugin (skills `remotion:remotion-*`), image-generation, ElevenLabs, Replicate and Higgsfield connectors; nothing essential for 2D character animation is missing on the extension side. The candidates worth adding are the Rive CLI (it is an agent tool more than an MCP) and, if 3D is pursued on a desktop, `mcp-for-blender`; After Effects and the official Rive MCP need desktop apps and cannot run in this container.

### Cited Findings
- **[SNIPPET]** Remotion's official agent skills: in a Remotion project run `npx remotion skills add`; standalone `npx skills add remotion-dev/skills`; official Claude Code plugin via `claude plugin marketplace add remotion-dev/claude-code-plugin`, whose skills are prefixed (`/remotion:remotion-create`). A guide says skills replaced the earlier Remotion MCP; Studio WebMCP lets an agent inspect the Studio preview and is not part of the skills. — [Remotion docs: skills](https://www.remotion.dev/docs/ai/skills); [Remotion agents/skills](https://www.remotion.dev/docs/agents/skills); [Tella guide](https://www.tella.com/blog/how-to-use-remotion-agent-skills-with-claude-code)
- Present in this session's skill list: `remotion:remotion-best-practices`, `-captions`, `-create`, `-docs`, `-interactivity`, `-maps`, `-markup`, `-multimedia`, `-render`, `-saas`, `-studio`, `-upgrade`; also `animation-studio`, `motion-reel`, `image-generation`, `kling-ai`, `youtube-transcriber`, `gemini-agy-research` (session skill list; no URL).
- **[SNIPPET]** Blender: `mcp-for-blender` (formerly `blender-mcp`), third-party, MIT, socket add-on inside a running Blender. — [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)
- **[SNIPPET]** After Effects MCP servers: `Dakkshin/after-effects-mcp` (bridge panel inside After Effects), a fork by TheLlamainator, and `kumoproductions/mcp-aftereffects` (TypeScript, no panel, After Effects 2024–2026 on Windows and macOS, about 44 stars). — [mcpservers.org: Dakkshin](https://mcpservers.org/servers/Dakkshin/after-effects-mcp); [kumoproductions/mcp-aftereffects](https://github.com/kumoproductions/mcp-aftereffects)
- **[DOC/SNIPPET]** Rive: official MCP requires the desktop app open; the CLI scaffolds `AGENTS.md` for coding agents and has a "Rive for agents" page; third-party editor-less `rive-mcp-server` 0.13.1 on npm. — [Rive docs: MCP](https://rive.app/docs/editor/ai/mcp); [Rive CLI: agents](https://rive.app/docs/cli/agents); [socket.dev: rive-mcp-server](https://socket.dev/npm/package/rive-mcp-server)
- **[SNIPPET]** A directory lists an official Figma MCP server that gives design context to agents generating code. — [mcpservers.org](https://mcpservers.org/servers/Dakkshin/after-effects-mcp) (directory result; Figma's own page not opened)
- This session shows a Figma connector (`plugin:design:figma`) that is installed but not authorised; it would need sign-in in the claude.ai connector settings before use (session notice; no URL).

### Inferences
- An MCP server adds value only when it wraps a long-running program with state the agent cannot reach from a shell. Blender (`bpy`), Godot, ffmpeg, Rive CLI and Remotion are all fully usable from Bash here, so MCP wrappers for them add latency and failure modes without adding capability. An "ffmpeg MCP" is not worth installing.
- After Effects MCP is irrelevant unless the owner has After Effects on a desktop and wants the agent to drive it; it cannot run on Linux.
- Higher-value "extensions" for this project are home-made skills: (a) a rig-QA skill that renders contact sheets and runs the jerk/pop gate from question 7; (b) a lip-sync skill that implements the ElevenLabs-timestamp → viseme chain from question 4; (c) a reference-motion skill around MediaPipe.

### Gaps
- No LottieFiles or Lottie MCP server and no ffmpeg MCP server surfaced in search; I cannot say whether maintained ones exist.
- The Claude plugin and MCP registries available in this session (`SearchPlugins`, `SearchMcpRegistry`) were not queried.
- Figma MCP details were not read from Figma's own documentation.

## Summary table: what to install, in priority order

All "status" entries marked RUN were executed in this container on 2026-12-11.

| Priority | Tool | Install | Licence | Size | Headless CPU status | Gain |
|---|---|---|---|---|---|---|
| 1 | Explicit `--gl=swangle` in Remotion (no install) | flag only | n/a | 0 | RUN: WebGL still correct with both browser builds | Unblocks WebGL meshes and shaders in the existing pipeline |
| 1 | `canvaskit-wasm` 0.42.0 (or raw WebGL / `pixi.js` 8.23.0) | `npm i canvaskit-wasm` | BSD-3-Clause / MIT | small | RUN: `drawVertices` on software surface 63 ms per mesh; Pixi WebGL mesh OK; Pixi canvas renderer NOT OK | Warp the approved PNG pixels with bone weights instead of traced SVG paths |
| 1 | `praat-parselmouth` 0.4.7, `librosa` 1.0.1 | `pip install praat-parselmouth librosa` | GPLv3 / ISC | 11 MB + numba | RUN | Acting (head, brows, emphasis) driven by pitch and loudness |
| 1 | `phonemizer` 3.6.0 (espeak-ng already present) + ElevenLabs `with-timestamps` | `pip install phonemizer` | GPL | tiny | RUN (phonemes EN and PL); timestamps DOC only | Lip-sync from known text and exact timing, works for Polish |
| 2 | LaMa ONNX | download about 93 MB model; onnxruntime already present | Apache-2.0 code; data-terms caveat | 93 MB | not run | Clean fill of areas hidden behind limbs |
| 2 | `mediapipe` 1.3.0 | `pip install mediapipe` | Apache-2.0 | 45 MB wheel | RUN import only | Human timing from reference video for gestures |
| 2 | Godot 4.7 | unzip 75.7 MB binary; run under `xvfb-run` with `--rendering-driver opengl3` | MIT (engine; not re-checked today) | 76 MB | RUN: skinned 2D polygon, RGBA PNG sequence, 30 frames in 1.6 s; `--headless` fails | A full 2D bone/IK/mesh engine if the custom TypeScript rig hits its limits |
| 3 | Blender `bpy` 5.3.1 (+ lavapipe 17.6 MB for EEVEE / Line Art) | `pip install bpy`; set `LD_LIBRARY_PATH` to `bpy/lib` | GPL-3.0 | 428 MB wheel, 912 MB on disk | RUN: Cycles 1.8 s (540×960); EEVEE 7.4 s (1080×1920); Workbench 0.6 s | True 3D turns, IK, mocap reuse; changes the art style |
| 3 | Rive CLI | `curl -fsSL https://releases.rive.app/cli/install.sh \| sh` | proprietary, free tier with allowance | unknown | DOC only | Text-authored state-machine rigs; needs a trial |
| skip | python-lottie, Glaxnimate, Synfig, After Effects MCP, official Rive MCP, text-to-motion models, LPIPS/RAFT, ffmpeg MCP | | | | Glaxnimate RUN: import fails (Qt 6 missing) | Little or no gain for this pipeline, or needs a desktop GUI or GPU |
