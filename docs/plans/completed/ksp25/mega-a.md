# Kernel size pass 25: mega-a

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: `h_gate.py` (294,912 runs, the
new stub stride), `h_irqrom.py` (134,144), `h_fkill.py` (8,000), 0 differ;
`h_t08.py` (5,000) differs only in SP at the redelivered `int` - the watchdog is
in line now, so the stack is one word shallower. `mega_enterf`, `mega_fkdo`,
`mega_fkclose`, `mega_i21`, `mega_swc` are by reading. The knobs MEGA_DIAG,
MEGA_TRAPLOG, MEGA_E9, NO_KBDWD and the DIAG pairs assemble. Two spellings were
changed so `os88ovlchk` can read them (the `.lowbss` watchdog cell's DS bank is
declared; the guard expressions are macros): no byte. Gates: `make mega`, `make`,
stkbalance 0, ovlchk, checkdocs.

kern_mega: `.text` -2, `.cold` -49, `.mega` -164, **all sections -215**; the
other kernels byte-identical.

Owner of `kernel/mega.inc` lines 1-3061 at the base (`f04724c0a`): kern_mega's
state, the switch in (`mega_enter`/`mega_enterf`), the GDT/LDT/IDT build
(`mega_idt_gate`, `mega_irqrom`), the software vectors (`mega_swv`/`swc`/
`i21`/`swok`/`irv`), the reflection caps (`mega_capon`/`capoff`/`cap2`/`cap33`,
`mega_replay`, `mega_m33go`), the PIC and 8042 helpers, the IRQ halves
(`mega_t08` and its watchdog `mega_kwd`, `mega_k09`, `mega_i16`), the stub
tables (`mega_ss`, `mega_xs`) and the fault path (`mega_fault`, `mega_report`,
`mega_fkill`, `mega_fattr`, `mega_fbown`, `mega_fown`, `mega_fkmsg_mk`,
`mega_fkdo`, `mega_fkclose`). Branch `ksp25-mega-a`. The brief is
[BRIEF.md](BRIEF.md).

**This file was first written at the coordinator's CHECKPOINT (2027-01-01),
before any code was committed**, so that another agent can take the range over
cold. TAKEN and IN HAND below are kept true at every later commit.

Scratch (harnesses, listings): `/home/user/ksp25/scratch/mega-a/` -
`lst.sh` (a kern_mega listing + map + bin of any tree), `lean.py` (the
listing's source/bytes pairs merged), `hlib.py` (unicorn, 16-bit: sections
placed at segments, selectors loaded as segments), `h_irqrom.py`, `h_gate.py`.

## BASE AND TIP

See the end of the file (filled in at the last commit). The base is the
brief's table: kern_mega `.text` 45,328, `.bss` 5,240, `.cold` 50,162,
`.lowbss` 5,600, `.mega` 23,152 (kernsize's, less the scratch).

## READ / NOT READ

Read closely, every instruction, with the listing's bytes: everything in the
range that a SHIPPED kern_mega assembles - `mega_r15`, `mega_enter`,
`mega_enterf`, `mega_idt_gate`, `mega_irqrom`, `mega_swc`, `mega_i21`,
`mega_swok`, `mega_capon`, `mega_capoff`, `mega_cap2`/`capc`, `mega_cap33`,
`mega_replay`, `mega_m33go`, `mega_pic_pm`/`pic_at`, `mega_kdrain`,
`mega_leds`, `mega_kack`, `mega_t08`, `mega_kwd`, `mega_k09` and its tables,
`mega_kctl`, `mega_i16`, `mega_ss`, `mega_xs`, `mega_unh`, `mega_eoi1/2`,
`mega_nmi`, `mega_fault`, `mega_report`, `mega_fkill`, `mega_fattr`,
`mega_fbown`, `mega_fown`, `mega_fkmsg_mk`, `mega_tellf`, `mega_fkdo`,
`mega_fkclose`. Callers and callees outside the range read for contracts:
`mega_a20` (keeps DX, SI), `mega_p2d` (keeps all but DX), `mega_rung`,
`mega_tcall`, `mega_cs2ds`, `mega_ldt2ds`, `mega_selbase`, `mx_rel`,
`mx_inblk`, `mega_fkivt` (all keep DS), `mega_drom_scan` (megados.inc),
`mega_r286`'s and `mega_dropr`'s calls of `mega_kdrain`, `mega_svc_lo`'s call
of `mega_capon`/`capoff`, `toast_show` (keeps every register), `MEGA_E9IO`
(`mm_puts` reads through CS).

NOT read beyond a skim: the `MEGA_DIAG`-only bodies (`mega_tell`,
`mega_nmitell`, `mega_hexb`, `mega_rfsec`, `mega_pmpre`, `mega_pmpost`,
`mega_pit`) - knob code, not a target. The state block's data (lines
234-324) was read for layout only; no datum was priced for deletion.

## TAKEN

(none committed at the checkpoint - see IN HAND; this section is rewritten
as commits land)

## IN HAND (at the checkpoint)

All of it is in the working tree, ASSEMBLES for kern_mega (`lst.sh`, rc 0),
and is saved as `/home/user/ksp25/handoff/mega-a-wip.patch`. Assembled at
that moment: `.text` -2, `.cold` -49, `.mega` 23,152 -> 22,986 (**-166**).
No gate (`make`, `make mega`, stkbalance) has been run yet.

Batch 1, `.cold`/`.text` (boot and vector-set code, none hot):

| routine | bytes | what | proof so far |
|---|---:|---|---|
| `mega_enterf` | -27 `.cold` | refusals moved above the entry as `mega_enterno` (conventional-tables arm falls into `.room`, -2); SI carries the refusal line, DX the gate's 0/1 (-2); the task walk starts at task 1 with `loop` (kmain IS task 0: `sched_init`, `jmp ui_task`; -9); the `KBD_I15` fix-up addresses `[kbm_ivec]` and IVT 09h by byte displacements off SI/DI after the two MOVSW (-5, `%error` holds `kbm_ivec - kbm_old9 == 4`); the identity loop counts with `loop`, takes base 23:16 as `mov al,bh / shr al,1`, and pokes the two CODE access bytes after it (`COLD_SEG`'s is the last entry; -4) and `mov cl,7*4` (-1); `.pm` takes ES by `push ds/pop es` and stores `[k_dsel]` from DS - DS has been KDATA since `.boot` and the real GDT's 10h is the bootstrap's entry copied whole (-4) | by reading only. Needs: a Bochs boot (`megatree`), a 286 boot on 86Box, `mega8088` (refusal path) |
| `mega_idt_gate` | -8 `.cold` | pair arm `and ah,0x88 / jns .rom / jpe .put` (-2); `.seg` holds the offset in CX across `mega_p2df` by two XCHG (-2); `.rom`'s ladder reordered with `and al,0xF8 / cmp al,0x70` (-4) | `h_gate.py`: 294,912 runs base vs tip, 0 differences; planted break (`jpe`->`jpo`) caught (960 of 9,216) |
| `mega_irqrom` | -14 `.cold` | one unsigned compare per range, every refusal leaving by CF = 0 so `.no` is the exit's own `pop ax`; CX spent (both callers reload it) | `h_irqrom.py`: exhaustive AL x CH (134,144 runs), 0 differences, AX kept; planted break caught |
| `mega_kdrain` | -2 `.text` | CX not banked (neither caller holds one: `mega_r286` after a CPU reset, `mega_dropr` loads its own after) | by reading both callers |

Batch 2, `.mega`, the cold fault path:

| routine | bytes | what | proof so far |
|---|---:|---|---|
| `mega_xs` + `mega_unh` | -22 | the sixteen exception stubs moved to stand right in front of `mega_fault`, so each is `push.. / jmp SHORT` and SIX bytes (`MEGA_XSN`, which `mega_idt_gate` multiplies by); stub 2 is never a gate's (the NMI has its own handler), so its six bytes ARE `mega_unh` | by the listing: every stub's target is `mega_fault`; `h_gate.py` must be re-run (it names `mega_xs + k*stride` symbolically - teach it the stride) |
| `mega_eoi2` | -2 | jumps into `mega_eoi1`'s master EOI and exit | reading |
| `mega_nmi` | -2 | DS loaded past the spurious exit, by `push imm/pop ds` (at most `MEGA_NMIMAX` latched NMIs a boot pay 4 clocks; the spurious one saves 19) | reading; `MEGADIAG=1` must still assemble (its arm follows the load) |
| `mega_leds` | -4 | falls into `mega_kack` for the second ACK; `.out` is `mega_kack.ret` | reading |
| `mega_fault` | -1 | no `cli`: every way in is an interrupt gate (`mega_idt_gate` writes `0x8600` only; `mega_svc`'s `.none` and `mega_npx` jump in without an `sti`) | reading (grep: no trap gate in 16-bit code) |
| `mega_report` | -7 | `[mega_infault]` set and asked by one XCHG (-2); the three zero stores from one AX (-5) | reading |
| `mega_fkill` | about -60 | vector test on BX+1 (-3); the unwind/worker flag is SI (0 = no catch), so CL and its bank go (-8); `.ret` is a bare `ret` - DS is KDATA from entry and every callee keeps it (-3); the incident's four `.lowbss` cells through ES:BX with FORCED byte displacements (a layout out of reach does not assemble) and `[ticks]` held in CX (-10); the gfx lock test is ONE routine `.unlk` for both arms, asked after the stack switch, comparing flag and owner as one word (`%error` holds their adjacency) (-21); `push es / pop ss` for the switch (-4); `lea sp,[bp+30]` (-3); `.ul` takes ES from DS and zeroes by `cwd`/`mov` (-6); `.wnl` `push ds/pop es` (-1) | **NOT PROVED.** Planned: a unicorn harness with `mega_fattr`, `mega_fown`, `mega_fkmsg_mk`, `mega_fkivt`, `mega_tcall`, `inst_task_die` and the two far returns stubbed, random frames/catches/incident cells, comparing the call log, the cells, and the registers at each of the three ways out. Rows: `megaflt`, `megaown`, `megatrap0`, `megaweavetrap`, `win16ovr` |
| `mega_fattr`/`fattrf` | -3 | the far door stands in FRONT of the body so `jz short mega_fown.no` reaches (exactly 127) | listing |
| `mega_fown` | -8 | `.seg` falls into `.byseg` (its answer is `.seg`'s, found or not; -6); `.ok` needs no `clc` (CF = 0 at every way in; -1); `xchg ax,di` (-1) | reading; a small harness over random `inst_tab`/`mem_tab` would confirm |
| `mega_fkmsg_mk` | -1 | `inc ax / mov [es:mega_fktm],al` after the string's NUL | reading |
| `mega_fkdo` | -10 | `inc si` x2; `[mega_fktm]` asked and cleared by XCHG; `mov si,mega_fkmsg` gone (the walk leaves SI there; the layout is guarded by a forced byte displacement times 129 on `cmp [di+I_SPTR],ax`); `xor ah,ah` gone (AH = 0 from the XCHG's AX, `toast_show` keeps AX); `xchg ax,di` | **NOT PROVED** (reading only) |
| `mega_fkclose` | -14 | the seven `MEGA_TC` far calls go through `mega_fkill.tc` (one far call, near-called) | reading |

Batch 3, `.mega`, HOT (needs the count and a harness):

| routine | bytes | what | proof so far |
|---|---:|---|---|
| `mega_swc` | -3 | `push ax` for `sub sp,2` (-2, same 286 clocks); `.sh`'s `add sp,4` as two `pop ax` (-1, +7 clocks on the no-package-handler path only) | reading |
| `mega_i21` | -7 | the ISR answer is `test al,2` carried over MOV/OUT/POP (-3, -2 clocks on every IRQ1); ONE frame for the CS test and the slots (-4; a package's int 21h saves ~10 clocks, the kernel-raised `int 21h` of `mega_kwd` pays ~6) | reading |
| `mega_swok` | -1 | the compare's CF is the answer: no `je` | reading |
| `mega_t08` + `mega_kwd` | -16 | the watchdog inline at the tick's tail (no call/ret), DS = KDATA loaded only when a byte is stranded (shipped; MEGADIAG keeps its load), `.aux`/sighting through DS by `push imm/pop ds`, `or al,al` carried over the OCW3 restore. **The common tick is 37 of a 286's clocks shorter** (call 7, ret 11, mov 2, mov ds 17) | **NOT PROVED**: wants the unicorn harness with port hooks and `int` hooks; `megapiclose` is its row (PICLOSE=1/2 + MEGADIAG=1 builds must assemble: the E9 arm's short jumps) |

## IDEAS (priced or noticed, not in the tree)

Estimates are labelled est.; "286 clocks" are the Intel figures.

1. **`mega_k09` register re-plan** (`.mega`, HOT), est. **-26**, every path
   faster or equal. `.note1`: `mov ch,al / and ax,0x007F` (CH = the raw byte,
   AL = the key); `.note2` opens `mov bx,ax` (BX = key, BH = 0; replaces
   `mov bl,al / and bl,0x7F / mov bh,0`, -5); every `cmp bl,imm` while AL is
   still the key becomes `cmp al,imm` (-1 each: 2A, 36, 1D, 38, 46, 3A, 45,
   46, the E0 arm's 1C/35/53 if `mov al,0xE0` moves into `.e0ctrl`, `.plain`'s
   53, `.noreset`'s 3B/44/57/58, `.pad`'s 53, `.chars`' 1C; `.note1`'s two
   `cmp ah` too); `test al,0x80 / jnz` becomes `or ch,ch / js` (3 sites, same
   size, 1 clock less); `.f1112` `add al,0x2E / mov ah,al` (-1); `.chars`'
   alt arm compares AH. `mega_leds` (called from `.lock`) clobbers CX - CH is
   dead there. The full replacement text was written and is in this note's
   git history of the session (it was about to be applied when the checkpoint
   came); it needs the msp3-style unicorn harness (scan codes x prefixes x
   shift states x buffer states, base vs tip bytes, ports and the BDA
   compared) and a per-path clock comparison off the executed trace.
2. **`mega_kctl` written in at its two calls** (`.mega`, HOT), est. **-8**:
   `.pad`'s ctrl arm is always 47h-53h, so it is the bare table read
   `mov ah,[cs:mega_kctab+bx-0x47]`; `.e0c` keeps the range test inline
   (`cmp ah,0x47 / jb .e0st / cmp ah,0x53 / ja .e0st`, with `.e0st: jmp
   .store` standing where `.e0ctrl`'s own `jmp .store` is, so the no-ctrl
   grey key's path is unchanged). Both paths lose a call/ret and the BX bank.
3. **`lea si,[bx+2]`** for `mov si,bx / inc si / inc si` in `mega_k09 .store`
   and `mega_i16 .put`: **-1 each**, 3 clocks less each.
4. **`mega_capon` through string moves** (`.text`, real mode, on the IRQ
   reflection's path: HOT), est. **-29 `.text`** and about **-37 clocks** per
   reflection (megaseg overhead -29 too). DS = 0 (the IVT, `xor bp,bp / mov
   ds,bp`, which keeps `tests/seg0.txt`'s count), ES = KERNEL_SEG, SI walks
   the IVT, DI `mega_capsave`: `.e: movsw / lodsw / stosw` (AX = the segment),
   the stub pointer in BX (`add bx,5`), the stores `mov [si-4],bx / mov
   [si-2],es`. The int 33h cell is one more pass of `.e` (`mov bx,mega_cap33 /
   inc cx / mov si,0x33*4 / xor bp,bp / call .e`: CX = 1 is not the floppy's
   2, BP = 0 takes the stub). It must `pushf / cld ... popf`: DF at
   `mega_capon` is the interrupted program's (nothing on the way down clears
   it) and the BIOS is entered with it. Push order `pusha / push es / push ds
   / pushf` so `mega_capoff`'s jump to `.n33` (`pop es / popa / ret`) stands.
   Clock count (286): the loop body 53 -> 44 per cell x 12, +18 set-up, +45
   for the int 33h cell through the loop. Proof: a real-mode unicorn harness
   over random IVT cells and `[mega_capsw]`.
5. **`mega_cap2`'s last stub** (`.text`): its `jmp short mega_capc` is a jump
   to the next byte - drop it (**-2**, IRQ7's capture one jump shorter); the
   `%if mega_capc - mega_cap2 != 6*5` becomes `6*5 - 2` (`mega_capon` steps 5
   a line and still finds the sixth at +25).
6. **`mega_m33go`** (`.mega`, warm): the four `mega_m33*` cells through SI
   (`mov si,mega_m33x` after the gate call, which clobbers SI): est. **-1**.
7. **`mega_enterf .pm`**: the four `[ss:...]` stores through BP
   (`mov bp,mega_seg0`, forced byte displacements): est. **-1** `.cold`. Held
   as an odd byte for parity.
8. **`mega_fown .w`**: `cmp word [es:bx+MC_SEG],0 / je .wn` (6 bytes) is
   redundant IF a free `mem_tab` record's `MC_PARA` is 0 (then `dx - 0 <
   0` never hits). Read `memory.inc`'s free path before taking: est. **-6**.
9. **`mega_fkdo`**: the `.lowbss` cells through a base register as
   `mega_fkill` does: est. **-1**.
10. **`mega_fkill .st`**: the slot x 2 recomputed from DI (9 bytes) could come
    from `[es:mega_fkslot]` - same 9; no saving found. `lea ax,[di-inst_tab]`
    does not assemble (a negated relocatable).
11. **Exception stubs at FOUR bytes** (`push v / jmp short`), the no-error
    ones landing on an entry that inserts the 0 under the vector (13-14
    bytes, ~25-30 clocks), `#NP` through a hop: est. **-16 more**, at +25
    clocks on every no-error exception (`#DB`, the null-segment step, is the
    recurring one) and +7 on `#NP`. WANTS THE OWNER (below).
12. **A chain of `push v / A9` stubs** (3 bytes each, `test ax,imm16`
    swallowing the next push, falling into `mega_fault`): only works for one
    error-code class, needs two chains and a swap for the other; est. -16 at
    +40 clocks on low vectors. Not dominated; not built.
13. **`mega_i21`'s two pop runs shared** by carrying `mega_swok`'s CF over
    the pops (`jc` after them): -1 or -2, +3 clocks on a package's int 21h.
    Not taken (hot).
14. **`mega_i21`'s `sub sp,4` as two pushes**: -1, +3 clocks. Not taken.
15. **`mega_replay`**: three callers in mega-b's range; if none reads AX
    across it, its `push ax / pop ax` go (-2). Not checked.
16. **`mega_enter`** (`.text`, 6 bytes: a far call and a ret): kmain could
    far-call `mega_enterf` itself (-6 `.text`, +2 at kmain), but
    `tests/stiknodesk.py` and `stikhiber.py` break on the symbol
    `mega_enter`. CROSS-FILE for core + the rows; est. -4.
17. **Parity**: at the checkpoint `mega_xs` stands at an ODD offset (every
    exception stub then is odd; at the base they alternated). Before the
    last commit the `.mega` total of this range should be made even and
    `mega_xs`/`mega_fault`, `mega_t08`, `mega_k09`, `mega_i16`, `mega_ss`,
    `mega_irv` checked with `os88rdiff ... -D KERN_BIG -D KERN_MEGA`; idea 6
    and 7 are the spare odd bytes.

## REFUSED

* **`mega_irqrom`'s IRQ9 arm** and the `mov si,cx / and si,0xFFF8 / mov
  ah,[si+5]` of `mega_idt_gate`'s pair arm as `mov ah,[si+1]` (-3): only
  right if the IVT's selector has RPL 0; behaviour for another RPL would
  differ.
* **`mega_idt_gate`'s `.put` tail moved up to `.tput`** (to drop the 3-byte
  `jmp .put`): the `.rom` block's five jumps then fall out of short reach;
  every layout tried is 0 or worse.
* **The exceptions/services arm of `mega_idt_gate` written into
  `mega_enterf`'s loop**: 57 bytes against 55.
* **`mega_r15`**: `retf 2` (msp3's refusal stands: different FLAGS); the
  `pop ds / popf` pair cannot be shared without a branch.
* **`mega_swc`: `push imm/pop ds`** for the two selector loads (-2 each):
  +4 clocks each on a package's software int (HOT).
* **`mega_swok`: `push imm/pop ds`** (-1): +4 clocks, HOT.
* **`mega_kack`**: a timeout falling into `.got` would read port 60h where
  the base does not.
* **`mega_leds`**: the two `mm_kbw / out / mega_kack` runs as one helper - the
  abort after the first `mm_kbw` cannot be carried out of a helper for less
  than it saves.
* **`mega_k09`: the F1-F10 and F11/F12 ladders as one** (their increments are
  not one family; a level computation slows a plain F-key), **the three EOI
  tails shared** (a jump on every key), **`.padnl`'s relaxed `jz .store`**
  (any shorter form costs a navigation key 4 clocks).
* **`mega_i16`**: `push imm/pop ds` (+4 clocks); nothing else found.
* **`mega_irv`** (14 x 6 bytes, the IRQ reflections' entries): a 5-byte stub
  needs a hub jump (+7 clocks per reflected IRQ).
* **`mega_cap2` stubs as `call mega_capc`** (3 bytes): the bit from the
  return address needs a divide by 3 or a table.
* **`mega_cap33`**: four `cs:` prefixes against `push ds/push cs/pop ds/pop
  ds`: 0.
* **`mega_nmi`**: folding `inc` and `cmp` of `[mega_nmin]`: no form shorter.
* **`mega_fault`**: `mov al,[bp+20]` for the two `cmp byte [bp+20]` (-1): +2
  clocks on every #GP fix-up (HOT), and AX would no longer be KDATA.
* **`mega_fkill`**: swapping DS and ES wholesale (-6 est.) - every callee's
  contract names both.
* **`mega_pic_at`, `mega_replay`'s bit ladder, `mega_bgdt`'s data**: nothing
  smaller found.

## WANTS THE OWNER

1. **Exception stubs at four bytes** (IDEA 11): est. -16 `.mega` for about
   +25 of a 286's clocks on every exception that carries no error code
   (`#DB` after each segment-0 access a driver makes, `#DE`, `#UD`, `#NM`)
   and +7 on `#NP`. Not built.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

* **mega-g (`mega.inc` ~15948, the `.lowbss` block)**: `mega_fkdo` now relies
  on `mega_fkmsg` following `mega_fkq`'s `MEGA_FKINST` words, and
  `mega_fkill` on `mega_fks`/`mega_fkslot`/`mega_fkn` standing within a
  byte's displacement of `mega_fkt`. Both are guarded where they are used
  (forced byte displacements, which fail the build), because an `%if` cannot
  name a label declared later; an `%error` beside the declarations would say
  it more plainly.
* **input (`mouse.inc` 4212-4217)**: `mega_enterf` asserts `kbm_ivec -
  kbm_old9 == 4` (`%error`). Keep the two adjacent.
* **vga (`vga12.inc` 298-314)**: `mega_fkill` asserts `gfx_lock_own -
  gfx_lock_flag == 1` (`%error`).
* **mega-b / mega-g**: `mega_kdrain` no longer keeps CX (callers `mega_r286`,
  `mega_dropr`: neither holds one). `mega_irqrom` spends CX on every path
  (it did on the IRQ9 arm already; both callers reload).
* **mega-b**: IDEA 15 (`mega_replay`'s AX bank, -2 if no caller reads AX).
* **core + rows**: IDEA 16 (`mega_enter`, -4).
* **tests**: `megapiclose`'s prose names `mega_kwd`; it is still a label (the
  tail of `mega_t08`).

## ROWS TO RUN (named, not run)

* The switch and the tables (`mega_enterf`, `mega_idt_gate`, `mega_irqrom`):
  `megatree`, `megatbl`, `megatmmem`, `megahma`, `megacaps`, `megapmmouse`,
  `megapiclose`, `megasbhold`, `megacdrom`, `megadosp`, `megainst`,
  `megamod`, `megapkg`, `mega8088` (the refusal path, whose registers
  changed), `megarmb`, `megarmb286`, `megahw86`, `megabrdg86`, `megargw86`;
  `mega-dosirq`, `mega-int0sweep`, `mega-postboot`.
* The fault path: `megaflt`, `megaown`, `megatrap0`, `megaweavetrap`,
  `win16ovr`, `mega-int0sweep` (the stubs).
* The keyboard and the tick (`mega_leds`, `mega_i21`, `mega_t08`/`mega_kwd`):
  `megakbtrip`, `megakbcodes`, `megaaltrdg`, `megapiclose` (its two PICLOSE
  legs with MEGADIAG=1), `mega-kbdburst`, `mega-kdkbd`, `mega-deskkeys`.
* The software vectors (`mega_swc`, `mega_swok`, `mega_i21`): `mega-dosvec`,
  `mega-dosregs`, `megaweavetrap`, `win16ovr`.
* Knob builds: `buildmatrix`'s `megadiag`, `megatrap`, `piclose` legs.
* **86Box** (the 286's own switch, reset path and AT BIOS): boot
  `build/megak` 's `mega.img` on `vm/286-*` (the kern_mega rows' mr286 and
  `at286-picomem1`), type, toggle Caps Lock (`mega_leds`), Ctrl+Alt+Del,
  `tools/os88box.py ... faults` empty. `mega_kdrain` runs only on a 286
  reset landing whose BIOS re-initialised the 8259.

## DEFECTS FOUND

None so far.
