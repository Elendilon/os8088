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
ends `FFE_NEAR` (1,536 counts) before the rise:

1. the song the state wants (`FFTH_MUSWANT`; `ffe_mwant` leaves it out behind the flip, `[ffe_mwd]`);
2. the frame's events heard and its sub-ticks stepped. The period is known though the frame is not over: two refreshes,
   or three when the second rise has gone by. The spine says what it may take (`FF_AHSTEP` and on: a row's reads by the
   channels that have one);
3. the AdLib's batch made, by the voices it is owed for;
4. the batch SENT when `[ffe_sndw]` counts are left, 1,900 and 344 a register: a real OPL2's waits and a timer's
   interrupt. So always at one distance from the rise, some 3 ms sooner than it was, and the song keeps its time.

What has no time is done behind the flip, as all of it was. There `fs_frame` has the period that was, less what was
taken for it: a few counts, of either sign, so `[fs_acc]` is signed. At every refresh of the ball nothing is changed
(118.12), nor in attract, nor over a game's end. The Christmas cards assemble `ffsnd.inc` without `FS_AHEAD`: byte for
byte what they had.

**The same sound**: `tests/flipper/ffahead86.py`, on the host, plays the four tables' songs, effects, cuts, stings,
hangs and fittings twice, as it was and with random frames of it ahead, with late frames and waits that were too short
among them. Every register in its order, every tone, and the song's clock to the count are the same.

**What it costs**: the looks at the clock and the sums, 2k to 3k clocks of an image's wait. The engine is at 64,000
bytes, a whole number of sectors: one byte more is 512 more of every launch, and EIGHT WAYS on a VGA at 454KB free is
then refused ("wants 323, has 322"). `ffmem.py vga --tables ways` says so.

## The late pass knows a slow VGA

`ffe_dlate` gave `FFV_DLATE` the time there was in units timed on a card that holds the bus for nothing; `ffe_display`
has scaled it since 123.6 (`[ffe_dslow]`). On an OTI-037C a pass wrote 39% more than fitted.

## Figures, with the other three agents' work in (0897bf7d3 / the merge)

The same keys, four steps an image, somebody flipping (`ffclocks.py`), late images: EIGHT WAYS on an OTI-037C 177 / 100
of 1,042 (seed 5) and 137 / 99 of 771 (seed 11); on a CGA 21 / 8 of 982. One build differs from itself by about ten.

As played (`ffplay.py`, three games; before 240 s each at most, now 120 s): late a minute, late of 100 images in a flip:
OTI 211, 40.3 / 140, 26.4; CGA 56, 11.8 / 22, 3.4. No stroke went from end to end with nothing between.

A VGA's displays (`ffparts.py`, PVGA1A, four games of 45 s a side): parts of two pages 28 ms at the worst and 14
before; a page the module has is all on the glass 214 ms on at the worst and 371 before, of 20 and 27 pages seen. How
long a page takes to reach the module was not measured.

Not sent in the wait: a batch that the rows ahead or the displays left no room for. On a Hercules 559 of 752 go there.

## Tried and left

- **The sound keeps its counts from the displays** (`ffe_dtime` less `[ffe_sndw]`): more images had "no time", and a
  page's forced turn made those late.
- **A page's things drawn with less kept before the sync** (1,600, 2,800 and 3,200 counts for 4,608): no fewer late
  images at the last, more at the first.
- **A page's forced turn put off to the next image that can hold it**: no gain seen, and 60 bytes.

## For the owner, or another day

- **SOUND.DRV's batch** (every program's): a call is 2.5k clocks before its first register, a register 900, of which the
  write and its waits are 335 here and 794 on a real OPL2. Some 570 a register are the driver's own tests (`opl_regok`, B0h's image).
