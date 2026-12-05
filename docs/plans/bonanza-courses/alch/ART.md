# THE ALCHEMIST'S SCALES: the art (2026-12-05)

Four pieces of PAINT and a clock. The paint costs **218 bytes of LZ4 and no mask**; the clock study's pick (`bal`,
[CLOCKS.md](CLOCKS.md)), installed in the tool by this stage, costs 282 more and frees 8 masks. [art.py](art.py) is
the artwork's SOURCE. It writes `apps/bonanza/courses/alch_*.bba` (committed) and the `art` lines, which
[sketch.py](sketch.py) puts in the course (`alch.bbc` stays generated). Every number here is MEASURED on the
tool's model with `BB_CACHE=0`. Nothing was seen on a real screen or an emulator.

*The brief is ALCH.md section 9 and the lead's: the refine left 6,372 bytes of the binding form (the 8-byte identity
form plus the song) with at least 2,500 to keep after the art, about 1,099 of LZ4 under the 90 s class's 18,825 (at
most ~700 of it for the art and the clock together) and 26 masks of 256 ("be very careful with masks"). So: floor
paint only, no sign and no gate art, one piece wherever the course's idea needs saying, and a clock that gives
masks back.*

## The pieces

![each piece in place, CGA over Hercules, zoomed: the two lanes and the landing; the cellar](art-pieces.png)

| piece | where | what it says | blocks | RAM (part and ident8) | LZ4 | masks |
|---|---|---|---|---|---|---|
| `alch_feather` | (30, 27), the causeway's LEFT lane, the tile before the beam's glass arm | **light: glass is across before the beam moves**, onto the HIGH ledge: a white feather edged and barbed in black, lying along the lane, its tip up it | 6 | 96 | 68 | 0 |
| `alch_anvil` | (31, 27), the causeway's RIGHT lane, beside it | **heavy: steel tips the beam at once**, down to the LOW ledge: a black anvil, its face lit grey, its horn to the right | 4 | 64 | 62 | 0 |
| `alch_level` | (29, 24), the brass steps' landing | **lay the beam level**: a small balance, its beam level on a fulcrum, two pans - roll on from here onto the raised arm | 3 | 48 | 36 | 0 |
| `alch_gold` | (43, 30), the cellar floor before the gold (exit 1) | **lead into gold**: two gold ingots stacked, a sparkle - the secret's reward, seen only once the lodestone has dragged the ball down | 4 | 64 | 42 | 0 |
| all four | | | **15** | **240** | **218** | **0** |

*(`art.py --price`: the course with the `bal` clocks, no song, each piece alone against no art.)*

- **The Scales weigh the ball** is the course's whole language. The two lanes look the same; the feather and the
  anvil tell the player which lane is the light one before the beam shows it. Both lie on the causeway's last
  tiles before the arms, where every ball is pushed up a lane; a ball rolls over both.
- **The landing's balance** says what the brass steps are for: the beam remembers its pose, and a ball rolled on
  from the landing lays it level. It is on (29, 24), the landing's cyan tile, so its white beam shows on the CGA.
- **The gold is in the cellar only** and nothing points at the cellar from the walk (it is the secret).
- **Tile colour decided the places.** The course's floor is a cyan and grey checker, and the brightest ink it has
  is that same grey, so a white form on a grey tile vanishes on the CGA (and on the Hercules, where grey is white).
  The feather, the landing's balance and the gold are on CYAN tiles; the anvil is black and stands on grey.
- **None lies on a prop's tile**: `art.py --check`'s KEEP_CLEAR (the pads, the start, flags 0 and 3, the circle's
  clock, the beam's near arm, the gold, the lodestones, the cellar's clock). The anvil and the level are lifted a
  pixel each to clear flag 0's and the beam's tiles.

### Not done, and why

The room (masks, and LZ4): no sign (a standing sign is geometry and costs masks; the course had 26 left); no paint
on the lens (it is a prop: paint goes beside a prop, never on it; the membrane draws itself); no flasks by the
retorts (the hall's -y side is the retorts themselves and the void); no lodestone mark (the lodestones' posts are
the magnets' tiles); no transmutation circle on the hub (an 8 x 8 octagon of paint is dozens of blocks); no
towers (`ALCH_TOWERS=1`, the refine's set dressing, stays off: three STONE walls are geometry and masks); no gate
art (the ring gate draws itself).

## The course with its art

The tool's own picture with the `bal` clocks, as the course ships on the test pathway.

![the whole picture, CGA](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

## What it costs, and the room left (MEASURED)

| | part (RAM, RECB 4, song in) | binding form (ident8 + song 1,065) | blocks | masks | records | LZ4 with the song | against 18,825 |
|---|---|---|---|---|---|---|---|
| the refine (crystal, no art) | 53,505 | 58,652 (6,372 spare) | 948 | 230 | 1,416 | 17,726 | 1,099 under |
| **as committed** (`bal` and the art) | **53,889** | **59,052 (5,972 spare)** | **981** | **222** | **1,416** | **18,226** | **599 under** |

*(Both rows are `bbcourse.py --strict -o DIR` with the song, and `measure.py --size` for the binding form.)*

Spent by the art and the clock together: **500 bytes of LZ4** (218 + 282) of the ~700 the lead allowed, and **400
bytes of the binding form**. Left for the owner: **599 bytes of LZ4** under the class budget, **5,972 bytes of the
binding form** (2,500 was the floor) and **34 masks** (8 more than the refine left).

## The checks after the art (MEASURED, `BB_CACHE=0`)

- **Compile.** `bbcourse.py --strict -o DIR` gives rc 0, no warning, nothing `accept`ed, ONE part (53,889 bytes;
  981 blocks, 1,416 records, 222 masks; the occluder pass at most 9 records a block, 36,010 clocks against 50,050).
  The route demo: 2,493 steps (45.3 s to the goal), COMPLETE, 0 falls, 4 Hops, 948 bytes - its runs are the
  refine's.
- **The GOLD run** (`measure.py --gold DIR`): 2,237 steps (40.7 s), exit 1, 0 falls, 3 Hops, 3 flags.
- **`--guide --log BZDALCH.BIN --log BZDALCH-GOLD.BIN`, both cards**: G9 (the start sees clock 0) and G10 (4 clocks,
  no two in one window) pass. CGA: route 45.3 s, 7 flights 0 panned, no clock touched, 6.2 s at most with no clock
  in view; GOLD 40.7 s, 7 flights 0 panned, no clock touched, 6.2 s. Hercules: the same, 6.4 s and 6.4 s.
- **Visibility on the RECORDED runs** (`measure.py --vis`): 0 of 5 marks BELOW, **0 hidden stretches over 0.5 s** on
  both runs (the route audit too).
- **The camera's dither map** (`measure.py --dither`, these two runs): 0 reversals at taps 8, 15 and 25, both runs,
  both cards.
- **Clocks' hidden runs**: 0, 0, 0, 2 gu against the bound 16 (CLOCKS.md).
- **The tool lift** (CLOCKS.md, "Tool support"): the default list's 35 outputs and the `.bz-crs` stamp `cmp`-identical
  before and after; the selfcheck count is in ALCH.md section 10.
- **Not re-run:** the camcheck and the whole selfcheck. The art moves no floor, prop, clock position or way.
