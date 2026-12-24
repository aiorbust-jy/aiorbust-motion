# Jason's feedback on video generation

What Jason asked for while making the Fanvue guide video (Dec 2026,
`video/fanvue-intro/build.py`). These override anything in `design.md` or `SKILL.md` that
disagrees. Read this before planning or building any of his videos.

## How to work with him

- **Queue edits, render on his word.** When he gives fixes, add each one to the video's fix list
  (for the Fanvue guide: `C:\aiorbust-ofm-guide\intro-video\fix-list.md`) with the timestamp, the
  scene id and exactly what changes. Don't re-voice or re-render until he says "go",
  "fix it", "recreate" or "build it".
- **Every generation costs money: say the cost first.** ElevenLabs characters, kie credits, H3 clips.
  Report the balance before and after.
- **Preview a section first, then the whole thing.** Render only up to the part he is reviewing
  (`UPTO=<scene id>`, `OUT_NAME=...-preview-0-10.mp4`), open it, then do the full render.
- **Don't overwrite a file that is open in his player**: Windows refuses. Write a new name (`-v2`, `-v3`).
- **Memory on his PC is tight.** Render with 2 workers, or 1 if the free memory is under about 3 GB
  (`WORKERS=1`). Builds resume, so a crash loses nothing.
- **Tell him when it's done.** Open the file and give him the path.

## Look and feel

- **Raw and genuine, not AI slop.** Hard cuts, real screen recordings scrolled by hand, his own voice.
  No automated camera moves on recordings ("looks like machine"), except the slow push-in or pan to the part
  being named on a full-screen recording (see below). He records those himself in OBS.
- **Never show the time bar** (the progress wire and clock at the bottom). Never.
- **No captions** burned in unless he asks (`CAPTIONS=1`).
- **No stepped "ladder" cards** (cards climbing on a wire, `steps()`). Use simple animated bullet points.
- **Simple, not dynamic.** Animated bullets that land on his words. Not busy layouts.
- **Not just text, not just icons.** Each point needs something to look at, so it can't be only a
  title and chips.
- **Real references first.** Wherever a point can be shown with a real thing, show it:
  - a real Instagram post or profile
  - the real Feed / Stories / Explore / Reels screen
  - the real person's profile when he names someone (e.g. Adam Mosseri, with his name on screen)
  - real reels from `C:\ig-agent\downloads`
  - his proof recordings

  Put short text with them. Build a mock (an Instagram-style post, an Insights card) only when no
  real one exists, and say on screen when the numbers are examples.
- **Real logos.** Use the real brand icons (Simple Icons, plus Fanvue's own logo) with the name,
  e.g. Instagram, TikTok, Telegram, Fanvue, Meta. For brands with no icon, use a wordmark tile in the
  brand's colours. American brands he likes for "built for Americans": alo, lululemon, Sephora,
  In-N-Out, SKIMS, Stanley, Starbucks, Target. Not McDonald's, Nike, Netflix or Apple.
- **Section titles.** A section that runs over several scenes keeps its title on top
  (e.g. "Device setup" on every device scene), with bullets landing as he speaks.
- **Animations show the idea, not just a label.** Examples he liked:
  - a phone whose account gets a red flag
  - Meta's radar sweep catching linked accounts
  - an iCloud sign-out and a factory-reset progress bar
  - signal bars into "5G", with home Wi-Fi crossed out
  - a sign-up field flipping from email to phone number

- **No text boxes. Text sits straight on the background** (rule for every video, Dec 14 2026). Bullets,
  stat rows, labels and captions are plain text: no filled box, no glass card, no pill behind words. A bullet
  is a thin glowing dash or mono index number and the text; rows are split by a hairline at most. Glass
  frames are only for media (screen recordings, reels, photos).
- **Intros look technical and slick, not flying text cards.** Build the opening as a system diagram:
  the glowing wire running across the frame, nodes that light up as he names each step, mono labels,
  numbers counting up, real media plugged into the nodes. No stack of cards sliding in.

- **Mix in full-screen recordings.** When the screen itself is the point (an app's settings, a report, a prompt, a
  board of reels), show the recording or screenshot edge to edge, no logo bar, no frame, no side bullets, with a slow
  push-in or pan to the part he's naming and a glow on the exact field. Alternate with the branded framed layout so
  the video isn't all small previews (Dec 14 2026).

## The character and B-roll

- **His AI character is Lucy** (`C:\lucy\output`, `C:\lucy\lucygoth.com\cover.jpg`).
  - Pick fully clothed shots; crop out anything suggestive in the background.
  - Use her face for "pretty isn't enough", her full goth outfit for the niche, and a gaming setup for
    her background.
  - The gaming setup was made with a Seedream 5.5 edit from her face.
- **B-roll is generated with MiniMax H3 on kie, not Seedance.** Make a Nano Banana Pro still first,
  then a 12 s H3 reference-to-video clip from it. Two clips of about 230 credits together.
  - Anonymous operator: dark hoodie, a mask, phone glow.
  - An ordinary viewer: a normal guy scrolling his phone on a couch.
  - Screens always soft and unreadable; no text or logos in prompts.

## Narration and script

- **His recording is the source of truth.** Scenes, cues and subtitles follow what he actually said
  (`recorded.py` aligns his WAVs). When he records a part, rebuild the scenes around it and drop what
  he didn't say.
- Script voice: free-talking YouTube, full flowing sentences, his words nearly verbatim.
- The free video keeps the exact methods for the private community: name the options, hold back the how.
- No Fanvue partnership or affiliate talk, and never deny one. Don't name creators in the guide's own
  words (Creator A–E); AJ is the exception.
- Flag claims that don't match the proof, e.g. a figure that differs from the recording on screen.
  Never present an edited screenshot as real earnings.

## Generation hosts (his current advice, Dec 2026)

- Photos: Seedream 5.5 in his Recreator app (`C:\lucy\recreator`), on a kie or WaveSpeed key.
- Higgsfield: Instagram reels only. It censors fully NSFW prompts on Wan 3 and Seedance, and Wan 3
  there isn't the cheapest since Black Friday ended.
- Uncensored NSFW video: kie is the best. kie and WaveSpeed have been the most reliable, and kie is
  the cheapest. reAPI sometimes censors NSFW prompts.
