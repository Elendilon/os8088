# ksp25 agent "vga" - kernel/vga12.inc

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: `t_vga.py`, base bytes against
tip bytes, over every kind (span, blit4, blitp, fill, gray, pat, save, rest,
scroll, spans, pts): kern_big 2,200 cases and kern_small, 0 mismatches;
kern_mega 0 mismatches in every kind but `fill`, which the harness cannot run
there on the BASE either (same source as kern_big's, which passes). Gates: the
four builds (hotpar green, t_khpknobs included), stkbalance 0, ovlchk,
checkdocs.

| kernel | `.text` | `.vga` | `.lowbss` | resident |
|---|---:|---:|---:|---:|
| kern_big / kern_emu | -26 | -80 | -2 | **-108** |
| kern_small | -10 | - | 0 | **-10** |
| kern_mega | -108 | - | -2 | **-110** |

Kernel size pass 25 ([BRIEF.md](BRIEF.md)), the RESIDENT agent for
`kernel/vga12.inc` (the VGA planar primitives, SPEC.md 5). Branch
`ksp25-vga`, base `f04724c0a` (the brief's commit, build 897). Figures are
ASSEMBLED bytes (`/home/user/ksp25/bin/secs.py`; per routine, map spans).

**This is the CHECKPOINT note** (the owner's instruction, 2027-01-01): it is
written so another agent can take the file over cold. TAKEN is what is
committed; IN HAND is what was in the tree when the checkpoint came; IDEAS is
everything priced or noticed and not built.

## BASE AND TIP

See the table at the end of TAKEN once the in-hand batch is gated. At the
checkpoint nothing but this note was committed.

## TAKEN

None committed at the checkpoint. (Updated below when IN HAND is gated.)

## IN HAND (uncommitted at the checkpoint; saved as
`/home/user/ksp25/handoff/vga-wip.patch`, 1,085 lines, applies to
`f04724c0a`)

Every edit is in `kernel/vga12.inc`. The tree ASSEMBLES on all four kernels.
Scratch-assembled deltas against the base (map spans):

| kernel | `.text` | `.vga` | `.lowbss` |
|---|---:|---:|---:|
| kern_big / kern_emu | -26 | -80 | -2 |
| kern_small | -14 | - | 0 |
| kern_mega | -108 | - | -2 |

`t_hotpar`'s pinned entries are all at EVEN shifts on kern_big and
kern_small in this state (scratch check off the maps; not yet `make`).

The items, with what is proved and what is left:

1. **`vga_blit_span`** (`.vga`; `.text` on kern_mega) 142 -> 119, **-23**.
   The colour stays in AH from the door to its `out` (x1 is clipped in DI),
   so `mov ah, [gfx_color]` goes; `mov [gfx_color], ah` for `mov al, ah /
   mov [gfx_color], al`; both mask lookups index through DI, so SI is never
   written and its push/pop go; the byte span stays in CX and `or si, si`
   goes (the `sub`'s ZF survives VSEG's `mov` and `mov es, ax`); one byte
   across is `and bl, bh / jmp short .right`. Per run on an 8088: about
   -80 clocks (`mov al,ah`+accumulator store 21.7 -> direct store 17.4;
   `mov ah,[m]` -17.4; `mov si,cx`, `mov cx,si`, `or si,si` -8.7 each;
   push/pop SI -27; `mov di,ax`-style copies equal). Same port writes in the
   same order, same framebuffer writes. **PROVED**: unicorn A/B, 400 random
   runs (off-screen, one byte, multi-byte), planes, per-byte write counts,
   the port trace, BX/DX/SI/BP/ES/DS and `[gfx_color]` identical
   (`scratch/vga/h/t_vga.py`, kind `span`), and 400 whole `gfx_blit4` calls
   on VGA (kind `blit4`: flat, dithered, random, run art; odd x; off-screen).
2. **`vga_blit_prow`** 288 -> 265, **-23**, and `.lowbss` **-2**. Both edge
   masks go to AH/AL and ONE accumulator store (`[vga_pr_lm]` word);
   `vga_pr_sh` (the odd-x flag, a `.lowbss` word written every row) is gone:
   x is pushed once (`push dx`) and popped at the rcr pass (`pop ax / test
   al, 1`); the `clc` at each plane row of the rcr pass went (TEST clears CF
   for the first, `add si, VGA_PB` cannot carry for the rest); `dec ax` for
   the second `mov ax, 0x0F01`; `call vga_gc_reset` moved to the top so the
   extra stack word is not under it (max depth unchanged). The `.g` decode
   loop is untouched and at an even shift. **PROVED** by the same `blit4`
   kind (the decoder rows) - 0 mismatches. SPEC.md 39.22 names `vga_pr_sh`
   (line ~89000): **to update in the same commit**.
3. **`gfx_blitp_v`** 426 -> 413, **-13** (kern_mega's `gfx_blitp` -15).
   `.probe`'s `clc / jmp short .exit` is a SKIPF2 (`test ax, imm16` over
   `.nopop`'s `pop ax` and `.no`'s `stc`); `mov [ss:vga_pr_sg], es` for
   `mov bp, es / mov [ss:..], bp`; `sub bp, di` for `sub bp,
   [ss:vga_pr_n]` (DI still holds it: `gfx_rowbase`'s documented clobbers
   are AX/CX/DX); the two mask lookups index through DI into CX, no
   push/pop BX; ONE `cmp byte [vid_planes], 4` with `jb .nopop / ja
   .packed` (it was asked twice; `.packed` is a block among the exits that
   asks the probe's question and ends `jmp short .exit`); `xchg ax, bx` for
   `mov ax, bx` (kern_mega keeps the `mov`, for its `.fpl` parity: an
   `%ifdef KERN_MEGA`); `mov bp, ROW_BYTES` for `mov bp, [vid_stride]` (a
   planar row, as every other planar body steps); the clipped `.row` loop
   banks BX/CX/DX/SI once and reads the byte column back off that bank
   (`mov bp, sp / add ax, [bp+4]`). **PROVED**: unicorn, 400 cases (aligned,
   a walk's off-grid piece, probe, packed through a stub `vx_ep`, 1bpp
   refusal, bad args): planes, ports, registers and CF identical. **ONE
   DIFFERENCE, deliberate**: a PROBE (DI bit 15) now returns ZF = `(x &
   0F958h) == 0` where it returned ZF = 0 - SKIPF2's `test`. The slot's
   answer is CF (SPEC.md 5.4.3.2) and every package reads CF alone (`jc` /
   `jnc` after all 23 `OSAPI_GFX_BLITP` sites under `apps/`, grepped). If
   that is not acceptable, put `clc / jmp short .exit` back (+2).
4. **`vga_prow_emit`** 115 -> 104, **-11**. BL = the right mask, loaded once
   for the four planes (three `ss:` reads a plane went); `mov dl, VGA_GC &
   0xFF`; `push bp / pop bp` gone (neither caller reads BP after: the header
   says so now); `dec cx / jnz .pf` with `jcxz .pnext` below and `inc cx` on
   the whole-row path for `cmp cx, 1 / ja` and `dec cx / jz`; both masks
   whole is `mov al, ah / and al, bl / inc al / jnz .pedge`. Faster per
   plane. **PROVED** through `blit4` (decoder rows) and `blitp` (masked
   rows).
5. **`vga_solid_rect_v`** 193 -> 191, **-2**: `or si, [gfx_rspan] / jz
   .reset` (SI is zero after the left column's loop, so the `or` is the load
   and the test), and from there SI is the span and BX counts rows (they
   were the other way round). Every loop is the same instruction on the
   other register: cycle-neutral, and -9 clocks a fill at the test. Both
   KHP arms edited alike. **PROVED**: unicorn `fill` kind, replace and XOR,
   400 rects.
6. **`gfx_fill_gray_raw_v`** 162 -> 158, **-4**: the AAh/55h pattern by
   `mov al, [gfx_ry1] / shr al, 1 / sbb bx, bx / xor bx, 0xAAAA` (both
   halves, so the first `mov bh, bl` goes; no branch); `jcxz .reset` for
   `or cx, cx / jz`. **PROVED**: `gray` kind, 400.
7. **`gfx_fill_pat_raw_v`** 131 -> 129, **-2**: the same `jcxz`. **PROVED**:
   `pat` kind, 400.
8. **`GFX_SCROLL_PLANAR`** (`gfx_scroll_v`, 84 -> 82, **-2**): the row loop
   is `mov cx, dx / rep movsb / add si, bx / add di, bx / dec ax / jnz` -
   both cursors advance, the width and the count ride in DX and AX, DS is
   the framebuffer's for the whole walk. It switched DS there and back and
   counted in memory every row: 22 bytes and ~132 clocks of loop round the
   `rep movsb`, now 11 and ~46 (**~-86 clocks a row**, ~6% of an 80-byte
   row). **PROVED**: `scroll` kind on the VGA model with write mode 1.
9. **`vgas_bankcopy`** (the 1bpp scroll, every kernel) 132 -> 128, **-4**:
   the fast path keeps `[vgas_nb]` in AX and the rows in BX and switches DS
   once a scroll (**~-87 clocks a row** on CGA/Hercules, of ~830 for a
   40-byte row); four `xchg ax, r` for `mov r, ax` where AX is reloaded
   next. The `KHP_MONOSCROLL` arm (off everywhere) was SEPARATED from the
   shipped arm, same instructions: **`t_khpknobs` must still assemble it -
   not yet run.** **PROVED**: `scroll` kind on CGA and Hercules geometry,
   whole-bank and `.gen` dy.
10. **`gfx_blit4`** -2 (every kernel): `jcxz vga_b4out` for `or cx, cx /
    jz`. ~-9 clocks a blit. Covered by the `blit4` kind only AFTER this edit
    is re-run (it was made after the 3,600-case run): **re-run `blit4`**.
11. **`gfx_spans`** -5 and **`gfx_sp_next`** -5 (KERN_BIG builds):
    `gfx_sp_next` keeps DX (x2 lives in DI; `es lodsw` for x1), so the VGA
    row loop's `mov dx, VGA_GC` and `mov cl, al` go; its tail is `add ax, bp
    / xchg ax, di / mov ax, cx / ret` with no `clc` (a row base plus a byte
    column cannot carry - gfx_rect_setup's own argument); `mov ax,
    [gfx_sp_row] / mov bp, ax`. `sw_spans` (softgfx.inc) overwrites DX and
    CX straight after the call (read). **NOT YET PROVED**: needs a `spans`
    harness kind (ksp21's shape: VGA, CGA, linear 1bpp; y off both edges).
    gfx_sp_next's ENTRY sits at an odd shift (gfx_spans is -5); see IDEAS 1.
12. **`gfx_scroll_1`** -4 (every kernel): `and di, 7` for `test di, 7`; the
    column/width block through DI, no push/pop and no memory `sub`; ONE
    store of `[vgas_ydst]` (the down arm moves y2 into BX: BX is not read
    again - VESA.DRV's `vxp_scroll` reads the six cells only, read).
    **PROVED** by the `scroll` kind? NO - those edits were made after the
    run: **re-run `scroll`**.
13. **`gfx_pt_miss`** 48 -> 42, **-6** (KERN_BIG): the four box compares and
    the row-table load run while DS is still the kernel's (five `cs:`
    went), the array's segment goes back last (`mov ds` writes no flag) and
    SKIPF1 makes CF = 0 over the `stc`. **NOT YET PROVED**: needs a
    `gfx_points` harness kind (ksp21's `pts`).

What is left before the batch can be committed: re-run `t_vga.py` on the
current tree (all kinds), add `spans` and `pts` kinds, `make` / `make small`
/ `make emu` / `make mega`, stkbalance base against tip (SKIPF1/SKIPF2 are
read as data: check no new finding), SPEC.md 39.22's `vga_pr_sh` sentence.

## IDEAS (priced or noticed, NOT built)

`.vga` / the planar bodies:

1. **gfx_sp_next with x1 in DI and x2 in AX** (est. -4 more, KERN_BIG):
   `es lodsw / xchg ax, di / es lodsw / mov [gfx_sp_si], si` (-1 against
   `add word [gfx_sp_si], 4` + the two loads), `mov ax, [vid_cwm1]`
   (accumulator, -1), the columns shifted in place with `sub ax, di / xchg
   ax, bx` (-1), tail `lea di, [bp+di] / mov ax, cx` (-1, and CF = 0 is the
   `sub`'s, no carry argument needed). Check: `sw_spans` reads AH/AL, BX,
   DI, ES only. Pair with a byte in gfx_spans so gfx_sp_next's entry is at
   an even shift.
2. **The five VGA bodies take `[gfx_roff]` from AX** (est. -3 each, -15
   `.vga`, ~-13 clocks a fill): `gfx_rect_setup` (softgfx.inc, the gfx
   agent's) returns with AX = `[gfx_roff]` on both arms (`mov [gfx_roff], ax
   / ret`), but its header documents AX as clobbered. With that documented,
   `xchg ax, di` straight after the `jc` replaces the first `mov di,
   [gfx_roff]` in vga_solid_rect_v, gray, pat, and `xchg ax, si` in save
   (restore: DI). CROSS-FILE 1.
3. **vga_blit_span's two clamps out of line** (+4 bytes, -24 clocks a run):
   the common path takes two TAKEN jumps (`jns .x1ok`, `jl .x2ok`). A speed
   idea, not a size one: WANTS THE OWNER if ever wanted.
4. **`les di, [gfx_blit_ro]` in vga_blit_span** (+1 byte net, -17 clocks a
   run): gfx_blit4's `.vga` arm would store the VGA segment in
   `[gfx_blit_tb]` (unused on the planar path) once a blit. Speed, +1.
5. **`mov word [ss:vga_pr_ps], VGA_PB` once a blit instead of once a row**
   (0 bytes, ~-25 clocks a decoder row): move it from vga_blit_prow to
   gfx_blit4's `.vga` arm beside `mov byte [gfx_blit_pok], 1`. It is 7 bytes
   (odd) into gfx_blit4's head: needs a parity partner there.
6. **gfx_blitp_v's `.out`** (KERN_BIG): `mov ch, 0 / mov cl, [gfx_bp_hk] /
   jcxz .nohk / GFXDLEAVE` with no `pushf`/`popf` (-1, ~-11 clocks a blit;
   CX is dead there and GFXDLEAVE banks flags itself). BUILT AND BACKED OUT
   for parity only (gfx_blitp_v + vga_prow_emit must be even in front of
   vga_solid_rect_v): take it with any other odd byte in those two.
7. **gfx_blitp_v's `.row` loop with DS left on the planes** (+1 byte, ~-44
   clocks a masked row): `cmp bx, [cs:vid_ch]` and no `push ds / mov ds /
   pop ds` a row. Speed.
8. **gfx_fill_pat_raw_v's row setup shared** (`mov si, [gfx_rrows] / mov
   bx, [gfx_ry1] / and bx, 7` is in `.col` and in the interior): -4 as a
   called helper, +105 clocks a pattern fill - REFUSED on speed unless the
   owner wants it (see REFUSED).
9. **vga_save_vram_v / vga_restore_vram_v**: read, nothing found but
   IDEA 2. `mov bl, [vga_pn] / xor bh, bh` has no shorter form (BH would
   load `vga_pm`).
10. **vga_p4build**: `mov si, bx / shl si, 1 / mov [ss:si+vga_p4tab], dx`
    against a running SI: 0 net. Nothing.

`.text`:

11. **gfx_dnest biased by one** (0FFh = no hook): `inc byte [gfx_dnest] /
    jnz gfx_dent_out` in gfx_disp_enter and gfx_disp_enter_n, -5 each,
    **-10 `.text`** on kern_big/emu/mega and faster. Every reader changes
    its constant at the same size: vga12.inc's own, `font.inc:427, 1256`,
    `wm.inc:6860, 7017`, `extmod.inc:1865-1868, 2082`. CROSS-FILE 2.
12. **gfx_clip_run with the rect block in SI and the fragment in DI** (est.
    -6, every kernel): `mov [si], ax ...` stores, `mov ax, [di] / mov bx,
    [di+2] ...` loads (same clocks under the fetch floor), the count in BP
    (push/pop BP, +27 clocks a clipped primitive). Not cycle-neutral:
    WANTS THE OWNER if wanted (LAST-DROP-BYTES 7.10 says never convert its
    pops to the ladder; this is a different change).
13. **gfx_blitd's `db 0` PARITY pad** (VID_EXT builds): goes with any odd
    byte between gfx_points and gfx_blit4 on kern_big. kern_small has a
    PARITY `nop` after gfx_pt_miss's place for the same pairing.
14. **gfx_ls_box, gfx_points' loops (GFXPT_LOOP), gfx_pt_row**: read once
    in the stripped view, NOT closely. gfx_ls_box's no-rect tail (`mov ax,
    1 / ... / dec ax`) and its four clamps look minimal.
15. **gfx_xor_strips, gfx_frame, gfx_xor_rect_d, gfx_save/gfx_restore/
    gfx_sr_tail, gfx_sub_arm, gfx_sub_off**: read; nothing smaller found
    that keeps the drawing order. gfx_sub_arm's six range compares (19
    bytes) have no shared helper in reach.
16. **thm_desk (OS88_WALL)**: `call gfx_fill / clc / ret` twice is the same
    10 bytes as the present `.clc` sharing. Nothing.
17. **gfx_pen_dis**: ksp21's refusal (ZF/SF out of OSAPI_GFX_PEN_CF)
    stands; the flag-neutral spellings are the same 24 bytes.
18. **gfx_lock / gfx_unlock**: read in the stripped view only; nothing
    noticed. gfx_unlock's tail from `call fpg_finish` on NOT read closely.
19. **gfx_blit4's body** (`.run` scan, `.emit`, `.ebudget`): H2, read, not
    touched. `push cx / mov dx, cx / mov cl, 5 / shr dx, cl / pop cx` has
    no shorter form.

`.cold` (gfx_blit1_x and the walks; NONE built, all estimated):

20. **gfx_blit1_x's left clip**: `push ax / neg ax / shr x3 / add si, ax /
    pop ax / xor ax, ax` - the pop is zeroed at once: drop the push/pop,
    **-2**, every kernel. Rare path.
21. **its top clip**: `neg bx / xchg ax, bx / push dx / mul bp / add si, ax
    / pop dx / xchg ax, bx / xor bx, bx` for the push/mov/neg/.../pop AX
    form, **-2**, every kernel.
22. **its x clip**: `mov di, [vid_cw] / cmp ax, di / jae .none / sub di, ax
    / cmp cx, di / jbe .xright / mov cx, di`, **-6**, every kernel, faster.
    Identical unless x + w wraps 16 bits (w >= 64,816), where the old code
    skipped the clamp: say so.
23. **its y clip**: the same with `[vid_ch]`, **-6**, strictly identical
    (rows <= 255).
    Items 20-23 are all before the row loops: -16, even, so `.row`/`.fast`
    keep their parity. Needs ksp21's `b1` harness kind (VGA pens and 1bpp,
    x/y off screen).
24. **`.pen` / `.pvga`** (VGA kernels): `mov bh, al / and bh, bl / jz
    .peninv / and ah, bl / jz .pen1` (the two `or r, r` go, **-4**: AH is not
    read at `.peninv`); `xor bl, 0Fh` for `not bl / and bl, 0Fh` and `xor
    ah, 0Fh` for `not ah / and ah, 0Fh` (**-4**: both are inside the low
    nibble after `and ax, 0F0Fh`); `mov [gfx_b1sq+1], ah / mov bh, 2 / mov
    [gfx_b1sq], bh` (**-1**); `inc ax` for `mov al, 1` (**-1**, AL is 0).
    The BANDCOMP arm (`.ppol/.pturn`, BANDCOMP is defined in kernel.asm):
    load `[gfx_b1adp]` into AL once, `inc bl / jz .plit / xor al, 3 / .plit:
    cmp al, 2 / jne .pdone` - est. **-13**. All after the row loops.
25. **`.done`'s teardown**: `mov dl, VGA_SEQ & 0xFF` for `mov dx, VGA_SEQ`
    (-1; also at `.penres`, -1, but that one is BEFORE the row loops: pair
    it). **`mov byte [gfx_b1act], 0` at the exit looks DEAD (-5)**: `.argok`
    clears the pair at every entry and gfx_blit1_x is the only reader - but
    READ THE COMMENT above it (line ~6716) and VESA.DRV's `vx_b1` before
    taking it; not verified.
26. **`.notail`'s head mask**: `cmp byte [gfx_b1hm], 0 / je / mov ch,
    [gfx_b1hm]` through DL (dead after `push dx`): -1 (or -2 through AL on
    VID_EXT builds, where AX is dead after `push ax`; NOVIDEXT reads AX).
    Before the loops: pair it.
27. **`add ax, cx / mov di, ax / mov [bp+14], di`**: `xchg ax, di` (-1, AX
    is reloaded next). Before the loops: pair it.
28. **`.frags`**: the five stores through `mov di, gfx_cl_x1` (-2); `mov
    di, ax` -> `xchg ax, di` in the piece setup (-1, the source says it was
    held for parity).
29. **gfx_b4piece's `.cemit`**: `call ct_cw_gfx_fill` (near; it exists,
    kernel.asm:8518) for `call KERNEL_SEG:cw_gfx_fill`, -2 (vsp1 r2-big's
    CROSS-FILE). Rare path, +35 clocks a column run.
30. **`.head`** (the off-grid head column): the mask is `(~(FF >> w)) >>
    p`; the xchg dance could lose 2-3 bytes. Cold; not worked out.
31. **thm_set, api_thm_set_x**: NOT read closely.

## REFUSED

* **`vga_pr_sh` read off the stack with `mov bx, sp / test byte
  [ss:bx+16], 1`**, and **by the left mask's parity** (`test byte
  [ss:vga_pr_lm], 0FFh / jp`): both work; the `push dx` / `pop ax` form is
  3 bytes smaller and was taken.
* **`pushf` after `shr bx, 1` / `popf / jnc`** for the same flag: CF = 1 at
  the rcr pass then needs its `clc`; the pushed-x form wins.
* **Map Mask bits 4-7 as a loop sentinel** (`shl bh, 1 / jnc`, -3 in
  vga_prow_emit and gfx_blitp's `.fpe`): the port would be written 11h,
  22h... - ksp21's refusal of the same kind (the port write differs).
* **The defensive `cld`s** in vga_prow_emit and gfx_blitp: the owner's
  standing decline.
* **gfx_bp_hk as a WORD** (`mov cx, [gfx_bp_hk] / jcxz`, -3 code): +1
  `.bss`, which moves the parity of every `.bss` word after it.
* **The pattern fill's row setup as a helper** (IDEAS 8): +105 clocks a
  fill for -4.
* **`les si, [gfx_sp_si]`**: VESA.DRV reads `gfx_sp_seg, _si, _n` as three
  consecutive words (`VXB_SPANS`, vxabi.inc - frozen), so the pair cannot be
  turned round.
* **gfx_sp_next returning ZF for a zero span**: the one-byte arm's `and ch,
  cl` rewrites it.
* **kern_small's inline miss arm like gfx_pt_miss's**: 35 bytes either way.
* **vga_sr_dq's stub**: ksp21's refusal stands (`.done` is 170 bytes off).
* **gfx_b4piece's `pushf / add si, di / popf`**: ksp21's refusal stands.

## READ / NOT READ

Read closely (source and listing bytes): vga_blit_span, vga_p4build,
vga_blit_prow, gfx_blitp / gfx_blitp_v, vga_prow_emit, vga_solid_rect(_v),
gfx_fill_gray_raw_v, gfx_fill_pat_raw_v, vga_save_vram_v,
vga_restore_vram_v, GFX_SCROLL_PLANAR, gfx_scroll_1, vgas_bankcopy,
gfx_spans, gfx_sp_next, gfx_pt_miss, gfx_blit1_x's head to `.penres`.

Read once (comment-stripped, no listing): everything else in the file,
including gfx_disp_run and the hooks, gfx_clip_run, gfx_points, gfx_ls_box,
gfx_blitd, gfx_blit4, the theme pens, gfx_lock, gfx_blit1_x's loops, `.pen`,
`.frags`, the walks and pieces.

NOT read closely: gfx_unlock's tail, thm_set, api_thm_set_x, gfx_points'
three loop expansions, the GFXAUDIT arms (a diagnostic build).

## WANTS THE OWNER

None required. (IDEAS 3, 4, 7 and 12 are speed-for-bytes trades in the
OTHER direction or a small cycle cost; they are listed, not proposed.)

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **softgfx.inc (gfx): `gfx_rect_setup` returns AX = `[gfx_roff]`** on
   both arms; if its header says so (`out: AX = the offset too`), vga12's
   five bodies save 3 bytes and ~13 clocks each (IDEAS 2), -15 `.vga`.
2. **font.inc (gfx), wm.inc (wm-a/wm-b), extmod.inc (m-desk): `gfx_dnest`
   biased by one** (IDEAS 11): -10 `.text` in vga12.inc, 0 elsewhere.
3. **kernel.asm (core)**: `ct_cw_gfx_fill` serves IDEAS 29.

## ROWS TO RUN (named, not run)

* `hotpar`, `stkbalance`, `khpknobs` (fast tier).
* vga_blit_span, vga_blit_prow, vga_prow_emit, gfx_blit4: `blitcut`,
  `b4walk`, `dispblit`, `dispstrad`, `atblit`, `atblitvga`, `blitplane`,
  `dispblitp`, `vesablit4`.
* gfx_blitp: `dispblitp`, `blitpwalk`, `paintwalk`, `blitplane`,
  `paintundo-vga`, `vesa` (the packed arm).
* fills: `fillpat`, `dispblitp`, `gfxewalk`, `dispsave`, `bigsave`.
* scroll: `npscroll`, `drvscroll`, `small128`, `dispscroll*` (grep
  `gfx_scroll` in tests/suite.py), on VGA, CGA and Hercules; `vesa*` for
  VX_SCROLL's cells.
* gfx_spans / gfx_sp_next: `spantest`, `spantest-vga`, `paintundo-vga`,
  `skiesspan`.
* gfx_pt_miss / gfx_points: `gfxpoints`, `ptsext`, `ptsmix`, `gfxewalk`,
  `mcseg`, `mcperf`.
* kern_mega: the `mega-` twins of the above in `tests/megaport.txt`.

## DEFECTS FOUND

1. gfx_blit1_x's left clip banks and restores AX and then zeroes it (IDEAS
   20): two dead bytes, not a behaviour defect.
2. vga_blit_prow's `clc` before each plane row of the rcr pass was never
   needed (CF is clear on every arrival).
