# ksp25 agent "input" - the mouse, the keyboard, the cursor and the serial lease

## LANDED (by the landing agent; this section wins over what follows)

Items 1-9 and 12-16 are committed. Proof: every harness the note names, on the
final bytes of all four kernels (decode, apply, ovflow, cur, misc, kbm; vmm on
kern_emu): 0 differ. Gates: the four builds, stkbalance 0, ovlchk, checkdocs.

**Left out**: item 10 (the PC1 filter's byte: `tests/unit/t_pc1mouse.py` matches
the old spelling) and item 11 (`KBM_EAT`'s byte: it bought back the pad
kern_big then needed). **PARITY PADS, one byte each**: before `kbm_isr` on every
kernel, before `mou_p2_cb` and `cur_shape_set` on kern_mega, after `vmm_poll`
on kern_emu. `hotpar` is green and every hot entry is at an even shift on all
four kernels.

| kernel | `.text` | `.vga` | resident |
|---|---:|---:|---:|
| kern_big | -76 | -11 | **-87** |
| kern_small | -72 | - | **-72** |
| kern_emu | -118 | -11 | **-129** |
| kern_mega | -82 | - | **-82** |

kern_dos takes `MOU_DECODE_MS`'s -10 too. megaseg reads 3,392 on this branch
alone (the merged tree has room).

Kernel size pass 25 (`docs/plans/completed/ksp25/BRIEF.md`), the `input` row:
`kernel/mouse.inc` outside its `section .boot3m` hunk, `kernel/mouproto.inc`,
`kernel/vmmouse.inc`, `kernel/vmmabi.inc`, `kernel/keyboard.inc` outside
`.modq`, `kernel/serial.inc` outside `.mods`. Branch `ksp25-input`, base
`f04724c0a` (the brief, build 897). Figures are ASSEMBLED
(`/home/user/ksp25/bin/secs.py`, `tools/os88rdiff.py kernel f04724c0a .`)
unless labelled est.

**THIS IS THE CHECKPOINT NOTE** (the owner's instruction, 2027-01-01): it is
written so that another agent can take the area over cold. The sections
below say what is in the tree, what is proved and what is only an idea.

## BASE (secs.py, `f04724c0a`)

| kernel | text | bss | cold | lowbss | vgabuf | vga | mega | resident | all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| big | 39923 | 5017 | 37461 | 5358 | 336 | 2241 | 0 | 90336 | 90336 |
| small | 28835 | 2795 | 20443 | 2868 | 0 | 0 | 0 | 54941 | 54941 |
| emu | 40096 | 4985 | 37325 | 5358 | 336 | 2241 | 0 | 90341 | 90341 |
| mega | 45328 | 5240 | 50162 | 5600 | 336 | 0 | 23152 | 106666 | 129818 |

## TAKEN (committed)

None yet at this checkpoint: everything below is IN HAND.

## IN HAND (in the tree, uncommitted; the patch is `/home/user/ksp25/handoff/input-wip.patch`)

All of it ASSEMBLES on the four kernels. Measured with everything below in:
**kern_big -91** (`.text` -80, `.vga` -11), **kern_small -72** (`.text`),
**kern_emu -133** (`.text` -122, `.vga` -11), **kern_mega -86** (`.text`; no
other section moves). Not yet run: `make` and the fast tier (`hotpar` WILL
need parity pads - see "what is left"), `make small/emu/mega`, stkbalance,
checkdocs. SPEC.md is not yet edited (see "what is left").

Scratch harnesses are in `/home/user/ksp25/scratch/input/h/` (unicorn against
the base's and the tip's own assembled bytes; `klib.py` is the loader,
`../mk.sh <arm> --base` assembles both sides into `../base/<arm>` and
`../cur/<arm>`).

| # | item (file: routine) | big | small | emu | mega | tier, cycles | proved by |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | **`mouproto.inc`: `MOU_DECODE_MS` by word shifts.** AH = the header, AL = the data byte, `shl al, 2 / shr ax, 2` builds each delta; dx first (parked in BX by `xchg`), the header shifted down twice by 2 serves dy and then the buttons. 42 -> 32 bytes. kern_dos's `kd_mou_isr` takes the same -10 (it reads AX, BX, CL after, never DX) | -10 | -10 | -10 | -10 | **H2, a packet: ~220 -> ~172 clocks** (each instruction at max(clocks, 4 x bytes)) | `h_decode.py`: all 65,536 (b0, b1) pairs x two b2 forms, garbage BH/CH/AX: AX, BX, CX and the flags identical; a planted break differs in 65,536 |
| 2 | **`mou_apply`: the buttons by one `xchg al, [mouse_btn]`** (`mov al, cl / xchg / xor al, cl / test al, 1`) for the BL/BH copy, load and store; `.rbtn` on AL; the left edge's event branchless (`not al / and ax, 1 / inc ax`: EVT_MDOWN = 1, EVT_MUP = 2, events.inc's %error) | -7 | -7 | -7 | -7 | H2, a packet: ~60 -> ~47 clocks; an edge a few fewer | `h_apply.py` (below) |
| 3 | **`mou_apply`: no reload of `[mouse_y]` at `.lvl`.** BX is still the clamp's y: the wake, the button code (AL, CL now) and `mou_evfill`/`evq_push` keep BX; `mou_apply_abs` joins with BX = y too | -4 | -4 | -4 | -4 | H2: a memory load off every packet (~18 clocks) | `h_apply.py`; relies on `evq_push` and `sch_wake_ui` keeping BX (they do: read) |
| 4 | **`mou_apply`: `[gfx_lock_flag]` read once** into AL above the `[cur_inxfer]` fork; both arms `or al, al` | -3 | -3 | -3 | -3 | H2: the common arm is 64 clocks either way (counted) | `h_apply.py` |
| 5 | **`[cur_dirty]` is written and never read**: its stores go from `mou_apply` (`.go` becomes `jmp cur_move`, -6; `.dirty` is `.out`'s `ret`, -5), `cur_vis` (-5) and `cur_lazyend` (-5). Grepped `kernel/ drivers/ apps/ tests/ tools/ boot/ kerndos/`: stores only (big-review 2026-11-08 `cursor:mc-1` found the same). The `db` stays: `.boot3m`'s `kbm_move.pset` still stores it (boot's hunk, CROSS-FILE 1) | -21 | -21 | -21 | -21 | H2: a memory store off every packet, deferred or drawn; the ISR's stack is 2 bytes shallower at `cur_move` | `h_apply.py` compares everything but `[cur_dirty]`; SPEC.md 7 / 9 / 12.8.4 sentences must follow (left to do) |
| 6 | **`kbd_ovflow`: the room test first, the head's tests after it** (only a full buffer reaches them); `cmp ax, KBD_BUFE / jae` is implied once head == next slot; the wind-back is `sub al, 4 / and al, 1Fh / add al, KBD_BUFB` on head - KBD_BUFB (a %error pins the 20h ring) | -10 | -10 | -10 | -10 | **H2, a key: six instructions (~56 clocks) fewer on every key that finds room** | `h_ovflow.py`: head x tail over 0..61h and 19 edge words x `kbd_ovn` 0..4/255 = 82,134 cases, big (small, mega queued): the BDA words, `kbd_ovn`, `kbd_ovb`, `ui_post` and all registers identical; the planted mask break differs in 342 |
| 7 | **`cur_draw` (`.vga`; `.text` on kern_mega): `xchg [es:di], bh` and `xchg [es:di+1], bl`** for latch-load / load / store - vga12.inc's own idiom | -11 (`.vga`) | - | -11 (`.vga`) | -11 (`.text`) | H2, a planar packet: ~10 clocks a byte written fewer | `h_cur.py`: 400 random cells, the ORDERED log of port writes and VRAM reads/writes and the final VRAM identical (big; emu, mega queued) |
| 8 | **`cur_put_mono` and `cur_move_mono`'s `.drow`: `lodsb`** for `mov dl, [si]` + `inc si`; the screen word lives in DX, the table row in AX | -4 | -4 | -4 | -4 | H1/H2: ~5 clocks a row fewer | `h_cur.py`: 440 put/move x5/get sequences on CGA- and Hercules-shaped state, three shapes, edges: framebuffer, both save buffers, the geometry bank identical (big, small); a planted break differs in 438 |
| 9 | **`kbd_down`: `and ah, [kbd_dnmap+bx] / neg ah`** for the copy to AL and `add al, 0xFF`. CF is the documented answer and is identical; ZF/SF/PF/AF/OF differ and were never promised (no package reads one: census of the instruction after 250 `call OSAPI_KEY_DOWN` sites is `jc`/`jnc`/loads) | -2 | -2 | -2 | -2 | an API call: faster | `h_misc.py` 512 cases: CF, every register, the map, the arm |
| 10 | **`KBM_SCAN`'s PC1 filter: `mov ah, 0x7F / and ah, al`** | -1 | 0 | -1 | -1 | H2 on a PC1 only: fewer fetched bytes | NOT YET harnessed (`h_kbm.py` to write); `tests/unit/t_pc1mouse.py` matches the old spelling and must be taught and re-broken |
| 11 | **`KBM_EAT`: `and byte [bp+10], 0xFE`** for `and word [ss:bp+10], 0xFFFE` (BP's default segment is SS) | -1 | 0 | -1 | -1 | H2 on the AT 4Fh eat path: a prefix and a bus cycle fewer | by reading (one byte of the frame, the same bit); NOT YET harnessed |
| 12 | **`mou_pall` falls into `mou_pout`** (its second call and its `ret` go) and neither banks: `mou_pall` spends BX and DX, `mou_pout` DX. `mou_hotplug` keeps its tick in CX instead of BX (and loads it `mov ax, [ticks] / mov cx, ax`, -1) | -9 | -9 | -9 | -9 | cold (UART register writes) | `h_misc.py`: port logs identical for both bases live/dead x lease row x value; every caller read: `mou_hotplug`, `mouse_unhook`, `mou_lockon`, `osapi_mouse`, boot's `mouse_init` (BX and DX are loaded after each call), HIBER.DRV's `hbm_wake` (two sites through `hbm_kd`: DX next comes from FONT_PICK, BX from `mov bh, 3`/`mov bx, mou_p2_cb`), MOUDIAG's `mdb_enter` (knob: I added `push bx / push dx` there) |
| 13 | **`mou_newround` banks no AX** | -2 | -2 | -2 | -2 | cold | `h_misc.py`; callers read: `mou_hotplug.low` (pops AX next), `mouse_init` (`in al, dx` next), MOUDIAG `mdb_pin` (pops AX next) |
| 14 | **`mou_byte.b0`: the header and phase 1 as one word** (`mov ah, al / mov al, 1 / mov [bx+mou_phase], ax`; `mou_b0 equ mou_phase + 1`) | -1 | -1 | -1 | -1 | H2: 38 clocks either way (counted) | `h_misc.py`: 600 random byte streams, settled and not, drain window included |
| 15 | **`mou_p2_byte`'s header: byte 0 and phase 1 as one word** (`[mou_p2ph]`, `[mou_p2b0]` adjacent, SPEC.md 9.4.4's asserted span); **`mou_p2_cb`: bytes 0 and 1 as one word** | -4 | - | -4 | -1 | H2: ~2 clocks fewer | `h_misc.py`: 600 streams, 800 callbacks |
| 16 | **`vmm_poll` (kern_emu): `vmm_dsp` written in line** (no ES bank, no `es:` on the two reads made while DS is the kernel's), **one `MOUPRIV` bracket for both arms** (`mov di, mou_apply_w|abs / call di`), the absolute arm's dead `push cx / pop cx`, two `xchg`s, `or ch, ch`. SPEC.md 136.10.1 built the same cuts once (-46) and dropped them at a merge for an unrelated reason | 0 | 0 | -44 | 0 | kern_emu on a hypervisor: fewer instructions | NOT YET harnessed (`h_vmm.py` to write: stub the image's far READ, compare the apply calls) |

### What is left to finish the in-hand batch

1. Harnesses: `h_kbm.py` (kbm_isr / kbm_i15: items 10, 11), `h_vmm.py`
   (item 16); re-run `h_ovflow`, `h_cur`, `h_misc`, `h_apply` on small, emu
   and mega (big is done; `h_apply` is done on all four: 16,384 / 8,192 /
   24,576 / 16,384 cases, 0 differ).
2. `tests/unit/t_pc1mouse.py`: teach `mov ah, 0x7F` / `and ah, al`, break it
   on purpose (item 10). If that is not wanted, revert item 10 (1 byte).
3. SPEC.md: the three `cur_dirty` sentences (lines ~12526, ~15644, ~30748:
   "sets `cur_dirty`" -> the position is the whole catch-up), 136.10.1 (the
   cuts are back, kernel size pass 25), and 19235/19570 already say
   `vmm_dsp` is in line. `mou_pall`/`mou_pout`/`mou_newround` contracts are
   in the source headers.
4. `hotpar`: the odd shifts in front of `mou_p2_isr`, `kbm_isr`, `mou_isr`,
   `cur_move`, `sch_isr` etc. need pads (a `nop` after a `ret`, or one of
   the existing PARITY pads removed). Read `t_hotpar.py`'s verdict after
   `make` and pad back; say each pad in the note.
5. Gates: `nice make -j1`, `small`, `emu`, `mega`; `tools/stkbalance.py`
   base against tip over mouse.inc, vmmouse.inc, moudiag.inc;
   `tools/checkdocs.py`. A MOUDIAG knob build (`make BUILD=... MOUDIAG=1`)
   because moudiag.inc was edited.

## IDEAS (not built; est. = estimated)

| # | where | change | est. bytes | tier | what must be checked |
|---:|---|---|---|---|---|
| I1 | `mouse.inc` `cur_lazyrect` (kern_big/emu/mega) and kern_small's `cur_lazyck` | the overlap arm `pop x5 / jmp cur_unlazy` as `call cur_unlazy` falling into `.clear`'s five pops | -5 big/emu/mega, -4 small | warm (once a clipped paint) | **STACK DEPTH**: the hide then runs 12 bytes deeper (five words + a return address) on the `wm_clip_set -> cur_lazyck -> cur_unlazy -> cursor_hide` chain; ask `tools/stkdepth.py` whether that chain is any task's deepest before taking it |
| I2 | `mouse.inc` `cur_lazyrect.clear` (big/emu/mega) | `jmp kret_si` for five pops (kern_small's `cur_lazyck` took this in pass 20) | -2 | warm: +15 clocks on a clipped paint whose rect misses the arrow | who calls `cur_lazyrect` per primitive (`cw_cur_lazyrect`: gfx_blit1_x) - if per blit it is ~0.4% of a 756 us call: state the figure or leave it |
| I3 | `mouse.inc` `mou_apply` | keep `mou_evfill`'s exit AX = `[mouse_x]` (reorder its three loads) and do the button test in DL, so `.lvl`'s `mov ax, [mouse_x]` goes | -1 | H2, -14 clocks a packet | `mou_evfill`'s other caller is `.boot3m`'s `kbm_post` (boot's): does anything read AX after it |
| I4 | `mouse.inc` `mou_apply` | the left-edge arm out of line (`jnz .left`), so the common no-edge path falls through | 0 bytes, -8 clocks a packet | H2 | short reach of `.left` |
| I5 | `mouse.inc` `cur_move_mono` `.bgrow` | DS = the framebuffer, ES = the kernel, `movsw` for `mov ax, [es:di] / mov [bx], ax / inc bx / inc bx` | 0 bytes, ~-180 clocks a move | H1 | written out in my reading: same size by count; needs DS restored before `.meet` and the row-step words through CS (they already are) |
| I6 | `mouse.inc` `mou_byte` `.cont` phase 1 and `mou_p2_byte.b1` | `inc byte [mou_p2ph]` style stores | -1/-2 | H2 | REFUSED in ksp21 (+1..4 clocks); listed so nobody re-derives |
| I7 | `mouse.inc` `mou_hotplug` | the two arms' `call mou_pall / mov [mou_hpt], cx / mov byte [mou_hpst], n` as one tail with the state in a register | est. -3..-5 | cold | the `.low` arm's extra stores (drain, dstamp, newround) must stay after the raise |
| I8 | `mouse.inc` `mou_lockon` | `or al, al / jz .next` on `[mou_line]` is a guard for an unreachable state (the settle sets it) | -4 | cold | identical by reachability only - ksp21's standard refused that kind |
| I9 | `mouse.inc` `osapi_mouse_feed` | `.no: stc / ret` shared with a neighbour's `stc / ret` in short reach | -2 | cold | B5's three conditions on all four kernels |
| I10 | `mouse.inc` `mou_p2_cb` | its ten pushes through an existing ladder (`kent_*` + `push ds/es`) | est. -4..-6 | an 8086 PS/2 only, per packet from the ROM | the frame's `[bp+12]` offsets move; +~95 clocks a packet (KENT): WANTS A COUNT |
| I11 | `mouse.inc` `mou_p2wr` | banks AX, CX, DX; callers `mou_p2cw`/`mou_p2dw` are reached from boot's probe, `mou_p2_off` and HIBER.DRV | est. -2..-6 | cold | every caller in three agents' hunks |
| I12 | `keyboard.inc` `kl_control_x.raw` | clear `IF_RAWKBD` unconditionally, then set it when the policy is non-zero | -2 | cold | NOT identical: on the UI task (IF = 1) a key can arrive between the clear and the set - refuse unless under `cli` |
| I13 | `serial.inc` `ser_api_x` | priced three rearrangements of the Close/busy/bad answers: all come out at the same 46 bytes | 0 | cold | nothing to take; listed so nobody re-derives |
| I14 | `mouse.inc` `kbm_isr` `KBM_EAT` | the 4Fh arm's `pop ds / pop ax / iret` as a `jmp short` to `.selfchain`'s | -1 | H2 (AT, eaten key) | +15 clocks on an ISR path: refused by the rule unless laid out as a fall |
| I15 | `mouse.inc` `kbm_isr` | `[kbm_ivec]` compared twice (`.chain`, `.kleat`), `[kbd_armed]` twice, `[mou_ptr]` twice: a flags byte read once into AH | est. 0..-3 | H2 | priced: the int 15h entry arrives with AH = 4Fh and pays the load; came out +2. Not re-priced with the whole ISR rearranged |
| I16 | `mouse.inc` `.boot3m` `kbm_move.pset` (boot's) | with item 5 taken, `mov al, 1`, `mov al, 0` and `mov [cur_dirty], al` go, and then `cur_dirty db 0` | -7 image, -1 `.text` | boot | CROSS-FILE 1 |
| I17 | `mouse.inc` B3SECT `mou_uart` (boot's on big/small/emu, `.ovl` on mega) | `sub al, 0x55 / cmp al, 1 / SKIPAL1 / .no: clc` for `cmp / jne / stc / jmp / clc` | -2 boot-once | boot | CROSS-FILE 2 |
| I18 | `sched.inc` task_yield's kern_emu site (sched's) | SPEC.md 136.10.1's other half: the AX bank moved into `vmm_poll`, `push cs / pop ds` | est. -6 emu | kern_emu | CROSS-FILE 3 |

## REFUSED (this pass)

* **`cur_move`'s "not moved" test moved into `cur_move`** (one copy for
  `mou_apply` and `cur_lazyend`, est. -10): `cur_lazyend`'s common answer is
  "not moved", which would then pay a call and a ret (+43 clocks on every
  `gfx_unlock`), and `mou_apply`'s bar test sits between the compare and
  the call.
* **The PC1 first scan through `neg`/`add`/`and 7Fh`**: three bytes longer,
  and not identical for a driver byte above 7Dh.
* **`mou_apply`'s lock flag and owner as one word load** (-6 instead of
  item 4's -3): +2 clocks on every packet's common arm.
* **`cur_move_mono`'s `add ax, cur_save / add ax, cur_savex` as one add**
  (-3): a sum of two relocatable labels (TECHNIQUES E).
* **`kbm_dropf` through the rare door or `api_far`**: 5 bytes either way.
* **`mou_hotplug`'s stamps in AX** (accumulator stores): `mou_pall` takes AX.
* **`vmm_poll`'s busy exit as `jnz <a ret>`** (-1): no `ret` in short reach
  (the mouse's data precedes it).
* **`vmm_drn` on the stack** (`push cx / loop`): CL/CH are the READ verb's
  answers.
* **`kbd_ovflow` with `les`** for head and tail: the full path then reloads
  ES = 0, +2.
* **MOU_DECODE_MS's buttons by `rcl`**: 72 clocks flat against 68/72.
* Every REFUSED line of `ksp21/input.md` and `ksp23/drv.md` still holds and
  was not re-proposed.

## READ / NOT READ

**Read closely (source, with the kern_big listing beside it for most):**
mouse.inc 418-516 (MOUPRIV, mou_pout, mou_pall), 1146-1730 (mou_settle,
mou_newround, mou_lockon, mou_hotplug, mouse_unhook, mou_vset, osapi_mouse,
osapi_mouse_rel), 1763-1875 (mou_p2wr, the writers), 2398-2670 (mou_p2_off,
mou_p2_cb, mou_p2_isr, mou_p2_byte), 2793-3720 (mou_clamp, KBM_SCAN/KBM_EAT,
kbm_isr, kbm_i15, kbd_bit, kbd_track, kbd_down, osapi_key_map, kbd_ovflow,
kbd_ovspend, kbm_poll*, mou_evfill), 4204-5015 (kbm_dropf, the state,
mou_isr/mou_isr_body/mou_eoi, mou_byte, osapi_mouse_feed, mou_apply_abs,
mou_whl_*, mou_apply), 5068-6600 (cursor_show/hide, cur_put/get_mono,
cur_restoreu, cur_saveu, cur_vspan, cur_geom, cur_unlazy, cur_lazyck,
cur_lazyrect, cur_lazyend, cur_shape_set, cur_busy*, cur_move_multi,
cur_move, cur_move_mono, cur_draw), the data and `.bss` at the foot;
mouproto.inc; vmmouse.inc (all); keyboard.inc 1-188; serial.inc 1-90.

**Read once, not mined a second time** (a successor's best ground):
`osapi_mouse`'s re-hook arm, `mouse_unhook`, `mou_clamp.multi`, `cur_geom`,
`cur_vis`, `cur_unlazy`, `cur_busy_on`, `cur_shape_set`, `cur_move_multi`,
`cur_move_mono`'s `.meet`/`.krow` arithmetic and pass 1, `cur_restoreu` /
`cur_saveu` / `cur_vspan`, `mou_isr_body`, `osapi_mouse_feed`,
`kbm_isr` as a whole layout, `kl_control_x`, `ser_api_x`.

**NOT read as byte targets:** mouse.inc 547-1146 and 1878-2396 (`B3SECT` on
kern_big/small/emu = `.boot3`, boot's; `.ovl` on kern_mega) and 3754-4204
(`.boot3m`, boot's); kern_mega's own arms (`kbm_isr.pm`, `kbm_shf`,
`kl_rfp`, MEGA_SEG0 sites) beyond what the shared edits touch; the knob arms
(MOU_DIAG, GFXAUDIT, CURFIX, KHP_LAZYEND, NO_MOUPRIV, NOCURDISK).

## WANTS THE OWNER

None so far. (Item 9 changes flags `OSAPI_KEY_DOWN` never documented; if the
owner wants every flag identical, `and ah, [..] / add ah, 0xFF` keeps them
all and gives back one of the two bytes.)

## WANTS AN ABI BREAK

None found.

## CROSS-FILE

1. **boot (`.boot3m`, mouse.inc ~4018-4035, `kbm_move.pset`)**: `[cur_dirty]`
   has no reader (item 5). `mov al, 1`, `mov al, 0` and `mov [cur_dirty], al`
   can go (-7 image), and then `cur_dirty db 0` in `.text` (-1, mine: I kept
   it only so boot's hunk still assembles).
2. **boot (`mou_uart`, mouse.inc ~623, B3SECT)**: idea I17, -2 boot-once.
3. **sched (`sched.inc` ~1853-1861, kern_emu)**: idea I18.
4. **boot and m-hiber: three kernel-internal contracts changed under callers
   you own** - `mou_pall` now spends BX and DX, `mou_pout` DX, `mou_newround`
   AX (items 12, 13). At the base no caller holds any of them across the
   call (`mouse_init`'s six `mou_ov_pall` sites and its `mou_ov_newround`;
   `hbm_wake`'s two `mov bp, mou_pall / call hbm_kd`). **After the merge,
   re-read those sites**: a new use of BX/DX/AX after one of them is the only
   way this breaks.
5. **mem (`events.inc`)**: `mou_apply` now relies on `evq_push` keeping BX
   (item 3) and on `EVT_MUP = EVT_MDOWN + 1` (its %error already pins 1 and
   2; the message's wording about "loads EVT_MUP only on a 0" is now about
   `kbm_btn` alone).
6. **`docs/plans/khp1/patches/tools/instruments/pointer_ptrbench.py`** (an
   archived instrument, not under `tools/`) finds the `call cur_move` in
   `mou_apply.go` by its E8 byte: it is a `jmp` now.

## ROWS TO RUN (named, not run)

`mouseup`, `mousess`, `mouwheel`, `mouerrq`, `mouresume`, `serlease`,
`curshape`, `wheel`, `inputchk`, `dosmouse`, `dosmouevt` (serial decode,
mou_apply, the cursor); `ps2mouse`, `p2restore`, `p2hiber`, `wheelps2`
(PS/2 decode, mou_p2_cb's neighbours); `kbd4f`, `kbdburst`, `kbdpreempt`,
`kbmadopt`, `keymap`, `dosaltenter`, `pc1mouse` (kbm_isr, kbd_ovflow,
kbd_down); `vmmouse` (kern_emu); `disp*` cursor rows (`dispfsx`,
`dispfsxcga`, `dispfsxherc`, `curshape`, `deskflash`), `uiblock`,
`win1bpp`; `dispreboot`, `mouresume`, `p2hiber` (mouse_unhook, mou_pall);
`small128`; `hotpar`, `api-abi` (fast); kern_mega: `mega-mouseup`,
`megapmmouse`, `mega-kbdburst`; `buildmatrix` (MOUDIAG, NOMOUPRIV, CURFIX
must still assemble). The names are from `ksp21/input.md`'s table and
`tests/suite.py`; the final note will re-check each against the registry.

## DEFECTS FOUND

1. **SPEC.md 19235 and 19570 say `vmm_dsp` is written in line in
   `vmm_poll`** ("until §136.10's size pass put it in line"), while
   136.10.1 says that pass was dropped at the merge - at the base the code
   had `vmm_dsp` as a routine, so two SPEC sentences described code that did
   not exist. Item 16 makes them true again; 136.10.1 needs the sentence.
2. **`[cur_dirty]` has had no reader** since (at least) big-review
   2026-11-08's `cursor:mc-1`; SPEC.md 7 still describes it as the
   catch-up's flag. Item 5.
