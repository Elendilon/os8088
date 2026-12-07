# THE BIG TOP: the art (2026-12-04)

Three pieces of PAINT and a clock. Together they spend **446 bytes of LZ4 and no mask** on the art, and the clock
study's pick saves masks (CLOCKS.md). [art.py](art.py) is the artwork's SOURCE. It writes
`apps/bonanza/courses/btop_*.bba` (committed) and the `art` lines, which [sketch.py](sketch.py) puts in the course
(`btop.bbc` stays generated). Every number here is MEASURED on the tool's model with `BB_CACHE=0`. Nothing was
seen on a real screen or an emulator.

*The brief is BTOP.md section 9: "the three wires' language", a big top in red and white, the centre ring. The
room the refine left was **23 masks and about 1,070 bytes of LZ4**, so the rule here was a few pieces that say
"circus" for the fewest bytes, and every piece paint (paint costs blocks and no mask; SPEC.md 142.23.2).*

## The pieces

![each piece in place, CGA over Hercules, zoomed (the drum clocks installed)](art-pieces.png)

| piece | where | what it says | blocks | RAM | LZ4 | masks |
|---|---|---|---|---|---|---|
| `btop_steel` | the high platform's front row, (8, 8), at the HIGH WIRE's mouth beside the steel pad | **a STEEL ball walks this wire**: a dark ball, lit cyan at its upper left, a white glint | 4 | 64 | 37 | 0 |
| `btop_rubber` | (11, 8), at the LOW WIRE's mouth | **a RUBBER ball hops this one**: red, a white band round it, a glint | 6 | 96 | 78 | 0 |
| `btop_bunting` | under the top edge of the CENTRE RING's two visible faces (the drum at z 8) | **the circus**: a string of pennants, white ones and red ones outlined, hung round the finale's ring | 26 | 416 | 329 | 0 |
| all three | | | **36** | **576** | **446** | **0** |

*(`art.py --price DIR`: the course with the interim `ball` clocks, no song, each piece alone against no art.)*

- **The wires' balls are the course's whole language** (BTOP.md 9). Three wires leave the high platform side by
  side, and each is true for one ball. The net's mouth is the glass pad itself, which draws the ball it makes, so
  the other two wires get a disc on the floor of the tile in front of them. The disc lies on the floor, not on a
  standing sign, because a ball rolls over these tiles, and a standing sign would be drawn under a ball behind
  it. Neither disc is on a prop's tile: the pads, the blower and the flag are all clear (`art.py --check`'s
  KEEP_CLEAR). On the Hercules the steel disc is a black ball with a white glint, and the rubber disc is a grey
  ball with a white band. Both cards tell them apart.
- **The bunting** hangs from the ring's top edge on its +y and +x faces. A pennant is a cell wide and 1.6 units
  deep. The white pennants carry the pattern on the Hercules, where the red is one grey checker. The red ones
  are the face's own red with a dark outline. The +x face skips the cell where the plank into the ring abuts it.
  Nothing stands in front of the faces' top band (the ringside lane and the balcony are 24 px or more below it),
  and no ball is ever behind a face, so painting there is safe.
- **Not done, and why** (the room): no sawdust (a dither in every block of two platforms is hundreds of bytes for
  texture); no stripes on the hoops (archways draw themselves); no bunting on the high wire (the blower's gusts
  are drawn already, and the wire is a prop region); no sign at the net (its pad is its sign); no big-top tent in
  the void (MEASURE-before-sky: none of the void corners is in a window long enough to be worth its blocks);
  and no gate art (the course has no gate).

## The course with its art

The tool's own picture, with the clock study's pick (`drum`) installed in-process: what the course looks like once
the tool lift is done. Until then the course ships `ball` clocks in the same places.

![the whole picture, CGA](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

## What it costs, and the room left (MEASURED)

| | part (RAM, with the song) | blocks | masks | records | LZ4 with the song (`--sizes`) | against 18,825 |
|---|---|---|---|---|---|---|
| the refine (crystal, no art) | 56,223 | 894 | 233 | 1,917 | 17,753 | 1,072 under |
| **as committed** (the `ball` interim and the art) | **56,687** | **923** | **230** | **1,927** | **18,232** | **593 under** |
| the pick installed (`drum` and the art), `art.py --check` | about 56,807 | 940 | 224 | 1,918 | about 18,358 | about 467 under |

*(The "pick installed" row is the in-process compile without the song (part 55,553, LZ4 17,397), plus the song's
measured share from the committed row (+1,254 RAM, +961 LZ4).)*

Once the drum is installed, the room left for the owner's occluder work is **32 masks of 256**, about **467 bytes
of LZ4** against the class budget, and about 8.2 KB of the 65,024-byte part.

## The checks after the art (MEASURED, `BB_CACHE=0`)

- **Compile.** `bbcourse.py -o DIR --strict` gives rc 0, no warning, and nothing `accept`ed. ONE part. The route
  demo is unchanged: 2,416 steps (44.23 s), COMPLETE, 0 falls, 1 Hop.
- **Branch runs.** `measure.py --runs DIR` regenerates the branches' logs. They are unchanged: STEEL 3,139 steps
  (57.1 s) and LOW 2,441 (44.4 s), each 0 falls and 5 flags.
- **`--guide` over the three logs, CGA and Hercules.** G9 and G10 pass. G3 is 4, 7 and 7 flights, 0 panned on
  both cards. G11: no clock touched. G12 is 10.4 / 14.1 / 10.5 s (CGA) and 5.7 / 6.1 / 5.1 s (Hercules). All of
  this is identical to the refine's. It is identical again with the drum installed (`art.py --check --log`).
- **Visibility.**
  - 0 of 31 marks are BELOW, both ways.
  - The route has 0 hidden stretches over 0.5 s.
  - The DEMO-LOG audit (`visibility(c, demo=log)`) finds stretches over 0.5 s on the logs. Route demo: 0.59 s and
    0.79 s. STEEL: **3.13 s**, 0.79 s and 0.79 s. LOW: 0.59 s and 0.75 s.
  - All of them are in the ring of fire's lane at (16, 24 - 26) and (16, 31 - 33), hidden behind the lane's +x
    side at (17, 26) and (17, 33). The 3.13 s is the STEEL run waiting at flag 2 for the spikes to drop.
  - **These come from the refine, not the art.** The same audit on the course with `crystal` clocks and no art
    gives the same numbers (0.59 s and 0.79 s on the route demo). The refine's report counted the route's audit
    only.
  - This is occluder work, so it is left for the owner (BTOP.md section 13).
- **`--selfcheck --only art,courses,clockrule,clockvis,palette,budget,blocks,dither`**, BTOP alone, `-j 2`: see
  BTOP.md section 10.
- **Not re-run:** the whole selfcheck and the camcheck. The art moves no floor, prop, clock position or way.
  Re-emitting the course changes only the `art` lines and the clocks' `frame ball` clauses, and the runs and
  `--guide` are byte-for-byte the refine's figures.
