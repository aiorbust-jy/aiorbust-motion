"""Download an Instagram account's top reels from tiles.json (made by collect_tiles.js in Chrome).

    python fetch_reels.py tiles.json --out DIR --handle NAME [--top 50] [--months 6]
                          [--cookies cookies.txt | --browser firefox] [--sleep 3]

Reads each reel's date and stats with yt-dlp, newest first, and stops once it is past the window.
Ranks the reels inside the window by the view count shown on their tile and downloads the top N:
  "01 - 2.1M views - 2026-10-16 - <handle>_<code>.mp4" + caption.txt, info.json, thumbnail.jpg
and writes reels.json (every reel in the window) for build_report.py.
Needs yt-dlp and ffmpeg on PATH. Instagram refuses logged-out requests, so pass a login.
"""
import argparse, datetime as dt, json, re, shutil, subprocess, sys, time
from pathlib import Path

LOGIN_HINTS = ("login", "isn't available", "log in", "cookies", "rate-limit", "rate limit", "not available", "401", "403")


def parse_views(s):
    """'14.3K' -> 14300, '5,445' -> 5445, '2.1M' -> 2100000, None -> None."""
    if not s:
        return None
    s = s.strip().upper().replace(",", "")
    m = re.match(r"^([\d.]+)([KMB]?)$", s)
    if not m:
        return None
    return int(round(float(m.group(1)) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2)]))


def human(n):
    if n is None:
        return "hidden"
    for div, suf in ((1e6, "M"), (1e3, "K")):
        if n >= div:
            v = n / div
            return f"{v:.1f}{suf}" if v < 100 else f"{v:.0f}{suf}"
    return str(n)


def ytdlp(args, auth, capture=True):
    cmd = ["yt-dlp", "--no-warnings", *auth, *args]
    return subprocess.run(cmd, capture_output=capture, text=True, encoding="utf8", errors="replace")


def meta(code, auth, cache: Path):
    f = cache / f"{code}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf8"))
    r = ytdlp(["-J", f"https://www.instagram.com/reel/{code}/"], auth)
    if r.returncode != 0 or not r.stdout.strip():
        err = (r.stderr or "").strip().splitlines()[-1:] or ["unknown error"]
        return {"error": err[0][:300]}
    i = json.loads(r.stdout)
    d = {"code": code, "url": f"https://www.instagram.com/reel/{code}/",
         "timestamp": i.get("timestamp"), "upload_date": i.get("upload_date"),
         "duration": i.get("duration"), "likes": i.get("like_count"), "comments": i.get("comment_count"),
         "views_ytdlp": i.get("view_count"), "caption": i.get("description") or "",
         "uploader": i.get("uploader_id") or i.get("channel") or i.get("uploader"),
         "width": i.get("width"), "height": i.get("height"),
         "track": i.get("track"), "artist": i.get("artist")}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf8")
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tiles")
    ap.add_argument("--out", required=True)
    ap.add_argument("--handle", required=True)
    ap.add_argument("--top", type=int, default=50)
    ap.add_argument("--months", type=float, default=6, help="0 = no date limit")
    ap.add_argument("--cookies")
    ap.add_argument("--browser")
    ap.add_argument("--sleep", type=float, default=3.0)
    a = ap.parse_args()
    for tool in ("yt-dlp", "ffmpeg"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not on PATH. Install it first (see SKILL.md).")
    auth = ["--cookies", a.cookies] if a.cookies else ["--cookies-from-browser", a.browser] if a.browser else []
    out = Path(a.out)
    cache = out / "_meta"
    cache.mkdir(parents=True, exist_ok=True)
    tiles = json.loads(Path(a.tiles).read_text(encoding="utf8"))["tiles"]
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.months * 30.44)).timestamp() if a.months else None

    window, older_in_a_row, failed = [], 0, 0
    for n, t in enumerate(tiles, 1):
        cached = (cache / f"{t['code']}.json").exists()
        m = meta(t["code"], auth, cache)
        if "error" in m:
            failed += 1
            print(f"[{n}/{len(tiles)}] {t['code']}: {m['error']}")
            if n <= 3 and failed == n and any(h in m["error"].lower() for h in LOGIN_HINTS):
                sys.exit("LOGIN NEEDED: Instagram refused yt-dlp. Pass --cookies <cookies.txt> "
                         "(exported from a browser logged in to Instagram) or --browser firefox.")
            continue
        m["views"] = parse_views(t.get("views_text"))
        m["profile_order"] = t.get("order", n - 1)
        print(f"[{n}/{len(tiles)}] {t['code']} {m.get('upload_date')} views={t.get('views_text')}")
        if cutoff and (m.get("timestamp") or 0) < cutoff:
            older_in_a_row += 1              # pinned reels at the top can be old: allow a few
            if older_in_a_row >= 4:
                print("past the date window, stopping")
                break
        else:
            older_in_a_row = 0
            window.append(m)
        if not cached:
            time.sleep(a.sleep)

    if not window:
        sys.exit("No reels inside the window.")
    key = (lambda m: m["views"]) if any(m["views"] for m in window) else (lambda m: m.get("likes") or 0)
    ranked = sorted(window, key=lambda m: key(m) or 0, reverse=True)
    for rank, m in enumerate(ranked, 1):
        m["rank"] = rank
        m["top"] = rank <= a.top

    for m in ranked[: a.top]:
        date = (m.get("upload_date") or "00000000")
        date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
        prefix = f"{m['rank']:02d} - {human(m['views'])} views - {date}"
        m["prefix"] = prefix
        m["file"] = f"{prefix} - {a.handle}_{m['code']}.mp4"
        if not (out / m["file"]).exists():
            r = ytdlp(["-f", "bv*+ba/b", "--merge-output-format", "mp4", "--write-thumbnail",
                       "--convert-thumbnails", "jpg",
                       "-o", str(out / f"{prefix} - {a.handle}_{m['code']}.%(ext)s"),
                       "-o", "thumbnail:" + str(out / f"{prefix} - thumbnail.%(ext)s"), m["url"]], auth)
            ok = (out / m["file"]).exists()
            print(("saved " if ok else "FAILED ") + m["file"] + ("" if ok else f": {(r.stderr or '')[-200:]}"))
            time.sleep(a.sleep)
        (out / f"{prefix} - caption.txt").write_text(
            f"URL:      {m['url']}\nPosted:   {date}\nViews:    {m['views'] if m['views'] is not None else 'hidden'}"
            f"   Likes: {m.get('likes')}   Comments: {m.get('comments')}\nLength:   {m.get('duration')}s\n\n"
            f"Caption:\n{m.get('caption', '')}\n", encoding="utf8")
        (out / f"{prefix} - info.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf8")

    (out / "reels.json").write_text(json.dumps({"handle": a.handle, "months": a.months, "top": a.top,
                                                "fetched_at": dt.datetime.now().isoformat(timespec="seconds"),
                                                "reels": ranked}, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"{len(window)} reels in the window, top {min(a.top, len(ranked))} downloaded to {out}")


if __name__ == "__main__":
    main()
