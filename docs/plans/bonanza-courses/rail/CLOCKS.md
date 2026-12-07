# ROUNDHOUSE JUNCTION: the clocks (2026-12-04, the art step)

**INSTALLED (2026-12-04, the clock integration pass).** `tank0` - `tank3` are in `tools/bbcourse.py`
(`_clock_tank`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every pixel
and top compared), and `rail.bbc` names them (`sketch.py --bbc --force`). MEASURED on the course as written
(`BB_CACHE=0`): ONE part, 55,141 bytes in RAM with the song; the 8-byte form 59,599 + the song's 2,221 stored =
**61,820, 3,204 under 65,024** (the stock crystal's 61,620); 961 blocks, 179 masks, 1,793 records, LZ4 18,191
with the song (+339 on the crystal's); `--strict` clean; `--guide` with the route demo and the coast run passes
on both cards; visibility 0 hidden stretches on every run. The paragraphs below were written before the install.

*RAIL's four clocks, studied as the course guide's G23 asks and as KITE's, LODE's and KEEP's were
([../keep/CLOCKS.md](../keep/CLOCKS.md)), with [../clockkit.py](../clockkit.py) over
[clocks/frames.py](clocks/frames.py). The pick is a **WATER TOWER whose gauge glass drains down the
course**. It is drawn, priced and checked here, but `rail.bbc` still ships the tool's `crystal`: a
frame is code in `tools/bbcourse.py`, which an art step may not change. "Tool support" at the end is
the lead's recipe; [sketch.py](sketch.py) names the frames by itself once the tool has them. Looked
at in the tool's own picture on both cards, zoomed. Nobody has seen them on an emulator or a real
screen.*

    python3 docs/plans/bonanza-courses/rail/clocks/sheet.py --preview              # clocks/frames.png, no compile
    BB_CACHE=0 JOBS=2 python3 docs/plans/bonanza-courses/rail/clocks/sheet.py crystal tank sema
                                                    # compile each, clocks/<concept>.txt, the overview sheets

The scratch courses and their compiles go to `build/rail-clocks/` (not committed).

## The brief

The course guide's G23 (the owner's): a clock that belongs to the place and shows, by what it does,
where on the course the player is. RAIL.md section 9 named a station clock, a semaphore, a halt's
board or the lighthouse. The four clocks, in the course file's order, are:
- the STATION (9, 31), at the start;
- the SIGNAL BOX (29, 10), about 14 s in;
- the PIER (38, 29), exit 1;
- the SUMMIT halt (13, 6), exit 0.

The two finishes are the same distance on, so they share a state.

## The concepts

![every frame on a plain block, CGA over Hercules: tank, then sema](clocks/frames.png)

![the four clocks in the course's own picture, CGA: crystal, tank, sema](clocks/overview-cga.png)

![...and the Hercules](clocks/overview-herc.png)

### `tank`: a railway WATER TOWER (the pick)

A riveted tank on a brick pier, with a conical red roof and a ball finial. The digits are on a white
band round the tank. Above them is a GAUGE GLASS: cyan water under a white surface line, and the
empty glass dark. Off the tank's lit end hangs the water crane's leather hose. The engine has been
drinking: **the level falls down the course**.
- `tank0`, the station: FULL to the brim, with a drip under the hose.
- `tank1`, the signal box: three fifths.
- `tank2`, the pier, and `tank3`, the summit: a quarter.

The engine's water running out is the course's time running out, and a water tower is the one
building every steam railway has.

**Why it reads on both cards:** on the Hercules the empty glass is black, the water a grey checker
and its surface white, so the level is still a line that falls. Its white digits' band is much
clearer than the crystal's: on the Hercules the crystal's digits sit on a checker.

### `sema`: a SEMAPHORE SIGNAL

A lattice post with a ladder (both paint). The digits are on the lamp case's white face. A red arm
with a white band COMES OFF as the line clears:
- the station: ON, horizontal;
- the signal box: 22 degrees;
- the finishes: 45 degrees, line clear.

**Why it lost:**
- The arm is two or three pixels thick and reads as a scratch on both cards.
- The lamp case is a flat panel on a post, which the brief refuses.
- "The line clears" says GO, not "time is running out".

It is the cheaper frame, though (below).

## The bytes (MEASURED: each concept compiled on the course WITH its art, the play compile, no song; `BB_CACHE=0`)

| concept | blocks | masks (of 256) | records | part (RAM) | 8-byte identity form | ...with the song (+2,238) | LZ4 (no song) | longest wholly-hidden run behind each clock (bound 16 gu) |
|---|---|---|---|---|---|---|---|---|
| `crystal` (what the course ships) | 944 | 187 | 1,785 | 52,745 | 59,399 | **61,637** (3,387 under) | 16,714 | 0, 0, 0, 0 |
| **`tank` (the pick)** | 961 (+17) | **179 (-8)** | 1,793 (+8) | 52,901 | 59,599 (+200) | **61,837** (3,187 under) | 17,053 (+339) | 0, 0, 0, 0 |
| `sema` | 942 (0) | 178 (-9) | 1,777 (-8) | 52,519 | 59,159 (-208) | 61,397 | 16,787 (+105) | 0, 0, 0, 0 |

The `crystal` and `tank` rows are the art's final placement. The `sema` row is taken with the
nameboards' first placement, two blocks fewer, so read it against that study's crystal: 942 blocks,
59,367, LZ4 16,682.

`clocks/crystal.txt`, `tank.txt` and `sema.txt` are the study's own compiles, all at the first
placement: crystal 942 blocks and 59,367, tank 959 and 59,567. The `tank` row above was taken again at
the final placement, in-process.

The song's 2,238 is a measured difference: the refine's 61,077 with the song, against 58,839 for the
same file without it. With the song, the course's LZ4 goes to about **18,190 with the tank** (17,851 measured by `--sizes` with the crystal, plus 339): the
song adds 1,103 in the course's own LZ4, measured as 17,817 with the song against 16,682 without at the first placement.
That is under the 18,400 this step was given, and 635 under the 90 s class's 18,825.

The tank costs 200 bytes of the binding form and 339 of LZ4. It saves 8 masks: its tank is one
solid form, where the crystal's ball is round.

## Rules each one keeps (MEASURED with `tank`: `guide_run_checks` and `visibility` on the route demo and the coast run)

- **G9, G10, G12**: no clock moved and no `digits` offset is used, so the digits' blocks are the
  crystal's.
  - G9: the start sees clock 0.
  - G10: 4 clocks, no two in one window.
  - G12 (the longest stretch with no clock in view): CGA 11.3 s and 14.7 s, Hercules 10.5 s and
    13.9 s. These are the same numbers as with the crystal.
- **G11**: no run touches a clock.
- **Visibility**: on both RECORDED runs, 0 of 6 marks below and 0 hidden stretches over 0.5 s. The
  longest wholly-hidden run behind each clock is 0, 0, 0, 0.
- **Thin parts are paint**: the pier's courses, the stays, the hose and its drip. The tank, the roof
  and the brick pier are geometry.
- **Something says where the player is**: the water level.

## Tool support (what installing the tank takes: the lead's serial pass)

`tank` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy `TANK_LEVEL` and `_tank` from [clocks/frames.py](clocks/frames.py) beside `_clock_cart`.
   - Rename them `_TANK_LEVEL` and `_clock_tank(p, x0, y0, tops, pos)`.
   - Drop the first parameter `B` and every `B.` prefix (`B._ClockArt`, `B._clock_top_shadow`,
     `B._lit3`, `B.BLK` .. `B.WHT` are the module's own names).
   - Drop its line `BLK, CYN, MAG, WHT = ...`.
   - (`_sema` and `SEMA_DEG` are the study's other concept and are NOT lifted.)
2. Register the four frames after it, as `hour` is:

       for _k in range(4):
           _CLOCK_DRAW["tank%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_tank(p, x0, y0, tops, q))(_k)

3. Add `"tank0", "tank1", "tank2", "tank3"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `cart`:
   - **What it is**: ROUNDHOUSE JUNCTION's WATER TOWER, in palette 2's inks by index under
     `ground 1` (the tool's black is that course's dark blue on the CGA, its cyan cyan, its magenta
     red, its white white). A riveted tank on a brick pier, with a conical roof and a ball finial.
     The digits are on a white band. A gauge glass above them shows the water level, falling down
     the course: `tank0` full, `tank1` three fifths, `tank2` and `tank3` a quarter. The water
     crane's hose and the pier's stays are paint. No `digits` offset.
   - **MEASURED on RAIL against the default frame** (its art, no song):
     - blocks 944 -> 961;
     - masks 187 -> 179;
     - records +8;
     - RAM +156;
     - the 8-byte form +200;
     - LZ4 +339;
     - the hidden runs 0, 0, 0, 0 -> 0, 0, 0, 0.
5. Re-emit the course: `python3 docs/plans/bonanza-courses/rail/sketch.py --bbc --force`.
   - It names the four frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--tank`
     forces them before that).
   - The clock lines become `clock 9 31 frame tank0` .. `clock 13 6 frame tank3`, and their comments
     give the level. Nothing else in the file moves.
6. Check, with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part, with the 8-byte form with the song about 61,837;
   - `--guide` with the route demo and `rail/measure.py --coast DIR`'s log;
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every
     shipped frame);
   - `--only clockvis,clockrule` with RAIL.
