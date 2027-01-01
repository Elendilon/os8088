# Kernel size pass 25: files-b (the Disk window's second half, and dskwin.inc)

The **files-b** agent's record. Owned: `kernel/files.inc` from `fm_menu_base`
to the end of the file (the menus' tables, the command bodies, the context
menu, the status-line editor, the drag, the painters, the multi-selection,
the scroll tiers, the status line, the small helpers, the number stagers, the
module's `.bss` and `fm_reloc`) and `kernel/dskwin.inc`. Branch
`ksp25-files-b`, base `f04724c0a` (the brief's commit, build 897).

**THIS IS A CHECKPOINT NOTE** (the coordinator's CHECKPOINT.md): it is written
so that another agent can take the area over cold. TAKEN is what is
committed; IN HAND is in the tree and in
`/home/user/ksp25/handoff/files-b-wip.patch`; IDEAS is everything else seen.

Figures are ASSEMBLED (`/home/user/ksp25/bin/secs.py --diff`, and
`tools/os88rdiff.py kernel f04724c0a .` per routine). big / small / emu /
mega. No ABI moved: nothing under `apps/` or `drivers/` is touched, no
`OSAPI_*` contract, no module header or entry, no file format.

## LANDED (2027-01-01, landing agent land-a) - supersedes TAKEN / IN HAND

All 38 items of IN HAND are TAKEN as written. Assembled (`secs.py`):
**kern_big -215** (`.text` -10, `.cold` -205), **kern_small -186** (`.cold`),
**kern_emu -215**, **kern_mega -224** (`.text` -10, `.cold` -214). Every hunk
was re-read. The checks the table calls owed were run: a unicorn harness over
the base's and the tip's own assembled bytes on kern_big, kern_small AND
kern_mega, 111,000 comparisons, 0 differ - `fm_hasdot`, `fm_extkeep`,
`fm_edit_seed`, `fm_ultoa_x`, `fm_szfig_x`, `fm_szfig_k`, `fm_utoa`,
`fm_cellxy`, and the status line both ways in (`fm_staty2`, `fm_stat_line`)
with `fm_brun`'s registers and the padded buffer compared. (The earlier
`uh.py` overlaid sections read off a listing and answered nonsense; it was
not used.) The mode ladder, `.replace` and the drag threshold were walked by
hand. Gates: the four makes (fast tier, hotpar, megaseg), stkbalance 0
unbalanced, ovlchk, checkdocs.

## BASE AND TIP

See the end of this note (TIP, filled in by the closing commit). At the
checkpoint nothing is committed but this note.

## TAKEN

None yet at the checkpoint - see IN HAND, which is one batch, assembled on
all four kernels and not yet gated.

## IN HAND (in the tree, uncommitted, in `handoff/files-b-wip.patch`)

**State**: every item below assembles on kern_big, kern_small, kern_emu and
kern_mega (`nasm` through `kernsize`'s own command line, and
`tools/os88ovlchk.py` green). Measured together: **kern_big -215** (`.text`
-10, `.cold` -205), **kern_small -186** (`.cold`), **kern_emu -215**,
**kern_mega -224** (`.text` -10, `.cold` -214; `.mega` 0). `os88rdiff --hot`
over t_hotpar's list: all 25 hot routines identical at an even shift on
kern_big (every one of them sits before files.inc in its section). NOT yet
run: `make` (the fast tier), `make small/emu/mega`, `stkbalance`,
`checkdocs`. What is left to prove is named per item; "read" means every
caller and callee named was read in the source.

Bytes are `.cold` unless said; kern_big (= emu = mega unless said) / small.

| # | routine | change | bytes | proof / what is left |
|---|---|---|---:|---|
| 1 | `fm_docmd` | `cmp byte [fm_cmdchg], FMD_LINE / ja .out / jb .full` for two 5-byte compares; `%if` pins FMD_ALL/LINE/NONE = 0/1/2 | -5 / -5 | read: the four writers of `[fm_cmdchg]` (fm_docmd, fm_nw_none, fm_edit_arm, compress.inc's `cmz_verb.none`) store only FMD_* |
| 2 | `fm_mdelarm` | `sbb al, al` for `mov al, 0 / adc al, al`: `[fm_odir]` 0 or 0FFh | -2 / - | read every reader of `[fm_odir]`: all `cmp byte, 0` but `fm_mw_cnt`'s `or dl, [fm_odir]`, which runs only inside `fm_mwalk` after `fm_stage_onam` re-staged 0/1 |
| 3 | `fm_fmt_home` | `cbw` for `xor ax, ax` after `fm_ncpy` (AL = the NUL of 'Disk'); `%if fm_s_rootf - fm_s_root > 15` | -1 / -1 | read fm_ncpy (early-NUL path leaves AL = 0); wm_title_set needs AX = 0 whole |
| 4 | `fm_fmt_go` | `jc short fm_sayerr` is the tail call (was `jc .bad` + `.bad: jmp fm_sayerr`); in reach since item 5 | -2 / -2 | `short` written: all four kernels assemble |
| 5 | `fm_c_compress` | (a) `or ax, ax / jz .none` deleted: `toast_say` says nothing for AL = 0 and keeps every register and flag, so the call IS the test; (b) `mov byte [fm_cmdchg], FMD_ALL` deleted, `call fmv_bcast / ret` is `jmp fmv_bcast`; (c) `.nomod` falls into `.say` | -12 / -12 | (a) read toast_say: equal for EVERY AX (AX != 0 with AL = 0 was already a no-op call). (b) read: fm_c_compress is reached only through fm_jmp/fm_docmd, which stamps FMD_ALL; between the stamp and `.done` run fmv_sync_x, clo_need, the image's verb, fm_cldrop, none of which writes `[fm_cmdchg]` (grep: four writers, above; the image's is on its CF = 1 arm) |
| 6 | `fm_clone_res` | no `push ax / push bx` round the verdict line (`mov al, CLA_DONE` after it); `cmp al, CLA_STOP / je / jb` for two compares, `%if` on the three codes | -4 / -4 | read clo_need, clo_call, modl_e_disp, clo_disp_x, clo_line: BX kept; a CLA_DONE is never the join's (cmz_jdisp returns CLA_LINE/CLA_JDONE only). AL in {DONE, STOP, ERR}: read both callers (fm_editkey filters LINE and JDONE; clo_saved returns DONE or ERR) |
| 7 | `fm_img_done_x` | `mov al, CERR_NOMOD` (was AX); `.arm` is `call fm_clone_go.arm7` (its `mov al, 7 / jmp fm_edit_arm`) | -3 / -3 | toast_say reads AL (`cbw`) |
| 8 | `fm_editkey` | `.replace` answers in AL (`mov al, 14` / `12`, `sub al, 12`); `.swap` re-arms through `call fm_c_format.swap`; `.text` reads fm_hasdot's new carry; `.term`'s NUL is BH | -5 / -5 | .replace: 13 -> 1, 'a'/'A' -> 2, else 0 - to be checked exhaustively (256 keys) against the base bytes |
| 9 | `fm_hasdot` | answers CF = 0 "has a dot" (the compares' own carry, no `stc`); new entry `.si` for a string at SI | -1 / -1 | two callers, both flipped; unicorn or model check owed |
| 10 | `fm_extkeep` | the old-extension search is `call fm_hasdot.si`; the append indexes `fm_ebuf+bx`, NUL from BH | -7 / -7 | model check owed (random names, 0..12 typed) |
| 11 | `fm_edit_seed` | BX index, NUL from BH | -2 / -2 | same model check |
| 12 | `fm_edit_commit` | `.fmt`: no `push si / pop si` round fm_settitle0 (SI is loaded by fm_toast_hdr before anything reads it; dskw_fmt_line_x reads AL, AH, DI); verdict line is `inc ax / shl al, 1` (AL = 0/1 from dskw_fmt_do_x -> 2/4) | -7 / -7 | read dskw_fmt_do_x: AL is `mov al, 0` or `mov al, 1` on CF = 0 |
| 13 | `fm_drag` | the row rides BX across fm_dgwait (`xchg ax, bx`, no reload); `call fm_dgmvx` (new: `call fm_dgmove` falling into fm_dgxor) twice | -6 (-9 +3) / -6 | read fm_dgwait's callees: evq_mup (flags only), the gfx lock pair, fm_linger, cw_task_yield - BX kept |
| 14 | `fm_dgwait` / `fm_dgabs` | `add ax, FM_DRAGMIN-1 / cmp ax, 2*FM_DRAGMIN-1` in line twice, fm_dgabs deleted; `.drag` is `.click`'s `ret` | -5 / -5 | equal for every 16-bit difference (argued; a 65,536-value check is owed). fm_dgabs had no other caller (grep kernel/ tests/ tools/ drivers/ apps/ boot/ kerndos/) |
| 15 | `fm_mw_1st` | `equ fm_dgwait.click` (an `stc / ret`) | -2 / - | only named by fm_armset's `mov bx` |
| 16 | `fm_dgdrop` | the paste is last and falls into fm_paste_res; `.out: ret` sits under the no-op's `jne .go` | -4 / -2 | read: every jump target unchanged; stkbalance owed (falls into a `push ax / push di` routine) |
| 17 | `fm_paste_res` | `.ask`: `mov al, 4 / cmp [di+FS_EDIT], al / jne / sub [di+FS_EDIT], al`, and its tail is `jmp short .out`; the re-list banks `[fm_vinst]` by two `xchg [fm_vinst], si` | -7 / -3 | read fmv_hload/fmv_here/fmv_load: SI is not an input and the ladder keeps it |
| 18 | `fm_edit_end` | modes 4..7 count down under a `cbw` (`sub al, 4 / dec ax / cmp al, 2 / dec ax`); `.pastegone`'s `xor al, al` gone (AL is the ladder's 0) | -3 / -3 | modes 0..8 walked by hand (in the note's text below); a 9-value model check is owed |
| 19 | `fm_repaint` | `xor bx, bx / xchg bx, [fm_tdirty]` | -1 / -1 | +~10 clocks a repaint |
| 20 | `fm_stage_name` | name copied by WORDS (8 turns), NUL by `mov [bx], cl`, type/size by four `lodsw` | -6 / -6 | per ROW: ~270 clocks FEWER (8 x ~60 against 16 x ~47; +17 for the `lodsw`s, -8 for the NUL). fdlg.inc and filecp.inc call it: contract unchanged (all registers kept) |
| 21 | `fm_draw_core` | file count in CX (`jcxz`, no bank); header cut as `cmp 76 / sub 68 / cmp 74 / sub 68`; `xchg ax, si`; kern_small's `.sbtn` takes the negative | -5 / -7 | fmv_get_dir keeps CX; checked by hand for cw < 76, 76..141, >= 142 |
| 22 | `fm_draw_rcore` | the grid holds the directory index in DI and the column in BP (one `mul` a ROW, not a cell); the list arm hands fm_draw_lrows its first row in DI | -26 / -26 | read: fm_cellxy, fm_draw_icon16, fm_stage_name, ct_font_width, fm_brun keep DI and BP (fm_draw_lrows already relies on it); both callers hold kentc_bp frames. ~130 clocks a cell faster |
| 23 | `fm_draw_lrows` | first row in DI (was `[fm_rlo]`); `fm_row16` for `mul`; size column's SI loaded once | -8 / -8 | ~100 clocks a row faster |
| 24 | `fm_sel_bar` | `call fm_row16` for `mov cx, FM_ROW_H / mul cx / call fm_rowy`; the icon arm takes x from fm_cellxy's CX | -8 / -8 | |
| 25 | `fm_cellxy` | byte multiplies, returns CX = x and AX = y; `%if` on the cell sizes | -2 / -2 | row < fit, col < cols: both far under 256 |
| 26 | `fm_row16` / `fm_rowy` | fm_row16 is the shift and falls into fm_rowy; `[fm_by1]` gone | -5 / -5 | `fm_by1` was `[fm_cy] + FM_ROW_Y0`, fm_rowy's own sum |
| 27 | `fm_scrollpaint` | y1 in BX by `fm_row16(0)`; the delta in SI across fm_lsel_bar; the exposed rows in AX/BX to the fill, DI to the painter | -22 / -22 | the expose arithmetic walked for d > 0 and d < 0; gfx_fill clobbers flags only (DI kept) |
| 28 | `fm_scroll_by` | `SKIPF2` for `jmp short .same` | -1 / -1 | |
| 29 | `fm_more_mark` | `lea bx, [si+FM_EDGE_RUL]` | -2 / -2 | |
| 30 | `fm_tiles` | `and al, 0xF8` | -1 / -1 | |
| 31 | `fm_many` / `fm_mzero` | the entry's CARRY picks scan or store (new `SKIPNC1`, a `jc` never taken, defined beside fm_menu_base in `.text`); no BX bank; no-claim test is `mov cx, es / jcxz` | -8 / - | read every caller: fm_many's read ZF only, fm_mzero's read no flag. kern_mega: loads a null selector into ES when there is no claim (legal; never used) - NAME `mega-msel`-class rows |
| 32 | `fm_mdraw` | `xor ax, ax / cwd / dec ax` | -1 / - | |
| 33 | `fm_mw_cnt` | two `inc dx` | -1 / - | `or` after it clears CF |
| 34 | `fm_draw_status` | `[fm_l2up]`/`FS_2UP` are 0 or 0FFh (no `neg al`); Delete's arm last, falling into `.fs_stat`; `.fs_swapc` is `call fm_cloline` | -6 / -6 | FS_2UP readers: two `cmp byte [fm_l2up], 0`; no host row reads offset 14 (grep). fm_cloline differs only where DISKOPS.DRV cannot be re-read: an EMPTY line where the stale buffer was drawn (see DEFECTS) |
| 35 | `fm_staty2` / `fm_stat_row` / `fm_stat_line` | the two entries load (inset, row offset) and the sums are written once; fm_stat_line's unreachable `call kentc_di` deleted; `jcxz`; one pad loop (`mov word [bx], ' '` cascades); NUL from CL | -20 / -20 | pad loop: model check owed (string lengths 0..47 x widths 0..47). +19 clocks a padded cell, under 0.5% of the line's own glyphs |
| 36 | `fm_szfig_k` | `mov dl, 25` (DX is 0) | -1 / - | |
| 37 | `fm_ultoa_x` | `or bx, ax` for `mov bx, ax / or bx, dx`; NUL from CL | -3 / -3 | model check owed (random dwords) |
| 38 | `fm_reloc` + `.bss` order | `[fm_vseg]` laid FS_VSEG bytes past fm_pool's end (eight words moved up: fm_vp, fm_vinst, fm_tdirty, fm_cmdwin, fm_delt, fm_dgidx, fm_dgwin, fm_shown), so the walk's sixth turn is the mirror; `%if` beside it | `.text` -10 / 0 | every `.bss` word that did not move shifted by an even distance; `.bss` size unchanged on every kernel |

SPEC.md moves with three of them (in the patch): 22's `FS_2UP` row, the
`fm_stat_row` sentence (60108), and 66's `fm_reloc` paragraph.

**Hot and warm paths touched**: none on t_hotpar's list. Per ROW of a Disk
window's list (H3): faster (items 20, 23). Per grid CELL: faster (22, 25).
The scroll (27): fewer memory round trips. The status line (35): +19 clocks
a padded cell. **No `int 13h` call added or removed**: no mount, listing,
read-ahead or FAT path is edited; item 17 changes how a word is banked round
`fmv_hload`, not whether it is called.

## IDEAS (priced or merely noticed, NOT in the tree)

1. **`fm_hdrrun`** (-6 every kernel, est.): `fm_hdrrun: call fm_pen8 / mov si,
   fm_hdrbuf` placed immediately before `fm_brun` (falls into it); fm_draw_core's
   header (`call fm_pen8 ... mov si, fm_hdrbuf / call fm_brun`) and
   fm_stat_line's tail become `call fm_hdrrun`. Cold/warm (once a header, once
   a status line). Nothing to prove but that DX (the row) survives fm_pen8.
2. **`fm_draw_core.badhdr`** (-1): `mov [di+2], bh` for `mov byte [di+2], 0` -
   BH is `[fm_lmok]`, 0 on that arm (`or bh, bh / je .badhdr`; fm_scat spends
   AL only).
3. **`fm_draw_lrows` name pen** (-1): `call fm_pen8 / add cx, 32-FM_PEN_X` for
   `mov cx, [fm_cx] / add cx, 32`. +~45 clocks a row (the row is ~370 faster
   from items 20/23).
4. **`fm_clone_res`: `fm_fmt_home` BEFORE `fm_edit_end`** (-6 more, est.):
   one CLA_DONE test instead of two. NOT byte-identical in a corner: with the
   sibling's title strip partly covered, wm_title_set falls back to
   wm_paint_dmg, which repaints the acting window clipped to the strip while
   its FS_EDIT is still 7 (the prompt, not the resting line) - transient, the
   caller's full repaint follows. WANTS THE OWNER if anyone wants it.
5. **`fm_paste_res`: say the FCPS_ERR toast before the re-list** (-2): drops
   the second `push ax / pop ax`. Changes WHEN the toast appears (before the
   mounts instead of after): visible timing, WANTS THE OWNER.
6. **`fm_editkey` `.swapgo`** (-1): the two `call X / jmp .out` arms as
   `mov bx, fm_fmt_go / cmp byte [fm_swapwho], 0 / je / mov bx, fm_clone_go /
   call bx`. Cold.
7. **`fm_editkey`'s near `jmp .text`** (3 bytes): ksp21 refused the re-layout
   (eight targets over 177 bytes); this pass took ~5 bytes out of the
   routine, so re-measure: still expected out of reach.
8. **`fm_draw_status` / `fm_stat_line` fall-through** (-1 est.): moving
   `.fs_st_swap` (48 bytes) in front of `fm_draw_status` would let `.fs_stat`
   fall into fm_stat_line (-2) at the cost of a near `jmp .fs_stat` (+1) and
   a label re-scope. `je short .fs_st_swap` sits at a displacement of 127 at
   the base: anything added between the ladder and it breaks the build.
9. **`fm_edit_end`'s four-way ladder as pure count-down** (-1 est.): needs the
   mode-6 block moved behind `.clonegone` and costs it a jump; priced equal.
10. **`fm_armset`** (kern_small `mov ax, 1`, kern_big the `shr`): nothing
    found; `cmp byte [fcp_busy], 0 / stc / jne` and its `cmc` twin are both 8.
11. **`fm_mfocus` / `fm_mto`**: `mov ax, 0FFFFh` (3) has no shorter form with
    ZF = 1 in hand; not taken.
12. **`fm_rclick_x`** (111 bytes): read once, no item found. Worth a second
    read: the `[fm_cxi_uto]` select (14 bytes, four spellings priced, all 14),
    the `push di ... pop di / pop dx / pop cx` bank.
13. **`fm_draw_core`'s kern_small button arm**: `cmp word [fm_cw], 76` twice
    and `cmp ..., 142` - hold cw in a register across `.sbtn` (est. -3 small;
    `.sbtn` and fm_brun clobber AX/CX/DX/BX, so SI or DI).
14. **`fm_fmt_ok`** (30 bytes): read, nothing found.
15. **`fm_mdelarm`'s `push ax` ... `pop ax`**: AL is always 3 there (only
    fm_c_delete enters); no cheaper reload exists (`mov al, 3` is 2).
16. **`fm_cfill`**: read, `push dx ... pop bx` priced against `mov bx, dx`
    with SI addressing: equal.
17. **`fm_szfig_k`'s `.step`** (DX:AX >> 10 by byte moves and two `shr/rcr`):
    read, not priced against a loop; the decimals' `mov byte [di], '.' / inc
    di` then `mov [di], ax` could be one word store of '.' and the tens if the
    digits are staged differently (est. -1).
18. **`fm_mbit`**: `mov bx, ax / mov cl, 3 / shr bx, cl / mov cl, 7 / and cl,
    al / mov ch, 1 / shl ch, cl` - read, nothing found.
19. **`fm_mset`'s loop**: calls fm_mbit and fm_mdiff per entry (up to 1,024):
    a speed lead, not bytes - hoisting the DS lend out of the loop would save
    ~90 clocks an entry; not priced.
20. **`fm_mods`**: read; nothing.
21. **`fm_toast_si`**: read; nothing (the `push ds / pop es` bracket is
    toast_show's contract).
22. **`fm_sayerr` preserves FLAGS and every register** (toast_say does): a
    caller that banks round it is banking for nothing - `fm_edit_commit.bad`
    (`call fm_sayerr / jmp short .done`) already does not. Sites outside this
    half were not swept (files-a, diskmut).
23. **`fm_newwin`**: `cmp word [fdlg_blk], 0 / jne fm_nw_full` (new since the
    last pass) - no shorter test found.
24. **`fm_c_dlg`**: read; the kern_small arm (`mov di, fm_img_done_x`) and
    kern_big's `xchg ax, di` are already minimal.

## REFUSED

* **`fm_edit_end`: `dec ax` rungs without the `cbw`** (-2 more): `dec ax`
  tests all of AX and AH is not 0 there (AX is `[fdlg_blk]`, a pool address
  or `[fm_swapwho]`'s word) - built, caught by reading, fixed with the `cbw`.
* **`fm_stage_onam`'s `[fm_odir]` as 0/0FFh** (-1): `fm_mw_cnt` ORs it into a
  count's bit 0.
* **`fm_hasdot` without its AX bank** (-2): fm_editkey's `.text` stores AL
  (the '.') after it.
* **`fm_cellxy` / `fm_sel_bar` keeping `mul r16`**: nothing reads DX = 0 out
  of it, so the byte form stands.
* **`fm_c_compress`: say the verdict before the drop** (no bytes; priced equal
  to item 5's order and it would send `.nomod` through fm_cldrop).
* **`fm_stat_row` as `SKIP` over fm_stat_line's load**: no 8086 opcode skips
  three bytes without writing memory or AX.
* **`fm_rowdiv` / `fm_div80` re-laid to drop `jmp short fm_div`**: every order
  moves the jump rather than deleting it.
* **`fm_repaint`'s `and word [si+W_FLAGS], ~WF_STALE`**: the byte form is the
  same four bytes (W_FLAGS is at +0).
* **`fm_dgmove` / `fm_dgxor` merged outright**: desksc.inc (DESK.DRV) reaches
  each by name through `wm_cbd`.
* **A 1-byte pad to make this file's `.cold` delta even**: every hot `.cold`
  routine is in front of files.inc; the merged tree's parity is the
  coordinator's to read.

## READ / NOT READ

Read closely, with the listing (`nasm -l`) beside the source, every routine
from `fm_menu_base` to the end of files.inc: the tables (`fm_menu_base`,
`fm_keytab`, `fm_jmp`, the `fm_ctx_*` descriptors), `fm_oncmd_x`, `fm_sel_ok`,
`fm_docmd`, every `fm_c_*` body, `fm_arm_sel`, `fm_mdelarm`, `fm_fmt_ok`,
`fm_fmt_home`, `fm_fmt_go`, `fm_cloneok`, `fm_clone_go`, `fm_c_compress`,
`fm_toast_hdr`, `fm_saycl`/`fm_sayerr`, `fm_clone_bad`/`fm_cldrop`,
`fm_cloline`, `fm_clone_res`, `fm_imgcall`, `fm_c_mount`/`unmnt`/`wimg`/`dlg`,
`fm_img_done_x`, `fm_c_clip`, `fm_mw_rec`, `fm_armset`, `fm_dgarm`, the paste
commands, `fm_newwin`, `fm_c_up`/`root`, `fm_vflip`, `fm_rclick_x`,
`fm_editkey`, `fm_hasdot`, `fm_edit_commit`, `fm_drag`, `fm_dgwait`,
`fm_linger`, `fm_dgmove`, `fm_dgxor`, `fm_dgdrop`, `fm_paste_res`,
`fm_stage_onam`, `fm_edit_arm`/`seed`, `fm_extkeep`, `fm_edit_end`,
`fm_cfill`, `fm_repaint`, `fm_draw_icon16`, `fm_stage_name`, `fm_draw_core`,
`fm_draw_rcore`/`rows`, `fm_more_mark`, `fm_2line`, `fm_draw_lrows`,
`fm_sel_bar`, all of the multi-selection (`fm_misin` .. `fm_mw_del`),
`fm_status_only`, `fm_scroll_by`, `fm_scrollpaint`, `fm_draw_status`,
`fm_stat_line`, the small openings (`fm_cellxy` .. `fm_scat`), `fm_kbfig`,
`fm_szfig_*`, `fm_utoa`, `fm_ultoa_x`, the `.bss` block, `fm_reloc`, and all
of `dskwin.inc` (one 512-byte buffer and its pad in `.lowbss`: nothing to
take, as ksp21 found).

Read ONCE only, and worth a second pass by a successor: `fm_rclick_x`,
`fm_armset`, `fm_fmt_ok`, `fm_szfig_k`'s `.step`, `fm_mset`/`fm_mto`,
kern_small's arms of `fm_draw_core` and `fm_rclick_x`, and kern_mega's FAT32
arms (`fm_szfig_free`, the `OS88_FAT32` hunks of `fm_dgdrop`, `fm_c_up`,
`fm_fmt_home`).

NOT read (files-a's): everything above `fm_menu_base`, except the callees
whose contracts the items lean on (`fm_ncpy`, `fm_owed`, `fmv_get_dir`,
`fmv_hload`/`fmv_load`'s head, `fm_count`, `fm_settitle0`, `fmv_sync_x`'s
tail).

## WANTS THE OWNER

None taken. Two ideas would need the owner (IDEAS 4 and 5): 6 and 2 bytes
for a transient repaint difference and an earlier toast.

## WANTS AN ABI BREAK

None found in this half.

## CROSS-FILE

* **files-a** (`files.inc` line 262, a comment): `FS_2UP` is "non-zero
  (0FFh)", no longer "1" (item 34). Comment only.
* **files-a** (`fm_layout`): if it clamped `[fm_nch]` to 16 where it stores
  it, fm_draw_lrows' `cmp bx, 16 / jae .lname` (5 bytes) could go: fm_name's
  17th byte is already the NUL fm_stage_name stores.
* **m-disk** (`compress.inc` 1588, DISKOPS.DRV's `cmz_verb.none`): `mov byte
  [fm_cmdchg], FMD_NONE` is redundant - the resident `fm_c_compress` leaves
  through `fm_nw_none`, which stores it, on every CF = 1 answer. -5 in the
  image (unpacked).
* **m-disk** (FORMAT.DRV's `dskw_fmt_do_x`): its CF = 0 answer `AL = 0 or 1`
  is load-bearing in `fm_edit_commit` now (item 12: `(AL + 1) * 2` is the
  verdict line's number). The header already documents it.
* **core** (`kernel.asm`'s SKIP bytes): `SKIPNC1` (`db 0x72`, a `jc` never
  taken where CF = 0 is proved) is defined in files.inc beside `fm_menu_base`
  because kernel.asm is not this agent's; it belongs with `SKIPCY1`.
  `tools/stkbalance.py`'s DATA pattern names only five of the SKIP macros.
* **coordinator**: this branch's `.cold` delta is ODD (-205) on kern_big from
  `fmf_files_open` to the end of `.cold`; no t_hotpar routine is behind it.
* **wm** (`wm_title_set`): takes AX = 0 to mean "keep W_TITLE" - fm_fmt_home
  now makes that 0 with `cbw` off fm_ncpy's NUL.

## ROWS TO RUN (named, not run)

The commands and their repaint (1, 5): `fmcommit`, `lzcomp`, `czto`,
`navcalls`. Delete of a set (2, 33): `msel`. Format and its verdict (3, 4,
12): `fmtpair`, `fmtreach`, `fmtlow`, `fmrefuse`. Clone, Write Image, the swap
prompt (6, 7, 8, 34): `diskclone`, `wimgtrip`, `fdswap`, `imgmount`. The
editor (8-11, 18): `fmcommit`, `fdlgsmall`, `fdlgchsmall`, `fcproom` (the
replace question's three answers). Drag and drop (13-16): `dragui`,
`deskdrag`, `desksc`, `msel`, `autostart` (fm_dgdrop's Alt test). Paste (17):
`fcpcopy`, `fcpapi`, `fcpsmall`, `fcproom`, `clipkeep`, `hddcp`. Painting
(19-26, 29, 30, 35-37): `glyphcost`, `icoclip`, `bigdir`, `bigvol` (the size
column and the status line's figures), `fmarrows`, `fmbtn`, `dispfit`,
`modstr` (the status line's padding), `imgmount`, `rdicon`, `icoshed`, and
the `disp*` rows. Scrolling (27, 28): `fmthumb`, `sbar`, `sbardlg`, `wheel`,
`fmarrows`, `vesa` (fm_scrollpaint's blit). The multi-selection (31, 32):
`msel`. Compaction with Disk windows open (38): `regmove`, `heapcheck`,
`cmemmove`, `smallfrag`. kern_small: `smalllaunch`, `small128`, `shedrelist`,
`fdlgsmall`. kern_mega: the `mega-*` twins of the above in
`tests/megaport.txt` (`mega-diskclone`, `mega-fcpcopy`, `mega-bigvol`, ...),
`megacurdisk`, `fat32big`. Host: `hotpar`, `stkbalance`, `toast`, `canary`,
`asmrules` (fast tier).

## DEFECTS FOUND

* **`fm_draw_status.fs_swapc` drew a stale line when DISKOPS.DRV could not be
  re-read** (mode 6 step 1, the cloner's): it called `clo_call` bare, and on
  CF = 1 DI is untouched, so `fm_staty2` drew whatever the previous line left
  in `fm_hdrbuf` - the failure `fm_cloline`'s own header describes and the
  two-line arm beside it already avoids. Not reachable while step 0's
  `mod_need` holds the image (it does, until `fm_edit_end`); found by reading.
  Fixed inside item 34 (`call fm_cloline`, which is also 2 bytes smaller): on
  the reachable path the bytes drawn are identical.
* Method: a `dec ax` ladder under a byte load needs AH = 0 (REFUSED, first
  line) - assembled, and would have run wrong.
