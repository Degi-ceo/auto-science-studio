---
name: review-video
description: Review a rendered episode the way an editor would. Use after every render, when the user asks how a video looks, whether it feels like AI slop, or what to fix in the edit, and before telling the user a video is ready.
---

# Reviewing a rendered video

You cannot play video. You can read frames, timings and audio levels. Never say you "watched" a
video; say which sheets and numbers you looked at.

## 1. Get the material

```
.venv/bin/python -m studio.watch episodes/<slug>/output/final_short_draft.mp4
```

Read `output/watch/report.md`, then every `sheet_NN.jpg` with the Read tool (each tile carries its
time). For a moment that matters (a cut, an annotation, the first two seconds) run again with
`--fps 6` on a trimmed copy, or render exact frames with `build_video.py --stills t1,t2`.
Compare against `timeline.json`: block boundaries, cue times, caption pages.

The report ends with a **Gate** section and the command exits with code 1 when it fails:
a shot (cut to cut) over 6 s, a frozen stretch, integrated loudness outside -14 ± 2 LUFS or a
true peak above -1 dBTP. A failed gate means the film is not shown to the owner; fix it first.
The cut list measures hard cuts only, so a long shot with annotations or a punch-in can still be fine
in the edit; say so explicitly in the review if you accept it.

## 2. What to check, in this order

1. First 2 seconds: a real object or footage is on screen and something moves. No title card, no logo.
2. Sync: each annotation, headline, number and video cut lands on the word it belongs to
   (cue `at_ms` against the caption word on the same tile).
3. Annotations point at the thing they name. On video the subject moves: check the tile at the cue
   time and one second later.
4. Stillness: nothing in "stretches where the picture does not change" except quote cards under 4 s.
5. Variety: no two neighbouring blocks with the same visual type and layout; at least one block of
   real footage and one drawn scene per short when the material exists.
6. Legibility at phone size: captions never cover the subject, a headline never overlaps a label,
   nothing sits in the bottom 420 px or the right 140 px, no text is clipped at the frame edge.
7. Honesty: every photo, figure and clip shows its source; drawn scenes say "Schematic"; nothing
   on screen claims more than the block's claims.
8. Sound: voice present for the whole length, no silent seconds inside the narration, effects
   clearly under the voice.

## 3. What makes an edit read as machine-made

- Every shot is a slow zoom on a stock photo, at the same pace.
- Cuts at regular intervals instead of on the sentence.
- Captions as the only motion.
- Pictures that illustrate a noun ("brain") instead of showing the evidence (the figure, the
  animal, the lab clip).
- Decoration with no information: particles, glows, generic "science" backgrounds.
- Generated footage of animals or experiments. Do not use it for anything factual.

## 4. Report

List findings as: time, what is wrong, the fix (which field of `script.json` or which component).
Fix what is yours to fix, re-render the affected stills, and only then show the user.
