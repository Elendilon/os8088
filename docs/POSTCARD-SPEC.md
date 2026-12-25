# POSTCARD-SPEC - Postcards' contract, and its engine's

**POSTCARDS** (`apps/postcard/`, `POSTCARD.O88`): seven animated Christmas cards for a 4.77 MHz 8088 with a VGA, 320x240 in 256 colours at 60 Hz. No
story: a song plays, the card that is up is alive all over; the song ends, the card fades, the next one is there and fades in, and the next song plays.
Seven cards and sixteen songs, round and round: every card comes to have every song. It needs a VGA (an MCGA or an EGA cannot show it) and 640 KB. Cited as `POSTCARD-SPEC N`.

## 1. The picture

- `FSXM_MODEX`: unchained 320x240 in 256 colours, square pixels, 59.7 Hz, 80 addresses a line. Video memory is 65,536 addresses a plane: two pictures and the cels (8.6).
- A **scene** is one picture; a card's is one glass high. `apps/postcard/fimain.inc` is the engine, and `postcard.asm` is `%define FI_CARDS` and that.

| on the disk | file | card | its words |
|---|---|---|---|
| 1 | `HEARTH.CRD` | the living room: Mrs. Claus knits by the fire, the cat on the rug, the tree | Merry Christmas |
| 2 | `TOWN.CRD` | the village round its tree, the mountain, the moon and the aurora | Season's Greetings |
| 3 | `TOYSHOP.CRD` | a toyshop's window from the snowy pavement | Happy Holidays |
| 4 | `HARBOUR.CRD` | the lighthouse and the boats | Peace on Earth |
| 5 | `OAK.CRD` | the burrow under the old oak, the snowy wood on both sides | Warmest Wishes |
| 6 | `TRAIN.CRD` | the night train over the viaduct | Home for Christmas |
| 7 | `FLIGHT.CRD` | Santa and his team fly home over the clouds | To All a Good Night |

`POSTCARDS="..."` (make) names them, in the show's order; two at the least for a show that changes.

### 1.1 A scene taller than the glass

Without `FI_CARDS` the engine shows scenes of 200 to 800 lines, at 320x200 and 70 Hz, one in memory at a time, with a camera that is the CRTC's start address. That is FIRESIDE, an earlier demo by the same engine, developed apart; no card does it. What is under
`%ifndef FI_CARDS`, `split`, the camera and the scripts' commands for them are for it.

## 2. The colours

One table of 256, by index: 0 black (always), the art's colours, the runs'. 1 + art + runs <= 256. (A scene taller than the glass may have two zones, whose colours have the same
numbers: `split`, 1.1.)

- **Art** colours stand still but for the LIGHT: each has a value a mood, and in each mood one with the fire flaring.
  `flick` lists the indices that follow the fire (at most 44 shown at once): value = base + (glow - base) x level / 8,
  the level by a table, a step every `ms`.
- **Runs** are palette animations: n colours, F frames, `ms` a frame, an order (`seq`) if it is not 0, 1, 2...
  kind `cycle` plays by itself (`ms` 0: stands until the script gives it a rate), kind `state` stands at the frame the script says.
- A blank takes 64 colour writes (8.1); steps due together are spread over the refreshes that follow.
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
| `("wait", sec)` | |
| `("play", clip, seq)` | once; not waited for |
| `("playw", clip, seq)` | once; waits until its last pose has stood its time |
| `("loop", clip, seq)` | the clip's hold from now on; None: it goes home and stands |
| `("state", run, frame)` | a state run's frame |
| `("rate", run, ms)` | a cycle's rate; 0 stops it where it is |
| `("mood", name, sec)` | crossfade; not waited for |
| `("sfx", name)` | an effect of section 6 |
| `("maybe", percent, n)` | the next n commands are run that often, else skipped |
| `("oneof", a, b, ...)` | blocks of a, b, ... commands follow: one of them is run, by chance, the others skipped |
| `("times", k, n)` | the next n commands are run k times; k may be `[low, high]`, by chance. Not deeper than 4 |

A block that `maybe`, `oneof` or `times` counts is whole commands, those inside it included (a `times` of 3 counts itself and its 3 where it stands in another block).

(`cam`, `pan`, `fade`, `song` and `scene` are a tall scene's, 1.1; a card uses none of them.)

`tests/postcard/` holds the engine to the host's picture: `Scene.picture()` and a frame grabbed under MartyPC are the same pixels.

## 5. The document

`apps/postcard/art/<card>.py` paints with `cardkit.py` - `firekit.py` with a line one unit high, the frame (paper, rope and line of foil that gleam round the rim, holly) and the greeting (words from `art/words`, with a glint) - and writes `art/out/<card>.json`: `name, view (240), lines (240), split (null), bank, moods, views, script,
plate` (lines x 320 bytes), `art` {common: first, n, rgb[mood], glow[mood], flick}, `flicker` {levels, ms}, `runs`, `clips` {x, y, w, h,
poses, px (poses x h x w), seqs, hold}. Bulk is base64 of deflate; colours are DAC values, 0-63. `tools/fspack.py` turns it into the
disk's form (section 7); `art/page/` plays it in a browser. The painters' brief is `art/ARTISTS.md`; `art/props/` are the scenes of Fireside that some cards are furnished from.

## 6. Sound

`apps/flipper/ffsnd.inc` and `tools/ffmusic.py`'s formats, included, not copied: an AdLib or the PC speaker, one score. The songs are
`apps/postcard/music/*.bmu`, the instruments and effects `bank.bmb`. All tunes are in the public domain, the arrangements are ours. They play one after another over whatever
the picture does; **N** the next, **P** the one before.

Effects (names for `sfx`): `bells` (sleigh bells, a shake), `hoof` (a stamp on shingles), `thump` (a landing), `poof` (soot, snow
falling off a roof), `whoosh`, `creak` (the chair), `meow`, `chime` (a star, magic), `ding` (a clock, a glass), `knock`, `hoho`, `pop` (the fire), `tick`, `snore`.

## 7. The scene file

`tools/fspack.py scene DOC.json --sfx fsmusgen.inc -o NAME.CRD` packs a document; `count DOC.json` says in seconds what the clips take of
the engine's room; `scene ... --budget` prints what every piece takes on the disk. Whatever does not fit or does not
exist is refused by name. The file is unpacked and made again on the host before it is written (`Card`), and every step must
show its pose. `apps/postcard/fidefs.inc` has the same records as the packer; a change is made in both.

A card's `view` is 240: the packer then reckons with a refresh of 19,982 PIT counts (527 lines: the mode's vertical total is 525, and a VGA adds two), 64 colours a blank, a claim of 112 KB at the most with 84 for the cels and
the poses they are made of, and 13,568 addresses of video memory for cels.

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

`fi_frame`: the blank is waited for; up to 64 staged colours are written; the clock; what is left of a step the blank came into; the camera; the next
blank's colours; the script; the clips' sequences; which steps are due. Then pieces (`fi_unit`) until the next blank is near: the start address, once the picture
runs; the sound; a step whose time has come. A refresh that is missed is counted (`fi_miss`) and made up for: everything goes by the clock.

IRQ0 runs at 36.4 a second (`FSXF_RATE`, divisor 32,768). The kernel's own clock and the disk's motor go on by it. While a disk is read its hook writes the
colours and makes steps (`fi_hook`); it calls nothing in the kernel, so the sound cannot go on there, and 8.3 follows.

### 8.2 The colours

What plays by itself is a list of times; what has stepped goes into a queue, and a blank takes as many as it can from the queue's head (64; 40 while two moods
are mixed). A longer stretch takes the blanks that follow, one behind another.

### 8.3 The songs, and the disk

`SONGS.FSM` (`fspack.py songs`): the sound bank and every song, one stream; all are in memory from the start. A song is over at its last order row. The cards are the `*.CRD` that lie in the folder the program was
started from, nine at the most, in the folder's order. When their files are read is 8.6.

### 8.4 A step

It begins behind the beam and is over before the beam is there again, or before the beam comes. One that takes longer than that is written from behind the beam over
two or more refreshes, top to bottom; the sound and the colours go on between its cels.

### 8.5 The loader beside the show

Unpacking and making go on in whatever a refresh has left, in legs of about 7,500 clocks; before each the clock is looked at (`fi_poll`, `mk_pay`), and when a leg would not fit
before the blank, the refresh's work comes first. A `play` waits until its clip is made.

### 8.6 Two decks (`pcshow.inc`)

Video memory is the page at 0, the page at 19,200, and behind them a half each, 13,568 addresses, for a card's cels. A deck is a page, its half, and a claim (the head and the rest of the cels).
One is shown; the loader makes the next card on the other, plate, poses, cels and all, in what the shown one leaves of each refresh: its words are `ld_*`. `pc_deal` turns the page: the loader's deck is the show's, everything in it at its start.

**The order.** (1) While a song plays: the next card is unpacked and made. (2) The song is over: in that silence, for a read stops the music, the file of the card AFTER the next is read, unless it is in memory still, by the card that is up, which moves on (`fi_hook`); then the
light goes, a sixteenth at a time, as fast as 64 colours a blank can follow. (3) It is dark: the page is turned, the light comes up, the next song begins. Files stay in memory while there is room; the one given up is the one that is wanted latest (`pc_shed`).

At the start the first card is shown as soon as its picture is unpacked; its file and the second's are read then, by the living picture, and the songs; then the music. Without music a card has 90 s.

### 8.7 A blank that is met late

64 colours take some 4,100 clocks of a blank's 7,100, with interrupts off, for a tick's handler has no room between. A blank that is met over 380 PIT counts late gets none (`PC_LATE`): they wait for the next one, a sixtieth of a second, where they would have met the picture's first
lines. **Never two running**: a card whose refresh is a little longer than ours is late at every one, by eight times the difference (`fi_tick` follows by an eighth), and it got no colour at all - found on kern_mega under Bochs, whose refresh is 1% longer. How late it always is, is learnt then (`pc_lag`, 100
counts at a time) and forgotten a count a refresh. The loader stops 4,000 counts before a blank (`FI_PIECE`).

## 9. Measured

On MartyPC, an IBM XT with a VGA (`os8088_xt_vga`, and `_sb` with an AdLib), under kern_big. Not run on a real machine.

| card | clusters | moving pixels | colours a refresh | memory |
|---|---|---|---|---|
| HEARTH | 44 | 35% | 32 | 102 KB |
| TOWN | 45 | 46% | 26 | 102 KB |
| TOYSHOP | 49 | 34% | 31 | 87 KB |
| HARBOUR | 37 | 62% | 34 | 86 KB |
| OAK | 45 | 34% | 31 | 85 KB |
| TRAIN | 35 | 39% | 39 | 31 KB |
| FLIGHT | 46 | 34% | 33 | 98 KB |

The disk: 333 of 354 clusters with the program, the songs and `ASSOC.DAT`. The first picture 11 s after the double click, the music after 17. The next card lies ready 14 to 37 s after a card is shown; the shortest song has 72 s. A card's own load is 22 to 34% of the time
in the mean, one refresh of the toyshop's 98%; none is missed once the next card is ready. While one is being made about 2 refreshes in 100 get their colours a refresh late. The page is turned 0.8 to 0.9 s after a song without a read, 4 to 6 with one (2.4 to 3.9 s of it reading, by the lit card).
The heap has 8 to 47 KB free during the show, of 470 to 479.

On kern_mega (Bochs, a 386): every card, every key, every claim given back.

One frame in some 2,400 of the FLIGHT's gallop (its largest step 1,232 pixels) had the old pose's last lines, with an AdLib: a tick's handler came into the step.

**Clocks of a cel** (the packer's and the loader's constants): in video memory 610, 58 a run, 18 a cell; in RAM 250, and for each plane 198, 72 a run, 18 a cell.

## 10. The checks

| script | rows | |
|---|---|---|
| `tests/postcard/pcplay.py` | `postcard-spk`, `postcard-fm` | the cards one after another on MartyPC's XT with a VGA: every finished frame against its document, pixel for pixel, while the next one is made and after; refreshes missed; the load; how long a page takes to turn; no read under a song; the claims after Esc. `--break pose` or `colour` must turn it red |
| `tests/postcard/pckeys.py` | `postcard-keys`, `mega-postcard-keys` | every key, and Esc while the disk is read, while a card is made, while it gets dark |

They stand on `tests/postcard/pclib.py`, what the glass must show in a state of the engine, and `pcjudge.py`. MartyPC shows 400 of a 480-line mode's lines when its clock was not touched by the mode set: `os88marty.vga_relatch` puts that right, and a real card has no such thing.

## 11. The keys

**1** to **7** a card, at once (one that is not made yet from the dark), and the next song with it; **N** the next card with the next song, or the next song alone while the next card is still being made; **P** the song before; **M** the music off and on; **Space** all stands; **Esc**.

Where it ships: `card360.img` and `card720.img` (`make postcarddisk`), in the release's `PROGRAMS/POSTCARD/`, and `POSTCARD/` on the live media.
