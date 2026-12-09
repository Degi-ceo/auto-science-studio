# AGENTS.md — Auto-Science Studio Multi-Agent Architecture

## Core Mission
Produce original, high-retention popular science videos (18–25 min YouTube Long-form + 60s YouTube Shorts) for a US/UK English-speaking audience, modeled structurally and visually after `@doktorztiktoka`, using a strict **Clean Room** workflow.

## Strict Clean Room Rule
- **NEVER** translate Polish scripts 1:1.
- Extract ONLY verifiable scientific facts, study citations, numbers, retention hooks, and public-domain visual assets.
- Rewrite narration from scratch in natural, conversational US/UK English using `prompts/02_claude_human_voice_profile.md`.

## Agent Division of Labor
1. **Gemini (Research & Clean Room Extractor)**
   - Input: Reference YouTube video URL + peer-reviewed papers.
   - Output: `fact_sheet.md` (raw facts, US/UK localization, retention blueprint, NASA SVS / Wikimedia / PubMed source URLs).
   - Prompt: `prompts/01_gemini_clean_room_extractor.md`

2. **Claude (Human-Voice Scriptwriter)**
   - Input: `fact_sheet.md` + `prompts/02_claude_human_voice_profile.md`.
   - Output: Validated `input/script.json` adhering strictly to `schemas/script_schema.json`.
   - Prompt: `prompts/03_claude_script_generator.md`

3. **Python Pipeline (`src/`)**
   - `src/validate_script.py`: Enforces schema rules before downloading or rendering.
   - `src/1_fetch_assets.py`: Downloads Wikimedia CC images, generates PNG stickers with 4px white borders (`rembg` + `Pillow`), captures scientific paper screenshots with yellow highlighter (`Playwright`), fetches NASA SVS clips, and downloads Pexels stock B-roll.
   - `src/2_align_audio.py`: Maps `input/voiceover.mp3` word-level timestamps (`faster-whisper`) to `build/timeline.json` (with automatic WPM fallback for silent visual previews).
   - `src/3_generate_sfx_and_mix.py`: Ensures `whoosh.wav`, `pop.wav`, and `bass_hit.wav` exist (synthesizing procedural WAVs if missing).
   - `src/4_export_fcpxml.py`: Exports `output/timeline.fcpxml` for DaVinci Resolve / Premiere Pro manual polish.

4. **Remotion Video Engine (`remotion/`)**
   - Renders `1080x1920` (`ScienceShort`) or `1920x1080` (`ScienceLong`) MP4 directly from `build/timeline.json` and `assets/`.
