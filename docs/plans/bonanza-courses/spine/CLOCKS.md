# DRAGON'S SPINE: the clocks

**INSTALLED (2026-12-04, the clock integration pass, second round).** `wake0` - `wake2` are in `tools/bbcourse.py`
(`_clock_wake`, `_clock_wake_stake`, `_clock_wake_scale`; SPEC.md 142.18.5.2), drawing exactly what
[clocks/frames.py](clocks/frames.py) draws (every pixel and top compared, 2 and 3 digits at three heights), and
`spine.bbc` names them (`sketch.py --bbc --force`; only the three `clock` lines moved). MEASURED on the course as
written (`BB_CACHE=0`): ONE part, 50,984 bytes in RAM with the song; the 8-byte form 57,278 + the song's 1,208
stored = **58,486, 6,538 under 65,024** (the stock crystal's 58,086); 656 blocks, 159 masks, 1,981 records; LZ4
14,939 with the song (+471 on the crystal's); `--strict` clean; `--guide` with the regenerated route demo and the
SCALE run (`autopilot_run(c, "SCALE")`, as `measure.py --scale` writes it) passes on both cards; visibility 0
hidden stretches over 0.5 s on the route and both runs. The paragraphs below were written before the install.

*The art step, 2026-12-04. The method is [../clockkit.py](../clockkit.py)'s and the brief is the course guide's G23:
a clock that belongs to the place and shows time running out by what it does. The concepts are drawn, priced
and checked in [clocks/frames.py](clocks/frames.py). [clocks/sheet.py](clocks/sheet.py) compiles the course with
each concept on its three clocks and crops them out of the course's real picture. Nothing here was seen on a
screen or an emulator: the pictures are the tool's own picture, read back.*

**The pick: `wake`, the dragon's EYE, which OPENS as the time goes.** The dragon is asleep while the ball runs
its back. Time running out is the dragon waking. The course does not name the frames yet: a clock frame is code
in `tools/bbcourse.py`, which a course agent may not change. So `spine.bbc` ships the stock `crystal` until the
lead's serial pass adds `wake0`..`wake2`. `spine/sketch.py` then names them by itself (its `_frames()`, as
manor's does). The last section says exactly what that takes.

## The three clocks and where the route meets them

| clock (file order) | cell | where | the route meets it | frame |
|---|---|---|---|---|
| 0 | (41, 42) | a tile of its own beside the tail's last leg | at the start (0 s) | `wake0`: the eye SHUT |
| 1 | (19, 26) | the withers, where the two roads meet | second, where both roads arrive | `wake1`: HALF open |
| 2 | (17, 5) | the crown, beside the cup | last, at the finish | `wake2`: WIDE open |

The file's order is the route's, so every concept's frames read 0, 1, 2 down the file. The head's clock is the
eye the course sheet calls "the other eye" (the cup is the first, and the art paints it as one: ART.md), so at
the finish the dragon's two eyes are open.

## The concepts

![every frame on a plain block, CGA over Hercules: wake, egg, plate; columns in the file's order](clocks/frames.png)

- **`wake`** (the pick): a single dragon's SCALE on a bone stake carries the digits on a plain brown window. An
  almond EYE sits on the scale's top under a horn BROW. At the tail it is SHUT: a green lid with a black crease
  and lashes. At the withers it is HALF open: the heavy lid's black edge across its middle and a sliver of red
  and brown iris with a slit under it. At the head it is WIDE: a red eye, a brown iris and a black slit pupil,
  the brow lowered in a frown. On the Hercules the shut lid is the grey checker and the open iris is white with
  the black slit, so the three states still read.
- **`egg`**: a dragon's EGG in a nest of twigs, the digits on its green, red-speckled shell. It is WHOLE at the
  tail, CRACKED at the withers (a zigzag across it and down its side), HATCHING at the head (the top gone, a
  hatchling's snout and eye over the broken rim, shards on the tile).
- **`plate`**: the scale and its stake alone, HEATING as the dragon wakes: green, brown, red. This is the
  cheapest, but on the Hercules green and red are the same grey checker, so the first and last frames look
  alike. It fails the both-cards rule, which is why it was drawn.

![each concept in place on the course with its art, CGA: a row a clock (tail, withers, head), a column a concept](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

## What each costs (MEASURED: `BB_CACHE=0 JOBS=2 clocks/sheet.py`, the course with its art, the song in)

These rows were taken on the file with all five art pieces in, the spade included (it was struck after). The
differences against `crystal` hold for the committed file too, because a clock frame and a paint piece are
far apart in the picture. The `wake` row is re-taken on the committed file below.

| concept | blocks | masks | records | RAM part (no song) | the form that binds (8-byte form + song 1,208) | LZ4 (no song) | the longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 657 | 148 | 1,963 | 49,510 | 58,198 | 13,612 | 0, 0, 0 |
| **wake** | 663 (+6) | 159 (+11) | 1,981 (+18) | 49,868 (+358) | 58,598 (+400) | 14,088 (**+476**) | 0, 0, 0 |
| egg | 670 (+13) | 149 (+1) | 1,969 (+6) | 49,760 (+250) | 58,470 (+272) | 14,000 (+388) | 0, 0, 0 |
| plate | 650 (-7) | 145 (-3) | 1,958 (-5) | 49,324 (-186) | 57,998 (-200) | 13,741 (+129) | 0, 0, 0 |

(Each row's own `.txt` beside the frames is the kit's print of it. On the course before the art the same study
gave the same differences within a few bytes: wake +11 masks, +384 binding, +450 LZ4.)

**The committed file with `wake` installed in-process** (the frames added to the tool's tables in this process
only, `spine.bbc` compiled with `frame wake0/1/2`): see ART.md's table, "with the eye clocks". `--guide`'s run
checks on both recorded runs and both cards are unchanged (G1 36.0 / 40.5 s, G3 0 panned, G11 no clock touched,
G12 12.1 s at most). The visibility audit on both recorded runs finds 0 hidden stretches over 0.5 s. No clock
hides the ball (0, 0, 0).

## Why the eye

- **It is the course's own story.** A sleeping dragon that wakes as you dawdle is time running out with a
  threat in it. It needs no words and fits the song's slow build.
- **It reads at a glance on both cards.** The three states are green and shut, a red sliver, and a red eye
  with a slit. On the Hercules they are a checker lid, a white sliver, and a white iris with a black slit.
  The digits sit on a plain brown window (white on the Hercules), which is plainer than the crystal's green
  ball.
- **The last one is the other eye.** At the crown, the painted eye round the cup and the clock's wide eye are
  the dragon's pair.
- **What it costs:** +476 LZ4 and +11 masks, the dearest of the three. The masks come from the brow and the
  eye's thin ends. There are 97 masks to spare, and the art spent none.
- **The runner-up is the egg**, if the owner wants something gentler: `CLOCK_FRAMES` in `sketch.py` and the
  steps below take `egg0`..`egg2` the same way. It is cheaper on masks (+1), but its whole-to-cracked step is
  harder to see from across the screen, and on the Hercules the egg is all checker.

## Tool support (what installing the eye takes: the lead's serial pass)

`wake` costs no guest code: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the helpers `_stake` and `_scale`, renamed `_clock_wake_stake(a)` and `_clock_wake_scale(a, body)`;
   - the constant `WAKE_LID`, renamed `_WAKE_LID`;
   - the function `_wake`, renamed `_clock_wake(p, x0, y0, tops, pos)`.

   Then drop the first parameter `B` from all three, every `B.` prefix (`B._ClockArt`, `B.BLK` .. `B.WHT` are
   the module's own names), and the lines `BLK, CYN, MAG, WHT = ...`. `_egg` and `_plate` are the study's other
   concepts and are NOT lifted.
2. Register the three frames after it, as `chest` is:

       for _k in range(3):
           _CLOCK_DRAW["wake%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_wake(p, x0, y0, tops, q))(_k)

3. Add `"wake0", "wake1", "wake2"` to the end of `CLOCK_STYLES`. The names are checked against every other
   course's `CLOCK_FRAMES` in this batch: none uses `wake`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `chest`, saying:
   - **What it is**: DRAGON'S SPINE's dragon's EYE, in palette 0's inks by index (the course is `palette 0 dim`:
     green, red, brown). A scale on a bone stake carries the digits on a plain window, and an almond eye under a
     horn brow sits on its top.
   - **How it changes down the course**: it opens. `wake0` is shut (a green lid, a black crease, lashes);
     `wake1` is half open (the lid's edge across its middle, a sliver of iris and slit); `wake2` is wide (red,
     a brown iris, a black slit pupil, the brow lowered). The stake's shadow is paint. There is no `digits`
     offset.
   - **What it costs**, MEASURED on SPINE against the default frame (with its art, the song in): blocks
     657 -> 663, masks 148 -> 159, records 1,963 -> 1,981, RAM +358, the binding form +400, LZ4 +476. The hidden
     runs behind the clocks stay 0, 0, 0.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/spine/sketch.py --bbc --force`.
   - It names the three frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--wake` forces them
     before that).
   - The clock lines become `clock 41 42 frame wake0`, `clock 19 26 frame wake1` and `clock 17 5 frame wake2`.
     Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part;
   - `--guide` with the route demo and the log from `measure.py --scale DIR`, and `art.py --check --log` with
     both logs (the visibility on the recorded runs);
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with SPINE.
