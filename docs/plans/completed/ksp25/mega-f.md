# ksp25 agent "mega-f" - images, regions, OSAPI_SEG and claim pairs above 1MB

## LANDED (by the landing agent; this section wins over what follows)

The defect fix (TAKEN 1) is committed: `mega_wset` no longer calls `mega_bown`
with DS on the tables' tail, where its `inst_tab` read is past the segment's
limit - a #GP in the kernel when a BOUND window is re-aimed into a conventional
claim the package made itself. 0 bytes (one byte shorter, one parity pad).
Re-read: both callers pop BX, and `mega_wbind` already runs with DS = KDATA at
its other site. Gates: `make mega`, `make`, stkbalance 0, ovlchk, checkdocs.

Kernel size pass 25 (BRIEF.md), agent **mega-f**: `kernel/mega.inc` lines
12524-15273 at the base `f04724c0a`, from `mega_imghif`'s `section .text` to
the line above the `SEG_FLAT32 / SEG_CALL32` banner. Branch `ksp25-mega-f`.
Every line is inside `%ifdef KERN_MEGA`: no other kernel assembles any of it.

**This note was written at the coordinator's CHECKPOINT** (the owner's
instruction, 2027-01-01): the range was read in full and priced, one defect
was found and fixed, and the pass was stopped before the savings were built.
**The IDEAS list below is the product**: about 310 bytes of `.mega` and
`.cold`, each with the concrete change and what must be checked. A successor
can start from it cold; the harness that proves them is saved beside it.

## BASE AND TIP

`python3 /home/user/ksp25/bin/secs.py mega`, base and tip (the figures move
only by the defect fix: `.mega` 0, one byte held as a PARITY pad):

| kern_mega | `.text` | `.bss` | `.cold` | `.lowbss` | `.vgabuf` | `.mega` | all |
|---|---:|---:|---:|---:|---:|---:|---:|
| base `f04724c0a` | 45,328 | 5,240 | 50,162 | 5,600 | 336 | 23,152 | 129,818 |
| tip | 45,328 | 5,240 | 50,162 | 5,600 | 336 | 23,152 | 129,818 |

kern_big, kern_small and kern_emu assemble none of this range and are
unchanged.

What the range is, at the base (symbol spans off the map): 3,736 bytes of
`.mega`, 306 of `.cold` (`mega_segty`, `mega_npx`) and 22 of `.text`
(`mega_dklibfree`, `mega_pic_pmf`) plus the `.text` data cells.

## TAKEN

1. **DEFECT FIX (its own commit): `mega_wset` called `mega_bown` with DS =
   the tables' tail.** See DEFECTS FOUND. `mega_wset` 84 -> 83 bytes and a
   one-byte PARITY pad after its `.ans` return, so `.mega` is 0 and every
   routine after it stays at an even shift (the pad is one byte any later
   odd saving between `mega_wset` and `mega_segaim` can take back).

Nothing else is committed. Everything below IDEAS is priced, not built.

## IN HAND

**At this checkpoint commit the defect fix (TAKEN 1) is in the tree and not
yet committed**: `kernel/mega.inc`, `mega_wset` only. It assembles, the
harness has shown it (DEFECTS FOUND), and it is not gated yet; its PARITY
pad is not written yet. `/home/user/ksp25/handoff/mega-f-wip.patch` is that
edit. Nothing else is uncommitted.

**The harness** is saved at `/home/user/ksp25/handoff/mega-f-harness/`
(`emu.py`, `world.py`, `diff.py`, and `lst.sh`/`rsz.py`/`dump.py`):

* `lst.sh <tree> <tag>` assembles kern_mega with a listing and a map into
  the scratch directory (`<tag>.bin/.map/.lst`).
* `emu.py` loads such a kernel into unicorn in **16-bit protected mode**:
  a GDT with the kernel's own selector values (`MEGA_SEL_*`, `KERNEL_SEG`,
  `LOW_SEG`, `COLD_SEG`), an LDT on the same table, `.text`, `.cold` and
  `.mega` at bases of their own, SS = `LOW_SEG`. A routine is called by name,
  near or far, and stops on a `hlt` at its return.
* `world.py` builds a random but structured world: pool blocks, conventional
  claims with their `mem_sel` pairs, regions, SUBs, SUBC pairs, handles,
  tiles, bound and unbound windows, `mega_ustab` rows, instances, driver rows.
* `diff.py <base-tag> <tip-tag> [n] [regex]` runs 60 entry points (every
  OSAPI_SEG verb through `mega_segf`, and each routine of the range by name)
  in both kernels from the same world and compares registers, CF, and every
  byte written outside the stack. The claim doors, `mx_alloc`, `mx_free` and
  `mega_ivt_sync` are native stubs that record their arguments.
* `diff.py base base 25` is the sanity run: 0 mismatches, and two faults
  that are the kernel's own behaviour (a `pop es` of a selector just freed).
* **Two things it cannot see**: unicorn, like QEMU, checks NO SEGMENT LIMIT,
  so a read past a limit returns memory instead of #GP; and stack DEPTH is
  not measured. `mega_npx` has no case yet (it needs a CPU frame pushed and
  two stop addresses).

## IDEAS

All `.mega` unless marked; all kern_mega only. Bytes are estimates counted
off the base listing (est.), not assembled. "Depth" is stack bytes under the
routine's entry. The order is roughly by value.

### A. Images and regions (lines 12524-12780)

1. **`mega_imghif` + `mega_imgpair` + `mega_pkghif` as one flow, est. -25 to
   -28** (175 bytes at the base). warm (a launch).
   * Write `mega_imgpair` in at its two calls as a shared middle `.pair`:
     both fronts compute AX = the KB and SI = the pair's bytes, then meet.
   * Keep the source in DI (not BP) and the paragraphs still to copy in BP
     (0 for the one-segment case): `mega_claimf` keeps DI, `mx_lcopy` keeps BP.
   * On the claim's refusal `push dx` BEFORE the `jc`, and jump to `.done`:
     `.done`'s `pop ax` drops it and its `dec byte [sch_lock]` undoes the
     `inc`. This needs "AX spent on CF = 1", which is already true (AX is the
     KB there today) and both callers allow (`drv_hi_move` pops its own AX,
     `ld_hi` clobbers AX).
   * One copy loop: `or bp, bp / jz .go / .c: mov cx, 0x800 / cmp bp, cx /
     jae .f / mov cx, bp / .f: sub bp, cx / shl cx, 4 / .go: call mx_lcopy /
     [the four adds] / or bp, bp / jnz .c`. The one-segment case enters at
     `.go` with BP = 0, so it pays four dead adds (about 40 clocks a launch).
   * `add word [mega_xsrc], 0x8000` is `add byte [mega_xsrc+1], 0x80` (CF is
     the same bit), -1 each, -2.
   * 64KB: `inc cx / and cx, -2` (83 E1 FE, the same size as `and cl`) sets
     ZF for the whole word, so `mov si, cx / jnz .e / dec cx / dec cx` gives
     FFFEh with no second test (-2 against `or cx, cx / jnz / mov cx, 0xFFFE`).
   * The two fronts can share their five pushes with CF as the mark
     (`cmp si, 1` in `mega_pkghif`, `stc` in `mega_imghif`, `jnc .huge` after
     the pushes), est. -3 more.
   * Check: the frame is the same six words on both paths; `.done` is within
     a short jump of the `jc`; the harness's `mega_pkghif` and `mega_imghif`
     cases (CX = 1, FDFFh, FE00h, FFFEh, FFFFh, and the keep over 64KB).
   * Ruled out: one chunk loop in PARAGRAPHS for both (msp3 REFUSED: the
     64KB case would copy two bytes past FFFEh). Passing CX = FFFFh to
     `mx_lcopy` (it halves CX) is -1 more but outside its stated contract.
2. **`mega_pkghifree`'s walk, est. -6.** cold.
   * The in-block test `cmp dl, bh / ja / jb / cmp ax, di / jae` (10 bytes)
     is `sub ax, di / sbb dl, bh / jnc .dn` (6): AX and DL are scratch there.
   * The pair's own two entries: `cmp si, bp / je / lea ax, [si+8] / cmp ax,
     bp / je` (11) is `mov ax, bp / sub ax, si / and ax, -9 / jz .dn` (9).
3. **`mega_rgnblk`, est. -8** (55 -> 47). warm.
   * `.f: mov cx, [es:si+MX_KB] / jcxz .n / cmp [es:si+MX_OWN], bl / jne .n /
     cmp [es:si+MX_OFF], ax / je .y / .n: sub si, MX_BLKSZ / jnz .f / stc /
     .y: pop es`. CX holds the KB at the hit, so `.y`'s load, the `jmp short
     .nf` and the CLC_OR_STC go. The `je` arrives CF = 0.
   * CX is spent on a refusal: the header already says so, and all five
     callers (`mega_pkghifree`, `mega_subsegf`, `mega_seglow` twice,
     `mega_drvlow` twice) were read: none reads CX after CF = 1.
4. **`mega_seglow`, est. -12.** cold (SEG_LOW, once a bracket).
   * The KB in DI (`mov di, cx`, `cmp cx, di`) instead of `[bp+8]`: -2.
     `mem_claim_hi_x` keeps SI and DI (it pushes both).
   * After the compare CX still IS the KB and DI is free: `mov di, si` holds
     the pool entry (-1 against `mov [bp-2], si`), `.got` is `xchg ax, cx`
     (-2), `.rx` writes `[es:di+MX_KB]` with no reload (-3). The one scratch
     word (`push ax` at entry, `pop ax` at the unwind) goes: -2.
   * `mov ax, [bp+0]` is `mov ax, es` (-1): nothing between changes ES.
   * `pop dx / jc .back / cmp byte [mega_xdst+2], 0x10 / jb .got` is `jc .bp /
     cmp dl, 0x10 / cmc / .bp: pop dx / jnc .got` (-1).
   * Check: the refusals still answer CF = 1 (msp3's final-pass defect was
     exactly here: no flag write after the `stc`); the harness's `segf_14`.
5. **`mega_mvblk`, est. -1**: `mov ax, 0xFFFE` after `shl ax, 10 / jnz` is
   `dec ax / dec ax`.
6. **`mega_drvlow`, est. -8.** cold (FSXF_PREP).
   * The first KB in BH (`mov bh, cl / mov bl, MX_KDRV`, then `cmp cl, bh`):
     the `push cx / pop bx / push bx / pop bx` go, -2. A driver image's block
     is 64KB at most, so the KB is a byte; say so at the site.
   * The pool entry in BX across `mega_mselset` (which keeps BX): `mov bx,
     si` and `[es:bx+MX_KB]`, -2 (no `mov cx, si` / `mov si, cx`).
   * One `dec byte [sch_lock]`: the success path ends `clc / .u: dec byte
     [sch_lock] / .no: popa / ret`, `.back` ends `stc / jmp short .u`, and the
     two early `jc .no` arrive CF = 1 already. -4.
7. **`mega_drvup` with `mega_drvivt` written in, est. -24.** cold (an
   instance's end).
   * **`mov ax, dx / call MEGA_SEL_CODE:mega_ishif / jnc .n` is dead, -9.** A
     `mem_sel` row's selector is always based BELOW 1MB (a row is a
     conventional record's pair, or the pair `mega_mselset` wrote after
     `mega_mvblk` brought its block down, and `mega_drvup` clears the row
     under `cli` when it goes up), so `mega_mselof` already refuses every
     driver `mega_ishif` passes by. Cost: `mega_mselof`'s 32-row walk for each
     driver above 1MB at each instance end, about 1,000 clocks a driver.
     Check the invariant against `mega_mpsyncf` and every writer of `mem_sel`
     before taking it.
   * `shl ax, 10 / xor dx, dx` is `call mega_kblin` (megados.inc, `.mega`),
     -2, **and it fixes a latent zero**: a 64KB image is 0 bytes there today.
   * `mov ax, [ss:si+MC_SEG]` ... `mov word [es:di], 0 / and word
     [ss:si+MC_SEG], 0` is `xor ax, ax / pushf / cli / mov [es:di], ax / xchg
     ax, [ss:si+MC_SEG] / popf`, -4.
   * `mega_drvivt` has one caller and `mega_drvup` is `pusha`'d: written in,
     its `pusha / push es / pop es / popa` and the call go and its tail jump
     becomes `call mega_ivt_sync` (which keeps every register), -7.
   * Its cell test is `scasw` (ES:DI, DF = 0: `mega_mvblk`'s `mx_lcopy` has
     just ended in `cld`), -2.

### B. OSAPI_SEG (lines 12883-13183)

8. **The dispatch with BX on the stack, est. -8 here and -6 more
   cross-file.** hot for SEG_AIM: FASTER.
   * `mega_segf`: `cmp bl, SEG_CALL32 / ja .bad / push bx / mov bh, 0 / add
     bx, bx / jmp [cs:mega_segtab+bx]` (15 bytes against 23). Every body is
     entered with the caller's BX pushed and BX = the verb x 2.
   * `tools/stkbalance.py` FOLLOWS a `jmp [table + reg]` into its `dw` arms
     at the dispatch's depth (its JMPTAB rule), so the arms are walked at +1
     and the STKBALANCE-OK pragma on `mega_segf` goes.
   * The bodies that push BX first drop their push: `.typej`, `.lend`,
     `mega_segaim`, `mega_segh` (-1 each); `.w`, `.at`, `.sub`, `.bw` and
     `mega_segtile` with their frame reordered BX-deepest (-1 each, see 9).
     `.free` loses its inner `push bx / pop bx` and gains one `pop bx` (-1).
     `.lin`, `.real` and `mega_seglow` gain a `pop bx` (+1 each).
   * `.sub` and `.w` read the verb x 2: `.sub`'s `shl bh, 2` is `shl bl, 1`
     (-1, and see 10), `.w` compares with `SEG_WIN * 2`.
   * `mega_segflat32` and `mega_segcall32` are mega-g's and have exits before
     any push: two stubs here, `pop bx / jmp mega_segflat32` (4 bytes each,
     +8). CROSS-FILE: a `pop bx` at each body's entry instead is -6.
   * SEG_AIM: `push bp / mov bp, sp / xchg bx, [bp+2] / pop bp / ret` and the
     body's `push bx` go, about 18 clocks fewer on a 286.
   * Check: every arm of `mega_segtab`, each exit; the harness's seventeen
     `segf_NN` cases.
9. **`add sp, 2` as a junk `pop`, est. -8.** cold tails.
   * `mega_segfv`'s refusal tail: with the frame BX-deepest (`push bx / push
     ax / push cx / push si / push di`) the caller's AX goes by `pop bx` and
     the real `pop bx` follows: -2. `.sdat` pops `ax` then `bx`.
   * `mega_segtile`: the same reorder, -2 at the refusal; and the success
     tail's `add sp, 2 / pop es / pop bp` is `pop bp / pop es / pop bp`, -2.
     **Never pop the junk into ES**: it is the caller's DX, unvalidated.
   * `mega_segh`'s refusal: `pop dx / add sp, 2 / pop di` is `pop dx / pop di
     / pop di`, -2 (the shape msp3's fix gave `mega_segaim`).
   * A junk `pop` writes no flag, so the `stc` placement is free.
10. **`.sub` (SEG_SUB and SEG_SUBC), est. -23.** cold to warm.
    * The access byte in BL, never BH: `shl bl, 2 / add bl, 0x92 - SEG_SUB *
      4`, and `.snb` compares BL. `mov bh, bl` and `mov bl, bh` go: -4.
      `mega_segown` rewrites BL on the window path, after `.snb`'s compare.
    * **The reach is `call mega_mpbase.lim`** (a new label on `mega_mpbase`'s
      `cmp cx, 0x1000 / jb / mov cx, 0x1000 / shl cx, 4 / dec cx / ret`):
      min(P, 1000h) x 16 - 1 equals the base's `min(P - 1, FFFh) x 16 + 15`
      for every P, 0 included (0 -> FFFFh). And CX still holds the paragraphs
      there (`mega_selbase` and `mega_padd` keep CX), so `mov di, cx` and
      `mov cx, di` go too: 20 bytes become 3, -17.
    * `mov si, ax` before `mov ax, dx` is `xchg ax, si`: -1 (also `.at`, and
      `mega_segtile`).
    * The find-or-make tail: see 12.
11. **`.at` (SEG_AT), est. -6.** warm (a walk's re-aim).
    `xchg ax, si / mov ax, dx / call mega_selbase / jc .atno / push cx / push
    dx / push ax / call mega_padd / mov cx, 0xFFFF / pop si / pop di / call
    mega_bfmap / pop si / jc .atno`: CX (the window) rides the stack and DI
    is no temp. Faster.
12. **`mega_dfind` as find-OR-MAKE, est. -25 in all.** cold.
    * Both callers (`.sub` and `mega_subsegf`) follow it with the same 27
      bytes: `cmp bl, 0x92` / `mega_ldt_alloc` or `mega_ldt_alloc2` / `add
      ax, 8` for a pair. Move that into `mega_dfind` AFTER its `pop es / pop
      di`, so the allocators run at the depth they do today (no stack added).
    * `mega_dfind` 74 -> est. 98; `.sub` -25; `mega_subsegf` -24.
    * New contract: CF = 0 and AX = the DATA selector (a pair's data half);
      CF = 1 none could be made, AX kept. SPEC.md 50.3.6 names `mega_dfind`:
      read it and move its sentence with the code.
13. **`.real`, est. -3**: `push cx` and both `pop cx` are dead
    (`mega_selbase` keeps CX).
14. **`mega_subsegf`, est. -23** (beside 12). cold.
    * `mov si, bp / shr si, 12 / shl bp, 4 / add ax, bp / adc dx, si` is `mov
      si, bp / call mega_padd`: -7. Do it at `.sz`, right after `sub cx, bp /
      jbe`, so BP is free after it.
    * Then the length read is `mov bp, sp / mov di, [bp+14]` (-1).
    * `.len`'s 13 bytes are `call mega_mpbase.lim`: -10.
    * `mov bl, 0x92 / test bh, 1 / jz / mov bl, 0x9A` is `mov bl, 0x49 / shr
      bh, 1 / rcl bl, 4` (-2): BH is dead there (`mega_dfind` spends it). Or
      `shr bh, 1 / jnc` for -1 and no cleverness.
    * With about 20 bytes out, `.no2` is in short reach of the four early
      jumps: the `.no: jmp short .no2` trampoline goes, -2.
    * `xchg ax, dx ... add dx, 8 ... mov [bp+12], dx` needs no `xchg`: -1.
15. **`mega_segty` (`.cold`), est. -2**: test the owner INSIDE the walk (`cmp
    [es:di], dx / jne .ln / cmp [es:di+2], bl / je .h`), and `.f` goes.
    Another owner's window falls out of the walk as "not a window" and is
    refused at the HAVL test: a window never has HAVL (`mega_wnew` allocates
    through `mega_ldt_alloc`, which zeroes byte 6).
16. **`mega_bownf` taking a SELECTOR, est. -15 (`.cold` -18, `.mega` +3).**
    The door becomes `call mega_selbase / call mega_bown / retf`. Its only
    callers are `mega_segty` and `mega_npx`, and each reads the base off the
    descriptor by hand first (10 bytes: `mov ax, [es:di+2] / mov dl,
    [es:di+4] / xor dh, dh`). `mega_segty`: `push dx / mov ax, dx / call far
    / pop dx`, -8. `mega_npx`: AX still holds the selector, -10; DX:AX are
    restored by its pops. `mega_npx` pays about 25 clocks on a #NP delivery.
17. **`mega_wfind`, est. -1**: start SI at `mega_wtab - 4` and step at the
    top; the hit is `mov di, [si] / SKIPF2 / .none: xor di, di`. No caller
    reads its flags. Faster (one taken jump a miss, not two).

### C. Windows, blocks and the verbs' helpers (lines 13721-14486)

18. **`mega_segh`, est. -24.** warm (a Windows handle).
    * `.base: xchg ax, si` (AX is still the caller's paragraphs on both ways
      in), and `mov si, [ss:bx+4]` goes: -5.
    * `.re` is `mov si, di / call mega_wset.aim` (17 bytes become 5, -12):
      `.aim` is a new label on `mega_wset`'s re-aim tail (`mov di, si / and
      di, 0xFFF8 / push es / ... / popf / pop es / mov ax, si / clc / ret`),
      which costs `mega_wset` nothing. The depth there goes +4 and stays far
      under `mega_segh`'s deepest (`mega_bclip`).
    * A new handle: `xchg ax, di / mov byte [es:di+6-4], MEGA_HAVL` (-4).
    * One tail for both ends: the refusal ends `pop dx / pop di / stc / jmp
      short .t`, success `pop dx / pop ax / clc / .t: pop di / pop si / pop
      cx / pop bx / retf`: -3.
19. **`mega_segtile`, est. -11** (beside 9).
    * `mov bp, cx / xchg ax, si / jcxz .one`: -3.
    * `.put`'s five stores as `stosw` (`cld` once before the loop): `xchg ax,
      cx / stosw / xchg ax, cx / stosw / mov cl, dl / mov ch, 0xF2 / xchg ax,
      cx / stosw / xchg ax, cx / xor cx, cx / xchg ax, cx / stosw / xchg ax,
      cx`, and `add di, 8` goes: est. -8. CX is scratch there (popped after).
20. **`mega_bown`'s conventional arm through `mega_blkof`, est. -27** (or
    est. -37 for both arms, which costs the pool arm about 200 clocks: two
    `mx_kblin`s - and `mega_npx` reaches it, so that one is WANTS THE OWNER).
    * `mega_blkof` leaves the `mem_tab` RECORD in BX for a claim (`mov bx,
      si` before `mov si, cx`, the same two bytes as `xor bx, bx`).
    * `mega_wbind` then tells a claim by `cmp dx, MEGA_XPOOL >> 16` (+1).
    * `mega_bown.conv`: `cmp bl, 0xC0 / jae .no / mov cx, bx / call
      mega_blkof / jc .no / mov ax, [ss:bx+MC_OWN] / mov bx, cx`, and its own
      26-byte walk and 8-byte shift go. It must then bank DI (+2).
    * Depth: `mega_bown` +2 (the extra push); its callers' deepest chain is
      `mega_wbind` -> `mega_bclip` -> `mega_blkof`, which is deeper still.
    * `mega_blkof`'s walk CANNOT be a called helper: SEG_AIM reaches it (hot).
21. **`mega_bfmap`, est. -8**: `cmp di, dx / jb .left / ja .conv / cmp si, ax
    / jb .left / .conv: sub si, ax / sbb di, dx` is `sub si, ax / sbb di, dx /
    jb .left`. `.left` reads the place from `[bp]` and the end from DX:AX,
    which the subtraction does not touch.
22. **`mega_blkof`, est. -2 and faster**: `push si / pop si` round `mx_inblk`
    go (SI is an output on success, and the conventional arm already spends
    it on a refusal; all four callers pop their own). `clc / jmp short .o`
    and `stc / jmp short .o` become `clc / pop cx / ret` at the same size: a
    taken jump fewer on SEG_AIM.
23. **`mega_bclip`, est. -2**: drop its SI save if `mega_wbind` pushes its
    own set BEFORE calling it. `mega_segtile.put` needs DI kept (it is the
    LDT cursor); no caller needs SI.
24. **`mx_inblk`, est. -4, cycle-neutral or faster.** hot (SEG_AIM).
    `.l: mov cx, [es:si+MX_KB] / jcxz .n / cmp ax, [es:si+MX_OFF] / jb .n /
    add cx, [es:si+MX_OFF] / cmp ax, cx / jb .o`. 286 clocks an entry: free
    13 against 13, a block above the address 22 against 23, below 30 against
    31. Its callers outside the range (`mega_fbown` in mega-a's lines, and
    `mega_segflat32`) read SI and CF only.
25. **`mega_iswin`, est. -8 and faster**: both `or di, di / jz` go. AX is an
    LDT offset at or above `MEGA_LDT_FREE0 * 8`, never 0, so a free row
    (selector 0) cannot match `xor di, ax / and di, 0xFFF8`. Its callers are
    `mega_cdin` and `mx_dfree`; `mega_ldt_free` already walks without the
    test.

### D. Claim pairs and the end of the range (lines 14553-15273)

26. **`mega_mpix`, est. -7 and faster** (msp3 DEFERRED 5 found no form): a
    BYTE divide. `push ax / mov ax, si / sub ax, mem_tab / mov bl, MC_SIZE /
    2 / div bl / add ax, mem_sel / xchg ax, bx / pop ax / ret`. AX is a
    multiple of 10 up to 310, so the quotient fits AL and the remainder in AH
    is 0. Pin `MEM_MAX * 2 <= 255` and `MC_SIZE` even with `%error`. DX is no
    longer touched.
27. **`mega_mpnewf`, est. -2**: `push bx / pop bx` round `mega_mpbase` and
    `mega_ldt_alloc2` are dead (both keep BX).
28. **`mega_mpfreef`, est. -2**: `push dx / pop dx` are dead (nothing it
    calls spends DX).
29. **`mega_mpsyncf`, est. -5**: the two halves by `mega_ldt_alloc2`'s own
    idiom, `stc / .w: [three stores] / lea di, [di-8] / cmc / jnc .w`.
30. **`mega_mpgap`, est. -1**: walk with BP and test with DI (`add di,
    [bp+MC_PARA]` needs no `ss:`).
31. **`mega_dklibf`, est. -1**: the `clc` at `.have` is dead. Both ways in
    are CF = 0: the `jnz` after `or bx, bx`, and the `jc .out` not taken.
32. **`mega_vwalk`, est. -12.** boot and a bracket.
    * `k_vsa` is `vid_tab_end` and `vid_seg` is `k_vsa + 8` today. Walking
      `vid_tab` first, then VSEG's four, arrives at `vid_seg` with no `mov
      di` (-6). Write it under `%if k_vsa == vid_tab_end` so that a layout
      change in viddet.inc costs the bytes and not the build.
      **It changes the ORDER `mega_useg` first meets the segments at the
      switch**, so the video selectors' VALUES move: check no row pins one.
    * The live block's three words and each context's three share one local
      `.three` (`call bx / add di, 20 / call bx / add di, 10 / jmp bx`): -6,
      and the step runs 2 bytes deeper.
33. **The two rebase walks as one routine, est. -26, +2 bytes of stack.**
    `mega_mvblk` and `mega_mpmovef` end in the same 25-byte walk (`mega_cdin`,
    then `sub`/`add` the move). With `mega_mvblk`'s delta computed as
    destination - source in DH:BX both can call one `mega_cdmove`. It puts
    `mega_mpmovef`'s walk 2 bytes deeper on the COMPACTOR's chain (34 under
    its far call, against the copy's 30), which nobody has measured:
    `stkwater` on `megashed` first. See WANTS THE OWNER.
34. **`mega_mselof`, `mega_segown`, `mega_cdfree`, `mega_cdin`, `mega_ishif`,
    `mega_imgnf`, `mega_wnew`, `mega_wslot`, `mega_padd`, `mega_wbind`**:
    read closely, nothing found beyond what is above. `mega_padd`'s header
    says "Clobbers nothing else" and it spends SI (SI >> 12): fix the
    comment when the routine is next touched.

**The sum of 1 to 32 is about 310 bytes** (est.), 33 is 26 more. None adds
an `int 13h` call or a reflected interrupt. Items 8, 22 and 24 make SEG_AIM
faster; nothing above makes a hot path slower.

**Parity.** `tests/unit/t_hotpar.py` gates kern_big and kern_small only, but
msp3 kept kern_mega's hot `.mega` routines at an even shift: check
`mx_inblk`, `mega_blkof`, `mega_segaim`, `mega_rseg`, `mega_useg` and
everything after the range with `tools/os88rdiff.py --hot`, and end the
batch at an even total in `.mega` and in `.cold`.

## REFUSED

* **One re-aim routine for `mega_wset`, `mega_segh` and `mega_mpsyncf`**
  (est. -31): it costs `mega_wset`'s re-aim a call, a second `push es` and a
  nested `pushf`, about 30 clocks on SEG_AT and SEG_WIN, which a walk calls
  per step. Idea 18 gives `mega_segh` the same bytes by calling INTO
  `mega_wset`'s tail, and idea 29 takes `mega_mpsyncf`'s another way.
* **`.lend` through SS instead of ES = `LOW_SEG`** (-6): the author named
  `LOW_SEG` on purpose (SPEC.md 20.18.2: kernel state is never read through
  SS where a program's own stack may be, and SEG_LEND is WIN16's verb).
* **`pusha` / `popa` frames** in `mega_bown`, `mega_bclip`, `mega_wbind`,
  `mega_segfv`'s five-push arms (est. -8 to -17 each): +4 to +6 bytes of
  stack on a package's task slice, which is 128 to 384 bytes. msp3's reason
  stands.
* **A called helper for the `mem_tab` walk in `mega_blkof`**: hot (SEG_AIM).
* **`mega_npx` reading the base through `mega_selbasef` alone** (-5): idea
  16 is the better form of it.
* **msp3's refusals were re-read and stand**: `mega_wfind`/`mega_dfind`
  written into `mega_segf`, `mega_rseg`'s tail, `mega_useg`'s hit path,
  `mega_mselset`'s `clc`, the region's walk through `mega_cdin`.

## READ / NOT READ

**Read closely, with the listing beside the source**: every routine from
`mega_imghif` to `mega_bpcall` (the whole range), and of the callers and
callees outside it `drv_hi_move`, `ld_hi`, `ld_hifree`, `mega_claimf`'s
head, `mem_claim_hi_x`/`mem_claim_x`, `mega_selbase`, `mx_rel`, `mx_kblin`,
`mega_p2lin`, `mega_p2d`, `mega_slotof`, `mega_ldt_alloc`/`alloc2`/`free`,
`mx_free`, `mx_kill`, `mx_unsel`, `mx_dfree`, `mx_lcopy`, `mega_xdescf`,
`mega_ivt_sync`'s head, `mem_mpmove`'s callers in memory.inc, `fsx_rvdn`,
megados.inc's `.xfer`.

**Not read**: the callers of `mega_ishif` in fsx.inc and megainit.inc, the
bodies of `mega_segflat32`/`mega_segcall32` past their heads, `mega_ownerf`,
`drv_row_ixf`, and the knob arms (`MEGA_E9`, `MEGA_DIAG`, `MEGA_TRAPLOG`):
none of the range's knob code was looked at, and no knob build was run.

## WANTS THE OWNER

* **Idea 33** (the two rebase walks as one): -26 bytes for +2 bytes of stack
  on the compactor's deepest kernel chain. Not built.
* **Idea 20's larger form** (`mega_bown` wholly through `mega_blkof`): -10
  more for about 200 clocks on a #NP delivery and on SEG_BWIN. Not built.

## WANTS AN ABI BREAK

None found in this range.

## CROSS-FILE

* **mega-g** (`mega_segflat32`, `mega_segcall32`): with idea 8 a `pop bx` at
  each body's entry replaces two 4-byte stubs, -6. Both bodies also open
  with the same 12-byte 386 test; one copy ahead of the pair is about -10.
* **mega-g** (megados.inc's `mega_dosparkf.xfer`): it is the same copy loop
  `mega_pkghif` needs - DX:AX bytes from `[mega_xsrc]` to `[mega_xdst]`, 32KB
  a call, both cells moved on. Made a global, `mega_pkghif`'s and
  `mega_imghif`'s copies call it: est. -35 here beyond idea 1. It carries
  `MEGA_DPITCK`, MEGADIAG's, which a launch would then tick.
* **mega-e** (`mega_codesel`): `mega_codeself` is a `call / retf` door
  reached by one far JUMP (kernel.asm's `jmp MEGA_SEL_CODE:mega_codeself`).
  If `mega_codesel` has no other near caller, a `retf` body is -4.
* **mega-e** (`mx_kblin`): it returns CF = 0 (`add dx, 0x10` of a small DX)
  and does not say so. Written into its contract, `mega_blkof`'s `clc` goes.
* **mega-e** (`mx_relinst`) and this range's `.lend` both load ES = `LOW_SEG`
  to reach `mega_rs*`: left as they are (REFUSED).
* **drv / load** (`drv_hi_move`, `ld_hi`): idea 1 relies on AX being spent
  when `mega_imghif`/`mega_pkghif` answer CF = 1, which both allow today.
* **msp3's CROSS-FILE items** that name this range still stand: SPEC.md
  names `mega_imghuge`, `mega_rgnconv` and `mega_rgnsubfree`, which are
  `mega_pkghif`, `mega_subsegf` and `mega_pkghifree` now.

## ROWS TO RUN

Named, not run. For the defect fix (and for any of B and C when built):

* `megaxmove`, `megaown`, `megabrdg`, `megabrdg86`, `megarmb`, `megarmb286`,
  `megapixel`, `megapxhuge`, `x3mega`, `vbtmega`, `zbig`;
* the WIN16 rows `win16megabigbmp`, `win16megahugega`, `win16megamemdc`,
  `win16megadgroup`, `win16megactlproc` (WIN16's GlobalReAlloc is the caller
  the fixed path was written for);
* `mega-c64part`, `mega-c64move`, `mega-a2move`.
* **No row reaches the fixed path today**: it needs a BOUND window re-aimed
  (SEG_WIN, SEG_WINL or SEG_AT with the window to re-aim) into a CONVENTIONAL
  claim the package made itself. MEGAXM wants one more step: SEG_BWIN a
  window over a `MEMP_CONV` claim of its own, then SEG_AT it 16 bytes on with
  CX = that window, and the answer must be the SAME selector with CF = 0. At
  the base that step is a kernel #GP on Bochs or a 286 (`FAULT 0D`).
* Bochs or 86Box (`vm/286-mega`), because QEMU checks no segment limit and
  would answer a fresh window where the real CPU faults.

## DEFECTS FOUND

1. **FIXED: `mega_wset` calls `mega_bown` with DS = `MEGA_SEL_MXT`.**
   * **What.** `mega_wset` loads DS = the tables' tail to read its row's
     owner and BOUND bytes, and for a BOUND window it called `mega_bown` and
     `mega_wbind` before putting DS back. `mega_bown`'s conventional arm ends
     in `cmp ax, [bx+inst_tab+I_SPTR]` - the package-segment test added for
     SEG_BWIN on a 1MB machine (KERN-MEGA-PLAN 14.139's follow-up) - which is
     a DS read of `inst_tab`, in the kernel's data at an offset far past the
     tail's limit (`MEGA_MXT_SIZE`).
   * **When.** SEG_WIN, SEG_WINL or SEG_AT re-aiming a BOUND window of the
     caller's to a base inside a conventional claim that is not recorded
     under the bare slot - every claim a package makes itself. WIN16's
     GlobalReAlloc carrying a program's window to another arena is the case
     14.137 wrote the re-bind for; on a machine with little memory above 1MB
     the arena is conventional.
   * **What happens.** On a 286 and on Bochs: #GP in the kernel, `kern_mega
     FAULT 0D`. On QEMU (no limit check): the compare reads whatever lies
     there, fails, and the caller gets a FRESH window instead of its own
     re-aimed - two words naming two descriptors where it asked for one.
   * **The fix.** `cmp [di+2], bl / mov bh, [di+3] / pop ds` and the tests
     after DS is KDATA again. `mega_bown`'s other callers (`.bw`,
     `mega_segty`, `mega_npx`) already hold KDATA. -1 byte, paired with a
     PARITY pad.
   * **How it was shown.** The harness, 400 worlds an entry, base against
     the fix: every OSAPI_SEG verb and `mega_wset` agree in all but the cases
     of exactly this shape, where the base answers a fresh window (unicorn
     reads past the limit, as QEMU does) and the fix answers the caller's own
     window re-aimed. `mega_wset`'s other difference is BH, which it spends
     by contract. No row covers it (ROWS TO RUN).
   * **Siblings searched**: every routine of the range that loads DS
     (`mega_wfind`, `mega_wslot`, `mega_iswin`, `mega_useg`, `.free`) calls
     nothing that reads DS; `mx_relall` (mega-e's) calls `mega_ldt_free`
     under DS = the tail, which reads none.
2. **Latent, not fixed (idea 7): `mega_drvup` sizes a 64KB image as 0
   bytes** (`shl ax, 10` of 64). Such a driver, lent low by FSXF_PREP, is
   asked of `mx_alloc` as 0 bytes when an instance ends. No shipped driver
   is 64KB (`DRV_MAX_KB` is 40), so it cannot fire today.
