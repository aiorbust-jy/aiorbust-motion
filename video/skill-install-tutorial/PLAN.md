# Skill install tutorial: plan

A members' tutorial video: install Claude Code, download the Aiorbust skills pack, and get Claude Code
to pick the skills up. The first skill in the pack is `insta-format-clone` (download an Instagram
account's top reels and build the statistics sheet). Its source is in `skill/insta-format-clone/`.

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
4. After the restart they type `set up insta-format-clone`: Claude checks Python, yt-dlp and ffmpeg, asks
   before installing what is missing, then walks them through Claude in Chrome and the cookies file.
5. Fallback for anyone whose install fails: move the folder by hand. The usual mistake is unzipping one
   level too deep (`skills\insta-format-clone\insta-format-clone\SKILL.md`).

Not offered: claude.ai's "Upload a skill". It runs skills in a cloud sandbox that cannot reach the
member's Chrome, Instagram login or yt-dlp.

### Changes to make to the skill pack before recording (still to do)

- [x] Add a setup mode to `insta-format-clone`: "set up insta-format-clone" makes Claude check and install
      yt-dlp, ffmpeg and the optional faster-whisper one at a time, check Claude in Chrome is connected, and
      walk through the cookies file.
- [x] Add `INSTALL-PROMPT.txt` to the zip (`skill/INSTALL-PROMPT.txt`).
- [x] Build `aiorbust-skills.zip` with each skill as a top-level folder (HANDOFF.md, setup step 3).
- [ ] Test the paste-in install on a machine with no skills folder.
- [ ] Test a real download with a member-style cookies file (not yet done).

## The video

About 8 to 10 minutes. House style from `.claude/skills/aiorbust-video/` with every rule in
`references/jason-feedback.md`: Jason's voice, hard cuts, real screen recordings with no automated camera
moves, simple animated bullets that land on his words, the section title kept on top, no time bar, no
captions, no ladder cards, real logos.

| # | Scene id | Section | Shown with |
| --- | --- | --- | --- |
| 1 | `s01` | What you'll have at the end | The real `g8ner.hana analysis.html` scrolling; three numbers: 10.3M views in the top 50, 70% from the top 5, 24.8K median reel |
| 2 | `s02` | What you need | Bullets with real logos: a paid Claude plan, Windows or Mac, Google Chrome |
| 3 | `s03` | Install Claude Code | Recording. Windows: Git for Windows, then the PowerShell install line. Mac: the Terminal install line |
| 4 | `s04` | First launch and sign-in | Recording: `claude`, browser sign-in (email hidden), the first prompt |
| 5 | `s05` | Download the skills pack | Recording: members area, the zip landing in Downloads |
| 6 | `s06` | Let Claude install it | Recording: paste the install prompt, Claude unzips and installs the tools. One unbroken take |
| 7 | `s07` | Check it's picked up | Recording: restart, `/insta-format-clone` or "what skills do you have?" |
| 8 | `s08` | Connect Chrome | Recording: install Claude in Chrome, connect, Allow on instagram.com |
| 9 | `s09` | The Instagram login file | Recording: export `cookies.txt` to a private folder. The file's contents are never on screen |
| 10 | `s10` | First run | Recording: one account, top 10 reels, the sheet opening. One unbroken take, sped up where it waits |
| 11 | `s11` | Updates and if it breaks | Bullets: download the new zip and run the same prompt; four common errors with their fixes |

### Confirm before recording

These change over time. Check each against the official docs on recording day:

1. The Claude Code install commands for Windows and Mac, and whether Windows still needs Git for Windows.
2. Which Claude plans include Claude Code.
3. Whether the desktop app's Code tab picks up personal skills in `~/.claude/skills`. If it does, it may be
   the easier route for beginners than the terminal.
4. The name and Web Store listing of the Claude in Chrome extension.
5. The cookies export extension still works with Instagram.

### Never on screen

- The sign-in email, the Claude account page, and any billing page.
- API keys, tokens, and the contents of `cookies.txt`.
- Other people's DMs or notifications in the Instagram tab.

Film with a spare Instagram account and log it out after.
