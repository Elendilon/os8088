# COURSE SPINE, "Dragon's Spine": design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline ([README.md](README.md)
section 3): the prototype of [protos/](protos/README.md) (`protos/spine.py`, its sheet
`protos/spine.png`), fitted to the engine's constraints. `apps/bonanza/courses/spine.bbc` says `guide`
and passes every check a shipped course is held to (section 10). **NOT in the build**: no `BZ_COURSES`
entry and no pathway pad. `spine/sketch.py` writes the course (`--bbc --force`) and draws the sheet;
`spine/measure.py` makes section 3's numbers (its output is `spine/measure.txt`). Distances are tiles
and heights are units; the cells are the engine's own. A number marked MEASURED was run on the tool's
model (`bbcourse.Physics` and its camera), never on an emulator and never by a player; one marked
PREDICTED is arithmetic. Section 11 is what refinement changed and why, section 12 each risk's outcome,
section 13 the owner's playtest list.*

*ART (2026-12-04, section 17): four pieces of paint (the eye round the cup and its brow, scales down the
body's sides, the teeth, the horns' rings; [spine/ART.md](spine/ART.md)) and a clock that is the dragon's EYE
OPENING as the time goes ([spine/CLOCKS.md](spine/CLOCKS.md)), shipped as the crystal until the tool has its
frames. Paint only: no geometry, clock or way point moved, and every run check below was re-taken on the file
with the art.*

**What binds this course is its one part's 8-byte identity form WITH the song** (SPEC.md 142.30.4.1):
**58,104 bytes** of 65,024 with the art (56,878 before the song; its 1,208 bytes and their directory entry
add 1,226), **6,920 under the limit**; with the eye clocks once the tool has them, 58,504 (6,520 under). The
refine left 56,376; the art and the clock spend 2,128 of it (section 17). The prototype was 89,210 before its song: it would have been TWO parts, and section 11 is how a third of it came off.

**The idea.** A sleeping dragon, run from the tip of its tail to its eye. Its SPINES are pop-up
spikes whose timers are stepped cell by cell, so they rise and sink in a WAVE that travels from tail to
head along the back. At the hip the road forks BY BALL: **rubber can jump but cannot walk the spines** -
it runs the back from the waist, a Hop at each gap between the vertebrae, crossing each ridge of spines
while it is down; **steel can walk the spines but cannot jump** - no steel Hop crosses a gap (each vertebra stands
half a unit above the last), but steel rides any spike, so it takes the low road over the scales of the
flank. The back runs on the DIAGONAL, straight up the screen, so a Hop never flies across it sideways
and the camera never pans under one (section 11). Both meet at the withers as rubber, ride the beating
wing up to the neck, climb the breath, time the jaws and hole out in the dragon's eye.

| field | value |
|---|---|
| place | HARD, the prototype set's course 11 (not yet on the pathway) |
| world | a dragon asleep in the dark: the tail's last leg, the hip, three vertebrae up the screen beside the flank's scales, the withers and the right wing, the neck, the head (snout, jaws, crown and horns) |
| balls | RUBBER from the start; a STEEL pad at the hip heads the low road; a RUBBER pad on the withers ends it |
| finishes | ONE: the dragon's eye, a cup on the crown |
| families | `life magnet seesaw spike wind` (five; the prototype's `pickups` went with the left wing) |
| new to the pathway | a WAVE of pop-up spikes that travels head-ward along a diagonal back the ball RUNS; a fork that is a strict ball gate both ways (rubber dies on the scales, steel cannot cross a gap) |
| target time | `target 90`, `limit 99`. The route demo (rubber, the high road) is COMPLETE in **36.0 s** with no fall; the SCALE run (steel, the low road) in **40.5 s**, no fall |
| palette | `0 dim` (the prototype's: green and brown scales over a dark red belly), floating |
| clocks | 3: the tail, the withers, the crown (section 2) |
| song | `music dragonspine` (section 16) |
| the one new idea | **run the wave**: the back's spines rise and sink head-ward, so a ball that sets off from the waist at the right moment runs the length of the back with one Hop a gap and never stops |
| picture | 768 x 736 px (`width 96`, `origin 272`), 1,954 occluder records, 148 masks, 542 blocks; one part |

![the course as built: the engine's own picture, the route demo in red](spine/map.png)

![the SCALE run (steel's low road) drawn as the route](spine/map-scale.png)

![the refined plan: the route red, SCALE cyan](spine/plan.png)

![the refined model in the game's projection](spine/iso.png)

![the prototype's sheet (the pen-in)](protos/spine.png)

## 1. The course, section by section

```
              THE CROWN (cup: the dragon's eye)  horns
              THE JAWS: two rows of teeth (flag 2 before them)
              THE SNOUT: the nostrils blow the BREATH down the neck
              THE NECK: three ramps, two landings, an alcove beside landing B (shelter)
              THE SHOULDER (flag 1)        right wing: a timed see-saw (the LIFT), life on its tip
              THE WITHERS (clock; rubber pad at the top of steel's ramp)
                ^ the last gap                ^ steel's ramp up, -x along the flank's near run
              vertebra 3                                  |
                   vertebra 2      (the back: up the      | THE FLANK: the scales (fixed spikes),
                        vertebra 1  screen, -x and -y)    | two claws (magnets); a corner wall
                             THE HIP (steel pad)  ------> down to the flank, -y up its first run
                                 the waist (flag 0)
                                   THE TAIL'S LAST LEG (start, clock): its spine row runs -x
```

| | section | what it does | why |
|---|---|---|---|
| T | **the tail** (its last leg) | 5 x 3 at z 5, the start at its tip (43, 45); a row of spines up its middle (y 44, x 40 - 43) on a SLOW wave running -x with the ball (period 256, up 96, a tile every 32 steps); a tail plate (a wall) shuts the near lane at (41 - 42, 45); the waist, 3 wide, with flag 0 at (38, 44) | the wave shown before it is asked for: watch it pass from the start, then cross the spine row once behind it |
| H | **the hip** | 4 x 6 at z 5; the STEEL pad at (37, 41) | the fork, and the back's RUN-UP: the waist's corner (38, 44) and the back are one diagonal |
| V | **the back** (rubber) | three vertebrae, each a 3 x 3 square centred on the diagonal x - y = -6 ((33, 39), (29, 35), (25, 31)); between each, the void of a diagonal cell; on each, its anti-diagonal is a spine ridge across the way; each vertebra half a unit above the last (z 5, 5.5, 6), the withers level with the third; the back's wave: period 128, up 44, a diagonal cell every 14 steps | rubber's road: run it from the waist, Hop each gap, cross each ridge while it is down. Steel cannot cross a gap UP (section 3) |
| F | **the flank** (steel) | an L, two wide, at z 3: down a ramp from the hip, -y up x 36 - 37 to a corner wall at y 26, then -x along y 27 - 28; FIXED spikes (the scales) on all of it but bare stripes at x 30 and 34; a ramp up to the withers | steel's road: rubber dies on the scales anywhere; steel rides them |
| K | **the claws** | a magnet off the flank's near edge at each bare stripe (x 30, 34), pulling +y | steel that stops beside one is dragged off; steel held on its way is not |
| W | **the withers** | 4 x 5 at z 6, a bone ridge along its far side (x 18) that stops a ball the last Hop lands deep; the RUBBER pad at the top of steel's ramp (22, 27); the withers clock (19, 26) | where the two roads meet |
| R | **the right wing** (the LIFT) | a TIMED see-saw (period 128, 4 long) whose root lifts the ball two units to the shoulder; a leading bone (a wall) along its far edge; a life on its tip perch | the way up: board the root while it is down, roll to the bone, hold toward the shoulder, ride |
| N | **the neck** | three ramps and two landings up into the BREATH: two gusting blowers in the nostrils blow down the neck (strength 9, blowing 64 steps in 128); landing A out of the breath, an alcove beside landing B | climb in the lulls, shelter in the alcove |
| J | **the jaws** | two rows of teeth (pop-up spikes) across the mouth in unison (period 128, up 80); flag 2 before them; a fang either side | time the bite |
| E | **the crown** | the horns; the cup (the dragon's eye) at (23, 5), off to the side; the head clock | the finish: turn to it |

### The two roads at the hip

| | the high road (the route demo) | the low road (`branch SCALE`) |
|---|---|---|
| ball | rubber | steel (the pad at the hip), rubber again on the withers |
| what it asks | leave the waist as the first ridge sinks, hold the diagonal, one Hop at each of three gaps | hold the way round the L: the claws drag a stopped steel ball off; rubber dies at the first scale |
| strict | steel crosses no gap (section 3) | rubber crosses no scale (section 3) |

## 2. Flags, clocks and the camera

- **Flags** (3): flag 0 on the waist (38, 44), before the back - a failed run along the back costs
  only the back; flag 1 on the shoulder (21, 21), before the neck; flag 2 on the snout (21, 9), before
  the jaws. The route demo touches all three, the SCALE run two.
- **Clocks** (3, G9 and G10): the tail's on a tile of its own beside the leg (41, 42), seen from the
  start; the withers' (19, 26), where the two roads meet; the head's on the crown (17, 5), beside the
  cup. No two share a window; no run touches one (G11); the longest stretch with no clock in view is
  12.1 s on the CGA (G12).
- **The camera** (G3, section 11): the back runs on the diagonal, so its Hops fly straight up the
  screen and pan no column; the neck and the jaws run -y and the camera steps right as the ball climbs
  them, and `origin 272` is the lattice on which none of the runs' Hops there meets a step. Both runs,
  both cards: 7 and 10 flights, **0 panned**. The camera's dither map on both runs: 0 reversals on any
  tap (8, 15, 25 frames), both cards.

## 3. What was MEASURED on the model

`spine/measure.py`, its whole output in `spine/measure.txt`. A step is 1/54.6 s; "of 64 phases" is
every second phase of a 128-step timer (the lesson's 256: every fourth), the ball set down at rest on
each; "the longest window" is the grace, the longest run of consecutive phases that work.

| element | MEASURED |
|---|---|
| **the lesson** (the tail) | its spine row from rest, -x: 36 of 64 phases to the next tile, 30 of 64 down the whole row (2.1 s of grace); either lane beside it, every phase. The near lane runs into the tail plate (0 of 64), so the row is crossed once: from (43, 45), -y across it, 38 of 64 (2.8 s) |
| **each ridge on the back** | rubber at rest on a vertebra's near corner, U held to its far corner: 36 of 64 phases on each of the three (1.3 s of grace) |
| **the gaps** | from REST on a vertebra's far corner no Hop crosses, tapped on any of 60 steps or held: rubber needs a run. **Steel crosses none**: from rest, tapped, held, or running from the near corner, all three |
| **the RUN** (the high road) | rubber from rest on the waist's corner (38, 44), U held, one Hop a gap: **41 of 64 phases** reach the withers and stay there (1.5 s of grace) with the Hop pressed 0.7 of the way across the last cell before each gap; 40, 38 and 29 of 64 at 0.6, 0.8 and 0.9. At a phase that runs, the Hop lands every gap pressed anywhere from 0.55 to 0.9 of the way across |
| **the scales** (the low road) | steel, its way held round the L: on the withers 7.9 s from the pad, 6.9 s from the flank's foot. **Rubber dies on the scales** in 0.6 s, and no Hop (tapped or held, at any of 60 steps) gets it across |
| **steel on the back** | U held from the hip, vertebra 1 or the next landing: it FALLS (the first gap) |
| **the claws** | steel at rest on the near row beside a claw is dragged off; on the far row it stays; held -x past either claw on either row it crosses |
| **the wing** | from rest on the withers, board the root, roll to the bone, hold toward the shoulder: every phase, on the shoulder in 4.1 s |
| **the breath** | ramp 1 every phase; ramp 2 40 of 64 (1.2 s); ramp 3 46 of 64 (1.7 s); flag 1 to the snout without a stop 54 of 64 (2.0 s); out of the alcove to the snout 41 of 64 (1.5 s). The alcove and landing A hold a ball through every gust (16 of 16); landing B holds none |
| **the jaws** | from rest on flag 2, the pair -y: 17 of 64 phases (618 ms); U toward the cup 7 of 64 (254 ms) |
| **the start** | of the eight arrows held from rest on the start, only -x (along the leg) does not fall: the lesson starts at once |
| **held arrows** | every arrow held from rest on every tile, rubber and steel (351 tile-balls, 12 s each): none leaves the ball stuck; on most tiles of the head and the back every arrow held blind ends in a death (the dragon floats) - a HARD course |
| **no softlock at rest** (hedge's check) | from every tile-ball, moves of one arrow or pair (or with a Hop) held 0.5 - 5.5 s from three phases and let go: the goal with no death from 271 of 351, the goal or a respawn from **all 351** |
| **the runs** | the route: the goal in 36.0 s, 0 deaths, 6 Hops, 3 of 3 flags. SCALE: the goal in 40.5 s, 0 deaths, 5 Hops, 2 of 3 flags |

## 4. Balls, surfaces, lifts

- **Rubber and steel** (G13), each the only ball its road lets through: the high road is rubber's
  because the gaps step UP and no steel Hop crosses one; the low road is steel's because the scales
  shatter rubber anywhere (section 3). A ball is turned by a pad: steel on the hip (37, 41), rubber
  again at the top of steel's ramp onto the withers (22, 27). The rest of the course
  is rubber's: the wing lifts any ball, but the jaws and the breath were measured for rubber.
- **Surfaces**: none. The dragon is plain floor, floating.
- **Lifts**: the right wing, a timed see-saw, the only way from the withers (z 6) to the shoulder (z 8).

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the tail's spines | a row rising and sinking slowly down the middle of the leg the ball starts on, a plate shutting the near lane | watch it pass, then go -y across the row behind it (38 of 64 phases from rest, 2.8 s of grace) |
| the back's spines | three vertebrae up the screen, a ridge across each, the wave running head-ward | from the waist, hold U and Hop each gap: 41 of 64 phases run the whole back (1.5 s of grace), the Hop pressed anywhere from 0.55 to 0.9 of the way across the cell before the gap; each ridge alone, from rest before it, 36 of 64 (1.3 s) |
| the gaps | the void of a diagonal cell between vertebrae, the next half a unit higher | rubber: a RUNNING Hop only (from rest none, tapped or held). Steel: none |
| the scales and claws | fixed spikes the length of the flank's L; two bare stripes, a magnet off the edge beside each | steel: hold the way round the corner wall (6.9 - 7.9 s to the withers); stop beside a claw and it drags the ball off |
| the wing | the plate beating, the bone along its far edge, the shoulder two units up | board the root while it is down, roll to the bone, hold toward the shoulder (every phase; 4.1 s) |
| the breath | the nostrils blowing down the neck; landing A out of it, an alcove beside landing B | climb in the lulls (40 - 46 of 64 phases a ramp, 1.2 - 1.7 s); wait on landing A or in the alcove (16 of 16) |
| the jaws | two rows of teeth snapping together, a flag before them | go -y as they open (17 of 64 phases, 618 ms); the diagonal toward the cup is harder (7 of 64) |

## 6. The place on the curve (CD2)

HARD, course 11 of the prototype set. Every element is a timing gate or a strict ball gate, and the
course is the first to put a timer on the ground in MOTION: a wave the player can ride rather than a
row that is up or down.

- **The one new demand**: read a travelling wave and move with it.
- **Help given**: the wave is shown first, slow, at the start, from a safe lane; the back is a
  straight run up the screen from the flag on the waist, so a failed run costs only the back; the
  flags are before the back, the neck and the jaws; the breath has a landing out of it and an alcove;
  the steel road needs no timing at all, only holding the way.
- **Help a later course can remove** (G21): the run-up (a back that starts from a standing ball);
  the alcove; the steel road (the scales with no bare stripes); a wave faster than the ball.

## 7. The pathway

Nothing is wired. A pathway step adds a `pad` and one `route` keyed (SPINE, 0), as for any one-exit
course. The SCALE branch is the same exit.

## 8. Patterns for the props it uses first (the guide's section 4)

| prop | what it is for | how it is introduced | easy and hard forms | what to avoid |
|---|---|---|---|---|
| **a WAVE of pop-up spikes** (`prop popspikes`, each cell's `seed` stepped by its distance along the body) | a timing gate that MOVES: the ball can wait for it or ride it | slow (a tile every 32 steps) on the start's own leg, with a safe lane either side | easy: slow, bare tiles beside it. Hard: on a diagonal back at a run (a diagonal cell every 14 steps) with gaps to Hop between | a wave HALF the ball's pace (the prototype's 20 steps a tile): the ball catches the band ahead of it and no phase gets through unstopped (section 11); a sunk spike is a pit half a unit deep, where a slow rubber ball can stick and die as it rises |
| **a gap that steps UP** (the void of a cell, the far side +0.5) | a strict gate for steel: steel's Hop does not cross it | on the back, three in a row | easy: an axis gap, a tile. Hard: a diagonal one, a running Hop only | a LEVEL gap (steel crossed 2 of 90 presses) or one DOWN (6 - 90 of 90); a gap down onto a RAMP (steel crossed onto the slope) |
| **fixed spikes as a ball gate** (`spikes`) | a road only steel can take | the length of the flank, beside the back the rubber ball is on | easy: bare stripes to rest on. Hard: none | a claw magnet strong enough to drag held steel off (10 did: 6 does not) |
| **the timed see-saw as a lift** | two units up in one ride | the wing's root beside the withers | easy: a wall along the far edge to hold the ball against. Hard: no wall | a guard rail on a see-saw's cells (not kept: a WALL beside the plate works); a rail post where the lifted ball must pass |
| **gusting blowers down a climb** (`gust on off`) | a headwind with lulls | the neck: landing A out of the wind, an alcove beside landing B | easy: a landing out of the wind, an alcove, half the period a lull. Hard: no shelter | a gust that no lull can climb (strength 14, gust 80 48: section 11) |

## 9. The art and music wishlist

### The song

Written (section 16): `music dragonspine`, 1,208 bytes, a bar of 128 sub-ticks = one period of the
back's wave.

### The art (for the art agent)

- **Theme**: a dragon asleep in the dark, floating. Green and brown scales over a dark red belly
  (`palette 0 dim`); bone (the plates, the ridges, the corner wall, the fangs) and horn.
- **What the course NEEDS read off the picture** (in this order): the back's three vertebrae as one
  diagonal spine running up the screen, each step up visible; the ridge across each vertebra (the
  spines, pop-up spikes the game draws); the void between vertebrae as a GAP, not a shadow; the flank's
  scales as deadly to rubber (spikes, but a dragon's); the claws as hooks off the flank's edge; the
  corner wall and the withers' ridge as bone; the nostrils as the source of the breath.
- **Clocks (3)**: the tail's on its own tile beside the leg, the withers', the crown's beside the eye.
  A scale-plate or a dragon's-eye clock face; what is behind each head is read off `spine/map.png`.
- **The silhouette** is the open risk (section 12): a body, one wing and a head; the horns are 2 units.
  The head is where art helps most: the eye (the cup), the brow over it, the teeth.
- **Decals**: scales on the flank and the hip; a membrane on the wing's plate; the eye's ring round
  the cup.
- **Limits (MEASURED before the art; section 10 has the figures with it)**: the binding form (the 8-byte identity form WITH the
  song, SPEC.md 142.30.4.1) is **56,376 of 65,024**: **6,148 bytes for art above the 2,500 the owner
  keeps**, at 8 bytes an occluder record in that form (about 768 records), plus whatever the blocks
  and masks a decal adds. Masks 148 of 256 (108 to spare). LZ4 12,911 against the class's budget of
  18,825 (5,914 to spare). **Do not move the origin** (272: section 11) and do not widen the picture
  (768 px); re-run the strict compile, `--guide` with BOTH logs and the visibility audit on both after
  any art (section 15): a Hop that comes to pan or a stretch of the ball hidden over 0.5 s is the art's
  to fix.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass, second round: `wake0` - `wake2`;
spine/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **50,984** bytes in RAM (RECB 4, the song in); the
**8-byte form 57,278 + the song's 1,208 stored = 58,486, 6,538 under 65,024** (the binding figure; 58,086 with
the stock crystal); 656 blocks, **159** masks, 1,981 records; LZ4 **14,939** with the song (3,886 under 18,825);
`--strict` rc 0, no warning; the route demo 1,981 steps (36.27 s), COMPLETE; the SCALE run 2,227 steps (40.5 s),
goal; `--guide` over both: G1 36.0 / 40.5 s, G3 7 / 10 flights 0 panned, G9, G10, G11 no clock touched, G12 12.1
/ 11.6 s CGA and 11.8 / 11.8 s Hercules. Visibility: 0 of 4 marks below, 0 hidden stretches over 0.5 s on the
route, the route demo and the SCALE run. The table below is the stock-clock record.

| check | result |
|---|---|
| the compile (`bbcourse.py --strict -o DIR spine.bbc`, about 2 min) | rc 0, **no warning**, nothing `accept`ed; NO TRAP on (no refusal) |
| the part | **ONE part**: 50,616 bytes in RAM (RECB 4) - map 17,664, 650 blocks (542 before the art), 1,954 occluder records, **148 masks** of 256 (the art is paint: 0), grid 6,818, props 4,884 |
| **the ONE-part rule's binding form** (SPEC.md 142.30.4.1) | the 8-byte identity form **56,878** without the song (`one_part_len(model, 8)`), **58,104 with it** (the song's 1,208 bytes and its entry): **6,920 under 65,024, 4,420 over the 2,500 line** (the refine's 56,376 before the art; with the eye clocks, MEASURED in-process, 58,504) |
| the course budget (reported, never refused) | LZ4 **14,467** against the 90 s class's 18,825 (4,358 to spare; 12,911 before the art; about 14,938 with the eye clocks) |
| the occluder pass | at most 9 records in a block, 42,170 clocks (bound 50,050), 67 in a block row (128) |
| `finish_reach_rule`, `finish_clock_rule` | pass: the one finish cell reachable past 3 clock posts; the cup's clock is the head's (2) |
| G9, G10 | the start sees clock 0; 3 clocks, no two in one window |
| visibility | the route audit: 0 hidden stretches over 0.5 s (the ball over half hidden on 55 of 3,600 steps, wholly on 14). **On the RECORDED runs** (`visibility(c, demo=log)`, the route demo and the SCALE log): **0 hidden stretches over 0.5 s** on each; the 4 marks (2 pads, the cup, its pin) 100% seen. Re-taken with the art (`art.py --check --log` both logs): the same, 0 of 4 marks below |
| `--guide`, the route demo and the SCALE run (`--log BZDSPINE.BIN --log BZDSPINE-SCALE.BIN`), both cards | G1 36.0 s and 40.5 s; **G3 7 flights and 10, 0 panned**; G11 no clock touched; G12 12.1 s at most with no clock in view (re-taken with the art: the same; with the eye clocks installed in-process: the same) |
| the camera's dither map (`measure.py --dither`, these two runs only; the whole-list `--camcheck` is the lead's) | **0 reversals** on every tap (8, 15, 25), both runs, both cards (re-taken with the art) |
| the route demo | 1,981 steps (36.3 s to its last step, the goal at 36.0 s), rubber, COMPLETE, 0 falls, 0 returns, 6 Hops, 3 boosts, 3 of 3 flags, 1,090 bytes (the same with the art) |
| the SCALE run (`measure.py --scale DIR`) | 2,227 steps (40.5 s), the goal, 0 deaths, 5 Hops, 2 of 3 flags (the same with the art) |
| no softlock (hedge's check, `measure.py --only soft`) | the goal or a respawn from every one of 351 tile-balls |
| `--selfcheck --jobs 2` on this course alone, in four `--only` batches: every section but `path`, `pool`, `clockocc` and `clockdig` (they raise on a one-course list) and `camcheck` (the whole list's, the lead's) | **971 items green, 18 red; every red the list's, none the course's** (all four batches re-run on the file as it stands, the cup at (23, 5)). **A** (`seeds crosscommit grammar w9 wind airsafe palette tables courses split splitphys gaps physics props riser routes millroute`): 411 green, 4 red - `crosscommit`'s old-tree build (503031d4's tool finds no Makefile in its temporary tree) and the tube riser item with its two controls (no tube on a SPINE-only list: 0 of 0 steps). **B** (`play launch clockvis gap3 w4 flags y0moon hud demos4 hopplan inc compact dither budget twoseg title clockrule`): 99 green, 8 red - an AUTHOR course, a lift's slab, a course needing a branch for the flag pass's red arm, a demo that is the arrows' keys exactly, the two-part pathway control, TRIAL's and MOON's 8R controls. **C** (`av guard kit cache magnet water boost spike arch hump gate tilt tiltbase tlocc turn lift2 width`): 323 green, 2 red - the pathway's ROLL pad, TLFT not in the build. **D** (`sheets blocks pipeunder pipeover rampplane nohide unocclude camstop reachpath reachpump teleport art`): 138 green, 4 red - the sheeted-pathway control, MILL's two camera stops, and `reachpath`'s red arm (the tightened reach must be left by SOME demo; HOP's is the one that leaves it, and SPINE's stays inside, as a course's should). **The first B, with the cup on the crown's edge at (24, 5), raised `KeyError (25, 5)` in `w4`** (section 11): that was the course's, and moving the cup fixed it . **With the art** (it moved no geometry, clock or way, so the four batches were not re-run): `--only art,budget,compact,clockvis,clockrule,courses,blocks,nohide`, 86 green, 3 red, all three the one-course list's (the retired re-stamp, TRIAL's and MOON's 8R controls) |

**Not run here, named for the pass that wires the course in** (they are emulator or soak rows):
`bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`, `bonanzaperf`,
`bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

Each change was found by a check; the number is the one that found it.

**The size (the one-part rule).** The prototype as it was emitted would have been **TWO PARTS**: the
compile's picture part 59,984 and world part 15,600, the 8-byte identity form (SPEC.md 142.30.4.1)
**89,210** before the song, against 65,024 less the 2,500 the art is owed. Records by place (each
occluder record attributed to the cell in front of it, `build/` scratch): the tail 598, the neck 527,
the wings 385, the flank 342, the back 330, the head 261. What came off, in order, each measured with a
compile of its own (`B.one_part_len(model, 8)`, the song not yet added):

| step | the 8-byte form | what |
|---|---|---|
| the prototype | 89,210 | 3,845 records, 960 x 832 px |
| the curl, the spade and leg D; two vertebrae (six to four: everything head-ward moved 7 tiles); the left wing and the right wing's membranes; the horns 5 units to 2 | **65,271** | 2,539 records, 832 x 760 px (`width 104`) |
| (tried) the tail RAILED all round, and regat's `noocclude` on the void no fall then reaches | 69,455 | **worse by 4,184**: the rails' own blocks and masks (626 to 742 blocks, 162 to 244 masks) cost more than the 5 rects of void they let `noocclude` cut. Struck |
| the tail down to its last leg, 3 x 5, the lesson and one tail plate on it | **58,667** | 2,094 records, 832 x 712 px |
| the back turned onto the DIAGONAL (below): three vertebrae of 3 x 3, the flank an L, the head moved in | **55,150** | 1,954 records, 768 x 736 px (`width 96`) |

The run also came down: the prototype's route demo was 3,952 steps (72 s).

**The back is on the DIAGONAL (GUIDE G3).** Laid along x, as the prototype had it, the back failed G3
on both cards at every origin tried: a rubber Hop flies about three tiles, and three tiles along an axis
is 48 px across the screen, so the camera's lattice (a dead band of 2W px, a column every 2 frames, a
step of 8 columns) panned under every Hop over a gap. The camera cannot be asked to hold still; the
course can be asked not to make it move. A ball held on U alone moves -x and -y at once, keeping x - y,
and so its screen x: **a flight up the diagonal pans no column**. So the back is three 3 x 3 vertebrae
centred on the diagonal x - y = -6, their spine ridges each vertebra's anti-diagonal (a wall across the
way), the gaps the void of a diagonal cell between them, and the hip, the waist and the back all on
that one diagonal. Four vertebrae became three (the diagonal costs map rows as well as columns).
- **The back is a RUN, not a series of standing jumps.** A diagonal gap is wider than an axis one
  (two units of x + y from edge to edge), and from rest on a vertebra no Hop, tapped or held, reaches
  the next (section 3). From the waist, the hip is a four-tile run-up on the same diagonal, and a ball
  held on U from there with one Hop a gap crosses the whole back: section 3's run.
- **Every gap steps UP half a unit** (z 5, 5.5, 6), the withers level with the third. Steel crosses
  none (no steel Hop, tapped, held or from a run, section 3). The withers were half a unit above the
  last vertebra at first, and the last Hop died on their face.
- **The withers have a ridge** (a wall along x 18): the run's last Hop lands two tiles deep and the
  ball rolled off the far side.

**The rest of G3: the lattice, the jaws and steel's ramp.** With the back on the diagonal, three
kinds of flight still panned, each a Hop the AUTOPILOT took where the arrows alone failed a leg: on ramp
3 under a gust, over the teeth when the route met them shut, and steel's on the ramp up to the
withers. The neck and the jaws run -y, so they cross the screen and the camera steps right as the ball
climbs: whether a Hop there pans is a matter of where the lattice's steps fall. What was done:
- **SCALE's way point on that ramp** went: steel the autopilot slowed there could not climb it and
  Hopped. It still makes short Hops on the flank (8 - 15 frames), none on a lattice step.
- **`origin 272`**: of the five lattices the picture allows (272 - 336, a multiple of 16), the only one
  on which no Hop of either run pans, on either card. On 304 (the kit's own) the neck's Hop panned 13
  columns on the CGA; on 288 the neck's and the jaws' 8; on 320 the jaws' 16 on the Hercules.
- **The teeth's seed 0 -> 64**, chosen with it (the seed moves when the runs meet the teeth): on 0 the
  jaws' Hop panned 16 columns on the Hercules on 304 and 320. Not every seed was tried on every lattice;
  64 on 272 is the pair that passes.
Both runs still Hop off landing B's alcove and over the teeth; on this lattice neither pans. **A change
upstream of the neck moves the runs' timing and can put a Hop back on a step**: re-run `--guide` with
both logs after any change (section 15), and if it fails, sweep the origin and the teeth's seed again.

**The flank** is an L round the back: -y up x 36 - 37, then -x along y 27 - 28 (steel never leaves the
ground, so its road may lie along the axes). **A corner wall** at y 26: steel run up the first leg is
too heavy to turn on one tile and went off the end. The claws' magnets came down from strength 10 to 6:
at 10 a steel ball HELD on its way was dragged off; at 6 held steel crosses and steel at rest on the
near row is still dragged off.

**The wing.** A guard rail on the see-saw's cells is not kept (the plate's lane); the leading BONE is a
wall beside the plate, and the ball is lifted against it (every phase, 4.1 s). The shoulder's guard
was shortened: its end post stopped the lifted ball.

**The breath.**
- From strength 14 (gust 80 48) no lull took a ball up ramp 2 or 3 at all. At 10 (64 64) it was
  playable, but NO TRAP from the start stopped at landing A. At **9** it passes.
- **Landing A is out of the breath** (the lanes end at y 16) and its alcove is gone: from that alcove
  the autopilot had no way out (the -y pair pushed it into the neck plate; the -x pair carried it off
  the far side of the 2-wide landing). Now a ball waits on landing A and climbs ramp 2 in a lull.
- **A neck ridge** (a wall) faces landing B's alcove, for the same reason: a ball leaving the alcove
  rolled off the landing's far side.

**The tail** runs along x (it ran along y), so its spine row ripples -x with the ball. The waist is three wide (it was one tile): the autopilot's respawn at flag 0 rolled off
it, 54 falls in a row. The tail clock has a tile of its own beside the leg (G9: the start must see a
clock); the hip clock went (G10: it shared a window with the tail clock).

**The route** runs the back from the waist in one leg (a way point on the hip or a vertebra stopped the
autopilot there, and from rest it fell in the first gap), shelters in landing B's alcove and goes out to the lane before climbing ramp 3; the
prototype's way straight up the neck found no plan.

**The cup** is one tile in from the crown's edge, at (23, 5) (it was (24, 5), on the edge). The
strict compile, the guide and the audits all passed with it on the edge, but the selfcheck's `w4`
section reads the cup's four neighbours for its capture report and raised `KeyError (25, 5)` on a cup
with no tile beside it. The eye is still off to one side under the horns.

## 12. The pen-in's risks, each one's outcome

| risk (the prototype README) | outcome |
|---|---|
| "reads as a serpent first and a dragon second: the head is the weakest shape" | OPEN, and worse for bytes: the horns are 2 units now (5 in the pen-in) and the left wing is gone, so the silhouette is a body, one wing and a head. The art's job (section 9) |
| the still picture does not draw a pop-up spike that is up; the sheet freezes one frame of the wave | the game draws them; the sheet marks one frame (`sketch.py`'s `picture`, SNAP 40). Nothing to do |
| the picture 960 x 832, over the guide's 900 x 700 | **768 x 736** now: 36 lines over in height |
| a wave the ball can surf (the idea itself) | MEASURED: at the prototype's pace no phase surfed. On the diagonal back the RUN is the idea: 41 of 64 phases cross the whole back in one run (section 3) |
| a strict gate both ways at the fork | MEASURED: steel crosses no gap (every gap now steps up); rubber crosses no scale, held or Hopped (section 3) |
| a weight see-saw stays tipped until a respawn (the left wing) | gone with the left wing |
| a lift rises 8 units at most, two a course | the wing lifts 3, the course's one lift |

## 13. For the owner's playtest

1. **The run along the back.** Wait on the waist, leave as the first ridge sinks, hold U (up the
   screen) and Hop as the ball crosses each vertebra's last cell. The model says 41 of 64 phases run
   it, the Hop anywhere from 0.55 to 0.9 of the way across (section 3): is that readable from the
   wave, and is the half-unit step up each gap visible? Does the run feel like riding the wave?
2. **Steel at the fork.** The pad is on the hip beside the waist. Is the low road found, and is the
   corner wall at the top of the flank's first run read as a wall rather than as an accident?
3. **The claws.** Steel held round the L crosses; steel that stops beside a claw goes off. Is a claw
   readable as a hazard before it takes a ball?
4. **The withers' landing.** The run's last Hop lands two tiles deep and the ridge (x 18) stops it:
   does the ball come to rest, or rattle?
5. **The wing, the breath and the jaws** are the prototype's, measured again (section 3); the jaws'
   window (17 of 64 phases) is the course's tightest.
6. **The tail's lesson**: is the slow ripple down the spine row read as the same thing as the back's
   wave?

## 14. Proposed to the owner (the course plays without them)

- **A third card's lattice.** `origin 272` is chosen for the CGA and the Hercules; the VGA engine
  window was not checked for G3 (the guide's G3 is the two cards').
- **The neck's climb.** The autopilot Hops off landing B's alcove into ramp 3 (it climbs in a lull
  only that way). A player waits in the alcove; a later course could give ramp 3 a lull long enough
  for the arrows alone (a gust of 32 in 128 was tried on the model, and the autopilot still Hopped).
- **A fourth vertebra** if the art leaves room: the diagonal back was cut from four to three for bytes.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/spine/sketch.py --bbc --force   # apps/bonanza/courses/spine.bbc (a quick reach compile inside, for noocclude: about 10 s)
python3 docs/plans/bonanza-courses/spine/sketch.py --sheet         # build/bzproto/spine-refined/sheet.png
python3 docs/plans/bonanza-courses/spine/sketch.py --pics          # spine/plan.png and spine/iso.png (penkit's plan and projection)
python3 tools/bbcourse.py --strict --jobs 2 -o DIR apps/bonanza/courses/spine.bbc   # about 2 min here; DIR/BZDSPINE.BIN is the route demo
python3 docs/plans/bonanza-courses/spine/measure.py --scale DIR    # DIR/BZDSPINE-SCALE.BIN: the SCALE run (steel's low road)
python3 tools/bbcourse.py --guide apps/bonanza/courses/spine.bbc --log DIR/BZDSPINE.BIN --log DIR/BZDSPINE-SCALE.BIN   # G1, G3, G9 - G12
python3 docs/plans/bonanza-courses/spine/measure.py --dither DIR/BZDSPINE.BIN DIR/BZDSPINE-SCALE.BIN   # the camera's dither map on these runs, both cards
python3 tools/bbmap.py apps/bonanza/courses/spine.bbc -o docs/plans/bonanza-courses/spine/map.png --log DIR/BZDSPINE.BIN
python3 tools/bbmap.py apps/bonanza/courses/spine.bbc -o docs/plans/bonanza-courses/spine/map-scale.png --log DIR/BZDSPINE-SCALE.BIN
python3 docs/plans/bonanza-courses/spine/measure.py > docs/plans/bonanza-courses/spine/measure.txt   # section 3
python3 tools/bbcourse.py --selfcheck --jobs 2 --only <sections> apps/bonanza/courses/spine.bbc      # section 10's batches
python3 docs/plans/bonanza-courses/spine/art.py                   # the art's .bba files and `art` lines (sketch.py takes them; then --bbc --force)
BB_CACHE=0 python3 docs/plans/bonanza-courses/spine/art.py --check --png docs/plans/bonanza-courses/spine --log DIR/BZDSPINE.BIN --log DIR/BZDSPINE-SCALE.BIN   # sizes, G-checks and visibility on both runs, the pictures
BB_CACHE=0 python3 docs/plans/bonanza-courses/spine/art.py --price DIR2                  # what each piece costs
BB_CACHE=0 JOBS=2 CLOCKKIT_CACHE=DIR3 python3 docs/plans/bonanza-courses/spine/clocks/sheet.py   # the clock study (--preview: frames.png)
```

The binding size (section 10) is `bbcourse.one_part_len(model, 8)` on the compiled course, with the
song's bytes (`bbmusic.build_song` of `dragonspine.bmu`) put in the model as section S. Every number is
the tool's model: the route demo is the tool's own autopilot on the course's `way` points, the SCALE
run its search over `branch SCALE`. Nothing ships the SCALE log; `--guide` reads it.

## 16. The song

The song stage's, written before this refine: [spine/SONG.md](spine/SONG.md) (`music dragonspine`,
B aeolian, a bar of 128 sub-ticks = one wave of the back; 1,208 bytes packed). The refine kept the
back's period (128) and the lesson's (256), so its one timing claim still holds. The prototype's tail
curl and left wing it names are gone (section 11): its intro and the "wingbeat" section are now the
tail's last leg and the right wing.

## 17. The art

The art stage's: [spine/ART.md](spine/ART.md) and [spine/CLOCKS.md](spine/CLOCKS.md), drawn by
`spine/art.py` and `spine/clocks/frames.py`. Four pieces of PAINT make the body read as a dragon: the cup is
the dragon's EYE (a red almond, black lids, a horn brow); scales run down the red sides of the tail, the hip,
the vertebrae and the withers (not on the tops, where marks read as spike slits); teeth hang from the snout's
edges and a fang is painted on each fang; the horns have growth rings. Together they cost 108 blocks, 1,728
bytes of the binding form, 1,557 LZ4 and no mask. The tail's spade was drawn and STRUCK: past the leg it
floats as an arrow pointing into the void. The clock is `wake`, the dragon's eye OPENING as the time goes (shut
at the tail, half at the withers, wide at the crown beside the eye in the floor). It costs +400 binding, +476
LZ4 and +11 masks, and hides the ball nowhere. It is named the moment the tool has its frames (CLOCKS.md,
"Tool support"); until then the course ships the crystal.
