# ksp25 agent "m-disk" - DISKOPS, FORMAT, FSCHECK, and kern_small's FILECP / FDLG

## LANDED (by the landing agent; this section wins over what follows)

`compress.inc` (IN HAND A and B) is committed. Proof: `cmzh.py` on all three
kernels' final images, 46 files, 1.4MB: new = base, byte for byte; the cold code
was re-read against every caller. Gates: the four builds, stkbalance 0, ovlchk,
checkdocs. No resident byte moves; no `int 13h` call moves.

| module, kernel | image | file (packed) |
|---|---:|---:|
| DISKOPS.DRV, kern_big | -208 | -148 |
| DISKOPS.DRV, kern_small | -182 | -143 |
| DISKOPS.DRV, kern_emu | -208 | -149 |
| DISKOPS.DRV, kern_mega | -211 | -159 |

**`diskops.inc` (IN HAND C, the clone's registers) is LANDED too** (the
harness agent, in a commit of its own), the draft as it stood: every hunk was
read against every caller once more and none was dropped. `clo_wpos`,
`clo_want` and `clo_fadv` are written in at their one site each (SPEC.md
18.99.8 follows).

| DISKOPS.DRV | image | file (packed) |
|---|---:|---:|
| kern_big | **-340** (10,481 -> 10,141) | **-220** |
| kern_emu | **-340** | **-224** |
| kern_mega | **-340** (11,552 -> 11,212) | **-235** |
| kern_small | **-312** (7,684 -> 7,372) | **-223** |

kern_small's claim while a verb runs goes 8,192 -> 7,680 bytes. No resident
byte moves on any kernel.

Proof: `fix-harness/t_clone.py`. Each side starts from its own machine - 640KB
of RAM dumped off a desktop booted from that build's floppy (`dump.py`) - and
the kernel runs on under unicorn: `mod_need` reads DISKOPS.DRV off A:, and the
mounts, the FAT, the heap, READ_SEQ and WRITE_SEQ are its own code; only the
BIOS is the script's, over real floppy images. Driven: Clone Disk between two
drives and in one (the swap made, or forgotten; Y, Esc, dead keys), a disk
that will not mount, Clone Disk to an image file, Write Img (a good image, a
short one, an empty one, a missing one, sizes that are no floppy's), the
extended store (kern_big, its failures included), every prompt line, a second
clone refused, New Folder, the tree delete and Mount Image; buffers from 20KB
up; a transfer that fails anywhere, once or for good, write protection, a
failing LBA 0 or FAT, a drive that empties under the prompt. Compared: EVERY
`int 13h` call in order with its registers, address and answer, every sector
of every disk afterwards, each verb's answer and the registers its contract
keeps. 2,500 operations on each of kern_big, kern_small and kern_mega, 458,075
`int 13h` calls a side: 0 differ. Fourteen planted breaks go red.
Not reached (`--cover`): `clo_geom`'s refusal of a source that is no floppy,
an extent past 65,535 sectors, a geometry of 0 and the image close's own
failure - read, and each ends as the base's did. kern_small's Rename and its
empty-folder delete (`dmo_*`, unchanged) are not driven.
kern_mega runs here in REAL MODE, as it does on an 8088; its protected-mode
arms are the rows'.

Kernel size pass 25 (BRIEF.md), MODULES, branch `ksp25-m-disk`, cut from
`f04724c0a` (build 897). The row: DISKOPS.DRV (`.modl`: `diskops.inc`,
`compress.inc`, `diskmut.inc`), FORMAT.DRV (`.modf`: diskw.inc's hunk and
`ascw.inc`), FSCHECK.DRV (`.modfs` in `fsck.inc`), and kern_small's FDLG.DRV
and FILECP.DRV.

**THIS IS THE CHECKPOINT NOTE** (CHECKPOINT.md, 2027-01-01): written so that
another agent can take the area over cold. The closing note replaces the IN
HAND section with TAKEN figures; everything else stands.

## Tools a successor needs (all under `/home/user/ksp25/scratch/m-disk/`)

* `mm.py [big|small|emu|mega ...]` - `os88rdiff` of the tree against the
  base for one kernel, then splits BOTH assemblies with `tools/os88mod.py
  --wrap lz4` and prints every module's unpacked image, packed file and
  512-byte granule, base against tree. ~40 s a kernel on a loaded box. It
  leaves the listings and maps in `sp/<kern>/{base,new}.{lst,map}` and the
  split modules in `sp/<kern>/{base,new}/`.
* `h/cmzh.py <big|small|mega> [--quick]` - THE COMPRESSOR'S HARNESS: unicorn
  runs DISKOPS.DRV's `cmz_pack` (WHOLE mode) out of the base image and out
  of the tree's image over the same input and compares CF, AX, DX, the
  packed bytes and the registers that must come back - and both against the
  host's model, `tools/os88lz.lzb_compress_machine`. Corpus: every
  `build/*.bin` under 150KB, SPEC.md slices at four windows, zeros, two-byte
  runs, random, a 70KB run for CMZ_MAXM and the slides. kern_mega's image
  runs too: its far calls (`mega_dsimg`, `mega_csdata`, `mega_kaimf`,
  `mega_s2segc`, `mega_slidec`) land on real-mode stubs assembled from
  mega.inc's own real-mode arms (`h/stubs.asm`). Run `mm.py <kern>` first:
  the harness reads `sp/<kern>/`.
* `cands.md` - the raw candidate list this note was written from.
* `ed/d2.py`, `d3.py`, `d4.py` - the scripted edits of diskops.inc's second
  half (exact-match replacements; they assert on every match).

## BASE

`mods.py` at the base, unpacked image / packed file:

| module | kern_big | kern_mega | kern_small |
|---|---|---|---|
| DISKOPS.DRV | 10,689 / 9,408 | 11,763 / 9,951 | 7,866 / 7,016 |
| FORMAT.DRV | 3,145 / 2,913 | 3,415 / 3,005 | 1,280 / 1,226 |
| FSCHECK.DRV | 6,167 / 5,219 | 6,165 / 5,215 | - |
| FILECP.DRV | - | - | 1,874 / 1,687 |
| FDLG.DRV | - | - | 1,523 / 1,455 |

`mm.py` reproduces every one of them to the byte from the base commit.

## TAKEN

None committed yet at the checkpoint. See IN HAND.

## IN HAND (in the tree, NOT committed; saved as `/home/user/ksp25/handoff/m-disk-wip.patch`)

Two files, `kernel/compress.inc` and `kernel/diskops.inc`. **State: it
assembles on kern_small and measures DISKOPS.DRV 7,866 -> 7,372 image
(-494), 7,016 -> 6,649 packed (-367), and the claim 16 -> 15 granules
(8,192 -> 7,680 bytes of kern_small's locked heap while a verb runs).**
kern_mega measured -211 / -159 with compress.inc's edits alone (before the
diskops.inc batch). NOT yet done: kern_big and kern_mega assemblies of the
whole patch, the harness over all three kernels on the final bytes, the
relaxed-jump read, `make` x4, stkbalance, os88ovlchk, checkdocs, SPEC.md.

### A. The compressor's hot core (compress.inc) - smaller AND faster

PROVED on kern_small with the harness: 46 cases, 1.4MB, new = base = the
host model, 0 failed; and the planted break (`jbe .nextc` -> `jb`: ties go
to the LATER candidate) turned 38 of 46 red. To re-run on the final bytes of
all three kernels, full corpus (no `--quick`).

1. **`cmz_bit`**: `[cmz_tbit]` is the next bit's MASK (80h..01h, 0 = no tag
   byte open) where it was a count shifted by CL for every 1. `cmz_room`
   (single caller) is written in. No AX/CX banks; BX is clobbered (both
   callers, cmz_pack and cmz_gamma, hold nothing in BX). 61 -> ~49 bytes on
   kern_big. Per 0 bit ~206 -> ~111 cycles, per 1 bit ~316 -> ~185 (hand
   count, `max(clocks, 4 x bytes)`).
2. **`cmz_gamma`**: the value is shifted LEFT until its top bit falls out
   (`mov cx,16 / .top: dec cx / shl ax,1 / jnc .top`), then each bit is one
   `shl` and the continuation is `cmp cx,2 / cmc`, under `loop`. No DX, no
   shift by CL. 49 -> 23 bytes. Contract: AX >= 2 (both sites: a length >=
   CMZ_MIN, and `(off >> 8) + 2`); clobbers AX CX (the caller keeps the
   length in BP).
3. **`cmz_probe`**: the walk's state is all registers - BP the position, DX
   where a walk must stop (position + most), DI where the best walk stopped
   (so "longer than the best" is `cmp si, di`), AH the candidates left, AL
   under `lodsb` (with the `ovlchk: lods DS =` waiver). The cells `cmz_pos`,
   `cmz_most`, `cmz_best` are gone. A walk that reaches the stop sets AH = 1
   and skips the `dec si` (SKIPF1), so it is taken and ends the chain, as
   the base's `cmp ax,[cmz_most] / jae .fin` did. NIL test `inc cx / jz /
   dec cx`. Exit by SKIPCX2. 183 -> 154 on kern_mega. Per candidate ~203 +
   83 a compared byte -> ~175 + 62 (hand count); no path slower.
4. **The loop** (`cmz_pack` `.next`): `cmz_fill` and `cmz_ins` (single
   callers) written in as `.fill`; BP carries the symbol's positions and
   `add si, bp` at `.filled` replaces the caller's `add si, ax` (no AX/SI
   banks; BX CX DX were banked for nobody - `.next` and the probe rewrite
   all three). A literal is `call cmz_bit` (CF = 0 from the `or ax, ax`: the
   base's `clc` was redundant) / `movsb` / `dec si` / `inc bp`, falling into
   `.fill`; the match jumps to it.
5. kern_mega: the same CSDO/CSDOF shapes (one far call a position for
   `cmz_lo`, one an update for `cmz_boff`, one a bit) - no far call added.

### B. compress.inc, the cold code (each read against its callers)

`cmz_pack` prologue (the three length dwords under `loop`, `cmz_koa` with
the zero run and one byte store); `.done` (`or dx,dx` after `sbb` redundant;
`inc ax / jz / dec ax` for the LZ_ESC compare, asserted); streamed `.cutout`
/ `.late` `lea cx,[di+8]`; `xor ax,ax / cwd`; the tail's byte loop under
`loop`; `cmz_stream`'s `.rmnew` keeps AX itself (callers' banks gone, SI not
banked); `cmz_czhdr` U by `cs movsw` x2 (SI clobbered, both callers reload);
`cmz_uncomp` `.nomem` IS `.rnomem` (cmz_ufree gives back nothing when both
words are 0) and `.rsay` falls to the `jmp cmz_jret`; `cmz_uclaim` unbanked
and falling into `cmz_mclaim`; `cmz_upkg` `inc ax` for LZ_LZB (asserted);
`cmz_jnotcs` shares `cmz_jwrong`'s `jmp cmz_jerr`; `cmz_jisname` and
`cmz_jclaim` final `clc` gone (CF proved 0); `cmz_jrmtmp` unbanked (AX, BX:
cmz_jerr banks its own AX, the abort zeroes it); `cmz_jneed` `.got` `clc`
gone, `.err` tests the offset through BX so AX stays FERR_NOENT and the two
`jmp cmz_jerr` are one; `cmz_jsum` by `lodsw` / `lodsb` (waiver); kern_mega
`cmz_jdisp .resume` second PUSH_CSDATA -> `push ds`; `cmz_pct` moved under
`cmz_compress` (falls in from its `call cmz_drop`; cmz_stream jumps there),
its five banks gone (cmz_verb's clo_x6 restores BX CX DX DI; a CF = 0 answer
carries no AX); `cmz_claim` unbanked, falling into `cmz_wclaim` (unbanked
CX/SI); `cmz_pkg` unbanked, success by `cmp [cs:cmz_u], dx / jbe`.

### C. diskops.inc - THE CLONE'S REGISTERS

The rule written into clo_geom's header: every verb banks what its caller
keeps at its own head (clo_start / clo_wimg all six, clo_key / clo_saved CX
DX SI DI ES) and holds nothing but ES = the claim across the routines it
calls, so those bank only what one of them holds across another. Read, every
caller of each:

* banks removed: `clo_fits` (all 4), `clo_plan` (BX, DI; CX/DX stay -
  clo_wimg's size), `clo_geom` (5), `clo_size` (5), `clo_geom_img` (5),
  `clo_fbank` (2), `clo_xmsup` (5), `clo_fend` (AX, BX), `clo_live` (BX),
  `clo_read1` (AX BX CX; ES stays), `clo_ask08` (DX), `clo_extent` (DX),
  `clo_nextvol` (3), `clo_froom` (4), `clo_imgsize` (2), `clo_imgrun` (2),
  `clo_issrc` (BX CX SI DI; DS/ES stay), `clo_rd` (5), `clo_wr` (5),
  `clo_fin` (BX CX SI DI; ES/DS stay), `clo_both` (CX), `clo_fput` (5),
  `clo_fget` (5; BP stays), `clo_move` (BX CX DX SI DI; BP/ES stay),
  `clo_span` (ES: both callers bank it), `clo_keepboot` (AX, SI),
  `clo_opgo` (AX).
* KEPT on purpose: `clo_gput`'s AX (clo_extent and clo_geom's `.bad` hold
  AX across it), `clo_xms`'s six, `clo_keepboot`'s CX DI DS ES and
  `clo_span`'s BX DX SI DI BP (clo_move's staged walk holds them),
  `clo_ask08`'s DI ES BP, `clo_fnget`'s CX/ES.
* single callers written in: `clo_fadv`, `clo_wpos`, `clo_want`.
* tails: `clo_saved` ends in `clo_key`'s own `.imgrun`/`.done`/`.err`/`.out`
  (same five banked); `clo_wimg` moved under `clo_start` and uses its
  `.busy`/`.freefail`/`.fail`/`.ok`; `clo_rd`, `clo_wr`, `clo_both`,
  `clo_extent`, `clo_fput .bad`, `clo_imgrun` end in tail jumps;
  `clo_live` falls into `clo_gput`; CLC_OR_STC / SKIPF2 / SKIPCY1 tails in
  `clo_fits`, `clo_size`, `clo_fbank`, `clo_imgsize`, `clo_issrc`,
  `clo_imgrun`, `clo_mount`'s refusals, `clo_ferr`.
* `clo_ferr` and `clo_ioerr` answer CF = 1 themselves (every caller said
  `stc` after them).
* `clo_nextvol`'s floppy test IS `clo_flop` (it was a third copy).
* `clo_geom_img`: the table is (word, byte) rows read by `cs lodsw`, BX:CX
  the size, no banks round the multiply (`mul` keeps CX).
* `clo_fsame` (`sub / cmp al,1` IS the answer), `clo_froom` (`cmp / sbb`),
  `clo_fput` (DX = 0 IS "the first chunk" and the WRITE's high count; an
  append reads no DX - dskw_write_seq and dskw_append_x read),
  `clo_ask08` (`rol` x2 / `and`), `clo_span` (the divisor in CX), `clo_xms`
  (DI = BX's low byte; the refusal leaves through clo_x6), `clo_dscat`
  `lodsb` (waiver), kern_mega `clo_kpara` `inc/jz/dec`.

**No int 13h call added or removed**: every transfer these routines issue is
the same `dskf_disk_read` / `dskf_disk_write` / `dwf_dskw_*` call with the
same registers; what changed is who banks what round them. The clone's
window arithmetic (`clo_span`) divides the same numbers.

**What a successor must do before committing IN HAND**: `mm.py big` and
`mm.py mega` (read `relaxed` in rdiff's output: `clo_wr`'s `jz clo_ret` and
clo_wimg's `jc clo_start.*` must be short), `h/cmzh.py` x3 full, read
diskops.inc's changed routines once more top to bottom (especially
clo_wimg under clo_start, clo_imgrun's `.out`, clo_span), `nice make -j1`,
`small`, `emu`, `mega`, `tools/stkbalance.py` on both files base against
tip, `tools/os88ovlchk.py`, and SPEC.md 18.99 / 20.15 where they name
`cmz_fill`, `cmz_ins`, `cmz_room`, `cmz_tbit` as a count, `clo_want`,
`clo_wpos`, `clo_fadv` (grep). `tests/modkeep.py` lists scratch-tail labels
(none removed). `tools/os88lz.py`'s comments name cmz_ins / cmz_fill as the
model's counterparts: comments only.

## IDEAS (not built; estimates are est. and per kernel that assembles them)

### DISKOPS.DRV

1. **An inline-word near door for `call COLD_SEG:wm_cbd`** - `call dk /
   dw target` (5 bytes) where a site is `mov bp, X / call COLD_SEG:wm_cbd`
   (8; DMO_TAIL 9). Door, 14 bytes: `pop bp / inc bp / inc bp / push bp /
   mov bp, [cs:bp-2] / call COLD_SEG:wm_cbd / ret`. Sites in `.modl`:
   kern_small 28, kern_big 26, kern_mega 19 (diskmut.inc's DMO_CALL /
   DMO_TAIL, diskops.inc's CLO_KCALL, compress.inc's two). est. -70 small,
   -64 big, -43 mega IMAGE. Cold (one per directory operation). **The
   packed file is the judge**: modules ARE near-call-filtered now
   (`tools/os88mod.py`, `filt=True`), which msp2's door refusal predates -
   measure. Check: the flags the sites read after the call (the door's `inc
   bp` run BEFORE the far call, so CF survives), `mod_cfix`'s scan and
   os88rom's proof over the inline words, stkbalance's reading of `dw`, +2
   bytes of stack under DMO_CALL sites. Precedent: the API's rare cells
   (`call api_r / dw target`).
2. **diskmut.inc `dmo_e*` tail as a SKIPF2 chain**: `mov al, FERR_x /
   SKIPF2` x3, `mov al, FERR_PROT / cbw` before `dmo_estc` (every code <
   80h; `dmo_estc` is entered with AX whole from elsewhere, so the `cbw` sits
   above its label). 18 -> 12, est. -6 on all three kernels. Cold.
3. **diskmut.inc `dmo_scan1`**: `.live: clc / ret / .none: stc` ->
   CLC_OR_STC (-1). ZF is read only when CF = 1.
4. **`clo_line`'s seven `jmp .tail`**: read the listing for the near ones; a
   hub or moving the exit block. est. -3..-6. `.same` / `.nosrc` are two
   `mov si / jmp .tail` pairs.
5. **`clo_free`**: `mov ax,[clo_seg]` ... `mov dx,[clo_seg]` - hold it in a
   saved register (-1 big/small, +1 mega: needs an arm or another shape).
6. **`cmz_hash` inline at its two sites**: +15 bytes for ~-86 cycles a
   byte packed (a call and return a position, twice). A bytes-for-speed
   trade the other way: WANTS THE OWNER if anyone wants it.
7. **`cmz_probe` written into `cmz_pack`** (single caller): est. -9 and -43
   cycles a position, but `.send` / `.oend` must move above `.next` or two
   jccs relax (+3 each). Not tried.
8. **`cmz_jend`'s two-word compare**, `cmz_jexit`'s `xor cx,cx / xor dx,dx`,
   `cmz_jsusp` / `cmz_jdisp` / `cmz_jgo` `mov al, CLA_x / clc / ret` tails
   (near each other only in pairs): est. -1..-2 each.
9. **`clo_mount`'s `.cut` loop** and `clo_mruns`: read, nothing found;
   `.nohost` / `.badrun` / `.full` are `mov si, imm16` (no 3-byte skip
   exists on an 8086).
10. msp3/moddisk DEFERRED 1-2 (kern_mega: KSEG `.modl` arm's `ret 2` is
    DONE in the base; the ~95 single CSDO sites in compress.inc remain, est.
    -100 image, packed unknown).

### FSCHECK.DRV (`.modfs`; kern_big, kern_emu, kern_mega)

11. **KC as an inline-word door**: `KC X` is `push es / mov bp, X / call
    far [fsk_cold] / pop es` (9 bytes) at 18 sites; `call fsk_kc / dw X` is
    5, the door 15 (`pop bp / inc bp / inc bp / push bp / mov bp,[cs:bp-2] /
    push es / call far [fsk_cold] / pop es / ret`). est. -57 image; measure
    packed. The image is never written through CS (kern_mega): a read is
    fine.
12. **`mov ax, FSKE_x / jmp fsk_die`** at 12 sites (6 bytes each): `call
    fsk_dieb / db x` (4) with `fsk_dieb: pop bx / mov al,[cs:bx] / cbw`
    falling into `fsk_die` (5). est. -19. The duplicated `.bad` / `.bad2`
    hubs stay (jcc reach).
13. `fsk_rd0c` `xor ax,ax / xor dx,dx` -> `cwd` (-1).
14. `fsk_step`'s three `mov ax, FSKS_x / ret` -> `mov al, x / SKIPF2` chain
    + `cbw / ret` (-2).
15. `fsk_q`: `push ax / mov al,[es:P_QN] / cmp al,FSK_QMAX / pop ax` ->
    `cmp byte [es:P_QN], FSK_QMAX` (-2).
16. `fsk_qpop`: six `movsw` -> `mov cx,6 / rep movsw` (-1); `clc / jmp
    short .out / .none: stc` -> CLC_OR_STC (CF is 0 there already; callers
    read CF alone) (-3).
17. `fsk_ecopy`'s loop -> `.b: es movsb / loop .b` (-6, faster).
18. `fsk_name`: its stores by `stosb` (ES:DI, DF = 0 from fsk_entry's
    `cld`) (-8).
19. `fsk_fat` / `fsk_set`: two `.io: jmp fsk_ioerr` trampolines -> one (-3).
20. `fsk_dirent .deep_ok`: `mov si,[es:P_E] / mov bx,[es:P_L] / stc / ret`
    -> `stc / jmp` into `fsk_eback` past its `clc` (-8).
21. `fsk_delsys .badp`: four pops before `.bad` exist for stkbalance only
    (fsk_die unwinds from any depth). -6 if the gate takes a per-path
    marker; STKBALANCE-OK is per ROUTINE, so not as it stands.
22. `fsk_bt1` / `fsk_bs1` / `fsk_bc1` wrappers (9 bytes each): only if no
    caller holds SI across them - not checked.

### FORMAT.DRV, FILECP.DRV, FDLG.DRV

NOT READ (see below). vsp1/m-desk REFUSED 3 stands for the shared bodies:
`filecp.inc` / `fdlg.inc` outside their `%ifdef FCP_MOD` / `FDLG_MOD` arms
are the SAME source lines kern_big assembles into `.cold`, which is agent
`assoc`'s row this pass; whatever `assoc` takes there shrinks kern_small's
two modules too. Only the module-only arms (the headers, `FDENT`, the
epilogues, `.modpb` / `.moddb`, `fdb_kbtn`) are this row's.

## REFUSED

1. **A SKIPF2 chain over `mov ax, imm16`** (cmz_compress's `.worse /
   .nomem / .big / .already`, cmz_uncomp's `.rbad / .rplain`, cmz_pkg's
   refusals, clo_mount's `mov si` trio): the instruction is three bytes and
   no 8086 opcode swallows three. Only `mov al, imm8` tails chain.
2. **Sharing the literal's tail with the match's by a jump alone** (-5, +15
   cycles a literal): superseded by A.4, which makes the shared `.fill` the
   faster path for both.
3. **`cmz_probe`'s exit loading DX before the length test** (-2, +8 cycles
   on every position with no match): SKIPCX2 took the byte without it.
4. **The `xchg cx,[es:bx]` form of the chain insert** (-1 byte, +1 clock a
   position): hot, not neutral.
5. **`clo_gput` unbanked**: clo_extent and clo_geom's `.bad` hold AX across
   it; reordering costs what it saves.
6. **A different hash spelling** (`cmz_hash`): the table indices are the
   output's; nothing shorter computes the same 12 bits.

## READ / NOT READ

* READ closely, with callers: all of `compress.inc` (1-4093), all of
  `diskops.inc` (`.modl`, 298-3598, and its resident tail for context), all
  of `diskmut.inc`.
* READ once, ideas listed, nothing edited: `fsck.inc` 214-1900
  (`fsk_entry` .. `fsk_longok`).
* NOT READ: `fsck.inc` 1900-3185 (`fsk_treedone`, the scan / lost / sync /
  defrag phases, `fsk_move`, `fsk_save`, `fsk_link`, `fsk_nameis`);
  `ascw.inc` (all of it); `diskw.inc`'s `.modf` hunk (6568-7687); the
  module-only arms of `fdlg.inc` and `filecp.inc`.

## WANTS THE OWNER

None so far. (IDEAS 6 is a speed-for-bytes trade if wanted: +15 bytes of
DISKOPS.DRV for ~5% of a Compress.)

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **assoc - `fdlg.inc` / `filecp.inc` shared bodies**: see IDEAS, FORMAT /
   FILECP / FDLG. Every byte there is also a byte of kern_small's FDLG.DRV
   (13 bytes under its 3-granule line: 1,523 of 1,536) and FILECP.DRV.
2. **load / diskw - nothing resident can go yet.** If the wm_cbd door
   (IDEAS 1) lands, nothing resident changes either: `wm_cbd` stays.
3. **tools/os88ovlchk.py's `lods` waiver** (`; ovlchk: lods DS = <what>`)
   is used at five new sites in DISKOPS.DRV where DS is deliberately the
   source, the output block or the kernel. Its comment says the waiver is
   for kds_expand; the marker's rule (name the segment) is what these
   follow. Each was `mov al,[si] / inc si ; (DS, deliberately: os88ovlchk)`
   or the walk's hand-rolled compare.

## ROWS TO RUN (named, not run)

* The compressor (A, B): `lzcomp` (File > Compress byte for byte against
  the host's LZB), `lzbig`, `cz`, `czseq`, `czseqlose`, `czseqnone`,
  `czjoin`, `czto`, `czdos`, `rdcz`, `modstr`, `modkeep`; kern_mega:
  `megacz`, `megamod`, `megamodcache`, `mega-lzcomp`, `mega-czjoin`,
  `mega-czto`, `mega-modstr`; kern_small's Compress row (`grep -n
  'small.*comp\|lzsmall' tests/suite.py`).
* The cloner, Write Img, Mount Image (C): `diskclone` and every row
  `grep -n 'clone\|wimg\|imgmount\|mountimg' tests/suite.py` names;
  kern_mega `mega-diskclone`.
* `hotpar` (fast tier; no resident byte moves).

## DEFECTS FOUND

None in the base so far. Two things checked and found sound: cmz_pack's
`.late` second `cmz_tio` relies on DX = 0 after a cluster-sized READ_AT
(true: DX:AX is the bytes delivered, at most 16KB); `fsk_delsys .badp`'s
pops are for stkbalance, not for correctness.
