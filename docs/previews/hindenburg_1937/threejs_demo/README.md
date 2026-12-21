# Three.js demo: 3D schematics inside the Hindenburg newsreel film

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
