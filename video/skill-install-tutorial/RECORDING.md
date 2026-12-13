# What to record, step by step

The members tutorial for the two Aiorbust Instagram skills:

- **insta-reels-download** downloads an account's reels through your Chrome.
- **insta-reels-analyze** turns a folder of reels into an analysis page.

Record each step as its own OBS file, named after its step (`step07-chrome-extension.mp4`). Claude starts
and stops OBS only when you say so.

## Before you start

- [ ] Use a spare Instagram account, already logged in to Chrome **after** step 9 (not before).
- [ ] Close Discord, email, Telegram and anything that pops up notifications.
- [ ] The machine has NO Claude Code, no Claude extension, and no skills yet (so the install is real).
- [ ] Have `aiorbust-skills.zip` ready to put in Downloads (or the members-area page live).
- [ ] Pick the demo account to download. Use one with 30-60 reels so the run is short.
- [ ] Have `yunabunxo analysis.html` open in a tab for step 1.

Never on screen: your Claude sign-in email, the Claude account or billing page, any password,
anyone's DMs.

---

## Part 1 - What you get

### Step 1. The result (30 s)
**Show:** `yunabunxo analysis.html`. Scroll slowly:

1. The headline numbers.
2. "What works".
3. The table by format.
4. Click one reel's frame strip so the video plays.

**Say:** this is what you'll have in about 20 minutes for any Instagram account: every reel, ranked,
watched and broken down, so you know what to post.

### Step 2. What you need (slide, no recording)
**Show:** four bullets:

1. A paid Claude plan.
2. Claude Code.
3. Google Chrome.
4. 10 minutes of one-time setup.

---

## Part 2 - One-time setup

### Step 3. Install Claude Code (only if your audience needs it)
**Do:** open PowerShell or Terminal, paste the install command from claude.com/claude-code, then type
`claude`.
**Show:** the install finishing and Claude Code's first screen.
**Note:** check the install command on the day.

### Step 4. Sign in to Claude Code
**Do:** follow the browser sign-in, then come back to the terminal.
**Show:** the "logged in" line in the terminal.
**Careful:** crop or cut the browser page that shows your email.

### Step 5. Download the skills pack
**Do:** open the members area and click download for `aiorbust-skills.zip`.
**Show:** the zip in the Downloads folder. Don't unzip it.

### Step 6. Install the skills (one unbroken take)
**Do:**

1. Open `INSTALL-PROMPT.txt` from the zip.
2. Copy the message between the lines.
3. Paste it into Claude Code.
4. Let Claude unzip it.

**Show:** Claude answering "installed insta-reels-download and insta-reels-analyze, restart Claude Code".
**Say:** that's the whole install, one paste.

### Step 7. Install the Claude extension in Chrome
**Do:**

1. Chrome Web Store, search for "Claude" (by Anthropic).
2. Click Add to Chrome.
3. Sign in.
4. Pin it to the toolbar.

**Say:** sign in with the **same Claude account** you use in Claude Code. This is the number one reason it
doesn't connect.

### Step 8. Connect Claude Code to Chrome
**Do:**

1. In Claude Code type `/chrome` and choose the option that turns Chrome on by default.
2. Close Chrome completely and open it again.
3. Close Claude Code and open it again (`claude`).

**Show:** `/chrome` again with Status: connected.
**Say:** you only do this once. After this, just type `claude` like normal.

### Step 9. Log in to Instagram in Chrome
**Do:** go to instagram.com and log in.
**Careful:** cut the password typing. Show only the logged-in feed.
**Say:** use a spare account if you have one. The skill only looks, it never likes or follows.

### Step 10. Let Chrome save several files from Instagram
**Do:**

1. Paste `chrome://settings/content/automaticDownloads` into the address bar.
2. Under "Allowed to automatically download multiple files", click Add.
3. Type `[*.]instagram.com` and click Add.

**Say:** without this, Chrome saves the first reel and blocks the rest.

### Step 11. Run setup
**Do:**

1. Type `set up insta-reels-download`.
2. When it finishes, type `set up insta-reels-analyze`.

**Show:** Claude checking Python, ffmpeg and the Chrome connection, asking before installing anything
missing, and ending with a checklist with everything ready.

---

## Part 3 - Download an account's reels

### Step 12. Ask for the reels (one take, speed it up in editing)
**Do:** type `download all reels from @<demo account>`. Answer Claude's questions: all reels, the
default folder.
**Show, in this order:**

1. Claude opening a new Chrome tab on the account's Reels tab.
2. The grid scrolling by itself.
3. Reels opening one after another, with files landing in Downloads.
4. Claude's final message: how many reels, where, and the top 3.
5. The folder, with files named `01 - 452K views - 2026-10-09 - ....mp4`.

**Editing:** keep the first 10 seconds of each phase at normal speed, then 8-10x.
**Say:** about 5 seconds a reel, and you can leave it running. If Chrome asks to allow instagram.com,
click Allow.

---

## Part 4 - Analyse the reels

### Step 13. Run the analysis on the folder (one take, speed it up)
**Do:**

1. Copy the reels folder's path (in Explorer: right-click the folder > Copy as path).
2. Type `use insta-reels-analyze on "<paste the path>" - my model is <your model's niche>`.

**Show, in this order:**

1. Claude indexing the folder ("120 reels, 120 with views").
2. Claude making frame strips.
3. Claude watching the review sheets and labelling.
4. Claude writing the insights.
5. The analysis page opening.

**Say:** it actually watches every reel, 8 frames each, plus what's said. It works on any folder of
reels, not only ones from the download skill.

### Step 14. How to read the analysis page (the section members rewatch)
**Do:** scroll the page slowly, top to bottom. Use the real numbers on screen.

1. **The headline numbers:**
   - total views
   - the share from the top 5
   - the median reel (the account's normal day)
   - the median length
   - how many reels use original audio
2. **What works:** each point has a number behind it.
3. **What this means for your model:** the plan in plain words.
4. **The format table:** compare **median views**, not total views. One viral reel makes a total look big.
5. **The sound and source tables.**
6. **The score column:**
   - Out of 100: reach, likes and comments are calculated.
   - Hook and AI-ease are Claude's judgement.
   - Sort by score to find reels to borrow the format of.
7. **Click a frame strip** to play the reel.

**Say:** you're copying the format (the hook, the length, the setting, the idea), never the video.

### Step 15. Turn it into a plan
**Do:** type `turn this into a 2-week posting plan for my model`.
**Show:** Claude's plan: which formats on which days, and the hooks to use.

---

## Part 5 - Wrap up

### Step 16. If something breaks (slide)
- **"Chrome not connected":** type `/chrome` > Reconnect extension. Check Chrome and Claude Code use the same
  Claude account.
- **Only one reel saved:** step 10 is missing.
- **Login wall:** log in to Instagram in Chrome.
- **A new version of the skills:** download the new zip and paste the same install message again.

### Step 17. Rules (slide)
- Never repost the downloaded reels.
- One or two accounts a day.
- Never paste a password into Claude.
