# Kernel size pass 25: disk-a (`disk.inc`, top to the line above `dsk_fatw_scan`)

The **disk-a** agent's record. Owned: `kernel/disk.inc` from the top to the
line above `dsk_fatw_scan` - volumes, the mount, `dsk_xfer`, the BPB rules
and the first half of the FAT read path. Branch `ksp25-disk-a`, cut from
`f04724c0a`. Nothing outside those lines is edited but SPEC.md (one bullet in
138.1). No ABI moved: `apps/`, `drivers/` and `tools/abi.lock.json` are
untouched; no module image changed.

**THIS IS THE CHECKPOINT NOTE** (the owner's instruction, CHECKPOINT.md): it
is written so that another agent can take the area over cold. The code edits
it describes were UNCOMMITTED when it was written - see IN HAND.

## LANDED (2027-01-01, landing agent land-a) - supersedes BASE AND TIP / IN HAND

All of IN HAND (items 1 to 20) is TAKEN as written. Assembled (`secs.py`),
`.cold` only: **kern_big -48**, **kern_small -36**, **kern_emu -45**,
**kern_mega -48**. Every hunk was re-read.

Items 18 and 19, which had not been A/B'd on every kernel, are: `xfer.py`
over the base's and the tip's assembled `dsk_xfer`, 1,700 trials on kern_big,
700 on kern_small, 700 on kern_mega - the `int 13h` log, every register, CF,
the disk cells, `dsk_dpt`, `.lowbss` and the buffers. 0 differences on
kern_big. On kern_small 2 and on kern_mega 1 of the trials with a buffer in
the HMA were reported: those are the harness's own (its `int 13h` wraps the
transfer onto the vector table and the run crashes in the BASE as it does in
the tip; every call up to the crash is the same). `make`'s `hotpar` holds the
parity of `dsk_xfer`, `dsk_runcap` (the equ) and `dsk_next_clus_x`. Item 19's
open question: kern_mega's `jc .drverr` is left relaxed (+3, counted).

## BASE AND TIP

Nothing committed yet. The uncommitted tree, ASSEMBLED
(`tools/os88rdiff.py kernel f04724c0a .`, with `-D KERN_SMALL` and
`-D KERN_BIG -D KERN_MEGA`), `.cold` only on every kernel:

| kernel | `.cold` base -> in hand | delta |
|---|---:|---:|
| kern_big | 37,461 -> 37,414 | **-47** |
| kern_small | 20,443 -> 20,408 | **-35** |
| kern_mega | 50,162 -> 50,115 | **-47** |
| kern_emu | not yet measured (as kern_big less the DSK_FCC arms, none of them touched) | est. -47 |

`.text` is +0 (two data words swapped), `.bss` +0, every other section +0.

## IN HAND (uncommitted; the patch is `/home/user/ksp25/handoff/disk-a-wip.patch`)

`git apply` it on `f04724c0a`. It assembles on kern_big, kern_small and
kern_mega. **Not yet gated**: no `make`, no fast tier, no `stkbalance`, no
kern_emu build. Items 1-17 were A/B'd (see HARNESS); items 18-20 were written
after the last harness run and are the ones to prove or revert first.

Figures are big / small / mega bytes of `.cold`.

1. **`dsk_vol_fixed_x`'s tail** (-2 / -2 / -2): `.out: SKIPBL1 / .no: stc /
   pop bx / ret` is `.out: .no: pop bx / ret`. `.no` is reached only by the
   `jc .no` off `dsk_vol_row_x` (CF = 1 already) and `.out` arrives CF = 0 on
   every arm (its own comment proves that). Grep found no jump into `.no`
   from outside. Proof: reading.
2. **`dsk_vol_row_x` tells a free row with `test byte [bx+DV_KIND], 0x80 /
   jnz dsk_vol_slot_x.bad`** (-1 all), for `cmp .., DVK_FREE / je / clc`.
   `test` leaves CF = 0, so the `clc` goes; an `%error` pins DVK_FREE = 0FFh
   and the three live kinds below 80h. **ZF on a live row is now 1** (was 0):
   all 16 direct call sites and the far door `dskf_dsk_vol_row`'s ten users
   (ascw, assoc, desksc, driver, files, fsx, diskops x3, diskw x3, hiber x3,
   stikmenu, disk.inc x9) were read - each takes `jc` and then writes the
   flags before reading one. `DV_KIND`'s writers store only 0, 1, 2 or 0FFh
   (grep `DV_KIND\]`).
3. **The `OS88_ZIP` parity `nop` after `dsk_vol_fixed_x` is gone** (-1 big,
   mega): the cuts between `dsk_runcap` and `dsk_next_clus_x` are odd with it.
   SPEC.md 138.1's cost bullet says so.
4. **`dsk_vol_del`'s kind test is `cmp byte [bx+DV_KIND], DVK_BIOS / je
   .out`** (-4 big, mega), for the range test of kind - 1: `dsk_vol_row_x`
   has refused the free row, and a live row is BIOS, DRV or FILE.
5. **`dsk_fat_ofs_x`'s FAT16 arm** (-1 all, ~13 clocks a cluster FASTER):
   `xor dx, dx / xchg dl, ah / xchg bx, ax / shl bx, 1`, and the shared
   `mov dh, 0` at `.win` is FAT12's alone. AX is banked by the routine's own
   frame. Per-cluster path, so the count: old 5 x 2-byte instructions (43.5
   clocks at the fetch floor), new 2+2+1+2 bytes (30.4). FAT12: the same
   instructions, one moved.
6. **`dsk_fatw_park`'s two 0FFFFh tests through AX** (-2 all): `mov ax, [x] /
   inc ax / jz .bank`, as vsp1 did in `dskw_flush_x`. AX is the routine's to
   spend (header), `.bank` reloads it, `dws_hpark` and `dskw_flush_x` take
   none.
7. **`dsk_up_open` stores through DI** (-2 all): `dsk_ent_zero` leaves DI =
   `dsk_ent + DSK_DE_SIZE` (its header now says so), so `mov word
   [di-DSK_DE_SIZE], '..'` and `mov byte [di-DSK_DE_SIZE+16], 3`.
8. **`disk_mount_x`'s `.fslist` loads FSV_LIST as `xor bp, bp`** (-1 big,
   mega). `FSV_LIST` is defined in driver.inc, AFTER this file, so no `%if`
   can read it: the pin is the immediate of the store above it, `mov byte
   [dsk_fslist], 1 + (FSV_LIST << 8)`, which stops the build with `byte data
   exceeds bounds` if the constant is ever not 0 (tested with nasm). 
   `drv_fs_call` is handed no flag.
9. **`dsk_bpb_check` rule 2 as one compare** (-2 all): `or al, 2 / cmp al,
   0xEB / jne` - E9h | 2 = EBh and no third byte becomes it.
10. **`[dsk_doff]` before `[dsk_dseg]`, and the mount's sort loads both with
    `les bx, [dsk_doff]`** (-4 all; `.text` +0). An `%error` pins the pair.
    Every other reader names one word (grep: assoc, files, memory, disk-b's
    half; tests read by symbol).
11. **The sort's exchange is `mov ax, [es:di] / xchg ax, [es:si] / stosw /
    inc si / inc si / loop`** (-4 big and mega's shell sort, -2 kern_small's
    selection sort, which also goes from bytes to WORDS: half the passes).
    ~13 clocks a word faster on kern_big. DF: the `cld` that stood before
    step 4's `rep stosb` is moved up to `.scan_done`, which every way to both
    string ops passes; nothing between sets DF (`dsk_upper`, `dsk_ioffx`).
12. **`dsk_batch_begin_x` counts in place** (-1 all): `inc byte [dsk_batch] /
    jz .sat / cmp byte [dsk_batch], 1 / je dsk_bpb_flopzap / ret / .sat: dec
    byte [dsk_batch] / ret`. No register is spent (it is an RDPUB cell,
    BATCH_BEGIN: AX must survive, and does). The zap now runs after the
    counter is stored; it reads no `[dsk_batch]`.
13. **`dsk_bpb_bank`** (-3 all): `inc dx / jz .put` for `or dx, dx / jnz`,
    `xchg si, ax` (GET) and `xchg di, ax` (PUT) for the two `mov`s. DX and AX
    are dead at each; `inc` leaves the CF the GET answers with.
14. **`dsk_xfer`: `xchg cx, ax` and `xchg ax, dx`** in the CHS arithmetic
    (-2 all, per run, each a byte and ~4 clocks under the `mov`): AX is
    reloaded after the first, DX zeroed after the second.
15. **`dsk_xfer`'s `.attempt` loads AL = run, AH = op as `mov ax, [dsk_op] /
    xchg al, ah`** (-2 all, per int 13h, faster). `[dsk_run]` must be the
    byte after `[dsk_op]`; they are `.bss` cells at the foot of the file
    (disk-b's lines), so the pin is `disk_read_x`'s store: `mov byte [dsk_op],
    0x02 + ((dsk_run - dsk_op - 1) << 8)`.
16. **`dsk_xfer`'s second range refusal jumps through the first** (`jae
    .jfailc`, a label on the `jae .jfail` above it; 0 on kern_big and small,
    -3 on kern_mega where it was relaxed to five bytes with a TAKEN jump on
    every run). After item 19 it may no longer be needed - check and remove
    the label if both are short everywhere.
17. (harness coverage ends here)
18. **`dsk_runcap` is no longer a routine** (-11 big, -11 small, -13 mega;
    ~115 clocks a run FASTER). It had one caller, `dsk_xfer`'s `.runtrk`, and
    banked CX and DX across itself. Its body now stands at the HEAD of
    `.nocache`, where AX, CX and DX are all dead (the CHS arithmetic loads
    each before reading it), so nothing is banked; the answer rides in BP
    across the CHS arithmetic (`.runcyl` no longer uses BP: `neg ax / add ax,
    [disk_heads] / mul word [disk_spt]`, a byte less); `.runtrk` is `cmp ax,
    bp / jb .runset / or bp, bp / jnz .runok`, and `.runset: xchg bp, ax`
    sits right above `.runok`. kern_mega's `.bounce` still finds the track's
    run in AX, without the `push ax / pop ax` the routine did for it. The two
    zero arms (`.rchma`, kern_mega's `.rchi`) are out of line between `jmp
    .count` and `.rahmiss`. **The name stays**: `dsk_runcap equ
    dsk_xfer.nocache`, where the routine stood, for `t_hotpar` (its parity is
    `.nocache`'s: odd on kern_big, even on kern_small at base AND now, which
    is what the pin asks) and for SPEC.md, which says "dsk_runcap" wherever a
    run is capped. **A/B'd on kern_big (3,000 trials, 0 differences) BEFORE
    item 19; kern_small and kern_mega NOT yet run.**
19. **The driver arm's failure tail (`.drverr` .. `.jfail: jmp .fail`) moved
    out of line, next to the zero arms** (kern_big -7 with what it frees:
    item 18's block had pushed `.jfail` out of the range refusal's reach (+3
    relaxed), `.drvnotch` now falls into `.success` (-2), and the `jmp
    .sector` above the arm is short again, so its parity `nop` went (-2)).
    Under `%ifdef OS88_DRIVERS`; kern_small keeps `.jbadvol` falling into
    `.jfail` where it was. **OPEN: on kern_mega the arm's `jc .drverr` is now
    out of reach and relaxed (+3), and `jmp .sector` is still near there** -
    either leave kern_mega's tail where it was (`%ifdef KERN_MEGA`), or give
    the `jc` a relay. **NOT yet A/B'd on any kernel.**
20. SPEC.md 138.1: one sentence (item 3). Still owed if 18 lands: a line in
    SPEC.md 18.91 that `dsk_runcap` is the block at `.nocache`'s head, and
    the PARITY of `dsk_next_clus_x` (see PARITY).

### PARITY (the hot pins: `dsk_xfer`, `dsk_runcap`, `dsk_next_clus_x`)

`t_hotpar` gates kern_big and kern_small. Ahead of `dsk_xfer`: items 12, 13
= -4, even on every kernel. `dsk_runcap` (= `.nocache`): shifted by that -4
and, inside `dsk_xfer`, by 0 on kern_big (+4 arms, -2, -2) and 0 on
kern_small: even. **`dsk_next_clus_x` is NOT yet checked after items 18/19**:
run `os88rdiff ... --hot 'dsk_xfer|dsk_runcap|dsk_next_clus_x'` per kernel
and fix an odd shift with the never-executed `nop` after `jmp .attempt`
(`dsk_xfer`, "PARITY, never executed": remove it where the total is odd, keep
it where even - it may need an `%ifdef` per kernel) or with item 3's `nop`.

### HARNESS (`/home/user/ksp25/scratch/disk-a/h/`, unicorn 2.1.4, not shipped)

`kh.py` loads an assembled kernel (`out.bin` + `out.map` from `os88rdiff
--keep`; `build2.sh <big|small|mega>` makes them) in real mode: `.text` at
KERNEL_SEG:0, `.cold` at COLD_SEG:vstart, SS = LOW_SEG. `xfer.py <arm> <n>`
calls `disk_read_x` / `disk_write_x` on base and tip with random volumes
(floppies, a BIOS hard disk with a base, a driver's, free and out-of-range
rows), geometries, LBAs, counts, buffers (aligned, at a page edge, across
one, at BX's wrap), cache answers and scripted int 13h failures, and compares
the whole int 13h log (AX, BX, CX, DX, ES, the EOT byte, `[sch_lock]`), every
register, CF, the disk cells, `dsk_dpt`, `.lowbss` and the buffers. Items
1-17: **0 differences in 3,000 trials on each of kern_big, kern_small and
kern_mega** (about 5,000 int 13h calls, 900 failures and 370 bounces a
kernel); a planted break (`BREAK=dsk_xfer:0x1F0:C4:C0`) gives 43 of 60.
Still to write if time allows: the same for `dsk_fat_ofs_x`, the sort (enter
at `disk_mount_x.scan_done`, stop at `.sd_out`) and `dsk_bpb_check` rule 2.

## IDEAS (priced or noticed, NOT built - est. unless it says assembled)

* **`.f32`'s seven relaxed `jcc .f32no`** (`dsk_bpb_check`, kern_mega, cold):
  the first four (`ja`, `jz`, `jc`, `jc`) reach `.fail` BACKWARD in a byte;
  move `.f32no: stc / ret` to after `jmp short .f32cnt` (before `.f32low`)
  and the other three and every later one reach it too. **est. -21 mega**.
  Check each with the listing (`7x03E9`); equivalence is by reading (every
  target is a `stc / ret`).
* **Chained relaxed jumps, kern_mega**: `disk_mount_x`'s `jc .jfail` after
  `dec byte [dsk_rah_busy]` -> the `jc .jfail` in the `.thru` arm below it
  (-3); `dsk_bpb_check`'s rule 1 and rule 2 `jne .jfail1` -> the `jne
  .jfail1` after `cmp word [dsk_bpb+DSK_B_BPS], 512` (-3 each). Same flags at
  the relay, so the second jump is taken too. **est. -9 mega.**
* **`dsk_xfer`'s `.retry`**: `mov al, ah / mov [dsk_ioerr], al / cmp al, 3 /
  je / cmp al, 6 / jne` for the three AH forms: **-1 all** (AL is dead, AH
  stays for `DISK_COUNTERS`' `dsk_flrec`; ZF still rides to `.wpfail`).
  With two more bytes out of `.attempt` .. `.again` the relaxed `jnz
  .attempt` goes short on kern_big (**-3 more**); none found that is safe.
* **`dsk_vol_add`'s kind** (cold): `mov cl, al / mov ax, MASK / shr ax, cl /
  and al, 1 / inc ax / mov [bx+DV_KIND], al` for the three-compare ladder,
  MASK = bits DRVC_FILE, DRVC_FILE2..DRVC_HTTP: **est. -6 big, mega**. Must
  pin DRVC_MAX < 16 and that DRVC_IMG (41h) and DRVC_OVL (40h) masked to five
  bits (a 286's shift count) are not file classes; AL (the class) is already
  stored; CX is reloaded below.
* **`dsk_batch_begin_x` falling into `dsk_bpb_flopzap`** (move
  `dsk_batch_end_x` away, `jne` to a shared `ret`): **-1 more, all**. Odd:
  held for parity in front of `dsk_xfer`.
* **`dsk_xfer`, same size and faster**: `.notched`'s `mov cl, 9 / shl ax,
  cl` as `xchg al, ah / shl ax, 1` (AH = 0: the run is <= 128; ~35 clocks a
  run - check kern_mega's arms do not read CL = 9 after); `.runok`'s `mov cl,
  6 / shl al, cl` as two `ror al, 1` (the cylinder's bits 9:8 are below 4;
  ~23 clocks a run).
* **PicoMEM's IRQ0 mask and unmask round the int 13h** (`DSK_PMHD`, 32
  bytes in two places): one helper was priced at +5, not a saving. ksp21's
  refusal of re-testing DL stands.
* **`dsk_bpb_sig`**: `add ax, [es:di] / rol ax, 1 / scasw / loop` is a byte
  under the `inc si` pair but needs a `cld` (net 0) - unless DF is known
  clear after `dsk_rd1_x` (it is not: a BIOS returned).
* **`dsk_img_next`, `osapi_vol_at_x`, `osapi_vol_fence`, `osapi_fs_ent_x`,
  `dsk_img_swap`, `dsk_synth_x`, `dsk_synth_name`, `dsk_peek_x`,
  `dsk_fatw_pick`, `dsk_fatw_want`, `dsk_fat_window`**: read, nothing found
  that is net smaller (`osapi_vol_fence`'s `.no: stc / jmp short .out` wants
  a 3-byte skip that does not exist).
* **The `.text` data at the top** (`dsk_vtab`'s six free rows, 96 bytes;
  `dsk_vbase`, 32 zero bytes): progbits, and resident either way - a move to
  `.bss` is a section move (0 RAM), only `KERNEL.SYS` bytes, and the rows
  are not zero (0FFh kinds).

## REFUSED

* **Hoisting `dsk_xfer`'s EOT store out of `.attempt`** (-3 kern_big: the
  `jnz .attempt` would go short): SPEC.md 18.92 says the store precedes
  EVERY int 13h, the retry opens `[sch_lock]` for `fpg_busy` in between, and
  `fsx.inc` writes `[dsk_dpt+4]` for its own reads - the per-attempt store is
  what heals that window.
* **`dsk_bpb_check`'s `[dsk_cylrun]` as `mov ax, [boot_cylrun] / or al, ah`**
  (-4 all): the byte would stop being 0 or 1, which `tests/fddpage.py`,
  `tests/kdcylrun.py` and FSX's `RMS_CYL` read.
* **`[dsk_fslist]` and `[dsk_rah_lim]` by `inc` / `dec`** (-2, -1): ksp21's
  reason for `dsk_quiet` - a mount that never returns leaves the byte raised
  where the `mov` of the next one heals it.
* **`dsk_fatw_evict`'s CX and SI bank** (-4): `dsk_fatw_demote` (disk-b's)
  calls it and owes both to `mem_pg_forget`.
* **`dsk_fat_ofs_x`'s `.bad` tail** and **`dsk_vol_slot_x`'s x16**: ksp21's
  and vsp1's refusals stand (the speed rule).
* **`dsk_batch_end_x` as `dec / jns / inc`** (-1): wrong above a depth of
  128, which the saturating begin was written to make safe.

## WANTS THE OWNER

* **`dsk_clus2lba_x`'s range test as `call dskw_clok / jc .bad`** (-6 on
  every kernel): +about 60 clocks a call (+85 on kern_mega, whose
  `dskw_clok` asks the FAT type again). A transfer does not notice; the
  per-cluster MAP walks with no I/O do (`clo_mruns`, FSX's map, READ_SEQ's
  run: about +15% of a bare FAT step). `dskw_clok`'s own header says it was
  kept out of the per-cluster loops on purpose.

## WANTS AN ABI BREAK

None.

## READ / NOT READ

Read closely, with the listing (kern_big's, then kern_small's and
kern_mega's arms by difference): everything resident in the range -
`dsk_batch_*`, `dsk_bpb_zap`/`bank`, `dsk_wr1`/`rd1`, `disk_read_x`/
`disk_write_x`, `dsk_xfer` (all arms but the two below), `dsk_fpgdata`,
`dsk_img_swap`, `dsk_runcap`, `dsk_vol_row`/`fixed`/`rmv`/`slot`,
`osapi_vol_at`, `dsk_vol_add`/`del`, `dsk_img_next`, `dsk_vol_drop_drv_x`,
`osapi_vol_fence`/`add`/`del`/`mount`, `osapi_fs_ent`, `dsk_fat_ofs_x`,
`dsk_fat_window`, `disk_mount_x`, `dsk_bpb_check`, `dsk_ent_zero`,
`dsk_synth_name`, `dsk_synth_x`, `dsk_up_open`, `dsk_upper`, `dsk_peek_x`,
`dsk_clus2lba_x`, `dsk_armp`, `dsk_c2arm_x`, `dsk_fatw_park`/`pick`/`want`/
`evict`, `dsk_bpb_sig`.

**NOT read closely**: `dsk_xfer`'s `.img` arm and kern_big's `.drvcut`
(skimmed, nothing noted); kern_mega's `.drvhi` / `.dh*` block and its bounce
(msp3 went through them; only skimmed here); `dsk_bpb_check`'s `.f32` beyond
its jumps; the `.ovl` routines (`dsk_dpt_init_x`, `dsk_boot_from_x`,
`dsk_bootltr`, `dsk_flop_add_x`: boot-once, the boot agent's currency);
every knob-only block (`DISK_COUNTERS`, `DSK_HCYLPROBE`, `FLOPPY_ONE`);
kern_dos's arms (`KD_BUILD`) - **kern_dos has not been assembled against
this tree yet** (`kerndos/kdos.asm` includes `disk.inc`: do it before the
commit, plain and with `-DKD_MEGA -DDOS_MEGA`, as msp3 did).

## CROSS-FILE

* **disk-b** (`disk.inc` foot, `.bss`): `[dsk_op]` and `[dsk_run]` must stay
  adjacent in that order (item 15; the build stops at `disk_read_x` if they
  part).
* **input** (`mouse.inc`): `CURXFER_ON` / `CURXFER_OFF` are `mov byte
  [cur_inxfer], 1 / 0`, five bytes each, four sites in `dsk_xfer` and more
  in diskw/mega. `inc` / `dec` would be four each and leave CF alone, but it
  loses the "next store heals" property - the owner of that macro decides.
* **desk** (`desksc.inc:542`): the comment says ZF is set on
  `dsk_vol_row_x`'s refusal "so test CF first" - still true; on SUCCESS ZF
  is now 1 (item 2), which that site does not read.
* **drv** (`driver.inc`): `FSV_LIST` is pinned to 0 by an immediate in
  disk.inc (item 8) because driver.inc is included later.

## ROWS TO RUN (named, not run)

* `dsk_xfer` (14-19): `hotpar`, `dirwsize`, `dirwshed`, `ldcost`, `dosbar`,
  `small128`, `smalllaunch`, `kdcylrun`, `hdbounce` (the bounce through
  `dsk_secbuf`), `drvcut`, `dskwstage`, `fcpcopy`, `lzbig` (a sector across
  a page), `fdswap`, `picomem`, `zipfree`/`hddcp` (the driver arm and its
  06h tail), `rdmount`, `imgmount`; kern_mega: `megahuge`, `megashed`,
  `megarsq`, `megafdnat`, `megahigh`, `megahddtick`, and the 86Box twins in
  `tests/box86port.txt`.
* The mount, the BPB, the sort, the bank (8-13): `bigdir` (the shell sort),
  `small128` (the selection sort), `fatwpin`, `hdauto`, `bigvol`, `fat32`,
  `fat32big`, `volsig`, `mediadisk`, `kerndos`, `kdos`, `kdhdd`,
  `hibernate`, `rdmount` (`.fslist`), `httpmount`, `stikswap`.
* The volume table (1-4): `rdmount`, `imgmount`, `imgswap`, `hdauto`,
  `wirezone`, `fmrefuse`, `zipfree`, `megahddtick`.
* The FAT walk and the window (5, 6): `fatwpin`, `dirwsize`, `bigvol`,
  `bigsave`, `lzship`, `sysfree`.
* Folders (7): `pathcost`, `dosdirsw`, `stiknote`.

## DEFECTS FOUND

None so far. (ksp21's note records `dsk_find_x`'s flags word past ordinal
254 on a redirected volume; that routine is disk-b's half now.)
