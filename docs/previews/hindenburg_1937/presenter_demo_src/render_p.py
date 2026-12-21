# render the presenter shots full length, graded like the film, one mp4 each
import sys, json, zlib, shutil
sys.path.insert(0, "/home/user/auto-science-studio")
from pathlib import Path
from PIL import Image
from studio.blender import threejs, pipeline
OUT = Path("/tmp/claude-0/s/275706764271/scratchpad/pdemo")
SHOTS = json.load(open(OUT / "shots.json"))
world = pipeline.load_world("newsreel"); size = (1280, 720)
vig = pipeline._vignette(size, world["post"]["vignette"]); stamp = pipeline.draft_stamp(size, "DRAFT")
only = sys.argv[1:] or [s["id"] for s in SHOTS]
for s in SHOTS:
    if s["id"] not in only: continue
    frames = round((s["end"] - s["start"]) * 24)
    raw, gr = OUT / "raw" / s["id"], OUT / "graded" / s["id"]
    for d in (raw, gr): shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    beats = [b - s["start"] for b in s["beats"]]
    threejs.render(s["scene"], frames, 24, size, raw, beats, "SCHEMATIC")
    for f in range(frames):
        pipeline.grade(Image.open(raw / f"{f:05d}.png"), world, zlib.crc32(f"{s['id']}:{f}".encode()), vig, None, 0, stamp).save(gr / f"{f:05d}.png", compress_level=1)
    pipeline.encode(gr, 24, OUT / f"{s['id']}.mp4")
    print(s["id"], frames, flush=True)
