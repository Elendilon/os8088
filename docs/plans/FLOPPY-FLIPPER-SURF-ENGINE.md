# EIGHT WAYS in the engine

**Status: begun 2026-12-26; it loads and plays in the engine since 2026-12-27, with its words, clips, sounds, attract and help; its cast not yet drawn.** The table is designed and plays in a page: [FLOPPY-FLIPPER-SURF.md](FLOPPY-FLIPPER-SURF.md), section 14. This is the plan for making it a table of
Floppy Flipper: the fit first, then the waves. The engine is [FLIPPER-SPEC](../FLIPPER-SPEC.md). Three readings of the engine are behind it (physics and code; picture, memory and time; how
ESCAPEMENT was made). A figure below is read from the spec, worked out by a tool, or said to be a sum, unless it says it was measured.

## 1. What this table asks that no other has

| | the engine now | what it takes |
|---|---|---|
| eight flippers (**built**, FLIPPER-SPEC 119: no shared place moved) | four: `FFE_NFLMAX`, `FFJ_MAXFL`, `ffs_*` arrays of four, `FFO FLIP` 4 records first, `SWING0..3`, `ffp_ftab` | about a day. Places every table shares move, so `FF_IFACE` 2 becomes 3 and all tables are built again. `FFO_CAP` 640 must go to 744: 640K's 552 bytes and four records more are 656 |
| a flipper that swings both ways | a place 0 to SWING with one rest at 0 | the table's own stroke, one flipper whose rest is part way: about 150 bytes. A strike with a negative speed raises no FLIP event now |
| one let by from its back | not there | a byte a flipper, about 40 bytes and 35 clocks a test |
| one that is not there until won | - | its key 0 and a band no ball is in: nothing |
| water | gravity, and forces by place (640K's wind) | in the table's own step, by the ball's line. **The current is 0.8, and the bob's damping under 1, in the engine's whole 1/256ths a step: they need a remainder a direction**, or they round to nothing |
| gulls and a diver to hit | 640K's bug, ESCAPEMENT's pendulum | a test by line, then across. A gull's place is a rule on the model's clock, or the model is not one |
| Space | read already; 640K's Turbo | nothing |
| nudge and tilt | each table's own | this table has none; its Options line and help must not offer it |
| 60 events, 30 regions, ten states, seven carried paths | 255, 255, a word, legs made on the host | they fit. A path's first leg starts where the ball is |

**The hit is no dearer with eight**: their bands of lines are apart, so no step asks more than two.

**The tightest numbers.** The TEST engine has 752 bytes left of what a part may be. A table has 35,328 bytes for its code, its zeros and a card's head; the flippers' normals of
these swings would be 12.7KB of it at 8 bytes a place. **The model does not want them**: a fin's face is square to it, so its normal is the sine and cosine that were fetched already. That is the room the rules need.

## 2. The picture: cut until it fits

As first painted the eight fins alone were 2.2 times all the VGA has over. **`surf/fit.py` prices the picture and says so** when a pose is painted; it holds:

| | is | room |
|---|---|---|
| the fins in the card, addresses | 8,648 | 13,168, with the next line |
| loose things and his face under the board: cells and what is under them | 3,973 | |
| **left in the card** | **547** | |
| the loose things' pictures, RAM | 20,163 bytes | 24,000 |
| the cast that stands in one place, RAM, there and back; and the fins that take turns | 55,936 + 18,826 = 74,762 bytes | 88,000 |

What was done for it, and is on the page:

- **The fins**: blades 0.8 as wide, all of it 0.7 of the size it had, three places a way and not five, and **the hand stays still**: only what it holds swings. The physics is what it was.
- **The top pair and the bottom pair take turns in one place** in the card: no view shows both. They are changed over as the view crosses the middle.
- **Ocho has fifteen faces**: about him eight ways, and seven that say how he takes it. They are in RAM: from one look to another 200 to 370 addresses change, 14k to 25k clocks by the sum of a blit's 68 an address, inside what an image has over.
- **His head goes under water small, and by steps** (the owner's idea). 119 x 112 at a stroke was a third of a frame's memory and lay across the diver. Now his face goes from the head above, which is the plate as it is painted,
  and one of 36 x 34 is let down between the fins, where no other picture ever comes: 9, 18, 27 and 34 lines, a step every other image, some 6k to 21k clocks each. It comes down over itself, so only going up has
  anything to put back: 306 addresses kept in the card. Two pictures, which differ by where he looks. In all 3.7KB.
  **Coming up, his own face is back before the view is there** (the owner): he starts when the ball will be at the surface within half a second or the view turns up, and is up at once if his head above is about to be seen. In 126 s of
  scripted play and 19 looks, no picture of a view going up had him without eyes. In the engine that face is written while its lines are out of the view.
- **The pelican** is one bird with three sizes of pouch, a flinch that goes to his pouch, and the throw. **The boy** nods, is struck, cheers. **The clam** shuts. **The moray** is struck, wide-eyed, and then is two eyes in his hole.
- **The diver** is 54 x 22. Struck, his front half is another (arms out, eyes wide), and the foot his fin is gone from is a small box: both are laid over him.
- **The gulls** are one bird of three wing beats, three faces, a mask with an ice cream, and one struck: a wing up and a wing down, a beak like a door, feathers. They had none before.
- **Still cut**: his great head under water, and the fins' two places more a way.

**What the room is.** The owner (2026-12-27): *"the charm, and the 'this feels like I did a thing', comes from the states"*, and assume 454KB free before the game. An audit then measured it:
[FLIPPER-MEMORY-2026-12-27](../reports/FLIPPER-MEMORY-2026-12-27.md). The stage is not held twice on a VGA. The cast's 88,000 and the loose things' 24,000 want two small changes to the engine, A (the launch's staging buffer becomes the
cast's claim) and B (the help pages borrow it when memory is short); without them it is 66 and 24KB, and this still fits, the game's window being given up.

**Memory for speed** (the owner, 2026-12-27; FLIPPER-SPEC 123.7). 454KB free before the game is what every table runs in. More of it, where there is more, is used for speed if it helps, if the code for both ways is small and if the choice costs next
to nothing in play: claimed last, chosen at the launch, no launch refused for it. `ff_ballmore` (122.3) is the model.

**How it is judged** (FLIPPER-SPEC 123): by `tests/flipper/ffplay.py`, a game as it is played, and not by a replay's late frames. The replays said 8, 2 and 9 of 1,536; played, before its cast was in, every flip on a VGA had a late frame.

**A change is drawn as fast as RAM goes**: 64 clocks an address were timed for a list and 31 for straight code, on a card without wait states. In images of 25,000 clocks a look about him is 1, a feeling 2, the boy 2, the clam 3, and the
pelican thrown back 5, a seventh of a second. `fit.py` says it for each.

**It wants from the engine** one new thing: **a box whose poses are in RAM**, written in a frame's slack. None exists on the VGA; `FFV_PUT` (FLIPPER-SPEC 119.5) writes RAM to what nobody sees, whole rows. (Poses by flipper and more bands a pose are there: 119.)

**The small cards** (`surf/cards/sfit.py`). The full set of states fits a CGA (61,530 of 65,535 bytes) and a Hercules with the report's change C (98,708 of 102,400) **if a pose is kept by its own rows**: the first whole and of each other
only the rows it changes. The engine keeps boxes whole; so, the set is 15 or 16 pictures short, nobody who reacts when struck among them. Without C a Hercules has 33KB: his eyes would never move, and it is not this table. They want from the engine
besides: a background colour and the moods' on an EGA (`ffv_epal` writes colours 1 to 3 only: the sea would be black); the table's pair and not 30h as the CGA starts; three boxes told in one image, two eyes and a mouth.

## 3. Time

Of a VGA frame of 136k clocks at half refresh, 640K leaves 60k in the mean and 8k in the dearest twentieth. A gull's move is 32k by the same sum that gives 640K's bug 24k, which was measured at 22k. So
one loose thing moves an image, in turn, and none in an image that flips or scrolls. **This is the first thing to measure, on the emulated XT, before the engine is changed for it.**

## 4. The disk

A 720KB disk with the game's three tables has 52 clusters over: a fourth table is not on it. The others have a 360KB disk each, game and table, and this one must come in at about 275KB for that. **The owner's
to say**: one 360KB disk of its own as the others have is what is assumed.

## 5. The waves

After ESCAPEMENT's order, which took seven hours from its contract to the whole table. Its lessons: the engine does not wait for the model; the integer table is not the float one, and is
played again; **a rule changed after the engine has it costs most**; the size on disk was found late; the late frames came only with words and sound on.

- [ ] **0. Fit and freeze.** `fit.py` green (done); the owner has played the cut picture (2026-12-26: the thinner fins are fine); a gull's move timed.
- [x] **1a. The model** (2026-12-27): `surf/model/`, [MODEL.md](floppy-flipper/surf/model/MODEL.md). `osim.py` is the specification and `osim.js` the same: 15.8 million values of 140,000 steps identical at the three rates,
  every one of 58 events met. **It wanted no tuning**: the page's own numbers, made whole. Nothing stuck, looping or out in 250 hours; a ball lasts about a tenth longer than on the page. 113 values of state, ten regions, five states, nine ways a ball
  is carried. The page's bottle, which never crossed the table, was found by it and is mended in both.
- [x] **1b. The engine, its flippers** (2026-12-27; [FLIPPER-SPEC 119](../FLIPPER-SPEC.md)): eight, one with its rest part way, one let by from behind, one that is not there, two pairs that take turns in the store. Every step of a test table with EIGHT WAYS' own
  map and flippers is `osim.py`'s on three cards, and its picture is right on the VGA; the other three tables' trace and picture rows pass and pay 16 bytes of engine and no clock. `FF_IFACE` did not move. **What it found**: `fit.py`'s 8,648 addresses are not
  what the eight take. With the plate under the six that are not won they are 9,022 at seven bands a pose, of 9,195, and want `FFJ_BYTESV` raised; or six bands and the six put there and taken away by the cast's writer (3a): 8,248 (119.7).
- [x] **1b2. The engine, its memory** (2026-12-27; [FLIPPER-SPEC 121, 122, 124](../FLIPPER-SPEC.md)): **A, B and C are done.** C: a Hercules keeps the ball once, 62KB less, and all four tables were started on one with 454KB free; a CGA keeps
  its four shifts, for it has not the clocks. A and B: a VGA's launch claim stays and holds the cast's poses, lent to help when the heap has nothing else. An EGA's background colour and moods, a table's own palette pair on a CGA and the small cards'
  poses by their own rows are in too (124.1, 124.2).
- [x] **1c. A table file** (2026-12-27; [FLIPPER-SPEC 120](../FLIPPER-SPEC.md)): `EIGHTWAY.FFT`, `tools/ffsurf.py`, with the table's own step and not one that stands in. The plate, the eight flippers, the ball and the split palette with a wave's pictures: 1,400
  images on the VGA, every colour over the gap, none wrong; and both small cards. 238 of 354 clusters of its 360KB disk. **What it found**: six bands a pose want 702 addresses beside the compose buffer, and the loose things leave 635 (120.6).
- [x] **1d. The small cards** (2026-12-27): `surf/cards/`, [CARDS.md](floppy-flipper/surf/cards/CARDS.md). Both plates, 47 boxes and 10 loose things, 198 pictures, made for the cards from the layout's numbers. CGA: cyan, red and white on
  BLUE, the background register, so the sea costs no pixels, and moods by six register pairs. Hercules: a quarter-tone sky, a black sea. Stills only: nothing has run. `sfit.py` holds the budgets.
- [x] **1e. The ball** (2026-12-27): the beach ball, `surf/ball/`, [SBALL.md](floppy-flipper/surf/ball/SBALL.md), on all three cards. **1f. The words and the effects**: 75 pages, [OWORDS.md](floppy-flipper/surf/clips/OWORDS.md); 76 effects for both
  devices, [SFX.md](floppy-flipper/surf/music/SFX.md); and `surf/oshow.py`, the rule for what is said, played and heard, which met every event, clip, effect, song and page. The sound is 11,168 of the 12,800 bytes behind the map. Nobody has heard it.
- [x] **2. The step and the rules** (2026-12-27; FLIPPER-SPEC 120.2 to 120.5, 120.10): 140,000 steps on three cards, 113 values and every event the model's; the scripts meet all 58 events. 10.5KB of code, no zeros, 13.8KB of the table's room left on a VGA. A step is 5k to 6k clocks in the mean and a
  strike 16k. A launch takes 371.5, 359.5 and 420KB. What stands in, by the wave that owns it, is 120.9's table.
- [ ] **3a. What moves**: poses in RAM, loose things, lamps, the camera's lift. *The writer for the poses is in the engine* (FLIPPER-SPEC 121: `tools/ffcast.py`, `ffcastq.inc`), proven on a test table with his five characters; EIGHT WAYS does
  not use it yet. Its art has three poses that write where a fin does (121.4). **On a CGA and a Hercules it is done** (124): 48 boxes, seven slots of loose things, things that cross and
  boxes that change under them, attract's lamps, a won fin off the feet of whoever wore it. **What it found**: every picture check was green while three flips in four were late; the cast now keeps out of a flip, and what that leaves is in 124.6.
  **The VGA's half is done** (2026-12-27; FLIPPER-SPEC 120.16 to 120.19): the rule `surf/ocast.py` and its port, his face and seven others in 58 poses, eight loose things in 60 pictures, his moods, a splash's light, the view that goes with a wave; each of
  them judged on the glass. The three poses are drawn again. **What it found**: a gull as painted is 48k clocks a move on a card that holds the bus, so gulls, diver and shoal are smaller; what waits for the beam is a late image each time, so
  the ball is in the pelican's pouch while he breathes in; two birds may not cross; 61 clusters.
- [x] **3b. The displays, sound, attract, help** (2026-12-27; FLIPPER-SPEC 120.11 to 120.15): 75 pages and ten clips on one canvas, the view framing each clip's display whole; three songs in two dresses, six stings, 76 effects; an attract in which he
  dreams that he finds his fins; eight pages of help; the tilt greyed in the options for a table that has none. 6.6KB of code, 7.0KB of the table's room left on a VGA; a launch takes 27.5KB more, 399, 387 and 447.5KB; the disk is at 260 of 354
  clusters. Late frames of 1,536 at half refresh: 8, 2 and 9. **What it found**: on a CGA and a Hercules four arms held fins nobody had won, and the picture's check agreed, for it took the poses from the glass; H hung the game on a VGA;
  the end of a game on a CGA was too dark to read.
- [ ] **3c.** the web page's table.
- [ ] **4. Together, and timed** with everything on, and a flip with the ball on it.
- [ ] **5. The owner plays it** in the engine, and it is mended.
- [x] **The two halves in one, on two 360KB disks** (2026-12-27; FLIPPER-SPEC 124, 125): a VGA's and one for the small cards, and a 720KB disk with all. Play says which to put in. For the owner still: that it is two disks, and that his face stays above while his small head hangs below.
- [ ] **6. Registered**: the rows, the disk, the manual, the release's papers.

## The owner's verdict on the cast, and the way it is to be drawn (2026-12-29)

Played on a VGA: the ball and the flippers are right, and **everybody else changes in strips**. The writer of FLIPPER-SPEC 121 cuts a picture into pieces of 2k to 10k clocks that each wait for time, the beam and the ball; some two thirds of its
clocks went into finding the next piece. ESCAPEMENT's mice are not drawn at all: a thing there is colours, and changes whole. So, on a VGA:

- **What moves, or must answer at once, is COLOUR**; what is drawn is one small picture, whole, in one image. 44k clocks are over in a typical image when the display waits (35k with somebody flipping all the time), and a picture may have 35k to 40k.
- **Who goes first** (the owner): 1 the colours, never late; 2 the ball; 3 the flippers, which may slip an image and are never left out; 4 what the ball has just met; 5 what moves all the time; 6 the displays, higher while one stands half drawn, and with a longest
  wait; 7 the air of the place: his face, the boy. None of 4 to 7 may stand half done but a display's page.
- **One great thing an image, small ones in what is over, and no hunting**: who wants something says so, and one look tells that nobody does, as Bounce Bonanza's wakes do (branch `bounce-bonanza`, the EARLIEST WAKE of its own specification).
- **The pelican is a bumper**: nothing of him that changes lies where the ball can be.

**The trial art** is `surf/trial/trial.py`, a page to play with: birds in twelve places round a cloud, two flaps in each (28 colours), a compact pelican with his pouch over his own chest (18), Ocho's eyes (19) and his skin as it was; his mouth is drawn, 154 addresses at
the most. The lighthouse's beam and the wind gave their colours, and the sun's rays and the pennant stand still; the sea, the line and the light under it have 41 for 59. Its clocks are sums and none is measured. The boy, the diver, the clam, the moray and the small cards are not in it.

**The owner on it** (2026-12-29): "basic idea seems good". The birds go slower, or they block the middle of the sky as they did before they moved: a lap of ten seconds in the trial, of fifteen in the model as it was. Ocho's head is not solid, and never was.

**Tests while it is being built** (the owner, 2026-12-29): a cycle's checks take **under 20 minutes by the clock**, all together, and the full set runs only when several cycles are done and the work is ready to go in. The whole flipper set is 282 rows and
about 110 minutes on three emulators. A cycle on the VGA is `-k 'flipper-ways-*-vga'` with the other tables' `trace-vga` rows, 37 and 4 minutes of rows, some 15 on three; less when the change reaches less. A row whose answer cannot have changed is not run again.

**In the game on a VGA** (2026-12-29; [FLIPPER-SPEC 126](../FLIPPER-SPEC.md)). The owner, on the fifth disk: "it is starting to feel much more like a table". Everybody is back but the thief. A sixth disk waits for a verdict.

**The small cards' trial art** is `surf/trial-small/` (`small.py`, a page to play with). Measured with nobody moving (`tests/flipper/ffspare.py`, 16 games): a CGA has 30 images a second of 159k clocks, 70k to 78k over in the middle one and 46k to 52k with somebody
flipping all the time; a Hercules 25 of 188k, 94k to 96k and 65k to 75k. **The third of a second behind a flip is not short of time**; an image whose view flies is. A byte on the glass is 28 to 37 clocks copied, 21 to 27 as straight code, 77 to 86 by a cell with a mask, which is
how a gull goes now. The budget: 16k and 20k an answer, 26k and 32k a great picture, 10k and 14k a move of who moves all the time, and **who moves does it over flat ground**. Nothing of it is in the engine, and the owner has not said yet.

**The bookkeeping and the memory that was over** (2026-12-29; FLIPPER-SPEC 126.7): fewer late images with somebody flipping on every card, none fewer in calm play on a VGA; a flipper on a CGA and a Hercules drawn for half the clocks. Six AdLib registers a frame for eight waits for the owner.
