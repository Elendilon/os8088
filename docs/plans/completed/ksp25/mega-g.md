# ksp25 mega-g: SEG_FLAT32 / SEG_CALL32, the DOS park, the resume, the init tail

## LANDED (by the landing agent; this section wins over what follows)

IN HAND 1 (SEG_FLAT32 / SEG_CALL32 rewritten) is committed. **The proof
completes**: `harness.py` (386 protected mode, the kernel's own bytes, 300
scenarios - every return, hostcall, IRQ, all 240 exceptions, every refusal)
prints the same line for base and new in 295, and the five that differ are
SEG_FLAT32's refusals, which now hand DX back as it came: the SDK's own words
("every other register kept"), where the base returned a linear high word. The
planted break shows in 10. The knobs MEGA_DIAG, MEGA_TRAPLOG, both, and MEGA_E9
assemble. Gates: `make mega`, `make`, stkbalance 0, ovlchk, checkdocs.

kern_mega: `.mega` **-918** (the two template copies are `lodsb/stosb/loop`, +4 on the
draft: t_asmrules refuses a REP with an override); the other kernels
byte-identical. The old `mega_c32_*` cell equates are gone.

**unicorn and QEMU check no segment limit and accept code a real 386 faults
on: 86Box's `386sx-doom` and a 486 profile are owed before this ships.**

Kernel size pass 25 (BRIEF.md), KERN_MEGA agent `mega-g`. Branch
`ksp25-mega-g`, base `f04724c0a`. Owns `kernel/mega.inc` from the
`SEG_FLAT32 / SEG_CALL32` banner (base line 15274) to the end,
`megados.inc`, `megapark.inc`, `megares.inc`, `megainit.inc`.

**CHECKPOINT NOTE** (the owner's instruction, 2027-01-01): written so that
another agent can take the area over cold. Sections below say what is
committed, what is in the tree uncommitted, and every idea priced or noticed.

## BASE (assembled, `secs.py`, build 897)

kern_mega: `.text` 45,328, `.bss` 5,240, `.cold` 50,162, `.lowbss` 5,600,
`.mega` 23,152 (kernsize's figure: `MEGA_SIZE`, the persisting part;
`MEGA_ALL`, the section with its init tail, is 24,656 = 0x6050), all
sections 129,818. The init tail is 1,504 bytes under a 1,510-byte scratch
(6 free). HIBER.DRV on kern_mega: `.modh` 11,407. kern_big, kern_small and
kern_emu assemble none of these files' code.

`MEGA_CODE_KB` is 74 and `.mega`'s rung 25,088: **86 bytes off the persisting
`.mega` (96 with the paragraph rounding) gives 1KB of pool back and a 512
rung of `KERN_SIZE`** (not a design input; a by-product of item 1).

## TAKEN (committed)

None yet at this checkpoint.

## IN HAND (in the tree, NOT committed; saved as `/home/user/ksp25/handoff/mega-g-wip.patch`)

**1. SEG_FLAT32 / SEG_CALL32 rewritten** (`mega.inc`, the whole block from
the banner to the end of the stub template; it had never had a size pass).
It ASSEMBLES (`nasm -w+error`, kern_mega): the block is **1,832 -> 908
bytes, `.mega` -924** (`MEGA_SIZE` 23,152 -> 22,228), nothing else moved.
What is left to prove: the unicorn harness below must show base and new
agree on every scenario, then the gate (`make`, `make mega`, stkbalance,
ovlchk, the MEGADIAG/MEGATRAP knob builds). If the harness cannot be made
to agree, REVERT `kernel/mega.inc` and keep this description.

What changed, so a successor can judge or redo it:

* **The stub template is 185 bytes, not 815.** The 32 per-vector stubs
  (16 exceptions, 16 IRQs) were 16-byte `push dword n / jmp near` slots
  padded with NOPs (512 bytes of `.mega`). They are now GENERATED at copy
  time: `push imm8 / jmp short`, 4 bytes each, by a `stosd / add eax,
  0xFC000100 / loop` run (vector +1, jump -4). The template is copied in two
  pieces (T1, T2) with the generated stubs between: exception stubs jump
  BACK to `.exc` (T1's end), IRQ stubs jump FORWARD to `.irq` (T2's start),
  so every jump is short. `.unh` (an unrouted vector) is `push -1` falling
  into `.exc`; `mov ah, 1` makes the reported vector `0x1FF` as before.
  `.exc` tells the six error-code vectors by `bt` against `0x7D00`.
* **The copy and the IDT go through `MEGA_SEL_XA`** aimed at the scratch
  (`mega_xdescf`), under `[sch_lock]` - that pair's own rule (mx_lcopy's
  note) - so they are plain 16-bit `rep movsb` / `stosd`. The lock is taken
  right after the record is validated (the base took it at the very end).
  The base copied 815 bytes one `a32 mov` at a time and wrote 288 gates
  through a called `.putgate`; the new setup is about 13k clocks on a 386
  against about 31k.
* **The 256 gates are six runs off a six-byte table** (`.cnt`: 16 stubs, 16
  unrouted, 8, 72, 8, 136) through one 16-byte `.gate`.
* **One way back into 32-bit mode.** The base kept three far pointers
  (`irqret`, `hcret`, `go`) and a separate `st_enter`. Now there is one far
  pointer (`mc3_go`) to `.back`, which reloads the 32-bit stack and reads
  CF: 1 = an IRQ's `iretd`, 0 = a hostcall's return. **The first entry is a
  hostcall's return too**: the kernel writes, under the entry's stack, the
  frame `.back` pops (16 bytes it pops as registers - whatever is in the
  package's stack memory there -, the entry's EIP for `.back`'s `ret`, then
  `.ret`'s address and arg0, which is what the entry itself finds exactly as
  before: `[esp]` = the stub's return, `[esp+4]` = arg0, EAX = arg0, IF = 1).
  The kernel therefore writes 4 bytes lower than it did (`stack_esp - 12`)
  and READS `stack_esp - 28 .. - 13`. All of it is below the entry's own
  stack pointer.
* **The cells are a new layout** (`mc3_*`, 68 bytes at `mega_c32`, defined
  in my range with an `%error` against `mega_npe`), in the order
  mega_segcall32 writes them with `stosw`/`stosd` off the record read by
  `lodsw`/`lodsd`. The old `mega_c32_*` equates at `mega.inc` 9227-9249
  (mega-e's lines) are now unused (CROSS-FILE). The 32-bit stack cell
  `mc3_s32` follows `mc3_hcargs`, so os88_hostcall's stub writes its four
  arguments (`movsd` x4) and the stack (`stosd`, `mov [es:edi], ss`) in one
  run. `mc3_k16` holds SP zero-extended, so the stubs' `lss esp` needs no
  `xor esp, esp` in front. `mc3_kidtr` is the kernel's IDTR taken by `sidt`
  at the call, so the IRQ path loads no KDATA selector.
* **The caller's frame is read back off the stack**: the push order is
  `bp di dx cx bx ds es si fs gs`, so `mega_c32_done16` takes the record by
  `les di, [bp+4]` and `mega_c32_hc16` the caller's DS by `mov ds, [bp+6]`;
  the `ctx` and `cbds` cells are gone. The result run (`ret_val`,
  `fault_vec`, `fault_eip`) is copied by `movsw` x3 and `lodsd`/`stosd`, so
  EAX (and AX) on return is `fault_eip` as before.
* **The refusals** share one unwind (`mega_c32_unw`, mega_c32_done16's pops);
  `mega_c32_386` is both verbs' CPU test; SEG_FLAT32's two answers share
  their pops (`CLC_OR_STC`), its three relaxed `jcc` are short, its dead
  `or cx, cx / jz` after `mx_inblk` (a live block's KB is never 0) is gone
  and `cmp si, mx_tab_end / jae` is `jc` (mx_inblk's own answer). A refusal
  through `.bad` now returns DX as it came (the SDK says "every other
  register kept"; the base returned the selector's linear high word there).
* **mega_c32_setidtr is inlined** in `mega_c32_in` (the shared tail of the
  first entry and a hostcall's return) and its six 32-bit push/pops are gone
  (neither caller read those registers).
* **No string instruction has an address-size prefix or is followed by an
  instruction with one** (early 80386 steppings use the wrong register
  width there; the base avoided string instructions altogether).

Speed, counted in 386 clocks (to be re-counted into the note when it is
gated): the hostcall path loses about 60 clocks (one selector load fewer,
no `setidtr` call and no 32-bit push/pops; +12 for the string stores); the
IRQ path about 50 (no KDATA load, no copy of the gate into a cell, no DS
reload after the ISR; +10 for `stc` and `jc`); the per-call setup about
18k. Refusal precedence is unchanged: CPU (2), busy (5), record (3).

Behaviour that differs, all outside the documented contract: DF is 0 on the
16-bit side of a hostcall and on return (`cld`; the base passed the 32-bit
side's DF through); the registers the entry does not own (EBX ECX EDX ESI
EDI EBP) hold other junk at entry; SEG_FLAT32's `.bad` keeps DX.

**The harness** (`/home/user/ksp25/scratch/mega-g/h/`: `harness.py`,
`t32.asm`, `h16.asm`, `pk16.asm`; `../bin/asm.sh <tag>` assembles the
worktree's kern_mega to `scratch/mega-g/<tag>.{bin,map,lst}`): unicorn in
386 protected mode running the kernel's own `.mega` and `.text` bytes over a
GDT/LDT/IDT/MXT laid out as the kernel's; the CPU's interrupt entry is the
harness's. `python3 harness.py base` and `python3 harness.py new` print one
line per scenario (SEG_FLAT32: whole block, sizes, every refusal;
SEG_CALL32: return, hostcall with and without host_cb, two hostcalls, IRQs
20h/21h/27h/70h/77h, three in a row, with other selectors in ES/FS/GS, right
after a hostcall, all 240 other vectors as exceptions, three `idt32_off`
values, every refusal); the two outputs must be identical. State at the
checkpoint: written, first run on the base in progress, not yet compared.

## IDEAS (priced or noticed; none built unless listed under TAKEN/IN HAND)

All kern_mega only. `.modh` is HIBER.DRV's image (megapark.inc and
megares.inc are assembled there): quote unpacked and packed.

megapark.inc (`mpk_stub`, 549 bytes; cold: once per DOS trip's return):
* **P1. The cells check as two `repe cmpsw`** (est. -15 `.modh`). The entry
  pushes `si, di, cx` FIRST (memory order PKB, PBASE lo, hi = `MPK_SAVE`'s
  first six bytes), then the five it pushes now; after the five-word compare
  SI is at those three: `mov di, MPK_SAVE / mov cl, 3 / repe cmpsw / jne
  .badc` replaces the three `mov ax / cmp ax / jne` (27 bytes). Check: the
  stub's stack has room (128 bytes; deepest use about 50).
* **P2. The wake as data** (est. -12): put `dw mega_dwake, MEGA_SEL_CODE`
  after `mpk_tabs` and make the second `repe cmpsw` eight words (DI ends at
  `MPK_C_WAKE`, which follows `MPK_C_KIDTR`); the two `cmp` against
  `MPK_C_WAKE` go. `mega_dstubup` copies only 12 bytes over `mpk_tabs`, so
  the four stay as assembled. **This also drops the dead `cmp ax,
  mega_hbwake / je .cells`**: nothing writes `mega_hbwake` into a park
  header since megares.inc (MPK_C_WAKE's own comment), so a header holding
  it is damage, and the stub would refuse it instead of jumping there. A
  refusal-path change for an input no kernel writes: say so in DEFECTS.
* **P3. `.xcopy` in place** (est. -22): work on the record at [SI] instead
  of pushing six words and `add sp, 12`. The copy list is outside nothing
  that is re-read (the sum is already checked; W7 clears the anchor first).
  NOT for the sum loop `.reg`: the region list is itself inside the sum.
* **P4. `.desc` by `stosw`** with ES = 10h (true at all three sites) and an
  entry `.desc18` that loads `mov di, MPK_GDT + 0x18`; the second
  descriptor in `.xcopy` follows the first (+0x20), so its `mov di` goes
  (est. -13).
* **P5.** `.cpy`: NCPY is at least `MPK_PCPY` (4) for a park, so `or bp, bp
  / jz` goes and the loop ends `dec bp / jnz` (est. -4; pin with `%if
  MPK_PCPY < 1`). `.reg`'s two `mov bx, sp` as one `mov bp, sp` (est. -1).

megares.inc (`mrs_stub` 442, `mr_move` 74, `mr_read` 198, `mr_a20` 99,
`mr_sum` 46, `mr_ldrun` 33; cold: once per resume, but `mr_sum` runs per
word of the image):
* **R1.** `mrs_stub`'s init by `stosw`/`movsw` (`MR_ACC`, `MR_RUN`, then
  `MR_S0/MR_SN` -> `MR_K/MR_LEFT`, then 512 -> `MR_SKIP`: the cells are
  adjacent), est. -7.
* **R2.** `mr_read` keeps every register (pusha/popa), so `.secn`'s
  `push cx / pop cx` (-2) and `.one`'s `mov ax, [MR_K]` reload (-3) go.
* **R3.** `MR_BYTES` in BP (`mov bp, cx / shl bp, 9`; est. -5), `xor di, di
  / xchg di, [MR_SKIP]` (-4), `.disp`'s `cmp di, [MR_BYTES] / jae` folded
  into `mov cx, bp / sub cx, di / jbe .sec` (-4), `MR_K` in BP for the
  `.cnv` phase (est. -11; `mr_read` keeps BP).
* **R4.** `.cnv`: `mov dx, ax / or dx, 0xFF80 / neg dx` for the four
  instructions that make 128 - (AX & 127) (-3); the 127 cap as `or cl, cl /
  jns / dec cx` (CX is 128 at most there; -3); `mov si, bx` for `mov si,
  MR_SCR` (-1); `and word [MR_K], 0` (-1).
* **R5.** `mr_sum` inlined (one caller; its `push cx / pop cx` are dead
  already: it counts in BX) with `push es / pop ds` for the `MR_BNC` load
  and `lodsw / add di, ax` for `add ax, [si] / inc si / inc si` (est. -10,
  and faster per word on a 286: 7 clocks against 11).
* **R6.** `mr_ldrun` need not keep SI or ES (neither caller reads them
  across it: est. -4).
* **R7.** `mr_move`'s descriptors by one `stosw` run (est. -9) and its
  `add sp, 2` before the jump to `.fail` (which never returns and sets no
  stack: -3; stkbalance may want a pragma, as `mr_read.bad` has none).
* **R8.** `mr_read`: the extent walk subtracting from AX directly (no DX
  sum, est. -5); `MR_LBA` as `xchg ax, di` around the two divides (-5);
  `MR_CNT` in BP (est. -7) and `MR_SECT` in SI with the retry count in DI
  (`or cx, si`: SPT is 63 at most; est. -4).
* **R9.** `mr_a20`: `.t`'s `cmp / je / stc` as `sub ax, bx / neg ax` (-1);
  `.w`'s `stc` after `loop .p` is dead (CF = 1 from the last `.t`; -1).
* **R10.** `.fail`: the `MRF1` mailbox by `stosw` (est. -3); `mrt`'s swap by
  `lodsw / xchg ax, [es:si-2] / mov [si-2], ax` (-1).
* msp3 megados REFUSED `jcxz .secd` (out of reach); moving `.sec`'s test to
  the loop's foot with an entry jump is est. -1 if `.sec1` is in short
  reach.

megados.inc (`.mega`, cold: per DOS trip):
* **D1. `mega_dosparkf .sv`** (est. -20 `.mega`): read `mega_dsave` by `cs
  lodsw` with the table's rows reordered {at, from, bytes} and store each
  copy record by `stosw` (DI steps itself; `add di, MPK_CPYSZ` and `add si,
  6` go); the first row's `[mega_ldtend]` add as `add ax, bp / xor bp, bp`
  with BP = `[mega_ldtend]` before the loop (BP is free there). DF = 0 is
  the loop's own (`mx_lcopy`'s `cld`, `mega_dmapb`'s before it).
* **D2. `mega_dosclaimf .xtry`** (-3): keep the candidate in CX (`xchg ax,
  cx` once; `.alloc` takes CX and keeps it): `cmp cx, 16 / cmc / jnc .x /
  call .alloc / jnc .xgot / sub cx, 16 / jmp .xtry`.
* **D3.** `mega_dosclaimf`'s first `xor ax, ax` (before `mx_packupf`): dead
  if `mx_packupf` takes nothing in AX - NOT CHECKED (mega-e's routine).
* **D4.** `mega_pkgok` (`.cold`): `stc / SKIPAL1 / .yes: clc` for `stc / jmp
  short .x / .yes: clc` (-1 `.cold`; AL is popped after). msp3 refused the
  `db` form; `SKIPAL1` is a macro `os88ovlchk` accepts (mega.inc uses it in
  `.cold`-adjacent code: check it is accepted IN `.cold`).
* **D5.** `mega_hdesc` (vsp1 DEFERRED 1): every form tried is 18 or 18; a
  base in DX:BX is 16 + 2 `xchg`. Zero. `mega_dlines` as shifts is 9
  against 9. Zero.
* **D6.** `mega_wrprobe` (`.boot3`, boot-once): `.mv`'s two `lea / or bl /
  jz` pairs (msp3 DEFERRED 6, est. -6), not looked at further.

megainit.inc (the init tail: boot-once bytes under the scratch, so NOT RAM -
they are disk bytes, and room for boot-once code other agents could move in):
* **T1.** `mega_pmtail`'s four IVT stores (28 bytes) as `mov si, mega_old08
  / mov di, 0x08*4 / movsw x4` with the `cld` moved up (est. -18 tail).
* The tail has 6 free bytes at the base; every tail byte saved is a byte
  another agent's boot-once `.mega` code can move into (CROSS-FILE).

SEG_CALL32, beyond IN HAND:
* **S1.** Fill the 224 unrouted gates by an overlapping `rep movsd` off the
  first (+13 bytes, about -9k clocks a call on a 386): bytes FOR speed, so
  not this pass's; WANTS THE OWNER if wanted.
* **S2.** `.ret` and `.exc` passing their values to mega_c32_done16 in
  registers with CF telling which (est. -2): not worth the coupling.
* **S3.** The busy test with MXT in GS (-1): writes GS before the test
  passes; left.
* **S4.** Merge stub generation into the gate loop (est. -10): no free
  register for `.unh`'s address; not built.

## REFUSED

* `pushad`/`popad` in os88_hostcall's stub for the four pushes (-6): +18
  clocks a hostcall on a 386 and 16 more bytes of the package's stack.
* `push imm / pop sreg` on the hostcall and IRQ paths (-1 each): +3 clocks
  each (vsp1's refusal stands); taken only in mega_c32_done16 (per call).
* A shared 32-bit -> 16-bit exit for the hostcall and the IRQ (`call` /
  `ret` and `jmp bx`, est. -10): +35 clocks on both hot paths.
* `a32 stosd` / `a32 movsb` in the 16-bit setup: a string instruction with
  an address-size prefix (early 80386 steppings).
* Skipping the stubs' and IDT's rebuild when "already built": the scratch is
  the package's memory and the kernel cannot know it is intact.
* Reading DS..GS from SS in `.back` instead of the `mc3_ds32` cell (-4): the
  base forces `cs32 + 8`, whatever SS is.
* Closing the busy test-and-set race (DEFECTS 1) inside the rewrite: +6
  bytes, or a refusal-precedence change.

## READ / NOT READ

Read closely, every line: `mega.inc` base 15274-15971 (all of it);
`megados.inc` 1-2279; `megapark.inc`; `megares.inc`; `megainit.inc`.
Callees read for their contracts: `mega_ldt_alloc2`, `mega_segown`,
`mega_slotof`, `mega_selbase`, `mx_rel`, `mx_inblk`, `mx_kblin`,
`mega_xdescf`, `mx_lcopy`, `mega_segf`'s dispatch.
NOT read: `mx_packupf` (D3), `mega_irqromc`, `mem_t*` doors, `hbm_dosrun` /
`hbm_xres` (the park's and the resume's callers in hiber.inc), `kd_unpark`.
No idea above has been built except IN HAND 1. megainit.inc was read for
shape only from `mega_xlat` down (no candidates written for `mega_hiboot`,
`mega_hiclaims`, `mega_modhi` beyond what two earlier passes left).

## WANTS THE OWNER

* S1 above (bytes for speed), if SEG_CALL32's per-call setup matters.
* Pass 2's question, still open (msp3/megados.md): `mega_parkcap` is already
  MEGADIAG-only at this base, so it is closed.

## WANTS AN ABI BREAK

None. (`SEG_CALL32` rebuilding its IDT and stubs on every call is the
contract's; a "built once" flag in the record would be an ABI change.)

## CROSS-FILE

* **mega-e** (`mega.inc` 9227-9249): once IN HAND 1 lands, the
  `mega_c32_esp` .. `mega_c32_hcargs` equates are unused (only `mega_c32`
  and `mega_npe` are read, by `mc3_*`'s guard); `mega_npe equ mega_c32 + 88`
  could be `+ 68`, which changes no size today (`MEGA_MXT_SIZE` rounds to 64
  either way).
* **SPEC.md 141.2** says the scratch holds stubs at `+0x800..+0x8FF` and
  os88_hostcall at `+0x900..+0x97F`; the base already put every stub at
  `+0x900` up to `+0xC2F`, and IN HAND 1 uses `+0x900..+0xA6B`. The sentence
  is corrected with the commit.
* **Whoever holds boot-once `.mega` code**: the init tail's free room
  (6 bytes now, 24 with T1).

## ROWS TO RUN (named, not run)

For IN HAND 1: `doomsound`, `duke3dsound`, `voxelcop` (QEMU, a 486),
`voxelcop-unit`, `doomfloat`; on 86Box `386sx-doom` and a 486 profile
(`486-vlb`) with DOOM or VoxelCopter started, played a few seconds and
closed (CLAUDE.md's 386+ rule: QEMU accepts code a real 386 faults on);
`megainst`, `megaown` (the LDT pair and its end). Knob builds: `MEGADIAG=1`,
`MEGATRAP=1`, and `BOOTMARK x MEGADIAG` (the blob is untouched).

## DEFECTS FOUND (none fixed yet)

1. **SEG_CALL32's busy test and its set are not atomic** (base and rewrite):
   two tasks that both pass the test before either sets the byte share the
   cells. Needs two 32-bit packages stepping at once, which the busy refusal
   (AX = 5) already makes unusable. Fix: `mov al, 1 / xchg al, [busy]` with
   the record validated first (a refusal-precedence change) or cleared on
   the record's refusal (+6).
2. **`mega_c32_busy` is cleared only by mega_c32_done16**: a package closed
   or faulted inside a `host_cb` leaves it set, and every later SEG_CALL32
   answers 5 until a restart. Not fixed (needs the instance-end path, which
   is not mine).
3. **FS and GS are not task state** (the scheduler saves neither), and the
   base's setup holds FS and GS across a preemptible stretch; the rewrite
   holds `[sch_lock]` from the record's validation on.
4. megapark.inc's `cmp ax, mega_hbwake / je .cells` accepts a wake nothing
   writes (P2).
