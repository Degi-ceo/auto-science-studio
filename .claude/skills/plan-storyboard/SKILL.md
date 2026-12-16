---
name: plan-storyboard
description: Plan a chapter's storyboard.json from its script, with real material and checked timing. Use when a chapter has a script but no storyboard, when the user asks to plan, draft or re-plan the edit of a chapter, or before the first render of a new episode.
---

# Planning a chapter's storyboard

The storyboard says what is on screen at every second and why (PLAN.md 4.1a). All editing
decisions are made in Python and end up in `timeline.json`; the compiler
(`studio/storyboard.py: check()` + `compile_timeline()`) is the judge. Work in this order and do not
skip a step.

## 1. Find real material (`studio.find_assets`)

The script says what the film is about; the material shows it. Look for every person, place,
object and document the chapter names.

```
.venv/bin/python -m studio.find_assets "Carolus Clusius portrait"                   # Wikimedia Commons
.venv/bin/python -m studio.find_assets "tulip still life" --source met              # The Met, CC0 only
.venv/bin/python -m studio.find_assets "tulip field" --source pexels --video --orientation landscape
```

- Each result line ends in `source: {"type": ..., "target": ...}`: paste it into a cast element
  (`print`, `footage`, `cutout`).
- Which sources an episode may use is set by its domain (`visual_policy.providers`):
  - science: Wikimedia, Europe PMC, DOI, manual. No stock (`allow_stock_broll: false`).
  - history: the same, plus the Met.
  - essay: the same, plus the Met and Pexels.
  
  `build_video.py --stage validate` refuses a source the domain does not allow.
- Pexels needs `PEXELS_API_KEY` in `.env`. Without it the command stops with instructions. Never
  put the key in chat or code.
- Stock footage (Pexels) is mood and context, never evidence: it may not illustrate a claim.
- Only the hosts in PLAN.md section 5 are reachable. If a host is blocked, ask the user; do not
  look for a way round it.

## 2. Draft the plan (`studio.draft_storyboard`)

```
.venv/bin/python -m studio.draft_storyboard --episode tulips --chapter ch01_bulb --world modern_dossier --draft --out /tmp/draft.json
.venv/bin/python -m studio.draft_storyboard --episode tulips --chapter ch01_bulb --world modern_dossier --overwrite
```

- `--draft` uses estimated word times. Without it, the recorded voice is aligned (cached).
- It never overwrites an existing `storyboard.json` without `--overwrite`. Use `--out` to compare.
- What the draft gives you:
  - beats of 3.5–5.5 s, each with its question, job, anchor and why;
  - zones that vary from beat to beat;
  - a title card or a pull every 15–20 s;
  - claims as quote cards, charts or tallies;
  - names, years and key words as labels.
- It then repairs itself (at most 5 rounds) until the compiler reports 0 errors, or it exits non-zero
  with the errors left.
- The draft is a skeleton, not the film. It has text only: no prints, no footage, no cutouts.

## 3. Direct the edit (you, the agent)

Read the draft beat by beat against the script and decide as an editor:

1. Replace weak labels with real material from step 1. A label like "prettiest" is a placeholder;
   the painting of the flower is the shot.
2. Make every beat's `question` the one the viewer really has at that moment, and make the `job`
   match it (identify / prove / consequence / question / mood).
3. Evidence on screen for every claim:
   - a print with a `mark` or `stamp` where the words point at it;
   - a quote card only where the source's own words matter.
4. Movement follows the story. A `push` goes where the words point; a `pull` gives context. No
   effect without a `why` a viewer would recognise.
5. The first 2 seconds show a real thing, and something moves in them.

## 4. Check, then build

```
.venv/bin/python build_video.py --episode tulips --chapter ch01_bulb --draft --offline --stage validate
.venv/bin/python build_video.py --episode tulips --chapter ch01_bulb --draft --offline --stage timeline
.venv/bin/python build_video.py --episode tulips --chapter ch01_bulb --draft --offline --stage timeline --format short_9x16
.venv/bin/python build_video.py --episode tulips --chapter ch01_bulb --draft --animatic
.venv/bin/python build_video.py --episode tulips --chapter ch01_bulb --draft --stills 2,6.4,30
```

- Every compiler error names the beat, the time and a fix ("try layout zone ..."). Apply the fix;
  never loosen a rule.
- Read the stills with the Read tool. After a full render, follow the `review-video` skill before
  showing anything to the user.
