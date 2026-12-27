# The flipper's feel: prototypes, kept (2026-12-25)

**Nothing here is in the game.** During the speed pass of 2026-12-25 (FLIPPER-SPEC 118) the owner asked for
other forms of the rule that slows a stroke with the ball by the pivot (118.10), as prototypes to play before
any is chosen. This folder is what was made, so that it outlives the session that made it. Choosing one, or
none, is open: `docs/plans/FLOPPY-FLIPPER-NEXT.md` section 7.

| file | what |
|---|---|
| `FEEL-REPORT.md` | the prototypes A to G, the figures from the models, what each loses, the readout, the lever's zero where a cradled ball rests, and what landing one would take (its section 8). Paths in it are the session's own and are gone |
| `OTHER-GAMES.md` | what other pinball games do about a soft flip, read from their sources: a real machine's stroke and tap times, Space Cadet's lever, Visual Pinball's coil ramp and its scripts |
| `feel-prototypes.patch` | the prototypes themselves: the models (`sim/ffsim.py`, `.js`, `k640/ksim.*`), the page's bench (`web/shell/feel.js`), the tables by place and by time (`sim/feelopts.py`, `feeltaps.py`), and the guest's arm of two of them (`ffphys.inc`, `ffeng.asm`, off unless built). `git diff b319155b1 f08fe7066` (page v6: ESCAPEMENT has the rules too) |

The patch is against **b319155b1**, the commit the pass began from. It does not apply to the tree after the
pass (the engine moved under it): check out b319155b1, apply it there, and carry what is wanted forward. The
models' and the page's parts are the ones to carry; the guest's arm is a sketch.

What the owner had said when the session ended: the retuned slow stroke ([D]) gave the most control; none of
the forms answered the hold's length well; a tap of theirs is 64 to 79 ms, so nothing tuned under 60 ms is in
the game; and with the lever's zero at the pivot a press as a cradled ball began to roll read "behind the
pivot" and did nothing different for a third of a second - which [F] and [G] with the zero where the ball
rests were made to cure, and had not yet been played.

## What the owner has found since (kept as it comes)

- **2026-12-27, [F] on 640K**: "More for each unit out" at about **0.16** works (`CAP_K1` 41; [F] came with
  61, the shipped rule has 85). With `CAP0` 420 that is 2.3 units a step at 4 units out and 2.9 at 8, where
  [F] as it came has 2.6 and 3.6. "It looks like the tuning is going to be per table": it is - the shipped
  rule already has `CAP_K1` by the table (85 on 640K, 58 on Event Horizon; ESCAPEMENT has the rule off,
  `CAP0` 0), and the lever's zero is by the flipper. A table's figures are in its own head and cost the
  engine nothing. Event Horizon's and ESCAPEMENT's are not found yet. Nothing of this is in the game.
- **2026-12-27, later**: "We need something for escapement, as well (tuning wise, probably). None of these
  are still perfect, but I do feel like I have a bit more control, even over passes; its not quite as 'all
  or nothing'. Event horizon seems ok at the 0.13 the prototype has it at - I can make all of the shots (was
  one letter away from a singularity, difficulty still seems about right there)." So: [F], 640K 0.16
  (`CAP_K1` 41), Event Horizon 0.13 (`CAP_K1` 34); ESCAPEMENT, whose model has the rule off, is being given
  it on the page to be tuned.
- **Page v6 (2026-12-27)**: ESCAPEMENT has the bar. Its first figures are the line its shipped stroke
  already throws by the ball's place - 2.05 a step at the base (`CAP0` 525), 0.24 more a unit (`CAP_K1`
  61) - so a held press throws what today's throws and the rule only takes away for a shorter one; [F]'s
  stroke there is 0.17 s at the base to 0.10 s at 30 units. Its cap is taken at the key, before the
  flipper moves. Unsure, and the owner's hand to decide: the 0.17 s; whether the rule belongs on the claw
  and the top flipper; a scripted fumbling player loses the ball a third sooner under [F] on the pair at
  the foot. Not yet played by the owner.
