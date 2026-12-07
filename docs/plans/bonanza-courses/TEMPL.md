# THE SUNKEN TEMPLE (TEMPL): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3), from the prototype of [protos/README.md](protos/README.md)
row 10 (`protos/templ.png`; the script that drew it is `templ/sketch.py`'s history).
`apps/bonanza/courses/templ.bbc` says `guide` and passes the checks a shipped course is
held to (section 10). **In no build**: no `BZ_COURSES` entry, no pathway pad.
`templ/sketch.py` draws the pictures and writes the course (`--bbc --force`);
`templ/measure.py` makes section 3's numbers. Distances are tiles and heights are units.
A number marked MEASURED was run on the tool's model (`bbcourse.Physics` and its camera),
never on an emulator and never by a player; one marked PREDICTED is arithmetic. Section
11 is what refinement changed and why, section 12 each risk's outcome, section 13 the
owner's playtest list.*

*ART (2026-12-04): five pieces of PAINT and a clock concept ([templ/ART.md](templ/ART.md),
[templ/CLOCKS.md](templ/CLOCKS.md), section 17). The plate's link to the drawbridge is SIGNED: the
channel's + is set in the floor at the bridge's foot (in sight from the start) and before the plate,
and hung on the pier's lantern. The clocks' pick is a STELE IN RISING WATER (`flood`), named by the
sketch the moment the tool has its frames; until then the course ships the crystal. With the art the
course still passes section 10's checks (MEASURED, `BB_CACHE=0`): ONE part 46,231 bytes with the song,
the binding form **52,322** of 65,024 (12,702 spare), 158 masks, LZ4 **15,681**; the route demo
unchanged, 39.6 s COMPLETE; `--guide` on both cards and the visibility on the recorded demo as before.*

**The idea.** ONE POOL, CROSSED TWICE. The altar is in sight from the start, across a
drawbridge, and the bridge is up. Its plate is in a drained undercroft under the pool's
glass front, and the only way down to it is the pool's bed. Rubber FLOATS, so it crosses
OVER the water to an island shrine, whose relic is a STEEL pad. Steel SINKS: back into
the same water, down to the bed, out through the arches into the undercroft, along a
causeway of lodestones to the plate. Then over the spikes, up the lift, rubber again,
and over the bridge the plate lowered. Neither ball can do the other's crossing.

| field | value |
|---|---|
| place | a HARD course, the prototypes' row 10. Its pad is the pathway's to choose (section 7) |
| world | a temple of flights and terraces over a square pool, its undercroft drained and in view (`palette 2 ground 1`: sand and stone on the dark ground) |
| ball | RUBBER at the start; STEEL from the shrine's pad; RUBBER again from the pad at the lift's head |
| finishes | ONE: the altar's bowl (exit 0) |
| families | `gate magnet pickups spike turntable water wind` (the hourglass is the one pickup) |
| target time | `target 90`, `limit 99`, `medals 60 78`. MEASURED on the model: the route demo **39.6 s** (2,165 steps), complete, 0 falls, 3 Hops. A first clear: 70 - 85 s, PREDICTED (section 6) |
| clocks | 3: the temple's top tier, the undercroft (beside the plate), the altar (section 2). The stock crystal until the tool has `flood0`..`flood2`, a stele in rising water ([templ/CLOCKS.md](templ/CLOCKS.md)) |
| song | **The Sunken Temple** (`music sunkentemple`, [templ/SONG.md](templ/SONG.md)): E aeolian at 117, the motif rising from the water line and, in the dive, played as its reflection on the organ |
| the one new idea | **the same water, two crossings**: the obstacle that carries one ball is the one that hides the other's way |
| picture | 768 x 552 px (`width 96`, `origin 352`). ONE part, **46,231** bytes with the song and the art; the binding 8-byte form with the song **52,322** of 65,024 (section 10). Art: five paint pieces, 0 masks ([templ/ART.md](templ/ART.md)) |

![the course as built: the engine's own picture, the route demo in red](templ/map.png)

![the plan](templ/plan.png)

![in the game's projection](templ/iso.png)

## 1. The course, section by section

```
   the ALTAR (cup, clock)        the TEMPLE: top tier (START, clock), colonnade
        |  ray (Hop)                 |  upper flight 11 -> 9, middle tier, lower flight 9 -> 7
   SUN DISC - apron - TIMED BRIDGE - pier (flag 3) - DRAWBRIDGE (plus) - the TERRACE (flag 1) ---- pad RUBBER  LIFT
                                                                          |  the ghat 7 -> 5                    |  (rise 5)
                                              the WEIR (x 21) - the POOL (6 x 7, spout, two urns)     SPIKES  (5 rows)
                                    the SHRINE: dais, pad STEEL -- landing          |  the bed, 3 down          |
                                                                     the ARCHES (2) out of the glass front     the east arm
                                                     the UNDERCROFT (flag 2) - LODESTONE CAUSEWAY - PLATE (plus) - corner
                                                                                              clock
                                                                    hourglass, magnets
```

| | section | what it does | why |
|---|---|---|---|
| S | **the temple** | the top tier 5 x 3 at 11 behind a colonnade, the start in its middle; a flight 3 wide down to a middle tier at 9, a second flight down to the terrace at 7 | the start looks down the whole course: the terrace, the pool, the drawbridge (up) and the altar beyond it |
| T | **the terrace** | the hub at 7, railed on its outer edges; flag 1 on its west side | everything leaves and returns here: down the ghat, back up the lift, out over the drawbridge |
| G | **the ghat** | a flight 3 wide from the terrace (7) down to the water's top (5), its west lane onto the weir's head | rubber goes down it, steel cannot come up it (section 3) |
| W | **the weir** | the pool's open lip, 1 wide, x 21, y 24 - 27, at the water's top; the spout's current (strength 3) blows across its south end toward the void | **the fast way over**: roll down it with the current at your back. **The trap**: stop on it in the current and it blows you off |
| P | **the pool** | 6 x 7 of water, top 5, bed 2. Two lily urns (bumpers on piers), the SPOUT (a blower on a pier in the east wall) across rows 25 - 26 | **the slow way over**: a swim. Rubber floats on the line, steel sinks to the bed in 0.67 s |
| R | **the shrine** | an island in the pool's south-west corner: a landing at the water's top (20 - 21, 28 - 30) and a dais half a unit up (17 - 19) with the STEEL pad on it, two obelisks and an altar stone behind | **the relic**: the only way to steel, and only the water reaches it |
| D | **the dive** | steel rolls off the landing's front row straight into the arch cell (22, 30), sinks, and rolls out of the TWO arches in the glass front (22 - 23, 30), their rails 1.5 units high | the pool crossed a second time, UNDER |
| U | **the undercroft** | a drained court at 2 (21 - 23, 32 - 34), flag 2 (steel); the LODESTONE CAUSEWAY east, 1 wide and 5 long, with three magnets on a pier to its south pulling at it (strength 8, range 3), an hourglass on a spur; the PLATE at its end | a steel ball that stops on the causeway is pulled off it: keep rolling |
| E | **the east arm** | the corner court, then north up a lane 3 wide of SPIKES, five rows, to the lift's foot | rubber pops on spikes; steel rides their tips. Only steel comes here |
| L | **the lift** | a 1-cell shaft at (30, 23), rise 5 (2 to 7), period 256, `seed 16`; a tower wall behind it; the RUBBER pad at the terrace's corner (28, 22) | back up to the terrace, and back to rubber |
| B | **the drawbridge** | 3 x 2 off the terrace's west side, on the plate's channel (`plus`): UP until the plate is pressed, then down for the attempt | the payoff: the way the start showed shut |
| Q | **the pier, the timed bridge, the apron** | the pier 2 x 2 with a lantern and flag 3; a bridge 3 x 2 down 160 of every 256 steps; the sanctum's apron | a short timing after the long errand |
| X | **the sun disc and the altar** | a 3 x 3 turntable (`oo./.o./.oo`, `seed 64`, a ray of floor across it), a 1-wide ray north, a 1-unit Hop up to the altar (octagonal, 5 x 5 at 8) and its cup | the finale: ride the disc to the ray, Hop up to the bowl |

### The errand, in order

| | the player... | and now... |
|---|---|---|
| 1 | looks down from the start | sees the altar across a drawbridge that is up |
| 2 | goes down the flights and the ghat | is at the water's edge |
| 3 | rolls down the weir with the current, or swims | is on the shrine's landing |
| 4 | rolls up onto the dais, over the pad | is STEEL |
| 5 | rolls back off the landing into the water | sinks, and sees the arches at the bed |
| 6 | rolls out of the arches and along the causeway | presses the plate: the drawbridge comes down |
| 7 | rides the spikes' tips north | is at the lift's foot |
| 8 | rides the lift, rolls onto the pad at its head | is RUBBER, back on the terrace |
| 9 | crosses the drawbridge, the pier, the timed bridge, the disc | Hops up to the altar's bowl |

## 2. Flags, clocks and the camera

- **Flags (3)**. A flag stands before what kills, on a tile every ball crosses:

  | | cell | ball | where | before |
  |---|---|---|---|---|
  | 1 | (24, 21) | rubber | the terrace's west side, on the line to the ghat | the weir, the swim |
  | 2 | (22, 33) | steel | the undercroft's court, out of the arches | the causeway, the spikes |
  | 3 | (18, 20) | rubber | the pier, past the drawbridge | the timed bridge, the disc |

  A plate's channel LATCHES for the attempt (SPEC.md 142.41.1 D3): a fall after the
  plate never raises the drawbridge again. NO TRAP passes from the start, each flag and
  both pads (section 10).
- **Clocks (3)**, positions FINAL:

  | | cell | where |
  |---|---|---|
  | temple | (28, 12) | the top tier's east end, on its own tile beside the colonnade |
  | undercroft | (28, 32) | on its own tile at 2, between the glass's kerb and the plate: behind every lane a ball rolls along |
  | altar | (8, 13) | the altar's west corner |

  G9: the start's window holds the temple clock. G10: no two share a window. G11: no
  run touches a clock. G12, MEASURED on the route demo: the longest stretch with no clock
  in view is **10.9 s on the CGA and 8.4 s on the Hercules** (bound 15 s). The
  undercroft clock is seen from the ghat, the shrine, the undercroft, the spikes and the
  lift's head. Two earlier placements failed (section 11): with a clock only at the
  undercroft's west corner the CGA went 19.1 s without one (the causeway to the altar);
  a clock beside the east arm, in front of the spikes' lane, hid the steel ball 0.51 s on
  the recorded demo.
- **The camera** (G2, G3), MEASURED on the route demo: 5 flights, **none panned on
  either card**. Two flights once panned (section 11): a drop from the ghat's side onto
  the weir's head (3 columns, Hercules; the ghat now runs over the weir's head), and a
  flight on the sun disc whose phase depends on its seed (2 columns on the Hercules at
  96 and 224, 1 on the CGA at 32 and 160; none at 0, 64, 128 or 192: MEASURED). The camera's own guarantees: section 10 (`cam_dither` on this demo alone).

## 3. What was MEASURED on the model

All by `templ/measure.py`, on the file as it stands. A "pair" is two arrows held together
(+x, -x, +y, -y in the world's axes).

**The start** (each arrow and pair held 12 s): R, +x and -y stay on the top tier; L, U,
D and -x fall off its sides in 1.5 - 2.7 s; **+y alone rolls the ball down both flights,
the ghat and the weir, onto the shrine's dais (19, 30)**: the whole first leg on one key,
which is why the start is centred on the flights.

**The weir** (rubber):
from the ghat's west lane, +y puts it on the weir's head in 0.56 s; from there +y
rolls it down the weir onto the shrine's landing in **1.35 s**, and from the ghat's middle
lane in 1.80 s. From the water at the weir's head, -x climbs onto it in 0.76 s. **At rest
in the current** (the weir's south half), or holding +y from a standing start there, or
-y back up it: blown off in **1.24 s**. L held from the head falls in 1.22 s; +x held
takes it into the pool and across.

**The swim** (rubber, from rest on a water cell, +y held 12 s): from the west two columns
(22 - 23) it reaches the shrine in 1.6 - 2.7 s; from the columns east of the urns +y
alone carries it to the pool's south kerb, not to the shrine: the swim needs steering
west. At rest in the spout's current it is blown off the weir in 2.0 - 3.7 s.

**The shrine**: from the landing's middle row the pair -x rolls up onto the dais and over
the pad (STEEL) with no Hop; the half step is rolled. From its other two rows the pair
-x meets the obelisks' line and no Hop in the first 0.7 s helps.

**The dive** (steel, from rest on the dais): the pair +x takes it into the water in
1.8 s, onto the bed at 2.5 s and out of the arches at **3.3 - 4.6 s** (from the dais's
front row fastest: straight into the arch cell). D held: in at 3.1 s, out at 4.5 s.
Steel dropped on the water anywhere reaches the bed in **0.67 s** (3 units).

**The causeway** (steel): the pair +x presses the plate in **1.8 - 2.1 s** from the
court; D or R held is pulled off by the lodestones in 1.65 s; at rest on it, the ball
falls in 1.6 - 2.2 s (except on its first tile, out of the magnets' range).

**The spikes**: RUBBER from the lift's foot dies on every key and with a Hop at any
moment (the carpet is 5 rows; a Hop clears one). STEEL rides the tips from the corner to
the lift's foot in **2.84 s**.

**The lift** (steel from rest at its foot, the least wait before the pair -y, then -x and
-y at the top, reaches the rubber pad):
from every phase it gets there: the wait at the foot is 0 - 3.8 s and the
whole, foot to pad, **4.1 - 8.1 s** (phases 0 - 224 in steps of 32). The ride itself,
slab to the top, is about 1.7 s (rise 5).

**The bridges**: from the terrace the pair -x falls into the drawbridge's gap with no
plate, and crosses to the pier with the plate pressed. The timed bridge from rest on the
pier: across for **124 of 256 phases** (2.3 s of grace in 4.7 s).

**The two crossings, strict** (the soft search: every arrow and pair held 0.5 - 5.5 s
from 4 phases, from the start on):
192 states (tile, channels, ball).

| | MEASURED |
|---|---|
| **RUBBER in the undercroft** (under the pool) | **never** |
| **STEEL on the temple's side** (the terrace and above: over the pool) | **never** |
| STEEL on the ghat | the ramp's bottom cell (21, 23) only, from the weir: it rolls back into the pool (the start's probes: steel on the ghat rolls down into the water from every cell) |
| RUBBER in the spikes' arm (the lift ridden down) | never |

So the two crossings are each one ball's: rubber cannot go under (it floats, and the
arches are under the water's top), and steel cannot go over (it sinks, and cannot climb
the ghat).

**`held`** (every key held 8 s from every tile, 4 phases, both channel states):
253 tiles, 18,240 runs (rubber
with the plate unpressed and pressed; steel on the 128 tiles of its way). **No tile that
no key leaves.** Rubber falls 8,272 times and steel 1,858, every one off an open edge the
design chose: the course is railed only where a ball is meant to be safe (the terrace's
outer edges, the shrine's front, the pool's glass, the apron, the ray), and its HARD
class is in the open edges of the flights, the weir, the bridges, the disc and the
undercroft.

**`soft`** (one arrow or pair held 0.5 - 5.5 s from 4 phases, then let go, from the
start; the plate and the ball remembered): 192 states, and **from every one of them the
cup or a fall** (no softlock: none from which nothing leads on). None reaches the cup
without a fall, because the altar is a Hop up and these moves never press the Hop; the
route demo is the proof that a fall-free run exists (0 falls).

**The route demo** (the autopilot on the course's way points; the play model): at the
cup in **2,165 steps (39.4 s; the compile's replay prints 39.64)**, 0 falls, 3 Hops
(16.1 s at (23, 33), the causeway's mouth; 23.0 s at (30, 25), on the spikes' tips; 37.8
s at (10, 17), up to the altar), 3 of 3 flags. Steel at 9.0 s on (19, 29); into the arch
cell at 12.0 s, on the bed at 13.4, out at 13.9; **the plate pressed at 18.3 s**; rubber
at 26.0 s on (28, 22); **over the drawbridge at 28.8 - 30.2 s**. The plate's effect is
on the demo's way: it crosses the drawbridge the plate lowered, and the bridges section
above shows that without the plate the same keys drop the ball into the gap.

**The seeds**, MEASURED on the demo: the lift's `seed 16` meets the demo at the foot as
the slab comes down (38.5 s on the sweep's model; 0 - 8 and 208 - 240 give 40.3 - 41.1 s;
80 - 176 give 42.7 - 45.8; **24 - 48 make the autopilot wait a whole period at the foot
and give up**, so 16 is one step from a cliff: a player arrives at any phase and waits
at most 4.7 s). The disc's `seed 64`: 64 and 192 give a demo none of whose flights pans
(G3); 96 and 224 pan the Hercules 2 columns on the disc, 32 and 160 the CGA 1.

## 4. Balls, surfaces, lifts

- **Rubber and steel** (G13), two changes, both on pads the route rolls over. Rubber
  floats on water and pops on spikes; steel sinks in water and rides spikes. That is the
  whole course.
- **Surfaces**: water (39 cells); spikes (15 cells); no sand, no ice.
- **Lifts**: one, the only way up from the undercroft (G18).
- **Wind**: the spout, one blower, strength 3 (section 11 for why 3).
- **Magnets**: three, strength 8, range 3: they pull steel off the causeway if it
  stops; rubber never comes here.

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the weir | a 1-wide lip with the current across its south end | roll down it with the current behind you, and do not stop (1.35 s head to landing); or swim |
| the dive | the arches at the bed, in view from the shrine | roll off the landing's front row straight into the arch cell, then +y: out in 3.3 - 4.6 s from the dais |
| the causeway | 1 wide, the lodestones' pier beside it | keep rolling east: the plate in about 2 s |
| the spikes | five rows, nothing else across the lane | steel only; hold -y |
| the lift | the slab, the tower behind it | wait at its foot for the slab, ride, roll west onto the pad |
| the timed bridge | 3 long, down 160 of 256 steps | go as it lays down: 2.3 s of grace |
| the sun disc | a ray of floor across a 3 x 3 disc | ride the ray round to the north, roll up the 1-wide ray |
| the altar | one unit up off the ray | one Hop |

## 6. The place on the curve (CD2)

A HARD course, for the pathway's last third. No single obstacle is hard: each is the easy
form of its kind (a 2-wide arch, a 2.3 s bridge window, a lift that waits). What is hard
is the PLAN: the player must see that the drawbridge's plate is under the pool, that the
pool is the way to it, and that the ball must change twice to get there and back.

- **The one new demand**: use one obstacle two ways, as two balls.
- **Help given**: the altar and the up drawbridge in the first screen; the arches and the
  plate in view from the shrine; the steel pad on the shrine's only roll-up; flags before
  the weir, the causeway and the timed bridge; the plate latched for the attempt.
- **Help a later course can remove** (G21): the arches out of sight of the shrine; the
  plate not on the arches' line; a narrower weir with a stronger current; a lift on a
  shorter dwell.

The first clear is PREDICTED at 70 - 85 s: the demo's 39.4 s plus one fall in the current
and one wait too many at the lift.

## 7. The pathway

TEMPL has one exit. Nothing is wired: `path.bbc` and `BZ_COURSES` are a later step's. The
pathway adds `pad <n> TEMPL <wx> <wy>` and one `route <n> <next> exit 0 ...` (SPEC.md
142.22.2). Its pad is the owner's: after LODESTONE GORGE (magnets) and a water course
(BAY), since this course assumes both.

## 8. Patterns for the props it uses first (the guide's section 4)

| prop | what it is for | how it is introduced | easy and hard forms | what to avoid |
|---|---|---|---|---|
| **water as a ball filter** (`water`) | one surface, two behaviours: rubber over, steel under | the pool seen whole from the start; the shrine's island only the water reaches | easy: a 2-wide arch, a sealed bed, a short sink. Hard: a 1-wide arch, a long bed | a 1-wide arch (a steel ball on the bed holding a diagonal jams in it: BAY's lesson); a rail over arch cells (it shuts the arch) |
| **the weir** (a 1-wide floor at the water's top beside a current) | a fast crossing with a price | from the ghat's foot, the current visible on the water | easy: the current behind you. Hard: across it | a current at the weir's head, where the ball arrives slowly |
| **the lodestone causeway** (magnets beside a 1-wide walk) | a walk you must not stop on | after the ball is steel, on flat ground | easy: strength 8, keep rolling. Hard: strength 16+, or a bend | strength 32 (it kills steel from rest at once: section 11) |
| **spikes as a ball gate** | a lane only steel crosses | between the plate and the lift, the only way | easy: 5 rows, nothing else in the lane | a carpet a Hop clears |

## 9. The art and music wishlist

### The song (for the music agent)

**Written** before this stage, from the prototype ([templ/SONG.md](templ/SONG.md)). Read
against the course as refined:

- **Mood**: still water in an old temple; the descent and the return. **Feel**: the
  motif rises from the water line and, in the dive, hangs under it as its reflection.
- **The timeline** (the route demo, 39.4 s): down the flights to 2.9 s; down the ghat
  4.8 - 5.8 s; the weir 5.8 - 7.8 s; steel at 9.0 s; into the water at 12.0 s, on the
  bed at 13.4, out of the arches at 13.9; the plate at 18.3 s; up the spikes 21.3 -
  23.0; the lift 23.4 - 25.1; rubber at 26.0; the drawbridge 28.8 - 30.2; the timed
  bridge 31.4 - 33.6; the disc 34.6 - 36.6; the Hop at 37.8; the cup at 39.1.
- **What changed since the song was written**: the prototype's ring KEY is gone (the
  steel pad is the shrine's own relic, section 11), so SONG.md's "for the ring key" now
  reads "for the relic". The four sections still fit: A (the flights), B (the swim), C
  (the dive, 12.0 - 13.9 s on the demo, a player's 3 - 6 s), D (the return). Nothing in
  the song needs rewriting for the course.

### The art (for the art step)

**Room, MEASURED** (the binding form, SPEC.md 142.30.4.1: the one part's 8-byte identity
form plus the song): 

| | now (with the song) | the bound | room for the art |
|---|---|---|---|
| **the 8-byte identity form + the song** (binds) | 48,867 + 1,567 = **50,434** | 65,024 | **14,590 bytes** (keep at least 2,500 for the owner's occluder work: 12,090 to spend) |
| the part in RAM (4-byte form, with the song) | 44,343 | 65,024 | 20,681 |
| occluder masks | **158** | 256 | **98** |
| LZ4 (as the package stores the part, with the song) | **13,989** | about 16,500 (the brief's 20 KB with art and song) | **about 2,500** (the 90 s class's budget is 18,825: 4,836 under it) |

LZ4 is the bound that bites first: about 2.5 KB of packed art, which is what KEEP's art
cost. An occluder record is 8 bytes in the binding form.

Wanted, in order:

1. **The arches** (two cells, the glass front at (22 - 23, 30)): a stone arch with the
   water visible through the glass above it. The one piece of art the idea needs: the
   player must read "a way under" from the shrine.
2. **The shrine's relic**: the steel pad as an offering on the dais, between the
   obelisks.
3. **The spout**: a carved head in the pool's east wall at (27, 26) with the water
   streaming west.
4. **The lodestones**: the magnets' pier as dark iron stones with a glyph.
5. **The sun disc**: a sun face on the turntable's centre.
6. Ripples, lilies on the urns, a frieze on the colonnade (only if room remains).

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass, second round: `flood0` - `flood2`;
templ/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **46,359** bytes in RAM (RECB 4, the song in); the
**8-byte form 50,867 + the song's 1,567 stored = 52,434, 12,590 under 65,024** (the binding figure; 52,322 with
the stock crystal); 803 blocks, **167** masks, 1,623 records; LZ4 **15,901** with the song (2,924 under 18,825);
`--strict` rc 0, no warning; the route demo 2,165 steps (39.64 s), COMPLETE; `--guide` over it: G1 39.4 s, G3 5
flights 0 panned, G9, G10, G11 no clock touched, G12 10.9 s CGA and 8.4 s Hercules. Visibility: 0 of 4 marks
below, 0 hidden stretches over 0.5 s on the route and the route demo. The table below is the stock-clock record.

| check | result |
|---|---|
| the compile (`bbcourse.py --strict --sizes --jobs 2 -o DIR templ.bbc`, `BB_CACHE=0`, with the art) | rc 0; no warning, nothing `accept`ed |
| the part | ONE part, **46,231 bytes** with the song and the art (stored 46,231, 10,882 of them zero holes): map 13,248, 806 blocks (688 before the art), 1,620 occluder records (1,731 -> 1,620 merged; 1,613 in the part), **158 masks** of 256 (the art is paint: none), grid 4,642, props 5,821 |
| the size that binds (SPEC.md 142.30.4.1) | the 8-byte identity form **50,755** + the song **1,567** = **52,322** of 65,024: **12,702** to spare (the refine's 50,434; the art +1,888) |
| the course budget (reported, never refused: SPEC.md 142.27.5) | LZ4 **15,681** against the 90 s class's 18,825 (the refine's 13,989; the art +1,692) |
| the occluder pass | at most 6 records in a block, 31,640 clocks (bound 50,050), 67 in a block row (128) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule` | pass (the start, the 3 flags and both pads; the plate's channel remembered) |
| G9, G10 | the start sees the temple clock; 3 clocks, no two in one window |
| visibility (the marks, the route, and the RECORDED demo: `measure.py --only audit`; with the art, the compile and `art.py --check --log`) | 0 of 4 marks BELOW (both pads 100% seen, the cup 100%); **0 hidden stretches over 0.5 s** on the route and on the demo's log; the ball over half hidden on 27 of the demo's 2,165 steps, wholly on 2 (the dive: 27 steps at the worst, the bound) |
| `--guide`, the route demo's log, both cards | G1 39.4 s; G3 5 flights, **0 panned**; G11 no clock touched; G12 **10.9 s** CGA, **8.4 s** Hercules (the same with the art, and with the `flood` clocks installed in-process) |
| the route demo | 2,165 steps (39.64 s on the compile's replay), rubber, COMPLETE, exit 0, 0 falls, 0 returns, 3 Hops, 3 of 3 flags, 1,138 bytes |
| the camera's DITHER MAP on this demo alone (`cam_dither`, taps 8, 15, 25) | CGA 0 of 61 / 57 / 52 reverse; Hercules 0 of 61 / 56 / 51 (the refine's; the art is paint and moved no floor, prop, clock or way, so it was not re-run) |
| the two crossings, strict (`measure.py`) | rubber never under; steel never over (section 3) |
| `held`, `soft` (`measure.py`) | no tile no key leaves; no softlock (section 3) |
| `--selfcheck --only`, this course alone, `--jobs 2`, two batches | **829 items green, 13 red, every red one the one-course list's and not the course's**. Batch A (28 sections, 402 green): AUTHOR's course, a pre-clock demo, TRIAL's clocks (two), `path.bbc`'s pad 0 plays ROLL, MILL's two `stop` items, a red arm that needs the shipped courses' demos. Batch B, run in three parts after the first died at `airsafe` (SIGKILL, the host's memory, 680 MB): `riser` 3 (MILL's tubes, and its controls with no tube on the list), `hopplan` 2 (no course needs a branch; no course's demo is the arrows' keys), and 423 green with `airsafe` alone (4 green). Left out: `path`, `pool`, `clockocc`, `clockdig` (they need the shipped list) and `camcheck` (the whole-list check, not run by instruction) |
| `--selfcheck --only courses,art,clockvis,clockrule,budget,compact,blocks,unocclude,nohide`, this course alone, `--jobs 2`, THE ART STEP's file | **93 ok, 3 FAIL, all three the one-course list's** (the ones KEEP's and BAY's sheets record): the retired re-stamp's shipped demos, TRIAL's finish clock, and the finish-reach red controls that need TRIAL and MOON |

The whole-list `--camcheck` was not run (the lead's instruction): the camera was checked
on this course's own demo (`cam_dither` above, and G3).

**Not run here, named for the pass that wires the course in** (they are emulator or soak
rows): `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit`, `bonanzapath`, `bonanzaring`,
`bonanzaperf`, `bonanzagame`. No emulator was booted for this step.

## 11. What refinement changed, and why

*The prototype is `protos/templ.bbc` (its row in `protos/README.md`); the refine's
commits are on `bz/templ` from `4d3c3754e`. "First fit" is a value the refine tried and
measured before the one that stands.*

| | the prototype (or a first fit) | as refined | why |
|---|---|---|---|
| **the errand** | swim to the shrine for a ring KEY (on a dais a 1-unit Hop up), back through the water to a ring GATE on the terrace, onto a DIVING STONE in the pool with the steel pad, sink from there | the steel pad is the shrine's own relic, on a dais half a unit up (rolled); no key, no gate, no stone | steel from the diving stone travelled about 11 s along the bed; the key and its gate made the player swim twice for nothing the water did not already say |
| **the sanctum** | at the top tier's level, the drawbridge off the start | at the terrace's level (7), off the terrace's west side | the demo went down the flights and back up them; at 7 the lift's head is on the way to the drawbridge (the demo fell to 44.6 s, then to 40) |
| **the pool** | 6 x 9, bed 0 (5 deep) | 6 x 7, bed 2 (3 deep) | two rows of swim and sink off the demo; and at 5 deep the glass front hid the sinking steel ball for 0.92 - 2.07 s (over 0.5 s on the recorded demo). At 3 deep with 1.5-unit arch rails it is hidden at most 27 steps (the bound); at 2 deep it was worse, 0.75 s |
| **the arch** | one, 1 wide | two side by side, rails 1.5 high (the least) | a steel ball on the bed holding a diagonal jams in a 1-wide arch (BAY's lesson); the default 2-unit rail added to the wall that hid the ball |
| **the dive** | off the diving stone | off the landing's front row, straight into the arch cell | a dive a row back (first fit, behind a rail on the landing's corner) rolled the ball along the bed behind the glass: hidden 1.67 - 2.07 s |
| **the weir** | x 21, y 24 - 29, its section "W" (the pen drops way points on a "W" cell) | x 21, y 24 - 27, renamed "M", its head under the ghat's west lane (the ghat now 3 wide, x 21 - 23) | ways on it were silently dropped; a first fit that ran the weir north beside the ghat made the ball drop 1 unit off the ramp onto it, which panned the Hercules camera 3 columns in the air (G3) |
| **the spout** | strength 8 | strength 3 | 8 blew every ball off the weir; 3 - 6 were measured, and at 3 the weir can be rolled with the current behind |
| **the lodestones** | strength 32 | strength 8, range 3 | 32 pulled steel off the causeway from rest at once; at 8 the pair +x presses the plate in about 2 s and a ball at rest still falls |
| **way points** | some on the water | none in the water | a way is a picture point on the water's TOP, which a steel ball on the bed never reaches |
| **the lift** | rise 7, no tower, no seed | rise 5 (the undercroft at 2), a tower wall behind the shaft, `seed 16` | a ball rolled across the slab and off; seed 16 meets the demo (section 3) |
| **the rubber pad** | at (29, 23) | at (28, 22) | the terrace's +y rail hid 26% of it (BELOW: 74% against 75%) |
| **the timed bridge** | period 128, on 64 | period 256, on 160 | a first fit's window of 20 steps was a coin toss; 124 of 256 phases now cross (2.3 s of grace) |
| **the sun disc** | no seed | `seed 64` | 96 and 224 (the first fit) panned the Hercules on the disc; 64 and 192 pan nothing (G3) |
| **flags** | 2 (the stone, the pier) | 3: the terrace, the undercroft (steel), the pier | the stone is gone; a flag before the causeway and the spikes |
| **clocks** | 3: temple, pool (20, 34), altar | 3: temple, undercroft (28, 32), altar | G12 was 19.1 s on the CGA with the pool clock alone (the causeway to the altar). A fourth clock beside the east arm passed G12 but hid the steel ball on the spikes 0.51 s (it stood in front of the lane); one clock between the kerb and the plate covers the ghat to the lift's head |

## 12. The prototype's risks, each one's outcome

| | risk | outcome |
|---|---|---|
| **T1** | rubber reaching the undercroft (going UNDER) | **CLOSED, MEASURED** (section 3, strict): no rubber state in the undercroft |
| **T2** | steel reaching the temple's side (going OVER) | **CLOSED, MEASURED** (section 3, strict): no steel state on the terrace or above. Steel cannot climb the ghat (it rolls back into the pool) |
| **T3** | the plate's effect unused by the demo | **CLOSED**: the demo presses the plate at 18.3 s and crosses the drawbridge at 28.8 s |
| **T4** | a long hidden sink | **CLOSED**: 0 hidden stretches over 0.5 s on the route and the recorded demo (section 10) |
| **T5** | the demo too long (the prototype's predicted 48 s) | **CLOSED**: 39.4 s (the compile's replay 39.64), against 30 - 40 |
| **T6** | the part's size | **CLOSED**: one part, with room for art (section 9) |

## 13. For the owner's playtest

*What only play can settle. Each is one number or one statement in `templ/sketch.py`.*

1. **Is the plan readable?** Does a first player see the plate under the pool from the
   shrine, or go round the terrace looking for another way? The arches' art is the
   answer if not (section 9).
2. **The weir's current.** Strength 3: stopping on the weir's south end is death in
   1.2 s. Kind or cruel? 2 would be gentler; 4 makes the swim the only way.
3. **The causeway**: magnets at 8. Does "keep rolling" read? The hourglass on the spur
   tempts a stop: intended.
4. **The lift's wait**: up to 4.7 s at its foot. Rise 5 now; a period of 192 would
   keep the slab under the engine's speed bound at this rise (64 x ceil(160 / 64) = 192, PREDICTED,
   not compiled) and cut the worst wait to 3.5 s.
5. **The swim vs the weir**: the swim is slower and safe; the weir fast and deadly. Do
   players find both?
6. **The first clear**: 70 - 85 s, PREDICTED.

## 14. Proposed to the owner (the course plays without them)

- **The lift seed** could be chosen for a player rather than the demo; a player arrives
  at any phase.
- **The undercroft's open south side**: the cut at (21, 34) and the corner's at (31, 34)
  are open edges, chosen (a steel ball that overshoots dies). A rail would make the
  undercroft safe and cost masks.
- **Occluders**: not polished here, by the brief; the owner's cleanup is where the
  bytes for more art come from.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/templ/sketch.py               # plan.png and iso.png, beside it
python3 docs/plans/bonanza-courses/templ/sketch.py --bbc --force # apps/bonanza/courses/templ.bbc
python3 tools/bbcourse.py --strict --jobs 2 -o DIR apps/bonanza/courses/templ.bbc   # the part and DIR/BZDTEMPL.BIN
python3 tools/bbcourse.py --guide apps/bonanza/courses/templ.bbc --log DIR/BZDTEMPL.BIN
python3 tools/bbmap.py apps/bonanza/courses/templ.bbc -o docs/plans/bonanza-courses/templ/map.png --log DIR/BZDTEMPL.BIN
python3 docs/plans/bonanza-courses/templ/measure.py [--only SECTION,...]
python3 docs/plans/bonanza-courses/templ/measure.py --only audit --log DIR/BZDTEMPL.BIN
python3 docs/plans/bonanza-courses/templ/art.py                  # the art's .bba files (then sketch.py --bbc --force)
BB_CACHE=0 python3 docs/plans/bonanza-courses/templ/art.py --check --png docs/plans/bonanza-courses/templ --log DIR/BZDTEMPL.BIN
BB_CACHE=0 python3 docs/plans/bonanza-courses/templ/art.py --price DIR
BB_CACHE=0 JOBS=2 CLOCKKIT_CACHE=SCRATCH python3 docs/plans/bonanza-courses/templ/clocks/sheet.py   # the clock study
```

`measure.py`'s sections: start, weir, swim, shrine, dive, causeway, spikes, lift,
bridges, strict, held, soft, exits, audit. `strict`, `held` and `soft` take two
processes and many minutes; `audit` is the full compile.

## 16. The song

See [templ/SONG.md](templ/SONG.md): written 2026-12-04, not yet heard. Section 9 above
reads it against the course as refined.

## 17. The art

See [templ/ART.md](templ/ART.md) and [templ/CLOCKS.md](templ/CLOCKS.md) (2026-12-04, the tool's
picture only, nothing seen on a screen). Five pieces of PAINT, 0 masks: **the link's sign** - the
plate's own + on a cyan seal set in the floor at the drawbridge's foot (in sight from the start) and
before the plate, and on a white plaque on the pier's lantern - so the plate and the bridge carry the
same mark; the shrine's inlaid dais and glyphs on its obelisks; the lodestones' iron faces; a sun's
rays round the altar's bowl; flutes on the colonnade. They cost +1,692 LZ4 and +1,888 of the binding
form. The clocks' pick is `flood`, a stele in water that rises from the temple to the altar (+219 LZ4,
+9 masks): the course ships the crystal until the lead lifts its frames into the tool (CLOCKS.md's
last section), and `sketch.py` then names them by itself.
