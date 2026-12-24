"""Cut Jason's screen recordings into clean, private-safe full-screen clips for build.py.

Every clip: OBS windows trimmed, Windows taskbar + Chrome tab strip cropped, file dialogs cut, Gmail never shown
(terminal-only crop), long waits sped up. Output: clips/*.mp4, 1920x1080, 30 fps, no audio.
"""
import os, subprocess, sys
A = r"C:\ai casting\agent analsyis"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "clips")
BG = "0x0b0b0b"
# browser page area: below the tab strip + address bar, above the taskbar
APP = "crop=1920:915:0:105,scale=1920:-2,pad=1920:1080:0:(oh-ih)/2:color=" + BG
# the Claude Code terminal window body (same window position in every recording)
TERM = "crop=1476:710:114:230,scale=1920:-2,pad=1920:1080:0:(oh-ih)/2:color=" + BG
TERM15 = "crop=1476:710:124:220,scale=1920:-2,pad=1920:1080:0:(oh-ih)/2:color=" + BG

# edit 22: the whole browser window as recorded (tab strip + address bar kept), profile picture blurred, taskbar cropped
FULLB = ("split[a][b];[b]crop=56:52:1818:53,boxblur=12:3[bl];[a][bl]overlay=1818:53,crop=1920:1032:0:0,"
         "pad=1920:1080:0:24:color=" + BG)

def seg(src, a, b, vf, speed=1.0):
    return (os.path.join(A, src) if not os.path.isabs(src) else src, a, b, vf, speed)

CLIPS = {
    # edit 12: the analysis report
    "an": [seg("2026-12-13 00-20-10.mp4", 0, 64.5, APP)],
    # edit 13: face variations
    "facevar": [seg("2026-12-13 10-21-48.mp4", 0.7, 9.5, APP, 0.6)],
    # edit 14: our influencer: face grid -> face_74 full size (before the Save-as dialog)
    "ourface": [seg("2026-12-13 21-26-10.mp4", 0, 9.6, APP)],
    # edit 15: download finishing (terminal only - Gmail behind it), the shell line with the user path blurred
    "dl": [seg("2026-12-12 23-44-58.mp4", 1.3, 14.3, TERM15 + ",split[a][b];[b]crop=1880:130:40:595,boxblur=14:3[bl];[a][bl]overlay=40:595:enable='gte(t,1.2)'")],
    # edit 16: previs result
    "previsrun": [seg("2026-12-13 22-11-26.mp4", 2.7, 20.7, APP)],
    # edit 17 + 18: body type: face_74 opened, the influencer card with face + body running, then the results
    "body": [seg("2026-12-14 00-12-46.mp4", 34, 38, APP), seg("2026-12-14 00-12-46.mp4", 160, 183, APP, 2.0),
             seg("2026-12-14 00-25-51.mp4", 1.4, 15.6, APP, 1.4)],
    # edit 19: the final reel - terminal prompt (no Gmail), then the Recreator (file dialogs 32.5-47 cut)
    "promptterm": [seg("2026-12-14 00-33-35.mp4", 0, 14.5, TERM)],
    "inputs": [seg("2026-12-14 00-33-35.mp4", 15, 32.3, APP), seg("2026-12-14 00-33-35.mp4", 47.5, 66, APP)],
    "gen": [seg("2026-12-14 00-33-35.mp4", 66, 93, APP, 2.0)],
    # edit 20: Claude in Chrome driving the Recreator by itself
    "askterm": [seg("2026-12-13 21-55-30.mp4", 55, 82, TERM, 4.0)],
    "agfull1": [seg("2026-12-13 21-55-30.mp4", 96, 126, FULLB, 2.0)],
    "agfull2": [seg("2026-12-13 21-55-30.mp4", 274, 364, FULLB, 3.0)],
    "agent": [seg("2026-12-13 21-55-30.mp4", 90, 100, APP, 2.0), seg("2026-12-13 21-55-30.mp4", 274, 364, APP, 4.5)],
}

def build(name, segs):
    out = os.path.join(OUT, name + ".mp4")
    if os.path.exists(out) and "--force" not in sys.argv:
        return out
    parts = []
    for i, (src, a, b, vf, sp) in enumerate(segs):
        p = os.path.join(OUT, f"_{name}_{i}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src, "-an",
                        "-vf", f"{vf},setpts=PTS/{sp},fps=30", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", p], check=True)
        parts.append(p)
    lst = os.path.join(OUT, f"_{name}.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    for p in parts + [lst]:
        os.remove(p)
    return out

for n, s in CLIPS.items():
    if len(sys.argv) > 1 and sys.argv[1] not in ("--force",) and n not in sys.argv[1:]:
        continue
    o = build(n, s)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", o], capture_output=True, text=True).stdout.strip()
    print(n, d)
