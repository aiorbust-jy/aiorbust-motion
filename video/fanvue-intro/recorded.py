"""Use Jason's own recording as the narration instead of ElevenLabs.

    python recorded.py

PARTS lists the recordings in order, each with its word-timed transcript (voice/words-partN.json:
[{"w": word, "s": start, "e": end}, ...]) and CUTS, where each scene starts, by the first words Jason says in it.
The recordings are the source of truth.
Writes voice/rec.json; build.py then takes each scene's text, length, cues and subtitles from the recording and uses
the recording itself as the soundtrack. Scenes not in CUTS are left out. Delete voice/rec.json to go back to ElevenLabs.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30

# scene id -> the words that open it in the recording ("Hey everyone, in today's video..." recording, 4 Dec 2026)
CUTS1 = [
    ("s01a", "Hey everyone"),
    ("s01b", "For the past six months"),
    ("s01e", "Now here's a checklist"),
    ("s03a", "I'm sure everyone in my community"),
    ("s03b", "So how to make money"),
    ("s03c", "Each platform's character"),
    ("s03d", "By targeting each platform"),
    ("s03e", "Once you grow your social media"),
    ("s03g", "Personally, I targeted mostly"),
    ("s03h", "In this video, we're going to only"),
    ("s05a", "Before we talk about the device"),
    ("s05b", "First is a phone"),
    ("s05c", "Then lastly, let's talk about the content"),
    ("s05d", "When you're first starting"),
    ("s05f", "So realistically"),
    ("s06a", "Now with the rough estimate"),
    ("s06b", "First of all, we don't recommend"),
    ("s06c", "The way we do it"),
    ("s06d", "If you're buying a used phone"),
    ("s06e", "For the number you want"),
    ("s06f", "And then when you're actually using"),
    ("s07a", "Now once you have this device"),
    ("s07b", "I'm going to first talk about the niches"),
    ("s07c", "I've seen some of them actually"),
    ("s07d", "Aside from moral issues"),
    ("s07o", "And back to what kind of niches"),
    ("s07e", "On Instagram, you want to be targeting"),
    ("s07f", "So pick hobbies"),
    ("s07h", "It's also not just the niches"),
    ("s07g", "So instead of creating random girls"),
    ("s07z", "Now, if you have that proper device"),
]

CUTS2 = [   # "In future videos..." recording: Instagram
    ("s08a", "In future videos"),
    ("s08b", "Once your phone and account"),
    ("s08c", "The number of warmup days"),
    ("s08d", "Now, I want you to understand"),
    ("s08e", "However, on the first time"),
    ("s08f", "Now, for the content creation part"),
    ("s08g", "Rule one is build"),
    ("s08h", "Rule two is film"),
    ("s08i", "And on top of that, Instagram is now"),
    ("s08j", "Rule three is test"),
    ("s08k", "And lastly, rule four"),
    ("s08l", "So for reels, what are we"),
    ("s08m", "The formats that are working"),
    ("s08n", "And when you're making content"),
    ("s08o", "In terms of deciding how many"),
]

CUTS3 = [   # "Now once you start getting some traffic..." recording: the link, Fanvue, chatting
    ("s08p", "Now once you start getting"),
    ("s08q", "And that's where the link comes in"),
    ("s08r", "Now for the bridge link"),
    ("s08s", "So here's my order of risk"),
    ("s08t", "There are two ways"),
    ("s08u", "The reason I don't"),
    ("s08v", "I just pin a link"),
    ("s08w", "I recommend putting just one"),
    ("s10a", "now that we created bridge links"),
    ("s10b", "Now let's talk about the rules"),
    ("s10c", "Then let's talk about the actual content"),
    ("s10d", "The way I think about the page"),
    ("s10e", "On setting the pricing"),
    ("s10f", "Last two things"),
    ("s11a", "Okay. So now that you have"),
    ("s11b", "So my first piece of advice"),
    ("s11c", "That said if your account is growing"),
    ("s11d", "The first rule is to reply"),
    ("s11e", "as they come in sort them"),
    ("s11f", "And keep notes on every"),
    ("s11g", "One thing from our accounts"),
    ("s11h", "And this is what I meant earlier"),
]

OUTRO = [("s14a", "Okay, so that's the whole picture")]   # the end of part 3, played after part 4

CUTS4 = [   # "Now, as a last topic of the video..." recording: where we make the content
    ("s09a", "Now, as a last topic"),
    ("s09b", "And for most of the other people"),
    ("s09c", "I use Seedream 5.5 on kie"),
    ("s09d", "After the photos are generated"),
    ("s09e", "Nowadays, I feel like"),
    ("s09f", "So all you need to remember"),
    ("s09g", "Now let's talk about the videos"),
    ("s09h", "Now here's an update"),
    ("s09i", "So now I mostly use kie"),
    ("s09j", "Other than the paid models"),
    ("s09k", "However, for beginners"),
]

# part 4 only: "key" there is always kie, so it is not in FIX, which every part uses
FIX4 = [("WAN 3 and on", "Wan 3 on"), ("re -API", "reAPI"), ("Sea Dream", "Seedream"), ("UC Dream", "Seedream"), ("Sea Dance", "Seedance"), ("Korea 2", "Krea 2"), ("key platform", "kie"),
        ("key or wave speed", "kie or WaveSpeed"), ("key, wave speed", "kie, WaveSpeed"), ("key and wave speed", "kie and WaveSpeed"),
        ("use key or wave speed", "use kie or WaveSpeed"), ("key is the best", "kie is the best"), ("own key API", "own kie API"),
        ("use key the most", "use kie the most"), ("wave speed", "WaveSpeed"), ("Higgs field", "Higgsfield"), ("WAN 3", "Wan 3"),
        ("Wan 3 and on", "Wan 3 on"), ("Minimax H3", "MiniMax H3"), ("re-API", "reAPI"), ("phone camera log", "phone-camera look"),
        ("character lore model", "character LoRA model"), ("Laura", "LoRA"), ("safe forward", "safe-for-work"), ("the plants", "the plans")]

AUDIO = "C:/aiorbust/audio"
# (recording, transcript, scenes, extra fixes, phrase where this stretch stops). Played in this order:
# part 3 stops before its outro, part 4 (the last topic) plays, then part 3's outro closes the video.
PARTS = [(os.path.join(AUDIO, "full guide ofm part1.wav"), "words-part1.json", CUTS1, [], None),
         (os.path.join(AUDIO, "ofm guide 2.wav"), "words-part2.json", CUTS2, [], None),
         (os.path.join(AUDIO, "ofm guide 3.wav"), "words-part3.json", CUTS3, [], OUTRO[0][1]),
         (os.path.join(AUDIO, "ofm guide 4.wav"), "words-part4.json", CUTS4, FIX4, None),
         (os.path.join(AUDIO, "ofm guide 3.wav"), "words-part3.json", OUTRO, [], None)]

# what the transcriber mishears -> what Jason said (word sequences, matched case-insensitively)
FIX = [("fan view", "Fanvue"), ("Bandview", "Fanvue"), ("threats", "Threads"), ("telegram", "Telegram"),
       ("first year country", "first-tier country"), ("friends for her to follow", "brands for her to follow"),
       ("cdream", "Seedream"), ("nano banana", "Nano Banana"), ("cdance", "Seedance"), ("15 second real", "15-second reel"),
       ("270 on plan three", "$2.70 on Wan 3"), ("360 to $6", "$3.60 to $6"), ("Metas", "Meta's"),
       ("target or the drive thru", "Target or the drive-thru"), ("Reddit x", "Reddit, X"), ("Reddit, x", "Reddit, X"),
       ("impute characters", "amputee characters"), ("Wi Fi", "Wi-Fi"), ("street interview style", "street-interview-style"),
       ("an attractive at all", "attractive at all"), ("travels a SIM", "travel eSIM"), ("a real SIM or a SIM", "a real SIM or an eSIM"),
       # parts 2 and 3
       ("one and five thousand dollars", "one and five thousand followers"), ("Moceri", "Mosseri"), ("send counts", "sends count"),
       ("feed stories, explore and reels", "Feed, Stories, Explore and Reels"), ("skip debate", "skip the bait"), ("likes, and cents", "likes, and sends"),
       ("good real a day", "good reel a day"), ("picking a piece", "picking a pace"), ("by meta", "by Meta"), ("girls and bodies face", "girl's face"),
       ("linked up me", "Link.me"), ("link tree", "Linktree"), ("link boo", "Linkboo"),
       ("commenting link sites", "common link sites"), ("link band waves", "link ban waves"), ("band waves", "ban waves"), ("avoid the bands", "avoid the bans"),
       ("comment link providers", "common link providers"), ("cloud code", "Claude Code"), ("cloudflare", "Cloudflare"), ("bouncy", "Bouncy"),
       ("except creating custom", "accepts creating custom"), ("top Applications", "top locations"), ("kyc", "KYC"), ("id check", "ID check"), ("real id", "real ID"), ("ppvs", "PPVs"),
       ("Aj", "AJ"), ("nsfw", "NSFW"), ("english-speaking", "English-speaking"), ("english -speaking", "English-speaking"), ("instagram", "Instagram"), ("instagram's", "Instagram's"),
       ("i'm", "I'm"), ("So the worst", "sold the worst"), ("So the best", "sold the best"), ("with a influencer", "with AI influencers"),
       ("an hour on a time wasting fans", "an hour on time-wasters"), ("Okay. So", "Okay, so"), ("Now. There", "Now, there"), ("are two ways. I", "are two ways I"),
       ("fan page", "Fanvue page")]


def norm(w):
    return re.sub(r"[^a-z0-9%$]", "", w.lower())


def fix(words, extra=()):
    """Apply FIX (and a part's own fixes, first) to the word list, keeping each replacement's time span."""
    out, i = [], 0
    pats = [([norm(x) for x in a.split()], b.split()) for a, b in list(extra) + FIX]
    while i < len(words):
        for pat, rep in pats:
            seg = words[i:i + len(pat)]
            if len(seg) == len(pat) and [norm(w["w"]) for w in seg] == pat:
                tail = re.sub(r"^.*?([.,?!:;]*)$", r"\1", seg[-1]["w"])
                s, e = seg[0]["s"], seg[-1]["e"]
                step = (e - s) / len(rep)
                for k, r in enumerate(rep):
                    out.append({"w": r + (tail if k == len(rep) - 1 else ""), "s": round(s + k * step, 2), "e": round(s + (k + 1) * step, 2)})
                i += len(pat)
                break
        else:
            if out and re.match(r"^(%|[.,]\d|-\w)", words[i]["w"]):   # "40 %" -> "40%", "$1 .50" -> "$1.50"
                out[-1] = dict(out[-1], w=out[-1]["w"] + words[i]["w"], e=words[i]["e"])
            else:
                out.append(words[i])
            i += 1
    return out


def find(words, phrase, after):
    p = [norm(x) for x in phrase.split()]
    n = [norm(w["w"]) for w in words]
    for i in range(after, len(words) - len(p) + 1):
        if n[i:i + len(p)] == p:
            return i
    raise SystemExit(f"not in the recording after word {after}: {phrase!r}")


def main():
    q = lambda t: round(round(t * FPS) / FPS, 4)
    rec = {"parts": [], "scenes": {}}
    total = 0.0
    for wav, wj, cuts, extra, stop in PARTS:
        words = fix(json.load(open(os.path.join(HERE, "voice", wj))), extra)
        idx, at = [], 0
        for sid, phrase in cuts:
            at = find(words, phrase, at); idx.append(at)
        starts = [q(max(0.0, words[idx[0]]["s"] - 0.2))] + [q((words[j - 1]["e"] + words[j]["s"]) / 2) for j in idx[1:]]
        if stop:   # this stretch ends in the pause before the stop phrase
            si = find(words, stop, idx[-1])
            end = q((words[si - 1]["e"] + words[si]["s"]) / 2)
            words = words[:si]
        else:
            end = q(min(words[-1]["e"] + 0.8, duration(wav)))
        rec["parts"].append({"wav": wav, "start": starts[0], "end": end})
        for k, (sid, _) in enumerate(cuts):
            a, b = starts[k], (starts[k + 1] if k + 1 < len(cuts) else end)
            lo, hi = idx[k], (idx[k + 1] if k + 1 < len(cuts) else len(words))
            said = [[w["w"], round(w["s"] - a, 2), round(w["e"] - a, 2)] for w in words[lo:hi]]
            rec["scenes"][sid] = {"start": total + a - starts[0], "end": total + b - starts[0], "said": said}
            print(f"{sid}  {a:7.2f} -> {b:7.2f}  {b - a:5.1f}s  {' '.join(x[0] for x in said[:12])} ...")
        total += end - starts[0]
    json.dump(rec, open(os.path.join(HERE, "voice", "rec.json"), "w"), indent=1)
    print("total", f"{total / 60:.2f} min")


def duration(f):
    import subprocess
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

if __name__ == "__main__":
    main()
