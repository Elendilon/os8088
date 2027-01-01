# Floppy Flipper, the optimization round: the engine and the model (B)

Text for FLIPPER-SPEC. What changed in `ffphys.inc`, `ffpmac.inc`, `ffeng.asm` and `fffin.inc`; no value of any model
changes, and no picture.

## What changed

- **A stroke from rest is read from a list** (`ffp_flippers_move`). A flipper that leaves an end of its swing standing
  has the same rates every time: `ffp_setup` works them out once, up (`ffp_fup`) and back (`ffp_fdn`), each with the
  address of the next; the last is its own next. `[ffp_fst]` is where in the list a flipper is, 1 when it stands, 0 when
  the model's rule is to be asked: for a stroke turned on its way, and for one the ball slows (`ffp_flipper_cap` writes
  0 where the cap's rate is under `W_UP`). A list is begun where the key changes (`.keys`), and past an end comes one
  rate of 0 (`ffp_fz`), with which the flipper stands. Places are added up, never kept. The flipper's words are read by
  a byte's distance from `[ffs_fp]`, so `ffp_swg` and `ffp_fst` stay right in front of `ffstate.inc`: elsewhere it
  assembles to the same with two bytes of distance, and is longer and slower.
- **A pose without MUL and DIV** (`ffe_poses` `.pose`): the product by shifts, the quotient, 5 at the most, by
  subtracting. It takes tables with 5 or 6 poses a flipper, which are all there are. Which Shift a flipper is on is read
  (`ffp_fkey`, eight places now; `ffe_homes` fills them for a table with eight).
- **A look at the clock** (`ffe_play` `.looks`) has the clock's lines in `ffe_wnow` itself and keeps its figures in
  registers. Where there is room for this step and the next at `FFE_SURE` each, the look before the next is not made;
  the one after it halves what the two took. A strike cancels that, as it cancels "sure of all of them".
- **Fins** (`fffin.inc`): how many steps to an end is a byte's division where the answer fits; which way one that goes
  either way goes is decided by the high parts' products where they come to 32,768 or more (two units from its line:
  the low bytes' are 32,640 at the most).
- **Bytes**: a fast ball's first half move calls the whole move's lines (`ffp_mfast0`, `[ffp_hm]`; 230 bytes for some 95
  clocks in such a step, by the count); `ffp_fnorm` has one pair of sums for both sides (the other side is `TCOS` with
  its sign turned); `ffp_at`, `ffp_take` and the copies round `ffp_move` are one `MOVSW` run; what `FFE_INIT` has just
  made 0 is not written again by `ffp_setup`; and the box that does not fit the flipper (`FBOX_FIT` off) is gone:
  `fftable.py` refuses a model that asks for it, as `ffk640.py` and `ffesc.py` do.

## Counted and left

- **Refusing the other lower flipper's test before its multiplies.** 60,000 steps of Event Horizon's model: of the tests
  in a stroke 15% are out of the flipper's reach, and a third of those still have to say which side of it the ball is on.
  The compares cost the strikes what the rest would save.
- **The product across put off until the one along says "on the flipper"**: 22% of a stroke's tests are off an end; the
  two products saved there are what the other 78% pay for keeping the first one.
- **Flippers out of the view keep `ffe_poses`' walk alive while a Shift is held** (some 2k clocks by the count). Writing
  their place as "told" would change which picture one that comes into the view in mid-stroke has. Keeping the last
  walk's places and passing it over when nothing moved is exact, and wants some 135 bytes. By the recorded games it
  would answer in 7% of EIGHT WAYS' late images in a flip on a VGA, 0.8% on a CGA and none of 41 of 640K's: 0.1k a late
  image in the mean. Not done.
- **The wait for the first rise at half refresh on the ring cards** (`ffe_kwait`, `ffe_vrmid`): not touched in this round.
