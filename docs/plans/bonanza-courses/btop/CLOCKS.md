# THE BIG TOP: clock options (2026-12-04, for the owner to pick)

**INSTALLED (2026-12-04, the clock integration pass).** `drum0` - `drum3` are in `tools/bbcourse.py`
(`_clock_drum`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every
pixel and top compared), and `btop.bbc` names them in place of the interim `ball` (`sketch.py --bbc --force`).
MEASURED on the course as written (`BB_CACHE=0`): ONE part, 56,799 bytes in RAM with the song (ART.md's
"about 56,807"); the 8-byte form 62,733 + the song's 1,231 stored = **63,964, 1,060 under 65,024**; 940 blocks,
**224** masks, 1,928 records, LZ4 **18,358** with the song (467 under 18,825); `--strict` clean; `--guide` with
the route demo and both branch runs passes on both cards; visibility unchanged (below). The paragraphs below
were written before the install.

**THE PICK: `drum`, a circus BASS DRUM whose drumroll builds down the programme (`drum0` - `drum3`). NOT YET
INSTALLED**, for the reason every course of this round gives: a clock's frame is code in `tools/bbcourse.py`
(`_CLOCK_DRAW`, `CLOCK_STYLES`) and an art step may not change the tool. The frames are
[clocks/frames.py](clocks/frames.py)'s `_drum`, written against the tool's own `_ClockArt`, and
[sketch.py](sketch.py) names them on the four `clock` lines **by itself** the moment the tool has them (its
`CLOCK_FRAMES` / `_frames()`). **Until then the course ships the tool's own `ball`, not `crystal`**: on this
palette LITTLE HOP's rubber ball is a red-and-white circus ball (a seal's), it reads better than the crystal on
the Hercules, and it is cheaper than the crystal in RAM and masks (the table). Every drum number below is
MEASURED with the frames installed in the compiling process (`clockkit.install`), which is what the tool would do.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5) and BTOP.md section 9 ("a circus drum on a
stand, the digits across its skin; or a ringmaster's top hat"). The four clocks are the refine's and none moved:
the CANNON (35, 30, the start), the TOP STAGE (31, 6), the HIGH PLATFORM (8, 6, the tightrope's mouth) and the
CENTRE RING (22, 26, on a post beside the drum, the finish). `palette 2 ground 1`: the tool's BLK (ink 0) is the
tent's dark BLUE on the CGA, then light cyan, light red and white; on the Hercules 0 black, cyan and red one grey
checker, white white.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `ball`, `drum`, `hat`), each cropped from the course's REAL compiled picture with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]`; it gives the kit's palette 2 the blue ground) |

![the concepts in place, CGA](clocks/overview-cga.png)

![the concepts in place, Hercules](clocks/overview-herc.png)

## The options

### A. `ball`: the tool's own rubber ball, which here is a CIRCUS BALL

No new code. LITTLE HOP's `ball` (SPEC.md 142.18.5.2) draws colour 2 above and below a broad white band, the
digits on the band: on this palette that is a red-and-white striped ball, caught mid-bounce over its shadow -
the ball a seal balances. Reads on both cards (black digits on white on the Hercules, where the crystal's sit on
the grey checker). **It does nothing down the course**: the same ball four times. Shipped today as the interim.

### B. `drum`: a circus BASS DRUM, its drumroll building (THE PICK)

A bass drum lying across on a splayed stand: a red shell laced with the white zig-zag of its cords above and
below a white band that carries the digits, a lit white head at its near end, the far hoop in shade. The stand's
legs, the mallet, the beat marks, the cymbal and the stars are PAINT (thin parts, the guide's note). **The band
plays the act in**, which is what a circus band does before the big trick, and what the clock does as the time
runs:

- `drum0` (the cannon, the start): at rest, the mallet lying across the drum's top;
- `drum1` (the top stage): the mallet RAISED over its far end;
- `drum2` (the high platform, the tightrope's mouth): STRIKING, beat marks off the head - the drumroll before
  the tightrope, the course's hush (SONG.md's C section is the same moment);
- `drum3` (the centre ring, the finish): TA-DA, a cymbal over it and a burst of stars.

**Reads:** a drum at this size and on both cards; the zig-zag is the circus. The poses are told apart by the
mallet, which is the detail one finds second. Its outline is a lying capsule 32 x 26 px, smaller than the crystal
on its post - which is why it frees 9 masks.

### C. `hat`: a ringmaster's TOP HAT, a rabbit coming out

A red top hat on its brim, its white band the digits' field; a rabbit's ears rise out of it down the course
(`hat0` nothing, `hat1` tips, `hat2` ears, `hat3` ears and a sparkling wand). **Not chosen**: a tall red block
reads as a tin can before it reads as a hat, the ears are too small to carry the story, and it is the dearest
(+3 masks, +310 LZ4) - this course has 23 masks and about 1 KB of LZ4 to spare.

## The bytes (MEASURED: each concept compiled on the course before the art, no song)

| concept | picture blocks | masks (of 256) | records | part in RAM | LZ4 / LZB | against `crystal` |
|---|---|---|---|---|---|---|
| `crystal` (the refine's) | 894 | 233 | 1,928 | 54,983 | 16,792 / 13,727 | - |
| `ball` (the interim, shipped) | 887 (-7) | 230 (-3) | 1,937 | 54,857 (-126) | 16,825 / 13,757 | -126 RAM, -3 masks, +33 LZ4 |
| **`drum`** (the pick) | **904 (+10)** | **224 (-9)** | **1,928** | **54,977 (-6)** | **16,957 / 13,870** | **-6 RAM, -9 masks, +165 LZ4** |
| `hat` | 905 (+11) | 236 (+3) | 1,948 | 55,289 (+306) | 17,102 / 13,962 | +306 RAM, +3 masks, +310 LZ4 |

The longest wholly-hidden run behind each clock is 0 gu at all four, in every concept (bound 16). "Costs no
more than the stock one": the drum is level with the crystal in RAM and frees 9 of the course's scarcest
resource, the masks; it costs 165 bytes of LZ4 (the shell's zig-zag is detail). The ball is the cheaper by every
measure but LZ4 (+33) and does nothing; the owner chooses which the bytes buy.

The numbers with the art in, both ways, are [ART.md](ART.md)'s and BTOP.md section 10's.

## Tool support (what installing the drum takes: the lead's serial pass)

A frame costs no guest byte: it is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy `_drum` from [clocks/frames.py](clocks/frames.py) beside `_clock_chest` as
   `_clock_drum(p, x0, y0, tops, pos)`: drop its first parameter `B`, every `B.` prefix (`B._ClockArt`,
   `B._ellipse`, `B.BLK` .. `B.WHT` are the module's own) and its line `BLK, CYN, RED, WHT = ...`, and write
   `MAG` where it says `RED` (index 2). It needs `math`, which the module imports.
2. Register the frames after it:

       for _k in range(4):
           _CLOCK_DRAW["drum%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_drum(p, x0, y0, tops, q))(_k)

3. Add `"drum0", "drum1", "drum2", "drum3"` to the end of `CLOCK_STYLES`.
4. A paragraph in SPEC.md 142.18.5.2 beside `chest`: THE BIG TOP's BASS DRUM, lying across on a splayed stand,
   the digits on the white band between the shell's zig-zag cords; the stand, the mallet, the beat marks, the
   cymbal and the stars paint; `drum0` at rest, `drum1` the mallet raised, `drum2` striking, `drum3` a cymbal
   and stars; no `digits` offset.
5. Re-emit the course: `python3 docs/plans/bonanza-courses/btop/sketch.py --bbc --force` names the four frames
   BY ITSELF once `CLOCK_STYLES` has them. The clock lines become `clock 35 30 frame drum0` .. `clock 22 26
   frame drum3`; nothing else in the file moves.
6. Check, with `BB_CACHE=0`: the compile under `--strict`; `--guide` with the route demo and `measure.py --runs
   DIR`'s two logs, both cards; `--selfcheck --only clockocc,clockdig` on the default list (those draw every
   shipped frame) and `--only clockvis,clockrule` with BTOP. Expect ART.md's "drum installed" sizes.
