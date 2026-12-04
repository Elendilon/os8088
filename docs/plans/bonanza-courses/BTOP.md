# COURSE BTOP, "The Big Top": design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3), from the prototype of the same day
([protos/README.md](protos/README.md) row 2, `protos/btop.bbc`).
`apps/bonanza/courses/btop.bbc` says `guide` and passes every check a shipped course is
held to (section 10). It is **in no build**: no `BZ_COURSES` entry and no pathway pad.
`btop/sketch.py` draws the pictures and writes the course (`--bbc --force`); `btop/measure.py`
makes section 3's numbers and writes the branches' logs (`--runs DIR`). Distances are tiles
and heights are units; the cells are the engine's own. A number marked MEASURED was run on
the tool's model (`bbcourse.Physics` and its camera), never on an emulator and never by a
player; one marked PREDICTED is arithmetic. Section 11 is what refinement changed and why,
section 12 each risk's outcome, section 13 the owner's playtest list.*

*ART (2026-12-04, section 17): three pieces of paint (a steel and a rubber ball at their wires' mouths,
bunting round the centre ring) and a clock study whose pick, a circus BASS DRUM whose drumroll builds down the
programme, waits on the tool (`btop/CLOCKS.md`, "Tool support"). Until then the course's clocks are the tool's
own `ball` - on this palette a red-and-white circus ball - in place of the crystal. With the art: ONE part
**56,687** bytes, **230** masks, LZ4 **18,232** with the song (593 under 18,825); with the drum installed about
56,807, **224** masks, LZ4 about 18,358. The route demo, both branch runs and `--guide` are unchanged.*

**The idea.** A circus, its programme of acts laid round the centre ring. Fired from a
cannon into the safety net, up the trampolines, over the teeterboard - and then the
signature act, **the TIGHTROPE: three ways over one gap, side by side, one for each ball.**
Steel walks the HIGH WIRE in a crosswind that blows the other two off it; rubber hops the
broken LOW WIRE, which steel cannot climb and glass cannot leave alive; glass walks the NET,
a membrane the other two fall through. Then down through the ring of fire, round on the
carousel, and up the helter-skelter into the centre ring.

| field | value |
|---|---|
| place | none yet: MEDIUM, a candidate for the pathway's middle (section 7) |
| world | a circus floating in the dark: `palette 2 ground 1` (red, white and cyan on blue) |
| balls | RUBBER at the start; the platform's two PADS make STEEL or GLASS for the tightrope, and the far platform's pad makes every ball rubber again for the ring |
| finishes | ONE: the cup in the centre ring (exit 0) |
| families | `archway pickups seesaw spike spring tube turntable wind`: eight `uses` |
| the one new idea | **three wires over one gap, each true for one ball and false for the other two** (MEASURED, section 3) |
| target time | `target 90`'s class, `limit 99`, `medals 60 75`. MEASURED on the model: the route demo **44.2 s** (2,416 steps); the STEEL branch's run 57.1 s, the LOW branch's 44.4 s (section 3) |
| clocks | 4: the cannon, the top stage, the high platform, the centre ring. Frame `ball` now; the pick `drum0` - `drum3` once the tool has them ([btop/CLOCKS.md](btop/CLOCKS.md)) |
| song | **The Big Top** (`music bigtop`, section 16): a band-organ waltz in G major, 1,231 bytes |
| art | the wires' balls, the ring's bunting: paint, 446 bytes of LZ4, no mask ([btop/ART.md](btop/ART.md)) |
| picture | 960 x 600 px (`width 120`, `origin 464`). ONE part, **56,687** bytes, **230** masks, LZ4 **18,232** with its song and art (section 10) |

![the course as built: the engine's own picture, the route demo in red, the branches in cyan](btop/map.png)

![the plan](btop/plan.png)

![in the game's projection](btop/iso.png)

The branches' own runs, drawn the same way: [btop/map-steel.png](btop/map-steel.png),
[btop/map-low.png](btop/map-low.png).

## 1. The course, section by section

```
                    HIGH PLATFORM (steel pad, glass pad, flag 1)  <- TEETERBOARD <- top stage (clock)
  (clock) | | |                                                                        ^
          | | |   HIGH WIRE (wind)   LOW WIRE (two breaks)   NET (membrane)             | TRAMPOLINES, 4 mats
          v v v                                                                        |  (a staircase)
           FAR PLATFORM (rubber pad)                                         flag 0, the apron
              |                                                                        ^
           RING OF FIRE (3 hoops, 3 rows of pop-up spikes; flag 2)                SAFETY NET
              |                                                                        ^ (the cannon's flight)
           landing (flag 3) -> CAROUSEL -> ringside (flag 4) -> HELTER-SKELTER     CANNON (start, clock)
                                                                  |
                                         CENTRE RING (the drum, 4 bumpers, the cup; clock)
```

| | section | what it does | why |
|---|---|---|---|
| S | **the cannon** | the start at the back of a railed lane at z 2; a `tube launch` two tiles on fires the ball over the void | the first act, and nothing to do but watch: a cannon's flight is the one the camera may pan in (G3) |
| N | **the SAFETY NET** | 4 x 4 at z 4, a backdrop wall behind it, a lip rising a unit toward the cannon, railed but the apron's mouth | the ball comes down from 8 units and stays: the backdrop stops the bounce and the lip rolls it back in |
| A | **the apron** | one tile, flag 0 | the flag every ball touches before the first thing that can drop it |
| J | **the TRAMPOLINES** | four 3 x 2 mats of springs (576), each 3/4 unit above the last and a cell -x of it: a staircase up the screen | a climb in the air: every cell is a spring, so the ball steers between bounces and never stands. The staircase is G3's (section 11) |
| T | **the top stage** | 2 wide, 10 long at z 7, railed; its clock at the far end | rest after the climb, and the screen that shows the next act |
| W | **the TEETERBOARD** | a 2-cell weight see-saw between the stage and the platform's neck | the ball tips it and rolls off its far end, as a circus see-saw throws |
| P | **the HIGH PLATFORM** | 9 x 2 at z 7, flag 1 at its mouth; the STEEL pad at its far end, the GLASS pad at the net's mouth; the three wires leave its front edge side by side | the choice, in one screen: three ways, each with its own ball |
| 1 | **the HIGH WIRE** | 1 wide, 10 long, level, floating; a crosswind (`blower`, strength 10) blows -x its whole length, then a ramp down | steel's way: steel holds its line in the wind; rubber and glass are blown off |
| 2 | **the LOW WIRE** | 1 wide; a one-tile BREAK off the platform's edge, a span 3/4 unit up, a second break and a span 3/4 higher, then a 3.5-unit drop to the far platform | rubber's way: its Hop and "and again" climb a break; steel's Hop does not; glass climbs it but shatters on the drop |
| 3 | **the NET** | a membrane 1 wide, 11 long, at z 6, down a ramp from the glass pad | glass's way: a membrane is a floor to glass alone |
| F | **the far platform** | 9 x 2 at z 5, railed; the RUBBER pad where the net comes down | every ball is rubber again for the ring |
| R | **the RING OF FIRE** | one lane, 12 long, railed; three archway HOOPS, a row of POP-UP SPIKES after each, flag 2 at its mouth | a green wave: each row drops 32 steps after the last, the pair's pace; stand and wait, or go when the first drops |
| C | **the CAROUSEL** | a 2 x 2 turntable half floor, half port, between a one-lane way in and the ringside; flag 3 before it | a ride that turns: go when its floor half faces you |
| G | **the ringside** | one lane round the drum's foot, flag 4 on it | the run to the finale |
| H | **the HELTER-SKELTER** | a ramp up beside the drum (half a unit a tile) to a balcony at z 8, then a plank into the ring | the finale's climb |
| X | **the CENTRE RING** | a 5 x 5 drum at z 8, railed, four bumpers round the cup; the clock on a post beside it | exit 0, the bumpers the last act |

## 2. Flags, clocks and the camera

- **Flags (5, all rubber)**, each on a tile every ball crosses and before what can drop it:

  | | cell | where | before |
  |---|---|---|---|
  | 0 | (33, 18) | the apron | the trampolines |
  | 1 | (16, 7) | the high platform's mouth | the tightrope |
  | 2 | (16, 24) | the ring of fire's first tile | the spikes |
  | 3 | (17, 36) | the hoops' landing | the carousel |
  | 4 | (25, 36) | the ringside | the helter-skelter |

- **Clocks (4)**, each on a tile of its own off the way (`own_tile`):

  | | cell | z | where |
  |---|---|---|---|
  | 0 | (35, 30) | 2 | the cannon's lane, beside the start |
  | 1 | (31, 6) | 7 | the top stage's far end |
  | 2 | (8, 6) | 7 | the high platform's far corner, behind the steel pad |
  | 3 | (22, 26) | 10 | a post beside the centre ring |

  G9: the start's window holds clock 0. G10: no two clocks fit one CGA window. G11: no
  run touches a clock. G12: the longest stretch with no clock in view is section 10's.
- **The camera** (G3), MEASURED with `--guide` on the route demo and both branches' runs:
  **no flight pans on either card.** It took three changes (section 11): the trampolines
  became a staircase, the springboard went, and the low wire's breaks and the hoops moved.
  - **`origin 464`**: the origin moves the camera lattice's phase in 16 px steps. 432 is
    past the picture's 960 px width, and at 448 and 480 the climb and the low wire's hops
    pan on one card or the other (MEASURED during refinement; the prototype had 480).
  - **The lesson** (for every course with a jump): on the ground the camera trails at the
    edge of its window in the direction the ball has been going. A flight that leaves in
    that direction pans, whatever its length. A jump wants a run-up that came toward the
    screen's middle, or a flight that goes up or down the screen.

## 3. What was MEASURED on the model

*`btop/measure.py` on the course file as it stands. "An arrow" is one key (the ball moves
on the screen's diagonal); "the pair" is the two that move it along a tile axis. "A phase"
is a step of the timers' cycle; a play starts at 0.*

| act | what was measured | result |
|---|---|---|
| **the cannon** | the pair held from the start (36, 30) | apex **8.1 units** (65 px) over the lane; first grounded on the net at (36, 17) after **4.9 s**, and still there at 16.4 s: the net holds |
| **the trampolines**, a steering player (`m_tramp`: the pair -y, leaning -x by a lead in steps) | from mat 1 to the top stage | rubber **8.3 - 8.6 s** (leads 0, 8); steel **7.6 s** (leads 0, 8), 11.0 s at lead 32; a late lean (16 - 32) ends on or falls off mat 4. Glass SHATTERS on mat 1 at every lead |
| | from rest, nothing held | rubber and steel bounce **3.5 units** (28 px) and stay on mat 1; glass does not |
| | the pair from rest on mat 1, by where on it | -y: rubber 3.8 s and steel 3.3 s from x 30.1 - 30.5, FELL from 31.0 on; **-x -y: rubber 4.6 s, steel 5.0 s from x 30.1 - 31.5**, FELL from 32.0. The help: the -x half of mat 1 climbs with one held key |
| **the high wire** (wind, strength 10, -x) | the pair held; then 864 leans x 2 starting speeds | the pair: steel FELL at 2.3 s, rubber 0.8, glass 0.7. Leaning: **steel across on 496 of 1,728, the fastest 2.6 s**; rubber 0; glass 0 |
| **the net** (membrane) | the pair held from its first row | **glass across in 3.1 s**; rubber and steel FALL through in 0.4 s |
| **the low wire** (two breaks) | 960 lean-and-hop controllers from the high platform | **rubber across on 8**, the fastest 5.9 s; glass 0 (it climbs and SHATTERS on the 3.5-unit drop); steel 0 (its Hop does not climb a break). The controllers are crude: the tool's search crosses with rubber in 4 Hops, no fall (the LOW branch) |
| **the teeterboard** | the pair -x from rest at (24, 7) | to the neck in **2.0 s** (rubber, glass) and **2.6 s** (steel) |
| **the helter-skelter** | the pair -y from rest at (31, 36) | to the balcony in 2.9 s (rubber), 2.8 s (glass); steel stops on the ramp (no matter: every ball is rubber there) |
| **the ring of fire** | the pair from rest on flag 2, at 16 phases 8 steps apart | through all three rows from **7 of 16 phases** (0 - 48), in 2.7 s; from the rest the first row is up: wait, and go when it drops |
| **`held`**: every arrow from rest on every tile | 230 tiles x 3 balls x 8 keys x 2 phases = 11,040 runs, 8 s each | **no tile that no key leaves**. Most falls by last tile: (8, 9) 138, (22, 36) 130, (31, 10) 128 (the landing's open edge, section 11), (20, 7) 126, (15, 10) 124 (the net, for rubber and steel: by design) |
| **`soft`**: no softlock, the ball remembered | every (tile, ball) state reached from the start: 337 (rubber 164, steel 61, glass 112) | **the cup with no fall from 336**; the cup or a fall from all 337. The one: ((36, 25), rubber), the cannon's mouth, where the ball is in the tube's throw |
| **the route and the branches** (the tool's own search) | the full compile | route **2,416 steps (43.9 s)**, rubber > glass > rubber, 1 Hop; LOW 2,441 (44.4 s), rubber, 4 Hops; STEEL 3,139 (57.1 s), rubber > steel > rubber, 2 Hops; each the cup, 0 falls, 5 flags |
| **the demo's timeline** (`tl.py` on the route demo) | the first step at each place | on the net 4.2 s; flag 0 5.8; the top stage 14.3; the teeterboard 17.1; the high platform 18.9; on the net (glass) 20.9; the far platform 25.0; flag 2 26.5; past the last hoop 29.7; the carousel 32.6; the ringside 33.6; the helter-skelter 37.8; the balcony 40.8; **the cup 44.2** |

## 4. Balls, surfaces, lifts

- **Three balls, by pads** (G13): rubber from the start; steel or glass from the high
  platform's pads; rubber again from the far platform's pad, so the second half of the
  course is the same for every player.
- **Surfaces**: the MEMBRANE (the net, 11 tiles), a floor to glass alone. No sand, no ice.
- **Lifts**: the trampolines' springs (24 cells, 576 each, about 3.5 units) and the
  helter-skelter's ramp. The cannon is a tube.

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the trampolines | four mats in a staircase, springs on every cell | steer up the screen between bounces, a little -x: the pair -x -y held from rest climbs from most of mat 1 |
| the teeterboard | a plank on a pivot, low end at the stage | roll onto it and keep rolling |
| the high wire | one tile wide, the blower's gusts drawn along it | steel only, and steer: lean into the wind |
| the low wire | two breaks, each span higher than the last | rubber only: Hop at each lip, and again |
| the net | a mesh between two posts | glass only: roll straight down it |
| the ring of fire | three hoops, a row of spikes after each, dropping in turn | wait on flag 2 for the first row to drop, then roll |
| the carousel | half floor, half port, turning | go as the floor half comes round |

## 6. The place on the curve (CD2)

MEDIUM: three balls in one course, but each wire is the easy form of its ball's trick. The
new demand is to **read which way is whose** - the pads are at the mouths, and the wrong
ball on a wire fails at once and is put back on flag 1.

- **Help given**: the three wires side by side in one screen, the pads at their mouths, a
  flag before the choice and after it; a rubber pad where every wire comes down; the ring
  of fire's green wave.
- **Help a later course can remove** (G21): the wind's strength; a third break on the low
  wire; a membrane with a turn in it; spikes two rows deep.

## 7. The pathway

Not wired. BTOP is a MEDIUM with one exit: `pad <n> BTOP <wx> <wy>` and one `route ... exit
0` in `path.bbc`, and a `BZ_COURSES` entry, are a later step's (section 10 names the rows
that pass then).

## 9. The art and music wishlist

### The song (for the music agent)

*DONE (2026-12-04): `apps/bonanza/music/bigtop.bmu`, [btop/SONG.md](btop/SONG.md), section
16. What follows is the brief as it is now, for a second pass.*

- **Mood**: a circus band in a tent - brass and a band organ, showmanship, a drum roll
  before the big trick.
- **Feel**: a waltz or a galop, one beat a bar felt; sections that are acts.
- **The tightrope** is the course's middle and its hush: no beat, a sway.
- **Length**: on the route demo's 44.2 s the ball is on the net at 4 s, on the top stage
  at about 14, on the platform at about 19, on the far platform at about 25, past the hoops
  at about 30, on the carousel at about 33, up the helter-skelter from about 38 and in the cup at 44 (MEASURED, section 3). The song loops at 42.2 s.
- **On the PC speaker**: oom-pah-pah is the arrangement.

### The art (for the art agent)

- **Theme**: a big top. Red and white stripes, cyan for light and rigging, the dark of the
  tent all round.
- **Clocks**: a circus drum on a stand, the digits across its skin; or a ringmaster's top
  hat. Each of the four (section 2) stands on a tile of its own.
- **The three wires**: a STRIPED pole at each end of the high wire with the wind drawn as
  bunting blowing -x; the low wire's broken ends frayed; the net a mesh on two posts.
- **Signs and decals**: the three PADS drawn as the balls they make (a steel ball, a glass
  ball, a rubber ball); a sign at each wire's mouth with its ball on it - **the course's
  whole language**; sawdust on the far platform and the ringside; the hoops as rings of
  fire; the drum's top a circus ring.
- **The pathway icon** (32 x 24): a striped tent with a pennant.
- **Limits the art has to keep**: `origin 464` (section 2); the masks: **233 of 256**, 23
  to spare - a clock frame or a gate art is a solid thing; the budget: LZ4 17,753 against
  18,825, **1,072 bytes**; G10 for the clocks.
- *DONE (2026-12-04), section 17: the drum clock (pending the tool), the wires' balls, the bunting.
  Not done for the room: sawdust, the pads (props), the hoops (archways), a tent, the pathway icon.*

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `drum0` - `drum3` in place of the
interim `ball`; btop/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **56,799** bytes in RAM (RECB 4, the
song in); the **8-byte form 62,733 + the song's 1,231 stored = 63,964, 1,060 under 65,024** (the binding
figure, SPEC.md 141.30.4.1; with the stock crystal 63,972); 940 blocks, **224** masks, 1,928 records; LZ4
**18,358** (467 under 18,825); `--strict` rc 0, no warning; the route demo 2,416 steps (44.23 s), COMPLETE; the
branch runs regenerated (`measure.py --runs`): STEEL 3,139 steps (57.1 s), LOW 2,441 (44.4 s), each the cup, 0
falls; `--guide` over the three logs: G1 43.9 / 57.1 / 44.4 s, G3 4 / 7 / 7 flights 0 panned, G9, G10, G11 no
clock touched, G12 10.4 / 14.1 / 10.5 s CGA and 5.7 / 6.1 / 5.1 s Hercules. Visibility: 0 of 31 marks below,
the route 0 hidden stretches; the recorded runs' stretches in the ring of fire's lane are exactly those below
(route demo 0.59 and 0.79 s, STEEL 3.13, 0.79 and 0.79 s, LOW 0.59 and 0.75 s) and the same with the stock
crystal: the refine's, still open.

| check | result |
|---|---|
| the compile, `--strict` (`bbcourse.py -o DIR --strict`) | no refusal and no warning |
| the part | ONE part, **56,687** bytes of 65,024 (8,337 of headroom); 923 blocks, 1,927 records, **230 masks** of 256 (261 before the ghost dither). Refine, before the art and with crystal clocks: 56,223, 894 blocks, 233 masks. With the clock pick installed in-process (section 17): about 56,807, 940 blocks, **224 masks** |
| the size (`--sizes`, the course with its song) | **LZ4 18,232** against the 90 s class's 18,825: **593 under** (about 467 with the drum installed). LZB 14,956. Before the art 17,753; the art is 446 of the difference and the `ball` clocks 33. The song is 1,232 bytes stored. The first compile was 65,070 bytes and LZ4 22,576 (section 11) |
| the families | `archway pickups seesaw spike spring tube turntable wind`: eight `uses` |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the strict compile refuses otherwise) |
| G9, G10 | the start sees clock 0; 4 clocks, no two in one CGA window |
| visibility | 0 of 31 marks BELOW (the glass pad 87% seen, the tube's ends 70% and 72% against 50%); the autopilot's route: 0 hidden stretches over 0.5 s, over half hidden on 0 steps, wholly on 0. **The demo-LOG audit** (`visibility(c, demo=log)`, run at the art step) finds stretches in the ring of fire's lane, the ball behind its +x side at (17, 26) and (17, 33): route demo 0.59 and 0.79 s, STEEL 3.13 s (waiting at flag 2), 0.79 and 0.79 s, LOW 0.59 and 0.75 s - the SAME with crystal clocks and no art, so the refine's, not the art's; occluder work for the owner (section 13) |
| the route demo | 2,416 steps (**44.23 s**), rubber, COMPLETE, the cup, 0 falls, 0 returns, 1 Hop, 1,252 bytes; the balls rubber > glass > rubber |
| the STEEL branch's run (`measure.py --runs`) | 3,139 steps (57.1 s), the cup, 0 falls, 2 Hops, 5 of 5 flags; rubber > steel > rubber |
| the LOW branch's run | 2,441 steps (44.4 s), the cup, 0 falls, 4 Hops, 5 of 5 flags; rubber throughout |
| `--guide` over the three logs, CGA (re-run after the art, logs regenerated, and again with the drum installed: identical) | G1 43.9 s / 57.1 s / 44.4 s; **G3** 4, 7 and 7 flights, **0 panned**; G11 no clock touched; G12 10.4 / 14.1 / 10.5 s |
| `--guide`, Hercules | G3 0 panned on all three; G11 none touched; G12 5.7 / 6.1 / 5.1 s |
| `--selfcheck`, this course alone, in three `--only` batches, `--jobs 2`, 30 sections (`courses gaps routes clockvis flags hud demos4 inc compact dither budget clockrule`; `av guard kit width blocks camstop reachpath spike tilt turn wind arch`; `hopplan grammar airsafe launch props nohide`; `path`, `pool`, `clockocc` and `clockdig` left out: they raise on a one-course list) | **464 items green**. The 9 red are the list's, not the course's: each names a course a one-course list has not got (an AUTHOR course, a lift, a pre-clock demo, TRIAL's and MOON's clock controls (two items), the pathway's ROLL, MILL's two stops, and `hopplan` item 4, which skips the list's course 0 and so counts none) |
| `--selfcheck --only art,courses,clockrule,clockvis,palette,budget,blocks,dither`, after the art, BTOP alone, `-j 2` | **78 green, 4 red, all the list's**: the lift's slab sprite, the retired re-stamp's shipped demos, TRIAL's and MOON's clock controls (two) |
| `--camcheck`, the shipped and test courses with BTOP (the refine's; not re-run: the art moves no geometry, clock position or way) | **12 items green, 1 red, and the red is not BTOP's**: guarantees 1 - 3 over 74 runs (134,110 frames), the two-row check, every tube exit (36), the side check, MILL's ramp bottom, all seven controls red. The DITHER MAP is red on ONE sample of 1,905 at the 25-step tap (0 of 2,065 at 8, 0 of 2,018 at 15); the check does not name it, so it was run on BTOP's route demo alone (`cam_dither`, both cards, taps 8, 15 and 25): **0 of 63, 61 and 57 samples on the CGA and 0 of 63, 61 and 56 on the Hercules reverse**. The red sample is another course's (346 s, `--jobs 1`) | |

**Not run here, named for the pass that wires the course in** (they are emulator or soak
rows): `bonanzacourse` (the whole selfcheck with BTOP in `BZ_COURSES`), `bonanzaphyshost`
(its poisoned plays and the families' hosts: the wind, the springs, the see-saw, the pop-up
spikes, the turntable, the membrane), `bonanzaexit`, `bonanzapath`, `bonanzaring`,
`bonanzaperf` (the frame with the ring of fire's spikes, the carousel and the teeterboard
on screen) and `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

*The prototype is `protos/btop.bbc` (its README's row 2): width 120, `origin 480`, a demo of
48 s, branches STEEL, GLASS and LEAP. Its weak points, in its own words: "the three wires are
not a strict lock: glass can probably hop the low wire. Few rails for a MEDIUM". The commits
are `f635d8cb` to this one.*

| | the prototype | as refined | why |
|---|---|---|---|
| **the low wire** | a wire with a breeze, glass might hop it | two one-tile BREAKS climbing 3/4 unit each, then a 3.5-unit drop to the far platform; no breeze | THE STRICT LOCK. Rubber's Hop and "and again" climb a break; steel's Hop does not; glass climbs it and SHATTERS on the drop (MEASURED, section 3). The first break is off the platform's edge, the second where no camera turns |
| **the net** | the GLASS branch, wider | ONE tile wide, the main route's wire (glass), down a ramp from the glass pad at the net's mouth | the route takes one wire, each other wire a branch (STEEL, LOW). One tile keeps its masks and blocks down; the pad at the mouth means rubber's way along row 7 never rolls over it |
| **the trampolines** | a chain of mats in a line | four 3 x 2 mats, each 3/4 unit higher and a cell -x of the last: a staircase up the screen | in a line, the climb's flights drifted right on the screen and the Hercules camera panned in the air (G3, frame 331). Up the screen a flight does not pan. Rails: only mat 1's -x side (a rail on every mat was past 256 masks) |
| **the springboard and LEAP** | a springboard from the ringside into the centre ring, its branch LEAP | **gone**; the ringside's rails close | from the ringside the camera rides the right edge, and the spring's flight panned 24 columns on either card at every origin tried (G3). The helter-skelter is the one way up; the set piece list keeps the centre ring as the finale |
| **the hoops** | at y 25, 29, 33 | at y 26, 30, 33 | a fast ball skims the back half of a pop-up spike's cell in the air; at 25 that happened where the camera turns down the ring of fire, and the LOW branch's run panned |
| **the high platform's corner** | open | a MERLON (a half-unit wall) at (16, 8) | a rail there hid 26% of the glass pad beside it (BELOW, 74% against 75%); the merlon keeps the corner closed and the pad 87% seen |
| **rails** | few | 44 guard lines: the stage, its landing, the neck, the platform, every wire's ends, the far platform, the ring of fire's lane, the ringside, the helter-skelter | "few rails for a MEDIUM". `held` (section 3) found the open edges; each was railed where a rail cost no G3 or BELOW. The landing's open edge at (30 - 31, 10) is NOT railed: a rail there moved the demo's search and the Hercules camera panned on the climb (MEASURED) |
| **the marquee, the sand, the gable** | a marquee clock beside the cannon, sand, a big-top gable of walls | gone; the clocks on their own tiles where a player rests (section 2) | the size: the first compile was one part of 65,070 bytes (over 65,024) and LZ4 22,576 against 18,825. Each was costed and cut where cheapest: about **4.8 KB of LZ4 off**, to **17,753 with the song** (`--sizes`, section 10) |
| **noocclude** | none | the void no fall reaches (`sketch.py`'s IDLE set) | masks and records where no ball can be: the part holds 233 masks (275 before merging and the ghost dither) |
| **the clocks** | marquee, high platform, hoops, ring | the cannon, the top stage, the high platform's far corner, a post by the centre ring | G9 (the start sees one), G10 (no two in a CGA window), G11 (no run touches one), G12 |
| **origin** | 480 | 464 | the camera's lattice (section 2) |
| **the song** | none | `music bigtop` | the song stage's (section 16) |

## 12. The prototype's risks, each one's outcome

| | the risk | outcome |
|---|---|---|
| B1 | **the three wires are not a strict lock: glass can probably hop the low wire** | **RESOLVED** (MEASURED). The low wire ends in a 3.5-unit drop that shatters glass; steel's Hop does not climb a 3/4-unit break; rubber's does. The high wire's wind blows rubber and glass off on every lean tried (0 of 1,728 each); the net drops rubber and steel at once. Across the low wire, rubber on 8 of 960 controllers, glass and steel on 0 (section 3); the tool's search crosses it with rubber, 4 Hops, no fall |
| B2 | **few rails for a MEDIUM** | **RESOLVED, one edge left open by choice**: 44 guard lines, and `held` finds no tile no key leaves. The landing's (30 - 31, 10) edge stays open (section 11); a fall there returns to flag 0, about 8 s of the demo back |
| B3 | the cannon's flight and the net | **RESOLVED**: apex 8.1 units, on the net at 4.9 s and staying (MEASURED); a cannon's flight out of a tube may pan (G3's exception) |
| B4 | the trampoline chain: can a player climb it? | **RESOLVED** (MEASURED): rubber and steel reach the stage in 7.6 - 8.6 s steering, and from rest with the pair held from most of mat 1; glass shatters on the first mat, which is right: the pads come after |
| B5 | the teeterboard's timing | **RESOLVED**: 2.0 - 2.6 s to the neck for every ball, the plain pair from rest |
| B6 | the ring of fire's window | **RESOLVED**: through all three rows from 7 of 16 phases, 2.7 s; the rest meet the first row up and wait |
| B7 | the camera on the jumps (G3) | **RESOLVED by three changes** (section 11): the staircase, the springboard's removal, the hoops moved. 0 flights pan on either card |
| B8 | the size | **RESOLVED**: 65,070 bytes / LZ4 22,576 at the first compile; now one part, 233 masks, inside the 90 s class with the song (section 10) |
| B9 | the demo's length | **OPEN**: 44.2 s against the 30 - 40 s aim (G1 refuses only under 25). The course is a long one by design (six acts and a tightrope); taking an act out is the only cut, and the brief keeps all six |
| B10 | steel on the helter-skelter | **NOTED**: steel "stops" on the ramp from rest (MEASURED) - which never matters, since the far platform's pad makes every ball rubber before it |

## 13. For the owner's playtest

1. **Does a player read the tightrope?** Three wires side by side, two pads at their mouths:
   does a first-time player see that each is a different ball's, before the signs and art?
2. **The trampolines**: does steering the climb feel like a circus act or like a fight?
   MEASURED: steering wins in 7.6 - 8.6 s; the pair held from the wrong half of mat 1 falls.
3. **The high wire's wind**: steel crosses on 496 of 1,728 leans (MEASURED). Is that too
   hard for a MEDIUM, or about right for the slow way?
4. **The low wire's breaks**: is "Hop and again" at each lip readable without a sign, and is it too fiddly? MEASURED: only 8 of 960 crude lean-and-hop controllers cross (the tool's search does it cleanly); a player's timing is the question.
5. **The ring of fire's lane hides the ball** (the demo-log audit, section 10): up to 3.13 s behind the
   lane's +x side while the STEEL run waits at flag 2. Worth an occluder look in the builder.
6. **The open landing edge** at (30 - 31, 10): a fall back to flag 0 - does anybody roll
   off it?
7. **The ring of fire**: wait on flag 2 for the first row to drop - is the green wave
   obvious?
8. **The length**: the demo is 44 s; a first clear in about 60 - 75 s is what `medals 60 75`
   assumes. Too long for its place?
9. **The wires' balls and the drum** (section 17): does the steel disc read as steel? Is the drum
   better than the circus ball the course shows until the tool lift?
10. **The song against the acts** (section 16): not heard by anybody yet.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/btop/sketch.py                 # plan.png, iso.png, the clocks' spacing
python3 docs/plans/bonanza-courses/btop/sketch.py --bbc --force   # apps/bonanza/courses/btop.bbc
python3 tools/bbcourse.py -o DIR --strict apps/bonanza/courses/btop.bbc   # about a minute; DIR/BZDBTOP.BIN is the route demo
python3 docs/plans/bonanza-courses/btop/measure.py --runs DIR     # DIR/BZDBTOP-STEEL.BIN and -LOW.BIN: the branches' runs (about 8 minutes)
python3 tools/bbcourse.py --guide apps/bonanza/courses/btop.bbc --log DIR/BZDBTOP.BIN --log DIR/BZDBTOP-STEEL.BIN --log DIR/BZDBTOP-LOW.BIN
python3 tools/bbcourse.py --sizes apps/bonanza/courses/btop.bbc   # the budget, with the song
python3 tools/bbmap.py apps/bonanza/courses/btop.bbc -o docs/plans/bonanza-courses/btop/map.png --log DIR/BZDBTOP.BIN   # and map-steel.png, map-low.png
python3 docs/plans/bonanza-courses/btop/measure.py                # section 3's numbers: about 25 minutes on two cores
python3 tools/bbcourse.py --selfcheck -j 2 --only <a batch of section 10's sections> apps/bonanza/courses/btop.bbc   # three batches
python3 tools/bbcourse.py --camcheck --jobs 1 <the shipped and test courses> apps/bonanza/courses/btop.bbc   # about 25 minutes and 2.5 - 4 GB: one at a time
BB_CACHE=0 python3 docs/plans/bonanza-courses/btop/art.py --check --log DIR/BZDBTOP.BIN --log ...   # the art: sizes as named and with the drum installed, --guide and visibility both ways
BB_CACHE=0 python3 docs/plans/bonanza-courses/btop/art.py --price DIR     # each piece's cost
BB_CACHE=0 JOBS=2 python3 docs/plans/bonanza-courses/btop/clocks/sheet.py # the clock study (CLOCKS.md)
```

`../penkit.py` and `../protos/protokit.py` are the pen. The route demo is the tool's own
(the autopilot on the course's `way` points); the branches' runs are the tool's search over
the `branch STEEL` and `branch LOW` way points, and nothing ships them: `--guide` reads them
as logs. **Regenerate the logs after any change to the `.bbc`** - a log carries the course's
identity, and a moved rail changes the search's timing.

## 16. The song

[btop/SONG.md](btop/SONG.md): **The Big Top**, written 2026-12-04, NOT YET HEARD.

## 17. The art

[btop/ART.md](btop/ART.md) and [btop/CLOCKS.md](btop/CLOCKS.md), 2026-12-04. The CLOCK is a circus **BASS
DRUM** on a splayed stand, its red shell laced with white zig-zag cords and the digits on its white band. Its
DRUMROLL builds down the programme: at rest at the cannon, the mallet raised at the top stage, striking at the
tightrope's mouth, a cymbal and stars in the centre ring. It is level with the crystal in RAM, has **9 fewer
masks** and costs +165 LZ4. It waits on the lead's tool lift, and until then the course ships the tool's `ball`
(a red-and-white circus ball here). The ART is three pieces of paint:
- a STEEL ball and a RUBBER ball on the floor at their wires' mouths, which is the tightrope's language;
- BUNTING round the centre ring's drum.

Together they are 36 blocks, 576 bytes of RAM, 446 of LZ4 and no mask. Room left for the owner's occluder
work, with the drum in: 32 masks and about 467 bytes of LZ4.
