# FIRESIDE - the plan

**Status: under way** (begun 2026-12-25). The contract is [FIRESIDE-SPEC](../FIRESIDE-SPEC.md); the painters' rules are
`apps/fireside/art/ARTISTS.md`. Five scenes were painted as prototypes; the owner chose from them, and this is what is being built.

## 1. What the owner decided (2026-12-25)

- **Hearth's room** is the best room; **By the window's Mrs. Claus** is the best Mrs. Claus, and she does **Hearth's knitting**.
- Three scenes: **Santa leaves his own house; the town; a third scene of a new type.**
- **Slow.** It is a cosy Christmas card to listen to all the music by, in a loop. Longer scenes, no hurry.
- **Zoom on every prop** and repaint whatever is poorer than its neighbours.
- Use the split palette (what cannot be on the screen together may have the same numbers) wherever more colours help: auroras above all.

## 2. The night

One thread goes through: **the red and white scarf** she knits. He wears it from the first scene on.

1. **HOME** (`hearth.py`, 600 lines). Their own log cabin at the North Pole. She rocks and knits; he makes ready; the scarf is finished, and she winds it
   round his neck. He goes up by the chimney, the camera past the loft and its mice to the roof; the team is stamping; they are off, and cross the moon.
   Down again: she rocks on, and casts on something small and green.
2. **THE TOWN** (`sleigh.py`, now 600 lines). The village round its tree; sky, aurora and mountains above. The hare, the snowman's nose, the parcel.
3. **THE OLD OAK** (`oak.py`, 600 lines, new). A giant hollow oak in the winter wood, cut open: the burrow under the roots with its fire and its
   Christmas table; the squirrels' rooms in the trunk; the owl, the crown and the great aurora. The hare of scene 2 lives here. The smallest guests are not forgotten.
   Then it is nearly morning, and home again.

## 3. Pace

Each scene four to five minutes, about three songs, and never twice quite the same: long stretches of plain life (rocking, fire, snow, a page, a
yawn, a tail) with the story's moments far apart, chance in what happens between them (`maybe`, `oneof`, `times`), and a change of scene when a song ends (`song`).

## 4. The disk

354 clusters: the program 14, the songs 16; HOME 122, THE TOWN 97, THE OLD OAK 104 (2026-12-25, after measuring: ours is within 4 to 8%
of LZMA on a plate, and a mixing coder too slow for an 8088 would take 20% more off; so the bytes come from poses made out of poses, a smaller head, and
pixels chosen to repeat, `firekit.thrift()`).

## 5. Stories to build

- [x] the paint kit, the script, the page that plays it in a browser
- [x] sixteen songs and the effects
- [x] the engine on MartyPC, pixel for pixel, with music
- [x] the cast: one Mrs. Claus, one Santa, in every scene (`cast.py`)
- [x] HOME, THE TOWN, THE OLD OAK, each looked at prop by prop at six times its size
- [x] scene to scene with the music going on
- [x] the desktop window, the keys, leaving
- [x] one 360KB disk

Still open, and written here so that nobody takes them for done:

- [ ] a real machine: everything above was seen on MartyPC (XT, VGA) only, and nobody has yet listened to the songs on a speaker or an AdLib
- [ ] kern_mega: not run
- [x] THE TOWN's glide of the sleigh had two steps that were seen to wipe down for a seventh of a second: other steps, all in video memory (FIRESIDE-SPEC 9)
- [ ] THE TOWN's end: half of the next scene's file is read then, some 5 s by a dimmed picture

The prototypes that are not in the show (`cutaway.py`, `moonlit.py`, the snow globe) stay in the tree as they are.
