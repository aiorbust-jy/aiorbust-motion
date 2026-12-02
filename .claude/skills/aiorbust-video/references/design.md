# Design: Aiorbust, glowing glass on black

The look follows the reference video's own editing style (https://www.youtube.com/watch?v=H7vcFRCs13w,
studied frame by frame on 2026-12-02), recoloured with the Aiorbust platform's tokens from
`web/src/app/globals.css`. The approved example is `preview/slide3.html`.

## Colour
- Ground: near-black `#070606` under a large warm glow rising from the bottom edge and both lower corners
  (flame `#f46614` to `#f89722`). The glow is the frame; the middle stays dark so cards read.
- Accent: the flame. `--flame #f67f1b`, gradient `#f46614` to `#f89722`, near-black `#151515` on orange.
- Text: white, and white at 60% for secondary lines. No grey palette.
- State colours keep the platform's meaning and only appear when the thing is true: green ready or
  finished, blue working, yellow "you must act", red failed. Never decoration.

## The building blocks
- **Glass card.** Dark see-through fill, 2px warm edge (`rgb(255 196 140 / .75)`), soft orange outer
  glow, 22px corners. The active or winning card gets a brighter edge and stronger glow. One per screen.
- **The wire.** Thin warm-white line with an orange glow and dots at every joint. It joins cards into
  steps, branches from a frame to stat rows, and carries through scene changes. This is the element that
  keeps the video from feeling like slides: something on screen always continues into the next scene.
- **Numbers.** Big bold white (01, 02, 99.2K), Inter 800, tracking -0.04em.
- **Stat row.** Icon, small uppercase label, bold value at the right, inside a slim glass row.
- **Media frame.** Screen recordings and images sit in a glowing frame with viewfinder corner marks.
  Full-screen app footage sits on a soft warm gradient backdrop with a shadow, and glowing callout
  chips are wired to the part of the UI being talked about.
- **Logo chips.** Tool or brand marks in glowing pills. Comparisons split by a thin vertical wire.
- **Subtitle.** One line, white, bottom centre, no box, soft dark shadow. 38px.

## Type
Inter for everything you read (titles 700 to 800, sentence case, tracking -0.035em); Geist Mono only for
clocks, prices and table values. Minimum 34px on screen.

## Motion
- Arrive with `expo.out`; camera and morphs `power3.inOut`; exits `power3.in` at half the length.
- **The camera always moves.** Slow push-in on a held card, zoom out to reveal the next group, pan along
  the wire to the next step. A static frame for more than about 2 seconds is a mistake.
- Text lands on the word that names it, and on a music beat when there is music (analyse BPM first).
- Micro-motion on the active element: the edge brightens, a number counts up, a dot travels the wire.
- Never: falling or scrambled letters, typing effects, bounces, crossfades between unrelated slides.

## Copy on screen
The platform rule applies: state what something costs and what to do, never how it works. No model
names for steps we run, no node names, no graph details. A provider is named only as the key the viewer
has to go and get.

## Code or video model: which makes which shot
| Shot | Made with |
|---|---|
| Any text, number, price, chart, table, UI, card, wire, subtitle | **Code** (this kit). Exact, sharp, free to edit, timed to the frame |
| Camera moves, transitions, the carry-through wire | **Code** |
| **Characters, illustration animation, flat illustration styles** | **Seedance 2.5 or MiniMax H3**. MiniMax H3 first for motion-heavy pieces; it was about a fifth of Seedance's credits for the same clip in the reference test |
| Realistic footage, 3D objects, organic texture (smoke, fire, light, paper) | **Seedance, MiniMax H3 or Wan 3** |
| Textured motion graphics (torn paper, collage, stop-motion) | **Images from an image model, animated by code.** Slow (hours per minute), so a storyboard is approved first |

Rules for every generated clip:
- **No words in the prompt for the model to draw.** Video models smear and warp lettering, worst in
  Korean. Any text goes on top in code.
- Generate plates: backgrounds, objects, characters, transitions. Leave room where the code layer will
  put titles and cards.
- Quote the credit cost and get a yes before generating, as with any paid render.
- Match the plate to this palette in the prompt: dark ground, warm orange light.
