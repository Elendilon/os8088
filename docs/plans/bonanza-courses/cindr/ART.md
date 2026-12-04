# MOUNT CINDER: the art (2026-12-04)

Three pieces of PAINT, the balls' marks, and a clock. The paint costs **138 bytes of LZ4 and no mask**; the
clock study's pick (`cone`, CLOCKS.md) costs 361 more once the tool has it and frees 3 masks. [art.py](art.py) is
the artwork's SOURCE. It writes `apps/bonanza/courses/cindr_*.bba` (committed) and the `art` lines, which
[sketch.py](sketch.py) puts in the course (`cindr.bbc` stays generated). Every number here is MEASURED on the
tool's model with `BB_CACHE=0`. Nothing was seen on a real screen or an emulator.

*The brief is CINDR.md section 9 and the lead's: the room the refine left was **about 1,470 bytes of LZ4** (the
budget that binds hardest), 4,131 bytes of the binding form (the 8-byte identity form plus the song) and 114
masks, with at least 2,500 bytes of the binding form and a share of the LZ4 kept for the owner. So the rule here
was: say which ball each hazard is for, for the fewest bytes, and let the clock carry the volcano.*

## The pieces

![each piece in place, CGA over Hercules, zoomed (the cone clocks installed)](art-pieces.png)

| piece | where | what it says | blocks | RAM (part and ident8) | LZ4 | masks |
|---|---|---|---|---|---|---|
| `cindr_steel` | (29, 18), terrace 2 at the LAVA FLOW's head, beside the steel pad (31, 18), at the top of the all-lava column | **only STEEL walks the lava**: a black ball, a bright glint and a dim-green sheen, a lit rim | 3 | 48 | 41 | 0 |
| `cindr_glass1` | (24, 29), terrace 2, on the route's approach to the first THERMAL, beside its glass pad (23, 29) | **only GLASS rides this up**: a glass ball (a black ring lined bright, the floor through it) with an arrow up the screen out of it | 5 | 80 | 89 | 0 |
| `cindr_glass2` | (27, 26), terrace 3, in front of the second thermal's blower (27, 25) | the same, for the second thermal | 5 | 80 | 73 | 0 |
| all three | | | **11** | **176** | **138** | **0** |

*(`art.py --price`: the course with the interim crystal clocks, no song, each piece alone against no art.)*

- **Which ball each gate wants** is the course's whole language (THE MOUNTAIN SORTS THE BALLS). Every gate already
  has a pad, and a pad draws the ball it makes, but not what the ball is FOR. So each mark lies on the floor tile
  where the player meets the hazard, and shows the ball. A disc on the floor, not a standing sign: a ball rolls
  over all three tiles (the route or a branch crosses each).
- **The steel mark is at the flow's HEAD, not its foot.** The lead's note said "a steel mark at the lava flow's
  foot"; nobody approaches the flow from the foot (the route enters at the head off the geyser stair's landing,
  and the foot is where the two rubber pads turn steel back into rubber). The head is where the choice is made.
  It is on column 29, the all-lava column, not column 30, the stones' (rubber's) way.
- **None lies on a prop's tile** (`art.py --check`'s KEEP_CLEAR: the pads, the flags, the clocks, both thermals'
  blowers and their air, the first lava row, the cup).
- **On the Hercules** the steel disc is a black ball with a white glint and the glass marks a black ring lined
  white with a black arrow; the dim green and red are one grey checker there, so every form is carried by black
  and white. On the CGA's brown tiles the glass ring's bright lining merges with the tile and the black ring and
  arrow carry it.

### The pads at the flow's foot (74% against 75%): NOT fixed, and why

The two rubber pads at (29, 26) and (30, 26) show 101 of 136 px, one pixel short of the 75% mark. MEASURED: the
35 px each are under the GUARD RAIL `guard rect 30 26 31 27 side +y` (the visibility audit names its cell,
(30, 27)), not the half tile there: with that half tile made whole the pads stay at 74%; with the rail struck
both go to 100%; with the rail at its lowest legal height (1.5 units) they get WORSE (71% and 73%). Paint cannot
move ownership, so there is no paint fix. The rail is play (it keeps steel that slid past the ash on terrace 2),
so moving or striking it is the refine's or the owner's, not the art's: it is in CINDR.md section 13.

### Not done, and why

The room, chiefly the LZ4: no glow paint round the lava or the throat (both are props: paint goes beside a prop,
never on it, and a glow round the flow's edges is a dither in a dozen blocks); no smoke over the vent in the
flank (paint in the void over the eruption's flight, and the vent's mouth already draws itself); no crack paint
(the cracks draw themselves); no windsock on the rim (the gust's blower draws its air); no sky; no gate art (the
course has no gate).

## The course with its art

The tool's own picture, with the clock study's pick (`cone`) installed in-process: what the course looks like
once the tool lift is done. Until then the course ships `crystal` clocks in the same places.

![the whole picture, CGA](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

## What it costs, and the room left (MEASURED)

| | part (RAM, RECB 4, song in) | binding form (ident8 + song 1,355) | blocks | masks | records | LZ4 with the song | against 18,825 |
|---|---|---|---|---|---|---|---|
| the refine (crystal, no art) | 54,035 | 60,893 (4,131 spare) | 905 | 142 | 1,801 | 17,355 | 1,470 under |
| **as committed** (crystal and the art) | **54,211** | **61,069 (3,955 spare)** | **916** | **142** | **1,801** | **17,492** | **1,333 under** |
| the pick installed (`cone` and the art), `art.py --check` | about 54,457 | 61,397 (3,627 spare) | 930 | 139 | 1,820 | about 17,853 | about 972 under |

*(The committed row is `bbcourse.py --strict -o DIR` with the song. The "pick installed" row is the in-process
compile without the song (part 53,088, ident8 60,042, LZ4 16,773) plus the song's share measured on the committed
row (+1,369 RAM, +1,080 LZ4); ident8 plus the song's 1,355 bytes is exact.)*

Spent by the art and the clock together: **498 bytes of LZ4** (138 + 361, rounding) of the ~900 the lead allowed,
and **504 bytes of the binding form**. Left for the owner once the cone is installed: **about 972 bytes of LZ4**,
**3,627 bytes of the binding form** (2,500 was the floor) and **117 masks**.

## The checks after the art (MEASURED, `BB_CACHE=0`)

- **Compile.** `bbcourse.py --strict -o DIR` gives rc 0, no warning, nothing `accept`ed, ONE part. The route demo
  is unchanged: 1,906 steps (34.90 s), COMPLETE, 0 falls, 1 Hop (its runs are byte-for-byte the refine's; only
  the header's course identity moved).
- **Branch runs**, regenerated with `autopilot_run(c, branch=...)`: STONE 2,045 steps (37.2 s) and SLOW 2,228
  (40.5 s), each reaching the cup with 0 falls; both logs' runs are byte-for-byte the refine's.
- **`--guide --log`, each log alone, both cards** (the same in-process with the cone installed, `art.py --check`):
  G9 and G10 pass. Route demo: G1 34.7 s, G3 4 flights 0 panned, G11 no clock touched, G12 6.4 s CGA / 6.6 s
  Hercules. STONE: 37.2 s, 5 flights 0 panned, no clock touched, 7.9 / 7.4 s. **SLOW: the refine's known CGA G3
  red (8 columns in the thermal-2 flight) is unchanged**, and the art does not touch it; its CGA G12 (15.3 s) is
  behind the G3 refusal and the clocks did not move.
- **Visibility on the RECORDED runs** (demo, STONE, SLOW), both clock forms: **0 hidden stretches over 0.5 s on
  every run**; 2 of 17 marks BELOW (the two foot pads, above).
- **Clocks' hidden runs** (CLOCKS.md): cone 1, 9, 9 gu against the bound 16.
- **`--selfcheck --only art,courses,clockrule,clockvis,palette,budget,blocks,dither`**, CINDR alone, `-j 2`: 75 ok,
  5 FAIL lines, none new: item 3's MOUTHS on the 2 x 2 throat (the refine's) and four the list's (the lift's slab,
  the retired re-stamp, TRIAL's and MOON's clock controls). CINDR.md section 10.
- **Not re-run:** the whole selfcheck and the camcheck. The art moves no floor, prop, clock position or way.
