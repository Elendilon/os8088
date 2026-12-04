# PORCELAIN PAGODA: the art

*The art step, 2026-12-04. [art.py](art.py) is the artwork's SOURCE: it draws each piece in the course's own
projection, writes it as `apps/bonanza/courses/pagod_*.bba` and gives `pagod/sketch.py` its `art` lines, so a
re-emitted course keeps its art and a piece is struck by naming it in `STRUCK`. The clocks are
[CLOCKS.md](CLOCKS.md). Every number here is MEASURED on the tool's model with `BB_CACHE=0`; nothing was seen on
a screen or an emulator - the pictures are the tool's own picture, read back.*

The course is porcelain on black in `palette 2` (mode 5's, bright): black, light CYAN (read as the cobalt of
blue-and-white porcelain), light RED (lacquer) and WHITE (the porcelain itself). On the Hercules cyan and red are
one grey checker, so every piece that has to be READ is carried by black and white first. Every piece is PAINT
on a floor top or a block's face: it costs blocks and no occluder mask, and none lies on a prop, a flag, a clock,
the start or the cup (`art.py --check` refuses one that does).

The brief named two things a player must be able to read, and they were drawn first:

1. **where the smoke column is** - the great fall is 6 units, and falling outside the burner's column shatters
   the vase (MEASURED 581 against 552; inside it 372 - 480);
2. **that the two glazed eaves are taken SLOWLY** - from rest or at 128 the vase lands at 480 (margin 72); at 256
   or faster it skids over both eaves and shatters.

## The pieces

![each piece in place, CGA over Hercules: the eaves' lips, the burner's tower and its smoke, the shrine, roof 2's glazed face, the koi](art-pieces.png)

| piece | where | what it says | blocks | 8-byte form | LZ4 | masks |
|---|---|---|---|---|---|---|
| **the smoke** (`pagod_smoke`) | the burner's tower's front (+y) face over the two column tiles (28, 29), 6 units of it; an ARROW on each of those two tiles at the tower's edge (28, 7), (29, 7); a haze round the burner on the court (5 tiles) | THE KEY READ: the smoke rises in a white ribbon over cyan haze up the face, exactly as wide as the column, so the player on the tower sees where it is and that (30, 7) - the tile with plain red under it - is not in it. The arrows say "leap off here, down the screen" | 39 | 624 | 600 | 0 |
| **the eaves' lips** (`pagod_eaves`) | roof 5's +x face under (16, 16) and (16, 17); roof 4's glazed eave's +x face under (18, 16 - 18); three SLOW bars on the lip tiles (16, 17) and (18, 16 - 18) | THE SECOND READ: a black-and-white checked CAUTION rim along the top of each 2.5-unit drop, a red line under it, and three black bars edged white across the lip - a speed hump. Black and white, so it reads on the Hercules, where the faces are grey | 11 | 176 | 185 | 0 |
| **the glaze** (`pagod_glaze`) | a band one unit deep under the outer edge of every roof's +x face (the descent's side, corners and the eaves' rims left out) and the plinth's front over the garden | the roofs as blue-and-white porcelain: white glaze breaking in a cobalt wave, one crest a tile, a black line under | 22 | 352 | 386 | 0 |
| **the shrine** (`pagod_shrine`) | the shrine wall's face toward the cup (27, 25 - 26) and its top | lacquer-red pillars lit white, paper doors in a black lattice, a cobalt lintel; cobalt roof tiles with a white ridge on top | 12 | 192 | 217 | 0 |
| **the koi** (`pagod_koi`) | two fish in the pond, (28, 22) and (29, 21) | the koi pond: white fish with red patches, black-edged, swimming opposite ways (plain on the CGA, faint on the Hercules) | 3 | 48 | 54 | 0 |
| **all five together** | | | **87** | **1,392** | **1,388** | **0** |

(`art.py --price DIR`, the compile with the crystal clocks, each piece alone against no art; the 8-byte form is
without the song. The last row is the course as committed against the same course with no art: 810 -> 897
blocks, LZ4 13,402 -> 14,790 without the song.)

**Struck: the gate's post** (`pagod_gate`, a lacquered torii post with a black collar): the post's faces are the
course's lacquer red already, so the paint changed almost nothing. Its source stays in `art.py`.

## The course with the art

![the whole picture, CGA (palette 2)](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

| | before the art (the refine) | with the art (crystal clocks, as shipped) | with the art and the incense clocks (MEASURED in-process, `clocks/sheet.py --installed joss`) |
|---|---|---|---|
| ONE part, RAM, with the song (4-byte form) | 48,412 | **49,804** | 49,886 (48,426 + the song) |
| THE FORM THAT BINDS (8-byte identity form + the song's 1,460) | 51,874 | **53,266** (11,758 spare) | **53,346** (11,678 spare) |
| occluder masks | 129 | **129** | **126** |
| picture blocks | 810 | **897** | **907** |
| LZ4, with the song (`--sizes`), against the 90 s class's 18,825 | 14,460 | **15,848** (2,977 under) | about **16,152** (about 2,670 under) |

The art spent 1,388 LZ4 bytes and the incense clock about 306 more: about 1,690 of the "about 2,000" the brief
allowed, so the course with its clocks installed sits near 16,150 against the coordinator's 16,500 and 2,670 under
the class budget. **Room left for the owner's occluder work**: the binding form 11,678 under 65,024 (far above
the 2,500 to keep; an occluder record is 8 bytes there), **130 masks** (126 of 256 used), and about 350 LZ4
bytes under 16,500 (2,670 under 18,825).

## Not done, and why

- **The paper screen.** It is a `membrane`, a prop: the tool draws its tiles, and paint on them would be drawn
  over. Its lattice is the tool's own and already reads as a screen (the white cross-hatched band in the
  pictures).
- **The wind chimes, the burner itself, the glass pad, the cup**: props, which draw their own tiles. The burner
  already carries the tool's rising-air marks; the smoke piece is drawn BESIDE it (the tower's face, the court
  round it), never on it.
- **The pagoda's climb-side faces** (the +y faces of roofs 2 - 5): the lift's shaft, the stair's ramp, the sand
  and the rails stand in front of them, and paint is laid over the finished picture with no depth (SPEC.md
  141.23.2), so a band there would be drawn over what stands in front. The glaze is on the faces nothing stands
  before.
- **Standing pieces** (a torii over the shrine, lanterns, a sign over the smoke): each is occluder records in the
  8-byte form and masks, and the room is better left to the owner's occluder work; the two reads are made in
  paint.
- **The pathway icon**: no pathway pad yet (PAGOD.md 7).

## Checks (MEASURED, the file as committed)

`BB_CACHE=0`: `bbcourse.py -o DIR --strict --sizes pagod.bbc` rc 0, no warning; the route demo 2,918 steps
(53.42 s) COMPLETE, the cup, 0 falls, 5 Hops - unchanged by the art; `--guide --log DIR/BZDPAGOD.BIN`, both
cards, exactly as before the art (G1 53.1 s; 11 flights, 0 panned; no clock touched; G12 9.3 s CGA, 7.1 s
Hercules; G9, G10 pass); `art.py --check --log DIR/BZDPAGOD.BIN`: no piece on a place the play needs, and the
visibility on the RECORDED route demo 0 of 6 marks below, 0 hidden stretches over 0.5 s; `measure.py --only audit
--log`: the binding form 53,266, the dither map on the demo alone 0 reversals at taps 8, 15 and 25 on both cards;
`--selfcheck --only courses,art,budget,compact,clockvis,clockrule,nohide` with PAGOD alone: 80 green, 3 red that
are the one-course list's. PAGOD.md section 10 has the table.
