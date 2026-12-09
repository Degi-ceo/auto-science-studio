# Auto-Science Studio (Python + WhisperX/Faster-Whisper + Remotion)

End-to-end automated pipeline for generating popular science YouTube Long-Form (`1920x1080`) and Shorts (`1080x1920`) videos in the visual and narrative style analyzed in `CHANNEL_BLUEPRINT_DOKTOR.md`.

## 1. Quick Installation (WSL2 / Linux / macOS / Windows)

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**
- **FFmpeg** installed on system PATH (`sudo apt install ffmpeg` or `brew install ffmpeg`)

### Step A: Install Python Dependencies & Playwright Browser
```bash
python -m venv .venv
source .venv/bin/activate        # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

### Step B: Install Remotion Dependencies
```bash
cd remotion
npm install
cd ..
```

### Step C: Configure Environment Variables
```bash
cp .env.example .env
# Edit .env and add your PEXELS_API_KEY (free at https://www.pexels.com/api/)
```

---

## 2. Running Your First 60s Short (Pre-Loaded Axolotl Pilot)

The folder `input/script.json` is already pre-loaded with the 10-block **1968 Axolotl Head Transplant** Short!

1. **Optional — Add Voiceover Audio:**
   - Generate an MP3 of `sample_projects/axolotl_short_60s/voiceover_script.txt` (via ElevenLabs or your microphone) and save it as `input/voiceover.mp3`.
   - *Note:* Even if you skip this step, `build_video.py` automatically estimates word timings so you can render a silent visual preview immediately!

2. **Run the Single-Command Build:**
   ```bash
   python build_video.py --format short
   ```

3. **Outputs Created:**
   - `assets/` — Downloaded Wikimedia photos, `rembg` white-outlined PNG stickers, highlighted *Science*/*Nature* screenshots, and synthesized SFX.
   - `build/timeline.json` — Word-synced master timeline.
   - `output/final_short.mp4` — Ready-to-upload 1080x1920 MP4 video.
   - `output/timeline.fcpxml` — Importable timeline for DaVinci Resolve / Premiere Pro if you want to add manual memes or talking-head footage.

---

## 3. Producing a Brand-New Episode from Any Reference Video

1. **Extract Clean Room Facts (Gemini):**
   Use `prompts/01_gemini_clean_room_extractor.md` with any reference YouTube link to produce `fact_sheet.md`.
2. **Generate Human-Voice JSON Script (Claude):**
   Feed `fact_sheet.md` + `prompts/02_claude_human_voice_profile.md` + `prompts/03_claude_script_generator.md` into Claude and save the JSON output to `input/script.json`.
3. **Record / Generate Audio:**
   Save narration as `input/voiceover.mp3` (and optional camera recording as `input/talking_head.mp4` and ambient loop as `input/bg_music.mp3`).
4. **Build Video:**
   ```bash
   python build_video.py --format long
   ```
