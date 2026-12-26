# EIGHT WAYS: the display's clips and pages

11 clips for the table's 64 x 24 displays and the 12 pages of words that follow them, all from `sclips.py` in this directory (run it with no
arguments; it rewrites every file here, this one included). The medium, the format and the rules of cost are `../../clips/CLIPS.md`'s and are not repeated.
A clip plays only while the table holds the ball, so **its length is the hold**.

**To watch them: `reel.html`.** One file, no network: every clip at its speed, each with the page after it.

- **The format** is the one `tools/ffdmd.py` reads: `<name>.json` beside `<name>.raw`. `<name>.gif`, `<name>-sheet.png` and `mono-<name>.png` are for looking.
- **Packed** is `tools/ffdmd.py`'s own stream, and **units** its worst frame after the first: span bytes and eight a row, which is what the guest pays to write one.
- **The bar.** Event Horizon: 200 frames, 26,372 bytes, worst units 575. 640K: 200, 21,433, 538. ESCAPEMENT: 203, 24,610, 531. These: 220 frames,
  22,317 bytes, worst units 468. The aim was about 21 KB (21,504 bytes); they are 813 bytes over it. The first thing to cut is the falling drops in `spout`.
- **How they were judged:** from the sheets, frame against frame, in three to five passes each, and from the one-bit sheets. **Nobody has watched them at speed.**

| clip | frames | seconds | packed | changed dots, mean | worst | changed rows, mean | worst units |
|---|---|---|---|---|---|---|---|
| `gondola` | 36 | 3.00 | 2,854 | 7.3% | 32.2% | 11.4 | 341 |
| `hang` | 24 | 2.00 | 1,751 | 9.1% | 21.2% | 7.0 | 304 |
| `spout` | 18 | 1.50 | 1,855 | 6.2% | 21.4% | 10.9 | 468 |
| `sunset` | 18 | 1.50 | 2,216 | 12.7% | 29.4% | 9.2 | 373 |
| `ride` | 18 | 1.50 | 2,442 | 11.0% | 21.0% | 16.5 | 344 |
| `gold` | 15 | 1.25 | 1,986 | 11.2% | 28.5% | 14.4 | 322 |
| `pearl` | 16 | 1.33 | 1,870 | 9.6% | 31.8% | 10.2 | 399 |
| `scoop` | 12 | 1.00 | 2,117 | 14.6% | 26.2% | 18.6 | 381 |
| `hook` | 12 | 1.00 | 1,665 | 7.0% | 13.8% | 14.5 | 360 |
| `flat` | 29 | 2.42 | 1,625 | 5.3% | 10.4% | 9.0 | 175 |
| `gameover` | 22 | 1.83 | 1,842 | 5.1% | 12.5% | 12.9 | 252 |

All 11: 220 frames, 18.3 seconds, **22,317 bytes packed** as one blob.


## Come aboard (`gondola`)

**Played when:** the ball into the gondola, open only in HANG EIGHT.

**Shows:** The airship's pilot at his window, by the lever marked OUT. The ball comes in and lands on his head, and comes to rest there in his cap. He looks up at it. He looks at you. He shuts his eyes a moment, and pulls the lever; and the floor opens under HIM. He goes, and the ball after him, and the cap a moment after that. From outside: he hangs from the doors by his hands, the ball drops out past him and off the bottom of the glass, and his cap comes down on his head.

- 36 frames at 12 a second, 3.00 seconds; 2,854 bytes packed; worst units 341 (frame 26)
- changed dots a frame: mean 112, worst 495 (frame 26)

**How it reads:** The best of the set, and it is a story in five beats: the bump, the cap, the look, the lever, the fall. The word OUT and the lever are what make the joke: he means the ball. The eyes do the acting, and the one blink, frame 14, is the whole of his opinion. The cap that hangs in the air for three frames with nobody under it is an old joke and wants no words. Its last two frames have the ball leaving the bottom edge at dot 41, which is where the table should let it go. Weakest: his nose and moustache are close together, and in the stack his chin is off the glass. One bit: good, the ball and the cap are the boldest things in it.

## Hang eight (`hang`)

**Played when:** the eighth fin is found, and HANG EIGHT begins.

**Shows:** Ocho over his board. His feet come down on it from the outside in, one after another, each in a fin, and the board jolts, and he looks from side to side at them. Eight. He looks at you. Then all eight go over the edge together and hang, and he shuts his eyes and grins.

- 24 frames at 12 a second, 2.00 seconds; 1,751 bytes packed; worst units 304 (frame 5)
- changed dots a frame: mean 139, worst 326 (frame 3)

**How it reads:** An octopus with eight feet in eight fins on one board, in one picture, at frame 9. They land a frame each, so the count is quick; the jolt of the board is what says it is a count. The second beat, all eight over the edge, is the name of the thing. Weakest: from frame 15 the fins cover the board's face and only its top edge is left. One bit: good.

## Thar she blows (`spout`)

**Played when:** the thing asleep in the pit blows, and the ball goes up with it.

**Shows:** The thing asleep in the pit is a whale, and the ball has come to rest on his blowhole. An eye opens and looks at it. He shuts it tight and swells, and blows, and the ball is gone out of the top on a column of water. He watches it go, and goes back to sleep.

- 18 frames at 12 a second, 1.50 seconds; 1,855 bytes packed; worst units 468 (frame 10)
- changed dots a frame: mean 95, worst 329 (frame 10)

**How it reads:** A whale at once, by the brow and the fluke. The table shows two eyes in a hole; this is the first the player sees of whose they are. The tight eye and the swelling are the breath before it. The water is the dearest thing in the set. Weakest: his mouth is on the bottom rows and is hard to find. One bit: good.

## A Sunday Set (`sunset`)

**Played when:** all three gulls are lit, and a Sunday Set begins.

**Shows:** Ocho with the horizon behind him, half asleep. A line comes up on it. It gets nearer, and there is another behind it, bigger, and he has not seen them. He looks to one side, and up. The third is over his head and has teeth. He thinks about that, and grins.

- 18 frames at 12 a second, 1.50 seconds; 2,216 bytes packed; worst units 373 (frame 12)
- changed dots a frame: mean 195, worst 452 (frame 12)

**How it reads:** He faces us and it all happens behind him, so each line is seen before he sees it. Three lines, each bigger, and the last is over his head with its lip coming down. The grin at the end is what makes it good news. Weakest: frames 8 to 10, where two lines cross each other at the sides. One bit: the wave is all fine dots and he stands out of it well.

## Riding it (`ride`)

**Played when:** the big wave picks the ball up.

**Shows:** The ball floats. A hump comes along the water from the left, and stands up, and goes over it; and the ball is in the tube, going round and round, with the lip coming down in front. It is spat out of the end and away.

- 18 frames at 12 a second, 1.50 seconds; 2,442 bytes packed; worst units 344 (frame 6)
- changed dots a frame: mean 168, worst 322 (frame 6)

**How it reads:** A breaking wave with a ball in the tube, and it reads from the outline alone. The wave stands still from frame 7 and the ball turns, which is cheap and looks like speed. On the table the ball goes up the shoulder and off the top; here it is thrown out of the end. Weakest: the lines in the water are few. One bit: good.

## Gold (`gold`)

**Played when:** into the hole in the wreck, and out with gold.

**Shows:** The wreck's deck and the hole in it. The ball drops in, and the deck jumps. Something glints down there. Coins come up out of the hole and go everywhere, and the ball comes up after them on a heap of the rest, wearing the crown.

- 15 frames at 12 a second, 1.25 seconds; 1,986 bytes packed; worst units 322 (frame 12)
- changed dots a frame: mean 172, worst 437 (frame 3)

**How it reads:** A hole, a glint, coins, a king. The crown is the joke and stays up for the last five frames. Weakest: the deck is stripes, and says wood only by its nails; frames 6 and 7, where coins overlap as they leave the hole, are lumps. One bit: good, the coins are rings.

## The clam (`pearl`)

**Played when:** the ball into the clam.

**Shows:** The clam stands open. The ball drops in and it snaps shut. It thinks: one dot, two, three. It has an idea, and opens, and the idea is a pearl.

- 16 frames at 12 a second, 1.33 seconds; 1,870 bytes packed; worst units 399 (frame 10)
- changed dots a frame: mean 148, worst 489 (frame 11)

**How it reads:** The three dots are what everybody knows from a telephone, and a clam that is typing is funny for that reason. Nothing moves for five frames but the dots, on purpose. Weakest: open and shut are different drawings with one frame between them. One bit: good.

## Good bird (`scoop`)

**Played when:** a fed pelican has the ball off the urchins.

**Shows:** The ball comes down on the urchins. The pelican's bill comes in from the left, open, and goes under it, and shuts; and there it is in the pouch, up out of their reach, and he is pleased with himself.

- 12 frames at 12 a second, 1.00 seconds; 2,117 bytes packed; worst units 381 (frame 9)
- changed dots a frame: mean 224, worst 402 (frame 3)

**How it reads:** The bill is as long as the glass is half wide, and that is a pelican. The ball shows through the pouch. Weakest of the set with `gold`: frames 1 to 3, before the head is in, are two moving shapes. One bit: the pouch goes fine and the ball in it stays bold.

## A bite (`hook`)

**Played when:** the boy's hook has the ball away from the crab.

**Shows:** The crab has the ball between his claws, and looks at nothing else. The boy's hook comes down behind it. The claws come together where it was. He looks up after it, and then down, and tries them again.

- 12 frames at 12 a second, 1.00 seconds; 1,665 bytes packed; worst units 360 (frame 4)
- changed dots a frame: mean 108, worst 212 (frame 4)

**How it reads:** The crab does it: two eyes on stalks that follow the ball out of the top and then look at the floor. The hook itself is small, and is gone behind the ball's edge for two frames. The boy is not in it; the line is his. One bit: good.

## Out of breath (`flat`)

**Played when:** eight seconds under water: it goes flat, and sinks to the eye.

**Shows:** The last bubble leaves the ball. Then all of it does, and the ball goes about the water like a let-go balloon and is a flat thing sinking from side to side. Down there two eyes open. They watch it down between them, and shut. A bubble comes up.

- 29 frames at 12 a second, 2.42 seconds; 1,625 bytes packed; worst units 175 (frame 18)
- changed dots a frame: mean 81, worst 159 (frame 18)

**How it reads:** Very cheap, because it is mostly dark, and the dark is what it is about. The two eyes are the pit's, from in front. The bubble at the end is rude. Weakest: the flat thing could be a boat for a frame or two, if the balloon before it were missed. One bit: good, it is all outline and solid.

## Goodnight (`gameover`)

**Played when:** the last ball.

**Shows:** The sun goes down into the sea, and Ocho goes across in front of it lying on his board, black on the light, one arm up with its fin on, waving. The stars come out one at a time and he is still waving; and then he shuts his eyes.

- 22 frames at 12 a second, 1.83 seconds; 1,842 bytes packed; worst units 252 (frame 6)
- changed dots a frame: mean 79, worst 192 (frame 6)

**How it reads:** The sun is the biggest bright thing in the set, and he is a hole in it. When he leaves it he is lit instead. Weakest: small as he is, he and the raised arm could be a snail to somebody who had not just played the table. One bit: as good, the sun is solid.

## The pages

Only what a clip wants said after it; the table's other words are not here. `spages.json` has them as data, `spages.png` with example figures. `tools/ffpages.py` packs them as it stands (**438 bytes**), and its own drawing of each is held to these pictures, both halves of the blink.

| page | what it says | what brings it | until |
|---|---|---|---|
| `overbord` | MAN OVERBOARD / BLIMP JACKPOT / {POINTS} | as `gondola` ends: the ball let go again | 2 s, then `hanging` |
| `hanging` | {SCORE} / HANG EIGHT / ALL X5 / {SECS} | as `hang` ends, and all through HANG EIGHT | the mode's end |
| `blows` | THAR SHE BLOWS / {POINTS} | as `spout` ends | 2 s |
| `sunday` | {SCORE} / SUNDAY SET / RIDES X2 / {SECS} | as `sunset` ends, and all through a SUNDAY SET | the set's end |
| `riding` | RIDING IT / {POINTS} | as `ride` ends | 1.5 s |
| `treasure` | GOLD / {POINTS} | as `gold` ends | 1.5 s |
| `apearl` | A PEARL / {POINTS} | as `pearl` ends, the green fin already won | 1.5 s |
| `afin` | GREEN FIN / {FINS} OF 8 | a fin is won; as `pearl` ends when it is the clam's | 2 s |
| `goodbird` | GOOD BIRD / HUNGRY AGAIN | as `scoop` ends | 1.5 s |
| `abite` | A BITE / IT WANTS BAIT | as `hook` ends | 1.5 s |
| `breath` | OUT OF / BREATH / COME UP FOR AIR | as `flat` ends | 2 s |
| `over` | {SCORE} / GAME OVER / {FINS} OF 8 FINS | as `gameover` ends | a key |

- `overbord`: The jackpot as it stands, five times over.
- `afin`: GREEN stands for whichever of the six it is: a page each, or a value.
