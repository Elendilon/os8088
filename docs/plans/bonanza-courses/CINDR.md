# COURSE "Mount Cinder" (CINDR): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3). It started from the same day's prototype
([protos/cindr.py](protos/cindr.py), [protos/README.md](protos/README.md) row 8). The prototype was
measured, re-laid where play or the camera demanded it, and fitted to the engine (section 11).
`apps/bonanza/courses/cindr.bbc` says `guide`. It is written by `cindr/sketch.py --bbc --force` and never
by hand. `cindr/measure.py` produces the numbers in section 3. The course is in NO build yet (no
`BZ_COURSES` entry); the pathway step places it. Distances are in tiles and heights in units. A number
marked MEASURED was run on the tool's model (`bbcourse.Physics`, its autopilot and its camera). None was
run on an emulator or by a player. PREDICTED means arithmetic.*

*The SONG step is DONE ([cindr/SONG.md](cindr/SONG.md), section 16). The ART step is DONE (section 17,
[cindr/ART.md](cindr/ART.md), [cindr/CLOCKS.md](cindr/CLOCKS.md)): three floor marks saying which ball each hazard
is for, 138 bytes of LZ4 and no mask, are IN the course; the clock study's pick, a little VOLCANO (`cone0` -
`cone2`), waits for the lead's tool pass, and until then the course keeps the tool's `crystal`. With the art in:
ONE part of 54,211 bytes, the binding form 61,069 (3,955 spare; 3,627 with the cone), LZ4 17,492 (17,853 with the
cone) against 18,825, 142 masks (139 with the cone).*

**The idea.** THE MOUNTAIN SORTS THE BALLS. A volcano is climbed in three balls, and each of its hazards is
a floor for exactly one of them:
- its LAVA (spikes) is a floor only STEEL walks: steel rides the tips;
- its THERMALS (updrafts) lift only GLASS up its cliffs;
- RUBBER jumps and rolls the rest: the stepping stones, the cracked ledge, the rim in the wind.

At the top the ball goes down a causeway into the crater's throat. The mountain throws it out of its flank,
over the night sea, onto an islet of black sand where the cup is.

| field | value |
|---|---|
| level | HARD |
| world | a volcanic island at night: four octagonal terraces of rock (`palette 0 dim`; the void is the night sea), a lava flow and a crater lake of lava, black sand on the beach and the islet |
| balls | RUBBER at the start; STEEL (the pad at the flow's head); RUBBER (the two pads on the flow's foot); GLASS (the pad under the first thermal); RUBBER (the pad on the balcony, for the rim). The slow way: RUBBER (its pad), then GLASS (the pad at the cracked ledge's end) |
| finishes | ONE: the cup on the islet (exit 0) |
| families | `uses glass life spike tube wind`: spikes and pop-up spikes (lava, geysers), the glass family's cracks, one life, one teleport-launch (the throat), three blowers (two thermals, one gust) |
| target time | `target 90`, `limit 99`, medals 60 / 80. MEASURED: the route demo takes **34.90 s** (1,906 steps). It is COMPLETE, with 0 falls, 1 Hop and all 4 flags, inside the 30 - 40 s aim |
| clocks | 3: the beach, the cracked ledge (terrace 3), the islet. The tool's `crystal` today; the art step's pick, the `cone` volcano, once the tool has it (cindr/CLOCKS.md) |
| song | `music cinder` (section 16): seven 8ths a bar, 1,355 bytes |
| picture | 896 x 624 px (`width 112`, `origin 464`). ONE part, 54,211 bytes in RAM (RECB 4, the song in, the art in). **The binding form (RECB 8 plus the song) is 59,714 + 1,355 = 61,069 bytes, 3,955 under 65,024** (60,042 + 1,355 = 61,397, 3,627 under, with the cone clocks). LZ4 17,492 against the 90 s class's 18,825 (about 17,853 with the cone) |
| the one new idea | the mountain sorts the balls: the same hazard is a floor to one ball and death to the other two |

![the course as built: the engine's own picture, the route demo in red and both branches in cyan](cindr/map.png)

![the plan](cindr/plan.png)

![in the game's projection](cindr/iso.png)

## 1. The course, section by section

The mountain is four octagonal terraces round a crater, centred on the cell corner (22, 22). Terrace 1 is
at 3 units, terrace 2 at 5, terrace 3 at 8, the rim at 11, and the crater's lava lake at 9. The route climbs
the mountain's FRONT (the screen's bottom) from the beach, crosses to its right flank, turns back along
terrace 2, climbs to the rim at its front, and goes down into the crater.

1. **The beach** (22..28, 37..41, 1 unit; rubber): black sand under the first cliff. The start (25, 38)
   stands between two boulders (bumpers at (22, 38) and (26, 38)). The beach clock is at the far corner
   (22, 41).
2. **The beach stair** (23..25, 33..36): 3 wide, 4 long, half a unit a tile, from the beach up to terrace 1.
   Flag 0 is on terrace 1 at (27, 32), where the route turns east.
3. **The geyser field** (terrace 1, the right band x 32..34): two rows of pop-up spikes (y 25 and 23), up
   64 steps of every 128. The row above opens 28 steps after the row below, so the gap climbs the mountain
   at about 2 tiles in 0.5 s. Ride the gap, or wait on the plain row between them.
4. **The stair to terrace 2** (32..33, 19..22): 2 wide, 4 long, half a unit a tile, to a landing two rows
   deep (32..33, 17..18) and flag 1 (32, 18).
5. **The lava flow** (terrace 2, x 29..31, y 19..24): six rows of spikes from terrace 3's cliff to terrace
   2's edge. The STEEL pad is at its head (31, 18). Steel rides the tips half a unit up and walks straight
   down the flow. Rubber's way is the STONES: two stones two tiles long at x 30 (y 20..21 and 23..24), as
   high as steel rides, with one-row Hops between them and a heart on the first (30, 21). At the flow's foot
   an ash ramp (sand, half a unit down) leads off it, and two RUBBER pads span the bank (29, 26) and
   (30, 26), so no steel ball leaves terrace 2 for the rim. A rail on (30, 26)'s +y side keeps a steel ball
   that slid past the ash on the terrace.
6. **The first thermal** (terrace 2 to terrace 3): flag 2 (27, 29) on the bank, the GLASS pad (23, 29), and
   the updraft over (21..22, 29) lifting glass 4 units over its floor to terrace 3.
7. **The slow way round** (rubber, instead of the first thermal): the RUBBER pad (20, 29), the switchback's
   stair (17..19, 29) up to terrace 3 and its landing (16, 29), then back east along the CRACKED LEDGE (eight
   cracks at x 17..20, y 27..28). Rubber or steel at rest on a crack goes through. Rolled, rubber crosses.
   At the ledge's east end the GLASS pad (24, 28) turns the ball to glass for the second thermal.
8. **The second thermal** (terrace 3 to the rim): a 2 x 2 updraft over (27..28, 24..25) lifting glass
   straight up the screen onto the balcony (25..26, 23..24, 11 units). A rail on the balcony's lake sides
   stops glass that drifts too far. The ledge clock stands behind it on terrace 3 (28, 23).
9. **The rim's front, in the wind**: the RUBBER pad on the balcony (25, 25) and flag 3 (24, 26). West along
   the front (x 21..24, y 26) a gust blows toward the lava (strength 5, -y, 64 steps of every 128), off a
   rock at (21, 27). Lean into the gust and coast; roll in the lull.
10. **The causeway** (21, 23..25): one wide, off the rim's front, down 2 units over the lava lake to the
    THROAT (21..22, 21..22). The gust blows down the causeway, so it helps here.
11. **The eruption**: the throat is a teleport to the side vent (33, 26) in the mountain's flank. The vent
    throws the ball (speed 256 / 96 / 768, height 2) out over the sea.
12. **The islet** (35..43, 22..34, 0 units): all black sand, with a rail on three sides (the throw comes in
    over the open -x side). The cup is at (41, 30) and the islet clock at (42, 33).

## 2. Flags, clocks and the camera

| flag | cell | where | the ball it gives |
|---|---|---|---|
| 0 | (27, 32) | terrace 1, where the route turns east from the beach stair | rubber |
| 1 | (32, 18) | the landing over the geyser stair, terrace 2 | rubber |
| 2 | (27, 29) | the bank below the lava flow, terrace 2 | rubber (the glass pad is four tiles on) |
| 3 | (24, 26) | the rim's front, east end | rubber |

The route demo touches all four. The slow way has no flag of its own: a ball lost on the cracks
returns to flag 2 (section 11).

Clocks: the beach (22, 41, 1 unit), the cracked ledge (28, 23, 8 units) and the islet (42, 33, 0 units).
MEASURED with the course guide: the start's window sees the beach clock (G9). No CGA window holds two
clocks (G10). The longest stretch with no clock in view is 6.4 s on CGA and 6.6 s on Hercules on the route
demo (G12, limit 15 s), and the cup's window holds the islet clock (the finish clock rule). No run's ball
footprint touches a clock (G11).

The ledge clock was first at (28, 24). The throat's teleport counts as ground under the ball along a
straight line from the throat to the vent, and that line crosses (28, 24), so G11 refused it. (28, 23)
is off the line.

The camera: `origin 464` puts the picture on the camera's lattice, and only 416 - 464 compile (the course
is 896 px wide). 464 is kept: on the SLOW run, the other origins pan in more flights (416: 3, 432: 4,
448: 6; 464: 1, section 10). I did not re-run the route demo at the other origins after the last changes. Every
flight on the route runs up or down the screen: the two thermal rides and the eruption, which is a thrown
flight and so exempt (G3).

## 3. What was MEASURED on the model

All by `cindr/measure.py` on `bbcourse.Physics`, the course as committed.

- **The route demo**: 1,906 steps (34.65 s on the model's replay, 34.90 s as the compile counts it),
  complete, 0 falls, flags 4 of 4. Steel at 10.8 s (31, 18), rubber at 14.6 s (30, 26), glass at 19.5 s
  (23, 29), rubber at 27.4 s (25, 25).
- **The geysers** (two rows, up 64 of 128, 28 steps apart): rubber from rest at (33, 26), the pair -y held,
  goes through from 16 of 32 phases (116 - 48); from (33, 27), 17 of 32. A player who waits on the plain
  row between the geyser rows and goes when the next row is down gets through from 29 of 32 phases, in
  1.6 - 3.7 s.
- **The lava flow**, from rest on the bank, the pair +y held: STEEL crosses every column (x 29, 30, 31) in
  2.47 s. Rubber and glass FALL at x 29 and 30. At x 31 they cross only because the steel pad at the flow's
  head makes them steel. Steel run down the middle at full pace and let go comes to rest on the foot's
  rubber pad (30, 26) as rubber.
- **The stones** (rubber, the pair +y, a Hop pressed 2 - 10 steps before the lava): from rest at (30, 17)
  it crosses in 2.15 - 2.25 s with 2 Hops for Hops at 2, 4 and 6 steps, and in 2.24 s with one Hop at 10. From
  rest at (30, 18), a tile closer, it FALLS at every timing: it needs the run-up. From rest on a stone, no
  Hop lands on the next stone. The stones are a run, not a staircase.
- **The first thermal** (strength 16; glass is lifted 32 a step against gravity's 24, rubber 16, steel 4):
  glass rolled on at 0 - 288 with a Hop at none or 5 steps, steered for the landing after 6 - 45 steps,
  lands up there 18 of 120; rubber and steel 0 of 120 (highest 8.8 units, the landing is 8). Glass from
  rest on its pad, -x held then -y from step 5 - 20: up in 1.82 s.
- **The second thermal**: glass 24 of 120; rubber and steel 0 (8.9 and 8.3 units; the landing is 11). Glass
  from rest at (27, 25), U held then -x from step 50 or 80: up in 1.73 / 1.96 s. Turning -x sooner falls.
- **The cracks**: rubber and steel at rest on each of the 8 cracks, nothing pressed: 8 of 8 fall. Glass:
  0 of 8. Rubber from rest at (16, 28), the pair +x held: past the cracks in 1.6 s. From (16, 27), the row
  the rock (21, 27) ends, it stops on a crack and falls.
- **The slow way** (the SLOW branch's recorded run): the rubber pad at step 1,150, glass at the ledge's end
  7.1 s later, in the cup at 40.5 s with 0 falls.
- **The rim's gust** (strength 5, -y, 64 of 128; rubber 5 a step, glass 10, steel 1): from rest on flag 3 (24, 26),
  the pair -x held, every ball reaches x 19 along the front from 16 of 16 phases. L held (the pair -x and
  +y) gets rubber and glass there from 0 of 16 (steel 16 of 16). Hands off, 0 of 16. A rubber ball left at
  rest on (22, 26) or (23, 26) for 2.3 s falls from 3 of 4 phases. On (21, 26) the gust blows it into the
  throat.
- **The causeway**: rubber from rest on its head (21, 25), -y held: in the throat in 0.98 s. U held FALLS,
  L held FALLS. Steered from the rim's (24, 26) along the front and down, into the throat from 11, 15 and
  16 of 16 gust phases at damping 8, 12 and 16 (2.5 - 4.7 s).
- **The eruption** (held in the air): rubber lands on the islet for every key but -x, which falls (none:
  (39, 28), 1.87 s in the air). Glass the same (1.42 s). Steel lands for every key (it never gets here:
  the foot's pads).
- **Drops as glass**: 6 launches come down on a lower floor, every one 3 units at 384, intact. As steel: 0.
- **Every arrow from rest on every tile** (690 tiles, 12 s each, the ball a player has there): no tile that
  no arrow leaves. Falls are listed per tile in the run's output, most of them the lava and the crater for
  rubber.
- **No softlock at rest**: 822 (tile, ball) states, moves of one arrow or pair held 0.5 - 9.5 s and let go:
  the cup with NO fall from 728, the cup or a fall from all 822. Stuck: none.

## 4. Balls, surfaces, lifts

- **Rubber** (the start, the flags, the foot's pads, the balcony): the stones (Hops), the geysers (timing),
  the cracked ledge (rolling, never stopping), the windy rim (leaning).
- **Steel** (the flow's head): the lava flow. It is also the only ball the rim's gust cannot push off.
- **Glass** (the bank's pad, the ledge's pad): the two thermals.
- **Surfaces**: black sand (ash) on the flow's foot and all over the islet, so a throw comes down soft and
  stays.
- **Lifts**: two updrafts, `lift` blowers of strength 16 with a top 4 units over their floor.

## 5. Precision elements, and the answers to each (G4, G22)

| element | the demand | the answer |
|---|---|---|
| the geysers | a timed gap | the wave climbs with you, and a plain row between the two geyser rows is a safe wait (29 of 32 phases) |
| the stones | two Hops at the edge | a run-up from the landing's back row; the steel pad beside it is the safe way |
| the thermals | steering a rising glass ball onto a ledge | 18 / 24 of 120 rolled on at random, but held from rest the right way it is 1.7 - 1.9 s every time |
| the cracks | never stopping | the pair +x held from the landing crosses in 1.6 s; a glass ball is safe at rest |
| the rim | a gust toward the lava | the pair -x held reaches the causeway from every phase; a rail-less edge is the HARD part |
| the causeway | one wide, over lava | the gust blows down it; -y held from its head is in the throat in under a second |

## 6. The place on the curve (CD2)

HARD, the eighth of the second set. It asks for everything the earlier courses teach: three balls and their
pads, a timed field, a jump run, updrafts, a wind, and one long eruption with no input but its aim. It is
the first course where the same hazard is a floor for one ball and death for the other two.

## 7. The pathway, and the exits

ONE exit: the cup on the islet (exit 0). Two branches are alternatives, each recorded and each in the cup:

- **STONE** (rubber over the stones instead of steel down the flow): 2,045 steps (37.2 s), 0 falls.
- **SLOW** (rubber by the switchback and the cracked ledge instead of the first thermal): 2,228 steps
  (40.5 s), 0 falls.

The prototype's third branch, STAIR (the switchback's last stair to the rim), is gone with the stair
(section 11). A pathway needs nothing of this course but its one finish.

## 8. Patterns for the props it uses first (the guide's section 4)

- **Pop-up spikes as a moving wave**: two rows on the same period, the upper one seeded 28 steps later.
- **Spikes as a steel floor**: a field only steel walks, with stones at steel's riding height for rubber.
- **A `lift` blower as a glass-only elevator**: strength 16 lifts glass and nothing else.
- **A teleport-launch as an eruption**: the throat swallows the ball and the vent throws it.

## 9. The art and music wishlist

### The song (for the music agent)

Written: [cindr/SONG.md](cindr/SONG.md) (section 16). The course is a night climb, then a release: steady
and tense on the terraces, a held breath on the rim, a burst at the eruption. Nothing in the course is timed
to the song. The geysers' cycle is 128 steps (2.33 s) and the gust's 128 steps.

### The art (for the art agent)

**The room left (MEASURED, the course as committed):**
- **The binding size**: one part in the 8-byte identity form plus the song is 59,538 + 1,355 = **60,893
  bytes, 4,131 under 65,024**. The lead's floor is 2,500 kept back for the art and the owner. An
  occluder record costs 8 bytes there.
- **LZ4**: 17,355 (the song in) against the 90 s class's 18,825: **1,470 left** under the budget. 1.5x is
  28,237, so the budget is reported, not refused.
- **Masks**: 142 of 256, so 114 left.
- **On disk**: about 17.5 KB packed now, so about 2.5 KB to the brief's 20 KB.

**What would help a player read it:**
- a **steel sign** at the lava flow's head beside the steel pad (only steel walks this);
- a **glass / updraft sign** at each thermal's foot (the pad and the column of air), and some shimmer
  paint on the thermal cells;
- **crack paint** that reads "don't stop" on the ledge (the cracks are already drawn; a decal at the
  landing would warn);
- a **windsock or bent grass** on the rim's front showing the gust's direction;
- **glow paint** on the lava and the throat; smoke over the vent in the flank.

**The clock concept**: a smoking cone that erupts as time runs out (the plume grows), or a lava hourglass.
The islet clock could be a buoy or a lantern. The crystal stands in until then.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass, second round: `cone0` - `cone2`;
cindr/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **54,451** bytes in RAM (RECB 4, the song in); the
**8-byte form 60,042 + the song's 1,355 stored = 61,397, 3,627 under 65,024** (the binding figure; 61,069 with
the stock crystal); 930 blocks, **139** masks, 1,820 records; LZ4 **17,854** with the song (971 under 18,825);
`--strict` rc 0, no warning; the route demo 1,906 steps (34.90 s), COMPLETE; STONE 2,045 steps (37.2 s) and SLOW
2,228 steps (40.5 s), both reach the cup (`autopilot_run(c, branch)`, 0 falls). `--guide`, each log alone: the
route demo G1 34.7 s, G3 4 flights 0 panned, G12 6.4 s CGA / 6.6 s Hercules; STONE G1 37.2 s, G3 5 flights 0
panned, G12 7.9 s CGA / 7.4 s Hercules; G9, G10, G11 no clock touched; **SLOW is refused on the CGA's G3**
(8 columns panned in the flight from frame 1,857), the known red below, unchanged by the clock. Visibility: 2 of
17 marks below (the foot pads, below), 0 hidden stretches over 0.5 s on the route and all three recorded runs.
The table below is the stock-clock record.

| check | result |
|---|---|
| `bbcourse.py --strict -o build/cz cindr.bbc` | compiles, **0 warnings**, ONE part: 54,211 bytes in RAM (RECB 4, the song in, the art in; 54,035 before the art); 1,801 records, 142 masks, 916 blocks. With the cone clocks installed in-process: 1,820 records, 139 masks, 930 blocks |
| the binding size (NOTE-1526) | `one_part_len(model, 8)` 59,714 + the song 1,355 = **61,069**, 3,955 under 65,024 (before the art 60,893; with the cone clocks 61,397, 3,627 under) |
| LZ4 | 17,492 against 18,825 (the 90 s class), 1,333 under (17,355 before the art; about 17,853, 972 under, with the cone clocks) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (in the strict compile) |
| G9 / G10 | the start sees clock 0; 3 clocks, no two in one window |
| the route demo | COMPLETE, 1,906 steps (**34.90 s**), rubber, 0 falls, 0 returns, 1 Hop (a short one off the stair's landing onto the steel pad, 0 columns panned), flags 4 of 4 |
| `--guide --log` on the demo and STONE, both cards (re-run after the art, and in-process with the cone clocks: identical) | **pass**: G1 (34.7 / 37.2 s), G3 (0 columns panned in any flight), G11 (no clock touched), G12 (longest with no clock in view 6.4 s CGA, 6.6 s Hercules; STONE 7.9 / 7.4 s) |
| `--guide` on SLOW | G1 and G11 pass on both cards; Hercules passes everything (9.5 s with no clock in view, 0 columns panned). **On CGA two do NOT pass**: G3, the autopilot's run pans 8 columns during the second thermal's ride; G12, 15.3 s with no clock in view (the limit is 15), from the flow's foot round the slow way to the second thermal. See below |
| visibility, on the route audit AND the recorded runs (demo, STONE, SLOW) | 0 hidden stretches over 0.5 s on every run. 2 of 17 marks BELOW: the rubber pads (29, 26) and (30, 26) show 74% against 75%, the rest under (30, 27): the art step found that is the guard rail on (30, 26)'s +y edge (section 13). Re-run after the art, with crystal and with cone clocks: unchanged |
| camera dither map (`cam_dither`), each recorded run alone, both cards, taps 8 / 15 / 25 | **0 reversing samples** on every run (demo 0 of 44 - 49, STONE 0 of 46 - 50, SLOW 0 of 54 - 59) |
| `--selfcheck --only art,courses,clockrule,clockvis,palette,budget,blocks,dither`, after the art, CINDR alone, `-j 2` | **75 ok, 5 FAIL lines, none new**: item 3's exit MOUTHS on the 2 x 2 throat (the refine's, above), and four the list's (item 11's lift slab sprite, 8R's retired re-stamp's shipped demos, 8R's TRIAL / MOON red controls, 8R TRIAL's finish clock) |
| the branches | STONE and SLOW both reach the cup (autopilot, 0 falls) |
| every flag on a route (selfcheck item 8) | ok: the autopilot reaches the cup at step 1,906 touching 4 of 4 flags |
| `--selfcheck` with the course alone (`--only`, 4 batches, `--jobs 2`; path, pool, clockocc, clockdig left out; camcheck alone under the flock, `--jobs 1`) | **972 ok, 18 FAIL lines. Every red but one names the list, not CINDR**: crosscommit (the old commit's tool needs a Makefile in its temp tree), RISERS and their controls (MILL), item 8's red arms (no course needs a branch), AUTHOR's .bzd, item 4 (no route demo is the plain arrows), item 11 (the lift slab: no part with a lift), TWO PARTS and SHEETS controls (a two-part / sheeted pathway), 8R TRIAL / MOON, the pathway (path.bbc's ROLL), lift2 (TLFT), camstop (MILL). **The one that names CINDR is item 3, the exit MOUTHS**: the throat is a 2 x 2 teleport, and its first cell carries the vent's mouth (79 px, all on the glass), while the other three cells carry none and are counted as mouths not on the glass. The negative-control clause is the KEEP / MANOR case. CINDR's own items pass, item 8 among them (4 of 4 flags) |

**SLOW's CGA pan.** It is the same ride the route demo makes with 0 columns. The autopilot arrives at the
thermal from the cracked ledge with the camera in a different state. In the demo the ball passes 240 px
without a pan, and in SLOW the camera pans at 237. I could not steer it away with way points: an approach
from the east is impossible because the thermal takes the ball as soon as it enters row 25. CINDR has one
exit, and COMMON's guide rule covers the route demo and runs to other exits, which both pass. It is
recorded here so nobody takes the SLOW log for a clean one.

**SLOW's CGA G12 (15.3 s).** The slow way runs west and back again, out of sight of the beach and
ledge clocks. A fourth clock on the switchback would share a CGA window with the beach clock (about 184
lines apart vertically, under 200: G10), and the ledge clock is placed for the main route. Moving the
ledge clock west, or a clock concept smaller than the crystal, are the art step's or the owner's to try;
the slow way is 0.3 s over.

## 11. What refinement changed, and why

- **Terrace 1 raised to 3 units (the beach at 1)**, so both stairs (the beach's and the geyser stair) are
  half a unit a tile. MEASURED: on a one-unit-a-tile ramp a slow rubber ball holding the pair stopped at
  y 18.5 and rolled back.
- **The geysers became two rows (25 and 23) of the band's three columns**, a wave 28 steps a row, seeded 42.
  With the seed at 82 or 122 the route demo arrived out of the window and Hopped the rows, and the flight
  panned the camera (G3 on both cards). At 42 it rolls through.
- **The stones**: from rest the prototype's stones were NONE (no Hop lands). Now two stones two tiles long,
  raised to 5.5 units (steel's riding height, so there is no step anywhere in the flow), with an ASH ramp
  down off the flow's foot. A drop there was a flight, and the camera panned (G3).
- **The flow's foot**: two rubber pads across the whole bank and a rail, so steel cannot carry on to the rim.
- **The second thermal** is 2 x 2 (27..28, 24..25), so glass rises straight up the screen. The 1-tile
  thermal panned 16 columns on Hercules.
- **The slow way ends in a glass pad (24, 28), and the switchback's LAST STAIR is gone.** The stair (x 27,
  rows 20 - 22, one unit a tile) was rubber's way to the rim. Held straight up the column, rubber climbs it
  with no flight at any speed (MEASURED). But the autopilot Hops its foot, and on CGA that flight panned
  2 columns. A glass ball on that column is in the second thermal and rides it, so STAIR was no alternative
  for glass. Now the slow way bypasses the first thermal only and rejoins the route for the second.
- **The wind's rock moved to (21, 27)**: it stood in the glass landing at (24, 27).
- **The causeway leaves the rim's FRONT, in the wind** (x 21), and the gust blows down it.
- **The islet** is bigger (35..43, 22..34), all sand, with rails on +x, -y and +y. Rubber bounced off the
  first one. A -x rail made the tube's exit refuse (the vent's landing must be a floor).
- **The vent wall** was raised to 6.5 units: the mouth no longer fit once terrace 1 rose.
- **The clocks**: beach (22, 41), ledge (28, 23), islet (42, 33), after a long search. Several spots hid
  the ball, stood on split cells, shared a window (G10) or met the ball (G11). The ledge clock left (28, 24)
  because the throat's straight teleport line counts as ground contact through it.
- **The lake has no occluder records** (13 `noocclude` rects over the lava lake's cells, keeping the
  throat, the causeway and the balcony's edge). The lake holds no ball at rest: rubber and glass burst on
  it, and steel never reaches the rim. Without them the binding size had 731 bytes spare.
- **The start moved to (25, 38).** At (24, 38) the dither map had one reversing sample on Hercules on the
  beach stair (frame 82, (24, 34)). At (24, 39) the Hercules camera panned 16 columns in the second thermal.
  At (25, 38) both are clean.
- **The branches** fork at a main way and end on one, so each run rejoins the route and finishes in the cup.
- **Every flag on a route** (the selfcheck's item 8 found flags 0, 1 and 3 on no route). The autopilot
  counts a way as reached when the ball's footprint touches its tile, so it cuts the corner a flag stood
  on. Flag 0 moved to (27, 32), where the route turns east. The geyser stair moved down a row (y 19..22),
  so its landing is two rows deep and flag 1 stands on its front row (32, 18), which the route crosses. The
  slow way's flag on the switchback landing (16, 29) is gone: every other flat cell on that way is a crack,
  or past the cracks (a shortcut). A ball lost on the cracks returns to flag 2.

## 12. The prototype's risks, each one's outcome

| risk (protos/README.md row 8) | outcome |
|---|---|
| about 22 of the 127 tiles are the throat's teleport and flight | MEASURED: the last 3 s or so of the route demo are the teleport and the throw, the throw itself 1.9 s in the air (steps 1,783 - 1,886 of 1,906) |
| a `teleport launch` does not clear the cone | the throw leaves the side vent (33, 26) on the flank, not the crater, so it does not have to |
| a bold rubber ball can leap the rim to the throat | NOT MEASURED. The causeway is faster (under a second from its head), so a leap buys little |
| 12 KB predicted | MEASURED 17.5 KB LZ4 with the song, inside the 18,825 budget |
| branches STONE 8, SLOW 12, STAIR 9 | STONE and SLOW pass and finish; STAIR is gone with the last stair (section 11) |

## 13. For the owner's playtest

1. **The rim's front has no rail.** Hands off in a gust, rubber falls in 1.4 - 2 s. Is that the HARD you
   want, or should a low rail guard (22..23, 26)'s lava side?
2. **The thermals are strict when rolled on**: 18 / 24 of 120 random approaches land. The held technique is
   reliable. Is it readable without a sign?
3. **The cracked ledge kills a rubber ball that stops** (8 of 8). Row 27 ends at the wind's rock, so a
   ball pushed along row 27 stops there and falls. Should the rock move, or the cracks stop at x 19?
4. **The stones need a run-up**: from the landing's front row they fail at every timing.
5. **The geysers**: about half the phases from rest; waiting on the plain row is the answer.
6. **The two foot pads show 74%** (the visibility mark is 75%, one pixel short): MEASURED by the art step, the
   35 px each are under the guard rail on (30, 26)'s +y edge, not the half tile at (30, 27). Striking the rail
   clears both to 100%; its lowest legal height makes them worse (71 / 73%). Move the rail, or `accept mark`
   with that reason (cindr/ART.md).
7. **The eruption's -x key falls** for rubber and glass: holding back throws you short into the sea.
8. **The slow way has no flag**: a rubber ball lost on the cracks goes back to flag 2 (27, 29), 11 tiles
   and a pad swap behind. A flag could go back on the switchback's landing once the autopilot (or a
   recorded demo) is made to touch it.

## 14. Proposed to the owner (the course plays without them)

- A low rail on the rim's front, if section 13's question 1 says so.
- A sign set for the three balls (section 9): DONE as floor marks at the lava's head and both thermals
  (cindr/ART.md); the glow paint, vent smoke and windsock were left out for the LZ4 room.

## 15. How the pictures and the course are made

```
cd docs/plans/bonanza-courses/cindr
python3 sketch.py                      # plan.png, iso.png
python3 sketch.py --bbc --force        # apps/bonanza/courses/cindr.bbc
python3 measure.py [--only SECTIONS]   # section 3 (`demo` and `slow` read build/cz's logs)
cd ../../../..
python3 tools/bbcourse.py --strict -o build/cz apps/bonanza/courses/cindr.bbc      # the part and the route demo
python3 tools/bbcourse.py --guide apps/bonanza/courses/cindr.bbc --log build/cz/BZDCINDR.BIN --log build/cz/br_STONE.BIN
python3 tools/bbmap.py apps/bonanza/courses/cindr.bbc -o docs/plans/bonanza-courses/cindr/map.png \
    --log build/cz/BZDCINDR.BIN --log build/cz/br_STONE.BIN --log build/cz/br_SLOW.BIN
# the branch logs: bbcourse.autopilot_run(c, branch="STONE" | "SLOW"), written with encode_log
# the selfcheck, the course alone, in batches with --jobs 2 and without path, pool, clockocc, clockdig
#   (they name shipped courses); its camcheck section alone under the shared flock, --jobs 1
```

After the art (cindr/ART.md, the commands):

```
python3 docs/plans/bonanza-courses/cindr/art.py --check --png docs/plans/bonanza-courses/cindr \
    --log build/cz/BZDCINDR.BIN --log build/cz/br_STONE.BIN --log build/cz/br_SLOW.BIN   # both clock forms
python3 docs/plans/bonanza-courses/cindr/art.py --price          # each piece alone
cd docs/plans/bonanza-courses/cindr/clocks && BB_CACHE=0 JOBS=2 python3 sheet.py crystal bcn hour cone
```

## 16. The song

The song stage's account is [cindr/SONG.md](cindr/SONG.md): "Mount Cinder", `apps/bonanza/music/cinder.bmu`,
seven 8ths a bar grouped 2 + 2 + 3, 1,355 bytes packed. Nobody has heard it yet.

## 17. The art

The art stage's account is [cindr/ART.md](cindr/ART.md) and its clock study [cindr/CLOCKS.md](cindr/CLOCKS.md).
Three pieces of floor PAINT say which ball each hazard is for: a STEEL ball at the lava flow's head (29, 18) and a
GLASS ball with an arrow rising out of it before each thermal (24, 29) and (27, 26); 11 blocks, 176 bytes of the
part, 138 of LZ4, no mask. The clock is a little VOLCANO whose plume grows down the course (`cone0` a curl of ash at
the beach, `cone1` a column at the ledge, `cone2` erupting at the islet): +361 LZ4 and -3 masks against the crystal,
drawn and priced in-process (`cindr/clocks/frames.py`), named by `sketch.py` by itself once the lead's tool pass
adds it (CLOCKS.md "Tool support"). `cindr/art.py` writes `apps/bonanza/courses/cindr_*.bba` and the `art` lines.
Nothing was seen on a screen.
