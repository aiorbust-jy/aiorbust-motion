// Run on https://www.instagram.com/<HANDLE>/reel/<CODE>/ with Claude in Chrome's javascript_tool, right after
// navigating there. Replace HANDLE and CODE below. It reads the reel's data from the page that is already
// loaded (no API calls), saves the video and thumbnail to Chrome's Downloads folder as
// igclone_<handle>_<code>.mp4 / .jpg, and keeps the stats in localStorage for chrome_meta_dump.js.
// Returns a short line for the log; the video address never leaves the page.
const H = 'HANDLE', C = 'CODE';
let o = null;
for (let t = 0; t < 4 && !o; t++) {
  if (t) await new Promise(r => setTimeout(r, 1500));
  const html = [...document.scripts].map(s => s.textContent).join('\n');
  const k = html.indexOf('"xdt_api__v1__media__shortcode__web_info":');
  if (k < 0) continue;
  let i = html.indexOf('{', k), d = 0, s = 0, e = 0, j = i;
  for (; j < html.length; j++) {
    const c = html[j];
    if (s) { if (e) e = 0; else if (c == '\\') e = 1; else if (c == '"') s = 0; continue; }
    if (c == '"') s = 1; else if (c == '{') d++; else if (c == '}' && --d == 0) break;
  }
  o = (JSON.parse(html.slice(i, j + 1)).items || []).find(x => x.code == C) || null;
}
let out;
if (!o) { out = 'ERR ' + C + ': reel data not on the page (reload and run again)'; }
else {
  const cm = o.clips_metadata || {}, mu = cm.music_info && cm.music_info.music_asset_info;
  const m = { code: C, taken_at: o.taken_at, like_count: o.like_count, comment_count: o.comment_count,
    audio: (mu && mu.title) || (cm.original_sound_info && cm.original_sound_info.original_audio_title) || null,
    artist: (mu && mu.display_artist) || null, caption: (o.caption && o.caption.text) || '' };
  const dl = async (u, n) => {
    const b = await (await fetch(u, { credentials: 'omit' })).blob();
    const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = n;
    document.body.appendChild(a); a.click(); a.remove(); return b.size;
  };
  try {
    const v = (o.video_versions || []).slice().sort((a, b) => b.width * b.height - a.width * a.height)[0];
    m.mb = v ? +((await dl(v.url, `igclone_${H}_${C}.mp4`)) / 1e6).toFixed(1) : 0;
    const im = o.image_versions2 && o.image_versions2.candidates && o.image_versions2.candidates[0];
    if (im) await dl(im.url, `igclone_${H}_${C}.jpg`);
  } catch (err) { m.err = String(err); }
  localStorage[`igc_${H}_${C}`] = JSON.stringify(m);
  out = `${C} likes=${m.like_count} comments=${m.comment_count} mb=${m.mb}${m.err ? ' ERR ' + m.err : ''}`;
}
out
