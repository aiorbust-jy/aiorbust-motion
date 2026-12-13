---
name: insta-reels-download
description: Download an Instagram account's reels - all of them, or the top N by views from the last few months - through the user's own logged-in Chrome with Claude in Chrome. Saves each reel ranked with its views, date, caption, likes, comments and thumbnail, plus reels.json. Use when the user says download/save/grab/clone the reels of @handle or an instagram.com link, get someone's top reels, or "set up insta-reels-download". To also study the reels and build an analysis sheet, the insta-reels-analyze skill runs after this one. For study and format research only, never reposting.
---

# Download an Instagram account's reels

Turns `@handle` into a folder of its reels, ranked by views:
`01 - 452K views - 2026-10-09 - <handle>_<code>.mp4` with `... - caption.txt`, `... - info.json`,
`... - thumbnail.jpg`, and `reels.json` (every reel with its stats, used by insta-reels-analyze).

Everything runs in the user's own Chrome through the Claude in Chrome extension: Claude reads the Reels
tab, then opens each reel page and Chrome saves its video. No cookies file, no Instagram password, no
calls to Instagram's private API.

Scripts are in this skill's `scripts/` folder. Below, `SK` means that folder's full path.

## Setup mode

When the user says "set up insta-reels-download", has just installed it, or a step fails, check each
item in order, fix what is missing, and finish with a checklist of what is ready. Ask before installing
anything and do one thing at a time.

1. **Python 3.10+**: `python --version` (Mac: `python3 --version`). Missing: Windows
   `winget install Python.Python.3.12`, Mac `brew install python`. A new terminal is needed after.
2. **ffmpeg** (reads each reel's length): `ffmpeg -version`. Missing: Windows `winget install Gyan.FFmpeg`,
   Mac `brew install ffmpeg`.
3. **Claude in Chrome** (required). Try `tabs_context_mcp`. If the Chrome tools are missing or not
   connected, walk the user through this, checking again after each step:
   1. Google Chrome only. Install the "Claude" extension from
      https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn , sign in with the
      SAME Claude account as Claude Code (paid plan: Pro, Max, Team or Enterprise), and pin it.
   2. Claude cannot switch the connection on itself: the user types `/chrome` in Claude Code and picks
      the option that enables Chrome by default (or starts Claude Code with `claude --chrome` each time).
      This works in the terminal and VS Code; if the desktop app's Code tab shows no Chrome tools, use the
      terminal.
   3. Restart Chrome once after the first connection, then restart Claude Code.
   4. Still not connected: `/chrome` > "Reconnect extension"; check the extension is on at
      `chrome://extensions`; "Browser extension is not connected" usually means Chrome and Claude Code
      are signed in to different Claude accounts (`/status` shows Claude Code's).
4. **Logged in to Instagram** in that Chrome (a spare account is fine). Claude never types the password.
5. **Chrome may save several files from Instagram** (one time). Chrome blocks a site from saving more
   than one file in a row, and Claude cannot open Chrome's settings pages. The user pastes
   `chrome://settings/content/automaticDownloads` into the address bar and, under "Allowed to
   automatically download multiple files", clicks Add and types `[*.]instagram.com`.

The first time Claude acts on instagram.com the extension asks permission: the user allows it.

## 0. Ask first (one message)

- The handle.
- All reels, or the top N by views (default top 50) from the last M months (default 6).
- Output folder (default `./reference reels/<handle>/`).

## 1. Read the Reels tab

Load the Chrome tools in one ToolSearch call (tabs_context_mcp, tabs_create_mcp, navigate, computer,
javascript_tool, browser_batch, tabs_close_mcp).

1. `tabs_context_mcp`, open a NEW tab, navigate to `https://www.instagram.com/<handle>/reels/`.
2. Screenshot. Login wall: ask the user to log in to Instagram in Chrome. Permission prompt: ask them to
   allow it.
3. Run `SK/collect_tiles.js` with `javascript_tool`. Set `MAX` to the number of reels wanted (all: 500).
   It only scrolls and reads each tile's code and view count, pausing 2-3 s like a person. A tool call
   times out after about 45 s, so for more than about 40 reels start it in the background: wrap the
   loop in `(async () => { ... window.__tiles = result })()` and return at once, then poll every ~40 s
   with a short script that reports the count and whether it is done.
4. Read the tiles back (in chunks of about 50 `code views` pairs if the output is cut off) and save them
   with the Write tool as `<out>/tiles.json`:
   `{"handle": ..., "url": ..., "read_at": ..., "tiles": [{"code", "views_text", "order"}, ...]}`.

## 2. Download each reel

1. Store the reel function once in the tab, so each reel is one short call: run
   `localStorage.igc_fn = <the text of SK/chrome_reel.js turned into (async (H, C) => { ... })>`, i.e.
   the script's body with `return` in place of the final `out`. Each reel is then
   `await eval(localStorage.igc_fn)('<handle>', '<code>')`.
2. For every reel in `tiles.json` (all of them even for a top N, since ranking needs the dates), in the
   SAME tab, use `browser_batch` with 5 reels per call: `navigate` to
   `https://www.instagram.com/<handle>/reel/<code>/`, `javascript_tool` with the call above, `computer`
   `wait` 2 s. Each returns `<code> <likes>L <MB>MB`.
   - `ERR <code>`: the data was not on the page yet; run that reel again.
   - Files stop appearing in Downloads after the first: setup step 5 is missing. Stop and ask.
   - "connection was lost": check Downloads for that batch's `igclone_<handle>_<code>.mp4` before
     re-running; re-runs make `name (1).mp4` copies, which step 4 must delete after checking they match.
   The video address never leaves the page (the tool blocks signed addresses from its output).
3. Run `SK/chrome_meta_dump.js` (HANDLE filled in) once: it saves `igclone_<handle>_meta.json` to
   Downloads and clears the stored stats. Close the tab.
4. Rank and file everything:

```
python SK/fetch_reels.py "<out>/tiles.json" --out "<out>" --handle <handle> --top 50 --months 6 --chrome-meta "<Downloads>/igclone_<handle>_meta.json"
```

For all reels: `--top <number of tiles> --months 0`. It moves the top N from Downloads into `<out>` with
rank, views and date in the names and writes `reels.json`. Move the meta file into `<out>/_meta/`.
Reels outside the top N stay in Downloads as `igclone_<handle>_*`: ask before deleting them.

Pace: about 5 s a reel (120 reels, about 10 minutes). One or two accounts a day, not dozens back to back.

Finish by telling the user how many reels were saved and where, the top 3 by views, and that
insta-reels-analyze can turn the folder into an analysis sheet.

## Fallback: yt-dlp with a cookies file

Only if the Chrome download fails. It still needs `tiles.json` from step 1.

```
python SK/fetch_reels.py "<out>/tiles.json" --out "<out>" --handle <handle> --top 50 --months 6 --cookies "<cookies.txt>"
```

`--cookies`: a cookies.txt for instagram.com the user exported themselves ("Get cookies.txt LOCALLY"),
kept outside the output folder; never ask for or print its contents. `--browser firefox` reads Firefox's
login instead (Chrome's does not work on Windows). Needs `pip install -U yt-dlp`. `LOGIN NEEDED` means
the cookies are missing or expired.

## Do not

- Like, follow, comment, message, save or post. Read only.
- Call Instagram's internal API endpoints from the page.
- Repost or share the downloaded reels. They are for study.
- Put passwords, cookies or session values in chat or in any file.
