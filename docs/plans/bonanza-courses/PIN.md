# COURSE "Pinball Palace" (PIN): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3): the prototype of [protos/pin.py](protos/README.md) fitted to
the engine. `apps/bonanza/courses/pin.bbc` says `guide` and passes, alone and under
`--strict`, every check a shipped course is held to (section 10). It is **NOT in the build**:
there is no `BZ_COURSES` entry and no pathway pad, which are a later step's work. `pin/sketch.py`
draws the sheet and writes the course (`--bbc --force`). `pin/measure.py` produces section 3's
numbers. **ART (2026-12-04)**: the song cut, the marquee gone, a JACKPOT sign on the backglass and a
LOCK insert, score-reel clocks studied and drawn but not yet in the tool (sections 16, 17; pin/ART.md,
pin/CLOCKS.md): still one part, LZ4 18,763 (62 under its class), the 8-byte identity form with the song 61,974
(3,050 under 65,024). Distances are in tiles and heights in units. A tile here is a SCREEN diamond: the
sheet's `(a, s)` is the cell whose top is `a` diamonds across and `s` half-diamonds down
(a = wx - wy, s = wx + wy - 20). A number marked MEASURED was run on the tool's model
(`bbcourse.Physics` and its camera). None was taken on an emulator or by a player. A number
marked PREDICTED is arithmetic.*

**The idea.** The course IS a pinball table, seen head-on like a real machine, and played
twice. The STEEL ball is fired up the plunger lane and makes one full pass of the table: the
arch, a top lane, the bumpers, the saucer, the flippers over the drain, the spinner, and the ramp
to the LOCK. The lock swallows the steel ball and serves a RUBBER one into the trough beside the
plunger, which is multiball told with one ball. Rubber is fired up the lane again. It waits for
the drop targets and Hops the one step steel could not climb, into the JACKPOT gallery under the
backglass.

| field | value |
|---|---|
| place | MEDIUM, protos/ORDER's third (`pin MEDIUM Pinball Palace`); the pathway's pad is the pathway step's |
| world | a pinball cabinet: a backglass and marquee across the head, the playfield's tiers stepping down to the flippers, the plunger lane on the right, the ramp and the lock on the left |
| ball | STEEL from the start; a `pad rubber` in the trough the lock serves into |
| finishes | ONE: the JACKPOT cup (exit 0) in the gallery. A `branch BONUS` takes the extra ball in the middle top lane on the rubber pass |
| families | `boost gate life magnet pickups rotor seesaw spike tube`, all resident |
| new to the pathway | a course laid SQUARE to the screen (`box`, SPEC.md 142.24.4) as its whole layout; the TELEPORT as a plunger, a saucer and a lock (142.59); a ball swap in the middle of a run that the run is about |
| target time | `target 90`, `limit 99`. MEASURED on the model: the route demo **55.4 s** (3,025 steps), steel and then rubber, no fall, 2 Hops; the BONUS run 58.5 s (3,216 steps) |
| palette | 1 |
| clocks | 3: at the plunger's foot (the start), at the foot of the ramp, in the gallery beside the cup |
| song | `music pinball` (`apps/bonanza/music/pinball.bmu`, the SONG stage's; section 9 is its brief) |
| the one new idea | **the second ball is the reward for the first**: steel cannot reach the jackpot, and the lock that ends its pass hands over the ball that can |
| picture | 768 x 648 px (`width 96`, `origin 336`). ONE part, 54,722 bytes with the song (the art stage's); its 8-byte identity form with the song 61,974 |

![the course as built: the engine's own picture, the route demo in red](pin/map.png)

![the sheet: the sketch's plan, the route and the beats](pin/sheet.png)

## 1. The course, section by section

```
        [ B A C K G L A S S  /  M A R Q U E E ]
   lock   [   the JACKPOT gallery: cup, two lamps  ]  arch
 housing   ---lip---  ^drop targets^ ---lip---      housing
  LOCK <-- landing        the ARCH band  <------------ kicker
   |  ramp     [top lane][top lane][top lane]          |
   |  (two   ring plate  EXTRA BALL  hourglass         |  plunger
   |  flights)   bumper   bumper   bumper              |  lane
   |  boosts        [ SAUCER ]-> sand, plus plate      |  (boosts)
 spinner              (bumpers' tier)                  | TROUGH
 gates ring/plus  slingshots    right inlane, flag 0   | (rubber pad, flag 1)
 left inlane     [L flipper] post [R flipper]          | PLUNGER
                   magnet  -- the DRAIN --  magnet     | start, clock
```

| | section | what it does | why |
|---|---|---|---|
| P | **the plunger** | the start at the lane's foot, a clock beside it. A `teleport launch` one tile up fires the ball up the lane; four boosts in the lane carry it on, and the lane's top corner turns it left onto the arch band | the first thing a pinball does. The launch alone carries steel to (10, 30) in 1.16 s, and rubber, which bounces, comes down on the band itself after 4.6 s (MEASURED) |
| A | **the arch band** | a floor across the head of the table at 6.5 units, under the gallery's lip | the way round the top, and on the rubber pass the place to wait for the drop targets |
| T | **the top lanes** | three lanes, 1 diamond wide, half a unit below the band, between dividers. Each lane's mouth is a half-unit SLOPE, one screen line deep, so a ball turns in off the band without leaving the ground. Left: the RING plate (the first LOCK light). Middle: an EXTRA BALL (`life once`). Right: an HOURGLASS | the top lanes of a real table. The ring plate is on the route; the other two are the branch's and the player's |
| B | **the bumpers** | three bumpers in a triangle on the bumpers' tier (5.5), magnets on the two posts beside them | the bumpers' chaos. The magnets tug steel and leave rubber alone |
| S | **the saucer** | a pit in the middle of the tier with a `teleport launch` in it: it kicks the ball out to the right onto a 2 x 2 diamond of SAND, beside the PLUS plate (the second LOCK light) | a saucer that kicks out. Every ball dropped in from above lands on the sand and comes to rest one tile from the plate, at every phase (MEASURED) |
| R | **the right inlane** | down from the plate past FLAG 0 (steel) to the right flipper's head | the flag stands before the drain |
| F | **the flippers** | two timed SEE-SAWS (period 128, level for 52 steps of each half), along y on the right and along x on the left, half a period apart; a post between their tips over the DRAIN; a MAGNET at each flipper's head (range 4) | **the precision element**. Each flipper droops towards the post and then comes level. Cross on the level. The magnets are the magna-save: they pull steel back up out of the drain and do nothing for rubber |
| G | **the left inlane and the gates** | the RING gate, then the PLUS gate, across the left inlane. Both are open once both lights are lit | the lock is lit by the two lights |
| W | **the spinner** | a windmill in the rail at the inlane's top: it throws the ball onto the ramp's foot | the spinner, as a rotor |
| M | **the ramp** | two 1-unit flights up the table's left side (4.5 to 5.5 to 6.5), three boosts on it, a clock at its foot | the ramp. The boosts are what carry steel up it |
| L | **the LOCK** | at the ramp's top: a `teleport keep` into the TROUGH beside the plunger lane, a step 1 unit up that steel can never roll into. The trough holds the `pad rubber` and FLAG 1 (rubber) | multiball: the lock swallows the steel ball and serves a rubber one. The flag is on the trough, where steel never goes, because a flag respawns with ITS ball and not with the ball that touched it |
| 2 | **the second ball** | rubber drops from the trough into the plunger lane and is fired again | the second pass is short: plunger, arch band, jackpot |
| J | **the JACKPOT** | the gallery, 1 unit above the band, behind a kerb with ONE gap in front of the CUP. The gap is a NOTCH: one whole cell at the band's height, cut into the kerb. Three POP-UP SPIKES (the drop targets, period 64, up 32) on the band below it. Two bumpers as the gallery's lamps | the finale. Rubber Hops over the targets with its "and again" and bounces off the notch's floor up into the gallery. A Hop alone never gets there, and steel never does: its Hop reaches 0.30 units (MEASURED, section 3) |

### The table, in order

| | the player... | and now... |
|---|---|---|
| 1 | fires the plunger | is on the arch band, the table below |
| 2 | rolls down the left top lane over the ring | has the first light |
| 3 | drops into the saucer | is kicked onto the sand by the plus plate, and has the second light |
| 4 | goes down the right inlane past flag 0 | is at the flippers |
| 5 | crosses the two flippers on the level | is in the left inlane; both gates are open |
| 6 | rides the spinner and the ramp to the lock | is a rubber ball in the trough |
| 7 | fires the plunger again | is on the band under the gallery |
| 8 | waits by the drop targets, then Hops with "and again" as it reaches them | bounces off the notch into the cup |
| (b) | at 7, goes down the MIDDLE top lane first | has an extra ball, and goes back up to the gap |

## 2. Flags, clocks and the camera

- **Flags (2)**. A flag stands just before what can kill (G20), on a tile every ball crosses:

  | | cell | sheet (a, s) | ball | where | before |
  |---|---|---|---|---|---|
  | 0 | (34, 28) | (6, 42) | steel | the right inlane, before the flipper | the flippers and the drain |
  | 1 | (38, 26) | (12, 44) | rubber | the TROUGH's lower end, past the pad, where the served ball rolls out | the second launch and the drop targets |

  Flag 1 is the reason the trough exists. A checkpoint respawns the ball it names, so a rubber
  flag anywhere steel can reach would make a steel ball that touches it respawn as rubber. Steel
  never enters the trough, because the trough is 1 unit up and steel climbs half a unit.
- **Clocks (3)**:

  | | cell | sheet (a, s) | where |
  |---|---|---|---|
  | start | (43, 29) | (14, 52) | its own tile at the plunger's foot |
  | ramp | (24, 32) | (-8, 36) | its own tile in the ramp's RIGHT rail, at the ramp's foot |
  | gallery | (18, 10) | (8, 8) | in the gallery, beside the cup |

  `finish_clock_rule` and `finish_reach_rule` pass (section 10).
- **The camera**. The table is 768 px wide and 664 high. It is two windows across on either
  card, and its tiers are a little over two windows tall. The route demo scrolls down the table
  on the steel pass, back up the plunger lane, and up again on the rubber pass. Section 10 gives
  the visibility figures and `--pans`.

## 3. What was MEASURED on the model

`python3 docs/plans/bonanza-courses/pin/measure.py` runs these on `bbcourse.Physics` with the
course compiled for physics alone (no route search, no NO TRAP). The section names are the
`--only` names. "The arrows" means the autopilot's own arrows (Physics.auto, SPEC.md 142.6)
along a short list of way cells, with NO waiting: the planner waits before timed elements, and
these runs do not.

| section | MEASURED |
|---|---|
| `hop` | Hop from rest on the band: steel **0.30** units, and 0.30 with its "and again"; rubber **0.71**, and **1.16** with "and again". `BZ_CLIMB` is half a unit. So the gallery's 1-unit step and the trough's are rubber-only, and so is the ramp's step for any ball without the boosts |
| `launch` | the plunger, from rest, the arrows up the lane: steel on the band at (7, 17) after **6.7 s**; rubber on the band at (0, 16) after **5.5 s**. The launch alone, with no key: steel is in the air 1.16 s and first comes down in the lane at (10, 30), where the boosts take it; rubber is in the air (bouncing) 4.64 s and first comes down at (1, 17), on the band |
| `saucer` | from rest two tiles above it, the arrows into it, at 8 phases: in the tube **0.42 s**, for both balls. Steel comes down at (5, 35) and is at rest on the sand at (6, 36) five seconds later, 8 of 8. Rubber comes down at (6, 36) and is at rest at (7, 37), 8 of 8. Both are one tile from the plus plate |
| `flippers` | from rest on flag 0, the arrows across the five way cells of the crossing, from each of 32 phases of 128 with no wait: **steel crosses from 6** (phases 80 and 88 - 104) in 8.1 - 9.2 s and falls from 20; **rubber crosses from 28** in 6.3 - 8.0 s (median 6.7) and falls from 4. Steel is heavy on a tilting plate: it has to set off at the right moment, which the planner does (the route demo crosses) |
| `magnets` | the magna-save: a ball at rest on the right flipper's head, at (5, 49) and (4, 50), one arrow towards the drain held 1.5 s, from 8 phases with 3 arrows: **steel is held 32 times of 48** and falls 16; **rubber is held 9 times of 48** and falls 39 |
| `ramp` | from the ring gate's tile with both lights lit, the arrows up the spinner, the ramp and the lock: steel is a RUBBER ball in the trough at (13, 43) after **11.1 s**. With the ring light alone, steel stays at the shut plus gate at (-6, 46) |
| `lock` | from rest two tiles before it: in the tube **2.15 s** (steel and rubber alike); out at (14, 42), the trough; 2 s later at rest at (13, 43) as RUBBER, flag 1 touched. The tube is drawn (section 10, visibility) |
| `gap` | **the drop targets**: from rest on the band at (0, 18), the arrows up into the notch, from 32 phases of the targets' 64: steel gets into the notch from all 32 and is never popped (steel rolls over spikes), and then cannot climb on; rubber gets in from 7 (phases 48 - 60) and is popped from 25. From rest in the middle top lane at (0, 22): rubber gets in from 7 (34 - 46), popped 25. Steel cannot climb out of the lane up its mouth's slope from rest, and needs a run-up (NO TRAP passes). **The cup**: from rest at (0, 18), the arrows up and a Hop pressed as the ball's centre crosses a screen line, from 32 phases: **steel never reaches the cup**. **Rubber with a Hop alone never does.** Rubber with the Hop and its "and again" (pressed 2, 6 or 12 steps later, all three alike) does, from **11 of 32 phases** (58 - 14 of 64) Hopping at line 16.5 and 10 at line 16.0, and from none at 17.0 or 17.5. It Hops over the targets, comes down on the notch, and rubber's bounce off the notch carries it up into the gallery (in the route demo: 1.75 units up, to 8.25) |
| `held` | every arrow held 8 s from rest on every one of the **224** whole floor tiles, as steel and as rubber with both lights lit, from phases 0 and 64 (**7,168** runs): **1,322 falls**. Every one fell from the drain's rows (s 45 - 55: the slingshot tier's lower edge, the flippers, the post) or from the drop targets (rubber, at (0, 16) and (+-1, 15)). **Not one fall anywhere else on the table**: no arrow held in the plunger lane, on the arch, the lanes, the bumpers' tier, the ramp or in the gallery drops a ball. That is a pinball table: everything drains to the flippers |
| `exits` | see section 10: the route demo and the branch BONUS's run |

**What the measurements changed.** Nothing in the course moved because of this table: each
section confirmed what the refined course was built to do (section 11 is what the route runs
changed while it was being built). The measurements turned three of the prototype's guesses
into answers. The finale needs the "and again", not a plain Hop, and it is rubber's BOUNCE off
the notch that lifts it into the gallery. Steel needs timing on the
flippers and rubber hardly does. The magnets save steel two times in three and rubber one time
in five. Section 13 puts each of these to the owner as a question, with the one number that
would change it.

## 4. Balls, surfaces, lifts

- **Steel, then rubber** (G13). The switch is the course's story: the lock serves the rubber
  ball. Steel climbs half a unit and Hops 0.30, so every 1-unit step on the table is a wall to
  it: the trough, the gallery. Rubber Hops 1.16 with its "and again".
- **Surfaces**: the SAND under the saucer's kick-out, 4 tiles, where the kicked ball lands dead
  beside the plus plate.
- **Lifts**: the plunger, the saucer's kick-out and the spinner are launches. The ramp is
  climbed with three boosts. The lock is a tube.

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the flippers | two plates tilting towards a post over the drain, half a period apart; a magnet at each head | (1) cross when the plate you are on is level (52 of each 64 steps); (2) if steel slips, hold away from the drain: the magnet holds steel 2 times in 3; (3) a fall puts the ball back on flag 0, three tiles up the inlane |
| the drop targets | three spikes across the band under the gallery's one gap, up half the time | wait on the band below them; set off and Hop with "and again" as the ball reaches them. Rubber bounces off the notch into the gallery. Rubber only: steel cannot climb the step at all |
| the gates | the ring and plus gates across the left inlane, the same glyphs on the two plates up the table | roll over both plates. The route passes both on its way, and the saucer drops you beside the second |

## 6. The place on the curve (CD2)

MEDIUM, as protos/ORDER has it. No one element is hard: the flippers are wide and slow, the
magnets save steel, and the jackpot's window is about a third of the targets' period. What it asks for first
is a long plan, played through a ball swap: one pass of the table to light the lock, and a
second ball that can do what the first could not.

- **The one new demand**: the course changes the ball under the player, and the second ball
  is the one that finishes.
- **Help given**: a flag before the drain; magnets that save steel; a saucer that lands the ball
  dead beside the plate it needs; the gates on the only way to the lock; the rubber flag on the
  trough, so a fall on the second pass costs one launch.
- **Help a later course can remove** (G21): the magnets; the sand; one flipper instead of two;
  a lock that needs three lights; spikes that are up more than half the time.

## 7. The pathway

Not wired: `path.bbc` and `BZ_COURSES` are a later step's. The course has ONE exit (exit 0,
the cup). The BONUS branch ends in the same cup and is an alternative way through, not an exit.

## 9. The art and music wishlist

### The song (for the music agent)

`music pinball` names `apps/bonanza/music/pinball.bmu`, which the SONG stage writes. The brief:

- **Mood**: a 1970s electro-mechanical pinball machine in an arcade: bright, busy, a little
  brash, and a little lonely when the ball drains.
- **Tempo**: brisk, about 130 - 140. A shuffle or a driving straight eighths, whichever the
  bank's patches carry better.
- **Motif**: a rising four-note "ding ding ding DING" (the score-reel chime), first on a bell
  or glockenspiel patch. The motif answers itself a step higher each time, like a score
  climbing.
- **Sections the course has**, in the order the route demo plays them: the launch and the
  bumpers (busy, percussive); the flippers (a tense, held two-bar figure); the ramp (a rising
  run); the lock (a short fanfare); the second ball (the motif again, a key up); the jackpot
  (a big chord and the chime, repeated).
- **Length**: the route demo is 55 s; a first clear PREDICTED at 70 - 90 s. A loop of 40 - 60 s.
- **Avoid**: anything that masks the bumpers' and the boosts' own sounds; a slow intro (the
  plunger fires in the first second).

### The art (for the art agent)

What the course draws today is the engine's own: plain tiles, the families' default arts,
palette 1. What would make it read as a pinball machine at a glance, in order of value:

1. **The backglass** (the wall box across the head, 26 x 4 diamonds, and its marquee): a
   painted backglass. Its picture is the course's title card: a palace with a pinball for a
   dome, and "PINBALL PALACE" across the marquee. Two cards: a CGA four-colour version and a
   Hercules one in dither.
2. **The flippers' plates**: the see-saw's default art is a plank. A flipper art, a rounded
   bat with a pivot cap at the outer end, would make the precision element read at once.
3. **The drop targets**: the popspikes' art is spikes. Three upright rectangular targets
   would say "drop target", and nothing on the table would then look like it kills.
4. **The bumpers**: mushroom caps with a ring.
5. **The lock's mouth and the trough**: a lit "LOCK" insert on the floor before the teleport,
   and a ball-trough look (a rail and a curved end) for the trough.
6. **Floor inserts**: arrows on the ramp and in the plunger lane over the boosts; a lit insert
   under each LOCK light (the plates).
7. **Clocks**: a score-reel digit art (white on black) for the three clocks.

The part has **30 masks** and **9,933 bytes** to spare (226 of 256, 55,091 of 65,024). *(The art stage: the
binding figure is the 8-byte identity form with the song, SPEC.md 142.30.4.1: 62,299 here, 2,725 to spare.)*
**The LZ4 budget is nearly spent: 130 bytes to spare** (18,695 of the 90 s class's 18,825, with the song).
The SONG stage's `pin/SONG.md` lists three cuts in the song that would give bytes back.
The budget is reported and never refused (SPEC.md 142.27.5), but art will take the course
over its class. The art step should weigh each piece against that, and `target` is the
owner's lever if the class should move.

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `reel0` - `reel2` with `ink white`;
pin/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **54,354** bytes in RAM (RECB 4, the song in); the
**8-byte form 59,610 + the song's 1,994 stored = 61,604, 3,420 under 65,024** (the binding figure; 61,964 with
the stock crystal); 782 blocks, **213** masks, 1,942 records; LZ4 **18,758** with the song (67 under 18,825);
`--strict` rc 0, no warning; the route demo 3,025 steps (55.38 s), steel, COMPLETE; the BONUS run (`measure.py
--bonus`) regenerated; `--guide` over both logs: G1 55.0 / 58.5 s, G3 8 / 9 flights 0 panned, G9, G10, G11 no
clock touched, G12 10.1 / 12.6 s CGA and 10.1 / 12.5 s Hercules. Visibility: 0 of 9 marks below, 0 hidden
stretches over 0.5 s on the route, the route demo and the BONUS run.

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR pin.bbc --strict`, alone: 6 - 17 min on this loaded machine) | passes under `--strict`; no warning, nothing `accept`ed |
| the part (the ART stage's numbers) | ONE part, **54,722 bytes** with the song: map 15,552, 789 blocks, 1,938 occluder records, **226 masks** of 256 (no `masks banded`, no `noocclude`), grid 8,664, props 5,706. Its 8-byte identity form with the song (the one that binds, SPEC.md 142.30.4.1) **61,974, 3,050 under 65,024** (the refine's: 55,091 and 62,299) |
| the course budget (reported, never refused: SPEC.md 142.27.5) | LZ4 **18,763** against the 90 s class's 18,825: under its class by **62**, with the song and the art (the refine's: 18,695) |
| the occluder pass | at most 6 records in a block, 33,620 clocks (bound 50,050), 65 in a block row (128); the windmill's must-draw frame 23,510 clocks |
| NO TRAP | passes, from the start and from both flags with the channels remembered (the compile's own check under `--strict`) |
| `finish_reach_rule`, `finish_clock_rule` | pass (the compile under `--strict`) |
| G9, G10 | the start sees clock 0; 3 clocks, no two in one window |
| visibility | 0 of 9 marks below; **0 hidden stretches over 0.5 s** on the route AND on both RECORDED runs (the route demo's and the BONUS log: `pin/art.py --check --log`, the art stage); the DITHER MAP on both logs, both cards, taps 8, 15, 25: 0 reverse. The three tubes' mouths, the pad, the cup and its pin are all 100% seen. Over the route's 3,600-step window the ball is over half hidden on 163 steps, wholly hidden on 44, and in a tube on 24 |
| the route demo | **3,025 steps (55.38 s)**, steel then rubber, COMPLETE, exit 0, 0 falls, 0 returns, **2 Hops**, 1 boost, 742 bytes, 363 runs |
| the branch BONUS's run (the tool's search over its way points; `pin/measure.py --bonus DIR` writes `BZDPIN-BONUS.BIN`) | **3,216 steps (58.5 s)**, exit 0 (the cup, the only exit), 0 falls, 2 Hops, 2 flags; its way points cross the extra ball's cell |
| `--guide --log BZDPIN.BIN --log BZDPIN-BONUS.BIN`, both cards | **passes** (re-run with the art). G1: 55.0 s and 58.5 s. G3: 8 and 9 flights, **0 panned**, on both cards. G11: **no clock touched**. G12: longest with no clock in view 10.1 s / 12.6 s on the CGA and 10.1 s / 12.5 s on the Hercules (the refine's: 10.4 / 10.3 and 9.8 / 9.6: the marquee's removal moved the picture's top) |
| `--selfcheck` with this course alone, `--only`, two batches, `--jobs 2` (the whole run does not finish on this machine) | **batch A**, 22 sections (`courses gaps routes clockvis flags hud demos4 inc compact dither budget clockrule av guard kit width blocks camstop reachpath gate spike tilt`), on the file before flag 1 moved: **268 ok**, 9 FAIL. Eight are the one-course list's, as KEEP.md section 10 says: an AUTHOR course, the lift's slab, TRIAL's and MOON's clock controls (three 8R items), the pathway's ROLL, MILL's two `stop`s. The ninth was PIN's: `courses` item 3, the lock's OUT cell read as a hole because flag 1 stood on it; flag 1 moved (section 11). **Batch B**, 11 sections (`grammar courses split splitphys launch flags magnet boost tiltbase tlocc teleport`), on the file as it stands: **389 ok, 0 FAIL**. Not run: `path`, `pool`, `clockocc`, `clockdig` (they need FIRST, HOP and ROLL in the list and end the run), and the other heavy sections (`determinism hopplan airsafe art` and the rest of the 69). **With the art** (the art stage, `--jobs 1`): `courses clockvis clockrule art`, **43 ok, 3 FAIL**, all three the one-course list's 8R items naming TRIAL and MOON (the retired re-stamp's shipped demos, TRIAL's and MOON's clock controls), as bay's and KEEP's art steps recorded |
| `--camcheck`, the 13 shipped and 9 test courses with PIN in the list (`flock`ed, `--jobs 1`) | **NOT COMPLETED**: the run was killed (exit 137, SIGKILL: the box's memory, by the lead's account of earlier runs) after about 25 minutes of work, with nothing printed. To be run by the lead's pass |
| the hold-every-arrow sweep (`measure.py --only held`) | 7,168 runs, every fall in the drain or on the drop targets (section 3) |

**Not run here, named for the pass that wires the course in** (they are emulator or soak rows):
`bonanzacourse` (the whole selfcheck with PIN in `BZ_COURSES`), `bonanzaphyshost` (its poisoned
plays and the families' hosts), `bonanzaexit`, `bonanzapath`, `bonanzaring`, `bonanzaperf` (the
frame with both flippers tilting and the windmill turning), `bonanzagame`. No emulator was
booted for this step.

## 11. What refinement changed, and why

*The prototype is commit `edadf0e7`'s `protos/pin.py` / `protos/pin.bbc`. What a player would
notice:*

| | the prototype | as refined | why |
|---|---|---|---|
| **the layout** | screen-square `box`es; the sheet said most route cells were split and suggested the world grid | the same boxes, every way, prop, pad, flag and clock moved onto a WHOLE cell | both layouts were tried with `bbedjob picture` (`pin/grid_trial.py`, `pin/grid-trial.png`). The grid lost the head-on look that makes it a pinball table, and only 7 of the prototype's 59 ways were actually on split cells. A 1-diamond lane has whole cells down its middle column only, and the ways now sit there. `sketch.py`'s `write_bbc` refuses a way on a split cell |
| **the second ball** | the lock (`teleport keep 14 22 to 15 21`) served rubber onto the lock's own landing, with the pad beside it | the lock (`teleport keep`) serves rubber into a TROUGH 1 unit up beside the plunger lane; rubber drops into the lane and is fired again | a real table's multiball. It replaces a long second trip up the ramp with a short second pass, and it puts the rubber flag where steel can never touch it |
| **the ramp** | two 2-unit flights (9.5 to 7.5 to 5.5), each over 4 s-lines | two 1-unit flights (4.5 to 5.5 to 6.5) over 2 s-lines each, flat between, the landing at the band's height (6.5); three boosts | steel stalled on the climb in the first route runs. A whole tier lower means the ramp no longer has to lift the ball above the band |
| **the flippers** | period 256, level 16 steps of each half, both resting `+`, pivot 4; no way on them | period 128, level 52, the left resting `-` with seed 32 (half a period apart), pivot 5, level with the post; ways on the right flipper's head, on the post and on the left flipper's head | the planner stalled at the flippers while the ways skipped the see-saw cells. A level window of 16 in 128 left almost nothing to cross on |
| **the drop targets** | four popspikes in a row, period 128, seeds 0 - 48 (a wave) | three popspikes, period 64, up 32, all in phase, on the band under the ONE gap in the gallery's kerb (in front of the cup) | the gallery got a kerb with one gap; the targets guard only that gap, and they are down half the time |
| **the ramp's clock** | in the ramp's LEFT rail, at (-12, 36) | in its RIGHT rail, at (-8, 36) | `--guide` refused G11: the boost at the ramp's foot (face -x) pushes the ball towards the left rail, and the route demo's footprint met the clock's cell on 5 steps. On the right rail no run touches it (MEASURED) |
| **the top lanes' mouths** | a half-unit step down from the band into each lane | a half-unit SLOPE one screen line deep (`ramp s` over the lower half of the band's last row of cells) | `--guide` refused G3 on the Hercules: the route demo's ball was in the air for 8 frames dropping into the left lane while the camera panned 4 columns. Levelling the lanes with the band cured G3, but then steel left at flag 0 with no light lit could not climb back to the ring (the tier to the lanes became a whole unit), and `--strict`'s NO TRAP refused it. The slope keeps every step between the flippers and the band at half a unit, and the ball never leaves the ground at the mouth |
| **the gap in the lip** | a split cell (half band, half gallery) | a whole NOTCH cell at the band's height | the route search crashed in `_plan_stands` on the BONUS branch: it chose the split cell before the drop targets as a place to stand (`bbcourse.py` line 29897 accepts any cell in `c.tiles`, and a `Split` has no `z0` for `_way_point`). A tool bug, worked round in the sketch; reported in the refine report |
| **flag 1** | (the prototype's flag 1 stood beside the lock's landing) | on the trough's lower end, one tile past the pad, not on the lock's OUT cell | `--selfcheck` (`courses`, item 3) refused a flag on a tube's OUT: its ink made the OUT read as a hole |
| **the route demo** | not measured here on the prototype | **COMPLETE in 55.4 s**; the BONUS run 58.5 s | the above |
| **heights** | (not checked here on the prototype) | the cabinet's right side, the lock housing and the left rail one unit proud of the floors beside them; the start clock's own tile half a unit down | `--strict` refuses "wall not above any floor beside it", and these four were what it named as the refined layout went in |

## 12. The prototype's risks, each one's outcome

| | risk | outcome |
|---|---|---|
| R1 | split cells under the route on a screen-square layout | **closed**: every way on a whole cell, refused by the sketch otherwise; the compiler refuses a prop on a split cell |
| R2 | the plunger and the saucer launches unmeasured | **measured** (section 3): the plunger lands steel in its lane and rubber on the band; the saucer lands every ball on its sand, 8 of 8 phases |
| R3 | the boost chain | **measured** as part of `launch` and `ramp`: steel reaches the band in 6.7 s and the trough in 11.1 s |
| R4 | flipper timing | **measured**: steel needs timing (6 of 32 phases blind), rubber barely does (28 of 32) |
| R5 | magnet strengths | **measured**: the right flipper's magnet holds steel 32 of 48, rubber 9 of 48 |
| R6 | the drop targets and the gates do not show in a still picture | the route demo shows both moving; the gates are drawn shut and open by their art. Left to the owner's playtest (section 13) |
| R7 | a 1-unit step steel must not climb | **measured**: steel's best Hop is 0.30 units; it never reaches the cup or the trough from any phase |
| R8 | the lock's tube hides the ball | the tube is 2.15 s, and the compile's visibility check finds 0 hidden stretches over 0.5 s |

## 13. For the owner's playtest

*What only play can settle. Each is one number or one statement in `pin/sketch.py`.*

1. **The length**: 55.4 s on the route demo. That is over the 30 - 40 s the guide aims at and
   inside the owner's "~50-60 s for the autopilot". The levers, if it should be shorter: the
   flippers' wait (about 6 - 7 s of the demo) and the drop targets' wait.
2. **The flippers.** Steel crosses blind from 6 of 32 phases. Is "go when it is level" readable
   from a plank's tilt? A flipper art (section 9) is the cure if not. `flat 52`, `period 128`.
3. **The finale.** Rubber needs the Hop AND its "and again", late, with the targets down. Is
   that the right last demand for a MEDIUM course? A half-unit lower gallery would let a single
   Hop in, but it would also let steel climb it.
4. **The ball swap.** Does a first player understand that the lock gave them a different ball?
   The trough's flag and pad are in view as it happens.
5. **The extra ball** in the middle top lane: worth the detour (the BONUS branch)?
6. **The magnets near the bumpers**: they tug steel off its line on the way to the saucer. Fun,
   or a nuisance?
7. **The first clear**: 70 - 90 s is PREDICTED.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/pin/sketch.py                  # pin/sheet.png (and build/bzproto/pin/)
python3 docs/plans/bonanza-courses/pin/sketch.py --bbc --force    # apps/bonanza/courses/pin.bbc
python3 tools/bbcourse.py -o DIR apps/bonanza/courses/pin.bbc --strict   # alone: about 7 min; DIR/BZDPIN.BIN is the route demo
python3 docs/plans/bonanza-courses/pin/measure.py --bonus DIR     # DIR/BZDPIN-BONUS.BIN: the branch BONUS's run
python3 tools/bbcourse.py --guide apps/bonanza/courses/pin.bbc --log DIR/BZDPIN.BIN --log DIR/BZDPIN-BONUS.BIN
python3 tools/bbmap.py apps/bonanza/courses/pin.bbc -o docs/plans/bonanza-courses/pin/map.png --log DIR/BZDPIN.BIN
python3 docs/plans/bonanza-courses/pin/measure.py                 # section 3's numbers, on the model
python3 docs/plans/bonanza-courses/pin/grid_trial.py              # the world-grid trial (pin/grid-trial.png), kept as evidence
python3 docs/plans/bonanza-courses/pin/art.py --check --camera --dither --log DIR/BZDPIN.BIN --log DIR/BZDPIN-BONUS.BIN --png docs/plans/bonanza-courses/pin
                                                                   # the art: sizes, guide run checks, visibility on the recorded runs, pictures
python3 docs/plans/bonanza-courses/pin/clocks/sheet.py reel pop     # the clock study (pin/CLOCKS.md)
python3 tools/bbcourse.py --selfcheck --jobs 1 --only courses,clockrule,clockvis,art apps/bonanza/courses/pin.bbc
```

`../protos/protokit.py` (on `../penkit.py`) is the pen. The route demo is the tool's own (the
autopilot on the course's `way` points). The BONUS run is the tool's search over the
`branch BONUS` way points; nothing ships it, and `--guide` reads it as a log.

## 16. The song

[pin/SONG.md](pin/SONG.md): `pinball.bmu`, E mixolydian at 136.5 BPM, a 28-bar loop of 49.2 s; the score
reel's chime climbing a step a bar, a section for each set piece in the route's order, a lonely drain bar on the
music box. The ART stage cut it from 2,299 to 1,994 bytes (the second ball's chord stabs and drums, the intro's
volume ramp, two repeated patterns) without changing a lead or bass note. Nobody has heard it.

## 17. The art

[pin/ART.md](pin/ART.md) and [pin/CLOCKS.md](pin/CLOCKS.md). The room was 130 LZ4, so the step was a size pass
first: the song's cuts (about 95 LZ4), the MARQUEE (decoration) gone; `noocclude` bought nothing here (no ball
position is outside the walled cabinet) and a narrower picture failed G3 on the Hercules, so neither is in. The
art is paint, no mask: a **JACKPOT** sign on the backglass's face over the cup and a **LOCK** lamp insert beside
the lock. The clocks are SCORE-REEL backboxes (white digits on a black reel window, the ball-in-play lamps going
out three, two, one), drawn and priced in `pin/clocks/frames.py` and cheaper than the crystal (-13 masks, -366
RAM, -12 LZ4); the course names the stock crystal until the lead's pass adds `reel0` - `reel2` to the tool,
and `sketch.py` then names them by itself. With the art: LZ4 18,763 (62 under the class), the 8-byte identity
form with the song 61,974 (3,050 under). The lead's target of 18,300 does not fit without cutting a set
piece; ART.md section 4 ranks what was left out.
