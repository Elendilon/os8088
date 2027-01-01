# Kernel size pass 25: disk-b (the FAT window, the read path's second half, the cache, the icon store)

The **disk-b** agent's record. Owned: `kernel/disk.inc` from `dsk_fatw_scan`
(line 6703 at the base) to the end of the file, `kernel/drvvol.inc`,
`kernel/clu.inc`. Branch `ksp25-disk-b`, cut from `f04724c0a` (build 897).
RESIDENT agent. **This is the CHECKPOINT form of the note** (the owner's
instruction, /home/user/ksp25/CHECKPOINT.md): written so that another agent
can take the area over cold. It is updated as items are gated.

No ABI moved: `apps/`, `drivers/`, `tools/abi.lock.json` are untouched. Only
`.cold` moves on every kernel; `.text`, `.bss`, `.lowbss`, `.vga`, `.mega`,
`.ovl`, the boot sections and every module image are byte-identical
(`os88rdiff` shows no other section line). No `int 13h`, drawing call or
reflected interrupt is added anywhere: see each item.

## LANDED (2027-01-01, landing agent land-a) - supersedes TAKEN / IN HAND

All 31 items of IN HAND are TAKEN as written. Assembled (`secs.py`), `.cold`
only: **kern_big -65**, **kern_small -49**, **kern_emu -59**, **kern_mega
-160** (all sections). Every hunk was re-read, and disk-a's branch leaves
`dsk_fatw_want.evict` as item 1 needs it.

The A/Bs marked TO DO are done (`h/misc.py`, base's bytes against the tip's,
every one of kern_big, kern_small and kern_mega that has the routine): 0
differences in 250 trials each of 15 routines on kern_big, 14 on kern_small
and 22 on kern_mega - the FAT32 helpers, the door, FIND, GOTO, PATH, the
window's slots, demote and drop, the whole cache, the icon store and
`drv_find` - and `rchain.py` again at 400 chains a kernel, 0 differences.
Mutants: 20 of 24 caught over the FAT32 helpers and FIND. Gates: the four
makes (fast tier, hotpar, kern_dos inside `make`), stkbalance 0 unbalanced,
checkdocs. **Still owed**: the knob builds named under NOT done
(`FATW_NONE`, `DIRW_ONE`, `FDD_*`) - `buildmatrix` is the row.

## BASE AND TIP

`tools/os88rdiff.py kernel f04724c0a .` (with `-D KERN_SMALL`, `-D KERN_BIG
-D KERN_MEGA`, `-D KERN_BIG -D KERN_EMU`), every item below in the tree:

| kernel | `.cold` base -> with IN HAND | delta |
|---|---:|---:|
| kern_big | 37,461 -> 37,396 | **-65** |
| kern_small | 20,443 -> 20,394 | **-49** |
| kern_emu | 37,325 -> 37,266 | **-59** |
| kern_mega | 50,162 -> 50,002 | **-160** (all sections: -160; `.mega` 0, `MEGA_RESIDENT` unchanged) |

**Hot parity** (`tests/unit/t_hotpar.py`: kern_big and kern_small):
`dsk_next_clus_x` moves by -14 on kern_big and -6 on kern_small, both EVEN;
`dsk_xfer` and `dsk_runcap` are in disk-a's half and do not move by this
work. Nothing hot is behind `dsk_next_clus_x` in `.cold`.

## TAKEN (committed)

Nothing is committed yet at this checkpoint: everything below is IN HAND,
assembled on all four kernels, and saved as
`/home/user/ksp25/handoff/disk-b-wip.patch` (`git apply` on `f04724c0a`).

## IN HAND (in the tree, assembling on all four kernels, not yet gated by `make`)

Figures are per routine, `os88rdiff`. "all" = big, small, emu, mega.
**PROVED** = how equivalence is established so far; **TO DO** = what is left.

### The FAT window and the free count

1. **`dsk_fatw_demote` calls `dsk_fatw_want.evict`** (-5 all): the LIVE arm's
   `call dsk_fatw_evict / mov word [bx+DVOL_MAX*2], FAT_SEG` is that label's
   own three instructions (evict, the store, `or word [bx], -1` - a second
   time, which changes nothing), then its `ret`. Word stores only, AX and IF
   untouched, so it is still legal inside `mem_shed_one`'s cli and the
   compactor's arm still reads AX. PROVED by reading. **CROSS-AGENT**: the
   label is in disk-a's lines (6654-6663, `dsk_fatw_want`); disk-a's branch
   must not have changed what `.evict` .. `.out` does (see CROSS-FILE 1).
2. **`dsk_fatw_slot` refuses with `cmc / jc .r`** (-1 all). CF and ZF as
   before on both answers. Callers read `jc` only (`dsk_fatw_park`, `_pick`,
   `_want`, `_demote`, `_claim`, `_drop`; `dws_hpark` in diskw.inc reads no
   flag and passes a valid index). PROVED by reading every caller.
3. **`dsk_fatw_drop`: `xchg dx, [bx+DVOL_MAX*2]`** without the `add bx` (-2
   big, emu, mega). BX is reloaded (`mov bx, MEM_P_FATW`) before any read.
4. **`dsk_free_clus_x`: the `.slow` loop moved behind `.c12`'s jump** (-6
   big, -6 mega, 0 small and emu). #421's kept count had put `.slow` out of
   the two FAT12 vetoes' short reach on kern_big (NASM spelt each `jcc $+5 /
   jmp near`), and kern_mega kept a `.slowj` relay. Same instructions, moved;
   nothing falls into the block. PROVED by listing (every jump short, same
   targets). The parity partner for items 1-3: `dsk_next_clus_x` is at -14
   (big) and -6 (small).

### kern_mega's FAT32 helpers (all `.cold`, kern_mega only)

5. **`dsk_f32_c2lba`**: `xchg ax, cx` for `mov ax, cx` (-1). CX is popped.
6. **`dsk_f32_clok`: every answer is a compare's own carry** (34 -> 28, -6,
   and fewer instructions a cluster). CF and ZF leave exactly as they did on
   every path (a refusal always had ZF = 0); callers read `jc`/`jnc`
   (`dsk_f32_next`, `dsk_f32_c2lba`, `dsk_f32_cl0`'s callers, `dskw_clok`'s,
   `dskw_alloc32`). TO DO: exhaustive-ish unicorn A/B (harness `h/kh.py`).
7. **`dsk_f32_ent`**: BX (the offset in the sector) from the AL the `shl ax,
   1` already left (43 -> 40, -3; faster).
8. **`dsk_f32_win`** (186 -> 174, -12): the hit arm sits in the clamp's
   shadow (`ja .hit`, short both ways, no `clc`); the index is computed
   BEFORE the read (`sub ax, si / push ax`), so the sector and DX need no
   bank and `.ok`/`.bad` share one tail (`SKIPF1`); the 0FFFFh tests of both
   clamp arms are `inc si / jnz .dec`. On a FAILURE AX is the index where it
   was the sector: no caller reads it (`dsk_f32_ent` pops its own,
   `disk_mount_x` reads CF). Same reads, same LBAs. TO DO: unicorn A/B with
   `dskw_flush_x`/`disk_read_x` stubbed (compare the call log, AX, CF,
   `[dsk_fatw0]`/`[dsk_fatw0h]`), incl. the 0FFFFh starts.
9. **`dsk_f32_fsi`: the three signatures by `scasw`** (132 -> 121, -11). ES =
   SS = LOW_SEG already (it used `repe scasw`). Same conditions, same write.
   TO DO: unicorn A/B (stub `dsk_rd1_x`/`dsk_wr1_x`).
10. **`dsk_farok`: the volume's bit shifted out of the mask into CF** (28 ->
    22, -6). Every register kept; CF the only answer (callers: `dsk_fpl_door`
    `jc`, filecp.inc's two `FCPX dsk_farok`). TO DO: exhaustive A/B (BL
    0..255 x mask 0..255 x AX 0/non-0).
11. **`dsk_herew`** (new, 12): "where the calling instance stands", shared by
    `dsk_here16f` (25 -> 17) and `dsk_fpl_door`'s FPL_HERE. **`dsk_fpl_door`**
    (144 -> 131): also one `.name`/`.bad` refusal tail (`SKIPF2` + `cbw`),
    `.arg` joins `.here`'s `clc / jmp`, and the GOTO_Q verb rides in AL
    through the push (`cmp bl`), not via AH. Net -9. TO DO: unicorn A/B over
    the six verbs (stub `ct_cw_mem_disp`, `dsk_chdir_x`, `dsk_goto`,
    `dskw_stat_x`).
12. **`dsk_dirw_start_x`** (kern_mega arm): `call dsk_cltax` for the banked
    `or` (-1).

### The sector cache

13. **`dsk_rah_serve`: the `clc` after `dsk_copy_seg_es` is dead** (-1 all).
    The copy's `shr cx, 1` is the last flag it writes and the count is whole
    sectors (even), so CF = 0; `dsk_copy_seg_x`'s header now says so. Hot
    path: one instruction fewer a served run.
14. **`dsk_rah_pre`**: `mov al, 32 / mul cl` for `mov ax, 32 / mul cx` (-1
    all; the run is at most 63 sectors, asserted); kern_mega: ONE `mov es,
    [dsk_rah_seg]` after `.go` (-4 kern_mega). Once a launch.
15. **`dsk_rah_wr`**: `neg di` for the reload-and-subtract (-2 all; per
    write, faster). PROVED by reading: DI = first - start, its negation is
    start - first.
16. **`dsk_rah_want`**: `mov bx, 288 / mul bx` for `mul cl / mov cl, 5 / shl`
    (-1 all) and `mov [dsk_rah_next], cx` after the flush (CX = 0, -1 all).
    `dsk_rah_flush`'s header now states CX = 0 and CF = 0 on the way out.
17. **`dsk_rah_wanthi`** (kern_mega): `cbw` (-1), `inc byte [dsk_rah_hi]`
    (-1: the one caller reaches it only with the byte 0), `mov [dsk_rah_next],
    cx` (-1).

### The directory walk, FIND, goto, dest, path

18. **`dsk_dirw_get_x`: no `push ax / pop ax` round `dsk_rd1_x`** (-2 all).
    `dsk_c2arm_x` keeps every register and `dsk_xfer`'s KENT frame restores
    AX ("clobbers: nothing but CF"). Per directory sector, faster.
19. **`dsk_dscan`**: `mov al / cbw` for the two FERR words (-1 big, emu, mega).
20. **`dsk_find_x`** (big 136 -> 132, small 181 -> 175, mega 182 -> 177): the
    attribute and flags ride in BX, so the name's `rep movsb` needs no CX
    bank (-2 all); kern_small's raw pointer is SI itself (-2 small); the
    flags word is `mov al, bh / cbw` (-1 all); the final `clc` is kern_mega's
    alone (-1 big, emu, small: CF is 0 there on every path, argued at the
    site); kern_mega's FAR test is `inc ax / jz` and `or word` (-2 mega).
    TO DO: unicorn A/B of the record (as ksp21's), all three kernels.
21. **`dsk_media_ok`**: `[es:bx]` / `[es:bx-1]` with BX = 40h (-3 all).
    Asked at the head of every transfer: 3 bytes less to fetch, faster on the
    8088 (`cmp byte [es:bx], 0` 4 bytes for 6; `test [es:bx-1], al` 4 for 5).
22. **`dsk_goto`** (kern_mega, 109 -> 97, -12): AX is a documented clobber,
    so the FAT32 arm banks nothing and both arms share one store tail `.st`.
23. **`dsk_dest_x`** (kern_small and kern_dos, 26 -> 18, -8): the index
    offset is `lea ax, [bx + DSK_NENT * DSK_DE_STRIDE]` - `[dsk_nmax]` is
    DSK_NENT for ever on a build without DSK_BIGDIR (nothing writes it;
    `grep dsk_nmax kernel/ kerndos/ tests/ tools/`). Flags are kept now.
24. **`dsk_path_x`** (big, emu, mega, -3): `add di, cx / dec di / mov bx, di`
    (-2); the LENGTH is banked and the NUL's +1 only counted (-1). On success
    CF, ZF, SF, OF are as before; **PF and AF are the `inc`'s where they were
    the `dec`'s** (OSAPI_FILE_PATH documents CF; said here so the coordinator
    can veto it).
25. **`dsk_byclus_x`** (kern_mega, 106 -> 97, -9): FstClusHI compared as a
    WORD through AX (banked at the top; `.entry` reloads AL).

### The chain read (H4, per file operation; the per-cluster loop inside)

26. **`dsk_read_chain_x`** (big 212 -> 188, small 129 -> 118, mega 296 ->
    255): the pass asks range, then extend-or-flush, THEN the take, so AX is
    free until the take and is the cluster at the top of the pass from both
    ways in. Out: `.next`'s `mov ax, si` (-2), the dead `xor di, di` (-2),
    `xor cx, cx` for `mov cx, ax / SKIPF2` (-1), `.flush`'s AX bank (-2),
    `.done2`'s `clc` (-1: CF is 0 on every arrival), the scale as `mov ax,
    512 / mul dx / xchg ax, cx` (-3), `[dsk_csk]` read-and-zeroed once into
    DI (`xor ax, ax / xchg al, [dsk_csk] / xchg ax, di`; -10 where there is
    one), the redirected arm's dead `push bp / pop bp` (-2) and `shl bp, 1`
    for FSV_READAT (-1; the assert `FSV_READAT == 2 * FSV_READ` is in
    drvvol.inc, where both are defined); kern_mega: the successor test by
    `inc bp` and a carry into `[dsk_rcph]`, the high words through AX, and
    `.fn32` in front of the tail it falls into.
    **PROVED**: unicorn A/B, base's bytes against the tree's, on kern_big,
    kern_small and kern_mega - **3,000 random chains a kernel** (FAT12/16/32,
    every spc, contiguous / fragmented / looped / corrupt, READ_AT's skip,
    write direction, redirected volume, a failing nth transfer): identical
    CF, AX..BP, `[dsk_chain_end]`, `[dsk_csk]`, `[dsk_lbahi]`, `[dsk_ch]`
    and the whole log of `disk_read_x`/`disk_write_x`/`drv_fs_call`/
    `dsk_next_clus_x`/`fpg_begin`/`fpg_end` calls with their arguments
    (5,005 / 3,017 / 4,322 transfers compared, 0 differences). A planted
    break (`sub cx, di` made `add`) gave 52 and 63 differences of 300.
    **CYCLES** (the routine's own instructions, callees excluded, a 200-
    cluster chain, per cluster, base -> tree): kern_big contiguous 20.2 ->
    19.2 instructions and 41.5 -> 39.4 bytes fetched, fragmented 45.1 -> 41.1
    and 106.2 -> 91.2; kern_small 20.1 -> 19.1 / 41.3 -> 39.2 and 36.1 ->
    33.0 / 73.1 -> 68.1; kern_mega 31.2 -> 25.2 / 70.7 -> 56.6 and 63.1 ->
    52.1 / 159.2 -> 123.2 (FAT32 the same). **Faster on every path**, and the
    transfers are identical in number and arguments.

### The icon store and drvvol.inc

27. **`ico_need`**: its `clc` is the compacting kernels' alone (-1 small).
28. **`ico_add`**: two `mov cl` for `mov cx` (-2 big, emu, mega; -1 small):
    CX is 0 out of the key's `rep movsb`, and `dsk_copy_seg_x` keeps CX.
29. **`ico_body`**: `xchg di, ax` (-1 all; AX is popped next).
30. **`ico_key_doc`**: 0FFh and the slot as one word store (-1 big, emu, mega).
31. **`drv_find`** (drvvol.inc, -4 all): `mov ax, cx / neg dx` IS the answer
    (CF = the high word is not 0); `dskw_stat_x`'s refusal arrives with CF =
    1. Callers (driver.inc 3710, mod.inc 633, hiber.inc through `wm_cbd`)
    read `jc`/`jnc` and AX on success only. On the over-64KB refusal AX is
    the low size word where it was the attribute (a clobber either way).

### What is left before these are committed

* `nice make -j1`, `small`, `emu`, `mega` (none run yet), `stkbalance` base
  against tip over disk.inc and drvvol.inc (item 1's call into another
  routine's local label is the thing to watch), `checkdocs`.
* The unicorn A/Bs marked TO DO (items 6, 8, 9, 10, 11, 20). The harness
  framework is `/home/user/ksp25/scratch/disk-b/h/kh.py` (loads an
  `os88rdiff --keep` image in real mode at the image's own segment values,
  stubs by label, `call()`); `rchain.py` is the worked example;
  `bin/mk.sh big|small|mega` rebuilds `base/` and `new/`.
* SPEC.md: no pinned contract moved that I know of; grep SPEC.md for
  `dsk_fatw_slot`, `dsk_rah_flush`, `dsk_dest`, `dsk_f32_win` before commit.

## IDEAS (priced or noticed, NOT built)

1. **`dsk_rah_rdst` takes the count in CX alone** (`mov dx, cx` at its top):
   `dsk_rah_fill`'s `pop dx / mov [si+RAH_N], ch / mov cx, dx` becomes `mov
   [si+RAH_N], ch / pop cx` (-2) and `dsk_rah_pre` drops its `mov dx, cx`
   (-2) for +2 in the routine: est. **-2** on every RAHINT kernel (all
   four). Cold (once a fill = one int 13h). Check: `dsk_rah_fill`'s epilogue
   pops DX anyway; nothing reads DX between the pick and the call.
2. **`dsk_dirw_start_x` may spend AX** (est. **-2 all**; kern_mega drops its
   `push ax / pop ax`, the others `xor ax, ax` and two register stores for
   two `and word`s). Every one of its eleven call sites writes AX before
   reading it (each is followed by `dsk_dirw_get_x`/`_next_x`, whose output
   is AX, or by a load: disk.inc 4804, 9444, 9611, 10445, 10528; ascw.inc
   294; diskw.inc 1305, 5396; assoc.inc 1949; diskmut.inc 354; filecp.inc
   1398; and `dsk_dirw_cwd`'s two). NOT BUILT because the callers are seven
   agents' and one of them may be leaning on "all registers preserved" in
   this very pass: second-wave material, from the merged tip.
3. **`dsk_rah_pre` on kern_mega: its first two `jne .out` / `je .out` are
   relaxed** (5 bytes each): a relay in front of the entry (the `dsk_fc_bad`
   device, `jmp kretc_bp`, 3 bytes) is est. **-3 kern_mega**; or re-check
   after items 14/IDEA 1 whether `.out` came into short reach (then write
   `short`).
4. **`dsk_find_x` on kern_mega: `jc .fail` after `dsk_dscan` is relaxed** (5
   bytes): no existing jump is in reach; a tail copy is 6. est. 0, noted.
5. **`.ovl` (boot-once, NOT resident)**: the floppy probe at disk.inc
   12412-13007 was read and not touched. Visible: `fdd_put` and `fdd_get`
   each end in two copies of `pop dx / pop cx / (pop ax) / stc|clc / ret`
   (est. -4 each with one tail and a `SKIPF1`/`cmc`); `fdd_res` the same
   (est. -3); `dsk_fdd_probe`'s `mov al, bh / or al, 0x0C / or al,
   [fdd_unit]` appears twice (est. -3 as a local sub); `dsk_fdd_retire`'s
   three `mov byte [bx+n], 0` out of a zeroed AL (est. -3, ksp23 noted it);
   `.keep`/`.seekok`/`.nordy`/`.keepst0` each `mov byte [si+FDU_STEP], n` +
   jump (est. -6 with the code in AL and one store). Total est. **-20 of
   `.ovl`** on kern_big/small/mega. No emulator reaches the slow path
   naturally (`FDDSLOW=1`, `FDDABSENT=1` knobs exist): prove by unicorn.
6. **`dsk_here16f`: `neg word [dsk_ch] / jnc .r / mov dx, -1`** for `cmp
   word / je / mov / stc` (est. -2 kern_mega). It rewrites `[dsk_ch]` (the
   transient high word) on the refusal path; zero-ness is kept. Needs a
   proof that nothing reads `[dsk_ch]` after OSAPI_FILE_HERE returns.
7. **`dsk_docpass`/`dsk_icopass` loop scaffolding**: priced three ways (a
   callback in a register, a shared "next entry" helper, a bottom test):
   0 or worse. Noted so nobody re-prices it.
8. **`dsk_ico_stage`** loads `dsk_ico` three times (`mov di` twice, `mov si`
   once, 9 bytes): no arrangement found that nets a byte; a fresh eye might.
9. **`dsk_free_clus_x`'s `.fsok: mov di, ax / jmp .counted`**: `.counted`
   starts `mov ax, di`. A second label past that `mov` would save the pair
   but costs a near jump of its own (+1). If `.counted` ever comes into
   `je .fsok`'s short reach, -2.
10. **`dsk_fdd_park_x`** (resident, once a session): `pushf / cli ... popf`
    is 3 bytes where `cli ... sti` is 2, but the hard rule forbids the pair.
11. **clu.inc**: macros only, and the sites are other agents'. `CLU_ST` is
    `push word [dsk_ch] / pop word [%1+2]` (8 bytes, 13 sites: disk.inc 1,
    diskmut.inc 5, diskw.inc 6, loader.inc 1); where AX is dead after the
    site `CLU_STX` is 6 (**-2 a site, est. up to -26 kern_mega**, each site
    to be read). `FS_CWD_LD` non-AX form and `LST_HI` (files.inc, 4 + 4
    sites) are the same push/pop pair.
12. **`dsk_rah_find`'s `mov byte [si+RAH_HIT], 1 / clc`** as `or byte
    [si+RAH_HIT], 1` (-1 on every RAHINT kernel): see REFUSED 1 - it is
    +4 clocks on a hot path; WANTS THE OWNER only if 1 byte is worth it.

## REFUSED

1. **`dsk_rah_find`: `or byte [si+RAH_HIT], 1` to drop the `clc`** (-1 all):
   `or` to memory is ~26 clocks against `mov` + `clc`'s ~21.7 on the 8088's
   fetch floor: +4 clocks on a cache VISIT, on the disk-transfer path. The
   speed rule (cycle-neutral or faster there).
2. **`osapi_dsk_cache_x`'s `.bad` through `cmp al, RUNS+1 / cmc / jc`** (-1):
   the refusal's ZF would differ for AL = 8 on a package cell
   (OSAPI_DSK_CACHE). ksp21's precedent (`dsk_path_x`'s `.fail`).
3. **`dsk_dscan`: `dec bp / js .take`** for `or bp, bp / jz .take / dec bp`
   (-2): an ordinal above 8000h (a package's CX to OSAPI_FILE_FIND) would
   answer the FIRST entry where it answers FERR_NOENT. A refusal path changed.
4. **`dsk_dirw_next_x`'s guard as `dec word [dsk_wguard] / js .end`** (-5
   all): diskw.inc's `dskw_dirgrow` reads `[dsk_wguard] == 0` as "the walk
   was capped", and the word would rest at 0FFFFh.
5. **`dsk_fdd_park_x`: DL as the loop counter across `int 13h`**: assumes the
   BIOS keeps DL (ksp21 refused the same assumption in `dsk_xfer`).
6. **`dsk_f32_fsi` + `dsk_farok` + `dsk_vol_add` sharing a "1 shl drive"
   helper** (msp3 DEFERRED 4): `dsk_farok` no longer builds the bit (item
   10), and a helper for `dsk_f32_fsi` alone does not pay.
7. **`dsk_goto`'s OS88_REDIR error tail as a SKIPF2 chain** (as the
   non-REDIR arm has): priced four layouts, every one 8 bytes, as now.
8. **`dsk_rah_redo` falling into `dsk_rah_want` past its prologue** (one
   frame for both, est. -1): the fall-through would run the solve with IF
   still 0 (redo's `cli`), and the flags word is the deepest thing in the
   frame.
9. Pass 21/23/vsp1/msp3's REFUSED lists in these files were read and none is
   re-proposed (`dsk_quiet`/`dsk_keepcwd` by inc/dec, `dsk_fat_ofs_x`'s
   `.bad`, `dsk_ent_zero`, `lz_*`, `dsk_vol_row_x`'s `cmc`, ...).

## READ / NOT READ

READ closely, every routine with its callers (disk.inc, base line numbers):
6703-7009 the FAT window (`dsk_fatw_scan` .. `dsk_fatw_drop`, `dsk_fc_bad`);
7009-7298 `dsk_free_clus_x`; 7319-7374 `dsk_next_clus_x` (hot, untouched);
7376-7825 all of kern_mega's FAT32 helpers and doors; 7857-7956
`dsk_dirw_start_x`/`_next_x`; 8020-8410 the cache's constants, data and the
RAH_PICK/RAH_SCAN macros (hot: read, nothing taken); 8422-8868
`dsk_rah_serve`, `_fill`, `_rdst`, `_pre`, `_flush`, `_wr`; 8893-9352
`dsk_rah_reloc`, `_redo`, `_want`, `_wanthi`, `_land`, `dsk_bnc_want`,
`dsk_rah_dropf`, `osapi_dsk_cache_x`; 9373-9829 `dsk_dirw_get_x`,
`dsk_dscan`, `dsk_find_x`; 9854-10252 `dsk_chdir_x`, `_q_x`, `dsk_mquiet`,
`dsk_media_ok`, `dsk_goto`, `dsk_dest_*`; 10325-10559 `dsk_path_x`,
`dsk_byclus_x`, `dsk_up_x`; 10602-10889 `dsk_read_chain_x`; 10907-11000
`dsk_copy_seg_*`, `dsk_copy_in_x`, `dsk_ncopy`; 11023-11245 `dsk_icopass`,
`dsk_docpass`, `dsk_img16`, `dsk_is_img`; 11263-11318 `dsk_get_dir_x`,
`dsk_ent_ofs`, `dsk_put_dir`; 11478-12248 the icon store (`ico_*`,
`dsk_ico_stage`, `dsk_get_icon_x`); 12256-12386 the far entries and
`dsk_fdd_park_x`; 13009-13350 the data, `.bss` and the module far entries
(a reference census of every cell: none is unread); all of `drvvol.inc` and
`clu.inc`.

READ ONCE, not mined: 12389-13007, the `.ovl` floppy probe (IDEA 5).

NOT done: a second reading of the long routines after the first sweep
(`dsk_docpass`'s compose, `ico_scan`/`ico_add`'s grow arm, `dsk_rah_fill`,
`dsk_rah_want`'s solve, `dsk_bnc_want`); the knob arms (`FATW_NONE`,
`DIRW_ONE`, `FDD_FORCE_ABSENT`, `FDD_NO_FAST`, `NO_FDDPARK`, `NO_FDDPROBE`)
were read as text and not assembled yet - **a private knob build of those is
owed before the merge** (`make BUILD=/home/user/ksp25/scratch/disk-b/k
<KNOB>=1`); kern_dos (`kerndos/kdos.asm` includes disk.inc) has not been
assembled against this tree yet - items 13-16, 18, 21, 23, 26, 31 reach it.

## WANTS THE OWNER

None so far. (`dsk_path_x`'s PF/AF on success, item 24, is stated for the
coordinator rather than asked: drop the -1 half if any flag of a package
cell's answer is to stay bit-identical.)

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

1. **disk-a / coordinator**: IN HAND item 1 calls `dsk_fatw_want.evict`
   (disk.inc ~6654, disk-a's lines, unedited here). It relies on `.evict`
   being: `call dsk_fatw_evict`, `mov word [bx+DVOL_MAX*2], FAT_SEG`, `or
   word [bx], -1`, `ret`, with AX and IF untouched. If disk-a's branch
   changed that tail, restore `dsk_fatw_demote`'s own two instructions (+5).
2. **disk-a** (`dsk_nmax`, disk.inc 1216): on a build without DSK_BIGDIR
   (kern_small, kern_dos) the cell is a constant, DSK_NENT; IN HAND item 23
   stopped reading it. Its other readers (disk.inc 4126, 4836, 4848, 5093;
   files.inc 839) could take the immediate there and the word could go
   (est. -2 `.text` and a byte or two a site, kern_small).
3. **diskw / m-disk / load** (clu.inc's `CLU_ST`, IDEA 11): -2 a site on
   kern_mega where AX is dead after the store.
4. **every caller of `dsk_dirw_start_x`** (IDEA 2): -2 all kernels once the
   merged tip shows no caller reads AX after it.
5. **disk-a** (`dsk_free_clus_x` is mine, but `dskw_find.out` is diskw's):
   nothing to do; noted that `dsk_free_clus_x.out` and `ico_add.fin` both
   jump to diskw.inc's `dskw_find.out` six pops.
6. **coordinator**: this branch is `.cold`-only and EVEN in front of
   `dsk_next_clus_x` on kern_big and kern_small; merged with disk-a's bytes
   in front of `dsk_xfer`/`dsk_runcap`/`dsk_next_clus_x`, `hotpar` is the
   merge's to re-check.

## ROWS TO RUN (named, not run)

* The FAT window and free count (1-4): `fatwpin`, `dirwsize`, `dirwshed`,
  `bigvol`, `zipfree`, `sysfree`, `fcproom`, `stikswap`, `small128`,
  `hibernate`, `megahiber`, `megashed`, `hotpar`.
* kern_mega's FAT32 and doors (5-12, 22, 25): `fat32`, `fat32big`,
  `megacurdisk`, `megahuge`, `megapkg`, `fsckmega`, and their `box-*` twins.
* The cache (13-17): `dirwsize`, `dirwshed`, `ldcost`, `dosbar`, `smalllaunch`,
  `kdcylrun`, `megarsq`, `megahigh`, `hdbounce`, `picomem`, `fdswap`, `lzship`.
* The walk, FIND, goto, dest, path (18-25): `stiknote`, `stiknotesmall`,
  `thewire`, `assocfind`, `pathcost`, `dosdirsw`, `dosopen`, `bigdir`,
  `rdmount`, `imgmount`, `httpmount`, `win16file`, `fcpcopy`, `fcpsmall`,
  `mediadisk`, `dosmedia`, `small128`, `dispclose-small`, `fmarrows`.
* The chain read (26): `ldcost`, `pkgrun`, `lzship`, `lzship-lzb`,
  `smalllaunch`, `wseq`, `wseqinter`, `dskwstage`, `fcpcopy`, `assocopen`,
  `rdmount` (the redirected arm), `rdcz`, `kerndos`, `kdos`, `megahuge`,
  `fat32`, `fat32big`.
* The icon store and `drv_find` (27-31): `icoclip`, `icoshed`, `icogrow`,
  `icostore`, `rdicon`, `assocsweep`, `assocglyph`, `lzdrv`, `lzdrv-nohint`,
  `hibernate`, `ctrlpanel` rows that load a module, `modneed`.

## DEFECTS FOUND

None so far.
