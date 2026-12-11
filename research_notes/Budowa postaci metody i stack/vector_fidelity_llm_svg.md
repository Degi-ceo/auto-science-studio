# Vector fidelity: getting SVG that matches a raster character, and the limits of LLM-drawn SVG

Status of evidence used in this note (as of 2026-12-11, CPU-only Linux, 4 cores / 15 GB):

- **[page]** = read on the cited page in this session (via a summarising fetch tool, so wording is paraphrased unless quoted).
- **[snippet]** = seen only in a search-result summary, full page not opened. Treat as a lead, not a fact.
- **[local]** = measured in this session on this machine. Test input was one synthetic 768x768 anti-aliased cartoon (orange body and head, dark 7 px outline, belly patch, eyes, mouth arc, two arms) drawn with Pillow. It is a single easy image, so the numbers show direction, not general performance. Scripts were in the session scratchpad (`/tmp/claude-0/s/179003710054/scratchpad/vt/exp.py`, `exp2.py`), which is not durable.
- **[prior]** = from the researcher's background knowledge, not re-checked this session.

Installed and working here: `vtracer 1.0.0`, `opencv-python-headless 5.1.0.95`, `scikit-image 0.26.0`, `svgpathtools 1.8.0`, `potracer 0.0.4`, `resvg-py`, Node 22, Google Chrome for Testing 158. Not installed: `potrace` binary, `autotrace`, `inkscape`, `torch`.

---

## 1. Raster-to-vector tracers: which give clean, few-node, layered output for flat-colour cartoon art

### Takeaway
For flat-colour art with dark outlines, VTracer 1.0 (MIT, pip/npm, about 0.1 s per image here) with a **fixed palette**, `hierarchical='stacked'`, `mode='spline'` and `simplify` of about 1 px is the best free starting point: on the test image it gave 8 paths / 140 bezier segments at silhouette IoU 0.993. Potrace is the cleanest per-layer curve fitter but is black-and-white only and GPL, so it suits tracing one mask at a time (e.g. the line-art layer).

### Cited Findings

**VTracer (visioncortex)**
- Current release is 1.0.0; licence MIT; install `pip install vtracer`, `npm install @visioncortex/vtracer` (WebAssembly, no native dependency), `cargo install vtracer-cli` **[page]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- The npm package reports `version 1.0.0`, `license MIT OR Apache-2.0` **[local, `npm view`]** — [npm @visioncortex/vtracer](https://www.npmjs.com/package/@visioncortex/vtracer)
- CLI options in 1.0 are hyphenated: `--clustering color-cluster|bw|watershed`, `--hierarchical stacked|cutout` (stacked is default), `-m/--mode pixel|polygon|spline`, `-f/--filter-speckle` (0-128 px), `-p/--color-precision` (1-8 bits per channel), `-g/--gradient-step` (0-255), `--simplify` (px tolerance, page suggests 1-2.5), `--path-precision`, `--palette` (comma-separated hex), `--palette-file`, `--max-colors`, `--optimize 0|1|2`, `--preset bw|poster|photo`. Spline flags `--corner-threshold` (0-180, default 60), `--segment-length` (3.5-10, default 4) and `--splice-threshold` (0-180, default 45) are accepted but hidden from `--help` **[page]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- Stacked output "keeps output compact and avoids shapes with holes"; cutout produces a gapless mosaic with shared boundaries. The page says output is much more compact than Illustrator's because of stacking, and that VTracer skips Potrace's optimal-polygon search in favour of a linear pipeline while handling colour **[page]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- Python API in 1.0.0 **[local, `inspect.signature`]**: `vtracer.Config(clustering='color-cluster', hierarchical='stacked', mode='spline', filter_speckle=4, color_precision=6, layer_difference=16, corner_threshold=60, length_threshold=4.0, max_iterations=10, splice_threshold=45, simplify=None, path_precision=2, palette=None, max_colors=None, optimize=1, binary_threshold=128, adaptive=False, adaptive_window=0, adaptive_t=15.0, watershed_detail=128)`; functions `convert_file(input_path, output_path, config=None)`, `convert_bytes(data, config=None, format=None)`, `convert_pixels(rgba, width, height, config=None)`; presets `Config.bw()`, `.poster()`, `.photo()`. The old `convert_image_to_svg_py` function no longer exists in 1.0.0 — [PyPI vtracer](https://pypi.org/project/vtracer/)
- Measured on the test image (reference has 1,419 distinct colours because of anti-aliasing) **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer):

| Config | paths | bezier segs | SVG bytes | fills | silhouette IoU | SSIM | edge chamfer |
|---|---|---|---|---|---|---|---|
| defaults | 15 | 587 | 17,869 | 11 | 0.9938 | 0.9869 | 0.35 px |
| `palette=[4 hex]`, stacked | 8 | 426 | 12,938 | 4 | 0.9938 | 0.9875 | 0.34 px |
| `palette`, cutout | 13 | 1,956 | 50,390 | 4 | 0.9966 | 0.9890 | 0.21 px |
| `palette`, `simplify=1.0` | 8 | 140 | 4,729 | 4 | 0.9934 | 0.9849 | 0.40 px |
| `palette`, `simplify=2.0` | 8 | 116 | 3,996 | 4 | 0.9900 | 0.9781 | 0.55 px |
| `palette`, `corner_threshold=90, length_threshold=8, splice_threshold=60` | 8 | 295 | 9,131 | 4 | 0.9947 | 0.9890 | 0.30 px |
| `max_colors=4` | 8 | 426 | 12,938 | 4 | 0.9938 | 0.9874 | 0.34 px |

- Each trace took 73-158 ms at 768 px and 0.74-0.84 s at 2304 px **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)

**Potrace**
- Version 1.16, GPL v2 or later, copyright Peter Selinger 2001-2019. Input is PBM/PGM/PPM/BMP only (bitmap in, one colour out). Options: `--turdsize` (speckle removal by pixel count), `--turnpolicy` (default minority), `--alphamax` (default 1; 0 gives a polygon, above 4/3 fully smooth), `--opttolerance` (default 0.2; larger joins more bezier segments at lower accuracy), `--longcurve` (disable curve optimisation), `--unit` (default 10), `--blacklevel`, `--svg`, `--group`, `--flat`, `--color #rrggbb`, `--opaque` **[page]** — [potrace(1) man page](https://potrace.sourceforge.net/potrace.1.html)
- The pure-Python port `potracer` 0.0.4 installs without a compiler and traced the outline mask of the test image in about 0.3 s: 10 curves, 113 segments at `opttolerance=0.2`, 83 at 0.5, 71 at 1.0, with 17 corners in each case **[local]** — [PyPI potracer](https://pypi.org/project/potracer/)
- The npm package `potrace` is version 2.1.8, licence GPL-2.0 **[local, `npm view`]** — [npm potrace](https://www.npmjs.com/package/potrace)

**AutoTrace**
- Program is GPL v2 or later, library `libautotrace` is LGPL v2.1 or later. It has a centreline mode: `autotrace input.png -centerline -output-file output.svg`, and `-color-count N`. Native inputs PNG, BMP, TGA, PNM. The repository shows no tagged releases **[page]** — [autotrace/autotrace](https://github.com/autotrace/autotrace)

**Inkscape Trace Bitmap**
- A mailing-list report says the `stack` parameter of the `object-trace` action has no effect in headless mode under `xvfb-run`; no reply was shown **[snippet]** — [inkscape-devel thread](https://lists.inkscape.org/hyperkitty/list/inkscape-devel@lists.inkscape.org/thread/CDFTYVAV36ZRTPRGWMRNPLDWG5EMLQDZ/)
- The Inkscape wiki says to list the actions your build supports with `inkscape --actions-list` **[snippet]** — [Inkscape wiki: Action](https://wiki.inkscape.org/wiki/Action)

**ImageTracerJS**
- npm `imagetracerjs` is version 1.2.6, licence Unlicense (public domain) **[local, `npm view`]** — [npm imagetracerjs](https://www.npmjs.com/package/imagetracerjs)

**Recraft Vectorize (paid API)**
- `POST https://external.api.recraft.ai/v1/images/vectorize`; parameters `image_url` or `file`, `version` (`v1` or `v1_pro`; Pro is described as giving cleaner SVGs with smooth curves, straight lines and sharp corners), `shape_stacking` (`hierarchical` default, or `cut_out`), `response_format`, `zdr`. Input PNG/JPG/WEBP under 20 MB, up to 16 MP, sides 256-4096 px. Price $0.01 per request for `v1`, $0.04 for `v1_pro`. The page has no ownership or licence statement for the output **[page]** — [Recraft API: vectorize](https://www.recraft.ai/docs/api-reference/tools/vectorize.md)

**vectorizer.ai (paid API)**
- Endpoints `POST /api/v1/vectorize`, `/download`, `/delete`, `GET /account`, HTTP Basic auth. Test mode is free and needs no subscription. The API page refers to a separate Output Options reference covering grouping, curves, shape stacking and gap filling; exact parameter names were not on the page read **[page]** — [vectorizer.ai API](https://www.vectorizer.ai/api)
- Third-party listings disagree on price ($0.05 per image in one, $0.175 per credit for 200 credits in another); the web app plan at $9.99 per month has no API access **[snippet]** — [vectorizer.ai pricing](https://www.vectorizer.ai/pricing)

### Inferences
- Stacked is the right mode for a riggable character: shapes underneath extend below the shapes on top, so a part can move a little without opening a gap. Cutout is for plotters and cutters and cost 4.6x more segments in the test.
- Passing the palette explicitly (or `max_colors`) is what removes anti-alias halo shapes; it cut fills from 11 to 4 and paths from 15 to 8 with no loss of IoU.
- `simplify=1.0` is the best trade found: 3x fewer segments than palette-only for a 0.0004 drop in IoU. `simplify=2.0` starts to cost visible accuracy (chamfer 0.55 px).
- The task brief's underscore flag names (`--filter_speckle`, `--corner_threshold`, `--segment_length`) match the pre-1.0 CLI **[prior]**; in 1.0 use the hyphenated forms and check with `vtracer --help`.
- GPL tools (potrace, autotrace binary, npm `potrace`) are fine to run as build-time tools; the GPL covers the program, and SVG output is not normally a derivative work **[prior, not legal advice]**. Linking them into shipped code is a different question.

### Gaps
- Adobe Illustrator Image Trace was not researched (proprietary desktop app, not usable in this environment).
- Inkscape's exact `object-trace` argument order in 1.4 was not verified and Inkscape is not installed here.
- vectorizer.ai parameter names, official prices and output terms were not confirmed; Recraft's output terms were not found.
- No head-to-head on a real hand-drawn character with textured line or gradients; the local test image is synthetic and easy.
- AutoTrace options beyond `-centerline` and `-color-count` are not on the README; see `autotrace --help`.

---

## 2. Preprocessing: palette quantisation, upscaling, anti-alias halos, separating line art

### Takeaway
Give the tracer the palette instead of pre-snapping pixels yourself. In the local test, upscaling 3x and hard-snapping each pixel to the nearest palette colour made the trace worse (26 paths instead of 8), and a strictly 4-colour PNG still came out with 47 fills unless `palette` was passed.

### Cited Findings
- A 2304 px image containing exactly 4 colours, traced with VTracer defaults, produced 130 paths and 47 distinct fills; with `optimize=0` still 130 paths / 47 fills; with `palette=[4 hex]` it produced 26 paths / 4 fills, and 699 segments with `simplify=2.0` **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- The same artwork traced at native 768 px with `palette` gave 8 paths / 426 segments, so the upscale-and-snap route produced 3x more paths **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- VTracer has built-in quantisation controls: `--palette`, `--palette-file`, `--max-colors`, and `--optimize 1` described as "quantise and cleanup" **[page]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- Separating the line-art layer by nearest-palette classification and measuring it works: outline pixels were 3.5% of the image, and skeleton plus distance transform recovered a stroke width of 6.79 px against 7 px drawn **[local]** — [scikit-image skeletonize docs](https://scikit-image.org/docs/stable/auto_examples/edges/plot_skeleton.html)
- Potrace's `--blacklevel` sets the threshold for converting input to black and white, and `--turdsize` removes speckles, which is the standard way to isolate a dark line layer before tracing **[page]** — [potrace(1) man page](https://potrace.sourceforge.net/potrace.1.html)

### Inferences
- The 47 fills from a 4-colour input mean VTracer 1.0 resamples or blends internally on large inputs; the cause was not investigated. Practical rule: always pass `palette`.
- Hard nearest-colour snapping turns each anti-aliased edge between two colours into a thin sliver of whichever third palette colour happens to lie between them (e.g. beige between orange and dark brown). That is the source of the extra paths. If pre-quantising, follow it with a majority (mode) filter or raise `filter_speckle`.
- Getting the palette: k-means on the image or simply reading the 4-8 dominant colours with a histogram after ignoring pixels near edges **[prior]**.
- Upscaling before trace helps mainly when the source is small (under roughly 500 px) or features are 1-2 px wide; it was not needed at 768 px.

### Gaps
- No source was found that benchmarks upscalers (Lanczos vs ML super-resolution) as a pre-trace step for cartoon art.
- The internal cause of VTracer's extra colours on a clean 4-colour image is unexplained.

---

## 3. Post-processing: simplification, merging, uniform stroke vs filled outline

### Takeaway
Simplify inside the tracer (`simplify`, potrace `opttolerance`) and use svgo only for file hygiene. A traced outline is a filled shape with variable width; to get a true uniform stroke you must rebuild it from the fill boundaries or the outline's centreline.

### Cited Findings
- VTracer `simplify` reduced segments from 426 to 140 (1.0 px) and 116 (2.0 px) **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- Potrace `opttolerance` 0.2 to 1.0 reduced the outline layer from 113 to 71 segments while keeping 17 corners **[local]**; the man page says larger values join more bezier segments at reduced accuracy **[page]** — [potrace(1) man page](https://potrace.sourceforge.net/potrace.1.html)
- OpenCV `approxPolyDP` (Ramer-Douglas-Peucker) reduced the 1,787-point outer silhouette contour to 486 points at epsilon 0.5, 66 at 1, 50 at 2, 35 at 4 **[local]** — [OpenCV contour features tutorial](https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html)
- Package licences and versions **[local, `npm view`]**: `svgo` 4.1.0 MIT; `paper` 0.17.0 MIT; `simplify-js` 1.2.4 BSD-2-Clause; `fit-curve` 0.2.0 MIT — [npm svgo](https://www.npmjs.com/package/svgo), [npm paper](https://www.npmjs.com/package/paper), [npm simplify-js](https://www.npmjs.com/package/simplify-js), [npm fit-curve](https://www.npmjs.com/package/fit-curve)
- `svgpathtools` 1.8.0 parsed all VTracer output and gave per-path segment counts used throughout this note **[local]** — [PyPI svgpathtools](https://pypi.org/project/svgpathtools/)
- AutoTrace offers centreline tracing, which outputs strokes instead of filled outlines **[page]** — [autotrace/autotrace](https://github.com/autotrace/autotrace)

### Inferences
- Tool roles **[prior]**: `simplify-js` and `approxPolyDP` reduce polyline points (RDP); `fit-curve` and paper.js `path.simplify(tolerance)` fit cubic beziers to points (Schneider's algorithm); svgo rounds numbers, merges and shortens path data but does not re-fit curves, so it will not fix a stiff or noisy shape.
- Uniform-stroke outline, two options: (a) drop the traced dark layer and add `stroke` plus `stroke-linejoin="round"` to each fill path, growing fills by half the stroke width first; this works because in stacked mode the fills already extend under the outline. (b) centreline-trace the dark layer (AutoTrace `-centerline`, or skeletonize then fit curves) and stroke it at the measured width (6.8 px in the test).
- Option (a) is better for rigging because the outline follows each part when it moves; a single merged outline shape cannot be articulated.
- A node budget is a useful acceptance test: the test character needed about 140 segments in 8 paths, so a hand-drawn version with a similar count is reasonable and one with 3x more is over-traced.

### Gaps
- paper.js `path.simplify` default tolerance and svgo plugin behaviour were not re-read this session.
- No measured comparison of Schneider fitting (`fit-curve`) against VTracer's own spline fitting on the same contour.

---

## 4. Splitting a traced character into riggable parts and completing occluded regions

### Takeaway
Split in raster space first (one alpha mask per part), then trace each part separately with the same palette. Completing the hidden areas (the shoulder under the torso, the head under the hair) is not solved by any tracer; research systems for it exist but none has confirmed public code, so the practical route is to extend shapes by hand or by rule at the joints.

### Cited Findings
- Masking a part with alpha and calling `vtracer.convert_pixels(rgba_bytes, w, h, Config(palette=..., simplify=1.0))` worked: the head region of the test image came out as 4 paths / 74 segments / 2 fills **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- VTracer's stacked mode already layers shapes so lower ones continue under upper ones within a single trace **[page]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- LayerPeeler removes the topmost layers one at a time, uses a diffusion model to recover occluded regions and a vision-language model to infer layer order; the search summary did not confirm that code is released **[snippet]** — [LayerPeeler, arXiv 2505.23740](https://arxiv.org/html/2505.23740v3)
- AmodalSVG decomposes an image into semantic layers, completes occluded parts in raster space and then vectorises each layer; code is promised on acceptance **[snippet]** — [AmodalSVG, arXiv 2604.10940](https://arxiv.org/abs/2604.10940)
- SemLayer segments parts of flat icons, completes occluded geometry and assembles a layered vector with an occlusion hierarchy **[snippet]** — [SemLayer, arXiv 2603.24039](https://arxiv.org/html/2603.24039v1)
- "Underdraw: Curve-Space Completion for Amodal Image Vectorization" was listed; code status unknown **[snippet]** — [arXiv 2611.36075](https://arxiv.org/pdf/2611.36075)
- VIGA's verifier uses a `set_visibility` tool that toggles objects to reveal occluded content when checking a reconstruction **[page]** — [VIGA, arXiv 2601.11109](https://arxiv.org/html/2601.11109v1)

### Inferences
- Part masks can come from: colour plus connected components (`cv2.connectedComponents`) for parts with unique colours; cuts along the dark outline (the outline is a natural part boundary); or polygons the agent places on a gridded reference for limbs that share a colour with the body.
- Occlusion completion for flat cartoon parts is mostly geometric: extend the limb along its medial axis by about one limb width past the joint and cap it with a circle of the limb's radius at the pivot. The width and axis are measurable (section 8).
- Borrowing VIGA's idea, the check for part splits is to render each part alone and also the assembled figure with parts hidden one at a time, so missing underlap shows up as holes.

### Gaps
- No verified, runnable, CPU-friendly tool for amodal completion of cartoon parts was found. The four papers above were seen only as search summaries.
- Automatic part segmentation models for cartoon characters (e.g. SAM-family) were not researched; they generally want a GPU.

---

## 5. Differentiable and ML vectorisers: diffvg, LIVE, StarVector, OmniSVG

### Takeaway
None of these is a practical route in a CPU-only environment for a multi-part cartoon character. StarVector explicitly does not work on illustrations, OmniSVG needs about 17 GB of GPU memory, and diffvg/LIVE need a fragile source build with old toolchains.

### Cited Findings
- diffvg: Apache-2.0; build from source with git submodules, cmake, PyTorch, then `python setup.py install`. Example commands: `python painterly_rendering.py imgs/fallingwater.jpg --num_paths 2048 --max_width 4.0 --use_lpips_loss` and `python refine_svg.py imgs/flower.svg imgs/flower.jpg` (flags `--use_lpips_loss`, `--num_iter`). The README does not say whether it runs without CUDA. 44 commits on master, 62 open issues **[page]** — [BachiLi/diffvg](https://github.com/BachiLi/diffvg)
- LIVE (Layer-wise Image Vectorization): Apache-2.0; adds optimisable closed bezier paths progressively and optimises them jointly. Command: `python main.py --config config/base.yaml --experiment experiment_5x1 --signature smile --target figures/smile.png --log_dir log/`. Requires Python 3.7, GCC between 5.0 and 6.0, nvcc above 10.0, opencv-python 4.5.4.60 (to avoid a segfault) and a built diffvg. No runtime figures given **[page]** — [Picsart-AI-Research/LIVE](https://github.com/Picsart-AI-Research/LIVE-Layerwise-Image-Vectorization)
- StarVector: a vision-language model that emits SVG code, checkpoints of 1B and 8B parameters, code Apache-2.0, weight licence not stated on the page, examples call `.cuda()`. The README states "StarVector models will not work for natural images or illustrations"; it targets icons, logotypes, diagrams and charts. Its SVG-Bench has 10 datasets and 3 tasks and reports DinoScore, arguing that pixel metrics such as MSE miss vector qualities **[page]** — [joanrod/star-vector](https://github.com/joanrod/star-vector)
- OmniSVG: built on Qwen2.5-VL with an SVG tokeniser; code Apache-2.0, MMSVG dataset CC BY-NC-SA 4.0; OmniSVG-3B needs about 17 GB GPU memory, with generation taking about 4 s at 256 tokens and about 83 s at 4,096 tokens; 1.1 4B and 8B weights were released 2025-12-02 **[snippet]** — [OmniSVG on Hugging Face](https://huggingface.co/OmniSVG/OmniSVG), [arXiv 2504.06263](https://arxiv.org/abs/2504.06263)
- Render-in-the-Loop (Qwen3-VL-8B base): reports image-to-SVG LPIPS 0.172 and MSE 0.027 on icons against 0.182 and 0.034 for InternSVG, at 1.50x latency **[page]** — [arXiv 2604.20730](https://arxiv.org/html/2604.20730)

### Inferences
- `refine_svg.py` is the conceptually ideal tool for this problem (take the agent's SVG and nudge control points to minimise image loss against the reference), but the build cost on a current Python is high and CPU speed is unverified. diffvg does have a CPU code path **[prior]**.
- A cheap substitute that needs no diffvg: black-box optimisation of a few dozen named parameters (part offsets, scales, rotations, a handful of control points) against the metric in section 7, re-rendering with resvg each step. Rendering took milliseconds here, so hundreds of evaluations are affordable.
- Learned SVG generators are trained mostly on icons with short token sequences; a full character with parts exceeds what they reproduce faithfully, and none outputs named, riggable groups.

### Gaps
- diffvg CPU-only build and speed on Python 3.12+ was not tested.
- SVGDreamer and other text-to-SVG diffusion methods were not researched; they generate new art from text and do not match a given reference.
- OmniSVG facts come from search summaries, not the opened repo.

---

## 6. LLM SVG generation: benchmarks, systematic errors, techniques that help

### Takeaway
Published evidence agrees with what happened: LLMs write valid SVG but lose spatial accuracy as path count and coordinate sequence length grow, and judging by eye is unreliable. What helps is closing the loop with a render and giving the model explicit coordinate references (grids, marks, measured points) instead of asking it to estimate positions.

### Cited Findings

**Benchmarks and what they report**
- SVGenius: 2,377 queries, 8 task categories, 18 metrics, 22 models. "All models exhibit systematic performance degradation with increasing complexity." Perceptual QA from Easy to Hard: GPT-4o 82.72% to 42.22%, Claude 3.7 Sonnet 80.25% to 33.33%, Gemini 2.0 Flash 77.78% to 31.11%. Hard items average 16.02 paths and 1,148.67 points against 2.14 paths and 132.7 points for Easy. Giving GPT-4o the image raised image-to-SVG path-structure score from 19.72 to 23.43. Image-to-SVG metrics: LPIPS, SSIM, DINO, MSE and PSS (Hungarian matching of paths on path-wise IoU plus colour and position) **[page]** — [SVGenius, arXiv 2506.03139](https://arxiv.org/html/2506.03139v1)
- LLM4SVG: general LLMs "show proficiency in generating simple vector primitives" but hit "significant limitations in synthesizing complex graphics"; outputs "often exhibit imprecise coordinates and color representations"; GPT-o1-preview and Claude 3.5 Sonnet "can only predict integer coordinates" in its example; LLM training "lacks modeling and understanding of the rendering sequence of vector paths", causing occlusion errors. The paper's evidence is qualitative comparisons, not a systematic study **[page]** — [LLM4SVG, arXiv 2412.11102](https://arxiv.org/html/2412.11102)
- Omni-I2C attributes spatial failures to the model losing track of global structure in long coordinate sequences and finds layout errors more frequent for SVG than other code formats **[snippet]** — [arXiv 2603.17508](https://arxiv.org/pdf/2603.17508)
- SVGEval finds the largest errors on the Spatial and Structural dimensions **[snippet]** — [arXiv 2608.01977](https://arxiv.org/pdf/2608.01977)
- "Do You See Me": when multimodal LLMs reconstruct images as SVG, recurring errors are orientation, positioning, colour and element counts **[snippet]** — [arXiv 2506.02022](https://arxiv.org/pdf/2506.02022)
- SGP-GenBench: reasoning models lead and performance tracks general coding skill **[snippet]** — [arXiv 2509.05208](https://arxiv.org/html/2509.05208v1)
- SVGEditBench (6 editing tasks; GPT-4 beat GPT-3.5 on all), SVGEditBench V2 (1,683 triplets), VGBench (understanding and generation over SVG, TikZ, GraphViz; generation scored by CLIP score and FID) **[snippet]** — [SVGEditBench, arXiv 2404.13710](https://arxiv.org/html/2404.13710v1), [SVGEditBench V2, arXiv 2502.19453](https://ar5iv.labs.arxiv.org/html/2502.19453), [VGBench, arXiv 2407.10972](https://arxiv.org/html/2407.10972v2)
- The "pelican riding a bicycle" test was started by Simon Willison in October 2024 across 16 models; he describes it as playful and unscientific and has objected to people treating it as a robust measure **[snippet]** — [simonwillison.net, pelicans on a bicycle](https://simonwillison.net/2024/Oct/25/pelicans-on-a-bicycle/)

**Render-and-compare**
- Render-in-the-Loop calls current practice "blind drawing", where models "generate symbolic code sequences without perceiving intermediate visual outcomes", and says models "may hallucinate geometries that are syntactically valid but visually incoherent." It also reports that naively looping renders back into an off-the-shelf model "yields negligible improvement or even degradation across all evaluation metrics" (its Table 2 wording is milder: "no consistent gain"). With training for it, illustration FID fell from 155.84 to 137.86 **[page]** — [arXiv 2604.20730](https://arxiv.org/html/2604.20730)
- VIGA runs a "write→run→render→compare→revise" loop with a generator and a verifier that can zoom, move the camera and toggle visibility. Reported gains over one-shot: BlenderGym +35.32%, SlideBench +117.17%, BlenderBench +124.70%. It states VLMs "lack fine-grained vision-language grounding for spatial and physical parameters" and that results are bounded by "the fidelity of inspection tools, which can miss fine geometric details"; verification relies only on the model's own visual reading **[page]** — [VIGA, arXiv 2601.11109](https://arxiv.org/html/2601.11109v1)
- IntroSVG (one VLM as generator and critic, render then critique then revise) and GVR-Coder (generate, verify, repair) report benefit from explicit visual feedback **[snippet]** — [IntroSVG, arXiv 2603.09312](https://arxiv.org/html/2603.09312v1), [GVR-Coder, arXiv 2607.28073](https://arxiv.org/pdf/2607.28073)

**Grids and marks**
- Grid-Augmented Vision: overlaying a grid on the input image raised localisation IoU on COCO 2017 from 0.27 to 0.56 **[snippet]** — [arXiv 2411.18270](https://arxiv.org/abs/2411.18270v2)
- GUI-grounding scaffolds (coordinate, axis-grid, mark-grid): the mark-grid variant raised Gemini 2.5 Flash on ScreenSpot-v2 from 5.50% to 72.09% by turning continuous coordinate prediction into choosing a grid cell ID **[snippet]** — [arXiv 2509.11548](https://arxiv.org/html/2509.11548v1)

### Inferences
- The rejected result fits the documented pattern: correct parts and colours, wrong proportions and curvature. Typing bezier control points from a picture is exactly the continuous-coordinate estimation these models are weak at, and "stiff" curves follow from round integer coordinates and too few, symmetric control points.
- Two findings matter for the loop design. First, a bare "look at your render and improve it" loop is not reliably helpful (Render-in-the-Loop). Second, VLM inspection misses fine geometric detail (VIGA). So the loop needs a numeric metric and a difference image that localises the error, with the model's eye used for style judgement only.
- The grid results suggest the agent should read positions as cell labels or ruler ticks drawn on the reference, and better still take them from image analysis (section 8) so it never estimates a coordinate.
- Complexity degradation argues for working per part at high zoom: each part is a 1-3 path problem, where models score far better than on 16-path wholes.

### Gaps
- No controlled study was found that tests overlay or difference images, landmark-first drawing, or per-part zoom specifically for LLM SVG reproduction of a reference character. These recommendations are inferred from adjacent results.
- Benchmarks are icon-centred; none measures on-model fidelity for character art.
- Most 2026 papers here were seen as search summaries only; their numbers are not re-verified. Models tested in the opened papers (GPT-4o, Claude 3.7, Gemini 2.0) are older than current ones.
- VGBench's TikZ-versus-SVG conclusions were not retrieved.

---

## 7. Objective similarity metrics for an automated loop

### Takeaway
Silhouette IoU, SSIM, mean absolute colour error and symmetric edge chamfer distance are all cheap on CPU (no torch) and together separate "right shape" from "right placement of interior lines". A faithful trace scored IoU 0.99+, SSIM 0.98+ and chamfer under 0.6 px on the test image, which gives a calibration point for what "matches" looks like.

### Cited Findings
- Tracer output against its own reference scored IoU 0.990-0.997, SSIM 0.978-0.994, MAE 0.6-1.9 (0-255 scale), chamfer 0.15-0.55 px across ten configurations **[local]** — [scikit-image structural_similarity docs](https://scikit-image.org/docs/stable/api/skimage.metrics.html)
- Benchmarks use LPIPS, SSIM, DINO score and MSE for image-to-SVG; SVGenius adds a path-level score using Hungarian matching on per-path IoU, colour and position **[page]** — [SVGenius, arXiv 2506.03139](https://arxiv.org/html/2506.03139v1)
- StarVector's authors argue pixel metrics such as MSE fail to capture vector quality and use DinoScore instead **[page]** — [joanrod/star-vector](https://github.com/joanrod/star-vector)
- Recipe that ran here **[local]** — [OpenCV distanceTransform docs](https://docs.opencv.org/4.x/d7/d1b/group__imgproc__misc.html):

```python
import numpy as np, cv2, io, resvg_py
from PIL import Image
from skimage.metrics import structural_similarity as ssim

def render(svg, w):                      # no browser needed
    b = resvg_py.svg_to_bytes(svg_string=svg, width=w, height=w, background='#ffffff')
    return np.array(Image.open(io.BytesIO(bytes(b))).convert('RGB'))

def sil(a):  return np.abs(a.astype(int) - 255).sum(2) > 30     # non-white = character
def metrics(a, b):
    A, B = sil(a), sil(b)
    iou = (A & B).sum() / (A | B).sum()
    s   = ssim(a, b, channel_axis=2, data_range=255)
    mae = np.abs(a.astype(float) - b).mean()
    g = lambda x: cv2.Canny(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), 50, 150) > 0
    ea, eb = g(a), g(b)
    da = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 3)
    db = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 3)
    chamfer = (db[ea].mean() + da[eb].mean()) / 2               # px
    return iou, s, mae, chamfer
```

### Inferences
- Use the metrics for different jobs: IoU for overall proportion and pose; chamfer for interior line placement (eyes, mouth, part boundaries), which IoU cannot see; per-part IoU on the part masks to say which part is wrong; mean colour per part for palette errors.
- Suggested acceptance thresholds, to be calibrated on the real reference: whole-figure IoU at least 0.97, chamfer at most 1.5-2 px at 768 px, per-part IoU at least 0.93. These are extrapolated from one test image, where the tracer itself reached 0.99 and 0.2-0.5 px.
- The most useful artefact for the agent is not the score but a diagnostic image: reference silhouette in one colour, candidate in another, overlap neutral, at 2-3x zoom per part. It shows where and in which direction the error is.
- Align before scoring (same canvas, same bounding box); otherwise a 5 px global offset dominates every metric.
- LPIPS and DINO need torch and model weights; they run on CPU **[prior]** but add little for flat-colour art where geometric metrics already discriminate.

### Gaps
- The thresholds are not validated against human "on-model" judgements. A small calibration set (the rejected drawing, a trace, a deliberately distorted trace) should be scored first.
- LPIPS was not run here (torch not installed).

---

## 8. Extracting measurements from the reference automatically

### Takeaway
The reference can be turned into numbers the agent copies instead of guesses: contours and simplified polygons from OpenCV, limb centre lines and widths from the medial axis, and bezier control points from a tracer. In the local test, measured limb width was 46.6 px against 46 drawn and outline width 6.8 px against 7 drawn.

### Cited Findings
- `cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)` returned a 1,787-point silhouette; `cv2.approxPolyDP` reduced it to 66 points at epsilon 1 and 35 at epsilon 4; `cv2.boundingRect` and `cv2.contourArea` gave bounding box and area directly **[local]** — [OpenCV contour features tutorial](https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html)
- `skimage.morphology.medial_axis(mask, return_distance=True)` on an arm crop gave median width `2 * median(dist[skeleton])` = 46.6 px for an arm drawn 46 px wide **[local]** — [scikit-image skeletonize and medial axis](https://scikit-image.org/docs/stable/auto_examples/edges/plot_skeleton.html)
- `skeletonize` plus `cv2.distanceTransform` on the outline-colour mask gave stroke width 6.79 px for a 7 px outline **[local]** — [scikit-image skeletonize and medial axis](https://scikit-image.org/docs/stable/auto_examples/edges/plot_skeleton.html)
- Potrace-style fitting gives explicit corner and curve segments; on the outline layer `potracer` reported 17 corners among 71-113 segments, and each segment exposes control points through `curve.segments` **[local]** — [PyPI potracer](https://pypi.org/project/potracer/)
- VTracer output is plain `<path d="M… C…">` with a fill per path and two-decimal coordinates by default (`path_precision=2`), directly parseable with `svgpathtools.svg2paths2` **[local]** — [PyPI svgpathtools](https://pypi.org/project/svgpathtools/)
- `fit-curve` (npm, MIT, 0.2.0) is available for fitting cubic beziers to point lists in Node **[local, `npm view`]** — [npm fit-curve](https://www.npmjs.com/package/fit-curve)

### Inferences
- Useful measurement sheet per part, all computable from the part mask: bounding box, centroid, area, principal axis angle (`cv2.fitEllipse` or `cv2.minAreaRect`), medial-axis polyline and width profile for limbs, circle or ellipse fit for heads and eyes, and the simplified contour as an ordered point list. Ratios (head height to total height, eye spacing to head width) are the "model sheet" numbers that define on-model.
- For limbs, the medial axis and width are enough to author the part as a single stroked path with round caps, which is both faithful and easy to animate.
- For organic shapes, take the tracer's bezier path as the authoritative geometry and let the agent edit structure (naming, grouping, pivots, stroke style) while leaving coordinates alone.

### Gaps
- `fit-curve`'s algorithm attribution (Schneider, Graphics Gems) and API were not re-read this session.
- No automatic joint or pivot detection was researched; pivots likely need agent judgement placed on a gridded image, then checked by rotating the part and looking for gaps.

---

## 9. Recommended loop for the agent

### Takeaway
Stop hand-typing coordinates. Trace the reference to get geometry, let the agent do structure (parts, names, layering, pivots, stroke style), and gate every change on numeric metrics plus a localised difference image.

### Cited Findings
- Tracing with a fixed palette reproduces the reference at IoU 0.993 in 8 paths / 140 segments in about 0.1 s **[local]** — [visioncortex/vtracer](https://github.com/visioncortex/vtracer)
- LLM accuracy drops sharply as path and point counts rise **[page]** — [SVGenius, arXiv 2506.03139](https://arxiv.org/html/2506.03139v1)
- Unstructured visual self-feedback gives no consistent gain for off-the-shelf models **[page]** — [Render-in-the-Loop, arXiv 2604.20730](https://arxiv.org/html/2604.20730)
- A write, render, compare, revise loop with inspection tools (zoom, visibility toggles) gives large gains over one-shot code **[page]** — [VIGA, arXiv 2601.11109](https://arxiv.org/html/2601.11109v1)
- Grid and mark overlays substantially improve VLM localisation **[snippet]** — [arXiv 2411.18270](https://arxiv.org/abs/2411.18270v2), [arXiv 2509.11548](https://arxiv.org/html/2509.11548v1)

### Inferences
Proposed procedure (each step uses only tools confirmed installed or installable here):

1. **Normalise the reference.** Crop to the character, fix canvas size (e.g. 1024 px on the long side), white or transparent background. Extract the palette (4-10 colours).
2. **Baseline trace.** `vtracer.Config(palette=PAL, hierarchical='stacked', mode='spline', filter_speckle=8, simplify=1.0)`. Render with resvg and score against the reference. This is the fidelity ceiling and the node budget.
3. **Measure.** From masks: per-part bounding boxes, centroids, key ratios, limb medial axes and widths, outline stroke width. Save as JSON; this is the model sheet.
4. **Split into parts in raster space.** Build one alpha mask per part (colour components, cuts along the outline, agent-placed polygons on a gridded reference for same-colour limbs). Trace each part with the same palette via `convert_pixels`.
5. **Complete occlusions by rule.** Extend limbs past the joint along the medial axis by about one limb width with a round end at the pivot; extend torso and head shapes under whatever covers them.
6. **Outline strategy.** Prefer per-part `stroke` at the measured width with round joins over one traced outline shape, so outlines move with parts.
7. **Assemble** into named `<g>` groups with pivots (`transform-origin`), in back-to-front order.
8. **Gate.** Render the neutral pose; require whole-figure IoU, chamfer and per-part IoU to pass thresholds calibrated in step 2. Produce a two-colour overlay per part at 2-3x zoom for anything that fails.
9. **Edit only by small, measured deltas.** When the agent changes geometry, it states the intended change in pixels from the overlay, applies it, and re-scores; reject edits that lower the score.
10. **Rig check.** Rotate each joint through its range, render, and look for gaps or outline breaks (hide parts one at a time to inspect underlap).
11. **Human review** only after the numeric gate passes, with reference, candidate and overlay side by side.

- If a hand-authored (not traced) look is required for clean animation curves, still start from the traced path and re-fit with a larger tolerance (`simplify` 1.5-2, potrace `opttolerance` 0.5-1.0) instead of redrawing by eye.
- Optional refinement without diffvg: a derivative-free optimiser over part transforms and a few control points, minimising `(1 - IoU) + k * chamfer`.

### Gaps
- This loop has not been run end to end on the real character; thresholds, palette size and the part-mask step need calibration on the actual reference PNG.
- If the reference has gradients, texture or variable-width brush line, flat-palette tracing will need more colours or a separate treatment of the line layer; not tested.
- Rights to vectorise and reuse the reference design are outside this note.
