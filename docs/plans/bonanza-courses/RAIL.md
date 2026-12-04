# PROTOTYPE 7, "Roundhouse Junction" (RAIL): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3): the prototype of `protos/rail.py` (its picture
[protos/rail.png](protos/rail.png); the prototype's script moved to [rail/sketch.py](rail/sketch.py)
at refine), fitted to the engine's constraints. `apps/bonanza/courses/rail.bbc` says `guide` and
passes every check a course is held to (section 10); it is in NO build (no `BZ_COURSES` entry, no
pathway pad). `rail/sketch.py` writes the course (`--bbc --force`) and draws the plan;
`rail/measure.py` makes section 3's numbers. Distances are tiles and heights are units; the cells
are the engine's own (the course's, as `rail.bbc` writes them; the sketch's design rows from 18 on
are 4 less, its `WAIST`). A number marked MEASURED was run on the tool's model (`bbcourse.Physics`
and its camera), never on an emulator and never by a player; one marked PREDICTED is arithmetic.
Section 11 is what refinement changed and why, section 12 each of the prototype's known weak points
and what became of it, section 13 the owner's playtest list. Sections 16 and 17 are the song's and
the art's.*

*The SONG is in (section 16: [rail/SONG.md](rail/SONG.md)); it was written before this refine and
every number below includes it. The ART is in (2026-12-04, section 17: [rail/ART.md](rail/ART.md),
[rail/CLOCKS.md](rail/CLOCKS.md)): SUMMIT and COAST nameboards on the turntable's two lines (the
prototype's "which stub is which"), the level crossing's red and white box, a hazard band before the
spiked track - all paint, no mask - and a WATER TOWER clock whose gauge drains down the course, drawn,
priced and checked but shipping as the tool's crystal until the lead adds the frame to the tool. Every
number in sections 10 and the field table is the course WITH its art; the art moved no floor, prop,
clock or way.*

**The idea.** **The ball is the train, and the roundhouse turntable is the junction.** Round a
model railway's oval from the station - the level crossing, the tunnel, the signal box's points, the
steel express over the spiked track and up the incline - into the middle of the oval, where the
turntable deals the ball onto one of two lines, both of them finishes: the MOUNTAIN line to the
summit halt (exit 0) or the COAST line to the pier (exit 1).

| field | value |
|---|---|
| place | prototype 7 of fourteen (MEDIUM); no pad yet (section 7) |
| world | a train set on a table: an oval of embankment, a hill with a tunnel, a rocky mountain spur behind, a sea wall and a pier in front. Everything is a slab over the dark ground (`float`) |
| ball | RUBBER from the start. STEEL (the locomotive) from the steel pads at the head of the express to the rubber pads at its foot: the steel ball is the only one that walks the spiked track, and only rubber is flung up the incline |
| finishes | TWO, equal, chosen on the turntable: the SUMMIT HALT (exit 0, the route) and the PIER (exit 1, `branch COAST`) |
| families | `archway boost gate life spike tube turntable` (drawbridges, a ring plate, pop-up spikes, pads) |
| signature pieces | the LEVEL CROSSING (two drawbridges out of step, a lane each); the LOOP past the signal box whose lever lowers the POINTS; the SPIKED TRACK only steel walks; the INCLINE; the ROUNDHOUSE TURNTABLE; the LEDGE ROAD; the WAVES over the sea wall |
| target time | 50 - 65 s on a first clear (`target 90`'s class, `limit 99`): PREDICTED. MEASURED on the model: the route demo **39.4 s** (2,150 steps), no fall, 1 Hop; the run to the pier **39.6 s** (2,177 steps), no fall, 1 Hop |
| palette | `2 ground 1` |
| clocks | 4: the station's (the start's), the signal box's, the summit's (exit 0's) and the pier's (exit 1's) |
| song | `music roundhouse`, its own: a railway galop in A major (section 16) |
| picture | 896 x 592 px (`origin` and `width` automatic: X0 448, COLS 112, BROWS 74). ONE part, **54,981 bytes** of 65,024 with the song and the art; its 8-byte identity form WITH the song, the one that binds, **61,637** (**3,387 to spare**; about 61,837 and 3,187 once the tank clock is in); **187 masks** of 256 (179 with the tank); LZ4 **17,851** with the song (about 18,190 with the tank) |

![the course as built: the engine's own picture, the route demo in red, the branches in cyan](rail/map.png)

![the run to the pier](rail/map-coast.png)

![the plan](rail/plan.png)

![in the game's projection](rail/iso.png)

## 1. The course, section by section

The course's cells (`rail.bbc`). Z is the floor's height in units.

1. **The station** (x 12 - 17, rows 29 - 31, Z 2). Two tracks along the front, the platform and the
   station house behind. The start is the platform's west end (14, 30); the station clock stands off
   the west curve at (9, 31). A half-unit KERB along the front (a guard rail there hid the tracks), a
   guard rail at the buffer stop and (refine) at the platform's back beside the house.
2. **The west curve and the level crossing** (x 10 - 11, rows 21 - 29). Single track to the first flag
   (11, 27), then two lanes, each its own DRAWBRIDGE (rows 23 - 25), period 256, down 144, out of step
   (seeds 0 and 128): one lane is always coming down as the other goes up. Guard rails both sides.
3. **The bank and the back straight** (rows 17 - 21 rising Z 2 to 4, then row 13 - 16). A ramp up to
   the back of the oval.
4. **The tunnel** (a `keep` tube, (15, 14) to (22, 14)). Into the hill's foot and out of its far face;
   the girder bridge of the Mountain line crosses the hill's roof above it. Flag 2 at (23, 14).
5. **The signal box and the points** (x 24 - 31, rows 11 - 15, Z 4). The main road east is broken by
   a DRAWBRIDGE, the points (29 - 30, 13 - 14), raised. The LOOP climbs past the signal box (rows 11 -
   12) over the LEVER, a ring plate at (28, 11), and comes back down onto the points, now lowered for
   good. The signal box clock stands at (29, 10).
6. **The express** (x 33 - 34, rows 15 - 27, Z 4). Two STEEL pads at its head (33 - 34, 16), no boost right after them, then the SPIKED TRACK (x 33 - 34, rows 18 - 21): steel walks it, rubber pops. At
   the corner, boosts throw the ball round onto the run-up (rows 25 - 26), where two RUBBER pads (32,
   25 - 26) make it the light ball again and four rows of boost pads behind them fling it up the
   INCLINE (x 24 - 27, 1 unit a tile, Z 4 to 8; its rail on the far, -y side only). A half-unit kerb wall runs the outside of the express
   and the run-up (the guard rail it replaced hid the pads).
7. **The roundhouse** (Z 8, the middle of the oval). The landing at the incline's top, flag 3 (21,
   24), then the TURNTABLE (18 - 20, 23 - 25, pivot (19, 24)): a 3 x 3 bridge that swings a quarter
   turn every 64 steps, alternating north-south and east-west open. Its stubs: the MOUNTAIN line (up
   the screen, -y), the COAST line (down it, +y), the engine shed (-x), whose heart (the life pickup, (15,
   24)) is the shed's reward, and back the way the ball came (+x).
8. **The Mountain line (exit 0)**. The GIRDER BRIDGE (x 19, rows 15 - 22, one wide, its rail on the
   far side only) over the oval's middle
   and the tunnel's hill to a notch (flag 4 at (19, 13)), the RACK up (rows 9 - 12, 1/2 a tile, to Z
   9.5), LEDGE A, then the LEDGE ROAD west (x 16 - 19, row 8, 1/2 a tile up to Z 11): one tile wide
   with a cliff on its back and the drop on its open front. The SUMMIT HALT (x 11 - 15, rows 7 - 9,
   Z 11) has the goal (x 11 - 12, rows 7 - 8) and the summit clock (13, 6).
9. **The Coast line (exit 1)**. Down a ramp (rows 27 - 30, its rail on the far, -x side) to the SEA WALL (x 19 -
   31, rows 30 - 31, Z 6.5, a half-unit kerb along its front) with five columns of WAVES (pop-up spikes at x 21, 23, 25, 27, 29, period 128, up 48),
   each column rising 27 steps after the one before it so the wave runs WITH the ball. Flag 6 at (32,
   31), the VIADUCT (one tile wide, no rail, x 32 - 36), the pier and its goal (x 38 - 39, rows 30 - 31), the
   pier clock (38, 29), the lighthouse.

## 2. Flags, clocks and the camera

- **Flags** (6): (11, 27) before the crossing; (23, 14) out of the tunnel; (21, 24) the roundhouse
  landing; (19, 13) the mountain notch; (19, 26) the coast road's head; (32, 31) the viaduct. The route
  passes 4, the coast run 5.
- **Clocks** (4, their cells FINAL for the art): the station (9, 31); the signal box (29, 10); the
  summit (13, 6); the pier (38, 29). G9: the start sees the station's. G10: no CGA window holds two.
  G12: the longest stretch with no clock in view is 11.3 s (route) and 14.7 s (coast) on the CGA,
  10.5 s and 13.9 s on the Hercules (the coast's is near G12's 15 s). The signal box clock was moved three times (section 11): on the
  loop it stood in the ball's way, inside the oval it shared a window with the pier's, and further east
  it widened the picture.
- **The camera**: `origin` and `width` are the compiler's (no override): 896 x 592 px. Every flight is
  up or down the screen (G3, 0 panned on both cards).

## 3. What was MEASURED on the model

`rail/measure.py` (section 15), the course as it stands.

- **The start** (14, 30): from a play's first step, +x, +y, -y, R and D held 12 s stay on the station;
  L, U and -x roll off the open west end in 1.7 - 2.3 s (the route goes -x and turns; the curve's
  outer corner is open).
- **The level crossing**: from rest below the bridges, the pair -y: lane x 10 crosses for 108 of 256
  phases, lane x 11 for 108; **the right lane picked, 216 of 256** - the remaining 40 are two moments of
  24 steps (0.4 s) when neither lane will do.
- **The tunnel**: the pair +x from rest at (13, 14) is out at (23, 14) in 1.7 s.
- **The points (the gate, strict)**: without the lever the pair +x from (26, 13) FALLS through the raised
  points; with it thrown it crosses in 1.6 s. Over the lever on the loop: thrown in 1.1 s; down off the
  loop onto the points (+y, then +x), across in 1.5 s.
- **The spiked track (the gate, strict)**: from either steel pad the pair +y is across as steel in 2.5
  s. Steel at rest on a spike stays (it walks spikes, SPEC.md 141.38). RUBBER: from rest on rows 23 -
  25 back up the express, the pair -y with no Hop or a Hop at any of 30 steps: **0 crossings of 93**,
  32 pops (the rest stop short). Rubber at rest on a spike pops.
- **The incline (strict)**: rubber from rest on either rubber pad, the pair -x, is on the landing (Z 8)
  in 2.6 s. Rubber from REST on the incline stalls at every tile (Z 4.5, 5.5, 6.5). STEEL, were the
  rubber pads not there, gets to Z 7.56 of 8 and rolls back: the incline is rubber's, which is why the
  rubber pads sit before it.
- **The turntable**: from rest on the pivot, a pair toward each stub leaves for 112 of 256 phases and
  falls for 144 (off the edge the table has not yet lined up). At rest on the pivot the ball stays (4.7
  s from phase 0). The longest wait on the pivot for a stub to line up is about 76 steps (1.4 s).
- **The Mountain line**: the girder bridge from rest (19, 22), -y: at the notch in 2.3 s. The rack from
  REST at its foot: up in 1.6 s, both lanes. The ledge road from rest on ledge A (19, 8), -x: at the goal
  in 2.4 s. On the ledge road (17, 8): -x reaches the goal, +y and L fall off the open side, the rest
  stay on the mountain.
- **The sea wall**: from rest at the wall's head, the pair +x along it with no stop: 72 of 128 phases on
  row 30, 74 on row 31; the others pop (the wave catches the ball). A player at the wall's head waits 20
  - 90 steps after a play's phase 0, then goes.
- **The viaduct and the pier**: from the flag (32, 31), +x is at the goal in 1.8 s; every other key
  held falls (one wide, no rail - on purpose).
- **Every arrow from rest on every tile** (`held`): 228 tiles x 8 keys x 4 phases, rubber with the lever
  and without, steel on the express's 24 tiles: 15,360 runs; **no tile that no key leaves**. Rubber falls
  9,164 times off the open edges (every one chosen: the curves' outer corners, the crossing's raised
  bridge, the turntable, the viaduct, the ledge road, and since the size cut the near sides of the
  girder bridge, the coast ramp and the incline), steel 348 (236 of them off the incline's open +y side
  from (26, 26): a steel ball is there only in this test, the rubber pads come first in play).
- **No softlock** (`soft`): 239 states (tile, channels, ball) reached from the start; a finish without a
  fall from 236, both exits from each. The other three are cut cells whose CENTRE is void (the
  measurement restarts a ball there; a ball stops off-centre on them), none a place a ball is stuck.
- **The exits**: the route to the summit halt 2,150 steps (39.1 s), exit 0, 0 falls, 1 Hop, 4 of 6 flags.
  The branch COAST to the pier 2,177 steps (39.6 s), exit 1, 0 falls, 1 Hop, 5 of 6 flags. The one Hop
  in each is the lane change at the level crossing.

## 4. Balls, surfaces, lifts

Rubber everywhere but the express. The express's steel pads make the locomotive; the rubber pads at
its foot undo it before the incline. No lift, no ice, no wind, no water.

## 5. Precision elements, and the answers to each (G4, G22)

- **The level crossing**: two lanes out of step - the answer to a timed bridge is the other lane, and
  the flag before it.
- **The turntable**: the answer is to wait on the pivot (it is safe: section 3) until the stub lines up.
- **The ledge road**: one wide over the drop, but at half a tile a unit and climbable from rest.
- **The waves**: follow a wave, never lead it; a flag at the viaduct after them.
- **The viaduct**: one wide, no rail, 5 tiles; straight +x reaches the goal.

## 6. The place on the curve (CD2)

MEDIUM: a little harder than the trial pair, with one choice (which line) and two strict gates (the
lever and the spiked track) both of which the route itself throws on the way. Neither exit is a secret.

## 7. The exits, and the pathway

Two equal finishes: exit 0 at the summit halt (the route), exit 1 at the pier (`branch COAST`). No
pathway pad yet; the two exits are for the owner to wire to two next courses.

## 9. The art and music wishlist

### The song (for the music agent)

Done before this refine (section 16). It was written from the prototype; the brief it did not have:
the moments are the crossing at about 4 s, the tunnel at 9 s, the lever at 14 s, the express and the
incline at 18 - 23 s, the turntable at 25 s (its quarter turn is 64 steps: 1.17 s), and either finish at
about 38 s. If the song is redone, its galop already fits.

### The art (for the art agent)

- **Theme**: a model railway on a table. Green embankment, grey ballast, a red-brick station house, a
  signal box, a stone viaduct, a lighthouse on the pier, a rocky mountain.
- **Clocks** (4, cells FINAL: section 2): the station's could be a STATION CLOCK on a post, the signal
  box's a SEMAPHORE SIGNAL arm, the summit's a mountain HALT's board, the pier's on the lighthouse. No
  flat panels.
- **Decals**: sleepers and rails drawn on the track (the course is all track); a level crossing's
  stripes on the drawbridges; the lever drawn on the ring plate; hazard chevrons before the spiked track;
  the turntable's rails; the rack's teeth; waves' foam on the sea wall; a buffer stop at the station.
- **Tunnel**: the portals want stone arches.
- **The pathway icon** (32 x 24): a locomotive, or the turntable.
- **Limits the art has to keep** (re-run the compile and `--guide` with both logs after any frame,
  decal or gate file: section 15):
  - **ONE PART, and it is the 8-byte form WITH THE SONG that binds** (SPEC.md 141.30.4.1, the lead's
    NOTE-1526): 61,077 of 65,024 - **3,947 bytes of room**, of which at least 2,500 are to be left for the
    art and the owner, so **the art has about 1,450 bytes**. An occluder record costs 8 bytes there; decals
    on floors cost blocks (16 bytes each) and no records. (The compile's own figure, the 4-byte part with the
    song, is 54,421: it is NOT the binding one.) Past 65,024 the course becomes TWO PARTS.
  - **the masks**: 187 of 256 (69 to spare).
  - **the budget**: LZ4 17,412 with the song against the 90 s class's 18,825 - **1,413 bytes** to the
    class (a report, not a refusal, SPEC.md 141.27.5); the package target of about 20 KB on disk leaves
    about **2.5 KB of LZ4**.
  - **the peaks**: twelve rock walls behind the summit were cut for size (section 11); painting them back
    as art costs blocks and, where a ball can be behind them, records.
  - **G10**: four clocks, no two in a window; a clock frame that grows may break that.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `tank0` - `tank3`; rail/CLOCKS.md).
MEASURED with it, `BB_CACHE=0`: ONE part, **55,141** bytes in RAM (RECB 4, the song in); the **8-byte form
59,599 + the song's 2,221 stored = 61,820, 3,204 under 65,024** (the binding figure; 61,620 with the stock
crystal); 961 blocks, **179** masks, 1,793 records; LZ4 **18,191** with the song (634 under 18,825); `--strict`
rc 0, no warning; the route demo 2,150 steps (39.36 s), COMPLETE; the coast run (`measure.py --coast`) 2,177
steps (39.6 s), exit 1; `--guide` over both logs: G1 39.1 / 39.6 s, G3 3 / 2 flights 0 panned, G9, G10, G11 no
clock touched, G12 11.3 / 14.7 s CGA and 10.5 / 13.9 s Hercules. Visibility: 0 of 6 marks below, 0 hidden
stretches over 0.5 s on the route, the route demo and the coast run.

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR rail.bbc`, alone) | passes, and under `--strict` (identical part and demos); no warning, nothing `accept`ed |
| the part | WITH THE ART (`--strict`, `BB_CACHE=0`): ONE part, **54,981 bytes** (RECB 4) of 65,024 with the song: map 16,576, **944 blocks**, the same records and masks; **the binding figure 61,637, 3,387 to spare** (the 8-byte form 59,399 plus the song's measured 2,238); with the tank clock (CLOCKS.md, not yet in the tool) 961 blocks, 179 masks, about 61,837. BEFORE THE ART: 54,421 bytes, 909 blocks, 1,766 occluder records in the part (1,785 before the dithered-out ones), **187 masks** of 256 (211 before the ghost dither; one table), grid 6,773, props 5,852. **THE BINDING FIGURE, the 8-byte identity form WITH the song (2,221 bytes): 61,077, 3,947 to spare.** (Before the size cut it was 65,383 - over by 359 - and the sheet's first figure, 63,143 without the song, had hidden it) |
| the course budget | WITH THE ART, `--sizes`: LZ4 **17,851** with the song against the 90 s class's 18,825 (974 under; about 18,190 with the tank). Before the art 17,412 |
| `noocclude` | written by the sketch over the void no fall reaches, less the cells the compile reports it does nothing at (`NOOC_IDLE`, 172): no statement is stale |
| the occluder pass | at most 5 records in a block, 30,880 clocks (bound 50,050) |
| visibility | **re-run with the art, and with the tank clock in-process: unchanged** - 0 of 6 marks below; 0 hidden stretches over 0.5 s, on the route audit AND on both RECORDED runs (`bbcourse.visibility(c, demo=log)`: the route demo 17 steps over half hidden, none wholly, 39 in the tube; the coast run 0 and 0, 39 in the tube) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule`, G9, G10 | pass (the compile) |
| `--guide`, the route demo and the coast run, both cards | **re-run with the art (`BB_CACHE=0`; the coast log re-made by `measure.py --coast`) and with the tank: identical** - G1 39.1 s and 39.6 s; G3 3 and 2 flights, 0 panned; G9; G10 4 clocks; G11 none touched; G12 CGA 11.3 / 14.7 s, Hercules 10.5 / 13.9 s |
| the route demo | (with the art, `--strict`) 2,150 steps (39.36 s), rubber, COMPLETE, exit 0, 0 falls, 1 Hop |
| the coast run (`measure.py --coast DIR`) | (with the art) 2,177 steps (39.6 s), exit 1, 0 falls, 1 Hop, 5 flags |
| `--selfcheck` on this course alone, with `--only`, 2 jobs, two batches (KEEP's 24 sections less `camcheck`, with `determinism`, `props`, `boost`, `arch`, `nohide`, `unocclude`, `pipeunder`, `pipeover`, `rampplane`; `path`, `pool`, `clockocc`, `clockdig` left out) | batch 1 (13 sections, 7 min): 86 ok; batch 2 (20 sections, 20 min): 339 ok. Every report about RAIL prints clean. The reds are the list's, not the course's, the same as KEEP's and BAY's: an AUTHOR course, moving air, a lift's slab, the clock rule's pre-clock re-stamp, TRIAL's and MOON's clock controls, MILL's two `stop`s, the pathway's ROLL, and the reach's red arm (no demo of a one-course list strays when the reach is tightened). Batch 1 also failed RAIL's exit-MOUTH item: the tunnel's last leg at 7 drew a column whose negative control had nothing to bite; the leg at 8 passes it (batch 2, ok). **Re-run after the size cut and the boost change** (18 sections: `determinism courses routes clockvis flags budget clockrule guard blocks nohide unocclude reachpath boost spike turn gate compact dither`): 244 ok, 6 FAIL, every one the list's (moving air, a lift's slab, the re-stamp, TRIAL's clock controls twice, the reach's red arm) |
| `--selfcheck` after the art (`--only art,courses,clockvis,clockrule`, RAIL alone, 2 jobs, `BB_CACHE=0`) | 43 ok, 3 FAIL, all three the one-course list's (the retired re-stamp's demos; TRIAL's clock controls twice) - the same three HEDGE's and BAY's art steps name. The art moved no floor, prop, clock or way, so the wider selfcheck and the camera were not re-run |
| the camera on RAIL's own runs (the lead's rule: no whole-list `--camcheck`) | `--camcheck` on RAIL with TMIL and BENCH (the scenes it names): RAIL's LATTICE lines, demo CGA 38.9 s 16 two-row frames 0 reversals, Hercules 8 and 0 - then the run raised on a scene a three-course list lacks (no report). **`cam_dither` (taps 8, 15, 25) on the route demo, the coast run and the autopilot, both cards: taps 8 and 15 clean everywhere; at tap 25, 3 of 64 CGA samples on the route demo (the incline's top (24, 26), the landing (23, 26), the ledge road (16, 8)), 1 of 64 Hercules ((17, 8), the ledge road), 2 of 55 CGA on the coast run (the incline's top and landing); the autopilot 0.** Not fixed: see section 12a. A Hercules reversal at every tap at the steel pads (33, 16) WAS fixed (section 11) |

## 11. What refinement changed, and why

- **The waist** (design rows 15 - 17 taken out of the oval's sides): the prototype's route was about 60 s
  on the model, over the brief's 30 - 40. The sides are 4 tiles shorter.
- **The start** moved to the platform's west end (the prototype's (16, 31) was 2 s more).
- **The siding became a LOOP**: a dead-end siding meant reversing; the loop throws the lever on the way
  and comes back down onto the points.
- **The spiked track is the steel gate**. The prototype had steel climb the incline; measured, steel gets
  to Z 7.5 of 8 and rolls back (NO TRAP warned). Now the steel pads make a locomotive for the express,
  which alone walks the spiked track, and rubber pads at its foot make the light ball the boosts can fling
  up the incline.
- **Kerb walls for the express's outer rail**: the guard rail hid the pads (63% visible); a half-unit
  kerb hides nothing (100%).
- **The Mountain line re-laid**: the prototype's cleft Hop and the steps were flights that panned the
  camera (G3). Now: the rack, ledge A and the one-wide LEDGE ROAD up to the summit halt, no Hop.
- **The incline's way point** sits beyond the top so the autopilot climbs instead of hopping (G3).
- **The coast**: the goal straight ahead off the viaduct (the last turn needed a Hop: G3); the waves'
  seeds reversed so the wave runs with the ball (it ran at the ball and forced a Hop).
- **The tunnel is a `keep`** (the prototype's `drop` put the ball out 1 unit up: a flight that panned the
  Hercules 10 columns, G3), its last leg at the roundhouse's height (selfcheck's exit-mouth control).
- **The clocks** placed so G9, G10 and G12 pass and none stands on a lane a bridge uses.
- **A guard rail on the platform's back** (measure: -y from the start fell in 1.3 s).
- **No boost right after the steel pads** (the camera): a ball braked on the pads and let go was thrown back
  down the express by the boost, and the Hercules camera reversed at every tap (`cam_dither`). Without it the
  route is 0.5 s longer and the steel ball still crosses the spikes from rest (2.5 s).
- **THE SIZE CUT** (the lead's NOTE-1526, after the first pass): the binding figure is the 8-byte identity form
  WITH the song, and it was 65,383 - over the one part's 65,024. Guard rails on a NEAR side (+x, +y) stand in
  front of the ball and are where the occluder records were (priced one at a time on the model): the station's
  and the sea wall's front rails became half-unit KERB walls (-376 and -528 bytes), the girder bridge, the coast
  ramp and the incline kept only their far rail (-640, -392, -400), and the twelve PEAK walls behind the summit
  went (-1,478: they set the picture 3 block rows higher). 61,317 now, 3,707 to spare. Floating the sea wall and
  the pier was tried and REFUSED by the numbers (+9,700: a ball behind a floating slab's hole is all records).
  The open near sides cost falls (section 3, `held`), all of them off edges the player can see.

## 12. The prototype's weak points, each one's outcome

- **"The roundhouse is small beside the mountain"**: the mountain lost its peaks' climb (and, for size, the peaks) and is a rack,
  a ledge and a road now; the roundhouse is the middle of the oval and the 3 x 3 turntable with four
  stubs. Still the art's to make it read as a roundhouse (an engine shed on the -x stub).
- **"Which stub is which rests on the legend"**: still true on the model; the Mountain line goes up the
  screen to the hill you see and the Coast line down it toward the sea. The art should put a sign on each
  stub (section 9).
- **"The turntable wait is not in the 47 s"**: the demos include it (both exits at 37.2 - 38.6 s), and
  the measured longest wait on the pivot is about 1.4 s.

## 12a. Open: the dither map at a 25-step tap

`cam_dither` finds samples where a 25-step tap against the ball's travel makes the camera reverse a pan
more than its control does: at the TOP OF THE INCLINE (24, 26) and the landing (23, 26) on the CGA (both
runs), and on the LEDGE ROAD (16 - 17, 8) on both cards (the route). Both are slopes the ball climbs: a
long tap against travel stops it and it rolls back (at the incline, back onto the boost pads, which fling
it up again). Moving `origin` (432 - 464) and widening the picture to 120 columns changed none of them
(they are not the column lattice). The whole-list camcheck's DITHER MAP asserts these taps, so **it will
be red with RAIL in the list** until the incline's run-out or the ledge road is reshaped (a flat landing
longer than the incline's top, or the ledge road's climb moved into the rack). Not done at this stage.

## 13. For the owner's playtest

- Is the level crossing readable - do you see which lane is coming down?
- Does the lever-and-points read as a railway's points (the bridge up, the loop, the bridge down)?
- The spiked track: is it clear the locomotive walks it, and does rubber know to stay off?
- The turntable: does the wait feel fair, and are the two lines obvious?
- The ledge road and the viaduct: one wide and open on purpose - too mean for MEDIUM?
- The size cut left the girder bridge, the coast ramp and the incline with a rail on the far side only, and
  the station and the sea wall with a low kerb: do the open near sides read as railway embankment, or as a trap?
- The waves: does "follow the wave" come across?
- Is 50 - 65 s right for a first clear (PREDICTED)?

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/rail/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/rail/sketch.py --bbc --force   # apps/bonanza/courses/rail.bbc
python3 tools/bbcourse.py -o DIR apps/bonanza/courses/rail.bbc    # DIR/BZDRAIL.BIN is the route demo
python3 docs/plans/bonanza-courses/rail/measure.py --coast DIR    # DIR/BZDRAIL-COAST.BIN: the coast run, exit 1
python3 tools/bbcourse.py --guide apps/bonanza/courses/rail.bbc --log DIR/BZDRAIL.BIN --log DIR/BZDRAIL-COAST.BIN
python3 tools/bbmap.py apps/bonanza/courses/rail.bbc -o docs/plans/bonanza-courses/rail/map.png --log DIR/BZDRAIL.BIN
python3 tools/bbmap.py apps/bonanza/courses/rail.bbc -o docs/plans/bonanza-courses/rail/map-coast.png --log DIR/BZDRAIL-COAST.BIN
python3 docs/plans/bonanza-courses/rail/measure.py                # section 3's numbers (--only <sections>)
python3 docs/plans/bonanza-courses/rail/art.py                    # the art's .bba files (sketch.py takes its lines)
BB_CACHE=0 python3 docs/plans/bonanza-courses/rail/art.py --png docs/plans/bonanza-courses/rail --log DIR/BZDRAIL.BIN --log DIR/BZDRAIL-COAST.BIN
BB_CACHE=0 JOBS=2 python3 docs/plans/bonanza-courses/rail/clocks/sheet.py crystal tank sema   # the clock study
```

`rail/sketch.py` writes the `noocclude` statements itself, less `NOOC_IDLE`; after a layout change,
re-read those off the compile (`c.nooc_idle`, run the sketch with `RAIL_NOIDLE=1` first) so no statement
is stale.

## 16. The song

*(Done 2026-12-04, before the refine.)* **A railway GALOP in A major**, `music roundhouse` (song 21): a
melodic turn for the turntable, 2,221 bytes packed, 1,139 LZ4, 51.6 s a pass. Nobody has heard it. The
write-up is [rail/SONG.md](rail/SONG.md).

## 17. The art

*(Done 2026-12-04.)* Three pieces of PAINT, none standing, none a mask, in `rail.bbc` through
[rail/art.py](rail/art.py) (`rail_*.bba`): **SUMMIT** and **COAST** railway nameboards on the near side
faces of the turntable's two lines, right beside the pivot (the prototype's weak point, section 12);
the **level crossing's** red and white box before both drawbridges; a **hazard band** before the spiked
track. They cost +35 blocks, +560 bytes of the binding 8-byte form and +438 LZ4. The clock is a railway
**WATER TOWER** whose gauge glass drains from the station (full) to the finishes (a quarter): +200
binding, +339 LZ4, -8 masks against the crystal, every guide and visibility check unchanged - drawn,
priced and checked in [rail/clocks/frames.py](rail/clocks/frames.py), named by `sketch.py` the moment
the tool has the frames ([rail/CLOCKS.md](rail/CLOCKS.md), "Tool support"). With the tank the binding
figure is about **61,837** (3,187 under 65,024, past the 2,500 left for the owner) and LZ4 about
**18,190**. The write-up, each piece's price and what was wanted and not drawn is
[rail/ART.md](rail/ART.md).
