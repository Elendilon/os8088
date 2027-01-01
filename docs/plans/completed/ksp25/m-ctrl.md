# ksp25 agent "m-ctrl" - CTRL.DRV (the Control Panel and the settings core)

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND (1-49) is committed as one batch, item 4's `.drop` helper left
out as the note asks. No harness: every hunk was re-read against its callers
(`fm_utoa` keeps DX under the merged `cp_drv_mem1`, `cp_wdset` writes no flag,
`cp_stage` / `cp_run` / `cp_black` keep what the page loops now hold in
registers, menus' control ids stay under 128), so a LOOK at every page of the
panel is owed beside the rows. Gates: the four builds (hotpar green),
stkbalance 0, ovlchk, checkdocs. No resident byte moves.

| CTRL.DRV | image | file (packed) |
|---|---:|---:|
| kern_big | **-237** | **-209** |
| kern_emu | **-237** | **-204** |
| kern_mega | **-230** | **-200** |
| kern_small | **-65** | **-53** |

Kernel size pass 25, MODULES, branch `ksp25-m-ctrl`, cut from `f04724c0a`.
Scope (BRIEF.md section 2): every `.modc` / `.modcb` / `.modu` hunk in any
kernel file, `cpwlay.inc`, `pc1video.inc`.

**CHECKPOINT NOTE (written at the coordinator's checkpoint, before the
gates).** The sections below say what is in the tree, what is only an idea,
and what has and has not been read, so that another agent can take the area
over cold.

## BASE

`mods.py` at the base (unpacked image / packed file): kern_big 19,615 /
17,860; kern_mega 20,086 / 18,268; kern_small 6,363 / 5,930. Sections:
`.modc` big 3,358, mega 3,507, small 257; `.modu` big 16,257, mega 16,579,
small 6,106.

**The brief's "2 bytes left under seven sectors on kern_mega" is stale.**
kern_mega's settings core is 3,507 bytes at the base, 77 under 3,584 (the
pass after the mixer's `'SL'` key took it there, SPEC.md 2.8.7). kern_big's
is 3,358. Six sectors (3,072) would need -286 on kern_big and -435 on
kern_mega; see IDEAS, "no structural mover".

## TOOLS (in `/home/user/ksp25/scratch/m-ctrl/`)

* `m.py big mega small` - assembles the working tree for each arm, cuts
  CTRL.DRV with `tools/os88mod.py` exactly as the Makefile does (`--wrap lz4`,
  and `--split 0` off kern_small) and prints image, file, `.modc`, `.modu`
  against the base. It reproduces `mods.py`'s base figures to the byte.
  About 5 s a kernel on a quiet box.
* `relax.py big|mega|small` - every relaxed `jcc` (NASM's `7x 03 E9`, five
  bytes) inside `.modc` / `.modu`, by enclosing label. **This found the
  largest leads** (IDEAS 1-6).
* `loo.py <base> big mega` - leave-one-out of every `git diff` hunk for the
  PACKED file, from a frozen snapshot. Slow under load (two minutes a hunk
  with 32 agents running); it got through 12 hunks before the checkpoint.
* `rt.py <map> .modc` - top-level routines of a section with sizes.
* `cand.md` - the raw candidate list this note is written from.

## TAKEN (committed)

Nothing is committed yet beyond this note. See IN HAND.

## IN HAND (in the tree, NOT committed, NOT gated)

`/home/user/ksp25/handoff/m-ctrl-wip.patch` holds all of it (`git diff` of
`kernel/ctrl.inc`, `kernel/desksc.inc`, `kernel/driver.inc`). **State: it
assembles on kern_big, kern_mega and kern_small; no `make`, no stkbalance,
no ovlchk has run on it yet.** Measured with `m.py`:

| kernel | image | file | `.modc` | `.modu` |
|---|---:|---:|---:|---:|
| kern_big | 19,376 (**-239**) | 17,656 (**-204**) | -8 | -231 |
| kern_mega | 19,854 (**-232**) | 18,072 (**-196**) | -4 | -228 |
| kern_small | 6,300 (**-63**) | 5,877 (**-53**) | -3 | -60 |

(kern_small was last measured three edits earlier; none of the three
assembles there.) No resident byte moves: every edit is inside a module
section.

The items, in file order (`ctrl.inc` unless named; bytes are image bytes on
kern_big; "all" = also kern_small where the code assembles there):

1. `modc_unz` (`.modc`): `cmp bp, MODC_SIZE` with no AX copy, S banked by
   `push cx`/`pop cx`, `mov di, MODC_SIZE - 2`; the tail pops first and ends
   `jc modc_unz_no`. -6 big, -2 mega.
2. `modc_e_drvup`: the `mov ah, 0` after `cdl_load` (AH is the 0 of `xor ax,
   ax`; `cdl_load` = DRV_ATTACH's `%1_load`, which keeps AX). -2.
3. `modc_e_dlg .disarm`: `and word [drv_dlg_row], 0`. -1.
4. `cp_wall_gate`: two dead `clc` (`.need` after `jc .nomod` fell through;
   `.none` after the `je`'s equal compare, `cp_wdset` writing no flag), -2;
   `.browse` ends `jnc .bout / mov al, WLR_OP` (`cp_fdlg` keeps AX:
   `fdlg_open_x` is KENT-framed, "all registers preserved"), -5; **and a
   `.drop` helper for the two `mod_drop` runs, -2 image, which LOO says
   GROWS the file (+2 big, +6 mega for the hunk): TO BE REVERTED before the
   commit** - the two inline runs stay.
5. `cp_onclick_x`: `cbw` for `xor ah, ah` (ids < 128, a `%if` on
   `CP_DIDPORT`), -1. `cp_onup_x` / `cp_ondrag_x`: `xchg ax, bx` for `mov bx,
   ax`, -2.
6. `cp_setdown` / cp_ctlpaint: new `cp_ctl1` (`mov [cp_only], al / or al, al
   / jz cp_ret`, falling into `cp_ctlgroup`); `.paint` is `xchg al, ah / call
   / xchg al, ah / call`; `cp_setdown`'s `push bx`/`pop bx` go (`cp_ctlgroup`
   banks BX on KERN_BIG); `and word [cp_only], 0`. -10.
7. `cp_pgprobe`: `.none` is the `mov al, [cp_ctlid]` line (it is 0 there),
   -3. **`cp_pgact` deleted**, its caller calls `cp_item_click`: its `mov byte
   [cp_probe], 0` was dead - `cp_pgprobe` is the byte's only other writer
   (grep `kernel/ tests/ tools/`) and clears it on its one way out. -8.
8. `cp_time_ctls`: `inc ax` for `mov al, 1` (`cp_timebtn` is KENT-framed). -1.
9. `cp_item_name`: `CPOFF cp_s_gone, si` first, one `call cp_stage`, one
   tail. -5, all.
10. `cpg_line`: `cmc / jc .r` for `jnc .none` + `stc / ret`; the `clc` before
    `CP_SKIPNC1` was dead. -2.
11. `cp_ctli`: `inc ax` / `dec ax` (AX restored exactly; `cp_ctl` reads AL).
    -2.
12. `cp_skipset`: `sub ah, al / jz .want / mov ah, 1 / .want: mov [cp_skip],
    ah`. -3.
13. `cp_pick`, `cp_lscroll`, `cp_larrows`: `xchg ax, dx`, two `inc ax`. -3.
14. `cp_listrow`: `xchg si, ax / lea si, [bp+si+CP_I0Y]`. -3, all.
15. `cp_list`: `cbw / xchg ax, cx`. -2 (DOCK_OPT arm), -4 kern_small's arm.
16. `cp_krect`: the four adds, the bottom stored direct, then BX the
    pointer for the other three. -3, all, and fewer bytes on a paint path.
17. `cp_thm_click .anim`: `inc ax`. -1. `cp_dock_click`: `inc ax` steps for
    the three edges, with a `%if`. -2.
18. `cp_wal_ctls`: the row's control id (BH, 1..7) is the loop count, `lea
    cx` hoisted, three push pairs a row gone (`cp_dngly`, `cp_gemit` and
    `os88ui_glyph` keep BX, CX, DX; `cp_wal_ok` keeps all). -9.
19. `cp_wal_click`: no `push ax`/`pop ax` (its one caller is `cp_item_click`'s
    table call, KENT-banked), `call cp_ctli`, no bank round `cp_wal_live`
    (keeps AX), `SKIPF2` over `mov al, 2`, no `push si`/`pop si` round the
    toast, `xchg ax, dx`. -12.
20. `cp_wal_path`: `cmp byte [bx], 0 / je / and byte [bx], 0DFh`. -2.
21. `cp_brw_done`: the last `jmp kretf_bp` is `jmp .out` (short where it
    reaches). -1.
22. `cp_key_ctls`, `cp_key_dot`, `cp_key_click`: `inc ax` x2, `xchg si, ax /
    lea dx, [bp+si+CPQ_R0Y]`, `xchg ax, dx`. -4, all.
23. `cp_key_apply`: `xor bl, bl / CSDO xchg bl, [CSEG cp_key_pending]` off
    kern_mega (kern_mega keeps the read: a write there is CSDO's door on
    every press and release). -4 big and small.
24. `cp_key_key`: `.back: dec bl / js .out / SKIPF2 / .clear: xor bl, bl`;
    `.put` ends `jmp short .draw`. -4, all.
25. `cp_fdd_click`: `xchg ax, dx`; the Reads arm through AL; **the drive
    pair as a diff**: `shl ah, cl / mov al, 3 / shl al, cl / xor ah, [FDD] /
    and ah, al / jz .done / xor [FDD], ah`. -10.
26. `cp_fdy`: `lea dx, [bp+CPF_R0Y] / add dx, ax`. -1. `cp_fdstg`: `mov si,
    cx` (CPF_MRO is CPF_MDN, a `%if`). -1.
27. `cp_radios`: `mov bl, [sch_coop]`. -1, all.
28. `cpf_vidok` (VID_EXT): one tail - `jz .same / sub al, [vx_class] / jmp
    short .same`, `.same:` on `cmp al, 1`. -6.
29. `cp_vid_vxlabel .put`: `xchg ax, bx`, `xchg ax, cx`. -2.
30. `cp_pc1_glyphs`: the second `lea dx, [bp+CPV_P1Y]` (the glyph keeps DX).
    -3. `cp_vid_click`: `inc ax`, `xchg ax, dx`, `xchg ax, cx`. -3.
31. `cp_time_paint`: the caption's first run is `call cp_blbl / dw cp_s_thw,
    CP_PMX, CPT_CAP2Y` (cp_lbl IS the stage and cp_runp those lines spelt,
    CX/DX absolute out). -9 RTC kernels, -8 kern_small.
32. `cp_time_click`: `xchg al, [cp_tsel]`. -5, all. `cp_tick_x .clock`: `cmp
    al, CP_ITIME` on KERN_BIG (AL is `[cp_sel]`). -3. `cp_time_rows`: `inc
    ax`. -1, all.
33. `cp_time_fld`: the field index stays in AL (`cbw / mov bx, ax`), `cmp al,
    [cp_tsel]` twice, no `mov ah, al` / `mov al, ah`; `.box`'s `push bx`/`pop
    bx` dead. -7, all.
34. `clk_fld_adj`: `clk_step` (one caller) written in at `.have`, -3; `.done`:
    `and word [clk_acc], 0`, `mov al, 1 / mov [clk_dirty], al / mov
    [clk_barq], al`, -3. All.
35. `cp_flush_x` (`.modc`): `xor bx, bx` BEFORE `call cp_cfg_save` (cpc_save
    banks BX; kern_small's stub is a `ret`), no `.tab: mov bh, 0`,
    `.wrongdisk: dec bx`; `desksc.inc` `sc_m_pdel .say` enters at `.have`
    with `mov bx, 1`. -2 big, -3 small.
36. `cp_snd_click`: two `xchg`, `inc bx`, and the `mov al, bl` before `xor
    bh, bh` (dead: `cdl_tier` takes AH and answers in AL). -5. `cp_ppin`:
    one `lea`. -1.
37. `cp_port_click`: `xchg ax, dx`. -1.
38. `cp_drv_paint`: AL is the row's index and BX its record across the whole
    row (drv_row, cp_stage, cp_drv_rowy, cp_run, cp_drv_mem1, drv_status_x
    each bank what they spend): three `pop ax / push ax` and a `push bx`/`pop
    bx` gone, `inc ax` before the second arrow. -9.
39. `cp_drv_rowy`: one `lea`. -1. `cp_drv_mempar`: no `neg al` (`[cp_dmpar]`
    is read zero / non-zero by its two readers, both in cp_drv_mem1). -2.
40. **`cp_drv_memstr` merged into `cp_drv_mem1`** (its one caller): one KENT
    frame, DRVM_PLUS on the stack, the 'K' column in AX - `cp_dmkc` and
    `cp_dmplus` are no longer read or written. -21.
41. `cp_drv_box1`: `inc ax` ... `mov bh, al`. -3.
42. `cp_drv_ctl1` (one caller, `cp_drv_ctls`, under `cp_ctlgroup`'s bank):
    no `push ax`/`pop ax`, `jmp cp_drv_box1`, and `.arrow` FALLS INTO
    `cp_drv_arrowx`, which FALLS INTO `cp_drv_arrow1` (`cp_drv_arrowok` moved
    above them). -11.
43. `cp_drv_arrow1`: `lea bx, [bp+..]` per arm, `lea dx, [bx+CP_DSAH-1]`. -4.
44. `cp_drv_arrfill` (one caller) written into `cp_arrcell`: the four
    `inc`/`dec` undone after the fill instead of a KENT frame (`gfx_fill` and
    `gfx_pen_live` clobber flags only). -5, and a prologue and a call off
    every arrow painted.
45. `cp_drv_tri`: `neg ax / add ax, di`. -2.
46. `cp_drv_click`: `.down: mov al, 1 / SKIPF2 / .up: xor al, al`; `xchg ax,
    dx`; the `xor ah, ah` before `cp_drvrow` (drv_row_x is a byte multiply of
    AL); the tail is `jmp cp_drv_line1`, every refusal to `.donej`. -5.
47. `cp_drv_off .off`: `mov word [bx+DRVR_WANT], 0` (WANT and ERR adjacent,
    DRVE_OK 0: the `%if` is in `driver.inc`'s `.modu` hunk beside
    `drv_memk`, where DRVR_* is defined). -3.
48. `cp_vx_attach .refuse`: `and word [vx_ep+2], 0` (both arms), and
    kern_mega's `and word [es:0x18*4], 0`. -1 big, -2 mega.
49. `cp_drv_linex`: two `xchg`. -2, all.

**What is left to prove / do on these before a commit:**

* revert item 4's `.drop` helper (LOO: grows the file);
* `nice make -j1`, `make small`, `make emu`, `make mega`;
  `tools/stkbalance.py` base against tip over the three files (items 6, 7,
  19, 38, 40, 42, 44 move pushes and fall-through entries: read its
  findings); `tools/os88ovlchk.py` (item 9 uses `CPOFF` then `cp_stage`);
* the leave-one-out for the PACKED file has only covered the first 12 hunks
  (through item 6). Group-level measurements (each batch of 5-10 items) all
  shrank the file on big and mega. One item was already refused that way
  (REFUSED 1).

Equivalence was by reading each routine with every caller (named in the
items). No unicorn harness was run.

## IDEAS (priced or noticed, NOT built) - about 110 bytes est. on kern_big

Cold paths unless marked. "core" = `.modc`, plain bytes on the disk and read
on every desktop gesture.

1. **`modc_e_sc.op` (`desksc.inc`, core): FIVE RELAXED `jz`, five bytes
   each.** The count-down ladder is 42 bytes. Replace with a BP-indexed word
   table (BP is free: `modc_e_sc` pushed it for `wm_cbd`):
   `push ax / mov al, ah / cbw / shl ax, 1 / xchg bp, ax / pop ax / mov bp,
   [cs:bp+.tab] / xor ah, ah / jmp bp` and seven words. **est. -11 big and
   mega, core.** Checked: `sc_m_lnk` (today entered with AH = 1) never reads
   AH; every other op is entered AH = 0, ZF = 1, which `xor ah, ah` gives.
   To check: an AH past 6 (today it falls to `sc_m_lnk`) - the callers are
   `sc_modcall`'s SC_OP_* constants, resident, so read them.
2. **`cp_list`'s `jne cp_wlist` is relaxed** (5 bytes): move `cp_wlist` (9
   bytes, one other mention, a comment) to just above `cp_list`. est. -3
   big, mega.
3. **`cp_vidsw_e`'s `jne vid_switch` is relaxed**: put `cp_vidsw_e` right
   before `vid_switch` in `vidsel.inc`'s `.modu` hunk so it falls in
   (`.single: xor al, al / call cp_vid_arr / retf` above it). est. -3.
   `vid_switch` is a macro expansion (KSW_SECT): read `vidsel.inc` first.
4. **`cp_vid_click.normal`'s `jg .mode` is relaxed**: move the `.mode` block
   up beside the button block if every `.done` / `.rows` jump stays short
   (`relax.py` says). est. -3.
5. **kern_mega `cp_vx_attach`: six relaxed jumps** to `.refuse` / `.pmno`.
   A trampoline `jmp .refuse` after the arm's `jmp .rm` (dead spot) takes the
   first two (-3); the `.tr` cluster of three needs `jmp short` over a
   trampoline (-4). est. -7 mega.
6. `sc_m_ser.go`'s `jc .out` is relaxed (core): move the `.plain: clc / .out:
   pop di / pop si / pop dx / pop ax / ret` tail up to where `.anyp` falls
   out (after its `pop cx`), end the routine `xor bx, bx / jmp .plain`. est.
   -3 core.
7. `sc_m_ser` (core): `CSDO and word [CSEG sc_tseg], 0` (-1); `.anyp`: `cmp
   byte [si], DSL_NONE / jne / inc si / loop` (-1) and its `cld` is dead (no
   string instruction before the next `cld`; NOT a defensive one) (-1);
   `.v2`: `cmp al, SC_V2MAX / jb .or / mov al, DSL_NONE / .or: or al,
   SC_V2PIN / ret` (DSL_NONE is 0FFh, so the OR keeps it) (-1).
8. `sc_m_del` (core): its `.ret` (`mov al, 0FFh / ret`) is `sc_m_pdel.no`,
   in short reach (-3); `.kb8`: `mov cl, 3 / shr al, cl` (CL is dead after
   `.kb: mov al, cl`; the second call finds CL = 3) (-2).
9. `sc_m_off` (core): `xchg di, ax` for `mov di, ax` (AX is popped) (-1).
   `sc_m_kb`: `cbw` for `xor ah, ah` (AL = KB) (-1).
10. `sc_m_move` (core): `mov bp, fm_dgmove / call sc_m_cold / call sc_m_xor`
    twice -> a local `.mv` ending `jmp sc_m_xor` (-3). A loop rotation that
    shares them changes when the outline lingers: not that.
11. `cpc_fdtest` (`driver.inc`, core): the track counter `cp_fdn` (an image
    scratch byte written through CSDO) -> DL: `mov dl, 2` ... `dec dl / jnz
    .trk`. DX is dead after `CPC_KSEG es, k1dx`, `disk_read_x` -> `dsk_xfer`
    is KENT and takes AX/CX/ES:BX only. **est. -7 big, -13 mega**, and
    `cp_fdn` leaves CPC_SCRATCH (a `.modcb` byte; MODC_BSS / MOD_H_SCR move:
    kernel-internal, check SPEC.md 2.8.3/2.8.7's figures). Also `mov
    [dsk_ioerr], bl` (BX = 0 from `xor bx, bx`) (-1).
12. `cpc_fdbs` (core): `.err`'s `stc` is dead (both arrivals are `jc`) (-1);
    `.done` can fall through `mov ax, FERR_IO` - AX is don't-care at CF = 0
    (cpc_save -> cp_flush_x reads AX only after `jc`) (-2). Mind the comment
    there: byte patterns after a far call's `9A` are scanned by `mod_cfix`,
    and `os88rom` proves it - the build says.
13. `CFG_SAVE %1_sysv` (`driver.inc`, expanded once, cpc, core): the `stc`
    after `jnc %%sv_r` fell through is dead (-1).
14. `CFG_SAVE %1_ser` (core): `mov cl, ah / cs lodsb / cbw / xchg bx, ax /
    mov al, [bx+drv_cfg]` and no `add si, CFG_KESZ - 4` (KESZ is 5; offsets
    < 128 is already `%if`ed) (est. -4).
15. `VGC_FORCE` (`cp_vgc_force`, core): `call kentm_si / push ds` ... `pop ds
    / jmp kretm_si` for five pushes and pops (-3); the gun loop as `mov cx, 3
    ... loop` (-1).
16. `CFG_SHARED %1_pack` (cpc in core, and the boot's `ovc` expansion -
    `.boot3`, the boot agent's bytes): the want walk's end as `cmp bx, drv_tab
    + DRV_MAX*DRVR_SIZE / jb`, no CX count, no `push cx`/`pop cx` (-1 per
    expansion).
17. **`DRV_ATTACH` (`driver.inc` 4018, the macro's text is in a `.modc`
    hunk; it expands as `cdl` in CTRL.DRV, `hdl` in HIBER.DRV and `bdl` in
    the boot)**: (a) KERN_BIG's second `mov es, [bx+DRVR_SEG]` after `call
    %1_publish` is dead - publish keeps ES (-3 per expansion); (b) `.nohwal`:
    `dec ax / cmp al, DRVE_NERR - 1 / inc ax / jb .no / mov al, DRVE_HW` (-2
    per expansion, DRVE_OK = 0). est. -5 CTRL.DRV, -5 HIBER.DRV, -5 boot -
    say each image's delta apart.
18. `cp_vid_arr .mref`: `push si`/`pop si` (-2) if every caller banks SI:
    cpg_vidarr (kentm_si), cp_vid_click (page), cp_vx_rearr (kentm_bp) do;
    `cp_vidsw_e` calls with AL = 0 - does `cxf_sync` ever refuse Single?
    Read `EXF_SYNC` (extmod.inc).
19. `cp_wal_paint`: the first `call cp_penlive` before `cp_wal_ctls` may be
    redundant (-3): needs `os88ui_kbtn` and the glyph read for what they
    assume of `[gfx_dis]` on entry. Unproved.
20. A `cp_ctl0` helper (`push ax / xor al, al / call cp_ctl / pop ax / ret`)
    for the id-0 sites: `cp_vid_click .rows` and `cp_time_click` (7 bytes
    each), `cp_fdd_click` and `cp_port_click` (5 each). est. -4 image; it
    is a repeat removed, so LOO the file (msp3 refused it at two sites).
21. `cp_origin` + `add di, CP_RX` pairs (`cp_onkey_x`, `cp_tick_x` x2,
    `cp_bk_done`, `cp_pt`): a fall-through entry saves 3 a site for a 4-byte
    entry. est. -8; LOO the file.
22. `cpg_drvon` / `cpg_drvoff` / `cpg_drvwant` / `cpg_drvttl` /
    `cpg_drvstat`: each banks BX. If CPWIDE.DRV's callers (cpw_drv.inc) hold
    nothing in BX across CPG_DRV*, -2 each. Needs m-cpw's callers read.
23. `modc_e_dlg`: the mode in DL rather than `[drv_dlg_mode]` reloaded (-1
    or -2) if `drv_pub_seg`, `drv_row_ix_of`, `fm_ncpye` and `cp_live` keep
    DX.
24. `cp_lbl`: 20 bytes; a `cs lodsw` form needs DF clear, which is not
    proved there. Not priced further.
25. `cp_drv_pbtn`'s two CPBTNs differ only in the label (28 bytes of
    fields): a spelt-out painter choosing SI is the same 35 bytes. No gain
    found; listed so it is not re-tried.
26. **No structural mover for a six-sector core.** Everything in `.modc` is
    reached by a core-only load: `cpc_fdtest` / `cpc_fdbs` by a retried save
    (`[cp_fdbsd]` is resident and outlives the panel), `cp_vgc_force` by the
    boot's SC_OP_VGC, `modc_unz` by design, `cp_stagen` falls into
    `cp_stage` (moving it to `.modu` is +3 image, about +1 file).
27. `msp3/modctrl.md` DEFERRED, still open and not re-priced: the
    table-driven button painter (-60..-120 est.), CPKRECT register-base
    sites (~-20), CSDO runs across calls on kern_mega (-40..-80 mega).

## REFUSED

1. **`cp_vid_mode`'s loop counted in control ids** (no `push bx` / `mov ah,
   bh` / `mov bh, bl` / `add bh, 2` / `pop bx`): -5 image, **+1 packed on
   kern_big** (leave-one-out: 17,738 without it, 17,739 with), 0 on mega.
   Built, measured, reverted.
2. `cpc_fdtest`: `inc` / `dec byte [dsk_cylrun]` for the two stores (-2):
   the `mov ..., 0` heals whatever was there, the `dec` does not (LESSONS:
   inc/dec byte flags).
3. `cp_vid_msel`: `inc ax` for `inc al` (-1): `[vid_dlay]` = 0FFh would
   carry into AH, which `cp_vid_click .mode` holds across the call.
4. `cp_key_apply`'s xchg on kern_mega: it would put CSDO's door (a far call)
   on every press and release; the read stays there.
5. `cp_stage`'s `cld`: the owner's standing decline (defensive `cld`s).
6. `cp_page` and `clk_fld_adj` on the KENT ladder: vsp1's refusal stands
   (kern_small's packed file +2).
7. `cp_chk` / `cp_gnz` / `cp_rad` / `cp_gz`, `cp_snd_row`'s four tails,
   `cp_larrowok`, `cp_drv_tog`: re-laid three ways each, same bytes.
8. `lea cx, [di - cp_dmbuf]` and the like: a negated section-relative label
   in `-f bin` (TECHNIQUES E): not tried.

## READ / NOT READ

**Read closely, every routine with its callers:**

* `ctrl.inc` 1-330 (equates, macros) and ALL of its module code: 1087-1915,
  2004-7617, 7624-8965, 9021-10004.
* `cpbak.inc`, all of it. **Nothing taken there yet**: it is already tight.
  Leads noticed: `cp_bk_done`'s `call cp_origin / add di, CP_RX` (IDEA 21);
  nothing else.
* `driver.inc`'s module hunks: 2004-2041 (`drv_memk`), 2289-2364
  (`drv_status_x`, `drv_errstg`), 4001-4330 (DRV_ATTACH), 4857-5573
  (VGC_FORCE, CFG_SHARED, CFG_BOOT, CFG_SAVE), 6663-7015 (`cpc_fdtest`,
  `cpc_fdbs`), 7268-7274, 7339-7344, 7356-7362 (kern_small's stubs).
* `desksc.inc` `.modc`: 641-1808 (all of the core's gestures).
* `kernel.asm`'s CSDO / PUSH_CSDATA / CP_ESIMG / KGO_PAIR / KDOOR / SKIP
  macros (read, not owned).

**NOT read yet:**

* `clockw.inc` (659 lines, assembled into `.modu` by `ctrl.inc`'s
  `%include`; BRIEF gives the FILE to `drv`, and it carries no `section` of
  its own - whoever takes it should say so; I edited nothing in it).
* `shutdown.inc` (`.modu`, `sd_confirm` and the splash).
* `vidsel.inc`'s four `.modu` hunks (425, 1131, 2263, 2430: `vid_switch`,
  Set Primary, `VSW_*`), `wm.inc` 1393 (`WM_REFIT`'s copy), `desk.inc` 656,
  `dock.inc` 342, `fdlg.inc` 1346 (`OS88UI_BTN_BODY`'s expansion - the body
  is `apps/os88ui.inc`, not editable this pass).
* `driver.inc` 1016-1200 (`CFG_MAP` / `CFG_DATA`, the core's tables:
  `cpc_keys` 110 bytes, `cpc_map` 48), 1423 (`DRV_TITLES`).
* `cpwlay.inc` (equates only), `pc1video.inc` (the PC1_VIDEO macro, 70
  lines; msp3's CROSS-FILE has a skip-byte lead there, shared with the
  boot's expansion).
* `desksc.inc` 1810-2285 is `.boot3` (the boot agent's), and its scratch
  macro at 2285.

## CROSS-FILE

* **`ctrl.inc` 9010-9015 (resident lines, `core`'s)**: `cp_dmkc` and
  `cp_dmplus` (`equ`s into `cp_sbuf`'s tail) have no reader or writer once
  IN HAND item 40 lands. No byte: two `equ`s and a comment to delete, and
  `CP_DMMAX + 5 > CP_SBUF`'s guard could read `+ 3`.
* `ctrl.inc` 8983 (`cp_dmpar: db 1`, resident `.text`, `core`'s): its
  comment says "1 = there is room"; after item 39 the stored yes is 0FFh.
* **The boot's `bdl` / `ovc` expansions and HIBER.DRV's `hdl`** shrink with
  IDEAS 16 and 17 if they are taken: `boot` and `m-hiber` should know.
* `clockw.inc`: see NOT READ.

## WANTS THE OWNER

None so far.

## WANTS AN ABI BREAK

None.

## ROWS TO RUN (named, not run) - for what is IN HAND

| what changed | rows |
|---|---|
| the panel's pages and edges (items 5-49) | `cpup`, `cpnames`, `cpnameshdd`, `btncp`, `cplistrow`, `cppromise`, `cpwide`, `cpwmcga`, `drvscroll`, `drvmem`, `drvup`, `fddpage`, `cylrun`, `sndmove`, `covoxcp`, `pc1video`, `dtwrite`, `dtfield`, `rtcladder`, `kbdsettings`, `kbdsettings-small`, `kbdlayouts`, `wall`, `wallbrowse`, `wall360`, `deskwall`, `dockpos`, `vidext`, `dualcheck`, `vesacp`, `vesatick`, `inktab`, `monoink`, `mcgaink` |
| `modc_unz` (item 1), `cp_flush_x` (item 35) | `modcache`, `desksc`, `romnodisk`, `romsmall`, `small128`, `megamodcache` |
| kern_mega | the `megaport` entries of `cpup`, `cpnames`, `btncp`, `dtwrite`, `desksc`, `vesacp`, `vesatick` |
| host gates | `ovlchk`, `stkbalance`, `moddrop`, `kernmods`, `cswrite`, `hotpar` |

## DEFECTS FOUND

None in the code so far. The brief's kern_mega settings-core figure is stale
(BASE).
