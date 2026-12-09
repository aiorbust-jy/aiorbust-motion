"""Fanvue intro video, sections 1 to 6 (about the first ten minutes), as animated slides in the Aiorbust style.

Narration comes from <OUTLINE_DIR>/intro-video/script-full.md. Each scene is one or more of its paragraphs.
A scene lasts as long as its voice file (voice/<id>.mp3) when there is one, otherwise words / WPM.
Everything on screen is a pure function of time: seek(t) is called for every frame and Chrome takes the picture,
so text stays sharp and a render is repeatable. Cards land on the word that names them.

    python build.py            render changed scenes, then join them
    python build.py --still    one frame from the middle of every scene, as a contact sheet
    FRESH=1 python build.py    start over
"""
import html, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", ".claude", "skills", "aiorbust-video", "kit")
OUTLINE = os.environ.get("OUTLINE_DIR", r"C:\aiorbust-ofm-guide")
PROOF = os.environ.get("PROOF_DIR", r"C:\aiorbust\proof")
SCRIPT = os.path.join(OUTLINE, "intro-video", "script-full.md")
WORK = os.path.join(HERE, "_work")
VOICE = os.path.join(HERE, "voice")
OUT = os.path.join(OUTLINE, "intro-video", os.environ.get("OUT_NAME", "fanvue-guide-full.mp4"))   # the whole guide, from Jason's three recordings
CAPTIONS = os.environ.get("CAPTIONS") == "1"   # burned-in subtitles, off for now
UPTO = os.environ.get("UPTO")   # render only up to and including this scene, for a quick review
FPS, WPM, PAD, WORKERS = 30, 150, 0.4, int(os.environ.get("WORKERS", 4))
esc = html.escape

IGDL = r"C:\ig-agent\downloads\by date"
IGSHOTS = os.path.join(OUTLINE, "intro-video", "ig-shots")   # real Instagram screens, cropped (no nav, no handle)

# footage shown inside frames: name -> (file, width, height of the frame it plays in)
SEQ = {
    "board": (os.path.join(OUTLINE, "intro-video", "board-take-1.mp4"), 1360, 765),
    "insights": (os.path.join(PROOF, "proof video (3).mp4"), 520, 650),
    "proof1": (os.path.join(PROOF, "proof 1.mp4"), 394, 700),
    # the same footage full screen, for raw scenes
    "board_full": (os.path.join(OUTLINE, "intro-video", "board-take-1.mp4"), 1920, 1080, 1),
    "insights_full": (os.path.join(PROOF, "proof video (3).mp4"), 864, 1080, 1),
    "proof1_full": (os.path.join(PROOF, "proof 1.mp4"), 608, 1080, 1),
    "ig_full": (os.path.join(OUTLINE, "intro-video", "ig-scroll.mp4"), 984, 1080, 1),   # Jason scrolling his feed, cropped to the feed
    "guy1": (os.path.join(OUTLINE, "intro-video", "broll", "guy1.mp4"), 1920, 1080, 1),   # MiniMax H3: an ordinary guy scrolling
    "guy2": (os.path.join(OUTLINE, "intro-video", "broll", "guy2.mp4"), 1920, 1080, 1),
    "broll1": (os.path.join(OUTLINE, "intro-video", "broll", "shot1.mp4"), 1920, 1080, 1),   # MiniMax H3: hoodie and mask, scrolling
    "broll2": (os.path.join(OUTLINE, "intro-video", "broll", "shot2.mp4"), 1920, 1080, 1),   # MiniMax H3: over the shoulder, two phones
    # real reels, for "built for an American audience"
    "r_hob1": (os.path.join(IGDL, "2026-12-02", "himeka_love_s0sfx_DgcX1IABk4V.mp4"), 300, 533),
    "r_hob2": (os.path.join(IGDL, "2026-12-02", "kiarablakke_DgbNVJFM8XA.mp4"), 300, 533),
    "r_job": (os.path.join(IGDL, "2026-11-24", "bhenshawe_DWpqXy-gH_S.mp4"), 300, 533),
    "r_talk": (os.path.join(IGDL, "2026-11-19", "osirunnn_7706414213220142350.mp4"), 300, 533),
    "r_intv": (os.path.join(IGDL, "2026-12-02", "kiarablakke_DgYrP_GsCh3.mp4"), 300, 533),
    "r_flag": (os.path.join(IGDL, "2026-11-30", "babbyydollluvx_DY5RjGoOsTa.mp4"), 300, 533),
    # results made in the app, for part 4
    "app_nurse": (os.path.join(OUTLINE, "intro-video", "app-nurse-gen.mp4"), 640, 504),   # the app generating Skylar's nurse reels (OBS, 26 Nov)
    "sky_n1": (r"C:\skylar lane\should i be fired or get a rasie\should i be fired or get a rasie.mp4", 250, 444),
    "sky_n2": (r"C:\skylar lane\should I get a rasie part 2\should I get a rasie part 2.mp4", 250, 444),
    "sky_breath": (r"C:\skylar lane\my breath stinks\my breath stinks.mp4", 250, 444),
    "sky_reflex": (r"C:\skylar lane\reflexes working\reflexes working.mp4", 250, 444),
    "sky_hike": (r"C:\skylar lane\next time proper hiking gear\next time proper hiking gear.mp4", 200, 356),
    "sky_adhd": (r"C:\skylar lane\how to kick a ball with adhd\how to kick a ball with adhd.mp4", 200, 356),
    "v_lucy1": (r"C:\lucy\hf_20261114_012135_390ad44d-0b7c-4546-8f37-fdc8f8f2a012.mp4", 220, 391),
    "v_lucy2": (r"C:\lucy\new outfit.mp4", 220, 391),
    "v_lucy3": (r"C:\lucy\hf_20261114_092300_5ad3bcef-87c4-481e-bf23-9a07b3a1abd0_notext.mp4", 220, 391),
    "v_lucy4": (r"C:\lucy\outfit.mp4", 220, 391),
    "v_golf": (r"C:\aiorbust\seedance raw videos\1781453805411-hkiz15ky516.mp4", 220, 391),
    "v_cafe": (r"C:\lucy\hf_20261114_015027_46cb038b-82bd-4c84-a0bf-98502ff70793.mp4", 220, 391),   # (was the café clip: too suggestive)
    "banned_full": (os.path.join(PROOF, "insights of a model that I had but got banned.mp4"), 608, 1080, 1),
}


# ---------- narration ----------
def narration():
    """{section number: [paragraph, ...]} for sections 1 to 7."""
    text = open(SCRIPT, encoding="utf8").read()
    out = {}
    for sec in re.split(r"\n(?=## )", text)[1:]:
        head, _, body = sec.partition("\n")
        m = re.match(r"## (\d+)\.", head)
        if m and int(m.group(1)) <= 7:
            out[int(m.group(1))] = [" ".join(p.split()) for p in body.split("\n\n") if p.strip() and not p.startswith("#")]
    return out


REC_FILE = os.path.join(VOICE, "rec.json")   # Jason's own recording, aligned by recorded.py
REC = None if os.environ.get("NO_REC") or not os.path.exists(REC_FILE) else json.load(open(REC_FILE))


class Ctx:
    """One scene's narration and clock. at('phrase') is when that phrase is spoken."""
    def __init__(self, sid, text):
        self.rec = REC["scenes"].get(sid) if REC else None
        if self.rec:   # the scene says what Jason said, not what the script says
            text = " ".join(w[0] for w in self.rec["said"])
        self.id, self.text, self.words = sid, text, text.split()
        mp3 = os.path.join(VOICE, sid + ".mp3")
        if REC:
            if not self.rec:
                raise SystemExit(f"{sid}: not in the recording (voice/rec.json)")
            self.dur = self.speak = self.rec["end"] - self.rec["start"]
        elif os.path.exists(mp3):
            self.dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                            capture_output=True, text=True).stdout) + PAD
        else:
            self.dur = max(3.0, len(self.words) / WPM * 60) + PAD
        self.speak = self.dur - PAD

    def at(self, phrase, lead=0.25):
        i = self.text.lower().find(phrase.lower())
        if i < 0:
            raise SystemExit(f"{self.id}: cue not in narration: {phrase!r}")
        if self.rec:
            return round(max(0.15, self.rec["said"][len(self.text[:i].split())][1] - lead), 2)
        return round(max(0.15, len(self.text[:i].split()) / len(self.words) * self.speak - lead), 2)

    def subs(self, width=62):
        """One-line subtitles, broken at punctuation where possible, timed by word position.
        Off unless CAPTIONS=1: Jason wants the video without burned-in captions for now."""
        if not CAPTIONS:
            return []
        if self.rec:
            return self.rec_subs(width)
        lines, cur = [], []
        for w in self.words:
            cur.append(w)
            n = len(" ".join(cur))
            if n >= width or (n >= width * 0.55 and w[-1] in ".,?!:;"):
                lines.append(cur); cur = []
        if cur:
            if lines and len(cur) < 3:
                lines[-1] += cur
            else:
                lines.append(cur)
        out, k = [], 0
        for ln in lines:
            t0 = k / len(self.words) * self.speak
            k += len(ln)
            out.append([round(t0, 2), round(k / len(self.words) * self.speak, 2), " ".join(ln)])
        out[-1][1] = round(self.dur, 2)
        return out

    def rec_subs(self, width):
        """Subtitles of what was actually said in the recording, each line on screen while it is spoken."""
        lines, cur = [], []
        for w in self.rec["said"]:
            cur.append(w)
            n = len(" ".join(x[0] for x in cur))
            if n >= width or (n >= width * 0.55 and w[0][-1:] in ".,?!:;"):
                lines.append(cur); cur = []
        if cur:
            if lines and len(cur) < 3:
                lines[-1] += cur
            else:
                lines.append(cur)
        out = []
        for k, ln in enumerate(lines):
            t1 = lines[k + 1][0][1] if k + 1 < len(lines) else self.dur
            out.append([max(0.0, ln[0][1] - 0.1), round(t1, 2), " ".join(x[0] for x in ln)])
        return out


# ---------- building blocks ----------
def el(tag, cls, inner, t=None, **attrs):
    a = "".join(f' {k.replace("_", "-")}="{esc(str(v))}"' for k, v in attrs.items())
    return f'<{tag} class="{cls}"{"" if t is None else f" data-in={chr(34)}{t}{chr(34)}"}{a}>{inner}</{tag}>'


def title(c, big, small="", t=0.2, t2=None):
    return (f'<div class="stage"><div style="text-align:center">{el("h1", "display h1", big, t)}'
            + (el("div", "lead", small, t2 if t2 is not None else t + 0.5, style="margin:30px auto 0") if small else "") + "</div></div>")


def stat(k, v, t, on=None, cls="", count=None):
    """A stat row. count=(from, to, decimals, prefix, suffix) makes the value count up as it lands."""
    val = f'<span class="v tab" data-count="{count[0]}|{count[1]}|{count[2]}|{count[3]}|{count[4]}" data-cin="{t}"></span>' if count else f'<span class="v">{v}</span>'
    o = "" if on is None else f' data-on="{on}"'
    return f'<div class="stat {cls}" data-in="{t}"{o}><span class="k">{k}</span>{val}</div>'


def frame(seq, w, h, t=0.15, extra=""):
    n = SEQN[seq]
    return (f'<div class="frame rel" data-in="{t}" style="width:{w}px;height:{h}px;{extra}">'
            f'<img data-seq="seq/{seq}|{n}|{FPS}" src="seq/{seq}/00001.jpg"></div>')


def steps(items, w=380, h=250, top=500, rise=90, t_wire=0.2):
    """Cards on a stepped wire, as in preview/slide3. items: (number, label, time, on_time or None)."""
    n = len(items)
    x0, x1 = 150, 1920 - 150 - w
    xs = [x0 + i * (x1 - x0) / max(n - 1, 1) for i in range(n)]
    ys = [top - i * rise for i in range(n)]
    pts = [(xs[0] - 50, ys[0] + h + 40)]
    for i in range(n):
        pts.append((xs[i] + w + 30, ys[i] + h + 40))
        if i + 1 < n:
            pts.append((xs[i + 1] - 30, ys[i + 1] + h + 40))
    d = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    last = items[-1][2]
    svg = (f'<svg class="full" viewBox="0 0 1920 1080" style="overflow:visible"><path class="wire" d="{d}" data-draw="{t_wire}|{max(1.2, last - t_wire + 0.6):.2f}"/>'
           + "".join(f'<circle class="dot" cx="{pts[j][0]:.0f}" cy="{pts[j][1]:.0f}" r="7" data-in="{items[min(j // 2, n - 1)][2]}"/>' for j in range(0, len(pts), 2))
           + f'<circle class="dot" cx="{pts[-1][0]:.0f}" cy="{pts[-1][1]:.0f}" r="7" data-in="{last}"/></svg>')
    cards = "".join(
        f'<div class="glass" data-in="{t}"{"" if on is None else f" data-on={chr(34)}{on}{chr(34)}"} style="left:{xs[i]:.0f}px;top:{ys[i]:.0f}px;width:{w}px;height:{h}px">'
        f'<span class="num">{num}</span><span class="label" style="margin-top:18px">{lab}</span></div>' for i, (num, lab, t, on) in enumerate(items))
    return svg + cards


def rows(c, head, items, foot="", t=0.2, left=""):
    """A heading, stat rows landing on their cues, an optional footnote; optional media on the left."""
    col = (f'<div class="col">{el("div", "display h2", head, t, style="margin-bottom:14px") if head else ""}'
           + "".join(items) + (foot or "") + "</div>")
    return f'<div class="stage">{left}{col}</div>'


ICONDIR = os.path.join(KIT, "icons")
# brand tile colours; the glyphs are the official marks (Simple Icons, and Fanvue's own icon)
BRAND = {"instagram": "linear-gradient(45deg,#feda75,#fa7e1e 30%,#d62976 60%,#962fbf 85%,#4f5bd5)", "tiktok": "#000",
         "reddit": "#ff4500", "x": "#000", "threads": "#000", "snapchat": "#fffc00", "youtube": "#ff0000",
         "facebook": "#0866ff", "telegram": "#26a5e4", "meta": "#0866ff", "icloud": "#3693f3", "apple": "#000",
         "target": "#cc0000", "starbucks": "#006241", "nike": "#111", "mcdonalds": "#da291c", "walmart": "#0071ce", "netflix": "#000",
         "linktree": "#43e55e", "cloudflare": "#f38020"}
FG = {"linktree": "#000", "snapchat": "#000", "mcdonalds": "#ffc72c", "walmart": "#ffc220", "netflix": "#e50914"}


def icon(name, size, t=None, extra=""):
    """A brand app icon: the real mark on its brand colour, rounded like an app tile."""
    a = "" if t is None else f' data-in="{t}"'
    if name == "fanvue":
        return f'<img class="appicon"{a} src="icons/fanvue.png" style="width:{size}px;height:{size}px;{extra}">'
    import re as _re
    path = _re.search(r'<path d="([^"]+)"', open(os.path.join(ICONDIR, name + ".svg"), encoding="utf8").read()).group(1)
    fg = FG.get(name, "#fff")
    g = size * 0.58
    return (f'<div class="appicon"{a} style="width:{size}px;height:{size}px;background:{BRAND[name]};{extra}">'
            f'<svg viewBox="0 0 24 24" width="{g:.0f}" height="{g:.0f}"><path fill="{fg}" d="{path}"/></svg></div>')


GI = {   # simple line icons, drawn on a 24-unit grid
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>',
    "sim": '<path d="M7 2h7l5 5v15H7z"/><rect x="9.5" y="11" width="7" height="7" rx="1"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>',
    "film": '<rect x="2" y="6" width="14" height="12" rx="2"/><path d="M16 10l6-3v10l-6-3z"/>',
    "wifi": '<path d="M2 8.5a15 15 0 0 1 20 0M5 12a10 10 0 0 1 14 0M8.5 15.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "flag": '<path d="M5 21V4M5 4h12l-2.5 4 2.5 4H5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "gamepad": '<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 10.5v4M5 12.5h4"/><circle cx="15.5" cy="11.5" r=".6"/><circle cx="17.5" cy="13.5" r=".6"/>',
    "music": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "heart": '<path d="M12 20s-7-4.4-9-9a5 5 0 0 1 9-3 5 5 0 0 1 9 3c-2 4.6-9 9-9 9z"/>',
    "comment": '<path d="M20 12a8 8 0 1 1-3.5-6.6L21 4l-1.4 4.4A8 8 0 0 1 20 12z"/>',
    "send": '<path d="M22 3L10 14M22 3l-7 19-5-8-8-5z"/>',
    "play": '<path d="M7 4l13 8-13 8z"/>',
    "star": '<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>',
}


def gi(name, size, color="#fff", sw=1.8, extra=""):
    return (f'<svg class="gi" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" style="flex:none;{extra}">{GI[name]}</svg>')


def phone(inner, left, top, w=330, h=640, t=0.2):
    """A phone mockup; inner is its screen. Screens stacked later cover earlier ones."""
    return (f'<div class="phone" data-in="{t}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px">'
            f'<div class="screen">{inner}</div></div>')


def scr(inner, t, extra=""):
    return f'<div class="scr" data-in="{t}" style="{extra}">{inner}</div>'


def irow(icon_svg, label, value, t, on=None):
    o = "" if on is None else f' data-on="{on}"'
    return f'<div class="stat irow" data-in="{t}"{o}><span class="k">{icon_svg}{label}</span><span class="v">{value}</span></div>'


def usflag(w):
    stripes = "".join(f'<rect y="{i * 100 / 13:.3f}" width="190" height="{100 / 13 + .05:.3f}" fill="{"#b22234" if i % 2 == 0 else "#fff"}"/>' for i in range(13))
    stars = "".join(f'<circle cx="{8 + col * 13.5 + (6.7 if row % 2 else 0):.1f}" cy="{6 + row * 5.3:.1f}" r="1.7" fill="#fff"/>'
                    for row in range(9) for col in range(6 if row % 2 == 0 else 5))
    return (f'<svg viewBox="0 0 190 100" width="{w}" height="{w * 100 / 190:.0f}" style="border-radius:8px;box-shadow:0 10px 40px rgb(0 0 0 / .5)">'
            f'{stripes}<rect width="76" height="53.85" fill="#3c3b6e"/>{stars}</svg>')


def reel(seq, w, h, t, out=None, label="", lt=None):
    """A real reel playing in a phone-shaped frame, from its start when it lands; a label above it."""
    o = "" if out is None else f' data-out="{out}"'
    lab = el("div", "reellab", label, lt if lt is not None else t) if label else ""
    if out is not None and label:
        lab = lab.replace(">", f' data-out="{out}">', 1)
    return (f'<div class="reelbox"{o} data-in="{t}">{lab}<div class="reelf" style="width:{w}px;height:{h}px">'
            f'<img data-seq="seq/{seq}|{SEQN[seq]}|{FPS}|{-t:.2f}" src="seq/{seq}/00001.jpg"></div></div>')


def shot(name, w, t, out=None, x=None, y=None):
    """A real Instagram screen, cropped, in a soft frame; x/y place it absolutely."""
    o = "" if out is None else f' data-out="{out}"'
    pos = "" if x is None else f"position:absolute;left:{x}px;top:{y}px;"
    return f'<div class="shot" data-in="{t}"{o} style="{pos}width:{w}px"><img src="img/ig-{name}.png"></div>'


def blt(text, t, kind=""):
    """One animated bullet. kind: "" (orange), "bad" (red), "ok" (green)."""
    return el("div", "bul " + kind, text, t)


def bstage(title, t, items, right="", gap=70, tight=False):
    """A heading and simple animated bullets on the left, a real reference on the right."""
    return (f'<div class="stage" style="gap:{gap}px;justify-content:space-between"><div class="col{" tight" if tight else ""}" style="gap:{14 if tight else 20}px;max-width:900px">'
            f'{el("div", "display h2", title, t, style="margin-bottom:12px")}{"".join(items)}</div>{right}</div>')


def igpost(img, handle, caption, t, w=430, out=None, extra="", foot=""):
    """An Instagram post, drawn in Instagram's own layout: header, picture, actions, caption."""
    o = "" if out is None else f' data-out="{out}"'
    return (f'<div class="igpost" data-in="{t}"{o} style="width:{w}px;{extra}"><div class="igh"><img src="img/{img}"><b>{handle}</b></div>'
            f'<div class="igimg"><img src="img/{img}"></div><div class="iga">{gi("heart", 30, "#111", 2)}{gi("comment", 30, "#111", 2)}'
            f'{gi("send", 30, "#111", 2)}</div><div class="igc"><b>{handle}</b> {caption}</div>{foot}</div>')


def chip(text, t, cls=""):
    return el("span", "chip " + cls, text, t)


def big(num, cap, t, on=None, count=None):
    v = f'<span class="bignum tab" data-count="{count[0]}|{count[1]}|{count[2]}|{count[3]}|{count[4]}" data-cin="{t}"></span>' if count else f'<span class="bignum">{num}</span>'
    o = "" if on is None else f' data-on="{on}"'
    return f'<div class="glass rel big" data-in="{t}"{o}>{v}<div class="cap">{cap}</div></div>'


def clip(seq, offset=0.0, overlay="", stop=1e9):
    """Raw footage, full screen. offset: where in the clip this scene starts; stop: clip time to hold on."""
    _, w, h, _ = SEQ[seq]
    return (f'<div class="rawclip"><img data-seq="seq/{seq}|{SEQN[seq]}|{FPS}|{offset:.2f}|{stop}" src="seq/{seq}/00001.jpg" style="width:{w}px;height:{h}px"></div>{overlay}')


STILLS = {"lucy-phone.png": r"C:\lucy\output\bbae18fa1582d712a4455dafea37c4aa__seedream-5-5_1.png",
          "lucy-face.jpg": os.path.join(OUTLINE, "intro-video", "lucy-face.jpg"),
          "lucy-goth.png": os.path.join(r"C:\lucy\output", "ffeeab1b3abf8c048a14d70fa9ba5921__seedream-5-5_1.png"),
          "lucy-gaming.png": os.path.join(OUTLINE, "intro-video", "broll", "lucy-gaming.png"),
          "aj-rules.png": os.path.join(PROOF, "IMG_5703.png"), "purchases.png": os.path.join(PROOF, "Bildschirmfoto_2026-11-24_um_02.20.19.png")}


def still(name, h=1000):
    """A proof screenshot, full screen, as it is."""
    return f'<div class="rawclip"><img src="img/{name}" style="height:{h}px"></div>'


def oncam(note, kind="ON CAMERA", side=""):
    """A slot for footage that still has to be recorded. side="right" keeps the left free for bullets."""
    st = ' style="place-content:center end;padding-right:200px"' if side == "right" else ""
    return f'<div class="oncam"{st}><b>{kind}</b><span>{note}</span></div>'


DEV = '<div class="sectitle" data-in="0.1">Device <em>setup</em></div>'   # the section title on every device-setup scene


def bullets(items):
    """Bullet points over footage, each landing on its cue. items: (text, time[, bad])."""
    return '<div class="bullets">' + "".join(el("div", "bul" + (" bad" if len(x) > 2 and x[2] else ""), x[0], x[1]) for x in items) + "</div>"


# ---------- the scenes ----------
def scenes(N):
    S = []
    board = {"t": 1.5}     # the board take runs on through the opening scenes

    def keep_board(c):
        t = board["t"]; board["t"] += c.dur
        return clip("board_full", t)

    # The mix. Scenes listed here are raw footage or on-camera slots; every other scene stays a graphic.
    MIX = {
        "s01a": keep_board, "s01b": keep_board,
        "s03a": lambda c: clip("guy1", 0.0, stop=12.2) + f'<div class="later" data-at="{c.dur / 2:.2f}">{clip("guy2", -c.dur / 2 + 0.2, stop=12.2)}</div>',   # MiniMax H3 B-roll
        "s03c": lambda c: clip("ig_full", 1.0),
        "s03g": lambda c: clip("insights_full", 0, stop=3.3) + f'<div class="later" data-at="{c.at("show you the result")}">{clip("proof1_full", 0)}</div>',
        "s03h": lambda c: clip("ig_full", 22.0) + '<div class="soon">' + el("div", "soonlab", "Guides coming soon", c.at("releasing"))
            + "".join(icon(n, 150, c.at(cue)) for n, cue in (("reddit", "Reddit"), ("x", "X or"), ("threads", "Threads"))) + "</div>",
        "s05a": lambda c: clip("broll1", 0.0, stop=12.2) + f'<div class="later" data-at="{c.dur / 2:.2f}">{clip("broll2", -c.dur / 2 + 0.2, stop=12.2)}</div>',   # MiniMax H3 B-roll
        "s06a": lambda c: DEV + oncam("", side="right") + bullets([("Having the right equipment matters most", c.at("correct equipment")),
                                                                  ("It's the part people rush through", c.at("rush through"))]),
        "s06e": lambda c: DEV + oncam("", "ON CAMERA, PHONE IN HAND", side="right") + bullets([
            ("A real SIM or eSIM from a carrier", c.at("real SIM")), ("Not a virtual number", c.at("virtual numbers"), True),
            ("Not a data-only travel eSIM", c.at("travel eSIM"), True)]),
        "s07e": lambda c: clip("banned_full", 15.6, stop=18.4),   # holds on Top locations: United States 37%
        "s07z": lambda c: oncam("Next: setting up Instagram"),
        "s08a": lambda c: oncam("One platform first: Instagram"),
        "s08c": lambda c: oncam("Warm-up: no fixed number of days"),
        "s08f": lambda c: still("aj-rules.png"),

        "s10b": lambda c: oncam("Fanvue's rules"),
        "s11a": lambda c: still("ig-fv-chat-spend.png", 860),
        "s14a": lambda c: oncam("That's the whole picture"),
        "s07l": lambda c: oncam("Her world: one consistent place"),
        "s07m": lambda c: oncam("An original character, clearly adult"),
        "s07n": lambda c: oncam("The face, the master reference and the niche, step by step, in the community"),
    }

    def add(sid, sec, paras, where, body):
        if REC and sid not in REC["scenes"]:
            return                        # not in the recording, so not in the video
        c = Ctx(sid, "" if REC else " ".join(N[sec][i] for i in paras))
        S.append((c, where, MIX[sid](c), True) if sid in MIX else (c, where, body(c), False))

    # 1. Intro
    add("s01a", 1, [0], "INTRO", lambda c: f'<div class="stage">{frame("board", 1360, 765)}</div>'
        f'<div style="position:absolute;left:330px;top:800px">{chip("Something a little different", c.at("a little bit different"))}</div>')
    add("s01b", 1, [1], "INTRO", lambda c: steps([
        ("01", "Running AI influencers", c.at("running AI influencers"), None),
        ("02", "Mentoring", c.at("mentoring"), None),
        ("03", "With AJ<br><span class='muted' style='font-size:28px;font-weight:600'>5+ years in the industry</span>", c.at("partnered with AJ"), c.at("more than five years"))]))
    def toc(n, label, icons, t, on=None):
        o = "" if on is None else f' data-on="{on}"'
        return (f'<div class="stat toc" data-in="{t}"{o}><span class="k">{n}</span>'
                f'<span class="tl">{"".join(icon(i, 58) for i in icons)}{label}</span></div>')
    add("s01e", 1, [2], "WHAT WE COVER", lambda c: '<div class="stage" style="flex-direction:column;gap:18px;align-items:flex-start;left:300px">'
        + el("div", "display h2", "In this <em>video</em>", 0.2, style="margin-bottom:18px")
        + toc("01", "Instagram setup", ["instagram"], c.at("set up Instagram"))
        + toc("02", "What you need, and the budget", [], c.at("what you actually need"))
        + toc("03", "Traffic to Fanvue", ["fanvue"], c.at("build traffic"))
        + toc("04", "Telegram and Instagram together", ["telegram", "instagram"], c.at("Instagram together"))
        + toc("05", "Chatting: the part that makes the money", [], c.at("how chatting works"), on=c.at("it's the chatting")) + "</div>")

    # 3. How it makes money
    add("s03a", 3, [0], "HOW IT MAKES MONEY", lambda c: title(c, "How it <em>makes money</em>", "In very simple terms, because the devil is in the details.", 0.3, c.at("very simple terms")))
    plats = ["Instagram", "TikTok", "Reddit", "X", "YouTube", "Snapchat", "Facebook", "Threads"]
    add("s03b", 3, [1], "HOW IT MAKES MONEY", lambda c: f'<div class="stage"><div style="text-align:center">{el("div", "display h2", "A platform that already has <em>traffic</em>", c.at("already gets"))}'
        f'<div class="chips">{"".join(el("span", "chip ichip", icon(p.lower(), 58) + p, c.at(p + ("," if p not in ("Facebook", "Threads") else ""))) for p in plats)}</div></div></div>')
    add("s03c", 3, [2], "HOW IT MAKES MONEY", lambda c: f'<div class="stage" style="flex-direction:column;gap:44px">{el("div", "display h2", "Every platform plays <em>differently</em>", c.at("very different"))}'
        f'<div style="display:flex;gap:26px">{chip("Rules", c.at("rules are"))}{chip("Setup", c.at("setting up"))}{chip("Fans", c.at("interact with fans"))}{chip("Audience", c.at("audience is different"))}</div>'
        f'<div style="display:flex;gap:90px;align-items:center">{big("Threads", "Grow by talking in the comments", c.at("On Threads"))}'
        f'<div class="vwire" data-in="{c.at("On Threads")}"></div>{big("Instagram", "Grow by going viral with reels", c.at("on Instagram you grow"), on=c.at("on Instagram you grow"))}</div></div>')
    def flow(c):
        tf, tt = c.at("to Fanvue"), c.at("Telegram is also")
        plats = ["instagram", "tiktok", "threads", "reddit", "x", "snapchat"]
        grid = "".join(icon(n, 104, 0.3 + 0.12 * i) for i, n in enumerate(plats))
        # wires: from the platforms card (right edge x=640, centre y=500) to Fanvue (x=1480, y=500), and up via Telegram (x=1060, y=300)
        direct, via = "M 650 520 L 1440 520", "M 650 480 C 820 480 880 330 1000 330 L 1120 330 C 1240 330 1300 480 1440 480"
        return (f'<svg class="full" viewBox="0 0 1920 1080" style="overflow:visible">'
                f'<path id="wd" class="wire" d="{direct}" data-draw="{tf}|1.0"/><path id="wv" class="wire" d="{via}" data-draw="{tt}|1.2"/>'
                + "".join(f'<circle class="dot travel" r="9" data-travel="wd|{tf + 1.0 + k * 0.7:.2f}|2.1"/>' for k in range(3))
                + "".join(f'<circle class="dot travel" r="9" data-travel="wv|{tt + 1.2 + k * 0.8:.2f}|2.4"/>' for k in range(3))
                + '</svg>'
                f'<div class="glass" data-in="0.2" style="left:160px;top:300px;width:470px;padding:34px"><div class="k flowlab">Social platforms</div>'
                f'<div class="icongrid">{grid}</div></div>'
                f'<div class="node" data-in="{tt}" style="left:990px;top:140px">{icon("telegram", 130)}<div class="flowlab">Telegram</div></div>'
                f'<div class="node" data-in="{tf}" style="left:1450px;top:395px">{icon("fanvue", 210)}<div class="flowlab big">Fanvue</div></div>'
                )
    add("s03d", 3, [3], "HOW IT MAKES MONEY", flow)
    def bridge(c):
        tl, tf = c.at("through links"), c.at("over to Fanvue")
        plats = ["instagram", "tiktok", "threads", "reddit", "x", "snapchat"]
        grid = "".join(icon(n, 92, 0.3 + 0.1 * i) for i, n in enumerate(plats))
        a, up, dn = "M 545 520 L 735 520", "M 1150 480 C 1290 480 1300 250 1450 250", "M 1150 560 C 1290 560 1300 700 1450 700"
        return (f'<svg class="full" viewBox="0 0 1920 1080" style="overflow:visible">'
                f'<path id="wa" class="wire" d="{a}" data-draw="{tl}|0.7"/><path id="wu" class="wire" d="{up}" data-draw="{tf}|1.0"/>'
                f'<path id="wn" class="wire" d="{dn}" data-draw="{tf}|1.0"/>'
                + "".join(f'<circle class="dot travel" r="9" data-travel="{w}|{tf + 1.0 + k * 0.7:.2f}|2.2"/>' for w in ("wu", "wn") for k in range(3))
                + "".join(f'<circle class="dot travel" r="9" data-travel="wa|{tl + 0.7 + k * 0.6:.2f}|1.6"/>' for k in range(3))
                + '</svg>'
                f'<div class="glass" data-in="0.2" style="left:130px;top:330px;width:400px;padding:30px"><div class="k flowlab">Social platforms</div>'
                f'<div class="icongrid" style="grid-template-columns:repeat(3,92px);gap:22px">{grid}</div></div>'
                f'<div class="glass" data-in="{tl}" style="left:745px;top:350px;width:400px;padding:30px 34px">'
                f'<div class="flowlab big" style="text-align:left">Bridge link</div>'
                f'<div class="blist"><div>Custom domain <span class="muted">e.g. graciebirdie.com</span></div><div>Bouncy</div><div>slt.bio</div></div></div>'
                f'<div class="node" data-in="{tf}" style="left:1460px;top:150px">{icon("telegram", 150)}<div class="flowlab">Telegram</div></div>'
                f'<div class="node" data-in="{tf}" style="left:1460px;top:600px">{icon("fanvue", 150)}<div class="flowlab">Fanvue</div></div>'
                f'<div style="position:absolute;left:130px;top:830px;display:flex;gap:22px">{chip("Where you put it matters", c.at("where you put"))}'
                f'{chip("Wrong technique: banned straight away", c.at("wrong technique"), "failed")}</div>')
    add("s03e", 3, [4], "HOW IT MAKES MONEY", bridge)
    add("s03g", 3, [5], "HOW IT MAKES MONEY", lambda c: f'<div class="stage">{frame("insights", 520, 650)}<div class="col" style="gap:26px">'
        f'{el("div", "display h2", "AJ, <em>full time</em>", c.at("AJ, my partner"))}<div style="display:flex;gap:20px">{chip("Reddit", c.at("Reddit"))}{chip("X", c.at("X and"))}{chip("Snapchat", c.at("Snapchat"))}</div>'
        + big("", "All time, on Fanvue", c.at("more than three"), on=c.at("sky is the limit"), count=(0, 325160, 0, "$", "")) + "</div></div>")
    add("s03h", 3, [6], "HOW IT MAKES MONEY", lambda c: title(c, "AJ's <em>tips</em>", "Coming up in the Instagram content guide.", c.at("valuable feedback"), c.at("later in this video")))

    # 5. Budget
    add("s05a", 5, [0], "BUDGET", lambda c: title(c, "What it <em>costs</em> to start", "Less than most people think.", c.at("cost to start"), c.at("Less than")))
    add("s05b", 5, [1], "BUDGET", lambda c: rows(c, "Budget for <em>equipment</em>", [
        stat("Phone", "iPhone 12 or newer", c.at("iPhone 12 or newer")), stat("Used iPhone 12 mini", "about $200", c.at("$200")),
        stat("US number", "about $10", c.at("$10")), stat("Outside the US", "any first-tier country", c.at("first-tier")),
        stat("SIM card", "with its own data plan", c.at("data plan")), stat("Custom domain", "about $10", c.at("custom domain"))]))
    add("s05c", 5, [2], "BUDGET", lambda c: rows(c, "The <em>content</em>", [
        stat("Photo", "3 to 4 cents", c.at("three to four cents")), stat("15s reel, Wan 3", "$1.50 to $2.70", c.at("$1.50")),
        stat("15s reel, Seedance 2.5", "$3.60 to $6", c.at("$3.60"))],
        el("div", "lead mono", "Prices checked 2 Dec 2026", c.at("$3.60") + 0.6, style="font-size:34px;margin-top:8px")))
    add("s05d", 5, [3], "BUDGET", lambda c: '<div class="stage" style="flex-direction:column;gap:30px">'
        + el("div", "lead", "Boost your posts to a US audience", 0.3, style="margin:0")
        + f'<div class="display money"><span data-in="{c.at("20 to")}">$20</span> <span class="muted" data-in="{c.at("20 to") + 0.35}">to</span> '
          f'<span data-in="{c.at("20 to") + 0.7}"><em>$30</em></span></div>'
        + el("div", "display h2", "a day, for up to a <em>week</em>", c.at("up to a week"))
        + chip("Optional: plenty go viral in the US without it", c.at("without it")) + "</div>")
    add("s05e", 5, [4], "BUDGET", lambda c: f'<div class="stage">{big("20%", "Fanvue keeps", c.at("twenty percent"))}'
        f'<div class="col">{el("div", "display h2", "but the <em>highest conversion</em>", c.at("highest conversion"))}{el("div", "lead", "In AJ&#39;s and my experience: a widely known platform.", c.at("widely known"))}</div></div>')
    add("s05f", 5, [5], "BUDGET", lambda c: rows(c, "Budget, <em>summed up</em>", [
        irow(gi("phone", 44, "#f89722"), "Phone", "about $200", c.at("couple hundred")),
        irow(gi("sim", 44, "#f89722"), "Number and SIM", "about $10", c.at("couple hundred") + 0.5),
        irow(gi("globe", 44, "#f89722"), "Custom domain", "about $10", c.at("couple hundred") + 1.0),
        irow(gi("film", 44, "#f89722"), "Content", "depends on how much you post", c.at("content budget"), on=c.at("most important"))]))
    add("s06a", 6, [0], "DEVICE SETUP", lambda c: title(c, "Device <em>setup</em>", "The part a lot of people rush through.", c.at("device setup"), c.at("rush through")))
    def flagged(c):
        tP, tF, tN, tL, tR = c.at("personal phone"), c.at("already been flagged"), c.at("new account"), c.at("linked together"), c.at("Meta's radar")
        det = lambda t: f'<span class="det" data-in="{t}">Detected</span>'
        screen = scr(f'{icon("instagram", 76)}'
                     f'<div class="acct" data-in="{tP}" data-on="{tF}">{gi("user", 40)}<span>Your account</span>'
                     f'<span class="flagpin" data-in="{tF}">{gi("flag", 40, "#ef4444", 2.4)}</span>{det(tR + 1.4)}</div>'
                     f'<div class="linkrow" data-in="{tL}">{gi("link", 34, "#f89722", 2.2)}<span>Same device</span></div>'
                     f'<div class="acct" data-in="{tN}" data-on="{tR + 1.4}">{gi("user", 40, "#f89722")}<span>New AI account</span>{det(tR + 1.4)}</div>', 0.2)
        radar = (f'<div class="radar" data-in="{tR}" style="left:1385px;top:270px;width:420px;height:420px">'
                 f'<div class="ring" style="inset:0"></div><div class="ring" style="inset:70px"></div><div class="ring" style="inset:140px"></div>'
                 f'<div class="sweep" data-spin="{tR}|2.2"></div><div class="rc">{icon("meta", 120)}</div></div>'
                 f'<div class="flowlab" data-in="{tR}" style="position:absolute;left:1385px;top:710px;width:420px">Meta&#39;s radar</div>')
        return (DEV + bullets([("Not your personal phone", tP), ("It may already be flagged", tF, True),
                               ("Same device: everything is linked", tL), ("Your own account lands on Meta&#39;s radar", tR, True)])
                + phone(screen, 1010, 200) + radar)
    add("s06b", 6, [1], "", flagged)
    add("s06c", 6, [2], "", lambda c: DEV + f'<div class="stage" style="gap:90px"><div class="photo" data-in="0.2" style="width:400px;height:600px">'
        f'<img src="img/lucy-phone.png" style="object-position:50% 18%"></div><div class="col" style="align-items:center;gap:44px">'
        f'{big("1", "phone per character", c.at("one phone per character"), on=c.at("one phone per character"))}'
        f'{chip("New character: a new phone and a new number", c.at("new phone"))}</div></div>')
    def wiped(c):
        tU0, tS, tR, tUp, tC = c.at("used phone"), c.at("signed out"), c.at("factory reset"), c.at("update it"), c.at("clean phone")
        a = scr(f'<div style="margin-top:40px">{icon("icloud", 120)}</div><div class="stitle">Apple Account</div>'
                f'<div class="acct" style="position:relative"><span class="dot g"></span><span>Old owner: signed in</span>'
                f'<div class="acct swap" data-in="{tS}">{gi("check", 36, "#22c55e", 2.6)}<span>Signed out</span></div></div>', tU0)
        b = scr(f'<div style="margin-top:60px">{icon("apple", 110)}</div><div class="stitle">Erase All Content<br>and Settings</div>'
                f'<svg width="250" height="14" viewBox="0 0 250 14"><path d="M 7 7 L 243 7" stroke="rgb(255 255 255 / .15)" stroke-width="10" stroke-linecap="round"/>'
                f'<path class="wire" d="M 7 7 L 243 7" style="stroke-width:10" data-draw="{tR + 0.3}|2.6"/></svg><div class="small">Erasing…</div>', tR)
        h = scr(f'<div class="hello">Hello</div><div class="small" data-in="{tUp + 0.4}">{gi("check", 26, "#22c55e", 2.6)} Up to date</div>',
                max(tUp, tR + 3.0), "justify-content:center")
        return (DEV + bullets([("Signed out of the old owner&#39;s iCloud", tS), ("Factory reset", tR), ("Updated", tUp),
                               ("Start from a clean phone", tC)]) + phone(a + b + h, 1180, 200, t=0.2))
    add("s06d", 6, [3], "", wiped)
    add("s06e", 6, [4], "DEVICE SETUP", lambda c: rows(c, "The <em>number</em>", [
        stat("Use", "A real SIM or eSIM from a carrier", c.at("real SIM"), on=c.at("real SIM")),
        stat("Avoid", "Virtual numbers", c.at("virtual numbers"), cls="bad"), stat("Avoid", "Data-only travel eSIMs", c.at("travel eSIM"), cls="bad")]))
    def using(c):
        tM, tW, tE, tPn, tC, tFw = (c.at("mobile data"), c.at("home Wi-Fi"), c.at("either an email"), c.at("phone number"),
                                    c.at("in the community"), c.at("foundation wrong"))
        bars = "".join(f'<div class="bar" data-in="{tM + 0.2 + k * 0.18:.2f}" style="height:{50 + k * 40}px"></div>' for k in range(4))
        one = scr(f'<div class="stitle" style="margin-top:70px">Mobile data</div><div class="bars">{bars}</div>'
                  f'<div class="big5g" data-in="{tM + 1.0:.2f}">5G</div>', tM - 0.3)
        two = scr(f'<div style="margin-top:36px">{icon("instagram", 84)}</div><div class="stitle">Sign up</div>'
                  f'<div class="tabs"><span>Email</span><span>Phone</span><div class="uline" data-in="0" data-out="{tPn}"></div>'
                  f'<div class="uline r" data-in="{tPn}"></div></div>'
                  f'<div class="field"><span data-in="0" data-out="{tPn}">{gi("user", 26, "#999")} you@email.com</span>'
                  f'<span class="ab" data-in="{tPn}">{gi("phone", 26, "#999")} +1 (555) 010-2030</span></div>'
                  f'<div class="lockb" data-in="{tC}">{gi("lock", 30, "#f89722", 2.2)}<span>Best method:<br>in the community</span></div>', tE - 0.3)
        wifi = (f'<div class="bubble" data-in="{tW}" data-out="{tE - 0.4}" style="left:1500px;top:330px">{gi("wifi", 130, "#9a9a9a", 1.6)}'
                f'<svg class="slash" viewBox="0 0 200 200"><path class="wire bad" d="M 40 40 L 160 160" data-draw="{tW + 0.4}|0.5"/></svg>'
                f'<div class="flowlab" style="margin-top:10px">Home Wi-Fi</div></div>')
        return (DEV + bullets([("Mobile data only", tM), ("Not your home Wi-Fi", tW, True), ("Sign up with email or phone number", tE),
                               ("Best method: in the community", tC), ("Get it wrong and good content won&#39;t be pushed", tFw, True)])
                + phone(one + two, 1100, 200) + wifi)
    add("s06f", 6, [5], "", using)
    add("s07a", 7, [0], "NICHE AND CHARACTER", lambda c: f'<div class="stage" style="gap:80px">'
        f'<div class="photo" data-in="{c.at("perfectly pretty")}" style="width:520px;height:720px"><img src="img/lucy-face.jpg">'
        f'<img class="ph2" data-in="{c.at("the niche")}" src="img/lucy-goth.png" style="object-position:50% 12%">'
        f'<img class="ph2" data-in="{c.at("background")}" src="img/lucy-gaming.png" style="object-position:50% 30%"></div>'
        f'<div class="col" style="gap:40px">{el("div", "display h1", "Pretty isn&#39;t <em>enough</em>", c.at("perfectly pretty"), style="font-size:104px")}'
        f'<div style="display:flex;gap:24px">{chip("The niche", c.at("the niche"))}{chip("The personality", c.at("personalities"))}{chip("Her background", c.at("background"))}</div>'
        f'<div style="display:flex;gap:18px">' + "".join(f'<span class="chip ichip2" data-in="{c.at("background") + 0.3 + k * 0.2:.2f}">{gi(g, 30, "#f89722", 2)}{x}</span>'
                                                  for k, (g, x) in enumerate([("gamepad", "Gaming"), ("star", "Anime"), ("music", "Goth music")])) + '</div></div></div>')
    NICHES = [("Characters with disabilities", "disabilities"), ("Amputee characters", "amputee"), ("Extreme body modification", "body modification")]
    add("s07b", 7, [1], "NICHE AND CHARACTER", lambda c: '<div class="stage" style="flex-direction:column;gap:26px;align-items:flex-start;left:260px">'
        + el("div", "display h2", "Niches I <em>stay away</em> from", c.at("stay away"))
        + el("div", "lead", "From my own accounts, and from members&#39; accounts.", c.at("personal experience"), style="margin:0 0 18px")
        + "".join(el("div", "mline", x, c.at(cue)) for x, cue in NICHES) + "</div>")
    add("s07c", 7, [2], "NICHE AND CHARACTER", lambda c: '<div class="stage" style="flex-direction:column;gap:26px;align-items:flex-start;left:260px">'
        + el("div", "display h2", "Niches I <em>stay away</em> from", 0.05)
        + "".join(el("div", "mline dim", x, 0.05) for x, _ in NICHES)
        + f'<div style="display:flex;gap:30px;align-items:center;margin-top:20px">{chip("Some do find a paying audience", c.at("actually have success"))}'
        + el("div", "display h2", "I still <em>avoid</em> them", c.at("I avoid"), style="font-size:64px") + "</div></div>")
    add("s07d", 7, [3], "NICHE AND CHARACTER", lambda c: rows(c, "Why I <em>avoid</em> them", [
        stat("Instagram", "Hard to get accepted", c.at("Instagram or other socials")),
        stat("With traction", "Ban risk goes up", c.at("chances of getting banned"), cls="bad"),
        stat("Fanvue", "Not allowed", c.at("Fanvue doesn't allow"), cls="bad"),
        stat("Monetizing", "Needs other tools, like Telegram", c.at("like Telegram")),
        stat("Long term", "Rarely lasts", c.at("long term"), cls="bad")]))
    def american(c):
        t10, tA = c.at("10k"), c.at("American audience likes")
        # brands an American girl follows; most have no Simple Icons mark, so they are wordmark tiles in the brand's colours
        WORD = [("alo", "#000", "#fff", "font-weight:300;letter-spacing:.02em;font-size:46px;text-transform:lowercase"),
                ("lululemon", "#d31f2f", "#fff", "font-weight:700;font-size:21px;text-transform:lowercase"),
                ("SEPHORA", "#000", "#fff", "font-weight:700;font-size:17px;letter-spacing:.14em"),
                ("IN-N-OUT", "#fff", "#d50032", "font-weight:900;font-size:21px;font-style:italic;white-space:nowrap;-webkit-text-stroke:.6px #ffc72c"),
                ("SKIMS", "#e8dccb", "#111", "font-weight:600;font-size:24px;letter-spacing:.14em"),
                ("STANLEY", "#2f5e3e", "#fff", "font-weight:900;font-size:21px;letter-spacing:.04em")]
        tiles = [icon("starbucks", 120), icon("target", 120)] + [
            f'<div class="wtile" style="background:{bg};color:{fg};{st}">{w}</div>' for w, bg, fg, st in WORD]
        aj = (f'<div class="frame" data-in="{t10}" data-out="{tA}" style="position:absolute;left:150px;top:0;width:340px;height:604px">'
              f'<img data-seq="seq/proof1|{SEQN["proof1"]}|{FPS}|{-t10:.2f}" src="seq/proof1/00001.jpg"></div>'
              f'<div class="flowlab" data-in="{t10}" data-out="{tA}" style="position:absolute;left:150px;top:620px;width:340px">AJ&#39;s account</div>')
        us = (f'<div data-in="{tA}" style="position:absolute;left:40px;top:40px">{usflag(560)}</div>'
              f'<div class="brandgrid" style="position:absolute;left:40px;top:360px">'
              + "".join(f'<div data-in="{tA + 0.5 + k * 0.12:.2f}">{x}</div>' for k, x in enumerate(tiles)) + "</div>")
        return (f'<div class="stage" style="gap:60px;justify-content:space-between"><div class="col" style="gap:34px;max-width:900px">'
                f'{el("div", "display h2", "Not how <em>attractive</em> she is", c.at("what matters"))}'
                f'<div style="display:flex;gap:22px;flex-wrap:wrap">{chip("Branding", c.at("the branding"))}{chip("Niche", c.at("the niche"))}{chip("Intention", c.at("intention"))}</div>'
                f'{chip("Over $10K a month without being pretty", c.at("10k"))}{chip("Niches an American audience likes", tA)}</div>'
                f'<div class="rel" style="width:640px;height:680px">{aj}{us}</div></div>')
    add("s07o", 7, [4], "NICHE AND CHARACTER", american)
    add("s07e", 7, [4], "NICHE AND CHARACTER", lambda c: "")
    def american_reels(c):
        tH, tB, tT, tI, tF, tP = (c.at("pick hobbies"), c.at("brands for her"), c.at("talking reels"), c.at("street-interview"),
                                  c.at("American flags"), c.at("analysis paralysis"))
        a = (f'<div class="reelrow">{reel("r_hob1", 300, 533, tH, tT, "Hobbies")}{reel("r_hob2", 300, 533, tH + 0.4, tT, "Hobbies")}'
             f'{reel("r_job", 300, 533, tB, tT, "Her job")}</div>')
        b = (f'<div class="reelrow">{reel("r_talk", 300, 533, tT, label="Talking reels")}{reel("r_intv", 300, 533, tI, label="Street interviews")}'
             f'{reel("r_flag", 300, 533, tF, label="American flags")}</div>')
        return (f'<div class="sectitle" data-in="0.1">Built for an <em>American</em> audience</div>'
                f'<div class="reelstage">{a}{b}</div>'
                f'<div style="position:absolute;left:0;right:0;top:960px;display:flex;justify-content:center">'
                f'{chip("Test and move on: no analysis paralysis", tP)}</div>')
    add("s07f", 7, [5], "", american_reels)
    add("s07g", 7, [6], "NICHE AND CHARACTER", lambda c: bstage("Study <em>real</em> girls", 0.2, [
        blt("Not just AI influencer accounts", c.at("Instead of following"), "bad"),
        blt("Real girls who live in America", c.at("actually real")),
        blt("The brands and accounts she follows", c.at("brand and the account")),
        blt("Not just whatever went viral", c.at("go viral"), "bad")],
        f'<div class="rel" style="width:780px;height:700px">{shot("stimkybun", 760, c.at("actually real"), x=0, y=0)}'
        f'{shot("bgirlcocoa", 760, c.at("brand and the account"), x=40, y=260)}</div>'))
    add("s07h", 7, [7], "NICHE AND CHARACTER", lambda c: f'<div class="stage" style="flex-direction:column;gap:34px">'
        f'{el("div", "display h2", "Every detail <em>American</em>", c.at("every detail"))}'
        f'<div style="display:flex;gap:20px;flex-wrap:wrap;justify-content:center;max-width:1500px">'
        + "".join(chip(x, c.at(cue)) for x, cue in [("Target", "Target"), ("The drive-thru", "drive-thru")]) + '</div>'
        f'<div style="display:flex;gap:20px;flex-wrap:wrap;justify-content:center">'
        + "".join(chip(x, c.at(cue)) for x, cue in [("4th of July", "Fourth of July"), ("Thanksgiving", "Thanksgiving"), ("Halloween", "Halloween"), ("Game day", "game day")]) + '</div>'
        f'{chip("Her accent, slang and humour", c.at("accent"))}</div>')
    add("s07i", 7, [8], "NICHE AND CHARACTER", lambda c: steps([
        ("01", "Twenty drafts, never launched", c.at("twenty drafts"), None),
        ("02", "A face with no idea behind her", c.at("no idea behind"), None),
        ("03", "So niche nobody buys", c.at("so niche"), None)], w=420))
    add("s07j", 7, [9], "NICHE AND CHARACTER", lambda c: f'<div class="stage" style="flex-direction:column;gap:40px"><div style="display:flex;gap:80px;align-items:center">'
        f'{big("Soft", "Round face, big eyes, fuller lips, small chin", c.at("soft, feminine"), on=c.at("Nine times"))}'
        f'<div class="vwire" data-in="{c.at("other end")}"></div>{big("Sharp", "Strong eyebrows, hard jawline", c.at("other end"))}</div>'
        f'{chip("Youthful, but clearly an adult", c.at("clearly like an adult"))}</div>')
    add("s07k", 7, [10], "NICHE AND CHARACTER", lambda c: rows(c, "One small <em>detail</em>", [
        stat("Like", "A hair clip", c.at("hair clip")), stat("Or", "A coloured streak", c.at("coloured streak")),
        stat("Or", "Her glasses", c.at("pair of glasses")), stat("Or", "An eyebrow slit", c.at("eyebrow"), on=c.at("One is enough")),
        stat("Avoid", "Tattoos and scars", c.at("tattoos"), cls="bad")]))
    add("s07l", 7, [11], "NICHE AND CHARACTER", lambda c: "")
    add("s07m", 7, [12], "NICHE AND CHARACTER", lambda c: "")
    add("s07n", 7, [13], "NICHE AND CHARACTER", lambda c: "")
    add("s07z", 7, [13], "NICHE AND CHARACTER", lambda c: "")
    later(add)
    if REC:   # in the order they are said
        S.sort(key=lambda x: REC["scenes"][x[0].id]["start"])
    return S


SUBH = "<br><span class='muted' style='font-size:28px;font-weight:600'>%s</span>"


def later(add):
    """Sections 8 to 14, from Jason's second and third recordings."""
    def below(*chips):
        return f'<div style="position:absolute;left:150px;top:806px;display:flex;gap:22px">{"".join(chips)}</div>'

    def column(*parts, gap=40):
        return f'<div class="stage" style="flex-direction:column;gap:{gap}px">{"".join(parts)}</div>'

    def line(*chips):
        return f'<div style="display:flex;gap:22px;flex-wrap:wrap;justify-content:center;max-width:1600px">{"".join(chips)}</div>'

    h2 = lambda text, t: el("div", "display h2", text, t)
    IG, LINK, FV, CHAT = "INSTAGRAM", "THE LINK", "FANVUE", "CHATTING"

    # 8. Instagram
    add("s08a", 8, [0], IG, None)
    add("s08b", 8, [0], IG, lambda c: column(h2("Warm up as <em>her</em>", c.at("don't start posting")),
        line(chip("A girl from Texas", c.at("Texas")), chip("A Midwest girl", c.at("Midwest")), chip("A California girl", c.at("California"))),
        line(chip("No AI influencers, no other girls' content", c.at("isn't going to be following"), "failed")),
        line(chip("Study viral content on another phone", c.at("another phone")))))
    add("s08c", 8, [0], IG, None)
    add("s08d", 8, [0], IG, lambda c: bstage("Why a new account feels <em>slow</em>", 0.2, [
        blt("Every post is tested on a small group first", c.at("small group")),
        blt("It goes wider if they watch, like and share", c.at("goes wider")),
        blt("0 to 10K is the hardest part", c.at("hardest part"), "bad"),
        blt("It starts to move at 1K to 5K followers", c.at("start to actually move"), "ok")], shot("explore", 760, 0.4)))
    def zero(c):
        t0, t1, tB = c.at("zero views"), c.at("next reel"), c.at("go back through")
        tile = lambda img, t, bad: (f'<div class="rtile{" bad" if bad else ""}" data-in="{t}" data-on="{t + 0.6:.2f}"><img src="img/{img}">'
                                    f'<div class="rv">{gi("play", 26, "#fff", 2)} 0</div></div>')
        grid = (f'<div class="profgrid"><div class="pghead">Reels</div><div class="pgrow">'
                f'{tile("lucy-goth.png", t1, True)}{tile("lucy-phone.png", t0, True)}{tile("lucy-gaming.png", 0.2, False).replace("> 0<", "> 214<")}</div></div>')
        return bstage("Zero <em>views</em>?", 0.2, [
            blt("Not a hundred: literally zero", t0, "bad"), blt("Your account has probably been flagged", t0 + 1.5, "bad"),
            blt("The next reel is zero again", t1, "bad"), blt("Start again and check your device setup", tB)], grid)
    add("s08e", 8, [0], IG, zero)
    add("s08f", 8, [0], IG, None)
    def rule1(c):
        tS, tM, tC, tU, tD, tF = (c.at("Feed, Stories"), c.at("Adam Mosseri"), c.at("connected reach"), c.at("unconnected reach"),
                                  c.at("watch time"), c.at("send to a friend"))
        surf = [("feed", "Feed", "Feed"), ("story", "Stories", "Stories"), ("explore", "Explore", "Explore"), ("reels", "Reels", "Reels")]
        cards = "".join(f'<div class="surf" data-in="{c.at(cue) if k else tS}" data-out="{tM}"><div class="shot" style="width:100%"><img src="img/ig-{n}.png"></div>'
                        f'<div class="reellab">{lab}</div></div>' for k, (n, lab, cue) in enumerate(surf))
        moss = (f'<div class="pos" data-in="{tM}" data-out="{tC}" style="left:410px;top:130px;width:1100px">{shot("mosseri", 1100, tM)}'
                f'<div class="namecard" data-in="{tM + 0.5:.2f}"><b>Adam Mosseri</b><span>Head of Instagram</span></div></div>')
        reach = (f'<div class="pos" data-in="{tC}" style="left:860px;top:200px">'
                 f'<div class="insights"><div class="inh">Reach</div><div class="inbig">12,480 <span>accounts reached</span></div>'
                 f'<div class="inrow" data-in="{tC + 0.4:.2f}"><span>Followers</span><span>18%</span></div><div class="inbar"><i style="width:18%"></i></div>'
                 f'<div class="inrow" data-in="{tU}"><span>Non-followers</span><span>82%</span></div><div class="inbar"><i class="b" style="width:82%"></i></div>'
                 f'<div class="innote">Example numbers, Instagram&#39;s Insights layout</div></div></div>'
                 f'<div class="pos" style="left:110px;top:170px;display:flex;flex-direction:column;gap:20px;width:700px">'
                 f'{el("div", "display h2", "Rule 1: each <em>surface</em>", tC)}'
                 f'{blt("Connected reach: your followers", tC)}{blt("Unconnected reach: people who don&#39;t follow you", tU)}'
                 f'{blt("Watch time, likes and DM sends", tD)}{blt("Make reels people send to a friend", tF, "ok")}</div>')
        return (f'<div class="pos" style="left:110px;right:110px;top:120px">'
                f'{el("div", "display h2", "Rule 1: each <em>surface</em> is ranked separately", 0.2, style="text-align:center").replace("data-in", f"data-out=\"{tM}\" data-in")}'
                f'<div class="surfrow">{cards}</div></div>{moss}{reach}')
    add("s08g", 8, [0], "", rule1)
    add("s08h", 8, [0], IG, lambda c: bstage("Rule 2: <em>original</em> variations", 0.2, [
        blt("1. Original content, with meaningful variations on the original video", c.at("original variations")),
        blt("2. No watermarks, no blurry footage: a clear video", c.at("watermarks"), "bad"),
        blt("3. Export it through CapCut", c.at("CapCut"), "ok")], shot("reels", 520, 0.4), gap=60))
    add("s08i", 8, [0], IG, lambda c: bstage("Rule 2: <em>original</em> variations", 0.05, [
        blt("1. Original content, with meaningful variations on the original video", 0.05),
        blt("2. No watermarks, no blurry footage: a clear video", 0.05, "bad"),
        blt("3. Export it through CapCut", 0.05, "ok"),
        blt("4. Not just a face or motion-control character swap", c.at("character swap"), "bad"),
        blt("Same audio and script: easy for Instagram to spot", c.at("same audio"), "bad"),
        blt("Use it as a reference: your own cuts, script and audio", c.at("own cuts"), "ok")], shot("reels", 520, 0.05), gap=60, tight=True))
    add("s08j", 8, [0], IG, lambda c: rows(c, "Rule 3: test on <em>strangers</em>", [
        stat("Trial reels", "Shown to non-followers", c.at("trial reels are for")),
        stat("Your grid", "Untouched until it works", c.at("without touching")),
        stat("Professional account", "about 200 followers", c.at("200 followers")),
        stat("Personal account", "1,000 followers", c.at("thousand followers"))]))
    def rule4(c):
        tS, tC, tB, tA = c.at("usernames"), c.at("second slide"), c.at("engagement baits"), c.at("account status")
        good = igpost("lucy-gaming.png", "lucy", 'late night ranked grind before class 🎮 <span class="tag">Austin, Texas · #gamergirl #utaustin</span>',
                      tS, 400, out=tB, foot=f'<div class="igok" data-in="{tS + 0.8:.2f}">{gi("check", 26, "#22c55e", 2.6)} Words people search</div>')
        bait = igpost("lucy-goth.png", "lucy", 'Comment YES if you agree 👇👇', tB, 400,
                      foot=f'<div class="igbad" data-in="{tB + 0.8:.2f}">Engagement bait: limits your reach</div>'
                           f'<svg class="strike" viewBox="0 0 400 40" data-in="{tB + 0.6:.2f}"><path class="wire bad" d="M 10 20 L 390 20"/></svg>')
        bait = bait.replace('class="igpost"', 'class="igpost over"', 1)
        return bstage("Rule 4: <em>searchable</em> captions", 0.2, [
            blt("Search reads usernames, bios, captions and locations", tS),
            blt("A strong second slide on carousels", tC),
            blt("No engagement bait", tB, "bad"),
            blt("Check your Account Status", tA, "ok")], f'<div class="rel" style="width:440px;height:760px">{good}{bait}</div>')
    add("s08k", 8, [0], IG, rule4)
    add("s08l", 8, [0], IG, lambda c: bstage("What makes a reel <em>work</em>", 0.2, [
        blt("The hook: the first 2 to 3 seconds", c.at("the hook")),
        blt("The hold: a reason to stay through the middle", c.at("the hold")),
        blt("The payoff: worth finishing, sharing, rewatching", c.at("the payoff")),
        blt("Most people lose everybody in the middle", c.at("lose everybody"), "bad"),
        blt("Check watch time, likes and sends in Insights", c.at("watch time"), "ok")], shot("reels", 520, 0.4), tight=True))
    add("s08m", 8, [0], IG, lambda c: column(h2("Formats with <em>personality</em>", 0.2),
        line(chip("Talking to the camera", c.at("Talking to the camera")), chip("Clips in the car", c.at("in the car")),
             chip("Street interviews", c.at("street interviews"))),
        line(chip("Her job or her hobby", c.at("her job")), chip("Outfit changes", c.at("outfit changes")))))
    add("s08n", 8, [0], IG, lambda c: column(el("div", "display h1", "Curiosity, not <em>satisfaction</em>", c.at("curiosity")),
        line(chip("Body as the whole point", c.at("too much body"), "failed"), chip("Sexual poses and close-ups", c.at("sexual poses"), "failed"),
             chip("Account status flagged", c.at("account status"), "failed")),
        line(chip("“I want to know more about her”", c.at("know more about her")))))
    add("s08o", 8, [0], IG, lambda c: rows(c, "How much to <em>post</em>", [
        stat("People post", "1 to 5 reels a day", c.at("one good reel")),
        stat("First month", "Build up from 1 to 2 a day", c.at("first month")),
        stat("Boosting", "Optional, about $30 a day, US only", c.at("$30")),
        stat("Careful", "It can get addictive", c.at("addicted"), cls="bad"),
        stat("Boost", "Once you know what goes viral", c.at("what goes viral"))]))

    # the link
    add("s08p", 8, [0], LINK, lambda c: f'<div class="stage">{big("30–40%", "US audience", c.at("above"))}<div class="col">'
        + h2("Before the <em>link</em>", c.at("more stable platform"))
        + el("div", "lead", "The rest of your top locations: first-tier countries, like the UK and Europe.", c.at("first-tier")) + "</div></div>")
    add("s08q", 8, [0], LINK, lambda c: rows(c, "When to add the <em>link</em>", [
        stat("Day one", "No link", c.at("day one"), cls="bad"),
        stat("New accounts", "Lower trust scores", c.at("trust scores"), cls="bad"),
        stat("First", "Post for a couple of weeks", c.at("couple weeks")),
        stat("Then", "Start with your story", c.at("link in your story"), on=c.at("link in your story"))]))
    def linksites(c):
        tB = c.at("link ban waves")
        x = (f'<svg class="xmark" viewBox="0 0 150 150"><path class="wire bad" d="M 22 22 L 128 128" data-draw="{tB}|0.4"/>'
             f'<path class="wire bad" d="M 128 22 L 22 128" data-draw="{tB + 0.2:.2f}|0.4"/></svg>')
        tiles = [(f'<div class="wtile" style="width:150px;height:150px;background:#111;color:#fff;font-size:30px;font-weight:800">link.me</div>', "Link.me"),
                 (icon("linktree", 150), "Linktree"),
                 (f'<div class="wtile" style="width:150px;height:150px;background:#6d28d9;color:#fff;font-size:30px;font-weight:800">linkboo</div>', "Linkboo")]
        row = "".join(f'<div class="ltile" data-in="{c.at(cue)}">{t}{x}<div class="flowlab" style="font-size:26px">{cue}</div></div>' for t, cue in tiles)
        return column(
            f'<div style="display:flex;gap:70px;justify-content:center">{row}</div>',
            line(chip("Link ban waves: accounts taken down", tB, "failed")),
            f'<div style="display:flex;gap:30px;align-items:center">{icon("cloudflare", 110, c.at("Cloudflare"))}'
            + stat("What we recommend", "A custom domain on Cloudflare", c.at("custom domain"), on=c.at("Claude Code")) + "</div>",
            line(chip("I build mine with Claude Code", c.at("Claude Code")), chip("Still not in your bio", c.at("in your bio"))), gap=34)
    add("s08r", 8, [0], LINK, linksites)
    add("s08s", 8, [0], LINK, lambda c: bstage("Where the link <em>goes</em>", 0.2, [
        blt("Link in bio: the riskiest", c.at("Number one"), "bad"),
        blt("Link in your highlights", c.at("Number two")),
        blt("Link in your stories: the safest, repost when it expires", c.at("number three"), "ok"),
        blt("A broadcast channel: too new to call", c.at("broadcast channel"))], shot("stimkybun", 760, 0.4)))
    def flow2(c):
        t1, t2 = c.at("first method"), c.at("second method")
        direct, via = "M 790 520 L 1440 520", "M 790 480 C 900 480 940 330 1040 330 L 1120 330 C 1240 330 1300 480 1440 480"
        return (f'<svg class="full" viewBox="0 0 1920 1080" style="overflow:visible">'
                f'<path id="wi" class="wire" d="M 330 500 L 450 500" data-draw="0.4|0.6"/>'
                f'<path id="wd" class="wire" d="{direct}" data-draw="{t1}|1.0"/><path id="wv" class="wire" d="{via}" data-draw="{t2}|1.2"/>'
                + "".join(f'<circle class="dot travel" r="9" data-travel="wd|{t1 + 1.0 + k * 0.7:.2f}|2.1"/>' for k in range(3))
                + "".join(f'<circle class="dot travel" r="9" data-travel="wv|{t2 + 1.2 + k * 0.8:.2f}|2.4"/>' for k in range(3))
                + '</svg>'
                f'<div class="node" data-in="0.2" style="left:170px;top:420px">{icon("instagram", 150)}<div class="flowlab">Instagram</div></div>'
                f'<div class="glass" data-in="0.4" style="left:455px;top:440px;width:330px;padding:26px 30px"><div class="flowlab" style="text-align:left;white-space:nowrap;text-transform:none;letter-spacing:0;color:#fff;font-size:32px">Your link page</div>'
                f'<div class="cap" style="font-size:26px;margin-top:8px">your own domain</div></div>'
                f'<div class="node" data-in="{t2}" style="left:960px;top:40px">{icon("telegram", 130)}<div class="flowlab">Telegram channel<br><span class="cap" style="font-size:24px">broadcast only</span></div></div>'
                f'<div class="node" data-in="{t1}" style="left:1450px;top:395px">{icon("fanvue", 210)}<div class="flowlab big">Fanvue</div></div>')
    add("s08t", 8, [0], LINK, flow2)
    add("s08u", 8, [0], LINK, lambda c: bstage("Why we chat only in <em>Fanvue</em>", 0.2, [
        blt("Filter the audience down to paying customers", c.at("filter that audience")),
        blt("No hours on people who won&#39;t spend", c.at("willing to spend"), "bad"),
        blt("A subscription price gate on Fanvue", c.at("price gate"), "ok")],
        f'<div class="rel" style="width:780px;height:680px">{shot("fv-chat-convo", 380, 0.3, x=0, y=0)}'
        f'{shot("fv-chat-spend", 600, c.at("willing to spend"), x=180, y=300)}<div class="pos" style="left:560px;top:20px">{icon("fanvue", 150, 0.3)}</div></div>'))
    add("s08v", 8, [0], LINK, lambda c: rows(c, "The Telegram <em>channel</em>", [
        stat("Content", "A bit more suggestive than Instagram", c.at("slightly more suggestive")),
        stat("Posting", "Regularly", c.at("channel regularly")),
        stat("Pinned", "Teasing photo, Fanvue link, call to action", c.at("pin one post")),
        stat("Safer", "Harder to take down, you keep your fans", c.at("harder to take down"), on=c.at("still keep the fans"))],
        left=icon("telegram", 220, 0.2)))
    add("s08w", 8, [0], LINK, lambda c: bstage("One call to <em>action</em>", 0.2, [
        blt("One call to action on the link page", c.at("one call to action"), "ok"),
        blt("Telegram may be a bit safer than Fanvue", c.at("Telegram link is a bit safer")),
        blt("Bouncy accepts custom domains", c.at("Bouncy")),
        blt("Your own site: in the community", c.at("private community"), "ok")],
        f'<div class="rel" style="width:760px;height:700px">{shot("slt-linkpage", 360, 0.3, x=0, y=60)}'
        f'<div class="pos arrowr" data-in="{c.at("one call to action") + 0.4:.2f}" style="left:400px;top:330px">→</div>'
        f'<div class="pos" style="left:520px;top:280px">{icon("fanvue", 170, c.at("one call to action") + 0.7)}</div></div>'))

    # 10. Fanvue
    add("s10a", 10, [0], FV, lambda c: bstage("Setting up <em>Fanvue</em>", 0.2, [
        blt("Sign up and press Become a creator", c.at("become a creator")),
        blt("Say it&#39;s an AI account", c.at("AI account")),
        blt("ID check as yourself, not the character", c.at("ID check")),
        blt("Your identity stays private to Fanvue", c.at("stays private"), "ok")], icon("fanvue", 300, 0.3)))
    add("s10b", 10, [0], FV, None)
    add("s10c", 10, [0], FV, lambda c: rows(c, "Your <em>page</em>", [
        stat("Profile", "Photo, banner, short bio", c.at("profile photo")),
        stat("Intro video", "Under 30 seconds", c.at("intro video")),
        stat("Before any traffic", "A pinned welcome post + 4 to 10 posts", c.at("welcome post")),
        stat("Include", "One paid post", c.at("one paid post")),
        stat("Empty page", "Looks like a scam", c.at("empty page"), cls="bad")]))
    add("s10d", 10, [0], FV, lambda c: bstage("Your page in <em>layers</em>", 0.2, [
        blt("The wall: full and teasing, but safe", c.at("the wall")),
        blt("Subscribers: regular sets and daily-life posts", c.at("subscribers get")),
        blt("It feels like following her real life", c.at("real life")),
        blt("Posting regularly improved my retention", c.at("retention"), "ok")], icon("fanvue", 300, 0.3)))
    add("s10e", 10, [0], FV, lambda c: rows(c, "<em>Pricing</em>", [
        stat("Free trial", "7 days, about 100 spots", c.at("free trial promo")),
        stat("On the trial", "A card is required", c.at("payment method")),
        stat("Subscription", "about $5 to $9", c.at("five to nine")),
        stat("Higher price", "Fewer fans, more buyers", c.at("fewer number")),
        stat("Measure", "Profit per hour of chatting", c.at("profit per hour"), on=c.at("profit per hour"))]))
    add("s10f", 10, [0], FV, lambda c: title(c, "The welcome <em>message</em>", "One warm line and one easy question.", 0.3, c.at("One warm line")))

    # 11. Chatting
    add("s11a", 11, [0], CHAT, None)
    add("s11b", 11, [0], CHAT, lambda c: bstage("Do the chatting <em>yourself</em>", 0.2, [
        blt("In the beginning, even for a few weeks", c.at("few weeks")),
        blt("Then you can tell if a chatter does a good job", c.at("no way of telling"), "ok"),
        blt("And hiring gets easier", c.at("hard time hiring"))],
        f'<div class="rel" style="width:780px;height:680px">{shot("fv-chat-convo", 380, 0.3, x=0, y=0)}'
        f'{shot("fv-chat-spend", 600, 0.8, x=180, y=300)}<div class="pos" style="left:560px;top:20px">{icon("fanvue", 150, 0.3)}</div></div>'))
    add("s11c", 11, [0], CHAT, lambda c: bstage("Our chatting <em>team</em>", 0.2, [
        blt("English-speaking countries only", c.at("speaking")),
        blt("We also create the full NSFW content", c.at("NSFW"), "ok"),
        blt("An excellent track record", c.at("track record")),
        blt("Interested? Let AJ and me know", c.at("let AJ"), "ok")],
        f'<div class="pcol" data-in="0.3"><div class="shot" style="width:640px"><img src="img/purchases.png"></div>'
        f'<div class="fname">AJ&#39;s chatting</div></div>'))
    add("s11d", 11, [0], CHAT, lambda c: rows(c, "Reply <em>quickly</em>", [
        stat("He's subscribed to", "A bunch of other girls", c.at("bunch of other girls")),
        stat("Priority", "New subscribers", c.at("new subscriber")),
        stat("Start with", "A warm message and a simple question", c.at("warm message")),
        stat("Learn", "His job, hobbies, where he's from", c.at("his job"), on=c.at("every fan the same"))]))
    add("s11e", 11, [0], CHAT, lambda c: bstage("Sort and <em>label</em> them", 0.2, [
        blt("Quick buyer: short and direct", c.at("quick buyer")),
        blt("Wants connection: the conversation first", c.at("wants connection")),
        blt("The whale: your best attention", c.at("whale"), "ok"),
        blt("Time-waster: don&#39;t pour hours in", c.at("time waster"), "bad")],
        f'<div class="pcol" data-in="{c.at("whale")}"><div class="shot" style="width:560px;background:#151515"><img src="img/ig-chat-whale.png"></div>'
        f'<div class="whalecap">$33,659 from <em>one person</em>: one whale</div></div>'))
    add("s11f", 11, [0], CHAT, lambda c: column(h2("Notes on <em>every</em> fan", c.at("keep notes")),
        line(chip("His job", c.at("his job")), chip("His city", c.at("his city")), chip("His time zone", c.at("time zone")), chip("What he likes", c.at("what he likes"))),
        line(chip("“How's your dog doing?”", c.at("his dog"))),
        line(chip("Being remembered is what he pays for", c.at("being remembered")))))
    add("s11g", 11, [0], CHAT, lambda c: bstage("The <em>ladder</em>", 0.2, [
        blt("Cheaper wasn&#39;t easier to sell", c.at("cheaper"), "bad"),
        blt("A warm welcome and a question", c.at("warm welcome")),
        blt("One free tease", c.at("free tease")),
        blt("Then up, step by step: faster if he buys fast", c.at("step by step")),
        blt("Never everything at once", c.at("never give everything"), "bad")], shot("fv-chat-convo", 460, 0.3)))
    add("s11h", 11, [0], CHAT, lambda c: f'<div class="stage">{big("Regulars", "fans who feel a real connection", c.at("handful of regular"))}<div class="col">'
        + chip("Not every message about buying", c.at("every message about buying"), "failed")
        + h2("Steady <em>months</em>", c.at("steady income"))
        + el("div", "lead", "Even if Instagram has a bad month, or takes your account down.", c.at("bad month")) + "</div></div>")

    # 9. Where we make the content (part 4, played as the last topic, before the outro)
    CT = "THE CONTENT"
    mt = lambda name, bg, fg, t: f'<div class="mtile" data-in="{t}" style="background:{bg};color:{fg}">{name}</div>'
    photo = lambda img, w, h, t, cap="", pos="50% 20%": (f'<div class="pcol" data-in="{t}"><div class="photo" style="width:{w}px;height:{h}px">'
                                                       f'<img src="img/{img}" style="object-position:{pos}"></div>{cap}</div>')
    add("s09a", 9, [0], CT, lambda c: bstage("Where we make the <em>content</em>", 0.2, [
        blt("A lot of people pay for the wrong platforms", c.at("spent money"), "bad"),
        blt("Everything is made in our local app", c.at("local app")),
        blt("Two parts: the photos and the videos", c.at("two parts"))],
        f'<div class="pcol" data-in="{c.at("local app")}">{shot("app-videos-apis", 860, c.at("local app"))}'
        f'</div>'))
    add("s09b", 9, [0], CT, lambda c: bstage("Three image <em>models</em>", 0.2, [
        blt("Seedream 5.5", c.at("Seedream 5.5")), blt("Nano Banana Pro", c.at("Nano Banana Pro")),
        blt("Krea 2, open source, for me sometimes", c.at("Krea 2")),
        blt("The exact techniques: in the community", c.at("private community"), "ok")],
        '<div class="col" style="gap:24px;align-items:center"><div class="fan">' + photo("lucy-goth.png", 220, 330, 0.4) + photo("lucy-phone.png", 220, 330, 0.55)
        + photo("lucy-gaming.png", 220, 330, 0.7) + '</div><div class="mrow">'
        + mt("Seedream 5.5", "#1f6feb", "#fff", c.at("Seedream 5.5")).replace("width: 300px", "") + mt("Nano Banana Pro", "#fbbc04", "#111", c.at("Nano Banana Pro"))
        + mt("Krea 2", "#111", "#fff", c.at("Krea 2")) + "</div></div>"))
    add("s09c", 9, [0], CT, lambda c: bstage("Seedream 5.5 on <em>kie</em> or WaveSpeed", 0.2, [
        blt("Through the API: fully uncensored", c.at("through an API"), "ok"),
        blt("On their own websites: censored", c.at("directly inside the website"), "bad"),
        blt("That&#39;s why we built the app", c.at("built an app"))],
        f'<div class="rel" style="width:800px;height:640px">{shot("site-kie", 700, c.at("kie or WaveSpeed"), x=0, y=0)}'
        f'{shot("site-wavespeed", 700, c.at("kie or WaveSpeed") + 0.6, x=100, y=290)}</div>'))
    add("s09d", 9, [0], CT, lambda c: bstage("After the <em>photo</em>", 0.2, [
        blt("A phone-camera look, if you like it", c.at("phone-camera look")),
        blt("Rename the file before you upload", c.at("file names")),
        blt("Remove the metadata", c.at("metadata")),
        blt("Our app does both; or build yours with Claude Code", c.at("Claude Code"), "ok")],
        '<div class="fan">'
        + photo("lucy-goth.png", 300, 450, 0.4, '<div class="fname">Seedream 5.5 output<br><span>ffeeab1b…__seedream-5-5_1.png</span></div>', "50% 10%")
        + photo("ig-lucy-phonelook.jpg", 300, 450, c.at("phone-camera look"), '<div class="fname">Phone look, renamed<br><span>c2f3cd3b-e4c9-….jpeg</span></div>', "50% 10%")
        + "</div>"))
    add("s09e", 9, [0], CT, lambda c: bstage("Photos: mostly <em>Seedream 5.5</em>", 0.2, [
        blt("About 3 to 4 cents a photo", c.at("three to four cents"), "ok"),
        blt("Nano Banana Pro: higher quality, non-NSFW", c.at("higher quality"))],
        photo("lucy-gaming.png", 420, 560, 0.4)))
    add("s09f", 9, [0], CT, lambda c: bstage("All you need to <em>remember</em>", 0.2, [
        blt("kie or WaveSpeed, through an API", c.at("kie or WaveSpeed")),
        blt("As a local app on your computer", c.at("local app")),
        blt("Or a web app on Cloudflare, for your chatters", c.at("Cloudflare"), "ok")],
        f'<div class="rel" style="width:860px;height:560px">{shot("app-videos-apis", 820, 0.4, x=0, y=0)}'
        f'<div class="pos" style="left:560px;top:330px">{icon("cloudflare", 190, c.at("Cloudflare"))}</div></div>'))
    add("s09g", 9, [0], CT, lambda c: bstage("Videos: <em>Wan 3</em> and Seedance", 0.2, [
        blt("Wan 3", c.at("Wan 3")), blt("Seedance", c.at("Seedance")),
        blt("MiniMax H3, for a tighter budget", c.at("MiniMax H3"), "ok"),
        blt("On kie, WaveSpeed or Higgsfield", c.at("either kie"))],
        f'<div class="col" style="gap:16px;align-items:center">{frame("app_nurse", 640, 504, 0.3)}'
        f'</div>'))
    add("s09h", 9, [0], CT, lambda c: bstage("Update: <em>Higgsfield</em>", 0.2, [
        blt("Now censoring a lot of NSFW prompts", c.at("censoring"), "bad"),
        blt("Seedance: restricted there for a while", c.at("restricted model"), "bad"),
        blt("Wan 3: now blocked for NSFW", c.at("blocked"), "bad"),
        blt("Black Friday is over: not the cheapest", c.at("Black Friday"), "bad")],
        f'<div class="col" style="gap:18px;align-items:center">{shot("site-higgsfield", 700, 0.4)}'
        f'<div class="reelrow2">{reel("sky_hike", 200, 356, 0.8)}{reel("sky_adhd", 200, 356, 1.1)}</div>'
        f'</div>'))
    add("s09i", 9, [0], CT, lambda c: bstage("NSFW video: <em>kie</em>", 0.2, [
        blt("Wan 3: mostly on kie and WaveSpeed", c.at("mostly use kie")),
        blt("Fully uncensored: kie is the best", c.at("kie is the best"), "ok"),
        blt("Your own kie API key, inside the app", c.at("own kie API")),
        blt("reAPI: sometimes censors NSFW", c.at("reAPI"), "bad"),
        blt("Most reliable: kie and WaveSpeed", c.at("most reliable")),
        blt("I use kie most: it&#39;s the cheapest", c.at("use kie the most"), "ok")],
        f'<div class="col" style="gap:16px;align-items:center"><div class="reelrow2">{reel("sky_n1", 250, 444, 0.3)}{reel("sky_breath", 250, 444, 0.6)}{reel("sky_reflex", 250, 444, 0.9)}</div>'
        f'</div>', tight=True))
    add("s09j", 9, [0], CT, lambda c: bstage("Open source: <em>Krea 2</em>", 0.2, [
        blt("My own character LoRA", c.at("LoRA")),
        blt("On my own GPU server", c.at("GPU server")),
        blt("Hundreds of images an hour", c.at("hundreds of images")),
        blt("For mass content: Threads, X and the rest", c.at("mass generate"), "ok")],
        '<div class="lgrid">' + "".join(photo(i, 230, 300, 0.4 + k * 0.15) for k, i in enumerate(
            ["lucy-goth.png", "lucy-phone.png", "lucy-gaming.png", "lucy-face.jpg", "ig-lucy-phonelook.jpg", "lucy-goth.png"])) + "</div>"))
    add("s09k", 9, [0], CT, lambda c: bstage("For <em>beginners</em>", 0.2, [
        blt("Mass generation won&#39;t grow your Instagram", c.at("mass generation"), "bad"),
        blt("Own GPU? The LoRA guide is in the community", c.at("full guides"), "ok")], photo("lucy-face.jpg", 460, 520, 0.4)))

    # 14. Wrap up
    add("s14a", 14, [0], "WRAP UP", None)


CSS = """
#cam { position: absolute; inset: 0; transform-origin: 50% 46%; }
.hudlogo { position: absolute; top: 50px; left: 70px; }
.where { position: absolute; top: 58px; right: 80px; font-size: 34px; color: var(--muted); }
.sub { bottom: 64px; }   /* no time bar, ever */
.stage { position: absolute; left: 110px; right: 110px; top: 140px; bottom: 200px; display: flex; align-items: center; justify-content: center; gap: 80px; }
.col { display: flex; flex-direction: column; gap: 20px; }
.rel { position: relative; flex: none; }
.h1 { font-size: 124px; } .h2 { font-size: 74px; }
.lead { font-size: 40px; color: var(--muted); margin-top: 24px; line-height: 1.3; max-width: 1050px; font-weight: 500; }
.stat { min-width: 820px; font-size: 34px; padding: 18px 30px; } .stat .v { font-size: 44px; }
.stat.on { border-color: var(--edge-on); box-shadow: 0 0 30px rgb(246 127 27 / .75), 0 0 90px rgb(246 127 27 / .35); }
.stat.bad .v { color: var(--failed); }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px 40px; } .grid2 .stat { min-width: 760px; }
.chips { display: grid; grid-template-columns: repeat(4, auto); gap: 24px; justify-content: center; margin-top: 54px; }
.chip.failed { color: var(--failed); border-color: rgb(239 68 68 / .7); }
.big { padding: 40px 54px; text-align: center; } .bignum { display: block; font-size: 150px; font-weight: 800; letter-spacing: -.04em; line-height: 1; }
.cap { font-size: 36px; color: var(--muted); font-weight: 600; margin-top: 16px; }
.frame img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: top; }
.todo { border-style: dashed; display: grid; place-items: center; color: var(--muted); font-size: 36px; text-align: center; line-height: 1.5; }
.vwire { width: 3px; height: 240px; background: var(--wire); box-shadow: 0 0 8px #f89722, 0 0 20px rgb(246 127 27 / .7); }
.glass .label { line-height: 1.2; }
.chip.ichip { gap: 18px; padding: 12px 30px 12px 12px; } .chip.ichip .appicon { box-shadow: none; }
.appicon { display: grid; place-items: center; border-radius: 24%; box-shadow: 0 6px 24px rgb(0 0 0 / .5), 0 0 0 2px rgb(255 255 255 / .06); flex: none; }
.icongrid { display: grid; grid-template-columns: repeat(3, 104px); gap: 26px; margin-top: 22px; }
.node { position: absolute; display: flex; flex-direction: column; align-items: center; gap: 16px; }
.flowlab { font-size: 32px; font-weight: 700; color: #fff; text-align: center; } .flowlab.big { font-size: 44px; }
.glass .flowlab { text-align: left; color: var(--muted); text-transform: uppercase; letter-spacing: .12em; font-size: 26px; }
.tab { font-variant-numeric: tabular-nums; }
.bullets { position: absolute; left: 110px; top: 250px; display: flex; flex-direction: column; gap: 22px; max-width: 820px; }
.bul { font-size: 40px; font-weight: 700; color: #fff; background: rgb(255 255 255 / .05); border-left: 6px solid var(--flame-to);
       padding: 14px 28px; border-radius: 10px; box-shadow: 0 8px 30px rgb(0 0 0 / .35); }
.bul.bad { border-left-color: var(--failed); }
.phone { position: absolute; border-radius: 50px; background: #0c0c0c; padding: 14px; border: 2px solid rgb(255 255 255 / .18);
         box-shadow: 0 0 0 9px #1b1b1b, 0 30px 80px rgb(0 0 0 / .7), 0 0 70px rgb(246 127 27 / .18); }
.screen { position: relative; width: 100%; height: 100%; border-radius: 38px; overflow: hidden; background: #141414; }
.scr { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; gap: 22px; padding: 60px 22px 22px; background: #141414; }
.stitle { font-size: 30px; font-weight: 800; color: #fff; text-align: center; line-height: 1.2; }
.small { font-size: 22px; color: #aaa; font-weight: 600; display: flex; align-items: center; gap: 8px; }
.acct { position: relative; display: flex; align-items: center; gap: 14px; width: 100%; padding: 18px 16px; border-radius: 18px; background: #222;
        border: 2px solid rgb(255 255 255 / .1); font-size: 23px; font-weight: 700; color: #fff; }
.acct.on { border-color: var(--failed); box-shadow: 0 0 26px rgb(239 68 68 / .65); background: #2a1515; }
.acct.swap { position: absolute; inset: -2px; width: auto; background: #1d2a1f; border-color: rgb(34 197 94 / .6); }
.flagpin { position: absolute; right: 12px; top: -22px; }
.det { position: absolute; right: 10px; bottom: -16px; font-size: 16px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
       background: var(--failed); color: #fff; padding: 3px 10px; border-radius: 8px; }
.linkrow { display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: 700; color: var(--flame-to); }
.dot.g { width: 14px; height: 14px; border-radius: 50%; background: #22c55e; flex: none; }
.radar { position: absolute; border-radius: 50%; }
.radar .ring { position: absolute; border-radius: 50%; border: 2px solid rgb(8 102 255 / .45); box-shadow: inset 0 0 30px rgb(8 102 255 / .12); }
.radar .sweep { position: absolute; inset: 0; border-radius: 50%; background: conic-gradient(from 0deg, rgb(8 102 255 / .55), rgb(8 102 255 / 0) 70deg, transparent 360deg); }
.radar .rc { position: absolute; inset: 0; display: grid; place-items: center; }
.hello { font-size: 92px; font-weight: 300; color: #fff; letter-spacing: -.02em; }
.bars { display: flex; align-items: flex-end; gap: 18px; height: 200px; margin-top: 40px; }
.bar { width: 40px; border-radius: 8px; background: var(--flame-to); box-shadow: 0 0 24px rgb(246 127 27 / .7); }
.big5g { font-size: 72px; font-weight: 800; color: var(--flame-to); margin-top: 16px; }
.tabs { position: relative; display: flex; width: 100%; font-size: 24px; font-weight: 700; color: #ddd; }
.tabs span { flex: 1; text-align: center; padding-bottom: 12px; }
.uline { position: absolute; left: 0; bottom: 0; width: 50%; height: 4px; border-radius: 2px; background: var(--flame-to); } .uline.r { left: 50%; }
.field { position: relative; width: 100%; height: 64px; border-radius: 14px; background: #222; border: 2px solid rgb(255 255 255 / .12);
         font-size: 22px; color: #bbb; font-weight: 600; }
.field span { position: absolute; inset: 0; display: flex; align-items: center; gap: 10px; padding: 0 16px; }
.lockb { display: flex; align-items: center; gap: 14px; margin-top: 18px; padding: 14px 18px; border-radius: 16px; background: rgb(246 127 27 / .12);
         border: 2px solid rgb(246 127 27 / .6); font-size: 21px; font-weight: 700; color: #fff; }
.bubble { position: absolute; width: 260px; display: flex; flex-direction: column; align-items: center; padding: 40px 0 26px;
          border-radius: 30px; background: rgb(255 255 255 / .04); border: 2px solid rgb(255 255 255 / .12); }
.bubble .slash { position: absolute; left: 30px; top: 30px; width: 200px; height: 200px; overflow: visible; }
.wire.bad { stroke: var(--failed); stroke-width: 10; filter: drop-shadow(0 0 8px rgb(239 68 68 / .8)); }
.photo { position: relative; flex: none; border-radius: 24px; overflow: hidden; border: 2px solid rgb(246 127 27 / .55);
         box-shadow: 0 0 40px rgb(246 127 27 / .35), 0 30px 80px rgb(0 0 0 / .6); }
.photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.photo .ph2 { position: absolute; inset: 0; }
.chip.ichip2 { display: inline-flex; align-items: center; gap: 12px; }
.irow .k { display: flex; align-items: center; gap: 18px; }
.mline { font-size: 58px; font-weight: 800; color: #fff; padding: 14px 34px; border-left: 7px solid var(--failed); border-radius: 12px;
         background: rgb(239 68 68 / .08); box-shadow: 0 0 40px rgb(239 68 68 / .15); letter-spacing: -.02em; }
.mline.dim { font-size: 40px; color: rgb(255 255 255 / .55); padding: 8px 28px; box-shadow: none; }
.brandgrid { display: grid; grid-template-columns: repeat(4, 130px); gap: 24px 16px; align-items: center; justify-items: center; }
.wtile { width: 130px; height: 120px; border-radius: 24%; display: grid; place-items: center; box-shadow: 0 6px 24px rgb(0 0 0 / .5); }
.pos { position: absolute; }
.shot { position: relative; border-radius: 18px; overflow: hidden; border: 2px solid rgb(255 255 255 / .14);
        box-shadow: 0 30px 80px rgb(0 0 0 / .6), 0 0 50px rgb(246 127 27 / .15); background: #fff; }
.shot img { display: block; width: 100%; }
.shot.pos { position: absolute; }
.reelstage { position: absolute; left: 0; right: 0; top: 170px; height: 760px; }
.reelrow { position: absolute; inset: 0; display: flex; justify-content: center; gap: 60px; }
.reelbox { display: flex; flex-direction: column; align-items: center; gap: 18px; }
.reelf { border-radius: 26px; overflow: hidden; border: 2px solid rgb(255 255 255 / .16); box-shadow: 0 30px 80px rgb(0 0 0 / .6); background: #000; }
.reelf img { width: 100%; height: 100%; object-fit: cover; display: block; }
.reellab { font-size: 36px; font-weight: 800; color: #fff; text-align: center; padding: 8px 24px; border-radius: 12px;
           background: rgb(246 127 27 / .16); border: 2px solid rgb(246 127 27 / .7); }
.bul.ok { border-left-color: #22c55e; }
.col.tight .bul { font-size: 32px; padding: 10px 24px; } .col.tight .h2 { font-size: 64px; }
.surfrow { display: flex; gap: 34px; justify-content: center; align-items: flex-start; margin-top: 40px; }
.surf { width: 360px; display: flex; flex-direction: column; align-items: center; gap: 16px; }
.surf .shot { height: 560px; } .surf .shot img { height: 100%; object-fit: cover; object-position: top; }
.namecard { position: absolute; left: 60px; bottom: -40px; display: flex; flex-direction: column; padding: 18px 30px; border-radius: 16px;
            background: #111; border: 2px solid rgb(246 127 27 / .8); box-shadow: 0 0 40px rgb(246 127 27 / .4); }
.namecard b { font-size: 48px; color: #fff; } .namecard span { font-size: 30px; color: var(--flame-to); font-weight: 700; }
.insights { width: 940px; background: #fff; border-radius: 22px; padding: 36px 44px; color: #111; box-shadow: 0 30px 80px rgb(0 0 0 / .6); }
.inh { font-size: 34px; font-weight: 800; } .inbig { font-size: 64px; font-weight: 800; margin: 10px 0 26px; } .inbig span { font-size: 26px; color: #666; font-weight: 600; }
.inrow { display: flex; justify-content: space-between; font-size: 28px; font-weight: 700; margin-top: 18px; }
.inbar { height: 16px; border-radius: 8px; background: #eee; margin-top: 10px; overflow: hidden; }
.inbar i { display: block; height: 100%; background: #c13584; } .inbar i.b { background: #405de6; }
.innote { margin-top: 24px; font-size: 20px; color: #999; }
.profgrid { width: 760px; background: #fff; border-radius: 22px; padding: 26px; box-shadow: 0 30px 80px rgb(0 0 0 / .6); }
.pghead { font-size: 26px; font-weight: 800; color: #111; margin: 0 0 16px 6px; }
.pgrow { display: flex; gap: 8px; }
.rtile { position: relative; width: 236px; height: 420px; overflow: hidden; border-radius: 6px; }
.rtile img { width: 100%; height: 100%; object-fit: cover; object-position: top; }
.rv { position: absolute; left: 12px; bottom: 12px; display: flex; align-items: center; gap: 6px; font-size: 30px; font-weight: 800; color: #fff;
      text-shadow: 0 2px 10px rgb(0 0 0 / .8); }
.rtile.bad.on { outline: 6px solid var(--failed); box-shadow: 0 0 40px rgb(239 68 68 / .7); }
.rtile.bad.on .rv { color: #ff6b6b; }
.igpost { position: absolute; left: 0; top: 0; background: #fff; border-radius: 18px; overflow: hidden; color: #111; box-shadow: 0 30px 80px rgb(0 0 0 / .6); }
.igpost.over { left: 30px; top: 40px; }
.igh { display: flex; align-items: center; gap: 12px; padding: 14px 16px; font-size: 22px; }
.igh img { width: 40px; height: 40px; border-radius: 50%; object-fit: cover; object-position: 50% 15%; }
.igimg { height: 430px; } .igimg img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 20%; display: block; }
.iga { display: flex; gap: 16px; padding: 14px 16px 6px; }
.igc { padding: 4px 16px 16px; font-size: 22px; line-height: 1.35; } .igc .tag { color: #00376b; }
.igok { margin: 0 16px 16px; display: flex; gap: 8px; align-items: center; font-size: 20px; font-weight: 800; color: #15803d; }
.igbad { margin: 0 16px 16px; font-size: 20px; font-weight: 800; color: #dc2626; }
.strike { position: absolute; left: 0; bottom: 92px; width: 400px; height: 40px; overflow: visible; }
.ltile { position: relative; display: flex; flex-direction: column; align-items: center; gap: 14px; }
.ltile .xmark { position: absolute; left: 0; top: 0; width: 150px; height: 150px; overflow: visible; }
.reelrow2 { display: flex; gap: 22px; }
.whalecap { font-size: 40px; font-weight: 800; color: #fff; } .whalecap em { font-style: normal; color: var(--flame-to); }
.mrow { display: flex; gap: 14px; } .mrow .mtile { width: 220px; height: 84px; font-size: 24px; border-radius: 18px; }
.arrowr { font-size: 90px; font-weight: 900; color: #f89722; text-shadow: 0 0 24px rgb(246 127 27 / .9); }
.mtile { width: 300px; height: 120px; border-radius: 24px; display: grid; place-items: center; font-size: 34px; font-weight: 800;
         letter-spacing: -.01em; box-shadow: 0 10px 40px rgb(0 0 0 / .5); }
.mgrid { display: flex; flex-direction: column; gap: 26px; }
.fan { display: flex; gap: 26px; align-items: flex-start; }
.pcol { display: flex; flex-direction: column; align-items: center; gap: 14px; }
.fname { font-size: 24px; font-weight: 800; color: #fff; text-align: center; line-height: 1.3; }
.fname span { font-size: 18px; font-weight: 600; color: var(--muted); font-family: "Geist Mono", monospace; }
.lgrid { display: grid; grid-template-columns: repeat(3, 230px); gap: 16px; }
.toc { min-width: 1150px; justify-content: flex-start; gap: 34px; padding: 16px 30px; }
.toc .tl { display: flex; align-items: center; gap: 18px; font-size: 42px; font-weight: 700; color: #fff; }
.toc .tl .appicon { box-shadow: none; }
.sectitle { position: absolute; z-index: 2; left: 0; right: 0; top: 46px; text-align: center; font-size: 64px; font-weight: 800; letter-spacing: -.02em; color: #fff; }
.sectitle em { font-style: normal; color: var(--flame-to); }
.blist { display: flex; flex-direction: column; gap: 10px; margin-top: 16px; font-size: 30px; font-weight: 700; color: #fff; }
.blist div::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: var(--flame-to); margin: 0 14px 4px 0; }
.blist .muted { display: block; font-size: 22px; font-weight: 600; margin: 2px 0 0 24px; }
.money { font-size: 210px; font-weight: 800; letter-spacing: -.04em; line-height: 1; } .money span { display: inline-block; }
.money em { font-style: normal; color: var(--flame-to); }
[data-in] { opacity: 0; }
"""

JS = """
const D=%(D)s,T0=%(T0)s,TOTAL=%(TOTAL)s,SUBS=%(SUBS)s,Y=1042;
const ex=p=>p<=0?0:p>=1?1:1-Math.pow(2,-10*p), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2, cl=v=>Math.min(1,Math.max(0,v));
const els=[...document.querySelectorAll('[data-in]')], ons=[...document.querySelectorAll('[data-on]')];
const wires=[...document.querySelectorAll('[data-draw]')].map(e=>{const L=e.getTotalLength();e.style.strokeDasharray=L;const[a,b]=e.dataset.draw.split('|').map(Number);return[e,L,a,b]});
const counts=[...document.querySelectorAll('[data-count]')].map(e=>{const[a,b,dec,pre,suf]=e.dataset.count.split('|');return[e,+a,+b,+dec,pre,suf,+e.dataset.cin]});
const seqs=[...document.querySelectorAll('img[data-seq]')].map(e=>{const[dir,n,fps,off]=e.dataset.seq.split('|');return[e,dir,+n,+fps,+(off||0)]});
const spins=[...document.querySelectorAll('[data-spin]')].map(e=>{const[a,per]=e.dataset.spin.split('|');return[e,+a,+per]});
const travel=[...document.querySelectorAll('[data-travel]')].map(e=>{const[id,a,per]=e.dataset.travel.split('|');const p=document.getElementById(id);return[e,p,p.getTotalLength(),+a,+per]});
const cam=document.getElementById('cam'),sub=document.getElementById('sub');
window.seek=async t=>{
  const out=t>D-0.22?Math.pow(cl((t-(D-0.22))/0.22),3):0;
  for(const e of els){const p=ex((t-(+e.dataset.in))/0.5),q=e.dataset.out?1-ex((t-(+e.dataset.out))/0.4):1;e.style.opacity=p*q*(1-out);e.style.transform='translateY('+((1-p)*36-out*16)+'px)'}
  for(const[e,a,per]of spins)e.style.transform='rotate('+(Math.max(0,t-a)/per*360)+'deg)';
  for(const e of ons)e.classList.toggle('on',t>=+e.dataset.on);
  for(const[e,L,a,b]of wires){e.style.strokeDashoffset=L*(1-io(cl((t-a)/b)));e.style.opacity=1-out}
  for(const[e,a,b,dec,pre,suf,cin]of counts){const p=1-Math.pow(1-cl((t-cin)/0.9),4);e.textContent=pre+(a+(b-a)*p).toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})+suf}
  for(const[e,p,L,a,per]of travel){if(t<a){e.style.opacity=0;continue}const f=((t-a)%%per)/per,pt=p.getPointAtLength(L*f);e.setAttribute('cx',pt.x);e.setAttribute('cy',pt.y);e.style.opacity=Math.min(1,Math.sin(Math.PI*f)*2)*(1-out)}
  cam.style.transform='scale('+(1+0.045*t/D)+')';
  const s=SUBS.find(s=>t>=s[0]&&t<s[1]);sub.textContent=s?s[2]:'';
  await Promise.all(seqs.map(([e,dir,n,fps,off])=>{const i=Math.max(0,Math.floor((t+off)*fps))%%n+1,src=dir+'/'+String(i).padStart(5,'0')+'.jpg';if(e.dataset.cur===src)return;e.dataset.cur=src;e.src=src;return e.decode().catch(()=>{})}));
};
"""


def page(c, where, body, t0, total):
    js = JS % {"D": c.dur, "T0": round(t0, 3), "TOTAL": round(total, 3), "SUBS": json.dumps(c.subs())}
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>{CSS}</style></head>
<body><div id="root"><div class="ground"></div><div id="cam">{body}</div>
<div class="hudlogo logo"><img src="logo.png" width="48" height="48"><span style="font-size:30px">Aiorbust</span></div>
<div class="where mono">{where}</div><div class="sub" id="sub"></div>
</div><script>{js}</script></body></html>"""


RAWCSS = """
#root { background: #0b0b0b; }
.rawclip { position: absolute; inset: 0; display: grid; place-items: center; } .rawclip img { display: block; }
.pip { position: absolute; right: 80px; top: 230px; height: 520px; border-radius: 14px; box-shadow: 0 10px 50px rgb(0 0 0 / .6); }
.later { position: absolute; inset: 0; display: none; background: #0b0b0b; }
.oncam { position: absolute; inset: 0; display: grid; place-content: center; text-align: center; gap: 22px; background: #121212; }
.oncam b { font-size: 34px; letter-spacing: .2em; color: rgb(255 255 255 / .45); font-weight: 700; }
.oncam span { font-size: 54px; font-weight: 700; color: rgb(255 255 255 / .8); letter-spacing: -.02em; }
.sub { bottom: 64px; left: 50%; right: auto; transform: translateX(-50%); white-space: nowrap; font-size: 40px;
       background: rgb(0 0 0 / .66); padding: 8px 24px; border-radius: 10px; }
.sub:empty { display: none; }
.sectitle { position: absolute; z-index: 2; left: 0; right: 0; top: 46px; text-align: center; font-size: 64px; font-weight: 800; letter-spacing: -.02em; color: #fff;
            text-shadow: 0 4px 24px rgb(0 0 0 / .7); }
.sectitle em { font-style: normal; color: var(--flame-to); }
.bullets { position: absolute; z-index: 2; left: 110px; top: 250px; display: flex; flex-direction: column; gap: 22px; max-width: 900px; }
.bul { font-size: 42px; font-weight: 700; color: #fff; background: rgb(0 0 0 / .62); border-left: 6px solid var(--flame-to);
       padding: 14px 28px; border-radius: 10px; }
.bul.bad { border-left-color: var(--failed); }
.soon { position: absolute; right: 120px; top: 230px; width: 300px; display: flex; flex-direction: column; align-items: center; gap: 34px; }
.soonlab { font-size: 32px; font-weight: 700; color: #fff; text-align: center; }
.appicon { display: grid; place-items: center; border-radius: 24%; box-shadow: 0 6px 24px rgb(0 0 0 / .5); flex: none; }
[data-in] { opacity: 0; }
"""

RAWJS = """
const D=%(D)s,SUBS=%(SUBS)s;
const ex=p=>p<=0?0:p>=1?1:1-Math.pow(2,-10*p);
const els=[...document.querySelectorAll('[data-in]')],sub=document.getElementById('sub');
const seqs=[...document.querySelectorAll('img[data-seq]')].map(e=>{const[dir,n,fps,off,stop]=e.dataset.seq.split('|');return[e,dir,+n,+fps,+off,+stop]});
window.seek=async t=>{
  for(const e of els)e.style.opacity=ex((t-(+e.dataset.in))/0.4);
  for(const e of document.querySelectorAll('.later'))e.style.display=t>=+e.dataset.at?'block':'none';
  const s=SUBS.find(s=>t>=s[0]&&t<s[1]);sub.textContent=s?s[2]:'';
  await Promise.all(seqs.map(([e,dir,n,fps,off,stop])=>{const i=Math.floor(Math.min(t+off,stop)*fps)%%n+1,src=dir+'/'+String(i).padStart(5,'0')+'.jpg';if(e.dataset.cur===src)return;e.dataset.cur=src;e.src=src;return e.decode().catch(()=>{})}));
};
"""


def rawpage(c, body):
    """Raw footage or an on-camera slot: no logo, no wire, no camera move. Only the subtitle."""
    js = RAWJS % {"D": c.dur, "SUBS": json.dumps(c.subs())}
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>{RAWCSS}</style></head>
<body><div id="root">{body}<div class="sub" id="sub"></div></div><script>{js}</script></body></html>"""


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd[:5]))}\n{r.stderr[-1500:]}")
    return r.stdout


def prepare():
    global SEQN
    if os.environ.get("FRESH"):
        shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(os.path.join(WORK, "seq"), exist_ok=True)
    for f in ("brand.css", "inter.woff2", "geist-mono.woff2", "logo.png"):
        shutil.copy(os.path.join(KIT, f), WORK)
    shutil.copytree(os.path.join(KIT, "icons"), os.path.join(WORK, "icons"), dirs_exist_ok=True)
    os.makedirs(os.path.join(WORK, "img"), exist_ok=True)
    for name, src in STILLS.items():
        shutil.copy(src, os.path.join(WORK, "img", name))
    for f in os.listdir(IGSHOTS):
        shutil.copy(os.path.join(IGSHOTS, f), os.path.join(WORK, "img", "ig-" + f))
    SEQN = {}
    for name, (src, w, h, *k) in SEQ.items():
        w, h = (w, h) if k else (w * 2, h * 2)
        d = os.path.join(WORK, "seq", name)
        if not os.path.exists(os.path.join(d, "00001.jpg")):
            os.makedirs(d, exist_ok=True)
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)/2:0",
                 "-q:v", "3", os.path.join(d, "%05d.jpg")])
        SEQN[name] = len(os.listdir(d))


def plan():
    S = scenes(narration())
    if UPTO:
        S = S[:[x[0].id for x in S].index(UPTO) + 1]
    total = sum(x[0].dur for x in S)
    out, t0 = [], 0.0
    for c, where, body, raw in S:
        out.append((c, rawpage(c, body) if raw else page(c, where, body, t0, total)))
        t0 += c.dur
    return out, total


def same(a, b):
    """Two scene pages that draw the same frames. T0 and TOTAL only fed the time bar, which is gone,
    so a scene does not re-render because something earlier in the video changed length."""
    k = lambda d: re.sub(r"T0=[\d.]+,TOTAL=[\d.]+", "", d)
    if os.environ.get("KEEP_CSS"):   # only new classes were added to the stylesheet: keep scenes that don't use them
        k2 = k
        k = lambda d: re.sub(r"<style>.*?</style>", "", k2(d), flags=re.S)
    return k(a) == k(b)


def render(todo):
    """todo: [(ctx, html path, mp4 path)]. Every frame is a real Chrome screenshot piped to ffmpeg."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for c, h, mp4 in todo:
            pg.goto("file:///" + h.replace("\\", "/"))
            pg.evaluate("document.fonts.ready")
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS), mp4], stdin=subprocess.PIPE)
            for i in range(round(c.dur * FPS)):
                pg.evaluate(f"seek({i / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=93))
            ff.stdin.close()
            if ff.wait():
                sys.exit(f"ffmpeg failed on {c.id}")
            open(mp4 + ".ok", "w").close()
            print(c.id, f"{c.dur:.1f}s", flush=True)
        b.close()


def main():
    prepare()
    P, total = plan()
    if "--still" in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome")
            pg = b.new_page(viewport={"width": 1920, "height": 1080})
            for c, doc in P:
                h = os.path.join(WORK, c.id + ".still.html")   # never the render's own file, or the render would think it is up to date
                open(h, "w", encoding="utf8").write(doc)
                pg.goto("file:///" + h.replace("\\", "/"))
                pg.evaluate("document.fonts.ready")
                pg.evaluate(f"seek({c.dur * 0.86})")
                pg.screenshot(path=os.path.join(WORK, c.id + ".png"))
            b.close()
        print(len(P), "stills,", f"{total / 60:.1f} min")
        return
    if "--worker" in sys.argv:
        k, n = map(int, sys.argv[sys.argv.index("--worker") + 1].split("/"))
        todo = []
        for i, (c, doc) in enumerate(P):
            h, mp4 = os.path.join(WORK, c.id + ".html"), os.path.join(WORK, c.id + ".mp4")
            if i % n == k and not (os.path.exists(mp4 + ".ok") and os.path.exists(h) and same(open(h, encoding="utf8").read(), doc)):
                if os.path.exists(mp4 + ".ok"):
                    os.remove(mp4 + ".ok")
                open(h, "w", encoding="utf8").write(doc)
                todo.append((c, h, mp4))
        render(todo)
        return
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--worker", f"{k}/{WORKERS}"]) for k in range(WORKERS)]
    if any(p.wait() for p in procs):
        sys.exit("a worker failed")
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{c.id}.mp4'\n" for c, _ in P))
    silent = os.path.join(WORK, "silent.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    voiced = [c for c, _ in P if os.path.exists(os.path.join(VOICE, c.id + ".mp3"))]
    if REC:   # the recording itself, from the first scene's start, as one continuous soundtrack
        ins, fl = [], []
        for k, pt in enumerate(REC["parts"]):
            ins += ["-i", pt["wav"]]
            fl.append(f'[{k + 1}:a]atrim={pt["start"]:.4f}:{pt["end"]:.4f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo[a{k}]')
        n = len(REC["parts"])
        fl.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,apad[a]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, *ins, "-filter_complex", ";".join(fl),
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT])
        voiced = P
    elif len(voiced) == len(P):
        vl = os.path.join(WORK, "voice.txt")   # each voice file padded to its scene's length, then joined
        parts = []
        for c, _ in P:
            a = os.path.join(WORK, c.id + ".m4a")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(VOICE, c.id + ".mp3"), "-af", "apad", "-t", f"{c.dur:.3f}", "-c:a", "aac", "-b:a", "192k", a])
            parts.append(a)
        open(vl, "w").write("".join(f"file '{os.path.basename(a)}'\n" for a in parts))
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-f", "concat", "-safe", "0", "-i", vl, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", OUT])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-c", "copy", "-movflags", "+faststart", OUT])
    print(OUT, f"{total / 60:.1f} min,", f"{len(voiced)}/{len(P)} scenes voiced")


if __name__ == "__main__":
    main()
