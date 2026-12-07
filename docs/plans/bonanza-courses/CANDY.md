# COURSE "Sugar Rush" (CANDY): design sheet

*Status: **REFINED, with its ART** (2026-12-04). The art step added five pieces of floor and face paint and
a clock study (section 17; [candy/ART.md](candy/ART.md), [candy/CLOCKS.md](candy/CLOCKS.md)): +960 bytes of
the binding size, 0 masks; the course still passes everything in section 10, whose numbers are the art's.
The clock pick (a gumball machine) waits on the tool and the course ships the crystal until then. The refine was the second step of the guide's pipeline
([README.md](README.md) section 3). It started from the prototype (`protos/candy.py`, moved to
[candy/sketch.py](candy/sketch.py) by this step; [protos/README.md](protos/README.md) row 6). It was
re-laid twice: first for one part and for play, then **down the screen** so that nothing bounces
or flies across it (section 11). `apps/bonanza/courses/candy.bbc` says `guide`. It is written by
`candy/sketch.py --bbc --force` and never by hand. `candy/measure.py` produces the numbers in
section 3. The course is in NO build yet (no `BZ_COURSES` entry); the pathway step places it.
Distances are in tiles and heights in units (8 px). A number marked MEASURED was run on the tool's
model (`bbcourse.Physics`, its autopilot and its camera). None was run on an emulator or by a
player. PREDICTED means arithmetic.*

**The idea.** FLOW. The ball is a GUMBALL, and every sweet in the shop passes it on to the next
with its speed intact:
- out of the gumball machine's coin slot and down its spiral;
- a spring bed and three JELLY trampolines, straight down the screen;
- three gumdrop humps and the lollipop forest's bumpers;
- the liquorice whip, a banked chute;
- the chocolate river, floated;
- the candy-cane boost run and its jump onto the icing;
- up the three tiers of the cake on spring blocks to the cherry, inside a ring of candles.

Rubber is the only ball, because flow is something only rubber does: a bounce floor gives it back
7/8 of what it fell, so a spring starts the jelly chain and the jellies carry it.

| field | value |
|---|---|
| level | MEDIUM |
| world | a sweet shop floating in the dark (`palette 1 ground 1`; `float` everywhere, so every floor has a short icicle face) |
| balls | RUBBER only |
| finishes | ONE: the cup on the top tier of the cake (exit 0) |
| families | `uses boost spike spring tube water`: one drop tube, 16 springs, 8 boosts, 8 popspikes (the candles), 7 water rects; 4 bumpers, 3 humps and a banked chute (no family) |
| target time | `target 90`, `limit 99`, medals 55 / 70 (the prototype's). MEASURED: the route demo takes **37.06 s** (2,024 steps). It is COMPLETE, with 0 falls and 0 returns, inside the 30 - 40 s aim |
| clocks | 3: the machine, the forest, the cake |
| song | `music sugarrush` (section 16) |
| picture | 704 x 1048 px (`width 88`, `origin 416`). ONE part, **58,459 bytes** with the art (RECB 4, the song's 1,792 in it; 57,499 before it). **THE BINDING SIZE** (SPEC.md 142.30.4.1) is the 8-byte identity form plus the song: **60,147 + 1,792 = 61,939** of 65,024, **3,085 to spare** (60,979 before the art; about 62,267 with the gumball clock; the lead's floor is 2,500). LZ4 is **15,920** against the 90 s class's 18,825 |
| the one new idea | a course you ride rather than steer: each sweet hands the ball to the next, and the only brakes are the sugar |

![the course as built: the engine's own picture, the route demo and the lace's run](candy/map.png)

![the plan](candy/plan.png)

![in the game's projection](candy/iso.png)

## 1. The course, section by section

The route runs DOWN the screen from the machine to the landing, wanders down-left through the
counter, the forest, the whip and the river, runs east along the bottom on the canes, and climbs
UP the screen on the cake. Coordinates are cells (x, y); every rect's far edge is exclusive.

1. **The gumball machine** (the globe 9..11, 5..7, 16 units; the start (9, 6)). A domed back of
   walls stands behind it, and a guard rail on its +x side. The COIN SLOT (11, 7) is a drop tube
   that puts the ball out at (11, 9), 2 units down, onto **the tray** (10..11, 9, 13 units, sand).
2. **The spiral** (2 wide): leg 1 runs +y (10..11, 10..13) from 13 down to 11 units, a flat
   corner (10..11, 14..15), and leg 2 runs +x (12..15, 14..15) from 11 down to 9. Guard rails on
   leg 1's outer (-x) side and the corner's and leg 2's outer (+y) side.
3. **The spring bed** (16..20, 13..17, 9 units): 2 x 2 springs of 640 at (19..20, 16..17), its
   SE corner, with a gumdrop curb (21, 13..15) where the spiral's speed would carry the ball off.
4. **The jellies**: three 4 x 4 trampolines (bounce floors, `float` 1 thick) laid DOWN THE
   SCREEN, each a diagonal of 3 on from the last so that they overlap a corner: (22..25, 19..22)
   at 11, (25..28, 22..25) at 10, (28..31, 25..28) at 9. The bed's springs throw the ball onto
   the first; each jelly gives it back 7/8 of its fall.
5. **The liquorice lace** (the slow way, branch LACE): a 3-wide band of floor at 9 units on the
   jellies' +y side, from the bed's SW corner (14..16, 18) to the landing's west edge (28..30, 32),
   45 tiles. A staircase, so it is walked with the arrows, not ridden.
6. **The landing** (31..35, 28..32, 8 units): sand on its NW 3 x 3, where a jelly bounce comes
   down; flag 0 at (34, 31); a guard rail on its +x side for a long last bounce.
7. **The counter** (30..36, 33..38, 8 units): three gumdrops, 2 x 2 humps of 11 px at (32, 35),
   (35, 36) and (32, 38). A ramp (30..36, 39) down to 7.
8. **The lollipop forest** (30..36, 40..44, 7 units): four bumpers at (31, 41), (33, 43),
   (35, 41), (31, 44); a gumdrop bounce wall (30..33, 45); two boosts +x at (36, 43..44);
   flag 1 at (35, 44).
9. **The liquorice whip**: a banked chute (width 2, bank 8) east from (37, 44) at 7 units, a
   corner at (40, 44), and south to (40, 48) at 4 units.
10. **The chocolate river** (38..41, 48..53): the near bank (38..41, 48, 4 units), five rows of
    water (top 4, bed 2) with two marshmallows (40, 50) and (40, 52) one unit over it, walls on
    both banks (37 and 42), and the far bank (37..42, 54..55, 4 units) with flag 2 at (42, 55)
    in line with the canes.
11. **The candy canes** (43..45, 54..55, 4 units): six boosts +x; the lip, a ramp +x (46..47)
    rising 1 unit; a gap of 1 tile; and a drop of 3 units onto
12. **the icing** (49..56, 52..55, 1 unit, all sand), closed by a gumdrop bounce wall (57,
    52..55).
13. **The cake**: three tiers that share their back corner (44, 42): (44..53, 42..51) at 3,
    (44..51, 42..49) at 5, (44..49, 42..47) at 7 units. A 2 x 2 block of springs of 704 at each
    tier's FRONT corner: S1 (54..55, 52..53) on the icing, S2 (52..53, 50..51) on tier 1, S3
    (50..51, 48..49) on tier 2. So the climb runs straight UP the screen (-x-y). A backdrop of
    walls at 9 units behind the back edges (row 41, column 43) stops an overshoot.
14. **The cherry**: the cup (46, 44) on the top tier inside a ring of eight CANDLES (popspikes:
    period 128, up 48, staggered 16 steps round the ring, so the ring's gap goes round).

## 2. Flags, clocks and the camera

- **Flags** (3): the landing (34, 31), the forest's exit (35, 44), the river's far bank (42, 55).
  The route demo touches all three; the lace's run touches flags 1 and 2 (it joins the main route
  on the counter, past flag 0).
- **Clocks** (3, each on its own tile in the void, `own_tile`): the machine (8, 8) beside the
  globe, the forest (29, 41) on the forest's west side, and the cake (54, 48) east of tier 1, beside the climb.
  MEASURED (`--guide`): G9 the start sees clock 0; G10 no two clocks in one window on either card;
  G11 no clock touched by any run; G12 the longest stretch with no clock in view is **12.6 s** on
  the CGA (the river and the canes, between the forest's clock and the cake's) and 11.0 s on the
  Hercules; on the lace's run 13.5 s and 11.2 s. All under 15.
  - The clocks moved twice for G10 and G12 (section 11): the river's clock shared a CGA window
    with the cake's (288 x 144 px of 320 x 200), and the cake's first place (54, 44 on tier 1's
    back) was never in the CGA's window during the climb.
- **The camera** (G2, G3), MEASURED on the route demo and the lace's run, both cards: **5 flights
  on the route and 6 on the lace, none panned**. Everything that bounces runs along the screen's
  diagonal (the jellies down it, the cake up it), where the camera only scrolls vertically.
  - The two flights that still cross the screen are the bed's spring flight and the canes' jump
    (both short, +x). **`origin 416` is what keeps them in their windows**: the camera frames on a
    lattice 64 px of the picture wide. MEASURED with every origin the reach allows: 384 pans the
    canes' jump 16 columns on the CGA; 400 pans the cake's climb 8 and a jelly flight 16 on the
    Hercules; 416 pans nothing on either card. An edit that moves the origin moves it by 64 or
    re-runs `--guide`. (`ORG_DX` in the sketch is the 32 px over the least origin.)
  - The first flight of every run is the tube's throw out of the coin slot, which is exempt.

## 3. What was MEASURED on the model

`candy/measure.py`, on `apps/bonanza/courses/candy.bbc` as committed. "The pair" is two arrows
held together, which move the ball along a tile axis (+x is RIGHT + DOWN, +y is LEFT + DOWN);
DOWN alone is the screen's own down, +x+y. A second is 55 steps.

- **The jellies** (`jellies`): the autopilot brings the ball off the spiral at its real speed
  (+x, about 380) to the bed's column BX + LEAD, and from there ONE key is held:

  | key held from | DOWN | +x | +y | RIGHT | none |
  |---|---|---|---|---|---|
  | BX + 0, 1, 2 (the sand-free bed) | falls | falls (one stays on the bed) | falls | falls | falls / stays |
  | BX + 3 (on the springs) | **landing, 9.1 s** | falls | **landing, 9.2 s** | falls | falls |
  | BX + 4 (on the springs) | **landing, 8.9 s** | falls | falls | falls | falls |

  So the set piece is: **steer onto the springs, then hold DOWN**. A ball that leaves the bed on
  the +x line goes off its east side north of the first jelly. This is the course's skill
  moment, the one MEDIUM ask before the flag; the autopilot makes it every time.
- **The lace** (`lace`): the tool's own search over the branch's way points: **2,134 steps
  (38.8 s)**, 0 falls, 2 Hops, flags 1 and 2; 23 of the lace's 45 tiles crossed. The route's is
  2,024 steps (37.06 s), so the slow way costs 2 s on the model and every bounce on the jellies.
- **The whip** (`whip`): off the forest's boosts at 128, 256 and 384, the +x pair held until the
  column WX + d and then the +y pair: **out on the near bank in 1.75 - 1.85 s at every speed for
  d = 1 or 2**; at d = 3 (turning at the corner itself) the bank throws it off. DOWN at the corner
  and hands off fall. The whip is a timing piece: turn a tile early.
- **The river** (`river`): the +y pair held down a water column: **the far bank in 3.20 s**, in
  each of the three water columns. Hands off, the ball floats where it is (the water has no
  current; 20 s still). Down the marshmallow column it stops on the first marshmallow (40, 50) and
  stays there, Hop or no Hop: the marshmallows are islands to stand on, not a road.
- **The canes** (`canes`): lip 2 tiles rising 1, gap 1, drop 3; the icing's near edge is x 49.
  - From the run's head at 0, 192 or 384 with the +x pair held: **it comes down at x 50.8, 1.8
    tiles past the edge**, and bounces once more at 52.7 (sand).
  - Hands off: it **falls short** in the gap at every speed (the boosts' speed is lost on the
    lip). Braking (-x held): it never leaves the run.
  - Before the gap was 1 (it was 2), the autopilot itself fell short there (it brakes to its own
    top speed on the boosts) and the margin with +x held was 0.8 tiles.
- **The cake** (`cake`): the screen's UP arrow (-x-y) held from the icing in front of S1:
  - from rest: **on the top tier in 9.51 s**, by way of all three spring blocks (it bounces on
    each until the arrow carries it up a tier);
  - at 128 and 256 toward S1: it reaches the top and dies on a CANDLE (5.15 s, 9.38 s): the
    ring has to be timed.
  - each spring block from rest throws the ball **5.1 units** over it, against a tier 2 units up.
- **The candles** (`candles`): period 128 steps (2.33 s), up 48 (0.87 s), down 80 (1.45 s);
  candle k of the ring is up for steps 16k ... 16k + 47 of the period, so a gap of about five
  down candles goes round the ring once every 2.33 s. The route demo's arrival is timed by the
  ring's seed (`CSEED`, 0).
- **Every arrow from rest on every tile** (`held`, 421 tiles, 12 s each): **no tile that no
  arrow leaves**. The open edges are the floating floors' and they are every edge by design (a
  sweet shop over nothing): the jellies and the lace (8 of 8 arrows fall), the landing, the
  counter and the forest (5 - 7), the river's banks and the icing. Two places that are worth the
  owner's eye: the globe's south side (9..10, 7) is open (2 - 4 of 8 fall from the start's
  tiles), and leg 1 of the spiral has no rail on its inner (+x) side (11, 10..15: 2 - 3 of 8).
- **No soft lock at rest** (`soft`, 421 tiles, each arrow and pair held 0.5 - 9.5 s and let
  go): the cup with NO fall from 417 tiles, the cup or a fall from all 421. The four that need a
  fall are candle tiles (45..47, 43..44), where resting means a candle comes up under you.

## 4. Balls, surfaces, lifts

- **Rubber only.** No pads, no gates: no ball gate to measure strict.
- **Sand** (icing sugar): the tray (10..11, 9), the landing's NW 3 x 3 and the whole icing. Each is where a fast ball has to stop: under the coin slot, at the bottom of
  the jellies, after the canes' jump.
- **Bounce**: the three jellies (floors), the bed's curb, the forest's wall and the icing's
  end wall (walls).
- **Water**: the river, float only (rubber floats).
- **Lifts**: none. The springs (16) and the tube are the only things that raise the ball.

## 5. Precision elements, and the answers to each

| element | what it asks | the answer the course gives |
|---|---|---|
| the spring bed | arrive on the springs, then DOWN | a 2 x 2 target in the corner the spiral points at; the lace is the way round for a ball that does not want to bounce |
| the jellies | keep DOWN held while bouncing | three overlapping 4 x 4 jellies along one diagonal; the arrows steer in the air |
| the whip's corner | turn a tile before the corner | a bank of 8, and the river is close below if you miss (a flag before it) |
| the canes' jump | keep +x held over the lip | 1.8 tiles of margin; the icing is all sand and ends in a bounce wall |
| the cake | hold UP, let the springs climb | 2 x 2 spring blocks on the diagonal, 5.1 units of throw for a 2-unit tier, a backdrop behind |
| the candles | wait for the gap | a ring whose gap goes round every 2.33 s, 0.87 s up |

## 6. The place on the curve

MEDIUM, between the shipped EASY courses and the HARD set: one ball, no gates, no switches, no
wind. What it adds is speed handed on: the ball is moving almost everywhere, and the player's job
is to aim it rather than to push it. Its two skill moments (the bed and the candles) are each
after a flag. Sized for a first clear of 50 - 60 s (medals 55 / 70) with a 37 s autopilot,
KEEP's proportion.

## 7. Exits and the pathway

ONE exit, the cup on the cake (exit 0). The lace is an alternative, not an exit: a `branch` that
rejoins the main route on the counter, and its run is guided (section 10). A pathway needs nothing
from the course but its one finish.

## 9. Briefs for the next agents

### The song (for the music agent)

Done before this step: `sugarrush.bmu`, section 16.

### The art (for the art agent)

**The room**: LZ4 **15,137** now (the song included) against the 90 s class's budget of
18,825, so **3,688 bytes of LZ4 for art**, or about **5,300** against the batch's 20 KB (20,480)
on disk. The binding limit is RAM, not LZ4: the 8-byte identity form plus the song
(SPEC.md 142.30.4.1; `bbcourse.one_part_len(c.model, 8)` + the song's 1,792) is **60,979 of
65,024, 4,045 bytes to spare**, of which the lead asks that 2,500 stay free for the owner: so
**about 1,500 bytes for art**. Every occluder mask costs 18 bytes there and every record 8 (a
block 16). Masks **126 of 256**. So: paint and decals (free of masks) first; a standing sign only where the void
is behind it; and check `--sizes` after each piece.

- **The clocks** (3: the machine, the forest, the cake): a CANDY clock. Concepts that belong
  here: a sand-timer of hundreds-and-thousands; a gumball machine's globe emptying; a
  lollipop whose swirl unwinds; a candle burning down (the cake has eight). The forest's clock
  stands in the void west of the bumpers and the cake's east of tier 1; their posts must not hide
  the ball (`--guide` and visibility again after).
- **What would help a player read it**:
  - the bed: an arrow or a target painted on the springs' corner (the one skill ask before
    flag 0), and the word or picture for "hold DOWN";
  - the whip: a mark a tile BEFORE the corner (turn here);
  - the canes: stripes on the run (they are canes) and a "jump" chevron on the lip;
  - the candles: their flames are the popspikes; a cherry on the cup.
- **What makes it the place**: pastel checks and sprinkles on the counter and the landing; jelly
  colours on the three trampolines (the palette's three); chocolate on the river and its banks;
  icing drips down the cake tiers' faces; the lace as a twisted rope. The jellies, the lace and
  the cake are the biggest areas and the cheapest to decorate (floor paint).
- Mood and tempo: bright, quick, playful; the song is F major at 164.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `gumb0` - `gumb2`; candy/CLOCKS.md).
MEASURED with it, `BB_CACHE=0`: ONE part, **58,763** bytes in RAM (RECB 4, the song in); the **8-byte form
60,491 + the song's 1,771 stored = 62,262, 2,762 under 65,024** (the binding figure; 61,918 with the stock
crystal); 876 blocks, **128** masks, 959 records; LZ4 **16,395** with the song (2,430 under 18,825); `--strict`
rc 0, no warning; the route demo 2,024 steps (37.06 s), COMPLETE; the lace's run (`measure.py --lace`) 2,134
steps (38.8 s); `--guide` over both logs: G1 36.8 / 38.8 s, G3 5 / 6 flights 0 panned, G9, G10, G11 no clock
touched, G12 12.6 / 13.5 s CGA and 11.0 / 11.2 s Hercules. Visibility: 0 of 20 marks below, 0 hidden stretches
over 0.5 s on the route, the route demo and the lace's run.

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR candy.bbc`, alone: about 30 s) | passes, **and under `--strict`**; **no warning**, nothing `accept`ed |
| the part | ONE part, **58,459 bytes** with the art (RECB 4): map 23,056, **861 blocks** (801 before the art), **946 occluder records**, **126 masks** of 256, grid 10,804, props 4,311, the song 1,792. **The binding size, the 8-byte identity form + the song: 61,939**, 3,085 under 65,024 (60,979 before the art) |
| the course budget | LZ4 **15,920** with the art (15,137 before it) against the 90 s class's 18,825: under, with 2,905 to spare |
| the occluder pass | at most 4 records in a block, 28,730 clocks (bound 50,050), 50 in a block row (bound 128); 61 `noocclude` rects, none idle, none on a cell the ball is at in play |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the compile refuses otherwise) |
| visibility | **0 of 20 marks below** their share (the springs 75%, the tube's mouths 50%); **0 hidden stretches over 0.5 s** on the route audit AND on the two RECORDED runs (`bbcourse.visibility(c, demo=...)` over `BZDCANDY.BIN` and `BZDCANDY-LACE.BIN`); re-run with the art: the same |
| the route demo | **2,024 steps (37.06 s)**, rubber, COMPLETE, 0 falls, 0 returns, all 3 flags |
| `--guide --log BZDCANDY.BIN --log BZDCANDY-LACE.BIN` | **passes** on the CGA and the Hercules: G1 (36.8 s; the lace 38.8 s), **G3 (5 flights on the route, 6 on the lace, 0 panned)**, G9, G10 (3 clocks, no two in one window), G11 (no clock touched), G12 (12.6 s CGA, 11.0 s Hercules; the lace 13.5 / 11.2); re-run with the art: every figure the same |
| the ART step's selfcheck (`--selfcheck --jobs 2 --only art,courses,clockvis,clockrule,blocks,budget`, CANDY alone) | **64 ok**, 3 FAIL, all the one-course list's (the retired re-stamp's demos, TRIAL's clock controls twice; the three BAY and HEDGE name). The whole selfcheck and the camera checks were NOT re-run for the art: it moved no floor, prop, clock or way (the re-emitted course differs only in its `art` lines and their comment) |
| `--selfcheck` with the course alone, `--jobs 2`, in `--only` batches (`path`, `pool`, `clockocc`, `clockdig` left out, COMMON.md) | **A** (KEEP's 24 + `water boost spike hump pipeover pipeunder reachpath`, 29 sections): **401 green**, 9 red; **B** (`riser nohide unocclude play physics determinism split splitphys palette props tables seeds grammar hopplan w4 w9 cache gap3 launch arch airsafe`, 21): **425 green**, 3 red; **C** (the picture's 13 sections again on the final occluders): **187 green**, 3 red. Every red names a course a one-course list has not got: an AUTHOR course, moving air, a lift, a pre-clock demo, TRIAL's and MOON's finish controls, the pathway's ROLL, MILL's two stops and its riser, a course needing a branch for the flag pass's red arm, and a course whose demo is the arrows' keys exactly. Item **3 V, the exit MOUTHS, was red on this course** (section 11) and is green now. A and B ran on the file before the jellies' fall zone went to 0, C after it |
| `--camcheck --jobs 1` under the shared lock, on CANDY with the two courses its scenarios name (TMIL, BENCH): the lead said not to run the whole list | CANDY's rows, MEASURED: demo 37.06 s, autopilot 30.0 / 29.5 s; under the LATTICE **0 reversals** on either card (rows a second 14.7 CGA, 7.1 Hercules; two-row frames 8 / 4); one rate rise each run, `rT` at step 70 CGA / 59 Hercules (the drop tube); the footprint's worst margin 28 px across and 28 lines down on the CGA, 36 / 28 on the Hercules. The dither map at the 60-step tap names CANDY CGA at steps 240, 269, 828 and 1031 (4 of its taps; reported, not judged here). **The run then STOPPED** (a `min()` of nothing): its half-rate pass needs TRIAL, MILL, MOON, PEAK and PLAY, so the items after it were NOT run |
| `measure.py` | section 3, every section run on this file |

**Not run here.** These are emulator or soak rows, named for the pass that wires the course
in: `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`,
`bonanzaperf`, `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

### The second pass: down the screen (G3, G10, G12)

- **G3 failed** with the jellies laid along +x (27 columns panned on the CGA over one bouncing
  flight of 156 px) and the cake climbed along -y (22 columns). No origin fixed it: the four
  lattice phases were all MEASURED and each panned 16 or more somewhere. So:
  - the **jellies** were re-laid down the screen, each a diagonal of 3 on from the last, 4 x 4,
    overlapping a corner; the spring bed became 5 x 5 with its springs at the SE corner;
  - the **cake** became three tiers sharing their BACK corner, climbed up the screen from spring
    blocks at their front corners; the icing's end moved one tile out so S1 sits on it.
  - the **lace**, which was a straight one-tile row in front of the jellies, became a 3-wide
    staircase band beside them.
  - `origin 416` (section 2).
- **G12** then failed (15.3 s and, with the middle clock at the forest, 21.7 s: the cake's clock
  was never in the CGA's window). The cake's clock moved to (54, 48), east of tier 1 beside the
  climb; the middle clock is the forest's. **G10** refused the river's clock beside the
  cake's.
- The **landing's rail**, **flag 0 on the line** (it was one row off the route, so the tool's
  flag pass made a 43 s demo), and the **cane gap 1** (section 3) came in this pass.
- What I tried and took back: a sanded bed with a 3 x 3 spring block and jellies level with it
  (to make the bed forgiving). MEASURED, every single key held from the bed then fell, and the
  autopilot's arrows fell too; the committed bed (2 x 2 springs, jellies 2, 1 and 0 units over
  it) is the one where steering onto the springs and holding DOWN works (section 3).

- **The binding size** (the lead's NOTE-1526): the part's 8-byte identity form PLUS the song is what
  must fit one part (SPEC.md 142.30.4.1), not the 4-byte part the compile prints. It was **63,701**
  (1,323 spare). Priced per section with its fall zone at 0: the jellies 60,597, the icing 63,621,
  the canes and the cake 63,701 (no change, MEASURED). The jellies' fall zone went to 0
  (`ZONES`), which leaves **60,979** (4,045 spare) and 946 records; the three void cells the route's
  and the lace's bounces pass over keep their occluders (`NOOC_PLAY`, the compiler's own verdict). What
  it costs: a ball that FALLS off a jelly is drawn in front of the jelly columns it drops past rather
  than behind them, until the owner's occluder pass. Visibility on the recorded runs is unchanged (0).

- **The chute's exit mouth** (selfcheck's item 3 V, the MOUTHS) was drawn four units UNDER the tray,
  behind the tray's own column: the mouth's sill is measured from the foot of the body's face, and
  the body's float ran down to the tower's foot (9). It stops at the tray's floor now (`thick`
  ZG + 0.5 - ZT = 3.5), so the arch stands on the glass with the ball at the exit 1 line off it.
  The route, the guide and the part moved by 48 bytes (3 blocks), nothing else.

### The first pass: one part, and play

- **One part.** The prototype compiled as TWO parts (about 63K, LZ4 24.6K). Integer heights
  everywhere (whole units sit on the 8 px block grid and share blocks), a shorter spiral, an L
  for the whip, a smaller icing, `MARGIN` 5, and a fall zone kept only where the course throws the
  ball (the jellies, the canes, the icing, the cake: `ZONES`, 2 cells; elsewhere `noocclude`; the jellies' went to 0 in the last pass, below).
  With fall zones everywhere the records were 1,795 (zone 1) and 831 (zone 0). The counter's
  and the forest's rail went (about 1.26K of LZ4 and 53 masks for all rails); the spiral's stayed
  (MEASURED: without them the arrows fall off the spiral).
- **The chutes** take whole half units a tile; the jellies are DESCENDING (11, 10, 9): rising
  ones stalled the ball.
- **The cake's tiers have plain corners**: a diagonal half at a tier's corner wedged the ball
  against its face (the autopilot pressed into it for 800 steps).
- **The river**: the autopilot floats it down a water column; a way point through the
  marshmallow column stopped it.
- `noocclude`: lode's rule, cut to the compiler's reach and to cells with something in front, and
  less the cells the compiler names idle (`NOOC_IDLE`, 42 cells, the compiler's own verdict at
  this layout: the sketch's "something in front" test is coarser than the compiler's).

## 12. The prototype's risks, each one's outcome

| risk (protos/README.md row 6) | outcome |
|---|---|
| bounce floors add no energy, so a spring starts the jelly chain | **kept and MEASURED**: springs of 640 throw the ball onto the first jelly; the jellies are descending so the chain carries on; it is the course's skill moment (section 3) |
| first flag 35 tiles in | flag 0 is on the landing, about 9 s in on the route; the machine and the spiral have rails; the bed is the first risk |
| picture 896 x 904, the tallest | **704 x 1048**: narrower and taller still, because everything that bounces now runs down the screen. One part; the binding size (8-byte form + song) 60,979 |
| LACE 20 (the walk under the jellies) | a 3-wide band of 45 tiles beside the jellies; its branch run passes `--guide` (38.8 s) |
| "float it or hop the marshmallows" | float it: the marshmallows are islands (section 3); hands off the ball floats still |
| 52 s autopilot PREDICTED | **37.06 s MEASURED** (the route demo), the lace 38.8 s |

## 13. For the owner's playtest

1. **The spring bed.** Is "steer onto the springs, then hold DOWN" readable without a sign? If
   not, the art's target paint is the answer; a rail on the bed's east side (21, 16..17) is the
   layout's (springs may not touch a wall, so it would be a guard).
2. **The globe's south side** (9..10, 7) is open: a ball can roll off the start (the prototype
   had a rail there). A guard `+y` on (9..10, 7) is two cells and a few masks.
3. **The spiral's leg 1** has no inner rail: is it a fair edge?
4. **The whip**: turn a tile before the corner. Too strict?
5. **The candles**: is a 0.87 s up, 1.45 s down ring with a moving gap the right last test?
6. **The occluders** are the tool's plus `noocclude`; the owner refines them in the builder.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/candy/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/candy/sketch.py --bbc --force   # apps/bonanza/courses/candy.bbc (a quick compile for noocclude: 10 s)
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/candy.bbc    # alone: about 30 s; DIR/BZDCANDY.BIN is the route demo
python3 docs/plans/bonanza-courses/candy/measure.py --lace DIR     # DIR/BZDCANDY-LACE.BIN, the lace's run
python3 tools/bbcourse.py --guide apps/bonanza/courses/candy.bbc --log DIR/BZDCANDY.BIN --log DIR/BZDCANDY-LACE.BIN
BB_CACHE=0 python3 docs/plans/bonanza-courses/candy/art.py --check --log DIR/BZDCANDY.BIN --log DIR/BZDCANDY-LACE.BIN   # the art: placed, guided, visibility
BB_CACHE=0 python3 docs/plans/bonanza-courses/candy/art.py --price DIR2   # what each piece costs
BB_CACHE=0 JOBS=2 CLOCKKIT_CACHE=SCRATCH python3 docs/plans/bonanza-courses/candy/clocks/sheet.py crystal gumb cndl   # the clock study
python3 tools/bbmap.py apps/bonanza/courses/candy.bbc -o docs/plans/bonanza-courses/candy/map.png --log DIR/BZDCANDY.BIN --log DIR/BZDCANDY-LACE.BIN
python3 docs/plans/bonanza-courses/candy/measure.py [--only SECTION,...]   # section 3
```

## 16. The song

`apps/bonanza/music/sugarrush.bmu`, named by the course's `music sugarrush`; the full account is
[candy/SONG.md](candy/SONG.md) (F major, 164 BPM, 1,771 bytes, a loop of 46.9 s; NOT YET HEARD).

## 17. The art

Five pieces of PAINT, all in through [candy/art.py](candy/art.py), which [candy/sketch.py](candy/sketch.py)
imports for the `art` lines: two arrows on the spring bed pointing down the screen into the springs (hold
DOWN), a red liquorice twist down the lace's middle lane, hundreds and thousands on the landing and the
counter, icing drips under the cake tiers' front edges, and a glint on every jelly tile. Each is drawn to
REPEAT with the floor's checker, so it costs the blocks it makes unique: **+60 blocks, +960 bytes of the
binding size, 0 masks, +782 LZ4** for all five (the sprinkles 512 of it, the first to strike). The clock
study (three concepts, [candy/CLOCKS.md](candy/CLOCKS.md)) picked a **GUMBALL MACHINE** whose globe empties
down the course (+328 bytes, +2 masks); it ships when the lead lifts it into the tool, and the sketch names
it by itself then. With both the binding size is about 62,267, 2,757 under 65,024; masks 126 (128 with the
clock) of 256. The account, the pictures and what was left undone and why are
[candy/ART.md](candy/ART.md).
