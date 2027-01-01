# ksp25 mega-b: the package call, the reflection, the #GP fixups, the API stubs

## LANDED (by the landing agent; this section wins over what follows)

Batch 1 (`.cold`) is committed: `t_pc.py` and `t_cold.py` are the proof the
note gives; os88ovlchk and stkbalance accept `mega_pcout_n`'s `retf 10`. Gates:
`make`, `make mega`, stkbalance 0, ovlchk, checkdocs.

kern_mega: `.cold` **-46**; the other kernels byte-identical.

**Batch 2 (the reflection, R1-R16) is LANDED too** (the harness agent, in a
commit of its own): all sixteen rows of the table below, R1-R9 as the draft
had them and R10-R16 written from the table. Five things more:

* `mega_svc_lo`'s two `int 3`s fall into ONE `hlt` loop (`jnc .rsvc`): the
  drop's address stays its own (`.rdown`, `tests/megarmb286.py`) (`.text` -2);
* `mega_dsimg`'s `ss:` parity byte went with the odd byte (IDEA 31, `.text` -1);
* `mega_cs2ds`'s `clc` (IDEA 19, `.mega` -1), `mega_gpw`'s opcode test without
  CL (IDEA 8, `.mega` -3), and the PARITY PAD in front of `mega_gpfix`
  (`.mega` -1): an even shift from `mega_gpfix` on without it.

| kern_mega | `.text` | `.mega` | all sections | `MEGA_RESIDENT` |
|---|---:|---:|---:|---:|
| | **-54** | **-48** | **-102** | 60,928 -> 60,416 |

No other kernel moves. No hot routine of `mega-e`'s list is at an odd shift
(`mega_cs2ds`, the fault path's, is).

Proof: `fix-harness/t_megasvc.py` runs both kernels' `mega_svc` in PROTECTED
MODE under unicorn - a GDT and an LDT as `mega_enter` builds them, the caller
on LOW_SEG, on a stack of its own with one lent and with none, and on the lent
one; down by CR0 (a 386) or by the RESET (a 286: every register thrown away, in
at 40:67, the 8259 re-initialised behind its back or not, the 765 owing its
four SENSEs or not); a BIOS that answers with other registers, flags, ES, DS,
ticks and caught IRQs. 12,000 reflections, 0 differ: the registers, IF, SS:SP
and IVT the BIOS is entered with, every OUT in order, every routine called out
to, and the registers, FLAGS, stack and kernel words the caller gets. Fourteen
planted breaks go red. It found the draft's one hole while it was being
applied: the front half without its reordered pushes (#GP). Not in it: the
knob arms (`MEGADIAG`, `PICLOSE`, the `MEGATRAP` log: each assembled, and the
two that read AL after the patches reload it), and IDEAS 8, 19 and 31, which
are by reading. **R10 on a 286**: `megarmb286` green on 86Box's 286-victory.

286 clocks, by the manual's table, `mega_svc` to its `iret`, a BIOS of none:
LOW_SEG service 3,900 -> 3,824 (286), 3,697 -> 3,634 (386); IRQ 3,898 -> 3,825
and 3,289 -> 3,231; a lent stack -36 to -62. One way is slower: a software int
on a program's own stack with none lent, +38 clocks, which is the fault that
closes the program.

Kernel size pass 25 (`BRIEF.md`), KERN_MEGA agent `mega-b`. Range:
`kernel/mega.inc` lines 3062-5562 at the base `f04724c0a` - `mega_pcin_*` /
`mega_pcout_*`, `mega_fkivt`, `mega_svc` / `mega_svc_fb` / `mega_svc_lo` /
`mega_up` / `mega_svc_back` / `mega_rfclk` / `mega_r286`, the aim and slide
helpers (`mega_slidec` .. `mega_oddsegc`), `mega_gpfix`, `mega_gpw`,
`mega_cs2ds`, `mega_null0`, `mega_db`, `mega_ivt_sync`, the trampoline,
`mega_strfix`, `mega_dsimg` / `mega_csdata`, `mega_p2d`, `mega_s2segc`, the
API cells' stubs, `mega_bhex*`. Branch `ksp25-mega-b`.

**THIS IS A CHECKPOINT NOTE**, written at the coordinator's instruction
before the work was finished, so that another agent can take the range over
cold. The sections below say what is committed, what is in the tree and not
committed, and - the long part - every idea priced or noticed.

Nothing in the range changed between `309fbc47` and the base
(`rdiff-mega.txt`: every routine here `same`), so everything below came
from reading.

## How the figures were taken

`/home/user/ksp25/scratch/mega-b/lst.sh <tree> <tag>` assembles kern_mega
(`-DKERN_BIG -DKERN_MEGA`, includes from `build/megak/`) into the scratch
directory with a listing and a map; `tools/os88rdiff.py --lst base.lst
tip.lst` and `/home/user/ksp25/bin/secs.py mega --diff
/home/user/ksp25/base/secs.json` read the delta. Every figure marked
ASSEMBLED came off one of those; every figure marked est. is a count of
encodings by hand.

Equivalence harnesses (unicorn, 16-bit, the base kernel's own bytes against
the tip's, each with planted breaks that go red):
`/home/user/ksp25/scratch/mega-b/h/t_pc.py` (the package call) and
`h/t_cold.py` (the `.cold` helpers). `h/uh.py` is the loader both use.

## TAKEN (committed)

None yet at this checkpoint. See IN HAND.

## IN HAND (in the tree, NOT committed; saved as `/home/user/ksp25/handoff/mega-b-wip.patch`)

The patch is `git diff` of `kernel/mega.inc` at the checkpoint. It holds two
batches in different states.

### Batch 1 - `.cold`, ASSEMBLED -46, proved, ready to gate and commit

| item | routine | bytes (`.cold`, ASSEMBLED) | what |
|---|---|---:|---|
| 1 | `mega_pcout_n` | 39 -> 20 (**-19**) | the five frame words are what is ABOVE the far return, so `retf 10` drops them; it used to move BP, IP and CS up over them. About 85 -> 58 clocks a package return (286, protected mode) |
| 2 | `mega_pcin_n` | 61 -> 53 (**-8**) | the return's CS and IP are PUSHED again under the frame (two `push word [bp+n]`) instead of three placeholders and four moves; BP rides in frame +0's slot until the previous catch is known (`xchg`). The frame is whole BEFORE `[mega_pcj]` names it, as before. About 90 -> 80 clocks a package call. The frame layout `mega_fkill` reads is unchanged |
| 3 | `mega_slidec` | 60 -> 58 (-2) | pushes DX, DI under BX, CX and ends `pop cx / pop bx / jmp short mega_backf.t` (that routine's own `pop di / pop dx / popf / retf`) |
| 4 | `mega_hzmap` | 73 -> 66 (-7) | the straddler's arm is `mov si, mega_hzsm / xor ax, ax` falling into `.lin` (X 0 on from the seam's base, the same sum) instead of two loads and a jump; `.pool` is `dec bx / cmp ax, bx` (X + 1 < cut is X < cut - 1) |
| 5 | `mega_hzslide`, `mega_hzbump` | 35 -> 32, 19 -> 16 (-6) | both end in `mega_hzbkaim.t` (`call mega_hzaim / pop di / ret`); hzslide pops SI first |
| 6 | `mega_gdtaim` | 29 -> 28 (-1) | the limit word is `or word [es:di], -1 / scasw` (was push ax / mov ax, FFFFh / stosw / pop ax). The exit flags are still `sub di, 8`'s |
| 7 | `mega_oddsegc` | 29 -> 27 (-2) | `.odd` does `popf` first and jumps into `mega_sldsegf.k` (`COLDCALL mega_kaimf / pop di / retf`); `mega_sldsegf` was moved beside it (its own bytes unchanged) |
| 8 | `mega_s2segc` | 61 -> 60 (-1) | `xchg bx, ax` for `mov bx, ax`; and `.high` (a base above 1MB) sits behind the `retf`, so a base below 1MB - both of every reflection's calls - takes no jump: about -8 clocks a call, net of the xchg's +1 |

Proof: `h/t_pc.py 4000` - 4,000 random states each for `mega_pcin_n` and
`mega_pcout_n`: every register, FLAGS, SP, the 48 bytes above the final SP
and the catch cells identical; four planted breaks each seen in 38-40 of 40
runs. `h/t_cold.py 1500` - 1,500 random states each for `mega_hzmap`,
`mega_hzaim`, `mega_hzslide`, `mega_hzbump`, `mega_hzback`, `mega_hzbkaim`,
`mega_gdtaim`, `mega_slidec`, `mega_backf`, `mega_bkaimf`, `mega_sldsegf`,
`mega_oddsegc`, `mega_kaimf`, `mega_vbaimf`, `mega_s2segc` (both modes,
`[mega_pm]` 0 and 1; `mega_selbasef` a planted `retf`): registers, FLAGS and
memory identical, **except `mega_hzmap`'s FLAGS on the straddler's path** (5
of 1,500: the old path left `cmp`'s, the new leaves `adc`'s). Its header
says "FLAGS not" kept; its two callers are `mega_hzaim` (whose exit flags
are `mega_gdtaim`'s `sub di, 8` - 0 differences through it) and
`dskw_hzfill` (diskw.inc: `call mega_hzmap / mov [mega_xsrc], ax`, no flag
read). Six planted breaks seen.

`.cold`'s shift at the end of the range is -46, EVEN.

Still to do for batch 1: the gate (`nice make -j1 mega`, `nice make -j1`,
stkbalance base against tip, ovlchk) and the commit. **`retf 10` in `.cold`
has not met `os88ovlchk`'s return-kind rule or stkbalance yet** (the
routine carries `STKBALANCE-NET: -5`).

### Batch 2 - the reflection, HALF APPLIED, does not assemble as the patch stands

Applied in the patch: `mega_svc`'s front half (items R1-R6 below),
`mega_svc_fb`'s flag merge (R7), `mega_svc_lo`'s head (R8, R9) - and
`mega_r286`'s body CUT OUT of its old place (saved as
`/home/user/ksp25/handoff/mega-b-r286.old`) but not yet re-inserted in front
of `mega_svc_lo.rm` (R10), which is why it does not assemble. Not yet
applied: R11-R16. None of batch 2 has a proof beyond the reading recorded
with each item.

| id | routine | est. bytes | the change, and what it rests on |
|---|---|---:|---|
| R1 | `mega_svc` head | 0, faster | `pusha` FIRST, then `mov ax, ss / cmp ax, LOW_SEG / je .low1` (past `.low`'s own `pusha`); the foreign-stack arm does `popa` and goes on as before. Saves `push ax`/`pop ax` (8 clocks) on every reflection at the same size |
| R2 | `mega_svc` foreign-stack arm | `.mega` -1 -7 | `push word LOW_SEG / pop es` for `mov bx, imm / mov es, bx`; `[mega_rsseg]` read ONCE into AX (`cmp bx, ax` / `or ax, ax`). `cli` moved above the read (IF is 0 already: every way in is an interrupt gate, and megados's fabricated frame is on LOW_SEG and never gets here) |
| R3 | `mega_svc` lent-stack copy | `.mega` -9 | the four pushes reordered to AX DS BX ES so the caller's registers come back by `lds ax, [es:bx]` / `les bx, [es:bx+4]`. `mega_svc_fb` is unchanged in code: it spends slots +0 and +2 whatever they are called |
| R4 | `mega_svc` `.none`/`.nest` | `.mega` -4 | one run of four pops: `.none` does `cmp byte [ss:bx+9], 1` (CF = 1 a software int), `.nest`'s `je` arrives CF = 0, and `jc .sfault` after the pops |
| R5 | `mega_svc` vector tests, ES-above-1MB arm | `.mega` -1 -11 | `mov ax, [bp+20]` once, `cmp al, 19h` / `cmp al, 13h`; the segment goes into the frame at `.esok`, AFTER the bounce test, so the bounce needs no `mov ax, [mega_ses] / mov [bp+0], ax`; AH in {2,3} is `mov cl, [bp+19] / shr cl, 1 / dec cl / jnz`. Hot path: same instruction count |
| R6 | `mega_svc`: the real-mode half's patches made in protected mode | `.text` -26, `.mega` +15 (net -11) | `[mega_svc_lo.intop+1]`, `.stiop` and `[mega_capsw]` are written through KDATA in `mega_svc` (`mov al, 0FBh / sub al, ah / ... / and al, 1`): STI for a service, **CLI for an IRQ where it was NOP** (IF is 0 there), capsw 1/0. `mega_svc_lo` loses `mov al, [mega_rv] / mov [.intop+1], al`, the `mov ax, FB01h / cmp / je / mov ax, 9000h` block and its two stores. `[mega_irqr]` is 0 or 1 exactly (`mega_irv`'s `push word 0x100 | n`, `mega_ss`'s `push byte n`). And the ZF of `and al, 1` is still standing at `.imrkeep`'s branch (MOV, PUSH, POP, IN write no flag), so `cmp byte [mega_irqr], 0` there goes (-5, in the figure); a MEGADIAG build re-tests `[mega_capsw]` |
| R6b | `mega_svc`: the IMRs as one word | `.mega` -4 | `in al, A1h / mov ah, al / in al, 21h / mov [mega_imr1], ax`, and `mov ax, [mega_imr1] / or ax, bx / out / mov al, ah / out`. `%if mega_imr2 - mega_imr1 != 1 / %error` pins it (both are declared above the range, so the `%if` can see them) |
| R7 | `mega_svc_fb` | `.mega` -2 | the flag merge as `xor ax, [es:di+14] / and ax, 08D5h / xor [es:di+14], ax` |
| R8 | `mega_svc_lo` head | `.text` -3 | `cmp byte [cpu_tier], CPU_286 / je .r286s`: equal is CF = 0, so the `clc / jmp short .r286s` pair goes. Protected mode, so the tier is 1 or 2 (`CPU_8086` never gets here), and the test is "a 286", never "equal to 386" |
| R9 | `mega_svc_lo` 40:69 | `.text` -2 | `mov [es:0x69], cs`: this is `.text`, whose selector is 0060h = KERNEL_SEG (mega_up's own far jump says so); megados's `.r286c` entry is `.text` too |
| R10 | `mega_r286` | `.text` -3 -1 -8 | (a) the landing as a label of `mega_svc_lo`'s in front of `.rm` (`.r286l`, with `mega_r286 equ mega_svc_lo.r286l` after the routine), falling into `.rm` where it jumped to it; (b) `mov ss, [cs:mega_rss] / mov sp, [cs:mega_rsp] / push cs / pop ds` (no stack use before the stack is ours; still one `t_cswrite` pair); (c) `or bx, [mega_imr1]` once, then `cmp al, bl` and `mov al, bl / out / mov al, bh / out` (`mega_pic_pm` spends AX alone - read). **Runs on neither QEMU nor Bochs: 86Box `286-mega` / `megarmb286`** |
| R11 | `mega_svc_lo` `.rmc` | `.text` -1 -2 | `mov ss, [mega_rss]`; `push cs / pop ds / mov [k_dsel], ds` (real mode, CS = KERNEL_SEG by the far jump or by 40:67). Nothing jumps to `.rmc` (grep) |
| R12 | `mega_svc_lo` `jmp short .go` | `.text` -2 | "the prefetch queue is flushed" - `call mega_capon` and its `ret` already are control transfers after both patches (and with R6 the patches are made a mode switch earlier) |
| R13 | `mega_svc_lo` after the `int` | `.text` -3 | `push cs / pop ds` for `mov ax, KERNEL_SEG / mov ds, ax` (AX is dead: `mega_capoff` is pusha/popa, `mega_up` clobbers AX). `tests/megarmb286.py` reads `mega_svc_lo.rdown`: keep that label |
| R14 | `mega_svc_back` masks | `.mega` -1 | `mov ax, [mega_imr1] / out 21h, al / mov al, ah / out A1h, al` |
| R15 | `mega_svc_back`: `mega_rfclk` in line | `.mega` -4 -5 | one caller: the `call` and `ret` go (about 20 clocks). And inside it the tick count lives in DX on both arms (`adc dx, 0` with no `mov bx, dx`; FASTTICK counts AX down with `xor dx, dx`, no `mov dx, ax`; `.fix` ends `xchg ax, dx`). SPEC.md names `mega_rfclk` twice (117419, 226067) and KERN-MEGA-PLAN three times: keep the name as `.rfclk` + an `equ`, or say so in SPEC.md |
| R16 | `mega_svc_back` tail | `.mega` -2 -2 | (a) `pusha`/`popa` round the `sch_rhook` call are dead: `.out` pops the whole frame and nothing between reads a register (-36 clocks and 16 bytes of stack on that path); (b) the flag merge as R7's XOR form |

Hot-path count for batch 2 (286 clocks, protected mode, a service
reflection on LOW_SEG): R1 -8, R5 -1, R6 about -6 (one compare gone, three
patch stores moved, not added), R6b -3 -3, R14 -3, R15 -20, batch 1's
`mega_s2segc` -8 x 2; the 286's way down also loses `clc` + a taken jump
(R8, about -11) and gains nothing (R9 is 3 clocks against 3). **No item
adds a clock to the reflection and none adds a reflected interrupt.**

## IDEAS (not started; every one priced by hand, est.)

Fault path = `mega_gpfix` / `mega_gpw` / `mega_null0` / `mega_db` /
`mega_strfix`: a fault per use, "slow and right" by their own header, so
COLD. All `.mega` unless marked.

### mega_gpfix
1. **`les si, [bp+24]`** for `mov es, [bp+26] / mov si, [bp+24]` (IP and CS
   are adjacent in the frame): -3 at `.stale`, -3 at `.gpok`, -3 in
   `mega_gpw`'s head, -3 in `mega_strfix`. est. **-12**. LES loads the same
   readable code selector `mov es` did.
2. `.retf` arm: delete `mov [bp+24], cx / mov [bp+26], ax` before the `.up`
   loop and end `jmp .jmp` (which stores both at the NEW BP) instead of
   `jmp .resume`: the loop moves words +0..+28 and touches neither CX nor
   AX. est. **-6**.
3. `[mega_gps]` on the stack: `push ax` at `.gpok`, `cmp di, [bp-2]` twice,
   and the `dw` goes (`.text` -2, `.mega` -4). SP = BP at entry (mega_fault
   jumps in); check the CALL arm's `sub sp, 4` + `.dn` (SP stays under the
   moved frame: BP-6 against BP-4) and that `mega_report` needs no SP = BP
   (read: `mega_fkill` sets SP itself on both unwinds and the screen path
   only reads through BP). est. **-6**.
4. The modrm decoder, `.modrm` .. `.ea` (about 150 bytes): (a) `.base`'s
   ladder as `cmp cl, 4 / jb .b03 / je .rsi / cmp cl, 6 / jb .rdi / je .bpb`
   with ONE BX arm and ONE BP arm and `.idx: cmp cl, 6 / jae .disp`, est.
   -17; (b) `.disp` as `cbw / add si, ax / inc si / inc si / dec ax / js .ea
   / jnz .d16 / mov al, [es:si-1] / cbw / jmp .dadd / .d16: mov ax,
   [es:si-2] / .dadd: add di, ax`, est. -9; (c) mod 0 rm 6 as `mov al, 2 /
   jmp short .disp` (DI is 0 there), est. -5; (d) `cmp al, 0` goes if the
   mod test is `shr al, 6 / jnz`, est. -2. est. **-33** together. PROVE IT
   with unicorn: the fragment is 8086/186 code - run `.ff` .. `.ea` of base
   and tip over all 256 modrm bytes x both prefix flags x displacements and
   compare DI, DX, SI, BH.
5. `.snull`: `and word [bp+30], 0` for the `mov` (-1); its `jmp .resume`
   as a short jump to `.up`'s own `jmp` if in reach (-1). est. -2.
6. `.anone`'s `mov sp, bp` (-2) and `.nottarget`'s `popf` (-1) only matter
   if `mega_report` needs SP = BP, which the reading in 3 says it does not.
   est. -3, LOW CONFIDENCE: leave unless someone re-reads `mega_report`.
7. `jz mega_gpw` at the head is a synthesized 5-byte pair (msp3 DEFERRED,
   -3): needs `mega_gpw`'s entry within 127 bytes. No layout found that
   does not cost a jump elsewhere.

### mega_gpw
8. `mov cl, al / ... / and cl, 6 / jnz` -> `test al, 6 / jnz` (CL is
   reloaded at `.modrm`). est. **-3**.
9. `.moffs` IS `.d2` (`inc di / inc di`, then `.dn`'s F6/F7 test fails for
   A2/A3): delete `.moffs: add di, 2` and the `jmp short .len` above it.
   est. **-5**.
10. `.len`: `mov al, ah / cbw / add di, ax` (AL < 3). est. -1.
11. `[mega_tcs]` on the stack: `push di` at `.tramp` for the store, `cmp bx,
    [bp-2]` in `.cp` (DS is the faulting CS there, SS is not), the `dw` goes
    (`.text` -2, `.mega` -5). The word stays on the stack until `.resume`'s
    `mov sp, bp`; the refusals after it reach `mega_report` 2 bytes deeper
    (see 3). est. **-7**.
12. `.grp` ladder: F6/F7/FE/FF are exactly `(al | 9) == FFh`; C0/C1 and
    A2/A3 and 82/83 pair under `and cl, FEh`. est. -8 (19 compare pairs ->
    about 17 with two mask tests). Check every opcode 40h-FFh with unicorn
    (`.tramp` to `.len`/`.rep3`: which exit, DI, AH).
13. The copy's tail: `lea si, [mega_tramp+si]` then `[si]`/`[si+1]` forms
    (-2); the NOP fill as a do-while (`mov byte [mega_tramp+bx], 90h / inc
    bx / cmp bx, MEGA_TRN / jb`): one NOP may land on `mega_tif`, which is
    rewritten straight after (-2); `.copied`: `mov ax, mega_tramp / xchg ax,
    [bp+24] / add ax, di / mov [mega_tret], ax` (-2), `mov ax, KERNEL_SEG /
    xchg ax, [bp+26] / mov [mega_tret+2], ax` (-2), `xchg dx, [bp+2] / mov
    [mega_tds], dx` (-2); `mega_tif` through AL (`mov al, 90h / test / jz /
    mov al, FBh / mov [mega_tif], al`, -3). est. **-13**.
14. `.pfx` reordered so 2Eh is the LAST test and falls into `.csp` (no `jmp
    short .np`): est. -2. Same in `mega_strfix`'s `.pfx` (F2 last, falling
    into `.rep`): est. -2.
15. The trampoline itself (`.text`): `push imm16 / pop ds` with the
    immediate as `mega_tds` (4 bytes for 5 + the `dw`), and `jmp far
    imm:imm` with its operand as `mega_tret` (5 for 5 + the `dd`'s 4).
    Write the `push`/`pop ds` as `db` so stkbalance does not read a stray
    pop. It uses 2 bytes of the faulting program's stack, under the frame
    the #GP itself already pushed there. est. **`.text` -7**.
16. `.fixed: jcxz .noreg / jmp mega_gpfix.resume` and the other two `jmp
    mega_gpfix.resume` (gpw's end, `mega_db`): short jumps to `mega_null0`'s
    own one where in reach. est. -2.

### mega_null0 / mega_db / mega_cs2ds
17. `mega_null0`: CX = 0 at its one entry (`jcxz .noreg`), so `cmp [bp+2],
    cx` / `cmp [bp+0], cx`; `mov byte [bp+n], MEGA_SEL_LOW0` (the word is
    0); `xor ax, ax` + `inc ax` for the first bit. est. **-5**. Check
    `mega_strfix` keeps CX (it does: push/pop).
18. `mega_db`: `xor ax, ax / xchg al, [mega_n0]` (-2); `mov [bp+n], ah` for
    the two `mov word [bp+n], 0` (the word is 0008h, AH = 0) (-4). est.
    **-6**.
19. `mega_cs2ds`: the `clc` after `cmp ax, KERNEL_SEG` / equal is dead (MOV
    keeps the flags). est. **-1**. Not hot (fault path, `mega_fattr`).

### mega_ivt_sync
20. The compare needs no swap: CMPSW is symmetric, so `mov si, mega_ivtsh /
    mov di, 8*4 / mov cx, 16 / repe cmpsw / jne .build / mov di, 70h*4 /
    mov cl, 16 / repe cmpsw / je .out` with DS = KDATA, ES = LOW0 as they
    stand, and `.cmprow` (14 bytes) goes. est. **-14**.
21. `.build`: `push ss / pop es` is DEAD (ES is reloaded two instructions
    on, nothing between reads it) -2; `mov cl, 16` for the second and third
    `mov cx, 16` -2; the two segment swaps as `push ds / push es / pop ds /
    pop es`, and the third copy FROM the shadow just written (DS = KDATA
    then, so no reload) est. -2. est. **-6**.
22. `.fixrow` as one loop over both rows (BX the pointer, `cmp bh, 1 / mov
    bx, 70h*4 / jb`) -2; `test al, 4 / jz / test al, 3 / jnz` for the
    `mov dx, ax / and dl, 7 / cmp dl, 4` -2; `inc ax / jz .fn / dec ax` for
    `cmp ax, FFFFh / je` -1. est. **-5**.
23. `.g1`/`.g2` as one loop (`cmp bl, 28h / jne / mov bl, 70h / mov di,
    70h*8 / cmp bl, 78h / jne`; `mega_idt_gate` keeps BX and steps DI): est.
    **-7**.
24. `.g4`: SI = the stub's address itself (`mov si, mega_swv ... cmp si,
    mega_swv + MEGA_SWVN*4`), MEGA_SEL_CODE in DX, `mov al, 8 / mul byte
    [cs:si+3] / xchg bx, ax`. est. **-6**.
    (20-24: protected-mode segment loads, so prove by reading, or under
    unicorn with the selectors' real-mode images - as `h/t_cold.py` does.)

### mega_strfix
25. The five-byte "any figure set" test as `mov ax, [mega_sdr] / or ax,
    [mega_sdp] / or al, ah / or al, [mega_sdr+2]`. est. -6.
26. `.op`: `mov dl, al / and dx, 1 / inc dx`. est. -2.

### The aim helpers and the rest of `.cold`
27. `mega_fkivt`: `cmp bl, 84h` for `cmp bx, 21h*4` (-1) is only safe while
    every `mega_fkvec` vector is under 40h, and the table is `db`s in
    megainit.inc (mega-g's), which a `%if` here cannot see. CROSS-FILE.
28. `mega_hzslide`: `dec si / dec si` for the second `mov si, imm` (-1)
    needs `mega_hzxs - mega_hzxb = 2`, declared AFTER the range: a `%if`
    cannot see a later symbol, and NASM evaluates `1/(expr)` traps on pass 1
    with the forward value 0 (tried). CROSS-FILE: the pin belongs after the
    `.lowbss` declarations.
29. `mega_bhex2.n`'s `push ax / pop ax` (-2, `.mega`): dead for the shipped
    callers (`mega_report`, `mega_fkmsg_mk`: each reloads AX), but
    MEGADIAG's `mega_fdg*` `.w`/`.b` callers (mega-d's lines) were not read.

### `.text`
30. `mega_csdata`: the protected-mode arm through AX by two `xchg ax,
    [bp+6]` (19 bytes for 20, fewer memory-immediate operations). est. -1.
31. `mega_dsimg`: the `ss:` kept as a parity byte by msp3 (-1) - take it
    with any other odd `.text` byte.
32. `mega_up`: nothing found. `lmsw [mem]` was REFUSED (below).

## REFUSED

- **`mega_pcin_n` without `pushf`/`popf`** (-2): the flags a callback is
  entered with are `cmp word [si+W_SEG], 0`'s on every kernel
  (`wm_nest_pushd` keeps them too); dropping the save would hand it
  `add bx, bx`'s. Callee-visible, so not taken.
- **`mega_pcin_n` publishing the catch before frame +0 is written** (49
  bytes, 4 less than taken): `mega_fkill` reads `[mega_pcj]` on a fault in
  package code, and a package's own ISR faulting in that one-instruction
  window would be unwound through a frame whose previous-catch word is
  still BP. The taken form keeps the base's order.
- **`mega_svc`'s ES/DS conversion as a called helper** (msp3 DEFERRED, -5):
  two call/ret pairs, about +40 clocks a reflection.
- **`mov [mega_rv], ax` with `mega_irqr` beside it** (-7): `mega_rv` is
  `.text` (line 320, mega-a's) and `mega_irqr` `.bss` (mega-g's). CROSS-FILE.
- **`mega_up`: `lmsw [mem]` for `smsw / or / lmsw`** (-3): a stored MSW
  would give a 386 its boot-time MP/EM/TS back where today it keeps the
  live ones.
- **40:67 by `stosw`**: needs `cld` and costs 8 clocks; `mov [es:0x69], cs`
  (R9) is the same bytes at no cost.
- **`mega_gpfix`'s `.stale` opcode test as one mask** (`pop es`/`pop ds`):
  would also take 17h, `pop ss`.
- **`mega_gpw`'s prefix test F0/F2/F3 as a mask**: would take F1.
- **`les cx, [es:di]` at `mega_gpfix.ea`** (-2): loads a selector read out
  of a package's memory into ES inside the fault handler.
- **`mega_gpw.grp` as a table**: 22 boundaries x 2 bytes + the loop is no
  smaller than the ladder.
- **The API stubs**: `mov ds, [cs:k_dsel]` cannot be `push imm8 / pop ds`
  (kern_mega stays real on an 8088, where the word is KERNEL_SEG and the
  instruction does not exist). The `jmp` after it is CROSS-FILE 1.
- **`mega_p2d`** `.no: stc / jmp short .o`: every other layout is the same
  3 bytes or more; walking the table DOWN changes which of two equal
  `MC_SEG`s answers.
- **`mega_s2segc`'s base arithmetic and `.high`'s FFFFh**: no shorter form
  found (`sbb ax, ax` needs CF = 1 where `ja` arrives with 0).
- **`mega_bkaimf`/`mega_backf` as one body**: the marker cannot ride the
  flags across `mega_selbasef`'s far call.
- **`mega_fkivt`'s three DS loads**: ES must stay `.lowbss` for
  `mega_fattrf` (msp3 refused it too, +5).
- **`mega_ivt_syncf`: `cmp byte [cs:mega_on], 0`** (-1): `[k_dsel]` is
  KERNEL_SEG during a reflection's real-mode window and `[mega_on]` is
  not; not the same question.

## READ / NOT READ

Read closely, every instruction, with callers: `mega_pcin_*`,
`mega_pcout_*` (callers `wm_pkgcall`, loader step's entry call,
`mega_fkill`'s frame reads), `mega_fkivt` (`mega_fattr`, `mega_fown`,
`mega_fbown` read for its contract), `mega_tcall`, `mega_svc`,
`mega_svc_fb`, `mega_svc_lo`, `mega_up`, `mega_svc_back`, `mega_rfclk`,
`mega_r286` (with `mega_capon`/`mega_capoff`, `mega_pic_pm`, `mega_kdrain`,
the `mega_irv`/`mega_ss` stubs), `mega_slidec`, `mega_bkaimf`, `mega_backf`,
`mega_sldsegf`, `mega_hz*`, `mega_gdtaim`, `mega_vbaimf`, `mega_kaimf`,
`mega_oddsegc`, `mega_frame_ds`/`_cs`, `mega_gpfix`, `mega_gpw`,
`mega_cs2ds`, `mega_null0`, `mega_db`, `mega_ivt_sync`/`_syncf`, the
trampoline and its data, `mega_strfix`, `mega_dsimg`, `mega_csdata`,
`mega_p2d`, `mega_s2segc`, the stubs, `mega_bhex*`, `mm_kbw`.

Read once, no second pass for bytes: `mega_frame_ds`/`mega_frame_cs`
(their caller `sch_frame` in sched.inc NOT read - `mov ax, bp` / the
`[mega_on]` test may fold), `mega_gpfix`'s `.pfx` loop and `.dn`/`.up`
frame moves, `mega_strfix`'s `.di`/`.si` loops.

Not read (knob-only): `mega_tlog` (MEGATRAP), `mega_drvsayf` and the
`MEGA_E9IO` writers (MEGA_E9), the MEGADIAG arms of the reflection, the
PIC_LOSE arm. They must still assemble: **`MEGADIAG=1`, `MEGATRAP=1`,
`MEGA_E9`, `PICLOSE=1` have NOT been built against the in-hand edits.**

## CROSS-FILE

1. **The API hot cells' stubs, 45 x 3 bytes of `.text` on kern_mega (est.
   -135) and a near jump off every hot API call.** A stub is `mov ds,
   [cs:k_dsel] / jmp near target`. If each `OSAPI_SLOT` target carried the
   five-byte load IN FRONT of its own entry (a `MEGA_KENTRY` macro that
   expands to nothing on the other kernels: `target_k: mov ds, [cs:k_dsel]`
   falling into `target:`), the cell would `call target_k` and the 45 jumps
   and the stub block go. Needs an edit in front of 45 routines in other
   agents' files and in kernel.asm's `OSAPI_SLOT` (core's), nothing may fall
   into a target from above, and the hot targets' parity moves by 5. The
   best second-wave item seen here.
2. `mega_rv` (mega-a, line 320) can BE `mega_svc_lo.intop+1` once R6 is in:
   the `db` and one store go, and `mega_k09`-side reader at line 1571
   follows. est. -4.
3. `mega_fkvec` (megainit.inc, mega-g): a `%if` there that every vector is
   under 40h lets `mega_fkivt` compare BL (-1).
4. `mega_hzxs - mega_hzxb = 2` pinned after the `.lowbss` declarations
   (mega-g's lines) lets `mega_hzslide` step SI (-1).
5. `mega_irqr` beside `mega_rv` (one `.bss`/`.text` home for both): `mov
   [mega_rv], ax` -7 in `mega_svc`.
6. `mega_ivtsh` is 64 zero bytes of progbits `.text`: `.bss` would be the
   same RAM (a move), but 64 fewer bytes of `KERNEL.SYS` to unpack.

## WANTS THE OWNER

None. (R6's CLI-for-NOP is not a behaviour change: IF is 0 at that byte.)

## WANTS AN ABI BREAK

None.

## ROWS TO RUN (named, not run)

The package call (batch 1 items 1-2): **megapkg, megapaint, megasheet,
megamod, megamodcache, megaflt, megaown, megatrap0** (the catch is what a
fault close unwinds through), and on an 8088: **mega8088** (both run in
real mode for an AUTOSTART package's entry).

The aim helpers (items 3-8): **megacz, megahuge, megapxhuge, megapxhugez,
megabrdg, megargw, megahigh, megahma, megamod, megavidtier** and the LZ
rows on kern_mega's disks (`mega-*` of `tests/megaport.txt` that launch a
packed package above 1MB).

The reflection (batch 2, when it lands): **megarmb, megarmb286, megarmbext,
megarmbref, megahddtick, megapmmouse, megavidtier, megavidbig, megapiclose,
megasbgap, megasbhold, megafdnat, megakbtrip, megadosp** (megados enters
`.r286c`), **redline** (the bounce above 1MB), a WIN16 row on kern_mega's
disk for the lent stack (`mega-win16*`).

86Box: **`286-mega`** (`megarmb286`, `megabrdg86`, `megargw86`, `megahw86`)
for R8-R11 - the 286's reset landing runs nowhere else - and
`vm/at286-picomem1` for an IRQ's reflection with the `.stiop` byte a CLI.

## DEFECTS FOUND

- msp3's note carried big-review **mc-1** (the reflection reads `.lowbss`
  through SS on a lent stack: `mega_s2segc`'s `[ss:mega_pm]`, `mega_p2d`'s
  `[ss:si+MC_SEG]`) as still open. It is still in the source at this base,
  unchanged by anything above, and not fixed here (a behaviour change).
- `mega_ivt_sync`'s `push ss / pop es` (idea 21) is dead code with a stale
  comment ("DS is put right from it below"): harmless, 2 bytes.
- None introduced, as far as batch 1's harness and the readings above go.
