// Run on https://www.instagram.com/<handle>/reels/ with Claude in Chrome's javascript_tool.
// Read-only: scrolls the Reels grid like a person and reads each tile's shortcode and the view count
// printed on it. No clicks, no API calls. Returns JSON to save as tiles.json.
const MAX = 200;           // stop after this many tiles
const handle = location.pathname.split('/').filter(Boolean)[0];
const seen = new Map();
const grab = () => document.querySelectorAll('a[href*="/reel/"]').forEach(a => {
  const code = a.getAttribute('href').split('/reel/')[1].replace(/\/.*$/, '');
  if (!code || seen.has(code)) return;
  const nums = a.innerText.trim().split('\n').map(s => s.trim()).filter(s => /^[\d.,]+[KMB]?$/i.test(s));
  seen.set(code, { code, views_text: nums.length ? nums[nums.length - 1] : null, order: seen.size });
});
let still = 0;
for (let i = 0; i < 400 && seen.size < MAX; i++) {
  grab();
  const n = seen.size;
  window.scrollTo(0, document.body.scrollHeight);
  await new Promise(r => setTimeout(r, 2000 + Math.random() * 1200));
  grab();
  if (seen.size === n) { if (++still >= 4) break; } else still = 0;
}
JSON.stringify({ handle, url: location.href, read_at: new Date().toISOString(), tiles: [...seen.values()].slice(0, MAX) });
