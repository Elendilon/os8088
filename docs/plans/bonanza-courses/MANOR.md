# PROTOTYPE 9, "Hollow Manor" (MANOR): design sheet

*Status: **REFINED** (2026-12-04), the second step of the guide's pipeline
([README.md](README.md) section 3): the prototype of [protos/manor.png](protos/manor.png)
(written by what is now [manor/sketch.py](manor/sketch.py)), fitted to the engine's constraints.
`apps/bonanza/courses/manor.bbc` says `guide` and passes every check a course is held to
(section 10); it is in NO build (no `BZ_COURSES` entry, no pathway pad). `manor/sketch.py`
writes the course (`--bbc --force`) and draws the plan; `manor/measure.py` makes section
3's numbers. Distances are tiles and heights are units; the cells are the engine's own. A
number marked MEASURED was run on the tool's model (`bbcourse.Physics` and its camera),
never on an emulator and never by a player; one marked PREDICTED is arithmetic. Section
11 is what refinement changed and why, section 12 each of the prototype's known weak
points and what became of it, section 13 the owner's playtest list. Section 16 is the
song's (already written), section 17 the art's.*

*ART (2026-12-04, the step after the refine): seven pieces of paint (the walk's sound boards, the bookcase's
books, the ridge's slates, the graves, the cellar's coal, footprints on the gallery, a skull in the crypt) and a
clock study whose pick, a TALLOW CANDLE that burns down the house, is drawn and priced but waits on the tool
(section 17). The two refine leftovers: B11 is CLOSED (the coal chute has no body now), B10 is still OPEN after
eight measured tries (section 12). With the art the course is ONE part of **48,029** bytes with the song, the
binding form **51,638** (**13,386 to spare**), **132 masks**, LZ4 **16,746** against 18,825 (**2,079 under**;
about 1,970 once the candle is in); every check of section 10 still passes.*

**The idea.** **The house teaches one rule and the secret is breaking it.** Every
haunting is a prop used the way a house would use it - TRAPDOORS in the hall (cracks), a
HAUNTED STAIR (timed see-saws), GHOSTS gusting across the gallery (blowers), a BOOKCASE
that is a door (a teleport) - and then the rubber ball BECOMES the ghost (glass) to cross
the COBWEB (a membrane) and rise up the CHIMNEY on its draught to the ridge and the
belfry. The hall's lesson is *never go down a trapdoor*; the secret is the one open
HATCH in it, which drops the ball into the cellar and out by the coal chute to the CRYPT.

| field | value |
|---|---|
| place | prototype 9 of fourteen (HARD); no pad yet (section 7) |
| world | a haunted house in doll's-house cutaway at night: a graveyard, the hall, a stair, a gallery and library, a study with no door, the roof, a bell tower; the cellar and the crypt in FRONT of the hall and lower (one floor a cell) |
| ball | RUBBER from the start. GLASS (the ghost) from the pad in the study to the belfry |
| finishes | TWO: the BELFRY (exit 0, behind the ring-keyed tower door), and the CRYPT (exit 1, `hidden`: the secret, behind the cross-keyed crumbling door) |
| families | `gate glass seesaw spike tube wind` |
| signature pieces | the hall of TRAPDOORS; the HAUNTED STAIR (two timed see-saws in a wave); the GHOSTS on the gallery; the BOOKCASE door; the COBWEB only a ghost crosses; the CHIMNEY's draught; the ridge in the weathercock's gust; the bell |
| target time | 55 - 70 s on a first clear (`target 90`'s class, `limit 99`): PREDICTED. MEASURED on the model: the route demo **38.98 s** (2,129 steps), no fall, no Hop; the run to the crypt **43.7 s** (2,401 steps), no fall, 1 Hop |
| palette | `1 dim` |
| clocks | 3: the graveyard's (the start, the hall and the crypt), the study's, the stair's head (the gallery and the belfry). The stock crystal until the tool has the art step's TALLOW CANDLE ([manor/CLOCKS.md](manor/CLOCKS.md)) |
| song | `music hollowmanor`, its own (section 16) |
| picture | 832 x 616 px (`width 104`, `origin 512`). ONE part, **48,029 bytes** of 65,024 with the song (4-byte form); the form that binds, its 8-byte identity form taken without the song PLUS the song's stored bytes, is **51,638** (**13,386 to spare**); 132 occluder masks in one table; LZ4 **16,746** against the 90 s class's 18,825 (the art in: section 17) |

![the course as built: the engine's own picture, the route demo in red, the crypt's run in cyan](manor/map.png)

![the plan](manor/plan.png)

![in the game's projection](manor/iso.png)

## 1. The course, section by section

```
              BELFRY (exit 0, the bell)          the roof, the weathercock on its dormer
                 | ring door                      /
              RIDGE (1 wide, 10 long) ---- the roof's slope down to the gutter (railed)
                 ^ flag 3 (glass)
              CHIMNEY: the hearth's DRAUGHT lifts the ghost 6 units
                 ^
     STUDY (no door; flag 2, glass pad) --COBWEB (membrane)--> the chimney breast
         ^ the BOOKCASE (teleport)
     LIBRARY -- the alcove                  STAIR's head (flag 1, the crypt's key) -- the stair well
         ^                                     ^ the upper flight (see-saw, seed 208)
     GALLERY (2 wide; two GHOSTS gusting +x)   landing
         ^                                     ^ the lower flight (see-saw, seed 0)
     gallery's head <-------------------------  STAIR's foot
                                               ^
                        HALL OF TRAPDOORS: the walk, two candlesticks, the rug, the HATCH
                                               ^ flag 0 on the mat; the FRONT DOOR (plus)
                                   the step, the KNOCKER (plate)
                                               ^
                                   GRAVEYARD: headstones; START in the lych gate (clock 0)
    the HATCH -> CELLAR (coal heap) -> the COAL CHUTE -> the churchyard's corner -> cross door -> CRYPT (exit 1)
```

| | section | what it does | why |
|---|---|---|---|
| S | **the graveyard** | the START inside the lych gate (a low sill behind it, a post each side), two rows of graves at z 4, four headstones (walls 1.25 high), open edges on its far sides; railed only on the cellar side | the first lesson is that the ground ends: six of the eight keys held from the start reach an edge in 1.5 - 4.9 s (section 3). The line to the door is -x then -y round the headstones |
| D | **the step, the knocker and the front door** | a step half a unit up; the KNOCKER (a plate, `plus`) on it in the line up from the graveyard; the door (a `plus` gate with door art) between two jambs | press the knocker and the door opens: the course's first channel, met in passing on the way in |
| H | **the HALL OF TRAPDOORS** | 6 x 11 at z 5, a thin floated floor. Eight CRACKS (trapdoors), a WALK of eleven sound boards from the door to the stair's foot, two CANDLESTICKS (bumpers) one each side of the walk, a rug (sand) round the open HATCH | a crack under the ball breaks 0.93 s after it comes to rest there (section 3). The walk is the answer; the candlesticks knock a careless ball off it onto the cracks. Flag 0 on the mat |
| W | **the HAUNTED STAIR** | two timed see-saws end to end up the hall's back wall (4 tiles each, period 256, flat 32), a landing between, the head at z 9 with a wall behind it; a tile of void (the STAIR WELL) between the top flight and the gallery | **the wave**: the upper flight's seed is 48 steps behind the lower's, so a ball that rolls on as the lower flight comes down meets the upper one coming down too. 112 of 256 phases carry the ball up each flight; the whole stair from 64 of 64 (waiting as it must) |
| K | **the stair's head** | flag 1; beside it the CROSS key (the crypt's) | every climber takes the crypt's key without knowing what it opens |
| G | **the GALLERY** | 2 wide, z 9, no rail on the stair well's side; two GHOSTS (gusting blowers, strength 10, 48 on and 80 off of every 128 steps, out of step by 96) blowing across it toward the well | **time the gusts**: 152 of 256 phases cross on the open lane, 216 on the wall's (section 3) |
| L | **the LIBRARY** | 5 x 4, bookshelves (walls) on its left; the ALCOVE in them, a low cabinet beside it | the BOOKCASE: the alcove is a teleport into the study |
| Y | **the STUDY** | 3 x 3, no door; the ball comes out of the bookcase (from behind, at (8, 31)) onto the RING key, the GLASS pad beside it, flag 2 (glass) at the cobweb's mouth, the study's clock on a tile of its own in front | the fetch and the change: the ghost's key and the ghost |
| C | **the COBWEB** | a membrane 1 wide, 3 long, from the study to the chimney breast | rubber dies on it; glass crosses in 1.3 s |
| F | **the CHIMNEY** | the breast (5 x 3, z 9) and the HEARTH, its DRAUGHT an updraft (strength 96, top 7, lift) up past the chimney's shoulders and stack to the ridge's foot | **rise on the draught**: glass is lifted from z 9 to the ridge (z 15) in 2.0 - 2.6 s; rubber goes up to z 15 and stops in the flue (section 3) |
| R | **the RIDGE** | 1 wide, 10 long, z 15; the roof's slope in front of it down to a railed gutter; the WEATHERCOCK on its dormer gusting -x off the ridge's back (strength 6, 48 on, 80 off). Flag 3 at its foot | the HARD finale: the length of the ridge in a crosswind, as glass, which breaks if it falls far |
| B | **the BELFRY** | 3 x 3 at z 15, the tower's walls and spire behind; the RING door into it; the BELL (a bumper); the goal (2 tiles) by the bell | exit 0 |
| X | **the HATCH, the CELLAR and the CRYPT** (the secret) | the hatch is a drop tube from the hall down to the cellar (z 2.5) in FRONT of the hall, landing on the COAL HEAP (sand); the COAL CHUTE (a tube) up and out into the churchyard's corner; the CROSS door (crumbling art) into the CRYPT; its goal (2 x 2) `hidden` | exit 1. The one trapdoor that is open is the one to go down |

## 2. Flags, clocks and the camera

- **Flags (4)**, numbered from 0 here (the map, `bbmap.py`, labels them 1 - 4). A flag stands just before what kills (G20), on a tile every ball crosses:

  | | cell | ball | where | before |
  |---|---|---|---|---|
  | 0 | (21, 20) | rubber | the door's mat, inside the door | the hall's trapdoors |
  | 1 | (14, 15) | rubber | the stair's head | the gallery's ghosts |
  | 2 | (10, 30) | glass | the study, at the cobweb's mouth | the cobweb and the chimney |
  | 3 | (8, 23) | glass | the ridge's foot, off the draught | the ridge in the weathercock's gust |

  The stair has no flag of its own: a see-saw refuses a flag's lane beside it, and its
  foot is the hall's end. A fall on the stair goes back to flag 0, a walk of 3 s.
  NO TRAP passes from the start and each flag (section 10).
- **Clocks (3)**, positions FINAL for the art step:

  | | cell | where | serves |
  |---|---|---|---|
  | 0 | (28, 27) | a tile of its own off the graveyard's lower row | G9 (the start's window), the hall's first half, exit 1's `finish_clock_rule` |
  | 1 | (9, 33) | a tile of its own in front of the study's bookcase | the study, the cobweb, the chimney |
  | 2 | (13, 14) | the gallery's head, behind the stair's head | the stair's top, the gallery, exit 0's `finish_clock_rule` |

  G9: the start sees clock 0. G10: no two in one window (the compile and `--guide` say
  so on both cards). G11: neither run touches a clock. G12: the longest stretch with no
  clock in view is **6.5 s** on the CGA and **3.4 s** on the Hercules on the route demo,
  **8.8 s** and **8.9 s** on the crypt's run (the bound is 15) - MEASURED, `--guide`.
  No clock stands in front of a place the ball dwells (section 11: the study's did).
- **The camera** (G2, G3), MEASURED (`--guide`, both recorded runs, both cards): **no
  flight pans** on either card on either run (2 flights on the route demo, 4 on the
  crypt's). Two things made it so (section 11): the hall's WALK (a ball leaving a
  cracking trapdoor is in the air for a few steps, and the camera was panning), and the
  hearth entered moving left on the screen, so the draught's flight ends inside the
  camera's dead zone.

## 3. What was MEASURED on the model

`manor/measure.py` (section 15), the PLAY compile of the file as it stands. "The pair" is
two arrows held together, moving the ball along a tile axis; "a phase" is the step of the
256-step cycle the blowers and the see-saws read.

**The start** (31, 24), each key held 12 s: -x along the lower row to (25, 24), at rest;
+x against the lych gate's sill; **every other key falls, in 1.5 - 4.9 s** (L 4.9, R 2.1,
U 4.1, D 2.5, +y 1.7, -y 1.5).

**The graveyard and the knocker**: from the start -x stops at (26, 24) in 1.6 s and U at
(26, 22) in 2.4 s. From (25, 21) the pair -x presses the knocker (24, 21) in 0.5 s. From
the step (24, 20) the pair -x: door shut, the ball stays at the door; door open, into the
hall (20, 20) in 1.3 s.

**The hall of trapdoors** (8 cracks): a ball at rest on a crack FALLS after **0.93 s**; at
rest on a walk board it stays. From rest on flag 0 (21, 20), each key held 8 s: -x along
the door's row into the hall (15, 20), L to (15, 26) and +x back out to the step (26, 20)
stay up; R, D, +y and -y leave the mat by its open sides in 0.9 - 1.3 s, and U crosses the
hall to (16, 15) and falls off its back at 3.2 s.

**The haunted stair** (two timed see-saws, period 256, flat 32; seeds 0 below and 208
above), the pair -y held from phase d:

| from | up the flight above for | in |
|---|---|---|
| the foot (14, 25) | d in 216 - 68, **112 of 256** | 4.0 - 5.9 s |
| the landing (14, 20) | d in 8 - 116, **112 of 256** | 4.0 - 5.9 s |
| the foot, the whole stair, waiting at each flight's foot as it must | **64 of 64** phases | 5.7 - 10.3 s |

Holding -y on at the head, the wall behind it stops the ball on (14, 15) from every
phase tried. The 144 phases of each flight that miss end the 8 s on the flight itself, on
its top tile ((14, 21) and (14, 16)), not off it: the stair turns a ball back, it does not
kill it.

**The gallery** (two ghosts gusting +x toward the stair well), from rest on the
gallery's head (12, 15), the pair +y held from phase d: into the library for d in
16 - 88 and 144 - 216 (**152 of 256, 2.8 s of grace**); the falls are off (12, 17) and
(12, 18) into the well. Along the wall's lane (x 11): **216 of 256**.

**The bookcase and the study**: from the library (10, 22) the pair -x through the alcove
comes out of the bookcase at (8, 31) in 1.3 s. From the bookcase's mouth (9, 31), each key
held 6 s: L and +y to (9, 32) and U stay (rubber, the ring taken); **R takes the glass pad
and falls off the cobweb's side; D, +x, -x and -y fall off the study's open edges**.

**The cobweb**: from the study's flag the pair -y: rubber FELL at (10, 30) in 0.9 s; glass
across to (10, 26) in 1.3 s.

**The chimney** (glass from rest; to the ridge, z >= 15):

| from | U | -y | -x, none | others |
|---|---|---|---|---|
| the breast (8, 25) | ridge (8, 23) in 2.58 s | ridge (8, 22) in 2.38 s | stays on the breast | off the breast |
| the hearth (8, 24) | ridge (8, 23) in 1.96 s | ridge (8, 22) in 1.96 s | hovers at z 16.4 | blown or rolled off |

Rubber on the hearth with the pair -y rises to z 15 and stops in the flue at (8, 24).

**The ridge** (glass from rest on flag 3, the ring key held, the pair -y held from phase
d, the weathercock gusting -x off the ridge's back): **120 of 256 phases stay on the
ridge** (24 straight into the goal, 96 to (8, 13) in the belfry by the bell, from where
the goal is -x); 136 are blown off, most at (8, 18) by the dormer (80). U held falls at
(8, 22); +x held stays at the foot. Without the ring key the door stops the ball at (8, 15).

**The secret**: from (19, 23) on the rug the pair +y drops through the hatch to the coal
heap (21, 24), z 2.5, in 1.2 s. On the coal heap every key but L stays in the cellar (L
falls off its open side at (21, 26)). From (24, 26) the pair +y into the coal chute (a hole
in the cellar's corner since the art step: B11): out at (25, 28) in 0.9 s. At the crypt's door (27, 28) with no cross key the pair +y stops at
the door; with it, **into the crypt, exit 1**. Beside the chute's mouth with no key, five
of eight keys fall off the corner's open sides.

**Glass's drops**: glass at rest on each of its 48 tiles, each key held: **292 falls, every
one off an edge** - none breaks the ball on a drop that is part of the way.

**Every arrow from rest on every tile** (`held`: 243 tiles, 8 keys held 8 s from 4
phases; rubber with the door open, with and without the crypt's key; glass with the ring
key on the 38 tiles of its way; 16,768 runs; the art step's file): **no tile that no key leaves**. Rubber
falls 10,747 times, off 119 tiles, every one an open edge the sheet chooses: most off the
roof's slope by the gutter's ends ((10, 19) 372, (10, 14) 368), the hall's back and
front corners ((15, 15) 366, (15, 25) 358), the graveyard's far corner ((31, 27) 344) and
the step ((24, 19) 324). Glass falls 950 times off 37 tiles, the study's front ((11, 30)
56, (11, 32) 52), the ridge and the chimney breast.

**No softlock** (`soft`: from the start, one arrow or pair held 0.5 - 5.5 s from 4
phases and let go, the channels and the ball remembered): 651 states (the art step's file); from **every one** a
finish with no fall, the belfry from all 651 and the crypt from all 651; **none stuck**.

**The two runs** (the compile's autopilot; `--guide`):

| run | steps | s | falls | Hops | flags | exit |
|---|---|---|---|---|---|---|
| the route demo (the `way` points) | 2,129 | 38.98 | 0 | 0 | 4 of 4 | 0 |
| the crypt (`branch CRYPT`, `measure.py --crypt`) | 2,401 | 43.7 | 0 | 1 | 2 of 4 | 1 |

On the route demo the ball is at the knocker at 3.3 s, through the door at 4.5, on flag 0
at 5.2, at the stair's foot at 12.8, at the head at 21.0, in the library at 25.1, out of
the bookcase at 27.5, glass at 28.7, over the cobweb by 30.9, up the draught at 32.9 - 34.9,
at the belfry's door at 37.3 and in the goal at 38.7. On the crypt's run the ball is at
the head at 24.9 (it waits a period for the stair), takes the cross key at 26.7, drops
into the hall at 27.1 - 30.7, is in the hatch at 37.9, the cellar at 38.0, in the crypt at 41.4
and in its goal at 43.7 (the art step's file: the chute is a hole now, B11).

`measure.py --only exits` prints each run's Hops and the time each section is first
reached. The route demo has no Hop and takes all four flags; the crypt's one Hop is at
25.6 s on the stair's head (14, 15), turning back off the key for the drop into the hall.

## 4. Balls, surfaces, lifts

- **Rubber** is the main ball (G13), to the study. **Glass** is the ghost: from the pad
  in the study to the belfry (exit 0). The secret is rubber's from end to end.
- **Glass** is what the cobweb needs (a membrane: rubber dies on it) and what the draught
  lifts to the ridge (rubber stops in the flue). On the ridge it is the ball that breaks
  if it falls far: every way off the ridge is a fall anyway.
- **Wind**: three gusting blowers (the two ghosts, the weathercock) and the chimney's
  updraft with `lift` - four of the course's seven wind elements.
- **Surfaces**: SAND twice, each a dead landing: the COAL HEAP where the hatch drops the
  ball (21 - 22 x 23 - 25) and the RUG round the hatch, so a ball reaches the hatch slowly
  and is not thrown across it. G16: each is where the ball should stop.
- **Lifts**: the chimney's updraft (`lift`) is the only one.

## 5. Precision elements, and the answers to each (G4, G22)

| element | what the player sees | the answers (MEASURED, section 3) |
|---|---|---|
| the trapdoors | cracked boards and sound ones; the walk from the door to the stair | (1) the walk, any speed; (2) across the cracks without stopping (0.93 s at rest) |
| the haunted stair | two plates rocking in a wave up the wall | (1) wait at a flight's foot until it comes down and roll on: 112 of 256 phases each; (2) hold -y from the foot: the stair carries the ball up from 64 of 64 phases, turning it back to wait when it must |
| the ghosts | two gusts across the gallery toward the well | (1) the wall's lane: 216 of 256; (2) the open lane: 152 of 256, 2.8 s of grace |
| the bookcase | the alcove in the library's shelves | roll into it |
| the cobweb | a web across the way from the study | be glass (the pad beside the ring key) |
| the draught | the hearth and the flue | as glass, -y or U: the ridge in 2.0 - 2.6 s |
| the ridge's gust | the weathercock on its dormer | (1) go as the gust ends: 120 of 256 phases stay on; (2) stop short of the dormer and wait |
| the secret | the one open trapdoor, a rug round it | roll onto it; the coal heap is soft |

## 6. The place on the curve (CD2)

HARD. Every hazard has a flag before it, but the flags are FEW and the falls are many:
the graveyard's and the study's open edges, a hall where to stop is to fall, a stair that
must be read, two gusting crossings, and a finale as the ball that breaks.

- **The new demands**: becoming a different ball part way (the pad), and using that
  ball's properties as the WAY (the cobweb, the draught), not only as a hazard.
- **Help given**: the walk through the hall; walls at the stair's head and the gallery's
  back; a gutter rail under the roof's slope (a slip costs the climb back, not a life); the
  coal heap's sand; the stair turns a ball back rather than dropping it.
- **Help a later course can remove** (G21): the walk; the stair's head wall; the gutter
  rail; the second lane on the gallery.

## 7. The exits, and the pathway

**Two exits**, and the autopilot reaches each with a complete run (section 3):

- **exit 0, the BELFRY**: the route (`way` points).
- **exit 1, the CRYPT**: `branch CRYPT`, `hidden`. Up the stair for the cross key at its
  head, back down into the hall, along the walk to the HATCH, the coal heap, the chute,
  the cross door. The tool's own search over the branch's way points is the run;
  `manor/measure.py --crypt DIR` writes it as `DIR/BZDMANOR-CRYPT.BIN` for `--guide`.

**What the pathway has to add** (`path.bbc`'s grammar, SPEC.md 142.22.2), when the owner
places the course: a `pad`, its `icon` (section 9), a route keyed (MANOR, 0), and a
`secret` route keyed (MANOR, 1) - allowed because the crypt's goal says `hidden`.

## 8. Patterns for the props it uses first (the guide's section 4)

| prop | what it is for | how it is introduced | easy and hard forms | what to avoid |
|---|---|---|---|---|
| **a cracked floor with a walk** (`prop crack` round sound boards) | a floor that is a hazard only to a ball that stops | a flag on the threshold; the walk from it in sight | easy: a straight walk. Hard: a walk that turns, bumpers either side | a chequer the route must cross: a ball leaving a crack that has started to give is in the air for a few steps, and a panning camera fails G3 (section 11) |
| **the drop tube as a trapdoor** (`tube drop` from a floor cell) | a hole that is a way | a rug of sand round it; out of the main line | landing on sand (easy) or on plain floor | a mouth whose landing tile is not wholly on its face (the tool refuses it); floating the floor the mouth opens on |
| **the teleport as a bookcase** | a room with no door | an alcove in shelves, in the line of the library | the exit onto a key (easy) or beside an edge | a clock or a tall wall directly in front of the exit's first tiles (visibility) |
| **the membrane** with a pad before it | a way only one ball takes | the pad beside the key the ball arrives on, a flag at the membrane's mouth | 1 wide, 3 long | a pad the ball can reach without seeing the membrane |
| **the updraft lift** to a ledge | a climb only glass makes | the hearth at the end of the breast | entered moving AWAY from where the ledge is on the screen (G3, section 11) | a way point centred on the draught: the autopilot hovers there for seconds |
| **two timed see-saws in a wave** | a stair that must be read | a wall behind the head | seeds apart so a held key climbs | a flag on a landing between see-saws (lanes collide); a way point on a plate |

## 9. The art and music wishlist

### The song (for the music agent)

Done before this step, from the prototype's sheet: section 16. Its sections are named for
set pieces, not timed to them, so the refined order needs nothing moved. For the record,
the moments on the route demo: the knocker at 3.3 s, the trapdoors 5 - 12, the stair 12.8 -
21, the ghosts 22 - 25, the bookcase 27.5, the ghost (glass) 28.7, the draught 32.9 - 34.9,
the ridge 35 - 37, the bell at 38.7. The crypt's run is 42.9 s and ends below ground.

### The art (for the art agent)

- **Theme**: a haunted house by moonlight, a cutaway: panelled walls, bare boards in the
  hall, a threadbare red rug, bookshelves, a cold hearth, slates on the roof, a graveyard
  in front. The palette is `1 dim`.
- **Clocks** (3, their cells FINAL: section 2): something on each says where the player
  is. Proposed: a GRANDFATHER CLOCK - a leaning one among the graves, a mantel clock on
  the study's tile, a long-case clock at the stair's head. No flat panels (G23).
- **Decals** (paint on floors costs blocks and no occluder records): grave mounds and
  moss in the graveyard; the walk's boards drawn sound and the trapdoors' hinges; the rug's
  pattern; the hatch's ring pull; footprints in the dust up the gallery; the bookcase's
  spines; a pentacle or a scorch on the hearth; slates on the ridge; the cellar's coal.
- **Gates**: the front door (`plus`, door art), the tower door (`ring`, door art) and the
  crypt's door (`cross`, crumble art) each want their own art: a knocker on the front door,
  a bell on the tower's, a skull over the crypt's.
- **Pieces that stand up** (occluder records: each costs bytes in the 8-byte form): a
  weathercock on its dormer; the bell in its frame; candlesticks for the bumpers; a
  ghost's sheet over each gallery blower; a cobweb drawn over the membrane.
- **The pathway icon** (32 x 24): the house's gable with a lit window, or a ghost.
- **Limits the art has to keep** (the figures are the refine's, before the art; re-run
  the compile, `--guide` with both logs and `measure.py --only audit` after any piece:
  section 15):
  - **ONE PART, and the form that binds is the 8-byte identity form plus the song**
    (SPEC.md 142.30.4.1, 142.50.3; NOTE-1526): **50,126 of 65,024, 14,898 to spare** -
    far more than the 2,500 the owner's occluder work needs. Every occluder record costs 8
    bytes there, every paint block 16.
  - **the budget binds first here**: LZ4 **15,457** with the song against the 90 s class's
    18,825 - **3,368 bytes of LZ4 for the art**, which on KEEP's and BAY's showing is the
    whole of a full set of art. That is the number to spend against.
  - **the RAM part**: 46,525 with the song of 65,024 (18,499 spare: not binding).
  - **G10**: three clocks, no two in a window; **G12** is tight on the route demo's
    hall-to-stair stretch only if a clock moves.
  - **the masks**: 134 of one table's 256 (122 to spare).
  - **visibility**: a piece that stands up in front of the bookcase's exit, the glass pad
    or the stair must be checked on the RECORDED runs (`measure.py --only audit`).

## 10. What the course passes (MEASURED, the file as it stands)

**The clock pick is INSTALLED** (2026-12-04, the clock integration pass: `tallow0` - `tallow2`;
manor/CLOCKS.md). MEASURED with it, `BB_CACHE=0`: ONE part, **47,965** bytes in RAM (RECB 4, the song in); the
**8-byte form 49,937 + the song's 1,661 stored = 51,598, 13,426 under 65,024** (the binding figure; 51,638 with
the stock crystal); 862 blocks, **135** masks, 997 records; LZ4 **16,856** with the song (1,969 under 18,825);
`--strict` rc 0, no warning; the route demo 2,129 steps (38.98 s), COMPLETE; the crypt's run (`measure.py
--crypt`) 2,401 steps (43.7 s), exit 1; `--guide` over both logs: G1 38.7 / 43.7 s, G3 2 / 4 flights 0 panned,
G9, G10, G11 no clock touched, G12 6.5 / 8.8 s CGA and 3.4 / 8.9 s Hercules. Visibility: 0 of 7 marks below, 0
hidden stretches over 0.5 s on the route, the route demo and the crypt's run.

| check | result |
|---|---|
| the compile (`bbcourse.py --strict -o DIR manor.bbc`, alone: about two minutes on this box) | passes under `--strict`; **no warning**, nothing `accept`ed |
| the part | ONE part, **48,029 bytes** of 65,024 with the song (4-byte form): map 16,016, 871 blocks, 983 occluder records, **132 masks** of 256 (one table), grid 4,931, props and song 6,502 (the refine's: 46,525, 775 blocks, 134 masks) |
| THE FORM THAT BINDS | the 8-byte identity form without the song, **49,977**, plus the song's **1,661** stored: **51,638** of 65,024, **13,386 to spare** (`measure.py --only audit`; the refine's 50,126) |
| the course budget | LZ4 **16,746** (with the song; `--sizes`) against the 90 s class's 18,825: **2,079 under** (the refine's 15,457; the art spent about 1,410 and the chute gave 132 back) |
| `noocclude` | written by the sketch over the void no fall reaches (LODE's rule), less `NOOC_IDLE`, the cells the compile reports it does nothing at: no statement is stale, no warning |
| the occluder pass | at most 6 records in a block, 33,330 clocks (bound 50,050) |
| visibility, the route audit | 0 of 7 marks below; 0 hidden stretches over 0.5 s |
| visibility, the RECORDED runs (NOTE-1526) | `measure.py --only audit` on BZDMANOR.BIN and BZDMANOR-CRYPT.BIN: 0 of 7 marks below and **0 hidden stretches over 0.5 s on either**; the ball over half hidden on 19 steps of the demo's 2,129 and 14 of the crypt's 2,401, never wholly. The same with the candle clocks installed in-process (section 17) |
| NO TRAP, `finish_reach_rule`, `finish_clock_rule`, G9, G10 | pass (the compile) |
| `--guide`, the route demo and the crypt's run, both cards | G1 38.7 s and 43.7 s; G3 2 and 4 flights, **0 panned** on both cards; G9; G10 3 clocks; G11 none touched; G12 6.5 / 3.4 s and 8.8 / 8.9 s (the same with the candle clocks) |
| the camera on its own demos (`cam_dither`, both cards, taps 8, 15, 25) | on the route demo and the crypt's run, each alone: the Hercules **0 reversing samples** at every tap; the CGA 0 at taps 8 and 15 and **1 of 55 (and 1 of 65) at tap 25**, the same sample on both runs: frame 1223 (20.4 s), on the stair's upper flight (14, 18). A 25-step tap against a ball on a rocking plate rolls it back down the plate and the camera turns with it; the control does not. **OPEN** (section 12, B10): the lead's whole-list `--camcheck` will show it |
| the route demo | 2,129 steps (38.98 s), rubber, COMPLETE, exit 0, 0 falls, 0 Hops |
| the crypt's run | 2,401 steps (43.7 s), exit 1, 0 falls, 1 Hop (the chute's change, B11: it was 2,362) |
| `--selfcheck --only ...` on this course alone (2 jobs, in batches) | three batches, 29 sections (`courses gaps routes clockvis flags hud demos4 inc`; `compact dither budget clockrule av guard kit width`; `blocks camcheck camstop reachpath gate spike tilt turn wind teleport tlocc unocclude nohide`), `path`, `pool`, `clockocc` and `clockdig` left out: **382 items ok, 10 FAIL**. Nine name what a one-course list has not got, the reds BAY's and KEEP's sheets record: an AUTHOR course, a lift's slab, the retired re-stamp's shipped demos, TRIAL's clocks (twice), path.bbc's ROLL, MILL's `stop` (twice), the reach's red arm. **One is MANOR's own and OPEN** (section 12, B11): section `courses` item 3, *the exit MOUTHS*, whose own checks pass (1 tube mouth on the glass, the ball standing in it, 1 body wall a whole column, nothing bitten) but whose NEGATIVE CONTROL finds nothing to bite: "0 bitten without the rule, of 1 the floating look draws" - the case the tool's comment of 2026-12-03 describes for KEEP's pipe, on one tube body cell here |
| `--selfcheck --only ...` again, the ART step's file (2 jobs) | `courses` on the committed file: **28 ok, 0 FAIL** - item 3, the exit MOUTHS, green ("0 bitten without the rule, of 0 the floating look draws": B11 closed). On the file one rail cell shorter: `courses clockvis clockrule gate blocks unocclude nohide` 100 ok, 3 FAIL, all three the one-course list's (the retired re-stamp's demos, TRIAL's and MOON's finish controls); `art budget compact` 41 ok, 0 FAIL |

**Not run here, named for the pass that wires the course in** (they are emulator or
soak rows): `bonanzacourse`, `bonanzaphyshost`, `bonanzaexit` (both exits),
`bonanzapath`, `bonanzaring`, `bonanzaperf`, `bonanzagame`. No emulator was booted for
this step, and the whole-list `--camcheck` was not run (the lead runs it once).

## 11. What refinement changed, and why

*The prototype is `protos/manor.bbc` and `protos/manor.png`; its script is now
`manor/sketch.py`. What a player would notice:*

| | the prototype | as refined | why |
|---|---|---|---|
| **the picture** | 960 x 656 (`width 120`), TWO parts, LZ4 19,767 (over the class's 18,825), the timeline 65.9 s and the route not complete | 832 x 616, ONE part, LZ4 15,457, the route demo 39 s COMPLETE | the brief's. The graveyard shortened, the front door brought up to row 20, the left wing's rows closed up, the study 3 x 3, the lane gone |
| **the guard rails** | the hall's, the belfry's, the library's, the mat's | the gutter, the cellar's and the graveyard's cellar side only | rails are cut into occluder records and blocks: removing fifteen saved about 2.8 KB of LZ4, 164 blocks and 58 masks. The open edges are HARD's |
| **the haunted stair** | three see-saws | two, timed as a WAVE (seeds 0 and 208): a held -y climbs | three did not fit the shortened hall; the wave is what makes a held key readable |
| **the stair well** | the gallery beside the top flight | a tile of void between them | the top flight let the ball step sideways onto the gallery: the stair is now left at its head and nowhere else |
| **the stair's head** | open behind | a wall behind it | a held -y rode off the head's back |
| **the crypt's key** | in the cellar | by the stair's head (the CROSS key, `branch CRYPT` fetches it) | the crypt's run from the hatch was 18.9 s, under G1's 25: the secret now climbs the stair first (42.9 s), and every climber has the key without knowing it |
| **the cellar** | under the hall (refused: one floor a cell) | in FRONT of the hall and lower (z 2.5), its back wall under the porch, its front a floated slab | the engine's rule; the slab keeps the chute's mouth in view |
| **the hall's floor** | a chequer of cracks: sound tiles touch only at corners | eight cracks round a WALK of eleven sound boards, a candlestick each side | G3 on the RECORDED route demo (NOTE-1526): a ball leaving a crack that had begun to give was in the air for a few steps, and on the Hercules the camera was panning through the hall. The prototype's sheet already feared the chequer was "harsher than HARD" |
| **the candlesticks** | none | two bumpers, on squares a crack's lane does not touch | the walk's hazard |
| **the hearth** | entered from the breast moving -y | entered from the breast's right, moving -x | G3: the draught's flight ended 6 columns into a pan |
| **the clocks** | 4 | 3: the graveyard's moved up a row; the bell's moved to the stair's head; the study's out of the study onto its own tile | G12 on the recorded runs (a 21 - 22 s stretch with no clock from the hall to the study); and the study's clock stood in FRONT of the glass pad, hiding the ball for 0.95 s on the recorded demo |
| **the flags** | | 4: the mat, the stair's head, the study, the ridge's foot | a flag's lane may not touch a see-saw's: the stair keeps none |
| **the route demo** | not complete | 38.98 s, COMPLETE | |
| **the coal chute** (the art step) | a pipe 3 cells long, its body over the void | a hole in the cellar's corner that comes up on the churchyard's (`tube keep 24 28 25 28`, no body); the cellar's front rail one cell longer, to the hole | B11 (section 12): the exit mouths' negative control had nothing to bite at the body's cell; the rail, because the old chute's mouth had been the cellar's front edge there |

**Not changed**: the idea (the one trapdoor that is open); trapdoors, the haunted stair,
the ghosts, the bookcase, the cobweb, the draught, the ridge, the bell; the secret's shape.

## 12. The prototype's weak points, each one's outcome

| | weak point (the prototype's sheet, `protos/README.md`) | outcome |
|---|---|---|
| **W1** | one floor a cell: the cellar cannot be under the hall | **RESOLVED**: in front of the hall and lower; the hatch is a drop tube |
| **W2** | the hall may be harsher than HARD: sound tiles touch only at corners | **RESOLVED**: a walk of sound boards (section 11) |
| **W3** | the picture did not fit one part and the budget | **RESOLVED**: one part, LZ4 3,368 under the class |
| **W4** | two exits: the autopilot needs a complete run to each | **RESOLVED**: the route demo and `branch CRYPT`, both complete, both passing `--guide` on both cards |

**Found in refinement**:

| | what | outcome |
|---|---|---|
| **B5** | the crypt's run was under G1's 25 s | **RESOLVED**: the cross key by the stair's head |
| **B6** | a checkpoint lane beside a see-saw, a crack's lane over a bumper | **RESOLVED**: flag 1 at the head; the bumpers on squares no crack's lane touches |
| **B7** | the plate was hidden: the cellar's floor overwrote the step | **RESOLVED**: the cellar starts at row 23 |
| **B8** | the hatch's mouth not wholly on its face once the cellar floated | **RESOLVED**: only the cellar's front rows float |
| **B9** | G3 and G12 on the RECORDED runs (NOTE-1526), and a 0.95 s hidden stretch at the glass pad | **RESOLVED**: section 11's last four rows |
| **B10** | the DITHER MAP: one sample at tap 25 on the CGA reverses the camera, on the stair's upper flight (14, 18), both runs | **OPEN, tried (the art step)**: a rocking plate rolls a tapped ball back; the control does not. MEASURED on scratch files, the CGA's tap 25 on both runs: the upper flight's seed 200, 204, 206, 212 or 216 (the lower's 0) clears it, but 200, 212 and 216 cost the route demo a whole stair cycle (38.7 -> 44 s), and 204 and 206 keep the route at 38.7 s but cost a HELD climb from the foot a cycle (the whole stair 5.7 - 10.3 s -> 9.5 - 14.2 s: the wave broken); 207 keeps the wave and the sample. Both seeds shifted together, which keeps the wave by construction: 4/212 and 254/206 keep the sample (frames 1219, 1225), 252/204 costs the route a cycle, 8/216 fails G3 (a pan in the hearth's flight). The sample comes with the wave, so the stair keeps 0/208: the wave is the set piece. A lip or a sand tile on a flight changes the stair's physics everywhere and was not tried. The lead's whole-list camcheck will show it red |
| **B11** | `--selfcheck` `courses` item 3: the exit mouths' negative control has nothing to bite on one tube body cell | **RESOLVED (the art step)**: the cell was (25, 28), the coal chute's body over the void beside the churchyard's corner. Not CANDY's case (CANDY's mouth was off the glass; here the item's own checks passed): the look WITHOUT the rule did not bite either, because the corner beside the cell stands higher, so the control had nothing to bite, and the tool exempts only a cell where the floating look draws no column. A chute one cell shorter moved the same thing to (24, 28); the chute with NO body (`tube keep 24 28 25 28`: a hole in the cellar's corner that comes up on the churchyard's) has no body cell, and the item is green (`--selfcheck --only courses`: "0 bitten without the rule, of 0 the floating look draws"). The cellar's front rail is one cell longer, to the hole: the old chute's mouth had been that edge, and `measure.py` found it open. The crypt's run 43.7 s, exit 1. (The tool's exemption could also cover a cell whose look without the rule is already whole: for the lead) |

## 13. For the owner's playtest

*What only play can settle. Each is one number or one statement in `manor/sketch.py`.*

1. **The start.** Six of the eight keys held from the start reach the graveyard's open
   edges in 1.5 - 4.9 s. Harsh for a first second, even for HARD?
2. **The mat**: flag 0 is on a 1-wide mat with open sides; four of the eight keys held
   from it fall in about 1 s. A rail would cost occluder bytes, but there are 3 KB of
   LZ4 to spend.
3. **The trapdoors**: 0.93 s at rest. Is the walk readable as the safe way?
4. **The stair**: does the wave read? A player who waits at each flight's foot always
   climbs; one who rushes is turned back.
5. **The ghosts**: 2.8 s of grace on the open lane.
6. **The study**: five of eight keys from the bookcase's mouth fall. It is a small room
   with no door; does the player look before rolling?
7. **The ridge**: 120 of 256 phases stay on with the pair held from the flag; the rest are
   blown off as glass. The hardest moment, at the end - the right place, or too much?
8. **The secret**: is a rug round the only open trapdoor invitation enough?
9. **The first clear**: 55 - 70 s is PREDICTED.

## 14. Proposed to the owner (the course plays without them)

- **Rails on the mat and on the study's front** (section 13, items 2 and 6), now that
  the binding size has room: each is a few hundred bytes of the 8-byte form and of LZ4.
- **The third see-saw back** (the prototype's), if the hall is lengthened by a row: the
  wave with three plates.
- **A flag on the stair's landing**: refused by the engine beside a see-saw; a landing a
  tile longer would take one.

## 15. How the pictures and the course are made

```
python3 docs/plans/bonanza-courses/manor/sketch.py                 # plan.png, iso.png
python3 docs/plans/bonanza-courses/manor/sketch.py --bbc --force   # apps/bonanza/courses/manor.bbc
python3 tools/bbcourse.py --strict -o DIR apps/bonanza/courses/manor.bbc   # about two minutes; DIR/BZDMANOR.BIN is the route demo
python3 docs/plans/bonanza-courses/manor/measure.py --crypt DIR    # DIR/BZDMANOR-CRYPT.BIN: the crypt's run, exit 1
python3 tools/bbcourse.py --guide apps/bonanza/courses/manor.bbc --log DIR/BZDMANOR.BIN --log DIR/BZDMANOR-CRYPT.BIN   # G1, G3, G11, G12
python3 docs/plans/bonanza-courses/manor/measure.py --only audit --log DIR/BZDMANOR.BIN --log DIR/BZDMANOR-CRYPT.BIN  # the binding size, visibility and the camera on the recorded runs
python3 tools/bbmap.py apps/bonanza/courses/manor.bbc -o docs/plans/bonanza-courses/manor/map.png --log DIR/BZDMANOR.BIN
python3 docs/plans/bonanza-courses/manor/measure.py                # section 3's numbers, on the model
python3 docs/plans/bonanza-courses/manor/art.py --check --png docs/plans/bonanza-courses/manor   # the art (section 17): the .bba files, the pictures
BB_CACHE=0 python3 docs/plans/bonanza-courses/manor/art.py --price DIR                          # what each piece costs
BB_CACHE=0 JOBS=2 CLOCKKIT_CACHE=DIR python3 docs/plans/bonanza-courses/manor/clocks/sheet.py   # the clock study
```

Take every art number with `BB_CACHE=0`: the compile cache does not notice a changed `.bba` file.

`manor/sketch.py` writes the `noocclude` statements itself (LODE's and BAY's rule: the
void no fall reaches), less `NOOC_IDLE`, the cells the compile reports a statement does
nothing at; after a layout change, re-read those off the compile (`c.nooc_idle`) so no
statement is stale. The route demo is the tool's own (the autopilot on the course's `way`
points); the crypt's run is the tool's search over `branch CRYPT` and nothing ships it.

## 16. The song

*(Written 2026-12-04, before this step; NOT YET HEARD.)* `music hollowmanor`: C harmonic
minor, a tune that tiptoes and then floats, the diminished seventh its haunting chord.
The write-up is [manor/SONG.md](manor/SONG.md).

## 17. The art

*(The art step, 2026-12-04.)* Seven pieces of PAINT, no mask among them: the WALK's sound boards through the hall
of trapdoors (the hall's answer, drawn), BOOKS on the bookcase that is a door and on the study's shelves behind
it, SLATES on the ridge, a GRAVE and a cross at each headstone, COAL on the cellar's heap, FOOTPRINTS in the dust
along the gallery's safer lane, a SKULL in the crypt; together about 1,410 LZ4 and 1,680 bytes of the binding
form. The gates keep the tool's `door` and `crumble`. The clock study picked a TALLOW CANDLE that burns down the
house (tall at the graveyard, half at the stair's head, a guttering stub in the study): +87 LZ4 against the
crystal, and it hides the ball less than the crystal does. It is drawn and checked in `manor/clocks/frames.py`
and waits on the tool's serial pass. About 1,970 LZ4 bytes stay for the owner. The write-ups are
[manor/ART.md](manor/ART.md) (each piece, its price, what was struck and why) and
[manor/CLOCKS.md](manor/CLOCKS.md) (the three concepts and what installing the candle takes).
