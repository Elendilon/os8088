# COURSE ALCH, "The Alchemist's Scales": design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline ([README.md](README.md)
section 3): the prototype of [protos/](protos/README.md) (`protos/alch.py`, its sheet `protos/alch.png`),
fitted to the engine's constraints. `apps/bonanza/courses/alch.bbc` says `guide` and passes every check a
shipped course is held to (section 10). **NOT in the build**: no `BZ_COURSES` entry and no pathway pad.
`alch/sketch.py` writes the course (`--bbc --force`) and draws the plan and the projection; `alch/measure.py`
makes section 3's numbers (its output is `alch/measure.txt`). Distances are tiles and heights are units; the
cells are the engine's own. A number marked MEASURED was run on the tool's model (`bbcourse.Physics` and its
camera), never on an emulator and never by a player; one marked PREDICTED is arithmetic. Section 11 is what
refinement changed and why, section 12 each risk's outcome, section 13 the owner's playtest list.*

*ART (2026-12-05, section 17): four pieces of floor paint and the course's own clock, `bal` (a little BALANCE whose
lead pan sinks as time runs out; installed in `tools/bbcourse.py` by this stage). The course still passes
everything section 10 lists, with the numbers updated there.*

**What binds this course is its one part's 8-byte identity form WITH the song** (SPEC.md 142.30.4.1):
**59,052 bytes** of 65,024 (57,987 without the song, whose stored bytes are 1,065): **5,972 under the
limit, 3,472 over the 2,500 line** kept for the owner. LZ4 with the song is **18,226** against the 90 s
class's 18,825, 599 under (section 10); 222 masks of 256. The refine's figures, before the art: 58,652, 17,726,
230 masks.

**The idea.** ONE MACHINE THAT WEIGHS THE BALL. The Great Scales, a weight see-saw four cells long, stand
between the hub (the Transmutation Circle) and two ledges. **Steel tips the beam at once** and is laid down
on the LOW ledge, the furnace's; **glass is so light it is across before the beam moves**, and rolls off
the far end, which rests UP, onto the HIGH ledge, the observatory's sill; **rubber is in between**, and
the Scales tip it out unless it is helped across with a Hop at the right moment. A tipped beam REMEMBERS
(it stays tipped until a respawn), so the BRASS STEPS climb to its raised near arm and lay it level again.
The observatory's lens and updraft carry glass, and only glass, up to the dome's gallery and the RING key;
the furnace's coals let only steel over to the hearth, the lodestone walk and the PLUS plate. With the
ring and the plus both found, rubber takes the drawbridge to the vault, hops its gap and reaches the
Philosopher's Stone (exit 0). **The secret, "lead into gold"**: on the lodestone walk, let the magnets drag
the steel ball off through the one gap in its rail, down to the cellar's gold (exit 1, hidden).

| field | value |
|---|---|
| place | HARD, the prototype set's course 13 (not yet on the pathway) |
| world | an alchemist's tower floating in the dark: the circle, the brass Scales and their standard, the furnace (coals, hearth, the lodestone walk and its flue), the observatory (sill, lens, updraft, the dome's gallery and its spyglass chute), the vault (drawbridge, the hall of retorts, the gap, the wheel, the ring gate, the Stone's dais), the cellar |
| balls | RUBBER at the start; a GLASS pad on the left lane's run-up, a STEEL pad on the right lane's, a RUBBER pad between the west door and the drawbridge |
| finishes | TWO: the Philosopher's Stone (exit 0) and the gold in the cellar (exit 1, hidden, `branch GOLD`) |
| families | `boost gate magnet seesaw spike tube turntable wind` |
| new to the pathway | a see-saw that SORTS the three balls by weight, and a beam that remembers its pose |
| target time | `target 90`, `limit 99`. The route demo is COMPLETE in **45.3 s** (glass, steel, then rubber, no fall); the GOLD run in **40.7 s** (glass, steel, the cellar, no fall) |
| palette | `1 dim`, floating |
| clocks | 4: the circle, the gallery, the cellar (the secret finish's own), the Stone (section 2) |
| song | `music alchemist` (section 16) |
| the one new idea | **the Scales weigh the ball**: one beam, three outcomes |
| picture | 768 x 648 px (`width 96`, `origin 304`); 1,416 occluder records, 230 masks, 948 blocks; one part |

![the course as built: the engine's own picture, the route demo in red](alch/map.png)

![the GOLD run (steel to the cellar) drawn as the route](alch/map-gold.png)

![the refined plan: the route red, GOLD cyan](alch/plan.png)

![the refined model in the game's projection](alch/iso.png)

![the prototype's sheet (the pen-in)](protos/alch.png)

## 1. The course, section by section

```
        THE DOME'S GALLERY (ring key, clock)
          | the arm                 ^ the updraft carries glass up and over (-y)
          | the SPYGLASS chute      the GRATE <- the LENS <- the observatory (flag 2)
          |   down to the circle                                 ^ the sill (HIGH ledge)
          |                         the brass steps  THE GREAT SCALES (a weight see-saw)  the LOW ledge -> COALS -> hearth (flag 1)
          |                                         ^ two lanes, glass pad / steel pad          | the lodestone walk (bellows)
          +--------> THE TRANSMUTATION CIRCLE (start, clock, rubber pad)  <==== the FLUE ==== the PLUS plate; the magnets' gap -> THE CELLAR (gold, exit 1)
                         | the drawbridge (opened by PLUS) (flag 3)
                         THE VAULT's landing -> the hall of RETORTS (+x) -> the GAP -> the ledge -> the WHEEL -> the RING gate -> THE STONE (exit 0)
```

| | section | what it does | why |
|---|---|---|---|
| H | **the Transmutation Circle** | an 8 x 8 octagon at z 6; the start on its east side (34, 29); the GLASS pad (30, 29) and the STEEL pad (31, 31) on the two lanes' run-ups, the RUBBER pad (29, 34) between the west door and the drawbridge; the circle's clock on its north-west corner (28, 29); flag 0 (31, 28) at the causeway's foot, flag 3 (29, 35) at the drawbridge's | the hub every errand comes back to. The start's first move is a -x leg along the circle's top row to the glass pad, then up the lane (section 2: G3) |
| S | **the Great Scales** | a 2 x 4 weight see-saw (30 - 31, 22 - 25), pivot z 7, its near end resting DOWN on the causeway; the brass STANDARD behind the pivot; the BRASS STEPS, two half-unit steps up to a landing beside the raised near arm | the course's one idea: the left lane's far end rests up beside the HIGH ledge (glass rolls on), the right lane lies down on the LOW ledge when tipped (steel). A ball rolled onto the near arm from the steps lays the beam level |
| F | **the furnace** | the LOW ledge 4 x 3 at z 6; the COALS, 4 x 2 of spikes; the hearth 4 x 3 at z 6.5 (flag 1); a ramp a unit down to the LODESTONE WALK, 2 x 10 at z 5.5, the bellows (two boosts) at its head; two magnets (strength 24, range 4) at its one gap in the rail; the PLUS plate (42, 32); the FLUE, a tube back to the circle's east side | steel's errand: only steel crosses the coals; the plate lowers the drawbridge; the magnets are the secret |
| C | **the cellar** | 2 x 6 at z 3.5 under the walk's gap, the lodestones' posts beside it; sand on its last row before the gold; the gold (exit 1, hidden); its clock on a tile of its own (46, 27) | lead into gold: let the lodestone take the steel ball |
| O | **the observatory** | the sill (the HIGH ledge, z 7.5) and a 3 x 4 floor (flag 2 at (29, 19)); the LENS, 3 x 2 of membrane; the updraft's grate (23 - 24, 18 - 20) with a lifting blower (strength 16, top 5); the dome's GALLERY, 6 x 6 at z 10, on the grate's -y side, the RING key (21, 14) and the gallery's clock; the gallery's ARM down its -x side, out to the grate's edge, to the SPYGLASS, a round chute 4 units down in 10 tiles and level to the circle's west door | glass's errand: the lens breaks under anything heavier (spikes for rubber and steel), the updraft lifts only glass. The ball comes in LEFT along the lens and the updraft carries it RIGHT, up the screen, onto the gallery (section 2: G3) |
| V | **the vault** | the DRAWBRIDGE (29, 36 - 38), opened by the PLUS plate; the landing 3 x 3; the HALL OF RETORTS, 6 x 2 laid +x (31 - 36, 40 - 41), three rows of pop-up spikes (x 32 - 34, period 128, up 64, a row 32 steps after the last) between two brass retorts; the GAP, one tile of void (x 37); the LEDGE across it, 0.75 up; the WHEEL, a 2 x 2 turntable half full (`../oo`, turning counter-clockwise); the RING gate on the neck; the STONE's dais and the Stone (exit 0); the Stone's clock | rubber's errand: only rubber's Hop from the run along the hall makes the ledge (glass's lower Hop only from a standstill at the hall's end, steel's never; steel rides the spikes and the ledge stops it). The hall runs RIGHT after the run in from the flue and the drawbridge ran LEFT (section 2: G3) |

### The three errands and the two exits

| | glass (first) | steel (second) | rubber (last) | the gold (`branch GOLD`) |
|---|---|---|---|---|
| where | the left lane, the sill, the lens, the updraft, the gallery, the chute home | the right lane (the beam tips), the coals, the hearth, the walk, the plate, the flue home | the drawbridge, the retorts, the gap, the wheel, the gate, the Stone | steel's errand to the walk, then into the magnets' gap |
| takes | the RING key | the PLUS channel (the drawbridge) | both | nothing |
| strict | only glass rolls on to the sill without a Hop; only glass rises (section 3) | only steel crosses the coals (section 3) | only rubber makes the ledge from the run (glass 8 runs of 2,172, from a standstill; steel never) | steel only: the magnets take no other ball |

## 2. Flags, clocks and the camera

- **Flags** (4, all AS TOUCHED: a respawn is the ball that touched it): flag 0 (31, 28) at the causeway's
  foot, before the beam; flag 1 (40, 21) on the hearth, before the walk; flag 2 (29, 19) at the lens's
  mouth; flag 3 (29, 35) at the drawbridge's foot. The route demo touches all four, the GOLD run three.
- **Clocks** (4, G9 and G10): the circle's ON the circle's north-west corner (28, 29), in the start's window
  and out of the cellar's and the Stone's (at (29, 32) its post hid the ball coming in from the spyglass for
  0.6 s on the recorded runs); the gallery's (19, 16); the cellar's on a tile of its own (46, 27),
  in the secret finish's window (SPEC.md 142.22.6); the Stone's on the dais (40, 48). No two share a window;
  no run touches one (G11); the longest stretch with no clock in view is 6.2 s on the CGA, 6.4 s on the
  Hercules (G12).
- **The camera** (G3, MEASURED, section 11). A flight that goes ACROSS the screen pans the camera when it
  starts near its band's edge, and on this course every run in to a flight had pushed the ball to that
  edge. The cure everywhere is the same: **the run in to a flight goes one way across the screen and the
  flight goes the other**, so the flight starts with the band's width in front of it:
  - **the Scales**: the start is on the circle's east side, so the glass lane's run-up begins with a -x leg
    (left) and only six tiles of -y (right) come before the beam's two little flights at the pivot and the
    far end. Their least margin to the band's edge as they start is 24 px (CGA), 30 (Hercules);
  - **the updraft**: the lens and grate are two tiles nearer the sill (a shorter run left), and the gallery
    is on the grate's -y side: the ball comes in LEFT and the updraft carries it RIGHT (+26 px). Margin
    70 px (CGA), 76 (Hercules);
  - **the vault**: the flue and the drawbridge bring the ball in LEFT, and the hall of retorts now runs +x,
    RIGHT, two tiles shorter than the pen-in's. The retorts' Hop (59 px of travel) and the gap's start 87
    and 52 px from the band's nearer edge on the CGA, 77 and 87 on the Hercules.
  Both runs, both cards: 7 flights each, **0 panned**. The camera's dither map on both runs: section 10.

## 3. What was MEASURED on the model

`alch/measure.py`, its whole output in `alch/measure.txt`. A step is 1/54.6 s. "The pair" is two arrows
held together, which move the ball along a tile axis; a gate's "runs" are each ball from rest on each
start tile, each key held, with a Hop, a Hop and a boost, or let go at every 3rd step of the first 2.2 s.

| element | MEASURED |
|---|---|
| **the Scales** (5,124 runs: each ball from rest on each lane's run-up, the pair -y held with a Hop at each step of 0 - 2 s, or let go, and the one arrows U and R) | the left lane: **glass reaches the HIGH ledge 784 times** (and rolls on by holding the pair alone); rubber 258, every one with a Hop late on the beam (the narrow window that helps it across); steel never (the 250 "steel" are runs from the glass pad's tile, which make it glass). The right lane: steel lies down on the LOW ledge 828 times; glass and rubber reach the LOW ledge too (483, 489: the right lane tips under any ball once it is past the pivot) |
| **the brass steps** | steel up the right lane stops on the LOW ledge in 2.7 s with the beam tipped; from the steps' landing every ball, with no Hop or a Hop in the first 0.7 s, lays the beam LEVEL again (glass 225 of 225, rubber 224, steel 225) |
| **the coals** (17,424 runs from the LOW ledge) | **steel only**: steel reaches the hearth 1,568 times; glass and rubber never (they die on the spikes or fall) |
| **the lens and the updraft**, one key held (17,424 runs from the observatory's floor) | **glass only**: 486 runs reach the gallery (e.g. from (28, 18), -x held); rubber and steel never (the lens breaks or the updraft does not lift them). With the arm out to the grate's edge, one held key -x is enough |
| **the updraft as played** (each ball from rest on the lens's mouth, -x, U or L held 0 - 3.9 s, then -y, U, R or nothing) | **glass 354** of 1,728 reach the gallery (e.g. -x held 1.1 s, then -y); rubber and steel 0 |
| **the retorts** (8,928 runs from the hall's top, 16 phases) | steel rides the spikes (1,040 through); glass and rubber get through only with a Hop timed to the rows (40, 23) |
| **the gap** (6,516 runs from the hall's last two columns) | **rubber 26, glass 8, steel 0** reach the ledge; glass's are all a Hop from a standstill at the hall's end. From the hall's top through the retorts at every 4th phase, the pair +x: **rubber 20, glass 0, steel 0** (27,264 runs) |
| **the lodestone walk** (steel from rest on the walk's head, each lane, the pair +y and the arrows D and L held) | the plate on 4 of 18, the cellar's gold (exit 1) on 5, a fall back to a flag on 9: the secret is found by holding on down the walk, and missed by keeping to the near lane |
| **the start** (each arrow and pair held 12 s) | L, R and -y fall off the circle's north-east corner in 1.1 - 3.7 s (a respawn at the start); the rest stop on the circle or roll up the lane; held -x, the ball crosses the glass pad and stops at the west rail as glass |
| **the exits** | the route demo: the Stone at 45.3 s, 0 falls, 4 Hops, 4 of 4 flags. `branch GOLD`: the gold at 40.7 s, 0 falls, 3 Hops, 3 of 4 flags |
| **held arrows on every tile** (lode's `held`, 10,352 runs on 257 tiles) | **no tile that no key leaves**; the falls are off the edges, listed in `alch/measure.txt` |

## 4. Balls, surfaces, lifts

- **Balls**: rubber at the start; the glass pad (30, 29) and the steel pad (31, 31) on the lanes' run-ups;
  the rubber pad (29, 34) on the way to the drawbridge, so every ball that reaches the vault is rubber.
- **Surfaces**: sand on the cellar's last row before the gold (a steel ball dropped there stops dead). It was
  the whole cellar: on sand INSIDE the magnets' field a steel ball is held against the posts for good
  (MEASURED: the GOLD run stalled there), so the sand now starts past the magnets' rows.
- **Lifts**: the updraft (a lifting blower, strength 16, top 5) is the one; `finish_reach_rule` follows it
  (SPEC.md 142.34.5). The flue is a tube; the spyglass a chute.

## 5. Precision elements, and the answers to each (G4, G22)

| element | the ask | the answer |
|---|---|---|
| the Scales, glass | roll on across before the beam tips | hold the pair up the left lane from the glass pad: the run-up is the circle's top row and the causeway |
| the Scales, rubber | it is tipped out | a late Hop on the beam (the window MEASURED in section 3), or take rubber to the vault, where it belongs |
| the coals | cross spikes | be steel |
| the updraft | rise to the gallery | be glass; hold -x along the lens, and the updraft carries it up onto the arm |
| the retorts | three rows of pop-up spikes | time them (period 128, a row every 32 steps), or Hop them |
| the gap | one tile of void onto a ledge 0.75 up | rubber's Hop off the run along the hall |
| the wheel | a half-full turntable | step on as the full half comes round |
| the magnets | they pull steel off the walk | keep to the walk's near side and hold on past them; or let them take you (the secret) |

## 6. The place on the curve (CD2)

HARD, the set's course 13. Before it the pathway has taught see-saws (a timed one), pads, pop-up spikes,
updrafts, magnets and keys; ALCH is the first course where ONE prop answers differently to each ball, and
the first whose order of errands is forced by what each errand unlocks (the ring, the plus). It asks for
three ball changes and a Hop onto a ledge; it does not ask for a jump across the screen anywhere.

## 7. The exits and the pathway

Two exits: exit 0, the Philosopher's Stone, the route's; exit 1, the gold in the cellar, hidden, `branch
GOLD`. A pathway would hang the Stone on the main road and the gold on a secret branch (as BAY's chest).
`branch GOLD` ends at exit 1 (MEASURED: `measure.py --gold DIR` refuses a run that does not).

## 8. Patterns for the props it uses first

None: every prop ALCH uses (the see-saw, pads, pop-up spikes, membrane, a lifting blower, magnets, a
turntable, keys and gates, a tube and a chute) is one an earlier course on the pathway uses first. What is
new is the combination: one prop answering differently to each ball (section 6).

## 9. The song and the art: the briefs

### The song

Written before this refine: [alch/SONG.md](alch/SONG.md) (`music alchemist`, E phrygian 3/4, 117 BPM, the
WEIGHT and its MIRROR). The refine changed nothing the song leans on: the Scales still tip, glass still
rises, the secret is still lead into gold. The retorts' pop-up spikes run a 128-step period (2.3 s); a bar
of the song is 1.54 s, so nothing is in step with it, and nothing needs to be.

### The art (for the art agent)

- **Mood**: an alchemist's tower at night, brass and glass and coals, "crystal magical minigolf" rather
  than industry. The Scales are the centre: brass pans and the standard.
- **Where a sign or decal helps a player read it**:
  - the two lanes at the causeway: a feather (glass, left) and an anvil (steel, right) painted on the
    run-ups beside the pads, so the weighing reads before the beam does;
  - the brass steps: a small "level" mark (a balance) on the landing;
  - the lens: paint the membrane as a lens (it breaks under weight);
  - the retorts: flasks or alembic paint on the hall's -y side; the gap's ledge edge;
  - the cellar: gold paint and a lodestone mark on the posts; nothing that points at it from the walk (it
    is a secret).
- **Clocks**: an hourglass is KEEP's; this place suits an ALEMBIC that distils as time runs out, or a
  balance whose pans tip. Four clocks.
- **Room**: the binding form has **3,872 bytes over the 2,500 line** (6,372 under 65,024); 26 masks of 256
  left; LZ4 17,726 with the song against 18,825 (1,099 under the class budget). The towers
  (`ALCH_TOWERS=1`) are the art step's to price out of that room.

## 10. What the course passes (MEASURED, the file as it stands)

*After the ART stage (2026-12-05): the rows below are the file with its art and the `bal` clocks. The refine's
figures they replace: part 53,505, 948 blocks, 230 masks, binding 58,652 (6,372 under), LZ4 17,726. Everything
else (the demo, the GOLD run, `--guide`, visibility, the dither map) was re-run after the art and is unchanged.
The selfcheck row is the refine's, on the course alone; the art stage's own selfcheck is the clock lift's
(`--only courses,clockocc,clockdig,clockrule,clockvis --jobs 2` on BZ_COURSES plus BZ_TESTCRS, 22 courses: **563
ok, 0 red**), and the default list's 35 shipped outputs are `cmp`-identical before and after the lift.*

| check | result |
|---|---|
| the compile (`bbcourse.py --strict -o DIR alch.bbc`, about 1 min) | rc 0, **no warning**, nothing `accept`ed; NO TRAP on (no refusal); `finish_reach_rule` and `finish_clock_rule` pass |
| the part | **ONE part**: 53,889 bytes in RAM (RECB 4) - map 15,552, 981 blocks, 1,416 occluder records, **222 masks** of 256, grid 8,170, props 4,455 |
| **the ONE-part rule's binding form** (SPEC.md 142.30.4.1, `measure.py --size`) | the 8-byte identity form **57,987** without the song, **59,052 with it** (the song's 1,065 stored bytes): **5,972 under 65,024, 3,472 over the 2,500 line** |
| the course budget (reported, never refused) | LZ4 **18,226** with the song against the 90 s class's 18,825 (599 to spare); over the refine's ~16,500 aim (section 11) |
| the occluder pass | at most 9 records in a block, 36,010 clocks (bound 50,050), 56 in a block row (128) |
| G9, G10 | the start sees clock 0; 4 clocks, no two in one window |
| visibility | the route audit: 0 of 5 marks BELOW, 0 hidden stretches over 0.5 s (the flue's mouth 71% seen against 50%). **On the RECORDED runs** (`measure.py --vis`): 0 of 5 marks below, 0 hidden stretches over 0.5 s on either run |
| `--guide`, the route demo and the GOLD run (`--log BZDALCH.BIN --log BZDALCH-GOLD.BIN`), both cards | G1 45.3 s and 40.7 s; **G3 7 flights each, 0 panned**; G11 no clock touched; G12 6.2 s (CGA) and 6.4 s (Hercules) at most with no clock in view |
| the camera's dither map (`measure.py --dither`, these two runs only) | **0 reversals** at taps 8, 15 and 25, both runs, both cards |
| the route demo | 2,493 steps (45.64 s to its last step, the goal at 45.3 s), rubber at the end, COMPLETE, 0 falls, 4 Hops, 4 of 4 flags, 948 bytes |
| the GOLD run (`measure.py --gold DIR`) | 2,237 steps (40.7 s), exit 1, 0 falls, 3 Hops, 3 of 4 flags |
| `--selfcheck --jobs 2 --only ...` on this course alone, four batches (52 sections; `path`, `pool`, `clockocc`, `clockdig`, `camcheck` and `determinism` left out) | **968 items ok, 18 red, none of them the course's**. Every red is a check that wants a course the one-course list has not got, or a negative control with nothing to bite on ALCH alone: the tool at 503031d4 (its tree had no Makefile); `riser` (counts MILL's steps; 0 bad); the exit mouths (0 bitten, but the floating look's one column is whole without the rule as well, so its control cannot bite); eight in B (a branch course, AUTHOR, an arrows-only course, a lift sprite, a two-part pathway, TRIAL and MOON); the pathway (needs ROLL) in C and D; TLFT; a sheeted pathway; MILL's `stop down` twice; the reach's red arm (ALCH's demo stays inside even the tightened reach). ALCH's own items are green: its autopilot (45.6 s, 4 of 4 flags), its poses, exits, flags, masks, composites, reach and finish cells with the clocks in place |

**Not run here, named for the pass that wires the course in** (they are emulator or soak rows):
`bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`, `bonanzaperf`,
`bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

| element | the pen-in | refined | why |
|---|---|---|---|
| **the start** | (33, 30), on the circle | **(34, 29)**, the circle's east side; the glass pad moved from the causeway to (30, 29) on the circle's top row, the steel pad to (31, 31), flag 0 to (31, 28) | G3: the glass lane is a run up the screen to the RIGHT, and the beam's two short flights started at the camera band's right edge (10 columns panned on the CGA). A -x leg first puts the band's width in front of them (24 px margin) |
| **the circle's dish and the pans** | a dish half a unit deep in the circle, a pan beyond each lane | flat | the earlier refine session's change; its reason was not recorded, and this session did not re-measure the dish |
| **the brass steps** | two 3/4 steps | **two half-unit steps** (a staircase) | no ball's Hop from rest climbs 3/4, and on the move it wanted a Hop; half a unit is a climb (MEASURED: every ball levels the beam) |
| **the hearth** | level with the ledge (z 6) | **half a unit up** (z 6.5), level with the coals' tops | off the coals it was a drop: a flight that panned (G3) |
| **the walk** | 2 units down | 1 unit down (z 5.5), the cellar 2 under it | the earlier refine session's change; its reason was not recorded. The secret's drop stays 2 units (MEASURED: 5 of 18 held lines reach the gold) |
| **the flue** | straight in along -x to (34, 33) | its last leg runs +y down the circle's east wall to (34, 34) | the pipe's body hid the ball coming out (40% seen against 50%) |
| **the observatory** | floor 5 x 4, the lens and the updraft west of it, the gallery 4 x 5 further west | the floor 3 x 4, the lens and grate **two tiles nearer** the sill, the **gallery 6 x 6 on the grate's -y side** with an arm down its -x side, out to the grate's edge, to the spyglass (a chute ending at (26, 31), the circle's west door) | G3: the updraft carried the ball 52 px LEFT after a long run left (16 - 19 columns panned). Now it carries it 26 px RIGHT after a short run left. The arm reaches the grate's edge because with it a tile short the let-go window over the gallery was 0.1 s; with it, glass makes the crossing (MEASURED, section 3) |
| **the vault's hall** | down a ramp a unit into a hall 2 x 7 running +y, the gap two tiles across the hall | **laid +x off the landing**, level with it, **6 x 2**; the gap ONE tile straight on, onto a LEDGE 0.75 up; the wheel, the gate and the dais follow (the old layout transposed about the landing) | the two-tile gap across the hall was nobody's from a standing start (MEASURED); a step down set rubber bouncing (a flight); and G3: the hall ran LEFT like the flue and the drawbridge before it, so the retorts' Hop and its bounces panned 16 columns on both cards. Laid +x the hall runs back across the band; two tiles shorter, the gap's Hop has 21 px to spare |
| **the wheel** | `oo/..`, clockwise | `../oo`, **counter-clockwise** | the transposed hall meets the turntable on its other side, and transposing mirrors the sense of turn: the autopilot fell with several fills turning clockwise (MEASURED); `../oo` turning counter-clockwise brings the full half round as rubber lands |
| **the cellar's sand** | the whole cellar | **the last row before the gold** | on sand inside the magnets' field a steel ball is held against the posts for good (the GOLD run stalled there, MEASURED) |
| **the clocks** | the pen's | the circle's on the circle's north-west corner (28, 29); the cellar's on its own tile (46, 27); the Stone's on the dais (40, 48); the gallery's (19, 16) | G9 (the start moved) and G10 (no two in one window): the circle's own tile beside the start shared a window first with the cellar's clock, then with the Stone's; at (29, 32) on the circle its post hid the ball coming home from the spyglass for 0.6 s |
| **the towers** | three stone towers (the chimney, the vault's, the dome's) | **off** (`ALCH_TOWERS=1` draws them) | set dressing; off for the binding size. The art step prices them |
| **the fall zones** | the kit's | 0 everywhere (`noocclude` on all void no fall needs) | the binding size: the occluders a fall into the void needs are the owner's to clean by hand |

**Not reached**: the ~16,500 LZ4 aim (17,726). The gallery at 5 x 5 or the arm shorter would buy a few
hundred bytes; both are what G3 and the updraft's crossing were re-laid for, so they stayed.

**Cut**: nothing the idea needs. The towers are off (above) and the dishes are gone; every set piece the
prototype drew is in the course: the Scales and their steps, the coals, the lodestone walk and its secret,
the lens and the updraft, the gallery and its spyglass, the retorts, the gap, the wheel, the ring gate.

## 12. The pen-in's risks, each one's outcome

| risk (protos/README.md and the proto's notes) | outcome |
|---|---|
| **the Scales are four cells long, not six: glass cannot clear a longer beam before it tips** | CONFIRMED and kept at four: glass from the glass pad rolls on to the sill on the pair alone (784 runs); steel never; rubber only with a late Hop (section 3) |
| **a tipped beam stays tipped, hence the brass steps** | KEPT, the steps made a half-unit staircase: every ball lays the beam level from the landing (MEASURED) |
| **the magnet's strength decides whether the secret is findable or unavoidable** | MEASURED at strength 24: of 18 held lines down the walk, 5 end in the cellar, 4 on the plate, the rest back at a flag. Findable, not forced: the route demo holds to the near lane and passes |
| the vault's two-tile gap across the hall | REPLACED: no ball crossed it from a standing start; one tile straight on onto a ledge 0.75 up is rubber's (26 of 2,172 runs, glass's 8 only from a standstill, steel's none) |
| the camera (G3; not drawn on the sheet) | the beam, the updraft and the vault each panned; all three re-laid (section 2): 0 panned, both runs, both cards |

## 13. For the owner's playtest

1. The Scales with each ball: does glass rolling on, steel laying the beam down, and rubber being tipped
   out READ as weighing? Is rubber's late-Hop window across the beam too generous or too mean?
2. The start: holding up-right (-y) or the single arrows L or R from the start falls off the circle's
   north-east corner in 1 - 4 s (a respawn at the start). A rail on that corner's diagonal if it annoys.
3. The updraft: holding -x along the lens is enough (486 of 17,424 MEASURED runs); is it found without being shown?
4. The retorts and the gap: is the ledge's Hop fair for a player (the autopilot makes it 1.2 s after the
   retorts)?
5. The wheel: `../oo` turning counter-clockwise; does a player read when to step on? It is FRAGILE on the
   model: the other fills and the other sense of turn dropped the autopilot (section 11).
6. The secret: is the magnets' pull at strength 24 a discovery or an accident?
7. The route demo is 45.3 s, over the guide's 30 - 40 aim and inside the owner's 50 - 60 for the course:
   three errands, two of them out and back, are the course.

## 14. Proposed to the owner (the course plays without them)

- A rail on the circle's north-east diagonal, if the falls from the start (section 13, 2) annoy.
- The towers back on (`ALCH_TOWERS=1`), priced by the art step against the room in section 9.
- The fall zones' occluders, cleaned by hand (section 11).

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/alch/art.py                    # the art's .bba files (alch/ART.md); --check, --price, --png DIR
python3 docs/plans/bonanza-courses/alch/sketch.py --bbc --force   # apps/bonanza/courses/alch.bbc (a quick reach compile inside, for noocclude)
python3 docs/plans/bonanza-courses/alch/sketch.py docs/plans/bonanza-courses/alch   # alch/plan.png and alch/iso.png
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/alch.bbc   # about 1 min; DIR/BZDALCH.BIN is the route demo
python3 docs/plans/bonanza-courses/alch/measure.py --gold DIR    # DIR/BZDALCH-GOLD.BIN: the GOLD run (exit 1)
python3 tools/bbcourse.py --guide apps/bonanza/courses/alch.bbc --log DIR/BZDALCH.BIN --log DIR/BZDALCH-GOLD.BIN   # G1, G3, G9 - G12
python3 docs/plans/bonanza-courses/alch/measure.py --vis DIR/BZDALCH.BIN DIR/BZDALCH-GOLD.BIN      # visibility on the recorded runs
python3 docs/plans/bonanza-courses/alch/measure.py --dither DIR/BZDALCH.BIN DIR/BZDALCH-GOLD.BIN   # the camera's dither map on these runs, both cards
python3 docs/plans/bonanza-courses/alch/measure.py --size        # the binding size (the 8-byte identity form + the song)
python3 tools/bbmap.py apps/bonanza/courses/alch.bbc -o docs/plans/bonanza-courses/alch/map.png --log DIR/BZDALCH.BIN
python3 tools/bbmap.py apps/bonanza/courses/alch.bbc -o docs/plans/bonanza-courses/alch/map-gold.png --log DIR/BZDALCH-GOLD.BIN
python3 docs/plans/bonanza-courses/alch/measure.py > docs/plans/bonanza-courses/alch/measure.txt   # section 3
python3 tools/bbcourse.py --selfcheck --jobs 2 --only <sections> apps/bonanza/courses/alch.bbc      # section 10's batches
```

Every number is the tool's model: the route demo is the tool's own autopilot on the course's `way` points,
the GOLD run its search over `branch GOLD`. Nothing ships the GOLD log; `--guide` reads it.

## 16. The song

The song stage's, written before this refine: [alch/SONG.md](alch/SONG.md) (`music alchemist`, E phrygian
3/4 at 117 BPM, a 32-bar loop of 49.2 s, 1,065 bytes packed). Its motif is a phrase and its exact mirror, the
beam tipping and the ball carried up; nothing the refine changed touches what it leans on.

## 17. The art

The art stage's: [alch/ART.md](alch/ART.md) (the pieces, the pictures, the room left) and
[alch/CLOCKS.md](alch/CLOCKS.md) (the clock study). Four pieces of floor PAINT, no mask: a FEATHER and an ANVIL on
the causeway's two lanes before the beam (light glass, heavy steel), a little BALANCE on the brass steps' landing
(lay the beam level) and GOLD on the cellar floor (lead into gold): 15 blocks, +218 LZ4. The clock is `bal`, the
course's Great Scales in small, whose lead pan sinks down the course (level at the circle, tipping at the gallery,
down at the Stone) and whose gold pan wins in the cellar: +282 LZ4 and 8 masks freed against the crystal, installed
in `tools/bbcourse.py` with the shipped game byte-identical. Together: +500 LZ4, +400 of the binding form; left
for the owner 599 LZ4 under the class budget, 5,972 of the binding form and 34 masks. `alch/art.py` writes the
`.bba` files and `sketch.py` places them; the pictures are `alch/picture-cga.png` and `alch/picture-herc.png`.
