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
   - yt-dlp (fallback only): `pip install -U yt-dlp`
   - ffmpeg: `winget install ffmpeg` (Windows) or `brew install ffmpeg` (Mac)
   - optional: `pip install faster-whisper` (spoken words per reel)
3. Connect Claude Code to Chrome (one time): install the "Claude" extension in Google Chrome
   (https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn), sign in with the
   same Claude account as Claude Code, then type `/chrome` in Claude Code and turn Chrome on by default
   (or start Claude Code with `claude --chrome`). Restart Chrome once and log in to instagram.com there.
4. Let Chrome save several files from Instagram: open `chrome://settings/content/automaticDownloads`,
   under "Allowed to automatically download multiple files" click Add and type `[*.]instagram.com`.
5. In Claude Code type `set up insta-format-clone`: Claude checks the rest and helps fix anything missing.

The reels download through your own logged-in Chrome, so no cookies file is needed. (A cookies file
with yt-dlp is still supported as a fallback.)

## Use

In Claude Code, say for example:

> clone the format of @somecreator - top 50 reels from the last 6 months, my model is a fitness girl.

Claude will read the Reels tab (read-only), download the reels, label them and open the sheet.

## What it does not do

- It never likes, follows, comments, messages or posts.
- It does not call Instagram's private API from your browser; it reads what the page shows.
- Your account is still the one browsing, so do not run it on dozens of accounts back to back.
