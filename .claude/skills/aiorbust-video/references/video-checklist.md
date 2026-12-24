# Video checklist

The standing version of the 26 fixes Jason asked for on the influencer system / Claude skills video
(Dec 2026, `video/influencer-system/`). Apply these from the first draft of every new video, so they don't
have to be asked for again. `jason-feedback.md` holds the wider rules; this is the list to check against.

## Plan: what each scene shows

1. **Skill, prompt or exact setting named -> show the real one.** The skill file, the terminal running it, the
   prompt text, the model / resolution / duration / credits. Zoom or pan to the part being named and glow on
   that exact line or field as it is said.
2. **Every tool gets its official logo** beside its plain-text name when it comes up, unaltered, landing on the word.
3. **A provider or website gets its logo and a real, fresh screenshot of its site.**
4. **Software doing the work is shown really working.** Use a real recording of Claude in Chrome driving the page,
   not only a mock window.
5. **Explain an agent with a terminal wired to a browser.** One typed line in Claude Code, a glowing wire into the
   browser, an orange Claude cursor that scrolls, clicks and types, and the terminal logging each action.
   Don't use a circle / loop diagram (read, decide, click, check): it was built and then removed.
6. **"This way doesn't work" is shown failing**, then cut to the route that works: red X on each attempt,
   green ticks on the working one.
7. **A library or board of examples plays full screen**, long enough to take in.
8. **Finished results play side by side**, each with its model logo and name.
9. **A claim over footage gets short plain-text verdicts** landing on the words (green tick / red X).
10. **Motion graphic first, then the real footage as proof** that it ran, with a counter where there is a count.

## Screen recordings

11. **Alternate full-screen recordings with the branded framed layout.** Full screen when the screen is the point.
12. **Trim every recording:** the OBS window at the start and end, the taskbar, and long waits.
    Condense long processes to the key beats with jump cuts and speed-ups.
13. **Keep agent footage easy to follow:** about 2x, 3x at most for waits. 4.5x was too fast.
14. **Agent footage shows the whole browser window** (tab strip, address bar, the "Claude is working here" bar),
    with no text or callouts on top. Give it a long run so people can watch it work.
15. **Other app footage is cropped to the page**, without tabs or taskbar.
16. **Privacy check on real frames of every clip.** Never show an inbox, file dialogs, folder names, download popups,
    the profile picture or private tabs. Crop to the terminal window, cut the dialog, or blur only that spot.

## Reels and sound

17. **Open on a cold-open hook:** the strongest 5 to 8 seconds of the best reel, with its own audio, before the intro.
18. **Each finished talking reel plays once in full, with its own audio:** full screen, 9:16 centred on a blurred
    copy of itself, no text. Place it right after the scene that explains it.
19. **The voiceover pauses for those reels.** Insert them as separate segments between scenes after the main render,
    so the narration timing doesn't move (`video/influencer-system/inserts.py`).
20. **Everything else under the voice is muted.** Match reel loudness to the narration.
21. **Reels shown as original work use original lines.** Reword any line taken from a reference reel before publishing.

## Before calling a draft done

- No text boxes, time bar or captions anywhere.
- No placeholder scenes left.
- Every rule above checked against real frames across the whole video, not only the changed scenes.
- Models, lengths and prices on screen, in the thumbnail and in the description match what the video shows.
- New fixes go in the video's own fix list. When one applies to every video, add it here too.

## Worked example

| File in `video/influencer-system/` | What it does |
| --- | --- |
| `build.py` (only on Jason's PC, not in the repo) | The scenes, logos, full-screen layouts and browser-agent animation |
| `recorded.py` | Aligns the recorded narration to the scenes |
| `prep_clips.py` | Trims, crops, blurs and speeds up the screen recordings |
| `inserts.py` | Adds the cold open and full reels with their own audio |

The recordings, voice files and renders are not in the repo, so the scripts are for reference and won't run from a
fresh clone.
