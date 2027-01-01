# Kernel size pass 25: core

Agent `core` (RESIDENT). Owns `kernel/kernel.asm` outside its `.boot2` /
`.boot3*` sections, `kernel/ctrl.inc` and `kernel/hiber.inc` outside their
`.mod*` hunks. Branch `ksp25-core`, base `f04724c0a` (build 897).

Every figure is ASSEMBLED (`/home/user/ksp25/bin/secs.py --diff
/home/user/ksp25/base/secs.json`, and `tools/os88rdiff.py kernel f04724c0a .`
per routine) unless it says *est.*

## LANDED (2027-01-01, landing agent land-a) - supersedes IN HAND

Items 1 to 15 of TAKEN landed as written; IDEAS 1 (`KGO_PAIR`) was not
started and stays an idea. Assembled (`secs.py`): **kern_big -87** (`.text`
-30, `.cold` -57), **kern_small -27** (-12, -15), **kern_emu -87**,
**kern_mega -87** (-30, -57). Every hunk was re-read, `cpf_shutdown`'s one
caller (ui.inc, which reads no flag after it) and `mod_need`'s refusal exits
among them. By reading, not by harness: nothing here is a computation. Gates:
the four makes (fast tier, hotpar, megaseg), stkbalance 0 unbalanced, ovlchk,
checkdocs.

## BASE AND TIP

| kernel | `.text` | `.cold` | resident | everything else |
|---|---:|---:|---:|---|
| kern_big | 39,923 -> 39,893 (**-30**) | 37,461 -> 37,404 (**-57**) | 90,336 -> 90,249 (**-87**) | `.bss`, `.lowbss`, `.vga`, `.vgabuf`, `.ovl`, `.boot2`, `.boot3` 0 |
| kern_small | 28,835 -> 28,823 (**-12**) | 20,443 -> 20,428 (**-15**) | 54,941 -> 54,914 (**-27**) | 0 |
| kern_emu | 40,096 -> 40,066 (**-30**) | 37,325 -> 37,268 (**-57**) | 90,341 -> 90,254 (**-87**) | 0 |
| kern_mega | 45,328 -> 45,298 (**-30**) | 50,162 -> 50,105 (**-57**) | all-sections 129,818 -> 129,731 (**-87**) | `.mega` 0, `mres` 61,952 |

No module image changes in the TAKEN set (IN HAND item K would: see there).
megaseg's overhead is unchanged (kern_big and kern_mega `.text` move by the
same 30).

**Hot parity** (`os88rdiff --hot-file`, the union of `t_hotpar`'s two lists
plus `os88_door`, `rd_tab`, `api_x`, `api_far`, `task_yield`, `wm_pkgcall`,
`lz_decomp_x`; `--equ-ok '.*_SEG|.*_HOME|.*_RAM'`, because `.text` shrinking
moves COLD_SEG by a paragraph): kern_big all 31 identical at an even shift;
kern_small every routine it has identical at an even shift. The front of
`.text` (ahead of `gfx_blit4`) moves -18 on big/emu/mega and -6 on small;
the tail (past ctrl.inc's data) -30 / -12. kern_mega not yet run through
`--hot` (same -18 / -30 by the section arithmetic).

## TAKEN

Bytes are kern_big / kern_small / kern_mega (kern_emu = kern_big).

### ctrl.inc and hiber.inc, the resident `.cold` thunks

1. **A failed module load needs no branch round the dispatch** (`.cold`
   -16 / -10 / -16). `mod_need`'s every CF = 1 exit goes through
   `mod_disarm` or never armed a slot (read: `.badarm`, `.freefail`,
   `.fail`, the `.kept` re-adopt), so after a refusal the module's slots rest
   on `mod_gone` - `stc / retf`, every register kept - and the thunk's next
   `call far [slot]` IS the refusal the `jc` used to jump to: same CF, same
   registers, same flags. `cpf_cp_paint`, `cpf_cp_onclick`, `cpf_cp_tick`,
   `cpf_cp_flush_close`, `cpf_shutdown` (its `cp_unpin` after a refusal is a
   `cp_live` that finds no panel and a `mod_drop` of a row that holds
   nothing: a no-op) and kern_big's `cp_open_x`; `hbf_paint`, `hbf_onclick`.
   Cost: one far call + `retf` on a path that has just failed a floppy read.
   EXTCALL's and `cpf_cp_onkey`'s precedent (kernel size pass 14).
2. **`hbf_onup` without `mod_live`** (-9 big/emu/mega): `call far
   [HBFP+HBE_ONUP*4] / jmp short hbf_dropck`, `cpf_cp_onup`'s shape. With no
   image the slot is `mod_gone`; the `hbf_dropck` behind it then drops only
   when `[hb_mode]` is GONE, which is an image already dropped - `mod_drop`
   on a row that holds nothing (or a kept one: "a second drop re-writes the
   same tag"). The release dispatch (`ui.inc` `.mup_pkg` -> `ui_bill` ->
   `gfx_unlock`) reads no flag. `hbm_onup` reads no BX in (the old thunk
   handed it `mod_live`'s row pointer).
3. **`hbf_onkey` keeps its load and loses the `jc`** (-2): as item 1, then
   the harmless `hbf_dropck`.
4. **The Hibernate kind has no KD_INIT** (`.text` -6, `.cold` -10,
   big/emu/mega): `hb_kinit equ 0` (`cp_kinit`'s precedent). The chain
   `hb_kinit` -> `hbf_kinit` -> HBE_KINIT -> `hbm_kinit` did one thing,
   `mov byte [hb_down], 0`, and `hbm_open` - the ONLY launcher of KIND_HIBER
   (grep: hiber.inc 1508/1795, instance.inc's close hook) - does that store
   itself on the line before its `KDOOR app_launch` whenever a window is to
   be made; when one is already up `app_launch` fronts it and calls no
   KD_INIT (read: `.counted` -> `inst_restore`). The module's entry is left
   (CROSS-FILE 1).
5. **`hbf_need` jumps into `cpf_need`'s tail** (-3): `push ax / mov al,
   MOD_HIBER / jmp short cpf_need.go`, defined in ctrl.inc beside it.
6. **`hbf_nodisk` IS `cp_open_need`'s tail** (-6 big/emu/mega, -3 small):
   `cp_open_need: call cpf_need / jnc cpf_need.ret` falls into the toast
   with CF = 1; `toast_say` keeps the flags (its contract: "all registers
   AND the flags preserved") and `kretc_cx` pops, so no `stc` and no `ret`
   of its own. kern_small's inline copy takes the ladder. `mov cx, bx` for
   `mov cx, CP_NOPEN`: CX is only toast_say's bound and the table's address
   is above the index 1 (-1 of the figure). hbf_nodisk's other callers
   (`hbf_perform.toast`, desksc.inc:482 `jmp`, stikmenu.inc:84 `call`) see
   the same contract: AX/BX/CX banked, flags kept.
7. **`cp_tick_due_x` reads the window through DI** (-2 every kernel): DI is
   banked and was the record, BX is no longer touched, so its push/pop went.
   Once a second from `ui_task`; two stack ops faster. (`inst_find_kind`:
   "out DI, clobbers nothing else".)
8. **`cp_drv_gone_x`: the `sub` is the compare** (-2 big/emu/mega): `sub al,
   CP_ITEMS / jb .out` for `cmp / jb / sub`; AL is popped at `.out`.
9. **`drv_suspend_x` ends in `hbf_perform`'s tail** (-7 big/emu/mega):
   `call hbf_need / jnc hbf_perform.go / retf`; `hbf_perform.go` is `call
   far [PERFORM] / call hbf_dropck / clc / retf`. The `clc` (+1, counted) is
   the suspend's CF = 0; hbf_perform's other callers (`ui.inc:113`, then
   `jmp .keys`; `hb_spend`, then a `cmp`) read no flag. A refused suspend
   returns hbf_need's CF = 1 as it is.

### kernel.asm

10. **The head's seven hole bytes and the table's parity `nop` hold data**
    (`.text` -8 every kernel). 0060:0003 (under `jmp kmain`) is
    `[cp_lfull]`; 0x06 is `osapi_seed`; 0x08..0x0B is `spl_ifp:spl_ifseg`
    (IRQ0's blob far pointer); the `nop` after `osapi_table_end` is
    `[cp_tfull]`. Each is reached by label only (grep kernel/, tests/,
    tools/: no reader names an offset; boot.asm and boot2.asm write 0x04 and
    0x0C alone; `os88rom.py` reads data labels off the source and the map,
    and 0x04..0x0B was already one data span to it). `cp_lfull`/`cp_tfull`
    are CTRL.DRV's two transient draw flags, byte-accessed, read by no test.
    The `times` lines stay as zero-length guards. The words come out of the
    front of `.text` (-6, even) and the two bytes out of ctrl.inc's block
    (-2, even), so nothing hot moves by an odd amount.
11. **`cp_opentab`'s entry 0 is `dbg_reg`'s terminator** (-2 every kernel):
    toast_say never reads index 0, so the table is `dw 0` (the registry's
    own end-of-list word) and `dw cp_s_noload` after it. Written that way
    and not as `label - 2` because `tests/unit/t_toast.py` follows BX to a
    table LABEL and fails on an offset expression or an `equ` (both tried).
12. **`api_copyname`'s NUL from CH** (-1 every kernel): `mov [es:di-1], ch`
    after the `loop` ran out (CX = 0).
13. **`osapi_rand` multiplies by the memory word** (-1 every kernel): `mov
    ax, 25173 / mul word [osapi_seed]`. Same product; 12 + ~137 clocks
    against 12 + 12 + ~125 (max(clocks, 4 x bytes)): neutral.
14. **`api_file_write_sys` stages its refusal ahead of the branch** (-3
    big/emu/mega): `mov ax, FERR_PROT / jc api_ff_go.tail`. `mov` and `pop`
    write no flag, so the fence's CF = 1 is the cell's; AX is not an input
    of the write (`dskw_write_x` begins `mov ax, dskw_wbody`).
15. **OSAPI_VOL_STAT, OSAPI_FILE_PATH and OSAPI_FILE_DFREE share one
    `inst_vol_enter` and `api_seg`'s far frame** (-9 big/emu/mega): each is
    reached by the rare door alone (listing census: 0 near calls, 0 jumps),
    where BP is the entry's own address, so `mov bp, <cold body>` and a
    short jump. `api_seg` itself still falls into the frame: not an
    instruction of OSAPI_SEG's path moved (it is an FSXF_RATE hook's on
    kern_mega). Cost ~100 clocks (a `jmp short` or two, api_far's pushes)
    on three cells that walk a FAT or a directory chain. kern_small keeps
    FILE_DFREE's nine bytes (the shared form is -1 there: an odd byte ahead
    of its hot routines - IDEAS 3).

Sum: big `.text` 8 + 2 + 1 + 1 + 3 + 9 + 6 = 30, `.cold` 16 + 9 + 2 + 10 +
3 + 6 + 2 + 2 + 7 = 57. small `.text` 8 + 2 + 1 + 1 = 12, `.cold` 10 + 3 +
2 = 15.

## IN HAND (at the checkpoint)

Everything in TAKEN is in the tree, assembles on all four kernels, passes
`t_toast`, `os88ovlchk`, `stkbalance` (0 unbalanced, base and tip) and the
hot-parity check above, and is saved as
`/home/user/ksp25/handoff/core-wip.patch` (877 lines, against `f04724c0a`).
What is left before it is committed: the four `make` gates. Nothing else is
half-edited.

**Item K, not started in the tree** - `KGO_PAIR` (kernel.asm 6391-6432),
designed and hand-verified, not assembled: see IDEAS 1.

## IDEAS (priced or noticed, not built)

1. **`KGO_PAIR` in 42 bytes for 52** (est. -10 per expansion: CTRL.DRV
   `cp`, CPWIDE.DRV `cpw`, HIBER.DRV `hbg`, WALL.DRV `wl`, `.boot3` `b3`,
   kern_small's `.boot3` `bvw`). Module images and boot-once bytes, no
   resident byte. The frame wanted at the RETF is (top) target, seg, kretf,
   ret+2, CS. Heads: `push bx / push bp / <push seg> / mov bx, <kretf>`
   (cgo: `push word [api_coldseg]`, `cold_kretf`, then `jmp short %%t`; kgo:
   PUSH_KCODE, `cw_kretf`). Shared tail, entered with stack (top) seg, bp0,
   bx0, ret and BX = kretf:

       mov bp, sp
       xchg bx, [bp+2]      ; kretf in place, BX = bp0
       xchg bx, [bp+6]      ; bp0 parked in the ret slot, BX = ret
       push word [cs:bx]    ; the target
       lea bx, [bx+2]
       xchg bx, [bp+4]      ; ret+2 in place, BX = bx0 (restored)
       push word [bp+6]     ; bp0 to the top
       mov [bp+6], cs       ; the far return's CS
       pop bp
       retf

   No flag written (mov, lea, push, pop, xchg), every register kept, all
   writes at or above SP, peak stack 10 bytes against 12, four instructions
   fewer a hop. To check: assemble; `os88ovlchk` (the label lines keep
   `ovlchk: builds its own far frame`; the `B3 hand-down` comments in
   boot3.inc/driver.inc/desk.inc quote `mov [bp+10], cs`, now `[bp+6]` -
   stale text in boot's files); `stkbalance` (the heads carry the
   STKBALANCE-OK pragma today); `t_cswrite` (kern_mega: `push word [cs:bx]`
   is a read); non-ROM_ADOPT kernels (kern_mega) push `[api_coldseg]` where
   they stored the COLD_SEG immediate - DS is the kernel's at every site;
   PACKED sizes of the four `.drv` files must not grow (`mods.py`); one boot
   that opens the Control Panel and clicks a page control. The same tail
   fits the hand-written hops: `exk_go` (extmod.inc), `fdt_go`/`fdx_go`
   (fdlg.inc), `fcpx_go` (filecp.inc), `cpc_kgo` (driver.inc), dockmod's
   `dkk_*` (CROSS-FILE 7).
2. **kern_mega's two parity pads as data** (est. -2 `.text`, kern_mega):
   `k_kcode`'s `db 0` and the `db 0` after kmain's `jmp ui_task` can each
   hold a ctrl.inc byte cell, as item 10 did with the `nop` - `cp_snd_err`
   and `cp_probe` are byte-accessed, init 0, read by no test (grepped).
   ctrl.inc's definitions then go under `%ifndef KERN_MEGA`. Lowers
   megaseg's overhead by 2. Check: `os88rdiff -D KERN_BIG -D KERN_MEGA
   --hot`.
3. **kern_small: OSAPI_FILE_DFREE through `api_seg.far`** (est. -1): `mov
   bp, dwf_dskw_dfree / call inst_vol_enter / jmp short api_seg.far`, 8 for
   9. Needs an odd partner ahead of kern_small's `gfx_blit4`.
4. **`cp_tick_due_x`'s AX bank** (est. -2 every kernel): `ui_task`'s
   `.clock` reads BL, not AX, after `call COLD_SEG:cpf_cp_tick_due`
   (ui.inc:1195), and `cpf_cp_tick`'s path reaches CTRL.DRV's tick, which
   takes no register (`cpf_need`'s own comment). ksp17/ui.md refused it
   because nothing STATES the module's tick reads none; left for the same
   reason and because ui.inc is another agent's this pass.
5. **`hbf_onkey` with no load at all** (est. -3 big/emu/mega):
   `cpf_cp_onkey`'s shape. The image is pinned from `hbf_open` to the GONE
   drop (every `mod_drop(MOD_HIBER)` is `hbf_dropck`'s, which drops only on
   GONE), so the load is dead in practice - but it turns "load and handle"
   into "drop the key" in a state the code defends against elsewhere
   (`hbf_paint` keeps its load). Owner's call if wanted.
6. **The Hibernate module's KINIT entry** (est. `.bss` -4 resident, HIBER.DRV
   image -12): see CROSS-FILE 1 - HBE_KINIT / HB_NENT are in my lines, the
   entry table and `hbm_kinit` in m-hiber's.
7. **The yield cell's trailing `nop` and kern_small's two do-nothing cells
   as data** (est. -1 big/small, -11 more on kern_small): the cell at 0x0086
   is `... retf / nop`; kern_small's 0x01AF (`nop x4 / retf`) and 0x0214
   (`nop x7 / retf`) could be `retf` + 4 and 7 bytes of data, faster for the
   caller too. Needs `tools/os88cells.py`'s decode (`YSLOT` wants `CB 90`,
   `NOP` cells are sized by counting 90s) to take a length ledger - that
   tool writes the SDK's address map, so it is WANTS THE OWNER. NOT on
   kern_mega: its real-mode FSX bracket rewrites the whole table
   (`fsx_rdownf`), so the 92 dead bytes of its 46 SLOT cells cannot hold
   data.
8. **`hb_pick_x`'s loop without its `stc`** (est. -1): count in BH (`inc bx
   / dec bh / jnz`: INC/DEC keep hb_pick1's CF = 1). Needs
   `dsk_vol_slot_x` proved to ignore BH (disk-b's routine, may change this
   pass).
9. **`CSDO_SDOOR`'s swap** (est. -2, CTRL.DRV on kern_mega): `push bp / mov
   bp, sp / push word [bp+2] / mov [bp+2], ds / mov bp, [bp] / call
   KERNEL_SEG:mega_dsimg / ret 2` - 20 bytes for 22. Check stkbalance's
   pragma at `csd_modc`.
10. **kmain's tail into `.boot3`** (est. -30 `.text` every kernel):
    `wm_paint_all`, the boot timer's stop, `cursor_show` and `[mou_hpt]`
    could run from `kmain_o`'s foot, BEFORE `mem_unblob_x` (which compacts
    claims down over `.boot3`, so nothing can run there after it). It
    changes the boot's ORDER - first frame before the compaction, boot_ticks
    then excludes it - so it is boot's and the owner's (WANTS THE OWNER 2).
11. **`wm_chrome_relit`** (-1): `cmp / je <a ret> / call far / ret`; +12
    clocks on every title draw for one byte. Not taken (REFUSED 3).
12. Not looked at closely yet: `osapi_font_glyphs`, `osapi_file_goto*`,
    `osapi_video`, `api_nb`, `api_fdlg_open`, `api_file_rename` (read, no
    saving found); the kern_mega-only macros at kernel.asm 414-920
    (`MEGA_CSELTOP`, `DSKW_LD`, `MEGA_ISHI`, `KSEG`: read once, not priced);
    kernel.asm 920-2400 (constants, the ladder and the guards: NOT READ).

## REFUSED

1. **The rare door** (`os88_door`, 120 bytes): read whole. Merging `.xtail`
   into `.tail` (-3) costs a taken jump on one kind; sharing RX's and RCX's
   nine-byte head needs a flag-free dispatch after the `popf`; the published
   block first (to drop `add bl, rd_p`) adds a compare to every kind. Each
   is slower, and the brief holds the door cycle-neutral.
2. **`ct_` trampolines and `cw_` shims, recounted off the listing** (calls
   and jumps by target address, all three kernels): none pays. kern_small's
   `ct_cw_gfx_xor_fill` (1 call + 1 tail jump) is -1 only with desk.inc's
   tail edited. `cw_wm_pkgcall` LOOKS unreferenced to a grep - its one site
   is fdlg.inc's `FDKT wm_pkgcall`, which builds the name with `cw_ %+ %1`.
   Every private `rd_tab` entry has at least one KDOOR site on each kernel,
   and no KDOOR site assembles into `.text`.
3. **`wm_chrome_relit`'s layout** (-1, +12 clocks a title draw), **`api_seg`
   as a tail** (ksp21's refusal stands), **`kent_di` without its three `ss:`
   prefixes** (every rewrite tried is 19 to 21 bytes), **`osapi_img_name`'s
   `.no`** (walk down for a natural CF: the same 16 bytes), **`api_gfx_save`
   / `_rest` merged** (the shared `clc / ret` is the two bytes a jump is).
4. **`cp_opentab - 2` at the site, or as an `equ`**: `t_toast` cannot follow
   either (TAKEN 11 is the shape it can).
5. **The hibernate transport block (`hb_unit`..`hb_base`, 12 `.bss`) into
   `.modhb`**: every reader is module code, but each `[hb_x]` becomes a
   `[cs:]`/CSDO operand, ~+30 image bytes for -12 resident: the sum grows.
6. **A shared gate for the four resident SPLCALL sites** (19 bytes each:
   disk.inc, mouse.inc x2, splash.inc): other owners' files, three sections,
   and dsk_xfer's is per sector.

## WANTS THE OWNER

1. **Data inside the published table's dead bytes** (IDEAS 7): -1 on
   kern_big, -12 on kern_small, and the two kern_small cells return sooner;
   the price is a length ledger in `tools/os88cells.py`, the tool that
   writes the SDK's address map.
2. **kmain's tail before `mem_unblob`** (IDEAS 10): about -30 resident on
   every kernel; the first desktop frame is then drawn before the heap is
   compacted (earlier picture, and `OSAPI_BOOT_TICKS` stops counting the
   compaction).
3. **`hbf_onkey` with no load** (IDEAS 5): -3, for a key dropped instead of
   a module re-read in a state that cannot arise today.

## WANTS AN ABI BREAK

None. `tools/abi.lock.json`, `apps/os88api.inc`, every cell's address,
length and register contract are untouched.

## CROSS-FILE

1. **m-hiber - HIBER.DRV's KINIT entry is dead** (TAKEN 4): delete
   `modh_e_kinit`, its table word and `hbm_kinit` (image -12), then
   `HBE_PERFORM 4`, `HBE_OPEN 5`, `HB_NENT 6` in hiber.inc's head (my
   lines): HBFP's slot block -4 `.bss`.
2. **sched (instance.inc:1839)**: `call mem_free_rec` is the ONE near caller
   of kernel.asm's six-byte `.text` thunk; `call COLD_SEG:mem_free_rec_x`
   there (+2) and the thunk goes (-6): -4 `.text`, and a near call + ret
   faster.
3. **sched / files-a - KD_INIT dispatched cold**: `fm_kinit` is a six-byte
   `.text` thunk only because `inst_launch` calls KD_INIT near in KERNEL_SEG.
   `push bp / mov bp, ax / call COLD_SEG:wm_cbd / pop bp` at instance.inc's
   one site (+5) with `fm_kinit_x` ending in a near `ret`: est. -1 every
   kernel (it was -7 with hb_kinit, which TAKEN 4 already took).
4. **m-desk (extmod.inc 2040, 2054) + vga**: `EXK gfx_blit1` x2 ->
   `call COLD_SEG:gbz_gfx_blit1` (same 5 bytes, as stikmenu.inc and
   winmod.inc already do). kernel.asm's `gfx_blit1` thunk then has one user,
   its own SLOT cell, which can be an `OSAPI_FJCELL` to a `.cold` entry
   `call gfx_blit1_x / pop ds / retf` (5): `.text` -6, `.cold` +5, and
   OSAPI_GFX_BLIT1 loses a near call, a `ret` and a far return (~100 clocks
   a blit). `t_api_abi`'s shape ledger for 0x0182 moves with it.
5. **ui (ui.inc:1195)**: see IDEAS 4 - `cp_tick_due_x` keeps AX only for
   this site, which does not read it.
6. **desk (desk.inc:1585, 1754)**: on kern_small `ct_cw_gfx_xor_fill` has
   one call site and one tail jump (listing census); with that tail written
   `call KERNEL_SEG:cw_gfx_xor_fill / ret` there (+3) and the call made far
   (+2) the six-byte trampoline goes: -1 kern_small `.cold`.
7. **m-desk, assoc, drv, m-disk - the hop devices**: `exk_go`, `fdt_go` /
   `fdx_go`, `fcpx_go`, `cpc_kgo`, `dkk_*` build KGO_PAIR's frame by hand;
   IDEAS 1's 25-byte tail (or the macro itself) is about -10 each.
8. **boot - stale comment text if IDEAS 1 lands**: the `ovlchk: B3
   hand-down` lines at boot3.inc:242, driver.inc:6438 and desk.inc:665
   quote `mov [bp+10], cs`.
9. **disk-b**: `hb_pick_x` would lose a byte if `dsk_vol_slot_x` promised to
   ignore BH (IDEAS 8).

## READ / NOT READ

READ closely: ctrl.inc 1-1087 (the resident data), 1916-2004 and
10007-10238 (all of its resident `.cold`); hiber.inc 1-935 (all of its
resident half; `hb_probe_x` is `.boot3`, boot's); kernel.asm 2400-4720
(sections, the head, the table, api stubs, macros), 5369-6434 (kmain's
resident part, the osapi helpers, KGO_PAIR), 6699-6770 (MODFP), 7115-9160
(shims, rd_tab, the door, trampolines, thunks, the ladders, kbld, the size
guards), 9165-9420. kernel.asm 400-920 (KDS.. MEGA_PCALL macros) read once.

NOT READ: kernel.asm 1-400 and 920-2400 (constants, the memory ladder, KHP
block, guards), 6776-7113 (BOOTMARK's blocks: knob-only), 9420-10349
(module tails and the module map: m-*'s). ctrl.inc and hiber.inc `.mod*`
hunks (not mine). keymaps.inc (all `.modq`: nothing resident).

## ROWS TO RUN (named, not run)

- the Control Panel's thunks (TAKEN 1, 6, 7, 8): `cpup`, `cpcost`,
  `cppromise`, `cpwide`, `cpnames`, `cplistrow`, `dtfield`, `deskclock`
  (the once-a-second gate), `shutdown` (cpf_shutdown, and its refusal leg),
  `cfgtrip`, `kbdsettings`, `drvup`, `hdauto`; kern_small: `smallboot`,
  `small128`, `fdlgsmall` and any Control Panel row run there;
- a refused load (TAKEN 1, 6): `modcache`, `moddrop`, `shutdown`, `stiknodesk`
  / any row that pulls the system disk (`Needs Sys Disk` toast), `cpnames`;
- hibernate (TAKEN 2, 3, 4, 5, 9): `hibernate`, `hibernatem`, `hdhiber`,
  `p2hiber`, `hmahiber`, `mcgahiber`, `vesahiber`, `kbdlayouthiber`,
  `win16hiber`, `megahiber`, `megap2hiber`, `megahibfull`, `kdreturn`;
  OSAPI_DRV_SUSPEND and the DOS handoff: `b4wake`, `dosrun` / `megadosp`,
  `megadosroom`, `vesados`;
- the head and the API stubs (TAKEN 10-15): `api-abi`, `api-abi-all`,
  `abilock`, `hotpar`, `bootsmoke`, `smallboot`, `bootfence`, `bootstatus`,
  `blobsum`, `cylrun`, `romsmall` / `hmacold` (os88rom's hash spans),
  `mega8088`, `megatree`; OSAPI_RAND / SRAND: any game row (`mines`,
  `wireball`); FILE_DFREE / VOL_STAT / FILE_PATH: `dosdir` or any DOS row
  that asks AH=36h, `fdlgchoose`, `hdtake`, `install` (FILE_WRITE_SYS and
  its refusal), `fat32`, `fat32big`; the splash's IRQ0 pointer: `bootsmoke`
  on all three adapters, `kzboot`;
- the gates: `t_toast`, `stkbalance`, `ovlchk`, `megaseg` (via `make mega`).

## DEFECTS FOUND

None in behaviour. One trap for the next reader: `cw_wm_pkgcall` has no
textual reference in the tree (REFUSED 2) and is live.
