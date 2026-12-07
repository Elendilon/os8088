# BROADSIDE BAY: gate, signs and decals (2026-12-04, in the course; the owner may strike any piece)

*What [BAY.md](../BAY.md) section 9 asked the art step for, as built. Everything here is IN
`apps/bonanza/courses/bay.bbc`, which [sketch.py](sketch.py) writes: it imports [art.py](art.py)'s
`lines()` (the `art` statements) and `GATES` (the gate's art), so a re-emitted course keeps its art.
art.py is the artwork's SOURCE, with [../artkit.py](../artkit.py) the kit; the `.bba` files it writes
(`apps/bonanza/courses/bay_*.bba`, `gates/bay_gate.bba`) are committed. The clocks are
[CLOCKS.md](CLOCKS.md). Looked at in the tool's own picture on both cards, zoomed, never on an
emulator or a real screen.*

    python3 docs/plans/bonanza-courses/bay/art.py                     # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/bay/sketch.py --bbc --force    # the course, the lines in it
    BB_CACHE=0 python3 docs/plans/bonanza-courses/bay/art.py --check  # ...compile: the lines are in it, no piece on a
                                                                      # place the play needs, and the sizes
    BB_CACHE=0 python3 docs/plans/bonanza-courses/bay/art.py --png DIR     # ...and DIR/picture-*.png, art-pieces.png
    BB_CACHE=0 python3 docs/plans/bonanza-courses/bay/art.py --price DIR   # each piece's cost (the table below)

`BB_CACHE=0` matters: the tool's compile cache does not notice a changed `.bba` file.

![the course with its art, the tool's own picture](picture-cga.png)

[picture-herc.png](picture-herc.png) is the Hercules.

## The inks

`palette 2 ground 1`: ink 0 is the night sea's dark BLUE on the CGA, then light cyan, light red
and white; on the Hercules 0 is black, cyan and red one grey checker, white white. Two things follow.
A "black" line is the SEA's colour on the CGA, so a form drawn mostly in ink 0 reads as a hole
(the gate's first leaves, with a dark seam every third column, did); ink 0 is for edges only. And
the decks and the island are a white and cyan chequer, so a cyan or white form is lost on them (the
palm's first fronds were): what reads everywhere is RED, or a dark silhouette, with a white line.

## The pieces

![each piece in place, CGA over Hercules: the red jack, the pennant, the palm, the trail, the plank's chevrons, the hill's chevrons, the shot, the wreck, the gate](art-pieces.png)

Every line is in the WORLD form (SPEC.md 142.58.89), so the pieces stay put whatever the picture's
origin does. Art has no depth of its own (SPEC.md 142.23.2): a ball is drawn over it.

| piece | file | where | what, and why it earned its place |
|---|---|---|---|
| the RED JACK | `bay_roger.bba` | a flagstaff out of the top of the galleon's mainmast (16, 31), flying into the night sea: only the void is behind it | the pirates' red flag, a white skull and crossbones on it: the one thing that says PIRATES at a glance, on the ship the player is fired onto. Red, not black: a "black" flag is the sea's own blue here. On the Hercules a grey flag with a white skull |
| a PENNANT | `bay_pennant.bba` | the top of the Minnow's mast (35, 33), the void behind | a small red and white streamer: the start's ship is a ship |
| the PALM | `bay_palm.bba` | the crown of the beach's palm stump (23, 20) | seven fronds, a dark silhouette with a cyan midrib and a white line, three red coconuts: the refine cut the pen-in's palms for the picture's size, and a crown painted on the stump brings one back for blocks and no mask. Its fronds overhang the beach's back corner (22 - 23, 17 - 19), where no way goes |
| the TRAIL to the X | `bay_trail.bba` | the cove's floor, (10, 17) and (10, 18), from the path's foot to the X | red dashes, as a treasure map draws them: the X is already the goal's shape (a cross of five goal tiles reads as an X on the screen), and the trail leads the eye to it |
| CHEVRONS | `bay_run.bba` | the plank's boards (19, 25) and (19, 26), pointing at the spring; the hill's end (15, 10), pointing onto the rope bridge | "take a run at it" (the spring falls short from one board back, BAY.md 3) and "cross at speed" (the cracked planks drop a ball that stops). Not on the flag's board, the pad's or the spring's: a prop draws those tiles itself |
| the SHOT | `bay_shot.bba` | the quarterdeck's front (12, 36), beside the steel pad (11, 36) | six cannonballs in a pyramid: the pad is the CANNONBALL RACK, and a heap of shot beside it is the invitation to the secret (BAY.md 13 item 7 asks whether the pad alone is invitation enough). Paint BESIDE a prop, never on it |
| the WRECK's RIBS | `bay_ribs.bba` | four broken ribs curving up out of the listing deck's open west side (21, 44 - 47), the void behind them | the sunken ship reads as a wreck: the pen-in's ribs were walls (occluder records), these are paint |
| a CHEST | `bay_chest.bba` | the wreck's stern, (21, 47), beside the hidden goal, a glint over it | the SUNKEN CHEST is a hidden goal tile; a chest beside it says what was found. Not on the goal's cells |
| the GATE | `gates/bay_gate.bba` (`prop gate 19 31 ... art bay_gate`) | the plank's gate in the galleon's starboard rail | two red plank leaves with a white cross rail and cap between two white posts, at the rail's height, and the RING - the key's channel - on a white plaque over them, upright and large, as KEEP's gates carry their glyphs (on the Hercules the glyph is what a gate IS). The leaves SLIDE apart into the posts; frame 3 is the open gap |

**The places the play needs are left bare**, and `art.py --check` says so: no art pixel lies on the
top of the start's tile, the tube's two ends, the barrels, the key's, the pads', the gate's, the
flags', the blower's, the spring's, the cracked planks', a clock's tile or either goal.

## What it costs (MEASURED: `BB_CACHE=0 art.py --price`, the play compile, no song)

The row `none` is the course with no art (the gate `style picket`, as the refine left it); every
other row is that course with ONE piece, against it. "ident8" is the part's 8-byte identity form,
the size that binds BAY (BAY.md 9).

| piece | blocks | masks | records | part (RAM) | ident8 | LZ4 |
|---|---|---|---|---|---|---|
| none | 803 | 215 | 2,187 | 53,597 | 61,771 | 15,465 |
| the red jack | +12 | 0 | 0 | +192 | +192 | +111 |
| the pennant | +4 | 0 | 0 | +64 | +64 | +48 |
| the palm | +12 | 0 | 0 | +192 | +192 | +221 |
| the trail | +9 | 0 | 0 | +144 | +144 | +116 |
| the chevrons | +12 | 0 | 0 | +192 | +192 | +149 |
| the shot | +4 | 0 | 0 | +64 | +64 | +71 |
| the ribs | +15 | 0 | 0 | +240 | +240 | +159 |
| the chest | +5 | 0 | 0 | +80 | +80 | +58 |
| the gate | +18 | **+13** | +10 | +650 | +664 | +376 |
| **all nine** | **+88** | **+13** | **+10** | **+1,770** | **+1,784** | **+1,274** |

The eight paint pieces are 73 blocks (1,168 bytes of RAM, 898 of LZ4) and no mask: paint has no
depth of its own. The GATE is the only piece that costs masks and records, because a gate's art is
its occluder (its shut frame's pixels, SPEC.md 142.41.12.6): it is the dearest piece and the first
to strike if the owner wants the masks or the bytes back (the stock `picket` goes back by deleting
`GATES` from art.py). The pieces share no block, so the sum is the whole.

**The course with its song, as it ships (the crystal clocks):** the part **56,894** of 65,024
(was 55,134), its identity form **63,555** (1,469 to spare; was 61,771), **228 masks** of 256 (28
to spare; was 215), **LZ4 17,758** against the 90 s class's 18,825 (1,067 under; was 16,484), LZB
14,584. With the KEG clocks installed (CLOCKS.md): identity 63,451 (1,573 to spare), 225 masks,
LZ4 about 18,020.

## Not done, and why

- **Planks on the decks**: the decks are the chequer every course has; drawing planks over the
  ships' 70-odd tiles would be several hundred blocks, past the room.
- **The cargo net's mesh** on its sand, **ripples** on the pool, **urchins as spines**: the sand's
  own pattern already reads as a net; the pool is WATER and the urchins SPIKES, props that draw
  their own tiles.
- **A muzzle on the cannon**: the tube's mouth is a prop that draws itself.
- **Rope coils and a capstan on the Minnow**: her deck is where the start's lessons are (the
  hatch, the open side); a decal there would compete with them for the first second.
- **The skull on the gate**: tried, in place of the ring; at 7 x 7 on the plaque it read as a
  face, and the ring is the channel the gate is opened by (KEEP's rule: the glyph is the gate).
  The skull went to the red jack.
- **The pathway icon** (BAY.md 9): it belongs to the pathway's step, when a pad is placed.
