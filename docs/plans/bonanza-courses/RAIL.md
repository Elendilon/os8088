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
every number below includes it. The ART is the next step (section 9 is its brief).*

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
| target time | 50 - 65 s on a first clear (`target 90`'s class, `limit 99`): PREDICTED. MEASURED on the model: the route demo **38.6 s** (2,122 steps), no fall, 1 Hop; the run to the pier **37.5 s** (2,063 steps), no fall, 1 Hop |
| palette | `2 ground 1` |
| clocks | 4: the station's (the start's), the signal box's, the summit's (exit 0's) and the pier's (exit 1's) |
| song | `music roundhouse`, its own: a railway galop in A major (section 16) |
| picture | 896 x 616 px (`origin` and `width` automatic: X0 448, COLS 112). ONE part, **57,733 bytes** of 65,024 with the song; its 8-byte identity form (without the song) **63,143** (1,881 to spare); **199 masks** of 256; LZ4 **18,488** |

![the course as built: the engine's own picture, the route demo in red, the branches in cyan](rail/map.png)

![the run to the pier](rail/map-coast.png)

![the plan](rail/plan.png)

![in the game's projection](rail/iso.png)

## 1. The course, section by section

The course's cells (`rail.bbc`). Z is the floor's height in units.

1. **The station** (x 12 - 17, rows 29 - 31, Z 2). Two tracks along the front, the platform and the
   station house behind. The start is the platform's west end (14, 30); the station clock stands off
   the west curve at (9, 31). Guard rails along the front, at the buffer stop and (refine) at the
   platform's back beside the house.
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
6. **The express** (x 33 - 34, rows 15 - 27, Z 4). Two STEEL pads at its head (33 - 34, 16), boost pads
   down the straight, then the SPIKED TRACK (x 33 - 34, rows 18 - 21): steel walks it, rubber pops. At
   the corner, boosts throw the ball round onto the run-up (rows 25 - 26), where two RUBBER pads (32,
   25 - 26) make it the light ball again and four rows of boost pads behind them fling it up the
   INCLINE (x 24 - 27, 1 unit a tile, Z 4 to 8). A half-unit kerb wall runs the outside of the express
   and the run-up (the guard rail it replaced hid the pads).
7. **The roundhouse** (Z 8, the middle of the oval). The landing at the incline's top, flag 3 (21,
   24), then the TURNTABLE (18 - 20, 23 - 25, pivot (19, 24)): a 3 x 3 bridge that swings a quarter
   turn every 64 steps, alternating north-south and east-west open. Its stubs: the MOUNTAIN line (up
   the screen, -y), the COAST line (down it, +y), the engine shed (-x), whose heart (the life pickup, (15,
   24)) is the shed's reward, and back the way the ball came (+x).
8. **The Mountain line (exit 0)**. The GIRDER BRIDGE (x 19 - 20, rows 15 - 22) over the oval's middle
   and the tunnel's hill to a notch (flag 4 at (19, 13)), the RACK up (rows 9 - 12, 1/2 a tile, to Z
   9.5), LEDGE A, then the LEDGE ROAD west (x 16 - 19, row 8, 1/2 a tile up to Z 11): one tile wide
   with a cliff on its back and the drop on its open front. The SUMMIT HALT (x 11 - 15, rows 7 - 9,
   Z 11) has the goal (x 11 - 12, rows 7 - 8) and the summit clock (13, 6).
9. **The Coast line (exit 1)**. Down a ramp (rows 27 - 30) to the SEA WALL (x 19 - 31, rows 30 -
   31, Z 6.5) with five columns of WAVES (pop-up spikes at x 21, 23, 25, 27, 29, period 128, up 48),
   each column rising 27 steps after the one before it so the wave runs WITH the ball. Flag 6 at (32,
   31), the VIADUCT (one tile wide, no rail, x 32 - 36), the pier and its goal (x 38 - 39, rows 30 - 31), the
   pier clock (38, 29), the lighthouse.

## 2. Flags, clocks and the camera

- **Flags** (6): (11, 27) before the crossing; (23, 14) out of the tunnel; (21, 24) the roundhouse
  landing; (19, 13) the mountain notch; (19, 26) the coast road's head; (32, 31) the viaduct. The route
  passes 4, the coast run 5.
- **Clocks** (4, their cells FINAL for the art): the station (9, 31); the signal box (29, 10); the
  summit (13, 6); the pier (38, 29). G9: the start sees the station's. G10: no CGA window holds two.
  G12: the longest stretch with no clock in view is 11.1 s (route) and 12.9 s (coast) on the CGA,
  10.1 s and 12.1 s on the Hercules. The signal box clock was moved three times (section 11): on the
  loop it stood in the ball's way, inside the oval it shared a window with the pier's, and further east
  it widened the picture.
- **The camera**: `origin` and `width` are the compiler's (no override): 896 x 616 px. Every flight is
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
- **The spiked track (the gate, strict)**: from either steel pad the pair +y is across as steel in 2.0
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
  8,188 times off the open edges (every one chosen: the curves' outer corners, the crossing's raised
  bridge, the turntable, the viaduct, the ledge road), steel 76.
- **No softlock** (`soft`): 240 states (tile, channels, ball) reached from the start; a finish without a
  fall from 237, both exits from each. The other three are cut cells whose CENTRE is void (the
  measurement restarts a ball there; a ball stops off-centre on them), none a place a ball is stuck.
- **The exits**: the route to the summit halt 2,122 steps (38.6 s), exit 0, 0 falls, 1 Hop, 4 of 6 flags.
  The branch COAST to the pier 2,063 steps (37.5 s), exit 1, 0 falls, 1 Hop, 5 of 6 flags. The one Hop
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
  - **ONE PART, and it is the 8-byte form that binds**: 57,733 bytes of 65,024 with the song, but the
    identity form (8-byte records, taken without the song) is 63,143 - **1,881 bytes of room**. An
    occluder record the art adds costs 12 bytes across the two forms; decals on floors cost blocks and no
    records. Past it the course becomes TWO PARTS.
  - **the masks**: 199 of 256 (57 to spare).
  - **the budget**: LZ4 18,488 with the song against the 90 s class's 18,825 - **337 bytes** to the
    class (a report, not a refusal, SPEC.md 141.27.5). The package target of about 20 KB on disk leaves
    about **1.5 KB of LZ4** for the art.
  - **G10**: four clocks, no two in a window; a clock frame that grows may break that.

## 10. What the course passes (MEASURED, the file as it stands)

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR rail.bbc`, alone) | passes, and under `--strict` (identical part and demos); no warning, nothing `accept`ed |
| the part | ONE part, **57,733 bytes** of 65,024 with the song: map 17,248, 957 blocks, 2,021 occluder records, **199 masks** of 256 (224 before the ghost dither; one table), grid 7,303, props 5,860. Its 8-byte identity form **63,143**, without the song: **1,881 to spare** |
| the course budget | LZ4 **18,488** with the song against the 90 s class's 18,825 (337 under) |
| `noocclude` | written by the sketch over the void no fall reaches, less the cells the compile reports it does nothing at (`NOOC_IDLE`, 187): no statement is stale |
| the occluder pass | at most 6 records in a block, 32,910 clocks (bound 50,050) |
| visibility | 0 of 6 marks below; 0 hidden stretches over 0.5 s |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule`, G9, G10 | pass (the compile) |
| `--guide`, the route demo and the coast run, both cards | G1 38.6 s and 37.5 s; G3 2 flights each, 0 panned; G9; G10 4 clocks; G11 none touched; G12 CGA 11.1 / 12.9 s, Hercules 10.1 / 12.1 s |
| the route demo | 2,122 steps (38.85 s), rubber, COMPLETE, exit 0, 0 falls, 1 Hop |
| the coast run (`measure.py --coast DIR`) | 2,063 steps (37.5 s), exit 1, 0 falls, 1 Hop, 5 flags |
| `--selfcheck` on this course alone, with `--only`, 2 jobs, two batches (KEEP's 24 sections less `camcheck`, with `determinism`, `props`, `boost`, `arch`, `nohide`, `unocclude`, `pipeunder`, `pipeover`, `rampplane`; `path`, `pool`, `clockocc`, `clockdig` left out) | batch 1 (13 sections, 7 min): 86 ok; batch 2 (20 sections, 20 min): 339 ok. Every report about RAIL prints clean. The reds are the list's, not the course's, the same as KEEP's and BAY's: an AUTHOR course, moving air, a lift's slab, the clock rule's pre-clock re-stamp, TRIAL's and MOON's clock controls, MILL's two `stop`s, the pathway's ROLL, and the reach's red arm (no demo of a one-course list strays when the reach is tightened). Batch 1 also failed RAIL's exit-MOUTH item: the tunnel's last leg at 7 drew a column whose negative control had nothing to bite; the leg at 8 passes it (batch 2, ok) |
| `--camcheck` | SEE below |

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

## 12. The prototype's weak points, each one's outcome

- **"The roundhouse is small beside the mountain"**: the mountain lost its peaks' climb and is a rack,
  a ledge and a road now; the roundhouse is the middle of the oval and the 3 x 3 turntable with four
  stubs. Still the art's to make it read as a roundhouse (an engine shed on the -x stub).
- **"Which stub is which rests on the legend"**: still true on the model; the Mountain line goes up the
  screen to the hill you see and the Coast line down it toward the sea. The art should put a sign on each
  stub (section 9).
- **"The turntable wait is not in the 47 s"**: the demos include it (both exits at 37.5 - 38.6 s), and
  the measured longest wait on the pivot is about 1.4 s.

## 13. For the owner's playtest

- Is the level crossing readable - do you see which lane is coming down?
- Does the lever-and-points read as a railway's points (the bridge up, the loop, the bridge down)?
- The spiked track: is it clear the locomotive walks it, and does rubber know to stay off?
- The turntable: does the wait feel fair, and are the two lines obvious?
- The ledge road and the viaduct: one wide and open on purpose - too mean for MEDIUM?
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
```

`rail/sketch.py` writes the `noocclude` statements itself, less `NOOC_IDLE`; after a layout change,
re-read those off the compile (`c.nooc_idle`, run the sketch with `RAIL_NOIDLE=1` first) so no statement
is stale.

## 16. The song

*(Done 2026-12-04, before the refine.)* **A railway GALOP in A major**, `music roundhouse` (song 21): a
melodic turn for the turntable, 2,221 bytes packed, 1,139 LZ4, 51.6 s a pass. Nobody has heard it. The
write-up is [rail/SONG.md](rail/SONG.md).

## 17. The art

*(The next step.)*
