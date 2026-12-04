# COURSE "Thunder Flume" (FLUME): design sheet

*Status: **REFINED** (2026-12-04). The refine was the second step of the guide's pipeline
([README.md](README.md) section 3). It started from the prototype (`protos/flume.py`, moved to
[flume/sketch.py](flume/sketch.py) by this step; [protos/README.md](protos/README.md) row 14) and the
song, which was written first from the prototype ([flume/SONG.md](flume/SONG.md)). It was re-laid
twice: first DOWN THE SCREEN for the camera (G3), then FOLDED back under its own trestles so that it
fits one part (section 11). `apps/bonanza/courses/flume.bbc` says `guide`. It is written by
`flume/sketch.py --bbc --force` and never by hand. `flume/measure.py` produces the numbers in
section 3. The course is in NO build yet (no `BZ_COURSES` entry); the pathway step places it.
Distances are in tiles and heights in units (8 px). A number marked MEASURED was run on the tool's
model (`bbcourse.Physics`, its autopilot and its camera). None was run on an emulator or by a
player. PREDICTED means arithmetic.*

*The ART step (2026-12-04, section 17): eight pieces of PAINT ([flume/ART.md](flume/ART.md), 0 masks) and a
clock, a LOG ON A SAWBUCK with the saw sinking through it ([flume/CLOCKS.md](flume/CLOCKS.md)), drawn, priced
and checked in-process. The course still ships the stock crystal until the lead adds `sawlog0`..`sawlog2` to
the tool; `flume/sketch.py` then names them by itself. With the art, MEASURED: ONE part 50,851 bytes with the
song, the binding form 54,722 (10,302 spare), 191 masks, LZ4 16,010 with the song; with the log clocks
installed in-process 54,930, 186 masks, LZ4 about 16,457. `--guide` and the visibility on the recorded run are
unchanged, and the route demo is still 34.49 s COMPLETE.*

**The idea.** SPEED. A log flume taken flat out: **braking is the mistake**. The ball starts at the
top of a timber tower and the whole course is one descent, 25 units down to 4:
- the first drop and a banked FLUME that slaloms down the screen in four legs;
- the RAPIDS, a deck crossed corner to corner past boulders, with boost pads;
- the BROKEN TRESTLE: the deck's corner is gone, and the far side is two tiles off on both axes and six
  units lower. Rubber clears it only at pace, flying straight down the screen;
- two SLUICES (timed drawbridges) back west under the rapids;
- the WHIRLPOOL, a bowl whose hole swallows the ball, and the WATERFALL: out of a mouth in the cliff
  below, straight down to the plunge basin;
- the LOG JAM, a row of pop-up logs that rise in a wave following the run, to the dock.

Rubber is the only ball, because speed is what rubber keeps: it is the ball that holds a banked turn
at full pace and carries off a lip.

| field | value |
|---|---|
| level | HARD |
| world | a timber flume over a dark canyon (`palette 0 dim ground 1`; the decks `float`, on a few piers) |
| balls | RUBBER only |
| finishes | ONE: the cup on the dock (exit 0) |
| families | `uses boost gate pickups spike tube`: 4 boosts, 2 timed drawbridges, a speed pickup, 9 popspikes, 1 launch teleport; 4 bumpers, a banked chute and a pit (no family) |
| target time | `target 90`, `limit 99`, medals 55 / 70 (the prototype's). MEASURED: the route demo takes **34.49 s (1,884 steps, COMPLETE, 0 falls, 1 Hop)** |
| clocks | 3: the tower, the terrace, the dock |
| song | `music thunderflume` (section 16) |
| picture | 832 x 680 px (width 104, origin 560), ONE part of 50,851 bytes in RAM with the song and the art; LZ4 16,010; 191 masks of 256; the binding size 54,722 of 65,024 (10,302 spare). The refine's figures were 49,251, 14,543 and 53,122 |
| the one new idea | a course where the brake is the enemy: the flume, the trestle and the sluices all ask for pace, and the speed pickup is there for the player who braked |

![the course as built: the engine's own picture and the route demo](flume/map.png)

![the plan](flume/plan.png)

![in the game's projection](flume/iso.png)

## 1. The course, section by section

The route runs DOWN the screen from the tower to the broken trestle, turns back WEST along the
sluices under the rapids to the whirlpool's terrace, drops straight down the screen at the
waterfall, and runs EAST along the cliff's foot through the log jam to the dock. Coordinates are
cells (x, y); every rect's far edge is exclusive.

1. **The top of the tower** (8..11, 8..10, 25 units; the start (9, 9)). A timber deck on two piers.
   The tower's clock stands on a tile of its own at (12, 8), off the run.
2. **The first drop** (12..15, 9..10): a ramp from 25 down to 21 in four tiles, straight into the flume.
3. **The flume** (2 wide, `chute 2 round 10`): four legs of 4 tiles, +x, +y, +x, +y, from (16, 10) at
   21 to (24, 18) at 17 - one unit a leg, half a unit a tile over each leg's straight cells. Its corners
   are round and banked; the banks are the only rails. A pier under each inner corner.
4. **The rapids** (22..28, 18..24, 17 units, 7 x 7): the flume comes in on its north edge. Crossed corner
   to corner, NW to SE. Four BOOST pads of strength 24 on the diagonal, (25, 20) and (26, 21) pushing +x,
   (27, 22) and (28, 23) pushing +y; four BUMPERS (boulders) at (23, 22), (25, 24), (27, 19), (28, 20).
   A guard rail on the west edge. A SPEED pickup (`for 3 respawn`) at (24, 22) for the player who braked.
   Flag 1 at (23, 19).
5. **The broken trestle**: the deck's SE corner is gone. Two tiles of nothing on each axis, then the far
   side (31..35, 27..31) six units lower, at 11, with a north arm (31..35, 25..26) and a west arm
   (26..30, 27..31) reaching back round the break (a ball off the rapids' east or south edge still
   lands). Guard rails on its +x and +y edges. The jump is flown straight DOWN the screen.
6. **The sluices**, back west along rows 28..29 at 11 units, under the rapids: the west arm is their
   approach, flag 2 at (24, 28); sluice 1 (20..22), a pier (18..19) with the gantry's two posts behind it,
   sluice 2 (15..17). Each is a timed drawbridge DOWN 80 of 128 steps (1.45 s of 2.33 s); sluice 2's
   window opens 60 steps after sluice 1's, the run's pace.
7. **The whirlpool's terrace** (5..14, 25..32, 12 units): a ramp (14, 25..32) steps UP one unit off the
   sluices, then three columns of SAND before the BOWL (`pit` at the corner (9, 30), radius 3, 8 px deep).
   The four cells round its hole are the pads of a LAUNCH teleport. A canyon wall behind (row 24), crags
   on the west (column 4) with a ledge for the terrace's clock at (4, 26), and the CLIFF along row 33.
8. **The waterfall**: the teleport puts the ball out of a MOUTH in the cliff's face at (13, 33), six
   units over the basin, at rest: it falls straight down. (13, 34) is straight down the screen from the
   bowl's hole (the same x - y), so the camera's jump is a vertical one.
9. **The plunge basin** (13..16, 34..36, 4 units): wet rock under the falls, rocks on its west (12) and
   at (16, 35..36); the lane out is the cliff's foot, row 34. Flag 3 at (16, 34).
10. **The log jam** (17..22, 34..36, 4 units): six flat tiles, and on every other column a row of three
    POP-UP LOGS (popspikes, up 48 of 128 steps), the three rows seeded 0, 96 and 64, so the logs rise in a
    wave that FOLLOWS the run, 32 steps a row.
11. **The dock** (23..25, 34..36), railed on its back, east and south; the CUP at (24, 35), the dock's
    clock at (25, 36).

## 2. Flags, clocks and the camera

- **Flags**: the start, then 1 (the rapids, (23, 19)), 2 (the sluices, (24, 28)), 3 (the jam, (16, 34)).
  The trestle jump is between flags 1 and 2: a fall there costs the rapids again, with the speed pickup.
- **Clocks** (G9, G10, G11, G12): the tower (12, 8) on its own tile; the terrace (4, 26) on a ledge in
  the crags; the dock (25, 36). The start sees the tower's (G9). No two share a CGA window (G10): the
  tower's and the terrace's are 416 px apart across, the terrace's and the dock's 328 down. The demo
  touches none (G11): the tower clock was at (11, 11) first, where the demo brushed it.
- **The camera (G3)**: every flight runs up or down the screen. The trestle jump is a diagonal +x+y
  flight; the waterfall is a fall at rest; the bowl is entered slowly (the step up and the sand), so the
  ball does not fly its rim; the jam is flat. Section 11 is how each of those was found.

## 3. What was MEASURED on the model

All on the physics model (`measure.py`, the engine's own rubber), MEASURED; no emulator.

- **The flume's corners** (`round 10`, all three alike): from 192 to 384, every speed comes round
  holding the next leg's pair (0.93 - 1.20 s), hands off (1.56 - 2.09 s) and with DOWN held
  (1.15 - 1.29 s). No speed leaves the chute.
- **The broken trestle** (gap 2 tiles on each axis, the far side 6 units lower, 17 -> 11; the far
  side's square from (31, 27), so a landing needs both coordinates past 31 and 27):

  | approach | clears at | lands | falls |
  |---|---|---|---|
  | 1.5 tiles back, DOWN held | 224 and up | (35.0 - 35.4, 31.0 - 31.4): 4 tiles past the gap's far edge, 0.6 - 1.0 short of the rails | 192 and below |
  | 2.5 tiles back, DOWN held | 192 and up | (35.0 - 35.4, 31.0 - 31.4) | 160, 128 |
  | hands off | only 384 from 1.5 back, at (32.7, 28.7): 1.7 tiles of margin | | everything else falls or stops short |
  | braking (UP) | never | | every speed 128 - 384 |
  | DOWN + a HOP 0.2 / 0.5 tiles before the corner | down to 96, the slowest tried | (35.0 - 35.4, 30.9 - 31.4) | none |
  | DOWN + a HOP 0.8 tiles before | down to 160 | | 128, 96 |
  | out of the flume's last taper moving +y, DOWN held all the way (the pads and boulders) | 14 of 15 (128 - 384 from x 23.5 / 24.0 / 24.5) | (34.5 - 35.5, 30.2 - 31.5) | 320 from x 23.5 |
  | the same, hands off | none | | 384 from x 24.0 falls; the rest stop on the rapids |

  The landing is deep, not marginal: a clearing ball comes down 3 - 4 tiles past the gap and the
  far side's rails stop it. The margin that matters is the SPEED: about 200 with DOWN held is the
  line, and the Hop moves it down to about 100.
- **The whirlpool and the waterfall's landing**: every entry ends at (13.5, 34.5) on the basin,
  straight under the mouth. Dropped on the rim: out of the mouth at 1.55 s, down at 5.38 s; in off
  the terrace at 200: 0.96 s / 4.80 s; in at 384: 1.55 s / 5.40 s; from the far side: 1.15 s /
  5.00 s. The fall from the mouth (z 79 units x 1/8 -> the basin's 4): three bounces, at rest about
  2.2 s after the mouth, never off the tile.
- **The sluices** (period 128 steps = 2.33 s, down 80 = 1.45 s, seeded 96 and 36): from (25, 28) at
  rest at phase N with the -x pair held: through to the terrace in 2.7 s at phases 0 - 24 and
  104 - 120 (7 of 16, 44%); FELL at 32 - 96. The planner waits on the west arm.
- **The log jam** (logs on column 18 up 0 - 47, column 20 up 32 - 79, column 22 up 64 - 111 of 128):
  from flag 3 with the +x pair at phase N, onto the dock in 1.9 s at phases 8 - 72 (9 of 16); FELL
  (thrown over a rising log) at 0 and 80 - 120.
- **The route demo**: 1,884 steps, 34.49 s, COMPLETE, 0 falls, 0 returns, 1 Hop (the trestle),
  0 boosts. `--guide --log`: 34.3 s on both cards, 4 flights, 0 panned.
- **Every arrow held from rest on every tile** (240 standing tiles, 12 s each): none is a tile no arrow
  leaves. Every held arrow ends in a fall from 29 tiles: the tower's top (8..11, 9..10), the terrace's
  lip (14, 25..32) and its step (15, 28..29), the sluices' bridges (20..22, 28..29) and the jam's first
  log column (18..19, 34..36). A held arrow alone does not steer the flume.
- **No soft lock at rest**: from all 240 tiles some move of one arrow or pair, held 0.5 - 9.5 s and let
  go, reaches the cup or a fall. From 201 the cup is reached with NO fall. The 39 that reach it only by a
  fall are the same places: the tower's top and the first drop, the terrace's lip, sluice bridge 1 and
  the jam's first log column. A fall there costs a flag, not the run.

## 4. Balls, surfaces, lifts

- **Rubber only**: every set piece asks for pace, and rubber is the ball that keeps it.
- **Surfaces**: sand on the terrace's three columns before the bowl (the sluices' pace taken off, so
  the ball rolls into the bowl rather than flying its rim). Nothing else: the landing's sand went in
  the second pass (it cost the demo seconds, and the far side's rails stop a ball instead).
- **No lift**: the prototype's station and lift went for the part's size (section 11). The ball starts
  at the top.
- **Boosts**: four of strength 24 on the rapids' diagonal, two +x, two +y, so the run comes off the
  flume's +y leg and out of the deck's SE corner at full pace.

## 5. Precision elements, and the answers to each

| element | what it asks | the answer the course gives |
|---|---|---|
| the flume's corners | the next leg's pair held through each round corner | none: the banks are the rails. Section 3: every speed comes round with the pair, hands off or DOWN |
| the broken trestle | pace at the corner: DOWN held from the rapids' last tiles | the boost pads; the SPEED pickup on the rapids for the player who braked; a HOP at the lip clears it from far less (section 3) |
| the sluices | arrive in the windows: 80 of 128 steps each, the second 60 steps behind | the approach is the far side's west arm, five tiles to wait on; flag 2 |
| the bowl | roll in, not fly in | the step up and the sand before it |
| the log jam | go with the wave of logs | the wave follows the run at a rubber's pace; flag 3 one tile before it |

## 6. The place on the curve

HARD, and short: a 34 s demo for a course sized for about 50 - 60 s on a first clear. Its difficulty
is TIMING AT SPEED rather than precision at rest: the flume and the trestle punish braking, the
sluices and the logs punish arriving at the wrong moment. Its new skill on the curve is the jump
taken flat out, with the Hop as the answer for a ball that came too slow.

## 7. Exits and the pathway

ONE exit, the cup on the dock (exit 0). The autopilot reaches it: the route demo is COMPLETE. A
pathway step needs nothing else: there is no branch.

## 9. Briefs for the next agents

### The song (for the music agent)

Done before this step: `thunderflume.bmu`, section 16. It was written from the prototype, whose
order of set pieces this course keeps (the lift is gone, and the sawmill: the song's sections for them
fall on the flume and the dock). Its loop is 42.2 s and the demo 34.5 s, so a first clear hears it
once and a bit.

### The art (for the art agent)

The room left for art (MEASURED on the strict compile): **65 masks of 256**; the part 49,251 bytes of
RAM; LZ4 14,543 against the target-90 budget of 18,825 (**4,282 spare**); the binding size 53,122 of
65,024 (**11,902 spare**; each occluder record costs 8 of those bytes and each mask 18). Floor paint
on a surface already laid is the cheapest decoration; a new raised sprite costs masks.

- **The clocks** (3: the tower, the terrace, the dock): a TIMBER-CAMP clock. Concepts that belong here:
  a log-flume ride's queue clock on a post; a ranger's pocket watch hung from a beam; a water wheel whose
  paddles count down; a sluice gauge (a post marked in feet) with the water falling. The tower's stands on
  its own tile north of the first drop, the terrace's on the crag ledge, the dock's on the dock's corner:
  their posts must not hide the ball (`--guide` and visibility again after).
- **What would help a player read it**:
  - the first drop and the flume: chevrons on the chute floor, pointing down the run ("do not brake");
  - the rapids: white water painted on the deck along the boost pads' diagonal, the boulders as rocks;
  - the broken trestle: splintered planks on the deck's missing corner, a "jump" chevron on the lip;
  - the sluices: a gauge or a red / green lamp on each gantry post;
  - the whirlpool: a spiral of foam painted into the bowl; the waterfall: falling water down the cliff
    face under the mouth (paint on the cliff's +y face), spray on the basin;
  - the log jam: the popspikes are the logs; bark on the jam's floor between them.
- **What makes it the place**: plank grain on every deck and the flume's floor; a dark canyon wall
  and crags in rock; wet rock on the basin; the dock's boards. The decks and the terrace are the biggest
  areas and the cheapest to decorate (floor paint).
- Mood and tempo: fast, bright, a hoedown; the song is an E-mixolydian reel at 204.8.

## 10. What it passes

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass, second round: `sawlog0` - `sawlog2`;
flume/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **51,059** bytes in RAM (RECB 4, the song in); the
**8-byte form 53,447 + the song's 1,483 stored = 54,930, 10,094 under 65,024** (the binding figure; 54,722 with
the stock crystal); 800 blocks, **186** masks, 1,080 records; LZ4 **16,457** with the song (2,368 under 18,825);
`--strict` rc 0, no warning; the route demo 1,884 steps (34.49 s), COMPLETE; `--guide` over it: G1 34.3 s, G3 4
flights 0 panned, G9, G10, G11 no clock touched, G12 13.4 s CGA and 14.4 s Hercules. Visibility: 0 of 10 marks
below, 0 hidden stretches over 0.5 s on the route and the route demo. The table below is the stock-clock record.

| check | result |
|---|---|
| `bbcourse.py --strict`, the course alone | PASS: ONE part, **50,851** bytes with the art (49,251 before it), no warnings; 191 masks of 256; LZ4 **16,010** (14,543 before; budget 18,825). With the log clocks installed in-process: 186 masks, LZ4 about 16,457 |
| the binding size, `one_part_len(model, 8)` + the song | with the art 53,239 + 1,483 = **54,722** of 65,024: **10,302 spare** (2,500 asked; the refine's 53,122). With the log clocks 54,930 (10,094 spare) |
| NO TRAP and the finish rules | PASS (in the strict compile) |
| `--guide --log` (G1, G3, G9, G10, G11, G12) | PASS, rc 0, before and after the art (and with the log clocks in-process): CGA 34.3 s, 4 flights, 0 panned, no clock touched, longest without a clock 13.4 s; Hercules 34.3 s, 0 panned, 14.4 s; G9 the start sees clock 0; G10 3 clocks, no two in a window |
| the route demo | COMPLETE: 1,884 steps, **34.49 s**, 0 falls, 1 Hop; the autopilot reaches the one exit |
| visibility on the recorded run (`B.visibility`) | PASS: 0 of 10 marks BELOW, 0 hidden stretches over 0.5 s (strict compile and `measure.py --vis`; after the art `art.py --check --log`, the same with the log clocks) |
| camera checks on FLUME's own demo and autopilot (`cam_runs`, `cam_guarantees`, `cam_two_rows`, `cam_exits`, `cam_dither`; no whole-list camcheck) | PASS: CGA demo 2,068 frames, Hercules 1,754, guarantees 1 - 3 and the two-row check 0 failures, the tube exit smooth; the autopilot runs (CGA 1,800 / Hercules 1,500 frames) the same; the dither map 0 reversals at taps 8 / 15 / 25 on both cards (40 / 37 / 33 and 40 / 37 / 31 samples) |
| `measure.py` held / soft (lode's) | no tile no arrow leaves; no soft lock: every one of the 240 standing tiles reaches the cup, 201 without a fall and 39 only through one |
| after the art: `--selfcheck --only courses,art,budget,compact`, FLUME alone | 65 ok, 2 red: the MOUTHS false positive (below) and the moving-air negative control (the one-course list's) |
| `--selfcheck`, the course alone, `--only` batches, `--jobs 2` (path, pool, clockocc, clockdig left out; the refine's) | three batches: A 373 ok / 10 red, B 423 ok / 5 red, C 174 ok / 4 red (**970 ok, 19 red**). 18 reds are the whole list's, absent from a one-course run (below); **one is about FLUME, and is a tool false positive** (the MOUTHS item) |

The reds that are not this course's: the selfcheck's sections assume the whole shipped list (MILL, TRIAL,
TLFT, the pathway's ROLL, a course with moving air, a lift, a branch, a sheeted or two-part pathway), and
`crosscommit`'s comparison commit 503031d4's tool failed to run; run with FLUME alone they find nothing to
check and go red. **One red is about this course and is a TOOL false positive**: `3 FLUME: the exit MOUTHS`
reads every pad of the whirlpool's four-pad teleport (sketch line 111), but only the FIRST pad carries the
mouth (`tele_first`); the real mouth passes (the ball 1 line off). The fix belongs in the tool
(`_mouth_checks`: skip a pad when `not p.get("tele_first", True)`), which this stage may not change.

## 11. What refinement changed, and why

### The first pass: down the screen (G3)

The prototype ran its descent across the screen. The camera rule (G3: a flight runs up or down the
screen; LESSONS) shaped the layout: the flume slaloms in alternating +x and +y legs, so its net run is
+x+y, straight down the screen; the rapids are crossed corner to corner, NW to SE; and the trestle's
gap is on BOTH axes at the deck's SE corner, so the jump is flown down the screen. The flume's corners
went from `bank 8` to `round 10`: MEASURED, a bank-8 corner threw a fast ball out over its lip, and a
round-10 corner holds at every speed with the next leg's pair held (section 3).

### The second pass: one part (SPEC.md 141.30, NOTE-1526)

Laid straight down the screen the course was a tower 896 x 1192 px: TWO PARTS (the picture part
62,432 bytes), LZ4 19,806 against the budget's 18,825. The binding size (the 8-byte identity form plus
the song) was about 71,000 of 65,024. In order, MEASURED each time:

1. **The fold.** From the far side's WEST arm the rest of the course turns back west along the sluices,
   under the rapids, so the picture is a square: 960 x 800, one part's halves 65,079 (still 55 over).
2. **The station, its lift and the tower's headframe went**, and the plunge pool shrank: 69,606 -> 66,502
   (the 8-byte form).
3. **The sawmill went** (the dock moved to the jam's foot), the flume's legs went from 5 tiles to 4 (a
   unit each), the far side's front pier went: 62,105.
4. **The far side went from 6 x 6 to 5 x 5** (the jump lands at 34.9 - 36.2 on each axis, section 3) and
   its north arm from 3 rows to 1, which took the picture under a 64-px step of width (896 -> 832):
   59,151.
5. The third pass's simplifications (below) took off more: **the binding size is **53,122** (the 8-byte form 51,639 + the song 1,483) of 65,024, **11,902 spare****.

An occluder record costs 8 bytes in the binding form and a mask 18; the void no fall reaches carries
no masks (`noocclude`, candy's and lode's way: `ZONES` in sketch.py, the rapids' fall zone 2 tiles, the
far side's 0).

### The third pass: the demo (G3 on the recorded run, G11, 30 - 40 s)

The first complete demo was 39.75 s and `--guide --log` refused it: three flights panned across the
screen. Each was found on the model (the flights listed with their columns) and answered:

- **The waterfall** was a DROP teleport, which throws the ball out along +y - across the screen - and
  landed 5 tiles west of the hole. It is a LAUNCH at rest now (`speed 0 0 0 height 6`): the ball falls
  straight down, out of a mouth placed at the hole's own x - y.
- **The bowl** was flown: a ball off the sluices at pace leaves the ground at the pit's rim and lands
  at the hole, 2 - 3 tiles across the screen. A standard 16-px pit flew at every speed the planner
  arrived with. The pit is 8 px deep now, the terrace one unit UP a ramp from the sluices, with three
  columns of sand before the bowl, and the ball comes in along the row north of the hole.
- **The plunge pool's swim** read as a flight (a floating ball is in the air) and cost seconds: it is
  a rock basin, the waterfall's landing on the cliff's foot.
- **The log jam's three falls** threw the ball off each ramp: the jam is flat now, and its logs rise in
  a wave that follows the run (a wave against it threw the ball over a rising log).
- **The sluices**: down 64 of 128, a ball from rest crossing three tiles was still on the bridge when it
  went up (a hop, panned on the Hercules). Down 80 of 128 now, the second 60 steps behind the first.
- **G11**: the tower's clock at (11, 11) was brushed by the demo. It stands at (12, 8).

The demo went from 39.75 s to **34.49 s**, with 0 flights panned on either card.

## 12. The prototype's risks, each one's outcome

| risk (the prototype README's row and the sheet's) | outcome |
|---|---|
| "a lift rises 8 at most, so the station is half way up" | **GONE**: the station and the lift were cut for the part's size; the ball starts at the top |
| "braking is the mistake is only enforced at the trestle jump" | **PARTLY**: the flume, the trestle and the sluices' windows all want pace now; braking at the trestle is still the one that costs a fall (section 3: braking falls from every speed), and the speed pickup is the answer |
| "the whirlpool is a teleport drop: a pit's hole is void" | **KEPT, as a LAUNCH at rest**: the four void cells round the hole are the pads; a drop's throw was a flight across the screen (section 11) |
| the waterfall's landing | MEASURED (section 3): out of the mouth and down on the basin, every entry to the bowl |
| the trestle's margin | MEASURED (section 3): which speeds clear it and by how much |
| one part | **MET**, with the binding size's spare in section 10 |

## 13. For the owner's playtest

1. **The trestle**: does a player who has not braked clear it without knowing to hold DOWN? Section 3:
   hands off FALLS. Is that HARD, or unfair? A chevron on the deck (art) may be the answer.
2. **The bowl**: is the step up and the sand enough to read as "slow down here", on a course whose
   rule is the opposite? The ball rolls in on the model; a player at full pace may still fly the rim.
3. **The sluices**: is 80 of 128 too kind for HARD? The planner waits on the west arm.
4. **The log wave**: does it read as a wave to go with?
5. **The tower's top**: every arrow held from rest there ends in a fall (section 3). The start
   asks for a steer into the first drop at once; is that HARD's welcome or a trap?
6. **The waterfall**: is a fall at rest from a mouth readable as a waterfall before the art?
7. **The length**: a 34 s demo; is the course long enough for a HARD course's medals (55 / 70)?
8. **A known tool issue** (section 10): the selfcheck's exit-MOUTHS item reads every pad of a
   multi-pad raised teleport, and only the first carries the mouth.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/flume/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/flume/sketch.py --bbc --force   # apps/bonanza/courses/flume.bbc (a quick compile for noocclude)
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/flume.bbc    # alone: about 2 - 4 min; DIR/BZDFLUME.BIN is the route demo
python3 tools/bbcourse.py --guide apps/bonanza/courses/flume.bbc --log DIR/BZDFLUME.BIN
python3 docs/plans/bonanza-courses/flume/measure.py --vis DIR/BZDFLUME.BIN   # the visibility audit on the recorded run
python3 tools/bbmap.py apps/bonanza/courses/flume.bbc -o docs/plans/bonanza-courses/flume/map.png --log DIR/BZDFLUME.BIN
python3 docs/plans/bonanza-courses/flume/measure.py [--only SECTION,...]   # section 3 (flume, trestle, whirl, sluices, jam, held, soft, size)
python3 docs/plans/bonanza-courses/flume/art.py [--check] [--png DIR] [--log DIR/BZDFLUME.BIN]   # the art (BB_CACHE=0)
BB_CACHE=0 python3 docs/plans/bonanza-courses/flume/art.py --price DIR      # each piece's cost
BB_CACHE=0 JOBS=2 CLOCKKIT_CACHE=DIR python3 docs/plans/bonanza-courses/flume/clocks/sheet.py [--preview|--overview]   # the clock study
```

The sketch's knobs (environment): `FLUME_FL`, `FLUME_FD` (the flume's legs), `FLUME_PADS` (the boosts),
`FLUME_GAP`, `FLUME_DROP` (the trestle), `FLUME_BON`, `FLUME_BS2` (the sluices), `FLUME_ZUP`, `FLUME_PD`
(the terrace's step and the bowl's depth), `FLUME_ZONE`, `FLUME_ZONES` (the fall zones), `FLUME_NOOC=0`
(no `noocclude`), `FLUME_OX`, `FLUME_WX` (the origin and width). The defaults are the course.

## 16. The song

[flume/SONG.md](flume/SONG.md): `thunderflume.bmu`, an E-mixolydian reel at 204.8 BPM, 1,483 bytes,
loop 42.2 s. Written 2026-12-04 from the prototype; NOT YET HEARD.

## 17. The art

[flume/ART.md](flume/ART.md) and [flume/CLOCKS.md](flume/CLOCKS.md); [flume/art.py](flume/art.py) is the source.
The paint is put down first where a player must READ the course: chevrons down the rapids' diagonal to the
broken corner, saying keep going; foam spiralling into the whirlpool's hole and arrows over the sand into it,
saying this is the way on; the waterfall down the cliff under the mouth. Then it says sawmill country: planks on
the rapids, the tower and the dock, and logs on the jam's floor. The far side's planks were drawn and struck
(+465 LZ4). The clock is a LOG ON A SAWBUCK whose saw sinks through it, tower to dock, waiting on the tool
(CLOCKS.md, "Tool support"). The art and the clock spend about 1,914 LZ4 and no mask, and leave about 2,368 LZ4,
70 masks and 10,094 bytes of the binding form for the owner.
