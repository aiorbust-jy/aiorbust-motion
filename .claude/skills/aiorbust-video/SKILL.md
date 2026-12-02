---
name: aiorbust-video
description: Make a video, or any part of one, for Aiorbust in the Aiorbust house style (glowing glass cards and wires on black, flame-orange glow, from the aiorbust.ai platform) - plan, script, motion graphics, AI-generated plates, edit. Use whenever the user asks for an Aiorbust video, intro, title card, explainer, chapter card, stat card, lower third, subtitle, timing cut or course video, without needing to describe the design.
---

# Aiorbust video, house style

The user should not have to describe the design. Read `references/design.md` before making any visual:
it holds the colours, the building blocks, the motion rules and the rule for which shots are code and
which come from a video model. The approved example is `preview/slide3.html`.

## Workflow
1. **Facts.** Every number on screen has a source. Prices carry the date they were checked.
2. **Plan.** Sections, what each shot shows, whether it is code or a generated plate, and the exact
   credit cost of any generation. Show it and wait for a yes before spending credits.
3. **Voice first** when there is narration, then build the picture to the voice.
4. **Graphics.** One folder per scene. Start from `kit/brand.css` and `kit/brand.js`, never from other
   colours or fonts.
5. **Check.** Look at real frames across the whole video, then give the full file path.

## Rules that are easy to break
- Text never goes into a video-model prompt. Generated clips are plates; words go on top in code.
- Characters and illustration animation are generated (Seedance 2.5 or MiniMax H3), not drawn in code.
- The camera always moves, and something always carries into the next scene. Static slides are wrong.
- Copy states the price and the next step, never how the product works (see design.md).
- Never synthesize music or sound effects. Real recordings only, chosen by the user.

## Tools
- `tools/outline-video/build_timing.py`: a silent, text-only cut of an outline at its planned length,
  for judging pacing before anything is recorded.
- Render scenes with HyperFrames (`npx hyperframes render <scene> -q high -o out.mp4`) so every layer
  stays editable; stills with Chrome headless `--screenshot`.
