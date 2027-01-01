# Kernel size pass 25: vid

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: the unicorn A/B (`ab.py`,
ports, ints, VRAM, registers, flags) on kern_big, kern_small and kern_mega:
fsx_wait / fsx_page / fsx_page_v / fsx_insync / fsx_mine (18,900 and 3,480
cases), vid_depth_set, vid_dual_ok, vid_cga_equip, vid_blank/unblank, and on
kern_small vid_setmode and vid_text (288): 0 differ for every state the kernel
can be in. The one state that differs is `[fsx_task]` = `[sch_cur]` = 1, which
fsx_run's door (UI task only) never makes. fsx_krow, fsx_mode's arms, and
vid_setmode's planar kinds are by reading. Gates: the four builds (hotpar
green), stkbalance 0, ovlchk, checkdocs.

| kernel | `.text` | `.vga` | resident | `.ovl` |
|---|---:|---:|---:|---:|
| kern_big / kern_emu | -129 | +2 | **-127** | -4 |
| kern_small | -42 | - | **-42** | -4 |
| kern_mega | -133 | - | **-133** | -4 |

megaseg's overhead falls to 3,381 on this branch.

The RESIDENT agent for `kernel/fsx.inc` (all of it, its `.mega` and kern_mega
`.cold` included), `viddet.inc` and `vidsel.inc` outside `.boot2` and `.modu`,
`vidext.inc` and `cpudet.inc`. Branch `ksp25-vid`, base `f04724c0a`. The
brief is [BRIEF.md](BRIEF.md).

**THIS IS A CHECKPOINT NOTE** (the owner's instruction, 2027-01-01): written
so that another agent could take the area over cold. Nothing was committed
when it was written; section IN HAND is what is in the tree and in
`/home/user/ksp25/handoff/vid-wip.patch`, and IDEAS is everything priced or
noticed and not built. It is brought up to date by the commits after it.

## BASE AND TIP

The base is BRIEF.md 0.1's table. With the IN HAND edits (assembled by
`secs.py`, NOT yet gated by the four builds):

| kernel | `.text` | `.vga` | `.ovl` (boot-once) | resident |
|---|---:|---:|---:|---:|
| kern_big | 39,923 -> 39,794 (**-129**) | 2,241 -> 2,243 (+2) | -4 | **-127** |
| kern_small | 28,835 -> 28,793 (**-42**) | - | -4 | **-42** |
| kern_mega | 45,328 -> 45,195 (**-133**) | - | -4 | **-133** (all sections: `.mega` untouched so far) |
| kern_emu | not measured yet; kern_big's arms | | | est. -127 |

megaseg (kern_mega's window less kern_big's): -133 against -127, so it
FALLS by 6 (3,387 -> est. 3,381); `make mega` has not been run on it.

## TAKEN

None committed at the checkpoint. See IN HAND.

## IN HAND (in the tree, uncommitted; the patch file holds all of it)

All of it assembles on kern_big, kern_small and kern_mega (`secs.py`,
`os88rdiff`). NOT yet done: the four `make` gates, `stkbalance`, the unicorn
A/B harness I meant to write (base bytes against tip bytes, ports and
registers logged), kern_emu, and the parity check on kern_small and
kern_mega. kern_big's hot routines are all at an EVEN shift (-52: everything
of mine in `viddet.inc`/`vidsel.inc`/`cpudet.inc`/`vidext.inc` is ahead of
them; `fsx.inc` is behind every hot `.text` routine, so its bytes move none).

`kernel/fsx.inc` (shared `.text`):

1. **`fsx_mine` is `cmp word [sch_cur], 0 / ret`** (16 -> 6, every kernel,
   faster). `[fsx_task]` is only ever 0 (`fsx_run`'s DL: the door takes
   `cmp word [sch_cur], 0xFF00`, the UI task) or FFh, so "armed and mine" is
   the word being zero. Callers read ZF alone (`fsx_mode`, `fsx_surf`,
   `fsx_wait`, `fsx_page`; grep of `kernel/ tests/ tools/ apps/ drivers/`:
   no other). **`sched.inc:3063`'s comment about fsx_mine's range test goes
   stale** (sched's file: CROSS-FILE 1). SPEC.md line ~79749 names fsx_mine
   (still true).
2. **`fsx_insync`** (30 -> 27, hot, faster): the tick delta in a byte
   (`mov al,[ticks] / sub al,bl / cmp al,3`), and the polarity as `cmp dl,
   0BAh / jne .c / cmp al,80h / cmc / ret / .c: and al,8 / cmp al,1 / ret`.
   Its flag answer changed (kernel-internal): CF = 1 out of retrace, CF = 0
   and ZF = 0 in it, CF = 0 and ZF = 1 timeout; `fsx_wait`'s phase A reads
   `jc .pb / jnz .paw` and a timeout falls into phase B, whose first poll
   times out again. The byte delta differs from the word one only if 256
   ticks pass between two polls of one wait.
3. **`fsx_wait`**: `jp .vsync` for `or al,al / jnz` (AL - 2 is FFh for 1,
   FEh for 0; `%error` pins the three values) -2; `.fw`'s `jne .fh / call
   task_yield / SKIPF1 / .fh: hlt` -1 on kern_big/mega (both arms faster);
   the frame pushed BX, DX, AX (AX last) so `.pgtail` is `pop ax / push ax /
   test al, FSXP_NOW` -3. Every register still preserved.
4. **`fsx_page`**: frame order as fsx_wait's; Hercules arm `mov bx,1403h` ..
   `shr al,1 / rcr bh,1 / xchg ax,bx / mov dx,3BFh / out / mov dl,0B8h / mov
   al,ah / out` (-4: same two port writes, same order, same values); head
   `sub ah, FSXM_HERC` and the door `dec ah / jz`, `cmp ah, 3` (-1);
   kern_small `cmp byte [fsx_cur], FSXM_HERC` (-2).
5. **`fsx_page_v`**: the page-count limit is `(page + 1) x bytes` carrying
   out of 16 bits (`inc ax / mov bx,dx / mul dx / jc / sub ax,bx`), so BL's
   two loads and the compare went; outs through `mov bl,al / mov al,0Ch /
   out dx,ax / inc ax / mov ah,bl / out dx,ax`. `.text` -5, `.vga` +2 on
   kern_big; kern_mega `.text` -3. `%if`s pin 3x19200, 4x19200, 8x8000,
   9x8000 against 65536. **To prove**: exhaustive AL 0..255 x ids 5 and 8,
   base against tip (refusal set and the two CRTC words).
6. **`fsx_krow`** (was `fsx_kcard`): the kind map + the row fetch + the
   FSXM_VBE8 strike (`test [vid_avail], VID_A_VBE8 / jnz / and bh, 0FDh`,
   asked of every row: no other row has bit 9). `fsx_caps` is `call fsx_krow
   / xchg ax,bx`; `fsx_mode` is `mov dl,bl / call fsx_krow` and its `.fact`
   test went (kern_mega keeps `cmp al,9 / jne / cmp byte [fsx_rmode],0 / jne
   fsx_mfail`). kern_big -23, kern_mega -19. SPEC.md 88144 names `fsx_kcard`
   - to be renamed in the commit.
7. **`fsx_mode`**: `mov cl,al / inc cx / shr bx,cl / jnc` (-1); arms
   reordered - text and Hercules inline under the dispatch, `.vbe`, then
   `.bios` LAST with `cmp ch, FSXM_MODEX / jne .fill` and the unchain
   falling into `.fill` (Mode X is `fsx_bmodes`' row 8, 13h, through the
   xlatb): -6 on GFX_VGA kernels; `.vbe`'s refusal `jmp short fsx_mfail`
   (-2); `cmp al, FSXM_HERC` after `mov al,ch` (-1); `.f2: xor al, VID_CGA`
   so CF = 0 on every arrival at `.f3` and its `clc` went (-1). kern_mega's
   never-executed parity `db 0` after `.vbe` was dropped in the rewrite:
   **re-check fsx_rtick's parity on kern_mega and pad if it went odd.**
8. **`fsx_surf`**: `clc` dead (-1): `xor`s, `cmp [vid_ndisp],1` with ndisp
   1 or 2, and `vid_ctx_ptr` returning CF = 0 (said in its header now).
9. **`fsx_run` (kern_mega)**: `[fsx_rwhy]`'s xchg right after `mov
   [fsx_cur], al`, where AL is FFh already (-2; megaseg -2). Nothing between
   the two places reads the frame's SI or `[fsx_rwhy]`.
10. **`fsx_setbios` moved to `viddet.inc`, under `vid_text`**, which jumps
    into its `.eq` (`call vid_cga_equip / int 10h / jmp kret_es`): -8 every
    kernel. `fsx_mode`'s Mode X uses `VSEGD` (item 14).

`kernel/viddet.inc`:

11. **`vid_cga_equip`**: "if bit 5 of 40:10 is set, clear bit 4" (`test byte
    [0x410],20h / jz / and byte [0x410],0EFh`) -2; no AX use, so `push ax /
    pop ax` went: kern_mega via MEGA_SEG0, the others by `mov ds,
    [vid_zero]`, `vid_zero` being a label on `vid_6845`'s last two bytes
    (R10, R11 = 0, 0; inside the splash's resident window, which this
    routine needs - **do NOT point it at a word further up `.text`**).
    **To prove**: `t_resident` (fast tier) accepts the new DS reference.
12. **`vid_depth_set`**: `test al,3 / mov ax,0101h / jpo .st / mov ax,0400h`
    (-8 planar kernels): VGA 0 and EGA 3 have an even number of their low
    two bits set, HERC 1, CGA 2, MCGA 5 an odd one; `%error` pins the five.
13. **`vid_setmode`**: the Hercules arm and `.done` + the pops moved right
    under the dispatch (`jne .nh`; the old `je .herc` was a relaxed 5 bytes,
    the VESA arm's `jmp .done` is short, one near `jmp .done` at the foot):
    -3; `cmp al,VID_CGA / mov ax,12h / jb .bios / mov al,11h / ja .bios`
    (-6); after the ink `cmp byte [vid_kind],VID_MCGA / jne .done / mov cx,N
    / jmp short .wtail` and `.nocga: cmp al, VID_EGA` (-13: the MCGA's clear
    is the planar clear's last two instructions, past its port writes);
    Hercules `inc ax` for `mov al,2` (-1); kern_mega's dead `xor ax,ax`
    before `MEGA_SEG0 es` (-2). Port writes and their order are unchanged
    on every kind (read, NOT yet A/B'd). **The splash runs this**: nothing
    it names moved outside `viddet.inc`; one boot per adapter is owed
    (LESSONS 3, last item) - `bootsmoke`, `disp*`, `mcga`, `ega*`.
14. **`VSEGD`** (a macro here): VSEG through DS on kern_mega for code that
    is not hot and already reads kernel data through DS: vid_setmode's two
    sites and fsx_mode's Mode X (-1 each), vid_text's `mov es,[k_vsb]` (-2).

`kernel/vidsel.inc`:

15. **`vid_reboot`**: `mov al,3 / jmp fsx_setbios` (-3).
16. **`vid_bk`**: dispatch `cmp al,HERC / je .mono / cmp al,CGA / je .cga /
    cmp al,MCGA / jne .planar` and `.planar: cmp al, VID_VESA` (-2);
    `.cga`'s tail `jmp short .o8` into the mono arm's `out dx,al` (-1).
17. **`vid_ctx_act`**: origin pair by `mov di,vid_ox / movsw / movsw`, kind
    by `lodsb` (-8, ~7 clocks faster; `%error` pins the layout).
18. **`vid_dual_ok`**: `jnz .r / .no: stc / .r: ret` and its parity `nop`
    gone (-2, even).
19. **`vid_disp_planes`**: item 12's parity test (-6).

`kernel/cpudet.inc` (`.ovl`, boot-once): `cmp ax,0F000h / jae .xt` without
the mask (-3), `inc ax` for `mov al, CPU_386` (-1).

## IDEAS (priced or noticed, NOT built; est. = estimated, unassembled)

kern_mega `.text` of `fsx.inc` (each lowers megaseg):

- **I1 `fsx_rstko`/`fsx_rmsseg` (`.lowbss`, 4 bytes) into `.bss`**:
  `fsx_rtick` calls `far [fsx_rstko]` through DS, no `mov ax,LOW_SEG / mov
  es,ax`, no `es:`. Est. `.text` -6, `.bss` +4, `.lowbss` -4; the five
  `[ss:fsx_rmsseg]`/`[ss:fsx_rstko]` sites in `.mega` lose the prefix where
  DS is KDATA (check each). Hot (IRQ0 in a real-mode bracket): faster.
- **I2 `fsx_rtick`: `push cs / pop ds`** for `mov ax,KERNEL_SEG / mov ds,ax`
  (est. -3; real mode, CS is KERNEL_SEG; `tests/cswrites.txt` count
  unchanged, still one pair). 286 clocks 4 -> 8 per IRQ0, the 8088 formula
  says faster: say both. `fsx_rland`: `push cs / pop ds / push ds / pop es /
  mov [k_dsel], ds` (est. -2; one pair, as now).
- **I3 `fsx_rcall`/`fsx_rland`: SI and BP across the drop on the STACK**
  (`push si / push bp` in fsx_rcall after `cli`, `pop bp / pop si` at
  fsx_rland): `fsx_rent` and `fsx_rdownf`'s store of it go. Est. `.text` -6,
  `.mega` -4. `fsx_rwin` stays (fsx_rtick's hook reads it). Check mega_down
  / mega_r286 keep SP, and the 286 reset path (86Box `vm/286-*`).
- REFUSED there: sharing fsx_rtick's two EOIs (-2) costs ~20 clocks on the
  rate period.

`.mega` of `fsx.inc` (kern_mega RAM; PM-only, so 286 instructions are legal):

- **I4 (the big one) `.lowbss` group laid out as an RMD row**:
  `[fsx_rvxep 4][fsx_rexfp 4][fsx_rown 2][fsx_rlow][fsx_rhi 4][fsx_rlo
  4][fsx_rlen 2]` so that `fsx_rlow - RMD_CL` is a pseudo-row (RMD_CL 10,
  RMD_HI 12, RMD_LO 16, RMD_LEN 20; fsx_rdlow's RMD_SEG store lands on
  fsx_rexfp's first word, which fsx_rdownf rewrites at the drop before
  anything reads it). Then `fsx_rcopyf`'s region block (22 bytes) is `mov
  bx, fsx_rlow - RMD_CL / call fsx_rcprow` (est. -16, ES = SS there
  already), and `fsx_rprepf`'s `.run` block from `mov ax,[di+I_SPTR]` to
  `mov [fsx_rseg],ax` (73 bytes) is `mov dx,[di+I_SPTR] / mov cx,[di+I_SIZE]
  / inc cx / and cx,-2 / jnz / mov cx,0FFFEh / push es / push ss / pop es /
  mov bp, fsx_rlow - RMD_CL / call fsx_rdlow / pop es / jc .no / or ax,ax /
  jz .no / mov [fsx_rseg],ax` (est. -39). fsx_rdlow hands the claim the
  EVEN length where the old code handed I_SIZE: the same KB (they differ
  only at a multiple of 1024, which is even). Est. **-55 `.mega`**.
- **I5 `fsx_rdownf`**: EXFP and vx_ep banked by `push ss / pop es / mov
  di,fsx_rvxep / mov si,vx_ep / movsw / movsw / mov si,EXFP / movsw / movsw`
  (28 -> 15, needs I4's adjacency; bank vx_ep at the EXFP site - nothing
  between writes it); IVT 20h pair by `stosw` (-3); `.km`'s stub `mov word
  [di-1], 0EACBh` + `stosw`s (-5, ES = KDATA there, flags from the `sub`
  untouched); `.keep`'s twin stub by `stosw` (-2); msp3 DEFERRED 3 (one
  stub writer for both loops, est. -8 more). `mega_imr1`/`mega_imr2` as one
  word if adjacent (in -1, out -3, fsx_rupf -1; add a `%if`).
- **I6 `fsx_rupf`**: vx_ep back by `mov si,fsx_rvxep / mov di,vx_ep / ss
  movsw x2` (-4), then `ss lodsw / mov dx,[ss:si]` for the fsx_rexfp pair
  (-4; SI survives fsx_rserup's pusha).
- **I7 `.para` shape** (`shr ax,4 / shl dx,12 / or ax,dx`, 8 bytes): the
  base is paragraph-aligned, so `or al,dl / ror ax,4` (5): fsx_rdlow -3,
  fsx_rsvcf (on CX:AX) -3, fsx_rprepf's goes with I4. fsx_rserdn's needs
  ZF = 0 after it (0 saving there).
- **I8 `fsx_rkbax`**: `add ax,1023 / rcr ax,1 / shr ax,9` (-2).
- **I9 `fsx_rmvck`**: mode in DL, value in AX, `stosw` / `scasw` for the
  store / compare + two `inc di` (est. -4).
- **I10 `fsx_rlist`**: ES = PSCR for the whole walk (counters through
  `es:`, the FILE arm loses its `push PSCR / pop es`, `.dm` is `or
  [es:..DMSK], ah`, after fsx_rwalkf `pop ds / push PSCR / pop es / inc byte
  [es:NSTR]`): est. -6; `xchg di,ax / mov bx,di` -1; `mov cl,13` (CH = 0
  after the name loop) -1; tail `SKIPF2` over `mov ah,al` and `SKIPDL1` over
  `clc` -2 (every register but AL is dead after fsx_rlist: its one caller
  reloads by popa). The `cld` stays (the owner's standing decline).
- **I11 `imul` (286)**: fsx_rsvcf `imul cx,[FSV_NRUN],RMR_SIZE / add cx,
  FSX_RSN` (-4), fsx_rsvcsz `imul ax,[es:FSV_NRUN],RMR_SIZE` (-3).
- **I12 `fsx_rsvcf`**: `rms_slot`/`rms_tier` as one word store (-3,
  adjacent: assert); font test `or di,di / jle .nf` (-2) and then `.nf`'s
  `clc` is dead (-1) - the offset is far under 8000h (assert with `%if` on
  `rms_runs - rms_lo + FSXL_RUNS*RMR_SIZE + MX_NBLK*RMX_SIZE + SER_SIZE`).
  (msp3 REFUSED the `clc` alone because CF came from mx_caps.)
- **I13 `fsx_rsvcsz`**: `mov dx,0FFFFh / cmp byte [font_last],255 / je
  .nfnt / inc dx` (-1).
- **I14 `fsx_rxrows`**: RMX order OFF, KB, AUX and `movsw / movsw / mov
  ax,[si+MX_AUX-4] / stosw / sub si,4` (est. -2; rms_xchk reads by RMX_*).
- **I15 `fsx_rsndq`**: `lodsw / stosw / xchg ax,bx / mov ax,[bx]` (-5);
  `inc ax / jz .no` for `cmp ax,0FFFFh / je` (-2).
- **I16 `fsx_rsndup`/`fsx_rsnddn`**: `mov bx,bp / call fsx_rcprow` for the
  two `xchg bx,bp` (-2 each; BX dead, fsx_rcprow keeps BP); fsx_rsnddn
  `mov bx,sp / and [ss:bx+12],ax` for `push bp / mov bp,sp / and [bp+14] /
  pop bp` (-1).
- **I17 `fsx_rvup`**: `ss lodsw / mov [di],ax` (-3). `fsx_rvdn`: `inc ax /
  jz .k / dec ax` (-1).
- **I18 `rms_rseq`**: `.done .. pop ax / SKIPF2 / .end: xor ax,ax / xor
  dx,dx / jmp short .out` (-2).
- **I19 `rms_xfer`** (real-mode disk transport, per-run: PROVE with a
  unicorn A/B over an int 13h stub, same CX/DX/AL/ES:BX sequence): row
  pointer in DI and tries in BP (eleven `[ds:bp+x]` lose 3Eh; bounce copy
  `push di / pop di`): est. -8; `xchg` for `mov cx,ax`, `mov bx,ax / mov
  ax,dx` (-3); `.ok: CLC_OR_STC .fail` (-2); `rms_rofs` before `rms_rbuf`
  so `les bx,[rms_rofs]` and `les di,[cs:rms_rofs]` (-9); `mov [rms_xdh],
  ax` (AH = 0, head < 256) also zeroes the adjacent `rms_xbn`, so `mov byte
  [rms_xbn],0` goes (-5); dpt store through ES (-1); `test byte
  [di+RMS_UNIT],80h` (-1).
- **I20 `rms_xcopy`**: `dec bp / dec bp` and `inc bp` for `mov bp,1` / `mov
  bp,2` (-3); tail `.e: mov ax,bp / stc / SKIPCX2 / .ok: xor ax,ax` (-1).
- **I21 `rms_spk`**: `mov [es:PIC*4+2], ds` (-2), `mov cx, ds` (-1), `and
  word [snd_ch2mode],0` (-1), the open's `clc` dead after `xor dx,dx` (-1).
- **I22 `rms_lcopy`/`rms_lend`** loading their own pairs off SI (est. -5).
- **I23 `fsx_rwalkf`** (`.cold`, kern_mega, PM-only): `enter FSW_SIZE,0` /
  `leave` with locals at `[bp+x-FSW_SIZE]` (-5); kind dispatch `cmp
  cl,DVK_DRV / ja .tono / jb .bios` (-3); `mov al,[dsk_cylrun] / or ch,ch /
  jns .cy / mov al,1` (-5, the TRACK_RUN arm keeps `xor al,al`); `or ch,ch /
  jns .fl` (-1); `push word PSCR / pop es` (-1).

Shared, smaller or needing a decision:

- **I24 `fsx_page_v`'s index test in `.text`** (-3 on a VGA machine, +7 on
  a CGA/Hercules one after the slide): REFUSED - against SPEC.md 2.10.9's
  direction.
- **I25 vid_setmode, MCGA's clear BEFORE the bank and ink** (one more
  3-way compare after int 10h): est. -6, but it reorders the clear against
  the ink write on an MCGA: not byte-identical on the glass, not taken.
- **I26 `vx_ep` resting on `vx_null:KERNEL_SEG`** instead of 0: both 7-byte
  `test [vid_avail],VID_A_VESA / jz` guards (vid_cga_equip, fsx_rdownf)
  could go; megainit.inc tests `[vx_ep+2]` against 0 and several rows read
  it. Est. -14, cross-file (mega-g, tests).
- **I27 vid_depth_set's VESA arm** `mov ax,[vx_bpp] / xchg al,ah` (-1) if
  every writer of vx_bpp stores a word with a zero high byte (vx_boot_x
  does; check CTRL.DRV's attach and vesa.asm:758).
- **I28 cpu_detect's sentinel as the pushed pad** (-2 `.ovl`): moves the
  x87 probe's timing; hardware-only, not taken.
- **I29 fsx_run's release loop counted in AL** (-1/-2): leaves CX != 0 at
  the package's entry where it is 0 today - a package could lean on it.
  REFUSED.
- **I30 kern_big's `vid_bk.seq` parity `db 0`** is reclaimable by whoever
  has an odd byte ahead of the hot routines (my total there is even).

## REFUSED

- I24, I25, I28, I29 above, with their reasons.
- fsx_rtick's EOI dedupe (-2, +~20 clocks a rate period).
- `push cs` + near call for `.mega` -> `.mega` far entries (`mega_ishif` x4,
  `mega_rmaskf.nv`, `fsx_rcopyf`: -1 each): `os88ovlchk`'s `.mega` rule
  refuses `push cs` there. CROSS-FILE 3.
- fsx_mode calling fsx_caps on kern_big as kern_small does: after the
  collapse `[vid_ndisp]` is 1 and display 2 would refuse.
- fsx_page's page-count test removed (packages are trusted): changes a
  documented refusal; would be WANTS THE OWNER, not proposed.

## READ / NOT READ

Read closely, every routine: `fsx.inc` 147-1500 (shared `.text`), 1500-1710
(kern_mega `.text`), 1726-3275 (`.mega` door, drop and return), 3363-3536
(fsx_rwalkf), 3578-4435 (the twins) - the twins and fsx_rsnddn's `.v` loop
once, for shapes only; `viddet.inc`'s resident `.text` (vid_depth_set,
vid_6845_prog, vid_setmode, vid_wipe, vid_cga_equip, vid_ink_apply, the
rowbase family, gfx_ink, vid_text); `vidsel.inc`'s resident `.text`
(vid_reboot, vid_bk, vid_kind_of, vid_ctx_rect, vid_ctx_ptr, vid_ctx_act,
vid_disp_of/find/planes, vid_pt_clamp, vid_dual_ok, vid_span_*);
`vidext.inc`; `cpudet.inc`.

NOT read: `fsx_run`'s door comments in full (lines 330-460 read as code);
`os88la.inc`/`os88ub.inc` as the twins include them (SDK, frozen);
`viddet.inc`'s `.boot2` hunks and VID_APPLY (boot's, m-ctrl's);
`vidsel.inc`'s `.ovl`/`.boot2`/`.modu`/`.boot3` hunks; `vx_boot_x`
(`.boot3`, boot's); `vid_ink_apply` and `vid_pt_clamp`/`vid_disp_find`/
`vid_span_one` for anything beyond a first look (hot-adjacent, tight).

## WANTS THE OWNER

- **kern_mega: `fsx_caps` striking id 9 inside a real-mode bracket** (the
  helper testing `[fsx_rmode]` too): -4 kern_mega `.text`, and fsx_caps
  then agrees with fsx_mode there, where today it offers a mode fsx_mode
  refuses. A visible answer changes; not built.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **sched (`sched.inc:3063-3072`)**: the comment on `sch_cur` says
   fsx_mine refuses on the RANGE of `[fsx_task]`; with IN HAND 1 it compares
   the word with zero. The comment wants one sentence changed (no byte).
2. **m-desk (`extmod.inc`, EXTD.DRV)**: `EXTF_ENTER` reading `[fsx_wdisp]`
   itself and keeping AL would take `push ax / mov al,[fsx_wdisp] / pop ax`
   out of fsx_mode: -5 resident, est. +3 in the module.
3. **tools (`os88ovlchk.py`) + mega-***: a `MEGACALL` macro (`push cs` +
   near call, COLDCALL's shape) for `.mega` -> `.mega` far entries, with
   the gate's exemption: -1 a site, 6 sites in `fsx.inc`, 9 in `mega.inc`.
4. **mega-g (`megainit.inc`)**: I26.
5. **mega-e (`mega.inc`)**: `mx_caps` returns CF = 0 (msp3's note) - still
   undocumented; I12 no longer needs it.

## ROWS TO RUN (named, not run)

For IN HAND: `wireball`, `wireballvideo`, `wireballmono`, `dispfsx`,
`dispfsxherc`, `dispfsxcga`, `dispmodex`, `vidmodex`, `pxfsx`, `skies`
(fsx_wait, fsx_page, fsx_page_v, fsx_insync, fsx_mode's arms), `vesafsx8`,
`vesafsx`, `mega-vesafsx8`, `mega-vesafsx`, `megarmb`, `megarmb286`
(fsx_krow's strike, the id-9 refusals, `[fsx_rwhy]`), `tracker*`/`trkspk`
(FSXW_FRAME under a worker and a speaker ring), `fsxclip`, `isotronsmall`
(kern_small), `bootsmoke`, `smallboot`, `small128`, `disp*`, `dispreboot`,
`mcga`, `mcgaext`, `ega*`, `dispsaver`, `dispherc1`, `dualcheck`,
`dispcheck`, `dispfit`, `dispdrag`, `bigsave`, `dispsave`, `vesasu`,
`vesaext2`, `megaext`, `vesashut`, `mega-vesashut` (vid_setmode,
vid_cga_equip, vid_depth_set, vid_bk, vid_ctx_act, vid_dual_ok,
vid_disp_planes, vid_reboot), `cpup` and any About/CPU row (cpu_detect),
`hotpar`, `stkbalance`, `t_resident`, `megaseg`, `buildmatrix` (`NOVIDEXT`,
`VGA_DIRTY`, `VIDEO=` knobs pass through vid_setmode and fsx_krow).

## DEFECTS FOUND

None so far.
