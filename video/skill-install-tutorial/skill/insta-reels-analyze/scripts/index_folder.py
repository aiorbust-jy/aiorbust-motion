"""Make reels.json for a folder of reels that did not come from insta-reels-download.

    python index_folder.py "<folder>" [--handle name]

Takes every .mp4 in the folder (not subfolders). Fills in what it can find:
- views from the file name ("452K views", "2.1M views"), else none;
- likes, comments, caption, date and views from a sibling JSON next to the video if one exists
  (yt-dlp .info.json, "<prefix> - info.json", or "<stem>.json");
- the caption from "<stem>.txt" or "<prefix> - caption.txt";
- the length with ffprobe.
Ranks by views, then likes, then file name. Leaves an existing reels.json alone unless --force.
"""
import argparse, datetime as dt, json, re, subprocess
from pathlib import Path

VIEWS_RE = re.compile(r"([\d.,]+)\s*([KMB]?)\s*views", re.I)
CODE_RE = re.compile(r"_([A-Za-z0-9_-]{9,12})$")


def views_from_name(name):
    m = VIEWS_RE.search(name)
    if not m:
        return None
    n = float(m.group(1).replace(",", ""))
    return int(n * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2).upper()])


def duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 1)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--handle")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    d = Path(a.folder)
    if (d / "reels.json").exists() and not a.force:
        print("reels.json already there; nothing to do (use --force to rebuild)")
        return
    reels = []
    for p in sorted(d.glob("*.mp4")):
        m = {"file": p.name, "views": views_from_name(p.stem), "likes": None, "comments": None,
             "caption": "", "upload_date": None, "duration": duration(p)}
        cm = CODE_RE.search(p.stem)
        m["code"] = cm.group(1) if cm else re.sub(r"[^A-Za-z0-9_-]", "_", p.stem)[:40]
        js = next((c for c in (p.with_suffix(".info.json"), p.with_suffix(".json"),
                               d / (" - ".join(p.stem.split(" - ")[:3]) + " - info.json")) if c.exists()), None)
        if js:
            try:
                i = json.loads(js.read_text(encoding="utf8"))
                m["likes"] = i.get("likes", i.get("like_count"))
                m["comments"] = i.get("comments", i.get("comment_count"))
                m["caption"] = i.get("caption") or i.get("description") or ""
                m["upload_date"] = i.get("upload_date")
                m["views"] = m["views"] or i.get("views") or i.get("view_count") or i.get("play_count")
            except (json.JSONDecodeError, AttributeError):
                pass
        txt = next((c for c in (p.with_suffix(".txt"), d / (" - ".join(p.stem.split(" - ")[:3]) + " - caption.txt"))
                    if c.exists()), None)
        if txt and not m["caption"]:
            m["caption"] = txt.read_text(encoding="utf8", errors="replace")[:2000]
        if not m["upload_date"]:
            m["upload_date"] = dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y%m%d")
        reels.append(m)
    if not reels:
        raise SystemExit(f"No .mp4 files in {d}")
    reels.sort(key=lambda m: (-(m["views"] or 0), -(m["likes"] or 0), m["file"]))
    for rank, m in enumerate(reels, 1):
        m["rank"], m["top"] = rank, True
    (d / "reels.json").write_text(json.dumps({"handle": a.handle or d.name, "months": 0, "top": len(reels),
                                              "fetched_at": dt.datetime.now().isoformat(timespec="seconds"),
                                              "source": "index_folder.py", "reels": reels},
                                             ensure_ascii=False, indent=1), encoding="utf8")
    with_views = sum(1 for m in reels if m["views"])
    print(f"{len(reels)} reels indexed; {with_views} with views, "
          f"{sum(1 for m in reels if m['likes'] is not None)} with likes")


if __name__ == "__main__":
    main()
