# THE ALCHEMIST'S SCALES: clock options (2026-12-05)

**THE PICK: `bal`, a little BALANCE whose lead pan sinks as time runs out (`bal0` - `bal3`). INSTALLED** in
`tools/bbcourse.py` (`_clock_bal`, registered with `_clock_frames("bal", ...)`; the names at the end of
`CLOCK_STYLES`; SPEC.md 141.18.5.2's last list). Unlike the thirteen courses before it, ALCH's art stage lifted its
own pick into the tool, by the lead's instruction: the other thirteen's frames were already in. [sketch.py](sketch.py)
names the four frames on the `clock` lines (its `CLOCK_FRAMES` / `_frames()`, which fall back to the default
`crystal` under a tool without them). The lifted `_clock_bal` draws exactly what
[clocks/frames.py](clocks/frames.py)'s `_bal` draws: pixels and geometry tops identical in 48 cases (the four poses;
2 and 3 digits; z4 0, 12 and 40; two cells). The shipped game does not move: every file `bbcourse.py -o` writes
for the Makefile's default `BZ_COURSES`, the pathway and the title (35 files, and the `.bz-crs` stamp) is
byte-identical before and after the lift (MEASURED, `cmp`), and the two compile logs are identical.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5) and ALCH.md section 9 ("an hourglass is
KEEP's; this place suits an ALEMBIC that distils as time runs out, or a balance whose pans tip"). The four clocks
are the refine's and none moved: the CIRCLE (28, 29, the start), the dome's GALLERY (19, 16), the CELLAR (46, 27,
the secret finish's own) and the STONE's dais (40, 48, the main finish). `palette 1 dim`: the tool's BLK (ink 0) is
black, then dim CYAN, dim MAGENTA and light GREY, the brightest ink the course has; on the Hercules 0 black, cyan and
magenta one grey checker, grey white.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `hour`, `alem`, `bal`), each cropped from the course's REAL compiled picture (before the art went in) with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows, in the course's file order (circle, gallery, cellar, Stone) |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]`; it gives the kit's palette 1 the dim inks). `clockkit.install` puts the study's `bal` over the tool's of the same name in its own process; the two draw the same pixels (below) |

![the concepts in place, CGA](clocks/overview-cga.png)

![the concepts in place, Hercules](clocks/overview-herc.png)

![every frame on a block, CGA over Hercules](clocks/frames.png)

## The options

### A. `hour`: the tool's hourglass (KEEP's)

No new code: `hourp`, `hourk`, `hourc`, `hourc` (the last three `ink white`). **Not chosen**: the brief rules it
out (it is KEEP's object, and its lock, key and crown finials are KEEP's story), and it is the dearest of the four
in everything: +647 LZ4, +5 masks, +514 RAM against the crystal.

### B. `alem`: an ALEMBIC on a brazier

A round glass cucurbit on an iron fire-box, the digits on a paper LABEL on its belly, a still-head on its neck and a
beak running down to a little receiver flask on the tile. The elixir (dark magenta) boils off down the course and
fills the receiver: `alem0` (the circle) the cucurbit full, one drop at the beak; `alem1` (the gallery) two thirds,
drops falling; `alem2` (the Stone) a third, the receiver full, vapour over the head; `alem3` (the cellar) the
receiver holds GOLD and sparkles. **Not chosen**, though it is the solidest silhouette on both cards and costs about
what the balance does (+284 LZ4, -6 masks, -48 RAM): it says "laboratory", and the balance says THIS course. Its
level changes are small at this size (a few rows of the bulb under the label), so the time running out reads less
than the balance's tilt does.

### C. `bal`: a little BALANCE (THE PICK)

The course's own Great Scales in small: a brass standard on a round foot, the digits on a white window in its
bevelled plate (white so the Hercules reads them: a cyan window is a grey checker there), a pivot boss on top, and
a BEAM with two PANS on chains, a black LEAD weight in the left pan. As time runs out the lead wins:

- `bal0` (the circle, the start): the beam LEVEL;
- `bal1` (the gallery): tipping, the lead pan 3 px down;
- `bal2` (the Stone, the main finish): tipped, the lead pan 6 px down;
- `bal3` (the cellar, the secret finish): the other way, the right pan HEAPED WITH GOLD and down, sparkles over it -
  lead into gold, the gold outweighing the lead. Only the player who finds the cellar sees it.

The foot, the standard, the plate and the boss are the face (geometry); the beam, the chains, the pans and what is
in them are PAINT (thin parts, the guide's note). **Reads:** a balance on both cards; the beam and pans stand off a
dark void as white lines edged black, and the plate's white window carries the digits on the Hercules. On the
Stone's dais the left pan sits over the goal's dark checker and is the weakest of the sixteen crops. Its geometry is
the narrowest of the four (24 px across, 18 blocks), so it frees the most masks (8) and hides the least behind it.

## The bytes (MEASURED: each concept compiled on the course without its art, no song)

| concept | picture blocks | masks (of 256) | records | part in RAM | LZ4 / LZB | against `crystal` |
|---|---|---|---|---|---|---|
| `crystal` (the refine's) | 948 | 230 | 1,447 | 52,423 | 16,927 / 14,040 | - |
| `hour` | 973 (+25) | 235 (+5) | 1,452 | 52,937 (+514) | 17,574 / 14,562 | +514 RAM, +5 masks, +647 LZ4 |
| `alem` | 950 (+2) | 224 (-6) | 1,457 | 52,375 (-48) | 17,211 / 14,313 | -48 RAM, -6 masks, +284 LZ4 |
| **`bal`** (the pick) | **966 (+18)** | **222 (-8)** | **1,447** | **52,567 (+144)** | **17,209 / 14,262** | **+144 RAM, -8 masks, +282 LZ4** |

The longest wholly-hidden run behind each clock (bound 16 gu), circle, gallery, cellar, Stone: crystal 0, 0, 0, 8;
hour 0, 0, 0, 6; alem 0, 0, 0, 8; bal 0, 0, 0, 2. All inside the bound.

The balance spends 282 bytes of LZ4 and 144 of RAM against the crystal, and frees 8 masks, which matters here: the
refine left 26 masks of 256, and the balance leaves 34. ART.md has the whole course's room.

## Tool support (DONE, this stage)

1. `_clock_bal(p, x0, y0, tops, pos)` and its helper `_clock_bal_paint` after `_clock_cone` in `tools/bbcourse.py`,
   lifted from `_bal` in [clocks/frames.py](clocks/frames.py): the `B.` prefixes dropped, `BAL_TILT` renamed
   `_BAL_TILT`, `_paint` `_clock_bal_paint`, the unused `kx` and the local `L` (now `arm`) tidied; registered with
   `_clock_frames("bal", _clock_bal, (0, 1, 2, 3))`.
2. `"bal0", "bal1", "bal2", "bal3"` at the end of `CLOCK_STYLES`.
3. SPEC.md 141.18.5.2: a bullet for THE ALCHEMIST'S SCALES' `bal`; "thirteen" became "fourteen".
4. The course re-emitted (`sketch.py --bbc --force`): `clock 28 29 frame bal0`, `clock 19 16 frame bal1`,
   `clock 46 27 frame bal3`, `clock 40 48 frame bal2`.
5. Checked (MEASURED, `BB_CACHE=0`): the 48-case equality above; the default list's 35 outputs `cmp`-identical
   before and after; `--selfcheck --only courses,clockocc,clockdig,clockrule,clockvis --jobs 2` on BZ_COURSES plus
   BZ_TESTCRS (ART.md has the count); the course itself under `--strict`, `--guide` and the visibility audit (ART.md).
