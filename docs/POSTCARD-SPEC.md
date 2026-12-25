# POSTCARD-SPEC - the second Christmas demo's contract

**POSTCARDS** (`apps/postcard/`, `POSTCARD.O88`): seven animated Christmas cards for a 4.77 MHz 8088 with a VGA, 320x240 in 256 colours at 60 Hz. No
story: a song plays, the card that is up is alive all over; the song ends, the card fades, the next one is there and fades in, and the next song plays.
Seven cards and sixteen songs, round and round: every card comes to have every song. Cited as `POSTCARD-SPEC N`.

It is FIRESIDE's engine, kit, packer and songs ([FIRESIDE-SPEC](FIRESIDE-SPEC.md)), **included, not copied**. That contract holds here but for what this one says.

## 1. The cards

| on the disk | file | card | its words |
|---|---|---|---|
| 1 | `HEARTH.CRD` | the living room: Mrs. Claus knits by the fire, the cat on the rug, the tree | Merry Christmas |
| 2 | `TOWN.CRD` | the village round its tree, the mountain, the moon and the aurora | Season's Greetings |
| 3 | `TOYSHOP.CRD` | a toyshop's window from the snowy pavement | Happy Holidays |
| 4 | `HARBOUR.CRD` | the lighthouse and the boats | Peace on Earth |
| 5 | `OAK.CRD` | the burrow under the old oak, the snowy wood on both sides | Warmest Wishes |
| 6 | `TRAIN.CRD` | the night train over the viaduct | Home for Christmas |
| 7 | `FLIGHT.CRD` | Santa and his team fly home over the clouds | To All a Good Night |

`POSTCARDS="..."` (make) names them, in the show's order; any documents of section 2 make a disk, two at the least for a show that changes.

## 2. A card's document

FIRESIDE-SPEC 5's, with `"view": 240`, `lines` 240, no split, and one zone: 1 + art + runs <= 256. `apps/postcard/art/<card>.py` paints it with `cardkit.py`, which is Fireside's `firekit.py` with a
line one unit high (`FIREKIT_CARD=1`), the frame (paper, rope and line of foil that gleam round the rim, holly) and the greeting (words from `art/words`, with a glint). The brief is `art/ARTISTS.md`.

The script has no camera: `wait`, `play`, `playw`, `loop`, `state`, `rate`, `mood`, `sfx`, `maybe`, `oneof`, `times`. At its end it begins again.

`tools/fspack.py` sees `view` and packs for a card: a refresh of 19,982 PIT counts (527 lines: the mode's vertical total is 525, and a VGA adds two), 64 colours a blank, a claim of 112 KB at the most with 84 for the cels and the poses they are made of, and 13,568 addresses of
video memory for cels.

## 3. The engine

`apps/postcard/postcard.asm` is `%define FI_CARDS` and `apps/fireside/fireside.asm`. Under that define the loader's words are its own (`ld_*`; in Fireside they are names for the show's), and `pcshow.inc` has the order of things.
Fireside's binary is the same, byte for byte, with and without this.

**Two decks.** Video memory is the page at 0, the page at 19,200, and behind them a half each, 13,568 addresses, for a card's cels. A deck is a page, its half, and a claim (the head and the rest of the cels).
One is shown; the loader makes the next card on the other, plate, poses, cels and all, in what the shown one leaves of each refresh. `pc_deal` turns the page: the loader's deck is the show's, everything in it at its start.

**The order.** (1) While a song plays: the next card is unpacked and made. (2) The song is over: in that silence, for a read stops the music, the file of the card AFTER the next is read, unless it is in memory still, by the card that is up, which moves on (`fi_hook`); then the light
goes, a sixteenth at a time, as fast as 64 colours a blank can follow. (3) It is dark: the page is turned, the light comes up, the next song begins. Files stay in memory while there is room; the one given up is the one that is wanted latest (`pc_shed`).

At the start the first card is shown as soon as its picture is unpacked; its file and the second's are read then, by the living picture, and the songs; then the music. Without music a card has 90 s.

A blank takes 64 colours: some 4,100 clocks of its 7,100, with interrupts off, for a tick's handler has no room between. One that is met over 380 PIT counts late gets none (`PC_LATE`): they wait for the next one, a sixtieth of a second,
where they would have met the picture's first lines. The loader stops 4,000 counts before a blank where Fireside's stops 2,600: that halves how often it happens.

### 3.1 Measured

On MartyPC, an IBM XT with a VGA (`os8088_xt_vga`, and `_sb` with an AdLib), under kern_big. Not run on a real machine, nor on kern_mega.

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
in the mean, one refresh of the toyshop's 98%; none is missed once the next card is ready. While one is being made about 2 refreshes in 100 get their colours a refresh late. The page is turned 0.8 to 0.9 s after a song without a read, 4 to 5 with one (2.4 to 3.5 s of it reading, by the lit card).
The heap has 8 to 47 KB free during the show, of 470 to 479.

## 4. The keys

**1** to **7** a card, at once (one that is not made yet from the dark), and the next song with it; **N** the next card with the next song, or the next song alone while the next card is still being made; **P** the song before; **M** the music off and on; **Space** all stands; **Esc**.

## 5. The checks

| script | rows | |
|---|---|---|
| `tests/postcard/pcplay.py` | `postcard-spk`, `postcard-fm` | the cards one after another on MartyPC's XT with a VGA: every finished frame against its document, pixel for pixel, while the next one is made and after; refreshes missed; the load; how long a page takes to turn; no read under a song; the claims after Esc. `--break pose` or `colour` must turn it red |
| `tests/postcard/pckeys.py` | `postcard-keys` | every key, and Esc while the disk is read, while a card is made, while it gets dark |

They stand on `tests/fireside/fslib.py` and `fsplay.py`'s `Judge`. MartyPC shows 400 of a 480-line mode's lines when its clock was not touched by the mode set: `os88marty.vga_relatch` puts that right, and a real card has no such thing.
