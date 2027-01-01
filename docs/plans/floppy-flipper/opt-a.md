# EIGHT WAYS on a VGA pays for less (text for FLIPPER-SPEC)

Figures are `ffclocks.py --mode flipping` on an OTI-037C (`FF_WAITS=oti037c`) unless they say otherwise: the same keys, 2,817 images of play of seeds 5, 11 and 31.
One build's late images differ by about ten of a seed's 120 from run to run.

## An image that is done just before its sync shows first

Every table, every card (`ffeng.asm`, `..@ffe_t_mid`). Between the last of an image's work and the start address lay what the next image is to be given (`[ffe_need]`), a look whether the first
rise is past, the wheel, the displays' late pass and the rows ahead: 4.9k clocks when none of them had time for anything. Of 1,367 late images in three games 361 had been composed in those last 5k clocks.
Under `FFE_HURRY` counts from the sync, 1,600, which is the least that any of them keeps, the card has the start address first (a VGA; a ring card goes straight to the wait), and the rest is reckoned behind it with the clock that was read before.

## The cast on a VGA (`ffocv.inc`)

- **Its colours are told before anything is drawn** (`ffov_drawn`, `ffo_props`): they are told whatever there is, and were 4k to 8k clocks nobody had reckoned with.
- **What a thing takes is an OTI-037C's**, nine times of ten, and holds for the PVGA1A, which is quicker: his mouth 14k clocks, a loose thing 39k, its cell alone 20k, the rest of it 20k.
- **An image that is late has till the next sync and no longer** (it was given 68k clocks whatever the hour), and one in which a page is being drawn is not late for that (its 4,500 counts were taken off before the question).
- **Nothing is begun in the image that copies a page to the display in the view**, but for whom the ball has met, and the diver when he has waited as long as he may.
- **The diver waits no longer behind a flipper than else.**
- **His head under the board goes in the image whose view has his eyes**, whatever that image has (`ffov_drawn`).

## The cast in RAM is the test build's (FLIPPER-SPEC 121)

`ffcast.inc`, its spine part and `ffe_ahead`'s are under `FF_TEST`: no table that ships has one. 1.2KB of `FLIPPER.O88`; the module's claim is what it was, for the writer lay in the cover's room.
