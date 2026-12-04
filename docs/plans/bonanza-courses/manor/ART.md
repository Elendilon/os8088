# HOLLOW MANOR: the art

*The art step, 2026-12-04. [art.py](art.py) is the artwork's SOURCE: it draws each piece in the course's own
projection, writes it as `apps/bonanza/courses/manor_*.bba` and gives `manor/sketch.py` its `art` line, so a
re-emitted course keeps its art and a piece is struck by naming it in `STRUCK`. The clocks are
[CLOCKS.md](CLOCKS.md). Every number here is MEASURED on the tool's model with `BB_CACHE=0`; nothing was seen on
a screen or an emulator - the pictures are the tool's own picture, read back.*

The course is a haunted house by moonlight in `palette 1 dim`: black, dim cyan, dim magenta and a light grey that
is the brightest ink it has. So every piece is drawn in grey and black first (it is white and black on the
Hercules, where cyan and magenta are one grey checker) and takes colour second. Every piece is PAINT on a floor
top or a wall's face: it costs blocks and no occluder mask, and none lies on a prop, a flag, a clock, the start
or a goal (`art.py --check` refuses one that does).

## The pieces

![each piece in place: the hall's walk, the graveyard, the library's bookcase and the gallery, the ridge, the cellar, the crypt; CGA over Hercules](art-pieces.png)

| piece | where | what it says | blocks | 8-byte form | LZ4 | masks |
|---|---|---|---|---|---|---|
| **the walk** (`manor_walk`) | the hall's 11 sound boards, door to stair | the hall's ANSWER: grey planks with staggered joints through a floor of trapdoors - the one floor that holds (MANOR.md 3) | 34 | 544 | 429 | 0 |
| **the books** (`manor_books`) | the library's bookcase (two faces and its end over the alcove), the study's shelves | the BOOKCASE that is a door: spines in every ink on three shelves, the same shelves seen from behind in the study | 32 | 512 | 443 | 0 |
| **the slates** (`manor_slates`) | the ridge, 8 tiles | the roof: rows of slates, each row's joints half a slate on | 20 | 320 | 219 | 0 |
| **the graves** (`manor_graves`) | before each of the 4 headstones; a cross on each stone's face | the graveyard: fresh-turned earth, moss, the moon on its edge | 6 | 96 | 85 | 0 |
| **the coal** (`manor_coal`) | the cellar's heap, 5 tiles | where the hatch drops you: lumps of coal, a glint on each | 0 | 0 | 84 | 0 |
| **the dust** (`manor_dust`) | the gallery's head and its wall lane (11, 17), (11, 19) | footprints in the dust along the lane the ghosts blow you off least (216 of 256 phases cross there, against 152 on the open one) | 8 | 128 | 73 | 0 |
| **the skull** (`manor_skull`) | the crypt, beside the hidden goal | the secret's reward: a skull and a bone | 6 | 96 | 71 | 0 |
| **all seven together** | | | **105** | **1,680** | **1,411** | **0** |

(`art.py --price`, the compile without the song, each piece alone against no art. The last row is the course as
committed against the same course with no art: 764 -> 871 blocks, LZ4 14,214 -> 15,625 without the song. The
coal's blocks replace blocks of the sand's own hatch one for one, so it adds no block and costs LZ4 alone.)

**Struck: the rug** (`manor_rug`, a worn grey border and fringe round the open hatch): drawn and priced at +51 LZ4
and no block, but on the sand's magenta hatching it barely shows on either card. Its source stays in `art.py`.

## The course with the art

![the whole picture, CGA (palette 1 dim)](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

| | before the art (the refine) | with the art (crystal clocks, as shipped) | with the art and the candle clocks (when the tool has them; ARITHMETIC: the candle's measured differences, taken on the file one rail shorter, added to the committed file's) |
|---|---|---|---|
| ONE part, RAM, with the song (4-byte form) | 46,525 | **48,029** | about 47,935 (the clock study's -94 on it) |
| THE FORM THAT BINDS (8-byte identity form + the song's 1,661) | 50,126 | **51,638** (13,386 spare) | about **51,598** (13,426 spare) |
| occluder masks | 134 | **132** | **135** |
| picture blocks | 775 | **871** | about **862** |
| LZ4, with the song (`--sizes`), against the 90 s class's 18,825 | 15,457 | **16,746** (2,079 under) | about **16,852** (1,973 under) |

The art spent about 1,410 LZ4 bytes; the coal chute's change and its rail (MANOR.md B11) together cost the
balance, 16,746 against the refine's 15,457 in all. With the candle that is about 1,395 of the 3,368 the refine
left, and **about 1,970 LZ4 bytes stay for the owner** (the brief asked for
1,000 at least). LZ4 is still the limit that binds first: the 8-byte form has 13,386 to spare and the masks 124.

## Not done, and why

- **Gate art.** The three gates keep the tool's `door` (the front door, the tower's) and `crumble` (the crypt's).
  Gate art is masks and about 380 LZ4 a gate on BAY's showing; the stock door already reads as a door, and the
  bytes went to the walk and the books, which say something the player needs.
- **Pieces that stand up** (a weathercock, the bell's frame, sheets over the ghosts' blowers, a cobweb drawn
  over the membrane): each is occluder records in the 8-byte form, and the blowers, the membrane and the bell are
  props, which draw their own tiles - paint on them would be drawn over by their poses.
- **The hatch's ring pull, the hearth's scorch**: both tiles are props (the drop tube's mouth, the draught).
- **Bricks on the chimney**: its faces are 18 units tall; a pattern there costs blocks by the column.
- **The pathway icon**: no pathway pad yet (MANOR.md 7).

## Checks (MEASURED, the file as committed)

`BB_CACHE=0`: `bbcourse.py --strict --sizes -o DIR manor.bbc` rc 0, no warning; the route demo 2,129 steps
(38.98 s) COMPLETE; the crypt's run 2,401 steps (43.7 s), exit 1; `--guide` on both logs, both cards, as before
the art; `measure.py --only audit` on both logs: 0 hidden stretches over 0.5 s. MANOR.md section 10 has the
table. The candle was checked the same way in-process (the frames installed, the course compiled with them,
`--guide`'s run checks and the visibility on both recorded runs, on the file before the cellar rail grew a cell): no change.
