# HEDGEHOP GARDENS: the art (2026-12-04)

*The art step of [HEDGE.md](../HEDGE.md) (its section 17 points here; [CLOCKS.md](CLOCKS.md) is the
clocks). [art.py](art.py) is the SOURCE: it draws every piece with [../artkit.py](../artkit.py) and writes
`apps/bonanza/courses/hedge_*.bba`; [sketch.py](sketch.py) imports it for the `art` lines, so a
re-emitted course keeps them. Every number is MEASURED on the tool's model with `BB_CACHE=0` unless
marked PREDICTED; nothing here has been seen on a real screen or an emulator.*

## The constraint that shaped it: 791 bytes

**HEDGE's binding number is its ONE part's 8-byte identity form with the song** (SPEC.md 141.30.4.1: a
course is one part only while its 4-byte AND its 8-byte forms each fit 65,024). Before the art it was
**64,233** (63,087 MEASURED without the song, plus the song's 1,146: the `-o` part 55,729 less the play
compile's 54,583). So the art and the clock had **791 bytes between them**. The refine's sheet (section
9) quoted 9,295 to spare; that was the 4-byte part, which does not bind here, and LZ4's 3,366 does not
bind either. A paint block is 16 bytes in that form whatever it holds, so a piece's price is very nearly
the number of 8 x 8 blocks it touches that the picture did not already have.

**The first draw put the course in TWO PARTS.** All nine pieces below plus the first rose clock: blocks
754 -> 915, masks 168 -> 195, the 8-byte form 66,383 without the song (`--strict -o` printed `TWO
PARTS`). So the art was cut back to what reads the course, and the rest is kept in `art.py`'s `STRUCK`,
drawn and priced, for the owner to put back once occluder cleanup frees bytes.

## What is in the course (three pieces, 0 masks)

| piece | file | where | why | blocks | 8-byte form | LZ4 |
|---|---|---|---|---|---|---|
| **the JUMP's arrow** | `hedge_jump.bba` | floor paint on (16, 29), the walk's tile before the JUMP pickup (15, 28) | the gold line takes the pickup on the DIAGONAL (-x and -y at once: straight up the screen), so its flight over the tall hedge pans no column (HEDGE.md section 2). The arrow points straight up the screen, over the hedge: *take it this way* | 8 (PREDICTED, blocks touched) | about 128 (PREDICTED) | |
| **chevrons to the ha-ha** | `hedge_haha.bba` | floor paint on (15, 20) and (15, 19), the fountain lawn's run-up | the gold line's running Hop across the ditch onto the sand; two chevrons pointing -y (up the screen to the right): *keep going, over* | 10 (PREDICTED) | about 160 (PREDICTED) | |
| **lily pads** | `hedge_lilies.bba` | on the water at (16, 35) and (18, 37), beside the stones by the jetty | the pond's look: a green pad with a blue edge and a notch, one with a red flower. Where every line passes (the stones' first leg) | 8 (PREDICTED) | about 128 (PREDICTED) | |
| **all three** | | | | **+19** (MEASURED) | **+304** | **+280** |

MEASURED for the three together (`art.py --price DIR none,all`): blocks 754 -> 773, masks 168 -> 168,
records 2,227 -> 2,227, the part +304 bytes, the 8-byte form 63,087 -> **63,391**, LZ4 14,653 -> 14,933.
The per-piece split is PREDICTED from the blocks each touches (a run of `--price` per piece timed out at
25 minutes on the shared machine and was not repeated). None costs a mask or a record: they are paint
(SPEC.md 141.23.2), with no depth, on tiles no prop draws.

The arrow and the chevrons are the guide's language (KITE's and BAY's run-up chevrons, KITE's floe
arrows): black - here the void's blue - with a white (here yellow) line, so they stand on a yellow tile
and a green one and on the Hercules. The pads are drawn on the water's own top, which the tool draws
flush and static here (no `ripple` cells); a swimmer is drawn half under the surface by the water's own
records and the pads are under it with the surface (paint has no key).

![each piece in place, CGA over Hercules](art-pieces.png)

## What was drawn and STRUCK (in `art.py`'s `STRUCK` and `GATES`, ready to put back)

![the struck pieces, drawn over the course before the art (CGA)](struck.png)

| piece | what | its price |
|---|---|---|
| `hedge_topiary` | clipped yew finials on the lower garden's four brick piers along the far side (x 25, 29, 33, 37 at y 29): a ball, a cone, a ball, a cone, sun-flecked yellow at the upper left, a blue dither in the shade. The void is behind them (a standing piece's rule) | 60 blocks touched: about **960** bytes (PREDICTED) |
| `hedge_gazebo` | the three piers behind the gazebo crowned: a ball, a tiered spire with a ball on top, a ball - the finish's skyline | 50 blocks: about **800** (PREDICTED) |
| `hedge_roses` | a climbing rose up each of the rose walk's two pillars, inside the pillar's own outline (so a ball behind the pillar is behind the roses too) | 20 blocks: about **320** (PREDICTED). And it hardly reads: red on the pillar's red |
| four more lily pads | (12, 31), (14, 33), (12, 35), (14, 37), along the stones' second leg | 18 blocks: about **290** (PREDICTED) |
| the GATE's art (`GATES`) | a wrought-iron garden gate on the gazebo's steps: two leaves of blue bars with a yellow top rail, spear tips and scrolls, between red stone piers with yellow ball finials, the RING on a plaque over it (KEEP's language); the leaves slide apart, the grille's gaps open | MEASURED alone: blocks +17, **masks +20**, records +13, the 8-byte form **+752**, LZ4 +472 |

Putting any one back: move its row from `STRUCK` to `PIECES` (or set `GATES = {"gate": "hedge_gate"}`),
`python3 docs/plans/bonanza-courses/hedge/sketch.py --bbc --force`, and re-take the compile under
`--strict`: it must still say ONE part. The topiary is the one most worth the bytes - it turns the red
piers into a formal garden's skyline - and the gate the least (it is a gate the player sees for a second
at the finish, and 20 masks).

## Not done, and why

- **The hedges' height on their faces** (HEDGE.md section 9's first wish: 3/4, 1 and 1.5 told apart). A
  hedge is a raised floor; its faces are 6, 8 and 12 px tall already, which is the difference, and paint
  on every hedge's top or face is a hundred-odd blocks the course has not got.
- **A sundial face on the turntable's hub, flowers on the parterre's springy beds**: the turntable draws
  itself (paint ON a prop is drawn over by its poses), and the springy beds already read red-hatched.
- **Gravel on the key's sand**: the sand surface already draws itself as sand.
- **Pathway icon**: not this step.

## The course with its art

| file | what |
|---|---|
| [picture-cga.png](picture-cga.png) | the whole picture in the course's own palette (palette 0, ground 1: blue, green, red, yellow) - `bbcourse.py --png` draws every course in palette 1, so the kit draws this one |
| [picture-herc.png](picture-herc.png) | the Hercules' picture, 2 px a CGA pixel across |
| [art-pieces.png](art-pieces.png) | each piece cropped in place, CGA over Hercules |
| [struck.png](struck.png) | the struck pieces drawn over the course before the art (CGA), for the owner |

LOOKED AT, zoomed, both cards: the arrow and the chevrons read on both; the pads read on the CGA (green
on the water's green, carried by the blue edge) and as small black-edged grey ovals on the Hercules.

## Room left

| | before the art | as committed (crystal) | with the rose installed |
|---|---|---|---|
| the 8-byte form with the song (binds; of 65,024) | 64,233 (791 under) | **64,537 (487 under)** | **64,489 (535 under)** |
| masks (of 256) | 168 | 168 | 167 |
| LZ4 (`--sizes`; the 90 s class 18,825) | 15,459 | **15,739** | about 15,858 (+119) |

That room - about 500 bytes, 88 masks - is the owner's, for occluder work; and occluder cleanup that
REMOVES records frees 8 bytes a record in the binding form, which is what would let the struck pieces
back in.
