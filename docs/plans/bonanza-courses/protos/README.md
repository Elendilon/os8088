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
| DISK, "about N KB" | the play-only compile packed as a part is (LZB) + 4.6 KB. KEEP so compiled packs to 13.3 KB against 18.4 KB shipped: the difference is its occluder records and masks after the owner's cleanup, and its song. PREDICTED. Custom art (clock frames, signs, decals: KEEP's is about 2 KB of blocks) is not in it |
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

*(filled in from the built sheets: see "As built" below)*
