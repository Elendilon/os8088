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
| the picture's RIGHT margin 9 tiles -> 4 (`width 96` -> `88`); the left margin and the `origin` stay, so the camera's 64 px lattice is unchanged (a left margin of 3 is refused: the reach needs 3.5) | the map 15,936 -> 14,256 bytes of RAM, about 60 - 100 LZ4 | yes |
| the MARQUEE (the 2-unit box on the backglass: decoration no ball reaches) | with the margin: LZ4 -100 in all, -1,668 of the 8-byte identity form | yes: the JACKPOT sign on the backglass is the head now |
| the lane and ramp floor ARROWS (art) | about 6 - 8 blocks, 75 LZ4 each (PREDICTED from their blocks: 37 blocks for four pieces measured +435 LZ4) | struck: the boosts under them draw arrows of their own. `PIN_ARROWS=1` brings them back |

## 2. The pieces

PENDING

## 3. What it costs

PENDING

## 4. What was not done, ranked by cost

PENDING
