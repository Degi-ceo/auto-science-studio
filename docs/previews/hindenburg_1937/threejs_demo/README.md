# Three.js demo: 3D schematics inside the Hindenburg newsreel film

**Round 2 (full mix):** six 3D shots between the newsreel (`hindenburg_mix_3d.mp4`, 152 s, same voice and sound):

| film frames | shot | narration | source of what is shown |
|---|---|---|---|
| 201-268 | `cameras` (scenes2.js) | 2: four newsreel crews | claim: Pathé, Movietone, Hearst, Paramount; positions not to scale |
| 519-648 | `route` | 4: storms, over Manhattan | claims: thunderstorms at Lakehurst, course over Manhattan; coast `coast.json` from `studio/data/land-50m.json` (Natural Earth) |
| 986-1061 | `fin` (scene.js) | 6: fabric flutter | claim: fabric ahead of the upper fin |
| 2112-2222 | `people` | 12: sixty-two | claim: 97 on board (36 + 61), 35 died (13 + 22) |
| 2767-2858 | `cells` | 15: static, hydrogen | claim: 16 gas cells, hydrogen |
| 3258-3340 | `cameras_end` | 18: four cameras | claim: no newsreel camera was filming the airship when the fire started |


Two drawn shots of `hindenburg_1937` (the flat `profile` schematics) replaced by 3D ones made with Three.js r181
(MIT, the same version as the Three.js MCP connector), in the newsreel world's colours (`worlds/newsreel.json`
`flat.profile`): ink on paper, red only for the cells and the flutter mark, labelled SCHEMATIC.

- `flutter` (film frames 986-1061): push in on the top of the hull ahead of the upper fin; the fabric ripples, a red ring marks it.
- `cells` (frames 2767-2858): slow orbit of the hull in cutaway; the 16 gas cells fill red, bow to stern.

Rebuild (fonts `Inter-Bold.otf`, `Inter-Regular.otf` and `npm install three@0.181.0` next to the files,
`python3 -m http.server 8765` in this folder):

    node render.js fin 76 24 fr_fin "Fabric ahead of the upper fin" "seen to flutter, 7:25 p.m."
    node render.js cells 92 24 fr_cells "16 gas cells" "all filled with hydrogen"

then grain (`noise=alls=6:allf=t`) and overlay onto `film_draft.mp4` at those frames; the sound is untouched.
`studio.watch` on the result: pass (63 shots, longest 5.5 s, -14.0 LUFS, TP -2.0).
Not in the pipeline yet: a `threejs` shot type would need a contract change (PLAN §10) and the owner's go-ahead.
