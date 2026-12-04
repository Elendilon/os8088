# SUGAR RUSH's clocks (CANDY): the study and the pick

**INSTALLED (2026-12-04, the clock integration pass).** `gumb0` - `gumb2` are in `tools/bbcourse.py`
(`_clock_gumb`, its price plate through the shared `_clock_label`; SPEC.md 141.18.5.2), drawing exactly what
[clocks/frames.py](clocks/frames.py) draws (every pixel and top compared), and `candy.bbc` names them
(`sketch.py --bbc --force`). MEASURED on the course as written (`BB_CACHE=0`): ONE part, 58,763 bytes in RAM with
the song; the 8-byte form 60,491 + the song's 1,771 stored = **62,262, 2,762 under 65,024** (the stock crystal's
61,918); 876 blocks, 128 masks, 959 records, LZ4 16,395 with the song (+475 on the crystal's); `--strict` clean;
`--guide` with the route demo and the lace's run passes on both cards; visibility 0 hidden stretches on every
run. The paragraphs below were written before the install.

*2026-12-04, the art step. The method is [../clockkit.py](../clockkit.py)'s: [clocks/frames.py](clocks/frames.py)
holds the concepts, drawn with the tool's own `_ClockArt` around `clock_face_geom`'s digit blocks.
[clocks/sheet.py](clocks/sheet.py) compiles the course with each concept on its three clocks, prices it, and
crops each clock out of the real picture on both cards. Every number here is MEASURED on the tool's model with
`BB_CACHE=0`, and none of it has been seen on an emulator or a screen. **THE COURSE SHIPS THE CRYSTAL** until the
lead lifts the pick into `tools/bbcourse.py` (the last section of this file).*

The course has three clocks. In the file's order they are: the MACHINE (8, 8), beside the globe the ball starts
in; the FOREST (29, 41), west of the lollipop bumpers; and the CAKE (54, 48), east of tier 1, beside the climb.

## The concepts

![every frame on a plain block, CGA over Hercules](clocks/frames.png)

- **`gumb`, a GUMBALL MACHINE. This is the pick.** You are the gumball, and the course starts inside the
  machine's globe. The clock is that machine: a glass globe on a pink body, with the digits on the body's white
  price plate, a chute under the plate, a leg, and a foot on the tile. **The globe EMPTIES down the course**:
  - `gumb0` (the machine): full to the lid.
  - `gumb1` (the forest): half empty, and one gumball has rolled out onto the tile.
  - `gumb2` (the cake): a last few on the bottom, and three out on the tile.

  The gumballs are magenta, white and blue, so a full globe and an empty one also differ on the Hercules, where
  cyan and magenta are one grey.
  - **First draw**: a crystal-sized globe drawn round the digits. The label took the globe's middle and left a
    rim too thin for one 3 x 3 gumball, so the fill could not be seen.
  - **The redraw** puts the globe over the digits, the way a real machine's price plate sits under its globe.
- **`cndl`, a BIRTHDAY CANDLE**: a fat candle striped pink and white, on a saucer, with the digits on a white
  band. It BURNS DOWN to the cake: tall at the machine, half at the forest, and a dripping stub at the cake.
  It is the cheapest of the three, and it rhymes with the cake's eight candles. But it says "birthday", not
  "sweet shop".
- **`lolly`, a LOLLIPOP** whose swirl is licked away: three turns, then two, then a curl. It was drawn only and
  never compiled. With the digits across it, a crystal-sized disc leaves no room for a spiral (see the preview),
  and a bigger disc would cost what `gumb` does without its story.

The thin parts are PAINT (`put(..., "shadow")`), not the clock's geometry: the gumballs out on the tile and the
candle's saucer. This follows the guide's top note on art.

## What each costs (`clocks/sheet.py crystal gumb cndl`, the course before the art, no song)

| concept | blocks | masks | records | part | 8-byte form | LZ4 | longest hidden run behind each clock (bound 16 gu) |
|---|---|---|---|---|---|---|---|
| crystal (shipped) | 801 | 126 | 950 | 55,707 | 59,187 | 13,889 | 0, 0, 8 |
| **gumb (the pick)** | 815 (+14) | 128 (+2) | 959 (+9) | 56,003 (+296) | **59,515 (+328)** | 14,357 (+468) | 0, 0, 9 |
| cndl | 810 (+9) | 119 (-7) | 958 (+8) | 55,757 (+50) | 59,283 (+96) | 14,112 (+223) | 0, 0, 6 |

- **With the art and the song** (PREDICTED, the measured differences added): the gumball machine brings the
  binding size from 61,939 to about **62,267, which leaves 2,757 spare** (the lead's floor is 2,500).
- **The candle** would bring it to about 62,035.
- The pick costs 232 bytes more than the candle. The study judged the story worth that: the start's globe
  runs out of gumballs as the clock runs out of time.

![the three clocks in place, CGA: crystal, gumb, cndl](clocks/overview-cga.png)

![the same on the Hercules](clocks/overview-herc.png)

- **On the Hercules the gumball machine's digits are black on white**, where the crystal's sit in a checker.
- **The cake's machine stands in front of tier 1's cyan face.** Its empty globe is cyan on cyan there, and only
  its blue edge carries it. That is acceptable for "empty", but it is the weakest crop.

## Rules each one keeps

- **G9, G10, G12**: no clock moved and no `digits` offset is used. The digits' blocks are the crystal's, so
  every window the guide measures is unchanged: the start's window holds clock 0, no two clocks share a window,
  and the longest stretch with no clock in view is 12.6 s on the CGA and 11.0 s on the Hercules.
- **G11**: no run touches a clock. This too is unchanged.
- **Hidden runs**: the hidden run behind the cake's clock goes from 8 to 9 gu (bound 16).
- **Something says where the player is**: how full the globe is.

## Tool support (what installing the gumball machine takes: the lead's serial pass)

`gumb` costs no guest byte: a frame is drawn into the picture at compile time. In `tools/bbcourse.py`:

1. Copy these from [clocks/frames.py](clocks/frames.py) and put them beside `_clock_chest`:
   - the constants `GUM_FILL`, `GUM_OUT` and `_GUM`, renamed `_GUMB_FILL`, `_GUMB_OUT` and `_GUMB_BALL` for the
     flat namespace;
   - the helper `_label`, renamed `_gumb_label`;
   - the function `_gumb`, renamed `_clock_gumb(p, x0, y0, tops, pos)`.

   Then:
   - Drop `_clock_gumb`'s first parameter `B` and every `B.` prefix (`B._ClockArt`, `B._clock_top_shadow` and
     `B.BLK` .. `B.WHT` are the module's own names).
   - Drop its line `BLK, CYN, MAG, WHT = ...`.
   - `_label`'s `BLK, WHT = 0, 3` may stay, or use the module's names.
   - `_cndl` and `_lolly` are the study's other concepts and are NOT lifted.
2. Register the three frames after it, as `hour` is:

       for _k in range(3):
           _CLOCK_DRAW["gumb%d" % _k] = (lambda q: lambda p, x0, y0, tops: _clock_gumb(p, x0, y0, tops, q))(_k)

3. Add `"gumb0", "gumb1", "gumb2"` to the end of `CLOCK_STYLES`.
4. Add a paragraph to SPEC.md 141.18.5.2 beside `chest`, saying:
   - **What it is**: SUGAR RUSH's GUMBALL MACHINE, in palette 1's inks by index under `ground 1` (the tool's
     black is that course's dark blue on the CGA). A cyan glass globe stands over a pink body. The digits are on
     the body's white price plate, with a chute under it, a pink leg and a foot on the tile.
   - **How it changes down the course**: the gumballs in the globe run out. `gumb0` is full, `gumb1` is half
     full with one gumball out on the tile, and `gumb2` has a few left with three out. The gumballs on the tile
     are paint. There is no `digits` offset.
   - **What it costs**, MEASURED on CANDY against the default frame (before its art, no song): blocks 801 ->
     815, masks 126 -> 128, records 950 -> 959, RAM +296, the 8-byte form +328, LZ4 +468. The hidden runs
     behind the clocks go from 0, 0, 8 to 0, 0, 9.
5. Re-emit the course with `python3 docs/plans/bonanza-courses/candy/sketch.py --bbc --force`.
   - It names the three frames BY ITSELF once `CLOCK_STYLES` has them (its `_frames()`; `--gumb` forces them
     before that).
   - The clock lines become `clock 8 8 frame gumb0`, `clock 29 41 frame gumb1` and `clock 54 48 frame gumb2`.
     Their comments say how full each globe is.
   - Nothing else in the file moves.
6. Check with `BB_CACHE=0`:
   - the compile under `--strict`: still ONE part, with the binding size about 62,267;
   - `--guide` with the route demo and the log from `measure.py --lace DIR`;
   - `--selfcheck --only clockocc,clockdig` on the default list (those two sections draw every shipped frame);
   - `--only clockvis,clockrule` with CANDY.
