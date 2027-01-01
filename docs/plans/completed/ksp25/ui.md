# ksp25 agent "ui" - the UI task, the menu bar, the toast, the progress widget

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND is committed as one batch. Re-read hunk by hunk against the
callers: `ui_cmd_reboot` never returns; `app_close_now` keeps AX on every arm
(the posted ladder now reads it); `ext_e_menu` keeps AX = the width;
`menu_popup`'s count is at least 1 at the new loop; `menu_pull` has two callers
and both bank the five registers; `wm_su_precover` keeps DX, which `ui_drag`
now holds across `wm_dg_precover`. Gates: the four builds (hotpar green),
stkbalance 0 (the SKIPF1 over a `popf` included), ovlchk (menu_init's far jmp
accepted), checkdocs.

| kernel | `.text` | `.cold` | resident | `.ovl` |
|---|---:|---:|---:|---:|
| kern_big / kern_mega | -178 | -8 | **-186** | -18 |
| kern_emu | -176 | -8 | **-184** | -18 |
| kern_small | -140 | -8 | **-148** | -18 |

`ui_drag` banks AX, BX, CX and SI round `wm_dg_precover`, which (wm-a) spends
DI as well: ui_drag holds nothing in DI there.

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`), section 2's `ui`
row: `kernel/ui.inc`, `kernel/menu.inc`, `kernel/toast.inc`,
`kernel/fprog.inc`. Branch `ksp25-ui`, base `f04724c0a` (build 897).

**CHECKPOINT STATE (written at the coordinator's checkpoint).** Every edit
below was IN HAND and uncommitted when this note was first committed; the
whole diff is saved at `/home/user/ksp25/handoff/ui-wip.patch` (applies to
`f04724c0a`). At that moment it ASSEMBLED on kern_big and kern_small
(`tools/os88rdiff.py`), had NOT been assembled on kern_emu / kern_mega, and
NO gate had run (`make`, `make small`, `make emu`, `make mega`, stkbalance,
ovlchk, checkdocs). SPEC.md 12.4's `menu_drop` contract line still has to
move with item M-drop. The sections below are updated as the gates run.

Figures are ASSEMBLED (`os88rdiff kernel f04724c0a .`, and
`-D KERN_SMALL --build build/smallk`), ungated where marked.

## BASE AND TIP

| kernel | `.text` | `.cold` | `.ovl` (boot-once) | state |
|---|---:|---:|---:|---|
| kern_big | 39,923 -> 39,745 (**-178**) | 37,461 -> 37,453 (**-8**) | 2,101 -> 2,082 (-19) | assembled, ungated |
| kern_small | 28,835 -> 28,695 (**-140**) | 20,443 -> 20,435 (**-8**) | 1,484 -> 1,465 (-19) | assembled, ungated |
| kern_emu | expected = kern_big | | | not yet assembled |
| kern_mega | expected = kern_big (shared code; `fpg_lzfeed` differs by KDS only) | | | not yet assembled |

`.bss`, `.lowbss`, `.vga`, `.mega` untouched. Resident = `.text` + `.cold`
deltas: **-186 kern_big, -148 kern_small**. `.ovl` is boot-once (disk bytes
and the blob, not resident).

**Parity.** `ui_task` is preceded by an auto pad (`times (($-$$) & 1) nop`
on kern_big, the inverse on kern_small). The base had the pad byte on
kern_big and none on kern_small; the bytes ahead of `ui_task` now sum to
-117 (big) and -94 (small), so NEITHER kernel carries the pad (that is one
of the bytes saved on kern_big, and why item F1b was taken: without it
kern_small grew a pad). Inside `ui_task` the three stretches the idle pass
runs keep their parity against the entry: every delta between two hot
stretches is even, per kernel (Z1 -2/-2... see U items). After `ui_task`
ui.inc's own delta is even on both kernels (-60 big, -46 small), so nothing
after ui.inc shifts by an odd amount. `os88rdiff --hot` over t_hotpar's list
reports no parity failure (only `ui_task: changed`, its body, and
`gfx_blit4: equ`, a segment relocation).

## IN HAND (all in the working tree and in the patch; none committed yet)

Each item: where, what, bytes big/small, how it is proved, what is left.

### fprog.inc

* **F13 `fpg_gbare` moved in front of `fpg_bare`, falling into it** (-3/0).
  It sat 184 bytes away, so its `jnz fpg_bare` was NASM's 5-byte inverted
  pair on kern_big (already short on kern_small). Now `fpg_gskip` (the four
  instructions of the not-shown arm) + `fpg_gbare: call fpg_bare / dw
  fpg_show / jz fpg_gskip` + fall into `fpg_bare` (an `%if` pins the fall).
  Same instructions on both arms; the shown arm loses a taken jump.
* **F6 `fpg_show`'s origin block (OS88_SNDCARD)** (-6/n.a.): `mov dx, bx`
  before `xchg bx, [fpg_x0]` (DX = new origin) replaces `cmp bx, [fpg_x0]`
  and the later `mov dx, [fpg_x0]`; ONE `cmp dx, bx` serves both `je .x0`
  and `jb .lt` (`mov`/`lea` between write no flag). The `or al, al / jz .x0`
  moved above the compare: both orders reach `.x0` with AL unchanged.
* **F5 `fpg_finish`**: `and word [fpg_total], 0` for `xor cx, cx` + store
  (-1/-1). Below the `je .out`, so the unarmed unlock (hot, gfxcall-4) is
  untouched; CX is not read after (`.unpaint` takes AL).
* **F1 `fpg_stepb`'s feed arm (FPG_FEEDS, kern_big)** (-4/n.a.): the body
  is in line; the between-phases arm calls `fpg_stepb` itself after
  `fpg_begin` resumed the scale (guarded by the `cmp word [fpg_total], 0`
  that was already there, so it cannot recurse twice). A phase's report
  (OSAPI_FS_PROG) loses a call, a `ret` and a jump; the feed (once per 4KB
  of stream, lz.inc's LZ_FEEDN) pays a second pushf/bar flag/popf, ~150
  clocks, and 2 bytes more stack on that path (2 fewer on the common one).
* **F1b `fpg_stepb` banks fpg_step's five registers and leaves through
  `fpg_step.done`** (-1/-1): +2 push/pop pairs a report (~50 clocks).
  Taken for the pad (see Parity): it is what removes the pad on both.
* `fpg_bed.rows` label added (used by M6).

### toast.inc

* **T5 `toast_now` written into `toast_show`** (-4/-4): its one caller.
  The retire block (`.kill`) moved behind the `jmp kret_di` and jumps back
  to `.out`. `toast_now equ $` keeps the NAME: tests/assocwake.py stops a
  breakpoint on it, and an `equ $` is listed in the map's `.text` symbols
  (checked through `os88sym._parse_map`: 7128h, `.text`) without
  re-parenting NASM locals (checked with a scratch assembly).
* **T8 `[toast_scn]` is a BYTE, `[toast_scov]` the byte after it** (-6/-6:
  -5 code, -1 data). `toast_place` zeroes both with one word store and
  writes both with `mov [toast_scn], cx` (CL = cells <= TOAST_MAX+1, CH = 0
  or the `inc ch` of the over-the-clock arm). The one word reader,
  menu_bt_raw's strip, is `mov cl, [toast_scn]` with CH = 0 from the
  clock's `loop .cg` just above. `%if`s pin the adjacency and the byte.
  Other readers (`menu_sound`, `menu_ckend`, tests/mixer.py) read
  `[toast_scov]` as a byte by name.

### menu.inc

* **menu_init (`.ovl`, boot-once)** (-19/-19 of `.ovl`): the stores of 0 to
  `[menu_win]` (`.bss`, zero at boot, SPEC.md 2.5) and `[menu_sseg]` (`dw 0`
  in the image) went, with the AX/BX/DX bank round them, and the far door is
  left by `jmp KERNEL_SEG:spw_near` (its `retf` is ours). **os88ovlchk has
  not yet seen the far `jmp` out of `.ovl`** - if it refuses, write `call` +
  `retf` back (+1).
* **M17 menu_relayout's Locator arm** (-3/-3): `mov word [menu_set],
  menu_loc_set / jmp short .locname` - menu_loc_set's AM_NAME is
  menu_loc_name (a comment at the data ties the two).
* **M1/M2 menu_relayout's cell walk** (-5/-5): `xchg ax, bx` for the first
  edge, and the cell's right edge computed in AX (`add ax, bx`) so that the
  existing `xchg ax, bx` before the first `stosw` IS the step; DX is no
  longer used (`.done`/menu_ab_cell sets DX before reading it).
* **M3/M4/M5 menu_ab_cell** (-6/-6): the NUL is `mov [di], ah` and DX = 0 is
  `cwd` (AH = 0 from the `xor ax, ax` at the top: menu_ab_cat loads AL only,
  menu_es banks AX, wm_hnd keeps AX); the two item pointers go through AX
  and the accumulator store. Same words written as before (item 1 only with
  an About).
* **M6 menu_draw_bar's field fill through `fpg_bed.rows`** (-8/-8): AX = 0,
  CX = [vid_pwm1], then fpg_bed's own `xor bx, bx / mov dx, MBAR_H-2 / call
  thm_bg / jmp gfx_fill`. Same drawing calls in the same order; one `jmp`
  more on a forced bar.
* **M7 menu_sound** `and al, 0F8h` (-1, sound-card kernels).
* **menu_bemit written into menu_bt_raw's piece walk** (-26/-26): the
  colours stay in AX from thm_rpair to font_run (x built in CX with three
  `shl`), DI = the piece's last cell throughout, BX not banked round
  font_run (it keeps every register), the two bit-7 loops are one XOR
  subroutine (`.tog`: every cell of an inverted piece carries the bit, by
  the walk's own split), the gap fill takes its rows from DX (still
  MENU_TEXT_Y). `.piece/.pnext/.out` sit before the body so every jump is
  short (checked in the listing: no relaxed jcc in menu.inc).
  `menu_bemit equ $` keeps the name SPEC.md uses. Same calls in the same
  order: font_run, then thm_bg + gfx_fill for the strip's first cell.
* **M10/M11 menu_bent** (-3/-3): the title loaded once into SI and tested
  there (menu_bpad writes AX, CX, DX, DI only); the segment choice is
  `jcxz / mov es, cx / SKIPF2 / push ds / pop es`.
* **M12 menu_track's Sticky cell (KERN_BIG)** (-3/n.a.): MB_SEG and
  MB_NITEM read once. The Sticky cell now stores its 0 in `[menu_dseg]`
  too - read only by a dropped menu, and every drop writes it first
  (greped: stikmenu.inc does not read it; tests only write it).
* **M13 menu_popup's height clamp** (-3/-3): a counted `sub si,
  MENU_ITEM_H / loop` (count is 1..[vid_popmax]) keeps the width in AX; the
  EXT_MENU arm joins with AX = the width too (ext_e_menu's contract: "AX and
  CX kept"). <= ~200 clocks on a popup's open.
* **M-drop menu_pull / menu_drop** (-33 big, -27 small, net of menu_pull's
  +2): (a) menu_drop banks ES only - menu_pull is its one way in, and both
  callers (menu_track, menu_popup) have BX/CX/DX/SI/DI on their own frames
  and read none after the call; it ends in `ret` (was `jmp
  menu_track.out`). WIN95.DRV's `wn_stick` (called far from `.up`) banks its
  own registers and touches nothing of this frame (read). (b) the claim's
  size is computed from the registers menu_pull leaves (AX = y2, BX = x2, DX
  = y1, SI = x1 - a `mov si, bx` added in menu_pull); `xchg bx, dx / mul dx`
  keeps y1 in BX for vid_disp_planes. (c) the store of 0 to `[menu_sseg]`
  at entry went: the word is 0 in the image, every claim is handed back by
  the exchange at `.sel`, stm_open's by stm_shut, a shed zeroes it
  (mem_pg_own); one menu at a time. (d) first row `lea dx, [bx+5]` (BX =
  y1 from rect_get, kept by the four draws). (e) the free is on the
  restore's arm alone (the repaint's arm has just found no buffer).
  **SPEC.md 12.4's `menu_drop ... clobbers: nothing else` must be updated
  in the same commit.**
* **M18 menu_item_xor** `xchg ax, bx / inc bx` (-1/-1; neither writes CF,
  which EXT_MENU's selector rides on).
* **M19/M20 menu_kbnav (`.cold`)** (-8/-8): `[menu_cnt]` in BX for its five
  sites; `.place` uses two `xchg`.

### ui.inc

* **ui_task restart step (KERN_BIG)** (-2): `jae .hiber` / restart (never
  returns) / `.hiber: call hbf_perform` falls into `.keys`.
* **ui_task wake-redo** (-2/-2): `dec byte [wm_wkdef]` for the store of 0
  (0/1 at every writer: ui.inc's and events.inc's evq_mup), and SKIPF1 over
  the other arm's `popf`. Both inside the block the idle pass jumps over.
  **stkbalance has not yet seen the SKIPF1 over a `popf`.**
* **ui_task `.mup`** (-3/-3): `mov si, [ui_armw] / or si, si / jz`
  (ui_lit_off keeps SI).
* **ui_task `.evloop`** (-3/-3): the three loads through DI (= ui_ev, which
  evq_pop keeps). +1 clock each by `max(clocks, 4 x bytes)`, per event
  dispatched; never on a pass with no event.
* **ui_task `.title_bar` / ui_tdbl** (-2/-2): ui_tdbl takes the window in
  BX; the `mov si, bx` went (wm_zoom takes BX, ui_raise and ui_drag set SI).
* **ui_task posted ladder** (-6 big / -2 small): `and word [ui_armw], 0`;
  the close pass's one shared `gfx_unlock` + `or ax, ax / jnz .cl_next`;
  and on kern_big the timer pass's `and word [si+W_TIMER], 0` and `cwd`
  (AX >= 0 after the `js`), `dec byte [wm_tarm]` and `dec byte
  [cur_shchk]` (both 0/1 at every writer, each just found non-zero).
* **ui_arm_trk (KERN_BIG)** (-5): `call osapi_mouse.live` for the two
  pointer loads.
* **ui_drag** (-19 big / -16 small): the old rect loaded once (rect_get of
  ui_origx + two loads), banked on the stack across wm_dg_precover (which
  spends SI, AX, BX, CX and keeps DX) and summed after; `xor bx, bx / xchg
  bx, [wm_dc_win]`; and on kern_big `jz .done` came back into short reach
  (-3).
* **ui_grow's pure-shrink test** (-11/-11): `cmpsw` x2 and `lodsw` x2 over
  W_X..W_H against ui_rzx.. (ES = DS loaded there; SI, DI, ES dead).
* **ui_dispatch** (-6/-6): `cmp ah, [menu_abcell] / jne .notab` (AH != 0
  there, so it cannot match "no cell").
* **ui_sys_open** `xchg ax, bx` (-1/-1).

## LEFT TO DO on what is in hand

1. Assemble kern_emu and kern_mega (`rd.sh -D KERN_BIG -D KERN_EMU`,
   `-D KERN_BIG -D KERN_MEGA --build build/megak`), check the relaxed-jcc
   listing on each (scratch `lst1.sh <arm>`).
2. `nice make -j1`, `make small`, `make emu`, `make mega` (megaseg: every
   change is shared code, so kern_mega and kern_big lose the same `.text`).
3. `python3 tools/stkbalance.py` base vs tip over the four files (the
   SKIPF1 over `popf`, menu_drop's frame, toast_show's moved block,
   fpg_stepb's shared epilogue), `python3 tools/os88ovlchk.py` (menu_init's
   far jmp), `python3 tools/checkdocs.py`.
4. SPEC.md 12.4: `menu_drop` clobbers BX, CX, DX, SI, DI; entered from
   menu_pull alone. SPEC.md mentions of `toast_scn` as a word, if any.
5. Knob builds that name these files: NOCURDISK, NODRAGCACHE, REDRAWFULL,
   NOSIZESNAP, NOUIBLOCK, KFZTRACE (assemble-only check).

## IDEAS (not built; est. = estimated, unassembled)

| # | where | change | est. bytes | tier | to check |
|---|---|---|---:|---|---|
| I1 | ui_task `.wr_done`: `cmp byte [wm_wkdef],0 / je / clear` | `shr byte [wm_wkdef],1 / jnc` | -5 both (after the `dec` above) | H1 idle pass | +1 clock a pass by the 4x-bytes rule (21 vs 20), +5 raw: WANTS THE OWNER |
| I2 | ui_task `.chk_curs`: `[cur_shchk]` | `shr byte [cur_shchk],1 / jnc` | -5/-6 | tick pass | same trade as I1; every writer stores 1 (read) |
| I3 | ui_task `.chk_curs` | `call osapi_mouse.live` for the two loads | -5 both | pointer-moved pass | ~+53 clocks a pass, about 1% of a tick pass: WANTS THE OWNER; needs a Z3 parity partner |
| I4 | ui_task restart step | `dec ax` for `sub al, UI_RBQ_FLUSH` | -1 both | cold, but sits AHEAD of the idle pass | odd: shifts the whole idle pass; needs a partner in the same block |
| I5 | ui_task `.mup` on kern_small | `xor si,si / xchg si,[ui_armw]` (no ui_lit_off there) | -3 more small | per release | odd in Z2 on kern_small: needs a partner |
| I6 | ui_task `.chk_curs` on kern_small | `dec byte [cur_shchk]` | -1 small | tick pass | odd in Z3 on kern_small |
| I7 | ui_lit_on / ui_lit_off / ui_lit_go | `call kent_di` in each entry for the six pushes | -1 big | per pass while a chrome box is held (~95 clocks) | odd after ui_task: pair it |
| I8 | ui_grow | `xchg ax,cx / call wm_snap_w / xchg ax,cx` | -2 | once a grow | REFUSED below unless W_ONSIZE's AX is declared junk |
| I9 | ui_dispatch `.handler` | handler straight into BP (`or bp,bp / jz`) | -2 | per menu command | REFUSED below (CX at the callback) |
| I10 | `ui_click_t` | `equ ui_ev + EV_C`, deleting the copy at `.mdown` | -6 `.text`, -2 `.bss` | per press | NOT SAFE as it stands: ui_ev is rewritten by every pop (mouse-up, wake, evq_mup in a drag, evq_drain in SOUND.DRV's popup and WIN95's wn_stick); readers are desk.inc:1411, files.inc:3864/3868/4508 and ui_tdbl. Needs proof that no reader runs after another pop |
| I11 | menu_drop `.noclaim` | `mov es, dx` at the claim and `cmp word [menu_sseg],0` after rect_get | -1 | menu open | does mmf_mem_movable keep ES? |
| I12 | menu_drop item loop | hold x1+8 across the loop | ~0 | per item | no free register (menu_trunc spends DI, BP is menu_track's): priced +1 |
| I13 | menu_drop item loop | one `thm_pen_live` after the loop instead of one per item | 0 bytes, -1 call an item | per item | pen state with 0 items |
| I14 | menu_bt_raw `.cells` walk | one bound instead of `[menu_nbar]` + `[menu_abcell]` compares (the name cell is always LAST) | -2 est. | per bar composition | needs a register menu_bent keeps (it keeps BX only): priced, no gain found |
| I15 | menu_track dead zone | `mov ax, 0xFFFF / jmp short .none` | -1..-2 est. | per press | no cheaper 0FFFFh found |
| I16 | toast_show (TOAST_Q) | NUL from CH (`mov [di], ch` before `pop cx`) | 0 net | per toast | the retire path then owes a `pop`: priced 0 |
| I17 | toast_show | store the TTL into the record before the copy, no push/pop | -3 est. | per toast | CHANGES an edge: an empty-string retire would rewrite a QUEUED record's TTL. Not equivalent |
| I18 | ui_cmd's far tails (`call far X / ret` x6) | one dispatcher | ksp21 REFUSED 5 stands | | |
| I19 | fpg_begin `.out: jmp fpg_busy.out` | direct jcc to fpg_busy.out | 0 bytes, faster | per phase | one `jmp short` is 4 bytes out of reach |
| I20 | ui_task `.content_front` | reload the press point instead of `push cx / push dx` | -2 est. | per click | ui_ev can be rewritten by the handler (modal drains): not safe |

## REFUSED

1. **ui_dispatch's handler through BP without CX** (-2): ui_bill hands
   AX/BX/CX/DX to the package's AM_ONCMD / About handler, so CX would stop
   being the handler's own offset at its entry. Undocumented, but a
   register a package sees: not changed in an ABI-frozen pass.
2. **ui_grow's `xchg` round wm_snap_w** (-2): wm_ask_size calls the
   package's W_ONSIZE next with AX as it stands (the snapped width today);
   same reason.
3. **The `[wm_wkdef]` / `[cur_shchk]` test-and-clear as `shr`** (I1, I2):
   one clock more on the pass by the rule's own arithmetic. WANTS THE OWNER.
4. **`dec ax` in the restart step** (I4): an odd byte in front of the idle
   pass's first hot stretch.
5. **menu_bt_raw's bound in a register** (I14) and **menu_drop's x in a
   register** (I12): no register survives menu_bent / menu_trunc.

## WANTS THE OWNER

* **I1 + I2** (-5 and -5/-6 bytes on every kernel): two of the UI pass's
  flag tests as `shr byte [m], 1` - one clock more per UI pass (17.9 a
  second on an idle desktop) by `max(clocks, 4 x bytes)`, five by raw
  clocks.
* **I3** (-5 bytes): the cursor-shape step's pointer read through
  OSAPI_MOUSE's tail, ~53 clocks on a pass where the pointer moved (about
  1% of a tick pass).

## WANTS AN ABI BREAK

None.

## CROSS-FILE

* **extmod.inc `ext_e_menu` (EXTD.DRV, m-desk)**: its `mov si, ax` ("SI =
  the width") is no longer read by menu_popup, which keeps the width in AX
  (the entry's own "AX and CX kept"). -2 module bytes; update its header.
* **stikmenu.inc `stm_open` (STIKMENU.DRV, m-desk)**: `mov word
  [menu_sseg], 0` is redundant for the reason menu_drop's was (the word is
  0 between menus) - 6 module bytes, if m-desk accepts the same proof.
* **wm.inc (wm-a/wm-b)**: `wm_dg_precover`'s banner says its caller
  "reloads all four registers straight after" - ui_drag now banks AX, BX,
  CX and SI on the stack across it instead (DX it keeps: relied on).
* **mouse.inc `osapi_mouse.live` (input)**: ui_arm_trk now calls it (AL
  spent). Keep its three loads and `ret`.
* **events.inc `evq_pop` (mem)**: ui_task relies on DI being kept across
  it (it is pushed and popped today).
* **kernel.asm kmain_o (core/boot)**: menu_init is 14 bytes now (a word
  store, `mov bp`, a far `jmp`); written into kmain_o it would be 6 + 3 + 5
  there and the OVLCALL (5) and the label would go.

## READ / NOT READ

READ closely, every routine, on the kern_big listing: all of fprog.inc,
toast.inc, menu.inc and ui.inc. kern_small's arms were read where they
appear as the unassembled lines of the same listing. NOT read: the
kern_mega-only arms (`menu_reloc`'s kern_mega body, `menu_s_hibernr`,
ui_task's `.nonmi`, KDS/KES expansions), the KHP_FPG arm of fpg_finish
beyond its text, and the knob arms (KFZTRACE, MOU_DIAG, REDRAWFULL,
NOCURDISK) beyond what the listing showed.

## ROWS TO RUN (named, not run)

| rows | what they reach |
|---|---|
| `dispapp`, `dispapps`, `dispcalc`, `alertbtn`, `atmenusu`, `sheetmsep`, `sheetmmenu`, `boratypemenus`, `gorillasmenu`, `vbtmenu`, `win16megamenu`, `wdmenusu`, `tmselfsu`, `lzcomp`, `hdboot`, `uilayer`, `uilat`, `weavelat` | menu_pull/menu_drop (claim size from registers, ES-only frame, the free's arm, the first row), menu_track, menu_relayout's cell walk and the name cell, ui_dispatch's name-cell compare |
| `desksc`, `dockmark`, `fddpage`, `vesaext2`, `vesaext`, `vesamenu2`, `extdmod`, `megaext` | menu_popup's clamp (one display and EXT_MENU's arm), menu_item_xor |
| `stikmenu`, `desklayer` | the Sticky cell through menu_track |
| `thm95`, `wmchrome` | WIN95's sticky menu inside menu_drop, ui_lit / ui_arm_trk |
| `kbmadopt`, `wirefleetnomouse`, `serlease` | menu_kbnav |
| `toast`, `toastbar`, `toastfpg`, `assocwake`, `deskcalremind`, `hdhiber`, `assocstale`, `mixercga`, `mixerherc`, `mixervga`, `mixersb16`, `mixervesa`, `sndcap` | toast_show/toast_now, toast_place's byte pair, the strip in the bar, menu_bemit in line (inverted pieces, the gap cell), menu_sound |
| `dispfsx`, `deskbench`, `saver`, `vesa` | menu_draw_bar's field through fpg_bed.rows |
| `fpgop`, `fpgnotch`, `fpgcold`, `curdisk`, `dosbar`, `paintlzw`, `lzship`, `dskwstage` | fpg_stepb (a phase's report, the feed arm's re-entry), fpg_show's origin move, fpg_gbare, fpg_finish |
| `dispdrag`, `dispsize`, `paintrz`, `sizesnap`, `paintshrink`, `dualcheck`, `dispcorner`, `dispband`, `su1bpp` | ui_drag's banked rect and drag-cache word, ui_grow's shrink test |
| `deskzoom`, `dispzoom` | ui_tdbl in BX |
| `deskclose`, `dispclose`, `timerrace`, `mouwheel`, `muptest` | ui_task: the release arm, the close pass's shared unlock, the timer pass, the event loads |
| `cpup`, `tmload`, `tmsmall`, `hiber*` (one) | ui_task's restart step, ui_sys_open |
| `mega-*` twins of the above in tests/megaport.txt; `box-*` none specific | shared code on kern_mega |

`assocwake` is the one row that names `toast_now`: it wants a look that the
breakpoint still fires with the message staged. No row drives the
between-phases FEED arm of fpg_stepb except `lzship`/`paintlzw`-style loads
under an OSAPI_FS_OP with OSAPI_FS_FEED (check which).

## DEFECTS FOUND

None so far. (Noted, not defects: menu_title / `.title_bar` comments that
said "wm_top returns in BX" were stale; corrected with the edit.)
