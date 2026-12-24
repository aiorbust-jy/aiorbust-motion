"""Edits 23-26: drop the reels in as their own segments, with their own audio, between scenes.
The voiceover pauses for each insert, so the narration under every scene keeps its timing.
Usage: python inserts.py <base.mp4> <out.mp4>"""
import os, subprocess, sys
import build

EX = r"C:\example test\veo talking"
CAR = r"C:\lucy\output\videos\r6_car_long__blur__happy_wan__v1.mp4"
VEO = os.path.join(EX, "66 worst thing about my job - veo31lite - robe - neutral", "talking 15s.mp4")
OMNI = os.path.join(EX, "66 worst thing about my job - omni12", "talking 15s.mp4")
# (insert after this scene id, or None = cold open, source, start, end)
AG = os.path.join(build.HERE, "clips", "agfull2.mp4")   # edit 22: the rest of the agent run, after s34 (no voice over it)
INS = [(None, CAR, 0, 6.40), ("s34", AG, 11.9, 30.0), ("s42", OMNI, 0, 15.04), ("s43", VEO, 0, 15.0), ("s44", CAR, 0, 36.04)]

base, out = sys.argv[1], sys.argv[2]
build.prepare()
P, _ = build.plan()
ends, t = {}, 0
for c, _ in P:
    t += round(c.dur * build.FPS) / build.FPS
    ends[c.id] = t
cuts = sorted([0.0 if a is None else ends[a] for a, *_ in INS])
inputs, fl, seq = ["-i", base], [], []
for k, (a, src, s, e) in enumerate(INS):
    i = len([x for x in inputs if x == "-i"])
    inputs += ["-ss", str(s), "-to", str(e), "-i", src]
    d = e - s
    if src == AG:   # a full-screen recording with no audio track: as is, over silence
        inputs += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        fl.append(f"[{i}:v]fps={build.FPS},format=yuv420p,setsar=1[iv{k}];[{i + 1}:a]anull[ia{k}]")
        continue
    fl.append(f"[{i}:v]split[f{k}][g{k}];[g{k}]scale=1920:-2,crop=1920:1080,boxblur=40:4,eq=brightness=-0.25[bg{k}];"
              f"[f{k}]scale=-2:1080[fg{k}];[bg{k}][fg{k}]overlay=(W-w)/2:0,fps={build.FPS},format=yuv420p,setsar=1[iv{k}];"
              f"[{i}:a]loudnorm=I=-22:TP=-1.5,aformat=sample_rates=44100:channel_layouts=stereo,"
              f"afade=t=in:d=0.05,afade=t=out:st={d - 0.2:.3f}:d=0.2[ia{k}]")
# main video in pieces between the cut points
bounds = [0.0] + [x for x in cuts if x > 0] + [None]
piece = {}
for j in range(len(bounds) - 1):
    s, e = bounds[j], bounds[j + 1]
    tr = f"start={s:.4f}" + (f":end={e:.4f}" if e else "")
    fl.append(f"[0:v]trim={tr},setpts=PTS-STARTPTS[mv{j}];[0:a]atrim={tr},asetpts=PTS-STARTPTS[ma{j}]")
    piece[s] = j
order = []
for j in range(len(bounds) - 1):
    s = bounds[j]
    for k, (a, *_r) in enumerate(INS):
        if (0.0 if a is None else ends[a]) == s:
            order.append(f"[iv{k}][ia{k}]")
    order.append(f"[mv{j}][ma{j}]")
fl.append("".join(order) + f"concat=n={len(order)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", out], check=True)
print(out)
