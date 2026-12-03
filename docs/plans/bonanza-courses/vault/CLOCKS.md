# TREASURE VAULT: clock options (2026-12-03, for the owner to pick)

**INSTALLED for the pick: A, `chest`** - the tool's `chest` (`_clock_chest` in `tools/bbcourse.py`, SPEC.md
141.18.5.2), named on the one `clock` line of `apps/bonanza/courses/vault.bbc` (`clock 10 14 frame chest`).
Those two words are the only change to the owner's lines; the clock did not move and neither did the four
hearts. B, `crown`, and C, `sack`, are kept here as scratch frames.

*The brief is the course guide's G23 ([README.md](../README.md) 1.5). CASTLE CLIMB's [study](../castle/CLOCKS.md)
is the precedent and [../clockkit.py](../clockkit.py) the kit. VAULT has ONE clock, on the vault floor at
(10, 14), between the start's side of the room and the four hearts at (12, 14) - (14, 16).*

## The inks: `palette 0 ground 15`

The course's colour select changes what the tool's four inks LOOK like, and a clock drawn the usual way would
be wrong here:

| the tool's ink (index) | CGA, this course | Hercules |
|---|---|---|
| `BLK` (0) | **BRIGHT WHITE** (the ground register is 15: the void, every edge, the digits' default ink) | black |
| `CYN` (1) | green | grey checker |
| `MAG` (2) | red | grey checker |
| `WHT` (3) | yellow - the GOLD | white |

So the digits cannot sit on gold: their default ink is white on the CGA, and white on yellow is lost (`ink
white` is yellow, worse). They sit on RED: white on red on the CGA, black on grey on the Hercules - the same
contrast as the default crystal's window, which the owner reads fine (G23). Everything gold is white on the
Hercules, which is what carries the forms there.

## How to look at them

| file | what |
|---|---|
| [clocks/chest.png](clocks/chest.png) | the installed chest, cropped from the course's REAL compiled picture with "47" in the digits' blocks: CGA left, Hercules right |
| [clocks/overview-cga.png](clocks/overview-cga.png), [clocks/overview-herc.png](clocks/overview-herc.png) | a column a concept (`crystal`, `chest`, `crown`, `sack`), each cropped from its compile |
| [clocks/frames.png](clocks/frames.png) | every frame on a plain block, zoomed, no compile: CGA rows over Hercules rows |
| `clocks/<concept>.txt` | the compile's sizes for that concept |
| [clocks/frames.py](clocks/frames.py), [clocks/sheet.py](clocks/sheet.py) | the concepts and the sheet (`sheet.py --installed` writes `chest.png`) |

## What is behind the clock (LOOKED AT in the compiled picture)

The clock stands on the vault floor (height 4). Behind its head, on the CGA: the yellow and green squares of
the floor's back rows and of the ramp up to the upper landing; to its right the RED face of the archway's
pillar (13, 12); up and to its left a strip of the white ground, the void between the floor and the pillar
wall. On the Hercules the same is white and grey squares, a grey pillar and black void.

So a gold or green object loses its edge against the floor's own squares, and a white edge is lost against the
void. What reads is RED with gold detail (the floor has no red; the pillar is beside the clock, not behind its
head) and, on the Hercules, white structure on the grey.

## The options

### A. `chest`: a TREASURE CHEST, its lid thrown back (INSTALLED)

![the chest in place, CGA and Hercules](clocks/chest.png)

A chest on the floor with its lid open: the digits are on the lid's red VELVET lining, inside a two-pixel gold
rim, the rest of the lining quilted with gold studs. The mouth is heaped with gold coins, an emerald and a ruby
among them; the box is red lacquer with two gold straps, a gold band and a gold lock plate with its keyhole,
its right side receding into shade. Four coins have spilled on the floor and two glints sparkle at its
corners. The lid, the box and the heap are the face (geometry); the shadow, the coins and the glints are paint.

**Reads:** on the CGA the red chest stands off the green and yellow floor at once, and the digits are white on
red velvet. On the Hercules the gold rim is a white frame round the grey lining, so the digits' field is
plain where it would otherwise merge into the grey squares behind it; the white straps, band, lock and coin
heap make it a chest at a glance. It is the vault's own object: what the hidden room is for.

**Where in the course:** the course has one clock, so there is no variant to say "where"; the chest IS the
place - the treasure room at the end of the keep's secret way (CLOCKWORK KEEP's dais clock carries a crown,
its treasury exit leads here).

### B. `crown`: a CROWN on a cushion on a gold post

A royal crown with the digits on the red velvet CAP inside it, two gold arches over it, a gem band (green and
red stones) below, an orb and cross on top, sitting on a green cushion with gold tassels on a post.

**Reads:** handsome on the CGA, and the cheapest of the three in occlusion (run 2, as the crystal). But on the
Hercules the cap is grey on grey squares with only one-pixel gold arches round it, so the digits' field does
not separate from what is behind it; and the post makes it a crystal clock in a crown's clothes. It also
repeats CLOCKWORK KEEP's dais crown rather than answering it.

### C. `sack`: a MONEY SACK

Green burlap tied with a gold cord, the digits on its belly, coins spilled at its foot.

**Reads:** the weakest: a green blob on green and yellow squares on the CGA, a grey blob on grey squares on the
Hercules, and the tallest and widest: a ball behind it is wholly hidden for exactly the bound (16).

## The bytes (MEASURED: each concept compiled on the course as committed - its song, no art yet)

| concept | picture blocks | occluder masks (of 256) | part in RAM | on disk LZ4 / LZB | against `crystal` | longest wholly-hidden run behind the clock (bound 16) |
|---|---|---|---|---|---|---|
| `crystal` (the default) | 231 | 57 | 16,241 | 3,820 / 3,139 | - | 2 |
| `chest` (installed) | **227 (-4)** | **54 (-3)** | 16,139 (-102) | 4,108 / 3,353 | **+288 B LZ4, +214 LZB** | 14 |
| `crown` | 235 (+4) | 60 (+3) | 16,375 (+134) | 4,222 / 3,443 | +402 B LZ4, +304 LZB | 2 |
| `sack` | 228 (-3) | 51 (-6) | 16,113 (-128) | 3,992 / 3,264 | +172 B LZ4, +125 LZB | 16 |

The chest covers some blocks of the floor behind it whole, where the crystal's thin post and ball only cut
them, so it takes FEWER blocks and masks than the default and pays only in the picture's entropy (+288 bytes
LZ4 on the disk). These are the course's numbers before its art and song lines land; the art will move the
totals, not the differences.

## What the tool says about the clock

- **The compile** (`clock 10 14 frame chest`): no refusal and no warning, as under the default frame.
- **The ball behind it**: a ball rolled behind the chest is wholly hidden for at most **14** ground units in a
  row, against the bound of 16 (SPEC.md 141.18.5.4); the crystal's is 2. The chest is about 31 px wide and stands
  where the floor's back rows and the ramp pass behind it. Under the bound, but the nearest any VAULT clock
  comes: a wider or taller chest is refused (a first draft 35 px wide was: 20).
- **G9 - G12** are about the clock's POSITION, which did not move; not re-run here.
- `bbcourse.py --selfcheck --only clockvis,clockrule,clockocc,clockdig`: ok (13.7 min) - over the DEFAULT course set, which does not list VAULT yet, so it checks the tool change (the new style in the grammar, every other clock unchanged) and not this clock; the run above (`clock_vis` on VAULT's own compile) is what covers it.

## Tool support

`chest` costs no guest byte: it is picture. To take `crown` or `sack` instead, copy its `_clock_*` from
`clocks/frames.py` into `tools/bbcourse.py` beside `_clock_chest`, add its name to `CLOCK_STYLES` and
`_CLOCK_DRAW`, a paragraph to SPEC.md 141.18.5.2, and name it on the `clock` line.

To rebuild the sheets (the cache is scratch and not committed; `BB_CACHE=0`, because the compile cache does not
key the scratch frames):

    BB_CACHE=0 python3 docs/plans/bonanza-courses/vault/clocks/sheet.py            # compile, size, overview
    BB_CACHE=0 python3 docs/plans/bonanza-courses/vault/clocks/sheet.py --preview  # frames.png
    python3 docs/plans/bonanza-courses/vault/clocks/sheet.py --installed           # chest.png
