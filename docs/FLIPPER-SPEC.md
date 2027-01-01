# FLIPPER-SPEC - Floppy Flipper's contract

**What the game does and what its pieces promise each other.** Outside SPEC.md on
the Regulus and Weave precedent; cited as `FLIPPER-SPEC N`. How it was built is
[HOW-FLIPPER-WAS-BUILT.md](HOW-FLIPPER-WAS-BUILT.md), the plan it was built to
[plans/completed/FLOPPY-FLIPPER-PLAN.md](plans/completed/FLOPPY-FLIPPER-PLAN.md), the port
inventory [plans/completed/FLOPPY-FLIPPER-REUSE.md](plans/completed/FLOPPY-FLIPPER-REUSE.md),
and what is still open [plans/FLOPPY-FLIPPER-NEXT.md](plans/FLOPPY-FLIPPER-NEXT.md).
`apps/flipper/ffabi.inc` holds every number below that two separately built
things share; where this text and that file disagree, the file is the build's
and this text is the defect.

**How to read it.** The sections are in the order they were written, one or more a
milestone (E1 to E14, then named rounds), and a later one overrules an earlier one
where they meet. A measurement is of its own day and build, and so is a "not run" or
"not done" beside it: 9, 79, 97.7 and NEXT say what stands. For the game as it stands
begin with 84 and 85 (one engine, each table's code in its file), then 8 (the frame),
55, 86 and 107 (the displays), 57 (the window), 64 (attract), 66 (help), 67 (the
half-step scroll), 89 to 93 (the speed round), 95 (scores and options), 99 to 101
(the flip, the keys and the ball's rate), 110 to 116 (ESCAPEMENT), 117 (how the
files are packed), 119 (eight flippers, and flippers of a table's own kind) and 120
(EIGHT WAYS, the fourth table, which plays and is not finished).

## 1. Identity and files

| file | what |
|---|---|
| `FLIPPER.O88` | the package: a spine and five parts (section 5), with nothing of any table in it (section 84). Built by `make flipper` |
| `EVENTHZN.FFT` | Event Horizon's table file (section 6), its code included (section 85), beside the package. Built by `tools/fftable.py` |
| `640K.FFT` | 640K's, by `tools/ffk640.py` (section 71) |
| `ESCAPE.FFT` | ESCAPEMENT's, by `tools/ffesc.py` (section 112) |
| `EIGHTWAY.FFT` | EIGHT WAYS', by `tools/ffsurf.py` (section 120); not finished, and in no release |
| `FLIPPER.CFG` | the settings and every table's three best scores, in `SYSTEM\APPDATA` on the game's own disk (sections 57.4, 95.4) |

**The disks** (every name fits 8.3, so the build's name is the release's):

| built by | image | holds |
|---|---|---|
| `make flipperdisk` | `event360.img`, `640k-360.img`, `escap360.img` | the game and one table, 360KB: Event Horizon, 640K, ESCAPEMENT |
| | `flip-720.img` | the game and all three, 720KB |
| `make flippertall` | `flip-144.img`, `flip-120.img` | the game and all four, EIGHT WAYS with them, 1.44MB and 1.2MB; on demand, in no release |
| `make flippersurf` | `eight360.img`, `eightvga360.img`, `eightcga360.img`, `eight-720.img` | the game and EIGHT WAYS: 360KB for every card (126.17), 360KB for a VGA, 360KB for a CGA, a Hercules or an EGA, 720KB for all (125); in no release until it is finished |

`flipperdisk`'s four are in the release's zip, in `PROGRAMS/FLIPPER/`, and required
there (`.claude/skills/release-os8088/mkzip.py`); Setup's catalog offers them; and the
live USB and CD and the Setup USB and CD have the game and the three tables in
`FLIPPER/`. A plain `make` builds none of it: the table files want Pillow and numpy.
(`escape-t720.img`, ESCAPEMENT on a 720KB disk, is a test's.)

Source is `apps/flipper/`; labels are `ff_` (spine), `ffe_` and `ffp_` (engine),
`ffv_` (video modules), `ffl_` (what a launch alone needs, in the spine since 93.3)
and `ffw_` (the window); a table's own are `ffx_`, `ffk_`, `ffz_`, `ffo_`. The checks are
`tests/flipper/`, soak rows `flipper-*` (68.3, 97).

## 2. Machines and modes

| card | mode | field | refresh | scroll row |
|---|---|---|---|---|
| VGA | `FSXM_MODEX`, then mode 13h's 400-line timing written back: unchained 320x200 in 256 colours (the Video Player's way, SPEC.md 98.1.3.1.1) | 320x200 | 70 Hz | 1 line |
| CGA | `FSXM_CGA320`, mode control 2Eh and colour select 30h: black, light cyan, light red, white; R6 = 96 and R7 = 110 (section 49) | 320x192 of the mode's 200 | 60 Hz | 2 lines |
| Hercules | `FSXM_HERC`, R6 = 78 and R7 = 83: 312 lines of a 640-pixel field, 40 pixels blank each side | 640x312 | 50 Hz | 4 lines |

- **Choice:** `fsxw_pick` (SPEC.md 53.1.2.1) over those three modes. A
  display offering `FSXM_MODEX` runs the VGA module; else `FSXM_CGA320` the
  CGA module; else the Hercules one.
- The CGA's colours above are Event Horizon's. A table names its own two registers
  (82, 112).
- **EGA** runs the CGA module, with the EGA's own registers where the two cards
  differ (section 97.6): it has no arm of its own. No fine scroll. Checked on
  86Box alone.
- **Refused, with a sentence:** `kern_small` (`OSAPI_KEY_MAP` refuses there,
  SPEC.md 9.7.3) and MCGA (`VID_MCGA`: no start address, SPEC.md 39.35.4).
- **kern_mega:** the same build runs there: all three tables have played
  on a VGA; section 9 has what has run and what has not.

## 3. Coordinates

- **World:** x in pixels 0-319, y in lines 0-599 (the numbers here are a 600-line
  table's; ESCAPEMENT has 640: section 110). VGA and CGA show world
  pixels and lines one to one.
- **A pixel is 1.2 times as tall as it is wide.** Motion is kept in **square
  units**: x as the world's, y = world line x 1.2 (0-719). A position is 16.8
  (a word and a fraction byte), a velocity signed 8.8 - `ffsim.py`'s formats.
- **Card lines:** a square y becomes a card line by the card's 16.16 factor
  `FFP_YK`: 600/720 on VGA and CGA, 936/720 on Hercules. Camera lines,
  framings and the ball's line are card lines.
- **Hercules x:** one world pixel is two card pixels, so four world pixels
  are one byte on every card.
- **The camera's line** is the card line at the top of the view, 0 to
  `FFP_MAXLINE`.

## 4. The palette (VGA)

| indices | use |
|---|---|
| 0-63 | table art |
| 64-79 | the ball: 4 materials x 4 shades |
| 80-95 | display shades |
| 96-183 | lamps, two each |
| 184-239 | colour cycles (Event Horizon: six, 56 colours) |
| 240-255 | Event Horizon's spare; its help pages take 240 to 243 while they are up |

*(This is Event Horizon's map. 640K's looks are section 82's, ESCAPEMENT's split
palette 111's.)*

A cycle is (base, length, turn, period in frames, the frame of its period it
steps on). `tools/fftable.py` spreads the steps over frames and refuses a
table whose worst frame owes more than 49 colours, which is what one blanking
window takes (probe P3). *(Section 54: a "frame" here is TIME - two
refreshes - not an image presented, and a step is never more than an image
late.)*

## 5. Segments and parts

### 5.1 The parts

*(As it is since sections 84 and 93: every part is lazy, so there is no carve, and
there is no load part.)*

| row | part | kind | holds | lifetime |
|---|---|---|---|---|
| - | spine (`flipper.asm`) | primary segment | identity, the window and its callbacks, the bracket, the loop driver, every `OSAPI_*` call, every claim | always |
| 0 | engine (`ffeng.asm`) | `OP_SEG`, lazy | the frame, the clock and retrace wait, the camera, the physics, the displays' director, attract; and the room a table's code and head are put in (85.3) | made ready while the window stands, or fetched by the first launch (93.4); kept from game to game while the window is up |
| 1 | VGA video (`ffvga.asm`) | the same | one card's rows, start address, ball box, palette, help's drawing | made ready or fetched for a launch on that card, dropped after the game |
| 2 | CGA video (`ffcga.asm`) | the same | | |
| 3 | Hercules video (`ffherc.asm`) | the same | | |
| 4 | shell (`ffshell.asm`) | the same | the desktop window: its face, its controls, a table's picture (section 57) | fetched for the window; stays through a game unless the launch wants its memory or its claim (93.5) |

What a launch alone needs - the directory's walk, the VGA's
upload, the table's linker, the unpacker - is `ffload.inc` and `ffunz.inc` in the spine.
The rules are the table's own code (85), the sound is the spine's (14, 28).

Data segments are claims the spine makes at a launch and frees when the
bracket ends: the table image (CGA one, Hercules two), the ball frames
(since 122 one, and a Hercules's last claim for shifts made ready), the two collision maps, and on VGA a staging buffer, given back
when the table is in video memory (93.2). Section 77 has them by table.

### 5.2 Crossing between parts

A verb is entered by FAR call with **BX = the callee's data segment**; it
saves the caller's DS, loads its own and returns with `retf`
(`FF_VERB_IN`/`FF_VERB_OUT`). Arguments are AX, CX, DX, SI, DI. No module writes
through CS or adds to a segment, and none but the shell calls the kernel. Crossings
were counted: 6 an image at first (section 8.2); what has been added since (the late
pass, the half-steps, rows ahead) is called in the time an image has left.

### 5.3 The module header

| offset | |
|---|---|
| 0 | `'FFM'`, then the kind: `E`, `V` or `S` (the shell) |
| 4 | byte `FF_ABI` |
| 5 | byte: verbs |
| 6 | word: the module's image and bss, bytes |
| 8 | word offsets of the verbs |
| 44 | a video module's room for the help pages: word offset, word bytes (`FFM_HROOM`, section 66) |
| 48 | a video module's card block (5.6) |

The spine checks magic, kind, ABI and verb count when it binds a part and
refuses the launch with a sentence otherwise.

### 5.4 The engine's verbs

`FFE_INIT` (state from the link block and the table's head; answers the
first top line) and `FFE_FRAME` (one displayed frame; answers go on, leave,
or back to the window). The spine's loop is: `OSAPI_KEY_MAP` into the
engine's 16 bytes, the BIOS's typed keys drained, `FFE_FRAME`. (`ffabi.inc` has all
that a frame answers: the pause, the sound's keys, a new game, the effect, the song.)

### 5.5 A video module's verbs - one table for every card

| verb | does |
|---|---|
| `FFV_INIT` | the card's registers after the mode set; its state |
| `FFV_SHOW` | the first picture, whole |
| `FFV_ROWS` | entering rows for the next image's top line, into the ring's slack, before the wait. Nothing on VGA |
| `FFV_FLIP` | the start address, R5 for the fine scroll, and rows beyond the slack. Right after the rise on the 6845 cards; **before the wait** on a card whose block says `FFKF_PRE` (VGA, section 7) |
| `FFV_BALLC` | compose the ball's box off the glass |
| `FFV_BALLW` | write the composed box once |
| `FFV_PAL` | palette steps that are due: the tick is told the refreshes that have gone (section 54). Called only when the card block says so |
| `FFV_DONE` | registers home before the mode goes |
| `FFV_POSE` | a flipper is to be shown in another pose (section 13). Asked before the image it changes in is composed |
| `FFV_DSHOW`, `FFV_DTEXT`, `FFV_DCLIP` | the display (section 15) |
| `FFV_COMMIT`, `FFV_WCAL` | the wheel's: a pose on the glass now, and that path timed (section 19) |
| `FFV_PEEK` | the VGA's bands shown as they arrive (section 20) |
| `FFV_DLATE` | both displays in the time a frame has left before its sync (section 55) |
| `FFV_HALF` | the ring cards' half-steps, and their rows ahead (sections 67, 90) |
| `FFV_HELP` | the help pages, from the spine's own loop (section 66) |

The engine never tests which card it is on: what differs is behind these
verbs or is data in the card block.

### 5.6 The card block

The status port, the mask and XOR that make "in the vertical retrace" a set
bit, how many reads running that bit must hold (1 where it is the sync; 6 on
VGA, whose bit is "not displaying" and is also set in every line's blank),
one refresh in PIT counts, and flags: has palette steps (`FFKF_PAL`);
interrupts off from the rise through the palette on every image
(`FFKF_CLI`); `FFV_FLIP` before the wait (`FFKF_PRE`).

**The VGA's 6 is the least, not the number.** A line's blank is 6.4 us, and on a
486 six reads are less: any line was taken for the retrace. `FFV_INIT` times the
loop on the PIT (`ffv_vrcal`, once a launch, in the room the cover's map takes
afterwards) and writes the reads that take 12 us into the block, 6 at the least and
255 at the most, before the engine copies it; help reads the block itself. A
4.77 MHz machine keeps 6. A hold of 1 is the sync's own bit and stays 1.
On 86Box's 486DX2-66 with a VLB GD5428 (`vm/486-vlb`), Event Horizon:

| | hold | frames a second, every refresh / half | the model's speed |
|---|---|---|---|
| 6 reads and 8,192 | 6 | 5,140 / 43 | 147 times / 1.23 times |
| by time | 28 | 35.0 / 35.0 | 1.00 / 1.00 |

### 5.7 The link block

The words the spine fills at each launch, after its last claim, and hands to
`FFE_INIT` and `FFV_INIT`: the modules' segments and code selector, where
the table's head and its chunks are, the framebuffer, the image and ball
segments, the settings, where this card's `FLIP` chunk is, the spine's key
sampler as a far pointer with the spine's data segment (`FFL_KCB`, `FFL_SCS`,
`FFL_SDS`: section 27; offset 0 in real mode, section 100), the video verbs'
offsets, whether the CGA's module runs on an EGA, and the spine's sound's output
as a second far pointer (`FFL_SND`: 118.12) (`FFL_*`).

**The table's head lives in the engine's own segment** (at the far end of the
room its header names, `FFE_TABP`: section 85.3): the spine reads it there, so the engine reads the camera
record, the pole map and the path through DS, and a launch holds one claim
fewer. An owner may hold 8 (SPEC.md 50) and a Hercules launch comes to that, which
is why several chunks ride one claim (31, 56, 90) and why the shell gives its own up
there (93.5).

### 5.8 Sizes

`tools/ffsize.py` runs in `make flipper`: it prints every part's image and
bss from the module's own header, **warns at 40KB and fails at 64KB**, and
fails when a module's header does not carry `FF_ABI`. No size is budgeted by
hand.

### 5.9 Duplication

The same tool hashes every run of 8 code lines across `apps/flipper/` and
fails when two different files hold the same run beyond the allowance in
`apps/flipper/ffdup.txt`. The CGA and Hercules modules share `ff6845.inc` as
source, so they hold none; what is allowed is between the three tables' steps.

## 6. The table file

### 6.1 Shape

*(Section 93.2: a card's chunks are packed in GROUPS, one read each. Section 102: nothing lies between them, the head's chunks are packed with the code, and some chunks are stored by columns. Section 126.17: what a card has more of than the others is a chunk that goes behind theirs.)*

A **head** - header, directory and the small chunks - then each card's large
chunks, contiguous, each starting on a 1,024-byte boundary and lying in the
order a launch reads them (the ball, then the art). A launch reads the head
in one read (it is at most `FFE_HEADSZ`, 21,504 bytes since section 62) and then only its own card's chunks,
one `OSAPI_FILE_READ_SEQ` each, so the cursor runs on from one to the next.

### 6.2 The header (36 bytes)

`'FFT1'`, byte `FF_ABI`, byte cards, word chunks, word head length (as it is in
memory: section 102.1), word width and height in world units, 16 bytes of name, word
`FFT_SUM` (it makes the header's and the directory's words add up to 0), then
`FFT_NEED`: a byte a card, what a launch claims in units of 2KB without the
engine, and a byte, the KB of a launch's first read (section 85.3).

### 6.3 A directory entry (18 bytes)

Byte id, byte card (255: every card), byte flags, byte sequence (80h over it: it goes behind that chunk, 126.17), dword file offset,
word bytes stored, word bytes unpacked, two words of the chunk's own, word `FFD_SUM`,
the stored bytes as words added up (85.5). The flags (`FFDF_*`): 1, packed by
`tools/ffpack.py` (117); 2, inline, inside the head; 4, a launch's read begins here
(102.2); bits 3 to 7, a turned chunk and the bytes of its list (102.3). A stored
chunk unpacks to under 64KB and is unpacked from where it was read, or over itself.

### 6.4 Chunks

| id | chunk | per card | E1 |
|---|---|---|---|
| 1 | `DESC`: the table's lines, the view, the scroll row, framings and every camera constant, in card lines | yes | read |
| 2 | `PAL`: 768 DAC bytes, then the cycles | VGA | read |
| 3 | `ART`: the picture, in bands of under 64KB | yes | read |
| 4 | `BALL`: the ball's frames | yes | read |
| 5 | `POLE`: 2 x 32 x 32 frame numbers | no | read |
| 6 | `PATH`: the scripted path, a development chunk | no | read |
| 16 | `COLL`: #0 the collision map's level 0 (48,000 bytes, a byte a 2x2 cell); #1 level 1 and then the regions grid (12,000 bytes, a byte a 4x4 cell) | no | read |
| 17 | `PROPS`: what the physics reads of the table's props (`FFO_*`), then the patches' bytes (the plunger gate, the seven drop targets) | no | read |
| 22 | `KONST`: the physics constants for the card's step rate (`FFQ_*`) | yes | read |
| 23 | `TRIG`: SIN (1,024 words), ATAN (1,024 bytes), the 64 normals | no | read |
| 24 | `FLIP`: where a card's flipper poses are and how big (`FFJ_*`, section 13). The poses themselves ride with the art: one more `ART` band on VGA, the tail of the last band on the others | yes | read |
| 28 | `HELP`: the help pages (section 66) | no | read when H is pressed |
| 29 | `CODE`: the table's own code and its fixups (section 85), the first behind the head | no | linked at a launch |
| 19 | `SCENES`: #0 the display's words, #1 the clips and a table's own pages (sections 15, 29, 86) | no | read |
| 20 | `MUSIC`: where the bank and the songs are, and what the music does at an event (section 14) | no | read |
| 25 | `SFX`: an event's effect and priority (section 14) | no | read |
| 27 | `ATTRACT`: the show between games (section 64) | no | read |
| 18, 21 | reserved for a rules script and a lamp list; neither was made (85, 16) | | |
| 26 | `SHOT`: the table's picture for the desktop window (section 57.2) | one a desktop | read by the window, by no launch |

### 6.5 Art

- **VGA:** four bands of a quarter of the table each (150 lines, 48,000 bytes, of a
  600-line one), IN PIXEL ORDER - a
  byte a pixel, as the picture has them - and the upload deals them out to
  the four planes (section 56: the same bytes as four planes one after
  another, which is what this was, pack 45% bigger). A fifth band is not
  picture: it is the flippers' poses, uploaded by the same loop to VRAM line
  688, under the compose buffer and the save areas (section 13); a sixth is
  the side art.
- **CGA:** one band, 48,000 bytes, 2 bits a pixel.
- **Hercules:** two bands, of 488 and 448 lines, 1 bit a pixel, 80 bytes a
  line; each is its own claim, so no line is found by segment arithmetic.
  They part on a whole scroll row that no sprite's box and no display lies
  across (`tools/fftable.py` chooses it), and the second's claim has the
  clips behind it (section 56).

LZ4 was kept over storing raw: section 10 has the load times. (Since section 117 it is
the game's own packer.)

### 6.6 The ball on VGA

*(Section 89: a roll frame has no list, it is straight code; a blur frame is rectangles.)*

128 pole frames of 16x13 and 24 blur frames of 20x16, as **run lists**: for
each of a frame's four pixel columns mod 4, runs of (row x 80 + address,
length) ended by FFFFh, and the pixel bytes in the same order. Every roll
frame has the same outline, so they share one list.

### 6.7 The ball on CGA and Hercules

In the file: one mask for all roll frames, then each roll frame, then each
blur frame's mask and pixels - 4 bytes a row (5 for blur), frames already
ANDed with their mask. *(Since 122: the module makes what it lays of them, the CGA's these four
copies, the Hercules's one and strips.)* At load `ffl_v_shift` wrote **four copies of each,
shifted 0 to 3 world pixels, 6 bytes a row**, because a frame is not locked
to the ball's x here as Bonanza's was: 58,702 bytes in one claim on CGA,
65,038 and 29,952 in two on Hercules. The chunk's 22-byte head rides at the
front of the roll segment.

The other way - frames stored once and shifted through a table as they are
drawn - was priced on paper at about 85 clk a byte, 6k clk a CGA ball and
9k a Hercules one against the stored copies' measured blit inside a 9k and
16k compose, and was **not built**: the stored copies are Bonanza's blit
unchanged. It stayed the fallback if the memory was wanted back, and on the Hercules it was: 122.

### 6.8 The pole and the frame

*(Section 92.2: the turn is three shears now.)*

The ball's orientation is a unit vector in 1.14. Rolling (dx, dy) turns it by
distance / 8 about the axis across the travel. The frame is the pole map's
byte at (z < 0, (y + 1) x 16, (x + 1) x 16). Above 16 pixels an image the
frame is a blur frame, by direction and a variant that never repeats; back
below 13.

**The drawn ball does not follow a move of less than a unit** (118.17): a
ball within a unit, both ways, of the place it is drawn from is drawn there
still, with the frame it had. What it travelled turns the pole when it next
moves.

### 6.9 The physics's numbers have ONE source

**Nothing the physics or the table needs is typed into assembly.** The
collision maps, the regions grid, the normals and trig tables, every constant
of `ffsim.build_constants(rate)` for the card's step rate (140 a second on
VGA, 120 on CGA, 100 on Hercules), the flippers' geometry, the props'
places and the region ids come out of `docs/plans/floppy-flipper/sim/` - the
files the browser build plays - through `tools/fftable.py` into the table
file at every build. Retuning the model and running `make flipperdisk` is
the whole of a change.

- `apps/flipper/ffabi.inc` holds only the PLACES: one `FFQ name` a constant,
  one `FFO name, bytes` a prop. The tool reads those lines and fills each
  from the model by name.
- **The build fails** when the model has a constant the engine does not
  read, when the engine names one the model lacks, when a value does not fit
  its word, or when an event number, an input bit, a state, a material or
  the grid's size differs from `ffabi.inc`. A model that gains a RULE the
  port lacks and no constant is caught by section 12's trace instead.
- 640K and ESCAPEMENT are the same, from `k640/ksim.py` and `esc/esim.py` through their
  own tools; the places one table alone has are in its half of the list
  (`ffeha.inc`, `ffk640a.inc`, `ffesca.inc`).

## 7. Scrolling

*(The CGA shows 96 rows, its slack holds 6 and its view moves 16 lines an image up, 24 down: section 49 replaces the three CGA paragraphs below.)*

- **VGA:** the table is whole in VRAM from address 0, 80 a line. Lines 600 up
  are the engine's: the compose buffer (56 lines) and two save areas (16
  lines each) that hold the table's pixels under the ball, since the table
  has one copy.
- **VGA's start address is written before the wait**, while the card is
  displaying and not in a retrace: a real PVGA1A takes it as vertical
  blanking begins and MartyPC at the sync, and written then both show it in
  the frame the ball's copy lands in. Written after the edge, one image in
  240 showed the new ball over the old view on MartyPC.
- **CGA and Hercules:** VRAM is a ring of 8,192 bytes a bank. World row R is
  at (row bytes x R) mod 8192 in every bank whatever the scroll; the start
  address is (row words x top row) mod 4096. Row bytes are 80 on CGA and 90
  on Hercules (5 blank, 80 of picture, 5 blank).
- *(Section 90: the ring keeps what it holds, and rows are written ahead of the view.)*
- **Order:** entering rows into the slack, the wait, the start address, then
  the ball's box.
- **The CGA's slack holds 2 rows.** A third and fourth are written after the
  sync begins and BEFORE the ball's box - they come from the picture, so the
  other order loses the ball's lines in them - unless the box is at the
  view's top and must lead the beam, when they are the view's bottom rows
  and follow it. While the ball is within `FFP_TOPG` lines of the new view's
  top an upward step is held to the slack (`FFP_SLACK`).
- **So the CGA's camera tops out at 8 lines an image:** 240 lines a second
  with the ball at half refresh, 480 with it at every refresh. A hard flip
  climbs at about 19 lines a frame, so at half refresh the ball outruns the
  view on CGA; it is clipped, not wrong, until the view catches up.
- **Fine scroll** (a setting, on by default: 65): R5 moves the picture by the
  lines of a row not yet scrolled. It shows in half-steps at half refresh (67) and
  in the camera's own steps, by lines, at every refresh (101.4).
- **The ball is clipped to the rows in the ring.** Nothing is written to a
  row that is not in the view.

## 8. The frame

### 8.1 Pacing

A displayed frame is **two refreshes**, held: 35, 30 and 25 a second. The
loop is paced by the sync's rise alone. A frame that runs long takes a third
refresh and is counted as a miss. The model's steps are time's all the same: what a
late frame did not take is made up for in the next ones (section 99.2).

### 8.2 Order

An **image** is: the model's steps (or the path's), the camera, `FFV_POSE`
for a flipper whose pose changed, `FFV_ROWS`, `FFV_BALLC`, the wait for a
rise, `FFV_FLIP`, the palette and `FFV_BALLW` (the flippers' lines, then the
ball; the ball first when its box is near the view's top), then its
accounts. *(Since: the displays in what is left before the wait, 55; rows ahead of the
view, 90; the ring cards' half-steps, 67.)*

- **Ball at half refresh:** one image a frame, presented at the SECOND rise
  after the last present. Its work may run past the first rise - it has
  nearly two refreshes - and when it does not, the first rise is waited for
  and its blanking window is the palette's. Whether the first rise has
  passed is read off the clock, with a guard band either side of a refresh.
- **Ball at every refresh:** two images a frame, each presented at the next
  rise, and the camera steps with the ball at its second set of speeds. A frame
  that cannot hold two images - a flipper's strike, by the clock - is ONE, with all
  its steps, presented two rises on as half refresh's is (118.12).

The camera and the ball always step together. A camera stepping every
refresh under a ball drawn every other one would shake the ball on the glass.
A half-step of the view is a half-step of the ball too (section 67).

### 8.3 Settings

| key | setting |
|---|---|
| Left Shift, Z | the left flipper |
| Right Shift, slash, M | the right flippers, lower and upper |
| Space, Down | the plunger: hold to charge, let go (640K, which has none: Turbo) |
| Left, Right, Up | nudge |
| 1, 2 | the ball at half refresh, or at every refresh |
| S | fine scroll on or off (CGA and Hercules) |
| P | the pause (section 21) |
| N, U | the sound's device; the music on or off (section 14) |
| L | the displays' lines: every one, every other, and on the Hercules one in three |
| H | the help pages (section 66) |
| R, Enter | a new game, when one is over; between games any key that has no work of its own (98.1) |
| Esc, F | leave |

The scripted path of the early milestones (`FFS_PATH`) has no key of the game's: a
bench writes the bit. "The arrows flip" exchanges the arrows with Z, slash and M (95.5).
What 1 and 2 choose begins as the options and the machine say (101.3).

The map skips E0 prefixes (SPEC.md 9.7.3), so an enhanced keyboard's grey
arrows read as the keypad's and its fake shifts are not seen at all.

Keys are read through `OSAPI_KEY_MAP`, in a frame that a key's interrupt came before and
the one after (118.6: no other frame asks, in real mode); a setting changes on a
key's press. (A Shift's press is seen however short it is: section 100.)

### 8.4 The camera

*(Replaced by section 49: the camera is the owner's DEAD ZONE. Nothing below is in the engine.)*

Constants are the table's (`FFC_DESC`), in card lines.

1. **The goal is a framing** and is kept until the ball is within `KEEP` of
   its edge. A new goal shows the ball now; the ball's place 8 frames ahead
   only picks between those.
2. **A move** runs at the speed for its distance (`FAR`, `SPEED`), raised to
   the fixed speed at or above the ball's own while the ball goes the same
   way.
3. **Following** starts when the ball is within `EDGE` of the view's edge and
   heading for it, runs at the fixed speed at or above the ball's (the chase
   speed once the ball is within `SHOW` of the edge), and ends when the ball
   is `EDGE2` inside or turns back.
4. **No move against the last move** within `TURN` frames, and none toward a
   framing while the ball goes the other way.
5. **It never cuts to the ball.** The browser model snapped the view to a
   ball that had left it and then walked back to a framing, which is the
   judder the owner saw; here a ball outside the view is followed at the
   chase speed until it is back.

### 8.5 Interrupts and the clock

The bracket is plain: IRQ0 stays at 18.2 Hz. (In real mode the game has int 09h
while it runs, behind the kernel's handler: section 100.) PIT channel 0 counts down 65,536
a tick (the kernel's mode 2), and `ffe_clk` - Bonanza's `bz_clk_sample` -
counts a reload whenever a sample reads higher than the last, so two samples
must be under a tick (262k clk) apart; it is sampled at every rise.
`ffe_vr` itself spins with no sample in it for `FFE_VRLIM` reads; when they are
up (a slow machine's never are) it samples the clock and goes on, and gives up only
when a refresh has gone since the first such sample. Interrupts are off only from the rise through the first write when
the ball is near the view's top, and on VGA through the palette.

## 9. kern_mega

Kept: no write through CS, no compiled or self-modifying code, no segment
arithmetic (the Hercules image is two claims), far calls through the parts
standard's code selector, segments asked for after the last claim of a
launch. A table's code is put behind the engine, and a constant written into an
instruction (110.1), through the DATA selector.

**What has run there**, under Bochs, on a VGA, last on 2026-12-24 on the build of the first
release (`mega-flipper-*` in `tests/megaport.txt`, five rows, all green): Event Horizon and 640K
launched, linked and played by keys, the parts fetched, and unpacked from what "Reload tables"
keeps by the game's own unpacker (117), damaged files refused, the scores' file written; and
ESCAPEMENT for a whole game, through attract, its score kept and read back. The first runs, a day
before, closed the package for a fault twice, and both are mended: 640K's `FFC_FLIP` chunk is its
last, and the video module copied 3,072 bytes of it past the engine's end (now to the engine's end at
most); and an `OSAPI_SEG` `SEG_SUB` was asked with CX not 0.

**What has not:**

1. The CGA's and the Hercules's modules: Bochs has neither card. With them, a
   65,038-byte claim's last paragraph as a selector's limit (the Hercules's roll frames).
2. A 286 (Bochs's CPU is a 386).
3. A compaction while the window's own claims stand, and the game above 1MB (`tests/megahigh.txt`).
4. The step traces and staged states, attract's and the displays' checks, the help pages, any
   sound card.

In protected mode the Shifts are sampled (27) and not taken off int 09h (100), and the
disk's motor is left alone (117.8).

## 10. Measured

*(The first milestone's. The frame has been measured again and again since: 92.1 and 99 are
the last.)*

`python3 tests/flipper/ffe1.py` boots each card on MartyPC, starts the game
and counts CPU clocks between the engine's labels by logged breakpoints, so
the guest carries no instrument. Taken 2026-12-22 on `os8088_xt_vga`,
`os8088_5150_cga_gla` and `os8088_5150_herc_gla`, over one loop of the
scripted path (378 frames) at each ball rate. **VGA figures are floors**:
MartyPC's plain VGA charges no wait states (its `_pvga1a` and `_oti037c` twins do, since
2026-12-27: 123). CGA and Hercules are timed faithfully.

Clocks a frame, mean / 95th percentile / worst:

| part | VGA, half | VGA, every | CGA, half | CGA, every | Hercules, half | Hercules, every |
|---|---|---|---|---|---|---|
| keys | 1.8k / 1.8k / 4.5k | the same | 1.8k / 1.8k / 1.8k | 1.8k / 1.8k / 4.5k | 1.8k / 1.8k / 4.5k | the same |
| path and pole | 5.7k / 7.3k / 8.3k | 11.1k / 13.0k / 15.1k | 5.8k / 7.3k / 8.4k | 11.1k / 12.7k / 15.2k | 5.7k / 7.2k / 8.3k | 11.1k / 13.0k / 15.2k |
| camera | 1.6k / 2.1k / 4.6k | 3.0k / 4.1k / 6.2k | 1.6k / 2.0k / 4.4k | 2.9k / 4.1k / 5.9k | 1.5k / 2.0k / 3.7k | 2.9k / 4.1k / 5.8k |
| rows before the wait | 0.3k | 0.5k | 3.8k / 8.6k / 11.3k | 5.0k / 17.1k / 19.8k | 9.4k / 72.4k / 76.3k | 11.2k / 68.4k / 87.6k |
| ball compose | 21.4k / 25.9k / 28.0k | 39.5k / 43.7k / 45.6k | 9.2k / 13.8k / 16.1k | 21.4k / 24.5k / 26.2k | 15.8k / 19.4k / 21.5k | 29.2k / 33.3k / 36.4k |
| rows after the sync | none | none | 1.3k / 8.0k / 10.8k | 1.7k / 16.1k / 18.8k | none | none |
| palette | 3.1k / 3.6k / 5.9k | 3.1k / 3.6k / 4.8k | none | none | none | none |
| ball write | 3.3k / 5.9k / 8.1k | 5.2k / 7.2k / 8.3k | 3.5k / 6.5k / 11.3k | 7.8k / 10.3k / 14.2k | 6.5k / 9.7k / 12.4k | 11.2k / 15.5k / 18.8k |
| **idle, mean** | 90.9k | 68.7k | 130.6k | 104.5k | 145.1k | 117.1k |
| **idle, least** | 80.5k | 56.0k | 108.9k | 68.1k | 66.7k | 31.3k |
| frame | 136.2k | 136.2k | 159.3k | 159.3k | 187.7k | 187.7k |
| frames that missed a retrace | 0 of 383 | 0 of 383 | 0 of 374 | 0 of 384 | 0 of 384 | 0 of 385 |

- **Every checked frame was right.** 239 consecutive images at each rate on
  each card, and 239 more with the fine scroll on CGA and on Hercules, each
  finished frame compared pixel for pixel with the table's picture and the
  ball's frame at the place the guest reported: 0 wrong pixels in all 1,912.
- **Load, Enter to the first frame:** VGA 11.8 s (7.9 s in 6 reads, 2.4 s in
  `OSAPI_DECOMP`), CGA 6.3 s (3.2 s in 3 reads, 0.6 s), Hercules 9.1 s (4.5
  s in 4 reads, 0.9 s). The same VGA art read raw took 17.7 s by itself
  (probe P1); the file's LZ4 is why it does not.
- **Ports beside their ancestors:** a CGA entering row is 4.2k clk (the
  probe 4.2k, Bonanza 6.9k) and one that crosses the ring's end about 7k
  (the probe 27k); a Hercules row 8.0k (the probe 8.3k, Bonanza 11.2k); two
  CGA rows after the sync 8.0k (the probe 7.9k); a palette colour 114 clk
  (the probe 114); the CGA box write 3.5k mean (Bonanza 4.1k, for smaller
  boxes); the CGA compose 9.2k mean (Bonanza 11.5k a frame).
- **Dearer than hoped:** the VGA compose (four latch copies and 52 runs,
  21k as a floor, where the plan guessed 10-17k) and the pole's twelve
  multiplies (5.7k an image). Neither has an ancestor; both are the first
  things to tune.
- **The Hercules camera's chase** writes 9 rows before one wait, 72k clk.
  It fits at half refresh; at every refresh the worst image left 31k.

## 11. Reserved for later milestones

Of what this once listed only **an EGA's arm of its own** is not built (an EGA plays the
CGA's picture: 97.6): the moon is section 16, the wheel 19, the lamps and moods 16 and
54, the display 15 and 55, the rules 85, sound 14 and 28, the window and its settings 57.

## 12. The physics

### 12.1 The model is the specification

`docs/plans/floppy-flipper/sim/ffsim.py` is the specification and
`apps/flipper/ffphys.inc` its port: one routine a method of `ffsim.Sim`
under the same name with `ffp_` in front, one variable a field with `ffs_`
in front, so a diff against the model reads. The rules are
`apps/flipper/ffrules.inc` (`ffp_rules`): they are inside the model's step, write state
the physics reads and are in the snapshot. (They were a stand-in for a compiled
script, which was decided against: a table's rules are code in its own file, 85.)

- **Formats** are the model's: positions 32-bit signed 16.8 in square units,
  velocities signed 8.8 words, angles 1,024ths of a turn, normals 1.14, a
  product 16 x 16 to 32 signed, scaled down rounded (`r14`, `r16`, `r8`) or
  toward zero (`shr`).
- **The flipper's stroke and range are three routines** and nothing else:
  `ffp_flippers_move`, `ffp_flipper_cap` and `ffp_flipper_power`.
- **A displayed frame is a whole number of steps** (`FFQ_STEPS`, 4 on every
  card; 5 in 640K's Turbo); with the ball at every refresh an
  image is half of them. Each image's steps take the keys read at the
  frame's start. (It was never caught up from a clock; since 99.2 a step may wait an
  image, and a late image is made up for.)

### 12.2 The proof

`python3 tests/flipper/ffe2.py` plays the model's own autoplayer's games
through the model and through the guest and requires **every one of 17
values after every step** to be the same: the model's 16-integer snapshot
and the step count (since the finale, 94, the snapshot is 18, and since 97 the step's
events are compared too). A mismatch is a bug in the port; there is no tolerance.
The guest is the TEST engine (`make FFTEST=1`, into `build/fftest/`), which
runs batches of steps from input bytes the host writes into it and logs each
step's snapshot; the shipped engine has none of that.

### 12.3 What is measured

`ffe2.py --cost` times a step by logged breakpoints; `ffe2.py --frames`
replays a played game through the real frame loop, an input a frame, and
reports the frame's parts, the retraces missed, the guest's state against
the model's, and the camera's reversals (two or more inside 12 frames is the
judder the browser build had).

### 12.4 Measured, 2026-12-22 (MartyPC; VGA figures are floors)

- **The trace:** 30,000 steps on each card - 140 steps a second on VGA, 120
  on CGA, 100 on Hercules - with every one of the 17 values the same after
  every step: 90,000 steps, 26 to 30 of the model's 38 kinds of event. An
  earlier model version matched over 60,000 steps on VGA. Through the real
  frame loop the guest's state equalled the model's at the end of every
  replayed script on every card at both ball rates.
- **A step costs far more than the plan hoped** (it hoped for well under
  Bonanza's 10k). On the CGA machine, CPU clocks, mean / 95th / worst:
  free flight 13.5k / 17.1k / 23.0k; a wall, kicker or target met 17.7k /
  20.6k / 25.4k; a flipper struck 27.1k / 34.0k; the ball held 3.6k. A
  free-flight step's 13.5k is 2.5k before the ball's step (the three
  flippers' strokes, the timers, the spinners), 3.5k of forces and the move,
  2.8k of the three flippers' tests, 3.8k of the moon, the pinch test, the
  region and its chain of cases, and 0.9k of rules. None of it is a
  multiply-heavy inner loop; it is many small steps with memory operands.
- **A frame with the physics in it** (a replayed game, 768 frames; no
  flipper is drawn yet). The model's steps, clocks a frame mean / worst: VGA
  53.5k / 110k, CGA 52.1k / 113k, Hercules 58.0k / 107k.

| | VGA, half | VGA, every | CGA, half | CGA, every | Hercules, half | Hercules, every |
|---|---|---|---|---|---|---|
| idle, mean | 46.9k | 48.8k | 78.5k | 58.8k | 84.7k | 66.5k |
| idle, least | 5.4k | 2.6k | 13.9k | 5.1k | 1.2k | 6.0k |
| frames that missed a retrace, of 768 | 7 | 212 | 1 | 13 | 6 | 50 |

- **So the ball at every refresh does not hold** with the physics as ported,
  and half refresh misses about one frame in a hundred on VGA and Hercules.
  The step is the first thing to optimise, and it can be done without
  changing a result: skip the three flippers' tests when the ball is above
  all their boxes, keep the cell of the move for the pinch test when nothing
  moved the ball since, share one row product between the cell and the
  region, dispatch the region's cases through a table, and take a resting
  flipper with its key up in one test.
- **The camera** over those frames: 10 to 14 reversals in 768, never two
  inside 12 frames, on every card at both rates.
- **Load** with the collision maps: CGA 8.4 s from Enter to the first frame
  (4.7 s in 5 reads, 1.2 s unpacking).

### 12.5 The step made cheap, 2026-12-22 (E3)

*(Section 91 goes on from here: a strike is 14.9k clocks and a wall 8.3k now.)*

Nothing here changes a result: after every change `ffe2.py` matched the model
value for value on all three step rates (the last run 16,000 steps a card;
36,000 and 60,000 earlier in the pass), and it now also reads the engine's
row table back against the model's multiply. Every cut is one of two kinds:
a COARSE TEST that says "the exact lines below would change nothing" and
skips them, or the same arithmetic in registers instead of through memory.
On this machine an instruction with a memory operand is about 30 clocks, and
that - not multiplies - was the step.

| the step, CGA, CPU clocks (mean / 95th / worst) | E2 | E3 |
|---|---|---|
| free flight | 13.5k / 17.1k / 23.0k | **4.7k** / 7.8k / 14.7k |
| a wall, a kicker or a target met | 17.7k / 20.6k / 25.4k | **9.7k** / 14.1k / 19.4k |
| a flipper struck | 27.1k / 34.0k / 34.0k | **23.2k** / 27.1k / 29.1k |
| the ball held | 3.6k | **1.0k** |
| every step | about 13.5k | **4.75k** |

VGA and Hercules are within 10% of those (free flight 5.1k and 5.2k).

What each cut bought, a free-flight step (measured as the cuts went in):

| cut | where | about |
|---|---|---|
| all three flippers at rest and no flipper key down: the stroke is not run; a flipper at rest with its key up is passed over inside it | `ffp_flippers_move` | 1.6k |
| the flippers' boxes as bands of whole units, one band for all three first; outside it the three tests are not called | `.fl1` | 1.9k |
| the pinch test only when something moved the ball after the move found a free cell (`ffp_clean`); the second limit only when something touched the velocity (`ffp_vdirty`) | `.cl` | 1.0k |
| the region's class in one table byte (`ffp_rcl`): the forces', the floor's and the edge's chains of compares are entered only for a region they know | `.f0`, `.over1`, `.ed0` | 0.7k |
| the row of a place by a two-level table (`ffp_rowt`: the multiply's own answer for y >> 9 and where in the low nine bits it steps) - exact, where a table of y >> 8 alone would move walls | `ffp_cxrow`, `FP_MFAST` | 0.25k a lookup |
| the regions' cell from the move's own cell, and nothing at all when it is the cell, or a cell of the region, the ball was in | `.ckq`, `.rq` | 0.9k |
| the move's usual case in registers, with the ball's place written once (`FP_MFAST`), and plain gravity with no drag shift when the speed is under 1 << DRAG_SH | `.f0`, `.mv1` | 1.9k |
| the five cooldowns behind one flag; the rules' four clocks OWED, not counted (`ffrules.inc`), and the rules not entered on a step with no event, no clock due and no flipper key pressed | `ffp_step`, `ffp_rules` | 1.4k |
| the moon's lines as a band | `.moon` | 0.4k |
| a wall: the cell `FP_MFAST` found solid goes straight to the bounce with no second lookup, the bounce reuses the speed into the surface, the leave is `FP_MFAST`'s | `ffp_mhit` | 1.5k a contact |
| a strike: the face's normal only on a hit (and remembered for a still flipper), the limit's loop in registers | `ffp_flipper_hit`, `ffp_limit` | 2k to 4k a strike |

**What is left.** A free-flight step is now: the stroke 0.4k (mean; 0.1k
when no flipper moves), cooldowns and keys 0.3k, forces 1.0k, the move 1.2k,
the flippers' tests 0.9k (mean: nothing above the lower band, 2.7k to 3.4k
for each flipper whose box the ball is in), the moon 0.1k, regions 0.5k, the
rules 0.2k. The targets were 6k, 9k and 14k: free flight is under its
target, a wall is 0.7k over, and **a strike is 9k over and will stay near
there**: it is the model's own arithmetic - 25 signed multiplies a strike
(the ball in the flipper's frame, the taper, the face, the surface's
velocity, the bounce, the grip, the push) - plus three moving flippers'
strokes (2.2k) and the limit's loop. Four strike steps in one frame are the
worst frame the physics makes: 91k to 102k clocks.

Left on the table, result-preserving: the capped stroke rate (`WCAP`)
remembered instead of multiplied each step (0.2k a moving flipper), and the
flipper test's front in registers (perhaps 0.8k of each in-box test).

**Changes to the MODEL that would buy more** (proposals; none is made):

1. *A flipper's test box that fits the flipper.* `FBOX` is 68 units either
   side of the pivot in both axes; a flipper reaches 42 one way. A box per
   flipper of its sweep plus the ball plus one step's travel is about half
   the area, so about half the in-box steps (2.7k to 3.4k each) go. The
   trace changes: the side remembered (`fside`) and the stroke's cap are
   taken at the first step in the box, so a ball arriving mid-stroke is
   capped from a later place. A tuning-sized change, not a different table.
2. *The limit as one scale instead of a loop* (v x cap / m, two multiplies
   and a divide, for up to a dozen passes of v -= v >> 3). About 1k a
   strike. The trace changes: the loop leaves the speed anywhere in the top
   eighth under the cap, the scale leaves it at the cap, so shots are a few
   per cent harder and the cap constants want retuning.
3. *Two steps a frame* halves everything; the table agent's study says it
   plays as a different table without its own tuning. The engine does not
   assume a rate: the constants and the steps a frame are the table file's.

### 12.6 The frame with the cheap step and the flippers drawn, 2026-12-22

`ffe2.py --frames`, the same replay as 12.4 (768 frames a rate), now with the
flippers' poses drawn in it. The model's steps, clocks a frame, mean /
worst: VGA 23.5k / 91k, CGA 23.7k / 102k, Hercules 22.4k / 95k (E2: 52k to
58k / 107k to 113k).

| | VGA, half | VGA, every | CGA, half | CGA, every | Hercules, half | Hercules, every |
|---|---|---|---|---|---|---|
| idle, mean | 70.5k | 50.7k | 105.7k | 81.2k | 113.8k | 99.6k |
| idle, least | 1.7k | 7.7k | 12.6k | 16.2k | 10.1k | 3.3k |
| frames that missed a retrace, of 768 | 6 | 17 | 3 | 9 | 1 | 57 |

The ball at half refresh holds with a frame in a hundred or two late. The
ball at every refresh is close on VGA (a floor) and CGA and not there on
Hercules: what misses is the frame with a strike, a stroke and two
flippers' poses in one image. The "keys" part's one 82k a run is the test
build's own new-game batch, not the game: 751 frames of the game as shipped
have no such span.

## 13. The flippers as sprites (E3)

**The plate has no flipper.** The table's picture is built from
`art/eh-<card>-plate.png`, which `ehart.py` writes with no sprite in it.
`tools/fftable.py` draws nothing: it calls `ehart.py`'s own functions for
the plate (and fails the build if the PNGs are not what they draw now) and
for each of `NPOSE` = 6 poses of every flipper from rest to up, reduced for
each card by `ehart.py`'s own reductions.

**A pose is the plate with the flipper in it, over the flipper's BOX** - the
bounding box of all its poses, in whole bytes and whole card rows. So ONE
copy takes the last pose away and puts the new one down, nothing is drawn
twice and no mask is kept. Only the lines either pose's flipper is on are
moved (a pair of bytes a pose in the `FLIP` chunk): the rest of the box is
plate in both.

| | box, bytes x lines (lower, upper) | a pose | all 18 | kept in |
|---|---|---|---|---|
| VGA | 14 x 42, 12 x 36 addresses | 588, 432 | 9,648 addresses of VRAM | VRAM lines 688 to 808, under the buffers; 38,720 bytes more to load (11.4KB packed) |
| CGA | 14 x 42, 11 x 36 | 588, 396 | 9,432 bytes | the picture's claim, after the picture |
| Hercules | 14 and 15 x 68, 12 x 60 | 952, 1,020, 720 | 16,152 bytes | the picture's second claim, after its half |

No new claim: a Hercules launch already holds the 8 an owner may.

**The engine** works out each flipper's pose every image - round(p x 5 /
swing) - and asks `FFV_POSE` when it is not the pose shown, before the
image is composed. A pose that decides a collision is therefore drawn in the
image its steps were taken for.

**VGA:** the change is OWED and paid by `FFV_BALLW` after the sync, before
the ball's copies, as one latch copy VRAM to VRAM. What the ball's box is
composed over and what its old box is restored from are patched to the new
pose where they meet the owed lines (`ffv_ppatch`), so the flipper and the
ball change in the same refresh and the ball is never drawn over a stale
flipper. A flipper out of the view stays owed until a view shows it.

*(Section 19.3 replaces this paragraph: the picture is left behind, and 90.3 writes only
the bytes that differ.)*

**CGA and Hercules:** the change went INTO THE PICTURE (`ffv_setpose`) - what
the view gains and what the ball's box is refilled from is the picture -
when the view shows the flipper, checked by `FFV_ROWS` before it writes a
row; and its lines in the view are written from the picture to the ring by
`FFV_BALLW` after the sync, before the ball's boxes.

**Measured** (`ffe2.py --poses`: both keys held and let go, both lower
flippers changing in one image; CPU clocks):

| | into the picture, a flipper | to the glass, an image (two flippers) | both, an image: mean / worst |
|---|---|---|---|
| VGA (floor) | - | 15.8k / 20.1k worst | 12.8k / 22.5k |
| CGA | 8.2k | 21.0k / 32.9k worst | 34.2k / 51.6k |
| Hercules | 12.9k | 32.3k / 49.8k worst | 51.6k / 77.5k |

On the 6845 cards half of that is the picture's copy. It could be put off -
the glass written straight from the store, the picture brought up to date
only when the ball's box or an entering row needs those lines - which is
the next cut if these frames must get shorter.

**Checked** (`ffe2.py --played`): the game served and both flippers worked
every 20 images, every finished frame against the plate under the view, each
flipper in the pose the guest reports and the ball's frame at its place. At
half refresh 359 images a card, 161 to 222 of them with a flipper changing
pose: none wrong on any card. At every refresh 1 to 4 of 359 are wrong, each
on a frame that missed its retrace (25 to 47 did, with the flippers worked
this hard). `ffe1.py`'s scripted path is still compared too; its picture
knows the poses.

(E3's claim that `ffe1.py`'s scripted path was compared as well was wrong:
that run never pressed T, so it compared 239 images of an idle game. E4's
does press it - section 18. The path has no key now: the check writes its bit.)

The moon, which E3 left out, is section 16's.

## 14. Sound (E4)

`apps/flipper/ffsnd.inc` is the module (the music agent's port of Bonanza's
`bzsound.inc`; its header is its contract). It makes `OSAPI_*` calls, so it
is INCLUDED BY THE SPINE and runs in the spine's segment.

**Where the data is.** `tools/fftable.py` calls `tools/ffmusic.py`'s own
functions for the bank and every song of its manifest and lays them, each on
a paragraph, AFTER the first collision map in that map's chunk (`COLL` #0):
no claim of their own, because a Hercules launch holds all eight. The inline
chunk `MUSIC` (20, `FFU_*`) says where each is and which song the table plays
(Gravity Well); the spine asks `OSAPI_SEG` `SEG_SUB` for a segment over the
bank and over that song at the launch, so nothing adds to a segment and both
go with the claim. The rider's room was 13,440 bytes (what the map leaves of a
chunk's 64,000 now: 115.2): the table's song first,
the others while they fit; a song that does not fit or is not in the tree
is listed with no paragraphs and named by the build. All three tables' songs fit.

**Events to effects are the table's.** The inline chunk `SFX` (25) is two
bytes an event code: the effect's number in the bank and its priority. It is
built from `apps/flipper/music/sfx.map` (lines of `EVENT effect [priority]`;
no priority takes the effect's own), and 640K's and ESCAPEMENT's from their
`music/sfx.map`. **Nothing sounds inside the model's step**
(Bonanza's rule): after each step that raised events the engine looks each
up and keeps the frame's highest priority (`ffe_sfxev`); `FFE_FRAME` hands it
back with the frame's period (BL, BH, DX:CX), and the spine calls `fs_sfx`
and then `fs_frame` ONCE A FRAME, after the frame's last write to the glass
and before the next frame's steps - never between a sync and the ball.

**What the music does at an event is the table's too** (the stings still
are; WHICH SONG PLAYS is by state since E8 - section 28 replaces the rest of
this paragraph). `sfx.map`'s last
column (the music agent's `INTERFACE.md`) is packed into the `MUSIC` chunk as
two bytes an event: a song to play ONCE over whatever plays (`fs_sting`: a
mode's start and end, a lock, the jackpot, a drain, game over) and a song to
cut to at the next bar - the mode's own theme for `EV_MODE`, the
Singularity's - or "back". The engine keeps the frame's last of each and
hands them back in SI; the spine calls `fs_sting`, then `fs_cut` with
`FSC_BAR | FSC_HOLD` (without the hold when it is already away from the main
song, so the main song stays the held one) or `fs_back`. A ball served goes
back to the main song. A segment over every song is asked of `OSAPI_SEG` at
the launch.

**The device** is `fs_open`'s choice from `OSAPI_SND_CAPS` and `[fs_mode]`:
the AdLib where SOUND.DRV publishes one, else the speaker. In the game **N**
steps AdLib/speaker (automatic) -> speaker -> off, and **U** turns the music
off and on (effects stay). `fs_close` runs on every way out of the bracket.

**Measured in the real frame** (the spine's marks round `fs_sfx` and
`fs_frame`; 336 frames of a served ball, clocks a frame, mean / 95th /
worst): the speaker on the CGA machine 5.3k / 13.3k / 15.9k; the AdLib on
the Hercules machine with a Sound Blaster 10.8k / 23.6k / 29.6k.

In the replayed frame of 12.6 with the speaker playing (768 frames a rate):
the sound 4.5k to 5.9k a frame mean, 14.9k to 17.9k worst; idle at half
refresh, mean / least: VGA 66.6k / 9.8k, CGA 99.9k / 14.5k, Hercules 107.3k
/ 4.6k; frames that missed a retrace at half refresh 7, 5 and 1 of 768 (at
every refresh 36, 11 and 88). The model's trace still matches.

**Room.** (E4's: the head was 12,114 of the engine's 12,288 bytes, and the manifest did
not fit the rider's room whole. 62 and 85.3 have the head since; the songs all fit.)

## 15. The display (E4)

`apps/flipper/ffdmd.inc` is the module (the display agent's; its header is
its contract, `docs/reports/FLIPPER-PROBE-P6-2026-12-22.md` its measurement).
It calls no kernel slot and wants DS = the segment it is assembled in, so it
is INCLUDED BY EACH VIDEO MODULE with that card's writer, through
`apps/flipper/ffvdisp.inc` - the part every card shares, one copy.

**Verbs.** `FFV_DTEXT` (a line of ten characters onto the text layer, only
the pairs that changed), `FFV_DCLIP` (start a clip, stop it, or the next way
of writing lines), `FFV_DSHOW` (once a frame, after `FFV_ROWS`: a clip's next
frame when due, then dirty rows to a budget).

**Two glass displays, one canvas.** The table has an upper and a lower
display (`FFP_DISP`); both show the same canvas. *(Section 55: both are kept
current now. This is what it was:)* only the one the view shows is written.
When the view comes to the other it is pointed at and every row made dirty,
and the budget spreads the repaint over frames.

- **VGA:** rows go straight into VRAM at the display's world address, in DAC
  entries 80, 85, 90 and 95 (the plate's palette has them). **The ball over a
  display:** a display row may not be written through the ball's pixels or
  through the box saved under it, so while the ball ON THE GLASS lies over
  the display in view, the display writes nothing and its rows stay dirty; it
  catches up when the ball has passed. Clips never meet this: they run only
  while no ball is drawn.
- **CGA and Hercules:** rows go INTO THE PICTURE - so a row the view gains and
  the ball's box are both made from the display as it is - and each row
  written is owed to the glass like a flipper's lines (section 13): paid by
  `FFV_BALLW` after the sync, before the ball's boxes, and a ball lying still
  over a row that changed is composed again. Nothing is written straight to
  the ring, so the Hercules's bank addresses are the ring writer's alone.
- The CGA's and the Hercules's plates still carry the preview's score in
  their displays; `tools/fftable.py` darkens the dots' rectangles, because
  the module writes only the lines its mode uses, over a ground it takes to
  be black.

**The clips** are `tools/ffdmd.py`'s blob of the seven under
`docs/plans/floppy-flipper/clips/` (27,689 bytes), chunk `SCENES` #1, in a
claim of its own on VGA and CGA. A Hercules launch has no claim left: the
same chunk is read behind its picture's second band (section 56; until then
a second copy of it rode the first band, without `tilt`).

**What it shows** (the engine's `ffe_display`; the words are chunk `SCENES`
#0, `FFW_*`). E8 gave it lines of sixteen and the page's own words: section 29
replaces the three text lines below, and section 30 says when a clip starts.

- line 0, the score, in figures with commas;
- lines 1 and 2, an event's message for three seconds, else the OBJECTIVE -
  `sim/RULES.md`'s table, first row that applies, as `sim/ffui.js` has it:
  game over, the bonus, tilt, the plunge, a mode and its seconds left, a lit
  lock, the open hole, the skill shot, the ramp;
- a clip, when an event has one: the wormhole's transit `wormhole`, a hole
  capture `blackhol`, a lock `lock`, the Singularity `singular`, a ball
  served `launch`, tilt `tilt`. **A clip starts only while no ball moves -
  held, or at rest in the plunger lane - and is stopped the frame one does**:
  a clip frame's decode is 3k to 18k clocks and is not budgeted by anything.
  (`jackpot` had no event then; it is `EV_JACKPOT`'s since section 28. When a clip starts
  and stops is section 43's.)

The display's lines were TEN characters (the module's font was 5 x 7 on a
pitch of 6). The objectives were `ffui.js`'s `big` pairs as they are; its
messages are written for sixteen columns of a 3 x 5 font the module had not
got, so each was re-fitted to ten by hand in `tools/fftable.py`. (Section 29 has the
lines of sixteen.)

Each of the three lines is sent only when its signature - which text, and
its figures - changes, and the module then draws only the pairs of
characters that differ.

**The budget is read off the clock, not guessed.** Each frame, after the
steps, the poses and the rows the view gains, the engine takes what the
frame has left: two refreshes, less the time since the last present, less
the card's RESERVE for what is still to come (`FFP_DRES`: compose, the flip
and rows after the sync, the palette, the ball's write and the sound, each
at its measured 95th centile - 17,500, 14,000 and 18,000 PIT counts on VGA,
CGA and Hercules), less `FFP_DPOSE` more in a frame a flipper changes pose
in. What remains, in units of 256 clocks (a unit of `fd_write` measures 86
to 218) - 512 on the Hercules, where a dot row's lines to the ring cost
about as much again (`FFP_DSHIFT`) - capped at the whole display, is
`fd_write`'s budget; nothing left
is a budget of nothing. So a frame with the ball held gives the display
nearly all of itself, a quiet frame of play a few rows, and a frame with a
strike none.

**Lines.** Every-other-line is the default on every card (`FFP_DMODE`) -
on the VGA too since 2026-12-23, the owner's choice ("it looks/feels like
a purposeful design choice (for a display) instead of like a performance
one"); **L** steps through the card's ways and the window's "Every line"
is still there. A change of way darkens both displays first. What it did
on the VGA (`ffe2.py --frames`, half refresh, 768 frames, clocks a frame,
mean / 95th / worst; floors): the display's part 10,439 / 55,800 / 74,158
-> 9,693 / 48,958 / 64,060; the displays' late pass 3,614 / 27,335 /
66,630 -> 3,492 / 25,552 / 58,060; late frames 5 -> 5. `ffe1.py` 0 wrong
and `ffe9.py` holds with it (they read the way off the guest).

## 16. Props (E4, E5): the things that move and light

**A prop is a sprite like a flipper** (section 13): a box and its poses, each
pose the plate with the prop in it, one copy a change. The `FLIP` chunk lists
every sprite of a card - the flippers, then the props, top to bottom
(`FFJ_NSPR`; Event Horizon's room is 72, a small card's of another table 104) - and for
each what moves it (`FFJ_DRV`, six bytes) and how soon a change must show
(`FFJD_CLASS`, section 19). This is Event Horizon's; 640K's props are 81's,
ESCAPEMENT's 114's:

| driver | pose |
|---|---|
| `FFJK_FLIP` | the model's angle (section 13) |
| `FFJK_EVENT` | 1 for some frames after an event (any argument, or one), else 0 |
| `FFJK_LAMP` | lamp `FFJD_A`'s answer, 16.2 |
| `FFJK_SPIN` | a spinner: the quarter `spin_a` has turned to; a blur while `spin_v` is over `SPIN_UNIT / 8` a step |
| `FFJK_PLUNGE` | the pull, nine poses, and its way back after a launch (58.3) |
| `FFJK_MOON` | the moon at one of its eight places: away; here; hit, for some frames after `EV_MOON` |
| `FFJK_HOLE` | the hole's ring: open while the hole is lit, blinking while a lock is |
| `FFJK_SCOOP`, `FFJK_MOOD` | an orbit foot's scoop; the table's mood, which is no box (32) |
| `FFJK_LOCK` | a locked probe beside the hole (62) |
| `FFJK_DISK` | the disk, where no palette turns it, while the Singularity runs (94.4) |

### 16.1 What each card shows

| prop | VGA | CGA, Hercules |
|---|---|---|
| two slingshots, the kickback's chevron, two spinners, the plunger, the hole's ring | poses | poses |
| the moon at eight places | poses: the one sprite of the export laid over the plate at each place (`tools/fftable.py moon_vga`) | poses |
| 44 lamps | two palette entries each (`FFJF_W` = 0) | poses; a bumper's lamp is its cap |

The two scoop ends (the export's AMBIENT pair - the model raises no event
for them) are shown on the CGA and the Hercules since E8: section 32. The export's boxes are cut to what a pose changes, whole
bytes across.

### 16.2 The lamps are the page's

A lamp's pose is `sim/ffui.js lampStates`, ported (`ffeng.asm ffe_lamps`; the
lamps' numbers are that function's): the state it stands for, a flash for an
event's steps (`FFJ_FL`: bumper, stand-up, inlane, outlane - the page's steps
scaled to the card's rate), and **the wanted shot blinking three times a
second**: the lamps of the objective (`ffe_objective`, RULES.md's table), on
and off for `FFJ_BLINK` steps of the model's clock - a count of steps, so the
rate is the same at any frame rate.

### 16.3 The records' rules, and two boxes that meet

The export's `light` rules were corrected (the table's eighth pass) to the
page's `lampStates` and `objective`, which is what `ffe_lamps` carries in
code. They are READ as a guard: `tools/fftable.py prop_list` holds the rule
the engine implements for each lamp number and stops the build when a record
says anything else; a flash's length (the lanes') is taken from the record.
Nothing is overridden any more. The hole's ring follows its record too:
blinking while a lock is lit, else open while the hole is.

Every plate shows every lamp off, and a prop's pose 0 IS the plate (the tool
refuses one that is not), so a launch copies only the flippers into the
picture. With the boxes cut to what a pose changes, no prop's box meets a
flipper's on any card; the moon's places still meet one another. `FFJ_PAIR`
lists such pairs; the video module puts back what a write may have covered
(`ff6845.inc ffv_remark`: the higher sprite on top, pose 0 under everything;
the VGA writes pose 0 first) and such a sprite is never the wheel's. The
tool still cuts a lamp's box back if a held flipper ever lies in it.

**Another lamp's pixels are cut out of a lamp's strip** (CGA, Hercules):
section 68.2.

### 16.4 Memory

*(E5's figures. 31, 58.3 and 62 have the store since.)*

VGA: after the table's 600 lines VRAM has 219 more. 72 hold the compose
buffer and the save areas, which are 16 addresses wide; the 147 from line 672
are the linear pose store, and the flippers alone are 121 of them. So props
are kept BESIDE the compose buffer where they fit - a column each, pose under
pose, `FFJF_AT` below 0 (`tools/fftable.py vga_side`) - in the 64 addresses
by 72 lines nobody else used, and the rest go in the store. CGA: the poses
are 17,485 bytes, a claim of their own (the eighth; a second `ART` band that
holds no line). Hercules: 28.8KB after the picture's second band, 64,254 of
the chunk's 64,256 bytes - FULL: the next prop there needs the flippers'
poses stored by their own rows.

## 17. The start-up speed test (E4)

*(Replaced by section 101: the window runs a test of its own, the line is measured and one a card,
and the player can say no. `ffe_speed` is gone from the engine.)*

`ffe_speed`, in `FFE_INIT`: 64 rounds of a piece of the strike's own
arithmetic (a direction, its normal, two signed multiplies, a rounding),
timed on the PIT, the least of three runs. A 4.77 MHz 8088 takes 20,357
counts (MartyPC, measured). **The ball is drawn every refresh only on a
machine that takes 11,300 or fewer - 1.8 times that speed**; keys 1 and 2
still force either rate.

Where 1.8 comes from: at every refresh an image has one refresh, and the
worst image measured on the 4.77 MHz machine - a strike's two steps, two
flippers' change of pose, the compose and the sound - is about 115k to 130k
clocks on the CGA (a refresh is 79.6k) and 114k on the VGA at its floor
(68.1k): 1.5 to 1.7 times too long. The Hercules's is about 200k against
93.9k: it wants 2.1. An 8 MHz 8086 is 1.68 times the clock and a 16-bit bus:
it should measure about 9,000 to 10,000. **Predicted, not measured**: no
machine here is faster than the 4.77 MHz 8088, so the threshold has been
exercised only on the side that says no.

## 18. Measured with everything on (E4, 2026-12-22)

Sound (the speaker), the display, the props, the music's cuts and the speed
test in the build; MartyPC; VGA figures are floors.

**The model's trace** still matches value for value: 6,000 steps a card
after the last change to the engine.

**The scripted path** (`ffe1.py`, which pressed T then; the displays' dots are
not judged there, they hold what the game last wrote): 239 images a rate a
card and 239 more with the fine scroll on the CGA and the Hercules - 1,912
images, none wrong. Loads: VGA 19.5 s (10 reads), CGA 12.0 s, Hercules 14.5 s.

**The replayed session** (`ffe2.py --frames`, 768 frames at half refresh, an
autoplayed game with captures, clips, messages and every prop):

| clocks a frame | VGA | CGA | Hercules |
|---|---|---|---|
| the model's steps, mean / worst | 23.5k / 90.2k | 23.7k / 105.2k | 22.4k / 92.6k |
| the display, mean / 95th / worst | 6.8k / 19.8k / 43.1k | 5.7k / 20.8k / 44.9k | 6.8k / 21.5k / 39.9k |
| the sound (effects, cuts, sequencer), mean / worst | 4.7k / 15.6k | 4.6k / 17.8k | 6.1k / 18.7k |
| idle, mean / least | 59.1k / 6.3k | 86.4k / 7.5k | 89.9k / 2.2k |
| frames that missed a retrace, of 768 | 10 or 11 (four runs) | 5 | 8 or 10 (three runs) |

So half refresh holds at ABOUT 1% with everything on, and on two cards a
little over it: 1.3% to 1.4% on the VGA (a floor), 0.65% on the CGA, 1.0% to
1.3% on the Hercules. **What takes it over is not what E4 added.** The late
frames, part by part (`ffe2.py --frames` lists them): every one on the VGA
is a frame with the model's steps at 61k to 91k - three or four STRIKE steps
- with a compose of 27k to 37k and a ball write of 13k to 17k (the ball over
a flipper changing pose), and the display at 2k to 3k: its budget had
correctly given it nothing. Raising the VGA's reserve from 15,000 to 17,500
counts changed nothing (11, 11, 10). E4's sound, 2k to 12k in those frames,
is what tipped frames that were at the edge before it: E3 measured 6 of 768.
The cure is the strike (12.5's proposals, the model's to take) and the
VGA's compose, which are the next work; nothing was cut from E4 to hide it.
The ball at every refresh does not hold on this machine with everything on
(28 to 203 of 768); section 17's test keeps it at half.

**The played game against the picture** (`ffe2.py --played`: the ball served,
both flippers worked every 20 images; each finished frame against the plate
under the view, every sprite in the pose the guest reports, the ball, and -
when a display is in view with no row waiting - the display as the host
renders the module's own canvas). At half refresh, 359 images a card: none
wrong on any card, with 271, 191 and 216 of them judging a display too and 7
to 9 props seen struck or up. (On the VGA a display row reaches the glass
before the sync the ball waits for, so there a display is judged only
across frames it did not change in.) Working both flippers that hard is the
worst case for the retrace: 3, 15 and 26 of 359 frames late on CGA, VGA and
Hercules - a flipper's change of pose on the Hercules is 26k clocks each.

**Seen once, not explained:** one of five Hercules replays did not take a
key (2, for every refresh) pressed right after the replay ended; the same
run repeated took it. The harness holds the key for 8 refreshes.


## 19. The wheel (E5)

Bounce Bonanza's wheel (`apps/bonanza/bzwheel.inc`), ported: a prop's change
is DUE, its class says how long it may wait, and until then the engine
commits it in the time the frame would spend spinning for its sync.

### 19.1 Classes

| class | on the glass | who |
|---|---|---|
| MUST | the image it happens in: `FFV_POSE`, written after the sync with the ball's box | flippers, drop targets, a VGA lamp (the palette's window is its wheel, section 16) |
| FAST | the next image at the latest | slings, bumpers, spinners, the plunger, the kickback |
| SLOW | within `FFW_PRO` (2) images, `FFW_PROMAX` (3) promoted an image | lamps, the moon, the hole's ring |
| AMBIENT | within 4 | the two scoops, on the CGA and the Hercules (32); 640K's fan |

A sprite outside the view is told at once and costs flags: the video module
keeps the pose as state, and its picture catches up before its rows show.

### 19.2 What is ported, routine by ancestor

| ours | ancestor | the ancestor's figure | ours, measured |
|---|---|---|---|
| `ffe_props` - the quiet walk, the true pose off the step clock | `bz_props`, `bz_ltrue` | 4,735 clocks a frame before the quiet walk, 1.8-2.6k after | poses and props together 2.5k a frame mean, 4.8k 95th, on every card; a full walk (state changed) 15k - put off in a long frame (19.4) |
| `ffe_queue` - candidates, promotion | `bz_props`' choice, `bz_wpro` | promoted after `BZ_WPRO` frames | by class, above |
| `ffe_wheel` - the deadline test, AHEAD and BEHIND of the beam, the spin, the trim | `bz_wheel`, `bz_wreck`, `bz_wahead`, `bz_wbehind`, `bz_wcommit` | margin 1600 counts, guard 2 lines, trim -12 / +1 | margin 1600, guard 2; 61 commits in 768 frames on the CGA, 18 on the Hercules, none past the deadline |
| `ffe_wcalib` - the commit's own path timed at start-up | `bz_wcalib`, `bz_wspan` | CGA 290 / 2,248 / 891 counts | 8x16, 24x16, 24x8 bytes: CGA 1386 / 3403 / 2538, Hercules 1378 / 3330 / 2407, VGA 952 / 2320 / 1457 (floor) |
| `ffv_wlines` - the commit's loop | `bz_wprect` | 8.9k clocks a 3x3 rotor, CGA | fixed 538 counts, 54 a line, 4.4 a byte (CGA); a lamp of 4 bytes by 13 lines 1.5k counts |

Changed from the ancestor: the beam is reckoned from the last present's rise
and the card's line time (`FFK_B0`, `FFK_LINE`), because at half refresh the
sync is two rises on; a candidate's cost is its whole box by the calibration;
the trim widens the margin instead of scaling every cost; the quiet test is a
hash of the state words a pose reads. Not ported: the lead (a commit carried
across the sync), the clock group.

### 19.3 The picture is left behind (CGA, Hercules)

*(Section 90: it is brought up to date in a frame's slack too, and the list's walk is two compares an entry. Section 118.9: the ball's box no longer brings it up to date for a sprite whose box meets no other's - that sprite is laid over the box from the store.)*

A change goes to the glass straight from the pose store; the RAM picture is
brought up to date only where something reads it - the ball's box
(`FFV_BALLC`) or rows the view gains (`FFV_ROWS`) - by `ffv_fresh`. The
sprites owed to the glass and those the picture is behind for are LISTS: a
walk of sixty sprites in each of three verbs was 6k clocks an image.

### 19.4 A long frame

When more than a refresh has gone since the sync at the walk, and the drop
bank is as it was, the full walk waits an image. The wheel does not run in
an image whose view moved more than the ring's slack.

### 19.5 Measured, 2026-12-22 (MartyPC; half refresh, everything on, 768 frames)

| card | missed | of the frame: mean idle | the wheel |
|---|---|---|---|
| VGA (floor) | 11 (1.4%) | 56.1k | 0 commits (its lamps are the palette's) |
| CGA | 6 (0.8%) | 83.3k | 61 commits, 0 late |
| Hercules | 1 (0.1%) | 108.8k | 18 commits, 0 late |

The played check (flippers every 20 images, every finished frame against the
picture): 0 wrong at half refresh on all three. A prop may show as the NEXT
image has it, a refresh early - that is the wheel - and the check allows it.
At every refresh, which is not what ships, one CGA image in 299 showed a
flipper at the view's top a refresh late (its write follows the beam there).

What the VGA's late frames are made of: the model's steps in a strike (36-49k,
87k in the worst), the off-glass compose (23-31k) and the ball's write with
the pose copies (16-30k). Not done: the capped stroke remembered, the flipper
test's front in registers, the compose and the pose copy sharing work.

## 20. Loading (E6)

*(Section 93 is how a launch loads now, and its times.)*

**Where the time goes** (MartyPC, a 360KB floppy; the VGA's figures are floors):

| | VGA | CGA | Hercules |
|---|---|---|---|
| launch to the first frame | 19.8 s | 13.1 s | 16.0 s |
| the table's reads (`OSAPI_FILE_READ_SEQ`) | 13.6 s | 7.4 s | 9.1 s |
| unpacking (LZ4) | 3.9 s | 1.7 s | 2.1 s |
| the rest: the package's parts off the disk, the ball's frames shifted, set-up | 2.3 s | 4.0 s | 4.8 s |
| int 13h calls / sectors (parts included) | 32 / 363 | 18 / 218 | - |

The disk is the floor: the controller's own transfer is 5.9 s of the VGA's
13.6 (181KB at a 360KB drive's rate) and the rest is about 0.22 s a call. A
read ends at a cylinder (18 sectors), so the fewest calls is sectors / 18 -
21 for the VGA against 32: merging a chunk's read with the next one's would
take about 2 s off the VGA and 1 s off the others, and wants two chunks in
one buffer. (Done: 93.2.) The ball's frames shifted at load were 1.8 s on the CGA (0.48
since 93.3); stored shifted they are four times the bytes to read, which is no gain.

**What the player sees.** In the window, "Loading the table..." and a bar that
grows as each read comes back - by the clusters read of those this card
reads on the desktop, summed off the directory (`flipper.asm ff_ptotal`,
`ff_prog`: each read draws only the part of the bar it adds). On the VGA the
picture's bands arrive inside the bracket, and there the table is its own
bar: each band is shown as it lands (`FFV_PEEK`), its last line at the
glass's foot, so the table comes down the screen and the fourth band leaves
the view the game starts on. The OS's busy pointer (`OSAPI_CUR_BUSY`) is for a
hold of the graphics lock and a launch holds none.

## 21. The pause, and leaving (E6)

P sets `FFS_STILL`: no step of the model is taken, so its clock - and every
clock read off it: the rules', the blink, a flash - stands and goes on
without a lurch (measured: 72 steps in the 0.58 s after P on the CGA, at 120
a second). The frame goes on: the keys are read, the palette's cycles turn,
the display says PAUSED / P RESUMES. `FFE_FRAME` answers `FFX_PAUSE` and
`FFX_RESUME` on the two presses and the spine calls `fs_pause` and
`fs_resume` (ffsnd.inc: silent at once, on from the same row). N under the
pause opens the next device silent (`[ff_paused]`), and P then starts its
song. A flipper held across the pause is still held after it.

Esc or F leaves from any state - a pause, the middle of a clip - through the
one way out: `fs_close`, `FFV_DONE`, the bracket's return (the kernel puts
back the desktop, the mode and the clock, SPEC.md 53). **Alt+Enter**: no XT
BIOS delivers it (SPEC.md 9.7.1), so an app that wants it reads the key map;
the engine does, and it leaves the bracket for the window, as Esc does.

`tests/flipper/ffe6.py` checks each of these by state.

## 22. The keys (E6)

The engine's keys are `OSAPI_KEY_MAP` (SPEC.md 9.7.3), asked once a frame *(since 118.6: in
the frames a key's interrupt came before, and the buffer drained there too)*: the
keys HELD at that instant. So a key pressed and let go between two frames
was never in the map - a flipper that did not flip - and a long frame makes
the gap longer. Two things follow:

- **A typed key cannot be lost.** The spine drains the BIOS's buffer every
  frame (it must, or it fills and beeps) and sets each typed key's scancode
  in that frame's copy of the map: one frame of the key, whenever it was
  pressed. Z, /, Space, P and every toggle are typed keys.
- **A Shift types nothing**, so a Shift tap shorter than a frame can be lost.

Measured (`ffe6.py`, 60 taps a row at random phases over 4,129 frames of a
played CGA game):

| held | 4 ms | 12 ms | 30 ms | 60 ms | 120 ms |
|---|---|---|---|---|---|
| Z, / | 59 of 60 | 59 | 60 | 60 | 60 |
| a Shift | 8 | 20 | 55 | 60 | 60 |

(The two typed taps not counted fell a frame after another tap of the same
key: one press to the model, which is what two taps 50 ms apart are.) Both
flippers and the plunger held at once all read (the map is a bit a key; what
a real XT keyboard's matrix passes is the keyboard's). (The Shift's gap was half closed
by section 27, the map sampled in the frame's waits, and wholly by section 100, int 09h
while the game runs.)

## 23. Memory (E6)

*(A Hercules's ball is 31.2KB in one claim since 122.)*

*(E6's figures. Section 77 has a launch's claims by table, 93.6 a launch at its most,
92.9 and 117.5 what is free in play.)*

**Claims at the first frame** (kern_big, a 640KB machine; bytes; an owner may
hold 8, SPEC.md 50):

| claim | VGA | CGA | Hercules |
|---|---|---|---|
| the carve: spine, engine, the table's head | 42,496 | 42,496 | 42,496 |
| the video module | 13,312 | 13,312 | 14,848 |
| collision map 0, with the sound's bank and songs | 61,440 | 61,440 | 61,440 |
| collision map 1, with the regions | 61,440 | 61,440 | 61,440 |
| the ball's frames | 31,232 | 58,880 | 65,536 + 30,208 |
| the picture | (VRAM) | 49,152 | 64,000 (with the clips) + 65,536 (with the poses) |
| the poses | (VRAM) | 18,944 | (in the picture's second) |
| the clips | 29,184 | 29,184 | (in the picture's first) |
| the VGA's band buffer (could go back after the upload) | 49,152 | | |
| claims / bytes | 7 / 288,256 | 8 / 334,848 | 8 / 405,504 |
| free in the arena after | 185KB | 156KB | 93KB |

(The Hercules's column changed in E8: section 31 has the pose store in the
ball's second claim. And again in E13, section 56: the picture is 40,064 and
64,272 bytes - the second with the clips - and the raw ball frames are read
into the second's own place instead of a claim of their own.)

**Free inside them.** The two maps' claims have 1.4KB each. The Hercules's
picture claims are full: 46 bytes in the second, 1.7KB in the first. **The
next Hercules byte goes in the ball's second claim**: it is 30KB of a
possible 64KB, so 34KB can ride it - the pose store whole (29KB), as the
sound rides map 0 - which empties the picture's second claim of 29KB for
the scoops, the moods and the next table's props. That move is not made yet
(a rider's chunk read into a sub-segment of the ball's claim, and the store's
segment told to the module apart from the picture's). After it, the next
thing is the flippers' poses stored by their own rows (4.8KB back).
The CGA and the VGA have no claim left over either (8 and 7 of 8), but the
CGA's pose claim can grow to 64KB (45KB more) and the VGA's VRAM has 11
lines of the store and 1,100 addresses beside the compose buffer.

**The pre-check.** Before the disk is touched a launch asks what the heap
can deliver (`MEMP_AVAIL`'s total: every claim is under 64KB) and refuses
when it is under what its card claims at its most, saying both: "Needs 386K of free
memory: has 212K." The figure was a constant a card (`FF_NEEDKB_*`: 252, 310 and 386KB
then); it is the table's own now, `FFT_NEED` in its file (77, 60.9), and what the window
holds that a launch may have counts as free (`ff_memory`: 85.6, 93.4).

## 24. The worst frame (E7, 2026-12-22)

*(The late frames as they are now: 92.1, and on a flip 99.3.)*

Half refresh with everything on missed 10 of 768 replayed frames on the VGA
(section 19.5), and every late frame there was a flipper's strike. What a
strike's frame was made of, measured part by part (`ffe2.py --frames` and the
marks; VGA, clocks): the model's steps 85-91k, **37k more in the same span
that was not the model**, the compose 27-34k, the ball's write with the pose
copies 13-18k, the sound 2-12k. A frame is 136k.

**What was cut, none of it a result** (the trace is section 12.2's, run after
the last change: 30,000 steps a card, every value the same):

| cut | where | a strike's frame |
|---|---|---|
| An event's code says what it can reach (`ffe_evc`, built by `FFE_INIT` from the same records): a code that strikes no prop and flashes no lamp walks neither list. A flipper's strike is an event a step, and each walked sixty props | `ffe_sfxev` | **27k** (four events) |
| Two boxes of the ball that do not MEET are written apart: the union is copied twice and a fast ball's is ten times a box. Apart, no address is written twice either | `ffv_v_ballc` (and `ff6845.inc`'s `.w2`) | up to 12k of the compose and 6k of the write, in an image the ball crossed |
| The test's front in registers: from the box test to "no hit" nothing is read back from memory | `ffp_flipper_hit` | 0.7k an in-box test |
| The response in registers: the normal in BP and DI, each product scaled where it is made | `ffp_flipper_hit.hit`, `.rel` | 0.9k a strike |
| The capped stroke's rate worked out where the cap is set, not multiplied every step | `ffp_flipper_cap`, `ffp_flippers_move` | 0.3k a step of a capped stroke |
| A sprite's whole box against the ball's box before its owed lines are worked out (three multiplies each, for the two flippers the ball is not on) | `ffv_ppatch` | 1k to 2k |

A step with a flipper struck is now **21.1k clocks on the VGA and 21.5k on
the CGA** (mean; 22.9k and 23.2k before), free flight 4.9k and 4.6k.

**A LONG IMAGE** (`ffe_long`, set by `ffe_play`): the model's steps ended more
than a refresh after the last present (half a refresh at every refresh) -
three or four strikes. What can wait an image waits:

- the pole's turn (twelve multiplies, 4k): the next image turned it by the travel of
  both (since 92.2 it is `ffe_turn`, and that image's turn is not made up);
- the palette's cycles (`FFV_PAL` with AH = 2: the lamps' colours still go);
- the props' walk, when the drop bank is as it was (`ffe_props`);

  *(Section 54: the cycles wait one image and no more; the walk three at
  most, and the blink in it none.)*
- on the VGA, the display's look for a line to write (3k). On the ring cards
  the display is also what points at the display the view gains, so there it
  is still called.

*(Section 49: the Hercules's top speed is 7 rows an image now.)*

**The Hercules's chase is 8 rows an image, not 9** (`tools/fftable.py`,
`speed1`: 32 lines; the hardest flip climbs 30). Nine rows were 72k to 95k
clocks before one wait, and once section 26's fix made the picture catch up
for sprites told while out of the view, those images missed.

**Measured** (`ffe2.py --frames`, half refresh, everything on, 768 frames,
three runs a card; MartyPC; the VGA's figures are floors):

| | before (19.5, and E6's run) | now | of the frame |
|---|---|---|---|
| VGA | 10 or 11 | **6, 6, 5** (5, 5, 6 before the sampler's last placing) | 0.65% to 0.78% |
| CGA | 1 to 6 | **5** (4, 5, 6) | 0.5% to 0.78% |
| Hercules | 1 to 10 | **5, 7** (5, 4, 3) | 0.4% to 0.9% |

One or two of a run can be the TEST build's own: its new-game batch (a frame
whose "keys" part is 82k) and the first image after a script's hold, whose
wait is reckoned from a present that is seconds old. The shipped engine has
neither. The model's steps in the worst frame: 81k to 86k (91k).
Path less physics, a strike's frame: 37k then, 7k to 12k now.

**What the late frames still are.** On the VGA, four strike steps (71-81k)
with a compose of 28-30k and a write of 13-18k: 140k to 150k of work in a
136k frame. Under 1% but **not by much, and the VGA's figures are floors**:
with ISA wait states its compose and its copies are dearer. What would buy
real margin, in order: the model's `FBOX_FIT` (section 25: 0.9k a strike
step, 0.45k every step); the ball's planes as a stream the copy reads (10k of
every compose is 52 runs at 100 clocks of overhead each - a `BALL` chunk
format change); a flipper's pose stored by its own columns (the two lower
flippers' copies are 8-10k of a strike's write); the face's normal from a
table by pose (0.7k a strike step, 4KB); and the model's own "one strike a
frame". Every 1k clocks added to every frame is about 0.1% more of them late
(measured while the key sampler was being placed, section 27).

## 25. FBOX_FIT is ported (E7)

The model's switch `FBOX_FIT` (a test box per flipper that fits its sweep,
`FBOX_PAD` round it: `Sim.__init__`) is carried: `ffp_setup` builds each
flipper's box into `ffp_fbox` (x lo, x hi, y lo, y hi from the pivot) - FBOX
either side with the switch 0, the model's own loop over the poses with it 1
- and the bands of whole units and `ffp_flipper_hit`'s exact test read those
four words. The engine follows the table file's constant; `tools/fftable.py`
no longer refuses a table built with it on (it still refuses `CAP_SCALE`).

**With the switch ON on both sides** (the model's file changed for the run
and put back): **60,000 steps a card on all three cards, every one of the 17
values the same after every step** - 180,000 steps, 28 to 35 kinds of event.

**What it saves** (`ffe2.py --cost`, 4,096 steps, clocks, switch off then on):

| | CGA | VGA |
|---|---|---|
| every step, mean | 4,683 -> 4,466 | 5,037 -> 4,610 |
| free flight | 4,621 -> 4,384 | 4,941 -> 4,490 |
| the three flippers' tests, a free-flight step | 791 -> 537 | 1,180 -> 710 |
| a flipper struck | 21.5k -> 21.1k | 21.1k -> 20.1k |

The frame table with it on was 5, 4 and 7 late of 768 (VGA, CGA, Hercules;
one run each, before section 27): no fewer, because the worst frames have the
ball in the struck flipper's box either way.

**The model turned it on the same day** (`sim/CHANGES.md`): a full run of
the model's checks with it on moved no figure, so the shipped table carries
`FBOX_FIT` = 1 and the costs above with it on are the shipped ones.

## 26. A pose told to nobody, and what a late frame shows (E7)

**`ffe_due` called `FFV_POSE` for sprite 11,123.** For a sprite out of the
view it went to `.set` with BX as `ffe_inview` left it - the table's
`FFC_DESC` - where a sprite's index was wanted. So the sprite itself was
never told (its lamp or prop stayed as it was until something else asked),
the engine wrote a word 22KB past `ffe_pose`, and the video module wrote a
byte or two 11KB past its own arrays - on every card, into whatever claim
lay there. Found because the write landed in the test build's log after an
unrelated change moved it. Fixed (`jnc .set2`); the picture now catches up
for such sprites when their rows come into view, which is work the engine
was skipping by accident (the Hercules's chase, section 24).

**The played check at every refresh** (`ffe2.py --played`; not the shipped
rate). VGA, 1,199 and 719 images: every mismatch is an image that RAN LATE -
the one just presented with its writes after the sync (the ball's box, a
pose's copy) not yet on the glass, for one refresh. The column 68 pixels wide
that E6 saw twice did not come back in those 1,918 images, nor in 1,199 of
E6's own build; it is not explained beyond that. Two orders are changed in
the VGA module, both contained:

- **the ball's copies go before the flippers' when they are wholly above
  every due sprite's box** (`ffv_v_ballw`, `ffv_pmin`): they meet none of it,
  so the order changes no pixel, and the beam is met by the upper thing
  first. Two flippers' copies are 10k to 20k clocks and the beam is on the
  view's line 30 by then;
- **a sprite due within `FFV_TOPG` lines of the view's top leads the beam as
  a box there does** (`FFR_ROW0`: `FFV_BALLW` first, interrupts off, the
  palette at the next window).

*(Section 54: there is no next window in a played game. The palette now
follows the box in the same window, and in such an image part of it is
written with the beam in the picture.)*

The palette is written only in the window after a rise (the mid rise, or the
present's), with interrupts off: no path writes it mid-scan. At half refresh
the check is clean on all three cards (479 images a card after the last
change, flippers worked every 20 images: 0 wrong). At every refresh one image
in 479 was still wrong on the VGA and one on the CGA - a flipper's pose or
the ball at the view's top in a frame that ran late. *(The VGA's was not the
late frame: a flipper that changed pose out of the view, as the view came up
to it. Found and mended in 118.12.)*

## 27. The Shifts sampled (E7)

*(Protected mode's alone since section 100: in real mode the game has int 09h, and no tap is lost.)*

A Shift types nothing, so the map at the frame's start was all a Shift tap
had (section 22: 8 of 60 at 4 ms, 20 at 12 ms). No kernel change, and no FSX
rate hook can do it: a hook may call nothing in the kernel (SPEC.md 53.2.2)
and `OSAPI_KEY_MAP` is a copy by design (SPEC.md 9.7.3), not a pointer.

**So the engine's waits sample.** The link block carries a far pointer to the
spine's `ff_ksamp` (`FFL_KCB`, `FFL_SCS`, `FFL_SDS`): one `OSAPI_KEY_MAP`
into the spine's own 16 bytes, the two Shifts OR-ed into `ff_klat`. At the
next frame's start the spine ORs what was seen into the engine's map - one
frame of the key, as a typed key's is - but only a Shift the engine was NOT
handed last frame (`ff_khand`): one held then and let go since has had its
press, and a frame more of it would join it to the next tap. The engine
itself still calls no kernel slot.

Where (`ffe_kwait`, `ffe_ksamp`; half refresh):

- **in the wait for a rise**, a round every 400 PIT counts until 3,072 counts
  (2.6 ms) before the rise the wait is for, reckoned once from the last
  present's sample and the card's refresh. Inside that the spin is
  `ffe_vr`'s own, untouched. The guard is wide and the target never moves
  on: the first build's was 1,280 counts and re-aimed at the next refresh
  when a round passed one, and lost a refresh in 2% of waits;
- **after the model's steps**, in an image that is not long (1.3k clocks);
- not when the wheel has spent the wait, nor in a long image, nor before a
  wait `ffe_passed`'s count says is nearly over: a clock read there is 365
  clocks at the worst moment.

What it costs was measured as it was placed. Sampling after the steps and
half way through an eventful image, with a clock read at the door of every
wait, caught 60, 59 and 59 of 60 taps of 12 ms and took the VGA from 5-6
late frames of 768 to 8-11. With no sample in the work at all the VGA was
back at 5-6 and the taps were 54, 50 and 55. As built - one sample after the
steps of an image that is not long, the waits' rounds, no clock read at a
door - both hold: the table below, and section 24's frames.

**The tap table** (`ffe6.py`, 60 taps a row at random phases over 3,500 to
4,800 frames of play; flips the model was handed):

| a Shift held | 4 ms | 12 ms | 30 ms | 60 ms | 120 ms |
|---|---|---|---|---|---|
| before (CGA) | 8 | 20 | 55 | 60 | 60 |
| VGA | 44 | 59 | 60 | 60 | 60 |
| CGA | 43 | 59 | 60 | 60 | 60 |
| Hercules | 41 | 60 | 60 | 60 | 60 |

**The blind time** is the part of a frame that works rather than waits, and
a tap that falls wholly inside it is lost - it was never in any map. In an
ordinary frame that is the camera, the display and the compose (30k to 60k
clocks, 6 to 12 ms) and the 2.6 ms guard with the present's writes and the
sound after it (about 6 ms); in a long image - a strike's - the whole frame
is blind, 28 ms on the VGA. At every refresh nothing is sampled in the
waits: a frame is one refresh and its own map is that often.

## 28. Sound by state (E8)

**What plays is the STATE's, not the events'.** E4 cut the music on events:
a mode's start cut to its theme, `EV_MODE_END` and every ball served went
back. `tests/flipper/ffe7.py` drove the game through its states and read the
sound module's own state, and events alone were wrong three ways:

- a ball LOCKED in the middle of a mode is served again, and "a ball served
  goes back" ended the mode's music with twenty seconds of the mode left;
- a drain ends a mode with no `EV_MODE_END`, so the mode's theme played over
  the bonus until the next serve;
- the Singularity's song was never heard: its cut waited behind the jackpot's
  sting (2.9 s) and the serve that follows a lock (1.5 s) had already said
  "back".

So once a frame the engine says which song the state WANTS
(`ffeng.asm ffe_muswant`, about 220 clocks by the instruction count), first
row that applies:

| state | song |
|---|---|
| the game is over | the attract loop (`FFU_ATTR`) |
| an event's own song is running (`FFU_EVM`'s second byte a song: the Singularity's) | that song, for one pass of it - `FFU_SINGT` seconds of the model's clock, 23 - unless the ball is lost first |
| a mode runs | the mode's (`FFU_MODE0` + the mode - 1) |
| otherwise | the table's (`FFU_PLAY`, Gravity Well) |

`FFE_FRAME` hands it back in SI's high byte, only in the frame it CHANGES
(`[ffe_mwl]`; forgotten when the spine starts the music afresh - N, U, a new
game - so it is said again). The spine (`flipper.asm ff_music`) cuts when it
is not the song it last asked for: away from the table's song `fs_cut` with
`FSC_BAR | FSC_HOLD`; from one cut-in to another `FSC_BAR` alone (one held
song, the music agent's `INTERFACE.md`); back by `fs_back` with `FSC_BAR`,
where the table's song left off. Stings are still an event's (`FFU_EVM`'s
first byte) and go first, so "the start's sting, then the mode's theme" is
one frame's two calls. `sfx.map`'s `back` and `mode` words are read by nobody
now; a song the table left out is the table's own.

**The engine's own effects** (sfx.map's rows with no event number, `FFSO_*`,
a pair each after the events' in chunk `SFX`): a flipper's THUNK is its KEY
going down (`flipl`, `flipr`; `flipdn` coming up) - the model's `EV_FLIP` is
the ball struck, many a second in a cradle, and is silent, so before E8 the
flippers made no sound at all; the top lanes' turn (`lanechg`) with a press
while a lane is lit; a wormhole's eject (`wormout`: `EV_EJECT` with argument
1 or 2); the tilt's warning (`tiltwarn`, with the words DANGER / ONE MORE
TILTS) on a nudge that leaves the meter within `TILT_ADD` of `TILT_MAX`.
`extra` has no caller: Event Horizon's rules award no extra ball. (`bonus` is the bonus's
tick: section 95.2.)

**The song the sound opens with** is the one wanted then, not the table's:
section 68.

**A new game.** A game that was over stayed over - Esc and a twenty-second
load were the only way on. R (the page's key) or Enter in `FFST_OVER` resets
the model where it stands (`ffe_newgame`: `Sim.reset`) and `FFE_FRAME`
answers `FFX_NEW`; the spine starts the table's song from its top. The best
score (`ffe_hi`) is shown on the status page (29); it is the first of the three
the settings file keeps (95.3). (Any other key begins a game too: 98.1.)

**The jackpot** (`EV_JACKPOT`, 39) had never fired in a replay. The test
build's hook is `ffe_tmoved` (`FF_TEST` only): the host writes the rules'
words (a lock lit, the mode) and the ball's place - the hole's mouth, the
drain, an orbit's foot - and sets `[ffe_tjk]`; the engine forgets what the
physics remembered of the ball's old place, and the NEXT STEP is the model's
own capture and award. Seen that way: argument 1 (the Gravity Shift hole)
scores 10,000 and gives the `jackpot` effect, the `sjackpot` sting over the
mode's theme, the words JACKPOT / 10000 and the `jackpot` clip; argument 2
comes with `EV_SINGULARITY`, whose words and clip (`singular`) are the ones
shown (`FFWF_ARG1` keeps the jackpot's to argument 1 - before, the later
event's clip replaced the Singularity's and `singular` could never play).
Either lights the jackpot's lamp for a second and a half (`FFJ_FL`'s fifth
row, bit 7: that lamp whatever the argument). That flash is the ENGINE'S: the
lamp's record says only "the wanted shot's blink". (The Singularity's jackpots are
arguments 3 and 4: section 94.1.)

**Checked** (`ffe7.py`, by state and by every call the spine made of
`fs_sfx`, `fs_sting`, `fs_cut`, `fs_back`, `fs_song`, with its registers): the
first frame; a ball in play; a lock; each of the five modes starting, playing
its theme and ending; the jackpot inside Gravity Shift; a lock in the middle
of a mode (the sting, no cut away); a mode replaced by a mode (a cut not
held); the Singularity, its theme, and the table's song when its pass ends; a
drain; a drain in the middle of a mode; game over, the attract loop, the best
score; R and the table's song from its top. 57 checks on the CGA, 55 on the
VGA and the Hercules (speaker) and 55 on the Hercules with a Sound Blaster
(the AdLib): none failed.

**`fs_pause` priced** (`ffe7.py --only pause`: 12 pauses at random places in
Gravity Well, the spine's call to its return): the AdLib's batch 8.0k clocks
mean, 6.2k least, 11.1k worst; the speaker's one tone call 1.9k. It fits:
the frame it runs in is the frame P was pressed, which takes no step,
composes nothing and presents nothing (`ffe_keys` answers before the frame's
work), so that frame is `fs_frame` (30k worst on the AdLib) and this.

## 29. The display's words (E8)

**Sixteen columns want a font four dots wide, and the canvas makes that one
nearly free.** The canvas is 2 bits a dot, four dots a byte: a 3 x 5 font on
a pitch of 4 is ONE CANVAS BYTE a character a row - five bytes stored whole
with their ground, no pairs, nothing read back (`ffdmd.inc fd_smalld`,
`fd_font3`; the drawing is `tools/ffdmd.py FONT3`, held by its `--selfcheck`
to the table's own `ehart.F3`, which is the page's `font3`). Fewer columns of
the 5 x 7 font was the other way: ten, which is what E4 had, and every
message of the page had to be re-fitted by hand to say less. So the SCORE
stays 5 x 7 (ten columns is a score of 9,999,999 with its commas) and the
WORDS are 3 x 5, sixteen columns - the page's own strings, as they are.

**The layout was the page's lower display** (`sim/ffui.js drawDisplays`, the
helm); since section 107 it is every table's frame, a row lower, each line in the
middle by its dots. On the one canvas both glass displays show:

| dot rows | |
|---|---|
| 1-7 | the score, 5 x 7, bright |
| 9 | a dim rule |
| 11-15 | line A of the words, bright |
| 17-21 | line B, mid |
| 23 | the mode's clock: three dots a second left, 60 for the 20 |

**The words** (chunk `SCENES` #0; `tools/fftable.py OBJECTIVES`, `MESSAGES`):
an event's message for three seconds - `ffui.js`'s `a` and `b` lines, with
three it has no words for (GET READY / BALL n, DANGER / ONE MORE TILTS,
JACKPOT / 10000), SHOOT AGAIN on a ball saved (the page says PLUNGE AGAIN)
and the score under GAME OVER - else the OBJECTIVE, `ffui.js`'s `small` pair; and
the objective TAKES TURNS with a status page, four seconds and two (by the
clock: section 55): BALL n
LOCK n Xn (the page's upper display's line) and HIGH and the best score. A
ball's end takes the message showing down (`FFW_EV` 0FEh), as the page
empties its queue. Paused, PAUSED / P RESUMES.

**Figures** are bytes of 80h up in a line (`FFWC_*`): the ball, the ball just
ended, the locks, the multiplier, a mode's seconds, and three that run to
the line's end in figures with commas (the bonus, the best score, the
score). `ffe_dcomp` fills them in when a line is sent.

**Composed only when it changes, written through the existing budget.** The
signature is which text and one word summed from its figures; a line is
composed and sent (`FFV_DTEXT`) only when that changes, ONE line a frame and
only in a frame with `FFE_DLINEC` to spare, and the module draws only the
characters that differ from its copy of the line. In a LONG image (24) the
text is not looked at on any card. Priced: `ffe2.py --frames` has the
display at 7.2k / 20.5k / 42.5k clocks a frame on the VGA (mean / 95th /
worst; 6.8k / 19.8k / 43.1k with E4's ten columns), 6.4k / 20.4k / 46.8k on
the CGA and 7.5k / 23.6k / 38.7k on the Hercules. By the instruction count a
character drawn is about 330 clocks and one looked at 100 - not measured
apart.

## 30. The camera frames a display for a clip (E8)

*(Replaced by section 43, and the camera under it by section 49.)*

**What it did:** the camera followed the ball's place, and a held ball's
place is where it was caught. In the hole that is the HOLE framing, which
shows the upper display whole - by luck. A ball served after a lock sat in
the lane with the clip still running and the camera wherever it was.

**Now** (`ffe_display`'s first part; `ffe_camera`'s first lines):

- A clip an event asks for WAITS (`[ffe_clipw]`) while `[ffe_cliptg]` makes
  the line the camera frames the MIDDLE OF THE DISPLAY NEARER THE BALL. The
  camera's own rules then choose the framing that shows it, as they do for a
  ball - no new rule, and one compare a frame when no clip is about.
- The clip starts in the frame the camera RESTS on that framing (`[ffe_cam]`
  = `[ffe_goal]`), and `FFV_DSHOW` now answers the module's clip state, so
  when the clip ends the camera goes back.
- Back is not to where the ball was caught but to where it will NEXT APPEAR
  (`ffe_play`, the page's `moveCameraGoal`): a wormhole's other end, the
  plunger's lane for a ball lost or locked - the camera is there first.
- A wormhole's transit is 0.7 s: its clip starts at once, on whichever
  display the view has, and the camera leads to the exit instead.
- A ball that moves stops the clip, as before.

**Not solved then, and the table's:** the clips were 2 to 3 seconds and the holds
1.5 s (the hole) and 0.7 s (a wormhole). The holds are their clips' length since
section 42.

## 31. The Hercules's pose store, and the refusal exercised (E8)

*(Since 122 the ball is one claim, and the poses ride behind it.)*

**The store rides the ball's blur frames' claim** (section 23's plan): the
Hercules's poses are a band of their own that holds no line (`ART` #2), the
spine makes the blur frames' claim that much bigger and reads the band into
a segment over its tail (`OSAPI_SEG`, `SEG_SUB`: nothing adds to a segment),
and the link block carries the store's segment apart from the picture's
(`FFL_POSE`; on the CGA it is the second claim, as before).

| the Hercules's claims, bytes | before | now |
|---|---|---|
| the ball's blur frames | 30,208 | 60,752: 29,952 of frames, 29,766 of poses (the scoops with them), the read's cluster |
| the picture's second half | 65,536 (46 bytes free) | 36,864 (28KB free to 64KB) |
| free in the store's claim | 46 bytes | 4.7KB (worked out from the sizes, not read off the heap) |

The launch still holds 8 claims and about the same bytes; what changed is
that the next prop has room, and the picture's second claim has 28KB for
whatever is not a pose. `ffe2.py --played` on the Hercules after the move:
359 images at half refresh, every sprite in the pose the guest reports, none
wrong.

**The refusal, run for the first time** (`ffe7.py --only refuse`, MartyPC's
256KB 5150 with a CGA): Enter answers "Needs 310K of free memory: has  95K."
in the window and a toast; `ff_load` is never entered and int 13h's counts
are the same before and after; no claim is held and no part is fetched; a
second Enter answers the same; the window closes from its menu.

**And the window had not been showing any launch's answer.** Looked at, the
refusal's sentence was not there: since E6 `ff_paint` filled the load's bar
before the answer's line and the fill took DX, the line's place, so the
sentence was drawn far below the window and clipped (only the toast said
anything). The fill keeps DX now; the picture `build/flipper/e8-refused.png`
has the sentence in the window. `ffe7.py` reads the sentence's bytes and
takes that picture; it does not judge the pixels.

## 32. Scoops and the mood (E8)

**The scoops** (`scoop0`, `scoop1`; CGA and Hercules - the export says `vga:
none`). The record gives a STATE, not an event: sprung while the ball is
over that orbit's foot and going down, the test the model's damper makes.
That is a few steps, so the pose is held for a slingshot's frames from the
last of them (`FFJK_SCOOP`, `FFJD_C`: 6 frames at the export's 35) or nobody
would see it. The test is five instructions an image in `ffe_props` (about
120 clocks, not in a long image); the pose then counts down with the struck
props', so a ball fed costs no full walk. Class AMBIENT, the record's.

**The mood** is a prop that is no box (`FFJK_MOOD`, `FFJF_W` = 0): pose 1
while mode 3, Lights Out, runs.

- **VGA:** the table art's 64 DAC entries taken to 5/16 (`sim/ffui.js
  buildPalette`; the scale is the record's, the dim colours are made once at
  `FFV_INIT`), SIXTEEN A PALETTE WINDOW (`ffv_moodw`, 114 clocks a colour:
  1.8k a window for four windows, twice a mode), after the lamps and before
  the cycles and not in a long image. The display, the lamps and the cycles
  keep their colours: the lights that are left are the ones that matter.
- **CGA:** the plan's reduction was "a border flash or nothing". One
  register does better: the colour select's intensity bit (3D9h, 30h to
  20h) takes cyan, red and white to their dark halves for the whole glass.
  It is written in the sync after the pose is asked (`FFV_FLIP`), so the
  glass changes whole. An EGA running this module ignores the write.
- **Hercules:** nothing; the mode's lamp and the display say it.

## 33. Loading: the file's order (E8)

*(Section 93.2 merges them, and 102 has the file's order now.)*

**Merging two chunks' reads (section 20) was not done here, and is not a load
module's job:** every read is the spine's (`ff_read`), and a merged read
wants a buffer for two chunks' packed bytes. The claims are sized to one
chunk unpacked and a launch holds all eight, so it means reading a group
into the group's biggest claim and moving each chunk's packed bytes to the
top of its own before unpacking - about 60 ms a 30KB move against 220 ms a
call saved. Worked out per card: the VGA could merge the clips and the two
maps (2 calls), the ball with the first band (1) and two pairs of bands if
its band buffer grew from 49KB to 64KB (2): 5 of the 11 calls over the
floor. It is a change to the spine's load order and to the file's, and is
left for a pass of its own.

**What was done is the file's ORDER.** What every card reads (the clips, the
two maps) lay at the file's END and was read FIRST: a seek across the whole
file and back. It now follows the head, and each card's own chunks follow
that, so a launch's reads run forward.

| launch to the first frame, MartyPC, a 360KB floppy | VGA (floor) | CGA | Hercules |
|---|---|---|---|
| before (section 20) | 19.8 s, reads 13.6 s | 13.1 s, 7.4 s | 16.0 s, 9.1 s |
| now | 19.0 s, reads 12.6 s in 11 | 12.9 s, 7.6 s in 7 | 16.1 s, 9.3 s in 7 |

(The Hercules reads one chunk more than it did, its pose store.)

## 34. Measured with E8 in (2026-12-22)

MartyPC; half refresh, everything on; the VGA's figures are floors.

- **The model's trace** after the last change that could touch a step:
  20,000 steps a card, every one of the 17 values the same on all three.
- **The replayed frame** (`ffe2.py --frames`, 768 frames): late frames VGA 6,
  CGA 4, Hercules 7 (section 24: 5 or 6, 5, 5 to 7). What E8 added to every
  frame of play is about 0.5k clocks by the instruction count, not measured
  apart (the song wanted, the flippers' key test, the scoops' test, the
  camera's one compare); the display's words are not looked at in a long
  image, so they are not in the frames that are late.
- **The played game against the picture** (`ffe2.py --played`, 359 images a
  card, flippers worked every 20): none wrong on any card at half refresh,
  with 83, 233 and 225 of them judging a display with the new lines on it.
- **The scripted path** (`ffe1.py`): 239 images a rate a card and the fine
  scroll on the two ring cards, none wrong.
- **One run in three did not take the 2 key** between the two rates of
  `ffe2.py --frames` (the VGA's; section 18 saw the same once on the
  Hercules): the test engine was still holding from the replay. Not
  explained; the shipped engine has no such state.

## 35. kern_mega: what E7's and E8's far calls need (by reading; nothing run)

*(Two tables have run there since, on a VGA: section 9 has what has and what has not.)*

The engine calls INTO the spine (`FFL_KCB`, `FFL_SCS`, `FFL_SDS`: `ff_ksamp`; and
`FFL_SND`, the sound's output, `ff_sndcb`, the same way with the same two selectors: 118.12).
For that to work where every segment is a selector:

1. **`FFL_SCS` must be a CODE selector.** The spine stores its own `cs`
   while it runs `ff_load`, which is one. The same is not true the other way
   round and the parts standard already covers it (`op_cseg`).
2. **`FFL_SDS` is the spine's data selector**, loaded by the callee from BX;
   the engine reads the far pointer through DS, never through CS.
3. **They are valid for one launch.** The link block is written at every
   launch, after the last claim, and nothing claims inside a bracket, so
   neither the spine's region nor the carve can move under a stored value.
4. **`ff_ksamp` calls `OSAPI_KEY_MAP` from a far-called proc of the primary
   segment.** That is an ordinary API far call with DS = the spine's own; it
   is not the item in section 9 (the map written through the ENGINE's
   selector), which stands.
5. **`pushf` / `popf` round it** change nothing a protected-mode task may not
   change (IF is the kernel's to honour).
6. **The wait's guard is in PIT counts**, so a faster CPU and a dearer API
   call change how many rounds fit, not where the wait ends.

E8's own: `FFL_POSE` is an `OSAPI_SEG` `SEG_SUB` selector over the blur
claim's tail, asked for before the picture's claims (as the sound's are
asked for before the ball's); `OSAPI_FILE_READ_SEQ` and `OSAPI_DECOMP` then
write through it, which is section 9's item 4 in a new place. The mood's
port writes and the new verbs' arguments carry no segment.

(What stood open here, the CGA's start address written every refresh with the ball at
half, is section 67.)


## 36. The ball's planes as a stream, and a copy's rows as straight code (E9, VGA)

*(Section 89 replaces the stream and its reader, and what a copy's row is.)*

Section 24's list had "the ball's planes as a stream": every VGA compose
writes the frame's four planes into the compose buffer, 52 runs of a roll
frame (64 of a blur frame), and a run was an address read, an end test, an
add of the plane's base, a length, `REP MOVSB` and a jump back - about 100
clocks beside its bytes.

**The `BALL` chunk's run lists are a stream now** (`tools/fftable.py
vga_runs`; `FF_ABI` is 3). For each of a frame's four planes: a byte, the
runs that follow; then two bytes a run - its LENGTH, and the SKIP to its first
address from where the last run ended (from row 0's address 0 for the first; a
row is 80 addresses; a skip over 255 would be carried by runs of no length,
and none is). No address, no end mark. The pixel bytes are as they were, and
the roll frames still share one list. The chunk is 1,468 bytes smaller
unpacked (30,004 to 28,536).

**The reader is straight code** (`ffvga.asm ffv_planes`): `FFBV_MAXRUN` (20)
blocks of twelve bytes - load the pair, add the skip, `REP MOVSB` - entered
that many runs from its end, once a plane (`ffv_unrolled`'s way; nothing is
written through CS and nothing is generated). The tool refuses a frame with
more runs a plane than the reader has blocks; the build stops if a block is
not twelve bytes.

**A latch copy's rows are straight code too** (`ffv_lcopy`, `ffv_pcopy`: one
routine now, `FFV_UCOPY` = 64 rows of eight bytes, entered by the rows asked
for, more than 64 by going round; 32 since 60.8). A row's loop was its `REP MOVSB`, two adds,
a count and a jump back - 20 of its 50 clocks were the jump and the queue it
empties. Every copy on the VGA goes through it: the compose's three or four,
the ball's write, a pose's, the wheel's calibration.

**Measured** (`ffe2.py --frames`, half refresh, 768 frames; and a profile by
logged breakpoints on the routines' own labels, the same replay):

| the VGA's compose, clocks an image | before | now |
|---|---|---|
| mean / 95th / worst | 17.8k / 26.7k / 33.5k | **15.7k / 23.5k / 29.0k** |
| a plane of a roll frame (13 runs, 42 bytes) | about 2.4k | 1.73k |
| the ball's write, mean / 95th / worst | 3.5k / 6.7k / 18.9k | 3.2k / 6.1k / 15.2k (with section 38) |

At every refresh a frame's two composes are 30.0k (34.0k).

**What a compose is made of now** (the median one, 19.0k - the mean is
lower: an image the ball did not move in composes nothing): 2.4k to 3.8k
before the first copy (the box's place, the idle test, the union's bounds:
about a hundred instructions with memory operands, and the walk of the owed
sprites when there are any), the union's copy 2.4k to 3.1k, the old box's and
the new one's 1.5k to 1.8k each with 0.4k to 1.0k of set-up between them, the
planes 7.8k (the first carries 0.9k of set-up), 0.9k after. **A run is still
about 67 clocks**, not the 38 the instructions add up to: twelve code bytes
are 48 clocks of fetch on this machine.

**The next cut, measured and not built.** In the six dearest composes of the
replay the UNION's copy was 3.8k to 7.9k: a fast ball's two boxes still meet,
and their union is two or three boxes' area, copied in and copied out. The
boxes cannot be written apart while they meet (the overlap would be written
twice). What would do it: the new box composed alone - the glass under it,
with the part the old ball is on taken from the old box's save area - and the
old box's own strips beside the new one (two rectangles, usually) put back
from its save area; no address is written twice and no union is copied. By
the copies' sizes it is 3k to 5k of a strike's compose and 1k of its write,
and nothing in an image the ball crawls in. It is `ffv_v_ballc`'s `.n2`.

## 37. The faces' normals, kept (E9)

*(Section 92.3: a place a round of the wait, not one an image. Section 119.1: a table may have none.)*

*(Section 91: the hit reads an entry into registers and keeps its angle's cosine
and sine as well.)*

A flipper's face has a normal for each PLACE of the flipper and each side,
and nothing else changes it: the model works it out at every hit with four
multiplies (`Sim.flipper_hit`; `ffphys.inc ffp_fnorm` is those lines). The
port remembered the last one for each flipper, which a flipper at rest uses
and a flipper in its stroke does not.

**Now it is a table** (in the engine's own segment; since 85.3 in the table's room there,
`[ffp_ntb]` a flipper): eight bytes
a place - nx and ny for side 1, then for side -1 - for the places 0 to
`SWING` of each flipper, 163 + 163 + 206 of them today, 4,256 bytes of a
4,352-byte pool. `ffp_setup` shares the pool out by the table file's `SWING`s
and marks every entry 8000h, "not yet" (no 1.14 component is that); a flipper
the pool has no room for is worked out at every hit as before. **Every entry
is `ffp_fnorm`'s own answer**, from the angle the hit itself makes of the
place - so the table holds the model's values by construction, and
`tools/fftable.py` builds nothing. An entry is made the first time a strike
meets it, or by `ffp_nfill`: one place, both sides, in every image that is not
long, until all are there - 532 images, 15 to 21 seconds of a launch, about
1.7k clocks each by the instruction count.

Why not all at `FFE_INIT`: it was built that way first and 1,064 normals were
about 0.25 s of every launch (the launch's time less its reads and its
unpacking, before and after). Why not in the table file: 4KB more to read is
the same quarter of a second, four clusters of the disk, and the head has no
room for it.

**Measured** (`ffe2.py --cost`, 4,096 steps, the table full; clocks, mean):

| a step with a flipper struck | before (section 25) | now |
|---|---|---|
| VGA | 20.1k | **19.2k** |
| CGA | 21.1k | **20.3k** |

The step trace matches on all three cards (20,000 steps a card): entries met
both ways - made by the strike, and read.

**Cost:** 4,352 bytes of the carve on every card, the Hercules's too (93KB
free at the first frame there before; about 88KB now, reckoned).

## 38. A flipper's change of pose as rectangles (E9, VGA)

*(Section 89: the lists are behind the ball's chunk, for both tables, and have as many rectangles as pay.)*

Section 24's list had "a flipper's pose stored by its own columns". Looked at
on the poses themselves (`tools/fftable.py`, the VGA's boxes): a lower
flipper is a slanted bar in a box of 14 addresses by 42 lines. A change of
pose copied the lines either pose is on, the box wide - 420 to 590 addresses -
and the addresses in which the two poses DIFFER are 170 to 220.

**What was priced and not built.** Columns: a strip of the box by its own
lines loses - the bar is nearer level than upright, so strips of 1 to 5
addresses cost 1.1 to 2 times the whole lines (a row's fixed 33 clocks is
paid once a strip). Runs a line: the fewest addresses, but the copy's two
segment registers are both VRAM's, so a list of runs is read through DS
switched back and forth every row, and a row's block is 22 to 26 code bytes -
about 100 clocks of fetch against the 33 it replaces. It wins on a whole
stroke and loses on a step between neighbouring poses.

**What is built: rectangles.** For each pair of a flipper's poses
`tools/fftable.py change_rects` finds, by a search over every way of cutting
the box into bands of rows, the cheapest cover of the addresses that differ
by at most `FFJR_MAX` (3) bands, each as narrow as its own rows' columns, at
the copy's measured prices (150 clocks a rectangle, 33 a row, 17 an address).
It checks that every address that differs is in exactly one rectangle. The
VGA's `FLIP` chunk carries them after the sprites that meet (`FFJ_BYTESV`,
`FFJR_*`): a count of flippers, `NPOSE` x `NPOSE` words a flipper - where the
record of (the pose on the glass, the pose wanted) is - and the records, each
rectangle as it is copied: where in a pose's box, where on the glass, how
wide, how many rows. 1,048 bytes of the head; `ffv_pone` pays a flipper by
its pair's record, a prop the old way (a prop's box is small: priced, the
rectangles buy 0 to 0.5k there).

| a lower flipper's change, clocks by the copy's prices | the lines, the box wide | rectangles |
|---|---|---|
| to the next pose | 6.3k | 5.4k |
| two poses on | 6.9k | 6.1k |
| three | 8.0k | 6.8k |
| rest to up in one image | 11.5k | 8.6k (measured: 8.7k and 1.9k of set-up, against 11.9k and 1.5k) |

The upper flipper's are 5.9k to 8.6k against 4.4k to 5.7k.

**The glass must show ONE pose for a pair to mean anything**
(`[ffv_shown]`). It does not when a box of the ball's was patched to a pose
that was then replaced before it was paid (`ffv_ppatch` sets `[ffv_ptouch]`;
`ffv_posereq` then marks the flipper 0FFh): that change is paid the old way,
the box wide, as the first one after `FFV_SHOW` is.

**A flipper worked while out of the view costs nothing when the view comes
back** and it is where it was: the pair is (a pose, the same pose). Before,
the lines owed since it left were copied the box wide - 11.9k clocks, in the
frame the camera arrived at the flippers with the ball. Four of the five
dearest writes of the replay were that.

**The ring cards: not carried** *(they are now: section 90.3)*. A row of `ff6845.inc ffv_wlines` is about
110 clocks beside its bytes and a byte 13: the bytes are under two thirds of
a change, a rectangle's own start (a multiply, the bank, the store's line) is
about 600, and three rectangles save 1.3k to 1.6k of bytes for 1.2k of
starts. By the instruction count, not measured. What a ring card's change
wants is a cheaper row, which is `ffv_wlines`' own.

## 39. Loading: merged reads were built, measured and taken out (E9)

*(Section 93.1: what it did not see is why a call costs what it costs. Reads are merged again, and it pays.)*

Section 33's plan - a group of chunks in one `OSAPI_FILE_READ_SEQ`, into the
last one's claim, each unpacked from there into its own (`OSAPI_DECOMP` takes
a source in another segment, so nothing is moved) - was built: the clips and
the two maps in one read, and on the VGA two pairs of bands in a band buffer
made 64KB. Reads went 11 to 7 on the VGA, 7 to 5 on the CGA, 7 to 6 on the
Hercules.

**It saved nothing** (the same session, the same harness, HEAD against it;
MartyPC, a 360KB floppy):

| | HEAD | reads merged |
|---|---|---|
| VGA: launch to first frame / in reads / int 13h calls | 19.03 s / 12.60 s / 30 | 19.18 s / 12.49 s / 29 |
| CGA | 12.38 s / 7.01 s / 19 | 13.09 s / 7.22 s / 18 |
| Hercules | 15.52 s / 8.73 s / 20 | 15.99 s / 8.74 s / 20 |

Four reads fewer are ONE int 13h call fewer: `OSAPI_FILE_READ_SEQ` already
reads to a track's end, a chunk's end and the next one's start are in one
track more often than not, and the second call for that track waits for
nothing the first did not. Section 20's "0.22 s a call" was the calls
themselves; the seams between a launch's reads are not where they are. The
code is out of the tree (600 bytes of the spine and 16KB of the band buffer
for no time).

**What a launch's reads do move with** is where the file lies on the disk.
This round's package is one cluster longer; `EVENTHZN.FFT` follows
`FLIPPER.O88` on the floppy, so every chunk moved a cluster, and the second
collision map's 12 sectors now cross a track they did not: 0.42 s became
0.80 s (the CGA's and the Hercules's launches read it at that phase; the
VGA's does not lose it). Writing the table file FIRST on the game disk
(`tools/os88disk.py`'s argument order, in the Makefile) pins its tracks
whatever the package weighs. (Done: section 47.)

| launch to the first frame, as it is now | HEAD | now |
|---|---|---|
| VGA | 19.11 s, reads 12.60 s | 19.12 s, 12.61 s |
| CGA | 12.38 s, 7.01 s | 12.71 s, 7.41 s |
| Hercules | 15.53 s, 8.74 s | 15.93 s, 9.14 s |

**Kept from it:** the VGA's band buffer is given back when the table is in
VRAM (`ff_main`; a mem slot is legal in a bracket, SPEC.md 53.7, and a free
moves nothing): 48KB more free for the game's length, six claims held, not
seven.

## 40. Measured with E9 in (2026-12-22)

MartyPC; everything on; the VGA's figures are floors. One run each unless
said.

- **The model's trace:** 20,000 steps a card, every one of the 17 values the
  same on all three, after the last change.
- **The replayed frame** (`ffe2.py --frames`, 768 frames, half refresh): late
  frames VGA 6, CGA 5, Hercules 7 (section 34: 6, 4, 7; the VGA's runs of
  this round's builds were 6, 4, 7, 6, and HEAD's 5). The count has not
  moved: the frames that are late are four struck steps' frames, and what
  was cut from them is 3k to 4k of the 8k to 14k they were over by.
- **The VGA at every refresh**, which a faster machine will be given
  (section 17): 124 late of 768 (HEAD, the same day: 262). Composes 30.0k a
  frame (34.0k), the ball's writes 4.9k (5.2k).
- **The worst frame's parts, VGA** (the frames `--frames` lists as late; HEAD
  beside them): the model's steps 68k to 76k (65k to 77k: four strikes, the
  model's own arithmetic, 0.9k a struck step less where a stroke was under
  it), the compose 25k to 27k (28k to 33k), the ball's write with the pose
  copies 14k to 16k (13k to 18k), the sound 4k to 8k, the camera 3k, keys 2k:
  141k to 146k of work in a 136k frame (144k to 150k). Section 36's union is
  the next 3k to 5k; after it the strike is the model's.
- **The played game against the picture** (`ffe2.py --played`, 359 images a
  card, flippers worked every 20): 0 wrong at half refresh on all three in
  the last run, with 221, 205 and 195 images a sprite changed pose in and 18,
  18 and 17 of the 18 flipper poses seen. **The CGA's check is not always
  clean, and was not before this round:** in 3 of 11 runs of this round's builds and
  in 2 of 9 of HEAD's, one or two images had the right spinner (sprite 33, class
  FAST, world 272 to 291 by 341 to 347) in a pose the check does not allow -
  the module's own answer `[1, 1, 0, 0]` against a guest that asked 0, was 0,
  is 1. The CGA's module is HEAD's byte for byte but the ABI's number. It is
  the wheel's and the spinner's, not looked into here.
- **The scripted path** (`ffe1.py`): 239 images a rate a card and the fine
  scroll on the ring cards, none wrong. **`ffe7.py`:** 57 checks on the CGA,
  55 on the VGA, none failed.

**The 2 key between the two rates** (sections 18 and 34). Not found, and not
seen: 35 presses made as `ffe2.py --frames` makes them - 24 after short
replays, 11 after whole 768-frame replays with the same logged breakpoints
and the same pause the model's record takes - and the fourteen `--frames`
runs of this round, on three cards, lost none; before each of the 11 the test engine's `[ffe_tgo]`
was 0 and its frames were counting. The engine's side reads right: a key's
press is an edge in `ffe_keys`, which every frame that is not a test batch or
a hold runs first. So the harness no longer ends a run on it:
`ffe1.py Game.setting` presses up to three times and, for a press not taken,
prints the settings, the engine's frame count across the press, the test
engine's hold and CS:IP - and clears a hold that is still standing, since a
holding test engine takes no key at all. The next loss will say which it was.
`ffe2.py --frames` and `--cost` also wait for section 37's table to be full
before they time anything.

**Memory and the disk.**

| | HEAD | now |
|---|---|---|
| the engine part | 43,248 | 47,838 (the normals' 4,352; the rest 238) |
| the VGA's module | 14,038 | 15,596 (the copies' and the reader's straight code 752, its `FLIP` copy 512, the rest 294) |
| the spine | 10,024 | 10,044 |
| the CGA's, the Hercules's, the load module | 13,920, 15,254, 441 | the same |
| the carve, every card | | 4.6KB more |
| the VGA's ball claim | 31,028 | 29,560 |
| the VGA's band buffer at the first frame | 49,152 | given back |
| the head, of 20,480 | 18,590 | 19,638 |
| `EVENTHZN.FFT` | 286,543 bytes, 280 clusters | 286,543, 280 |
| `FLIPPER.O88` | 36,828 bytes, 36 clusters | 37,291, 37 |
| the 360KB game disk, of 354 clusters | 317 | 318 |

Free at the first frame, reckoned from those and section 23's table, not
read off the heap: VGA about 228KB (185KB), CGA 151KB (156KB), Hercules 88KB
(93KB). The pre-check's figures (`FF_NEEDKB_*`) stand: the carve is not in
them, and the VGA's module and ball claim moved against each other.

## 41. The engine part's split, planned (E9; nothing is moved)

*(It was not split so. What grew was a table's, and it went into the table's file: 84, 85. The
normals' table went into the table's room with it. The speed test, `ffe_speed`, is gone: 101.2.)*

The engine part is 47,838 bytes of the 64KB a part may be: 17,384 of code,
5,622 of tables and state, the normals' 4,352 and the table's head, 20,480.
**No `FF_TEST` code is in the shipped part**: every test routine is inside
`%ifdef FF_TEST` (the test build's part is 58KB). Seven bytes of test STATE
are (`ffe_tgo`, `ffe_tn`, `ffe_ti`, `ffe_tjk`: the harness reads the first in
either build).

Any part's code can work on the engine's data: a verb is entered with BX =
the callee's data segment (5.2), and the engine reads nothing through CS. So
a split moves CODE, and what it costs is the crossing: a far call, `retf`
and the verb's `push ds` / `mov ds, bx` / `pop ds` are about 100 clocks on
this machine with the segment's load, 60 more for a verb that goes through
`FF_VERB_IN` and a link word. The rule is the frame's: what an image runs
stays; what a launch, a key or a state's change runs may go.

| what | bytes | runs | where | the crossing |
|---|---|---|---|---|
| set-up: `ffp_setup`, `ffe_speed`, the events' reach and the first framing in `FFE_INIT` | about 1,400 | once a launch | the LOAD module, which is fetched and dropped inside a launch - so they leave memory, not only the part. They need the head and its inline chunks, which are in before the load module goes on every card; the Hercules's launch holds its eight claims by then, so they cannot be a part of their own | none in a frame |
| `ffe_wcalib` (222) | | the first image | stays: it times the glass, and the load module is gone on the ring cards | - |
| the scripted path: `ffe_path`, `ffe_pick`, `ffe_nextseg`, `ffe_place` | 412 | T and H, a development chunk's | a second engine part, in the carve | one an image, only while the path runs |
| the display's words: `ffe_display`'s lines, `ffe_dcomp`, `ffe_objective` | 928 | looked at once a frame, composed when a line changes | the second part, behind the signature test, which stays | one in a frame a line changes in |
| the rules: `ffp_rules_all` | 1,270 | a step with an event, a clock due or a flipper key pressed | the second part | one such step: 100 clocks in about 1k; a strike is an event a step, so 0.4k of the worst frame - the last to move |
| `ffe_newgame`, the pause's and the mood's branches | about 100 | a key | the second part | none in a frame |
| the step, the flippers' test, the move, the camera, the poses, the props' walk, the wheel, the lamps, the sound's events | about 13,000 | every image | stay | - |

The second part would be about 2,700 bytes of code and costs the carve
nothing (it holds the same bytes); the set-up's move gives 1,400 back. Both
together take the engine to about 43.7KB.

**The head is what fills the part**, and the first thing to move when the
part is short of room: 20,480 bytes the engine reads through DS at the
offsets the link block gives it. It cannot go to another segment without a
segment override on every read of the camera's record, the pole map and the
physics's constants - or the hot ones copied into the engine at `FFE_INIT`
(the constants and props already are: `ffq`, `ffo`) and the rest (the path,
the words, the music's and the effects' maps, `FLIP` after the modules have
copied it) read through ES by the routines that are moving out anyway. That
is the split that buys 10KB or more, and it is a pass of its own.

## 42. The play clocks stand in a hold; a new game forgets the old clock (E10)

**The model's rule** (`sim/ffsim.py rules`, 2026-12-22): on a step whose
state - as the rules find it, after the step's physics - is `ST_HOLE` or
`ST_WORM`, `mode_t`, `save_t` and `skill_t` lose nothing; `tilt_m` still
counts. The holds are their clips' length (`HOLE_HOLD` 3.0 s, `WORM_HOLD`
2.5 s; constants, read from the table file).

**In the engine the four clocks are owed, not counted** (`ffrules.inc`), and
the rule is three facts and no test in the usual step:

- **The capture's step** is an event's (`EV_HOLE`, `EV_WORM`), so it runs
  the rules in full. Every step owed before it is paid to all four; its own
  is paid to `tilt_m` alone (`ffp_rules_all`'s first lines: CX the play
  clocks' steps, DX the tilt's).
- **A hold's step** does not come through `ffp_rules` at all
  (`ffp_step.held`: the state after `ffp_held` is still the hole or a
  wormhole) but through `ffp_rules_hold`: `[ffp_tleft]` does not move, so
  nothing is owed to anybody, and `tilt_m` is counted as it goes. An event
  in a hold (a spinner still turning) or a flipper's press (the lanes' turn)
  runs the rules with nothing owed.
- **The release's step** is an event's too (`EV_EJECT`; `EV_SERVE` for a
  ball locked) and by then the state is `ST_PLAY`: it is the first step
  owed. A game cannot end in a hold: only a drain ends it.

So whoever reads a clock as "what is stored less what is owed" - the
display's seconds and its bar (`ffe_msecs`), the ball saver's lamp, the
skill shot's - reads one that stands still through a hold, with no change
to any of them. The usual step costs what it did; an event's step costs
four instructions more (the state's test); a hold's step is a compare and
a decrement.

**A new game** (`ffe_newgame`: R or Enter with the game over). The model's
step clock starts again from 0, and what the engine kept as "until step N"
of the old clock stood for thousands of steps: a lamp's flash (`[ffe_fl]` -
a bumper's lamp lit and a stand-up's dark until next struck, which is what
`sim/ffui.js` had and `web_check.js` found). Now: every flash off
(`[ffe_flon]`, `[ffe_flact]`), every struck prop's count spent
(`[ffe_pt]`), the message, the clip showing and the clip waiting forgotten
(the module is told to stop it), the event's own song forgotten, and the
props' walk made full, so every sprite's pose is judged against the reset
state - on the CGA and the Hercules the picture still holds the old
game's. Looked at and right as they were: the blink (`ffe_props` restarts
it from "far behind"), the wheel's queue (it ages in images), the message's
and the status page's clocks (frames), the keys' edges. **A new ball**
invalidates nothing: the clock runs on across it, and the model keeps
`spin_a`, the moon, the drops and the lanes.

**A spinner at rest hangs face on** (`ffe_spinp`: pose 0 while `spin_v` is
0; the record's rule since the table's ninth pass). The model keeps
`spin_a` where it stopped, and a vane left edge-on until next struck read
as a prop in the wrong state.

## 43. A clip is the model's clock's, and the camera frames a display by the owner's rule (E10)

`sim/CLIPS-RULE.md` is the rule, written from the page (`sim/ffui.js`) for
the engine to port; this section says where each part of it is. It
REPLACES section 30 and the clip's paragraphs of section 15: a clip no
longer waits for the camera, the camera no longer goes to a framing for it,
and the module's own clock is not used.

**Which clip** (`ffe_sfxev`, `ffe_clipreq`). Each event's clip is the
table's (`FFW_EV`); of two asked for in one step the one the rule's table
puts first is kept (`ffe_cliprk`, by `FFCL_*`: singular, jackpot, lock,
blackhol, wormhole, launch, tilt). With the state as that step left it: if
no ball moves it is to start and that step is its first; if one moves it is
dropped - but `tilt`, which waits for the drain.

**No ball moves** (`ffe_held`, the page's `ballHeld`): the state is not
`ST_PLAY`, or the ball lies at rest in the plunger lane by the model's own
test (the gate open, y > rest_y - `PL_REST`, |vy| < 64). The region and the
gate alone, which is what it was, stayed true while a plunged ball climbed
the lane.

**Start, stop, end** (`ffe_display`, once an image): a clip asked for is
started in the image of its step; one that waited starts when no ball
moves; a ball that moves stops it (the words show again); outside a timed
hold it ends when its last frame has had its twelfth of a second; in the
hole or a wormhole its last frame stays until the ball is let go. A
message's three seconds do not run while a clip shows.

**The frame shown is `floor((t - t0) x 12 / RATE)`**, the model's step
clock (`[ffe_clipt0]`, `[ffe_clipk]`). `FFV_DSHOW` takes in CX how many of
the clip's frames are to have been decoded and the module decodes on to
that (`ffvdisp.inc ffv_dfront`); `FFV_DCLIP` answers the clip's frames (0
when the card has not got it: the Hercules's `tilt`). `ffdmd.inc`'s own
clock (`fd_tick`) counted the calls made of it: a frame that made none - a
long image on the VGA - left the clip a frame behind a hold that is now
exactly its length. `tools/fftable.py` refuses a clip that is not twelve
frames a second.

**The camera** (`ffe_cliptgt`, the page's `clipTarget`; `ffe_camera`'s
first lines, its `moveCameraTo`). While a clip shows - or is about to, in
the image of its step - and the state is a timed hold:

- places: a wormhole's exit; the hole; for a lock the hole and the plunger,
  until a second of the hold is left, when the ordinary camera takes the
  view to the plunger's framing (and a held ball that is far is CHASED:
  `ffe_camera`'s `.g3`, the page's `moveCameraGoal`);
- **a display is shown with its frame** (the owner: at the dots' own edge
  the panel "looks cut off even though it isn't"): whole in view is
  `cam <= y0 - ART` and `cam + VIEW >= y1 + ART`. `FFP_DISP`, `FFP_DLINES`
  and `FFP_ART` are the card's record's - two new words, so `FF_ABI` is 4 -
  and `ART` is the rule's 6 lines on the VGA and the CGA and 12 on the
  Hercules (9.4 there; three whole scroll rows);
- a display whole in view and a place in view, `FFP_SHOW` inside: no move;
- else the nearest line that has a display whole in view and a place
  `FFP_KEEP` inside - `lo = max(top, y1 + ART - VIEW, p - VIEW + KEEP + 1)`,
  `hi = min(bottom, y0 - ART, p - KEEP)`, each brought to a whole scroll row
  - at the chase speed, the last step whatever is left, not against the
  camera's last move inside `FFPC_TURN`; the goal is that line.

In any other state (the plunger lane, a ball lost) the ordinary camera
holds the bottom framing. The rule holds nothing from image to image, and
is one compare an image when no clip shows.

**As the page's code has it, which is not quite the rule's table:** coming
UP to wormhole A's exit (line 119 here) the view stops at the first line
where the upper display is whole in view and the exit is `SHOW` inside,
because "a display already whole in view means no move" is asked every
image; the table's 92 (`hi`) is not reached unless a step lands on it, by
the page either. From there the ball comes out a few lines down the view
and the ordinary camera moves at once.

*(Section 49: it is ported, and this paragraph and the next are replaced.)*

**The ordinary camera is still the goal-and-framing one** (section 8.4).
The owner chose the page's DEAD ZONE camera on 2026-12-22
(`sim/CAMERA.md`); it is not ported - this round had no room to do it well
- and the clip's camera above does not depend on which of the two follows
the ball.

**The CGA's view going up** was held to 4 lines an image by the rule for a
ball near the new view's top (section 7). A held ball has no box for the
rows after the sync to race, so the rule is a drawn ball's only.

**The display's budget in a frame no ball moves in** (`ffe_display`,
`[ffe_dheld]`): a quarter of the card's reserve. The reserve is the compose,
the ball's write and the pose copies at their 95th centile, and none is
coming. Measured on the VGA with the ball at rest in the lane, where
`launch` plays and HOLD SPACE is read: the model's steps 36.6k clocks an
image (a ball lying on the plunger is a contact every step), 60k of the
frame idle, and the display given 2k - ten units, where a line of words is
120 (section 48). With the quarter it is given 212. In a hold the whole
reserve let the Hercules write 30% of a display an image, and a wormhole's
last frame was half written when its hold ended.

**Checked** (`tests/flipper/ffe7.py --only clips`, the table's own holds,
the model's own captures; the view brought to rest first by the camera's
own rules): the hole from its framing, the Gravity Shift jackpot from the
framing below, each wormhole, and a lock - 29 checks a card. On every card
the clip starts in the image of the capture; its last frame is on the glass
(decoded, no row of it waiting, a display in the view) before the ball is
let go; a display is whole in view on every image the camera stands; the
place the ball comes out is in view, `SHOW` inside, when it does; a
jackpot's clip stays on its last frame for the rest of the hold; for a lock
the view stands by the hole until a second is left, is on the plunger when
the ball is served, and `launch` then plays on the lower display to its end
and the words come back; the mode's clock, seconds and bar stand through a
hold. Section 47 has the counts.

## 44. The played check judges each prop on its own (E10)

Section 40's CGA mismatch - the right spinner (sprite 33, FAST) "in a pose
the check does not allow", one or two images in a run, some runs - is THE
CHECK's. `ffe2.py --played` allowed an image to show every prop as the
state before has it, or EVERY prop as the next image has it (the wheel
commits a refresh early). But the wheel takes its candidates a class at a
time: a spinner struck starts to turn and its lamp lights in the same
image; the spinner is FAST and is committed in that image's wait, the lamp
is SLOW and may wait two more. The glass then holds the spinner as the
next image has it and the lamp as this one does, which is neither of the
two pictures the check made - and the pixels that differ from the first are
the spinner's, which is how it was read as the spinner's fault. The module
agreed with the engine throughout (`[1, 1, 0, 0]`: the pose set and on the
glass). The check now tries each changed prop alone and keeps it where it
makes the capture righter; what is wrong after that is wrong. It prints how
many images needed it. The CGA is where it shows because a lamp is a pose
there and the wheel is busiest (61 commits in 768 frames against the
Hercules's 18); the VGA's lamps are the palette's.

## 45. The mood was owed as a lamp: the green hole (E10, VGA)

Seen in `build/flipper/e8-vga-jackpot.png`: the black hole's centre solid
green and a green frame round the display. Neither is art, and neither is
the jackpot's lamp (entries 182 and 183; the flash row's `80h | 43` is
masked before it indexes anything). **`FFV_SHOW` owed every sprite of no
width to the palette as a lamp, and the MOOD is one** (`FFJF_W` 0, `FFJF_H`
0FFFFh; its X and Y are a first colour and a count, 0 and 64): at the
first palette window `ffv_lamps` wrote DAC entries 0 and 64 from six bytes
of the `FLIP` chunk's head - entry 0 got (0, the chunk's length's low
byte, its high byte), green for this table. The hole's centre and the
displays' frames are index 0. It stood from the first frame until the
first Lights Out, whose end writes the table's 64 colours back, which is
why only some pictures had it. `FFV_SHOW` leaves the mood out now.

## 46. The strike's compose: the new box alone (E10, VGA)

*(Section 89: the glass under the old ball is not read; 118.2: the threshold is `ffv_ufar`.)*

Section 36's next cut, built. When the ball's old and new boxes meet and
their union is HALF A BOX MORE than the new box (by area, two byte
multiplies), `ffv_v_ballc` does not copy the union (`.split`):

- the old box's save area is brought to the new pose where a flipper
  changes under it (`ffv_ppatch`, as a restore does);
- the glass under the new box goes to the new box's save area, and the part
  of it the old ball is on is taken from the old box's save area instead
  (one small copy: the meeting of the two);
- that is patched, copied to the compose buffer, and the planes written;
- `FFV_BALLW`'s list is the new box and the old box's own strips beside it
  - above, left, right, below, each from the old box's save area - top one
  first. `ffv_w` holds five copies.

No address is written twice and no union is copied: three copies of a box,
the meeting and the strips, where the union's way is two of the union and
two of a box. Under the threshold the union stays (a ball that crawls: its
union is hardly more than a box, and one copy back beats a box and two
strips).

**The ring cards do not have this cut to make.** *(Section 90.4 is what their compose got.)* There a box is composed
in RAM from the picture and written to the ring once; nothing is copied
out of video memory and back, so the union is one write of its area, not
two copies of it. Written apart when they meet, the two boxes would save
the union's surplus once, in `rep movsw` at 18 clocks a byte, against a
second box's set-up: not built, not measured.

## 47. Measured with E10 in (2026-12-22)

MartyPC; everything on; the VGA's figures are floors. One run each, after
the last change, unless said. **The replayed game is not the one sections
24 to 40 replayed**: the model's holds are longer and its play clocks stop
in them, so the autoplayer's games run differently, and a count here is
not a like-for-like against a count there.

- **The model's trace** (`ffe2.py`, after the last change): 60,000 steps a
  card, every one of the 17 values the same on all three - with the holds
  three seconds long and the play clocks stopped in them (section 42).
- **The played game against the picture** (`ffe2.py --played`, 359 images a
  card, flippers worked every 20): 0 wrong at half refresh on all three,
  with 162, 278 and 259 images judging a display. Six more runs on the CGA
  with the check's new rule: 0 wrong in each, and two of the six had 2
  images that showed some props as the next image has them and others not
  (section 44's case, which was the "wrong spinner"). At every refresh,
  which does not ship: VGA 1 image wrong (8 pixels), Hercules 3 (the ball
  climbing the plunger's lane, up to 440 pixels; 89 retraces missed in that
  run) - seen, not looked into.
- **The replayed frame** (`ffe2.py --frames`, 768 frames, half refresh),
  retraces missed: VGA 9 and 6 (two runs; a third lost a batch of its
  script - 512 frames, the camera's log garbage - and is not counted), CGA
  7, Hercules 8. Sections 34 and 40 had 6, 4 or 5, and 7: the CGA's and one
  VGA run are over them. The late frames are four struck steps' frames, as
  before (the model's steps 53k to 77k, the compose 25k to 31k, the ball's
  write 12k to 16k on the VGA) and a few that waited a refresh too long
  with little work in them (idle 130k); none of the listed misses is a
  frame no ball moves in.
- **The VGA's compose** with section 46's cut: 12.0k to 14.2k / 22.7k /
  28.7k clocks an image (mean / 95th / worst; section 36: 15.7k / 23.5k /
  29.0k); the ball's write 2.6k to 3.1k / 6.0k to 7.6k / 16.9k to 18.0k.
  **The late count did not move:** a four-strike frame's compose is not a
  union's - the ball on a flipper hardly moves, and its 25k to 31k is the
  planes and the flipper's pose patched under the box.
- **Clips and the camera** (`ffe7.py --only clips`): 29 checks a card, none
  failed. Images of a clip shown with no display whole in view (its frame
  with it), worst case: VGA the hole 5, a wormhole 6, a lock 6 (the page:
  6, 7, 10, at the same 35 a second); Hercules 8, 7, 7 of 75, 62 and 75
  images; CGA 17, 21, 18 of 90, 75 and 90 - its view moves 8 lines an
  image (the ring's slack), a third of the VGA's chase.
- **The music by state, the DAC and a new game** (`ffe7.py`): 71 checks on
  the VGA (ten of them the DAC's entries 0 to 95 read at ten states), 63 on
  the CGA, 61 on the Hercules: none failed. **The words** (section 48): the
  dots and the glass right on all three; the starved part held rows back
  on 0, 0 and 3 images of 350 - less than it was written to, so it is not
  the proof of section 48 it was meant to be, and the rule stands on
  `fd_write`'s code.
- **The scripted path** (`ffe1.py`): 239 images a rate a card and the fine
  scroll on the ring cards, none wrong. **Launch to the first frame** with
  the table before the package on the disk: VGA 19.3 s (12.8 s in 11 reads), CGA 12.6 s (7.2 s in 7), Hercules 16.2 s
  (9.3 s in 7) - section 33 had 19.0, 12.9 and 16.1: the order moved
  nothing a launch can feel.

**Memory and the disk.**

| | section 40 | now |
|---|---|---|
| the engine part | 47,838 | 48,508 |
| the VGA's module | 15,596 | 16,310 |
| the CGA's, the Hercules's | 13,920, 15,254 | 14,158, 15,492 |
| the spine, the load module | 10,044, 441 | the same |
| `EVENTHZN.FFT` | 286,543 bytes, 280 clusters | 284,497, 278 |
| `FLIPPER.O88` | 37,291 bytes, 37 clusters | 38,604, 38 |
| the 360KB game disk, of 354 clusters | 318 | 317 |

No claim moved: the clips' blob is 1,317 bytes smaller unpacked (the
wormhole's six frames) inside the same claim.

## 48. A line of the display is written whole (E10)

*(Section 51: the bounded wait below never came back to 0, and the check below starved nothing; both are put right there.)*

**Seen** in the owner's screenshot from 86Box: under the score, `TAE' nOLE
IS OrEn` where THE HOLE IS OPEN belonged, with SHOOT THE HOLE clean under
it. Read dot by dot it is two texts: dot rows 10 and 11 of the line are
`BALL 1 LOCK 0 X1` - the status page, which takes turns with the objective
- and rows 12 to 14 are THE HOLE IS OPEN. No row was lost and nothing was
written wrong: **the display's writer gave a frame what it had room for, a
dot row or two, top down, and a line of words is five.** While frames have
room the mixture lasts an image or two. The ball in the picture lay on a
raised flipper, which is a strike every step: those frames give the display
nothing, and the line stood half written for as long as the ball was held.
The played check did not see it: it judges the glass against the canvas
only when no row is waiting.

**Now** (`ffdmd.inc fd_write` with `FD_GROUPS`; the tables are
`ffvdisp.inc`'s `ffv_dgs` and `ffv_dge`): the canvas's rows are in groups -
the score's seven, each line of words' five, every other row alone (rows:
section 107) - and **a group's dirty rows are written together or not at
all**. A group is taken only when what is left of the budget covers it (the
first of a call too: one row could go whatever it cost, a line is 30k
clocks on the VGA); one that does not fit waits whole, the groups after it
are still tried, and the next call begins at the first that waited. So
under a held ball the display keeps the OLD words, whole. **A wait is
bounded**: after half a second of calls that had some budget and wrote
nothing, the first waiting group goes whatever it costs - one frame may run
over. A frame with no budget at all is not a call and forces nothing. A
clip's rows go by the same groups.

What it costs: a line needs 120 units in one frame (7,680 PIT counts on the
VGA and the CGA, twice that on the Hercules, whose unit is 512 clocks). A
quiet frame of play has that; a frame with a strike has not, and the words
then change a frame or a few later than their first rows used to. The
quarter reserve of section 43 is what makes it fit where no ball moves.

**Checked** (`ffe7.py --only words`, every card): with the ball at rest in
the lane the words are changed five times while the reserve is raised until
a frame has room for less than a line, then for a unit, for a second each:
at every image each group's rows are all waiting or all written. A second
after the display catches up, every dot of the three lines is what the
words compose to (the module's own copy of each line, drawn by
`tools/ffdmd.py`'s fonts) and the glass is the canvas.

## 49. The camera is the owner's DEAD ZONE (E11)

The owner played five cameras in the browser build and chose this one
("what feels natural", not the least movement). `sim/CAMERA.md` is the
rule, written from `sim/ffui.js moveCamera` (its mode 1) and `moveCameraTo`;
`ffe_camera` is that rule ported line for line, and the goal-and-framing
camera of section 8.4 is out of the engine with every constant only it
used (the framings, `FAR`, `EDGE2`, `AGAINST`, the look-ahead). It REPLACES
section 8.4, the CGA's paragraphs of section 7, the Hercules's chase of
section 24 and the last paragraphs of section 43. The clip's camera
(`ffe_cliptgt`, section 43) is as it was and still runs first.

**The rule, in card lines** (`FFC_DESC`: `FFP_*`, and `FFPC_*` for the
speeds at each ball rate; `FF_ABI` is 5). Once an image:

1. a clip's camera first: the view goes to its line by THE MOVE and nothing
   else runs;
2. the line is the ball's - or, for a ball held, the line it will next
   appear on (`ffe_play`: a wormhole's exit; the plunger for a ball lost,
   or locked);
3. no ball in play: the nearest line that puts that line in the ZONE
   (`FFP_ZT` to `FFP_ZB`, the view's middle half), on a whole row and
   inside top..bottom, by THE MOVE - the card's top speed that way
   (`FFPC_UP`, `FFPC_DN`), the last step whatever is left, none against the
   camera's last move inside `FFPC_TURN` images;
4. a ball in play, in the zone: nothing;
5. outside it by d: nothing under the first speed; else the largest of the
   four speeds (`FFPC_S`) not over the ball's own, rounded up - one faster
   if the ball is faster than that - and then the next slower until it is
   not past the zone's edge;
6. within `FFP_NEAR` of the view's top or foot: the fourth speed toward it;
7. THE CHASE: a ball faster than `FFPC_FASTU` within `FFP_EDGEU` lines of
   the top (`FASTD`, `EDGED` of the foot): the top speed that way;
8. a step against the camera's last move inside TURN is dropped - unless 6
   or 7 made it and the ball goes that way faster than `FFPC_TV`;
9. kept inside top..bottom; a ball more than `FFP_CUT` lines outside the
   view was MOVED, and the view is centred on it.

And one thing the rule has not, which is the ring's (section 7): an upward
step past the slack with the ball within `FFP_TOPG` of the new view's top
is the slack's (`FFP_SLACK`).

**The ball's speed is the model's own, as the page reads it**: |vy| x the
image's steps x the card's lines a unit (`FFP_YK`), in 1/256 line an image.
The old camera used the lines the ball had moved, which lags a bounce by an
image; the scripted path has no model and still does. "Inside TURN" is
counted as the page counts it: `[ffe_since]` goes up once a call and is 0
at a move (the old test was one image longer).

**Each card's numbers** (`tools/fftable.py card_desc`, which says why at
each). A length is scaled to the card's lines; a speed to its lines AND its
frames (35, 30, 25 a second), in whole rows:

| | VGA (the rule's own) | CGA | Hercules |
|---|---|---|---|
| view, a row | 200 lines, 1 | **192 lines**, 2 | 312 lines, 4 |
| the zone | 50 to 150 | 48 to 144 | 78 to 234 |
| the screen's edge (`NEAR`) | 10 | 10 | 16 |
| the four speeds | 2, 4, 8, 16 | 2, 4, 8, 16 | 4, 8, 16, **28** |
| top speed up, down | 24, 24 | **16**, 24 | **28, 28** |
| the chase: a ball faster than | 16 | **12** rising; 16 falling | **24** |
| ...within this of the edge | 24 | **96** of the top; 24 of the foot | **156** (half the view) |
| a turn back: faster than (`TV`) | 4 | 4 | 8 |
| `TURN`, images | 12 | 10 | 9 |
| the cut | 40 lines out | none | none |
| at every refresh | 1, 2, 4, 8; 12 | 2, 2, 4, 8; 8 up, 12 down | 4, 4, 8, 16; 16 |

`TURN` is the rule's 12 frames as a time (0.34 s). At every refresh the
speeds are an image's - half - and `TURN` twice the images.

**The CGA shows 96 rows, 192 lines, centred in the mode's 200** (R6 = 96,
R7 = 110: what the Hercules's module already does with 78 rows of 87, and
`FFV_DONE` writes the mode's 100 and 112 back, because the three CGA modes
share their timings and whoever sets the next may not write them). The
ring is 8,192 bytes a bank and a row is 80: with 100 rows shown the slack
held 2 rows, two more went in after the sync, and the view moved 8 lines an
image. The model's ball is 23 lines an image at its fastest there and 17 to
19 off a flipper: at 8 lines an image its line was OUT OF THE VIEW on 1,585
of 32,515 images it was in play (the rule as `tests/flipper/ffcam.py` has
it, with a top speed of 8; starting the chase early took that to 1,338),
and at 12 with the chase begun from line 150 on 255. So four rows are
given up: the slack holds 6, the view gains 8 rows an image
going up (6 and the 2 after the sync, 4.2k clocks a row) - the rule's 16 -
and its chase, which cannot be had that way, is 16 begun early: a ball
rising faster than 12 lines an image in the view's upper half. Going down,
the rows the slack has no room for are the view's last and the beam is 60k
clocks from them: 12 rows, the rule's 24. **The owner played it and kept it**
(2026-12-22: "192 lines is fine"). The
picture is 4% shorter; the other ways found to keep the ball in view on
this card were a beam-timed write of rows between the last displayed line
and the sync (by the row's cost, 10 lines an image at most - not built,
and under 12 the ball still leaves the view) or blanking the view's foot
for a refresh while it chases (not built).

**The Hercules's top speed is 7 rows an image, 28 lines.** A row gained is
8.0k clocks (section 10), more when the picture is first brought up to date
for a sprite. The rule's 16 is 35 lines here, its chase 52, and the model's
fastest ball 43: no speed this card can pay for outruns the ball, so the
chase is the fourth speed begun early - a ball faster than 24 lines an
image in the half of the view it is heading out of. Eight rows were tried
first (section 50 has why they went).

**The cut is the VGA's alone.** A ring card would write its whole view (96
rows, 400k clocks; 78 rows, 620k): there a moved ball is gone after at the
fourth speed. Nothing in play moves a ball - a held ball's next place is
where the view already goes - and no run below made a cut.

**The fine scroll (S) has nothing to show now** (*at every refresh it has: 101.4*): every speed is whole rows
and the clip's lines are rows, so the view always stands on a row. The
module's R5 code and `ffe1.py`'s pass with it on are as they were.

**Checked.** `tests/flipper/ffcam.py` is the rule as a model, in card lines
from the same constants. `python3 tests/flipper/ffcam.py` runs it alone on
the model's autoplay (no emulator): 120,000 images a card over three
games' seeds - the ball's line out of the view on 0 images on the CGA and
the Hercules, and on the VGA 3 of 102,879 by 3 lines at most. THAT ONE IS
THE RULE'S OWN: a ball creeping up at under 4 lines a frame at the view's
top, inside TURN of a move down - step 8 drops the edge's step, and the
ball's centre is a few lines over the top until TURN is out. The page's
check (another robot) did not meet it; it is ported as written and
reported, not patched. `ffe2.py <card> --camera` replays a played game
through the guest's frame at half refresh, reads back what the guest's
camera was given on each image (the test build logs it: `ffe_tlogcam`) and
gives the model the same:

| 6,144 images a card | VGA | CGA | Hercules |
|---|---|---|---|
| the guest's top line is not the rule's | 0 | 0 | 0 |
| images with a clip's camera | 665 | 1,245 | 425 |
| a ball in play | 5,391 | 4,014 | 3,929 |
| ...its line out of the view | 2 (4 lines; the rule's, above) | 0 | 0 |
| the view moved | 2,350 | 2,243 | 1,772 |
| turned back inside TURN by step 8's exception | 27 | 16 | 24 |
| ...against the rule | 0 | 0 | 0 |
| moves over the card's top speed; cuts | 0; 0 | 0; 0 | 0; 0 |

The clip's camera hands over with no jump and no turn: the 2,335 images
with a clip's line are in those rows, and THE MOVE and the ball's steps
share `[ffe_cdir]` and `[ffe_since]`.

**The CGA's clip camera** (section 47 had 17, 21 and 18 images of a clip
with no display whole in view, of 90, 75 and 90): 6, 9 and 6 now, beside
the Hercules's 5, 8, 8 and the VGA's 4, 6, 6 (`ffe7.py --only clips`, 29
checks a card, none failed). Nothing was done for a held ball apart: the
slack is what limited the step, for any ball.

## 50. The late frames (E11)

Section 47 had 9 and 6 late frames of 768 on the VGA, 7 on the CGA and 8 on
the Hercules and did not know what the idle ones were. `ffe2.py --frames`
now lists a frame as late when its PRESENT came more than 2.5 refreshes
after the one before (what `[ffe_miss]` counts; it listed frames whose
start-to-start was long, which a long write after the present makes of a
frame that was on time), with what the frame before did after its own
present, and how the frame was paced: the clocks from the present to the
look that decides whether the first rise has passed, and both waits.

**What was found, and cut:**

- **The idle ones were two things.** Three a run were THE TEST'S: the
  first image after a script's hold was reckoned from a present seconds
  old (a count that had wrapped). A hold keeps the frame's clock now
  (`ffe_v_frame`'s `.thold`, the test build only), so every count below is
  the engine's. The rest were THE ENGINE'S, and a real fault
  (`ffe_vrmid`): the clock's base is the last present's sample, and a
  present found late - an interrupt's handler across the retrace's start -
  puts the next rise that much before a refresh of the base. A frame whose
  work ended in that stretch was told "not passed" with the card already
  in the retrace; `ffe_vr` waited that one out as "already begun" and took
  the next for the first. Measured: waits of 69k and 60k clocks in a VGA
  frame with 60k of work (the ball at rest on the plunger ends its work
  there frame after frame), 94k and 93k on the Hercules. Now a retrace
  already begun at the first wait IS the first rise, when half a refresh
  has gone since the present (so it is not the present's own on a machine
  that does a frame inside one).
- **A clip's frame was in nobody's budget** (`ffe_display`): `FFV_DSHOW`
  decodes a due frame before it writes, the budget was reckoned before the
  decode, and the frame ran 6k to 13k over (display 46k on the CGA, 58k on
  the VGA, with no ball moving). The module is asked for the frame alone
  first - a budget of nothing writes nothing - and the clock looked at
  after.
- **Every group that did not fit went "all the same"** from half a second
  into a game: `fd_write`'s count of hungry calls never came back to 0
  (section 51). A line of words is 30k clocks on the VGA.
- **The Hercules's eight rows.** With the rule's fourth speed at 32 lines
  every late frame of a run (10 to 12 of 768) had rows of 58k to 92k and
  the frame before's lines to the glass of 11k to 53k after its present,
  and nine of twelve were late by under 6k. Built and taken out: a step
  held to 6 rows in an image a flipper moved in, and the one after - it
  met 28 of 512 top-speed steps and the count did not move (the lines owed
  are props' and the display's as often as a flipper's). What is in: 7
  rows, the chase begun earlier (section 49).

**Measured after the last change** (MartyPC; half refresh, everything on,
768 frames; the VGA's figures are floors; the same replayed game as
section 47's):

| | late | what they are |
|---|---|---|
| VGA | **4** (3 and 5 in two runs while the cuts went in) | four struck steps: the model's steps 62k to 78k, the compose 27k to 29k, the frame before's write 12k to 20k and its sound 5k to 14k |
| CGA | **5** (4 and 4 in the two runs before) | four struck steps: 61k to 88k, the compose 26k to 38k, the frame before's write 6k to 42k |
| Hercules | **8** (5 in the run before section 52's change to the write's order, which moves no row) | the view's 7 rows, 56k to 92k, with the frame before's lines to the glass 24k to 50k |

Over 6,144 frames of the same game (`--camera`): VGA 39 (0.63%), CGA 24
(0.39%), Hercules 49 (0.80%); before these cuts, with the camera in, 61,
42 and 75. The count moves by a few from run to run of one build (the
Hercules's 5 and 8): the harness's keys and stops are not on the guest's
clock. The engine before this round, run today on the Hercules by the
same script: 8, one of them the test's. **Not cut**: the
four struck steps (section 24's list stands) and, on the Hercules, a row's
8k and three flippers' lines.

The worst frame, part by part (half refresh; clocks, mean / 95th / worst):
VGA - the model's steps 20.6k / 36.4k / 78.7k, the camera and the poses
6.2k / 18.4k / 30.1k, the display 9.2k / 36.7k / 79.5k, the compose 14.1k
/ 22.6k / 30.5k, the ball's write 3.1k / 8.1k / 20.0k, the sound 4.8k /
13.2k / 16.0k, of 136.2k. Hercules - the steps 23.0k / 38.7k / 83.5k, the
camera and the poses 7.7k / 19.0k / 29.9k, the rows 18.4k / 64.1k / 88.8k,
the display 9.3k / 33.2k / 58.4k, the compose 17.2k / 28.1k / 48.7k, the
ball's write with the sprites' lines 13.1k / 39.4k / 60.7k, the sound 6.5k
/ 13.6k / 20.3k, of 187.7k. CGA - the steps 22.0k / 36.4k / 88.2k, the
camera and the poses 7.6k / 19.7k / 34.1k, the rows before the wait 8.4k /
27.8k / 60.5k and after the sync 0.9k / 8.0k / 10.8k, the display 7.8k /
27.1k / 50.5k, the compose 12.6k / 24.1k / 38.3k, the ball's write with
the sprites' lines 8.7k / 27.3k / 46.9k, the sound 4.6k / 12.2k / 16.6k,
of 159.3k. (A display of 50k to 79k in a frame is one no ball moves in,
which has the room. The CGA's worst rows before a wait, 60k, are more than
its six rows' 25k: not looked into - the picture brought up to date for
sprites, `ffv_fresh`, is in that span.)

## 51. The display's bounded wait, and a test that starves it (E11)

**`fd_write`'s hungry count never came back to 0** (`ffdmd.inc`, with
`FD_GROUPS`). Its last lines were `sub al, [fd_nd]` / `xor ah, ah` / `jz
.hungry`: the XOR set the zero flag, so EVERY call counted as one that
wrote nothing and `[fd_starve]` only rose. Half a second into a game it
was past `[fd_gfps] / 2` for good, and from then on the first group of
every call that did not fit went "whatever it costs" - section 48's rule
held for half a second a game, and a frame with room for a row was given a
line (30k clocks on the VGA). It is `mov ah, 0` now. This is why section
47's starved phase "held rows back on 0, 0 and 3 images of 350".

**The check bites now** (`ffe7.py --only words`). The ball is cradled on a
raised flipper, as in the owner's screenshot: the left flipper is held up
and the ball put where the MODEL comes to rest on it (the host runs
`ffsim` for 1,200 steps with the key down; the guest's ball is then within
two units of it). The objective is changed five times (the lock's, the
hole's, the ramp's) and the status page made to take its turn, with the
reserve lowered so that a frame of the cradle has room for a row or two
and not a line. On EVERY image each group's lines ON THE GLASS - the
emulator's finished frame, not the module's flags - are the lines of ONE
of the canvases the module has held. A group being written can be caught
part way down by the one refresh it is written in; a group that is a
mixture on two images running, or while rows of it still wait, fails.

| 240 images a card | VGA | CGA | Hercules |
|---|---|---|---|
| the display given less than a line | 39 | 240 | 240 |
| rows waiting | 42 | 167 | 231 |
| texts shown | 11 | 10 | 10 |
| a line part written | 0 | 0 | 0 |
| caught in its own refresh | 10 | 0 | 0 |

(The VGA's cradle leaves a frame more room - its figures are floors.)
**Broken on purpose, once**: with `%define FD_GROUPS` taken out of
`ffvdisp.inc` the CGA's run failed - "rows of it waiting and rows written"
from the second image, a mixture on the glass with rows waiting, 72
captures - and passed again with it back. Before the fix above the same
run had rows waiting on 1 image of 240.

## 52. The ball before sprites that begin below it (E11, CGA and Hercules)

**Found** at every refresh (section 47's "ball climbing the plunger's
lane, up to 440 pixels"): `FFV_BALLW` wrote everything owed to the glass
before the ball's box, because the box holds their new lines under it
where they meet. Three flippers' lines are 26k to 48k clocks on the
Hercules, the beam reaches line 124 of the view 41k after the sync, and a
ball above the flippers was written behind the beam: the old ball stood a
refresh under the new view. At half refresh the second refresh puts it
right and no check sees it; a player does, as the ball a refresh behind
whenever the flippers move.

**Now** (`ff6845.inc ffv_clear`): when EVERYTHING owed - each sprite's
box, the display's rows - begins below the ball's boxes, the ball goes
first, as the beam comes to it. Anything owed that has a line in a box or
begins above it goes first, as before.

**At every refresh** (the setting for faster machines; `ffe2.py --played`,
359 images): the Hercules had 2 or 3 wrong images, all the ball's box in
the lane; after this 0, and in the last run 1 image with 1 pixel of a
sprite at the view's top (92 retraces missed in that run). The CGA 0. The
VGA 0 in the last run and 1 or 2 in two earlier runs of this round's
engine: a sprite's lines in the view's top 8 lines (66 pixels) and the
ball's box (127) in frames that were late (156 to 166 retraces missed of
359 - the 8088 does not hold this setting). Those are writes behind the
beam in late frames, and the VGA's module is not changed.

## 53. Measured with E11 in (2026-12-22)

MartyPC; everything on; the VGA's figures are floors; one run each after
the last change to what the run reads, unless said.

- **The model's trace** (`ffe2.py`): 60,000 steps a card, every one of the
  17 values the same on all three.
- **The camera** (`ffe2.py --camera`): section 49's table.
- **The played game against the picture** (`ffe2.py --played`, 359 images
  a rate a card): 0 wrong at half refresh on all three (2, 5 and 23
  retraces missed with all three flippers worked every 20 images; the
  engine before this round missed 31 on the Hercules in the same check).
  Every refresh: section 52.
- **The scripted path** (`ffe1.py`): 239 images a rate a card and the fine
  scroll on the ring cards, none wrong; no retrace missed. Launch to the
  first frame 19.3 s, 12.5 s and 16.2 s, as section 47.
- **Late frames**: section 50. **Clips**: 29 checks a card, none failed;
  section 49 has the CGA's images. **Music, the DAC, a new game**
  (`ffe7.py`): 71, 63 and 61 checks, none failed. **The words**: section
  51.

| | section 47 | now |
|---|---|---|
| the engine part | 48,508 | 48,512 |
| the VGA's module | 16,310 | the same |
| the CGA's, the Hercules's | 14,158, 15,492 | 14,290, 15,598 |
| the spine, the load module | 10,044, 441 | the same |
| `EVENTHZN.FFT` | 284,497 bytes, 278 clusters | the same |
| `FLIPPER.O88` | 38,604 bytes, 38 clusters | 38,747, 38 |
| the 360KB game disk, of 354 clusters | 317 | 317 |

No claim moved. The card's record is 98 bytes (94).

## 54. What runs on a clock never stops (E12)

The owner, playing the VGA: *"The palette swap animation is pausing
sometimes for 1/3rd to 1/2 a second - usually when I'm at the top of the
screen and hitting the bumpers up there... it 'freezes up' the whole
table."* `tests/flipper/ffe8.py` is the measurement, and now the check: a
played game replayed through the real frame, then a ball cradled on a raised
flipper, the guest stopped at the end of every image and the glass read -
each cycle's place (the module's, and the DAC's own entry at the cycle's
base, which must agree), the lamps whose colours are owed, each sprite's
pose on the glass against the pose worked out for it, the blink against the
step clock, and every call of the sound's frame.

**Measured before** (MartyPC; the VGA; a frame is 28.5 ms; two runs):

| | the replayed game, 768 images | the cradle, 96 images |
|---|---|---|
| a cycle's longest wait (it is due every 3 images, the sixth every 6) | **17 to 26 images, 483 to 742 ms** | 7 to 19 images, 200 to 543 ms |
| steps the time asked for and the cycle did not make | 4 to 10 of each cycle's 124 to 253 | **6 to 17 of 13 to 32** |
| a lamp's colours owed to the DAC, images running | 13, 14 | 0 |
| the blink's longest turn (23 steps is on time; 30 is an image late) | 32 steps | 32, 36 |

The stall is one stretch: images 180 to 200, the ball going round the top
arch after its launch, at lines 10 to 35 of a view standing at line 0.
CGA: the blink's longest turn 28 steps (20 is on time, 27 an image late),
nothing else. Hercules: nothing.

**The cause is three holds that each say "the next window" and get none.**

1. **A box at the view's top** (`FFR_ROW0`: the ball's box, or a sprite
   due, within 24 lines of it) is written first, to lead the beam, and the
   palette was held whole for "the next window" - the first rise of the two
   an image has. A played image's work ends 66k to 104k clocks after its
   present and that rise is at 68k: **the window is behind it on every
   image**. So for as long as the ball stayed at the top of the screen - the
   top lanes and the arch, or a ball outrunning the camera upward - no cycle
   stepped and no lamp changed colour.
2. **A long image** held the cycles for the next window; a ball cradled on
   a flipper is a strike every step and every other image is long, so the
   cycles lost a fifth to a half of their steps for as long as it was held.
3. **The cycles were counted in images**: a cycle due twice while held had
   one bit to say so, and an image that took three refreshes still counted
   one. Every hold and every late frame slowed the animation for good.

The props' walk had the same shape (a long image skipped it, and the next
long image skipped it again): that is the blink's late turns, on all three
cards. So had the display's words on the VGA, the pole's turn and the
Shifts' sample: everything section 24 lets "wait an image".

**What changed.**

- **A cycle is TIME's** (`ffvga.asm`). `[ffv_now]` is a clock in refreshes;
  `FFV_PAL`'s tick is told in CL how many have gone since the last one
  (`ffeng.asm ffe_palt`: this present's rise against the last frame's, the
  pair `ffe_period` keeps, to the nearest refresh - 2 on time, 3 for a late
  frame, 6 at most); each cycle has the time its next step is due
  (`[ffv_cnext]`, set from the table's spread) and is stepped once for every
  period that is behind the clock. A rotation by two places is the same DAC
  writes as a rotation by one, so catching up costs nothing.
- **A step waits one window at most.** A cycle due since this tick may
  still wait - for the window's budget, or because the image is long
  (`FFVP_LONG`) - but one that was due at an earlier tick goes first,
  whatever is asked and whatever the budget has left.
- **At the view's top the palette follows the box in the same window**
  (`ffe_v_frame`): `FFV_BALLW`, then `FFV_PAL`, interrupts still off.
- **The owed lamps are a list** (`ffv_ll`, `ffv_lowe`). `ffv_lamps` walked
  every sprite's flag: 6k clocks of each window a lamp changed in, where the
  window is 7.4k - so the palette ran into the picture on 120 images of 768
  before any of this, and the ball's box was written that much later.
- **The blink has its own look in a long image** (`ffe_props`,
  `[ffe_lonly]`): a turn that was due an image ago is made, with the wanted
  shot's lamps as the last walk listed them, and nothing else is looked at.
- **No more than three images running are called long** (`ffe_play`,
  `FFE_LMAX`, `[ffe_lrun]`): the fourth is not, whatever its steps took. So
  what section 24 puts off and no clock drives - the props' walk, the pole's
  turn, the VGA display's look, the Shifts' sample - waits three images at
  most and not for ever; and a full walk that late frames have put off three
  images running is made in the fourth (`[ffe_wput]`).

`FF_ABI` is 6: `FFV_PAL` takes a register it did not.

**The first build of this starved the VGA's display, and `ffe7.py --only
words` said so.** With the cycles no longer skipped, every image of the
cradle was long on the VGA (100 of 100; 48 of 99 before - a long image had
been leaving the next one room by what it skipped, which is all that had
kept them apart), and the VGA's display, which a long image does not look
at, was looked at on none: one text in 240 images. That is the owner's
fault with another face, and it is what the run's bound is for. (It also
says what a VGA slower than MartyPC's does to the tree before: there every
image of a cradle is long without any help, and nothing section 24 puts off
ever happens.) **Why three and not one:** with "the image after a long one
is never long" the played check's stress - all three flippers worked every
20 images - missed 13 and 28 retraces of 359 on the CGA and the Hercules,
where the tree before misses 5 and 21: every second long image was doing a
whole image's deferred work. The clocks do not need it (the cycles and the
blink are brought up to time on their own), and what is left can wait a
tenth of a second.

**`ffe7.py`'s words check had a blind spot, found the same way.** It holds
every line on the glass to "one of the canvases the module has held", and
it did not record the canvases held during the 24 images in which it
measures the room. The status page takes its turn four seconds after the
words last changed - about then - and the engine counts those seconds in
images that are not long, so which image it falls in moves with anything
that changes which images are long. When it fell inside the 24 a line of it
stood on the glass at the first judged image, whole, and was called a
mixture: three failures at the first change, on the CGA with one build and
on the Hercules with the next, 18 to 20 "captures". The 24 are recorded
now; all three cards pass, with 0 to 3 captures.

**Measured after** (the same check, all three cards, two runs of the last
build): all 52 lines hold. A cycle's longest wait is 4 images (114 to 145
ms) and the sixth's 7 (199 to 215 ms) - its period and one image, in the
replay and in the cradle - and no step the time asked for is missing; no
lamp's colours
are owed for two images running; the blink's longest turn is 28 steps on the
VGA, 24 on the CGA, 20 on the Hercules; a sprite in the view is behind its
pose 1, 2 and 4 images at most for FAST, SLOW and AMBIENT, which is each
class's own wait. The check run on the tree before the change says NO 28
times of the 52.

**The sound was never the fault.** `fs_frame` is called once for every
frame presented - 765 of 765 in the replay and every one of the cradle's, on
each card - and its clock is the period it is handed, so a late frame's
sub-ticks are made up at the next call. The longest gap between two calls
is a late frame's three refreshes: 203k to 211k clocks (43 to 44 ms) on the
VGA, 267k (56 ms) on the CGA, 310k to 322k (65 to 68 ms) on the Hercules.

**What it costs, and what was given up.**

| VGA, clocks a frame (`ffe2.py --frames`) | before | after |
|---|---|---|
| the palette: mean / 95th / worst | 4,282 / 10,126 / 13,871 | 3,980 / 5,453 / 7,981 |
| images whose palette ended after the blank (7.4k clocks from the rise) | 120 of 768 | 39 of 768 |

A window with cycles alone is about 500 clocks dearer than it was (the scan
of six times, the step's own arithmetic) and a window with a lamp 6k
cheaper. **Given up: in an image with a box at the view's top - 36 of
768 - the palette's writes come after the box's, so they end 8.5k to 12.4k
clocks after the rise in 28 of them (the beam on the view's first 4 to 16
lines), and 15k to 25k in the eight where a flipper's copy led (line 58 at
the worst).** A cycle's or a lamp's colour that changes there shows a
refresh late on the lines above the beam, which nobody will see; a DAC that
sparkles when it is written mid-scan will sparkle there. Before, those images wrote no palette
at all, which is the fault. The palette first would put that risk on the
ball instead (a torn box at the view's top on a card whose memory is slower
than MartyPC's), and was not taken.

**Late frames** (`ffe2.py --frames`, half refresh, 768 frames, the tree
before run three times and the last build twice): VGA 4, 4, 3 before and 4,
4 after; CGA 4, 5, 5 and 4, 4; Hercules 7, 8, 5 and 8, 8. No change is
shown. The played check's stress (`--played`, 359 images, flippers every
20): 2, 5 and 21 retraces missed before, 2, 6 and 22 after, none wrong.

| | section 53 | now |
|---|---|---|
| the engine part | 48,512 | 48,646 |
| the VGA's module | 16,310 | 16,536 |
| the CGA's, the Hercules's, the spine, the load module | | the same |
| `FLIPPER.O88` | 38,747 bytes, 38 clusters | 38,987, **39** |
| the 360KB game disk, of 354 clusters | 317 | 318 |

Not done then: nothing here was run on a real VGA or in 86Box, where the owner
saw it (86Box's machines are 97.7); MartyPC's plain VGA, which this was on, charges no wait states, so there a played image's work
ends later still and the first rise is further behind it. The CGA and the
Hercules have no palette; their share of this is the walk. (The display's
status page took its turn by a count of images that are not long
until section 55.) (The occlusion study's prototype stood
here behind a define, `FF_OCC`; section 60 is what was built from it, and
the define is gone.)

## 55. Both displays say what the game wants (E13)

The owner, playing the VGA in 86Box: *"After showing a video, they don't
clear their last state, so the last frame of the video keeps showing... The
displays also don't go back to their correct state, if there has not been a
change to them - it will draw a line and nothing else. Or it will draw 'Time
Dilation' and 'The hole is open' and then stay that way the entire Time
Dilation mode time. The upper/lower displays often are out of sync."*

**The check came first** (`tests/flipper/ffe9.py`). A MODEL on the host says
what the canvas must hold for the game's state at the end of an image - the
score's line, the rule, the two lines of words with their figures, the
mode's bar, or the clip's frame by the model's step clock - from the words
`tools/fftable.py` holds, the clips' own blob through `tools/ffdmd.py`'s
reference decoder, and `sim/RULES.md`'s table of objectives. It reads
nothing of the display's own book-keeping. A game is played through the real
frame (the TEST engine, a key byte an image, the flippers by the model's
autoplayer): the ball served and `launch` left to end by itself; plunged and
played; into each wormhole (a clip that does not end dark, the view going
from one display to the other); a mode started in the hole and played for
its whole twenty seconds, its end said, the objective back; a ball saved,
served, and the plunger pulled ten images into `launch`; a pause. At the end
of every image the emulator's finished frame is read, and each display's own
bytes (the VGA's planes; the picture on the others) - in view or not.

**What must hold.** Each band of the canvas (the score, the rule, each line
of words, the bar, the rows between) on the glass is the model's canvas as
it is now or was at some image of the last SECOND - the time the display has
to catch up: 35, 30 and 25 images. A band caught in the one refresh it is
written in - right in the display's own bytes, right on the image before
and the image after - is counted apart. The display that is not in view is
judged a dot row at a time (nobody sees a line of it half made) and may hold
the words while a clip shows on the other.

| images of the scripted game with a band that is none of those | VGA | CGA | Hercules |
|---|---|---|---|
| **before** (the tree at b9fa6483b) | **765 of 1,928**, the longest run 3.6 s | **134 of 1,735**, 1.1 s | **528 of 1,466**, 3.2 s |
| ...of them in the mode's twenty seconds (its two lines, its bar) | 322 of 583 | 32 of 517 | 149 of 452 |
| ...the view came to the other display and it was not the model's | 8 times of 15, for 31 to 126 images | 8 of 16, 2 to 32 | 7 of 14, 5 to 61 |
| ...the display out of view behind the model, images | 1,494 and 975 | 952 and 867 | 1,094 and 484 |
| **now** | **0** | **0** | **4** (one arrival: below) |
| ...the view came to the other display and it was not the model's | 0 of 15 | 0 of 16 | 0 of 14 |
| ...the display out of view behind, images (the longest run) | 1 and 5 (5) | 1 and 1 (1) | 2 and 5 (5) |

(MartyPC; the VGA's frames are FLOORS, so its "before" is the least the
owner's machine does.) Every miss of the tree before is put down by the
check to ROWS WAITING IN THE MODULE (1,604 of 1,665 band-images on the VGA)
or a line the engine had not sent (58): none to a row the book-keeping
called written.

**The cause is the budget, and it is one cause for all three faults.** The
engine's signatures, the module's copies of its lines, its spans and the
glass agree; what they agree on is that the rows are OWED. Nothing pays
them:

1. **A frame of play gives the display less than one line.** The budget was
   read off the clock before the compose, less a reserve for everything
   still to come at its 95th centile (17,500 PIT counts on the VGA: 70k of a
   136k frame). Measured: 60 to 100 units on the VGA in play, where a line of
   words is 120 and the score 161 - and a line goes whole or not at all
   (section 48). The frame then idles a mean 57k to 77k clocks at its wait.
2. **So every line waits for `fd_write`'s bound** - half a second of calls
   that wrote nothing, then ONE group whatever it costs - and a display that
   owes everything (the words after a clip; the display the view comes to:
   nine groups) is paid a line every half second: "a line and nothing else".
3. **The bound is counted in calls that had SOME budget.** A frame with none
   is not a call. On a machine slower than MartyPC's VGA a frame of play has
   none, so nothing is ever written until the ball is held: the clip's last
   frame stands, and TIME DILATION over THE HOLE IS OPEN - the message's first
   line sent in a frame that had the room, its second never - stands for the
   mode.
4. **The other display was not written at all** until the view reached it,
   and then repainted by the same budget, in view.

**What changed.**

- **The display's time is the frame's own idle time** (`ffeng.asm ffe_dlate`,
  the verb `FFV_DLATE`). After the image's work and the wheel, before the
  wait for its sync, the clock says what is left with nothing still to come,
  so no reserve is taken: lines that are owed are sent (three at most), then
  the display shown is written, a line whole, then the other. A call is 168
  units at most (the biggest group) and the Shifts are sampled between calls,
  as the wait would have (section 27). 4,608 PIT counts are kept before the
  sync - 1,024 made the VGA's frames late (30 of 768): the pass ended 0.4k
  to 2.4k clocks before the rise, with the flip still to write. The pass
  writes nothing by force (`fd_nof`). The budget before the compose stands
  as it was: it is what writes under a ball.
- **A ball's box.** The image's box was composed before this pass and is
  written after the sync, so the display shown is not written by it when the
  ball of this image or the last is by a display (`ffe_dbox`: its place, a
  frame's half and a margin, against each display's box) - on the VGA also
  when the box on the glass lies over it, as ever.
- **Both displays are kept current** (`ffdmd.inc` with `FD_TWO`,
  `ffvdisp.inc`). The module has two sets of dirty rows: the display shown,
  and THE OTHER, which always holds the text layer, has its rows marked by
  every text call and is written a row at a time by the card's own writer
  (`fd_write2`) - VRAM on the VGA (which since 126.8 writes it first, and copies the display shown off it), the picture on the others, where nothing
  of it is owed to any glass. When the view changes display the two change
  places with their dirty rows (`fd_swap`) and NOTHING IS REPAINTED. When the
  other display is within two images of the camera's top speed of the view
  it is written FIRST (`[ffv_dpri]`). A clip's frames go to the display
  shown alone; if no display is in the view while a clip shows, the one the
  view is going to becomes the one shown.
- **The clear is the engine's.** A clip ends in one place (`ffe_display`'s
  `.cstop`: its last frame, a moving ball, the plunger; and a new game):
  the module owes the glass every row of the text layer (`fd_stop`), and
  the engine owes every line again (`ffe_dowe`). No clip's content can stay.
- **A wait is bounded whatever the frames have** (`ffe_display`, `[ffe_dage]`).
  Rows that have waited half a second of images with none written anywhere
  are given one group's budget whatever the clock says: one frame in that
  half second may run over. This is fault 3's floor, for the machine that has
  no idle time either. The group is `FFV_DSHOW`'s: on the CGA and the Hercules
  it goes to the display shown, and the other display is written by the late
  pass alone. What holds that pass has its own bound (118.15).
- **The status page's turn is time's.** `[ffe_rot]` was a count of images
  that were not long; it is the sum of the frames' own periods now, in ticks
  of 65,536 PIT counts (73 and 109: four seconds and six).

`FF_ABI` is 7 (with section 56): a verb more, and `FFV_DSHOW`'s answer.

**Built, measured and taken out: writing the other display by force.** With
all of its rows written the image before it came into view, whatever the
frame had, that frame's display was 25k to 79k clocks - and it is the frame
of a chasing camera, which has least: the VGA's late frames went from 5 to 7
of 768 and the Hercules's from 8 to 15. In spare time and FIRST, it is right
on arrival every time in the check all the same (15 of 15, 16 of 16, 14 of
14).

**What it costs** (`ffe2.py --frames`, half refresh, 768 frames; clocks a
frame, mean / 95th / worst):

| | VGA | CGA | Hercules |
|---|---|---|---|
| the display before the compose, before this round | 9.2k / 36.7k / 71.2k | 7.9k / 29.2k / 50.5k | 9.2k / 32.4k / 58.3k |
| ...now | 8.0k / 25.0k / 73.8k | 7.1k / 21.7k / 59.8k | 8.1k / 31.5k / 60.2k |
| both displays in the time left (it is the frame's idle time) | 3.9k / 26.6k / 70.6k | 2.8k / 18.4k / 56.4k | 5.4k / 28.0k / 72.6k |
| the frame's idle time, mean: before, now | 56.6k, 53.6k | 70.8k, 69.1k | 77.4k, 73.0k |
| **late frames of 768**: before, now (two runs each) | 5 and 4, **4 and 5** | 5 and 6, **5 and 4** | 8 and 7, **12 and 16** |
| late frames of 6,144 (`--camera`): before, now | 40, 55 | 30, 35 | 50, 65 |
| ...at EVERY refresh, of 768: before, now (two runs each) | 158 and 175, 227 and 233 | 114 and 134, 142 and 149 | 183 and 184, 202 and 207 |

**Given up, and not solved then.** (105 mended the Hercules's displays; 92.1 has the late
frames now.)

- **Late frames are up a quarter of a percent** over the long replay on the
  VGA and the Hercules (15 of 6,144; the CGA 5), and at every refresh - a
  rate this machine is late at one frame in five as it is - by about 60 of
  768 on the VGA and 20 on the others. At half refresh the Hercules has 10
  to 16 of 768 (six runs of this round's last builds) where it had 7 and 8.
  Its extra are frames of a chasing camera that were inside
  2k clocks of their sync before: its rows written into the picture in spare
  time are paid to the glass after the next sync. Held down by: one call an
  image for the display shown on the 6845 cards, none when the view moves
  two rows or more with a ball in play. (Since section 90 a chase's images have
  the time, and on the Hercules that rule is gone: 105.5. The CGA keeps it.)
- **The Hercules, one arrival in a clip** (4 images of 1,475; 6 in an earlier
  run): a wormhole's
  camera goes to the other display at 28 lines an image, the display it
  arrives at wants the clip's every row, and the images of that move have
  seven scroll rows each and had no time, as the rows were written then (105.5
  has what they have now). It is right three images after the
  view stops. The tree before does the same (4 to 7 images).
- **Not run on a real VGA or in 86Box**, where the owner saw the faults. The
  floor above is the part that does not depend on a frame having time.
- **`ffe2.py --played`** judges the display the module calls shown; the
  other is `ffe9.py`'s. At every refresh on the VGA the module's word for
  "shown" is a frame old (a long image is not looked at), and the played
  check took the other display's dots for the plate's: 4 images "wrong"
  until it stopped judging a display it has no canvas for.

**Checked.** `ffe9.py`: VGA and CGA hold every line; the Hercules all but the
arrival above. `ffe7.py --only words` (a line whole or not at all, under a
cradled ball): 7 checks a card, none failed. That check starves the late
pass too now (`[ffe_dlmarg]`, the margin as a word): with it writing, rows
waited on 16 of the VGA's 240 images and the check's own "it bit" line said
NO; starved, on 118, 144 and 193. `ffe7.py` whole, `ffe8.py`, `ffe2.py`'s
trace, `--played` and `--camera`: section 56's list.

## 56. The table file: pixel order, and one copy of the clips (E13)

`docs/reports/FLIPPER-TABLE-FILE-2026-12-22.md` measured the file and named
two changes. Both are made.

**1. The VGA's art is stored in pixel order.** The six VGA `ART` chunks held
each band as four planes one after another - the order the card wants, and
the order that hides a picture's repetition from a byte-wise packer. The
same bytes a pixel after a pixel, same LZ4: 104,187 bytes become 71,774.
(Planes interleaved two bytes at a time, which a `MOVSW` could deal out:
86,619. Four at a time: 102,385. Not taken.) `ffload.inc ffl_v_upload` deals
the pixels to the planes: a sequencer write a plane, then every fourth byte
from that plane's first - `MOVSB` and `ADD SI, DX`, eight to a `LOOP`.

**2. The clips are in the file once.** The Hercules's own copy (15.8KB
stored, without `tilt`) is gone from its picture's first band; it reads the
chunk every card reads. It has no claim for it (eight held: SPEC.md 50), so
`flipper.asm ff_hclips` makes the picture's SECOND band's claim when the
clips are read - the band's bytes, a cluster for its read, the clips, a
cluster for theirs: 64,272 bytes - and reads the clips into a segment over
its tail (`OSAPI_SEG`, `SEG_SUB`). The band's own place is empty until the
picture is read, so **the raw ball frames are read there**: that is the
claim the early one would otherwise have made a ninth. The bands still part
at line 488 (with the clips behind it the second band may begin no higher
than line 473, and the raw ball chunk must fit it). The Hercules has its
`tilt` clip.

**The VGA and the CGA have the second map behind the clips** in one claim, when
both go into 64KB (640K's, whose map is 12,000 bytes: 24,702 and it). The VGA had
eight claims with a second ball and none left for its band buffer. Event
Horizon's map is 60,000 bytes and has its own.

*(Built first and taken out: the clips read LAST, behind the band already
in its claim. One read backwards through the file: 0.95 s on the launch.)*

| `EVENTHZN.FFT` | before | now |
|---|---|---|
| bytes, clusters | 284,497, 278 | **237,393, 232** |
| a VGA machine reads after the head | 151,542 | 119,129 |
| a CGA machine | 70,733 | 70,733 |
| a Hercules machine | 88,081 | 90,199 (the tilt clip) |
| the 360KB game disk, of 354 clusters | 318 | **273** |

| launch to the first frame (MartyPC, a 360KB floppy; measured; the VGA's are floors) | VGA | CGA | Hercules |
|---|---|---|---|
| before | 19.19 s | 12.72 s | 16.01 s |
| ...its reads | 12.82 s in 11 | 7.22 s in 7 | 9.32 s in 7 |
| ...unpacking | 3.85 s | 1.71 s | 2.11 s |
| ...the upload | 0.72 s (13.3 clocks a byte) | | |
| **now** | **17.69 s** | 12.87 s | 16.18 s |
| ...its reads | 10.73 s in 11 | 7.64 s in 7 | 9.45 s in 8 |
| ...unpacking | 3.48 s | 1.71 s | 2.15 s |
| ...the upload | 1.44 s (26.6 clocks a byte) | | |

The VGA's launch is 1.5 s shorter: 2.1 s less reading, 0.4 s less unpacking,
0.7 s more upload - the report's estimate was 13 clocks a byte more, and it
is 13.3. On a VGA that charges wait states both uploads are dearer by the
same writes. The CGA reads the same bytes 0.4 s slower and nothing of its
own changed: its chunks lie 32KB nearer the file's start, at other
cylinders (a read ends at a cylinder: section 20). The Hercules reads 2.1KB
more in one read more.

**Measured with E13 in** (MartyPC, 2026-12-22 and 23; one run each unless
said):

- **The model's trace** (`ffe2.py`): 60,000 steps a card, all 17 values the
  same on all three.
- **The played game** (`ffe2.py --played`, 359 images a rate): 0 wrong on
  all three at half refresh, with a display judged on 234, 301 and 254
  images where the tree before had it caught up on 15 of the VGA's.
  Retraces missed in its stress at half refresh: 2, 9 and 23 (2, 6 and 22
  in section 54). At every refresh: 0 wrong on the VGA and the CGA; on the
  Hercules 1 image, 7 pixels of the upper flipper changing pose in a late
  frame (section 52's kind: a write behind the beam; 0 in the run before).
- **The camera** (`ffe2.py --camera`): 0 images not the rule's on all three.
- **The scripted path** (`ffe1.py`): 239 images a rate a card and the fine
  scroll, none wrong; no retrace missed.
- **`ffe7.py`**: music, the DAC and a new game 71, 63 and 61 checks; clips
  29 a card; words 7 a card; none failed. **`ffe8.py`**: 52 of 52.

| | section 54 | now |
|---|---|---|
| the engine part | 48,646 | 49,156 |
| the VGA's module | 16,536 | 17,318 |
| the CGA's, the Hercules's | 14,290, 15,598 | 15,084, 16,392 |
| the spine, the load module | 10,044, 441 | 10,220, 489 |
| `FLIPPER.O88` | 38,987 bytes, 39 clusters | 40,872, **40** |
| a Hercules launch needs (the pre-check) | 386K | 392K |

No claim more is held on any card. Not done: the CGA's chunks were not
moved to cylinders that read as before; nothing here was run on a real
machine.

## 57. The shell: the desktop window

**What the player sees before a game and after one**: a marquee, the
selected table's picture, the tables found beside the package with each
one's best score, a read-out in the display's own dot font, the options, and
Play. An About card as every package has it (the class's `WC_ABOUT`, SPEC.md
11.104, and `apps/os88ui.inc`'s card). `tests/flipper/` drives a launch as it
always did: Enter in the window plays.

### 57.1 Where it lives

| | file | holds | here |
|---|---|---|---|
| the shell part, row 4, kind `S` | `ffshell.asm` | everything the window DRAWS and every press it hit-tests: the face, the controls (`os88ui.inc`: button, check box, radio group, About card), the band composer, the 5 x 7 font, a 17KB buffer for a table's picture | while the window is, and through a game where the launch leaves it room (93.5) |
| the spine's half | `ffshell.inc`, in `flipper.asm` | the callbacks as thunks, the block (`[ff_sh]`, `FFSB_*`), every file call and claim: the tables found, a table's name and picture read, the settings, the play | always |

A part of its own because a launch holds as many claims as an owner may on
the Hercules (5.7) and a game has no use for the window. Where it went, the price is paid
coming back: the part is read again (93.5).

A shell verb is entered as an engine verb is (5.2), with ES:DI = the block
and SI = the window, and answers AX = `FFSA_*`: nothing, play, the selection
moved (the spine reads its picture and calls `FFSH_NEWPIC`), or the settings
changed (the spine writes them). The part calls the kernel's drawing and
window-geometry cells with its own DS; it makes no file call and no claim
(SPEC.md 20.12.5), and reads and writes nothing through CS.

### 57.2 The tables

- **Found:** every `*.FFT` in the package's folder, by `OSAPI_FILE_FIND_SEQ`
  at the entry - the directory the launch has just read. Eight at most.
- **A table's name** is its header's (6.2). It is read once: the settings
  file keeps it with the file's name and size, so a table already seen costs
  no read. A file whose head is not an `FFT1` of this `FF_ABI` is not listed.
- **A table's picture** is chunk `FFC_SHOT` (26), one a desktop, packed as the
  others are, where the file's order puts it (102.2), `FFD_A` x `FFD_B` pixels. Event
  Horizon's (the other tables' are of the same sizes; what is stored was LZ4's figure):

| `FFD_CARD` | size | what | stored |
|---|---|---|---|
| `FFK_VGA` | 144 x 208 | the upper display and the black hole, cut from the table's own picture; the desktop's sixteen colours by nearest colour, no dither; four planes | 6,983 of 14,976 |
| `FFK_HERC` | 160 x 152 | the same cut for a pixel 1.55 tall, one bit, Atkinson's dither | 2,654 of 3,040 |
| `FFK_CGA` | 192 x 96 | the hole alone, for a pixel 2.4 tall: the display's lettering is six rows of mud there, and the window says the name itself | 2,033 of 2,304 |

  `tools/ffshart.py` makes all three from `art/eh-vga.png`, deterministic,
  nothing fetched; `--png DIR` writes previews to look at. Dithered, the VGA
  one packs to 11KB and reads no better. A whole table shrunk to this size
  is mud on every card and was not taken.
- **An EGA** (a colour desktop under 400 lines) shows the VGA picture with
  every fourth row left out, thinned in place when the picture arrives: 144 x
  156, cut to the card's 152 rows and stood in its middle, eight pixels of
  black at each side. Seen under a `VIDEO=ega` kernel on MartyPC's VGA
  (`flipper-window-ega`), and the window on 86Box's EGA (97.7); not on a real card.
- **A picture the planes cannot take** (`OSAPI_GFX_BLITP` refused: a VESA
  desktop, a window across two displays) is a black box. Stubbed.
- **The selected table** is the file a launch reads: `ff_fname` is written
  from the selection, and the settings keep its name for the next opening.

### 57.3 The face

*(The apron, 2026-12-24, picked by the owner of three looks: white cards and
their shadows on a dotted ground, as the cards on a machine's apron.)*

One window, 608 pixels of content on every desktop, three layouts by the
content's rows (picked at every verb from `OSAPI_WM_GEOM`):

| layout | desktop | content rows | picture | a logo dot | a read-out dot | the list's characters |
|---|---|---|---|---|---|---|
| tall | 480 lines | 280 | 144 x 208 | 6 x 6, 5 x 5 lit, corners cut | 4 x 4, 3 x 3 lit | 52 |
| mid | 350, the Hercules's 348 | 210 | 160 x 152 (an EGA: 144 x 152) | 6 x 4, 5 x 3 lit | 4 x 3, 3 x 2 lit | 50 |
| short | 200 | 155 | 192 x 96 | 6 x 2, both rows lit | 4 x 2, both lit | 46 |

Under the marquee the picture's card stands at the left. At the right, on one
pair of edges: the list's card with its heading ("Tables on this disk", "Best
score"), the read-out in a yellow line as wide as the card, the three buttons,
and the status line on a card of its own.

**The apron** (`ffw_apron`) is ONE list for the three layouts: an op and four
sides a row, a side a number into the layout's own edges (`FFW_EDGES`, 13
words) or into the ones every layout has. A side may be "and a card's shadow
past it", an op may stand a pixel inside its sides or outside, and a far side
is the first pixel past it, so two things side by side name one edge. **Every pixel is laid once**: the ground goes round the cards and
the buttons and not under them, but for Play's ring, which the shared button
draws two pixels outside itself. The window is `WF_OWNBG` (SPEC.md 11.90.1),
so the kernel lays no white first; the options' page and the wait for the
shell (`ff_shbare`) lay their own.

**The pattern's rows are counted from the window's top.** `OSAPI_GFX_FILL_PAT`
takes them from the screen's, and a drag replays the window's pixels where it
lands (57.9): a pattern laid by the screen would not meet itself at the next
paint. Across, a content's left is on a byte (SPEC.md 11.94) and the pattern
repeats in four pixels.

It is drawn as FIELDS (SPEC.md 119.6's way). Each of these is ONE drawing
call, composed first where it is composed at all:

- the **marquee**: FLOPPY FLIPPER in the display's font between two rows of
  bulbs, set into a band and put down by `OSAPI_GFX_BLIT1` under a pen
  (yellow on black; a one-bit desktop lights the set bits);
- the **picture**: `OSAPI_GFX_BLITP` with the clip walked (SPEC.md 5.4.3.6),
  or `OSAPI_GFX_BLIT1` on a one-bit desktop;
- a **list row**: one opaque `OSAPI_FONT_RUN`, white on black when selected,
  and one fill for the two rows of head room above it;
- the **read-out**: the table's name over `BEST` and its score - or `LAST`
  and the score of the game just played - in the 5 x 7 font
  (`tools/ffdmd.py`'s drawing, the one the table's display uses), a band and
  one blit, red on black;
- the **controls** are the system's: the button with its press, drag and
  release (it fires on the release, SPEC.md 13.5), the check box (13.15),
  the radio group (13.17). The spine's `WC_ONCLICK`, `WC_ONDRAG` and
  `WC_ONMOUSEUP` thunks hand the three edges to `os88ui_btnpress`,
  `_btndrag` and `_btnup`.

Nothing is filled and then drawn over but a card's face under its text, the
options' white under its controls, and what the About card stood on. One table is not an empty list: its row, and two lines saying the
others come on disks of their own.

**The one-bit faces are designed, not drained**: the CGA's picture is a
different cut, and its dots are two rows and both lit (one lit row in two was a
logo of dashes). Its window is 175 of the 178 rows between the menu bar and
the screen's last, which is what gives it the list's heading and the game's
keys on its options.

A sentence is
47 characters at most: the CGA's card holds no more (`ffw_s_read`'s length is
held to it).

### 57.4 The options

*(Section 95.5: balls, tilt and the flippers' keys are real, Difficulty and Camera gone, and the file is 1,020 bytes.)*

| control | setting | where it goes |
|---|---|---|
| Sound: AdLib if fitted / PC speaker / No sound | `FFY_SND` | `[fs_mode]` (section 14) |
| Music | `FFY_MUS` | `[ff_nomus]` |
| The dot display: the table's choice / every line / every other line / (Hercules) one line in three | `FFY_DLINE` | `FFV_DCLIP` 0FEh, the L key's own verb, called after `FFV_SHOW` as many times as it takes from the table's `FFP_DMODE` |
| Ball every refresh | `FFS_RATE2`, `FFYO_HALF` in `FFY_SET` | the link's `FFL_SET`: the player's yes or no, or the machine's own choice (section 101.3) |
| Fine scroll | `FFS_FINE` in `FFY_SET` | `FFL_SET`. **Greyed on a VGA**, whose scroll row is a line |
| Five balls a game, Tilt, The arrows flip | in `FFY_SET`'s high bits | section 95.5 |

The device and the music as the game's N and U keys left them are read back
when a game ends. The ball rate and the fine scroll as its 1, 2 and S keys
left them are not: they are the engine's own byte.

**The settings file** is `SYSTEM\APPDATA\FLIPPER.CFG` on the package's own
volume (SPEC.md 19.9, `apps/os88data.inc`), 1,020 bytes: the settings,
the table last selected, twenty records of a table's file name, its
size, its best score and its name, one table's picture and needs (93.5), and the rest of
each table's three best (95.4). Written when the options are done with a
change, at Play when one stands, and after a game that changed a best
score or the device. **A score or an option the disk will not take** (write protected, full, a CD, or no
such folder) is said on the status line, "Scores not saved: this disk will not take them", and
stays owed (`ff_cfgflush`, `FFSM_NOWR`): each later write tries again, and one that lands takes
the sentence down. The window then closes at one press, for it has said it. Until 2026-12-24 a
refused write was taken for one, and the score went without a word. The table last selected
alone is let go of in silence. `flipper-scores-nowrite-cga` is the row. `make flipperdisk`
makes the folder on all four disks.

**A file that is there and would not be read is never written over** (`ff_cfglook`,
`[ff_cfgwhy]`). The read at the opening is tried twice; if it fails, the window has the
defaults, and until it closes nothing is written: a score is refused with the sentence above.
Where no file was found it is looked for once more before the first write, for a folder
that would not be read says the same as one that has none. **An option changed and the window closed without Done** is
owed a write as Done would have it (`FFSBF_SET`, `ff_onclose`); refused, the window
shows the tables' page, which has the sentence.

### 57.5 Play, and the score coming back

*(Sections 93.4 and 93.5: the shell stays where it can, and what a launch wants is made ready while the window stands.)*

Play (Enter, or the button's release): the settings go where the game reads
them and `ff_launch` runs as it did. "Loading
the table..." and its bar (section 20) are on the window's status line.
When the bracket ends the spine reads the engine's score (`ffs_score`)
where the engine's header says it is (`FFE_SCOREP`), and the three best (95.3). Where the
shell part had to go it is fetched again and the picture after it, and the
window says "Back from the table..." meanwhile.

A launch that fails says its sentence on the status line and as a toast, as
before. Play is greyed, with the reason on the status line, when there is
no table or no display here can run the game.

### 57.6 Keys

| where | key | does |
|---|---|---|
| the tables | Enter | plays |
| | Up, Down | the table |
| | O | the options |
| | R | "Reload tables" (85.5) |
| the options | S, M, D, B, F, T, G, K | the sound's device, the music, the display's lines, the ball every refresh, the fine scroll, the tilt, five balls a game, the flippers' keys |
| | Enter, Esc | done |
| the About card | any key, any press | takes it down |

### 57.7 Measured (2026-12-22)

*(Section 93.7 has the opening's and the return's times now.)*

MartyPC; the CGA machine, cycle by cycle, a 360KB floppy; drawing calls
counted at the kernel's cells, the package's alone.

| | drawing calls | first call to last | disk reads |
|---|---|---|---|
| the first paint, one table or three | 23 (3 blits, 6 runs, 13 fills, 1 frame) | 149 ms | - |
| a selection | 6 (2 blits, 2 runs, 2 fills) | the rows and the read-out in the first frames, the picture when its reads end: 0.5 to 0.85 s | 2: the file's head, the picture |
| the options page | 63 | 162 ms; 12 displayed frames from the key, 2,855 pixels at most written twice (the ground, then the page) | 0 |
| a check box | 2 | 1 frame, nothing twice | 0 |
| a radio group's pick, by its key | 6 | 2 frames | 0 |
| back to the tables, a setting changed | 23 | 181 ms | 2, and 1 write (a sector: the rewrite in place) |

On the VGA machine the first paint is 18 calls (2 band blits, the picture's
one, 7 runs, 5 fills, 3 frames).

**Opening the window** (double-click to the face drawn; `ui.open`, three
times running on a fresh boot):

| | reads / sectors | guest seconds |
|---|---|---|
| before the shell: the old window | 4 / 45, then 1 / 18 | 8.9, then 7.0 |
| one table, never opened: its name read, the settings written | 9 / 76, 4 writes | 13.0 |
| one table, the second opening of a sitting | 8 / 61 | 11.6 |
| one table, after that | 5 / 48 | 9.0 |
| three tables, never opened | 11 / 89, 4 writes | 12.4 |
| three tables, after that | 5 / 43 | 9.3 |

The five reads of a settled opening are the package's own, the shell part,
the settings, the selected table's head and its picture: **two seconds on
top of seven**. Five tables never seen are four more reads once, by the
count above (not run). (The picture's directory entry is kept for the table the window
opens on since 93.5, which takes a read off an opening.)

**Coming back from a game**: 2.3 s from Esc to the shell part here, 3.3 s
to the face drawn (the part, the head, the picture: three reads); 2.8 and
4.4 on the Hercules.

**A launch** (Enter to the first frame, the CGA, twice running): 13.9 s and
13.5 s with 24 and 23 reads, where the package before the shell took 12.6 s
and 11.7 s with 18 and 15 - **the same sectors in more reads**. The launch
writes nothing and reads nothing more; its claims lie about 13KB higher than
they did (the shell's claim was made and given back first, and the spine is
1.7KB bigger), and the clips' claim, 28A00h to 2F600h before, is 2BE00h to
32A00h now: across a 64KB page, which a transfer may not straddle (SPEC.md
2.1.1), so its read is cut. Read off the claims' addresses, not proved
further, and not the shell's to mend: where a launch's claims fall against
the pages is the launch's, and was luck before.

| | before | now |
|---|---|---|
| the spine: image / bss | 10,044 / 829 | 11,406 / 1,200 |
| the shell part: in memory while the window is / in the file | - | 27,922 (code and data 6,406, the band 4,108, the buffer 17,408) / 4,669 |
| `FLIPPER.O88` | 38,987 bytes | 44,765 |
| `EVENTHZN.FFT` | 284,497 | 296,945 (the three pictures: 11,670 stored, a cluster's start each) |
| the 360KB game disk, of 354 clusters | 318 | 337 (the table 13, the package 6, there being a `SYSTEM\APPDATA` now) |

During play the shell costs the spine's growth and nothing else:
1,733 bytes (1,362 of image, 371 of bss). About 900 of them - the tables found, the settings, the
picture's read - could go into the shell part if a part may make file calls
(PiXEL's do, SPEC.md 106.5); section 5.1 says the spine makes them, and
that is kept.

### 57.8 Not done

- **Not seen on a real EGA card**, only on 86Box's and under a `VIDEO=ega` kernel on a VGA.
- **The best scores are the disk's**: a table's record is in the settings
  file of the volume the package is on. A table played from another disk
  has another record there.
- **More than five tables** scroll the list by the selection; there is no
  scroll bar. Eight at most are listed (`FFSB_MAXTAB`).

(Since done: help, section 66; the engine's words named in its header; a disk of
tables changed under the window, 85.5; the file's twenty records, 85.5.)

### 57.9 Moved and covered: the kernel's own copy of the window

- **A drag** never asked the window to paint: the kernel replays any window's
  pixels (SPEC.md 11.96.12). What it asks is that they be right where they
  land, which is the pattern's phase, above.
- **A raise** puts the pixels back too, for a window that promises they stand
  still while it is not drawing: `WF_SAVEU` (SPEC.md 11.96.1). The copy is a
  purgeable claim, so a launch that wants the memory has it.
- **The promise is made when it is true** (`ff_shsave`). The window is born
  without it, for its picture is still to come, and a picture that comes with
  the window wholly covered is not drawn and leaves the copy standing (SPEC.md
  11.96.18). It is made once the picture is in; withdrawn where another is to
  be read (`ff_shsoon`, step `FFPR_PIC`) and for a launch, whose score the
  copy would not have; and made again after.
- **On a CGA** the Disk window is the whole screen, so the way back is the
  Dock, and under an open Dock the kernel uses no copy (SPEC.md 30.6.1): that
  raise paints.

Rows `flipper-window-{vga,cga,herc,ega}` (`tests/flipper/ffwin.py`). Seen to
fail: the pattern by the screen's rows (3,371 pixels wrong after a drag of one
row), no promise, and a promise kept through a launch.

**The options to the tables**, MartyPC, frames from first change to last / the
most pixels drawn twice in one:

| | VGA | Hercules | CGA |
|---|---|---|---|
| the page before | 18 / 3,458 | 14 / 4,166 | 13 / 2,937 |
| the apron as first tried, the ground under everything | 26 / 28,980 | 24 / 15,167 | 20 / 7,735 |
| the apron | 23 / 610 | 20 / 877 | 22 / 770 |

**What it takes** (2026-12-24, with 85.6): one cluster of the 360KB disk; the window's
part 320 bytes more than the page before it and 6,950 packed. "Reload tables" keeps the
part packed (85.5) in a claim of `FF_KEEPKB` at most, read by whole sectors FROM THE
SECTOR IT BEGINS IN, so what counts there is its length and where it lies in its first
sector together. The bound is 28KB (the owner; it was 24, which ESCAPEMENT's engine
filled), and the row's is "under 27".

**A button is its key.** A release that fires goes where O, Enter or R go
(`ffw_v_up`), and a press on a greyed button is known by the button's own
flag, which every verb sets as it begins.

## 58. The model of 2026-12-22 in the engine (E14)

The table track's rounds of 2026-12-22 (`sim/CHANGES.md`, the four newest
entries) changed the model in four places, and for a round the engine ran
on the old ones behind a stopgap in `tools/fftable.py`. This section is
the port. `FF_ABI` is 9 (this round and the cover layer each took it to 8; merged, 9).

### 58.1 The four changes, and where each is

| the model (`sim/ffsim.py`) | the engine |
|---|---|
| **Sixteen launches.** On release `i = (charge - 1) / PL_SUB`; the ball is put at `plunger.x`, `plunger.rest_y - 512` with `vx = 0`, `vy = -PL_V[i]` | `ffphys.inc`, the plunger's branch of `ffp_ball_step`: one `div` a launch, the speed out of `FFQ_PL_V0 + 2i`, the place by `ffp_plplace` (a serve's own lines, now shared). `[ffp_rkey]` is forgotten: the ball was put somewhere |
| **One ball save a ball.** State word `saved` | `ffs_saved` (in the state block, so a new game clears it). `ffrules.inc`: `.launch` (no save for a saved ball), `.drain` (the save spends itself and marks the ball; a ball that ends clears the mark), `.hole` with a lock lit (the ball served after a lock is a new one) |
| **The first top lane after a launch settles the skill shot** | `ffrules.inc` `.toplane`: `skill_t` is cleared before the lane is compared |
| **A step with no way out is a head-on hit** (the end of `move()`) | `ffphys.inc` `ffp_move`'s `.stay`: both speeds halved toward zero and turned round, and the drop target met at the step's first lookup (`[ffp_hd]`) falls if it stands |

**The constants.** `FFC_KONST` lost `PL_V0` and `PL_K` and has `PL_SUB`,
`PL_STEP` and the sixteen words `PL_V0` .. `PL_V15` (the model's `PL_V[]`,
in the order of the pull) - by card, since they are found for a rate and
not scaled (140, 120 and 100 steps a second). The engine holds none of
them. `tools/fftable.py`'s `PLUNGER_LEGACY` and `PLUNGER_UNPORTED` are
gone, and a model constant the engine does not read fails the build again.

### 58.2 The proof: the step trace, and what its script must meet

`tests/flipper/ffe2.py`'s trace compares all 16 values of the snapshot and
the step count after every step, as before. Its script changed, because a
trace proves only the branches its game enters:

- **The games are chosen** (`SEEDS`, by card; the nudges are
  `sim/make_trace.py`'s): 60,000 steps must hold a ball SAVED, a saved
  ball LOST (it has no save), a skill shot settled by a lane that is NOT
  the wanted one, and the head-on step. The recorder counts each in the
  model as it records and the test fails if one is missing. On the VGA the
  second game is `make_trace.py`'s own (seed 98).
- **A short last game, the rattle** (`make_trace.py`'s `record_rattle`, at
  the card's own rate): all sixteen places launch at one speed - 1188 at
  140 steps a second, 1335 at 120, 1699 at 100 - that sends the ball down
  one top lane and on into the wanted one. No launch of `PL_V` does that,
  so only this tells the new skill rule from the old. The test writes the
  speed into the guest's sixteen words for that game and puts them back:
  possible because they are the table file's, not the engine's.

Measured 2026-12-23, MartyPC, every value identical:

| card | steps compared | saved | saved balls lost | settled by another lane | head-on steps | locks |
|---|---|---|---|---|---|---|
| VGA, 140 a second | 61,300 | 2 | 1 | 3 | 2 | 1 |
| CGA, 120 | 61,114 | 3 | 2 | 3 | 3 | 0 |
| Hercules, 100 | 60,928 | 2 | 2 | 5 | 2 | 1 |

Not met by any script: a SAVED ball locked and the ball after it lost
(`saved` cleared at a lock is exercised on the VGA and the Hercules only
as far as a lock happening; on the CGA no lock happens at all).

### 58.3 The plunger as the player sees it

**Nine poses on all three cards** (rest and pull 1 to 8, the record's
strip cut to what a pose changes). Section 31 feared for the Hercules's
store and the handoff had room for three poses there: measured after the
storage round (56), all nine fit everywhere, so no card takes every second
pose.

| the pose store, bytes | with three poses | with nine | the limit |
|---|---|---|---|
| VGA (lines of video memory after line 672) | 131 lines | 139 lines | 147 lines |
| CGA (a claim of its own) | 18,023 | 18,575 | the claim is the store's size |
| Hercules (behind the blur frames, in their claim) | 29,872 | 30,736 | 34,512 (64KB less the frames and a read's cluster) |

`tools/fftable.py` and the video modules had no limit of eight a sprite
but one `assert` in the packer (`FV_MAXPOSE`, `FFV_MAXPOSE` are the
flippers' `FFJ_NPOSE`, which is still 6).

**The pose** (`ffe_plpose`, the record's rule):

    pull = (2 * charge + PL_STEP - 1) / PL_STEP     state PLAY, the ball in the plunger's lane, a charge
    else, for 8 steps after a launch: the pull reached, halved for 4 steps, quartered for 4
    else rest

`ffphys.inc` leaves the charge a launch was made at and its step in two
engine words (`ffe_plrel`, `ffe_plt`: the picture's, not the model's
state); the way back is read off the step clock, so it is one image a
pose at half refresh and two at every refresh.

**It is looked at in every image that has a charge or a launch's way
back, long or not** (the head of `ffe_props`). A ball lying on the plunger
is a contact every step, so every image of a pull is a LONG one (24), in
which no prop is walked; left to the walk the pose stood three images
behind the charge. One `div` and a compare an image of a pull.

**The ball rides the cap** (`ffe_ride`, after the camera): while the pull
is not 0 and the ball lies on the plunger (`ffe_held`'s test), the ball is
DRAWN `ball_dy[pull]` lines lower - `[ffe_bcy]`, which from there on is
the drawn line. The camera has read the model's line before it, and the
model's ball does not move. The lines are the card's: `FFC_FLIP`'s
`FFJ_PLDY` is the offset of nine bytes, the record's `ball_dy` (0, 2 ..
16 of the table's lines) scaled by the picture's height: VGA and CGA 0, 2,
.. 16; Hercules 0, 3, 6, 9, 12, 16, 19, 22, 25. (`FFJ_PL1` and `FFJ_PL2`,
the charge at half and at full, are gone.)

**Checked** by `ffe2.py --played`, whose half-refresh pass now makes its
pull INSIDE the judged images (held from image 4 past the full pull, then
let go): every frame against the picture with the plunger in the pose the
engine reports and the ball at the line it reports, and the pose asked
for and the ball's line held to the rule above from the model's words.
Measured 2026-12-23, each card: poses asked for 0 to 8, the way back 4
then 2, 39 to 50 images with the ball riding, none against the rule, 0
images wrong at either rate. Looked at on each card: the cap down and the
ball on it at five places of a pull.

### 58.4 A fault this found: the last image's ball was kept only when something was due

`ffe_queue` keeps props off the wheel when their box is on the lines the
ball's two boxes may be on, reckoned from this image's ball and the last
one's. It stored "the last one's" below its test for an empty queue: the
first image of a queue used a place that could be seconds old. So a prop
that changed in the very image a ball left it could be committed straight
to the glass while the box that ERASES the ball - composed from the
picture, which still had the old pose - was waiting for the sync, and the
erase put the old pose back over part of it, for good (the module's
`gp` said it was done).

One save a ball made that certain: SHOOT AGAIN goes dark in the image the
saved ball drains, and the lamp lies in the drain. Seen on the Hercules in
`--played` (22 images of 359, 244 pixels: the lit lamp under a ball
save's dark one); the CGA runs the same code and did not meet it in its
game. The last image's ball is now kept every image. After: 0 wrong.

## 60. The cover: a ball on the floor is drawn under the ramp's rails

The owner: *"Build occlusion, then do an optimization pass on it as well."*
docs/reports/FLIPPER-OCCLUSION-2026-12-22.md is the study this follows.

### 60.1 The rule

The model keeps the ball's level every step (`ffs_level`: 0 the floor, 1 the
ramp). While it is 0, a pixel of the ball's frame that falls on a bit of the
table's **cover layer** is not drawn: what is on the screen there stays - the
plate, with the props' current poses. At level 1 the ball is whole. The
layer is art (`docs/plans/floppy-flipper/sim/ffcover.py`: the ramp's rails,
hoops and wires, a bit a pixel of each card's own plate), and it is made so
that a ball changing level cannot reach a cover bit: no case for the change.

**Not in a long image** (`ffe_long`, section 24): the engine sends
`FFG_FLOOR` with `FFV_BALLC` only when the level is 0 and the image is not
long. The frame a flipper strikes in has no room and the upper flipper
stands beside the ramp's right-hand rails; the ball shows over the rail for
that one image, as every image showed it before. `ffe_bfl` (after `ffe_bfr`)
tells the tests which was sent.

### 60.2 The table file

`tools/fftable.py cover_block` packs each card's layer as a **cover block**
(`ffabi.inc FFCV_*`) and REFUSES a layer whose bits or whose plate are not
the ones `art/eh-cover.json` records. The block is the tail of a chunk the
card reads anyway - the VGA's `BALL`, the other cards' first `ART` band -
so a launch makes **no new read and no new claim** (a Hercules launch holds
all eight an owner may); `FFP_COV` in the card's `DESC` is its offset there.

- **The near map**, read where it is: 16 bytes (10 used: a row is found by
  shifts) for every 4 lines from which a box can reach the map, a bit an
  address - set where a box that begins at that address and in those lines
  (six addresses, the tallest frame's lines) holds a cover byte. One look
  answers the usual image; a box that begins outside its lines is out before
  the map is read.
- **The fine map**, packed as runs a line and unpacked ONCE by the video
  module (`ffcov.inc ffv_covinit`) into its own segment: the cover in the
  card's own bytes, in one or two ZONES (60.7), with `FFCV_PAD` (5) empty
  bytes after every line and before the first, so a box that hangs off a
  side of the map reads nothing there. On the VGA bit p of a byte is the
  address's pixel p - its plane.

In the module's segment because the ring cards' blit has no segment register
to spare (DS its frames, ES the box buffer), and because no card has a claim
left for it. It is the module's last bytes and all 0 on the disk.

| | VGA | CGA | Hercules |
|---|---|---|---|
| the layer | 2,114 pixels, 1,285 addresses | the same bits | 6,295 pixels, 1,891 addresses |
| the block (resident, in the chunk it rides) | 4,736 bytes | 4,736 | 7,002 |
| ...stored (lz4, with its chunk) | about +1,680 | +1,680 | +2,680 |
| the fine map unpacked / the module's room | 13,368 / 13,824 | 13,368 / 13,824 | 20,316 / 20,992 |
| ...as one zone (the first build) | 22,048 | 22,048 | 33,863 |

`python3 tests/flipper/ffocc.py --count` unpacks each block the module's way
and makes EVERY READ a box can make of the map - six bytes from every first
address on every line of every zone, by the zone's rule - against the
layer's bytes there, and proves the near map misses no box that holds cover.

### 60.3 The VGA: the plate put back over the ball

`ffvga.asm`: the look (`FFCOV_NEAR`) is in `FFV_BALLC` where the new box is
placed; `[ffv_under]` is its answer and joins the idle test (a ball that
stands may be under a rail in one image and over it in the next: a long
image). `ffv_cover` runs after `ffv_planes` at each of the three compose
sites: for each covered address of the box, the sequencer's map mask is that
address's covered pixels and ONE latched byte goes from the box's save area -
the plate under the box, with the pose-to-be `ffv_ppatch` wrote there - onto
the composed box. The erase is untouched: the old box goes back from its
save area, which never held the ball.

### 60.4 Checked

- `tests/flipper/ffe1.py`'s `Picture` leaves a floor ball's pixels out where
  the layer has a bit, so **every picture check judges the cover**: one
  pixel of a floor ball over a rail, or one cut out of a ramp ball, is a
  wrong image. `ffe2.py --played` counts its images with the ball on cover.
- `ffocc.py --check`: a ball PUT at places where its frame lies on cover,
  on the floor and as on the ramp, each finished frame against the picture.

### 60.5 The CGA and the Hercules: the cover in the ball's mask

`ff6845.inc`: the same look in `FFV_BALLC` (the sprite's first byte and
line; the near map is in the picture's first claim). `ffv_blit` lays the
ball's rows that lie inside the fine map's lines with the cover's word ORed
into the mask - the table is kept there - and taken out of the frame; rows
above and below the map are the plain ones. The box was refilled from the
picture, which holds the props' poses, so what stands over the ball is the
plate as it is now. Eight instructions a word where the plain row has four.

Memory: 60.7 has it, after the zones.

### 60.6 The optimisation pass (2026-12-23)

Measured with `ffocc.py --price`: the replayed game of `ffe8.py`, 768 images
at half refresh, the cover switched off in the running module
(`[ffv_cvmask]` = 0) and then on, the same boot. CPU clocks, MartyPC; the
VGA's are floors (its plain VGA, without wait states). The marks themselves and the
flag's test are about 45 of every "look" figure (what a build with the cover
switched off reads).

| | before | after | what changed |
|---|---|---|---|
| the look, a ball below or above the map's lines | 290 to 320 | **137** | the near map has rows only for the lines a box can reach cover from, and one compare (`sub`, `cmp`, a line above wraps) is out before it is read. The lower flippers are below every rail |
| the look, inside those lines, nothing in eight addresses | 290 to 320 | about 320 | the row by shifts (16 bytes a row for 10), and the byte tested before its bit is found; the compare above costs here what those give back |
| the look, the mean of every compose | VGA 276, CGA 293, Hercules 301 | **210, 237, 221** | both |
| VGA, `ffv_cover` with rows under cover (39 calls) | mean 7,907, 95th 8,882, worst 8,882 | **5,140, 7,088, 7,095** | the scan by WORDS, straight code for each width a box has (4, 5, 6 addresses), the puts by displacement: a line of six was 330 clocks of looking, and is about 150 |
| CGA, the blit with rows under cover (111 calls) | 6,457 (plain: 3,600) | 6,534 (3,582) | nothing: see below |
| Hercules, the same (56 calls) | 10,535 (plain: 5,859) | 10,632 (5,830) | nothing |
| the cover in all, a frame over the run | VGA 634, CGA 707, Hercules 638 | **445, 662, 566** | |
| retraces missed in 768, cover on / off | VGA 6 / 6 and 7 / 6; CGA 0 / 0; Hercules 11 / 8 and 10 / 8 | VGA 7 / 7, 6 / 7; CGA 0 / 1, 0 / 0; Hercules 12 / 8, 10 / 8, 14 / 8 | under what a run can show: an experiment that added 60 clocks to the ENGINE moved the Hercules's count with the cover OFF from 8 to 16 |

The study's prototype paid 1,105 clocks at the median of every compose (its
rectangle and its coarse map) and 7,992 under a rail; 1,140 a frame.

**Tried or weighed, and not kept:**

- *The ring cards' covered row.* It is 17 bytes of code a word where the
  plain row is 7, and the 8088 pays by the byte; the same merge written with
  XOR, or from an inverted map, is 17 too. Of the rows laid under cover in
  an autoplayed game a quarter hold no cover (a test a row loses) and 68% of
  the WORDS hold none: a test a word would give back about a seventh of the
  covered blit (0.4k CGA, 0.7k Hercules, by its bytes; not built - it is
  the next thing to try if the Hercules needs it).
- *Withholding the cover in an image that is three quarters of the way to
  long* (built on the Hercules, measured, taken out): 2 of 56 covered blits
  withheld, and no fewer late frames.
- *A put by MOVSB on the VGA*: the pointers it needs are more bytes than the
  two moves it replaces.
- *Spans a line in place of the bitmap* (the Hercules's 34KB): a covered
  blit would first build the box's cover from the spans, about 5k clocks
  where the bitmap's cost is the 4.8k above. Not built: the bitmap fits.
  What was built for the memory is 60.7's zones.

**The worst frame.** A flipper's strike is a long image and a long image has
no cover (60.1): the dearest frame the game has pays the engine's two
compares and the module's flag test, about 45 clocks. A frame that is NOT
long with the ball under a rail pays 5k (VGA), 2.9k (CGA) or 4.8k
(Hercules) once.

### 60.7 The map in two zones: 9KB and 13.5KB back (2026-12-23)

The first build kept the fine map as one rectangle and left the Hercules
33KB free at its first frames, with help pages still to fit. The ramp goes
round the table: under its top crossing the cover is two rails with nothing
between them. So the map is kept in **zones** (`ffabi.inc FFCZ_*`), top one
first, each beginning on the line the last ended:

- the first zone, down to the line the crossing ends on, is every address
  from the cover's first to its last;
- the second keeps the two sides alone, a pad between: a box whose first
  address is under `FFCZ_MID` reads its line at that address less
  `FFCZ_XL`, one from `FFCZ_SPLIT` on at it less `FFCZ_XR`, and one between
  them - the middle - has no cover in this zone and is laid plain.

`tools/fftable.py` chooses the line and the gap that keep the fewest bytes
(this table: VGA and CGA lines 123-171 at 67 bytes and 172-451 at 36;
Hercules 192-267 at 66 and 268-704 at 35), or one zone when two save
nothing. The VGA's `ffv_cover` and the ring cards' blit take a zone at a
time; a ball across the line two zones meet on is laid part in each
(`ffocc.py --check` puts balls there, left, middle and right).

| | VGA | CGA | Hercules |
|---|---|---|---|
| the module's map | 22,528 -> 13,824 | 22,528 -> 13,824 | 34,304 -> 20,992 |
| the module | 40,622 -> 32,144 | 38,096 -> 29,736 | 51,180 -> 38,212 (17,318, 15,084 and 16,392 before the cover) |
| `FF_NEEDKB_*` (252, 310, 392 before the cover) | 272 | 330 | 421 |
| free in the arena at the first frames, read off `mem_tab` on MartyPC's 640KB machines | 147.5KB | 118.5KB | **41KB** (33KB with one zone, before this round's other 5KB of engine and head) |
| what it costs: the cover's work in an image under a rail (60.6's "after") | 5,140 -> 5,748 | 6,534 -> 7,292 | 10,632 -> 11,346 |
| the cover in all, a frame over the run | 445 -> 469 | 662 -> 774 | 566 -> 615 |
| retraces missed in 768, cover on / off, the same boot | 10 / 9 | 1 / 2 | 15 / 13 |

The 0.6k to 0.8k more under a rail is the second zone's setup (the same
compares and one multiply again, through a segment prefix on the ring
cards). It could be halved by working both zones' rows out before DS goes
to the frames; not built.

**Measured at the end** (`ffe2.py --frames`, 768 replayed images at half
refresh, the build of 60.6, the cover on and then switched off with
`FF_NOCOVER=1`): compose mean / 95th / worst VGA 12,549 / 24,651 / 31,139
(off: 12,136 / 22,252 / 32,880), CGA 15,745 / 24,615 / 33,326 (14,829 /
24,462 / 33,218), Hercules 21,980 / 30,458 / 58,402 (21,444 / 29,657 /
58,402); the frame's mean 137,001 (136,927), 159,544 (159,528), 189,315
(189,473); retraces missed 9 (8), 2 (2), 13 (14). A launch: no read more
(11, 7 and 8 reads); 19.3, 14.3 and 17.7 s of guest time on a 360KB floppy
(19.4, 13.9 and 17.2 with the block in the file and nothing reading it; no
launch was timed on this tree before the block).

### 60.8 What else lies in the map's room, and the VGA's module 6KB smaller (2026-12-24)

The VGA's module was 45,760 bytes and is 39,553, held for as long as a game and, with the window open, before
it. Nothing on the screen is other than it was, no per-frame path has an instruction more but where this says so,
and the three table files are byte for byte what they were.

**The map's room (`FFCV_FINEV`, 13,376 then: Event Horizon's cover was 13,368 unpacked, ESCAPEMENT's 13,327; 60.9 has it now) has three
tenants**, `ffvga.asm`'s sections `.once` and `.state`:

| bytes of it | what | while |
|---|---|---|
| the first 1.5KB | what runs ONCE: `FFV_INIT` and all that it alone calls (`FFV_ONCE` ... `FFV_STAY` round each) | until its last act, `ffv_covered`, unpacks the map over them |
| the last 1.7KB | what runs A PALETTE BY STATE (82): `ffvpal.inc`'s code and tables (`FFV_STATE` ... `FFV_STAY`) | the game, of a table that has one: 640K |
| all but the last 1.7KB (`FFCOV_HROOM`, 12,144; the header's `FFM_HROOM`) | help's chunk, notes and glyphs (66) | help is open |
| all of it | the cover's map | the game, of a table that has a cover |

Three rules follow, and each has something that holds it:

- **`FFV_INIT` is called once to a module as it was fetched.** The spine drops the module after every launch
  (`ff_unload`) and fetches or unpacks it afresh; a spine that kept one across games would have to stop.
- **A table has a palette by state or a cover, not both.** `tools/fftable.py` refuses it, and `FFV_INIT` drops the
  cover. (A table with two ends, 111, is the other kind and may have one: ESCAPEMENT does.)
- **Help has `FFH_ROOMV`, 6,656 bytes (8,192 till 121's writer), at the least**: the module does not assemble with less, and
  `tools/fftable.py` holds the pages to it.

The rest:

| | bytes |
|---|---|
| what runs a palette by state, in the room | 1,663 |
| what runs once, in the room | 1,456 |
| the copy of `FFC_FLIP`: 1,928 (`FFJ_BYTESV`) where 3,072 were kept; what only the engine reads is not wanted here | 1,144 |
| the cycles' and the mood's words (54, 32) lie over the palettes by state's: a table has the one kind or the other | 688 |
| the map's room: 13,824 was no table's | 448 |
| wide latch copies: 32 rows of straight code, not 64, begun by an AND and not a compare. Up to 31 rows of more than 14 addresses are some 10 clocks quicker; 42 (a flipper whose pose on the glass is not known) some 20 slower in 13,000 | 262 |
| the displays' two tables stand at the module's 0100h, not on the next 256 line of 255 spare bytes | 240 |
| the displays' source without the clips' own clock and four calls no module makes (`FD_STEPPED`; 208 on the CGA and the Hercules too) | 224 |
| a loose thing's state without what the small cards alone keep of it | 90 |

### 60.9 More zones, none shorter than the ball: 1.8, 3.3 and 4.6KB back (2026-12-24)

A module's room is the biggest table's cover, and Event Horizon's two zones held it up on the ring cards,
ESCAPEMENT's eleven on the VGA. Event Horizon has **three** now, the fewest that are smaller than ESCAPEMENT's,
and ESCAPEMENT up to **twenty** (`FFCV_ZONES`; 20, 18 and 19 are its fewest bytes, each zone's own 30 counted).

**No zone is shorter than the ball** (`tools/fftable.py more_zones`): what a zone costs in a frame is its set-up
where a ball lies in it, and so a ball never lies in more than two. ESCAPEMENT's had lain in three on the Hercules.

**The walk ends itself.** A record behind the last zone lies below every line (`Z_NONE`), so finding a ball's
first zone asks one thing a zone and not two; a ball that comes in from the zone above is on the next one's first
line, and nothing is multiplied by 0; the VGA selects its map mask once, not once a zone (118.2: not at all, the
sequencer stands at it). That is what pays for the
walk being longer.

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon's map | 13,368 -> 9,887 | 13,368 -> 9,887 | 20,316 -> 15,279 |
| ...its block, in the file and a claim | 4,736 -> 3,912 | 4,736 -> 3,912 | 7,002 -> 6,066 |
| ESCAPEMENT's map | 13,327 -> 11,347 | 11,163 -> 10,355 | 17,401 -> 16,229 |
| ...its block | 7,778 -> 7,926 | 7,156 -> 7,268 | 11,004 -> 11,134 |
| the room (`FFCV_FINE*`) | 13,376 -> 11,392 | 13,824 -> 10,368 | 20,992 -> 16,256 |
| **the module** | 40,321 -> **38,513** | 45,040 -> **41,728** | 54,784 -> **50,192** |

The cover's work with rows under cover, the routine run at the same 260 places of a ball with the interrupts off,
before and after, MartyPC's clocks (mean / worst):

| | VGA, `ffv_cover` | CGA, the blit | Hercules, the blit |
|---|---|---|---|
| Event Horizon | 6,300 / 9,464 -> 6,265 / 9,300 | 8,014 / 9,122 -> 7,947 / 8,862 | 12,187 / 13,442 -> 12,100 / 13,182 |
| ESCAPEMENT | 8,108 / 13,112 -> 8,024 / 13,001 | 8,757 / 9,974 -> 8,712 / 9,812 | 12,828 / 14,294 -> 12,840 / 14,204 |

Every read a box can make of all six maps was made on the host against the layer, 200,000 of them, and none is wrong
(`ffocc.py`'s `reads`, which knows now that a box beside all that a zone holds is laid plain).

- **`FF_ABI` is 19.** A table file made before would load and have no cover, and nothing would say so: it is another
  version, and is not listed.
- `FFH_ROOMV` is 8,192, the biggest table's help being 4,931 and a kilobyte of notes.
- **ESCAPEMENT's covers are 45, 13 and 27 bytes short of the rooms.** One that grows stops the build with both
  figures: raise that card's `FFCV_FINE*` by sixteens.
- **`NEEDKB`** counted modules that are gone. Read off `mem_tab` through a launch, and 6 over the most, as 93.6 has
  it: Event Horizon 288, 322 and 408, 640K 302, 284 and 376, ESCAPEMENT 286, 306 and **408: it had said 380 and
  took 400**, so a Hercules between the two would have begun the launch and refused it.

## 61. The skill shot's page, and a plunger that ends a clip (E14)

`sim/DISPLAY-SKILL.md` and `sim/CLIPS-RULE.md` 4b, ported. (This is
section 58's round; the cover took 60 meanwhile.)

**4b.** In `ffe_display`, once an image, after the clip's start: a clip
that shows while the state is `ST_PLAY` and there is a charge stops
(`.cstop`: the words are owed again). The launch's two seconds no longer
cover a pull.

**The page is up** when no clip shows, the state is `ST_PLAY` and no ball
moves (`ffe_held`'s answer for this image) - asked every image the display
looks at its words, holding nothing. While it is up there is no message
(the one showing is taken down), and the status page takes no turn. It is
a KIND of the display's text, 4 (0 an objective, 1 a message, 2 the
pause, 3 an attract page), with the signature

    the wanted lane | the blink << 2 | (the notch + 1, or 0) << 3

where the blink is the lamps' own turn (`[ffe_bk]`: the wanted lane's lamp
and its cell pulse together) and the notch is `(pull - 1) >> 1`.

**What is sent.** Line A is the table file's `PLUNGE FOR`; line B and the
mode's clock are not written while the page is up; dot rows 16 to 23 are
the PICTURE, a fifth thing the engine may owe (`[ffe_dpend]` bit 16, sent
before the words' lines). `ffe_skillpic` makes its eight rows of sixteen
canvas bytes - the arrow's two or dark, three cells of four, two dark -
from the table file's pictures and hands them to `FFV_DTEXT` with AL = 4,
new: the module compares each row with its text layer, stores from the
first byte that differs and marks the span to the last that does, so a
blink is four bytes on six rows and a move of the aim two bytes on four.
It forgets line 2's words (they are not on their rows any more).

- **Coming up**, the picture and the words go onto the text layer at once,
  whatever the frame has left (no ball moves). Left to the frame's budget,
  a row written first showed what the last words had left on it, and on
  the CGA the words took over a second behind the blink's pictures.
- **Coming down** (the kind changes from 4): the rows are sent dark first,
  then both lines and the clock, each as the frame's budget allows, as
  after any change of words.

**The pictures are the table file's** (`FFC_SCENES` #0, `FFW_SKILL`, 224
bytes): the line; six cells of 8 rows x 4 bytes - hollow, bright, dim,
and each with the aim in it; the arrow, 8 rows x 2. `tools/fftable.py`
reads them out of the page's own source (`sim/ffui.js` `SKILL_*`), so the
engine holds none and a table may draw its own. The plunge's objective,
which shows while the ball climbs the lane, is SKILL SHOT / BLINKING LANE.

**Checked** by `tests/flipper/ffe9.py`, whose model now says the page
(from the state's words alone: the clip, the state, the gate, the ball's
place and speed, the charge, the wanted lane, the lamps' blink) and says a
clip is over when the plunger is drawn. A new phase plays it: a ball
saved and served, `launch` to its end, the page for a second and a half,
the plunger held through all four notches to the stop, let go. Beside the
glass's verdict of section 55 (a band is the model's of the last second)
the page has its own: from its first second on, its words and picture are
the model's of the last 5 images - a blink is 6, 5 and 4 images - but for
single images caught in the refresh they are written in.

Measured 2026-12-23 (MartyPC), each card: the page up on 374 to 551
images, both halves of the blink, the aim in each of the three cells and
the arrow, all nine pulls; the page's verdict holds on all three; VGA and
CGA hold every verdict. **The Hercules does not hold the glass's**: beside
the arrival at the other display that section 55 left (6 images), line B
waited more than a second on 4 images after a mode's end (14 in a run made
beside two others). Not found: whether that is this round's (a different
game is played since the launch speeds changed, and an image carries the
plunger's look and the page's tests) or was there. (Section 105.5 found it and mended it.)

## 62. HORIZON standing, the locked probes, and the head's buffer (E14)

**HORIZON on the CGA and the Hercules: nothing to change.** The plates
show the seven targets fallen now and a target's strip is `off` (fallen,
the plate) and `on` (standing). The engine's lamps 6 to 12 are "a target
that is up" (`ffe_lamps`, the bank's bits) and pose 1 is `on`, so every
target that stands is drawn standing at a serve and at a new game as any
lit lamp is. Looked at on both cards: seven standing at the serve; with
the bank poked to 2Ah three stand (O, I, O) and four are empty slots; back
to 7Fh all seven stand. What the owner saw ("the HORIZON letters don't
fall over/change when hit") was the old strips, whose two poses were one
picture.

**The locked probes** (`sim/ffui.js`: the ball's roll frame 3 + 40 i at
the hole's centre, x - 20 + 20 i, 20 lines under it, for i < locks). Three
SPRITES made by `tools/fftable.py` - pose 0 the plate, pose 1 the plate
with that frame of the ball on it, less any pixel under the cover - with a
driver of their own, `FFJK_LOCK` (10): pose 1 while `FFJD_A` < `locks`.
Class SLOW: they go to the glass by the wheel. They change at a lock and
at the third lock's release only, and are looked at in the props' walk,
which the state's hash already starts when `locks` moves: no clock an
image, three compares a walk.

| | VGA | CGA | Hercules |
|---|---|---|---|
| a probe's box | 20 x 13 pixels | 20 x 13 | 40 x 21 |
| the pose store, bytes (was -> is) | 44,480 -> 46,080 (144 of 147 lines) | 18,575 -> 18,965 | 30,736 -> 31,366 of 34,512 |
| `FFC_FLIP`, bytes more | 66 | 66 | 66 |

Looked at on each card with `locks` poked to 0, 1, 2 and 0: none, one,
two, none. (In attract none is drawn: section 65.)

**The head's buffer is 21,504 bytes** (`FFE_HEADSZ`, was 20,480: 42
sectors, still one read). The head - every card's inline chunks - stood at
20,454 with attract's data in; the three sprites' records on three cards
are 198 more. The buffer was the engine's own (it is in the table's room since 85.3), so the price was
1,024 bytes of the engine part on every card: 52,234 bytes of 64KB. The
Hercules, the card with least free at a launch, launches and plays with it.
The head is 20,652 of 21,504 now.

## 63. The round's whole pass, and what it found (E14)

Run 2026-12-23 on MartyPC, on the merged tree: this round's port and
display work, the cover on all three cards, attract, the fine scroll on by
default (the checks turn it off at a launch, `ffe1.py`'s `Game.start`).
VGA figures are floors.

**Two faults the pass found, fixed here.**

1. **The page coming up ran three serves late on the VGA.** Its picture
   and words go onto the text layer at once (61), 26k clocks, and the rows'
   budget had been reckoned before them. What the frame has left is read
   again after them. Late frames from it: 3 of 768 -> 2.
2. **The score never came back after a clip cut by the plunger.** A clip's
   stop owes the glass every row; the score's group is seven rows, 168
   units; a frame of a pull (the ball on the plunger is a contact every
   step, 36k clocks of physics an image) gives 124 to 162. The wait's
   bound (55: half a second of images with nothing written) began again
   whenever FEWER rows waited, and the page's blink writes a few rows six
   times a second - so the score's rows never aged, and the launch clip's
   top seven rows stood over the page for the whole pull (`ffe9.py`, VGA:
   15 images past the second it is given, in every run). The age now
   starts again only when NOTHING waits. VGA and CGA hold every verdict
   after it.

**Two faults of the checks, fixed.** `ffe7.py`'s words check rendered
"the words" from the module's copy of line 2, which the page forgets: with
the ball parked on the plunger it now expects the page's lanes, and looks
at up to eight images for one not caught mid-blink. `ffe9.py` found where
the Hercules's field sits at image 0, when the fine scroll that a launch
begins with may still be on the glass: a run could begin with every band
"not on the glass" (1,606 images of 1,649). It finds it again at image 12.

**The invariants.**

| | VGA | CGA | Hercules |
|---|---|---|---|
| `ffe2.py` step trace, every value | 61,300 steps, all matched | 61,114, all matched | 60,928, all matched |
| `--played`, half refresh / every refresh, images wrong | 0 / 0 | 0 / 0 | 0 / 0 |
| ...the plunger: poses asked, against the rule | 0 to 8, none | 0 to 8, none | 0 to 8, none |
| `--camera`: the top line not the rule's, of 6,144 images | 0 | 0 | 0 |
| ...the ball's line out of the view | 0 images | 20 images, worst 28 lines | 0 |
| `ffe1.py`, 239 images (and again with the fine scroll on) | 0 wrong | 0 wrong | 0 wrong |
| `ffe8.py` | all held | all held | all held |
| `ffe9.py` | holds | holds | does NOT: 7 images |

The CGA's 20 images are the camera's rule doing what `sim/CAMERA.md` says
(0 images differ from the rule): the gap the owner called least important,
met in this game and not in the last round's.

**The Hercules and `ffe9.py`, on a quiet machine**: 7 images of 1,660 with
a band more than a second behind - 4 are the arrival at the other display
in a wormhole's clip that section 55 left, 3 are line B after a mode's
end. With two other emulators running beside it the same run gave 10 to
14: the check's count moves with the host, so the verdict is the quiet
one. It is real, it is small, and it was not there in section 55's run;
whether this round's code or its different game made it was not found. (Mended: 105.5.)

**Late frames, half refresh, of 768** (`ffe2.py --frames`): see the table
after this section's last runs, below.

| late frames of 768, half refresh | VGA | CGA | Hercules |
|---|---|---|---|
| before this round (55) | 4 or 5 | 4 or 5 | 12 to 16 |
| the round whole, before fault 2's fix | 8 | 2 | 18 |
| after it | 12 | 2 | 10 |
| the display's part, clocks a frame, mean / 95th / worst | 10,893 / 49,433 / 68,597 | 6,355 / 18,254 / 50,692 | 6,344 / 18,263 / 57,633 |
| the displays' late pass | 4,654 / 26,939 / 54,614 | 3,057 / 18,823 / 48,943 | 4,842 / 28,519 / 64,241 |

On the VGA the round costs 7 late frames of 768: 2 are the page coming
up, about 4 are fault 2's fix (a group forced through after half a second
of rows waiting, where it used to wait for ever), and one frame of 148k
clocks in the keys' part came with the other rounds' merges and is theirs
to say. The Hercules gained by the same fix: rows that waited were being
retried image after image.

`ffe7.py` whole: music 71, 63 and 61 checks, clips 29, words 7 on the
VGA, the CGA and the Hercules, none failed. A launch, Enter to the first
frame, guest seconds: VGA 19.3 (11 reads), CGA 14.4 (7), Hercules 16.9
(8). The parts, bytes: the engine 52,252 of 64KB (49,156 before the round:
1,024 are the head's buffer, the rest this round's code and the rounds
merged beside it), `ffvga` 40,708, `ffcga` 38,182, `ffherc` 51,266, the
spine 11,586, the shell 27,922; `FLIPPER.O88` 49,373; the table file
260,085; the 360KB disk 306 of 354 clusters (294 before).

## 64. Attract mode

The owner's request (2026-12-22): "When a game is not playing, scroll up at
1x speed, stop at the top for 1/2 second, scroll down, stop 1/2 second,
repeat. Quickly blink all of the option lights in sequences (within their
own groups)". The RULE is the table track's
`docs/plans/floppy-flipper/sim/ATTRACT.md`, which the browser build obeys
(`web/tables/event-horizon/table.js`); this section is what the engine does with it and
where it differs. The code is `apps/flipper/ffattr.inc`, included by
`ffeng.asm` and called from it at marked places (search `ATTRACT`); the
engine holds the interpreter and a table brings its own show.

### 64.1 The table file: `FFC_ATTRACT`

Chunk id 27 (26, which the table track proposed, is `FFC_SHOT`), card
`FFK_ALL`, INLINE in the head: 337 bytes for Event Horizon, of which 237
are `sim/attract.json`'s `chunk.b64` byte for byte (`tools/fftable.py`
`attract_chunk`). The engine finds it in the head's directory by itself
(`ffa_init`): no word of the link block, and no change to the spine.

    +0   byte   1 (the format)
    +1   byte   G, the groups (1 to FFA_MAXG, 16)
    G groups (FFAG_*): bytes n, period, phase, steps, pay; n lamp numbers;
                       `steps` words of mask (bit i = lamp i of the list)
    then THE DISPLAY'S PAGES:
         byte   P
         P x FFAP_SIZE (33): byte FFAP_WHEN (1 = only once a game has been
                played), two lines of FFW_COLS as an objective's are
                (figures by FFWC_*: BEST SCORE's second line is FFWC_HIGH)

The pages ride here, not in `FFC_SCENES` #0 as `ATTRACT.md` suggested, so
that chunk's four words and the link block are as they were. The tool
refuses a show in which a lamp is in no group or in two, one with more
groups than `FFA_MAXG`, or one whose groups are not paid 1 to G. A table
file with no such chunk plays: attract pans, no lamp moves and the display
says what it did. `FF_ABI` is not raised (an older file is still read and
an older engine skips the chunk).

P with bit 7 set (`FFAP_OWN`) is a table that shows its own pages: no bytes
follow, the engine turns them and the table is told which (`[ffa_pgi]`) when its
`PAGEQ` is asked (64.7).

(The page `PRESS H / FOR HELP` was left out until the help pages existed; it
is in since section 66, and the chunk is 370 bytes.)

### 64.2 When it runs

- **The shipped engine opens in attract** (`FFE_INIT`, `[ffa_auto]` = 1), in
  place of the game it used to start: the window's Play brings the table up
  panning, and any key that has no work of its own starts ball 1 (98.1).
- **Five seconds after a game is over**: `5 x FFP_FPS` frames counted only
  while the state is `FFST_OVER`, no clip shows and the game is not paused;
  the count starts again if a clip shows. Enter or R in those five seconds
  starts a game at once, any other key from a second and a half on (98.1).
- **The TEST engine (`FFTEST=1`) opens in a game and never enters attract**
  (`[ffa_auto]` = 0) until its host writes 1 there: every test written
  before attract drives a game from the first frame. `tests/flipper/ffe10.py`
  is run on the SHIPPED engine.
- The scripted path (`FFS_PATH`, a bench's) shows in place of attract's
  image as it does in place of a game's; attract's clock stands meanwhile.
- **The pause (P) holds attract** as it holds the model: the view and the
  lamps stand, the display says PAUSED, the palette's cycles go on.

### 64.3 An image of attract

Once a FRAME (with the ball at every refresh it is still once a frame, on
field 0: the show's pace is the half-refresh one of `ATTRACT.md` at either
rate), in place of `ffe_play` and `ffe_camera`, in the rule's order:

1. **The clock** `[ffa_at]` goes up one.
2. **The view** (`ffa_cam`): leaving for a game, THE MOVE below; else a rest
   counts down; else one step of `FFP_CAM1`'s first speed (`FFPC_S`: VGA 2,
   CGA 2, Hercules 4 lines - one scroll row on every card, with the fine
   scroll or without, section 65), and at
   `FFP_TOP` or `FFP_MAXLINE` the view stands on it, turns and rests
   `(FFP_FPS + 1) / 2` frames (18, 15, 13). On entry the view is left where
   it is and goes up - or, at the top already, rests and goes down.
3. **The lamps** (`ffa_lamps`): two bytes of state a group, a countdown and
   a step. The countdown starts at `period - phase`, so a group steps on the
   images where `image + phase` is a multiple of its period; at a step each
   lamp of the group whose answer changes is DUE (`ffe_due`), exactly as the
   rules' walk asks for it. `[ffe_lit]` and `[ffe_litp]` are "what each lamp
   wants" and "the answer last given" for both sources; in attract
   `ffe_props` makes no walk, so the rules ask nothing.
4. **The display's page** turns every three seconds (`[ffe_msgf]` frames):
   the next of the chunk's pages, one marked `FFAP_WHEN` passed over while
   there is no best score.

No step of the model is taken, `ffe_hide` stands (no ball is drawn), and on
entry every prop that is not a lamp is asked for its first pose - but the
moon, which stands where it is - with any clip, clip waiting and message
dropped.

**What carries the lamps is what carried them in a game.** On the VGA a
lamp is two DAC entries owed to the palette's window (`ffv_lowe`, section
54: 24 lamps fit one window, the rest keep their place for the next); on
the CGA and the Hercules it is a SLOW sprite, the wheel's candidate, told
by `FFV_POSE` after `FFW_PRO` images if the wheel had no time, and at once
when it is out of the view (the picture alone changes). Nothing in a video
module is new. A lamp nobody had time for shows what it showed; its group's
step still counts.

**The entry is spread** (differs from the page, which sets all 44 lamps on
the image attract begins): group `g` is first set on image `FFAG_PAY` of
attract - 1 to 11 for Event Horizon, the tool's cheapest-first order - with
whatever step its countdown has reached. Until then its lamps show what the
game left. So the entry's worst image sets one group (7 lamps at most) and
the show's own 4.

### 64.4 A game begins

- **Any key going down** in attract that has no work of its own (`ffa_keys`,
  98.1; Alt+Enter is the window's and never reaches it; a key held as attract
  begins asks nothing until it has come up and gone down).
- **The view does not cut**: from that frame the pan stops and the view
  goes by the camera's rule 3 (`ffe_zone`, now a routine of its own that
  `ffe_camera` calls too) to the nearest line with the plunger's rest line
  in the zone - `FFP_CAM1`'s top speed that way, the last step whatever is
  left, at once whichever way the pan was going. The lamps and the display
  go on while it travels.
- **The frame the view is there** (`ffa_begin`; the frame of the key, if it
  was there already): `ffe_newgame`, whose full walk gives the lamps back
  to the rules; the frame answers `FFX_NEW`, on which the spine starts the
  table's song from its top; no step in that frame - the next serves ball 1.
- **What is held as a game begins is nobody's until it has come up**
  (`ffa_input`, the last word of `ffe_input`): every bit of the input - the
  plunger's, the flippers', the nudges' - is masked from the frame a game begins,
  in attract or on GAME OVER, until a frame has seen it clear. Space and the
  Down arrow are one bit, as Shift and Z are, so either held keeps it masked.

### 64.5 The display and the music

- The score line is the game's own path: the last game's score, 0 before
  the first. The two lines of words are the page's (`ffa_words` gives
  `ffe_display` a signature with 3 in its high byte; `ffa_text` gives
  `ffe_dline1` the lines): sent when the signature changes, through the
  same `ffe_dcomp` and `FFV_DTEXT` as an objective.
- `ffe_muswant` wants `FFU_ATTR` while attract runs - the song a game that
  is over already asked for, and the song the sound opens with at a launch
  (section 68).

### 64.6 The check, and what attract costs (measured 2026-12-23, MartyPC)

`tests/flipper/ffe10.py` runs the SHIPPED engine, stopped at the end of
every image from the launch's first frame, against the rule worked out on
the host from `sim/attract.json` (not from the engine's bytes): the view's
line, every group's step, what every lamp is asked and what its pose is,
the display's page and the module's text layer, no step of the model, no
ball; every third image the glass - the table at the view's line with each
lamp judged on its own, and on the VGA each lamp's two DAC entries; then a
game asked for with Space held, the plunger under that Space and under the
next press, a last ball left to end, the five seconds, attract by itself,
the best score's page, and Enter. All three cards pass:

| | VGA | CGA | Hercules |
|---|---|---|---|
| images from the launch, then after game over | 480, 440 | 480, 380 | 480, 320 |
| the view | 2 lines an image, 18 at 0 and at 400 | 2, 15 at 0 and at 408 | 4, 13 at 0 and at 624 |
| lamps changed on one image, at most | 4 | 4 | 4 |
| a lamp's pose behind its want, at most | 0 images | 2 | 2 |
| GAME OVER stood | 175 images | 150 | 125 |
| the leave for the plunger (from where the pan was) | 4 images, line 398 | 4, line 404 | 21, line 624 |
| late frames, retraces missed | 0, 0 | 0, 0 | 0, 0 |

**It fails when attract is broken** (five breaks made in `ffattr.inc` and
run on the VGA, each put back): the rest rounded down (17 images) - "the
view is at line 2, the rule's 0" from image 218; a group that never shows
its last step - "group jackpot did not step on image 4"; the plunger's mask
taken out - "the plunger charges (3) under the key that started the game";
four seconds for five - "attract began after 140 images of game over, the
rule's 175"; the best-score page before any game - "the display's words are
0302, the rule's page 0".

**The frame in attract** (`ffe10.py --cost 440`, 448 frames a card, clocks;
the VGA's are floors):

| | VGA | CGA | Hercules |
|---|---|---|---|
| a frame | 136,190 | 159,311 | 187,658 |
| attract's own part (clock, view, lamps asked, queue): mean / worst | 10,498 / 14,751 | 13,451 / 21,256 | 15,490 / 26,105 |
| the palette's window: mean / worst | 6,706 / 7,957 | none | none |
| the rows the pan brings in, before the sync: mean / worst | 256 / 260 | 17,401 / 52,550 | 21,652 / 49,428 |
| lamps written after the sync (`FFV_POSE`'s boxes): mean / worst | none | 5,941 / 26,597 | 13,386 / 46,792 |
| idle, waiting for retraces: mean | 99,503 (73%) | 96,345 (60%) | 118,596 (63%) |
| frames of three refreshes | 0 | 0 | 0 |

The frames with least idle (VGA 16k, CGA 18k, Hercules 24k clocks) are the
ones a page of words turns in. Nothing is shed: the wheel and its
promotion carried every lamp within two images, so `FFAG_PAY` is used for
the entry's spread alone.

**Three things the check found that are not attract's:**

- **A launch's second and third frames are long** (VGA 161k and 85k PIT
  counts against 34k; the same in a game before attract: 178k and 85k on
  the test engine). `ffe10.py` does not judge the first three frames.
- **The wheel shows a lamp a refresh early.** A lamp it commits is on the
  glass while the image before is still shown, so a picture check that
  holds the whole glass to one state (`ffe1.py --look`'s) calls attract's
  images wrong on the CGA; `ffe10.py` judges each lamp's box on its own, as
  `ffe2.py --played` does.
- **A lamp on the view's edge rows can show two poses for one refresh**
  (CGA: 7 of 160 images read in the first pan, 5 of 126 in the second; the
  Hercules none in these runs): the wheel commits to the NEXT image's view,
  so the scroll row the view is about to lose keeps the old pose for the
  refresh the old view is still shown. Two lines of a lamp at the view's
  bottom or top edge, a sixtieth of a second, while the view pans. It is
  the wheel's in a game too; counted by the check, not failed. *(Section
  118.15: a commit is of the view shown as well as of the next, the lamp is
  whole, and the check fails one that is not.)*

### 64.7 640K's attract: a PC left alone (2026-12-23)

The design is `k640/ATTRACT.md`. The player is the engine's, as above; the table's
side is `ffk640t.inc` (300 bytes with its places in the walk) and the show
`k640/kshow.py` makes (10 groups, 332 bytes, four lamps on one image at most).

**The model's own state is dressed up**, so nearly all of it is code a game has
already: as attract begins the model is reset and put at the keyboard
(`FFST_WAIT`), and each leg of the pan gives it the cards of a level - none, the
first of each, the second, the third, and the third in SCREEN SAVER. The look, the
runs that are awake, the slots' light, the bar that blinks, the H and the A that
go down by themselves when nobody is there follow, and the tune's fitting (the
SOUND card's). The step clock is run by hand, four a frame. A leg begins on the
image the view comes to rest at an end. The lamps alone are the show's: `ALAMP`
puts them in `[ffk_lit]`, which each card shows by its own way, and the chips
(numbers from 64) in `[ffs_drops]`, on every card.

**A game waits for the show to be out of the way.** A look is seven images on the
VGA and the chips stand up two an image, so the table resets its model as the view
LEAVES, and asks for 16 images before the game may begin: `[ffa_wait]`, which the
engine counts down at the plunger's line (`ffa_begin`; 0 for Event Horizon, whose
attract is as it was). From the foot of the table a game begins 0.5 to 0.8 s after
Enter.

What went into the engine: `FFAP_OWN`, `[ffa_wait]`, four names on the export
list, and a lamp's number is no longer fenced there but by the table that has it
(Event Horizon's `ffx_alamp`): 32 bytes. `FF_IFACE` is as it was. The displays' pages
are drawn in what a frame has left, as with a ball on the move (`HELD` answers so in
attract): in the engine's own place for a held ball two to seven frames in 1,450
were late.

`tests/flipper/ffe17.py` (`flipper-k640-attract-<card>`, on the shipped engine) holds
it to the rule image by image, and `--games` (`flipper-k640-attract-games-<card>`,
the test engine) begins a game at each leg: 3,000 steps are `ksim.py`'s, over what
the leg and the game before it left, and its first images show no pose, look or
palette entry that a game begun without attract does not. With the look left out of
one leg the first is red, with the reset at the leave taken out the second.

| 6 legs, clocks as the guest has them | VGA | CGA | Hercules |
|---|---|---|---|
| images | 1,308 | 1,314 | 1,014 |
| late | 2 | 0 | 0 |
| a lamp's pose behind its want, at most | (colours) | 3 images | 4 |
| Enter to the game, at the foot; at the top | 17; 32 images | 18; 32 | 20; 37 |

(The CGA and the Hercules lose one or two in some runs: a page's turn, sent on a
clock that is the disk's phase. VGA's are the module's writer going over a page
that is new all over.) Not done: the POST clip as leg 1 begins.

## 65. The fine scroll is on by default, and what it does

The owner (2026-12-23): "we can set smooth/fine scrolling to be the default
too I think; that has worked everywhere I tried it and a smooth scroll is
better than a jerky one."

**The default.** The settings record a disk has none of is made with
`FFY_SET` = `FFS_FINE` (`ffshell.inc`, the one place a default is made: the
spine hands `FFY_SET` to the engine as it is, so the window's box and the
game agree by construction). The box and the S key still turn it off. A
record already saved keeps what it says (`FFY_VER` is not raised: it would
throw the disk's best scores away). The VGA has no fine scroll: its box is
greyed and its module never reads the bit.

**What it did in a game until section 67: nothing that moves.** `ffv_fine` (ff6845.inc)
sets R5 so the picture is drawn lower by the lines of the scroll row not
yet scrolled: `rows' lines - 1 - (line mod rows' lines)`. Every speed of the
DEAD ZONE camera is whole rows on both cards (CGA 2, 4, 8, 16 of 2-line
rows; Hercules 4, 8, 16, 28 of 4-line rows), so the view's line is always a
multiple of a row and R5 never changes: with the option on the whole
picture sits ONE line lower on the CGA and TWO on the Hercules, for the
whole game, and scrolls exactly as it does with the option off. Section
49's "nothing to show" still holds for play.

**Attract's pan is a whole row an image on every card**, fine scroll or not
(the CGA 408 lines in 204 images, 6.8 s; the Hercules 624 in 156, 6.3 s; the
VGA 400 in 200, 5.7 s: `ATTRACT.md`'s). For a day `ffa_cam` panned HALF a row
with the fine scroll on, and the owner found 13 s a pass too slow ("6s is
about right", 2026-12-23): that branch is gone, and `tests/flipper/ffe10.py`
holds the view to a whole row an image.

**The tests.** `ffe1.py`'s `Game.start`, which every older check launches
through, turns the fine scroll off after the launch (they judge the picture
without R5's line or two); `ffe1.py` itself still turns it on for its
fine-scroll images. In play the default is covered by those images, by
`ffe10.py` and since section 67 by `ffe12.py`.

**What would make it show in play.**

- *A slowest speed of half a row*, not built, the camera's speeds being the
  owner's chosen feel (CGA 1 line an image, Hercules 2; or 1
  line on the Hercules). The engine's side is the speeds' table in
  `tools/fftable.py` and the rule's "whole row" rounding in `ffe_zone` and
  step 9; the modules already take any line. It costs nothing a frame (one
  R5 write, 2 `out`s, on an image the view moves) and changes how the
  camera settles: it would creep the last lines where it now stops a row
  short of the zone's edge. The trace of the camera (`ffe2.py --camera`)
  and `sim/CAMERA.md` would change with it.
- *The same speeds, placed every refresh*: built, in an order of its own:
  **section 67**. It is what the option does now, on both cards.

**Probes locked when a game ended are not shown in attract** (section 62
left it open): they are props that are not lamps, so the entry asks their
first pose. `ffe10.py` ends its game with two locked and holds every such
prop to its first pose on every image of attract (Hercules: poses 1, 1, 0
while GAME OVER stood; 0, 0, 0 from the image attract began).

## 66. The help pages

The owner (2026-12-22): "When they hit H, show a set of help screens they can
page through ... draw this rect of the board at this spot on screen and then
text beside/above/below that art". The pages, their items and every byte of
the chunk are the table track's `docs/plans/floppy-flipper/sim/HELP.md`
(written by `sim/ffhelp.py`, which also draws the reference). This section is
where that runs in the game.

### 66.1 Who runs it

**The spine, in a loop of its own** (`flipper.asm` `ff_help`), between two
calls of `FFE_FRAME`. While help is open the engine is not called at all: no
step, no camera, no clip, no message, no attract clock, no wheel - every one
of those moves in `FFE_FRAME` and nowhere else, so "the game stands" needs no
code and cannot be got wrong by a later feature of the frame. (The other
route, attract's "no step, no ball, the view not moved" path inside the
frame, runs the display, the wheel, the rows and the ball's compose over a
screen that is not the table's, and each would have needed its own test.)

- **H going down** opens it, from any state, when the table's file has pages
  (`FFC_HELP`); in a table with none nothing is looked at.
- **Left arrow, Left Shift, Z**: the page before. **Right arrow, Right
  Shift, slash, M**: the page after. They wrap. **H or Esc** shuts it. All on
  the key's going down, off the key map and the typed keys as a frame's are
  (section 22); every other key is read and dropped.
- It opens at the page it was last shut on (`[ff_hpage]`, for a launch).
- **A key pressed under help is nobody's until it has come up**: the keys
  down as help shuts that were not down as it opened are kept out of the
  engine's map, and out of the typed Esc and F that leave, until each is
  seen up (`[ff_hmask]`). A flipper held right through is still held.
- **A lost release never leaves a typed key dead.** The key map is advice
  (SPEC.md 9.7): a key whose break is lost reads as down, and its next press
  is then no edge in the map. A key that is held types again within half a
  second and ten times a second after, so a code typed after 0.77 s with none
  (`FF_SILENT`, 14 ticks) is a press whatever the map says: for help's own
  keys, for H in the game, and for a key left masked at the shut
  (`ff_fresh`). What a held key typed during the disk's read or a page's
  drawing does not count. A Shift types nothing: one whose break is lost
  comes right when it is next pressed and let go, as in a game. So a flipper
  Shift held as help opens, let go under it and its break lost, is up when
  the game goes on until that Shift is tapped; it cannot be told from one
  still held, which has to stay up (a ball may be cradled on it).
  **Met, and not explained:** on MartyPC's VGA H's break was not seen in
  about one run of the check in four, always the same one (the same guest
  clock after it, to the cycle), and in none of 500 random releases or 120
  openings made to look for it. Every break traced reached int 09h, one of
  them 20k clocks late behind a typematic repeat.
- The sound is paused as P pauses it (`fs_pause`) and goes on when help
  shuts, unless P had it paused already.
- The engine loses its H key (`FFS_SLOW`, the scripted path at half speed):
  the setting stays for a host that writes it, the key does not.

### 66.2 Where the code and the bytes are

**The drawing is in each video module** (`apps/flipper/ffhelp.inc`, included
by `ffvga.asm` and `ff6845.inc`): one verb, `FFV_HELP`. A part of its own
would be fetched into a claim, and a Hercules game holds all eight; and the
code needs the module's own picture, poses, start address and palette.

| AH | FFV_HELP |
|---|---|
| `FFHV_OPEN` 0 | DX = the claim that keeps the VGA's memory (0 on the others). The chunk and the glyphs are in the module's room (below). -> CF = 1: not a chunk this build reads, and nothing has been touched; else AL = the pages |
| `FFHV_PAGE` 1 | AL = the page, from 0: drawn |
| `FFHV_SHUT` 2 | everything back, and the cover's map |
| `FFHV_MEND` 3 | the cover's map alone (a read into the room failed) |

**Nothing is kept for help during play but its code and 16 bytes of
directory.** The chunk (`FFC_HELP`, 28, card `FFK_ALL`, stored) is read when H is
pressed, into **the module's room: the cover's fine map** (section 60;
10,368 bytes on the CGA, about 10,100 on the VGA, the Hercules's 16,256: 60.9), which is made from bytes that stay in
memory and is made again when help shuts. The kernel's 760 bytes of glyphs
are copied behind it then too (`OSAPI_FONT_GLYPHS` is legal inside a
bracket, SPEC.md 53.7), and the module's own notes. No claim, on any card.

**The disk.** One read of four clusters each time help opens, so the game's
disk must be in the drive, as it has been since the launch read it. **It is
asked whose disk it is first** (`OSAPI_FILE_HERE`, `OSAPI_FILE_GOTO_QM`): a
file read by itself trusts the volume it knows, and with another floppy in the
drive it read that disk's clusters, and the kernel's read-ahead then kept them
after the right disk was back (met by `ffe11.py`; SPEC.md 18.9.1.1). When the
disk is not ours, or the read fails, help does not open: the display says
`HELP NEEDS THE / GAME DISK` for about three seconds and the game goes on.
Keeping the chunk instead would cost 3.3KB (packed) to 4.4KB of every game on
the card that has 41KB free, to save about a second on a key pressed a few
times.

The room is at a paragraph (`FFM_HROOM` in the module's header) so that the
spine reads the chunk at offset 0 of a segment over it (`OSAPI_SEG`,
`SEG_SUB`, asked once a launch).

### 66.3 The screen, a card

**CGA and Hercules.** A page is written straight to the glass: the ring
cleared, the start address 0, R5 as the mode leaves it. Shutting is
`FFV_SHOW` at the line the view was at, from the picture in RAM, and the
ball's old footprint forgotten, so the next image draws it whole.

**VGA.** A page is 200 lines at line 619, the memory's last (600 until ESCAPEMENT: 116.1), over the compose buffer, the save
areas and the pose store. **All 64,000 bytes of those lines go to one claim,
taken when H is pressed and given back when help shuts.** A VGA game has
about 147KB free on a 640KB machine and six of its eight claims, so the
claim is there *(a table with a cast lends its own when it is not: 121.5)*; saving the lines whole costs 4KB more for a few seconds than
picking out the poses, and makes "the video memory is what it was" one copy
instead of a list of rectangles. The ball is taken off the table by the box
it already keeps, and the pixels it covered go behind the 64,000 bytes, so
no state of the ball's moves. When the claim cannot be had the display says
`NOT ENOUGH / MEMORY FOR HELP`.
The first page is drawn before the start address moves to it; a later one is
drawn on the glass.

The two routes not taken: reading the two pose bands from the table file
again on shutting is two reads and two unpackings with the player waiting to
play on, and leaves a game with no poses when the disk has gone; building
the page in the table's own lines needs the same save for them.

**The pictures are the table as the card holds it when help opens**
(HELP.md). A prop whose change the VGA still owes to lines out of the view is
shown as those lines are; on the ring cards the picture is brought up to date
first.

### 66.4 The lamps

A page's list lights those lamps and darkens the rest, on every card, through
what already shows a lamp: on the VGA `ffv_posereq` and the palette's window
(two windows, waited for before the page is drawn); on the ring cards the pose
asked for and `ffv_fresh`, which puts it in the picture the page is copied
from. The poses the engine last asked for are kept in the room and asked for
again on shutting, so the engine's belief is never wrong. The table's mood
is lifted and put back the same way (the VGA's 64 colours, the CGA's
intensity, an EGA's palette: 97.6).

**The palette's cycles turn** while a page stands: the spine waits a retrace
and calls `FFV_PAL` with one refresh gone. DAC 240 to 243 take the chunk's four
colours as help opens.

### 66.5 What the engine has

Two refusal lines, the same for every table, and a word the spine sets to show
one (`FFE_NOTEP`, in the engine's header: low byte which, high byte the frames it
stays, counted down by `ffe_display`). A table that draws its displays itself
(640K, section 86) has it over its page, as it has the pause.

### 66.6 The check, and what it costs (measured 2026-12-23, MartyPC)

`tests/flipper/ffe11.py` (rows `flipper-help-*`) runs the shipped engine:
refused with another disk in the drive and, on the VGA, with no memory;
opened from attract, all ten pages forward by each of the four keys and one
back; H, M and H with the map holding each down; opened on a paused ball with Lights Out running; opened with a ball in
flight, four pages back, shut with Esc held. Each page, on the glass and in
the card's memory, is `sim/ffhelp.py`'s own `render()` of the chunk in the
table file, over the table as the card holds it; that table is the plate with
every prop as the engine has it and the page's lamps lit; and after help the
engine's segment (but the keys' map), the game's claims, the cover's map and
the VGA's 262,144 bytes are what they were, the ring cards' picture is the
table as the engine has it, and 58 images of play are right. All three cards
pass.

**It fails when help is broken** (five breaks, each put back): one line of the
VGA's 200 not restored - 80 bytes a plane at line 799; the ball's old footprint
kept on the CGA - no ball under the pause, 18 of 18 images; Esc's mask not
set - the game leaves; the kept poses not asked for again - 834 pixels of the
picture, 58 of 58 images; `FF_SILENT` made endless - M with its last break
lost turns no page.

| guest time (MartyPC; the VGA's are floors) | VGA | CGA | Hercules |
|---|---|---|---|
| H to the first page whole, the drive's motor stopped | 1.36 s | 1.27 s | 1.29 s |
| ...of it the disk: whose it is, then the read | 0.36 + 0.59 | 0.43 + 0.59 | 0.35 + 0.59 |
| ...unpacking 4,440 bytes | 0.05 | 0.05 | 0.05 |
| ...before the page (the VGA: 64,000 bytes kept, two palette windows) | 0.20 | - | - |
| a page drawn, the ten | 0.16 to 0.24 s | 0.20 to 0.29 s | 0.30 to 0.41 s |
| shut: the game's screen back, then the cover's map | 0.22 + 0.07 | 0.15 + 0.07 | 0.26 + 0.10 |

Opened again soon after, the kernel's read-ahead has the sectors and H to the
page is 0.4 to 0.7 s.

**Bytes.** In memory for a whole game: the video module 1,328 more on the VGA,
1,080 on the CGA, 1,116 on the Hercules; the spine 706 and 63 of bss; the
engine's part 100. While help is open: the VGA's claim of 64,384. On the
disk: the chunk 3,256 bytes stored (four clusters), the package 3,494 more.

### 66.7 Not done

- A page turned is seen being drawn, a fifth to two fifths of a second: the
  screen is cleared and filled down. On the VGA it could be drawn out of
  sight only with a second claim.
- A lamp the VGA shows is colours, so every lamp of the table follows the
  page's list; a prop still owed to lines out of the view (a scoop, a
  spinner) may show its last pose in a picture.
- Not run: kern_mega, a real machine, a real card's palette. (86Box: 97.7.) A table with no
  pages is checked by taking Event Horizon's away.

### 66.8 Whose the words are, and 640K's

**Nothing of a table's help is in the package**: `ffhelp.inc` draws what the
chunk says, and every word, picture's place and glyph is in the table's file.
A table's tool answers `help_words()`: the chunk's bytes, or None for a table with
no pages. Event Horizon's are `sim/help.json`; 640K's are made at every build by
`k640/khelp.py`, five pages in 2,176 bytes: the keys, the bus and the cards,
the parts, the drive and its programs, Turbo with the switch and the tilt.

- **Each page has a look of the table's own** (byte 3 of the chunk 2; section 98.2):
  640K's five are MONO, CGA, EGA, VGA and Turbo's, whatever look the game is in.
- Its pages list no lamps: which are lit is its own code's to say, and they stand
  as the game has them.
- The notes behind the chunk keep a pose for each of the 104 sprites a small card
  may have (`FFJ_MAXSPR2`).
- `ffk2.py --pages [card]` holds them to `sim/ffhelp.py`'s own `render()` over the
  table as the card holds it, on the three cards, from a game in MONO, one whose VIDEO
  card has just gone in, Turbo and attract; every colour of the VGA (all but the
  ball's sixteen) and the CGA's glass to the page's look, and to the game's when help
  has shut; and then what `ffe11.py` asks: the claims, the VGA's 262,144 bytes, the
  picture and the engine as they were, and 128 images after it right.

## 67. The scroll in half-steps (CGA, Hercules)

The owner (2026-12-23), of a camera step shown as two: "If we can afford
doing this then yes, we'll do it." At half refresh an image stands for two
refreshes, so a view that moves 2 lines an image moved 2 and stood. Now it
moves 1 and 1, at the same speeds: the CGA's 2 lines as 1 + 1, the
Hercules's 4 as 2 + 2, any larger step halved. The camera's line per image
(section 49) is the same number it was.

### 67.1 What is shown when

Image N's work ends before the rise it is presented at, P(N); the view's line
goes from L(N-1) to L(N), the ball from b(N-1) to b(N).

| refresh | the view's line | the ball |
|---|---|---|
| from P(N) | H = (L(N-1) + L(N)) / 2 | halfway from b(N-1) to b(N) |
| the one after | L(N) | b(N) |

**The half-step is at the image's own present, not at the rise before it.**
Section 65 described the other order - the half line shown at the rise
BETWEEN two images, with the rows it gains written before that rise. Priced
on the replayed game (67.5) it could not be had: the model's steps are not
over in time. Shown at P(N), everything the half-view needs is what the
image has ready anyway, and nothing new has a deadline before the rise. Its
price: **a moving view, and the ball in it, reach their line one refresh
later than before** (17 ms on the CGA, 20 on the Hercules). A view that
stands is as it was, to the refresh.

**The ball needs a second write**, and has one. Left where it was, it would
ride the table for the half-view and come back: on the glass it would move
by half the camera's step against its own way, every refresh, whenever the
view follows it - 4 lines on the CGA and 9 on the Hercules at the mean, 12
and 14 at the most. That is the shake section 8.2 refuses. So the ball too
is drawn twice, at the midpoint (the same frame of the ball, the mean of the
two places it is SHOWN at, which holds the plunger's ride of 58.3) and then
at its place.

### 67.2 Which images

`ffe_half`, before the ball is composed. All of: the fine scroll on
(`FFS_FINE`), half refresh, a ring card, the view moved. Then

- **no ball drawn in this image or the last, or a ball that has not moved
  on the table**: the view alone is halved. One box as before; the ball
  moves with the table, which is where it is. Attract's pan is this case,
  and goes through the same frame with nothing of its own, whatever step it
  has;
- **a ball that moved**, and a step the card halves (`FFK_HMAX` in the card
  block, the largest half-step in lines): both boxes are composed before
  the present, when the clock says there is room: the time since the last
  present, two composes by what the last timed image's took, and
  `FFE_HMARG`, inside two refreshes. When there is not, **the image is shown
  as it always was**: L(N) and b(N) at P(N), one step. The CGA halves every
  step it has. **The Hercules halves all but the chase's 28 lines** (67.5),
  and there the clock is not even read - but on a machine with time to spare (101.5).

**The Fine scroll option turns it on and off on both cards** (the owner,
2026-12-23), and its default is on. Off, no image is halved: every image is
composed and shown by the path that was there before this section, and R5
stays at the mode's own.

### 67.3 The second half, in the next frame's time

`ffe_sec` does what is pending ([ffe_hf]) when the beam allows. It is asked
after the keys, after every second step of the model, before and after the
view's rows, and until nothing is pending before the present (or before
another half-view is asked for):

- **the view** (`FFV_HALF`, CX = 1): L(N)'s start address and R5. The 6845
  takes both at the end of the frame it is showing, so they are written any
  time after the half-view's frame has begun and land together at the next
  one. Nobody waits for a rise. Past the last safe moment they are not
  written at all: the half line stands a second refresh and `FFV_FLIP` sets
  both for the next image;
- **the ball's second box** (CX = 2, AX = the time): after the beam has
  passed its last line in the half-view and before it reaches its first in
  the next refresh - a window of more than half a refresh, which the module
  works out from the box itself when it is composed (`ffv_hwin`). A step is
  5k clocks and a strike 21k, so the looks do not miss it but in a frame
  with 90k of rows; then the box waits until the beam has passed again.

Both looks and writes are made with interrupts off.

### 67.4 In the ring

*(Section 90: rows the ring already holds are not written, and some are written ahead.)*

- The rows of the whole step are written before the present and, past the
  CGA's slack, just after it, as before: the half-view shows none of the
  latter (a step of 8 rows up or 12 down is at most 6 past it, and the
  slack holds 6).
- **The CGA's next rows.** The next image's rows can be written while the
  half-view is still on the glass, and on the CGA (6 rows of slack) they
  can fall on lines it is showing: at the view's foot going up, at its top
  going down. `ffe_rowsw` asks the module (CX = 3) for the count at which
  the beam is past them, less the time of the rows that go first and fall
  on none, and waits for it. The Hercules has 13 rows and never meets it.
- `FFV_BALLC` with `FFG_HALF` clips to the half-view, and with `FFG_BOX2`
  composes into a second pair of buffers, leaving the first pair's boxes to
  `FFV_BALLW`. Both boxes are made from the picture as it is for image N,
  so a flipper's new pose is in both, and the lines owed to the glass are
  paid at P(N) as before.
- The displays' late pass (55) treats the midpoint as a third place of the
  ball. The wheel's candidates already avoid all that lies between two
  places of the ball (19), and the wheel runs after the last image's second
  box is down.
- `FFV_SHOW` forgets a half-view and a second box. Whatever else takes the
  glass while the engine runs calls `ffe_sdrain` first. The help pages (66)
  need not: the engine alone writes what is owed, it does not run while a page
  is up, and shutting help is `FFV_SHOW` - what the engine still has down as
  owed is then the whole line, which is right, and no box.

### 67.5 Measured (2026-12-23, MartyPC)

The replayed game of `ffe2.py --frames`, 768 frames at half refresh, the test
engine; the engine before this section run beside it by the same script.

**The price, before it was built.** The view moves on 348 of the CGA's 768
images and 327 of the Hercules's. With section 65's order (the half-view at
the rise between two images) the rows alone would have made that rise on 84%
and 70% of them, with the ball riding the table; with a second box for the
ball, 50% and 25%.

**Images halved** (three runs a card, the ball's second box with every one):

| step, lines | CGA | Hercules |
|---|---|---|
| 2; 4 | 37 to 38 of 40; 93 to 96 of 98 | -; 39 to 40 of 41 |
| 8 | 89 to 91 of 97 | 54 to 56 of 59 |
| 10, 12 | 15 of 15 | - |
| 16 | 63 to 69 of 97 | 84 to 87 of 92 |
| 20, 24 | 0 to 1 of 1 | 0 of 1 |
| 28 (the chase) | - | not tried: 134 |
| all | 301 to 306 of 348, **87%** | 179 to 181 of 327, **55%**; of the steps below the chase **93%** |

**Late frames of 768:**

| | the engine before | fine scroll on | off |
|---|---|---|---|
| CGA | 2, 2, 2 | 4, 3, 5 | 4, 3, 3 |
| Hercules | 15, 12, 12 | 23, 17, 16 | 18, 12, 15 |

The Hercules's count spreads by six from run to run of one build. Its late
frames are the chase's: seven rows, 56k to 90k clocks, before one wait.
**The chase is left whole because of them**: where it was halved whenever
the clock allowed (17 to 19 images of its 134) the runs gave 26, 19 and 25.

**Clocks a frame**, the mean over all 768: on the CGA 12k less idle (63k
before, 51k now), 7k on the Hercules (67k, 60k): a second compose of 16k and
20k and a second box of 7k, on the images that have them. Off, about 1k on
either card: the looks that find nothing to do. On the VGA, whose frame
only makes those looks, 9 late before and 10 now, one run each.

### 67.6 The check

`python3 tests/flipper/ffe12.py [cga|herc]` replays that game and reads THE
FINISHED FRAME OF EVERY REFRESH: after the present the table from the half
line with the ball halfway, a refresh later the table from the whole line
with the ball at its place, pixel for pixel but for the displays and any
sprite changing pose. Then the option off (no image halved), attract's pan,
and that pan made to go at 16 lines an image, where no step of the model
keeps the CGA's rows from the half-view's lines. 512 images of the game a
card: no torn frame. Attract's pan was read at half rows and at whole rows
an image: every image halved, none wrong.

One thing it counts and does not fail, which the engine before does too
(the Hercules 4 images of 508 in either; the CGA 0 or 1): at a present
the ball's box can be written after the beam, when sprites' lines went
first (52).

**Broken on purpose**: R5 of the whole line in the half-view (7 of 238
frames wrong, by up to 14,000 pixels), the second box written whatever
the beam (19 of 109), the CGA's rows not waited for (4 of 178 in the fast
pan).

**640K too** (`ffk2.py --halves`; a loose thing that moved is judged as a sprite
that changes pose is, and counted, for its lines too can be behind the beam for a
refresh, view standing or not: the same look at every refresh, over its own
game, with the loose things and the second box over them). It needs nothing of its
own: all of this is the engine's and the module's. 248 images a card: halved 57 of
57 steps on the CGA, 38 of 42 on the Hercules (its 21 steps up to 24 lines, and
those where the ball lies on the table), no frame wrong but one of 488 on the CGA
in one run of four, 20 pixels in an image whose work ran past the first rise.

Not judged by eye on a monitor, and not run on a real 6845: that the start
address and R5, written in the middle of a frame, land together at the next
one is what MartyPC does and what the design rests on.

## 68. The launch's song, the lamp pairs and the suite's rows (2026-12-23)

### 68.1 The sound opens with the song wanted

At a launch the spine started the table's song and the first frame cut to the
attract song at the next bar: a bar of the wrong song, every launch.
`FFE_INIT` now answers CL = the song the engine's first frame will want
(`FFU_ATTR` where the game opens in attract; 0FFh, the table's own, in the
test engine and in a table with no attract). The spine puts it in
`[ff_muscur]` and `ff_sndopen` opens with THAT song:

- **`ff_sndwant`** plays `[ff_muscur]`'s song from its top. One that is not
  the table's own is opened as a cut away with the table's song held at its
  top (`[ff_cutin]`, `[fs_hseg]`, `[fs_hord]`), so `ff_music`'s way back
  (`fs_back`) finds it. A song the table left out is the table's own.
- **`ff_sndopen`** (the launch, and N's change of device) ends in
  `ff_sndwant`, so N reopens whatever plays then, not the table's song.
- **`ff_sndsong`** is the table's song: a new game (`FFX_NEW`) alone.
- **U** (`FFX_MUS`) ends in `ff_sndwant` too; while the music is off
  `ff_music` still notes what the state wants.

Checked by `tests/flipper/ffe10.py` on the shipped engine: at the launch,
before the first frame, `[fs_mseg]` is the attract song's and no cut waits;
again after the first pan's images and after an N. With the spine opening the
table's song instead it fails at the launch (the table's song playing, and a
cut waiting in the images after).

### 68.2 Two lamps whose boxes met showed each other lit

On CGA and Hercules a lamp's lit pose is cut from a picture with EVERY lamp
lit, and its dark pose is the plate. Three pairs of lamps had boxes that met
with the other's pixels inside (bonus 3X and 4X, 5X and 6X, the first lock
and the first mode: `sim/props.py`'s `LAMP_SHARED`; its other rows are a
lamp beside a slingshot, a spinner or a scoop, whose box the builder's cut had
already taken clear). `ffv_remark` cannot put that right: whichever of the two
is written last, one has the other's pixels from its lit strip. **Seen on
MartyPC** (`tests/flipper/ffe13.py`, before the fix): with one of a pair lit
and the other dark, the dark one had 19 pixels lit on the CGA (bonus pairs)
and 2 (mode beside lock) - and a multiplier of 3 is exactly 3X lit, 4X dark.

**The fix is in `tools/fftable.py sprites`**, not the engine: in a lamp's lit
pose a pixel inside ANOTHER lamp's rectangle (`lamp_places`: round its two
palette entries on the VGA's plate) and outside its own stays the plate's.
The cut to what a pose changes then takes the two boxes apart, so they leave
`FFJ_PAIR` and are the wheel's. Five strips narrow by a byte or more (and
lose two lines, lock 1's on the CGA); the pose store is 152 bytes smaller on
the CGA and 218 on the Hercules. The VGA's lamps are palette entries and are
unchanged.

`ffe13.py` puts each pair through all four combinations, each lamp changed
last in turn, by attract's own path (the show replaced in the guest by one
group of the two), and holds both lamps' pixels on the finished frame: CGA
and Hercules, 27 changes each, none wrong after the fix.

### 68.3 The checks are suite rows

The checks under `tests/flipper/` are `soak` rows in `tests/suite.py`,
`flipper-<name>-<card>` (`soak -k 'flipper*'`): the picture, the trace, the
played game, the camera, the pause and keys, the states, the clocks, the two
displays, the cover, attract and the lamp pairs. The disks are `wants=`; the
test engine's are `build/fftest/event360.img`, `640k-360.img` and `escape-t720.img`, a
`Makefile` rule that asks
the private tree's own make (`BUILD=build/fftest FFTEST=1`). The rows run
with `FF_NOBUILD=1`, so no script builds under another row. `ffe1.py` and
`ffe2.py --played` now exit 1 on a wrong image (they only printed it), and
`ffe6.py` waits for `ff_unload` on a breakpoint: with `bp_trace` it saw no
hit and said Esc had not left. (`flipper-displays-herc` was red then, `ffe9.py`, section 63;
105.5 mended it. No row is red for a known fault; `flipper-played-herc` can go red at every
refresh, rarely: 105.6.) 640K's are `flipper-k640-*`
(`ffk2.py`: the trace, the played game, its looks, its help pages, its half-steps) and `flipper-turns-herc`
(`ffe14.py`, section 85.3), ESCAPEMENT's `flipper-esc-*`. Section 97's rows came after. Not rows: `ffe7.py`'s `fm` arm, and
`--frames`, `--cost` and `--poses` of either, which measure and judge nothing.

## 70. A second table

640K (`docs/plans/floppy-flipper/k640/`) has its own ball step, held states,
rules, constants, props and events. **There is one engine, and what is 640K's
own is in its table file**: sections 84 and 85. (It was built first as a second
engine in the package, assembled from the same source; that made the package
grow by a table's code and an engine for each table, and is gone.)

| | |
|---|---|
| `ffk640.asm` | the program: names the parts below and the hooks |
| `ffk640a.inc` | 640K's half of `ffabi.inc`: its `FFQ` and `FFO` lists, region ids, states, clips, cards, programs, events 40 to 68 |
| `ffk640.inc` | the step: its patches, the held states, the captive ball, the round bodies, `ffp_ball_step`, `ffp_step`, its reset |
| `ffk640r.inc` | the rules, `ffp_rules` |
| `ffk640d.inc` | the model's state that only it has |
| `ffk640p.inc`, `ffk640v.inc`, `ffk640c.inc` | its half of the frame: the props' walk, the loose things, the lamps, the colours |

Event Horizon's are `ffeh.asm`, `ffeha.inc`, `ffehp.inc`, `ffrules.inc`,
`ffehf.inc` and `ffehd.inc`, on the same terms. 640K has besides `ffk640w.inc` (its
displays, 87), `ffk640s.inc` (88) and `ffk640t.inc` (its attract, 64.7). ESCAPEMENT's, the
third table's, are `ffesc.asm` and `ffesc*.inc` (110 to 116), EIGHT WAYS' `ffoc.asm` and `ffoc*.inc` (120).

## 71. A table's description and its file

### 71.1 A table's description

`tools/fftable.py` builds a table from the NAMES of its own module; another
table is a module that puts its own in their place (`use()`) and calls the
same `build()`. `tools/ffk640.py` is 640K's and `tools/ffesc.py` ESCAPEMENT's (112); its
head says where every input is. Nothing it needs is typed twice: `k640.table.json` and `.bin`,
`ksim.build_constants` for each rate, the art's plates, strips and runs, the
ball's JSON. `clip_blob()` or `attract_chunk()` answering None is a table with
none, and the spine loads one so (no clips' claim). `--build DIR` is where the
table's linked code is.

It refuses a table when the model has a constant the table's code does not
name, or the code names one the model lacks; when an event, state, region id,
clip, card or program has another number there; when a chip is off the grid of
8 by 3; when a strip's rest picture is not the plate; when a run is not one
turning pattern.

### 71.2 What 640K's file has not got

- **No level 1.** `FFC_COLL` #1 is the regions grid alone, 12,000 bytes: a
  claim of 13KB where Event Horizon's is 61KB.
- No lines of words: `FFC_SCENES` #0 is an empty head. #1 is its nine clips and,
  behind them in one chunk, its 58 pages (section 86).

(Its sound was Event Horizon's bank at first; it has its own since section 88. Its attract
is 64.7, its help 66.8, its disks section 1's.)

## 72. 640K's numbers

`FFC_KONST` is 132 words. An array is one name and its words (`FFQA`):
`HEAT_UP`, `PC_LIFT`, `PC_STEP` and the two paths' legs, `[steps, dx, dy]`.
Two are not `build_constants`' own: `STEPS`, as Event Horizon's, and `PARTS0`,
which the tool reads off a fresh `KSim`, because the model types it.

`FFC_PROPS` is 552 bytes, then the door's 420 and ONE chip's 160. The 24 chips
are that patch at 24 places, kept as a row of columns and a column of rows;
the model's tables `col` and `row` follow them.

**The four flippers have their own swings** (`SWING0` to `SWING3`), and the
faces' normals have room for 832 places in all; the tool refuses more.

## 73. 640K's physics

### 73.1 The model is the specification

`ksim.py` is, as `ffsim.py` is Event Horizon's (section 12.1): a routine a
method, a variable a field, no tolerance. `tests/flipper/ffk2.py` plays one
script through both and compares all 28 values of the snapshot, the step count
and the step's own events after every step.

Measured 2026-12-23 on the layout without one-way wires (MartyPC, the scripted
games of `k640/ktrace.py`), its code linked from the table's file:

| | steps | compared | events met |
|---|---|---|---|
| VGA, 140 a second | 60,000 | all the same | 42 of 45 |
| CGA, 120 | 60,000 | all the same | 40 |
| Hercules, 100 | 60,000 | all the same | 41 |

The two seeds of `ktrace.py` between them cross all 45. The same code was
also run under a host 8086 (not in the tree) against 24 more traces of 60,000
steps, eight a rate: all the same.

### 73.2 The state

`ffk640d.inc`. Words, but for the places and the score (32 bits) and the bank
(24). `heat` is unsigned. A place is a pair of dwords, 16.8, wherever it is
kept.

### 73.3 What a step skips

As section 12.5, and:

- **the forces** are behind one compare of the region's id (20 up);
- **the flippers' bands** are their boxes in whole units. The model tests the
  flippers of one band; out of all three nothing is written when the sides
  are 0 already;
- **the door and the bank** are looked at in their own rows, left of their last
  column (`[ffp_sg1]`, `[ffp_sb1]`) - which is 0 with the door open and with no
  chip standing, so nothing is;
- **the region** is not looked up again in the grid's cell the ball was in,
  and only the seven ids that are asked every step (10 to 16) go further.

### 73.4 What it costs

`ffk2.py --cost` beside `ffe2.py --cost`: the same marks, each table's own
script, CPU clocks, mean / 95th / worst. VGA figures are floors.

| | 640K, CGA | Event Horizon, CGA | 640K, VGA | Event Horizon, VGA |
|---|---|---|---|---|
| free flight | 4,329 / 7,937 / 14,740 | 4,485 / 7,223 / 17,163 | 4,263 / 6,949 / 16,310 | 4,393 / 7,254 / 14,688 |
| a wall, a kicker, a chip | 10,599 / 20,642 / 20,790 | 9,931 / 14,148 / 25,071 | 10,768 / 15,135 / 25,597 | 9,930 / 13,788 / 25,192 |
| a flipper struck | 18,143 / 21,319 / 23,966 | 19,451 / 24,649 / 26,728 | 18,635 / 21,724 / 24,182 | 20,282 / 24,695 / 32,430 |
| the ball held | 1,414 / 1,729 / 8,509 | 1,620 / 3,065 / 5,044 | 1,377 / 1,562 / 11,211 | 1,073 / 3,047 / 6,874 |
| every step | 3,542 / 7,978 / 23,966 | 4,876 / 9,044 / 26,728 | 3,576 / 7,551 / 25,597 | 4,529 / 9,044 / 32,430 |

Hercules, 640K alone: every step 3,483 / 8,116 / 22,447.

"Every step" is partly the ball held more of the time (a third of the steps;
2% to 8% in Event Horizon's script); free flight is the fair line, and there
the two are level. The rules are dearer (about 500 clocks a free step against
240: four clocks that run in play are each looked at, where `ffrules.inc` owes
them; since 118.13 640K owes three of its own), the forces and the move cheaper.

## 74. 640K's rules

`ffp_rules` is `krules`, with `relight`, `earn`, `fit`, `program` and `turbo_off`
under it. The step's events are the list, and what the rules raise joins its
end and is read in its turn. The points of a step add up in 32 bits and are
multiplied once. An event's code picks its lines by a byte a code (`ffk_ri`) into the
eighteen there are (`ffk_rj`).
`ffk_score` adds to the score and stops it at 9,999,999: the step's points, and the ball's
bonus. A chip knocked out in a tilt earns nothing, but the last one still sets `drop_t`.
Turbo is there too: it scores, heats, and runs the model five steps a frame for four
(section 75).

## 75. The frame

**Turbo is five steps for four**: the rules write `[ffq + FFQ_STEPS]` with
`ffs_turbo`, 5 or 4, and `ffe_play` and the camera read it as they do for any table;
the image Turbo begins in has its four. With an image a refresh the frame's first
has two and its second three. What is seen and not played - the lamps' and props'
clock, the displays' - is told four of the five (`ffk_real`), as in the page. The
display check replays a game through three Turbos, steps and places the same.

- **The ball is drawn** loose, on the bus and stopped by a hold; at the
  keyboard, along a path, in the drive and lost it is not (`ffk_where`). A
  ball that is a signal is still where the camera goes, so the view climbs
  with it.
- **A chip knocked out** is told in the image it goes in, composed with the
  ball's box. **The refill** stands two up an image, a wave across the board.
- The palette turns eight runs, 43 colours, at the art's own times: `packet`,
  `core`, `fan`, `ribbon`, `rippleA`, `rippleB`, `wind`, `sound`. All were awake
  then; section 82 has thirteen, and which card wakes which.

**The glass** (`ffk2.py --played`, `--chips`; the shipped engine, real keys): each
finished frame compared, pixel for pixel, with the plate, every flipper in the
pose the model's place gives it, the chips and the ball.

| at half refresh | VGA | CGA | Hercules |
|---|---|---|---|
| played with the Shifts: images judged / wrong | 399 / 0 | 399 / 0 | 399 / 0 |
| ...frames late, of 400 | 1 | 1 | 3 |
| the bank knocked out and stood up again: judged / wrong | 84 / 0 | 84 / 0 | 84 / 0 |
| load, Enter to the first frame, the engine with it | 16.6 s, 10 reads | 11.8 s, 6 | 13.4 s, 7 |

On the VGA every colour is judged, the turning ones too. At every refresh 3, 6
and 2 of 399 images were wrong, each in a late frame but for two pixels of the
CGA's corner, and most frames of the VGA's run were late, with the ball kept
on the upper flipper.

**The frame** (`ffk2.py --frames`, a replayed game of 768 images at half refresh;
clocks, mean / worst): the model's steps 13.9k / 71k on VGA, 14.2k / 75k on CGA,
17.1k / 74k on Hercules; idle 73k, 102k and 114k in the mean; **3, 0 and 0 frames
late**. The displays, the music and the props are not in those figures. At every
refresh 35, 12 and 74 of 768 are late, and that is Event Horizon's case too
(section 18): the start-up test keeps this machine at half.

## 76. The flippers' poses

The four are the first four sprites on every card, the plate has none of them,
and the chunk says so (`FFJ_FLS`): the modules take as many flippers as the
table names (`[ffv_nfl]`, four at most), Event Horizon's three when it names
none. How the poses are kept is section 80.

## 77. Memory

*(Of 2026-12-23, before 89 to 93: 93.6 and 115.5 have a launch at its most since, and 60.9 what
each table asks for now; 122.4 since the ball is kept once.)*

Claims of a launch (kern_big, 640KB, MartyPC, 2026-12-23; KB; an owner holds 8
at most). The engine is one claim of 54KB, the same for both tables, kept from
game to game; the rest is by table:

| | VGA | CGA | Hercules |
|---|---|---|---|
| 640K, at the first frame | 235.5 in 5 | 274.5 in 6 | 368.5 in 7 |
| 640K, at most while it loads | 285 | 274.5 | 368.5 |
| Event Horizon, at the first frame | 217 in 5 | 311.5 in 7 | 398.5 in 7 |
| Event Horizon, at most while it loads | 266.5 | 311.5 | 398.5 |

- The displays (sections 86, 87) are 26.5KB of 640K's, 33 on the Hercules: the
  clips 21, the pages 4, a cluster to read them with; on the Hercules they stand
  behind the picture's second band (section 56), which makes one claim more.
- **A 512KB machine has 403KB free at the desktop** (measured, a CGA; a Hercules 405).
  640K asks for 336 there (the engine with it) and has it. A Hercules asks for 430
  and is refused, in the window: "Needs 430K of free memory: has 405K." WITHOUT ITS
  CLIPS IT DOES NOT FIT EITHER: they are 21KB, which leaves claims of 401.5, and a
  table file made so was refused by the heap part way through its load (a launch
  has its load module besides, and the claims are 40KB to 64KB each). So no claim
  is made optional; the refusal stands. Event Horizon asks for 460 on a
  Hercules and has never fitted one.
- The VGA holds a 48KB band buffer while it loads.
- 640K's on the Hercules: the module 44, the collision map with the music 61,
  the regions grid behind the poses and the blur frames 35 and 64, the picture
  in two, the ball 58.
- **A table's file says what it wants** (`FFT_NEED`, a byte a card: `NEEDKB` in
  its tool, the figures above and 6 more). The window's sentence reads that and
  adds the engine's when it is not here yet.
- The table's code costs no claim of its own once it is linked: it is in the
  engine's.

## 78. What was reserved here, and where it was built

| | built in |
|---|---|
| the captive ball, and every other loose thing | 81 |
| the props | 81 |
| the palette a VIDEO card changes | 82 |
| the ball's swap | 83 |
| SCREEN SAVER | 82, 104 |
| attract | 64.7 |

The rows of `FFJ_FL` and `FFJ_BLINK` are in 640K's chunk, empty.

## 79. Not known

- Never run: a real 5150 with a CGA or a Hercules, a real 6845, a real EGA, a real AdLib. An
  EGA, a 5150, an XT, a 286 and a 386 have been run on 86Box (97.6, 97.7, 101.1, 117.5),
  kern_mega under Bochs in part (9).
- What is still open for the game as a whole is
  [plans/FLOPPY-FLIPPER-NEXT.md](plans/FLOPPY-FLIPPER-NEXT.md).

## 80. A flipper kept in bands (VGA)

*(Section 89: the changes are `ffv_clist`'s lists. Section 119.4: a table may have more bands, its clean
copy in bands too, and eight flippers.)*

`apps/flipper/ffband.inc`. The VGA's spare memory is 16,368 addresses; four
flippers in six whole boxes each are 16,400. So a flipper is ONE clean copy of
its box - the plate with no flipper - and, for a pose, only its own bytes in at
most three bands of rows: all four in **8,030 addresses**.

- **A change of pose** is a list `tools/ffk640.py` made for each pair of poses,
  behind the ball's chunk (4.9KB): the rectangles that differ, each whole in
  one of the new pose's bands or clear of them all, where the clean copy has
  it. No byte is in two. 5 rectangles and 280 addresses in the mean.
- **When the glass holds no one pose** (a box of the ball's was patched to a
  pose that was never paid) `ffv_bands` works the rectangles out from the whole
  box. Done so every time it was 14k clocks a change more, and 10 late frames
  of 768 for 3.
- **Under the ball** (`ffv_ppatch`): the clean copy cut to the ball's box and
  the owed lines, then the pose's bands over it, in the buffer - before the
  cover reads the plate back, as section 60 needs.

**The CGA and the Hercules keep whole boxes.** Their store is RAM. The lists
would have been 6.6 and 7.0KB for 8.6 and 13.5KB saved, and a small rectangle
into the ring costs more than the bytes it leaves out.

Event Horizon's table names no bands and its flippers go as they did. With this
in the modules (`ffe2.py --frames`, 768 frames at half refresh, before / after):
late 11 / 9 on VGA, 2 / 2 on CGA, 12 and 13 / 17 and 12 on Hercules;
`--played`: 0 of 359 images wrong at half refresh on VGA and Hercules.

## 81. What moves on 640K (`ffk640v.inc`, `ffloose.inc`)

**The sprites**, in `ffk640a.inc`'s order on every card (`FFKS_*`): four flippers,
24 chips, 13 boxes, two for each of five loose things; and on the CGA and the
Hercules 53 lamps, a box each (the drive has two, on one rule). On the VGA a lamp is a colour (section 82). A
small card may have 104 (`FFJ_MAXSPR2`).

**The play lists.** An event starts one (`ffk_event`): a pose and the steps it
stays, and so on, by the VIDEO card's level; when it has run out, the prop is in
the pose its state has it in. They are data (`FFBK_PLAY`, `KPROPS.md`'s times at
each card's rate). The clock behind them stands through HALT.

**A walk has the captive ball if it moved, and then the lamps or one loose
thing, in turn.** None of them when a flipper changes pose or the view moves five
lines, for two walks at most. At every refresh the walk is the frame's second image's, so the time is the same (118.13). A chip out of its socket and the drive's door are
told in the image they happen in; the wheel has the rest.

**A loose thing** (the bug, a card, a part, a chip, the captive ball) has holes, may
be anywhere, and lies over the boxes and under the ball. Its picture is made in a
CELL, table and thing together, and the cell is then a sprite's one picture and
goes the way every sprite's does. `FFV_POSE` with AH = `FFV_LOOSE` asks for one.

- Two sprites a thing: when a move is too far for one cell, the first puts the
  plate back and the second is the new place. They go together, in view or not.
- **VGA.** The cell is copied from the glass, the ball's save area put back under
  it, then the plate kept under the thing's last place. The blit is the ball's.
  16k to 32k clocks.
- **CGA, Hercules.** No loose thing is ever in the RAM picture. The cell is made
  from it, the plate goes back from it, and a row the view gains or a box of the
  ball's, both read from it, has the thing laid over. Put into the picture and
  taken out again, as first built, the captive ball's flight was 45k clocks an
  image on the Hercules; it is about 20k.
- A box that changes pose under a thing has it made again (`ffv_lmeets`). **On the CGA and the Hercules that forgets
  the place a thing moved from in the same image**, and rows of it stay. The captive ball moves as its steps light,
  so its five bytes keep clear of their boxes: `kprops.py` refuses a table where they do not, and `ffk2.py --captive` flies it.

**Room.** VGA: 147 lines of store, and 64 addresses by 72 lines beside the compose
buffer, where the cells and five boxes are (`tools/ffk640.py` places and checks
them). What did not fit, by `KPROPS.md`'s own order: the door's `up1` and `up3`,
the disk's `in1`, the sling's `back`. Hercules: the flippers' whole boxes are
behind the regions grid, in that claim, and the rest behind the blur frames.

**Not there:** the chips do not ride back one by one on the refill; they stand up
two an image. On the VGA a middle flipper changing pose with the glass holding
no one pose of it may take a leg's few pixels off a bug beside it, for as long
as the bug stands there.

**Judged** (`ffk2.py --played 2500 --hand 8`: `kchecks.py`'s player at the guest's
keys, every finished frame against the picture): 2,499 images a card at half
refresh; wrong 1 on VGA, 1 on CGA, 0 on Hercules.

**A defect of Event Horizon's found by it.** `ffv_ppatch` stepped down a store kept
beside the compose buffer by the box's width and not by 80. A ball over such a
prop, its box beginning below the prop's first line, got another line's pixels.

## 82. The palette by state (`ffvpal.inc`, `ffk640c.inc`)

*(Section 89: no colour is copied any more; the first of the two queues is the lamps' alone.)*

What a VIDEO card changes on the VGA: eleven looks (mono, CGA, EGA, VGA, Turbo,
BOOT, SCREEN SAVER for each VIDEO card, tilt), each its art's 64 colours, the
displays' sixteen, thirteen runs awake or asleep, and 98 lamps on or off
(`k640-build.json`, packed by `tools/ffk640.py pal_block` behind the ball's
frames). The table's code tells the module once an image which look, which
runs are awake and how fast, and how lit each lamp is (`FFVP_LOOK`, `FFPL_*`),
with what of it may have changed (`FFPL_NEW`): only that is compared. A real CGA
has two registers a look, written in the retrace (`FFV_CSET`); a Hercules none.

**Two queues.** The 256 entries are 38 groups of 16 colours at most. A group is
made in the engine's time (a run when its step is due, four of the rest an image)
and joins the queue of those to be written; a blanking window writes from the
head of that queue, 48 colours' worth, the ball's own first. So a card's change
goes over the table in some seven images, none waits for ever, and no window is
spent looking.

| what was wrong before (2026-12-23) | why |
|---|---|
| 1 or 2 images of a change with their first lines in the old colours | a window looked at all 38 groups (1.8k clocks) and then wrote 38 colours at 115 clocks: up to 8.5k clocks of a blank of 7.4k |
| Turbo: colours 33 to 63 never the look's | groups were written in a fixed order and the turning runs, due in every image, filled each window before the art |
| 68 late frames of 768 at half refresh (9 with no colours at all) | 18k clocks an image, most of it comparing 118 bytes and looking for what is due |
| 1 to 3 images of 1,200 with the NEXT image's view | not the colours: the VGA takes its start address before the wait, and a blank that began between the two was waited out as another's (`ffe_vrown`: it is the image's own). Event Horizon's frame has the same mend |

- **How late in the blank a window is comes with it** (DX of `FFV_PAL`): an
  interrupt in the wait, a frame that ended inside its blank, or a box at the view's
  top that went first. It then writes fewer, or none.
- **A full image makes no colours** - a long one, a flipper or the view on the
  move, a loose thing's cell - for three images running at most (six since 99.2); a run then takes
  the steps it is behind by, so its pace is time's. The lamps are worked out in one
  image and their light in the next. Since 118.13 a full image does not tell the module at all.

Measured (MartyPC, floors: a real VGA's port is slower, and the 48 leaves 0.6k
clocks at a present on the slower figure): every look its own on the three cards
(`ffk2.py --looks`), no wrong image in 6,000 played ones, 19 to 23 late frames of
768, the replayed game of `--frames`; the colours are 9k clocks an image.

## 83. Two balls

The VGA holds the bit and the phosphor, a claim each (`FFC_BALL` #1, `FFL_BALL1`),
with the same 128 poles. `FFV_POSE` with AH = `FFV_SKIN` changes the segment the
frames are read from, at an image's edge: place and roll go on. The phosphor while
Turbo is in and through SCREEN SAVER; the change is a flare, and so is a hit. Its
colours go to ember by quarters of the heat. The small cards have the bit alone.

## 84. One engine for every table

**The package holds nothing of any table.** The owner's rule: a disk of tables
grows by a table, not `FLIPPER.O88` by one. What two tables use, or a third
plainly will, is the engine's (`ffeng.asm`, one part); what one table alone does
is in its own file (section 85). No line of the package names a table, and
`tools/ffsize.py` fails the build when a part includes a table's source, or holds
its name or any `.FFT` file's name. All three were broken on purpose and seen to
fail.

| the engine has | from |
|---|---|
| the frame, the clock and the waits, the path and the pole, the wheel, the camera, the keys | `ffeng.asm` |
| the physics' primitives: `move` and its fast way, `bounce`, a flipper struck, moved, its boxes and its faces' normals, the caps, `region`, a patch over the map | `ffphys.inc`, `ffpmac.inc` |
| the model's state that every table has: place, speed, level, state, four flippers (eight, of a table's own kind: 119), score, clock, region, tilt, the step's events | `ffstate.inc` |
| the displays' director, a clip's start, stop and camera, a line of words with its figures; a step's events as sound, words, clip and song | `ffdisp.inc` |
| attract: the pan, the lamp show's walk, the pages, a game begun | `ffattr.inc` |
| a pose asked for (`ffe_due`), its class, its sprite's box; which lamp flashes | `ffeng.asm` |

The video modules and the shell are ONE of each and take what differs from the
table's own chunks (bands, loose sprites, colours by state, a second ball).

What stays a table's: its ball step's own order and its forces, flippers of another kind than the engine's (119), its held states,
its rules, the walk that says which pose each of its props has, what its words
say. A bumper's or a sling's kick is one shared `bounce` with a table's own
constants. A drop bank is a table's own patches (seven boxes in one, a grid of
24 in the other) behind two hooks.

**What it costs a frame** (MartyPC, half refresh, before and after, on the same
scripts; before = an engine a table, each with its own in line):

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon: a frame's work, clocks | 75,982 to 76,518 | 90,785 to 90,803 | 114,759 to 115,240 |
| 640K | 92,962 to 93,602 | 70,336 to 71,154 | 89,609 to 90,654 |
| late of 768, Event Horizon | 10 to 11 | 5 to 3 | 15 to 19 |
| late of 768, 640K | 48 to 48 | 3 to 3 | 10 to 10 |

A step: Event Horizon 4,877 to 4,887 clocks, 640K 4,410 to 4,424. The frame is
at worst 1,050 clocks dearer, 0.4% of its two refreshes: a dozen calls through a
word where there was a jump or nothing. (The late counts of one build differ by
as much from run to run.)

## 85. A table's own code, in its file

### 85.1 Linked as it is loaded

A table's program (`ffeh.asm`, `ffk640.asm`) is assembled as if it were the end
of the engine: it calls the engine's routines and reads its words by name, near,
with no table of jumps between. The engine of another day has them at other
addresses, so the file carries **where each such address stands and whose it
is**, and the launch puts the right one there.

- **The names a table may use are a list**, `ffexp.inc`, each known in a file by
  its NUMBER. The list is append-only. Nothing in the engine is at a fixed place:
  it may grow and be put in another order, and a table built before still runs.
- `tools/fftlink.py` FINDS the places; the source says nothing of them. It
  assembles the program three times, each name moved by an amount of its own the
  second and the third; a word that moved says by how much, and so whose it is.
  A word that is made of a name in a way no loader can follow (the difference of
  two, half of one) stops the build and says where.
- Fixups are three kinds - its own address, an engine's, a call to an engine's -
  and take about 1.5 bytes each: 1.8KB for Event Horizon, 1.7KB for 640K.
- The engine's addresses by number (`ffexpt.inc`, made from its map) are in the
  spine, with the launch's code (93.3).

Why not a table of jumps in the engine: a call would be a `jmp` dearer in the
hot path, and the engine's words, which are three quarters of what a table uses,
would each have to stand at a fixed place for ever.

### 85.2 The interface (`fftab.inc`)

The program's image begins with its head: `FF_IFACE`; how many names its engine
had; its bytes and its zeros; flippers (over four, all of its own kind: 119); the sizes of its `FFQ` and `FFO`; its
last event; the normals' room (0: it has none); its state to be zeroed; then its hooks, near
pointers, which the engine reads from its own copy (`ffth`). `FFT_HOOKS` in the
program names them all, in order, and the build stops when one is missing.

| asked | hooks |
|---|---|
| at a launch, at a new game | `INIT`, `SETUP`, `RESET`, `NEWGAME` |
| in a step | `STEP`, `CELL`, `DROPQ`, `DROPDN` |
| in an image | `PROPS`, `RIDE`, `WHERE`, `FLIPDN`, `EVENT`, `SFX`, `HELD`, `MUSWANT` |
| by the displays, when `WORDS` is not 0 | `WORDS`, `FIGS`, `FIG`, `PAGEQ`, `PAGE`, `CLIPQ`, `SECS`, `CLIPPL`; the words `CLIPS`, `STAT`; `ASK`, for a table that says its clips and its messages itself (section 86) |
| by attract, when the file has a show | `ABEGIN`, `ALAMP`, `ATARGET` (it keeps BX and SI: the camera's speeds are at SI) |

`FFQ` (the constants) and `FFO` (the props) begin with what the engine reads, at
places every table has (`FFQ_SHARED`, `FFO_SHARED`); a table's own go on from
there, in `FFQ_CAP` and `FFO_CAP` bytes.

**When the interface changes** so that a table built before would not run -
a head word or a hook moved, a shared state, `FFQ` or `FFO` place, a constant of
`ffeqs.inc` a table has built in - `FF_IFACE` moves. A new name at the list's end
does not move it; a hook at the end does, for the head has no word of its own
size (it is 2 since `ASK`). A launch refuses a table of another interface, or one that
uses a name this engine has not got, with "This table wants another version."

### 85.3 Where it goes

The last 34,816 bytes of the engine's part are the table's (`ffe_tab`,
`FFE_TABSZ`):

    ffe_tab   the code, then its zeros (the flippers' faces' normals)
              free
    far end   the head: header, directory, and only this card's small chunks

**The first read takes the head and the code together**: `FFC_CODE` is the first
chunk behind the head, and the header's `FFT_NEED` ends in how many KB the two are
(the window has read it by then; a launch that has not reads the head alone and the
code by itself). The code is unpacked into a claim; the spine's `ffl_v_head`
packs what this card reads of the head to the far end; `ffl_v_link` copies the code
in, links it and refuses what does not fit; the claim is given back. On a CGA's
360KB floppy Event Horizon's first frame is 1.0 s later than with its code in the
engine's part (16.9 s for 15.9, the same quick build of both): 0.8 of it the longer
read, 0.2 the unpacking and the link; with a read of its own it was 1.4. Another table's launch is the same over the last one's, so the
engine is fetched once a sitting. **What a table sets in the engine must be set or
zeroed at every launch**, for the last table's is still there: `FFE_INIT` zeroes
the physics' words (`ffp_z0` to `ffp_z1`) with its own. 640K began with Event
Horizon's `ffp_sg0` until it did. `tests/flipper/ffe14.py` plays Event Horizon,
640K, Event Horizon and 640K on one engine, each held to its model.

### 85.4 Sizes

*(Of 2026-12-23. The files are packed otherwise since 117, and the disks stand at 117.5's
figures. `make flipper` prints the sizes of the day.)*

| | bytes |
|---|---|
| the shared engine, unpacked | 20,400 and the table's room |
| Event Horizon's code | 8,190, about 8,030 as it is in the file with its fixups |
| 640K's | 15,476 (its displays: 5,400; its attract: 300 and a show of 332 in the head); with its head some 1,040 of the table's room are left on the VGA |
| `FLIPPER.O88` | 57,683, for any number of tables (the help pages and the half-steps are 4,600 of it) |
| `EVENTHZN.FFT`, `640K.FFT` | 272,384 and 277,504 (its clips and pages, 18,600; its music, 13,081 unpacked; its code) |
| a 360KB floppy with the package and one table | 326 clusters of 354, or 330 |
| a 1.44MB floppy | the package and FIVE tables of Event Horizon's size (533 clusters each of 2,847) |

A new table adds nothing to the package. `make flipper` prints both.

### 85.5 A second disk of tables: "Reload tables"

The window has a third button, left of Options, **Reload tables** (R). It reads the
tables of the disk that is in the drive NOW, which need have no `FLIPPER.O88`: the game
is opened once and its disk may then go. **It is never grey and never refused** (85.6):
what a disk has is listed, and what a launch then lacks is Play's to say.

**What is kept.** Two things of `FLIPPER.O88` come and go with a game besides the
engine, which stays anyway: the card's video module and the window's own part. They
are kept PACKED, as the file has them, the window's first, in one claim (about 20KB, by card), so what the
button holds is that and the engine (55KB, held anyway once the window has made it
ready: 93.4). A launch unpacks from there what it would fetch (`ff_fetch`, `ff_drop`: a
row that is not kept is `op_fetch`'s as ever). A video module that stood ready goes at the
first press, and none is made ready after it: unpacking one takes a quarter of a second,
and the kept claim may not move while it holds one. The video module and the kept bytes are ONE claim
while a game runs - the claim is grown under the module and cut back after - because
a Hercules launch and a VGA's load hold the eight claims an owner may (5.1). So the
game costs 20KB more, not the 28 of the window's part and not a ninth claim.
At the desktop the claim may move (SPEC.md 66). It goes with the window.

**One press or two on a disk that can be changed** (`OSAPI_VOL_KIND`: not `VK_FIXED`):

1. What is not kept yet is read, off the disk that is in. With the game's own in, the
   window says to change the disk and press again. **The disk may be changed before
   the press** (the owner did, on 2026-12-23, and the old table stayed listed): one with a
   `FLIPPER.O88` of the game's size in its root gives the parts as well, and its tables are
   listed by that same press. A disk is taken for another one, too, when the listed
   table's file is not on it: two disks may have the package in the same clusters. **Any
   other disk's tables are listed all the same**, with nothing kept (it was refused until
   2026-12-24): what the window had made ready plays one of them, and after that Play
   asks for the game's own disk. Whatever disk they came from, the two kept parts are unpacked once
   and added up there and then (`ff_kchk`), so another build's are not kept.
2. The volume is mounted afresh and its tables listed: in the game's folder when it is
   the game's disk, in the ROOT of any other. Every later press is this one alone. The
   selected table's picture and its code follow by themselves (93.4); between the first
   press and this one nothing is read.

On a fixed disk a press reads the folder again and keeps nothing.

**Whose disk it is** (`ff_ishome`): the file the package came from is in the folder it
was opened in, with the first cluster and the size it had then; and, once a press has
been made (`[ff_moved]`), `FLIPPER.CFG` there is the one last read or written (a sum).

**The settings and the scores are the GAME'S disk's**, all tables' in one file
(57.4). They are written only when `ff_ishome` says so, by everyone, pressed or not; with
another disk in they stay in memory and the window says so. They are written at the
press that finds the game's disk again, or at the close. A close with scores that
have nowhere to go is refused ONCE, and says why; the next is let go, and they are
lost. The file holds TWENTY tables' records (it was eight) and, behind them, one table's
picture and needs (93.5) and the rest of each one's three best (95.4): 1,020 bytes. One of
272, 656 or 680 is read still, and written as 1,020. Before a write the disk itself is asked, not what the kernel keeps of it
(`ff_home`), for the window's own reads may have left the motor turning. A new table
takes a free record, else one that is not listed, one with no score first. **The best score
the engine is handed is a RECORD's**: it was the place's in
the list, and another disk's first table began with the last one's best and had it
written to its own record. The table last selected is remembered for the game's
own disk alone.

**No read is believed that another disk could have answered** (a read of a floppy does
not ask whether it is the same one: SPEC.md 18.9.1.3). After a press:

- Play asks first: the drive is stood on afresh, and the table's file is there with the
  size the list had, or the window says its disk is not in.
- Each chunk of a table file has a sum in its directory entry (`FFD_SUM`: its stored
  bytes as words, added), and the head one of its own (`FFT_SUM`). A launch, the VGA's
  picture inside the bracket and the help pages check them. A launch reads chunks a
  group at a time (93.2): each is added up where it was read, in the staging buffer,
  before it is unpacked. So a disk changed while a game loads, and a damaged file, are
  both refused before a byte is used. A game that never saw a press does not add them up,
  but for two: THE HEAD, which has the directory and so every place and claim, and THE
  TABLE'S CODE, which is linked and run, are added up always (`ff_sum1`; no read more).
- The package's own parts have sums too (`ff_psums`, made with the build): one that is
  fetched or unpacked after a press is added up before it is run.
- The window's picture is added up always, pressed or not.
- **What the kernel keeps of the disk's sectors is thrown away** (`ff_afresh`:
  `OSAPI_DSK_CACHE`, nothing and then as it likes) at each press and each Play. It knows
  a disk by its boot sector. One that was put in under a load is read and never
  mounted: with the right disk back, that disk's first tracks came out of the cache,
  and the right table was refused as damaged for as long as they stayed there.

A file that is not a table this build reads is not listed, and the window says there is
one. `FFT_ABI` is what tells another version (`FF_ABI` 14 has the sums).

**What it costs** (2026-12-23, with section 93 in the same launch). Held after a press: 23KB on a VGA, 19.5 on a CGA
and 19 on a Hercules since section 117 (24, 20 and 17.5 before it; the claim is read in 28),
and the engine. In a game: 341.5KB on the VGA, 381.5 on the CGA, 447 on the
Hercules, 640K, the kept bytes and the window's part (not the Hercules's) among them, in 7,
8 and 8 claims. The first press takes 2 to 7 s, as much of the engine as is not here yet;
the others 2, and 5 where scores are written. 640K with no `FLIPPER.O88` in the drive: 22 s on the VGA, 12.3 on
the CGA.

**Held to** `tests/flipper/ffe15.py` (rows `flipper-reload-*`): `flow`, `swapped`, `states`,
`damage`, `scores`, `ready` (93.4), `fixed`, and the VGA's first four on kern_mega under Bochs
(`mega-flipper-reload-*`). Each was seen to fail with what it is about taken out. A
disk is changed by MartyPC's `mount`, which an XT's drive does not announce either.
Not run: a real drive with its door open (a volume that is not FAT stands for it), a
drive with a change line, a second floppy drive, kern_mega on a CGA or a Hercules.

### 85.6 Memory: what is kept is the launch's to take back

The owner, 2026-12-24: *"If we can load in the first place then inherently we should
have enough ram to be able to refresh the table list, and get what we need from a new
table."* The button had been grey wherever a launch AND the 20KB and more it keeps did
not fit together, which on a Hercules was most machines with anything else open.

- **Listing wants nothing.** A press on a disk whose parts are not kept yet keeps them
  where a launch would fit now (`ff_memory`), and lists the tables either way.
- **What is kept counts as free**, as the window's own part does: `ff_memory` adds
  `[ff_kpar]`. `ff_kshed` gives it up a stream at a time, the module's first: it is the
  bigger, and without it the window still comes back. `ff_load` does so BEFORE the table's
  first claim, where the sums say it must (later it would leave its hole among them), and
  `ff_claimp` when a claim is refused all the same.
- **What fits, plays.** The engine and the video module stood where the desktop had left
  them, and a launch with 78KB free in three holes was refused 57. While `ff_load` claims
  (`[ff_free]`) both may move (`ff_loosen`, `ff_slide`; SPEC.md 66): nobody has their
  segments then but the spine's words, for the engine and the module are handed theirs
  in the bracket. They are pinned again after each claim. A second try after a refusal
  does not drop a module that is not kept, once a disk may have been changed.
- **What was given up is wanted again** after the game. The window's part gone and
  another disk in: the window stands bare and says "Put the game's own disk in, and press
  a key"; a key or a press tries again (`ff_shwake`, `ff_shagain`: a `FLIPPER.O88` of the
  game's size, where it was or in the root, and its sum). With it in, the window makes
  the module ready as ever, so the next table plays with no press. The module gone and
  the window here: Play says "Put the game's own disk in, then Reload tables", and that
  press keeps everything again, and writes a score that was waiting (`ff_cfghome`).

A launch of 640K after a press, memory taken by somebody else's pinned claim until so
much was left over what `ff_memory` wants (`flipper-reload-tight-*`):

| to spare | VGA | CGA | Hercules |
|---|---|---|---|
| 20KB | plays; the window comes back | plays; asks for the disk | plays; the window comes back |
| 2 or 3KB | plays; asks for the disk | plays; asks for the disk | plays; asks for the disk |

A module cannot be kept UNPACKED and run again, which would have cost nothing: a game
leaves 7 to 14KB of it changed, code it wrote over itself among them.

## 86. A table that draws its displays itself (`ffpages.inc`, `tools/ffpages.py`)

Event Horizon's displays are the engine's three lines (section 29). 640K's are 58
whole pictures of 64 x 24 dots, of words in two sizes, boxes, bars, pictures and
figures (`k640/clips/kscenes.json`). What is the same for any such table is source
that a table's code includes; the package has only what a module must do.

**The pages are data**, 4,013 bytes behind the clips in their chunk, made from
the JSON by `tools/ffpages.py` (its head has every byte): a page is a list of OPS -
text, box, picture, bar, the bank, the ball, a card slot - what several pages have
is there once, and a picture is stored as it is laid. The tool also draws them back;
`python3 tools/ffpages.py --selfcheck` holds 972 drawings to `kclips.py`'s own.

**A page is drawn in the table's room**, a canvas of 384 bytes, while the old one
stands, and then goes to the module four rows at a time. From then on an op that
shows a figure or blinks is looked at, and drawn again when what it shows is
another: a score by the figures that differ, a bar by the difference, and only the
bytes that were drawn go. Three verbs of `FFV_DTEXT` do that (5, 8, and 7, which
says where the letters are); 6 puts the engine's own layer back for a pause and for
why help is refused. A table's `PAGEQ` ends in `ffg_asked`: when the last text up was the
engine's, the canvas goes to the module again, whole. Large letters that blink are drawn
again every one, for the blink is another shade and not another letter, and are charged so.

**When.** With no ball moving, in the engine's display part, as a line of words. With
one on the move it is `ffe_dlate`'s, in what the frame turned out to have left before
its sync: nothing is asked for before. Each op is given its measured cost and waits
for an image that has it; after 12 images with no time at all one is drawn all the
same. `[ffth + FFTH_ASK]` not 0 says that the table's events are its own and asks it
for the clip a step wants.

| clocks, 4.77 MHz 8088 | median | 95 in 100 |
|---|---|---|
| a page's ops fetched, its canvas dark | 6,100 | 6,600 |
| a line of small words | 7,300 | 10,300 |
| a score, drawn whole / by what differs | 13,600 | 21,200 / about 7,000 |
| a card slot | 5,400 | 5,700 |
| four rows to the module | 6,200 | 6,200 |
| the look at a page that stands | 1,200 and 500 a figure | |

## 87. What 640K's displays show (`ffk640w.inc`)

Ported from the page the owner has played (`k640/page/kpage.js`: `say`, `tickPages`,
`pageNow`, `objective`, `values`): one message up and three that wait, by rank; the
objective and the status page by turns, four seconds and two; Turbo's page by turns
with both; the bus's page with the ball on it; the bonus counting (the ball's memory in
KB: the model counts chips, of 16 each); at the game's end
the score, the new best if it is one, the best. The clock is the model's steps, so a
pause stops it. Turbo does not hurry it: four of its five steps are counted. No best
score comes with the table (95.3).

- **The clips are asked for by `ffs_clip`**, which says which clip a hold is for
  (`k640/MODEL.md` 3): a clip begins with its hold and ends with it, and a lost
  ball's and the game over's at their own last frame. The bus holds the ball for a
  VIDEO card's clip: `ffe_held` answers 2 there, a ball that moves and a clip that
  may play. The view takes a display and the ball's line in together, by section
  43's rule.
- During the launch the bus's page is made ready behind the clip, which ends on its
  picture.
- `640K IS ENOUGH` is under the best score only while that is the table's own
  (`KCLIPS.md`; the page shows it always).

**The check** (`tests/flipper/ffk2.py --displays`, rows `flipper-k640-displays-*`): one
game of 217 s, put where each thing begins, is played key for key by the page's own
scripts (`ffkpage.js`, in node) and by the guest through its real frame. At every
image each dot must be the page's, of now or of one of the last images; the clips
must be the page's frame for frame, and the glass what the module holds.

| 2026-12-23, half refresh | VGA | CGA | Hercules |
|---|---|---|---|
| images; pages met; clips | 7,573; 50; 9 | 6,491; 49; 9 | 5,409; 48; 9 |
| dots all the page's of now | 85% | 93% | 92% |
| ...of the last half second | 99% | 99.8% | 99.9% |
| a clip's frames right | all but two | all | all |
| the glass is the layer's | 364 of 364 | 336 of 337 | 304 of 304 |
| a row in the view waits over half a second, images | 501 (7%) | 22 | 48 |
| late frames in that game, and with the displays dark | 335, 215 | 105, 40 | 83 |
| late frames in `--frames`' game of 768 | 38 (23 before) | 8 | 9 |

### 87.1 Why a page waited, and what gave

A ball cradled on a flipper leaves the VGA 30k clocks an image and was not it. The
waits were in open play with the view moving, a page changing every few seconds:

- **The writer was charged too much.** A row costs 120 clocks a unit on the VGA and
  126 on the Hercules (and its card rows to the glass about as much again); it was
  reckoned at 256 and 512. A score is seven rows that go together, so on a Hercules
  57k clocks left were 112 units where it asks 168, and it never went. The modules
  now take the engine's units at 146 and 292 (`ffv_dbud`), when a dot row is not
  every one of its lines.
- **A group that waits has its turn after half a second** (section 48) only when
  nothing else had been written: the ball on the bus's page and a program's bar are
  rows in every image. Now a call that leaves a group waiting counts as well.
- **The lamps, the loose things and the colours give way** in two images of three
  while a page is being drawn or its rows wait, on the VGA (640K's `ffe_props`).

- **An image that had missed its sync gave the displays nothing** and then sat in the
  wait for the next one, 30k clocks in the mean where most images are late (Turbo,
  the ball in the chips): `ffe_dtime` had no time left to give. It now gives what is
  left to the NEXT rise. The music showed it: with it the VGA had 123 images over half
  a second behind in one run of the game and 465 in another, and 46 to 57 after.

Event Horizon has the first two: its Hercules check's misses went from 16 images to
7 of 1,660, and its late frames from 17 to 14 to 17 of 768 in three runs.

The VGA's figures move from run to run, with where the retrace falls at the start: of eight
runs of the same game on 2026-12-23, 32 to 254 images more than half a second behind,
and in two of them one page passed over in the busiest stretch (every card at its
third level, Turbo on, the ball in the chips). `flipper-k640-displays-vga` allows one.

What is left is the VGA's own: its loose things, props and colours take 25k to 45k
clocks of an image while the view moves, and a page on both displays is 140k.

### 87.2 A whole view wrong for one refresh, in a frame of about 5,000

The VGA alone, both tables, while the view moves. FOUND in two frames of a played game
that `--played` calls wrong (images 366 and 781 of 1,200), every write of the start
address and every wait logged with its clock:

- the address went out, whole, 1,300 clocks before the blank; the wait began 500 before
  the engine would have noticed it, the card displaying;
- `ffe_vrown` read that, and went to `ffe_vr`'s TOP, which waits out "a retrace already
  begun" before it looks for one. Its first read is 130 clocks after the other. The
  blank had begun between the two;
- so the card showed the new view at that blank, the engine waited for the one after,
  and the ball, the sprites and the palette of the old view stood over the new for
  14 ms. That is the flash. The frame was late as well.

It is not a torn address, the line compare or the panning (none is written), nor an
interrupt. Now `ffe_vrown` goes straight to looking for the blank: whatever begins after
its read is the one. The first rise of a half-refresh frame comes that way too, on
every card, and a refresh is not lost there any more. 3 bytes. Twelve played games of
1,200 images after it: none wrong (5 games in 24 had one before).

`tests/flipper/ffe16.py` (`flipper-rise-vga`) enters the wait at every 20 clocks of the last
1,000: before, 8 of 50 were missed, from 586 to 744 clocks out; now none. **Event
Horizon had it as well**: the row is on its disk. The clips `--displays` finds an image
late on the VGA are not this: with it mended they are the same three images of the
game in every run (770, 1802, 2923), a clip's first frame each.

Left: a card that takes the address as blanking BEGINS and not at the sync (a real
PVGA1A) would show the old view for a frame whose address goes out in the last 600
clocks before that. No emulator here is such a card.

## 88. 640K's music and sounds (`ffk640s.inc`, `ffsnd.inc`, `k640/music`)

The bank, the 17 songs and the event map are `k640/music`'s, packed by its own
`kmusic.py` (`tools/ffk640.py sound`): 13,081 bytes behind the first collision map,
where Event Horizon's are (section 14), with 359 of the rider's room left. Nothing in
them was changed. What decides, event by event, is `k640/page/kpage.js`, the page the
owner has heard.

### 88.1 What the sequencer has more (`ffsnd.inc`, any table's)

A bank and songs without them play as before (`ffp4.py --do switch,pause`: no
difference on either arm).

- **Fittings.** `[fs_fit]`, 0 to 3, is read when a pattern is loaded, so a change is
  heard from the next bar and the tune does not stop. A sound part of version 3
  has 16 bytes behind its header, four a fitting: what is added to the lead's
  instrument (of the first nine; bit 7: that instrument always), the bass's, the
  chords', and the channels that play. A song with flag bit 2 has four order
  tables; any other has the channels of its fitting.
- **A song that stands** (`fs_hang`, DX sub-ticks): its clock stops, the lead is held at
  its pitch - struck again if it was between two notes - and effects go on; then
  it goes on from the same place. Not in a sting.
- **An effect for later** (`fs_after`): it plays when the channel is next idle. One
  waits, the last asked for.

`FFE_FRAME` hands the three over: AH the fitting, DI low the effect that waits, DI high
the sub-ticks to stand. Event Horizon's answers are always 0, none, 0.

### 88.2 What 640K asks for

| | |
|---|---|
| the song | a program's from PROGRAM, `kboot` from BOOT, `turnkey` again (where it was held) at PROGEND or the ball's end, `kattract` at the game's |
| the fitting | the SOUND card's level; a new game's is 0 |
| stings | the file's (`FFU_EVM`), and `scard` for a card that is not SOUND's: SOUND's answer is the tune |
| HLT | the tune stands 91 sub-ticks, its clip's 1.67 s |
| a family of effects (`cap0+`, `slot0+7`) | bits 7 and 6 of the pair's priority: the argument, or its low three bits, is added to the effect (`ffk_sfx`) |
| PART | waits for the effect of what earned it |
| the first LAUNCH of a game | the POST's beep instead |
| with no event | an eighth of the bus; the bug's step where it can be seen, in play; the drive's disk and head on its clip's frames 5, and 7, 8, 9, 11, 13, 15; the bonus's count every eight and the last |

A frame has one effect, the highest priority's, the later of two (section 14).
`sfx.map` has a sound for a flipper's key let go, which the page leaves out: it plays,
at the lowest priority, on the AdLib alone (the map gives the speaker none).

### 88.3 Held to

- `tests/flipper/ffk3.py`: the guest's sequencer against `kmusic.py`'s `KSeq`, at 256
  frames of three scripts, both arms: every voice, the clock, the speaker's tone,
  the chip's shadows. No difference.
- `tests/flipper/ffk2.py --sound`: the game of `--displays` (5,409 to 7,573 frames),
  what the engine asks of the sound at every frame against the page. No difference
  but two bus ticks a frame late on the CGA.

A real AdLib and a real 5150's speaker have not played it.

### 88.4 What it costs a frame

The sequencer takes 3,300 to 3,900 clocks a frame in the mean, 12,000 to 13,300 at worst
(the speaker). Late frames, before and with the music: `--frames`' 768, VGA 38 and 43,
CGA 8 and 13, Hercules 9 and 12; `--displays`' game, VGA 335 and 409 of 7,572, CGA 105 and
112 of 6,490, Hercules 83 and 105 of 5,408. A row of a display in the view waited over
half a second in 836 images on the VGA (501 before), 25 on the CGA, 71 on the Hercules;
661 to 766, 25 and 91 with 87.1's last.

## 89. The VGA's picture made cheaper (2026-12-23)

The optimisation pass on `ffvga.asm`, `ffband.inc`, `ffvpal.inc`, `ffloose.inc`'s
VGA half and what the tools write for them. No pixel changed. Two facts of the
8088 are under most of it: REP costs its start each time, so a short copy is
cheaper as so many MOVSBs; and a byte of code is four clocks of fetch, so a
routine that keeps its working in memory pays twice.

### 89.1 The ball (6.6, 36)

- **A roll frame is straight code.** All 128 have one outline, the same disc in
  both tables (`tools/fftable.py DISC`), so `ffv_planes` has its rows as MOVSW
  and MOVSB with one ADD between them. `FFBV_RUNS` is 0 for such a ball; the
  frame's bytes are as they were.
- **Any other shape is rectangles** (`vga_shape`): a blur frame, a loose thing,
  a roll of another outline. For each plane, records of four bytes - where, how
  wide (5 at most), how many rows (16) - each run by a block of straight code
  entered at the row that leaves so many. The tool searches for the cheapest
  cover, draws every shape back and fails the build when it is not the frame.
  `ffv_shinit` turns each record's last word into its code's address once a
  launch, in the chunk's own claim. `FFBV_AREA` says where the records are.

A run was 67 clocks beside its bytes. A roll frame is now about 2.8k clocks with
its set-up (7.4k), a blur frame about 5k (7.6k).

### 89.2 A latch copy (36)

`ffv_pcopy` takes a copy of up to 14 addresses a row as that many MOVSBs and two
ADDs: 18 clocks an address and 8 a row, for REP's 17 and 33. Fourteen blocks of
16 rows, 2.7KB. A wider one goes as before. (MOVSW cannot do it: it reads two
addresses before it writes one, and the latches hold the last read.)

**A flipper's change of pose is a list** (38, 80) that `ffv_clist` runs: eight
bytes a copy, the address of its block among them, built by `fftable.py
change_lists` for both tables and kept behind the ball's chunk (`FFBV_PAIR`).
There may be as many bands of rows as pay. Event Horizon's were in the head,
1,048 bytes that are free now; `FFJR_*` and `FFJ_BYTESV` are gone.

### 89.3 The compose (24, 36, 46)

**The glass under the old ball is never read**, its save area has that.

- *A ball that crawls* - the union has so many lines more than the new box as
  `ffv_ufar` has for its addresses more (118.2: any for none, 9 for one, 5, 3, 2,
  1; it was five rows, or an address and a row): the union in the compose buffer,
  made of the old save area and the strips round it off the glass; one copy back.
- *One that went further* than that, the boxes still meeting: the new save area is
  made of the meeting, out of the old one, and strips off the glass; then as section 46.
- *The same box* (a ball held on a flipper that moves): the save area stays.

**What is owed to the glass is looked at once an image** (`ffv_dues`): in the view
or not, and near the ball's two boxes or not. `ffv_ppatch` looks at the near
ones alone; it looked at all, for each of three or four boxes. *(118.2: and not at
all while every one of them waits below the view and the ball.)*

### 89.4 The colours

- **640K's are written from where they stand** (82). Each step of a run and each
  group of a look was copied into `[ffv_pal]` for the window to read. A group's
  record (`PG_*`) now has the place of its colours in the ball's segment: a run's
  step moves it, a look sets them all, a window reads there. Lamps are worked out,
  into a part of that segment the block leaves for them: up to six an image as
  they change, a whole look's four groups an image as before. `ffv_psync` brings
  `[ffv_pal]` up to date before the whole DAC is written.
- A run asleep for 468 seconds or more could wake with its time "not yet come"
  for minutes (a clock of 16 bits, compared by sign). It is due at once now.
- **Event Horizon's cycles** (54) have their period, and where in the straight
  code their colours begin, worked out at the launch.

### 89.5 A loose thing's cell (81)

Where the thing stands the glass is not read: what it keeps goes in whole, and
what is beside that comes off the glass.

### 89.6 Measured

MartyPC, the replayed game of `ffe2.py --frames`, half refresh, 768 images, one
run each; the time between the module's own marks, clocks an image, mean / 95th /
mean of the dearest twentieth. Floors, as every VGA figure is.

| | Event Horizon before | now | 640K before | now |
|---|---|---|---|---|
| the compose | 12,085 / 24,496 / 26,843 | 9,238 / 18,904 / 21,356 | 17,237 / 24,241 / 28,913 | 12,350 / 18,180 / 23,111 |
| the write after the sync | 2,532 / 7,240 / 11,673 | 2,403 / 6,649 / 10,516 | 4,299 / 14,792 / 17,535 | 4,080 / 12,998 / 15,093 |
| the colours | 4,069 / 5,564 / 6,075 | 3,898 / 5,377 / 5,738 | 7,972 / 17,403 / 21,631 | 5,031 / 9,985 / 12,919 |
| a loose thing | | | not timed (its mark was never reached) | 2,161 / 15,306 / 21,162 |
| late images | 11 | 7 | 46 | 16 |

By a sampled profile of 512 images, everything in the module but the displays:
22.0k to 17.5k a frame on Event Horizon and 33.5k to 22.3k on 640K; in the
twentieth of the frames with most work 39.8k to 29.5k and 70.5k to 44.4k. Late
images differ by a few from run to run.

**The same picture:** the replayed game stopped every four images on the build
before and on this one, 128 stops a table, and all 192,000 pixels of the table in
video memory compared. Event Horizon: only the displays' rows, and in some runs the
ball's roll frame, which a long image puts off (24). 640K: those, and at two to six
stops the bug or a prop one image further on in the faster build, never at the next
stop but one. Colours: art, displays and lamps the same, every run and cycle seen a
frame of the file's; ten looks written into the guest, Turbo's ball among them, and
help opened and shut: every DAC entry but the turning runs' equal.

| bytes | before | now |
|---|---|---|
| the module | 38,272 | 42,992 (the copies' blocks 2.7KB, their table 450, the shapes' 430) |
| Event Horizon's ball chunk, unpacked / stored | 33,272 / 13,884 | 37,154 / 16,196 |
| 640K's | 57,024 / 22,713 | 59,240 / 23,985 |
| Event Horizon's head | 20,742 | 19,694 |
| `NEEDKB`, VGA: Event Horizon, 640K | 274, 291 | 283, 298 |
| clusters of the 360KB disks' 354 | 327, 329 | 327, 331 |

### 89.7 Tried and not kept

- **No union at all** (the meeting and the strips for every move): a crawling ball
  then takes five to seven small copies, and a call is a dozen addresses' worth.
  640K's compose was 250 clocks dearer in the mean, 700 at the 95th.
- **Two spans a band of rows** in a change of pose: never cheaper, on any pair.
- **A cover line's emptiness tested first** (60): a quarter of the lines under a
  rail hold none, and the other three quarters would pay for the test. What is
  there is a port write of a byte in place of a word.

### 89.8 Left

The compose is spread thin: no routine but the copies and the ball's bytes has
over 5k of a hot frame, and the cover (3k with a blurred ball under a rail) is by
the byte. A real VGA's wait states are not in any figure here (they can be had since: 123); no path writes or
reads more of its memory than before.

## 90. The ring's rows ahead, and a cheaper line (CGA, Hercules; 2026-12-23)

`ff6845.inc`, one call in `ffeng.asm`. The 6845 cards' late frames were peaks: seven
rows before one wait on the Hercules, three flippers' lines after it, while the mean
frame stood 55k clocks in its waits.

### 90.1 The rows the ring holds

The ring has room for `FV_CAP` whole rows, 102 on the CGA and 91 on the Hercules, and
the view is 96 and 78 of them. `[ffv_vlo]` to `[ffv_vhi]` are the rows it HOLDS: in the
ring as the picture has them, with every sprite in the pose it was asked for. The view
is always among them, but for rows left for after the sync (section 7).

- **`FFV_ROWS` writes only rows that are not held.** A view that turns back finds the
  rows it left.
- **Rows ahead** (`ffv_ahead`: `FFV_HALF` with CX = 4, AX = the PIT counts there are).
  The engine's `ffe_ahead` calls it after the displays' late pass, until it answers
  CF = 1 or the sync is `FFE_AHMARG` counts off; the Shifts are sampled between calls
  and in what is left. One thing a call, the first of these there is time for: a
  sprite whose rows beside the view wait to be mended (118.9); rows on
  the side the view is going, or on both sides of one that stands (6 and 3 a side); a
  sprite the picture is behind for (19.3); a flipper's spans (90.3); a blur frame's
  outline (90.4). A row on the glass, or about to be, is never written over.
- **What changes a line beside the view cuts the range back** to the view's side of it
  (`ffv_vtrim`): a sprite committed, or told and not to be mended there (118.9), a loose
  thing's cell, a display's row, the ball's old box where the view has left it. A sprite owed when the view moves does so
  for the rows the view leaves (`ffv_leave`). Those rows are written again before they
  show.
- **`FFV_HALF` CX = 3** (67.4) waits only for rows that are still to be written.
- `FFV_SHOW` starts the range at the view alone.

**A Hercules row's sides** are written once, by `FFV_SHOW` (`ffv_sides`). Where row R
goes lies row R - 91 or R + 91, two bytes along, so all but a word a side is blank.

### 90.2 The line

`ffv_wlines` is the one writer of a rectangle: a pose, a cell, the display, the
calibration. A whole row's lines are straight code, one copy for an even width and one
for an odd: about 45 clocks a line beside its bytes, by the instruction count, where it
was about 110. The display's rows go by the bytes that were written (`ffv_dsp`, a span a
card row) and not 32 a line from the first dirty row to the last. The list of sprites
the picture is behind for is walked with two compares an entry, off tables by a sprite's
number.

### 90.3 A flipper's change by the bytes that differ

Section 38 left this out for the ring cards: a row cost too much. With 90.2's it pays.
For each pair of a flipper's poses and each 8 lines of its box, the first byte that
differs and the one past the last. Rest to up, priced on the poses at 18 clocks a byte:

| | whole lines, before | spans |
|---|---|---|
| Event Horizon's lower flippers, CGA / Hercules | 15.2k / 24.6k to 25.8k | 8.3k to 8.8k / 13.4k to 13.6k |
| 640K's middle one, CGA / Hercules | 26.3k / 41.4k | 11.2k / 17.1k |

They are worked out from the poses in the module, in slack, from the first image on (a
second or two, reckoned and not timed); until a pair is there its lines go whole. Nothing is in the table file.

### 90.4 The ball

A frame's rows are few shapes (a word masked, all ball, or empty) in runs. `ffv_blit`
lays a whole, uncovered frame a run at a time by code for its shape (`ffv_ol`; the roll
frames' at `FFV_INIT`, the blur frames' in slack), and the box is filled by straight
rows, a block a width.

### 90.5 Measured (MartyPC)

A replayed game of 512 images at half refresh, sampled about every 1,150 clocks, WITH
THE FINE SCROLL ON as it ships. Work is a frame less its waits and what is done only in
its slack.

| clocks a frame | mean, before / now | the dearest 5%, before / now | late of 512 |
|---|---|---|---|
| Event Horizon, CGA | 111.5k / 103.6k | 162.8k / 157.2k | 7 / 2 |
| Event Horizon, Hercules | 127.8k / 106.0k | 202.2k / 169.3k | 9 / 0 |
| 640K, CGA | 92.0k / 87.1k | 161.4k / 158.5k | 5 / 3 |
| 640K, Hercules | 110.1k / 97.9k | 198.8k / 180.9k | 7 / 5 |

One run each. 640K's work differs by 4.7k with where PRESS ANY KEY's blink stood when
the replay began (`ffk_boxes`); these pairs have it the same. What is left in the late
frames is a strike's steps, and on 640K a chase with three flippers in it.

**Checked** with scripts that are not in the tree, not by the suite's rows: at 704 stops
between images every row held, in the view and beside it, is the picture's, every whole
ball is its frame over the picture, every loose thing its cell. With `ffv_gowes`' cut
left out, 90.1's first build failed it: the check found 506 wrong lines in 640K and 4 in Event Horizon. At 88
images a table and card the view is the engine's before this section, but for sprites
asked for in another pose and loose things elsewhere, and for the displays and the
ball's boxes, which that comparison leaves out.

| | before | now |
|---|---|---|
| the CGA's module, the Hercules's | 35,344, 44,992 | 43,952, 53,824 (with 90.6) |
| the engine | | 64 bytes more |
| `FLIPPER.O88` | 56,397 | 60,077, 3 clusters |
| the launch, CGA / Hercules | 17.6 s / 20.9 s | 17.6 s / 21.4 s |

Over 5KB of a module's 8.5KB is tables that are 0 or FFh on the disk. A launch asks
for 9KB more on those cards (`NEEDKB`). By that arithmetic Event Horizon on a Hercules
has about 32KB free at its first frame, where it had 41KB; not read off the heap.

**Tried, and what it taught.**

- `ffv_ahead` with the wheel's margin, 1,600 counts, and the stale list's walk not
  charged to it: Event Horizon on a Hercules had five late frames of 512 where it had
  had six, and most of the five were its own, a whole refresh lost by a little. The walk is charged, and the margin (2,400) has a timer tick
  in it.
- Bands of 4 lines for the spans: up to a sixth fewer clocks on a step between
  neighbouring poses, none on a stroke, and twice the table. Not built.
- The CGA gains least: its ring has 6 rows over, and a view that moves 8 rows an image
  has no room for one ahead.

Not run: a real 6845, kern_mega. (An EGA: 97.6.)

### 90.6 What is paid behind the beam (2026-12-23)

`ffe2.py herc --played` had 1 or 2 wrong images of 359 at every refresh. The rows held
were right. What was found, by the clocks of every write in the images concerned:

- **A flipper out of the view was gone through band by band** and wrote nothing: 5k to
  6.5k clocks each after the sync, where it had been 1.8k. Two of them held the ball's
  box back until the beam was on it (510 pixels at line 92 of the view). `ffv_glass`
  now leaves a box the view has no line of at once.
- **The owed were paid in the order they were told.** A spinner across the view's top
  waited behind two flippers at its foot and was written with the beam 51 lines down:
  its old pose stood a refresh more. That was so before section 90 too (line 29); the
  image then stayed up two refreshes and the check saw the second. `ffv_gowes` keeps the
  list in the beam's order, by a box's first line, and the spinner is paid 29 lines
  before the view. Loose things stay last, as they were told: a thing's old place is
  put back before its new one is written, and both go over a prop that changed.
- **The bands are held to the lines either pose is on**, so a step between two poses
  near the view's foot writes no line that does not differ.
- **The wheel was told too little** (CGA, half refresh, one image in one run: 16 pixels
  of a spinner). It prices a commit by the calibration (19), which times whole rows,
  and part of a row still went the slow way. The dearest commit seen was 1.61 times
  what it was told, and before section 90 it was 1.23. Part of a row is straight code
  too now, and `FFV_WCAL` does what a commit does beside its lines: 1.07.

| three runs a card | before the repair | now |
|---|---|---|
| Hercules, every refresh, wrong of 359 | 1, 1, 2 | 0, 0, 0 |
| CGA, either rate | not run three times | 0, 0, 0 |

The dearest 5% of frames moved by -2.3k to +0.6k clocks over the four pairs of 90.5, no
more than one build's runs differ.

### 90.7 Spare time that ran past its sync, and a new page's rows (2026-12-23)

Found when 640K's attract (64.7) met this section: ten late frames of 1,314 on the
CGA and twelve of 1,014 on the Hercules, where there had been none, in frames with 35k
clocks to spare.

- **`ffv_fresh` in a frame's spare time stops at the first sprite it has not the time
  for**, and puts it behind the others. It used to price every one that was left:
  attract's lamps change by the dozen out of the view, and the list was 10k to 14k
  clocks past the sync.
- **The rows a display's writer changed are trimmed from the held ones once**
  (`ffv_dtrim`), not a row at a time: about 4k clocks of a page that is new all over,
  which had put one page turn of Event Horizon's attract a refresh late on the CGA.

Late now, one run each: 640K CGA 0, Hercules 1; Event Horizon none on either.

## 91. The step and the tables' code, a second pass (2026-12-23)

What section 12.5 began. Nothing here changes a value of either model.

*(Section 118.4 goes on from here: a stroke's strike is 13.3k clocks on Event Horizon's VGA, a step in the open 2.9k.)*

| the step, CGA, CPU clocks (mean / 95th) | before | now |
|---|---|---|
| Event Horizon: a flipper struck | 19,781 / 24,527 | **14,944** / 18,918 |
| ...a wall, a kicker or a target met | 10,093 / 14,534 | **8,305** / 14,694 |
| 640K: a flipper struck | 18,425 / 21,830 | **14,546** / 18,142 |

On the VGA (floors) a strike is 14,617 from 19,437, and 15,084 from 18,877. The
strikes are the first 150 of the 60,000-step scripts, each timed with the three
steps after it from the state the script leaves; the walls' "before" has the
first of the cuts below in it already. The dearest walls (a kicker's, a slingshot's)
have not moved: they go the long way still, by way of the short one's front.

### 91.1 The step

- **A flipper that has stopped is not run** (`ffp_flippers_move`). At rest was
  passed over before; held up at its swing's end was not, and that is a ball
  cradled. A flipper whose step left it at an end, still, stays so until its key
  changes, and a tilt is a key let go.
- **The hit is in registers from end to end** (`ffp_flipper_hitb`): the normal in
  BP and DI, the velocity off the surface in BX and CX. The angle's cosine and
  sine are kept for the place. A ball further from the centre line than the
  thickest part of the flipper is off its face with no multiply (the taper is
  never under 0). The ball is put off the face before its velocity is worked
  out, where the model does it after: neither reads the other.
- **The grip is an addition**: `FRIC_N` is 2 or 3 on every card.
- **The grip's second normal speed is seldom worked out.** The model takes
  `r14(v . n)` again after the bounce. It is `vn - j` but for the roundings: with
  |1 - n^2| at most 1.52e-4 over all 1,972 normals the engine can hold, and |j|
  not over 8,500, never more than 2 away. So the shift's answer is the same
  unless its operand is within 6 of a multiple of 128; there, and past 8,500, the
  two products are made (one strike in five).
- **The speed limit** works on the two sizes and puts the signs back once. After
  a capped strike the step's own limit has nothing to do and is not run.
- **A strike's event runs no rules**: neither table has a line for it. Event
  Horizon's clocks are owed one step more, 640K's are counted as ever.
- **The ball's own place** after it was put off a face is looked up as a move's is
  (`ffp_look`), and the region comes from the same cell.
- **The usual wall** (`ffp_mhit`): a resting contact, or a bounce off plain wall, is
  reflected and let go in registers, its place written once. A kicker, rubber, and
  a leave that is not free go on in `ffp_move`.
- **One compare, `[ffp_vlim]`**, says that a speed has no drag to lose, is in the
  limit and moves whole.
- **Event Horizon's own**: its flippers asked in line; the floor's six cases by a
  table (`FFX_CASES` of a region's class); the gate's columns are none while it is
  open, so a ball in the lane goes the short way.

### 91.2 The image

- **640K looked an event up in three lists** (27, 11 and 11 long); a strike is an
  event a step and is in one of them, for its flare. By the event's code now
  (`ffkw_event.tab`, `ffk_event.by`), made by the assembler from the same lines.
- **640K's boxes**: while a play list runs, only the boxes that have one.
- **A pull of the plunger was a full walk of every prop and lamp in every image**:
  the charge was in the quiet walk's hash. Whether there is one is there now.

### 91.3 What a frame has of it

The physics and the tables' code together, clocks a frame of a replayed game (512
images at half refresh, sampled), and the mean of the dearest 25:

| | mean, before | now | the dearest, before | now |
|---|---|---|---|---|
| Event Horizon, VGA | 30.9k | 21.6k | 56.8k | 35.6k |
| ...CGA | 30.1k | 22.3k | 47.5k | 29.3k |
| ...Hercules | 30.9k | 22.3k | 38.6k | 25.8k |
| 640K, VGA | 30.2k | 22.7k | 58.2k | 36.4k |
| ...CGA | 24.6k | 21.4k | 43.0k | 30.6k |
| ...Hercules | 32.5k | 22.0k | 44.0k | 26.6k |

The dearest frames are not the same frames in both runs. 640K's figures move by
3k to 4k from run to run on their own: the test engine's new game does not tell
the props' clock, and a list of the keyboard's can then run for minutes.

**Bytes**: the engine 592 more; Event Horizon's code 296, 640K's 200.

### 91.4 How it was held to the models

On the host, by an 8086 emulator running the linked engine's own bytes out of a
dump of the guest's memory (not in the tree): both scripts of 60,000 steps on the
three cards, every value of every step; then this build and the one before it side
by side from 6,000 random balls a run - in and near the flippers' boxes, any speed
to the limit, flippers part way, keys changing, a tilt - for eight steps each,
every word of the model the same (Event Horizon's four clocks less what is owed),
with some 500 strikes a run; the events' two routines for every code; the boxes
over 10,080 images a card and Event Horizon's walk over 11,200. The harness was
broken on purpose once (`FRIC_N` 3 for 2) and said so at step 1,158.

### 91.5 Not kept, and proposals

- Eight-bit products and tables of products: the operands are 12 to 14 bits, and
  two 8-bit multiplies cost what one of 16 does (by the instruction count).
- Velocities kept four times over, to round a product with one addition: about 45
  clocks a product by the instruction count, and it overflows for a ball struck twice in a step.
- `FP_MFAST` is as it was: twelve words read and written, all of them wanted.

For the MODELS (none is made): the grip taken from `vn - j` as it stands (350
clocks a strike on average, what the one in five costs now, and some 140 bytes; over
random strikes a speed differs, by 1, in one of 230 with `FRIC_N` 2 and one of 150
with 3); one strike a frame for a ball that lies on a flipper
(section 12.5's list has the others).

## 92. The frame round the model (2026-12-23)

`ffeng.asm`, `ffdisp.inc`. What every frame pays whatever happens in it, and two
budgets. Sections 89, 90, 91 and 93 are the same round's: the VGA's module, the ring
cards', the step, the launch.

### 92.1 The round, measured

The replayed games of `ffe2.py --frames` and `ffk2.py --frames`, 768 frames, MartyPC,
the engine before the round and after it, one run each; the VGA's figures are floors.
Every script of all twelve runs ended where the model has it.

| late frames of 768 | Event Horizon, VGA | CGA | Hercules | 640K, VGA | CGA | Hercules |
|---|---|---|---|---|---|---|
| half refresh, as this machine plays, before / now | 11 / 2 | 3 / 0 | 19 / 0 | 42 / 5 | 12 / 1 | 11 / 0 |
| every refresh | 250 / 37 | 260 / 87 | 279 / 107 | 526 / 184 | 173 / 70 | 186 / 99 |

Work is a frame less its waits and what is done in them, by a profile of 512 frames at
half refresh (`FFS_FINE` off), taken before the blur's repair in 92.2:

| clocks a frame, before / now | mean | the dearest 5% |
|---|---|---|
| Event Horizon, VGA | 81.7k / 69.4k | 134.9k / 120.9k |
| ...CGA | 99.7k / 81.4k | 152.7k / 126.8k |
| ...Hercules | 118.2k / 87.4k | 186.7k / 154.7k |
| 640K, VGA | 90.4k / 75.6k | 157.7k / 128.0k |
| ...CGA | 83.3k / 73.4k | 154.4k / 134.3k |
| ...Hercules | 108.8k / 85.5k | 198.9k / 166.6k |

A ball at every refresh still does not hold on a 4.77 MHz machine, and section 17's test
still kept it at half: its piece of arithmetic took 20,352 counts (20,357 before). (101 is
the test now, and says the same.)

### 92.2 The pole by shears (`ffe_turn`)

The ball's turn was twelve 16-bit products, a direction, a sine and a cosine, about 4.5k
clocks, to pick one of 128 frames. It is THREE SHEARS now: xy += z v/16,
z -= xy.v/8, xy += z v/16, v the travel in whole units - six 8-bit products on the pole's
high bytes, and no direction at all. A travel over 5 is made in halves. Back to length 1
by one Newton step, six 8-bit products more, every eighth turn and after each long one.
About 1.3k clocks an image in the mean.

Held on the host to an exact rotation, 18,000 turns a speed: wrong by 0.7 of a degree in
the mean at a travel of 5, 1.5 at 10, 4.1 at 15; the frames stand some 18 degrees apart.
The length stays within 3% of 1.

- The travel's length, which also picks the blur frame, is `ffp_limit.m`'s: it takes the
  two SIZES with the greater in AX, and answers in BX. For a day it was handed the signed
  travel and read in AX: any travel to the left was the top speed, one straight up or
  down was none (the owner: the "super fast" ball "even when it is barely moving").
  `tests/flipper/ffroll.py` (`flipper-roll-<card>`) holds speed, blur, direction and turn
  to the model's travel on every image: the turn is 0.4 to 0.9 of a degree out in the
  mean, 8.9 at most.
- While a blur frame shows, the pole is on no glass and is not turned.
- A long image (section 24) does not turn it, and that image's turn is not made up.
- A ball that stays where it is drawn (118.17) turns no pole. The travel is from where the pole
  was last turned to, `[ffe_ox]`, `[ffe_oy]`: an image that stays leaves them, so nothing is lost.
- The scripted path turns by the same routine; its segments' cosines are read by nobody.

### 92.3 The normals fill in the waits

`ffp_nfill` (section 37) is asked once a round of `ffe_kwait` and not once an image. The
table is full sooner and no frame's work pays for it.

### 92.4 Keys

A key map that is the last frame's word for word - most frames - has no edge in it, and
the model's input is the last one: one compare of eight words for thirty-one tests.

The first map after a launch always counts as new (`ffa_init`): attract holds the start
keys for down until it has looked at a map, and with none looked at the first Enter,
R or Space of the sitting did nothing.

### 92.5 The camera

A ball in play, in the zone, at a |vy| no faster than `[ffe_vth]` (the slower of the two
speeds it is chased at, less what five steps an image and 1.3 lines a unit make of it):
steps 4 to 9 of the rule all say no step, so none is looked at. `ffe2.py --camera` holds
every image to the rule.

### 92.6 The display's words

In play they are looked at every other frame, unless a step had an event, something is
owed, a note or attract is up, or a message is in its last frame. A mode's seconds can
be a frame late.

### 92.7 The reserve under a pulled plunger

Section 43 gives the display all but a quarter of the reserve when no ball moves. A ball
on a plunger that is being pulled is drawn lower each image, and its compose is 20k to
30k clocks on the VGA: four of eleven late frames of 768 were these. It is half then.

A frame's rows can now come before the half-view's frame has begun (`FFE_HOPEN`, 14.8k
clocks after the present), so before anyone may show the last image's whole line
(67.3); and once `FFV_ROWS` has the new image's, that is the line `FFV_HALF` shows. The
half line stood a second refresh, or the new view came one early: 2 images of 239 on the
scripted path. `ffe_rowsw` waits for it now, ahead of the rows.

### 92.8 Built, measured and taken out: a step ahead

The next image's first step was made in this one's wait, on keys read there, when 36k
clocks were left: an idle frame lending to a strike's. With the old step it took Event
Horizon's late frames on the VGA from 7 to 4. On the merged tree it changed none on any
card (3 and 3, 0 and 0, 0 and 3 of 512), and a key pressed in the last 9 ms before a
frame reached one step in four late. A second step ahead bought nothing at any time.

### 92.9 What is left

- The late frames of the VGA: three or four strikes in a frame with a flipper's
  pose under the ball, and now and then a call of the displays' late pass that takes
  twice what it was given (2 of 1,200 calls: not explained then; 118.6 has it, a budget
  that went under 0, and it is mended).
- The sequencer, 6k clocks a frame in the mean with the kernel's tone calls (4.7k since
  118.8, which says where they go). It steps once or twice a frame, so there is nothing
  to batch.

| free memory in play, KB, 640KB machines | VGA | CGA | Hercules |
|---|---|---|---|
| before / now | 129 / 80.5 | 102 / 68 | 53 / 48.5 |

27.5KB of the VGA's and the CGA's is the window's part, which stays for the way back and
goes when a launch wants the room (93).

## 93. A launch in half the time (2026-12-23)

What a player waits for on a 360KB floppy: the window, Enter to the first
frame, and the window again after a game. Measured on MartyPC by stopping at
every int 13h call. Sections 89 to 92 are other rounds'.

### 93.1 What a read costs

A launch's reads took 13.8 of the VGA's 22.1 s. **A call costs its sectors, nine
to a turn of the disk (200 ms), and one turn more**: the next cylinder's first
sector passes while the BIOS is still stepping the head and waiting for it to
settle. So 18 sectors are 590 ms, 9 are 390 and 2 are 200 to 350. What a launch
pays for is calls. Reads were a chunk each, so nearly every chunk began and
ended inside a cylinder: 42 calls on the VGA for 365 sectors, where 21 would do.

Section 39 merged reads and saved one call of thirty, and concluded that the
seams were not where the time was. It merged four pairs whose chunks were still
laid a kilobyte apart, in a file whose cylinders it did not look at.

### 93.2 Groups

**What a card reads one after another is one read** (`tools/fftable.py grouped`,
`flipper.asm ff_groups`). Chunks that lie in the file with not a byte between them
are a GROUP. It is read to the END of one staging buffer and each chunk is
unpacked from there to where it lives. The buffer is the ring cards' picture's own
claim, whose chunk is the group's last and is unpacked in its place; the VGA's is
65,024 bytes, and goes back when the table is in VRAM (or stays, with the table's cast in it: 121.5). A chunk that is unpacked at
the buffer's front must end no later than its own packed bytes do, so it covers
nothing still to come; the tool holds every group to that and to the buffer's
size, and finds the fewest groups.

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon: reads after the head, before / now | 10 / 4 | 6 / 2 | 7 / 2 |
| 640K | 11 / 5 | 6 / 2 | 7 / 3 |
| int 13h calls of a whole launch, Event Horizon | 42 / 26 | 26 / 20 | 29 / 23 |

- The file: the head and the code; the VGA's ball; what every card reads; the
  Hercules's; the VGA's bands; the CGA's. So the chunks in common are one run with
  the VGA's ball before them and one with the Hercules's behind. A group may begin
  inside a cluster. A card's own of what the others share (640K's second map, the
  Hercules's) made the others' a copy each, 714 bytes; not since 126.17.
- **The VGA's ball is read on the desktop**, its bands in the bracket: the module
  wants the cover, which rides the ball's chunk, before it takes the mode.
- A group begins on a cylinder where that takes one off its read, six clusters a
  file at most (`SPARE`). It counts from the file's start, which is a cylinder's
  on the 360KB disks `make flipperdisk` writes. A disk the files are copied to
  loads as well, a call or two slower.
- A long group is read 18KB at a time, so that the bar moves.
- A page's end (64KB) inside the buffer cuts a read in two, and the second half waits a
  turn. A group whose chunks are all unpacked elsewhere lies clear of it where it can.
- Claims are the unpacked size and no more: the kilobyte each had for its read is
  gone.

### 93.3 The frames' shifts, and the load module

*(Since 122 the shifts are the video modules' to make, at `FFV_INIT`; the load module has none of it.)*

**The four shifts of the ball's frames** (section 6.7) are made in registers
(`ffload.inc ffl_four`): a row is held in AX, BX and DX and turned two bits a copy.
It was a byte at a time ORed into memory, 850 clocks a row a copy on the CGA; 230
now. 1.74 s became 0.48 on the CGA, 2.80 became 0.5 on the Hercules.

**The load module is the spine's** (`ffload.inc`, near routines `ffl_*`). As a part
it was 0.4 s of every launch for 1.2KB, and one of the eight claims an owner may
hold. The spine's image is 1.8KB bigger with all of this section in it.

*(Its parts are packed as the tables are now: section 117.)*
**The package is LZ4**, not LZB: 7 clusters more on the disk, and unpacking the
engine and a video module is 0.55 s where it was 1.55.

### 93.4 What is ready before Enter

`WC_ONTIMER` (`ffshell.inc ff_ontimer`) takes one step every 0.4 s: the picture; the
engine; the card's video module; the selected table's head and code, linked; the
settings where a name is new. After a game and after another table is picked it
begins again at the engine. A step is a second or two in which the window answers
nothing, so one begins only when the pointer has stood still since the last
look, nothing was pressed, our window is in front, and a launch would not be
refused for memory. All steps take about 9 s. Enter in the middle waits for the
step at hand and finds done what is done. `ff_load` calls the same three routines,
so a launch without them is the same launch.

**Whose disk they read** (85.5). Nobody pressed for these reads and a hand may be at the
drive, so each step asks first, of the disk itself (`ff_afresh`): the game's own for the
package's parts (`ff_home`), the selected table's for its code (`ff_there1`). What comes is
added up before it is used, pressed or not (`[ff_bg]`; `ff_psums` for the parts). A step
that meets another disk, or a wrong byte, keeps nothing, says nothing and reads no more;
the launch is left all of it, and then asks the drive afresh (`[ff_doubt]`).

**A table made ready is used only while it is the one in the drive** (`ff_still`): its
file is there, by name and size, asked of the disk itself, and the sum of its head on the
disk is the one in hand - the head has every chunk's in it. If not, the launch reads the
head as if nothing were ready. It costs a ready launch 0.5 s or so. A press of "Reload
tables" forgets what was ready, whichever disk is in. A hard disk is not asked: there a
table replaced while it stands ready is refused once as damaged, and that forgets it too (`ff_launch`).

`python3 tests/flipper/ffe15.py --only ready` (rows `flipper-reload-ready-*`) changes the disk
at the first int 13h call of each of those reads, for one with the same names and for
one with none, puts a wrong byte in each, and changes the disk behind a table that
stands ready, at once and later, for another and for another build of itself.

What it holds: 125KB while the window stands with a VGA, 126 with a CGA, 136 with a
Hercules, where the shell alone was 28 (83 after the first game). Nothing of the
table's own memory is claimed before Enter: a package's claim cannot be one the
kernel may take back.

`[ff_tabin]` says whose code stands linked, by its record. A game writes among it, so `ff_main`
clears it.

A table read this way is kept only when its head has the name the list has for it: a
disk changed during the read can hold another table on the same sectors, whole and
with its sums right (a floppy with `640K.FFT` alone, in Event Horizon's place).

### 93.5 The window after a game

The shell's part stays through a game. A claim that is refused - the ninth, or
for want of memory - takes it and asks again (`ff_claimp`). A Hercules launch has
eight claims of its own and gives it up first. Where it stayed, `ff_shback` takes
the score inside the bracket and the kernel's own repaint of the desktop draws the
face: nothing is read. Where it did not, the face comes back without its picture
and the picture after it. A better score is written with the face already up.

The window opens before its picture is read, and the settings keep where ONE table's
picture is and what a launch of it takes, the table's the window opens on (`FFY_PICR`,
`_PICN`, `_PICE`, 24 bytes behind the records), so that opening costs no read of its head. A
picture whose bytes do not add up to its entry's sum is looked for afresh, once.

### 93.6 Memory

KB, both tables' launches at their most, without the kernel's own caches; "before" is
the build this began from, "now" with sections 89 to 91's modules, 4 to 9KB bigger:

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon, before / now | 321.5 / 369 | 365.5 / 398.5 | 452 / 457 |
| ...of it the shell's part, which goes if it must | 0 / 28 | 0 / 28 | 0 / 0 |
| 640K | 339 / 383.5 | 328.5 / 361.5 | 422.5 / 427.5 |

`NEEDKB` is these less the engine and the shell, and 6 (60.9 has the three tables' now). After a press of "Reload tables"
the kept bytes come on top (85.5), in the video module's claim.

### 93.7 Measured

Guest seconds, MartyPC, a 360KB floppy; the VGA's unpacking and upload are floors.
"At once" is Enter as the window comes up, "ready" after 24 s in it, both with the
disk asked for as section 85.5 wants it. Ready was 0.5 to 1.2 s less before that.

| Enter to the first frame | before | at once | ready |
|---|---|---|---|
| Event Horizon, VGA | 22.2 | 19.7 | **15.2** |
| CGA | 17.1 | 13.9 | **9.0** |
| Hercules | 20.3 | 17.0 | **11.3** |
| 640K, VGA | 23.8 | 21.8 | **16.8** |
| CGA | 15.8 | 13.0 | **7.6** |
| Hercules | 19.8 | 14.6 | **9.2** |

| | VGA | CGA | Hercules |
|---|---|---|---|
| a second launch, Event Horizon | 20.1 / 15.2 | 14.9 / 9.0 | 17.8 / 11.4 |
| Esc to the window, Event Horizon | 3.3 / 0.9 | 3.6 / 0.6 | 2.3 / 2.4 |
| ...640K, with a best score to write | 4.7 / 2.2 | 3.7 / 1.9 | 3.6 / 3.7 |
| the double-click to the window, first opening | 11.5 / 8.4 | 11.6 / 8.9 | 12.0 / 8.7 |
| ...again (about 5 s of each is the pointer's travel) | 9.6 / 7.2 | 9.8 / 6.8 | 10.1 / 6.9 |

(A Hercules's return ends when its settings have been looked at; the face is up sooner.)

| | before | now |
|---|---|---|
| `FLIPPER.O88`, "Reload tables" and sections 89 to 92 in it | 56,397 | 73,500 |
| the 360KB disk with Event Horizon, clusters of 354 | 325 | 341 |
| ...with 640K | 329 | 346 |

Every chunk in memory and all four planes of the VGA's memory were compared at the
first frame with the build before, on all six: the same bytes.

### 93.8 Tried, and not kept

- **Files laid with a gap at each cylinder**, so that the next one's data comes
  when the head is ready: 16 sectors in two turns for 18 in three, a third
  faster on paper. Built. One cluster's gap is 38 ms and the BIOS's wait for the
  head with the kernel's 20 ms between calls is longer: every read lost the turn
  all the same, and had fewer sectors. Two clusters' gap would do, for a sixth, and
  wants 66 clusters a disk has not got.
- **LZB for the table**: 3KB off a band of the VGA's and about 0.2 s of reading,
  for 0.4 s more of unpacking.
- **Another order of the art**: by columns the CGA's and the Hercules's pictures
  pack 1.3KB to 2.9KB smaller, each band, and turning them back costs what the
  read saves. By differences between rows everything packs worse.
- **The VGA's upload** is at the floor of its loop, 26.6 clocks a byte. Writing
  through chain-4 and closing the planes up by latch copies would be about half,
  and rests on where a card's chain-4 puts a byte, which clones differ in. Not
  built.

### 93.9 Not done

- Not run: a real machine. (86Box: 117.5. kern_mega: 9.)
- With no press made, a disk changed while Enter's own load runs is met as it always was:
  by a chunk that will not unpack.

## 94. The Singularity: Event Horizon's finale

What the third lock begins. `sim/RULES.md` ("The Singularity") is the rule in words and
`ffsim.py` the specification; this is what the engine and the cards do with it.

### 94.1 The state

Three words of the model, in `ffehd.inc`:

| word | |
|---|---|
| `ffs_fin` | 0: no finale. 1 to 3: the probe in play, or the next to be let go. 4: its total is on show |
| `ffs_fin_v` (dword) | what the open hole pays now; at 4, the total |
| `ffs_fin_s0` (dword) | the score as the third lock found it |

`locks` stays 3 at the third lock and goes to 2, 1 and 0 as a probe is let go, so the
sprites of 62 leave one by one with no code of their own. The other words the finale
moves are ones there were. No state is new: the beat between two probes and the total
are `FFST_DRAINED` with a timer (`FIN_T`, `FIN_TOT`), so everything that asks "does a
ball move" is right already. `FFST_DRAINED` no longer means that a serve follows:
**ask `ffs_fin` first** (0, or 4: a serve).

- **One event is new**, `FFEV_FINALE` (40, Event Horizon's own: `ffeha.inc`). Its
  argument: 0 the total begins; 1 to 3 that probe is let go; 4 the ramp, 5 and 6 the
  left and the right orbit, 7 HORIZON, 8 the hole. 4 to 8 come with `FFEV_JACKPOT` (3, or
  4 for the hole), which has the sound and the lamp's flash.
- **A probe's fall** (`ffp_free`): from the hole's place, 20 pixels apart and 20 lines
  under it. `FREE_VY`, `FREE_VX`, and `HOLE_COOL` as after an eject.
- One ball is live at a time, as ever.

- **The ball served after a lock has no tilt on it**: `ffp_held` clears `tilted` and `tilt_m`
  as the drain does, when `hole_serve` lets the next ball go.

### 94.2 What is seen

*Dark* is the third lock's hold and the beat after it: `ffs_fin` 1 and no ball in play.

| | the VGA | the CGA | the Hercules |
|---|---|---|---|
| the third lock's hold (3.0 s) | the disk's colours turn BACKWARDS, three times as fast, and fade to 3/16; the table is dark (the mood of 32); no lamp but HORIZON's standing targets | the disk turns by its poses; the mood; no lamp | the disk turns; no lamp |
| the beat (1.5 s) | the disk comes up in the finale's own colours | it turns | it turns |
| a probe in play | those colours, still backwards; the table lit; the lit shots and the hole's ring blink | the table lit; the disk stands; the lamps and ring blink | the same |
| the next beats, and the hole's hold | the same | the disk turns | the disk turns |
| the total (4 s) | the table's own colours come up, turning their own way | the disk stands | the disk stands |

- **The disk's poses on the CGA and the Hercules** are new (94.4): neither had any. They
  are run only while no ball moves, which is when the view is by the hole and the frame
  has time: a turn in play would be a pose of a kilobyte every few images under a ball.
- **The camera, between two probes,** goes to line 200 and not to the hole's own, 300: the
  dead zone's rule then stops a view that comes up from the drain with the upper display
  whole in it, which says which probe is next, and the locked probes in it too. With 300 it
  stopped at 250, where no display is.
- The displays: an objective with the probe's number and what the hole pays, GET READY
  between two, a message at each jackpot, the total. The upper line is the score, as ever.
- The song is `msingul` from the third lock to the serve after the total, with stings
  over it: 23 s of the model's clock was one pass of it and could end in the finale.

### 94.3 A cycle told what to do: `FFVP_CYC`

`FFV_PAL` with AL = `FFVP_CYC` (83h) and ES:SI = a record of six bytes (`FFCY_*`), at
any time but inside a window. The cycle's turn, its period in refreshes, how bright its
colours are (0 to 16 sixteenths), and where in ES its colours are (3 bytes each; 0: the
file's own). Any table may use it; one that does not pays a compare in a window that is
not a frame's first.

The module makes the cycle's doubled run again and changes nothing of its clock
(54): the step that is due is due when it was, and goes to the DAC by the same writes.
So a cycle never stops for it, and a fade is a call a level. The engine's side is
`ffe_disk`, asked once a frame; with no finale that is one compare.

### 94.4 The disk's poses (CGA, Hercules)

The disk's index is the phase of a three-armed spiral, so a pose is the plate with the
index moved on: `sim/props.py` makes two, 11 and 5 of the 16, a third of the run apart, in
the order that turns it backwards. The bright arms alone, 56 pixels by 44 lines (the rim is
an even tone on both cards). A driver of its own, `FFJK_DISK` (11): its poses in turn,
seven a second by the model's clock, while the Singularity runs and no ball moves; it
counts as a struck prop does, so the quiet walk of 19 looks at it and at little else. Its
box holds the ring's and the probes', which the module puts back over it (16.3); the ring
is still while it turns.

### 94.5 What it is held to

- `sim/checks.py` (p): each probe's fall at 140, 120, 100 and 70 steps a second, and the rule.
- `tests/flipper/ffstg_fin.py`, played by `ffstage.py` (97) in the guest and the model
  together: whole finales that meet every argument of the event, the third lock in Time
  Dilation, each jackpot with the hole at its most, a tilt, the total's key. Every word of
  the model and every event, after every step, on the three cards.
- `tests/flipper/fffin.py` (rows `flipper-finale-*`): a finale through the real frame, stopped
  in fifteen places: the model's values, the glass against the picture, the lamps, the mood,
  the disk's pose and the DAC's sixteen entries, the words, the song, a display whole in the
  view between two probes; and the late frames.

## 95. The bonus counted out, high scores, and the options

Three things every table has from the engine and the window. A
table does nothing for any of them but say `[ffe_balls]` where it said 3.

### 95.1 Where the code is

**In the engine** (`ffhigh.inc`, included by `ffeng.asm`), resident. The other two places
were weighed:

- *A part fetched when a game ends.* A Hercules launch holds eight claims of the eight an
  owner may (5.1), so there is none for it; and the disk in the drive when a game ends
  need not be the game's (85.5).
- *The window.* It is not here on a Hercules (93.5), and the entry belongs on the
  table's own display.

What it costs an ordinary image: one compare in `ffe_keys` and one where the display's
words are looked at, both of `[ffn_on]`.

### 95.2 The bonus counted out

- **Begun by** a ball's end: the event whose record in the table's words is "the message
  comes down" (0FEh). `FFTH_FIG` says the bonus (`FFWC_BONUS`) and the multiplier
  (`FFWC_MULT`). Nothing to count: nothing is shown. A table that draws its own displays
  (`FFTH_ASK`: 640K) is never asked: it counts on a page of its own.
- **Shown:** `BALL n OVER`, and under it `BONUS`, what is left of the ball's own points,
  and `Xn`. The score above climbs by those points times n. At the end the second line
  is the whole bonus.
- **The clock is the model's steps**: a quarter of a second to read it, twelve ticks a
  second, 16 ticks at most (a tick is 100 points or as many hundreds as that takes), and
  the total until 2.4 s. The hold is the model's `BONUS_T` as it was, 2.5 s, so the trace
  is the same (D6). A pause stops it.
- **It is presentation.** The model's score has the bonus in it from the drain; the
  display shows it less what is not counted yet.
- A tick is `FFSO_BONUS` ("BONUS_TICK" of `sfx.map`).
- **Hurried** by a flipper or the plunger: the model ends the hold (half a second in), and
  the score is then whole at once. After the last ball there is no hold, so the engine
  ends the count itself on such a key.
- The last ball's is counted too: `GAME OVER` waits for it.

### 95.3 The three best

**In the engine** `ffe_hs` is three records of 7 bytes, best first: the score, three
letters. The spine writes them before `FFE_INIT` and reads them after the game
(`FFE_HSP`, a word more in the engine's header; `[ffn_on]` is the byte behind them). So
the engine knows the third best, and the spine need not know there was an entry.
`[ffe_hi]`, the best score a table shows, starts as the first of them; no table
brings one of its own. (640K did, 640,000: the window said NO SCORE YET until a game was
over and BEST 640,000 after it, which the owner took for a fault, on 2026-12-24. Its page of
the best says 640K IS ENOUGH from 640,000 up instead, and is not shown while there is no score.)

**When a game ends** its score is held to the three. A better one goes in at its place
AT ONCE, with the last name given (or A), so that a player who leaves in the middle of
the entry keeps the score. Then, the bonus counted and no clip showing:

    A B C              the letters, big; the one being chosen blinks
    ENTER INITIALS
    1ST   1,234,567

| key | does |
|---|---|
| a Shift, the left and right arrows, `/` | the letter before, the letter after; held, it goes on |
| Space, Down, Enter | takes the letter; the third ends the entry |
| A to Z, 0 to 9 | that letter, and on to the next |
| `<` (in the ring, after the space), Backspace | back a letter |
| Esc | leaves the table, with what is there (a `<` that shows is a space: `ff_shthree`) |

- The ring is A to Z, 0 to 9, a space, `<`.
- **Z and M are letters here**, though they flip in play: a player who types a name must
  get the Z. A typed letter in the third place does not end the entry, so that a finger
  that flips with Z has not given a name.
- 30 s with no key ends it. What is held as it begins is nobody's until it has come up,
  and so is the key that ends it.
- F, H and P are letters while it is up: the spine asks `[ffn_on]` before it leaves for an
  F or opens help.
- A game cannot begin meanwhile, and attract does not count. ANY KEY (98.1) begins one
  a second and a half after the name is done.

**Attract** has one page more, the engine's, after the table's last: the three, best over
the rule. It is up when there is a best score.

    1 ABC 1,234,567
    ----------------
    2 DEF   900,000
    3 GHI   250,000

The top line is of the small letters, in the middle of the rows the score's big ones have: written as rows of
the canvas (`FFV_DTEXT` 5), after the layer was made dark (6), and dark again when the page
goes. A score kept with no name shows `---`.

**The window** shows two in the read-out: the best, with its letters for the word BEST, and
under it the player's own: the last game's score with the letters it was given (LAST
when it is not of the three), or, before a game, the second best (`2ND` when it has no
name). It was the last over the best, so a score with a name that was not the best was
nowhere to be seen, and the owner took it for not kept (2026-12-23). With one score the
last, or the table's name, stands over it. Another disk's tables forget the last score.

### 95.4 The settings file

`FLIPPER.CFG` is 1,020 bytes (680): behind what was there, for each of the twenty tables,
17 bytes (`FFY_HI`): the best's three letters, the second score and its letters, the third
and its. The best score stays in the table's record, so bytes 4 to 20 of `ffe_hs` are the
17 as they lie. A file of 272, 656 or 680 bytes is read as before, its best score with
no name, and written as 1,020. Two sectors, as it was, and in one piece. The spine's block is
340 bytes bigger.

### 95.5 The options

| | values | in `FFY_SET` | in the engine |
|---|---|---|---|
| Five balls a game | off: 3 | `FFYO_BALL5` | `[ffe_balls]`, which a table's rules read (`ffexp.inc`) |
| Tilt | strict, normal, loose | `FFYO_STRICT`, `FFYO_LOOSE` | the card's `TILT_MAX` halved, as it is, or half as much again, once at `FFE_INIT` |
| The arrows flip | off: set 1 | `FFYO_KEYS2` | the map's bits exchanged in `ffe_input` |

The bits are the high four of `FFY_SET`, 0 in every older file. `FFL_SET`'s high byte takes
them to the engine. All off is the model as it was, step for step.

**Tilt.** A nudge adds `TILT_ADD` (3 s of steps) and the meter runs down by one a step.
Normal tilts at the third nudge in 1.9 s; strict at the second in 2.4 s; loose at the
fourth in 1.3 s. 640K warns when a first nudge has not run down, so strict gives it no warning.

**The models** have the same two: `Sim.balls`, 3, and `K["TILT_MAX"]`, which a test may change.

**The keys.** Set 2 is set 1 with the arrows and Z, `/`, M exchanged, after the map is
read: the left and right arrows flip, Z nudges left, `/` and M right. Up nudges up, Space
and Down are the plunger (640K: Turbo), and both Shifts flip, in both. The Shifts'
sampling (27) and the typed keys' latch (22) are before it and know nothing of it.

**What names the keys.** The window's two lines of them follow the box. **The help pages**
are the table's own words, and every table's name them alike; so the spine changes those
words in the chunk it has just read (`ff_hset2`), and no table's page has two sets on it:

| in the file | with set 2 |
|---|---|
| `Left Shift or Z` | `Left Shift or` and the left arrow |
| `Right Shift, / or M` | `Right Shift or` and the right arrow |
| the left, right and up arrows, a space between | `Z / ` and the up arrow |

A page whose words are others is shown as it is; `ffhs.py --options` reads both tables'
pages with set 2 on.

**The page.** Difficulty and Camera are gone, and with them the greyed list. The third column
is the tilt's group of three and the two boxes, six rows, which a CGA's desktop has. Keys: T, G, K.
A box under a group stands apart from it by 6 to 8 rows (`L_OG`), in all three columns: Ball every
refresh and Fine scroll read as two more ways of the dot display (the owner, 2026-12-24).

### 95.6 The checks, and what it takes

`tests/flipper/ffhs.py`, on the shipped engine: the count image by image, both ways of
giving a name, attract's page dot for dot, the window's file, and another boot from that
disk; `--options` the balls, the nudges a tilt takes, both sets of keys and the help
pages' words; `--k640` either of them on 640K. The step traces are as they were.

The TEST engine opens with none of it (`[ffn_auto]` 0), as with attract, so that the checks
written before drive a game as they did. A part may be 65,024 bytes, so it runs 48 steps a
batch (64) and logs 104 bytes of each at most (128): some 1,500 are left. *(40 steps a batch
since section 118: `FFE_TBATCH`, and `BATCH` in `ffe2.py` and `ffk2.py`.)*

| bytes, beside the tree it was merged into | |
|---|---|
| the engine | 1,824 more |
| the spine: image, bss (the settings' record) | 166, 341 more |
| so what a game holds, on every card | 2,331 more |
| a table's code: Event Horizon, 640K | under 10 each |
| `FLIPPER.O88`; clusters of a 360KB disk's 354 | 1,895 more; Event Horizon's 350, 640K's 351 |

Late frames of 768 at half refresh, one run each: Event Horizon 3, 0 and 0 on the VGA, the CGA
and the Hercules; 640K 6, 1 and 0.

## 96. The browser page

`docs/flipper-page/index.html`: one page that plays every table, with the game's own models,
art, words, clips, bank and songs. It is checked in. `docs/plans/floppy-flipper/web/` builds it
(`make flipperpage`, on demand; `make flipperpage-check` and the row `flipper-page` say whether it is behind the
tables), and `web/README.md` there says what the page asks of a table, and how
one is added. No part of the game is made from it.

What it takes from here and is held to (`web/webcheck.js`): the models, step for step against
the Python (12, 73); the sequencer, register for register against `tools/ffmusic.py` and
`kmusic.py` (14, 88); which song a state wants (28); the display's words, out of
`tools/fftable.py`'s OBJECTIVES and MESSAGES (29); the clips and the camera that frames them
(30, 43, 49); the skill shot's page (61); the show and the help pages (64, 66), and 640K's, with
its look a leg and a page (64.7, 98.2); the finale (94) when the model has it; the bonus counted out, the three best scores
with initials, the page of them between games, and the options of balls and tilt (95), the displays
dot for dot by `ffhs.py`'s `canvas()`.

Where it differs: it draws at the screen's rate; "Arrows flip" is its first set of keys, and the
game's are the second, and with the first Z, `/` and the Shifts flip too and A, D and W nudge, where the
game's other set (95.5) nudges with Z, `/`, M and Up; the help's first page names the page's own keys; a game
starts by any key; a best score is kept, with no name, from a game left before its end; the last name given is
remembered from one day to the next.

## 97. What the checks reach, and states staged (2026-12-23)

A step trace proves the guest is the model on the steps its script plays. It says
nothing of a rule that no step of it ran, and nobody could see which those were: the
traces' games, 60,000 steps a card, had no tilt and no third lock, none of what Lights
Out, Hawking Radiation and Spaghettification pay, no multiplier above x3; 640K's had no
BOOT and nothing of a tilt's but its message. This section is the list, the scripts that
fill it, and how a state is put into the guest.

### 97.1 The list (`tests/flipper/ffgaps.py`)

Host only, about 40 seconds for both tables and all three step rates. It plays, in the
models, the scripts the rows play - the traces' recorders are read out of `ffe2.py` and
`ffk2.py`, so there is no second copy - and lists what each met:

- **the items**: every event with every argument it can have, every state, mode,
  program, card, multiplier, launch place, clip, and the crossings a rule is about (a
  saved ball that is locked, an award in a tilt, a ball lost while os8088 runs);
- **the conditions**: the models' source is read, and every test of an `if`, a `while`
  and a conditional expression, and each side of an `and` or `or`, is wrapped and its
  answers kept, true and false. A rule somebody adds is on the list with no word here.

Exit 1 when a card's scripts leave something out and `UNMET` has no reason for it, when
a reason there stands for nothing any more, or when a stage does not meet what it claims.
Suite row `flipper-coverage`. (Event Horizon and 640K. ESCAPEMENT is not on the list and has no
staged scripts: what holds it is 113's trace, 114.6 and 115.)

| | on the list | the trace meets (VGA, CGA, Hercules) | with the staged scripts | unmet, each with a reason |
|---|---|---|---|---|
| Event Horizon | 847 | 625, 626, 658 | all but the last column | 24 |
| 640K | 968 | 817, 800, 793 | all but the last column | 20 |

The reasons are of three kinds: a constant that switches a rule another way and is not
turned; a place no ball can be (the map's edges are solid; the captive ball's shaft); a
guard that what stands before it makes needless.

`ffgaps.py --mutants` is the other half: every condition of a model turned round, every
comparison's end moved by one and every number raised by one, a place at a time, and the
staged inputs played again (the CGA's rate, under a minute a table). A change no step
shows is one the guest could have too. Of 873 places in Event Horizon's step 648 are seen,
of 748 in 640K's 646. In `rules()` none is missed; in `krules()` nine, which are the same
rule written another way (a flag of 2 for 1, a limit met exactly). The rest are the
physics': a comparison's end moved by 1/256 of a unit, a sign asked of a 0, and what
97.1's reasons say no ball meets.

### 97.2 Staging (`tests/flipper/ffstage.py`, class `Stage`)

`hold()` stops the test engine between two steps; `put({field: value})` writes the
model's fields, by the model's own names, into the guest's words of the same names
(`ffs_*`, found in the maps); `steps()` plays inputs and gives back the WHOLE state after
each step, or `go()` lets the frame run on from there. No game code is in it: the test
engine logs what a list of places says (`[ffe_tlist]`), and the host writes a list of the
model's two blocks, `ffs_z0` to `ffs_z1` and `ffx_z0` to `ffx_z1`.

What the physics and the rules REMEMBER between steps beside the model's fields is made
to fit the new state, or to know nothing (`Stage.forget`):

| words | set to |
|---|---|
| `ffp_rkey` | 0FFFEh: no cell remembered |
| `ffp_fst`, `ffp_frest`, `ffp_fkeys`, `ffp_fsz` | 0: no flipper known to be still, no side known to be 0 |
| `ffp_wcl` | each stroke's rate, from its cap |
| Event Horizon: `ffp_rc`, `ffp_busy`, `ffp_tleft` and `ffp_tdue0`, `ffp_sg0` | the region's class; 1; the mode's clock, nothing owed; the gate's columns |
| 640K: `ffk_band`, `ffp_sg1`, `ffp_sb1`, `FFQ_STEPS` | the ball's band; the door's and the bank's columns; 4, or 5 in Turbo |

**A word of that kind that somebody adds wants a line there.** A field a model gains is
staged and compared from then on; one the guest has no word for stops the run by name.

### 97.3 The staged scripts

`ffgaps.py`'s `stages_eh` and `stages_k640`, and any `ffstg_*.py` beside them (`TABLE`
and `stages(D)`: a round's own). A stage names what it claims to meet. Its ball is not at
remembered places: `D.aim` looks, in a fixed order, for the first place and speed by a
target from which the event wanted is the first thing that happens, and `D.need` for one
that gives an answer of a condition. A wall that moves moves them.

After every step every word of the model but `hitdrop` is compared (66 values and 84),
clocks that are owed taken as what they stand for, and the step's events in order. Rows
`flipper-staged-*`, `flipper-k640-staged-*`: 304 to 306 states and 31,200 to 52,300 steps, 298
and 15,200 to 17,600. **All the same, on every card and both tables: no fault was found
in either table's rules or physics.**

`ffstage.py --breaks` takes a rule of each stage in the running guest, changes one
instruction of it - a constant by one, a jump the other way - and plays the stage: 27
rules of Event Horizon's and 22 of 640K's, every one seen, and the stages pass again when
it is put back.

`ffe2.py`'s trace compares each step's events too, as 640K's always has.

### 97.4 The refusal

`ffe7.py --only refuse` counted disk reads for six seconds after Enter, and since section
93.5 the window reads its own part back after a refusal. It counts to the answer now, and
says how many reads the window made after it (4). Row `flipper-refuse-cga`.

### 97.5 A whole game

`ffe18.py`, nothing written into the guest: Enter in attract, three balls by keys to the
game's own end, attract by itself, Esc, the score in the window, the best in
`FLIPPER.CFG`, the window opened again. Rows `flipper-whole-game-*` and
`flipper-k640-whole-game-*`. **640K's found a fault**: its attract resets the model, the
score with it, and the spine takes the last game's score from the model when the table is
left; so once attract had begun after a game the window said LAST 0. The row is red where
`ffka_begin` does not keep the two words.

### 97.6 An EGA

The CGA's module had never been run on one. On 86Box's the game played and **the screen
was black from the first frame to Esc**: the module wrote the CRTC's R5, R6 and R7 as a
6845 has them (the vertical adjust, the rows shown, the sync's row), and on an EGA those
are the end of the horizontal retrace, the vertical total and the overflow bits. A
monitor was being given a frame of 964 lines.

The spine tells the module (`FFL_EGA`, by the display's kind: `ff_pick`), and there:

| | a CGA | an EGA |
|---|---|---|
| 96 rows shown, centred | R6 = 96, R7 = 110 | 12h = 191 (the display's end), 10h = 220 and 11h = 2Fh (the sync, five lines sooner: 42 lines before the view, as `FV_B0` has it) |
| the scroll | R12, R13 | the same: with mode 4's mode control the counter's bit 12 is not an address line, so the ring wraps at 4,096 words as a 6845's does |
| the fine scroll | R5 | none: `FFS_FINE` is cleared at a launch, S does nothing, the options grey the box. `[ffv_r5now]` begins at the value asked for, so R5 is never written and an image has no test for it |
| the four colours | 3D8h, 3D9h | the palette's registers 0 to 3, worked out of the same pair (`ffv_cregs`; 1 to 3 alone, always cyan, red and white, before 124.1) |
| Lights Out | 3D9h's bright bit | the same three without theirs (03h, 04h, 07h) |
| on leaving | R5 to R7 put back | nothing: the next mode's set writes every register |

One word at the link block's end; the CGA's module 96 bytes, the spine 38, the engine 16
(S), and nothing in an image: 341 clusters of the 360KB disk as before.
640K's looks by VIDEO card and ESCAPEMENT's moods were 3D8h and 3D9h alone and did not show on an EGA, which kept
cyan, red and white; they do since 124.1.

86Box, an XT with an EGA: 59 finished frames of the scripted path, the view over the
whole table, against the picture for the guest's state: none wrong, every pixel. Attract,
a game, help, the desktop after it.

### 97.7 86Box: machines never run on before (2026-12-23)

Driven through `tests/flipper`'s own classes with `OS88_EMU=86box` (docs/86BOX.md). On
each: the window, the launch, attract, a game by keys (Enter, Space, both Shifts, S, H,
O, Esc), Lights Out, help, the desktop after it, and 59 finished frames of the scripted
path against the picture for the guest's state. **No timing is claimed: 86Box is not
cycle exact.**

| machine | the picture | the sound engine |
|---|---|---|
| IBM XT, CGA | right by eye | not read |
| IBM XT, EGA | black before 97.6; then 59 of 59 | not read |
| IBM XT, Hercules | right by eye | not read |
| IBM 5150 (1982 BIOS, 256KB and a SixPak), CGA, Sound Blaster 2.0 | 59 of 59 | AdLib open, a song running |
| the same 5150, Hercules | 59 of 59 | AdLib open, a song running |
| AT 286, 16 MHz, OTI-067 VGA, 1.44MB disk | 59 of 59 | not read |
| 386SX, OTI-067 VGA, 1.44MB disk | 59 of 59 | PC speaker, its tone changing |

"The sound engine" is what the guest's own words say it does; nobody listened.

**The Fine scroll cannot be judged there.** 86Box shows a CGA's and a Hercules's frame
from its first displayed line, so what R5 moves is cut off: the glass shows the right rows
with the scroll on, and not whether R5 and the start address land in one frame. That
still rests on MartyPC and wants a real 6845. A Hercules frame of 86Box's has each dot
drawn one wider, dimmed: a comparison has to take that out first.

ESCAPEMENT has been on the XT with the OTI-067 (113.1, 114.7, 115.5) and in the launches of
117.5. **kern_mega** is section 9's.

## 98. Any key, a look a page, and Turbo that pays (2026-12-23)

(94 to 97 are the speed round's.) `FF_IFACE` is as it was; one more name on the export
list, `ffa_down`.

### 98.1 PRESS ANY KEY

The page said so and three keys did it. `ffe_keys` has the keys that went down in a frame
where the map is not the last frame's (92.4): those that have no work of their own
(`ffa_any`: all but Esc, 1, 2, U, P, S, F, H, L, N and Alt) are any key.

- **In attract** one asks for a game.
- **On GAME OVER** one begins a game when the game has been over for a second and a half,
  if it goes down after that: a player still working the flippers as the last ball drains
  sees the score. Enter and R do not wait, as before, not even for the clip.
- **640K's ball at the keyboard** goes for one too (`[ffa_down]`), as on the owner's page;
  its model knows only the flippers' keys and Space.
- Not with Alt held, nor in a pause.
- What is held as the game begins is nobody's until it has come up (64.4), or a Shift
  would have thrown 640K's waiting ball at once. `ffe_newgame` has the map looked at
  anew: attract works out no input, and the one kept for a map that does not change
  was an old one.
- **A tap shorter than a frame** counts at all three places: a typed key's is in the map
  for a frame (22), a Shift's is seen in the waits (27).

`ffe10.py` and `ffe17.py` hold both tables to it (`anykey`): each tap goes down after a
frame has read the keys and up before the next does. With the mask left out both are red.

**The first key pressed after a launch was lost** for a while (92.4's compare; mended there
by `[ffe_kold]` all down at `FFE_INIT`). `ffa_keys`' own last keys are gone: what went down
is worked out of `[ffe_kold]` as the new map replaces it, so there is one memory of the keys.
`ffe10.py --first` and `ffe17.py --first` (`flipper-first-key-*`,
`flipper-k640-first-key-*`): a launch, nothing touched, one press; and the first after
GAME OVER, a pause and help. On the tree before, the launch's is lost on both tables.

### 98.2 The help pages' looks

A chunk with byte 3 = 2 has, at the word at 4, five bytes a page (`FFHL_*`): a look
(`FFPL_LOOK`'s number) and the page's four colours as entries of the VGA's palette, for the
dim shade of a display is black in some looks. On the CGA the look is its two registers
and the words' accent is the look's colour 1, or white in 640 dots of one ink; its Turbo
is its VGA set. A Hercules has no colours and does nothing.

**No picture is seen in another's colours.** A page's screen goes to ground (entry 0,
black in every look but MONO's 000400h) first, then the look goes in whole - some seven
refreshes on the VGA, one write in the retrace on the CGA - and then the page is drawn. As
help shuts, the page goes to ground, the game's look comes back, and only then its view.
The VGA's first page is drawn on the glass now, not before it shows.

The module keeps what the engine last asked of the palette, whole, and asks for it again
with the look changed and the runs held; so each run stands where it was, and the colours
owed as help opened are paid as it shuts, with all the others. The engine is not asked and
is not told. It is the module's own work: a table brings five bytes a page.

`fhp_tick` gave the palette's window a stale DX for how late the blank was, and a group of
sixteen never fitted; it is 0 now.

### 98.3 Turbo

`MODEL.md` "Turbo" has the rule: 12, 16 or 20 seconds of it by the card; full, every shot
pays a quarter until the bar is empty, 30, 38 or 46 seconds of that (`HOT_DN`); switched
off in time it empties in 12. The page `hot` takes turns with the objective until then, and
`turbo` stays up from three quarters of the bar. The trace's scripts are seeds 24 and 43.

### 98.4 Measured, and what is red

On the merged tree (with 89 to 93), MartyPC, one run each:

| late frames | VGA | CGA | Hercules |
|---|---|---|---|
| 640K played by `kchecks.py`'s hand, of 1,200 (0 wrong images on each) | 11 | 6 | 4 |
| 640K, the replayed game at half refresh, of 768 | 7 | 1 | 2 |
| 640K's attract | 2 of 1,308 | 0 of 1,314 | 0 of 1,014 |

| bytes | |
|---|---|
| the engine | 21,152 and a table's room |
| the video modules: VGA, CGA, Hercules | 43,136, 44,080, 53,856 |
| 640K's code | 15,476; of the table's room some 1,040 are left on the VGA, 1,380 on the others |
| `FLIPPER.O88`, `EVENTHZN.FFT`, `640K.FFT` | 73,849, 272,384, 279,552 |
| clusters of a 360KB disk's 354 | Event Horizon's 342, 640K's 349 |

**The last game's score stands through 640K's attract** (`ffka_begin` resets the model and keeps
it): the window says it, LAST, when the table is left from there; it said 0. `ffe17.py` plays it.

**The names a person sees begin with the digits**: `640K.FFT`, `640k-360.img` (they were
`K640.FFT`, `k640-360.img`). Labels, sources and rows keep `k640`. The window lists tables in the
directory's order, so Event Horizon is still first on the disks that have both. The settings go by
the file's name: a best score kept under `K640` is not 640K's any more.

Red then, and not this section's: `flipper-displays-herc` (mended: 105.5).

## 99. A flip with the ball on it (2026-12-23)

*(118.10: `fffeel.py` then put the ball 8 units over the flipper's face - the radius was added twice - so
every figure here is of a flipper meeting a ball in the air. With the ball on it: 118.10.)*

The owner, on 86Box's 4.77 MHz 5150 with a VGA: 640K's flippers feel delayed and weak beside the
browser's, mostly with the ball on the flipper; Event Horizon does too with the ball at every
refresh, not without. The speed round had judged by late frames in a replay of 768: few, and it
did not see that they all fall on the flip.

### 99.1 Measured there

`tests/flipper/fffeel.py`: the shipped engine, the ball put on each flipper - lying, rolling,
near the tip, arriving - the key pressed, held or tapped, and nine frames read. On 86Box, 640K
before this section: 12 flips of 16 had a frame of three refreshes, always the SECOND from the
key's (14 of 144). That frame has four steps with the ball struck in each: 48k to 64k clocks of
steps and 12k round them, 25k to 35k before them (the last image's writes and the sound), 40k to
55k after them. It wants 140k to 150k of the VGA's 136k. **And a late frame had the same four
steps**, so the game ran at two thirds of its speed just there: 0.90 to 0.95 over the nine.

### 99.2 The steps are time's

`ffe_play`. The model takes the steps it always took, `FFQ_STEPS` a frame; how many of them an
IMAGE has may now differ by a few.

- **From the third step on, a step of an image with a flipper struck has to fit** (from the fourth
  in the image a flipper's key goes down in: 118.10): now, plus what
  the last step took, plus what an image needs after its steps, against its present. One that does
  not waits for the next image (`[ffe_owe]`), whose steps are the cheap ones: the ball has left. It is
  seen a quarter of a frame behind for one image.
- **What an image needs after its steps** is measured (`[ffe_need]`): the dearest of late, going an
  eighth of the way to this one's each image; images with a strike keep one of their own. A
  figure over a refresh and a half is not taken. With the ball at every refresh what the image's display
  took, from its look at the clock on, is not in it: the display takes the time there is (118.12).
- **An image that was late is made up for**: half a frame's steps for each refresh over two.
- An image pays three owed steps at most, when they fit, and eight are the most that are owed; the
  rest is lost, as all of it was. A pause owes nothing. An owed step has the flippers' keys of the image
  that owed it, and those of the image that takes it (118.10).
- An image without a strike never puts off its own steps: on the ring cards those images are late
  by their rows, and late and made up for is better than slow.

The scripts of the test engine (`[ffe_tgo]` 3) have the steps they had.

**What waits while a flipper is at work** (`[ffe_hot]`, eight images from a strike; it is counted
down by an image's steps, so it stands while none is taken: a pause, 118.15): the displays'
turn that was taken "time or not" (`FFE_OWNWAIT`: up to 33k clocks, on 640K's pages); and an image
is long, so props and words wait (24), from three quarters of a refresh. 640K's colour runs, 16k clocks
a step with all of them awake, wait six busy images where they waited three. A strike's event goes to the
table's own hook alone (it is silent and says nothing on either table).

**The key's way** needed nothing: the map is read at the frame's top and the steps are next, so a
key down by then moves the flipper in that frame's image, two refreshes on. (With the ball lying on the
flipper that image showed nothing: 118.10.)

### 99.3 Now

Before is the same tree without this section's change; late frames, and the game's clock against
time over a flip (mean, worst). The ranges are two runs or three:

| | late, before / now | clock, before / now |
|---|---|---|
| 640K, VGA on 86Box | 14-16 / 0-3 of 144 | 0.95, 0.90 / 1.00, 1.00 |
| 640K, VGA on MartyPC | 15-16 / 1 | 0.95, 0.90 / 1.00, 1.00 |
| ...every card fitted (86Box now: 2) | 19 / 0-3 | 0.94, 0.90 / 1.00, 0.95 |
| ...Turbo (86Box now: 7-15) | 27-29 / 7-10 | 0.91, 0.82 / 0.97, 0.76 |
| 640K, CGA | 15-16 / 13 | 0.95, 0.81 / 0.99, 0.93 |
| 640K, Hercules | 15 / **21** | 0.95, 0.81 / 0.97, **0.78** |
| Event Horizon, VGA on 86Box | 2-3 / 0 of 108 | 0.99, 0.95 / 1.00, 1.00 |
| ...VGA on MartyPC | 1 / 0 | 1.00, 0.95 / 1.00, 1.00 |
| ...CGA | 1 / 1-4 | 0.99, 0.94 / 1.00, 1.00 |
| ...Hercules | 1-2 / 2-4 | 0.99, 0.90 / 0.98, 0.92 |

**What is not better.** 640K on the Hercules has more late frames than it had, and Turbo's worst flip
is slower: a ball lying on the middle flipper is struck for so long that eight steps are still
owed when the nine frames are over. Turbo does not go out there.

1,200 images of 640K played by `kchecks.py`'s hand: 4 late on the VGA, 2 on the CGA, 5 on the
Hercules, no wrong pixel. In one other run on the Hercules ONE pixel of one image was wrong, (240, 125) in
image 1002, and it has not come back; its cause is not known.

**Left: the ring cards.** What is dear there is not the strike but the rows as the view goes after the
ball: 8k to 44k clocks of a late image on the CGA, 39k to 85k on the Hercules, and the sprites' spans,
15k to 31k and 14k to 49k. At every refresh the VGA's 144 images had 100 late and have 95, the clock 0.66
and 0.68: an image still has its two steps, and there is no time to pay a debt in.

**`fffeel.py`'s limits** are between the two columns, so what was there before fails every row but Event
Horizon's on the Hercules, which was as good. With `FFE_OWMAX` 0 (no step waits, none is made up
for) both tables' VGA rows fail, on MartyPC and on 86Box.

A Shift tapped for less than a frame could be lost: section 100.

The engine is 320 bytes bigger. The test engine's batch is 48 steps for 64: with its log it is
near a part's 65,024 bytes.

## 100. A Shift tapped is a flip, however short (2026-12-24)

A typed key's press is in the BIOS's buffer whenever it came (22); a Shift types nothing, and the
sampler (27) was blind while an image worked - all of a strike's image. Measured with the ball on the
flipper, 640K on the VGA: 39 of 160 taps of 5 to 25 ms lost, of up to 17 ms. The owner flips with Shift.

**The game has int 09h while it runs** (SPEC.md 53.1.1 lets a bracket). `ff_key9`: the kernel's and the BIOS's
handlers first, then the BIOS's two Shift bits at 40:17; one that has just gone down is a press in `[ff_klat]`,
which the next frame's map gets as it got the sampler's. No port is read, so nothing is taken from the
8042, and a kernel that is told of keys by int 15h (SPEC.md 9.7.2) is as it was. `ff_hook9` takes the vector
behind the load, `ff_unhook9` gives it back on every way out behind it.

**Protected mode keeps the sampler**: the processor does not look at the vectors there. Its code and
its data being two selectors is how the game knows (`CS` is not `DS`). In real mode `[FFL_KCB]` is 0 and the
engine's looks cost nothing.

`tests/flipper/fftap.py`: 40 taps of each Shift, going down at 40 places spread over a frame, then the same with "The
arrows flip": 0 of 160 lost on either table on the VGA, the CGA and the Hercules, and on 86Box's VGA
(640K); 10 holds of each are let go in the first frame that begins after the key came up, as before; the
vector is what it was after leaving.

## 101. The ball at every refresh by itself, and the view by lines there (2026-12-23)

The owner: "On 286+, or when the speed test shows us we could afford it on an 8088/8086, turn on
'ball every refresh' - so the default setting for that should be auto", and "if the machine can
afford it ... can we do cga/herc smooth scrolling on fast frames as well as slow moving ones?"

### 101.1 The machines, measured

`tests/flipper/ffrate.py`, a bench and no row: MartyPC, and 86Box machines it makes in a
directory of its own (any CPU, clock and card). The bar is the flip's (99): the ball laid on a
flipper, its key put down, six frames of two refreshes each, a frame late when it is over by half
a refresh; eight places along each flipper. **640K in its dearest dress**: every card fitted, Turbo
on. Then the replayed games (50), 756 frames. The fine scroll on; the sound as a machine
with no card has it.

**86Box against MartyPC** at 4.77 MHz, before the merge with 99: at every refresh 68 of 144 late in Event
Horizon's flips on the CGA against 73, and on the OTI-037C 75 against 75 and 186 of 192 against 189. The
window's test runs 7% quicker there (4,468 counts, 4,814): 86Box charges less for code full of
memory, and the frame's own code a tenth less (118.1). What is near a line is told with that in mind.

Frames late at every refresh in the flips, Event Horizon (of 144; 102 on the Hercules) / 640K in its dearest
dress (of 192; 156 on the Hercules), **on the engine as it is since a frame that cannot hold two images shows
one (118.12): measured on 86Box, 2026-12-25**, three runs of the V20 at 4.77 MHz and of the 8088 at 7.16, two
of the 8088 at 4.77, one of each other. The VGA is an OTI-037C, the owner's. The count is the window's test's
on that machine (101.2):

| | CGA | Hercules | VGA | the count | what it does by itself, on any card |
|---|---|---|---|---|---|
| 8088, 4.77 MHz | 5-9 / 22 | 4-7 / 7-15 | 8 / 58-60 | 4,468 | half |
| V20, 4.77 | 4-7 / 23-26 | 8-10 / 20-22 | 5-9 / 15-20 | 3,808 | half |
| *the line (101.2)* | | | | *3,300* | |
| 8088, 7.16 | 0 / 0 | 0 / 0 | 0 / 0-1 | 2,940 | **every** (it was half on all three) |
| ...an IBM VGA's timing; an ET4000AX | | | 0 / 0; 0 / 0 | | **every** |
| V20, 7.16 | 0 / 0 | 0 / 0 | 0 / 0 | 2,473 | **every** (the VGA was half) |
| 8088, 8 | 0 / 0 | 0 / 0 | 0 / 0 | 2,594 | **every** (the VGA was half) |
| 8086, 8 | 0 / 0 | 0 / 0 | 0 / 0 | 2,448 | **every** (the VGA was half) |
| V20, 8 | | | 0 / 0 | 2,204 | **every** (the VGA was half) |
| 8088, 10 | | | 0 / 1 | 2,062 | **every** |
| V20, 10; V30, 8 | | | 0 / 0; 0 / 0 | 1,747; 1,593 | **every** |
| 286, 6 | 0 / 0 | 0 / 0 | 0 / 0 | not timed | **every** |
| 286, 12.5 (ET4000) | | | 0 / 0 | not timed | **every** |

The last row is from before 118. An empty place is a machine faster than one that holds. The replays, of 744:
0 on every machine from the 7.16 MHz 8088 down the table, but for 1 in one run of three with the CGA and 1 with
the IBM VGA's timing; a V20 at 4.77 MHz 1 to 2 and 5 to 8 with the VGA, 2 and 3 to 5 with the CGA, 4 to 5 and
11 to 14 with the Hercules; an 8088 at 4.77 MHz 4 to 8 and 4 to 21. ESCAPEMENT's replay at 10 MHz with the VGA
and 8 MHz with the other two, before 118: 0 of 756. A Sound Blaster 2.0 cost a frame or two before 118 (an
8 MHz 8088 with a CGA 1 of 144 and 3 of 150 with it); not run again.

**A real 8088 at 7.16 MHz is a tenth slower than 86Box's, and is RECKONED, not run**: of MartyPC's clocks at
14.3 MHz with the frame deciding as that machine would (118.12), the VGA: Event Horizon 0 of 144, 640K in
its dearest dress 1 of 192 on a card with no waits, on the OTI's timing and on an IBM VGA's alike, the
replays 0 of 744. No such figure is had for the CGA and the Hercules: MartyPC's CGA stops at 14.3 MHz (its
own fault, `cga/videocard.rs`), and the reckoning's parts and tax are the VGA's. 86Box's figures stand for
them, a tenth quick: none late, with fewer frames of one image than the VGA has (16 to 39 of the flips'
frames for 44 to 73), a refresh there being a sixth and two fifths longer.

**So "basically anything faster can" is right of every machine from an 8088 at 7.16 MHz up, on every card**
(before 118 it was not right of a 7.16 MHz 8088, nor of an 8088, 8086 or V20 under about 10 MHz with a VGA:
10 of 144 and 68 of 192 at 7.16 MHz there). **It is not right of a V20 at 4.77 MHz**, which has 3% to 10% of
a flip's frames late on Event Horizon and 8% to 14% on 640K, whatever the card, nor of an 8088 at 4.77 MHz.
A V20 is worth an eighth, not the third its multiplies promise. What a machine pays for holding it is frames
of one image (118.12): 44 of a flip's 144 frames and 1 in 100 of a game's at 7.16 MHz with the VGA, 4 of 144
and none on a 286.

**The bar taken**: at most one frame in fifty of a flip, on either table. Every machine under the line has
0 or 1 of 192. The next machines up have 3% to 14%, and are left at half. At half refresh every machine
faster than 4.77 MHz has none.

### 101.2 The test

`ffw_speed`, in the window's part (`ffshell.asm`), so that nothing of it is in memory in a game: sixteen
rounds of a signed multiply, bytes put together, a jump and a call, timed on the PIT (`os88pit.inc`), the
least of eight runs. A run is 4 ms on a 4.77 MHz 8088, all of it 35. It is run once a loading of that part,
when the options are opened or Play is pressed. ONE multiply a round: the old test was mostly
multiplies, and called a V20 at 8 MHz as quick as an 8088 at 10, which the game does not find.

| counts, on 86Box, as built on 2026-12-25 | 4.77 MHz | 7.16 | 8 | 10 |
|---|---|---|---|---|
| 8088 | 4,463 to 4,472 (MartyPC: 4,814 to 4,817) | 2,933 to 2,946 | 2,592 to 2,594 | 2,061, 2,062 |
| V20 | 3,808 to 3,810 | 2,473 | 2,204, 2,205 | 1,746, 1,747 |
| 8086; V30 | | 2,750 | 2,448, 2,449; 1,591 to 1,593 | |

Each is five runs of the test on one boot, and three cards alike: the card is not in it. 86Box's runs differ
by 13 counts in 2,940, MartyPC's by 3 in 4,814. (On 2026-12-23 the 8088's figures were these and MartyPC's
4,866; the V20's were 3,941, 2,557, 2,278 and 1,806: the test's code has not moved, 86Box's V20 has.)
`ffauto.py --machine NAME` reads a machine's count, its box and its game from the disk that ships.

**A real machine is not run; it is reckoned.** MartyPC's 8088 is the real one's to the clock, and reads
4,814 at 4.77 MHz and 1,605 at 14.3 MHz: a third, so its count goes as the clock. An 8088 at 7.16 MHz then
reads **3,209**; one whose memory's refresh is paid at the turbo clock, 4 clocks of 108 for 4 of 72,
**3,147**; and 86Box's 2,940 by MartyPC's 4,814 over 86Box's 4,468 is **3,168**. So 3,150 to 3,210. A V20 at
4.77 MHz reads 3,808 on 86Box, and a real one is taken to read no less: 86Box's 8088 reads 7% low.

**The line** (`ffw_fastn`, one a card and the same on each): **3,300 counts**. Before 118.14 it was 2,900
on the CGA and the Hercules and 2,260 on the VGA. What it is held to:

- **An 8088 at 7.16 MHz is in**, on every card: the line is 2.8% over the most a real one is reckoned to
  read and 4.9% over the least: six to eleven times the test's own spread on 86Box (13 counts in 2,940).
- **A V20 at 4.77 MHz is out**: 86Box's reads 15% over the line. It is over the bar on every card (101.1).
- **A machine AT the line holds the bar on the VGA**: an 8088 reading 3,300 (as one at 6.96 MHz), reckoned
  of MartyPC's clocks with the frame deciding as it would: Event Horizon 0 of 144; 640K in its dearest
  dress 0, 1 and 2 of 192 on a card with no waits, the OTI's timing and an IBM VGA's; the replays 0 and 1
  of 744. At 3,400: 0, 0 and 1. **At 3,500 it does not**: 1, 5 and 9 of 192.
- No machine is known between: 3,210 to 3,808 is empty of every CPU and clock 86Box has.
- **One line for three cards**: the VGA's was the lower because its refresh is the shortest, and it is the
  VGA the figures above are of. The CGA's and the Hercules's refreshes are longer and their machines at
  7.16 MHz have fewer frames of one image; nothing says their line could not be higher, and nothing was
  measured that says it can: the next machine up, the V20 at 4.77 MHz, is over on them too.

**A 286 and up is not timed**: yes. The card itself is not timed. The slowest looked at, an IBM VGA's
eight-bit timing, on a 6 MHz 286: none late, in either table; on the 7.16 MHz 8088, 0 of 144 and 0 of 192.

### 101.3 The setting

`FFY_SET` keeps the player's word: `FFS_RATE2` yes, `FFYO_HALF` no, neither: the machine's. An older
file reads as it did: the tick was a yes, and no tick was "by the speed test".

- **The box shows what will happen on this machine**, whoever chose it (`ffw_ball`).
- A click is the player's yes or no; **a click back to what the machine would choose is the machine's
  again**, and nothing is kept. So a disk carried to another machine keeps a choice that
  meant something, and no other.
- Another control's click leaves the kept word as it is, a yes on a machine that would say yes too.
- Play: the window answers with the rate (`FFSB_RATE`), and the engine is told it in `FFL_SET` as ever.
- Keys 1 and 2 in a game are as they were, and are not kept.

A greyed Fine scroll box (a VGA) no longer takes the setting off the record.

### 101.4 The view by lines

At every refresh the view moved every refresh already, but in whole rows: its slowest speeds were
2 lines a refresh on the CGA and 4 on the Hercules, twice what they are at half refresh, and attract's
pan moved a row in one refresh and stood in the next. With the fine scroll on, `FFP_CAM3`:

| lines a refresh | the four speeds | top, up and down | a place is brought to |
|---|---|---|---|
| CGA, fine off / on | 2, 2, 4, 8 / **1, 2, 4, 8** | 8, 12 / the same | 2 / **1** |
| Hercules | 4, 4, 8, 16 / **2, 4, 8, 14** | 16 / **14** | 4 / **2** |

The rule (49, `sim/CAMERA.md`) is as it was; `FFPC_ROW` is what its steps 3 and 9 round to. The start address
and R5 land together in `FFV_FLIP`, as ever, and the modules take any line (65). The ball in view:
120,000 images of the model's autoplay, never out of it on the CGA; on the Hercules 21 images, one ball let go by
the finale (94), where the rows' speeds have 18.

- A view between two rows is this setting's alone: a key that ends it (1, S) puts the view on its row.
- Attract's pan is half a row in each of a frame's two images, the same speed.
- With the fine scroll off, and on the VGA in play, nothing is other than it was.

### 101.5 Half refresh with time to spare

The Hercules's chase, 28 lines, was not halved (67.2): a 4.77 MHz machine has not the time. A machine whose
test is 3,500 counts or fewer and which plays at half refresh all the same is told (`FFYO_QUICK`), and there every
step may be halved; the clock still says when (`ffe_half`). A 7.16 MHz 8088 with a Hercules: 0 of 156 and 0 of
756 late with it. **Since the line is 3,300 (101.2) that machine plays at every refresh by itself**, and the rule
is for a machine the line lets in whose player has said no, a 286 among them; of the machines that read 3,301
to 3,500 and are at half by themselves, none is known. It is as it was.
**Since the ring's rows are written ahead (90) even 4.77 MHz halves 100 of 120 steps
with it, for 53 without**, and no frame of Event Horizon late for it; 640K's flips have 20 of 156 late for 15,
so its play is left as it was. For the owner, if the look is wanted there.

### 101.6 The normals at every refresh

The faces' normals (37) are made in the wait that samples the Shifts (92.3), which is half refresh's alone.
**At every refresh on a VGA they were never made**, and every strike of the game paid the long way. `ffe_nwait` makes
them now in what an image has left before its present, at every refresh, on any card.

### 101.7 The checks, and what it takes

- `ffauto.py` (`flipper-auto-rate-*`): the window's test, the box for a count at the line and one past it, for
  the counts of the two machines the line is drawn between (3,210, an 8088 at 7.16 MHz: ticked; 3,808, a V20
  at 4.77 MHz: not), a 286, the record's three words with the machine's two and what a click and a click back
  make of each, the file, and the rate and half-steps of the game that begins. Broken on purpose: the lines
  of before 118.14 back, and the VGA's row is red at 3,210 counts. (It read the line out of the guest, and
  was green with any line, until it was given those two counts.)
- `ffe12.py --every` (`flipper-every-refresh-*`; 640K: `ffk2.py --halves-every`): every finished frame at
  every refresh against the table, and every image's line against `ffcam.py`. Broken on purpose: R5 left
  alone, 485 of 496 images wrong on the CGA and 379 on the Hercules; the slowest speed a row again, seen by the steps.
- `ffe12.py --quick` (`flipper-chase-halved-herc`).

| bytes | the tip | with this |
|---|---|---|
| the engine | 58,272 | 58,256 |
| the window's part (not here in a Hercules game) | 29,242 | 29,568 |
| the spine, held in play | 16,722 | 16,726, and 2 of its settings |
| `FLIPPER.O88` on the disk | 78,010 | 78,314 |
| the 360KB disks, clusters of 354 | 319, 317 | the same |

An image at half refresh pays nothing for any of it; at every refresh two compares, a third where a view moves.

**The test engine reads its host's word once a frame.** `[ffe_tgo]` was compared three times, and a 3 a check
wrote between the second and the third was taken for a batch: 64 steps logged over the end of the log and what lies
behind it, a CPU in the vectors. The bench met it twice in some 110 runs; every check that replays a script could. The
shipped engine has none of that code.

**Not run**: any real machine; an EGA (it has no fine scroll and the CGA's line); kern_mega, where a 286 is not
timed and the rest is data.

## 102. The disk: a table's file made smaller (2026-12-23)

The 360KB floppies stood at 350 and 351 clusters of 354 (102.5 has them now). The bytes in memory at the first frame
are what they were on every card; only how the file holds them has changed. `FF_ABI` is 16: a
package from before does not list a file of this shape, nor this one a file from before.

### 102.1 The head is packed with the code

The header and the directory alone stand as they are. **The head's small chunks and the table's
code are one LZ4 stream**, `FFC_CODE`, straight behind the directory: unpacked it is the code
(`FFD_A` bytes, even), then every inline chunk as the head has it. An inline entry's offset and
`FFT_HEADLEN` still speak of the head as it is IN MEMORY - header, directory, chunks - so nothing
that reads a head there has changed: `ff_table` puts the chunks behind the directory and
`ffl_v_head` packs what this card reads as before. `FFT_SUM` covers the header and the directory;
the chunks are covered by the stream's own sum.

### 102.2 Groups touch

A group (93.2) was known by the gap before it: a kilobyte or so each, and up to six clusters more to
begin some on a cylinder. **`FFDF_GROUP` in a directory entry says a group begins there**, and nothing
lies between two groups. A group begins inside a cluster, so that cluster is read twice when one card
reads both. The help pages and the window's pictures lie between the cards' runs, where they put the
most groups on a cylinder's beginning (`tools/fftable.py laid` tries every order); each may begin
inside a cluster too, and `ff_rdchunk` and `ff_shpic` step over what lies before it.

### 102.3 Turned chunks

A picture, a pose or a ball's frames pack an eighth to a third smaller by COLUMNS than by rows. A chunk
whose `FFD_FLAGS` has bits 3 to 7 begins with a LIST, of as many bytes as those bits are worth
(`flags & 0F8h`; `FFD_ULEN` is without it), four bytes a record: byte W, byte N, word H. N boxes, each W
bytes by H rows, stand there a column after a column; W = 0 is H bytes as they are, and a record of
zeros is nothing. `ffl_turn` puts them back: the chunk is unpacked at the staging buffer's front and
written from there to where it lives, 21 clocks a byte, 12 for what is not turned. It writes no byte
past `FFD_ULEN`.

The ring cards' pictures are always turned (80 bytes by a band's lines, the cover behind them as it
is). **The rest only where it is worth its time**: `tools/fftable.py grouped` weighs what a turned
chunk costs a launch (`turn_secs`) against the bytes and the reading it saves, at 20KB for a second
(the owner, 2026-12-23), with every order of the file. As it falls now:

| | turned | not worth it |
|---|---|---|
| every table | the ring cards' pictures; the VGA's roll frames, ONE box of 168 x 128: a pixel's place after another and not a frame after another | the CGA's raw ball frames |
| Event Horizon | the CGA's poses | the Hercules's ball and poses: with them its own chunks are one read more |
| 640K | the Hercules's ball and its flippers (behind the regions grid) | both cards' poses |
| ESCAPEMENT | the Hercules's ball and poses | the CGA's poses |

What packs worse by columns, and is not offered: the VGA's bands and poses, the collision maps, the
ball's shapes and the flippers' lists.

### 102.4 Where a group is read

**On a CGA and a Hercules the staging buffer is the FIRST MAP'S claim**, not the picture's: the map
is the last chunk read and is unpacked in its place, and what is turned needs a place it does not live
in. So each of the two reads its own chunks first, and then what every card reads, which ends in the
map. The raw ball frames wait where the picture will be, the Hercules's where its second band will. No claim more, and none bigger but the first map's by a kilobyte. The VGA has its own buffer still, and reads its balls after what every card reads.

**A launch that finds its memory in pieces begins again, once** (`ff_launch`). `ff_memory` counts what
is free, not how it lies: on a 640KB Hercules machine with both tables on a disk, Event Horizon after
640K was refused with "Needs 358K of free memory: has 403K", its last claim of 62.5KB having no hole over
54. Everything is given back, the window's part and the video module with it, and the load runs once
more, 9 s longer. That launch does not come to it: the picture's claim keeps the kilobyte of slack it had, which
keeps it out of the hole the last claim wants. `flipper-turns-herc` is the row; with the slack
taken out it takes 22.9 s for 13.1.

### 102.5 Measured

Guest seconds, MartyPC, a 360KB floppy, Enter to the first frame, by `tests/flipper/ffload.py`; one run
each (two of one build differ by up to 0.2, and by the place of the file's runs on the disk's cylinders, which moves
with every byte of its code, up to 0.5), the VGA's unpacking and turning floors. "Ready" is 24 s after the window came up.

| before (842937af5) / now | at once | ready | int 13h calls, ready |
|---|---|---|---|
| Event Horizon, VGA | 21.8 / 20.9 | 16.0 / 15.9 | 21 / 21 |
| CGA | 14.7 / 14.3 | 9.2 / 9.1 | 13 / 13 |
| Hercules | 17.4 / 16.8 | 11.6 / 11.3 | 16 / 15 |
| 640K, VGA | 22.9 / 22.9 | 16.9 / 17.3 | 22 / 23 |
| CGA | 13.6 / 12.7 | 7.7 / 7.7 | 11 / 11 |
| Hercules | 15.9 / 15.5 | 9.5 / 9.5 | 13 / 11 |
| ESCAPEMENT, VGA | 20.4 / 20.4 | 15.7 / 16.1 | 20 / 22 |
| CGA | 11.7 / 9.4 | 6.7 / 5.7 | 10 / 8 |
| Hercules | 13.9 / 12.3 | 8.8 / 7.8 | 14 / 9 |

| clusters of 354 on the 360KB disk | Event Horizon | 640K | ESCAPEMENT |
|---|---|---|---|
| before this section | 350 | 351 | |
| the head packed with the code (102.1) | 341 | 343 | |
| groups touch (102.2) | 332 | 332 | |
| turned chunks (102.3) | 317 | 315 | |
| 842937af5 without this section / with it | 351 / **319** | 352 / **317** | 346 / **309** |

ESCAPEMENT's file goes through all of it with nothing said in `tools/ffesc.py`. A table whose `flip_store` has more in it than
its sprites' boxes says which boxes they are (`pose_boxes`, as 640K does); wrong ones only pack worse. The
game wants one cluster free, for `FLIPPER.CFG`.

`ffl_turn` alone: a CGA's picture 0.27 s, a Hercules's 0.44, 640K's two VGA balls 0.41.

**Every byte a launch loads is what it was**: `ffload.py --save` on the build before and `--against` on this
one, three tables on three cards, 206,626 to 487,358 bytes each - the head's chunks, the code as linked, the maps, the sound,
the clips, the balls as shifted, the poses, the picture, the VGA's four planes. They are compared at
`ff_main.start`: from `FFE_INIT` on attract runs by the clock, and one build differs from itself.

**A read that does not follow the last MOVES the cursor** (SPEC.md 18.4.8.2) where it was zeroed: the
kernel then looked the file up by its name again, the root directory's first sector, 0.3 s a time.

*(Since section 117 the chunks are not LZ4: the disks stand at 252, 250 and 317, and the seconds are 117.5's.)*

### 102.6 Offered, and not built

| | off each file | costs |
|---|---|---|
| `FFC_TRIG`'s sines are one quarter's mirrored: 257 of the 1,024 stored (built: 126.17) | 1.5KB | 45 bytes of the spine, some 10 ms |
| the window's VGA picture by columns | 1.1KB | the shell's buffer has no room to turn it in |
| `FFC_PATH`, the scripted path | 0.3KB | `ffe1.py` uses it, and no key of the game's |
| 640K's 12,000 bytes of regions are there twice (the VGA's, the CGA's) | 0.7KB | one copy for all is unpacked by the Hercules for nothing, 0.13 s (once since 126.17) |
| a search four times as deep in `os88lz.py` | 0.6KB | 45 s of every build |
| the package LZB again (93.3) | 7 to 9KB of `FLIPPER.O88` | 1 s of a launch at once: by the owner's measure, not worth it (117 has 5KB of it for nothing) |

### 102.7 The songs nothing asked for (2026-12-24)

`eh1`, `eh2` and `eh4`, the candidates for the table's music that were not chosen, are out of the manifest by the
owner's word: 2,048 bytes of `EVENTHZN.FFT`, 3.7KB of the block its songs ride in. The numbers of the songs that
stay moved down; everything finds a song by its name. Their sources are in
`docs/plans/floppy-flipper/music/unused/`.

## 103. Turbo's flips (2026-12-24)

A strike's step is 16k to 20k clocks and Turbo wants five a frame: 80k and more, where an image that
composes a flipper under the ball (35k) has room for two. Six thousand of a step are the hit's own multiplies
(91), and the rest is spread thin: no part of it was found to take out. So steps are owed, eight
at the most, and what could be done is that nothing else makes those images late:

- **640K's loose things look at the clock** (`ffe_props`, the VGA): a cell made is 15k to 40k clocks, and they
  were drawn in the first image that was not called long. One that is a refresh old when its props come now
  puts them off, 12 images at most (`FFK_LWAITS`). At every refresh: half a refresh old, and 12 walks, a walk a frame (118.13).
- **An image is to be ready 2,400 counts before its present**, not 1,400: half of the late ones had missed by less.

Turbo, every card fitted, 86Box, the mean of three runs, before / now: over nine images 7.3 / 5.0 of 144 late,
over eighteen 18 / 9.7 of 288; the clock 0.97 / 0.99 and, over eighteen, 0.99 / 0.99; the worst flip 0.80 to 0.84 / 0.82
to 0.84 over nine and 0.91 / 0.92 over eighteen. MartyPC: 10 / 4 to 8 of 144, 11 / 4 of 288.

ESCAPEMENT, as far as it was built then, owed no step at all in 16 flips on the VGA (four strikes are 45k clocks
there). Whole: 115.5.

**Not reached**: the debt gone within the flip. It is paid 5.6 images from the key in the mean (5.9 before),
and a ball lying on the middle flipper still owes at the ninth. Tried and left out: four or five owed steps an image for
three, and the displays held while steps are owed; neither was better.

## 104. SCREEN SAVER starts dark, and what is touched lights (640K, the VGA; 2026-12-24)

**What was wrong.** The design's picture of it (`k640/kart.py`) had a can, a slot, two chips and the speaker
just touched, to show how that looks. The page put them out by hand as it loaded; `tools/ffk640.py` packed them
as they were. So the three caps' rings and the sling's bolt (one run), the SOUND slot, chips 4 and 12, the cone
and SAVER's own light shone all through, in play and in attract. And the game had nothing that lights when
touched: every lamp showed its state at full, and no run ever lit.

**One source.** `kart.py`'s scene is the table at rest; page and game both read it out of `k640.json`, and the
page's corrections are gone. The scene has the light of the program that runs, SAVER's, blinking, so a lamp's dark
is its dimmest frame.

**The touch** is `kpage.js`'s `touch()` and `dark()` (`ffk640c.inc`: `ffk_lite`, `ffk_wane`, `ffk_dim`; 464 bytes of
640K's code). An event lights what it touched, by a table with the page's names: 13 runs, and the lamps by the thing or
the slot. It goes down 16, 12, 8, 4, 0, a level in 38 steps: 1.1 s.

- A lamp shows no more of itself than that; what tells where to aim (the slot wanted, ANY KEY, the steps,
  the drive, the heat, Turbo, the programs) never under 6 of 16, the page's 0.35; the program that runs, all.
- **A run is awake while it is at half or more**: in this look, "awake" has the VIDEO card's own frames (they
  are in the file already) and "asleep" the scene's. So the module knows nothing of it. Three things are not the
  page's: a run goes out at once, after some 0.8 s, and does not fade; it lights whatever card it wants; and
  the inlane's line does not light with the bus's as the ball comes to it.
- A chip in its socket is as dark as one that is out: its picture says which.
- **In attract** nothing is touched, and the show's lamps are lit or not, as before.

**The CGA and the Hercules** never had it: a CGA's SCREEN SAVER is two registers and a Hercules has no colours;
their lamps show their state in it, as before.

`ffk2.py vga --looks` reads the card's palette: every run and lamp dark at rest, with every card in and none; a cap
struck; dark a second and a half later. No byte more on the disk.

## 105. The Hercules's displays (2026-12-24)

Three rows were red on a Hercules alone (`flipper-displays-herc`, `flipper-k640-displays-herc`,
`flipper-k640-sound-herc`), put down to one cause: images of a chase leave the displays no time.
640K's two were not that.

### 105.1 A message's time runs in every image

640K's sayings stand for so many seconds and then the next that waits has its turn. The clock of it
is the model's steps, but it was read in `ffkw_pageq`, which a ball on the move has only in an image
with time to spare. A page's end was then seen an image or two late, what was over was lost, and the
next began its whole time from there: the queue fell further behind with each. After twelve
sayings the guest was three images behind the page, VIDEO3 was not up yet as the ball took the bus,
where it alone is shown, and what came after it ran 22 images late.

`ffk_sound`, which every frame ends with, now runs the clock when a message is up and the displays
had no look at it. An image that had its look pays two compares, one with no message pays one.

**And a message's first image is not spent.** The page counts from the image after the first that showed it. The
guest took an image off at once where the message came up while another was up, and where it came up behind a clip,
as the clip ended: its time was counted by whether A message was up in the last image, and not that one. So
640K's queue ran an image ahead at each. On the new layout HLT LIT and PROGRAM END, one behind the other, put it
an image ahead when a chip of the PC was struck in PROGRAM END's last: the page drops the PC's words there, the guest showed them for 39
images. Nobody would have missed either, but the page is the owner's. `ffkw_say` and
`ffkw_pageq` now say that what comes up was not up before; and a clip that is asked for and not begun counts as one that shows
(a long image of the VGA has no display's part, and the clip begins in the next). Neither this nor the VGA's clip of that day was 105.1's
doing: the same game without its clock had both.

`ffk2.py --displays` holds the message's clock to the page's in every image, to the step. Before: 1,644 images of
the CGA's game off, and 452 of the Hercules's; now none.

**The image Turbo begins or ends in.** Four of Turbo's five steps are counted, and the clock runs at an image's end or in
the next one's look. It scaled the steps by whether there was Turbo THEN: the four of the image Turbo began in lost
a step or not by the remainder that was kept, so the same game was a step apart from the page in one run and not in another.
`[ffkw_tb]` now has the Turbo the image began with, and the steps are scaled by that. With it out the
VGA's game is a step off in 103 and 104 images of two runs.

The check itself was red with the game right, in every run of the VGA's in one place and one of three of the CGA's. It reads the guest before the image's end, where an
image without a look is not counted yet: it allowed that image's steps, and not the odd step on top. It now
takes off what is still owed and allows nothing. Its stage puts Turbo on between two images, which play never does: it counts
the image that has ended first. And its look at the CGA's glass went by the colours of the last image it had JUDGED, not of
the image before: the one or two wrong of 330 that it had in every run were that, and are none.

### 105.2 A spot on the bus's page

The ball gets on the bus from VIDEO's slot at x 21.7. `ffkw_val`'s `.ballx` took x - 24 as unsigned:
the ball's picture went 104 dots to the right, which is a row down, and its last row, on a row that
nobody clears, stood until the page went. Seen when that first image was the one drawn. It is
reckoned from -8 now, where nothing is negative.

### 105.3 What the check did wrong

`ffk2.py`'s game is put where things begin by writing into both models between two steps. One such
stage took the ball out of the drive in the middle of its clip. The page's `step()` sees a clip end
only as a change within a step, so the page's own noises of the drive ran on for a clip that was
gone, and the guest, silent, was called wrong. Staged on the CGA the same cut fails the same way.
In play a hold cannot be cut. `ffkpage.js` now tells the page. No limit was moved, and three things are held closer:

- the ball is put on the bus at x 22 as its page is drawn, and no spot may stand for more than half a
  second. With the old line both the CGA (97 images) and the Hercules (81) are red;
- the page's time has a hair added: 90 thirtieths of a second added up came to less than three
  seconds, and a page of the reference stood 91 images. The guest's exact 90 was "never the
  page's" for 22 images of the CGA's game and 29 of the VGA's once 105.1 was in; now 0 and 8.

| 640K's game on a Hercules, half refresh | before | now |
|---|---|---|
| images never the page's (runs) | 39, 73, 73, 95 | 0 in seven |
| behind by more than half a second, images | 39 to 139 | 0 |
| late frames of 5,508 | 40, 47, 48, 56 | 48 to 60; 53, 54, 65, 65, 75 with 105.5 and 105.6 |

### 105.4 The ball's two boxes, when they meet (the CGA and the Hercules)

640K's played game had one wrong image of 1,199 in about one run in four: two of the ball's pixels
gone. `FFV_BALLC` makes one box of the ball's old place and its new one when they meet, unless the
box round both is no buffer's: 12 bytes by 24 rows. Then it makes two and wrote the upper one first,
as it does for two that are apart. A blur frame that has gone six addresses left from an odd one
shares a word with its old place and the union is 14 bytes. The old place's box, written second, put
the table back over what the ball has in that word.

When they meet the old one is written first, whichever is the upper; the test for a box near the
view's top looks at the higher of the two, and `ffv_hwin` (67.3) takes the first line and the last
of both. 16 bytes a module. `ffocc.py --check` (`flipper-cover-cga`,
`-herc`) gives every blur frame such a step: with the old order 26 of 27 images are wrong on the CGA
and 33 of 35 on the Hercules, with the new none.

### 105.5 A chase has the time (the Hercules)

`flipper-displays-herc` was red after the pause: ten images with line A of the upper display wrong as
the view came to it, eight to nine further before all was written. Every part of every image of
that game was timed (1,847 images; the base of this work, one run). An image in which the view moves two
rows or more (456 of them) has **73k clocks** left before its sync in the median, less the late pass's
margin, and 58k at the lower quarter. Section 55's chase had none: section 90 has made the rows cheap
since. What was left went to rows ahead (90.1), 16k to 59k clocks an image, while the line stood.

Two causes, and both are rules that had outlived their reason or never had one:

- **`FFV_DLATE` wrote nothing of the display shown when the view moved two rows or more**, whatever the
  time. It does now, on the Hercules, WHEN ROWS HAVE WAITED A THIRD OF A SECOND (`FV_DCAGE`, 9 images): one
  line, or the score, an image, when what is left covers it and 12k clocks more (`FV_DCRES`). The price
  of a line is the module's, 292 clocks a unit (`ffv_dbud`), which has the glass's part in it: 35k for a full line
  of words, about 15k of it in the picture and 11k on the glass, in the next image. Nothing is forced.
- **The display out of view was written a dot row at a time.** The words changed as the view set off, one
  row of line A was written, and three images later that line came into view half made. What the check
  called wrong was the mixture: the old line, whole, is let stand a second. Now a line there is begun
  only when all of it fits (`fd_write2` with `FD_WHOLE2`), at half the price, as none of it goes to
  a glass. Section 48's rule now holds for a line that comes into view.

A look at rows of which nothing fits was 5k clocks a display and was taken in every such image. What
the least of them needs is kept, and with less than that and no new row there is no look.

**Why not at once.** The first build wrote as much as fitted in any such image. A replay said it cost nothing (0 late
of 768; 7 and 7 of the camera's 6,144 images, 8 and 12 before), but in a game played with keys at half refresh 3 to 5 late
images of 360 followed such a line, and 1 before: what was paid on the glass, 30k to 75k clocks where two lines
had gone, fell on an image with a flipper's step or seven rows of its own. One line and the reserve left 3.5;
the wait leaves 1.5, few images being a chase that old. The whole played game, side by side on one tip, 24 runs each: **15.4 late
of 360 without the mends (sd 5.0), 16.6 with them (5.2)**: within the spread. On the build that was merged after it
14.4 (10 runs, sd 4.2), and 19.4 (4.8) beside it with a page not kept back at all (`FV_DHOLD` 0), so that is not what costs. Runs of one build differ by more: 7 to 26.

**The CGA has the second mend and not the first**: its row held, but in one run of four of `--half` below a line of its
upper display came into view half made too, 5 images. With `FD_WHOLE2` none in three. Its late frames of 768 at half refresh are
Event Horizon's 1, 0, 0 (one late image in fifteen runs without it) and 640K's 3, 4, 4, 4, 5 (4, 4, 5 without it on the same table).

**The check**: `ffe9.py --half` (`flipper-lines-arrive-*`). A game paused as the ball goes up the lane, and
resumed, twenty times, with time for the displays in one image of the way alone, more or less of it.
Whatever a line in view says, it must be the line of one canvas the model has held. Without the second mend
2 or 3 images are mixtures, in each of three runs; with it none.

### 105.6 What is owed is paid top down (the CGA and the Hercules)

`flipper-played-herc` was red in nine runs of sixteen, eight of them at EVERY refresh alone, in images that ran late.
(The ninth, at half refresh, which a 4.77 MHz machine plays by itself (101), was 3 pixels and may have been 105.4's.) After the sync the
sprites went first, in the beam's order (90.6), then the display's rows, and the ball after both unless
ALL of it began below the ball (52). In the image that was timed a display above two flippers was paid
40k clocks after the sync, and the beam had passed it.

`ffv_posew` now takes everything in one order. The display's rows go before the first sprite that begins
below them. The ball's boxes go as soon as all that is left begins below them, which is section 52's
rule asked where it can first be true and not at the start alone. It costs a compare a sprite (`[ffv_nxt]`).

Red since, at every refresh: 4 runs of 32 (three builds), and one of the four was 105.7's. The other three have
a flipper at the view's top, 8 to 24 lines down, or a lamp, in an image of three or four refreshes, which is paid first
as it is and still behind the beam. At half refresh none of 32 had a wrong image. The CGA: none of 8 at either rate.

**The VGA pays as 52 had it**: its sprites, and the ball before them only if it is wholly above them all
(`ffvga.asm`, `FFV_BALLW`). Its display's rows go down before the sync and are not in it. Not changed.
(Its one wrong image at every refresh was another thing, a flipper the view comes up to: 118.12.)

### 105.7 A row that is owed as the view leaves it (the CGA and the Hercules)

Met once in the runs for this section: 24 images running with 16 pixels of the score's top line old, as the
lower display came into view at every refresh. The ring holds rows beside the view (90.1), those the view has left among
them. A sprite that is owed to the glass is paid in one view alone, so its rows that the view leaves are not held
(`ffv_leave`). A display's rows were always paid in the image that wrote them and needed no such care, until a page
was kept back (115.6): a row could leave the view unpaid, count as held, and be back in view as it was, for
as long as it stood there. `ffv_leave` now asks for the display's rows too; one call.

`ffe9.py --half` stages it (the view a row up and back while a page is kept back): 24 of 32 looks
wrong on the Hercules and 16 on the CGA before, on this section's build and, on the Hercules, on the tip without it; none now.

### 105.8 A display's rows under the bug (640K, the VGA)

`flipper-k640-displays-vga`, three looks at PROGRAM END: two dots of the program's bar at the right end of row 22 with the
layer dark there, for as long as the page stood. The display had written them dark. The bug walks by that corner, its
cell over it, and on the VGA the ground under a loose thing is KEPT and put back as it goes (81): what was put back was the
corner as it had been. Only a third of the way from place 9 to 10 is by a display, and only a VIDEO card of two levels
has it stop there.

When a loose thing's cell has gone on the glass (`ffv_pone`), the rows and bytes of a display that it lies over are owed
again, but for what the thing itself is over: those are asked for when it leaves (`ffv_lstale`, `ffloose.inc`). So
nothing is written over the thing, and beside it no old ground stays. For a thing by no display it is a few compares. The CGA
and the Hercules make the ground from the picture and never had this.

`ffk2.py vga --corner` (`flipper-k640-corner-vga`) puts the bug at all 39 places, turns a display's rows over under it and sends it
on: 16 pixels stay wrong without this, none with it.

## 106. 640K's drive: a disk read with the door shut (2026-12-24)

**What was wrong.** A pose is its box's whole rectangle. The disk's box went to x 44 and the door has 37 to 42, which
was right while a disk only came through an open door; since the loading tray it comes in from above with the door
shut. So the disk's picture took 25 lines out of the door while it was read, on every card. On the CGA and
the Hercules a box that goes puts back what it lay over (`FFJ_PAIR`); the VGA does not, and there the hole stayed until
the view had gone from it and come back.

**The disk's picture ends where the door's begins** (`k640/kprops.py disk()`, x 36). The two boxes meet no more, and
`kprops.py` holds every pair of boxes to that (`MEET` is empty): the VGA has no way to put back a box that another one lay over.
No code changed. A disk that comes through the open door is cut at the door's line, 8 pixels sooner,
for 0.09 s on the way in and out; where it lies it is whole. The page draws the same pictures. 768 bytes less on the VGA.

`ffk2.py --door` (`flipper-k640-door-*`): the model's own read with the door shut and with it open, every image of it and of four
seconds after, the view still, then gone from the drive and back; and the shut door whole in each. Before: 201 of 299 wrong on
the VGA, and a hole during the read in 50 to 67 images on the three cards. The played games had it by luck of the hand.

`ffk2.py --chips` ran into an IndexError: it wrote the hold's time behind `[ffs_state]`, where a flipper's angle is now. It is
mended, and a row (`flipper-k640-chips-*`): no other sees all 24 out and back.

## 107. A line in the middle, and the frame of a page (2026-12-24)

The owner: "some of the text/lines/etc in displays are not centered", and "the fix should be generic if
possible". Lines were put in the middle by whole cells, of 6 dots for the score and of 4 for words, a line with a
figure for five digits whatever it had, and rows 0 to 20 of the 24 were used.

### 107.1 The rule, for every table

**A line that is in the middle has as many dots free on its left as on its right, or one more or less, by its own
width with the figures it has now.** n letters are 6n - 1 dots in the 5 x 7 and 4n - 1 in the 3 x 5. That is odd and the
display is even, so there are always two places as near: it takes the one that begins on an even dot, which is what a
byte of four dots can be shifted to cheaply. `tools/ffdmd.py middle()` is the rule, and everything else is held to it.

**A table computes no column.** It says what the line is, and this is done for it:

| | who puts it there |
|---|---|
| the engine's lines (29): score, objectives, messages, attract's pages, the count, the letters | the video module, `ffdmd.inc fd_bigc` and `fd_smalld`: the blanks round a line are taken off, and what is left goes in the middle. A line in the table file begins at its first letter (`fftable.py text_line`), so a number has all the room there is |
| a page of a table's own (86) | `align: "center"` in the page; `ffpages.py` places what never changes, `ffpages.inc` what has a figure |
| the browser page | `FlipKit.middle` |

`_` in one of the engine's lines is a blank that keeps its place: the letter that blinks, a space given in a name.

**The frame** of a page with a score, on every table (`FFW_Y*` in `ffabi.inc`, `Y_*` in `ffdmd.py`, `FlipKit.FRAME`):

| rows | |
|---|---|
| 1 to 7 | the score, or the letters. In small letters (the three best) rows 2 to 6 |
| 9 | the rule, dots 2 to 61 |
| 11 to 15, 17 to 21 | two lines of words |
| 23 | a clock or a bar, one row, from dot 2 |

A page composed otherwise has its own rows. It takes the rule sideways and nothing else.

### 107.2 How it is drawn

- **Small, an even number of letters:** a letter is a canvas byte, as before. **An odd number stands half a cell on:** a
  byte is the last dot of one letter and the first two of the next, made of both and stored whole. It is drawn
  when either has changed. When a line goes from even to odd or back, the cells it lay in are drawn too.
- **Big:** pairs of letters are three bytes, from byte 0 for an odd number and from byte 2 for an even one, and come
  out in the middle by whole letters. Nothing is shifted. When a score gains a figure and the pairs move, all of them are drawn:
  a few times in a game. **Ten characters, a score from 10,000,000 up, stand a dot and a half to the right**: their pairs
  would begin half a byte in.
- What a line last was says how it lay, so no state was added.
- `fd_write`'s groups (48) are the frame's rows.
- In `ffpages.inc` the runner could draw at any even dot already; it was told to stop at every fourth.

A line, from its turn in `ffe_dline1` to its end, figures and all (MartyPC, CGA; clocks):

| | before | now |
|---|---|---|
| the score, one pair of its letters another | 10,200 | 11,200 |
| the score, a figure longer | 10,700 to 14,900 | 18,500 to 19,100 |
| 16 small letters, all of them others | 13,100 to 13,600 | 12,600 to 12,800 |
| 13 and 15 of them: an odd number | 11,700 to 13,100 | 15,000 to 16,300 |

So a line of words asks 4,000 counts of the image (`FFE_DWORDC`), the score 3,200 as before, and a score of another length 1,600 more
(`FFE_DWIDEC`): with less it waits, the words go before it, and `ffe_dlate` ends its look when nothing fits. With 3,200 for all of them attract's
page on the CGA missed a retrace as it turned.

An odd line in the runner is dearer than an even one too (a word a row, over what is there), and `ffg_cost` asks half as much again
for it.

**What it takes:** 384 bytes in each video module, 80 in the engine, 10 in 640K's code; `FLIPPER.O88` is 1,088 bytes longer, a cluster of a
360KB disk; the table files are no longer.

### 107.3 What moved, and what did not

- **Event Horizon:** every line. The skill shot's three lanes are seven rows high and were eight: the words stand on row 15 now,
  and a dark row is wanted between. A tilt's message has a second line, BALL IS LOST, which the objective after it has;
  TILT stood alone over an empty half. The seven clips are as they were: their words are in the middle, or beside a picture.
- **640K:** the pages with a score have the frame, a card's page too. Kept: a program's load page, the bus, the memory, the processor,
  the bug, PARITY CHECK and the best score. `EXTRA BALL`'s ball and +1 went four dots right: they were 16 and 23 from the sides.
- **ESCAPEMENT:** the pages with a score have the frame; the page that stands in play (`stand`), which has no rule, moved a row down whole. A picture with
  words beside it that stood plainly to the left went over as a whole by canvas bytes (`eclips.py balance()`: 17 pages, up to 21 dots free on
  the right and none on the left). The pages of the music box, seen cut at row 11 while a song is chosen (115), were centred sideways
  alone, and `eclips.py` refuses one whose first two lines go lower.

### 107.4 The checks

`tests/flipper/ffmid.py` (`flipper-middle`, on the host): the rule, the engine's rows, and every page of every table. On the guest the rows
that hold the displays to a drawing hold them to this one (`ffdmd.py page()`): displays, states, attract, scores, 640K's and ESCAPEMENT's;
`webcheck.js` holds the browser page's to the same.

## 110. A table of another height

ESCAPEMENT (`plans/floppy-flipper/esc/DESIGN.md`) is 640 lines; the others are 600.
**The height is the table's**: `FFT_H` in its head, in world lines, a multiple of 4.
The width, 320, stays everybody's.

| | Event Horizon, 640K | ESCAPEMENT | from |
|---|---|---|---|
| square units | 0 to 719 | 0 to 767 | H x 1.2 |
| the collision map, a level | 160 x 300, 48,000 bytes | 160 x 320, **51,200** | H / 2 rows |
| the regions grid | 80 x 150, 12,000 | 80 x 160, 12,800 | H / 4 rows |
| card lines, VGA and CGA | 600 | 640 | `FFP_TLINES` |
| ...Hercules | 936 | 1,000 | x 1.56 is 998.4: the whole scroll row over it, the last two lines nobody's |
| `FFP_YK` | 1 / 1.2; 1.56 / 1.2 | the same | a line is a line at any height |
| the VGA's compose buffer, line | 600 | 640 | H |
| ...its pose store | 147 lines, from 672 | 107, from 712 | H + 72 |

(DESIGN.md's first count of a map, 160 x 384 cells, took a cell for two square units
high. A cell is two WORLD lines: `ffsim.py`'s row is y x 54,613 >> 25.)

### 110.1 Who is told

- **The physics** (`ffphys.inc`). The number of rows is in five compares of the hot
  path, so it is a constant there still, and `ffp_setup` WRITES IT IN at the launch:
  `FP_ROWS` assembles the compare and notes where its word is. No clock is added, and
  Event Horizon's bytes are the bytes there were. What is not in the hot path reads
  `[ffp_rows]`. The tables by row have room for `FFE_MAXROW`, 320. A place is under
  1,024 square units (`ffp_rowt`), so 852 lines would be the most.
- **The VGA's module** (`ffvga.asm`). The compose buffer's place is a constant in
  eleven instructions: `FFV_AT` does the same for them, `FFV_INIT` writes them. The two
  save areas follow it. The pose store is the file's (`FFJ_STORE`) and always was.
- **The ring cards** (`ff6845.inc`) read `[ffv_tln]` and `[ffv_trw]`, three times an image.
- **The spine** shows the VGA's bands as they land; the last is the one that ends at `FFT_H`.
- **A write to code goes through DS**, before the code runs: what the launch's linker does
  to a table's own (85.1).

### 110.2 The help pages of a tall table

A page is 200 lines at the END of the VGA's memory, lines 619 to 818 (66.3), so on a 640-line
table its first 21 lie over the TABLE's last. They are kept in the claim with the rest and
put back. 116.1 has the rule that comes of it.

### 110.3 The sound's bank

It rides behind the first map (14), where a 51,200-byte map leaves 10,240 of the chunk's
61,440 for it; Event Horizon's bank fits, a table's songs may not.

## 111. The split palette (VGA)

`plans/floppy-flipper/clockwork/tower/towerkit.py` painted the table with **more colours
than a card has**: entries 192 to 255 and art 48 to 63 mean one thing in lines 0 to 199
(the clock, `top`) and another in 424 to 639 (the gears, `low`). A view is 200 lines, so no
view shows both; from line 200 to 224 it shows neither.

**The rule: no image ever shows an end's pixels in the other's colours.**

### 111.1 The block

A second kind of block, told by `FFBK_PAL` = 0FFFFh; 640K's is as it was. It lies at the front of
the VGA's second ball's segment (`FFL_BALL1`): this table has one ball, and its colours are 33KB.
`ffabi.inc FFZB_*` is its layout, `ffvsplit.inc`'s head how it is used.

**Every entry is in a GROUP**, 24 colours at most, written whole in one window: the art's five,
the ball's, eight of lamps, nine runs that turn by the clock, fifteen the table's code says the
frame of. A group's record says whose it is - an end's or both's - and where its colours stand
now. The block has a source and a time for each group in each of the five LOOKS.

### 111.2 The crossing

Eighty colours are more than a blanking window takes (48: section 82), and two windows take
them. `FFV_FLIP` is told every image's line, and decides:

1. **A bank is begun in the window of the first image that shows neither end.** Not before:
   the end being left is on the glass until then. It is written from its first colour
   to its last, ahead of every run: 44 colours in that window, which is a blank's worth, and
   36 in the next. How late in the blank the window is does not count: nobody sees them.
2. **An image that shows an end wants that end's bank whole.** What is left, 44 colours at
   most, goes in the window the image comes with - unless a ball's box at the view's top goes
   before the colours (`FFR_ROW0`): then it is written before the image is shown, while the
   glass shows neither end.
3. **What gives way is the view.** An image that jumps from one end into the other, or turns
   back with the bank half written, has nowhere to write 80 colours unseen. It is
   shown from line 200 or 224, whichever is nearer, for that image; its own line comes with
   the next. The ball is drawn where it is; the view is late by one image.

The camera's top speed here is 24 lines an image and the gap is 25 lines, so a chase always
has an image in the gap and rule 3 is for the cut (49, step 9) and for a view that turns.

`tests/flipper/ffs1.py vga --cross` drives the view over the gap at 1 to 24 lines an image, turns
it back there, jumps it and shakes it between the ends, and judges every colour of every image,
at both ball rates: none of the other end's. A turn or a jump holds the view 1 or 2 images; shaken
from end to end EVERY image it stands for 15. With the rule taken out (`FF_SPLITBREAK=1`) 34 of
its 35 runs are red: the one that is not turns back up before it has left the gap.

**A bank is put together when it is wanted**, from its groups as they stand then: the state's
frames, the lamps, the look. A group that changes joins the queue if it is both ends' or the bank of its
end is in; another end's is only kept. While a bank is still going in, the queue waits - so a view thrown from end to end every image, which
none is, keeps what both ends have waiting too - and what
changed since is written over it, not under. **Only the runs of the end in view turn.**

### 111.3 A look that goes over with the ball at the view's top

A ball's box near the view's top goes before the colours (`FFR_ROW0`), and what is left of that window takes some ten
colours, less than most groups are: the queue stood, and with it all that turns, for as long as the ball was there. Where the
music box throws the ball out under a view that waits for it (114.4) that was the look of the song itself: 23 images till its last colour
was in, none of the art for 16. So **while ten groups or more wait, and until fewer than three do, the colours go first**
(`FFV_ZMANY`, `FFV_ZFEW`, `[ffv_zgo]`; a table with ends only): six images. The ball's box is then behind the beam in the first of an
image's two refreshes, right in the second, as 52 has it for a flipper's. `ffs1.py vga` and `ffsp.py vga --glass 5` were red without.

With fewer than ten waiting the ball's box is first as before. How long a group then waits, in 13,771 images of three
games, 1,616 of them with the ball in the view's top 36 lines: 6 images at most in the two played, 11 (0.31 s) once in the
rows' own. So there is no rule for a single group that waits; a ball that stayed there longer would make them wait longer.

## 112. ESCAPEMENT's file

`tools/ffesc.py`, on `tools/ffk640.py`'s terms (71): `ESCAPE.FFT`, `make flipperdisk`'s
`escap360.img`. Its code is `ffesc.asm` and what that names.
No level 1. Its props are 114's, its words, sound and attract 115's, its help 116's.

- **The VGA's plate** is `out/escapement.json`'s index picture, whole; the flippers' five
  poses are its own, laid under what it says is overhead (`over`) and kept in bands (80).
  The glass of the displays is dark: the preview's words are painted over.
- **The small cards' plates** and their flippers' six poses are `esc/ecards.py`'s and
  `eprops.py`'s. The CGA is green, red and yellow (3D8h 2Ah, 3D9h 10h): the first of five pairs
  in `FFBK_PAL`, told once (`FFV_CSET`).
- **The ball** is `esc/ball/out/`'s, EARTHSHINE; `BALL` in the tool is the one place it is named.
- **The constants and the props come in two parts**: what the engine copies (`FFQ_SIZE`,
  `FFO_SIZE`), and arrays behind it that are read where the chunk lies - the nights, the paths,
  the rail's thirty segments, half a swing of the pendulum.

## 113. ESCAPEMENT's step

`esc/esim.py` is the specification (`esc/MODEL.md` in words), as `ffsim.py` is Event Horizon's:
`ffesc.inc` a routine a method, `ffescr.inc` the rules, `ffescd.inc` a variable a field. What
its step has in line that is 640K's too - the move, the three bands of flippers, the regions'
cell - is `ffstep.inc`, macros both tables' code takes.

- **The latch and the mice.** A fast move asks about the cells of a patch in rows the engine
  marks, two kinds: between two columns (its GATE), and left of one (its BANK). They are used the
  other way about here: the mice's board is the GATE, 81 to 84, and the latch, which has only
  the wall to its left, the BANK. As named, the left half of the table would have gone the long way
  on forty rows. The two never share a row, and the tool refuses a table where they do.
- **A held ball, a riding one and one going back in time** ask the engine for nothing: no cell,
  no region. A riding ball is one place and one speed on a segment.
- **The ring** is 164 places, two words each, one every fourth step. Time goes on from a
  loose place only when nothing solid stands there now: a mouse or the shut latch is one
  place more to go back.
- **The last mouse caught in a tilt** is heard by no rule, so the drain sets `mice_t` to 1:
  they are out with the next ball.
- **`FRIC_N` is 1 here.** The grip (91.1) was an addition for 2 and 3 and a multiply for any other;
  for 1 the same lines are a subtraction, 2x - x: `ffp_setup` writes the one opcode, at each
  launch.

`tests/flipper/ffs2.py` plays `etrace.py`'s scripts through both.

### 113.1 Measured

MartyPC; the VGA's are floors (its plain VGA, without wait states). The model's trace: 60,000 steps on the
VGA, 20,000 on each other card, all 75 values and every event the same. The scripts meet 48,
44 and 46 of its 52 events: the rest are not proved on the guest.

Clocks a step (mean / 95th / worst), `ffs2.py --cost` and `ffk2.py --cost`:

| | ESCAPEMENT, VGA | 640K, VGA | ESCAPEMENT, CGA | 640K, CGA |
|---|---|---|---|---|
| free flight | 3,640 / 6,232 / 15,814 | 4,003 / 6,747 / 12,538 | 3,529 / 5,523 / 16,765 | 3,850 / 5,942 / 13,758 |
| a wall met | 9,338 / 15,355 / 20,183 | 9,103 / 14,768 / 16,528 | 9,252 / 14,596 / 16,697 | 8,504 / 12,818 / 13,243 |
| a flipper struck | 14,156 / 18,504 / 18,909 | 15,216 / 18,703 / 21,179 | 14,302 / 16,943 / 16,943 | 14,150 / 16,982 / 18,693 |
| every step | 3,279 / 6,156 / 20,183 | 3,778 / 7,179 / 21,179 | 3,035 / 5,584 / 16,943 | 3,726 / 6,840 / 18,693 |

Late images of 768 in a replayed game (`--frames`; no props, no words and no sound of its own
yet, so these will rise):

| | VGA | CGA | Hercules |
|---|---|---|---|
| the ball at half refresh | 1 | 0 | 0 |
| ...at every refresh | 7 | 13 | 9 |

**A hard flip** (`ffs2.py --swap`): the ball put off a lower flipper as fast as the model lets
one be, into the ramp's mouth, the keys struck as it goes. The view goes from line 440 to 195
in 14 images. It crosses the gap 239, 224, 209, 195: the bank's two windows cost 8.4k and 7.5k
clocks, against 5k to 6k in an image elsewhere, with 48k idle at the least. Of 39 refreshes
judged colour by colour none was wrong, none late, and no view was held.

**The VGA on 86Box** (`OS88_EMU=86box ... --late`: an XT at 4.77 MHz with an OTI-067), the
same game at half refresh: 1 image of 768 late, none of the 27 about the gap; from a present to
the image's work done, 54,213 clocks by the guest's own timer (95th 73,120, worst 141,652).
MartyPC by the same count: 0 late, 53,341 (71,444, 132,356).
86Box is not cycle-accurate: it says that a card with wait states of its own does not change
the answer, not what an image costs.

Memory a launch claimed at its most, before 114, KB, all of it / as `NEEDKB` counts it (93.6): VGA 295 / 216,
CGA 317.5 / 238, Hercules 371.5 / 321.

## 114. What moves and lights on ESCAPEMENT

`ffescv.inc`, once an image; the web page's rules (`web/tables/escapement/table.js` `pose()`,
`lamps()`, `look()`), and the small cards' poses `esc/CARDS.md`'s.

### 114.1 One answer for three cards

- **The timers**: an event starts one (`ffz_event`), the steps left of what it lights - a cup, a
  key, a mouse's leap, a lever and its rodding, her hoot, a job, the vane, the spinner, the spring,
  a wheel, the ring of light when the clock strikes. Not a time compared with now: a word of steps
  comes round every 7.8 minutes.
- **The rounds** go by the steps alone: the blink, the jobs' at midnight, the keys' light going round,
  the mice's noses, her eyes, the watch's hand.
- From these and the model's words, `ffz_frames` makes the frame of each of fifteen things and
  `ffz_lamps` a bit for each of 34 lamps, nine groups of a byte: a job's bulb is two, its lower half lit when the job is
  begun and its upper when it is done, and what the asked one lacks blinks. **The VGA is told both as they are.** A CGA and a Hercules have
  a box for each, told to the wheel (19) when it is to show another picture.

A freeze stops what turns; the lamps go on. A finished game asks for nothing.

### 114.2 The VGA: colours

No thing on it has a pose but the flippers and the plunger (114.8). **The looks**, first that holds: time runs back; the game over (the
workshop); midnight, whatever song is on; Mountain King; Greensleeves; the workshop. While time runs
back what turns turns the other way (`FFPL_BACK`). Midnight's wheels are no faster: the art says so.
What strikes the ball lights it: its flare, once in 0.34 s at most. A change of look goes over in
some seven windows, as 640K's cards do (82).

### 114.3 The small cards: boxes

52 props and lamps behind the four flippers, `ffesca.inc FFZP_*`'s order. The CGA's 38,808 bytes are a claim
of their own; the Hercules's 33,616 are behind the blur frames, and the plunger and `great` are kept with the flippers
behind the regions grid (`FFBK_SEG` = 3: so many less one props there with them). All of them move: nothing had to stand
still for room. A CGA's look is its pair of registers. A long image leaves the boxes to the next.

### 114.4 The view, when no ball is loose

The engine's camera had one rule for it: no ball in play, so the nearest line that puts it in the zone.
**`[ffe_camh]` is a table's own word**, a near pointer FFTH_INIT may fill, asked in every state but `FFST_PLAY`;
a table that says nothing is as it was. `ffz_view`:

| the ball | the view |
|---|---|
| rides, or goes back | follows it as a loose one, at its own speed |
| in the cup | its line |
| in the shaft, lost, the game over | stands on the lower display, its name over it: line 426 |
| carried, or the table stopped | the nearest display to where it will come out, whole, while there is time to be back |
| let go in the lane | stands till the plunger is at rest (114.8), under the launch's clip too |
| in the music box | goes once to its line and stands (`esc/ROUND7.md`, 7.1): the box, its lamps and the lower display's first 12 rows (VGA 264, CGA 272, Hercules 412 of its own lines). The lid's clip and the pages are made for those |
| thrown out of the box, the first 0.8 s | stands till the ball has fallen into the zone, `[ffe_camst]`: the engine asks it in FFST_PLAY |

`ROUND7.md` has the Hercules at 271 as it is, the box in view: that is for a view of 348 lines. The engine's is 312, and
the display whole put it at 456, the box above it; so it has a line of its own like the others.
The time a carried ball has is its legs', read in the table's own chunk (`FFL_KONST`): the engine's
copy of the constants ends before them. A stop that lies over the box counts the box's hold too: without it the view left for the ball at the end of
MIDNIGHT's clip, and came back.

The CGA's and the Hercules's last line is where the lower display is whole at the view's top (434, 672): at the
table's foot a CGA's 192 lines would cut half the score off.

### 114.5 The cover

*(Up to twenty zones since 60.9, none shorter than the ball; the figures there.)*

A loose ball is drawn under the rail, her head and the cuckoo's roof (60). It is 448 rows, and as two zones
36,288 bytes; the VGA's module keeps 13,376 (60.8). **No row was given up.** The cover is thin strips with nothing between
them, so it is kept in eleven zones where they fit (`FFCV_ZONES`), chosen for the fewest bytes: VGA 13,327, CGA
10,957, Hercules 17,071. What no floor ball can reach is left out (`tools/ffesc.py reached()`: 1,800 of the
VGA's 13,400 pixels). A file of one or two zones is byte for byte what it was.

**A box is tested against what a zone holds.** Two zones of one table had one span; eleven do not, and a ball
in a zone's lines but far beside it read the line above's. The picture check found it, as a few pixels of the
ball gone.

### 114.6 The checks

`tests/flipper/ffsp.py`: a game replayed an image at a time. What each thing should show is worked out in
Python from the model's own fields and events, and held to the guest's words in every image; the glass is
judged against those, on the VGA every colour of it, and it says how many images a box in view was behind.
A time may be out by an image's steps, a round by its rounding. `--cover` makes every read a ball's box can make of
the cover's zones, with no machine: without 114.5's test 50,000 of 182,400 are another line's.

Four games, 7,500 images: every word as the model says, through all five looks, midnight, a freeze, the catch and
time running back. Glass: VGA no wrong pixel in the last build's 193; Hercules 0 wrong of 290; CGA, EVERY image of 1,000 judged, 4 with
two to four lines of a box cut by the view's edge in its other pose for one refresh, as rows made ahead come in.
**Broken on purpose** (`--break dest`, `--break hour`): the arms, the signs and the trapdoors; the hand.

### 114.7 What it costs, and what gave way

As first built the walk was 20k clocks an image, 9k of it the state and 11k the boxes, and at every refresh it
was made twice a frame. Nothing was cut; four things changed:

- **It is made every second frame**, and at once when an event has lit something. In between the VGA's module
  is told that nothing is new (`FFPL_SAME`) and turns its runs.
- **An image that is long, has a flipper to draw or moves the view three lines (five, before 115) leaves it to the next**, six (four) running at
  most (the small cards; on the VGA a long one alone).
- **A box more than 48 lines from the view stands as it is**, whole, and is told when the view comes near: two wheels at the
  foot were ten changes a second to a picture nobody saw.
- What each box is to show is written down for all of them, and one string compare finds those that differ.
- **No box is offered to spare time while the view moves.** On the ring cards the glass is half a step on by then (67) and
  `ffe_wheel` reckons the beam from `[ffe_shown]`, the view before it: 3 refreshes of 995 had half of a wheel at the foot in
  each of two poses. Now 0 of 1,960. It is any table's fault, seldom seen where little moves; the mend here is this table's own.

| late images of 768, the same replayed game's count on the same tree | VGA | CGA | Hercules |
|---|---|---|---|
| ESCAPEMENT, half refresh | 1 | 1 | 0 |
| 640K, half refresh | 8 | 1 | 2 |
| ESCAPEMENT, every refresh | 75 | 109 | 94 |
| 640K, every refresh | 212 | 102 | 118 |

On 86Box, an XT with an OTI-067, half refresh: 1 image of 768 late, none of the 31 about the gap; from a present to the
image's work done 67.8k clocks in the mean (54.2k before there were props).

(No words, clips or songs of this table's yet.) **A flip with the ball on it**, section 99's way: late frames of 144, and the
game's clock in the mean and at worst.

| | VGA | CGA | Hercules |
|---|---|---|---|
| ESCAPEMENT | 0; 1.00, 1.00 | 5; 0.98, 0.89 | 4; 0.99, 0.99 |
| 640K, the same tree | 3; 1.00, 1.00 | 13; 0.99, 0.94 | 20; 0.97, 0.78 |

(`fffeel.py --table esc`; on 86Box's OTI-067 0 late of 144, the clock 1.00.)

**The split with images of different step counts** (99): the rule is the image's own, whatever steps are in it, and it holds.
The hard flip of 113.1 now goes from line 440 to 192 in 15 images, by 232, 216 and 200: 33 refreshes judged, none wrong, none late,
no view held. The sweep, at both ball rates, 64 runs: none of the other end's colours.

A launch claims, KB, all of it / as `NEEDKB` counts it: VGA 333 / 254, CGA 348 / 270, Hercules 421 / 370. `ESCAPE.FFT`
alone was 320 clusters of a 360KB disk's 354, and with the package it wanted a 720KB one, which is what the rows boot.
With everything on it: 115.5; how the two came to fit one 360KB disk: 117.

### 114.8 The plunger, and the ball on it

`esc/ROUND7.md` 9. Eight poses on every card, sprite 4 on every card (`FFZP_PLUNGER`): on the VGA the first that is not a
flipper, a plain box in the pose store (814 of the memory's 819 lines are used); on the small ones `esc/eprops.py`'s.

- **The pose**, `ffe_ride`: a ball that waits, `ceil(charge * 6 / PULL_MAX)`; let go, 7 for 0.07 s, 1 to 0.10 s, then 0; after a pull of a third
  or less 7 for 0.035 s, then 0 (`ffz_jump`; `[ffz_lt]`, the step of the launch). **Told in every image**, before the walk, and
  at once (`MUST`): the ball rides on it.
- **The ball is drawn lower**, by the chunk's `FFJ_PLDY` for the pose, after the camera (58.3). The model's does not move.
- **The view stands for the jump**, and the launch's clip gives the camera up for it (`ffz_clippl`): it left in the same image, and
  the cup was off the screen before it moved.
- While it is drawn or jumps `ffe_held` answers 2: the ball's box is a new one in many of those images.

`tests/flipper/ffs6.py`: five pulls, a tap to one held past its whole, every image's pose, ball, view and glass, three cards: 145, 137 and 126
images, none wrong, and the cup on the glass in the ball's own image. Red with the ball not lowered and the view let go.
`ffsp.py` holds the pose, the ball and the view in every image of its game too, on the VGA as well.

### 114.9 The wheels march to Mountain King (the VGA; an experiment of the owner's)

`esc/ROUND7.md` 10. While that song is heard in its full dress, `train`, `works`, `clockrim`, `floor` and `barrel` go on one tooth a beat,
2.2 a second at first and 4.1 at the end. **`FFZ_MARCH` 0 in `ffescv.inc` takes it out.**

- **The place is the sequencer's**: `FFE_FRAME` is given the song that is heard (by the table's numbers; none under a sting; 0FEh the
  music is off), its fitting, its order row and the row of that (`ff_place`, for every table; `[ffe_heard]`). Not the song that is wanted: at its
  end the look leaves up to 0.8 s before the music does.
- **A run's frame is worked out, not stepped** (`ffz_march`): the bar's rows from a table of 48 bytes, one division, then beats x steps. So a late
  image or a sting costs no beat. One row is added, for an image is seen after the sound it was made by.
- **The module is told the frames** (`FFPL_MARCH`, `FFPL_MF`), the runs' WAKE bits are off, and `RN_LEFT` is kept, so the clock has a run from where it
  stands when it is let go. Time running back and a stopped table let go too.
- **With the music off** the place is the song's own seconds, by `song_t` and the tenth's steps: so it stands with those while a ball is held.

`tests/flipper/ffs7.py` plays the song through with the ball held still: in 1,017 images every run on its beat's frame, by bars reckoned from the song's own
source; let go under a sting (103 images) and in step again after; never a step back; the glass right. Red with a bar of the table wrong.

**What it costs**: nothing that shows. The same ten games with and without it, 6,290 images of the song: 36 late, and 35. A group of
colours waits 9 images at most, with it as without.

**A CGA and a Hercules** have the great wheel's arms, the two that fling and the barrel as boxes, told every second image and written when there is time,
up to six images later: a beat would be out by as much. So they are as they were.

## 115. ESCAPEMENT's show: words, clips, music, sounds, attract

What is said and heard, and when, is `esc/eshow.py`'s, a port in whole steps of the web page's
(`web/tables/escapement/table.js`), which came of `esc/clips/ECLIPS.md` and `esc/music/EMUSIC.md`.
`tests/flipper/ffs3.py --page` holds the two together: 7,351 images of one game, dot for dot (a
bar's end within 6 dots) and sound for sound. The guest's is `ffescw.inc` (displays), `ffescs.inc`
(sound), `ffescq.inc` (attract), `ffescb.inc` (the numbers); the data `tools/ffescshow.py` makes.
What it shares with 640K's - a blink, a leg, how a show begins and leaves - is `ffshow.inc`, macros.

### 115.1 The displays

Both displays show one canvas. In this order, what stands: the game's end (its best, OVER and HIGH in
turn, 4 s each); a tilt; in the music box the song picked; in the cup what it gives; waiting,
the opening's three pages 2.4 s each, or the pull; a MESSAGE; at midnight the strokes; else the
job's bar, the job in words and the night's work in turn.

- **A message** (`SAYS` in `eshow.py`) is a page, its half seconds, a rank and what follows. The
  newest takes the place of the one that is up, unless that ranks higher and has been up under a
  second. Its time is spent only while it is seen: not under a clip, not while the table is stopped.
  At midnight only the strokes and what midnight, a tilt and the cup say.
- **A ball the box counts is held longer** (`HOLD_WAKE`), and that is when it is said: AWAKE where it did the job,
  BEGUN where the night wants more; the choice of a song comes after. A third mouse that does not end its job says
  AWAY. The job's page says BEGUN or AWAY instead when she asks for what must wait, which she does only when nothing else is left
  (`ffz_next`, `ffz_pass`). A clip of the mouse's run gives way to the hour from its eighth twelfth on.
- **The latch and the hour.** The third mouse may do a job and shut the latch at once: the
  hour is said first, then the latch, then the job.
- **53 pages** (`clips/escenes.json`), 4,873 bytes: ops as 640K's (86). A value has a number,
  `FFWV_*`; one that is no engine word is the table's to answer (`FFTH_ASK`).
- **An op looks at ONE value** to know whether what it shows has changed. Words with two that move ("0 OF 3") have a code
  of their own for it, `FFWV_COUNT`, `FFWV_WHEN`, never shown; `ffpages.pack(both=...)` refuses such words without. (A night that
  turned while the page was up left the old target standing.)
- **The ten clips** (`clips/ECLIPS.md`), 24,258 bytes, play only while the MODEL holds the
  ball, and say how far they are by the model's own clock (twelfths of a second since the
  hold began). A clip is never late and never cut. Time running back turns its eleven round and round.
- The view while a clip is up is `ffz_clippl`'s and `ffz_view`'s (114).

One thing is the page's and looks odd: `+ TURN BACK` is said when three are held already, though none is given.

### 115.2 The sound

The bank, 15 songs and stings, 80 effects are `esc/music`'s, packed by its own `emusic.py`: 12,776
bytes behind the collision map, whose chunk is 63,976 bytes of the 64,000 it may be (a ring card's
staging buffer is the chunk and 1,535 more, in 16 bits).

- **THE FITTING CANNOT BE WRONG.** A fitted song's order tables lie one behind another and
  the sequencer takes table `[fs_fit]`, unchecked: 2 to a song that has two would play what
  lies behind it. So the tool gives every fitted song `FFZM_NFIT` tables, three, the last
  one twice, and refuses a bank where a song has another number; the engine is only ever
  given 0 to 2. It costs 300 bytes.
- **The cut and its fitting are one answer.** `FFE_FRAME` returns SI high: a song's number, with
  `FFUC_CUT` (from the next bar) or `FFUC_NOW` (at once), or `FFUC_STOP`; AH is the fitting that goes
  with it, set in the same frame and before the cut. Event Horizon and 640K answer 0FFh there and are
  as they were.
- **The strength.** BH had the priority, 0 to 7; its high five bits are now an effect's strength
  in fours (WINDING grows with the pull). 0 is the effect's own.
- **Midnight wins** over the music box: a song chosen then is remembered and plays when it is over.
  Midnight plays in the dress of the song it came from.
- **A turn back** plays the backwards sting of the last song played, `sback0` to `sback2`.
- **Seven have no event**: a flipper's key down (which of the two on a key: the one in the view),
  up, the first launch, the winding every 16 steps, a joint of the rail every 24 units.

`tests/flipper/ffs5.py` holds the guest's sequencer to `emusic.py`'s `ESeq`, both arms; `ffs3.py`
what the engine asks of it at every frame to the rule.

### 115.3 Scores, letters, the game's end

The engine's own (95): the three best, the letters given with the flippers or typed, the settings
file. ESCAPEMENT has no bonus, so nothing is counted out; GAME OVER's clip plays, then the letters,
then its pages. `ffhs.py --esc`, `ffe18.py --esc`.

### 115.4 Attract

`esc/ATTRACT.md`: Event Horizon's rule and engine over 640 lines, and each leg of the pan an
hour of the night's work, from seven to twelve. The model's own state is dressed up (as 64.7), so
the hands, the owl and the job lamps need nothing. The lamps are the show's (a job's bulb lit whole): `ffz_lamps` packs
`[ffzq_lit]` while `[ffe_attr]` is not 0. A game waits 12 images at least, and the state is a new
game's as the view leaves. The pan never holds for the palette: it is in the gap twelve images.

### 115.5 Measured

Late images of 768 in the replayed game, everything on, and a flip with the ball on it (99), late frames of 144
and the game's clock in the mean and at worst:

| half refresh | VGA | CGA | Hercules | 86Box, XT, OTI-067 |
|---|---|---|---|---|
| ESCAPEMENT, `ffs2.py --late` | 1 to 2 | 3 to 5 | 7 to 9 | 2 |
| ...by `--frames`, as 114.7 counts | 1 | 3 | 10 | - |
| ...with no page held back (`FV_DHOLD` 0) | - | 3 | 4; 5 | - |
| 640K, by `--frames` | 8 | 1 | 0 to 2 | - |
| a flip, `fffeel.py --table esc` | 1; 1.00, 1.00 | 14; 0.97, 0.81 | 6; 0.99, 0.90 | 0; 1.00, 1.00 |
| ...with no page held back | - | 6; 0.98, 0.85 | - | - |

**Over the bar on the CGA and the Hercules.** A page held back (115.6) is paid in one image, and where that has a flipper or
new rows too it is late: the Hercules's five more in the game, the CGA's eight more in the flips. What is left on the CGA is
not the show's: with the words dark and the sound shut its count was the same within two. The show takes 17k clocks an image of the frame's 159k there, the song 5k, and what is over is an image
with a flipper, rows and boxes at once. As first joined it was 8 and 21. Four things were changed:

- **What a picture costs is told by its size** (`FFG_BIGPIC`: 14 counts a byte). The table of costs had 640K's 12 rows of 4
  bytes; ours are up to 24 of 8.
- **A page's turn "whether there is time or not"** (86) had 33k clocks and came ten times as often as on 640K: here it is
  one thing's worth, and put off, twice at most, where the sync is nearer than that.
- **While the view moves in a hold** (a launch, time run back) `ffe_held` answers 2, so the display's part of the frame
  keeps the whole reserve.
- **A box waits for a view that moves three lines**, six images at most (114.7).

`ffs3.py`'s own game, whose keys and stages meet nearly everything the table can say, 7,771, 6,661 and 5,551 images: late 47, 49
and 43; the words over half a second behind in 1, 0 and 17 images.

| what it adds | bytes in the file | in memory |
|---|---|---|
| the pages and the clips | 22,424 | 28,918, on the VGA with the second ball's, the ring cards behind the picture |
| the bank and the songs | 6,872 | 10,301, behind the map |
| the code | 4,834 | 6,079 |
| attract; the pages of help | 130; 2,564 | 130; none until H |

Memory a launch claims at its most, KB, all of it / as `NEEDKB` counts it: VGA 371.5 / 292, CGA 386.5 / 307,
Hercules 458 / 379 (429.5 less the shell's part, which goes there if it must).

Of `ffe_tab`'s 34,816 bytes, where a table's code goes with its head, some 3,300 are left on the VGA, as
many on the others.

ESCAPE.FFT was 359 clusters of the 354 a 360KB disk has, and 439 with the package. Section 117 has how the
two came to be on one, `escap360.img`.

**The Hercules's cover, whole.** The clips lie behind the picture's second claim there, so the first is 656
lines and the cover's map, in the 64,000 bytes that a chunk and its read may be: 1,048 too many as 114.5 had it. Two lines of
seven in it are the line above again - the rail's straights - and are one byte now, `FFCV_AGAIN` for the count
of runs: 1,560 bytes less, 11,008. A cover of one or two zones never has one, so the other two tables' files were the bytes
they had been.

### 115.6 A page changes over at one go (CGA, Hercules; every table)

A new page's rows were written as time allowed, each to the glass in the image it was made in, so for 5 to 7 images the
glass had some rows of the one page and some of the other, on 640K as here. Now what is written goes into the PICTURE as
before, and is OWED to the glass until no row of the page waits; then all of it is paid at once (`ffv_posew`,
`FV_DBEGIN`, `FV_DPAGE` in `ff6845.inc`). It is held back `FV_DHOLD` images, 8, at most, and not where the view moves or a clip
plays. A clip's end is a page's beginning too.

Images with two pages on the glass, by the glass itself (one game each): the ball waiting or the game over, 0 on the CGA, 1 image in
one page of ten on the Hercules; the ball in play, 3 to 4 in the mean, 9 at worst (a moving view, or the 8 images gone).

**Nothing owed may outlive a change of the display shown.** The spans (`ffv_dsp`) are reckoned from that display's first line
(`[ffv_dbase]`): `FV_DVIS` calls `ffv_dforget`. The first version did not, and the Hercules hung after some 4,100
images of `tests/flipper/ffs3.py`'s game, at the same place each time; with the call it runs through. (The cause was read
off the code, not caught in the act.)

### 115.7 The rule of the jobs since round 7

The job she asks for pays 20,000, the others 10,000; the cuckoo 10,000 after it. At midnight every lamp of the jobs, the cups and the keys
is dark but what counts, which flashes.

## 116. ESCAPEMENT's help pages

`esc/ehelp.py`: eight pages in the form of 640K's (66.8): the keys; the night's work; the five jobs,
two pages; the rail and its levers; the cup, the latch and time turned back; midnight;
where the shots are. (The jobs' pages say that later nights want more, what a lamp half lit is, when the box takes the next ball and
that the mice come back.)

### 116.1 Where they live on the VGA

A 640-line table leaves 179 lines of the memory's 819, and a page is 200. The page is therefore as far
down as the memory goes, line 619 (`HP_PAGE`), for every table: 21 of ESCAPEMENT's own lines are under
it while help is up, and come back from the claim. (Line 600 would have cost 40. A page of 179 lines would
have been a form of its own.) Two rules, and the tool refuses a page that breaks either:

- **No picture may be of line 619 or below**, which is the page itself.
- **A page's pictures are of ONE END.** The palette is split (111), so the page names its end in the
  high four bits of its look, `LOW` 1 or `TOP` 2, and may show that end's lines and the gap's. As a
  page turns the other end's bank goes in, in two windows, the screen black; as help shuts, the bank the
  game had. The runs of the end in view begin at their first frame, which nobody can see.

Its four colours are entries of the table's own that both ends have: 0, 20, 39, 31.

A fault this found, for a cover of more than two zones (114): `fhp_mend` took the cover's block to
begin 36 bytes before the near map, and made the map again from the wrong place. `[ffv_cvb]` says where
the block is.

`tests/flipper/ffs4.py --pages` opens help from four states and holds every page, on the glass and in
the card's memory, to `sim/ffhelp.py`'s own drawing, every colour to its end's.

## 117. A packer of its own (2026-12-24)

ESCAPEMENT and the game were 405 clusters of a 360KB floppy's 354. **Every chunk of a table and every part of
`FLIPPER.O88` is packed by `tools/ffpack.py` now**, and unpacked by `ffunz.inc` in the spine: 317.
Nothing the player sees or hears has changed. `docs/plans/floppy-flipper/esc/FIT.md` has every
idea that was measured first.

### 117.1 The format

Matches and Huffman codes, a bit stream; `tools/ffpack.py`'s head has every field, and its `unpack` is the
reference. What makes it small: **an offset that is met often has a code of its own**. A painted, dithered picture's matches
have some sixty offsets (2, a line, a line and two aside), and each is 3 to 8 bits where LZ4 writes 16.
So it packs better than deflate and near LZMA: ESCAPEMENT's chunks are 324,000 bytes by LZ4, 252,000 by deflate,
219,000 by LZMA and 238,000 by this.

- No code is over 8 bits. A literal or an offset too rare for one has a way to be written whole.
- A stream ends in at least 9 bytes of the output as they are. With them it can be unpacked OVER ITSELF, its end where
  the output's is, as an LZ4 stream could (`tools/fftable.py`'s groups and `op_fetch` rest on it: `ahead`).
- A chunk that would be no smaller is stored as it is (`FFDF_PACKED` 0).

### 117.2 The parse weighs clocks

The packer knows what the unpacker takes (`CLOCKS`: a literal 122, a copy 440 and 18 a byte, ...) and what a byte costs a
launch, 640 clocks: 85 microseconds to read it and 49 for its place on the disk at the owner's 20KB a second
(102.2). It chooses the literals and copies that cost least by both. Told a copy cost 265, as first
reckoned, it made ESCAPEMENT's file 5KB smaller and a VGA's launch 1.2 s slower.

### 117.3 The unpacker

On an 8088 the bytes of an instruction are what it costs, so its loops are written for few of them (the head of
`ffunz.inc`). By MartyPC, clocks an unpacked byte: a picture's band 75 to 100, a map 53, code and words 125 to 135; LZ4's
were 55 in the mean. A chunk's tables are 60,000 to 200,000 clocks to make.

1,300 bytes of code and 1,809 of tables: the spine is 2.7KB bigger. No claim of a launch has changed.

### 117.4 What a bad disk can do to it

Bytes off a disk are hostile, and with no press of "Reload tables" a chunk is not added up, but for the
table's code, and the head before it (85.5). The rest have the unpacker. So:

- **no byte is written past the size asked for**: the loops run while four literals and the longest coded copy still fit, and
  from there on a symbol at a time, each copy held to the end. A copy over 126 bytes always is;
- **none is read past the stream**: no symbol begins past the tail's first byte, and the tail is as long as a
  symbol can be. SI is not looked at in the loops: a symbol takes four bytes of the stream at most for each it makes, so a quarter
  of what is left says how far they may run (`.near`);
- none is read from before the output's first byte;
- every symbol makes a byte or refuses, so it ends.

Bytes that are wrong and unpack are looked at where they say how much is written: the ring cards' ball has its lines in
its own head, and `ffl_sizes` refuses none, or more than a segment holds (21 and 56), before a claim is made of them.

`tests/flipper/ffunz86.py` (row `flipper-unpack`) runs it under Unicorn: every stream of the build, whole, and 1,200 damaged ones, with
a watch on every address it may not touch; `--break offset`, `end` and `source` take a check out, and it goes red.
It found four holes in the first version: codes longer than their length, a copy of no bytes, a tail longer than the stream, and
an offset from before the start.
`tests/flipper/ffhurt.py` (rows `flipper-hurt-*`) puts a wrong byte in a chunk of each kind and presses Enter: "Table damaged", in the
window, every claim given back, a band of the VGA's picture inside the bracket too. And with a bit wrong that the unpacker does
not notice, in the code, in a chunk's place in the directory, and in the CGA ball's lines.

### 117.5 Measured

Guest seconds, MartyPC, Enter to the first frame (`tests/flipper/ffload.py`, one run each; the place of a file's runs on the
disk's cylinders is worth up to half a second either way), the tree at 7f172710f by itself and with this section. ESCAPEMENT's LZ4 file
was on a 720KB disk, the others and all of now on 360KB ones.

| LZ4 / now | at once | of it reading | unpacking | ready | reading | unpacking |
|---|---|---|---|---|---|---|
| Event Horizon, VGA | 21.8 / 20.9 | 11.0 / 7.3 | 3.8 / 7.6 | 16.0 / 15.2 | 9.2 / 6.2 | 3.5 / 5.7 |
| Event Horizon, CGA | 14.5 / 15.0 | 6.8 / 5.1 | 2.0 / 5.0 | 9.0 / 9.3 | 5.0 / 3.8 | 1.7 / 3.2 |
| Event Horizon, Hercules | 18.4 / 18.0 | 8.3 / 6.0 | 2.4 / 5.8 | 12.3 / 12.6 | 6.5 / 4.8 | 2.1 / 3.9 |
| 640K, VGA | 23.4 / 22.5 | 12.0 / 8.4 | 4.1 / 8.4 | 17.4 / 16.2 | 10.0 / 6.8 | 3.8 / 6.3 |
| 640K, CGA | 13.3 / 14.3 | 6.2 / 4.9 | 1.8 / 4.7 | 7.7 / 8.4 | 4.1 / 3.5 | 1.5 / 2.7 |
| 640K, Hercules | 16.7 / 16.4 | 7.4 / 5.6 | 2.1 / 5.3 | 10.3 / 10.4 | 5.3 / 4.2 | 1.9 / 3.3 |
| ESCAPEMENT, VGA | 27.1 / 25.9 | 15.6 / 10.7 | 4.4 / 9.6 | 21.2 / 19.7 | 13.6 / 9.0 | 4.1 / 7.5 |
| ESCAPEMENT, CGA | 16.6 / 16.1 | 9.2 / 6.3 | 2.1 / 5.4 | 11.3 / 10.3 | 7.2 / 4.6 | 1.8 / 3.5 |
| ESCAPEMENT, Hercules | 21.4 / 20.8 | 10.9 / 8.3 | 2.5 / 6.4 | 15.2 / 14.8 | 8.9 / 6.6 | 2.3 / 4.5 |

A VGA reads 3 to 5 s less and unpacks 2 to 5 s longer. (At once, "now" has the game's own parts in its unpacking and LZ4 has not: the
kernel unpacked them.) Of the small cards 640K's CGA is the slowest against before, 1.0 s at once and 0.6 ready; no other loses
over half a second, and ESCAPEMENT gains on all three. The files are 66 to 83KB smaller: the owner's measure would allow 3 s and more.

**On 86Box** (`tests/flipper/ffsplit.py`; the LZ4 disk of e40578ac0 against this section with 117.8 in it; the VGA two runs, their mean, the small cards
one), two machines of 4.77 MHz: an IBM 5150 with its BIOS of 1982, as the owner's, and an IBM XT with that of 1986. The VGA is an OTI-067, whose wait
states make the copy to the card 2.2 s where MartyPC has 1.5; the unpacking is MartyPC's to a hundredth.

| Enter to the first frame, LZ4 / now | 5150, at once | 5150, ready | XT of 1986, at once | XT, ready |
|---|---|---|---|---|
| Event Horizon, VGA | 21.8 / 21.2 | 16.3 / 15.5 | 22.8 / 21.2 | 18.1 / 16.4 |
| 640K, VGA | 23.7 / 23.5 | 17.9 / 17.1 | 23.6 / 23.7 | 18.1 / 17.6 |
| ESCAPEMENT, VGA | 27.6 / 26.5 | 21.9 / 20.6 | 27.6 / 26.4 | 21.7 / 20.5 |
| Event Horizon, CGA | 13.8 / 14.7 | 9.0 / 9.3 | 13.9 / 14.6 | 8.9 / 9.3 |
| 640K, CGA | 12.8 / 14.1 | 7.8 / 7.9 | 12.7 / 14.0 | 8.7 / 8.9 |
| ESCAPEMENT, CGA | 16.3 / 16.1 | 11.0 / 10.6 | 17.2 / 15.8 | 12.1 / 10.0 |
| Event Horizon, Hercules | 17.4 / 18.0 | 11.9 / 12.5 | 18.7 / 18.9 | 13.9 / 13.4 |
| 640K, Hercules | 15.9 / 16.4 | 10.3 / 10.3 | 17.1 / 16.0 | 11.1 / 10.1 |
| ESCAPEMENT, Hercules | 20.6 / 20.6 | 15.0 / 14.6 | 21.7 / 21.6 | 15.8 / 15.6 |

| VGA, 5150: reads, unpacking, the copy to the card | LZ4, at once | now | LZ4, ready | now |
|---|---|---|---|---|
| Event Horizon | 10.2, 3.8, 2.2 | 6.9, 7.6, 2.2 | 8.8, 3.5, 2.2 | 5.8, 5.7, 2.2 |
| 640K | 11.4, 4.1, 2.2 | 8.3, 8.5, 2.2 | 9.8, 3.8, 2.2 | 6.8, 6.3, 2.2 |
| ESCAPEMENT | 15.3, 4.4, 2.2 | 10.5, 9.7, 2.2 | 13.7, 4.2, 2.2 | 9.2, 7.6, 2.2 |

On a VGA no launch is slower than by LZ4 by more than 0.1 s, and most are a second faster. On a CGA Event Horizon and 640K are 0.7 to 1.3 s
slower at once and 0.1 to 0.4 ready, on a Hercules 0.6 at the most; ESCAPEMENT is slower nowhere.

**Every byte a launch loads is what it was**: `ffload.py --save` on the one tree and `--against` on the other, three tables on
three cards, 266,045 to 487,222 bytes each.

| clusters | LZ4 | now |
|---|---|---|
| Event Horizon and the game, of 354 | 323 | 252 |
| 640K and the game | 321 | 250 |
| ESCAPEMENT and the game | 405 | 317 |
| all three and the game, of 713 | | 661 |

Memory: what a launch claims is the same to the byte on all nine. The spine is 2.7KB bigger, so 2.5KB less is free: in play on a 640KB machine 45KB at the
least (640K on a Hercules), 47.5 before. On a 512KB machine with a CGA all three tables play.

### 117.6 The build

The same bytes on every host: whole numbers throughout, and `flipper-unpack` holds the made streams' sum. It wants
numpy, as the table tools do; `flipper.o88` did not before. What is packed is kept in `build/ffpack` by its input's
sum and the packer's, so a build that changed a table's code packs that chunk alone. A clean `make flipperdisk` is
127 s on four cores where it was 71; with everything kept, 25.

The disks are section 1's: `escap360.img` is ESCAPEMENT and the game, `flip-720.img` all three tables
and the game on one 720KB floppy, 661 clusters of 713. The settings and
every table's scores are ONE file of 1,020 bytes, a cluster (95.4), whatever is on the disk.

The parts go through `os88pkg.py --part-packer` and the parts standard's `OP_UNPACKER` (SPEC.md 20.12.7.8; by `tools/ffcode.py` since 126.16). Every other
package is byte for byte what it was.

### 117.7 Offered, and not built

- The sines' quarter (102.6): 1.4KB off each file still, for 45 bytes of the spine. (Built since: 126.17.)
- One set of tables for the picture's five bands: 0.1 s of a VGA's launch, about as many bytes lost as gained.
- Unpacking where source and output are one segment without the two changes of DS: 0.1 s, for 60 bytes.

### 117.8 The disk's motor (2026-12-24)

The BIOS lets a floppy's motor turn 37 ticks after a read, 2.03 s, and unpacking a group of chunks takes longer than that now (3.8 s
between two of 640K's reads). So the motor stopped, and **the BIOS of 1986 waits a second for it at the next read**; the 640K session
met it as a launch 3 s longer. A 5150's BIOS of 1982 does not wait, nor GLaBIOS's, which MartyPC runs, so none of our
figures had it. (No emulator here models the spindle running up: a real 5150 may have lost something by it.)

While a launch unpacks a chunk the BIOS's count stands (`ff_unz`): 0040:0040 is put at 255 and then back to what it was. In time:

| XT of 1986, VGA | before the mend, at once | after | before, ready | after |
|---|---|---|---|---|
| Event Horizon | 23.6 | 21.2 | 17.3 | 16.4 |
| 640K | 26.9 | 23.7 | 21.0 | 17.6 |
| ESCAPEMENT | 27.4 | 26.4 | 21.6 | 20.5 |

- **The kernel reads that count too**: with the motor turning it takes the disk for the same one (SPEC.md 18.9.1). So it is held in a
  launch alone (`[ff_lnch]`), which asks for no disk; not while "Reload tables" unpacks what it checks, for the player is about to
  change it. And what is put back is what was left, not 37: the time that is not unpacking counts as it did.
- Not for a disk that cannot be changed (`[ff_fixed]`), nor where no motor turns (0040:003F), nor in protected mode.
- Every way out of a launch has the count as the BIOS would have it, for it is held inside one call.

`tests/flipper/ffmotor.py` (row `flipper-motor`) reads the count at each int 13h call of a launch: never 0, never over 37.

## 118. The last pass (2026-12-25)

The owner: "one final (on the current code, anyway) performance pass. Target 86Box as well so you have at
least some emulation of a 'slow vga card'. I think 640k has minor flipper issues, and a 70fps ball at
7.16mhz would be nice." Two rounds: twelve narrow parts, each made cheaper (118.1 to 118.11), then the
frame's policy (118.12 to 118.14). A subsection is its part as that agent left it; where a later one
moved a figure it says so, and the tables here are the pass's whole.

**Late frames, the ball at every refresh, 86Box, an 8088 at 7.16 MHz** (three runs or more; the flips are
six frames from the key with the ball on a flipper, the test engine's; 640K is in its dearest dress, every
card fitted and Turbo on):

| | before | after round one | after round two |
|---|---|---|---|
| Event Horizon's flips, the OTI-037C, of 144 | 11-12 | 1-2 | 0 |
| 640K's, of 192 | 58-66 | 42-49 | 0-2 |
| 640K's on a CGA, of 192 | 14 | 4-6 | 0 |
| 640K's on a Hercules, of 156 | 6 | 0 | 0 |
| the replayed games, of 744 | 2-3, 6-7 | 0-1, 3-4 | 0, 0-1 |
| the shipped engine, the ball lying on the flipper (`fffeel.py`): 640K plain / every card / Turbo, of 216 | (its ball was in the air: 118.10) | 21 / 23 / 27 | 1-2 / 4-5 / 2-5 |
| ...Turbo's clock over a flip, mean and worst | | 0.98, 0.82 | 1.00, 0.95-0.99 |

**A real 8088 at 7.16 MHz with the OTI-037C, reckoned** of MartyPC's clocks (86Box's 8088 runs this code in
0.87 to 0.91 of them: 118.1; the card's part fitted again in 118.12; no such machine was run): Event Horizon
21 of 144 before, 0 now; 640K in its dress 79 of 192 before, 1 now, on an IBM VGA's eight-bit timing too.

**What it is made of.** Round one: a struck step 15.0k clocks for 13.3k and a free one 3.3k for 2.9k
(118.4, 118.5); the VGA's compose and write 17.4k for 15.6k an image that moves the ball (118.2); the
colours, the props, the round, the sound and the ring cards' rows each some thousands (118.3, 118.6 to
118.9); the AdLib arm's register write 1,605 clocks for 793 on an 8088 (118.11, the driver). Round two:
**a frame that cannot hold two images shows one** (118.12), about one frame in a hundred of a game; 640K's
walk once a frame and its clocks owed (118.13); and the window's line at 3,300 counts on every card, so
that a 7.16 MHz 8088 is given the ball at every refresh by itself (118.14).

**The owner's own machine, 4.77 MHz, half refresh** (86Box, the OTI; `ffrate.py`'s flips): Event Horizon
10 of 144 late before, 3 after round one; 640K in its dress 63 of 192 and 51. Round two is no later there
within a run's spread (118.12). With the ball truly on the flipper the shipped engine has 1 or 2 of 216
late on 640K plain and 2 to 4 with every card, the clock 1.00; in Turbo 5 to 9, the clock 0.90 at worst.

**Found on the way, and mended**: a tap was weak and a flipper answered an image late (118.10: the check
had put the ball in the air); a display's budget that went under 0 wrote the display whole (118.6: 92.9's
"twice what it was given"); a table over its room built and would not start (118.3; the room is 35,328
now, and the build says); the upper flipper's foot stood in its old pose for a refresh as the view came
up to it (118.12).

**Not changed, and the owner's**: how a flipper FEELS. The slow rise with the ball by the pivot is the
model's own rule (118.10); prototypes of other rules are on a page of their own and none is in the game.
`FFE_STRIKE3` (118.10) is a knob, off.

### 118.1 The baseline, the cards, and what a late image is made of (`bench`)

No game code. The instruments are `tests/flipper/ffrate.py` (101.1) and `fffeel.py` (99.1); every figure is the base's,
before the round.

**The headline**, an 8088 at 7.16 MHz with the OTI-037C on 86Box, the ball at every refresh, three runs: Event
Horizon's flips 11 to 12 of 144 frames late, 640K in its dearest dress 58 to 66 of 192, 640K as a game begins 47 of
192; the replays 2 to 3 and 6 to 7 of 744. At half refresh there: none. Event Horizon's late frames are all the second
from the key; 640K's second is late in all 32 flips. A CGA at 7.16 MHz: 0 of 144 and 14 of 192; a Hercules: 0 of 102
and 6 of 156. The owner's 4.77 MHz with the OTI at half refresh: 10 of 144 and 63 of 192.

**MartyPC's `--turbo` on an XT is 14.3 MHz**, the crystal undivided: 204,294 clocks between two presents. 7.16 MHz is
its PCjr's and its Tandys'. There no image is late, so each one's whole work is seen: `ffrate.py --turbo`.

**The cards.** 86Box charges an 8-bit ISA card so many clocks for every byte the processor reads or writes in its
memory, the same in every mode, and nothing for its ports. Write / read: the IBM VGA and the ATI 18800 8 / 8, the
slowest; the OTI-037C, the OTI-067 and the PVGA1A 6 / 6; the ET4000AX, the WD90C11 and the ATI 28800 3 / 5. Late frames
at every refresh at 7.16 MHz, Event Horizon / 640K dressed: ET4000AX 7-8 / 58-63, OTI-037C 11-12 / 58-66, IBM VGA 14-18
/ 71-72.

**The card's tax is small.** By the engine's own clock at the same images on the three cards (`ffrate.py --clock`: a
stop behind `..@ffe_t_mid`'s look at the PIT; 86Box's own clock is a millisecond), an image makes 300 to 1,350 reads
and writes of video memory - a replay's image 310 to 380, a strike's 870 to 980 - and the OTI charges 2k to 8k clocks
for them of a refresh's 102k. Code that is nothing but video memory pays a half more on it (the wheel's calibration:
3,780 clocks on MartyPC, 5,286 on the OTI, 5,838 on the IBM VGA). An access saved is worth its clocks on MartyPC and 6.

**86Box's 8088 is a tenth quick.** The same replay images, 86Box worked back to no waits: 0.91 of MartyPC's clocks
with both at 4.77 MHz, 0.87 to 0.89 at 7.16 (its DRAM refresh is a fixed 4 clocks). MartyPC is the one held to a real
5150. 86Box has no clock between 4.77 and 7.16 for an 8088 and takes the next one up for a speed between two;
`ffrate.py` refuses such a name.

**An image at every refresh**, MartyPC's clocks (`ffrate.py marty-vga --turbo --anatomy`; a refresh at 7.16 MHz is
102,150; no card in them), the flips, mean / 95th / a strike's image, mean:

| | Event Horizon | 640K dressed |
|---|---|---|
| after the sync: the ball's write, the colours | 9.1k / 15.3k / 8.7k | 11.3k / 22.3k / 11.6k |
| the frame's end, the spine (the sound), the keys | 6.3k / 18.1k / 8.0k | 6.6k / 17.5k / 8.4k |
| the steps (the model's own) | 24.0k / 43.7k / 39.2k (30.5k) | 27.4k / 59.4k / 47.5k (37.5k) |
| camera, poses, rows, displays | 8.7k / 12.9k / 10.0k | 21.0k / 32.6k / 21.3k |
| compose | 18.6k / 27.1k / 22.0k | 20.6k / 34.6k / 26.6k |
| wheel | 1.0k | 1.0k |
| all but what is done in time left | 67.6k / 103.5k / 88.9k | 87.8k / 126.1k / 116.4k |

A struck step is 15k clocks on either table and an unstruck one 4k; `ffe_play` adds 8k to 9k round an image's steps.
**Event Horizon has one dear image**, the second frame's first: 104k in the mean and 116k at most, with two struck
steps, the thrown ball's write (12k for 0.8k), the flipper's sound starting (8k for 4k) and the frame's keys all in
it. **640K in its dress is over a refresh in four images running**: 105k, 120k, 122k and 104k in the mean; its `poses`
part is 13k to 21k in every image (Event Horizon's 3k to 5k) and its second image has three struck steps. The frame's
own work all falls on a frame's first image: 12k to 15k there, 0.9k in the second.

**Late frames reckoned of MartyPC's clocks.** An image presents at the first rise after its work: ceil(work / a
refresh) refreshes, and a frame is late at three. Its work elsewhere is what it did at 14.3 MHz, less what is only
done in time left, times the processor's factor, and the card's tax (0.050 accesses a clock of the ball's write and
0.022 a clock of the module's compose, times the card's clocks a byte). For 86Box's own 8088 (0.89) and the OTI it
gives 9 of 144 and 61 of 192 where 86Box had 11-12 and 58-66; 7 and 58 for the ET4000AX's 7-8 and 58-63. **For a real
8088 at 7.16 MHz with the OTI: 21 of 144 and 79 of 192**; with no waits at all 15 and 67; at 8 MHz 10 and 65; at 10 MHz
0 and 17. So 101.1's table is to be read a row down for a real machine. The images over a refresh are over by 10k in
the mean and 20k at most on Event Horizon, by 20k and 61k on 640K.

**Not built, reckoned the same way** (21 and 79 now): a frame that cannot hold two images showing one, with all its
steps, 0 and 2; the frame's own turn in its second image, 15 and 74; a sound's start kept out of a strike's image, 18
and 72; the second struck step of an image put off as the third is (99.2), 3 and 77.

`ffrate.py`: `--json FILE`, `--runs N`, `--turbo`, `--anatomy`, `--clock`. `fffeel.py --machine 8088-7.16-oti037c` is
the shipped engine on such a machine: at every refresh there Event Horizon has 1 frame of 108 late and a clock of 1.00; 640K 25 of 144 and 0.97, 0.90 at worst; with every card 34 and 0.84 at worst; in Turbo 38 and 0.77.

**Not measured**: reads apart from writes (three cards' runs spread as far as they differ); a port's cost on a real
card; any real machine. 86Box's figure for a card is its authors' for a family of chips.

### 118.2 The VGA's ball: the compose worked out once, the union's way, the owed that wait

`ffvga.asm`. No pixel changed; `tools/fftable.py`, `ffband.inc` and `ffcov.inc` are as they were, and the three
tables' files are byte for byte the same. Measured with `tests/flipper/ffvb.py`: MartyPC at 4.77 MHz, the replayed
games, an image that composes (`FFV_BALLC` and the `FFV_BALLW` after it). Clocks are floors. Accesses are counted - a
latch copy's address is one read of video memory and one write, a byte of the ball's one write - and are what a card
with wait states multiplies (the OTI-037C 6 clocks a byte by 86Box's authors, measured on no card; a real PVGA1A holds 2: 123).

**Where an image's time was.** A crawling ball at every refresh: 15.7k clocks, of which the latch copies 5.8k, the
ball's bytes 3.3k and 5.5k neither: some 260 instructions between them, most with a memory operand. 640K looked at
what is owed to the glass in every image (1.05k) for a lower flipper that waited out of the view. A flipper changing
pose under the ball: 34.1k on Event Horizon and 44.5k on 640K, the pose put under the ball once for the old box and
once for each strip of the new one.

- **The box is worked out once.** It is in registers until it is known to be one. Its place on the glass, 80 x its
  line and its address, is kept in its record with its frame, its shift and the code that copies a box of its size
  (`B_G`, `B_FR`, `B_SH`, `B_CODE`). The idle test is one compare of that place. Every other place of the image is the
  old box's and so many lines and addresses: nothing is multiplied. The end is one move of the record. The meeting and
  the union come from one pass each way: the greater first address is where they meet from, the lesser the union's.
- **The union's way for a ball that went further** (`ffv_ufar`). The other way - the new box alone, the old one's
  strips beside it (46) - is five to seven copies where the union is four or five, each with its sums: measured, 2.0k
  clocks dearer when the ball went straight and 3.1k when it went both ways. It saves the addresses the old box has
  alone and twice the union's corners. At 30 to 34 clocks an address the union is taken for as many lines more than
  the new box as the table has for its addresses more: any for none, 9 for one, 5, 3, 2, 1. It was five rows, or an
  address and a row. **And whenever a sprite's pose goes under the ball**: the union has it put in once.
  This is the one change that touches more video memory: 12 addresses more read and written an image at every
  refresh, 24 at half.
- **The owed that wait are not walked** (`ffv_dues`). A walk that finds none due and none a loose thing leaves
  `[ffv_anyo]` 2 and two words: the first line of the highest sprite that waits, less a box's lines, and less the
  view's. While the ball's boxes and the view end above them the next image's walk would find the same, and is not
  made. Whatever asks for a pose writes 1 there, as it did.
- **A pose under the ball** (`ffv_ppatch`): the store's line is the pose's first and the lines down in one multiply,
  the buffer's line by the table. It was three multiplies and two calls.
- **The cover** (`ffv_covzone`): a line's end adds a register and jumps once. The sequencer's index is not written:
  it stands at the map mask whenever a game is on. Write mode 0 is written at the compose's end only where a copy was
  the last thing done.
- **A box's copy** (`ffv_bcopy`) jumps to the code its record has. **The usual write** - one copy, no pose due - goes
  straight through `FFV_BALLW`.

| an image, mean / 95th / dearest twentieth | Event Horizon before | now | 640K before | now |
|---|---|---|---|---|
| half refresh: the compose | 15,308 / 19,766 / 22,316 | 13,934 / 18,637 / 19,872 | 14,297 / 18,075 / 22,942 | 12,456 / 17,668 / 20,312 |
| ...the write after the sync | 4,433 / 9,614 / 12,490 | 3,939 / 9,472 / 12,070 | 4,393 / 13,838 / 16,868 | 3,970 / 13,546 / 16,633 |
| every refresh: the compose | 13,994 / 18,632 / 20,506 | 12,603 / 17,085 / 18,437 | 13,405 / 16,346 / 18,959 | 11,599 / 14,258 / 16,636 |
| ...the write after the sync | 3,382 / 6,664 / 9,647 | 2,955 / 6,698 / 9,402 | 3,413 / 9,377 / 14,419 | 3,024 / 9,374 / 14,027 |
| ...video memory read and written, bytes | 223 and 390 | 235 and 403 | 209 and 374 | 217 and 382 |
| ...ports written, bytes | 23 | 20 | 21 | 18 |
| a flipper's pose under a ball gone further, compose and write | 34.1k | 28.9k | 44.5k | 36.4k |

At every refresh an image is 1.8k (Event Horizon) and 2.2k (640K) clocks less, a tenth and an eighth, and 25 and 16
accesses more: 0.1k of them back to the owner's card. The module is 38,577 bytes for 38,513. The disks' clusters are
as they were.

**The same picture** (`ffvb.py --glass`, `--same`): the table's video memory, four planes of 600 lines, after every
image's write; the same replay on the build before and on this one, at 14.3 MHz, where no image is late and the two
builds' images are the same balls. An image asked for alike on both - the ball's place, frame and flags, every box's
pose, every commit - must leave the same bytes, the displays' rows apart. Event Horizon 417 of 417 images at half
refresh and 805 of 805 at every; 640K 541 of 541 and 1,012 of 1,024 (12 with a prop's pose asked an image apart):
none differs.
`flipper-played-vga` at every refresh does not hold a change on a loaded host: six runs of the build before had one
red and nine of this one five, each the same event - the upper flipper changing pose on the view's first lines in a
long image of three refreshes (26; 13: "1 to 4 of 359 are wrong, each on a frame that missed its retrace"). Its
half-refresh half had none wrong in any.

**Tried and not kept.** The other way for every move, its copy to the buffer leaving out the addresses the ball
hides whole (36 of a roll frame's 52): by the measured costs 2k dearer than the union for 30 addresses; not built.
The lists of a flipper's change made for a dear address (`LIST_COST` 18 to 30): 15 addresses of 197 fewer in 1.5
rectangles more, 88 clocks on the OTI, three files changed; not kept. The disc's steps to the next row in registers:
33 clocks for the 170 its bytes promised - the 8088 fetches while MOVSW moves; kept.

**Left.** The ball's bytes straight onto the glass after the sync, with no compose buffer, is 43% of an image's
accesses and 3k clocks: it makes the write after the sync twice as long and four passes, and is the frame's policy.
640K's bands under the ball are still cut a call (`ffv_bpatch`): 9.8k of a strike's compose is neither copy nor ball.

### 118.3 The colours (the VGA's palette: `ffvpal.inc`, `ffvsplit.inc`, `ffk640c.inc`, `ffvga.asm`'s `FFV_PAL`)

*(The marks `..@ffv_q_*` and `..@ffk_q_*` are where a logged breakpoint goes; they are no bytes.)*

**Measured first, with the table's side.** 89.6 timed the module's verb. 640K's own `ffk_colours`, which
tells the module, was as much again: the colours were 10.2k clocks an image at half refresh (95th 20.8k), 14.7k
with every card in, 16.0k in Turbo; Event Horizon's 4.0k; ESCAPEMENT's module 10.0k. MartyPC, the replayed game,
a logged breakpoint at every label of the colours' routines.

- **A colour written is 67 clocks**, 22 a byte, not section 10's 114. The DAC's bytes were 0.7k of 640K's 10.2k.
  A group written is some 330 clocks beside its colours, a run's step some 400.
- **By the clock, so the same at every refresh**: a run's and a cycle's steps, the lamps' turn, and the DAC's
  writes (Event Horizon 55 a frame; 640K 33 at half refresh and 38 at every). At every refresh the steps are
  made in a frame's second image.
- **By the image, so double at every refresh**: looking. 640K paid 3.3k clocks an image to find nothing changed.

**The runs awake are a list** (`ffv_prlist`, `[ffv_pral]`, `[ffv_prag]`): `ffv_pruns` walked all of a table's
runs whenever one was due, 150 clocks one awake and 100 one asleep. The list is made when the wake word
changes; one awake and not due is 75 clocks (80 with 118.16's instruction, reckoned), one asleep nothing; its
end is a record kept 100 ticks behind (`[ffv_prsen]`), judged as a run is: by the sign of its time less now.
**As this was first built that was JG on the subtraction's own flags, which compares the two times**: for 100
ticks of the clock's every 65,536 the end read as a run not yet due and the walk left the list (118.16: the
freeze of 2026-12-26). A stepped group joins the queue in line. 640K 1,797 to 1,170 clocks an image; with
every card in 3,272 to 2,682; ESCAPEMENT 2,240 to 1,648.

**Event Horizon's cycles are looked at by straight code**, eight bytes a cycle, entered at the table's first
(`..@ffv_cchain`, `[ffv_cgo]`; `ffv_cdue` is one that is due): 35 clocks one that is not due, for 118. **A
window that is not a frame's first writes nothing without looking** when the last left no cycle waiting and no
lamp or mood is owed (`[ffv_idle]`, behind `[ffv_due]`; the tick clears it): 284 clocks for 926. Its colours
4,042 to 3,829 clocks an image at half refresh, 2,397 to 2,126 at every refresh.

**640K's lamps are made by parts** (`ffk_lampq`). All 74 were made whenever `ffk_lampn` saw any word of
theirs move, 8.5k clocks: for the cable's beat eight times a second, for a blink four. Now:

| | made |
|---|---|
| the start-up line (8), the cable (4) | each when its signal stands elsewhere than it did (`[ffk_lg]`) |
| what `[ffk_lit]` says, a slot's light | the lamps of the bytes that are others, against what it last said (`[ffk_litp]`, the small cards' plate, nobody's on the VGA), through `ffk_lmap`, a lamp a byte |
| the switch, Turbo's, the bar, the cone | always: six lamps, each put only when it is another |
| all of them | when a card, Turbo, the program or what SCREEN SAVER shows is another (`[ffk_csig]`), attract begins or ends, or HALT has had the five steps |

It answers what is new: `FFPL_NLAMP`, or `FFPL_NCHS` for the two lines alone, of which the module compares 14
bytes for 98. In SCREEN SAVER `ffk_dim` runs behind it as before: what was not made is as it was dimmed.
8,527 to 3,847 clocks a run on the mean; a blink or a beat alone some 2.5k.

**What every image pays is less**: the heat's quarter is worked out when the heat is another (a multiply and a
divide were 370 clocks of every image); the cards' signature is two bits a card; `ffk_lampn` takes
`[ffk_csig]` for Turbo, the program and SCREEN SAVER's; the cable's beat is one routine (`ffk_beat`).
`ffk_colours` 1,140 to 731 clocks an image.

| clocks an image, mean / 95th / dearest twentieth | half refresh, before | now | every refresh, before | now |
|---|---|---|---|---|
| Event Horizon | 4,042 / 5,408 / 5,872 | 3,829 / 5,278 / 5,795 | 2,397 / 4,832 / 5,652 | 2,126 / 4,824 / 5,477 |
| 640K | 10,152 / 20,755 / 23,228 | 8,262 / 17,307 / 19,485 | 7,146 / 18,380 / 20,803 | 5,851 / 15,528 / 17,680 |
| ...every card in | 14,699 / 26,966 / 30,954 | 12,363 / 22,794 / 27,287 | 9,738 / 23,341 / 25,514 | 8,316 / 20,142 / 22,656 |
| ...and Turbo | 15,990 / 28,890 / 31,997 | 13,763 / 24,454 / 30,395 | 10,984 / 25,230 / 28,300 | 9,345 / 20,789 / 25,031 |
| ...in SCREEN SAVER | 14,018 / 33,319 / 39,425 | 13,078 / 32,902 / 42,717 | 9,432 / 30,204 / 35,153 | 8,331 / 27,185 / 34,632 |
| ESCAPEMENT, the module | 9,974 / 20,462 / 22,270 | 9,399 / 19,644 / 21,513 | 6,667 / 15,231 / 19,003 | 6,401 / 15,474 / 19,264 |

The DAC's port writes an image are what they were: no colour is written that was not, none is left out.

**The same colours.** `tests/flipper/ffkq.py` is `ffk_lampq` as it was, in Python, on the guest's own words at
each return of the guest's: 719 runs in four replayed games (as it comes, every card in, Turbo, SCREEN SAVER),
all 74 lamps the same; red with `--break`. `ffe8.py` (each cycle's place and its DAC entry, every image),
`fffin.py`, `ffk2.py --looks`, `ffsp.py --glass 5` (290 glasses, 0 wrong) and `ffs7.py` (261, 0 wrong) hold.

**Bytes.** The VGA module 38,513 to 38,801. 640K's code 16,038 to 16,184, and its file is a cluster more
(252 of the 360KB disk's 354).

**A table that does not fit fails the build.** A table's code, its zeros and what a card reads of its head lie
in `FFE_TABSZ` bytes; a launch refuses one that does not (`FFERR_TVER`), and nothing at build time said so: 640K
had 144 bytes left on the VGA, 88 in the test tree. `tools/fftable.py` (`table_room`), which makes every
table's file, prints what each card has left and stops when one is over.

**Tried and not kept.** The lit part gated whole (a lamp is in the blink at nearly every turn: 5.4k a run for
3.8k). All made again through the by-byte path (23k in the image a card is bought in). SCREEN SAVER dimmed as
each lamp is made (286 bytes with the rest). An exact compare of the cards, a loop over them. The runs' scan
unrolled (570 bytes for a clock a run).

**Left.** SCREEN SAVER's dearest images are as they were: `ffk_dim` runs behind every run of `ffk_lampq` (8.9k)
and a touch makes all 74. `ffk_lampw`, an image before, is 4.2k a turn. Every run of 640K is stepped and written
wherever the view is. ESCAPEMENT's change of look is 36k to 46k clocks in one image. The window's budget is
48 colours at the 115 clocks a colour is not.

### 118.4 The step, a third pass

What sections 12.5 and 91 began. Nothing here changes a value of any model.

| the step, Event Horizon, VGA, CPU clocks | before | now |
|---|---|---|
| a strike in a stroke, the ball put on a flipper (64) | 15,033 | **13,340** |
| ...the least and the most | 11,473 - 20,328 | 9,947 - 18,389 |
| the script's strikes (80) | 14,188 | **12,533** |
| a ball lying on a still flipper | 9,760 | 8,954 |
| the script's steps with no event | 4,385 | 3,875 |
| a step in the open | 3,310 | **2,868** |
| every step (`ffe2.py --cost`, 5,400) | 4,143 | 3,728 |
| 640K: a strike, the ball riding a rising flipper from its pivot (34) | 14,140 | 13,049 |

Measured by a step single-stepped through the debug server, every instruction's clocks against its
address, the timer's interrupts out; the steps chosen by what the model says they meet, or the ball put
on each flipper. A frame of four strikes is 6.8k clocks shorter, an image of two 3.4k.

**Where a strike goes.** The hit 7.6k (it was 8.2k), the stroke 1.2k (1.6k), the step's own lines 2.4k
(2.6k), the move 0.9k, the ball's cell again 0.6k, the limit 0.5k, the rules' tests 0.1k (0.6k). The
hit's multiplies are 19.7 a strike step and 2,900 clocks; section 103's six thousand had the lines
round them in it. A strike step asks the hit 1.39 times: near the tips the other lower flipper's box has
the ball too. Nothing is asked twice.

- **A ball inside a flipper's band and at no end of it is in its box** (`ffp_flipper_hiti`). The
  band's ends are the box's corners' whole units, so a whole unit over the first and under the last is
  past both edges: the box's four compares with memory are not made. The callers' four band compares
  tell an end by one more jump each; at an end `ffp_flipper_hitb` asks the box as before. 183 clocks a
  test. One export more.
- **The hit keeps less in memory**: the flipper's index on the stack round the rotations, no `[ffp_wv]`,
  rx stored only on a hit; `256 + E_FLIP` and each flipper's `dir x K_W` made once at a launch; the
  grip's limit and mask constants in its lines; the strike's event written in line. What a strike
  seldom takes is a short jump from its lines: a conditional jump made long is 16 clocks, a short one
  not taken 4, and a strike passed 18.
- **`r14` adds nothing first**: `(v + 8192) >> 14` is `(v >> 14)` and v's bit 13, which a third shift
  puts in the carry. A byte less in every one.
- **A stroke falls through `ffp_flippers_move`**: up, short of its end and of its rate's end, with one
  jump taken, the loop's. `W_SOFT`, `ACC_UP2`, `W_UP` and the flippers' count are constants in the lines,
  written at a launch; the key's bit is the flipper's own byte. 1,593 -> 1,225 clocks a stroke's step
  on Event Horizon, 1,750 -> 1,343 on 640K.
- **`FP_MFAST` leaves the ball's line in BP and the regions' cell in AX**: the step's next tests read
  neither back.
- **Event Horizon's usual step is one run of lines.** `ffp_step` falls into the ball's step and that
  into the rules' three tests and the return; one call in it, the move. One test of `[ffp_rc]` says
  the floor and no force. `[ffp_vdirty]` is 0 when a step begins - whoever raises it has `.cl` after
  it, which puts it down - and `[ffp_clean]` is the move's, so the usual step writes neither and reads
  neither. The flippers' lines and the moon's are constants, and in a step with a side known the
  flippers' bands too. What a step seldom does is behind the ball's step (`ffx_step2`).
- **640K and ESCAPEMENT** (`ffstep.inc`): the same entry for a ball inside a band; the line from
  `FP_MFAST`; and after a strike the regions' cell that is the one it was in is not looked up.

**Bytes**: the engine 80 more; Event Horizon's code 360, 640K's 78, ESCAPEMENT's 78. `event360.img` two
clusters.

**How it was held.** `ffe2.py vga`: 61,300 steps, every value and event, once a set. `ffk2.py vga`:
60,000. `ffs2.py vga`. The guest against `ffsim` from 2,700 random balls at the flippers - any speed to
past the limit, flippers part way, a cap or none, keys changing, a tilt - eight steps each, every word
of the model's state (it caught a side left unset by a macro's missing brackets). 640K's pocket, a ball
at rest by each flipper's pivot with the key let go and pressed, 3,320 steps against `ksim`.

**Not kept.** The wv product put off until u is known to be on the flipper: 0.06 of a strike step's
tests would skip it. Three multiplies for the rotation: `rx + ry` does not fit a word in the box's
corners. A pre-shifted operand for `r14`: the depth and j have no bound that fits.

**Proposals** (none is made): a lying ball's step remembered - cradled, the model's state runs in a
cycle of 3 to 8 steps (41 on one flipper) and a step there is 9k to 12.5k clocks for nothing new; a
flipper's box that stops short of the other's tip (0.39 tests a strike step); the stroke's capped rate
(a ball at a pivot makes the mid-left flipper's rise 67 steps for 13: the owner's slow flip).

### 118.5 640K's own step and rules

`ffk640.inc`, `ffk640r.inc`. No value of the model changes: `ffk2.py vga` holds 60,000 steps after each change
set, and `ffstage.py vga --table k640` its 296 states.

**Where a strike's step goes.** MartyPC, the VGA's rate, the ball put on each flipper and the key held: 15.4k
clocks, of which the band's test and the hit are 8.7k, the flippers' own move 2.0k (two a key), the move 1.0k,
what follows the hit 1.5k to 2.4k (the ball's cell, its region, the limit) - all the shared step's - and 640K's
own lines 1.5k: the step's counters, the forces, the rules. Of a free step's 3.9k its own lines are 1.6k.

- **The usual speed by two sizes added.** One compare says a speed has no drag to lose, is in the limit and
  moves whole. It wants the measure - the greater size and 3/8 of the lesser - and the two sizes added are
  never under that: 96 steps of 100 are answered with no measure made. When the sum is over (a ball just struck)
  the measure is made from the same two sizes. Nothing on 640K reads `[ffp_m]`, and it is not written.
- **The step is one piece.** `ffp_step` falls into the ball's step, which leaves for the rules by a jump, and the
  rules end the step. With the ball still loose the rules do not look at the state (`ffp_rules.play`): three
  places take the ball - the drain, the drive, the bus - and they go to `.held`. What a step does seldom is
  `ffk_stepc`, in front of the step.
- **Four words at once.** The nudge's rest, the captive ball's height and speed and the bank's refill are OR-ed
  and asked once; 8 steps of 100 have one at work and ask each.
- **The rules' clocks** are each a word in a register and a jump not taken. (Until 118.13: three of the four are owed since, and settled when one ends.) The keys are read once, for Turbo's
  key and for the next step. Turbo's heat is asked before the bar's. A strike's lone event is told from a
  register.
- **The region** is written when it changes. A chip of the bank is asked in line.
- **What an event does is short.** The points are a call (`ffk_add`); an event's code finds its lines by a byte a
  code (`ffk_ri`) into the eighteen there are (`ffk_rj`); an event with no argument is one load (`FFK_EMIT`).

| clocks a step, before / now (the same steps) | free flight | a flipper struck |
|---|---|---|
| `ktrace.py`'s script | 3,937 / 3,576 | 14,754 / 14,352 |
| ...every card, Turbo | 4,434 / 3,999 | 12,009 / 11,545 |
| the ball put on a flipper | 6,283 / 5,948 | 15,456 / 15,091 |
| ...every card, Turbo | 6,526 / 6,121 | 15,505 / 15,067 |

The parts, a free step and with Turbo: the counters 369 / 268; the forces 484 / 352; the rules 437 / 325, and
665 / 492. An image of Turbo's five strikes is 2,200 clocks less.

**Bytes**: 640K's code 16,038 to 15,934. The step and the rules' usual way are 102 more; what an event does is
206 less. The file and its disk are as they were (176,128 bytes; 251 clusters).

**The instrument** leaves out a step the timer's interrupt falls in (2,900 clocks, 18 a second: 150 clocks a
step of noise in fifty strikes) and compares the same steps of both builds.

**Not kept**: the play clocks OR-ed into one test (120 clocks more whenever one runs, and with Turbo one does);
an event's lines by a list searched (1,000 clocks an event that has none).

**The slow rise of the owner's video is the model's**: a ball at the pivot caps the stroke at `CAP0`, and a
capped stroke's rate is held to `WCAP_MIN`, 4/1024 of a turn a step: 67 steps, 0.48 s, on the upper flipper's
swing of 268; 41 on the bottom pair's. The guest has the same 67, at 10.7k clocks in the mean.

**The pocket (O1) on this branch** (`prof.py --pocket`, the rise's steps on the upper, a bottom and the middle
flipper, base -> head): a strike 12,892 -> 12,500 clocks, a step with the ball in the box and not touched
6,953 -> 6,578, all the rise's steps 10,670 -> 10,356 (every card and Turbo 10,901 -> 10,390). The rise is 67
steps on both, as the model's.

### 118.6 The frame round the model (`ffeng.asm`, the spine's keys, `ffdmd.inc`, `ffvdisp.inc`)

`tests/flipper/ffround.py` is 92.1's instrument with more marks: every local label of the frame's own
routines, each verb's door in the video module and the spine's frame are logged breakpoints, and the
clocks between each two that follow one another are summed a frame and put down to whose they are. A
bench, no row. THE ROUND is what the engine and the spine pay that is not a step, the module, a table's own
hook, the sound or a wait. The replayed games of 92.1, 768 frames, MartyPC, one run each; the VGA's are
floors. A frame with a ball on the move and no flipper struck, median:

| the round a frame, clocks, before / now | half refresh | every refresh |
|---|---|---|
| Event Horizon, VGA | 26.0k / 23.9k | 40.4k / 36.5k |
| 640K, VGA | 34.6k / 32.5k | 39.1k / 36.2k |
| Event Horizon, CGA | 26.7k / 24.8k | 42.4k / 40.3k |
| ...Hercules | 27.6k / 25.7k | 41.0k / 38.5k |

An image at every refresh pays 18k to 20k of its 68k.

- **Keys.** The kernel's map changes in int 09h alone, and that is the game's while it runs (100).
  `ff_key9` says a key went down or came up; a frame that none came before asks nothing - no
  `OSAPI_KEY_MAP`, no int 16h, no look at help's mask - and the engine's copy stands. The map is read in the
  frame of a key's interrupt and the one after: the first's copy has a typed key or a tapped Shift in it
  for that frame alone. 2,150 clocks a frame are 550. In protected mode (27) every frame reads. It is asked
  behind `ff_place`, 440 clocks from the frame's top, where the map used to be copied (118.15).
- **The flippers' places** are compared with the last poses' as one run of words: 425 clocks an image
  are 250.
- **The last image's ball** was kept twice, by `ffe_queue` and by `ffe_dlate`, five words exchanged an
  image. It is `ffe_dlate`'s copy alone, made at the image's end; the queue reads it when something is
  due, the late pass before it is made. 400 clocks an image.
- **A ball's box by a display** (`ffe_dbox`) is looked for when `FFV_DLATE` is to be called, not at the
  pass's door: at every refresh most passes have rows waiting and no time. 2,900 clocks a frame are 1,750
  there.
- **`FFV_DSHOW` with nothing owed** (the VGA) asks neither for the ball's box nor the writer, and
  `ffv_dpick` with the view where the last call had it, a display pointed at and the other owing nothing
  makes no choice again: 1,740 clocks a frame are 800.
- `ffe_palt` and `ffe_period` keep a refresh in a register, and a frame's second image has its answer
  at once.

**A budget under 0** (92.9's call that took twice what it was given). `FD_WROWS`, the VGA's writer of the
other display, ends a call at a row that does not fit - with the budget already taken below 0 for it, and
that went to `[fd_bl]` as what was left. `ffv_dlate` writes the other display first when the view is
nearly at it and gives the display shown `[fd_bl]`: 65,000 units. Every row it owed went, 17 of them and
48k clocks in a pass the clock had given 18k; the sync went by, the pass had the next refresh too (87.1)
and the frame was late. One of Event Horizon's three late frames of 768 at half refresh and two of 640K's
four were this. What is left is now what was left before that row.

Late frames of 768, before / now: Event Horizon's VGA 3 / 2 at half refresh and 63 / 48 at every; 640K's
4 / 3 and 140 to 163 / 102; the CGA 0 / 0 and 113 / 87; the Hercules 0 / 0 and 117 / 111. At every refresh
two runs of one build are 20 apart.

| bytes | before | now |
|---|---|---|
| the engine (with a table's room as it was) | 58,368 | 58,352 |
| the spine | 18,506 | 18,534 |
| the VGA's module, the CGA's, the Hercules's | 38,513, 41,728, 50,192 | 38,545, 41,744, 50,224 |

The test engine's batch is 40 steps (`FFE_TBATCH`; `ffe2.py`, `ffk2.py`): 832 bytes of its log, for the
round's growth. It is 63,712 of 65,024.

**Not changed, with what each is** (an image, Event Horizon's VGA): `ffe_play`'s lines round its steps
3,750 and 955 between two; the place, the pole and the frame 2,970; the camera 520 standing and 2,750
stepping; Event Horizon's quiet walk 2,030, its hash 1,140 of that; what an image needs after its steps
680; round the compose 665 and the present 940. A frame: the display's look 4,300, the engine's keys 880,
the period, the frame's end and the way out to the sound 2,000. A late pass given less than any group takes still pays 5k to 8k to
find that out on the VGA, which `FFE_DLMARG` covers.

**Held by**: `fftap.py`, `ffe6.py`, `ffe10.py --first`, `ffkeyat.py` (keys; the last since 118.15); `ffe9.py` on all three cards and
`ffk2.py --displays` (the displays); `ffe2.py --played` on the VGA and the CGA, `ffk2.py --played`,
`ffe12.py --every` (the picture, the poses, the queue).

### 118.7 What moves and shows on 640K: the walk's own cost

`ffk640v.inc`, `ffk640w.inc`, `ffpages.inc`, `ffloose.inc`'s `ffv_lstale`. No pixel changed. Measured on MartyPC by
logged breakpoints: the test engine's replayed game, 768 images, 4.77 MHz; and 16 flips with every card fitted and
Turbo on, the ball at every refresh.

**What the walk cost with nothing to do.** `ffe_props` less the colours was 5,188 clocks an image on the VGA, 7,617 on
the CGA, 8,488 on the Hercules. 3.3k of it was paid in every image: the clock 705, the chips 189, the boxes 602, the
captive ball 336, the turn's choice 908, the queue 306. A loose walk with nothing to tell was 2,947, every second or
third image. A lamp turn with nothing new was 1,950 (2,900 on the small cards), and one that made the lamps again
7,300 (12,400): `ffk_lampv` is 5,400 clocks.

- **The lamps' signature has the heat's cells**, 0 to 7, as `ffk_lampv` reads it. It had the heat's high byte, which
  is another some ten times a second while Turbo is in or cools: 51 lamp turns of 78 made every lamp again, and the
  VGA's other 74 after them. Now 21 of 79.
- **When the slow blink alone has turned, its four lamps are written**: the wanted slot's arrow, the program that runs,
  the drive's two arrows, EXTRA. It turns four times a second and all 53 were made again for them. The quick blink must
  be 0 and asleep; awake, it is 1 as the slow one turns, and all are made. `[ffk_ssig]` is the signature of what the
  lamps read but the blinks, `[ffk_bw]` the blinks as `[ffk_lit]` has them, and `[ffk_lsig]`, which the colours read,
  counts the times `[ffk_lit]` may be other. Lamp turns that made every lamp: 112 of 276 to 53 of 275 on the VGA, 115 of
  296 to 25 of 297 on the CGA, 140 to 43 of 269 on the Hercules.
- **The cards' levels are in the signature whole**, two bits each. Two words a bit apart were XORed twice.
- **The captive ball that was never told keeps its line** (`[ffk_pcs]`; 0FFh: none kept). Its place was worked out in
  every image until the view came near: 1,465 clocks, now 300.
- **A card, a part and a chip away and told so are not asked.** Then the bug alone is, and the turn is its own if it
  is told. The walk asks each list for its pose itself. 2,947 to 1,268.
- **The turn's choice does not read the clock** when the image is full already and may still wait: late or not, it
  waits. 560 clocks.
- `[ffe_wcn]` and `[ffe_btog]` are not cleared in 640K's walk: `ffe_queue` clears the one and nothing of 640K's reads the
  other.
- **A message is three bytes behind a call** (`ffkw_sayd`): its page, its rank, its half seconds.
- **A cell by neither display's lines** is out of `ffv_lstale` after its lines are known (105.8): 1,600 clocks behind
  the sync to 540.
- **The look at a page that stands** (86) read the clock twice in a dozen counts. Once now: 5,950 clocks a look to 5,400.

**At every refresh an image is half the time.** The images a full one may put the lamps' or a loose thing's turn off,
`FFK_WAITS` and `FFK_LWAITS`, are twice as many there, 4 and 24, and a VGA image is late for a cell at half a refresh. (Until 118.13: the walk is once a frame at every refresh since, and the waits are counted in walks.)
A flip is four or five images at every refresh and the turn was put off for two: of 16 flips, 4 or 5 had a loose thing's
cell made in an image with a flipper to draw; now 2. The time is as at half refresh. `FFK_CWAITS` is as it was.

| `ffe_props` less the colours, clocks an image: mean / dearest twentieth | before | now |
|---|---|---|
| VGA, half refresh; every refresh | 5,188 / 25,364; 4,154 / 16,640 | 4,173 / 22,898; 3,222 / 15,078 |
| CGA | 7,617 / 25,036; 6,397 / 22,242 | 6,127 / 23,645; 5,126 / 21,150 |
| Hercules | 8,488 / 32,902; 6,724 / 27,826 | 7,376 / 30,735; 5,530 / 26,832 |
| the VGA's lamps, in the colours' call | 1,486; 720 | 1,131; 540 |
| Turbo, every card, the flips: the colours' call | 10,128 | 8,073 |

**A loose thing's cell is as it was**: 21.4k clocks on the VGA (the bug 22k, a ball 16k), 14.3k on the CGA, 19.7k on
the Hercules, and 5k to 9k behind the sync. 5k of the VGA's is bookkeeping in nine routines; the rest is copies, some
1,700 reads and writes of video memory a bug's move. A cell whose thing stands in its old box, which would need no
second copy of the plate, was looked for and never met.

**What it takes.** 640K's code 16,038 to 16,118 bytes (576 of its room left on the VGA after 118's 512 more); ESCAPEMENT's 2 more; the VGA's module 32. `640K.FFT` is a cluster longer on its 360KB disk (252 of 354)
and on the 720KB one. `ffdup.txt`: `ffk640c.inc` and `ffk640v.inc` share no run.

**Held to**: `flipper-k640-played-*` (0 wrong of 1,199 images a card), `-looks-vga`, `-chips-vga`, `-captive-*`,
`-corner-vga`, `-displays-vga`, `-attract-cga`, `-every-refresh-cga`.

**Left**: the cell is made before the compose, whatever the image has, and the captive ball's in every image it moves,
a flipper at work or not: 12 of 21 of its cells in the flips were made in an image with a flipper to draw.

*(Sentences edited in place on the branch: 81, "for two images at most; four at every refresh, the same time (118.7)";
103, "At every refresh: half a refresh old, and 24 (118.7)".)*

### 118.8 The sound (`ffsnd.inc`)

`fs_frame` is stepped by the clock, a sub-tick for every 21,845 PIT counts, and called once a frame of two
refreshes at either ball rate: 1.56 sub-ticks a call, more when a frame is late. Its whole cost falls in the
first image of the next frame. Measured on MartyPC by marks at the spine's lines round the sound (`fs_sfx`,
`ff_music`, `fs_frame`) and at the sequencer's labels: the machine with no card for the speaker, the XT with an
AdLib for the chip. MartyPC's chip passes for an OPL3, whose register writes wait 2 and 4 status reads; a real
OPL2's wait 6 and 35. Every AdLib figure here is a floor but the ones that say "an OPL2's counts", taken with
the driver's flag cleared in the guest.

**Where it went**, clocks a frame, the speaker in Event Horizon's replay: the kernel's tone call 600 (1,665 a
call, 0.36 calls), the fold 520, a tone's Hz 180, the frame's fixed part 1,150, the sub-ticks with nothing to
do 900 (490 each), a row's reads and keys 1,250, pitches that move 300. On the AdLib the driver's batch is the
largest part: 947 clocks a register on MartyPC's chip, 2,054 with an OPL2's counts, 4.4 registers a batch in
640K's flips.

**No register is written that the chip holds.** The model's Chip run with the chip's registers kept: 0 of
2,646 in the music alone, 24 of 2,124 in play (patch bytes two instruments share). B0h, a key down or up, is
70 to 80% of all writes. So the pass is the sequencer's own clocks:

- **The usual sub-tick is made in `fs_steps`.** The row a sub-tick older; `fs_mtick` is called only for a
  row, a key that goes up (`.offs`) or a pitch that moves (`.dyn`). 490 clocks to 340.
- **`fs_vpitch` is in `fs_mtick`'s loop**, the loop's mask in CL, the clamp by the pitch's high byte (a macro's
  pitch has no fraction). 580 clocks a voice a sub-tick to 420. Only the speaker moves pitches by macro.
- **`fs_clamp`'s usual pitch takes no jump**; `fs_fx1`'s slide has it in line.
- **`fs_fm` serves the effect first, and not when it is as the chip has it.** Every sub-tick of an effect owes
  the chip a look, and in two frames of five the look finds the segment last served (`FSV_HSEG`, a copy of
  `FSF_SEGN`), the same pitch, the key down, no new strike: `fs_fmv` worked its level and its pitch out to
  write nothing, 900 clocks. Now 200. The serving stops when no voice is left.
- **`fs_frame` spends AX, BX, CX, DX, SI and DI.** Its two callers load them afresh. `fs_run` is its tail.

| clocks a frame, mean / 95th / worst | before | now |
|---|---|---|
| the probe's play script, speaker (`fs_frame` alone, the same calls) | 4,110 / 11,899 / 17,858 | 3,817 / 11,521 / 17,282 |
| ...AdLib | 6,829 / 22,017 / 29,239 | 6,427 / 21,564 / 31,152 |
| Event Horizon's replay, speaker | 5,124 / 13,509 / 15,946 | 4,681 / 12,848 / 14,679 |
| ...AdLib | 8,714 / 24,297 / 29,820 | 8,535 / 24,345 / 28,849 |
| Event Horizon's flips at every refresh, speaker | 7,046 / 14,781 / 18,063 | 6,691 / 13,386 / 16,232 |
| ...AdLib | 14,786 / 26,730 / 30,273 | 13,452 / 25,066 / 31,402 |
| ...AdLib, an OPL2's counts | 18,866 / 32,425 / 36,195 | 17,809 / 33,155 / 38,156 |
| 640K's flips, every card, speaker | 9,045 / 16,292 / 19,799 | 7,857 / 16,581 / 18,666 |
| ...AdLib | 16,460 / 28,545 / 29,423 | 15,900 / 28,614 / 31,566 |

The mean is 6 to 7% less by the same calls. The dearest frames are as they were: a row that keys three to six
voices in a frame of two sub-ticks, with a tone call or a full batch, and the tick. The spine is 128 bytes
more (18,630); no cluster.

**Held to**: `ffp4.py --do pause,switch` and `ffk3.py` (rows `flipper-k640-music-fm`, `-spk`): the clock, the
order row, every voice, the effect, the speaker's tone, the chip's shadows and what is owed, at every frame
looked at, on both arms. No difference.

**Not built**, by the model's own count: a shadow of a channel's patch (24 registers of 2,124, one large batch
of 29); a table of the last pitches' Hz and F-numbers (found again in half to four fifths, 60 to 80 clocks a
frame).

**What is left is not the sequencer's.** A frame's sound is in one image of its two: up to 15k on the speaker,
30k on the AdLib, 36k with an OPL2's counts, of an image's 102k at 7.16 MHz. Its sub-ticks and its output can
be made behind one image each with nothing heard changed (12k, 18k and 22k then); that is the frame's to call.
An OPL2 register write is 1,107 clocks dearer on an 8088 than its chip needs (SPEC.md 34.12.1's counts are a
fast CPU's): 4.2k a frame in the flips. The kernel's tone call is 1,665.

### 118.9 The ring cards: rows beside the view are mended, and the picture is left behind for the ball too (2026-12-25)

`ff6845.inc`. 640K's flips on a 4.77 MHz Hercules had 18 to 21 late frames of 144 and the clock 0.78
at the worst (99.3). Every part of every frame of those flips was timed by stops inside the module.
The worst is the ball lying on the right flipper: the right Shift moves the middle flipper too, whose
box (lines 564 to 640) lies across the view's top edge there.

**A sprite told is not cut from the rows held.** Section 90.1 cut the rows the ring holds beside the
view when a sprite in them was told (`ffv_gowes`): every pose of the middle flipper cut the six rows
above the view, the chase began with none (7 rows, 53k clocks, in its first image), and rows written
ahead in a late frame's wait were cut by the next pose. Now:

- `FFV_POSE` puts the sprite down as owed and told (`[ffv_gowe]` 2, `ffv_gowed`) and cuts nothing: the
  view it is paid in is not known yet.
- `FFV_ROWS` sees to it once the view is known (`ffv_leave`, every image now; `ffv_side`). Its lines in
  the view are the payment's. Its lines in rows that are on no glass, now or in the next view, are
  **mended**: written to the ring from the store as the payment writes them (`ffv_mend`: `ffv_glass`
  with those lines for its window, the glass's pose kept). Only a sprite whose box meets no other's;
  not above a view that goes down nor below one that goes up; else it is cut as before.
- **Under a view that stands the mend waits** (`ffv_ds`, `ffv_dh`: three sprites and the pose their
  rows show). `ffv_ahead` mends one before anything else, when the frame has its price; `ffv_leave`
  mends them all when the view moves, three at once at most. So the images of a stroke pay nothing.
  Mended at once (the first build) the right flipper's stroke was dearer at every refresh: on a
  7.16 MHz Hercules flipper 1 had 6 late frames of 48 for the base's 3.
- **Rows that have waited show an older pose than the glass.** The payment goes from the glass's pose,
  so all of them that are off the glass are mended, those the view is about to gain too.
- A sprite told after `FFV_ROWS` (the wheel's, a promotion) is cut at its payment, as it was at its
  telling. One told again after it was seen to is cut at once.

**The ball's boxes do not bring the picture up to date** for a sprite whose box meets no other's.
`ffv_fill` lays what the box has of such a sprite over it from the store (`ffv_sover`): the store's pose
is the plate with the sprite on it. A flipper under the ball changes pose in every image of its
stroke, and each was 12k to 15k clocks of picture for a box of 200 bytes; the overlay is 3k to 6k. The
picture is mended by rows that read it or in spare time (19.3). For the rest `FFV_BALLC` asks
`ffv_fresh` as before, now by the boxes' bytes across as well as their lines: the middle flipper is 14
bytes at the right edge, and a ball going up past it at mid-table paid 13k to 16k an image for it.

**Smaller things.** A loose thing is looked for by its lines (`ffv_lany`, off `[ffv_ll2]`) before
`ffv_lmeets` walks every slot (2k to 3.6k a flipper told) and before `ffv_lrow` is asked row by row
(0.4k a row); a row ahead is priced with a loose thing's cell only when one lies on it, where 640K's
bug made every row dear. `ffv_bands` keeps where a band goes from band to band and writes a whole band
that is clear of the ring's end by its rows, with no call: 1.0k clocks a band of the 1.6k it had beside
its bytes (a flipper's change on the glass 16.3k to 19.7k before, 14.3k to 17.6k now).

**A byte of video memory**, timed by code put into the stopped guest: `rep movsw` from RAM 19.1 clocks
on the Hercules and 18.1 on the CGA, 12.9 to RAM; `rep stosw` 14.5 and 13.5. A Hercules row is 7.0k
clocks where its bytes are 6.5k: rows are not to be had cheaper.

| | before | now |
|---|---|---|
| 640K's flips, 4.77 MHz Hercules (`fffeel.py`, MartyPC): late of 144, three runs | 19, 18, 18 (21 in a fourth) | 10, 10, 6 |
| ...the clock at the worst | 0.78 to 0.81 | 0.94 to 0.97 |
| ...the CGA | 15, 11, 13 | 9, 10, 9 |
| 640K played by keys, Hercules, late of 1,200 (`flipper-k640-played-herc`) | 5 (99.3) | 1 |
| 640K in its dearest dress at every refresh, 8088 at 7.16 MHz (86Box): the Hercules, late of 156 | 6, 7, 7 | 0, 0, 1, 1 |
| ...the CGA, late of 192 | 15, 15, 14 | 8, 9, 8, 8 |
| Event Horizon there, either card, and both tables at half refresh | 0 | 0 |

So a 7.16 MHz 8088 with a Hercules holds the bar of 101.1 (one frame in fifty of a flip) at every
refresh; with a CGA it does not yet (8 of 192, the bar 4). The lines of 101.2 are not moved here.

**Checked** by a script that is not in the tree (`ringchk.py`): at every image's end of the played
games, every row the ring holds, in the view and beside it, against the guest's own picture with every
sprite in the pose asked for (rows that wait: the pose they are said to show). 600 images a run, 54,000
rows on the Hercules, 7,000 of them beside the view. The base: no wrong byte. The mend's write taken
out: 33,151 wrong bytes. The first build of the waiting mend failed it (70 to 374 wrong bytes a game:
rows that had waited and came into the view) and was mended. With the fine scroll on: none.

`ffcga` is 42,784 bytes (41,728), `ffherc` 51,312 (50,192). A cluster more on each disk.

**Left.** A chase on a 4.77 MHz Hercules is 7 rows an image, 46k to 53k of a frame's 188k, and the ring
has room for 6 ahead: the flips' late frames that are left (6 to 10 of 144) are those images, late by a
few thousand clocks. A flipper's payment is 14k to 18k for bytes that cost 7k. Once, in one run of 26
of the last build, a played game at half refresh had one image with 38,263 wrong pixels, the ring
right at its end; it has not come back and its cause is not known. `flipper-played-herc` at every
refresh (105.6) was not taken on.

In `docs/plans/FLOPPY-FLIPPER-NEXT.md` section 3 the second fault's figures become: "9 or so of 144
frames late, the clock 0.94 at the worst (118.9): the chase's rows" (not edited in the branch: the plan
is the lead's).

### 118.10 A flip with the ball ON the flipper

**The check had the ball in the air.** `fffeel.py` put the ball its radius over the flipper's face twice: `rb` and
`rt` have the radius in them. Gravity is 4/256 a step, so its lying, rolling and near-the-tip balls were 3 to 7
units up when the key came, and 99's and 103's figures are of a flipper meeting a falling ball: one to four
steps with a strike. A ball on the flipper is struck in every step until it leaves, 6 to 13. `fffeel.py` now puts
it there, and has a fifth place, CRADLED: the ball held on the raised flipper until it lies, let down, flipped
again. `tests/flipper/ffswing.py` is new: the model is played from the state the key found, once with the steps
and keys the guest had and once with each image's own steps, and the two are read beside each other.

**An owed step has the keys it was owed with** (`ffe_play`, `[ffe_okeys]`). A step put off was taken with the
next image's keys. A Shift seen in one image is four steps of the key; its image took two or three and the rest
ran with the key up. Two bits a step are kept, the oldest lowest; an owed step has them and the keys of the image
that takes it, so a key that goes down is still answered at once. MartyPC, VGA, 640K, the ball's speed after the
last strike against the model's with no step owed, before / now:

| the key down for | left | right | upper | middle | least |
|---|---|---|---|---|---|
| one image | 77 / 100% | 77 / 100 | 74 / 100 | 53 / 100 | 43 / 100 |
| two | 100 / 100 | 99 / 100 | 93 / 98 | 100 / 100 | 80 / 90 |
| three | 97 / 100 | 97 / 100 | 101 / 100 | 98 / 99 | 89 / 96 |
| held | 100 / 100 | | | | 100 / 100 |

Event Horizon: one image 68% at least, now 100. The guest's every word is the model's in every image of every
flip, two taps and both Shifts among them.

**The image a key goes down in has three steps** (`[ffe_smin]`). It had two whatever they took (99.2). Two steps
are 15/1024 of a turn and the first pose begins at 16, 19 and 27 (the bottom, middle and upper flipper): with
the ball lying on it the key's image showed nothing, in 2 or 3 flips of 20. Now none. Late frames are as they
were, 2 or 3 of 216.

**The answer** (the ball lying on the flipper, the key at eight places of a frame, to the present that shows the
flipper moved; MartyPC): 2.0 refreshes for a key down as the map is read to 3.8 for one just after it; in the
mean 2.9 on the VGA, 2.8 to 3.4 on the CGA and the Hercules. The same on every flipper and on Event Horizon.

**What is left: the swing is seen slow.** 99.2 puts steps off for the next image, "whose steps are the cheap
ones: the ball has left". With the ball on the flipper it has not. A strike step is 18k to 21k clocks and an
image has 75k beside its steps: two refreshes hold three. Steps an image `3 2 2 4 7 6`. A held flipper shows its
last pose, refreshes from the key, the guest / the model played by time:

| refreshes | bottom flippers | upper | middle |
|---|---|---|---|
| the model, by time | 4 | 6 | 6 |
| 640K, MartyPC VGA | 6 to 9 | 8 to 10 | 9 |
| 640K, 86Box OTI-037C at 4.77 MHz (from the key's own image) | 6 to 9 | 8 to 10 | 8 to 9 |
| ...with the knob below | 5 to 7 | 5 to 9 | 7 to 8 |
| Event Horizon, MartyPC VGA | 6 to 8 | 6 | |

The Hercules has none of it (a frame is 188k clocks: four steps fit); the CGA is between. The ball's speed is the
model's in all of them: the same steps, later.

**A knob, off: `FFE_STRIKE3`.** The image after one that put steps off for a strike may be a refresh longer and
takes what it owes: steps `3 5 6 4`, periods `2 3 2 2`. One frame of three refreshes in a flip with the ball on
it. It is the owner's to try (two disks); the engine's bytes are the same without it.

**In Turbo steps are lost.** Five steps a frame with a strike that lasts meet the cap of eight in the third
image: 0.78 to 0.85 of time over the worst flip, 0.93 to 0.95 in the mean (MartyPC).

**The owner's slow flipper is the model's.** The upper flipper with the ball in its pocket: the stroke is capped
(`CAP0`, `WCAP_MIN`) and takes 67 steps. The guest has four steps in every image of it, none owed, every frame
on time: 34 refreshes, 0.485 s, on 86Box at 4.77 MHz. A pocket step is 10k clocks and raises one strike event in
the whole rise. The bottom flippers' capped rise is struck in every step and is the frame's too: 15 refreshes for
the model's 10 there.

**The glass** in a flip: 0 wrong images of 960 (VGA), 576 (Hercules) and 576 (CGA) on MartyPC, of 384
on 86Box's OTI-037C; no pose told that is not the model's place.

| bytes | before | now |
|---|---|---|
| the engine | 58,880 | 58,992 (59,024 with the knob) |

`fffeel.py`'s limits are set again for a ball on the flipper: an answer an image late is none on the VGA; the
engine before has 2 or 3. `ffswing.py --taps 1,2,0` (`flipper-k640-swing-vga`, `flipper-swing-vga`) is red on the
engine before: a one-image tap at 43% and 68%.

**Not run**: a flip in the image a ball drains or a message begins; both Shifts down in one image; any real
machine. 86Box takes a key one image after MartyPC does, on base and now: whether a hand's key pays it is not known.

### 118.11 The AdLib arm's register writes: the driver's waits (`SOUND.DRV`, SPEC.md 34.12.1)

This is the driver's change, not the game's. `ffsnd.inc` is as `snd` left it.

`SOUND.DRV` waited 6 status reads after a register's address and 35 after its data on every
machine. Those are AdLib's counts for a machine whose bus bounds a read. On an 8088 a read and its
`loop` are 28.9 clocks, so the 35 waited ~210 us at 4.77 MHz for the chip's 23.5.

The driver now takes the two counts from the chip and the CPU's family, set once at attach and
never measured (a turbo switch cannot change a family): an OPL2 on an 8088 or 8086, 3 and 14; on a
V20 or V30, 4 and 21; an OPL3-class chip on either, 1 and 1; an 80186 and a 286 or later as before.
Each OPL2 count is the chip's wait and 15% more by the loop alone, from the data sheets' clocks, at
12 MHz for an 8088 or 8086 and at 16 MHz for a V20 or V30: at 4.77 MHz the data wait is 3.0 times
what the chip asks, at 7.16 MHz 2.0 times.

One register write, MartyPC's 8088, clocks:

| the chip | before | now |
|---|---:|---:|
| an OPL2 (a real AdLib, a Sound Blaster 2.0) | 1,605 | 794 |
| an OPL3-class chip (what MartyPC's AdLib attaches as) | 518 | 335 |

The sound an image, Event Horizon, the flips at every refresh, an OPL2's counts set in the guest
(mean / 95th / worst): 18,866 / 32,425 / 36,195 before, 15,553 / 28,184 / 30,368 now. The driver's
batch: 9,899 / 18,984 before, 6,675 / 11,800 now. As MartyPC attaches: 14,786 / 26,730 / 30,273
before, 14,255 / 25,976 / 27,896 now.

MartyPC's AdLib figures were a floor by 4.1k clocks an image in the mean against a real OPL2. They
are a floor by 1.3k now.

Bytes: none of the game's. Against the driver as upstream left it (SPEC.md 34.13.4) a machine
keeps 23 bytes fewer after attach and the image is 5 smaller; no 512-byte rung of its claim moved. No emulator drops a write that comes too
soon, so the counts are held by arithmetic and a build check (SPEC.md 34.12.1.1), not by a row.

Rows: `gbfm` (run on the new driver: PASS). The game's own rows on a machine with an AdLib
(`flipper-k640-music`, `flipper-esc-music`, `flipper-states`, `flipper-turns`) read registers and
states, not time, and are the lead's to run after the disks are rebuilt.

### 118.12 The frame's policy: a frame of one image, and what falls where (`ffeng.asm`, `flipper.asm`, `ffsnd.inc`, `ffvga.asm`)

Round one made the parts cheaper. What was left late at every refresh was a flipper's strike: two struck steps, the
thrown ball's write and the sound's start do not fit a refresh on a 7.16 MHz 8088, and 640K's four images of a flip
were 105k, 120k, 122k and 104k clocks of 102k (118.1). A late image was shown twice already, and the game ran at two
thirds of its speed for that frame.

**A frame that cannot hold two images shows one.** With the ball at every refresh `ffe_play` takes a frame's first
image's steps - half the frame's - and looks at the clock:

- now, and what an image of its kind needs after its steps (`[ffe_need]`, 99.2's), and `FFE_ONEM` (1,200 counts), is
  over a refresh: the frame is one image;
- a flipper struck in those steps: the same a quarter of a refresh sooner (`FFE_ONEK`). The second image would be
  struck again, with the first's writes before it;
- an owed step that has no room in that image (from its third) makes the frame one at once.

The frame's other steps are taken in the same call; from the third a step has to fit two refreshes and may be put
off, as at half refresh (99.2). `FFS_RATE2` is out of `[ffe_set]` and `FFS_ONE` in it until `FFE_FRAME` ends, so the
image is half refresh's own: the long image's line, the camera's first speeds, the display's look and its late pass,
the first rise's wait and the palette's window, the wheel's beam, one present two rises after the last. A table's
hook reads `[ffe_field]` 0 and no `FFS_RATE2`: one that walks once a frame walks in it. The ring cards make no
half-step in it (67). `[ffe_ones]` counts such frames.

- **What an image needs** has not what its display took in it, at every refresh (`[ffe_dat]`, `[ffe_dtk]`): the
  display takes the time there is. With it in, twice as many of a game's frames are one image (15 and 31 of 756
  for 7 and 15) and no fewer are late.
- **A frame's period is its last image's rise to its last image's rise** (`ffe_period`). It was field 0's to field
  0's: a frame of one image behind a frame of two is on time three refreshes after that one's first present, read
  as late and was given steps to make up. The palette's tick keeps its own pair (`ffe_palt`).
- `FFE_STRIKE3` (118.10's knob, off): its refresh more is the one image's. At every refresh it now does in such a
  frame what it does at half refresh.

**The sound's output behind the first image.** `fs_frame` is the sub-ticks and what the arm makes of them. The
spine's `ff_sndcb` is a far proc in the link block (`FFL_SND`, entered as the key sampler is: 5.7, 35), and the
engine calls it once a frame that has the ball at every refresh: after the first image's present where the frame is
two, after its work where it is one. `fs_send` sends the output `fs_frame` left owed and says that the next is to be
left; `fs_frame` sends one that nobody came for and takes its outputs back (half refresh, a hold); `fs_flush`, the
spine's before a pause, another arm or a new song, sends without asking. Every tone and register is the one it was,
in the same frame, a refresh later. The sub-ticks are 2k to 4k clocks in the mean and 12k to 14k at most; the output
3.5k at most on the speaker and 5k to 7k in the mean, 17k at most, on MartyPC's AdLib.

**A flipper the view comes up to is paid before the present** (the VGA, `ffv_dues`, `ffv_pearly`). `flipper-played-vga`
was red at every refresh one run in six and then five in ten, and it was not the long image (26). A flipper that
changed pose out of the view waits, and was due in the image whose view first had a line of it. With the view coming
up that is its last lines, on the view's first: its list writes them last, 4k to 5k clocks after the rise, and the
beam is on the view's first line 5.6k after it at 4.77 MHz. The upper flipper's foot stood in its old pose for a
refresh, 8 to 20 pixels. Such a flipper - due, and all of it over the view that shows (`[ffv_cur]`) - is now paid at
`FFV_BALLC`'s end, before the wait: none of it is on the glass until the flip. A table with ends, a prop and a loose
thing's cells are as they were. The row, ten runs each: the base 5 red, now none. On the Hercules it is 1 in 10 before
and after and is another thing: a flipper in the view paid behind the beam where the next image is on time (105.6).

**Smaller.**

- `ffe_dlate`: while a flipper is at work a card that owes its rows to the glass writes none in an image's time left
  (they were paid after the next sync: 11.4k clocks of a stroke's image on the CGA, 118.9). 55's wait bounds it for
  the display shown. It does not reach the other display, and `[ffe_hot]` stands through a pause: that display waits
  twelve passes at most and is then written alone (`FFE_DHOLD`, 118.15).
- The VGA keeps the least a waiting group of the display shown takes (`FD_MIN`; the ring cards did: 105.5), and a late
  pass given less makes no look, 5k to 8k clocks. The CGA's and the Hercules's modules are byte for byte the same.
- Event Horizon's walk is a frame's second image's at every refresh (`ffe_props`, `ffehf.inc`): the first has the
  plunger and the queue. 3,143 clocks of a first image are 936. A struck prop's frames are frames again there.
- The last step of an image that has it whatever it takes is taken with no look at the clock: 640 clocks an image
  at every refresh.

**Measured**, an 8088 at 7.16 MHz, the ball at every refresh, late frames, before / now. 86Box, the OTI-037C
(`ffrate.py`, six runs): Event Horizon's flips 1-2 / 0 of 144 and its replay 0-1 / 0 of 744; 640K dressed 42-49 /
0-2 of 192 and 3-4 / 0-1; as a game begins 23-30 / 1. The shipped engine with the ball on the flipper (`fffeel.py`,
three runs): Event Horizon 1 / 0 of 162; 640K 21 / 1-2 of 216, every card 23 / 4-5, Turbo 27 / 2-5 with the clock 0.98
and 0.82 at worst / 1.00 and 0.95, and the flipper answering in 4 or 5 refreshes for 6. A CGA: 640K dressed 4-6 / 0 of
192. Frames that were one image: 6 to 9 of a replay's 756; of a flip's six, the key's and the next on Event Horizon
(44 of 144), two to four on 640K dressed (82 to 93 of 192).

**Reckoned for a real 8088** (`ffrate.py marty-vga --turbo --anatomy --as 2.15`: `[ffe_tscl]`, the test engine's, has
the rule read the clock as a machine so many times slower would; MartyPC at 14.3 MHz has no late image and none
would be one). The card's tax was fitted again on round one's code, against 86Box's OTI and IBM VGA by the engine's
own clock: 0.069 accesses a clock of the ball's write and 0.038 of the module's compose (118.1: 0.050, 0.022), 310 to
390 an image in a replay and 990 to 1,190 in a flip; 86Box's 8088 0.91 of MartyPC's. With it the check line for the
tree before reads 1, 47 and 30 where 86Box measured 1-2, 42-49 and 23-30. A real 7.16 MHz 8088 with the OTI, before /
now: Event Horizon 11 / 0 of 144, 640K dressed 67 / 4 to 5 of 192; the replays 1 / 0 and 7 / 2.

**At 4.77 MHz** every refresh is 11 of 144 and 66 of 192 late in the flips where it was 54 and 150 (86Box), most
frames one image; half refresh, the machine's own choice, is as it was: the owner's machine in Turbo 7 and 8 of 216
late on the base and 7, 7 and 9 on this, the same day. Its frame has 0.4k clocks more of tests.

| bytes | before | now |
|---|---|---|
| the engine | 59,056 | 59,312 |
| the spine | 18,664 | 18,758 |
| the VGA's module | 38,929 | 39,073 |
| Event Horizon's code | 9,832 | 9,848 |
| the 360KB disks, clusters of 354 | 254, 254, 317 | 255, 255, 318 |

The test engine is 64,208 of 65,024.

**Held by**: `ffe12.py --every` on the CGA and the Hercules and `ffk2.py --halves-every` (every finished frame and
every image's line by the rule, with the rate each image had: 434, 442 and 499 images, 0 wrong); `ffe2.py --played` on
the VGA fourteen times, the Hercules ten and the CGA; `ffe2.py --frames` (12 scripts of 12 end as the model, both rates);
`fffeel.py` on three cards and both tables, `ffswing.py`, `fftap.py`; `ffe8.py`, `ffe9.py`, `ffe7.py`; `ffk2.py
--played`; `ffs1.py` and its `--cross`, `ffs7.py`; `ffk3.py`.

**Not built**: a strike that begins in a frame's second image is two struck steps in one refresh until the next
frame (640K: what is left of 1 to 5 of 216); the Hercules's flipper behind the beam; `FFE_DLMARG` lower by the look
that is not made; Turbo's fifth step.

### 118.13 640K itself: what a strike's image does not carry

`ffk640v.inc`, `ffk640r.inc`, `ffk640p.inc`, `ffk640s.inc`, `ffk640.asm`, `ffvpal.inc`. No value of the model changes and
no pixel. Measured on MartyPC by logged breakpoints: the shipped engine, twenty flips with the ball on the flipper,
every card fitted and Turbo on, at 4.77 MHz and half refresh, and at 14.3 MHz and every refresh, where no image is long.

**What 640K's "poses" were.** 12.0k clocks an image over a flip at 4.77 MHz, 13.6k in the key's own; 14.2k at 14.3 MHz
and every refresh, 16.4k in the key's. The flippers' own poses 2.6k to 4.5k, two a key; the colours told 3.0k; the runs
stepped 2.1k; the walk with nothing to tell 2.5k; and by turns a lamps' turn or a loose thing's cell.

- **A full image tells the colours nothing.** Long, a flipper or the view on the move, a cell made: it called
  `ffk_colours` and the module to say `FFPL_BUSY`, 3k clocks. The look, the lamps and the runs are each told against
  what was last told, so the next image that is not full tells them. `FFK_CWAITS` is as it was: six running, and from
  the sixth the lamps' own work alone, three more. A chip that has gone or stands again is told in its image.
- **At every refresh the walk is once a frame**, in its second image, which has no keys and no sound before it. The
  first has the chips and `ffe_queue`. A frame shown as one image has `FFS_RATE2` clear while it lasts (118.12) and
  walks. `FFK_WAITS` and `FFK_LWAITS` are counted in walks, 2 and 12 at either rate, the same time; an image is late
  for a cell at half a refresh when it is one.
- **The captive ball's cell waits** for an image with a flipper to draw or the view on the move, as the lamps and
  the other loose things do, `FFK_WAITS` walks at most (`[ffk_pwait]`). Its height is not kept until it is told.
- **The image that brings the colours up to date has no turn**, when it is not full itself. The runs take what they
  are behind by there; the lamps' turn or a loose thing's cell is the next that comes, once. A turn that `FFK_WAITS`
  full walks have waited for is taken, and its colours with it (118.15).
- **A run's missed steps are taken from registers** (`ffv_pruns.more`): the same steps, 48 clocks each for 146. After a
  flip's full images thirteen runs were 63 steps behind in the one image that is not full. All thirteen are still due
  in it, 590 clocks each: 7.6k.
- **A strike's own event by itself goes to its flare** (`ffk_ev`). One is raised in every step with the ball on a
  flipper. The displays worked out what the step had scored and found no line for it, and the props looked it up
  again: 570 clocks, now 120.
- **The play clocks are owed, as Event Horizon's are** (`ffk_pay`, `ffk_arm`). `mode_t`, `save_t` and the heat were
  each looked at in every step with the ball loose. A step takes one from `[ffp_tleft]`, the steps to the next one a
  clock has something to do on: a program's end, the bar full with Turbo in, the bar cold. `[ffp_tdue0]` less that is
  what the three are owed. They are paid before anything reads or writes one - a step's events, Turbo's key, an
  image's end (`ffk_where`) - and armed behind a step's events and on the step that was due. `tilt_m` is counted as it
  was: it runs in a hold too. A host that writes a clock writes both words 1, and the next step with a ball loose is due.
- **The bug's step is heard where the bug is seen.** Since 118.7 `ffk_bugpl` reads what `ffk_pose` answers, and
  `ffk_sound` called it with the flags of its own compare: the step was judged by the place the bug was last caught at,
  16 frames of a game's 7,713 (`flipper-k640-sound-vga`, red since). `ffk_bugpl0` asks first.

| clocks | before | now |
|---|---|---|
| "poses", an image over a flip, 4.77 MHz, half refresh | 12,047 | 9,302 |
| ...at 14.3 MHz, every refresh: a flip's first four images | 16.4k, 11.5k, 10.8k, 11.8k | 3.1k, 9.9k, 5.3k, 6.4k |
| the rules' usual way, a struck step with no clock running | 404 | 262 |
| a free step; every step of a game's first 6,000 | 3,509; 3,569 | 3,376; 3,449 |
| a strike's lone event | 570 | 120 |
| a run's step when it is behind | 146 | 48 |

**The flips** (`fffeel.py`, 216 frames; 86Box's counts move by three to eight between runs):

| late frames | plain | every card | Turbo |
|---|---|---|---|
| 86Box, 8088 at 7.16 MHz, OTI-037C, every refresh: before | 21 | 23 | 27 |
| ...now | 18 | 16 | 16 and 24 |
| 86Box, 4.77 MHz, half refresh: before / now | 1 / 1 | 3 / 1 | 5 / 8 |
| ...the images of a flip that owe a step, mean: before / now | 3.6 / 2.5 | 4.2 / 3.0 | 6.4 / 5.6 |
| MartyPC, 4.77 MHz, half refresh: before / now | 0 / 0 | 0 / 1 | 4 / 5 |
| ...the images of a flip that owe a step, mean: before / now | 2.4 / 2.0 | 2.8 / 2.4 | 5.0 / 4.6 |

Turbo's worst flip keeps 0.94 of its clock at 7.16 MHz where it kept 0.82, and 0.93 for 0.86 at 4.77 MHz.

The test engine's flips at 14.3 MHz, where every image's whole work is seen (`ffrate.py marty-vga --turbo --anatomy`):
a strike's image has 5.2k clocks of "poses" for 12.3k, and no loose thing's cell (2.5k in the mean, 24k at the 95th).
Late frames reckoned of those clocks by 118.1's rule, of 192: a real 8088 at 7.16 MHz with a card that has no waits
47 to 22; with the OTI-037C 61 to 42.

**What it takes.** 640K's code 16,240 to 16,464 bytes: the walk 82, the lone strike 20, the owed clocks 122; 230 of its
room left on the VGA. The VGA's module 48. `640K.FFT` is a cluster longer on its 360KB disk (255 of 354).

**Held to**: `flipper-k640-trace-*` (60,000 steps a card, every value and event; red when the reader does not take what
is stored less what is owed), `-staged-vga` (296 states, 84 values), `-played-*` (0 wrong of 1,199 images),
`-captive-*`, `-looks-vga`, `-displays-vga`, `-sound-vga`, `-every-refresh-cga`, `flipper-esc-march-vga`, and
`flipper-k640-lamps-vga`, which is `ffkq.py` (118.3) as a row.

**Not kept, not built.** The colours' call skipped with the lamps' own work left for the ninth image: the runs nine
images behind, 10 late of 216 for 7. A closed form for the missed steps: 660 clocks a run for 340. A loose thing's cell
put off when a flipper under it changes pose, on the ring cards: the box is written whole, and the thing would show
without its part on it.

**Left.** The third and fourth frames of a flip at 7.16 MHz are late as they were: struck steps, the thrown ball's
write, a compose with a flipper in it. After full images thirteen runs are due in one image. `ffe_props` reads the clock
in most walks, 560 clocks.

### 118.14 The speed test's line: 3,300 counts on every card (`ffshell.asm`, `ffauto.py`)

The owner (101): "On 286+, or when the speed test shows us we could afford it on an 8088/8086, turn on 'ball
every refresh'", and of this pass: "a 70fps ball at 7.16mhz would be nice." Since a frame that cannot hold two
images shows one (118.12) a 7.16 MHz 8088 holds the ball at every refresh; the line said no to it on all three
cards (2,260 on the VGA, 2,900 on the other two; the machine reads 2,940 on 86Box).

**The line is 3,300 on the VGA, the CGA and the Hercules** (`ffw_fastn`, three words as before). Nothing else of
the window or the engine is changed; the window's part is the same 29,936 bytes.

| the window's test, counts | 86Box | a real machine |
|---|---|---|
| an 8088 at 7.16 MHz: **in** | 2,933 to 2,946 | 3,150 to 3,210, reckoned (101.2) |
| the line | **3,300** | |
| a V20 at 4.77 MHz: **out** | 3,808 | not known; taken to be no less |
| an 8088 at 4.77 MHz: out | 4,468 | 4,814 (MartyPC) |

What it is held to:

- **Measured, 86Box, the merged tree, every refresh** (flips of Event Horizon / of 640K in its dearest dress): the
  8088 at 7.16 MHz 0 of 144 / 1, 0, 0 of 192 with the OTI-037C, 0 / 0 with a CGA, 0 of 102 / 0 of 156 with a
  Hercules, the replays 0 of 744 but for 1 in one CGA run. A V20 at 4.77 MHz 5 to 9 / 15 to 20 with the OTI, 4 to
  7 / 23 to 26 with a CGA, 8 to 10 of 102 / 20 to 22 of 156 with a Hercules: over the bar on every card.
- **Reckoned for a real 8088 at 7.16 MHz, the VGA** (of MartyPC's clocks at 14.3 MHz, the frame deciding as that
  machine would): 0 of 144 and 1 of 192, on the OTI's timing and an IBM VGA's.
- **Reckoned for a machine AT the line** (an 8088 reading 3,300 counts, as one at 6.96 MHz), the VGA: 0 of 144;
  0, 1, 2 of 192 on a card with no waits, the OTI's timing, an IBM VGA's. At 3,400: 0, 0, 1. At 3,500: 1, 5, 9,
  over the bar: the line is not put there.
- The margin: the line is 2.8% to 4.9% over a real 7.16 MHz 8088 as reckoned, where the test's own spread is 0.4%;
  86Box's V20 at 4.77 MHz is 15% over the line.
- **One line**: the VGA's refresh is the shortest and the figures at the line are the VGA's. The CGA and the
  Hercules have more to spare at 7.16 MHz (16 to 39 of a flip's frames one image, for 44 to 73); no machine
  between could be run on them, so their line is not put higher.

**`FFYO_QUICK`** (101.5: 3,500 counts or fewer, at half refresh, halves every step) is as it was. The machine it
was written for is now at every refresh by itself; it is for a machine under the line whose player says no. No
machine is known to read 3,301 to 3,500.

**Seen** (`ffauto.py --machine`, the disk that ships, 86Box): an 8088 at 7.16 MHz with the OTI-037C, an IBM VGA's
timing, a CGA or a Hercules opens its options with "Ball every refresh" ticked, nothing being kept, and its game
has `FFS_RATE2`; an 8088 and a V20 at 4.77 MHz are not ticked and play at half.

**The row** (`flipper-auto-rate-*`) read the line out of the guest and passed with any line. It now puts in 3,210
counts (ticked) and 3,808 (not). With the old lines back the VGA's is red.

**Not run**: any real machine. A real 7.16 MHz 8088's count, and what it holds, are reckoned; a real V20's count is
not known. The CGA and the Hercules have no figure from exact clocks at the line: MartyPC's CGA stops at
14.3 MHz and the reckoning is the VGA's.

### 118.15 What the rows found

The pass's rows ran once over the merged tree: 247, every Flipper row and the sound driver's. 234 were green. Two could
not start for want of kern_mega's disks and are green with them; one was stopped on a time it had been given wrongly,
its lamps right. **Nine said WRONG, none of them a row an agent had run**: six of help's, two of 640K's attract, the
Hercules's displays. Four causes, each a commit of the pass, each found by running the row at the commits between.

- **A key at a frame's top waited a frame** (118.6). The frame asked whether a key had moved as its first instruction.
  Before, it copied the map every frame, 123 to 670 clocks from its top, and read the Shifts' latch at 742: a key whose
  interrupt came in those clocks was that frame's. Asked at clock 0 it was the next frame's, help's key and a flipper's
  alike: one press in 200 to 500 at half refresh, one in 100 to 250 at every refresh, 28.6 or 14.3 ms each. The help
  rows press H with the game stopped at the frame's top and compare the engine across help; the frame that ran before
  help opened was their red. Across help itself the game took no step, then or now. `ff_place` is now called first and
  the gate asked behind it, 440 clocks in: no clock in a frame with no key, 3 bytes of the spine.
  `tests/flipper/ffkeyat.py` (`flipper-key-frame-vga`, `-cga`) holds it: both Shifts, Z and M down at the frame's top and
  120 and 250 clocks into it are that frame's - the engine has the key and the flipper has moved at its end - and in
  the engine's frame, behind it and behind the sound the next frame's; both tables, 48 keys a card. `fffeel.py` counts
  a flipper's answer from the frame the key is seen in and `fftap.py` asks for a flip within four frames: neither could
  see a key a frame late.
- **The shaft's lamps were the slow blink** (118.7). `ffk_lampw` kept the blinks as the lamps have them in DX. DL was
  `ffk_opmask`'s answer for `ffk_lampv`: the captive ball's five lamps were the slow blink as it last stood (the first)
  and dark (the rest), on every card. `flipper-k640-attract-games-vga` met it as a lamp lit in a game begun from
  attract. BX has the blinks. `flipper-k640-captive-*` judges the five as the engine has them: each lit in some image,
  none in an image the ball has not been that high.
- **A turn with no end** (118.13). The turn put off because the colours had waited began the count of full walks
  again, and the third full walk put it off again. While images were full two in three - a page of the displays on its
  way, the view on a long road - no lamp was worked out and no loose thing's cell made. As attract began again after a
  game the levels' lamps were three images late. The turn is put off once (`[ffk_turn]`'s top bit), and only by an
  image that is not full; one that `FFK_WAITS` full walks have waited for is taken, its colours with it, as before
  round two. 16 bytes of 640K's code; 214 of its room left on the VGA. The flips (`fffeel.py`, MartyPC, 4.77 MHz, half
  refresh, 216 frames, before / now): plain 0 / 0 late, every card 0 / 1, Turbo 7 / 5.
- **Attract's first lamps go by the launch.** As attract begins by itself after a game its page is on its way to the
  displays for walks 1 to 4, and GAME OVER's page turns every five or six images by the clock: the walk's turns wait
  `FFK_WAITS` full walks each. Which turn comes first, and where GAME OVER's last page began, are as the launch left
  the clock. The levels' lamps are the leg's from image 2 when the lamps' turn is first, from image 4 when that page
  began an image sooner, and at the latest from image 6: the loose things' turn at image 2, and image 5, the first
  that is not full, tells the colours and has no turn (118.13). Before round two that image took the turn: image 5,
  which `flipper-k640-attract-vga` asked for. A level's lamp the game had lit stands one image longer, 171 ms from
  attract's first image for 143, once an attract, in that launch. The row's launch is the host's: with the mend above
  it was red 3 runs of 8 (three launches met). It writes the walk's three words (`[ffk_lwait]`, `[ffk_cwait]`,
  `[ffk_turn]`) as the worst launch leaves them and holds image 6: one game every run (8 of 8), and the turn as it was
  before the mend is image 8 and red.
- **A row's premise.** `ffk2.py --pages` opened help two images after VIDEO's third card, with the look told and its
  colours owed. A full image tells the colours nothing (118.13): on the VGA, with the view on its way, the look is told
  seven images after the card. The row waits for the look to be told. On the glass a card's look begins up to a sixth
  of a second later than it did while images are full.

**The display out of view starved through a pause** (`flipper-displays-herc`: PAUSED not on the upper display's
bytes 1.8 s on, 52 images behind, the longest run 46; the view came to it and 13 images of the glass had last
second's words). 118.12 holds the late pass on a CGA and a Hercules while a flipper is at work, and says 55's
wait bounds it. Two things were taken for granted:

- 55's bound is a budget to `FFV_DSHOW`. On those cards `FFV_DSHOW` writes the display shown. The other display
  is written by `fd_write2`, and `FFV_DLATE` alone calls it: held, it had no bound.
- `[ffe_hot]` is counted down by `ffe_play`'s steps and stands while none is taken. The script's last flip is
  eight images before its pause: the count stood at 1 for the pause's 54 images.

The row is red at 4370fe7b7 and green at its parent; the CGA's is green because its pause falls a few images
later against that flip. Round one's rows beside the view (118.9) had no part.

**The other display waits twelve passes for a flipper and no more** (`ffe_dlate`, `[ffe_dhold]`, `FFE_DHOLD`).
The display shown is held as it was: its bound is `ffe_display`'s. The other display is held while
`[ffe_dhold]` is under 12; then it is owed, and the next pass with the time writes it alone (`FFV_DLATE` with
DX = 1, as with a ball's box by the display shown), whatever the flipper does. The count begins again when a
pass writes rows, when no flipper works and when nothing is owed. A pass is one a frame at either rate: 0.40 s
on a CGA, 0.48 s on a Hercules. Twelve is `FFE_HOTN` and four: a stroke strikes in four images at most
(640K's upper flipper, the ball lying on it) and the last holds eight, so no image of a flip pays - in
`fffeel.py`'s flips the count reaches 7. Such a pass leaves `[ffe_dage]` as it was (one in twelve would keep the
display shown's bound from coming due) and sets `[ffe_dlw]` only when it wrote: set by a call that wrote
nothing, no Shift was sampled until the next frame's top and the flipper answered a refresh later.

| | 4370fe7b7's parent | the merged tree | now |
|---|---|---|---|
| `flipper-displays-herc`: the upper display out of view, images behind (the longest run; 25 allowed) | 0 | 52 (46) | 6 (6), four runs |
| ...the view came to a display that was not the model's, of 17 | 0 | 1, for 13 images | 0 |
| `FFE_DHOLD` 255 | | | 52 (46): red |

Measured with it, the merged tree / now. 86Box, an 8088 at 7.16 MHz, every refresh, three runs: a Hercules's flips
0 of 102 and 0 of 156 / the same; a CGA's 0 of 144 and 0 of 192 / the same; the replays 0 of 744 but for 1 in two
CGA runs of 640K. MartyPC at 4.77 MHz, the replayed games' 768 frames at half refresh, late: 640K 0 and 1 / 0 and
2 (CGA, Hercules), Event Horizon 0 and 0 / 0 and 0; the late pass 17.7k and 18.0k clocks a frame / 18.0k and
18.1k. `fffeel.py` on 640K, late of 216, five runs: the Hercules 2 to 4 / 4 to 6, the CGA 2 to 4 / 3 to 7, the
clock 0.99 and 0.92 to 0.97 at worst on both. No pass of those flips is one the cap owes; the frames that differ
are flips in which one of 640K's pages changes as the key comes (ten rows wait, held, and a CGA's image is 160k
clocks of 159k), and its pages fall a frame apart in the two builds from one compare with the clock. The merged
tree has those frames late when its pages fall so. `fffeel.py` on 640K is that far apart between builds that do
the same in every flip.

The engine is 59,376 bytes (59,312), the test engine 64,272 of 65,024. The modules are byte for byte what they
were; no cluster.

**`ffe1.py`'s `setting()`** read `[ffe_set]` wherever the guest stopped. Inside a frame that every refresh made
one image `FFS_RATE2` is out of the byte and `FFS_ONE` in it (118.12): a press of 2 that was taken was reported
lost, and three running end a row. `flipper-k640-played-cga` on the merged tree, 12 runs: reported in 5, three
running in 1. It reads `FFS_ONE` as every refresh now.

**Left.** `flipper-k640-played-cga` on the merged tree has a wrong image in 4 runs of 12, by which of the hand's
games the boot's clock gives: 6 pixels at image 1019 (x 286 to 291, lines 171 to 187) and 13 at image 1183. Not
the displays', and not looked into here. `[ffe_hot]` still stands through a pause and attract for its other
readers (the camera's three quarters of a refresh, 640K's page turn). A late pass that calls `FFV_DLATE` and
writes nothing sets `[ffe_dlw]` on the VGA and for a ball's box by the display shown, and that frame's wait
samples no Shift.

**And one that was there before the pass began.** A row green in the one run was red in four of twelve of an
agent's own (`flipper-k640-played-cga`): the game its hand plays is one of several, by the boot's clock.

- **A lamp across the edge the view was leaving, in two poses for a refresh** (the CGA; `flipper-k640-played-cga`
  red one run in eight). The wheel (19) commits a prop's next pose before the image's sync, on the glass that still
  shows the image before, and judges the beam by that view's lines. `FFV_COMMIT` wrote the sprite in the view TO
  COME alone. On the CGA the wheel runs while the view moves up to 12 lines an image: a sprite with lines in the
  rows the view was leaving kept the old pose there, and one committed ahead of the beam showed so for a refresh.
  640K's fifth heat cell (lines 276 to 285), the view going from 96 to 92: dark on lines 276 to 283, lit on 284;
  six pixels of image 1019. At the head of a view going down the same: 3 to 26 pixels. **It is older than this
  pass**: 64.6 has it (2026-12-23), the plan had it among the known faults, `ffe2.py --played` allowed "a row that
  is leaving keeps the pose it had" and `ffe10.py` counted it; the base of this pass has it (16 games forced, 2
  red, 4 wrong images, each such a commit; the head 16 and 3). 640K's row never allowed it. Now the commit's lines
  are the view to come's and what the glass shows (`[ffv_top]`, `[ffv_crow]`): the rows are in the ring, the wheel
  commits only when the view moved no more than the ring's slack. `FFV_WCAL` does the same, so the wheel's price has
  it: 166 clocks a commit of 9.1k. `ffcga` 42,880 bytes (42,800), `ffherc` 51,392 (51,328); no cluster. The mend:
  38 forced games (24 on its first form, a called routine), 0 red, ten such commits and ten right images; the row 6 of 6; with the two lines out, red 3 of
  3. The flips are as they were (`fffeel.py`, late of 216: the CGA 5 to 6 before and now, the Hercules 3 to 8 and
  3 to 8; 86Box at 7.16 MHz, every refresh, 0 of 192 and 0 of 156 both). `ffe2.py` and `ffe10.py` hold the glass to
  a whole sprite. The Hercules never had it: its slack is 0, and no commit is taken while its view moves (2,078
  commits read, none).
- **The hand's game is the boot's** (`ffk2.py --played --hand`). The launch is host-timed: the model had 144 to 152
  steps as the hand began, and the PIT's count stood anywhere against the frame. Each is another game: 640K's bug
  walks while the ball waits, and a late frame owes steps. `--clock COUNT[,STEP]` pauses the game until an image's
  rise reads the PIT at COUNT and lets the hand begin at STEP. `cga --clock 61440` was the game with the wrong
  image 8 runs of 8. Not to the count: an image's rise can stand at places 16 counts apart, which 16 is the
  launch's, and a game with a clock comparison inside them is one of two (4096: 6 of 7).

### 118.16 A table open for eight minutes: the freeze of 2026-12-26, and words that wrap

The owner, playing ESCAPEMENT on a VGA with a ball held on a flipper: the picture stood, no key answered,
the music's notes died away. **A table open for 7 min 48 s on a VGA stopped for good: ESCAPEMENT and 640K,
in attract or in a game, on any machine.** The hold was no part of it.

`[ffv_now]` is a word of refreshes from the table's launch. `ffv_pruns` asked of each run awake whether its
time was still to come by `sub ax, bp / jg`: JG reads the subtraction's flags, which compare the two times
as signed numbers, and a time under 8000h is greater than one over it. With now at 8000h to 8063h the
record that ends the list (118.3: 100 ticks behind) read as a run not yet due. The walk left the list and
went on through the module's bytes; it came to the address of `[ffv_now]` itself, a "run" due now whose
ticks are `[ffv_tick]`, 0 on a table with a palette by state, and `.more` (118.13) added 0 for ever. The
list is round one's (3386ca19a). The compare is the palette by state's own (82): before the list it left a
run that fell due as the clock went over standing for 15.6 minutes - two of ESCAPEMENT's and three of
640K's, at the pass's base.

**The mend is the difference's sign**: `or ax, ax` between the two. The module is as long as it was.

**Every word of time was then read** (the register is `freeze-report.md` 4). Three more were wrong:

- **A run that wakes is looked at now** (`ffv_zwake`, ESCAPEMENT). With no run awake - the table stopped
  for a clip - the walk puts `[ffv_prx]` 32,767 ticks on. The list made again left it there: what turns by
  the clock stood until a look changed or the view crossed the table's middle. A run asleep for more than
  32,768 ticks woke with its old next step reading as ahead. `[ffv_prx]` is now when the wake word changes;
  a run that wakes with its next step further ahead than its own ticks has it now. 640K's had both
  (`ffv_prset`, `ffv_pspeed`). 48 bytes of the VGA's module.
- **Event Horizon's flashes and its event's song** (`ffehf.inc`: `[ffe_flmin]`, `[ffe_fl]`, `[ffe_cend]`)
  were the same compare on `[ffs_t]`'s low word, whose half is 3 min 54 s of a game on the VGA. A flash
  that ended behind the half went out at once; one whose end fell in the frame before it stayed lit for
  7.8 minutes. 6 bytes of the table's code.
- **The speaker's "keyed after the lead"** (`ffsnd.inc`), on a song's sub-ticks: one note's choice. 2 bytes.

Right as they were: Event Horizon's cycles and the ball's colours (`jns` on a difference); the engine's
PIT ticks (an hour: only ever less a sample of some frames ago); attract's count; the displays' turn
(it saturates). Left: FLOPPY-FLIPPER-NEXT, known faults.

**The ball that twitched** before the freeze is the model's: a ball cradled on ESCAPEMENT's right flipper
rests in a cycle of four steps, y 696.0000, 696.0000, 695.9922, 695.9922. A frame of four steps shows one of
them; a frame that owes a step shows the other, and the pole turned for it. Not changed here: 118.17 is
its mend, in what is drawn.

`tests/flipper/ffclock.py` (`flipper-esc-clock-wrap-*`, `-k640-`, `flipper-clock-wrap-*`): the shipped
game with the clock, and every time kept against it, put 40 and 41 ticks short of its half and of its
wrap, in attract, with a ball waiting and with a ball held; ESCAPEMENT stopped and going on, at once and
after 49,152 ticks; a flash across the half of the model's clock. Every frame ends, every step is a run's
that is awake, none stands. At 4c2a86270 frame 20 of attract never ends on ESCAPEMENT and 640K; at the
base runs stand; each later mend out is its own red. A fresh game with the right flipper held froze at
frame 16,248 before, and went on for 70,000 frames after, on each table.

| bytes | before | now |
|---|---|---|
| the VGA's module | 39,121 | 39,169 |
| the spine | 18,760 | 18,762 |
| Event Horizon's code | 9,848 | 9,854 |

No cluster.

### 118.17 A ball held in a cradle changed frame where it lay (2026-12-26)

The owner, a ball held on ESCAPEMENT's right flipper, a VGA, 4.77 MHz, half refresh: "the ball will twitch
between various position frames (and what those frames are depend on what exactly is showing at the time)".

**A cradled ball is not still in the model.** On ESCAPEMENT's right flipper it rests in a cycle of four
steps, a hundredth of a unit across a unit's line (118.16). On 640K's left it is twelve states over 0.03
unit; on 640K's right it rocks for ever over 0.53 unit by 0.43. An image of four steps shows the same part
every time. An image of another number shows another: a step owed or paid (99.2), a late frame's two,
Turbo's five, every refresh's two. The model's whole unit is then one more or less, and `ffe_turn` turned
the pole by it, 7 degrees. The turn back fell in a long image as often as not, and a long image turns no
pole (92.2): the pole went a unit at a time one way, and the ball changed frame where it lay. It is as old
as the cradle: the base has it wherever the head has.

**The drawn ball does not follow a move of less than a unit** (`ffe_play`, at its end). `[ffe_x]`, `[ffe_y]`
are the place the ball is drawn from. While the model's place is within a unit of them both ways (255/256)
they stand: the ball is drawn where it was, at speed 0, the pole not turned, the frame the pole's. Its line
is worked out again, for the plunger's ride (58.3). Otherwise the place is taken and the pole turned as
before.

- **Not this**: a ball that is not drawn; a ball the last image did not draw (`[ffe_dch]`: it is drawn
  from where the view waited, which may be anywhere); a travel of two units or more either way since the
  pole was last turned, which is tested first and is all a ball in play pays.
- **No travel is lost.** `[ffe_ox]`, `[ffe_oy]` are the model's whole units the pole was last turned to.
  `ffe_play`'s top sets them from the model, as it did, unless the last image stayed (`[ffe_stay]`): so a
  ball that creeps turns by all it has gone when it next moves, a unit late at most, and a ball the model
  places anew between two images is no travel, as it was.
- A unit and not half: half would follow 640K's rocking ball from the end it last moved at.

**Counted**, 86Box, an 8088 at 4.77 MHz, the OTI-037C, 250 images of a held ball; images whose frame
changed / whose pole turned:

| | base | before | now |
|---|---|---|---|
| ESCAPEMENT right, every refresh | 27 / 169 | 18 / 227 | 0 / 0 |
| ...half refresh, a step forced owed every fifth image | 1 / 5 | 3 / 8 | 0 / 0 |
| 640K left, half refresh, Turbo (nothing forced) | 17 / 35 | 34 / 78 | 0 / 0 |
| 640K right, half refresh, Turbo | 15 / 62 | 10 / 70 | 0 / 0 |
| 640K left / right, every refresh | 28 / 80, 20 / 44 | 53 / 104, 27 / 52 | 0 / 0 |

Event Horizon's flippers, the upper ones and ESCAPEMENT's left rest inside a unit: none before or after.
**A fresh ESCAPEMENT at half refresh, the owner's case, owes no step on 86Box here**: 0 of 2,000 images,
at the head and at the base, with an OPL, the IBM VGA's timing, after a robot's play. Their film has one
image in the other frame each beat of the wheels, 150 ms: two images running of six steps. Why their
frames are late there is not known.

**What it costs** (MartyPC, exact; ESCAPEMENT on the VGA): a ball in play 65 clocks an image more, of
`ffe_play`'s own 4.2k (36 the flag at the top, 29 the test); a ball that stays 141 more, of 1.4k. A held
ball at every refresh on ESCAPEMENT had 6 to 24 late frames in 250 to 300 images and has 1 or 2: the turn
and the frame's write are not made. The engine 59,472 bytes (96 more), the test engine 64,368;
`FLIPPER.O88` 80 more; no cluster.

**The picture's model**: the rows read the drawn centre and frame (`[ffe_bcx]`, `[ffe_bcy]`, `[ffe_bfr]`);
`ffe2.py`'s plunger reads the drawn line's place, `[ffe_y]`. `ffroll.py` holds the rule on every image:
which balls stay, where each is drawn from, a pole that does not turn. The browser page's ball has the
same rule (`kit.js`, `kpage.js`: `Rolling.to`, `where`).

`tests/flipper/ffstay.py` (`flipper-cradle-still-vga`, `-cga`; `flipper-k640-cradle-still-vga`): the ball
held, the phase moved - a step written owed at half refresh, then every refresh; on 640K Turbo's own
steps - and the place drawn from, the centre, the frame and the pole the same in every image; let go, the
ball is never drawn a unit from its place and rolls. It fails when the model's ball was never on both
sides of a unit's line. With the rule out: the frame changed in 15 images of 120 on ESCAPEMENT, in 7 of
120 on 640K under Turbo at half refresh.

### 118.18 Owed steps are taken in their order (2026-12-27)

An image takes three owed steps at most, and then took its own, with more still owed behind it. The keys of those that waited were
right (118.10) and their place was not. A Shift let go with eight steps owed ran `111 0000 | 111 0000 | 11 0000`: the model heard the
key go down twice more, and the flippers went up again in each of the next images. It wants more than three steps owed, which a
strike that lasts leaves, or two late frames running.

`[ffe_okeys]` is one queue of up to sixteen steps now (two words, two bits a step). With any owed, an image's own steps go behind
them all (`ffe_kpush`) and every step it takes comes from the front, with the keys that are down now besides. A late frame's two steps have the keys of
that frame; they had none. With nothing owed no step looks at it. 96 bytes of engine.

`ffowed.py` (`flipper-owed-keys-*`): `1111111 | 1000000 | 0..`. The engine before is red, twice a Shift.

## 119. Eight flippers, and flippers of a table's own kind (2026-12-27)

EIGHT WAYS (`plans/floppy-flipper/surf/`, `plans/FLOPPY-FLIPPER-SURF-ENGINE.md`) has eight flippers in four bands of
lines, a pair each. Two of them rest part way along their swing and go either way; six strike on one side only,
and are not there until they are won. Its model is `surf/model/osim.py` (`fins_move`, `flipper_hit`). What is here makes
the engine ready for it. (The table itself is 120; 119.6's test table is what this was held to first.)

**A table with four flippers pays 16 bytes of engine, 80 of the VGA's module, 16 of each ring card's, and no
clock** (119.8). No byte of it is in a table that does not ask.

### 119.1 Whose the stroke and the strike are

**The engine runs four flippers of its own kind** (`FFE_NFLMAX`: `ffphys.inc`, the gain, the cap, the grip, a leant
normal kept by place). **A table may have eight of its own** (`FFE_NFLOWN`). Over four, they are all the table's:
`FFTH_NFL` says how many, `ffp_setup` passes over the boxes, bands and normals it makes for its own stroke, and no
normal is filled in the waits. What the engine does for all of them is the picture: `ffe_poses` reads each one's
place and asks for its pose.

They are not in the engine because nothing of the three tables' strokes is wanted by such a flipper: no gain, no
cap, no grip, and other rules for which side strikes. Eight of the engine's kind would be some 200 bytes of every launch
for arrays no table uses.

**No normals.** A flipper whose face is square to its own line has its normal in the sine and cosine the strike has
fetched. `FFT_NTSZ` 0 is a table with none, and needed nothing: a flipper the pool has no room for was always worked out.
The three swings of EIGHT WAYS would have been 12.7KB of the table's 35.

### 119.2 Where eight have their places, and why no number moves

Three places every table shares had room for four. None was moved, so `FF_IFACE` stays 2 and `FF_ABI` 19 by 85.2's
own rule: a table built before runs on this package (tried: ESCAPEMENT's old file under the new one, 161 frames right).

| | four | eight |
|---|---|---|
| `[ffs_fp]`, the places | 4 words | 8, on over `[ffs_fw]`, the engine's stroke's rates, which such a table does not call |
| `FFQ_SWING0`.. | 4 | 8, on over `W_UP`, `ACC_UP`, `W_DN`, `ACC_DN`, which are the same stroke's (`FFQ_SWING4`) |
| `FFO_FLIP` | 4 records | not used: its own records are in its own part of the list, `FFO_FIN` |

**`FFQ_SWINGi` is then what a pose is worked out by and nothing else**: round(place x (`FFJ_NPOSE` - 1) / SWING). So **a
flipper with fewer pictures than another** is told its swing longer by that much, and no table of poses by flipper is
wanted: EIGHT WAYS' six have three pictures where his two have five, and their SWINGs are written twice as long. A place's
picture is the same to the bit.

`FFO_CAP` stays 640. 640K's 552 bytes are not grown by four records it has not got.
A new package refuses nothing it took; an old package refuses the new table with "This table wants another version"
(tried: `FFERR_TVER`), for `ffe_dtime` is a new name at `ffexp.inc`'s end and a table built now counts it.

### 119.3 `fffin.inc`

Source for a table's own code, as `ffstep.inc` is. `FFT_NFL` flippers (2 to 8) in `FFT_NFIB` bands. Its head says what the
table names first. The record is `FFIN_*`, a band `FFIB_*` (`ffabi.inc`); a table's tool writes both, the boxes with them.

| | |
|---|---|
| `fin_reset` | a new game: AL = those that are there, a bit each |
| `fin_move` | the strokes: AL = the inputs. Every step, before the ball |
| `fin_ball` | the two of the band the ball is in, after the move |
| `fin_forget` | no side known |
| `fin_show` | an image: one that is not there in pose `FIN_AWAY` |
| `[fin_on]`, `[fin_held]` | which are there; which are held at place 0 and meet no ball. Whoever writes one writes FFh to `[fin_new]` |
| `[fin_side]`, `[fin_band]`, `[fin_down]`, `[fin_fd]` | the model's `fside`, `band`, `fdown`, `fd` |

- **Its home** (`FFIN_HOME`) is a place; at one end for the ordinary kind. With `FFIN_FRONT` 0 its key sends it up,
  or down when a loose ball is under its line as the key goes down: the sign of a sum of two products of up to 32 bits,
  exact, made only then.
- **Its rates** (`FFQ_STROKE`) are bytes, out above its home and below, back above and below. Where it is going and how fast is
  worked out as its key changes; a step moves those on their way and passes over the rest.
- **Its front**: a side, 1 or -1, 0 both. Touched on its back a ball goes by, and the side kept is the back's until
  the ball has been clear on the front's.
- **FLIP** is said when it moved in this step and its key is down, whichever way it went (the engine's kind says it
  for `fd` over 0).
- **It is not there**: no key moves it, no ball meets it.

A step's band is two compares of whole units while the ball stays between two bands' ends; at an end the fraction decides,
so that the band is the model's on every step.

**Measured** (`ff8.py --cost`, MartyPC, 3,000 steps of a script that works both Shifts as fast as a hand can):

| clocks a step, mean / 95th / worst | VGA | CGA | Hercules |
|---|---|---|---|
| the step's head and `fin_move` | 2.3k / 6.3k / 10.1k | 2.2k / 6.8k / 11.1k | 2.1k / 7.0k / 10.7k |
| ...with none on its way | 0.6k | 0.6k | 0.6k |
| `fin_ball`, nothing touched | 1.5k / 3.2k / 6.1k | 1.5k / 3.2k / 6.0k | 1.6k / 3.1k / 6.2k |
| ...with one touched, both of the band asked | 6.9k / 9.1k / 9.2k | 6.7k / 9.1k / 9.2k | 7.1k / 9.1k / 10.6k |

The dear steps of `fin_move` are those a key changes in, all four of its flippers told where to go: one step of an image.

### 119.4 The poses on the VGA

Section 80's bands, and what EIGHT WAYS' eight did not fit:

| | was | is |
|---|---|---|
| flippers a module takes (`FFJ_MAXFL`) | 4 | 8 |
| bands a pose | 3 | 3, or what the table says, to 15 (`FFBK_NB`'s low half) |
| the clean copy | the box, whole | the same, or in bands of its own: a record like a pose's before pose 0's |
| a box's lines (`FFV_R80N`) | 72 | 75. His two, in five poses from 60 degrees down to 48 up, are 74. The three rows were free |
| poses (`FFV_MAXPOSE`) | 8 | 8: five are the most here |

`FFBK_N` was a word whose high byte was 0; that byte is `FFBK_NB`, and 0 is what the files that exist have. An old
module reads the two as one number, over what it takes, and refuses. The stride of a pose's record is written into the
one instruction that multiplies by it.

**The clean copy is the plate** (`tools/fffins.py`). So a flipper that is always there is painted on the plate at
rest: that pose is a band of no lines, and what is the same in all its poses is in the store nowhere. One that may be
away has the plate for that pose, at no cost. A band is one run of addresses, so a short one may lie beside the compose
buffer, in what the loose things' cells leave (`fffins.beside`).

**The ring cards keep whole boxes** and took no change but `FFJ_MAXFL`. `FFJ_NPOSE` is one number there too: a flipper with fewer
pictures wants spans made for pairs that nobody asks for (`ffv_xfill` reads past its last pose, inside the store), and
the pool of spans (`FV_XPOOL`) holds the first flippers' only. Their art for this table is not made; when it is, either
all have as many or the pool is given to those that have most.

**Measured on the glass** (the test table, 1,476 images): a change of pose 10.7k clocks after the sync, two in one image
19.5k, four 38.3k. A key of EIGHT WAYS works four, of which a view has two, or four when it holds both the arms and
his own.

### 119.5 Two pairs that take turns in one place

No view of a 640-line table has both the top pair (lines 62 to 127) and the bottom one (468 to 515), so they have one
place in the store. **It is built** (`ffturn.inc`, for a table's own code; the module has 37 bytes for it):

- **`FFV_PUT`** (`FFV_POSE`, AH = 83h): CX words a plane from ES:SI into VRAM at DI. It is the module's whole part, and
  is good for whatever nobody sees.
- Each pair's part of the store lies in RAM in runs of 64 addresses, plane after plane, in `FFL_BALL1`'s segment, behind a
  split palette's block if there is one. Both are 18,826 bytes. The file's store has the bottom pair.
- `turn_image`, in every image behind the poses asked for: when the view is past the line half way between (8 lines either
  way are the one's that is there), the other pair is written over it, three runs an image.
- **A pair that stands as the glass has it wants nothing of the store.** The store is read when one of the two changes
  pose in the view, or comes into it in another pose than it left. In that image all that is still to come is written.
- `FFV_SHOW` paints none of the four: they begin in the pose that is the plate (`FFBK_PAIR` less 1), which is EIGHT WAYS'
  own beginning, with six not won.

| measured (VGA) | clocks |
|---|---|
| an image with nothing to do | 0.3k |
| three runs | 13.4k to 16.5k |
| a whole pair at once, 34 or 35 runs | 161k: the image is late by a refresh or two |

**Why not simply before the view is there.** A hard flip moves the view 24 lines an image (`ffs2.py --swap` on
ESCAPEMENT), so from the middle line to the first line of a pair, 62 to 70 lines, is three images: nine runs of 35. And those
images have 1k to 10k clocks over (the same). The rule above is what makes it cheap: struck from below, the ball brings the
view to the top pair with the keys let go and both at rest, and it has five images and more to climb to them. A Shift
held all the way, or pressed as they come in, costs the one late image.

### 119.6 The test table, and the checks

`tests/flipper/ff8fins.asm`, `ff8fins.inc`, `ff8sim.py`, `ff8table.py`: EIGHT WAYS' own map, plate and flippers, and a step that
stands in - a ball that falls over the sea and rises under it, put at another of 24 places every 0.75 s, some of the
last four flippers there and some not; Space holds his two down. **Its flippers are osim.py's own two methods, inherited.** It is
on no disk that ships (`make build/fftest/eight-t720.img`). The picture is made for the VGA; the physics runs on all three.

- `flipper-eight-trace-vga`, `-cga`, `-herc`: 60,000 steps a card, 27 values and the events after every one, the model's. The script
  must meet every flipper struck, his two struck down, and each of the six letting a ball by, or the row is red.
- `flipper-eight-picture-vga`: 1,476 images, every colour of each against the plate, the poses and the ball, with the keys worked and
  the view sent the whole way 18 times at 8, 14 and 24 lines an image; all 32 poses seen.
- **Broken on purpose**: a front turned round (`--break trace`), a mismatch at step 210; the clean copies' bytes from one address on
  (`--break shape`), 119 images of 196 wrong; the coming pair's runs not written (`--break turn`), 127 of 197.
- Not judged: the image a view is CUT in to a ball put elsewhere (23 of them). The flippers that come in with it are
  painted behind the beam for one refresh. No table's rules cut a view downward; one that did would see it.

### 119.7 What EIGHT WAYS' own picture still wants

`surf/fit.py` says the fins are 8,648 addresses and that 547 are left. **It counts a clean copy that has the
flipper at rest in it, and nothing for the plate under six that are not won yet.** By `tools/fffins.py`, on the same pictures, the
top and the bottom pair in turns, his own two always there:

| bands a pose | the store, six may be away | ...none may | the eight's records in `FFC_FLIP` |
|---|---|---|---|
| 5 | 9,565 | 8,569 | 1,622 |
| 6 | 9,259 | 8,248 | 1,874 |
| 7 | 9,022 | 7,998 | 2,126 |

There are 8,560 addresses in a run (lines 712 to 818), and beside the compose buffer what 3,973 of 4,608 leave: 635, in
strips of 64 at the most. So **seven bands fit by 173**, less what the strips waste, and `FFJ_BYTESV` (1,928 bytes, the most the VGA's
module copies of `FFC_FLIP`) must then go to some 2,400, for the other sprites are 18 bytes each. Or the six are taken away
and brought back by whatever writes his cast from RAM (the plan's 3a), and six bands fit with 300 over. Either is the
table's to choose; both work in the module as it is but for that one constant.

The turns' 18.8KB of RAM were in no budget: with the cast's 55.9 it is 74.8 of the 88 there are.

### 119.8 Bytes and clocks, before and after

| | before | after |
|---|---|---|
| `ffeng`, unpacked | 59,472 | 59,488: `ffp_setup` 16 more; `[ffe_pfp]`'s 8 took a paragraph's slack |
| ...the test engine | 64,368 | 64,384 of a part's 65,024 |
| `ffvga` | 39,169 | 39,249: `ffv_binit` 54, `ffv_v_pose` 37, `ffv_bcln` 27, `FFV_SHOW` 21, and 23 taken out of the bands' two walks |
| `ffcga`, `ffherc` | 42,880, 51,392 | 42,896, 51,408 |
| the spine | 18,762 | 18,764 |
| `FLIPPER.O88` | 80,380 | 80,556; no disk has a cluster less |
| the three tables' code | 12,033, 18,984, 19,008 | the same; two bytes of each say how many names the engine has |

A free-flight step, clocks (`ffe2.py`, `ffk2.py`, `ffs2.py` `--cost`), before and after; the timer falls elsewhere from run to run:

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 3,618 / 3,621 | 3,691 / 3,693 | 3,617 / 3,618 |
| 640K | 3,269 / 3,265 | 3,505 / 3,508 | 3,814 / 3,794 |
| ESCAPEMENT | 3,543 / 3,537 | 3,600 / 3,606 | 3,695 / 3,696 |

Every step: within 14 clocks on all nine.

## 120. EIGHT WAYS (2026-12-27)

The fourth table: an octopus on a surfboard, the sky over the water and the reef under it, and a ball that falls in the one and rises in the other.
Its design is `plans/FLOPPY-FLIPPER-SURF.md` (section 14), its waves `plans/FLOPPY-FLIPPER-SURF-ENGINE.md`; this is waves 1c, 2, 3b and the VGA's half of 3a:
**the game loads it, shows its picture and plays it, every value of every step what its model says; and says, plays and explains what its rule has it**, on the three cards. What stands in for the rest is 120.9.

### 120.1 Its files

| | |
|---|---|
| `EIGHTWAY.FFT` | the table file, by `tools/ffsurf.py` on `tools/ffesc.py`'s terms (71, 112), the VGA's cast and loose things by `tools/ffsurfcast.py` |
| `eight360.img`, `eightvga360.img`, `eightcga360.img`, `eight-720.img` | the game and it, `make flippersurf`: a 360KB floppy for every card (126.17), two by the card, and one of 720KB (125). In no release yet |
| `ffoc.asm` | the program (ffoc: Ocho, whose table it is); a table's own labels are `ffo_` here |
| `ffoca.inc`, `ffocd.inc` | its half of `ffabi.inc`: constants, props, states, holds, paths, events 41 to 93; and the model's state |
| `ffoc.inc` | the step: the sea, the crossings, the move, the waves, what holds a ball and what carries it, the keys over a loose one, the reset |
| `ffocm.inc` | what goes about: the gulls and the thief, the diver, the shoal, the bottle |
| `ffocr.inc` | the rules, and the clocks at a step's end |
| `ffocp.inc` | its half of the frame: where the ball is drawn, the colours |
| `ffocc.inc`, `ffocv.inc` | who looks how and what goes about where (120.16); that on a VGA (120.17, 120.18) |
| `ffocb.inc` | its show by number: the pages, the values, the songs, the effects no event makes, attract's lamps. `tools/ffsurfshow.py` reads it and refuses when a source has another |
| `ffocw.inc`, `ffocs.inc`, `ffocq.inc` | what its displays show and the view that frames a clip (120.11); what is heard (120.12); attract (120.13) |
| `fffin.inc`, `ffturn.inc`, `ffstep.inc` | shared source: its eight flippers (119), the pairs that take turns, and the step's move (`FS_GO`, which was the first half of `FS_MOVE`: the other tables' code is the same bytes) |

`tools/ffsurf.py` types no number of the model's. It refuses the table when an event, state, hold, path, region id, wave's flag or bump's bit is another number in
`osim.py`, when the model has a constant the code does not name or the code one the model lacks, when a prop's first picture on a small card is not the plate, and when the colours do not say every entry of an end's bank.

### 120.2 The step

`surf/model/osim.py` is the specification ([MODEL.md](plans/floppy-flipper/surf/model/MODEL.md) in words), a routine a method and a variable a field, as 113. Beside that:

- **A low byte under each speed.** `[ffs_fx]`, `[ffs_fy]`: a force is a signed word of 65,536ths, `add [f], al / mov al, ah / cbw / adc v, ax`. Nothing else writes the byte.
- **The three drags, and the bob's, are other sums of shifts at each rate.** The model gives a list a drag (`D_AIR`, `D_TOP`, `D_SEA`, `BOB`), and `ffo_setup` writes each as code at the launch, through DS as `ffp_setup`
  writes its constants (110.1): `sar` or `shl`, one after another, and an `add` a term. The most is 23 bytes. So the drag is the model's list and no rate is in the source.
- **What hit the map** comes from the engine's own move, whose word for a thing is `FFEV_BUMPER` or `FFEV_STANDUP`: it is taken off the step's list and the thing says its own (`ffo_hitq`), as `OSim.emit` keeps those two.
- **What a step skips**, and why the answer is the model's: the pinch, the region and the second clamp as 12.5; the flippers between two bands (`fffin.inc`'s two compares, made by the caller); **where the move left the ball**, which only a pinched ball
  goes back to, is kept when something is about to move it (`FIN_PUTS`, and the round things) and not in every step; **the gulls** are asked by whole lines first (`[ffo_gline]`), which change only when one moves.
- **A game's chance** (`seed`) begins with the timer's count as the game does. The test build has it from the host.

**The 8088 was asked for nothing it could not do as written.** No line of the model was changed.

### 120.3 The state

112 values and the step's count, in `ffocd.inc`, `ffstate.inc` and `fffin.inc`. The sides (`fside`), the band, `fdown` and `fon` are `[fin_side]`, `[fin_band]`, `[fin_down]`, `[fin_on]`. A test build's step
logs 250 bytes of it.

### 120.4 What goes about

Places are words of 64ths. In every fourth step one gull moves, and the diver or the shoal; a clip that holds the ball stops the thief, the shoal and the bottle and not the round (`[ffo_still]` is as the
step began; the thief asks the state as it is then, as the model does). A gull's move is two products, a sine and a cosine out of the engine's table.

### 120.5 The rules

`ffp_rules` is `orules`: it reads a step's events in order, and what it raises joins the end; it is entered only in a step that has one. `ffp_clocks` is the end of a step no clip holds; `ffp_tenth` the end of a tenth.
A game is of the Options' number of balls (`[ffe_balls]`), three in the model.

### 120.6 The picture

- **The VGA's plate** is `surf/out/eightways.json`'s, with his two flippers at rest and **the cast as a game begins with it** painted on (`CAST`): whatever comes to write their other pictures keeps what differs from these.
- **The eight flippers** are in six bands a pose (119.7): 8,552 of the store's 8,560 addresses and **702 in the strips beside the compose buffer**, for the six are not there until they are won and have the plate for that. **Six bands
  and not seven**: the loose things share one cell (120.18), so what is beside the buffer holds both.
- **The turning pairs' runs lie behind the regions grid** on a VGA (18,688 bytes; `vga_behind()`, `TURN_SEG`), for behind the colours is the cast's second block: 38,916 bytes and 18,884.
- **The small cards'** plates and flippers are `surf/cards/`'s, whole boxes. A flipper that may be away has four pictures and his two have five; the store has those there are, and `FFQ_SWING4` never asks for a fifth of the six. On a Hercules all eight are behind the regions grid.
- **The CGA's mood** is five pairs of 3D8h and 3D9h by the state: day, a SUNDAY SET, HANG EIGHT's two beats, the deep (126.15). The game over is dark only while its clip plays: the score,
  the best and the letters asked for were hardly to be read in it.
- **Who is in the plate's pose as the picture is laid is the module's to say**: a ring card's lays every box's first. `turn_init` said so of all four of the turning pairs on every card, so on a CGA and a Hercules
  the top arms and the bottom ones held fins nobody had won until 2026-12-27; and `ffo1.py`, which takes each pose from the glass, agreed. It now asks who should be there.
- **The ball** is the beach ball (`surf/ball/SBALL.md`).

### 120.7 The colours (VGA)

The split palette of 111, whose block has places for ESCAPEMENT's groups; this table's go into the same ones, and those it has none for hold no colours. The ends are the same lines, 200 and 424.

| | groups |
|---|---|
| by the module's clock | kelp, anemones, the reef's glow; the lighthouse, the wind, the sun's rays, the propeller, the pennant |
| by the state, a frame each | his skin (35 colours, two groups), the current, the near sea, the light under it, what sleeps in the pit |
| lamps | the fins won, the breath left, the airship's bulbs, the gulls' |
| looks | noon; gold, in HANG EIGHT; the deep, while a ball sinks out of breath |

- **A wave is 36 pictures** of the sea, the current and the light, a tenth of a second each from the horizon, small and big. They are frames behind each group's own round in every look: a group by the state is a byte's number, up to 102 of them. The
  sea has them all; the other two from 0.15 s before the wave is here; the wave that set out first goes before the other.
- **His moods are seven pictures each, a tenth of a second long**, behind the last look's round of his skin's two groups: a blush, white, the stripes of the hunt (`[ffo_feel]`, 120.16). They are every second one of the page's. A splash at the
  line has three of the current and of the light under it, behind the waves'; a wave that is there goes before them.
- **The current's round goes the way the current runs**, so it is the table's to turn and not the module's.
- The table's rounds go by its own steps in 65,536ths of a picture (`FFQ_SHOW`), by the light's own time.
- The state is looked at every second image, as ESCAPEMENT's is.
- `FFV_PAL` wants ES the engine's segment, and `turn_image` leaves another in it.

### 120.8 The checks

| row | |
|---|---|
| `flipper-ways-trace-vga`, `-cga`, `-herc` | `ffo2.py`: 60,000 steps at 140 a second, 40,000 at 120 and at 100, `otrace.py`'s own games: 113 values and every event, no tolerance. Before it boots the three scripts are played by the model, and **the row is refused unless they meet all 58 events between them**, and every state, hold, path and way to lose a ball |
| `flipper-ways-picture-vga`, `-cga`, `-herc` | `ffo1.py`: 1,400 images, both refreshes of each. On the VGA every colour, by the end its line is in. All 34 poses, the three looks, a wave's 72 pictures and the view sent the length of the table at 8, 14 and 24 lines an image are met, or it is red |

**Broken on purpose**: a low byte of the speed changed once (`--break fy`), a mismatch at that step; a band of the clean copies from one address on (`--break shape`), a wave taken to be 1.2 s on (`--break wave`), the coming pair's runs not
written (`--break turn`): each red, and `--break shape` on a CGA and a Hercules too, whose poses are then a byte out. A word that heals itself shows nothing: `--break air` in a full breath does not.

(And of the show: 120.15.)

Allowed, and counted: a colour stands in its old picture until its window has room, 9 images at the most in these; and where a view gives way to its colours (111.2, a view cut by the staging) a fin in the lines it shows
instead stands, whole, as it was left: 16 refreshes. On a Hercules, whose boxes are written after the sync, a stroke that moves every flipper
in the view at once has the last box (often the ball's) still as the image before had it for one refresh: 5 of 2,237. That is a tear on the glass and the
row counts it, only in an image that ran long or whose poses changed, and is red past one in a hundred.
The staged runs put the ball elsewhere, so their late images are no measure of play.

### 120.9 What stands in, and for which wave

| | now | whose it is |
|---|---|---|
| the cast, the loose things, his moods, a splash's light | they are there: on a VGA 120.16 to 120.18, on the small cards 124 (whose skin has no colours to change) | done |
| the camera's lift with a wave | on a VGA, whose picture is all there (`ffo_ride`); a ring card would draw the rows of it | |
| help on a VGA in the first second and a half | his two fins hang down in the picture of the keys: the store's first pose, which is written as the view first comes to them | the module's (`FFV_SHOW`) |
| an EGA | its sea is blue and its moods show (124.1) | done |

### 120.10 Measured

MartyPC; the VGA's are floors (its plain VGA, without wait states). Clocks a step, mean / 95th / worst, `ffo2.py --cost`, 9,000 steps of the script that works both Shifts:

| | VGA | CGA | Hercules |
|---|---|---|---|
| over the sea, nothing near | 5,235 / 8,083 / 11,153 | 5,011 / 8,172 / 11,598 | 5,305 / 8,592 / 14,623 |
| under it, nothing near | 5,543 / 8,070 / 11,866 | 5,878 / 9,004 / 18,155 | 5,940 / 8,886 / 18,309 |
| at the surface | 8,068 / 11,282 / 19,107 | 7,825 / 11,353 / 18,760 | 8,118 / 11,262 / 17,471 |
| over the sea, in a fin's band | 5,900 / 8,667 / 16,448 | 6,087 / 9,432 / 13,415 | 6,589 / 10,022 / 16,141 |
| under it, in a fin's band | 7,214 / 10,446 / 20,210 | 7,465 / 11,122 / 20,883 | 7,432 / 10,584 / 16,398 |
| a gull near | 8,071 / 12,480 / 13,200 | 8,208 / 12,795 / 14,938 | 7,598 / 10,264 / 10,264 |
| a wall met | 9,589 / 15,462 / 18,535 | 9,988 / 17,570 / 20,882 | 9,801 / 14,537 / 21,026 |
| a fin strikes | 15,714 / 19,451 / 19,451 | 16,895 / 22,403 / 22,464 | 17,078 / 21,784 / 23,964 |
| a gull, the diver or a round thing hit | 15,426 / 19,542 / 19,542 | 16,004 / 19,722 / 19,722 | 15,859 / 20,745 / 20,745 |
| a thing of the map hit | 17,007 / 23,755 / 23,755 | 17,225 / 28,050 / 28,050 | 15,881 / 20,066 / 20,066 |
| carried, held or waiting | 1,933 / 4,179 / 9,419 | 1,927 / 4,222 / 9,412 | 1,940 / 4,037 / 12,188 |
| a step that ends an image (one in four) | 7,764 / 10,923 / 19,542 | 7,534 / 11,696 / 27,230 | 7,501 / 11,582 / 23,964 |
| every step | 6,024 / 9,825 / 23,755 | 5,531 / 10,138 / 28,050 | 5,647 / 9,986 / 23,964 |

ESCAPEMENT's free flight is 3.5k (119.8): the sea's low bytes, three gulls, the clocks at a step's end and what moves every fourth step are the rest. Most of the script's steps lie in a band, for the four bands are 251 of the table's lines.

| | VGA | CGA | Hercules |
|---|---|---|---|
| the table's room in the engine, 35,328 bytes: code 10,492, no zeros; the head | 11,028 | 8,674 | 8,662 |
| ...with the show: code 17,050; the head | 11,274 | 8,920 | 8,908 |
| ...left, of 13,808, 16,162 and 16,174 | 7,004 | 9,358 | 9,370 |
| a launch at its most, KB, the window's part among it / with the spine, before the show | 349 / 371.5 | 337 / 359.5 | 397.5 / 420 |
| ...with it | 376.5 / 399 | 364.5 / 387 | 425 / 447.5 |
| ...in play, with the spine (a VGA's staging buffer has gone back) | 335.5 | 387 | 447.5 |
| `NEEDKB` | 295 | 283 | 344 (310 since 122.4) |
| late frames of 1,536 replayed (`ffo2.py --late`), at half refresh, before the show and with it | 6, 8 | 0, 2 | 2, 9 |
| ...at every refresh | 51, 96 | 14, 22 | 16, 71 |
| Enter to the first frame, s, of it in reads and unpacking | 21.0: 7.5, 7.6 | 11.9: 3.7, 3.7 | 13.9: 4.1, 4.4 |
| ...with the show | 23.7: 9.3, 8.5 | 14.3: 5.1, 4.7 | 17.1: 5.9, 5.2 |

With the VGA's cast (120.17), measured by `ffmem.py` with 454KB free at the desktop: a launch claims 287KB at its most of the 332 it may, so 45KB are over, and 46KB in play; `NEEDKB` 331. Code 21,202 bytes, of it the rule 2.2KB and
the VGA's side 1.7KB; 2.1KB of the table's room are left on a VGA, 5.2 on the small cards. Enter to the first frame 31.3 s: 13.8 in reads, 11.3 unpacking. The file is 61 clusters more.

As it is played (`ffplay.py`, 123; three games of the same seeds, half refresh), without the cast and with it, all else alike:

| | flips with a late image | late of 100 in a flip | ...and besides | the worst second |
|---|---|---|---|---|
| a card that holds the bus 2 clocks a byte (PVGA1A) | 67%, 79% | 9.8, 12.0 | 0.3, 3.1 | 0.82, 0.78 |
| ...6 clocks (OTI-037C) | 84%, 86% | 16.0, 15.9 | 0.6, 3.7 | 0.73, 0.81 |

What it takes is taken outside the flips: a flip's image has 1k clocks more of it at the usual and at the late ones, the rest 11k more at the usual. **Not done, and why**: that its time is no part of what an image needs (`[ffe_dtk]`, as
a display's is not) gave the model its steps back and 87% of the flips a late image for 64.

(ESCAPEMENT by the same count: 390, 411.5 and 482.5KB at their most.) The show is 27.5KB of it: 22.7 of clips and pages,
in the regions grid's claim, and 5.1 of songs and effects behind the map.

### 120.11 The displays

What is said, played and heard, and when, is `surf/oshow.py`'s, a port in whole steps of the played page's; `ffocw.inc` is that file. `clips/OWORDS.md` has every page.

- **One canvas for two displays that say different things.** The blimp says what to do next, by turns with how it stands and a hint; the television has its own face, `stand`. No view has any of both (they are 372
  lines apart), so the canvas is the one's the view is coming to: `[ffow_side]` changes half way between the last view with a frame's worth of the one and the first with as much of the other, six lines either way.
- **A message** is a page, its time, a rank and a figure. The newest takes the place of the one that is up unless that ranks higher and has not been up a second. Its time runs while some of a display is in the
  view, or when it has waited three seconds for one; never under a clip.
- **An image's clocks are run once an image** (`ffow_tell`), by whoever asks first: the display's look, or the sound's at the frame's end where the display had no time for one. So the rule and the guest are one to the
  step whatever the frames had time for.
- **75 pages, 2,843 bytes, and ten clips, 19,867**, in one claim with the regions grid.
- **A clip plays only while the model holds the ball**, or as it sinks out of breath, or when the game is over, and `ffow_clipq` gives its first step by the model's own count of the hold: none begins late and none is
  cut. Half of the holds begin with no event, so a clip is asked for as the ball's place is (`ffow_start`), before the image's camera.
- **THE VIEW FRAMES IT** (43): the display the model says it is on (`[ffs_clipon]`), whole with its frame round it, and with it the place the ball will come out of; where no view has both, the display alone, and the view
  leaves for the ball when there is only the time to be back. ON THE PELICAN the view has the blimp's display whole over him, for its six bars are his breath. The game over, it stands on the display it ended on, where the
  letters are asked for.
- `ffshow.inc` has what this and ESCAPEMENT's do alike: a turn with no time (115.5), the end's rotation, the camera sent to a line. ESCAPEMENT's code is the bytes it was.

### 120.12 The sound

`surf/music/`: three songs, each in two dresses that share every beat, the band and under the water; six stings; 76 effects. The bank and the songs are 11,166 bytes behind the map.

- **The song is the state's** (28, as 640K's): one number a change, and the spine cuts away from the table's own and comes back to where it was. `sfx.map`'s `cut=` and `back` are that.
- **Two order tables a song and no third**: `[ffe_fit]` is 0 or 1, and `tools/ffsurfshow.py` refuses a song with another number of them (115.2 has why it matters).
- **The dress** is the sea's when the ball has been deep for 0.18 s, loose, held or sinking; when the game is over; and in attract.
- **Three shapes ESCAPEMENT's map has not**: `after=NAME`, an effect that waits till the channel is idle, is bit 6 of a pair's priority and goes out as the frame's DI (88.1); `NAME@frame` is one of the effects no event makes, asked for
  at that frame of the clip (`ffos_at`); and an event with no sting that takes away the one before it (`BALL`: the extra ball is played, nothing is lost).
- **What no event says is asked once an image, behind what its events said**: the pelican's breath, the ball's last three seconds of it, an edge that has nearly got it, a mode's last five seconds. `oshow.py` asked in every
  step; it was changed to this, and 4 images of 35,000 sound another effect.

### 120.13 Attract, and the scores

The engine's (64), over 640 lines. **He dreams that he finds his fins**: each leg of the pan he has one more, and with all eight the light is HANG EIGHT's; then again from his own two. It is the model's state that is dressed up, as ESCAPEMENT's is
(115.4), so the flippers are on his arms as a game has them. A wave sets out as each leg begins, small, small, big, and the current turns. The lamps are four groups (`oshow.py groups()`): his fins filled one by one, the airship's bulbs
round her, the gulls one after another, the breath's bubbles that go and come again. Six pages, three seconds each, and the engine's own of the three best. The table's own song, in the sea's dress. A game waits 12 images at least, the
state is a new game's as the view leaves, and it leaves for the blimp's display. Scores, letters and the game's end are the engine's (95).

### 120.14 The help pages, and the options

`surf/ohelp.py`: eight pages, on 116's two rules. The keys; the sky and the sea; the fins up here; the fins down there; the dunk and the breath; HANG EIGHT and the SUNDAY SET; waves and friends; lost and saved. The numbers in the words are held to the
model's source. 3,645 bytes, read when H is pressed.

**A run of colours nobody has wants a time.** Help wakes every run there is of the end it shows (116.1), and one of no ticks is due for ever: H hung the game on a VGA. The block's empty run has 255.

**The tilt.** The model has neither tilt nor nudge, so the options grey theirs for this table and say so, and the keys' second line says the table is not nudged. It is one bit, `FFT_NOTILT`, over the byte of the head that has a launch's first read,
which the window keeps with the picture already (93.5): 180 bytes of the window's part, 2 of the spine. An older game reads that byte as too much and takes its own.

### 120.15 The checks of the show

| row | |
|---|---|
| `flipper-ways-rule` | `oshow.py`: seven games of the model at the three rates: every event, clip, effect, sting, page and song in each dress, on the host |
| `flipper-ways-pages` | the pages as packed against `owords.py`'s drawing; the songs' dresses |
| `flipper-ways-show-*` | `ffo3.py`: one game of 250 s, 83 times staged, with the rule in step with it and told the guest's own view: 8,564, 7,341 and 6,117 images. What is said, its time, the turns, the side; the words' dots; the clip and its frame; the display whole in the view but for the way there and back; the glass; every effect, sting, song and dress. Red with `--break page`, `side`, `clip`, `view`, `dress`, `after` |
| `flipper-ways-music-*` | `ffo5.py`: the sequencer's whole state against `osfx.py`'s model, both arms |
| `flipper-ways-attract-*`, `-help-*`, `-first-key-cga` | `ffo4.py`. Red with `--break lamp`, `leg` |
| `flipper-ways-scores-cga`, `-whole-game-*` | the engine's own, over this table |

In that game every page, clip and effect is met and no image is another's. The words are over half a second behind in one image of 8,564 on the VGA and none on the others; two clips of 13 there are up an image late, in a long image; five since the VGA has its cast (120.17). The display was whole in
100% of `pearl`'s and `flat`'s images, 84% of `hang`'s, which has the furthest to go.

### 120.16 Who looks how, and what goes about: the rule

**`surf/ocast.py` is the rule and `ffocc.inc` its port**: told the model's events in each step and asked once an image, it says a pose for each box, a picture and a place for each loose thing, his mood, what the lamps have and how far a wave lifts
the view. `ffsurf.py cast_check()` refuses when the two have another name, timer or line of the lift. `ocast.py --selfcheck` plays games until all 117 poses, pictures and moods have been met.

- **A pose stands two tenths of a second at the least**, but for those that come at once (`URGENT`: a blow, a throw). He blinks and looks about by the same clock.
- **His eyes are back before the view is.** A ball that has been deep has his head swing down in four pictures, from the left or the right, on the ball's side; the face above goes for as long. **It is back from the moment he turns round**, wherever the view is: when the ball will be at the surface in half a second, or the view goes up. On a VGA
  that is a third of a second's drawing and goes before all else, in a flip's images too (`[ffov_eyes]`). **His face goes only when the small head is to be seen, and that goes only when the face above has all of its eyes** (`ffov_boxes`, `ffov_try`): for as long there are two heads, and a view of one without eyes and nobody under the board has the row red past three images together.
- **What strikes is felt**: the pelican flinches with a puff, the boy's hat goes over his eyes, the clam shuts, the moray stares and then goes in, a gull and the diver have a picture of being hit, and each who gave his fins away stands without them.
- It has no clock but the model's steps; images that were not asked make its timers longer and nothing else, 16 steps at the most a time.

### 120.17 The cast on a VGA (`ffocv.inc`, `tools/ffsurfcast.py`)

**Section 126 took its place** (2026-12-29): the owner played it, and everybody changed in strips. What is said here and in 120.18 of the VGA's writer is how it was.

Eight boxes of section 121's writer: his face (16 poses; none is one), the pelican (12: with his fin, without, fed), the boy (12), the clam, the moray, the boat with the gold, the gondola, and what a gull let go. 60,800 bytes are the launch's claim,
18,884 lie behind the colours; both ship packed, 50KB. What a flipper's place has of a box is cut from it, and **the fins' own poses have the feet of whoever wore them, bare** (`worn()`): there a won fin leaves them.

- **Nothing of it is in the images of a flip or a strike** (`ffov_quiet`, `[ffe_quiet]`): twelve images from a Shift that goes down in play, four from a blow, and none while steps are owed or in a long image. The colours wait with it: six images from a Shift at the least, nine at the most.
- **By turns**: in one image of three who looks how is asked, and the colours are told; in the other two a loose thing is made again. Each looks first at what is left of the image (`ffov_time`), less what a clip or a page being drawn may take.
- **Who has begun to change is made whole first** (`ffov_write`): 5 to 31 pieces, a tenth of a second to a third, and a box is gone on with till it is whole. When all that is left lies under something it is asked again after four images (`[ffov_shy]`), for the
  birds want those. A blow is felt for eight tenths, since the first two or three go by before anything of it is drawn; in a long image nothing is, so one that keeps striking the pelican is seen to have struck him late.
- **The beam**: a piece is written when the beam is past its last line and not back at its first before it is done, or not yet there by 18 lines (`CST_GRDA`: a timer's tick and the music's in it). Before 2026-12-27 a piece at the view's top could be begun as the beam left it
  and be met by the next refresh. Two or three refreshes in a thousand still have a line of one as neither picture.
- **What lies under the ball or a bird waits for it to be gone.** The writer can write it with care, but waits for the beam first, and at half refresh that was 60k clocks and a late image each time (`CAST_SOFT`). So the ball is in the pelican's pouch
  while he draws breath, and is not drawn.

### 120.18 The loose things on a VGA

Eight slots: three gulls (three wing beats and a blow, three faces; the first is the thief with his ice cream), the diver, the shoal, the bottle, one for what goes with the ball or falls (a splash, the spout, a wave's crest, the flat ball, the drop, the
cone), and his head under the board. 60 pictures, 16,719 bytes.

- **A picture is a list of parts** (`FFLP_PARTS`), each a stream of section 121's tower: three gulls are one body a beat and a face each. It stands on whole addresses, the nearest.
- **One cell for all of them**, and one place each for the plate under it: a thing's asking pays what the last one's still owes. `FFLO_HALF` makes the cell in one image and `FFLO_REST` shows it in the next, for an image that has not the time for both.
- **No two may lie on one another**, for each keeps the plate under itself: the one that would come over another's stays where it is, its wings going, till that one is by (`AL` = 2). Two gulls' boxes meet in 2.4% of the images of a game, for half a second.
  One that has gone further than its cell holds is away and there in its next asking (`AL` = 3).
- **One the view leaves behind goes**: it would lie on his face or the pelican, and what is under it waits for it to be gone.
- **One by a flipper that moves is taken away in the same image** (`ffov_fins`) and is back when the images are clear: it would have holes, and would put back a plate with the old fin on it.
- **They are smaller than the page's**: a gull is 32 pixels across for 42, the diver 44 for 54, the shoal 42 for 50, the splash 44 for 62. One move of a page's gull was 48k clocks on a card that holds the bus, of the 35k an image has over.

### 120.19 Its checks

| row | |
|---|---|
| `flipper-ways-cast-vga`, `-cga`, `-herc` | `ffo6.py`: the rule and its port side by side, image by image, over 120.15's long game: every box's pose, every thing's picture and place, the lift, the mood, the lamps. Red with `--break face`, `gull`, `peek`, `feel` |
| `flipper-ways-stage-vga` | `ffo1.py vga --story`: the same game on the glass, one image in four judged, every colour: the plate, each piece of the cast in the picture its writer says it has, the flippers, the loose things, the ball. It is red when more than three of the nineteen things that are felt or fall are never whole in a view (`MUST`), and when a view has his head without eyes for more than three images. Red with `--break piece`, `fins` |
| `flipper-ways-picture-vga` | its 1,400 images are judged with all of them there too |
| `flipper-ways-rule-cast` | `ocast.py --selfcheck`, on the host |

Allowed there, and counted: a piece the beam came upon half written, one refresh of two hundred at the most; a refresh with the view before it at a cut of the view (the staging's: play has none), four at the most; a wave shows 45 and more of its 72
pictures, for the colours are told in one image of three.

**What the glass found that the rule's own check could not**: two gulls that crossed left a piece of one another, a fall longer than the thing was high left its trail, a fin won under a gull left its tip in the air, and a thing half made was gone till its
other half.

### 120.20 What a second look at it found

- **A fin's place showed the other pair's store, and kept it** (once in twenty of the stage's runs: 900 pixels at the top left fin's, from a cut of the view until it moved again). The two pairs that take
  turns (119.5) were read in full when one of them was to show another pose than the engine had last seen of it. But a flipper that owes the glass a pose, with a box of the ball's patched to that pose, and is then asked back to the one
  it shows, is owed WHOLE by the module, though its pose is the old one: the lot of them do when the fins are lost with the view at the other end. It was drawn from the three runs that image had written and the other pair's rest: the picture that
  was kept of it is that, to the pixel. **Who owes is the module's to say**: `FFV_PUT` with no words answers it, and every run goes in when a flipper of the pair has lines owed in the view. The engine's own list of poses is gone. And
  where the patched box came from: `ffv_dues` had a flipper that waits OUT of the view among those near the ball when the ball's old box lay on it, which at a cut of the view it does. The patch was read of the store, which has the other pair's by then, and a scrap of four lines stayed on the glass
  (`flipper-cast-vga`, once the engine told a flipper out of the view nothing, 123). One that waits is in no box of the ball's now: it stands as it was till the view comes, and the box keeps what stands. The
  stage's row makes the state at every cut of its view (`ffo1.py --story`; red with `--break owes`).
- **A second head for a blink.** His head under the board came when the ball had been deep for an eighth of a second, and went as soon as it was on its way up: a ball that bobbed under the board brought it for two images, and on the VGA, where an image that
  has no time puts a loose thing off, as late as the ball lay on the board again. He begins now only when the ball will be at line 398 or deeper in half a second (`FFOC_SINKS`: 98 looks that end in sight in an hour of play for 127), and what was seen stays over half a second
  (`FFOC_HELD`, 80 steps; none under 0.57 s, 21 were). On the VGA he is drawn first only while he is on his way down, and once there stands 18 images (`FFOV_STAYS`) whatever the rule says, but for a fin that moves. His face above does not wait for him: when the ball is
  back within that half second there are two of him, 5 seconds in an hour. `ocast.py --selfcheck` refuses a shorter one.
- **Three images of a hundred were late with no flip near** (`ffplay.py`'s "rest": 3.1 on a PVGA1A and 3.7 on an OTI-037C, 0.3 and 0.6 before the cast). They were images with TWO of these jobs in them: the writer, or who looks how, and then the colours behind it, 19k to 25k
  clocks that were not asked whether there was time for them. The colours go by themselves now (`ffo_due`): when three images have gone since they did, behind who looks how if that left them the time (`FFOV_COLS`), in an image of their own at the fourth (the third with a wave on), at the sixth while one is
  changing; and whatever the time at the eighteenth. And the image in which the view leaves an end of the table has none of any of it: the module puts the other end's 80 colours together in it, 14k clocks (111.2). Measured over the same three seeds: **0.5 and 1.1 of 100**;
  in a flip 7.7 for 11.2 and 15.3 for 15.9. (With 123.6's second round in: 0.8 and 0.9; in a flip 10.3 and 7.6; flips with a late image 56 and 51 of 100.) An image whose turn it was to ask who looks how, and that has not the time, makes a loose thing go on instead of nothing. Over 2,400 images of the staged game the birds are there in 67 to 69 of 100 in which they
  should be, the diver in 72, and a change is under way in 47 (before: 72 to 75, 73 and 46). (Half a second without a look is more than one round of the current's frames, and one was all that was taken off: a frame past the last, whatever colours lie there. It was so before, in a
  run of long images; it is taken off till it is in the round.)
- **The spray under a ball in the last lines of the deep was written past the table's foot**, ten lines of it, into the compose buffer and the cells. A loose thing that is not whole on the table's lines is not there now (`ffloose.inc`), as one that is over its side never was.
- **Two-pixel stripes of blue in his eyes, for as long as they stood**: `FFV_LOOSE` left the card in the latches' write mode when it was asked for a thing that is not whole on the table and was not there - a gull coming in at the side in half of its askings. What is next written "in write mode 0, as it is found" -
  a piece of the cast, a run of the turning pairs' store - was then the latches' four pixels all over. The ball's own box puts the mode right behind it, so it took a ball that lay still.
- **The view of one end in the other end's colours, for one refresh** (13,900 pixels; one run in four of the stage's, always at the cut of image 6412, and in play whenever a ball leaves the top for the deep and the image has just that much work): the engine sees that the blank has not begun (`ffe_vout`) and asks for the
  flip; `ffv_sflip` first puts the new end's bank together, 14k clocks; the blank begins in that time, its sync takes the OLD line, and the engine, finding the card in the blank, has the first 44 colours written. `ffv_sflip` waits a blank that has begun out before it writes the line, whatever it did before: the
  image is a refresh late, as it was. ESCAPEMENT's crossings go by the same code. `flipper-ways-race-vga` holds the engine to that place: 10 of 100 wrong without the wait, none with it.
- **The show's row and a long image** (123.6): in one the port asks for no song and for none of what no event says, and what is said has its time go on only if a display was looked at in it. `oshow.py`'s `image` has `hears` for that, and `ffo3.py` tells it which images were so: every image is the rule's again, sound and words.
- **One run ended with an image that never ended**, some 80 images after the fault of the first point, and it is not known why. Looked for since: that game and parts of it 52 times over on the build it was seen on, with that fault made at every cut, and
  17 more games on a later one, nine of them played by `ffplay.py`'s player at three speeds of the bus: 420,000 images and it did not come again; and every loop of the cast, the loose things and the turning pairs read for one that a beam, a clock or a list could keep going: each has a
  count or a clock that runs out. `ffs1.follow` tells where the guest is, what the interrupt controller holds, its stack and the writer's words if it should (`wreck`), and keeps the memory.

## 121. What stands in one place and changes its picture (VGA, 2026-12-27)

EIGHT WAYS has five characters who never move and change their face: his own in fifteen, the pelican in five, the boy, the clam and the
moray in three and four. As poses of the VGA's store they are over 60,000 addresses and the store has none left. So their poses are
kept in RAM and written over the plate where they stand, in what an image has left before its sync. The other tables have no such
chunk and pay nothing in a frame but one flag's test.

### 121.1 The names

| | |
|---|---|
| `FFC_CAST` (30) | the chunk, the VGA's, last of what it reads. Blocks `FFCB_*`: boxes `FFCX_*`, pieces `FFCP_*`, the pictures' streams |
| `tools/ffcast.py` | `Box(name, poses, sprite)`, `clear_of(boxes, others)`, `build(boxes, room, second)`, `checked(...)`: poses in, blocks out, and played back |
| `tools/fftable.py cast_chunk()` | the hook a table's tool fills: the first block. The second it puts behind what else is in the palette's segment (`FFL_BALL1` of a table with two ends, else the ball's) and gives its place |
| `apps/flipper/ffcast.inc` | the writer, in the VGA's module |
| `apps/flipper/ffcastq.inc` | a table's side: `cast_init`, `cast_image`, `cast_ask`, `cast_fin`. Its head says who calls what and when |
| `FFV_POSE` with AH = `FFV_CAST` | AL = a box, DL = its pose; AL = 0FFh once an image |
| `FFV_HALF` with CX = 4 | the engine's rows ahead (section 90), asked of any card whose block has `FFKF_AHD` |

**A table with a cover has no cast**: the writer lies in the map's room, as the palette by state does (60.8). `tools/fftable.py` refuses the two together.

### 121.2 Pieces, and any pose after any other

A box is cut into PIECES: sets of up to 90 addresses in a band of lines, no address in two. A piece has its PICTURES, each different one
kept once, and a pose is a picture's number for every piece. To go from one pose to another is to write the pieces whose number is another.
Which pose came before does not matter, and a pose asked for while the last is half written needs no care: what counts is what each piece
shows (`[cst_shown]`) and is to show (`[cst_want]`). `ffcast.py` groups the addresses by which poses are alike there, so that a
change of the eyes alone writes the eyes.

A picture is a stream of two-byte items that a tower of straight code runs: first each address's commonest colour to all four planes at once, then a
plane at a time the pixels that are another. **An address costs about 106 clocks, all in** (700 pieces measured); the plan had 64, which was a long run's.

| EIGHT WAYS' own, as painted | poses | pieces | addresses | a change, mean / most |
|---|---|---|---|---|
| his face | 15 | 23 | 774 | 50k / 79k clocks |
| the pelican | 5 | 32 | 1,620 | 118k / 173k |
| the boy | 4 | 17 | 615 | 60k / 70k |
| the clam | 3 | 16 | 966 | 70k / 100k |
| the moray | 4 | 11 | 431 | 28k / 45k |
| a flipper won or lost | 2 | 3 or 4 | 181 to 238 | 19k to 25k |

The five are 104 pieces in 55,468 and 13,318 bytes.

**Not built: straight code for each picture** (31 clocks an address by the plan's trial). It is 1.6 times the bytes; what lies under a ball has to be
split from it, which code cannot be; and on kern_mega it needs a code selector.

### 121.3 When a piece is written, and what is seen between

**No shipped table uses it** (126): a picture written piece by piece is seen in pieces. It is kept for its test table.

`ffe_ahead` gives what a frame has left, less `FFE_AHMARG`, and calls until there is none. In a call: the boxes in the view first and top down, then
those out of it; of a box, its pieces top down; three pieces at most, and none that the counts left do not hold (`FFCP_COST`).

- **A piece is whole or not begun.** It is one stretch of 2k to 10k clocks, not begun when the beam is on its lines or would come upon them. So no
  refresh shows part of one. What can be seen between two images of a long change is a line across the box, new above it and old below, for an image or two.
- **Out of the view** the beam is not asked, and the box is right when the view comes to it, or is the first thing written when it does.
- **A box over a flipper's place waits for it** (`FFCX_SPR`): a pose the flipper still owes the glass goes first.
- **Where the ball or a loose thing lies the glass is not the plate**, and a piece under one waits. After `CST_WAIT` (6) images of that it is written WITH CARE, one an image,
  as an image begins: what lies on it is taken off - its lines of the piece's are kept, those it keeps of the plate put there - the piece is written
  as any is, what is there now is what each keeps of the plate, and what stood there stands there again. The ball is composed anew in the same image and a
  loose thing made anew by the table's call (`[cast_hit]`). 6k to 13k clocks a piece. The beam is waited for, up to 40 lines, since a ball at rest finds it at one place in every image.
  When nothing has been written for 16 images it is waited for as long as it takes: a late image, and never part of a ball. Two loose things on one piece: it waits till one has moved.
- **For the rest of such an image, a refresh or two, what is round the ball inside its box (28 x 28 pixels) is the old picture.** The ball itself is whole.
- An address belongs to one thing. **Where a pose and a flipper write the same one, the pose is cut there** and the tool says so (121.4).

*(The first way read the stream item by item and asked of each what it lies under: 17k to 84k clocks a piece, an image late each time.)*

Asked for on the test table with the ball in play, half the poses are whole 6 images later, nineteen in twenty within 25 to 35, the longest 81: a pelican with the ball about him.

### 121.4 Where EIGHT WAYS' own art shares addresses

The pelican's poses and the bands of the fins `left2` and `left3` have 83 addresses in common (lines 109 to 203), the boy and `right3` 7 (lines 105 to 107).
Counted on the host in all 57 pairs of poses, and looked at: **`pel-throw` loses the tip of his bill (71 to 225 pixels, lines 109 to 127) whatever `left3`
does, and that is seen.** `pouch2` loses 23 to 59 pixels of its under edge (lines 200 to 203), `boy-cheer` some 20 of a hat's brim (105 to 107): one looks for them. The other
six lose none. The three want the artist: the bill under line 127 or clear of the fin, the pouch and the hat four lines shorter.

**Which of 119.7's two ways brings back a won fin.** By this writer a fin is 1.6KB of RAM and 19k to 25k clocks of an image's slack, in 3 or 4 pieces that may lie in as many images, so it is
seen to grow. By seven bands a pose it is there whole in one refresh out of the store, for some 500 bytes of `FFJ_BYTESV` that every table's VGA module then has, and the store's 9,022 addresses leave
the loose things' cells 465 to find beside the compose buffer, where 635 are. **Seven bands is the better one**; the writer does it (`cast_fin`) if the store should want the room.

### 121.5 The launch's buffer, and the help pages

**The cast lives in the claim the launch reads the plate through.** `FFC_CAST` is the last thing read into it, unpacked at its front, and the claim is
not given back (`ff_castin`). So a launch asks for nothing more at its most, and what is free in play is 64KB less. A table without the chunk gives
the claim back as before.

**Help wants 64KB of its own on a VGA** (66.3). It asks the heap first, then drops the shell; only when both fail does it take the cast's claim, which is
read again as help shuts. Then the module has no cast in between (`FFHV_CAST` with 0). When it cannot be read - the disk has gone - the
characters stand as they are, nothing is written, and the next help or new game asks again. Shutting help is 0.2 s, and 4.5 s when the cast is read again.

### 121.6 What was found on the way

- **A flipper asked back to the pose the glass has whole still owed it.** With two pairs that take turns in one place (119.5) a ball beside it was then given bytes
  the store had not got. `ffv_v_pose` drops the debt now; on every table that is one compare in an asking that changes something.
- A flag tested after `DEC BX`, not after the OR it was meant for, kept every piece from being written under a ball, and the check that broke that path
  on purpose stayed green. The check counts those writes now, and fails with fewer than ten.

### 121.7 The test table, and the checks

`tests/flipper/ff8cast.asm`, `ff8castt.py`: section 119.6's table with EIGHT WAYS' five characters as painted, and the last four flippers won and lost by
the same writer. On no disk that ships (`make build/fftest/eightc-t720.img`).

| row | holds |
|---|---|
| `flipper-cast-vga`, `flipper-cast-every-vga` | every colour of 1,536 images at each rate, the keys worked, the view sent about, a ball held on a box that changes: each piece whole in the picture it had or has. 0 wrong; 47 and 50 pieces written under a ball (132 in a run of 2,523) |
| `flipper-cast-cost-vga` | 700 pieces timed on the guest against `FFCP_COST`: 1.01 of the tool's price in the mean; 13 over it, each by a timer's tick |
| `flipper-cast-help-vga`, `-short`, `-lost` | help over a cast half changed: its own claim; the heap full, the cast's lent and every byte back; the read failing, and a second help |
| `flipper-cast-tool` | the blocks played back on the host, 1,120 changes |

**Broken on purpose**: the beam not minded (`--break beam`), 63 of 552 images wrong; what the ball keeps not taken anew (`under`), 317 of 750; a piece said to be written and not (`want`), 433 of 453.

**The test table is over a frame by itself**: its loose ball, eight flippers and pairs in turns are late in 56 of 297 images with no cast (119.6), and 241 of 1,536 with one that is asked for a new pose every
fourth image. What EIGHT WAYS' own frame has to give is to be measured on it.

### 121.8 Bytes and clocks

| | before | after |
|---|---|---|
| `ffvga` | 39,249 | 39,313: the writer lies in the map's room, `FFH_ROOMV` 8,192 -> 6,656 for it (the longest pages are 4,931 and a kilobyte of notes) |
| `ffeng`, the test engine | 59,488, 64,384 | 59,520, 64,416 |
| the spine | 18,764 | 18,536, with 122 |
| `FLIPPER.O88` | 80,556 | 82,977, with 122 |

A table without a cast: one flag's test an image on a VGA, one compare in an asking for a pose that changes.

## 122. The ball on the ring cards, kept once (2026-12-27)

A Hercules with 454KB free could start none of the three tables: 430 is left there and they asked for 433 to 465. The ball was the biggest thing a launch
held, every frame at four shifts.

### 122.1 The Hercules

- **A roll frame is as the file has it** (`ffball1.inc`), its bytes turned once at `FFV_INIT`, and is shifted while it is laid: a row is two words in, a mask kept at its four shifts, five
  bytes out (`FV_RR`).
- **A blur frame is laid from STRIPS** at its four shifts (`ffv_bmake`): runs of rows of one shape, only the words that hold something. The four shifts of all 24 are 19.9KB where they were 30.
- **Not whole, or under the cover**, a frame is first made in a buffer at its shift (`ffv_shift`) and then laid by the code the CGA has (`FV_LAY`). It is kept there: a ball that stands is made once.
- The poses ride behind the ball in the one claim (31).

Clocks to lay a frame, ESCAPEMENT, a replayed game, mean:

| | before | kept once | with its shift ready (122.3) |
|---|---|---|---|
| a roll frame, shift 0 | 5.6k | 5.8k | |
| ...1, 2, 3 | 6.3k, 6.5k, 6.5k | 8.2k, 9.5k, 8.3k | 6.5k |
| a blur frame | 6.6k to 7.3k | 5.6k to 6.6k | |
| a roll frame under the cover | 11.3k to 12.2k | 15k to 19k | 13k to 15k |
| a blur frame under it | 12.6k to 13.7k | 25k to 28k | |
| the whole compose | 20.9k | 22.7k | 21.6k |

### 122.2 The CGA keeps its four shifts

Built the same way and measured: a roll frame 1.0k to 1.9k clocks more, and ESCAPEMENT's flips had 15 to 19 late frames of 216 where they had 10 to 14. A CGA has
the memory and has not the clocks, so its module makes the four shifts out of the file's one (`ffball4.inc`), which the spine did before: 58.7KB as it was.

### 122.3 What memory there is to spare has shifts ready

Shifting costs an image about 1.7k clocks in the mean (3.0k at two pixels, 1.9k at one, 1.7k at three). At half refresh, which is what the game picks for a
4.77 MHz Hercules, that changed nothing that could be counted. With the ball at every refresh the replayed games were later by 2.3 to 3.9 images of 512, ten runs a side:

| late of 512, at every refresh | before | kept once |
|---|---|---|
| Event Horizon | 19.5 +- 3.6 | 22.4 +- 2.5 |
| 640K | 17.1 +- 2.1 | 19.4 +- 2.0 |
| ESCAPEMENT | 55.6 +- 3.8 | 59.5 +- 5.0 |

So **the last claim of a Hercules's launch is for speed** (`ff_ballmore`, `FFL_BALL1`): the 128 roll frames at one, two or all three shifts, 16KB each, the dearest first, as
many as leave 8KB free. No launch is refused for it and `NEEDKB` does not count it. A shift that is ready is laid by a row's code of its own (`FV_RS`).

| late of 512, eight runs | before | with what a 640KB machine has ready |
|---|---|---|
| Event Horizon, at every refresh | 19.5 +- 3.6 | 18.1 +- 2.5 |
| 640K | 17.1 +- 2.1 | 17.6 +- 2.1 |
| ESCAPEMENT | 55.6 +- 3.8 | 53.9 +- 3.7 |
| the three at half refresh | 0.0, 3.0, 5.5 | 0.1, 3.0, 6.5 (+- 2.5) |

EIGHT WAYS, late of 1,536 (`ffo2.py --late`, three runs), before / after: half refresh 7, 6, 3 / 6, 4, 6 on a VGA, 1, 1, 1 / 2, 1, 1 on a CGA, 9, 8, 9 / 9, 7, 9 on a Hercules; every refresh 96 / 98, 22 / 21,
72 / 76 in the mean.

**The flips are to be counted from several places** (`fffeel.py`): the 20 flips run the same course each time, so eight runs from one place say how that course falls against the refresh and no more. One such place had a
CGA's at 13.0 before and 16.6 after with the same code laying the ball, a Hercules's at 17.1 and 10.3. From ten places, late of 216, before / after: a CGA 7.2 / 6.4 (640K, half refresh) and
14.9 / 14.9 (ESCAPEMENT, every); a Hercules 4.2 / 5.2 (+- 2.6) and 15.1 / 15.0.

### 122.4 What a launch asks for

`NEEDKB`, and a launch with **454KB free at the desktop** (`ffmem.py`, MartyPC, kern_big; the spine is loaded out of the 454, and a launch then has 430 with the engine and the module still to come):

| KB | `NEEDKB` before | now | free in play | |
|---|---|---|---|---|
| Event Horizon, VGA, CGA, Hercules | 288, 322, 408 | 284, 322, **342** | 129.5, 60, 21 | the Hercules has one shift ready |
| 640K | 302, 284, 376 | 302, 284, **314** | 110.5, 64.5, 32.5 | two |
| ESCAPEMENT | 286, 306, 408 | 286, 306, **344** | 127.5, 71.5, 18 | one |
| EIGHT WAYS | 295, 283, 344 | 295, 283, **310** | 148, 66.5, 36.5 | two |

**The first three start on a Hercules with 454KB, where none did** (465, 433 and 465 with the engine; 399, 371 and 401 now). EIGHT WAYS did by its file's figure, which was short: with
its show in, a launch took some 367 by the count of `NEEDKB`, not 344. It takes 304 now. The ball is 31.2KB where it was 93.3, and a claim fewer than the eight an owner may
hold, which the ready shifts then take. With 380KB free the window says "needs 401K, has 357K" and asks the disk nothing.

| | before | after |
|---|---|---|
| `ffherc` | 51,408 | 51,872 |
| `ffcga` | 42,896 | 43,168 |
| a launch on a Hercules, Enter to the first frame | 17.6, 16.7, 20.2 s | 17.5, 16.4, 20.0 s |

### 122.5 The checks

- `flipper-ball-cga`, `-herc`: what each module makes of the ball, byte for byte against the host: a CGA's four shifts; a Hercules's strips, its ready shifts, and all 152 frames at each shift by the module's own routine,
  the roll frames both ways. Red with `--break shift`.
- `flipper-mem-vga`, `-cga`, `-herc`: the launches above, each with what it took at its most against `FFT_NEED`; `flipper-mem-refuse-herc`: the refusal.

## 123. As it is played (2026-12-27)

The owner: "Performance is a big concern, and our tests seem to often miss or downplay the effect it has in real gameplay." They did.

### 123.1 What the figures were short by

- **A replay is a ball in flight.** "Late frames of 1,536" is a mean over a game that is mostly that. EIGHT WAYS' 8, 2 and 9 (120.10) were 0.5, 0.1 and 0.6 of a hundred;
  as played it had 4.5, 1.0 and 1.6 of a hundred, and in the third of a second from a flip 24, 5 and 8. Every one of its 58 flips on the VGA had a late frame.
- **A replay's images have the steps they had** (`[ffe_tgo]` 3): nothing is put off and nothing made up for, which is most of what a flip does.
- **The machine had no sound card.** A Sound Blaster's AdLib is 5k to 10k clocks a frame, and 15k to 17k in a flip's.
- **MartyPC's VGA held the bus for nothing.** 118.1 has the cards. A PVGA1A on a real 5150 holds a byte 2 clocks; 86Box's figure for the OTI-037C, which is the card of the owner's own 86Box
  machine, is 6. MartyPC has both (`_pvga1a`, `_oti037c`). At 6 the wheel's calibration is 5,232 clocks where 86Box's OTI has 5,286 (118.1), and 3,776 with none.
- **`fffeel.py`** puts the ball on a flipper of three tables. Its flips run one course each from a quiet table: no debt from the flip before, no clip, no song's row with it. EIGHT WAYS is not in it.

### 123.2 `tests/flipper/ffplay.py`

The engine that ships, launched from its window, a game from the first ball to the last. The keys go through the keyboard from a bot that reads the ball's place sixty times a second: taps, holds, a flipper raised early and
the ball cradled, let down and flipped again, both sides, nudges, misses, and the table's own key. Every image is recorded as it is presented: when, the parts of its time, and what was going on.

**It costs the guest nothing, held to the bit.** The breakpoints are the emulator's own, resumed inside it with no stop the guest or the host's clock could see; `peek` keeps bytes of memory at one, and `advance` ends where it
is asked to (`exact`). `--proof` plays one game twice from one frozen machine, logged and not: the same clock, the same 640KB of memory, 20,752 stops against none.

**It says what is broken.** `--break N` puts a delay into the images a flipper strikes in.

| option | |
|---|---|
| `--card`, `--waits pvga1a`, `--no-waits`, `--machine`, `--speaker`, `--every` | the machine and the ball's rate |
| `--seeds 1,2,3`, `--secs`, `--jobs`, `--read` | games a line; the last run's records again |
| `--more` | the ten worst moments, where a late frame's time went, late by what was on |
| `--where`, `--local` | where the CPU was, routine by routine: a usual frame beside one that is late in a flip |
| `--bars` | exit 1 when a table is under a bar |

One game moves a line's flips by 5 to 10 points. Two or three games a side for a better or a worse, the same seeds.

### 123.3 The bars

| | at most | why |
|---|---|---|
| flips and strikes with a late frame in the third of a second behind them | 20 of 100 | more than one in five, and a player calls the flippers sticky |
| the longest one picture stands | 60 ms | longer is seen as a stop |
| late frames running | 2 | three are a tenth of a second of slow motion |
| the worst second, the model's clock over the real | 0.90 at the least | a tenth slow is seen by whoever knows the game |
| seconds under 0.95 | 3 of 100 | a lurch a half minute |
| the key to the present that shows its flipper moved, worst | 90 ms | a touch and its answer are one thing up to about there |

### 123.4 The four tables as they were (2026-12-27, 301341e0)

4.77 MHz, half refresh, which is what the game picks there, a Sound Blaster, one game a line of 240 s at most; the VGA at 6 clocks a byte.

| | flips with a late frame | late of 100, in a flip / between | late a minute | longest, ms | running | worst second | seconds under 0.95 | key, ms, mid / worst | bars missed |
|---|---|---|---|---|---|---|---|---|---|
| EIGHT WAYS, VGA (three games) | 98% | 26.0 / 1.0 | 82 | 57 | 11 | 0.77 | 4.3% | 48 / 67 | 4 |
| ...at 2 clocks a byte (two games) | 97% | 22.3 / 0.6 | 72 | 57 | 5 | 0.85 | 3.1% | 47 / 75 | 4 |
| EIGHT WAYS, Hercules | 39% | 8.4 / 0.3 | 24 | 79 | 4 | 0.88 | 1.1% | 63 / 85 | 4 |
| EIGHT WAYS, CGA | 31% | 5.3 / 0.2 | 17 | 67 | 4 | 0.87 | 0.5% | 51 / 69 | 4 |
| ESCAPEMENT, CGA | 51% | 9.0 / 1.4 | 42 | 50 | 7 | 0.85 | 2.1% | 51 / 75 | 3 |
| 640K, VGA | 30% | 4.1 / 0.5 | 21 | 43 | 4 | 0.87 | 2.6% | 44 / 58 | 3 |
| ESCAPEMENT, VGA | 28 to 38% | 4.4 to 5.2 / 0.3 | 17 to 22 | 43 | 4 | 0.92 | 0.4% | 41 / 63 | 2 |
| 640K, CGA | 29% | 4.8 / 0.9 | 28 | 51 | 4 | 0.92 | 0 | 52 / 74 | 2 |
| 640K, Hercules | 24% | 3.4 / 0.3 | 12 | 59 | 3 | 0.91 | 0 | 60 / 71 | 2 |
| ESCAPEMENT, Hercules | 18% | 2.7 / 0.5 | 12 | 59 | 3 | 0.92 | 0 | 63 / 75 | 1 |
| Event Horizon, VGA, Hercules, CGA | 9, 20, 19% | 0.9, 2.8, 2.3 | 5, 10, 11 | 43, 59, 50 | 2 to 3 | 0.92 to 0.95 | 0 | 40 to 60 / 53 to 75 | 0 or 1 |

### 123.5 What a flip's images carry (EIGHT WAYS, a VGA at 2 clocks a byte, before; thousand clocks, by the image behind the Shift)

| image | late | steps | owed | keys | the steps | poses, props | compose | the glass | the sound | in all, of 136 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 46% | 3.6 | 1.4 | 5.7 | 54.6 | 16.9 | 27.7 | 5.7 | 10.8 | 131 |
| 2 | 76% | 3.8 | 2.5 | 3.8 | 48.9 | 16.1 | 27.2 | 21.8 | 16.6 | 147 |
| 3 | 46% | 3.8 | 4.0 | 2.9 | 47.7 | 13.5 | 21.2 | 18.2 | 15.3 | 131 |
| 4 | 26% | 4.3 | 4.6 | 3.0 | 46.9 | 15.4 | 18.2 | 9.7 | 15.2 | 120 |
| a usual one | | 4.1 | 0 | 1.5 | 37 | 10 | 14 | 4 | 9 | 89 |

An image over 133 is late. There is no one cause. A Shift redraws two flippers of a view, or four, at 10k clocks each on the glass and as much under the ball; a step in a flip is 12k to 16k; the stroke's sound falls in the
second image; and the walk behind the colours is 12k to 20k every second image. ESCAPEMENT and 640K have the same with two flippers and a step a third less.

**Three late images in four had no strike in them**, and 99.2's rule put a step off for a strike only: "any other is cheap".

### 123.6 A flip's images, mended (`ffeng.asm`, `fffin.inc`, `ffdisp.inc`, `ffturn.inc`, `ffocs.inc`)

**On a CGA and a Hercules a table with four flippers or fewer keeps the plain rule** (`[ffe_plain]`): every flipper is told in its image, only a strike puts a step off, a step that is taken whatever the clock says asks no clock (700 clocks), and
the walk waits three images. The turns took nothing off ESCAPEMENT's flips there, finding out an image's kind cost 3k clocks of each, and it had 5.9 of 100 seconds under 0.95 for 1.9. EIGHT WAYS' eight are the other way: 50% of flips late on a CGA
by the plain rule, about 30% by the mends.

- **Of the flippers in the view, those the ball is not at take turns** (`ffe_poses`). The ball's own are drawn in their image, and to the end of a stroke with one image between at the most; of the others one an image, none in an image with a
  nearer one if there is time; and whatever the time, none waits more than two images behind the first. It is shown where it is by then, by the picture between if it is at the other end (123.9), and one that rose and came back before its turn is shown raised once all the same (`[ffe_pk]`): a flipper
  that stands through a tap reads as a key that was lost. The nearest to the ball goes first, whichever Shift's. A Shift that goes down is answered in its own image, by the nearest of its flippers if none of them is at the ball, both Shifts at once included. Out of the view none is asked for its picture (500 clocks a flipper) until it comes in.
- **Eight flippers' picture is the nearest to a quarter of one further on the way** while its key is down. Two steps then show any of them moved, and the key's image need not have three.
- **What an image needs behind its steps** (`[ffe_need]`) is kept by what is redrawn in it, `[ffe_nc]`: nothing, a far flipper, the ball's own. It was kept by whether a flipper struck, so that a ball struck on a flipper that stands was held for a
  dear image and had two steps with a third of it left. The kind is known with the first step taken: the picture of where it will be is another than the one shown.
- **A dear step waits wherever the image is on time without it**, a strike or no, while no more than six are owed (`FFE_OWSOFT`): a second that owes eleven more at its end than at its start is a second of slow motion. One that is late either way has them all. On a table with eight an image that draws the ball's flipper again may have one step.
- **The walk put off by long images** waits six of them while steps are owed, for three. It came in the fourth image of a flip.
- **Eleven steps may be owed, for eight, and none is lost**: what would be is taken, late or not.
- **A stroke is counted** (`fin_move`): how many steps a flipper goes at one rate is worked out once and kept, and a step is an addition.
- **The displays know a slow card** (`[ffe_dslow]`, `ffe_wcalib`): their units were timed on a VGA that holds the bus for nothing, and with a ball held they are given all an image has. On a card with wait states one such image in five was a refresh over.
- **The queue of owed keys**: 118.18.
- **The two turning pairs' runs** are written in images that have the time, and never a whole store at once (`ffturn.inc`, 123.9); `ffos_sound`'s looks wait an image where it is long.

The test engine's batch is 25 steps for 40: it is at a part's 65,024 bytes, and a table's part of the engine is 35 KB for 34.5 (`FFE_TABSZ`), half a KB more of every launch: EIGHT WAYS' on the VGA had 118 bytes too many.

**Refused: a flipper's change as straight code** (2026-12-27). Event Horizon's left flipper, one change of 192 addresses, no waits: the list (89) 4,414 clocks, the same copies as code of their own 4,422. The list is straight code already, a run of
MOVSB a row. Out of RAM it is dearer: a pixel is a plane, so an address of a drawn flipper is up to four writes where a latch copy is a read and a write.

### 123.7 Memory for speed

The owner: 454KB free before the game is what every table must run in. "If there is more available, and there is a benefit to using it ..., and the code to do the shifting itself is small and the choosing the method is cheap in runtime, then
we can use the extra ram for that purpose - if it is there to use." `ff_ballmore` (122.3) is the model of it: claimed last, chosen at the launch, no launch refused for it, not in `NEEDKB`.

### 123.8 The tables with those mends (2026-12-27; 4002e051)

**These figures were had in part by leaving pictures out, and that is refused since: 123.9.** 4002e051 showed EIGHT WAYS' flippers at home at once when they were let go, every one of them, and 29 of 100 strokes went from down to up with nothing
between; 640K's and Event Horizon's far flippers on the VGA 59 and 80 of 100. The engine before it left none out. What the pictures cost is in 123.9: less than a game moves a line.

The VGA, a Sound Blaster, half refresh: 301341e0 / with the mends. EIGHT WAYS' before is 3 games at 6 clocks a byte and 2 at 2, with them 4 a line; its colours' walk waits while steps are owed in the second, a trial of the bench's: the cast's branch has
the rule that ships. The other three are 3 games a side at 6 clocks; at 2 they were not taken before, and are 2 games.

| | flips with a late frame | late of 100 in a flip | late a minute | worst second | seconds under 0.95 | running | longest, ms | key at worst, ms | bars missed |
|---|---|---|---|---|---|---|---|---|---|
| EIGHT WAYS, 6 clocks a byte | 98 / 70% | 26.0 / 12.0 | 82 / 44 | 0.77 / 0.73 | 4.3 / 3.3% | 11 / 9 | 57 / 86 | 67 / 79 | all but the key's |
| EIGHT WAYS, 2 | 97 / 41% | 22.3 / 5.9 | 72 / 19 | 0.85 / 0.88 | 3.1 / 1.2% | 5 / 4 | 57 / 58 | 75 / 100 | flips, running, worst second, key |
| 640K, 6 | 34 / 32% | 5.3 / 3.6 | 22 / 14 | 0.87 / 0.90 | 1.4 / 0.4% | 5 / 4 | 43 / 43 | 69 / 81 | flips, running |
| ESCAPEMENT, 6 | 32 / 25% | 4.5 / 2.7 | 18 / 11 | 0.92 / 0.91 | 0.3 / 0.3% | 4 / 3 | 43 / 43 | 63 / 99 | flips, running, key |
| Event Horizon, 6 | 9 / 6% | 0.9 / 0.4 | 6 / 2 | 0.92 / 0.92 | 0 / 0 | 3 / 3 | 43 / 43 | 54 / 74 | running |
| 640K, 2 | 13% | 1.4 | 4 | 0.94 | 0 | 3 | 43 | 68 | running |
| ESCAPEMENT, 2 | 16% | 1.9 | 7 | 0.93 | 0 | 3 | 43 | 96 | running, key |
| Event Horizon, 2 | 10% | 0.7 | 3 | 0.93 | 0 | 1 | 43 | 93 | key |

**Four games do not settle EIGHT WAYS' line.** Builds that differ by a few hundred clocks an image had 53 to 70% at 6 clocks and 41 to 53% at 2 over the same seeds: 64% of 629 flips and 49% of 622 in all. Its worst second is one second of a game.

The small cards, before / with (EIGHT WAYS 3 games a card and 4; the rest 2 to 4):

| | flips with a late frame | late a minute | worst second | seconds under 0.95 |
|---|---|---|---|---|
| EIGHT WAYS, CGA | 33 / 30% | 18 / 17 | 0.87 / 0.82 | 0.9 / 0.8% |
| EIGHT WAYS, Hercules | 40 / 22% | 19 / 10 | 0.85 / 0.88 | 0.5 / 0.5% |
| ESCAPEMENT, CGA | 41 / 47% | 36 / 38 | 0.85 / 0.81 | 1.6 / 1.9% |
| 640K, CGA | 47 / 45% | 29 / 29 | 0.83 / 0.87 | 3.2 / 2.4% |
| 640K, Hercules | 32 / 34% | 23 / 17 | 0.86 / 0.87 | 1.6 / 1.4% |

ESCAPEMENT and 640K are as they were there, within what a game moves them; 123.4's one game a line had flattered 640K's two.

**Every flipper in the view is seen raised for every press**, two images behind the first at the most, on the three cards: `ffplay.py --raised`, and its row `flipper-ways-raised-vga`. Red on the engine before it: 2 of 30 stood, one was six images behind.
The price on the VGA, EIGHT WAYS without the rule: 56% and 27 a minute at 6 clocks, 45% and 18 at 2. It also makes the worst keys: with both Shifts down at once the third flipper of the view is the second key's answer.

**The 86 ms** was `ffturn.inc`: a pair of fins that came into the view in another pose than it went had the rest of its store written in that image, 100k to 200k clocks, once or twice a game. It is gone: 123.9.

### 123.9 Three positions, always (2026-12-28)

The owner: "We already went from 5 positions to 3, which is kind of bare minimum." **A STROKE SHOWS THREE POSITIONS AT THE LEAST, DOWN, BETWEEN AND UP, and so does its way home; no saving may drop one.** On every table and card. `ffe_step`: a
flipper that would go from one end to the other is shown the picture half way, and is asked again in the next image. It holds for one the ball is at, for one that waited its turn, for one let go, and for one that comes into the view.

`ffplay.py` counts the strokes seen whole that had nothing between their ends, prints the count beside the late flips, and fails on any with `--between`; the row is `flipper-ways-raised-vga`. Red on 4002e051.

EIGHT WAYS with its cast, three games a line, the VGA at 6 clocks a byte; 549cc999, which left pictures out / this engine:

| | flips with a late frame (flips) | late a minute | worst second | seconds under 0.95 | running | longest, ms | key at worst, ms | Shifts over 90 ms | strokes with nothing between, up | down |
|---|---|---|---|---|---|---|---|---|---|---|
| VGA | 69 / 73% (210, 198) | 59 / 64 | 0.81 / 0.80 | 3.7 / 6.3% | 8 / 7 | 71 / 57 | 147 / 71 | 2 of 288 / 0 of 249 | 32 / 0% | 100 / 0% |
| CGA | 40 / 41% (159, 131) | 31 / 33 | 0.80 / 0.74 | 2.7 / 2.8% | 8 / 9 | 67 / 67 | 118 / 86 | 2 of 230 / 0 of 169 | 29 / 0% | 100 / 0% |
| Hercules | 29 / 39% (73, 137) | 19 / 25 | 0.87 / 0.81 | 1.2 / 3.0% | 4 / 5 | 60 / 79 | 136 / 89 | 1 of 106 / 0 of 145 | 49 / 0% | 100 / 0% |
| VGA, 2 clocks a byte | not played / 50% (110) | / 38 | / 0.85 | / 1.6% | / 5 | / 57 | / 69 | / 0 of 132 | / 0% | / 0% |

So the pictures cost some five late frames a minute, and on the VGA at 6 clocks seconds of slow motion as well. A build hours before, with the VGA's half of the cast, had shown no price: a game moves a line by 5 to 10 points.

The others: 640K on the VGA at 6 clocks 28% of 123 flips, 13 a minute, its worst second 0.89; ESCAPEMENT there 33% of 146, 17, and on a CGA 46% of 136, 42; Event Horizon 6% of 113, 3. **At 2 clocks a byte the first engine had, two games a line, 640K 26%, ESCAPEMENT
17%, Event Horizon 6%** (301341e0): for ESCAPEMENT and Event Horizon there is no gain there to claim.

A Shift counts as answered by the first of its flippers in the view.

**Measured and refused: a flipper shown at the END of its stroke in its first image** (EIGHT WAYS). A stroke of the ball's own was two redraws and not three: on the VGA 66 to 57% of flips late at 6 clocks a byte (224 and 228 flips), 52 to 41% at 2
(234 and 264); a CGA 45 to 34% (258 and 170), a Hercules 30 and 31% (215 and 211). For one image the ball was drawn in front of or under the raised fin. The owner said no. It is not to be tried again.

**The turning pairs** (`ffturn.inc`). A run of the shared place is one pair's or the other's, and what is written is what a picture is read from, the clean copy's runs and its own (`FFTN_NEED`, 24 for two flippers where a store is 37). It is written in
images that have the time, for the pair the view is on its way to; one that comes into the view in another picture is told when its runs are there, two or three images on. `ffo1.py` counts the runs of an image (28 is too many; `--break store`), and
`ffplay.py --longest 4` fails on an image of more than four refreshes.

**How late a late flip is.** By one refresh, 14 to 20 ms, in 98 of 100 late flips at the worst image, by two in the others. Late images in one, of a dozen: on the VGA at 6 clocks one in 26 of 100 late flips, two in 24, three in 27, four or more in 23; at 2 clocks 40, 35, 9
and 16; on a CGA 48, 13, 22, 17; on a Hercules 59, 22, 13, 6. The first engine at 6 clocks had 21, 19, 26 and 34, and 95 flips of 100 late for 73.

**Not to be had.** How many steps fit, worked out once and not asked at each: the looks it saved were in images that had the time, and a late one kept its 8k (taken out again). ESCAPEMENT's stroke counted as EIGHT WAYS' is: its flippers gather speed,
and no count holds.

**A possible later saving, not made: the AdLib's waits.** A flip's late image has some 15k clocks of sound, 4.3k of them the driver's register writes, 790 clocks each. Half of one is waiting, counted for a 12 MHz 8088 (SPEC.md 34.12.1). At 4.77 MHz
about 1.5k an image could go if the driver knew the machine's clock. That is a change to every program that plays, and wants a real card.

**Known and not mended.** `flipper-ways-picture-vga` had one image of 1,400 wrong in two runs of some fifteen: six pixels and three at the edge of the ball's shadow, by his left flipper as it rises with the ball at (114, 309), entries 1 and 18. The Hercules' cast row has one to
four images of 4,200 wrong in most runs, on 549cc999 as on this engine. The first wrong image of a run is kept now (`ffs1.keep`: `build/flipper/trap-CARD.png`, `.mem`, `.json`).

**Seen once, cause not known.** On 86Box's OTI one run of `fffeel.py` had strokes of the right flipper that the model made and the picture never did. 128 staged flips and 24 games since have none. `fffeel.py` prints the engine's state if it comes again.

## 124. EIGHT WAYS on the small cards: its colours, its cast, its loose things (2026-12-27)

### 124.1 A look's pair of registers, on an EGA too

**One routine writes a look's four colours** (`ff6845.inc` `ffv_cregs`): a CGA's 3D8h and 3D9h as they are; on an EGA, which has neither port, the palette's registers 0 to 3, worked out of the
same two bytes as a CGA works them: the ground is 3D9h's low four bits, the other three are green, red and brown, or cyan, magenta and white (its 20h), or cyan, red and white (3D8h's 4), bright by its 10h.
A pair of 640 dots, which an EGA in four colours cannot show, is black, two greys and white. The mood sprite of Event Horizon, a look of a table and help's pages all go through it. It was cyan, red
and white on black whatever was asked, and EIGHT WAYS' sea, half its table, is the ground: black.

So 640K's looks by VIDEO card and ESCAPEMENT's moods show on an EGA as they do on a CGA, which they did not.

**The module begins with the first of a table's own pairs**, not with 2Eh and 30h: a CGA's first image had a black sea.

`flipper-ega-colours` (86Box, an 8088 with an IBM EGA; MartyPC has none): the 22 pairs of four tables, the glass's colours against a CGA's for each. Red with the ground's register left out (`--break ground`).
`flipper-ways-first-image-cga`: red on the module before.

### 124.2 Where the pictures are

`tools/ffsurfc.py` makes them out of `surf/cards/out/ew-props.json` and its strips: 48 sprites (`FFXB_*`, behind the eight flippers), seven slots of loose things (`FFXL_N`, the rule's `FFOG_*`) and their 32
pictures (`FFXK_*`). It refuses when the two do not say the same things in the same order.

**Each pose by its own rows** (`FFBK_HOW`, `FFBS_OWN`). Of a box the plate's own picture is whole, and of every pose only the lines it is on: `ffv_storep` answers with a run of lines that lie together,
`[ffv_srun]`, and its callers (`ffv_glass`, `ffv_fresh`, `ffv_sover`, `ffv_bands`) go on piece by piece. That is 12.6KB on a CGA and 19.8KB on a Hercules.

**No claim is added**, for a table may hold eight and has them. A CGA's boxes are in the pose store. A Hercules's are in three places: the first four behind the regions' grid with the flippers, the last two and
the loose pictures behind the picture's first half (`FFBS_IMG`, `[ffv_lseg]`), the rest behind the ball. Behind the regions and the ball there are 176 and some 100 bytes to spare, behind the picture 5KB: **a new box there goes behind
the picture** (`FFXB_IMG`), or another goes: `docs/plans/floppy-flipper/surf/cards/sprops.py`'s `DROP` says which first.

### 124.3 A launch where it is tight

A table that would leave less than 64KB has all of the heap asked for once before its first claim, had or not (`flipper.asm`, `.fits`): the heap packs what may move only for a claim it has no room for as it stands, and by
then the first claims are in the way. EIGHT WAYS' five of 62KB on a Hercules with 454KB free left holes of 16 and 61KB. It is every table's launch: `flipper-mem-vga`, `-cga` and `-herc` start all four with 454KB, and
`flipper-mem-refuse-herc` the refusal.

### 124.4 The cast

`ffocc.inc` is the rule on every card (120.16): who looks how, and what goes about where. `ffocx.inc` has these cards' pictures show it.

- His two eyes and his mouth are told together, in one image. **His face stays** as it is while his small head hangs under the board, as on a VGA: nobody sees him without his eyes. To turn that back is
  the two compares with `FFOX_FACE_NONE` in `ffox_face`; the poses without a face are still in the store.
- **The small head begins only while the rule has it on its way down** (`[ffo_back]` 0) **and stays five askings**, half a second (`ffox_head`): a turn put off for want of time may come when he is already going back, and that was a second head for a blink.
- The gondola is shut, and **open in HANG EIGHT alone**; with the ball in it the ball is at its window.
- A ball out of breath is a picture of its own in the ball's place as it sinks, and the ball is not drawn.
- A fin that is won leaves whoever wore it, and lamps, breath, waves, the push, the airship's bulbs and what sleeps in the wreck are boxes that go by the state, a quarter of them each time the rule is asked.
- **A loose thing begins 12 pixels in from the table's side** (what goes with the ball, 16): these cards do not clip one across.

### 124.5 Loose things that cross, and boxes that change under them

`ffloose.inc` was written for one captive ball, a bug and a few chips. Three gulls, a thief and boxes that change by themselves found five faults, all of them scraps that stood until something else went over them:

| what stayed | why | now |
|---|---|---|
| the old box under a thing that stood still | the wheel's early commit (`FFV_COMMIT`) wrote the box over the thing, whose cell had the old ground | a box with a thing on it is owed as `FFV_POSE` owes it |
| the same under a second thing | `ffv_lmeets` stopped at the first | all of them |
| a crest or a hat of a pose ago, where a thing had been | the place was put back out of the picture, which is behind (`[ffv_stale]`) | brought up to date there first (`ffv_lfresh`) |
| a wing's tip | a cell made again in the image its thing had moved in was the new place alone | while it is owed, all of the cell (`ffv_lwas`) |
| a rectangle out of one bird where another crossed | a cell had the table under it and nothing else, and the list of the owed was in the order told | a cell has those of the slots before it in it; every old place is put back first, then the cells by their slots |

`flipper-ways-stage-cga` and `-herc` (`ffo1c.py --cast`; `ffo1c.py` is `ffo1.py` for these two cards): every pose of every box and thing staged, forty images each, and every refresh judged pixel by pixel; in the cell of a thing that waits for its turn the ground may be as old as the thing has stood there (124.6). Red with a pose's rows a line on (`--break own`) and when no old place is put back (`--break left`). **His eyes**: in
every image he is in the view of they are there, or it fails; red when his face goes with the rule's "none" (`--break eyes`). Everybody who reacts must have been seen to.

### 124.6 What it may cost, and when

**Every picture check was green, and as played it was bad**: late frames on a Hercules went from 12 to 89 a game to 170 to 474 (`ffplay.py`), in a flip from 7 or 9 of a hundred to 26. The cell of a bird over a flipper was made again for
each of a Shift's flippers in each image, 110k clocks an image; the pelican under a bird brought all his picture up to date at one go; three birds that crossed were made again together, 60k to 200k. So:

- **From a Shift's key, a flipper's move or a strike to nine images behind it nothing of the cast is done**, not the rule either. A reaction begins when that is past, and lasts as long as it would have.
- **A thing over a flipper that the ball is near is not there** (`ffox_loose`, `.fins`; a tenth of the time), and what is over one that is far from the ball is put away with the key, before it has moved (`FFV_LOOSE`, AL = 0FDh). That, and that nothing of the cast stirs for a third of a second, is what can be seen of all this.
- In the images between, one in three asks the rule and tells the boxes, two move one loose thing each, and **only when the image has the time** by the engine's clock (`ffox_time`; `FFOX_RULE`, `FFOX_MOVE`).
- **A thing on what changed is laid again as it is**, and its cell is made in a turn of its own (`FFBS_HIDE`, `ffv_lagain`, `[ffv_lhid]`). For a few images what was under it is seen round it.
- Those flippers are known to be clear till a thing is told again (`[ffv_lclr]`), so the rest of the flip asks a bit a flipper.
- **Nothing that can wait is told out of the view**: the engine keeps rows ahead beside it (90), and what is told there throws them away. Lamps and what turns by itself wait for a turn in which they are seen, a loose thing beside the view is left as it is (`FFOX_BESIDE`, `FFOX_HELD`).
- **The birds, the diver and the shoal are 24 pixels across**, not 32, as the VGA's are smaller too: a move was 43k clocks on a Hercules, by its size.

The other tables have none of this: `FFBS_HIDE` is EIGHT WAYS'.

As played (`ffplay.py`, four games each, half refresh, with the flip's own mend of 2026-12-27; games differ by some five points):

| | flips with a late frame | late of 100 in a flip | elsewhere | longest gap |
|---|---|---|---|---|
| Hercules, no cast | 21% | 3.2 | 0.1 | 60 ms |
| ...the cast as it was first built (three games, without that mend: 31% to 48%, 7.0 to 9.2, 0.2 to 0.3 with no cast) | 74% | 25.9 | 5.0 | 100 ms |
| ...the cast | 33% | 6.1 | 0.7 | 79 ms |
| ...in one with the VGA's half (125), eight games | 36% | 6.2 | 0.5 | 79 ms |
| ...and the flip's second round (123.6), eight games | 31% | 7.4 | 0.5 | 79 ms |
| CGA, no cast | 31% | 3.9 | 0.2 | 67 ms |
| ...the cast | 41% | 7.5 | 0.8 | 67 ms |
| ...in one with the VGA's half, eight games | 49% | 8.5 | 0.7 | 67 ms |
| ...and the second round, eight games | 45% | 8.7 | 0.8 | 68 ms |
| a VGA that holds the bus 6 clocks a byte, in one, four games (120.10: 86%, 15.9, 3.7) | 78% | 14.1 | 0.8 | 57 ms |
| ...and the second round, four games | 72% | 14.0 | 0.9 | 71 ms |

The two halves in one cost a CGA nothing: by the kind of image, before and after, 30.8 and 32.3 of a hundred late where the view flies in a flip, 5.3 and 4.9 where it does not, 0.7 and 0.7 besides. The games differ.

**The Hercules's 79 ms** is one image of four refreshes, and not the cast (6k clocks of it): both Shifts go down as the view follows a falling ball at its fastest. 28 rows come in (48k clocks), the strokes in the view are put down (37k), and the
model makes up the steps of the late images before it (70k): 289k clocks where three refreshes are 286k, so it waits the fourth out. With the second round the longest is the same sort of image, the view turning back at speed over strokes, 318k. It was so before the cast (60 ms was the longest in those four games, 79 in others). Not mended: it wants
the rows of a flying view, or a stroke's boxes, cheaper, and neither is small.

**What is left falls where the view flies**: such an image of a flip is late in 23 of a hundred on a Hercules (14 with no cast) and 32 on a CGA (13), one whose view stands in 1 and 3. Nothing is told in it; rows that come in with a bird
on them are laid a row at a time (`ffv_lrow`), and the ball over boxes the picture is behind for (`ffv_sover`). With no loose thing at all a Hercules had 33%, 4.5 and 0.3 where that build had 41%, 6.5 and 0.8.

### 124.7 Bytes

| | before | now |
|---|---|---|
| the table's code, of 35,328 bytes less a card's head, the VGA's half in it | 17,050 | 23,264 |
| ...left on a VGA, a CGA, a Hercules, on the 360KB disks | 7,004, 9,358, 9,370 | 324, 1,806, 1,734 |
| ...on the 720KB disk, whose head lists every card's chunks | | **54**, 1,554, 1,482: what the table wants next is to be paid for |
| the module of a CGA, a Hercules | 43,168, 51,872 | 44,416, 53,072 |
| the package, packed | 83,201 | 86,401 |
| the file and its disks | 182,272 | 125 |
| `NEEDKB`, a CGA and a Hercules | 283, 310 | 316, 361 |
| free in play with 454KB free at the launch | | 61.5KB on a CGA, 16KB on a Hercules, 45.5KB on a VGA |

### 124.8 Whose sprites are whose

**The loose sprites are as many as a table has** (`[ffv_lnum]`), not as many as there may be: 640K has 53 props behind its ten. With `FFLO_MAX` 8 and the most taken for the number, six of those were laid as loose things; 171 of
1,200 images of its game on a CGA were wrong. `flipper-k640-played-cga` found it.

## 125. A table on two disks, by the card (2026-12-27)

*(Since 126.17 EIGHT WAYS is one 360KB disk too, `eight360.img`. The two here are still built, and a table may still be parted.)*

EIGHT WAYS with every card's pictures is 363 clusters of a 360KB disk's 354. So it is two disks: `eightvga360.img` has the VGA's pictures, `eightcga360.img` the CGA's (an EGA's too) and the Hercules's. The
720KB disk, `eight-720.img`, has them all. `make flippersurf` builds the three.

**The file has one name, `EIGHTWAY.FFT`, on all of them**, so its scores and settings are the same table's. `tools/fftable.py --cards vga` (or `cga,herc`) leaves the other cards' chunks out, and puts **0 in
`FFT_NEED` for a card it has nothing for**. What every card reads, help, and the window's three pictures are in both, so the window is itself on any machine.

**Which disk is which, off the machine**: the volume's label (`8WAYS VGA`, `8WAYS CGA`; `os88disk.py --label`) and a line in `README.TXT`.

**The other card's disk in the drive** (`ffkeep.inc` `ff_ours`, `ff_right`):

1. The window lists the table and shows its picture. Nothing is made ready for a launch.
2. Play says in the status line which disk to put in, *"Put in this table's VGA disk."* or *"Put in its CGA, Hercules, EGA disk."* (`FFERR_CARD`, `FFERR_CARDS`). No memory is asked for and no mode set.
3. **The next press of Play looks whether the disk is another one** (the table's file is not there, or has another size), and then does what "Reload tables" does (85.5) and plays. With the same disk still in, or none, it says it again.
   A disk with other tables has them listed, and waits for a press of its own.

It takes 1 to 1.5 seconds to be told, on the first press and on every other.

`flipper-ways-disks-<card>` (`ffdisk.py`): the refusal, that no pixel but that line has changed, that nothing more is held, the same with the disk still in, then the right one, a game, and a game after it. Red with a head that
says the pictures are there (`--break words`) and when Play does not look again (`--break again`).

| | a VGA's | a CGA's, Hercules's, EGA's | all |
|---|---|---|---|
| `EIGHTWAY.FFT` | 196,608 | 147,456 | 281,600 |
| clusters, with the game and the line to read | 281 of 354 | 233 of 354 | 363 of 713 |

## 126. EIGHT WAYS on a VGA: colours, and one whole picture an image (2026-12-29)

The owner on the cast of 120.17: *"delayed - or chopped up - rather than feeling like anything close to an animation"*. ESCAPEMENT's mice were never so, for they are colours. **This is the way for a new table**: 126.1 first, then its art.

### 126.1 The rules

1. **What moves, or must answer at once, is COLOUR**: a group of palette entries by a state (`FFOS_*`), told in one blank. Here the gulls (28 entries: twelve places, two wings), the pelican's pouch and eye (18), Ocho's eyes and lids (19), his skin.
2. **What is drawn is ONE picture, WHOLE, in one image.** One that has not the time is made in cells nobody sees over two images or more, and the glass gets it in one. Nobody is ever seen half done but a display's page.
3. **Who goes first** (the owner's): the colours, never late; the ball; the flippers, which may slip an image and are never left out; what the ball has just met; what moves all the time; the displays, higher while a page stands half new; the air of the
   place. None is put off for ever: each has its longest wait.
4. **Nobody looks for work.** An event sets a bit in `[ffov_need]`; what goes by a time has a bit in `[ffov_wheel]`, 32 words of four steps each, at the word
   his time (`[ffov_next]`) is in; `[ffov_due]` has those asked at once. An image takes the words of the steps that have gone, looks at who has a bit there and at nobody else. An event's kinds are found by `REPNE SCASB`.
5. **Nothing that changes lies where the ball can be**, or the ball is kept off: the pelican is a bumper with the ball in his keeping at the serve.

### 126.2 The colours

`ffocv.inc` says which row of a group is up; `ffv_zfirst` (`ffvsplit.inc`) puts those that answer something before the queue of the rest. The groups' colours are `surf/trial/trial.py`'s, by way of `tools/ffsurf.py` STATERUNS. Of the late things only the lamps may wait
for a flipper; the sea, the skin and the sky keep their beat.

### 126.3 What is drawn

Loose things (`ffloose.inc`): the diver, the shoal, the bottle, what goes with the ball, his head under the board; and two slots that keep nothing under them, his mouth (seven) and who stands in one place (`tools/ffsurfcast.py` BOXES: the wreck, the moray, the gondola, a dropping,
the clam, the boy and his line, the pelican's bill, the whale's spout), each at most 64 x 46. Their pictures are straight-line code, run by their claim's CODE selector (`OSAPI_SEG` `SEG_SUBC`, `[ffv_cstep]`: on kern_mega a data selector is not to be run; that is by reading, not run there): about 45 clocks an address by the sum against 125, for 1.5 times the bytes. Who loses a fin goes first, and the fin is there behind him.

### 126.4 The displays

A page goes to the glass when the module has all of it, **and all of it in one image** (126.8). **A clip has its end**: its last picture stands whole for a third of a second and the page behind it is ready by then
(`ffow_clipq`; at most 168 steps). A hold that begins meanwhile starts its clip anew, the same clip or another. While one stands the pictures of those who swim wait.

### 126.5 What a picture asks for

`FFOV_C*` are the PIT counts to the retrace that each wants, measured on a card that holds the bus as a PVGA1A does.

### 126.6 As played, and the checks

MartyPC, 4.77 MHz, PVGA1A waits, a Sound Blaster, games of 60 s, four in all (`ffwhole.py --both --seed 21,22`), 2026-12-29, behind 126.7:

| | played | a Shift every third of a second or so |
|---|---|---|
| seen in parts | 0 | 0 |
| images a second; late of 100 | 34.3, 34.0; 4.3, 5.7 | 32.8, 33.0; 13.1, 11.8 |
| ...before 126.7 | 3.6, 5.5 | 16.6, 15.9 |
| the model's clock | 0.996, 0.990 | 0.969, 0.980 |
| the diver stood at the longest | 0.54, 0.53 s | 0.61, 0.64 s |
| a page, first row to last: middle, worst | 42 and 71, 471 ms | 57 and 71, 400 ms |

The same seed on the same code has been 3.6 and 5.7, 16.6 and 13.8: a game played is another game each time, and two of a hundred are nothing.

A launch takes 318KB of the 327 there are at 454KB free; 73KB are over in play. Most late images with somebody flipping have nothing drawn in them.

`ffwhole.py` (whole, how soon, late; `--floats` the ball on the water), `ffclips.py` (`--twice`: a clip behind a clip), `ffscene.py` (a ball lost; a fin won), and the rows `flipper-ways-*-vga`.

**Not there**: the thief; the light of the lighthouse, the wind, the turning sun. **A CGA and a Hercules have 124's machinery still**, which waits two images behind a flip (it was nine, a third of a second, and there was time in them), with the art of their own trial (126.14).

### 126.7 What an image no longer pays for (2026-12-29)

Every table has the first four; the rest is EIGHT WAYS'.

- **On the ring cards a flipper's change of pose is CODE** (`ffpcode.inc`; its head has the claim's shape). By spans of eight lines a change was 10.4k clocks on a CGA and 14.5k on a Hercules; each line's own first and last byte that differ, `MOVSW` after `MOVSW`, are 4.5k and 7.0k by the
  instruction table. A pair of neighbouring poses has one code for both ways. It is made at the launch from the poses, 13KB and up to 16KB for EIGHT WAYS, and nothing of it is on the disk: 0.4 to 1.0 s more of a launch. `FFL_FINC` is its claim, 0 for none, and a pair without goes by its
  spans. On a CGA with the memory for both it rides behind one of the launch's claims (`ff_claimb`) and the window's part stays; else `ff_ballmore` makes one claim of it and a Hercules's roll frames. At 454KB free the window's part is given up, as it was, and the way back is a read of 1.9 s,
  which asks for the disk where it is not in the drive.
- **Looks at the clock end** once there is room for every step an image has left at `FFE_SURE`, 3,072 counts each: 600 clocks a step. A flipper that strikes begins them again. At 2,048 it gained nothing in a game as played.
- **A key asks the fins that are there and not held**, and a stroke those that move (`[fin_mv]`, a bit each).
- A table may have **a code for a card** (`FFT_VGA`, `tools/fftable.py` `code_names()`): EIGHT WAYS' VGA cast and the others' have only their events in common. 2.2KB of the table's room are free on a VGA and 6.4KB on the others.
- **The step asks once what nothing can have changed**: `[ffo_easy]`, how many steps the ball cannot reach a limit of its speed in; `[ffo_calm]`, nothing falls, floats or drowns; `[ffo_glo]` and `[ffo_ghi]`, the lines round it no gull is in. Whoever changes one of them writes 0, and **a test that puts the
  ball somewhere writes 0 to the four bytes from `ffo_easy` on**.

The same games key for key, four steps an image (`tests/flipper/ffclocks.py`, seeds 5, 11, 31, 51; two runs of the new code). *Over* is more work than the card's two refreshes, 136k, 159k and 188k clocks:

| | late before | late now | over before | over now |
|---|---|---|---|---|
| VGA, played (3,455 images) | 167 | 118, 120 | 105 | 70, 79 |
| VGA, flipping (3,792) | 501 | 340, 329 | 346 | 225, 220 |
| CGA, played (3,769) | 55 | 48, 49 | 25 | 21, 25 |
| CGA, flipping (3,906) | 125 | 75, 71 | 72 | 41, 41 |
| Hercules, played (4,034) | 71 | 52, 53 | 48 | 27, 28 |
| Hercules, flipping (4,011) | 116 | 74, 77 | 73 | 40, 38 |

The replay flatters: on a VGA as it is played the gain is with somebody flipping, 14.5 to 11 of 100 over four games, and none in calm play.

**Tried and left**: only the lamps that changed (50 clocks); runs of equal words in the view's rows (7% by the sum); a map of the step's clearances (14 to 34% of steps); a shadow of the AdLib's registers (6% of writes). **For the owner**: six registers of an AdLib a frame for eight, 639 late
images of all six replays for 703, a full row's last two 28 ms later; it is made, and taken out (branch history, "A8"). **Next to try**: whom the ball has just met waiting an image for time on a VGA; a loose thing's picture as code on the small cards, 3.9k to 2.3k on a CGA and 6.1k to 4.0k on a
Hercules for 1.7 to 1.9 times the bytes, with their new art.

**Open.** *A lamp of 640K caught between two of its
pictures*, two dots of one arrow in one image of 1,200: once in 21 games on a Hercules, in none of 20 on the code before; once in 13 on a CGA.

### 126.8 The words: sooner, and a page changes all at once (2026-12-29)

The owner: *"what we can't have is a display get a letter or two then just stay that way ... Once they start changing they need to finish changing else it just looks like a bug."* **On a VGA no display ever shows parts of two pages**, on any table:

- **The display out of the view is written first, and the one shown has it from there** (`FD_LATCH`; `ffv_dcopy`, `ffvdisp.inc`). A table's two displays say the same and are never in one view, so what is written of the hidden one, over as many images as it takes, nobody sees. When it owes no row, every row the shown one
  owes goes over by the latches in ONE image, four pixels an address: a third of what drawing them takes, so the whole costs no more than it did. **A table's displays must stand 248 lines apart or more, first line to first line** (they are 290, 358, 432 and 420).
- It goes when the image has the time for all of it, or when it has waited four looks (`FFV_DCWAIT`). That one is forced in `FFV_DSHOW` alone, before the image's work: nothing may run over in `FFV_DLATE`. With a ball on the display it waits for the ball to pass.
- A view that comes to a display while that is half written has the rest at once (`[ffv_drest]`). A row of the hidden one that a loose thing lies on is drawn, not copied (`ffv_dunder`).
- A clip's pictures are written as they were.

**The words themselves come sooner** in EIGHT WAYS (`FFG_PIECES`, `ffpages.inc`; the canvas is in RAM, and nothing of this is seen). An image has 1,000 to 5,000 counts left and a line of large letters was one thing of 4,200, passed over in most. It is drawn three letters a time, small ones by five, a bar by four cells; the
large ones on a dark canvas for 1,440 clocks each and not 1,950; and a page on its way has a turn in every four images that had no time (`[ffe_owns]`). Before, a turn that was forced could be put off three times more, each behind twelve images.

Games of 45 s on a PVGA1A, the same keys (`ffwhole.py --both --seed 21,11`), before and now:

| | before | now |
|---|---|---|
| a display in the view was parts of two pages: how often, the longest | 23, 18, 22 and 5 times, 514 ms | 1, 3, 0 and 4 times, 28 ms (a refresh is 14: the beam goes by as it is copied) |
| late of 100, played | 5.1, 4.5 | 3.7, 3.2 |
| late of 100, flipping | 14.3, 10.8 | 14.3, 12.5 |
| a page asked for till the module has it, nine of ten, 60 s games (`ffwords.py --both --seed 21,22`) | 0.87, 0.57, 1.29, 1.01 s | 0.50, 0.61, 0.77, 0.90 s; one that nothing took the place of on its way 0.31, 0.33, 0.51, 0.66 s |
| of the show's 8,165 images, words over half a second behind | 12 to 46 | 0 to 6 |

**A CGA and a Hercules** are 126.9's.

`ffwords.py` says of every page what it waited for, image by image, and with `--cost` what each piece takes; `ffwhole.py` holds the display in the view against every canvas of late.

### 126.9 A page on a CGA and a Hercules (2026-12-30)

The owner: *"OK for them to write in two frames, or even 3 or 4 ... as long as they get themselves updated soonish once they start and don't put off starting forever."* 115.6 kept a page back in the picture and paid it at once, but for eight images, and for none where the view moved; and what it waited for was a block of five to seven
rows, written all or not at all (48): images with 100 units over wrote nothing for ten running, for a block takes 175. In EIGHT WAYS a display was parts of two pages for up to 9 images on a CGA and 5 on a Hercules, and a page the module had waited up to 0.59 s.

- **A page goes into the picture by the row** (`FD_KEPT`, `[fd_byrow]`), in whatever an image has over, and nobody sees it: it is paid when no row waits. **Only where ALL of the display is in the view in this image and the last** (`[ffv_dfull]`): a display that comes in or leaves has its rows from the picture, and goes by whole lines as 48 and 105.5 have it. A
  page that is half written as the view leaves it is finished there and then.
- **A view that moves no longer ends it**, and the late pass writes a page whatever the view does.
- **It is made in time**: rows of a page have `FV_DTIME` images, 8, `FV_DFREE` of them, 3, at the images' leisure; then each image has its share. A display the view comes to has three.
- **A page alone, and no clip.** A figure that turns on a page that stands goes by whole lines when there is time for one, as before; by the row every turn of it was drawn and paid, and ESCAPEMENT's clock always turns. A line that is behind the others of its page waits a quarter of a second at the most, not a half.
- **The late pass is charged for the call**, `FD_CALL` units, and stops at the first row it has no time for: a look at all 24 was 6k clocks in images that had 6k.

| EIGHT WAYS, `ffparts.py`, four games of 45 s a card | before | now |
|---|---|---|
| CGA: parts of two pages, images at the worst; from the module's having a page to all of it on the glass, at the worst | 9; 0.59 s | 4, one line behind the rest; 0.27 s |
| Hercules | 5; 0.36 s | 2, and once 11, one line behind the rest of a page that was whole; 0.28 s |

Late a minute as played (`ffplay.py`, three games of 40 s, before / now): a CGA 25 / 25 in EIGHT WAYS, 31 / 41 in ESCAPEMENT, 23 / 14 in 640K; a Hercules 16 / 24, 40 / 41, 20 / 20. All six: 155 / 165, and one build's figures differ by a third from run to run.

**What it found**: a word of the engine that has a value in the source has 0 in a game, for the launch zeroes them. `[ffe_ownw]` had 12 so; every image without time then had a page forced into it on the two tables that do not write it, and a CGA had two or three times the late images. What is not 0 is written by who needs it.

### 126.10 Attract is alive, and the window's picture has his eyes (2026-12-30)

- **Attract takes no step**, so nobody went anywhere: gulls beat their wings and the diver swam where a reset had put them, and no event ever told Ocho a thing. `ffoq_image` (`ffocq.inc`) now asks `ffo_about` once an image, the model's own rule for who goes about; he looks after the first gull or the diver by turns (`[ffs_x]`, `[ffs_y]` are
  theirs, for no ball is drawn); every 90 images one of `ffoq_turns` happens to him, and a leg's new fin makes him glad and blush: events for the cast alone (`ffoq_happens`), with no word and no sound. As the view leaves for a game all is reset, as before.
- **The window's picture was painted with the plate's own palette**, in which entries that a state sets are nobody's: his eyes were blue, and gulls of all twelve places hung there in colours. `tools/ffsurf.py` `shots()` sets `eyes`, `birds` and `birds2` first. A table whose moving things are colours has to.

### 126.11 The whale's spout is a column, all the way up (2026-12-30)

The owner: *"Build the full spout"*, then *"the whale spout and the spout that the balls ride up overlap weirdly"*, *"sometimes it seems to shoot up from the side it is not on, and sometimes the spout is disconnected entirely from the lower spout"*. A VGA's (`ffvspout.inc`, whose head says how; `tools/ffspout.py`); a CGA and a Hercules have
the fountain they had.

- **Nothing of it is drawn twice.** An image draws the rows the ball has left since the last; that the water runs is three entries that take turns, 191 and the two that each end had over (`FFOS_JETL`, `_JET`, `_JETT`). There are none free now but by sharing.
- **The plate under it is kept in video memory**, in the places of loose things that are not drawn while it stands, so it takes no RAM. It passes behind two flippers a side; the table says of each of their poses which pixels of the column are free.
- **The fountain is its foot**: foam in the pit's mouth (`PIT`), a second before the ball goes, of the same water. The ways out of the pit are one curve each (`osim.py` `P_SPOUTL`, `P_SPOUTR`: every card's).
- **The whale draws its breath, and the ball to the middle of the pit** (`PIT`, `ffo_suck`: a 32nd of what is left a step, for every card). It has the ball wherever that met it, x 124 to 207, and the water starts in the middle: the ball rose beside it, or crossed it.
- **The ball turns and everybody goes on meanwhile**, which the owner played and chose. `make FF_SPOUT=steady` has them hold still, for whoever compares.
- Let go, its foot comes up 11 lines a refresh, and the foam goes last.

`tests/flipper/ffspout.py` throws from five places in the pit, reads every refresh, and plays each throw once more without a spout. Late images a throw, five a side and no flipper touched: 2.0 with it, 1.5 to 2 without. With a Shift every quarter of a second it is about twice today's, up to 4 in a row; and in an image that comes late the rows under the ball are
missing for one refresh, a few lines.

### 126.12 The boy has both his fins, and the shoal is struck (2026-12-30)

- **The boy was barefoot from the first ball**: on a VGA he is the trial's plate, which has him with one fin. His second is a box now, `FOOT` (`FFOV_BFOOT`), on him till it is won; and Ocho's upper right waits for it, as for the others' (`ffov_given`). Where `eightways.py` lets that fin hang the upper right comes by as it goes up, 41
  addresses of it, so he swings that foot, toes up (`trial.py` `foot()`; `boxes()` says "cut" when a box is in a flipper's way). 86 addresses, 1.3 KB.
- **The shoal that is met stays where it was, is struck and goes out**: nothing of it is drawn meanwhile. Its light and its shade are entries 7 and 11 (`ffsurfcast.py` `FRY`), two of the art's 48 that nothing was painted in; `FFOS_FISH` and `FFOS_FISH2` show white, gold, white, gold, gold, a light water and four steps to the deep's colour, `FFOV_FRYT` steps each,
  and then it is taken away. The splash that stood for it is a small card's still. The art has the two entries as it swims, in each look, so the plate may not be painted in them: `art_()` refuses.

- **A ball out of breath is flat, and no longer round as well**: a VGA drew the flat one as a loose thing and the round one over it all the way down (a small card had `[ffe_hide]` from `ffox_props`). `[ffo_flat]` is set in the image the flat one is there, and hides the other till the way down is over.

- **He ducks only when his eyes above are out of the view** (`FFOC_HIDES`, 276; `ocast.py` `HIDES`), on every card: a head under the board with his face over it in one view was two of him.
- **The moray breathes and blinks, and the crab snaps** (`ffov_idle`): `CRAB`, and `LID` and `JAW`, which lie over the moray's box and have only the addresses that differ, 18 to 75 for his 430. Of those two 0 is "as he was drawn", and he sets them so when he is drawn. **A breath that is over before it is drawn** asked for 0 still, whose picture is of him with the paddle: without it he had a dark slab on his chin till the next breath (one run of three of `ffo1.py`). What is asked for behind it is now the pair's own "as he was drawn" (`ffscene.py breath`). Asked only when in the view, and only of an image that has the time.

`ffscene.py fish`, `moray`, `flat`, `duck`, `idle` and `breath` hold these on the glass.

### 126.13 EIGHT WAYS pays less (2026-12-30)

The owner reached 9,999,999, the most there is: *"it was like 1.75m for a whale during hang eight, and I can almost infinitely get blimps during hang eight"*. The model's players said the same: two fifths of a game's points were the gondola in HANG EIGHT, some 390,000 a time, and a fifth was rides, each 10,000 more than the last without end.

| | before | now |
|---|---|---|
| the gondola, for each step of what is behind the door | 25,000; to 99 steps | 10,000; to 5. Again in the same HANG EIGHT it begins at one step, not two |
| the whale | 25,000 more each time | 15,000 more each time, to 75,000 |
| a ride | 10,000 more each time | 5,000 more each time, to 25,000 |
| gold, a pearl | 3,000 more each time | the same, to 15,000 |

`FFOC_MANY` (`osim.py` `MANY`) is 5 for all of them; HANG EIGHT is five times still. Which side the whale throws to, with both top fins won, is drawn by lot, for a count that stops has no turns. A game's points, 24 games of the model each, 10th / 50th / 90th of a hundred: who aims and misses 15%, 2.4M / 9.9M / 14.5M before (with no
limit) and 1.4M / 3.7M / 4.9M now; misses 30%, 2.4M / 7.0M / 11.2M and 0.9M / 3.1M / 4.2M; who aims at nothing, 0.3M / 2.5M / 6.5M and 0.2M / 1.1M / 2.3M. The help pages say the new numbers and are held to them (`ohelp.py` `facts()`). Best scores of before stay in who has them.

### 126.14 The small cards have their trial's art (2026-12-30)

The owner on the page of `surf/trial-small/`: the look is right. It is in the game on a CGA and a Hercules, by `surf/cards/cast.py`, which `scards.py` runs over `sprops.py`: who is drawn again, and the sky and the water that give way to them.
The two cards have 51 boxes (three new) and 26 loose pictures; nothing of the VGA's half changed, and its table file is the same to the byte.

- **Gulls and diver are STAMPS** (`FFLP_SOLID`, `ffloose.inc` `.stamp`): a whole picture with the flat ground it is on round it, no mask and no cell. The glass has it straight from the store. A move of a byte the way it goes (`FFLP_RIGHT`) and a scroll row up or down
  covers where it was; from anywhere else the plate is put back there, both in one image. No loose thing is in the picture (81), so a view that moves and a ball over one are as they were. A stamp lies on nobody, so it is laid again only for what met it. What is told costs 4 to 8 thousand clocks, and on the glass 8 on a CGA and 11 on a Hercules,
  twice that when it leaves a place.
- **So the ground has to be flat**: a gull is at one of twelve places (`ffox_perches`, the model's twelve moved to a whole byte and to a line at which the sky's dots are in step), and the diver's lane is black from side to side. `cast.py` `flat()` refuses a plate with anything there, at every place the model has him in; `tools/ffsurfc.py`
  `perches()` holds the code's twelve to the art's. He goes up and down with a kick or a move, never for a line alone.
- **The shoal is a box at each side** (`FFXB_SHOAL_L`, `_R`): half of them out from behind the rock, then six that close up and open. Its slot among the loose things is empty.
- **The whale's fountain is a box** (`FFXB_SPOUT`, `ffox_spout`): a dome while he has the ball, the fountain for 0.7 s as it goes, then drops. By where the ball is and not by the event's clock, which was over before the clip of it. The length of water that went under the ball all the way up is gone: his eye is open while any of this is there.
- **Two faces that the rule has not**: he blinks, a fifth of a second in seven, and winks when the diver is met (`FFOX_BLINK`, `FFOX_WINK`). The pelican blinks too. What lies on his head he takes with two level lids and a flat mouth, both of the rule's sour faces.
  No pose is without eyes any more.
- **The pelican's pouch is narrower than the trial's**, by some four pixels: his box met the left second fin's, and boxes may not. **The trial had lost the two anemones and the telly's knobs**, by a comparison with a place that was not the table's; they are back.
- **No thief and no cone** are among the pictures: `osim.py` has none now.

As played, `ffplay.py`, four games a card, half refresh (games differ by some five points):

| | flips with a late frame | late of 100 in a flip, elsewhere | late a minute | longest gap |
|---|---|---|---|---|
| CGA, before | 43% | 9.5, 1.2 | 42 | 67 ms |
| ...now | 39% | 9.5, 1.1 | 41 | 67 ms |
| Hercules, before | 38% | 7.4, 0.9 | 30 | 79 ms |
| ...now | 35% | 7.4, 0.7 | 27 | 79 ms |

The longest rows of late images, up to 13 on a CGA (11 before), are the view going up behind a flip while a display's page is written: nothing of the cast is done in them.

| bytes | before | now |
|---|---|---|
| a CGA: its pose store, what is behind the picture | 55,042, 7,269 | 55,674, 4,644 |
| a Hercules: behind the ball, behind the regions, behind the picture | 34,116, 51,408, 13,305 | 33,532, 48,376, 15,030 |
| the module of a CGA, a Hercules | 45,840, 54,528 | 45,952, 54,640 |
| the table's code left, a CGA, a Hercules | 5,888, 5,816 | 5,464, 5,396 |
| free in play with 454KB free at the launch, a CGA, a Hercules | 42.5KB, 11.0KB | 44.5KB, 13.0KB |

`flipper-ways-stage-cga` and `-herc` (`ffo1c.py --cast`) judge every refresh of it all, and now ask who was seen in two parts: a box that the wheel wrote before its image's sync is a pose ahead and whole, and is no longer counted among those that a stroke's boxes tore. Red on a box put in halves (it is
asked each run), and as before with `--break own`, `left`, `eyes`.

**Not there**: the trial's place half way between two of the gulls' twelve, for a tenth of a second (it is another hop's cost for every hop); the splash that stands for a shoal that is met is a loose picture still.

### 126.15 The diver is there, and a CGA's colours keep time (2026-12-31)

The owner, on a CGA: *"the diver constantly disappears (sometimes for seconds, even when not constantly flipping)"*, *"a switch to dim/white that happens when going underwater, sometimes, but not always"*, and *"the flashing during hang eight does not really work either"*.

**The diver.** `ffthere.py` plays and asks at every refresh whether he has half of him in the view, and whether the glass has him. As it was he was gone for 59% and 43% of that on a CGA (two games, up to 4.0 s at once; counted there with all of him in the view) and 23% and 32% on a Hercules. Three causes:

- **A thing over a flipper that the ball is near is put away** (124.6), and what was over one was asked with 22 lines to spare. His lane is under the two flippers by the board, so he went whenever the ball was within 100 lines of them. He meets them by one line on a CGA and by three on a Hercules: he is drawn no higher than
  `FFOX_DTOP`, and is asked nothing about flippers. `tools/ffsurfc.py` `lane()` holds those numbers to the art.
- **He was there only with all of him in the view**, and with the ball at the board the view ends in his lane. He is cut at its edge now, as a box is (`FFOX_DSEEN`).
- **He waited his turn among the gulls**, up to 20 images. Missed, he is the next, and goes in two images with half of a move's time or in six with none (`ffox_missed`, `FFOX_DMOST`, `FFOX_DLATE`).

He is gone for 2% to 3% of it now, 0.45 s at the longest, on both cards. The gulls' twelve places meet no flipper the ball is near for long, and they are as they were.

**The colours**, all of them two OUTs behind the sync:

- **The look was asked with the lamps**: every second asking of the rule, in an image that had the time, some 0.2 s apart and none in a flip. HANG EIGHT's beat was 0.2 s, so what was seen of it was chance. It is asked in every image now, before anything can put it off, and the beat is by the steps' own count, 32 of them each.
- **HANG EIGHT** changed the sea, which is colour 0 and most of the glass under water, from blue to purple. He is red and pink by turns now, on a sea that stays.
- **A wave's light is gone**: it was the sea in light blue, and under water, where a wave cannot be seen, a pale glass for half a second.
- **A ball out of breath** had the palette's dull half: grey for white. The sea goes black for it, and the rest is as bright as it was.

As played (`ffplay.py`, four games a card, half refresh): late a minute 41 before, 43 with the first of the three, 46 with all on a CGA; 27, 20 and 23 on a Hercules. Games differ by as much.

`flipper-ways-there-cga` and `-herc`. Red on the build before.

### 126.16 The game's own file is a sixth smaller (2026-12-31)

`FLIPPER.O88` rides on every disk of the game, so a KB of it is won on all of them. It is 77,346 bytes for 92,993: 15.6KB, 15 or 16 clusters. **Every module but the
VGA's is byte for byte what it was**, and of the VGA's one array has moved; nothing in play is another instruction.

**Code is packed by what each byte of it is** (`tools/ffcode.py`; `apps/flipper/ffcode.inc`). Four fifths of a packed module were single bytes that no match covers, each by the one
Huffman table for all. They are instructions: an opcode, the byte that says its operands, an address's low byte and its high one, a constant. Each has a table of its own now, and the unpacker
goes by the opcode from one to the next, so a byte is looked for among its like: 9 or 10% off a module, 4 off the window's part. The tables, 2.8KB, want no memory: they stand in the module's own place, in the zeros it ends in or, for the VGA's,
in a hole of them that is closed until the rest is made. `tools/ffpack.py` and the tables' files are untouched by it.

**The Hercules's module is told by the CGA's.** The two are one source (`ff6845.inc`), and 25.6KB of their 28 and 36 are the same instructions with other addresses. A Hercules reads the CGA's stream and 5.2KB behind it, unpacks the
CGA's module, tells its 1,577 addresses and 225 calls anew by a list of 64 shifts, and puts its own 10KB between. All in the module's own claim. The code for it is not in the spine: it is the first bytes of those 5.2KB (`ffdiff.asm`), called once
where they were unpacked. In the package the two rows name one place (`os88pkg.py`, a packer's `OF`: SPEC.md 20.12.7.8).

**Memory.** The new unpacker is 0.9KB of the spine and the sound's stop and volume, which nobody asked for, went; the unpacker's tables had 511 bytes before them for the sake of a 512-byte line, and
**variables stand there now**, in groups that go before the tables or behind them as they fit (`FFGRP`, `flipper.asm`). With 126.17's 184 bytes the spine takes 23,552 bytes, 512 more than before both. A VGA has them
back: the leaning rows of the whale's column (`sp_px`) are kept where only a table with a palette by state has room, and the module is under a line of 512. A CGA and a Hercules have half a KB less.
What a Hercules keeps after "Reload tables" is 3KB more; it counts as free and is given up first, as ever (85.6).

| bytes, packed | before | now |
|---|---|---|
| the spine (LZ4, the kernel's) | 16,916 | 17,789 |
| engine | 15,786 | 14,192 |
| VGA | 21,556 | 19,686 |
| CGA | 15,833 | 14,363 |
| Hercules | 16,565 | 5,241 behind the CGA's |
| the window's | 6,289 | 6,050 |
| `FLIPPER.O88` | 92,993 | **77,346** |

| clusters of 354 | before | with 126.17 | and this |
|---|---|---|---|
| `eight360.img` | 398 | 346 | **331** |
| `event360.img` | 267 | 264 | 249 |
| `640k-360.img` | 268 | 264 | 249 |
| `escap360.img` | 330 | 330 | 315 |
| `flip-720.img`, of 713 | 677 | 670 | 655 |

Guest seconds, MartyPC, Enter as the window comes up, one run each (`tests/flipper/ffload.py`); before is fa770e0b, now has 126.17 in it too, which is 0.2 to 0.4 s of a Hercules's:

| before / now | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 21.6 / 21.7 | 14.6 / 15.8 | 18.2 / 19.9 |
| 640K | 23.5 / 24.3 | 14.3 / 15.3 | 17.8 / 19.7 |
| ESCAPEMENT | 27.1 / 27.4 | 16.4 / 17.5 | 20.6 / 21.9 |
| EIGHT WAYS (before: 126.17's) | 31.2 / 33.4 | 17.3 / 18.8 | 20.4 / 22.5 |

So a VGA is 1 to 7% slower, a CGA 7 to 9%, a Hercules 7 to 11%. A launch the window has made ready unpacks none of it. The window comes up as soon as it did (3.6 to 4.1 s from the first read, 3.7 to 4.1 before).
Every byte the first nine load is what it was (`--against`); EIGHT WAYS was looked at on each card, launched, and launched again behind a press of "Reload tables".

`tests/flipper/ffcode86.py` (row `flipper-unpack-code`) runs it under Unicorn: the five parts whole, at the end of their own place and from another, and 2,400 damaged streams that write and read nothing outside. It found two faults in the first version:
a word read past our own segment, and a room under 3KB.

**Tried, and not kept.**

- The spine by LZB: 1.9KB less, and the window 0.7 s later.
- The tables' own code by the new way: 40 to 820 bytes a file for some 0.3 s of every launch, which a Hercules has not got. (`fpc_unpack` takes such a chunk by itself; its claim would have to be 3.3KB bigger while it unpacks.)
- The VGA's module told by the CGA's: 2.4KB less, and 14KB more to read and unpack.
- A list of the words that are met often, addresses and calls: 100 bytes a part.
- Dead code: there is hardly any (the sound's two, and nine bytes of the engine's).

### 126.17 What cards have in common is in a table's file once, and EIGHT WAYS is one disk (2026-12-31)

EIGHT WAYS and the game were 398 clusters of a 360KB disk's 354. Of the 311KB of its file some 50 were there two or three times:
the clips, a copy for each card (the VGA's with more behind them); the head's small chunks, behind each of the table's two codes; and most of the second code itself.
They are there once now, for every table, with nothing said in the table's own tool. `FF_ABI` is 21.

**A chunk may go behind another** (`FFDQ_MORE`, 80h over the entry's sequence): it is unpacked in the claim of the chunk of the same id, from byte `FFD_A` on.
So the file has what every card reads, and of a card with more only what is more. `tools/fftable.py` `once` does it: where a card has its own of what the others have too and it begins with theirs, it is cut there.
The claims are what they were: `ff_ulen` answers the two together.

**And what lies before it packs it.** A copy of the unpacker reaches back to the segment's first byte whatever it was told (117.4), so a stream may copy out of the chunk it goes behind, with not a byte more of code. `ffpack.py` `pack(src, before)` makes such.
A stream does where the other is sure to be there by then: a VGA reads what every card reads before its own; a CGA and a Hercules read theirs first, and theirs copy from nothing.

**The two codes.** The small cards' is every card's `FFC_CODE`, with the head's small chunks behind it. The VGA's is unpacked behind it, over the small ones, which have gone to their place by then, and moved down over it. Packed with the other before it, it is 9.8KB for 21.9.
No source was parted for it. The other way round is 0.2KB less, and the small cards' launches 1.5 s longer. For that while one claim is 55KB where it was 47, before a launch has any other.

**The sines** were four quarters of one: 0 to 256 are in the file, and a launch makes the rest (`ff_load`; 8 ms, reckoned), 1.5KB off every table's file for 48 bytes of `FLIPPER.O88`: 1.5KB on a disk with one table, 6KB with four.

`fftable.py` stops the build when two chunks of a file are the same bytes.

| the file, bytes | before | now |
|---|---|---|
| `EIGHTWAY.FFT`, every card's | 311,296 | **258,048** |
| ...a VGA's alone | 176,128 | 175,104 |
| ...a CGA's and a Hercules's | 139,264 | 137,216 |
| `640K.FFT` | 178,176 | 174,080 |
| `EVENTHZN.FFT` | 177,152 | 174,080 |
| `ESCAPE.FFT` | 241,664 | 241,664 |

(ESCAPEMENT's would be 2KB less: the order search left the VGA's ball and the Hercules's poses unturned this time, by 102.3's trade of 20KB for a second.)

| clusters of 354, with the game | before | now |
|---|---|---|
| `eight360.img`, EIGHT WAYS for every card | 398 | **346** |
| `event360.img` | 267 | 264 |
| `640k-360.img` | 268 | 264 |
| `escap360.img` | 330 | 330 |
| `flip-720.img`, of 713 | 677 | 670 |

**`make flippersurf` builds `eight360.img`** beside the two disks of 125, which stay. The spine is 184 bytes bigger, `FLIPPER.O88` 160.

A launch, guest seconds, MartyPC, Enter as the window comes up, one run each (`tests/flipper/ffload.py`; the place of a file's runs on the cylinders is worth up to half a second either way). EIGHT WAYS from 360KB disks: before, the two of 125; now, the one:

| before / now | VGA | CGA | Hercules |
|---|---|---|---|
| EIGHT WAYS | 31.2 / 32.8 | 17.3 / 18.1 | 20.4 / 21.4 |
| ...before, all cards on a 720KB disk | 33.6 | 20.5 | 24.7 |
| Event Horizon | 21.6 / 21.2 | 14.7 / 14.9 | 18.4 / 18.8 |
| 640K | 23.4 / 23.3 | 14.2 / 14.7 | 17.8 / 18.1 |
| ESCAPEMENT | 27.2 / 27.0 | 16.5 / 16.4 | 20.6 / 20.9 |

**Every byte a launch loads is what it was**: `ffload.py --save` on the build before and `--against` on this one, four tables on three cards.

**What is left.** The cast's pictures are in two or three of a card's chunks in part, 1 to 2KB a pair by LZMA, and the poses have some of the picture behind them: they go to other claims, or to a VGA's own memory, and a stream copies out of its own segment only.

**What the four table files share with each other** (LZMA, the four apart less the four together; a measure and no more). All of it is 25KB of some 850, and nothing of it is built:

| | bytes the four could have once |
|---|---|
| the tables' own code: the rules' and the show's common ways | 5,200 |
| the same in all four, to the byte: `FFC_TRIG`, `FFC_POLE`, `FFC_PATH` | 4,800 (1,650 a file) |
| the ball's frames, Hercules, VGA, CGA | 2,400, 2,350, 1,200 |
| the help pages: their foot, glyphs and common words | 1,400 |
| the collision maps and the regions | 1,150 |
| the sound: the banks, the songs | 700, 650 |
| the clips and pages | 650 |
| the pictures, all cards, and the window's | 2,100, 800 |
| the rest of the head | 1,050 |

Only the three that are the same could go without tying a table to another file: into the game, which a table is tied to already (`FF_ABI`). That is nothing on a disk with one table, for the game takes what the table gives, and some 5KB on one with four. The songs are each table's own.

### 126.18 The game packed two ways: a disk with room launches sooner (2026-12-31)

126.16's packing is 16KB less on a disk and up to 1.9 s more on a Hercules. The owner: *"when we get the final courses in, we'll see if we have room to trade back or not. We could, also, trade it back now on disks where we have room, and keep the savings on disks where we do not."*

`FLIPPER.O88` is built twice from the same modules, and the spine's unpacker takes either:

| | packed by | bytes | on |
|---|---|---|---|
| `build/fffast/flipper.o88` | `tools/fffast.py`: `ffpack.py`, each module by itself; the VGA's and the window's part by `ffcode.py` (126.19) | 92,141 | every disk there is: they have the room |
| `build/flipper.o88` | `tools/ffcode.py`, the Hercules's told by the CGA's | 77,346 | none now, but the test disks `escape-t720` and `eight-t720`; it is for a disk that has not the room |

Between them (the Hercules's whole, the rest by `ffcode.py`) is 87,138 bytes, and Event Horizon on a Hercules 0.2 s later than the fast one.

| clusters of 354 | small | fast |
|---|---|---|
| `eight360` | 331 | 345 |
| `escap360` | 315 | 329 |
| `event360`, `640k-360` | 249 | 263 |
| `flip-720`, three tables, of 713 | 655 | 669 |
| `flip-144`, all four, KB of 1,423 | 906 | 920 |

Guest seconds, Enter as the window comes up, one run each: before 126.16 and 126.17 / small / fast.

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 21.6 / 21.8 / 21.1 | 14.6 / 15.6 / 15.2 | 18.2 / 19.9 / 18.6 |
| 640K | 23.5 / 24.3 / 23.6 | 14.3 / 15.3 / 14.9 | 17.8 / 19.7 / 18.2 |
| ESCAPEMENT | 27.1 / 27.4 / not timed | 16.4 / 17.5 / 16.5 | 20.6 / 21.9 / 20.6 |
| EIGHT WAYS (before: two disks) | 31.2 / 33.4 / 32.9 | 17.3 / 18.8 / 17.9 | 20.4 / 22.5 / 21.3 |

**To change a disk over** is its rule's prerequisite in the Makefile, `$(BUILD)/fffast/flipper.o88` or `$(BUILD)/flipper.o88`. One or two clusters are to stay free for `FLIPPER.CFG` and the scores.

### 126.19 On the integration branch's new cut (2026-12-31)

The 270 commits from where `elendilon` was cut (8d657bf1) are replayed onto `elendilon-next`, whose base is `main` with the squash of #517: none of the history before the squash is under them. What `main`'s round had mended in the game stands as it merged, but for:

- **The ball's lines, held to a claim** (`ffl_v_bsize`, `ffl_sizes`): that code is gone here, for the ball is no longer shifted into a claim, and each module refuses a ball that is not of the lines it was built for (`FFV_INIT`).
- **The help pages lift the mood on an EGA too**: by `ffv_cregs`, which writes a look for either card (124.1).
- **"Reload tables" kept nothing on a VGA**: with `main`'s mends the VGA's module and the window's part, packed to launch soon, were 29,184 bytes by whole sectors where `FF_KEEPKB` is 28KB. Both are packed the small way in both packages now: 26,112 bytes, a disk's three clusters less, and 0.1 to 0.2 s more of a VGA's launch. `ffsize.py --keep` fails the build when a package's do not fit.
- **EIGHT WAYS had two of the faults, and is mended with the others**: `ffow_pageq` ends in `ffg_asked`, so the display is whole again behind a word of the engine's own, and `ffoq_target` keeps SI, the camera's speeds.

### 126.20 What a review of the round found (2027-01-01)

All of 2619f9807..1e8503ccb read by someone who had not written it.

- **The show behind a long game stood still on a VGA**: a game's reset puts the step clock to 0, and the sea's, the light's and the currents' next times were the old game's, up to four minutes on. `ffoq_new` begins them again (`ffov_new`). `ffscene.py attract`: 77, 44 and 43 changes in 5 s at the launch, 11, 36 and 11 behind a game of 20,000 steps before, 79, 44 and 44 now.
- **Both Shifts in one image**, CGA and Hercules: what lies on a flipper was put away for the left side's alone, and the right side's paid 2k to 4k clocks each to find it (`ffocx.inc`).
- **A stroke's `FLIP`**, one in each of its steps, went to four that have no use for it, some 2k clocks a step on a VGA; only `ffo_event` has it (`ffoc.asm`). **A fin that is not there** is told so once (`fffin.inc`).
- `ffk2.py` let a flipper's picture be six images old where it says three; it holds with three.

**As played, where the time goes** (`ffplay.py`, three games each, half refresh; late a minute):

| | VGA, 6 clocks a byte | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 4 | 8 | 11 |
| 640K | 20 | 38 | 24 |
| ESCAPEMENT | 18 | 45 | 35 |
| EIGHT WAYS | **211** (134 at 2 clocks a byte) | 56 | 28 |

### 126.21 The optimization round (2027-01-01)

Four went over the game at once, each with its own files: EIGHT WAYS on a VGA (126.22), the engine and the model (126.23), drawing on a CGA and a Hercules (126.24), sound and displays (126.25). No model's result changed, nor any picture but for when it comes.

As played (`ffplay.py`, half refresh), late images a minute, before (1e8503ccb, 126.20's table) and with all four. Before is three games each; now as it says. Games differ by a third.

| | VGA, 6 clocks a byte | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 4 / not played | 8 / not played | 11 / 6 (one) |
| 640K | 20 / 11 (two) | 38 / 25 (three, without 126.22 and 126.25) | 24 / 10 (one) |
| ESCAPEMENT | 18 / 11 (two) | 45 / 21 (three, without 126.22 and 126.25) | 35 / 15 (one) |
| EIGHT WAYS | 211 / 140 (three) | 56 / 22 (three) | 28 / not played |

The diver on a Hercules (`ffthere.py`, six games of 42 s, before / now): not there 4 of 100 of the time he should be, both; the longest at once 0.63 / 0.55 s, where the view comes down upon him while somebody flips. The row's half a second was too little for either: 0.7.

**The shipped engine is 64,000 bytes at most, a whole number of sectors (they are all used), and EIGHT WAYS on a VGA at 454KB free has nothing to spare**: a byte over and that launch is refused. `ffmem.py vga --tables ways` says so.

### 126.22 EIGHT WAYS on a VGA pays for less

| the same keys, somebody flipping, late images | before | `672b01c8b`, one rule short of it |
|---|---|---|
| OTI-037C, three seeds | 405 | 328 |
| PVGA1A, three seeds | 278 | 192 |
| CGA, Hercules, two seeds each | 51, 53 | 40, 46 |

As played (`ffplay.py`, three games, OTI-037C): 211 late a minute before, 164 now; 40.3 and 33.3 of 100 in a flip. Games differ by more than that, and three of `ffwhole.py --busy` showed nothing.

Figures are `ffclocks.py --mode flipping` on an OTI-037C (`FF_WAITS=oti037c`) unless they say otherwise: the same keys, 2,817 images of play of seeds 5, 11 and 31.
One build's late images differ by about ten of a seed's 120 from run to run.

#### An image that is done just before its sync shows first

Every table, every card (`ffeng.asm`, `..@ffe_t_mid`). Between the last of an image's work and the start address lay what the next image is to be given (`[ffe_need]`), a look whether the first
rise is past, the wheel, the displays' late pass and the rows ahead: 4.9k clocks when none of them had time for anything. Of 1,367 late images in three games 361 had been composed in those last 5k clocks.
Under `FFE_HURRY` counts from the sync, 1,600, which is the least that any of them keeps, the card has the start address first (a VGA; a ring card goes straight to the wait), and the rest is reckoned behind it with the clock that was read before.

#### The cast on a VGA (`ffocv.inc`)

- **Its colours are told before anything is drawn** (`ffov_drawn`, `ffo_props`): they are told whatever there is, and were 4k to 8k clocks nobody had reckoned with.
- **What a thing takes is an OTI-037C's**, nine times of ten, and holds for the PVGA1A, which is quicker: his mouth 14k clocks, a loose thing 39k, its cell alone 20k, the rest of it 20k.
- **An image that is late has till the next sync and no longer** (it was given 68k clocks whatever the hour), and one in which a page is being drawn is not late for that (its 4,500 counts were taken off before the question).
- **Nothing is begun in the image that copies a page to the display in the view**, but for whom the ball has met, and the diver when he has waited as long as he may.
- **Nobody stands longer than he did.** The diver waits no longer behind a flipper than else, and no longer for the second half of a move that was forced; one who stands waits 12 images and then goes, whatever the time; his head waits two.
  With no limit on who stands 300 images were late and not 328, and the boy stood for 0.97 s once: the two counts differ by little more than chance.
- **His head under the board goes in the image whose view has his eyes**, whatever that image has (`ffov_drawn`).

#### The cast in RAM is the test build's (FLIPPER-SPEC 121)

`ffcast.inc`, its spine part and `ffe_ahead`'s are under `FF_TEST`: no table that ships has one. 1.2KB of `FLIPPER.O88`; the module's claim is what it was, for the writer lay in the cover's room.

#### Tried and left: a page by lots and in two goes (branch history, `228db31f6`)

Of 76 images in the replays ("played" and flipping, OTI-037C) that had over 35k clocks of display most were writing the display OUT OF THE VIEW: a page on its way has `FFE_DLCHUNK` in every third image, whatever that has, and that is 48k clocks there.
It was made to write that one in lots of 24k and 12k, and to copy to the one in the view in two goes, the upper half before the compose and the lower behind the next image's ball. Late images that had over 15k of display went from 64 to 46, and all late images
from 120 to 122 as played and from 317 to 322 flipping: what one image no longer had, two others had. In two games with the two goes alone parts of two pages were seen for 28 ms at the worst, as before. Nothing gained, so it is out.

#### What raised the late images

The same keys (seeds 5 and 11, flipping, OTI-037C) on `e4f366f5b`, the commit before `ffocv.inc`, on the code this round began with, and on `672b01c8b` one rule short of it. Thousand clocks an image, in the mean:

| | before the cast of 126 | the round's beginning | now |
|---|---|---|---|
| late, of 1,813 | 163 | 296 | 236 |
| an image | 108.1 | 114.3 | 113.9 |
| the table's walk: who looks how, the draws, the colours told | 15.7 | 18.7 | 18.8 |
| poses (`ffe_poses`) | 1.8 | 3.9 | 3.8 |
| what goes to the glass behind the sync (`FFV_BALLW`) | 7.0 | 9.5 | 9.6 |
| `ffe_play`, in the steps | 4.2 | 6.4 | 6.4 |

So 6k clocks an image more, and not one thing: three of them are the cast (3k in its walk, 2.5k in the cells it pays), and as many are the engine's, which changed between the two as well: whose flipper is shown when, and how many steps an image takes.

### 126.23 The engine and the model pay for less

What changed in `ffphys.inc`, `ffpmac.inc`, `ffeng.asm` and `fffin.inc`; no value of any model
changes, and no picture.

#### What changed

- **A stroke from rest is read from a list** (`ffp_flippers_move`). A flipper that leaves an end of its swing standing
  has the same rates every time: `ffp_setup` works them out once, up (`ffp_fup`) and back (`ffp_fdn`), each with the
  address of the next; the last is its own next. `[ffp_fst]` is where in the list a flipper is, 1 when it stands, 0 when
  the model's rule is to be asked: for a stroke turned on its way, and for one the ball slows (`ffp_flipper_cap` writes
  0 where the cap's rate is under `W_UP`). A list is begun where the key changes (`.keys`), and past an end comes one
  rate of 0 (`ffp_fz`), with which the flipper stands. Places are added up, never kept. The flipper's words are read by
  a byte's distance from `[ffs_fp]`, so `ffp_swg` and `ffp_fst` stay right in front of `ffstate.inc`: elsewhere it
  assembles to the same with two bytes of distance, and is longer and slower.
- **A pose without MUL and DIV** (`ffe_poses` `.pose`): the product by shifts, the quotient, 5 at the most, by
  subtracting. It takes tables with 5 or 6 poses a flipper, which are all there are. Which Shift a flipper is on is read
  (`ffp_fkey`, eight places now; `ffe_homes` fills them for a table with eight).
- **A look at the clock** (`ffe_play` `.looks`) has the clock's lines in `ffe_wnow` itself and keeps its figures in
  registers. Where there is room for this step and the next at `FFE_SURE` each, the look before the next is not made;
  the one after it halves what the two took. A strike cancels that, as it cancels "sure of all of them".
- **Fins** (`fffin.inc`): how many steps to an end is a byte's division where the answer fits; which way one that goes
  either way goes is decided by the high parts' products where they come to 32,768 or more (two units from its line:
  the low bytes' are 32,640 at the most).
- **Bytes**: a fast ball's first half move calls the whole move's lines (`ffp_mfast0`, `[ffp_hm]`; 230 bytes for some 95
  clocks in such a step, by the count); `ffp_fnorm` has one pair of sums for both sides (the other side is `TCOS` with
  its sign turned); `ffp_at`, `ffp_take` and the copies round `ffp_move` are one `MOVSW` run; what `FFE_INIT` has just
  made 0 is not written again by `ffp_setup`; and the box that does not fit the flipper (`FBOX_FIT` off) is gone:
  `fftable.py` refuses a model that asks for it, as `ffk640.py` and `ffesc.py` do.

#### Counted and left

- **Refusing the other lower flipper's test before its multiplies.** 60,000 steps of Event Horizon's model: of the tests
  in a stroke 15% are out of the flipper's reach, and a third of those still have to say which side of it the ball is on.
  The compares cost the strikes what the rest would save.
- **The product across put off until the one along says "on the flipper"**: 22% of a stroke's tests are off an end; the
  two products saved there are what the other 78% pay for keeping the first one.
- **Flippers out of the view keep `ffe_poses`' walk alive while a Shift is held** (some 2k clocks by the count). Writing
  their place as "told" would change which picture one that comes into the view in mid-stroke has. Keeping the last
  walk's places and passing it over when nothing moved is exact, and wants some 135 bytes. By the recorded games it
  would answer in 7% of EIGHT WAYS' late images in a flip on a VGA, 0.8% on a CGA and none of 41 of 640K's: 0.1k a late
  image in the mean. Not done.
- **The wait for the first rise at half refresh on the ring cards** (`ffe_kwait`, `ffe_vrmid`): not touched in this round.

### 126.24 Drawing on a CGA and a Hercules

Every clock below is a replay's (MartyPC): one game a card, the same images on both builds.

#### What a late image is late by

Of 2,604 late images in the base's 24 games (ffplay.py, half refresh), 18 to 32 of 100 were over by nothing to speak of (52 on
Event Horizon's CGA), 36 to 49 by less than 4k clocks (79 there) and 53 to 65 by less than 10k (88). Each 2k clocks off a late image
is worth 6 to 10 late images in 100.

**Rows ahead are no cause.** They began behind the missed deadline in 2,255 of the 2,287 late images that had them; in the other 32 they ran 2k clocks past it at the most.

#### What changed

- **The sprites the picture is behind for are walked once for the ball** (`ffv_under1`, `[ffv_ul]`), not once by `ffv_fresh` and again by `ffv_sover` for each
  box. `ffv_fresh` itself reads its list and moves nothing up to the first entry it wants.
- **The ball's old box goes from the picture to the ring** (`ffv_mkold`, `BX_BUF` 0) and is not made in a buffer, when no sprite the picture is behind for lies on it,
  no loose thing is about, and it lies in one of a Hercules's claims. `ffv_boxw` has a block a width for each of the two steps, and a block goes round by itself.
- **Flippers' code for more than neighbours** (`ffpcode.inc`, `.more`). On the three tables with six poses, 23 to 48 changes of 100 are not to the next pose. Behind the
  neighbours' code, as far as the claim has room: 0-2, 3-5 and 2-5, and on a Hercules 0-3. On a CGA 0-3 is ESCAPEMENT's alone (187 of its changes, 30 of 640K's, one of Event Horizon's).
  No claim is larger for it. Without the claim everything is as it was.

#### Built, measured and taken out

- **Code for a change that is asked for, made in spare time.** The claim filled with pairs seen once; the writes behind the flip cost what they had.
- **Props by spans of eight lines.** ESCAPEMENT's wheel, pendulum and hour hand differ in 74, 36 and 30 of 100 bytes by spans, but change seldom: 0.2k clocks an image in all, by each prop's own number of changes.
- **Runs of equal words in the view's rows** (126.7 refused them by a sum): by pixel, one run a row saves 9 of 100 of EIGHT WAYS' row clocks and 1 to 3 of the others'.

- **A loose thing's move after 20 images that somebody flipped in, and not 20 that had no time alone.** One flipping game a card: 357 moves for 363 on a CGA and 311 both ways on a Hercules, the
  longest wait 23 and 36 images both ways, a Hercules's images over two refreshes 14 for 12. What keeps a gull standing is not that count.

#### Measured

As played (ffplay.py, half refresh, seeds 21, 11, 5), late a minute and late of 100 in a flip, before / now:

| | CGA | Hercules |
|---|---|---|
| ESCAPEMENT | 45, 9.8 / 30, 7.3 | 35, 6.9 / 20, 4.4 |
| 640K | 38, 10.3 / 31, 6.6 | 24, 7.0 / 24, 6.0 |
| EIGHT WAYS | seeds 21 and 11 alone: 64, 12.9 / 30, 6.5 | not played: the host stalled |
| Event Horizon | not played | not played |

ESCAPEMENT's launch: a CGA 17.82 s / 18.19 s, a Hercules 22.96 s / 23.39 s. With 454KB free all four tables launch and play on both cards.

#### For the owner: how fast the view goes

Late images a slower chase would have had in time, by the base's games; rows put off to the next image are not counted against it, so these are the most it can win.

| lines an image at most (now 28 on a Hercules, its own lines; a CGA goes 12 to 16 and seldom 24) | EIGHT WAYS | ESCAPEMENT | 640K | Event Horizon |
|---|---|---|---|---|
| Hercules, 24 | 9% | 15% | 14% | 25% |
| Hercules, 20 | 16% | 27% | 24% | 42% |
| CGA, 12 | 11% | 16% | 20% | 46% |

### 126.25 Sound and displays: where their time falls

Clocks are MartyPC's, 4.77 MHz, the ball at half refresh, a Sound
Blaster whose AdLib passes for an OPL3 (a real OPL2 is 460 clocks a register more).

#### What it was

An image's sound was made behind its flip, which is the next image's time: EIGHT WAYS on a VGA, 2,019 images of a game,
9.6k clocks in the mean, 19.8k at 90 of 100, 35.9k at the worst. By part, of 9.6k: the driver 2.2k and the kernel's door
to it with the interrupts 1.3k; the sequencer and the batch 5k. ("spine fs_owed" in ffplay.py's tables is SOUND.DRV:
it lies behind the spine's last symbol.) The image that made the sound then waited for its retrace, 30k to 60k clocks in
most; and one that was late waited for the third.

#### A frame's sound in its own wait (`ffdisp.inc` `ffe_snda`, `ffe_sndo`; `flipper.asm` `ff_sndcb`; `ffsnd.inc` `fs_ahead`)

Behind an image's work and the wheel, before the displays' late pass (but for a page that is on its way, below), in
goes, each begun only where the clock says it ends `FFE_NEAR` (1,536 counts) before the rise:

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

**What it costs**: the looks at the clock and the sums, 2k to 3k clocks of an image's wait. The engine is at most 64,000
bytes, a whole number of sectors: one byte over is 512 more of every launch, and EIGHT WAYS on a VGA at 454KB free is
then refused ("wants 323, has 322"). `ffmem.py vga --tables ways` says so.

#### A page on its way has the wait before the sound (`ffeng.asm`, `..@ffe_t_snda`)

With the sound always first a display came late: what the sound left was under the least a page's next piece asks for,
image after image, and a page went on by its forced turns alone, one piece in four images; one that stood and had a
figure to change waited twelve for each look. `ffo3.py vga`, the same 8,165 images, how many images the layer's words are
behind what is said:

| EIGHT WAYS, PVGA1A | 13 and more | over half a second (18 and more) | the worst | late images |
|---|---|---|---|---|
| before the round (1e8503ccb), two runs | 25, 26 | 2, 6 | 18, 21 | 182, 184 |
| the sound always first, two runs | 103, 125 | 35, 58 | 32, over 40 | 130 (one run) |
| ...the same build with the sound not ahead at all | 20 | 3 | 20 | 137 |
| the sound left out of an image whose rows had waited for two (`[ffe_dage]`) | 66 | 23 | 30 | 143 |
| the sound left out while a page is on its way | 22 | 0 | 17 | 138 |
| **the sound behind the page**, three runs alike | 12 | 0 | 16 | 127 |
| ...and the faces' normals made in `ffe_sndo`, below, its guard still 1,024, two runs | 13, 18 | 0 | 17 | 134 (one run) |
| **...as it is, its guard 2,048**, two runs | 24, 19 | 10, 7 | 27, 22 | 137, 129 |

The last row's images over half a second are at 3,041 and on in one run ('stand') and at 3,110 and 3,131 and on in the other ('go0',
'stand'), which are the places they were at before the round. One cause was read off image by image, at 3,036 to 3,050: a page that STANDS and has a
figure to change. An image with 900 counts or more, but fewer than the figure takes, draws nothing of it and still
sets `[ffe_dst]` to 0, so its forced turn does not come. A page on its way has a count of its own for that
(`[ffow_over + 1]`), a standing one has none. Not mended; it would be in `ffow_draw`, a table's code, and cost the engine no byte.

So it was the sound: with it alone off the counts are no worse than before the round. The round's other changes were not
turned off one by one for that reason (`[ffe_dslow]` is 243 of 256 on this card, 5%).

An image whose page is on its way (`[ffe_owns]`, which a table sets while it draws one) or whose last had no time for a
look (`[ffe_dst]`) has the late pass first and `ffe_snda` behind it. What that leaves the sound no time for goes behind the
flip, as all of it did. Every other image has the order it had. Late images, the same keys, flipping (`ffclocks.py`),
before / now, and with the normals of below: on an OTI-037C 100 / 101 / 95 (seed 5) and 99 / 88 / 90 (seed 11), on a CGA
(seed 5) 18, 9, 12 / 17, 10, 13, 15, 17 / 14.
With the sound left out of such images and not behind the page, 116 and 114 on the OTI.

It is paid for in `ffe_dline1`, which takes a line's counts once for all four kinds and gives them back in one place, and
in `ffe_display`'s six times the wait's age: the engine was 63,984 bytes with it, 16 under its 125 sectors.

#### The wait for the batch's time makes the faces' normals (`ffe_sndo`)

`ffp_nfill` was called in `ffe_kwait`'s rounds and nowhere else at half refresh, and `ffe_sndo` waits that wait itself when
there is a batch to send: on Event Horizon, a VGA, two of three flippers had their places 40 s on, where all had been there
in 2 s, and a strike worked its normal out in its own image. A round of `ffe_sndo`'s loop makes a place as `ffe_kwait`'s
does, while `FFE_SNDFILL` (2,048 counts) or more stay to the batch's time; all there, it is two compares. From the end of
the launch to all places, to the second:

| | VGA | CGA | Hercules |
|---|---|---|---|
| Event Horizon | 3 | 5 | 5 |
| 640K | 3 | 5 | 6 |
| ESCAPEMENT | 3 | 6 | 5 |

In the first two or three of them no place is made yet. A round that makes a place is 1,000 counts and 1,945 with a timer's tick in it
(Event Horizon, a VGA and a Hercules, 2,657 such rounds; 1,024 had been the guard first, by 1.7k clocks a place, and
was too little), so a batch is never sent later for one: with places always to make 7 of 160 and 7 of 150 batches found no
time in the wait, with none made 8 of 55 and 6 of 72.

#### The late pass knows a slow VGA

`ffe_dlate` gave `FFV_DLATE` the time there was in units timed on a card that holds the bus for nothing; `ffe_display`
has scaled it since 123.6 (`[ffe_dslow]`). On an OTI-037C a pass wrote 39% more than fitted.

#### Figures, with the other three agents' work in (0897bf7d3 / the merge)

The same keys, four steps an image, somebody flipping (`ffclocks.py`), late images: EIGHT WAYS on an OTI-037C 177 / 100
of 1,042 (seed 5) and 137 / 99 of 771 (seed 11); on a CGA 21 / 8 of 982. One build differs from itself by about ten.

As played (`ffplay.py`, three games; before 240 s each at most, now 120 s): late a minute, late of 100 images in a flip:
OTI 211, 40.3 / 140, 26.4; CGA 56, 11.8 / 22, 3.4. No stroke went from end to end with nothing between.

A VGA's displays (`ffparts.py`, PVGA1A, four games of 45 s a side): parts of two pages 28 ms at the worst and 14
before; a page the module has is all on the glass 214 ms on at the worst and 371 before, of 20 and 27 pages seen. How
long a page takes to reach the module was not measured.

Not sent in the wait: a batch that the rows ahead or the displays left no room for. On a Hercules 559 of 752 go there.

#### Tried and left

- **The sound keeps its counts from the displays** (`ffe_dtime` less `[ffe_sndw]`): more images had "no time", and a
  page's forced turn made those late.
- **A page's things drawn with less kept before the sync** (1,600, 2,800 and 3,200 counts for 4,608): no fewer late
  images at the last, more at the first.
- **A page's forced turn put off to the next image that can hold it**: no gain seen, and 60 bytes.

#### For the owner, or another day

- **SOUND.DRV's batch** (every program's): a call is 2.5k clocks before its first register, a register 900, of which the
  write and its waits are 335 here and 794 on a real OPL2. Some 570 a register are the driver's own tests (`opl_regok`, B0h's image).
