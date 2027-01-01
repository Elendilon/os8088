# Sound and displays: where their time falls (2027-01-01)

Written for FLIPPER-SPEC by the agent that did it. Clocks are MartyPC's, 4.77 MHz, the ball at half refresh, a Sound
Blaster whose AdLib passes for an OPL3 (a real OPL2 is 460 clocks a register more).

## What it was

An image's sound was made behind its flip, which is the next image's time: EIGHT WAYS on a VGA, 2,019 images of a game,
9.6k clocks in the mean, 19.8k at 90 of 100, 35.9k at the worst. By part, of 9.6k: the driver 2.2k and the kernel's door
to it with the interrupts 1.3k; the sequencer and the batch 5k. ("spine fs_owed" in ffplay.py's tables is SOUND.DRV:
it lies behind the spine's last symbol.) The image that made the sound then waited for its retrace, 30k to 60k clocks in
most; and one that was late waited for the third.

## A frame's sound in its own wait (`ffdisp.inc` `ffe_snda`, `ffe_sndo`; `flipper.asm` `ff_sndcb`; `ffsnd.inc` `fs_ahead`)

Behind an image's work and the wheel, before the displays' late pass, in goes, each begun only where the clock says it
ends FFE_NEAR (1,100 counts) and 300 before the rise:

1. the song the state wants (`FFTH_MUSWANT`; `ffe_mwant` leaves it out behind the flip, `[ffe_mwd]`);
2. the frame's events heard and its sub-ticks stepped. The period is known though the frame is not over: two refreshes,
   or three when the second rise has gone by. The spine says what it may take (`FF_AHSTEP` and on: a row's reads by the
   channels that have one);
3. the AdLib's batch made, by the voices it is owed for;
4. the batch SENT when `[ffe_sndw]` counts are left, 1,700 and 344 a register: a real OPL2's waits and a timer's
   interrupt. So always at one distance from the rise, some 3 ms sooner than it was, and the song keeps its time.

What has no time is done behind the flip, as all of it was. There `fs_frame` has the period that was, less what was
taken for it: a few counts, of either sign, so `[fs_acc]` is signed. At every refresh of the ball nothing is changed
(118.12), nor in attract, nor over a game's end. The Christmas cards assemble `ffsnd.inc` without `FS_AHEAD`: byte for
byte what they had.

**The same sound**: `tests/flipper/ffahead86.py`, on the host, plays the four tables' songs, effects, cuts, stings,
hangs and fittings twice, as it was and with random frames of it ahead, with late frames and waits that were too short
among them. Every register in its order, every tone, and the song's clock to the count are the same.

## An image whose rise is all but here begins nothing more

The wheel, the late pass and the rows ahead took 3k clocks to find that there was no time, and one late image in eight
was late by them. The look at the clock that `[ffe_need]` takes says it now (`.near`, `[ffe_near]`).

## The late pass knows a slow VGA

`ffe_dlate` gave `FFV_DLATE` the time there was in units timed on a card that holds the bus for nothing; `ffe_display`
has scaled it since 123.6 (`[ffe_dslow]`). On an OTI-037C a pass wrote 39% more than fitted.
