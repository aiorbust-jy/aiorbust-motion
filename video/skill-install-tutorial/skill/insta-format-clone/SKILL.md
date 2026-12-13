---
name: insta-format-clone
description: Study any Instagram creator's reels and turn them into a statistics sheet you can build a new model's content plan from - Claude in Chrome reads the account's Reels tab (views per reel), yt-dlp downloads the top reels with caption, stats and thumbnail, Claude watches each one and labels format, hook and costume/source, and a script builds an HTML analysis sheet (what works, by format, by sound, by source, every reel scored). Use when the user says set up insta-format-clone, clone an Instagram account, study/analyse a creator's reels, download someone's top reels, "what works for @handle", reel statistics, or wants a content plan modelled on an account. Clones the FORMAT, never reposts the videos.
---

# Instagram format clone

Turns `@handle` into a folder of its top reels plus `<handle> analysis.html`. The point is to copy what
works (format, hook, length, costume/topic, sound) and then make new videos - never to repost the reels.

Needs: the Claude in Chrome extension connected to Claude Code (`/chrome`, setup step 5), Chrome logged in
to Instagram and allowed to save several files from instagram.com (setup step 6), Python 3.10+ and `ffmpeg` on PATH. `yt-dlp` only for the fallback.
`faster-whisper` is optional (spoken words per reel).

Scripts are in this skill's `scripts/` folder. Below, `SK` means that folder's full path.

## Setup mode

When the user says "set up insta-format-clone", has just installed it, or a step fails because a tool
is missing, check each item below in order, fix what is missing, then say what is ready. Ask before
installing anything, and install one thing at a time so the user can follow.

1. **Python 3.10+**: `python --version` (Mac: `python3 --version`). Missing: Windows
   `winget install Python.Python.3.12`, Mac `brew install python`. A new terminal is needed after.
2. **yt-dlp** (only for the fallback download; install it anyway, it is small): `yt-dlp --version`.
   Missing or old: `python -m pip install -U yt-dlp`.
3. **ffmpeg**: `ffmpeg -version`. Missing: Windows `winget install Gyan.FFmpeg`, Mac `brew install ffmpeg`.
4. **faster-whisper** (optional, offer it): `python -m pip install faster-whisper`.
5. **Claude in Chrome** (required: it reads the Reels tab and downloads the reels). Try `tabs_context_mcp`.
   If the Chrome tools are missing or say the extension is not connected, walk the user through this,
   one step at a time, and check again after each:
   1. Use Google Chrome (other browsers are not reliably supported). Install the "Claude" extension from
      https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn , sign in with the
      SAME Claude account as Claude Code (a paid plan: Pro, Max, Team or Enterprise), and pin it.
   2. Claude Code only uses Chrome when it is switched on. Claude cannot do this itself; the user types
      `/chrome` in Claude Code and picks the option that enables Chrome by default (or starts Claude Code
      with `claude --chrome` each time). This works in the terminal (CLI) and VS Code; use the terminal
      if the desktop app's Code tab does not show the Chrome tools.
   3. Restart Chrome once after the first connection, then restart Claude Code.
   4. Still not connected: `/chrome` > "Reconnect extension"; check the extension is enabled at
      `chrome://extensions`; "Browser extension is not connected" usually means Chrome and Claude Code are
      signed in to different Claude accounts (`/status` shows the one Claude Code uses).
   Then ask them to log in to instagram.com in that Chrome (a spare account is fine). When Claude first
   acts on instagram.com, the extension asks permission: the user allows it.
6. **Let Chrome save several files from Instagram** (one time). Chrome blocks a site from saving more than
   one file in a row until the user allows it, and Claude cannot open Chrome's settings pages. Ask the
   user to paste `chrome://settings/content/automaticDownloads` into Chrome's address bar and, under
   "Allowed to automatically download multiple files", click Add and type `[*.]instagram.com`.
   (Or, when Chrome shows the "downloads blocked" icon at the right of the address bar on an Instagram
   tab: click it, choose "Always allow ... to download multiple files", Done.)
7. No cookies file is needed: the reels download through the user's own logged-in Chrome (step 2).
   Only if that fails, fall back to a cookies file (step 2, fallback).

Finish with a short checklist of what is ready and what the user still has to do, and the example
request: `clone the format of @somecreator - top 50 reels from the last 6 months, my model is ...`.

When installing this skill from a zip: each skill is a top-level folder in the zip; it must end up as
`~/.claude/skills/<skill-name>/SKILL.md` (Windows `C:\Users\<you>\.claude\skills\...`), not one folder
deeper. Then tell the user to restart Claude Code so it loads the skill.

## 0. Ask first (one message)

- The handle, and what the user's own model/niche is (used for the "what this means" part).
- How many reels to keep (default 50) and how far back (default 6 months).
- Output folder (default `./reference reels/<handle>/`).
- Nothing about logins: the download runs in the user's logged-in Chrome (step 2).

## 1. Read the Reels tab in Chrome (read-only)

Load the Chrome tools in one ToolSearch call (tabs_context_mcp, tabs_create_mcp, navigate, computer,
javascript_tool, browser_batch, get_page_text, tabs_close_mcp). Then:

1. `tabs_context_mcp`, open a NEW tab, navigate to `https://www.instagram.com/<handle>/reels/`.
2. Screenshot. If Instagram shows a login wall, stop and ask the user to log in to Instagram in Chrome.
   If the extension asks for permission for instagram.com, tell the user to allow it and wait.
3. Run the contents of `SK/collect_tiles.js` with `javascript_tool`. The tool call times out after about
   45 s, so for big accounts start it in the background (wrap it so it stores its result in
   `window.__tiles` and returns at once), then poll with a short script that waits ~40 s and reports the
   count; read the tiles back in chunks of about 50 if the output is cut off (paste the file's text; set
   `MAX` at the top to about 3x the reels wanted, e.g. 200 for a 6-month window of a daily poster).
   It only scrolls the page and reads the tiles: shortcode and the view count shown on each tile,
   newest first. It pauses 2-3 s between scrolls like a person.
4. Save the returned JSON with the Write tool as `<out>/tiles.json`. Keep the tab for step 2.

Rules for this step - they protect the user's account:
- Read only. Never like, follow, comment, message, save or post.
- Do not call Instagram's internal API endpoints from the page; read what the page shows.
- One tab, closed when done. If a tile shows no number (some accounts hide views), say so; the
  sheet will rank those by likes instead.

## 2. Download the reels through Chrome

The reels download in the same logged-in Chrome tab, one reel page at a time, so no cookies file and
no yt-dlp login are needed. Each reel's page already carries its video, thumbnail and stats; the
script reads them from the loaded page and has Chrome save the files to the user's Downloads folder.
The video address stays inside the page (the Chrome tool blocks signed addresses from tool output).

1. Check the one-time Chrome setting from setup step 6 is done. If files stop appearing in Downloads
   after the first one, that setting is missing: stop and ask the user to do it.
2. For every reel in `tiles.json` (all of them if the user wants all, otherwise every reel - ranking
   happens later), in ONE tab, with `browser_batch` holding about 5 reels per call:
   `navigate` to `https://www.instagram.com/<handle>/reel/<code>/`, then `javascript_tool` with the text
   of `SK/chrome_reel.js` (HANDLE and CODE filled in), then `computer` `wait` 2 seconds.
   A line starting `ERR` means the data was not on the page yet: run that reel again.
3. Run `SK/chrome_meta_dump.js` (HANDLE filled in) once. It saves `igclone_<handle>_meta.json` to
   Downloads. Close the tab.
4. Sort, rank and file everything:

```
python SK/fetch_reels.py "<out>/tiles.json" --out "<out>" --handle <handle> --top 50 --months 6 --chrome-meta "<Downloads>/igclone_<handle>_meta.json"
```

It ranks the reels in the window by the tile's view count, moves the top N from Downloads into `<out>`
with the rank, views and date in the name (`01 - 2.1M views - 2026-10-16 - <handle>_<code>.mp4`,
`... - caption.txt`, `... - info.json`, `... - thumbnail.jpg`) and writes `reels.json` for the report.
Reels outside the top N stay in Downloads as `igclone_<handle>_*`: ask before deleting them.
For every reel, use `--top` equal to the number of tiles and `--months 0`.

Pace: about 5 seconds a reel. Do not run several accounts back to back.

### Fallback: yt-dlp with a cookies file

Only if the Chrome route fails. Instagram refuses logged-out downloads, so yt-dlp needs a login:

```
python SK/fetch_reels.py "<out>/tiles.json" --out "<out>" --handle <handle> --top 50 --months 6 --cookies "<cookies.txt>"
```

- `--cookies <file>`: a Netscape cookies.txt for instagram.com the user exported themselves (e.g. with
  the "Get cookies.txt LOCALLY" extension), kept outside the output folder. Never ask for its
  contents, never print it.
- `--browser firefox`: yt-dlp reads Firefox's login. Chrome itself does not work here on Windows
  (its cookie store is locked and encrypted).
If it prints `LOGIN NEEDED`, the cookies are missing or expired.

## 3. Watch the reels and label them

```
python SK/make_sheets.py "<out>"
```

This writes `<out>/_sheets/<code>.jpg` (8 frames across each reel) and, if faster-whisper is
installed, `<out>/_sheets/<code>.txt` (spoken words; on music reels it is song lyrics or noise, so use
it only to tell whether the person talks, and never quote lyrics in the report). Look at EVERY sheet, read its caption.txt and
transcript, then write `<out>/labels.json`:

```json
{
  "DekTPlUI7wZ": {
    "format": "Casual -> cosplay transition",
    "source": "Spy x Family",
    "character": "Yor Forger",
    "hook": "none, costume from frame 1",
    "setting": "beige bedroom wall",
    "sound": "Original audio",
    "hook_score": 11,
    "ai_ease": 14,
    "notes": "Recognisable mainstream character, full costume at once, simple sway dance"
  }
}
```

- `format`: reuse the same few names across reels so they group (5-10 formats, not 50).
- `source`: the topic/series/category the reel belongs to; same rule - group, don't invent one per reel.
- `hook`: the on-screen text or first-second action that makes people stay.
- `sound`: "Original audio" or the song name. If unsure, open the reel page in Chrome (read-only) and
  read the audio line under the username; otherwise write "unknown".
- `hook_score` 0-15 and `ai_ease` 0-15 are your judgement: hook strength, and how easy the reel is
  to recreate with AI (one person, one room, fixed camera = easy; crowds, stunts, text skits = hard).

Then write `<out>/insights.md` with exactly two headings, `## What works` and
`## What this means for <the user's model>`. Short paragraphs; every claim backed by a number from the
data (views, medians, counts). Say which formats/sources to lead with, which to avoid, how long reels
should be, and how many reels one idea/costume can carry.

## 4. Build the sheet

```
python SK/build_report.py "<out>" --handle <handle>
```

Writes `<out>/<handle> analysis.html`: headline numbers, your insights, tables by format, sound and
source (reels, total views, share, median views, like rate, score), and every reel with its frame strip
linking to the downloaded video. Open it for the user and give the 3-5 numbers that matter most.

Score (0-100) = reach 0-40 (log of views vs the top reel) + likes per view 0-20 (8% = full) +
comments per 1K views 0-10 (1.0 = full) + hook 0-15 + AI ease 0-15. The first three are calculated,
the last two are Claude's judgement - say that when presenting it.

## Similar accounts (optional)

If asked, open the account's profile, use Instagram's "Suggested for you" / similar accounts, and for
each one read the Reels tab (same read-only rules) to note followers, the median views of its 12 newest
reels and its best recent reel. Write them to `<out>/../accounts to follow.md` as a table.

## Do not

- Repost, re-upload or share the downloaded reels. They are for study only.
- Recreate a reel one for one. Instagram detects copied and recycled reels; take the format and make a
  new video.
- Put cookies, passwords or session values in chat, in the report, or in the output folder.
