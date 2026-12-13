# Skill install tutorial: plan

**The step-by-step recording guide is `RECORDING.md`.** It is the source of truth for what to film.

The pack has two skills: **insta-reels-download** (Chrome: reads the Reels tab, downloads every reel,
ranks them) and **insta-reels-analyze** (any folder of reels: frame strips, Claude watches and labels each
reel, builds the analysis page). Split so the Chrome setup only gates downloading, members can download
without analysing, and analyse any folder they already have (they paste its path).

A members' tutorial video: install Claude Code, download the Aiorbust skills pack, and get Claude Code
to pick the skills up. The first skill in the pack is the two skills (download an Instagram
account's top reels and build the statistics sheet). Its source is in `skill/insta-reels-download/ and skill/insta-reels-analyze/`.

Plan written 2026-12-12. Recording and building happen on a second machine: see `HANDOFF.md`.

## Decisions (defaults taken; change any of them before recording)

| Decision | Default | Alternative |
| --- | --- | --- |
| How members get the skills | `aiorbust-skills.zip` in the members area, installed by pasting one prompt into Claude Code | Private GitHub plugin marketplace (`/plugin install`): easier updates, but every member needs a GitHub account and an invite |
| Platforms filmed | Windows in full, Mac as short inserts for the steps that differ (install line, skills folder path) | Windows only |
| Narration | Jason's own recorded voice | ElevenLabs (quote the character count and get a yes first) |
| Fresh install on camera | Jason does the install clicks by hand on the second machine while Claude runs OBS | A second Windows user account, or Windows Sandbox (Windows Pro only) |

## How members get the skills

1. Download `aiorbust-skills.zip` from the members area (link: to be added).
2. Open `INSTALL-PROMPT.txt` (in the zip; source `skill/INSTALL-PROMPT.txt`) and paste its message into
   Claude Code. It tells Claude to unzip each skill into the personal skills folder, one level deep,
   replace older copies and list what it installed.

3. Claude unzips each skill into `~/.claude/skills/<name>/` (Windows: `C:\Users\<you>\.claude\skills\`)
   and says to restart Claude Code.
4. Connect Claude Code to Chrome, once (steps in `INSTALL-PROMPT.txt` and in the next section).
5. After the restart they type `set up insta-reels-download` and `set up insta-reels-analyze`: Claude checks Python and ffmpeg, the Chrome
   connection and the Chrome download setting, and asks before installing anything missing.
6. Fallback for anyone whose install fails: move the folder by hand. The usual mistake is unzipping one
   level too deep (`skills\insta-reels-download / insta-reels-analyze\insta-reels-download / insta-reels-analyze\SKILL.md`).

## What members need for the bulk download

The skill reads the Reels tab and downloads every reel through the member's own logged-in Chrome,
driven by Claude. That needs four one-time steps. None of them can be done by the skill itself, because a
skill only runs once Claude Code is open and Claude cannot install a browser extension or type `/chrome`.

| Step | What the member does | Why |
| --- | --- | --- |
| 1. Claude in Chrome | Install the "Claude" extension in Google Chrome ([Web Store](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn)), sign in with the same Claude account as Claude Code, pin it | Claude can only control a browser through this extension. Paid plan: Pro, Max, Team or Enterprise |
| 2. Turn it on in Claude Code | Type `/chrome` in Claude Code and choose "enabled by default" (or start with `claude --chrome` each time) | Claude Code ignores the browser unless this is on. Set by default, members just type `claude` |
| 3. Restart Chrome, log in to Instagram | Close and reopen Chrome once, then log in at instagram.com (a spare account is fine) | Chrome reads the connection on startup. The reels download through this login, so no cookies file is needed |
| 4. Allow several downloads | `chrome://settings/content/automaticDownloads` > Allowed to automatically download multiple files > Add > `[*.]instagram.com` | Chrome blocks a site from saving more than one file in a row. Without it only the first reel saves |

When Claude first acts on instagram.com the extension asks permission: the member allows it.
Google Chrome only (the docs disagree on Edge and Brave). If the desktop app's Code tab does not show the
Chrome tools, use Claude Code in the terminal: the docs only describe `/chrome` for the terminal and VS Code.

Fixes when it won't connect: `/chrome` > "Reconnect extension"; check the extension is on at
`chrome://extensions`; "Browser extension is not connected" usually means Chrome and Claude Code are
signed in to different Claude accounts (`/status` shows Claude Code's).

Source: [code.claude.com/docs/en/chrome](https://code.claude.com/docs/en/chrome.md), checked 2026-12-12.

Proven on 2026-12-12: all 120 reels of @yunabunxo downloaded this way (about 5 s a reel), no cookies file.
The cookies file with yt-dlp stays in the skill only as a fallback for the download step; it still needs
Chrome for the reel list.

Not offered: claude.ai's "Upload a skill". It runs skills in a cloud sandbox that cannot reach the
member's Chrome, Instagram login or yt-dlp.

### Changes to make to the skill pack before recording (still to do)

- [x] Add a setup mode to the two skills: "set up insta-reels-download / insta-reels-analyze" makes Claude check and install
      yt-dlp, ffmpeg and the optional faster-whisper one at a time, check Claude in Chrome is connected, and
      walk through the Chrome connection and the Chrome download setting.
- [x] Add `INSTALL-PROMPT.txt` to the zip (`skill/INSTALL-PROMPT.txt`).
- [x] Build `aiorbust-skills.zip` with each skill as a top-level folder (HANDOFF.md, setup step 3).
- [ ] Test the paste-in install on a machine with no skills folder.
- [x] Download through Chrome instead of a cookies file (`chrome_reel.js`, `fetch_reels.py --chrome-meta`):
      tested on 120 reels.
- [x] Chrome connection steps in `INSTALL-PROMPT.txt` and in setup mode.
- [ ] Test the whole member route on a fresh machine: extension, `/chrome`, download setting, first run.
- [ ] Check whether the desktop app's Code tab can use Claude in Chrome (not documented).

## The video

About 8 to 10 minutes. House style from `.claude/skills/aiorbust-video/` with every rule in
`references/jason-feedback.md`: Jason's voice, hard cuts, real screen recordings with no automated camera
moves, simple animated bullets that land on his words, the section title kept on top, no time bar, no
captions, no ladder cards, real logos.

| # | Scene id | Section | Shown with |
| --- | --- | --- | --- |
| 1 | `s01` | What you'll have at the end | The real `g8ner.hana analysis.html` scrolling; three numbers: 10.3M views in the top 50, 70% from the top 5, 24.8K median reel |
| 2 | `s02` | What you need | Bullets with real logos: a paid Claude plan, Windows or Mac, Google Chrome, the Claude in Chrome extension |
| 3 | `s03` | Install Claude Code | Recording. Windows: Git for Windows, then the PowerShell install line. Mac: the Terminal install line |
| 4 | `s04` | First launch and sign-in | Recording: `claude`, browser sign-in (email hidden), the first prompt |
| 5 | `s05` | Download the skills pack | Recording: members area, the zip landing in Downloads |
| 6 | `s06` | Let Claude install it | Recording: paste the install prompt, Claude unzips the skill. One unbroken take |
| 7 | `s07` | Check it's picked up | Recording: restart, `/insta-reels-download` or "what skills do you have?" |
| 8 | `s08` | Connect Chrome | Recording: install the Claude extension from the Web Store, sign in, pin it; `/chrome` > enabled by default; restart Chrome; log in to Instagram |
| 9 | `s09` | Allow downloads, then set up | Recording: `chrome://settings/content/automaticDownloads`, add `[*.]instagram.com`; then `set up insta-reels-download` and `set up insta-reels-analyze` ticking everything off |
| 10 | `s10` | First run | Recording: one account, the Reels tab scrolling, reels landing in Downloads, the sheet opening. One unbroken take, sped up where it waits |
| 11 | `s11` | Updates and if it breaks | Bullets: download the new zip and run the same prompt; common errors: Chrome not connected (Reconnect, same account), only one reel saved (the download setting), login wall (log in to Instagram in Chrome) |

### Confirm before recording

These change over time. Check each against the official docs on recording day:

1. The Claude Code install commands for Windows and Mac, and whether Windows still needs Git for Windows.
2. Which Claude plans include Claude Code.
3. Whether the desktop app's Code tab picks up personal skills in `~/.claude/skills`. If it does, it may be
   the easier route for beginners than the terminal.
4. The Claude in Chrome extension: Web Store listing, which plans include it, and that `/chrome` still turns
   it on by default in Claude Code.
5. Whether the desktop app's Code tab can use Claude in Chrome.

### Never on screen

- The sign-in email, the Claude account page, and any billing page.
- API keys and tokens.
- Other people's DMs or notifications in the Instagram tab.

Film with a spare Instagram account and log it out after.
