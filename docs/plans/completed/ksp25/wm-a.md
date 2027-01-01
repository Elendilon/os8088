# ksp25 agent "wm-a": `kernel/wm.inc`, the top of the file to the comment block above `wm_clip_set`

## LANDED (by the landing agent; this section wins over what follows)

IN HAND's items 1-17 and 19-24 are committed as one batch. Proof: the unicorn
differential harness (`cases.py`, base and tip kernels' own bytes) runs to the
end - kern_big 51 cases ALL EQUAL; kern_small 48 cases equal but `wm_snap_ax`,
whose "mismatch" is the store of `W_X` lent and put back that the new arm no
longer makes (same final value). Gates: the four builds (hotpar included),
stkbalance 0, ovlchk, checkdocs.

| kernel | `.text` = resident |
|---|---:|
| kern_big / kern_emu / kern_mega | **-118** each |
| kern_small | **-128** |

**Item 18, `wm_timer`, is LANDED in a form that stores the deadline FIRST**
(the harness agent, its own commit): one `mov [bx+W_TIMER], ax` for the arm
and the cancel, its ZF deciding whether the gate goes up after it. -3, and a
parity byte behind it (the clip walks and `wm_pkgcall` follow): **`.text` -2**
on kern_big, kern_emu and kern_mega; +4 clocks an arm, +18 a cancel, beside a
far API call. Proof: `fix-harness/t_wmtimer.py`, 8,911 delays and tick counts
a kernel, the order of the three stores included; its planted break is red.

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`), RESIDENT. Branch
`ksp25-wm-a`, base `f04724c0a` (build 897). Owned: `wm.inc` lines 1 to about
5996 at the base (`wm_strseg` .. the data block `wm_dmg_x1` .. `wm_clip_rn`),
outside the `section .modu` hunk (`WM_REFIT`, m-ctrl's) and `wm_init` (a
`.boot3`/`.ovl` hunk, boot's). All of it is `.text`.

**STATE AT THE CHECKPOINT (2027-01-01): nothing is committed but this note.**
Every edit below is in the worktree, assembles on all four kernels, and is
saved as `/home/user/ksp25/handoff/wm-a-wip.patch` (`git apply` onto
`f04724c0a`). What is left is the proof run and the gate; see IN HAND.

## BASE AND TIP (assembled; `lst.sh` with kernsize's own nasm line, and `os88rdiff`)

| kernel | `.text` base | with the patch | delta | of which mine |
|---|---:|---:|---:|---:|
| kern_big | 39,923 | 39,801 | -122 | -121 (toast.inc's self-adjusting pad took the odd byte: `toast_owner_gone` 38 -> 37) |
| kern_small | 28,835 | 28,707 | -128 | -129 (`toast_owner_gone` 15 -> 16) |
| kern_mega | 45,328 | 45,208 | -120 | -121 (`toast_owner_gone` 37 -> 38) |
| kern_emu | 40,096 | (rdiff: as kern_big's routines) | -120 or -122 | -121 |

No other section moves (`.bss`, `.cold`, `.lowbss`, `.vga`, `.mega`, every
module image: 0). `KERN_SIZE` unmoved (bytes, not rungs). Hot parity
(`t_hotpar`'s list) checked from the maps on kern_big: every hot routine at
its pinned parity with no pad added.

## IN HAND (in the tree, uncommitted, in the patch file)

All assemble (big, small, mega, emu through `os88rdiff`). **Not yet done**:
`make` / `make small` / `make emu` / `make mega`, `stkbalance`, and the
unicorn differential run to the end (harness:
`/home/user/ksp25/scratch/wm-a/dt.py` + `cases.py`, base and tip kernels'
own bytes, real mode, callees stubbed and traced; it was being debugged when
the checkpoint arrived - the first group of cases ran, results not yet read).
Per routine, kern_big bytes (kern_small the same unless said):

| # | routine | change | bytes | tier | proof so far |
|---|---|---|---:|---|---|
| 1 | `wm_kind_tm` (new entry) + `wm_title_metric` | `wm_fit` and `wm_kind_bank` each did `call wm_kind_now / call wm_title_metric`: one entry that calls `wm_kind_now` and falls into `wm_title_metric`. `test bp, WC_LIVE_INSET` -> `shr bp, 1 / jnc` (`%error`-pinned to bit 0; BP is popped next) | -5 big (-3 fit, -3 bank, +3 entry, -2 shift); -2 small (no `wm_kind_bank`) | cold (create/fit) | read; both callers mine |
| 2 | `wm_nat_take_wh` | no AX bank (all three sites bank AX round it: `wm_apply_wh`, WM_REFIT's `push ax`, `ext_wants`' two callers - read); moved above `wm_pref_now` and FALLS INTO it, so `wm_apply_wh` makes one call. The two module sites (`WM_REFIT` in CTRL.DRV, `ext_wants` in EXTD.DRV) still call `wm_pref_now` after it - it then runs twice, which is idempotent (reads flags/table/kind, writes W_W/W_H, same CF) | -6 | cold | read; module sites read in `extmod.inc` 1016/1263/1415 and `WM_REFIT` |
| 3 | `wm_pref_now` | the (w, h) pair by `es lodsw / xchg ax, cx / es lodsw` (5 bytes for 7); tests in the other order, same "either zero refuses" | -2 | cold | read |
| 4 | `wm_rz_precover` / `wm_rz_swap` | `pushf`/`push di`/`pop di`/`popf` dropped (both callers read: `wm_rz_paint` straight after `kent_di`, reads no flag and no DI; `ui_drag` through `wm_dg_precover` reads neither again); `wm_rz_swap`'s body moved to be its tail (second swap falls in: no `call`, no `ret`) | -8 | cold (per geometry change) | read (`ui.inc` 1789-2060 for DI) |
| 5 | `wm_bank4` / `wm_cpy4` | `wm_bank4` pushes SI and jumps into `wm_cpy4` past its own `push si`; four `movsw` for `mov cx, 4 / rep movsw` and no CX bank | -6 | warm (`wm_clip_split` calls `wm_cpy4`): 36 clocks FASTER | read |
| 6 | `wm_dock_snap` | no DX: half the strip as `2*rows+1 >= thk` (`sub/shl/add 3/cmp [dock_thk]`), the y in CX | -4 | cold | arithmetic shown in the source; needs the harness (rows < 32,766) |
| 7 | `wm_min_ax` | cap stays in AX, minimum read through `[bx+si]` (SI = W_MINW or +2): no CX bank | -5 | cold | read; flags differ (no caller reads them: `wm_min_axd` `or ax, ax`, `wm_min_floor` `cmp`, EXK sites cannot) |
| 8 | `wm_min_floor` | DX (the height cap) not restored: `wm_fit` reads it no more, `wm_resize_nb` reloads | -2 | cold | read (its only two callers) |
| 9 | `wm_resize_nb` | position clamps straight off the record (`sub cx, [bx+W_W]`, `sub di, [bx+W_H]`) -8; the pure-shrink predicate as four `cmpsw` with ES = DS (`push es / push ds / pop es`, SI/DI free) -14 | -22 | cold (per resize) | read; wants the harness |
| 10 | `wm_lk_go` | which `call bp` ran is wm_lk's answer: no AL, no `push ax/pop ax/or al, al/jz`. Flags out kept on both paths (`xor ax, ax` on "ours" = the old `or al, al` of 0; gfx_unlock's on "took") | -4 | warm (show/hide/front/resize doors): ~25-45 clocks faster | read (`gfx_unlock` always rewrites the flags; no body reads AL: `dkd_show` read) |
| 11 | `wm_raise` | `jbe .nocov` off the standing `cmp al, 1` (-2); exit `cmp al, 1 / jb / je` (-2); `mov bx, di` gone - every callee between preserves BX (-2). REDRAWFULL arms kept | -6 | warm (per raise), fewer instructions | read all nine callees' headers/prologues |
| 12 | `wm_front_b` | `sbb al, al / and al, 2` for `mov al, 0 / jnc / mov al, 2` | -2 | warm | read |
| 13 | `wm_fullscreen` | banks AX, BX, BP, DI at entry (wm_front_b's four) and leaves by `jmp short wm_front_b.out` | -3 | cold; +2 push/pop pairs on the no-op paths | read |
| 14 | `wm_snap_ax` | candidate stays in AX across `wm_zoom_xmax` (no bank of it), record lent by `xchg cx, [bx+W_X]`; kern_small lends nothing (its `wm_zoom_xmax` reads no record) | -3 big, -11 small | cold/warm (drag release) | read; wants the harness |
| 15 | `wm_zoom_xmax` (kern_small arm) | `mov dx, [vid_pw] / sub dx, cx / jns / xor dx, dx`, no AX | 0 big, -6 small | cold | read |
| 16 | `wm_snap_w` | inner `push cx`/`pop cx` (CX is a dead copy), right edge computed after the limit (one `push ax`/`pop ax` pair gone); `mov ax, cx` for a push/pop round `wm_flush_ck` (0 bytes, faster) | -4 | cold/warm | read; wants the harness |
| 17 | `wm_flush` + `wm_flush_ck` | one body: `wm_flush` takes `kent_di` itself and loads DI/DX from the record; `wm_flush_ck` is a 3-instruction head joining at `.ck`. Test is `x == x0` and `w >= wd` (was `x + w >= x0 + wd`: identical unless `x0 + w` wraps 65,535 - x0 is 0 on one display) | -7 (19+26 -> 29+9) | HOT-ish: `wm_flush` is under every `wm_bord`/`wm_content`: ~90-107 clocks FASTER; `wm_flush_ck` +9 (cold) | read; wants the harness |
| 18 | `wm_timer` (kern_big) | arm path stores `[wm_tarm]`/`[ui_post]` as immediates and shares the cancel's store/pop/ret | -3 | warm (a timer arm): +8 clocks an arm | read |
| 19 | `wm_display` | one-display arm is `mov si, MBAR_H / clc / jmp osapi_video` on kern_big too (its DH = `[vid_planes]` = what `.bpp` computes from the kind; see REFUSED/risks), falls through the gate; kern_small's dead `ret` after its `jmp` | -2 big, -1 small | warm (packages' layout paths): ~60 clocks faster on one display | `vid_depth_set` read: planes = f(kind) for all six kinds |
| 20 | `wm_dmg_wins` `.mbelow` | inner walk DOWN from our slot in DI (`mov di, bp / dec di / js`), no `wm_dmg_j` word, no `push dx/pop dx`, no `cmc`, falls into `.mset`; brings `jae .draw` (was a 5-byte relaxed jump, taken-jb every window) and `jmp .mark` back to short | -21 code, -2 data (`wm_dmg_j` deleted; grep of kernel/ apps/ drivers/ tests/ tools/ kerndos/ boot/: no other reference) | **HOT (damage pass)**: strictly faster - ~33 clocks per inner iteration, ~12 per window (the relaxed `jae`) | read; order-independence argued in the source; WANTS the harness run (`wm_dmg_wins` case: random windows, masks and draw trace compared) |
| 21 | `wm_ovl` | `dec bp` for `sub bp, 1` | -2 | hot-ish, faster | trivial |
| 22 | `wm_obscured` (kern_small arm) | `SKIPAL1` over the `clc` for `jmp .out` | 0 big, -1 small | warm, faster | read (AL restored by kret_di) |
| 23 | `wm_geom` | `call wm_flush / jc / dec cx / dec cx` for the `wm_bord` pair with AX banked (NOFLUSHR keeps the old arm) | -2 | warm (an API painters call), faster | read |
| 24 | `wm_dmg_bands` (kern_big arm) | DI as the clamp scratch, no `push ax/pop ax` | 0 | HOT (damage pass): ~19 clocks faster | read (`vid_ctx_rect` already clobbers DI) |

If a shutdown comes first: apply the patch, run
`python3 /home/user/ksp25/scratch/wm-a/cases.py big` (and `small`; it needs
`lst.sh big|small <tree> <prefix>` listings `b-*` of the base and `n-*` of the
tip in that scratch directory), then the four builds. Items 6, 9, 14, 16, 17
and 20 are the ones whose proof rests most on that run; the rest are
caller-reading proofs recorded in the source comments.

## IDEAS (priced or noticed, NOT built) - est. unless said

1. **`wm_show_b`'s first-show test** (`test byte [bx], WF_SIZABLE / jz` +
   `WM_CHROMELESS bx / jnz`) as `mov al, [bx] / and al, WF_SIZABLE|WF_FULL /
   cmp al, WF_SIZABLE / jne` (AX is banked there; WF_DESK cannot be set - the
   `jnz wm_show_dk` above took those): est. -3 big, -2 small. BLOCKED by
   `tests/unit/t_chromesites.py`: the site is registered CHROMELESS and must
   use the macro; changing it means editing that registry (a shared file).
2. **`wm_raise`'s AL bank** (`push ax` at `.listed` / `pop ax` after
   `wm_dock_under`): every callee between documents "all registers
   preserved" (wm_cov_rect, menu_activate, wm_draw_title(_b, and WIN95's
   wn_title), wm_grow_erase, wm_su_take, wm_lift, menu_draw_bar,
   wm_dock_under - prologues read). est. -2. NOT taken because four of those
   are other agents' and a C2 cut of one of THEIR AX banks (legal against the
   base, where this bank stands) would break it silently at the merge. Second
   wave: take it if all eight still preserve AX at the merged tip.
3. **`wm_raise`'s first `and word [wm_dmg_mine], 0`** (5 bytes): the word is
   0 outside an arm..clear span, so the clear is dead unless a NESTED raise
   (a W_PAINT under `wm_dock_under` calling OSAPI_WM_SHOW) arrives with it
   armed - then dropping it changes which window the outer dock pass skips.
   Not byte-identical in that nested case; WANTS THE OWNER if anyone wants it.
4. **`wm_fit`'s WF_KEEPH block** (`pop di / mov di, dx / push di / sub di, si
   / dec di / cmp / jle`, 12 bytes): a loop-back form was tried on paper and
   needs DX swapped for the later `sub dx, si`; no shape found under 12.
5. **`wm_dmg_wins` `.draw`: hoist `call wm_idx2ptr / test visible / jz`**
   (8 bytes, written in both arms): `mov dx, bx / and dx, [wm_dmg_mask] / jnz
   .dvis / test [wm_dmg_shad], bx / jz .dnext / .dvis: <the three> / or dx,
   dx / jnz .dfull` est. -2, but +~21 clocks per window DRAWN on the damage
   pass: not cycle-neutral, so not taken (would be WANTS THE OWNER: -2 bytes
   for 21 clocks a drawn window).
6. **`wm_dmg_wins` `mov byte [wm_dmg_cullq], 1 / ... 0`** as `inc`/`dec`
   (est. -2): +1 clock each on the 8088 and a nested pass would leave 2 where
   1 stood. Refused; listed so nobody re-prices it.
7. **`wm_paint_dmg` `mov byte [wm_dmg_fs], 1`** as `inc byte` (just zeroed):
   est. -1, +1 clock on the fullscreen arm of the damage pass. Not taken
   (strict speed rule on the damage path).
8. **`wm_geom`'s tail** `test / jz .hidden / ret / .hidden: stc / ret` as
   `test / jnz .r / stc / .r: ret`: est. -1, +12 clocks on the VISIBLE
   (common) path of an API painters call. Not taken.
9. **`wm_dmg_wins` `.mset` speed lead (costs bytes)**: `call wm_dmg_bit`
   runs `wm_ptr2idx`'s `div` (~150 clocks) for an index `[ds:bp+wm_zord]`
   already names: `mov cl, [ds:bp+wm_zord] / mov ax, 1 / shl ax, cl` is +7
   bytes and ~-200 clocks per marked window. A speed item for the owner, not
   a size one.
10. **`wm_flush` through `kent_di`** is still ~300 clocks under every
    `OSAPI_WM_CONTENT`; a frame-less inline (`push ax/cx/dx`, test, pops)
    is bigger by est. +6 and ~-120 clocks a call. Speed item, not taken.
11. **`wm_display`'s two-display `.bpp` ladder** (25 bytes resident): if
    EXTD.DRV's `EXT_DISPLAY` answered DH and the span CF itself, resident
    `wm_display` would be `cmp / ja / mov / clc / jmp` + `EXTCALL / ret`,
    est. -24 resident for est. +20 in the module. CROSS-FILE (m-desk).
12. **`wm_pref_now`: `mov di, bx / call wm_strseg`** could be `les`-free
    only if kernel windows never publish a preference; not checked.
13. **`wm_dmg_union`'s four `cmp reg, [si+n] / jne`** (19 bytes): no shape
    found without ES or a second helper.
14. **`wm_fs_drop`'s `push si / push di / mov si, wm_fs_save / lea di,
    [bx+W_X] / call wm_cpy4 / pop di / pop si`** (13): `wm_cpy4` itself keeps
    SI and DI, so the outer pair is needed only for the two loads; an
    "unbank4" entry (`wm_cpy4` with SI/DI swapped) est. -2 if a second site
    appears (extmod.inc 362 loads the same pair).
15. **`wm_zoom`'s `or cx, cx / jz .out`** where `jcxz` fits today (est. -2):
    the source refuses it on purpose (build broke once when the routine grew).
16. **`wm_create`'s `clc`**: `wm_ptr2idx` leaves CF = 1 (its `cmp al,
    MAX_WIN`), so the `clc` is live; `add byte [wm_zn], 1` would clear it at
    the same size. 0.
17. **The doors** (`osapi_wm_resize`, `wm_hide`, `wm_front`, `wm_show`: `push
    ax / mov ax, body / jmp short`): table and call-then-`dw` forms priced,
    all larger. At floor.
18. **`wm_hit` / `wm_hit_ttl_b` answer tails**: skip-chain forms are the same
    size; `wm_hit`'s `mov bp, sp / mov [bp], al / pop ax` has no shorter form
    found. At floor (and warm: per pointer move).
19. **`wm_obscured`'s scan as a `loop`**: +1. No.
20. **`wm_snap_win`** could test `wm_snap_want` once for both snaps: +5
    bytes, speed only.
21. **`wm_dock_under` on `kent_di`** (est. -3): KENT on the raise/damage
    path - the owner's standing decline.
22. **`wm_wins`-walking loops** (`wm_create`, `wm_destroy_seg`): at floor.

## REFUSED

* `wm_dmg_bands` `.done`'s four loads as `mov si / lodsw ...` (-3): +23
  clocks per damage pass (hot).
* `wm_title_metric` inlined into `wm_fit` on kern_small (one caller there):
  needs its own `%ifdef` twin of the body for est. -4; the shared entry is 0
  on kern_small and was kept simple.
* `wm_dmg_bands` display index in DI to drop the two `push si/pop si` pairs
  (-4): `vid_ctx_rect` writes DI.
* `wm_snap_w`'s floor test without `push dx/pop dx` (candidate in CX): equal
  bytes.
* `wm_resize_nb`'s height clamp in memory instead of through the stack: equal
  bytes.
* `wm_ovl`'s four release pops as `mov sp, bp`: equal bytes.
* `wm_strseg` through a register: +2.
* `wm_fs_setrect`, `wm_disp_of`, `wm_snap_win`, `wm_zoom_xmax`(big),
  `wm_wake`, `wm_ask_size`, `wm_close_req`: their register banks are read by a
  caller (WM_REFIT, `wm_flag`, `ui_grow` ...) - each checked, none dead.
* `wm_dmg_stale` with the five pushes ahead of the first `gfx_rect_hit` (-5):
  slower on the no-overlap path (hot).
* `wm_zoom_xmax` at its call (C1): two callers.

## READ / NOT READ

READ closely, every routine, lines 1-5996 at the base: `wm_strseg`,
`wm_hnd`, `wm_pkgcall` (hot: left alone), `wm_box`, `wm_fit`, `wm_disp_of`,
`wm_zoom_xmax`, `wm_fs_setrect`, `wm_dmg_bands` (both arms), `wm_rz_bank` /
`wm_nat_bank`, `wm_nat_take_wh`, `wm_dock_snap`, `wm_create`, `wm_min_ax` /
`_axd` / `_floor`, `wm_usr_mark`, `wm_kind_now`, `wm_title_metric`,
`wm_pref_now`, `wm_kind_bank`, `wm_display`, `osapi_wm_dorigin`, `wm_prefer`,
`wm_minsize`, `wm_apply_wh`, `wm_timer`, `wm_ask_close`, `wm_close_req`,
`wm_wake` / `_disp` / `_call`, `wm_ask_size`, `wm_resize(_nb)`, `wm_rz_swap`,
`wm_dg_precover` / `wm_rz_precover`, `wm_bank4` / `wm_cpy4`, `wm_rz_paint`,
`wm_zoom`, `wm_destroy`, `wm_destroy_seg`, the four doors and `wm_lk_go`,
`wm_show_b`, `wm_fs_vis`, `wm_raise`, `wm_dock_clear` (both arms),
`wm_hide_b`, `wm_fs_drop`, `wm_snap_win` / `_want` / `_ax` / `_w`,
`wm_flush` / `_ck`, `wm_bord`, `wm_disp_xw`, `wm_fullscreen`, `wm_front_b`,
`wm_lift`, `wm_zcut`, `wm_cursor`, `wm_top(_dbp)`, `wm_hit`, `wm_hit_ttl_b`,
`wm_win_rect` / `wm_frame_rect` / `wm_frame_left`, `wm_dmg_hit` /
`_vacate` / `_bit` / `_shadowed` / `_stale`, `wm_runion`, `wm_rect_empty`,
`wm_rgrow`, `wm_dmg_union`, `wm_paint_all`, `wm_paint_dmg`, `wm_dmg_wins`,
`wm_dock_under`, `wm_content`, `wm_geom`, `wm_win_over`, `wm_ovl`,
`wm_obscured`, and the data block.

NOT READ (not mine, or only as callees): `WM_REFIT` / `WM_SZNOTE` (macros,
expanded in `.modu`: read for the callers' registers only), `wm_init`
(boot's), everything from `wm_clip_set` down (wm-b's), `mega_pcallw`
(kern_mega's arm of `wm_pkgcall`: read, nothing found).

A relaxed-jump census of my range at the base (listing scan for `7x 03 E9`
and short-reachable `E9`): one relaxed jump, `wm_dmg_wins`' `jae .draw`,
which item 20 brings back to short on all four kernels; every `E9` left is a
real long jump (the `kret_*` ladder, tail calls).

## WANTS THE OWNER

None taken. Candidates only if the owner wants them: IDEAS 3 (-5, a nested
raise draws one window in a different order), 5 (-2 for +21 clocks per drawn
window), 7 and 8 (-1 each for +1 / +12 clocks on a paint path).

## WANTS AN ABI BREAK

None.

## CROSS-FILE

* **`kernel/wm.inc` `WM_REFIT` (m-ctrl, `.modu`)**: after IN HAND 2,
  `%2 wm_nat_take_wh` already runs `wm_pref_now`; the `.pref:` arm's
  `%2 wm_pref_now` is needed only on the `je .pref` (nothing banked) path.
  Restructure to one hop when the bank is present: est. -5 in CTRL.DRV.
* **`kernel/extmod.inc` `ext_wants` (m-desk, EXTD.DRV)**: `EXK
  wm_nat_take_wh / EXK wm_pref_now / ret` can lose the second EXK (-5), and
  then its two callers can `EXK wm_nat_take_wh` directly (est. -4 more).
* **EXTD.DRV `EXT_DISPLAY`** answering DH and the span CF: IDEAS 11,
  est. -24 resident.
* **wm-b's `wm_clip_set`, `wm_bar_span`, `wm_title_band`**: each asks
  `wm_bord` and uses the 0/1 twice; where the two uses are `sub reg, ax`
  the `call wm_flush / jc / dec / dec` form (IN HAND 23) is -2 a site and
  faster, with no AX to bank.
* **`toast.inc` `toast_owner_gone`** holds a self-adjusting pad (its size
  moved 38 -> 37 / 15 -> 16 / 37 -> 38 under my odd deltas): whoever owns
  parity at the merge should know it absorbs one byte.
* **`wm_snap_want` inline in `wm_flush`** (`test byte [bx], WF_NOSNAP|WF_FULL
  / jnz`, the same 5 bytes as the call and ~45 clocks faster on every
  `wm_flush`): blocked only by `t_chromesites`' registry (a new WF_FULL site).

## ROWS TO RUN (named, none run)

`deskbench`, `dmgcull`, `paintcull`, `deskwhole`, `zonedmg`, `tmdmg`,
`tmrepair`, `deskclip`, `deskflash`, `wmchrome`, `chromesites` (the damage
pass: item 20, 21, 24); `dispdrag`, `dispsize`, `dispzoom`, `deskzoom`,
`zoomsave`, `paintrz`, `sizesnap`, `dispfit`, `dispseam`, `dispstrad`,
`extdmod`, `dualcheck` (items 2, 4, 6-9, 14-17); `dispfsx`, `dispfsxcga`,
`dispfsxherc`, `fsxclip`, `win1bpp` (13); `dispclose`, `deskclose`,
`dispapp`, `dispapps`, `gfxlk` (10-12); `disptitle`, `deskhover`,
`wmchrome` (1, 23); `tmsmall`, `desksmall`, `deskclipsmall`, `smallboot`,
`smalllaunch`, `small128` (kern_small's arms: 14, 15, 19, 22); kern_mega:
`megaext`, `mega-bigsave`, and the `mega-*` twins of the above in
`tests/megaport.txt`; a timer package row for item 18 (`grep -n OSAPI_WM_TIMER
tests/suite.py`).

## DEFECTS FOUND

* **`wm_pref_now`'s header contradicts its code** (not fixed: which side is
  right is the owner's): the header says "a pair with one zero in it is a
  pair, not a half-answer: both are written"; the code has refused a pair
  with EITHER word zero since it was written (#103), and SPEC.md 11.100.1
  speaks only of `(0, 0)`. No shipped table was checked for a half-zero pair.
* `wm_display`'s kern_small arm ended in a `ret` its `jmp osapi_video` could
  never reach (a dead byte; removed by IN HAND 19).
