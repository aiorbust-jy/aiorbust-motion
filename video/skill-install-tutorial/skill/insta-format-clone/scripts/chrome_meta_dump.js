// Run once on any instagram.com page after chrome_reel.js has run for every reel. Replace HANDLE.
// Saves every reel's stats as one file, igclone_<handle>_meta.json, to Chrome's Downloads folder,
// then removes them from localStorage.
const H = 'HANDLE', pre = `igc_${H}_`;
const keys = Object.keys(localStorage).filter(k => k.startsWith(pre));
const all = {}; keys.forEach(k => all[k.slice(pre.length)] = JSON.parse(localStorage[k]));
const a = document.createElement('a');
a.href = URL.createObjectURL(new Blob([JSON.stringify(all)], { type: 'application/json' }));
a.download = `igclone_${H}_meta.json`; document.body.appendChild(a); a.click(); a.remove();
keys.forEach(k => localStorage.removeItem(k));
`${keys.length} reels saved to igclone_${H}_meta.json`
