# POSTCARDS - the plan

**Status: completed** (2026-12-25, in a day). How it works now is [POSTCARD-SPEC](../../POSTCARD-SPEC.md); the painters' brief, and what the cards taught, `apps/postcard/art/ARTISTS.md`. Below is what was
asked for and how it was built, and, at the end, what is still unknown.

## What the owner asked for (2026-12-25)

- A second Christmas demo, 320x240 Mode X. Instead of a story, around six animated postcards, whatever fits. A song plays, then the card fades, the new card is flipped in and fades in seamlessly, and the next song plays. They rotate as the songs play.
- The hearth (the lower room, with the cat, not Santa), the tree's lights not as squares, and any other upgrade of border, art and animation.
- The city, condensed into one scene. The lower part of the tree scene, with snow outside. Three more, or what fits, to be thought of and made.
- "Slightly more impressive palette shift animations: see floppy flipper for examples. Still going for cozy, but more active pixels."
- The existing Christmas music stays: it is good.

## Stories

- [x] the kit for a card: square pixels, 60 Hz, the frame, the foil, the greeting
- [x] the packer for a card
- [x] the engine: two decks, the next card made under the song, the page turned in the dark
- [x] the checks on MartyPC, pixel for pixel
- [x] THE HEARTH
- [x] THE TOWN
- [x] THE TOYSHOP
- [x] THE HARBOUR
- [x] THE OLD OAK
- [x] THE NIGHT TRAIN
- [x] SANTA'S FLIGHT HOME, the seventh, asked for when six had left room for it (2026-12-25)
- [x] one 360KB disk
- [x] a page that plays them all with their music
- [x] kern_mega, and an XT with a VGA on 86Box, whose card charges wait states
- [x] released: its own disks at 360KB and 720KB, `POSTCARD/` on the live media, the guide's page, Setup's list

21 clusters are free: the disk is full, as far as cards go.

## How it was built

- **The engine** came from FIRESIDE, a story of three tall scenes made the same week, and was threaded for cards with one define; the proof at each step was that Fireside's binary stayed the same, byte for byte. When only the cards were to be released, engine, songs, kit and
  checks moved here, and Fireside builds from them.
- **The cards** were painted by seven agents, one each, from one brief and one kit, and looked at and sent back twice: the train's reflections were a grid; the lighthouse's beam was faint, and out of sight for a third of its turn - two opposite beams halved the frames and doubled the show.
- **What the machine said.** The mode has 527 lines and not 525, found because every blank came later than reckoned. A tick's handler between two colours put the last of them into the picture: interrupts off, and a blank met late gets none. That rule then stopped kern_mega under Bochs dead, whose
  refresh is 1% longer - every blank was late, for ever - so it never holds two running, and learns the offset. A packer whose output depended on its own cache was found by the checks that compare the guest with the document.
- **The page turn** was dark for as long as the disk was read, at first. Now the lit card plays on through the read, and the dark is the fade alone.

## Still unknown

It has not run on a real machine. What to look at there: the first lines of the picture while the next card is made (colours that came late), and how long the silence between two songs is with the machine's own drive.
