# insta-format-clone (Claude Code skill)

Study any Instagram creator's reels and get a statistics sheet you can build your own model's
content plan from. Claude reads the account's Reels tab in your Chrome, downloads the top reels,
watches every one, and builds `<handle> analysis.html`: what works, by format, by sound, by source,
and every reel scored.

It copies the FORMAT. Never repost the downloaded reels.

## Install

1. Copy this folder into your Claude Code skills folder:
   - Windows: `C:\Users\<you>\.claude\skills\insta-format-clone\`
   - Mac/Linux: `~/.claude/skills/insta-format-clone/`
2. Install the tools:
   - Python 3.10 or newer
   - yt-dlp: `pip install -U yt-dlp`
   - ffmpeg: `winget install ffmpeg` (Windows) or `brew install ffmpeg` (Mac)
   - optional: `pip install faster-whisper` (spoken words per reel)
3. Install the Claude in Chrome extension, open Chrome and log in to Instagram there.
4. Instagram refuses logged-out downloads, so yt-dlp needs your login as a cookies file:
   export `cookies.txt` for instagram.com with a browser extension such as "Get cookies.txt LOCALLY",
   save it somewhere private (not in the output folder), and never share it.
   Or, if you use Firefox and are logged in there, the skill can use `--browser firefox`.

## Use

In Claude Code, say for example:

> clone the format of @somecreator - top 50 reels from the last 6 months, my model is a fitness girl.
> my cookies file is C:\private\ig_cookies.txt

Claude will read the Reels tab (read-only), download the reels, label them and open the sheet.

## What it does not do

- It never likes, follows, comments, messages or posts.
- It does not call Instagram's private API from your browser; it reads what the page shows.
- Your account is still the one browsing, so do not run it on dozens of accounts back to back.
