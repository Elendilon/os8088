# ksp25 agent "desk" - the desktop zones, shortcuts, the dock, and the desk modules' doors

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Proof: the unicorn A/B on both
kernels (desk_owner / desk_free / desk_cbit / desk_cell_xy; db_paint, db_hit,
db_click, db_rclick, db_force; and on kern_big the whole desk - reflow, zone
draw, damage mask, click, select, unselect, the item door): 0 differ. Gates:
the four builds (hotpar green), stkbalance 0, ovlchk, checkdocs.

| kernel | `.text` | `.bss` | `.cold` | resident |
|---|---:|---:|---:|---:|
| kern_big / kern_emu / kern_mega | -35 | 0 | -60 | **-95** |
| kern_small | -33 | -2 | -21 | **-56** |

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`, row `desk`):
the RESIDENT parts of `desk.inc`, `desksc.inc`, `dock.inc`, `stikmenu.inc`,
`deskmod.inc`, `winmod.inc`, `extmod.inc`, `wallmod.inc`, `dockmod.inc`.
Branch `ksp25-desk`, base `f04724c0a`. Every figure is ASSEMBLED
(`/home/user/ksp25/bin/secs.py --diff`, `tools/os88rdiff.py kernel f04724c0a .`)
unless it says est.

**This note was first written at the owner's CHECKPOINT** (2027-01-01), so
that another agent can take the area over cold. Its IDEAS section is the
whole of what was priced or noticed, built or not.

Nothing in these files changed since the last sized tree (`309fbc47`): every
resident routine here is `same` in `rdiff-big.txt`. So this was a reading
pass, routine by routine with its callers, and what it found is the usual
mix: a value a register or a neighbour already holds (desk_pic's origin, the
caption's pen phase, db_key's ZF), a helper called where its one instruction
does (desk_zs in the damage walk), two bodies that are one (the dock's two
span unions), and loops indexed by a word displacement where a pointer walks
(desk_reflow, the zap loop).

## BASE AND TIP

See TAKEN's table at the foot of this section once the in-hand batch is
gated. At the checkpoint, with the in-hand edits in the tree (assembled on
all four kernels, NOT yet gated by `make`):

| kernel | `.text` | `.bss` | `.cold` | resident |
|---|---:|---:|---:|---:|
| kern_big | 39,923 -> 39,888 (**-35**) | 5,017 (0) | 37,461 -> 37,399 (**-62**) | 90,336 -> 90,239 (**-97**) |
| kern_small | 28,835 -> 28,802 (**-33**) | 2,795 -> 2,793 (**-2**) | 20,443 -> 20,420 (**-23**) | 54,941 -> 54,883 (**-58**) |
| kern_emu | 40,096 -> 40,061 (**-35**) | 4,985 (0) | 37,325 -> 37,263 (**-62**) | 90,341 -> 90,244 (**-97**) |
| kern_mega | 45,328 -> 45,293 (**-35**) | 5,240 (0) | 50,162 -> 50,100 (**-62**) | all sections 129,818 -> 129,721 (**-97**); `.mega` unchanged, `mres` 61,952 unchanged |

No module image, `.ovl`, `.boot2`, `.boot3`, `.lowbss`, `.vga` or `.mega`
byte moves. `KERN_SIZE` is unmoved everywhere (the bytes fell into rung pads:
bytes, not rungs).

**Parity**: every routine of these files is BEHIND the last pinned hot
routine of its section on every kernel (`.text`: `ui_task`; `.cold`:
`dsk_next_clus_x`), so no `hotpar` entry can move. But `.bss` follows `.text`
with `valign=1`, so kern_big's and kern_small's ODD `.text` totals (-35, -33)
flip the address parity of every `.bss` word; the coordinator's merged total
decides that, and IDEAS 1-4 below each hold a spare odd or even byte to pair
with.

## TAKEN (committed)

None yet at the checkpoint. See IN HAND.

## IN HAND (in the tree, uncommitted; saved as `/home/user/ksp25/handoff/desk-wip.patch`)

`kernel/dock.inc` and `kernel/desk.inc`, all of it assembling on the four
kernels with the figures above. What is left: the gate (`make`, `make small`,
`make emu`, `make mega`, stkbalance) and finishing the unicorn equivalence
runs (`/home/user/ksp25/scratch/desk/harn.py` loads a base and a tip
assembly at their own segments, calls one routine in both with the same
state and compares registers, flags and named memory; `t1.py` is
desk_owner / desk_free / desk_cbit / desk_cell_xy).

Bytes are kern_big (= kern_emu = kern_mega) / kern_small.

### dock.inc (`.text` -35 / -33, `.bss` 0 / -1)

1. **`db_span`: one union for both spans** (-13 / -13). `db_force_x`'s
   tail and `db_px_add` were the same eight instructions on two pairs of
   words. `db_px_add` is `mov bx, dock_px1` falling into `db_span`;
   `db_force_x` banks BX and calls it with `dock_dx1`. `%if` pins the two
   pairs adjacent. `db_px_add` now clobbers BX: its two calls are db_paint's
   forced span (BX is loaded two instructions later) and the tile walk (inside
   a push/pop of BX). Nothing else calls it (grep `kernel/`; DOCK.DRV has its
   own). **Cycles (warm)**: db_px_add +17 (a `mov bx, imm` and [bx+2]'s EA);
   db_force_x +87 (push/pop BX, `mov`, call, ret) once per damage pass that
   reached the strip, which then runs an hline and a fill (>= 6,900 clocks)
   - and item 2 takes 8-20 clocks a tile back on the same path.
2. **db_paint's zap loop walks the tiles' RIGHT edge in BX** and takes the
   left by `lea` (-2 / -2, and 8 clocks a tile the damage covers, 20 a tile
   left of it). Same two unsigned compares on the same values.
3. **The tile walk does not bank the old key** (-1 / -1): `xor ax, dx` moved
   above the bracket, and `.rebuild`'s "the tile went away" is `cmp word
   [bx], 0` (the key stored seven lines up) where it was `cmp ax, dx`.
   A push and a pop fewer per changed tile.
4. **`db_tile_x` is `mov al, DOCK_STEP / mul cl`** (-2 / -2): no `mov ax,
   cx`, and BX is no longer spent. Callers: db_tile_rect, db_mark_rect,
   db_draw_tile (now through db_tile_rect) - all pass the index in CX.
5. **`db_draw_tile`** (-7 / -7): `thm_ink` first (it keeps everything) so
   the rect is ONE `call db_tile_rect`; the tile's left rides the stack
   across the icon (SI is the icon's) and the two marks take it in AX, where
   it was copied to SI and back three times. Same draws in the same order.
6. **`db_key` answers ZF on kern_big and `db_hit` reads it** (-3 big): `or
   ax, ax` gone, and the 0 DI wants is in AX (`xchg ax, di`). Every exit of
   kern_big's db_key was checked: `.none` is `xor ax, ax`; a live key leaves
   by `jne .out` (ZF = 0) or `or al, DOCK_K_ACT` (non-zero).
7. **`db_hit` answers ZF = "no tile"** (+2 big / +1 small in it, -4 / -4 at
   its two callers): `.in: or di, di` (CF = 0) and SKIPAL1 over `.miss`'s
   `stc` on kern_big; db_click and db_rclick drop their own `or di, di`.
   Two callers, both in dock.inc.
8. **`db_click` chooses the command into AX and calls once** (-2 / -2):
   `mov ax, inst_restore` / `inst_minimize` / `wm_front`, `.cmd: call ax`.
   All three "preserve every register" and none takes AX (headers read:
   inst_restore in DI, the other two in BX; wm_front pushes AX itself).
9. **`db_rclick` leaves through `db_click.fdone`** (-3 / -3): its own
   `call gfx_unlock` went; the three refusals jump straight to the unlock.
10. **`[dock_drew]` is `%ifdef DOCK_OPT`** (- / -1 `.bss`): DOCK.DRV's
   dkx_paint is its only reader and kern_small has no DOCK.DRV (grep
   `kernel/ tests/ tools/ drivers/ apps/ boot/ kerndos/`).

### desk.inc (`.cold` -62 / -23, `.bss` 0 / -1)

11. **`desk_live`'s shortcut arm** (-3 big): the Sticky mark is one `cmp
   byte [es:bx+SC_R_STIK], SC_STIK` whose ZF is the answer; the refusal's is
   `cmp al, al`. Truth table: no row -> ZF 1; sticky -> ZF 1; else ZF 0, as
   the sbb/inc gave.
12. **`desk_owner`** (-4 big): BX counts the zone from -DESK_NZ to 0 against
   `[bx+desk_zslot+DESK_NZ]`; no CX, no `loop`, and hit and miss share a
   tail (`mov ah, bl / add ah, DESK_NZ / cmc`: the add carries exactly on a
   hit). Lowest zone first, as before. ~3 clocks a zone slower (46 against
   43), on the reflow alone: under 0.1% of a mount for a typical desktop,
   ~2.5 ms worst case for 24 items against a mount's >= 400 ms.
13. **`desk_free`** (-3 big): `mov al, 0FFh` / `inc ax` at the loop head and
   one `cmc` for both answers. Faster per taken cell.
14. **`desk_cbit`** (-2 / -2): `and al, 7 / xchg ax, cx`. It now clobbers AL;
   desk_cmark banks AX, desk_zones_paint reloads it.
15. **`desk_reflow` walks SI beside DI** (-8 big): `[si]`, `[si+DESK_NZ]`,
   `[si+2*DESK_NZ]` for the three tables (`%if` pins them DESK_NZ apart).
   Every callee keeps SI (desk_live, desk_owner, desk_free, desk_cmark
   read). Faster.
16. **`desk_cell_xy` divides by BYTES** (-2 / -2, ~70 clocks faster): `div
   byte [desk_rows]`, and BX is never touched. The quotient (a column) is a
   cell over at least one row, so a byte; rows are far below 256
   (DESK_FITS).
17. **`desk_caprect` reads `[desk_zdrv]` itself on kern_big** (-3 big): both
   callers loaded it into AL at the call. kern_small's takes AL still, and
   its `mov bx, ax` is `xchg` (- / -1).
18. **`desk_dmg_zones_x`** (-2 / -2, and faster on every damage pass):
   desk_zs written in (`mov al, [di+desk_zslot-1] / cmp al, DSL_NONE`), DI
   runs zone + 1 so the loop's `dec di` is its end test (the `rcr`s keep
   ZF).
19. **`desk_click_x`: one `desk_select` for hit and miss** (-2 / -2): `inc
   al` / `jz .out` tells the miss (0xFF) with CF kept, `dec ax` puts the
   zone back.
20. **`desk_select`** (-4 / -2): `.oneh` (`xchg al, ah` falling into `.one`)
   called twice; on kern_big `.one` drops `jc .o` - desk_cmark passes over
   the DSL_NONE desk_zs answers for a zone not shown. kern_small's
   desk_unsel_x drops the same `jc` (- / -2).
21. **`desk_draw_zone` (kern_big)**: the pen is banked by `mov bx, imm /
   xchg bx, [gfx_b1ink] / push bx` (-2).
22. **`desk_pic` takes its origin from `[ico_bx0]`/`[ico_by0]`** (-6 big,
   faster): desk_col, whose two calls these are, stored exactly DESKPIC's
   column and the cell's top there.
23. **`desk_col`'s Color ground through `desk_gfill.go`** (-2 big; +43
   clocks on the Color / wallpaper ground only, against a thm_desk fill).
24. **`ico_band_x`** (-2 big, ~90 clocks a row faster): `lodsw`, rows
   counted in BL, SI left on the next row by the row's own words - only a
   row outside the band steps it.
25. **`desk_cap`** (-10 big, ~45 clocks a glyph faster): the pen's phase is
   one number for the caption (DL), its byte a pointer that steps (BP), and
   a glyph row is `es lodsb / mov ah, 0 / ror ax, cl / xor [di], ax`.
   Arithmetic: phase = (x + ZOVER) AND 7; first byte is the band's second
   iff phase < ZOVER. `ror` of 00:row by p gives AL = row >> p, AH = the
   spill - the order a word store writes.
26. **`desk_zones_r_x` answers no CF** (-1 big): the `clc` was dead (its one
   caller, wm_paint_dmg, reads none; header and comment say so).
27. **`osapi_desk_item_x`** (-6 big): the add loads its answer before the
   reflow so the withdraw joins at the call and both fall into `.ok` (-3);
   the link's refusal is `cmp al, 0FFh / cmc` (-1); the withdraw zeroes the
   word by `sub [desk_svc_seg], bx` (-1); the caption's NUL is stored from
   CL, 0 off the `rep` (-1). AL on every path is what it was (a withdraw
   still answers its own 0).
28. **kern_small's `desk_zone_redraw`**: `.full` falls into `.nonep`'s pop
   (- / -3).
29. **kern_small's `desk_draw_zone` keeps the zone in DI** (- / -8 `.cold`,
   -1 `.bss`): `[desk_zdrv]` is kern_big's alone now; and the pen's x is
   `xchg ax, cx` / two `inc`s.

## IDEAS - everything priced or noticed and NOT in the tree

The first four were designed to the instruction and were about to be applied
when the checkpoint came; `/home/user/ksp25/handoff/desk-next.py` is the
edit script (exact old/new text, asserts each match once). None is built.

1. **desksc.inc `sc_modcall` stops banking BX** (-4 big `.cold`). BX is
   mod_live's row. Callers all checked: desk_click_x (kretfc_bp frame),
   osapi_desk_item_x (pushes BX), sc_rclick_x / desk_key_x (ui.inc's three
   sites read nothing after: `jc .events`, `ret`, `ret`), files.inc's
   fm_dgdrop ("clobbers everything"). Cold. Safe as read.
2. **desksc.inc `stik_boot` walks every shortcut zone** (-8 big): drop `mov
   cl, [sc_nrows] / xor ch, ch / jcxz`, the CX bank round sc_open and the
   `loop`; end on `inc ax / cmp al, DESK_NZ / jb`. sc_row answers CF = 1
   past `[sc_nrows]` with nothing read, so a machine with no rows still does
   no I/O; +~1,500 clocks once per boot.
3. **desksc.inc small ones** (-3 big): `sc_row`'s `mov bx, ax` -> `xchg`
   (-1, AX is popped); `sc_walk`'s `.sep: mov byte [si], 0` -> `mov [si], ch`
   (CH = 0, count <= 13) and the `jmp short .stat` before it -> SKIPF2 over
   that 2-byte store (-2; flags dead before `mov si, assoc_doc`).
4. **stikmenu.inc** (-6 big `.cold`): `stm_act_x` = `call far [..ACT] / jmp
   short stm_track_x.drop` (-4; it then returns AX = 0FFFFh, and AX is its
   documented clobber - ui_cmd's `.stik` is `call / ret`); `stm_track_x`'s
   refusal calls hbf_nodisk and FALLS ON into the far call (-2): with
   mod_need's CF = 1 the slot is mod_gone (CF = 1, registers kept) and
   mod_drop finds no claim (mod.inc read: `.badarm` disarms, `.freefail`
   frees, a kept row re-drops harmlessly). deskmod.inc `desk_drop_x`: walk
   `inst_tab + I_FLAGS` so the test is `[si]` (-1).
5. **DEFECT, kern_mega: `desk_need` (deskmod.inc) does not save
   `[drv_vol_cwd+2]`** - see DEFECTS FOUND 1. +8 `.cold` on kern_mega.
6. **dock.inc `db_key`'s minimized bit** (est. -2..-4, kern_big): `test byte
   [di+I_FLAGS], 1 / jz / or al, DOCK_K_MINI` is 8 bytes; no branch-free form
   was found that keeps AH (the key's identity byte). Not solved.
7. **desk.inc `desk_zones_paint_x`'s three stores** (`mov word
   [wm_dmg_stwin], 1`, `mov word [wm_dmg_st1+4], 8000h`, `mov byte
   [wm_dmg_npro], 1`: 17 bytes): a base register (`mov di, wm_dmg_npro`,
   three `[di+d8]` stores) is -1 but leans on wm.inc's layout; `inc word
   [wm_dmg_stwin]` (-2) needs the word PROVED 0 between passes (wm.inc 5631
   says "left set", so probably not). Better: a wm.inc entry "arm an empty
   vacated rect, promote nobody" if a second caller wants it (deskmod.inc
   335 and ui.inc 2041 store npro = 1 too).
8. **desk.inc `desk_paint_mask_x` on kern_big is ~2,100 clocks a damage
   pass doing nothing** (24 `shl/rcl` of a memory dword; the mask is empty
   whenever desk_zones_r drew everything). A `mov ax, [desk_dmgm] / or ax,
   [desk_dmgm+2] / jz` early-out is +9 bytes; the low byte of the dword is
   garbage by design, so it needs masking. SPEED, not bytes - for whoever
   next spends on the damage path.
9. **desk.inc: desk_caprect runs TWICE per zone draw** (desk_draw_zone for
   the ground, desk_cap for the caption; each a font_width far call, ~900
   clocks). Carrying the rect across desk_col costs five pushes and pops
   (+4 bytes); drawing the caption before the picture column carries it for
   two (same bytes, ~900 clocks faster) but swaps the order two blits land
   in - final picture identical, transient frames differ: WANTS THE OWNER if
   anyone builds it.
10. **desk.inc `desk_col`'s `.row` fill** toggles the dither with a `test
   dl, 1 / jz / xor` per row; `xor ax, bx` per row with the phase resolved
   once is +1..+3 bytes and ~30 clocks a row faster (34 rows a zone). Speed.
11. **desk.inc `desk_zones_r_x`'s `.kk: jmp .k`** is 3 bytes, 15 over short
   reach. It goes short (-1) only if ~15 bytes leave the ring body; moving
   the ring step below the body needs the body under ~115 bytes (it is 121)
   and makes `jnz .z` the long one. The four `mov [si+n], reg` (11 bytes) and
   the second `call desk_zone_rect` (Color path; the rect is already in
   `[si..si+6]`) are where to look. Not solved.
12. **desk.inc `desk_g2`**: `[desk_zx]` is loaded twice and adjusted twice
   (`sub ax, DESK_ZOVER`, `add cx, DESK_CW + DESK_ZOVER - 1`); storing the
   cell's OUTER x1 instead (desk_draw_zone: `dec ax / dec ax` before the
   store, +2) makes one load bare (-3): est. -1. desk_colr would add 38.
13. **desk.inc `desk_select`'s menu item** (`push ax / sub al, DESK_SC0 / cmp
   al, SC_MAX / mov ax, sc_s_remx / adc ax, 0 / mov [menu_items_file+2], ax
   / pop ax`, 15 bytes): no shorter form found (a byte store of the pointer's
   low half needs sc_s_remx's low byte proved below 0FFh, which `%if` cannot
   ask of a relocatable label).
14. **desk.inc `desk_hit`'s four-compare rect test** (16 bytes) and
   `desk_zone_xy / desk_rect_ax` pair: a shared "point in AX..DX rect" helper
   in `.cold` does not exist; not priced against other files' copies.
15. **desksc.inc `lnk_open`'s two `add sp, LNK_SIZE` tails**: re-derived,
   still no saving (a `lea sp, [bp+LNK_SIZE]` tail keeps CF but BP is
   sc_walk's on the fall-through; `mov bp, sp` there costs what it saves).
   ksp21's refusal stands.
16. **desksc.inc `sc_walk`'s `xor dx, dx / mov es, dx`**: `mov es, di` (DI is
   0 there) saves nothing because DX:CX = 0 is ld_pkg_start's "no image";
   `cwd` off `mov ax, bp` (-1) is WRONG for a hostile `.LNK` kind >= 80h (it
   would make DX:CX non-zero and hand the loader a garbage "image"). Do not.
17. **deskmod.inc `desk_drop_x`'s AX bank** (-2): five call sites in
   instance.inc, loader.inc (three) and mega.inc; only loader.inc 1301 was
   proved AX-dead. The other four need their routines read (sched's, load's,
   mega-a's lines).
18. **deskmod.inc `desk_need`**: three overlapping word pushes
   (`[drv_vol_cwd]`, `+1` / on kern_mega `+2`, `+3`) cost exactly what the
   `mov al / push ax` form does. No saving.
19. **winmod.inc `thf_apply`'s `call mod_drop / clc`** (-1) if mod_drop is
   documented to answer CF = 0; today its contract is "flags only", so it is
   CROSS-FILE to `load` (mod.inc): say what CF it leaves.
20. **dock.inc `.text` <-> the coordinator's parity**: `db_mark_ax` could
   take the tile's left in SI through a `db_mark_si` entry - superseded by
   item 5 above; and the three one-byte items (3, 6, 7) are the odd ones if
   a partner is wanted.
21. **The Dock's fourteen `jmp far [dkv+n]` doors as patched far jumps**
   (LAST-DROP-BYTES 7.8.1, -42 resident): still the owner's open question
   (self-modifying `.text`); nothing new.
22. **`[desk_zold]` (24 bytes of `.bss`)**: the reflow's diff memory. A
   stack copy needs pass 1 and pass 2 to run in opposite orders (pops come
   back reversed) and 48 bytes of whatever stack the reflow runs on.
   Refused on the stack, recorded so nobody re-derives it.
23. **`desk_rows` as a byte** (-1 `.bss`, after TAKEN 16 the resident reader
   is a byte): its writer is the DESK_GRID macro, expanded in `.modu` and
   `.boot3` (m-ctrl's and boot's), `mov [desk_rows], ax` -> `al`. CROSS-FILE.

## REFUSED

* **`push word [gfx_color]` / `pop word [gfx_color]` in desk_draw_zone**
  (-2): the byte after it is `gfx_dis`, which a pen setter inside the draw
  (a driver's DRV_ICONV callback) may legitimately leave changed; restoring
  it is a behaviour change.
* **`desk_cbit`'s mask by `rol ah, cl` with CL = the whole cell** (-3): an
  8086 rotates CL times, up to 255: ~16,000 clocks per idle zones pass.
* **`desk_zones_paint_x` consuming a dirty byte by `shr byte [m], 1`**: a
  `desk_cmark` from another task mid-scan would land on a shifted byte. The
  test-then-xor of one bit is what makes the walk safe.
* **`osapi_desk_item_x`'s withdraw through the add's `mov al, DESK_SVZ`**
  (same -3 by another route): it would change the undocumented AL a driver's
  withdraw returns (0 -> 8). Built the form that keeps AL instead (TAKEN 27).
* **db_span with db_force_x's body inline and db_px_add jumping into its
  frame** (-12): +125 clocks on every db_px_add (a changed tile), against
  +17 for the form taken.
* **db_force_x clobbering BX** (saves the bank, -2 and 27 clocks): its
  callers are wm.inc's (dock_force_r at wm_paint_dmg) and DOCK.DRV's twin
  shares the slot; not mine to change.
* **`desk_owner` by index with `cmp bl, DESK_NZ`** (-5, one more than
  taken): +15 clocks a zone, 13 ms worst case on a full desktop's reflow.
* **A `db_hit`-and-lock prologue shared by db_click and db_rclick**: +4.
* **`desk_cap`'s byte/phase by `aam 8`**: not V20-safe.

## READ / NOT READ

Read closely, every resident routine, with a listing beside the source and
every caller found by grep: all of `desk.inc` (both kernels' arms, listings
for kern_big and kern_small), `desksc.inc` lines 1-640, `dock.inc` (all),
`stikmenu.inc` 1-118, `deskmod.inc` 1-145, `winmod.inc` 1-135, and the heads
and feet of `extmod.inc`, `wallmod.inc`, `dockmod.inc` (which have NO
resident code of their own: EXF_SYNC expands in CTRL.DRV and `.boot3`,
WALL.DRV's resident half is vga12.inc's, DOCK.DRV's is dock.inc).

NOT read: kern_mega's and kern_emu's listings of these files (they assemble
kern_big's text here; only deskmod.inc's desk_need differs in substance - see
the defect); the module halves; `desk_init` (`.ovl`, boot's); the DESK_GRID /
DESK_ROWCALC / DOCK_GEOM / DOCK_APPLY macro bodies (they expand in `.modu`
and `.boot3`: m-ctrl's and boot's); the callers of `desk_drop_x` beyond the
five sites' own lines.

## WANTS THE OWNER

None taken. IDEAS 9 (caption before picture: ~900 clocks a zone draw faster,
transient order changes) and IDEAS 21 (the Dock's patched far jumps, -42)
are the two that would need the owner.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

* **disk.inc (disk-b), ~line 4637**: `call desk_zs / jc .learnt / call
  desk_cmark` - the `jc` is dead (-2): desk_cmark passes over the DSL_NONE
  desk_zs answers for a zone not shown (TAKEN 20's argument).
* **wm.inc (wm-b), line 5666**: `dock_px_rect` (dock.inc, 26 bytes with
  `dock_swap_side`, which nothing else names) has ONE caller; written there
  it saves its call and `ret` (-4 `.text`).
* **wm.inc comment (wm-b)** at wm_paint_dmg's `call COLD_SEG:
  desk_zones_r_x`: still true ("It answers no CF"); TAKEN 26 deleted the
  `clc` that comment said was unread.
* **dockmod.inc `.modk` (m-desk)**: `dkx_paint` counting in a register as
  db_paint does would delete `[dock_drew]` on kern_big too (-1 `.bss`;
  ksp21/ui.md's item). It is now `%ifdef DOCK_OPT`, so only kern_big pays.
* **kernel.asm (core)**: `cw_thm_desk` has two `.cold` call sites left on
  kern_big after TAKEN 23 (desk_gfill's, and extmod's in a module); the
  three `call KERNEL_SEG:cw_X / ret` tails in desk_pic (`cw_drv_pkg_call`,
  `cw_icon_draw`, `cw_icon_draw_ix`, 6 bytes each) would each be a 3-byte
  `jmp ct_cw_X` if a trampoline existed - it pays from four `.cold` sites
  a target; count them kernel-wide before building one.
* **mod.inc (load)**: IDEAS 19 - document mod_drop's CF.
* **desk.inc's macros (m-ctrl / boot)**: IDEAS 23, `desk_rows` as a byte.

## ROWS TO RUN (named, not run)

The dock (TAKEN 1-10): `dockmark`, `dockpos`, `deskdock`, `paintdock`,
`paintdocksmall`, `dockmodule`, `mega-dockmodule`, `deskclose`, `dispclose`
(the tile's Close popup), `dispdrag` (a damage span over the strip),
`dispfsx` (db_force under a fullscreen window), `deskzoom` (db_tile_rect).
The desk (TAKEN 11-29): `zonedmg`, `deskwhole`, `deskdrag`, `deskfdd`,
`deskclip`, `deskclipsmall`, `desksmall`, `deskflash`, `deskzoom`,
`deskpen`, `deskfit`, `deskground`, `deskitem`, `wirezone`, `desksc`,
`stik`, `stikboot`, `stikmiss`, `stikshort`, `stiksmall`, `deskkeys`,
`deskbench`, `vesa` (a 1024x768 grid: TAKEN 16's byte divide), `wall`
(TAKEN 23's ground), `smalllaunch`, `mega-desksc`. The pixel-exact ones for
TAKEN 22, 24 and 25 (the picture column and the caption) are `deskpen`,
`deskfit`, `deskflash` and `desksc`.

## DEFECTS FOUND

1. **kern_mega: `desk_need` loses the outer bracket's high cluster word -
   NOT FIXED (found at the checkpoint; the fix is written below).**
   deskmod.inc's desk_need saves `[drv_vol_cwd]` (a word) and
   `[drv_vol_drv]` round mod_need, because its callers run INSIDE sc_open's
   drv_vol bracket and mod_need's own drv_vol_bank would overwrite the pair
   (its banner). On kern_mega (OS88_FAT32) the pair is THREE cells:
   drvvol.inc declares `drv_vol_cwd: dw 0` / `dw 0` (the high word) /
   `drv_vol_drv`, and drv_vol_bank writes `[drv_vol_cwd+2]` - under
   MOD_CACHE on EVERY mod_need, loaded or not. So after a widget's launch
   from a desktop shortcut or stik_boot, sc_open's drv_vol_back goes to
   cluster (the widget folder's high word : the user's low word). Wrong
   whenever the two folders' first clusters differ above 65,535 - a FAT32
   volume with directories past cluster 65,535, which a filled hard disk
   has. Found by reading desk_need against drvvol.inc. The fix, +8 `.cold`
   on kern_mega only:

       push word [drv_vol_cwd]
   %ifdef OS88_FAT32
       push word [drv_vol_cwd+2]
   %endif
       ...
   %ifdef OS88_FAT32
       pop word [drv_vol_cwd+2]
   %endif
       pop word [drv_vol_cwd]

   No row reaches it (it needs a FAT32 volume with a Sticky App in a folder
   above cluster 65,535: `fat32big` beside `stikboot` is the nearest pair).
2. **`db_paint`'s banner on the tile walk said DX carried the old key "across
   the `xor dx, ax` below"** - there is no such instruction (it is `xor ax,
   dx`); corrected with TAKEN 3.
