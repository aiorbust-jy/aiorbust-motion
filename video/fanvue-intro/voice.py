"""Narration for the scenes in build.py, with ElevenLabs.

    python voice.py         dry run: characters per scene and in total. Costs nothing.
    python voice.py --go    generate voice/<scene>.mp3 for scenes that have none, or whose text changed.

Show the user the character count and get a yes before --go. The key and voice come from the environment
(ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID); they are never printed, written to a file or committed.
After generating, run build.py again: each scene then lasts as long as its voice file.
"""
import json, os, sys, urllib.request
import build

MODEL = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")


def main():
    build.SEQN = {k: 1 for k in build.SEQ}   # the text does not depend on the footage, so nothing is prepared here
    scenes = [c for c, _ in build.plan()[0]]
    os.makedirs(build.VOICE, exist_ok=True)
    todo = []
    for c in scenes:
        mp3, txt = os.path.join(build.VOICE, c.id + ".mp3"), os.path.join(build.VOICE, c.id + ".txt")
        same = os.path.exists(mp3) and os.path.exists(txt) and open(txt, encoding="utf8").read() == c.text
        print(f"{c.id}  {len(c.text):5d} chars  {'have' if same else 'need'}")
        if not same:
            todo.append((c, mp3, txt))
    print(f"\n{len(scenes)} scenes, {sum(len(c.text) for c in scenes)} characters in total; "
          f"{len(todo)} to generate, {sum(len(c.text) for c, _, _ in todo)} characters.")
    if "--go" not in sys.argv:
        return
    key, voice = os.environ.get("ELEVENLABS_API_KEY"), os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not voice:
        sys.exit("Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in the environment first.")
    for c, mp3, txt in todo:
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_192",
            data=json.dumps({"text": c.text, "model_id": MODEL}).encode(),
            headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            audio = urllib.request.urlopen(req, timeout=180).read()
        except urllib.error.HTTPError as e:
            sys.exit(f"{c.id}: ElevenLabs refused the request (HTTP {e.code}): {e.read()[:300].decode(errors='replace')}")
        open(mp3, "wb").write(audio)
        open(txt, "w", encoding="utf8").write(c.text)
        print("voiced", c.id)


if __name__ == "__main__":
    main()
