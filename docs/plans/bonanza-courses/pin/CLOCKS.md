# PINBALL PALACE: the clocks (2026-12-04; the study's pick is NOT in the tool yet)

**INSTALLED (2026-12-04, the clock integration pass).** `reel0` - `reel2` are in `tools/bbcourse.py`
(`_clock_reel`; SPEC.md 141.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every pixel
and top compared), and `pin.bbc` names them with `ink white` (`sketch.py --bbc --force`). MEASURED on the course
as written (`BB_CACHE=0`): ONE part, 54,354 bytes in RAM with the song; the 8-byte form 59,610 + the song's 1,994
stored = **61,604, 3,420 under 65,024** (the stock crystal's 61,964); 782 blocks, **213** masks (226 with the
crystal), 1,942 records, LZ4 18,758 with the song (17,735 without; the crystal's 17,738); `--strict` clean;
`--guide` with the route demo and the BONUS run passes on both cards; visibility 0 hidden stretches on every
run. The paragraphs below were written before the install.

*What [PIN.md](../PIN.md) section 9 asked for (item 7: "a score-reel digit art, white on black, for the three
clocks"), studied the way KEEP's, KITE's and LODE's clocks were ([../clockkit.py](../clockkit.py) over
[clocks/frames.py](clocks/frames.py); the brief is the course guide's G23). Every picture here is the tool's own
picture of the course, drawn on the host; nothing was seen on an emulator or a screen.*

    python3 docs/plans/bonanza-courses/pin/clocks/sheet.py --preview     # clocks/frames.png, no compile
    python3 docs/plans/bonanza-courses/pin/clocks/sheet.py reel pop      # compile each concept, clocks/<c>.txt
    python3 docs/plans/bonanza-courses/pin/clocks/sheet.py --overview    # clocks/overview-cga.png, -herc.png

The three clocks, in the course file's order: the START (43, 29) on the cabinet's plinth beside the plunger's
foot, the RAMP (24, 32) beside the ramp's foot, and the GALLERY (18, 10) beside the jackpot's cup.

![every frame on a plain block, CGA over Hercules](clocks/frames.png)

## The concepts

A clock should show time running out by what it DOES (KITE's windsock fills, LODE's cart fills, KEEP's
hourglass runs out). On a pinball table what runs out is the BALLS.

### A. `reel`: a score-reel backbox (THE PICK)

`reel0`, `reel1`, `reel2`: a little backbox on a leg, a magenta cabinet with a white (chrome) bezel round a
BLACK reel window, the digits WHITE on it (`ink white`, SPEC.md 141.18.5.6) - the score reels of an
electro-mechanical table, which is what the brief asked for. Over the window are the three BALL-IN-PLAY lamps:
**three lit at the start, two at the ramp, one at the gallery** - last ball - and the gallery's adds a lit bar
under the window. The leg and its foot plate are paint (`"shadow"`), so a ball behind them costs no mask.

On the Hercules the window is black and the digits white, the lit lamps white on the cabinet's grey checker,
the dark ones black: the count reads on both cards.

### B. `pop`: a pop bumper

`pop0` - `pop2`: a pop bumper standing on its tile, its white cap carrying the digits (black), a magenta skirt
with a ring of six lamps that go out two at a time down the course. It reads as a bumper, but the table has
five real bumpers already, and a clock that looks like one says "hit me" where it should say "time". It is
kept as the study's other answer.

## The bytes (MEASURED: `clocks/sheet.py reel pop`, each concept compiled on the course with its art, play compile, no song, `BB_CACHE=0`; taken at `width 88` before the width went back to 96, so the DIFFERENCES are the figures to read)

| concept | picture blocks | masks (of 256) | records | part in RAM | LZ4 | against `crystal` |
|---|---|---|---|---|---|---|
| `crystal` (the course as named today; `art.py --check`) | 792 | 226 | 1,948 | 51,462 | 17,760 | - |
| **`reel`** (the pick) | **785 (-7)** | **213 (-13)** | **1,942 (-6)** | **51,096 (-366)** | **17,748 (-12)** | -366 RAM, -12 LZ4, -13 masks |
| `pop` | 778 (-14) | 211 (-15) | 1,935 (-13) | 50,920 (-542) | 17,574 (-186) | -542 RAM, -186 LZ4, -15 masks |

Both concepts are CHEAPER than the stock crystal on every count: the crystal's round ball is geometry over two
block rows, where the backbox's leg and the bumper's stem are paint. The longest wholly-hidden run behind each
clock is 0, 0, 0 gu in both (bound 16). `pop` is the cheaper by 174 LZ4; `reel` is the one the brief asked for
and the one that says TIME rather than "hit me", so it stays the pick, and `pop` is the owner's fallback if the
bytes matter more than the read.

![each concept at each clock, the course's real picture, CGA](clocks/overview-cga.png)

![...and the Hercules](clocks/overview-herc.png)

**What was not run with the pick installed**: `--guide` and the visibility audit. A frame moves no digit (no
`digits` clause), so G9, G10 and G12 see the same digits' blocks as with `crystal`; that is reasoning, not a
run.

## Tool support (what installs the pick)

Nothing in the course changes but the `frame` clauses, and `sketch.py` writes those by itself once the tool
has the names (`_frames()` in sketch.py, as regat's does). In `tools/bbcourse.py`: copy `_reel` from
`clocks/frames.py` beside the other course frames (about 45 lines; it takes the module where the scratch takes
`B`), add `reel0`, `reel1`, `reel2` to `CLOCK_STYLES` and `_CLOCK_DRAW`, and a paragraph to SPEC.md
141.18.5.2. The clock lines then read `clock X Y frame reelN ink white`. The guest is not touched: a frame is
picture.
