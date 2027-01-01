# The optimization round, C: drawing on a CGA and a Hercules (2027-01-01)

Text for FLIPPER-SPEC. Every clock below is a replay's (MartyPC): one game a card, the same images on both builds.

## What a late image is late by

Of 2,604 late images in the base's 24 games (ffplay.py, half refresh), 18 to 32 of 100 were over by nothing to speak of (52 on
Event Horizon's CGA), 36 to 49 by less than 4k clocks (79 there) and 53 to 65 by less than 10k (88). Each 2k clocks off a late image
is worth 6 to 10 late images in 100.

**Rows ahead are no cause.** They began behind the missed deadline in 2,255 of the 2,287 late images that had them; in the other 32 they ran 2k clocks past it at the most.

## What changed

- **The sprites the picture is behind for are walked once for the ball** (`ffv_under1`, `[ffv_ul]`), not once by `ffv_fresh` and again by `ffv_sover` for each
  box. `ffv_fresh` itself reads its list and moves nothing up to the first entry it wants.
- **The ball's old box goes from the picture to the ring** (`ffv_mkold`, `BX_BUF` 0) and is not made in a buffer, when no sprite the picture is behind for lies on it,
  no loose thing is about, and it lies in one of a Hercules's claims. `ffv_boxw` has a block a width for each of the two steps, and a block goes round by itself.
- **Flippers' code for more than neighbours** (`ffpcode.inc`, `.more`). On the three tables with six poses, 23 to 48 changes of 100 are not to the next pose. Behind the
  neighbours' code, as far as the claim has room: 0-2, 3-5 and 2-5, and on a Hercules 0-3. On a CGA 0-3 is ESCAPEMENT's alone (187 of its changes, 30 of 640K's, one of Event Horizon's).
  No claim is larger for it. Without the claim everything is as it was.

## Built, measured and taken out

- **Code for a change that is asked for, made in spare time.** The claim filled with pairs seen once; the writes behind the flip cost what they had.
- **Props by spans of eight lines.** ESCAPEMENT's wheel, pendulum and hour hand differ in 74, 36 and 30 of 100 bytes by spans, but change seldom: 0.2k clocks an image in all, by each prop's own number of changes.
- **Runs of equal words in the view's rows** (126.7 refused them by a sum): by pixel, one run a row saves 9 of 100 of EIGHT WAYS' row clocks and 1 to 3 of the others'.

- **A loose thing's move after 20 images that somebody flipped in, and not 20 that had no time alone.** One flipping game a card: 357 moves for 363 on a CGA and 311 both ways on a Hercules, the
  longest wait 23 and 36 images both ways, a Hercules's images over two refreshes 14 for 12. What keeps a gull standing is not that count.

