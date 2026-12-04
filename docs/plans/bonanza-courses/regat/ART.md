# GLACIER REGATTA: signs and decals (2026-12-04, in the course; the owner may strike any piece)

*What [REGAT.md](../REGAT.md) section 9 asked the art step for, as built inside the room it named (about 1,300
bytes of RAM in the part's RECB 8 form, about 3,300 of LZ4). Everything here is IN
`apps/bonanza/courses/regat.bbc` ([sketch.py](sketch.py) writes it and imports [art.py](art.py)'s `lines()`,
so a re-emitted course keeps its art). [art.py](art.py) is the artwork's SOURCE, with
[../artkit.py](../artkit.py) the kit; the `regat_*.bba` files it writes are committed. The clocks are
[CLOCKS.md](CLOCKS.md). Looked at in the tool's own picture on both cards, never on an emulator.*

    python3 docs/plans/bonanza-courses/regat/art.py                      # write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/regat/art.py --check [--log DEMO] # ...compile both ways (the clocks as named,
                                                                         # and the clock pick installed), check the
                                                                         # clear places, print the sizes, --guide's
                                                                         # checks and the visibility audit
    python3 docs/plans/bonanza-courses/regat/art.py --png DIR            # ...and DIR/art-pieces.png, picture-*.png

![the course with its art and the clock pick, the tool's own picture](picture-cga.png)

[picture-herc.png](picture-herc.png) is the Hercules. Both pictures are drawn WITH the clock study's pick
installed (yachts and the lighthouse's lamp), to show the course as it is meant to be; the committed course file
names the tool's `crystal` until the tool has the frames (CLOCKS.md). The pictures are in the course's own inks:
`palette 1 ground 1`, so the void and every edge are the lake's dark blue.

## The pieces

![the lighthouse, the floes, the exit lane - CGA over Hercules](art-pieces.png)

Every line is in the WORLD form (SPEC.md 141.58.89, as vault/art.py's), so the pieces stay on the course
whatever the picture's origin does. All five are PAINT: no mask, no record.

| piece | file | where | what, and why it earned its place |
|---|---|---|---|
| the TOWER's stripes | `regat_tower.bba`, 32 x 21 | the two visible faces of the tower cell (35, 9), between the plinth's top (7.5) and the tower's (10) | two WHITE bands on the tower's red (magenta) faces, cyan on the shaded right face, a dark seam at each band's edge: the red-and-white lighthouse. With the lamp clock on top it is the brief's weakest shape made a lighthouse (item 4) |
| the KEEPER'S COTTAGE | `regat_cottage.bba`, 46 x 32 | the cottage `wall rect 32 8 34 9 flat 8.5`: its top, its front (+y) face and its east gable | a pitched roof (a white ridge, a lit near slope, a dithered far slope, dark eaves), two lit windows and a door on the front, a window on the gable. A block becomes a house beside the light |
| the lane's CHEVRONS | `regat_lane.bba`, 18 x 10 | the exit lane's middle tile (31, 34), between the rubber pad (30, 34) and flag 1 (32, 34) | artkit's chevrons pointing +x at the thin ice: STRAIGHT AND FAST (REGAT.md section 5's answer to the thin ice). The cracks draw themselves (each is a prop with poses), so the lane before them is where the hint goes |
| floe 1's ARROW | `regat_floe1.bba`, 18 x 10 | floe 1's run-up (45, 28) | artkit's `up_arrow`, pointing UP THE SCREEN - exactly the hop's diagonal (-x -y): this way, and Hop at the edge |
| floe 2's ARROW | `regat_floe2.bba`, 18 x 10 | floe 2's run-up (40, 23), the tile before the spring (39, 22) | the same arrow, pointing at the spring |

**What it never paints**, and `art.py --check` says so: no art pixel lies on a pad's, a flag's, the spring's,
the cup's, a clock's, a fan's, a buoy's or a crack's tile (KEEP_CLEAR in art.py) - a prop draws its own top in
every pose, and paint on it would be drawn over.

## What it costs (MEASURED: compiles of the course, no song unless said)

Each piece alone on the refine's course (`compile_course`, `BB_CACHE=0`):

| piece | blocks | part in RAM | masks | LZ4 |
|---|---|---|---|---|
| the refine's course (no art) | 916 | 55,631 | 127 | 14,629 |
| + the tower's stripes | +7 | +112 | 0 | +129 |
| + the cottage | +5 | +80 | 0 | +139 |
| + the lane's chevrons | +3 | +48 | 0 | +61 |
| + floe 1's arrow | +6 | +96 | 0 | +79 |
| + floe 2's arrow | +6 | +96 | 0 | +84 |
| **+ all five** | **+23 (939)** | **+368 (55,999)** | **0 (127)** | **+405 (15,034)** |

(The five together cost less than their sum: the two arrows are the same pixels on the same ground, so they
share blocks.) The whole course as `bbcourse.py -o` builds it, song included:

| | part in RAM (RECB 4) | its RECB 8 form | masks | LZ4 (class 18,825) |
|---|---|---|---|---|
| the refine (before) | 57,107 | about 63,723 | 127 | 15,503 |
| + the art (the course as committed) | **57,475** | **about 64,091 (933 under 65,024)** | **127** | **15,908 (2,917 under)** |
| + the clock pick installed (CLOCKS.md) | about 57,835 | **about 64,387 (637 under)** | 129 | about 16,252 (about 2,570 under) |

The RECB 8 figure is `one_part_len(model, 8)` without the song plus the song's 1,482 bytes, as REGAT.md
section 9 took it; a record is 8 bytes there, so the art (which adds none) costs the same in both forms.

**The room left, with the pick installed: about 637 bytes of RAM in the RECB 8 form and about 2,570 of LZ4.**
That is kept, not spent: the owner's hand refinement of the occluders (REGAT.md 13) moves records, and every
record counts twice in the form that binds.

## Not done, and why

- **The buoys as red and white marks** (the brief's item 2): the buoys are bumpers, props that draw themselves
  in every pose, so paint on them is drawn over; paint beside them on the lake would sit under the slalom's
  racing line and add nothing a bumper's own shape does not say.
- **Cracks drawn on the thin ice** (item 3): the cracks already draw their own lines, and each is a prop with
  poses.
- **A wind decal on the fans** (item 1): the fans' air is already drawn - the reach, the crevasse and the floes
  carry the tool's wind marks over every tile of their regions (`uses wind`), and a pennant can say nothing
  about the reach: its wind blows straight DOWN the screen. The yachts' pennants and sails (the clocks) are the
  course's wind picture.
- **A START line and a FINISH line**: budget, and a chequer on the jetty's chequered boards reads as floor.
