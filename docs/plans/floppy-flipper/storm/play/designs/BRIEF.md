# A layout for SUPERCELL: the brief

SUPERCELL is a pinball table for Floppy Flipper, which runs on an IBM PC (8088, 4.77 MHz). One photographic picture, 320 x 640 world pixels: open sky and the top of a thunderstorm (lines 0 to 200), the storm itself, a slowly turning drum (200 to 345, its middle at x 150), a Kansas wheat field from the horizon at line 372 down, an old wooden house on it, a dirt road that runs away into the picture.
It should LOOK like a real, classic table with things standing on that picture. You design what stands on it and what happens. A later step renders it; you need only the layout, the rules and the numbers.

## What the owner has said

- "a somewhat open table; but still lots of things to interact with. Not as dense in 'big things to hit' as escapement, basically, but still lots to do. Interesting new ideas and a layout different from anything else we have"
- On four earlier layouts (`../stables.js`). `round`: "almost exactly, with a few minor changes, event horizon; aka, two side bumpers, three top bumpers, the top split, the two sides, and a center entrance. Too close." `road`: "More unique ideas here; I like the 'things to do on the road', and the center knockdowns/grabber at the end." `wind`: "probably too open, though I like the two flippers on the sides." `above`: "I like the idea of the second top, too here, though not much to do."
- On the second COUNTY ROAD (`../county.js`, the one to beat): wants now "something busier (and newer, using some of the ideas here but with a layered top, rails, etc) and a few other options. I liked those lights when they were lined up on the road better. I still like the knockdowns in a line, with a ball catch above them."
- "ok to use small actual drawing things if we need to - we just need to keep them small and not always all needing to animate (aka we need to stay in budget, a huge problem eight ways ran into)"

So EVERY design has: the knockdowns in a line with a ball catch above them (`KIT.lineup`; where, how many and on which level is yours), and if it has the road, its lights in a line down the middle of it (`KIT.road` does that).
Rain and lightning are turned on by things the player does (`g.rainOn()`, `g.stormOn()`); the engine plays "flash to bang" with `t.places` (3 to 5 shots, each with a lamp).

## What the other tables are, so as not to be them

Event Horizon: two orbits, a middle ramp/hole, three bumpers at the top under lanes. 640K and ESCAPEMENT: `docs/FLIPPER-SPEC.md` and `docs/plans/floppy-flipper/{k640,esc}/DESIGN.md`. EIGHT WAYS: a captive-path/loose-things beach table (`docs/plans/FLOPPY-FLIPPER-SURF.md` section 14). NO CARRIER: `../../retro/play/tables.js`. Skim; do not study.

## The tools (this directory's parent; World pixels and LINES: a line is 1.2 pixels tall)

- `sengine.js`: the builder and the play model. Read its head comment and the Builder. `shell(15, 289, true)` (arch and shooter's lane; or `shell(15, 305, false)` with no lane) and `foot(x0, x1)` (the classic foot: keep it, the renderer has its art) are where all start.
  Ball radius 8. Gravity 306 a second a second, top speed 854, all in true units (y = line x 1.2).
- **Levels**: `t.deck(polygon)`, then `t.on(1)` ... `t.on(0)` round what stands on it. Clear raised plastic: the picture and a floor ball show through. A ball off its open edge drops to the floor. Put low rails (`strip`) where it must not. Decks may have flippers, bumpers, targets, holes, lamps of their own. Keep what is under a deck simple.
  `g.free(x, line, vx, vy, 1)` puts a ball on the deck; without the 1, on the floor.
- **Rails**: `t.rail(id, [[x, line, h], ...], {wire, from, to, min})`. A ramp and then wires, one track; a deck is at height 26. It climbs on the ball's own speed (about 550 at its mouth for a full deck's height over 200 lines; `node ../lvcheck.js` prints it) and rolls back if short. Events: `id` at its top, `id:end`, `id:back`, `id:in`. Give curves enough points.
- `kit.js`: `KIT.road(1.5)` and `KIT.lineup(x, y, 'WORD', {id, open, step})`. `stables.js` exports `kit` (lane, plunge, common, drop, letters, timers, show, ride, riding). `county.js` is the worked example of all of it: start from its shape.
- Carried states (`b.st` other than 'free') are moved by your `tick`; `g.carry(points, seconds, then)` and `g.hold(seconds, then)` exist. Lamps are `g.lit[name]` 0..1, sounds are `g.emit2(name)`: use names already in `county.js`/`stables.js`/`kit.js` where one fits.
- **Checks**, all quick: `node scheck.js NAME 24` (a script plays; it does not aim), `node sfan.js NAME` (what each flipper can hit, and how many px wide), `node cols.js NAME` (colour budget: must not be OVER), `python3 sketch.py NAME out.png` (LOOK at it, every time the layout changes). They find `designs/*.js` by themselves.

## What it has to be

1. **Different**: in its silhouette, and in what a ball DOES. Say in one sentence what nobody has seen before. It can be two things that meet.
2. **Full of things to do, without a wall of big things**: 8 to 14 things to aim at, on both halves of the table, a way from everywhere to somewhere else. Two or three layers of goals: a shot, a set of them, and the one that is worth telling.
3. **Every shot can be made.** From the main pair `sfan.js` shows wide windows 25 to 30 degrees off upright (they meet the far wall at line 350 to 370) and 8 to 15; about 20 is a gap. A named shot has 3 px or more from some flipper (1.5 for a prize). A ramp from the floor has to be met at 550 or more.
4. By `scheck.js NAME 24`: nothing stuck, no loops, nothing escaped; "nothing touched for over 1.5 s" 32 of 100 or less (the busy ones 25 or less); a ball 35 to 70 s in the middle.
5. **In budget**: what moves is COLOUR. A lamp is cheap while `cols.js` says so. Small drawn things: three or four at most beside the ball and flippers, each under about 300 pixels, and changing only where a free ball cannot be at that moment (the road's things change while the ball is on the road). At most 6 flippers, 4 bumpers, 2 decks, 3 rails.
6. Two displays of 128 x 48 at least 248 lines apart, first line to first; one is near line 17 and one near 436 in all so far. A ball rolls over them.
7. The storm should stay the centre of the picture: nothing opaque and large over lines 210 to 340.
8. The field: `t.field = 'field'` (road in the middle, house at the left: `KIT.road(0)`) , `'fcounty'` (road to the right: `KIT.road(1.5)`, and the house where `house.json` says; use `t.line(HOME.outline, {closed: true, r: 1.5, id: 'house'}); t.art.house = HOME` to have it solid with five windows as lamps), or your own: say `{roadx, house: [x, y]}` in your report and it is rendered.

## What to hand back

`designs/NAME.js` (one file, in the shape of `county.js`: `module.exports = {NAME}`; the function's name, `new B('NAME', 640)` and the file's name are the same, lower case, one word) and `designs/NAME.test.js`, which plays every goal by hand like `jobs.js` does and exits 1 if one cannot be made.
Touch nothing else: other designers work beside you in the same directory, and the shared files are not yours. If the engine lacks something, work round it in your own file and say so. No commits, no renders, no web pages. This machine has four cores and five people on it: nothing in the background, nothing over a minute.

Report, under 350 words: the name; the one sentence; the table of things to do with the flipper that makes each and its px; how a good ball goes, in five lines; the numbers of 4 and 5; what you would worry about; what field it wants.
