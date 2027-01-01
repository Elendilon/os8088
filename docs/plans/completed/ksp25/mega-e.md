# ksp25 agent "mega-e" - memory above 1MB: the pool, the LDT allocator, the copies

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch, and the rows the note lists as "not
run" were run: `t_b1.py` (mx_copy, mx_free, mx_kill, mx_relall, mx_relinst,
mx_caps, mega_availf, mega_xmself with its no-LDT arm, mx_chk), `t_chk.py` and
`t_lcopy.py`, protected mode, base bytes against tip: 600 states a routine, 0
differ. `mega_a20t` (real mode) is by reading: 86Box's 286 is its check.
Gates: `make`, `make mega`, stkbalance 0, ovlchk, checkdocs.

kern_mega: `.text` -10, `.mega` -160, **all sections -170**; the other kernels
byte-identical.

Kernel size pass 25 (BRIEF.md), KERN_MEGA agent **mega-e**: `kernel/mega.inc`
lines 9024-12523 at the base `f04724c0a` - from the banner "M3: MEMORY ABOVE
1MB" to the line above `mega_imghif`'s `section .text`. Branch
`ksp25-mega-e`. Every line is inside `%ifdef KERN_MEGA`, so kern_big,
kern_small and kern_emu do not assemble any of it.

**This is the CHECKPOINT note** (the owner's instruction, 2027-01-01): it is
written so that another agent can take the area over cold. The IDEAS list
below is every candidate found by reading the whole range; only the first
batch is built. Estimates are labelled est.; figures without the label are
assembled.

## BASE AND TIP

`python3 /home/user/ksp25/bin/secs.py mega`, all sections first:

| kern_mega | `.text` | `.bss` | `.cold` | `.lowbss` | `.mega` | all |
|---|---:|---:|---:|---:|---:|---:|
| base `f04724c0a` | 45,328 | 5,240 | 50,162 | 5,600 | 23,152 | 129,818 |

The tip's row is under TAKEN once the first batch is gated. `.mega` is
kernsize's figure (without the scratch). Nothing in the range is new since
`309fbc47` (`rdiff-mega.txt`: `.mega`'s first moved routine is `fsx_rsndrow`,
past this range), so everything here came from reading.

## TAKEN

None committed at the checkpoint. See IN HAND.

## IN HAND (in the tree, not committed; `/home/user/ksp25/handoff/mega-e-wip.patch`)

The patch assembles (`secs.py mega`: `.text` -10, `.mega` -160, nothing else
moves). State of each hunk:

| hunk | bytes | proved? |
|---|---:|---|
| `mega_xdescf` written through BX, WIN by `push imm` (`.text`) | -6 | harness smoke only; flags kept (needed by the next row) |
| `mx_lcopy`: the direction stays in CF to one `sbb si, si`; BP, its bank and two tests gone; `mx_lcchk`'s frame offsets (MEGATRAP) moved by 2 | -7 | **harness: 300 random copies, both directions, overlapping, identical to the base** |
| `mega_a20t`: XOR holds the answer over the `popf`; BX and its bank gone (`.text`) | -4 | by reading only (real mode; the harness is protected mode) |
| `mx_chk` answers its entry in DI (its `push di`/`pop di` gone), and takes CX = 0 as 65,536 | 0 | **harness: 1,500 states identical** (DI is the only difference) |
| `mega_xmself`: the scan, the two KB sums and the window's bank are `mx_chk`'s | about -95 | **harness: 1,500 states identical**, but the AX = 1 arm (no LDT entry) was not reached: add full-LDT states (`free_ldt_p=0`) |
| `mx_copy`: one length test, BL not reloaded, one `.go` for both directions, SKIPF2 reason chain | about -21 | NOT yet run in the harness |
| `MXT_ESNUL` (new macro) at `mx_free` and `mx_relall` | -11 | NOT yet run |
| `mx_free`: the key compared in CX | -1 | NOT yet run |
| `mx_kill` + `mx_unsel` + `mx_dfree` one body | -9 | NOT yet run |
| `mx_relinst` through SS | -6 | by reading (SS = LOW_SEG in `xm_release_rec`'s teardown) |
| `mx_caps`: KB in CX | -1 | NOT yet run |
| `mega_availf`: `mx_caps` first, no bank, `sbb`/`or` clamp | -3 | NOT yet run |

The harness is in `/home/user/ksp25/handoff/mega-e-harness/` (see THE
HARNESS below). `t_lcopy.py` and `t_chk.py` are the two that exist.

## THE HARNESS (reusable by whoever continues)

`kh.py`: unicorn, **16-bit protected mode** (a `UC_MODE_32` CPU with 16-bit
descriptors: in `UC_MODE_16` unicorn loads API-written segment registers the
real-mode way). `Kern(tree, out)` assembles `kernel.asm` with a `.zprobe`
section (`probe.asm`) that emits the equates, and `Machine(kern)` loads
`.text`, `.cold` and `.mega` behind a GDT and LDT shaped like
`mega_enterf`'s (identity entries, KDATA, WIN, LDTD, MXT, `MEGA_SEL_CODE`,
LOW_SEG as SS). `m.call(name, regs, far=...)` runs a routine to its return
and raises on a fault; `m.hook_ret(name, far, fn)` stubs a callee. `gen.py`
makes random VALID pool states (`mx_tab`, the LDT allocator with runs, SUBs
and strangers, `mega_wtab`), `apply()` writes one into a machine at that
build's own symbol addresses, `snap()`/`diff()` compare the tail, the tables
and the kernel's words. The base is assembled from
`/home/user/ksp25/base/tree` (read only) into scratch. Run from the harness
directory: `python3 t_chk.py <seed> <states>`.

What it cannot do: real mode (`mega_a20*`), the boot-once switch code, and
anything that needs a real 286's faults.

## IDEAS - every candidate, by routine (the most valuable list here)

Tier: HOT = `mx_lcopy`/`mx_copy`/`mx_chk`/`mega_xdescf`/`mega_ldt2ds`/
`mega_ldttwin` (cycle-neutral or faster, 286 clocks); WARM = claim, free and
compaction paths; COLD = boot-once and refusals. "IN HAND" rows are above and
not repeated.

### `.mega`: the pool

1. **`mx_alloc`: `.bpack` is `.norun`** (WARM, est. **-16**). `.bpack` (16
   bytes: `[mega_cpry]` = 1, `mov ax, [mega_mxflr]`, far `mx_packupf`, `jmp
   .bot`) is reached only with `[mega_cpry]` = 0 (the `jne .totake` above
   it), which is exactly `.norun`'s first arm, and `.norun`'s `jmp .top`
   comes back to `.bot` because `mx_dmah` is still set (only `.out` and
   `mega_dmahset` write it; `mx_packupf` does not). `jb .bpack` becomes `jb`
   to a label on the existing `jc .norun` in `.bpage` (CF = 1 at a taken
   `jb`, so that `jc` is taken): zero new bytes. Cost: three taken jumps on
   a path that then compacts the pool.
2. **`mx_alloc`: `.shed` and `.full` one body** (WARM, est. -4..-8): `.shed:
   mov al, 2 / SKIPF2 / .full: mov al, 1 / call mx_shed / jc .fail / mov byte
   [mega_cpry], 0 / jmp .slot`. `[mega_cpry]` is 0 at `.full` already (it is
   reached from `.slot` only), AX is dead at `.slot`, `mx_shed` keeps AX.
   Then `mx_shed` (15 bytes) has ONE call site and is written in (-4).
   `.tonr` keeps `mov al, 2 / jmp short .fail` for the head's two refusals
   (they must not shed).
3. **`mx_alloc`: the two relaxed jumps** (est. -3 each): `jae .full`
   (`7203E9`) and `jne .bot`. With `.nr`/`.full`/`.fail`/`.out` laid out
   ABOVE the entry label (reached by jumps only) both head refusals, `jae
   .full` and the `.tonr` stub become short; `.take`'s `jmp short .out` and
   `.shed`'s then need a hop. Work the layout out with a listing; est. -6
   to -10 for the whole routine's jump structure (four near `jmp`s, two
   relaxed).
4. **`mx_alloc .take`** (est. -3): `mov bh, 0 / cmp byte [es:mx_dmah], 0 / je
   .tk0 / mov bh, MX_FDMA | MX_FPIN / .tk0: mov [es:di+MX_OWN], bx` - the
   flags in BH before the one word store, where a 5-byte `mov byte
   [es:di+MX_FL]` followed it.
5. **`mx_alloc .phys`** (est. -3): `call mx_istok / je .named / xchg ax, bp /
   .named: call mx_kblin` for `jne / mov bp, ax / mov ax, bp` (BP is popped
   after).
6. **`mx_alloc .bscan`** (est. -1, and a faster loop): keep the candidate's
   end in DX from `.bpage` and the block's end in AX (the shape `.tscan`
   has), and load the head for `MX_AUX` inside `.take`'s DMA arm (`mov al,
   [es:mx_dmah] / cbw`, the head is 64 at most) - the `push dx / mov dx, bp /
   add dx, cx / cmp / pop dx` (9 bytes) becomes one `cmp`. `.brestart`'s
   `xor ah, ah` can be `cbw` (-1) for the same reason: check
   `mega_dmahset`'s two callers cap CL at 64.
7. **`mx_alloc`: `.tscan` and `.bscan` through one overlap walk** (WARM,
   est. -17): `mx_ovl: BP = start, DX = end -> CF = 1, SI = an overlapping
   live block and AX = its end; CF = 0 none` (29 bytes, a leaf), two calls
   and a `jnc`. +2 bytes of stack on a branch that is not the deepest
   (`.norun` -> `mx_packupf` -> `mx_cpmove` is). ~18 clocks a restart.
8. **`mx_tokfit` written in** at `.tok` (single caller; est. -6 to -8: call,
   ret, two banks): watch `.top`'s `jc .norun`s for relaxation.
9. **`mx_maxrun`** (WARM; est. **-14 to -17**, needs an invariant): with "a
   FREE entry's `MX_FL` is 0" the `cmp word [..MX_KB], 0 / je` in front of
   `test ..MX_FL, MX_FPIN / jz` goes at `.lo` and `.h` (7 bytes each, and
   faster), and the loop body then fits the `jnc .lo` that is relaxed today
   (-3). The invariant needs `mx_kill`'s last store to be `mov word
   [es:si+MX_OWN], 0x00FF` (+1: MX_FL is the byte after MX_OWN) - and it IS
   needed: a stale pinned entry at `.lo` over-reports (worked example: a
   stretch [0,100) with a movable block [10,90) and a stale pin at 50 reads
   50 where the truth is 20). The other two frees (`mega.inc` 13279 and
   13420, mega-f's: a region's and a lent driver's block, never pinned) and
   `.huge`'s fresh entry leave MX_FPIN clear already; megados 414's pins and
   the DMA door's are freed through `mx_kill`. `tests/megashed.py` and
   `megahma.py` poke pinned records in and never free them, so they hold.
   `.m`'s own KB test could go too (-7: a free entry subtracts 0) but costs
   ~25 clocks a free entry a stretch: not taken without the owner.
   Without the invariant: start the outer walk at the floor (`xor di, di /
   mov bx, [mega_mxflr] / jmp short .have`, the loop running up) is est. -2.
10. **`mx_tophys`** (HOT-adjacent; no saving found): `push bx / push cx`
    cannot become one bank because `sar` after the `sub` loses the borrow.
11. **`mx_runcntf`** (mega-c's line 6986, 11 bytes, ONE caller: `mx_unsel`):
    its count is the MX_FH32 arm's ceil(KB / 32). Written in at the call it
    is +6 here and -11 there (CROSS-FILE: net -5 only if mega-c's body goes).

### `.mega`: selectors

12. **`mega_codesel`** (est. **-8**): (a) `mov bx, MEGA_SEL_LDTD / mov es, bx
    / lsl bx, bx / cmp ax, bx / ja .popno` for the LOW_SEG load and `cmp ax,
    [es:mega_ldte]` - LDTD's limit IS `[mega_ldte]` - 1 (`mega_tset`), and
    LSL needs no segment, so the faulting-stack note still holds (-3,
    faster); (b) the selector's low bits are 100b (tested at the top), so
    `test byte [es:bx+1], 8` on BX = AX and `sub bx, 12` replace `and bx,
    0xFFF8` (-3); (c) `.pop` needs no `clc` (both ways in leave CF = 0: the
    `test`, and `sub ax, 8`) and `.popno: stc` falls into `.pop`'s pops (-2).
    `.yes` is referenced by nothing. A LAR form was priced and refused
    (REFUSED 3).
13. **`mega_ldt_alloc2 .w`: drop `mov word [es:di+6], 0`** (WARM, est.
    **-6**, two stores a pair fewer). Every FREE allocator entry is all
    zero: `mega_enterf`'s `.boot` zeroes the whole table, `mega_ldt_free`
    zeroes all eight bytes, and nothing else frees one (no store of 0 to an
    access byte anywhere in `kernel/`: grep `+5\], *0`). Byte 6 is written
    non-zero by SEG_HND (`MEGA_HAVL`, line 14384) and SEG_FLAT32 (15363),
    both on taken entries that are freed by `mega_ldt_free`. Say the
    invariant in the allocator's banner if taken.
14. **`mega_ldt_alloc` + `mega_ldt_alloc2` one prologue** (est. -6): `stc /
    SKIPCY1 / clc` in front of the shared pushes and `jc` to the lone scan.
    +12 clocks a lone allocation, +5 a pair: WANTS THE OWNER (below).
15. **`mega_hifreef`** (est. -2): `push cx`/`pop cx` - nothing under it
    spends CX (`mega_selbase`, `mx_free`, `mega_ldt2ds`, `mega_ldt_free` all
    keep it).
16. **`mega_ldt2ds` / `mega_ldttwin`** (HOT: on `mega_cs2ds`'s path): read,
    nothing taken. The LOW_SEG load for `[es:mega_ldtl]` could be `lsl` as in
    12(a) (est. -3 and faster: `mov bx, sel / lsl` against two segment
    loads), but BX is live there - needs a free register; not worked out.

### `.mega`: modules, the walk, owners

17. **`mega_modhif`** (est. **-7**): its one caller is `mod_hi`
    (`mod.inc` 1090), whose own contract is "Clobbers AX, CX, DX, DI" and
    which pops DX and reloads DI and CX after - so the banks of CX, DX and
    DI go (-6); `dec cx / mov ax, cx / shr ax, 10 / inc ax` for the five-line
    KB sum (-1). BX, SI, BP stay banked. The header's "Clobbers nothing
    else" becomes "Clobbers CX, DX, DI".
18. **`mega_modkeepf`** (est. -2): `push cx`/`pop cx` (`mx_find`'s header
    says "Clobbers CL" but nothing in it or `mx_rel` touches CX since the
    shifts went immediate).
19. **`mega_xmwalkf`** (est. **-8**): hoist `mov si, [mega_fixkb]` above the
    `cmp word [mega_tbllin+2], 0x10` (`.rec` keeps SI: -4); `.tag` has one
    call site, `.rec`'s - write it in (-4). A bigger rework (gather a record
    with ES = the tail, store it with ES = the buffer: two segment loads a
    record where `.put` does six to eight) is est. -4 more and +8 stack.
20. **`mega_xmcls`** (est. **-5**): `mov bl, al / sub bl, 0xC0 / cmp bl, 0x20
    / jae .img / mov bh, 0` for the two masks (-3); `push cx`/`pop cx`
    (-2, "CL spent" is stale).
21. **`mega_slotof`** (est. -1): `xchg ax, di` for `mov ax, di` at `.slot`.
22. **`mega_ownerf`** (est. -1): `.drv`'s `clc` - `or al, 0xC0` cleared CF
    and `mov`/`pop` keep it.

### `.mega`: the compactor

23. **`mx_cpmove`: the two relaxed jumps at the end** (WARM, est. **-5**):
    `jae .moved / .topiece: jmp .piece / .rnext: or bx, bx / jnz .topiece`.
    +4 clocks a piece on a rise (a piece is up to 64KB of copy).
24. **`mx_cpmove`: the end** (est. **-6**): `MXT_ES / add sp, 14 / pop bp /
    pop di / mov [es:di+MX_OFF], bp` - the two words it reloads from
    `[bp+14]`/`[bp+16]` are the ones the pops give.
25. **`mx_cpmove`: the chunk** (est. -5): the chunk's units in SI (`mov dx,
    si / xchg ax, si`), so `push ax ... pop ax / push ax` is one `push si`
    (-3); `push bp`/`pop bp` round `mx_lcopy.go` go (-2: `mx_lcopy` keeps BP,
    and since IN HAND's change does not even touch it).
26. **`mx_cpflags` written in** (single caller; est. -4) and its owner range
    as `mov dl, [es:di+MX_OWN] / sub dl, 0xA0 / cmp dl, 0x20 / jae` (est.
    -4; DX is free there, AH must stay 0 for MEGATRAP's `[bp+5]`).
27. **`mx_pcutr`** (est. -3 + -3 + -1): answer BX = the piece's first unit
    (`xchg bx, dx / sub dx, bx / mov [bp+0], dx`) so the caller's `sub bx,
    [bp+0]` goes; the second `mov dx, bx / sub dx, 128` is `lea dx,
    [bx-128]`; the first as `lea / or dx, dx / jle` (units are under
    32,768). **`mx_pcut`/`mx_pcutr` `.dn`**: `xchg ax, dx` for `mov dx, ax`
    (-1 each). Both are single-caller: written in at `.piece` they save
    call + ret each (est. -8) - check `jmp short .cut` stays short.
28. **`mx_dunit`** (est. **-5**): `mov ax, di / mov al, ah / mov ah, cl / shr
    ax, 1 / clc` is (CL:DI) >> 9 in 9 bytes where 14 are (`mx_dkb`'s callers
    read CF = 0, hence the `clc`).
29. **`mx_xcut`** (est. **-3**): the loop's exit leaves CF = 0 (`jb` not
    taken), so `clc` goes; `cmp dx, cx / jb` to the final `ret` for `cmp cx,
    dx / ja .x` and its `stc / ret`.
30. **`mx_desc`** (est. -2): `push ax`/`pop ax` - neither caller reads AX
    after (both in `mx_cpmove`).
31. **`mx_canmove` written in** (two call sites, 6 bytes + ret; est. -3).
32. **`mx_compactf`** (est. -4): `mov bx, cx / inc bx / jz .done` for `or di,
    di / jz .done` (CX is still FFFFh when nothing was found), and the `xor
    di, di` with it.
33. **`mx_packupf`** (est. -2): `xor cx, cx` at `.next` and `cmp ax, cx / jb
    .sn` for `or di, di / jz .tk / cmp ax, cx / jbe .sn` (no two live blocks
    share an MX_OFF).
34. **`mx_dmafit`** (est. -1): `cmp bp, cx / jae .st / ret` for `jb .o / jmp
    short .st`.

### `.cold`

35. **`mega_claimregrowf`** (WARM; est. **-85 to -95** of its 564, the
    biggest item left). Piece by piece:
    * the head: `mega_cfind: jc mega_kfind / mega_claimfind: call far
      mega_ownerf / jc mega_selfind.o / SKIPF2 / mega_kfind: mov bl, MX_KOWN
      / MXT_ES / mega_selfind:` and ONE `call mega_cfind` with the entry's CF
      (est. -8; `inc bp / dec bp / jz` keep CF);
    * `pusha`/`popa` for the seven pushes (est. -12; `.hok`'s `[bp+10]`
      becomes `[bp+14]`). +2 bytes of frame, which msp3 deferred for
      stkwater - but IN HAND and ideas 25 take 6 bytes OFF the same deepest
      chain (`mx_cpmove`'s chunk -2, `mx_lcopy`'s BP -2, `mega_xdescf`'s DI
      -2), so the chain ends 4 shallower;
    * `.one`: `cmp bp, [es:si+MX_KB] / jbe .ogrow` and the in-place arm's
      second copy of `mov [..MX_KB], bp / call mega_mxbase / jmp .aim` goes
      (est. -10);
    * `.copy`: `mov ds, [es:si+MX_SEL] / mov es, ax` with no BX shuffle
      (est. -6); the new block's entry by `call mega_mxat` on the banked
      base instead of the 21-byte `.fnew` scan for the scratch selector, and
      the swap as `mov cx, [es:si+MX_SEL] / xchg cx, [es:di+MX_SEL] / mov
      [es:si+MX_SEL], cx` (est. -17; owners here are 0A0h|slot or FEh, never
      token owners, so `mx_alloc`'s DX:AX is the place `mega_mxat` wants,
      and nothing moves the block under `[sch_lock]`);
    * `.copy`'s end: the second `.xsel` at `.aim` re-aims the same selector
      to the same window the first one just wrote - the copy path can go
      straight to `clc / jmp .unl` and drop `push dx / push ax ... pop ax /
      pop dx` (est. -2);
    * `.huge`: `push bx`/`pop bx` round `mx_cpmovef` (BL is spent at
      `.hsel`; est. -2);
    * `.hsel`: `xchg ax, cx` for `mov ax, cx` (-1); the shorter arm's `push
      ax`/`pop ax` (-2); the longer arm's `push ax`/`pop ax` and `xchg` (-3);
      the new run's MX_SEL stored inside `.hfill` (`lea dx, [di+4] / mov
      [es:si+MX_SEL], dx` while it has ES = the tail anyway: harmless on the
      in-place arms, where DI + 4 IS MX_SEL) for the `push es / MXT_ES / mov /
      pop es` block (-6); `.hok: lea dx, [di+4]` for `MXT_ES / mov dx,
      [es:si+MX_SEL]` (-5: `mega_hgfill` keeps DI);
    * `.hfill`: no bank of BX (dead after it once `.hok` uses DI) and `mov
      bx, bp / jmp mega_hgfill` (est. -3);
    * `.hroom`: all four banks go (-8: AX, CX, DX, DI are dead at every
      return - `.grow`, `.h64`, and both `.hpack` sites); `cmp di, si / je
      .hrx` goes (-4: the claim's own entry ends AT AX, never past it);
      `cmp [xm_kb], dx / jb .hrn` and `cmp ax, cx / jb .hrn` so every
      refusal arrives with CF = 1 and `.hrn` is the `ret` (-3);
    * `.hpack`: `push ax`/`pop ax` (-2);
    * `.hok`'s `clc / jmp .unl` and `.hnol: jmp .nol` as `CLC_OR_STC .hnol /
      jmp .unl` (est. -2; `.hagain`'s `jnc .hsel` must still reach).
    * NOT to take: a `.alloc` helper for the two `mov ax, bp / call mega_kbc
      / call far mx_allocf` (-3): +2 on the deepest chain.
    A harness for it needs nothing stubbed: every callee is in the three
    loaded sections.
36. **`mega_layoutf`** (COLD, real or protected mode; est. **-17**): the KB
    in DX across the table sum (`mov dx, ax ... xchg ax, dx`: -3); `.nocode:
    sub dx, MEGA_CODE_KB` for the reload and add (-4); `inc byte
    [mega_codehi]` for `mov ..., 1` (-1); `CLC_OR_STC .no` (-2); `.lin` IS
    `mega_mxbase`'s tail (`call mega_kbc / add dx, MEGA_XPOOL >> 16 / ret`):
    a label there and `.lin` goes (-7).
37. **`mega_mdesc`** (COLD; est. **-7**): `.cold` has its own `mega_gdtaim`
    (line 4221, mega-b's: DI = a GDT selector, DX:AX = a base -> 64KB data
    descriptor, AX = DI, DX spent) - two near calls for the two far calls of
    `mega_xdescf`, and DI comes back as the entry for the limit and access
    stores. `mega_coldupf`, its only caller, holds nothing in BX or DI.
38. **`mega_tset`** (COLD; est. -2): the IDT's four stores first, then the
    `[mega_ldtend]` sums in AX with no `push ax`/`pop ax`.
39. **`mega_coldupf`** (COLD; est. -3): a local `.cp` (`mov [mega_xsrc], ax
    / mov [mega_xsrc+2], dx / call far mx_lcopyf / ret`) for the two copies'
    12-byte immediate stores.
40. **`mega_dmamovf` / `mega_bfpcf` / `mega_claimkbf`** (est. -4): one `pop
    es / pop si / pop bx / retf` for the three (two `jmp short`s into the
    third's).
41. **`mega_claimfreef`**: `MXT_ESNUL si` as at `mx_free` (est. -5; the
    macro is in IN HAND).

### `.text`

42. **`mega_a20`** (COLD, real mode; est. -1): `or al, 3 / dec ax` for `or
    al, 2 / and al, 0xFE` (bit 1 is clear there). ODD: it needs a partner in
    `.text`, where 1,089 routines follow `mega_a20f` - none found in range.

**Estimated bytes still in the ideas: about 300** (`.mega` ~165, `.cold`
~135), on top of IN HAND's 170.

## REFUSED

1. **`mx_dfree`'s 24-bit range test as one KB compare** (-20): every PRESENT
   descriptor would pay ~80 clocks more on every program block's free (the
   walk is the whole LDT): far over 1% of a free.
2. **`mx_chk` as a wrapper round a core shared with `mega_xmsel`**: +18
   clocks a call on `OSAPI_XMEM_COPY`'s path (hot). IN HAND calls `mx_chk`
   whole instead, for +8 bytes of stack on `OSAPI_XMEM_SEL` (reasoned in the
   routine's header: under `OSAPI_XMEM_COPY`'s own depth in the same
   UI-task context, SPEC.md 41.16).
3. **`mega_codesel` through LAR** (-6 more than idea 12): LAR answers a
   not-present typed descriptor the same, but a FREE entry directly above a
   code entry based at 0 would answer differently (garbage in, but not
   byte-identical).
4. **`mega_ldt_alloc` scanning down, or any change of the order entries are
   handed out**: the selector values a package holds are frozen.
5. **`mega_claimfind`'s KB test** (-7): a freed entry's MX_SEL is 0 only
   when `mx_kill` freed it; the two frees at 13279/13420 do not clear it.
6. **One frame routine for the four `mega_claim*f` doors** (call `[bp+2]`):
   -3 for +6 bytes of stack.
7. **`mega_dmahset` written in at `.gh`** (+2: the call is 3 bytes).
8. **`mx_kblin` with `mega_kblin` written in**: +5.
9. **`.hlfill`/`.hset` under one `pushf`/`cli`** (-3): interrupts off for the
   whole fill on the two arms that run it with them on today.
10. msp3's refusals stand as written (`mega_ldtput`, `mx_chk` downward,
    `.fscan` and `mega_xmwalk` downward, the `clc` after `.aim`).

## READ / NOT READ

READ, every line, with callers (grep over `kernel/*.inc`, `kernel.asm`):
the whole range 9024-12523 - `mega_xdescf`, `mega_lincopy`, the tail's
layout, `mx_maxrunf`, `mx_caps`, `mx_alloc`, `mx_shed`, `mx_istok`,
`mx_key`, `mx_tophys`, `mx_tokfit`, `mx_free`, `mx_relall`, `mx_kill`,
`mx_relinst`, `mx_unsel`, `mx_dfree`, the doors, `mega_availf`,
`mega_xmself`, `mega_codesel`, `mx_rel`/`mx_tokb`/`mx_kb`, `mx_chk`,
`mx_copy`, `mega_ldt_alloc`/`2`, `mega_ldt2ds`, `mega_ldttwin`,
`mega_ldt_free`, `mega_ldtfreenf`, `mx_find`, `mega_hifreef`,
`mega_modhif`, `mega_modkeepf`, `mega_xmwalkf`, `mega_xmcls`,
`mega_slotof`, `mega_ownerf`, `mx_relallf`, `mega_mdesc`, `mega_hilin`,
`mega_coldupf`, `mega_rung`, `mega_a20*`, `mega_tset`, `mega_layoutf`,
`mx_compactf`, `mx_cpmove`, `mx_cpflags`, `mx_lcopy`, `mega_bparaf`,
`mx_canmove`, `mx_dmafit`, `mx_packupf`, `mx_desc`, `mx_dkb`, `mx_dunit`,
`mx_pcut`, `mx_pcutr`, `mx_xcut`, `mx_kblin`, `mega_p2lin`,
`mega_dmahset`, `mega_dmamovf`, `mega_bfpcf`, `mega_claimfreef`,
`mega_claimfind`, `mega_selfind`, `mega_claimkbf`, `mega_mxbase`,
`mega_kbc`, `mega_claimregrowf`.

Read less closely (found nothing, or not mine): `mega_ldt_free` (its three
parts read; no saving found - its window walk and its `[bp+2]` null are both
needed), `mega_ldt2ds` (hot; idea 16 only), `mega_gateb`/`mega_gwset` (B3SECT:
the `boot` agent's), the MEGA_E9 and MEGA_TRAPLOG bodies (`mega_modsayf`,
`mx_cplog`, `mx_lcchk`: knob code, read only to keep them assembling).

NOT done: the knob builds (`MEGADIAG=1`, `MEGATRAP=1`) have not been
assembled against IN HAND; `stkbalance` not yet run; `make mega` and `make`
not yet run.

## WANTS THE OWNER

1. **`mega_ldt_alloc` and `mega_ldt_alloc2` under one prologue** (idea 14):
   -6 bytes for +12 clocks a lone descriptor and +5 a pair (an allocation is
   a scan of the LDT at ~25 clocks an entry, so 1 to 4% of a short one).
2. **`mx_maxrun .m` without its KB test** (idea 9): -7 bytes for ~25 clocks
   a free table entry a stretch, 2,000 to 8,000 clocks an
   `OSAPI_MEM_AVAIL`-with-the-pool ask (0.25 to 1 ms on an 8 MHz 286).

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

* **mega-a** (`mega.inc` 196-229): `MXT_ESPOP`'s definition is unused once
  IN HAND lands (its three sites use `MXT_ESNUL`, defined in this range) -
  the macro and its comment can go (no bytes). Line 198's comment still
  says "mega_ustab .. mx_tab"; the tail starts at `mx_tab` (msp3).
* **mega-a** (284-289): `mega_ldtlin` is written by `mega_tset` and READ BY
  NO KERNEL CODE (only `tools/os88box.py`, `tests/megacdrom.py`,
  `tests/setupfixed.py` read the symbol). It is always `[mega_tbllin]`. Make
  `mega_ldtlin` a second label on `mega_tbllin`'s dword (-4 `.text`), and
  then `mega_tset`'s two stores at 11216-11217 go (-7 `.cold`, this range's
  half - it cannot go first, or those tools read 0).
* **mega-c** (6986): `mx_runcntf` (11 bytes of `.mega`, a far routine with
  one caller, `mx_unsel`) - idea 11.
* **mega-c** (6851) / this range: `mega_mxat` (`.cold`) and `mx_find`
  (`.mega`) are the same lookup in two sections; nothing to take without a
  far call.
* **mega-b** (4221): `mega_gdtaim` is what idea 37 calls; keep "DI kept, AX
  = DI, DX spent".
* **mem** (`memory.inc` `mx_shedf`): the owner-to-rank step `mx_shed` does
  (`cmp bl, MX_KOWN / je / mov bh, 0xFF`, with a bank of BX) could sit after
  `mx_shedf`'s own `pusha` (+7 there), and `mx_alloc`'s sites become the
  5-byte far call: est. -4 net, -6 with idea 2.
* **load** (`mod.inc` `mod_hi`): idea 17 relies on its "Clobbers AX, CX, DX,
  DI"; keep it.
* **megados** (`mega_xsrcset`, `mega_xdstset`): IN HAND's `mx_lcopy` needs
  nothing of them; `mx_copy` no longer calls `mega_xsrcset`.
* **m-hiber** (`hiber.inc` 4449): `mov bp, mega_lincopy` is `mega_lincopy`'s
  only caller (6 bytes of `.text`: a far call and a `ret`). If HIBER.DRV
  far-called `MEGA_SEL_CODE:mx_lcopyf` itself the door goes.
* **mega-a / megainit** (the GDT's build): if XA's and XB's limit and access
  bytes were preset once, `mx_lcopy` would write three base bytes each
  instead of calling `mega_xdescf` twice - ~100 clocks a copy, and bytes
  (speed lead, not priced).

## ROWS TO RUN (named, not run)

For IN HAND (Bochs unless marked): `megaxmove` (OSAPI_XMEM_COPY, _SEL,
SEG_AIM's neighbours: MEGAXM's steps), `megavidbig`, `megavidring`,
`megavidtier`, `megavidv2`, `megasndup`, `megasbhold` (`mx_copy`,
`mx_lcopy`), `megashed`, `megahuge`, `megahpk`, `megacaps`, `megatmmem`,
`megainst`, `megaown`, `megaflt` (`mx_free`, `mx_relall`, `mx_kill`,
`mx_relinst`, `mx_caps`), `megarehome`, `megahigh`, `megaparvb`,
`megaparvp` (`mega_availf`), `megargw` and `megakclaim` (`mega_xmself`
through the regrow), `megahiber`, `megahibfull` (`mega_lincopy`,
`mega_xdescf` from HIBER.DRV), `megadosp`, `megadosroom` (`mega_xdescf`
from the park, `mx_lcopy`), `megamod`, `megamodcache`. The MEGATRAP leg of
`buildmatrix` (`mx_lcchk`).

**86Box** (`vm/286-mega`, `megahw86`, `megabrdg86`, `megargw86`): the A20
probe (`mega_a20t`) runs in real mode at the switch and on the bracket's way
back - boot to the desktop, play a Video Player clip, and a FSX real-mode
bracket (`megarmb286`). Any "A20 will not open" refusal is this change.

## DEFECTS FOUND

1. **`OSAPI_XMEM_SEL` refuses a block whose NAME is at or above 16MB**
   (latent; not fixed). `mega_xmself` opens with `or dh, dh / jnz`, but an
   `OSAPI_XMEM_ALLOC` block is named by a TOKEN, and a token can pass the
   pool's top: a block taken where another token block USED to be gets "just
   past" that block's token (`mx_tokfit`). On a 16MB machine (pool ~14.9MB)
   one compaction and one claim are enough: block A at the top moves down
   and keeps its token, B is taken at the top and named past A's, 16MB or
   more linear. `OSAPI_XMEM_COPY` serves that name (`mx_rel` allows up to
   64MB); `OSAPI_XMEM_SEL` answers AX = 2. IN HAND keeps the test so that
   its behaviour is the base's; the fix is to delete the `or dh, dh / jnz
   .not` pair (-4 bytes, `mx_chk`'s range test then decides), in a commit of
   its own. Found by reading; a harness case is easy (a token above 15,360
   KB), a row would need MEGAXM to force the compaction.
