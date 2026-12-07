# ARCHWAY PARK: the art (2026-12-07)

*Course 13 (PARK), the owner's own layout ([park.bbc](../../../../apps/bonanza/courses/park.bbc)). The brief, the
owner's: "art options (this is NOT a tutorial course, we don't need to point things out in it)". So nothing here
explains a mechanic - no arrow, no sign, no word, nothing at the see-saw, the tube or the cracks. The art makes the
stone arches stand in a PARK: lawns, flowerbeds, paving, a mosaic. [art.py](art.py) is the SOURCE: it writes
`apps/bonanza/courses/park_*.bba` (committed) and installs the `art` lines itself, one block at the END of the
course under `# ART (park/ART.md)` (the course is hand-drawn, so there is no sketch.py to carry them; the clock's
and the song's lines are elsewhere in the file and an `--install` leaves them alone). Every number is MEASURED on
the tool's model with `BB_CACHE=0`; nothing has been seen on a real screen or an emulator.*

## The lever: one tile's paint, placed on many

Every piece is floor PAINT (SPEC.md 142.23.2): no mask, no record, a block of picture for each 8 x 8 it changes. A
motif here is ONE `.bba` placed on many tiles, and it is drawn inside the tile's **middle two blocks** (x -8 - 7,
y -4 - 3 from its top centre). Every flat tile of the course sits on the same 8 x 8 phase (16 (x - y) and 8 (x + y)
are multiples of 8, and the top centre falls on a block row's middle and a block column's edge), so those two
blocks hold nothing of the neighbours, and every lawn tile of one height and ink paints the SAME two blocks: the
picture's block table keeps one of each. MEASURED: the first draw spread its grass over the whole top and cost
**49 blocks for 45 tiles** (784 bytes); held to the middle two blocks the same 45 tiles cost **4**.

A tile is used only where the bare picture shows its top whole and in one ink (`art.py`'s `clean`: nothing stands
in front of it, no prop, clock, arch, rail or chute is drawn on it) and not on `KEEP_CLEAR` (the start, the four
clocks' tiles, the six checkpoints, the cracks, the boosts, the platform, the tube's two ends) - 128 tiles qualify,
and the 61 green ones on the open floors are the lawns - for the same 4 blocks.

## The concepts

![each concept on three floors: the start's plaza, the west landing, the high lawn - rows: none, LAWNS, GARDEN,
MOSAIC; each CGA over Hercules](art-pieces.png)

| concept | what | tiles | blocks | part (RAM) and the 8-byte form | LZ4 | masks |
|---|---|---|---|---|---|---|
| **A. LAWNS** (installed) | every clean GREEN tile of the open floors is turf: eight blades of grass, dark and sunlit, scattered (a texture, never a shape). 20 of them are FLOWERBEDS instead - two yellow daisies and two red poppies on stems - along the start plaza's front edge, at the ends of the walk and the terrace, at the corners of the high lawn and the landing, in the colonnade's courts, round the second goal's garden and beside the first goal | 61 (41 lawn, 20 beds) | **+4** | **+64** | **+141** | 0 |
| B. GARDEN | A, and every clean YELLOW tile laid as paving: four flagstones, red joints, staggered as a mason lays them | 124 | +11 | +176 | +354 | 0 |
| C. MOSAIC | a round mosaic medallion - eight red and yellow petals round a red eye, set in black - in the middle of four floors: the start's plaza (28, 39), the high lawn (13, 25), the terrace (31, 28), the colonnade's court (20, 12) | 4 | +23 | +368 | +262 | 0 |

*(`art.py --price`: the course compiled with each concept against none, without the song. A + C together is
PREDICTED at about +27 blocks, +432 bytes: they share no tile.)*

- **Why A.** It is the brief: it says *park* and nothing else. The checker stays a checker - the paint sits in the
  middle of a green tile and leaves its edges and the yellow tiles alone - so the floor reads exactly as it did, and
  the grass and the flowers are what a ball rolls over. And it is almost free: 64 bytes for the whole course.
- **B** reads as a formal garden with paved walks between the lawns, but the paving joints are red lines on every
  other tile of every floor: busy, and on the Hercules the joints are the strongest thing on the floor. For the
  owner if the lawns look too quiet.
- **C** is the richest single piece and the dearest (each medallion is its own blocks: no other tile repeats it).
  A one-tile medallion is small; a larger one across 2 x 2 tiles would be about 45 blocks (720 bytes, PREDICTED).
  It can go with A: `MEDALLIONS` in `art.py` and a plan line.
- **Not done, and why:** no standing pieces in the open sky (lamp posts, topiary, trees). The clocks already stand
  as lollipop trees (the course's `clock` frames), a standing piece is a block per 8 x 8 it touches with nothing to
  share (HEDGE's struck topiary priced at about 960 bytes), and every free edge of PARK is a wall face in front of
  the void or a floor the ball crosses behind it. No paint on ramps, half tiles, the arches' cells or a prop's tile.

### The Hercules

Green and red are one grey checker there and yellow is white, so the lawns are FAINT on the Hercules: the dark
blades and the daisies' white petals show as specks on the grey tile, the poppies hardly at all. That is the right
way round for a texture (it does not compete with the ball or the floor's edges), but the owner may want the
sunlit blades (ink 3) made the majority if the Hercules is to show the turf more.

## The course with its art

![the whole picture with LAWNS, CGA (palette 0)](picture-cga.png)

![the whole picture with LAWNS, Hercules](picture-herc.png)

## What it costs (MEASURED)

| | part (RAM, RECB 4, song in) | blocks | masks | records | LZ4 (song in) | against 18,825 |
|---|---|---|---|---|---|---|
| before the art | 57,087 | 693 | 211 | 1,759 | 15,892 | 2,933 under |
| **with LAWNS** | **57,151** | **697** | **211** | **1,759** | **16,032** | **2,793 under** |

*(`bbcourse.py -o DIR apps/bonanza/courses/park.bbc`, both rows: the same three `accept`ed warnings - the two
boost pads HIDDEN and the archway at line 59 - and no new one.)*

**The binding number is the 8-byte identity form** (SPEC.md 142.30.4.1, as HEDGE's and ALCH's): 62,756 without the
song before the art, **62,820** after; with the song (853 bytes: the `-o` part less the play compile's) **63,673 of
65,024, 1,351 spare**. The clock and the song that are still to come for this course are paid from that 1,351, so
B (+112 more) and C (+368) are affordable only if they are.

## Commands

    python3 docs/plans/bonanza-courses/park/art.py [lawns|garden|mosaic]    the .bba files and the `art` lines
    python3 docs/plans/bonanza-courses/park/art.py lawns --install          ...into park.bbc (replaces the block)
    python3 docs/plans/bonanza-courses/park/art.py --price                  each concept against none
    python3 docs/plans/bonanza-courses/park/art.py --png docs/plans/bonanza-courses/park    the pictures here

An install recompiles the course to find the clean tiles, so a moved floor moves the lawns with it; `paving` and
`mosaic`'s `.bba` files are written only when a concept that uses them is printed or installed.

## A mosaic or two? (2026-12-07, after the LAMP clocks and the song) - NO ROOM

The owner kept LAWNS and asked for "a mosaic or two" if it fits cleanly. MEASURED at cce9acd1 (`BB_CACHE=0`), the
course as it stands: the 8-byte identity form **63,124** without the song (the LAMP clocks took it from 62,820),
plus `archwaypark.bmu`'s stored **1,884** = **65,008 of 65,024: 16 bytes spare**. (`-o`'s part is 58,444 in RAM,
LZ4 17,190.) Each medallion, added to the LAWNS as installed:

| medallion | tile | blocks | 8-byte form | LZ4 | binding size |
|---|---|---|---|---|---|
| the start's plaza | (28, 39), yellow, z 4 | +8 | +128 | +112 | 65,136: **112 over** |
| the terrace | (32, 28), yellow, z 7, off the route's row | +8 | +128 | +93 | 65,136: **112 over** |
| the colonnade's court | (20, 11), yellow, z 5 | +7 | +112 | +96 | 65,120: **96 over** |
| plaza + terrace | | +11 | +176 | +130 | 65,184: **160 over** |

So neither fits: the cheapest single medallion is **96 bytes short**, a pair 160. Even a medallion shrunk into a
tile's middle two blocks (16 x 8 px, two of them on one height sharing their blocks) would cost 32 and be 16 short.
A mosaic needs bytes freed elsewhere in PARK first (occluder masks, or a smaller song). The LAWNS were not trimmed.
