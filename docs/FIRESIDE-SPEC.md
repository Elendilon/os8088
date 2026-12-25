# FIRESIDE-SPEC - the Christmas demo's contract

**FIRESIDE** (`apps/fireside/`, `FIRESIDE.O88`): a Christmas demo for a 4.77 MHz 8088 with a VGA. A warm log
cabin; Mrs. Claus in her rocking chair by the fire; a tree; snow at the window; and, when the camera climbs,
Santa on the roof with the sleigh and the reindeer. At least a dozen whole Christmas songs. No words on the
screen: the story is told by the picture. Everything fits one 360KB floppy. Cited as `FIRESIDE-SPEC N`.

## 1. The picture

- `FSXM_MODEX` with mode 13h's 400-line vertical timing written back: unchained 320x200 in 256 colours, 70 Hz, 80
  addresses a line (FLIPPER-SPEC 2; `apps/flipper/ffvga.asm ffv_mode200`). Video memory is 65,536 addresses a
  plane: 819 lines.
- A **scene** is one picture 320 wide and 200 to 800 lines tall, in video memory from address 0. The camera is the CRTC's
  start address, so a scroll costs nothing. A scene of 600 lines is roof (0-199), loft (200-399), room (400-599).
- What is left of video memory is the engine's: cels kept there for latch copies (section 3).

## 2. The colours

One table of 256, by index: 0 black (always); the COMMON art and the common runs; then the ZONED bank. A scene with
a split (a, b) shows its lines above a in the TOP bank's colours and those from b in the LOW one's; b - a >= 230, so
no view has both, and the engine rewrites the bank while the camera is between `b - 200` exclusive and `a`
inclusive, spread over refreshes.

- **Art** colours stand still but for the LIGHT: each has a value a mood, and in each mood one with the fire flaring.
  `flick` lists the indices that follow the fire (at most 44 shown at once): value = base + (glow - base) x level / 8,
  the level by a table, a step every `ms`.
- **Runs** are palette animations: n colours, F frames, `ms` a frame, an order (`seq`) if it is not 0, 1, 2...
  kind `cycle` plays by itself (`ms` 0: stands until the script gives it a rate), kind `state` stands at the frame the script says.
- A blank takes 48 colour writes; steps due together are spread over the refreshes that follow.
- A mood changes by a crossfade; a fade is all 256 toward black.

## 3. The clips

A clip is a rectangle with P poses; pose 0 is home, what the plate shows. A sequence is a list of (pose, ms). A step
writes only the pixels that differ. The packer makes a delta for every pair of poses some sequence, or the
seam between any two sequences of a clip, puts side by side. No two clips change the same pixel.

`hold` is the sequence that repeats by itself; a sequence that is PLAYED starts when the pass now running ends, goes once,
and the hold goes on from its start.

A step is written while the beam is not in its rows: after the beam has left them, or in the blank.

## 4. The script

A list of commands, run from the first; at the end it begins again (every clip home, every rate and state as the
document has them, the mood the first, unless the script put them back itself - which it should).

| command | |
|---|---|
| `("cam", line, sec)` | the camera to `line`, eased in and out; waits until it is there |
| `("pan", line, sec)` | the same, not waited for |
| `("wait", sec)` | |
| `("play", clip, seq)` | once; not waited for |
| `("playw", clip, seq)` | once; waits until its last pose has stood its time |
| `("loop", clip, seq)` | the clip's hold from now on; None: it goes home and stands |
| `("state", run, frame)` | a state run's frame |
| `("rate", run, ms)` | a cycle's rate; 0 stops it where it is |
| `("mood", name, sec)` | crossfade; not waited for |
| `("fade", "out" or "in", sec)` | waits |
| `("sfx", name)` | an effect of section 6 |
| `("maybe", percent, n)` | the next n commands are run that often, else skipped |
| `("oneof", a, b, ...)` | blocks of a, b, ... commands follow: one of them is run, by chance, the others skipped |
| `("times", k, n)` | the next n commands are run k times; k may be `[low, high]`, by chance. Not deeper than 4 |
| `("song",)` | waits until the song that is playing has ended; without music it goes on at once |
| `("scene", name)` | fade out, another scene from its script's start, fade in; the music goes on. A scene always begins FRESH, as its document has it (even when it is the same one again), so a script that ends with this owes nothing: no clip need be brought home, and no step from its last pose to its first exists |

A block that `maybe`, `oneof` or `times` counts is whole commands, those inside it included (a `times` of 3 counts itself and its 3 where it stands in another block).

`tests/fireside/` holds the engine to the host's picture: `Scene.picture()` and a frame grabbed under MartyPC are the same pixels.

## 5. The document

`apps/fireside/art/<scene>.py` paints with `firekit.py` and writes `art/out/<scene>.json`: `name, lines, split, bank, moods, views, script,
plate` (lines x 320 bytes), `art` {common, top, low: first, n, rgb[mood], glow[mood], flick}, `flicker` {levels, ms}, `runs`, `clips` {x, y, w, h,
poses, px (poses x h x w), seqs, hold}. Bulk is base64 of deflate; colours are DAC values, 0-63. `tools/fspack.py` turns it into the
disk's form (section 7); `art/page/` plays it in a browser.

## 6. Sound

`apps/flipper/ffsnd.inc` and `tools/ffmusic.py`'s formats, included, not copied: an AdLib or the PC speaker, one score. The songs are
`apps/fireside/music/*.bmu`, the instruments and effects `bank.bmb`. All tunes are in the public domain, the arrangements are ours. They play one after another over whatever
the picture does; **N** the next, **P** the one before.

Effects (names for `sfx`): `bells` (sleigh bells, a shake), `hoof` (a stamp on shingles), `thump` (a landing), `poof` (soot, snow
falling off a roof), `whoosh`, `creak` (the chair), `meow`, `chime` (a star, magic), `ding` (a clock, a glass), `knock`, `hoho`, `pop` (the fire), `tick`, `snore`.

## 7. The scene file

`tools/fspack.py scene DOC.json --sfx fsmusgen.inc -o NAME.FSC` packs a document; `count DOC.json` says in seconds what the clips take of
the engine's room; `scene ... --budget` prints what every piece takes on the disk. Whatever does not fit or does not
exist is refused by name. The file is unpacked and made again on the host before it is written (`Card`), and every step must
show its pose. `apps/fireside/fidefs.inc` has the same records as the packer; a change is made in both.

**The file**: a header of 32 bytes that is not packed (`FSC1`, version 1, chunks, the head's bytes in memory, a dword: the bytes behind it, the
first line), then 12 bytes a chunk (kind, packed or not, an argument, where, its bytes there and unpacked), then the chunks,
each packed by `tools/ffpack.py` (FLIPPER-SPEC 117) with this disk's own weights: a byte is worth 4,000 clocks, and no match is
longer than 400 bytes, for the loader looks at the clock between two. The loader runs the chunks in their order:

| kind | |
|---|---|
| 1 HEAD | the records of 7.1, to the front of the scene's segment |
| 8 PAL | the colours, to their place behind it, and everything is set to its start |
| 2 PLATE | up to 200 lines, a byte a pixel, to the line in the argument |
| 5 SHOW | the first view is there: the light comes up |
| 7 GO | the script and the colours begin, though no clip is made yet |
| 3 BUILD, 6 LOAD, 4 PIX | 7.3's program, its two lists of numbers, and pixels, which run it |
| 9 PLATED | the picture is all there: the camera may move |

### 7.1 The head

A header of 48 bytes; a record of 34 for each stretch of colours (numbers that are written together: the common art, the part of it that
follows the fire, each run, each zone's); one of 40 a clip, half of it the engine's; the clips' sequences; for each clip a table of
poses by poses: which step to make first from the one to the other; the script in bytes; the name of the scene after this one. Behind it is room for what the
loader makes: the cels' records (8 bytes), the steps' (12), the steps' lists of cels, the colours, and the flicker's tables: nine levels of every
colour that follows the fire, for each mood.

### 7.2 The colours

A stretch is moods x frames x colours x 3 values. Its record says in which order its four counts are run through and whether the values are differences to the
frame before or to the mood before; the packer tries all ways. A frame that no order shows is left out, and moods that are
the same are there once.

### 7.3 The clips

What changes between two poses is kept in **cells**, four pixels that share an address, and in **cels**, the cells of one band of
a clip's lines for one step in one direction. A cel lies in spare video memory, where a cell is a byte copied through the latches, or in RAM,
where it is four: the packer gives video memory to the cels the show uses most. In RAM a cel is a count of runs, the runs
(cells to skip, cells to write), a 0 count, then the cells of each plane it writes; in video memory the cells lie behind each run.

**On the disk there are no cels.** There are POSES, and which steps go between them; the loader draws the poses in RAM, a byte a pixel,
behind the cels, and takes the cels off them (`fimake.inc`). A pose is made from an earlier one that is still there. A line of it is that one's, or
home's, or home's with a piece of a line of the other's over it, moved sideways by up to 127 pixels and up or down by as many lines; then come the
stretches that are wrong, each home's again or off the disk. So a figure that slides, rocks or nods costs what is new in it, and what it uncovers costs
nothing. The packer tries every pose with every other one, moved in the ways that match most of it, and takes the cheapest that the loader has room to keep.

The program's bytes: 1 a clip (its box, where its poses will lie, which planes of which cells are its own where another clip has pixels), 2 a pose (its
place, the other's, a code a line), 16 and up a step to it, from it or both, each cel's code behind it (0 new and in video memory, 1 new and in RAM, 2 and 3 one that
is there already), 5 the clip's hold is made and it may move, 6 it is all made, 4 another chunk of pixels follows, 0 the end. Clips are made in the order the script wants them, those of
the first view first, and in a clip the poses of its hold first.

A step's record has when it may begin: from so many PIT counts after the beam has reached the clip's first line, to so many after that less a
refresh. The loader reckons it from the cels' clocks, which were measured (section 9), and stays 120 counts, a line and a half, off the beam.

## 8. The engine

### 8.1 A refresh

`fi_frame`: the blank is waited for; up to 48 staged colours are written; the clock; what is left of a step the blank came into; the camera; the next
blank's colours; the script; the clips' sequences; which steps are due. Then pieces (`fi_unit`) until the next blank is near: the start address, once the picture
runs; the sound; a step whose time has come. A refresh that is missed is counted (`fi_miss`) and made up for: everything goes by the clock.

IRQ0 runs at 36.4 a second (`FSXF_RATE`, divisor 32,768). The kernel's own clock and the disk's motor go on by it. While a disk is read its hook writes the
colours and makes steps (`fi_hook`); it calls nothing in the kernel, so the sound cannot go on there, and 8.3 follows.

### 8.2 The colours

What plays by itself is a list of times; what has stepped goes into a queue, and a blank takes as many as it can from the queue's head (48; 32 while two moods
are mixed). A longer stretch takes the blanks that follow, one behind another.

### 8.3 The songs, and the disk

`SONGS.FSM` (`fspack.py songs`): the sound bank and every song, one stream; all are in memory from the start. A song is over at its last order row; then there is a silence of 1.5 s. The
next scene's file is read AHEAD in those silences, two cylinders at a time and two reads a silence at the most, so that no disk is read under a song. When a script comes to
`scene` and the file is not whole, the song is waited for and the rest is read in the dark. A key asks for a scene at once.

### 8.4 A step

It begins behind the beam and is over before the beam is there again, or before the beam comes. One that takes longer than that is written from behind the beam over
two or more refreshes, top to bottom; the sound and the colours go on between its cels.

### 8.5 The loader beside the show

Unpacking and making go on in whatever a refresh has left, in legs of about 7,500 clocks; before each the clock is looked at (`fi_poll`, `mk_pay`), and when a leg would not fit
before the blank, the refresh's work comes first. A `play` waits until its clip is made, a camera command until the picture and the holds of the clips on its way are.

## 9. Memory, times and sizes

Measured on MartyPC, an IBM XT with a VGA (`os8088_xt_vga`) under kern_big, with this disk's three scenes. Not run on a real machine.

**The disk**, 354 clusters: the program 14 (23,953 bytes with its variables in memory), the songs 16, HOME 113, TOWN 100, OAK 100, the volume's `ASSOC.DAT` 1: 344, 10 free.

| packed bytes | HOME | TOWN | OAK |
|---|---|---|---|
| head | 2,556 | 3,283 | 2,582 |
| colours | 5,330 | 4,480 | 4,664 |
| plate | 52,764 | 48,647 | 54,929 |
| lists | 12,528 | 13,493 | 11,911 |
| pixels | 41,490 | 31,718 | 27,576 |

**Memory**: four claims, 468 KB in all with the package's own region: the scene (the head and the cels; 261 KB for HOME, and 264 are the most, `CLAIM` in the
packer), the loader's buffer 63, the songs 30, a packed scene 113. All of them may move. The heap has 479 KB free before the show on a plain machine and 16 during it; with a
sound card's driver 471 and 7. With less the show does not begin and says so. After Esc none is left.

**From the double click**: the show's mode after 3.5 s, the first picture 9.6, the music and the script 19.1, HOME all made 89 (with an AdLib 91). 7.4 s of it is
reading, 12.2 unpacking. From black at a change: the picture after 3.5 to 3.8 s.
After the script's start: HOME, Mrs. Claus's hold alive after 10 s, Santa's 27, all made 70; TOWN, its first clip 5, all 52; OAK, its robin and owl 7, all 45.

**The load**, of a refresh, once a scene is made: HOME 30% in the mean, 69% for 95 in a hundred, 96% the worst; with an AdLib 31, 70 and 100; OAK 22, 35 and 68; TOWN, in an act, 25, 37 and 96.
None was missed in those 30 s. The sequencer takes 2,100 clocks a call with the speaker, 3,200 with an AdLib, 27,000 the worst.

**At full length** (411, 514 and 509 s): 4,835 frames looked at, one of them not the document's: two last lines of Mrs. Claus's skirt came a refresh late, while HOME was still being
made. Of some 87,000 refreshes after a scene was made one had no frame, of some 13,000 before that 62. The next scene's file was there whole when HOME and OAK ended, and half of it when
TOWN did: the rest is read by a dimmed picture, some 5 s. While a song plays the sequencer is called every 35 ms at the least, through unpacking and making too.

**The long steps**: a step that is written over several refreshes is seen to wander down the picture. The packer gives video memory to those that are seen the most and the longest, and what is left of it to parts of the
longest. TOWN's glide of the sleigh had two of 11,000 pixels that took 10 and 11 refreshes. A step writes the team anew however short it is, so the glide has no short steps now
(216 and 104 pixels from his place, and then 112 and 270 beyond it) and the large ones all fit: the longest, when he comes in at the edge, takes 4, those across the moon 3.

**What a camera on its way can do**: a clip that hangs out at the top of the view, and steps while the camera climbs past it, had its last lines wrong for one refresh, once in some 2,500 (TOWN's
gallop, seen with the act hurried on; the show's camera is at rest by then, and with it so the whole flight is the document's, 2,480 frames of it).

**Clocks of a cel** (the packer's and the loader's constants): in video memory 610, 58 a run, 18 a cell; in RAM 250, and for each plane 198, 72 a run, 18 a cell.

## 10. The checks

| script | row | |
|---|---|---|
| `tests/fireside/fsplay.py` | `fireside-show` | a stretch of a scene: every finished frame against the document, pixel for pixel, refreshes missed, the load, the camera's steps, the claims after Esc. `--act CLIP:SEQUENCE --line N` judges an act, once the camera is at that line. `--break pose`, `line` or `colour` must turn it red |
| `tests/fireside/fschange.py` | `fireside-change` | a change of scene: no read under a song, the sequencer's longest gap, the silences, the new scene's frames |
| `tests/fireside/fskeys.py` | `fireside-keys` | every key; Esc while it reads, makes, shows; too little memory |
| `tests/fireside/fsloop.py` | `fireside-loop` | all three scenes at full length, a look every 10 s |

`fslib.py` holds the host's side: the DAC and the picture that a state of the engine must show. All are `soak`; `build/fire360.img` is what they boot.
