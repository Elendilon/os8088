# ksp25 agent "m-cpw" - CPWIDE.DRV, the wide Control Panel's face

## LANDED (by the landing agent; this section wins over what follows)

All of IN HAND (1-21) is committed as one batch. No harness: every hunk was
re-read against its callers (the entry's registers, `os88ui_fire` takes none,
`cpw_dwant` / `cpl_free` keep AL, the shared clamp ends in a bare `ret`), so a
LOOK at the wide panel's pages is owed beside the rows. Gates: `make`, `make
emu`, `make mega`, stkbalance 0, ovlchk, checkdocs. No resident byte moves.

| CPWIDE.DRV | image | file (packed) |
|---|---:|---:|
| kern_big | 30,096 -> 29,768 (**-328**) | **-192** |
| kern_emu | **-328** | **-172** |
| kern_mega | **-328** | **-197** |

Kernel size pass 25, MODULES. The [brief](BRIEF.md) gave this agent
CPWIDE.DRV (`.modv` / `.modvb`): `kernel/cpwide.inc`, `cpw_bak.inc`,
`cpw_drv.inc`, `cpw_thm.inc`, `cpw_vid.inc`, `cpw_wal.inc`, `cpwkit.inc`,
`cpwfmt.inc` and `tools/cpwdat.py`. kern_big, kern_emu and kern_mega carry
the module; kern_small assembles none of it. Base `f04724c0a`.

**This is the CHECKPOINT form of the note** (the owner's instruction,
2027-01-01): written so another agent can take the area over cold. The
sections TAKEN and IN HAND are brought up to date by the commits after it.

## THE FINDING THAT CHANGES HOW THIS MODULE IS MEASURED: E8

Read this before measuring anything in this module (or any module with a
bss tail).

The packed file is written by `tools/os88lz.py` with the near-call filter
(`bcj_encode`, SPEC.md 20.13.9): **every `E8` byte, opcode or not, has the
two bytes after it rewritten** by adding its position. A working-area
variable is addressed `[es:cpw_wa + n]`, a 16-bit displacement, and
`cpw_wa` is the image's END (its bss tail). So when a variable's address has
the LOW BYTE `E8`, every instruction that names it has its displacement's
high byte and the next opcode byte turned into position-dependent noise,
and each such reference costs 2 to 4 packed bytes.

Which variable sits at `xxE8` depends on the image's LENGTH - so every byte
saved slides a different variable onto it. Measured here: with 100 bytes
out, kern_mega's `CPV_ASEL` (about 15 references in the Display page) landed
on `70E8h` and the file grew 43 bytes across dozens of unrelated routines,
while kern_big's fell 29 for the same source change. **That is the "lz4
noise" the earlier passes' notes record** (vsp1's REFUSED 2 to 5 are each a
one-byte image saving "that packed +1 or +2 on kern_mega": with an image
shifting by one byte at a time, most of those readings are this effect and
not the item).

At the base the module is LUCKY: on all three kernels the `xxE8` addresses
fall in the string buffer's interior, the icon staging buffer and `cpw_tp`
(`/home/user/ksp25/scratch/m-cpw/e8.py <image> <map>` prints them).

Relative to `cpw_wa`, the working area is hot (named directly, often) at
offsets 0..32 (OX, OY, CW, CH, WIN, ES0, the status cache, the kit's
scratch), 144 (`CPW_W_STR`'s base), 240..336 (the page block and the kept
bytes), and cold in 32..144 (the list's entries), 146..240 (the line's
interior) and 336 on (the icon buffer, then `cpw_tpe` / `cpw_tpm` /
`cpw_tp`). **The bss tail's order is `cpv_tlab` (24, cpw_vid.inc is
included first), `cpw_dseg` (2, fourteen references), `cpw_wa` (848),
`cpw_tpe`, `cpw_tpm`, `cpw_tp`.** The `E8` address is at `cpw_wa +
((0E8h - cpw_wa) & 0FFh)`: with N bytes out of the image that is offset
`(178 + N) mod 256` on kern_big, `(160 + N)` on kern_mega and `(182 + N)`
on kern_emu, and offset 254 is `cpw_dseg` itself. All three kernels are
cold for **N mod 256 in [0,58) and [128,218)**.

What this agent does about it:

* **Measures E8-neutral.** `/home/user/ksp25/scratch/m-cpw/m.py` (run from
  the worktree's root; `big mega emu`, `--snap` to copy the sources first,
  `--save x` to set the reference, `--raw` for the tree as it ships) puts a
  dev-only pad in front of `cpw_wa` through an overlay copy of `cpwide.inc`
  so that `cpw_wa`'s low byte is always `78h` (the `E8` address mid-list),
  and subtracts the pad from the image figure. E8-neutral, packed deltas
  are close to additive: the base reads 19,849 / 19,872 / 19,841 (big,
  mega, emu) against the shipped 19,851 / 19,872 / 19,843.
* **At the END of the work, parks E8 for the shipped layout** - not built
  yet, see IDEAS 1. It costs no byte: it is an ORDER of the bss tail.

## BASE

| CPWIDE.DRV | kern_big | kern_mega | kern_emu |
|---|---:|---:|---:|
| image (with its 1,140-byte bss tail) | 30,096 | 30,114 | 30,092 |
| packed file, as shipped | 19,851 | 19,872 | 19,843 |
| packed file, E8-neutral | 19,849 | 19,872 | 19,841 |

The claim is the image to the 512-byte granule: 30,208 on all three. It
moves a granule at an image of 29,696 or less: **400 bytes out on kern_big,
418 on kern_mega, 396 on kern_emu.**

## TAKEN (committed)

None yet at this checkpoint. Everything below is IN HAND.

## IN HAND (in the tree, NOT committed, NOT gated)

The whole working diff is saved at
`/home/user/ksp25/handoff/m-cpw-wip.patch` (against `f04724c0a`; it applies
with `git apply`). It ASSEMBLES on kern_big and kern_mega (`m.py`), nothing
else has been run: no `make`, no stkbalance, no SPEC.md edit. Measured
E8-neutral up to the hunk before last: **image -226 big / -224 mega, packed
-133 / -134**. The hunks, with what is left to prove for each (every one
was written from a full reading of the routine and its callers; "read"
below means the callers named were read):

1. **`cpw_edge` makes the point content-relative for a release as it
   already did for a drag** (`cpwide.inc`), and `cpw_thm_up`, `cpw_bak_up`,
   `cpw_wal_up`, `cpd_rel` (both arms) and `cpv_up` lose their own
   `sub cx, [es:CPW_W_OX]` / `sub dx, [es:CPW_W_OY]`. -60 image, -9/-8
   packed. Read: the five are reached only from `cpw_edge .up`; the KGO hop
   and `cpd_btn` keep CX/DX. **Left: their header comments still say "the
   SCREEN point" for the release** (cpw_thm.inc, cpw_bak.inc, cpw_wal.inc,
   cpw_drv.inc `cpd_rel`, cpw_vid.inc `cpv_up`) - fix them with the commit.
2. **One `os88ui_fire` for every page's release**: `cpw_edge .up` fires
   before the Display test, `cpv_up` loses its own `CPWC os88ui_fire` and
   its `call cpw_org` (`cpw_edge` ran it). -9 image. Read: `cpv_up` has one
   caller; `os88ui_fire` returns in AX what `os88ui_armed` gave.
3. **The Backup page's buttons keep only their TOP in the page block**
   (`cpw_bak.inc`): `CPWB_B0`/`CPWB_B1` are words, `cpwb_btn .rect` makes
   the rect (left, width and height are constants), `cpwb_group` stores one
   word and calls `.rect`. `CPWB_NY`/`CPWB_NW` moved to +28/+30. -32 image,
   -24/-29 packed. Read: nothing outside cpw_bak.inc reads the block
   (`tests/cpbakwide.py` reads pixels). The button path now also leaves the
   `shl si, 1` flags across a `mov` (no flag written).
4. **`cpw_ev` stores the caller's ES through AX** (`mov ax, es` before
   `PUSH_CSDATA`, `pop ax / push ax` after): no `mov di, sp`. -3. Read:
   `mega_csdata` keeps AX and the flags. DI now reaches the handlers as it
   came in (it was SP): no handler reads it.
5. **`cpw_tbuild` written in at `cpw_open`**, its one caller: no
   call/ret, no four saves. -12.
6. **`cpw_dall` saves nothing**: both its users end the event with it.
   -4.
7. **`cpw_org` stores OX, OY, CW, CH with `stosw`** (a `cld` first; DI
   spent). -8. Read: no caller holds DI across it (cpw_paint, cpw_click,
   cpw_edge, cpw_key, cpw_tick, cpw_listev, cpw_bak_ev, cpv_tick).
8. **The page list's entry is `+0 = 80h|heading or the record`** (the
   record was at +1 behind a 0): `cpw_lbuild .put/.row`, `cpw_list`,
   `cpw_lrow`, `cpw_click .hit`, `cpw_lfind` (which also stops saving CX);
   `cpw_lbuild` stops saving SI, forms the hide bit with two `xchg`, and
   uses `inc ax` / `inc cx`; `cpw_list .head` is `shl al, 1 / cbw`. About
   -30. Read: every reader of `CPW_W_LIST` is in cpwide.inc; no test reads
   the working area. A record is under 80h (`cp_sel` < CP_ITEMS + classes).
   **Left: SPEC.md 135.5.1 if it states the entry's bytes.**
9. **`cpw_hdr`: the dead `push cx` / `pop cx`** round the driver line's
   copy (CX is loaded at `.lr`). -2.
10. **`cpw_page` clears `CPW_D_ON` once** for every page that is not the
    Drivers list, and dispatches Display and Wallpaper after it;
    `cpw_wal_paint` loses its two clears and the `.vid` block goes. -10.
    Read: `cpw_wal_paint` has one caller; `cpw_dwant` answers CF = 1 for
    Wallpaper; AL survives `cpl_free` and `cpw_dwant` as before.
11. **`cpw_lit` is `cmp / mov / ret`** (-2) and **`cpw_listev` ends in
    `cpw_select.hdr`** (-5).
12. **A thumb drag's two edges are written in at `cpw_edge .thumb`**;
    `cpk_tbdrag` / `cpk_tbdrop` go from cpwkit.inc. -10. **Left: SPEC.md
    135.5's table row for `cpk_tbdrag` / `cpk_tbdrop` (line ~272693) and
    `docs/HOW-CPWIDE-WAS-BUILT.md:202` must say the edges are `cpw_edge`'s.**
13. **`lea` for a copy and an add** in `cpk_band`, `cpk_tabs` (six sites;
    its `.sk` is `cs lodsb`), `cpd_btn`, `cpd_paint`. About -17. No flag of
    the replaced `add` is read (each is followed by a call or a `mov`).
14. **`cpk_tbrows`: one `.rect`** for the damage test and the blank row's
    fill, `.vis` written in. -9. **`cpk_tbclick`: its exits sit after the
    tests**, so four near `jcc` are short. -11.
15. **`cpt_card` keeps the card's number in DL and on the stack**
    (`CPT_CI` is gone from the page block). About -10. Read: `cpt_rowp`'s
    `mul ah` leaves DX; `cpt_elems` is stack-balanced.
16. **`cpw_thm_click .pre` uses the AX and BX it already has** (-9) and
    its `.r` sits mid-routine (two near `jcc` short, -5 est.). **Left: the
    `%ifndef WM_ANIM` arm puts `.eff` on `.r` - assemble a `NOWMANIM`-style
    knob build if one exists (`grep -n WM_ANIM Makefile`).**
17. **`cpd_row` keeps the drv_tab row on the stack** (`CPK_S_I` unused
    now: delete its `equ` in cpwkit.inc) and compares its box's id with
    `[os88ui_armw]` directly. About -16. Read: the pushes are all popped
    before `mov bp, sp / mov ax, [bp+12]`.
18. **`cpd_det`**: `SKIPCX2` over `xor al, al` (CX is loaded on every arm
    below), and the 'Memory: ' prefix through `cpw_strcat`. -10.
    **`cpd_btn`**: `cbw / xchg ax, bx`. **`cpd_lean`**: `cmp ..., 1 / cmc`.
19. **`cpd_click` laid out table, `.r`, buttons, tabs**: six near `jcc`
    short. About -18 (NOT measured yet: the measurement was running at the
    checkpoint).
20. **`cpd_ground` moved into cpwide.inc in front of `cpw_wfillr`**: its
    `jnc cpw_fill` is short. -3 (not measured yet).
21. **`cpv_build` ends in `jmp cpd_build.clamp`** (the two tables are one
    block, pinned by an `%if`). -18 image; packed expected about 0 (not
    measured yet) - **drop it if the packed file grows on either kernel.**

To finish: measure 19 to 21, fix the comments of 1 and 12, SPEC.md for 8
and 12, then gate (`nice make -j1`, `emu`, `mega`; `tools/stkbalance.py`
over the seven files base against tip; `checkdocs`), then IDEAS 1.

## IDEAS (everything priced or noticed; est. = estimated image bytes)

All paths here are cold or warm (a press, a drag, a page paint); none is on
a hot list. "Packed" must be measured E8-neutral.

1. **PARK E8 for the shipped layout** (no byte of image; measured cost of
   NOT doing it at this tip: +7 packed on kern_big, +4 on kern_mega, about
   +27 on kern_emu against the E8-neutral figure). With N = 328 out
   (N mod 256 = 72) the `E8` address is `cpw_wa + 250` on kern_big (the
   page block's sixth word), `cpw_wa + 232` on kern_mega (the line's
   interior: cold) and `cpw_wa - 2` on kern_emu - **`cpw_dseg` itself**,
   fourteen references. Two single moves were priced on paper and both are
   WORSE (`cpw_dseg` to the end puts kern_emu's on `CPW_W_OX`; `cpv_tlab`
   to the end puts kern_mega's there). What works is an ORDER of the whole
   tail in which every hot byte sits in one residue band and a wide cold
   block starts the tail. From the bss start the `E8` bytes are at offsets
   20 (kern_big), 2 (kern_mega) and 24 (kern_emu), plus 256 k, and each
   moves up by one for every further byte saved. So: make the working area
   the tail's FIRST thing and the LIST its first 112 bytes - `cpw_wa` =
   list (112), then OX..KIT (32), the page block (80), the kept bytes
   (16), the line (96), the icon buffer (512) - with `cpw_dseg` INSIDE the
   zeroed area's hot band (store it in `cpw_open` AFTER the `rep stosw`,
   not before), then `cpv_tlab`, `cpw_tpe`, `cpw_tpm`, `cpw_tp`. Hot
   residues are then 112..246 and the three kernels' `E8` bytes are cold
   from 12 bytes of growth to 88 more bytes of saving. It needs every
   `CPW_W_*` equate renumbered (they are all `cpw_wa + n`, in cpwide.inc's
   head), `cpw_dseg`'s own `%if`s, and SPEC.md 135.5.1's offset table
   (line ~272730). Check with `m.py --raw big mega emu` against `m.py`'s
   neutral figures, and `e8.py`.
2. **A robust E8 fix** (WANTS THE OWNER 1): a pad in front of `cpw_wa`
   computed at assembly (`resb ((78h - ($ - $$)) & 0FFh)`-style, from
   `.modv`'s own `$ - $$`), so no future edit can slide a hot variable onto
   E8. Costs 0..255 zero bytes of image (0 packed, 0 RAM unless it crosses
   the 512 granule).
3. **The arm word read and written directly** (`os88ui_arm` = `mov
   [os88ui_armw], ax`, `os88ui_armed` = `mov ax, [os88ui_armw]`; DS is the
   kernel's): 7 sites, -14 image and about 300 cycles saved per site (no
   KGO hop). Measured +3/+6 packed (raw, before the E8 finding): re-measure
   E8-neutral; if it still packs larger it is WANTS THE OWNER 2. One site
   (`cpd_row`) is already in hand as part of 17.
4. **`cpw_edge`'s `cmp byte [cp_sel], X` chains with the record in BL**
   (BX is free after `pop bx` / `cmp bh`): `mov bl, [cp_sel]` then `cmp bl,
   X`, est. -4 per chain (drag, up). vsp1 DEFERRED 2.
5. **A page vector table** for Display / Theme / Backup / Wallpaper
   (record, paint, click, drag, up: 9 bytes a page) and one finder, in
   place of four chains of `cmp [cp_sel] / je far` (10 bytes an arm, 15
   arms): est. -50, but a scan of up to four rows on every drag event
   (about +100 cycles): price the drag before taking it.
6. **The three pages' button edges are one shape** (`cpt_edge`,
   `cpwb_edge`, `cpl_edge`: `sub ax, CPW_ID0 + 1 / cmp ax, n / ja .r / mov
   si, geo / mov bp, btn / jmp di`, 24 bytes each after hunk 1): a table
   (record, geo, btn, action) and one body, est. -20 to -30. The Theme
   page's third control (the animations box) is the irregular one.
7. **`cpw_small` moved in front of `cpw_paint`** so `jb cpw_small` is
   short: -3. It needs a `ret` in short reach for its `jnc cpw_big.r`
   (`cpw_sty2`'s).
8. **`cpw_status`**: SKB and SLD stored with two `stosw` (est. -2); the
   `push ax / call / mov cx, ax / pop ax` round `mmf_osapi_mem_avail` as
   `mov cx, ax / call / xchg ax, cx` (-1) ONLY if that far routine keeps CX
   (`mem_rank_top`, `mem_avail_lvl_x`: not read - compress.inc's comment
   says it returns something in BX).
9. **`cpv_rbox`**: `push ax / mov si, cpv_s_vbe / call cpw_strcat / pop ax
   / push ax` - the `pop ax / push ax` is a no-op (`cpw_strcat` keeps AX):
   -2.
10. **`cpwb_note` (cpw_bak.inc)**: load `[es:CPWB_NW]` into DI once and
    `mov cx, di` (`cpw_fill` keeps DI): -3. **`cpw_bak_paint`**: `mov ax,
    [es:CPW_W_CW] / sub ax, 9 + CPWB_TX + 7` for `call cpt_r9 / mov ax, cx
    / sub` (-1); the `xor di, di` before the third group is dead (the
    button path leaves DI = 0) (-2); `CPWB_NY` from the group's BX out
    (`lea ax, [bx - 28]`) so `cpwb_group` need not keep DX (-3).
    **`cpwb_group`**: its paragraph loop bottom-tested (every record has a
    paragraph) (-2), and the `mov cx / mov ax / xor bl, bl` hoisted out of
    it (0 bytes, fewer cycles).
11. **`cpwb_note` as one left fill and `cpv_srow`** (the Display page's
    ROW: two rows of paper, the run, two rows, the columns past the cells):
    est. -40. The picture is pixel for pixel the same and the primitive
    count is the same (five), but the four fills are cut differently (the
    4x2 corners move from the fills above and below to the left one) and
    drawn in another order. The brief says "the same drawing calls in the
    same order": WANTS THE OWNER 3.
12. **`cpd_tabs` and `cpd_click .tabs` walk the category labels** instead
    of reading `cpd_cn` (8 pointers, 16 bytes): a skip loop for a category
    with no tab. Est. -10 net. Both could then share one "step past a tab"
    routine (`add cx, 8 / cs lodsb / or al, al / jnz`), est. -6 more.
13. **`cpd_hdr`'s heads as `db cell, 'text', 0` records** ended by a byte
    over 7Fh, copied with `cs lodsb`: est. -7 ('Memory' is then its own
    copy, not `cpd_n6`: count it).
14. **`cpd_ckhit`'s two exits as `CLC_OR_STC`** (-1); **`cpt_hit`'s** (-2;
    vsp1 REFUSED 5 on a +1 packed reading on kern_mega - re-measure
    E8-neutral).
15. **`cpd_paint`**: `xchg ax, dx / mov ax, CPD_RH / stosw` for `mov word
    [es:di], CPD_RH` (-1) and `mov word [es:di + 6], cpd_row` for the
    absolute store (-1).
16. **`cpt_card`'s `cpt_nm` / `cpt_ntw`** (16 bytes) from a walk of the
    four consecutive names: est. -4 (vsp1 DEFERRED 3; +1,000 cycles a card
    at most, under 1% of the page).
17. **`cpw_lbuild .put`'s `cmp cl, CPW_LMAX / jae`** (5 bytes): 26 entries
    are the most a 520-row window lays out (3 headings + 23 rows of 20
    under the status line), under CPW_LMAX = 28. Provable with an `%if`
    over CPW_H2, TITLE_H, CPW_STH, CPW_RH, IF the window is never taller
    than CPW_H2 (check `vid_switch`'s re-fit and whether the panel can be
    sized by hand). -5.
18. **`cpw_stage`'s bound** (`mov cx, CP_SBUF - 1` / `loopnz` / the closing
    store, and its CX save): every string staged is one of this image's
    own constants, the longest 12 characters against 27. -8, but it takes
    away the guard for a future label: needs a build-time length check per
    label, or leave it.
19. **`cpw_recicon`'s class chain** as a table (vsp1 DEFERRED 4): priced
    here at 26 bytes against 25 - no.
20. **`cpw_rtab`'s icon pair**: the 16x16 slot and the 32x32 index are the
    same number for every static record but Wallpaper (24 / 13). If
    `tools/cpwdat.py` gave the Wallpaper header the 16x16 slot's number
    (or the 32x32 block a hole), one byte a row would do: est. -9 and a
    change to CPWIDE.DAT's order (measure the DAT packed).
21. **`cpw_iplan`'s loop `jb .g` is a near pair** (the body is 145 bytes):
    19 bytes out of the body would make it short (-3, and 3 clocks a turn
    faster). The owner's measured path: cycle-neutral only.
22. **`cpk_btns`'s four stores into `os88ui_krect`** and **`cpk_tbsb`'s
    three copies into `os88ui_ksb`**: no shorter form found (ES is the
    view, DS the kernel's; a `movsw` run needs both swapped).
23. **`cpw_hdr` and `cpw_small` fill their ground and then draw on it**
    (the strip's white and the icon and two runs; the whole content and one
    run): each pixel under the text is written twice. A defect against
    Performance rule 2 more than a size item; the fix is spans round the
    runs (more bytes). Not touched.
24. **The other relaxed `jcc`s** (`os88rdiff`'s `relaxed`, or the `7x 03
    E9` signature in a listing; 49 at the base): `cpw_page`'s, `cpw_click`'s
    and `cpw_edge`'s page dispatches (ideas 4 and 5); `cpl_load`'s `jc
    .nodir` / `jae .done` / `jc .end` (a re-layout with the error tail in
    the middle, est. -9); `cpl_info`'s `je .unk` (-3); `cpv_up .act`'s `je
    cpv_test` / `je cpv_revert` and `cpv_drag` / `cpv_test`'s `cpv_up.r`
    (a nearer `ret`, est. -9); `cpv_rbox`'s `jnc cpv_kbox` (-3 if
    `cpv_kbox` is laid before it).
25. **A "skip one image string" routine** (`cs lodsb / or al, al / jnz /
    ret`, 7 bytes) for the six inline skips (cpwb_group x2, cpk_tabs,
    cpd_tabs, cpd_click, cpk_tabhit): -3 a site on paper, but six identical
    6-byte runs are what lz4 folds best - expect the file to grow.
26. **CPWIDE.DAT**: not looked at this pass beyond reading
    `tools/cpwdat.py`. vsp1 REFUSED 7 measured four re-orderings (all
    larger). Note that the DAT's own bytes hold NO `E8` at the base (`e8.py`
    prints "in dat: 0"), so the filter does not hurt it today; a new icon
    could change that, and `cpwdat.py` choosing each icon's key to avoid
    `E8` bytes would be the fix.

Rough total of the unbuilt ideas that look sound: **about 90 to 130 bytes
of image** without 5, 6 and 11, about 200 with them. With what is in hand
(about -270 once 19 to 21 are counted) the granule (400 / 418 out) is in
reach only with 5, 6 and 11.

## REFUSED

1. **Inlining the arm word at `os88ui_arm`'s five sites alone**: -10
   image, +3 big / +6 mega packed (raw measure; see IDEAS 3 for the
   re-measure owed).
2. **A shared "content to screen" routine** for `cpk_btns` and
   `cpt_elems .gray` (vsp1 REFUSED 6 without `cpw_fill`): the two 20-byte
   runs are an lz4 match already; not built.
3. **`cpw_rtab`'s description pointers as a walk** of strings in record
   order (-10): up to 12 ms on every header paint. Speed.
4. **`cpw_close`'s template as four word stores or a table copy**: 24 and
   no better (a `cs:` `rep movsw` is not allowed).
5. **`cpw_open`'s four `cp_tpl` stores through `stosw`**: 13 against 14
   with an ES = DS load; not worth the new ES assumption.
6. **`cpd_row`'s lean memory x as a `CPD_XA` slot**: -6 in the row, +4 in
   `cpd_paint`, and the page block has no two spare bytes under `CPD_ROWS
   + DRV_MAX` (kernel.asm's guard).
7. **Inlining `cpw_iplan` in `cpw_icond`** (-4): two forward `jcc` over
   230 bytes would relax (+6).

## READ / NOT READ

* **Read in full, every routine with its callers**: `cpw_bak.inc`,
  `cpwkit.inc`, `cpwide.inc`, `cpw_thm.inc`, `cpw_drv.inc`, `cpwfmt.inc`,
  `tools/cpwdat.py`.
* **Read in full ONCE, not yet mined routine by routine**: `cpw_vid.inc`
  (2,169 lines - the largest file; only its edges, `cpv_build`'s tail and
  `cpv_rbox` were priced) and `cpw_wal.inc` (1,322 lines; only
  `cpw_wal_paint`'s head and the edge glue). **A successor should start
  there**: `cpv_ctl1`, `cpv_rect`, `cpv_hit`, `cpv_ctlok`, `cpv_prevc`,
  `cpv_modesc`, `cpv_ground`, `cpv_kbox`, `cpv_rtext`; `cpl_load`,
  `cpl_info`, `cpl_label`, `cpl_card`, `cpl_stg`, `cpl_lv`, `cpl_chk`,
  `cpl_take`. Shapes to look for there: `mov r, bx / add r, n` (a `lea`),
  a value re-read from the working area that a register still holds,
  `mov es, [cs:cpw_dseg]` repeated (11 sites: vsp1 REFUSED 1 measured a
  routine for it at +6/+8 packed - an E8-era reading), `cld`s.
* **Not read**: SPEC.md 135 and 136.7 beyond the rows grepped; the
  resident half in ctrl.inc (agent core's).

## WANTS THE OWNER

1. **A computed pad in front of the working area so E8 can never land on a
   hot variable** (IDEAS 2): image +0..255 zero bytes (inside the claim's
   granule most of the time), packed file stable and up to about 40 bytes
   smaller in the unlucky layouts, on all three kernels.
2. **The arm word inline** (IDEAS 3) if it still packs larger E8-neutral:
   image -14, file +2 to +6, about 300 cycles off every press, drag and
   release.
3. **`cpwb_note` through the Display page's ROW** (IDEAS 11): about -40
   image; the same pixels and the same number of primitives, cut and
   ordered differently.

## WANTS AN ABI BREAK

Nothing.

## CROSS-FILE

1. **`tools/os88lz.py` / `kernel/lz.inc` (the packer's owner)**: the
   near-call filter rewrites the two bytes after EVERY `E8`, so a module's
   or package's bss variable whose address ends in `E8` costs 2 to 4 packed
   bytes a reference, and which one it is moves with every byte of image.
   Every module with a bss tail (`.modcb`, `.modhb`, `.modwb`, `.modvb`
   ...) and every package is exposed; `os88mod.py` / `os88pkg.py` could
   print the count of `E8`-ended bss addresses named in the code (this
   note's `e8.py` is 40 lines), and every m-* agent's packed readings this
   pass carry the effect.
2. **ctrl.inc (core / m-ctrl)**: nothing yet. `cp_tpl`'s restore in
   `cpw_close` (22 bytes here) could be CTRL.DRV's own `cp_wclose` if it
   already holds the compact template's four constants.

## ROWS TO RUN (named, not run)

Every change is inside CPWIDE.DRV's image, on kern_big, kern_emu and
kern_mega. For what is in hand:

* the shell (events, list, header, page dispatch, status): `cpwide`,
  `cpface` rows, `colorpresets`, `cpnames`, `cpnameshdd`;
* the edges (a release and a drag on every page's buttons and boxes, a
  thumb drag): `cpwide`, `drvcall`, `hddcp`, `vesacp`, `vesafc`, `dispthm`,
  `cpbakwide`, `wallui`, and whichever row drags a table's thumb in the
  wide panel (`grep -n sbdrag tests/suite.py`);
* the Drivers page: `cpwdat` (fast), `cpwide`, `drvcall`, `hddcp`, `lzdrv`,
  `lzdrv-nohint`;
* the Theme page: `colorpresets`, `dispthm`;
* the Backup page: `cpbakwide` and the `cpbak*` rows;
* the Display page (its table's clamp, its release): `vesacp`, `vesafc`,
  `cpwmcga`, `dispthm`;
* the Wallpaper page (its paint's head): `deskwall`, `wall360`,
  `wallbrowse`, `wallimp`, `wallui`;
* kern_mega: `megamodcache` and the kern_mega rows that open the wide
  panel.

## DEFECTS FOUND

1. **`cpw_paint` tests the page body's and the status line's damage with a
   stale CX** (cpwide.inc, at the base). **CONFIRMED on a machine and FIXED
   after the pass - see the end of this item.** The header's test loads `mov cx, [es:CPW_W_CW]`; the body's
   test (`.nh`) and the status line's (`.np`) load AX, BX and DX and reuse
   CX. If the header was drawn, CX is what `cpw_hdr` left (the x past the
   description, 488 for a 40-character line); if the page was drawn, CX is
   whatever that page's paint left (136 after the Backup page, 184 after
   the Drivers page, near the right edge after the others). `cpw_dhit`
   answers "no" when the rect's right is left of the damage, so a damage
   rect that begins right of that x and reaches the body or the status
   line is NOT repainted there - the window is WF_OWNBG, so the old pixels
   stay. It needs a paint whose damage includes the header or the body AND
   lies in the right part of the window: a window over the panel's lower
   right moved away, with the Drivers or Backup page showing, should leave
   the status line's right part unpainted. Usually hidden because a full
   paint's damage starts at x = 0.

   **Settled on QEMU's 640x480 VGA** (Calculator, 226 wide, and Mines, 146,
   as the covering window; the panel compared pixel for pixel with its page
   before the cover). Backup and Drivers: the status line's right part keeps
   the other window's pixels after the panel is RAISED over it, after that
   window is dragged straight up, and after it is closed (3,093 and 1,165
   pixels wrong, from the window's left edge to the content's). What hides
   it: a drag's damage is ONE rect round where the window was and where it
   is, so a drag to the left begins left of 136 and repaints the line; and
   no window can be pushed past the screen's right edge, so the cover has to
   sit on the right from the start. The other nine pages leave CX right of
   anything a window there can uncover.

   The HEADER's half (the body skipped after the header was drawn) was not
   seen: with the bands banked the kernel keeps the top 44 rows out of the
   rect, so a narrow rect never draws the header. It needs a refused or shed
   cache and a rect starting right of the header's words; fixed with the
   other, for the same bytes a test.

   **The fix is `mov ch, 7Fh` at each of the three tests** (+1 byte in all):
   the regions reach the content's right edge and the damage is already cut
   to the content, so any CX past the damage's left answers the same as the
   edge. `tests/cpwide.py` leg 3c is red without it.
2. The E8 effect above is a property of the packer, not a defect of this
   module; it is in CROSS-FILE.
