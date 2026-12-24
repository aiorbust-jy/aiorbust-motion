---
name: aiorbust-video
description: Make a video, or any part of one, for Aiorbust in the Aiorbust house style (glowing glass cards and wires on black, flame-orange glow, from the aiorbust.ai platform) - plan, script, motion graphics, AI-generated plates, edit. Use whenever the user asks for an Aiorbust video, intro, title card, explainer, chapter card, stat card, lower third, subtitle, timing cut or course video, without needing to describe the design.
---

# Aiorbust video, house style

The user should not have to describe the design. Read `references/design.md` before making any visual:
it holds the colours, the building blocks, the motion rules and the rule for which shots are code and
which come from a video model. The approved example is `preview/slide3.html`.

Then read `references/jason-feedback.md`. It is everything Jason asked for on the Fanvue guide video:
no time bar, no captions, no ladder cards, simple animated bullets, real posts and screens over icons,
B-roll from MiniMax H3, queue fixes until he says go. Where it disagrees with this file or
`design.md`, it wins. The worked example of all of it is `video/fanvue-intro/build.py`.

Then read `references/video-checklist.md`: the fixes from the influencer system video, kept as standing rules.
Plan every new video against it, and check the draft against it before showing it. Its worked example is
`video/influencer-system/` (`build.py` is only on Jason's PC).

## Workflow
1. **Facts.** Every number on screen has a source. Prices carry the date they were checked.
2. **Plan.** Sections, what each shot shows, whether it is code or a generated plate, and the exact
   credit cost of any generation. Show it and wait for a yes before spending credits.
3. **Voice first** when there is narration, then build the picture to the voice.
4. **Graphics.** One folder per scene. Start from `kit/brand.css` and `kit/brand.js`, never from other
   colours or fonts.
5. **Check.** Look at real frames across the whole video against `references/video-checklist.md`, then give the
   full file path.

## Rules that are easy to break
- No text boxes: words sit straight on the background. Glass frames are only for media.
- Text never goes into a video-model prompt. Generated clips are plates; words go on top in code.
- Characters, B-roll and illustration animation are generated (MiniMax H3 on kie is Jason's choice), not drawn in code.
- Graphic slides get a slow camera push-in. Screen recordings get at most a slow
  push-in or pan to the part being named; agent runs and other footage get no automated camera moves.
- Never draw the bottom time bar (progress wire and clock), and no burned-in captions unless asked.
- Copy states the price and the next step, never how the product works (see design.md).
- Never synthesize music or sound effects. Real recordings only, chosen by the user.

## Tools
- `tools/outline-video/build_timing.py`: a silent, text-only cut of an outline at its planned length,
  for judging pacing before anything is recorded.
- Render scenes with HyperFrames (`npx hyperframes render <scene> -q high -o out.mp4`) so every layer
  stays editable; stills with Chrome headless `--screenshot`.
