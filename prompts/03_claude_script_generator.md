# PROMPT 3: CLAUDE JSON SCRIPT GENERATOR

Read `prompts/02_claude_human_voice_profile.md` and follow every rule strictly.

Using ONLY the provided `FACT SHEET`, write a completely original, high-retention English script:
- For **Shorts (`--format short`)**: 8–10 blocks (~140–160 words total, ~55–65 seconds).
- For **Long-Form (`--format long`)**: 120–180 blocks (~2,500–3,200 words total, ~18–22 minutes), with clear `chapter` titles every 3–4 minutes.

## Output Rules
Return **ONLY** a valid JSON array matching `schemas/script_schema.json` (no markdown fences, no commentary before or after):

```json
[
  {
    "block_id": 1,
    "chapter": "Cold Open",
    "narration": "Spoken English text...",
    "tone_note": "deadpan | nerdy_excitement | conversational | skeptical | dramatic_pause",
    "visual_source": "wikimedia_photo | pubmed_highlight | remotion_chart | stock_broll | cutout_png | nasa_svs | talking_head",
    "source_target": "URL for pubmed_highlight/nasa_svs, 'wikimedia:query', 'pexels:query', or 'bar_comparison:LabelA=10,LabelB=100' / 'line_chart:1998=6000,2026=50'",
    "highlight_quote": "Exact phrase to highlight in yellow if visual_source is pubmed_highlight, else null",
    "on_screen_text": "Short punchy overlay (max 5 words) or null",
    "sfx_cue": "whoosh | pop | bass_hit | null"
  }
]
```

## Input Fact Sheet
[PASTE FACT SHEET HERE]
