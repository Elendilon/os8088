# Kernel size pass 25: diskw (the FAT write path)

The **diskw** agent's record (RESIDENT). Owned: `kernel/diskw.inc` outside its
`section .modf` hunk (base lines 1-6567 and 7687-8148). Branch `ksp25-diskw`,
base `f04724c0a` (the brief, build number 897). Every figure is ASSEMBLED
(`/home/user/ksp25/bin/secs.py --diff`, `tools/os88rdiff.py kernel f04724c0a .`)
unless it says est.

**This note was first written at the coordinator's CHECKPOINT, before the
batch below was gated**; the sections say which state each thing is in.

No ABI moved: nothing under `apps/` or `drivers/` is edited, no `OSAPI_*`
contract, no structure a package reads, no file format. `.text` is unchanged
on every kernel, so `os88megaseg`'s overhead does not move (`.bss` is -2 on
kern_big and kern_mega alike).

## LANDED (2027-01-01, landing agent land-a) - supersedes IN HAND

All 34 items of TAKEN landed as written. Assembled (`secs.py`): **kern_big
-174** (`.cold` -172, `.bss` -2), **kern_small -136** (-134, -2), **kern_emu
-174**, **kern_mega -205** (-203, -2). Every hunk was re-read.

The harness is complete: every routine the checkpoint named as worth one now
has one, base's bytes against the tip's, 0 differences everywhere on
kern_big, kern_small and kern_mega - the data walk, `dskw_setfat`,
`dskw_flush_x` over every range with bottom <= top (4,000 cases: the 17
differences were the unreachable inverted range), `dskw_gate`, `dskw_commit`,
`dskw_ent_store`, `dskw_find`, `dskw_name83` / `dskw_char_x`,
`dskw_dotents`, `dskw_dfree_x`, `dskw_pmask`, `dws_hmine`, and
`dskw_wabody` and `dskw_read_at_x` (2,500 each a kernel; on kern_small
through a copy that skips the cells it has not got). By reading only:
`dskw_rbody`'s `.pair` (9), `dskw_rmbody_n83` (17), `dskw_fsop` / `dskw_fsstat`
(14, 15) and kern_mega's above-1MB steps (34). Gates: the four makes (fast
tier, hotpar, kern_dos inside `make`), stkbalance 0 unbalanced, checkdocs.

## BASE AND TIP

| kernel | `.cold` base -> tip | `.bss` base -> tip | resident delta |
|---|---:|---:|---:|
| **kern_big** | 37,461 -> 37,289 (**-172**) | 5,017 -> 5,015 (-2) | **-174** |
| **kern_small** | 20,443 -> 20,309 (**-134**) | 2,795 -> 2,793 (-2) | **-136** |
| kern_emu | 37,325 -> 37,153 (**-172**) | 4,985 -> 4,983 (-2) | **-174** |
| **kern_mega** (all sections 129,818 -> 129,613) | 50,162 -> 49,959 (**-203**) | 5,240 -> 5,238 (-2) | **-205** |

Every other section is unchanged on all four (`.text`, `.lowbss`, `.vga`,
`.mega`, `.ovl`, `.boot2`, `.boot3`, every module image). `KERN_SIZE` and
`MEGA_RESIDENT` do not move (no rung crossed; the bytes are the point).

**Hot parity**: every pinned `.cold` routine (`lz_lz4`, `lz_lzb`, `dsk_xfer`,
`dsk_runcap`, `dsk_next_clus_x`) sits BEFORE `diskw.inc` in `.cold`, and
`.text` does not move, so no hot routine shifts. The `.bss` cut is an even 2
(`dskw_take`), so every `.bss` word after it keeps its parity. The `.cold`
tail after `diskw.inc` (loader, files, filecp ...) shifts by -172/-134/-203:
even on every kernel.

## TAKEN (the one batch; see IN HAND for its gate state)

Bytes are big / small / emu / mega, `.cold` unless said. Tier: every item is
per file operation or per cluster of a transfer (H3/H4); none is on khp1's
H1/H2 lists. **No item adds, removes or reorders an `int 13h` call** - the
walk harness below compares the whole transfer trace.

| # | where | change | bytes | speed |
|---|---|---|---|---|
| 1 | `dskw_xclus`, `dskw_last_p`, `[dskw_take]` | `dskw_last_p` (17 bytes, called twice a cluster) is gone. The take's own compare with `[dskw_rem]` is its first half, so the take asks `[dskw_tail]` there in CF (`adc cx, -1`); `.tail` subtracts the take first and only the file's LAST take does the run flush and the partial sector. The take lives in DX (nothing between spends DX), so `[dskw_take]` (`.bss` 2) is gone | -27, `.bss` -2, all four | ~-150 clocks a cluster (two call/ret pairs, four memory operands) |
| 2 | `dskw_runadd` `.newrun`/`.append` | `[dskw_rlba]` is stored ahead of the cap, so the cap is still in AX at `.append` where it IS the room; the in-run arm's `cmp` is a `sub`. `mov ax,[rcap] / sub ax,[rlen]` went | -7 all | faster |
| 3 | `DSKW_SECS127` (macro; `dskw_runadd` inline, kern_mega's `dskw_runmax`) | `mov al,ah / shl ah,1 / sbb al,0 / cbw` for `mov cl,8 / shr ax,cl / cmp al,128 / jb / dec ax` | -2 all | ~-45 clocks a new run |
| 4 | `dskw_rdata` | `xor ax,ax` and two register stores for `mov byte [m],0` + `and word [m],0` | -2 all | |
| 5 | `dskw_size32` | sectors = bits 9..24 of count+511: a byte move and one `rcr` for the nine-turn 32-bit shift loop; CX = the tail is now an OUTPUT | -4 all | ~-250 clocks a call |
| 6 | `dskw_wabody.strict` | `jcxz .loose` out of item 5's CX for `cmp word [dskw_tail],0 / je` | -5 all | |
| 7 | `dskw_wone`/`dskw_rone` | the `push si`/`pop si` of both kept SI for nobody (the walk and its three bodies never read it); `dskw_wone` FALLS INTO `dsk_wr1_clba` (moved to follow it) where it called it and returned | -6 (wone), -2 (rone) all | |
| 8 | `dskw_czexp` | `SKIPAL1` over `.bad: stc` for the second `pop ds / ret` (non-mega) / the `jmp short .fin` (mega) | -1 all | |
| 9 | `dskw_rbody` `.read_done` | `call dskw_czknow.judge` for its three instructions written again; ONE `mov ax,[bx] / mov dx,[bx+2]` for the two answers (`dskw_len`/`dskw_uz`, adjacency asserted); `.fsdata`'s `push bp`/`pop bp` kept a BP the body clobbers anyway | -10 big/emu/mega, -8 small | +~40 clocks a whole-file read |
| 10 | `dskw_gate` | `pop di / call dskw_mounted / push di` for a second copy of `dskw_mounted`'s opening (held-stream gate, mount test, redirected test). A refusal drops `dskw_mounted`'s return and the next word is then the body's caller's | -10 big/emu/mega, -2 small | +~70 clocks a delete/mkdir/rmdir |
| 11 | `dskw_dfree_x` | the refusal is asked before CX is banked and is `dskw_wck.nodisk` (kern_small keeps a `ret` of its own); `mul bx` for `mov dx,bx / mul dx`; kern_mega's `.f32` through CX | -8 big/emu, -3 small, -9 mega | |
| 12 | `dwf_dskw_vstat` | `xchg bx, ax` for `mov bx, ax` | -1 (not small) | |
| 13 | `dskw_pmask` | the species test in AL alone (`not al / test al, DSKW_SYSAT`), no BX bank | -5 (not small) | |
| 14 | `dskw_fsstat` | `jnz dskw_wbody.prot` for its own `mov ax, FERR_PROT / stc` | -4 (REDIR: big/emu/mega) | |
| 15 | `dskw_fsop` | moved beside `dskw_relold`: `jnc dskw_relold.sync / ret` for `jc / call dskw_sync_x / clc / ret`. **Flags beside CF differ on success** (the driver's now, `dskw_sync_x`'s before); no caller and no cell contract reads one | -4 (REDIR) | |
| 16 | `dskw_dotents` | `dskw_now` first, then `dskw_zerobuf`, so `mov cl, 10` (CH = 0); the second dot stored off DI while DS is LOW_SEG | -3 all | |
| 17 | `dskw_rmbody_n83` scan | `mov ax,[es:si]` and `cmp ah` for two byte loads | -3 (not small) | faster |
| 18 | `dskw_dirgrow` | `mov ax,[DSKW_FNONE] / inc ax / jnz .ret`. **CF = 0 at entry is now part of its contract**: all four callers arrive straight from an equal `cmp ax, FERR_NOENT` | -2 all | |
| 19 | `dskw_find` | `.free` falls into `.next` and `.endmark` into `.noent` (two `jmp short` went) | -4 all | faster |
| 20 | `dskw_ent_store` zap | DI is already the next slot after the entry's `rep movsw`: `cmp di, dsk_secbuf+512 / jae / mov byte [es:di],0` | -10 all | |
| 21 | `dskw_commit` | the folder flag is read ONCE into BL (spent with `xchg` on kern_big); ARCHIVE/DIRECTORY is one store at `.patch` | -9 big/emu/mega, -8 small | |
| 22 | `dskw_setfat` | FAT12's arm ORs into SI and shares FAT16's store (-3); the dirty range grows in ONE pass, `dskw_dirty` (25 bytes, called twice an entry) written in (-2) | -5 all | ~-100 clocks a FAT entry |
| 23 | `dskw_flush_x` | offset first (`sub bx,ax / ja / neg bx`), then `offset + count > [dsk_fatwn]`; `.stale` is `call dskw_rdata.corrupt` | -3 big/small/emu, -1 mega | |
| 24 | `dskw_name83` | the `xor cx, cx` after `loop .pad` | -2 all | |
| 25 | `dskw_char_x` | the symbol scan tests the terminator after the step | -2 all | faster |
| 26 | `dskw_clbytes` | `mov ah,[dsk_spc] / mov al,0 / shl ax,1`; its two callers here use its ZF (`test ax, ax` went twice) | -5 all | ~-60 clocks |
| 27 | `dskw_read_at_x` | DX is the size's high word still at the take (`mov dx,[dwr_sz+2]` went); `mov dl,dh / shr dl,1` for the nine-place shift (same size, -44 clocks) | -4 all | faster |
| 28 | `dwf_dskw_read_seq` | the exit's `clc` (CF = 0 proved on every way down; `dwr_seed32` documented flag-free); `.mbad`'s `stc` | -2 big/emu, -2 mega | |
| 29 | `dws_commit` `.lost` | `mov al, FERR_IO` (AX = 0 out of the `inc`) | -1 (WSEQ) | |
| 30 | `dws_hmine` | `mov ax,[dws_hd0] / inc ax / jnz / inc ax` | -2 (WSEQ) | |
| 31 | `dskw_wabody` | `.have` through AX + `lea ax,[bx-1]` (-2); the owned size as `(size + mask) & ~mask` (-5); `.div` is `call dwr_cidx` where it is built (`DWR_CIDX_W`: -3, big/emu); `.trunc`'s `dec si / jz` (-1) and `dec dx` for `mov dx, 0FFFFh` (-2, non-FAT32); `inc`/`dec byte [dsk_chwr]` (-2); `.same`'s `jmp short .zret` (-1); kern_mega's `.tbad` relay gone | -23 big/emu (with 6), -16 small, -19 mega | |
| 32 | `dskw_append_x`/`dskw_write_at_x`/`dskw_wat` | moved in front of `dskw_write_x`: `jmp short dskw_wrp` | -1 all | |
| 33 | kern_small `dskw_dirb` | `call dskw_mounted` IS its gate (kern_small has no held stream and no redirected volume; an `%error` holds that) | -9 small | |
| 34 | kern_mega arms | `dskw_walk32` `.hi` (`sub word [skh],1 / jnc .step / clc`, -5); `dskw_offdiv` (`or ax,[dskw_skh]`, -2); `dskw_rawhi`/`dskw_rawsthi` through `dsk_is32` (-4); `dskw_tolo` (`mov cx,15 / cmp cx,dx / jc`, -5); `dskw_hileft` SKIPF2 (-1); `dskw_hin1` (-2); `dskw_hinext` `jcxz` (-2); `dskw_hiseg` (no selector push, `dec byte [dskw_hi]`, -5); `dwr_hot32` `CLC_OR_STC` (-2); `dskw_alloc32` banks no SI (-4) | -32 mega | |

(The per-routine sizes are in `os88rdiff`'s output; kern_big's changed list at
the checkpoint: `dskw_pmask` 35->30, `dskw_dfree_x` 33->25, `dwf_dskw_vstat`
25->24, `dskw_gate` 23->13, `dskw_dirgrow` 54->52, `dskw_dotents` 69->66,
`dskw_rmbody_n83` 103->100, `dskw_fsop` 10->6, `dskw_fsstat` 18->14,
`dskw_runadd` 128->119, `dskw_last_p` 17->gone, `dskw_rbody` 292->282,
`dskw_rdata` 40->38, `dskw_xclus` 107->97, `dskw_czexp` 55->54, `dskw_size32`
43->39, `dskw_clbytes` 10->9, `dskw_read_at_x` 290->284, `dwf_dskw_read_seq`
230->228, `dws_commit` 84->83, `dws_hmine` 10->8, `dskw_wat` 11->10,
`dskw_wabody` 562->539, `dskw_commit` 174->165, `dskw_find` 123->119,
`dskw_ent_store` 88->78, `dskw_setfat` 103->123 with `dskw_dirty` 25->gone,
`dskw_flush_x` 98->95, `dskw_wone` 33->27, `dskw_rone` 33->31, `dskw_name83`
68->66, `dskw_char_x` 40->38.)

### THE int 13h BAR

| scenario | before | after | how it is known |
|---|---|---|---|
| a whole-file read or write (`dskw_rdata`/`dskw_wdata`), any cluster size, buffer anywhere against a DMA page, contiguous or fragmented chain, a partial last sector | N transfers | the same N, same LBA, count and ES:BX each, same staged sectors | the walk harness, 2,900 scenarios on three kernels, 0 differences |
| the same with the k-th transfer failing, a cluster the geometry refuses, a chain ending early, the allocator refusing | stops at the same transfer with the same AX | the same | the same harness (535 failing scenarios) |
| a FAT flush (`dskw_flush_x`) | FAT1 (+FAT2): one write each | the same writes | `fat.py flush` (see IN HAND for its 17 rows) |
| delete / mkdir / rmdir through `dskw_gate` | `dws_gate`, the mount test, then the body | the same, in the same order (`dskw_mounted` runs them) | reading |
| kern_small New Folder/Rename/rmdir/tree on a shut gate | 0, `FERR_NODISK` | 0, `FERR_NODISK` | reading (`dskw_mounted` is the bare test there) |

## IN HAND (at the checkpoint)

* **One uncommitted batch, all of TAKEN above, in `kernel/diskw.inc`.** It
  ASSEMBLES on all four kernels (the figures in BASE AND TIP). Saved as
  `/home/user/ksp25/handoff/diskw-wip.patch` (against `f04724c0a`), with the
  unicorn harness beside it in `/home/user/ksp25/handoff/diskw-harness/`
  (`harness.py`, `walk.py`, `fat.py`, `lst.sh`: `lst.sh <tag>` assembles the
  four kernels with listings into `/home/user/ksp25/scratch/diskw/<tag>/`,
  and the harness runs a routine out of `base/` and `<tag>/` side by side).
* **Proved by harness so far** (base kernel's bytes against the tip's, stubs
  modelling the disk, the FAT and the allocator; two planted breaks in
  `dskw_xclus` - `adc cx,-1` -> `adc cx,0`, `sub [rem],dx` -> `add` - both
  went red): items 1-4 and 7 (the data walk: kern_big 1,500 scenarios,
  kern_small 700, kern_mega 700, 0 differences in trace, answer, advancing
  cells and the caller's buffer), 5 (`dskw_size32`: 6,525 counts including
  every boundary, CF/tail/rem identical and CX = tail), 22 (`dskw_setfat`:
  4,000 cases, FAT12 odd/even, FAT16 with the kept free count, the window
  refusing; registers, dirty range and FAT bytes identical), 26
  (`dskw_clbytes`: all 256 spc, AX and ZF), 13 (`dskw_pmask`: all 768 attr x
  writer), 30 (`dws_hmine`: 45 cases).
* **`dskw_flush_x` (item 23): 17 of 3,000 cases differ, all with
  `[dsk_fatd1]` BELOW `[dsk_fatd0]`** - a dirty range no code can make
  (`dskw_setfat` keeps bottom <= top, `dskw_fatclean` is FFFFh/0). There the
  base WRITES a wrapped count (65,477 sectors) and the tip refuses `.stale`.
  To be re-run with that state excluded; if any reachable case differs, item
  23's first half (-2) is reverted.
* **Proved by reading only** (each caller read; harness not yet written):
  6, 8-12, 14-21, 24, 25, 27-29, 31-34. The ones worth a harness before
  trusting: 21 (`dskw_commit`: the attribute store moved), 31 (`dskw_wabody`:
  owned-size arithmetic, `dec dx`, `dwr_cidx`), 10 (`dskw_gate`), 9
  (`dskw_rbody`'s tail), 20 (`dskw_ent_store`).
* **Not yet run**: `make`, `make small`, `make emu`, `make mega`, the fast
  tier, `stkbalance`, `checkdocs`, kerndos (`DOS.O88` assembles `diskw.inc`:
  it builds inside `make`).

## IDEAS (not built; est. unless said)

1. **`[dskw_fop]` as the transfer routine's address** (`dskw_flushrun`'s
   `cmp / je / call / jmp / call` becomes `call [dskw_fop]`): est. -4 `.cold`,
   +1 `.bss` on every kernel. The setters grow (+2 `dskw_wdata`, +3
   `dskw_rdata`), `dskw_xclus.t1fail` and `dskw_one` compare a word (+1
   each). The `.bss` byte makes the cut ODD, which moves every `.bss` word
   behind it: pair it with another odd `.bss` byte or leave it.
2. **`dskw_hinext`'s two window steps as one** (kern_mega, est. -7):
   `lsl ax,[dskw_wseg] / shr ax,4 / inc ax / call dskw_hisub` for the
   `inc ax / jz .w ... call dskw_hicarry` pair. Identical only while a
   window's limit+1 is a paragraph multiple (the routine's own comment says
   it is); a WIN16 byte-exact window whose transfer overruns it would step
   differently. Needs `mega_segf`'s SEG_SUB/`mega_bclip` limits read.
3. **`dskw_mounted`'s and `dskw_stat_x`'s `stc`** (-1 each, all kernels):
   both refusals arrive from `cmp byte [dsk_mntok], 1 / jne`, which is CF = 1
   when the byte is 0. Needs `[dsk_mntok]` proved 0 or 1 at every writer
   (disk.inc 1785, 2245, 3881, 4479, 5371, 5373; hiber.inc 5212; the
   push/pop pairs in disk.inc 1872 and loader.inc 926) - they all look it.
4. **`dskw_read_at_x.rdend`** (-1): `mov ax, FERR_IO / jc / mov ax,[dwr_take]
   / xor dx, dx`. REFUSED here: it leaves DX unspecified on the FERR_IO
   answer, where it was 0 - observable by a package.
5. **`dskw_find`'s `clc` after `call dskw_hit`** (-1): CF is 0 out of
   `dsk_copy_in_x` today (`dskw_here`'s `sub`, then moves), but that is
   disk.inc's body to keep so.
6. **`dskw_rbody`'s KB saturation** (`.big`: `cmp dx,3FFh / jb .kb / mov dx,
   0FFFFh / jmp short`): no smaller form found; est. 0-2.
7. **`dskw_wbody`'s two `call dskw_norm`** (REDIR kernels, est. -3): one call
   ahead of `dskw_mounted`'s ZF test would need the flags kept across it.
8. **`dskw_commit`'s zero loop** (`mov [di],ax / inc di / inc di / loop`):
   `rep stosw` with ES = DS is -1 if the routine's `push es` is hoisted
   above it; check `dskw_copy11` and `dskw_take_slot` do not mind ES = DS.
9. **`dskw_ent_store`'s parameter in CX** (WSEQ kernels, est. -1): the
   tail/whole selector held in CX (CL = words, CH = offset) needs no
   `push bx`/`pop bx` round `DSK_RD1D`; the tail entry pays one push.
10. **`dskw_hzwalk`'s refusal tails** (kern_mega): every arrangement priced
    came out at 18 bytes, the base's.
11. **`dskw_hzfill`'s second `mov cx, 8000h`** (kern_mega, -3 if
    `mx_lcopyf` keeps CX - mega.inc's, not read).
12. **`dskw_clok`'s FAT32 door through `dsk_is32`** (kern_mega, -2): per
    cluster in `dskw_walk32`, +~40 clocks a link; disk.inc's own note keeps
    the compare inline there. Left.
13. **`dskw_setfat` on `kentc_si`** (-2 all): +95 clocks twice a cluster.
    REFUSED (the ladder's own rule: never per cluster).
14. **`dskw_free_chain`'s `xor dx, dx` out of the loop** (0 bytes, -3 clocks
    a cluster): `dsk_next_clus_x` and `dskw_setfat` keep DX.
15. **The far entries** (`dwf_dskw_delete` ... `dwf_dskw_mkdir`): a shared
    `call dskw_wrap7 / retf` tail was priced at -10 and is NOT available -
    `dskw_delete_x`, `dskw_mkdir_x`, `dskw_rename_x` (files.inc 6973),
    `dskw_dfree_x`, `dskw_read_x` and `dskw_stat_x` all have near callers in
    other files, and kerndos near-calls every one.
16. **`dskw_dotents`' FAT32 arm** (kern_mega): five `mov [es:abs], ax` at 4
    bytes each; no shorter addressing found.
17. **`dskw_wck`**, **`dws_hswap`**, **`dskw_refat`** (three `mov` immediates
    that must keep every flag), **`dskw_now`**, **`dskw_alloc`'s FAT16
    scan**: read closely, nothing found.
18. **`dwf_dskw_write_seq`**: `.ckpt`'s `call dws_commit / jc .out` repeats
    `.cold`'s; no arrangement saves a byte. `mov byte [dws_flg], 0` at `.out`
    must keep CF.
19. **`dskw_wabody.trunc` through `dwr_cidx`** (big/emu, est. -1): the
    32-bit guard needs DX before the division; not built.

## REFUSED

* Items 4, 13 and 15 above, for the reasons there.
* `dskw_mounted` as kern_big's `dskw_dirbody` gate: ksp21's refusal stands
  (it would commit a held stream before the module load).
* The defensive `cld`s (`dskw_dotents`, `dskw_zerobuf`): the owner's standing
  decline.
* `lea` through a LOW_SEG label (`dskw_here`, `dskw_ent_store`): SPEC.md
  2.1's rule, and NASM cannot negate the relocation.
* `dskw_wdata`/`dskw_mkclus` sharing their "allocator refused" tail: the two
  roll back differently, and the shared form would add a FAT re-read to a
  disk-full New Folder.

## READ / NOT READ

READ CLOSELY, every routine with its callers (grep over `kernel/`, `kerndos/`,
`apps/dos/`, `drivers/`, `tests/`, `tools/`): all of `diskw.inc` outside
`.modf` - base lines 1-6567 and 7687-8148. Other files read only for
contracts: disk.inc's `dsk_rd1*`/`dsk_wr1*`/`dsk_armp`/`dsk_copy_in_x`/
`dsk_ncopy`/`dsk_is32`/`dsk_next_clus_x`, clu.inc, diskmut.inc's calls in,
mega.inc's `mega_s2segc` and SEG_SUB, wm.inc's `wm_cbd`.

NOT READ: `.modf` (m-disk's), `ascw.inc`, and mega.inc's `mx_lcopyf`,
`mega_kaimf`, `mega_bclip` (ideas 2 and 11 need them).

## WANTS THE OWNER

None.

## WANTS AN ABI BREAK

None found beyond `ABI-BREAK-LIST.md` C2 (`OSAPI_FILE_APPEND`), which stands.

## CROSS-FILE

* **m-disk (`diskmut.inc`, DISKOPS.DRV)**: `dskw_dirgrow` now REQUIRES CF = 0
  at entry (item 18). `dmo_mkbody` calls it straight after `cmp ax,
  FERR_NOENT / jne .fail`, through `DMO_CALL` (`mov bp` and `wm_cbd`'s
  `call bp / retf`, which write no flag) - correct as it stands; keep the
  compare adjacent. `dskw_gate` now clobbers DI on its refusal too (the
  tree's `dmo_rmbody` reaches it through `dskw_rmbody`; nothing there holds
  DI).
* **disk-a / disk-b (`disk.inc`)**: `[dsk_chwr]` is stepped with `inc`/`dec`
  by `dskw_wabody` - keep those two its only stores. `dsk_wr1_clba` is now
  the fall-through end of `dskw_wone` (still a routine for `DSK_WR1D
  dskw_clba`'s other two sites). `dskw_dfree_x` and `dskw_fsstat` jump to
  `dskw_wck.nodisk` / `dskw_wbody.prot`. Idea 3 needs `[dsk_mntok]` kept to
  0/1.
* **assoc (`filecp.inc`)**: `dskw_clbytes` no longer spends and restores CX,
  and answers ZF; its two `FCPX dskw_clbytes` sites read AX alone.
* **load (`mod.inc`) / drv**: `clo_need`, `dskw_fmt_load` and `fm_fmt_drop`
  are still three copies of `push ax / mov al, ID / call mod_need|mod_drop /
  pop ax / ret` (ksp21's note; `mod_needi` refused in pass 18).
* **coordinator**: the `.cold` tail behind `diskw.inc` moves by an EVEN
  amount on every kernel at this tip.

## ROWS TO RUN (named, not run)

* The data walk (items 1-7): `dskwstage` (it breakpoints `dskw_xclus.stg`),
  `wseq`, `wseqheld`, `wsequnclosed`, `wseqinter`, `wseqdeleted`, `wseqcut`,
  `wseqioerr`, `wseqfull`, `viddisk`, `viddiskfd`, `bigsave`, `lzbig`
  (breakpoints `dskw_wabody.trunc`), `lzship`, `lzload`, `pkgbig`, `dirwsize`,
  `appdata`, `fcpcopy`, `fcpapi`, `fcpsmall`, `fcproom`, `hddcp`, `kdhdd`,
  `kdcylrun`, `xtmp3eng`, `czseq`.
* Directory operations and the gate (10, 16-21, 33): `diskmut`, `imgswap`,
  `stiknote`, `stiknotesmall` (BR-60's growth: `dskw_dirgrow`), `dosdir`,
  `dosdirsw`, `dosfcbwr`, `pxfolder`, `fdswap`, `imgmount`, `rdmount`,
  `fcpsmall` (kern_small's `dskw_dirb`), `small128`.
* The FAT (22, 23): `fatwpin`, `bigvol`, `zipfree`, `cpnameshdd`, `fsckdisk`,
  `fsckhd`, `dosfull`.
* READ_AT / READ_SEQ / WRITE_SEQ (27-31): `xtmp3xt`, `dosbar`, `thewire`,
  `wseq*` above, `lzbig`.
* The redirected volume (14, 15): the `doscable`/NET.DRV and ZIP rows
  (`zipfree`), `rdmount`.
* Compression hint and the read's tail (8, 9): `lzfile`, `lzdrv`, `lzship`,
  `lzship-lzb`, `lzbig`, `assocflush`.
* kern_mega (34 and every shared item): `fat32`, `fat32big`, `megahuge`,
  `megahpk`, `megagbpk`, `megacz`, `megacurdisk`, `megapaint`, `megasheet`,
  `mega8088`, `mega-fcpcopy`, `mega-wseqfull`, `mega-wseqcut`,
  `mega-wseqioerr`, `mega-dosdir`, `mega-imgswap`, `mega-bigvol`,
  `mega-lzfile`, `mega-pkgbig`; `box-*` twins where registered.
* kerndos (it assembles `diskw.inc`): `kerndos`, `dosfcb`, `dosfcbio`.
* fast: `hotpar`, `stkbalance`, `asmrules`, `kdfar`, `kernmods`.

## DEFECTS FOUND

* **Latent, not fixed (no behaviour change taken)**: `dskw_flush_x` at the
  base, handed a dirty range whose top is below its bottom, writes a wrapped
  sector count (the harness: 65,477 sectors to FAT1 and FAT2). Nothing in the
  tree can produce that range, so it is a missing guard, not a bug anybody can
  meet; item 23's form refuses it as `.stale`.
* `dskw_runadd`'s header said "CF=1 ... AX = FERR_*"; AX is not a code there
  (the caller maps it). Comment corrected.
