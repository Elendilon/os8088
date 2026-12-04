# SUGAR RUSH's art (CANDY)

*2026-12-04, the art step. [art.py](art.py) is the source: it draws every piece, writes
`apps/bonanza/courses/candy_*.bba`, and gives [sketch.py](sketch.py) the `art` lines, so a re-emitted course
keeps them. Every number here is MEASURED on the tool's model with `BB_CACHE=0`. Nothing has been seen on an
emulator or a real screen. The clocks are [CLOCKS.md](CLOCKS.md).*

## The pieces

All five pieces are FLOOR or FACE paint in the world form. None stands up, so none costs a mask. Each piece takes
the depth of the surface under it (SPEC.md 141.23.2), and the ball is drawn over it.

**The design rule this course found: make the paint REPEAT with the floor.** A picture block that repeats is
stored once. So a pattern fixed to its tile, the same on every tile of one colour, costs only the blocks it makes
unique, not the tiles it covers:
- The jelly glints cover all 48 jelly tiles and cost 0 blocks.
- The lace runs down 15 tiles and costs 8.
- The sprinkles cost the most, because the tiles round them differ (gumdrops, sand, the flag).

1. **`candy_bed`: the spring bed's arrows** (READING).
   - Two arrows point straight DOWN THE SCREEN on the bed's diagonal, (17, 14) and (18, 15). Each is blue with a
     white keyline.
   - They point into the spring block (19..20, 16..17).
   - They say the course's one skill ask before flag 0 in a single picture: steer onto the springs, then hold
     DOWN (CANDY.md section 3, the jellies).
2. **`candy_lace`: the liquorice lace** (PLACE, and reading).
   - A red liquorice twist runs down the middle lane of the slow way, 15 tiles from the bed to the landing.
   - It is blue-edged, with a white glint on each turn.
   - The lace runs straight down the screen, so its middle lane is ONE screen column. The stripes repeat every 8
     lines, so the blocks repeat down the band.
   - The plain checker band now reads as the lace the sheet names, a second way down beside the jellies.
3. **`candy_sprinkles`: hundreds and thousands** (PLACE).
   - Twelve 3-px dashes in magenta, blue, cyan and white sit on every plain tile of the landing and the counter.
   - They are left off the sand, the rail's side, each gumdrop's 2 x 2 and the cells behind it (an 11 px dome
     stands over them), and the flag's cell and the cells behind it.
4. **`candy_drips`: icing drips** (PLACE).
   - A white band of icing runs under each cake tier's front edges, on both front faces, with a drip every 8 px.
   - Drips longer than 2 px have a blue tip.
   - They are left off tier 1's right face beside the cake's clock, and off the faces under each spring block's
     own corner cells.
5. **`candy_jelly`: the jellies' shine** (PLACE).
   - The tool draws a bounce floor in its own hatch.
   - A curved white glint at each jelly tile's upper left makes the three trampolines read as jelly, and is
     carried on the Hercules.

![each piece in place, CGA over Hercules: the bed, the lace, the jellies, the counter, the cake](art-pieces.png)

The whole course with the art, in the course's own palette (`palette 1 ground 1`):
- [picture-cga.png](picture-cga.png)
- [picture-herc.png](picture-herc.png), at the Hercules' 2 px a CGA pixel across

## What each costs (`art.py --price DIR`, the play compile, no song; each piece alone against no art)

| piece | blocks | masks | records | 8-byte form | LZ4 |
|---|---|---|---|---|---|
| (no art) | 801 | 126 | 950 | 59,187 | 13,889 |
| candy_bed | +4 | 0 | 0 | +64 | +63 |
| candy_lace | +8 | 0 | 0 | +128 | +125 |
| candy_sprinkles | +32 | 0 | 0 | +512 | +367 |
| candy_drips | +16 | 0 | 0 | +256 | +247 |
| candy_jelly | 0 | 0 | 0 | 0 | +30 |
| **all five** | **+60** | **0** | **0** | **+960** | **+782** |

## The room left (the course as committed: the art in, the crystal clocks)

- **The binding size** (SPEC.md 141.30.4.1, the 8-byte identity form plus the song) is 60,147 + 1,792 =
  **61,939** of 65,024. That leaves **3,085 spare**.
- **With the gumball machine** once the tool has it: about **62,267**, which leaves **2,757** (PREDICTED: the
  measured +328 added). The art and the clock together spend 1,288 of the 4,045 the refine left. The owner keeps
  more than the 2,500 the lead asked for.
- **The part**: ONE part, **58,459** bytes with the song (it was 57,499).
- **Blocks**: 861.
- **Masks**: **126 of 256**, unchanged. 130 are left for the owner's occluder work.
- **LZ4**: **15,920** against the 90 s class's 18,825, so **2,905 under** (about 3,440 with the gumball
  machine's +468, PREDICTED).
- **First to strike** if the owner wants bytes back: `candy_sprinkles`, 512 of the 960.

## What was not done, and why

- **A "turn here" mark on the liquorice whip.** The whip is a banked chute: its top is not a flat tile, and the
  floor painter would lay a flat diamond over a sloped surface.
- **Stripes on the candy canes.** Every cane tile carries a boost, and the boost's arrow is the prop's own
  drawing. The guide's rule is paint beside a prop, never on it.
- **The lip's "jump" chevron.** The lip is a ramp, with the same reason as the whip.
- **A cherry on the cup.** The cup is a goal.
- **Chocolate on the river.** The water is the tool's.
- **Standing signs** (a giant lollipop in the void): each one is unique blocks and masks. The course reads
  without one.
- **The course has no gate, so there is no gate art.**

## Checks after the art (the course as committed)

- **The compile under `--strict`**: rc 0, no warning, ONE part. The route demo takes 2,024 steps (37.06 s), is
  COMPLETE, and has 0 falls.
- **The lace's run** (`measure.py --lace`): 2,134 steps (38.8 s), 0 falls.
- **`--guide --log BZDCANDY.BIN --log BZDCANDY-LACE.BIN`**: passes on both cards with every figure as before.
  - G1: 36.8 / 38.8 s.
  - G3: 5 / 6 flights, 0 panned.
  - G9 and G10 pass. G11: no clock touched.
  - G12: 12.6 / 13.5 s on the CGA, 11.0 / 11.2 s on the Hercules.
- **Visibility on both RECORDED runs**: 0 of 20 marks below, 0 hidden stretches over 0.5 s.
- **`art.py --check`**: every line is in the course as printed, and no piece covers a prop, flag, clock, start,
  cup or candle tile.
- **`--selfcheck --jobs 2 --only art,courses,clockvis,clockrule,blocks,budget`, CANDY alone**: 64 ok, 3 FAIL.
  All three fails belong to the one-course list, not the course: the retired re-stamp's demos, and TRIAL's
  clock controls twice. These are the same three BAY and HEDGE name.
- **Not re-run**: the whole selfcheck and the camera checks. The art moved no floor, prop, clock or way: the
  re-emitted course differs from the refine's only in its `art` lines and their comment.
