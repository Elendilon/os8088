# THE SUNKEN TEMPLE: the art

*The art step, 2026-12-04. [art.py](art.py) is the artwork's source: it draws each piece with
[../artkit.py](../artkit.py), writes it as `apps/bonanza/courses/templ_*.bba` and gives `sketch.py` the `art`
lines, so a re-emitted course keeps them. The clocks are [CLOCKS.md](CLOCKS.md). Nothing here was seen on a screen
or an emulator: every picture is the tool's own compile of the course, read back, in the course's palette
(`palette 2 ground 1`: blue ground, cyan, red, white) and as the Hercules shows it.*

Five pieces, all PAINT (no mask, no geometry): one sign that says the course's idea, and four that make the place
the place. No gate art (the course has no `gate`; the plate's drawbridge is a switched bridge, whose plaque the tool
draws), no standing sign, no pathway icon.

![every piece in place, CGA over Hercules: the drawbridge's foot, the plate, the shrine, the lodestones, the altar, the colonnade](art-pieces.png)

## The pieces

| piece | where | what it says |
|---|---|---|
| **`templ_link`** - THE SIGN | a cyan seal with the `plus` glyph set in the floor at the drawbridge's foot on the terrace (22, 20), the same seal on the causeway's last stone before the plate (27, 33), and the glyph's white plaque on the pier lantern's face across the gap (18, 19) | **the plate lowers the drawbridge.** The tool already draws the channel's glyph - a black + on white - into the plate's top and on the switched bridge's plaque (SPEC.md 141.41.1 D5). The sign repeats that very glyph, larger, at both ends of the link: from the start the player sees a + by the bridge that is up; in the undercroft the same + lies in front of the plate. The seal is the `plus` channel's own ink (cyan) in a red band and a black rim; on the Hercules, where cyan and red are one checker, the black rim and the white + carry it |
| **`templ_shrine`** | a red border inlaid round each of the dais' six stones with a white lozenge in its middle; two cartouches of white glyphs (an ankh, a shrine over ripples, a rolling ball, water, the sun) down the obelisks' faces toward the dais | the shrine is a holy place and the relic on its dais is the point of the swim. The glyphs are white because the obelisks' lit faces are the dithered ones: black did not show |
| **`templ_iron`** | the lodestones' pier (25 - 27, 36), its front faces: a dark iron dither with a white ring cut in each stone | the three magnets are LODESTONES: iron that pulls. The ring is the magnet's own shape, on both cards |
| **`templ_sun`** | sixteen rays, white with red tips, round the altar's bowl (10, 14), with a black ring and a red ring round the bowl | the finale: the sun-disc turntable leads to an altar of the sun, and the bowl is its centre - the target is drawn as a target |
| **`templ_cols`** | flutes and a capital's line down the three columns' lit faces (23, 25, 27 at y 11) | the colonnade is a colonnade, behind the start. On the dithered faces a flute does not show, so only the lit faces carry them |

## What each costs (MEASURED: `BB_CACHE=0 art.py --price`, the play compile, no song, against the course with no art)

| | blocks | the part (RAM) | the binding form (8-byte identity form) | LZ4 | masks |
|---|---|---|---|---|---|
| no art (absolute) | 688 | 42,767 | 48,867 (+ song 1,567 = 50,434) | 12,880 | 158 |
| `templ_link` | +9 | +144 | +144 | +99 | 0 |
| `templ_shrine` | +25 | +400 | +400 | +525 | 0 |
| `templ_iron` | +9 | +144 | +144 | +140 | 0 |
| `templ_sun` | +62 | +992 | +992 | +766 | 0 |
| `templ_cols` | +7 | +112 | +112 | +115 | 0 |
| **all five** (as first drawn) | **+112** | **+1,792** | **+1,792** | **+1,634** | **0** |
| **all five, as committed** (`art.py --check`; the link's seal redrawn) | **+118** | **+1,888** | **+1,888** | **+1,692** | **0** |

The rows are the first drawing. After LOOKING at it, the link's seal was redrawn to the plate's own shape (a
tile's diamond with the white + edged in black, where the first draw was a squat box beside the plate's diamond);
that cost 6 more blocks and 58 more LZ4, which is the last row against the first.

The sun is the dear one: rays round a bowl are unique blocks and do not repeat. It stays, because it is the finale
and the one place the eye is sent to; the columns' flutes repeat block for block and cost little.

## The room left

MEASURED, `BB_CACHE=0`, the committed file (`--strict --sizes` and `art.py --check`), the stock crystal clocks:

| | before the art (refine) | with the art | room left |
|---|---|---|---|
| the binding form: 8-byte identity form + the song (SPEC.md 141.30.4.1) | 48,867 + 1,567 = 50,434 | 50,755 + 1,567 = **52,322** | **12,702** under 65,024 (well over the 2,500 the owner's occluder work is to keep) |
| the part in RAM, with the song | 44,343 | **46,231** | 18,793 |
| LZ4 with the song (`--sizes`) | 13,989 | **15,681** | **819** to the brief's 16,500; 3,144 to the 90 s class's 18,825 |
| masks | 158 | **158** | 98 |

With the `flood` clocks once the tool has them, PREDICTED by adding their measured cost (CLOCKS.md: +219 LZ4,
+112 binding, +9 masks): LZ4 about 15,900, the binding form about 52,434, 167 masks. MEASURED in-process on the
first drawing of the art (the flood's frames installed into the tool for that run only): binding 52,338, 167
masks, LZ4 14,727 without the song; `guide_run_checks` and the recorded demo's visibility unchanged.

The art and the clock together spend about 1,910 of the 2,500 LZ4 the brief allowed.

Not drawn, from TEMPL.md 9's list: the ARCHES (the tool already draws two dark arches in the glass front, and they
read as a way under from the shrine in the picture; paint on the water's front would be a second picture of
them), the SPOUT's carved head (the blower is a prop: paint on it is refused, and its pier is in the water), a sun
face on the TURNTABLE (a prop; the sun went round the altar's bowl instead), ripples (the tool draws `ripple`) and
lilies (the urns are props).

## How it is made and checked

```
python3 docs/plans/bonanza-courses/templ/art.py                  # the .bba files and the art lines
python3 docs/plans/bonanza-courses/templ/sketch.py --bbc --force # the course, carrying them
BB_CACHE=0 python3 docs/plans/bonanza-courses/templ/art.py --check --png docs/plans/bonanza-courses/templ --log DIR/BZDTEMPL.BIN
BB_CACHE=0 python3 docs/plans/bonanza-courses/templ/art.py --price DIR
```

`--check` refuses a piece that covers a place the play needs (`KEEP_CLEAR`: every prop's tile, each clock's, the
start, the flags, the pads and the cup) and a course that does not carry the lines as printed.
