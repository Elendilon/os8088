# ksp25: the addendum to BRIEF.md (read it second)

These are the things the committed brief does not say, or that changed
after it was committed. Where this file and the brief differ, this wins.

* **Helpers** (run from your worktree's root):
  * `python3 /home/user/ksp25/bin/secs.py [big|small|emu|mega ...] [--diff
    /home/user/ksp25/base/secs.json]` - every kernel's sections, assembled
    (about 4 s a kernel). It needs no build first.
  * `python3 /home/user/ksp25/bin/mods.py [--diff
    /home/user/ksp25/base/mods.json]` - every kernel module's unpacked image
    and packed file per kernel. It reads the BUILT `.drv` files, so run it
    after `make` / `make small` / `make emu` / `make mega`.
  * `/home/user/ksp25/base/rdiff-big.txt`, `rdiff-small.txt`,
    `rdiff-mega.txt` - what is unsized since `309fbc47`, per routine.
* **The base commit is `f04724c0a`** (the brief's commit, build number 897).
  `python3 tools/os88rdiff.py kernel f04724c0a .` is your per-routine diff.
* **A pristine base tree, with its build, is at `/home/user/ksp25/base/tree`
  - READ ONLY.** Use it to compare listings, maps and bytes. Never build,
  edit or run anything in it.
* **DISK IS TIGHT: do not create a git worktree or a second checkout of your
  own** (each is 1.2 GB and 32 agents share 30 GB). `git show
  f04724c0a:<path>`, `os88rdiff`, and the base tree above are the ways to
  compare. Keep your scratch directory small: delete listings and private
  knob builds when you are done with them, and delete `build/rdiff/` scratch
  trees if `--keep` left any.
* **A private knob build** goes under `/home/user/ksp25/scratch/<name>/k`
  (`make BUILD=... <KNOB>=1`), never into your worktree's `build/`.
  `make -n` with a knob pointed at `build/` is NOT a dry run.
* **Never hand `/dev/null` to nasm as `-o` or `-l`** (CLAUDE.md's Testing
  traps): write to a file in your scratch directory and delete it.
* **Other agents are working in the same files as you** where a file is
  split by line range or by section. Keep your edits inside your own lines;
  do not re-indent, re-wrap or move code you do not own (the coordinator has
  to merge 32 branches). If a saving needs a line outside your range
  changed, it is CROSS-FILE.
* **Take the time to read.** The brief means it: every routine you own, in
  full, including the ones nothing flags. Several earlier passes have been
  over this code, so what is left is found by reading a routine together
  with ALL its callers, not by pattern. When you finish your first sweep and
  still have leads, keep going; when you have none, read the routines you
  skipped.
* **Progress log**: append (`>>`) to `/home/user/ksp25/logs/<name>.log`
  at the start, after each commit, and at the end. One line each, with your
  running per-kernel byte total.
