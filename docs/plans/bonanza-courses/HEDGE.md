# COURSE HEDGE, "Hedgehop Gardens": design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline ([README.md](README.md)
section 3): the prototype of [protos/](protos/README.md) (`protos/hedge.bbc`, its sheet
`protos/hedge.png`), fitted to the engine's constraints. `apps/bonanza/courses/hedge.bbc` says `guide`
and passes every check a shipped course is held to (section 10). **NOT in the build**: no `BZ_COURSES`
entry and no pathway pad. `hedge/sketch.py` writes the course (`--bbc --force`) and draws the sheet;
`hedge/measure.py` makes section 3's numbers (its output is `hedge/measure.txt`). Distances are tiles
and heights are units; the cells are the engine's own. A number marked MEASURED was run on the tool's
model (`bbcourse.Physics` and its camera), never on an emulator and never by a player; one marked
PREDICTED is arithmetic. Section 11 is what refinement changed and why, section 12 each risk's outcome,
section 13 the owner's playtest list.*

*ART (2026-12-04, the step after the song; section 17, [hedge/ART.md](hedge/ART.md),
[hedge/CLOCKS.md](hedge/CLOCKS.md)): three pieces of paint - the JUMP's arrow, chevrons to the ha-ha,
two lily pads - and a clock study whose pick, a STANDARD ROSE that loses its roses down the course, is
drawn, priced and checked but waits for the tool's lift (the course ships `crystal` until then).
**What binds this course is its one part's 8-byte identity form WITH the song** (SPEC.md 141.30.4.1):
**64,233** of 65,024 before the art, so the art had 791 bytes; it is **64,537** now (487 under), and
64,489 with the rose. The first draw (topiary on the piers, roses on the pillars, a wrought-iron gate,
six pads) put the course in TWO PARTS and was cut back; the struck pieces are kept in `hedge/art.py`.
Every section 10 check was re-run with the art in and passes (section 10's numbers are the course with
its art). The refine's "9,295 to spare" (section 9) was the 4-byte part: it never bound.*

**The idea.** A formal garden whose hedges are a LADDER OF HEIGHTS over the path: 3/4 of a unit (any
Hop clears it), 1 unit (a good Hop: the Hop held for its boost), 1.5 (the Hop and its boost at the one
moment, or the JUMP pickup's Hop) and the yew (a wall: nobody's). A long way round for a beginner, and
a straighter line for every hedge the player dares. Rubber only.

| field | value |
|---|---|
| place | MEDIUM, the prototype set's course 5 (not yet on the pathway) |
| world | a formal garden: a gate terrace, a lower garden (the parterre and the knot), the lily pond in its corner, an upper garden up the screen (the tall hedge, the rose walk, the fountain lawn, the ha-ha) and the gazebo |
| ball | RUBBER from start to finish. No pad |
| finishes | ONE: the gazebo's cup, behind the gate the gardener's key opens |
| families | `gate life pickups spike turntable water` (five; the compile accepts them: no family limit is met) |
| new to the pathway | the HOP LADDER as a place: hedges of four heights, each one a measured rung; a respawning JUMP pickup in front of the one hedge only it makes easy |
| target time | `target 90`, `limit 99`. MEASURED on the model: the route demo **49.2 s** (2,688 steps), no fall, 1 Hop; the GOLD line **38.9 s** (2,139 steps), no fall, 3 Hops. A first clear PREDICTED 65 - 80 s |
| palette | `0 ground 1` (the prototype's) |
| clocks | 4: the gate terrace, the knot's south corner, the pond's north corner, the lower lawn. The art step's pick a STANDARD ROSE in a pot (`rose0`..`rose3`, [hedge/CLOCKS.md](hedge/CLOCKS.md)), not yet in the tool: `crystal` until then |
| song | `music hedgehop` (section 16: the song step's) |
| the one new idea | **the better the Hop, the straighter the line.** Every hedge on the long way can be gone round; every one has a height that says which Hop clears it |
| picture | **960 x 648 px** (`width 120`, `origin 688`). ONE part, **56,033 bytes** with its song and art, 168 masks, LZ4 15,739; the 8-byte identity form with the song **64,537** of 65,024 (it binds: section 10) |
| art | the JUMP's arrow, chevrons to the ha-ha, two lily pads ([hedge/ART.md](hedge/ART.md)) |

![the course as built: the engine's own picture, the route demo in red, the GOLD branch in cyan](hedge/map.png)

![the GOLD run drawn as the route](hedge/map-gold.png)

![the prototype's sheet (the pen-in)](protos/hedge.png)

## 1. The course, section by section

```
                         (topiary)        THE GAZEBO (cup)
                                         gate + two 1/2 steps  (clock: lower lawn)
      yew  bridge -- the HA-HA (2-tile ditch, far lawn 1/2 down) -- [gold: hop it onto sand]
           |      FOUNTAIN LAWN   flag 2          |
           |      KEY (on sand)                   | ROSE WALK (1 wide, two rows of thorns in step)
      yew  |   ==== the TALL HEDGE 1.5 ====  JUMP | flag 1
           |   the walk ------------------------- +
      (clock: pond)                                  
      promenade  STONES (an L, flush)  water    jetty   KNOT: outer ring 1, inner 3/4,     PARTERRE     GATE
      (life)     ...............................   <--  SUNDIAL (3x3 turntable), flag 0 <-- (3 raised    terrace
                                                        two hourglasses in dead ends        beds, 3/4)  (start, clock)
                                                    (clock: knot)
```

| | section | what it does | why |
|---|---|---|---|
| S | **the gate terrace** | 3 x 5, railed, two urns (bumpers). The start (38, 36), the first clock | a safe start: every arrow held 12 s ends at rest (section 3) |
| P | **the parterre** | three box beds 5 x 3, each RAISED 3/4 (its hedge and its bed one top), mitred to an octagon. Walks between and round them; the side beds are flower beds and springy | the ladder's lowest rung, everywhere: any Hop gets up on a bed and rolls off the far side. The long way takes the walk between two beds |
| K | **the knot garden** | 9 x 9: an OUTER ring at 1 unit with two spokes that cut the walk into an east half and a west half; an INNER ring at 3/4 on the sundial's two back sides; the SUNDIAL, a 3 x 3 quarter-turn table round a fixed hub. Flag 0 on the east walk, one tile wide. An hourglass in each dead end | the long way's one real demand (the brief's "one more"): in at the east gate, ride the sundial's hub, out at the west. The gold line hops the outer ring (1 unit) on the axis instead |
| L | **the lily pond** | an L of water along a line of 13 stepping stones laid edge to edge, flush with the water; a jetty at its east end; the promenade (lawn, three urns, a life in its far corner) round its far sides | three answers: roll the stones (both lines do), swim (rubber floats, slowly), or the promenade. The water was a 9 x 9 pond in the pen-in: section 11 |
| T | **the tall hedge** | 1.5 units, x 7 - 18 at y 27, across the whole upper garden. The JUMP pickup on the walk before it at (15, 28), respawning | the ladder's top rung: the Hop and its boost at one moment (54 ms of window), or the JUMP pickup's Hop (309 ms) |
| R | **the rose walk** | the way round the tall hedge's east end: one tile wide over the void, two rows of pop-up thorns IN STEP (y 24 and 22), flag 1 at its foot. Rose pillars on its far side | the long way's danger, and the only thing on it that kills. Timed, not jumped |
| F | **the fountain lawn** | behind the tall hedge. The fountain's jet on the axis, flag 2 on its east side, the gardener's KEY two tiles behind the hedge on the axis at (13, 24), sand in front of it | where both lines meet. The sand is where a ball that came over the top lands dead |
| H | **the ha-ha** | a ditch two tiles wide across the lawn; the far (lower) lawn half a unit down. A bridge at its west end by the yew; sand where the gold line's Hop lands | a running Hop across, or the bridge |
| G | **the gate and the gazebo** | the gate on the first of two half-unit steps; the gazebo a 5 x 5 octagon, railed; the cup at (13, 9); topiary behind | the finish: two steps every ball rolls up, and the cup holes a slow ball only |

### The two lines

| | the long way (the route demo) | the gold line (`branch GOLD`) |
|---|---|---|
| parterre | the walk between two beds | the same (section 11: a Hop here panned the camera) |
| knot | east gate, the sundial's hub, west gate | east gate, the hub, then HOPS the outer ring (1 unit) at y 38 |
| pond | the stones | the stones |
| tall hedge | round it by the rose walk, through the thorns, flag 1 | the JUMP pickup on the diagonal, OVER it, onto the sand |
| ha-ha | the bridge at its west end | a running Hop straight across, onto the sand |
| gazebo | the two steps, the cup | the same |

## 2. Flags, clocks and the camera

- **Flags (3, all rubber)**, each before what kills, on a tile every ball crosses:

  | | cell | where | before |
  |---|---|---|---|
  | 0 | (28, 36) | the knot's east walk, one tile wide | the sundial |
  | 1 | (19, 27) | the rose walk's foot | the thorns |
  | 2 | (16, 21) | the fountain lawn's east side, which both lines cross | the ha-ha |

  The GOLD line touches flag 0 only (it goes over the tall hedge, not round it, and crosses the lawn
  west of flag 2). NO TRAP passes from the start and from each flag (section 10).
- **Clocks (4)**: the gate terrace (39, 34); the knot's south corner (24, 43) on a tile of its own;
  the pond's north corner (11, 30), by the stones' end and the walk to the roses; the lower lawn
  (18, 15). G9: the start sees clock 0. G10: no two in one window. G11: no run touches a clock. G12:
  the longest stretch with no clock in view is **14.2 s** on the CGA and 10.3 s on the Hercules on the
  route demo, 11.1 s and 10.3 s on the GOLD run (MEASURED, `--guide`). The pond clock was at (8, 31) in
  the pen-in; there the route went 28.5 s without a clock in view (section 11).
- **The camera** (G2, G3), MEASURED on both runs and both cards: **5 flights on each run, 0 panned.**
  - **`origin 688` is chosen, not free.** The reach needs at least 672 (at 656 cell (4, 44)'s
    footprint starts at -8 px) and the 960 px picture allows 720 at most; of 672, 688 and 704 only 688
    puts no pan under a Hop of the gold line on either card.
  - **The gold line's Hops are taken on the screen's vertical where they can be.** A move along one
    tile axis moves the picture sideways and a move on the diagonal (-x and -y at once) does not, so
    the JUMP is taken on the diagonal and its flight over the tall hedge pans no column.
  - **Every planned landing is dead**: sand behind the tall hedge and beyond the ha-ha. A rubber ball
    landing on lawn bounced 1.7 s (the JUMP) and 2.7 s (the ha-ha) with the camera panning under it.

## 3. What was MEASURED on the model

*`hedge/measure.py` on the course file as it stands; its full output is `hedge/measure.txt`. "The
pair" is the two keys that move the ball along a tile axis. A window is given in steps of the press
and in ms (a step is 18.3 ms).*

- **The Hop ladder** (a lab: the hedge one tile thick, three wide, its top ice; rubber from rest seven
  tiles before it, the pair held, the Hop pressed on step i):

  | height | a TAP clears | the Hop HELD clears | with the JUMP pickup, held |
  |---|---|---|---|
  | 1/2 | rolled over | rolled over | rolled over |
  | 3/4 | 345 ms | **1,127 ms** | 1,527 ms |
  | 1 | 127 ms | **709 ms** | 1,236 ms |
  | 1.25 | never | 290 ms | 1,000 ms |
  | 1.5 | never | **145 ms** | **890 ms** (a tap: 490 ms) |
  | 1.75 | never | never | 709 ms |
  | 2 | never | never | 472 ms |
  | 2.25 | never | never | 200 ms |

  So the rungs the garden uses are 3/4 (any Hop, a tap mostly), 1 (the Hop held), 1.5 (the held Hop
  at one moment, or the JUMP easily); the yew (2.25 and walls) is nobody's.
- **Ice on a hedge's top.** A ball that lands on a 3/4 or 1 unit hedge in the lab, 9 s later: ice and
  lawn tops give the same outcomes to within a few runs of 300 (3/4: back 185 both, over 71 / 84, the
  goal 44 / 30; 1 unit: identical). **Ice stays** for the look: it changes nothing a ball does.
- **The tall hedge** (1.5, y 27), from rest on the walk at y 29, the pair -y held: from (12, 29) the
  held Hop clears from **54 ms** of presses; from (15, 29), over the JUMP pickup, **309 ms** held and
  163 ms tapped; from (18, 29) never. Rolling along the walk from (8, 29) to the pickup and then -y,
  509 ms. The pair alone from (15, 29) ends at rest on (15, 28): the hedge stops it.
- **The stepping stones** (13, flush with the water, laid edge to edge): **no Hop is needed**, a ball
  rolls them. From rest on each, the pair to the next: a press of 327 ms (tapped) or 218 ms (held) is
  the window to keep to the stone line. A Hop from the jetty lands on the first stone from 945 ms of
  presses. Swimming: from the jetty the pair -x stops after 2.3 s at (11, 36), on the promenade.
- **The ha-ha** (2 tiles, the far lawn 1/2 down), the pair -y from rest: from two tiles before it the
  held Hop crosses from **109 ms** (74 of 80 presses fall); from four tiles before it from **472 ms**
  (54 of 80 fall). A running Hop, then. The bridge: across in 1.9 s.
- **The gazebo's steps** (two, 1/2 unit each, the gate on the first): without the key the ball stops
  at (13, 14) at the gate; with it, up in **1.35 s**, and let go there it ends at (13, 7): the cup lips
  out a fast ball. 3/4 steps one tile deep (the pen-in's) were not climbed from rest by any Hop the
  model was given.
- **The sundial** (a quarter turn every 64 steps): east gate to the hub, from 59 of 128 phases (2.1 s
  of every 2.3); hub to the west gate, from 60 of 128; **straight across without stopping, 10 of 128**.
  A ball at rest on the hub stays there from 64 of 64 phases (5.5 s each).
- **The rose walk's thorns** (period 128, up 64): from rest on flag 1 the pair -y held carries the ball
  through both rows from **48 of 128 phases** (1.7 s); from the cell before either row, 32 of 64.
- **The start.** Each of the eight arrows and pairs held 12 s: all eight end at rest. No fall.
- **Every arrow from rest on every tile** (604 tiles, 12 s each): one tile no arrow leaves, (13, 13),
  the gate's own cell without the key. The falls come from the rose walk, the sundial's cells and the
  lawns beside the ha-ha and the stair: the edges the design chose (`measure.txt` lists them by count).
- **NO SOFTLOCK** (the key held; moves of one arrow or pair, with or without a Hop, held 0.5 - 5.5 s):
  **the goal is reachable from all 604 tiles**, with no fall from 597. The seven that need a fall are
  three thorn cells and four sundial cells. (The pen-in's SUNK beds were 9 tiles no move ever left:
  section 12, H9.)
- **The whole course.**
  - The route demo: COMPLETE, 2,688 steps (49.2 s), exit 0, **0 falls**, 1 Hop (the autopilot's own,
    over nothing, at the rose walk's top corner), 3 of 3 flags. It stands 2.6 s before the sundial,
    1.8 s on its hub and 1.7 s before the thorns.
  - The GOLD line: 2,139 steps (38.9 s), exit 0, 0 falls, 3 Hops (the knot's outer ring, the tall
    hedge with the JUMP, the ha-ha), 1 of 3 flags.
  - Times along the route demo: flag 0 7.4 s, the sundial's hub 10.9, the jetty 18.0, the last stone
    of the row 21.4, the walk 24.6, flag 1 27.4, flag 2 33.6, the key 36.4, the bridge 41.2, the lower
    lawn 45.4, the gate 46.4, the cup 48.9.

## 4. Balls, surfaces, lifts

- **Rubber only** (G13): the course is the Hop, and the Hop is rubber's.
- **Surfaces**: ice on every hedge's top (the look; section 3); bounce on the two side beds (flowers,
  springy); sand in three places a ball lands dead: in front of the key (behind the tall hedge), and
  the lower lawn's middle beyond the ha-ha.
- **Lifts**: none. The sundial is a turntable.

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the sundial | a 3 x 3 table turning a quarter every 1.2 s, its hub fixed; the outer ring all round | ride it to the hub and wait (64 of 64), then off to the west; or hop the outer ring on the axis (1 unit: the Hop held) |
| the stones | a line of stones in the water | roll them; swim; or go round by the promenade |
| the tall hedge | 1.5 units across the garden, the JUMP pickup before it | the rose walk round it; the JUMP's Hop (309 ms); the held Hop at one moment (54 ms) |
| the thorns | two rows that pop together, a flag before them | wait on the cell before them, go as they drop (32 of 64) |
| the ha-ha | a ditch with a lower far side, a bridge at its end | the bridge (1.9 s); a running Hop from four tiles back |
| the cup | in the gazebo, up two steps | arrive slowly: a ball rolled straight up the steps lips out |

## 6. The place on the curve (CD2)

MEDIUM. Nothing on the long way asks for a Hop, and the one thing that kills is a pair of thorn rows
behind a flag. What the course teaches is the ladder itself: every hedge says its height, and every
height has a measured Hop.

- **The one new demand**: read a hedge's height and choose the Hop for it (or go round).
- **Help given**: every hedge can be gone round; the JUMP pickup respawns; the planned landings are
  sand; the thorns are in step, so one wait passes both; the sundial's hub is a safe place to stand.
- **Help a later course can remove** (G21): the way round; the pickup; the sand; rows of thorns out of
  step; a 1.25 rung (held, 290 ms) with no pickup.

## 7. The pathway

Nothing is wired. A pathway step adds a `pad` and one `route` keyed (HEDGE, 0), as for any one-exit
course. The GOLD line is the same exit.

## 9. The art and music wishlist

### The song (for the music agent)

- **Mood**: an English formal garden on a summer afternoon: clipped, symmetrical, a little prim, and
  one ball hopping through it. Light, not grand.
- **Feel**: a dance in three or a skipping 6/8; the motif is a hop that GROWS (a small leap, a bigger
  one, a bigger one) and one that does not make it, for the yew. Harp, flute, a plucked bass.
- **On the PC speaker**: the motif's leaps are the arrangement: a low note, the leap, back.
- **Length**: the route demo is 49 s and the GOLD line 39 s; a first clear is PREDICTED 65 - 80 s and
  the limit is 99. The beats along the route are in section 3 (the sundial at 7 - 13 s, the stones at
  18 - 24 s, the thorns at 28 - 30 s, the key at 36 s, the gazebo at 46 s).
- The sundial turns every 64 steps (1.17 s) and the thorns every 64 (up 1.17 s, down 1.17 s): a song
  at 102.4 beats a minute (a 16th of 8 sub-ticks) puts each on a bar line (KEEP.md section 9, C12, for
  why only the TEMPO can be tied).

### The art (for the art agent)

- **Theme**: green hedges, gravel paths, yew walls and topiary, a stone gazebo, roses, a lily pond.
- **Clocks (4)**: a SUNDIAL face or a garden clock on a post; the pond's might be a frog on a stone.
  What is behind each head is read off `hedge/map.png`.
- **The gate** (one tile, channel ring): wrought iron, the ring as its lock; it opens onto two steps.
- **The hedges' faces want their HEIGHT readable**: 3/4, 1 and 1.5 must look different (a clipped
  cap line, a thicker band, a dark top), since the ladder is the course.
- **Decals**: the parterre's flower beds (on the raised beds' tops), lily pads on the water, roses on
  the rose walk's pillars, a sundial face on the turntable's hub, the key's sand as gravel.
- **Limits**: 168 masks of 256 (88 to spare); LZ4 15,459 against the class's 18,825 (3,366 to spare);
  the part 55,729 of 65,024 (9,295). *(The art step found the 9,295 is the 4-byte part and does not
  bind: the 8-byte identity form with the song was 64,233, 791 bytes of room. Section 17.)* `origin 688` is the one lattice that passes G3: the picture
  cannot widen (960 px is the reach's room at this origin). Re-run the compile and `--guide` with both
  logs after any art (section 15).

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `rose0` - `rose3`; hedge/CLOCKS.md).
MEASURED with it, `BB_CACHE=0`: ONE part, **55,985** bytes in RAM (RECB 4, the song in); the **8-byte form
63,343 + the song's 1,129 stored = 64,472, 552 under 65,024** (the binding figure; 64,520 with the stock
crystal); 771 blocks, **167** masks, 2,226 records; LZ4 **15,858** with the song; `--strict` rc 0, no warning;
the route demo 2,688 steps (49.21 s), COMPLETE; the GOLD run (`measure.py --gold`) 2,139 steps (38.9 s);
`--guide` over both logs: G1 48.9 / 38.9 s, G3 5 flights 0 panned, G9, G10, G11 no clock touched, G12 14.2 /
11.1 s CGA and 10.3 / 10.3 s Hercules. Visibility: 0 of 2 marks below, 0 hidden stretches over 0.5 s on the
route, the route demo and the GOLD run.

| check | result |
|---|---|
| the compile (`bbcourse.py --strict --jobs 2 -o DIR hedge.bbc`, about 2.5 min) | rc 0, no warning, nothing `accept`ed |
| the part | ONE part, **56,033 bytes** of 65,024 with the song and the art: map 19,440, 773 blocks, 2,220 occluder records, **168 masks** of 256 (no `masks banded`, no `noocclude`), grid 8,421, props 3,544, the song 1,138 (55,729 and 754 blocks before the art) |
| **the ONE-part rule's binding form** (SPEC.md 141.30.4.1) | the 8-byte identity form **63,391** without the song (`one_part_len(model, 8)`, the art's `--price`), **64,537 with it** (the song's 1,146 added): **487 under 65,024**. 64,233 before the art; 64,489 with the rose clock installed |
| the course budget (reported, never refused) | LZ4 **15,739** against the 90 s class's 18,825: under (3,086 to spare); LZB 12,877 (`--sizes`; 15,459 and 12,623 before the art) |
| the occluder pass | at most 5 records in a block, 30,160 clocks (bound 50,050), 62 in a block row (128) |
| NO TRAP | no refusal: the start and the three flags |
| `finish_reach_rule`, `finish_clock_rule` | pass |
| visibility | 0 hidden stretches over 0.5 s; the ball over half hidden on 89 of the visibility run's steps, wholly on 23, never for long. With the art, on the RECORDED runs too (`visibility(c, demo=log)` on the route demo and the GOLD log, `art.py --check --log`): 0 of 2 marks below, 0 hidden stretches over 0.5 s on each |
| `--guide`, the route demo and the GOLD run (`--log BZDHEDGE.BIN --log BZDHEDGE-GOLD.BIN`), both cards, re-run with the art and both logs re-made | G1 48.9 s and 38.9 s; G3 5 flights and 5, **0 panned**; G9; G10 4 clocks; G11 none touched; G12 14.2 s / 10.3 s and 11.1 s / 10.3 s |
| the route demo | 2,688 steps (49.2 s), rubber, COMPLETE, 0 falls, 0 returns, 1 Hop, 3 of 3 flags, 1,808 bytes |
| the GOLD run (`measure.py --gold DIR`) | 2,139 steps (38.9 s), exit 0, 0 falls, 3 Hops, 1 of 3 flags (re-made with the art: the same) |
| the ART step's selfcheck (`--selfcheck --jobs 1 --only art,courses,clockvis,clockrule`, HEDGE alone) | 43 ok, 3 FAIL, all the one-course list's: the retired re-stamp's shipped demos, TRIAL's clock controls (two). None names HEDGE. The whole selfcheck and the camcheck were NOT re-run for the art: it moved no floor, prop, clock or way (the re-emitted course differs from the refine's only in its three `art` lines and their comment), and the route demo replays the same 2,688 steps |
| `--selfcheck` on this course alone, KEEP's 24 sections and `water` (`courses`, `gaps`, `routes`, `camcheck`, `clockvis`, `flags`, `hud`, `demos4`, `inc`, `compact`, `dither`, `budget`, `clockrule`, `av`, `guard`, `kit`, `width`, `blocks`, `camstop`, `reachpath`, `gate`, `spike`, `tilt`, `turn`, `water`; 3 min) | **314 items green**. The 10 red are the list's, not the course's, the same ten KEEP's sheet names: an AUTHOR course, moving air, a lift's slab, a pre-clock demo, TRIAL's and MOON's clock controls (three items), the pathway's ROLL (`path.bbc`'s pad 0), MILL's two stops, and the reach's red arm. None names HEDGE |
| `--selfcheck` on this course alone, ALL 69 sections (50 min on a shared machine) | ends rc 1 without a tally: four sections RAISE on a one-course list (`path`: pad 0 plays ROLL; `pool`: no HOP; `clockocc` and `clockdig`: no FIRST). The list's, not the course's; every section that printed about HEDGE printed it clean (no hidden stretch, the clock rule, the cup's lip-outs, the split cells) |
| the camera's guarantees (`--camcheck --jobs 1`, the 13 courses of `BZ_COURSES`, the 9 test courses and HEDGE; 501 s of checks) | **12 items green, 1 red, not HEDGE's**: guarantees 1 - 3 over 74 runs (134,662 frames), the two-row check, every tube exit, the side check, MILL's ramp bottom, all seven controls red. The red is the DITHER MAP: 0 of 2,122 and 0 of 2,069 samples reverse a pan at taps of 8 and 15 steps, **1 of 1,959 at 25**, the sample unnamed. `bbcourse.cam_dither` on HEDGE's route demo alone: **0 of 523** (93 / 88 / 85 on the CGA, 90 / 85 / 82 on the Hercules), so the sample is another course's (BAY's and REGAT's refines met the same one) |

**Not run here, named for the pass that wires the course in** (they are emulator or soak rows):
`bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`, `bonanzaperf`,
`bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

*The pen-in is `protos/hedge.bbc` and its sheet `protos/hedge.png`.*

| | the pen-in | as refined | why |
|---|---|---|---|
| **the part** | TWO parts: one of 70,551 bytes | ONE, 55,729 | the 9 x 9 pond alone was ~870 occluder records (a swimmer is drawn half under the surface) and 2.6 KB of water props. Cut by the pond's L, the paved fountain and a narrower picture |
| **the picture** | 1,024 px wide (`width 128`, `origin 704`), at the limit | 960 x 648 (`width 120`, `origin 688`) | 1,296 bytes of map; and the origin is G3's (section 2) |
| **the knot** | four parallel hedges | two rings round a turning sundial, two spokes, an hourglass in each dead end | the brief's "a knot, not four hedges", and the long way's one more real demand |
| **the pond** | 9 x 9; seven stones a quarter unit proud, a tile of water between each; a SWIM branch drawn on the sheet | an L along 13 stones laid edge to edge, flush | bobbing from stone to stone was a flight under a pan (G3); flush stones are rolled. Swimming is still there (2.3 s from the jetty) but not a drawn line |
| **the fountain** | a basin of water | a paved round with the jet | 8 cells of swimmer occluders and four water props |
| **the key** | (13, 26), behind the 1.5 hedge's face | (13, 24), on sand, two tiles back | the hedge hid the key's cell; and the sand lands the JUMP's ball dead |
| **the JUMP pickup** | on the axis | (15, 28), two tiles east | taken on the diagonal its flight pans no column (G3) |
| **the rose walk** | three rose arches over it | NO arch; two rows of thorns in step; rose pillars on the far side | an archway's near post hides its own cell and the one behind: every placement tried (y 27, 26, 25, 23, 22, 20) hid a waiting ball 0.53 - 1.68 s. Thorn rows at (24, 20) and (26, 22) made the route fall 12 - 13 times, (22, 20) made it Hop up the walk, (21, 20) took 96 s, (24, 21) and (22, 21) met a Hercules pan; (24, 22) passes |
| **the parterre's beds** | sunk beds inside a 3/4 box ring | RAISED: bed and box one top | a ball hopped into a sunk bed's one-tile trough could never hop out (H9) |
| **the gazebo's steps** | three, 3/4 each | two, 1/2 each | 3/4 steps were not climbed from rest by any Hop measured; the finish should not be a fiddle on the long way |
| **the ha-ha** | its landing lawn | sand where the gold line lands | a rubber ball bounced 2.7 s with the camera panning (G3) |
| **the pond clock** | (8, 31) | (11, 30) | G12: 28.5 s with no clock in view; at (17, 31) it shared a window with the knot clock (G10) |
| **the GOLD line** | hops the parterre too | goes round the parterre; hops the knot's outer ring, the tall hedge (with the JUMP), the ha-ha | a Hop through the parterre met a pan on every lattice tried |
| **the route demo** | 141 tiles, 56 s PREDICTED | 94 tiles, **49.2 s** MEASURED | the waits (sundial 4.4 s, thorns 1.7 s) are what a tile count misses |

**Not changed**: the ladder (3/4, 1, 1.5, the yew), rubber only, the parterre, the knot, the pond with
stepping stones, swimming and the promenade, the tall hedge with the key behind it and the respawning
JUMP, the rose walk with timed thorns, the ha-ha, the gate and the gazebo.

**The length.** The brief's aim was a route demo of 30 - 40 s; it is **49.2 s**. Nine of those seconds
are standing (2.6 s before the sundial, 1.8 s on its hub, 1.7 s at the thorns) and the key's U-turn
(the route rolls past the key's row and back). The cuts that would bring it under 40 are each a
signature piece: the knot's sundial, the thorns or the promenade-side walk. Left as it is; the owner's
(section 13). The GOLD line is 38.9 s, inside the aim.

## 12. The pen-in's risks, each one's outcome

| | risk | outcome |
|---|---|---|
| **H1** | a wall has no top, so a hoppable hedge is a raised floor topped with ice: what does a ball landing on one do, and does ice stay | **MEASURED, ice stays**: section 3, the same outcomes as lawn |
| **H2** | the knot is four parallel hedges, not a knot | **RESOLVED**: two rings, two spokes, the sundial |
| **H3** | the long way needs one more real demand | **RESOLVED**: the sundial (in, wait at the hub, out) |
| **H4** | whether a boost clears 1.5 | **MEASURED**: the held Hop clears 1.5 from 145 ms of presses in the lab and 54 ms at the tall hedge from rest; never a tap. The JUMP: 890 ms held |
| **H5** | whether the stones can be hopped | **MEASURED, then MOOT**: hopping from stone to stone was a flight under a pan; laid flush they are rolled (327 ms window) and a Hop from the jetty lands on the first from 945 ms |
| **H6** | the 1.5 hedge hides the key's cell | **RESOLVED**: the key is two tiles back; 0 hidden stretches over 0.5 s |
| **H7** | the picture is 1,024 wide (the limit) | **RESOLVED**: 960 |
| **H8** | disk 12 KB PREDICTED | **MEASURED**: LZ4 15,459, LZB 12,623 (the course alone; the song and any art are on top) |

**Found in refinement:**

| | what | outcome |
|---|---|---|
| **H9** | **the parterre's sunk beds were a softlock**: 9 tiles from which no move ever reached the goal | **RESOLVED**: the beds raised |
| **H10** | **two parts** (70,551 bytes) | **RESOLVED**: section 11 |
| **H11** | **the arches hid a waiting ball** on the rose walk | **RESOLVED**: no arch |
| **H12** | **G3 on the GOLD line**: bounces after landings, the stones' bobbing, the key's bumpers' bounce, the parterre's Hop | **RESOLVED**: sand, flush stones, no bumpers by the key, the parterre gone round, the JUMP on the diagonal, `origin 688`. A diagonal Hop over the ha-ha was tried and cleared from 3 of 120 presses: the ha-ha Hop stays straight -y |
| **H13** | **G12**: 28.5 s with no clock in view | **RESOLVED**: the pond clock moved (section 11) |
| **H14** | the guard rule refused two guards on edges a wall already closes | **RESOLVED**: removed |

## 13. For the owner's playtest

*What only play can settle. Each is one number or one statement in `hedge/sketch.py`.*

1. **The ladder reads?** Can a player tell 3/4 from 1 from 1.5 by the face? (The art's job, section 9.)
2. **The tall hedge without the JUMP** is a 54 ms window from rest: is that a fair "expert" line or
   a cruelty? The JUMP is 309 ms.
3. **The sundial**: is waiting on the hub obvious? Straight across is 10 of 128 phases.
4. **The ha-ha's Hop** from four tiles back is 472 ms with 54 of 80 presses falling. Too hard for a
   MEDIUM's gold line, or right?
5. **The length**: 49.2 s for the route demo against the 30 - 40 aim (section 11).
6. **The cup lips out a fast ball** at the top of the steps: a nice touch or a nuisance?
7. **The thorns in step**: one wait passes both. Out of step would be harder.
8. **The first clear**: 65 - 80 s is PREDICTED.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/hedge/sketch.py --bbc --force   # apps/bonanza/courses/hedge.bbc
python3 docs/plans/bonanza-courses/hedge/sketch.py --sheet         # build/bzproto/hedge-refined/sheet.png
python3 tools/bbcourse.py --strict --jobs 2 -o DIR apps/bonanza/courses/hedge.bbc   # about 2.5 min; DIR/BZDHEDGE.BIN is the route demo
python3 docs/plans/bonanza-courses/hedge/measure.py --gold DIR     # DIR/BZDHEDGE-GOLD.BIN: the GOLD run (about 2 - 4 min)
python3 tools/bbcourse.py --guide apps/bonanza/courses/hedge.bbc --log DIR/BZDHEDGE.BIN --log DIR/BZDHEDGE-GOLD.BIN   # G1, G3, G9 - G12
python3 tools/bbcourse.py apps/bonanza/courses/hedge.bbc --png DIR # the engine's own picture, both cards
python3 tools/bbcourse.py --sizes apps/bonanza/courses/hedge.bbc
python3 tools/bbmap.py apps/bonanza/courses/hedge.bbc -o docs/plans/bonanza-courses/hedge/map.png --log DIR/BZDHEDGE.BIN
python3 tools/bbmap.py apps/bonanza/courses/hedge.bbc -o docs/plans/bonanza-courses/hedge/map-gold.png --log DIR/BZDHEDGE-GOLD.BIN
python3 docs/plans/bonanza-courses/hedge/measure.py > docs/plans/bonanza-courses/hedge/measure.txt   # section 3: about 5 min
python3 tools/bbcourse.py --selfcheck --jobs 2 apps/bonanza/courses/hedge.bbc
python3 tools/bbcourse.py --camcheck --jobs 2 <the shipped and test courses> apps/bonanza/courses/hedge.bbc
python3 docs/plans/bonanza-courses/hedge/art.py --check --png docs/plans/bonanza-courses/hedge --log DIR/BZDHEDGE.BIN --log DIR/BZDHEDGE-GOLD.BIN   # the art: placed, sizes, the guide's run checks, visibility on each log, the pictures
BB_CACHE=0 python3 docs/plans/bonanza-courses/hedge/art.py --price DIR [none,all]   # what the art costs
BB_CACHE=0 JOBS=1 python3 docs/plans/bonanza-courses/hedge/clocks/sheet.py crystal rose   # the clock study (CLOCKS.md)
```

Take every number after the art with `BB_CACHE=0`: the tool's compile cache does not notice a changed
`.bba` file or a scratch clock frame.

The route demo is the tool's own (the autopilot on the course's `way` points); the GOLD run is the
tool's search over `branch GOLD`. Nothing ships the GOLD log; `--guide` reads it.

## 16. The song

`music hedgehop` (song 19, [hedge/SONG.md](hedge/SONG.md)): a MINUET in C major, 3/4 at 126, 1,129
bytes packed (1,138 as the course's section `S`), a 32-bar loop of 45.7 s (48.6 s with its two-bar
intro), so one pass covers the 49 s route demo. Its motif is the course's ladder: a hop that grows from
the same C (a third, a sixth, an octave) and a reach that falls back for the yew; four sections follow
the garden (the gate, the parterre, the knot's turning glockenspiel, the pond's music box). Packed by
`tools/bbmusic.py` with no error or warning, both arms; nobody has HEARD it. The song's write-up quotes
a draft's sizes; with the art the course is the part 56,033 and LZ4 15,739 (section 10).

## 17. The art

[hedge/ART.md](hedge/ART.md) and [hedge/CLOCKS.md](hedge/CLOCKS.md). **The art had 791 bytes**: this
course's binding number is its one part's 8-byte identity form with the song (SPEC.md 141.30.4.1), 64,233
of 65,024 before the art. In the course: the JUMP's arrow on (16, 29), pointing straight up the screen
over the tall hedge (the gold line's diagonal); chevrons on the fountain lawn's run-up (15, 19 - 20) to
the ha-ha; two lily pads by the jetty. +19 blocks, 0 masks, +304 bytes in the binding form, +280 LZ4:
**64,537, 487 under**. Drawn, priced and STRUCK (in `hedge/art.py`, to put back when occluder cleanup
frees bytes): yew topiary on the lower garden's piers and behind the gazebo (about 1,760 bytes
PREDICTED), roses on the rose walk's pillars, four more pads, and a wrought-iron gate with the ring
(MEASURED +752 bytes and +20 masks); the first draw of all of it put the course in TWO PARTS. The clock:
the pick is a STANDARD ROSE in a terracotta pot, drawn in the crystal's own silhouette, the digits on a
yellow label (black on white on the Hercules, where the crystal's are nearly lost), its roses falling
down the course (six, four, two, none). It is 48 bytes CHEAPER than the crystal in the binding form, and
waits for the lead's lift into `tools/bbcourse.py` (CLOCKS.md "Tool support"); `sketch.py` names it the
moment the tool has it. Studied and not taken: a sundial, a dandelion clock.
