# THE SUNKEN TEMPLE: the clocks

**INSTALLED (2026-12-04, the clock integration pass, second round).** `flood0` - `flood2` are in
`tools/bbcourse.py` (`_clock_flood`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py)
draws (every pixel and top compared, 2 and 3 digits at three heights), and `templ.bbc` names them (`sketch.py
--bbc --force`; only the three `clock` lines moved). MEASURED on the course as written (`BB_CACHE=0`): ONE part,
46,359 bytes in RAM with the song; the 8-byte form 50,867 + the song's 1,567 stored = **52,434, 12,590 under
65,024** (the stock crystal's 52,322); 803 blocks, 167 masks, 1,623 records; LZ4 15,901 with the song (+220 on the
crystal's); `--strict` clean; `--guide` with the regenerated route demo passes on both cards; visibility 0 hidden
stretches over 0.5 s on the route and the route demo. The paragraphs below were written before the install.

*The art step, 2026-12-04. The method is [../clockkit.py](../clockkit.py)'s and the brief the course guide's G23:
a clock that belongs to the place and shows time running out by what it does. The concepts are drawn, priced
and checked in [clocks/frames.py](clocks/frames.py); [clocks/sheet.py](clocks/sheet.py) compiles the course with
each concept on its three clocks and crops them out of the course's real picture. Nothing here was seen on a
screen or an emulator: the pictures are the tool's own picture, read back.*

**The pick: `flood`, a STELE standing in WATER THAT RISES - the temple sinking as the time goes.** The course does
not name it yet: a clock frame is code in `tools/bbcourse.py`, which a course agent may not change, so `templ.bbc`
ships the stock `crystal` until the lead's serial pass adds `flood0`..`flood2`, and `templ/sketch.py` then names
them by itself (its `_frames()`, as manor's and bay's do). The last section says exactly what that takes.

## The three clocks and where the route meets them

| clock (file order) | cell | where | the route meets it | frame |
|---|---|---|---|---|
| 0 | (28, 12) | the temple's top tier, a tile of its own by the colonnade | at the start (0 s) | `flood0`: the water a ring round the stele's foot |
| 1 | (28, 32) | the undercroft, a tile of its own between the glass's kerb and the plate | in the dive and on the causeway (about 13 - 20 s) | `flood1`: half way up its shaft |
| 2 | (8, 13) | the altar's west corner | the finish (about 38 s) | `flood2`: at the digits' sill, the foot lost under the flood |

The file's order is the route's, so each concept's frames read 0, 1, 2. The course has one exit and no branch.

## The concepts

![every frame on a plain block, CGA over Hercules: flood, sun, jar; columns in the file's order](clocks/frames.png)

- **`flood`** (the pick): a round-topped sandstone STELE as wide as the digits' window and a margin, the digits cut in
  its white face, a cut line under them; round its foot a pool of water whose surface RISES - 3 px over the tile at
  the temple, 13 in the undercroft, 22 at the altar, where it laps at the digits' sill. The water is cyan with a
  white far rim and white swell lines across it (on the Hercules, where cyan and the stone's red are one grey
  checker, the white lines are what say "water"); the stele's edges and its red show through it. The ripples on the
  surface are paint.
- **`sun`**: the SUN DISC (the finale's turntable is the sun disc) on a staff, the digits on its white face; it is
  ECLIPSED as the time goes: twelve rays at the temple, half the rays and a shadow over its right half in the
  undercroft, a dark disc with only a broken white corona at the altar. It reads on both cards (on the Hercules
  best of the three: a white sun going black), but it says "the day ends" rather than anything this course is
  about.
- **`jar`**: a CLEPSYDRA, the Egyptian water clock - a tall stone jar on a foot, the digits on its band, a stream
  from a spout at its foot; the water's line, seen through a slot down its front, FALLS. The most literal clock and
  the cheapest, but the change is a 3 px slot, which a player will not see at speed.

![each concept in place on the course, CGA: a row a clock (temple, undercroft, altar), a column a concept](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

## What each costs (MEASURED: `BB_CACHE=0 JOBS=2 clocks/sheet.py`, the course before the art, the song in)

| concept | blocks | masks | records | RAM part (no song) | the form that binds (8-byte form + song) | LZ4 (no song) | the longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 688 | 158 | 1,620 | 42,767 | 50,434 | 12,880 | 0, 0, 0 |
| **flood** | 685 (-3) | 167 (**+9**) | 1,623 (+3) | 42,889 (+122) | 50,546 (+112) | 13,099 (**+219**) | 1, 0, 0 |
| sun | 690 (+2) | 160 (+2) | 1,614 (-6) | 42,815 (+48) | 50,458 (+24) | 13,093 (+213) | 0, 0, 0 |
| jar | 684 (-4) | 161 (+3) | 1,620 (0) | 42,757 (-10) | 50,418 (-16) | 13,065 (+185) | 0, 0, 0 |

(Each row's own `.txt` beside the frames is the kit's print of it.)

## Why the flood

- **It is the course.** The Sunken Temple is one pool crossed twice; its clocks are the same water climbing the
  temple's stones. A player who has just sunk through the pool as steel sees, in the undercroft, the water half
  way up the stele; at the altar it is at the digits. Time running out reads as the temple going under.
- **It reads at a glance on both cards.** Three water heights - a ring, half way, to the face - are 10 px apart at
  the size the tool draws a clock. On the Hercules the white swell lines carry the water where cyan cannot.
- **It costs what the others cost.** +219 LZ4 against the sun's +213 and the jar's +185; +112 bytes of the
  binding form; +9 masks (167 of 256: the water is a wide solid body). It hides the ball one step longer than the
  crystal at the temple (1 of the 16 allowed) and no longer elsewhere.
- **The runner-up is the sun**, if the owner prefers the finale's motif on the clocks: `CLOCK_FRAMES` in
  `sketch.py` and the steps below take `sun0`..`sun2` the same way.

## Tool support (what installing the flood takes: the lead's serial pass)

`flood` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the constant `FLOOD_UP`, renamed `_FLOOD_UP` for the flat namespace;
   - the function `_flood`, renamed `_clock_flood(p, x0, y0, tops, pos)`.

   Then drop `_clock_flood`'s first parameter `B` and every `B.` prefix (`B._ClockArt`, `B._ellipse` and `B.BLK` ..
   `B.WHT` are the module's own names), and its line `BLK, CYN, MAG, WHT = ...`. `_sun` and `_jar` are the study's
   other concepts and are NOT lifted.
2. Register the three frames after it, as `hour` is:

       for _k in range(3):
           _CLOCK_DRAW["flood%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_flood(p, x0, y0, tops, q))(_k)

3. Add `"flood0", "flood1", "flood2"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `chest`, saying:
   - **What it is**: THE SUNKEN TEMPLE's STELE IN RISING WATER, in palette 2's inks by index (the course is
     `palette 2 ground 1`): a round-topped stele of the course's red stone, lit white on its left, the digits on
     its white face with a cut line under them, standing in a pool of cyan water with a white far rim and white
     swell lines.
   - **How it changes down the course**: the water rises. `flood0` has its surface 3 px over the tile's floor
     line, `flood1` 13 px and `flood2` 22 px, at the digits' sill. The ripples on the surface are paint. There is
     no `digits` offset.
   - **What it costs**, MEASURED on TEMPL against the default frame (before its art, the song in): blocks 688 ->
     685, masks 158 -> 167, records 1,620 -> 1,623, RAM +122, the binding form +112, LZ4 +219. The hidden runs
     behind the clocks go from 0, 0, 0 to 1, 0, 0.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/templ/sketch.py --bbc --force`.
   - It names the three frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--flood` forces them
     before that).
   - The clock lines become `clock 28 12 frame flood0`, `clock 28 32 frame flood1` and `clock 8 13 frame flood2`.
     Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part;
   - `--guide` with the route demo, and `templ/art.py --check --log DIR/BZDTEMPL.BIN` (the guide's run checks and
     the visibility on the recorded run: the dive's margin is one step, ART.md);
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with TEMPL.
