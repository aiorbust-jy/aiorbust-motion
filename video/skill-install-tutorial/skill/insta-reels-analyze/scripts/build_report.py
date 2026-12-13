"""Build '<handle> analysis.html' from reels.json, labels.json and insights.md in DIR.

    python build_report.py DIR --handle NAME

Score (0-100) = reach 0-40 (log of views vs the top reel) + likes per view 0-20 (8% = full)
+ comments per 1K views 0-10 (1.0 = full) + hook 0-15 + AI ease 0-15 (the last two from labels.json).
"""
import argparse, html, json, math, re, statistics as st
from pathlib import Path


def human(n):
    if n is None:
        return "–"
    for div, suf in ((1e6, "M"), (1e3, "K")):
        if n >= div:
            return f"{n / div:.1f}{suf}"
    return f"{n:,}"


def pct(x):
    return "–" if x is None else f"{x * 100:.1f}%"


def md(text):
    """Tiny markdown: ## headings, - bullets, **bold**, paragraphs."""
    out, items = [], []
    def flush():
        if items:
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()
    for line in text.splitlines():
        s = html.escape(line.strip())
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        if not s:
            flush()
        elif s.startswith("## "):
            flush(); out.append(f"<h2>{s[3:]}</h2>")
        elif s.startswith("- "):
            items.append(s[2:])
        else:
            flush(); out.append(f"<p>{s}</p>")
    flush()
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--handle", required=True)
    a = ap.parse_args()
    d = Path(a.dir)
    data = json.loads((d / "reels.json").read_text(encoding="utf8"))
    labels = json.loads((d / "labels.json").read_text(encoding="utf8")) if (d / "labels.json").exists() else {}
    insights = (d / "insights.md").read_text(encoding="utf8") if (d / "insights.md").exists() else ""
    allr = data["reels"]
    top = [m for m in allr if m.get("top")]
    vmax = max((m.get("views") or 0) for m in top) or 1

    for m in top:
        lab = labels.get(m["code"], {})
        v = m.get("views")
        m["like_rate"] = (m["likes"] / v) if v and m.get("likes") is not None else None
        m["cpk"] = (m["comments"] / v * 1000) if v and m.get("comments") is not None else None
        reach = 40 * math.log10(max(v, 1)) / math.log10(max(vmax, 10)) if v else 0
        likes = 20 * min((m["like_rate"] or 0) / 0.08, 1)
        comm = 10 * min((m["cpk"] or 0) / 1.0, 1)
        hook = float(lab.get("hook_score") or 0)
        ai = float(lab.get("ai_ease") or 0)
        m["parts"] = [round(reach), round(likes), round(comm), round(hook), round(ai)]
        m["score"] = round(reach + likes + comm + hook + ai)
        m["lab"] = lab

    tv = sum(m.get("views") or 0 for m in top)
    top5 = sum(sorted((m.get("views") or 0 for m in top), reverse=True)[:5])
    med_all = st.median([m["views"] for m in allr if m.get("views")]) if any(m.get("views") for m in allr) else None
    durs = [m["duration"] for m in top if m.get("duration")]
    own = sum(1 for m in top if "original" in (m["lab"].get("sound") or "").lower())
    rates = [m["like_rate"] for m in top if m["like_rate"] is not None]
    dates = sorted(m["upload_date"] for m in allr if m.get("upload_date"))
    span = f"{dates[0][:4]}-{dates[0][4:6]}-{dates[0][6:]} to {dates[-1][:4]}-{dates[-1][4:6]}-{dates[-1][6:]}" if dates else ""

    tiles = [(human(tv), f"views in these {len(top)}"),
             (f"{top5 / tv * 100:.0f}%" if tv else "–", "of them from the top 5"),
             (human(med_all), f"median reel (all {len(allr)})"),
             (f"{st.median(durs):.1f}s" if durs else "–", f"median length ({min(durs):.0f}–{max(durs):.0f}s)" if durs else "median length"),
             (f"{own}/{len(top)}", "use their own audio") if labels else ("–", "own audio (no labels yet)"),
             (pct(st.median(rates)) if rates else "–", "median likes per view")]

    def group(field):
        g = {}
        for m in top:
            g.setdefault(m["lab"].get(field) or "unlabelled", []).append(m)
        rows = []
        for k, ms in sorted(g.items(), key=lambda kv: -sum(x.get("views") or 0 for x in kv[1])):
            vs = [x.get("views") or 0 for x in ms]
            lr = [x["like_rate"] for x in ms if x["like_rate"] is not None]
            rows.append(f"<tr><td>{html.escape(k)}</td><td>{len(ms)}</td><td>{human(sum(vs))}</td>"
                        f"<td>{sum(vs) / tv * 100 if tv else 0:.0f}%</td><td>{human(int(st.median(vs)))}</td>"
                        f"<td>{pct(sum(lr) / len(lr)) if lr else '–'}</td><td>{sum(x['score'] for x in ms) / len(ms):.0f}</td></tr>")
        head = "<tr><th>{}</th><th>Reels</th><th>Total views</th><th>Share</th><th>Median views</th><th>Avg like rate</th><th>Avg score</th></tr>"
        return f"<table class=g>{head.format(field.capitalize())}{''.join(rows)}</table>"

    rows = []
    for m in sorted(top, key=lambda x: x["rank"]):
        lab = m["lab"]
        date = m.get("upload_date") or ""
        cpk_s = "–" if m["cpk"] is None else f"{m['cpk']:.2f}"
        img = f"_sheets/{m['code']}.jpg"
        vid = html.escape(m.get("file") or "")
        rows.append(
            f"<tr><td>{m['rank']}</td><td data-v={m['score']}><b>{m['score']}</b><br><small>{'+'.join(map(str, m['parts']))}</small></td>"
            f"<td><a href=\"{vid}\"><img src=\"{img}\" loading=lazy></a></td>"
            f"<td data-v={m.get('views') or 0}>{human(m.get('views'))}</td>"
            f"<td data-v={m.get('likes') or 0}>{(m.get('likes') or 0):,}<br><small>{pct(m['like_rate'])}</small></td>"
            f"<td data-v={m.get('comments') or 0}>{(m.get('comments') or 0):,}<br><small>{cpk_s}/1K</small></td>"
            f"<td data-v={m.get('duration') or 0}>{(m.get('duration') or 0):.1f}s</td><td>{date[:4]}-{date[4:6]}-{date[6:]}</td>"
            f"<td>{html.escape(lab.get('character') or '')}<br><small>{html.escape(lab.get('source') or '')}</small></td>"
            f"<td>{html.escape(lab.get('format') or '')}</td>"
            f"<td>{html.escape(lab.get('hook') or '')}<br><small>{html.escape(lab.get('setting') or '')}</small></td>"
            f"<td class=cap>{html.escape((m.get('caption') or '')[:140])}</td><td>{html.escape(lab.get('sound') or '')}</td>"
            f"<td class=cap>{html.escape(lab.get('notes') or '')}</td><td>{('<a href=\"' + html.escape(m['url']) + '\">Instagram</a>') if m.get('url') else ''}</td></tr>")

    page = f"""<!doctype html><meta charset=utf-8><title>@{a.handle} — top {len(top)} reels analysis</title>
<style>body{{font:14px/1.45 system-ui,sans-serif;margin:24px auto;max-width:1400px;padding:0 16px;color:#1a1a1a}}
h1{{margin:0}}.sub{{color:#666}}.tiles{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:18px 0}}
.tile{{border:1px solid #ddd;border-radius:10px;padding:12px}}.tile b{{font-size:22px;display:block}}.tile span{{color:#666;font-size:12px}}
table{{border-collapse:collapse;width:100%;margin:8px 0 22px}}td,th{{border-bottom:1px solid #eee;padding:6px 8px;text-align:left;vertical-align:top}}
th{{background:#f6f6f6;cursor:pointer}}small{{color:#777}}img{{height:90px;border-radius:4px}}.cap{{max-width:220px;font-size:12px}}
.g td:nth-child(n+2){{text-align:right}}</style>
<h1>@{html.escape(a.handle)} — top {len(top)} reels</h1>
<p class=sub>{len(allr)} reels posted {span}, top {len(top)} by views. Views read from the Reels tab; likes, comments and length from each reel.
Click a frame strip to play the downloaded reel.</p>
<div class=tiles>{''.join(f'<div class=tile><b>{v}</b><span>{t}</span></div>' for v, t in tiles)}</div>
{md(insights)}
<h2>By format</h2>{group('format')}<h2>By sound</h2>{group('sound')}<h2>By source</h2>{group('source')}
<h2>All {len(top)} reels</h2>
<p class=sub>Score (0–100) = reach 0–40 (log scale) + likes per view 0–20 + comments per view 0–10 + hook 0–15 + how easy it is to recreate with AI 0–15.
The first three are calculated; the last two are Claude's judgement from watching the reel. Click a column header to sort.</p>
<table id=all><tr><th>#</th><th>Score</th><th>Frames</th><th>Views</th><th>Likes</th><th>Comments</th><th>Length</th><th>Posted</th><th>Character / source</th><th>Format</th><th>Hook / setting</th><th>Caption</th><th>Sound</th><th>Notes</th><th>Original</th></tr>
{''.join(rows)}</table>
<script>document.querySelectorAll('#all th').forEach((th,i)=>th.onclick=()=>{{const t=th.closest('table'),rs=[...t.rows].slice(1),d=th.dataset.d=th.dataset.d=='1'?'-1':'1';
const val=r=>{{const c=r.cells[i];return c.dataset.v!==undefined?+c.dataset.v:c.innerText}};
rs.sort((a,b)=>{{const x=val(a),y=val(b);return (x>y?1:x<y?-1:0)*(+d)}}).forEach(r=>t.appendChild(r))}})</script>"""
    target = d / f"{a.handle} analysis.html"
    target.write_text(page, encoding="utf8")
    print("wrote", target)


if __name__ == "__main__":
    main()
