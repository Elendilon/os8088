# feel - prototypes of the flipper's feel (2026-12-24)

Branch `ffperf/feel` (worktree `/home/user/os8088-ff/feel`). **Prototypes: not merged, not the game.** With no
prototype chosen the models, the table files and the engine are the shipped ones bit for bit (checked after every
change: `640K.FFT` and `EVENTHZN.FFT` rebuilt and compared, `ffeng.bin` compared, `ktrace.js` and `trace_check.js`
with the same event counts as before).

## 1. What is where

| | |
|---|---|
| the page, a bench | `/home/user/os8088/build/proto/page/` (`index.html`, `640k.js`, `event-horizon.js`, `escapement.js`; open from the folder). A bar: As shipped / A / B / C / D / E, in force at once in the game that is on (`?feel=D` too). **Tune**: the constants of the prototype that is on as sliders, live, kept per table. **The last flips**: flipper, the ball's distance from the pivot at the key, the key's ms, the rise, the speed leaving, lines risen. **Settings**: a line to copy, and a box to paste one back. "Cradle a ball on: ..." puts a ball in a cradle and holds the flipper up until you press its key |
| disks, 640K | `/home/user/os8088/build/proto/640k-360-A.img`, `-B.img`, `-C.img`, `-D.img`, `-E.img` (the `swing-on/off` images there are not mine) |
| disks, Event Horizon | `event360-A.img` ... `-E.img` |
| figures | `/home/user/os8088-ff-logs/feel/feelopts-all.out`, `feelopts-DE.out` (the range by place, the pass), `taps-all.out`, `taps-B.out` (height by tap length by place) |
| pictures | `/home/user/os8088-ff-logs/feel/look/` (MartyPC's VGA, each 640K disk), `feel/shots3/` (the page in Chromium) |
| what each is, in the tree | `docs/plans/floppy-flipper/sim/FEEL.md` |

## 2. The prototypes

One word chooses one: `FF_FEEL=A..E` (`sim/ffsim.py` `FEEL`, `FEELS`). Constants are 640K's at 140 steps a second;
Event Horizon's are the same with `CAP_K1` 34. ESCAPEMENT is not touched (`CAP0` 0: the rule is off there).

| | what it is | constants | rules |
|---|---|---|---|
| - | as shipped: a stroke that begins with the ball in the flipper's box is capped by where the ball is, and SLOW (rate `max(4, cap x 17 >> 10)`) | `CAP0` 230, `CAP_K1` 85, `WCAP_K` 17, `WCAP_MIN` 4 | |
| **A** the lever | the flipper always at its own speed; the cap kept (how hard by how far out); 1.6 a step from the base, so the pocket tosses | `WCAP_K` 0, `CAP0` 420, `CAP_K1` 61 | |
| **B** the lever + soft keys | A, and X / . are soft keys: one going down is its flipper's key for 4 steps (29 ms) and no more, however long it is held | as A | `SOFT_T` 4 |
| **C** the slow stroke, retuned | the rule kept; the floor 10, by the flipper's swing: the slowest rise 0.12 s on every flipper; 1.6 a step from the base | `WCAP_MIN` 10, `CAP0` 420, `CAP_K1` 61 | `WCAP_SW` 162 |
| **D** hold = height, thrown | on C. A capped stroke takes 0.20 s at the base on every flipper (0.15 s at 8 units, the whole 0.06 s stroke from 12.7). When it ends (key up, or the top) with the ball on it, the ball leaves the way it is going at the lever's speed x (30% + 70% x how far the stroke got) | `WCAP_MIN` 6, `WCAP_K` 8, `CAP0` 420, `CAP_K1` 61 | `WCAP_SW` 162, `THROW` 1, `TH0` 77 |
| **E** hold = height, gathers speed | on C. A capped stroke begins at rate 2 and gains (cap x 4 / 4096) a step: 0.19 s at the pivot, 0.14 at 4 units, 0.12 at 8. Nothing is added to the ball: it has what the flipper gave it when the key came up | `WCAP_MIN` 2, `WCAP_K` 24, `CAP0` 420, `CAP_K1` 61 | `WCAP_SW` 162, `RAMP` 4 |

Two lines each for the owner are the bar's own (`web/shell/feel.js` `TRY`).

## 3. Figures, from the models (640K; 140 steps a second; `sim/feelopts.py`, `sim/feeltaps.py`)

From a full hold (a ball at rest in the raised flipper's cradle) the key is let go and pressed again when the ball
is so far from the pivot along the resting flipper. `pocket`: as soon as the flipper is down (the ball behind the
pivot: u -4 on the bottom pair, -10.5 on the upper flipper).

### 3.1 The rise from the pocket, held: steps (seconds); the ball's speed; what became of it

| | left, right (swing 162) | upper (268) | middle (190) |
|---|---|---|---|
| shipped | 41 (0.29 s); 0.7; carried to the cradle | **67 (0.48 s); 0.6; carried, not tossed** | 28 (0.20); 1.7 |
| A, B | 9 (0.06); 1.4-1.6; a hop of 56-67 lines, back to the cradle | 13 (0.09); 1.6; **tossed 38 lines** up the left wall, back down the roof to the flipper in 1.1 s | 10 (0.07); 2.2; a hop of 42 |
| C | 17 (0.12); 1.0; a hop of 27, cradle | 17 (0.12); 1.6; tossed 38 lines | 17 (0.12); 2.2; 51 |
| D | 28 (0.20); 1.6; 71 lines | 28 (0.20); 1.6; 47 lines | 25 (0.18); 2.2; a hop of 50 |
| E | 27 (0.19); 1.2; 42 lines | 35 (0.25); 1.2; 29 lines, cradle | 23 (0.16); 2.1; 33 |

On MartyPC's VGA (the shipped engines, `feel/look.py`): the upper flipper is up after 4 images on A (16 steps), 5 on
C; the ball 1.6 a step, 40 lines. B's X on the left flipper: it gets to 50 of 162 and falls back. D, the left flipper
from its pocket: held, up after 8 images, 1.5 a step, 71 lines; a tap of 3 images (86 ms) ends it at 71 of 162, 1 line;
of 5 images (143 ms) at 113 of 162, 28 lines. E held: 8 images, 1.1 a step, 43 lines. All as the model has them.

### 3.2 The range, held: the ball's speed leaving (units a step) by where it was; left flipper, then upper

| ball at | pocket | 0 | 4 | 8 | 12 | 14 | 24 |
|---|---|---|---|---|---|---|---|
| shipped: left | 0.7 | 1.0 | 2.2 | 3.6 | 5.7 | 5.3 | 5.3 |
| A, B | 1.4 | 1.7 | 2.8 | 4.1 | 5.7 | 5.3 | 5.3 |
| C | 1.0 | 1.5 | 2.3 | 3.6 | 5.7 | 5.3 | 5.3 |
| D | 1.6 | 1.8 | 2.7 | 4.0 | 5.7 | 5.3 | 5.3 |
| E | 1.2 | 1.8 | 2.8 | 4.0 | 5.7 | 5.3 | 5.3 |
| shipped: upper | 0.6 | 1.2 | 2.6 | 4.1 | 5.8 | 5.4 | 5.9 |
| A, B | 1.6 | 1.9 | 2.9 | 4.2 | 5.8 | 5.4 | 5.9 |
| C | 1.6 | 1.8 | 2.8 | 4.1 | 5.8 | 5.4 | 5.9 |
| D | 1.6 | 1.9 | 2.9 | 3.5 | 5.8 | 5.4 | 5.9 |
| E | 1.2 | 1.9 | 2.9 | 4.3 | 5.8 | 5.4 | 5.9 |

**From 14 units out every prototype is the shipped stroke exactly** (the same steps, speed, height and first thing
met in every column: `feelopts-all.out`). From 12 units the stroke was already past the cap. What changes is 0 to
12 units. (A and B change one thing more: with the rate not held a shot from 8 to 12 units is a 9-step stroke
instead of 10 or 11, and lands elsewhere: left flipper, 8 units, 3.6 and 352 lines as shipped, 4.1 and 226 on A.)

### 3.3 The hold's length and the height (O6): lines the ball rises / degrees OUT (toward the middle) it leaves at

Left flipper of 640K; taps of 80, 100, 120, 150, 200 ms and a hold.

| ball at | | 80 ms | 100 | 120 | 150 | 200 | held |
|---|---|---|---|---|---|---|---|
| the pivot | shipped | 0 / 73 | 1 / 63 | 4 / 52 | 10 / 38 | 25 / 19 | 35 / 9 |
| | A | 73 / -6 | 73 / -6 | 73 / -6 | 73 / -6 | 73 / -6 | 73 / -6 |
| | C | 21 / 29 | 43 / 16 | 64 / 8 | 64 / 8 | 64 / 8 | 64 / 8 |
| | **D** | 5 / 63 | 17 / 49 | 31 / 38 | 51 / 24 | 94 / 7 | 94 / 7 |
| | **E** | 0 / 78 | 2 / 57 | 18 / 34 | 51 / 16 | 84 / 4 | 84 / 4 |
| 4 units | shipped | 59 / 23 | 110 / 11 | 131 / 8 | 131 | 131 | 131 |
| | A | 175 / -2 | 175 | 175 | 175 | 175 | 175 |
| | C | 81 / 20 | 152 / 7 | 152 | 152 | 152 | 152 |
| | **D** | 43 / 56 | 56 / 45 | 78 / 35 | 120 / 24 | 207 / 9 | 207 / 9 |
| | **E** | 7 / 53 | 34 / 33 | 122 / 14 | 215 / 5 | 215 | 215 |
| 8 units | shipped, C | 352 / 10 | 352 | 352 | 352 | 352 | 352 |
| | A | 226 / 3 | 226 | 226 | 226 | 226 | 226 |
| | **D** | 127 / 38 | 225 / 28 | 228 / 18 | 407 / 10 | 407 | 407 |
| | **E** | 64 / 32 | 217 / 15 | 267 / 4 | 267 | 267 | 267 |
| 12 and on | every one | 361 / 7: the whole stroke, the tap's length is nothing | | | | | |

Steps where a longer tap gave 3 lines or more over the one before, from the pocket to 12 units out, four flippers
(of 100): **shipped 33, A 1, C 17, D 43, E 39**. Event Horizon (of 50): 12, -, 10, **31**, 22. Every flipper and
place, with the speed: `taps-all.out`. (The upper and middle flippers' "lines" are cut short by what is over them;
their speeds rise the same way: upper, 4 units, D 1.5 / 1.7 / 2.0 / 2.3 / 2.9.)

### 3.4 The pass (checks.py (i)'s grid: begun 24..118 steps after letting go, by 2; the far flipper raised as the ball crosses and held; good = it then lies in the far cradle 1.5 s). Good cells of 48 a row, left to right | right to left

| | 80 ms | 100 | 120 | 150 | a person's taps, of 192 | Event Horizon, of 192 |
|---|---|---|---|---|---|---|
| shipped | 3 \| 4 | 2 \| 3 | 3 \| 3 | 3 \| 3 | 11 \| 13 | 15 \| 13 |
| A | 0 | 0 | 0 | 0 | 0 \| 0 | 4 \| 0 |
| B, the soft key | 9 \| 10 | 9 \| 10 | 9 \| 10 | 9 \| 10 | 36 \| 40 | 36 \| 48 |
| C | 6 \| 7 | 4 \| 4 | 3 \| 4 | 3 \| 4 | 16 \| 19 | 23 \| 19 |
| **D** | 3 \| 3 | 6 \| 8 | 12 \| 13 | 13 \| 16 | **34 \| 40** | **62 \| 58** |
| E | 3 \| 4 | 4 \| 6 | 5 \| 4 | 5 \| 6 | 17 \| 20 | 20 \| 22 |

A row's cells are 14 ms each: shipped's pass has a window of 43 ms at any one tap length; B's soft key 130 to 140
ms whatever the hold; D's 170 to 230 ms with a tap of 120 or 150 ms.

## 4. Why A and B go up and never out (O6, 2)

The ball rides the flipper and leaves the way the flipper faces **when the stroke ends**: it rolls outward along the
face as the flipper turns (4 units out to 28 in one stroke), its speed growing with its arm, its direction turning
from out to up (a slow stroke with the ball 4 units out, step by step: 71, 66, 56, 50, 44, 38, 33, 28, 24, 20, 15,
11, 7 degrees from straight up; speed 0.7 to 2.3). A fast stroke is over in 64 ms (93 on the upper flipper), shorter
than any tap a person makes, so it always ends at the top: A leaves 2 to 7 degrees from straight up, and 4 to 6
degrees BACK from near the pivot, whatever the tap (3.3). A slow stroke is ended part way by the tap: shipped
leaves 73 / 63 / 52 / 38 / 19 / 9 degrees out at the pivot, D 63 / 49 / 38 / 24 / 7, E 78 / 57 / 34 / 16 / 4.
**A fast flipper has "out" only by a second key**: B's soft key (a 29 ms part stroke) leaves 34 to 39 degrees out
from every place (1.0 a step at the pivot, 2.0 at 8 units, 2.6 at 12). With one key it cannot. So A is done with;
B's soft keys can be put on C, D or E if a sure pass is wanted beside them.

## 5. What each loses, and what I recommend

| | loses |
|---|---|
| A | the pass (0 cells), "out", any use of the hold's length; shots from 8 to 12 units move |
| B | as A but for the pass and "out", which are the soft key's; two more keys to explain |
| C | little: the hold from the pocket is a hop back into the cradle, not a carry; the hold's length matters only for taps under 120 ms |
| D | the quick rise near the base: 0.20 s on every flipper with the ball within about 6 units (shipped 0.29 and 0.48; C 0.12), 0.15 s at 8 units. The throw is given, not the flipper's own: the ball rides 0.2 s and leaves with a pop. A hold from the pocket throws (71 lines), it does not cradle |
| E | the same rise near the base (0.19 s; 0.25 s on the upper flipper from its pocket); a tap of 80 to 100 ms does almost nothing near the pivot (0 to 2 lines), which is a nudge out or a dead press, by taste |

**D is the one I would take forward**, tuned on the bench: the hold's length chooses the height at every place out
to 12 units (43 of 100 steps, shipped 33, C 17), the ball goes out for a tap and up for a hold, the pass is the
widest of any single-key rule (34 | 40 cells for a person's taps, shipped 11 | 13), every flipper's slowest rise is
the same 0.20 s (the upper flipper's is 0.48 s today), the pocket tosses, and from 12.7 units out nothing is
changed. E is the same idea with nothing added to the ball; it is more convex and its pass is no better than C's.
What to tune first on D: `TH0` (the least a tap throws: 30%), `WCAP_MIN` (the 0.20 s: 7 is 0.17 s, 8 is 0.15 s and
taps of 150 ms and up become one), `WCAP_K` (how far out the long stroke reaches: 12 keeps it to 4 units), "The
whole stroke from" (12.7: raise it and the hold's length reaches further out, and those shots get weaker and
slower: that is the only way it can, since a 64 ms stroke is under any tap).

## 6. Tried and dropped

- **No cap at all** (`CAP0` 0, the third pass): not a lever. A ball at the pivot rides out and leaves at 3.2 a step
  (left) and 5.7 (upper): the model's own contact throws hardest what rides longest. The cap IS the lever law.
- **The lever by |u|** (a ball behind the pivot capped as one as far in front): the upper pocket (-10.5) is thrown
  2.8 a step into a slot. A floor (`CAP0` 420) does it instead: 1.6 a step, 38 lines.
- **A soft start for every stroke** (Visual Pinball's; `ACC_UP` 2 or 3, or 1 to a rate then 9): the pass exists only
  for taps of 43 to 57 ms (one row of the grid, though 85 to 114 ms wide in time); at 80 ms and up, nothing. And
  every flip is 15 to 30 ms later. Not built.
- **C with one floor for every flipper** (`WCAP_MIN` 12): 0.11 s bottom, 0.17 s upper; by the swing is the same
  time everywhere, as asked.
- **D with the rate by the cap at 12** (`WCAP_K`): quicker at 4 and 8 units, and the hold's length stops mattering
  there at 150 and 100 ms; 8 keeps it. A knob on the bench.
- **The ramp at one gain** (E's first form): at 12 units the stroke was 0.17 s and its shot 2.9 instead of 5.7; the
  gain by the cap brings it to the whole stroke.
- A defect found on the way: with `WCAP_K` under 17 a stroke with no cap (14 units and out) was still slowed. For
  the prototypes the rate is held only on a stroke that is capped (`cap < VMAX`); as shipped that changes nothing.

## 7. The guest

Constants are the table's own (`FFC_KONST`): A needs no engine code (`WCAP_K` 0 was already read as "not held").
Rules are assemble-time switches in `apps/flipper/` and are in no shipped engine (`ffeng.bin` unchanged, compared):

| switch | where | what | bytes (engine) |
|---|---|---|---|
| `FF_FEEL_SW=162` (C, D, E) | `ffp_flipper_cap` | the floor by the flipper's swing | +16 |
| `FF_FEEL_SOFT=4` (B) | `ffeng.asm`: `ffe_input` (X 2Dh, . 34h), `ffe_soft` a step, its thunk | the soft keys | +112 |
| `FF_FEEL_TH0=77` (D) | `ffp_throw`, at the stroke's end in `ffp_flippers_move`; the strike's stamp in `ffp_flipper_hitb` | the throw | +160 with `FF_FEEL_SW` |
| `FF_FEEL_RAMP=4` (E) | `ffp_flipper_cap`, `ffp_flippers_move` | the ramp | +96 with `FF_FEEL_SW` |

Built into private trees with `make BUILD=build/feelX NASM="nasm -DFF_FEEL_..." ...` and `FF_FEEL=X` for the table.

**The guest does what the model does** (`tests/flipper/ffk2.py vga`, the model run with `FF_FEEL=X`, the test
engine with the switch; 60,000 steps, every value and event):

| | 640K | Event Horizon (`ffe2.py vga`, 61,300 steps) |
|---|---|---|
| A | matched | matched |
| B | matched, with the soft keys pressed 565 times in the script | (A's constants; the soft engine's trace is 640K's) |
| C | matched | matched |
| D | matched | not run (its constants and rule are 640K's own but for `CAP_K1`) |
| E | matched | not run |

(`ffe2.py` ends rc 1 under a prototype after "compared": its seeds, found for the shipped game, no longer meet a
saved ball. A coverage note, not a difference.) The soft keys on the guest are right on the VGA (4 steps at 140);
the model has 3 steps at 120 and 100, and the switch is one number: a CGA or Hercules build of B wants its own.
`SOFT_W` and `CAP_TOUCH` (the bench's two extra knobs) are in the models and the page only.

## 8. What landing one would take

- **The model**: the rule and its constants made the model's own (out of `FEELS` and `K.rule`, into
  `build_constants` and the routines), `sim/CHANGES.md` and `sim/RULES.md` ("Flippers: where the ball is..." and
  "The tap pass") written again; `ffsim.js`, `ksim.js` the same (they already have every rule here).
- **The guest**: the rule's values become `FFQ_` constants (a table's own, at the end of the shared list: `FF_IFACE`
  moves, every table file is rebuilt), the `%ifdef`s go; step-eh is rewriting `ffp_flipper_hitb` on its branch, so
  the strike's stamp (4 instructions at `.ev`) and the throw's call are re-made on the final tree. D costs a
  division and two multiply-divides once a capped stroke, not a step. kern_mega: no segment is touched.
- **The checks**: `sim/checks.txt` and `k640/kchecks.txt` are written again ((g)'s flips from a cradle, (i) the
  pass, (l) the range); the trace rows hold by construction; `ktrace.py`'s and `make_trace.py`'s seeds are found
  again (`--find`: under every prototype they no longer cross SAVED, MEMFULL, EXTRA...), and `ffe2.py`'s `SEEDS`.
  `tests/flipper/fffeel.py`'s pocket case (flips') wants the new rise.
- **The page**: `docs/flipper-page/` rebuilt (`make flipperpage`; the row `flipper-page`). On this branch the
  checked-in page is BEHIND the tree (the shared `ffsim.js` has the prototypes' inert lines): `mkpage.py --check`
  fails here by design; the bench is `mkpage.py --feel DIR` and is not the game's page.
- **Soft keys (B), if wanted**: an input bit each in the model's key byte (64, 128), in its snapshot and traces; the
  engine's `ffe_input` in both key sets (95.5), the help pages' key lines, the window's key lines, the options
  page, the page's key table and touch pads, the test rows' key counts (`ffe_tfl`), FLIPPER-SPEC 22 and 95.5.
- **Event Horizon**: the same rule with `CAP_K1` 34; its attract and help replays are recorded from the model and
  move with any of these (the table file's SHOT and ATTR chunks: `EVENTHZN.FFT` differs in most bytes).
- **ESCAPEMENT**: `CAP0` 0, nothing changes; say so in its MODEL.md if the rule gets new constants.

## 9. The rows that cover it (for whoever lands one)

`flipper-k640-trace-*`, `flipper-k640-staged-*`, `flipper-trace-*`, `flipper-played-*`, `flipper-page`,
`flipper-feel-*` (fffeel.py), and the models' own `checks.py` / `kchecks.py`.

## 10. Commits, status

`ffperf/feel`: 13075607b (A, B, C in the models; the page), 299529586 (D, E; the bench; the guest's C and B rules;
the figures' tools), e4aa9cad9 (FEEL.md), 4bb124472 (D's throw and E's ramp in the guest), and the head the log's
DONE line names. `git status --short` is clean. No push, no merge. No emulator of mine is left.

Not done: Event Horizon's traces for D and E, and B's own (its engine's soft keys were traced on 640K); a CGA or
Hercules look at any prototype (the owner's machine is a VGA; the constants scale by rate in the model and the
soft keys' pulse does not yet in the guest); `SOFT_W` and `CAP_TOUCH` in the guest (the bench's knobs only).

## 11. After O7 and O8: the readout, and [F], [G] (page v4)

**The readout** (`web/shell/feel.js`) now gives the rule's own numbers for every flip, on four lines: the ball's
place ALONG the flipper and its plain distance from the pivot (a ball lying on a flipper stands about 15 off its
centre line, so "15.8 from the pivot" is 3 units BEHIND it along); whether a cap was taken, its value, at the key
or how many ms in, the place the rule read, the rate the flipper was held to and the whole stroke's ms at that
rate, or NO CAP and why; the key's ms and where the stroke was when it came up; the speed, degrees out, lines.
The first readout's "units out" WAS the place along the flipper at the key; what it did not say was the cap.

**The law** (O7): the owner's shortest tap is 64 ms, the usual quick one 70 to 80. A stroke that is whole in under
about 90 ms cannot be cut by a key. And a second one, found here: **a ball rides outward as the flipper turns,
about 22 units in a whole stroke, so a ball more than half way out is off the tip before the stroke ends**, and one
three quarters out is off it in under 40 ms at any rate a stroke could have. A medium by the hold's length can be
had from the inner two thirds of a flipper and no further.

| | on [D], and | rules |
|---|---|---|
| **F** a medium strike by the hold | the slow, thrown range out to 30 units along (a flipper is 43 to 50); the stroke's time by the PLACE, 0.20 s at the pivot falling evenly to the whole 0.064 s at 30; the throw at most 5.6 a step; the rule taken at the key for a ball on the flipper or within 6 units of it (a ball in the air has the whole stroke, as shipped); a ball that rides off the tip of a held stroke is thrown the whole | `FULL_U` 30 x 256, `STROKE_N0` 28, `STROKE_NF` 9, `CAP_TOP` 1440, `CAP_TOUCH` 2, `THROW` 1, `TH0` 77 |
| **G** as F, long all the way | the stroke 0.20 s at the pivot and still 0.14 s at 30 units, then the whole one | `STROKE_NF` 20 |

From a cradle, the left flipper of 640K; the speed the ball leaves at (units a step) / degrees out:

| the ball | | 65 ms | 80 | 100 | 120 | 150 | 200 | held |
|---|---|---|---|---|---|---|---|---|
| a quarter out (10.9 along) | shipped, C | 5.4 / 9 | = | = | = | = | = | = |
| | D | 3.7 / 31 | 4.2 / 24 | 5.0 / 13 | 5.4 / 9 | = | = | = |
| | **F** | 3.4 / 44 | 3.6 / 37 | 4.1 / 28 | 4.6 / 19 | 5.3 / 10 | = | = |
| | **G** | 3.1 / 49 | 3.5 / 43 | 3.8 / 34 | 4.2 / 25 | 4.9 / 15 | 5.3 / 10 | = |
| half way (22.0) | shipped, C, D | 5.4 / 7 | = | = | = | = | = | = |
| | **F** | 3.8 / 27 | 4.4 / 24 | 5.3 / 24 | = | = | = | = |
| | **G** | 3.3 / 40 | 3.6 / 35 | 4.1 / 29 | 5.3 / 29 | = | = | = |
| three quarters (32.2) | every one | 5.3 / 20 | = | = | = | = | = | = |

A falling ball, the key pressed with it within 6 units of the face (F): landing 10 along 1.3 / 1.3 / 3.9 / 4.3 / 5.1;
21 along 2.8 / 4.3 / 5.3. Dropped from higher (in the air at the key) it has the whole stroke, as shipped.

Places with a medium (three or more speeds 0.25 a step apart by the hold's length; four flippers x rolling and
falling x 1/4, 1/2, 3/4), of 24 on 640K: shipped 0, C 0, D 8, **F 18, G 19**. Event Horizon, of 12: 0, 0, 4, 8, 8.
Near the base F and G are D (the pivot: 5 / 17 / 31 / 51 / 94 lines; steps where the length chose the height,
pocket to 12 units: F 51 of 100, G 56, D 43). The pass, a person's taps, of 192: F 31 | 38, G 35 | 48 (D 34 | 40,
shipped 11 | 13); Event Horizon F 62 | 64, G 61 | 60. Every flipper and place: `feel/frac-all.out`, `taps-FG.out`,
`feelopts-FG.out`.

**What F costs.** A held strike from the inner two thirds takes 0.11 to 0.20 s where today's takes 0.064 (1.7 to 3
times as long); G 0.14 to 0.20 s. Its speed is today's (5.3 against 5.4: it is thrown, at most `CAP_TOP`), but from
half way out it leaves 24 degrees out where today's leaves 7, because the ball is off the tip before the flipper is
up: shots aimed from mid-flipper land elsewhere. From 30 units out, and for a ball in the air, nothing is changed.
With the range at 36 a shot from three quarters out keeps its speed and leaves 31 degrees out instead of 20 (50 on
G): that is why the range ends at 30.

**Tried on the way and dropped**: "taken at the touch" for F (the lead's default): a falling ball is struck by a
flipper already at speed and has left before the slow stroke begins: one outcome whatever the key does, and from
the pocket the touch comes too late to be told from a ball met in the air. The rule at the key for a ball that is
ON the flipper (within 6 units) gives the falling ball its mediums too. The whole throw for any ball that parts from
a held stroke: a ball that bounces once near the base was thrown whole and 70 degrees out; it is for a ball that
leaves off the tip only.

**The guest**: F and G are in the models and on the page only. D's engine has the throw; F needs three things more
in `ffphys.inc`: the rate by the place (one division at the cap), the nearness test where the cap is taken, and the
tip's throw (the ball's place along the flipper, once, two steps after the last strike of a held capped stroke).

Head: 625ff83d6. `git status --short` clean.

## 12. After O9: the lever's zero (page v5)

The owner pressed "as soon as it started rolling down the flipper" and read -4.9 along: behind the pivot. A cradled
ball let down rests on the hub behind the pivot (640K: -4.0, -4.4, -10.5 on the upper flipper, +1.9 on the middle
one; Event Horizon -6.7, -6.8, -7.8) and the rule read `max(u, 0)`: a dead time of 0.3 s (0.7 s on the upper
flipper) in which every press was one outcome.

- **`ZERO`** (0 to 256), **`ZERO_U`**: the rule's place is the ball's place along the flipper less `ZERO`/256 of that
  flipper's rest, which `ffsim.rest_u()` finds from the table by the shipped model (not typed). On in F and G.
- **`ZERO_END`** 1: the range's end stays where it is along the flipper (default); 0: it moves in with the zero.
  Both leave no dead cell; 1 keeps the far end's shots where section 11 has them.
- **`REST_LINE`** 1: the place is read along the flipper at rest, whatever the stroke has done, so "at the key" and
  "at the touch" read one place. It reads better (the owner's -4.9 and +5.5 were one ball); on in F and G.

By time: a press so many ms after the key of a cradled flipper is let go; speed held | tapped 80 ms.

| 640K, F | 100 ms | 200 | 300 | 400 | 500 | 700 |
|---|---|---|---|---|---|---|
| left, without the zero, held | 0.4 | 1.6 | 1.6 | 3.0 | 5.3 | 5.3 |
| left, with it, held \| tapped | 0.4 \| 0 | 1.6 \| 0 | 2.4 \| 1.5 | 4.3 \| 2.9 | 5.3 \| 3.8 | 5.3 \| 5.3 |
| upper, without, held | 1.1 | 0.9 | 1.6 | 1.6 | 1.6 | 1.9 |
| upper, with it, held | 1.6 | 0.9 | 1.6 | 2.1 | 2.6 | 4.9 |

Dead cells (the same speeds, held and tapped, as the press 100 ms before; after the first 100 ms), of 20 on 640K:
shipped 3, D 3, F and G without the zero 2, **F 0, G 0**. Event Horizon, of 10: shipped 4, D 0, F 0, G 0.
Elsewhere the zero changes little: places with a medium 18 of 24 (F), the hold's-length steps near the base 49 of
100 (51 without it). Not cured: an 80 ms tap on 640K's upper flipper in the first half second does nothing; the
ball is 10 units behind the pivot and a 0.2 s stroke has not reached it when the key comes up.

The readout adds how far the ball has rolled from its rest, the ms since the flipper came down (or that it was
still coming down), and at the cap the place from the lever's zero. Tables: `feel/time-all.out`,
`time-nozero.out`, `frac-FG-zero.out`. F and G remain in the models and the page only.

## 13. ESCAPEMENT has the rule; a table's figures are its own (page v6; `feel2`, 2026-12-27)

The owner, tuning [F]: "About 0.16 seems to work for 640k", "the tuning is going to be per table?", "We need something for
escapement, as well". `feel2` took the work over on `ffperf/feel`. Page v5 was first rebuilt unchanged from fe14219dd:
the four files byte for byte the published ones. **Prototypes still: not the game.** With no prototype chosen the three
models and the three table files are the shipped ones byte for byte: `etrace.py`'s file (0526d913), `ktrace.json`,
`trace.json`, `ESCAPE.FFT`, `640K.FFT`, `EVENTHZN.FFT` rebuilt and compared before and after; `etrace.js`, `ktrace.js`,
`trace_check.js` print the same lines.

### 13.1 What ESCAPEMENT is as shipped, and its first figures

Its stroke is the whole one everywhere (`W_UP` = `ACC_UP` 18: 64 ms, at full rate on its first step; `CAP0` 0). What that
stroke throws is a lever by itself (`feel2/curve-esc-shipped.out`; left flipper, held or tapped, the same):

| the ball, along | rest (-2.3) | 0 | 4 | 8 | 12 | 16 | 20 | 24 | 28 and on |
|---|---|---|---|---|---|---|---|---|---|
| shipped: speed / degrees out | 1.8 / 0 | 2.3 / 3 | 3.2 / 5 | 4.3 / 8 | 5.2 / 9 | 5.4 / 15 | 5.6 / 20 | 5.3 / 20 | 4.5 to 5.6 / 37 |
| [F], held | 2.0 / 8 | 2.5 / 10 | 3.4 / 12 | 4.3 / 13 | 5.2 / 17 | 5.3 / 24 | 5.3 / 28 | 5.5 / 36 | as shipped from 32 |
| [F], taps of 65 / 80 / 100 / 120 / 150 ms | 1.1 / 0.4 / 1.4 / 1.5 / 1.8 | 1.4 / 1.6 / 1.8 / 2.0 / 2.3 | 2.2 / 2.4 / 2.6 / 2.9 / 3.4 | 2.8 / 3.1 / 3.4 / 3.8 / 4.3 | 3.6 / 3.8 / 4.3 / 4.9 / 5.2 | 3.6 / 3.9 / 4.4 / 5.3 | 3.7 / 4.1 / 5.3 | one | one |

A cradled ball let down rests at -2.3, -2.2 (the pair at the foot), +0.5 (top), +0.1 (claw) along
(`ffsim.rest_u("esc")`, from the table by the shipped model): on the top flipper and the claw it is at the pivot, not behind it.

| figure | ESCAPEMENT | why | 640K, Event Horizon |
|---|---|---|---|
| `CAP0`, the toss at the zero | 525 (2.05 a step) | between what the shipped stroke throws from the rest on the pair (1.8) and on the other two (2.3, 2.4) | 420 (1.64) |
| `CAP_K1`, a unit out | 61 (0.24) | the shipped stroke's own slope: 1.8 to 5.2 over 14.5 units from the rest | 41 (0.16, the owner's), 34 (0.13) |
| `CAP_K2` | 61: one line | the shipped curve has no knee at 8 units | 174, 141 |
| `CAP_TOP` | 1440 (5.6) | its whole strikes are 5.2 to 5.6 | 1440 |
| the range's end, `FULL_U` | 30 units | its flippers are 640K's size (42.8, 42.8, 44.4, 46.0 for 42.8, 42.8, 49.6, 44.2); 24 and 26 gave 9 places with a medium for 10 | 30 |
| F's stroke, `STROKE_N0`, `STROKE_NF` | 24, 14: 0.17 s to 0.10 s | 13.4 | 28, 9: 0.20 s to 0.064 s |
| G's stroke | 28, 20, as the others | the long one, to try against F | 28, 20 |

The cap line is not copied from 640K: it is the table's own shipped throw. So under any prototype **a held press throws what
today's throws from every place**, and the rule adds only what a shorter press takes away. The owner's 0.16 or 0.13 here would
make held shots from the inner 12 units up to a quarter weaker than the game's; the slider is there to try it.

### 13.2 ESCAPEMENT's own rule, and its own parts

**The cap is taken at the key, before the flipper has moved** (`esim.py` `key_cap`, rule `CAP_KEY`), for a loose ball in the
flipper's band and box. Where `ffsim` takes it (the first touch, after the stroke's first step) that step, at full rate
here, had struck the ball whole: from 16 units every press threw 2.7 a step (`feel2/curve-esc-F-1.out`). A stroke that
begins with the ball away is the whole one for as long as it lasts.

| | can the rule be met there | what it does (`feel2/own.out`) |
|---|---|---|
| the top flipper, the claw | yes: a ball lies on either | as on the pair. A ball in the air at the key (the box's throw, a ball off a rail) has the whole stroke under F and G. `CAP_FL` (a knob: all four / all but the claw / the two at the foot) leaves them as shipped |
| time turned back | no | the model does not run steps backwards: the ball is carried back along kept places, nothing touches it, no cap is taken, the flippers' state is not kept. As time goes on a stroke under way is whole |
| the freeze | no | the flippers go on moving, as they do today; a capped stroke goes to its top at its own rate. The throw is not given to a stopped ball (its speed took one value while the table stood). A stroke begun while it stands is whole when it goes on |
| the shaft | no | a flipper key winds it and raises its flippers: whole strokes (the caps seen: none and `VMAX`). The pull is the hold's length already |
| the rail's levers | no | under a riding ball the keys throw the points and raise the flippers: whole strokes |

### 13.3 Its tables, beside 640K's at the owner's figure

| | places with a medium | steps, pocket to 12 units, where the hold chose the height | dead cells by time | the pass, a person's taps, of 192 |
|---|---|---|---|---|
| ESCAPEMENT as shipped | 0 of 23 | 4 of 100 | 1 of 20 | 8, 0 |
| C | 1 | 17 | 1 | 22, 12 |
| D | 9 | 53 | 1 | 42, 24 |
| **F** | **16** | 46 | **0** | **36, 17** |
| G | 15 | 62 | 0 | 40, 23 |
| 640K F, G (0.16) | 18, 18 of 24 | 50, 56 | 0, 0 | 31, 32; 32, 41 |
| Event Horizon F, G | 8, 8 of 12 | | 0, 0 of 10 | 46, 45; 42, 35 |

**The pass a person's tap can make** (left to right, right to left; good cells of 48, 14 ms each): F at 79 ms 14, 8 (windows
of 200 and 110 ms), at 100 ms 10, 4; shipped at 79 ms 2, 0. The right-to-left pass is half the other on every variant.

**By place, [F]** (speed leaving, taps 65 / 80 / 100 / 120 / 150 ms / held; `feel2/frac-esc.out`): left, a quarter out 3.4 /
3.7 / 4.1 / 4.7 / 4.9; half way 3.7 / 4.1 / 5.4; three quarters 5.2, one. Top, a quarter out 2.8 / 3.0 / 3.3 / 3.8 / 4.4;
half way 3.6 / 4.0 / 5.3. Claw 3.2 / 3.4 / 3.8 / 4.3 / 4.6; 3.7 / 4.1 / 5.4. A falling ball (within 6 units at the key), left:
10 along 1.5 / 1.5 / 3.9 / 4.5 / 4.7; 21 along 2.4 / 2.4 / 4.8 / 5.3.

**By time, [F]** (a press so long after a cradled flipper is let go; held | tapped 80 ms; `feel2/time-esc.out`). The flipper
takes 0.22 s to come down and the ball is at the tip in 0.7 s:

| | 100 ms | 200 | 300 | 400 | 500 | 700 |
|---|---|---|---|---|---|---|
| left, shipped | 1.0 | 1.7 | 2.7 | 4.2 | 5.3 | 5.6 |
| left, F | 0.3 (carried back up) \| 1.8 | 1.9 \| 1.3 | 2.7 \| 1.9 | 4.2 \| 3.0 | 5.3 \| 3.9 | 5.6 \| 5.6 |
| top, F | 0.7 \| 0.7 | 2.0 \| 0.6 | 3.0 \| 2.0 | 4.6 \| 3.3 | 5.3 \| 4.0 | 5.5 \| 5.5 |
| claw, F | 0.7 \| 0.7 | 1.9 \| 0.5 | 3.0 \| 2.1 | 4.7 \| 3.5 | 5.3 \| 4.1 | 5.9 \| 5.9 |

### 13.4 What it costs here, and why F's stroke is its own

On 640K and Event Horizon the prototypes made the stroke near the base QUICKER than the game's (0.20 s for 0.29 and 0.48).
Here every prototype makes it SLOWER (0.17 s for 0.064), and the table's shots were made with the quick one. A held strike
from the inner half leaves later and further out (16 units: 24 degrees for 15; 24 units: 36 for 20). `echecks.py aim` (% of
flips over the whole of a ball's roll down a flipper, at three speeds) and the fumbling player (mean seconds a ball, missing
10% and 25%):

| the stroke at the rest, at 30 units | places with a medium, of 23 | the pass | left: the ramp | right: a lever | claw: the clock | a ball, s |
|---|---|---|---|---|---|---|
| as shipped: 0.064 s | 0 | 8, 0 | 15 | 13 | 14 | 228, 99 |
| 0.14, 0.10 | 13 | 24, 17 | 13 | 16 | 3 | 157, 63 |
| **0.17, 0.10 (F)** | 16 | 36, 17 | 10 | 15 | 0 | 155, 60 |
| 0.20, 0.086 | 17 | 35, 18 | 8 | 12 | 0 | 163, 60 |
| 0.20, 0.064 (the other tables' F) | 10 | | 9 | 15 | 0 | |
| 0.20, 0.14 (G) | 15 | 40, 23 | 7 | 8 | 0 | 139, 56 |
| C, D (for comparison) | 1, 9 | 22, 12; 42, 24 | 11, 6 | 14, 16 | 7, 0 | 174, 81; 128, 54 |

- **The stroke's end is 0.10 s, not 0.064**: its ball slides out along a flipper faster (`FRIC_N` 1 for 2) and with the
  whole 64 ms stroke at the range's end a ball half way out was off the tip before any tap could end it (two speeds: 10 places
  with a medium). 0.10 s gives three speeds there.
- **The base is 0.17 s**: the long stroke's mediums and pass, and a quarter of the ramp's loss back. It is a middle, by the
  figures above; the owner's hand decides.
- **The claw's shot at the clock** from a rolling ball (struck from below: one of three ways to the fifth job) is made in 14%
  of flips as shipped and in none under F: it wants a ball leaving under 12 degrees out. "All but the claw" gives it back
  (14). In whole games the clock is still struck, two thirds as often (0.4 a minute for 0.6): by balls in the air.
- **The fumbling player** flips as the ball ARRIVES (within 6 units half the time: "on the flipper") and holds 171 ms. Under F
  it keeps a ball 155 s for 228 and 60 for 99. All of that is the pair at the foot: the rule on the top flipper and the claw
  alone, 201 and 89; on the pair alone, 160 and 63. With "near" at 2 units for 6 (long stroke): 218 and 66. A person is not
  that player; on the other two tables the owner found the difficulty about right.

### 13.5 The page (v6), and the owner's figures

- **640K's F and G come with `CAP_K1` 41 (0.16)** and `CAP_K2` 174: what the page's slider put beside it when the owner
  moved it (the cap's own end stays at 12.7 units). Event Horizon 34 (0.13). C and D are as they were. As shipped is as shipped.
- **Tune says which table's figures it moves** ("Tune ESCAPEMENT's figures ... kept for ESCAPEMENT alone"). Under the knobs
  **the three tables' figures stand side by side**, a row a knob in the knob's own words; a figure the owner has moved is
  coloured, with what it came with. "Copy the three tables' settings" gives three lines; a line pasted back is taken for the
  table it names, on or not. (`mkpage.py` `feeldef` puts every table's prototypes in the page for this.)
- **ESCAPEMENT**: the bar, "Cradle a ball on" its left, right, top and claw flippers, the readout, the settings line. Two
  knobs of its own: "The rule is on" (all four / all but the claw / the two at the foot), and the rule's taking has no "at
  the touch". A new knob on every table's F and G: "...near it is within" (`NEAR`, 6 units as it was).
- The readout says "NO CAP: this table's stroke has none as shipped", or that the rule is not on this flipper.

Chromium (`web/feelcheck.js`: 640K's upper and left, Event Horizon's left, ESCAPEMENT's four; A to G and as shipped; 56
runs): no error; the bar, every knob tried, Reset, Copy, paste; a flip on ESCAPEMENT gives a readout; As shipped is each
table's constants. `feel2/flow.js`: the bar's own buttons on ESCAPEMENT, the four cradles, a line pasted for another table.
`esim.js` against `esim.py` under A to G at 140, 120 and 100 steps a second, and with `CAP_FL`, `NEAR` and the stroke
moved: every value and event; `ksim.js`, `ffsim.js` under D, F, G the same.

### 13.6 Unsure, not done, and what landing would add

- The stroke's 0.17 s (13.4's table); whether the rule belongs on the claw and the top flipper; the pair at the foot under a
  player who flips as the ball arrives ("near" is a slider for it).
- One weak cell: a ball FALLING on the top flipper three quarters out is thrown 3.0 a step for every press (shipped 4.7): it
  bounces once on a slow stroke and is gone. G has the like on the pair (2.0).
- F and G on ESCAPEMENT are in the models and the page only: no disk. Nothing was run in an emulator.
- CGA and Hercules rates: the figures scale in the model (the traces at 120 and 100 match); no look was taken.
- Landing on ESCAPEMENT adds to section 8: `key_cap` in its flippers' routine (the ball's place along the flipper at the key,
  one product pair a stroke), `CAP0` not 0 in its `FFC_KONST` (its table file and its recorded shows move), and section 5 of
  `esc/MODEL.md` measured again. `esc/MODEL.md` 9 has this section's substance in the tree.
- **A stray directory `/now`** (three table files, 600KB) is mine: a variable was unset in one command, which also read the
  lead's checkout (`git status` there clean, no file changed). The harness refused my removing it: the lead's to delete.

Files: `feel2/feelopts-esc.out`, `taps-esc.out`, `frac-esc.out`, `time-esc.out`, `aim-final.out`, `play-final.out`,
`cand-1.out`, `cand-2.out`, `curve-esc-*.out`, `own.out`, `feelcheck-v6.out`, `flow-v6.out`, and 640K's at 0.16:
`feelopts-k640-eh.out`, `frac-k640-eh.out`, `time-k640-eh.out`. Page v6: index.html 81ef4861, 640k.js 3a639a51,
event-horizon.js e20029ea, escapement.js 2f8bf267. Head: f08fe7066. `git status --short` clean. No push. No emulator of mine.
