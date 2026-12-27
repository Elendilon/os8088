# EIGHT WAYS: the model

What `osim.py` does, in words and numbers, for whoever ports it to the 8088 and writes its section of
[FLIPPER-SPEC](../../../../FLIPPER-SPEC.md). `osim.py` is the reference; where this file and it differ, it is right.
The rules are the page's (`../play/otable.js`; in words, [section 14](../../../FLOPPY-FLIPPER-SURF.md)). Section 7 lists every place where
the integer table is not the page, and section 8 what is wrong or unsaid in the page itself.

**It needed no tuning.** ESCAPEMENT's first model played another game than its page. This one, with the page's own numbers turned into whole
ones, plays the page's within what one run differs from the next: section 9.

| file | what |
|---|---|
| `olayout.py` | every position, once. Its `painter()` is `../play/layout.json`, to the byte as the page's own `export.js` writes it |
| `otable.py` | those positions -> `eightways.table.json` + `.bin` (64,000 bytes), and `eightways-collision.png` to look at |
| `osim.py` | `OSim(ffsim.Sim)`, `orules()`, `build_constants(rate, table)` |
| `osim.js` | its port, over `../../sim/ffsim.js` |
| `otrace.py`, `otrace.js` | make and check the traces: 60,000 steps at 140 a second, 40,000 each at 120 and 100. 112 values and the events after every step, identical; between them all 58 kinds of event and 84 things more (every state, hold, way, letter, way to lose a ball, fin struck). The recorder refuses if not. The trace is 47MB, in `$TMPDIR` |
| `ochecks.py`, `opage.js` | the proof: writes `ochecks.txt`. `opage.js` plays the page itself by the same script, counted the same way. Ten minutes on 4 cores; `--quick`, fewer games and nothing written |

After moving anything in `olayout.py`: `otable.py`, `ochecks.py`, then `otrace.py --find` (its games are other games whenever a wall moves)
and `otrace.py && node otrace.js`.

## 1. Formats

Event Horizon's, unchanged (`../../sim/ffsim.py`'s docstring, FLIPPER-SPEC 12.1): true units, positions 16.8 (32 bits), velocities signed
8.8 a step, angles 1,024ths, normals 1.14, a byte a cell of 2 pixels by 2 LINES, a region byte a 4 x 4 cell. **One level, 160 x 320 cells: 51,200
bytes; the regions 80 x 160, 12,800. No patches**: nothing of this map comes or goes, so a look at it is one byte and no second question.

- **A low byte under each speed** (`fx`, `fy`, unsigned): the sea's forces are 200 to 1,400 65,536ths a step, under a 256th or a few of them. `force(ax, ay)`
  takes a signed word in 65,536ths and adds it to the 24 bits: `add [fx],al / mov al,ah / cbw / adc [vx],ax`. Whatever else writes a speed (a bounce, a fin,
  a rule) writes the word and leaves the byte as it is. Nobody clears it but a new game.
- **What goes about is kept in 64ths of a unit**, a word: gulls, thief, diver, shoal, bottle, the end of a carried leg. `x >> 2` and `y >> 2` are the ball's in that.
- **Clocks (`*_t`) are tenths of a second** (14, 12, 10 steps, exactly) behind one countdown, as ESCAPEMENT's. Counted in steps: `air`, `nip`, `dunk_n`, the waves, holds and legs.
- **State**: 112 values, 230 bytes with every one a word; 3 are 32 bits (`x`, `y`, `score`), 68 would go in a byte. Unsigned: `ty`, `shy`, `dropy`, `lap`, `seed`, `fside`
  (two bits a fin). No ring.

**Region ids, in the order the step asks:**

| ids | what | asked |
|---|---|---|
| 0 | nothing | |
| 1 the wreck, 2 and 3 the loudspeaker's halves; 4 the pelican, 5 the boy, 6 the eye | only inside `move`, at the place that was hit. 1 to 3 are the map's material 3 (metal), 4 to 6 its 2 (rubber) | |
| 7 | the clam's mouth | on the step the ball comes onto it |
| 8 the gondola, 9 the moray | a round body to test | every step |

**The fins need no table of normals.** The page's face is square to the fin's own line, so its normal is `(-sin, cos)` or `(sin, -cos)` of the fin's angle: the two words `flipper_hit`
has already fetched. The head's `tsin` is 0 and `tcos` 16,384, and the engine's own `ffp_fnorm` gives the same with those. So the 6.4KB of the plan are not wanted; nor are the 12.7.
A right fin's angle is half a turn less its left one's, `sin` is then the same word and `cos` the same with its sign turned (checked over the whole table), so **the two need no rounding rule**:
each is worked in its own frame by ffsim's lines. (The one place where the pair could differ is `r14` of an exact half, which rounds up and not away from nothing: a mirrored
ball may be a 256th from its twin.)

## 2. A step

1. `t`, `dunk_n`. `ST_OVER`: return.
2. A key that has just gone down over a loose ball: the dunk, the push (`pressed`).
3. `fins_move` (no fin off its rest, no key, no dunk: return).
4. The waves' two counts, unless a clip holds the ball.
5. `ST_PLAY`: `ball_step`. Else `carried`, `held` or `waiting`.
6. Every 4th step, which is one image: one gull moves (so each moves every 12th); the diver on the odd ones, the shoal on the even; the bottle.
7. `orules`: the step's events in order, and what they add.
8. Unless a clip holds the ball, `clocks`: what falls from a gull; for a loose ball its air, the shoal, the bottle, the edges; then `tenth`, and at its end every clock.

`ball_step`: where it is, over, in or between, by two compares of `y`; the forces; `clamp`; the inherited `move`, once or in two halves, and the thing it hit (`hit_map`); the fins of
the ONE band it is in, two of them; the region's round body; over the sea the three gulls, under it the diver, each by line and then across; `clamp`; the pinch test; the clam.

**The bands**, lines: top pair 51 to 141, arms' 172 to 243, his own 278 to 381, bottom 456 to 528. They are apart, so no step asks more than two fins.

**The forces**

| | over (`wet` 0) | between (1) | under (2) |
|---|---|---|---|
| when | `y <= wet0` | | `y >= wet1`, 16 units on |
| down | `G` | `G - ((y - wet0) * WET_K >> 16)`: **the one multiply** | `-LIFT` |
| drag | `D_AIR`, on every 4th step only, four steps' worth | `D_TOP` across; down `BOB` if slower than `BOB_V`, else `D_TOP` | `D_SEA` |
| across | | `DRIFT` the way the current runs, until the ball goes as fast (`FLOW`) | |

A drag is a sum of shifts of the speed's word, taken as 65,536ths: `D_SEA` `[0, 3]` is `v + (v >> 3)`. They are other shifts at each rate, so the table's setup wants to write them in, or to choose one of three procs.

**The arithmetic** (`ochecks.txt` (i)): products a step, mean and worst, and cells of the map looked at.

| step | share of steps | products | cells |
|---|---|---|---|
| nothing near, over the sea | 34% | 1.0, 11 | 2.0, 5 |
| under it | 16% | 0.9, 11 | 2.0, 6 |
| at the surface | 2.5% | 2.0, 12 | 2.0, 5 |
| in a fin's box | 31% | 6.0, 33 | 2.0, 5 |
| a gull near | 0.3% | 3.0, 16 | 2.0, 4 |
| a gull, the gondola or the moray hit | 0.2% | 14.7, 30 | 2.1, 4 |
| a wall or a thing hit | 0.7% | 8.8, 22 | 3.4, **23** |
| **a fin strikes** | 0.3% | **17.9, 38** | 2.0, 3 |
| carried, held, waiting | 15% | 0.7 to 1.0, 11 | 0 |

(Products of two signed words; not a product by a number that is known, nor a line's row, which the engine has in a table. A gull's move is 2 of them in one step of four.) 1.3% of steps have an event, 6.5% end a tenth.

The worst of the quiet rows are steps in which the thief and the shoal move at once. In a fin's box is where a ball most often is, one step in three (ESCAPEMENT's 23%), for his own two lie in the surface itself. **Nothing was timed.** By FLIPPER-SPEC 113.1 ESCAPEMENT's free flight is 3.5k to 3.6k clocks, a wall 9.3k,
a strike 14.2k; 118 has made them less since. Against those, as sums of instructions: over the sea the gulls add about 150 (three compares, seldom more); under it the drag and the low bytes about 250;
at the surface about 450, a multiply of them; a strike should be 1k to 2k less, with no grip, no cap and no leant normal. An image's gull is two products and its picture's cost is not in this.

**Inherited as they are**: `line`, `dir64`, `bounce`, `move`, `clamp`. `cell` and `region` are ESCAPEMENT's less its patches. `move` says `EV_BUMPER` and `EV_STANDUP`; `emit` keeps those for `hit_map` and they never reach the
events. `E_KICK` 115 and `BUMP_V` 0 make material 3 a wall that says it was hit.

**`flipper_hit` is ffsim's with four differences**, all of them less work:

1. No cap on a stroke (`CAP0` 0, as ESCAPEMENT) and **no grip at all**: the page has none. The four products of it go.
2. The face square to the fin (`tsin` 0).
3. A blow bounces if it is harder than `FLIP_REST` whether the fin moves or not. FLIP is said when the fin moved this step AND its key is down, whichever way it went.
4. **One way.** A fin with one way to swing keeps the side the ball was last CLEAR of it on. Touched from behind, it is passed by, until it has been clear on the other side. Unknown (just come into the band) counts as where it is.
   In `fside`: the front of such a fin is the side `dir`.

## 3. The states

| state | | leaves it |
|---|---|---|
| `ST_PLAY` 0 | a loose ball | |
| `ST_WAIT` 1 | on the pelican; `charge` counts the steps a key is down | the key let go: `launch` |
| `ST_CARRY` 2 | along `path`: 0 the pelican's save, 1 the boy's, 2 and 3 upstairs, 4 and 5 the spout, 6 the hole in the wreck, 7 sinking, 8 on the big wave | its last leg |
| `ST_OVER` 4 | | |
| `ST_HOLD` 5 | in somebody's keeping, for `timer` steps; `hold` says why | |

0, 1, 2 and 4 are the other tables' numbers. There is no `ST_DRAINED`: a lost ball is on the pelican in the same step.

**`hold`**, and `clip` by the same numbers: 1 gondola, 2 hang, 3 sunset, 4 spout, 5 gold, 6 pearl, 7 scoop, 8 hook; 9 flat plays while the ball is CARRIED down, 10 gameover in `ST_OVER`; 11 is the clam the first time, 1.3 s,
and has no clip. `clipon` is the display: 0 the blimp's, 1 the television. After 2 and 3 the ball goes on as it was, place, speed and depth.

**While a clip holds the ball every clock stands**: every `*_t`, `tenth`, the waves, the thief, the shoal, the bottle, what is falling. The fins, the gulls and the diver go on. A mode's clocks (`hang_t`, `sun_t`, and `set_t` in a Sunday Set) stand in
`ST_WAIT` too.

**A leg** is `[steps, x, y, 65,536 / steps]`: at its start `dx = r14((x - here) * r)`, the same down, and its end is snapped to. So any leg may begin where the ball is, with two products and no divide. The way down's first leg ends halfway to the middle.
The big wave has no legs: across at 125 units a second (slower for a short way), and up by a sixteenth of what is left each step.

## 4. The mechanisms

Constants at 140 / 120 / 100 steps a second. `ups` is units a second in 8.8 a step; `acc` units a second a second in 65,536ths.

| what | the page | here |
|---|---|---|
| gravity `G` | 306 | 1,024 / 1,393 / 2,005 (`acc`; 1,023 is 1,024 at 140, so that the low byte is not touched there) |
| lift `LIFT` | 150 | 502 / 683 / 983 |
| what is lost by depth `WET_K` | 456 over 16 units | 24,400 / 33,200 / 47,808 |
| drag, air | 0.068 a second | `[1]` / `[1,4,6]` / `[1,3,4]` every 4th step: 0.068 / 0.068 / 0.067 |
| drag, surface | 0.068 + 0.55 x depth | 0.44 as at the depth it floats: `[1,2,4]` / `[1,2,3]` / `[0,3]`: 0.44 / 0.41 / 0.44 |
| drag, sea | 0.618 | `[0,3]` / `[0,2,4]` / `[0,1,4]`: 0.615 / 0.615 / 0.610 |
| the bob (with that drag) | 3.2 + 0.44 under 170 | `[-2,-1,1]` / `[-3]` / `[-3,0,2]`: 3.55 / 3.75 / 3.61 under `BOB_V` 311 / 363 / 435 |
| current `DRIFT`, `FLOW` | 60, to 46 | 201 / 273 / 393; 84 / 98 / 118 |
| splash | x 0.8 over 60 | `v -= shr(v,3) + shr(v,4)`, x 0.8125, over 110 / 128 / 154 |
| the most speed | 854 | ffsim's `VMAX` 1,568 / 1,829 / 2,195, as `clamp` measures one |
| bounce: metal, rubber, fin | 0.45, 0.65, 0.35 | 115, 166, 90; none under 18 a second (`REST_V`; the page 25), for a fin 40 (`FLIP_REST` 73 / 85 / 102) |
| a stroke | 0.064 s any fin | places a step, up then down of his own: 15, 19 / 18, 22 / 21, 27; arms' 17 / 20 / 24; top 21 / 24 / 29; bottom 16 / 18 / 22. **At once**: no gain |
| back | 0.12 s | 8, 10 / 10, 12 / 11, 14; 9 / 11 / 13; 11 / 13 / 16; 8 / 10 / 12 |
| kicks, given on top of the bounce | gondola 60, gull 150, thief 120, moray 90, eye 80 up | 110, 274, 219, 165, 146 at 140; for a blow over 20 a second |
| batted: pelican right, boy left | 120, and 40 down at the least | 219, 73 |
| the loudspeaker | 170 to its nearer side, 60 down | 311, 110 |
| push | 110; again in 4.5 s | 201 / 235 / 282; 45 tenths |
| dunk | 440 down, 2.2 a unit off the middle; again in 1.2 s; 0.22 s with his fins out of it | 805 / 939 / 1,126; `DUNK_K` 1,030 / 1,201 / 1,442 (`>> 16`); 12 tenths; 31 / 26 / 22 steps |
| throw | 30 + 120p, 190 + 30p; p in 0.9 s | `PULL_MAX` 126 / 108 / 90; 55 + (charge x 446 >> 8), 347 + (charge x 111 >> 8) at 140 |
| a wave | here in 2.65 s, for 0.5 | `COME` 371 / 318 / 265, `HERE` 70 / 60 / 50; kept to 3.85 s for the picture |
| ...tosses | 210 up, 60 along | 384, 110 |
| ...a ride ends | 430 up, 70 back, at x 84 or 236, line 270 | 786, 128 |
| breath | 8 s below line 352; back at 7 a second | `AIR` 8 x the rate; `AIR_IN` 7 / 6 / 5 a step |
| an edge | past 60, 260 for 0.5 s | `NIP` 70 / 60 / 50 |
| the round | 15 s a lap | `LAP` 125 / 146 / 175 of 65,536 an image; a gull is a third on from the last |
| the thief | 1.2 s to the pier, 9 to the cliff, 2 home | in its own moves: 14, 105, 23 / 12, 90, 20 / 10, 75, 17 |
| the shoal | out 14 s, 2 s of it coming and 2 going | 245 and 35 moves of 8 steps / 210, 30 / 175, 25 |
| the diver | 1.5 s a leg of six | 26 / 22 / 19 moves of 8 steps |
| a bottle | 17 a second | 31 / 36 / 44 64ths an image |

**His own fins** rest part way: place 0 is as far down as they go, 171 is the rest (8 degrees; 23 of 1,024), 308 all the way up. `fdown` keeps which way the key sent each: down if the ball was under its line on the step the key went down (one test, two
products), else up; and down while a dunk lasts. A stroke's rate is by which side of the rest the place is on. The other six are places 0 to 154, 188 and 142, and the bottom pair's `dir` is the other way about, so that a place always rises on a stroke.

**A bump** is told once: `bump0`, `bump1`, `bump2` are what was touched in this tenth, the last and the one before, a bit a thing; one in any of them is the same bump still.

**The waves** are two counts of steps since the horizon. A third takes the older's place: its half second is over by then (a set's are 3.4 s apart).

**The shoal's shape** is 22 widths by line (`SHOAL_W`), for the page's ellipse: a look-up, no product.

**`rnd(n)`**: `seed = seed * 25,173 + 13,849`, 16 bits; `(seed >> 8) * n >> 8`. A game's whole chance is in that word.

## 5. The rules

`orules` reads the events in order. A thing's own event is what the rule hangs on: GULL, GONDOLA, PELICAN, BOY, DIVER, MORAY, BOAT, EYE, SHUT, CAUGHT, FLIP. The rest are for the display, the sound and the lamps. In the order of `EV`, with the argument:

`LAUNCH`; `SERVE` 1 given back; `FLIP` the fin 0 to 7; `SAVED` how; `GAMEOVER`; from 41: `PUSH` 0 left 1 right; `DUNK`; `SMACK` Space over nothing; `SPLASH`; `DIVE`; `SURFACE`; `SWELL` 0, 1 small, 2 big; `BREAKS` 1 big; `WAVE` and `RIDE` which way; `TURN` the new way;
`GULL` which; `GONDOLA`; `PELICAN`; `BOY`; `DIVER`; `BOOM` which half; `EYE`; `BOAT`; `MORAY`; `SHUT` the clam has it; `THROW` the lit gull, first off the throw; `LIT` which; `AGAIN`; `SUN`; `SUNEND`; `KNOCK`; `ABOARD`; `JACKPOT`; `MORE` one blow more for fin f; `FIN` f; `HANG`; `HANGEND`;
`TOSS` 0 pelican 1 boy; `GOLD`; `PEARL`; `STIR`; `SPOUT`; `STEAL` which gull; `AWAY`; `CAUGHT` which; `EXTRA`; `SHOAL` 1 the right; `FED` 0 pelican, 1 boy, 2 full up, 3 both; `SCOOP` 0 pelican, 1 boy; `BOTTLE` its side; `LETTER` 0 to 4; `DROP` which gull; `SPLAT`; `CLEAN`; `FLAT`; `LOST` 0 urchins, 1 crab, 2 flat;
`BALL` the extra one is played. That is 58.

Points are the page's, five times over while `hang_t` runs, and stop at 9,999,999; counts that are paid by stop at 99. `pot` is in 25,000s.

## 6. The map against the page

The page has lines and discs. Here **what is behind them is solid**: outside the case, under the reef, inside the television, the hut. A cell is solid where its middle is within 8 units of a wall; its normal is one of 64.

- **The slot under the pier's deck is filled**, x 262 to the wall, lines 180 to 198. It is 18 units high for a ball of 16 and leads nowhere, and in it the page's ball sat out a loop check twice in 23 hours. 25 cells.
- The gondola and the moray are not in the map: they are bodies in their own regions, for their kick is along the line between them and the ball.
- The clam's mouth is its zone to the nearest 4 pixels and lines.

## 7. Where the integer table is not the page

| | the page | here |
|---|---|---|
| a step | three sub-steps, each with the fins, the walls and the things | one, two halves over 7.5 units |
| a rule | acts inside the blow | after the step, on its events |
| drag at the surface | by depth, 0.07 to 0.62 | one figure |
| the diver and the shoal | the diver glides | both move every 8th step, in turn |
| a clip | some clocks run on: push, upstairs, the wreck's second, a gull's 80 s, the thief on its way home, the bottle | all stand |
| clocks | to a sub-step | to a tenth, up to one short |
| one bump | 0.3 s since the last touch | 0.2 to 0.3 |
| the pelican's save, the boy's, upstairs, the spout | begin at line 306, or at the ball and a point worked out from it | begin at the ball; the same places after, and shares of time fixed from a usual start |
| the ride | even along a bent line | even across; up quickly, then less; never past x 24 or 296 |
| a fin lost at the end of HANG EIGHT | keeps its place, and has it when it is won again | goes to its rest |
| a ball that comes on a one-way fin from nowhere (a throw, the end of a ride) and touches it from behind | what it last knew | is let by |
| a ball pinched between a fin or a gull and a wall | pushed by each in turn | stays where the move left it |
| which gull is nearest the pier, and turns thief | true distance | `abs + abs` |
| after it has sunk, the next throw | says `surface` | does not |

**A ball under his own fin when a dunk ends** is put off it at once, up to 14 units, in both.

## 8. In the page: wrong, or unsaid

1. **The bottle was gone in 0.53 s** (mended in both, 2026-12-27). It was put in at the edge the current was running to, as the third wave was sent, and the current turned 3 s later: of 282 bottles in the page none
   crossed. It is put in as the current turns, at the edge the new one comes from, and crosses with it. With one after every big wave, saves by a friend went from 2.8 a game to 5.9, so there is one after every
   second (`BOTTLE_EVERY`, `botn`).
2. **`layout.json` was one change behind `otable.js`** (written again, 2026-12-27): the diver's path, and his radius. Nothing painted reads them.
3. A ride from near an edge went on past it and jumped back up to 85 pixels to where it is let go. Here it stops at the edge; the jump back is still 60 at the most.
4. The code for a flat ball in play is never reached: it is carried from the step its air ends.
5. SURF.md 14.9 said a shoal comes 32 s after the last was fed on; it is 26, in the page and here.

## 9. Measured (`ochecks.txt`)

**Hard checks**, 72 hours played and mashed at three rates: STUCK, INSIDE, OUT, JUMPED 0.

**The players**, the page's own scripts, 160 games each. The page, then the model at 140 / 120 / 100. **With the bottle that crosses** (`ochecks.txt`):

| | aims, misses 15% | aims, misses 30% | aims at nothing, misses 30% |
|---|---|---|---|
| a ball, median s | 68; 73 / 69 / 75 | 49; 55 / 51 / 54 | 46; 57 / 55 / 54 |
| ...mean | 99; 105 / 106 / 120 | 81; 85 / 88 / 93 | 77; 85 / 95 / 95 |
| HANG EIGHT a game | 2.52; 2.48 / 2.81 / 2.74 | 1.86; 1.86 / 2.08 / 2.17 | 0.28; 0.24 / 0.29 / 0.22 |
| SUNDAY SETS a game | 4.42; 4.66 / 4.89 / 5.21 | 3.29; 3.30 / 3.34 / 3.64 | 3.09; 3.18 / 3.49 / 3.73 |
| saved by a friend, a game | 4.78; 5.28 / 5.48 / 5.31 | 4.36; 4.79 / 4.62 / 5.01 | 2.88; 2.96 / 3.59 / 3.52 |

Before it (the bottle gone in half a second), and the figures that hardly moved:

| | aims, misses 15% | aims, misses 30% | aims at nothing, misses 30% |
|---|---|---|---|
| a ball, median s | 61; 62 / 70 / 65 | 41; 48 / 49 / 46 | 40; 50 / 49 / 48 |
| ...mean | 90; 93 / 104 / 107 | 68; 77 / 81 / 84 | 61; 70 / 79 / 84 |
| lost to urchins, crab, flat, % | 36, 48, 15; 36, 49, 13 / 34, 48, 16 / 36, 46, 16 | 44, 50, 5; 45, 50, 3 / 42, 50, 6 / 43, 50, 5 | 48, 48, 2; 49, 47, 2 / 45, 52, 1 / 40, 56, 2 |
| HANG EIGHT a game | 2.16; 2.11 / 2.44 / 2.65 | 1.50; 1.61 / 1.58 / 1.76 | 0.17; 0.18 / 0.22 / 0.19 |
| SUNDAY SETS a game | 3.6; 3.8 / 4.3 / 4.6 | 2.6; 2.6 / 2.6 / 2.8 | 2.3; 2.4 / 2.7 / 2.7 |
| saved by the clock, by a friend, a game | 2.5, 3.8; 2.6, 3.8 / 2.6, 4.5 / 2.6, 4.6 | 2.5, 3.1; 2.3, 3.5 / 2.2, 3.4 / 2.4, 3.8 | 1.5, 1.6; 1.5, 1.9 / 1.3, 2.1 / 1.5, 2.3 |
| hits a minute of having it: his | 4.2, 3.6; 4.2, 3.7 at 140 | 3.9, 3.3; 3.9, 3.4 | 4.2, 3.8; 4.3, 3.8 |
| ...the arms' | 2.8, 2.0; 2.7, 1.8 | 2.2, 1.6; 2.1, 1.4 | 2.6, 1.6; 2.6, 1.5 |
| ...the top's | 2.6, 3.0; 2.6, 2.6 | 2.1, 2.2; 1.8, 1.9 | 2.7, 2.9; 2.7, 2.7 |
| ...the bottom's | 2.4, 2.4; 2.7, 2.7 | 1.7, 1.6; 2.0, 1.6 | 1.4, 1.3; 1.5, 1.0 |
| under the television, median and longest s | 0.30, 1.41; 0.32, 1.16 | 0.27, 1.34; 0.31, 1.33 | 0.26, 1.28; 0.26, 1.09 |
| sky, surface, sea, % | 63, 11, 27; 61, 11, 28 | 59, 14, 26; 57, 15, 28 | 65, 15, 19; 65, 16, 19 |

A ball's length is so spread (a tenth of them under 13 to 17 s, a tenth over 150 to 200) that 160 games' mean is good to about a twelfth: of 400 games the last player's was 63 and 70.

- `loops`: ocheck.js's two tests. Five seconds in a box: the page 4 in 50 hours (twice the slot of section 6), the model once in 178: at 120 a gull put a ball back on the hut's roof, twice, and it rolled off. One thing four times running: 1.2 to 1.7 an hour in the page, 1.3 to 2.7 here, nearly all of them gulls.
- A ball in the open is never more than 1.2 pixels from the page's after a second, at any rate, through the air, the surface and the sea.
- A ball struck leaves with 0.90 to 1.02 of the page's speed in the median, 3 to 8 degrees off, whichever fin and rate. The least of it is `clamp`, which stops a hard one anywhere from 750 to 857.
- **The story**: every rule staged, 225 cases at 140, 207 at 120, 189 at 100 (a case a strength of the throw: none meets the gondola).

## 10. What is weak, and what is open

- **A middling player's ball lasts about a tenth longer than the page's** at 140 (63 and 70 s over 400 games), and is saved a little oftener by a friend. No one cause was found.
- **At 120 and 100 a good player's ball lasts longer still** (93 s in the mean at 140, 104 and 107 there; the page 90), and more of them drown. Nothing was done about it.
- A ball can be held by a gull against the hut or the pelican for up to 37 steps, a third of a second, once in some hours.
- The page's fins are 6 to 5 units thick; the painted ones are 0.8 as wide (the engine's plan, 2). The model is the page's.
- Not timed, and no 8088 has run it. The estimates in section 2 are sums.
- No nudge, no tilt, as in the page. `balls` is a word, for the options.
- The players are scripts. They say nothing about fun.
