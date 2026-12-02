"""Silent, text-only cut of an outline at its planned length, in the Aiorbust style. For judging pacing.

Reads SECTIONS (title, minutes, points, on-screen, held) from build_intro.py and the filled notes
from fill_intro.py in OUTLINE_DIR. Each card arrives with a short push-in and fade, then holds for
its share of the section. A glowing wire runs along the bottom with a dot travelling the whole length.

    OUTLINE_DIR=C:\\aiorbust-ofm-guide python tools/outline-video/build_timing.py
"""
import html, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("OUTLINE_DIR", r"C:\aiorbust-ofm-guide")
sys.path.insert(0, ROOT)
import build_intro, fill_intro  # noqa: E402

KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", ".claude", "skills", "aiorbust-video", "kit"))
WORK = os.path.join(ROOT, "intro-video", "work-aiorbust")
OUT = os.path.join(ROOT, "intro-video", "intro-timing-aiorbust.mp4")
CHROME = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if os.path.exists(p))
FPS, CHAPTER_S, MOVE_S = 30, 5, 2.5      # MOVE_S: length of each card's arrival (push-in + fade)
esc = html.escape


def mmss(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


CSS = """
.mark { position: absolute; top: 56px; left: 70px; }
.where { position: absolute; top: 66px; right: 80px; font-size: 30px; color: var(--muted); }
.where b { color: #fff; font-weight: 700; }
.ch { position: absolute; left: 150px; right: 150px; top: 0; bottom: 160px; display: flex; align-items: center; gap: 90px; }
.ch .glass { position: relative; width: 320px; height: 320px; display: grid; place-items: center; flex: none; border-radius: 40px; }
.ch .glass .num { font-size: 170px; }
.eb { font-size: 34px; color: var(--flame-to); font-weight: 600; margin-bottom: 26px; }
.ch h1 { font-size: 132px; }
.ch .on-screen { font-size: 42px; margin-top: 30px; line-height: 1.3; max-width: 1150px; }
.ch .chips { display: flex; gap: 18px; margin-top: 44px; }
.pt { position: absolute; left: 150px; right: 150px; top: 200px; bottom: 190px; padding: 56px 70px; display: flex; flex-direction: column; justify-content: center; }
.pt .eb { margin-bottom: 22px; }
.pt h2 { font-size: 76px; }
.pt p { margin-top: 34px; line-height: 1.4; color: rgb(255 255 255 / .9); }
.rail { position: absolute; top: 150px; left: 150px; right: 150px; height: 20px; }
.clockpad { position: absolute; left: 70px; bottom: 34px; width: 200px; height: 60px; }
"""


def page(body, where, rail=""):
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>{CSS}</style></head>
<body><div id="root"><div class="ground"></div>
<div class="mark logo"><img src="logo.png" width="48" height="48"><span style="font-size:30px">Aiorbust</span></div>
<div class="where mono">{where}</div>{rail}{body}</div></body></html>"""


def rail(n, cur):
    """A wire across the top with one dot per point; the current one lit and larger."""
    w = 1620
    xs = [10 + i * (w - 20) / max(n - 1, 1) for i in range(n)]
    dots = "".join(f'<circle class="dot" cx="{x:.0f}" cy="10" r="{13 if i == cur else 6}" '
                   f'style="{"" if i <= cur else "opacity:.35"}"/>' for i, x in enumerate(xs))
    done = xs[cur]
    return (f'<svg class="rail" viewBox="0 0 {w} 20" style="overflow:visible">'
            f'<path class="wire" style="opacity:.3" d="M 10 10 L {w - 10} 10"/>'
            f'<path class="wire" d="M 10 10 L {done:.0f} 10"/>{dots}</svg>')


def note_size(text):
    w = len(text.split())
    return 44 if w <= 30 else 40 if w <= 50 else 36 if w <= 70 else 34


def cards():
    at, n = 0.0, len(build_intro.SECTIONS)
    for i, (title, mins, pts, screen, held) in enumerate(build_intro.SECTIONS, 1):
        total, start = mins * 60, at
        where = f"CHAPTER <b>{i:02d}</b> / {n}"
        body = (f'<div class="ch"><div class="glass on"><span class="num">{i:02d}</span></div><div>'
                f'<div class="eb mono">{mmss(start)} to {mmss(start + total)}</div>'
                f'<h1 class="display">{esc(title)}</h1>'
                f'<div class="on-screen muted">On screen: {esc(screen)}</div>'
                f'<div class="chips"><span class="chip">{mins} min</span><span class="chip">{len(pts)} points</span></div>'
                f'</div></div>')
        yield page(body, where), CHAPTER_S
        each = (total - CHAPTER_S) / len(pts)
        for j, p in enumerate(pts, 1):
            s0 = start + CHAPTER_S + (j - 1) * each
            text = fill_intro.FILL[f"{i}.{j}"][0]
            body = (f'<div class="glass pt"><div class="eb mono">{i}.{j} &nbsp;&middot;&nbsp; {mmss(s0)} to {mmss(s0 + each)} &nbsp;&middot;&nbsp; {round(each)}s</div>'
                    f'<h2 class="display">{esc(p[0])}</h2><p style="font-size:{note_size(text)}px">{esc(text)}</p></div>')
            yield page(body, f"{esc(title).upper()} &nbsp;<b>{j}</b> / {len(pts)}", rail(len(pts), j - 1)), each
        at += total


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd[:4]))}...\n{r.stderr[-2000:]}")


def segment(png, dur, mp4):
    """Arrival: push in from 106% to 100% and fade up over MOVE_S, then hold the still."""
    move = min(MOVE_S, dur)
    frames = round(move * FPS)
    arrive = mp4 + ".a.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{move:.3f}", "-i", png,
         "-vf", (f"scale=3840:-1,zoompan=z='1.06-0.06*(1-pow(1-on/{frames},3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                 f":d=1:s=1920x1080:fps={FPS},fade=in:st=0:d=0.6,format=yuv420p"),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), arrive])
    if dur - move < 0.05:
        os.replace(arrive, mp4)
        return
    hold = mp4 + ".h.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur - move:.3f}", "-i", png,
         "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "18", "-r", str(FPS), hold])
    lst = mp4 + ".txt"
    open(lst, "w").write(f"file '{os.path.basename(arrive)}'\nfile '{os.path.basename(hold)}'\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mp4])
    for f in (arrive, hold, lst):
        os.remove(f)


def main():
    if not os.path.exists(os.path.join(KIT, "brand.css")):
        sys.exit(f"Kit not found at {KIT}")
    # Resumable: a card whose page is unchanged and whose clip finished is reused. FRESH=1 starts over.
    if os.environ.get("FRESH"):
        shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)
    for f in os.listdir(WORK):
        if f.endswith((".a.mp4", ".h.mp4", ".mp4.txt")):     # pieces of a card that was interrupted
            os.remove(os.path.join(WORK, f))
    for f in ("brand.css", "inter.woff2", "geist-mono.woff2", "logo.png"):
        shutil.copy(os.path.join(KIT, f), WORK)
    segs, total = [], 0.0
    only = int(os.environ.get("ONLY", "0"))           # ONLY=n builds just the first n cards, for a quick look
    for k, (doc, dur) in enumerate(cards()):
        if only and k >= only:
            break
        h, png, mp4 = (os.path.join(WORK, f"c{k:03d}.{e}") for e in ("html", "png", "mp4"))
        same = os.path.exists(h) and open(h, encoding="utf8").read() == doc
        if same and os.path.exists(mp4 + ".ok"):
            segs.append(mp4)
            total += dur
            continue
        open(h, "w", encoding="utf8").write(doc)
        run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
             "--window-size=1920,1080", "--virtual-time-budget=3000", f"--screenshot={png}", "file:///" + h.replace("\\", "/")])
        segment(png, dur, mp4)
        open(mp4 + ".ok", "w").close()
        segs.append(mp4)
        total += dur
        print(f"\r{k + 1} cards, {mmss(total)}", end="", flush=True)
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.basename(s)}'\n" for s in segs))
    joined = os.path.join(WORK, "joined.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    # the carry-through element: a dim wire along the bottom, a lit wire growing over it, a dot at its tip, the clock
    font = "C\\:/Windows/Fonts/consolab.ttf"
    x0, x1, y = 300, 1850, 1018
    span = x1 - x0
    vf = (f"[0:v]drawbox=x={x0}:y={y}:w={span}:h=3:color=0xffd2a3@0.25:t=fill[b];"
          f"[3:v][1:v]overlay=x='-W+W*t/{total:.3f}':y=0:shortest=1[line];"
          f"[b][line]overlay=x={x0}:y={y}:shortest=1[c];"
          f"[c][2:v]overlay=x='{x0}+{span}*t/{total:.3f}-11':y={y - 10}:shortest=1[d];"
          f"[d]drawtext=fontfile='{font}':text='%{{eif\\:trunc(t/60)\\:d}}\\:%{{eif\\:mod(t\\,60)\\:d\\:2}}'"
          f":x=110:y={y - 22}:fontsize=46:fontcolor=0xf89722")
    dot = os.path.join(WORK, "dot.png")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         "color=c=black@0:s=24x24,format=rgba,geq=r=255:g=243:b=230:a='255*exp(-((X-11.5)^2+(Y-11.5)^2)/40)'", "-frames:v", "1", dot])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined,
         "-f", "lavfi", "-i", f"color=c=0xffb066:s={span}x3:r={FPS}", "-loop", "1", "-framerate", str(FPS), "-i", dot,
         "-f", "lavfi", "-i", f"color=c=black@0:s={span}x3:r={FPS},format=rgba",
         "-filter_complex", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{total:.3f}", OUT])
    print(f"\n{OUT}  {mmss(total)}")


if __name__ == "__main__":
    main()
