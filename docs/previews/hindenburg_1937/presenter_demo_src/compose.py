import json, subprocess
from pathlib import Path
D = Path("/tmp/claude-0/s/275706764271/scratchpad/pdemo")
SRC = "/home/user/auto-science-studio/episodes/hindenburg_1937/output/final_blackfiles_draft.mp4"
END = 71.30
shots = json.load(open(D / "shots.json"))
inp = ["-t", str(END), "-i", SRC]
fc, last = [], "0:v"
for i, s in enumerate(shots, 1):
    inp += ["-i", str(D / f"{s['id']}.mp4")]
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS+{s['start']}/TB[o{i}]")
    fc.append(f"[{last}][o{i}]overlay=eof_action=repeat:enable='between(t,{s['start']},{s['end'] + 0.03})'[v{i}]")
    last = f"v{i}"
fc.append(f"[{last}]ass={D / 'caps.ass'},fade=t=out:st={END - 0.5}:d=0.5[vout]")
fc.append(f"[0:a]afade=t=out:st={END - 0.6}:d=0.6[aout]")
cmd = ["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
       "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(END),
       str(D / "presenter_demo.mp4")]
subprocess.run(cmd, check=True)
print("ok")
