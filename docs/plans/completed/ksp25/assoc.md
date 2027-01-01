# Kernel size pass 25: assoc (associations, the Standard File dialog, Cut/Copy/Paste)

Branch `ksp25-assoc`, base `f04724c0a` (build 897). Owned: `kernel/assoc.inc`
(kern_big, kern_emu, kern_mega only: `OS88_ASSOC`), `kernel/fdlg.inc` outside
`.modd`/`.moddb`/`.modu`, `kernel/filecp.inc` outside `.modp`/`.modpb`.

**CHECKPOINT NOTE (the owner's instruction, 2027-01-01).** Written so that
another agent can take the area over cold. Every figure marked *assembled* is
`/home/user/ksp25/bin/secs.py --diff` or `tools/os88rdiff.py kernel f04724c0a
.`; everything else is labelled est.

**A STRUCTURAL FACT THE NEXT READER NEEDS FIRST.** `filecp.inc` and
`fdlg.inc` are ONE SOURCE FOR TWO SHAPES: every body line outside an
`%ifdef FCP_MOD` / `FDLG_MOD` arm assembles into `.cold` on kern_big,
kern_emu and kern_mega AND into `FILECP.DRV` / `FDLG.DRV` (`.modp` /
`.modd`) on kern_small, which is agent m-disk's. So an edit to a shared body
is an edit to m-disk's module too: it must shrink (or leave alone) the
kern_small image AND its packed file (`mods.py` after `make small`), and it
can collide textually with m-disk's branch. m-disk had not touched either
file when this note was written (its tree held edits to `compress.inc` and
`diskops.inc` only); it could not be reached by name to be told.

## LANDED (2027-01-01, landing agent land-a) - supersedes TAKEN / IN HAND

**Batch A (`assoc.inc`) is TAKEN as its table says**, with the one-line
`FERR_NODISK` pin in `filecp.inc`. Assembled (`secs.py`): **kern_big -154**,
**kern_emu -154**, **kern_mega -160**, kern_small 0, all `.cold`. Every hunk
was re-read, and the seven external callers in CONTRACTS re-read in
`disk.inc`, `loader.inc` and `ctrl.inc`: none holds a newly clobbered
register. Gates: the four makes (fast tier, hotpar; megaseg 3,387),
stkbalance 0 unbalanced, checkdocs. The unicorn harness (0 failures, planted
breaks 4,702) is the earlier agent's.

**Batch B (`filecp.inc`) is LANDED too** (the harness agent, in a commit of
its own): every row of table B below, as drafted. The assembly error was one
line's: `fcp_opend:`, a whole label inside `fcp_xfer`, took the locals of the
`.first` arm the batch moved below it, so that arm spells its names whole.
One item more: `fcp_claim`'s two volume switches are one body, `.span`, where a
switch is more than its bare call (idea 12: kern_mega and kern_small's image
-3, kern_mega's `fcp_run2` jump to `fcp_stop` short again -1).

| | `.cold` | FILECP.DRV image / packed |
|---|---:|---:|
| kern_big / kern_emu | **-50** | |
| kern_mega | **-59** | |
| kern_small | 0 | **-44 / -28** |

Proof: `fix-harness/t_filecp.py` stops every routine the engine calls OUT to,
logs it with its documented inputs and answers from a seeded generator -
success, each refusal, short reads, a purged list, redirected volumes, trees
past `FCP_MAXD` - with noise in whatever the callee may spend. 5,000 cases a
kernel, 50,000 calls out: the same calls with the same arguments in the same
order, and the same record and answer. It reaches every instruction of the
engine but `fcp_push.deep`'s three (unchanged) and, on kern_small,
`fcp_scan`'s whole-sector skip (unchanged). All eight planted breaks go red.
The three open claims: (1) `fcp_lnext`'s `.gone` leaves AL = 0, which is
`[fcp_lseg]`'s; (2) `.plain`'s way through `.wchk` skips only the pending test
the base repeated; (3) `fcp_srcclus` is the door's old two calls. What it does
not run is the disk layer under those calls: the rows do.

**DEFECT, fixed** (the harness's finding, its own commit): an EMPTY file
copied by Paste or by `OSAPI_FILE_COPY` was created TWO bytes long on kern_big,
kern_emu and kern_mega. `fcp_xfer`'s "0 bytes after the first chunk" test
loaded `FERR_IO` into AX before it asked `[fcp_made]`, and a FIRST chunk of 0
fell through it into `mov [fcp_flen], ax`. The count is stored first now
(`.cold` -2). `t_filecp.py --no-empty` leaves that one case out and is equal
against the base.

## BASE AND TIP

Base (assembled): kern_big `.cold` 37,461; kern_emu 37,325; kern_mega 50,162;
kern_small untouched by `assoc.inc`.

| state | kern_big `.cold` | kern_emu `.cold` | kern_mega `.cold` | kern_small |
|---|---:|---:|---:|---|
| `assoc.inc` batch (IN HAND, assembles, proved) | **-154** | **-154** | **-160** | 0 (not assembled there) |
| `filecp.inc` batch (IN HAND, NOT yet assembling on kern_mega) | est. -50 | est. -50 | est. -57 | FILECP.DRV image est. -40 |
| `fdlg.inc` (IDEAS only, nothing edited) | est. -8 | est. -8 | est. -8 | FDLG.DRV image est. -8 |

Every other section is byte-identical on every kernel. `.cold` is resident.
Hot parity: the `assoc.inc` batch shifts everything behind it in `.cold` by
an EVEN amount on kern_big (-154) and kern_mega (-160); `os88rdiff --hot`
with `t_hotpar`'s list: "all 23 hot routine(s) identical, at a shift that is
a multiple of 2" on kern_big.

## TAKEN

None committed at the checkpoint. See IN HAND; this section is rewritten when
the batches are gated.

## IN HAND (in the tree, uncommitted; saved as `/home/user/ksp25/handoff/assoc-wip.patch`)

### A. `kernel/assoc.inc` - assembles on all kernels, equivalence proved, NOT yet gated by `make`

Per routine (kern_big assembled sizes, base -> tip). All are `.cold`; none is
on a hot list. `DF = 0` (SPEC.md 1) is relied on by the new string ops, as
`assoc_padcpy`'s and `assoc_locate`'s `lodsb` already did; no existing `cld`
was removed (the owner's standing decline).

| routine | bytes | what |
|---|---:|---|
| `asc_inkck` | 14 -> 9 | `repe scasw` against AX = 0 through a banked DI instead of an OR loop; SI never moves. Stops at the first inked word (faster) |
| `assoc_glyph_take` | 17 -> 8 | frameless; falls into `assoc_stage8`; `jz assoc_stage.ret`. ZF contract unchanged; SI/DI kept on the blank arm only, which is the arm both callers go on from |
| `assoc_stage` | 10 -> 8 | `es lodsb` for `mov al,[es:si]` / `inc si` |
| `assoc_glyph_di` | 11 -> 9 | no `push ax` / `pop ax`: see CONTRACTS |
| `assoc_hint_here` | 19 -> 18 | index word through BX+SI, no `push bx / shl / pop bx`; a `clc` keeps its CF = 0. Clobbers SI now |
| `assoc_stem_of` | 14 -> 6 | falls into `assoc_padcpy`; no AX/CX bank (CX comes back 0, as `assoc_padcpy` always left it) |
| `assoc_padcpy` | 27 -> 22 | one loop: at a NUL or a dot SI steps back and a space is stored. +47 clocks a PAD byte (83 against 36), 70 us worst for a listed package's stem |
| `assoc_stem_app` | new, 3 | `call assoc_stem_of` falling into `assoc_app_di`: `assoc_note_app_x` and `asc_take_x` spelt the pair (-3 each) |
| `assoc_reduce` | 58 -> 40 | frameless (both ways in are tail positions); sentinel bit instead of a column counter; rows counted by `loop` so CH = 0 and `adc bh, ch`; `es lodsw`; `shl bh,1` on a 7Eh bias for the `cmp`. Byte-identical output, ~20% fewer clocks |
| `assoc_img_glyph` | 26 -> 23 | frameless; `sub si, LD_H_GLYPH` for the peeked pop; `jmp short assoc_reduce`; its `ret` is `assoc_app_of.ret` |
| `asc_gly_pair` | 31 -> 22 | frameless, moved in front of `assoc_reduce`, which it falls into |
| `assoc_note_app_x` | 87 -> 81 | `es lodsb` / `cbw` / `xchg cx, ax` for the declaration count; `assoc_stem_app` |
| `assoc_post_x` | 41 -> 40 | no `clc` after `fm_ncpy`: its last flag write is `or al, al` on every path (`fdlg_cpy`'s callers already rely on this) |
| `assoc_go` (+ `assoc_go0`, 2 / 5 on mega) | 36 -> 31 | no BX bank; `xchg bx, ax`; `dec ax / jnz` for `cmp ax, FERR_NODISK` (pinned = 1 by an `%error` in `filecp.inc`, since `diskw.inc` defines it after `assoc.inc`); `assoc_go0` is the `xor ax, ax` (+ `mov [dsk_ch], ax` on kern_mega) three callers spelt |
| `assoc_try_ix` | 6 -> 4 | `[assoc_clus+bx+di]`: both callers hold BX = DI = the slot |
| `assoc_tryfold` | 42 -> 29 | takes SI -> the folder name; `assoc_go0`; `xchg ax, bx` |
| `assoc_tryvol` | 45 -> 47 | passes `assoc_s_apps` / `assoc_s_games` in SI (+1 each); `assoc_go0` |
| `assoc_tryext` | 17 -> 14 | `assoc_go0`; `jc assoc_tryvol.out` |
| `assoc_run_x` | 264 -> 262 | `[assoc_pwin]` through AX (-2); `shr byte [assoc_argp], 1` to disarm (-1); `.nofile`'s once-bit tested and set by one `add byte [assoc_dead], 0x80 / jc` (-5); `assoc_ownex` written in (its body 16 bytes gone, +13 here, `xor bh, bh` for `cbw / mov bx, ax`) |
| `assoc_ownex` | 16 -> gone | see above |
| `osapi_assoc_set_x` | 84 -> 81 | `xor si, si` first, so the two header tests are `[es:si]` forms |
| `assoc_ext_new` | 29 -> 26 | no DI bank; `jmp dsk_ncopy` |
| `assoc_app_new` | 48 -> 34 | walks in DI; zaps the glyph at `[di + assoc_glyph - assoc_stem]`; no banks, no `assoc_glyph_di` |
| `asc_use_x` | 417 -> 389 | no 0xE5 test in the root walk (-5); sectors as `dec / shr / inc` (-2); `mov ax, [es:di]` at DI = 7 (-1); the count-fits-file check in DWORDS, leaving the merge its count in CX and its offset in AX (-12); `.mrow` banks DI once (-3); `[disk_drive]` through AL (-1); no `or dx, dx / jz` before `mem_free_x` (-4) |
| `asc_take_x` | 34 -> 31 | `assoc_stem_app` |

**Equivalence.** A unicorn harness (`/home/user/ksp25/scratch/assoc/uc/h.py`,
`t1.py`; base = the base kernel's own bytes, new = the tip's) runs both
builds' `assoc_reduce` (400 random planes, all 256 2x2 pattern pairs, and
against `reduce8()` itself), `assoc_stem_of` / `assoc_ext_of` (3,000 random
names over `AB.Z~` plus twelve edge names: stems, returned SI/DI/AX/CX/DX and
CF), `asc_inkck` (ZF, SI, and the registers it must keep), `assoc_img_glyph`
and `asc_gly_pair` (300 cases each: flag, blank/non-blank glyph and plane,
the whole glyph table compared), `assoc_app_new`, `assoc_ext_new` and
`assoc_hint_here` (400 table states: answers, CF, BX/DX, the whole of
`assoc_stem`..`assoc_drv` compared). **0 failures; planted breaks** (a 7Dh
bias in the reduce, a `_` pad, `repne` in the scan, the zap one byte off) gave
4,702. The sector rounding was checked for all 65,536 sizes and the dword
check for every (napp <= 90, next <= 64, sectors 1..16) in Python. The rest
(`assoc_go`, `assoc_try*`, `assoc_run_x`, `osapi_assoc_set_x`, `asc_use_x`'s
loops, `assoc_note_app_x`) by reading every caller; the register arguments
are in each routine's header in the source.

**CONTRACTS that changed and reach another agent's file** (each external
caller was read at the base and holds nothing in the newly clobbered
register; the coordinator should re-read these sites in the MERGED tree):

* `assoc_glyph_di` clobbers AX. `disk.inc` dsk_docpass (its comment says
  "AX..CX kept" - now BX, CX) and `ico_key_doc`.
* `assoc_stem_of` clobbers AL and CX (= 0). `disk.inc` `ico_key_of`,
  `loader.inc` `ld_pkg_byname`, `ctrl.inc` `cp_brw_done` (`.modu`).
* `assoc_hint_here` clobbers SI. `ctrl.inc` `cp_brw_done`.
* `assoc_app_get` clobbers CX, SI, DI when it creates a slot. `ctrl.inc`
  `cp_brw_done`.
* `assoc_post_x` relies on `fm_ncpy` (files.inc) leaving CF = 0.
* `assoc_go`'s test assumes `FERR_NODISK == 1` (pinned) and that `dsk_goto`
  reads no AH.

Left to do for A: the gate (`nice make -j1`, `emu`, `mega`; `small` is not
reached), `stkbalance` base against tip on `assoc.inc`, `checkdocs`, commit.

### B. `kernel/filecp.inc` - edited, kern_big/kern_small assemble state UNKNOWN, kern_mega did NOT assemble at the checkpoint

The edits (all in shared body lines unless said):

| routine | change | est. bytes (big / mega / small image) |
|---|---|---|
| `fcp_paste` | clipboard record through SI: `mov ah, [si]`, `mov [si], ch` twice | -6 / -6 / -4 |
| `fcp_lnext` (FM_MSEL, big/mega only) | `[fcp_lcnt]` read once into SI; `.gone` has its own `popf / pop es` instead of a second `or ax, ax / jz` | -3 / -3 / - |
| `fcp_claim` | `mov al, FCP_MINKB` (AX < 3, so AH = 0); `mov ah, FCP_MAXCH >> 8` over AX = 0 (pinned) | -2 / -2 / -2 |
| `fcp_step` | the subdirectory arm ends `jmp short .tjc` (the `.tree` arm's own `jc .fail` / `call fcp_push` / `jc .fail`), the plain arm ends `jmp short .wchk` (the walk's own `jc .fail` / pend test) | -16 / -16 / -16 |
| `fcp_file2` | `and word [fcp_pend], 0xFF00` clears pend and tests fcp_ovw (the byte after: already pinned) | -4 / -4 / -5 |
| `fcp_xfer` | `jc .jerr` at the top (a hop through the read's own `jc .err`: it had RELAXED to 5 bytes on big and mega); `.fin` + `.out` moved in front of `.first`, so the redirected arm's `jnc .fin` is short again (also relaxed); `inc byte [fcp_made]` | -7 / -7 / -1 |
| `fcp_door` | `call fcp_srcclus` for the `fcp_gosrc` + stat it spelt; the refusals fall into `.ans`, and `.ans` into `fcp_x5`, which moved to its foot (fcp_paste's `jmp fcp_x5` goes near: +1); on kern_mega `.busy` comes back into short reach of the busy test (it had relaxed) | -10 / -13 / -12 |
| `fcp_scan`, DSK_DSCAN arm (big/mega) | `SKIPF2` over `.ioerr`'s `mov al, FERR_IO` (AH = 0 out of dsk_goto) | -2 / -3 / - |
| `fcp_chi`, `fcp_push` (kern_mega) | `fcp_chi` answers CF = 0 on both arms, so fcp_push's `clc` goes | - / -1 / - |
| (pin) | `%if FERR_NODISK != 1` beside the FCPS_* equates, for assoc_go | 0 |

**State:** the patch applied cleanly; `secs.py` reported kern_mega "did not
measure" (nasm failed) and the big/mega error text had not been read when
the checkpoint arrived. First step for whoever continues: `python3
tools/os88rdiff.py kernel f04724c0a . --quiet` (and with `-D KERN_BIG -D
KERN_MEGA`, `-D KERN_SMALL`) to read nasm's error. Likely causes: a short
jump out of reach after the `.first` / `.fin` swap on kern_mega (`jmp short
.next` is written `short`), or `.jerr` / `.tjc` / `.wchk` reach.

**To prove before it is committed:** (1) all four kernels assemble and no
`relaxed` row appears in rdiff; (2) `make small` then `mods.py --diff`:
FILECP.DRV unpacked AND packed must not grow; (3) `fcp_lnext`'s `.gone` path
leaves AL = 0 (AX = `[fcp_lseg]` = 0) as the base did; (4) `fcp_step`'s
`.plain` -> `.wchk` -> `.next` skips only the `cmp byte [fcp_pend], 0 / je
.next` the base took with pend = 0; (5) `fcp_door`: `fcp_srcclus` is exactly
`fcp_gosrc / jc / mov si, fcp_name / FCPX dskw_stat_x`; (6) stkbalance on
`fcp_x5`'s new place (reached by `jmp` and by falling in).

### C. `kernel/fdlg.inc` - nothing edited

## IDEAS (priced or noticed, not built; est. unless said)

`assoc.inc` (big/emu/mega only):

1. **`assoc_ext_of`'s AX bank** (-2) and its DX as BX (-2): `lnk_is`
   (desksc.inc) promises "clobbers: SI, DI, flags" and calls it; all three
   `lnk_is` callers hold nothing in AX (assoc_run_x `.home`, loader.inc
   `.nodoc`, desksc.inc's autostart through `wm_cbd` - that last one was not
   read to the end). CROSS-FILE: needs lnk_is's header changed.
2. **`assoc_scan` / `assoc_find` / `assoc_app_of` banks** (CX, DX in
   assoc_find; BX, CX, DX in assoc_app_of = 10 bytes): only
   `assoc_note_app_x` needs DX (DH = header flags) across `assoc_app_di`,
   and only the sweep's two procs need CX/DX across `assoc_slot_of`. A
   stride passed in AH (`add bl, ah / adc bh, 0`) was priced at about -3;
   not built.
3. **`assoc_run_x`'s flush arm `jmp .out`** (3 bytes, near): no hub in
   reach (`.lnk` is 139 away). A re-layout of the routine might find -1.
4. **`assoc_run_x`: `mov byte [assoc_argp], 1` as `inc`** (-1): REFUSED, see
   below.
5. **`assoc_tryfold`'s `push si / pop si`** round `assoc_go0` (-2) if the
   name pointer rode in a register dsk_goto keeps on a redirected volume
   (BX/DX only; both are spoken for).
6. **`asc_stem_in` falling into `assoc_app_of`** for the seed's walk (about
   -2): the merge needs `assoc_app_get`, so one of the two sites grows by 2.
7. **`asc_use_x`**: two `mov dx, [asc_seg]` in `.srow` (4 bytes each) - if
   `ico_add` keeps DX the second is dead (disk.inc's contract, not read).
8. **`assoc_locate`**: `mov bx, di` at `.found` is needed only after the
   sweep (BX is still the slot from rungs 1 and 2 now that `assoc_try_ix`
   doubles nothing) - no bytes, just a note.
9. **`assoc.inc`'s `.text` tables** (stems 128, glyphs 128, ext 128, clus
   32, drv 16): zeros in progbits; a move to `.bss` is a section move (0).
   vsp1 k-disk DEFERRED 4 stands.

`filecp.inc` beyond batch B:

10. **`fcp_run2`'s error stubs and `fcp_step`'s three exits as one tail in
    front of `fcp_stop`** (`.ok` / `.ask` / `.fail` + `.seterr`: 20 bytes,
    could be 15-16) - needs `fcp_stop` right behind `fcp_step`, which puts
    `jnc short fcp_stop` (fcp_step + 0x23) out of reach; a re-layout of
    fcp_step's blocks might solve it. est. -4 on three kernels' copies.
11. **`fcp_srcdel` on kern_big/mega**: `FCPXJ dskw_delete_x` as a tail jump
    with `.out equ` a nearby `ret` (fcp_x5's): -1. Touches the FCP_MOD arm's
    lines.
12. **kern_mega `fcp_claim`**: the two `xor bx, bx / mov [dsk_ch], bx /
    call dsk_goto / jc .nodisk / call dskw_clbytes` runs (14 bytes each) as
    a helper: -3 on kern_mega and kern_small, +1 on kern_big - so only under
    `%ifdef OS88_FAT32` / FCP_MOD. With 2 bytes out of fcp_claim,
    `fcp_run2.seterr`'s `jmp fcp_stop` (E9, 129 away on kern_mega) may
    assemble short: -1 (check rdiff's `relaxed` column after batch B, which
    already takes 2 out of fcp_claim).
13. **`fcp_arm`**: `clc / jmp short .out / .none: mov byte [fcp_cbop], 0 /
    stc` - no shorter form found (priced four ways).
14. **`fcp_room`**: `mov word [dsk_fcgoal], 0xFFFF` (6) must keep CF - no
    shorter flag-free form.
15. **`fcp_xfer` `.next`**: the size/offset dword compare (19 bytes) - no
    shorter form without ES = DS.
16. **`fcpf_fcp_door`** (`call fcp_door / retf`, 4): fcp_door as its own far
    entry would need its own pops + `retf` (6) - loses to the fall-into-
    fcp_x5 layout by 1.
17. **`fcp_relink`'s three exits** (`.done` / `.half` / `.no`, 11 bytes): no
    SKIP form works (AX = 0 and CF differ in the wrong order).

`fdlg.inc` (shared bodies; nothing built):

18. **`fdlg_hidx`'s two banks** (`push di / pop di`, `push ax / pop ax`):
    -4. Every caller is in fdlg.inc: fdlg_open_x twice (AX dead after
    `mov [fdlg_rqsp], ax`; DI loaded next), fdlg_home_dir (documented
    "clobbers AX and BX"; fdlg_reap's two calls have DI dead: `.moved` is
    followed by `call fdlg_live`, which answers DI, and `.commit` by `mov
    di, si`). Header becomes "clobbers AX, DI". Safe by reading; not built.
19. **`fdlg_open_x`: one `fdlg_hidx` call instead of two** (-1): `xchg ax,
    si / call fdlg_hidx / or ax, ax / jz .setname / xchg ax, si`, the
    `.endp` loop walking DI instead of BX so BX keeps the row for `.seed`.
    With idea 18 fdlg_hidx clobbers AX, so the caller's SI must ride in
    another register (DX is free there) - re-price together.
20. **`fdlg_reap_x`**: `xor si, si / mov [fdlg_win], si / xchg si,
    [fdlg_blk]` for `xor ax, ax / mov [fdlg_win], ax / mov si, ax / xchg`
    (-1; AX is loaded before it is read).
21. **`fdlg_reap_x` `.commit`**: `mov si, fdlg_name / push si / call
    fdlg_cpy / pop si` for the second `mov si, fdlg_name` (-1).
22. **`fdlg_toebuf`'s tail**: `jmp short fdlg_tsel.out` for its three pops
    (-1): CF = 0 out of `sub al, cl` (FD_NAMEMAX - CL never borrows), and
    `fdlg_h_no` (`clc / ret`) stays for its other users.
23. **`fdlg_reap_x`'s last `jmp .unlk`** (near, -139): 11 bytes short of a
    short jump; ideas 20-21 give 2.

Total still in IDEAS, est.: assoc.inc about -10, filecp.inc about -9 beyond
batch B, fdlg.inc about -8; per kernel (fdlg/filecp ideas reach all of
big/emu/mega and the kern_small images).

## REFUSED

* **`mov byte [assoc_argp], 1` as `inc byte`** (-1): the byte is 0 there by
  construction, but the `mov` heals a stuck value and the `inc` does not (a
  stuck 1 would hand a stale document to the next program to ask).
  TECHNIQUES E "inc/dec byte flags ... refuse: a heal-on-next-store property".
  The disarm IS taken as `shr` (0 or 1 -> 0 either way).
* **`osapi_assoc_set_x`: marking the icons stale before taking the glyph**
  (-2, the `pushf` / `popf`): the base order (glyph, then stale mark) has no
  window in which another task can re-resolve with the old glyph; the other
  order has one.
* **`assoc_ext_take`: the XOR test for a fresh row too** (-2): a fresh row
  for slot 0 would skip `fmv_icostale_but`.
* **`asc_inkck` as a DI-based primitive** (callers wrap): two of three
  callers need the wrap, no gain.
* **`fcp_claim`'s two goto+clbytes runs as a helper on every kernel**: +1 on
  kern_big.
* **`fcp_relink` `.rlup` through `ss:`** (-4, no ES bank): `dsk_rd1_x` /
  `dsk_wr1_x` take ES:BX as the buffer.
* **fdlg_open_x's `.fail` / `fdlg_ref` re-layout**: every variant is +1 or
  relaxes the three refusals at the head.
* **assoc.inc's slot tables at 12/24, the defensive `cld`s, the dialog and
  the copy engine as modules**: the owner's standing declines; not looked at.

## READ / NOT READ

* **Read closely, every routine, with its callers:** all of `assoc.inc`; all
  of `filecp.inc`'s shared bodies and its kern_big arms; all of `fdlg.inc`'s
  shared bodies and its kern_big arms.
* **Read for contracts only:** `dsk_goto`, `dsk_ncopy`, `mem_free_x` /
  `mem_find_own` / `mem_next` / `mem_ishidx` / `mega_ishif`, `fm_ncpy`,
  `dsk_rd1_x`, `drv_fs_call`, `lnk_is` and its callers, the external call
  sites of every assoc routine (disk.inc, loader.inc, ctrl.inc, desksc.inc,
  ascw.inc).
* **NOT read closely:** kern_mega's FAT32 arms of `filecp.inc` beyond
  fcp_run2, fcp_push, fcp_scan, fcp_door and fcp_chi (fcp_relink's, fcp_room's,
  fcp_mkroot's, fcp_file1's, the four `fcp_go*` doors' kern_mega forms were
  only skimmed: msp3 shdiskw's DEFERRED list, `fcp_*`'s six `push [x+2] / pop
  [dsk_ch]` pairs est. -6, still stands); kern_mega's arms of `fdlg.inc`;
  kern_small's FCP_MOD / FDLG_MOD arms (m-disk's); `os88ui.inc` (nested in
  fdlg.inc, not this agent's; `apps/` is frozen anyway).

## WANTS THE OWNER

None so far. (Nothing user-visible changes; the one cycles-for-bytes trade
taken, `assoc_padcpy`'s pad, is 47 clocks a pad byte on a path that follows
an `int 13h`.)

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

* **desk (desksc.inc `lnk_is`)**: idea 1, -4 in assoc.inc once lnk_is's
  header says AX (and BX) are clobbered.
* **load (loader.inc `ld_pkg_byname`)**: `call assoc_stem_of / call
  assoc_app_di` is `call assoc_stem_app` (new in batch A): -3.
* **disk-a/disk-b (disk.inc)**: dsk_docpass's comment at its
  `call assoc_glyph_di` ("AX..CX kept") is stale once batch A merges.
* **m-disk**: batch B and ideas 18-22 shrink FILECP.DRV / FDLG.DRV through
  the shared bodies; the FCP_MOD / FDLG_MOD arms were not touched.
* **coordinator**: the CONTRACTS list above.

## ROWS TO RUN (named, not run)

Batch A (associations): `assocfind`, `assocopen`, `assocvol`, `assocsweep`,
`assocstale`, `assocglyph`, `assocpage`, `assocwake`, `assocflush`,
`instassoc`, `ascabsorb`, `dosglyph`, `megakclaim`, `hotpar`; kern_mega:
`mega-assocopen`, `mega-assocwake`, `mega-assocfind`, `mega-assocflush`,
`mega-assocvol`. Batch B (if it lands): `fcpapi`, `fcpcopy`, `fcpsmall`,
`fcproom`, `hddcp`, `fpgop`, `mega-fcpapi`, `mega-fcpcopy`, `fat32`,
`fat32big`, `small128`. fdlg ideas: `fdlggrey`, `fdlgsmall`, `fdlgdrop`,
`fdlgup`, `fdlgchoose`, `fdlgchsmall`, `mega-fdlgchoose`, `mega-fdlggrey`.

## DEFECTS FOUND (by reading; none fixed)

1. **`[assoc_dead]` bit 7 is two things on kern_big.** `assoc_go` keeps one
   bit a volume and `DVOL_MAX` is 8, so volume 7's bit is 0x80 - which
   `assoc_run_x`'s `.nofile` uses as "the rebuild has been tried once this
   run" (its comment still says "volumes are 0..5 there"). A volume 7 whose
   mount failed skips the rebuild; a rebuild marks volume 7 dead for the
   resweep. Needs a live eighth volume row that will not mount: rare. A fix
   is a second byte (or the once-bit kept in `[asc_wno]`'s neighbour):
   about +3. Not built - it changes behaviour and no row reaches it.
2. **`assoc_tryvol` / `assoc_tryfold` hold the app slot in DI across
   `assoc_go` -> `dsk_goto`**, whose redirected arm (`FSV_CHDIR`) lets the
   driver spend CX, SI and DI (SPEC.md 19.2.2). `cd_chdir` and `rd_chdir`
   bank them; `hf_chdir` (HTTPFS) banks BX and ES only, and fetches the
   index on its first call - though that first call is normally the framed
   `assoc_try`. Latent; pass 21 fixed the same shape one level up
   (`drv_cls_svc_x` in the sweep). A fix is `push di / pop di` in assoc_go
   (+2). Not built.
3. `assoc_back`'s header still says "Two callers, both in assoc_run_x"; it
   has four there and `lnk_open` (desksc.inc). Comment only.
