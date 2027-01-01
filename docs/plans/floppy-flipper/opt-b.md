# Floppy Flipper, the optimization round: the engine and the model (B)

Text for FLIPPER-SPEC. What changed in `ffphys.inc`, `ffeng.asm` and `fffin.inc`; no value of any model changes.

## What changed

- **A stroke from rest is read from a list** (`ffp_flippers_move`). A flipper that leaves an end of its swing standing
  has the same rates every time: `ffp_setup` works them out once, up (`ffp_fup`) and back (`ffp_fdn`), each with the
  address of the next; the last is its own next. `[ffp_fst]` is where in the list a flipper is, 1 when it stands, 0 when
  the model's rule is to be asked. The rule is asked for a key that changed, for a rate that would pass an end, for a
  stroke turned on its way, and for one the ball slows (`ffp_flipper_cap` writes 0 where the cap's rate is under
  `W_UP`). Places are added up, never kept. The flipper's words are read by a byte's distance from `[ffs_fp]`, so
  `ffp_swg` and `ffp_fst` have to stay right in front of `ffstate.inc`.
- **A pose without MUL and DIV** (`ffe_poses` `.pose`): the product by shifts, the quotient, 5 at the most, by
  subtracting. It takes tables with 5 or 6 poses a flipper, which are all there are. Which Shift a flipper is on is read
  (`ffp_fkey`, eight places now, `ffe_homes` fills them for a table with eight).
- **A look at the clock** (`ffe_play` `.looks`) has the clock's lines in `ffe_wnow` itself and keeps its figures in
  registers. Where there is room for this step and the next at `FFE_SURE` each, the look before the next is not made;
  the one after it halves what the two took. A strike cancels that, as it cancels "sure of all of them".
- **Fins**: how many steps to an end is a byte's division where the answer fits (`fin_move` `.per`).
- **Bytes**: `ffp_fnorm` has one pair of sums for both sides (the other side is `TCOS` with its sign turned),
  `ffp_at`, `ffp_take` and the copies round `ffp_move` are one `MOVSW` run, and the box that does not fit the flipper
  (`FBOX_FIT` off) is gone: `fftable.py` refuses a model that asks for it, as `ffk640.py` and `ffesc.py` do.

## Counted and left

- **Refusing the other lower flipper's test before its multiplies.** 60,000 steps of Event Horizon's model: of the tests
  in a stroke 15% are out of the flipper's reach, and a third of those still have to say which side of it the ball is on.
  The compares cost the strikes what the rest would save.
- **The product across put off until the one along says "on the flipper"**: 22% of a stroke's tests are off an end; the
  two products saved there are what the other 78% pay for keeping the first one.
- **Flippers out of the view keep `ffe_poses`' walk alive while a Shift is held.** Writing their place as "told" would
  end it, and would change which picture a flipper that comes into the view in mid-stroke has on a table with eight
  (the quarter further on goes by where it was last told). Not done.
