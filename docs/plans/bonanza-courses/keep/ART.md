# CLOCKWORK KEEP: gates, signs and decals (2026-11-25, in the course; the owner may strike any piece)

*What [KEEP.md](../KEEP.md) section 9 asked the art step for, as built. Everything here is IN
`apps/bonanza/courses/keep.bbc` (`keep/sketch.py` writes it). The clocks are [CLOCKS.md](CLOCKS.md).
[art.py](art.py) is the artwork's SOURCE, with [../artkit.py](../artkit.py) the kit courses 5 - 7 share; the
`.bba` files it writes are committed, and `sketch.py` imports its `lines()` and `GATES`, so a re-emitted course
keeps its art. Looked at in the tool's own picture on both cards, never on an emulator.*

    python3 docs/plans/bonanza-courses/keep/art.py              # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/keep/art.py --png DIR    # ...compile, and write DIR/art-*.png and picture-*.png

![the course, the tool's own picture](picture-cga.png)

## The gates (SPEC.md 141.41.12.7)

![the three gates in place, CGA over Hercules: the portcullis, the door, the treasury's grille](art-gates.png)

Each is a file of its own under `apps/bonanza/courses/gates/`: GATE's lab art (`portcullis`, `door`,
`crumble`) is untouched and nothing else names the new three.

| gate | file | cells | shut (frame 0) | opening (frames 1 - 3) |
|---|---|---|---|---|
| the PORTCULLIS, (24, 30) `along y`, channel plus | `keep_port.bba`, 44 x 54 a frame | 2 | a stone gate arch with battlements between the gatehouse's cheeks, an iron grille in it, the **PLUS** on a plaque on its keystone | the grille RISES into the arch; in frame 3 only its spikes show under the head |
| the DOOR, (30, 24) `along x`, channel ring | `keep_door.bba`, 24 x 40 | 1 | two iron-bound plank leaves under a round stone head, a ring for their knocker, the **RING** on a plaque on the keystone | the leaves SLIDE apart into the jambs (clockwork: the lab's swung leaf read as a leaf still in the way); frame 3 is an empty doorway |
| the TREASURY's grille, (41, 21) `along y`, channel cross | `keep_vault.bba`, 24 x 38 | 1 | heavy bars under a round stone head, the **CROSS** on a plaque on the keystone | the bars slide ASIDE into one jamb |

- **The three glyphs are LARGE and UPRIGHT**: 7 x 7, black on a white 11 x 11 plaque with a black edge, the
  look the engine gives a plate and a key (SPEC.md 141.41.5) at about twice the size. A plaque is drawn in
  screen pixels, not sheared with the wall (a sheared 7 x 7 plus was a blot): the kit's `gate_bba` takes it as
  a "flat" piece. They are the course's whole language, and on the Hercules they are what a gate IS.
- **The stone is the scene's own magenta**, with black joints. White stone, the first try, vanished on the
  white and cyan floor behind it; what MOVES (grille, leaves, bars) is black and white, so every frame differs
  on the Hercules (the tool refuses two equal ones).
- **The gaps stay open.** A gate's occluder is its shut frame's (SPEC.md 141.41.12.6, question 1), so a ball
  behind an OPEN gate is still cut by frame 0's pixels. The grille and the bars are 2 px of iron in 4 or 5 with
  nothing between; the door's leaves are solid, and a ball rolling up to the open door is clipped for the last
  third of a tile before the sill, as it was with the lab's door.
- **The drawbridges take a `style`, not art** (a timed bridge refuses art). The main one keeps `picket` (a
  planked deck). The TRAITOR'S BRIDGE had no style, a bare seam that reads as floor; it now says
  `style portcullis`: iron plates with a boss on each tile, a different machine from the planked one. A
  one-plank rickety deck would be a new style (a tool change, proposed, not built).

## The signs (a sign says what to do next, where it is done)

![WAIT, the arrow to the plate, the stair's arrows, the hay](art-signs.png)

| piece | file | where | what |
|---|---|---|---|
| **WAIT** | `keep_wait.bba` | a signboard on the barbican's edge, tile (23, 37), left of the drawbridge's mouth; only the void is behind it | the word on a white board on a post, a small hourglass on top: the clocks' own object, and what the bridge is. The one thing the first screen has to say |
| the arrow to the plate | `keep_plate.bba` | the floor of (25, 31), the gatehouse's right lane, before the bars | a black arrow, a white line round it, pointing at the plate beside it (KEEP.md's C10: the lesson for a ball that came up the wrong lane) |
| UP, twice | `keep_up0.bba`, `keep_up1.bba` | the courtyard floor at (28, 21) and (25, 21), south of the rocking stair's two ends | the same arrow, pointing onto the stair |
| the HAY | `keep_hay.bba` | the six sand tiles (20 - 21, 23 - 25) under the key's wall | straw: short white and black strokes over the sand's own pattern. It reads on the CGA and faintly on the Hercules |

## The decals

![the carpet, the throne, the towers](art-decals.png)

| piece | file | where | what |
|---|---|---|---|
| the CARPET | `keep_carpet.bba` | along row 24 from the keep's passage: the hall's floor (32 - 34), the island between the cogs (37), the dais (40), turning right at (41, 24) down (41, 25) to the goal | a magenta runner with white edges, painted on the tiles. It is the way to the throne drawn on the floor. Not on the door's sill, the flag's tile or a cog: a prop draws those tiles itself |
| the THRONE | `keep_throne.bba` | tile (40, 27), the dais's west side beside the goal; the void is behind it | a high-backed chair with a crown's three points, white with a magenta cushion. It is a picture: a ball that rolls onto its tile is drawn over it |
| arrow slits, a pennant | `keep_tower0.bba`, `keep_tower1.bba` | the visible faces of the north-east and south-west towers; the pennant on the north-east one | a slit a face of each tower cell, a magenta pennant on a pole |

## The treasure room (the owner, 2026-12-01; NOT in the repo's keep.bbc)

*"Can we get some 'treasure room' Vault art? A pile of coins wrapping around the finish line in the Vault
maybe?"* [treasure.py](treasure.py) is the source; it writes two files and prints their `art` lines.

    python3 docs/plans/bonanza-courses/keep/treasure.py           # Y0 -60: the owner's KEEP of 2026-12-01
    python3 docs/plans/bonanza-courses/keep/treasure.py --y0 N    # ...placed for a picture whose Y0 is N

![the treasury before and after, CGA over Hercules](art-treasure.png)

It is drawn for the **owner's** KEEP, whose treasury moved: the room is cells x 40 - 42, y 18 - 20 (floor 10),
the VAULT finish `goal rect 41 19 42 21` - cells (41, 19) and (41, 20) - down its middle, entered from (41, 21)
through the cross gate. The repo's `keep.bbc` (goal (41 - 42, 18 - 19), Y0 -76) does not carry it, and
`sketch.py` does not emit it: the lines go into the owner's course by hand.

| piece | file | `art` line (the owner's KEEP: origin 496, Y0 -60) | what |
|---|---|---|---|
| the HOARD | `keep_hoard.bba`, 79 x 60 | `art keep_hoard.bba 815 300 on 42 18` | an open chest in the far corner (40, 18) - magenta planks, black straps, a white lock plate, its lid leaning back on the rails and coins heaped over its lip - with coin heaps along both back rails: the back row (41 - 42, 18), highest beside the chest where they rise over the rail, and the west column's back cell (40, 19); five glints over the black above |
| the east DRIFT | `keep_coins.bba`, 36 x 21 | `art keep_coins.bba 841 351 on 42 20` | coins drifted against the east rail on (42, 19) and (42, 20), at most 6 px high so the goal beside them stays clear |

- **A heap is a height field**: cones `(a, b, h, r)` on the floor (a pile h px high, r cells round), one
  silhouette for all of them - WHITE on its lit (left) flanks, CYAN on its shaded (right) ones, a black line
  round it whose foot is a shadow on the floor, and coins' rims drawn over it as little black smiles on a
  staggered 5 x 3 grid. On the Hercules the cyan is the grey checker, so a heap is white coins with grey
  shade and black rims; the chest is a grey box with black straps and a white lock and lip.
- **What it never paints**: the goal cells' tops and a pixel round them (tested in picture pixels, so a heap
  rising from a cell beside the goal cannot climb onto it), (40, 20) - the gate's arch stands over it on the
  screen - and a box round the gate itself (`_gate_box`, from the gate cell's centre). The way from the gate to
  the goal is bare floor; MEASURED against the owner's picture's owner map and a compile without the gate: no
  art pixel on (41, 19), (41, 20), (41, 21), (40, 20) or the gate's pixels.
- **The rails stand in front of it** (the owner, 2026-12-01: *"can we either 'layer' art so that the guardrail
  can visually sit in front of it - or, alternatively, bake the rail into the art?"*): both lines said `behind
  rails` at first (SPEC.md 141.58.87), so the back rails' posts and bars, and the feet of the east rail's posts the drift
  crosses, are drawn over the coins and the chest - 400 art pixels left the rail's, 267 of them visibly. A rail
  baked into the `.bba` was not done: it would hold only where the art stands, and art is dragged (141.58.78).
  Without the option (the first version) the heaps painted over the back rails.
- **...but only the rails in FRONT** (the owner, 2026-12-01: *"now the rails in the back (that it should sit in
  front of) it is behind. With layering - it needs the ability to be behind some guard rails ... and in front of
  others."*): the lines now say `on 42 18` and `on 42 20` (SPEC.md 141.58.88) - each art takes the place in the
  painter's order of the front-most cell it lies on, so the back rails of the treasury (keyed at the cells behind)
  are drawn before the coins and covered by them, and the east and front rails (keyed at the cells in front) are
  drawn after them and stand in front. MEASURED: 181 back-rail pixels under the hoard painted, 145 rail pixels in
  front of it and the drift's 91 east-rail pixels kept; 3,284 art pixels (3,511 on top).
- **What it costs** (MEASURED, `bbedjob.py check` of the owner's course without and with the two lines):
  **+48 blocks** (1,085 -> 1,133), **+768 bytes** of picture part in RAM (53,268 -> 54,036), **+545 bytes** on
  the floppy (17,850 -> 18,395 LZB) and +634 LZ4 against the size budget (21,721 -> 22,355 of 18,825: the
  course was over it before, and the budget is reported, never refused). No mask and no record: paint has no
  depth of its own. It compiles at `strict KIT_LAX` with the same nine warnings as without it.
- **Placement is in picture pixels**: a new Y0 (the picture grows or shrinks at its top) moves every piece, so
  `--y0` re-places them; the `.bba` files themselves do not change.

## What it costs (MEASURED: compiles of the course in this step, with its song)

| | part in RAM | blocks | masks (of 256) | LZ4 (class 18,825) |
|---|---|---|---|---|
| before the art step | 48,287 | 719 | 191 | 15,979 |
| + the hourglass clocks | about 48,970 | 740 | 209 | about 16,830 |
| + the three gates (in the lab art's place) | 49,631 | 743 | 240 | 17,291 |
| + the signs and decals | 50,703 | 810 | 240 | 18,188 |
| + the traitor's bridge's style | **50,703** | **810** | **240** | **18,233** |

The signs and decals are 67 blocks (1,072 bytes of RAM, 897 of LZ4) and no mask: paint has no depth of its own.
The gates are the masks: 31 of them. **The course is 592 LZ4 bytes under its class and has 16 masks to spare.**
The next thing it carries wants `masks banded` (SPEC.md 141.52) or a piece struck.

## Not done, and why

- **Gear teeth** on the stair's fulcrum and round the cogs: the stair and the cogs draw their own tops in
  every pose, so paint on them would be drawn over and would not tilt or turn with them. (Paint BESIDE them is
  safe: the carpet shares blocks with both cogs' lanes and the up arrows with the stair's, and every pose of
  those lanes holds the decal's pixels - MEASURED, the compile's lanes against the `.bba` files.)
- **Banners on every tower**: budget. (The treasury's heap, struck here for budget at first, is the owner's
  treasure room above, on the owner's course.)
- **The keys' glyphs large beside the keys**: a key is the engine's own icon on its tile (a lane).
- **A rickety one-plank style** for the traitor's bridge: a new preset is a tool change.
