# Kernel size pass 25: boot

The boot agent's record: `boot/`, `kernel/boot3.inc`, `bootprof.inc`,
`splash.inc`, every `.boot2`/`.boot3`/`.boot3b`/`.boot3m` hunk in any kernel
file, and kmain's boot-once order. Branch `ksp25-boot`, base `f04724c0a`.
The brief is [BRIEF.md](BRIEF.md).

**These bytes are BOOT-ONCE, not resident.** They are disk bytes, blob
sectors and `int 13h` calls before the first picture. Every figure below is
ASSEMBLED, from the shipped (`-DKZIP`) arm, which is what the blob guard
measures: `secs.py`'s `boot2` column is the NOKZIP arm and reads 198 bytes
less on every kernel (LESSONS.md section 2).

**This note was written at the owner's checkpoint, before the pass ended.**
A successor starts from IDEAS: about 350 bytes of blob and an unread
`.boot3`/`.ovl` are still in it.

## LANDED (2027-01-01, landing agent land-a) - supersedes IN HAND

Items 1 to 5 of TAKEN landed as written, SPEC.md 2.9.14.2 with them. All
boot-once; no resident byte moved on any kernel. NOKZIP arm (`secs.py`):
`.boot2` -25 / -248 / -25 / -25 and `.boot3` / `.ovl` as the table below.
kern_small's blob is SIX sectors. Every hunk was re-read.

Two host readers took kern_big's blob length for kern_small's and had to be
taught: `tools/os88layout.py`'s `boot2_pad()` answers from an arm's own
equates when given them, and `tests/unit/t_api_abi.py` and
`tools/os88cells.py` pass theirs (`api-abi` went red with 262 failures, which
is how it was found; green on all four kernels after).

Proved: the loader harness on the REBUILT images, base against tip, `int 13h`
reads listed - small360 and small720 (CGA, 8088) 9 -> **8**, small360 on a
Hercules with 128KB 9 -> 8, os8088-360 (CGA) 13 = 13, os8088 (VGA) 8 = 8; in
every case the expanded kernel equals `kernel.bin` but for the words stage 2
writes, `boot_cylrun` is the same and the framebuffer is identical. Gates:
the four makes (fast tier: `blobruns`, `canary`, `blobbodies`, `bootfloor`,
`resident`, `api-abi`), stkbalance 0 unbalanced, ovlchk, checkdocs. No kernel
was booted: ROWS TO RUN is what does that, kern_small's first.

## BASE AND TIP

`.boot2` / `.boot3` / `.ovl`, KZIP arm (`/home/user/ksp25/handoff/
boot-harness/kasm.py`, which assembles each kernel with its own
`kernel.kz.json` numbers and reads the map):

| kernel | base | tip | delta |
|---|---|---|---|
| kern_big | 3,469 / 7,972 / 2,101 | 3,444 / 7,962 / 2,101 | **-25 / -10 / 0** |
| kern_small | 3,202 / 1,937 / 1,484 | 2,954 / 1,885 / 1,446 | **-248 / -52 / -38** |
| kern_emu | 3,465 / 8,062 / 2,073 | 3,440 / 8,052 / 2,073 | -25 / -10 / 0 |
| kern_mega | 3,361 / 6,230 / 3,270 | 3,336 / 6,220 / 3,270 | -25 / -10 / 0 |

No resident section moved on any kernel (`.text`, `.bss`, `.cold`, `.lowbss`,
`.vga`, `.vgabuf`, `.mega` identical): nothing here is a resident saving.

**What the bytes bought, on kern_small: a blob SECTOR and an `int 13h`.**

| kern_small | base | tip |
|---|---:|---:|
| blob (`BOOT2_SECS`) | 7 sectors | **6** |
| stage 1's calls for the blob, small360 and small720 | 2 (6 + 1) | **1** (6@C0H1S4) |
| the whole loader's `int 13h` reads, small360, 8088 | 9 | **8** |
| `KERNEL.SYS` | 52,560 bytes, 103 sectors | **52,048 bytes, 102 sectors** |
| blob's address | 0x10000 (lifted onto the page) | 0xF200 (under it) |

kern_big, kern_emu, kern_mega: blob 7 sectors (115 -> 140 bytes free on
kern_big), `KERNEL.SYS` sectors and every call count unchanged.

## TAKEN

All of it is one batch (see IN HAND for its state).

1. **kern_small's blob carried 223 bytes no kern_small machine can run**
   (`vidsel.inc`'s `.boot2` hunk, `splash.inc`). `ovl_spl_msg_cfg`,
   `ovl_spl_msg_boot`, `ovl_spl_msg_drv`, `spl_mnum`, `spl_s_drv`,
   `spl_s_cfg`, `spl_s_boot`, `spl_reset` and `ovl_spl_redraw` are reached
   only from `drv_boot_x`'s real body, which is `%ifdef OS88_DRIVERS`
   (kern_big's). kern_small's `drv_boot_x` is a one-byte `retf`. They are
   gated on `OS88_DRIVERS` now, and `SPL_MRET` (a `ret` kept "byte for byte"
   for callers that did not exist) is a plain `retf`.
   kern_small `.boot2` **-223**; the other kernels byte-identical.
   Proof: a rename-and-assemble scan
   (`handoff/boot-harness/dead3.py`: every top-level label in the boot
   sections renamed at its definition, and NASM asked which names it then
   misses) finds no reference on kern_small and does on the other three;
   the callers were then read (`driver.inc` 6084, 6196, 6279, 6316, all
   inside `drv_boot_x`).

2. **`BOOT2_SMALLSEC` is back: kern_small's blob is SIX sectors**
   (`kernel.asm`'s `BOOT2_SECS` block, the Makefile's knob-sector block,
   `tests/unit/t_blobruns.py`'s two small rows, ratcheted 2 -> 1). Both
   kern_small disks put `KERNEL.SYS` at LBA 12, so six sectors are the rest
   of the first track and stage 1 reads the blob in ONE call; seven were
   6 + 1, a whole `int 13h` to move one sector. Stage 2 stays at 7 calls.
   `tools/os88ksig.py` chooses the canary for the arm's own blob length
   (`KSIG_OFF` 4096 -> 4608 on kern_small: memory sector 9, the same file
   sector), so `t_canary` is green. A knob on kern_small nets seven again.
   Proof: the unicorn loader harness (below) boots `small360.img` end to
   end on an emulated 8088 from the boot sector: 9 reads -> 8, the kernel
   image at `KERNEL_SEG` equal to `kernel.bin` but for the words stage 2
   writes, `boot_cylrun` 18 (canary passed), the framebuffer identical with
   the clock frozen. Broken on purpose: `t_blobruns --sectors 7` goes red
   on both small rows.

3. **kern_small's `.boot3` had two KGO hops** (`desk.inc`'s B3SECT hunk).
   `KGO_PAIR bvw` dated from when `bvw_rowcalc` lived in the blob; since
   BOOT3-PLAN wave 5 the same section carries `KGO_PAIR b3` (boot3.inc) for
   `kbm_adopt`. `BDRC` calls `b3_cgo` and the second pair is gone.
   kern_small `.boot3` **-52**.

4. **`clk_bcd` by AAD, and gated on `OS88_RTC`** (`clock.inc`). Seven adds
   were `AH * 10 + AL`; both `jae`s arrive at `.bad` with CF = 0, so one
   `cmc` answers for both paths. `.boot3` **-10** on big/emu/mega. Its
   callers are all inside `%ifdef OS88_RTC`, so kern_small, which has no
   rung, no longer assembles it: `.ovl` **-38** there.
   Proof: unicorn, all 65,536 AX values against the base kernel's own
   bytes, comparing AX, BX, CX, DX, CF and SP: 0 differences; with the
   `cmc` NOPed the harness reports a difference (`t_bcd.py`).

5. **`vid_detect` falls into `bvs_apply`, and banks ES alone**
   (`viddet.inc`, `splash.inc`). It pushed and popped eight registers;
   both callers (`spl_chrome`, whose contract spends all of them, and
   `vid_init`, whose one caller is `kmain_o` between two calls) read none
   back: -14. Both callers made `BLOBCALL bvs_apply` next, so the probe now
   sits directly above the `VID_APPLY bvs` expansion and falls into it: its
   `retf` and the two BLOBCALLs go, -9. `vid_init`'s `push bp`/`pop bp`:
   -2. `.boot2` **-25 on every kernel**. `vid_init`'s header now says
   `clobbers: ax, bx, cx, dx, si, di, bp`; ES and DS are kept.

## IN HAND

**At the checkpoint commit, TAKEN 1-5 are UNCOMMITTED edits in the worktree**
and saved as `/home/user/ksp25/handoff/boot-wip.patch` (`git apply` onto
`f04724c0a`). State: all four kernels assemble (the figures above);
`make small` was green with items 1 and 2 (its disks built, `t_blobruns`,
`t_canary`, `t_blobbodies`, `t_bootfloor`, `t_resident` green); items 3-5
assemble and have their proofs above but have not been through `make`,
`make emu`, `make mega`, `os88ovlchk`, `stkbalance` or the loader harness on
rebuilt images. SPEC.md 2.9.14.2 still says "seven on every kernel" and
must move with item 2. Nothing else is in the tree.

## IDEAS (not built; estimates are est.)

All boot-once. "blob" is `.boot2`. Every one wants the harness runs named
under HARNESS before it is believed.

| # | where | change | est. bytes | to check |
|---|---|---|---|---|
| A | `spl_tick` (splash.inc) | Its two callers (`boot2_entry`) need only DS kept: `read_run` reloads everything from memory. Drop the 8 push/pop pairs (-16). Entry has DS = CS, so store `[spl_total]`/`[spl_done]` through DS before loading KERNEL_SEG (no `cs:`, accumulator form, `xchg ax,dx` for the clamp) and test-and-set `spl_on` there | blob -26, all kernels | BOOT_NOSPLASH, NOKZIP, TRACK_RUN arms of the loop; CF carried past `inc byte [spl_busy]` |
| B | `spl_step`, `spl_finish`, `spl_reset`, `splf_step` | One shared frame: `spl_fr` pushes the eight, `mov bp,sp`, `inc byte [spl_busy]`, `call [bp+16]` (the bytes after the `call spl_fr` are the body), `dec`, pops, `inc sp` x2, `popf`, `retf`. Make `spl_step` far (label `splf_step` on it, `spl_stepq` does `push cs` + call). `cmp byte [cs:spl_on],1` gives CF = "never started" and CF survives the pushes and the `inc`, so the second test goes. Notch as `mov ax,[total] / dec ax / cmp ax,[done] / jbe / inc word [done]` | blob -82 big/emu/mega, -41 small | +4 bytes of stack on dsk_xfer's boot path (stkclass); `jb spl_fr_out` must reach short |
| B2 | `spl_step`'s start path | `spl_total dw 1` -> `dw SPL_POST` and `spl_done` is 0 in the image, so the two 7-byte seeds go | -14 (in B's total) | nothing reads `[spl_total]` before a tick or a step stores or uses it: `spl_frac` only, behind `spl_paint` |
| B3 | `spl_reset` | `SPLCALL ovl_spl_redraw` (19 bytes) + the 4-byte entry is a call into the SAME section: `jmp spl_mdraw` (3). `[spl_fseg]` cannot be 0 while `spl_reset` itself is running in the blob | -20 big/emu/mega (in B's total) | `spl_mdraw` keeps every register and the flags: read, yes |
| C | `spl_hook`/`spl_unhook`/`spl_swap`, `spl_hooked` | Hook is once a boot by `spl_on`'s latch. `pushf / cli / xor bx,bx / mov es,bx / xchg ax,[es:0x20] / xchg dx,[es:0x22] / popf / store both`; hook loads `spl_isr`:CS, unhook loads `[spl_old08]`; call the hook while DS = CS (before the DS switch in idea A), so no `cs:` | blob -40, all | unhook must not run when never hooked: BOOT_NOSPLASH (gate the call), and a `.rerun` before the first tick on NOKZIP. See DEFECT 1: its fix wants a "was on" test at `.rerun`, which can be the same byte |
| D | `spl_isr` | `cmp word [spl_busy],0` for the two byte tests (`spl_quiet` is the byte after `spl_busy`; `sched.inc` 2350 already does it and pins the adjacency) | blob -7 | add the `%if spl_quiet - spl_busy != 1` pin in splash.inc |
| E | `spl_rechrome` | `push cs / pop es / mov di, spl_l_cx` and `stosw` for the nine layout stores (4 bytes -> 1 each) with the layout words ordered as they are computed; the row loop by `cs lodsb / cbw / add ax,bx / xchg ax,dx / cs lodsw / test mono / je / xchg / stosw / loop` (table as delta byte then VGA word) | blob -35 | ES must be `[vid_seg]` again before the first draw (it is reloaded at 03DD today); the adjacency `%if` beside `spl_lay_tab` |
| F | `spl_paint` | `call spl_anim / ret` -> `jmp spl_anim`, `.out` on a neighbour's `ret` | -1 | - |
| G | `boot2_entry` (boot2.asm) | The handover stash by `stosw`: `push cs / pop es`, `mov di, b2_ksig`, then `xchg`/`stosw` per word with the variables ordered KSIG, drive:heads, spt, runmax, lba0, t0. `stosw` twice stores spt into `b2_runmax` too, which deletes the `mov ax,[b2_spt] / mov [b2_runmax],ax` below | blob -10 | DX, SI, BP, CX are dead after the stash (the block's own comment says read `[b2_spt]`, never CX); `b2_heads - b2_drive == 1` pin |
| H | `ovl_spl_msg_*` (vidsel.inc) | Four entries `push si / mov si,X / call spl_msg_cs / pop si / retf` (9 each): `push si / mov si,X / jmp short tail`, one tail | blob -7 big, -3 small | all four `retf` now (TAKEN 1) |
| I | `vid_init` + `spl_chrome` | a near `mov bp,vid_setmode / call KERNEL_SEG:spw_near / ret` shared by both | -1 | - |
| J | `kmain_o` (kernel.asm) | 36 far calls at 4-5 bytes: a table of 2-byte entries (offset, top two bits the segment kind: `.ovl`, blob, `.boot3`) and a ~35-byte walker | `.boot3` -59 est., every kernel | MARKW/BPMARKW sit between the calls on knob builds; `os88ovlchk` rule 2e scans this body for the calls; the inline fragments (ROM doorbell, `.noslide`, `.modinit`, the wallpaper) become entries. Priced, not designed |
| K | kern_small's `b3_cgo` | only the `cgo` half is used there: a cgo-only hop | `.boot3` -13 small | `KGO_PAIR` is core's macro (kernel.asm 6391): CROSS-FILE |
| L | `clk_bios_read` and the ladder | `call clk_bcd / jc / cmp al,N / ja` x6 through a `bcd-and-max` helper | `.boot3` -4 | AH free at the sites (int 1Ah answers in CX/DX) |
| M | the status line on kern_big | see WANTS THE OWNER 1 | blob -415, `.boot3` +~430 | - |
| N | `bvs_apply`'s seven banks | needed only by `.boot3`'s two B2CALLs (`bvs_switch`, `bvs_disp_init`); the fall-through entry needs none | -14 if an unbanked entry is split off, less its cost | REFUSED as written: see there |

**The figure that matters on kern_big**: `KERNEL.SYS` is 85,680 bytes. The
loader harness shows the 360KB and 720KB boots end on a call that moves TWO
sectors (`(180, 2)`: LBA 180 and 181, past the cylinder). **At 84,992 bytes
or less (-688 packed, all agents' savings count) that call goes**: 13 reads
-> 12. `python3 tests/unit/t_blobruns.py --tail -2` shows it. The merged tip
should be checked against this, and the STAGE2 ratchet (11 -> 10 on
os8088-360/720 and their debug and setup twins) taken if it is reached.

## REFUSED

* **The E8 filter on `KERNEL.SYS`**: SPEC.md 20.13.9.3 already refuses it
  (-1,401 bytes for ~355 ms of scan). The reason, boot time, stands.
* **`bvs_apply`'s banks dropped outright** (-14): `bvs_switch` and
  `bvs_disp_init` (VSW_SWITCH / VSW_DISP, shared with CTRL.DRV's copies)
  promise their callers "clobbers: flags" and `drv_boot_x` holds CH across
  them. Banking at the two B2CALL sites instead costs more than it saves.
* **Editing `spinner.inc`**: it is wm-b's file and CTRL.DRV's Shut Down
  screen expands the same macro. Nothing taken there.
* **A `call spl_k / dw routine` hop for the blob's six `spw_near` sites**:
  ~24 bytes of hop for ~22 saved. A wash.
* **A byte in `boot/boot.asm`**: the sector has 35 free and is padded to
  `BS_CYLASK`; a byte saved buys nothing.

## WANTS THE OWNER

1. **kern_big's blob to six sectors by moving the status line to `.boot3`.**
   The status line (the `ovl_spl_msg_*` entries, `spl_m*`, the captions and
   `bdt_*` titles, 415 bytes at the base) runs only after `kz_all`, from
   `kmain_o` and `drv_boot_x`. In `.boot3` it would cost about 430 bytes
   there (far calls back into the blob's `spl_mdraw`, `B2CALL`) and about
   330 packed. kern_big's blob would be 3,029 of 3,072: **six sectors**,
   one sector less before the bar (~24 ms), and `KERNEL.SYS` about 182
   bytes smaller (512 out of the plain blob, ~330 into the packed tail).
   It does NOT by itself drop an `int 13h` on kern_big: stage 1 is 2 calls
   at six as at seven on all four geometries, and the 360KB/720KB tail
   call needs 506 more packed bytes on top. **It grows `.boot3`** (and the
   derived lift steps 512 bytes of boot-time RAM, 0 resident), which this
   pass's rule forbids without the owner. Both figures: blob -415 / one
   sector; `.boot3` +~430, lift +512 transient.

## CROSS-FILE

* **core (`kernel.asm` 6391, `KGO_PAIR`)**: a `cgo`-only form would take 13
  bytes off kern_small's `.boot3` (IDEAS K). This branch edited one comment
  line above the macro (6400: `bvw` no longer exists).
* **core / vid (`SPL_RESIDENT`)**: the plain head is 4 sectors because
  `spw_resident_end` is past 0x600. At or under 0x600 (about 180 bytes of
  `.text` moved behind it) the head is 3 sectors and the fourth packs:
  est. ~100 bytes of `KERNEL.SYS` on every kernel. Not priced further.
* **drv (`clock.inc`)**: TAKEN 4 is in the clock ladder's hunk, which is
  `.boot3` on three kernels and `.ovl` on kern_small (the same lines).
* **desk (`desk.inc` 656-666)**: TAKEN 3 is that file's B3SECT hunk.
* **vid (`viddet.inc`)**: TAKEN 5 moved `vid_detect`'s text from the first
  `.boot2` hunk (line 569) to the second, above `VID_APPLY bvs` (a `.boot2`
  hunk both times). `vidsel.inc`'s `.boot2` hunk (620-918) carries TAKEN 1.
* **coordinator**: `tests/unit/t_blobruns.py`'s small360/small720 stage-1
  rows are 1 now (a ratchet that turned the right way), and the Makefile has
  a `KERN_SMALL` arm beside the knob's blob sector.

## READ / NOT READ

READ closely: `boot/boot2.asm` (all); `boot/boot.asm` 100-592; `splash.inc`
(all); `spinner.inc` (all, not edited); `vidsel.inc` 560-918 (the status
line); `viddet.inc`'s two `.boot2` hunks and `VID_APPLY` to its row-table
loop; `kernel.asm` 2040-2620 (the blob's layout and lift), 4560-5079 (the
call macros, `kmain_o`'s first half), `KGO_PAIR`; `tests/unit/t_blobruns.py`;
`tools/os88kz.py`.

NOT READ: `boot/boothd.asm`, `boot/mbr.asm`, `boot/osrom.asm`; `boot3.inc`'s
body (`cfx_slide`, `cfx_grp`, `cfx_grid`); `bootprof.inc`; `kmain_o` from
line 5079 and `kmain`'s resident order; **every `.boot3` body**
(`mouse_init` 406, `ovl_sc_load` 409, `drv_boot_x` 399, `mou_p2_init` 327,
`hb_probe_x` 243, `font_init` 236, the clock ladder's 2.3KB, `ovc_*`,
`as_boot`, `xm_boot_x`, `vx_boot_x`, the `bvs_*` switch copies); every
`.ovl` body; `.boot3m`. `spl_hline`, `spl_vline`, `spl_rect`, `spl_kfont`,
`spl_text`, `spl_kglyph`, `spl_bitmask`, `spl_wrbyte` were read but not
priced instruction by instruction. kern_mega's 286 reset path was not
touched and not read.

## HARNESS (in `/home/user/ksp25/handoff/boot-harness/`)

* `kasm.py [big small emu mega]`: assemble each kernel's KZIP arm into the
  scratch directory with listing and map, print the boot sections.
* `kdis.py <arm> <section> <label> [end]`: ndisasm of a label's span.
* `dead3.py <arm>`: the rename-and-assemble scan for unreferenced labels
  (it cannot see token-pasted names: read those).
* `ldr.py` / `ldrun.py <img> <sub> [adapter= memkb= cpu8088= bios=
  tick_per_read=]`: **the whole loader in unicorn off a built disk image**,
  boot sector to `KERNEL_SEG:0`, base tree against the worktree. It models
  `int 12h`, `int 13h` (CHS, the 64KB DMA page as error 09h, the cylinder
  bound, `bios=eot8` for a ROM that flips a head early, `bios=nomt`), `int
  10h`/`11h` per adapter (vga, ega, cga, herc, mcga), the 8088's `push sp`,
  and a one-plane VGA with the Bit Mask and latches. It prints the `int
  13h` reads (THE call count), checks the expanded kernel against
  `kernel.bin`, and hashes the framebuffer. `tick_per_read=0` freezes the
  clock so pictures compare across different call counts.
* `spl2.py <img> <sub> mode=k1`: after that handoff, the kernel-side
  entries step by step (`splf_step`, `vid_init`, the status line with
  `font_run_x` logged, `spl_stepq`, `splf_anim`, `spl_isr`, the adapter
  switch and `spl_reset`, `spl_finish`, and each of them refused
  afterwards), comparing framebuffer, flags, registers and the blob's
  state at every step. 26 steps, 0 differences, on os8088-360.img/VGA at
  the base. `mode=t` (no disk image, from a scratch assembly) is NOT
  working yet: it loads the base tree's `kernel-full.bin` wrongly.

## ROWS TO RUN (named, not run)

* the loader and the blob: `blobruns`, `canary`, `blobbodies`, `bootfloor`,
  `resident` (fast tier, green here), `bootsmoke`, `bootstatus`, `postboot`,
  `kzboot`, `kzboot-off`, `bootfence`;
* kern_small on six sectors: `small128`, `smallboot`, `heapsmall`, and any
  row that boots `small360.img`/`small720.img` on MartyPC (one boot to look:
  the loading screen, "Looking for Mouse", "Looking for Drives", the
  desktop);
* `vid_detect`/`vid_init` on every adapter: `bootsmoke` on CGA and
  Hercules, `mcga`, `mcgaext` (86Box), `dispcheck`, `vidmodex`;
* the clock ladder (`clk_bcd`): `dtfield`, `dtwrite`, `deskclock`, the RTC
  rows on QEMU (`rtc*`) and `box-*` clock rows;
* kern_mega boots: `megatree`, `mega8088`, and on 86Box `megahw86` (the
  blob's `vid_detect` runs before `mega_enter`; the 286 reset path is not
  touched).

## DEFECTS FOUND

1. **A `.rerun` leaves the loading screen dead** (not fixed, not built).
   SPEC.md 18.93.1 says the second load "re-reads splash.inc's own bytes,
   `spl_on` among them, so the chrome IS redrawn once". That was true while
   the splash was `.text`. Since SPEC.md 2.9.4 `spl_on` is in the BLOB and
   is not re-read, while the plain head IS: `[spl_live]`, `[spl_busy]` and
   every `vid_*` word the first tick published go back to the file's values
   (VGA's) and nothing publishes them again. So after a reload (a ROM that
   flips a head early, a 286 asked for Cylinder that cannot do it): the
   ticks draw with VGA geometry whatever the card is, the IRQ0 frames are
   refused, and in the kernel `vid_init` finds `[spl_live]` = 0, sets the
   mode again and wipes the screen; `spl_step` reads "finished" and the
   status line refuses. The user sees a black screen from MARK 7 to the
   desktop. Found by reading; reproducible in the loader harness with
   `bios=eot8` (state at the handoff: `live`). The fix is `.rerun` taking
   the hook down and clearing `spl_on` so the second pass's first tick does
   the whole first tick again: `shr byte [spl_on],1 / jnc / call
   spl_unhook`, about +9 bytes of blob. It changes what the user sees on
   that path, so it is the owner's to take.
