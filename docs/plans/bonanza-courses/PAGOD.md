# COURSE PAGOD, "Porcelain Pagoda": design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3), from the prototype of the same week
([protos/README.md](protos/README.md) row 12, `protos/pagod.bbc`).
`apps/bonanza/courses/pagod.bbc` says `guide` and passes every check a shipped course is
held to (section 10). It is **in no build**: no `BZ_COURSES` entry and no pathway pad.
`pagod/sketch.py` draws the pictures and writes the course (`--bbc --force`); `pagod/measure.py`
makes section 3's numbers and the binding-size and demo-log audit (`--only audit --log DEMO`).
Distances are tiles and heights are units; the cells are the engine's own. A number marked
MEASURED was run on the tool's model (`bbcourse.Physics` and its camera), never on an emulator
and never by a player; one marked PREDICTED is arithmetic. Section 11 is what refinement
changed and why, section 12 each risk's outcome, section 13 the owner's playtest list.*

*The ART step (2026-12-04, section 17): five pieces of paint - the incense SMOKE up the burner's tower with an
arrow on each leap tile, a CAUTION rim and SLOW bars on the two glazed eaves' lips, a cobalt wave glaze under the
roofs, the shrine's front and roof, two koi - and the clock study's pick, an INCENSE CLOCK whose stick burns
down the course ([pagod/CLOCKS.md](pagod/CLOCKS.md), "Tool support": the course names it once the tool has the
frames; until then it ships the crystal). The art is paint: 0 masks. MEASURED with the art in: ONE part 49,804
with the song, the binding form 53,266 (11,758 spare; 53,346 with the incense clock), masks 129 (126), LZ4 15,848
with the song (about 16,152 with the clock). The route demo, `--guide` and the visibility on the recorded run are
exactly the refine's (section 10).*

**The idea.** ONE BUILDING IS TWO COURSES. A five-roofed porcelain pagoda is climbed up its
left faces as RUBBER - stepping stones, a spring, a lift, a bracket Hop with the boost, a stair
and a roof cannon - and on the finial terrace the ball becomes GLASS: a vase to carry down
the other side to the garden shrine. The way down is another game, because **glass shatters
on any landing of 3 units** (2.75 survives, MEASURED): two glazed eaves of 2.5 each, a
balance beam out to a tower, a paper screen only glass can cross, ONE great fall of 6 units
that only the incense burner's rising smoke makes survivable, a walk under gusting wind
chimes, and the koi pond the vase floats over to the shrine.

| field | value |
|---|---|
| place | none yet: HARD, a candidate for the pathway's late stretch (section 7) |
| world | porcelain on black: `palette 2` |
| balls | RUBBER at the start; the finial terrace's GLASS pad makes the vase, and the descent is glass's |
| finishes | ONE: the cup at the shrine (exit 0) |
| families | `seesaw spike spring tube water wind`: six `uses` (the paper screen is a `membrane`, which the tool files under `spike`) |
| the one new idea | **the same building twice, under two balls**: the climb is locked to rubber (glass makes the bracket on 0 of 720 tries) and the descent's every drop is under glass's shatter speed (MEASURED, section 3) |
| target time | `target 90`'s class, `limit 99`, `medals 60 78`. MEASURED on the model: the route demo **53.4 s** (2,918 steps), over the 30 - 40 s aim (section 12, P8) |
| clocks | 4: the finial, the burner's tower, roof 2's right eave, the garden in front of the shrine. The tool's crystal until the INCENSE CLOCK (`joss0` - `joss3`, a censer whose stick burns down) is in the tool ([pagod/CLOCKS.md](pagod/CLOCKS.md)) |
| song | **Porcelain Pagoda** (`music pagoda`, section 16): E major pentatonic, a waltz on harp and music box, 1,460 bytes stored |
| art | five pieces of paint, 0 masks ([pagod/ART.md](pagod/ART.md), section 17): the smoke column and its leap arrows, the eaves' SLOW marks, the roofs' glaze, the shrine, the koi |
| picture | 1024 x 608 px (`width 128`, `origin 432`). ONE part, **49,804** bytes with the song, **129** masks, LZ4 **15,848** with its song (section 10) |

![the course as built: the engine's own picture, the route demo in red](pagod/map.png)

*(`bbmap.py` numbers the flags from 1; this sheet and the `.bbc` from 0.)*

![the plan](pagod/plan.png)

![in the game's projection](pagod/iso.png)

## 1. The course, section by section

```
                         FINIAL TERRACE (roof 5: cannon's sand, clock, the GLASS pad) --+
                                    ^ the roof CANNON (roof 4, flag 1 on the top step)  | 2.5 down the screen
                         STAIR, a ramp to roof 4's height                               v
                         BRACKET (1.25 up: the boost Hop)        roof 4's glazed eave (ice)
                                    ^                                   | 2.5
                         LIFT (roof 2 -> roof 3's left terrace)  roof 3's glazed eave (ice), flag 2
                                    ^                                   |
                         roof 2's sand, flag 0                   BALANCE BEAM -> TOWER 1 -> PAPER SCREEN
                                    ^ SPRING (3 up)                                  |
                         roof 1's lanterns                       the BURNER's tower (flag 3, clock)
                                    ^                                   | THE GREAT FALL, 6, in the smoke
                         STEPPING STONES (3/4 up each)           the court -> CHIME WALK (two gusts)
                                    ^                                   | 2, into water
                         the GATE's yard (start; its clock)      KOI POND -> the SHRINE's cup
```

| | section | what it does | why |
|---|---|---|---|
| S | **the gate's yard** | 3 x 3 at z 2 in front of the pagoda, a gate post beside it; the start | the course's one level patch of garden: the clock in front of the shrine is in view from here (G9) |
| T | **the STEPPING STONES** | five 2 x 2 stones laid EDGE TO EDGE in a zigzag up the screen (-x, -y, -x, ...), the void on both sides; the first two level, then three that each climb 3/4 unit, then roof 1, 3/4 again | the climb's first lesson, Hop and steer, in four short flights each up the screen (G3) |
| 1 | **roof 1, the plinth** | 15 x 15 at z 5, a balustrade on its two front faces with one gap where the stones arrive; two stone lanterns (bumpers) to weave between | the walk to the spring |
| P | **the SPRING** | at roof 1's far end (14, 25), 640: throws the ball 3 units up roof 2's wall onto sand | a lift the player steers in the air |
| 2 | **roof 2's left terrace** | 2 wide at z 8, the sand landing, flag 0, a lantern beside it; the LIFT at the terrace's end | flag 0 before the first thing that can drop a ball off the building |
| L | **the LIFT** | a 3-unit platform in a shaft against roof 3's wall, period 128 | no jump goes up 3 units: ride it |
| B | **the BRACKET** | on roof 3's left terrace (z 11), 1.25 up, three tiles of run-up off the lift | **the climb's lock**: rubber's Hop and "and again" make it (77 of 720 tries from rest), glass on 0 (MEASURED) |
| R | **the STAIR and the TOP STEP** | the bracket's last tile a 2 px climb, a ramp rising 2 units over 4 tiles to roof 4's height, and a balcony a tile proud of the face with flag 1 | rolls: no Hop (2.1 - 2.2 s with the pair held, MEASURED) |
| C | **the ROOF CANNON** | `tube launch` on roof 4's corner, `speed 0 -256 680`; sand on roof 5 to land in | the last wall, 2.5 units: the climb ends in the air, the one flight that may pan (G3's exception) |
| V | **the VASE** | roof 5, 7 x 7 at z 17, the finial (and its clock) at the back, a rail on its +x face with ONE gap: the GLASS pad | from here the ball is porcelain |
| E | **the GLAZED EAVES** | roof 5 -> roof 4's right eave -> roof 3's right eave, 2.5 units each, onto ICE; laid DOWN the screen | survivable from a slow start; leave the pad fast and the vase skids over both and SHATTERS (MEASURED: lvz 480 at 0 and 128, a shatter at 256) |
| 2f | **flag 2** | (19, 13) on roof 3's eave lane, glass, a rail beside it | the vase's first flag: every vase passes it |
| W | **the BALANCE BEAM** | a 4-long see-saw along y out over nothing, its low end LEVEL with the first tower's roof | the vase rolls on with no flight; tipped back it lands at 288, well under 552 (MEASURED) |
| 1t | **the FIRST TOWER** | 4 x 3 at z 10 | rest before the screen |
| M | **the PAPER SCREEN** | a membrane, 1 wide and 6 long, at z 10 | **the descent's lock**: glass crosses in 1.9 s, rubber FALLS through (MEASURED) |
| F | **the BURNER's tower** | 3 x 3 at z 10, flag 3 and the tower clock | the edge of the great fall |
| G | **THE GREAT FALL** | 6 units into an octagonal court at z 4, down the incense burner's updraft (`blower ... face up`, strength 10) | twice what breaks the vase: in the smoke it lands at 372 - 480 (margin 72 - 180); outside it, 581 - a shatter (MEASURED) |
| H | **the CHIME WALK** | 2 wide and 6 long at z 4, no rail on its +x side; two sets of chimes on posts gust across it (`gust 64 64`, the second seeded 64 out of phase) | cross each in its lull: from the court's front row the pair held clears both from 5 of 16 phases (MEASURED) |
| K | **the KOI POND** | 3 wide at z 2 (bed 0), rocks round it and a lantern in it; the walk drops 2 units into it | water floats glass: lands at 408 - 480 (margin 72 - 144, MEASURED) |
| X | **the SHRINE** | a 6 x 6 octagonal garden at z 2, the shrine wall and the cup | exit 0 |

## 2. Flags, clocks and the camera

- **Flags (4)**, each on a tile every ball crosses and before what can drop it:

  | | cell | ball | where | before |
  |---|---|---|---|---|
  | 0 | (17, 24) | rubber | roof 2's terrace, past the sand | the lift and the bracket |
  | 1 | (9, 22) | rubber | the top step | the cannon |
  | 2 | (19, 13) | glass | roof 3's eave lane | the beam |
  | 3 | (28, 6) | glass | the burner's tower | the great fall |

- **Clocks (4)**, the two on the ground each on a tile of its own off the way (`own_tile`):

  | | cell | z | where |
  |---|---|---|---|
  | 0 | (15, 12) | 17 | the finial |
  | 1 | (30, 5) | 10 | the burner's tower |
  | 2 | (22, 21) | 8 | roof 2's right eave, in view of the whole climb from roof 1 to the cannon |
  | 3 | (29, 33) | 2 | the garden in front of the shrine: in the start's window AND the cup's |

  G9: the start's window holds clock 3. G10: no two clocks fit one CGA window - roof 2's
  eave sits more than 200 lines from both the finial above it and the garden clock below
  it. G11: no run touches a clock. G12: the longest stretch with no clock in view is
  section 10's. `finish_clock_rule`: the garden clock's digits are in the CGA window
  centred on the cup.
- **The camera** (G3), MEASURED with `--guide` on the route demo: **no flight pans on
  either card** (11 flights). It took every jump being laid up or down the screen
  (section 11): the stones' zigzag, ONE bracket Hop with the lift moved to give it three
  tiles of ground, the spring moved close to the stones, the eaves laid down the screen,
  and the towers raised level with the beam's low end so it is a roll and not a drop.
  `origin 432`, the prototype's: at that phase the climb's Hops are clean on both cards
  (an origin sweep during refinement found the Hercules bracket Hop panning at every
  origin while there were two brackets).

## 3. What was MEASURED on the model

*`pagod/measure.py` on the course file as it stands (the play-only compile). "The pair" is
two arrows held together, which move the ball along a tile axis; the eaves' "down the
screen" is one arrow (+x and +y together). lvz is the falling speed at the first contact
(1/256 px a step); glass shatters at **552** (HTHR). "A phase" is a step of the timers'
cycle; a play starts at 0.*

| act | what was measured | result |
|---|---|---|
| **the climb's lock**: the BRACKET (1.25 up, -x, three tiles of run-up off the lift) | from rest at (20, 22), the pair -x, a Hop on each of 90 steps x 8 "and again"s (720 tries), held through the flight / let go once airborne | **rubber 77 held, 36 let go; glass 0 and 0** - glass cannot climb it |
| the stepping stones (3/4 up each) | the same scan from each stone | -y: rubber 187 held / 48 let go, glass 72 / 61; -x: rubber **0 held** / 28 let go, glass 49 / 38. Holding the pair through a -x Hop over-runs the 2-tile stone (the void beyond): **let go in the air**, as the route demo does. NOT a lock: glass could cross them, but the start is rubber |
| the stair and the top step | the pair -x from rest on the bracket, no Hop | rubber 2.2 s, glass 2.1 s: a roll |
| **roof 5 (the pad) -> roof 4's eave**, 2.5 down the screen | glass rolled off from rest and at 128, 256, 384 | **lands 480 (margin 72)** at 0 and 128; at 256 and 384 it skids over both eaves and SHATTERS (768) |
| **roof 4's eave -> roof 3's eave**, 2.5 | the same, from (18, 18) | **lands 480 (margin 72)** at 0 and 128; 640 - 768 SHATTERS at 256 and over |
| roof 3's eave -> the beam's raised end | -y from (19, 13) | rolls on, no flight (every speed) |
| the beam's low end -> the first tower | -y from (19, 9) | rolls on, no flight (every speed): level, by design |
| the beam tipped back, its raised end to the tower | from (19, 11) | lands 288 (margin 264) |
| **the burner's tower -> the court, IN the smoke**, 6 | +y from (29, 7) at 0 - 384 | **lands 480, 464, 416, 372** (margins 72, 88, 136, 180): the faster the leap, the softer |
| the same fall OUTSIDE the smoke | from (30, 7) at 256 | **581: SHATTERS** - the smoke is the only way down |
| **the chime walk -> the koi pond**, 2 into water | +y from (28, 19) at 0 - 384 | **lands 408, 432, 480, 480** (margins 144, 120, 72, 72) |
| the beam | the pair -y from (19, 13) to the tower | glass 1.6 s, rubber 1.8 s |
| **the descent's lock**: the PAPER SCREEN | the pair +x from (21, 6) to the burner's tower | **glass 1.9 s; rubber FELL** |
| the koi pond | the pair +y from (28, 19) to the shrine | glass 1.3 s, rubber 1.4 s |
| **the CHIMES** | glass, the pair +y from the court's front row, a play begun on each of 16 phases 8 apart | from (28, 13): down the walk from **5 of 16** (40 - 72), 1.9 s; from (29, 13), the windward lane: 2 of 16. The rest are blown off: wait for the lull |
| **`held`**: every arrow from rest on every tile | 337 tiles x 2 balls x 8 keys x 2 phases = 10,784 runs, 8 s each | **no tile that no key leaves**. Most falls by last tile: (23, 12) 148, (16, 12) 132, (10, 23) 128, (21, 12) 128, (32, 23) 108 - the roofs' open eaves and the court's rim, by design |
| **`soft`**: no softlock, the ball remembered | every (tile, ball) state the arrows and pairs, held 0.5 - 5.5 s and with a Hop and "and again", reach from the start: 104, all rubber | the cup or a fall from **all 104**: no trap. The explorer does not reach the spring's flight or ride the lift, so it says nothing above roof 2; the tool's strict NO TRAP (section 10) is the check that covers the whole course |
| **the route** (the tool's own search, the full compile) | the way points | **2,918 steps (53.1 s)**, the cup, 0 falls, 5 Hops, 4 flags, rubber > glass |
| **the demo's timeline** (the route demo, first grounded step at each place) | | stone 1 1.8 s; roof 1 6.1; roof 2's sand 10.2; flag 0 11.6; the lift 13.8; its top 15.4; the bracket 17.5; the stair 19.1; flag 1 21.8; the cannon 23.4; roof 5 24.6; **the pad: glass 27.2**; roof 4's eave 28.7; roof 3's eave 29.9; flag 2 33.8; the beam 36.2; tower 1 37.4; the paper screen 39.2; flag 3 41.1; the court, after the great fall 44.0; the chime walk 44.5; the pond 50.1; **the cup 53.1** |

## 4. Balls, surfaces, lifts

- **Two balls, by pad** (G13): rubber from the start; GLASS from the finial terrace's pad,
  the only gap in its rail, so every ball on the descent is glass.
- **Surfaces**: SAND on roof 2's landing and roof 5's (they stop the spring's and the
  cannon's throws); ICE on the two glazed eaves; the MEMBRANE (the paper screen, 6 tiles),
  a floor to glass alone; WATER (the koi pond), which floats glass.
- **Lifts**: the spring (640, 3 units), the lift (3 units, period 128), the stair's ramp
  (2 units over 4 tiles) and the roof cannon (a tube).

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the stepping stones | 2 x 2 stones over the void, each 3/4 up | Hop toward the next, let go in the air |
| the spring | a spring at the plinth's end, sand above | roll on, steer onto the sand |
| the bracket | a ledge 1.25 up, three tiles of run-up off the lift | Hop, and press again at the bounce (the BOOST) |
| the glazed eaves | two ice eaves, each 2.5 down | leave the pad SLOW, down the screen |
| the balance beam | a plank on a pivot to a tower | roll straight on |
| the paper screen | one tile wide, six long | roll straight down it (glass only) |
| the great fall | 6 units into a court, smoke rising | LEAP into the smoke - faster is softer |
| the chimes | two sets of chimes gusting across a railless walk | wait for the lull |
| the koi pond | water round a lantern | roll in: it floats glass |

## 6. The place on the curve (CD2)

HARD: two balls in one course, and the second half asks the player to stop thinking like
rubber. The new demand is **restraint**: every set piece of the descent punishes the speed
the climb taught - the eaves skid a fast vase over the edge, the chimes blow a hurried one
off, and only the great fall rewards going fast.

- **Help given**: a flag before each place a vase can break (flags 2 and 3 are glass
  flags, so a respawn is a vase again); the beam level with the tower; the smoke drawn
  rising; the pond to land in.
- **Help a later course can remove** (G21): the ice on the eaves taken for a narrower eave;
  a third chime; the burner's column one tile narrower; a moving lift onto the beam.

## 7. The pathway

Not wired. PAGOD is a HARD with one exit: `pad <n> PAGOD <wx> <wy>` and one `route ... exit
0` in `path.bbc`, and a `BZ_COURSES` entry, are a later step's (section 10 names the rows
that pass then).

## 9. The art and music wishlist

### The song (for the music agent)

*DONE (2026-12-04): `apps/bonanza/music/pagoda.bmu`, [pagod/SONG.md](pagod/SONG.md), section
16, written from the prototype before this refine. The timeline it can now be held to:*

- the climb (rubber) from 0 to about **27 s** (the pad at 27.2, MEASURED, section 3); the
  descent from there; the great fall at about **41 - 44 s**; the cup at **53 s**.

### The art (for the art agent)

*DONE (2026-12-04): section 17, [pagod/ART.md](pagod/ART.md), [pagod/CLOCKS.md](pagod/CLOCKS.md).*

- **Theme**: a white-and-blue porcelain pagoda in a dark garden. Glaze on the roofs, the
  eaves turned up (the horns are already walls a unit proud), lanterns of stone.
- **Clocks**: four, each where section 2 puts it; a porcelain bell or a lantern face.
- **Signs and decals**: the GLASS pad drawn as a vase; the paper screen as a lattice of
  paper panes; the smoke drawn rising off the burner; the chimes on their posts; koi in the
  pond; the shrine a small torii or a roof over the cup.
- **The pathway icon** (32 x 24): the pagoda's stacked roofs.
- **Limits the art has to keep**: `origin 432` (section 2); **masks 129 of 256: 127 to
  spare**; the size (section 10) - **LZ4 4,365 bytes under the 90 s class's 18,825** (2,040 under the 16,500 the coordinator aims at),
  and the binding form (NOTE-1526: the ONE part's 8-byte identity form plus the song) at
  **51,874 of 65,024: 13,150 spare, so about 10,650 above the 2,500 to keep** (an occluder
  record is 8 bytes of it); G10 for the clocks; the paint off every tile the play needs.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass, second round: `joss0` - `joss3`;
pagod/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **49,900** bytes in RAM (RECB 4, the song in); the
**8-byte form 51,886 + the song's 1,460 stored = 53,346, 11,678 under 65,024** (the binding figure; 53,266 with
the stock crystal); 907 blocks, **126** masks, 947 records; LZ4 **16,156** with the song (2,669 under 18,825);
`--strict` rc 0, no warning; the route demo 2,918 steps (53.42 s), COMPLETE; `--guide` over it: G1 53.1 s, G3 11
flights 0 panned, G9, G10, G11 no clock touched, G12 9.3 s CGA and 7.1 s Hercules. Visibility: 0 of 6 marks
below, 0 hidden stretches over 0.5 s on the route and the route demo. The table below is the stock-clock record.

| check | result |
|---|---|
| the compile, `--strict` (`bbcourse.py -o DIR --strict`) | no refusal and no warning |
| the part | ONE part, **49,804** bytes of 65,024 (with the song; 48,412 before the art); 897 blocks, 947 records, **129 masks** of 256 (the art is paint: no mask) |
| **the binding form** (NOTE-1526; `art.py --check`, `measure.py --only audit`) | the 8-byte identity form **51,806** + the song **1,460** stored = **53,266** of 65,024: **11,758 spare** (51,874 before the art). With the incense clock installed in-process: 53,346, 11,678 spare |
| the size (`--sizes`, the course with its song) | **LZ4 15,848** against the 90 s class's 18,825: **2,977 under** (14,460 before the art); LZB 13,214. The song is 1,460 bytes stored, 1,039 of the LZ4. RAM 49,804 against 65,024: 15,220 of headroom. Its decode PREDICTED at 666 ms (LZ4). With the incense clock: about 16,152 |
| the families | `seesaw spike spring tube water wind`: six `uses` |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the strict compile refuses otherwise) |
| G9, G10 | the start sees clock 3; 4 clocks, no two in one CGA window |
| visibility (the compile's, with the art) | **0 of 6 marks BELOW** (the glass pad 100% seen, the spring 97%, the tube's ends 100%); the autopilot's route: 0 hidden stretches over 0.5 s |
| **visibility on the RECORDED run** (`visibility(c, demo=log)`, the route demo; `art.py --check --log` with the art in, and with the incense clock installed) | **0 hidden stretches over 0.5 s** both ways; the ball over half hidden on 32 steps, wholly on 1, in a tube 6 (the refine's count) |
| **the camera's dither** (`cam_dither` on the route demo alone, taps 8, 15, 25) | **CGA 0 of 76, 73, 65 samples reverse; Hercules 0 of 75, 73, 65** |
| the route demo | 2,918 steps (**53.42 s**), rubber, COMPLETE, the cup, 0 falls, 0 returns, 5 Hops, 1 boost, 1,284 bytes; the balls rubber > glass |
| `--guide`, CGA (with the art; the same with the incense clock installed) | G1 53.1 s; **G3** 11 flights, **0 panned**; G11 no clock touched; G12 9.3 s |
| `--guide`, Hercules | G3 11 flights, 0 panned; G11 none touched; G12 7.1 s |
| `--selfcheck`, this course alone, three `--only` batches, `--jobs 2`, 31 sections (`courses gaps routes clockvis flags hud demos4 inc`; `compact dither budget clockrule av guard kit width blocks`; `camstop reachpath gate spike tilt turn wind water lift2 launch art nohide airsafe props`; `path`, `pool`, `clockocc` and `clockdig` left out: they raise on a one-course list; `camcheck` left out by the brief) | **386 items green** (54 + 98 + 234; the three batches took 3, 10 and about 95 minutes on the loaded box). The 8 red are the list's, not the course's: each names a course a one-course list has not got - an AUTHOR course; the retired re-stamp's pre-clock demos; TRIAL's and MOON's finish-clock controls (two items); the pathway's ROLL; TLFT, the two-lift test course; MILL's two `stop down` items |
| `--selfcheck` after the art, PAGOD alone, `--only courses,art,budget,compact,clockvis,clockrule,nohide`, `--jobs 2` | **80 items green**; the 3 red are the one-course list's (the re-stamp's pre-clock demos, TRIAL's finish clock, MOON's posts), as in the refine's batches. The art section's own items (depth, placement) green |
| `--camcheck` | NOT RUN (the brief: the lead runs the whole-list camcheck once); the course's own camera evidence is the dither map and `--guide` above |

**Not run here, named for the pass that wires the course in** (they are emulator or soak
rows): `bonanzacourse` (the whole selfcheck with PAGOD in `BZ_COURSES`), `bonanzaphyshost`
(its poisoned plays and the families' hosts: the spring, the lift, the tube, the see-saw,
the membrane, the updraft and the gusting blowers, the water), `bonanzaexit`, `bonanzapath`,
`bonanzaring`, `bonanzaperf` (the frame with the chimes, the beam and the lift on screen)
and `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

*The prototype is `protos/pagod.bbc` (its README's row 12): width 120, `origin 432`, a demo of
47 s, about 12 KB. Its notes: "cut corners are split cells nothing may stand on, so no
upturned eaves. The descent leaves the building at roof 3. The script ASSERTS every glass
drop is under 3 units". The commits are `81a41c56` to this one.*

| | the prototype | as refined | why |
|---|---|---|---|
| **the stepping stones** | single tiles over one-tile GAPS | five 2 x 2 stones EDGE TO EDGE in a zigzag up the screen | from a 2 - 3 tile run-up rubber clears a level one-tile gap on 2 Hop steps of 60 (MEASURED) and the route search fell in every time; one-tile stones failed the strict reach; a line of them along -y took the picture past 128 columns. The zigzag keeps every Hop up the screen (G3) |
| **the brackets** | two 1-unit brackets and a 1.5 boost onto roof 4 | ONE bracket, 1.25 up, three tiles of run-up off the lift, then a STAIR (a ramp) and a top step that roll | two Hops in a row along -x panned the camera in the second one's flight on Hercules at every origin tried (G3); 1.25 is where the lock is cleanest: rubber 77 of 720, glass 0 (at 1.5, rubber 28) |
| **the lift** | in the middle of roof 2's terrace | at the terrace's END (a = 10) | three tiles of ground between the lift's top and the bracket: the camera catches up with the ride before the Hop (G3) |
| **the spring** | at the plinth's far end | a short walk from where the stones arrive | a pan still owed from a long walk is spent in the spring's flight (G3) |
| **the glazed eaves** | drops along +x | laid DOWN THE SCREEN, +x and +y together | a drop along +x is a flight across the screen and panned (G3) |
| **the towers** | below the beam's low end (a 1-unit drop) | `ZP` 10, LEVEL with the beam's low end | the drop off the beam's end panned; level, it is a roll |
| **the great fall** | from the towers to a court | the court at z 4: still 6 units, still only the smoke saves it | the towers rose, so the court moved with them; the sketch ASSERTS the fall shatters outside the smoke and not in it, and both are MEASURED (section 3) |
| **the chime walk and pond** | beside the building | straight on from the court, under it on the screen, and the pond 3 wide, sealed by rocks and walls | a water cell must be sealed on every side (the tool's rule); the octagon's cut corner was in the way of a wider pond |
| **the clocks** | three | four (section 2) | G9 at the start, G10, G12 (the climb went 21 s with no clock in view on the CGA until roof 2's eave clock), and `finish_clock_rule` at the cup |
| **the rail beside the pad** | on the pad's next row | gone | it hid 26% of the glass pad's mark (BELOW, 74% against 75%); the horn closes the corner |
| **width** | 120 | 128 | the descent's towers and the burner |
| **the song** | none | `music pagoda` | the song stage's (section 16) |

## 12. The prototype's risks, each one's outcome

| | the risk | outcome |
|---|---|---|
| P1 | **the climb must be rubber's alone** | **RESOLVED** (MEASURED): the bracket, glass 0 of 720 tries held and 0 let go; rubber 77 and 36. The stones are NOT a lock (glass makes them), and need not be: the start is rubber |
| P2 | **no drop on the way down may break the vase** | **RESOLVED** (MEASURED, every drop, section 3): the eaves 480 (margin 72) from a slow start; the beam and the tower rolls; the great fall in the smoke 372 - 480 (72 - 180); the pond 408 - 480 (72 - 144). The script asserts each in the sketch as well (PREDICTED by its own arithmetic: 504, 504, 432 and 424) |
| P3 | the great fall is survivable only in the smoke | **RESOLVED**: 581 outside the column, a shatter; 372 - 480 in it |
| P4 | the eaves: ice and a 2.5 drop together | **NOTED, by design for a HARD**: from rest or at 128 the vase lands (margin 72); at 256 or faster it skids over both eaves and shatters. Flag 2 is after them, so a break returns to flag 1, the top step (about 6 s of the demo back) |
| P5 | the balance beam | **CHANGED**: the prototype's "dawdle and the beam tips back to 3 units" is not what the model does - tipped back it lands at 288. The beam is now the descent's rest, not a trap |
| P6 | the paper screen must stop rubber | **RESOLVED**: rubber falls through, glass crosses in 1.9 s |
| P7 | the chimes' timing | **MEASURED**: 5 of 16 phases from the court's front row clear both; the route demo waits about 5 s at them |
| P8 | **the demo's length** | **OPEN**: 53.4 s against the 30 - 40 s aim (G1 refuses only under 25). The course is two courses by design; the time goes on the stones (6 s), the lift (2 s) and the chimes' lull (5 s). Cutting a set piece is the only large cut, and the brief keeps them |
| P9 | the camera on the jumps (G3) | **RESOLVED** by laying every flight up or down the screen (section 11): 0 of 11 flights pan on either card |
| P10 | the size | **RESOLVED**: one part of 48,412 bytes; the binding form 13,150 under 65,024; LZ4 inside the 90 s class (section 10) |

## 13. For the owner's playtest

1. **Does the switch read?** Rubber up, glass down: does a player understand at the pad
   that the rules just changed?
2. **The eaves**: a fast vase skids over both and breaks (MEASURED). Is "leave the pad
   slowly" learnable after one break, or does it feel unfair?
3. **The great fall**: leaping INTO the smoke is the answer and creeping off the edge is
   the mistake. Is the smoke readable before the art draws it?
4. **The chimes**: 5 of 16 phases clear both from the front row. Too strict for the last
   hazard before the cup?
5. **The stepping stones**: holding the pair through a -x Hop over-runs the stone
   (MEASURED: 0 of 720 held, 28 let go). Is that a lesson or a trap for the course's first
   moves?
6. **The length**: 53 s on the model; `medals 60 78` assumes a first clear near 80 s.
7. **The song against the climb and the descent** (section 16): not heard by anybody yet.
8. **The art's two reads** (section 17): does the smoke painted up the tower's face, and the two arrows on its
   edge, say "leap HERE" before the first vase breaks? Do the checked rims and black bars on the eaves' lips say
   "slowly", or only "careful"? Neither has been seen on a screen.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/pagod/sketch.py                 # plan.png, iso.png, the drops and the clocks' spacing
python3 docs/plans/bonanza-courses/pagod/sketch.py --bbc --force   # apps/bonanza/courses/pagod.bbc
python3 tools/bbcourse.py -o DIR --strict apps/bonanza/courses/pagod.bbc   # a few minutes; DIR/BZDPAGOD.BIN is the route demo
python3 tools/bbcourse.py --guide apps/bonanza/courses/pagod.bbc --log DIR/BZDPAGOD.BIN
python3 tools/bbcourse.py --sizes apps/bonanza/courses/pagod.bbc   # the budget, with the song
python3 tools/bbmap.py apps/bonanza/courses/pagod.bbc -o docs/plans/bonanza-courses/pagod/map.png --log DIR/BZDPAGOD.BIN
python3 docs/plans/bonanza-courses/pagod/measure.py --only climb,drops,pieces,held,soft,exits   # section 3 (about 15 minutes)
python3 docs/plans/bonanza-courses/pagod/measure.py --only audit --log DIR/BZDPAGOD.BIN   # the binding form, the demo-log visibility, the dither map
python3 tools/bbcourse.py --selfcheck --jobs 2 --only <a batch of section 10's sections> apps/bonanza/courses/pagod.bbc   # three batches
BB_CACHE=0 python3 docs/plans/bonanza-courses/pagod/art.py --check --png DIR --log DIR/BZDPAGOD.BIN   # the art: sizes, guide, visibility, pictures
BB_CACHE=0 python3 docs/plans/bonanza-courses/pagod/art.py --price DIR      # each piece's cost (seven compiles, two at a time)
BB_CACHE=0 JOBS=2 python3 docs/plans/bonanza-courses/pagod/clocks/sheet.py  # the clock study; --preview, --installed joss LOG
```

`../penkit.py` and `../protos/protokit.py` are the pen. The route demo is the tool's own
(the autopilot on the course's `way` points). **Regenerate the demo after any change to the
`.bbc`** - a log carries the course's identity, and a moved rail changes the search's
timing. `PAGOD_ORIGIN` overrides the origin for a camera sweep.

## 16. The song

[pagod/SONG.md](pagod/SONG.md): **Porcelain Pagoda** (`pagoda.bmu`, song 26), NOT YET HEARD.

## 17. The art

[pagod/ART.md](pagod/ART.md) and [pagod/CLOCKS.md](pagod/CLOCKS.md) (2026-12-04). Five pieces of PAINT, 0 masks,
1,388 LZ4 bytes: the incense **smoke** rising up the burner's tower exactly as wide as the column, with an arrow
on each of its two leap tiles and a haze round the burner (the course's key read: fall outside it and the vase
shatters); a checked black-and-white **caution rim** on the faces of the two 2.5-unit eave drops and three black
**SLOW bars** across each lip (leave the pad slowly); a cobalt **wave glaze** under the roofs' outer edges; the
**shrine**'s lacquer pillars, paper doors and tiled roof; two **koi** in the pond. The clocks: an **INCENSE
CLOCK** (`joss`), a blue-and-white censer whose stick burns down from the gate to the burner's tower, picked over
a cracking vase (`crack`); +310 LZ4, 3 masks fewer than the crystal, drawn and checked in-process, and named by
`sketch.py` the moment the lead's pass adds it to the tool ("Tool support"). Room left for the owner: the binding
form 11,678 under 65,024, 130 masks, LZ4 about 2,670 under the class budget (about 350 under the 16,500 the
coordinator aims at).
