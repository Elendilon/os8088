# Painting a SUPERCELL table: the rules the six pictures share

Read, in this order:
1. your design's section, and sections 1 and 2, of `docs/plans/FLOPPY-FLIPPER-SUPERCELL.md`;
2. `stormkit.py` here, all of it (run it into your scratch folder and look at the pictures it makes); then what it extends, as you need it: `../xmas/xmaskit.py`, `../surf/surfkit.py`,
   `../clockwork/tower/towerkit.py` (the split palette), `../clockwork/clockkit.py` (`animate`: draw a moving thing frame by frame, the compiler finds the colours) and `../retro/rckit.py`, `../ehart.py`;
3. **the bar**: LOOK at `../art/eh-vga-true.png` (Event Horizon), `../clockwork/tower/out/escapement-views.png` (ESCAPEMENT), `../k640/out/k640-scenes.png` (640K) and `../surf/out/eightways.png` (EIGHT WAYS). Yours must stand beside them.
   Do not look at other prototypes for quality.

You write ONE file here, `<name>.py`: it builds a `W.Storm`, paints it, compiles it, adds rain and bolts LAST, and writes `out/<name>.json`, `out/<name>.png` (both by `save`), `out/<name>-story.png` (`t.storyboard`) and
`out/<name>-whole.png` (the whole table, flippers in: weather off, rain, lightning at a stroke, both; side by side at 2x, from `t.look`-like code of your own). Deterministic, under 90 s.

## What you are judged on, in order
1. **It is a classic pinball table, and a beautiful one.** Seen whole it looks like a photograph of a real machine from above, painted by a great pixel artist: a frame of rails and lane guides, posts with rubbers, slings, plastics with printed art and screws,
   inserts set in the playfield with lettering, bumpers with caps, an apron with instruction cards, a plunger. A playfield is a PRINTED PICTURE with hardware on it: fill the floor with a composed illustration, with ink lines and flat, confident shapes, not a gradient with things scattered on it.
   **Empty dark floor is the failure to avoid**, and so is clutter over the middle: open means nothing to hit there, not nothing to see there.
2. **The storm is the star**: large, in the middle, plainly turning, plainly a cloud, and at home in the picture (sky behind it, light on the ground from it, its base over a horizon or its rings over the wood). Improve on the kit's if you can: copy its function into your file and work on it.
3. **Weather that switches.** With both off nothing of either may be seen. Rain all over the table where there is floor; two or three bolts from the storm to things that matter, placed where they do not cross inserts. Check the four combinations.
4. **Every 200-line view is worth looking at**: something with character, something to do, light that moves, and one can tell what is solid.
5. **Motion that means something**: chasers toward the lit shot, lamps that count, the storm. Quiet places are quiet.
6. **It could be played.** Gaps of 24 or more except between the main flippers' resting tips (about 19). The ball is 16 wide and 13 lines tall. Nothing overlaps by accident, no lamp lies on lettering, no text is cut by a rail, flippers' sweeps are clear, no rail ends in the air. The numbers in your
   layout may move by some pixels to compose; say what moved.

## Colours, and what may move
Per view: 48 common art colours, 16 more for lines 0-199 ("top"), 16 more for 424-639 ("low"); moving, 96 common (96-191), 64 top and 64 low. `t.zone = "top"` / `"low"` / `None` before a run. Lines 200-423 have only what is common.
**The common 96 are tight**: storm 50, rain 20, two bolts 12, and 14 for the lamps of the middle: 7 lamps. A lamp's glow may share. Top and low have 64 each and should use them. The averages `save` prints, "with ALL its weather on", must be under 80.
**Nothing is a sprite** but the ball, the flippers, the displays' dots, and the one small thing your design names, if any. Everything else that moves is palette. No large character that needs poses: a character may be printed art, or two or three palette poses (`kind="state"`).
Choose your own 48: the kit's COMMON is a start and six tables with one palette would be a poor choice to be given. Keep a ramp called "wall".
Scenes are the states your design names in *italics*, at least three beside the first (which is `t.scene(id, label, note)` with nothing changed). **`t.mood(id, label, note, fn, stops)`** makes one: fn maps every art colour, the storm takes its six
`stops`, rain and bolts follow. Call it after them. Frames of runs of your own (lamps, water, a funnel) you map yourself and pass as `runs=`. Change the light a lot: a mood should be plain at a glance.
Events (`t.event`) for one-shots, at least two.

## Storyboard script: six panels
`t.panel(title, text, top, scene=, event=, sec=, ball=[(x, y, seconds)...], layers=("rain", "lightning"), up=("left",), led=, hold=, cast=, trail=)`. Title of two to five words; text one or two plain sentences a player would understand, under 150 characters. The page plays them alive, so the ball's path must be believable:
gravity is 306 true units a second a second DOWN the table, a ball off a flipper goes 400 to 800 a second, nothing passes through anything solid. Together the six must explain the hook to someone who has read nothing. At least one shows rain only, one lightning only (pick `sec` on a stroke: `t.thunder`'s strokes are at steps 10, 44, 74 of 40 ms, plus 5), one both.
Also `t.view(name, top)` for four framings, and `t.ball([...])`, a 12 to 20 s path over the whole table showing the hook.
Displays: `t.display(x, y, dots)` (x a multiple of 8; 128 x 48), two of them, 3 to 6 frames each of good 64 x 24 dot art, in a bezel that belongs to this table. A panel picks one with `led=`.

## How to work
Paint, render, LOOK (Read the image: the whole table at 2x or 3x, and `t.framings`), name the weakest thing, fix it, repeat: **at least twelve looks**. Whole composition first, rough, then the storm in its place, then the hardware, then print and lettering. Crop at 3x or 4x for detail. Check motion with `t.strip(idx, times=..., crop=...)`.
Compare with the bar honestly at least three times and do another round on what loses. Set `OPENBLAS_NUM_THREADS=1`; five other painters share four cores.
Scratch goes in your own folder under the scratchpad. A kit fault? Work round it in your file and report it. Do not edit any file but yours. No commits, no make, no emulator. No makers' names, brands or real people. OS8088 is ours.

Finish with, in under 25 lines: the budget lines `save` printed; what you moved; what you think is weak; what painting it taught you about the design (does the hook read? is there room for it?); kit faults.

## The panels
**mothership.py** 1. *It breathes in* (about 250: inflow, ball rolling in under the lowest plate). 2. *Round and up* (about 150: ball on its way round a plate, in front; trail). 3. *Out of the anvil* (0: bumpers, C A P E). 4. *Hail* (about 420: the ball white with ice coming to the flippers; `t.steel(hues)` cannot change by panel, so show it with the ball as it is and a frosted lamp or word on the display). 5. *Shear* (about 200, lightning: a plate lit from inside). 6. *Mothership* (about 200, both).
The ball behind the storm: hide it for that stretch (jump the path with two points at one time) or use front= with a sprite of the plate it is behind.
**flashbang.py** 1. *You cannot see it* (about 90: night, the storm hardly there). 2. *Flash* (same, lightning at a stroke: all of it there). 3. *Count* (about 300: lamps up the middle, ball on its way to the oak). 4. *It strikes* (about 200: a place on fire, a bolt on it). 5. *Hold it* (440: magnet at the outlane). 6. *Put it out* (about 250, rain: fires dying). Blackout is a scene.
**clearslot.py** 1. *The storm is a wheel* (200). 2. *Knock it round* (200, ball hits the left of the rim; the stations moved on: they must be a palette state, `kind="state"` or lamps of eight places by what is in them). 3. *In at the slot* (about 230). 4. *Wait for it* (about 150: ball inside, slot pointing up at the lanes). 5. *Wet wheel* (200, rain). 6. *Severe* (about 230, both).
**highwater.py** 1. *Main Street* (440, dry). 2. *It is coming up* (440, rain, water over the flippers: a threshold run or scenes by level). 3. *It floats* (440: a lost ball coming up). 4. *Sandbags* (about 280: upper flippers, levee half built). 5. *Pull the plug* (440: whirl at a drain, water low). 6. *The hundred-year flood* (about 380, both). The duck is the one small sprite (about 22 x 18).
**touchdown.py** 1. *It is starting to point* (0: storm, sun, funnel at its first stage). 2. *It walks* (about 200: funnel on the ground, right of middle). 3. *Up one side* (about 220: ball flung up off its right). 4. *Get them indoors* (about 230: a building's windows going dark, funnel near). 5. *Shut the doors* (440: flippers together: two more flippers with pivots 9 nearer, keys "zl" and "zr", hidden in the other panels by hide=, and hide the open pair here). 6. *Rain-wrapped* (about 200, both, on a stroke: black funnel on white). The funnel's five places are palette states of one patch of field.
**vault.py** 1. *A quiet table* (about 200, outside). 2. *V A U L T* (about 180: last letter). 3. *In at the slot* (200, event: the change-over). 4. *Down is out* (200, inside: ball carried round the wall). 5. *Kick it in* (200, inside: a wall flipper up, ball at the core, a coat off). 6. *Both weathers* (200, outside, both). Outside and inside are ONE patch whose colours are chosen for both pictures: draw both, and cluster pixels by (outside history, inside history) as `C.kmeans` does for frames. The wall flippers are flippers, hidden outside.
