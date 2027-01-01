# Kernel size pass 25: the brief every agent reads first

Branch `claude/kernel-size-pass-tna2g5`, cut from `elendilon` at `1e8503c`
on 2027-01-01. The last passes over this code were **vsp1** (resident,
modules and packages, 2026-12-05; `docs/plans/completed/vsp1/`), **msp3**
(kern_mega, 2026-12-04; `docs/plans/completed/msp3/`), **ksp23** and
**ksp21** (`docs/plans/completed/ksp23/`, `ksp21/`), and pass 24's four
small cuts. **The #457 squash, `309fbc47`, is the last sized tree.**
Everything after it is unsized.

Each agent works in its own git worktree, made by the coordinator at
`/home/user/wt/<name>` on a branch `ksp25-<name>` cut from the commit that
adds this file. Each writes its record to
`docs/plans/completed/ksp25/<name>.md`. The coordinator merges the branches.
**Agents do not push.**

## 0. The brief

The owner's words: *"We have excess capacity, so lets run a indepth kernel
size pass. No ABI breaks for this one. You can use agents, and they can
spend time looking deeply at each and every part of their assigned work.
Try to keep performance loss to trivial (or even increase it); or bring it
to me if you are unsure. Small, big, mega are all in scope."*

So: **no byte goal, every safe byte taken, small wins included**, and the
areas are smaller than any earlier pass's so that **every routine in your
files gets read**, not only the ones a tool flags. Time is not the
constraint this pass. Read the hot routines for setup and shared tails, and
the cold ones for everything.

There are three kinds of agent and each agent is exactly one kind:

* **RESIDENT** (most agents): the bytes a kernel keeps in RAM from boot to
  power-off. On kern_big, kern_emu and kern_small that is `.text` + `.bss`
  + `.cold` + `.lowbss` + `.vgabuf` + `.vga`. **`.cold` IS RESIDENT.**
* **KERN_MEGA** (`mega-*`): the kern_mega-only files. **On kern_mega RAM is
  RAM**: count `.text`, `.bss`, `.lowbss`, `.cold` AND `.mega`, and give the
  all-sections figure first (CLAUDE.md's hard rules). "Moved above 1MB" is
  not "saved".
* **MODULES** (`m-*`): the on-demand module images that are kernel source
  (`CTRL.DRV`, `CPWIDE.DRV`, `HIBER.DRV`, ...). A module image is a heap
  claim while loaded and a file on the system disk always. Quote the
  UNPACKED image and the PACKED file both.

Boot-once bytes (`.boot2`, `.boot3*`, `.ovl`, `boot/`) are not resident.
They are the `boot` agent's, and any owner may shrink a boot-once hunk in
its own files. Report them on their own line: they are disk bytes, blob
sectors and time before the first picture, never "resident".

Read before writing any code, in this order:

1. this file;
2. **`.claude/skills/optimize-pr/TECHNIQUES.md`** (the catalogue of what
   paid in passes 1 to 24, by technique) and
   **`.claude/skills/optimize-pr/LESSONS.md`** (what was refused, which
   measurements lie, which checks pass for the wrong reason, the layout and
   process traps). Both in full. They are the distilled record;
3. **`docs/plans/completed/ksp14/BRIEF.md` sections 2 and 4** (method and
   the note's shape) and **`docs/plans/completed/msp3/BRIEF.md` sections 1,
   2.1 and 3**. They bind here as written, with this file winning where
   they differ (names, paths, the trailer, the base, and **agents run NO
   rows**);
4. **`docs/plans/completed/ksp18/BRIEF.md` section 1, THE SPEED RULE**, word
   for word, and section 1 below;
5. **the notes of the passes that last read your files**: their REFUSED,
   DEFERRED, DECLINED and WANTS THE OWNER lists are where the cheap finds
   already went, and a refused item is not re-proposed unless its reason no
   longer holds (then your note says what changed). For a shared file:
   `docs/plans/completed/vsp1/k-*.md`, `r2-*.md`, `msp3/sh*.md`,
   `ksp23/*.md`, `ksp21/<owner>.md`, `HANDOFF-KERNEL-SIZE-P22.md`. For
   kern_mega: `msp3/pm*.md`, `megados.md`, `bootonce.md`, `x*.md`,
   `vsp1/k-mega.md`. For a module: `vsp1/m-*.md`, `msp3/mod*.md`. Grep them
   for a symbol before you price it;
6. `docs/plans/KERNEL-BYTE-QUEUE.md`, `docs/plans/LAST-DROP-BYTES.md` (§7
   especially) and `docs/plans/ABI-BREAK-LIST.md` for any item in your files;
7. CLAUDE.md's Hard rules and its banner: **bytes, not rungs**;
   docs/KERNEL-MEMORY.md for what each section is.

### 0.1 The base, assembled (`1e8503c` + this file; build number 897)

```
kernel        text       bss      cold    lowbss    vgabuf       vga      mega  resident       all       ovl     boot2     boot3     ksize      mres
big          39923      5017     37461      5358       336      2241         0     90336     90336      2101      3271      8432     95744         0
small        28835      2795     20443      2868         0         0         0     54941     54941      1484      3004      2400     56832         0
emu          40096      4985     37325      5358       336      2241         0     90341     90341      2073      3267      8512     95744         0
mega         45328      5240     50162      5600       336         0     23152    106666    129818      3270      3163      6689    137216     61952
```

`python3 /home/user/ksp25/bin/secs.py` prints this table for your tree
(about 15 seconds for all four; `secs.py big mega` for two; `--diff
/home/user/ksp25/base/secs.json` prints your delta against the base).
`all` is `resident` + `.mega`; `mres` is `MEGA_RESIDENT`, the line kern_mega's
budget binds. `mega` here is kernsize's `.mega` figure without its scratch;
`os88megaseg` prints `MEGA_SIZE` (24,656 at the base, "from its rung") at the
end of `make mega`. Quote one of them consistently and say which.

`make mega`'s last gate reads `os88megaseg: overhead 3387 within the 3392
tests/megaseg.txt allows`. **Five bytes are left.** A shared change that
grows kern_mega's `.text`/`.bss` relative to kern_big's raises it. Do not
edit `tests/megaseg.txt`.

**The build number is in the image** (`app_about_s1`, `'os8088 1.0  Build
897'`), so a count that crosses 1000 adds one byte of `.cold` on every
kernel. No agent's branch gets there; the coordinator's merged tip does, and
it measures with `OS88_BUILDNUM` pinned. Your own figures compare cleanly.

### 0.2 What has not had a pass

`tools/os88rdiff.py kernel 309fbc47 1e8503c`, per kernel (the full lists are
`/home/user/ksp25/base/rdiff-big.txt`, `rdiff-small.txt`, `rdiff-mega.txt`):

| | kern_big | kern_small | kern_mega |
|---|---:|---:|---:|
| `.text` | +121 | -48 | +147 |
| `.bss` | +20 | 0 | +20 |
| `.cold` | +80 | +1 | +74 |
| `.vga` / `.mega` | +28 | - | +12 |
| `.boot3` | +5 | 0 | +5 |
| `.modu` (CTRL.DRV's second part) | +839 | | +828 |
| `.modv` (CPWIDE.DRV) | +1,230 | | +1,228 |
| `.modh` / `.modx` / `.modcb` | +40 / +66 / +28 | | +40 / +66 / +28 |
| `.modc` | -61 | | -75 |

**Start with the changed and new routines in your files, then read
everything else you own.** In passes 16 to 24 most bytes came from:
single-caller routines written in at the call; callee-saves no caller
reads; shared tails; flags and constants loaded twice; `mov reg, imm` that
`xor`/`cbw`/`cwd`/an earlier load already gives; a value a register already
holds; strings and tables duplicated between a module and the kernel; DS/ES
loads repeated per site; zero-initialised data in a progbits section; a
compare whose flags the previous instruction already set; a `jmp` to a
`ret` or to a `jmp`; a 16-bit immediate where a sign-extended 8-bit one
assembles; and, on kern_mega, code assembled into both a `.text` arm and a
`.mega` arm that only one path reaches.

## 1. The rules this pass

* **No kernel grows, net, and no item is taken unless it is net smaller**
  on every kernel it reaches, counting resident sections, `.mega` and the
  module images that kernel loads. An item that grows one of those to
  shrink another is taken only when the SUM is smaller and the note says
  both halves. A section MOVE is zero, not a saving - with one exception:
  code moved out of a resident section into an on-demand module that
  QUALIFIES (CLAUDE.md, *ON-DEMAND MODULE*: the feature already needs the
  system disk) is a resident byte saved, and it is **WANTS THE OWNER if it
  changes when the system disk is read** for anything the user does.
* **THE ABI IS FROZEN.** `tools/abi.lock.json` does not change. Neither do
  `apps/os88api.inc`, `drivers/os88drv.inc`, `apps/os88mega.inc`, the C SDK
  (`apps/cc/`), any `OSAPI_*` slot's register contract (inputs, outputs,
  preserved registers, flags), any record or structure layout a package or
  driver reads (SPEC.md 20), a driver's or module's header, `kernel/vxabi.inc`
  as VESA.DRV shares it, `SYSTEM.CFG` and every other file format. **Nothing
  under `apps/` or `drivers/` is edited this pass**, the shared includes the
  kernel assembles (`apps/os88ui.inc`, `os88la.inc`, `os88ub.inc`, ...)
  included: a saving there goes in CROSS-FILE. A saving that needs any of
  this is **WANTS AN ABI BREAK**: write it in the note with its bytes, and
  do not build it. A kernel-INTERNAL contract (a routine's registers, a
  `.bss` layout nothing outside the kernel reads, a module entry's order -
  modules are built with the kernel and refuse another build's) may change,
  and SPEC.md moves with it in the same commit.
* **Functionality is byte-for-byte the user's**, refusal paths included.
  A message reworded or dropped, a feature that needs the system disk where
  it did not, a limit lowered, a picture changed by one pixel, or a
  kern_mega diagnostic removed from a shipped build is WANTS THE OWNER with
  its bytes. The owner's standing declines are LESSONS.md section 1: they
  need the owner, not a better argument. **Disk operations are never a
  module on kern_big or kern_mega.**
* **Speed: "keep performance loss to trivial (or even increase it); or
  bring it to me if you are unsure."** ksp18 section 1 is the rule: a
  routine in `tests/hotpar.txt`, on khp1's hot lists, or on a paint, glyph,
  blit, mouse, ISR, scheduler, disk-transfer, decoder or kern_mega
  reflection path changes only if it is cycle-neutral or faster on the
  8088, with the count in your note (`max(clocks, 4 x bytes)` per
  instruction, shown). A warm path may cost under 1% of the named
  operation, with the operation and the figure. **No change adds an
  `int 13h` call, a reflected interrupt or a drawing call to any
  operation.** Anything past that, or anything you are unsure of, is
  **WANTS THE OWNER with both figures (bytes saved, cycles or calls
  cost)** - build it on a side branch `ksp25-<name>-owner` if the figures
  need it, and leave it off your main branch. **A change that is smaller
  AND faster is the best row there is**; one that is faster at the same
  size is welcome too - say the count. `hotpar` (fast tier) is a gate: pad
  back and say so.
* **Every kernel still builds**: `make`, `make small`, `make emu`,
  `make mega`. Knob-only code is not a target, but every knob build that
  assembles at the base must still assemble; check the knobs your file
  names in a private tree (`make BUILD=/home/user/ksp25/scratch/<name>/k
  <KNOB>=1 ...`). kern_dos (`kerndos/`, `apps/dos/`) is not in scope, but
  it `%include`s some kernel files (`mouproto.inc`, `lz.inc`, ...): a
  change to one of those keeps it building and says what it did to it.
* **Do not bless** `tools/kernsize.py`'s baseline, and do not edit
  `tests/megaseg.txt`, `tests/hotpar.txt` or any other shared allowance
  file to make a gate pass. If your change needs one moved, say so in your
  final message; the coordinator sets them once from the gates' own readings
  after the merge.
* **Defects are the dividend.** A real bug found by reading is fixed in a
  commit of its own, with its bytes stated apart from the savings and the
  row or check that shows it. If the fix is not clearly right, or changes
  what the user sees, write it in DEFECTS FOUND and do not build it.

## 2. The agents and what each owns

**Ownership is by FILE, and by line range (at the base) where a file is
split: a routine that straddles a boundary belongs to the lower range.**
A module section's hunks (`section .modX`) belong to that module's agent,
whatever file they sit in, and the `.boot2`/`.boot3*` hunks to `boot`. A
file in no row is free to whoever reaches it first: say so in TAKEN. What
you see in another agent's lines goes in your note's *CROSS-FILE* with its
bytes, and you do not edit it. A routine you own whose CALLERS are another
agent's: you may change the routine's internal contract only if every
caller keeps working unedited; otherwise it is CROSS-FILE.

The `%ifdef KERN_MEGA`, `KERN_SMALL` and `KERN_EMU` arms inside a shared
file are its owner's. Measure every change on every kernel it reaches.

### RESIDENT

| agent | owns |
|---|---|
| **files-a** | `files.inc` from the top to the line above `fm_menu_base` (8.7KB of code with files-b: 7.6KB `.cold`, 505 of `.bss`) |
| **files-b** | `files.inc` from `fm_menu_base` to the end; `dskwin.inc` |
| **wm-a** | `wm.inc` from the top to the comment block above `wm_clip_set` (outside `.modu`). PERFORMANCE.md Part 5 is the bar for any repaint path; the owner's decline of KENT on the damage path stands |
| **wm-b** | `wm.inc` from `wm_clip_set` to the end (outside `.modu`); `spinner.inc` |
| **disk-a** | `disk.inc` from the top to the line above `dsk_fatw_scan`. The int 13h counts are the bar |
| **disk-b** | `disk.inc` from `dsk_fatw_scan` to the end; `drvvol.inc`, `clu.inc`. kern_mega's `.cold` arms here are large (FAT32, `CLU_*`) |
| **diskw** | `diskw.inc` outside `.modf` |
| **load** | `loader.inc`, `lz.inc`, `lzfilt.inc`, `mod.inc`, `fsck.inc` outside `.modfs`. The decoders are hot (`KHP_LZ`): cycle-neutral or faster |
| **vga** | `vga12.inc` (`.text` 3.5KB, `.cold` 1.5KB, `.vga`). The `KHP_VGA*` bodies are hot: shared tails and setup only, or cycle-neutral with the count |
| **gfx** | `softgfx.inc`, `font.inc`, `icons.inc`, `band.inc`, `blank.inc`. `font_run_x` and the 1bpp fills are hot; `KHP_MONORECT` on kern_big is declined |
| **input** | `mouse.inc` outside `.boot3m`, `mouproto.inc`, `vmmouse.inc`, `vmmabi.inc`, `keyboard.inc` outside `.modq`, `serial.inc` outside `.mods`. The ISRs and the cursor are hot |
| **mem** | `memory.inc`, `xmem.inc`, `xmabi.inc`, `clip.inc`, `events.inc` |
| **sched** | `sched.inc`, `instance.inc`, `apps.inc`. `sch_isr`/`sch_switch` are hot |
| **ui** | `ui.inc`, `menu.inc`, `toast.inc`, `fprog.inc` |
| **desk** | `desk.inc`, `desksc.inc`, `dock.inc`, `stikmenu.inc`, `deskmod.inc`, `winmod.inc`, `extmod.inc`, `wallmod.inc`, `dockmod.inc` - **the resident parts of each** (their doors, thunks and `.bss`), outside every `.mod*` section |
| **assoc** | `assoc.inc`, `fdlg.inc` outside `.modd`/`.modu`, `filecp.inc` outside `.modp` |
| **drv** | `driver.inc` outside its `.mod*` and `.boot*` sections, `snd.inc`, `clock.inc`, `clockw.inc` |
| **vid** | `fsx.inc` (its `.mega` too), `viddet.inc`, `vidsel.inc` (outside `.modu` and `.boot2`), `vidext.inc`, `cpudet.inc`. megaseg has 5 bytes left |
| **core** | `kernel.asm` outside its `.boot*` sections (the API table, the door, the `cw_`/`apic_` shims, `rmk_*`, `kmain`'s resident part, the section layout and guards), `ctrl.inc` and `hiber.inc` outside their `.mod*` sections, `keymaps.inc`'s resident part if any |
| **boot** | `boot/` (not `osrom.asm`'s ROM-only paths unless they are smaller for the ROM too), `boot3.inc`, `bootprof.inc`, `splash.inc`, every `.boot2`/`.boot3`/`.boot3b`/`.boot3m` hunk in any file, and kmain's boot-once order. **Boot-once bytes**: the measure is `boot2`/`boot3`/`ovl` in `secs.py`, the blob's sectors, `KERNEL.SYS`'s packed size and the boot's `int 13h` count (none may grow). The owner's decline of a 14th kern_big blob sector stands |

### KERN_MEGA

Line ranges in `kernel/mega.inc` at the base. Start from what is new since
`309fbc47` (`rdiff-mega.txt`), then msp3's DEFERRED lists, then read all of it.

| agent | owns |
|---|---|
| **mega-a** | `mega.inc` 1-3061: state, the switch in and out, the 286 reset landing, GDT/LDT/IDT, the IRQ halves (up to the line above `mega_pcin_x`'s `section .cold`) |
| **mega-b** | `mega.inc` 3062-5562: `mega_pcin_*`/`mega_pcout_*`, `mega_fkivt`, the reflection (`mega_svc*`), the API cells' kern_mega stubs (up to the line above `mega_rmaskf`'s section) |
| **mega-c** | `mega.inc` 5563-6994: `mega_rmaskf` to the floppy's banner - the fault reporter, the #GP fixups, the hex/string helpers |
| **mega-d** | `mega.inc` 6995-9023: the native floppy (`mega_fd*`) |
| **mega-e** | `mega.inc` 9024-12523: memory above 1MB - the pool, `mx_tab`, `mega_lincopy`, the LDT allocator |
| **mega-f** | `mega.inc` 12524-15273: `mega_imghif` to the `SEG_FLAT32` banner - images and packages above 1MB, claims, regrow, the video arms |
| **mega-g** | `mega.inc` 15274-end (`SEG_FLAT32`/`SEG_CALL32`, the 386 code), `megados.inc`, `megapark.inc`, `megares.inc`, `megainit.inc` |

The hot paths are msp3 section 1's list. The 286 reset path runs on neither
QEMU nor Bochs: prove by reading and NAME the 86Box check.

### MODULES

| agent | owns |
|---|---|
| **m-ctrl** | CTRL.DRV: every `.modc`/`.modcb`/`.modu` hunk in any file (`ctrl.inc`, `cpbak.inc`, `driver.inc`, `desk.inc`, `desksc.inc`, `dock.inc`, `fdlg.inc`, `shutdown.inc`, `vidsel.inc`, `wm.inc`), `cpwlay.inc`, `pc1video.inc`. `.modu` grew 839 since the last pass (`cp_vx_mig`, the `cp_s_bk*` backup). The two-part file's settings core has 2 bytes left under seven sectors on kern_mega (SPEC.md 2.8.7) |
| **m-cpw** | CPWIDE.DRV (`.modv`/`.modvb`): `cpwide.inc`, `cpw_bak.inc`, `cpw_drv.inc`, `cpw_thm.inc`, `cpw_vid.inc`, `cpw_wal.inc`, `cpwkit.inc`, `cpwfmt.inc`. It grew 1,230 (`cpw_bak*`, `cpwb_*`: about 770 bytes of them strings) |
| **m-hiber** | HIBER.DRV (`.modh`/`.modhb`): `hiber.inc`'s module half, `hbstub.inc`, `hbstage.inc`, `hbmark.inc`, `driver.inc`'s `.modh` hunk. 7.9KB on kern_big, 11.4KB on kern_mega |
| **m-disk** | DISKOPS.DRV (`.modl`: `diskops.inc`, `compress.inc`, `diskmut.inc`), FORMAT.DRV (`.modf`: `diskw.inc`'s hunk, `ascw.inc`), FSCHECK.DRV (`.modfs` in `fsck.inc`), and kern_small's FDLG.DRV (`.modd`) and FILECP.DRV (`.modp`) |
| **m-desk** | DESK.DRV (`.modj`, `deskmod.inc`), DOCK.DRV (`.modk`, `dockmod.inc`), STIKMENU.DRV (`.modn`), WIN95.DRV (`.modw`, `winmod.inc`), EXTD.DRV (`.modx`, `extmod.inc`), WALL.DRV (`.modg`, `wallmod.inc`), KEYBOARD.DRV (`.modq`: `keyboard.inc`, `keyfont.inc`, `keyfont-data.inc`, `keymaps.inc`), SERIAL.DRV (`.mods`) |

For a module the judges are the unpacked image (`build/*.drv` through
`os88drv.image_unwrap`, or the `os88mod:` line `make` prints) and the PACKED
file; neither may grow, on any kernel that ships the module. An unpacked
saving that packs larger is refused (lz4 does that: measure). Say whether a
saving moved a claim's granule or fell into a pad. A module's RESIDENT
doors and thunks belong to the resident owner of the file; if a module-side
change could delete a resident byte, that is the best kind of CROSS-FILE.

## 3. The environment and the method

* **First command**: `cd /home/user/wt/<name> && git status` - you are on
  `ksp25-<name>`; if you are not, stop and say so. **Never edit or build in
  `/home/user/os8088`**: it is the coordinator's tree.
* **Scratch**: `/home/user/ksp25/scratch/<name>/` (yours alone). **Never
  `git stash`**: it is one stack for every worktree. `git show
  <base>:path`, `os88rdiff`, or a private `git worktree add` of the base
  under your scratch directory are the safe ways to compare.
* **Your worktree's `build/` is pre-seeded** with a complete build of the
  base (kern_big in `build/`, kern_small in `build/smallk/`, kern_emu in
  `build/emuk/`, kern_mega in `build/megak/`), every tracked file dated
  older, so your first `make` rebuilds only what the build number and your
  edits reach. If `make` starts rebuilding every package, stop and say so.
* **Many agents share 4 cores and 15 GB.** Iterate with
  `python3 tools/os88rdiff.py kernel <base> .` (per routine, every section
  including the module images; add `-D KERN_SMALL`, `-D KERN_BIG -D
  KERN_EMU` or `-D KERN_BIG -D KERN_MEGA` for the others; read its
  `relaxed` column and its parity verdicts after every edit) and
  `secs.py` - each assembles in seconds. Run full builds as `nice make -j1
  ...`, **one at a time in your tree**, only to gate a commit, and prefer
  three to six well-filled commits to twenty small ones: each gate is four
  kernels' builds.
* **The gate for each commit**: `nice make -j1` (it runs the fast tier and
  the doc gates), `nice make -j1 small`, `nice make -j1 emu`, `nice make
  -j1 mega` for every kernel the change reaches (all four for a shared
  file; a `mega-*` agent needs `mega` and `make` for the fast tier);
  `python3 tools/stkbalance.py` over the files you touched, base against
  tip, no new unbalanced path; `python3 tools/os88ovlchk.py` if code moved
  between sections; `python3 tools/checkdocs.py` after `git add`. **Never
  pipe a gate** (`$?` after a pipeline is the last stage's): redirect to a
  file and read it. SPEC.md moves with any kernel-internal contract you
  change, in the same commit - and a comment that describes what the code
  no longer does is fixed with it.
* **Equivalence**: "it assembled" is not equivalence. For every taken item
  the note says how it was proved: every caller read (name them), a unicorn
  or host harness against the base kernel's own bytes with a planted break
  (`pip show unicorn` - it is installed or `pip install unicorn`), an
  exhaustive small domain, or a listing diff. A reference walk misses
  fall-through entries: verify every moved entry by READING. There is no
  dead-routine gate: when you delete a routine or a datum, grep `kernel/
  drivers/ apps/ tests/ boot/ tools/ kerndos/` and say so.
* **Rows: agents run NO rows.** No soak row, no `test-full`, no row script
  by hand, no scratch emulator script that measures what a row measures
  (CLAUDE.md's Testing section). The coordinator runs the deduplicated
  union of every note's named rows ONCE after the last merge. **NAME the
  rows** covering each change (grep `tests/suite.py`; kern_mega's are
  `mega*` there, `mega-*` in `tests/megaport.txt` and `box-*` in
  `tests/box86port.txt`). A number that DECIDES a design is taken once by
  you and written in the note. **One boot to LOOK at a visible change is
  allowed** (at most one emulator of your own, killed by PID when done):
  MartyPC is built in the main tree, so run `ln -sfn
  /home/user/os8088/build/martypc build/martypc` in your worktree first.
* **Commits** end `(kernel size pass 25)` and then exactly these two
  trailer lines, whatever your own harness suggests:

      Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
      Claude-Session: https://claude.ai/code/session_01VGUqpma6XGJpjz4nfjrScE

  Never a model name anywhere else. Commit only your own paths. If
  `apps/wireball/art/wbfront.inc` shows as modified, `git checkout` it and
  never commit it.
* **Log** one line per milestone to `/home/user/ksp25/logs/<name>.log`:
  `[<name>] HH:MM STARTED|PROGRESS|BLOCKED|DONE|FAILED <text, with your
  running byte total per kernel>`. The coordinator reads these to report
  to the owner, so keep the latest line true.
* **Write your note AS YOU DECIDE** and commit it with each batch: a
  container restart has lost a pass's whole "not taken" list before.
  `docs/INDEX.md` is generated and counts tracked files only, so `git add`
  the note first, then `python3 tools/os88index.py`, then add and commit
  both. (The coordinator regenerates it after every merge, so a conflict
  there is not your problem.)

## 4. The note and the final message

`docs/plans/completed/ksp25/<name>.md`, in ksp14 section 4's shape:

* **BASE AND TIP**: `secs.py`'s table for every kernel you moved, and for
  a module its unpacked image and packed file per kernel.
* **TAKEN**: each item with where, what changed, its ASSEMBLED bytes per
  section per kernel, its cycles if it is on a hot or warm path, and how
  equivalence was proved.
* **REFUSED** (with the bytes it would have been and the reason) and
  **DEFERRED** (sound but not built: be generous, with estimated bytes
  labelled est.). The next pass starts from these.
* **WANTS THE OWNER**: functionality or speed-for-bytes trades, with both
  figures. **WANTS AN ABI BREAK**: with bytes and who it breaks.
* **CROSS-FILE**: what you saw in another agent's lines, with bytes. The
  second wave is briefed from these, so write them so that a stranger can
  act on them.
* **ROWS TO RUN** (named, not run) and the 86Box/Bochs checks a kern_mega
  change needs.
* **DEFECTS FOUND**: fixed or not, and how found.

**Your final message to the coordinator is ONE message**: the branch tip,
the delta per section on each kernel (and per module, unpacked and packed),
the WANTS THE OWNER and WANTS AN ABI BREAK items in a line each, the rows
the coordinator must run, the defects, and anything that blocked you. Do
not end your turn before DONE or FAILED is logged and the note is
committed.
