# ksp25 agent "m-hiber" - HIBER.DRV (`.modh` / `.modhb`)

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: the differential harness
(`t1.py`) on kern_big and kern_mega, every module entry, `hbm_wake` and the
inner routines. The only differences are the explained ones: `[hb_xseg]` zeroed
before its free instead of after, and CX/SI junk a callee does not read. (On
kern_mega the harness seeds `k_kcode`, a constant the hop reads; it was given
its value.) Gates: `make`, `make emu`, `make mega`, stkbalance 0, ovlchk,
checkdocs. No resident byte moves.

| module, kernel | image | file (packed) |
|---|---:|---:|
| HIBER.DRV, kern_big | -141 | -42 |
| HIBER.DRV, kern_emu | -141 | -43 |
| HIBER.DRV, kern_mega | -185 | -55 |

Kernel size pass 25, branch `ksp25-m-hiber`, cut from `f04724c0a` (build
897). MODULES agent: the module half of `kernel/hiber.inc` (line 936 to the
end), `kernel/hbstub.inc`, `kernel/hbstage.inc`, `kernel/hbmark.inc` and
`driver.inc`'s one `.modh` line (`DRV_ATTACH hdl, hbg_cgo`).

**This is the CHECKPOINT form of the note** (the owner's instruction,
/home/user/ksp25/CHECKPOINT.md): written so that another agent can take the
area over cold. TAKEN and IN HAND are brought up to date by the commits
that follow it.

## BASE AND TIP

Base, `mods.py` (unpacked image / packed file), which my scratch loop
reproduces to the byte (see *Instruments*):

| kernel | image | file |
|---|---:|---:|
| kern_big | 7,892 | 6,347 |
| kern_emu | 7,885 | 6,357 |
| kern_mega | 11,407 | 9,281 |

The image ENDS in `MODH_BSS` zeros - 598 bytes of `.modhb` on kern_big
(`MODB_TAIL`, SPEC.md 2.8.1), so 7,294 bytes of kern_big's image are code
and strings. kern_small ships no HIBER.DRV.

No resident byte moves in anything below: every change is inside `.modh`.

## WHAT kern_mega'S 3,515 BYTES ARE (the brief's question)

Per routine, base maps (`syms.py big.map mega.map`, *Instruments*):

| what | bytes | needed? |
|---|---:|---|
| `megapark.inc` in `.modh`: the PARK stub `mpk_stub` .. `mpk_stub_end` | 530 | the DOS trip's way home (SPEC.md 96.40.9). One dead leg: CROSS-FILE 1 |
| `megares.inc` in `.modh`: the streaming resume's stub `mrs_stub`, `mr_*`, and its tail `mrt` | 670 | the protected-mode resume (SPEC.md 87.9). Not read closely: mega-g's file |
| protected-mode hibernate, `hbm_x*`: `hbm_xres` 456, `hbm_xwrite` 350, `hbm_xplan` 212, `hbm_xwconv` 158, `hbm_xruns` 133, `hbm_xsum` 38, `hbm_xbounce` 34, `hbm_pses_x` 31, `hbm_xisz` 22, `hbm_xconv` 18, `hbm_xlow` 16, `hbm_xfree` 9, `hbm_pses` 8, `hbm_xup` 6 | 1,491 | the extended section and its resume. All of it reached; IDEAS 20-27 shrink it |
| five strings (`hbm_s_d7`, `_d8`, `_mode`, `_clus`, `_frag`) | 111 | the user's |
| the pointer file's ten more bytes (`hbm_ptrfix`) and its buffer | 10 + 10 bss | the cross-kernel refusal |
| `hbm_dosrun` +279 | 279 | the park arm (`.nosave`/`.parked`/`.held`/`.b7`..`.b9`), `KDL_O88CL`, the snap record - and **CSDO**: a store to the image's own data is 7 bytes dearer on kern_mega |
| `hbm_wrimg` +69, `hbm_ask` +35, `kds_stub` +30, `hbm_extat` +21, `hbm_sweep` +17, `hbm_root` +14, `hbm_res` +10, `hdl_call` and others +60 | ~256 | PM forks (`test [cpu_feat], CPU_F_PM`), CSDO, FAT32's refusal in `hbm_root`, the LOW/HMA kern_dos pick in `kds_stub` |
| less what only kern_big has: the HMA pool's copy (`hbm_hsave` 99, `hbm_hcopy` 44, `hbm_hmove` 28, `hbm_hfree` 21, `hdl_hma` 42, `hbm_s_nomem` 18), `hbm_wake`'s 8259-mask and C2xx arms (-74), `hbm_ptrfix_set` -7 | -333 | |

So: 1,200 bytes are two stubs that are mega-g's files, 1,491 the `hbm_x*`
family, ~650 forks and CSDO inside shared routines, 111 strings.

## TAKEN (committed)

None yet at this checkpoint. See IN HAND.

## IN HAND (in the tree, NOT committed; `/home/user/ksp25/handoff/m-hiber-wip.patch`)

One batch in `kernel/hiber.inc`. **It assembles on kern_big and kern_mega**
(`hb.py big mega`): kern_big image 7,751 (**-141**), file 6,305 (**-42**);
kern_mega image 11,222 (**-185**), file 9,226 (**-55**). Not yet gated by
`make`; the differential harness (below) was mid-run on it.

1. **`HBGK x` / `HBGC x` in place of the two `call bp` doors.** `mov bp, x /
   call hbm_kd` (6 bytes) is `call hbg_kgo / dw x` (5) - the image's own
   KGO_PAIR hop, which `wm_paint_all` already took - and `mov bp, x / call
   hbm_cb` is `HBGC x`. 46 sites, and the doors `hbm_kd` and `hbm_cb` are
   gone (`hbm_findimg` ends `HBGC dskw_stat_x / ret`). `HBGK` is a macro
   defined in hiber.inc just above `section .modh`. **What differs for the
   callee**: BP arrives as the CALLER's BP instead of the routine's own
   address, and the hop keeps every register and FLAGS both ways (read in
   kernel.asm's KGO_PAIR: only `push`/`mov`/`lea`/`pop`/`retf`). Stack: 3
   words under the target against the door's 4; 7 words transiently while
   the frame is built. Cycles: about +240 clocks a call (hand count), on
   one-shot calls of the wake and the handoff - **NOT taken in
   `hbm_extat`'s per-cluster loop**, whose two `call COLD_SEG:wm_cbd` stay
   as they were (IDEAS 12).
2. **The 8042's writers as three helpers** beside the doors: `hbm_p2cw`,
   `hbm_p2dw` (`HBGK mou_p2cw|mou_p2dw / ret`) and `hbm_p2aux` (AL to the
   AUXILIARY device: `push ax / mov al, 0xD4 / call hbm_p2cw / pop ax`,
   falling into `hbm_p2dw`). Four `D4`-then-byte sites (16 bytes each) are
   `mov al, x / call hbm_p2aux`; five plain sites lose their `mov bp`.
   Same bytes to the same ports in the same order. `mou_p2cw`/`mou_p2dw`
   keep every register (mouse.inc's header, read).
3. **`hbm_p2ack`**: `call hbm_p2rd / cmp al, 0xFA / loopne hbm_p2ack / ret`,
   the bounded wait for the device's 0xFA, written three times
   (`hbm_dosrun`'s `.p2f5`, `hbm_wake`'s `.f5` and `.f4`). ZF out as
   before.
4. **`hbm_p2rd` by `loopz`** (-2): the same 65,536 polls, the same AL and
   the same flags out on both exits (checked by hand, the last-poll corner
   included).
5. **`hbm_wake`'s wheel block keeps no SI/CX** (`push si / push cx ... pop
   cx / pop si`, and `.f4`'s `push cx / pop cx`: -6). To prove: nothing
   reads SI or CX between `.nowz` and the wake's next loads (`hbm_kstrand`,
   `vid_setmode`, `hbm_vxchk` "clobbers everything", FONT_PICK "nothing is
   live across it", `hbm_win`). Read once; the harness was to confirm.
6. **`KDOOR app_close_win`** at its two sites (`hbm_act`'s `.close`,
   `hbm_wake`): 3 bytes each where the hop is 5 - the rare door already has
   the entry (`RDENT RDK_RS, app_close_win`), as DOCK.DRV and STIKMENU.DRV
   use it. +4 bytes of stack under `app_close_win` against the old door,
   +327 clocks (ksp19's figure), once a close.
7. **`MEM_K_HIB` helpers**: `hbm_mclaim` (`mov bx, MEM_K_HIB / HBGC
   mem_claim_lo_x / ret`), `hbm_mfree`, and `hbm_xsfree` ("the extent
   list's claim back, if `[hb_xseg]` names one, and the word zeroed",
   falling into `hbm_mfree`). `hbm_hfree` jumps into `hbm_xsfree.have`;
   kern_mega's `hbm_xfree` IS `hbm_mfree`; `hbm_xup` is written in at its
   one call. Sites: `hbm_res` `.failx`, `hbm_wake` step 3, `hbm_dosrun`'s
   `.b8s`/`.badv`, `hbm_xres` `.refuse`, `hbm_hsave`, `hbm_xbounce`. The
   word is now zeroed BEFORE the free at the two sites that zeroed it after
   (`mem_free_x` reads DX and BX only).
8. **`hbm_xcap` falls into `hbm_mclaim`**: both callers claimed straight
   after it, so it sizes AND claims (out: CF, DX). Its three push/pops went
   (neither caller holds AX/BX/CX/DX across: `hbm_res` banks its cluster on
   the stack, `hbm_dosrun`'s is on the stack too), and `xor bx, bx / or bl,
   [dsk_spc]` replaces `mov bl / xor bh, bh / or bx, bx` (-2).

**What is left to prove before committing**: run `t1.py big` and `t1.py
mega` (the harness) to the end and explain every difference it prints
(expected: CX/SI at the calls after the wheel block - item 5 - and nothing
else); then the gate (`nice make -j1`, `emu`, `mega`; `stkbalance`;
`checkdocs`). SPEC.md 17951 names `hbm_kd mouse_unhook`: change it to the
hop in the same commit. `tests/cswrites.txt`'s row for hiber.inc is NOT
moved by this batch (no `[cs:]` write or `push cs`/`pop` pair was added or
removed).

## INSTRUMENTS (in `/home/user/ksp25/scratch/m-hiber/`, not in the tree)

* `hb.py [big mega emu] [--lst]` - assembles the kernel per arm with
  kernsize's flags into the scratch directory, cuts module 3 out with
  `os88mod.read_map`, packs it as `os88mod.py` does (`cz_wrap`, LZ4, the
  E8 filter) and prints image and file against the base. Four seconds an
  arm. **Validated**: at the base its three `.drv` files are byte-identical
  to `make`'s.
* `syms.py a.map b.map` - per top-level label sizes of `.modh`, diffed.
* `hx.py` / `t1.py <arm> [case] [-n seeds]` - **a differential harness in
  unicorn** over the base image and the tip image (`base/<arm>-hiber.img`
  against `<arm>-hiber.img`). A routine of the module runs out of each with
  the same registers and the same seeded kernel memory; every far call,
  KGO hop, rare-door call, software interrupt and port read is intercepted,
  logged with its registers and a hash of all memory outside the image, and
  answered from one seeded stream (a per-callee table says which registers
  a callee writes). The logs, the final registers and the final memory are
  compared; a register that points into the image compares by label and
  offset. It classifies a transfer by the stack (a far call, a hop's RETF,
  a far jump), names `cw_mem_disp`/`wm_cbd` calls by BP and rare-door calls
  by `rd_tab`. Self-check: base against base is clean on 22 entries. **What
  it cannot see**: the stubs (they run in the text page, copied out),
  timing, anything a real callee does with a register my table calls kept.
  `t1.py` lists the cases: the seven module entries (`modh_e_perform` with
  each `UI_RBQ_*` and `HB_P_*`), `hbm_wake`, and the inner routines.

## IDEAS (everything priced or noticed; est. = estimated, not assembled)

Line numbers are the BASE's (`git show f04724c0a:kernel/hiber.inc`).

**The window (cold: a press, a key, a paint of a 320-pixel dialog)**

1. `hbm_hit` + `hbm_hitone` (1376-1423): try the buttons as a loop `mov
   al, 2 / .l: call hitone / jc .yes / dec al / jnz .l` (the buttons do not
   overlap, so the order is free) and write `hbm_hitone` in at its one
   call; its CF answer by `CLC_OR_STC` with the sense inverted. est. -12
   both kernels. Check: `hbm_btnrect` clobbers AX BX CX DX SI.
2. `hbm_onkey` (1568): `sub al, 13 / jz .one / cmp al, 14 / jne .out / mov
   al, 1 / .one: inc ax` for the two compares and two loads. est. -3.
3. **The callbacks need preserve nothing but W_PAINT's SI.** Read: ui.inc's
   three dispatch sites (`.kdisp`, `.mup_pkg`, `.content_front`, which banks
   SI itself "the handler may clobber SI (SPEC.md 12.2)") hold nothing
   across `ui_bill`; wm.inc's paint site reads SI back (`mov bx, si`) and
   nothing else. So `hbm_onclick`, `hbm_onup`, `hbm_onkey` can drop their
   `push ax`/`push bx`, `hbm_act` its six push/pops (its callers are those
   two), and `hbm_arm` (one caller, `hbm_act`) its five, ending `jmp` to the
   shared tail or a plain `ret`. `hbm_paint` keeps SI only - but it is also
   called by `hbm_repaint` (callers `hbm_arm`, `hbm_winback`), so check
   what those hold. est. -30 to -40. The thunks above (`hbf_onup`,
   `hbf_onkey`, `hbf_dropck`) keep AX themselves and read nothing back.
4. `hbm_win` (1505): two exits each `pop di / pop ax`; share one (`.no:
   stc` behind a `CLC_OR_STC`-style skip is wrong here - the found exit's
   CF comes from `or si, si`; so `pop di / pop ax / ret` once with a `stc`
   arm jumping in). est. -3.
5. `hbm_stage` (1184): one caller (`hbm_btn`); it banks AX CX SI DI, which
   `hbm_btn` reloads or has banked. est. -6 by writing it in.
6. `hbm_btn`/`hbm_btnrect`: `hbm_btnrect`'s `push ax ... pop ax` around
   `hbm_origin` could keep the button number in a register `hbm_origin`
   does not touch (it touches AX, DX; BX is banked inside). est. -2.
7. `hbm_paint`'s letter patch `push ax / mov al, [hb_vol] / add al, 'A' /
   mov [cs:...], al / pop ax`: AL is reloaded? No - AL holds `[hb_mode]`
   only until the `cmp` above it; after the patch AX is dead until
   `hbm_btn`'s `mov al, 1`. The push/pop can go. est. -2.

**Geometry**

8. **`hbm_geom` + `hbm_geomd` as one routine** (1811, 3831; 161 + 92
   bytes). `hbm_geomd` is `hbm_geom` plus a floppy arm and a second copy of
   the range check. One body with two entries (`hbm_geomd: SKIPF1` over
   `hbm_geom: stc`, then `sbb bp, bp` after the pushes - BP is banked and
   free until the driver arm), the floppy arm taken only on geomd's entry,
   and every arm loading DX = unit, BX:CX = base, SI = spt, DI = heads for
   ONE store tail and a range check on the registers (`lea ax, [si-1] / cmp
   ax, 62`). est. -55 to -65 both kernels. Equivalence to hold: a BIOS row
   with a unit below 80h is `.no` through `hbm_geom` and the floppy's facts
   (`[disk_spt]`, `[disk_heads]`, base 0) through `hbm_geomd`; a fixed unit
   that fails the range check and a driver row that refuses are `.no`
   through both; on `.no` the five `hb_*` words must be written exactly
   when the base writes them (the base's hard arm stores BEFORE the range
   check - keep that, `hbm_dosrun`'s `.vrow` reads `[hb_spt]` only after
   CF = 0, but `tests/` may read the cells). `dskf_dsk_vol_row` must keep
   BP (read `dsk_vol_row_x`). The harness's `hbm_geom`/`hbm_geomd` cases
   are the check. SPEC.md 203758 names `hbm_geomd`.
9. `hbm_xres` (4778) repeats the same range check a third time on
   `[hb_spt]`/`[hb_heads]` (17 bytes): call the shared check of idea 8.
   est. -10 kern_mega.

**The walk and the claims**

10. `hbm_extat` (3890): its five cells (`hbm_xskip`, `hbm_xtake`,
    `hbm_nextlo`, `hbm_nexthi`, `hbm_xlim`) are read through `cs:` and
    written through CSDO (7 bytes a store on kern_mega). CX is free in the
    loop (check `dsk_clus2lba_x` and `dsk_next_clus_x` keep it) and so is
    the stack; `hbm_nextlo/hi` can be derived from the list's last record
    (`[es:di-6]` + `[es:di-2]`) or kept on the stack. est. -15 kern_big,
    -45 kern_mega, and 10 bytes of `.modhb`. Per-cluster code: count it.
11. `hbm_reload_m` (2565): end the row loop on `or dx, dx / jnz .row`
    instead of `cmp cx, DRV_MAX / jb` (as `hbm_wakem` already does). -1,
    and it stops early. Check `hdl_load` keeps DX (it does: the loop
    relies on it today).
12. `hbm_extat`'s two `mov bp, x / call COLD_SEG:wm_cbd` (8 bytes each):
    `HBGC x` is -3 each but about +240 clocks a call, twice a cluster:
    1,280 clusters (a 640KB image at 512-byte clusters) is +129 ms on a
    4.77 MHz 8088, 320 clusters (2KB) +32 ms, against a resume of several
    seconds. WANTS THE OWNER if wanted; not taken.
13. `hbm_ask` (2657): the second `push cs / pop es` before the `repe
    cmpsw` repeats the first if `dskw_read_x` and `hbm_ptrfix_set` keep ES
    (the latter does). -2. It lowers `tests/cswrites.txt`'s PAIR count for
    hiber.inc (27 11 -> 27 10), a shared ratchet the brief says not to
    edit: say so to the coordinator.
14. `hbm_hsave`/`hbm_hcopy`/`hbm_hmove` (kern_big, 2217-2318, 171 bytes):
    `hbm_hmove`'s two arms differ by a segment swap and `xchg si, di`
    twice; one `rep movsw` with the swap done by the caller's BP test
    (`jz` over `xchg`es of both pairs). est. -8. `hbm_hsave`'s `.sum` loop:
    `add si, 6 / sub cx, 6 / ja`. Not worked.
15. `hbm_dosbda` (2809): `xor ax, ax / mov [hb_dosakb], ax / dec ax / mov
    [hb_doscode], ax` then on a hit two more loads and stores; `les`-free
    already. The magic's two compares and two clears could be one `cmpsw`
    pair against a 4-byte constant in the image - no: ES:DI against CS
    needs DS = CS. est. 0 to -4, not worked.
16. `hbm_ask`'s kern_mega `MRF1` arm (2734) does the same
    compare-two-words-then-zero-both at `0040:00F0` that `hbm_dosbda`
    does for `KDX1`: one helper (AX:DX = the signature; ZF = 1 it was
    there and is spent). est. -14 kern_mega.

**hbm_wake / hbm_dosrun (cold, straight-line, the two biggest routines)**

17. The 8259 mask idiom `pushf / cli / in al, P / or|and al, m / out P, al
    / popf` (9 bytes) is written six times (`hbm_dosrun` 3670; `hbm_wake`
    5359, 5403, 5432, 5486, 5587 - the last does both PICs inside one
    cli). A helper taking AH = the AND mask and AL = the OR mask per port
    (`hbm_m21`, `hbm_mA1`, about 14 bytes each with a shared tail) makes a
    site `mov ax, imm / call` (6). est. -10 to -15. Keep the order of the
    two writes at 5587 and the IF state.
18. `hbm_wake` `.clk` (5124): the ten clock bytes by `es lodsb / mov [di],
    al / inc di / loop`; with `push ds / pop es` swapped (`DS = stage, ES =
    kernel`) it is `mov cx, 5 / rep movsw` - but DS must come back before
    the next kernel read; est. -3. `hbm_dosrun`'s `.hbclk` is the mirror.
19. `hbm_res` (2938-2965) and `hbm_xres` (4792-4805) stage the same cells
    with the same instructions (the clock's five words, `HS_DOSCODE`,
    `HS_KSEG`, `HS_DOSAKB`, `HS_TICK0` = -1: about 35 bytes each). One
    subroutine `hbm_stgclk` (ES = the stage) called by both: est. -30
    kern_mega, 0 kern_big (one caller there unless `hbm_res` calls it too,
    then -0). Check DI on exit (`hbm_res` does not read it after).

**kern_mega's protected-mode family (`hbm_x*`, PM only, so `cpu 286` is
legal here as the file already uses it - x286.md)**

20. `hbm_xwrite` `.run` (4500): `mega_hbs`/`mega_hbr` loaded word by word
    from the list through ES (`mov ax, [es:si+4] / mov [mega_hbs], ax` x4,
    28 bytes): `push ds / push es / pop ds / pop es`-style swap and four
    `movsw` - megados.inc lays `mega_hbs`, `mega_hbr` (check adjacency and
    assert it). est. -14. (msp3/moddisk DEFERRED 4.)
21. `hbm_xwrite` `.take`: `mega_hbs` copied to `mega_xsrc` (2 words) and
    `mega_hbbl + [mega_hbf]` to `mega_xdst`: `mov si, mega_hbs / mov di,
    mega_xsrc / movsw / movsw` if ES = DS = kernel there (ES is the bounce:
    no). est. -4, needs care.
22. `hbm_xplan` (4284): `mov word [es:di], 0` then `add di, MPK_CPYSZ -
    10`; `xor ax, ax / stosw`-shaped runs; the two `shl ax, 10 / shr dx,
    6` conversions (KB to bytes, twice) as one local routine. est. -10.
23. `hbm_xruns` `.go`: four compares of the list against `mega_tbllin` and
    `mega_ldtend + MEGA_TBL_TAIL`: `mov di / cmpsw` pairs with ES the
    scratch. est. -8.
24. `hbm_xres`: `mov ax, 0xB800 / cmp byte [vid_kind], VID_HERC / jne /
    mov ax, 0xB000` is NOT `hbm_stageseg` on kern_mega (that answers a
    SELECTOR, this the real segment) - do not merge.
25. `hbm_xres` `.hd` and `.rl`, `hbm_xwrite` `.hd`: three copies of "four
    `movsw`, then step the other pointer by `MPK_CPYSZ - 8`, `loop`": one
    local routine with the step in a register. est. -12.
26. `hbm_xsum` (4399): `inc si / inc si` inside the loop - `lodsw` with DS
    = the bounce (`add ax, [si]` becomes `lodsw`-free?) no: AX is the sum.
    Leave.
27. `hbm_xwconv` (4164): `hbm_nimg` is called four times, each followed by
    setting ES:BX and CX = HBX_CHUNK; `push`/`pop` pairs around it. est.
    -8, PM only, needs the 286 Bochs rows.

**The stubs (copied into the text page; nothing of the kernel is alive)**

28. `kds_stub` (5823) and `hbs_stub` (hbstub.inc): the extent's three
    words are loaded `mov ax, [si] / mov [HS_LBA], ax` x3 (17 bytes) where
    HS_LBA, HS_LBA+2, HS_LEFT are adjacent: `push ds / pop es / mov di,
    HS_LBA / movsw x3` (8 bytes), and SI is then already past the extent,
    so `.nextext`'s `add si, HS_XSTRIDE` (3) goes. ES is reloaded before
    every read. est. -12 a stub, both kernels. **hbstub.inc is also
    `kerndos/kdresume.inc`'s** (kern_dos, a part of DOS.O88): it must keep
    building and the note must say what it did to it (`make` builds
    DOS.O88; compare `build/kerndos.bin`).
29. The two stubs carry the same ~150-byte reader (CHS of an LBA, the
    track/extent/DMA-page caps, three tries with a reset). One reader
    with a hook for "where does sector k go" would take ~120 bytes off
    the image (est.) and less off the file (LZ4 already matches the
    repeat). The most delicate code in the module, shared with kern_dos,
    run on no kernel: DEFERRED, not a checkpoint item.
30. `kds_stub` `.extent: or cx, cx / jz .expand` with `push cx ... pop cx
    / dec cx / jmp .extent`: `jcxz`, and the count kept in a stage cell or
    by `loop`. est. -3 a stub.
31. Both stubs' `.fail` tails (the cursor to row 8, the teletype loop, a
    key, `int 19h`) are the same 30 bytes in each, and `hbm_tty` is a
    third teletype loop - but each runs from a different copy of itself.
    Nothing to share without idea 29.

**Data**

32. `hbm_lines_ask`/`hbm_lines_busy` (12 bytes of pointer tables) against
    the four strings being consecutive NUL strings: walk the strings
    instead of a table (the ASK face is a1, a2, a3 in a row; end on a
    double NUL). est. -8, and it needs one more NUL. Cold.
33. `modh_e_*`: seven `call x / retf` entries (28 bytes). `modh_e_kinit`'s
    body is `mov byte [hb_down], 0 / ret`: the entry can BE the body
    (`mov byte [hb_down], 0 / retf`, -4). `hbm_open`, `hbm_perform`: a
    body with no near caller can end in `retf` and be the entry (SPEC.md
    2.6.1) - `hbm_perform` cannot (every exit is `mov sp, [hb_sp] / ret`
    over a near frame), `hbm_open` can (-4), the callbacks can once idea 3
    has taken their frames (-4 each, `hbm_paint` excepted: `hbm_repaint`
    near-calls it).
34. `hbm_nimg`/`hbm_nptr`/`hbm_nset` (23 bytes): `mov ax, 'IM' / mov dl,
    'G'` against `mov ax, 'PT' / mov dl, 'R'` - a SKIP byte cannot jump 5
    bytes; leave.

## REFUSED

1. **`HBGC` in `hbm_extat`'s loop** (-6): a per-cluster cycle cost I could
   not put under 1% on a 512-byte-cluster volume (idea 12).
2. **`cs lodsb` for `.knk`'s `mov al, [cs:si] / inc si`** (-2): it would
   lean on DF = 0 across a dozen kernel calls since `hbm_wake`'s `cld`; the
   owner's decline of dropping defensive `cld`s is the same question.
3. **The rare door for the file cells** (`dwf_dskw_write`, `_read`,
   `_delete`: `KDOOR` would be 3 bytes for 5): they are RN entries, whose
   door STAGES the name at DS:SI into `api_name` first - a different call.
4. **New `RDENT`s for the wake's targets** (`vid_setmode`, `menu_force`,
   ...): two resident bytes each to save two module bytes a site.
5. **`megapark.inc` and `megares.inc`**: in my module's section, but the
   brief gives both files to mega-g by name. Not edited: CROSS-FILE.
6. **`DRV_ATTACH`'s body** (driver.inc 4018, expanded as `hdl_*`, about 300
   bytes of HIBER.DRV): its text sits under `section .modc`, so it is
   m-ctrl's, and it is expanded in three images. Read, not edited.

## READ / NOT READ

Read closely, every line: hiber.inc 1-935 (the resident half, for its
callers' contracts) and 936-4130 (`hbm_p2rd` .. `hbm_xcap`), 4130-4890
(the `hbm_x*` family), 4890-5795 (`hbm_vxchk`, `hbm_vxoff`, `hbm_wake`),
5797-6368 (`kds_stub`, `kds_expand`, the data, the bss); `hbstage.inc`;
`hbstub.inc`; `megapark.inc` whole; kernel.asm's KSEG/CSEG/CSDO/KGO_PAIR/
KDOOR/rare-door; wm.inc's `wm_pkgcall` and paint site; ui.inc's three
callback dispatch sites; mouse.inc's `mou_p2cw/dw/wcmd`, `mou_pall`;
memory.inc's `mem_free_x` header; SPEC.md 87 whole, 2.8 to 2.8.3.

Read once, not line by line: `megares.inc` 1-200; `DRV_ATTACH` (driver.inc
4018-4330).

NOT read: `hbmark.inc` (DOSR_MARK only, a knob: not shipped);
`megares.inc` 200-578; `FONT_PICK`/`FONT_TIMERS` (font.inc, gfx's - 36
bytes of them land in `.modh` as `hbf_time`/`hbf_pit`); the callees'
bodies behind most far calls (`dsk_clus2lba_x`, `dsk_next_clus_x`,
`drv_call`, `vid_setmode` ...) beyond their headers; `kerndos/kdresume.inc`.

## WANTS THE OWNER

1. Idea 12: `hbm_extat`'s two per-cluster calls by the hop: -6 bytes for
   +32 ms (2KB clusters) to +129 ms (512-byte clusters) a resume on a
   4.77 MHz 8088, by hand count.
2. msp3/moddisk's standing item (a near CSDO door in HIBER.DRV on
   kern_mega: the image shrinks, the packed file grows) is unchanged.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **`megapark.inc` (mega-g), `mpk_stub`'s wake check, lines 76-82**: `cmp
   ax, mega_dwake / je .pchk / cmp ax, mega_hbwake / je .cells / .badc: jmp
   .bad`. megados.inc 1367 stores `mega_dwake` into `MPK_C_WAKE` and calls
   it "the only wake"; the hibernate's resume has not come through the park
   stub since MC4.1 (b) (megares.inc's tail jumps to `mega_hbwake` itself),
   and megapark.inc's own header says so. So the `mega_hbwake` arm is dead:
   `cmp ax, mega_dwake / jne .badc` and the fall into `.pchk`. est. -5 to
   -7 of HIBER.DRV on kern_mega. Check `MPK_NCPY`'s loop too: SPEC.md 87.9
   says the copies were the staged resume's "(0 on a park)" - but the
   comment at `.cpy` lists a runs park's later runs and the HMA's 64KB, so
   it is probably live; read megados.inc's writers of `MPK_NCPY`.
2. **`megares.inc` (mega-g)**: 670 bytes of HIBER.DRV on kern_mega that no
   size pass has read as a module's bytes (msp3's megados agent owned it as
   a file). `mr_read` (198) is hbstub's CHS reader a third time.
3. **`DRV_ATTACH` (driver.inc 4018, m-ctrl's text, three images)**:
   `%1_publish`'s `.copy` loop (`mov ax, [es:si] / mov [di], ax / inc si x2
   / inc di x2 / loop`, 12 bytes) is `rep movsw` with DS and ES exchanged
   around it. est. -3 an image (CTRL.DRV, HIBER.DRV, `.boot3`).
   `%1_tier` banks eight registers for a driver's far call: leave.
4. **core (hiber.inc's resident half)**: nothing in this batch lets a
   resident byte go. If idea 33 makes `hbm_open` a far body, `hbf_open`'s
   `call far [HBFP + HBE_OPEN*4] / retf` could be a `jmp far` (-1 `.cold`).
5. **`tests/cswrites.txt`** (shared): idea 13 would lower hiber.inc's pair
   count by one; the coordinator sets it.

## ROWS TO RUN (named, not run)

For the IN HAND batch, and for any of ideas 1-19 and 28-33:

* kern_big, MartyPC: `hibernate`, `hibernatedrv`, `hibernatem`, `hibsumok`,
  `hibsumbad`, `hdhiber`, `p2hiber`, `kbdlayouthiber`, `stikhiber`,
  `win16hiber`, `mcgahiber`; QEMU: `hmahiber` (the HMA pool's claim, item
  7), `vesahiber`, `boxhiberext`.
* the DOS handoff and its live return (items 2, 3, 5: the 8042 and the
  wheel): `doscom`, `dosexe`, `dosexec`, `dosfile`, `dosirq`, `dosext`.
* kern_mega (Bochs): `megahiber`, `megahibfull`, `megap2hiber`,
  `megakbtrip`, `megadosp`, `megarmb286`, and `mega-hib*` in
  `tests/megaport.txt`.
* 86Box (`tests/box86port.txt`): `box-hibernate*`, `box-p2hiber` - the PS/2
  re-arm of `hbm_wake` on a real 8042 model, and a 286's reset path for the
  kern_mega resume (`vm/286-*`, docs/86BOX.md). The 286 reset path itself
  is megares.inc's and megados.inc's; nothing in this batch changes a byte
  the stub or the reset landing runs.
* `hotpar` is not touched (no hot routine is in `.modh`).

No change adds an `int 13h` call: the boot's probe is resident code this
pass did not edit, and the module's disk calls are the same calls.

## DEFECTS FOUND

None so far.
