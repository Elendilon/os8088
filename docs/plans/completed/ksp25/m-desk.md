# ksp25 agent "m-desk" - DESK, DOCK, STIKMENU, WIN95, EXTD, WALL, KEYBOARD, SERIAL

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: unicorn, base image against
tip, for the three paths that matter: SERIAL.DRV (`srl_api` / `srl_irq`, every
port access in order, 12,640 steps), KEYBOARD.DRV (`klm_scan` / `klm_control`,
8,224 calls), WIN95.DRV's `wn_blit` (486 cases): 0 differ. DOCK, EXTD, DESK and
WIN95's menu loop are by reading. Gates: the four builds, stkbalance 0, ovlchk,
checkdocs. No resident byte moves.

| module, kernel | image | file (packed) |
|---|---:|---:|
| SERIAL.DRV, kern_big | -84 | -58 |
| KEYBOARD.DRV, kern_big | -47 | -28 |
| DOCK.DRV, kern_big | -19 | -22 |
| EXTD.DRV, kern_big | -20 | -15 |
| WIN95.DRV, kern_big | -97 | -77 |
| DESK.DRV, kern_big | -16 | -8 |
| SERIAL.DRV, kern_small | -84 | -58 |
| KEYBOARD.DRV, kern_small | -47 | -28 |
| SERIAL.DRV, kern_emu | -84 | -58 |
| KEYBOARD.DRV, kern_emu | -47 | -28 |
| DOCK.DRV, kern_emu | -19 | -22 |
| EXTD.DRV, kern_emu | -20 | -15 |
| WIN95.DRV, kern_emu | -97 | -77 |
| DESK.DRV, kern_emu | -16 | -8 |
| SERIAL.DRV, kern_mega | -82 | -59 |
| KEYBOARD.DRV, kern_mega | -42 | -23 |
| DOCK.DRV, kern_mega | -19 | -22 |
| EXTD.DRV, kern_mega | -20 | -15 |
| WIN95.DRV, kern_mega | -106 | -81 |
| DESK.DRV, kern_mega | +0 | -5 |

Kernel size pass 25 (BRIEF.md), MODULES, branch `ksp25-m-desk` cut from
`f04724c0a`. The module sections only: `.modj` (deskmod.inc), `.modk`
(dockmod.inc), `.modn` (stikmenu.inc), `.modw`/`.modwb` (winmod.inc), `.modx`
(extmod.inc), `.modg`/`.modgb` (wallmod.inc), `.modq`/`.modqb` (keyboard.inc,
keyfont.inc, keyfont-data.inc, keymaps.inc), `.mods` (serial.inc).

**THIS IS THE CHECKPOINT NOTE** (the owner's instruction, CHECKPOINT.md): it
is written so that another agent can take the area over cold. Sections TAKEN
and IN HAND say what exists; IDEAS is everything noticed and not built.

## HOW TO MEASURE (the successor's first five minutes)

`/home/user/ksp25/scratch/m-desk/mm.py [big|small|mega] [--diff
/home/user/ksp25/scratch/m-desk/base.json]` assembles the working tree for
one kernel arm with rdiff's flags, splits the modules with `os88mod.py --wrap
lz4` and prints this agent's eight modules' UNPACKED image and PACKED file.
It reproduces the brief's base figures to the byte (`base.json`). About 5 s a
kernel on a quiet box. `try.py <edits.py>` beside it applies a list of
(old, new) edits one at a time and reverts any whose packed file grows.

**The packed file is the judge, and it decides a third of the candidates**
(vsp1/m-desk's REFUSED 1, confirmed again here): a repeated instruction is
an lz4 match, so replacing ONE of several identical instructions with a
shorter, different one loses packed bytes, while replacing ALL of them the
same way gains. Measure every item; group the ones that repeat.

## BASE (f04724c0a, build 897), unpacked image / packed file

| module | kern_big | kern_small | kern_mega |
|---|---|---|---|
| DESK.DRV | 4,463 / 4,174 | - | 4,479 / 4,197 |
| DOCK.DRV | 2,227 / 2,017 | - | 2,289 / 2,056 |
| STIKMENU.DRV | 7,861 / 3,536 | - | 8,142 / 3,636 |
| WIN95.DRV | 1,587 / 1,333 | - | 1,615 / 1,346 |
| EXTD.DRV | 2,844 / 2,611 | - | 2,776 / 2,570 |
| WALL.DRV | 7,934 / 2,325 | - | 7,998 / 2,373 |
| KEYBOARD.DRV | 3,879 / 2,497 | 3,879 / 2,497 | 3,895 / 2,505 |
| SERIAL.DRV | 1,026 / 942 | 1,026 / 942 | 1,050 / 956 |

kern_emu assembles the same module code as kern_big.

## TAKEN

See the end of this file (*TAKEN, gated*): it is filled in as each batch is
gated and committed. At the moment this note was first committed NOTHING was
committed but the note.

## IN HAND (in the tree, assembled on kern_big, not yet gated)

`/home/user/ksp25/handoff/m-desk-wip.patch` is `git diff` of all of it at the
checkpoint (seven files). Every item assembles on kern_big and was measured
there with mm.py; kern_mega and kern_small, ovlchk, stkbalance and the full
builds were NOT yet run when this was written. kern_big figures, image /
packed, cumulative per module:

| module | base | in hand | delta |
|---|---|---|---|
| SERIAL.DRV | 1,026 / 942 | 942 / 884 | **-84 / -58** |
| KEYBOARD.DRV | 3,879 / 2,497 | 3,832 / 2,469 | **-47 / -28** |
| WIN95.DRV | 1,587 / 1,333 | 1,487 / 1,253 | **-100 / -80** |
| DOCK.DRV | 2,227 / 2,017 | 2,208 / 1,995 | **-19 / -22** |
| EXTD.DRV | 2,844 / 2,611 | 2,824 / 2,596 | **-20 / -15** |
| DESK.DRV | 4,463 / 4,174 | 4,447 / 4,166 | **-16 / -8** |

No claim granule moves (512-byte granules: SERIAL 1,024 -> 1,024, KEYBOARD
4,096, WIN95 2,048 -> 1,536 **one granule down**: 1,587 -> 1,487 crosses
1,536; DOCK 2,560, EXTD 3,072, DESK 4,608). No resident byte moves.

### SERIAL.DRV (`serial.inc`, `.mods`; ships on kern_small too)

1. `srl_body`: `.ring` loads ES with `mov es, [cs:srl_seg]` (DX was a dead
   go-between); `.read` and `.rblk` take the status with `xor ah, ah / xchg
   ah, [es:bx+2]` (CF = 0 from the xor, `inc` keeps it: the `clc` goes);
   `.other` (the one-byte put), `.wblk` and `.rblk` read head and tail as ONE
   word (`mov dx/ax, [es:bx+3]` or `[es:bx]`; IF is clear, srl_api) - the
   block verbs' room is `not (head - tail)` and the ring index is the word's
   half, so `mov dl, [bx+3]` / `[bx+1]` go; `.wout` / `.rend` return the
   count by `xchg ax, bp`; `.run` keeps CX on no stack (`sub cx, ax / xchg
   ax, cx / add dl, cl / rep movsb / add cx, ax`, ZF the same). `.pump` now
   banks CX too (the pump spends it).
2. `srl_pump` (**the ISR's body, hot**): DX is the port from end to end -
   `srl_base` is read once and the loop steps LSR <-> data with `sub dx, 5` /
   `add dx, 5` - and the RX store reads head and tail as one word into CX.
   **The same port reads and writes in the same order** (IIR; per byte LSR
   then data; LSR again after sixteen; the TX byte). CX is new in its
   clobber list: the mouse ISR has banked it (mouse.inc's frame pops CX), and
   srl_body's `.pump` banks it for the block read's count. Faster: per RX
   byte one 5-byte `mov dx, [cs:srl_base]` (20 clocks by the fetch floor) and
   one memory compare less; `inc dx / inc dx` for `add dx, 2`.
3. `srl_open`: the port number decoded as a word (`and bx, 0x7f / dec bx /
   cmp bx, 1 / ja`); the BDA's four COM words by `repne scasw` (DI, the
   record, is done with; CX = 4, so the user's bit 7 moved from CH to DL);
   the MSR test by `xchg ax, di / lea dx, [di+6] / in / test al / xchg`;
   `.take` stores `srl_mask` and `srl_seen` as one word (an `%error` pins
   the pair), keeps the base in DX to the UART run (no reload), and unmasks
   the line as `IMR xor (IMR and mask)` - **one read of port 21h where there
   were two**, no other port access moved; `sub/add dx, 2` are inc/dec pairs;
   `.arm` is `sub dx, 5 / test al, 1 / jz / in al, dx / inc dx`. The scan's
   `cld` is the one `.take`'s `rep stosb` relies on now.
4. `srl_close`: two `add dx, 2` as `inc dx` pairs; `xor ax, ax` before the
   `srl_base` store, which then stores AX.

Equivalence so far: by reading, every path listed above walked (this note's
first draft has the walk; the successor should still run a unicorn
differential of `srl_api`/`srl_irq`, base image against tip, with an I/O
hook that records every port access in order - IDEAS H1). The base cells'
`align 2` keeps `srl_base`/`srl_seg`/`srl_buf` even.

### KEYBOARD.DRV (`keyboard.inc` module half, `keyfont.inc`)

1. `klm_seed` (cold): `mov ax, [es:0x17] / mov dh, ah` for two loads; `and
   dx, 0x4000`.
2. `klm_status` (cold): "held" is one test of four bytes (`mov bx,
   [es:klm_clients] / or bl, bh / or bl, [es:klm_builtin] / or bl, al`); the
   `clc` before klm_return is gone (CF = 0 on every way in: an `or`, or a
   `cmp` that found equal); `klm_bad` / `klm_held` / `klm_return` are one
   tail (`stc / SKIPCX2` over `inc ah`; CX is popped next).
3. `klm_rearm`: the pending prefix and the dead accent cleared as one word -
   `.modqb` reordered to layout, mods, prefix, dead, pause, capsdown (three
   `%error`s pin the pairs the code relies on).
4. `klm_set`: the second `or ah, ah / jz` is gone (`SKIPF2` over the layout-0
   arm's `pushf / cli`).
5. `klm_control`: `push cs / pop es` off kern_mega (its CS is not its data),
   KLM_DATA kept on kern_mega and in `klm_scan` (hot: `mov bx, cs / mov es,
   bx` is 10 clocks cheaper than push/pop).
6. `klm_scan` and below (**hot: the keystroke**), each cycle-neutral or
   faster: `klm_translate` reads layout and modifiers as one word; `klm_alt`
   is `mov ch, 8 / shl ch, cl` (31 clocks against 32 for the left Alt, 35
   against 47 for the right); `klm_caps` stores from CH/CL (CX = 1 there);
   `.owner`'s `xor dx, dx` is hoisted so the accent clears from DL; the FIVE
   `mov byte [es:klm_dead], 0` that run with CH = 0 (klm_special, Backspace's
   two, klm_compose_key, klm_deadkey's `.literal`) are `mov [es:klm_dead],
   ch` - taken TOGETHER (one alone grows the packed file by 2-4, REFUSED 3);
   `.miss` loads AH from CL.
7. `keyfont.inc`: `mov [font_seg], es`; `klf_disable`'s `cmp al, 1 / jb /
   jne`; `klf_enable` banks the face's segment and base with two `stosw`
   (an `%error` pins `klf_saved_base = klf_saved_seg + 2`).

The layouts' tables (`keymaps.inc`, `keyfont-data.inc`) are untouched, byte
for byte. Equivalence so far: by reading; the successor should run a unicorn
differential of `klm_scan` and `klm_control` (IDEAS H2) - tests/kbdlayouts.py
shows how to stage the image.

### WIN95.DRV (`winmod.inc`)

Paint path: the SAME drawing calls in the same order with the same
arguments. Only register work between them changed.

1. `wn_blit`: the phase shift is `shr ax, cl` with the spill caught in BL
   (`mov bh, al / xor bl, bl / shr bx, cl`) - the per-bit `shr / rcr / loop`
   and its `push cx` are gone; the three bytes go down by `stosw` / `stosb`
   through ES (this image: both callers set it); BP counts the rows so DX
   survives; x, y and the width come back by three pops, not `[bp+n]`.
2. `wn_band`: after `wn_blit` (which keeps every register) the left edge is
   `dec ax / lea dx, [bx+..]` - no second `wn_bx` / `wn_by`; `wn_by`, one
   caller left, is written in; `wn_vl` is gone as a label.
3. `wn_hl` takes a button's offset and a length (it calls `wn_bx` itself),
   and no longer banks CX (nobody reads it).
4. `wn_maxart`: no AX..DX bank (its one caller loads all four afresh; `mov
   ax, WN_MAX` moved after the call), and SI is loaded straight (`cmp / mov
   si, wnb_max / jne`).
5. `wn_buttons`: ES is not banked (wn_title reads ES next from wm_strseg, or
   not at all before `kret_es`); it ends `jmp wn_hl`.
6. `wn_grip`: `mov dx, cx`. `wnx_crect` IS `wn_crect`, far (`push cs` at
   wn_title's near site).
7. `wn_stick` and its helpers (a modal menu loop, cold): `.close` does not
   bank DI (the ladder restores it); `wn_take` does not bank AX; `wn_inmenu`
   is four BELOW tests whose carry is the answer; `wn_sel` tests none with
   `inc ax / jz / dec ax`; `wn_step` takes its step in BX and loses the dead
   `mov ax, -1`; `wn_desel`, `wn_step`'s `.found` and `wn_track` share one
   tail `wn_hsel` (cursor_hide / wn_sel / cursor_show). In `wn_track`
   `menu_hover` now runs BEFORE `cursor_hide`: menu_hover draws nothing and
   reads the pointer under its own `cli` (menu.inc), so the drawing calls
   are the same three in the same order.
8. `wn_title`'s caption copy: `lodsb / stosb` with DS = the owner's segment
   and ES = this image (the ovlchk waiver is on the `lodsb` line).

### DOCK.DRV (`dockmod.inc`)

`dkx_point` ends `SKIPF1 / stc / ret`; `dkx_hole_sub` returns its `cmp`'s
CF = 0 for "no hole" and copies the live rect with four `movsw` (two
`%error`s pin both blocks' order; +~30 clocks on a path that only an OPEN
auto-hide strip takes, under a far hop and wm_clip_subr's thousands);
`dkx_hole_win` jumps to that `ret`; `dkx_live_set` stores `dock_fc2` / `inc
cx` / `dock_fc1`; `dkx_tile_xy` multiplies bytes (no DX bank; faster);
`dkx_hit` divides by the cell (`div byte [cs:dock_astep]`); `dkx_click`'s
tail is `stc / SKIPCY1 / clc`; `dkx_gfx_hole_arm` uses `cwd`; `dkx_geom`
stores `dock_auto` through ES (kern_mega: no CSDO; kern_big: the same size).

### EXTD.DRV (`extmod.inc`)

`ext_colour` opens `cmp al, VID_VGA + 1 / jb` (an `%error` pins VID_VGA =
0); `ext_span` is written into `ext_e_display`'s `.size` (its one caller),
whose `pushf / popf` go too: `dec al / jz` and `mov si, 0` write no CF;
`ext_frame`, `wm_sf_reach`, `ext_bcut` and `ext_b1cut` end `SKIPF1 / stc`;
`ui_drag_size` flips the banked W_X with `pop ax / not ax / push ax`;
`wm_sf_axis` documents the ZF its `inc dl` leaves, and its two callers drop
their `or dl, dl`.

### DESK.DRV (`deskmod.inc`; the library is `apps/stiklib.asm`, not ours)

`dkd_verb`: LIB's test is `cmp al, 5 / cmc / jc .ret`, its `clc` after the
`add dx` is gone (a claim's paragraph plus 16 cannot carry), MAKE's tail is
`SKIPF1 / stc / pops` after the body; `dkd_key` ends `SKIPF1 / stc`. The
code before the library is 6 bytes shorter on kern_big, which moves the
library down a paragraph: the image is 16 smaller (the rest is the pad).
kern_mega's pad is 5 and its code needs 11 bytes to drop a paragraph: it
may show 0 image there (not yet measured).

## IDEAS (not built; est. = estimated, kern_big image bytes unless said)

### STIKMENU.DRV (`stikmenu.inc`) - read in full, NOTHING built yet

**The prize is the claim's granule: 7,861 -> 7,680 or less is one 512-byte
granule down, so -181 image.** The list below sums to about -176 est.
before the rest of stm_layout / stm_c_app / stm_scan is mined, so it is in
reach. About half the image is zeros (stm_ents 1,760, stm_band 1,960,
stm_sl 108, stm_find, stm_cnt): that is why it packs to under half.
All of it is cold or a paint path priced in primitive calls (one gfx_blit1 a
slab); none is on a hot list. In every composer ES = the image and DF = 0
(stm_slab sets both), which is what makes the `stos` items legal.

| # | where | change | est. | to check |
|---|---|---|---|---|
| S1 | `stm_isfixed` | `clc / .r: ret / .no: stc / ret` -> `SKIPF1 / .no: stc / .r: ret` | -2 | caller reads CF only (`jc .next`): yes |
| S2 | `stm_dup` | `.new: SKIPF1 / .same: stc / ret` | -1 | CF only |
| S3 | `stm_census` | `call stm_find_inst / sbb al, al / inc al / mov [cs:di+STE_RUN], al / add [cs:stm_nrun], al` for the jc and two immediate stores | -4 | stm_find_inst clobbers AX already |
| S4 | `stm_isdesk` | `mov ax, [bx+W_FLAGS] / and ax, WF_DESK\|1 / cmp ax, WF_DESK\|1 / ret` (CF = 1 for every value below the pair) | -6 | clobbers AX: its three callers (stm_census `.w`, stm_a_vis, stm_a_arr) hold nothing in AX at the call - read, true |
| S5 | `stm_find_inst` | the `clc` after `or al, al / jnz .c` falls through with CF = 0 | -1 | - |
| S6 | `stm_open` | `add ax, 2` -> two `inc ax`; put `stm_pol` directly before `stm_pens` so one DI run stores all four (`mov di, stm_pens` goes) | -4 | the `%if` at the foot gains the pair. Do NOT delete the `stm_pol` zero store: the scratch is only provably zero if the posted CMD_STIK always reaches stm_act_x |
| S7 | `stm_drawall` | the shadow's first fill from `call stm_rect / mov ax, cx / inc bx` (stm_rect gives x1, y1, x2+1, y2+1) instead of five loads | -13 | same four arguments to cw_gfx_fill: (x2+1, y1+1, x2+1, y2+1). `inc al` -> `inc ax` in the slab loop, -1 |
| S8 | `stm_c_page` | `mov word [es:di], ')'` for the two byte stores | -4 | |
| S9 | `stm_num` | `aam` (base 10: V20-safe) then `add ax, '00'` and `stosb`s | -9 | input is 0..99; callers are composers (ES = image, DF = 0) |
| S10 | `stm_cat` | `.c: cs lodsb / stosb / or al, al / jnz .c / dec di` | -6 | SI ends past the NUL, not on it: both callers reload SI |
| S11 | `stm_count` | `mov al, 's' / stosb` | -2 | |
| S12 | composers | a label `stm_text0: xor dl, dl` falling into `stm_text`; six `xor dl, dl / call-or-jmp stm_text` sites lose the xor | -10 | measure packed: the pair repeats |
| S13 | `stm_c_item` | `jz stm_greytext.pen` and fall into stm_greytext (DL is 0 already) | -3 | |
| S14 | `stm_box` | one local `.row` that `stos`es 7F FF FF FF FE, called for the top and the bottom row | -12 | DI advances 5: `sub di, 5` after each |
| S15 | `stm_at` | byte multiply: `mov di, ax / mul byte [cs:stm_stride] / xchg ax, di / xchg al, ah / cbw / add di, ax / add di, stm_band` - no DX bank | -4 | row <= 40, stride <= 49; column < 80h. Faster (it is called per text run) |
| S16 | `stm_text` | keep the style in DL, never in `stm_sty`: the column is `div byte [cs:stm_stride]` (quotient <= 40), so DX is not spent; the three `test byte [cs:stm_sty], ..` in the glyph loop become `test dl, ..`; the cell `stm_sty` goes | -17 | the loop uses DH, AX, BX, CX, DI only. Much faster: three memory tests a glyph ROW go |
| S17 | `stm_loop` | the two 0xFFFF stores from AX; `stm_stk`/`stm_stky` as one word store (twice: the init and `.up`'s `0x0101`); `inc ax / jz / dec ax` for the two `cmp ax, 0xFFFF` and no `mov ah, 0` (AX is a slab index, AH = 0); `.close` need not bank DI (stm_shut and stm_pick do not read it) | -16 | |
| S18 | `stm_ispage` | `cmp ax, STM_SLMAX / cmc / jc .r`, then the `cmp byte [..], SK_PAGE` IS the answer (SK_PAGE is the largest kind, so below is CF = 1); no BX bank (stm_loop holds nothing in BX) | -6 | pin `SK_PAGE` as the largest with an `%error` |
| S19 | `stm_turn` | walk BX by SL_SIZE instead of a multiply a slab | -4 | stm_slab keeps BX |
| S20 | `stm_pick` | `mov ah, [cs:di+STE_RUN] / inc ah` (AK_LAUNCH = 1, AK_CLOSE = 2); tail `SKIPF1 / .none: stc` | -6 | pin AK_CLOSE = AK_LAUNCH + 1 |
| S21 | `smn_act` | `xor ax, ax / xchg al, [cs:stm_ak]` (no cbw) | -4 | |
| S22 | layouts | put each row byte beside its column byte in `stm_lay_*` so a composer loads the pair as one word (`mov ax, [cs:si+LY_x]`): HDR1/HDR2/HINT/NONE with HDRX (duplicated), ITEM with ITEMX, PIC with PICX, NAME/DESC with TXTX | -26 | tests/stikmenu.py and tools may mirror LY_* offsets: grep first. vsp1 refused the `stm_athx` HELPER (+1/+2 packed); this is a different shape, measure |
| S23 | scratch | `STE_SIZE` 220 -> 219 (one pad byte an entry: -8 image); `STM_SLMAX` 18 -> 17 (head, rule, 8 apps, pager, rule, 3 items, rule, hint is 17; NONE only appears with no apps) -6 | -14 | the foot's `%if`s still hold at 219 |
| S24 | `stm_slab` | on kern_mega only: the `.inv` and `.pl` loops through `[es:di]` (ES = image) instead of CSDO runs | mega -16 | kern_big unchanged |
| S25 | `stm_cpy` | `es lodsb / mov [cs:di], al / inc di / loop` | -1 | needs `cld` |
| S26 | slab pointer | `mov bl, SL_SIZE / mul bl / xchg bx, ax` + `stm_sl` is written at stm_slab, stm_ispage, stm_turn, stm_pick: one helper | -7 | measure packed (repeats) |

Not yet mined in STIKMENU: `stm_layout`'s arithmetic, `stm_c_app`'s picture
and tick loops, `stm_scan` / `stm_scanvol` / `stm_take`, `stm_a_arr`
(vsp1 refused `stm_acol` on packed bytes).

### WALL.DRV (`wallmod.inc`) - NOT READ AT ALL this pass

7,934 image, of which 5,517 is `.modgb` scratch (msp3/moddisk REFUSED 1
explains the three buffers and why they overlap in time). Start from
vsp1/m-wall.md's DEFERRED 1-4 (`wl_hp` into a pad byte -1; `wl_query`'s copy
~-4; `wl_vdrow`'s nibble lookup ~-2) and then read all of it. The kern_mega
guard is `MODG_SIZE <= 8192` with 194 left.

### KEYBOARD.DRV

| # | where | change | est. | to check |
|---|---|---|---|---|
| K1 | `klm_scan`'s BDA test | `KLM_BDA` through CX and no `mov bx, bp` | -2 image, **+2 packed: REFUSED** unless all three KLM_BDA sites move to CX together | |
| K2 | `.out` (foreign) | `mov [es:klm_dead], dh` | -1 image, +3 packed: refused | |
| K3 | `klm_off` | its five bytes are `klm_pass`'s tail; only reachable by moving code so a short `jb` reaches a tail | -5 | a near jump there costs the hot path 12 clocks: only by re-layout |
| K4 | `klm_hold` | the two `cmp al, KBDV_HOLD / jne / call klf_enable` arms | 0 | priced: no gain |
| K5 | `klf_enable`'s `clc` | no caller reads CF | -1 | tests/kbdlayoutfont.py asserts CF = 0 after it: it would pass by luck. Refused |
| K6 | `klm_return.drop` | a second five-pop epilogue | ? | no shape found |

The image is 3,832 and the granule 4,096: it needs 3,584, so -248 more,
which is data (768 zero bytes of `klf_table` must PRECEDE the CP850 rows in
the image because the font is one ascending table; the maps are read in
place by the ISR, so a packed form of them would only move bytes into bss).

### SERIAL.DRV

| # | where | change | est. | to check |
|---|---|---|---|---|
| R1 | `srl_close`'s `.put` | the five banked bytes in put-back order read by `cs lodsb` | -4 image, **+2 packed: REFUSED** (built and measured) | |
| R2 | `srl_release` | its two five-byte tails | 0 | priced: a `pushf / pop dx / popf / shr dx, 1` tail is the same 13 bytes |
| R3 | `srl_pump`'s TX index pair as one word | | 0 | priced: the same 12 bytes |
| H1 | proof | unicorn differential of srl_api (verbs 0-5) and srl_irq, base image against tip, recording every IN/OUT in order | | write it before the merge if time allows |

### WIN95.DRV

| # | where | change | est. | to check |
|---|---|---|---|---|
| W1 | `wn_sel` | drop both "none" tests: menu_item_xor no-ops on 0FFFFh itself (menu.inc) | -8 more | **WANTS THE OWNER**: a wasted WNK hop, ~400 clocks = 84 us, when the highlight enters or leaves the item column (3-4% of that one change's ~2.5 ms) |
| W2 | `wn_stick` | `mov al, [menu_btn] / test [mouse_btn], al` x3 as a helper | -4 | measure packed |
| W3 | `wn_stick` / `wn_track` | `mov cx, [mouse_x] / mov dx, [mouse_y]` x3 as a helper | -6 | measure packed |
| W4 | art | store each art row as right, left so `wn_blit` drops its first `xchg al, ah` | -2 | the art is six 26-byte tables; nothing reads them but wn_blit (grepped) |
| W5 | `wn_buttons`, `wn_maxart` | written into their one caller | -4 each | relaxed jumps in wn_title (`jz .sep`, `jle .nocap`): measure |
| W6 | `wnx_set` | priced: the token table is near-minimal; a two-loop form is -1 | | |

### DOCK.DRV

| # | where | change | est. | to check |
|---|---|---|---|---|
| D1 | `dkx_map` | ES = image and `stosb` for the two fills and `.put` | -3 big, ~-27 mega (three CSDO runs go) | one `pop es` at `.out`, both exits; faster |
| D2 | the seven `dkk_*` stubs | WNK-style `call dkk_go / dw target` | -28 image est. | the stubs are near-identical and pack to ~5 bytes each: packed probably GROWS. Measure before building; +~240 clocks a hop on the dock paint |
| D3 | `dkx_force_r`'s clamps | `[cs:dock_la1]` read twice each | -2? | |
| D4 | `dkx_live_hit` | `stc / ret / .no: clc / ret` | 0 | priced (msp3 too) |

### EXTD.DRV

Read in full. Left: `ext_e_strads`' two `call wm_strads` arms (CF is the
selector: no shape found), `ext_e_menu`'s two clamps through a helper
(vsp1 DEFERRED 2, ~-5), `ui_drag_size`'s `stc / jz .r / clc` (no shorter
form found).

### DESK.DRV

`dkd_show`'s `push ax / pop ax` (-2): wm_show's lock wrapper restores AX
round `call bp`, so the bank is dead TODAY - but that is wm.inc's contract
(agent wm-a/wm-b), so it is CROSS-FILE, not taken. kern_mega needs 11 code
bytes for a paragraph; it has about 6.

## REFUSED

1. **SERIAL `srl_close` by `cs lodsb`**: -4 image, +2 packed (built).
2. **KEYBOARD `KLM_BDA` through CX in klm_scan**: -2 image, +2 packed.
3. **KEYBOARD, one `mov byte [es:klm_dead], 0` at a time**: each is -1 image
   and +2 to +4 packed, because the six-byte instruction is a match. The five
   with CH = 0 were taken as a group (-5 image, -4 packed); the DL/DH ones
   (`.out`'s) stay.
4. **KEYBOARD `klf_enable`'s `clc`**: a row asserts CF = 0 there.
5. **`lds si, [font_base]` in klf_enable** (-4): font.inc lays `font_seg`
   before `font_base`, the wrong order for an `lds` (CROSS-FILE 1).
6. **WIN95 `wn_hit`'s four `mov al, n / retf`**: a skip chain is the same
   bytes (msp3 found the same).
7. **Removing `stm_open`'s zero store of `stm_pol`** (-4): not provable.

## READ / NOT READ

* READ, every line: serial.inc (`.mods`), keyboard.inc (`.modq`),
  keyfont.inc, keymaps.inc (data, untouched), winmod.inc (`.modw`),
  dockmod.inc, deskmod.inc (`.modj`), extmod.inc, stikmenu.inc.
* NOT READ: **wallmod.inc (all of it)**, keyfont-data.inc (generated rows).
* Read but not mined for bytes: stikmenu.inc's `stm_layout`, `stm_c_app`,
  `stm_scan*`, `stm_take`, `stm_a_arr`; dockmod.inc's `dkx_paint` body and
  `dkx_pass` (both heavily tuned by earlier passes; nothing seen);
  extmod.inc's `ext_fcut`, `ext_extend_b`, `wm_strad_fit`, `ext_sgrid`.

## WANTS THE OWNER

1. **W1, WIN95 `wn_sel`**: -8 image for ~84 us on a highlight change that
   enters or leaves the items under the Windows theme's sticky menu.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **gfx (`font.inc` `.bss`)**: `font_seg` then `font_base`. Swapped,
   KEYBOARD.DRV's `klf_enable` loads the pair with one `lds si, [font_base]`
   (-4 image on every kernel that ships it) - only if no other site needs
   the present order.
2. **wm-a / wm-b (`wm.inc` wm_show's wrapper)**: it pushes AX before `call
   bp` and pops it after, so DESK.DRV's `dkd_show` need not bank AX (-2 in
   the module). Name the contract on `wm_show_dk` and the module can drop
   the pair.
3. **desk (resident `stikmenu.inc`, `winmod.inc`)**: nothing found that a
   module-side change frees.

## ROWS TO RUN (named, not run)

* SERIAL.DRV: `serial`, `serlease`, `mousess`, `modkeep`, the fsx serial
  bracket's rows (`grep -n 'srl_seg\|W7' tests/suite.py`), WireBall's link
  rows; kern_small's `small128`.
* KEYBOARD.DRV: `kbdlayouts`, `kbdlayoutfont`, `kbdlayouttransitions`,
  `kbdlayoutat`, `kbdlayoutabort`, `kbdlayouttext-vga`, `-cga`, `-herc`,
  `kbdlayouthiber`, `kbdlayoutlegacy`, `kbdlayoutreal` (kern_mega),
  `kbdsettings`, `kbdsettings-small`.
* WIN95.DRV: `thm95`, `dispthm`, and kern_mega's port of `thm95`.
* DOCK.DRV: `dockmodule`, `dockpos`, `dockmark`, `deskdock`, and kern_mega's
  port of `dockmodule`.
* EXTD.DRV: `extdmod`, `blitcut`, `mcgaext`, `vesaext`, `vesaext2`,
  `megaext`, `megarmbext`, `vidext`, `vidlivext`, `dispseam`, `vbtseam`,
  `dispstrad`.
* DESK.DRV: `stik`, `stikboot`, `stikswap`, `stikcard`, `stiknote`,
  `deskclock`, `deskcalgrid`, `stikmenu`.
* `hotpar` (fast; no resident byte moves).

## DEFECTS FOUND

1. **tests/kbdlayouttext.py's `--negative-release` control names a symbol
   that does not exist** (`syms["klm_release"]`; the arm is `klm_hold`'s
   `.release` since a driver size pass). The negative control raises
   KeyError instead of arming. Not fixed (a test file, and only its
   break-it-on-purpose leg): found by grepping tests/ for `klm_`.

## TAKEN, gated

(filled in below as batches are gated)
