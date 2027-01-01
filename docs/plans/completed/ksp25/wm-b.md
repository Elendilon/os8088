# ksp25 / wm-b: `kernel/wm.inc` from `wm_clip_set` to the end, and `kernel/spinner.inc`

## LANDED (by the landing agent; this section wins over what follows)

Everything in TAKEN is committed as one batch; nothing was deferred. Each hunk
was re-read against the callers named. Gates: `make` (fast tier, hotpar), `make
small`, `make emu`, `make mega`, stkbalance 0 unbalanced, ovlchk, checkdocs.

| kernel | `.text` | `.bss` | `.cold` | resident | `.boot2` | CTRL.DRV image / file |
|---|---:|---:|---:|---:|---:|---:|
| kern_big | -196 | -2 | -4 | **-202** | -45 | -45 / -53 |
| kern_small | -180 | 0 | 0 | **-180** | -45 | -45 / -46 |
| kern_emu | -196 | -2 | -4 | **-202** | -45 | -45 / -48 |
| kern_mega | -194 | -2 | -4 | **-200** | -45 | -43 / -46 |

megaseg's overhead reads 3,389 of the 3,392 allowed (3,387 at the base).

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`). Branch
`ksp25-wm-b`, base `f04724c0a`. Owner of `wm.inc` from the comment block above
`wm_clip_set` to the end of the file (outside `section .modu`) and of
`spinner.inc`. Figures are ASSEMBLED (`tools/os88rdiff.py kernel f04724c0a .`
per kernel, `/home/user/ksp25/bin/secs.py`), never estimated, except where a
line says est.

**THIS IS THE CHECKPOINT NOTE** (the coordinator's CHECKPOINT.md). Everything
under TAKEN is in the tree as ONE uncommitted batch at the moment this note
is committed; a copy of it is `/home/user/ksp25/handoff/wm-b-wip.patch`
(`git apply` on `f04724c0a`). It assembles on all four kernels, stkbalance is
0 unbalanced paths at the tip, the spinner's harness is green, and the four
gate builds were running when this was written. The note is updated when the
batch is committed.

## BASE AND TIP

Assembled by `os88rdiff` with the whole batch in the tree (the gate's own
`secs.py` table replaces this when the batch is committed):

| kernel | `.text` | `.cold` | `.bss` | other |
|---|---:|---:|---:|---|
| kern_big | about **-196** | **-4** | **-2** | `.boot2` -45 (the splash's spinner), CTRL.DRV `.modu` -45 unpacked |
| kern_emu | as kern_big | | | |
| kern_mega | about **-192** | **-4** | **-2** | as kern_big |
| kern_small | about **-170** | 0 | 0 | `.boot2` -45, CTRL.DRV's copy -45 |

(Last whole-tree reading before two 2-byte items: kern_big `.text` 39,923 ->
39,731, `.cold` 37,461 -> 37,457, `.bss` 5,017 -> 5,015; kern_small `.text`
28,835 -> 28,685 before the `wm_su_try` tail, the piece counter and the two
late items; kern_mega `.text` 45,328 -> 45,166 at the same point.)

## TAKEN (in the tree, one batch; bytes are kern_big / kern_small, mega = big unless said)

Every item is byte-identical behaviour. "S3" is the raise cache's restore
path, where only cycle-neutral-or-faster changes were taken.

### The clip region and its walks

| # | routine | change | bytes | speed | proof |
|---|---|---|---:|---|---|
| 1 | `wm_zabove` | the find loop as `inc si / cmp [si-1], al / loopne`, one exit: the found arm's `inc si / dec cx / clc / ret` and second `ret` gone | -3 / -3 | 41 clocks an entry walked against 43 (fetch-floor count), exit the same | every caller read (`wm_lift`'s, `wm_obscured`, `wm_clip_occw`, `wm_cov_rect`): each reads CF, SI, CX, AL only; found/not-found/empty give the same four |
| 2 | `wm_clip_subg` (`wm_clip_sub`/`subf`) | banks CX and SI only: AX, BX, DX spent. The four occlusion walks now "clobber DX and flags" | -6 / -6 | six stack operations (~80 clocks) off every occluder of every region build | callers of the subtracts: `wm_occl_go` (reloads AL/BX per window, pops its own AX/BX) and kern_small's `wm_clip_rect`; callers of the WALKS read for DX: `wm_clip_set`, `wm_covered`, `wm_dmg_gray` (reloads from `wm_db_b`; `desk_zones_r_x`, `wm_dmg_rebands`, `desk_dmg_zones_x` take no register), `wm_zone_r`, `wm_title_set` (rewritten, item 9), `wm_chrome_clip`, `wm_su_try.occl`, `wm_dmg_stale`'s KHP_DMGSTALE arm (wm-a's, wm.inc ~5047: leaves by `kret_si`) |
| 3 | `wm_clip_subl` (kern_big) | its AX bank gone (the walk's to spend) | -2 / - | two stack ops | one caller, `wm_occl_go` through DI |
| 4 | `wm_clip_subr` | `jnc .rect` with `.keep` below the exit, for `jc .out / jmp short .rect` | -2 / -2 | a jump less after a split; `.keep` unchanged | reading: CF = 1 falls into `.out` with it; `jae .out` arrives CF = 0. Its AX bank STAYS: `desk_zones_r_x` (AL = the zone) and `dkx_hole_sub` need AX |
| 5 | `wm_clip_split` | the last rect's address built in SI where `wm_cpy4` wants it | -2 / -2 | two moves less | BX is reloaded before it is read |
| 6 | `wm_clip_add` | `cmp / cmc / jc .pop`: one `pop di / ret` for both answers | -1 / -1 | neutral (a `cmc` for a `clc`) | CF traced: INC writes none, the three `shl` shift out 0 (index < 16), the `add` does not carry |
| 7 | `wm_clip_test` | the pushf/popf round `xchg ax, cx / xchg bx, dx` gone: XCHG writes no flag | -2 / -2 | ~26 clocks off every culled cell | the instruction set |
| 8 | `wm_clip_walk` | `stc / SKIPCY1 / .in: clc` for `stc / jmp short .out / .in: clc` | -1 / -1 | faster on a refusal | CF = 1 proved by the `stc` above the skip |
| 9 | `wm_ttl_rect`, `wm_title_set`, `wm_draw_win`'s title veto | `wm_ttl_rect` answers in `wm_clip_seed`'s order (AX/CX = x1/x2, DX/SI = y1/y2) and KEEPS BX. `wm_title_set` seeds straight from it and rebuilds the test's rect with `mov bx, [di+W_Y] / mov dx, si` after the walk - it called `wm_ttl_rect` three times | -7 / -7 | two calls of a 19-byte routine less per caption change | both callers read; the walk keeps AX, CX, SI (its pushes); MOV writes no flag so `jc .dmg` still reads the walk; `.paint` arrives with AX..DX = the strip on both paths |
| 10 | kern_small `wm_clip_rect` | walks in SI (item 2 spends BX): +2; its `clc` after `cmp word [m], 0` and its `stc` after `jc` were dead: -2 | - / 0 | neutral | a compare against 0 never borrows; `wm_clip_clear` writes no flag |

### Title, chrome, band, damage

| # | routine | change | bytes | proof |
|---|---|---|---:|---|
| 11 | `wm_draw_title(_b)` | interior's y2 as `mov si, [di+W_TITLEH] / lea dx, [bx+si-3]` (SI banked, free until `.title`); the collapse bar's row as `lea dx, [bx+5]` | -4 / -4 | same arithmetic; no flag read after either |
| 12 | `wm_chrome_rect_x` (`.cold`, kern_big) | `WM_TITLE_Y bx, si, 5 / lea dx, [bx+8]` | -3 `.cold` | BX = base+5, DX = base+13 as before |
| 13 | `wm_chrome_relit_x` (`.cold`, kern_big) | one `retf` for `.out` and `.clear` | -1 `.cold` | layout only |
| 14 | `wm_band` | `cbw / xchg ax, si / cmp cl, [bx+si+W_SUEXT]` | -2 / (kern_small refuses the cell) | AX and SI are `kent_di`'s |
| 15 | `wm_damage` | WF_OWNBG-without-WF_FULL as `mov si, [di] / and si, 48h / sub si, 40h / jnz .whole` (leaves SI = 0, which the `xor si, si` made); the named-rect arm keeps SI = `wm_su_sx1` (non-zero) and falls into `.nosub`'s test - its bank, `clc` and jump gone | -7 / -7 | `gfx_rect_isect` keeps SI; `or si, si` gives CF = 0 and NZ for both the band and the named rect |

### The raise cache (SPEC.md 11.96)

| # | routine | change | bytes | speed | proof |
|---|---|---|---:|---|---|
| 16 | `wm_su_try` | **the second `wm_su_ck` is gone**: the claim is stored to `[wm_su_cseg]` while AX holds it (and the dead `mov es, ax`) | -7 / -7 | a whole `wm_su_flay` + header compare (~1,000 clocks) off every restore | nothing between the two checks writes anything `wm_su_ck` reads: `rect_get` loads; `wm_su_vset` writes `wm_su_v*` only, and EXTD.DRV's `ext_frame` `.clip` arm was read (reads display contexts only) |
| 17 | `wm_su_try`, `wm_su_piece`, `wm_su_srect`, `wm_su_sub` | **the caller's rect is never overwritten.** A piece goes into `wm_su_bx1..by2` (the words that were its bank) and `wm_su_piece` hands `wm_su_srect` a pointer (SI) to whichever rect the walk is on; the 8-move bank before the walk and the 8-move restore after it are gone. `wm_su_sub` has its own `mov word [wm_su_son], 1 / ret` again (+4; pass 24 shared `wm_su_piece`'s, which is gone: a piece is only cut from a rect already named) | -48 try, -4 piece, -3 srect, +4 sub | 16 load/store pairs off a reduced restore, 8 off every other | readers of `wm_su_s*` and `wm_su_b*` grepped in `kernel/ tests/ tools/`: only `wm_damage`, `wm_su_sub`, `.occl` and these; `wm_damage` reads `wm_su_s*` after the restore, where it is what it was armed as - the state the old code restored to |
| 18 | `wm_su_try` | piece counter in DI (the window is done with at `.occl`; `kret_di` restores), `[wm_su_pi]` (a `.text` word) gone | -13 / -13 | faster | `wm_su_band`, `wm_su_piece`, `wm_su_srect` (`gfx_sub_arm` is `kent_bp`), `wm_su_edge`, `wm_su_arm`, `gfx_restore` each keep DI (headers and bodies read) |
| 19 | `wm_su_try` tail | the three one-shots (`wm_su_pn`, `wm_clip_n`, `wm_su_von`) spent on the HIT arm only, before the answer, as plain stores off one `xor ax, ax` (which IS CF = 0); the pushf/popf, the `cmp`, the branch, `.no`'s `stc` and the `SKIPF1` gone; refusals leave by `wm_su_tno` -> `.out` with the CF = 1 their own `jc` brought | -14 / -14 | faster both ways | every refusal is above `.occl` and above `wm_su_vset`'s arm, so a miss has `wm_su_pn` = 0 (last exit), the caller's region untouched and `wm_su_von` unarmed (its only armers are `wm_su_vset` here and in `wm_dc_take`, which disarms at once). Past `.occl` `[wm_su_pn]` = `[wm_clip_n]` (it writes both; nothing in the walk writes either), so the unconditional clear is the old guarded one |
| 20 | `wm_su_try.occl` | overflow disarms by `call wm_clip_clear`, count read after | -2 / -2 | a call dearer on an overflow only | reading |
| 21 | `wm_su_srect` | no named rect and no display clip: `ret` at once (AX..DX hold the band, CF = 0 from the equal compare) - it went round `.whole` for a second `rect_get` | -1 / -1 | ~110 clocks off every band of an unreduced restore | reading |
| 22 | `wm_su_vset` | both origins' signs as `mov si, ax / or si, bx / js` | -2 / -2 | a branch less | SI is loaded next |
| 23 | `wm_su_rect` | `dec dx / dec dx` for `sub dx, 2` | -1 / -1 | faster (fetch) | no caller reads a flag (five read) |
| 24 | `wm_su_flay.clamp2` | the second `mov ah, 0` gone: AX is the first band clamped, at most 255 | -2 / -2 | faster | min(ext, BX) with ext <= 255 either way the clamp goes |
| 25 | `wm_su_take` | sizing's `[wm_su_cseg]` = 0 from `wm_su_b0`'s AX = 0 (now its documented output) | -2 / -2 | neutral | `wm_su_b0` body |
| 26 | `wm_su_bget` | `cmp word [di+W_SUEXT], 0 / jne / cmp word [di+W_SUEXT+2], 1` - no register, no bank | -3 / -3 | faster | both callers read CF alone |
| 27 | `wm_su_slot` | `xchg ax, bx / lea si, [bx+wm_su_segs] / add si, bx / add bx, MEM_P_WSAVE` | -2 / -2 | faster | AX is banked round it |
| 28 | `wm_su_ck` | dead DX bank gone | -2 / -2 | two stack ops a check | nothing in it writes DX (slot, `wm_dc_ok`, `wm_su_flay`, `repe cmpsw`) |
| 29 | `wm_su_drop`, `wm_su_stale` | `wm_su_drop` no longer banks the flags or AX (`wm_su_slot` keeps AX, `mem_free` clobbers nothing); `wm_su_stale` (far, files.inc's) banks its flags round the call | -4 / -4 | ~80 clocks off every `wm_clip_set` that drops | all eleven callers read for a flag carried across it: none but `wm_su_stale`; `wm_flag` and `wm_su_drop_all` bank their own |
| 30 | `wm_dc_take` | the record's swap as two `xchg reg, [di+W_X/Y]`; `.drop`'s store from AX = 0 | -6 / -6 | once a drag | reading |
| 31 | `wm_su_edge` | kern_big: `mul word [WM_SU_PW]` (CX untouched); both: the second `mov cl, 3` was redundant (nothing between writes CX) | -4 / -2 | faster | listing read on both kernels |
| 32 | `wm_su_merge` | the row as `es lodsb / xor al, [es:di] / and al, dl / xor [es:di], al` with DL = NOT keep | -8 / -8 | 86 clocks a row against 99 | buf ^ ((buf ^ scr) & ~keep) = (buf & keep) | (scr & ~keep) bit for bit; DF = 0 (the path uses `rep movsw`/`repe cmpsw`); `wm_su_edge` reloads SI, DI, DL before its second call |
| 33 | `wm_su_precover` | `call wm_top_bpd` for `call wm_top / mov bp, bx` | -2 / -2 | +2 clocks per window APPEARING | BX is overwritten by the scan |

### Drawing a window, the grow box, the zoom outline

| # | routine | change | bytes | speed | proof |
|---|---|---|---:|---|---|
| 34 | `wm_draw_win` | a FULLSCREEN window's white fill is `.content`'s own (entered past its WF_OWNBG test at `.wfill`): `jnz .wfill` for `jz .chrome / mov pen / call gfx_fill / jmp .paint` | -10 / -10 (kern_mega -8: both jcc's are out of short reach there) | every WINDOWED draw: 12 clocks faster (a not-taken jump for a taken one). A fullscreen draw: +~350 clocks (`wm_su_rect`) before a fill of the whole screen (>= 160,000 clocks on CGA): 0.2% | `wm_su_rect`'s chromeless arm is `wm_win_rect` = `wm_frame_rect` with no shadow = x..x+w-1, y..y+h-1, the rect the deleted arm filled |
| 35 | `wm_grow_paint` | each square cut from the one before (`dec cx / dec dx`, `sub cx, 3 / sub dx, 3`) | -8 / -8 | faster | `.box` and `gfx_frame` keep AX..DX |
| 36 | `wm_grow_rect` | far edges once in BX, three `lea`s | -2 / -2 | faster | same four outputs. **`tests/boratype_target.py` parsed its source** (`sub ax, N`, `add cx, N`): its two regexes are taught the `lea`s in this batch; checked on the host that old and new both give offset 8 and that the new regex does not match the old body |
| 37 | `wm_anim` (kern_big) | frame counter in DI, divisor in BX; `[wm_an_i]` (`.bss`) and `wm_an_n` (`.text`) gone | -13 `.text` -2 `.bss` | faster | `sch_pit_now` writes AX/DX, `rect_get` AX..DX, `task_yield` and the outline keep every register; both words grepped across the tree |

### Boot-once and module bytes: `spinner.inc` (NOT resident)

The macro is expanded in `.boot2` (splash.inc, the boot agent's section) and
in `.modu` (shutdown.inc, CTRL.DRV: m-ctrl's). One edit shrinks both copies by
**45 bytes** (394 -> 349 in the harness): `spl_rowmk` walks in registers (DI =
the digit's x, BP = the bars shifted out; -28), `spl_xform` drops its CX bank
and `xor ah, ah` (-4), `spl_span` (-7: `mov ax, 0FFFFh` once, `not cl / and`,
one-byte arm folded into `.last`), `spl_prow`/`spl_putplain` (-3), `push cs /
pop ds` (-2), `xchg` (-1). **Proof**: a unicorn harness
(`/home/user/ksp25/scratch/wm-b/spin/`) runs `spl_spin` old against new, both
arms (`.boot2` and module), 64 ticks x 4 layouts x 3 adapters' row walks =
1,536 cases: VRAM, both row buffers, `spl_cos`, SP and DS identical; a planted
break (`add di, 27`) differs in 4 of 4. `tests/cswrites.txt`'s counts for the
file are unchanged (two pairs, the same stores). **Still to check at the
gate**: CTRL.DRV's PACKED size on each kernel (`mods.py`); if it packs larger,
this item is backed out (the brief's rule).

## IN HAND (not committed when this note was first committed)

The whole of TAKEN above, as one batch: `kernel/wm.inc`, `kernel/spinner.inc`,
`tests/boratype_target.py`. Saved as `/home/user/ksp25/handoff/wm-b-wip.patch`.
State: assembles on big/small/mega (rdiff); `tools/stkbalance.py kernel/*.inc
kernel/kernel.asm` 0 unbalanced, knobs off and on; gate builds (`make`, `make
small`, `make emu`, `make mega`) in progress. Left to do: read the gates,
`mods.py` for CTRL.DRV packed, `secs.py`, `hotpar`, SPEC.md grep for the
contracts that moved (`wm_su_drop` "preserves ... the flags", `wm_ttl_rect`),
`tests/tmrepair.py`'s prose (it says `wm_su_ck` is asked twice in
`wm_su_try`; nothing asserts it), commit.

## IDEAS (priced or noticed, NOT built)

1. **`wm_idx2ptr`** (hot-ish: per z-order step): `push ax / mov bl, WIN_SIZE /
   mul bl / add ax, wm_wins / xchg ax, bx / pop ax / ret` - BX is the output,
   so BL is free and the CX bank goes: **est. -4 every kernel**, faster. Check:
   every caller treats BX as output only (it is the documented one).
2. **`wm_ptr2idx`**: `div byte [wm_winsz]` with a `db WIN_SIZE` in `.text`, no
   CX bank: est. -1 net (19 -> 17 + 1 data), ~25 clocks faster. CX/SI
   preservation is relied on by three walks: this keeps it by not touching CX.
3. **`wm_su_owed`** (S3): both hit tests on one load of the window's rect, the
   zones' answer kept as SI = 0/`wm_dmg_zb`: est. -5, but +~40 clocks on the
   common (no dock drawn) path - WANTS THE OWNER shape, not built.
4. **`wm_su_edge`'s entry test** as one: `mov si, [wm_su_x2] / not si / or si,
   [wm_su_x1] / test si, 7 / jnz .work`: est. -2; 8 clocks faster on the
   whole-byte (ordinary) path, +36 on the ragged one, before two `gfx_save`s
   (0.04%). S3, so WANTS THE OWNER 1.
5. **`wm_clip_t1`** (kern_big, inside a whole-shape hook on an extended
   desktop): bank AX..DX by push/pop instead of `pushf` + four `sub`s: est.
   -10 big/emu/mega, +18 clocks per clip query on a two-display machine. Hot
   (per glyph cell): WANTS THE OWNER 2.
6. **`wm_su_frag`'s tail** (`cmp ax, cx / jg / cmp bx, dx / jg / CLC_OR_STC`)
   is `gfx_rect_isectcf`'s tail: a label there (vga12.inc, the vga agent's)
   and `jmp` would be est. -8, +~25 clocks a fragment (S3). CROSS-FILE + owner.
7. **`wm_su_band`'s exit** `pop cx / pop cx / pop ax / jmp short .out`: est.
   -1, +15 clocks a band (S3): refused on speed.
8. **kern_mega `wm_draw_win`**: `jnz .paint` (WF_DESK) and `jnz .wfill` are
   both relaxed (5 bytes each) there, KHP_RAISEOL's arm being in the way. A
   trampoline does not pay (two different targets); re-laying `.content` /
   `.paint` nearer the top might: est. -6 kern_mega, not tried.
9. **`wm_su_try`'s three `jc wm_su_tno`** + the 3-byte trampoline: `.out` is
   ~132 bytes from the first `jc` now (was ~190). Another ~6 bytes out of the
   `.occl` block and all three reach `.out` short: est. -3.
10. **`wm_su_try.occl`'s four loads** of `wm_su_sx1..sy2` by `lodsw`: est. -3
    but ~+29 clocks (S3): refused on speed.
11. **`wm_su_drop`**: `xor dx, dx / xchg dx, [si]` for `mov` + `and word [si],
    0`: est. -1, +17 clocks on the no-cache path under every `wm_clip_set`:
    refused on speed.
12. **`wm_clip_subr`'s loop with `.keep` as the loop head** (init SI/DI one
    step back): est. -1 more than item 4 took, +5 clocks when the list is one
    rect: not taken.
13. **`wm_occl_go` on the ladder** (`jmp kret_si` for its 5 pops + `ret`, the
    subtract pointer passed in AX and exchanged): est. -1, +20 clocks a walk:
    refused on speed.
14. **`wm_chrome_clip`'s `jmp short .out` over `call wm_clip_clear / clc`**,
    and `wm_clip_set`'s `.none` / `.done` tails: no smaller shape found (the
    skip would have to step over 4 bytes).
15. **`wm_draw_win .thin` / wide**: two `jmp short .shadow`; no reorder found
    that does not cost its own jump.
16. **`wm_wide_frame` / `wm_button_frame_f`** (new since the last pass, 53
    bytes): read twice; the four fills and their banks are at the floor I
    could find. `apps/os88ui.inc`'s package arm carries the same body.
17. **`wm_su_drop_all`'s pushf/popf** (-2): no caller reads a flag after it
    (vidsel.inc, dock.inc's `_reflow`, vga12.inc's `api_thm_set_x`,
    megainit.inc - each read). NOT taken: on kern_small the body sits in
    `KSW_SECT` = `.modu`, m-ctrl's section, and the callers are four other
    agents'. CROSS-FILE 1.
18. **`wm_nest_pop`**, **`wm_flag`**, **`wm_an_open`**, **`wm_an_ok`**,
    **`wm_tbox`**, **`wm_ownseg`**, **`wm_cov_rect`**, **`wm_su_bank`**,
    **`wm_dc_ok`**, **`rect_get`/`rect_put`**, **`wm_seed_frame`**,
    **`wm_clip_seed`**: read, nothing found that is smaller without a cost.
19. **`wm_clip_rows`** (hot, per clipped glyph cell): read; nothing taken.
    `.ok`'s `xchg al, ah` could go only by building both arrivals the other
    way round, which costs more at `.all`.
20. **`wm_su_flay`'s fragment table** (16 `stosw`s with a load each): read;
    `mov al, [kex+n] / xor ah, ah` pairs need AH = 0 each time (AX was a
    coordinate); no smaller form found. ksp21's WANTS THE OWNER 2 (`.clamp2`
    as a loop, -5 for +58 clocks) stands unbuilt.
21. **The zero-initialised `wm_su_*` words in `.text`** (vsp1's DEFERRED 1):
    a section move, ~20 bytes of `kernel.sys` on disk. Not touched.

## REFUSED

* **kern_small `wm_clip_rect` through the z-order walk** (a new `wm_occl_w`
  entry for `wm_clip_sub`: est. -12 kern_small): the region is the same SET,
  but the fragment LIST depends on the order of subtraction, and
  `desk_zone_redraw` branches on it twice - which layouts overflow to
  `wm_paint_all`, and whether the zone lies in ONE fragment (redraw) or not
  (XOR). Not provably the same path, so not byte-identical behaviour.
* **`wm_su_srect` through `gfx_sub_arm` for the unreduced case** (-9): arms a
  sub-restore of the whole buffer, two `mul`s and a `kent_bp` dearer (S3).
* **`wm_su_b0` with `mov al, WSU_IMG / mov [wm_su_bo], ax`** (-1): item 25
  needs its AX = 0 out (-2).
* **`wm_ptr2idx`'s divisor read out of an instruction's immediate** (-1 more
  than IDEA 2): code bytes as data; too clever for a byte.
* **`wm_tbox`, `wm_draw_title .boxes`**: `mov bx, cx / dec bx / dec bx` has no
  `lea` (CX is no base); `mov cx, ax / add cx, 14` likewise.
* The S2/S3 `rect_get`/`rect_put` conversions and KENT on the damage path:
  the owner's standing declines (LESSONS.md section 1), not re-proposed.

## READ / NOT READ

Read closely, every instruction, with callers: everything from `wm_clip_set`
to the end of `wm.inc` on the shipped arms (kern_big, kern_small, and
kern_mega's KHP_CAPTION / KHP_RAISEOL / KHP_DMGSTALE arms inside it), and
`spinner.inc` whole. Read but NOT listed instruction by instruction on a
second pass (a successor could still find bytes): `wm_clip_rows`' grow block,
`wm_su_band`, `wm_su_edge`'s middle, `wm_su_take`, kern_mega's
`wm_draw_title_b` KHP_CAPTION arm as assembled, `wm_nest_pushd`. NOT read (not
shipped, knob-only): the `BANDCOMP` blocks (`wm_tsend`, `wm_title_band`,
`wm_title_band_x`), `SNAPAUDIT`, `TITLESNAP`, `NOFLUSHR`, `REDRAWFULL` arms -
they must still ASSEMBLE; the knob builds are listed under ROWS.

## WANTS THE OWNER

1. `wm_su_edge`'s entry test as one (IDEA 4): -2 bytes every kernel; the
   ordinary whole-byte restore 8 clocks faster, a ragged one +36 clocks before
   ~87,000 (0.04%).
2. `wm_clip_t1`'s display translation banked on the stack (IDEA 5): -10 bytes
   kern_big/emu/mega; +18 clocks per whole-shape clip query, two-display
   desktops only.
3. `wm_su_owed` (IDEA 3): -5 bytes; +~40 clocks per window per damage pass
   when no dock was drawn.

## WANTS AN ABI BREAK

None.

## CROSS-FILE

1. **`wm_su_drop_all`** (`wm.inc`, but `.modu` on kern_small: m-ctrl's): its
   `pushf` / `popf` are dead - no caller reads a flag after it (vidsel.inc's
   `_switch`, dock.inc's `_reflow` which its own caller brackets with
   pushf/popf, vga12.inc's `api_thm_set_x` after its own pushf,
   megainit.inc). -2 on every kernel (`.text` big/emu/mega, CTRL.DRV on
   kern_small). If taken, its header's "and the flags" goes.
2. **`kernel/splash.inc` (boot)**: `spl_rdig` and `spl_rbar` (1 byte each) are
   read by nothing once this batch lands - `spl_rowmk` walks in registers. -2
   in the blob.
3. **`kernel/shutdown.inc` (m-ctrl)**: `sd_rdig`, `sd_rbar`, the same: -2 in
   CTRL.DRV's image.
4. **`kernel/vga12.inc` (vga)**: a label at `gfx_rect_isectcf`'s `cmp ax, cx`
   would let `wm_su_frag`, and `wm_su_vset`/`wm_su_srect`'s empty tests, share
   its "empty -> CF" tail (IDEA 6).
5. **`apps/os88ui.inc`'s `.wide` arm** (frozen this pass): the package copy
   of `wm_wide_frame`'s four fills.
6. **The occlusion walks now clobber DX** (`wm_clip_occl`, `wm_clip_occlf`,
   `wm_dmg_occl`, `wm_occl_l`) and `wm_clip_sub`/`wm_clip_subf` clobber AX,
   BX, DX. wm-a's one caller (`wm_dmg_stale`'s KHP_DMGSTALE arm) was read and
   is unaffected; a NEW caller that holds DX across a walk must bank it.
   `wm_su_drop` no longer preserves the flags; `wm_ttl_rect` answers
   AX/CX/DX/SI and keeps BX.

## ROWS TO RUN (named, none run)

* Clip region, occlusion walks, `wm_zabove`: `deskclip`, `deskflash`,
  `deskwhole`, `deskzoom`, `dmgcull`, `paintcull`, `clipgrow`, `clipkeep`,
  `zonedmg`, `tmdmg`, `deskbench`, `wmchrome`, `chromesites`, `desklayer`,
  `dispstrad`; kern_small: `deskclipsmall`, `desksmall`, `dispclose-small`,
  `tmsmall`, `smallboot`, `small128`.
* `wm_title_set` / `wm_ttl_rect` / the title veto: `disptitle`, `sheettitle`,
  `int0sweep` (the IBM-ROM divide trap this routine once sprang), `assocopen`.
* The raise cache (`wm_su_try`, piece, srect, edge, merge, ck, drop, take,
  `wm_dc_take`): `tmrepair`, `tmselfsu`, `zoomsave`, `bigsave`, `dispsave`,
  `dispband`, `su1bpp`, `paintsu`, `tpsaveu`, `vesasu`, `wdmenusu`,
  `atmenusu`, `dispdrag`, `dispcorner`, `cppromise`, `tmground`, `pinsrt`;
  kern_mega: `mega-bigsave`, `mega-zoomsave` (megaport), `megaext`.
* `wm_damage` / `wm_band`: `paintsu`, `dispband`, `paintrz`, `sheetsize`,
  `tmrepair`.
* `wm_draw_win`'s fullscreen fill: `dispfsx`, `dispfsxcga`, `dispfsxherc`,
  `fsxclip`, `win1bpp`.
* Grow box: `boratypetarget`, `boratypedeadlines`, `boratypecgamono` (the
  three that parse `wm_grow_rect`), `sheetsize`, `dispsize`, `sizesnap`;
  `tools/growraise.py`'s row if registered.
* Zoom outline (`wm_anim`): `alertanim`, `dispzoom`, `deskzoom`.
* Spinner (boot and shutdown): `shutdown`, any `splash*` / `bootpic` row, and
  ONE LOOK at the boot logo and at Shut Down's screen on CGA, Hercules, VGA.
* Fast tier: `hotpar`, `stkbalance`, `asmrules`, `pins`, `cswrite`, `ovlchk`.
* Knob builds that must still assemble (kern_big): `BAND=1`, `SNAPAUDIT=1`,
  `REDRAWFULL=1`, `NOFLUSHR=1`, `ANIMOFF=1`, `NOSUOCCL=1`, `TITLESNAP=1`
  (`soak -k buildmatrix`, `t_khpknobs`).

## DEFECTS FOUND

None that changes what a user sees. Two observations:

* `wm_su_try` ran `wm_su_ck` twice per restore for one word it already held
  (TAKEN 16): a cost, not a wrong answer.
* `wm_su_edge`'s header says "preserves every register" and its early-out
  (whole-byte rect) returns with SI spent. Its one caller loads SI next, so
  nothing is wrong today; the header is the thing to fix.
