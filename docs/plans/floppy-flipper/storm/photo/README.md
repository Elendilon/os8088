# The photo look: how the picture is made

The owner (2026-12-29): a "photo" style and not 1990s computer graphics; a supercell and not a tornado; a flattish bottom, a slowly turning middle, a wide top with a small overshooting one if it fits;
perspective is fine; it may be a little wider than the table, and should impose. Three photographs were given to go by. **They were looked at and nothing of them is in the picture**: the storm is ours, a volume of density with light carried through it.

| step | script | what comes out |
|---|---|---|
| 1 | `turns.py` (over `cloud.py`) | the storm at 16 steps of an eighth of a turn, in four lights and with two strokes inside. `CLOUDQ=0.8`, some 25 s a step |
| 2 | `mkprints.py` (`prints.py`, `layout.py`) | caps, plastics, target faces, cards, the ink on the playfield |
| 3 | `proof.py` (over `table.py`), in Blender's Python | the table in three dimensions, over a plain grey playfield: sun, sky, bulbs and lamps each by itself, and a mask. Two minutes |
| 4 | `flip.py`, in Blender's Python | the flippers, five poses |
| 5 | `states.py` (`comp.py`, `scene.py`) | the picture laid on the table in each light: 76 states at 320 x 640 |
| 6 | `photo.py` | 256 colours: `supercell.json`. Seven seconds |

`turncheck.py` measures that the storm turns, `prev.py` draws a state of the json, `page.html` plays it (with `supercell.js`, which is `var SUPERCELL=` and the json).

A Python with `bpy numba scipy OpenEXR numpy Pillow`; `STORM_WORK` is where the work goes (`work/` here if not said). Three fonts of Google's (OFL) go in `fonts/` there: Anton as `Anton-Regula.ttf`, Bowlby One as `BowlbyOne-Re.ttf`, Racing Sans One as `RacingSansOn.ttf`.

**The trick.** A pixel is one number for good; what it shows at dusk, at night, at each step of the turn, with a lamp lit or a stroke inside is the palette's. So pixels are grouped by all of that at once, and every light is a real
relighting of the same picture. Grain is a blue noise, not a pattern.

**What was learned.** Grouped by how they look, the storm's pixels keep their shade and lose their motion: it moved half as far as the render and flickered. Where a pixel is in the turn has to count seven times (`HG`).

**Not done.** Rain does not fall over the turning part. The dry streaks can just be seen in a flat sky. No layout here has been played. The CGA and the Hercules have not been looked at.
