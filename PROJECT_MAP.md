# PROJECT_MAP.md — Repository Structure

```text
auto-science-studio/
├── AGENTS.md                           # Multi-agent orchestration & Clean Room rules
├── PROJECT_MAP.md                      # File-by-file architecture map
├── CHANNEL_BLUEPRINT_DOKTOR.md         # Full analysis of @doktorztiktoka's format, visuals, pacing & 5 content pillars
├── README.md                           # Installation, API keys, and CLI usage guide
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variables template
├── build_video.py                      # Main CLI entrypoint
│
├── prompts/
│   ├── 01_gemini_clean_room_extractor.md
│   ├── 02_claude_human_voice_profile.md
│   ├── 03_claude_script_generator.md
│   └── 04_claude_code_maintenance.md
│
├── schemas/
│   └── script_schema.json              # JSON validation schema for script blocks
│
├── sample_projects/
│   ├── axolotl_short_60s/              # Ready-to-run 60s Short (1968 Head Transplant & 32B Genome)
│   ├── roman_telescope_long/           # NASA Nancy Grace Roman Space Telescope Clean Room pack
│   └── li_ion_fires_long/              # Li-Ion Battery Fires & Thermal Runaway Clean Room pack
│
├── input/
│   ├── script.json                     # Active script consumed by build_video.py
│   └── README_INPUT.txt                # Guide for voiceover.mp3, talking_head.mp4, bg_music.mp3
│
├── src/
│   ├── config.py                       # Paths, Dark Slate (#0B151E) palette, resolution presets
│   ├── validate_script.py              # Schema & asset reference validator
│   ├── 1_fetch_assets.py               # Wikimedia, rembg stickers, Playwright highlighter, NASA SVS, Pexels
│   ├── 2_align_audio.py                # faster-whisper word-level sync + silent preview fallback
│   ├── 3_generate_sfx_and_mix.py       # Procedural SFX generator (whoosh, pop, bass_hit)
│   └── 4_export_fcpxml.py              # DaVinci Resolve / Premiere Pro XML timeline exporter
│
└── remotion/
    ├── package.json
    ├── tsconfig.json
    ├── remotion.config.ts
    └── src/
        ├── index.ts
        ├── Root.tsx
        ├── types.ts
        ├── MainComposition.tsx
        └── components/
            ├── BlurredMotionBg.tsx
            ├── FramedCard.tsx
            ├── StickerCutout.tsx
            ├── DataChart.tsx
            ├── ChapterTitle.tsx
            ├── ShortCaptions.tsx
            └── TalkingHeadPiP.tsx
```
