# insta-reels-download (Claude Code skill)

Downloads an Instagram account's reels - all of them, or the top N by views - through your own
logged-in Chrome, ranked with views, date, caption, likes and comments. For study only; never repost.

Needs: Claude Code (paid Claude plan), Google Chrome with the "Claude" extension connected
(`/chrome` in Claude Code, enabled by default), logged in to Instagram, and Chrome allowed to save
several files from instagram.com (`chrome://settings/content/automaticDownloads` > Add `[*.]instagram.com`).
Python 3.10+ and ffmpeg. Type `set up insta-reels-download` and Claude checks all of it.

Use: `download all reels from @someaccount`. About 5 seconds a reel. Then analyse the folder with
insta-reels-analyze.
