# MOUNT CINDER: clock options (2026-12-04, for the owner to pick)

**INSTALLED (2026-12-04, the clock integration pass, second round).** `cone0` - `cone2` are in `tools/bbcourse.py`
(`_clock_cone`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every pixel
and top compared, 2 and 3 digits at three heights), and `cindr.bbc` names them (`sketch.py --bbc --force`; only the
three `clock` lines moved). MEASURED on the course as written (`BB_CACHE=0`): ONE part, 54,451 bytes in RAM with the
song; the 8-byte form 60,042 + the song's 1,355 stored = **61,397, 3,627 under 65,024** (the stock crystal's
61,069); 930 blocks, 139 masks, 1,820 records; LZ4 17,854 with the song (+361 on the crystal's; 971 under the
90 s class's 18,825), exactly ART.md's "pick installed" row; `--strict` clean. `--guide` with the regenerated route
demo and the STONE run passes on both cards; the SLOW run is still refused on the CGA's G3 (8 columns panned on
the second thermal's ride: the refine's known red, CINDR.md section 10, which also has its CGA G12 at 15.3 s).
Visibility: 0 hidden stretches over 0.5 s on the route, the route demo, STONE and SLOW; 2 of 17 marks below (the
two foot pads, known). The paragraphs below were written before the install.

**THE PICK: `cone`, a little VOLCANO whose plume grows down the course (`cone0` - `cone2`). NOT YET
INSTALLED**, for the reason every course of this round gives: a clock's frame is code in `tools/bbcourse.py`
(`_CLOCK_DRAW`, `CLOCK_STYLES`) and an art step may not change the tool. The frames are
[clocks/frames.py](clocks/frames.py)'s `_cone`, written against the tool's own `_ClockArt`, and
[sketch.py](sketch.py) names them on the three `clock` lines **by itself** the moment the tool has them (its
`CLOCK_FRAMES` / `_frames()`). **Until then the course ships the tool's default `crystal`**, the cheapest of the
four in LZ4, which is the budget that binds on this course (the table). Every cone number below is MEASURED with
the frames installed in the compiling process (`clockkit.install`), which is what the tool would do.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5) and CINDR.md section 9 ("a smoking cone
that erupts as time runs out (the plume grows), or a lava hourglass"). The three clocks are the refine's and
none moved: the BEACH (22, 41, the start), the cracked LEDGE (28, 23, terrace 3, in view from the lava flow to
the rim) and the ISLET (42, 33, the finish). `palette 0 dim`: the tool's BLK (ink 0) is black, then dim green,
dim RED and BROWN, the brightest ink the course has; on the Hercules 0 black, green and red one grey checker,
brown white.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `bcn`, `hour`, `cone`), each cropped from the course's REAL compiled picture (the art in) with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]`; it gives the kit's palette 0 the dim inks) |

![the concepts in place, CGA](clocks/overview-cga.png)

![the concepts in place, Hercules](clocks/overview-herc.png)

## The options

### A. `bcn`: CASTLE CLIMB's beacon, a fire basket

No new code. The tool's `bcn0` - `bcn2` (embers, a small flame, a tall one) burn brown and red on this palette,
and a fire suits a volcano. **Not chosen**: it is CASTLE's own object, it says "castle wall" before it says
"mountain", and it is the dearest in masks (+5).

### B. `hour`: the tool's hourglass, the "lava hourglass" of the brief

No new code. `hourp`, `hourk` (`ink white`), `hourc` (`ink white`): the sand runs out down the course, brown sand
in green glass. **Not chosen**: it is KEEP's object (its lock, key and crown finials are KEEP's story, not this
one's), and it is the dearest in LZ4 (+551), which is the budget that binds here.

### C. `cone`: a little VOLCANO, its plume growing (THE PICK)

A cinder cone of red rock on the tile, flaring at its foot, its shaded right flank black and its lit left edge
flecked bright; the digits sit on a breach of glowing LAVA (brown on the CGA, white on the Hercules) across its
upper flank, under a rounded crater cap. Down the course the mountain gets angrier, which is the course's own
story (the ball goes down the throat and the mountain throws it out):

- `cone0` (the beach, the start): a CURL of ash out of the crater, lava just showing under the breach;
- `cone1` (the ledge): a COLUMN of ash (bright and black, so it reads on any ground), the crater's mouth glowing,
  lava running a third of the way down;
- `cone2` (the islet, the finish): ERUPTING, a fountain of lava over the crater and bombs flying, two broad
  streams down to its foot.

The ash, the fountain and the bombs are PAINT (thin parts, the guide's note). **Reads:** a volcano on both cards
at this size, because of the black flank (on the Hercules the red is the same grey checker as the ground, and
the crystal vanishes into it at the ledge and the islet; the cone does not). The three poses are told apart by
the plume, the first thing one sees above the digits. The cone is 33 px wide at its foot and frees 3 masks.

## The bytes (MEASURED: each concept compiled on the course with its art, no song)

| concept | picture blocks | masks (of 256) | records | part in RAM | LZ4 / LZB | against `crystal` |
|---|---|---|---|---|---|---|
| `crystal` (the refine's; the interim, shipped) | 916 | 142 | 1,801 | 52,842 | 16,412 / 13,357 | - |
| `bcn` | 922 (+6) | 147 (+5) | 1,812 | 53,064 (+222) | 16,760 / 13,679 | +222 RAM, +5 masks, +348 LZ4 |
| `hour` | 934 (+18) | 146 (+4) | 1,817 | 53,266 (+424) | 16,963 / 13,802 | +424 RAM, +4 masks, +551 LZ4 |
| **`cone`** (the pick) | **930 (+14)** | **139 (-3)** | **1,820** | **53,088 (+246)** | **16,773 / 13,642** | **+246 RAM, -3 masks, +361 LZ4** |

The longest wholly-hidden run behind each clock (bound 16 gu): crystal 0, 2, 8; bcn 0, 3, 12; hour 0, 0, 6;
cone 1, 9, 9. All inside the bound.

"Costs no more than the stock one": the cone costs about what the castle's beacon does (+13 LZ4 and +24 RAM over
it) and frees 8 masks against it. Against the crystal it spends 361 bytes of LZ4, which is why the crystal is the
interim: LZ4 is this course's tightest budget (ART.md has the room left both ways). The owner chooses which the
bytes buy.

## Tool support (what installing the cone takes: the lead's serial pass)

A frame costs no guest byte: it is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy `_cone` from [clocks/frames.py](clocks/frames.py) beside `_clock_chest` as
   `_clock_cone(p, x0, y0, tops, pos)`: drop its first parameter `B`, every `B.` prefix (`B._ClockArt`,
   `B._ellipse`, `B.BLK` .. `B.WHT` are the module's own) and its line `BLK, GRN, RED, GLO = ...`, and write
   `MAG` where it says `RED` (index 2), `WHT` where it says `GLO` (index 3) and `CYN` for `GRN` (unused). It needs
   `math`, which the module imports.
2. Register the frames after it:

       for _k in range(3):
           _CLOCK_DRAW["cone%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_cone(p, x0, y0, tops, q))(_k)

3. Add `"cone0", "cone1", "cone2"` to the end of `CLOCK_STYLES`.
4. A paragraph in SPEC.md 142.18.5.2 beside `chest`: MOUNT CINDER's VOLCANO, a cinder cone of red rock with a
   black shaded flank, the digits on a breach of glowing lava across its upper flank under a rounded crater cap;
   the ash, the lava fountain and the bombs paint; `cone0` a curl of ash, `cone1` a column of ash and a glowing
   crater, `cone2` erupting (a fountain, two streams to the foot, bombs); no `digits` offset.
5. Re-emit the course: `python3 docs/plans/bonanza-courses/cindr/sketch.py --bbc --force` names the three frames
   BY ITSELF once `CLOCK_STYLES` has them. The clock lines become `clock 22 41 frame cone0`, `clock 28 23 frame
   cone1`, `clock 42 33 frame cone2`; nothing else in the file moves.
6. Check, with `BB_CACHE=0`: the compile under `--strict`; `--guide` with the route demo and the STONE log
   (each alone; SLOW's CGA G3 is the refine's known red), both cards; `art.py --check --log ...` (the
   visibility audit on each recorded run); `--selfcheck --only clockocc,clockdig` on the default list (those draw
   every shipped frame) and `--only clockvis,clockrule` with CINDR. Expect ART.md's "cone installed" sizes.
