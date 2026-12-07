# ARCHWAY PARK: clock options (2026-12-07, for the owner to pick)

**INSTALLED: `gate`, a little stone ARCHWAY that ivy climbs down the course (`gate0` - `gate3`).** It is in
`tools/bbcourse.py` (`_clock_gate`, `_clock_gate_stone`, registered with `_clock_frames("gate", ...)`; the names
at the end of `CLOCK_STYLES`; SPEC.md 142.18.5.2's last list), lifted the way ALCH's `bal` was
([../alch/CLOCKS.md](../alch/CLOCKS.md)), and named on the four `clock` lines of `apps/bonanza/courses/park.bbc`
(the only lines of the course this touched). The owner may swap it for B below, or keep the default.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5): the digits fit into the art, no flat
squares, something on the clock says where in the course it stands. PARK (course 13, the owner's own layout) is a
park of stone ARCHWAYS (SPEC.md 142.39) with a tube launch, two chutes, a see-saw and a branch along a colonnade
to a second goal. Its four clocks are the owner's and none moved: THE START (23, 37), THE CHUTE (33, 26, on a
pillar at the first chute's top), THE SEE-SAW (14, 21, on a pillar beside it) and THE COLONNADE (5, 3, on the
ring of the branch's goal). `palette 0`: ink 1 GREEN, ink 2 RED, ink 3 YELLOW; on the Hercules green and red are
one grey checker and yellow is white. The course's stone is red (plain red faces to the left, red and black
dithered to the right) under yellow and green tops.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal` the default, `lamp`, `gate`, `dial`), each cropped from the course's REAL compiled picture with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]`, about 100 s a concept; `--overview`, `--preview`, `--outline`). [../clockkit.py](../clockkit.py) is the kit; `clockkit.install` puts the study's `gate` over the tool's of the same name in its own process, and the two draw the same pixels (below) |

![the concepts in place, CGA](clocks/overview-cga.png)

![the concepts in place, Hercules](clocks/overview-herc.png)

## The options

### A. `lamp`: the tool's park LAMP-POST (FIRST ROLL's option)

No new code: one frame for all four clocks, a bell base, a collared post and a lantern whose yellow glass is the
digits' window under a red dome. **Not chosen**: it is a park object, but any park's; it says nothing about
where on THIS course it stands, and it is the dearest in masks (+8 against the crystal).

### B. `dial`: a park SUNDIAL (kept in the study, not in the tool)

A red stone pedestal - a plinth, a baluster's waist, a die carrying the digits on a yellow plaque, a capital - and
on top a yellow dial plate with a lit gnomon whose SHADOW swings round the dial down the course: `dial0` (the
start) morning, a long shadow to the left; `dial1` (the chute) shorter, up and left; `dial2` (the see-saw) up and
right; `dial3` (the colonnade) sunset, the dial's left rim red and a low sun beside it. The cheapest of the four
(-6 masks, -304 RAM, +137 LZ4) and a real time-keeper. **Not chosen**: the plate is 9 px tall at this size, so the
shadow's swing is a few pixels and reads less than the ivy does, and the sundial is any garden's object, the arch
this course's.

### C. `gate`: a little stone ARCHWAY (INSTALLED)

The course's own object in small, in its own stone: two 6 px piers and a head over a ROUND-headed opening (the
course's arches are square, so the clock's is a garden arch rather than a copy), a keystone at the crown, the
digits on a yellow plaque in the head (the window, framed yellow), and a coping in the course's yellow and green.
The right jamb faces the light and is a yellow line, which is what keeps the pier on a red wall and on the
Hercules' grey one. IVY climbs it as the park grows wilder:

- `gate0` (the start): bare stone;
- `gate1` (the chute): a sprig of ivy at the left pier's foot;
- `gate2` (the see-saw): ivy up the left pier and half the right, a yellow flower;
- `gate3` (the colonnade, the branch's goal): ivy over the head in flower, and a red PENNANT on a yellow staff on
  the coping - the far goal, which only the player who takes the branch sees.

The stone, plaque, keystone and coping are the face (geometry); the leaves and flowers are ink on stone already
drawn (no block, no mask of their own); the pennant and its staff are PAINT (thin parts, the guide's note).
**Reads:** on the black void (the colonnade) and on the start's floor it is plainly an arch on both cards. On the
two pillars it stands against red walls: the plaque, the coping, the opening and the yellow jamb carry it; the
left pier is the weakest part there, red on red (on the Hercules a grey checker on a grey checker, its black edge
and yellow lit edge separating it). The ivy is green on red on the CGA and only its texture and the yellow
flowers on the Hercules. **Why:** it is the course's subject, its variant says how far into the park the player
is (the owner's rule for DOWN), and it frees masks.

## The bytes (MEASURED: each concept compiled on the course, `BB_CACHE=0`, the kit's picture part, no song)

| concept | picture blocks | masks (of 256) | records | part in RAM | LZ4 / LZB | against `crystal` |
|---|---|---|---|---|---|---|
| `crystal` (the default) | 693 | 211 | 1,759 | 56,234 | 15,361 / 12,542 | - |
| `lamp` | 694 | 219 | 1,780 | 56,474 | 15,815 / 12,872 | +240 RAM, +8 masks, +454 LZ4 |
| **`gate`** (installed) | **695** | **207** | **1,784** | **56,290** | **15,692 / 12,859** | **+56 RAM, -4 masks, +331 LZ4** |
| `dial` | 680 | 205 | 1,763 | 55,930 | 15,498 / 12,625 | -304 RAM, -6 masks, +137 LZ4 |

The longest wholly-hidden run behind each clock (bound 16 gu) is 0, 0, 0, 0 for all four.

The shipped compile (`bbcourse.py -o`, the course with its song and demo) before and after the install: part
**57,087 -> 57,135 bytes** (+48), masks **211 -> 207** (of 256; 319 -> 310 before the ghost dither), blocks 693 ->
695, records 1,746 -> 1,770, LZ4 **15,892 -> 16,222** (+330; budget 18,825). The same three accepted warnings
(the two boost pads, the archway at line 59), no new refusal, visibility 0 hidden stretches over 0.5 s, the route
demo COMPLETE.

## Tool support (DONE)

1. `_clock_gate(p, x0, y0, tops, pos)` and its helper `_clock_gate_stone` after `_clock_bal` in
   `tools/bbcourse.py`, lifted from `_gate` / `_stone` in [clocks/frames.py](clocks/frames.py) (the `B.`
   prefixes dropped, the unused `cx`, `fx`, `fy` and `P` tidied); registered with
   `_clock_frames("gate", _clock_gate, (0, 1, 2, 3))`.
2. `"gate0"` - `"gate3"` at the end of `CLOCK_STYLES`.
3. SPEC.md 142.18.5.2: a bullet for ARCHWAY PARK's `gate`.
4. `park.bbc`'s four `clock` lines: `frame gate0` (start), `gate1` (chute), `gate2` (see-saw), `gate3`
   (colonnade).
5. Checked (MEASURED): the study's `_gate` and the tool's `_clock_gate` give identical pixels and geometry tops in
   48 cases (four poses; 2 and 3 digits; z4 0, 12 and 40; two cells); the course compiles (above);
   `BB_CACHE=0 bbcourse.py --selfcheck --only clockocc,clockdig,clockrule,clockvis --jobs 3` on the default
   list: ok, 65 checks, 0 FAIL - PARK's faces keyed at their cells, a ball behind each laid under it at 141
   positions (0 drawn over geometry, wholly hidden 0, 0, 0, 0 gu), a digit in the window on 99% of the route's
   frames on both cards, the clock rule met at both goals.

## What the owner decided

- **`lamp`** (2026-12-07): "I do like the arch, but it doesn't fit where I've put the clocks (mostly on their
  own little pillars)."  The `gate` frames stay in the tool for a course that wants them.
- Whether the colonnade's pennant stays (it is paint, a ball behind it draws over it).
