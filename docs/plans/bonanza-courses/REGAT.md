# COURSE "Glacier Regatta" (REGAT): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3). It started from the same day's prototype
([protos/regat.py](protos/regat.py), [protos/README.md](protos/README.md)), was re-laid for
function and fitted to the engine, then **re-laid a second time down the screen** so that
nothing flies across it (section 11). `apps/bonanza/courses/regat.bbc` says `guide`. It is
written by `regat/sketch.py --bbc --force` and never by hand. `regat/measure.py` produces the
numbers in section 3. The course is in NO build yet (no `BZ_COURSES` entry); the pathway step
places it. Distances are in tiles and heights in units. A number marked MEASURED was run on
the tool's model (`bbcourse.Physics`, its autopilot and its camera). None was run on an
emulator or by a player. PREDICTED means arithmetic.*

*The ART step is DONE (2026-12-04, section 17): five pieces of paint (the lighthouse's stripes, the keeper's
cottage, three floor arrows; [regat/ART.md](regat/ART.md)) and a clock study ([regat/CLOCKS.md](regat/CLOCKS.md))
whose pick - ICE YACHTS whose sails fill down the course and the LIGHTHOUSE'S LAMP at the finish - is drawn and
priced but NOT yet named in the course file: a clock's frame is tool code, and this step could not change the
tool. `sketch.py` names the frames by itself once `tools/bbcourse.py` has them. The course as committed still
passes everything section 10 lists (the numbers there are re-taken with the art in); no floor, prop, clock or
way moved.*

**The idea.** ICE + WIND = SAILING. On ice a ball can hardly steer or brake: an arrow adds 1 a
step, a pair 2, and nothing slows you. So the WIND is the engine, and the ball you are decides
what the wind does to you: glass feels it twice, rubber once, steel a quarter. The course is a
regatta across a frozen fjord:
- a downwind reach and a leap as glass;
- a buoy slalom in a gusting crosswind;
- thin ice as rubber;
- a strait beaten into a headwind as steel;
- floes hopped with the gusts;
- the lighthouse.

Every flight (the crevasse, the floe hops, the spring) runs DOWN or UP the screen, along the
diagonal the camera does not pan on.

| field | value |
|---|---|
| level | MEDIUM |
| world | a frozen fjord: ice sheets on open water (`palette 1 ground 1`; the void is the water), plain boards, rock and deep snow |
| balls | RUBBER at the start; GLASS (pad on the hard); RUBBER (the pad at the lake's exit); STEEL (the anchor rock); RUBBER (the beach) |
| finishes | ONE: the cup on the lighthouse terrace (exit 0) |
| families | `uses glass spring wind`: the glass pad family's cracks, one spring, seven blowers (the limit is 7) |
| target time | `target 90`, `limit 99`, medals 60 / 78. MEASURED: the route demo takes **35.3 s** (1,929 steps). It is COMPLETE, with 0 falls and 3 Hops, inside the 30 - 40 s aim |
| clocks | 4: the jetty, the lake's shore, the beach, the lighthouse's lamp. The tool's `crystal` today; the pick is three ice yachts and the lighthouse's lamp ([regat/CLOCKS.md](regat/CLOCKS.md)), waiting on the tool |
| song | `music regatta` (section 16) |
| picture | 832 x 760 px (`width 104`, `origin 304`). ONE part, 57,475 bytes (RECB 4), the art in. Its RECB 8 form is about 64,091, under 65,024 (about 64,387 with the clock pick). LZ4 is 15,908 against the 90 s class's 18,825 |
| the one new idea | the wind is the engine and the ball is the sail: the same air is a gift to glass, a push to rubber and nothing to steel |

![the course as built: the engine's own picture, the route demo in red](regat/map.png)

![the plan](regat/plan.png)

![in the game's projection](regat/iso.png)

## 1. The course, section by section

The route runs DOWN the screen from the jetty to the lake. It runs east along the bottom
through thin ice, the rock and the strait. Then it runs UP the screen over the floes to the
lighthouse.

1. **The jetty** (6..8, 7..10, 4.5 units; rubber): the start, on plain boards. A one-wide
   slipway (9..10, 10) leads down to **the hard** (11..12, 10..11, 3.5 units), which holds the
   GLASS pad (11, 10) and flag 0 (12, 10).
2. **The downwind reach** (the shelf, 13..18, 10..15, 3.5 units; ice; glass): two fans of 6
   on its NW corner, one blowing +x at (12, 11) and one blowing +y at (16, 9). Together they
   push glass DOWN the screen at 12 a step on each axis, and glass is at the 384 cap in half a
   second.
3. **The crevasse**: four tiles of open water on each axis (19..22), crossed corner to corner.
   An updraft fan at (16, 15) blows UP over it with strength 15 and a top of 3 units. Glass is
   lifted 30 a step against gravity's 24, so it floats over. Rubber (15) and steel (3) are not
   lifted, and fall.
4. **The moraine** (6 units, deep snow throughout): the main square (23..27, 20..24), a north
   arm (23..27, 17..19) and a west arm (20..22, 20..24). The arms catch glass that leaves the
   diagonal. Its ramp (24..26, 25..27) runs down to the lake.
5. **The buoy slalom** (the lake, 22..29, 28..34, 3 units; ice; glass):
   - Rows 28..29 are a deep-snow shore under the ramp's foot.
   - A plain RACING LINE runs down x 22..23 and along row 34.
   - Five buoys (bumpers, 25..29 on row 31) stand out from the east shore.
   - A crosswind of 1 blows WEST in gusts (64 steps of every 128) from the fan at (30, 29)
     toward the lee bank, a bumper wall the length of the west shore (x 21).
   - Glass feels 2 against the pair's 2: in a gust it can only hold, and in the lull it steers.
6. **The exit lane** (30..32, 34): the RUBBER pad (30, 34) is the only way off the lake, and
   flag 1 (32, 34) is beyond it.
7. **Thin ice** (33..37, 33..35, 3 units): eleven cracked tiles over the water. Row 34 is a
   straight line of them, with holes either side. Rubber breaks a crack 28 steps after it rolls
   on: go straight and go fast.
8. **The anchor rock** (38..40, 33..35) holds the STEEL pad (39, 34). **The strait** (41..48,
   34..35, ice) has a headwind of 6 down its length from the fan at (49, 34). Steel feels 1
   against the pair's 2 and leans through. Rubber and glass are stopped.
9. **The beach** (49..52, 32..36): the RUBBER pad (50, 33), flag 2 (52, 33) and deep snow on
   its SE (51..52, 34..36).
10. **The floes**, UP the screen: floe 1 (44..47, 27..30) and floe 2 (39..42, 22..25). Each
    floe's corner is one tile of water from the next on both axes, and each has deep snow on
    its SE 2 x 2, where a hop lands. Two fans, -x at (49, 28) and -y at (45, 32), gust together
    (6, 64 of 128 steps). Between them they blow along the hop's own diagonal, over the floes
    and the beach's pad. Hop with the gust behind you.
11. **The spring** (39, 22, gvz 512) on floe 2's NW corner throws you up the diagonal onto
    **the apron** (33..37, 16..20, 5 units), the lighthouse rock's lower step. Deep snow on its
    SE 3 x 3 stops you, and rails stand on its +x and +y edges clear of that corner.
12. **The lighthouse**: a 3-wide ramp (34..36, 14..15) climbs to **the terrace** (32..37,
    10..13, 6 units). The plinth (34..36, 9..10) and the tower (35, 9, 10 units; its top is
    the lamp, the last clock) stand at the terrace's back, with the keeper's cottage (32..33,
    8) beside them. The cup (35, 13) is at the ramp's head.

## 2. Flags, clocks and the camera

- **Flags**:
  - flag 0 on the hard (boards; glass);
  - flag 1 in the exit lane (rubber);
  - flag 2 on the beach (rubber), east of the floes' gust.

  A flag stands only on NORMAL ground (the compiler refuses ice and snow), and a respawn at rest
  in a gust would be blown off a floe. So flag 2 is on the beach, and a floe fall restarts both
  hops.
- **Respawn**:
  - A glass fall at the reach, the crevasse or the lake respawns at flag 0 (glass), two tiles
    from the first fan. A lake fall therefore costs the reach again.
  - Thin ice, rock and strait falls respawn at flag 1 (rubber); the steel pad is seven tiles on.
  - Floe and spring falls respawn at flag 2.
- **Clocks** (4): the jetty (6, 10), the lake's shore (21, 28), the beach (52, 32) and the
  lighthouse's lamp (35, 9, the tower's top). The beach clock stands on the beach's NE corner.
  At (52, 36) its post hid the ball on the route's screen column for 2.1 s (section 11).
  `finish_clock_rule`: the cup sees the lamp.
- **The camera** (MEASURED, `--guide`):
  - G9: the start sees the jetty clock.
  - G10: 4 clocks, no two in one window.
  - **G3 passes on both cards: 4 flights, 0 panned.**
  - G11: no clock touched.
  - G12: the longest stretch with no clock in view is 8.9 s on the CGA and 8.4 s on the
    Hercules (the limit is 15).

## 3. What was MEASURED on the model

All from `regat/measure.py` (section 15) on the file as it stands.

**The reach** (two fans of 6, +x and +y: glass 12 a step on each axis, rubber 6, steel 1; on
ice an arrow adds 1 on each axis; the cap is 384 on an axis). From rest on the shelf's NW
corner:

| ball | hands off | the arrow down the diagonal |
|---|---|---|
| glass | at the cap in 0.56 s; leaves the shelf at (396, 396) | 0.53 s |
| rubber | 1.15 s | 1.00 s |
| steel | never at the cap; leaves at 213 | never; leaves at 301 |

From flag 0, glass holding the arrow down the diagonal is on the moraine in 3.11 s.

**The crevasse** (4 tiles of water on each axis, the moraine 2.5 units over the shelf, the
updraft 15 with a top of 52 px). Ten lines offset off the diagonal, launched at 64, 192, 320
and 384:

| ball | lines that land | Hops that land |
|---|---|---|
| glass | 10 of 10 (at every speed) | 50 of 50 |
| rubber | 0 of 10 | 0 of 50 |
| steel | 0 of 10 | 0 of 50 |

Glass at the cap down the middle is 1.44 s in the air and moves **0 px across the screen**. It
lands at lvz 192 (it shatters at 552); the worst offset line drifts 38 px across. **A strict
glass gate.**

**The moraine**:
- The ramp: glass from rest with the pair +y reaches the lake at 384 in 1.33 s, and the
  shore's deep snow stops it.
- A shortcut to the apron: glass from rest on every moraine tile, holding east, north and
  up-right, with a Hop at 4 times, reaches the apron **0 of 660** times.

**The slalom** (crosswind 1, gusting 64 of 128 steps), the crosswind-1 table re-taken on this
file:

| from rest on the ice (28, 32) as a gust starts | in the gust (1.2 s) | at the cycle's end |
|---|---|---|
| glass, hands off | -1.0 tile | x 25.5 |
| glass, the pair into the wind | -0.1 (it HOLDS) | x 29.4 |
| rubber, hands off | -0.5 | x 27.0 |
| rubber, the pair into the wind | +0.4 | x 31.0 |

From rest on every lake tile, each of 8 keys, two phases, glass reaches the thin ice still
GLASS **never**: the rubber pad is the only way off. The check counts only a landing. A ball
falling past the thin ice's column is not a landing, and the first pass counted those.

**Thin ice** (11 cracks; rubber breaks one 28 steps after rolling on, steel 14, glass rolling
never):
- Rubber with the pair +x from flag 1 gets across 6 of 6 starts.
- At rest on a crack: rubber 11 of 11 fall, steel 11 of 11, glass 0 of 11.

**The strait** (headwind 6: glass 12 a step, rubber 6, steel 1, against the pair's 2 on ice).
From the rock's east edge holding the pair +x:
- steel is on the beach in 3.8 s;
- rubber and glass get no further than x 41.0.

**A strict steel gate.**

**The floes** (two fans of 6, -x and -y, gusting 64 of 128 steps together). Rubber from rest
steers at the target floe's middle and Hops a few steps before the water, from 16 phases. It
counts when the ball is on the floe 2 s later:

| hop | Hop 4 steps early | 8 | 12 |
|---|---|---|---|
| the pad (50, 33) -> floe 1 | 12 of 16 | 13 | 11 |
| floe 1's SE tile, from rest -> floe 2 | 0 | 1 | 2 |
| floe 1's middle, from rest -> floe 2 | 0 | 4 | 9 |

A diagonal arrow pushes 2.4 a step on each axis against an axial pair's 5.6. So from REST on a
floe's snow, the second hop needs the gust. **The run as a player makes it** goes from the pad,
steering at the spring and Hopping before each water: **16 of 16** phases reach the apron with
the Hop 4 steps early (3.5 - 4.0 s), 14 of 16 at 8 and 13 of 16 at 12. Keep rolling and the
gust carries you.

**The spring** (39, 22, gvz 512; rubber at speed v on each axis toward it, with nothing or with
the up arrow held): it lands on the apron from every speed, 0 to 384. That takes 0.69 - 1.38 s
in the air, and the ball comes down on (37, 20) or (36, 19), in the snow.

**Drops**: as glass, two launches come down on a lower floor, both at 128 and intact: the
ramp's sides (24, 27) -> (23, 28) and (26, 27) -> (27, 28), 1 unit. As steel, none.

**Held arrows** (every arrow and pair from rest on all 325 tiles for 12 s, with the ball a
player has there):
- No tile is one that no arrow leaves.
- Many runs end in a fall. The course has three rails and ice does not forgive (section 13).

**No softlock**: 361 (tile, ball) states, with every move held 0.5 - 9.5 s and let go. All 361
end at the cup or in a fall (61 of them at the cup with no fall); none is stuck.

## 4. Balls, surfaces, lifts

The balls in order:
- rubber starts;
- glass for the reach, the crevasse and the slalom;
- rubber for thin ice;
- steel for the strait;
- rubber for the floes and the finish.

The surfaces:

| surface | where |
|---|---|
| boards | the jetty, the hard |
| ice | the shelf, the lake, the strait |
| deep snow | the moraine, the lake's shore, the beach's SE, the floes' SE 2 x 2, the apron's SE 3 x 3 |
| plain | the lake's racing line, the exit lane, the beach, the floes' run-ups |
| rock | the anchor rock, the lighthouse |

The one lift is the spring. The updraft is a wind, not a lift.

## 5. Precision elements, and the answers to each

- The crevasse: no precision. Glass floats it from any speed on any of ten lines; the answer
  is BEING glass.
- The slalom: hold into a gust and steer in the lull. The bank bounces you and never drowns
  you; the racing line down the west shore is the safe way round.
- Thin ice: a straight line at speed; the holes punish a weave.
- The floes: keep rolling with the gust behind you and Hop at each edge (16 of 16 from the pad).
  Stopping on a floe's snow means waiting for the gust.
- The spring: any speed lands.

## 6. The place on the curve

MEDIUM:
- four ball changes;
- three gates, each a different ball's (glass's crevasse, steel's strait, rubber's thin ice);
- one timed element, the gusts;
- one Hop section.

No timed hazard kills.

## 7. Exits and the pathway

One exit, the cup. The pathway step places the course; nothing here pencils a pad.

## 9. Briefs for the next agents

### The song (for the music agent)

Done: section 16.

### The art (for the art agent)

Done: section 17. The brief as it was left:

**Room.** The part is 57,107 bytes (RECB 4). Its RECB 8 form, which is what binds, is about
63,700: 62,241 MEASURED without the song's 1,482 bytes, plus that section. That leaves about
1,300 bytes under 65,024, and every record counts twice there. The LZ4 room is 3,322 bytes
under the class.

What would carry the idea, in order:
1. a WIND decal on the fans (a sail or a pennant streaming the way the air blows);
2. the buoys as red and white marks;
3. cracks drawn on the thin ice;
4. the lighthouse, the weakest shape: a striped tower, a lamp at its top that is the last
   clock, the cottage's roof.

Every wall is blocks and records: price it against the room.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `sail0` - `sail2`, `light3`;
regat/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, 57,843 bytes in RAM (RECB 4, the song in), the
**8-byte form 62,905 + the song's 1,467 stored = 64,372, 652 under 65,024**; 963 blocks, 129 masks, 1,722
records; LZ4 **16,251** (2,574 under the class's 18,825); `--strict` rc 0, no warning; the route demo 1,929
steps (35.32 s), COMPLETE; `--guide --log BZDREGAT.BIN`: G1 35.1 s, G3 4 flights 0 panned, G9, G10, G11, G12
(8.9 s / 8.4 s) on the CGA and the Hercules; visibility 0 of 7 marks below, 0 hidden stretches on the route
and the recorded demo. The rows below are the stock-clock figures they replace.

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR regat.bbc`, alone: 1 - 2 minutes on a quiet box) | passes, **and under `--strict` (all eight output files identical, byte for byte)**; no warning, nothing `accept`ed |
| the part | ONE part, **57,475 bytes** (RECB 4), the art in: map 19,760, **939 blocks**, 1,726 occluder records, **127 masks** of 256, grid 8,704, props 4,429. RECB 8 form **about 64,091** (62,609 MEASURED without the song section, plus its 1,482), **933 under 65,024**; with the clock pick installed about 64,387, 637 under (regat/ART.md). Before the art: 57,107, 916 blocks, about 63,723 |
| the course budget | LZ4 **15,908** against the 90 s class's 18,825: under, with 2,917 to spare (about 2,570 with the clock pick). Before the art: 15,503 |
| the occluder pass | at most 3 records in a block, 31,110 clocks (bound 50,050), 64 in a block row (bound 128) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the compile refuses otherwise): the cup sees the lamp's clock |
| visibility | 0 of 7 marks below 75%, **0 hidden stretches over 0.5 s** on the route |
| the route demo | **1,929 steps (35.32 s)**, rubber, COMPLETE, 0 falls, 0 returns, 3 Hops |
| `--guide --log BZDREGAT.BIN` | **passes** on the CGA and the Hercules: G1 (35.1 s, at least 25), **G3 (4 flights, 0 panned)**, G9, G10, G11 (no clock touched), G12 (8.9 s and 8.4 s with no clock in view). Re-taken with the art in (the same), and with the clock pick installed in-process (`art.py --check --log`: the same, and visibility 0 of 7 marks below, 0 hidden stretches) |
| the art (section 17) | `--strict` compile byte-identical to the plain one (all eight files); the route demo unchanged (1,929 steps, 35.32 s, COMPLETE); visibility 0 of 7 marks below, 0 hidden stretches; `--selfcheck --only art,courses,clockrule,clockvis,palette,budget,blocks,dither` with the course alone: **78 items green, 4 red, every one the list's** (the lift's slab sprite, TRIAL's and MOON's clock controls, the retired re-stamp's shipped demos: no lift, TRIAL, MOON or shipped demo is in a one-course list). The whole selfcheck and camcheck were NOT re-run: the art moved no floor, prop, clock or way |
| `--selfcheck` with the course alone | **972 items green; 17 red, every one the list's, not the course's** (as KEEP.md section 10 says). It ran in three runs with `BB_TIMES=1`, `--jobs 2`: KEEP's 24 sections plus `wind` (328 ok, 8 red: TRIAL's clock, MILL's stops, the pathway's ROLL, an AUTHOR course, the lift's slab), `pipeover` (20 ok), and the other 39 (624 ok, 9 red: MILL's tube risers, a branch course, TLFT, a commit missing from this shallow clone, the two-part and sheet controls). Four sections (`path`, `pool`, `clockocc`, `clockdig`) CRASH on a one-course list: each looks up FIRST, HOP or ROLL and raises StopIteration, which ends the run with no report at all. That, and a box at load 14 - 16 on four cores, is why the single 69-section run printed nothing in 45 minutes (and the first pass's in 28). The sections' own times on a quieter box add up to about 14 minutes: `hopplan` 278 s, `determinism` 132, `kit` 112, `airsafe` 93, `art` 70, `splitphys` 52; `pipeover` alone is 7 s, not its SC_COST of 200 |
| `--camcheck` (the shipped and test courses with this one) | **12 items green, 1 red, and the red is not this course's**: the DITHER MAP's 1 of 1,901 samples reversing at a tap of 25. Run on REGAT alone (`cam_dither` on its demo, both cards), 0 of 58 / 57 / 56 CGA and 0 of 57 / 56 / 53 Hercules samples reverse at taps of 8, 15 and 25; so the one is another course's in the list (the camcheck names no course for it). The list was the shipped and test courses as this branch's Makefile names them (with CASTLE, VAULT and BENCH) plus REGAT: 74 runs, 133,123 frames, every control red. REGAT's runs: demo 35.3 s, autopilot 30.0 s (CGA), 0 reversals under the shipped camera. 25 minutes |
| `measure.py` | section 3, every section run on this file |

**Not run here.** These are emulator or soak rows, named for the pass that wires the course
in: `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`,
`bonanzaperf`, `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

### The second pass: down the screen (G3, the route time)

- **The camera's G3 failed.** The crevasse was a +x flight across the screen, and the floe hop
  was 5 tiles -x. Every origin was tried and none passed. The fix was a re-lay, as KITE's
  glide was re-laid. The reach is now a 6 x 6 shelf with fans on two sides, so glass runs DOWN
  the screen (+x +y). The crevasse is crossed corner to corner. The floes and the spring run
  UP it (-x -y). Glass at the cap down the middle moves 0 px across the screen in its 1.44 s
  flight.
- **The moraine's arms**: two of ten offset crevasse lines fell beside a 5 x 5 moraine. Arms
  of 3 to the north and west, and the updraft's region widened to the moraine's corner, bring
  it to 10 of 10.
- **The moraine is all deep snow** and the strait is 8 long. Glass could otherwise roll off
  the moraine toward the apron; now 0 of 660 do.
- **The route time** (55.5 s -> 35.3 s): the lake is 8 x 7 with a plain racing line down its
  west shore and along its south edge, and the buoys stand beside that line. The autopilot no
  longer brakes on ice for way points; it spent 15 s in the slalom before. The way points over
  the thin ice are gone. Braking for them let cracks break under the autopilot, and it Hopped
  the thin ice: a +x flight that panned 10 columns. The thin ice is now one leg, rolled
  straight.
- **The floes**: diagonal hops are harder (a diagonal arrow is 2.4 a step on each axis). The
  floes' run-ups are plain and their landings snow (SE 2 x 2). The gust region now covers the
  beach's pad, so the gust helps from the first push. From the pad, 16 of 16 phases reach the
  apron.
- **Flag 2** moved from a floe to the beach. A flag must stand on plain ground, and a respawn
  at rest in a gust on a plain floe would be blown off it.
- **The floes' gust region stops at the beach's row 33.** A wind region is INCLUSIVE of its
  far edge, and the first lay reached row 34: the strait. It blew steel -y off the strait.
- **The lake's fan** moved to the lake's NE corner (30, 29). On row 33, beside the exit lane,
  glass rolling off its tile landed in the lane past the pad and reached the thin ice as glass.
- **The apron's rails** leave its SE 3 x 3 open: the old rails stood where the spring now
  comes in, and the ball bounced off them into the water.
- **Bytes**: the re-lay first compiled to TWO PARTS at width 112 (the RECB 8 form over). The
  lake is one column narrower, the plinth a row shorter and its two rails gone, so the picture
  is 832 px (`width 104`): ONE part.
- **The beach clock** moved from (52, 36) to (52, 32): its post hid the ball for 2.1 s on the
  beach (the visibility check's one hidden stretch). The beach's deep snow moved off the
  route.

### The first pass

- **The crevasse** was a gap every ball crossed. It became 4 tiles with the moraine 2.5 units
  UP and an updraft of 15 over it: glass alone rises (30 against 24).
- **The floes** were 3 x 3 and staggered: 0 - 3 of 16. Four floes became two (time and bytes).
- **The slalom** had four strings of buoys and a 12 x 18 lake (65.7 s). The crosswind went from
  2 to 1, so glass can hold against it.
- **Thin ice** had no straight line: rubber went 0 of 6. A straight lane of cracks: 6 of 6.
- **Bytes**: the first full compile was TWO PARTS and LZ4 22.8 KB. The seracs, the bergs, the
  strait's rock teeth, the boathouse and most rails went (a rail is the dearest thing in the
  picture).
- **`noocclude`** (lode/sketch.py's rule, plus: only cells in the compiler's reach and with
  something in front of them, so no statement idles).
- **The lighthouse**: the cup moved to the ramp's head, and the lamp came down to ZT + 4 so the
  cup's CGA window holds it (`finish_clock_rule`).

## 12. The prototype's risks, each one's outcome

| risk | outcome |
|---|---|
| wind capped at the ground cap | MEASURED: yes, every ball tops out at 384, so the reach is acceleration. The crevasse is an updraft, not a long jump |
| crevasse not a strict glass gate | MEASURED strict: glass 10/10 and 50/50, rubber and steel 0 |
| glass blown back onto thin ice | MEASURED never: one pad on the only lane off the lake, and the fan off that lane's row. Glass rolling on a crack does nothing (0 of 11) |
| glass respawning far back | flag 0 is the respawn for the reach, the crevasse and the lake (section 2). A lake fall costs the reach again: a real cost, left for the playtest |
| flags on ice | none: boards, plain lane, plain beach |
| the lighthouse's shape | a 6 x 4 terrace, a plinth, a 4-unit tower and a cottage: still the weakest after the refine. The art step painted the tower's red-and-white bands and the cottage's roof, windows and door, and the clock pick puts a lamp room and beams on the tower's top (section 17) |
| the 960 x 832 picture | 832 x 760, and the camera passes G3 on both cards since the re-lay down the screen |
| every wind and crevasse number was arithmetic | all MEASURED now (section 3) |

## 13. For the owner's playtest

1. Does the slalom read as SAILING (drift in the gust, steer in the lull), or as being pushed
   about? And is the racing line round the buoys too easy?
2. Lake falls respawn at flag 0, on the far side of the crevasse: is that too costly?
3. Three rails: is ice with open edges MEDIUM, or HARD?
4. The floes: does "keep rolling with the gust" read from the fans?
5. The lighthouse: does it read as one?

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/regat/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/regat/sketch.py --bbc --force   # apps/bonanza/courses/regat.bbc (a quick compile for noocclude: 10 s)
python3 tools/bbcourse.py -o DIR apps/bonanza/courses/regat.bbc    # alone: 1 - 2 minutes; DIR/BZDREGAT.BIN is the route demo
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/regat.bbc
python3 tools/bbcourse.py --guide apps/bonanza/courses/regat.bbc --log DIR/BZDREGAT.BIN
python3 tools/bbmap.py apps/bonanza/courses/regat.bbc -o docs/plans/bonanza-courses/regat/map.png --log DIR/BZDREGAT.BIN
python3 docs/plans/bonanza-courses/regat/measure.py [--only SECTION,...]   # section 3
python3 docs/plans/bonanza-courses/regat/art.py --check --log DIR/BZDREGAT.BIN [--png DIR]   # section 17: the art's
                                                     # files, both clock arms' sizes, guide and visibility
BB_CACHE=0 python3 docs/plans/bonanza-courses/regat/clocks/sheet.py [CONCEPT ...]   # the clock study (CLOCKS.md)
```

## 16. The song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/regatta.bmu`, song 18, named by the course's `music regatta`; the full
account is [regat/SONG.md](regat/SONG.md). A sailor's HORNPIPE in B flat major (only its seven
notes, no accidental in any part) at 102.4 to the quarter, its 8ths swung 19 : 13 by the
clock (`groove 10 9 7 6`), so a bar is 128 sub-ticks - the fans' gust period. The motif LEANS:
up the B flat chord with the top note an 8th early and held, a sail filling, then let go down
the scale; every section ends in the hornpipe's three stamps. Intro (four ship's bells), A the
downwind reach (organ), B the buoy slalom (glockenspiel, G minor: a bar in the gust, a bar in
the lull), C thin ice (music box over a held G) and the strait (organ leaning up into a falling
pedal), D the lighthouse; **the loop 24 bars, 56.2 s**. Phase-true patches only (organ,
glockenspiel, music box, harp, pedal): no horn, whose scoop and vibrato are what the owner
heard as out of tune in KEEP's first song. **1,467 bytes**; in the part, section `S`, 1,482
bytes of RAM and 857 LZ4. MEASURED on the host (bbmusic's sequencer and renders): selfcheck 0
problems, no semitone clash between the tune and its bass or chords, the speaker's worst
tone +2.3 cents and the AdLib's +1.9, no drum blip inside a held note, 0 of 12 two-bar
phrases with the rhythm of the one before.

## 17. The art (2026-12-04; seen only in the tool's picture)

**The clocks** ([regat/CLOCKS.md](regat/CLOCKS.md)): three concepts studied in the course's real picture on both
cards - `sail` (an ICE YACHT, the digits on its mainsail, the sail filling down the course), `light` (a harbour
LANTERN that lights as the lighthouse nears) and the pick, `regatta`: yachts at the jetty (slack), the lake
(drawing) and the beach (full), and the LIGHTHOUSE'S LAMP on the tower (a lamp room, a gallery, beams). It
costs +360 bytes of RAM (about +296 in the RECB 8 form: 16 fewer records), +24 blocks, +2 masks and +344 LZ4
against `crystal`, and keeps G3, G9 - G12 and visibility as they were. **It is not yet named in the course**:
a frame is tool code (`_CLOCK_DRAW`), the tool was not this step's to change, and CLOCKS.md's last section is
the lift; `sketch.py` writes the four `frame` clauses itself once the tool has them.

**The art** ([regat/ART.md](regat/ART.md), [regat/art.py](regat/art.py)): five pieces of paint, no mask - the
lighthouse tower's red-and-white bands, the keeper's cottage (a roof, lit windows, a door), chevrons on the exit
lane pointing over the thin ice (straight and fast), and an up-the-screen arrow on each floe's run-up (the hop's
own diagonal, the second at the spring). **+23 blocks, +368 bytes of RAM, +405 LZ4.** The buoys, the cracks and
the fans are props that draw themselves, and the fans' air is already drawn, so none is painted. **Room left
with the clock pick installed: about 637 bytes in the RECB 8 form and 2,570 of LZ4**, kept for the owner's
occluder work. Nothing has been seen on a real screen or an emulator.
