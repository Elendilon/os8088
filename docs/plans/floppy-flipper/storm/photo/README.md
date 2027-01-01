# The photo look: how the picture is made

The owner (2026-12-29): a "photo" style and not 1990s computer graphics; a supercell and not a tornado; a flattish bottom, a slowly turning middle, a wide top with a small overshooting one if it fits;
perspective is fine; it may be a little wider than the table, and should impose. Three photographs were given to go by. **They were looked at and nothing of them is in the picture**: the storm is ours, a volume of density with light carried through it.

| step | script | what comes out |
|---|---|---|
| 1 | `turns.py` (over `cloud.py`) | the storm at 16 steps of an eighth of a turn, in four lights and with two strokes inside. `CLOUDQ=0.8`, some 25 s a step |
| 2 | `mkprints.py` (`prints.py`, `layout.py`) | caps, plastics, target faces, cards, the ink on the playfield |
| 3 | `proof.py` (over `table.py`), in Blender's Python | the table in three dimensions, over a plain grey playfield: sun, sky, bulbs and lamps each by itself, and a mask. Two minutes |
| 4 | `flip.py`, in Blender's Python | the flippers, five poses |
| 5 | `field.py`, in Blender's Python | the wheat, the road and the house, in each light by itself: a minute a light |
| 6 | `states.py` (`comp.py`, `scene.py`) | the picture laid on the table in each light, dry and raining: 88 states at 320 x 640 |
| 7 | `photo.py` | 256 colours: a json a table. Ten seconds. A lamp and a drop target is a colour or two of its own, off and on; rain keeps inside the rails |

**The hardware comes from `../play/layouts.json`** (`export.js` there writes it out of the same source the ball meets), `TABLE` says which of the four, and `runall.sh` is steps 2, 3, 4, 6 and 7 of the tables it is given. COUNTY ROAD has a field of its own: `ROADX=1.5 HOUSE=-13.3,50 FIELD=froad field.py`. The second COUNTY ROAD (`TABLE=county`) has `HOUSE=-10.4,51 FIELD=fcounty`, its house's outline and windows by `../play/house.py`, and the small things of `things.py` (a minute), which `photo.py` gives the table's palette and four colours more.
The designs (`../play/designs/`) take the same steps: HAILSTONE has a field of its own, `ROADX=1.5 HOUSE=-5.4,46 FIELD=fhail`; INFLOW is on the first one. A deck is a clear sheet on `proof.py`'s table, a rail a trough and then wires; `g_over.exr` is what a ball on the floor is drawn under, and the json's `over` is that, a bit a pixel.
The page that plays them is `../play/page.src.html`, put together by `../play/mksite.sh`.

A Python with `bpy numba scipy OpenEXR numpy Pillow`; `STORM_WORK` is where the work goes (`work/` here if not said). Three fonts of Google's (OFL) go in `fonts/` there: Anton as `Anton-Regula.ttf`, Bowlby One as `BowlbyOne-Re.ttf`, Racing Sans One as `RacingSansOn.ttf`.

**The trick.** A pixel is one number for good; what it shows at dusk, at night, at each step of the turn, with a lamp lit or a stroke inside is the palette's. So pixels are grouped by all of that at once, and every light is a real
relighting of the same picture. Grain is a blue noise, not a pattern.

**What was learned.** Grouped by how they look, the storm's pixels keep their shade and lose their motion: it moved half as far as the render and flickered. Where a pixel is in the turn has to count seven times (`HG`).

Rain wants a relighting of its own (a curtain from the whole of the storm's foot, wet ground) and streaks over everything, the turning part too: kept only to floor that matched, it left a bare band between the storm and the field.
A bulb belongs under a plastic: two set in the open field lit two spots on it.

**What lightning costs.** The two bolts have 15 colours of their own. The light inside has none, but it changes some 200 at once where about 98 fit in a 35 Hz frame, so a stroke must be spread over two of them or keep to the colours that show most. Not done.

**Not done.** No layout here has been played. The CGA and the Hercules have not been looked at. The common colours are full, 96 of 96: a layout with more lamps in the middle takes them from the storm (44) or the rain (24).

**2026-12-30**, the owner on the first of it: "much more what I was looking for"; the lightning "amazing". Asked for and done: a Kansas field with one old wooden house to a side (to see, and perhaps to keep), and rain with no gap.
Next is a layout, from the best of the six, and then the art again to that layout.
