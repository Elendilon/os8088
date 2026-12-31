# Floppy Flipper - what is still open

**Status: a register, written at the first release (2026-12-24).** The game is
[FLIPPER-SPEC](../FLIPPER-SPEC.md); the plans it was built to are in
[completed/](completed/FLOPPY-FLIPPER-PLAN.md) and the diary is
[HOW-FLIPPER-WAS-BUILT.md](../HOW-FLIPPER-WAS-BUILT.md). Each line below was held to the code
or to the section it names. Nothing here is promised. "Section N" is FLIPPER-SPEC's.

## 1. Never run

- **kern_mega on a CGA or a Hercules, on a 286, or from above 1MB.** All three tables have played
  there on a VGA under Bochs, which has only that card and a 386. Section 9.
- **Real hardware**: a 5150 with a CGA or a Hercules, a real 6845 (that the start address
  and R5 written in mid-frame land together: 67.6), a real EGA, a real AdLib and a real PC
  speaker. A 4.77 MHz machine with a real VGA, whose wait states MartyPC does not charge.
  A drive with its door open or a change line under "Reload tables" (85.5).

## 2. Work

- **An EGA arm of its own** (the old plan's W9). An EGA plays the CGA's picture in cyan, red
  and white, with no fine scroll and none of 640K's looks (97.6).
- **The next table: EIGHT WAYS**, the surf table, chosen 2026-12-25. It plays in a page, and its
  way into the engine is begun: [FLOPPY-FLIPPER-SURF-ENGINE.md](FLOPPY-FLIPPER-SURF-ENGINE.md).
- **Another after it.** Six Christmas designs, the same way as the surf table's six:
  [FLOPPY-FLIPPER-CHRISTMAS.md](FLOPPY-FLIPPER-CHRISTMAS.md).
- **Tables in reserve.** NO CARRIER came second to 640K, has a playable layout and a ball
  the owner picked ([RETRO](completed/FLOPPY-FLIPPER-RETRO.md) 9.3); VBLANK and SIDE B there too.
  OVERWOUND, MINERVA, ANTICLOCKWISE, COMPLICATIONS and OPUS 8088 are in
  [CLOCKWORK](completed/FLOPPY-FLIPPER-CLOCKWORK.md); deep sea and carnival are pitches in
  [the plan](completed/FLOPPY-FLIPPER-PLAN.md), 16.2.
- **Room for one.** A table of its own needs no room on the disks there are (85.5). On them:
  the 720KB disk with all three has some 44 of its 713 clusters left, which is no fourth table;
  ESCAPEMENT's 360KB disk 25 of 354, the other two about 91. A table's code and head
  have 35,328 bytes, of which 640K leaves 230 on the VGA (118.3, 118.13: it was 144, not the
  thousand this said; the build says now when a table is over). ESCAPEMENT's sound is
  24 bytes under what a chunk may be (115.2), its covers 13 to 45 under their rooms (60.9).
- **Disk room or launch time, a choice for each disk** (126.18, 2026-12-31). The game is packed two
  ways: small (76KB), or fast (90KB) and up to 1.5 s sooner on a Hercules. Every disk has the fast one
  today, for every one has the room. **When the last tables are in, look at each disk
  again**: one with 15KB to spare, and two clusters more, can have the fast one; one that is full
  the small one. EIGHT WAYS' 360KB disk has 9 clusters left with the fast one, 23 with the small.
  The 1.44MB disk: `flip-144.img` (`make flippertall`) has all four tables and the fast
  game in 920 of its 1,423KB, so two or three tables more. If it is short by a little then, some 5KB are to be had where all tables have the
  same maps (126.17, "What the four table files share").

## 3. Known faults

None stops a game.

- **A Shift let go under the help pages, its release lost,** holds its flipper up until it is
  tapped (66.1). Why a release was lost on MartyPC's VGA was not found.
- **640K on a 4.77 MHz Hercules**: a flip with the ball lying on a flipper has 6 to 10 of 144
  frames late, the clock 0.94 at the worst (118.9): the chase's rows. Turbo's flips owe steps for
  up to nine images at half refresh (103; `FFE_STRIKE3`, 118.10, is the cure built and left off).
- **`flipper-played-herc` can go red at every refresh**, 1 run in 10 (105.6, 118.12): a sprite or
  the ball IN the view paid behind the beam where the next image is on time. The VGA's like fault
  had another cause and is mended (118.12); this one has no local cure. A 4.77 MHz machine does
  not play at that rate by itself. Once, in 1 run of 26, a played game on the Hercules at half
  refresh had one image with 38,263 wrong pixels, the ring right at its end; not seen again (118.9).
- **The refresh is a constant.** On 86Box's ATI 18800 the game's VGA mode comes out at 60 Hz and
  the game is a seventh slow, with nothing late (118.1). Whether a real card does it is not known.
- **On a CGA the ball's line left the view** on 20 of 6,144 images of one replay, 28 lines at the
  worst (63): the camera rule's own gap.
- **A ball rolling back down Event Horizon's ramp** is given to the floor up to 12 units before
  it has crossed the sill (the model's; `floppy-flipper/sim/CHANGES.md`, the cover's entry).
- Now and then a call of the displays' late pass takes twice what it was given (92.9), and one
  pixel of one image was wrong once on 640K's Hercules (99.3). Neither is explained.
- **The cast's pieces in RAM** (`ffcast.inc`, 121) are wrong for an image now and then: 34 and 45 images
  of 5,000 on the old cut and the new (126.19), 4 to 60 pixels, a piece written with care in an image that
  ran long, once for a second. **No table has it**: EIGHT WAYS' cast is another (126), and only the test's
  table `ff8cast` is left. `flipper-cast-vga` goes red by where its 1,500 images fall. To be mended before
  a table takes it up, or taken out.
- **The window** lists eight tables, five at a time, with no scroll bar; scores are each
  disk's own (57.8).
- **Words that wrap** (118.16: the freeze of 2026-12-26 and what the sweep behind it mended).
  Left, and none stalls or stops a thing: a show's "steps since" - the game over's pages, the
  opening while the first ball waits - begins again after 65,536 steps in the one state (7.8
  minutes at 140 a second); a blink read off the model's clock divided (640K's HLT, RECALC's
  slot) is a beat short as the word wraps; a clip whose last frame stands for 65,536 steps has
  its count of frames go back to 1 (what the module then shows was not run); the speaker's bass
  rule reads a lead silent for a whole turn of the song's clock as just ended, for two sub-ticks.

## 4. Debts

- **ESCAPEMENT has no staged scripts and is not on the coverage list** (97): `ffgaps.py` and
  `ffstage.py` know Event Horizon and 640K. Its traces met 48, 44 and 46 of its 52 events (113.1).
- Two pins in `tests/pins.txt` marked N: the engine at the desktop, and the window's part. They
  move while a launch claims (85.6) and at no other time.
- The checks step by whole frames where a wait on the guest's state is wanted
  (`tests/hostwait.txt`).
- The test engine has some 1,500 bytes left of the 65,024 a part may be (95.6).

## 5. Offered, and not built

- **What the last pass left** (118): a cradled ball's steps replayed (its state runs in a cycle of
  3 to 8 steps and each costs 9k to 12.5k clocks: 118.4); Turbo's fifth step waiting in a strike,
  and the row's margin (118.12); thirteen colour runs falling due together, 7.6k (118.13); a
  strike's frame taking less from an AdLib (118.8: each changes the music's model); the driver's
  gate loop round a raw register pair, 430 to 590 clocks (118.11); a key's release timed to the
  step and not to the image (118.10: it goes with whatever the flipper's rule becomes).
- Half-steps for the Hercules's chase on a 4.77 MHz machine (101.5): the time is there since
  the ring's rows are written ahead, at the price of a few late frames on 640K. **The owner's
  to say.**
- Three changes to the models that would make a strike cheaper (12.5, 91.5).
- Smaller files (102.6, 117.7).
- 640K's POST clip as attract begins (64.7).

## 6. Parked by the owner

After the first release or never: Spaghettification as a game on the display; recorded demos;
up to four players; a choice of camera; difficulty levels. Older ideas nobody has asked for
since: an inspect mode, ball skins, a score attack over the serial link, the joystick; Event
Horizon's extra ball, its mystery award and the moon as a jackpot.

## 7. Told to the owner, and not answered

Each is in the game as it says. None needs an answer to ship.

- **How a flipper feels.** With the ball by the pivot the rise is slow: the model's rule (118.10).
  Prototypes of other rules (a stroke the hold's length cuts short, the lever's zero where a cradled
  ball rests) are on a page of their own with a bench, and on disks; none is in the game.
  They are kept in [floppy-flipper/feel/](floppy-flipper/feel/README.md): the report, what other
  games do, and the prototypes as a patch.
- **`FFE_STRIKE3`** (118.10): at half refresh the image after one that put steps off for a strike
  may be a refresh longer and takes what it owes. Off. With it a held flipper is up in 8.0
  refreshes for 9.8 on a 4.77 MHz VGA (the model: 6.8) at the price of one long image a flip.
- **The sound driver's waits** (118.11, SPEC.md 34.12.1): an OPL2's are 3 and 14 status reads on an
  8088 where they were 6 and 35. No emulator loses a write that came too soon: a listen on a real
  AdLib or Sound Blaster 2.0 is owed.

- The cover hides the ball under most of each flared guide at the ramp's mouth, which the
  brief had left out (60).
- With the ball at the top of a VGA's view the palette is written after it, with the beam in
  the picture. On a card whose palette sparkles when it is written then, the top lines would (54).
- The mode's, the ball save's and the skill shot's clocks stand while the hole or a wormhole
  holds the ball (42).
- The Hercules's field is 312 of the card's 348 lines, so that circles stay round (2).
