# BOUNCE BONANZA: fourteen course prototypes (2026-12-04)

*The owner's brief: "Prototype 14 courses ... these can just be images for now, until I decide on what should go
further. 7 medium difficulty, and 7 difficult. ~2 of each with multiple exits. ~3/4ths of them using multiple
ball types. Innovative, fun courses - things that use props in interesting ways, with visually attractive
presentations. Similar in length to castle, keep, windmill (~50-60 s for the autopilot, 90 s for a normal
player). ~20KB each in disk size, factoring in art/sound and my own manual cleanup of occluders similar to
keep's."*

This folder is the answer: one SHEET a course (`<tag>.png`), an index of all fourteen (`index.png`), and the
script and draft behind each sheet. It is a PEN-IN ([../README.md](../README.md) section 3, step 1) taken one
step further than a paper sketch, and nothing here is in any build.

## What a sheet is, and is not

Each `<tag>.py` lays its course with the pen-in kit ([../penkit.py](../penkit.py)) through
[protokit.py](protokit.py), which

1. writes a DRAFT course, `<tag>.bbc` (here, not in `apps/bonanza/courses/`: no `guide`, no `BZ_COURSES` entry),
2. has the course builder's own picture job (`tools/bbedjob.py picture`, the play-only compile) draw it - so
   the picture on a sheet is **the engine's own CGA art in the course's palette**, floors, props and all, and
3. composes the sheet: that picture at 2x, the INTENDED route (red) and branches over it, numbered beats with
   their legend, and the facts a pick needs.

A sheet is NOT a checked course. The draft compiles, so every floor, prop and statement on it is one the
engine has; but no autopilot has run it, there is no softlock check, no occluder pass, no guide check and no
song or custom art. What a sheet's numbers are:

| on the sheet | what it is |
|---|---|
| ROUTE, "about N s" | the drawn route's length in tiles / 2.5. CASTLE's shipped demo is 138 tiles of `way` in 3,027 steps (55 s); KEEP's `way` list is 115 tiles, MILL's 154. PREDICTED, not run |
| DISK, "about N KB" | the play-only compile packed as a part is (LZB) + 4.5 KB. KEEP so compiled packs to 13.3 KB against 18.4 KB shipped: the difference is its occluder records and masks after the owner's cleanup, and its song. PREDICTED. Custom art (clock frames, signs, decals: KEEP's is about 2 KB of blocks) is not in it |
| the picture | MEASURED: it is what the compiler drew |

To rebuild a sheet: `python3 <tag>.py --size` (about ten seconds; up to a minute for the size). The index:
`python3 protokit.py index`.

## The fourteen

| # | tag | course | level | balls | exits | the idea in a line |
|---|---|---|---|---|---|---|
| 1 | BAY | Broadside Bay | MEDIUM | rubber, steel | 2 (1 secret) | fired ship to ship by a deck cannon; the harbour pool floats rubber and sinks the cannonball to a sunken chest |
| 2 | BTOP | The Big Top | MEDIUM | rubber, steel, glass | 1 | a circus of acts: human cannonball into the net, a trampoline chain, the teeterboard, and a tightrope each ball walks differently |
| 3 | PIN | Pinball Palace | MEDIUM | steel, rubber | 1 | the course IS a pinball table: plunger, bumpers, slingshots, saucers that kick out, a magna-save |
| 4 | REGAT | Glacier Regatta | MEDIUM | rubber, glass, steel | 1 | ice + wind = sailing: glass is the yacht with the wind behind it, steel the anchor into it |
| 5 | HEDGE | Hedgehop Gardens | MEDIUM | rubber | 1 | a garden maze whose hedges are a ladder of heights: the better the Hop, the straighter the line |
| 6 | CANDY | Sugar Rush | MEDIUM | rubber | 1 | a flow course: gumdrop humps, jelly trampolines, a liquorice chute, lollipop bumpers |
| 7 | RAIL | Roundhouse Junction | MEDIUM | rubber, steel | 2 | a model railway: level crossings, a tunnel, and a roundhouse turntable that deals the ball onto one of two lines |
| 8 | CINDR | Mount Cinder | HARD | rubber, steel, glass | 1 | climb a volcano: geysers, a lava field only steel can walk, thermals only glass can ride, down the crater and out its side |
| 9 | MANOR | Hollow Manor | HARD | rubber, glass | 2 (1 secret) | a haunted house: trapdoors, a stair that will not keep still, a bookcase that is a door, cobwebs only a ghost crosses |
| 10 | TEMPL | The Sunken Temple | HARD | rubber, steel | 1 | one pool crossed twice: over it as rubber, UNDER it as steel to press the plate that lowers rubber's bridge |
| 11 | SPINE | Dragon's Spine | HARD | rubber, steel | 1 | run the dragon's back while its spines ripple in a wave; steel can walk the spines but cannot jump the gaps |
| 12 | PAGOD | Porcelain Pagoda | HARD | rubber, glass | 1 | climb as rubber, come down as glass: five roofs, and no drop may be more than the glass can take |
| 13 | ALCH | The Alchemist's Scales | HARD | rubber, steel, glass | 2 (1 secret) | a see-saw weighs the ball: steel tips it at once, glass is across before it moves - three balls, one machine, two ways out |
| 14 | FLUME | Thunder Flume | HARD | rubber | 1 | a log flume taken at speed: banked chutes, rapids, a broken trestle to jump, the waterfall |

Seven MEDIUM and seven HARD; four with two exits (two of each level); eleven of fourteen play more than one
ball.

## Reading the fourteen against the brief

| the brief | as built |
|---|---|
| 7 medium, 7 difficult | 7 MEDIUM (1 - 7), 7 HARD (8 - 14) |
| about 2 of each with multiple exits | BAY and RAIL (MEDIUM), MANOR and ALCH (HARD). Three of the four second exits are secrets; RAIL's two are equals, chosen on the turntable |
| about 3/4 using more than one ball | 11 of 14. HEDGE, CANDY and FLUME are rubber's alone, and each is about something only rubber does (the Hop ladder, flow, speed) |
| 50 - 60 s for the autopilot | drawn routes of 117 - 142 tiles, which is 47 - 57 s at CASTLE's pace. KEEP is 115 tiles and MILL 154, so all fourteen are inside the shipped three. PREDICTED, and it counts no waiting: a turntable, a lift, a timed bridge or a swim each add seconds the figure does not have |
| about 20 KB each, with art, sound and occluder cleanup | 12 - 16 KB predicted, song and cleaned occluders included; custom art is not, and KEEP's is about 2 KB. So 14 - 18 KB, every one UNDER the 20, with 2 - 6 KB each to spend. None needs cutting to fit; the four at 12 KB (HEDGE, CINDR, TEMPL, PAGOD) have the most room to grow |
| props used in interesting ways | the table below names each course's one idea. Eight of them turn on what a prop does to ONE ball: water (BAY, TEMPL), wind (REGAT, BTOP), spikes (CINDR, SPINE), the see-saw's weight (ALCH, PAGOD) |

## As built

Every figure but the picture is PREDICTED (see the table at the top). Nothing here has been played: every
spring speed, timer, wind strength and jump is arithmetic from SPEC.md 142's constants.

| # | tag | route | autopilot | disk | palette | branches drawn | what the sheet does not settle |
|---|---|---|---|---|---|---|---|
| 1 | BAY | 122 tiles | 49 s | 15 KB | 2 ground 1 | SWIM 8, CHEST 21 (the secret), NEST 2 | the quay and the Minnow have no hazard but barrels; steel can walk the plank too, which the sheet keeps as a second answer |
| 2 | BTOP | 120 | 48 s | 14 KB | 2 ground 1 | STEEL 27, GLASS 16, LEAP 8 | the three wires are not a strict lock: glass can probably hop the low wire. Few rails for a MEDIUM |
| 3 | PIN | 142 | 57 s | 14 KB | 1 | BONUS 14 | laid square to the SCREEN with `floor box` (142.24.4), so most cells are split and a `way` list is refused: its guide needs real work. No outlanes: the drain is the gap round the flippers |
| 4 | REGAT | 118 | 47 s | 15 KB | 1 ground 1 | - | wind is capped at ground speed, so the tailwind is acceleration on ice, not extra speed, and the crevasse is not a strict glass gate. Picture 960 x 832, over the 900 x 700 guide (so is SPINE) |
| 5 | HEDGE | 141 | 56 s | 12 KB | 0 ground 1 | GOLD 54, SWIM 10 | a wall has no top, so a hoppable hedge is a raised floor one tile thick, topped with ice for the look (a ball that makes the height slides off). The long way is gentle: only the thorns kill |
| 6 | CANDY | 129 | 52 s | 16 KB | 1 ground 1 | LACE 20 (the walk under the jellies) | bounce floors add no energy, so a spring starts the jelly chain. First flag 35 tiles in. Picture 896 x 904, the tallest |
| 7 | RAIL | 119 | 47 s | 14 KB | 2 ground 1 | COAST 26 (exit 1) | the roundhouse is small beside the mountain; which stub is which rests on the legend. The turntable wait is not in the 47 s |
| 8 | CINDR | 127 | 51 s | 12 KB | 0 dim | STONE 8, SLOW 12, STAIR 9 | about 22 of the 127 tiles are the throat's teleport and the flight, so it ROLLS about 105. The throat is a `teleport launch` to a vent in the flank: a launch does not clear the cone. A bold rubber ball can leap the rim to the throat |
| 9 | MANOR | 126 | 50 s | 16 KB | 1 dim | CRYPT 22 (the secret) | one floor a cell, so the cellar is in front of the hall, not under it, and the secret trapdoor is a drop tube. The hall may be harsher than HARD: sound tiles touch only at corners |
| 10 | TEMPL | 119 | 48 s | 12 KB | 2 ground 1 | - | about 30 tiles are ground crossed twice (the swim, the two flights): the errand by design. No required jump; no flag before the swim |
| 11 | SPINE | 123 | 49 s | 13 KB | 0 dim, floating | SCALES 33 (steel's low road) | reads as a serpent first and a dragon second: the head is the weakest shape. The sheet freezes one frame of the spine wave |
| 12 | PAGOD | 117 | 47 s | 12 KB | 2 | - | reads as a stepped pyramid: cut corners are split cells nothing may stand on, so no upturned eaves. The descent leaves the building at roof 3. The script ASSERTS every glass drop is under 3 units |
| 13 | ALCH | 137 | 55 s | 15 KB | 1 dim, floating | GOLD 8 (the secret) | the Scales are four cells long, not six: glass cannot clear a longer beam before it tips. A tipped beam stays tipped, hence the brass steps. The magnet's strength decides whether the secret is findable or unavoidable |
| 14 | FLUME | 136 | 54 s | 16 KB | 0 dim ground 1 | - | a lift rises 8 at most, so the station is half way up. "Braking is the mistake" is only enforced at the trestle jump. The whirlpool is a `teleport drop`: a pit's hole is void |

### What the engine refused, across the set

Worth knowing before any of these goes further; each cost a design something.

- **A wall blocks at every height** (142.12.3.7), so nothing hops a wall. HEDGE's hedges are floors.
- **One floor a cell.** No room under a room: MANOR's cellar and ALCH's first secret both moved.
- **Pop-up spikes and bumpers refuse a ramp**; a flag refuses ice; a cup refuses sand and a pit; a clock's or a
  flag's lane may not share picture blocks with a see-saw's or a membrane's.
- **A lift rises 8 units at most, two a course.** Cracks, see-saws and fans share one table of about 32
  (MANOR's hall is only part cracked); seven wind elements a course, a gusting blower with a wisp counting two.
- **A weight see-saw slopes half a unit a tile whatever its length, and stays tipped** until a respawn.
- **A title takes no apostrophe**: the SPINE and ALCH drafts say "Dragons Spine" and "The Alchemists Scales".
- **The still picture does not draw** keys, gates, a lift's slab or a pop-up spike that is up. TEMPL, MANOR,
  HEDGE and SPINE mark them on the sheet and say the marks are the sheet's.

One kit fault found on the way: `Pen.pickup` in [../penkit.py](../penkit.py) raises (it hands its glyph helper
`kind` twice). protokit's `pickup` does not go through it; penkit itself is untouched.

### If a pick is wanted

Mine, on the idea rather than the drawing: **ALCH** (one machine, three outcomes), **TEMPL** (one pool, two
floors), **PAGOD** (the same building as two courses) and **HEDGE** (the jump ladder as a place) are the four
that are about something no shipped course is. **PIN** and **MANOR** are the two with the most character on
the sheet. **REGAT** and **SPINE** have the furthest to go between the idea and what the engine gave them.

## Built in the engine (2026-12-05): MEASURED by the compiler, not played

All fourteen are now real `.bbc` courses under `apps/bonanza/courses/`, each with a guide, a song, art and a
clock of its own (SPEC.md 142.18.5.2), and each ONE part. None is in the default build. Each course's own
sheet (`docs/plans/bonanza-courses/<TAG>.md`) is the authority; this is the summary. "binding" is the 8-byte
identity form plus the song, which must stay under 65,024; LZ4 is the disk figure (class figure 18,825).
The times are the autopilot's recorded runs. **Nobody has played one**, and no song has been heard.

| tag | autopilot, main exit | second exit / branch run | binding (spare) | LZ4, about | clock | open for the owner |
|---|---|---|---|---|---|---|
| BAY | 38.6 s | chest 32.5 s | 64,969 (55) | 17.8 KB | keg | 55 bytes from two parts; the chest run hides the ball 4.2 s; harsh start |
| BTOP | 44.2 s | STEEL 57.1, LOW 44.4 | 63,964 (1,060) | 18.2 KB | drum | ball hidden 0.6 - 3.1 s behind the ring of fire |
| PIN | 55.4 s | BONUS 58.5 | 61,604 (3,420) | 18.8 KB | reel | LZ4 67 under the class figure; a fast pan at a tube exit on CGA (camcheck) |
| REGAT | 35.3 s | - | 64,372 (652) | 15.9 KB | sail, light | little room |
| HEDGE | 49.2 s | GOLD 38.9 | 64,472 (552) | 15.7 KB | rose | little room |
| CANDY | 37.1 s | lace 38.8 | 62,262 (2,762) | 15.9 KB | gumball | - |
| RAIL | 39.4 s | coast 39.6 | 61,820 (3,204) | 17.9 KB | water tank | camera reversals on the incline and ledge road (RAIL.md 12a) |
| CINDR | 34.9 s | STONE 37.2, SLOW 40.5 | 61,397 (3,627) | 17.9 KB | volcano | SLOW fails G3 on CGA; two foot pads 74% seen (a rail's) |
| MANOR | 39.0 s | crypt 43.7 | 51,598 (13,426) | 16.7 KB | candle | camera reversal on the stair (MANOR.md B10); harsh start |
| TEMPL | 39.6 s | - | 52,434 (12,590) | 15.9 KB | flood | the dive sits at the visibility bound; the lift's seed is fragile |
| SPINE | 36.0 s | SCALE 40.5 | 58,486 (6,538) | 14.9 KB | waking eye | a 54 ms hop window on the first two gaps |
| PAGOD | 53.4 s | - | 53,346 (11,678) | 16.2 KB | joss stick | - |
| ALCH | 45.3 s | GOLD 40.7 | 59,052 (5,972) | 18.2 KB | balance | the wheel is fragile; three held keys fall off the start |
| FLUME | 34.5 s | - | 54,930 (10,094) | 16.5 KB | sawlog | - |

### What the checks said after the merge with `elendilon` (2026-12-05)

Run on the merged tree (`d445ed503`), every heavy job ALONE (three or four of the compiler's ~3.7GB
children beside anything else are killed by the container's 16GB limit, which is what the first two
soaks' `bonanzacourse` reds were).

- **The scoped soak** (`-k 'bonanza*' -k bbeditbundle`, 21 rows): 18 pass. `bonanzadquarter` and
  `bonanzatitle` passed on a rerun. `bonanzamega` was a harness race, not the kernel or the game:
  `os88box.kernel_up` read an AT memory test's leftovers as a desktop; bounded (`82787b0ab`), the row
  is green. `bonanzaring` stays RED on four camera checks on the TEST courses (the ramp bottom's
  reversal on the CGA, `camhyst` and `campreaim` on the Hercules, MILL's `wrapcommit`). It failed the
  same way before and after the merge, and nothing the prototype work changed is read by those checks
  (no game source, no test course, no camera model) - but it has NOT been run at an older commit.
- **`bbcourse.py --selfcheck`**: two failures, both IDENTICAL at `4930c8a88`, the commit before the
  prototypes: KEEP's autopilot (6 of 7 flags, 61.3 s, flag 6 on no route) and one dither-map sample of
  1,792 at taps of 25. The prototype work added none.
- **`--camcheck`, the medium seven** (with the shipped thirteen): PIN - a pan born fast at a tube exit
  on the CGA (2 of 56 exits); the dither map 5 of 2,324 at taps of 25 (one of them the old one).
- **`--camcheck`, the hard seven**: CINDR - a pan born fast at one tube exit of 42 on the Hercules
  (demo exit at frame 1661); the dither map 2 of 2,166 at taps of 25 (one the old one).

A BZPROTO disk needs THIS branch's system disk: the course parts unpack through `OSAPI_DECOMP`'s
preset dictionary (SPEC.md 20.13.3), which `elendilon`'s kernel refuses - every course then answers
"A part will not unpack" and returns to the title.

## Playing the built courses: the test pathway (`BZPROTO`)

The fourteen do not ship: the course list has room for ten more, not fourteen, and the chosen ones get the
course builder's pass first. A knob build plays them instead, seven at a time (what a 360KB disk holds):

    make BUILD=build/protomed  BZPROTO=med  bonanzadisk     # BAY BTOP PIN REGAT HEDGE CANDY RAIL
    make BUILD=build/protohard BZPROTO=hard bonanzadisk     # CINDR MANOR TEMPL SPINE PAGOD ALCH FLUME

The list is FIRST and DOWN (the baseline, and DOWN is the big part a list needs) and then the set's courses
that exist so far, on a map `tools/bbprotomap.py` writes: a chain on the shipped map's own cells, one pad a
course, every route its course's exit 0. EXPLORE rests on any pad, so a course in the middle is reached
without finishing the ones before it. A second exit leads nowhere on this map. Every prototype pad wears
the Bounce Trial icon until a course has one of its own. The default build is unchanged.

To reach any course: pick **Game -> Explore** in the window's menu before Play Game (there is no key for
it), then P on the title for the map. Looked at on MartyPC's CGA machine (2026-12-04, the medium build):
the map draws with every title and its gates open in EXPLORE, and the title's demo plays the prototype
courses in turn. No course has been played by hand from the map yet.
