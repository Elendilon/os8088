# DRAGON'S SPINE: the art

*The art step, 2026-12-04. [art.py](art.py) is the artwork's SOURCE. It draws each piece in the course's own
projection, writes it as `apps/bonanza/courses/spine_*.bba`, and gives `spine/sketch.py` its `art` line, so a
re-emitted course keeps its art and a piece is struck by naming it in `STRUCK`. The clocks are in
[CLOCKS.md](CLOCKS.md). Every number here is MEASURED on the tool's model with `BB_CACHE=0`. Nothing was seen
on a screen or an emulator: the pictures are the tool's own picture, read back.*

The course IS a dragon: the ball runs its back from the tail to the crown while its spines ripple in a wave. The
art's one job is to make the body read as a dragon for the fewest bytes, with **scales, an eye and a brow,
teeth, and horns**. The palette is `palette 0 dim`: black, dim green (the scales), dim red (the belly's faces)
and a brown that is the brightest ink the course has (bone, horn, the eye's iris). On the Hercules brown is
white and green and red are one grey checker, so every piece is drawn in brown and black first.

Every piece is PAINT on a floor top or a block's face. It costs picture blocks and no occluder mask, and none
lies on a prop, a flag, a pad, a clock, the start or the cup (`art.py --check` refuses one that does). No paint
is on a TOP where the play is. The first draw of the scales put them on the hip's and the back's tops, and there
they read as a pop-up spike's four slits. On a course made of spikes that is a lie, so the scales went to the
SIDES.

## The pieces

![each piece in place: the crown and the eye, the back's three vertebrae, the tail's tip, the snout; CGA over Hercules](art-pieces.png)

| piece | where | what it says | blocks | 8-byte form | LZ4 | masks |
|---|---|---|---|---|---|---|
| **the eye** (`spine_eye`) | the crown, round the cup (23, 5), along the cup's row | the CUP IS THE DRAGON'S EYE: a red almond outlined in black lids with the cup's tile as its iris and the hole as its pupil, and a ridged brown brow along the upper lid toward the horn. The clock at (17, 5) is the other eye (CLOCKS.md) | 25 | 400 | 320 | 0 |
| **the scales** (`spine_scales`) | the side faces of the tail, the waist, the hip, all three vertebrae and the withers (19 left faces, 17 right) | the BODY: rows of scales on the red belly's sides, a brown rim and a black shadow each, half a scale on every row. On the vertebrae they make each step a separate scaled block, so the back reads as a spine of bones | 58 | 928 | 897 | 0 |
| **the teeth** (`spine_teeth`) | the snout's right face (22, 8 - 10) and its near face (19 - 22, 10); a fang down each fang wall's face | the JAWS: a row of brown teeth hanging from the snout's edges, so the two rows of pop-up spikes read as a mouth biting | 19 | 304 | 264 | 0 |
| **the horns** (`spine_horns`) | the two horns' faces (18, 3), (23, 3) | rings of growth on each horn: bone, not a block | 9 | 144 | 98 | 0 |
| **all four** | | | **108** | **1,728** | **1,557** | **0** |

(`art.py --price`, the compile without the song, each piece alone against no art. The last row is the committed
course against the same course with no art: 542 -> 650 blocks, LZ4 11,986 -> 13,543 without the song.)

**Struck: the spade** (`spine_spade`, the tail's tip: a green arrowhead flat in the leg's plane past its far
corner). It was drawn and priced at +7 blocks, +112 binding and +81 LZ4. The leg's face hides the joint, so the
spade floats past the end of the tail as an ARROW pointing off the course. A player reads an arrow as "go this
way", and on a HARD course that sends them into the void. The source stays in `art.py`. A tail tip that works
would have to stand up (occluder records) or be a block of floor, which is the course, not art.

## The course with the art

![the whole picture, CGA (palette 0 dim)](picture-cga.png)

![the whole picture, Hercules](picture-herc.png)

| | before the art (the refine) | with the art (crystal clocks, as committed) | with the art and the eye clocks (MEASURED in-process: the `wake` frames installed, this file compiled with them) |
|---|---|---|---|
| ONE part, RAM, with the song (4-byte form) | 48,888 | **50,616** | 50,974 |
| THE FORM THAT BINDS (8-byte identity form + the song's 1,208 and its entry) | 56,376 (8,648 under) | **58,104** (6,920 under 65,024) | **58,504** (6,520 under) |
| occluder masks | 148 | **148** | **159** |
| occluder records in the part | 1,954 | **1,954** | not taken (the compile's own count: 1,981 against the crystal's 1,963) |
| picture blocks | 542 | **650** | 656 |
| LZ4, with the song (`--sizes`), against the 90 s class's 18,825 | 12,911 | **14,467** | about **14,938** (14,014 without the song + the song's 924) |

**Spent, with the eye clocks:** 2,128 bytes of the binding form and about 2,027 LZ4, both inside the 2,500 the
brief allowed. **Left for the owner's occluder work:** 6,520 bytes under the binding limit (4,020 above the 2,500
line, about 500 occluder records at 8 bytes each). LZ4 is 3,887 under the class's budget, and there are 97 masks
to spare.

## Not done, and why

- **A wing membrane.** The wing's plate is a see-saw, a prop, so paint on it would be drawn over by its poses.
  The tip perch is four tiles of plain floor with the life on one, too small to say "wing".
- **Nostrils.** The blowers are props and draw their own tiles. The snout's tip is the jaws (pop-up spikes).
- **Claws.** The claw posts carry the magnets, which are props. A hook on the post's faces at that size reads
  as a smudge.
- **Paint on the flank.** The flank's tops are the fixed spikes (a prop). Its faces could take the scales too,
  for about as much again as the back's. They were left for the owner's bytes, since the spikes already say
  "scales" there.
- **Gate art, standing pieces, a pathway icon.** The course has no gate. A standing piece costs occluder records
  in the 8-byte form. There is no pathway pad yet (SPINE.md 7).

## Checks (MEASURED, the file as committed, `BB_CACHE=0`)

- `bbcourse.py --strict --sizes -o DIR spine.bbc`: rc 0, no warning, nothing accepted, ONE part.
- The route demo: 1,981 steps (36.27 s), COMPLETE, 0 falls, 6 Hops, unchanged.
- The SCALE run (`measure.py --scale DIR`): 2,227 steps (40.5 s), exit 0, 0 deaths, unchanged.
- `--guide` on both logs, both cards: G1 36.0 / 40.5 s, G3 7 and 10 flights with 0 panned, G9 and G10 pass,
  G11 no clock touched, G12 at most 12.1 s, all as before the art.
- Visibility on both RECORDED runs (`art.py --check --log`): 0 of 4 marks below, 0 hidden stretches over 0.5 s.
- `measure.py --dither` on both runs and both cards: 0 reversals on taps 8, 15 and 25.

The eye clocks were checked the same way in-process, with the same results; no clock hides the ball (0, 0, 0).
The art moved no geometry, clock or way point, so the whole selfcheck and the camcheck were not re-run (the
brief). SPINE.md section 10 lists the `--only` batch that was.
