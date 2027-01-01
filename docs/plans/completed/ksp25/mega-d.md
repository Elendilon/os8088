# ksp25 agent "mega-d" - kern_mega's native floppy

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: `harn.py`, the base's bytes
against the tip's under one scripted 765 / 8237 / 8259 / CMOS, every port access
in order: `mega_fd13` with its transfer 400 cases 0 differ, `mega_fdjudge` 300
0 differ, `mega_fdrprobe` 300 with 3 that differ - all three a controller that
goes silent mid-answer, where unicorn hands BOTH kernels CF = 0 after a `cmp` of
00h with C0h; on a CPU CF is 1 there (AL AND C0h is under C0h whenever it is not
C0h) and both take the same exit. The knobs MEGA_DIAG, MEGA_TRAPLOG, MEGA_FDMASK,
MEGA_E9, NO_KBDWD and the DIAG pairs assemble. Gates: `make mega`, `make`,
stkbalance 0, ovlchk, checkdocs.

kern_mega: `.text` -30, `.mega` -88, **all sections -118**; the other kernels
byte-identical. megaseg's overhead falls to 3,357 on this branch.

Kernel size pass 25 (`BRIEF.md` beside this file). A KERN_MEGA agent.

- **Range:** `kernel/mega.inc` lines 6995-9023 at the base `f04724c0a`: the
  banner "THE FLOPPY, NATIVELY" to the line above "M3: MEMORY ABOVE 1MB".
  That is `mega_fdisr`, `mega_fd13`, `mega_fdjudge`, `mega_fdgo`, `mega_fdlj`,
  `mega_fdirq`, the 765's byte level in `.mega` (`mm_fd*`) and `.text`
  (`mega_fd*`), `mega_fdseek`, `mega_selbase`, the floppy's cells in `.text`,
  and MEGADIAG=1's strip, sampler and capture code (knob-only, not a target).
- **Branch:** `ksp25-mega-d`.
- Nothing in the range changed between `309fbc47` and the base
  (`rdiff-mega.txt`: every `mega_fd*` row is `same`), so the range is as
  msp3's `pmfd` and `xmega` left it.
- All of `mega.inc` is inside `%ifdef KERN_MEGA`: **kern_big, kern_emu and
  kern_small cannot move** and did not.

**THIS IS THE CHECKPOINT FORM OF THE NOTE** (the coordinator's CHECKPOINT.md).
The code edits below are IN HAND, not committed when this was written; the
closing commit rewrites TAKEN with gated figures.

## BASE AND TIP

Assembled, `tools/os88rdiff.py kernel f04724c0a . -D KERN_BIG -D KERN_MEGA
--build build/megak` and a private `nasm` of the tree (the in-hand edits):

| kern_mega | base | in hand | delta |
|---|---:|---:|---:|
| `.mega` (`MEGA_SIZE`, os88megaseg's / rdiff's figure) | 24,656 | 24,562 | **-94** |
| `.text` | 45,328 | 45,298 | **-30** (-31, and one parity pad) |
| `.bss` / `.cold` / `.lowbss` / `.vgabuf` | 5,240 / 50,162 / 5,600 / 336 | same | 0 |
| **all sections** | | | **-124** |

kern_big / kern_emu / kern_small: 0.

## IN HAND (in the tree, assembles, NOT yet gated or committed)

The whole diff is saved at `/home/user/ksp25/handoff/mega-d-wip.patch`
(against `f04724c0a`, `kernel/mega.inc` only). State: **assembles** for
kern_mega and the listing has been read end to end once; the four knob
assemblies, `make mega`, `make`, stkbalance and the unicorn differential
harness (`/home/user/ksp25/scratch/mega-d/harn.py`, being written when the
checkpoint came: base bytes against tip bytes under one scripted 765, every
port access compared in order) are **still to run**.

What it contains, item by item (bytes are `.mega` unless `.text` is said):

1. **`mega_fd13`'s head** (-12 with item 2's count):
   - `shr ah,1 / dec ah / jnz / sbb ah,ah` on AH itself (no copy in DH), and
     `mov [mega_fdn], ax` stores the count and the write flag as ONE word
     (`mega_fdwr` now follows `mega_fdn`).
   - The count's range test is `dec ax / cmp al, 72 / jae .no` (0 borrows to
     FFh). The store happens before the test: a refused count is stored and
     never read (the readers are `mega_fdgo` and MEGADIAG's NMI readout under
     `[mega_fdbusy]`).
2. **The 8237's count in BX** (`sbb bl,bl / mov bh,al / rcl bh,1`: BX =
   512N - 1 while CF = 1 from the range test) replaces the `mov ch,[mega_fdn]
   / xor cl,cl / shl cx,1 / dec cx` at the page test. BL = FFh is then
   borrowed by `mega_fdgo`'s first store (`mov [es:bp+0], bl` for `mov byte
   [es:bp+0], 0xFF`, -1): `mega_selbase`, the probe and `mega_fdmskon` keep BX.
3. **DI = the drive** by `mov al,dl / cbw / xchg ax,di` (-1); **HD US** by
   `mov ax,dx / aad 4` (-3; AAD with a base is a 286's, and this is `.mega`).
4. **The CMOS nibble** by `aam 16` (-1) and `dec ax` for `dec al` (-1).
5. **BP and ES both from `MEGA_BDA`**: `mov bp, MEGA_BDA / mov es, bp` (-1).
6. **The reset probe written into `mega_fd13`** (its one `.mega` caller):
   -4 (call + ret), and its loop counts in CX (`mov cx,3 / loop`, -1).
   MEGADIAG=1's count is `inc byte [mega_fdrst+1]` there.
7. **`mega_fdgo` written into `mega_fd13`** (its one caller; the label stays,
   `tests/megasbgap.py` names `mega_fdgo.ss`): the failure exit is
   `..@mega_fdfall: ... mov byte [mega_fdpend],1 / stc / jmp .done`, the
   success path FALLS into `.done` (no call, no ret: faster), 40:41 is
   written as `[es:bp+1]` before the cleanup, and `.fall` is gone - `jc .r`
   lands on the success path's `ret` with the `jc`'s CF = 1. -4 together.
   `mega_fdjudge` and the MEGAFDMASK pair moved ABOVE `mega_fd13` (no bytes).
8. **The frame's answer**: `and byte [bp+26],0xFE / or [bp+26],ah / mov
   [bp+18],ax` (AH is 0, or 3 write protected: bit 0 is CF, bit 1 is FLAGS'
   always-set bit) for the `or ah,ah / jz / inc` ladder: -4, branch-free.
9. **The three redundant `ss:` prefixes** msp3 kept as parity bytes: -3 (the
   range's total is even without them, see PARITY).
10. **`mega_fdjudge`**: `add word [mega_fdfail], 0x20` - the eighth strike
    carries into `[mega_fdoff]`, which now FOLLOWS `mega_fdfail` - for `add
    byte / jnc / inc byte`: -6. The gate in `mega_fd13` is `cmp word
    [mega_fdoff], 0x0100` (`mega_fdx` follows `mega_fdoff`): +1. A MEGA_E9
    build keeps the byte form (it prints on the eighth).
11. **`mega_fdgo`'s head**: `lea bx,[di+1]` for the drive's bit (now BL; BH
    holds the old 40:3F for `test bh,bl` instead of `pushf`/`popf`), `imul
    ax,di,0x11 / inc ax`, the 3F byte accumulated in AL, `or ax,di`; no `mov
    cx,di` - the drive is DI throughout. -5, and 9 clocks faster by the 286
    tables (81 -> 72).
12. **The spin-up's ticks** by `mov al,9 / mul byte [dsk_dpt+10]`, deadline in
    AX: -2. **The settle** by `mov al,66 / mul byte [dsk_dpt+9]`: -1.
13. **SPECIFY's two table bytes by `lodsb`** (`mov si, dsk_dpt`): -1.
14. **The 8237's address, the count's N, the opcode's write flag and the
    command's five bytes as ONE `lodsb` run** of SI: the cells are laid out
    `mega_fdlin(3) mega_fdn mega_fdwr mega_fdhu mega_fdc mega_fdh mega_fds 2`.
    -2 (address) -2 (`[mega_fdn]`) -2 (`[mega_fdwr]`) -3 (`mov si, mega_fdhu`)
    and `dec ax` for `dec al` at the count (-1).
15. **The result phase**: `call mm_fdsense.r2` reads ST0/ST1 into AL/AH (the
    tail of `mm_fdsense`), `xchg ax,bx`, then five bytes are read and dropped
    (`mov cl,5 / call mm_fdin / loop`); the answer is `mov al,[mega_fdn] /
    cbw`. -7 of code, and **`mega_fdres` (7 bytes of `.text`) is MEGA_E9's
    only** now (3 bytes there: ST0 ST1 ST2, what its line and toast print).
16. **`mega_fdirq`**: a deadline (`add dx,38`, `cmp [ticks],dx / js .l`) as the
    spin-up has, falling into `mega_fdlj`; and it **no longer clears the IRQ6
    flag** - `mm_fdcmd` clears it ahead of every command that ends in an
    interrupt, and `mega_fd13`'s exit clears it with the write bit in one
    `and word [es:bp-2], 0x7F7F`. 29 -> 20, +1 at the exit.
17. **`mm_fdin`'s time-out is `mm_fdout`'s** (`jne mm_fdout.t`: `cmp byte
    [mega_fdbusy],1 / jnb mega_fdlj / ret` answers CF = 1 outside
    `mega_fdgo` for both): -10.
18. **`mm_fdois`** (6 bytes, falls into `mm_fdsense`): the last byte of a
    command that ends in an interrupt, the interrupt, SENSE. RECALIBRATE and
    SEEK each call it for three calls: -6. `MEGA_FDOIS` writes the three out
    under MEGA_E9, with its step marks. The deepest stack is unchanged (10
    bytes below `mega_fdgo`'s head: seek -> ois -> fdout -> CX, AX).
19. **`mega_fdseek`**: the cylinder in BH, `and al,0xC0 / xor ah,bh / neg ax`
    (-2, with item 18: 31 -> 23).
20. **`.text`: the real-mode probe written by hand** instead of from the
    two-copy macro (`MEGA_FDIO` and the `mm_fdtmo` family are gone):
    `mega_fdsense` and `mega_fdout` had one caller each there (the probe's
    loop) and are written into it; `mega_fdsin` (SENSE to the data port,
    falling into `mega_fdin`) serves both places that write SENSE; `.text`'s
    `mega_fdin` starts `dec dx` (every call follows a write to or a read
    from the data port). 106 -> 82 bytes of `.text`: **-24**. Same ports,
    same values, same order; the not-reset path is instruction for
    instruction the base's.
21. **The cells' order** (`.text`): `mega_fdfail mega_fdoff mega_fdx
    mega_fdms mega_fdlin(3) mega_fdn mega_fdwr mega_fdhu mega_fdc mega_fdh
    mega_fds 2 mega_fdpend`, then `mega_rmask mega_vsw mega_fdsp` and ONE
    PARITY PAD (`.text` is 31 shorter; the pad keeps `mega_lincopy`,
    `wm_pkgcall`, `ui_task` at an even shift). Every word the code moves
    (`[mega_fdoff]`, `[mega_fdn]`, `[mega_fdhu]`, `[mega_fdh]`, `[mega_fdsp]`,
    and `mega_rmask`/`mega_vsw`, which were odd) is on an EVEN address now;
    `mega_fdlin` and `mega_fdfail`'s word are odd (the best of the two
    layouts: one hot word odd instead of three).

### PARITY (in hand)

`.mega`: -94, even, so `mega_selbase` and everything after it (`mx_copy`
1FD3 -> 1F75) are at an even shift, and the pad at line 9267 (mega-e's) is
still right. Inside the range every unchanged or lightly changed entry is at
an even shift: `mm_fdcmd`/`mm_fdout` -42, `mm_fdin` -42, `mm_fdsense` -46,
`mega_fdseek` -86, `mega_fdirq` -40, `mega_fdjudge` -246 (it moved above
`mega_fd13`, whose own shift is +16). `.text`: -30 from `mega_xdescf` on.

### Still to prove before the commit

- the unicorn harness (`harn.py`: `mega_fd13` with the transfer, ~55% good
  scenarios and the rest time-outs, a missing IRQ, recalibrate/seek/ST0
  failures, write protect, a short result; plus `--probe` for `.text`'s
  `mega_fdrprobe` and `--judge`), and a planted break to see it go red;
- `-DKERN_KNOB` with `-DMEGA_DIAG`, `-DMEGA_TRAPLOG`, `-DMEGA_FDMASK`, and
  the pairs (`/home/user/ksp25/scratch/mega-d/asm.sh k -DKERN_KNOB ...`);
- `nice make -j1 mega`, `nice make -j1`, `tools/stkbalance.py` base against
  tip (the transfer's `pop bp` is now under the `mega_fdgo` label, its `push`
  under `mega_fd13`), `checkdocs`.

## IDEAS (everything priced or noticed and not in hand)

Estimates are labelled est.; all kern_mega `.mega` unless said.

1. **`mega_fdjudge` at its one call** (`mega_svc_back`, mega.inc ~3846,
   mega-b's lines): `cmp byte [mega_fdpend],0 / je / call` and the routine's
   `ret`: est. -4. CROSS-FILE.
2. **`shr byte [bp+20],1 / jc .out`** in `mega_fdjudge` for `test byte
   [bp+20],1 / jnz`: -1. Needs: nothing after the call in `mega_svc_back`
   reads the BIOS's FLAGS at +20 again (`mega_replay`, the `sch_rhook` arm -
   not read by me). Cold.
3. **`.uncal`'s `mov byte [es:bp+di+0x54], 0xFF`** as `mov [es:bp+di+0x54],
   al` (AL = NOT the drive's bit, FEh/FDh: never 80h + a real cylinder): -1.
   Every exit overwrites it (`.cal` stores, `..@mega_fdfall` writes FFh), so
   only the BDA byte DURING the recalibrate differs. Not taken: a transient
   BDA value the base never shows.
4. **40:41 written before the fall-back test** - moot now (item 7 writes it
   on the success path through BP).
5. **`mega_fdlj` and `..@mega_fdfall` at the end, before `.done`**, with a
   3-byte hub where the block is now: est. -1, but `mega_fdirq` then needs a
   `jmp short mega_fdlj` (+2). Net +1 unless `mega_fdirq` moves too. Not
   worth it as priced.
6. **The byte level without `push cx`/`pop cx`** (-5) if `mega_fdgo`'s three
   `loop`s count in BX (`dec bx / jnz`, +3) and the result's ST0/ST1 park in
   SI (+1..2) and `[mega_fdfail]` is cleared from BL: est. -1..-3, faster per
   byte (-8 clocks). A real restructure; needs the harness.
7. **`mov cx, 5` as `mov cl, 5`** at `.cmd`: -1 if CH = 0 is guaranteed
   there. It is not (CH is the change-line byte when the seek is skipped).
   Would need the change line somewhere else (SI is the SPECIFY run's).
8. **`mega_selbase`** (35 bytes, ~40 callers in four agents' ranges, under
   the lincopy family): `push MEGA_SEL_WIN / jz / pop bx / push
   MEGA_SEL_LDTD / pop es` is -1 and slower (a `pop es` is 20 clocks in
   protected mode against `mov es, bx`'s 17, plus a push/pop). Refused on
   speed; no other form found. Its contract (BX, ES, CX kept, DH = 0, CF = 0)
   is relied on by name at several sites.
9. **`mega_fdisr`'s tail** `pop ds / pop ax / iret` exists at `.mega` 0784h
   too: a `jmp short` there is -1 and a taken jump in an ISR. Refused.
10. **The DMA count's high byte stored by `mov [mega_fdlin+2], dx`** (DH =
    BH) and read by `lodsb`: -3 `.mega`, +1 `.text` (a cell). Superseded by
    in-hand item 14's `[mega_fdn]` in the run (-2 with no cell).
11. **`imul ax, di, 0x11`** could go back to `mov al,0x11 / mul` only with CL
    = the drive again (+2 for `mov cx,di`); kept: the head is 9 clocks
    faster as it stands.
12. **`.text`: a shared poll routine** for `mega_fdin` and the probe loop's
    inline poll (the compare value in AH): -2, and +1 call/ret on the 286's
    reset path for every reflection. Refused on speed (the reflection is
    hot).
13. **`mm_fdsense`'s two `jc .x` in `.mega`** (-4): inside `mega_fdgo` a
    time-out never returns, so they matter only to the reset probe, where
    dropping them makes a dead controller's probe three time-outs a SENSE
    instead of one (IF = 0). msp3 refused the same for `.text`; same reason.
14. **`mega_fdres` overlay / `mega_fddir`**: `mega_fddir resb 1` (`.bss`,
    mega.inc ~15895, mega-g's lines) is still unread and unwritten: -1
    `.bss`. CROSS-FILE (msp3's, still standing).
15. **MEGADIAG=1's strip, sampler, capture stubs and `mega_fdhex`** (about
    2.9KB, lines ~7850-8970): knob-only, cost the shipped kernel nothing,
    NOT READ for bytes.

## REFUSED

- **`inc byte [mega_fdpend]` for `mov byte [mega_fdpend], 1`** (-1):
  `mega_hibnc` (the bounce for a buffer above 1MB) issues its own `int 13h`
  while the outer fall-back is pending, and a nested fall-back would make it
  2; `mega_fdjudge`'s `dec` then leaves it pending for an unrelated service.
- **Not setting 40:3F bit 7** at all - see WANTS THE OWNER.
- **`[dsk_dpt+3]` as N, one 8-byte command run, SPECIFY as a three-byte
  run**: msp3's refusals stand (N = 2 is the transfer's fact; the `and al,
  0xFE` breaks the SPECIFY run; copying EOT/GPL/DTL costs more than the
  second loop).
- **Reading the change line after SPECIFY** (to free SI earlier): reorders
  port I/O for a byte; the change line went back to CH instead.
- **`dec dx`/no `mov dx` in `.mega`'s `mm_fdin`**: `mega_fdirq` leaves DX
  the deadline. (`.text`'s has it: in hand item 20.)
- **The `pushf`/`popf` round the exit's `and`** (2 bytes): every
  alternative priced is the same size or larger (a second `and`, AH as the
  failure flag, `jcxz` with a forced CX).
- **A two-byte table for 01h/12h**, **`mega_fdms` beside `mega_fdc`** (the
  run's order forbids it), **the physical cylinder precomputed in
  `mega_fd13`** (same bytes), **`mega_fdcnt` as a stored word** (msp3
  removed it; still a wash).

## READ / NOT READ

- **Read closely, with every caller**: `mega_fdisr`, `mega_fd13`,
  `mega_fdjudge` (and its call in `mega_svc_back`), `mega_fdgo`, `mega_fdlj`,
  `mega_fdirq`, `MEGA_FDIO` both copies (`fdout`, `fdin`, `fdsense`,
  `fdrprobe`), `mm_fdcmd`, `mega_fdseek`, `mega_selbase` (body; its ~40
  callers only for the contract), the cells, `mega_svc`'s `.refl` arm,
  `mega_r286`'s probe call, `mega_hibnc`'s loop, `mega_nmi`'s readout,
  disk.inc's `[mega_fdx]` bracket and `[mega_fdoff]` test, megados.inc 1756,
  `tests/megafdnat.py`, `tests/megasbgap.py`'s head.
- **Read for assembly only** (knob code that my edits touch): the MEGA_E9
  and MEGA_DIAG arms inside the routines above.
- **NOT READ for bytes**: `mega_fdmskon`/`mega_fdmskoff` (MEGAFDMASK=1),
  `mega_fdgini` .. `mega_fdgdraw`, `mega_fdmkf`, `mega_fdson`/`mega_fdsoff`,
  `mega_fd5sh`, `mega_fdksh`, `mega_fd5ln`, `mega_fdpm`, `mega_fdsamp`,
  `mega_fdhex`, `mega_fdvon`/`mega_fdvoff`, `mega_fdhfont` and their data -
  all MEGADIAG=1 only.

## WANTS THE OWNER

1. **The native path's mirror of the BIOS's write flag (40:3F bit 7)**:
   setting it at the transfer's start and clearing it at the end is about
   **-10 bytes** of `.mega` (`mov ah,[mega_fdwr] / and ah,0x80` and the exit's
   `and` back to a byte). The BIOS sets or clears the bit itself at the start
   of each of its own transfers, so only something that reads the BDA between
   calls would see it stale. A visible BDA difference: not built.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

- **mega-b** (`mega_svc_back`, ~3846): write `mega_fdjudge` in at its one
  call: est. -4 `.mega` (IDEAS 1). `mega_fdjudge` keeps every register and
  reads `[bp+20]` bit 0; with in-hand item 10 it is `dec byte [mega_fdpend]
  / test byte [bp+20],1 / jnz / add word [mega_fdfail],0x20`.
- **mega-g** (`.bss`, ~15895): `mega_fddir resb 1` is dead: -1 `.bss` (and
  631 labels move by one: weigh the parity).
- **mega-e** (line 9267): the PARITY PAD before `mx_maxrun` stays right
  while this range's `.mega` delta is even (-94).
- **tests** (nobody's): `tests/megasbgap.py`'s head and `tests/suite.py`
  ~25333 give the RED recipe `OS88_MEGA_POKE='mega_fdgo.ss+0xD=9090'`. At the
  base the `je .placed` it means is at **`.ss+8`** (and `+0xD` is the middle
  of the `mov`), and it is `.ss+8` at this tip too. See DEFECTS FOUND.
- **docs**: `docs/plans/KERN-MEGA-PLAN.md` 14.125 / 14.156 name `mega_fdtk`,
  `mega_fdms_wait` and `mega_fdgo` as routines; `mega_fdgo` is a label inside
  `mega_fd13` after this pass. Plan text stays as written.

## ROWS TO RUN (named, not run)

- **`megafdnat`** (86Box, `vm/286-mega`): the whole native path and the 286
  reset path with `.text`'s rewritten `mega_fdrprobe`; green, and **red with
  `--break`** (its 12-byte patch at `mm_fdout` still fits: `mm_fdout` is 30
  bytes and `.t`, which `mm_fdin` now shares, is at +15h).
- **`megacurdisk`** (`[mega_fdoff]` poked to 1: the new word gate),
  **`megasbgap`** (the seek-skip and the look-ahead ring: timing of a track
  a call), **`megaxmove`**, **`mega-uilayer`**, **`megahuge`**,
  **`megavidbig`**, **`megainst`** (every Bochs boot of `mega.img` reads
  through `mega_fd13`), **`megaflt`**, **`megatree`** (host), **`hdbounce`**
  (breakpoints on `mega_fd13`).
- **86Box `box-*` floppy rows on kern_mega**, `286-525` above all: a 360KB
  disk in a 1.2MB drive is the only case through the CMOS nibble (`aam 16`)
  and the 300 kbps double step; a **386/486 profile** (`386sx-doom`,
  `486-vlb`) for `aad 4` / `aam 16` / `imul r,r,imm8` on a non-286.
- A **write-protected disk** and an **empty drive** are still a field
  machine's: nothing here forces ST1 NW or a missing IRQ6 (the harness does).

## DEFECTS FOUND

1. **`tests/megasbgap.py` / `tests/suite.py`: the documented RED poke is
   stale at the base** (`mega_fdgo.ss+0xD=9090` lands inside `mov
   [es:bp+di+0x54], al`; the `je .placed` is at `.ss+8`). A docstring, not a
   check; NOT fixed (not this agent's files).
2. **A fall-back's `[mega_fdpend]` can outlive its call** (base behaviour,
   not changed): when the outer native transfer falls back with ES above 1MB,
   `mega_hibnc` bounces it through its own `int 13h` calls; if those go
   natively and succeed, nothing judges the outer fall-back and
   `[mega_fdpend]` stays 1 until the next reflected SERVICE of any kind,
   whose CF then counts as the BIOS's verdict. At most one spurious strike,
   cleared by the next native success; it cannot switch the path off by
   itself. Found by reading; not fixed (the fix is in `mega_svc`'s `.fdone`,
   mega-b's lines: clear it there).
