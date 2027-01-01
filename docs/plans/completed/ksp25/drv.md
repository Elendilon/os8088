# Kernel size pass 25: drv

The drv agent's record. Owns `kernel/driver.inc` outside its `.mod*`,
`.boot2` and `.boot3*` hunks, `kernel/snd.inc`, `kernel/clock.inc` and
`kernel/clockw.inc`. Branch `ksp25-drv`, cut from `f04724c0a` (build 897).

**What is actually this agent's, by section** (read off the listings, which
differ from the brief's row): `driver.inc`'s `.text` (data: the row table,
`drv_fptr`, the file names, `drv_blob_map`; code: `drv_pkg_call_x`,
`drv_pkg_disp`), its `.cold` (every routine from `drv_cls_fp_x` to the far
entries), its `.bss` and its two `.ovl` hunks (`drv_init_x`; `drv_sniff`
and `drvp_wr`); `snd.inc`'s `.text`, `.bss` and kern_mega `.mega` hunk;
`clock.inc`'s `.text` (`clk_tick` to `clk_put4`, `clk_mnames`, the `CK`
block), `.bss` and the one `.cold` cell `osapi_clk_get_x`. **NOT this
agent's**: `clockw.inc` is `.modu` throughout (m-ctrl's); `clock.inc`
lines 278-1923, the clock ladder, are `B3SECT` on kern_big (`.boot3`,
boot's) and `.ovl` on kern_small; `snd_init` is `.ovl` on kern_big and
`B3SECT` on kern_small (left to boot, CROSS-FILE 1); `drvvol.inc`, which
`driver.inc` `%include`s, is disk-b's.

Every figure below marked ASSEMBLED is `tools/os88rdiff.py kernel f04724c0a
.` per kernel and `/home/user/ksp25/bin/secs.py`. Estimates say est.

## LANDED (2027-01-01, landing agent land-a) - this section supersedes STATE

Every item of IN HAND below (1 to 21) is TAKEN as written; nothing was
reverted. Assembled (`secs.py`): **kern_big -95** (`.text` -34, `.cold` -61),
**kern_small -22** (`.text`), **kern_emu -95**, **kern_mega -95** (`.text`
-30, `.cold` -65, `.mega` 0); boot-once `.ovl` -77 / 0 / -76 / -77. SPEC.md
moved with it (34.7, the `snd_tick` paragraph, the two `drv_init` sentences,
20.11). Every hunk was re-read against the base by the landing agent.

Gates: `make` (fast tier, hotpar, clscf), `make small`, `make emu`, `make
mega` (megaseg 3,391 of 3,392), stkbalance 0 unbalanced, ovlchk clean,
checkdocs. The earlier unicorn harness (20,330 cases against the base
kernel's bytes, a planted break goes red) covers the register-level items.
No emulator row was run: ROWS TO RUN stands.

## STATE AT THE CHECKPOINT (2027-01-01)

**Nothing is committed yet but this note.** One batch is IN HAND: it
assembles on all four kernels and is NOT yet gated by `make` / `make small`
/ `make emu` / `make mega`, stkbalance or the fast tier. The whole of it is
saved as `/home/user/ksp25/handoff/drv-wip.patch` (`git apply` onto
`f04724c0a`; it touches `kernel/driver.inc`, `kernel/snd.inc`,
`kernel/clock.inc` only). SPEC.md has not been moved yet and must be before
the commit: section 34.7 (the `snd_live` rule), the `snd_tick` paragraph in
section 8 (near line 14837), the two sentences that say "`drv_init` zeroes
`drv_cfg`" (near lines 3462 and 91550), and 20.11's note on `drv_stamped`
(near line 51768).

Assembled with the batch in the tree (`os88rdiff`, every edit below in):

| kernel | `.text` | `.cold` | resident | `.ovl` (boot-once) |
|---|---:|---:|---:|---:|
| kern_big | -34 | -61 | **-95** | -77 |
| kern_emu | -34 | -61 | **-95** | -76 |
| kern_mega | -30 | -65 | **-95** (`.mega` 0) | -77 |
| kern_small | -22 | 0 | **-22** | 0 |

megaseg: kern_big's window shrinks 34 and kern_mega's 30, so the overhead
reads 3,391 of 3,392 on this branch alone (`snd_tick`'s gate stays on
kern_mega, IN HAND 13). Parity: `.text` shifts are even on every kernel at
`ui_task` (-8, clock.inc is in front of it) and at `os88_door`/`rd_tab`
(-34 / -34 / -30 / -22); `.cold`'s four pinned routines are all ahead of
`driver.inc`'s cold code and `osapi_clk_get_x` (which IS ahead of them) is
untouched.

## IN HAND (in the tree, in the patch, assembled, not gated)

`.cold`, kern_big / kern_emu / kern_mega unless said (kern_small has no
driver layer):

1. **`drv_cls_idx` leaves DI undefined on a refusal** (-5). `jnc .ret / xor
   di, di / stc` went: the routine ends `cmp di, DRVC_MAX / cmc / ret`.
   Proof by reading: its four callers (`drv_cls_fp_x`, `drv_cls_svc_x`,
   `drv_load_at`, `drv_release`) branch on CF before any read of DI; every
   caller of the two lookups is held to a `jc`/`jnc` by
   `tests/unit/t_clscf.py` (fast row `clscf`), and the `CLSCF:` sites pass
   a class that cannot be refused.
2. **`drv_pub_seg` walks `drv_fptr`'s segment halves in place** (29 -> 25,
   -4): `push cx / push di / mov di, drv_fptr+2 / mov cx, DRVC_MAX / cmp
   [di], bx / jne .next / or bx, bx / jnz .out / add di, DRV_FPSZ / loop`.
   Keeps every register as the KENT frame did; a BX of 0 still answers
   CF = 1 (the `or bx, bx`). Callers: `drv_task_x`, ctrl.inc's
   `modc_e_dlg` (through CPXC) - both `jc`.
3. **`drv_owns_seg_x` banks AX and BX only** (21 -> 18, -3): `push cx /
   push si / pop si` and the `jmp kretc_cx` went. `drv_row_ix_of` writes AL
   alone; `mem_owner_of_x` banks DX and SI, and `mem_find_own` / `mem_next`
   under it write SI alone (read, memory.inc, kern_mega's arm included).
4. **`osapi_drv_classk_x`** (55 -> 51, -4; kern_mega 60 -> 56): the row
   index counts DOWN (`mov dh, DRV_MAX-1` ... `dec dh / jns .row`, a sum
   has no order) and `mov ax, si` is `xchg ax, si` (SI is popped next).
5. **The driver-call cluster, re-ordered and re-shaped** (kern_big -21,
   kern_mega -25). Source order is now `drv_svc_call_x`, `drv_blk_call_x`
   (falls into) `drv_svc_none`, `drv_call_ent`/`drv_call` (falls into)
   `drv_stamped`, `drv_fs_call`, `drv_cp_call_x`, `drv_fs_seg`,
   `drv_fs_has`, then kern_mega's `drv_fs_hi` block.
   * `drv_call`'s own `.none` (`xor ax, ax / stc / ret`) is `drv_svc_none`
     (-4), reached short from `.stray` and `.row`.
   * **`drv_stamped` is entered by a JUMP**, the driver's segment on top of
     the stack and the caller's return under it: it reads the segment at
     `[bp+8]` and ends `pop bp / ret` where it was `ret 2` (-1). `drv_call`
     pushes the segment and FALLS IN (-4: its `call` and `ret`; an `%error`
     pins the adjacency); `drv_fs_call` ends `push word [drv_fscur] / jmp
     short drv_stamped` (-2); `drv_cp_call_x` ends `pop di / push ax / jmp
     short drv_stamped` (-2 with the move that brings it into short reach).
     Two bytes less stack under every driver call, four under a page call,
     and a `call`/`ret` pair faster.
     What changed against msp3/shmem's refusal ("the pushed segment sits
     under the return address by design"): the design. BP is the segment
     word's landing place and BP is every caller's to lose - READ at every
     site: blank.inc `ss_call` banks BP; ctrl.inc (4165, 4170, 5892, 9244,
     9259, 9275, 9395, 9409), hiber.inc (2448, 2474, 2538, 4986),
     vidext.inc (236-271), vmmouse.inc 329, xmem.inc 261 and `DRV_ATTACH`'s
     `%1_call` load `[bx+DRVR_ENT]` (or go through `drv_call_ent`) before
     each call; `drv_dlg_done_x` and `drv_cp_closed` end in the KENT
     ladder; every `drv_fs_call` site in disk.inc, diskw.inc and filecp.inc
     pops or reloads BP after (grepped: the nine lines after each call).
     `drv_cp_call_x` no longer restores the caller's DI after the page
     returns: its two callers (`drv_cp_closed`, which zeroes DI each pass,
     and ctrl.inc's `cp_drv_ev`, whose ladder restores its own) read none.
   * kern_mega: with `drv_fs_hi` moved below, `drv_fs_call`'s `jc
     drv_svc_none` is short again (-3) and its `jmp drv_fs_hi` short (-1).
   * `mov ds, [es:drv_fseg]` and `mov ds, [es:drv_blkseg]` lose the `es:`
     (-1 each, 2 clocks faster, `drv_svc_call_x` is on snd_tick's path and
     `drv_blk_call_x` on dsk_xfer's): DS is still the kernel's while the
     operand is read.
6. **`drv_cp_closed` ends `jmp kretc_es`** for `pop es / jmp kretc_bp` (-1).
7. **`osapi_drv_cfg_x`** (90 -> 86, -4): the blob index x 3 by `mov ah,
   DRV_BLOBE / mul ah / xchg ax, di` (-2; AX is reloaded off the stack
   after), and `mov [cp_wdirty], al` for `mov byte [cp_wdirty], 1` (-2: AL
   is the set verb, non-zero on that arm and 1 from every driver in the
   tree - grepped `drivers/` - and all three readers of the byte ask "is it
   0"; `tests/pc1refresh.py` asserts `== 1` after the PANEL's own set, not
   this one).
8. **`drv_row_ix_of`** (32 -> 24, -8): a BX of 0 is refused once in front
   (`cmp bx, 1 / jc .ret`) where every row was asked whether it was loaded;
   the walk goes from the last row down with the index in AL (`sub al, 1 /
   jnc`, whose borrow is the refusal's CF) and no CX. On a refusal AL is
   0FFh (or untouched for BX = 0) where it was DRV_MAX: READ every caller -
   `osapi_drv_cfg_x`, `drv_owns_seg_x`, kern_mega's `drv_release`,
   ctrl.inc `modc_e_dlg`, mega.inc 10937 and 13538 all `jc` first;
   `drv_task_x` uses AL unchecked, but only after `drv_pub_seg` passed, so
   a row exists, and 0F3h is no row's tag as 0E3h was not. Miss path (a
   package calling OSAPI_FILE_FIND pays two whole walks): ~18 clocks a row
   less. Hit path: a row r is found after (DRV_MAX-1-r) steps where it was
   r - at worst ~800 cycles more for row 0, on a settings read, a worker
   spawn or a driver's own file call.
9. **`drv_dlg_done_x`** (-4): the `or si, si / jz .out` on `[drv_dlg_seg]`
   went - the word is never 0 while `[drv_dlg_row]` is armed (`modc_e_dlg`
   stores a published driver's segment before it arms; `mem_rr_tab` only
   re-points it), and were it 0 an unloaded row would match and `drv_call`
   refuses that row itself.
10. **`drv_check`** (74 -> 71, -3): `cmp [es:si+DRV_H_IMG], bp` in place
    (-2) and `xchg ax, si / mov di, bp / lea ax, [bp+si]` (-1).
11. **`drv_task_x`** (-4): `or bx, bx / jz .fail` on the caller's ES went -
    both fences below it refuse a 0 (`drv_pub_seg`; `drv_owns_seg_x`'s two
    lookups, `mem_find_own` skipping free records).
12. **`drv_unload_x`** (-6): the `cmp word [bx+DRVR_SEG], 0 / je .out` in
    front of the `DRVR_ENT` test went - a row with no segment has no entry
    (`drv_check` is ENT's one writer, under a live SEG; `drv_release`
    clears the pair; grepped every store), and `.free`'s `drv_release`
    returns at once for it. Two extra prologues per unloaded row at
    shutdown.

`.text`:

13. **`snd_tick`'s `[snd_live]` gate is kern_mega's alone** (-7 on
    kern_big, kern_emu, kern_small; ~28 cycles a tick off IRQ0). Before
    `snd_init` the two words it reads are the load's zeros (`.bss` is zero
    when kmain runs: docs/KERNEL-MEMORY.md "The image"), no driver
    publishes until `drv_boot` (after `snd_init`), and `snd_tone_req` - the
    one writer of a non-zero `[snd_town_exp]` - still refuses until
    `[snd_live]` is set. kern_mega keeps it: kmain clears the byte across
    `mega_enter` with a driver already published (kernel.asm 5500).
14. **`snd_release_inst`'s gate** (-7, all four kernels): teardown is the
    UI task's, long after `snd_init`, never inside kern_mega's window.
15. **`osapi_snd_play`'s "4, not initialised" arm** (-8, big/emu/mega):
    `mov ax, 3 / cmp byte [snd_excl_ok], 0 / je .err`. A GRANT is a
    package's, from a UI callback; none runs before `snd_init`.
16. **`osapi_snd_stream`'s refusal** (-1; kern_mega -2): `cmp word
    [drv_svc+DSV_STREAM], 1 / jnc .have / mov ax, 4 / .ret: ret` - the
    compare's borrow IS the CF (flag difference on the refusal: ZF/SF are
    the compare-with-1's now; the slot publishes CF and AX) - and
    kern_mega's ring test ends `jc .ret`.
17. **`drv_pkg_call_x`** (kern_big 91 -> 88, kern_mega 99 -> 94): DS is the
    kernel's on entry from every way in (the two cells' stubs; the six
    kernel near callers in menu.inc, ui.inc, xmem.inc x2, fsx.inc x2 via
    `mega_tcall` - READ), so the `push ds ... pop ds` bank restored what
    the KDS after the driver's return had already loaded. kern_big drops
    the bank (-2); kern_mega keeps it and pops it where its five-byte KDS
    was (-4). And `[cs:di+drv_fptr+2]` loses the `cs:` (-1).
18. **`clk_tick`** (152 -> 148, -4, all four): the day/month carry walks BX
    on (`inc bx` twice) so six accesses lose their displacement; the
    adjacency is asserted beside the declarations. And `jcxz` goes past
    `.pend`'s `xor ah, ah` (`.pend0`): 0 bytes, ~8 cycles off seventeen
    passes in eighteen.
19. **`clk_put4` clobbers AX and tail-jumps `clk_put2`** (15 -> 11, -4, all
    four): callers `clk_fmt` (loads AH and AL afresh after) and CTRL.DRV's
    `clk_fld_str` (its own `pop ax` follows) - both READ.

`.ovl` (boot-once, kern_big / emu / mega):

20. **`drv_init_x` is a bare `retf`** (57 -> 1, -56). Everything it stored
    was zero over zero: `.bss` (`drv_nerr`, `drv_wcnt`, `drv_owner` to
    `drv_cfg`'s end) is zero at kmain, and every `drv_tab` row ships
    `DRVR_SEG`/`PARA`/`ENT` as 0 (listing). Nothing writes any of it before
    MARK 24 (grepped every `drv_cfg` writer: the `ovc_` macros run from
    `drv_boot_x`, after). The two `%error`s that held `drv_owner`..
    `drv_cfg` together "as drv_init's one run" went with it.
21. **`drv_sniff` / `drvp_wr`** (-21; kern_emu -20): `drvp_mask` (the
    mask-and-reset pair, falling into `drvp_wr`) for its two copies; the
    three `DRVR_WANT` stores are `inc byte` (each row ships 0 and this is
    the first writer); `drvp_wr` banks nothing and answers DX = 388h, so
    `drv_sniff`'s `mov dx` went. `SNDSNIFF=sb` still assembles (rdiff `-D
    SND_SNIFF_SB`).

**Left to do on the batch**: SPEC.md (above); `make`, `make small`, `make
emu`, `make mega` (megaseg should read 3,391); `python3 tools/stkbalance.py
kernel/kernel.asm kernel/*.inc` (0 unbalanced at the base; `drv_stamped`
keeps its `STKBALANCE-NET: -1` pragma); `python3 tools/os88ovlchk.py`;
`python3 tools/os88ladder.py --selfcheck`.

## IDEAS (not built; est. unless it says ASSEMBLED)

1. **`drv_pkg_disp`'s two arms share one `push ds`** (kern_big/emu `.text`
   -1, cycle-neutral): `push ds` first, then the `pushf / push ax / mov ax,
   ds / cmp / pop ax / jae .hma / popf / push word [cs:ld_fp] / retf`. HELD
   FOR PARITY: it would make kern_big's `.text` shift odd at `os88_door`,
   and it is a kern_big-only byte against megaseg's last one.
2. **`drv_fptr` as a segment-only table** (est. -24 data and about -12 code
   per big kernel). The offset halves are `PKG_DISP` for every heap driver
   and `DRV_HMA_ORG + PKG_DISP` for one in the HMA, which `drv_pkg_disp`
   already derives from the segment. Needs `drv_svc_call_x`'s and
   `drv_blk_call_x`'s far calls to go through `drv_pkg_disp` (cycles: see
   WANTS THE OWNER 1), and edits in disk.inc 4021 (`cmp bx, [di+2]`),
   memory.inc's `mem_rr_tab`, and `DRV_ATTACH`'s publish (`.modc`, boot).
   One owner across four files.
3. **`DRVR_TITLE` out of the resident rows** (est. -26 resident; about +40
   CTRL.DRV, +22 `.boot3`): the word is read by ctrl.inc (1817, 8333, 8521)
   and driver.inc 6317 (`.boot3`) only. A byte table beside each image's
   `DRV_TITLES`. The row must then stop being 16 bytes (or the freed word
   be reused): `drv_unload_x`'s tag is `row pointer - drv_tab`, and
   xm_row / ss_row / thmv_row share the shape.
4. **`drv_hi_ivt` with `pusha`/`popa`** (kern_mega `.cold` -6): protected
   mode only (its callers: `drv_hi` past `[mega_on]`, ctrl.inc 9432's PM
   arm, megainit.inc 662). Needs the depth stated against `mega_imghif`'s
   branch of `drv_hi_move` (M10); `drv_hi_move` itself is not a leaf.
5. **`drv_fs_hi`'s relaxed `jae .loop`** (kern_mega -3 if the loop body
   loses 23 bytes; rotating the loop was priced at +2).
6. **`drv_dlg_done_x`'s `.out: jmp kretc_bp` as `jmp short` to
   `drv_cp_closed`'s tail** (-1) if the two are made adjacent.
7. **`snd_unhook`'s `[snd_live]` test** (-7, all four): before `snd_init`
   it would clear 61h bits 0-1 where today it writes nothing. REFUSED as
   built-in behaviour unless nothing can reboot before MARK 26 - not proved.
8. **`osapi_snd_fm_x`'s staging loop** (9 bytes): `es lodsb` forms were
   priced at 0; a shared NUL-free copy helper might pay.
9. **`clk_fmt`** (120 bytes): three `mov byte [bx], ' ' / inc bx`; a DI/
   `stosb` form needs ES = DS at `clk_fmt`'s three callers (menu.inc x2,
   toast.inc) and changes `clk_put2`/`clk_put_mon`'s contract with
   CTRL.DRV's `clk_fld_str` (est. -10 resident, m-ctrl to follow).
10. **`osapi_drv_use_x`**: three `jmp short .out` arms; not re-shaped.
11. **`drv_load_at`'s two `mov bx, MEM_K_DRV`** with the row parked in DI:
    priced at -1 and refused on what `mem_claimp_hi_x` and `dskw_read_x`
    keep.
12. **`drv_release`'s slot clear** (`push di / call drv_cls_fp_x / and word
    [di+2], 0 / pop di`): three shapes priced, all 18 bytes. Clearing the
    OWNER before the segment would be -2 and changes what a worker sees in
    the window between them - not taken.

## REFUSED

* `drv_call.none` shared without the re-order: 143 bytes from `drv_svc_none`.
* `drv_cp_closed`'s class walk counted down (-3): the ORDER drivers hear
  DSV_CPCLOSE in would change.
* `snd_tone_req`'s `[snd_live]` gate: load-bearing - it is what keeps an
  expiry from being armed before `snd_init` (and a tone off a card across
  kern_mega's switch), which item 13 stands on.
* `clk_put_mon` as a word and a byte copy: 16 against 14.
* `clk_snapshot` as a string copy: needs ES = DS, and kern_dos shims it.
* `osapi_snd_stream`'s refusal through `osapi_snd_play.err`: same 5 bytes.
* `cp_wdirty` as `inc byte`: wraps after 256 sets.
* Earlier passes' refusals in these files stand (ksp23/drv.md, ksp21/hw.md,
  vsp1/k-core.md, msp3/shmem.md): `drv_load_row` = `mod_need`, the `.DRV`
  names as stem + suffix, `drv_pkg_disp`'s HMA arm by an `add`, `clk_fbuf`
  and `drv_dlg_name` into `cp_sbuf`, `drv_fs_hi` in a BP frame.

## WANTS THE OWNER

1. **`drv_blk_call_x` through `drv_pkg_disp`** instead of the staged far
   pointer: `.cold` -8 on kern_big/emu/mega, and memory.inc's `drv_blkfp` /
   `drv_blkseg` (4 bytes and their `mem_rr_lone` entry) go with it - against
   about +51 cycles on every driver-volume block call (hand count, 8088:
   189 -> 240 between the class lookup and the driver's entry; under 0.5%
   of one sector's PIO). It is on dsk_xfer's DVK_DRV arm, so not taken.

## WANTS AN ABI BREAK

None. `tools/abi.lock.json`, `apps/`, `drivers/` are untouched. Two
published cells answer a SUBSET of what they could: OSAPI_SND_PLAY never
answers AX = 4 on kern_big (it could only before `snd_init`), and
OSAPI_SND_STREAM's refusal leaves other arithmetic flags (CF and AX, the
published answer, are unchanged).

## CROSS-FILE

1. **boot: `snd_init`** (snd.inc 601-623; `.ovl` on kern_big, `.boot3` on
   kern_small) stores six zeros into `.bss` (31 bytes) and banks a CX it
   never writes (2): est. -33 boot-once on every kernel. `[snd_inst] =
   0FFFFh`, `[snd_town_inst] = 0FFh`, `[snd_61boot]` and `[snd_live]` stay.
2. **boot: `OVLCALL drv_init_x`** (kernel.asm 5148) calls a bare `retf`
   now (IN HAND 20): the call, `tests/ovlrefs.txt` line 68 and
   `tools/os88ladder.py`'s three `drv_init_x` entries (851, 1998, 2140) can
   go together; kern_small's stub label too.
3. **sched: sched.inc 2295's comment** says snd_tick is "gated on snd_live
   until snd_init" - true on kern_mega alone after IN HAND 13.
4. **core: kernel.asm 5500** (kern_mega's `xchg al, [snd_live]` across
   `mega_enter`) is what keeps `snd_tick`'s gate on kern_mega (7 bytes of
   `.text`, and megaseg's margin).
5. **m-ctrl: ctrl.inc 6924** `pop es / jmp kretm_bp` is `jmp kretm_es` if
   the module ladder has that rung (-1 CTRL.DRV).
6. **mem: `drv_blkfp`/`drv_blkseg`** - see WANTS THE OWNER 1.
7. **disk-b / the coordinator**: `drv_row_ix_of` and `drv_pub_seg` keep
   their contracts; `drv_call`, `drv_fs_call` and `drv_cp_call_x` now leave
   the driver's SEGMENT in BP (it was the proc's own BP) - a new caller
   that reads BP after one of them is wrong either way.

## READ / NOT READ

READ closely, source with comments and the assembled listing on kern_big,
plus kern_mega's arms: every `.cold` routine of driver.inc (`drv_cls_fp_x`
through `drvf_vx_call`), `drv_pkg_call_x`, `drv_pkg_disp`, both `.ovl`
hunks; all of snd.inc's `.text`; clock.inc's `.text` and `.cold`.

READ for structure only, no byte found or looked for: driver.inc lines
1-2040 (constants, `drv_blob_map`, the names, `drv_fptr`, `drv_tab` - data;
ideas 2 and 3 are what they hold); `drv_hi`, `drv_hi_move`, `drv_hi_ivt`
and `drv_fs_hi` (kern_mega `.cold`, 283 + ~150 bytes: worked by msp3 and
vsp1, idea 4 and 5 only); snd.inc's `.mega` hunk (`spk_gate0*`,
`snd_ringhif`: read once, nothing priced); `osapi_fsx_spk` and `spk_off`'s
kern_mega arms (one duplicate `mov ax, 1` priced at 0).

NOT READ: nothing in this agent's sections. Not this agent's and not read:
the `.boot3` halves of driver.inc and clock.inc, clockw.inc, every `.mod*`
hunk.

## ROWS TO RUN (named, not run)

| rows | what they reach |
|---|---|
| `drvcall`, `drvclaim`, `drvmem`, `drvmove`, `drvverb`, `drvovl`, `heapdrv`, `hmadrv`, `lzdrv`, `lzdrv-nohint`, `socktest`, `ethernet`, `ems`, `netcoexist` | `drv_call`/`drv_stamped`/`drv_cp_call_x`, `drv_check`, `drv_pkg_call_x`, `drv_cls_idx` (5, 10, 17, 1) |
| `hddcp`, `cpup`, `cppromise`, `cpnames`, `cpwide`, `hdauto`, `drvup`, `thm95` | a driver's page through `drv_cp_call_x`, `drv_cp_closed`'s tail, THMPAL's close (5, 6) |
| `rdxms`, `bigvol`, `httpmount`, `doscable`, any RAM-disk or NET.DRV file row | `drv_fs_call`'s tail into `drv_stamped` (5) |
| `lightpen`, `usbmouse`, `pc1mouse`, `sndmove`, `vesashut`, `megapmmouse` | `drv_task_x`, `drv_unload_x`, `drv_row_ix_of`'s tag (8, 11, 12) |
| `joystick`, `joycal`, `zipimg`, `zipfree`, `mpupin`, `regpin` | OSAPI_DRV_CFG's blob and `[cp_wdirty]` (7) |
| `tmselfsu`, `heapcheck`, any OSAPI_FILE_FIND listing row, `install`, `hdtake` | `drv_owns_seg_x` and `drv_row_ix_of` on the fence (3, 8) |
| `fdlgdrop`, the RAM disk's image dialog rows | `drv_dlg_done_x` (9) |
| `spkfx`, `vidspk`, `trkspk`, `isotronlive`, `ringmove-audio`, `ringmove-tracker`, `wireball`, `sndcheck`'s silence assertion, `bootsmoke`, `smallboot`, `small128` | `snd_tick`, `snd_release_inst`, the clip door, the stream refusal (13-16) |
| `dtfield`, `dtwrite`, `deskclock`, `t_mlen` | `clk_tick`'s carry, `clk_put4` (18, 19) |
| `bootfence`, `bootstatus`, `postboot`, `kzboot`, `sndsniff` knob in `buildmatrix` | `drv_init_x`, `drv_sniff` (20, 21) |
| kern_mega: `megapkg`, `megahuge`, `megapxhuge`, `megargw`, `mega-drvcall`, `mega-httpmount`, `mega-ethernet`, `mega-rdxms`, `megasndup`, `megatree`, `mega8088` | kern_mega's `drv_pkg_call_x` bank, `drv_fs_call`/`drv_fs_hi` order, the kept `snd_tick` gate |
| fast tier: `hotpar`, `clscf`, `stkbalance`, `ovlchk`, `megaseg` (via `make mega`) | all |

86Box / Bochs: nothing here is on the 286 reset path. `drv_pkg_call_x`'s
kern_mega arm wants one protected-mode driver call on Bochs (`mega-drvcall`).

## DEFECTS FOUND

None proved. Two fragilities, not changed:

* `drv_cp_closed` keeps its class counter in CL across each driver's
  DSV_CPCLOSE proc, and the SDK does not ask that proc to keep CX
  (`drivers/os88drv.inc` 351). Every in-tree proc read keeps it
  (`hd_tool_reap`, `joyui_close`, `rd_page_closed`, `hf_cp_close`,
  `eth_cp_close` down to its `os88_ent`); `hp_call`'s and `rd_page_call`'s
  sub-images were not followed. Drivers are trusted (CLAUDE.md), so no
  bank was added.
* `drv_unload_x` reads BX as the row after the driver's DETACH returns;
  vidext.inc and xmem.inc re-establish BX after a driver call and say why.
