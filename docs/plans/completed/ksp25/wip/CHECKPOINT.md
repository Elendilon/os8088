# ksp25 CHECKPOINT: the owner's instruction, 2027-01-01

The owner: the pass is using capacity faster than planned, and a shutdown
must not lose work. So every agent does these, IN THIS ORDER, starting now.

## 1. FIRST: write down what you know (within your next few tool calls)

Before touching code again, write your note
`docs/plans/completed/ksp25/<name>.md` so that ANOTHER AGENT, starting cold,
could take your area over from it. It needs at least:

* **TAKEN** - what is committed, with assembled bytes per kernel (or "none").
* **IN HAND** - every edit that is in your tree and not committed: what it
  is, where, whether it assembles, what is left to prove.
* **IDEAS** - EVERY candidate you have priced or merely noticed, taken or
  not: the routine and file, the concrete change, the estimated bytes per
  kernel (label estimates est.), its hot/warm/cold tier, what has to be
  checked before it is safe (which callers, which flag, which register),
  and anything you already ruled out about it. Do not filter: a half-formed
  lead is worth a line. This list is the most valuable thing you hold.
* **REFUSED** - what you priced and rejected, with the reason, so nobody
  re-derives it.
* **READ / NOT READ** - which routines or line ranges you have read closely
  and which you have not, so a successor does not repeat your reading.
* **CROSS-FILE**, **WANTS THE OWNER**, **DEFECTS FOUND** - as the brief says,
  whatever you have so far.

Then `git add` the note, `python3 tools/os88index.py`, `git add
docs/INDEX.md`, and **commit it** (`<name>: checkpoint note (kernel size
pass 25)` plus the two trailer lines). A note-only commit needs no kernel
gate, only `python3 tools/checkdocs.py`. Append a `CHECKPOINT` line to your
log.

If you have uncommitted CODE edits at this moment, do not commit them with
the note unless they are already gated. Leave them in the tree for step 2 -
but ALSO save them now, in case of a shutdown:
`git diff > /home/user/ksp25/handoff/<name>-wip.patch` and say in the note's
IN HAND that the patch exists and what state it is in.

## 2. THEN: finish what is in hand, and only that

* Finish the item or batch you were in the middle of. **Start no new item
  and no new reading sweep** - new leads go into IDEAS.
* Gate it as the brief says (every kernel it reaches, stkbalance, checkdocs)
  and commit. If an in-hand edit is not close to provable, REVERT it and
  leave its description (and the patch file) in the note instead: an
  honest idea is worth more than an unproved byte.
* Commit in small steps from here on, so the branch tip is always takeable.
* Update the note's TAKEN / IN HAND / IDEAS to match, commit it, and leave
  the worktree CLEAN (`git status --short` empty; delete the patch file if
  everything in it is now committed or described).

## 3. Your final message

ONE message, as BRIEF.md section 4 says: branch tip, per-section delta on
each kernel (gated figures), how many IDEAS the note holds and the estimated
bytes still in them, WANTS THE OWNER items, rows to run, defects, and
whether the worktree is clean. Log DONE. Then stop.
