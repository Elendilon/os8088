# ROUNDHOUSE JUNCTION: signs and decals (2026-12-04, in the course; the owner may strike any piece)

*This is what [RAIL.md](../RAIL.md) section 9 asked the art step for, as built.*

*Everything here is IN `apps/bonanza/courses/rail.bbc`, which [sketch.py](sketch.py) writes. The
sketch imports [art.py](art.py)'s `lines()` (the `art` statements), so a re-emitted course keeps its
art. art.py is the artwork's SOURCE, with [../artkit.py](../artkit.py) as the kit. The `.bba` files it
writes (`apps/bonanza/courses/rail_*.bba`) are committed. The clocks are in [CLOCKS.md](CLOCKS.md).*

*All of it was looked at in the tool's own picture on both cards, zoomed. None of it has been seen on
an emulator or a real screen.*

    python3 docs/plans/bonanza-courses/rail/art.py                     # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/rail/sketch.py --bbc --force    # the course, the lines in it
    BB_CACHE=0 python3 docs/plans/bonanza-courses/rail/art.py --check  # ...compile: the lines are in it, no piece on
                                                                       # a place the play needs, and the sizes
    BB_CACHE=0 python3 docs/plans/bonanza-courses/rail/art.py --png DIR --log DIR2/BZDRAIL.BIN --log DIR2/BZDRAIL-COAST.BIN
                                     # ...and DIR/picture-*.png, art-pieces.png, the guide's run checks, the visibility
    BB_CACHE=0 python3 docs/plans/bonanza-courses/rail/art.py --price DIR [ROWS]   # each piece's cost

`BB_CACHE=0` matters: the tool's compile cache does not notice a changed `.bba` file.

![the course with its art, the tool's own picture](picture-cga.png)

[picture-herc.png](picture-herc.png) is the Hercules.

## The inks

`palette 2 ground 1`, the same inks as BAY's:
- CGA: ink 0 is the table's dark BLUE, then light cyan, light red and white.
- Hercules: 0 is black, cyan and red are one grey checker, and white is white.

The track is a cyan and white chequer, so a cyan or white form is lost on it. What reads is RED, or a
dark line beside a white one.

## The pieces

![each piece in place, CGA over Hercules: the turntable with SUMMIT up its girder bridge and COAST down
its road; the crossing's box; the hazard band before the spiked track](art-pieces.png)

Every line is in the WORLD form (SPEC.md 141.58.89), so the pieces stay put whatever the picture's
origin does. Art has no depth of its own (SPEC.md 141.23.2): a ball is drawn over it. **Nothing here
stands.** Each piece is paint on a floor, or on a slab's side face, and on a tile no prop draws. So
no piece needs the void behind it, and no piece costs a mask.

| piece | file | where | what, and why it earned its place |
|---|---|---|---|
| the STUB NAMEBOARDS | `rail_stubs.bba` | **SUMMIT** on the girder bridge's near (+x) side face, cells (19, 19 - 21). **COAST** on the near face of the coast road and the ramp's head, (19, 26 - 27) | This is the piece the refine left to the art: "which stub is which" was the prototype's weak point (RAIL.md 12). Each is a railway nameboard: white, with dark capitals and a dark frame. It is sheared along the face as the face is: its columns stay upright and it climbs a pixel every two columns. Each capital is set upright at its own step, so the letters stay whole. Both boards are right beside the table's pivot, which is where the choice is made. A face is a slab's side: the deck it hangs from is above it on the screen and the void is below, so no ball is ever behind it. A ball on the deck beside it is drawn over it, as over any paint. SUMMIT sits one cell up the bridge from the table: on (19, 22) its lower edge lay over the turntable's own tile on the screen, and `art.py --check` refused it |
| the LEVEL CROSSING's box | `rail_xing.bba` | both lanes' last tile before the drawbridges, (10 - 11, 26), at the bridges' end | A red and white hazard band, edged dark, across each lane: the crossing reads as a crossing, and the band is the line to wait at while a lane lifts. Not on the bridges themselves: a bridge is a prop and draws its own tiles |
| the HAZARD band | `rail_hazard.bba` | the express, (33 - 34, 17): the tile between the steel pads and the SPIKED TRACK, at its spikes' end | The same band, as RAIL.md 9 asked ("hazard chevrons before the spiked track"): danger ahead, the reason for the steel pads behind it. A band rather than chevrons, because chevrons say "keep going" in this game's language (KEEP, BAY) |

**The places the play needs are left bare**, and `art.py --check` says so. No art pixel lies on the
top of:
- the turntable's nine cells, the shed's archway and its heart, the roundhouse road;
- every flag, the start, the four clocks' tiles and both goals;
- the two drawbridges, the steel and rubber pads, and the spiked track.

**What reads on the Hercules:**
- **The nameboards read on both cards**: black on white.
- **The red and white bands are faint**: a grey checker against white. Their dark edges carry them.

## What it costs (MEASURED: `BB_CACHE=0 art.py --price`, the play compile, no song)

The row `none` is the course with no art, as the refine left it. Every other row is the course with
ONE piece, measured against it. "ident8" is the part's 8-byte identity form, the size that binds RAIL
(SPEC.md 141.30.4.1; RAIL.md 9).

| piece | blocks | masks | records | part (RAM) | ident8 | LZ4 |
|---|---|---|---|---|---|---|
| `none` (absolute) | 909 | 187 | 1,785 | 52,185 | 58,839 | 16,276 |
| `rail_stubs` (the first placement, SUMMIT a cell lower) | +23 | 0 | 0 | +368 | +368 | +288 |
| `rail_xing` | +5 | 0 | 0 | +80 | +80 | +63 |
| `rail_hazard` | +5 | 0 | 0 | +80 | +80 | +85 |
| all three, the first placement | +33 | 0 | 0 | +528 | +528 | +406 |
| **all three, as committed** (`art.py --check`) | **+35** | 0 | 0 | **+560** | **+560** | **+438** |

The `none` row and the per-piece rows are separate compiles of the same file with lines struck. The
last row is the compile of the file as committed.

## The room left (MEASURED, except where the sum says so)

| | with the crystal (what ships) | with the tank clock (CLOCKS.md, once the tool has it) |
|---|---|---|
| the 8-byte identity form, no song | 59,399 | 59,599 |
| ...WITH the song (+2,238, a measured difference), the figure that binds | **61,637**: 3,387 under 65,024 | **61,837**: 3,187 under |
| LZ4 with the song | 17,849 (`--strict`, section 10 of RAIL.md) | about 18,156 (the tank's +339 on the same compile, less the song's in-context share) |
| masks | 187 of 256 | 179 of 256 |

The art and the clock spend 760 bytes of the binding form between them, out of about 1,450 allowed.
That leaves **3,187** for the owner (the floor was 2,500). In LZ4 the course stays under the 18,400 it
was given, and 669 under the 90 s class's 18,825.

## Wanted, not drawn (for the bytes, or for the owner's hand)

These are in RAIL.md section 9's wishlist. LZ4 binds hardest: about 250 bytes are left to the 18,400
mark, and each piece below is that much or more.

- **A station nameboard** on the station house's front face: "JUNCTION" just fits its 48 px.
  PREDICTED to cost about a stub board's 180 bytes of the binding form and 150 of LZ4.
- **A standing signal by the line.** The `sema` frame's arm is drawn in `clocks/frames.py`.
- **The peaks behind the summit**, which the refine cut for 1,478 bytes. As paint they would cost
  blocks but no records, because only the void is behind them.
- **Stone arches on the tunnel's portals.**
- **Foam on the sea wall**, beside the pop-up spikes and never on them.
- **The rack's teeth.**

The pathway icon (a locomotive or the turntable, 32 x 24) is the pathway's job, and that does not
exist yet (RAIL.md 7).
