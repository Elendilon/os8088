# FIRESIDE-SPEC - the Christmas demo's contract

**FIRESIDE** (`apps/fireside/`, `FIRESIDE.O88`): a Christmas demo for a 4.77 MHz 8088 with a VGA. A warm log
cabin; Mrs. Claus in her rocking chair by the fire; a tree; snow at the window; and, when the camera climbs,
Santa on the roof with the sleigh and the reindeer. At least a dozen whole Christmas songs. No words on the
screen: the story is told by the picture. Everything fits one 360KB floppy. Cited as `FIRESIDE-SPEC N`.

**The engine, the kit, the packer, the songs and the document are [POSTCARD-SPEC](POSTCARD-SPEC.md)'s**, under the same section numbers; `apps/fireside/fireside.asm` is `apps/postcard/fimain.inc` assembled without `FI_CARDS`.
Here is what is Fireside's alone. Its scenes are painted by `apps/fireside/art/paint.py NAME`.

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

A blank takes 48 colours here, 32 while two moods are mixed.

## 4. The script

| command | |
|---|---|
| `("cam", line, sec)` | the camera to `line`, eased in and out; waits until it is there |
| `("pan", line, sec)` | the same, not waited for |
| `("fade", "out" or "in", sec)` | waits |
| `("song",)` | waits until the song that is playing has ended; without music it goes on at once |
| `("scene", name)` | fade out, another scene from its script's start, fade in; the music goes on. A scene always begins FRESH, as its document has it (even when it is the same one again), so a script that ends with this owes nothing: no clip need be brought home, and no step from its last pose to its first exists |

## 8. The engine

### 8.3 The songs, and the disk

`SONGS.FSM` (`fspack.py songs`): the sound bank and every song, one stream; all are in memory from the start. A song is over at its last order row; then there is a silence of 1.5 s. The
next scene's file is read AHEAD in those silences, two cylinders at a time and two reads a silence at the most, so that no disk is read under a song. When a script comes to
`scene` and the file is not whole, the song is waited for and the rest is read in the dark. A key asks for a scene at once.

While a scene is made a camera command waits until the picture and the holds of the clips on its way are.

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

`tests/postcard/pclib.py` and `pcjudge.py` hold the host's side: the DAC and the picture that a state of the engine must show. All are `soak`; `build/fire360.img` is what they boot.
