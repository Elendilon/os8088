# PROTOTYPE 1, "Broadside Bay" (BAY): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3): the prototype of [protos/bay.py](protos/bay.py)
(its picture [protos/bay.png](protos/bay.png)), fitted to the engine's constraints.
`apps/bonanza/courses/bay.bbc` says `guide` and passes every check a course is held to
(section 10); it is in NO build (no `BZ_COURSES` entry, no pathway pad). `bay/sketch.py`
writes the course (`--bbc --force`) and draws the plan; `bay/measure.py` makes section
3's numbers. Distances are tiles and heights are units; the cells are the engine's own. A
number marked MEASURED was run on the tool's model (`bbcourse.Physics` and its camera),
never on an emulator and never by a player; one marked PREDICTED is arithmetic. Section
11 is what refinement changed and why, section 12 each of the prototype's known weak
points and what became of it, section 13 the owner's playtest list. Sections 16 and 17
are the song's and the art's.*

*The SONG is in (2026-12-04, section 16: [bay/SONG.md](bay/SONG.md)). The ART is in (2026-12-04,
section 17): a red jack, a palm, the trail to the X, chevrons, the cannonballs by the rack, the
wreck's ribs and chest, and the gate's own art - and the clocks' pick, a POWDER KEG whose fuse burns
down the course, drawn, priced and checked but NOT yet named in the course: a clock frame is code in
`tools/bbcourse.py`, which this round's steps may not change, so `bay.bbc` ships the tool's crystal
until the keg is added ([bay/CLOCKS.md](bay/CLOCKS.md), "Tool support"; `sketch.py` names it by
itself once the tool has it). No floor, prop, clock or way moved for the art. With it the part is
**56,894** bytes with the song, its 8-byte identity form **63,555** (1,469 to spare), **228 masks**
of 256 and **LZ4 17,758** (section 10).*

**The idea.** **The harbour pool is a floor for rubber and a trapdoor for steel.** The
same water the rubber ball floats across when it misses the cannon's landing is the
trapdoor a cannonball sinks through; its seabed leads out under the arches, over the
urchins, to the second exit: the sunken chest in the wreck.

| field | value |
|---|---|
| place | prototype 1 of fourteen (MEDIUM); no pad yet (section 7) |
| world | a harbour at night: two ships and a pool between them, a treasure island beyond, a wreck on the seabed. Everything is a slab over the black sea (`float`) |
| ball | RUBBER from the start. The secret is STEEL from a pad on the galleon to the end. A rubber pad on the plank turns a cannonball that comes that way back to rubber |
| finishes | TWO: X MARKS THE SPOT on the island (exit 0), and the SUNKEN CHEST in the wreck (exit 1, `hidden`: a secret finish) |
| families | `gate spike spring tube water wind` (and `glass`, the pool's front) |
| signature pieces | the deck CANNON ship to ship; the PLANK in a gusting crosswind; the SPRING ashore; the ROPE BRIDGE of cracked planks; X marks the spot |
| target time | 50 - 60 s on a first clear (`target 90`'s class, `limit 99`): PREDICTED. MEASURED on the model: the route demo **38.6 s** (2,107 steps), no fall, 1 Hop; the run to the chest **32.5 s** (1,790 steps), no fall, no Hop |
| palette | `2 ground 1`: the night sea is the ground colour |
| clocks | 4: the Minnow (the start's), the galleon's poop, the cove (the X's), the wreck (the chest's). The pick: a POWDER KEG whose fuse burns down the course ([bay/CLOCKS.md](bay/CLOCKS.md)); the course ships the crystal until the tool has the keg |
| song | `music broadside`, its own (section 16, the next step's) |
| picture | 832 x 696 px (`width 104`, `origin 560`). ONE part, **56,894 bytes** of 65,024 with the song and the art (its 8-byte identity form, taken without the song, 63,555); 228 occluder masks in one table; LZ4 17,758 (before the art: 55,134, 61,771, 215, 16,484) |

![the course as built: the engine's own picture, the route demo in red, the chest's run in cyan](bay/map.png)

![the plan](bay/plan.png)

![in the game's projection](bay/iso.png)

## 1. The course, section by section

```
                 LOOKOUT HILL ==ROPE BRIDGE== HILL (flag 1 on the bridge's sound board)
                      |    (3 rotten planks)    |
                   path down                  ramp up
                      |                         |
           (clock) COVE: X marks the spot     BEACH (sand: the landing)  palm stump
                    exit 0                      ^
                                                | SPRING (480)
                                                |
                                              PLANK, 1 wide; the BLOWER gusting across it (flag 0)
                                                |
     POOP (key) - QUARTERDECK (steel pad) - GALLEON's deck - GATE (ring)      POOL RIM -- steps
          (clock)                               ^ cargo net (sand)       ...   POOL (water) <- castle edge
                                                | the CANNON's throw            |  bed, steel sinks
                                         MINNOW: castle (cannon) - hatch - barrels - START (clock behind)
                                                                                |
                                                          ARCHES -> SEABED (urchins, flag 2 steel) -> WRECK: the CHEST, exit 1
```

| | section | what it does | why |
|---|---|---|---|
| S | **the Minnow's foredeck** | the START, on a sloop's deck 4 wide, her bow's open point behind it, her near side OPEN. The first clock stands on a post behind her far rail | the course's first lesson is in its first second: this is a ship's deck with no rail on the near side. The only way on is down the deck (section 3: five of the eight keys held from the start reach an open edge in 1.3 - 1.9 s) |
| H | **the hatch and the barrels** | the hold is open along her middle lane, 3 tiles; three barrels (bumpers) either side of it | the first hazard on the line: the straight line down the middle lane drops into the hold; the lane the start is in (y 35) rolls past it |
| C | **the stern castle and the CANNON** | a ladder (a 2-tile ramp, 1 unit up) to the castle; the cannon's breech on its west edge, its mouth at the castle's end | the deck cannon fires the ball ship to ship: a 1.6 s throw over the pool onto the galleon's foredeck, landing on the CARGO NET (sand) and rolling to rest by the companionway. A cannon's throw is exempt from G3 |
| P | **the harbour POOL** | water 4 x 4 between the ships, top 2, bed -1; a rim and steps on its far side up to the galleon; two ARCHES in its front wall at its bed | **the idea**. A rubber ball that steers off the throw, or rolls off the castle's west edge, FLOATS: it swims to the rim and climbs the steps to the galleon (the SWIM, section 7). A cannonball sinks to the bed and leaves by the arches |
| G | **the GALLEON** | a deck 8 x 6, the quarterdeck 1.5 up by a companionway, the poop a half step more, the captain's KEY on the poop; three masts; the steel PAD (a cannonball rack) on the quarterdeck's front; her near side open; her starboard bow open onto the pool's rim | the fetch: the key opens the gate in her starboard rail, the plank's way. The quarterdeck is rolled up the companionway and the poop's half step is rolled; the way down is the starboard steps (3/4 and 3/4) |
| K | **the GATE** | one tile in the starboard rail, a picket gate with the ring | the key's door, in sight from the cannon's landing |
| W | **the PLANK** | 1 wide, 7 long, a blower on a perch beside it blowing across it on a GUST (96 of every 256 steps on), flag 0 on its first board, a RUBBER pad on its second | **walk the plank in a crosswind**: go in the calm; a ball on the plank when the gust comes is blown off unless it is past the blower's 4 tiles. 2.5 s of grace from the flag (section 3) |
| J | **the SPRING** | on the plank's last board (480), a gap of one row, then the beach | **spring ashore**: from two boards back or more the landing is the beach's front row, on SAND: dead, no bounce |
| I | **the island** | the beach (sand where the spring lands), a palm stump, a ramp up to the HILL (3 deep, railed at its back), the ROPE BRIDGE west to the LOOKOUT HILL, the path down to the COVE | the run to the X |
| R | **the ROPE BRIDGE** | 4 planks, 1 wide, the 3 nearest the lookout CRACKED; flag 1 on its sound plank | **cross it at speed**: a crack under rubber breaks after 0.5 s on it (CRACK_TR 28 steps), at once under a landing. A pair held from the hill crosses; stopping on it, or a Hop onto it, drops the ball |
| X | **X marks the spot** | a cross of four goal tiles round a fifth in the cove, the cove's clock on a tile of its own east of it | exit 0 |
| B | **the SEABED** (the secret) | out of the arches onto the seabed, 6 x 5; a band of URCHINS (spikes) across it; flag 2 (STEEL) at the arches' foot | urchins pop rubber and are ridden by steel. A cannonball rolls over them |
| Z | **the WRECK** | a listing deck up from the seabed to her poop, the CHEST (a 2 x 2 goal, `hidden`) on it, the wreck's clock on her stern | exit 1, the secret |

## 2. Flags, clocks and the camera

- **Flags (3)**. A flag stands just before what kills (G20), on a tile every ball crosses:

  | | cell | ball | where | before |
  |---|---|---|---|---|
  | 0 | (19, 30) | rubber | the plank's first board, past the gate | the crosswind; then the spring and its gap |
  | 1 | (14, 10) | rubber | the rope bridge's sound plank, off the hill | the three cracked planks |
  | 2 | (22, 39) | steel | the seabed at the arches' foot | the urchins (for rubber) and the seabed's open sides |

  There is no flag on the Minnow (the pen-in's flag 0 stood at the gangplank's head):
  the start IS the respawn there. Nothing on the galleon past the cannon kills but her
  open near side, and a fall there goes back to the start (section 13). NO TRAP passes
  from the start and each flag (section 10).
- **Clocks (4)**, positions FINAL for the art step:

  | | cell | where | serves |
  |---|---|---|---|
  | minnow | (38, 31) | on a post of its own behind the Minnow's far rail, outboard of her sail | G9: the start's window |
  | galleon | (8, 36) | the poop's front-left corner, beside its rail | the key and the poop |
  | cove | (13, 20) | a tile of its own on the cove's east edge, beside the X | exit 0's `finish_clock_rule` |
  | wreck | (25, 48) | a tile of its own on the wreck's stern | exit 1's |

  G9: the start sees clock 0. G10: no two in one window (the compile and `--guide` say
  so on both cards). G11: neither run touches a clock. G12: the longest stretch with no
  clock in view is **5.9 s** on the CGA and **5.2 s** on the Hercules on the route demo,
  **11.8 s** and **8.3 s** on the chest's run (the bound is 15) - MEASURED, `--guide`.
- **The camera** (G2, G3), MEASURED (`--guide`, both runs, both cards):
  - **No flight pans on either card, on either run**: 5 flights each (the cannon's throw,
    exempt; the drop off the poop's half step; the starboard steps; the spring; on the
    chest's run the drops into the pool and down the wreck).
  - **`origin 560` is the one lattice that does it at this width.** The camera's lattice
    is 64 px of the picture, so there are four framings; at `width 104` the reach allows
    only two of them, 544 and 560 (at 528 the void off the galleon's stern corner is
    past the left edge, at 576 the void north of the hill past the right). At 544 the
    spring's flight pans 16 columns on the CGA; at 560, with the spring at 480 and the
    beach's front row sand, none. The SPRING was what decided it: section 11.
  - A wider picture (`width 112`, 896 px) would open the other two framings, but its
    8-byte form would not fit one part (section 10).

## 3. What was MEASURED on the model

`bay/measure.py` (section 15), the PLAY compile of the file as it stands. "The pair" is
two arrows held together, moving the ball along a tile axis.

**The start and the Minnow** (from the start (40, 35), each key held 12 s):

| key | result |
|---|---|
| -x (the way) | down the deck past the hatch, up the ladder onto the castle, off its west edge into the POOL (21, 35), floating: the SWIM. (The cannon's breech is in the castle's middle lane, y 34; the start's lane is y 35) |
| -y | to the far rail (40, 33), at rest |
| U | along the far rail to the mast (36, 33), at rest |
| L, D, +y | off the open near side, 1.3 - 1.7 s |
| R, +x | off the bow's open point, 1.7 - 1.9 s |

From rest on the deck, the pair -x: from the start's lane (38, 35) onto the castle in
2.3 s; from the middle lane (38, 34) into the HATCH in 1.5 s; along the far lane (38, 33)
against the mast; along the near lane (38, 36) against a barrel. Up the ladder from rest
on (31 - 36, 35): onto the castle in 1.6 - 2.4 s.

**The cannon** (from rest on the castle (28, 34), the pair -x into the breech, then a key
held in the flight):

| held in the flight | first landing | at rest | in the air |
|---|---|---|---|
| none, -x | the galleon's foredeck (19, 34), on the cargo net | (14, 34), by the companionway | 1.58 s |
| +x | the pool's rim (21, 34) | (22, 34), on the water: the SWIM | 1.64 s |
| -y | (19, 32), by the gate | (14, 31) | 4.89 s with the bounces down the starboard side |
| +y | (19, 36), by the open near side | FELL (off the near side) | 1.75 s |

**The galleon**: the pair -x alone rolls up the companionway onto the quarterdeck and up
the poop's half step from rest anywhere on the deck: from (16, 35) in 2.4 s, from (12, 35)
in 1.1 s, from (10, 34) in 0.5 s. The key: the pair -y from (8, 35), up the poop's
column 8, takes it in 1.1 s; from column 9 it misses.

**The swim** (rubber in the pool): off the castle's west edge, the pair -x: on the water at
(21, 35), z 1.5, in 1.6 s. From the water (23, 35) the pair -y: on the rim (23, 31) in
2.5 s; from the rim, -x up the steps to the galleon's deck (21, 31), z 4. On the water
every key but one ends at rest on the water or the rim; R floats the ball to the
castle's corner and over the pool's east side (a fall, section 13).

**The plank** (from rest on flag 0, the key's channel open, the pair -y held from phase
d; the gust blows 96 of every 256 steps): onto the beach for d in 172 - 52, **140 of 256
phases, 2.5 s of grace**. One arrow alone (U, or R) never crosses. A cannonball rolled
up to the plank with the key takes the rubber pad on its second board and crosses as
rubber. With no key the gate stops the ball at (19, 32).

**The spring** (480; the pair -y from rest on the plank, calm):

| boards back | the landing (a key held in the flight: -y, none, +x, -x, +y) |
|---|---|
| 1 | short: into the gap, every key |
| 2 | the beach's front row (19, 22), sand, 0.51 - 0.56 s in the air; at rest on the beach's sand (rows 20 - 21) with -y, none, +x and -x; +y held back into the gap |
| 4 | (19, 22), 0.51 s in the air, every key: at rest on the beach (rows 19 - 21) |

A run-up of two boards is the whole requirement, and the landing is dead whatever is
held. (At the pen-in's 640 the landing was (20, 20) and the flight panned: section 11.)

**The rope bridge** (cracks (11 - 13, 10)): the pair -x from rest on the sound plank
(14, 10) crosses in 1.3 s, and from the hill (15 - 19, 10) in 1.6 - 2.3 s. One arrow
alone (L or U) drops off its side. Held 0.18 s and let go, the ball rolls to rest on the
sound plank; held 0.36 s or more and let go, it stops on a crack and falls. A Hop held
with the pair crosses.

**The cannonball** (steel): from the bow's open side (20, 35), the pair +x: on the pool's
bed (21, 35), z -1, in 1.6 s. On the bed (22, 36), the pair +y: out of the arches onto
the seabed (22, 39) in 1.7 s. From flag 2 the pair +y: in the CHEST (exit 1) in 2.8 s,
over the urchins. Every other key but -y drops off the seabed's sides; -y goes back into
the pool. Rubber on an urchin pops.

**Every arrow from rest on every tile** (`held`: 381 tiles, 8 keys held 8 s from 4
phases; rubber with and without the key, steel with the key on the chest's 142 tiles;
28,928 runs): **no tile that no key leaves**. Rubber falls 15,848 times, off 199 tiles,
every one an open edge the sheet chooses: the Minnow's open near side and bow (most:
(42, 33) 320, (43, 35) 224), the island's shores and the two hills' open sides, the
bridge's cracks and the galleon's near side. Steel falls 1,873 times off 52 tiles, the
seabed's and the wreck's open sides and the galleon's near side (most (25, 43) 116).
No fall is off the pool's rim at (24, 31), which the run before the rim's east rail
showed 184 times.

**No softlock** (`soft`: from the start, one arrow or pair held 0.5 - 5.5 s from 4
phases and let go, the key and the ball remembered): 690 states; from 688 a finish with
no fall (the X from 546, the chest from 688); from every one a finish or a fall; **none
stuck**. The two that need a fall first are the Minnow's castle top by the cannon,
(29, 33) and (30, 33), rubber with no key, where every key held leaves by an open edge; the fall respawns the
ball, so it is a lost life and not a lock.

**The two runs** (the compile's autopilot; `--guide`):

| run | steps | s | falls | Hops | flags | exit |
|---|---|---|---|---|---|---|
| the route demo (the `way` points) | 2,107 | 38.6 | 0 | 1 (onto the spring) | 1 of 3 | 0 |
| the chest (`branch CHEST`, `measure.py --chest`) | 1,790 | 32.5 | 0 | 0 | 1 of 3 | 1 |

On the route demo the ball is in the cannon at 6.5 s and on the galleon at 8.0, on the
key at 14, through the gate at 23.5, at the spring at 25.6, on the beach at 26.5, on the
hill at 32, over the bridge at 35 and in the X at 38.6.

## 4. Balls, surfaces, lifts

- **Rubber** is the main ball (G13). **Steel** is the secret's ball, from the cannonball
  rack on the quarterdeck to the chest; a cannonball that wanders onto the plank meets a
  rubber pad on its second board.
- **Water**: one pool, the idea. Rubber floats (top 2), steel sinks (bed -1).
- **Wind**: one gusting blower across the plank (strength 10: rubber is blown off, steel
  a quarter as hard).
- **Surfaces**: SAND in two places, each a dead landing: the CARGO NET where the cannon's
  throw comes down (17 - 20 x 33 - 35), and the BEACH where the spring lands (18 - 20 x
  20 - 22: the landing rows only, so the ball leaves it rolling for the ramp). G16: each is where the ball should stop, and only there.
- **Lifts**: none. The pen-in's lift up the mainmast to the crow's nest is gone
  (section 11).

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the hatch | the open hold along the deck's middle lane | the start's lane, or the far one |
| the cannon | the breech in the castle's middle lane, the galleon across the pool | roll in; hold nothing, or -x: the cargo net. Hold +x: the pool (swim). Hold +y: off the galleon's near side |
| the plank's gust | the blower on its perch, blowing across 4 boards, on and off | (1) go in the calm, from the flag: 2.5 s of grace; (2) wait on the flag and watch it |
| the spring | the spring on the plank's last board, the beach across a gap | arrive from two boards back or more, anything held |
| the rope bridge | 3 planks cracked, 1 sound, a flag on the sound one | (1) the pair, held across, from the flag or from the hill; (2) a Hop held with the pair |
| the urchins (steel's) | a band of spikes across the seabed | steel rides them |

## 6. The place on the curve (CD2)

MEDIUM. Every obstacle is the easy form of its kind and has a flag before it; the
course's demands are reading what a ball does in WATER (the swim is a slower second way,
never a death), timing ONE gust, and arriving at a spring and a bridge with speed.

- **The one new demand**: the same place means different things to different balls.
- **Help given**: a dead landing after every flight (the cargo net, the beach); a flag
  before the plank and the bridge; a rubber pad that undoes a wrong pad; the swim as a
  second way when the throw is mis-steered.
- **Help a later course can remove** (G21): the cargo net (a throw onto plain deck
  bounces); the beach's sand; the plank's 2.5 s of grace; the swim's rim.

## 7. The exits, and the pathway

**Two exits**, and the autopilot reaches each with a complete run (section 3):

- **exit 0, X MARKS THE SPOT**: the route (`way` points).
- **exit 1, THE SUNKEN CHEST**: `branch CHEST`, `hidden`. From the poop (the key taken),
  onto the steel pad on the quarterdeck's front, down to the deck, out through the
  galleon's open starboard bow into the pool, sink, out under the arches, over the
  urchins, up the wreck. The tool's own search over the branch's way points is the run;
  `bay/measure.py --chest DIR` writes it as `DIR/BZDBAY-CHEST.BIN` for `--guide`.
- **The SWIM** (`branch SWIM`) is a second way, not an exit: off the castle into the pool,
  to the rim, up the steps onto the galleon, rejoining the route at the gate.

**What the pathway has to add** (`path.bbc`'s grammar, SPEC.md 141.22.2), when the owner
places the course: a `pad`, its `icon` (section 9), a route keyed (BAY, 0), and a
`secret` route keyed (BAY, 1) - allowed because the chest's goal says `hidden`.

## 9. The art and music wishlist

### The song (for the music agent)

- **Mood**: a harbour at night; a hornpipe at the capstan, sly and cheerful. A pirate's
  jig that sometimes dips its feet in the water.
- **Feel**: 6/8 or a driving 2/4; a bass that rocks like a hull at anchor (a tonic and
  its fifth, a bar each, never still); a tune that climbs the rigging.
- **Moments**: the cannon fires at 6.5 s of the demo; the plank's gust is 96 on, 160 off
  of every 256 steps (4.69 s: two bars at 102.4 beats a minute, as KEEP's song counts
  them, section 16 of KEEP.md); the spring at 25.6 s; the X at 38.6. The chest's run is
  32.5 s and ends under the sea: a muffled cadence (low register, the melody an octave
  down) suits it if the song can tell.
- **On the PC speaker**: the rocking bass IS the arrangement.
- It should not sound like WINDMILL LANE's or CLOCKWORK KEEP's.
- **Length**: a first clear is 50 - 60 s PREDICTED and the limit is 99 s.

### The art (for the art agent)

- **Theme**: a harbour by moonlight. Planked decks, white sails, a sandy island with a
  palm, a wreck with its ribs showing; the sea is the black ground.
- **Clocks** (4, their cells FINAL: section 2): something on each says where the player
  is. Proposed: a SHIP'S BELL on a bracket, its mouth the dial - on the Minnow's post a
  bell on a sloop's rope; on the galleon's poop a bell under a lantern; at the cove a
  bell hung from a crossed pair of oars stuck in the sand; on the wreck a bell green with
  weed. No flat panels (G23).
- **The pen-in's decor that did not fit** (section 11): the palms on the two hills, the
  mizzen's sail, the foremast, the wreck's ribs, the dinghy in the lagoon. The art can
  bring some back as decals ON floors (a palm's shadow, ribs drawn on the wreck's deck),
  which cost blocks and no occluder records; anything a ball can be behind costs records
  in the 8-byte form, which is what binds (section 10).
- **Decals**: rope coils and a capstan on the Minnow; planks drawn on the gangway of the
  ladder; a skull-and-crossbones on the gate; the X itself in red on the cove's sand;
  ripples on the pool; urchins drawn as black spines; a treasure chest on the wreck's
  goal; the cargo net's mesh on its sand.
- **The cannon**: the tube's mouth on the castle's edge wants a cannon's muzzle.
- **The pathway icon** (32 x 24): a ship's hull with a cannon, or the X on a scrap of map.
- **Limits the art has to keep** (the figures below are the refine's, before the art: section 17 has what
  the art left; re-run the compile and `--guide` with both logs after
  any frame, decal or gate file: section 15):
  - **ONE PART, and it is the 8-byte form that binds**: the part is 55,134 bytes of
    65,024 with the song, but its identity form (8-byte records, taken without the song:
    SPEC.md 141.50.3) is 61,771 - **3,253 bytes of room**. Every occluder record the art adds costs 12 bytes across the two forms.
    Past it the course becomes TWO PARTS (SPEC.md 141.30), which the brief refused. The
    way to make room: decals on floors rather than solid things; or remove a mast.
  - **the origin**: `origin 560` is the one lattice that frames every flight (section 2);
    the width is at 104 and cannot grow without crossing the one-part line.
  - **G10**: four clocks, no two in a window.
  - **the masks**: 215 of one table's 256 (41 to spare); past 256 `masks banded`.
  - **the budget**: LZ4 16,484 with the song against the 90 s class's 18,825 (2,341 to spare).

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `keg0` - `keg3`; bay/CLOCKS.md).
MEASURED with it, `BB_CACHE=0`: ONE part, 56,798 bytes in RAM (RECB 4, the song in); the **8-byte form 63,451
+ the song's 1,518 stored = 64,969, 55 under 65,024** (THE BINDING FIGURE, SPEC.md 141.30.4.1: the row below
says 63,555 is "the binding one" with 1,469 to spare, but that leaves the song out - with the stock crystal the
binding figure was 65,073, 49 OVER, two parts; the keg brings it under); 889 blocks, 225 masks, 2,191 records;
LZ4 **18,020** (805 under 18,825); `--strict` rc 0, no warning; the route demo 2,107 steps (38.58 s), COMPLETE;
the chest's run (`measure.py --chest`) 1,790 steps (32.5 s), exit 1; `--guide` with both logs: G1 38.3 s and
32.5 s, G3 5 flights 0 panned, G9, G10, G11, G12 (7.5 / 11.8 s CGA, 5.2 / 8.3 s Hercules). Visibility: 0 of 5
marks below; the route and the route demo 0 hidden stretches; **the chest's recorded run hides the ball for
4.19 s (steps 1,200 - 1,428, cells (21, 34) - (21, 36), behind (22, 36) and its neighbours) and 0.68 s (the
wreck's floor, (24, 46) - (23, 47))** - the same with the stock clock (4.19 s and 0.66 s), so the course's, not
the keg's: REFINE's to fix (COMMON.md's lesson on recorded runs), not done here. Little room is left: 55 bytes.

| check | result |
|---|---|
| the compile (`bbcourse.py -o DIR bay.bbc`, alone: about a minute) | passes, and under `--strict`; no warning, nothing `accept`ed (with the art, `BB_CACHE=0`) |
| the part | ONE part, **56,894 bytes** of 65,024 with the song and the art: map 18,096, 891 blocks, 2,171 occluder records, **228 masks** of 256 (one table, no `masks banded`), grid 7,576, props and song 3,818. Its 8-byte identity form **63,555**, taken without the song (the binding one: **1,469 to spare**). Before the art: 55,134, 803 blocks, 215 masks, identity 61,771 |
| the course budget | LZ4 **17,758** (with the song and the art; `--sizes`) against the 90 s class's 18,825: 1,067 under its class (LZB 14,584). Before the art 16,484 |
| with the KEG clocks (CLOCKS.md; in process, not shipped) | 225 masks, identity 63,451 (1,573 to spare), LZ4 about 18,020; `--strict` clean; the longest wholly-hidden run behind a clock 14 of 16 (the cove's and the wreck's) |
| `noocclude` | written by the sketch over the void no fall reaches (LODE's rule), less the cells the compile reports it does nothing at: no statement is stale |
| the occluder pass | at most 5 records in a block, 31,930 clocks (bound 50,050) |
| visibility | 0 of 5 marks below; 0 hidden stretches over 0.5 s; the steel pad 100% seen |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule`, G9, G10 | pass (the compile) |
| `--guide`, the route demo and the chest's run, both cards | G1 38.3 s and 32.5 s (it divides by 55); G3 5 flights each, 0 panned; G9; G10 4 clocks; G11 none touched; G12 7.5 / 5.2 s and 11.8 / 8.3 s |
| the route demo | 2,107 steps (38.6 s), rubber, COMPLETE, exit 0, 0 falls, 1 Hop - at 25.6 s from (19, 25), the board before the spring: the Hop onto the spring (`measure.py --only exits` prints where each Hop is; re-checked with the art in) |
| the chest's run | 1,790 steps (32.5 s), exit 1, 0 falls, 0 Hops |
| `--selfcheck --only courses,clockvis,clockrule,gate` on this course alone, with the art (2 jobs) | 77 ok, 3 FAIL, every one naming a course a one-course list has not got (TRIAL's clock controls twice, the retired re-stamp's shipped demos) - the same three KEEP.md section 17 records. The whole selfcheck and the camcheck were not re-run: the art moved no floor, prop, clock or way |
| `--selfcheck` on this course alone, at the refine (22 m, 2 jobs) | every report about BAY prints clean: the part, the reach, both cards' lanes (FAST 0 of 6), the props, the clocks in the window on 96% / 97% of the route's frames, the spring's contacts, both branches, the limit, visibility, the clock rule. It ends **rc 1 on four sections that need the shipped list, not this course**: `path` (path.bbc's pads play ROLL, which a list of BAY alone has not got), `pool` (HOP), `clockocc` and `clockdig` (FIRST) |
| `--camcheck` with the 13 shipped, the 9 test courses and BAY (29 m, 2 jobs) | every item ok but one, the DITHER MAP: **1 of 1,908 samples reverses at a tap of 25 steps, and it is not BAY's** - `cam_dither` on BAY alone (both cards, taps 8, 15, 25) finds none. The run before section 11's sand change had 3 there, 2 of them BAY's at (19, 15) (B12). BAY's lines: LATTICE demo CGA 38.58 s, 14 two-row frames, 0 reversals; Hercules 0 and 0; autopilots 0 reversals |

**Not run here, named for the pass that wires the course in** (they are emulator or
soak rows): `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit` (both exits),
`bonanzapath`, `bonanzaring`, `bonanzaperf`, `bonanzagame`. No emulator was booted for
this step.

## 11. What refinement changed, and why

*The prototype is `protos/bay.py` and `protos/bay.bbc`. What a player would notice:*

| | the prototype | as refined | why |
|---|---|---|---|
| **the quay** | a quay and a gangway to the Minnow, the start on the quay | GONE: the start is on the Minnow's foredeck | the picture did not fit ONE part: its 8-byte form was 73,581 bytes; the quay and its rails were 3.6 KB of it. And it was the known weak point: a quay with nothing on it |
| **the Minnow's near side** | railed | OPEN | the rails on the ships' near sides were 2.3 KB of the 8-byte form (front rails stand in front of the ball and are cut into occluder records). It gives the first ship its hazard: the open side and the hatch |
| **the rails** | 2 units high | 1.5 (`height 1.5`) | 1.3 KB of the 8-byte form |
| **the galleon's starboard bow and the pool's east rail** | railed | open | 0.7 KB; the bow open onto the rim is a 2-unit drop or a swim, never a death |
| **the decor** | palms on both hills, the mizzen's sail, the foremast, the wreck's ribs, a dinghy | a palm STUMP on the beach; two masts on the galleon, one with no sail | the palms set the picture's top and stood to the ground as tall pillars; the rest were occluder records. 0.9 KB |
| **the stern castle** | 3/4 up from the deck: a Hop with a 0.2 s window | 1 unit up a 2-tile ladder (a ramp) | the hop was a precision element with nothing to read it by |
| **the poop** | 3/4 up from the quarterdeck: a Hop, 0.02 s window from rest | a half step, rolled | the same |
| **the crow's nest** | a lift up the mainmast | gone | it went nowhere a player needed (G18), and the route waited on it |
| **the cannon** | speed -384 0 768: the throw overflew to the quarterdeck | -384 0 704: the cargo net on the foredeck | the landing was arithmetic; now it is MEASURED for every key held (section 3) |
| **the cargo net** | none | 4 x 3 of sand where the throw comes down | the throw's landing is dead; it does not bounce on into the masts |
| **the dune** | a hump across the beach | gone | from the dead landing on the sand no arrow got over it: the route searched a Hop on it, then on the ramp |
| **the hill** | 4 deep, a bump east, unrailed at its back | 3 deep, railed at its back | the falls off its north-east corner set the picture's right edge past the one camera lattice that frames every flight; the climb from the beach runs into the rail |
| **the spring** | 640, landing (20, 20) on plain beach | 480, landing the front row (19, 22), on sand | G3: the spring's flight panned 8 columns on the CGA and 16 on the Hercules at 640; 512 and 544 still panned the Hercules; 480 with a dead landing pans neither |
| **the rope bridge** | 6 planks, 5 rotten | 4 planks, 3 rotten | the west arm of the island moved 2 tiles east to make the picture narrower; the bridge is the same lesson |
| **the steel pad** | in the galleon's bow, beside the gap to the pool | on the quarterdeck's front by the key (a cannonball rack) | the chest's run from the bow was 23 s, under G1's 25: the secret now takes the key's detour first (32.5 s), and the cannonball rolls the length of the deck to the gap |
| **the beach's sand** | (none: the pen-in's beach was plain) | the landing rows only (20 - 22), a row of plain beach before the ramp | first refined as five rows of sand to the ramp's foot: from rest on it the climb was so slow that a tap against it rolled the ball back down the ramp and turned the camera (`--camcheck`'s DITHER MAP, at (19, 15) on both cards). Off the sand the ball reaches the ramp rolling; the DITHER MAP on BAY is clean, and the part is 224 bytes smaller |
| **the arch** | one, 1 wide | two side by side, 2 wide | a cannonball under water holding a diagonal jammed in a 1-wide arch (the autopilot stalled there, and so would a player) |
| **steel on the plank** | the second answer: steel crosses the gust | CLOSED: a rubber pad on the plank's second board | the plank is rubber's, and the crosswind is its lesson; a cannonball that comes this way is a rubber ball again |
| **flags** | 4 (the gangway's head, the plank, the bridge, the seabed) | 3 | the start is where the gangway's flag was |
| **the picture** | 960 x 800, TWO parts | 832 x 696, ONE part, 55,134 bytes with the song; 215 masks | the brief's |
| **the route demo** | about 49 s | 38.6 s, 1 Hop | the quay and the dune are gone |

**Not changed**: the idea (one pool, two balls); the cannon ship to ship; the plank in
a gusting crosswind; the spring ashore; the rope bridge of cracked planks; X marks the
spot; the secret's shape (sink, the arches, the urchins, the wreck).

**The length.** The route demo is 38.6 s, inside the 30 - 40 s the brief aims at, with a
first clear PREDICTED at 50 - 60 s (the gust's wait alone is 0 - 2.9 s; a swim adds
about 6 s).

## 12. The prototype's weak points, each one's outcome

| | weak point (the prototype's sheet) | outcome |
|---|---|---|
| **W1** | the quay and the first ship have no hazard but barrels | **RESOLVED**: the quay is gone; the Minnow's near side and bow are open and her hold is open along her middle lane. Five of the eight keys held from the start fall (section 3) - section 13 asks whether that is too harsh a first second |
| **W2** | steel can also walk the plank: a second answer, or closed? | **CLOSED**: a rubber pad on the plank's second board. MEASURED: a cannonball with the key crosses as rubber |
| **W3** | the cannon's and the spring's landings were arithmetic | **MEASURED** (section 3) for every key held in the flight, and both land on sand |
| **W4** | the picture is 960 x 800 | **RESOLVED**: 832 x 696, one part (section 11) |
| **W5** | two exits: the autopilot needs a complete run to each | **RESOLVED**: the route demo (exit 0) and `branch CHEST` (exit 1), both complete, both passing `--guide` on both cards |

**Found in refinement**:

| | what | outcome |
|---|---|---|
| **B6** | the draft's route search failed and every compile took four minutes | **RESOLVED**: the hops (castle, poop) became a ladder and a half step; the lift went; the compile is 40 s |
| **B7** | the ONE-part line is the 8-byte identity form's, not the part's (SPEC.md 141.30.4.1): at 63,755 bytes in RAM the course still split, because its 8-byte form was 73,581 | **RESOLVED** by section 11's cuts. It is the binding number for the art (section 9) |
| **B8** | the dune stopped every arrow | **RESOLVED**: gone |
| **B9** | G3: the spring and a Hop on the rope bridge panned | **RESOLVED**: the bridge's way points no longer stop the ball on a crack (the route rolled it); the spring at 480 with a dead landing |
| **B10** | a 1-wide arch under water jams a diagonal | **RESOLVED**: two arches |
| **B11** | G1 refused the chest's 23 s run | **RESOLVED**: the pad by the key |
| **B12** | `--camcheck`'s DITHER MAP: on the climb from the beach (19, 15) a 25-step tap against the ball turned the camera back, on both cards (2 of the whole list's 3 reversing samples) | **RESOLVED**: the sand on the landing rows only (section 11) |

## 13. For the owner's playtest

*What only play can settle. Each is one number or one statement in `bay/sketch.py`.*

1. **The start.** Five of the eight keys held from the start reach the Minnow's open
   edges in under 2 s. A rail along the near side by the start (`guard 37 36 42 37
   side +y`) closes three of them for about 560 bytes of the 8-byte form (a quarter of
   the art's room). Harsh, or the right first lesson for a ship's deck?
2. **The hatch**: three tiles in the middle lane. Readable as a hole?
3. **The cannon**: holding +y in the throw lands by the galleon's open side and rolls off.
   A hazard the player steers into - fair?
4. **The gust**: 2.5 s of grace, the blower in view from the flag. Does the player watch
   it, or go and get blown off once?
5. **The spring**: from one board back it falls short. Does "take a run at it" read?
6. **The rope bridge**: stopping on it drops the ball (0.36 s held and let go). Too
   strict for MEDIUM?
7. **The secret**: is the cannonball rack on the quarterdeck, by the key, invitation
   enough - and does the player see where a cannonball goes (the open bow, the pool)?
8. **The first clear**: 50 - 60 s is PREDICTED.

## 14. Proposed to the owner (the course plays without them)

- **The start's rail** (section 13, item 1).
- **A wider picture**: `width 112` would open all four camera framings. It crossed the
  one-part line when the 8-byte form was about 62,900; at 61,771 it was not measured
  again.
- **The chest locked by the key**: the pad back in the bow (G14: a cannonball beside the
  gap it rolls through) and a ring-keyed gate on the wreck - "the captain's key opens
  the sunken chest" - instead of the pad by the key. A gate one tile wide needs the
  wreck's deck narrowed to it: masks and records.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/bay/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/bay/sketch.py --bbc --force   # apps/bonanza/courses/bay.bbc
python3 tools/bbcourse.py -o DIR apps/bonanza/courses/bay.bbc    # alone: about 40 s; DIR/BZDBAY.BIN is the route demo
python3 docs/plans/bonanza-courses/bay/measure.py --chest DIR    # DIR/BZDBAY-CHEST.BIN: the chest's run, exit 1
python3 tools/bbcourse.py --guide apps/bonanza/courses/bay.bbc --log DIR/BZDBAY.BIN --log DIR/BZDBAY-CHEST.BIN   # G1, G3, G11, G12, both exits
python3 tools/bbmap.py apps/bonanza/courses/bay.bbc -o docs/plans/bonanza-courses/bay/map.png --log DIR/BZDBAY.BIN   # one log; the branches are drawn from the course
python3 docs/plans/bonanza-courses/bay/measure.py                # section 3's numbers, on the model
python3 docs/plans/bonanza-courses/bay/art.py                    # the art's .bba files (sketch.py imports its lines)
BB_CACHE=0 python3 docs/plans/bonanza-courses/bay/art.py --check # the art's places and the sizes (ART.md)
BB_CACHE=0 python3 docs/plans/bonanza-courses/bay/clocks/sheet.py   # the clock study (CLOCKS.md)
```

Take the art's numbers with `BB_CACHE=0`: the compile cache does not notice a changed `.bba` file or a
scratch clock frame.

`bay/sketch.py` writes the `noocclude` statements itself (LODE's rule: the void no fall
reaches), less `NOOC_IDLE`, the cells the compile reports a statement does nothing at;
after a layout change, re-read those off the compile (`c.nooc_idle`) so no statement is
stale. The route demo is the tool's own (the autopilot on the course's `way` points);
the chest's run is the tool's search over `branch CHEST` and nothing ships it.

## 16. The song

*(Done 2026-12-04.)* **A sailor's HORNPIPE in G mixolydian at 102.4 BPM, led by a FIDDLE** (the
only one in the game), `music broadside`: an intro of the bass rocking at anchor and two ship's
bells, then A (the hornpipe, its motif climbing the rigging and coming down through the flat
seventh), B (the set pieces: the cannon's boom and run, the plank's gust and calm - two bars are the
blower's 256-step period - and the spring), C (the motif an octave down on a muffled harp: the
seabed) and A' (an octave up: the crow's nest); a 24-bar loop, 56.2 s. 1,518 bytes packed, 1,529
stored in the part (LZ4 share 1,002). The write-up, what was checked on the host and what to listen
for (nobody has heard it) is [bay/SONG.md](bay/SONG.md).

## 17. The art

*(Done 2026-12-04.)* **Clocks**: of three concepts studied - a POWDER KEG, a ship's BELL, a ship's
WHEEL - the pick is the **keg**, its digits on its white top hoop and its FUSE burning down the
course: long at the Minnow, half at the galleon, a flaring stub at the X, and at the wreck no fuse,
weed and bubbles. It is cheaper than the crystal in masks (-3) and in the identity form (-104), +262
LZ4. It is NOT in `bay.bbc` yet (a frame is tool code, `tools/` is closed to this step): the course
ships the crystal, and [bay/CLOCKS.md](bay/CLOCKS.md) ends with the lift. **Art** (nine pieces, a
line each, [bay/ART.md](bay/ART.md)): the RED JACK on the mainmast, a pennant on the Minnow, a palm's
crown on the beach's stump, a red treasure-map trail to the X, chevrons before the spring and the
rope bridge, a pyramid of cannonballs by the steel pad (the secret's invitation), the wreck's ribs and
a chest beside the hidden goal - all paint, 73 blocks, no mask - and the gate's own art, the RING on a
plaque over two red leaves (+13 masks, the one piece that costs any). **Room left**: 1,469 bytes of
the identity form (1,573 with the keg), 28 masks (31 with the keg), 1,067 LZ4 bytes to the class
(about 805 with the keg). The owner's occluder work and section 13's start rail (about 560 bytes of
the identity form) fit in that.

![the course with its art](bay/picture-cga.png)
