# HEDGEHOP GARDENS: clock options (2026-12-04, for the owner to pick)

**INSTALLED (2026-12-04, the clock integration pass).** `rose0` - `rose3` are in `tools/bbcourse.py`
(`_clock_rose`, its label through the shared `_clock_label`; SPEC.md 141.18.5.2), drawing exactly what
[clocks/frames.py](clocks/frames.py) draws (every pixel and top compared), and `hedge.bbc` names them
(`sketch.py --bbc --force`). MEASURED on the course as written (`BB_CACHE=0`): ONE part, 55,985 bytes in RAM with
the song; the 8-byte form 63,343 + the song's 1,129 stored = **64,472, 552 under 65,024** (the stock crystal's
64,520); 771 blocks, 167 masks, 2,226 records, LZ4 15,858 with the song (+119 on the crystal's); `--strict`
clean; `--guide` with the route demo and the GOLD run passes on both cards; visibility 0 hidden stretches on
every run. The paragraphs below were written before the install.

**PICKED: A, `rose`, a STANDARD ROSE in a terracotta pot whose roses fall down the course. NOT YET
INSTALLED.** A clock frame is code in `tools/bbcourse.py` (`_CLOCK_DRAW`, `CLOCK_STYLES`), which this
round's art step may not change, and a `clock ... frame` names only a frame the tool draws (SPEC.md
141.18.5.2). So `hedge.bbc` still ships the default `crystal` on its four clocks, and the rose is ready to
go in: its frames are [clocks/frames.py](clocks/frames.py)'s `_rose`, written against the tool's own
`_ClockArt`, and `sketch.py` names the four frames by itself the moment the tool has them (*Tool support*,
below, is the lift). Every number for the rose here is MEASURED on the course with the rose installed IN
PROCESS (`clockkit.install`), which is what the tool would do with it.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5); [../clockkit.py](../clockkit.py) is
the kit and BAY's, KEEP's and VAULT's studies the precedent. HEDGE's four clocks are the GATE terrace
(39, 34, the start), the KNOT's south corner (24, 43, a tile of its own), the POND's north corner (11, 30)
and the LOWER LAWN under the gazebo (18, 15). Their cells are final ([HEDGE.md](../HEDGE.md) section 2)
and none moved. `palette 0 ground 1`: the tool's BLK (ink 0) is the void's dark BLUE on the CGA - every
edge and the digits' default ink - then light green, light red and yellow; on the Hercules 0 is black,
green and red one grey checker, yellow white.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `rose`), each cropped from the course's REAL compiled picture (its art in) with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame of all three concepts on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/crystal.txt`, `clocks/rose.txt` | the compile's sizes for that concept, the 8-byte identity form among them |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`sheet.py --help`; it gives the kit's palette 0 the blue ground) |

## What decides it here: BYTES

**This course's binding number is its ONE part's 8-byte identity form WITH the song** (SPEC.md
141.30.4.1: one part only while both the 4-byte and the 8-byte forms fit 65,024; past it the course is
TWO parts, which HEDGE.md section 10 promises it is not). MEASURED: the course before the art is
**63,087** in that form without the song, and the song adds **1,146** (the `-o` part, 55,729, less the
play compile's, 54,583), so **64,233 of 65,024: 791 bytes for every piece of art and the clock together**.
The refine's sheet quoted 9,295 to spare; that was the 4-byte part, which does not bind. So a clock that
costs more than the crystal is a clock that takes the course's last room, and the study was decided by
that as much as by the look.

## What is behind each clock (LOOKED AT in the tool's picture)

| clock | stands on | behind its head |
|---|---|---|
| the gate (39, 34) | the terrace's back corner | the lower garden's yellow and green chequer, the red yew wall's face |
| the knot (24, 43) | a tile of its own at the knot's south corner | the knot's hedges (green on green) and the lawn's chequer |
| the pond (11, 30) | the pond's north corner, by the stones' end | the promenade's chequer and the yew wall |
| the lawn (18, 15) | the lower lawn's east end | the ha-ha's red face and the yew, a guard rail |

All four stand against the chequer of yellow and green. So a head that is all green or all yellow is
half lost, and the crystal's GREEN ball with BLUE digits is the worst of it on the Hercules: green is
the same grey checker as the lawn's green tiles behind it, and the blue digits are black on that
checker - LOOKED AT in [clocks/overview-herc.png](clocks/overview-herc.png), the crystal's "47" is barely
there at all four places. What reads at all four is a YELLOW field (white on the Hercules) with a blue
edge round it, which is what the rose's label is.

## The options

### A. `rose`: a STANDARD ROSE in a pot, its roses falling (PICKED)

![the crystal and the rose in place](clocks/overview-cga.png)

A standard rose - a clipped round head of leaves on a straight stem, the thing every formal garden
stands in pots along its walks - in a terracotta pot on the tile. The digits are on a YELLOW LABEL
across the head (a plant label, blue-edged; no window). Round the label are the ROSES, red with a
yellow heart and a blue ring, and **the roses fall** - the time running out, shown by what the clock
does, in the garden's own voice:

- `rose0` (the gate): in full bloom, six roses round the label.
- `rose1` (the knot): four roses, two petals on the tile.
- `rose2` (the pond): two roses, a scatter of petals round the pot.
- `rose3` (the lawn, under the gazebo): bare, no rose left, the petals in a ring round the pot.

It is drawn **in the crystal's own silhouette**: the head is the crystal's ball (the same ellipse round
the digits' blocks), the stem its post, the pot its plinth. That is deliberate and it is why the rose is
CHEAPER than the crystal: the first draw, a rose bush over a tall garden urn (the urn's rim the digits'
band, the bush on top of it), was handsome and cost about **700 bytes more than the crystal** in the
binding form (MEASURED on the course with all the first-draft art: blocks +25, masks +7, records +22) -
nearly all of the course's room. The petals on the tile are PAINT; the head, the stem and the pot are
the face.

**Reads:** a little tree in a pot with a sign in it, roses round the sign. The label is the most
legible digits field the course has had: on the Hercules it is black on white where the crystal's is
black on grey (LOOKED AT). The roses are small (5 x 4 px) and on the Hercules they are grey with a white
heart, so the falling reads best on the CGA; the bare `rose3` against the full `rose0` is plain on both.

### B. `dial`: a SUNDIAL on a baluster

The digits on the front of a yellow dial plate on a turned stone post, a red gnomon standing on the
plate's back half, and its SHADOW swinging round the back and lengthening from morning (the gate) to
evening (the lawn, where the first star is out over it). HEDGE.md section 9's first idea.

**Reads:** drawn ([clocks/frames.png](clocks/frames.png)), NOT compiled. The plate has to be wide for the
digits, so the digits fill it and the shadow has a strip four px deep behind them: the thing that moves
is the thing nobody sees. It reads as a yellow sign on a post. Its plate and baluster are wider than the
crystal's ball and post, so it would cost blocks the course has not got.

### C. `puff`: a DANDELION CLOCK in the urn

The English garden's own clock - a dandelion head is blown to tell the hour - growing out of the first
draft's urn, the digits on the urn's rim; the seeds are blown away down the course (full, half, a few,
a bare head), the blown seeds drifting off to the right as paint.

**Reads:** drawn, NOT compiled. The seeds are single pixels and the head is a dotted ring: on the
Hercules it is a few white dots. And it sits on the urn, which is the first draft's 700 bytes. A weed
is the wrong plant for a formal garden besides.

## The bytes (MEASURED: each concept compiled on the course with its art, no song; `BB_CACHE=0`)

| concept | picture blocks | occluder masks (of 256) | part in RAM | its 8-byte identity form (no song; of 65,024) | ...with the song | LZ4 / LZB | longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| `crystal` (the default; what the course ships) | 773 | 168 | 54,887 | 63,391 | **64,537** (487 under) | 14,933 / 12,199 | 0, 8, 8, 8 |
| **`rose` (the pick)** | **771 (-2)** | **167 (-1)** | 54,837 (-50) | **63,343 (-48)** | **64,489** (535 under) | 15,052 / 12,325 (+119 / +126) | 0, 8, 8, 6 |
| `rose`, the first draw (bush over an urn) | +25 | +7 | | about +700 | | | |
| `dial`, `puff` | not compiled (above) | | | | | | |

The "with the song" column is the identity form plus the song's 1,146 bytes (above): arithmetic on two
measured numbers. **The rose is cheaper than the crystal it replaces** in blocks, masks and the binding
form; it costs 119 bytes of LZ4 (its leaves are more detailed than the crystal's dither). Its hidden runs
are the crystal's or shorter.

## Rules each one keeps

- **G9, G10, G12**: no clock moved and no `digits` offset is used, so the digits' blocks are the
  crystal's and every window the guide measures is the same: the start's window holds clock 0; no two
  clocks in one window; the longest stretch with no clock in view as HEDGE.md section 10 gives it.
- **G11**: no run touches a clock (the same).
- **No flat squares**: the label is a plant label set in a round head, not a panel on a post.
- **Something says where the player is**: the roses, six at the gate and none at the gazebo.

## Tool support (what installing the rose takes: the lead's serial pass)

`rose` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy from [clocks/frames.py](clocks/frames.py) the constants `_BLOOMS`, `ROSE_N` and `_FALLEN` (rename
   them `_ROSE_BLOOMS`, `_ROSE_N`, `_ROSE_FALLEN` for the flat namespace) and the function `_rose`, beside
   `_clock_chest`. Rename it `_clock_rose(p, x0, y0, tops, pos)`: drop its first parameter `B` and every
   `B.` prefix (`B._ClockArt`, `B._clock_top_shadow`, `B.BLK` .. `B.WHT` are the module's own names) and
   its line `BLK, CYN, MAG, WHT = ...`. (`_urn`, `_puff` and `_dial` are the study's other concepts and are
   NOT lifted.)
2. Register the four frames after it, as `hour` is:

       for _k in range(4):
           _CLOCK_DRAW["rose%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_rose(p, x0, y0, tops, q))(_k)

3. Add `"rose0", "rose1", "rose2", "rose3"` to the end of `CLOCK_STYLES`.
4. A paragraph in SPEC.md 141.18.5.2 beside `chest`: HEDGEHOP GARDENS' STANDARD ROSE, in palette 0's inks
   by index under `ground 1` (the tool's black is that course's dark blue on the CGA, its cyan green, its
   magenta red and its white yellow): a clipped round head on a stem in a terracotta pot, in the crystal's
   own silhouette, the digits on a yellow label across the head (no window); roses round the label that
   fall down the course (`rose0` six, `rose1` four, `rose2` two, `rose3` none), the fallen petals paint on
   the tile; no `digits` offset. MEASURED on HEDGE against the default frame (its art, no song): blocks
   773 -> 771, masks 168 -> 167, RAM -50, the 8-byte form -48, LZ4 +119; the runs 0, 8, 8, 8 -> 0, 8, 8, 6.
5. Re-emit the course: `python3 docs/plans/bonanza-courses/hedge/sketch.py --bbc --force` names the four
   frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--rose` forces them before that). The
   clock lines become `clock 39 34 frame rose0` .. `clock 18 15 frame rose3` (their comments say how many
   roses); nothing else in the file moves.
6. Check, with `BB_CACHE=0`: the compile under `--strict` (still ONE part: the 8-byte form with the song
   about 64,489); `--guide` with the route demo and `measure.py --gold DIR`'s log; `--selfcheck --only
   clockocc,clockdig` on the default list (those two sections draw every shipped frame) and `--only
   clockvis,clockrule` with HEDGE.
