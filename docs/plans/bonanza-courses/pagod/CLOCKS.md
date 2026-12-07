# PORCELAIN PAGODA: the clocks

**INSTALLED (2026-12-04, the clock integration pass, second round).** `joss0` - `joss3` are in `tools/bbcourse.py`
(`_clock_joss`, `_clock_porcelain`; SPEC.md 142.18.5.2), drawing exactly what [clocks/frames.py](clocks/frames.py)
draws (every pixel and top compared, 2 and 3 digits at three heights), and `pagod.bbc` names them (`sketch.py
--bbc --force`; only the four `clock` lines moved: `joss2`, `joss3`, `joss1`, `joss0` down the file). MEASURED on
the course as written (`BB_CACHE=0`): ONE part, 49,900 bytes in RAM with the song; the 8-byte form 51,886 + the
song's 1,460 stored = **53,346, 11,678 under 65,024** (the stock crystal's 53,266); 907 blocks, 126 masks, 947
records; LZ4 16,156 with the song (+306 on the crystal's); `--strict` clean; `--guide` with the regenerated route
demo passes on both cards; visibility 0 hidden stretches over 0.5 s on the route and the route demo. The
paragraphs below were written before the install.

*The art step, 2026-12-04. The method is [../clockkit.py](../clockkit.py)'s and the brief the course guide's G23:
a clock that belongs to the place and shows time running out by what it does. The concepts are drawn, priced
and checked in [clocks/frames.py](clocks/frames.py); [clocks/sheet.py](clocks/sheet.py) compiles the course with
each concept on its four clocks and crops them out of the course's real picture. Nothing here was seen on a
screen or an emulator: the pictures are the tool's own picture, read back.*

**The pick: `joss`, an INCENSE CLOCK - a blue-and-white porcelain censer on a lacquered stand, the digits on its
belly, and a stick of incense in its ash that burns down the course.** China told the hours by burning incense,
and this course's one great fall is ridden down an incense burner's smoke, so the clock and the course's key
read are the same thing. The course does not name it yet: a clock frame is code in `tools/bbcourse.py`, which a
course agent may not change, so `pagod.bbc` ships the stock `crystal` until the lead's serial pass adds
`joss0`..`joss3`, and `pagod/sketch.py` then names them by itself (its `_frames()`, as manor's and bay's do).
The last section says exactly what that takes.

## The four clocks and where the route meets them

| clock (file order) | cell | z | where | the route meets it | frame |
|---|---|---|---|---|---|
| 0 | (15, 12) | 17 | the finial | third, about 25 s | `joss2`: half burnt |
| 1 | (30, 5) | 10 | the burner's tower | last, about 41 s | `joss3`: a smouldering STUB |
| 2 | (22, 21) | 8 | roof 2's right eave | second, the climb (about 10 - 20 s) | `joss1`: three-quarters |
| 3 | (29, 33) | 2 | the garden, before the shrine | at the start (0 s), and in the cup's window | `joss0`: a TALL stick |

The file's order is not the route's, so each concept's frames read 2, 3, 1, 0 down the file. The garden clock is
both the start's and the cup's (G9 and `finish_clock_rule`); it carries the full stick, because it is the first
one a player reads.

## The concepts

![every frame on a plain block, CGA over Hercules: joss and crack; columns in the file's order](clocks/frames.png)

- **`joss`** (the pick): a round porcelain censer, white with a cobalt band over and under the digits, a key-fret
  under its rim, cobalt petals round its foot and two cobalt ring ears; it stands on a lacquer-red post with a
  splayed foot. A stick stands in the grey ash of its mouth, white on its lit side and lacquer red on the other,
  an ember on its tip and a curl of smoke rising off it. It BURNS DOWN: 22 px of stick at the gate, 16 on roof
  2's eave, 10 at the finial, a 3 px stub at the burner's tower with its ash fallen on the rim - and the smoke
  rises higher the shorter the stick (5, 7, 9, 12 px). The stick, ember, smoke, ash and shadow are paint.
- **`crack`**: a tall blue-and-white vase (a meiping: lip, neck, cloud-painted shoulder, the digits on its belly,
  lotus panels round its foot) whose glaze CRACKS as the time goes - whole at the gate, a hairline down from the
  lip on roof 2's eave, branching down the belly at the finial, through to the foot with a red chip out of the
  lip at the tower. It is the vase the descent carries; the cracks are paint.

![each concept in place on the course, CGA: a row a clock (finial, tower, roof 2's eave, gate), a column a concept](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

## What each costs (MEASURED: `BB_CACHE=0 JOBS=2 clocks/sheet.py`, the course before the art, the song in the binding form)

| concept | blocks | masks | records | RAM part (no song) | the form that binds (8-byte form + song 1,460) | LZ4 (no song) | the longest wholly-hidden run behind each clock (bound 16) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 810 | 129 | 947 | 46,944 | 51,874 | 13,402 | 0, 0, 2, 0 |
| **joss** | 822 (+12) | **126 (-3)** | 947 | 47,066 (+122) | 51,986 (+112) | 13,712 (**+310**) | **0, 0, 0, 0** |
| crack | 812 (+2) | 133 (+4) | 949 (+2) | 47,056 (+112) | 51,986 (+112) | 13,775 (+373) | 0, 0, 11, 0 |

(Each row's own `.txt` beside the frames is the kit's print of it.)

**On the course as committed (its art in), installed in-process** (`clocks/sheet.py --installed joss
DIR/BZDPAGOD.BIN`, `BB_CACHE=0`): blocks 907, masks **126**, records 947; RAM 48,426; the binding form
**53,346** (11,678 under 65,024); LZ4 15,096 without the song, about **16,152** with it; the hidden runs behind
the four clocks 0, 0, 0, 0. `guide_run_checks` on the route demo, both cards: G1 53.1 s, 11 flights, 0 panned,
no clock touched, G12 9.3 s (CGA) and 7.1 s (Hercules) - exactly the crystal's; G9 and G10 pass. The visibility
on the recorded route demo: 0 of 6 marks below, 0 hidden stretches over 0.5 s.

## Why the incense clock

- **It is the course's own key read.** The one thing a player must find on the way down is the incense burner's
  smoke; a clock that is a censer trailing smoke says "incense, smoke" four times before the player meets the
  burner, and its stick getting shorter is time running out in any language.
- **It reads on both cards.** The stick is white on its lit side, so it is a white line on the Hercules as well as
  a red one on the CGA; the bowl is white porcelain, so the digits are black on white everywhere. The crack's
  states are a few black pixels on a busy glaze: plain at the frame preview's zoom, hard to compare in play.
- **It is cheap and hides nothing.** +310 LZ4, three masks FEWER than the crystal, and no ball is wholly hidden
  behind any of the four (the crystal hid it 2 steps behind roof 2's eave clock; the vase 11).
- **The runner-up is `crack`**, if the owner wants the vase's peril on the clocks rather than the incense: change
  `CLOCK_FRAMES` in `sketch.py` to `crack2, crack3, crack1, crack0` and lift `_crack` and `_seg` in the steps
  below instead of `_joss`.

## Tool support (what installing the incense clock takes: the lead's serial pass)

`joss` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the constants `JOSS_STICK`, `JOSS_SMOKE` and `_SMOKE`, renamed `_JOSS_STICK`, `_JOSS_SMOKE` and `_JOSS_CURL`
     for the flat namespace;
   - the functions `_porcelain` and `_joss`, renamed `_clock_porcelain(wx0, wx1, wy0, wy1, xl, xr)` and
     `_clock_joss(p, x0, y0, tops, pos)`.

   Then drop the first parameter `B` from both and every `B.` prefix (`B._ClockArt`, `B._clock_top_shadow`,
   `B.BLK` .. `B.WHT` are the module's own names), and `_clock_joss`'s line `BLK, CYN, MAG, WHT = ...`.
   `_crack` and `_seg` are the study's other concept and are NOT lifted.
2. Register the four frames after it, as `hour` is:

       for _k in range(4):
           _CLOCK_DRAW["joss%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_joss(p, x0, y0, tops, q))(_k)

3. Add `"joss0", "joss1", "joss2", "joss3"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 142.18.5.2 beside `chest`, saying:
   - **What it is**: PORCELAIN PAGODA's INCENSE CLOCK, in palette 2's inks by index (the course is `palette 2`:
     black, light cyan, light red, white): a round white porcelain censer on a lacquer-red post, the digits on its
     belly between two cyan bands, a key-fret under its rim, cyan petals round its foot and two cyan ring ears; a
     stick of incense standing in its ash, an ember on its tip and a curl of smoke over it.
   - **How it changes down the course**: it burns down. `joss0` has 22 px of stick, `joss1` 16, `joss2` 10 and
     `joss3` a 3 px stub with ash fallen on the rim; the smoke rises 5, 7, 9 and 12 px. The stick, its ember, the
     smoke, the ash and the shadow are paint. There is no `digits` offset.
   - **What it costs**, MEASURED on PAGOD against the default frame (before its art, the song in): blocks 810 ->
     822, masks 129 -> 126, records 947 -> 947, RAM +122, the binding form +112, LZ4 +310. The hidden runs
     behind the clocks go from 0, 0, 2, 0 to 0, 0, 0, 0.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/pagod/sketch.py --bbc --force`.
   - It names the four frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--joss` forces them
     before that).
   - The clock lines become `clock 15 12 frame joss2`, `clock 30 5 frame joss3`, `clock 22 21 frame joss1` and
     `clock 29 33 frame joss0`. Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict` (`-o DIR`): still ONE part; the route demo regenerated;
   - `--guide` with `DIR/BZDPAGOD.BIN`, and `art.py --check --log DIR/BZDPAGOD.BIN` (the visibility on the
     recorded run);
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with PAGOD.
