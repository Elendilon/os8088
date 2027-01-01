# ksp25: the work in hand when the agents were stopped

The 32 agents of kernel size pass 25 were stopped on 2027-01-01 at about
05:00, on the owner's capacity, before any code was gated or committed.
**No kernel code of this pass is on the branch.** What is here is everything
needed to take the pass up again:

* `../<name>.md` - each agent's note as it stood when it was stopped:
  TAKEN (none), IN HAND, every IDEA priced or noticed, REFUSED, READ / NOT
  READ, CROSS-FILE.
* `<name>-wip.patch` - `git diff HEAD` of that agent's worktree at the stop:
  its code edits (and its note's last edits). Each applies to the brief's
  commit `f04724c0a`. **Assembled, most of them; none gated, none proved.**
  The agent's note says what each hunk is and what is left to prove.
* the harnesses and scripts the agents had saved for a successor
  (`*-harness`, `desk-next.py`, ...).
* `CHECKPOINT.md` and `AGENT.md` - the coordinator's instructions to the
  agents, beside `../BRIEF.md`.

To resume one area: cut a worktree from `f04724c0a` (or the branch tip; the
kernel is unchanged on it), `git apply` the area's patch, read its note, and
gate as the brief says. This directory is deleted when its work has landed
or been written off.
