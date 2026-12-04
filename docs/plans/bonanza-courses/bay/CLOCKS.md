# BROADSIDE BAY: clock options (2026-12-04, for the owner to pick)

**INSTALLED (2026-12-04, the clock integration pass).** `keg0` - `keg3` are in `tools/bbcourse.py`
(`_clock_keg`; SPEC.md 141.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py) draws (every pixel
and top compared), and `bay.bbc` names them (`sketch.py --bbc --force`). MEASURED on the course as written
(`BB_CACHE=0`): ONE part; the 8-byte form **63,451** (as predicted below) **+ the song's 1,518 stored = 64,969,
55 under 65,024** - and the stock crystal's was 63,555 + 1,518 = **65,073, 49 OVER**: with the default clock
this course was TWO parts by SPEC.md 141.30.4.1's measure, and the keg is what brings it back to one. 889
blocks, 225 masks, LZ4 18,020 with the song; `--strict` clean; `--guide` with the route demo and the chest's run
passes on both cards. The paragraphs below were written before the install.

**PICKED: A, `keg`, a POWDER KEG whose fuse burns down the course. NOT YET INSTALLED.** Every
earlier course's pick went into `tools/bbcourse.py` (KEEP's `hour`, CASTLE's `bcn`, VAULT's
`chest`); this round's brief forbids an art step to change `tools/`, and a `clock ... frame`
names only a frame the tool draws (`CLOCK_STYLES`, SPEC.md 141.18.5.2). So `bay.bbc` still
ships the default `crystal` on its four clocks, and the keg is ready to go in: its frames are
[clocks/frames.py](clocks/frames.py)'s `_keg`, written against the tool's own `_ClockArt`, and
`sketch.py` names the four frames by itself the moment the tool has them (*Tool support*, below,
is the lift). Every number for the keg here is MEASURED on the course with
the keg installed IN PROCESS (`clockkit.install`), which is what the tool would do with it.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5); [../clockkit.py](../clockkit.py)
is the kit and CASTLE's and VAULT's studies the precedent. BAY's four clocks are the MINNOW
(start, (38, 31), on a tile of its own outboard of her sail), the GALLEON's poop (8, 36), the
COVE (13, 20, beside the X) and the WRECK (25, 48, on her stern, beside the chest). Their cells
are final ([BAY.md](../BAY.md) section 2) and none moved. `palette 2 ground 1`: the tool's
BLK (ink 0) is the night sea's dark BLUE on the CGA - every edge and the digits' default ink -
then light cyan, light red and white; on the Hercules 0 is black, cyan and red one grey
checker, white white.*

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `keg`, `bell`, `helm`), each cropped from the course's REAL compiled picture (its art in) with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept, the 8-byte identity form among them |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`sheet.py --help`; it gives the kit's palette 2 the blue ground) |

## What is behind each clock (LOOKED AT in the tool's picture)

| clock | stands on | behind its head |
|---|---|---|
| the Minnow (38, 31) | a tile of its own at deck height, outboard of the far rail | the night sea, the sail's white block to its left |
| the galleon (8, 36) | the poop's front-left corner | the sea; the poop's rail runs behind its foot |
| the cove (13, 20) | a tile of its own on the cove's east edge | the cove's white and cyan floor, the art's red trail to the X |
| the wreck (25, 48) | a tile of its own on her stern | the seabed's white and cyan floor, her ribs to the left |

Two stand against the sea and two against the island's and the seabed's chequer. So an object
that is all cyan or all white is lost at two of the four, and a blue edge is lost against the
sea at the other two. What reads at all four is RED with white and a blue line: the keg's
staves, the bell's metal, the wheel's rim.

## The options

### A. `keg`: a POWDER KEG, its fuse burning down (PICKED)

![the kegs in place, the column `keg`](clocks/overview-cga.png)

A gunpowder keg standing on the tile: red staves with two dotted seams, a white lit edge and a
dithered shade, two iron hoops, a lit lid with its bung, and its top hoop painted WHITE: that
band is the digits' field (no window; the digits are the sea's blue on it, black on the
Hercules). The course is a broadside, and its clock is the powder: **the FUSE burns down**,
which is the time running out, shown by what the clock does:

- `keg0` (the Minnow): a LONG fuse curling up off the bung, a first spark at its tip.
- `keg1` (the galleon): half the fuse left, the spark bigger.
- `keg2` (the cove, the X): a STUB, the spark flaring - the last chance.
- `keg3` (the wreck): the keg went down with the ship: no fuse, weed hanging off its staves,
  BUBBLES rising - the secret's own clock, under the sea.

The fuse, the sparks and the bubbles are PAINT (`put(..., "shadow")`): thin parts keyed as
geometry cut a mask in every block they cross (the guide's top note). The keg's body is the
face.

**Reads:** a barrel with a burning fuse is a bomb on any card; the fuse's length is the thing
one sees second, and the four are told apart at a glance (long curl, short curl, stub and
flare, bubbles). On the Hercules it is a grey keg with a white band, black digits, white
hoops' highlights and a white fuse; at the cove and the wreck, where the floor behind it is the
same grey checker, its blue-black outline and the white band carry it (LOOKED AT in
[clocks/overview-herc.png](clocks/overview-herc.png)). It is the tallest of the three (the digits sit at the
clocks' usual height, so the keg is about 30 px of barrel); at the cove it stands over the
start of the art's red trail, which still shows past it.

### B. `bell`: a SHIP'S BELL on a bracket

BAY.md section 9's proposal: a bell hung from an L-shaped bracket, the digits on its white
waist band; the bracket says where (a bell-rope at the Minnow, a lantern on the arm at the
galleon, two OARS crossed over it at the cove, weed-green with no rope at the wreck).

**Reads:** a bell at a glance, but the white band is most of a bell this small, so it reads
as a bell-shaped sign; and the crossed oars at the cove cut across the digits. It says WHERE
the player is, not that time runs out. It costs 152 bytes more than the crystal in the identity form (it takes 11 FEWER masks: one solid bell).

### C. `helm`: a SHIP'S WHEEL on a pedestal

The digits on the wheel's white hub, a red rim, eight spokes with handles (paint); the wheel
turns a little further at each clock and the wreck's has lost two handles.

**Reads:** the spokes are thin paint and break up into a starburst on both cards; the turn
between clocks is too small to see. It is the dearest: 7 masks MORE than the crystal.

## The bytes (MEASURED: each concept compiled on the course with all its art, no song)

| concept | picture blocks | occluder masks (of 256) | part in RAM | its 8-byte identity form (binds; of 65,024) | LZ4 / LZB | longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|
| `crystal` (the default; what the course ships) | 891 | 228 | 55,367 | 63,555 | 16,739 / 13,727 | 0, 0, 8, 9 |
| **`keg` (the pick)** | **889 (-2)** | **225 (-3)** | 55,269 (-98) | **63,451 (-104)** | 17,001 / 13,902 (**+262** / +175) | 0, 2, 14, 14 |
| `bell` | 921 (+30) | 217 (-11) | 55,573 (+206) | 63,707 (+152) | 17,251 / 14,147 (+512 / +420) | 0, 0, 0, 2 |
| `helm` | 917 (+26) | 235 (+7) | 55,925 (+558) | 64,115 (+560) | 17,368 / 14,234 (+629 / +507) | 0, 0, 0, 0 |

All four compile (every number with `BB_CACHE=0`: the tool's compile cache does not notice a scratch frame or a
changed `.bba`). The keg also compiles under `--strict`, in process with its frames installed: no warning, so no
hidden stretch of the ball over half a second either.

**The course both ways, with its song** (the `-o` compile's part and `--sizes`' LZ4; MEASURED for the crystal,
the keg's row the crystal's plus the keg's differences above): as it ships, the part **56,894** and **LZ4
17,758**; with the keg, the part about **56,796** and LZ4 about **18,020** (805 under the 90 s class's 18,825).
The identity form is taken without the song: **63,555** as it ships, **63,451** with the keg.
**The keg is CHEAPER than the crystal it replaces** in masks and in the 8-byte form, the two
numbers that bind this course: its barrel is one solid face, where the crystal's ball and stick
cut more occluder records. It costs some LZ4 (its paint is more detailed than the crystal's).
The wreck's and the cove's kegs have the longest hidden run, 14 of 16: a ball behind those two
tiles is hidden under a taller object than the crystal's ball.

## Rules each one keeps

- **G9, G10, G12**: no clock moved and no `digits` offset is used, so the digits' blocks are the
  crystal's and every window the guide measures is the same: the start's window holds clock 0;
  no two clocks in one window; the longest stretch with no clock in view 7.5 s / 5.2 s (CGA /
  Hercules) on the route and 11.8 s / 8.3 s on the chest's run (MEASURED with the course as it
  ships, `--guide`, BAY.md section 10).
- **G11**: no run touches a clock (the same).
- **No flat squares**: the keg's band is a hoop on a round barrel, bowed with it.
- **Something says where the player is**: the fuse, from a long one at the start to sunk at the
  secret's finish.

## Tool support (what installing the keg takes: the lead's serial pass)

`keg` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy from [clocks/frames.py](clocks/frames.py) the constants `_FUSE`, `FUSE_LEN` and `_SPARK` (rename
   them `_KEG_FUSE`, `_KEG_FUSE_LEN`, `_KEG_SPARK` for the flat namespace) and the function `_keg`, beside
   `_clock_chest`. Rename it `_clock_keg(p, x0, y0, tops, pos)`: drop its first parameter `B` and every
   `B.` prefix (`B._ClockArt`, `B._clock_top_shadow`, `B._ellipse`, `B.BLK` .. `B.WHT` are the module's
   own names) and its line `BLK, CYN, MAG, WHT = ...`. It needs `math`, which the module imports.
2. Register the four frames after it, as `hour` is:

       for _k in range(4):
           _CLOCK_DRAW["keg%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_keg(p, x0, y0, tops, q))(_k)

3. Add `"keg0", "keg1", "keg2", "keg3"` to the end of `CLOCK_STYLES`.
4. A paragraph in SPEC.md 141.18.5.2 beside `chest`: BROADSIDE BAY's POWDER KEG, the digits on its white
   top hoop, the fuse burning down (`keg0` long, `keg1` half, `keg2` a flaring stub, `keg3` sunk: weed and
   bubbles); the fuse, the sparks and the bubbles paint, the barrel the face; no `digits` offset.
5. Re-emit the course: `python3 docs/plans/bonanza-courses/bay/sketch.py --bbc --force` names the four
   frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--keg` forces them before that). The
   clock lines become `clock 38 31 frame keg0` .. `clock 25 48 frame keg3`; nothing else in the file moves.
6. Check, with `BB_CACHE=0`: the compile under `--strict`; `--guide` with the route demo and
   `measure.py --chest DIR`'s log; `--selfcheck --only clockocc,clockdig` on the default list (those two
   sections draw every shipped frame) and `--only clockvis,clockrule` with BAY. Expect the sizes in the
   table above (225 masks, identity 63,451).
