# The flipper's feel: prototypes, kept (2026-12-25)

**Nothing here is in the game.** During the speed pass of 2026-12-25 (FLIPPER-SPEC 118) the owner asked for
other forms of the rule that slows a stroke with the ball by the pivot (118.10), as prototypes to play before
any is chosen. This folder is what was made, so that it outlives the session that made it. Choosing one, or
none, is open: `docs/plans/FLOPPY-FLIPPER-NEXT.md` section 7.

| file | what |
|---|---|
| `FEEL-REPORT.md` | the prototypes A to G, the figures from the models, what each loses, the readout, the lever's zero where a cradled ball rests, and what landing one would take (its section 8). Paths in it are the session's own and are gone |
| `OTHER-GAMES.md` | what other pinball games do about a soft flip, read from their sources: a real machine's stroke and tap times, Space Cadet's lever, Visual Pinball's coil ramp and its scripts |
| `feel-prototypes.patch` | the prototypes themselves: the models (`sim/ffsim.py`, `.js`, `k640/ksim.*`), the page's bench (`web/shell/feel.js`), the tables by place and by time (`sim/feelopts.py`, `feeltaps.py`), and the guest's arm of two of them (`ffphys.inc`, `ffeng.asm`, off unless built). `git diff b319155b1 fe14219dd` |

The patch is against **b319155b1**, the commit the pass began from. It does not apply to the tree after the
pass (the engine moved under it): check out b319155b1, apply it there, and carry what is wanted forward. The
models' and the page's parts are the ones to carry; the guest's arm is a sketch.

What the owner had said when the session ended: the retuned slow stroke ([D]) gave the most control; none of
the forms answered the hold's length well; a tap of theirs is 64 to 79 ms, so nothing tuned under 60 ms is in
the game; and with the lever's zero at the pivot a press as a cradled ball began to roll read "behind the
pivot" and did nothing different for a third of a second - which [F] and [G] with the zero where the ball
rests were made to cure, and had not yet been played.
