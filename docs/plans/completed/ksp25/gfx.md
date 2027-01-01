# ksp25 agent "gfx" - softgfx, font, icons, band, blank

## LANDED (by the landing agent; this section wins over what follows)

font.inc's F1-F19 are committed as one batch. Proof: `h_font.py`, base bytes
against tip bytes, 1,500 cases each on kern_big, kern_small and kern_mega, 0
differ; all eleven planted breaks go red. F4-F6 (the two-display entry) are by
reading. Gates: the four builds (hotpar green), stkbalance 0, ovlchk, checkdocs.

| kernel | `.text` | `.bss` | resident |
|---|---:|---:|---:|
| kern_big / kern_emu | -136 | -2 | **-138** |
| kern_small | -54 | 0 | **-54** |
| kern_mega | -134 | -2 | **-136** |

`tests/vidext.txt`'s font.inc line goes from 4 dispatch sites to 3 (the gate
asked): `font_ink`'s unreachable `[vid_mono]` test is gone with the routine.

**softgfx.inc's S1-S7 are LANDED too** (the harness agent, in a commit of
their own), as drafted, with S5 and S7 written from IDEAS I1 and I2 and one
byte more in `sw_spans` (`xchg ax, dx` for `mov al, dl`), which also keeps the
hot routines behind the file at an even shift.

| kernel | `.text` (all resident) |
|---|---:|
| kern_big / kern_emu / kern_mega | **-76** |
| kern_small | **-70** |

Proof: `fix-harness/t_softgfx.py` runs the base's bytes and the new ones over
the same noise framebuffer - `sw_fill`, `sw_fill_gray`, `sw_xor_fill`,
`sw_fill_pat`, `sw_save`, `sw_restore` (whole and sub-rect), `gfx_spans`,
`gfx_blit4` and `sw_pairbuild`, on CGA, Hercules and a linear 1bpp geometry,
with and without the row table, clipped and empty rects, random reduction
tables - and compares the whole 64KB, the caller's buffer, every register, CF
and the segments: 1,200 calls a routine on each of the four kernels, 0 differ.
All fourteen planted breaks go red (`--break`). The VGA, `KHP_*` and
two-display arms are not in it (no hunk is in them).

Clocks a call by the brief's model, kern_big, and no call of the 1,200 is
slower: `sw_fill` -48 (-1.4%), gray -40, XOR -69, pattern -18, save -27,
restore -26, `gfx_spans` -25, `gfx_blit4` -293 (-3.7%, its small blits).
`sw_pairbuild` is **+2,860 clocks (0.6 ms), once a boot** (S3: three bytes).

Kernel size pass 25 ([BRIEF.md](BRIEF.md)), section 2's `gfx` row:
`kernel/softgfx.inc`, `kernel/font.inc`, `kernel/icons.inc`,
`kernel/band.inc`, `kernel/blank.inc`. Branch `ksp25-gfx`, base `f04724c0a`.
RESIDENT agent. Figures are ASSEMBLED bytes unless marked est.

**This is the CHECKPOINT note** (the owner's instruction, 2027-01-01): written
before the code was gated, so that another agent can take the area over cold.
The sections below are updated as the work is gated.

## STATE AT THE CHECKPOINT

* **Committed: nothing yet.**
* **In the tree, not committed** - saved as
  `/home/user/ksp25/handoff/gfx-wip.patch` (`git diff` of `kernel/font.inc`
  and `kernel/softgfx.inc` against the base):
  * `font.inc`: every item F1-F19 below. **Assembles on kern_big, kern_small
    and kern_mega** (scratch `nasm`, no `make` yet). A unicorn harness
    (`/home/user/ksp25/scratch/gfx/h_font.py`, lib `hx.py`) compares base and
    tip: 600 cases on kern_big were identical after the harness's own two
    set-up defects were fixed; the 3,000-case run and the planted breaks were
    still running at the checkpoint. kern_small and kern_mega not yet run.
    Parity not yet settled (see PARITY).
  * `softgfx.inc`: items S1-S4 and S6 are written. **Not yet assembled, not
    yet harnessed.** S5 and S7 were about to be written (the edit did not run).
* `icons.inc`, `blank.inc`, `band.inc`: read in full, nothing edited.

## HOW TO RESUME

```
cd /home/user/wt/gfx
S=/home/user/ksp25/scratch/gfx
$S/lst.sh /home/user/wt/gfx big $S/t-big      # tip: bin + map + listing, ~4 s
$S/lst.sh /home/user/ksp25/base/tree big $S/b-big   # base (already there)
python3 $S/sz.py build/kernel.map $S/t-big.map      # per-routine sizes, my files
python3 $S/ls.py $S/t-big.lst font_run_x 480        # a routine's listing
python3 $S/h_font.py big 3000 2                     # base against tip
python3 $S/h_font.py big 700 3 --break xorbl        # a planted defect: must go red
```

`hx.py` loads one assembled kernel at its own segments (`.text`, `.vga`,
`.lowbss`) and runs a routine by name with video geometry for CGA, Hercules,
VGA and a linear 1bpp. **Two traps it already fell into**: LOW_SEG lies INSIDE
KERNEL_SEG's 64KB window, so zeroing 64KB at LOW_SEG wipes the `.vga` rung;
and `font_run_cell` is not a legal call on a planar geometry (`[vid_rseg]` is
0 there and it writes through segment 0).

## TAKEN (in the tree; bytes are scratch-assembled, per routine, not yet gated)

### font.inc

| # | item | big / emu | small | mega | tier, cycles |
|---:|---|---:|---:|---:|---|
| F1 | **`font_ink` written into `font_char_bb`**, its one caller: the call, the ret, its banks of AX and BX (both dead at the call) go; its `GFX_VGA` arm (`mov al,[vid_mono] / or al,[gfx_mono1] / jz .vga` and `.vga`, 14 bytes) could never run - `font_char_bb` is reached only with `[vid_planes]` < 4, where `[vid_mono]` is 1 (SPEC.md 11.96.17.1 says the same); the ink is the CARRY of `add al, 1` carried across six `mov`/`push` to a `jc .srow` (no `sbb ch,ch`, no `test ch,1`); `[font_dith]` is gone - it IS `[gfx_dis]`, carried in CH to `or ch,ch / jnz .dstart` | -36 `.text`, -1 `.bss` | -22, -1 | -36, -1 | **H1/H2 per glyph cell on 1bpp: ~150 clocks faster** (call+ret ~43, four stack ops ~54, three dead-test instructions ~45, `cmp byte [cs:m]` for `or ch,ch`) |
| F2 | `font_char_bb`: x/8 straight into DI after `gfx_rowbase` (it was parked in BX and added back) | -1 | -1 | -1 | per glyph, ~4 clocks faster |
| F3 | **`FONT_DLEAVE`** for `GFXDLEAVEI` in `font_char` and `font_run_x`: the inline leave less its `pushf`/`popf` - neither routine answers in a flag and both open with `fnt_unlazy`'s `cmp`, so the flags were never the caller's | -2 -2 | 0 | -2 -2 | per glyph and per run: 18 clocks faster. **The flags a caller gets back change** (they were the body's last arithmetic, they are the leave's `cmp` now): no contract names them |
| F4 | `font_run_x`: **`mov [font_rn_fg], ax` once, above the display split** (both arms stored it) | -3 | 0 | -3 | multi-display only |
| F5 | `font_run_x` split arm: no `push bx`/`pop bx` (BX is loaded before it is read on every path) | -2 | 0 | -2 | multi-display only |
| F6 | `font_run_x`: `.nosplit` is `call gfx_disp_enter_cd` with no second `[vid_ndisp]` test (the `jbe .onedisp` above took the one-display machine); NOSPLIT keeps GFXDENTERCD | -7 | 0 | -7 | multi-display only: faster |
| F7 | **`[font_rn_k7]` is gone and `[font_rn_pl]`/`[font_rn_dt]` are zeroed by ONE word store** (`.bss` reordered: pl sits before dt; the assert at the foot moved with it). `.escape`, the phase's one reader, takes it from CL (`mov al,cl / and al,7 / or al,[font_rn_pl]`, +1). NOUNAL gets `test cl,7` | -6 `.text` net, -1 `.bss` | 0 | same | **per run: ~31 clocks faster** |
| F8 | **AX stays the run's colour pair to both prologues**: the mono one takes fg/bg by two `xchg al,ah` (two `.bss` loads), the planar one drops `mov ax,[font_rn_fg]` | -2 -3 | -2 | -5 | per run: ~9 / ~14 clocks faster |
| F9 | `.rowb`: x/8 and the room to the right edge taken BEFORE `gfx_rowbase` (it keeps BX and DI), y by `pop ax / push ax`; no `mov bp,sp` and two `[bp]` loads | -4 | -4 | -4 | per run: ~11 clocks faster |
| F10 | **`.p1end`: one store of `[font_rn_k]` and `[font_rn_n2]` written only beside a span** (its one reader is `.rmrow`, entered only on k >= FONT_RN_KMIN) | -10 | -10 | -10 | per run: ~17 clocks faster with no span, ~45 with |
| F11 | **the empty run leaves through `.p1full`**, so `or bp,bp / jz .out` (a relaxed 5-byte jump on kern_big) goes from every run | -7 | -4 est. | -7 | per run: ~25 clocks faster; an EMPTY run ~45 slower, to draw nothing |
| F12 | the run's clip test banks nothing: `wm_clip_test` is "clobbers: flags", and the pen comes back by `mov cx,ax / mov dx,bx` | -4 | -4 | -4 | per clipped run: ~90 clocks faster |
| F13 | `.rm`: `test cl, 7`; and `.jrmu`, a hop behind the padded walk's exit, so the aligned run falls through a 2-byte `jne` where it took a relaxed jump's `je +3` | -1 -1 | 0 | -2 | aligned run ~12 clocks faster, off-grid ~12 slower (and ~150 faster by F16) |
| F14 | `.rmu` tail: the left mask built in DL (`mov dl,0xFF / shr dl,cl`); `mov si, FRN_RE` gone on every kernel (asserted FRN_RE = FRN_LE + 8) | -2 -3 | 0 | -2 | per off-grid run |
| F15 | planar prologue: xm/bm in BP and `.p1`'s frame pushed only at `.plset`, so the two-pass pair jumps straight to `.slow` (`.plno`'s three pops gone, `mov bp,0x00FF` a byte over `mov dh,0`); `xor bl,0x0F` for `not bl / and bl,0x0F`; `inc ax` for `mov al,1`; `inc byte [font_rn_pl]` | -2 -2 -1 -1 | 0 | -6 | per planar run: B-empty pairs +4 clocks for `mov bp`, everything else faster |
| F16 | **`fnt_rn_edge`**: `mov cx,8` once above the fork; no second `mov dx,VGA_GC`; the row advance through DS (`FONT_RN_NEXTROW_K`, six `cs:` gone); the 1bpp merge as `xor al,[es:di] / and al,dl / xor [es:di],al` (no BL complement); CX not banked (its one caller reads it after neither call); each arm its own `pop dx / ret` | -22 | 0 | -22 | per off-grid run: ~150 clocks faster on 1bpp |
| F17 | **`.cells` moved above `.slow`**: the planar `ja .cells` is short (-3) and `.whole` falls into `.out` (-2); `.vxslow: jmp .slow` gone - both `jne short .slow` reach by ONE byte on kern_big (-2) | -7 | -2 | -7 | cold paths |
| F18 | `.out`: no `push ax / push dx ... pop dx / pop ax` round the GC1 reset (kret_bp pops the caller's) | -4 | 0 | -4 | per planar run: ~54 clocks faster |
| F19 | `font_run_cell`: the blank cell is a glyph INDEX (`FONT_BLANK_IX`, 0 or 95 under BAKED_FONT) run through the arithmetic; `.blank` and the printable cell's `jmp short .have` go. On kern_big `.outq: jmp .out` also became short (127 exactly) | -5 | -4 | -4 | H2 per clip-cut cell: 3 clocks faster |

Scratch totals at the checkpoint (`sz.py`, font.inc's routines only):
kern_big `.text` 1,971 -> about 1,828 (**-143**), `.bss` -2; kern_small
1,201 -> about 1,141 (**-60**), `.bss` -1; kern_mega 1,989 -> about 1,848
(**-141**), `.bss` -2. To be replaced by gated figures.

### softgfx.inc (written, NOT YET ASSEMBLED)

| # | item | est. bytes | tier |
|---:|---|---:|---|
| S1 | `gfx_rect_setup` returns **AX = `[gfx_roff]`** as a contract (it always did) | 0 | - |
| S2 | **`sw_rect` reads `[sw_mode]` once** (`mov al,[sw_mode] / dec al / jg .go / jz .gray`, SOLID falls through, `.gray` out of line) and no longer zeroes `[sw_altm]`; **`sw_ink` stores `[sw_altm]` and `[sw_pat]` as one word** on both entries (+2); `sw_spans` drops its own zeroing; `xchg ax, di` hands `[gfx_roff]` to `sw_plane_op`, which no longer loads it for the first column | -8 +2 -5 (big) -3: **-14 big, -9 small est.** | H1/H2 per fill: every mode faster (solid ~35 clocks) |
| S3 | `sw_pbit`: one `and al,1 / ret` for the three classes | -3 | once a boot |
| S4 | **`sw_blit_row`**: the set-up with nothing banked (prime first with CL, caller's segment in BP, `mov es,[vid_rseg]`, `rol dx,cl` prime, `sbb bp,bp` odd flag) -14; `.nomore` trampoline gone -2; the odd pixel's whole-byte store leaves -3; `.tail` as the XOR merge -4; the leftover pairs pushed whole and masked, one shared tail (`.rest`), the odd body first so ITS exit takes the jump -18 | **-41 est.** | H1 per row of every 4bpp blit on 1bpp: ~65 clocks a row faster; the three pair loops are untouched. **Their parity must be checked** (`.pair`, `.abyte`, `.obyte`) |
| S6 | (see IDEAS I1: `sw_fill_pat` with `[gfx_roff]` in DX) | -5 est. | per pattern fill |

## IN HAND (what is left to do on the edits above)

1. Write S5/S7 (IDEAS I1, I2) or leave them; assemble softgfx on big, small,
   mega; fix what does not assemble.
2. Harness softgfx (`h_soft.py`, not yet written): `sw_fill`/`sw_fill_gray`/
   `sw_xor_fill` (random rects, all three 1bpp geometries, every colour, with
   a randomised `gfx_inktab`), `sw_spans` (through `gfx_spans`), `sw_blit_row`
   (random x, w 1..200, source bytes, both tables; compare the framebuffer and
   BX, BP, DS, ES), `sw_fill_pat`, `sw_save`/`sw_restore` (with a sub-rect),
   `sw_pairbuild`. Plant a break in each.
3. Finish the font harness: kern_small and kern_mega, 3,000+ cases each, the
   planted breaks (`--break xorbl incax p1k edge ink dis blank rowb escape
   clipmov rmu`), a multi-display case (`vid_ndisp` = 2 needs `vid_span_one`'s
   records: not set up yet - F4-F6 are proved by reading so far).
4. PARITY (below), then the gate: `nice make -j1`, `small`, `emu`, `mega`,
   `stkbalance` base against tip, `checkdocs`.
5. Knobs these files name, to assemble in a private tree: NOUNAL, NOSPLIT,
   NOSEAMCUT, DISINK0, FONT= (BAKED_FONT), SNAPAUDIT, NOCOLFAST, and
   `t_khpknobs` (KHP_STRRUN, KHP_MONORECT, KHP_MONOPAT, KHP_ICONWORD).
6. SPEC.md: 6.1.10/6.1.11 (`[font_rn_k7]` gone, 11350), 39.4 and 84034
   (`font_ink`/`[font_dith]`: written into `font_char_bb`), 11.96.17.1 (27693),
   39.26 / 8886 (`sw_ink` owns `[sw_altm]`), 5.4 (`gfx_rect_setup`'s AX).

## PARITY (not settled)

`t_hotpar` pins `font_run`, `font_run_x`, `font_run_cell` (and `gfx_blit4`
before them, `mou_isr` and the rest after). At the checkpoint, font.inc alone
moved kern_big's `font_run` by an odd 39 (F1-F3) and `font_run_cell` by an odd
135. softgfx.inc sits in front of both, so the sums are decided once it
assembles: make the total before `font_run` even (a never-executed `nop` after
`fnt_unlazy`, or an odd item held back), and the total inside `font_run_x` +
`fnt_rn_edge` even. `font.inc` still carries pads: kern_small's after
`fnt_unlazy` and before `font_run_cell`, `font_width_x`'s `nop` on every
kernel, and the VID_EXT `%if ($ - .vxp0) & 1`. `.bss` moved by -2 (big) / -1
(small) as well: `.bss` follows `.text` unaligned, so the `.text` total's
parity decides every `.bss` word's.

## IDEAS (priced or noticed, not written)

| # | where | change | est. | tier | to check |
|---:|---|---|---:|---|---|
| I1 | `sw_fill_pat` (softgfx) | `xchg ax,dx` after `gfx_rect_setup`, then `mov di,dx` x3 for three `mov di,[gfx_roff]` | -5 all | per pattern fill, faster | `gfx_pat_stage` and `sw_patcol` keep DX (they do: AX/BX/BP/DI/SI only); KHP_MONOPAT loads DX after the third use |
| I2 | `sw_xfer` (softgfx) | AX = roff from `gfx_rect_setup` (no `mov ax,[gfx_roff]`); `mov bx,[vid_rowadd] / sub bx,bp` ONCE above the fork with DS still the kernel's (no `cs:`); `mov ds,[vid_rseg]` / `mov es,[vid_rseg]` straight from memory (no BX park); `xchg ax,si` / `xchg ax,di` | -13 all | per save/restore, faster | restore's order must be `push es / mov es,[vid_rseg] / pop ds`; `add si,[gfx_sub_st]` stays above it |
| I3 | `sw_col` (softgfx) | its `cmp byte [sw_mode], SWM_XOR` from a register `sw_rect` leaves (BL survives `sw_col`; `mov bl,[sw_mode]` is +1) | -1 net, ~26 clocks a fill faster | H1 set-up | `sw_plane_op`'s own mode test comes after BX is reloaded: keep it on memory or duplicate `sub bx,bp` |
| I4 | `sw_xor_fill`/`sw_fill_gray`/`sw_fill` | REFUSED shape recorded under REFUSED 3 | | | |
| I5 | `icon_draw.hdr` (icons) | `mov [ico_ww],al / mov [ico_h],ah` for `mov bl,ah / cbw / mov [ico_ww],ax / mov bh,ah / mov [ico_h],bx`: the two cells' HIGH bytes are never written non-zero (`.bss`, and every writer stores a zero there) | -5 big, -6 small | H3 per icon, faster | VESA.DRV reads the four cells as WORDS through VXB_ICOG (the values are the same); `icon_draw_ix` writes `[ico_h]` as a word with AH = 0; nothing reads AX/BX after `.hdr` (ico_core reloads `[ico_ww]`) |
| I6 | `icon_draw_ix` (icons) | `mov byte [ico_ww], ICO_IBUF_WW` for the word store (same argument) | -1 big | per volume icon | as I5 |
| I7 | `icon_draw_ix.band` (icons, OS88_SHORTCUTS) | `xchg ax,dx` at `.band` (AX is still h) and `cmp bp,dx` for the two `cmp bp,[ico_h]` | -3 big | per desktop cell | DX (the y) is not needed on the band path: it leaves by `jmp kret_es` |
| I8 | `icon_draw_x` (icons, kern_big arm) | `dec ah / cmp ah, ICO_STAGE_H-1 / ja .refuse` for `or ah,ah / jz / cmp ah,16 / ja` - AH is reloaded by the `lodsw` below | -2 big | per control glyph | kern_small's arm uses AH after (no gain there) |
| I9 | `ico_core` (icons, VID_EXT) | write VIDEXTM out in place (`cmp byte [vid_planes],4 / jb ico_core_bb / je .planar / VXGO VX_ICON`) with `ico_core.none: ret` in the pad byte's place, so the separate `ret` goes | -1 big | none | NOVIDEXT keeps the macro; kern_mega the same shape; an odd byte |
| I10 | `ico_pass` (icons, `.vga` / kern_mega `.text`) | the byte column in a REGISTER as `ico_pass_bb` has it: BP = column, rows counted in a `.bss` byte; three `cmp word [ico_col],imm` -> `cmp bp,imm`, `add word [ico_col],2` -> two `inc bp`; `[ico_col]` (2 bytes of `.bss`) can go | -6 `.vga`, -1 `.bss` est. | H3 per VGA icon, faster a word, ~25 clocks slower a row | VXB_ICO* does not export `ico_col`; needs a harness with the VGA access log |
| I11 | `font_ch_seam` (font) | bank SI/DI and `xchg` the two words for `push word [m]` x2 / `pop word [m]` x2 | -1 | cold (a display seam) | ext_fcut (EXTD.DRV) needs BX, BP, SI back: it must still preserve everything |
| I12 | `font_char_bb` into `font_char` on kern_small | write it in at its one call (no VGA arm there) | -2 small | per glyph, ~30 clocks faster | kern_big: 0 bytes and the VGA glyph +15 clocks - not there |
| I13 | `font_run_x` `.whole` | set the fill's pen at `.slow`'s entry (AX dead) and drop `push ax / pop ax` | -2 all | cold | **changes the pen an EMPTY `.slow` run leaves** (untouched today). The contract says undefined; not taken for that reason - see REFUSED 1 |
| I14 | `font_run_x` `jae .planar` | a hop for the relaxed jump | 0 bytes | mono run -12 clocks, VGA run +12 | a speed choice between adapters, not a size item |
| I15 | `font_char`, `font_char_bb`: `[wm_clip_rn]` and `[wm_clip_cm]` in one word | needs wm.inc's order `r0, rn, cm` (it is `cm, r0, rn`) | -4, -2 | per glyph, faster | CROSS-FILE 2 |
| I16 | `sw_plane_op` | `[gfx_roff]` in BX across both `sw_col` calls | -2 | **+8.7 clocks on a one-byte-wide rect** (pixel, vline) | refused as it stands; a form that loads BX only after the first column is 0 bytes |
| I17 | `blk_pass` `.up`/`.post` | one far entry for both arms | +1 net | - | not a saving (priced) |
| I18 | `ss_mins2idle`, `blk_set`, `ss_open`, `ssf_set` (blank) | read; nothing found that is not a parity cost or a wash | 0 | cold | pass 21 said the same |
| I19 | `ico_pass_bb` (icons) | fold the zero test and the column test into `ico_bbop_byte` | -10 | **+~7-10% of a 16x16 1bpp icon** (a call a zero byte) | a speed-for-bytes trade: WANTS THE OWNER if anyone wants it; not built |
| I20 | `sw_fill` (softgfx), a SPEED idea | leave `[sw_mode]` at SOLID as the resting value: `sw_fill` is `sw_rect`, gray and XOR set and put back | +2 bytes, -22 clocks a solid fill, +60 a gray/XOR | H1 | not a size item; XOR is the drag outline's |

## REFUSED

1. **The pen at `.slow`'s entry** (I13, -2): an empty run on the `.slow` path
   would leave `[gfx_color]` at the background where it leaves it untouched.
   Documented as undefined, but it is what a caller sees.
2. **`and word [font_rn_k], 0`** (-1): a word read-modify-write on the 8088 is
   +5 clocks a run on an H2 prologue. Superseded by F10 anyway.
3. **`sw_fill`/`sw_fill_gray`/`sw_xor_fill` through `push ax / mov al,mode`
   and one store** (-2): +27 clocks on every solid fill.
4. **`gfx_lmtab`/`gfx_rmtab` as one nine-byte table** (`rmtab[i]` is
   `~lmtab[i+1]`, -5): a `not dh` on every rect, H1.
5. **`gfx_mono1`/`gfx_dis` as `mov dl,[a] / and dl,[b]`** in the planar
   prologue (-4): +13 clocks on the common planar run (the first `cmp` exits).
6. **`.rmrow`/`.rmp`'s two `KDS / jmp .out` as one** (-3): +15 clocks a padded
   run; pass 21 chose the speed.
7. **The two aligned blit bodies ahead of `.odd`** (sw_blit_row re-layout,
   -3): +15 clocks on a row that ends in the general loop.
8. **`sub di,[ico_rb]` as `push di`/`pop di`** in `ico_pass_bb` (-2): +8
   clocks a row, ~1.8% of a small icon.
9. **`font_seg`/`font_base` swapped for a `les`** (-3 a renderer): the order is
   VESA.DRV's (VXB_FONT) and `kernel.asm:5969` already reads it reversed.
10. **`.p1full`** is NOT dead: an 800-wide planar mode gives 100 cells against
    the table's 90.
11. Pass 21's refusals for `blank.inc` and the glyph index by `mul` stand.

## WANTS THE OWNER

None so far. (I19 is a speed-for-bytes trade nobody has asked for; F11 makes
an EMPTY `font_run` about 45 clocks slower - it draws nothing - to take 25 off
every run that draws: say if that is not wanted.)

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

1. **vga12.inc (vga)**: `gfx_rect_setup` now documents AX = `[gfx_roff]` on
   CF = 0. Its callers at (base) lines 3517, 3963, 4156, 4578 and 4897 read
   the cell next (`mov di,[gfx_roff]`, 4 bytes; `mov si,[gfx_roff]`): where AX
   survives to the read, `xchg ax,di` is -3 a site. est. -9 to -15.
2. **wm.inc (wm-a, line 5980)**: `wm_clip_cm, wm_clip_r0, wm_clip_rn` are
   three adjacent bytes in that order. Ordered `r0, rn, cm`, `font_char_bb`
   loads rn and cm as ONE word (-4, and 17 clocks a glyph) and `font_char`'s
   VGA arm -2. VXB_CLIPR0/VXB_CLIPCM are separate pointers, so VESA.DRV does
   not care about the order.
3. **vga12.inc (vga)**: `GFXDLEAVEI` has no user left once F3 lands (a macro,
   no bytes): it can be deleted with its comment.
4. **viddet.inc / vga12.inc / ctrl.inc / SPEC.md**: comments that name
   `font_ink` as a routine (`viddet.inc:1923`, `vga12.inc:38/225/246`,
   `ctrl.inc:6026/7798`) now describe a block inside `font_char_bb`.

## READ / NOT READ

* **Read closely, every routine**: `softgfx.inc` (all; the KHP_MONORECT /
  SW_BANKWALK / KHP_MONOPAT knob bodies read but not worked - no kernel
  defines them), `font.inc` (all but `font_init`/`FONT_PICK`, which are
  `.boot3`'s and HIBER.DRV's, and the knob-only `font_str_run`, `font_str`,
  SNAPAUDIT), `icons.inc` (all), `blank.inc` (all), `band.inc` (read; BAND=1
  only, 0 resident - nothing to take).
* **Callers read**: `gfx_rowbase`/`gfx_rowbase_calc`/`gfx_nextrow` (viddet),
  `wm_clip_test`/`wm_clip_rows`/`wm_clip_walk` (wm), `vid_span_one`,
  `gfx_disp_enter_cd`, `GFXDENTERCD`/`GFXDLEAVEI`/`CLIPQ`, `kret_*`,
  `ext_fcut` (EXTD.DRV's call of `font_ch_seam`), `vid_blank_kind`/`vid_bk`,
  `blk_pass`'s site in `ui.inc`, `ss_mins2idle`'s and `ss_open`'s callers.
* **Not read**: `gfx_blit4`'s `.row` (the caller of `sw_blit_row`: its
  contract is quoted in softgfx.inc's header and is unchanged - BX, BP, DS, ES
  kept); `gfx_spans`/`gfx_sp_next` (sw_spans' caller); `ico_band_x`;
  `desk.inc`'s callers of `icon_draw_ix`; SAVER.DRV.

## ROWS TO RUN (named, not run)

`hotpar` (fast). Font: `fonts`, `glyphcost`, `fontpick`, `fontview`,
`win1bpp`, `deskflash`, `disptext`, `runclip`, `runclipcga`, `dispseam`,
`dispstrad`, `kbdlayoutfont`, `wdpen`, `dosmem`, `small128`, `megafont`,
`megavidtier`, `mega-fontview`, `mega-vidvga4`, `vesa`, `vesaclip`,
`dispthm`, `thm95`. Fills and blits: `paint1blit`, `paint1bpp`,
`paint1small`, `blitpair`, `su1bpp`, `fillpat`, `spantest`, `swcolsame`,
`gfxlk`, `deskpen`, `desksmall`, `dispsaver`, `npscroll`, `drvscroll`,
`ptcheck` rows (PTNUDGE: the odd-x blit body). Knobs: `buildmatrix`,
`khpknobs` (fast).

## DEFECTS FOUND

1. **A disabled glyph in WHITE ink is drawn SOLID by `font_char_bb`** (found
   by reading; not fixed, not verified on the glass). The routine asks the ink
   first (`jc .srow`, was `test ch,1 / jnz .srow`) and the disabled flag only
   on the clear-bits side, so when `[gfx_dis]` is set and `[gfx_disink]`
   reduces to white - the Dark theme's chrome, SPEC.md 76.6.1 - the glyph takes
   the SET loop with no checkerboard: "solid and pixel-identical to a live
   one", which 76.6 says it fixed. `font_run` (the opaque path, which menus
   use) stipples either ink; only TRANSPARENT disabled chrome text on a 1bpp
   adapter under Dark reaches this. A fix is a fourth row loop or a mask in
   `.srow` (bytes, and a changed picture): the owner's call. Behaviour is
   unchanged by this pass.
2. `font_ink`'s `GFX_VGA` arm was unreachable (F1) - 14 bytes on every
   KERN_BIG kernel since its last other caller went.
3. `font_run_x` wrote `[font_rn_n2]` on every run for a reader that exists
   only on a padded one, and `[font_rn_k7]` on every run for a reader that had
   the value in a register (F7, F10).
