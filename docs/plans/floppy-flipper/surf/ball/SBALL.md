# EIGHT WAYS: the ball

The page's beach ball, on the three cards: `python3 sball.py` writes everything here (half a minute, the same bytes each run), `--check` only checks. The engine's file is
**`out/ew-ball-beach.json`**, with the keys of ESCAPEMENT's, so a table's tool needs only its name.

![sixteen places](out/places.png)

| to look at | |
|---|---|
| `out/roll-vga.gif`, `roll-cards.gif` | rolling: large at four speeds, and once over the table, down through the sky, along the surface and under it |
| `out/strip.png` | fourteen images running at each speed, the blur, struck; then the CGA and the Hercules |
| `out/places.png`, `middle.png` | where `../cards/` found a ball hardest to find, large, and at a small size on the three plates |
| `out/frames.png` | every picture there is |

**How it is made**
- **VGA**: six panels, white, red, white, blue, white, yellow, and a white cap at each end, in the sixteen colours `out/eightways.json` keeps for it (64 to 79), four shades each. The rim
  is the blue's shadow, a navy, INSIDE the engine's 16 x 13; the page draws one a pixel outside it, so this ball is a pixel smaller within its line.
- **CGA**: the rule of `../cards/CARDS.md`, a white line, a navy one inside it, and the same six panels: white, red, white, navy, white, **cyan**. White is always half of it. Navy in cyan's place was
  tried: bolder on him, darker in the sea, and it reads less as a beach ball. Four panels were tried and are out: a quarter of the time the face was one colour, red on red.
- **Hercules**: the same two lines, white panels, black for the red and the blue, and one dot in four for the yellow. Half tones for a panel sink into his skin.
- **Struck**, it goes 0.42 of the way to white and back in a third of a second, by palette alone (`glow`, as ESCAPEMENT's).

**The engine keeps where the ball's axis points and not how the ball is turned about it.** A moon does not mind; panels do. How they lie round each of the 128 poles was chosen here: the first one
always toward the right-hand edge. A ball that rolls up or down then turns as a real one does, and over 15,500 images of the model's own play the panels are out by 10 degrees in the median and
by over 30 in 17% of them, against 32% for the way the other balls' marks are laid; the best there can be, found by an eigenvector, is no better.

| | in memory | packed, `tools/ffpack.py` |
|---|---|---|
| VGA | 28,650 | 4,982 |
| CGA | 10,570 | 2,294 |
| Hercules | 17,098 | 4,075 |

(What every ball costs in memory. ESCAPEMENT's is about 10.4, 5.2 and 7.0KB by zlib.)

**Measured**: of its pixels, plainly unlike what is under them in all but a twentieth of its pictures, at the worst of the sixteen places: VGA 0.65, CGA 0.43, Hercules 0.41. By plain difference of colour on
the CGA 0.50; the stand-in of `../cards/` had 0.53.

**What is weak**
- **Which way it rolls is told less surely than by the other tables' balls**: by brightness 0.48 of images at 4 pixels and 0.28 at 12 (Earthshine 0.76, 0.47); in the blue, where white and yellow part, 0.58 and 0.31. The measure
  sees no hue, and the hue is the most of it.
- A ball rolling straight across is wrong by half a turn as its pole passes the left or right edge.
- White on the white cloud, on the CGA and Hercules, is found by its dark line and one panel.
- Judged from stills. Nothing was run in the engine.
