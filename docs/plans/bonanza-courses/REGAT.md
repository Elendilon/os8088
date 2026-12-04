# COURSE "Glacier Regatta" (REGAT): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3): the prototype of the same day
([protos/regat.py](protos/regat.py), [protos/README.md](protos/README.md)) re-laid for
function and fitted to the engine. `apps/bonanza/courses/regat.bbc` says `guide` and is
written by `regat/sketch.py --bbc --force`, never by hand; `regat/measure.py` makes section
3's numbers. It is in NO build yet (no `BZ_COURSES` entry): the pathway step places it.
Distances are tiles, heights units. A number marked MEASURED was run on the tool's model
(`bbcourse.Physics`, its autopilot and its camera), never on an emulator and never by a
player; PREDICTED is arithmetic.*

**The idea.** ICE + WIND = SAILING. On ice a ball can hardly steer or brake (an arrow is 1
a step, a pair 2, and nothing slows you), so the WIND is the engine - and which ball you
are decides what the wind does to you: glass feels it twice, rubber once, steel a quarter.
The course is a regatta across a frozen fjord: a downwind reach and a leap as glass, a
buoy slalom in a gusting crosswind, thin ice as rubber, a strait beaten into a headwind as
steel, floes hopped with the gusts, and the lighthouse.

| field | value |
|---|---|
| level | MEDIUM |
| world | a frozen fjord: ice sheets on open water (`palette 1 ground 1`, the void is the water), plain boards, rock and deep snow |
| balls | RUBBER at the start; GLASS (pad on the hard), RUBBER (two pads at the slalom's exit), STEEL (the anchor rock), RUBBER (the beach) |
| finishes | ONE: the cup on the lighthouse terrace (exit 0) |
| families | `uses glass spring wind`: the glass pad family's cracks, one spring, six blowers (the limit is 7) |
| target time | `target 90`, `limit 99`, medals 60 / 78. MEASURED: the route demo **55.5 s** (3,029 steps), COMPLETE, 0 falls, 5 Hops - OVER the 30 - 40 s aim (section 10) |
| clocks | 4: the jetty, the lake's shore, the beach, the lighthouse's lamp |
| song | `music regatta` (section 9's brief; `apps/bonanza/music/regatta.bmu` is the next agent's) |
| picture | 832 x 744 px (it was 960 x 824 at the first full compile) (`width 104`, `origin 176`). ONE part, 57,224 bytes (RECB 8 form under 65,024), LZ4 15,242 against the 90 s class's 18,825 |
| the one new idea | the wind is the engine and the ball is the sail: the same air is a gift to glass, a push to rubber and nothing to steel |

![the course as built: the engine's own picture, the route demo in red](regat/map.png)

![the plan](regat/plan.png)

![in the game's projection](regat/iso.png)

## 1. The course, section by section

1. **The jetty** (6..8, 7..10, 4.5 units; rubber). The start, plain boards, a slipway
   one wide down to **the hard** (11..12, 10..11, 3.5): the GLASS pad and flag 0.
2. **The downwind reach** (13..26, 8..13, 3.5; ice; glass). Two fans of 6 blow +x the
   length of the shelf (glass 12 a step, rubber 6, steel 1); the pair adds 2. Glass is at
   the 384 cap in half a second. **The crevasse**: four tiles of open water (27..30), and
   a fan on its west lip blowing UP (strength 15, top 3 units): glass is lifted 30 a step
   against gravity's 24 and floats over; rubber (15) and steel (3) are not, and fall.
3. **The moraine** (31..37, 7..12, 6 units; snow, deep snow 31..34 to land in). Its ramp
   (34..36, 13..15) runs down to the lake.
4. **The buoy slalom** (26..36, 16..24, 3; a deep-snow shore, then ice; glass). One
   string of buoys (bumpers, 31..36 on row 20) from the east shore; a crosswind of 1
   blows WEST in gusts (64 steps of every 128) toward the lee bank, a bumper wall the
   length of the west shore. Glass feels 2 against the pair's 2: in a gust it can only
   hold; hands off it drifts a tile; in the lull it steers.
5. **The pads** (35..36, 25): two RUBBER pads across the exit lane, so no glass ball
   leaves the lake; flag 1 (35, 26).
6. **Thin ice** (33..38, 28..32, 3): twenty cracked tiles over the water, a straight lane
   of them down x 35 and holes either side. Rubber breaks a crack 28 steps after it rolls
   on: go straight and go fast.
7. **The anchor rock** (33..37, 33..36): the STEEL pad (36, 35). **The strait** (38..46,
   34..35, ice): a headwind of 6 down its length. Steel feels 1 against the pair's 2 and
   leans through; rubber and glass are stopped.
8. **The beach** (47..51, 32..36, snow): the RUBBER pad (48, 32).
9. **The floes** (47..50, 27..30 and 42..45, 24..27; snow), a tile of water between, each
   sharing one row with the next; two fans across them gusting in turn (6, 64 of 128 steps,
   half a period apart). Hop when the gust is behind you. Flag 2 (48, 30).
10. **The spring** (44, 24, gvz 512) on the second floe throws you onto **the apron**
    (41..46, 20..22, 5 units), the lighthouse rock's lower step.
11. **The lighthouse**: a 3-wide ramp (44..46, 18..19) up to **the terrace** (41..46,
    14..17, 6 units); the plinth (43..45, 12..14) and the tower (44, 13) at its back, the
    keeper's cottage (41..42, 12) beside it. The cup (45, 16) at the ramp's head.

## 2. Flags, clocks and the camera

- **Flags**: flag 0 on the hard (glass), flag 1 in the exit lane (rubber), flag 2 on the
  first floe (rubber). A flag cannot stand on ice, so each stands on boards or snow.
- **Respawn**: glass falls at the reach or the crevasse respawn at flag 0 (glass), two
  tiles from the first fan; falls on the lake at flag 0 too, which is the reach again -
  the price of the slalom. Thin ice, rock and strait falls respawn at flag 1 (rubber); the
  steel pad is three tiles on. Floe and spring falls at flag 2.
- **Clocks** (4): the jetty (6, 10), the lake's shore (25, 16), the beach (51, 36), the
  lighthouse's lamp (44, 13, the tower's top). `finish_clock_rule`: the cup sees the lamp
  (the tower was lowered for it, section 11).
- **The camera**: G9 (the start sees the jetty clock) and G10 (4 clocks, no two in one window) pass. **G3 FAILS**: on the CGA the route demo pans 8 columns in the crevasse flight (frame 366), 3 in a flight at frame 1029 and 1 at frame 1703. Every origin the width allows (160, 176, 192, 208) was tried: 160 gives 1 / 10 / 16, 192 gives 16, 208 gives 16 / 8. The crevasse is a +x flight across the screen after a +x run (KITE's lesson: a flight across the screen leaves the 200 px band; KITE re-laid its glide UP the screen), and the floe hop is 5 tiles -x. Fixing it is a re-lay, not a tune: section 12. `origin 176` (the least panning) is kept.

## 3. What was MEASURED on the model

All from `regat/measure.py` (section 15) on the file as it stands.

**The reach** (tailwind 6: glass 12 a step, rubber 6, steel 1; the cap 384):

| ball | hands off | the pair +x |
|---|---|---|
| glass | at the cap in 0.56 s, 1.5 tiles | 0.49 s, 1.3 tiles |
| rubber | 1.15 s, 3.0 tiles | 0.87 s, 2.3 tiles |
| steel | never at the cap before the lip (12.5 tiles) | 2.33 s, 5.9 tiles |

Glass from flag 0 with the pair: on the moraine in 4.65 s. The wind is ACCELERATION, not
speed: every ball tops out at 384 - which is why the crevasse is not a long jump.

**The crevasse** (4 tiles of water, the moraine 2.5 units over the shelf; the updraft 15,
top 52 px): glass lands 6 of 6 lines at 64, 192, 320 and 384, and 36 of 36 with a Hop;
rubber and steel 0 of 6 and 0 of 36 at every speed. Glass at the cap down the middle: 1.29 s
in the air, lands at lvz 180 (it shatters at 552). **A strict glass gate.**

**The moraine's ramp**: glass from rest with the pair reaches the lake's shore at 321 - 322
in 1.3 - 1.6 s, and the two rows of deep snow stop it before the buoys.

**The slalom** (crosswind 2, gusting 32 of 128 steps):

| | in a gust (1.2 s from rest on (33, 21)) | at the gust's end |
|---|---|---|
| glass, hands off | -2.0 tiles | back to x 27.5 (the bank) |
| glass, the pair into the wind | -1.0 | x 31.4 |
| rubber, hands off | -1.0 | x 30.5 |
| rubber, the pair into the wind | -0.1 | x 34.4 |

(Measured with the course's crosswind before the last change, 2; it is now 1 gusting 64 of 128: glass hands off -1.0 tile in a gust, glass with the pair -0.1 - it HOLDS; rubber with the pair +0.4.) From rest on every
lake tile, each of 8 keys from two phases: glass reaches the thin ice still GLASS **never**
(the two pads close the lane).

**Thin ice** (20 cracks; rubber breaks one 28 steps after rolling on, steel 14, glass
rolling never): rubber with the pair +y from flag 1 across 6 of 6 starts; at rest on a
crack rubber 20 of 20 fall, steel 20 of 20, glass 0 of 20 - so a glass ball blown onto
thin ice could not hurt it, and none can reach it (above).

**The strait** (headwind 6): steel from the pad or the rock's far side with the pair +x on
the beach in 3.8 s; rubber's furthest x 41.5, glass's 39.3. **A strict steel gate.**

**The floes** (two fans of 6, 64 of 128 steps, half a period apart; rubber steering at the
target, Hop a few steps before the edge, 16 phases):

| hop | Hop 4 steps early | 8 | 12 | no Hop |
|---|---|---|---|---|
| beach (48, 33) -> floe 1 (48, 30) | 9 of 16 | 7 | 0 | 0 |
| floe 1 (49, 27) -> floe 2 (44, 27) | 13 of 16 | 13 | 12 | 0 |

The misses are the phases with the gust in your face: wait for it to turn.

**The spring** (44, 24, gvz 512; rubber at speed v toward it): from rest or at 96 it falls
short; at 192 with -y held, or 288 and more held or not, it lands on the apron (0.69 -
0.78 s in the air).

**Drops**: as glass, one launch of all the glass tiles' open edges at 128 and 384 comes
down on a lower floor ((34, 15) -> (33, 16), 1 unit, intact); every other comes down in the
water. As steel, none.

**Held arrows** (every arrow and pair from rest on all 428 tiles, 12 s, the ball a player has
there): no tile no arrow leaves. Many end in a fall - the course has five rails (section 11)
and ice does not forgive: section 13 asks the owner whether that is MEDIUM.

**No softlock**: 472 (tile, ball) states, every move held 0.5 - 9.5 s and let go: the cup or a
fall from all 472; none stuck.

## 4. Balls, surfaces, lifts

Rubber starts; glass for the reach, the crevasse and the slalom; rubber for thin ice; steel
for the strait; rubber for the floes and the finish. Surfaces: boards (jetty, hard), ice
(shelf, lake, strait), deep snow (the moraine's landing, the lake's shore, the beach, the
apron's west half), snow (moraine, floes, exit lane), rock (anchor rock, lighthouse). The
one lift is the spring; the updraft is a wind, not a lift.

## 5. Precision elements, and the answers to each

- the crevasse: no precision - glass floats it from any speed; the answer is BEING glass.
- the slalom: wait out a gust before steering back east; the bank bounces you, it never
  drowns you.
- thin ice: a straight line at speed; the holes punish a weave.
- the floes: a Hop with the gust behind you; 13 of 16 phases between floes.
- the spring: arrive with speed (192 and -y, or 288).

## 6. The place on the curve

MEDIUM: four ball changes, three gates each a different ball's (glass, steel, and rubber's
thin ice), one timed element (the gusts), one Hop section. No timed hazard kills.

## 7. Exits and the pathway

One exit, the cup. The pathway step places the course; nothing here pencils a pad.

## 9. Briefs for the next agents

### The song (for the music agent)

`apps/bonanza/music/regatta.bmu` (replace its contents, keep the name). A regatta on a
frozen fjord: bright, cold and moving - a sailor's hornpipe in a major key, 6/8 or a
brisk 2/4, the beat steady like a hull on swell. The motif should LEAN: a phrase pushed
forward then let go, as the gusts push and drop. Bell-like high patches (ice), a low
drone or horn for the lighthouse. No dissonance for its own sake (the owner hears out of
tune as a fault). The run is 40 - 60 s; loop cleanly.

### The art (for the art agent)

Room: the part has 7,800 bytes under 65,024 in RAM (its RECB 8 form is what binds; every record counts twice there) and 3,583 LZ4 bytes under the class. What would carry the idea, in order: a WIND decal on the
fans (a sail or a pennant streaming the way the air blows); the buoys as red and white
marks; cracks drawn on the thin ice; the lighthouse - the weakest shape: a striped tower,
a lamp at its top that is the last clock, the cottage's roof; a boathouse on the jetty
(taken out for bytes, section 11); bergs in the open water (taken out for bytes). Every
wall is blocks and records: price it against the room.

## 10. What the course passes (MEASURED, the file as it stands)

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR regat.bbc`, alone: about 7 minutes) | passes, **and under `--strict` (the same part, byte for byte)**; no warning, nothing `accept`ed |
| the part | ONE part, **57,224 bytes** (RECB 4): map 19,344, 865 blocks, 2,014 occluder records, **138 masks** of 256 (33 `noocclude` rects, no `masks banded`), grid 8,014, props 5,114. Its RECB 8 form is under 65,024 (64.9K MEASURED on the step before the last; the part is unchanged since) |
| the course budget | LZ4 **15,242** against the 90 s class's 18,825: under (3,583 to spare) |
| the occluder pass | at most 4 records in a block, 31,110 clocks (bound 50,050), 57 in a block row (128) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the compile refuses otherwise): the cup sees the lamp's clock |
| visibility | 0 of 8 marks below 75%, 0 hidden stretches over 0.5 s on the route |
| the route demo | **3,029 steps (55.46 s)**, rubber, COMPLETE, 0 falls, 0 returns, 5 Hops, 1 boost. OVER the 30 - 40 s aim: the autopilot spends about 15 s in the slalom (on ice it cannot brake to its way points) and about 11 s from thin ice to the beach |
| `--guide --log BZDREGAT.BIN` | **FAILS at G3** (section 2): the crevasse flight pans 8 columns on the CGA. G9 and G10 pass; G1, G11 and G12 were not reached (the check stops at the first refusal) |
| `--selfcheck` with the course alone | **NOT finished**: killed at its 28-minute limit while still compiling on a box shared by five agents |
| `--camcheck` (the shipped and test courses with this one) | **NOT run** (a G3 failure is already known; the run is the list's, 7+ minutes on four cores) |
| `measure.py` | section 3, every section run on this file |

**Not run here, named for the pass that wires the course in** (they are emulator or soak
rows): `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`,
`bonanzaperf`, `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

- **The crevasse** was a gap every ball crossed. It is now 4 tiles with the moraine 2.5
  units UP and an updraft of 15 over it: glass alone rises (30 against 24); MEASURED strict.
- **The floes** were 3 x 3, staggered with no shared row, every hop a diagonal: 0 - 3 of 16
  phases made it. Four wide, each sharing one row with the next: 9 - 13 of 16. Four floes
  became two (time and bytes).
- **The slalom** had four strings of buoys and a 12 x 18 lake: the autopilot spent 18 s
  there and the route was 65.7 s. One string and a 9-row lake; the crosswind 2 -> 1 (glass can hold against it). Still 15 s for the autopilot.
- **Glass blown onto thin ice**: the exit lane was one wide with one pad; widened to two
  for visibility, it needed two pads - measured: no glass ball leaves the lake.
- **Thin ice** had no straight line (holes on x 35): rubber went 0 of 6. Now a straight
  lane of cracks: 6 of 6.
- **Flags on ice**: flag 0 on boards, flag 1 on snow, flag 2 on a snow floe.
- **The pads' visibility**: the glass pad and the rubber pad stood behind rails (63% seen,
  under 75%). The hard is two deep; the exit lane has a stub east of the pads: 100%.
- **Bytes**: the first full compile was 63 KB of picture part plus a 13 KB world part (TWO
  PARTS) and LZ4 22.8 KB. The course is 8 rows shorter, the jetty 3 wide, `width` 120 -> 104;
  the seracs, the bergs, the strait's rock teeth and the boathouse are gone; and **37 of 42
  rails** - a rail is the dearest thing in the picture (blocks and occluder records, and
  the RECB 8 form counts each record twice). Five stay: the lake's south shore, the apron's
  east and south (the spring lands there), the plinth's north and east. ONE part now.
- **`noocclude`** (lode/sketch.py's rule, plus: only cells in the compiler's reach and with
  something in front of them, so no statement idles).
- **The lighthouse**: the cup moved to the ramp's head (shorter finish); the lamp lowered
  from ZT + 7 to ZT + 4 so the cup's CGA window holds it (`finish_clock_rule`).

## 12. The prototype's risks, each one's outcome

| risk | outcome |
|---|---|
| wind capped at the ground cap | MEASURED: yes, every ball tops at 384; the reach is acceleration. The crevasse was rebuilt around an updraft instead of a long jump |
| crevasse not a strict glass gate | MEASURED strict: glass 6/6 and 36/36, rubber and steel 0 |
| glass blown back onto thin ice | MEASURED never: two pads across the only lane off the lake; and glass rolling on a crack does nothing (0 of 20) |
| glass respawning far back | flag 0 is the respawn for the reach, the crevasse and the lake (section 2): the lake's falls go back to the reach - a real cost, left for the playtest |
| flags on ice | none: boards, snow, snow |
| the lighthouse's shape | a 6 x 4 terrace, a plinth, a 4-unit tower and a cottage: still the weakest; the art brief asks for it |
| the 960 x 832 picture | 832 x 744 now. The camera's G3 FAILS on the crevasse flight (section 2): the open risk. The fix is a re-lay - the reach and the crevasse running UP the screen (-x -y), as KITE's glide was re-laid - and the floe hop likewise |
| every wind and crevasse number was arithmetic | all MEASURED now (section 3) |

## 13. For the owner's playtest

1. Does the slalom read as SAILING - drift in the gust, steer in the lull - or as being
   pushed about?
2. The lake's falls respawn at flag 0, the far side of the crevasse: too dear?
3. Five rails: is ice with open edges MEDIUM, or HARD?
4. The floes: is "Hop with the gust" readable from the fans?
5. The lighthouse: does it read as one?

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/regat/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/regat/sketch.py --bbc --force   # apps/bonanza/courses/regat.bbc (a quick compile for noocclude: 10 s)
python3 tools/bbcourse.py -o DIR apps/bonanza/courses/regat.bbc    # alone: about 7 minutes; DIR/BZDREGAT.BIN is the route demo
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/regat.bbc
python3 tools/bbcourse.py --guide apps/bonanza/courses/regat.bbc --log DIR/BZDREGAT.BIN
python3 tools/bbmap.py apps/bonanza/courses/regat.bbc -o docs/plans/bonanza-courses/regat/map.png --log DIR/BZDREGAT.BIN
python3 docs/plans/bonanza-courses/regat/measure.py [--only SECTION,...]   # section 3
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

## 17. The art

(Not yet done: the art agent's, from section 9's brief.)
