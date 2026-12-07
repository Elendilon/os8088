# GLACIER REGATTA: clock options (2026-12-04, for the owner to pick)

**THE PICK: `regatta`** - three ICE YACHTS whose sails fill down the course (`sail0`, `sail1`, `sail2`) and the
LIGHTHOUSE'S LAMP at the finish (`light3`). **INSTALLED (2026-12-04, the clock integration pass)**: the four
frames are in `tools/bbcourse.py` (`_clock_sail`, `_clock_light`; SPEC.md 142.18.5.2), drawing exactly what
[clocks/frames.py](clocks/frames.py) draws (every pixel and top compared), and `regat.bbc` names them
(`sketch.py --bbc --force`). MEASURED on the course as written (`BB_CACHE=0`): **ONE part, the 8-byte form
62,905 + the song's 1,467 stored = 64,372, 652 under 65,024**; 963 blocks, 129 masks, 1,722 records, LZ4
16,251 with the song; `--strict` clean; `--guide` with the route demo passes on both cards; visibility 0 of 7
marks below, 0 hidden stretches on the route and the recorded demo. Every number below was taken BEFORE the
install with the frames installed in the compiling process (`clockkit.install`), and the install met them.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5) and the method KEEP's
([keep/CLOCKS.md](../keep/CLOCKS.md)) through [../clockkit.py](../clockkit.py). REGAT's four clocks are the
JETTY (6, 10, the start), the LAKE's shore (21, 28), the BEACH (52, 32) and the LIGHTHOUSE's lamp (35, 9, the
tower's top, the finish); their cells are the refine's ([REGAT.md](../REGAT.md) section 2) and none moved.*

## The inks: `palette 1 ground 1`

The ground register is 1, so the tool's ink 0 (`BLK`: every edge, and the digits' default ink) is the lake's
dark BLUE on the CGA and black on the Hercules; 1 cyan, 2 magenta, 3 white (cyan and magenta one grey checker
on the Hercules). Digits sit on WHITE in every frame of the pick: blue on white on the CGA, black on white on
the Hercules. (The crystal's cyan face is the weak one here: on the Hercules its digits sit on the grey
checker - see the `crystal` column below.)

## How to look at them

| file | what |
|---|---|
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a row a position, a column a concept (`crystal`, `sail`, `light`, `regatta`), each cropped from the course's REAL compiled picture (the art in it) with "47" in the digits' blocks |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`BB_CACHE=0 python3 sheet.py [CONCEPT ...]`: the compile cache keys neither scratch frames nor `.bba` files, so without it a re-run returns the last picture) |

![the four concepts in place, CGA](clocks/overview-cga.png)

## The options

### A. `sail`: an ICE YACHT, the digits on its mainsail

The course's one idea is ICE + WIND = SAILING, so its clock is a yacht: a hull on the tile (paint, clipped to
the tile's top), a mast and a boom (paint: thin parts are paint, the guide's note), and a white mainsail whose
middle carries the digits - no window, the sail is the field, and a triangle is not a flat square. A magenta
racing band under the head, a pennant at the masthead. **The WIND fills it down the course**, which is where
the player is in the race:

- `sail0` (jetty, the start): SLACK - moored, the sail hangs straight with its folds showing, the pennant limp;
- `sail1` (lake): DRAWING - the leech bellies, the pennant half out;
- `sail2` (beach): FULL - a deep belly in cyan shade, the pennant streaming, wind marks past the leech;
- `sail3` (lamp): the same full yacht as the lighthouse's weather vane, on a spindle.

**Reads:** a sail is a sail at this size and on both cards, and the digits on white are the clearest of the
four columns on the Hercules. The three fills are told apart by the leech and the pennant; that is the detail
one finds second. A yacht on a lighthouse's top is the weak use (a vane is a stretch).

### B. `light`: a HARBOUR LANTERN, its glass the digits' field

A hurricane lantern on a post: a chimney cap, a bail (paint), a round glass with guard wires, a font under it.
**The light comes on as the lighthouse nears** (dusk on the fjord): `light0` UNLIT (cyan glass), `light1` LIT
(white glass, a glint), `light2` lit with four short rays (paint), `light3` the LIGHTHOUSE'S LAMP itself - no
post, a lamp room's wall down to the tower's top and a gallery rail round it (both paint: no ball is ever
behind the tower's top), long beams either side.

**Reads:** `light3` is what the lighthouse lacked (the art brief's item 4: "a lamp at its top that is the last
clock"). The three lanterns read as lanterns but sit near the tool's own `crystal` and `lamp` in shape, and
`light0`'s cyan glass puts its digits on the Hercules' grey checker.

### C. `regatta`: the yachts race to the light (THE PICK)

`sail0`, `sail1`, `sail2` at the jetty, the lake and the beach, and `light3` on the tower. The yachts are the
course's idea; the finish clock is the lighthouse's lamp, which the race is run to. Mixing frames is the
guide's allowance (G23: "a course may mix frames where its positions demand it"), and each object is where it
belongs: a yacht on the water's edge, the lamp on the tower.

## The bytes (MEASURED: each concept compiled on the course as committed, its art in, no song)

| concept | picture blocks | masks (of 256) | records | part in RAM | its RECB 8 form, with the song | on disk LZ4 / LZB | against `crystal` |
|---|---|---|---|---|---|---|---|
| `crystal` (the course as named today) | 939 | 127 | 1,738 | 55,999 | about 64,091 | 15,034 / 12,365 | - |
| `sail` | 945 (+6) | 118 (-9) | 1,727 | 55,893 (-106) | about 63,941 | 15,154 / 12,458 | -106 RAM, +120 LZ4 |
| `light` | 971 (+32) | 127 (0) | 1,730 | 56,483 (+484) | about 64,543 | 15,372 / 12,637 | +484 RAM, +338 LZ4 |
| **`regatta`** (the pick) | **963 (+24)** | **129 (+2)** | **1,722** | **56,359 (+360)** | **about 64,387 (637 under 65,024)** | **15,378 / 12,639** | **+360 RAM, +344 LZ4** |

The RECB 8 form is the one that binds (REGAT.md section 9): a record counts 8 bytes there, so the pick's 16
fewer records give back 64 of its 360. The longest wholly-hidden run behind each clock is 0, 0, 0 and 5 gu in
every concept (bound 16).

## Rules each one keeps (MEASURED, `art.py --check --log`: the pick installed in-process)

- **G9, G10, G12**: the start's window holds clock 0; no two clocks in one window; the longest stretch with no
  clock in view is 8.9 s (CGA) and 8.4 s (Hercules) on the route demo - the same as with `crystal`. A frame
  moves no digit: the digits stay at their natural spot (no `digits` clause).
- **G11**: no run touches a clock. **G3**: 4 flights, 0 panned, both cards.
- **Visibility**: 0 of 7 marks below, 0 hidden stretches over 0.5 s on the route and the demo.
- **No flat squares**: a sail, a round lantern.

## Tool support (what installs the pick)

Nothing in the course changes. In `tools/bbcourse.py`: copy `_sail` and `_light` from `clocks/frames.py` beside
`_clock_sock` (about 140 lines; they take the module where the scratch takes `B`), add `sail0` - `sail3` and
`light0` - `light3` (or only the four the pick uses) to `CLOCK_STYLES` and `_CLOCK_DRAW`, and a paragraph to
SPEC.md 142.18.5.2; then `python3 docs/plans/bonanza-courses/regat/sketch.py --bbc --force` writes the four
`frame` clauses by itself. The guest is not touched: a frame is picture.
