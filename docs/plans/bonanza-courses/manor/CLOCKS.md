# HOLLOW MANOR: the clocks

**INSTALLED (2026-12-04, the clock integration pass).** `tallow0` - `tallow2` are in `tools/bbcourse.py`
(`_clock_tallow`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every
pixel and top compared), and `manor.bbc` names them (`sketch.py --bbc --force`). MEASURED on the course as
written (`BB_CACHE=0`): ONE part, 47,965 bytes in RAM with the song; the 8-byte form 49,937 + the song's 1,661
stored = **51,598, 13,426 under 65,024** (the stock crystal's 51,638); 862 blocks, 135 masks, 997 records, LZ4
16,856 with the song (+110 on the crystal's); `--strict` clean; `--guide` with the route demo and the crypt's
run passes on both cards; visibility 0 hidden stretches on every run. The paragraphs below were written before
the install.

*The art step, 2026-12-04. The method is [../clockkit.py](../clockkit.py)'s and the brief the course guide's G23:
a clock that belongs to the place and shows time running out by what it does. The concepts are drawn, priced
and checked in [clocks/frames.py](clocks/frames.py); [clocks/sheet.py](clocks/sheet.py) compiles the course with
each concept on its three clocks and crops them out of the course's real picture. Nothing here was seen on a
screen or an emulator: the pictures are the tool's own picture, read back.*

**The pick: `tallow`, a TALLOW CANDLE in an iron chamberstick that burns down the house.** The course does not
name it yet: a clock frame is code in `tools/bbcourse.py`, which a course agent may not change, so `manor.bbc`
ships the stock `crystal` until the lead's serial pass adds `tallow0`..`tallow2`, and `manor/sketch.py` then
names them by itself (its `_frames()`, as candy's and bay's do). The last section says exactly what that takes.

## The three clocks and where the route meets them

| clock (file order) | cell | where | the route meets it | frame |
|---|---|---|---|---|
| 0 | (28, 27) | a tile of its own off the graveyard's lower row | at the start (0 s) | `tallow0`: a TALL candle |
| 1 | (9, 33) | a tile of its own in front of the study's bookcase | third, about 28 s | `tallow2`: a guttering STUB |
| 2 | (13, 14) | the gallery's head, behind the stair's head | second, about 20 s | `tallow1`: burnt HALF down |

The file's order is not the route's, so each concept's frames read 0, 2, 1 down the file. The crypt's run meets
clock 0 and clock 2 (the stair's head before the hatch).

## The concepts

![every frame on a plain block, CGA over Hercules: tallow, ghost, case; columns in the file's order](clocks/frames.png)

- **`tallow`** (the pick): a pillar of grey wax as wide as the digits' window, the digits on the wax itself; a
  cyan pool of melt on its top, drips down from the rim, the flame on a black wick. It BURNS DOWN: 13 px of wax
  over the digits at the graveyard, 7 at the stair's head, 2 in the study, where the flame gutters and leans
  and a wisp of smoke curls off it. Its iron DISH, the ring handle and the wax spilt on the dish (none, one
  puddle, two) are paint on the tile.
- **`ghost`**: a sheet ghost floating off its tile, holding the time up on its front, arms either side. It
  FADES: solid moonlight grey at the graveyard, thinning at the stair's head, the night showing through it in
  the study (cyan and black). The window it holds stays plain grey, so the digits never fade.
- **`case`**: a small LONG-CASE clock, the digits its dial, a pediment and a finial; its WEIGHTS DROP down the
  trunk's window as it runs down (high, half way, on the bottom), the pendulum's bob under them.

![each concept in place on the course, CGA: a row a clock (graveyard, study, stair's head), a column a concept](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

## What each costs (MEASURED: `BB_CACHE=0 JOBS=2 clocks/sheet.py`, the course before the art, the song in)

| concept | blocks | masks | records | RAM part (no song) | the form that binds (8-byte form + song) | LZ4 (no song) | the longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 764 | 132 | 980 | 44,597 | 49,854 | 14,214 | 8, 2, 0 |
| **tallow** | 753 (-11) | 135 (+3) | 988 (+8) | 44,503 (-94) | 49,782 (-72) | 14,301 (**+87**) | 6, 0, 0 |
| ghost | 760 (-4) | 128 (-4) | 987 (+7) | 44,469 (-128) | 49,742 (-112) | 14,385 (+171) | 10, 1, 0 |
| case | 754 (-10) | 128 (-4) | 978 (-2) | 44,357 (-240) | 49,614 (-240) | 14,283 (+69) | 7, 1, 0 |

(Each row's own `.txt` beside the frames is the kit's print of it.)

## Why the candle

- **It reads at a glance, on both cards.** A candle burning down is time running out in any language, and the
  three heights are plain at the size the tool draws a clock. The ghost's fade is charming and reads well on
  the Hercules, but on the CGA its last two states are two cyan textures that a player has to compare; the
  long-case clock's weights move 4 px a step inside a window 9 px tall, which nobody will see in play.
- **It is the house's own light.** The hall already has candlesticks (the bumpers); the clocks carry the same
  flame up the house, and the last one gutters in the study just before the ghost's part of the course.
- **It is cheap and hides less.** +87 LZ4 and +3 masks against the crystal, and it hides the ball for less than
  the crystal does (the longest run behind a clock 6, 0, 0 against 8, 2, 0): the candle is solid to the floor,
  but it is narrower than the crystal's ball where the ball passes behind it.
- **The runner-up is the ghost**, if the owner wants the house's haunting on the clocks rather than its light:
  `CLOCK_FRAMES` in `sketch.py` and the steps below take `ghost0`..`ghost2` the same way.

## Tool support (what installing the candle takes: the lead's serial pass)

`tallow` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the constants `TALLOW_TOP`, `TALLOW_POOL`, `_FLAME` and `_DRIPS`, renamed `_TALLOW_TOP`, `_TALLOW_POOL`,
     `_TALLOW_FLAME` and `_TALLOW_DRIPS` for the flat namespace;
   - the function `_tallow`, renamed `_clock_tallow(p, x0, y0, tops, pos)`.

   Then drop `_clock_tallow`'s first parameter `B` and every `B.` prefix (`B._ClockArt`, `B._ellipse` and
   `B.BLK` .. `B.WHT` are the module's own names), and its line `BLK, CYN, MAG, WHT = ...`. `_ghost` and `_case`
   are the study's other concepts and are NOT lifted.
2. Register the three frames after it, as `hour` is:

       for _k in range(3):
           _CLOCK_DRAW["tallow%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_tallow(p, x0, y0, tops, q))(_k)

3. Add `"tallow0", "tallow1", "tallow2"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `chest`, saying:
   - **What it is**: HOLLOW MANOR's TALLOW CANDLE, in palette 1's inks by index (the course is `palette 1 dim`):
     a pillar of grey wax in an iron chamberstick, the digits on the wax, a cyan pool of melt on its top, drips
     down from its rim, a flame on a black wick.
   - **How it changes down the course**: it burns down. `tallow0` stands 13 px of wax over the digits' window,
     `tallow1` 7 px and `tallow2` 2 px, its flame guttering, a wisp of smoke over it and more wax spilt on the
     dish. The dish, its ring handle, the spilt wax and the smoke are paint. There is no `digits` offset.
   - **What it costs**, MEASURED on MANOR against the default frame (before its art, the song in): blocks 764
     -> 753, masks 132 -> 135, records 980 -> 988, RAM -94, the binding form -72, LZ4 +87. The hidden runs
     behind the clocks go from 8, 2, 0 to 6, 0, 0.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/manor/sketch.py --bbc --force`.
   - It names the three frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--tallow` forces them
     before that).
   - The clock lines become `clock 28 27 frame tallow0`, `clock 9 33 frame tallow2` and
     `clock 13 14 frame tallow1`. Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part;
   - `--guide` with the route demo and the log from `measure.py --crypt DIR`, and `measure.py --only audit`
     with both logs (the visibility on the recorded runs);
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with MANOR.
