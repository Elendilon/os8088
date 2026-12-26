# Painting a POSTCARD

POSTCARDS is a Christmas demo for a 4.77 MHz 8088 with a VGA: seven animated cards, 320 x 240 square pixels, 256 colours, 60 Hz. A song plays; the card
fades; the next one is there; the next song plays. **No story.** Each card is one treasured picture, alive all over, that somebody looks at for a hundred
seconds while the music plays, and again an hour later.

Read first: `cardkit.py` here (all of it), `firekit.py` (all of it: the kit, the palette compiler, the manual), and `docs/POSTCARD-SPEC.md` 1 to 5. Then LOOK (Read the images) at the bar: the finished cards, `out/*.png`. `docs/plans/floppy-flipper/esc/box/out/table-vga.png` is what palette work and materials looked like in Floppy
Flipper, `docs/plans/floppy-flipper/clockwork/tower/escapement.py` and `docs/plans/floppy-flipper/surf/hangeight.py` are how.

You write ONE file, `apps/postcard/art/<name>.py`, with `if __name__ == "__main__":`; it builds the card and `save()`s it (to `art/out/`). Deterministic, one process, under 60 s.
What an older scene has painted already you import and call, or copy and make better. Scratch files go in your own scratch folder.

## What the owner asked for, in his words
"Around 6 animated postcards." "I'd like slightly more impressive palette shift animations: see Floppy Flipper for examples. **Still going for cozy, but more active pixels.**"
And of the old hearth: the tree's lights were squares. A light is ROUND: a hot core, a coloured body, a soft halo that lights what is behind it (needles, snow, wood) in its colour, and the light on its neighbours when it comes on.

## What is judged, in order
1. **The one picture.** Composed for 320 x 240 inside the frame: a clear focus, big shapes first, foreground, middle and far, dark to bright. A stranger says "professional pixel art, 1993, the best of its year".
2. **It is alive everywhere, by palette.** A third of the picture's pixels or more in moving colours (`save()` prints the share), in at least five different movements at different speeds, each doing something REAL: light that travels
   over surfaces, curtains of aurora that fold and drift, water that carries the lights above it, snow in three depths, smoke that rolls up and thins, a beam that sweeps and lights what it passes. Not blinking: flowing. The way to it:
   draw the thing properly in every frame, with light falling on the picture under it (`s.rgb[win]` times something), 24 to 64 frames, `n` 24 to 64 colours, and let the compiler find the histories. A loop has no seam. Slow is cosy: nothing strobes, nothing hurries.
   Fine texture INSIDE moving regions (dither the aurora's rays by hand, ripples with shapes) keeps them from looking like contour lines; look at them at 4x, still by still.
3. **One or two characters with charm**, by clips: a small life that is found by looking (a tail, a blink, a skater, somebody at a window), never the same quite in time with the palette's loops.
4. **Finish.** Contact shadows, consistent light, no crumbs, no contour banding, no floating things; what the frame cuts is cut on purpose.

The warmth is the contrast: amber pools and long soft shadows away from the fire, warm rims on everything that faces it, corners falling to deep red-brown (never grey, never flat), and the cold blue of the window or the wood beside it.

Characters: a silhouette that reads at a glance, a clean dark coloured outline (not black), 3 to 5 tones a material, hands that hold things, feet on the ground, eyes that look at something. Heads from smooth closed curves (`curve(..., closed=True)`), not from bare circles. Spend a third of the time on faces.

Traps: heads as circles with dot eyes; everything the same middle brown; evenly lit rooms; trees as triangles (build the fir from drooping, overlapping boughs, dark inside, light tips); logs as flat stripes; snow drawn as white blobs
(it has blue shadow, a lit crest and thickness); outlines everywhere of one weight; tiny characters.

The frame and the greeting are the kit's (`s.frame(...)`, `s.greeting(...)`): call them last. The greeting belongs to the picture: make a calm dark place for it, or let it lie on something. A thing or two of the picture may lie over the frame (a branch, a roof's snow, a star): paint
it after `frame()` and add it to `s.hide`. Improve on neither in your file but by arguments; if the kit has a fault, work round it and report it. Edit no file but yours, do not commit, do not run make or an emulator.

## Budgets
- 1 + art + runs <= 256; art 96 to 130 is right for most, the rest is for movement (the frame takes 16 of the runs, the greeting 12).
- Colours written a refresh: mean under 40 (printed), no one run over 64 colours. (A run costs n x 1000/ms/60.)
- On the disk under 52,000 bytes, all in all. `python3 tools/fspack.py scene apps/postcard/art/out/<name>.json --any-sfx --sfx build/postcard/music/fsmusgen.inc --budget` says it, and everything the engine would refuse, in about a minute or less: look at it early, and make sure of it at the end, with no WARNING. About: plate 28,000, colours 8,000, clips 14,000.
  Dither and per-pixel noise in what stands still are what cost: calm materials with shapes for texture. `s.thrift = 0.03` is on and slow: 0 while you iterate.
- Clips: 2 to 6 of them, 40 poses in all is plenty; a step under 1,500 changed pixels, no two clips change the same pixel. The packer says how much memory their cels take (86,016 bytes and 13,568 cells of video memory are all there are).
- `s.moods` up to 2 and `s.flicker()` as in firekit.py: a fire's light on a whole room is worth it. Mind that each mood doubles the colours' bytes.
- The script: a loop of 60 to 120 s of plain life with chance in it (`maybe`, `oneof`, `times`), `wait` between; no `cam`, `pan`, `fade`, `scene`, `song`. Effects (`sfx`) hardly ever: the music is what is listened to.

## How to work
Rough in the whole picture first; look; then the big light and the big movement; then characters; then props and finish. **At least twelve looks**, each time naming the weakest thing on the screen and fixing that one.
Stills: `s.sheet(path, [dict(line=0, sec=0.0), dict(line=0, sec=1.5), dict(crop=(x0,y0,x1,y1), scale=6, sec=...)], scale=2)`. Movement: `python3 apps/postcard/art/page/film.py OUT.json film.png --step 200 --to 2400 --cols 4 [--crop x0,y0,x1,y1 --zoom 3]` plays the saved
document as the machine will. Compare honestly with the bar twice. If a thing looks like vector clip art or programmer art, repaint it with a better silhouette and light, do not decorate it. Crop faces at 6x and redo them.

Report in under 20 lines: the numbers (moving share, colours a refresh, the disk's bytes, the memory line), what moves, what is weak, faults of the kit.

## What the seven cards taught

- **`s.oy` and the frame.** With `s.oy` not 0 the foil and the glint are painted but do not move, for `animate()` is worked out when the card is compiled. Set `s.oy = 0` before `save()` (`hearth.py ground()`).
- **The props' helpers** (`props/`, Fireside's scenes). `strokes()` (hearth.py, home.py) and `rolled()` (cast.py) ignore `s.oy`; `town.pine()` multiplies a y by 1.2. Wrap them. `import town` would be the card: `K.prop("town")` is the prop.
- **Snow.** `s.snow()` comes after every `animate()`, so no flake falls over a moving colour, it leaves flakes out over texture, and each layer has colours of its own. `snowfall()` in `oak.py` and `town.py` books its pixels first and has three depths for one price.
- **Paint frame 0.** `animate()` leaves out a pixel that hardly changes: the ever-white heart of a fire shows the plate beneath, so paint the first frame into the picture too.
- **Few colours, many kinds.** A group's colours go where its pixels are, so steam or a bulb gets none beside a fire, and rare histories are merged into wrong ones (a blue reflection turns green, a flake flashes early). Give each hue or thing a group of its own, or a quota (`hearth.py shares()`).
- **Lamps stay round** when their bodies and their halos are two groups.
- **A clip's ring of poses** that leaves out home makes the packer hold one pose more, 18 KB for a large one: pass through pose 0.
- **`s.hide` cuts clips too**, not runs alone: keep a run from behind a character with `free=`.
- **What repeats twice as often costs half**: a wheel of so many spokes, a lens with two beams.
- **Clips keep no step with each other**: figures that overlap share one clip (half a team moved at a time keeps its steps small).
- **`along()`** gives its side from the endless line: past a path's end use the distance.
- **What is worked out before `frame()`** has not its shadow, and `flicker()` moves art colours alone.
