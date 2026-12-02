"""Text-only timing cut of the free intro video, in the AI Went Viral style.

One card per section start and per talking point, held for its planned share of the
section's minutes, with a running clock and progress bar. For judging pacing, not to publish.

    python intro-video/build_timing.py        # writes intro-video/intro-timing.mp4
"""
import html, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("OUTLINE_DIR", r"C:iorbust-ofm-guide")  # folder holding build_intro.py and fill_intro.py
sys.path.insert(0, ROOT)
import build_intro, fill_intro  # noqa: E402

KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", ".claude", "skills", "aiorbust-video", "kit"))
WORK = os.path.join(ROOT, "intro-video", "work")
OUT = os.path.join(ROOT, "intro-video", "intro-timing.mp4")
CHROME = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if os.path.exists(p))
FPS, CHAPTER_S, FADE = 10, 4, 0.5
esc = html.escape


def mmss(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


CSS = """
#root { padding: 0; }
.wrap { position: absolute; left: 140px; right: 140px; top: 110px; bottom: 170px; display: flex; flex-direction: column; justify-content: center; }
.foot { position: absolute; z-index: 5; left: 0; right: 0; bottom: 0; height: 120px; border-top: 2px solid var(--line); background: var(--surface);
        display: flex; align-items: center; padding: 0 60px 0 300px; gap: 28px; font-size: 34px; }
.foot .sec { color: var(--text); font-weight: 600; } .foot .of { margin-left: auto; color: var(--muted); }
.when { font-size: 40px; color: var(--muted); margin-bottom: 34px; }
.when b { color: var(--accent); font-weight: 600; text-shadow: var(--tglow); }
h2 { font-size: 84px; } p.note { color: var(--text); margin-top: 44px; line-height: 1.38; max-width: 1640px; }
#row { display: flex; align-items: center; gap: 80px; }
#n { width: 300px; height: 300px; font-size: 180px; border-radius: 52px; flex: none; }
h1 { font-size: 150px; } .sub { font-size: 44px; margin-top: 30px; line-height: 1.3; }
"""


def page(body, foot):
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>{CSS}</style></head>
<body><div id="root"><div class="light" style="left:-420px;top:-420px"></div>{body}<div class="foot">{foot}</div></div></body></html>"""


def note_size(text):
    w = len(text.split())
    return 46 if w <= 30 else 42 if w <= 50 else 38 if w <= 70 else 34


def cards():
    at, n = 0.0, len(build_intro.SECTIONS)
    for i, (title, mins, pts, screen, held) in enumerate(build_intro.SECTIONS, 1):
        total = mins * 60
        start = at
        foot = (f'<span class="mono muted">Section {i}/{n}</span><span class="sec">{esc(title)}</span>'
                f'<span class="of mono">{mmss(start)} to {mmss(start + total)}</span>')
        body = (f'<div class="wrap"><div id="row"><div class="tile" id="n">{i}</div><div>'
                f'<div class="eyebrow">{mmss(start)} to {mmss(start + total)} &middot; {mins} min &middot; {len(pts)} points</div>'
                f'<h1 class="display">{esc(title)}</h1>'
                f'<div class="sub muted">On screen: {esc(screen)}</div></div></div></div>')
        yield page(body, foot), CHAPTER_S
        each = (total - CHAPTER_S) / len(pts)
        for j, p in enumerate(pts, 1):
            s0 = start + CHAPTER_S + (j - 1) * each
            text = fill_intro.FILL[f"{i}.{j}"][0]
            pfoot = foot.replace(f'<span class="of mono">', f'<span class="of mono">Point {j}/{len(pts)} &middot; ', 1)
            body = (f'<div class="wrap"><div class="when mono"><b>{i}.{j}</b> &nbsp;{mmss(s0)} to {mmss(s0 + each)} &middot; {round(each)}s</div>'
                    f'<h2 class="display">{esc(p[0])}</h2><p class="note" style="font-size:{note_size(text)}px">{esc(text)}</p></div>')
            yield page(body, pfoot), each
        at += total


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd[:3])}...\n{r.stderr[-2000:]}")


def main():
    if not os.path.exists(os.path.join(KIT, "brand.css")):
        sys.exit("Set KIT_DIR to the video kit's .claude/skills/youtube-video/kit folder.")
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    for f in ("brand.css", "geist.woff2", "geist-mono.woff2"):
        shutil.copy(os.path.join(KIT, f), WORK)
    segs, total = [], 0.0
    for k, (doc, dur) in enumerate(cards()):
        h, png, mp4 = (os.path.join(WORK, f"c{k:03d}.{e}") for e in ("html", "png", "mp4"))
        open(h, "w", encoding="utf8").write(doc)
        run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
             "--window-size=1920,1080", "--virtual-time-budget=3000", f"--screenshot={png}", "file:///" + h.replace("\\", "/")])
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png,
             "-vf", f"fade=in:st=0:d={FADE},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
             "-r", str(FPS), mp4])
        segs.append(mp4)
        total += dur
        print(f"\r{k + 1} cards, {mmss(total)}", end="", flush=True)
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.basename(s)}'\n" for s in segs))
    joined = os.path.join(WORK, "joined.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    font = "C\\:/Windows/Fonts/consolab.ttf"
    vf = (f"[0:v][1:v]overlay=x='-W+W*t/{total:.3f}':y=H-124:shortest=1[v];"
          f"[v]drawtext=fontfile='{font}':text='%{{eif\\:trunc(t/60)\\:d}}\\:%{{eif\\:mod(t\\,60)\\:d\\:2}}':x=60:y=h-88:fontsize=44:fontcolor=0x2bff74")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-f", "lavfi", "-i", f"color=c=0x2bff74:s=1920x4:r={FPS}",
         "-filter_complex", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", OUT])
    print(f"\n{OUT}  {mmss(total)}")


if __name__ == "__main__":
    main()
