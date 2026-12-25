# Painting a FIRESIDE scene

Read `apps/postcard/art/firekit.py` (all of it: it is the kit, the compiler and the manual) and `docs/FIRESIDE-SPEC.md` sections 1 to 5 of it and of `docs/POSTCARD-SPEC.md`.
Then LOOK (Read the images) at the bar: finished, shipping art made the same way, by numpy scripts:
`docs/plans/floppy-flipper/esc/box/out/table-vga.png` (brass, wood, an owl with a face), `docs/plans/floppy-flipper/k640/out/k640-scenes.png`,
`docs/plans/floppy-flipper/art/eh-vga-true.png`, `docs/plans/floppy-flipper/surf/out/hangeight-story.png` (character and expression!).
For technique read how `docs/plans/floppy-flipper/surf/hangeight.py` builds Ocho's face, and how `docs/plans/floppy-flipper/clockwork/tower/escapement.py`
paints the owl and materials. Copy ideas and code; import nothing from there. We have 256 colours chosen for the picture, more than those tables had:
ours should look RICHER, like the best painted VGA adventure games of 1992 and a treasured Christmas card.

You write ONE file, `apps/fireside/art/<name>.py`, that builds the scene and `save()`s it. Deterministic, under 60 s, one process (the kit sets one
thread; four painters share four cores). Scratch files go in your own scratch folder. Use `if __name__ == "__main__":` and put things that others may
want (your Mrs. Claus, your tree, your reindeer) in functions of their own.

## Judged on, in order
1. **The 320x200 view.** What the player sees is one screen at a time. Each (the room, the roof, and every stop of the camera between) must be a composed
   picture you would frame: a clear focus, big shapes first, depth (dark near frame or far wall, bright middle), a full range from rich dark to
   bright light. No empty wall, no confetti of small clutter either.
2. **WARM LOG CABIN.** The owner's words: "a warm and cozy wooden living room", "a warm log cabin type feel". Round hewn logs with
   rings on their ends and chinking between them, beams, plank floor, river-stone fireplace, braided rug, quilt, copper, candle, wool. The light comes from the fire and the tree: amber pools,
   long soft shadows away from the fire, warm rims on everything that faces it, corners falling to deep red-brown (never grey, never flat). The window is cold blue: that contrast is the cosiness.
3. **Characters with charm.** Mrs. Claus (white bun, round spectacles, rosy cheeks, red dress, apron or shawl) in a WOODEN ROCKING CHAIR, big enough to have
   an expression - sitting she is 105 units high or more, her head 24 or more. Santa, stout and jolly; reindeer with personality, no two the same. A silhouette
   that reads at a glance, clean dark coloured outline (not black), 3 to 5 tones a material, hands that hold things, feet on the ground, eyes that look at something. Draw heads
   from smooth closed curves (`curve(..., closed=True)`), not from bare circles. Spend a THIRD of your time on faces: crop at 5x or 6x, look, redo.
4. **It lives.** In every view several things move at once and at different speeds: palette work for all that can be (fire, embers, light on the logs, snow, tree lights in patterns,
   twinkle on tinsel, smoke, stars, candle), clips for the character: rocking that swings chair AND body about the runners' point of contact with skirt and
   yarn following, hands working, a blink, a look, a smile, the cat's tail, a reindeer's ear. Move with ease in and out, overlap, anticipation.
5. **A story without words** that a five-year-old follows, told by the script in 90 to 150 seconds, with a small joke and a warm ending, and it loops cleanly.
6. **Finish.** Texture where the eye rests, quiet where it does not. No aliasing crumbs, no floating objects (contact shadows!), consistent perspective and light.

## Budgets
- 256 colours as the kit divides them. Mean colour writes a refresh under 22, a zone. Aim: fire 32 to 40 colours, 14 to 20 frames, irregular `seq`; two snow layers a view; tree lights 16 to 24.
- The plate under 55,000 bytes by the figure `save()` prints, clips under 45,000 (a floor of what the disk needs). Dither and per-pixel noise are what cost: use `steps()` for calm
  materials, texture with shapes (grain lines, stones, knots), not with random speckle. `s.dither` 0.3 to 0.5.
- A clip's step under 2,500 changed pixels; rock with 6 to 9 poses at 90 to 120 ms. Clips may not change each other's pixels, so what sits on a rocking lap is in the rocking clip. So a blink or a smile on a rocking
  head belongs to the same clip: give the clip extra poses (the rocking poses again with other eyes), and sequences that use them. 16 to 40 poses a clip is fine: they pack.
- Moods: two or three (`s.moods`), e.g. "base"; "hush", the lamps low, only fire and tree; "dawn". All through `relight`, with light maps you paint (fire, tree, moon, lamp). Use `s.flicker()`.

## How to work
Rough in the whole tall picture first; look; then the characters; then materials, props, light; then motion; then script. **At least fifteen looks**, each time naming the weakest thing on the screen
and fixing that one. `s.sheet(path, [dict(line=400), dict(line=0), dict(crop=(x0,y0,x1,y1), scale=6) ...])` is what you look at; for motion a row of `dict(crop=, sec=, poses={clip: k})`. Compare honestly with the bar
at least three times and ask: would a stranger say this is professional pixel art? If a thing looks like vector clip art, coloured balls or programmer art, repaint it with a better silhouette and light, do not decorate it.
Traps: heads as circles with dot eyes; everything the same middle brown; evenly lit rooms; trees as triangles (build the fir from drooping, overlapping boughs, dark inside, light tips); logs as flat stripes; snow drawn as white blobs
(it has blue shadow, a lit crest and thickness); outlines everywhere of one weight; tiny characters.
Keep a run fast while you iterate (paint and look at one window: a private flag is fine). If the kit has a fault, work round it and report it; do not edit the kit. Do not commit, do not run make or an emulator, edit no file but yours.

Report in under 25 lines: the numbers `save()` printed, the story beat by beat, what is weak, kit faults.
