# Sound and displays: where their time falls (2027-01-01)

Written for FLIPPER-SPEC by the agent that did it. Clocks are MartyPC's, 4.77 MHz, the ball at half refresh, a Sound
Blaster whose AdLib passes for an OPL3 (a real OPL2 is 460 clocks a register more).

## What it was

An image's sound was made behind its flip, which is the next image's time: EIGHT WAYS on a VGA, 2,019 images of a game,
9.6k clocks in the mean, 19.8k at 90 of 100, 35.9k at the worst. By part, of 9.6k: the driver 2.2k and the kernel's door
to it with the interrupts 1.3k; the sequencer and the batch 5k. ("spine fs_owed" in ffplay.py's tables is SOUND.DRV:
it lies behind the spine's last symbol.) The image that made the sound then waited for its retrace, 30k to 60k clocks in
most; and one that was late waited for the third.
