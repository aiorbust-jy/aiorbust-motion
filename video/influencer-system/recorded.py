"""Align Jason's recording (C:/aiorbust/audio/whole influencer system.wav) to the scenes.

    python recorded.py

voice/words.json is the word-timed transcript (faster-whisper small). CUTS says where each scene starts,
by the first words Jason says in it. Writes voice/rec.json, which build.py reads for every scene's length,
cues and the soundtrack.
"""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
WAV = "C:/aiorbust/audio/whole influencer system.wav"

CUTS = [
    ("s01", "Hey everyone"),
    ("s02", "And everything you need"),
    ("s03", "To steal everything"),
    ("s04", "The second is a way"),
    ("s05", "And the third thing"),
    ("s06", "This video is going to be two parts"),
    ("s07", "can't just pull up"),
    ("s08", "However, using my"),
    ("s09", "If you do this manually"),
    ("s10", "With these two skills"),
    ("s11", "I'm also planning to build"),
    ("s12", "Now after you've run through"),
    ("s13", "Here is an example of my"),
    ("s14", "First dive straight"),
    ("s15", "In the previous video, I advise"),
    ("s16", "Once you find accounts"),
    ("s17", "Right now there are just way too many"),
    ("s18", "For the purpose of demonstration"),
    ("s19", "is going to run through the account"),
    ("s20", "Now using this method I recommend"),
    ("s21", "So once you download the"),
    ("s22", "So here is what I found"),
    ("s23", "So let's say that in this case"),
    ("s24", "So when you're starting your AI"),
    ("s25", "The step one of creating"),
    ("s26", "There are a lot of the traits"),
    ("s27", "There is also a slider"),
    ("s28", "Now after some attempts"),
    ("s29", "After creating your face"),
    ("s30", "Now once we have two of these photos"),
    ("s31", "The first step to recreate"),
    ("s32", "If you give the video model"),
    ("s33", "I'm going to talk"),
    ("s34", "Now I'm recording the process"),
    ("s35", "Now here is the output result"),
    ("s36", "I'm specifically saying image one"),
    ("s37", "Here is the output that I got using"),
    ("s38", "here is a generation side by side"),
    ("s39", "let's talk about creating more original"),
    ("s40", "for generating talking"),
    ("s41", "here is some of the example output"),
    ("s42", "I've also tried the same input image"),
    ("s43", "for example for this 15 seconds"),
    ("s44", "now you might be wondering"),
    ("s45", "to wrap up the video"),
    ("s46", "now if you're stuck"),
]


def norm(w):
    return re.sub(r"[^a-z0-9%$]", "", w.lower())


def find(words, phrase, after):
    p = [norm(x) for x in phrase.split()]
    n = [norm(w["w"]) for w in words]
    for i in range(after, len(words) - len(p) + 1):
        if n[i:i + len(p)] == p:
            return i
    raise SystemExit(f"not in the recording after word {after} ({words[after]['s']:.1f}s): {phrase!r}")


def main():
    q = lambda t: round(round(t * FPS) / FPS, 4)
    words = json.load(open(os.path.join(HERE, "voice", "words.json"), encoding="utf8"))
    idx, at = [], 0
    for sid, phrase in CUTS:
        at = find(words, phrase, at); idx.append(at)
    starts = [q(max(0.0, words[idx[0]]["s"] - 0.2))] + [q((words[j - 1]["e"] + words[j]["s"]) / 2) for j in idx[1:]]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", WAV], capture_output=True, text=True).stdout)
    end = q(min(words[-1]["e"] + 1.5, dur))
    rec = {"parts": [{"wav": WAV, "start": starts[0], "end": end}], "scenes": {}}
    for k, (sid, _) in enumerate(CUTS):
        a, b = starts[k], (starts[k + 1] if k + 1 < len(CUTS) else end)
        lo, hi = idx[k], (idx[k + 1] if k + 1 < len(CUTS) else len(words))
        said = [[w["w"], round(w["s"] - a, 2), round(w["e"] - a, 2)] for w in words[lo:hi]]
        rec["scenes"][sid] = {"start": a - starts[0], "end": b - starts[0], "said": said}
        print(f"{sid}  {a:7.2f} -> {b:7.2f}  {b - a:5.1f}s  {' '.join(x[0] for x in said[:9])} ...")
    json.dump(rec, open(os.path.join(HERE, "voice", "rec.json"), "w"), indent=1)
    print("total", f"{(end - starts[0]) / 60:.2f} min")


if __name__ == "__main__":
    main()
