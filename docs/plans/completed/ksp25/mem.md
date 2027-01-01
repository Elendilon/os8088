# Kernel size pass 25: mem

The `mem` agent's record (RESIDENT). Files: `kernel/memory.inc`,
`kernel/xmem.inc`, `kernel/xmabi.inc`, `kernel/clip.inc`,
`kernel/events.inc`. Branch `ksp25-mem`, base `f04724c0a` (build 897).

**This note was written at the coordinator's CHECKPOINT, part-way through
the pass.** Everything in `events.inc`, `clip.inc` and `xmem.inc` was read,
priced and built; everything in `memory.inc` was READ (all 6,950 lines,
every routine with its kern_big listing) and PRICED, and **none of it is
built**. The IDEAS section is therefore the bulk of the value here: about
**250 bytes of `.cold` on kern_big, about 230 on kern_small and more on
kern_mega**, each with its change written out and what has to be proved.

The harness that proved the taken items is kept outside the tree, in
`/home/user/ksp25/handoff/mem-harness/` (`kh.py` runs any kernel routine
under unicorn straight off an assembled image and its `[map all]` map;
`t_evq.py`, `t_xm.py`, `t_clip.py` are the three equivalence runs; `lst.sh`
builds the image, map and listing for an arm). A successor building the
`memory.inc` ideas should start from `kh.py`: `mem_claim_x`, `mem_avail_x`
and `mem_can_move` already run under it (the rare door's `int 81h` is
emulated).

## LANDED (2027-01-01, landing agent land-a) - supersedes BASE AND TIP / IN HAND

Items 1 to 14 of TAKEN landed as written, with TWO never-executed parity pads
the checkpoint asked for and the earlier agent then placed (`xmem.inc` after
`xm_stc`, kern_big and kern_emu; `clip.inc` after `clip_size`, the same two).
Assembled (`secs.py`), `.text` only: **kern_big -48**, **kern_small -32**,
**kern_emu -48**, **kern_mega -42**. Each pad is one byte held for parity:
pair it and it goes.

`t_clip.py`, which had not run at the checkpoint, is run: 800 operations
identical on each of kern_big, kern_small and kern_mega. Every hunk was
re-read. Gates: the four makes (fast tier, hotpar), stkbalance 0
unbalanced, checkdocs. **The whole of IDEAS (memory.inc, about 250 bytes of
`.cold` on kern_big, priced and not built) is still open.**

**megaseg**: on this branch alone `make mega`'s last gate reads 3,393 of the
3,392 `tests/megaseg.txt` allows, its one red: kern_big's `.text` lost 48 and
kern_mega's 42, so the DIFFERENCE grew 6 while both kernels shrank. Every
step before that gate is green. The allowance is the coordinator's to set
from the merged tree (BRIEF.md section 3); it was not edited here.

## BASE AND TIP

`python3 /home/user/ksp25/bin/secs.py --diff /home/user/ksp25/base/secs.json`,
assembled:

| kernel | `.text` base | tip | delta | every other section |
|---|---:|---:|---:|---|
| kern_big | 39,923 | 39,873 | **-50** | unchanged |
| kern_emu | 40,096 | 40,046 | **-50** | unchanged |
| kern_small | 28,835 | 28,803 | **-32** | unchanged |
| kern_mega | 45,328 | 45,286 | **-42** | unchanged (`.mega` 23,152 by kernsize) |

`.bss` is the same size everywhere (three bytes of `events.inc` changed
ORDER). No module image, `.boot*` or `.ovl` byte moved. kern_mega's -42 is
conventional `.text`, so `megaseg`'s overhead falls by what kern_big's
`.text` did not also lose (see the gate's own reading in the final message).

## TAKEN

All `.text`. Bytes are kern_big / kern_small / kern_mega (kern_emu =
kern_big).

### events.inc (-21 / -21 / -21)

1. **`evq_push`: the slot is indexed once, ahead of the full test** (-15).
   A full ring's tail IS its head (16 records of 8 bytes round 128), so the
   oldest record the full arm must look at is the slot the new record takes.
   The full arm indexed the head a second time (9 bytes) and stepped it with
   a copy of the tail's three instructions; now `mov al,[evq_tail] / cbw /
   mov di, evq_buf / add di, ax / add al, 8 / and al, 7Fh` runs once before
   `cmp byte [evq_count], EVQ_CAP`, and the full arm is `mov ah, EVQ_CAP-1 /
   mov [evq_head], ax` (head and count as one word). **Hot path (one input
   event): the same instructions in a different order, 0 clocks either
   way.** The full path is shorter.
2. **`evq_pop`: head and count read and written as one word** (-6).
   `mov ax,[evq_head] / dec ah / js .empty / mov si,ax / cbw / add ax,
   evq_buf / xchg ax,si ... add al,8 / and al,7Fh / mov [evq_head],ax` for a
   `cmp byte`, a byte load, a byte store and a `dec byte`. **A pop that
   finds a record: 113 -> 88 clocks on the index logic (-25)**, counted at
   max(clocks, 4 x bytes): old `cmp byte [m],0` 20, `je` 8, `mov al,[m]`
   12, `cbw` 4, `mov si,imm` 12, `add si,ax` 8, `add al` 8, `and al` 8,
   `mov [m],al` 12, `dec byte [m]` 21; new `mov ax,[m]` 14, `dec ah` 8,
   `js` 8, `mov si,ax` 8, `cbw` 4, `add ax,imm` 12, `xchg` 4, `add al` 8,
   `and al` 8, `mov [m],ax` 14. **A pop that finds the ring EMPTY: 36 -> 38
   (+2 clocks)** - `ui_task` never makes that call (it tests `[evq_count]`
   itself first, ui.inc:749/814); it is the last pop of an `evq_drain` /
   `evq_mup`, once per drag-loop pass, fsx restore, blank wake or click
   abort, each thousands of clocks.
3. **`.bss` order**: `evq_head`, `evq_count`, `evq_tail` (count is the byte
   after head; an `%error` holds it). Every reader outside the file names
   the symbols (`wm_wake`, `ui_task`, the inline cell
   `mov al,[cs:evq_count]`, the tests through `os88sym`).

   *Proved*: `t_evq.py` - 300 random rings x 40 random operations
   (`evq_push`, `evq_pop`, `evq_mup`, `evq_drain`; WAKE and MUP records,
   full rings, every IF/CF entry state) on the BASE image and the TIP image,
   comparing head, tail, count, all 128 ring bytes, the W_WKQ byte and
   `[wm_wkdef]`, every register and the flags the contracts name: 12,000
   operations identical per seed, on kern_big (seeds 1, 7), kern_small (3),
   kern_mega (4). Planted break (the tip's `mov ah, EVQ_CAP-1` poked to
   `-2`): red at trial 73.

### clip.inc (-10 / -10 / -10)

4. **`clip_put`: one `call clip_drop` for both the resize and the empty
   put** (-3): `jcxz .drop` lands on the resize path's own call and a
   `jcxz .out` after it leaves with clip_drop's CF = 0, for a second call
   and a skip byte.
5. **`clip_drop` leaves BX = MEM_K_CLIP** (-3): loaded before its test, so
   clip_put's claim does not load it again (`mem_free` keeps BX).
6. **`clip_drop` spends DX** (-2): both arrivals are clip_put's - the claim
   answers in DX, and `.out` leaves through `kret_bp`.
7. **`clip_get` without `call clip_size` and without an empty arm** (-2):
   `mov ax,[clip_bytes]`, the min, the copy, `mov cx, si` (the bytes
   copied: SI counted them from 0), `cmp ax, 1` (CF = 1 iff empty). An
   empty clipboard takes the same path: CX becomes 0, `rep movsb` moves
   nothing through DS = `[clip_seg]` = 0 (a null selector on kern_mega,
   legal to load and never used). Faster (no call/ret, no push/pop CX).
   **Flag difference, listed**: on a non-empty get ZF/SF/PF/OF are now
   `cmp ax, 1`'s where they were `xor si, si`'s. The contract is CF
   (apps/os88api.inc: "CF=1 = empty"); all 14 call sites under `apps/` read
   `jc` or nothing (grep in this note's READ section).

   *Proved*: by reading every path; **`t_clip.py` was written and had not
   run when the checkpoint arrived** - see IN HAND.

### xmem.inc (-19 / -1 / -11)

8. **The three "no store" answers are one run** (kern_big -5, kern_mega
   -2): `xm_e1: mov ax,1 / SKIPF2 / xm_a0: xor ax,ax / xm_stc: stc / ret`.
   xm_copy's and the walk's AX = 1, xm_alloc's AX = 0, xm_free's CF alone.
   `osapi_xmem_walk` no longer loads its own 1.
9. **`xm_copy` without the KENT frame** (-4, and about 130 clocks a copy):
   the refusal is taken before any push; `push bp / push dx / push si` are
   all the body spends; the direction is `cmp di,1 / sbb al,al / inc ax`
   (DI unspent); AX is the image's answer as it gave it. BX, CX and DI come
   back because nothing writes them: READ - the image's `xm_copy`
   (drivers/xmem/xmem.asm:784-849, pops bx/cx/dx/si/di/bp on every path),
   kern_mega's `mx_copy` (mega.inc:10200-10261, pops all five on every
   path; `mx_lcopy` banks BP), `mega_selbase` (DX:AX only), `inst_caller`
   (DH only), `xm_dsp` (BP only).
10. **`XMC_DIR` and `XMC_INST` stored as one word** (-1), an `%error`
    holding them adjacent.
11. **`xm_ownbl` written at its two callers** (kern_big/emu -6, kern_mega
    0): ALLOC/FREE's `.stamp` is `push dx / call inst_caller_bx / pop dx`
    (BH = 0 to the verb: neither the image's xm_alloc/xm_free nor
    mx_alloc/mx_free reads BH); xm_copy calls `snd_req_inst` and stores DH.
    **kern_mega keeps the routine**: kernel.asm's `osapi_xmem_sel` and
    `osapi_xmem_run` (core's) call it.
12. **`xm_dsp`: `mov ds,[xm_row+DRVR_SEG]` without `es:`** (non-mega, -1):
    DS is the kernel's at every caller (each has just read `[xm_kb]` and
    `[xm_svc]` through it).
13. **`xm_release_rec`: no second `KES`** (-2, kern_mega -5): ES is still
    the kernel's after EMSV_GONE - `drv_pkg_call_x` hands the caller's ES
    through, and `em_gone` (drivers/ems/ems.asm:396) "keeps every register
    but AX", the contract the routine's AX bank already leans on.
14. **kern_small: `xm_copy` and `xm_alloc` share `stc / ret`, and
    `xm_release_rec` is that `ret`** (-2 on kern_small, even for t_hotpar).

    *Proved*: `t_xm.py` - 1,500 random calls per seed of `xm_caps`,
    `xm_alloc`, `xm_free`, `xm_copy`, `xm_release_rec`, `osapi_xmem_walk`,
    with and without a store, against a FAKE image (`fakedrv.asm`: a
    dispatcher at PKG_DISP and six verbs that log what they are handed and
    answer from a script): every preserved register, every output, CF, the
    verb that ran, what it was handed (DX:AX and BL for alloc/free, the
    whole 12-byte XMC block for copy, AL for RELINST), DS/ES, `[wm_pkgd]`
    and `[sch_lock]` after. Identical on kern_big (seeds 1, 2), kern_small
    (1) and kern_mega (1: refusal paths only - kern_mega's dispatch is a
    selector far call and cannot run in real mode; its arm is the same
    source lines as kern_big's around an unchanged `%ifdef`). Planted break
    (`mov ah, dh` -> `xor ah, ah` in the tip): red at trial 6.

## IN HAND (at the checkpoint)

* `kernel/events.inc`, `kernel/clip.inc`, `kernel/xmem.inc`: items 1-14
  above, in the tree, assembling on kern_big, kern_small and kern_mega
  (`secs.py` figures above), saved as
  `/home/user/ksp25/handoff/mem-wip.patch`. NOT yet gated (`make`, `make
  small`, `make emu`, `make mega`, stkbalance), hot parity NOT yet checked:
  kern_big's -50 and kern_mega's -42 are even, kern_small's -32 is even,
  but the three files sit at different places in `.text` (xmem 0x8E6,
  events 0x37A9, clip 0x5D16), so a hot routine between two of them is at
  an odd shift (-19 after xmem, -40 after events, -50 after clip on
  kern_big) until a pad or a partner byte is placed: run
  `os88rdiff --hot-file` and `t_hotpar`.
* `t_clip.py` (the clipboard's equivalence run) is written in the scratch
  directory and had not been run.

(The final state is in the last section of this note, written when the
in-hand batch was gated.)

## IDEAS - memory.inc, all priced, NONE built

Bytes are ASSEMBLED where an instruction count is given (counted off the
base listing, `scratch/mem/base-big.lst`), otherwise est. "big" = kern_big
and kern_emu. All `.cold` unless said. Tier: the claim doors are COLD (one
call per allocation); `mem_cp_walk`, `mem_cp_next`, `mem_bcopy` are WARM to
HOT (a compaction).

**Hot parity**: `mem_claim_1` and everything below sit in `.cold` AHEAD of
`dsk_xfer`, `dsk_runcap`, `dsk_next_clus_x` (t_hotpar). The sum of what is
taken must be even on each kernel or end in a never-executed `nop`.

### The claim path

I1. **`mem_claim_1`'s 64KB-page block, rewritten** (-14, all kernels).
    Now 52 bytes (`.retry` to `.dmago`'s jump). Proposed, 38:
    ```
    .retry: mov cx, dx / and ch, 0x0F / add cx, [mem_dma]
            cmp cx, 0x1000 / jbe .fit
            or dx, 0x0FFF / inc dx / jz .fail     ; this page's top; 0 = past 1MB
            MEM_DIR / jz .retry                   ; going UP: that floor
            sub dx, [mem_dma]                     ; going DOWN: highest base in this page
            cmp dx, [mem_base] / jb .fail / jmp short .retry
    ```
    (a) the "no rule" test `cmp word [mem_dma],0 / je .fit` (7 bytes) goes:
    with a head of 0 the sum is at most 0x0FFF, which is `jbe` - mem_hifit's
    own header already says so. Cost: +32 clocks per candidate base of a
    claim with no head (4 instructions 68 against `cmp`+`je` 36), against a
    32-record `mem_next` walk per candidate (2,400+) and the `.own` loop
    (1,900): under 1% of one claim. (b) `and cx,0xF000 / add cx,0x1000 /
    jc` is `or reg,0x0FFF / inc reg / jz`, on DX directly. Values are
    identical in both directions, the past-1MB refusal included. CHECK:
    `.fail` must be in short reach of the first `ja` (see I3), and the
    MEMGRAN=16 knob's `.algok` block between `.retry` and this still
    assembles (NASM relaxes what no longer reaches).
I2. **`mem_claim_1`'s overlap scan without a scratch end** (-4, all).
    ```
    .scan: call mem_next / jc .publish
           [MEM_EVICT: call mem_pg_cheap / jnc .scan]
           mov cx, [ss:si+MC_SEG] / sub cx, dx / jae .ab
           neg cx / cmp cx, [ss:si+MC_PARA]       ; it starts below us: does it reach us?
           SKIPCX2                                ; over the cmp: CX is dead, no flag written
    .ab:   cmp cx, ax                             ; it starts at/above us: inside our run?
           jae .scan
           (overlap: mov dx,[ss:si+MC_SEG] / MEM_DIR / jnz .below / add dx,[ss:si+MC_PARA] / jmp .retry)
    ```
    `.nover`'s 6 bytes (rebuild the candidate end) go: the scan no longer
    spends CX as the claim-end scratch. CHECK: `.fit` still computes the
    end for the `[mem_top]` test; kern_small's `mem_evict` at `.publish`
    takes DX and AX, not CX (its comment about CX must be fixed).
I3. **`mem_claim_1`'s `.fail` in the middle** (-2, all): `.fail0: jmp
    .fail` (3) + `SKIPF2` (1) + `.fail: xor dx,dx` (2) becomes `.fail: xor
    dx,dx / jmp short .pf` (4) placed after `.dmago`'s `jmp short .retry`,
    and the success path falls straight into `.pf` (faster). CHECK: every
    `jcc .fail` in short reach on all four kernels (kern_small adds 11
    bytes of evict hooks, kern_mega ~25 in `.publish`).
I4. **`mem_claim_1`'s owner count counts DOWN** (-2, all): `mov si,
    MEM_OWNER_MAX` ... `dec si / jz .fail` inside `.own`, for `xor si,si`,
    `inc si`, `cmp si, MEM_OWNER_MAX / jae`. Same refusal (at the 8th
    match), earlier.
I5. **`mem_claim_1`'s direction split** (-2, all): `mov dx,[mem_base] /
    MEM_DIR / jz .retry / mov dx,[mem_top] / .below:` for the `jnz .hi /
    mov / jmp short .retry / .hi: mov`.
I6. **`mem_rank_bh` / `mem_rank_top` spend BX and AH** (big/mega -3,
    kern_small -1): drop `push bx` / `pop bx` and end `xchg ax, bx` for
    `mov al, bl`. Callers READ: mem_shed_one (BX reloaded at `.done`, AX
    popped), mem_compact (BX "spent since .rank"), mx_shedf (pusha; BX
    reloaded), osapi_mem_p `.avail` and mmf_osapi_mem_avail (BX is avail's
    output), mmf_osapi_mem_huge (`push bx` round it). **kern_small's
    mem_evrank needs BX** (mem_claim_1's owner): keep the bank under
    `%ifdef MEM_EVICT`.
I7. **`mem_pg_forget` dispatches through the table** (big -13, mega -13,
    small est. -15). Put the rows with more than a word to forget FIRST,
    their PGO_BASE the HANDLER (`dsk_fatw_demote`, `ico_demote`,
    kern_small's `fmv_demote`), then a label `mem_pg_words`; `.hit:` is
    ```
    cmp si, mem_pg_words + PGO_BASE / jb .call
    shl cx,1 / add cx,[si] / [mega: cmp si, mem_pg_modrow+PGO_BASE / je .mod]
    mov si, cx / and word [si], 0 / SKIPCX2
    .call: call [si]                               ; BX = the owner, as now
    ```
    Nothing outside memory.inc reads `mem_pg_own` (grep: kernel, tests,
    tools). The handlers are `.cold` near procs, `.cold` keeps its offsets
    when it slides / is adopted by a ROM or the HMA / runs above 1MB.
    Each handler is entered with exactly the registers it has now (CX = d,
    AX = the tag, BX = the owner).
I8. **`mem_pg_forget` without `pushf`/`popf`, without the BX bank, and
    (not kern_small) without the AX bank** (big/mega -6, small -4). No
    caller reads the flags (mem_shed_one's next is `and word`; mx_shedf's
    `mov ax`; mem_evict's `and word`; mem_cp_walk `.dropped`'s `pop bx /
    and word`), none reads BX after (walk banks it itself), and only
    kern_small's mem_evict holds a value in AX (the size, for mem_evmv).
    **The handlers LEAN on these banks** - dsk_fatw_demote "AX and BX are
    SPENT - mem_pg_forget pops both", dsk_fatw_home "mem_pg_forget ends in
    a popf", ico_demote/fmv_icostale "AX, CX, SI and the flags are spent" -
    so the spends now reach the callers, which is what the caller audit
    above is for. IF: no handler changes it (dsk_fatw_demote READS it with
    `pushf / pop bx`; mem_free_x under `.mod` is balanced). Fix the five
    header comments in disk.inc/files.inc in CROSS-FILE.
I9. **`mem_hifit` without the AX and DI banks** (-4, all): nothing in it
    writes AX (mem_runfree and mem_next keep it; READ line by line), and
    both callers have DI dead (mem_regrowp `.move` reloads it from CX,
    kern_small's mem_evmv `xor di, di`s).
I10. **`mem_bcopy` without the CX bank** (-2, all; faster): no caller
    reads CX after (mem_cp_walk: "CX and DX are spent"; mem_regrowp pops
    its own; mem_evmv is KENT).
I11. **`mem_bpara`'s direction as a mask** (-4, all; cycle-neutral going
    forward, faster going back): `mov si,cx / shl si,1 / dec si / dec si /
    and si, dx` for `xor si,si / or dx,dx / jz .go / mov si,cx / shl si,1 /
    dec si / dec si`, with mem_bcopy's `.up` `dec dx` (DX = FFFFh) for
    `inc dx`. Forward: old 8+8+16 = 32, new 8+8+4+4+8 = 32. kern_mega's
    mega_bparaf reads DX by `neg bp` (non-zero), READ (mega.inc:11647-57).
    No caller reads DX out as 0/1.
I12. **`mem_own` on kern_small is six instructions** (kern_small -32):
    no claim on kern_small is ever owned by MEM_K_DRV (the ONLY two
    mentions of 0FF03h in the whole kern_small listing are mem_own's own),
    so the driver arms are dead there. With `mem_owner_of_x` (whose only
    other caller, drv_owns_seg_x, is kern_big's) written in:
    ```
    mem_own: push dx / push si / mov dx, es / mov bx, dx
             call mem_find_own / jc .out
             cmp word [ss:si+MC_OWN], INST_MAX / cmc
    .out:    pop si / pop dx / ret                 ; BX = ES either way
    ```
    20 bytes for 36 + 16. CHECK: kern_small really has no second caller of
    mem_owner_of_x (driver.inc's kern_small arm).
I13. **`mem_own` on the other kernels** (big/emu/mega -6): (a) the
    second-image test is `call mem_owner_of_x / jc .no / cmp bx, MEM_K_DRV /
    jne .no` (11) for the `push dx/si ... mem_find_own ... pop` (14) - one
    live record per base, so "the claim based at BX is owned by MEM_K_DRV"
    is "its owner is"; (b) `.no: mov bx, es / jmp drv_owns_seg_x` (5) for
    `call / jnc .yes / ret` (8): drv_owns_seg_x keeps BX and its CF = 0 is
    `.yes`'s answer already. CHECK (a) on a build with neither HMA_DRV nor
    KERN_MEGA, where `.no` is a bare `ret` wanting CF = 1 (`cmp bx, K_DRV`
    leaves CF = 0 for an owner above it): use `sub bx, K / neg bx / mov bx,
    es / ret` there.
I14. **`mem_sum_kb` answers, it does not add** (-7, all): both callers
    (osapi_sys_kb_x, twice) pass AX = 0. `.done: mov cl,6 / shr dx,cl /
    xchg ax, dx` (-1), osapi_sys_kb_x's two `xor ax, ax` go (-4),
    mem_owned_kba's `xor ax, ax` goes (-2).
I15. **`mem_sum_kb`'s class tests share one compare** (-3, all): `sub cl,
    MEM_PG_MIN / cmp cl, 4 / jb .scan / je .take / or bx,bx / jz .take`
    (kern_small: `... / jnz .scan`) for two compares either side of the
    `or`.
I16. **`mem_regrowp` `.move` through CX** (-1, all): `mov cx,[ss:si+MC_DMA] /
    and ch, 0x3F / mov [mem_dma], cx`; CX is dead there and mem_hifit
    answers in it. The knob's `test di, MC_DISK` becomes `test ch`.

### The compactor (kern_big, kern_emu, kern_mega)

I17. **`mem_reloc_call` through the two doors that exist** (big/emu -22,
    kern_mega est. -34, `.lowbss` -4 on all three). The kernel arm is
    `call ct_cw_mem_disp` (DS is already the kernel's, BP the proc - the
    door the routine's first call uses); the package arm is `mov ds, ax /
    call KERNEL_SEG:drv_pkg_disp`, which IS "far-call DS:PKG_DISP, or the
    HMA's dispatcher when DS >= DRV_HMA_SEG, or on kern_mega the code
    alias" (driver.inc:7177, and driver.inc:2746 already uses it from
    `.cold`). `mem_fptr` (4 bytes of `.lowbss`) and the whole `.go` /
    `.mpkg` / `.mgo` block go. A proc is handed BX/DX/SI; it now sees the
    caller's CX and AX = the owner word rather than PKG_DISP and its own
    segment: READ every kernel proc (fm_reloc, img_reloc, mem_rr_none, and
    kern_mega's one-store procs) - none reads either; a package's contract
    names BX and DX. On kern_mega mem_reloc_call is reached only in REAL
    mode (mem_cp_walk tells nobody under `[mega_on]`), where MEGA_CSELTOP
    leaves the segment alone.
I18. **`mem_is_region` takes the slot in AX and spends it** (-8: itself
    -4, mem_reloc_call -4). Both callers hold the owner in AX or can
    (mem_reloc_call has it there already and copies it to BX only for the
    call; mem_can_move loads `mov ax,[ss:si+MC_OWN]`, whose two `cmp ax,
    imm16` are a byte shorter each, then `mov bx, ax`). AX is dead after
    it at both. 19 bytes: `KDOOR inst_ptr / test byte [di+I_KIND],KIND_PKG /
    jz .out / MEM_VAL ax / sub ax,[di+I_SPTR] / neg ax / cmc / .out: ret`.
I19. **`mem_can_move` without the AX bank** (-2): both callers' walks
    hold nothing in AX across it (mem_cp_walk's banner; mem_avail_lvl_p
    reloads). And **`inc byte [mem_wpin]`** for `mov byte [mem_wpin], 1`
    (-1): mem_cp_walk zeroes it at its start and a walk visits at most
    MEM_MAX records; the only reader is mem_compact straight after a plan.
I20. **`mem_in_nest` walks down by index** (-4): `mov di,[wm_pkgd] / cmp
    di, WM_PKGD_MAX / ja .yes / shl di,1 / .n: dec di / dec di / js .no /
    cmp [di+wm_pkgs], bx / jne .n / .yes: stc / ret / .no: clc / ret`. No
    CX, no banks: both callers are mem_can_move, which restores DI itself.
I21. **`mem_in_xfer` as one subtraction** (big/emu -11, mega est. -13):
    `mov ax,[mem_pinimg] / cmp ax,[ss:si+MC_SEG] / stc / je .out / mov ax,
    [mem_pinseg] / [mega: KPARA] / sub ax,[ss:si+MC_SEG] / cmp ax,
    [ss:si+MC_PARA] / .out: ret` (20). Unsigned `pinseg - base < para` is
    the range test: a pinseg below the base (0 = none, included) wraps to
    at least 10000h - base, above any length a claim under `[mem_top]` can
    have. No banks: both callers have AX as scratch (with I19) and BX is
    no longer spent. (kern_mega: `call mem_val` for the first compare, as
    now.)
I22. **`mem_pg_cheap` (the non-evict kernels) in 14 bytes** (-5): `mov
    al,[ss:si+MC_OWN+1] / cmp al, MEM_PG_MIN / jb .no / cmp al,
    [mem_pg_rank] / cmc / .no: ret` - `jb` arrives with CF = 1 already, and
    `cmc` turns "cheaper" into CF = 0. No AX bank: its two callers on those
    kernels are the walks.
I23. **`mem_cp_walk`** (-14): (a) no AX and SI banks (-4): mem_compact, its
    one caller, reads neither after; (b) the door test on bytes: `mov al,
    [ss:si+MC_DMA+1] / xor al,[mem_cp_msk] / js .door` (-2); (c) `mov bx,
    di / xchg bx,[ss:si+MC_SEG]` for the load and the store (-1); (d)
    **`.pinned` asks mem_pg_cheap FIRST and loses its `cmp byte
    [mem_pg_rank], 0 / je .barrier`** (-7): a rank of 0 makes mem_pg_cheap
    answer "not cheap" by itself, the three predicates have no side effect
    so their order is free, and the common pinned claim (not a cache) is
    then one call instead of a compare and three - FASTER on the walk.
I24. **`mem_cp_dest`** (-7): `or di, 0x0FFF / inc di / jz .stay` for `mov
    cx,di / and cx,0xF000 / add cx,0x1000 / jc .stay` and the later `mov
    di, cx`. DI is reloaded on every path out of there.
I25. **`mem_cp_sub` without the BX bank** (-2): all four arrivals
    (mem_cp_gap and mem_cp_tail, from the walk and from mem_avail_lvl_p)
    reload or recompute BX next.
I26. **`mem_compact`** (-31, in parts): (a) `xchg ax, di` for `mov di, ax`
    (-1); (b) hold need-1 in DI (`dec di` after `.rank`): `cmp cx, di / ja
    .doit` with no `or di,di / jz .nowt` (-3; a need of 0 is FFFFh, never
    exceeded); (c) `.nowt`'s two byte tests as one word: `mov ax,[mem_wpin] /
    dec ax / cmp ax, 0xFF / jae .flip` (-5; mem_wpin and mem_parked are
    neighbours, assert it); (d) `.flip: xor word [mem_cp_msk], -1 / jnz
    .plan` falling into `.both`, whose first `not` it has just done (-10),
    with `.doit` moved above it; (e) `.doit: mov bx, sp / jmp short .b2`
    into `.both`'s second `call mem_cp_run / or bx, dx` (-3); (f) **the
    `[mem_cp_busy]` test at the top is unreachable** and goes with `.none`,
    the tail becoming `cmp bx, 1 / jmp kretc_di` (-9): its three callers
    are mem_claim_x (which tests the byte itself two instructions earlier),
    mem_unblob_x (the boot) and mem_cpq_run_x (ui_task step 0a, which no
    relocation proc can be inside). Say so in the banner.
I27. **`mem_cpq_run_x`** (-1): `xor bx, bx / xchg bx,[mem_cpq]` reads and
    clears in one.
I28. **`mem_avail_lvl_p`** (-4): `mov ax,[ss:si+MC_DMA] / or ax, ax / jns
    .lo` for the `test byte` and the later load (-3); `xchg ax, cx` for
    `mov ax, cx` at `.tail` (-1, CX is popped).
I29. **`mem_cp_next` without the AX bank, its pops written out** (0
    bytes, about -40 clocks a call on the compactor's inner walk): `push
    ax` goes and `jmp kretc_dx` becomes `pop dx / pop cx / pop bx / ret`.

### kern_small only

I30. **`mem_bigrun` without BX and SI banks** (-4): mem_avail_lvl_p, its
    one caller, loads both next. And start BX = 0 and jump into the loop's
    `call mem_runat` for the floor candidate (-1).
I31. **`mem_evict`'s overlap test by subtraction** (-1, est.): I2's shape
    with AX the size; `mov cx, dx / add cx, ax` at the top goes.

### kern_mega only (NOT re-read against the listing: leads)

I32. msp3/shmem's DEFERRED list stands (mem_ishidx inline ~-16, mx_shedf
    -> mx_killf ~-7, osapi_mem_regrow_x as pusha ~-3 behind stkwater,
    mem_hrecf's store-then-reload ~-1..-3).
I33. `mem_ringtop`: `or cx, 0x0FFF / inc cx` for `and cx,0xF000 / add cx,
    0x1000` (-3, protected mode only, same arithmetic as I1).
I34. With I17, kern_mega's `mem_reloc_call` loses `.go`'s `cmp ax,
    KERNEL_SEG / jne / KDATAR_CA / mov ds / jmp / cmp byte [ss:mega_pm] /
    je / sub word [ss:mem_fptr+2], 8` outright: measure it.

### Mine, small, unbuilt

I35. `xm_caps`' kern_big `.none` arm (8 bytes) is kern_small's whole
    `xm_caps` body; no shorter form found.
I36. `osapi_mem_compact_x`'s `.no: stc / retf`: no `stc / retf` in short
    reach on kern_big.

## REFUSED

1. **`evq_mup`: `inc byte [wm_wkdef]`** for `mov byte [wm_wkdef], 1` (-1):
   wm_wake posts again from WKQ_EATEN, so a package that kicks from a
   worker through a long drag raises the byte without bound between two
   ui_task passes, and a wrap to 0 loses the redo: a window deaf for the
   session (SPEC.md 74.1.1's own failure).
2. **`xm_dsp` through `drv_pkg_disp`** (-1): about +65 clocks on every
   dispatch (its HMA arm's pushf / compare / popf), on xm_copy.
3. **`XMC_DIR` as DI's low byte** (-2..-4): the private ABI says 0/1
   (xmabi.inc, fingerprinted by abilock); both images test zero/non-zero
   today, but the field's contract is not this pass's to widen.
4. **The defensive `cld`s** (mem_claim_1's `.publish`, mem_bcopy,
   mmf_osapi_claim_snapshot, osapi_sys_kb_x, evq_push/pop): the owner's
   standing decline (HANDOFF-P14).
5. **`mem_cp_sub` as `sub / xor m / sub m`** (-2): loses the borrow the
   keep branches on ("the walk has gone wrong").
6. **`mem_next` walked DOWN, or through a shared `stc / ret`**: order is
   visible (mem_shed_one's tie-break), and the other form is +1.
7. **`mem_shed_one` through `mem_pg_cheap`** (0): the best-so-far level
   would have to live in `[mem_pg_rank]`.
8. **`mem_bcopy`'s two chunk loops as one** (-1): two pushes and two pops
   a chunk on the copy.
9. **`mem_cp_dest`'s two legality arms as one complemented compare** (0
   to +1).
10. **`mem_claim_1`'s straddle test in mem_cp_dest's xor form** (-1): a
    head of 0 then reads as a straddle at every page floor, so the "no
    rule" test I1 deletes would have to stay.
11. **A bigger `mem_bcut` chunk** (0 bytes, about -3% of a copy): correct
    by the overlap argument and mega_bparaf takes up to FFFh paragraphs,
    but it is speed only and was not measured.
12. Earlier passes' refusals in these files were not re-proposed:
    `mem_cp_next` through `mem_next` (ksp21), `clip_drop`'s `xchg` (ksp21),
    `osapi_sys_kb_x` / `mem_pg_forget` on kentc_di (ksp21), mem_regrowp's
    `mem_dsk` byte (vsp1), osapi_mem_regrow_x as pusha (vsp1).

## WANTS THE OWNER

1. **The `[mem_cp_busy]` re-entrancy guards** in `mem_claim_x` (`.retry`),
   `mem_free_x`, `mem_regrowp` and `mem_avail_lvl_p` (with its `.nested`
   arm): about **-35 bytes of `.cold`** on kern_big, kern_emu and
   kern_mega (7 each, 14 for avail). They refuse a RELOCATION PROC that
   claims, frees, regrows or sizes inside the walk, which SPEC.md 66.3 rule
   3 already forbids. Under "packages are trusted; a resident guard is for
   OUR catastrophic, visible mistakes" they are candidates; without them a
   proc that breaks the rule corrupts the map silently instead of being
   refused. Not built. (I26 (f) is different: that one test is
   unreachable.)

## WANTS AN ABI BREAK

None found. `XMC_DIR`'s 0/1 (REFUSED 3) is the private kernel/XMEM.DRV ABI.

## CROSS-FILE

1. **core (`kernel.asm`): `api_refuse` on kern_big and kern_emu** is `mov
   ax,1 / stc / ret`, five bytes; `xmem.inc`'s `xm_e1` is now that answer
   (AX = 1, CF = 1, nothing else written; it passes a `test ax, imm16` on
   the way, so ZF/SF/PF are not the caller's). `api_refuse equ xm_e1`
   under `%ifdef KERN_BIG` (not kern_mega, which has its own): **-5
   `.text`** on kern_big and kern_emu. kern_small already does this with
   `xm_copy`.
2. **core (`kernel.asm`, kern_mega): `osapi_xmem_sel` and `osapi_xmem_run`**
   are the last callers of `xm_ownbl` (8 bytes). If both `.cold` bodies
   they call took the owner from `inst_caller` themselves the routine
   would go; no net byte found, noted so nobody deletes it.
3. **boot (`xmem.inc`'s `.boot3` `xm_boot_x`)**: it banks eight registers
   for one caller (`drv_boot_x`'s `B3CALL`); if that caller holds nothing
   across it, **-16 `.boot3`** (est.). Not read further: boot's hunk.
4. **disk-a / disk-b (`disk.inc`)**: declare `dsk_dseg` beside `ico_seg`
   and `dsk_rah_seg` and memory.inc's `MEM_RR_ONE dsk_dseg` folds into
   `MEM_RR_ROW ico_seg, 3, 2`: **-4 `.text`** on kern_big/emu (both edits
   together; kerndos assembles disk.inc too).
5. **disk-a/b, files-a (with I8)**: the headers of `dsk_fatw_demote`,
   `dsk_fatw_home`, `ico_demote`, `fmv_icostale` say mem_pg_forget banks
   AX, BX and the flags; after I8 it banks CX and SI only and its CALLERS
   are who have AX, BX and the flags dead. Comments only.
6. **input (`vmmouse.inc`, kern_emu)**: `vmm_dsp` reads `[es:vmm_row+
   DRVR_ENT]` and `[es:vmm_row+DRVR_SEG]` with ES = DS = the kernel's;
   item 12's `es:`-less read may apply (-2, est.): check DS at its callers.

## READ / NOT READ

* **READ closely, with the kern_big listing beside it**: all of
  `events.inc`, `clip.inc`, `xmem.inc`, `xmabi.inc`; all of `memory.inc`
  (lines 1-6950) - every routine kern_big assembles, and kern_small's
  `mem_pg_cheap`/`mem_fatw_dirty` pair, `mem_evrank`, `mem_evict`,
  `mem_evmv`, `mem_runat`, `mem_bigrun`, `mem_own` against the kern_small
  listing.
* **READ as source only, NOT against the kern_mega listing**: the
  `%ifdef KERN_MEGA` arms of `memory.inc` - `mem_claim_x`'s and
  `mem_claimp_x`'s pool arms, `mx_shedf`, `mem_ishidx`/`mem_ishiax`,
  `mem_cselc`, `mem_kdatac`, `mem_mp*`, `mem_val`, `mem_hipool`, the
  `mem_t*` doors, `mem_ivt_relocf`, `mmf_osapi_mem_huge`,
  `mmf_mem_claim_ownhi`, `osapi_mem_regrow_x`/`_c`, `mem_hrecf`,
  `osapi_mem_p`'s arm, `osapi_mem_movable_x`'s arm, `mem_own`'s arm,
  `mem_ringtop`. msp3/shmem was the last close pass over them.
* **NOT READ**: `xm_sniff` (`.ovl`) and `xm_boot_x` / `mem_init_x`
  (`.boot3`) beyond a skim - boot's; the MEMGRAN=16 (`MEM_ALIGN_CLASS`),
  `B3_POISON` and `NOCOMPACT` knob arms (not shipped; they must still
  assemble after I1, I16, I24).
* **Callers read for the taken items**: `evq_*` - wm.inc:2391 (wm_wake),
  ui.inc:271-330, 425, 749, 814, 1745, 3386, snd.inc:996, blank.inc:384,
  fsx.inc:595, mouse.inc:3721, kernel.asm:3171 (the inline cell);
  `OSAPI_CLIP_GET` - sheet.asm:10678, wdutil.inc:203, word.asm:13272,
  win16.asm:2448, w16dlg.inc:2860, w16clip.inc:113, notepad.asm:7586,
  texpad.asm:4742, scribe.asm:11169, scutil.inc:213, calc.asm:2271,
  atedit.inc:1498, kamath.inc:1893, os88thunk.asm:2656/2693 (CF or
  nothing, every one); `xm_*` - kernel.asm's cells, diskops.inc:274-277,
  fsx.inc:2994, hiber.inc:71, instance.inc:862, mouse.inc:1728 and
  snd.inc:1137 (kern_small's `xm_copy` as the shared refusal).

## ROWS TO RUN (named, not run)

* the event ring: `evqfull`, `wakedrain`, `dragui`, `deskdrag`, `wdclick`,
  `wddrag`, `fdlgchoose` (it writes `evq_tail`/`evq_count` by symbol),
  `kbdpreempt`, `hma286` (reads `evq_count`);
* the clipboard: `atclip`, `brclick`, `brarena`, `pxsave`, `win16calc`,
  `mega` + `brmega` (kern_mega's clipboard);
* the store above 1MB: `xmcheck` (tests/xmtest), `megaxm`, `megaxmove`,
  `mega-rdxms`, `megacaps`, `megatmmem` (the walk), the cloner's XMS arm
  (`clone*` rows on a 286 machine), `tmsmall` (kern_small's refusals),
  `box-*` rows that load XMEM.DRV on a 286 (`tests/box86port.txt`);
* teardown through `xm_release_rec`: `megapiclose`, `instkeep`, `ethernet`
  (NETV_GONE), any EMS row (`ems*`);
* `hotpar`, `megaseg`.

## DEFECTS FOUND

None in behaviour. Two stale comments met while reading, not fixed (no
code edit was in hand in memory.inc): `mem_cp_walk`'s "mem_avail plans
through here (SPEC.md 66.10.3)" beside its `push di` - mem_avail has had
its own inline walk since size pass 10 and mem_compact is the only caller;
and three blank lines after `call kentc_di` in `mem_shed_one` and
`mem_compact` where pushes stood.
