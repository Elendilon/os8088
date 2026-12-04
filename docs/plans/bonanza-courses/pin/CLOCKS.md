# PINBALL PALACE: the clocks (2026-12-04; the study's pick is NOT in the tool yet)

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

## The bytes

PENDING (filled in from clocks/<concept>.txt)

## Tool support (what installs the pick)

Nothing in the course changes but the `frame` clauses, and `sketch.py` writes those by itself once the tool
has the names (`_frames()` in sketch.py, as regat's does). In `tools/bbcourse.py`: copy `_reel` from
`clocks/frames.py` beside the other course frames (about 45 lines; it takes the module where the scratch takes
`B`), add `reel0`, `reel1`, `reel2` to `CLOCK_STYLES` and `_CLOCK_DRAW`, and a paragraph to SPEC.md
141.18.5.2. The clock lines then read `clock X Y frame reelN ink white`. The guest is not touched: a frame is
picture.
