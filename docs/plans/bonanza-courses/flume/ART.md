# THUNDER FLUME: the art

*The art step, 2026-12-04. [art.py](art.py) is the artwork's SOURCE. It draws each piece in the course's own
projection, writes it as `apps/bonanza/courses/flume_*.bba` and gives `flume/sketch.py` its `art` line, so a
re-emitted course keeps its art and a piece is struck by naming it in `STRUCK`. The clocks are
[CLOCKS.md](CLOCKS.md). Every number here is MEASURED on the tool's model with `BB_CACHE=0`. Nothing was seen on a
screen or an emulator: the pictures are the tool's own picture, read back.*

The course is a timber flume over a dark canyon in `palette 0 dim ground 1`: the void's dark BLUE (index 0, every
edge), dim green, dim red (the trestles' faces) and BROWN, the brightest ink it has. There is no white and no
cyan, so the WATER is the canyon's blue and the foam is brown. On the Hercules blue is black and brown is white,
which suits water and foam well. Every piece is PAINT on a floor top or a wall's face: it costs blocks and no
occluder mask, and none lies on a prop, a flag, a clock, the start, the cup, a sluice or a teleport pad (`art.py
--check` refuses one that does).

## The pieces, in the order the brief asked for them

![each piece in place: the run-up, the whirlpool, the waterfall, the far side (its planks struck), the log jam, the tower; CGA over Hercules](art-pieces.png)

| piece | where | what it says | blocks | 8-byte form | LZ4 | masks |
|---|---|---|---|---|---|---|
| **the run-up** (`flume_runup`) | the rapids' diagonal (26, 22), (27, 23), (28, 24), beside the boost pads, to the broken corner | **KEEP GOING**: six bold chevrons down the screen to the lip. The trestle needs SPEED (hold DOWN, never brake: braking falls at every speed, FLUME.md 3) | 10 | 160 | 125 | 0 |
| **the whirlpool** (`flume_whirl`) | the bowl, round the teleport's pads | **THE WAY ON, not a hazard**: three arms of foam winding down into the hole, so the bowl reads as a whirlpool that takes you somewhere | 29 | 464 | 441 | 0 |
| **the sand's arrows** (`flume_sand`) | (12, 28), (12, 29), the sand's last column on the run in | the same: an arrow into the bowl | 0 | 0 | 59 | 0 |
| **the waterfall** (`flume_falls`) | the cliff's face under the mouth, down to the basin, and spray beside the landing pad | where the whirlpool comes out: blue water streaked with brown, falling to the basin | 11 | 176 | 149 | 0 |
| **the rapids' planks** (`flume_deckr`) | the rapids' deck, every tile no prop or chevron is on | the timber: one seam down each tile, a butt joint either side, the checker still reading through | 17 | 272 | 254 | 0 |
| **the tower's planks** (`flume_deckt`) | the top of the tower (not the start) | the same, where the ride starts | 14 | 224 | 184 | 0 |
| **the dock's planks** (`flume_deckd`) | the dock (not the cup, not its clock) | the same, where it ends | 18 | 288 | 205 | 0 |
| **the log jam** (`flume_jam`) | (19, 34..36) and (21, 34..36), between the rows of pop-up logs | the jam: logs lying in the water between the logs that rise | 19 | 304 | 204 | 0 |

(`art.py --price`: the compile without the song, each piece alone against no art. The sand's arrows replace
blocks of the sand's own dither one for one, so they add no block and cost LZ4 alone.)

**Struck: the far side's planks** (`flume_deckl`: the landing square, its arms, the sluices' approach and their
pier). Drawn and priced at +32 blocks, +512 in the 8-byte form and **+465 LZ4**, the dearest piece. The rapids'
planks say "timber" already, and the bytes are better left to the owner. Its source stays in `art.py`.

## The course with the art

![the whole picture, CGA (palette 0 dim, ground 1)](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

| | before the art (the refine) | with the art (crystal clocks, as shipped) | with the art and the log clocks (MEASURED in-process: the frames installed, the committed file compiled with them) |
|---|---|---|---|
| ONE part, RAM, with the song (4-byte form) | 49,251 | **50,851** | about 51,065 (the in-process compile's 49,567 without the song, plus the song's 1,498) |
| THE FORM THAT BINDS (8-byte identity form + the song's 1,483) | 53,122 | **54,722** (10,302 spare) | **54,930** (10,094 spare) |
| occluder masks | 191 | **191** | **186** |
| picture blocks | 680 | **780** | **800** |
| LZ4, with the song (`--sizes`), against the 90 s class's 18,825 | 14,543 | **16,010** (2,815 under) | **about 16,457** (2,368 under; +447 without the song, measured) |

The art spent 1,467 LZ4 bytes (the price table's sum less the struck piece, as compiled) and the log clocks about
447 more: about **1,914 of the "up to about 2,000"** the brief allowed, ending at about 16,457 against its "about
16,500". **About 2,368 LZ4 bytes stay under the budget for the owner**, with 70 masks and 10,094 bytes of the
binding form. LZ4 is still the limit that binds first.

## Not done, and why

- **Gate art**: the course has no gate (its sluices are drawbridges, a prop that draws itself).
- **Chevrons in the flume and down the first drop**: the flume is a banked `chute` and the drop a ramp. Paint on
  a curved or sloped surface has to be projected per pixel, and the brief put the trestle's run-up first. That is
  where braking costs the run (FLUME.md 13, item 1).
- **A gauge or lamp on the sluice gantry, splintered planks at the broken corner, bark on the jam's floor between
  the logs**: each is a few hundred LZ4 for a small area, and the room was given to the run-up and the whirlpool,
  which a player must read.
- **Pieces that stand** (a water wheel, a sawmill shed): records in the 8-byte form and masks, which the brief
  asked to leave to the owner's occluder work.
- **The pathway icon**: no pathway pad yet (FLUME.md 7).

## Checks (MEASURED, the file as committed)

With `BB_CACHE=0`:

- `bbcourse.py --strict --sizes -o DIR flume.bbc`: rc 0, no warning. The route demo is 1,884 steps (34.49 s),
  COMPLETE, 0 falls.
- `bbcourse.py --guide flume.bbc --log DIR/BZDFLUME.BIN`: rc 0. The numbers are as before the art. CGA and
  Hercules each give 34.3 s, 4 flights, 0 panned and no clock touched; G12 is 13.4 / 14.4 s.
- The visibility on the recorded run (`art.py --check --log`): 0 of 10 marks below, 0 hidden stretches over 0.5 s.
  It is the same with the log clocks installed.
- `--selfcheck --only courses,art,budget,compact`, FLUME alone, `--jobs 2`: 65 ok and 2 red. Both reds are known:
  - the MOUTHS tool false positive, which the refine found and FLUME.md 10 describes;
  - the moving-air negative control, which needs a course the one-course list lacks.

FLUME.md section 10 has the table.
