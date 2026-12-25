# Painting a Christmas table: the rules the six pictures share

Read, in this order:
1. your design's section, and sections 1 to 3, of `docs/plans/FLOPPY-FLIPPER-CHRISTMAS.md`;
2. `xmaskit.py` here, all of it (run it into your scratch folder and look at `xmaskit-look.png`), then `../surf/surfkit.py`, which it extends,
   `../clockwork/tower/towerkit.py` (the split palette), `../clockwork/clockkit.py` (`animate`, the palette compiler: draw a moving thing
   frame by frame, it finds the colours) and `../retro/rckit.py` (`run`, `label`, `lamprun`, `scene`, `event`, `display`, `dot_text`);
3. **the bar**: LOOK at `../art/eh-vga-true.png` (Event Horizon), `../clockwork/tower/out/escapement-views.png` and `../esc/box/out/table-vga.png`
   (ESCAPEMENT), `../k640/out/k640-scenes.png` (640K): finished tables that ship. Then at `../surf/out/overunder-story.png`, `hangeight-story.png`,
   `greenroom-story.png` and `hightide-story.png`: storyboards by painters with your brief for another subject. Yours must be at least as good as those.
   For technique read how `../surf/overunder.py` paints: its `class Art` (indices painted straight, one ramp a material: use that from the start), its characters
   (`ink` figures with faces), its arms that flow into flippers. Copy code from it freely into your own file; copy no subject.

You write ONE file here, `<name>.py`: it builds an `X.Yule`, paints it, compiles it, and writes `out/<name>.json`, `out/<name>.png`,
`out/<name>-story.png` (`t.storyboard`) and `out/<name>-whole.png` (`t.whole`, every scene). Deterministic, under 90 s, one process: set
`OPENBLAS_NUM_THREADS=1` before importing numpy (five other painters share four cores). `import xmaskit as X`; `S, K, E, C, T = X.S, X.K, X.E, X.C, X.T`.

## What you are judged on, in order
1. **The storyboard.** Seven or eight panels, each the 320 x 200 the player would really see. A person who has read nothing must understand from them what
   this table IS, what its hook is, and want to play it. Each is a composed picture: one thing to look at with character, big enough to read; the ball doing
   something; depth; light that moves. A panel that is mostly empty floor is a failure. Two panels that look alike are a failure.
2. **The characters.** Christmas is a comedy about somebody. The cat, Santa and whoever else your design names have faces, postures and at least three
   expressions or poses each where the panels ask for them (sprites, or `kind="state"` groups), drawn like the best of a 1992 VGA adventure game: clean dark
   outline, three or four tones a material, a silhouette that reads at a glance. CATS MUST LOOK LIKE CATS: ears, muzzle, whiskers, haunches, weight. Spend time here.
3. **Cozy.** Dark wood with grain, gloss, edges and joints; firelight that lands on things and dies away from them; warm pools and deep, rich shadow; a cold blue
   window or sky to be warm against. Rich darks, not mud: the darkest third of the picture still has things in it. Avoid brown soup: red, gold, fir green and snow blue
   are your other colours and each material keeps to its own ramp.
4. **Palette animation, a lot of it, in every 200-line view**, of several kinds and at several rates: fire, firelight on wood and fur, snow, eight-function lights,
   glints on glass and tinsel, steam, smoke, candle glow, lamps that chase. Things should travel, breathe and twinkle, not shimmer all over. Let quiet places be quiet.
5. **Finish.** Light from the upper left or from the fire, crisp cast shadows, bevels, materials that differ (glass is not gold, wool is not fur, brick is not
   plaster), detail that rewards a look. Not flat vector shapes. Text you can read (font F5 or larger for anything that matters).
6. **It reads as a pinball table.** One can see what is solid (crisp, bright or thick-edged), where the ball goes, and where it is lost. Gaps of 24 or more except between
   the main flippers' resting tips (about 19). The ball is 16 wide and 13 lines tall. The layout's numbers may move by some pixels to compose; say what moved.
   Nothing overlaps by accident; no lamp sits on lettering; flippers' sweeps are clear.

## Colours
Per view: 48 common art colours, 16 more for lines 0-199 ("top") and 16 more for 424-639 ("low"); moving, 96 common (96-191), 64 top and 64 low (192-255).
`t.zone = "top"` / `"low"` / `None` before run / animate / firelit / lights / snowfall. Lines 200-423 have only what is common. Put the fire, the main string of lights and one
patch of firelight in common; one or two of its own in each zone; 12 to 24 lamps; the rest for the hero. Aim to use most of it. Average colour writes a frame at each end under 95.
The ball has its own 16 (`t.dress("bauble"|"sprout"|"snow"|"foil")`), the displays their own.
- Firelight: paint first, `flush_walls()`, then `t.firelit(...)`. It takes the picture's own colours, so call it on whatever should glow (planks, rug, brick, fur).
- `t.lights`: the same run can play all eight functions by scene (`t.light_frames`). `t.flames` is a start; make yours better (logs, embers, sparks, a flame that leans).
- Scenes (`t.scene(id, label, note, runs=, art=, art_low=)`) are the states your design names in *italics*, at least three: change art colours AND runs, so that the whole light changes.
  Write one function that maps a colour for each mood. **A run made by `firelit` or `glint` holds art too: give it new frames in each scene** (map its frames with the same function), or it will stay lit.
- Events (`t.event`) for one-shots, at least three. Lamps are things of the room where you can (a bulb, a candle, a window, a star), not sci-fi inserts.

## Storyboard script
Your brief lists panels. Each: `t.panel(title, text, top, scene=, event=, sec=, ball=[(x, y, seconds[, radius])...], balls=[path, ...], cast=, front=, hide=, hold=, up=, led=, trail=)`.
Title of two to five words; text one or two plain sentences a player would understand, under 150 characters. The page plays them alive: the palette runs, the ball goes along its path over
and over, sprites come and go. A path must be believable: gravity is 306 true units a second a second DOWN the table, a ball off a flipper goes 400 to 800 a second, nothing passes through anything solid. Check them as stills with `t.storyboard`, which is what you look at after every pass.
Also `t.view(name, top)` for four framings, and `t.ball([...])`, a 12 to 20 s path over the whole table showing the hook.
Displays: `t.display(x, y, dots)` with 3 to 6 frames of good 64 x 24 dot art, in a bezel that belongs to the room. A panel picks one with `led=`.
Flippers: `t.flippers = [dict(key="left"|"right", piv=, len=44, rest=deg, up=deg, r0=6, r1=6, draw=fn)]`; angles 0 right, 90 DOWN. Drawn for you, never painted into the plate; leave their
sweep clear. More than two: "left2", "right2"... Write a `draw` of your own (see `S.fin_draw`): a bough must look like a bough, an iron dog like a dog, a paw like a paw, and the plate or a
sprite must hold what it plainly belongs to.

## How to work
Paint, render, `t.storyboard` and `t.framings(idx, path)`, LOOK (Read the image), name the weakest panel, fix it, repeat: **at least twelve looks**. Crop at 3x or 4x for faces and
paws (`t.picture(idx, top=, sx=)` or `crop=`). Check motion with `t.strip(idx, times=(0, .15, .3, .45), crop=...)`. Compare with the bar honestly at least three times and do another round on what loses.
Begin with the whole composition rough, then the characters, then the rest, zone by zone: do not polish one corner for an hour.
Scratch goes in your own folder under the scratchpad. Kit fault? Work round it in your file and report it. Do not edit any file but yours. No commits, no make, no emulator.
No makers' names, logos, brands, or real people. OS8088 is ours, and may be on a label somewhere.

Finish with, in under 25 lines: the budget lines `save` printed; what you moved; what you think is weak; what painting it taught you about the design (does the hook read? is there room for it?); kit faults.

## The panels

**catdid.py, THE CAT DID IT** (bauble; accent green and gold)
1. *She has been told* (top 440): Figgy round the foot of the tree looking at the ball rolling out along a bough; the train; the drains. 2. *How a ball begins* (0): Figgy on the shelf, eyes on YOU, one paw pushing a bauble off the edge.
3. *Hang it up* (about 200): the ball settles on a lit loop among baubles already hanging; lights running. 4. *Climb* (about 110): both boughs of a side up, ball between tiers, bells. 5. *Mind the train* (440): ball lost past the tip, falling into the straw.
6. *She is wiggling* (440 or 330): pupils huge, hindquarters up, the bough above her full of baubles. 7. *The cat did it* (about 200): Figgy airborne spread-eagled in the tree, everything coming down (six balls), lights half dead. 8. *Steady on* (0): star lit, every light on, cat on top wearing it, Santa applauding or asleep.

**stuck.py, STUCK** (bauble or a parcel-like ball of your own; accent brick red and soot)
1. *It had to be your chimney* (0): Santa from the armpits up out of the pot, three reindeer looking at him. 2. *The other end* (440): the parlour, hearth, fire dogs, Soot white; boots not here yet, or his boots kicking in the flue. 3. *Push* (0 or 60): ball lands on his hat, he sinks, face.
4. *A greasy ball* (116): attic, goose fat, belly in the flue. 5. *Gently* (236): child asleep, stars going round, boots and the feather duster. 6. *Hot air* (about 300-440, roaring fire): ball rides the pipe, and he shoots up with smoking trousers. 7. *Put it out* (440, embers): boots and belly in the hearth, Soot black now, on the damper. 8. *Out* (440 or 360, first light): Santa sat in the grate among a cascade of parcels.
The flue shows him at a different height in each: one tall sprite of him (or head, belly and boots parts), so make it good.

**snowball.py, SNOWBALL** (snow; accent moon blue against amber)
1. *Let it roll* (about 20): the run, the ball growing along it (radius 5 to 14 in the path). 2. *In by the door* (about 250): the wall of the cabin, blue above and amber below, a boulder bursting through the front door. 3. *Hob does not like snow* (440): boulder resting on both paws, her face. 4. *It melts* (440): the same ball getting smaller, dripping, a puddle, her satisfied face.
5. *Build him* (about 190): body and middle on, head arriving. 6. *He comes in* (440): the snowman stands between the paws as goalkeeper, beginning to drip. 7. *Blizzard* (about 60 or 130). 8. *The big one* (about 300): a boulder 60 across with Santa's boots, a fir and the cat's tail sticking out of it.

**shake.py, DO NOT SHAKE** (bauble, or a glass marble of your own; accent toy colours on ice blue)
1. *Lower Wobbling* (about 290): the square on a still night. 2. *Shake it* (same or 440): snow up everywhere, people holding on, ball swirling. 3. *It lies where it falls* (about 200): drifts on roofs, a buried door, the ball stuck to its waist. 4. *Something large and soft* (0): the church and behind the glass a white cat's face going by. 5. *She saw that* (0): THE EYE, huge, green, pupil wide, the ball and steeple in front of it.
6. *The paw* (0 or 150): paw on the glass, everything sliding. 7. *Down is that way* (about 250): on its side; snow falling sideways, people hanging from lamp posts, ball among the chimneys. 8. *The edge* (440): the foot, the brass plate, the mantel's edge, a red sleeve and white cuff.
The skis at the pond must be in at least one panel, with the man fishing.

**nopeek.py, NO PEEKING** (foil; accent printed crimson, teal and glitter)
1. *The first* (about 440): the jumping jack, flippers, everything shut, door lit. 2. *One a day* (about 230): a door opens, a deep lamplit room in a flat card. 3. *Behind the picture* (about 110): the ball's shadow going down the stairs behind lit paper windows, people in silhouette. 4. *Out at another* (about 300): it pops out at a door, a candy cane flips it. 5. *Peeking* (440): eyebrows down, a door ajar that should not be, NAUGHTY 1. 6. *That cat again* (about 200): the same cat in a window, twelfth-day state with half the doors open, each room different.
7. *Chocolate* (440): it goes in his mouth; delighted eyes. 8. *The twenty-fourth* (about 290): double doors open on hall, fire, tree, the real Santa.
Frame it in carved dark wood, with a hint of the room it stands in. The rooms are the reward: make at least twelve, all different, all cozy.

**sprouts.py, PASS THE SPROUTS** (sprout; accent holly, silver and candle gold)
1. *Somebody has to eat it* (440): your place, fork and knife, sprout, plate. 2. *Not while they are looking* (about 180): crowns and faces, side by side; the ball on its way to a crown. 3. *Got away with it* (same area, other pose) or *Caught*: a face, eyebrows, two sprouts coming back. 4. *Santa has had sherry* (0): asleep, his snore moving the ball. 5. *Both at once* (440): the cracker, bang. 6. *Pass it along* (about 300): hands passing dishes, the gravy river, Dickens's sleeve after the goose.
7. *The pudding* (about 300): lights out, blue flame. 8. *The tablecloth* (about 220 or 440): the runner whipped away over black oak, everything in the air, everybody's faces up.
Straight above, but heads may tilt: a face turned up is drawn as a face. Every head different.
