"""Frame strips (and spoken words, if faster-whisper is installed) for every downloaded top reel.

    python make_sheets.py DIR

Writes DIR/_sheets/<code>.jpg: 8 frames spread across the reel, for Claude to watch.
Writes DIR/_sheets/<code>.txt: the speech, when faster-whisper is available.
"""
import json, subprocess, sys
from pathlib import Path


def main():
    out = Path(sys.argv[1])
    data = json.loads((out / "reels.json").read_text(encoding="utf8"))
    sheets = out / "_sheets"
    sheets.mkdir(exist_ok=True)
    try:
        from faster_whisper import WhisperModel
        whisper = WhisperModel("small", device="cpu", compute_type="int8")
    except Exception:
        whisper = None
        print("faster-whisper not installed: skipping transcripts")
    for m in data["reels"]:
        if not m.get("top") or not m.get("file"):
            continue
        src = out / m["file"]
        if not src.exists():
            print("missing", src.name)
            continue
        jpg = sheets / f"{m['code']}.jpg"
        if not jpg.exists():
            dur = max(float(m.get("duration") or 8), 1.0)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf",
                            f"fps=8/{dur:.2f},scale=240:-2,tile=8x1", "-frames:v", "1", str(jpg)])
        txt = sheets / f"{m['code']}.txt"
        if whisper and not txt.exists():
            try:
                segs, _ = whisper.transcribe(str(src))
                words = " ".join(s.text.strip() for s in segs)
            except (IndexError, RuntimeError, ValueError):   # no sound track
                words = "[no audio track]"
            txt.write_text(words, encoding="utf8")
        print("sheet", m["rank"], m["code"])


if __name__ == "__main__":
    main()
