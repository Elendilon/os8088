# ksp25 agent "load" - the package loader, the decoders, the module loader

Kernel size pass 25, branch `ksp25-load`, base `f04724c0a` (build 897).
Files: `kernel/loader.inc`, `kernel/lz.inc`, `kernel/lzfilt.inc`,
`kernel/mod.inc`, `kernel/fsck.inc` outside `.modfs`.

**STATE AT THE CHECKPOINT (2027-01-01): nothing committed yet but this
note.** Every item under IN HAND is in the worktree, assembles on all four
kernels (`os88rdiff`), keeps the hot list at an even shift, and is saved as
`/home/user/ksp25/handoff/load-wip.patch` (`git apply` on `f04724c0a` +
this note). What is left for them is the GATE (four `make`s, stkbalance,
ovlchk, checkdocs) and the equivalence harness named under each.

## LANDED (2027-01-01, landing agent land-a) - supersedes STATE / IN HAND

All 23 items of IN HAND are TAKEN as written. Assembled (`secs.py`), `.cold`
only: **kern_big -75**, **kern_small -55**, **kern_emu -75**, **kern_mega
-103**. Every hunk was re-read.

What LEFT TO PROVE named, over the base's and the tip's own assembled bytes on
kern_big, kern_small and kern_mega, 0 differ: `ld_check_hdr` on 6,000 random
headers a kernel (every refusal's AL, and on success the four words, the
format byte and DX); step 6a from `.expand` on all 44 packed packages of
`build/`, each clean and each corrupted in two bits (the region's bytes, ES,
DS, SP, the exit taken and its AL); roundup512 over all 65,536 values; and
the decoder's `ab_lz.py` (LZ4 and LZB, filtered, corrupt, dictionary, fed and
unfed), whose planted break goes red. Gates: the four makes (fast tier,
hotpar, which builds OS88CZ.COM too), stkbalance 0 unbalanced, checkdocs.

Item 22 (`lz_rep`, -1 on kern_big and kern_mega) costs a FED decode one call
and `ret` per 4KB of source, about 35 clocks beside that report's own far
call; the match and literal loops are not touched and item 21 makes every
decode about 12 clocks faster.

## BASE AND IN-TREE (os88rdiff, assembled; `.cold` is the only section moved)

| kernel | `.cold` base | in tree | delta |
|---|---:|---:|---:|
| kern_big | 37,461 | 37,386 | **-75** |
| kern_emu | 37,325 | (as big; measured at the gate) | -75 est. |
| kern_small | 20,443 | 20,388 | **-55** |
| kern_mega | 50,162 | 50,059 | **-103** |

No `.text`, `.bss`, `.lowbss`, `.mega`, `.vga` or module byte moves (the
modules' header stamps do, as with any section size). Hot parity
(`os88rdiff --hot` with t_hotpar's lists and kern_mega's): all identical at
an even shift on big (25), mega (33); kern_small's `.cold` delta ahead of
`dsk_xfer` is -4.

## TAKEN

None committed at the checkpoint; see IN HAND.

## IN HAND (in the tree and in the patch; all assemble)

Bytes are `.cold`, kern_big / kern_small / kern_mega (emu = big).

### loader.inc

1. **`ld_unreserve` reads and clears `[ld_base]` with one `xchg`** (-4 / -4
   / -4): `xor bx, bx / xchg bx, [ld_base]` replaces the `mov bx` and the
   trailing `mov word [ld_base], 0`. The flags out are unchanged
   (`mem_free_owner_x` is pushf..popf; pass 19's refusal was of an `and`).
   Proof by reading: the region itself is freed by the slot's sweep one call
   earlier, `mem_free_owner_x` reads BX under its own cli, and the only
   readers of `[ld_base]` outside the loader (`mem_can_move`, `mem_own`,
   `mega_fown`, `mega_slotof`, deskmod.inc:248) are a package's own calls
   or the compactor, none of which a free reaches.
2. **`ld_check_hdr` rewritten and re-ordered** (-14 all): flags in AL and
   the image in DX (four `test al` for four `test dl`), `cmp word
   [ld_fsz+2], 0` for `mov dx / or dx, dx`, `[ld_cfmt]` computed from the
   AL in hand BEFORE the three-field bounds, and the routine FALLS INTO
   `ld_hdr_size` (order is now `ld_check_hdr`, `ld_hdr_size`, `ld_hdr_ok`)
   - no call, no `jc`, no `ret`, no reload of the flags. Behaviour: every
   refusal in the same order with the same AL. One deliberate difference:
   `[ld_cfmt]` is stored even when `ld_hdr_size` then refuses, and CL = 3
   then too; neither is read after a refusal (ld_cfmt's readers are
   ld_where, step 6a, ld_alloc x2, all behind this routine's CF = 0 in the
   same load). LEFT TO PROVE: the unicorn A/B over random headers
   (harness core is `/home/user/ksp25/scratch/load/uh.py`; compare CF, AL
   on CF = 1, `[ld_img]`/`[ld_bss]`/`[ld_ent]`/`[ld_cfmt]`/`[ld_fsz]` on
   CF = 0, base bytes against tip bytes).
3. **roundup512 as `dec / or 511 / inc`** (`ld_where` -2, `ld_alloc` -1,
   all): identical to `(x + 511) & 0FE00h` for every 16-bit x (check
   exhaustively in Python: it is a one-liner).
4. **`ld_alloc` stores `[ld_need]` at step 4 and drops the `shl ax, cl`**
   (-2 all): the claim is asked in paragraphs of exactly these bytes, and
   the old code shifted the same register back. CF = 0 out is the `and
   word [ld_rehome], 0`'s (kern_small: the `jc` not taken).
5. **`ld_alloc` (and kern_mega's `ld_hi`/`ld_hifree`) moved above the
   pipeline, so step 6a's re-check falls into `ld_start`** (-2 / -2 / -3).
   Pure motion; no fall-through into or out of the moved blocks (read).
6. **`ld_run_name_x` joins at a shared `.name:` (`call ld_lname_cp`) and
   stands directly above `ld_run_body_x`** (-4 all): `call ld_res_name /
   jnc ld_run_body_x.name / ret`. The index path banks the name AFTER
   `ld_take` now (ld_take spends nothing of the entry SI names; a refused
   entry banks no name, which nothing reads). `ld_say_status.r` label gone.
7. **`ld_take`'s empty-file test through AX** (-2 all): `mov ax, cx / or
   ax, dx / jz`. AX is dead at both ways in (it becomes BX at `.clusok`,
   which `.peek` writes before reading). kern_mega's step 1 loads the
   listing's high cluster word through AX for the same reason (-1 mega).
8. **Step 6a** (-5 / -5 / -6 for the copy; -7 more for the region):
   the prefix's bytes by `mov al, 16 / mul bl` (BL = 2..20 paragraphs)
   instead of CL = 4 with the file length banked round it; both lengths
   cut before the copy; the body's segment from `mov di, es / add di, ax`.
   And the region comes out of ES (`push es` twice, `pop ds`, `pop es`
   after the decode) instead of `[ld_base]` three times - ES IS the region
   on both ways into `.expand` (ld_where loaded it; the plain path's
   re-check has always relied on that). One word more of stack across the
   decode. LEFT TO PROVE: unicorn A/B of `.expand`..`.expanded` on real
   packed `.o88` files (registers CX, DX, BX, DI, ES, AL into
   `lz_decomp_x`, and the region's bytes).
9. **`.ret2` is one jump** (-3 all): the `jmp ld_unreserve` above step 3
   went; step 6's `jc .ret2` reaches the one below 6a forward.
10. **Step 9's `push es` / `pop es` deleted** (-2 all): it banked whatever
    ES the entry proc left; every caller of the pipeline reloads ES
    (loader_run_x pops its own; ldf_ld_pkg_start, ui.inc:2931 and
    assoc.inc:1352 `push ds / pop es`), and nothing between there and the
    `ret` reads ES (inst_bind_win read; desk_drop_x, the lock pair and
    wm_show are called by packages with any ES).
11. **`jne short .rehome`** (-3 big / - / -3 mega): `.rehtoast` moved below
    `.sweep`, which brings the re-home arm inside a byte. Also 12 clocks a
    launch faster (a not-taken `jne` for a taken `je`).
12. **The re-home word read and cleared with `xchg`** (-3 big / - / -3
    mega): `xor ax, ax / xchg ax, [ld_rehome]` at the load, the later `mov
    word [ld_rehome], 0` gone. Nothing outside loader.inc reads the word
    and every refusal of the arm is above the load.
13. **`loader_run_x`: `.stage` below `.body`** (-1 all): its refusal falls
    into `.badix`; costs one taken `jmp short .said` after every load.
14. **`ld_pkg_start_x`: parts refused through `[es:di]` before the name is
    pushed** (-1 all, `.badpop` gone); **`ld_pkg_byname`'s refusal is
    `ld_pkg_start_x.bad`** (-3 big / - / -3 mega); **`ldf_ld_pkg_start`'s
    `mov ah, 0` is `cbw`** (-1 all; every AL there is an LD_* code 0..6,
    dsk_read_chain_x's failure AL is 1 or 2, `%if` pins the constants).
15. **`osapi_pkg_rehome_x` compares ES in BP** (-2 big / - / -2 mega): BP is
    the door's vehicle into an RCX body and restored by it; the cell has no
    kernel caller.
16. **kern_mega only**: `mega_pkgok`'s refusal leaves by step 8's own
    `pop word [snd_inst] / jc .abort` (`.pkgno`), `.pcf` moved behind
    `.sweep` (-7); step 8b reuses CX = `[ld_rehkp]` still in hand and tests
    `cmp ch, 10h / jae` (-5).

### mod.inc / fsck.inc

17. **`mod_hcmp`**: the module-header compare (`mod_hdrt`, four words) is
    one routine for `mod_check` and FSCHECK.DRV's door `osapi_vol_check`
    (net -7 big / 0 / -7 mega: mod.inc +17 -13, fsck.inc -11). kern_small
    has no door and keeps the inline (macro `MOD_HCMP_BODY`).
18. **`mod_cfix` does not reload ES** (-2 big, emu): ES is the image at its
    one call (`mod_check` reads `[es:MOD_H_IMG]` just above it). Its
    predicate is untouched (tools/os88rom.py models it).
19. **kern_small**: `mod_need`'s LIVE answer is `je .out` (-3; `.out` is
    in a byte's reach there only) and `mod_check` reads MOD_H_IMG through
    `[es:di]`, DI = 8 out of the `repe cmpsw` (-1).
20. **kern_mega**: `.held`'s test by `xor` (no `clc`, -1); one `push bx`
    for both re-adopt arms (-2); `mod_hi`: `sub cx, mod_tab - MODR_SIZE`
    (-1), no `push ax`/`pop ax` round `mod_fpr` (it keeps AX) and no
    `jcxz` (MODFP refuses a module with no entries) (-4).

### lz.inc

21. **The format refusal reaches `.early` short** (-3 big / 0 / -3 mega):
    non-mega asks `cmp al, LZ_LZB / ja .early` three instructions later
    (after `mov bp, cx / add bp, si / adc ah, 0`); kern_mega jumps to the
    `jmp .early` already beside it (`.ej`). ~12 clocks a decode FASTER (a
    not-taken `ja` where NASM's `jbe $+5 / jmp near` was taken). kern_small
    and OS88CZ.COM: the same bytes in a different order, size unchanged.
22. **`lz_rep`**: the FED frame's report is one 11-byte routine for `lz_at`
    and the tail's report in `lz_decomp_big` (-1 big / - / -1 mega). A
    non-FED frame executes nothing new; a FED one a call/ret per 4KB.
    The tail's count is `SI - PSI` = T (mod 64KB) - argued in the source.
23. **kern_mega: six `call COLD_SEG:` as COLDCALL** (-6): `.esbig`,
    `lz_dbump` x2, `lz_slide`, `lz_back`, `lz_bkaim`. Once per 64KB paths.

LEFT TO PROVE for 21-23: the unicorn A/B of `lz_decomp_x` (base bytes vs
tip bytes, LZ4 and LZB, filtered, corrupt, through `lzf_decompc` with
`fpg_lzfeed` hooked to record AX) - ksp21's harness shape. `dostools/
os88cz.asm` must be assembled base vs tip (`grep -n os88cz Makefile`).

## IDEAS (not built; estimates are est.)

* **`ld_say_status` via `dec byte [ld_said]`** (-2 all, est.): flags on the
  said path change; ksp21 refused the `shr` form because they reach
  `stm_a_launch`'s dispatcher through `drv_vol_back`. Needs that chain
  read (stikmenu.inc, desksc.inc, assoc.inc callers).
* **`ld_pkg_byname`'s `jz ld_run_name_x`** is a relaxed 5-byte jcc on
  big/mega (kern_small: a 3-byte trampoline). No hub in reach; a layout
  with `ld_pkg_byname`'s head directly above `ld_run_name_x` and the
  document body out of line nets about -2 est. (the `jnc
  ld_run_body_x.name` must stay short).
* **`ld_hdr_ok`'s `cmp byte [es:si+LD_H_VER], PKG_FMT`** (5 bytes) asks
  what the first compare already knew; every respelling priced at 0 or +1.
* **`mod_need`'s LIVE exit on kern_big/mega** (`jne .kept / jmp kretc_es`,
  5 bytes): `.out` is 146 bytes on; -3 if 19 bytes come out between, or
  with the `.badarm..out` tail moved behind an unconditional transfer.
* **`mod_need .load`'s two `mov ax, MODC_SIZE`** (24-byte ladder): every
  respelling priced at 24-28. Not taken.
* **Module names share `.DRV`,0** (13 names x 5 on kern_big, est. -25
  net): REFUSE-grade - `ctrl.inc` writes `mod_f_cpw`'s first byte, six
  rows poke it, os88bochs/img_name read MODR_FILE.
* **kern_mega `lz_decomp_big`'s huge-read test** (`cmp byte [ss:mega_pm],
  0 / je .nhz`, -8 est.): droppable only if `[mega_hzes]` is provably 0
  in real mode (its one setter is diskw.inc's `.czhz`) and ES = 0 is no
  decode anybody makes. msp3's DEFERRED 2.
* **kern_mega `.arm` loop's `push ax / call mod_cs / mov [di+2], ax / pop
  ax`**: hoisting the code half into ES (readable code alias) is byte
  neutral (0) and faster; needs every pair's code half readable (9Ah).
* **lz.inc FEEDS, speed only**: `lz_at` with the FED work out of line
  behind one `jnz` is the same 56 bytes and ~48 clocks a checkpoint
  faster for every non-FED decode. Not built.
* **lz.inc FEEDS, bytes for clocks** (WANTS THE OWNER below).
* **`lz_lzb`'s three refills** (21 bytes) and **`.piece` loop**: priced,
  no smaller form found.
* **`fsk_cold`** (CROSS-FILE below): -2 resident and ~-10 of FSCHECK.DRV.

## REFUSED

* `ld_hdr_size` ordering / `mov [ld_bss], dx` through AX: 0.
* `ld_check_hdr` without the `img < LD_HDR_SIZE` / `> APP_MAX_SIZE`
  tests (implied by ld_hdr_size): the ORDER of refusals would change the
  status a hostile file gets (EBIG for EBAD). Behaviour.
* Step 6a's format from `[ld_cfmt]` instead of the header at R: a disk
  swapped between peek and read would be decoded by the old file's format.
* `lz_decomp_big`'s `push di`/`pop di` + `clc` round LZ_UNE8: DI is the
  cell's published output; CF is arbitrary out of the scan.
* `lz_at`'s clamp without `push si`/`pop si`: every form is longer or
  wrong past the tail.
* `mod_live`'s DI/CX bank: all four callers pass arguments through.
* `mod_check`'s `mov ax, [es:MOD_H_IMG]` via DX on shortcut kernels:
  `modc_unz` clobbers DX.
* Earlier passes' refusals in these files stand (lz shared match copy,
  one dispatcher for lz_slide/back/bkaim, `drv_load_row` = `mod_need`,
  `mod_needi`, LZB out of the kernel).

## READ / NOT READ

* READ closely, with callers: all of `loader.inc`; `mod.inc` (all);
  `lz.inc` (all, with the kern_big, kern_small and kern_mega listings);
  `lzfilt.inc`; `fsck.inc`'s resident part (lines 196-292).
* NOT READ: `dostools/os88cz.asm`'s use of lz.inc beyond its `%include`
  (must be assembled base vs tip before the lz commit); the kern_emu
  listing (assumed = kern_big); the knob arms `LZ_HAVE_LZ4`/`LZ_HAVE_LZB`
  alone, `NO_ROM_COLD`, `NO_COLD_SLIDE`, `COMPRESS=` (assemble them).

## WANTS THE OWNER

* **lz.inc: the FED report with its test inside one shared routine**:
  -7 bytes (big, emu, mega) for about +190 clocks per decode of ANY
  stream (two `lz_at` calls and the end each pay a call/ret and an `and`),
  +0.02% of a Note Pad launch's decode, more on a tiny stream. Not built.
* **lz.inc: drop "a frame that finds no operation stops reporting"**
  (`jnz .nf / and byte [bp+LZ_F_FMT], ~LZ_FED`): -6 bytes for a far call
  to `fpg_lzfeed` every 4KB of source on every OSAPI_DECOMP with no
  operation feeding, about +0.15% of such a decode. Not built.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

* **core (`kernel.asm`) + m-disk (`fsck.inc`'s `.modfs`)**: `fsk_cold`
  (4 bytes of `.bss`) is a far pointer the image rebuilds on every call as
  {`fsk_cnear`, `[api_coldseg]`}. A `dw fsk_cnear` placed directly BEFORE
  `api_coldseg` in `.text` makes `call far [that]` the same pointer with
  no store: `.bss` -4, `.text` +2, and FSCHECK.DRV loses its two stores
  (about -10 image bytes). Every kernel with OS88_FSCK.
* **mega-b/mega-e (`mega.inc`)**: `mega_pkghifree` and `mega_modkeepf`
  are reached from loader/mod with `push`/`xchg` dances round AX/DX/BX; a
  contract taking DX = the selector would save ~4 in `mod.inc`.
* **coordinator**: my `.cold` delta ahead of `dsk_xfer` is even on every
  kernel (mod.inc + lz.inc: big -2, small -4, mega -14); loader.inc and
  fsck.inc are after the pinned routines.

## ROWS TO RUN (named, not run)

The loader: `pkgrun`, `pkgbig`, `pkgfence`, `rehome`, `rehomemove`,
`rehomemove360`, `rehomeabort`, `megarehome`, `smalllaunch`, `ldcost`,
`lzload`, `lzload-lz4`, `lzship`, `lzship-lzb`, `navcalls`, `multiseg`,
`msegxms`, `apple2part`, `c64part`, `weaveone`, `smallfrag`, `ddsmall`,
`stikregister`, `stikcard`, `assocopen`, `dosopen`, `excitebike_load`'s
row, `megapkg`, `megahigh`, `megapixel`, `megaown`, `megapiclose`,
`mega-pkgrun`, `mega-rehome`, `mega-rehomemove`. Modules: `modcache`,
`moddrop`, `modkeep`, `megamod`, `megamodcache`, `megashed`,
`mega-lzmod`, `kbdlayouts` (reads `mod_need.arm`), `coldslide`, `rombig`
(mod_cfix), `smallfrag` (kern_small's LIVE exit). FSCHECK's door:
`fsckdisk`, `fsckhd`, `fsckmega`. The decoder: `lzdec`, `lzfence`,
`lzcomp`, `lzdrv`, `lzdrv-nohint`, `czto`, `czjoin`, `megahuge`,
`megapxhuge`, and the OSAPI_DECOMP feed's rows (grep `fpg`/`12.8.12` in
`tests/suite.py`). Fast tier: `hotpar`, `stkbalance`, `asmrules`,
`ovlchk`, `api-abi`. 86Box: `box-pkgrun` and the `box-*` twins of the
above where registered.

## DEFECTS FOUND

None so far.
