# Kernel size pass 25: files-a (the Disk window, first half)

Agent **files-a**, RESIDENT. Owns `kernel/files.inc` from the top to the line
above `fm_menu_base` (base line 5134). Branch `ksp25-files-a`, cut from
`f04724c0a` (the brief, build 897). files-b owns the rest of the file and
`dskwin.inc`.

Figures are ASSEMBLED (`tools/os88rdiff.py kernel f04724c0a .` with the four
kernels' defines, and `/home/user/ksp25/bin/secs.py`). No ABI moved: nothing
under `apps/` or `drivers/` is edited, `tools/abi.lock.json` is untouched, and
`OSAPI_FERR_TEXT` (`osapi_ferr_text`, this range's one published body) is
byte-identical. No `int 13h`, no reflected interrupt and no drawing call is
added to any operation: every changed call is the same call with the same
arguments, or one fewer.

**STATE AT THE CHECKPOINT (2027-01-01):** the edits below assemble on all
four kernels and `stkbalance` is unchanged (files.inc 2 and 2, whole kernel 0
and 0). They were NOT yet gated by `make` when this note was first committed;
`/home/user/ksp25/handoff/files-a-wip.patch` is the whole diff. The BASE AND
TIP table and the per-item status are updated by the commits after it.

## LANDED (2027-01-01, landing agent land-a) - supersedes STATE and IN HAND

All 26 items of TAKEN landed as written. Final assembled figures (`secs.py`):
**kern_big -155** (`.text` -1, `.cold` -154), **kern_small -125** (-1, -124),
**kern_emu -155**, **kern_mega -160** (-1, -159); boot-once `.ovl` -44 / -44 /
-44 / -47. Every hunk was re-read with its callers.

What IN HAND still owed: a unicorn run over the base's and the tip's own
assembled bytes, kern_big, kern_small and kern_mega, 110,400 comparisons, 0
differ: `pth_pop` / `pth_leaf` / `pth_push` (12,000 random blocks a kernel,
unterminated ones included), `fm_clamp_scroll`, `fm_brect`, `fmv_winof`,
`fmv_ifirst` / `fmv_inext`, `fmv_dient`, `fmv_ld_ent`, `fmv_get_icon` with and
without a listing claim, `fm_measure`, kern_small's `fmv_demote` and
`fmv_owner`. Item 0's boot read was NOT done (agents run no rows): it stands
on `.bss` arriving zeroed (`t_bsssentinel`, green), and any boot row covers it.
Gates: the four makes (fast tier, hotpar), stkbalance 0 unbalanced, checkdocs.

## BASE AND TIP

`os88rdiff`, working tree against `f04724c0a`:

| kernel | `.text` | `.cold` | resident | `.ovl` (boot-once) |
|---|---:|---:|---:|---:|
| kern_big | 39,923 -> 39,922 (-1) | 37,461 -> 37,307 (-154) | **-155** | 2,101 -> 2,057 (-44) |
| kern_emu | -1 | -154 (as kern_big) | **-155** | -44 |
| kern_small | 28,835 -> 28,834 (-1) | 20,443 -> 20,321 (-122) at the last four-kernel run | **-123** | -44 |
| kern_mega | 45,328 -> 45,327 (-1) | 50,162 -> 50,010 (-152) at the last four-kernel run, `.mega` 0 | **-153** all sections | -47 |

(kern_small and kern_mega were last assembled before items 24-27 below; the
final figures are in the closing commit. `.bss`, `.lowbss`, `.vga`, `.mega`
and every module image are unchanged.) Hot parity: `os88rdiff --hot-file`
over t_hotpar's 23 kern_big routines reads "all identical, at a shift that is
a multiple of 2" - every one sits before files.inc in its section.

## TAKEN (in the tree; see STATE above)

Bytes are kern_big (= emu) / kern_small / kern_mega unless said.

### Boot-once (`.ovl`, not resident)

0. **`files_init_x` is its two non-zero stores** (-44 / -44 / -47 `.ovl`).
   It zeroed `fm_pool` and ten `.bss` cells by `rep stosb` and stores; all of
   them are `.bss`, which arrives zeroed (SPEC.md 10's `evq_init` precedent,
   HANDOFF-KERNEL-SIZE-P4 "an init loop that only writes zeros into .bss is
   dead code", `t_bsssentinel`). What is left: `mov byte [fm_seed_drv], 1`,
   `mov word [fm_vp], fm_pool`, `retf`. **Left to prove on a machine**: one
   boot, reading the cells before any Disk window opens (not done at the
   checkpoint). SPEC.md 22's two sentences that say `files_init` zeroes
   `[fm_tdirty]` should follow (not yet edited).

### Callee banks no caller reads (the largest share)

1. **The five window callbacks bank SI alone** (-14 / -7 / -14):
   `fm_onclick_x`, `fm_onkey_x`, and kern_big's `fm_onup_x`, `fm_ondrag_x`,
   `fm_onwheel_x` each opened `call kentc_di` and left by `jmp kretc_di`; they
   are `push si` ... `pop si / ret`. The contract is SPEC.md 12.2 / 13.14 /
   20.3: a W_ONCLICK-family handler (W_ONKEY, W_ONMOUSEUP, W_ONTIMER, W_ONDRAG,
   W_ONWHEEL) gives SI back and may clobber AX-DI. Read: every dispatch site -
   ui.inc's key/wheel (`.kdisp` .. `.key_done`: nothing read back), `.mup_pkg`
   (nothing), `.content_front` (banks SI, CX, DX itself), the timer pass (banks
   CX, SI), `ui_arm_trk` -> `ui_rdown.lock` (nothing); `ui_bill` itself spends
   AX, BX, DX, DI after the handler. SI is banked on EVERY path on purpose (not
   per path), so a callee files-b changes cannot break it. H4 (an event):
   ~150 clocks faster each.
2. **`fm_reload` is a second name on `fmv_hload_vp`** (-8 all). It was a KENT
   frame round that one call. It now clobbers AL, DX, DI. Callers read: the
   header button's release (`fm_onup_x.hdr`), kern_small's press, `.khit`
   (the r key), `fm_jmp`/`fm_keytab` through `fm_docmd` (bodies may clobber
   anything).
3. **`fm_go` has no frame and tail-jumps `fm_settitle`** (-7 all); clobbers
   AX, DX, DI. Callers: `fm_open_sel` (restores by its own exit) and files-b's
   `fm_c_up` / `fm_c_root` tail jump (command bodies). `fm_mount` enters it at
   `.load` with SI = 0 (-1 more) and keeps ITS frame (files-b's `.relist`
   reads AL after `call fm_mount`).
4. **`fm_seed` has no frame** (-7 all) and ends `jmp short fm_ncpy`; clobbers
   CX, SI, DI (AX on kern_mega). Callers read: `fm_choose`, files-b's
   `fm_newwin`, fdlg.inc's `fdlg_open_x` - each loads AL next and reads none.
5. **`fm_open_sel` banks SI alone** (-2 all); clobbers AX, BX, DX, DI.
   Callers: the double-click, Enter, files-b's `fm_c_open`.
6. **`fm_paint_x` is `mov bx, si / jmp fm_draw_core`** (-3 all): W_PAINT owes
   back SI and DF only (SPEC.md 11's W_CLASS; wm_draw_win's `mov bx, si` after
   the dispatch says so in its own comment).
7. **`fmv_copy_in` banks AX and DX only** (-4 all): BX and SI were pushed and
   nothing writes them (`dsk_copy_seg_x` keeps every register). Two calls a
   painted row: four stack moves fewer each.
8. **`fmv_iofs` banks nothing** (-4 big/mega, -6 small) and `fmv_store` loads
   AX/DX after it (+1): its other caller, `fmv_icorefs`, loads both after.
9. **`fm_bhit` no DI bank (-2 big), `fm_setdown` no BX bank (-2 big),
   `fmv_owner` no AX bank on kern_small (-2 small)**: every caller read
   (fm_onclick_x, `.still`'s two; the press, release and drag; fm_kinit_x and
   fmv_fit).
10. **`pth_lastsep` answers in SI** (-7 big/mega): both callers moved AX to SI
    and banked AX round the call. `pth_pop` -4 (with a SKIPF2 over its two-byte
    `dec`), `pth_leaf` -4 (two `ret`s, no pop), `pth_push` -2 (`cmp cl,
    PTH_MAX` for the empty test; `mov [di], cl` at `.undo`, CX = 0 there).
    **Proof in hand**: `/home/user/ksp25/scratch/files-a/h/pth.py`, a unicorn
    run of old against new `pth_pop`/`pth_leaf`/`pth_push` over 60,000 random
    blocks (hostile unterminated ones included) - started, NOT YET READ at the
    checkpoint; a planted break still to be run.

### A value a register or a neighbour already holds

11. **`fmv_dient` borrows `[fm_vseg]` alone** (-16 all): it banked, aimed and
    restored `[fm_vp]` too, and nothing under `fmv_get_dir` reads it
    (`fmv_copy_in` reads `[fm_vseg]`; `dsk_copy_seg_x` neither). Per entry of
    `fm_measure`'s sum and per launch: ~100 clocks faster.
12. **`fmv_bcast`** (-10 all): `[fm_vp]` is never 0 (files_init_x seeds slot
    0; `fm_vp_set` stores a pool block; nothing else writes it), so the `or di,
    di / jz` went and the load is `fmv_hload_vp`'s; the source rides CX for
    the walk (`fmv_ishere`, `dsk_dest_x`/`_b0`/`_0`, `fmv_store`, `fm_measure`,
    `fmv_inext` all keep CX).
13. **`fmv_load`** (-9 big/mega, -3 small): the two zero stores out of AX
    (-3); `mov bl, 32 / div bl` for three shifts and a move (-4, DSK_BIGDIR;
    AX <= 1,055 so the quotient fits AL; one `div` a navigation, ~80 clocks
    beside a mount); `pth_clear` written in as one `and word` (-2).
    `pth_clear` itself is gone (-4 big/mega), `fm_pthseed` carries its store.
14. **`fm_kinit_x`** (-5 big/mega, -3 small): one W_TITLE store after the
    chooser's arm; `[fm_dbtn]` zeroed from the STOSW run's AL.
15. **`fm_bar_gate_x`** (-7 big/mega): Clone's and Write Image's strings are
    two constant steps of AX (`add ax, fm_s_clone - fm_s_format`, ...), pinned
    by the existing `%error`.
16. **`fm_layout`** (-4 all): `xchg ax, cx` / `add ax, cx` / `cwd` / `div cx`
    for two memory operands and `xor dx, dx` (entries + columns < 8000h).
    Faster, on every paint and click.
17. **`fm_brect`** (-3 big/mega): the table indexed by `id * 4` at
    `fm_btab - 4` (no `dec al`, `xchg` for the move). Identical address for
    every AL, 0 included.
18. **`fm_clamp_scroll`** worked in AX (-2 all, faster); flags are nobody's
    (`fm_layout`, `fm_scroll_by`).
19. **`fm_measure`'s sum runs down** (-4 all): `dec ax / js` for the index,
    its bound and the loop's foot.
20. **`fmv_sync_x`** memory push/pop of FS_SEL (-2); **`fm_focus_x`** reads
    and spends FS_DIRTY by one `xchg` (-2); **`fm_onkey_x`** swaps the key
    through DX for FDH_KEY by two `xchg` (-2; `fdlg_h_key` reads DX only) and
    Ctrl+A's `xor ax, ax / cwd / dec ax` (-1 MSEL); **`fm_hit`** `xchg ax, cx`
    (-1); **`fm_open_sel`** `xchg ax, bx` (-1); **`fm_onup_x.still`** one
    `xchg` for a push and a pop (-1 big); **`fmv_icorefs`** `xchg ax, bp` (-1
    big) and `dsk_dest_b0` for `xor bx, bx` + `dsk_dest_x` (-2 small);
    **kern_mega**: `fm_choose`'s high-word compare through BX (-1) and
    `fm_pthseed`'s FS_CWD_TST through AX (-4; msp3 deferred it until AX's
    contract was read: both callers leave AX dead).

### Shared tails and walks

21. **`fmv_winof`** (-5 all) and **`fm_choose`'s scan** (-2 all): `mov si,
    inst_tab-I_RECSZ` and ONE `call fmv_inext` at the loop's head, so a match
    falls out. **`fmv_inext`**: `cmc / jc .ret` for a `jae` to its own
    `stc / ret` (-1 all). **`fmv_ld_ent`** falls into `fmv_dient` and refuses
    by `fmv_get_dir`'s `ret` (-1 all).
22. **`fm_onclick_x`'s header-button press** takes the scroll ladder's `.sbq`
    trampoline (-1 big/mega).
23. **`fmv_get_icon`** (-6 big, -8 small): the no-cache arm answers
    `ICO_R_NONE` through the same `dsk_ico_stage` call instead of jumping to
    disk.inc's `dsk_get_icon_x` (which answers exactly that whenever no mount
    is aimed, i.e. whenever a painter can run); and the `FS_IOFH == 0`
    fallback `call fmv_iofs` went - unreachable (a window with a claim has
    FS_IOFH >= 1 from `fmv_store` before any entry can be asked for), and on
    DSK_BIGDIR it read DI, which there is the CALLER's. See CROSS-FILE 2.

### kern_small only

24. **`fmv_demote`** (-8 small): `mov ah, FS_SIZE / mul ah` (no DX, so no DX
    bank), `xchg ax, si`, `xor ax, ax / xchg ax, [si+FS_VSEG]`, and FS_VKB = 0
    with FS_DIRTY = FSD_CACHE as one word store (pinned by `%if`).

### Data

25. **`fm_chevtab` is 15 bytes** (-1 `.text` all): the pattern copy is eight
    bytes from k = 0..7 in, so byte 15 was never read (`gfx_pat_stage` copies
    8; `fm_more_mark`'s `and si, 7`; tests/fillpat.py uses offset 0).

## IN HAND / WHAT IS LEFT TO DO ON THE ITEMS ABOVE

* `make`, `make small`, `make emu`, `make mega` gates (kern_big's was running
  at the checkpoint).
* Read the unicorn result for item 10 and run a planted break.
* The one boot for item 0 (read `fm_pool`, `fm_tdirty`, `fm_vseg`, `fm_vinst`,
  `fm_seed_cwd`, `fm_seed_nam`, `fm_elen`, `fm_onam`, `fm_odir` before the
  first Disk window opens: all must be 0).
* SPEC.md: 22's `files_init` sentences (item 0); the contracts that changed are
  kernel-internal and written in each routine's header.

## IDEAS (not built; est. = estimate, not assembled)

1. **`fm_focus_x`'s debt ladder with one compare** (est. -2 all, cold):
   `cmp al, FSD_PIXELS / je .drawn / jb .relist` and fall into the
   `fmv_icorefs` call, for two compares. Needs `%if FSD_CACHE != 1 ||
   FSD_PIXELS != 2 || FSD_ICONS != 3`; FS_DIRTY holds only 0..3 (writers:
   fmv_mark, fmv_bcast, fmv_icostale, fmv_demote, fm_kinit_x, fm_fmt_home).
2. **`fm_bar_gate_x`'s `.live: mov ax, fm_s_format` -> `inc ax`** (est. -2
   big/mega, cold): AX is still `fm_s_formatx` there (`fm_fmt_ok` keeps AX -
   the not-live arms already rely on it); the `%error` pins the +1.
3. **`fm_choose`'s z-order walk indexed off CX** (est. -2 all, cold):
   `.znext: mov si, cx / mov al, [wm_zord-1+si]` for `mov si, wm_zord / add
   si, cx` + `dec si / mov al, [si]`. Same order (front to back).
4. **`fm_onclick_x`: kern_big never needs the relative point before `.rows`**
   (est. -4 big/mega, H4): `call fm_slayout` (CX/DX stay absolute), `fm_bhit`
   and the scroll-bar hit with no push/pop/reload, then at `.rows` `sub cx,
   [fm_cx] / sub dx, [fm_cy] / xchg cx, dx`. Blocked only by
   `tools/stkbalance.py` reading the kern_small arm (which pushes) and the
   kern_big arm as one text: it needs the two arms written as separate texts
   through `.sbnone` (duplicate the SBDRAG grab block's source in each).
5. **`fm_vp_set`'s pool bound as one unsigned compare** (est. -2 all):
   `lea bx, [di-fm_pool]` does NOT assemble (a negated relocation in `-f
   bin`); `sub di, fm_pool / cmp / add` is +1. Dead unless `fm_pool` becomes
   an absolute.
6. **`fmv_icostale` / `fmv_mark` / `fmv_bcast` walks**: the `fmv_winof`
   shape (step at the head) is the same 10 bytes there; no gain unless a
   body ends in a conditional jump back.
7. **`fm_onup_x.hdr`'s `mov byte [fm_dbtn], 0`** (est. -1 big): `mov
   [fm_dbtn], bh` if the armed word's high byte is proved 0 at `.fire` (it is
   `xor ah, ah / call os88ui_arm` at the press, but the chooser's column and
   FM_BBAND share the word: not proved).
8. **`fm_onkey_x.noedit`'s `mov byte [fm_statowed], 0`** (5 bytes): no zero
   register at hand; a reordering that keeps one might find -2.
9. **`fm_settitle` with a two-register bank** (0): fm_choose reads BX and
   files-b's format path reads DI after it, so `push bx / push di` costs what
   the ladder costs. No gain.
10. **`fm_kinit_x`'s frame** (est. -5): app_launch reads only BP and its own
    banked SI after KD_INIT, but instance.inc documents KD_INIT as "preserves
    all" - WANTS the sched agent's agreement, not taken.
11. **`fm_layout`'s `mov di, fm_cx`** (est. -3 all): goes if `.bss` puts
    `fm_cx..fm_nch` directly after `fm_lrec` (the `rep movsb` leaves DI
    there). The `.bss` block is files-b's lines: CROSS-FILE 6.
12. **`osapi_ferr_text`**: every spelling is 19 bytes with AX kept (ksp21's
    refusal re-derived; stands).
13. **kern_small's `fm_measure` `>> 10`**: byte-move + two shifts is the same
    12 bytes as the loop; no gain.
14. **`fm_fchk` into `.bss`**: a section move (0), and its comment's reason
    ("-f bin zeroes nothing") is the wrong half of the `.bss` rule. Comment
    only.

## REFUSED

* **`fmv_get_icon`'s no-cache arm by letting `fmv_copy_in`'s zero fill
  answer** (-10): a zero reference is store row 0, not `ICO_R_NONE` (0xFF) -
  it would draw a wrong icon where it drew the generic one.
* **`fm_bar_gate_x` through `fm_vp_set`** (-7): publishes the bar's window as
  the ACTING one as a side effect, which `fmv_bcast` and the deferred results
  read; not proved harmless.
* **`fm_focus_x` testing `W_MENUS` first** (+7 bytes for ~450 clocks a raise
  of a non-Disk window): a speed-for-bytes trade the wrong way for this pass,
  and the offset alone is not identity (DEFECTS 1).
* **`fmv_store` without its KENT frame**: needs SI and CX banked for
  `fmv_bcast`, which is the frame's own five bytes.
* **`fm_mount` without its frame**: files-b's `.relist` reads AL after it.
* **`.sfol0`'s `mov ax, dx / xor dx, dx` as `xor ax, ax / xchg`** (-1): the
  Shift arm joins between the two with AX = `fm_mto`'s focus and DX swapped.
* Earlier passes' refusals re-read and standing: `fm_editkey`'s near jump,
  `fm_statowed` as `fm_wased`, `fm_snam` sharing, `fm_dgidx`/`fm_dgwin`,
  `osapi_ferr_text`, the `fmv_here` reorder.

## READ / NOT READ

* **Read closely, every routine, source and kern_big listing** (lines 1 -
  5134 at the base): the constants and `%if`s, `files_init_x`, `fm_kinit_x`,
  `fm_click_in`, `fm_vp_set`, `fmv_copy_in`, `fmv_iofs`, `fmv_gdtype`,
  `fmv_get_dir`, `fmv_ld_ent`, `fmv_dient`, `fmv_get_icon`, `fmv_ifirst`/
  `fmv_inext`, `fmv_here`, `fmv_ishere`, `fm_owed`, `fmv_winof`, `fmv_store`,
  `fmv_copy_out`, `fmv_fit`, `fmv_owner`, `fmv_demote`, `fmv_icostale`,
  `fmv_icorefs`, `fmv_load`, `fm_measure`, `fmv_sync_x`, `fmv_mark`,
  `fm_focus_x`, `fmv_bcast`, the `.text` data block (template, class, strings,
  tables, `osapi_ferr_text`, the menu set), `files_open_x`,
  `files_open_drive_x`, `fm_choose`, `fm_count`, `fm_bar_gate_x`, `fm_ncpy`/
  `fm_ncpye`, `fm_seed`, `fm_layout`, `fm_brect`, `fm_bhit`, `fm_btn1`,
  `fm_setdown`, `fm_sbset`, `fm_clamp_scroll`, `fm_paint_x`, `fm_relayout`,
  `fm_onclick_x`, `fm_onup_x`, `fm_ondrag_x`, `fm_hit`, `fm_onwheel_x`,
  `fm_onkey_x`, `fm_delrep`, `fm_open_sel`, `fm_go`, `fm_mount`, `fm_reload`,
  `fm_pthseed`, the `pth_` four, `fm_settitle`.
* **kern_small's arms**: read in its listing for `fm_kinit_x`, `fmv_iofs`,
  `fmv_owner`, `fmv_demote`, `fmv_icorefs`, `fmv_load`, `fm_measure`; the
  kern_small arm of `fm_onclick_x` (the hand-tested buttons) read in source
  only - no saving found, a second look at its `cmp` ladders is open.
* **kern_mega's FAT32 arms**: read in source (`fmv_here`, `fmv_ishere`,
  `fmv_load`, `fm_measure`, `fmv_sync_x`, `files_open*`, `fm_choose`,
  `fm_seed`, `fm_open_sel`, `fm_mount`, `fm_pthseed`, `fm_settitle`); only
  `fm_choose`, `fm_pthseed`, `fm_seed` were re-read in the tip listing. msp3
  shdiskw's DEFERRED (the three path-seed copies as one helper, est. -12; the
  `FS_CWD_LD` reorder) is untouched.
* **Not read**: everything from `fm_menu_base` on (files-b's), except the
  callers and callees named in the proofs above.

## WANTS THE OWNER

None: every item is behaviour-identical on every reachable path. (DEFECTS 1
is the one thing that would change behaviour, and it is not built.)

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

1. **sched (`instance.inc`)**: `inst_win_owner` answers DI = 0 for "unowned"
   and leaves ZF to `inst_of_win`'s `test al, 0F9h`; if it answered ZF with
   it (+2 there), the `or di, di` after each of its 8 call sites goes (-2
   each, est. -14 net; three are in this range: `fm_vp_set`, `fm_focus_x`,
   `fm_bar_gate_x`). The rare door returns the body's flags.
2. **disk-b (`disk.inc`)**: `dsk_get_icon_x` (about 22 bytes of `.cold`, every
   kernel with DSK_WANT_ICONS) has NO caller after this branch (TAKEN 23):
   grep `kernel/ drivers/ apps/ tests/ tools/ boot/ kerndos/` first, then
   delete.
3. **disk-b**: on DSK_BIGDIR all three `dsk_dest_x` callers load `mov bx,
   FV_DOFF` first (fmv_load, fmv_icorefs, fmv_bcast; 3 bytes each) and
   `dsk_dest_0`'s BX is ignored: `dsk_dest_x` could store the constant, or
   `[dsk_doff]` could be an `equ` on that build (its readers go from 4 bytes
   to 3). est. -7 to -15 big/mega across both files.
4. **files-b**: `fm_scroll_by`'s `call fm_clamp_scroll / mov ax, [fm_lscr]` -
   AX is already `fm_clamp_scroll`'s output (its header): -3.
5. **files-b / assoc - CONTRACTS THAT CHANGED HERE** (every caller was read
   and works unedited; do not start relying on the old ones): `fm_reload`
   clobbers AL, DX, DI; `fm_go` clobbers AX, DX, DI; `fm_seed` clobbers CX,
   SI, DI (AX on kern_mega); `fm_open_sel` clobbers AX, BX, DX, DI (SI kept);
   `fm_bhit` clobbers DI; `fm_setdown` leaves BX = `[fm_vp]`; `fmv_iofs`
   clobbers AX, DX; `fmv_owner` clobbers AX on kern_small; `pth_lastsep`
   answers in SI; the five callbacks clobber AX-DI. `pth_clear` is gone.
6. **files-b (`.bss` block)**: put `fm_cx..fm_nch` directly after `fm_lrec`
   and fm_layout's `mov di, fm_cx` goes (IDEA 11, -3). Its `%error` text near
   the `.bss` block still names `files_init_x` beside `fm_edit_end` (comment
   only: files_init_x stores no zero any more).
7. **files-b**: `fm_oncmd_x` (AM_ONCMD) still carries a KENT frame, and
   AM_ONCMD "may clobber AX/BX/CX/DX/SI/DI/ES like any window callback"
   (SPEC.md 12.2): est. -5. Routines called only from the callbacks and the
   command bodies (which may clobber anything) are the next place to look for
   dead banks now that the callbacks restore SI alone.
8. **apps/os88ui.inc (frozen this pass)**: `os88ui_fire` is `mov ax, [armw] /
   mov word [armw], 0` (9 bytes); `xor ax, ax / xchg ax, [armw]` is 6: -3 in
   the kernel's `.cold` and in every package that includes it.
9. **coordinator**: this branch's `.cold` delta ahead of everything after
   files.inc is ODD on kern_big (-155 resident: -154 `.cold`, -1 `.text`);
   no pinned hot routine follows files.inc in either section, but the merged
   tree's parity is the merge's to re-check (`t_hotpar`).

## ROWS TO RUN (named, not run)

The callbacks, the press/drag/release and the keys (1, 9, 20, 22): `fmbtn`,
`fmthumb`, `sbar`, `sbardlg`, `wheel`, `msel`, `dragui`, `deskdrag`, `desksc`,
`fdlgup`, `fdlgchoose`, `fdlgsmall`, `fdlgchsmall`, `fmarrows`, `fmcommit`,
`mouseup`, `timerrace`, `smalllaunch`. Navigation, Refresh, titles and the
path (2, 3, 5, 10, 13): `navcalls`, `assocopen`, `fdswap`, `bigdir`, `bigvol`,
`fmtreach`. The listing cache, its icons and the launch's borrow (7, 8, 11,
19, 21, 23): `icoclip`, `glyphcost`, `lzship`, `assocglyph`, `assocstale`,
`regwork`, `regmove`, `heapcheck`, `cmemmove`, `dirwsize`. Siblings and
broadcasts (12): `fcpcopy`, `fcpapi`, `fcproom`, `clipkeep`, `diskmut`.
Opening a fifth place / a new window (4, 21): `dispfit`, `fdlgchoose`,
`deskdrag`. The Disk menu's greying (15): `fmrefuse`, `diskclone`, `wimgtrip`.
The chevron band (25): `fillpat`, `fmarrows`. kern_small (8, 9, 24): `small128`,
`shedrelist`, `smalllaunch`, `fcpsmall`, `dispclose-small`. kern_mega:
`megahuge`, `fat32`, `fat32big`, `megacurdisk` and their `mega-*` / `box-*`
twins. Boot (0): any boot row on each kernel (`small128`, `mega8088`), and
`buildmatrix` for the knob kernels (MSELOFF, SBDRAGOFF, REDRAWFULL, ANIMOFF,
LD_DIAG, DISK_COUNTERS name code in this range). Host: `hotpar`, `stkbalance`,
`asmrules`, `ovlchk`, `toast`.

## DEFECTS FOUND

1. **A Disk window is identified by `W_MENUS == fm_menus` alone in
   `fm_choose` (`.inplace`) and `fm_bar_gate_x`** - NOT FIXED. SPEC.md 12.3 and
   ui.inc's `.ctxwin` say the offset alone is not identity: a package's org-0
   menu-set offset can equal `fm_menus` numerically, and ui.inc also tests
   `W_SEG == 0`. At the four-window cap, opening a fifth place would then
   re-list, retitle and repaint such a package's window (through pool slot 0);
   `fm_bar_gate_x` would read its `I_SPTR` as a pool block. The fix is `cmp
   word [bx+W_SEG], 0` at both (+5 each). Improbable (one offset in 64KB, fixed
   per build), real. Found by reading.
2. **`fmv_get_icon`'s `FS_IOFH == 0` fallback passed the caller's DI to
   DSK_BIGDIR's `fmv_iofs`**, which reads `[di+FS_N]` - a garbage offset. The
   arm is unreachable and is deleted (TAKEN 23), so nothing to fix.
3. **`fmv_dient` banked and aimed `[fm_vp]` for nothing** since the listing
   went into each window's claim (TAKEN 11): no wrong behaviour, 16 bytes.
