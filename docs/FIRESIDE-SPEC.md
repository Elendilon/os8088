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
- What is left of video memory is the engine's (poses kept there for latch copies, a second scene of 200 lines).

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
disk's form; `art/player.html` plays it in a browser.

## 6. Sound

`apps/flipper/ffsnd.inc` and `tools/ffmusic.py`'s formats, included, not copied: an AdLib or the PC speaker, one score. The songs are
`apps/fireside/music/*.bmu`, the instruments and effects `bank.bmb`. All tunes are in the public domain, the arrangements are ours. They play one after another over whatever
the picture does; **N** the next, **P** the one before.

Effects (names for `sfx`): `bells` (sleigh bells, a shake), `hoof` (a stamp on shingles), `thump` (a landing), `poof` (soot, snow
falling off a roof), `whoosh`, `creak` (the chair), `meow`, `chime` (a star, magic), `ding` (a clock, a glass), `knock`, `hoho`, `pop` (the fire), `tick`, `snore`.
