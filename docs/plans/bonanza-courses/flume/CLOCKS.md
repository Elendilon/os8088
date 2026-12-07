# THUNDER FLUME: the clocks

**INSTALLED (2026-12-04, the clock integration pass, second round).** `sawlog0` - `sawlog2` are in
`tools/bbcourse.py` (`_clock_sawlog`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py)
draws (every pixel and top compared, 2 and 3 digits at three heights), and `flume.bbc` names them (`sketch.py
--bbc --force`; only the three `clock` lines moved). MEASURED on the course as written (`BB_CACHE=0`): ONE part,
51,059 bytes in RAM with the song; the 8-byte form 53,447 + the song's 1,483 stored = **54,930, 10,094 under
65,024** (the stock crystal's 54,722); 800 blocks, 186 masks, 1,080 records; LZ4 16,457 with the song (+447 on the
crystal's); `--strict` clean; `--guide` with the regenerated route demo passes on both cards; visibility 0 hidden
stretches over 0.5 s on the route and the route demo. The paragraphs below were written before the install.

*The art step, 2026-12-04. The method is [../clockkit.py](../clockkit.py)'s and the brief is the course guide's
G23: a clock that belongs to the place and shows time running out by what it does. The concepts are drawn,
priced and checked in [clocks/frames.py](clocks/frames.py). [clocks/sheet.py](clocks/sheet.py) compiles the
course with each concept on its three clocks and crops them out of the course's real picture. Nothing here was
seen on a screen or an emulator: the pictures are the tool's own picture, read back.*

**The pick: `sawlog`, a LOG ON A SAWBUCK with a two-man crosscut saw sinking through it.** The digits are on the
log's sawn end grain. The course does not name it yet. A clock frame is code in `tools/bbcourse.py`, which a
course agent may not change, so `flume.bbc` ships the stock `crystal` until the lead's serial pass adds
`sawlog0`..`sawlog2`. After that, `flume/sketch.py` names them by itself (its `_frames()`, as manor's does). The
last section says exactly what that takes.

## The three clocks and where the route meets them

| clock (file order) | cell | where | the route meets it | frame |
|---|---|---|---|---|
| 0 | (12, 8) | a floated tile of its own off the tower's top, beside the first drop | at the start (0 s) | `sawlog0`: the saw just BITING, a pinch of sawdust |
| 1 | (4, 26) | the ledge in the crags over the whirlpool's terrace | about 25 s | `sawlog1`: HALF through, a heap of sawdust |
| 2 | (25, 36) | the dock's corner, by the cup | at the finish (34 s) | `sawlog2`: all but THROUGH, the blade down in the log, a pile |

The file's order is the route's, so each concept's frames read 0, 1, 2 down the file.

## The concepts

![every frame on a plain block, CGA over Hercules: sawlog, gauge; columns in the file's order](clocks/frames.png)

- **`sawlog`** (the pick): a log lying back up the screen on a sawbuck (an X of poles at each end), its END GRAIN
  facing the player. The digits sit on plain fresh wood in the middle, with two growth rings and the bark's rim
  round them. A crosscut saw stands in a cut half way along the log, a handle up at each end of the blade. It
  SINKS as the time goes: the teeth just biting at the tower, the blade half buried at the terrace, all but
  through at the dock. The kerf darkens down the log's far side as deep as the saw, and the sawdust on the tile
  grows from a pinch to a pile. It is sawmill country, and something visibly being FINISHED.
- **`gauge`**: a SLUICE GAUGE, a timber board on a post marked in feet, standing in a pool, the digits on the
  board. The water DRAINS: the board is wet up to the digits at the tower, half way at the terrace, and dry over
  a puddle at the dock.

![each concept in place on the course, CGA: a row a clock (tower, terrace, dock), a column a concept](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

## What each costs (MEASURED: `BB_CACHE=0 JOBS=2 clocks/sheet.py`, the course before the art, the song in)

| concept | blocks | masks | records | RAM part (no song) | the form that binds (8-byte form + song) | LZ4 (no song) | the longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 680 | 191 | 1,084 | 47,753 | 53,122 | 13,567 | 0, 0, 8 |
| **sawlog** | 702 (+22) | 186 (-5) | 1,080 (-4) | 47,999 (+246) | 53,362 (+240) | 14,059 (**+492**) | 0, 0, 7 |
| gauge | 670 (-10) | 190 (-1) | 1,094 (+10) | 47,615 (-138) | 53,026 (-96) | 13,584 (+17) | 0, 0, 12 |

(Each row's own `.txt` beside the frames is the kit's print of it.)

**The sawlog's first draw failed the tool's clock-visibility rule** (SPEC.md 142.18.5.4). With the log's length
and the blade keyed as geometry, a ball rolled behind the dock's clock (the cup is straight behind it) was wholly
hidden for **17 ground units**, past the bound of 16. A shorter log was still 17. The fix the guide's note gives
for thin parts works here too: the log's LENGTH behind its end grain, the blade and the kerf are PAINT
(`put(..., "shadow")`). Only the end-grain disc, the part round the digits, is the clock's geometry. Now it hides
the ball LESS than the crystal (7 against 8) and takes 5 masks FEWER. The price is that a ball passing behind
the log's length is drawn over the bark.

## Why the log

- **It is the place.** Timber is what the whole ride is built of. The brief asked for sawmill country, and the
  sawmill itself was cut for the part's size (FLUME.md 11), so the clocks bring it back.
- **It reads at a glance, on both cards.** On the Hercules the end grain is white with black digits and grey
  rings, and the saw's handles stand clear against the black. On the CGA the end is brown, the bark red with the
  canyon's blue in its furrows.
- **What changes says where you are** (the owner's G23 note): the deeper the saw and the bigger the sawdust heap,
  the nearer the dock. The changes are coarse (7 px of blade, a heap from 5 px to 15 across), so they read at
  play size.
- **The gauge is the runner-up, but it is a flat square**, which the owner has said he does not like (G23: "No
  flat squares"). Its draining water also reads less well than the saw: the stain moves 5 px a step on a board.
  It is cheaper, though (+17 LZ4 against +492). `CLOCK_FRAMES` in `sketch.py` takes `gauge0`..`gauge2` the same
  way if the owner prefers it.
- **The cost.** +492 LZ4 is the most of the three. It is paid out of the room the brief gave the art (about 2,000
  LZ4) and is counted in ART.md's totals.

## Tool support (what installing the log takes: the lead's serial pass)

`sawlog` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the constants `SAWLOG_CUT`, `SAWLOG_DUST`, `SAWLOG_RX`, `SAWLOG_RY`, `SAWLOG_DX`, `SAWLOG_DY` and
     `SAWLOG_AT`, renamed `_SAWLOG_*` for the flat namespace;
   - the function `_sawlog`, renamed `_clock_sawlog(p, x0, y0, tops, pos)`.

   Then drop its first parameter `B` and every `B.` prefix (`B._ClockArt`, `B._ellipse` and `B.BLK` .. `B.WHT`
   are the module's own names), and its line `BLK, CYN, MAG, WHT = ...`. `_gauge` is the study's other concept
   and is NOT lifted.
2. Register the three frames after it, as `hour` is:

       for _k in range(3):
           _CLOCK_DRAW["sawlog%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_sawlog(p, x0, y0, tops, q))(_k)

3. Add `"sawlog0", "sawlog1", "sawlog2"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `chest`, saying:
   - **What it is**: THUNDER FLUME's LOG ON A SAWBUCK, in palette 0's inks by index (the course is
     `palette 0 dim ground 1`): a log lying back up the screen on two X sawbucks, the digits on its sawn end grain
     inside two growth rings and the bark's rim, and a two-man crosscut saw standing in a cut half way along it.
   - **How it changes down the course**: the saw sinks. `sawlog0`'s teeth are 2 px into the log, `sawlog1`'s 9
     and `sawlog2`'s 16, the kerf darkening down the log's far side as deep, and the sawdust under the cut grows
     (half widths 2.5, 5 and 7.5 px). Only the end-grain disc is geometry; the log's length, the blade, the
     handles, the kerf, the sawbucks and the sawdust are paint. There is no `digits` offset.
   - **What it costs**, MEASURED on FLUME against the default frame (before its art, the song in): blocks
     680 -> 702, masks 191 -> 186, records 1,084 -> 1,080, RAM +246, the binding form +240, LZ4 +492. The hidden
     runs behind the clocks go from 0, 0, 8 to 0, 0, 7.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/flume/sketch.py --bbc --force`.
   - It names the three frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--sawlog` forces them
     before that).
   - The clock lines become `clock 12 8 frame sawlog0`, `clock 4 26 frame sawlog1` and
     `clock 25 36 frame sawlog2`. Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part;
   - `flume/art.py --check --log` with the route demo (the guide's run checks and the visibility on the recorded
     run);
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with FLUME.
