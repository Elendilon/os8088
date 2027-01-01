# ksp25 agent "mega-c": `mega.inc` 5563-6994, the reflection's mask and the huge claims

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND (1-14) is committed as one batch. Proof: `harness.py`, base bytes
against new, 200 cases for each of the fourteen entries (claim, query, bridge,
code, regrow, the window refits, the run verbs, `mega_rmaskf`, `mega_hibnc`): 0
differ. `mega_hugergf`'s skip is SKIPCX2 where the draft had SKIPAX2
(stkbalance does not read the latter). Gates: `make mega`, `make`, stkbalance 0,
ovlchk, checkdocs.

kern_mega: `.cold` -224, `.mega` -56, **all sections -280**; the other kernels
byte-identical. `mega_rmaskf` (every reflection) is faster; it now spends AX,
DX, SI and ES.

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`), a KERN_MEGA
agent. Branch `ksp25-mega-c`, base `f04724c0a`.

**What the range holds.** The brief's row names the fault reporter, the #GP
fixups, `mega_k09`/`mega_i16` and the hex helpers, but at the base those sit
at lines 1632-5515: `mega-a`'s and `mega-b`'s. Lines 5563-6994 are, and this
note is about:

* `.mega`: `mega_rmaskf` (with `mega_vrm`), `mega_vback`, `mega_hibnc`,
  `mx_runcntf`;
* `.cold`: `mega_claimkf`/`mega_claimf`, `mega_hugeqf`, `mega_hugebf`,
  `mega_hgcntx`/`mega_hgcnt`, `mega_hugec`, `mega_hgchk`, `mega_hgfree`,
  `mega_hugergf`, `mega_hugecrgf`, `mega_hcrun`, `mega_hgcpr`, `mega_hugek`,
  `mega_hgfillx`/`mega_hgfill32`/`mega_hgfill`, `mega_mxat`, `mega_xmrunf`.

Nothing in the range is new since `309fbc47` (`rdiff-mega.txt` lists none of
it), so all of it is a re-read of code msp3 `pmsvc` and vsp1 `k-mega` sized.

## STATE AT THE CHECKPOINT (2027-01-01)

* **TAKEN (committed):** none yet.
* **IN HAND:** one batch, every routine above but `mega_vback` and
  `mx_runcntf`, in the working tree and saved as
  **`/home/user/ksp25/handoff/mega-c-wip.patch`** (`git apply` on
  `f04724c0a`). It ASSEMBLES on kern_mega (`os88rdiff kernel f04724c0a . -D
  KERN_BIG -D KERN_MEGA --build build/megak`): **`.cold` 50,162 -> 49,938
  (-224), `.mega` 24,656 -> 24,600 (-56), all sections -280**, no relaxed
  jump in the range, **0 identical routines at an odd shift**. kern_big,
  kern_small and kern_emu do not assemble `mega.inc`.
  **Not yet done:** the equivalence harness (below), `make`/`make mega`,
  the knob builds (`MEGADIAG`, `MEGATRAP`), `stkbalance`.
  One defect of my own was already found by reading the listing and fixed
  in the patch (a `SKIPAL1` in `mega_hgfillx` that wrote AL, the base's low
  byte: it is `SKIPF1` now) - so the `.cold` half is NOT to be merged
  unproved.

## IN HAND, item by item (all in the patch; bytes ASSEMBLED, kern_mega)

Clock counts are 286 clocks in protected mode (`pop sreg` 20, `mov sreg,r`
17, `push` 3, `pop r` 5, `jcc` 3 / 7+m taken, near `call` 7+m, `ret` 11+m).

### `.mega` (-56)

1. **`mega_rmaskf` + `mega_vrm`: 160 + 87 -> 207 (-40).** HOT: every
   service reflection.
   * `mega_vrm` had one caller: written in at the call (`call`, `ret`,
     `clc`, `stc`/`ret`, `jnc` gone). Its two-display arm is out of line
     after the `retf` (`.two`), so the common path falls through.
   * **ES, DX and SI are no longer banked** (`push es`/`pop es` round the
     IVT test, `push es`/`push dx`/`push si` and their pops round the ROM
     walk: 8 bytes, 62 clocks). Both callers were read to the next write of
     each: `mega_svc` (3448) reloads ES by `push word LOW_SEG / pop es` and
     pops DX, SI from its frame at `.go`; `fsx_rdownf` (fsx.inc 2651) calls
     `mega_vback` (AX only), `fsx_rsnddn` and `fsx_rserdn` (both `pusha`,
     neither reads ES/DX/SI as an input), then writes ES (2671), DX (2680)
     and SI (`fsx_rvfnt`) itself. **CONTRACT CHANGE: `mega_rmaskf` clobbers
     AX, DX, SI, ES** - see CROSS-FILE.
   * The line's bit comes out with `xor` (it is known set): `not dx / and
     bx, dx / not dx` (6) -> `xor bx, dx` (2), in the loop; and the mouse
     part ends in one `xor bx, ax` for both kinds of mouse (AX = 0008h or
     0010h by `cbw`, 1000h for the PS/2's), with one vector compare
     `cmp word [es:si], KERNEL_SEG`.
   * `cmp bx, 0x3FB8 / je .out` went: the paths that open no line jump to
     `.out` directly.
   * The ROM walk starts at line 3 (`mov si, 0x23*8 / mov dx, 8`) and ends
     `shl dx, 1 / jns .rl`: lines 3..14 - 12 turns for 16. BX is 3FB8h less
     at most one bit there, so bits 0-2, 14 and 15 are never set and the
     old walk only skipped them. `cmp dx, 0x80` -> `test dl, dl / jns`.
   * The two ES loads are `push byte imm / pop es` (-2 each, +4 clocks
     each). vsp1 REFUSED that here as hot; what changed is that the routine
     is ~100 clocks a reflection faster in the same change (62 from the
     banks, ~34 a skipped loop turn x 4, the `call`/`ret`). If the owner
     wants the 8 clocks back it is two `mov ax, imm / mov es, ax` (+4).
   * The `ss:` parity prefix on `[bp+20]` went (-1): the routine's own
     delta is even (-40), so `mega_vback` keeps its parity.
   * TO PROVE: a harness (unicorn, base bytes against new, every
     `mou_port`/`mou_line`/vector/`vid_kind`/`vid_ndisp` case, random IDT
     gates; compare BX, `[mega_rmask]`, `[mega_vsw..+6]`, `[vid_seg]`,
     `[k_vsa]`, `[vid_ctx]` words).
2. **`mega_hibnc`: 221 -> 205 (-16).** Warm (a run = one nested int 13h).
   * setup builds the cap and count in CX bytes (`mov ch, N` / `mov cl,
     [bp+18]` / `mov di, cx`): -4;
   * `mov ah, [bp+19] / cmp ah, 3` once in front of `.xfer`: -1;
   * **the run word was pushed twice**: `push ax` before `pusha` and `pop
     ax` after `popa` (and at `.err`) - `pusha` banks the same AX. The ROM's
     status goes into the pusha frame's AX (`mov bp, sp / mov [bp+15], ah`):
     -4;
   * `.copy` takes its direction from AH (3 = write) and swaps DS/ES by two
     pushes and pops: 21 -> 14 bytes, +7 clocks on a read run.
   * TO PROVE: harness with a fake int 13h (success, failure with a status,
     a ROM that trashes every register), reads and writes, runs that cross
     a track, a head and a cylinder; compare the frame, the landing and the
     caller's buffer.

### `.cold` (-224): the claim and regrow paths, all cold

3. **`mega_claimf`: 282 -> 246 (-36).** The refusals' tail (`.no`/`.o`/
   `.o6`) sits under the entry, so six `jNcc +3 / jmp` pairs (5 bytes) are
   short jumps (-18, +1 for `.out`'s `jmp .o` now near); `jc .nol` -> `jc
   .jout`, a label on the pair path's own `jmp short .out` (-3: CF = 1
   arrives, and `.out` keeps it); BP is the frame from `.take` (`[bp]` the
   shape, `[bp+2]` CX, `[bp+12]` BX, `[bp+14]` the KB) instead of the KB:
   the `mov di, sp`, the second `mov bp, sp` and two `ss:` prefixes went
   (-3 net); the flag choice reads `or si, si / jz / js` off the step
   `mega_hgcntx` normalised (-9); `and word [bp+12], 0` (-1); the LDTD load
   went into `mega_hgfree` (-4).
4. **`mega_hugeqf`: 92 -> 77 (-15).** `.o` went (`mega_ownerf` keeps AX,
   which is the heap's answer still - `mega_claimf` already relies on that);
   BX pushed last so the shape is `pop bx / push bx`; `sub bh, 0x40 / test
   bx, 0xBFFF` for "4000h or 8000h" (BX is popped after); `sub cx,
   MEGA_RESKB / jbe` for `cmp / jbe / sub`; `sbb cx, cx / or dx, cx` for the
   saturating add.
5. **`mega_hugebf`: 297 -> 258 (-39).** The six pushes first, so every
   early refusal is `.no` (the `stc / retf` stub went) and the 4000h/8000h
   test is the destructive one (only BL is read again: `mega_ownerf`'s);
   `push bx / pop bx` round `mmf_osapi_mem_avail` went (BX is dead: the
   owner is in `[mega_bfown]`); the pool's windows are `P >> 6` (P is whole
   64KB); **`[mega_bfbase]` is not used any more** - DX:AX is still the base
   from `mx_allocf` at the first fill and at `.full` (nothing between writes
   them: `mega_hgcnt` CX, `mega_hgfree` DI/ES, `mega_hgfill` nothing), and
   two pushes carry it across `mega_selbasef` (-24); the final `clc` went
   (`shr ax, 6` of a multiple of 64 shifts a 0 out last); `.full` sits
   beside `.noc` (-1).
6. **`mega_hgcntx`: 12 -> 14 (+2)**: it now MAKES SI 0 unless it is 8000h or
   4000h. That is what lets `mega_hgfillx`, `mega_claimf` and `mega_hugec`
   test the step by sign and zero.
7. **`mega_hugec`: 154 -> 122 (-32).** The `mem_sel` scan is `repne scasw`
   (the slot is `[di-2]`); the base comes from `mega_selbasef` (AX is the
   selector still) instead of being read off the LDT by hand; `push bx / pop
   bx` round the fills went (the slot is on the stack); the old pair is
   freed data half first (`mega_ldt_free` keeps AX): `pop ax / call / sub
   ax, 8 / call`; the step test is `or si, si / jz .o`, and `clc` went.
8. **`mega_hgchk`: -1** (`clc`: the loop's last `add di, 8` leaves CF = 0).
   **`mega_hgfree`: +4** (it loads ES = LDTD itself; its four callers each
   lose 4).
9. **`mega_hugergf`: 164 -> 155 (-9).** `shr si, 6 / shl si, 3` -> `shr si,
   3` (P is whole windows); `xchg ax, bx`; `and word [..MX_AUX], 0`; the two
   `call mega_hugek / jmp short .o` share one (`.hk`); `.bcok` falls into
   `.o` past `.no`'s `stc` by `SKIPAX2`.
10. **`mega_hugecrgf` + `mega_hcrun`: 141 + 51 -> 144 (-48).** `mega_hcrun`
    had one caller and banked five registers that caller reloads or pops;
    its walk is written in, and window 1 is tested once (by the walk's first
    turn) instead of twice. The access test is a byte (`mov dh, [es:di+5] /
    and dh, 0xFE / cmp dh, 0x92`); the three refusals share one tail by
    `SKIPAL1`/`SKIPAX2`, with ZF carried from the `test` (32KB/16KB windows:
    ZF = 1) or the `jne` (ZF = 0).
11. **`mega_hgcpr`: -2** (`CLC_OR_STC`: both callers read CF alone).
12. **`mega_hugek`: 148 -> 142 (-6).** The copy loop holds the two window
    selectors in BX and DX, so SI/DI are not pushed and popped a window;
    they are zeroed once (a whole window wraps them to 0) and DS goes back
    to KDATA once, after the loop.
13. **`mega_hgfillx` / `mega_hgfill32` / `mega_hgfill`: 18 + 6 + 57 -> 9 +
    0 + 53 (-19).** `mega_hgfillx` takes the step's KB as `si >> 10` (SI is
    8000h, 4000h or 0 after `mega_hgcntx`); `mega_hgfill32` is gone
    (`mega_xmrunf` passes SI = 8000h); the step's low word and its bit 16
    are made once before the loop (`shl si, 10` and its carry into DH), so
    the loop's `mov si, bp / shl si, 10 / ... cmp si, 1 / adc dl, 0` went;
    the limit is `min(bx, 64) << 10 - 1`.
14. **`mega_mxat` 42 -> 19, new `mega_mxfind` 27, `mega_xmrunf` 177 -> 150
    (-23 together).** The table walk was written out twice (by MX_OFF and
    by MX_AUX): one walk with the key's field in BP. `mega_mxat` no longer
    banks AX/DX (both callers write them next). `mega_xmrunf` uses
    `mega_kbc` for the base and loses a `clc` the `or al, 1` already gives.

**TO PROVE for 3-14** (the plan, in this order): a unicorn harness that
loads the BASE kernel's `.cold` bytes and the NEW ones
(`/home/user/ksp25/scratch/mega-c/base/out.bin`, `new/out.bin`, with their
maps) in 16-bit mode, models every callee outside the range in Python
(`mega_ownerf`, `mx_allocf`, `mx_freef`, `mx_maxrunf`, `mega_selbasef`,
`mega_ldt_freef`, `mega_ldt_alloc2f`, `mem_hrecf`, `mmf_*`, `mega_kbc`,
`mega_dmahset`, `mega_claimfind`, `mega_bfpcf`, `osapi_mem_*`), runs each
entry over random inputs and table contents, and compares every register,
CF (and ZF for `mega_hugecrgf`), the LDT, `mx_tab`, `mem_sel` and the order
of callee calls. Plant a break once. Then the gate.

## IDEAS not built (estimates, kern_mega; all cold unless said)

1. **`mega_rmaskf`, `mega_hibnc`, `mx_runcntf` are FAR only for history**
   (their callers were `.text`/`.cold` once; all are in `.mega` now):
   `call MEGA_SEL_CODE:mega_rmaskf` (mega.inc 3448, mega-b) and
   `...mega_rmaskf.nv` (fsx.inc 2651, vid), `call MEGA_SEL_CODE:mega_hibnc`
   (3415, mega-b), `call MEGA_SEL_CODE:mx_runcntf` (9803, mega-e). Near
   calls: **-2 a site (est. -8)** and ~33 clocks a reflection; `mega_hibnc`
   and `mx_runcntf` have ONE caller each and could be written in
   (`mx_runcntf`: est. -6 more). Needs both sides in one commit: CROSS-FILE.
2. `mega_hugek`: `mov bx, [bp+12]` before `mmf_osapi_mem_huge` is redundant
   while `mega_bfpcf` and `mem_hrecf` keep BX (est. -3). NOT taken: nothing
   else needs `mega_bfpcf`'s `push bx`, so mega-e may drop it this pass.
3. `mega_hugek`: `xor cx, cx` after `mem_hrecf`'s CF = 1 could be `inc cx`
   (CX is still FFFFh there) (est. -1): leans on mem's routine.
4. `mega_hugek`: `mov ax, [bp+14]` after `mmf_osapi_mem_huge` succeeds is
   redundant if the cell keeps AX (every path read does) (est. -3): the SDK
   does not promise it.
5. `mega_hgcpr`: keep "the windows it had" in SI across the regrow instead
   of recomputing (`mov cx, [bp+14] / call mega_hgcnt`) (est. -2): leans on
   `mem_regrow` keeping SI.
6. `mega_hugebf`: `push di / pop di` round `mega_selbasef` (est. -2):
   `mega_selbase` never writes DI, but it is mega-d's.
7. `mega_hugebf`'s statics (`mega_bfown`, `mega_bfp`, `mega_bfc`) as a stack
   frame: priced, ~0 (BP is busy); not worth it.
8. `mega_claimf` / `mega_hugebf` with `pusha`: est. -8, +2 bytes of stack on
   the claim path under `mx_alloc`'s compaction. Needs `stkwater` first.
9. `mega_claimf`: the second `test dl, MCL_DMA` (5 bytes) could ride CF
   from the first (est. -2) if a NAMED owner never asks MCL_DMA (no caller
   does today). It narrows an internal contract; not built.
10. `mega_hgfill`: `pushf`/`popf` (2 bytes) only keep DF and the caller's
    flags; every caller but `mega_hgcpr` brackets it in its own `pushf`/
    `popf`. Dropping it leaves DF = 0 after a regrow, as `mega_hugek`
    already does. Not built (what a cell returns in DF is not written down).
11. `mega_xmrunf`: a shared `DX:AX -> KB from the pool` helper with
    `mega_mxat` (est. -3, one more call level).
12. `mega_rmaskf`: `cmp ax, 0xFFFF / je` -> `inc ax / jz / dec ax` (-1, +1
    clock, hot): not taken; a parity byte if one is ever needed.
13. `mega_hibnc`: clear the frame's CF once at entry and `SKIPF2` over
    `.ok`'s `xor ah, ah` (-1): not taken (it made `.mega` odd).
14. `mega_hibnc` `.adv`: the buffer advance could come from `.copy`'s own
    SI/DI if `.copy` did not `popa` (est. 0 to -3; untried).
15. `mega_vback`: read twice, nothing found (39 bytes, hot).

## REFUSED

* `mega_rmaskf` holding the line's bit in DX across `mega_s2segc` (-2 more):
  that routine is mega-b's, and nothing else today needs its DX kept. The
  refusal restores BX by `mov bx, 0x3FB8` instead.
* A `db 0x3D` skip over `mov bx, 0x3FB8` whose last byte would run as `aas`
  (-1): too clever for a byte.
* `mega_hugec` as a far routine sharing `mega_claimf.o6`: -2 at most, and it
  edits memory.inc's two call sites.
* A helper for the "no bridge" test shared by `mega_hugeqf`/`mega_hugebf`:
  26 against 28 inline once both use `sub bh / test bx`.
* `mega_hgfillx` as a step table, and `mega_hgfill`'s limit by a branch-free
  min: no smaller.
* BR-13's `mega_hibnc` site (below) fixed alone: +1 byte, and it changes
  nothing a limit-checking CPU can see while `mega_s2segc` faults first.

## READ / NOT READ

READ closely, with every caller: all of 5563-6994 (each routine named at
the top), and of other ranges only what the callers' proofs needed:
`mega_svc` 3288-3500, `mega_svc_lo` 3528-3700, `fsx_rdownf` and its helpers
(fsx.inc 2590-3230), `mega_s2segc`, `mega_ownerf`/`mega_slotof`,
`mega_selbase`, `mega_ldt_free`, `mega_kbc`, `mega_dmahset`, `mega_bfpcf`,
`mx_unsel`, `mx_alloc`'s head, memory.inc's `mmf_osapi_mem_huge`,
`mmf_mem_claim_own*`, `mem_hrecf`, `osapi_mem_regrow_c`, `mem_regrow`'s
head, `osapi_mem_movable_x`, `mem_avail_lvl_x`, `mem_rank_top`.
NOT READ: the knob arms (`MEGA_DIAG`, `MEGA_E9`) - the range has none.

## CROSS-FILE

* **mega-b (mega.inc 5542-5562, the header above my first line):** it says
  `mega_rmaskf` "Clobbers AX". With this branch it clobbers **AX, DX, SI and
  ES**. The line is theirs; the truth is written under `section .mega` in
  mine. **A merge check:** if mega-b's or vid's branch makes `mega_svc`
  (after 3448) or `fsx_rdownf` (after fsx.inc 2651) read DX, SI or ES before
  writing it, this branch breaks it.
* **mega-b / vid / mega-e: IDEAS 1** (the three far routines with `.mega`
  callers only), est. -8 to -14 and a faster reflection.
* **mega-g (mega.inc ~15141):** `mega_bfbase dw 0, 0` is unread once this
  branch lands: -4 (whichever section it is in).
* **mega-e (mega.inc 12030):** `mega_dmahset` has one caller
  (`mega_claimf`); its body is one store behind `push es / MXT_ES / pop es`.
  ES is free at the call (`mega_claimf` reloads it): written in, est. -6.
* **mega-b:** `mega_s2segc` is called three times by the pointer path with
  no register but AX at stake; nothing to take on this side.

## WANTS THE OWNER

None so far. (The `push imm / pop es` loads in `mega_rmaskf` are inside a
routine that is faster overall; they are named above in case the owner
would rather have the 8 clocks.)

## WANTS AN ABI BREAK

None.

## ROWS TO RUN (named, not run)

* `mega_rmaskf`/`mega_vrm`/the mask: megapmmouse, megacurdisk, megarmb,
  megarmb286, megarmbext, megarmbref, megahddtick, megapiclose, megasbgap,
  megasbhold, megavidtier, megavidbig; the real-mode bracket (`.nv`):
  the `mega-vesafsx` / FSX real-mode rows of `tests/megaport.txt`.
* `mega_hibnc`: megafdnat, megahigh, megakbtrip, megaxm.
* The claims (`mega_claimf`, `mega_mxat`, `mega_hgfill*`, `mega_hgfree`):
  megakclaim, megakclaim1m, megahuge, megahpk, megagbpk, megashed,
  megapxhuge, megapxhugez, megahigh, megahma, megamod, megamodcache,
  megapkg, megatmmem, megacaps, megarehome, `bigsave` and `bigsave@1m`
  (megaport), megafrotz.
* The bridge and the regrows (`mega_hugeqf`, `mega_hugebf`, `mega_hugec`,
  `mega_hugergf`, `mega_hugecrgf`, `mega_hgcpr`, `mega_hugek`): megabrdg,
  megabrdg86, megaaltrdg, megargw, megargw86, megaxmove.
* `mega_xmrunf` / `mega_mxfind`: megaxm, megapaint, megasheet.
* 86Box: `286-mega` (megarmb286, megabrdg86, megargw86, megahw86) and
  `vm/at286-picomem1` for the mask with an option ROM's lines.

## DEFECTS FOUND

* **BR-13 (big-review megacore mc-1, HIGH) is still open at this base**, and
  one of its four sites is in this range: `mega_hibnc`'s `mov ax, ss` for
  `dsk_secbuf`'s landing, which on a LENT stack (`SEG_LEND`) is the lender's
  selector. The fix is `mov ax, LOW_SEG` (+1 byte). NOT built: BR-13 is a
  planned batch (docs/plans/BIG-REVIEW-PLAN.md S13) with its own Bochs
  probe, and this site alone changes nothing while `mega_s2segc`'s `[ss:
  mega_pm]` faults first.
* None introduced that survives: the `SKIPAL1` slip is described above.
