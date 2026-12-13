"""Stack the frame strips 10 per image, with each reel's numbers written beside it, for Claude to watch.

    python make_review.py "<folder>"      ->  <folder>/_review/r001-010.jpg, r011-020.jpg, ...
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    d = Path(sys.argv[1])
    reels = sorted((m for m in json.loads((d / "reels.json").read_text(encoding="utf8"))["reels"] if m.get("top")),
                   key=lambda m: m["rank"])
    out = d / "_review"
    out.mkdir(exist_ok=True)
    made = 0
    for lo in range(0, len(reels), 10):
        rows = []
        for m in reels[lo:lo + 10]:
            p = d / "_sheets" / f"{m['code']}.jpg"
            if not p.exists():
                continue
            im = Image.open(p)
            row = Image.new("RGB", (im.width + 260, im.height), "white")
            row.paste(im, (260, 0))
            t = ImageDraw.Draw(row)
            v = f"{m['views']:,} views" if m.get("views") else "views: -"
            lines = [f"#{m['rank']} {m['code']}", v, f"{m.get('likes')} likes {m.get('comments')} cm",
                     f"{m.get('duration')}s {m.get('upload_date') or ''}", (m.get("sound") or "")[:34]]
            cap = (m.get("caption") or "").replace("\n", " ")
            lines += [cap[k * 36:(k + 1) * 36] for k in range(4)]
            for k, s in enumerate(lines):
                t.text((8, 10 + k * 26), s, fill="black")
            rows.append(row)
        if not rows:
            continue
        sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 4 for r in rows)), "grey")
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height + 4
        name = out / f"r{lo + 1:03d}-{min(lo + 10, len(reels)):03d}.jpg"
        sheet.save(name, quality=85)
        made += 1
    print(f"{made} review images in {out}")


if __name__ == "__main__":
    main()
