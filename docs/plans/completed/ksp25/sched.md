# Kernel size pass 25: sched

## LANDED (by the landing agent; this section wins over what follows)

IN HAND's items 1-30 are committed as one batch, and item 31's SI bank. Each
was re-read against its callers; the icon runs were decoded old against new
(identical); `task_exit`'s `shl si` was checked against `sch_account`'s `.idle`
exit. Gates: the four builds (hotpar green, parity fix-ups in), stkbalance 0,
ovlchk, checkdocs.

| kernel | `.text` | `.cold` | resident |
|---|---:|---:|---:|
| kern_big | -178 | -14 | **-192** |
| kern_small | -134 | -14 | **-148** |
| kern_emu | -176 | -14 | **-190** |
| kern_mega | -178 | -14 | **-192** |

**REVERTED, and a defect in the draft: `app_about_vid` as byte offsets.** The
code left AX's high byte holding the old SI after `xchg si, ax`, so the About
box's fourth line would have been drawn from a wild pointer. Put right it costs
another byte: -3 kern_big, 0 kern_small. Not worth taking.

Cross-agent contracts to keep: KD_INIT procs preserve BX (`fm_kinit_x`,
`hbm_kinit`); `gfx_lock`'s `.block` arm carries no flag across
`inst_park_lk`; `sched_stop` spends AX, SI, DI.
`tests/stkpanel.py` is rewritten for the one-sentence panel and has not been run.

The `sched` agent's record (RESIDENT). Files: `kernel/sched.inc`,
`kernel/instance.inc`, `kernel/apps.inc`. Branch `ksp25-sched`, base
`f04724c0a` (build 897). **CHECKPOINT NOTE** (the owner's instruction,
2027-01-01): written before the code is gated, so that another agent can
take the area over from it. Sections TAKEN and BASE AND TIP are rewritten
when the batch is gated; until then everything is IN HAND.

## BASE AND TIP

Not gated yet. Figures below are ASSEMBLED (`tools/os88rdiff.py kernel
f04724c0a .`, same build number both sides) from the tree as it stands in
IN HAND, before the parity fix-ups listed there:

| kernel | `.text` | `.cold` | `.bss` / `.lowbss` / other |
|---|---:|---:|---|
| kern_big | 39,923 -> 39,739 (**-184**) | 37,461 -> 37,451 (**-10**) | 0 |
| kern_small | 28,835 -> 28,698 (**-137**) | 20,443 -> 20,434 (**-9**) | 0 |
| kern_mega | not measured yet (same source arms as kern_big plus FAT32's; expect about -184 / -10) | | |
| kern_emu | not measured yet (kern_big less one byte in `sch_idle_body`) | | |

## TAKEN

None committed yet (see IN HAND).

## IN HAND (in the tree, uncommitted; also `/home/user/ksp25/handoff/sched-wip.patch`)

All of it assembles on kern_big, kern_small and kern_mega (`nasm` direct;
no `make` gate run yet). Bytes are kern_big / kern_small, `.text` unless said.
"Proved" says how far the equivalence argument has got.

### sched.inc

1. **`sch_fast_on` spends AX** (-2) and builds the divisor row through AX
   inside the cli window (`cbw / shl ax,1 / xchg bx,ax`, -1): -3 / -3.
   Callers read: fsx.inc `fsx_run` (banks its own AX, writes AL next),
   snd.inc clip release (`AX spent` by its contract), kernel.asm
   `ovw_sch_fast_on` (QUANTUM knob, AL loaded for it). Proved by reading.
2. **`sch_fast_off` spends AX** (-2 / -2): fsx.inc `fsx_restore` (AH
   written next on both arms), `fsx_rcall` (registers are the package's),
   snd.inc clip grant (`spk_pwm_on` loads AL; "AX spent"). Proved by reading.
3. **`sched_stop` without its KENT frame**, ES restored before the unhooks,
   `snd_unhook` as a tail (-5 / -5). New contract: clobbers AX, SI, DI.
   Callers: shutdown.inc `modc_e_shutdown` (CTRL.DRV: every register loaded
   afresh after it; read to its `.loop`), `sched_unhook` (jumps to
   `dsk_fdd_park_x`, which reads DS and SS data only; NO_FDDPARK arm returns
   to an `int 19h`). `mouse_unhook` and `snd_unhook` keep every register.
   Proved by reading.
4. **`sch_idle_body` without pushf/popf** (-3 / -3; kern_emu -2): IF is 1 at
   every pass (task frame FLAGS 0202h; both arms end in `sti`; task_yield
   returns the caller's IF), so the guard is `cli` ... `sti`. `.rearm` still
   directly follows the `hlt` (tools/os88hot.py). Faster (~26 clocks a
   wake). Proved by reading; the comment at `SCH_IDLE_STK` ("4 bytes") is now
   2 and should be updated.
5. **`task_spawn`: the canary is the fill's first word** (-4 / -4):
   `mov ax,SCH_MAGIC / stosw / mov ax,0CCCCh / dec cx / rep stosw / sub di,
   SCH_FRAME` for fill, push/pop of the base, and the `[es:di]` store. Same
   end state of the slice. kern_mega's `mega_frame_ds` reads BP, not AX
   (checked). Proved by reading; a unicorn run of task_spawn base vs tip
   (compare LOW_SEG slice, T_SP, registers) is the cheap extra proof.
6. **`task_sleep` moved directly above `task_yield`, falls into it** (-3 /
   -3): a `%if` holds the adjacency. Faster (a taken near jmp less a sleep).
7. **`task_exit` moved to instance.inc under `inst_task_die`, which falls
   into it** (-3), **its release-byte arm deleted** (-9: both callers pass
   BX = 0 - `inst_task_die` and driver.inc `drv_task_x`'s `.die`), its
   record found as `shl si,1` off sch_account's SI (-1), its top walk through
   the new `sch_x8` (-1), and `inst_task_die`'s `xor bx,bx` gone (-2):
   task_exit 49 -> 38, inst_task_die 16 -> 11 on both kernels. Greps done:
   `task_exit`/`cw_task_exit` have exactly those two callers in `kernel/`.
   SPEC.md still describes the release byte (8, 29.2): MUST be updated in
   the commit.
8. **`sch_x8`**: a label inside `sch_currec` at its three shifts (0 bytes),
   used by task_exit and inst_seg_parked.
9. **sch_isr `.subsw`: `[sch_lock]` and `[sch_coop]` as ONE word** (-7 / -7;
   a compare and branch less every sub-tick and FSXF_RATE period, ~24
   clocks). `.bss` order changed to `ticks, sch_chbusy, [sch_rbusy,]
   sch_lock, sch_coop, sch_cur, fsx_task, fsx_worker` with a new `%if`
   (`sch_coop - sch_lock == 1`); the existing adjacency asserts all hold
   (rhook's chbusy/rbusy and rbusy/lock words, the snapshot's coop/cur, fsx's
   cur/task/worker; mega.inc reads `[sch_rbusy]` as rbusy+lock, unchanged).
   `[sch_rbusy]` is deliberately NOT in the tested word: on kern_mega
   mega.inc (MX_CPHOLD) raises it WITHOUT the lock.
10. **sch_isr tick tail** kern_big/emu/mega: `mov ax,[sch_lock] / or al,al /
    jnz .tres / or ah,ah / jz .sw` (-3; common tick 64 -> 52 clocks, locked
    36 = 36, cooperative 56 -> 44 by max(clocks, 4 x bytes)). kern_small
    (`SCH_TAIL_W`: no rbusy between): `cmp word [sch_chbusy],0 / jne .tres`
    for the chbusy and lock compares (-7, one compare less on every arm).
11. **sch_isr splash arm loads `[spl_fseg]` once** (`mov ax / or ax,ax / jz`,
    -3 / -3; boot ticks only).
12. **sch_isr's PARITY `nop` after `.tres` removed** (-1 / -1) - sch_isr's
    body is -14 on kern_big, -18 on kern_small (even), so sch_switch follows
    sch_isr's own shift.
13. **sch_switch: the "no idle task yet" arm of the fallback deleted** (-9 /
    -9, and ~28 clocks off every switch into an idle machine). Proof: kmain
    (`kernel.asm` 4925-4937) calls `sched_init` then `sch_idle_start` with
    only `MARKW`/`BPMARKW`/`SCH_QUANTUM` knob code between (none sleeps);
    until `[sch_idleslot]` is stored task 0 is the only task and READY, so
    the scan picks it and the fallback is not reached; the spawn cannot be
    refused on an empty table; nothing ever writes 0FFh there again (grep).
    SPEC.md 8.1.2 / task_exit's old banner mention the arm: update.
14. **The death panel as ONE sentence** (`sch_diepanel`, `sch_dpstr`,
    `sch_dphex*`, strings: -21 net / -21): the two numbers are written as
    hex over placeholder zeros in `sch_s_over` (`.text`, written through DS
    as `sch_rdiv` and `api_name` are), then two `font_run` calls at constant
    x. Nibble by `cmp al,10 / sbb al,69h / das` (-1). `sch_s_sp`, `sch_s_in`,
    `sch_dpcol`, `sch_dphc` are no longer used by sched.inc.
    **NOT DONE YET, required before commit**: (a) `tests/stkpanel.py` reads
    `sch_dpcol` and `sch_dphc` - rewrite its checks 2 and 3 to read the
    sentence at `sch_s_over` (34 bytes, `"STACK OVERFLOW  TASK 00  SP %04X
    "`) and, at `.hang`, SI == `sch_s_ui` and CX == 8 + 8*34; (b) SPEC.md 8.8
    (around lines 15461-15520) names `sch_dpcol`/`sch_dphc`; (c) a unicorn
    run of base vs tip with `font_run` stubbed, comparing the text laid on
    the line for several (slot, SP, instance) values. If (a) cannot be made
    safe, REVERT item 14 alone (it is self-contained in sched.inc).

### instance.inc

15. **`inst_park_lk` / `inst_park_unlk` without pushf/popf** (-3, COMPACT
    kernels): the one caller, vga12.inc `gfx_lock`'s retry loop, goes
    straight to `cli / cmp`.
16. **`inst_park_req` spends AX, BX, DX and the flags** (-6): its one caller,
    memory.inc `mem_compact` `.nowt`, keeps only DI across it (read to
    `.end`: CX/DX are mem_cp_plan's outputs, AX/BX written before read).
    **Cross-agent contract**: `mem` owns mem_compact.
17. **`inst_wk_parked` leaves BX = the worker's slot** (-2), and
    **`inst_seg_parked` uses it through `sch_x8`** instead of reloading the
    slot and three shifts (-8).
18. **`inst_park_hold` inlined into `inst_task_park`** as a do-while (-6
    together), and **`inst_pkg_alive`'s park arm is `call inst_task_park`**
    behind its own inline `[inst_parkreq]` test (-12; the worker's fast path
    is unchanged instruction for instruction). `.die`'s UI-task guard goes to
    `.out`, not `.live`. ONE behaviour difference, on a contract violation:
    the UI task calling OSAPI_TASK_ALIVE with a window whose owner is dying
    while a compaction request stands used to spin-park itself; now it
    returns. `sch_parked[0]` has no reader (inst_wk_parked reads a worker's
    slot, the `.drv` walk TF_SERVICE tasks). Recorded in DEFECTS as well.
19. **`inst_ptr` by an 8-bit `mul`** (-5 / -5): `push ax / mov ah,I_RECSZ /
    mul ah / add ax,inst_tab / xchg di,ax / pop ax / ret`. +3..10 clocks a
    call (138 -> 141..148). Callers all pass a valid index (dock.inc,
    dockmod.inc x4, memory.inc mem_is_region, inst_of_win, sch_diepanel,
    inst_pkg_alive). CF = 0 out, as before.
20. **`inst_of_win`: `cmp al,INST_MAX / cmc / jc .none`** (-1 / -1):
    wm_owner holds 0FFh or an index (writers: wm.inc x2, inst_bind_win).
21. **`inst_alloc`**: pointer-bound scan (-1 kern_big), zeroing by a store
    loop with no ES/cld (-1), `inst_restart` cleared by `and word [bx+..],0`
    on the doubled index inst_fhome_here leaves (-3, COMPACT), `xchg si,ax`
    (-1), the `clc` gone (-1: CF = 0 from the `shl`/`and`). `inst_alloc_di`
    is a label on every kernel now.
22. **`ui_bill` does not bank BX** (`xchg bx,si` round inst_win_owner; -3 /
    -3, ~35 clocks a billed dispatch, a word shallower).
23. **`inst_set_name_x` without KENT** (-3 / -3; clobbers AX, CX, SI) and
    **`inst_bind_win` spends AX** (-2 / -2). Callers: app_launch and
    loader.inc step 9 (read to its `ret`). **Cross-agent contract**: `load`
    owns step 9.
24. **`inst_icon_ptr`**: `mov dx,[di+I_SPTR]` / `mov di,inst_icobuf` hoisted
    above the compare (-3), the `I_SIZE == 0` test deleted (-6: I_ICO_PKG is
    written only by the loader's step 9, right after I_SIZE = `[ld_need]`),
    and the run encoding is `count << 5 | index << 1` (-3; the three icon
    strings re-encoded by script, checked to decode to the same rows). No
    host reader of `inst_ico_*` (grep tests/ tools/).
25. **`app_launch`**: `inc cx` (-1), the record in DI after `wm_create`
    (-2), the `mov bx,[..I_WIN]` reload deleted (-4: BX is wm_create's
    answer and KD_INIT preserves it - fm_kinit_x banks AX..DI, hbm_kinit is
    one store, cp_kinit is 0). **Cross-agent contract**: KD_INIT procs must
    keep BX (files-a, m-hiber).
26. **`inst_minimize` (WM_ANIM) banks only BX round the tile rect** (-6,
    clobbers AX, CX, DX): callers dock.inc (kret_di), dockmod.inc
    (dkx_ret_di), ui.inc `.mup_min` (to gfx_unlock and the event loop).
27. **`inst_unmin`: `dec byte [di+I_FLAGS]`** for the `and 0FEh` (-1).
28. **`inst_restore` tail-jumps `wm_show`, BX not banked** (-3 / -3):
    callers dock.inc, dockmod.inc (dkk_inst_restore), ui.inc ui_sys_open,
    app_launch - all restore BX from a frame after.
29. **`inst_pkg_fence`**: the KIND_PKG test deleted (a built-in's I_SIZE is
    0, so `cmp ax,[di+I_SIZE]` refuses it) and the refusals share one `ret`
    (`stc` before the `jne`): -7 / -7.
30. **`osapi_sys_snapshot_x`** (`.cold`): the "no idle task" test deleted
    (-4, by item 13's proof), the claim loop walks down from where the copy
    left DI (-4), `inc di / inc di` for the `lea` on kern_big (-1; TO BE
    REVERTED for parity, see below).

### apps.inc

31. **`app_about_vid` as byte offsets** (`.text` -6 / -3, `.cold` +2) and
    **`app_about_paint_x` banks SI alone** (`.cold` -3): W_PAINT owes back
    SI and DF only (SPEC.md 11.1, W_CLASS's note).

### Parity, still to do before the gate (t_hotpar pins sch_isr, sch_switch, ui_task, dsk_*)

* `.text` before sch_isr is -69 on both kernels (ODD). Fix with no byte:
  move `sch_currec`/`sch_x8` (13 bytes) from above sch_isr to after
  `sch_resume`'s `iret` -> sch_isr -82, sch_switch -96 (big) / -100 (small),
  ui_task unchanged (-178 / -134, even).
* `.cold` on kern_small is -9 (ODD) in front of dsk_xfer. Fix inside the
  snapshot: revert the big-only `inc di / inc di` and take `mov cl` for the
  two `mov cx` counts after a `loop` / `rep` left CX = 0 (-2) and the idle
  mark through `[es:bp+si+SS_TSTATE]` with `mov al / cbw / xchg si,ax` (-1):
  snapshot -11 on both, `.cold` -12 on both.
* kern_mega: run `os88rdiff ... -D KERN_BIG -D KERN_MEGA --hot-file` with
  t_hotpar's names plus `sch_rhook`, `wm_pkgcall`, `mega_svc`, `mega_t08`.

## IDEAS (not built; est. = estimated)

1. **`sch_parked` into the task record's unused byte** (`T_STATE+1`):
   -14 `.bss` on COMPACT kernels and about -5 `.text` est. (the `.drv` walk
   loses its second pointer, inst_task_park uses sch_currec). Needs
   memory.inc:3793 (`mov byte [si+sch_parked],0`, mem's) and three rows'
   readers (tests/zrestart.py, pkgmove.py, thewire.py) changed together.
2. **The byte at `T_STATE+1` is unused on every kernel** (14 / 5 bytes of
   `.bss`): any per-task byte table could live there.
3. **sch_isr's splash pointer**: `spl_ifp: dw mod_gone` in kernel.asm (core's)
   could be `dw splf_anim`, deleting sch_isr's `mov word [spl_ifp],
   splf_anim` (-6 `.text`, every kernel). CROSS-FILE 1.
4. **`sched_init`** (boot-once: `.ovl` big, `.boot3` small): the STK0 canary
   seed as `mov word [ss:STK0_BOT], SCH_MAGIC` (SS is LOW_SEG by then) for
   the ES/AX bank and load: -9 est. Its zero stores (`[sch_cur]`,
   `[sch_rbusy]`, `[ticks]`, `[sch_fast]`, `[sch_coop]`, the `.clear` and
   `.zcyc` loops, `[sch_wd_hits]`, `[sch_pit_last+2]`) write zero over zeroed
   `.bss`: about -60 est., already gated out under DSK_PMHD. Boot's hunk.
5. **`inst_init`** (`.ovl`, 24 bytes) only zeroes `.bss`: delete it and
   kmain's OVLCALL (evq_init's precedent). Boot's / core's.
6. **`sch_idle_start`** (boot-once): nothing found beyond its push/pop of
   BX/CX/DX, which kmain_o may not need (not read).
7. **sch_isr wake loop `dec byte [bx+T_STATE]`** for `mov byte ..,1` (-1):
   REFUSED, +5 clocks a woken sleeper on the ISR.
8. **`inst_pkg_alive` `.die`**: `push bx / call sch_currec / jnz .w / pop bx
   / jmp short .out` for the `cmp byte [sch_cur],0` test and the call: -1
   est. (sch_x8's last shift leaves ZF = slot 0).
9. **`task_cycles`' BX bank** (-2): both callers reload or do not read BX,
   BUT wm_draw_win then dispatches W_PAINT with BX = the window by accident
   of history; a package may read it. Not taken; see REFUSED.
10. **`inst_vol_mark`, `inst_where`, `inst_vol_enter`, `inst_caller`,
    `inst_fhome_*`, `inst_parksafe_set`, `inst_restart_set`, `inst_rel_rec`,
    `inst_unwin`, `inst_charge`, `app_close_now`, `inst_pkg_spawn`**: read,
    nothing safe found (API-cell contracts or callers that need the banks).
    `inst_pkg_spawn`'s first `jc .fail` could go straight to `.out` (0 bytes).
11. **`inst_tile_rect` + `rect_put` in inst_minimize / inst_unmin**: a
    label in wm.inc's `wm_an_setw` at its four stores (`wm_an_put`) would
    let inst_minimize do `mov di,wm_an_d / call` - about -3 est., needs
    wm-b's file.
12. **`sch_stksize`** could be derived from `sch_stkbase[n+1] - [n]` with a
    sentinel (-26 of table on kern_big, + about 10 of code in task_spawn):
    -12..-16 est., but tools/stkwater.py, tests/stackprobe and kern_small's
    `sch_clsbytes equ sch_stksize + 2` read the table. Not started.
13. **`app_about_paint_x`**: lines 1 and 2 are adjacent strings; nothing
    found. The scan-for-the-Nth-string form of line 4 (no table at all) is
    -5 big / 0 small est. against the byte table's -4 / -1: not better.
14. **`sch_diepanel`'s defensive `cli` at `sch_stkdie`** (-1): see REFUSED.
15. **`sch_chskip` and `sch_wd_hits`**: WANTS THE OWNER 1.
16. **`inst_wchk`'s range and alignment test, `inst_pkg_fence`'s segment
    and entry tests**: WANTS THE OWNER 2.

## REFUSED

* `lea ax,[di - inst_tab]` (inst_idx) and `lea ax,[bx - wm_wins]`
  (inst_wchk), -1 each: NASM `-f bin` cannot negate a section-relative label
  ("impossible segment base multiplier").
* `wm_create` then `add [bx+W_X],cx` for app_launch's cascade in the
  template (-6): wm_create banks and fits the TEMPLATE's rect (wm_nat_bank,
  wm_fit), so a cascade added after skips the fit.
* sch_isr: folding `[sch_rbusy]` into a tested word (kern_mega raises it
  alone, MX_CPHOLD); re-ordering chbusy/rbusy/lock (sch_rhook's two word
  operations and mega.inc's `cmp word [sch_rbusy],0` fix the order);
  raising `[sch_lock]` with `[sch_chbusy]` across the ROM chain (changes
  what a chained int 1Ch sees).
* `sch_stkdie`'s `cli` (-1): IF is 0 on every way in, but the death panel is
  the guard for OUR mistakes and a panel that runs with IF = 1 would be
  switched away from.
* `inst_park_lk`/`unlk` as `stc / SKIPCY1 / clc` with the mark 0FFh (-2): the
  rows read `sch_parked` (zrestart, pkgmove, thewire); value kept at 1.
* `inst_park_hold` as "mark, then test" (-5 more): two extra stores on every
  OSAPI_TASK_PARK with no request, about 3% of a driver worker's pass.
* `task_cycles` BX bank, `inst_bind_win`'s SI bank (app_launch holds the
  kind descriptor there), `inst_alloc`'s AX/BX/SI banks (app_launch holds
  the kind in AL and BL), `inst_fhome_idx` (inst_idx plus a move is already
  the smallest pair).
* `inst_pkg_alive` parking through `inst_task_park` WITHOUT its own inline
  test (-7 more): +96 clocks on every OSAPI_TASK_ALIVE, the worker's loop.
* Earlier passes' refusals in these files stand (ksp21/sys.md, vsp1/k-core.md,
  msp3/shmem.md): `inst_icobuf` as `dsk_ico`, `inst_icon_ptr`'s `scasw` /
  `rep stosw`, the About box's rows from shared tails, a shared MEGA_PCALL
  helper, `inst_vol_enter`'s FAT32 compare through DX.

## READ / NOT READ

READ closely, with callers: all of `sched.inc` (every shipped routine; the
`KFZTRACE`, `DRV_DIAG`, `KBD_DIAG` knob blocks skimmed only), all of
`instance.inc`, all of `apps.inc`. Callers read in other files: fsx.inc
(sch_fast_on/off sites, fsx_restore, fsx_rcall), snd.inc (clip door,
spk_off, spk_pwm_on), shutdown.inc, ui.inc (`.yield`, `.mup_*`,
ui_sys_open, ui_lcall), disk.inc `dsk_fdd_park_x`, memory.inc mem_compact
and mem_can_move's `.busy`, vga12.inc gfx_lock, wm.inc (wm_pkgcall,
wm_draw_win's paint, wm_create, rect_put, wm_an_setw), loader.inc step 9,
dock.inc / dockmod.inc click paths, kernel.asm kmain's order and `spl_*`.

NOT READ for savings: the boot-once bodies `sched_init`, `sch_idle_start`,
`inst_init` beyond the ideas above; `sch_rhook`, `sch_account`,
`task_yield`, `sch_resume` and sch_isr's chain block were read and left
(hot, combed by khp1 and passes 16-21); the kern_mega `fsx_rtick` copy of
the tick (vid's).

## WANTS THE OWNER

1. **Two diagnostic counters nothing in a shipped build reads**:
   `[sch_chskip]` (`inc word` in sch_isr's `.chskip`, 4 `.text` + 2 `.bss`;
   STKDIAG's panel reads it, docs/FIELD-NOTES.md tells a reader to watch it
   in a debugger) and `[sch_wd_hits]` (4 `.text` + 2 `.bss`; SPEC.md 8.2
   "readable with QMP `xp`"; no row reads it). Gating both behind their
   knobs: -12 on every kernel. A diagnostic out of a shipped build.
2. **The package-argument guards on OSAPI_TASK_SPAWN / OSAPI_TASK_ALIVE /
   OSAPI_FSX_RUN** (packages are trusted, SPEC.md 34.11.1): `inst_wchk`'s
   bound and alignment test (about -19 est.) and `inst_pkg_fence`'s segment
   identity and entry-inside-image tests (about -11 est.). They change
   refusal paths, so they are the owner's.

## WANTS AN ABI BREAK

None. No SDK file, cell contract or record layout moved. (`W_PAINT`'s BX =
the window is not a documented input; it is left as it is.)

## CROSS-FILE

1. **kernel.asm (core), `spl_ifp: dw mod_gone`** -> `dw splf_anim`, then
   sch_isr's `mov word [spl_ifp], splf_anim` goes: -6 `.text`.
2. **kernel.asm (core), `api_name:`'s two labels `sch_dpcol` / `sch_dphc`**
   are unused once IN HAND 14 lands: delete the labels (0 bytes) and the
   comment. files.inc:2382's comment names `sch_s_in` (gone).
3. **driver.inc (drv), `drv_task_x` `.die`: `xor bx, bx`** before `call
   KERNEL_SEG:cw_task_exit` is dead once task_exit takes no BX: -2 `.cold`.
4. **memory.inc (mem)**: `inst_park_req` now spends AX, BX, DX and the
   flags; mem_compact `.nowt` must not come to hold a value in them across
   the call. (`mem_region_reloc` calls `inst_fhome_idx`, unchanged.)
5. **loader.inc (load)**: `inst_set_name_x` spends AX, CX, SI and
   `inst_bind_win` spends AX; step 9 reads none of them after.
6. **files.inc (files-a) `fm_kinit_x`, hiber.inc (m-hiber) `hbm_kinit`**:
   app_launch relies on KD_INIT's "preserves all" for BX (the window).
7. **boot**: IDEAS 4, 5 (`sched_init` -9 and about -60 est., `inst_init`
   -24 and its call) - boot-once bytes in sched.inc / instance.inc hunks.
8. **wm.inc (wm-b)**: IDEAS 11 (`wm_an_put` label).
9. **fsx.inc (vid)**: `fsx_rtick` carries its own `inc word [sch_chskip]`
   (WANTS THE OWNER 1 would reach it).

## ROWS TO RUN (named, not run)

* scheduler, spawn, sleep, exit, the idle task: `stkclass`, `stk0water`,
  `mega-stk0water`, `uiblock`, `kbdpreempt`, `tmload`, `tmsmall`,
  `megatmmem` (snapshot), `saverate`, `paintsize` (idle slot), `thewire`,
  `instkeep`, `cpup` and `cpbackup` (`[sch_coop]` moved in `.bss`).
* the death panel: `stkpanel` (EDITED for item 14, not run by this agent),
  `kbdburst`.
* fsx sub-tick and rate hook (items 1, 2, 9, 10): the `fsx*` rows,
  `wireball*`, `skies`, `sndmove`, `megafsx*`.
* shutdown / restart (item 3): `fddpark`, `hibernate`, `hmahiber`,
  `p2hiber`, and CTRL.DRV's Shut Down row.
* the park (items 15-18): `zrestart`, `pkgmove`, `regwork`, `regmove`,
  `rdgmove`, `trkcompact`, `ringmove-audio`, `ringmove-tracker`, `heapsame`.
* launch, close, minimize, restore, dock (items 19-29): `smalllaunch`,
  `deskdock`, `deskclose`, `dockmark`, `alertanim`, `win16mdi`, `pkgrun`,
  `hibernate`; worker spawn / fence: `ftpd`, `thewire`, the `fsx*` rows.
* the About box on every adapter (item 31): `stk0water` launches it; one
  boot per adapter to look (VGA, Hercules, CGA, EGA, MCGA, VESA: `vesa`,
  `vesacp`, `mcga`).
* `hotpar`, `megaseg`.

## DEFECTS FOUND

* Not a defect in behaviour, a dead defence: OSAPI_TASK_ALIVE called by the
  UI task (a contract violation) with a window whose owner was dying parked
  the UI task until the compactor withdrew its request. Nothing reads task
  0's park mark, so the spin bought nothing; IN HAND 18 returns instead.
* SPEC.md 8 / 29.2 still describe task_exit's release byte as live; both
  callers have passed 0 since a worker's teardown moved to the UI task.
