# Handoff: record and build the skill install tutorial

Brief for the Claude Code session on the recording machine. Read `RECORDING.md` (what to film, step by step) and `PLAN.md` in this folder first, then
`.claude/skills/aiorbust-video/SKILL.md`, `references/design.md` and `references/jason-feedback.md`.
Where they disagree, `jason-feedback.md` wins.

## What you are making

The members' tutorial in `PLAN.md`: scenes `s01` to `s11`, about 8 to 10 minutes, in Jason's voice, built
with the aiorbust-video kit. Screen recordings carry most of it. Slides are simple animated bullets.

## What is in this branch

| Path | What |
| --- | --- |
| `video/skill-install-tutorial/PLAN.md` | Decisions, the scene list, what to confirm, what never goes on screen |
| `video/skill-install-tutorial/skill/insta-reels-download/ and skill/insta-reels-analyze/` | The skill members get. Build `aiorbust-skills.zip` from it (see below) |
| `tools/obs/obs_control.py` | OBS control over obs-websocket. Reads port and password from OBS's own config at run time |
| `video/fanvue-intro/build.py`, `recorded.py` | The worked example: scenes as HTML, rendered frame by frame, aligned to Jason's recorded WAVs |

## Setup on this machine

1. Check, without recording anything: OBS running with its WebSocket server on (Tools > WebSocket Server
   Settings), `pip install websocket-client`, Chrome, ffmpeg, Python, Node (for `npx hyperframes`).
2. `python tools/obs/obs_control.py status` and `scenes` are read-only and safe.
3. Build the zip members will download:
   `cd video/skill-install-tutorial/skill && python -c "import shutil; shutil.make_archive('../aiorbust-skills','zip','.')"`
   The zip holds `INSTALL-PROMPT.txt` and each skill as a top-level folder. Check with
   `python -c "import zipfile;print(zipfile.ZipFile('aiorbust-skills.zip').namelist())"`.
4. Memory may be tight: render with `WORKERS=2`, or `WORKERS=1` under about 3 GB free.

## Rules

- **Recording captures the screen and mic.** Ask Jason before every `start`. After every `stop`, give him
  the saved file path the script prints. You cannot see or hear the capture, so never comment on framing,
  levels or take quality.
- **You cannot film your own install.** Jason does scenes `s03` and `s04` by hand on camera (or on a second
  Windows user account that has never had Claude Code). You run OBS and tell him the next step.
- **Never on screen:** see the list in `PLAN.md`. If a secret shows up, stop, tell Jason, and the take is
  redone; never keep it and blur it later without telling him.
- **Never handle secrets.** Don't type, read out or write down the sign-in, API keys or cookie values.
- **Claude in Chrome is required for the skill.** Read "What members need for the bulk download" in
  `PLAN.md`. On the recording machine, scene `s08` films installing the extension and `/chrome`, so do it
  on camera, not beforehand. You can't type `/chrome` yourself: Jason does it.
- **Money:** nothing in this video should need generation. Any B-roll (MiniMax H3) or ElevenLabs voice
  needs the cost quoted and Jason's "go" first.
- **Queue fixes, render on his word.** Keep a `fix-list.md` here with timestamp, scene id and the change.
  Don't re-render until he says go.
- Don't overwrite a file open in his player: write `-v2`, `-v3`.
- Don't commit media. `*.mp4`, `*.wav`, `_work/` and `voice/` are git-ignored; keep it that way.

## Order of work

1. Confirm the five items under "Confirm before recording" in `PLAN.md` and note what changed.
2. Write the narration, one paragraph per scene, into `script.md` here. Free-talking, full sentences;
   state what to do and what it costs, not how it works. Show it to Jason.
3. Record the takes, one OBS file per scene, in scene order. `s06` and `s10` are single unbroken takes.
4. Jason records his voice-over against `script.md`.
5. Build `build.py` here on the pattern of `video/fanvue-intro/build.py`, aligned to his WAVs as
   `recorded.py` does. Slides from `kit/brand.css` and `kit/brand.js` only.
6. Render `s01` to `s03` as a preview (`UPTO=s03`), open it, give the path, wait for his go.
7. Full render. Give the path.

## Report back

- The final mp4 path.
- Anything from "Confirm before recording" that changed (commands, plans, extension names).
- Anything still open, such as the members-area download link.
- Commit `script.md`, `build.py` and `fix-list.md` to this branch (no media) and push.
