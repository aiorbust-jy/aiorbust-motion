---
name: insta-reels-analyze
description: Analyse a folder of downloaded reels and build an HTML analysis sheet you can plan a model's content from - Claude watches every reel (frame strips, spoken words), labels format, hook, setting and sound, scores hook strength and how easy it is to recreate with AI, and writes what works and what it means for the user's model, with tables by format, sound and source and every reel scored. Use when the user says analyse/study these reels, analyse this folder, build the analysis sheet, "what works for @handle", reel statistics, or pastes a folder of reels. Works on folders from insta-reels-download (best: views, likes and dates included) or any folder of .mp4 reels. Needs no browser.
---

# Analyse a folder of reels

Turns a folder of reels into `<name> analysis.html`: headline numbers, what works, what it means for
the user's model, tables by format, sound and source, and every reel with its frame strip and score.

Scripts are in this skill's `scripts/` folder. Below, `SK` means that folder's full path.

## Setup mode

"Set up insta-reels-analyze", or a step fails because a tool is missing: check and, after asking,
install one at a time, then say what is ready.

1. **Python 3.10+**: `python --version`. Missing: Windows `winget install Python.Python.3.12`, Mac
   `brew install python`.
2. **ffmpeg**: `ffmpeg -version`. Missing: Windows `winget install Gyan.FFmpeg`, Mac `brew install ffmpeg`.
3. **Pillow** (for the review sheets): `python -m pip install pillow`.
4. **faster-whisper** (optional, spoken words per reel): `python -m pip install faster-whisper`.

## 0. Ask first (one message)

- The folder. The user usually pastes its path; take it as given (strip quotes). If they name a handle
  instead, look for `./reference reels/<handle>/`. No folder and no reels yet: tell them to download
  them first with insta-reels-download, or offer to run it.
- What their own model or niche is (for "what this means for <model>").
- Analyse every reel in the folder (default), or only the top N.

## 1. Index the folder

If the folder has `reels.json` (it came from insta-reels-download), use it. Otherwise:

```
python SK/index_folder.py "<folder>" --handle <name>
```

It lists every `.mp4`, takes views from the file name when they are there ("452K views"), likes,
comments, caption and date from a JSON or caption file next to the video when there is one, and the
length from the video. Tell the user what it found ("38 reels, 38 with views, 0 with likes"). Without
views, say the sheet will rank by likes or by file order and that the reach score is not meaningful.

## 2. Make the frame strips

```
python SK/make_sheets.py "<folder>"
```

Writes `<folder>/_sheets/<code>.jpg` (8 frames across each reel) and, with faster-whisper,
`<folder>/_sheets/<code>.txt` (spoken words; on music reels it is lyrics or noise: use it only to tell
whether the person talks, never quote lyrics). About 5-10 s a reel with transcripts: for more than about
40 reels run it in the background.

## 3. Watch every reel and label it

```
python SK/make_review.py "<folder>"
```

Stacks the strips 10 per image in `<folder>/_review/`, with rank, views, likes, comments, length, date,
sound and the start of the caption beside each. Read every image. Look at EVERY reel; never label from
captions alone.

Write `<folder>/labels.json`, one entry per reel code:

```json
{
  "DeQjMy4MSDa": {
    "format": "Flexibility / yoga pose",
    "source": "Gym",
    "character": "",
    "hook": "caption question 'Do you like my moves?', low floor camera",
    "setting": "Gym",
    "sound": "Original audio",
    "hook_score": 12,
    "ai_ease": 12,
    "notes": "Floor-level camera, deep stretch from frame 1"
  }
}
```

- `format`: 5-10 names reused across reels so they group (e.g. talking to camera, skit, outfit try-on,
  workout, lifestyle activity, meme/text trend, transition).
- `source`: the topic, series, costume source or setting category; group, don't invent one per reel.
- `hook`: the on-screen text or first-second action that makes people stay.
- `sound`: "Original audio" or the song name, from reels.json when it is there.
- `hook_score` 0-15 and `ai_ease` 0-15 are your judgement: hook strength, and how easy the reel is to
  recreate with AI (one person, one room, fixed camera = easy; crowds, guns, sports, stunts, other people
  = hard).

## 4. Write the insights

`<folder>/insights.md` with exactly two headings, `## What works` and
`## What this means for <the user's model>`. Short paragraphs; every claim backed by a number from the
data (median views per format, counts, like rates, lengths). Compare medians, not totals: one viral reel
makes a total look big. Say which formats to lead with, which to drop, how long reels should be, how
often the account posts, and how many reels one idea or outfit can carry.

## 5. Build the sheet

```
python SK/build_report.py "<folder>" --handle <name>
```

Writes `<folder>/<name> analysis.html`. Open it for the user and give the 3-5 numbers that matter most.

Score (0-100) = reach 0-40 (log of views vs the top reel) + likes per view 0-20 (8% = full) + comments
per 1K views 0-10 (1.0 = full) + hook 0-15 + AI ease 0-15. The first three are calculated, the last two
are Claude's judgement: say so when presenting it.

Offer next: "turn this into a 2-week posting plan for <model>".

## Do not

- Repost or share the reels. Take the format, make new videos.
- Recreate a reel one for one: Instagram detects copied and recycled reels.
- Quote song lyrics from transcripts.
