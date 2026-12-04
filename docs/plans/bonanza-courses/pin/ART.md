# PINBALL PALACE: signs and decals (2026-12-04, in the course; the owner may strike any piece)

*What [PIN.md](../PIN.md) section 9 asked the art step for, inside the room the refine left: 30 masks, and
**130 bytes of LZ4** under the 90 s class's 18,825. The art step was therefore a SIZE step first. Everything
here is IN `apps/bonanza/courses/pin.bbc` ([sketch.py](sketch.py) writes it and imports [art.py](art.py)'s
`lines()`, so a re-emitted course keeps its art). [art.py](art.py) is the artwork's SOURCE, with
[../artkit.py](../artkit.py) the kit; the `pin_*.bba` files it writes are committed. The clocks are
[CLOCKS.md](CLOCKS.md). Looked at in the tool's own picture on both cards, never on an emulator.*

    python3 docs/plans/bonanza-courses/pin/art.py                       # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/pin/art.py --check [--camera] [--dither] [--log DEMO ...] [--png DIR]
                                    # compile (BB_CACHE=0), check no piece is on a tile the play draws, the sizes
                                    # (the 8-byte identity form WITH the song), the guide's run checks and the
                                    # visibility audit on each RECORDED run, the dither map, the camera's seconds
    python3 docs/plans/bonanza-courses/pin/art.py --price               # each piece alone (a compile each)

![the course with its art, the tool's own picture](picture-cga.png)

[picture-herc.png](picture-herc.png) is the Hercules.

## 1. The size pass (MEASURED, play compiles, `BB_CACHE=0`)

| change | what it bought | kept? |
|---|---|---|
| the song's cuts (SONG.md's three, and two more of the same kind) | 2,299 -> 1,994 bytes stored; LZ4 of the song alone 1,119 -> 1,024 | yes |
| `noocclude` over the void round the cabinet (btop's and lode's function) | **nothing**: masks 226 and records 1,942 before and after, LZ4 within noise. The cabinet is walled all round, so the tool already cuts no record for a ball outside it (no ball position is there) | no: it is in sketch.py behind `PIN_NOOCC=1` with the measurement |
| the picture's RIGHT margin 9 tiles -> 4 (`width 96` -> `88`; the left margin and `origin` kept for the camera's 64 px lattice; a left margin of 3 is refused, the reach needs 3.5) | the map 15,936 -> 14,256 bytes of RAM, about 60 LZ4 | **no**: `--guide` G3 FAILED on the Hercules (the window pans 3 columns in a flight of the route demo, frame 2,503: the narrower picture's edge moves the window's clamp). Back to 96; `PIN_MARGIN` in sketch.py keeps the trial |
| the MARQUEE (the 2-unit box on the backglass: decoration no ball reaches) | the picture 16 lines shorter (map 15,936 -> 15,552), about 40 LZ4 (with the margin trial the pair was -100) | yes: the JACKPOT sign on the backglass is the head now |
| the lane and ramp floor ARROWS (art) | about 6 - 8 blocks, 75 LZ4 each (PREDICTED from their blocks: 37 blocks for four pieces measured +435 LZ4) | struck: the boosts under them draw arrows of their own. `PIN_ARROWS=1` brings them back |

## 2. The pieces

![the backglass and the lock, CGA over Hercules](art-pieces.png)

Both are PAINT (SPEC.md 141.23.2): no mask, no record. Every line is in the WORLD form (SPEC.md 141.58.89).
`art.py --check` refuses a piece on a tile the play draws (a prop, a teleport's ends, the pad, a flag, the
start, the cup, a clock, a see-saw, the saucer's pit and sand), read off the course file.

| piece | file | where | what, and why it earned its place |
|---|---|---|---|
| the JACKPOT sign | `pin_jackpot.bba`, 49 x 13 | the backglass's front face (a flat rectangle: the table is laid square to the screen), centred over the cup, its plate on the picture's block rows | "JACKPOT" in white small caps on a black plate in a white frame: the backglass is now a backglass, and it names the goal the whole second ball is for. Black and white, so it is the same sign on the Hercules |
| the LOCK insert | `pin_lock.bba`, 30 x 11 | the whole tile (13, 23) on the lock's landing, beside the lock (the teleport at (14, 22)), off every way | a white lamp lens with "LOCK" on it, as a real table lights its lock: the ramp's top says what the hole beside it is |

**What the camera shows** (MEASURED, `art.py --camera`: the route demo's recorded run through the tool's camera,
the window once a frame): the LOCK insert is whole in the window 7.0 s (CGA) and 5.8 s (Hercules); the JACKPOT
sign 0.9 s and 1.6 s - the window reaches the backglass only once the ball is in the gallery, which on the route
demo is the run's last second (at its first place, higher on the face, it was 0.6 s). A player who waits on the
band for the drop targets is lower on the table than the sign; the sign is the jackpot's moment, not a guide.

## 3. What it costs (MEASURED, `BB_CACHE=0`)

| | part (RAM, song in) | 8-byte identity form + song (the binding one, SPEC.md 141.30.4.1) | blocks | masks | records | LZ4 (class 18,825) |
|---|---|---|---|---|---|---|
| the refine's course | 55,091 | 62,299 (2,725 under 65,024) | 767 | 226 | 1,938 | 18,695 (130 under) |
| **as committed** (song cut, marquee gone, the two pieces) | **54,722** | **61,974 (3,050 under)** | **789** | **226** | **1,938** | **18,763 (62 under)** |

(The 8-byte form is `one_part_len(model, 8)` of the play compile plus the song's stored bytes: 59,990 + 2,309
at the refine, 59,970 + 2,004 now. The part and LZ4 are `bbcourse.py --strict -o`'s.)

The pieces, each MEASURED inside a compile and PREDICTED alone from its blocks (a compile each was more than
this loaded machine had): the four first drafted pieces together were +37 blocks and **+435 LZ4**, about 12
LZ4 a block. The JACKPOT sign is 14 blocks on the block rows (21 where it first stood), about 170 LZ4; the LOCK
insert 8 blocks, about 95.

**Room left**: 0 masks spent (30 left), 3,050 bytes under the binding form, 62 bytes of LZ4 under the class.
The reel clocks, once the tool has them (CLOCKS.md), give back 13 masks, 366 bytes of RAM and 12 LZ4.

## 4. What was not done, ranked by cost (the owner's list)

| piece | PREDICTED cost | note |
|---|---|---|
| floor arrows in the plunger lane and on the ramp | about 75 LZ4 each (6 - 8 blocks) | drawn and struck (`PIN_ARROWS=1` restores them): the boosts draw arrows already |
| the MARQUEE back, painted "PINBALL PALACE" | the marquee itself about 50 - 100 LZ4 (MEASURED with the margin: -100 the pair) and 22 blocks of title, about 260 | the backglass's title card the brief's item 1 asked for. Over budget |
| lit inserts under the two LOCK lights | none possible as paint: the plates draw their own tops | would need the plate's own art |
| bumper caps, flipper bats, drop-target art | not paint: the props draw their own poses | a prop's art is the tool's, not a course's |
| the trough's rail and curved end | a few blocks of face paint, about 60 | nobody reads the trough until rubber is in it |

The target the lead set, LZ4 at or under **18,300 with art in, does not fit**: the course with NO art and every
cut above is about 18,500 (PREDICTED: 18,763 less the two pieces' ~265), because the song is only
about 1,020 of it and the course gave back about 100. Reaching 18,300 would mean cutting a set piece (the two
gallery bumpers, the hourglass lane, the extra ball, the spinner) or the class moving: the owner's call.
