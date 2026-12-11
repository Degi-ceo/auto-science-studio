# Installed animation skills: what they prescribe, and the gap against the current host rig

Scope: local inventory, read on 2026-12-11. "Sources" are files on disk, cited as paths. Legend:

- `AS/` = `/root/.claude/plugins/synced/087b2a3e-a855-4949-8640-39d214d47d29_803b0efc-ea86-4d45-bade-1cd4fa3c8465/82436e8d-b5bb-4da5-b372-0309f771299f/skills/animation-studio/`
- `MR/` = `/root/.claude/plugins/synced/087b2a3e-…/d92346f7-5140-4ddb-b284-a3b42995e5b0/skills/motion-reel/`
- `RP/` = `/root/.claude/plugins/synced/087b2a3e-…/c21dd3e3-2c37-4d53-a75a-a465de3f3f6e/skills/` (Remotion plugin, skill version 4.0.528)
- `RL/` = `/home/user/auto-science-studio/.claude/skills/` (project-local Remotion skills, version 4.0.549, plus `review-video`, `gemini-review`)
- `SM/` = `/root/.claude/plugins/synced/087b2a3e-…/eda94773-d1e0-45d9-a7c9-874c3180538e/skills/` (social-media-skills)
- `PR/` = `/home/user/auto-science-studio/`

Reading depth: every `.md` under animation-studio and motion-reel was read in full, plus the headers and key functions of their example code. Remotion: all rule files on animation, timing, sequencing, transitions, effects, audio, sfx, lottie, 3D, light leaks, fonts, text highlights, captions, render, create, interactivity (first 3 KB only), motion-blur and timing-props (project-local). Not read: remotion-maps, remotion-saas, remotion-multimedia, gifs, cropping (grep only), measuring-*, parameters, calculate-metadata, color-correction, video-matting, arabic-text. Secondary skills: SKILL.md head only (first ~1.5–2.3 KB), references not opened.

No web pages were fetched. The only network check was `npm view @remotion/<pkg>@4.0.549 version` (read-only) for package availability.

---

## 1. What does `animation-studio` define, and can it replace or improve the current rig?

### Takeaway
It is a complete, self-contained alternative pipeline (canvas 2D drawn in headless Chrome + music synthesized in JS, both read from one `score.js`), with its own parametric cartoon person, lip-sync, shot/camera system and measurable QA commands. It explicitly excludes Remotion projects, and its character is a generic parametric figure in the plugin author's hand-drawn style, so it cannot reproduce the owner's approved host drawing. Its value to this project is its rules and its QA tooling, not its rig.

### Cited findings

**Scope and architecture**
- The skill's own trigger text ends: "Not for CSS/web/UI animation, Lottie/SVG/GIF assets, editing existing video footage, or Remotion/Manim projects." — `AS/SKILL.md` (frontmatter)
- "every frame is drawn on a canvas and every sound is synthesized in JavaScript. There are no samples, no stock footage and no npm dependencies. The signature trick is one `score.js` timeline that both the music and the animation read, so they cannot drift apart." — `AS/SKILL.md`
- Requirements: "Node 22+ (built-in WebSocket), ffmpeg, and Google Chrome/Chromium (headless). No `npm install`." Voiceover uses the machine's own TTS ("macOS `say`, piper, kokoro or espeak-ng"); "without one they are silent placeholders". — `AS/SKILL.md`
- Project layout: `score.js` (timeline, single source of truth), `song.js` (soundtrack → `out/music.wav`, `out/voice.json`), `film.js` ("draws frame t … pure function of t"), `index.html`, vendored `engine/`. Renderer "calls `window.renderAt(t)` for every frame and pipes the PNGs to ffmpeg." — `AS/SKILL.md`
- Plugin metadata: MIT, author Afaq Rashid, repo `github.com/i-afaqrashid/claude-animation-studio`, plugin version 1.1.0 (skill frontmatter says 1.0.1). — `AS/../../.claude-plugin/plugin.json`

**Pipeline (8 steps)** — `AS/SKILL.md`
0. Pin the brief (subject, arc, length 20–40 s default, cast, language, voice, format; "9:16 for Reels, TikTok and Shorts").
1. Choose a story shape (Big payoff / Comic escalation / Tender memory / Montage / Musical explainer / Performance), "Think in bars, not seconds", "put cuts on bar lines", "Pick 3–5 sync gimmicks".
2. Scaffold: `node <skill-dir>/scripts/new-project.js <target-dir> [--from <starter>] [--format 9:16]`.
3. Write `score.js` (clock, events, `markers` with `sync: 'av'`).
4. Write `song.js` and measure it ("The model cannot hear the result, so measure it": per-stem RMS via `engine/tools/levels.js`, `LUFS=-14`, true peak −1.5 dBTP).
5. Write `film.js` with `Studio.film({draw(ctx, t)})`.
6. "Review like a director (loop until it's good)": `stills`, `sheet`, `clip`, `cast`, `plan`, `qa`, `pacing`, `preview`, `board`.
7. Render, mux, verify: `video` → `mux` → `check` → `verify` ("sound ±20 ms and picture ±1 frame at every sync marker").
8. Deliver; "State plainly that the audio was verified by measurement rather than listening".

**Character representation** — `AS/references/custom-characters.md`, `AS/references/engine-api.md`, `AS/engine/video/chars.js` (73 KB)
- Four levels: presets (`Ch.STYLES.afaq`, `afaqFan`), a parametric `Ch.person` with a `style` object, new characters from `G.*` primitives, real images as taped prints.
- `Ch.person(ctx, {x, y, pose: 'sit'|'stand'|'floor'|'walk', s, sx, sy, rot, headRot, headX, headY, eyes, look, lookY, blink, brows, mouth, handL, handR ([x,y] targets), crossArms, knee, …, style})`. Arms are posed by IK hand targets (`Ch.ik(S, P, a, b, bend)`), not by joint angles. "Shoulders at y ≈ −156 (sit) / −306 (stand); arm reach ≈ 162."
- Style options: 10 hair styles, 5 facial-hair values, 5 glasses, 13 outfits, 4 builds, headwear, etc. Expressions are enumerations: eyes `normal|happy|closed|sleep|wide`, brows `neutral|worried|up|determined`, mouth `flat|wavy|smile|smirk|grin|open|o|sleep` or a lip-sync object `{open, wide, talking}`.
- 18 gestures (`Ch.GESTURES`): wave, point, pointUp, thumbsUp, phone, typing, cheer, shrug, facepalm, think, clap, akimbo, dua, mic, bat, bhangra, dhol, adab. "Explicit `handL` / `handR` still win."
- Walk cycle: `Ch.walk(t, {x0, speed, t0, stride, s})` → `{x, walk, pose}`; "Match `speed` to `stride` so the feet do not slide (stride ≈ 300 px at s = 1)."
- Lip-sync: "`mouth: Subs.mouth(VO, t, 'dad')`, where VO is `out/voice.json` … The mouth opens with the voice's loudness and widens on bright vowels." Voice JSON holds "a 30 fps mouth track (`open`, `wide`)" and estimated word times. — `AS/references/custom-characters.md`, `AS/references/music-cookbook.md`
- Recipe for a new character (7 rules): "Origin at the feet. Apply `translate(x, y) → shadow → scale(s·sx, s·sy) → rotate(rot)` … Squash/stretch and hops then work exactly like Claude's"; "Draw back to front"; "Give every part its own seed"; "Expressions are parameters"; "Test in isolation first: render a still with the character in 3–4 expressions side by side before animating." Worked example: `AS/examples/characters/cat.js` (6.6 KB).
- Model-sheet command: `cast` writes `out/cast.png` with "each character neutral, happy, surprised, worried, cheering, and sitting + waving".

**Acting and motion rules** — `AS/references/visual-style.md`
- "Squash & stretch: stretch (sx 0.88, sy 1.2) in flight, squash (sx 1.2, sy 0.76) on landing with a decaying cosine spring (`sq(t, t0, f=2.2, d=6)`)."
- "Anticipation: crouch before every jump; lean in before the big moment; wind the arm back before a high-five."
- "Beats: `hop = amp·sin(π·phase)` lands on the beat; head-bob `dip = amp·e^(-6·phase)`."
- "Eyes carry the emotion: look toward whatever just happened (`look` −1…1), wide on surprise, happy arcs on joy, closed arcs asleep, blink at scattered times."
- "Arms: pose by hand targets. `Ch.ik` bends elbows outward, away from the body. Keep props (pillows) below the eyes, because the eyes must stay visible."
- Camera: "Slow push-ins in tense moments (1.12 → 1.32 over 3 bars)"; trauma shake "on landings (9px), goals (30px), each letter stamp (10px)"; "Zoom-pulse 1% on beats".
- Line "boil": every shape's points are jittered and "re-seeded 12×/s"; post pass multiplies paper grain, vignette 0.32, film grain 0.06.
- Easing/tween toolkit: `U.ease.{linear,inQuad,outQuad,inOutQuad,inCubic,outCubic,inOutCubic,outQuart,inQuart,outExpo,inExpo,outBack(t,s),inBack,outElastic,outBounce}`, `U.keys(t, [[t, v, ease?]…])`, `U.springKick(t, t0, freq, decay)`, `U.pulse`, `U.noise1`, `U.hash`, `U.mulberry32`. — `AS/references/engine-api.md`

**Scene / shot format** — `AS/references/engine-api.md`, `AS/references/reach-and-workflow.md`
- `Shots.film([{ at, draw(ctx, t, s), in: 'cut'|'fade'|'dip'|'iris'|'irisIn'|'wipe'|'push'|'whip'|'zoom'|'flash'|'paper', cam }])`; cameras `Shots.push(z0, z1)`, `pan`, `shake(amp, from, decay)`, `handheld(amp)`, `combine`; parallax `Shots.layers(ctx, cam, [{depth, draw}])`.
- Captions: `Subs.draw(ctx, t, subtitles, {style: 'pop'|'karaoke'|'box'|'clean'})`; `Subs.fromVoice(VO, {maxWords=7, hold=0.5})`.
- 9:16 safe area: "top 11.5% (header), the bottom 22% (caption, handle, audio) and 140px on the right"; "Titles ≥ 56px, labels ≥ 26px on a 1080-wide frame"; "Vertical is not a crop"; "Hook in the first second. Something moves on the first downbeat"; "Leave the bottom band quiet. Put ground, tables or floors in the bottom 22%, never text."

**QA and verification** — `AS/references/review-and-gotchas.md`, `AS/references/reach-and-workflow.md`, `AS/engine/tools/qa.js`, `AS/engine/tools/pacing.js`
- Critique checklist: "faces visible? eyes readable? text overlapping anything? poses reading correctly (sit vs stand, elbows)? too dark/muddy …? cluttered …? the hero colour pops? impact frames not covering faces?"
- Motion strips after render: `ffmpeg -v error -ss <t> -t 1.2 -i out/<name>.mp4 -vf "fps=10,scale=480:-1,tile=4x3:padding=4:color=white" -frames:v 1 out/strip.png`.
- `verify`: "sound = steepest 5 ms level rise within ±150 ms must be within ±20 ms; picture = the frame within ±250 ms where the most pixels change by more than ~8% … must be the first frame at/after the marker ±1".
- `qa`: flags text outside the safe area, text under ~16 px on a 1080 frame, overlapping text, contrast under 3:1.
- `pacing` (measured on the rendered file): "first movement ≤ 1s, first sound ≤ 1s, ≥ 2 hits in the first 3s, on-screen text ≤ 3s, no stretch longer than 12s without a cut or big change, an intro not more than 12 dB quieter than the film."
- Hard rules: "Single source of truth. Never time a sound or an animation by hand in two places."; "Determinism. Use `U.hash(...)` or a seeded `mulberry32`, never `Math.random()`."; "Hits are hits. A sync moment needs a sharp change on both sides"; "Give a voiceover about 2.5 words a second, and never put a big hit on top of a spoken word."
- Known pitfall in its own rig: "Elbows bend inward ('chicken wings') | IK bend sign"; "Emotions don't read on a character | sunglasses/hair over the eyes, or all expressions look alike | `render.js cast`".

**What it ships (files)** — directory listing of `AS/`
| Path | Content |
|---|---|
| `SKILL.md` (18 KB) + 8 `references/*.md` (9–21 KB each) | workflow, engine API, storytelling, visual style, characters, music cookbook, review/gotchas, starters, reach/workflow |
| `engine/video/chars.js` (73 KB) | `Ch.claude`, `Ch.person`, gestures, headwear, horse, dog, cat, bird, player, ball, `Ch.ik`, `Ch.walk` |
| `engine/video/gfx.js` (38 KB), `ui.js`, `shots.js`, `data.js`, `boot.js`, `player.js` | drawing primitives with boil/hatch, UI kit, shots/transitions/camera, charts/maps, harness, preview player |
| `engine/audio/*.js` (instruments 40 KB, analyze, mix, dsp, sing, genres, voice) | synth instruments and SFX (`boing`, `thud`, `pop`, `whistle`, `noiseSweep`, `paperFwip`…), `MIX.duck`, `MIX.master` with LUFS solver, TTS wrapper, beat analysis |
| `engine/render.js` (45 KB), `engine/tools/{qa,pacing,levels,poster,snap,formats,brand,plan,srt,analyze}.js` | renderer and the QA/reporting commands |
| `engine/fonts/` | Caveat Bold, Bungee, Permanent Marker, Patrick Hand, Gochi Hand, Inter, Noto Nastaliq/Naskh/Devanagari (OFL) |
| `template/` and `examples/{app-promo,product-launch,qawwali-night,gully-cricket,birthday-card,wedding-invite,lyric-video,world-cup-2026,characters}` | starters, each `score.js` + `song.js` + `film.js` + `index.html` |
| `scripts/{new-project,smoke-test,test-audio}.js` | scaffold with preflight, engine tests |

### Inferences
- The engine cannot be dropped into the Remotion composition as-is: it boots from its own `index.html`, sizes its own canvas and exposes `window.renderAt(t)`. Because `film.js` is a pure function of `t` on a 2D context, wrapping individual drawing functions in a Remotion `<canvas>` is conceivable, but nothing in the skill describes or supports that. (Inferred from `AS/references/engine-api.md`; not tested.)
- `Ch.person` would not satisfy the owner's fidelity requirement. PLAN.md records that a rig "z ręcznie pisanych kształtów SVG" was rejected because it "nie przypominał projektu" (`PR/PLAN.md` line 576–577); `Ch.person` is the same class of solution (shapes written in code, in another artist's style).
- Directly transferable without adopting the engine: the IK-hand-target posing model, the `cast` sheet idea, the motion-strip ffmpeg command, the `verify`/`pacing` measurements, the SFX synth palette, the `MIX.duck` and LUFS-solver logic, the 9:16 safe-area numbers.
- The skill's music-first structure (bars, drops, sync gimmicks) fits promos and jingles; the project's Shorts are narration-first, so "cuts on bar lines" conflicts with `RL/review-video`'s "Cuts at regular intervals instead of on the sentence" being a machine-made tell.

### Gaps
- `AS/engine/video/chars.js` was not read line by line (only its function index), so the exact drawing quality of `Ch.person` is judged from the docs, not from rendered output. No frame was rendered.
- `AS/references/music-cookbook.md` and `AS/references/starters.md` were read partially (grep and first 3.5 KB).
- Voice quality of `espeak-ng` (the only TTS found on this machine) through `Voice.speak` is unknown; the project uses its own voice pipeline anyway.

---

## 2. What does `motion-reel` define that bears on the character?

### Takeaway
Also a non-Remotion canvas pipeline (film = `window.seek(t)`, 60 fps with sub-frame motion blur), aimed at product reels. It contains the most directly relevant material found in any installed skill: two worked character rigs (a code-drawn 2.5-D head, and a cut-out rig made from a flat illustrated portrait), a performance layer (lip-sync with coarticulation, seeded blinks, phrase-onset nods, lagged follow-through), closed-form springs, an SFX-from-hit-list tool, and a scored critique loop.

### Cited findings

**Studio rules** — `MR/SKILL.md`
- "Render contract. Every film is a pure function of time … No CSS transitions, no setTimeout, no requestAnimationFrame in render mode, no state carried between frames, and seeded noise only … never Math.random." "`render.mjs` encodes H.264 yuv420p, CRF 16, 60 fps with sub-frame motion blur."
- "Look. Banned defaults: centered title on gradient, everything fading in, corner labels and frame borders, glow on UI chrome, generic particle bursts … entrances need direction, weight and a reason … Something new happens on screen every 2 to 4 seconds."
- "Cuts. The frame on the downbeat is the hit: a cut's first frame shows the new image, never a blank or a full-frame flash. Budget full flashes to one or two structural moments … A whip is a pan with both shots on screen … Zooms run in log space (`s = a * (b / a) ** p`), which reads as a constant-rate dolly; a linear scale lerp lingers big."
- "Sound. … Hits sit on the measured beat grid (`beats.json`). Master to -14 LUFS integrated, -1 dBTP (`mix.mjs`)."
- "Look before you show. Nothing goes to the user (beyond the shot list) until the critique loop in step 6 has run".
- Characters: "If the film has a character, show a model sheet (poses and expressions) with it: the character is the thing the user most wants to approve before it moves."
- Character build pointer: "A character drawn in code: `references/examples/vector_rig.js` (2.5-D head, hair locks, eyes, visemes) and `performance.js` (lip sync, blinks, follow-through). A raster portrait: the cut-out rig in `references/voiceover.md`."
- "`post(ctx, u, t)` in `M.film()` runs after the motion-blur accumulation: grain and glitch go there, or the sub-frame average erases them."
- "List every accent in `HITS` as `[beat, label, sfx, opts]`. `sfx.mjs` voices them, so sound can't drift from picture".

**Motion library** — `MR/assets/lib/motion.js` (15.5 KB)
- `spring(t, {stiffness=170, damping=18, mass=1, velocity=0})`: "A damped spring's step response, in closed form, so it is a pure function of time."
- Presets "named by feel": `snappy {380, 30}` ("UI: fast, a hair of overshoot"), `bouncy {260, 13}` ("characters, pops"), `gentle {120, 20}` ("camera, big type"), `wobbly {180, 8}` ("jelly, secondary motion").
- `springKeys(u, keys, cfg)`: "Each key is a step the spring chases; steps superpose (linear system), so interrupting a move mid-flight stays physically right."
- `wobble(t, freq=2.2, damp=5)` / `ring` ("Squash-and-settle, jiggle"), `kf` eased keyframes (default `inOutCubic`), `noise1`, `hash01`, `shake(ctx, u, u0, amp, seed, decay)`.
- Harness: `film({draw, init, post, fonts, images, hits, samples = 16, shutter = 0.5})` installs "`window.seek(t)` with sub-frame motion blur".

**Code-drawn rig** — `MR/references/examples/vector_rig.js` (29.7 KB)
- "The head is an ellipsoid. Every point of a head layer takes its depth from it (plus the layer's own offset: back hair -150, face 0, bangs +26...), is rotated by yaw/pitch and projected. So the features slide, the far cheek compresses and the layers parallax: a real turn for |yaw| < ~0.4."
- "Hair is locks: a cubic spine, a width that bellies then tapers, bent about its root by a sway angle that grows toward the tip."
- "Eyes are the expensive, expressive part: lid curves that lerp to a shut line (or a happy ^ arc), a gradient iris clipped by the sclera, catchlights, a lash wing."
- "The mouth is a closed smile line, or an open shape set by open / wide / round (visemes)."
- State object: `{yaw, pitch, roll, lean, breathe, blinkL, blinkR, happy, lookX, lookY, mouth: {open, wide, round, smile}, brow, browUp, blush, sway: [back, side, bangs], …}`. "Pure: the same S always paints the same pixels."
- It is "an original anime-style singer"; the file says to "restyle (PAL, the hair data, the outfit) rather than starting from a blank file".

**Performance layer** — `MR/references/examples/performance.js` (5.6 KB)
- Mouth: "the vocal stem's 100 Hz envelope … sets how open; the vowel being sung at that instant … sets the shape, blended over +/-40 ms". Code samples shapes at `[-0.04, 0, 0.04]` s and averages; `open = min(1, envelope(t) * 1.15 * gain)`; `smile: 0.25 - 0.2 * open`.
- Blinks: "seeded blinks every 2.2-4.5 s (fast close, slower open); none of them random at render time"; each ≈ 0.06 s closing + 0.16 s opening.
- Head: "idle head motion from value noise, a damped nod at every lyric line onset, a bob on the beat". Idle amplitudes: yaw `0.10·noise(0.35 t) + 0.04·noise(1.1 t)` rad, roll `0.05·noise(0.3 t)`, nod `exp(-d/0.25)·sin(2π·2.1·d)` for 1.2 s after each line onset.
- Eyes drift: `lookX: 0.25 * noise1(t * 0.6)`, `lookY: 0.1 * noise1(t * 0.5)`.
- Follow-through: "hair angles are the head's motion now minus 0.1 / 0.2 s ago, so the hair lags and overshoots like hair, while staying a pure function of t (no simulation state)".
- Breathing: `breathe: Math.sin(t * 2.4)`.

**Cut-out rig from a flat drawing** — `MR/references/examples/rig_split.py` (3.4 KB), `MR/references/examples/lipsync_rig.js` (5.3 KB), `MR/references/voiceover.md`
- `rig_split.py`: "split a flat illustrated portrait into a talking-head rig … a clean plate + a mustache layer". Technique: morphological opening of the dark mask to separate thick shapes from thin ink lines, then "inpaint the hole (Telea) for the clean plate. Moves stay small, so the soft inpaint only shows in slivers." Run with `uv run --with opencv-python-headless --with pillow`. "The coordinates are his; for another face, find yours on a zoomed, gridded crop first."
- `lipsync_rig.js`: "Per frame: draw the clean plate into an offscreen canvas, open a vector mouth at the lip seam, drop the jaw by sliding 2 px columns of the lower face down (compressed into the neck, feathered sideways with a cosine so the face contour never tears) … then draw the offscreen canvas as one card with rotation / squash / a nod on each phrase onset."
- Viseme classes: "closed M/B/P, F/V bite, rounded O/U, wide E/I, open A, default consonant"; mouth width per viseme `VW = {A: 1.0, E: 1.12, O: 0.64, M: 0.9, F: 0.92, C: 0.95}`; labials close the mouth `VCLOSE = {M: 0.2, F: 0.5}`.
- "In the film, blend visemes over +/-40 ms (coarticulation) and scale mouth height by the envelope." — `MR/references/voiceover.md`
- "A damped head bob at every phrase onset: characters punctuate with the head, not just the mouth." (`nod(t)`: `exp(-d/0.22)·sin(2π·2.4·d)`.)
- "TTS `with-timestamps` alignment runs ~90 ms late; `tts` also force-aligns each take (`<take>.fa.json`), and that is what the edit and the lip sync use." (ElevenLabs path, via an optional `motion-reel-voice` plugin that is not installed here.)
- VO script budget: "~2.5 words/s for a clear read, ~3 for an energetic one"; verify the mix by transcribing it back.

**Critique loop** — `MR/SKILL.md` step 6, `MR/prompts/critique-pass.txt`
- "Critique loop: 3 rounds minimum." Per round: contact sheet with one frame per beat, half-size `phone_pN.png` pages ("a phone at arm's length"), `--strip a:b:8` "motion-blurred strips across each transition", `--range a:b` "for a short video of a section when motion can't be judged from stills", then `sync.py`.
- Scores 1–10 with evidence on six axes: Hook, Readability at phone size, Motion quality, Variety, Brand accuracy, Sound sync. Motion-quality criterion verbatim: "anticipation, overshoot, overlap, arcs, weight; eases that fit the brand; blur where things move fast; nothing linear unless it's mechanical on purpose."
- Sound-sync criterion: "hits within 20 ms of an onset (from sync.py), every accent has a sound, the mix breathes (not wall-to-wall SFX), loudness -14 LUFS."
- Exit rule: "READY only if every score >= 8, no failed checks, and this is round 3 or later". Reviewer stance: "You did not make it and you owe it nothing … Praise is not useful here; precision is." Fixes must be concrete ("which function, what value, what changes on screen").
- Pass/fail checks include "No gap longer than 4 s without a new event" and "The end card holds … (>= 1.5 s still-ish)".

**SFX tool** — `MR/scripts/sfx.mjs` (14.7 KB)
- Palette (synthesized, seeded): `pop`, `click`, `tick`, `thud`, `whoosh` (peaks on the hit), `riser` and `swell` (end on the hit), `crash`, `sub`, `impact`, `bell`, `coins`, `blip`, `tok` ("a character or object with a voice"), `boing` ("stretch, bounce, comedy"), `type`. Stem level constant `STEM = 0.4` "puts the stem ~2-3 LU under a beats.py bed".

**Shot list and style guide** — `MR/references/shotlist.md`, `MR/references/style_guide.md`
- "Frame 0 is a shot, not a lead-in. The hook lands in beats 0-4 (first 2 s). No fade from black."; "Something new every 2-4 s"; "Transitions are motivated: a shape, a motion or a colour carries into the next shot"; shot list is approved before any animation ("a shot list costs a minute to change, a rendered scene costs an hour").
- Style guide wording rule: "'Snappy' is useless; 'moves resolve in 6-8 frames with ~10% overshoot' is buildable."

**Toolchain** — `MR/SKILL.md` frontmatter and setup
- "Needs node 18+, ffmpeg + ffprobe, uv (Python deps install themselves on first run), and Playwright + Chromium in the project folder." Setup: `npm i -D playwright && npx playwright install chromium`. 3-D path: `npm i three opentype.js`.
- Python script deps (inline, via uv): `beats.py`/`sync.py` need `librosa>=0.10`, `numpy`, `scipy`, `soundfile`, `matplotlib`; `align.py` needs `torch`, `torchaudio`; `lyrics.py` needs `demucs`, `torch`, `faster-whisper` ("First run downloads ~3.5 GB of models").

### Inferences
- `rig_split.py` + `lipsync_rig.js` is a second, different answer to the same problem `tools/trace_host.py` solves: animate the approved drawing itself. It keeps the original pixels (no vectorisation loss) and only warps small regions, at the cost of being raster and limited to small moves. It was written for a head-and-shoulders portrait with a mustache; applying it to a full-body host with large arm gestures is not covered by the example.
- `performance.js` is rig-agnostic ("or any rig with the same state fields"), so its functions (blink schedule, nod, noise idle, lagged follow-through, ±40 ms viseme blend) can be ported to `PR/remotion/src/toon/rig/motion.ts` as pure functions of frame. This is a port, not a drop-in: it imports `motion.js` and fetches `lipsync.json`.
- The closed-form `spring`/`springKeys` here is mathematically the same idea as the project's superposed `spring()` keys in `motion.ts`; the preset "bouncy {260, 13}" for characters is stiffer than the project's `{mass 0.7, damping 13, stiffness 190}`. Whether one reads better is not established by any file.

### Gaps
- `vector_rig.js` was read for its header and function index only; the eye and mouth drawing code (lines 193–333) was not studied.
- `MR/references/3d.md`, `MR/references/lyrics.md` (beyond the first 30 lines), `MR/scripts/render.mjs`, `gather.mjs`, `beats.py`, `dsp.py`, `mix.mjs` were not read; statements about them come from `SKILL.md` and `CHANGELOG.md`.
- How `MR/scripts/pw.mjs` locates Playwright (and whether it could use the existing `/opt/pw-browsers` Chromium) was not checked.

---

## 3. What do the Remotion skills prescribe?

### Takeaway
Two copies exist and they differ. The plugin copy (`RP/`, v4.0.528) is older; the project-local copy (`RL/`, v4.0.549, same as the pinned Remotion version) adds `motion-blur.md`, `timing-props.md`, `color-correction.md`, `video-matting.md`, `arabic-text.md`, plus `remotion-elements` and `remotion-license` skills, and corrects the SFX import. Core rules: drive everything from `useCurrentFrame()` + inline `interpolate()` with `Easing.bezier`/`Easing.spring`, individual `scale`/`translate`/`rotate` CSS properties, `perceptual-scale` for scale, always premount sequences, `<Audio>`/`<Video>` from `@remotion/media`, `TransitionSeries` for scenes. Neither copy has any rule on character rigs, `@remotion/noise`, `@remotion/paths`, `@remotion/shapes` or Rive animation.

### Cited findings

**Animation driver, springs vs interpolate, easing** — `RP/remotion-markup/SKILL.md`, `RP/remotion-markup/timing.md`
- "Drive animations using `useCurrentFrame()` and `interpolate()`. CSS `transition` or `animation` will not render correctly, they need to refactored. Tailwind animation class will not render correctly".
- "Use `Easing.bezier()` and `Easing.spring()` to customize timing." The standalone `spring()` function is not mentioned anywhere in the skill; springs are expressed as `easing: Easing.spring({damping: 200})` inside `interpolate()` ("A nice push movement with no bounce").
- Default bezier used in every example: `Easing.bezier(0.16, 1, 0.3, 1)`.
- "Keep the `interpolate()` call inline in the `style` prop. Use `scale`, `translate`, `rotate` CSS properties over `transform`." "Use `transform` strings only when individual CSS transform properties do not cover the effect, such as `skew()`, `perspective()`, or order-sensitive multi-transform chains."
- Clamp: "By default, the values are not clamped"; examples always pass `extrapolateLeft: "clamp", extrapolateRight: "clamp"`.
- "When animating scale, if the output is linear, the perceived scale would be smaller the larger the scale gets. Use this option to compensate: `output: 'perceptual-scale'`".
- Multiple keyframes: "For multiple easings, pass an array with `n - 1` items".
- "Posterization. You can intentionally reduce the frame rate for artistic reason … `posterize: 3 // Only every 3rd frame is sampled`".
- Project-local additions (`RL/remotion-markup/SKILL.md`): "Keep `useCurrentFrame()` in the smallest component that needs it … otherwise unrelated descendants re-render on every frame." and "Inside a composition or scene component, get `fps` from `useVideoConfig()` for all seconds-to-frames calculations". It also defines: "`MUST` marks requirements, `SHOULD` recommendations, `MAY` optional actions, and `CAN` capabilities."
- Verified locally: `Easing.spring`, `output: 'perceptual-scale'` and `posterize` exist in the installed `remotion@4.0.549` typings (`PR/remotion/node_modules/remotion/dist/cjs/easing.d.ts` line 23, `interpolate.d.ts` lines 2 and 17).

**Sequencing and staggering** — `RP/remotion-markup/sequencing.md`, `RL/remotion-markup/timing-props.md`
- "Premounting … Always premount any `<Sequence>`!" (`<Sequence premountFor={1 * fps}>`).
- `<Series>` for back-to-back items; "Use negative offset for overlapping sequences". Inside a Sequence "`useCurrentFrame()` returns the local frame (starting from 0)".
- Most components accept `from`, `durationInFrames`, `trimBefore` directly; "If a component does not support these props, wrap it in `<Sequence>`". Project-local adds `playbackRate` and `loop` and the order of operations: "Children calling `useCurrentFrame()` get `trimBefore + (frame - from) * playbackRate`"; and "Put timing and volume directly on `<Audio>`."
- No rule on staggering beyond these primitives.

**Transitions** — `RP/remotion-markup/transitions.md`, `RP/remotion-markup/multi-scene-video.md`
- `npx remotion add @remotion/transitions`. `<TransitionSeries.Transition presentation timing>` shortens the timeline; `<TransitionSeries.Overlay>` does not. "an overlay cannot be adjacent to a transition or another overlay."
- Presentations: `fade`, `slide` (4 directions), `wipe`, `flip`, `clockWipe`. Timing: `linearTiming({durationInFrames})`, `springTiming({config: {damping: 200}, durationInFrames})`.
- Duration: "the total composition length is shorter than the sum of all sequence durations"; use `timing.getDurationInFrames({fps})`.
- "Put each substantial scene in its own component and file. Register those components as connected compositions"; "Use `<TransitionSeries>` when the scenes may have transitions."

**Motion blur** — only in `RL/remotion-markup/motion-blur.md` (absent from the plugin copy)
- "`@remotion/motion-blur` CAN blur animated content." `<HtmlInCanvasMotionBlur width height samples={8} shutterAngle={180}>`: "captures animated content at fractional frames and averages its pixels in a canvas"; "Child calls to `useCurrentFrame()` receive each sample's frame."
- "`shutterAngle` accepts values from `0` to `360` and defaults to `180` … At 30 fps, `180` gives an exposure time of `1 / 60` second." "`samples` … defaults to `8` for `<HtmlInCanvasMotionBlur>` and `16` for transition `motionBlur`"; range 1–64.
- "If an animation can be represented as a Remotion transition, you SHOULD use `<TransitionSeries.Transition>` with `motionBlur` for performance."

**Effects, light leaks, text highlights** — `RP/remotion-markup/effects.md`, `light-leaks.md`, `text-highlights.md`
- Preference order: "1. Regular HTML + CSS or other web techniques 2. An effect applied to the element directly … or by wrapping the content in `<HtmlInCanvas>`".
- `@remotion/effects` list includes `noise()`, `noiseDisplacement()`, `paper()`, `roughenEdges()`, `halftone()`, `vignette()`, `lightLeak()`, `glow()`, `dropShadow()`, `zoomBlur()`, `chromaticAberration()`, `wave()`. "These effects use WebGL2. During renders, enable WebGL with: `Config.setChromiumOpenGlRenderer('angle')`."
- Light leaks: "This only works from Remotion 4.0.500 and up." Animate `progress` 0→1; typically inside `<TransitionSeries.Overlay>`.
- `@remotion/rough-notation`: `<Highlight>`, `<Circle>`, `<Underline>`, `<StrikeThrough>`, `<CrossedOff>`, `<Box>`, `<Bracket>` with `progress` driven by `interpolate`.

**Audio, volume curves, SFX** — `RP/remotion-markup/audio.md`, `RP/remotion-markup/sfx.md`, `RL/remotion-markup/sfx.md`
- "Use `<Audio>` from `@remotion/media`". Volume: static 0–1 "Or use a callback for dynamic volume … `volume={(f) => interpolate(f, [0, 1 * fps], [0, 1], { extrapolateRight: "clamp" })}`. The value of `f` starts at 0 when the audio begins to play, not the composition frame."
- `trimBefore`/`trimAfter`, `from` directly on `<Audio>`, `muted`, `playbackRate`, `loop` with `loopVolumeCurveBehavior`, `toneFrequency` ("Pitch shifting only works during server-side rendering").
- No rule named "ducking"; the volume callback is the only mechanism described.
- SFX: plugin copy says `import { Audio } from "@remotion/sfx"`; project-local copy says "use `<Audio>` from `@remotion/media`". Both list 32 ready files at `https://remotion.media/*.wav`, including `whoosh.wav`, `whip.wav`, `page-turn.wav`, `switch.wav`, `mouse-click.wav`, `ding.wav`, `record-scratch.wav` and meme sounds (`vine-boom.wav`, `bruh.wav`…). "For more sound effects, search the internet. A good resource is https://github.com/kapishdima/soundcn/tree/main/assets."
- Voiceover (plugin copy only, `RP/remotion-markup/voiceover.md`): ElevenLabs TTS per scene into `public/voiceover/…`, then `calculateMetadata` to size the composition from audio durations.

**Lottie, Rive, 3D** — `RP/remotion-markup/lottie.md`, `3d.md`, `cropping.md`
- Lottie: `npx remotion add @remotion/lottie`; load JSON inside `delayRender()`/`continueRender()`, render `<Lottie animationData={…} />`. Nothing about driving Lottie layers or expressions.
- Rive: the only mention is `<RemotionRiveCanvas>` from `@remotion/rive` in a list of croppable components (`RP/remotion-markup/cropping.md` line 16). No usage rule.
- 3D: "You MUST wrap 3D content in `<ThreeCanvas>` … MUST have a `width` and `height` prop"; "Shaders, models etc MUST NOT animate by themselves … Using `useFrame()` from `@react-three/fiber` is forbidden."

**Media components, fonts, layout** — `RP/remotion-markup/SKILL.md`, `google-fonts.md`, `RP/remotion-create/video-layout.md`
- "Add images using the `<CanvasImage>` component." Assets in `public/`, referenced with `staticFile()`.
- Fonts: `@remotion/google-fonts` "is the recommended way"; load only needed weights and subsets.
- "You are designing a video, not a webpage." "For 1080px-wide videos, keep key text at least 80px from the sides and 100px from the top and bottom." Minimums: "Main headline: 84px; Important supporting text: 44px".
- "Use `npx remotion add` to add new packages with the right version".

**Captions** — `RP/remotion-captions/SKILL.md`, `display-captions.md`
- `Caption` JSON type; `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds})`; one `<Sequence>` per page; word highlight from `page.tokens`; `whiteSpace: "pre"`; "Put captioning logic in a separate component."

**Rendering** — `RP/remotion-render/SKILL.md`, `RP/remotion-studio/SKILL.md`
- `npx remotion render`, `npx remotion still`, and "To render several frames as images in one call, use `render --frames`: `npx remotion render [composition-id] out/frames --frames=0,30,90 --image-format=png`". Transparent video in `transparent-videos.md` (not read). No rule on CRF, codec, concurrency or `--gl` beyond the WebGL note above.
- "Visual checks: When a visual check is useful, open the Remotion Studio … You can also use Rendering to inspect one or several frames as images."

**Studio interactivity** — `RP/remotion-interactivity/SKILL.md` (first 3 KB)
- `Interactive.Div` etc. with hardcoded `name`; "Keep all CSS styles inline … no referring to constants, no object spreading, no math"; animations as inline `interpolate()` with hardcoded ranges. These rules serve editing in Remotion Studio.

**Docs lookup** — `RP/remotion-docs/SKILL.md`
- Algolia search endpoint for the docs index; "Append `.md` to any Remotion docs URL to retrieve its Markdown source". "Implement using the current documentation rather than memorized API knowledge."

**Elements** — `RL/remotion-elements/SKILL.md` (project-local only, v4.0.549)
- "An Element is a reusable video component written in React … Installing an Element copies its source code into the project." `npx remotion elements add-library <library-url>`, `npx remotion elements use`; list of libraries at `https://www.remotion.dev/elements/libraries.md` ("Requires Remotion 4.0.547 or later").

### Inferences
- The Remotion skills are written for motion graphics and Studio editing, not for character animation. A rig whose pose is a superposition of many springs with per-part lag cannot be written as inline `interpolate()` calls in `style`; for the rig core the Studio-editability rules do not apply cleanly, while the scene-level rules (premount, `@remotion/media`, transform shorthands, `perceptual-scale`, fps-derived timing) do.
- "Common mistakes" as such are not a section in these skills; the closest are the 👎 examples (non-inline values, `transform` strings), the CSS-animation ban, the unclamped-`interpolate` default, and the missing premount.
- `@remotion/sfx` in the plugin copy is stale guidance superseded by the project-local copy (the package does exist on npm at 4.0.549, see section 7).

### Gaps
- No rule in either copy covers: camera moves as such (only `scale`/`translate` examples), `@remotion/noise`, `@remotion/paths` (e.g. `interpolatePath`, `evolvePath`), `@remotion/shapes`, Rive state machines, or lip-sync. Whether the Remotion docs cover them was not looked up.
- `RP/remotion-interactivity/SKILL.md` was read only to byte 3000; `timeline-structure.md` referenced by the local copy was not opened.
- `html-in-canvas.md` was only grepped. Whether `<HtmlInCanvasMotionBlur>` renders in this container is unknown: PLAN.md records that `@remotion/effects` (WebGL2) produced an empty image here with both `--gl=angle` and `--gl=swangle` (`PR/PLAN.md` lines 570–573). `motion-blur.md` describes pixel averaging "in a canvas" and does not say whether WebGL or a special Chrome capability is required.

---

## 4. Other installed skills that mention animation, video, character, lip-sync, sound

### Takeaway
None of them contains rig or motion craft. They offer scripting/storyboard structure, Shorts retention rules, sound-licensing guidance, image-prompt craft, and connectors to paid generators. Several are constrained by the project's hard rule against generated imagery for factual content and by the rule not to spend credits without consent.

### Cited findings
- **social-media-skills `scripting-and-storyboarding`** (`SM/scripting-and-storyboarding/SKILL.md`): SCENE framework. "Columns: audio + visual: the two-column AV script with [VO]/[SFX]/[Action] tags; if the visual isn't written, it will be improvised; no 'me talking' twice in a row." "Envision every beat: the cheapest board that answers 'what's on screen' — shot table → stick figures → AI previz frames". "Edit on paper first: table read with a stopwatch". Runtime math "~130–150 wpm". Offers the project a pre-animation shot table with an explicit [Action] column for the host's gestures.
- **`youtube-shorts`** (`SM/youtube-shorts/SKILL.md`): "Shorts have no thumbnail and no click … The algorithm watches Viewed vs Swiped Away above all, then retention." Retention Ladder: "Stop (0–3s): … on-screen text + striking first frame, readable on mute. Target ~75%+ viewed"; "Hold (~70%+ avg % viewed): one idea, relentless pacing, burned-in captions, an intentional loop"; "Angle (information gain) … the Anti-Repetitive AI suppresses recycled formats". Length "bimodal — <30s for completion, ~50–60s for total views". (The skill itself marks these numbers "verify-quarterly"; they are the skill's claims, not verified here.)
- **`short-form-video-script`** (`SM/short-form-video-script/SKILL.md`): WATCH framework; "win the first 3 seconds, arc with open loops, write for sound-off and sound-on, cash the hook's promise, and hold the loop". Output includes "beat/shot direction".
- **`ai-music-and-sound`** (`SM/ai-music-and-sound/SKILL.md`): SCORE framework. "Choose the safest licensed source: ElevenLabs Music/SFX (cleanest, licensed-from-day-one) or a stock library (Epidemic/Artlist/Soundstripe) over Suno/Udio; paid tier for commercial rights." "Orchestrate the sound design: SFX/whoosh/riser/stinger on the cuts (often matters more than the track for short-form)." "Content ID can claim even AI audio → keep the license + document human input".
- **`ai-voiceover`** (`SM/ai-voiceover/SKILL.md`): "80% script + direction, 20% tool"; "Most AI VO sounds robotic because people feed it eye-written copy and accept the default read"; "social plays on mute — so the VO supports captions".
- **`ai-video`, `kling`, `heygen`, `veo-3`, `luma`, `runway`, `synthesia`** (`SM/ai-video/SKILL.md` etc.): routers and prompt briefs for generative video and avatars. `ai-video`: "There is no single best AI video tool — only a best tool per job." `heygen`: avatars "lose at spontaneity, personality, and parasocial warmth". `kling`: multi-shot (up to 6 connected cuts) and "Motion Control (transfer motion from a reference video to another subject)", "image-to-video".
- **`kling-ai` plugin** (`…/d9941d90-877f-4972-ab4d-00ffe5b57c4e/skills/kling-ai/SKILL.md`, `kling-ai-generate-video/SKILL.md`): remote MCP `https://kling.ai/mcp/plugin` with `text_to_video`, `image_to_video`, `motion_control`, reusable subjects ("Elements") and a motion library; "one user-confirmed remote video generation". The MCP server is listed as requiring authentication in this session, so it is not usable now.
- **`image-generation`** (`…/e0d0aa6c-b9a4-4b6d-b858-e86805c838d4/skills/image-generation/SKILL.md`, 19.5 KB): model-agnostic prompt craft. "Describe a scene in coherent prose. Do not list keywords." Relevant for generating extra host poses, hand shapes or a part sheet from the approved drawing (the "pozy rysowane jako plan B" in the earlier report).
- **`fruit-drama-episode`** (`…/fruit-drama-episode/skills/fruit-drama-episode/SKILL.md`): the owner's other pipeline (Higgsfield Seedance + ElevenLabs voice changer). Acting rules that transfer: "Every line in the prompt = ACTION + strong EMOTION + line"; "Every clip needs camera movement (push-in, snap zoom, whip pan, tracking). Never a static two-shot for 12 s"; "Quote credit costs before spending; never ship anything unchecked."
- **`pov-history-episode`** (27 files): era card + Pattern Set method for AI-generated POV history; shows the owner's standard for sourcing and for measured pattern sets. No rig content.
- **`gemini-agy-research`** and project `gemini-review`: Gemini via `agy` as a second reviewer that "hears the soundtrack and sees motion". Needs the owner's computer attached.
- **`algorithmic-art`** (p5.js, seeded randomness), **`canvas-design`** (static PNG/PDF posters), **`slack-gif-creator`** (PIL-based GIF frames, 10–30 fps; has an easing/validator toolkit in its `core/`, not opened): no character-rig content; `algorithmic-art` could supply seeded background textures.
- **`talking-head-and-piece-to-camera`**: coaching for a real human on camera; not applicable to a drawn host except its "kick the first 3 seconds" point.
- **`humanizer`** (`…/8522bbee-…/SKILL.md`): text only; matched the search because of the word "sound".

### Inferences
- Constraint: `PR/AGENTS.md` says "No generated video or generated images for factual content … Generated art is allowed only for a thumbnail or cover that shows no facts", and `PR/CLAUDE.md` says "Żadnego generowanego wideo do treści faktograficznych" and "Nie wydawaj kredytów użytkownika (ElevenLabs, Higgsfield, Replicate) bez jego wyraźnej zgody". A drawn host is not factual content, so generating additional host poses or animating the host from the approved still (Kling `image_to_video` / `motion_control`, Higgsfield) is not excluded by the letter of those rules, but it needs the owner's explicit consent per call and an AI-disclosure decision. This reading is mine; the rules do not address the host explicitly.
- PLAN.md line 649 says "Higgsfield nie jest używany w tym projekcie. Muzyka i efekty: ElevenLabs", which narrows the practical options further.

### Gaps
- Reference files under `SM/*/references/` were not opened; summaries rest on the SKILL.md heads.
- `SM/captions-and-clipping`, `capcut`, `descript`, `veo-3`, `luma`, `runway`, `suno`, `thumbnail-design` were not opened.

---

## 5. The project's own review procedure

### Takeaway
`review-video` defines a frame-and-numbers review with a hard gate from `studio.watch`; `gemini-review` adds a second reviewer that can hear and see motion. Neither has a motion-quality rubric or a lip-sync measurement.

### Cited findings — `RL/review-video/SKILL.md`, `RL/gemini-review/SKILL.md`, `PR/CLAUDE.md`
- "You cannot play video. You can read frames, timings and audio levels. Never say you 'watched' a video; say which sheets and numbers you looked at."
- Material: `.venv/bin/python -m studio.watch episodes/<slug>/output/final_short_draft.mp4`, read `output/watch/report.md` and every `sheet_NN.jpg`; "For a moment that matters … run again with `--fps 6` on a trimmed copy".
- Gate (exit code 1): "a shot (cut to cut) over 6 s, a frozen stretch, integrated loudness outside -14 ± 2 LUFS or a true peak above -1 dBTP. A failed gate means the film is not shown to the owner".
- Checks in order: first 2 seconds ("a real object or footage is on screen and something moves. No title card, no logo"), sync of cues to words, annotations, stillness, variety, legibility ("nothing sits in the bottom 420 px or the right 140 px"), honesty, sound ("effects clearly under the voice").
- Machine-made tells: "Every shot is a slow zoom on a stock photo, at the same pace"; "Cuts at regular intervals instead of on the sentence"; "Captions as the only motion"; "Decoration with no information: particles, glows, generic 'science' backgrounds".
- Report format: "time, what is wrong, the fix (which field of `script.json` or which component)".
- `gemini-review`: prompt asks Gemini as "a senior Shorts editor" for MM:SS issues by layer (`picture|caption|voice|music|sfx|edit|story`) and "retention risk 1-10 for each 5-second window"; "Gemini's notes are opinions to check, not facts".
- `PR/CLAUDE.md`: "Po każdej zmianie wizualnej wyrenderuj klatki i obejrzyj je narzędziem Read." and "Przed kodem Remotion sprawdź API w Context7. Wszystkie pakiety Remotion w tej samej, przypiętej wersji."
- No `PR/skills/` directory exists. `PR/.claude/agents/gemini.md` is the only agent file.

### Inferences
- The review skill was written for the photo/footage edit. Its sampling (contact sheets, optionally 6 fps) cannot show whether an arm arc, an overshoot or a viseme lands on the right frame at 30 fps; the motion-reel strips (`--strip a:b:8`) and the animation-studio 10 fps `tile=4x3` strip address exactly that.

---

## 6. Gap list: what the current character code does not do that the skills prescribe

Files compared: `PR/remotion/src/toon/traced/TracedHost.tsx`, `PR/remotion/src/toon/rig/motion.ts`, `PR/remotion/src/toon/rig/HostRigTest.tsx`, `PR/tools/trace_host.py` (all read in full); `HostRig.tsx` (first 60 lines + `HostPose` type), `RigCheck.tsx` (first 12 lines).

### Takeaway
The biggest gap is inside the project's own code: `TracedHost` silently ignores five pose channels that `motion.ts` computes and `HostRigTest` keys (eye direction, brows, head turn, both hand shapes), so the traced host cannot act with its face or hands. Against the skills, the rig lacks continuous (blended, loudness-scaled) lip-sync, automatic performance layers (seeded blinks, phrase nods, noise idle, eye drift, secondary follow-through), motion blur, sound on gesture hits, data-driven timing, and a scored motion critique with A/V sync measurement. On the Remotion side it breaks several markup rules (audio import, premount, transform string, fps-derived timing).

### Cited findings

**A. Pose channels computed but not drawn (code fact, not a skill rule)**
- `HostPose` declares `look`, `brow`, `turn`, `lShape`, `rShape` (`PR/remotion/src/toon/rig/HostRig.tsx`, type `HostPose`). `poseAt` animates all of them (`PR/remotion/src/toon/rig/motion.ts`: `NUM` includes `'turn'`; the "pairs" loop handles `look` and `brow`; the discrete loop sets `lShape`/`rShape`). `HostRigTest.tsx` keys them in almost every `Key` (e.g. `rShape: 'point'`, `look: [8, -14]`, `brow: [-16, -4]`, `turn: -0.25`).
- `TracedHost.tsx` reads only: `armsFront`, `blink`, `bodyDy`, `head`, `headDx`, `headDy`, `lUpper/lFore/lHand`, `rUpper/rFore/rHand`, `mouth`, `torso` (verified with `grep -o "pose\.[a-zA-Z]+"`). `look`, `brow`, `turn`, `lShape`, `rShape` are never referenced. `FaceOverlay` draws only eyelids and the mouth patch; `Arm` has no hand-shape swap.
- Consequence against the skills: animation-studio's "Eyes carry the emotion: look toward whatever just happened … wide on surprise" (`AS/references/visual-style.md`) and "Expressions are parameters" (`AS/references/custom-characters.md`) are unmet; so is motion-reel's rig state with `lookX, lookY, brow, browUp, happy` (`MR/references/examples/vector_rig.js`). The "point" at the temple and "open hands" gestures in `HostRigTest` render with whatever hand the drawing has.

**B. Lip-sync**
- Current: Rhubarb cues, one discrete mouth drawing per cue, hard switch at the cue boundary, picture leads sound by 2 frames (`motion.ts` `mouthAt`; `TracedHost.tsx` `mouthPath(pose.mouth)`).
- Prescribed: "blend visemes over +/-40 ms (coarticulation) and scale mouth height by the envelope" with a 100 Hz mouth-open envelope from the processed voice (`MR/references/voiceover.md`); "neighbouring sounds blend, which reads far better than hard switching" (`MR/references/examples/lipsync_rig.js`); mouth as continuous `{open, wide}` driven by loudness (`AS/references/custom-characters.md`).
- Not done: no amplitude envelope, no blending between shapes, no continuous open/wide parameters.
- The cue list is pasted into the component as a literal array ("Rhubarb Lip Sync 1.14.0 output for audio/host_test.wav", `HostRigTest.tsx`); there is no tool in `PR/tools/` that produces it and `rhubarb` is not on PATH (section 7).

**C. Single source of truth for timing**
- Prescribed: "Single source of truth. Never time a sound or an animation by hand in two places." (`AS/SKILL.md`); "List every accent in `HITS` … so sound can't drift from picture" (`MR/SKILL.md`); "Units are beats … Seconds are derived" (`MR/references/shotlist.md`).
- Current: gesture key frames are typed by hand from a comment ("word starts (frames): Okay 20, think 34, tadpoles 41 …", `HostRigTest.tsx`), blink frames are a hand list (`BLINKS = [10, 62, 104, 153, 186]`), `AUDIO_START = 20` is a constant, the talking window is `4.55 * fps` typed from the cue list. Nothing is derived from word timestamps or from `timeline.json`.

**D. Performance layers that the skills generate automatically**
- Blinks: prescribed "seeded blinks every 2.2-4.5 s (fast close, slower open)" (`MR/references/examples/performance.js`), "blink at scattered times" (`AS/references/visual-style.md`). Current: manual per-shot list; the blink curve itself (2 closing / 1 closed / 4 opening) is in line with the asymmetric shape.
- Phrase-onset head nod: prescribed `nod(t)` "at every phrase onset: characters punctuate with the head, not just the mouth" (`MR/references/examples/lipsync_rig.js`). Current: head moves only where a `Key` sets `head`.
- Idle: prescribed value-noise yaw/pitch/roll plus noise eye drift (`performance.js` `headAt`, `lookX`, `lookY`). Current `alive()` is two pure sines (`Math.sin(frame / 14)`, `Math.sin(frame / 37 + 1.3)`), i.e. strictly periodic (≈ 2.9 s and ≈ 7.7 s at 30 fps), and has no eye movement (and could not show it, see A).
- Secondary motion / follow-through: prescribed hair lag from "the head's motion now minus 0.1 / 0.2 s ago" (`performance.js`), hair as locks with sway (`vector_rig.js`), `wobbly` spring preset for "jelly, secondary motion" (`MR/assets/lib/motion.js`). Current: per-part lag exists for the arm chain and head (`LAG`: head −3, forearm +2, hand +4 frames), which covers overlap in the limbs; but `head` and `body` are each one flat traced part (`<Flat name="head" />`, `<Flat name="body" />`), so hair, goggles/strap, collar and jacket cannot trail.
- Head turn: prescribed 2.5-D ellipsoid projection so "features slide, the far cheek compresses and the layers parallax" (`vector_rig.js`). Current: head is translated and rotated in plane only; `turn` is computed and discarded (A).
- Squash and stretch: prescribed on flight/landing with a decaying spring and "crouch before every jump" (`AS/references/visual-style.md`); `wobble` for "squash-and-settle" (`MR/assets/lib/motion.js`). Current: a single 6% squash on the entry pop-up (`sy` in `HostRigTest.tsx`) and a 16 px anticipation dip (`poseAt`); no squash on gesture settles.

**E. Motion blur and frame rate**
- Prescribed: motion-reel renders "60 fps with sub-frame motion blur" (16 samples, shutter 0.5) and scores "blur where things move fast" (`MR/SKILL.md`, `MR/prompts/critique-pass.txt`); project-local Remotion rule offers `<HtmlInCanvasMotionBlur>` (`RL/remotion-markup/motion-blur.md`).
- Current: 30 fps, no blur (`Root.tsx` compositions at `fps={30}`; no blur component in the four files). Arm moves use a stiff spring (`stiffness: 190, damping: 13, mass: 0.7`), so large angular steps per frame are likely.
- Alternative the Remotion skill offers for a deliberate cartoon look: `posterize` in `interpolate()` (`RP/remotion-markup/timing.md`). Not used.

**F. Sound on the character**
- Prescribed: every visual accent gets a sound (`MR/scripts/sfx.mjs` header; critique: "every accent has a sound, the mix breathes"); "SFX/whoosh/riser/stinger on the cuts (often matters more than the track for short-form)" (`SM/ai-music-and-sound/SKILL.md`); ready whoosh/whip/pop-type files (`RL/remotion-markup/sfx.md`); "never put a big hit on top of a spoken word" (`AS/SKILL.md`).
- Current: `HostRigTest` plays the voice file only; no SFX on the entry pop or gestures, no music bed. PLAN.md lists "Etap 4 dźwięk (muzyka z przyciszaniem, efekty, LUFS)" as not done (`PR/PLAN.md` line 527).

**G. Remotion markup rules broken or ignored in `HostRigTest.tsx` / `motion.ts`**
| Rule (source) | Current code |
|---|---|
| "Add video and audio using `<Video>` and `<Audio>` from `@remotion/media`" (`RP/remotion-markup/SKILL.md`, `audio.md`) | `import {… Audio, Img …} from 'remotion'`; `@remotion/media@4.0.549` is installed but no single-quoted import of it was found anywhere in `PR/remotion/src` (41 imports, all from `'remotion'`) |
| "Always premount any `<Sequence>`!" (`RP/remotion-markup/sequencing.md`); "Put timing and volume directly on `<Audio>`" (`RL/remotion-markup/timing-props.md`) | `<Sequence from={AUDIO_START}><Audio …/></Sequence>` with no `premountFor` |
| "Use `scale`, `translate`, `rotate` CSS properties over `transform`" (`RP/remotion-markup/SKILL.md`) | `transform: \`scale(${2 - sy}, ${sy})\`` on the host wrapper; SVG `transform="translate(…) rotate(…)"` attributes inside `TracedHost` (SVG attributes are outside what the rule discusses) |
| "Add images using the `<CanvasImage>` component" (`RP/remotion-markup/SKILL.md`) | `<Img src={staticFile('assets/bg/study.jpg')} … />` |
| "get `fps` from `useVideoConfig()` for all seconds-to-frames calculations" (`RL/remotion-markup/SKILL.md`) | `LAG` in frames, blink table in frames, `alive()` in `frame / 14`, `Key.f` in frames, anticipation window `(frame - (key.f - 5)) / 6`: all assume 30 fps |
| "Use `Easing.bezier()` and `Easing.spring()` to customize timing" via `interpolate()` (`RP/remotion-markup/SKILL.md`, `timing.md`) | standalone `spring({frame, fps, config})` throughout `motion.ts` and for the entry; brows/eyes use a hand-rolled linear ramp `Math.min(1, Math.max(0, …))` |
| "use `output: 'perceptual-scale'`" for scale (`timing.md`) | not applicable yet (no animated zoom on the host shot); relevant once a camera push is added |
| "Keep `useCurrentFrame()` in the smallest component that needs it" (`RL/remotion-markup/SKILL.md`) | `useCurrentFrame()` at the top of `HostRigTest`, which also renders the static background and audio |
| "Put each substantial scene in its own component and file. Register … as connected compositions" (`RP/remotion-markup/multi-scene-video.md`) | `HostRigTest` is registered as its own composition (`Root.tsx` line 15); compliant for a test; no `TransitionSeries` integration yet and `@remotion/transitions` is not installed |

**H. Rules the current code already follows**
- Determinism: no `Math.random`/`Date.now` in `PR/remotion/src` (grep returned nothing); pose is a pure function of frame. Matches `MR/SKILL.md` render contract and `AS/SKILL.md` "Determinism".
- Anticipation before big moves (`antic` flag), overshoot and settle (underdamped spring, then `soft` critically damped returns), overlap in the arm chain (`LAG`), asymmetric blink, moving hold: present in `motion.ts`, consistent with the motion-quality criterion "anticipation, overshoot, overlap, arcs, weight" (`MR/prompts/critique-pass.txt`).
- Interrupted moves: `poseAt` chains springs so a new key starts from the current value; same intent as `springKeys` "interrupting a move mid-flight stays physically right" (`MR/assets/lib/motion.js`), though the project multiplies remaining distance by each spring rather than superposing steps.
- Fidelity check against the reference exists: `RigCheck.tsx` ("Frame 0: rig | reference. Frame 1: reference at 50% over the rig. Frames 2+: pose sheet"), in the spirit of `cast` / model sheet.
- Safe area: the host's face sits at roughly y ≈ 675 px and feet near y = 1770 px in a 1920 frame (computed from `H = 1380`, `top = 1920 − H − 150`, eye line at 351/1700). Face inside, ground in the bottom band, consistent with "Put ground, tables or floors in the bottom 22%, never text" (`AS/references/visual-style.md`).

**I. Process gaps**
- Model sheet for expressions before animating: prescribed (`MR/SKILL.md` step 4; `AS` `cast` with 6 expressions; "Test in isolation first"). Current `RigCheck` pose sheet covers arm poses and four mouths; an expression sheet (eyes/brows/hands) cannot exist until A is fixed.
- Scored critique: prescribed 3 rounds, six 1–10 scores, "worst three" with concrete fixes, exit at all ≥ 8 (`MR/prompts/critique-pass.txt`). Current `review-video` has a pass/fail gate on shot length, stillness and loudness only.
- Motion strips and phone-size sheets: prescribed (`MR/SKILL.md` step 6; `AS/references/review-and-gotchas.md`). Not part of `studio.watch` as described in `review-video`.
- A/V sync measurement: prescribed ±20 ms sound / ±1 frame picture (`AS` `verify`; `MR` `sync.py`). Current: lip-sync lead is a fixed constant (2 frames) and is not measured against the rendered file.
- Shot list signed off before animation, with a motion column (`MR/references/shotlist.md`; `SM/scripting-and-storyboarding` AV script). The project has a `shots[]` contract (task list: "Etap 2: kontrakt shots[]" completed); whether it carries host gesture directions was not checked.

**J. `tools/trace_host.py`**
- Cut lines, joints, eye and mouth positions are hand-measured pixel constants in two files (`ARM_L_SEAM`, `CHIN` in `trace_host.py`; `ARM_L`, `ARM_R`, `EYES`, mouth ellipse `cx={292} cy={484}` in `TracedHost.tsx`). motion-reel's cut-out example does the same ("Coordinates below are portrait pixels; film.js uses the same numbers") and says to "find yours on a zoomed, gridded crop first" (`MR/references/examples/rig_split.py`), so this matches practice in the installed skill; but it duplicates numbers across Python and TSX, against the single-source rule (C).
- Only four parts are cut (`ORDER = ['body', 'armL', 'armR', 'head']`). No separate hands, hair, eyes, brows or mouth layers, and no clean plate behind removed features. `rig_split.py` shows the method for that: mask the feature, grow into its outline, "inpaint the hole (Telea) for the clean plate". The project instead paints flat skin-colour patches over eyes and mouth (`FaceOverlay`: `<ellipse … fill={SKIN} />`), which assumes uniform skin colour under the features.
- The occluded part of the left sleeve is restored by a rule (`grow: 0.5`, `edge: -92`), not drawn; the earlier report's "Arkusz części i wypełnianie tego, co zasłonięte" heading (`PR/reports/Budowa postaci metody i stack.md` line 49) covers the same topic.
- The declared dependency is `pip install vtracer pillow numpy`; `vtracer` imports in system `python3` but not in `PR/.venv` (section 7).

### Inferences
- Finding A probably explains more of a "lifeless" impression than any missing skill rule: the test animation was authored with eye darts, brow raises, head turns and hand shapes that never reach the screen. This is inferred from code; no frame was rendered for this note.
- Whether the agent "consulted" a skill cannot be determined from files. Evidence of use: PLAN.md Etap 3 names "skille `remotion-markup`, `remotion-captions`; API sprawdzone w Context7" (`PR/PLAN.md` line 688), the project-local skills are committed, and `LightLeak.tsx` cites PLAN section 10. Evidence of non-use for the character work: nothing in the four character files, PLAN.md or the two reports references `animation-studio` or `motion-reel`, and none of their specific techniques (±40 ms viseme blend, envelope-scaled mouth, seeded blinks, phrase nods, clean-plate split) appears in the code.
- The motion-blur gap may be partly intentional or blocked: PLAN.md Etap 3 lists "`@remotion/motion-blur` przy szybkich ruchach" as planned (`PR/PLAN.md` line 691) and the audit notes its absence (line 637).

### Gaps
- `HostRig.tsx` beyond line 60 (including `mouthPath` and `NEUTRAL`) and `PR/remotion/src/toon/v2/*` were not read; an older rig there may implement eyes/brows/hands that the traced host dropped.
- No render was made, so no claim here is about how frames look; all are about what the code does.
- The two earlier reports were scanned by heading only; overlap between their recommendations and the skills' rules was not mapped line by line.

---

## 7. Tools, packages and assets the skills expect, and what is present

### Takeaway
The machine already satisfies animation-studio's requirements. motion-reel needs Playwright in the project, which conflicts with a project rule. All Remotion add-on packages the skills name exist on npm at 4.0.549; only four `@remotion/*` runtime packages are declared in `package.json`. Rhubarb is not installed, and `vtracer` is missing from the project venv.

### Cited findings

**Present on this machine** (checked with `which`, `node -v`, imports)
- `node` v22.23.5 (`/opt/node22/bin/node`), `ffmpeg` (`/usr/bin/ffmpeg`), Google Chrome (`/usr/bin/google-chrome`), `uv` (`/root/.local/bin/uv`), `espeak-ng` (`/usr/bin/espeak-ng`), Playwright browser builds under `/opt/pw-browsers/` (`chromium-1243`, `chromium_headless_shell-1243`), OpenCV 5.1.0 and Pillow in system `python3`, `vtracer` importable in system `python3`.
- `PR/remotion/package.json` dependencies: `remotion`, `@remotion/cli`, `@remotion/captions`, `@remotion/fonts`, `@remotion/media` (all 4.0.549), `@fontsource/{caveat,inter,inter-tight,source-serif-4}`, React 18.3.1.
- Present in `PR/remotion/node_modules/@remotion/` without being declared in `package.json` (transitive, all 4.0.549 where checked): `effects`, `paths`, `elevenlabs`, `openai-whisper`, `player`, `media-utils`, `web-renderer`, `zod-types`.
- `PR/remotion/remotion.config.*` sets only `Config.setVideoImageFormat('jpeg')` and `Config.setOverwriteOutput(true)`.

**Missing**
| Needed by | Item | Status |
|---|---|---|
| `HostRigTest.tsx` cue data ("Rhubarb Lip Sync 1.14.0") | `rhubarb` binary | not on PATH; no wrapper script in `PR/tools/` (only `trace_host.py`) |
| `PR/tools/trace_host.py` | `vtracer` (pip) | `ModuleNotFoundError` in `PR/.venv`; imports in system `python3` |
| `RP/…/transitions.md`, `multi-scene-video.md`, `RL/…/motion-blur.md` (transition blur) | `@remotion/transitions` | not installed; `npx remotion add @remotion/transitions` |
| `RL/remotion-markup/motion-blur.md` | `@remotion/motion-blur` (`HtmlInCanvasMotionBlur`) | not installed |
| `RP/…/text-highlights.md` | `@remotion/rough-notation` | not installed |
| `RP/…/effects.md`, `light-leaks.md` | `@remotion/effects` as a declared dependency + `Config.setChromiumOpenGlRenderer('angle')` | package present only transitively; PLAN.md records that its effects render empty in this container (`PR/PLAN.md` lines 570–573); project uses CSS/SVG substitutes (`Grain.tsx`, `LightLeak.tsx`) |
| `RP/…/lottie.md` | `@remotion/lottie` | not installed; no Lottie asset in the project (not searched exhaustively) |
| `RP/…/3d.md` | `@remotion/three` (+ `three`, `@react-three/fiber`) | not installed |
| `RP/…/google-fonts.md` | `@remotion/google-fonts` | not installed; project uses `@fontsource/*` + `@remotion/fonts` instead |
| `RP/…/cropping.md` (mention only) | `@remotion/rive` (+ `@rive-app/canvas`, latest 2.59.0 on npm) | not installed; no `.riv` asset |
| `RP/remotion-markup/sfx.md` (stale) | `@remotion/sfx` | exists on npm at 4.0.549; the project-local rule says to use `@remotion/media` instead |
| `RL/remotion-markup/sfx.md` | files at `https://remotion.media/*.wav` | host reachability from this container not tested (project network is allow-listed, `PR/CLAUDE.md`) |
| `MR/SKILL.md` setup | `playwright` npm package in the project (`npm i -D playwright && npx playwright install chromium`) | not in `PR/remotion/node_modules`; `PR/CLAUDE.md` forbids `playwright install` ("Nie uruchamiaj `playwright install`") |
| `MR/SKILL.md` 3-D path | `three`, `opentype.js` | not installed |
| `MR/scripts/*.py` | `librosa`, `soundfile`, `scipy`, `matplotlib`; for lyrics/alignment `torch`, `torchaudio`, `demucs`, `faster-whisper` (~3.5 GB models) | installed on first `uv run`; not present now (not checked individually) |
| `MR/references/voiceover.md` | `motion-reel-voice` plugin (ElevenLabs MCP tools `quota`, `voices`, `tts`, `transcribe`, forced alignment) | not installed (no `mcp__plugin_motion-reel-voice_*` tools in this session) |
| `AS/SKILL.md` | a natural TTS (`say`, piper, kokoro) | only `espeak-ng` found |
| `…/kling-ai/SKILL.md` | authenticated Kling MCP | server requires authentication in this session |

**npm availability at the pinned version** (`npm view @remotion/<pkg>@4.0.549 version`, all returned `4.0.549`): `transitions`, `motion-blur`, `rough-notation`, `lottie`, `three`, `noise`, `shapes`, `paths`, `rive`, `sfx`, `google-fonts`, `effects`, `animation-utils`.

**Exact install commands the skills give** (not run)
- `npx remotion add @remotion/transitions` — `RP/remotion-markup/transitions.md`
- `bunx remotion add @remotion/motion-blur` (npm equivalent `npx remotion add @remotion/motion-blur`) — `RL/remotion-markup/motion-blur.md`
- `npx remotion add @remotion/effects` — `RP/remotion-markup/effects.md`
- `bunx remotion add @remotion/rough-notation` — `RP/remotion-markup/text-highlights.md`
- `npx remotion add @remotion/lottie`, `npx remotion add @remotion/three`, `npx remotion add @remotion/google-fonts`, `npx remotion add @remotion/captions`, `npx remotion add @remotion/media` — respective rule files
- `uv run --with opencv-python-headless --with pillow <film>/assets/rig.py` — `MR/references/examples/rig_split.py`
- `pip install vtracer pillow numpy` — `PR/tools/trace_host.py` docstring

### Inferences
- animation-studio could be scaffolded and run here today without installing anything (Node 22, ffmpeg, Chrome present); it would be a separate film folder, outside the Remotion pipeline and outside PLAN.md's contracts.
- motion-reel's renderer cannot be used as documented without either installing Playwright (against `PR/CLAUDE.md`) or pointing it at `/opt/pw-browsers`; its pure-JS parts (`assets/lib/motion.js`, `references/examples/performance.js`, `scripts/sfx.mjs`) and `rig_split.py` do not need Playwright.
- `@remotion/paths` (already in `node_modules`) and `@remotion/noise` (on npm) are the two Remotion packages most relevant to a skinned SVG rig and a noise-driven idle, yet no installed skill file documents them; using them means reading the Remotion docs via `RP/remotion-docs/SKILL.md` or Context7.

### Gaps
- Whether `remotion.media`, `github.com/kapishdima/soundcn` or `lottiefiles.com` are on the project's network allow-list was not checked (PLAN.md section 5 not read).
- Rhubarb's install path for this container (binary release host, licence) was not looked up.
- Whether `<HtmlInCanvasMotionBlur>` works with the project's headless-shell Chromium build 1243 is untested.
