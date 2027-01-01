# SUPERCELL - six designs to choose from

**Status: for choosing (2026-12-29).** The owner asked for a thunderstorm table called Supercell: one large turning supercell in the middle of
a fairly open table, lightning and rain that an event turns on, each by itself; the look of a classic pinball table and not a place one is *in* (as EIGHT WAYS
is); new or forgotten pinball mechanics; the art of Event Horizon, 640K, ESCAPEMENT and EIGHT WAYS, made with the palette. **The look has changed since these were written: section 0.** Nothing here is decided, no layout
has been played and no engine work has started. The table is SUPERCELL whichever is chosen; the names below are the designs'.

| | in one line | what is new in the *play* | the old mechanism in it | how one sees the storm |
|---|---|---|---|---|
| **MOTHERSHIP** | the storm breathes in | the ball goes up round the outside of the storm, as high as the storm is strong, and comes back as hail | vari-target, top lanes, spinners in the orbits | from the side, at dusk |
| **FLASH TO BANG** | count the seconds | a flash lights a shot, and you have until the thunder to make it | in-line drop targets, star rollovers, a magnet to save with | at night: only by its own lightning |
| **CLEAR SLOT** | the storm is a wheel | you choose which target faces you by turning the storm, and which way the ball leaves it | the roto-target, as big as a hand | from below, as a 1960s table would print it |
| **HIGH WATER** | it will not stop raining | the drain floods: a lost ball floats back, and everything under the water plays differently | two pairs of flippers, a bank that builds instead of falls | from the side, green, on a curtain of rain |
| **TOUCHDOWN** | the bumper walks | a tornado crosses the table and throws the ball up or down by which side it is hit on | zipper flippers, drop targets | from the side, at sunset, with a funnel under it |
| **THE VAULT** | there is a second table inside it | in the storm "down" is outward, and the same two keys kick the ball in | the lower playfield, a mini table of its own | from below; and inside, on radar |

## 0. The look: photographic (2026-12-29)

The owner: a "photo" style, not 1990s computer graphics; **a supercell and not a tornado**; a flattish bottom, a slowly turning middle, a wide top with the small overshooting one if it fits; perspective is fine; a
little wider than the table if need be, and posed to impose. [floppy-flipper/storm/photo](floppy-flipper/storm/photo/README.md) is that, tried on one table, MOTHERSHIP's: the storm a rendered volume, the hardware modelled and lit, all of it in 256 colours at the
game's size with the storm, the lamps, rain, lightning and four lights done by the palette. The plate packs to 77,874 bytes (ESCAPEMENT's is about 76KB); 24 to 60 colour writes a 35 Hz frame on average, of about 98, but a stroke of lightning changes some 200 at once. **The owner likes it (2026-12-30).** It has a Kansas field and one old wooden house now. Next: a layout from the best of the six, then the art to fit it.

**What it changes in the six:**

- **TOUCHDOWN is out as it is written**: its hook is a tornado. In its place, **GUST FRONT**: the storm breathes *out*. Every half minute a line of wind leaves its foot and crosses the table to the flippers, and one sees it come in the wheat.
  Struck as it passes, a ball going *with* it goes twice as far, and one going against it hangs in the air. The town, the shutters (Bally's zipper flippers) and the siren stay: board up the six buildings before it reaches them.
- **CLEAR SLOT and THE VAULT showed the storm from below.** They want its side now: CLEAR SLOT's stations stand in a ring round its foot, in perspective, the near ones low; THE VAULT is the drum itself, which goes to radar colours when the ball is in it.
  CLEAR SLOT's 1964 printing goes.
- MOTHERSHIP, FLASH TO BANG and HIGH WATER stand. Section 2's figures are the first pass's.

The first pass's layouts are `floppy-flipper/storm/*.py`, stopped half painted, and kept for their numbers.

## 0.3 Four more designs (2027-01-01)

The owner, of 0.2: "something busier (and newer, using some of the ideas here but with a layered top, rails, etc) and a few other options. I liked those lights when they were lined up on the road better. I still like the knockdowns in a line, with a ball catch above them."
Four designers who had not seen each other's work, each with a direction (`floppy-flipper/storm/play/designs/BRIEF.md`); a file and a test each in `designs/`. COUNTY ROAD's lamps are down the middle of its road again (`kit.js`).

| | what is new in it | shape |
|---|---|---|
| **HOOK ECHO** (`hook`), the busy one | the track goes right round the storm: a ramp up its right, a whole second storey, wires down its left and under it to a flipper whose long shot is the lift up again. Rounds without coming down to the main pair are the storm's strength, to EF5 | two storeys, the upper a full table: two flippers, three bumpers, the line and its catch, two sets. 5 flippers, 1 deck, 2 rails |
| **INFLOW** (`inflow`), flow | one net of wire with two ways on and two off; a key throws the points while the ball rides, so a shot hands the ball to the flipper that has the next | a hook of steel in the middle, the line at the right, wire all round. 3 flippers, 3 rails, no deck |
| **SQUALL LINE** (`squall`), the classic | the player builds the line: every finished set stands one more knockdown in it, to five; the catch pays the miles on the road times the number that fell | one level; one long lane leaning across the sky, a flipper at its foot, pins at the left |
| **HAILSTONE** (`hail`), the wild card | the ball has a temperature, in its own colours. Warm it is lifted to the deck; frozen up there it drops a coat of ice bigger, and goes through the knockdowns cold | a deck at the right, a solid house, the line at the left wall with the freezer over it. 6 flippers |

By script, 24 games each (`scheck.js`), nothing stuck, looped or got out:

| of 100 | nothing touched for over 1.5 s | waits over 3 s | a ball, middle |
|---|---|---|---|
| COUNTY ROAD | 25 | 19 to 30 | 37 to 54 s |
| HOOK ECHO | 26 | 24 | 41 s |
| INFLOW | 21 | 41 | 61 s |
| SQUALL LINE | 29 | 54 | 62 s |
| HAILSTONE | 27 | 43 | 43 s |

**What the model has for them** (`sengine.js`): two levels, a clear deck, and rails: a ramp and the wires behind it are one track with a height, climbed on the ball's own speed, and it rolls back if that is not enough (`lvcheck.js`). `kit.js` is the road and the line-up, for any table. `cols.js` refuses a table whose lamps want more colours than there are; `sketch.py` draws one as lines.
**What the picture has**: a deck is clear, so what is under it is the picture, and a floor ball shows through it; rails, a deck's edge and what stands on it are in front of a floor ball (a bit a pixel, as 60's cover of EVENT HORIZON).

**What each asks of the 8088, none of it priced.** HOOK ECHO: a level, the cover, two tracks. INFLOW: the same, three tracks with points, and three winds of its own that its side shots need. SQUALL LINE: nothing that is not there, but slanted targets. HAILSTONE: a level, the cover, 16 colours of the ball by its heat, a lift.

## 0.2 COUNTY ROAD, second version (2026-12-30)

The owner on the four of 0.1: ROUND THE STORM is "almost exactly, with a few minor changes, event horizon"; CROSSWIND "probably too open, though I like the two flippers on the sides"; ABOVE THE WEATHER "I like the idea of the second top, though not much to do"; COUNTY ROAD has "more unique ideas": the road, "the center knockdowns/grabber at the end"; not the house, "but that might just be the white line"; its right flipper "has no reason to exist".
And: "ok to use small actual drawing things if we need to - we just need to keep them small and not always all needing to animate".

`floppy-flipper/storm/play/county.js` is the layout and the rules, `county.src.html` the page (`mksite.sh DIR`), `jobs.js` plays every job by hand, `../photo/things.py` renders the small things.

**The table.**
- **The road** goes into the picture. How far is how hard it was hit. A flipper key changes rut and the ball takes what it meets: a chasers' truck (every third lights lightning), a can of petrol (further), a cow (back you come). Three things lie on it at a time, in four places and two ruts. The horizon is the storm: a ride, and out upstairs.
- **The house is solid by its own outline** (`house.py`, the geometry of `../photo/field.py`), with no rail. In at the back, through the rooms, out at the front door; each trip leaves a window lit, all five save the ball.
- **Upstairs**, the top third, is a small table: three bumpers, S U N, a row of targets on each side of the lane, a pass over the top of it, and CROSSWIND's two flippers on the walls. What falls between them is only downstairs.
- **The lane in the middle**: E Y E in line, and the eye at the end grabs. Played from below or from the walls.
- MAIL on the right wall, a culvert that comes out upstairs, three stars, a tumbleweed.
- **Five jobs, ROAD EYE HOME JET MAIL**, light a row; all five is INTERCEPT, thirty seconds when all pays three times. Flash to bang and the flooded ditches as in 0.1.

By script, 48 games, 160 minutes: nothing touched for over 1.5 s 24 of 100 (ESCAPEMENT 30, 640K 47, the four of 0.1 31 to 45); waits over 3 s 30; a ball 46 to 54 s in the middle; nothing stuck, looped or got out.
Round the back is about 5 degrees wide from the right flipper, the road 9 from the left. The script aims at nothing, so it made the eye almost never.

**What is drawn, against 126.1.** All that turns, lights or rains is colour. Beside the ball, the flippers and the displays:

| | pixels | when |
|---|---|---|
| a thing on the road | 13 to 287, by how far off | when the ball takes it, or it moves: the ball is then on the road, small, and nowhere else |
| the ball on the road, or the storm | 13 to 200 | instead of the ball |
| the tumbleweed | some 104, four pictures | about once in twenty seconds for some five; **the one thing that changes where the ball can be** (rule 5), so the first to go |

The house's windows, the mile lamps and the jobs are lamps. The sixteen pictures share the table's palette and have four colours of their own. Not priced on the 8088.

## 0.1 Four layouts to play (2026-12-30)

The owner: keep the Kansas field; "a somewhat open table; but still lots of things to interact with. Not as dense in 'big things to hit' as escapement"; "interesting new ideas and a layout different from anything else we have".
`floppy-flipper/storm/play/` has four, playable: `stables.js` is the layouts and rules, `sengine.js` what they need over `retro/play/engine.js`. **One source is what the ball meets and what is drawn**: `export.js` writes `layouts.json` for the renderer.

| | the new idea, on every ball | shape | the art |
|---|---|---|---|
| **ROUND THE STORM** | the ball rides up round the storm and you choose when, and to which side, it is let go | two orbits, a flipper hung on the end of the right one, over the storm | as it is |
| **COUNTY ROAD** | the road runs INTO the picture: the ball gets smaller as it goes, and how far is how hard it was hit | lopsided: the house is solid and has a yard behind it; a flipper on the right wall; a lane of three in-line targets | the road swung to the right, the house a little smaller, the lower display to the left |
| **CROSSWIND** | the wind across the field bends every shot, and what is hit against it pays double | no shooter's lane: wall to wall; six targets in a bow with the bumpers behind; a second pair on the walls | as it is |
| **ABOVE THE WEATHER** | a small table on top of the cloud; what falls between its flippers goes through the storm, seen only by the light where it is, and is steered | two storeys, the storm between | the sky above the anvil wants to be painted as cloud tops in sun |

All have **flash to bang** (a flash picks one of four shots and the display counts to the thunder, a second less each time) and **rain that floods the ditches** (an outlane gives the ball back).

**Where a flipper sends a ball** decides where a shot can be (`sfan.js`): of this model's stroke 25 to 30 degrees off upright is the wide window, 8 to 15 the next, and about 20 is a gap a pixel wide. The strong one meets the far wall at line 350 to 370. The first drawings had their orbits at 21 degrees and no main flipper could make them.

By script (`scheck.js`; it aims at nothing), beside two tables that ship, by their own first models:

| | nothing touched for over 1.5 s, of 100 | waits for a flipper over 3 s | a ball, median |
|---|---|---|---|
| 640K | 47 | 48 | 189 s |
| ESCAPEMENT | 30 | 34 | - (it saves them) |
| ROUND THE STORM | 45 | 44 | 37 s |
| COUNTY ROAD | 31 | 32 | 37 s |
| CROSSWIND | 39 | 49 | 57 s |
| ABOVE THE WEATHER | 31 | 28 | 45 s |

Nothing stuck, looped or got out in these runs. **What the engine asks of a table now** (FLIPPER-SPEC 126): what moves is colour; two displays 248 lines apart or more, first line to first (here 419), so that a page is written on the one out of the view and copied whole. What is new for the engine: a ball drawn at some five sizes (COUNTY ROAD); a force
across that changes with time (CROSSWIND, as 640K's wind); the ride and the cloud are carried balls. None has been priced on the 8088.
Each table is in 256 colours: plates of 76,560 to 77,637 bytes packed, 19 to 53 colour writes a 35 Hz frame on average, and the colours of the middle all but full (92 to 96 of 96), so a lamp more there is a colour less for the storm.

## 1. What they were held to

- **A table first.** Rails, posts with rubbers, slings, inlanes and outlanes, an apron, a plunger, lit inserts, printed plastics. The storm is the art *on* a playfield and the thing the shots are about.
- **Open.** The middle 200 lines have the storm and little else to hit. The ball rolls over it, except where a design says what is solid.
- **What moves is colour.** The owner on EIGHT WAYS' cast: what moves, or must answer at once, is colour; what is drawn is one small picture. Here the ball, the
  flippers and the displays are drawn, and at most one small thing more. The storm, rain, lightning, water and the tornado are palette.
- **Not the shapes we have.** Event Horizon is a turning disc in the middle of a table, so this is the danger: no design may be a black hole in grey. There is no pull toward a centre, no moon, no wormhole
  in any of them. Nor 640K's slots and wall of bricks, ESCAPEMENT's rail and pendulum, EIGHT WAYS' two gravities.
- **Nor the storm tables there have been.** Williams' *Whirlwind* (1990) has three spinning discs, a fan and a storm that is walked in by compass points; *Twister* (Sega, 1996) a disc and a magnet. No design has a spinning disc under the ball.
- **Every storm word is a real one.** Mothership, clear slot, vault, hook echo, inflow, flash to bang, rain-wrapped: the forecasters have already named the table.

## 2. The weather: two switches, and what they are made of

**Rain and lightning are on or off by themselves, in any state of the table and over any art.** Each is earned, and each changes the play as well as the picture; every design says how.

| | how it is drawn | colours |
|---|---|---|
| **the storm** | two axes: a pixel's place round the storm, and how much light it has. The texture goes round; the light stays where the sun is. Ten places by five lights | 50 |
| **rain** | streaks and splashes numbered down their length, over the finished floor. **Off, a streak has the colour of the floor under it**, so it is not there. It keeps off inserts, rails and toys. Four tones of floor by five places | 20 |
| **a bolt** | the same trick: a leader that feels its way down in two steps, a stroke, a flicker, a violet afterglow | 6 each |
| **the flash** | the 64 art colours for two or three frames, on the stroke, and the floor colours that rain and bolts carry, or their streaks would show dark | 0 (96 writes) |
| **a light inside the storm** | the storm's own 50, brighter near one place of the ten | 0 |
| **a mood** | art and storm together: noon, green sky, dusk, night, all clear | 0 (114 writes, over several frames) |

`floppy-flipper/storm/stormkit.py` makes them and it was tried before any table was painted: the storm, rain and lightning all on are **about 40 colour writes a frame of the 98 that fit**, on average. The
flash's own frame wants 96, which is all of them: everything else waits while it lasts. That has not been scheduled.

What the weather does that is free to any design: **rain** on a windscreen-dark floor puts out fires, fills gauges, hides things; **lightning** shows what is hidden, starts fires, puts the lamps out, charges posts, turns things round.

## 3. MOTHERSHIP

*The storm breathes in.*

**The idea.** Open prairie at dusk, seen as a storm chaser's favourite photograph: five stacked plates of cloud, turning, with the last sun on their edges. Everything on the table feeds it.

**The hook: the updraft.** Under the lowest plate is the **inflow**, a wide mouth in the middle of the table. A ball that rolls in is taken up **round the outside of the storm**, in front, behind, in front again, a turn a plate.
**How far up depends on how strong the storm is**, and you make it strong: pop bumpers are heat, the orbit spinners are wind. A weak storm drops the ball off the first plate, to the left. A strong one carries it five turns and throws it out
of the anvil into the bumpers, which make it stronger. Each turn puts **a coat of ice** on the ball: it comes back white, worth more, and every flipper hit knocks a coat off. So the game is to spend hail before it melts.

**The layout** (640 lines), a classic fan: symmetrical, everything seen from the flippers.

| y | what is there |
|---|---|
| 0-150 | an arch, four top lanes **C A P E** (the forecasters' word for fuel) that a flipper key moves along; three pop bumpers, caps lit red as they heat; **display 1** in the arch's left shoulder |
| 150-340 | **the storm**, 250 wide, plates at 215 to 330, its tower among the bumpers. Left orbit and right orbit run up either side of it, a spinner in each |
| 200-330, walls | left, a **vari-target**: a lever on a slot; hit it hard and it goes far, and where it stops is the wind. Right, five drop targets **S H E A R** |
| 340-400 | the inflow (160, 372), 40 wide, chevrons running in to it. An upper flipper at (262, 410), right key, for the orbit and the vari-target |
| 432-480 | **display 2** |
| 480-640 | slings, inlanes, outlanes, a kickback on the left that hail pays for |

**The rules.** Five plates light from the foot up, one for each trip that reaches them. **Rain** comes on when the storm has been given more than it can hold: a downdraft leans on the right third of the table, and orbits
on that side die. **Lightning** comes on with S H E A R: each stroke lights one plate from inside and a trip while it is lit pays double. All five plates with both on is **MOTHERSHIP**: the storm keeps the ball, serves another, and
gives every ball it has back as hail.

**The look.** Slate blue, violet, and one low orange sun from the left on every edge. *Dusk, green sky, night, all clear.*

## 4. FLASH TO BANG

*One Mississippi. Two Mississippi.*

**The idea.** A black night over a small town. You do not see the storm: you see it when it lights itself. Everybody has counted the seconds between the lightning and the thunder. The table makes you count.

**The hook: the count.** A flash lights one place on the table, and **the thunder is on its way**: eight seconds the first time. Make that shot before it lands and it pays by the seconds left. Miss, and the thunder rolls, and the
next one is **closer**: seven, six. The closer the storm the less time and the more it is worth, down to one second, which only a ball already held on a flipper can do. **There is no clock on the glass: the count is lamps up the middle and a sound that anyone can
follow.** When the storm is overhead it strikes what you did not reach.

**The second hook: strikes stay.** What is struck burns: the oak, the barn. A fire is a lamp that pays and grows, and jumps to its neighbour if left. Rain puts fires out. So you want lightning and you want rain, and never both at once for long.

**The layout**, a wide-open solid-state table of 1979: lopsided, long shots.

| y | what is there |
|---|---|
| 0-120 | a short arch, two lanes, one bumper on its own: the substation. **Display 1** top right |
| 120-330 | the storm, high and to the left of middle, tower to 90, plates 190 to 300, black on black. Round it the five places: the **barn** (46, 250, a saucer), the **oak** (60, 380, a stand-up), the **radio mast** (278, 180, the end of the right orbit), the **water tower** (270, 300, a stand-up that rings), and the **golfer** (168, 420), who will not go in, on a captive ball |
| 180-300, left | a lane with three **in-line drop targets**, one behind another, and the **rod** at its end: raise it and the next bolt goes there and is yours |
| 330-430 | nine **star rollovers** in a loose field, the charge on the ground; the ball lights them just by rolling over |
| 430-640 | **display 2**, slings, and at the right outlane a **magnet**: hold SPACE to stop a ball going out, once for each full field of stars |

**The rules.** Nine stars turn the **lightning** on. Four fires turn the **rain** on. The rod caught three times is **ball lightning**: a second ball that glows, and lights what it touches. The substation struck is a **blackout**: no lamps at
all, and the table is only there in flashes. **OVERHEAD**, the last mode: no gap between flash and bang, everything lit, every stroke somewhere else.

**The look.** Black, electric violet, and small warm windows. *Night, overhead, blackout, on fire, first light.*

## 5. CLEAR SLOT

*Turn the storm.*

**The idea.** The table a storm would have been given in 1964: cream and sky blue wood, ink outlines, four flat printed colours, big round numbers, a weather man with a pointer. In the middle, the storm from straight below, printed as a wheel. And it is a
wheel.

**The hook: the storm is a roto-target.** Gottlieb's roto-targets were wheels of numbered targets under a slot, and one shot at whatever was showing. This one is 170 wide in the middle of the table, solid, with **eight stations round its rim**, and it turns
under your shots: hit it on the left and it goes one way, on the right the other, a station a knock; two spinners in the side lanes run it on. So every shot is two shots: what you hit, and what you have brought round for the next.

**The second hook: the slot.** One station is a gap: the **clear slot**, where a real storm has a bright notch cut in it. Bring it round to face you, shoot it, and the ball is **inside**, and the storm goes on turning with the ball in it.
**Press a flipper and it goes out of the slot, whichever way the slot is pointing then.** You aim by waiting. Up into the lanes, across to the bank, or, if you were slow, straight at the drain.

**The layout**, symmetrical, a wedgehead: one pair of flippers, everything round the wheel.

| y | what is there |
|---|---|
| 0-160 | five top lanes; three big "mushroom" bumpers in a V; **display 1** drawn as score reels |
| 200-400 | the wheel, centre (160, 300), radius 85: stations *sun, 50, cloud, 100, slot, 200, hail, special*. Side lanes 50 wide with a spinner each. In the walls opposite, two banks of four white targets |
| 400-480 | **display 2**; a hole each side that holds the ball while the wheel is set back to where you had it |
| 480-640 | long rubbers in place of slings, lanes, the apron with its two printed cards |

**The rules.** Each station hit is inked in on the wheel; a full wheel is a **front**, and the numbers go up. **Rain**, for a full bank: a wet wheel does not stop, a knock sends it on round until something meets it. **Lightning**, for the slot
made three times: a stroke picks a station for ten times its number, and **turns the wheel the other way**. Both on is **SEVERE**: the slot is the only thing that pays, and every way out of it is lit.

**The look.** The one light table of the six: cream, powder blue, brick and black, chime bars. *Fair, change, rain, stormy* - a barometer's words.

## 6. HIGH WATER

*It has been raining since Tuesday.*

**The idea.** The main street of a town with a river at the end of it. The storm sits still over the hills with a grey curtain of rain under it, and the street is the lower half of the table.

**The hook: the drain fills up.** When it rains, **water rises from the bottom of the table**, line by line, over the apron, over the flippers, up the street. Under water the ball is slow and light, and it **floats**: a ball lost down the middle
of a flooded table comes back up. So rain is a ball save you can see. But flippers under water are weak, the slings are dead, and the current pulls toward whatever drain is open. **The second pair of flippers**, half way up, is where the game is played at high water.

**The second hook: let it go.** Four **street drains**, two a side, open with a shot each. The more water when you open them the more it pays, and the faster it goes; and when it is gone the table can lose your ball again. How deep will you let it get?

**The layout.**

| y | what is there |
|---|---|
| 0-130 | rolling lanes under the eaves of a roof with **gutters**: the ball runs along one and down a pipe. **Display 1**, the weather board of the town hall |
| 130-330 | the storm, plates 150 to 250, its rain curtain to 330, wide and green. A gauge on the right wall, sixteen lamps tall: how much has fallen |
| 330-420 | the upper flippers, (74, 412) and (246, 412), with the levee between: a bank of seven **sandbags** that starts *down*. Each shot puts one *up*. When it is whole the water stays below it |
| 430-640 | the street: shop fronts for walls, four drains, **display 2**, slings, and the water. A **rubber duck** floats on it, at whatever level it is, and can be hit |

**The rules.** **Rain** is on or off as the storm likes, more often the more you feed the gutters. **Lightning**, for the levee: a stroke on the water lights everything in it at once, and pays for each; but a ball *in* the water when it strikes is stunned, and sinks. High water at line 430 with the levee whole is **THE HUNDRED-YEAR
FLOOD**: both pairs of flippers, two balls, the duck worth everything, and the plug to be pulled at the end.

**The look.** Green storm light, wet brick, brass, shop windows on the water. *Drizzle, green sky, flood, sun on the puddles.*

## 7. TOUCHDOWN

*It is on the ground.*

**The idea.** The Great Plains at sunset, wheat and a red barn, a town of six buildings, and a storm that has started to point.

**The hook: the bumper walks.** The storm lets down a funnel in three stages. On the ground it is the best pop bumper on any table and **it does not stay where it is**: it goes across the field between five places, and the ball that meets it is thrown
**by the side it was met on**. A tornado turns against the clock, so **its right side throws you up the table and its left side throws you down it**. One rule, one arrow, and everybody learns it in a minute.

**The second hook: get them indoors.** Six buildings are six drop targets, with their windows lit. Hit one and its people are in the cellar: the windows go dark, and it is safe. The funnel flattens what it reaches first. **Your flippers are cellar doors**: hold both keys and they
**slide together and shut**, as Bally's zipper flippers did in 1966. Nothing gets past, and nothing can be hit far. They stay shut two seconds and need a siren to work again.

**The layout.**

| y | what is there |
|---|---|
| 0-190 | the storm, high, plates 60 to 170, hw 130; under its left edge the evening sun. Two orbits. **Display 1** on a drive-in cinema's screen, top right |
| 190-400 | the field, bare wheat, 240 wide. The funnel hangs from (160, 170) and its foot is at x 70, 115, 160, 205 or 250, y 380. Nothing else is here: this is the open table |
| 230-400, walls | left: barn, church, silo. Right: school, diner, gas station. A drop target before each |
| 400-480 | the **siren**, a spinner on the left; a saucer, the chasers' van, on the right: park the ball in the funnel's way and it is a probe. **Display 2** |
| 480-640 | slings, lanes, and the cellar doors |

**The rules.** **Rain** wraps it: the funnel fades into the curtain until you can hardly see it. **Lightning** shows it, for an instant, black on white. So with rain on and no lightning you play a bumper you cannot see. All six in the cellar before it lands
is **ALL CLEAR**; the van's three probes in its path are the **wedge**: a funnel three places wide, that lifts the ball off the table and puts it down somewhere else. There is a cow. There is always a cow.

**The look.** Wheat gold, barn red, and a storm that goes from peach to bruise. *Sunset, the green sky, rain-wrapped, all clear with a rainbow.*

## 8. THE VAULT

*There is a room in it.*

**The idea.** The heart of a supercell is a hole the rain cannot get into. Forecasters call it the vault. From outside this is a quiet, wide table with a storm printed on it. From inside it is another table.

**The hook: down is out.** Light **V A U L T**, shoot the slot, and the ball goes in. The storm's circle, 200 across, **becomes a round playfield** in the same place: walls, a core, lamps, all by the palette and nothing drawn. Here everything turns and **the ball falls
outward**, to the wall, and is carried round it. Two short flippers are set in the wall, on the same two keys. They kick it **in**, at the core, which wears four coats: green, yellow, red, magenta. Take them off. A ball that comes round to the notch at the bottom is outside again,
where you left the table.

**The second hook: it closes.** The vault shrinks from the moment you are in. What you do outside decides how long it stays open.

**The layout**, very open; outside is a two-flipper table with long clean shots.

| y | what is there |
|---|---|
| 0-170 | a high arch, three lanes, two bumpers far apart, a gate. **Display 1** a radar set in the arch |
| 180-400 | the storm, centre (160, 290), radius 100, from below. The ball rolls over it, and it leans the ball a little the way it turns. Five stand-ups V A U L T in an arc over it, 118 out. The **slot** is its foot, (160, 392) |
| the vault | the same circle: rim radius 98, the flippers' pivots on it at 8 and 4 o'clock, the core 34 |
| 200-400, walls | left, a rollunder and a kicking post; right, a **hook-shaped lane** that brings the ball round and back to the left flipper, the hook echo |
| 420-640 | **display 2**, slings, lanes, a post that comes up between the flippers |

**The rules.** **Rain** outside is bands that sweep round the storm; roll with them and they pay. Inside there is none: that is what a vault is. **Lightning** goes from the core to the wall; inside it lands at one of six places on the wall and that place pays, or throws. All four coats off is
**COLLAPSE**: the storm falls down the table as wind, and everything it touches is lit.

**The look.** Outside, slate and rose; inside, a radar screen's colours on black. *Outside, inside, both weathers, collapse.*

## 9. Other things, for any of them

None of these belongs to one design. Those marked *palette* cost no drawing.

| | what it is | what it costs |
|---|---|---|
| **hail** | the ball itself ices over: white, heavier, worth more, until the flippers knock it clean. The ball has 16 colours of its own, so this is 16 writes | *palette* |
| **the siren** | a spinner that winds up a real siren, on the speaker as well as the AdLib: a slow rise anybody recognises, and a mode begins at the top of it | sound |
| **thunder that is late** | the sound comes after the flash by how far off the storm is. FLASH TO BANG is made of it; any other gets it for nothing | sound |
| **the barometer** | the tilt, with a face: a needle that falls as you nudge, and *Stormy* is a tilt. In fine weather you may nudge more | *palette* |
| **power cut** | the lamps go out, one street at a time, and come back the same way. What you had lit is still lit: remember it | *palette* |
| **the gust front** | a wind that crosses the table once, seen as wheat or rain leaning over, and leans on the ball as it goes by. 640K's engine has wind | *palette* |
| **downburst** | everything on the table falls faster for two seconds, and splashes | *palette* |
| **ball lightning** | the second ball glows, and lights what it rolls over | *palette* |
| **St Elmo's fire** | posts and rails tip with violet before a strike: the warning, and where it will land | *palette* |
| **the lightning rod** | raise it, and the next bolt is yours instead of the table's | *palette* |
| **the rain gauge** | fills with real rain over the whole game, and is read out at the end of ball as the bonus | *palette* |
| **double rainbow** | the extra ball. One arc for the first half, the second under it, and you say so out loud | *palette* |
| **the quiet** | after everything: a green sky, no sound, no wind, ten seconds in which every shot is worth ten. Then it hits | *palette*, and silence |
| **the weather radio** | the display's voice: flat, automatic, reading out a warning for the county you have just lit | dots |
| **the chasers' van** | a saucer that drives: where you leave it is where the camera is, and photographs are a bonus | one small picture |
| **the cow** | goes past. Hit her and she says so | one small picture |
| **zipper flippers** | Bally, 1966: the flippers slide together and shut the drain. Any design can have them as an award | two more places for a flipper |
| **a vari-target** | Gottlieb, 1969: pays by how far you push it. Any gauge can be one | *palette* |
| **a target bank that builds** | sandbags, shutters, shelters: a bank that starts down and that you put up | *palette* |
| **the storm keeps your ball** | a ball you give it comes back later, from somewhere else, whether or not you are ready | a second ball, which 640K has |

## 10. What was tried in a grey box

`floppy-flipper/storm/hooks.py`: a circle, lines and capsules with the game's gravity and top speed, an ordinary pair of flippers under a wide open table, and a player a little out. **Sums, not play.**

- **The count to the thunder is the right length by itself.** A flash at any moment, and the chance that there is still a flip that could make the shot: 8 seconds, 98 in 100, and nearly two tries; 5 seconds, 80; 4, 67; **3, a coin toss**; 2, 28; 1, 5. So the
  first strikes teach, the middle ones hurry you, and the last is only for a ball that you were already holding. Nothing needs tuning but where it starts.
- **The tornado has to be fat.** With a foot 24 across it meets the ball once in 18 seconds, which is no way to treat the star of a table. At 60 across it is once in 10. It should also be let go where the ball is, and not only on its round.
- **It is fair.** It throws up about as often as down, and a ball lasts about as long with it as without: 46 to 61 seconds against 58, inside what the seed does.
- **A solid wheel in the middle is a good neighbour.** At 85 across the half it is hit every 3 seconds, and the ball is not trapped under it: 58 seconds of 100 are spent below line 400, against 48 without.

## 11. What they would ask of the engine

A list to argue with, not a plan. The engine has a split palette, runs played by state, solids that come and go by state, eight flippers, a ball carried on a path, forces by place, two balls, a cover map.

| ask | wanted by | rough cost, and the hard part |
|---|---|---|
| **a flash**: 96 writes in one window | all | the whole window. Everything else that is due must wait an image, or the flash is split over two. The first thing to measure |
| **rain and bolts over the floor** | all | none to the engine: runs with a still state. The table file's builder must number the streaks |
| **their state on a CGA and a Hercules** | all | no palette there. Rain is a handful of drawn streaks, or a pattern; lightning is the view inverted for two images, which both cards do with one register. The storm stands still, or steps four pictures |
| the ball carried round and **behind** | MOTHERSHIP | there: a path and a cover map |
| a clock that starts with a flash and ends with a sound | FLASH TO BANG | rules and sound, no engine |
| **a solid whose stations move round** | CLEAR SLOT | eight solids by state, as ESCAPEMENT's. The circle itself is one |
| a ball let go in one of eight directions | CLEAR SLOT | rules |
| **a water line that moves**, and floats the ball | HIGH WATER | EIGHT WAYS has buoyancy at a line that stands still; this one's height is a number. A flipper that is slower under water is new |
| **a bumper at one of five places**, that throws by its side | TOUCHDOWN | five circles by state and a rule for the throw |
| flippers in a second place | TOUCHDOWN | two pairs that take turns: EIGHT WAYS' way of keeping them in the card's memory |
| **gravity outward from a point**, in a circle | THE VAULT | a direction by place, worked out each step: a small table of 8 x 8 cells. The hard part is the feel of the wall going round |
| a second set of solids in the same place | THE VAULT | a second collision map for the circle, or solids by state |

