# Floppy Flipper: where its memory goes, RAM and card (2026-12-27)

**A dated measurement of one tree** (branch `floppy-flipper` at `b864b3f2`), made for the fourth table, [EIGHT WAYS](../plans/FLOPPY-FLIPPER-SURF-ENGINE.md). The question was the
owner's: what is held twice, and does the stage need to be in RAM and in video RAM? M is measured (MartyPC, kern_big, 640KB, no drivers, caches shed), R read in the source or the spec, S a sum.

## The answer

**On a VGA the stage is not in RAM during play**: the plate in the card is its only copy. On a CGA and a Hercules it is in RAM whole and the lines in view are in the card's ring as well, by need. What is
held more than it must be is the small cards' ball, **every frame of it at four shifts**: 47KB on a CGA and 76KB on a Hercules could go.

With 454KB free before the game (REGULUS-SPEC 2.3: a 544KB arena less four drivers, 18KB of read-ahead and a margin of 32), pictures of a new table's cast can have on a VGA:

| | KB |
|---|---|
| as the engine is, its window's part kept | 64 |
| ...given up, which the engine does by itself when a launch or the help pages want it | 93.5 |
| with changes A and B, below | 127; 157 without the window |

**A Hercules refuses all three tables at 454KB**: it has 430 and wants 465, 433 and 465.

## In play, ESCAPEMENT, KB (M)

| | VGA | CGA | Hercules | twice? |
|---|---|---|---|---|
| spine | 22.5 | 22.5 | 22.5 | no |
| engine, table's code, head | 58.5 | 58.5 | 58.5 | about 2 |
| video module | 38.5 | 42 | 50.5 | its cover map, packed and not: 6 to 11 |
| the window's part | 29.5 | 29.5 | given up | no |
| the map and the sound | 62.5 | 63.5 | 63.5 | no |
| clips and regions grid | 41.5 | 41.5 | behind the picture | no; the grid is 87% zeros |
| ball | 40.5 | 57.5 | 93.3 | the small cards' shifts |
| palette, five looks | 33 | - | - | no |
| picture | **none** | 58.5 | 90.4 | the lines in view |
| poses | in the card | 38 | 61.5 | no |
| **all, and its claims** | **326.5, 7** | **411.5, 8** | **482.5, 8** | |

A launch on a VGA is 390 at its most: the 63.5KB staging buffer goes back before play. Free in play / the largest hole: VGA 217.5 / 82.5, CGA 132.5 / 78, Hercules 64 / 47.5; with help up a VGA has 154.5. At 454KB
a VGA plays ESCAPEMENT with 127 free, 64 with help up. FLIPPER-SPEC 92.9's "80.5KB free in play" was not found again: it is near the largest hole, and was likely that.

**Claims**: eight an owner. A VGA uses seven and help is the eighth. Three of the seven have room to 64KB, 75KB in all, and a chunk may ride in them.

**The card** (R): 65,536 addresses. The plate is lines 0 to 639, the compose buffer and two saves 16 addresses wide beside 4,608 for loose cells (ESCAPEMENT leaves those empty), and 8,560 of store. To lend lines of the plate that are
out of the view gains nothing: they would have to be kept in RAM. So the card is for what must change just after the sync.

## Writing a pose from RAM to a VGA (M)

Writers put into the running game and timed on eight of this table's own changes, 5,305 addresses:

| writer | clocks an address | bytes an address |
|---|---|---|
| a list of what changed, four planes | 84 | 5.2 |
| **a list, two levels** | **64** | **3.3** |
| straight code, four planes | 59 | 7.9 |
| **straight code, two levels** | **31** | 5.2 |
| latch copy inside the card | 20 | - |

Two levels: an address's commonest colour to all four planes at once, then the pixels that are another. Half of them are one colour. A pixel can be written twice, so a wrong colour may stand for one refresh. **Floors**: MartyPC
charges no wait states, and a card with them adds about 6 clocks a write (S). On kern_mega code made at run time wants a code selector.

## What could change

| | | size (a guess) | what it costs |
|---|---|---|---|
| A | the launch's staging buffer becomes the cast's claim, read last | 100 bytes | nothing |
| B | the help pages borrow the cast's claim when memory is short, and it is read again as they shut | 150 bytes | about 3 s, only then |
| C | the small cards' ball is shifted as it is drawn | 200 bytes | 3k to 9k clocks an image; a launch half a second shorter. **All three tables would then start on a Hercules at 454KB** |
| D | the Hercules's second 32KB page as a store | small | refused beside a colour card, so it wants a way round |

**For EIGHT WAYS on a VGA, with A and B**: 88KB for the cast, 24KB for loose things' pictures, 13,168 addresses in the card. CGA up to 64KB; a Hercules 33KB as it is and about 100 after C.

**The disk is next**: ESCAPEMENT's 360KB disk has 37 clusters over, and 110KB of poses is about 30KB packed (S).

Not found out: this table's own clips, songs, palette and cover in RAM (ESCAPEMENT's were taken); the writers on a card with wait states or on real iron; what C costs in a frame.
