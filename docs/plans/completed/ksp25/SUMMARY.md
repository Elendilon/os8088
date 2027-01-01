# Kernel size pass 25: the closing record

Branch `claude/kernel-size-pass-tna2g5`, base `f04724c0a`. The brief is
`BRIEF.md` and each area's note beside it is the authority on its own items.
This file is the merged figure, the fixes made after the merge, what ran, and
what is left. The owner's words: *"lets run a indepth kernel size pass. No ABI
breaks for this one ... Small, big, mega are all in scope"*, and then *"Go for
the rows and fixes for known issues."* `tools/abi.lock.json`, `apps/` and
`drivers/` are untouched.

## BASE AND TIP (assembled, `kernsize --json`)

The base was measured at build 897. The tip's commit count is past 1000, so
each kernel's About line is one byte longer than the base's (`.cold` +1,
included below and in nobody's item); pin `OS88_BUILDNUM` for a like-for-like
pair.

| | base | tip | delta |
|---|---:|---:|---:|
| **kern_big** `.text` | 39,923 | 38,754 | -1,169 |
| `.bss` / `.lowbss` / `.vga` | 5,017 / 5,358 / 2,241 | 5,012 / 5,356 / 2,152 | -5 / -2 / -89 |
| `.cold` | 37,461 | 36,401 | -1,060 |
| resident | 90,336 | 88,011 | **-2,325** |
| `KERN_SIZE` | 95,744 | 93,184 | -2,560 |
| **kern_small** `.text` / `.bss` / `.cold` | 28,835 / 2,795 / 20,443 | 27,974 / 2,791 / 19,805 | -861 / -4 / -638 |
| resident | 54,941 | 53,438 | **-1,503** |
| `KERN_SIZE` | 56,832 | 55,296 | -1,536 |
| **kern_emu** resident | 90,341 | 87,985 | **-2,356** |
| **kern_mega, every section** (RAM is RAM) | 129,818 | 125,586 | **-4,232** |
| `.text` / `.bss` / `.lowbss` | 45,328 / 5,240 / 5,600 | 44,033 / 5,235 / 5,598 | -1,295 / -5 / -2 |
| `.cold` / `.mega` | 50,162 / 23,152 | 48,616 / 21,768 | -1,546 / -1,384 |
| `KERN_SIZE` at boot / `MEGA_RESIDENT` | 137,216 / 61,952 | 133,120 / 60,928 | -4,096 / -1,024 |
| `tests/megaseg.txt` reading (allows 3,392) | 3,387 | 3,350 | -37 |

`make budget-check` passes all four with no grace: 93,184 of 100,864
(kern_big, kern_emu), 55,296 of 64,000 (kern_small), 60,928 of 68,096
(kern_mega).

**Boot-once** (disk bytes and blob sectors, never resident): `.boot2` -58 /
-281 / -58 / -58 (big / small / emu / mega), `.boot3` -16 / -64 / 0 / -16,
`.ovl` -143 / -104 / -142 / -146. **kern_small's blob is six sectors, was
seven, and its boot is one `int 13h` shorter** (9 to 8). `KERNEL.SYS` packed:
85,680 to 83,776, 52,560 to 50,800, 85,696 to 83,824, 120,304 to 117,312.

**Modules**, unpacked image / packed file:

| | kern_big | kern_small | kern_emu | kern_mega |
|---|---:|---:|---:|---:|
| all | **-1,242 / -851** | **-423 / -328** | -1,242 / -792 | **-1,266 / -885** |
| CPWIDE.DRV | -328 / -194 | | -328 / -169 | -328 / -204 |
| CTRL.DRV | -282 / -255 | -110 / -101 | -282 / -239 | -273 / -243 |
| DISKOPS.DRV | -208 / -150 | -182 / -145 | -208 / -143 | -211 / -159 |
| HIBER.DRV | -141 / -38 | | -141 / -49 | -185 / -55 |
| WIN95.DRV | -97 / -78 | | -97 / -71 | -106 / -82 |
| SERIAL.DRV | -84 / -58 | -84 / -58 | -84 / -58 | -82 / -59 |
| KEYBOARD.DRV | -47 / -28 | -47 / -28 | -47 / -28 | -42 / -23 |
| DOCK, EXTD, DESK | -55 / -50 | | -55 / -38 | -39 / -59 |

FORMAT.DRV packs 1 byte larger on kern_big and kern_emu, FDLG.DRV and
FILECP.DRV 2 each on kern_small, STIKMENU.DRV 2 on kern_emu: same images, other
relocated addresses, lz4's parse.

## FIXES MADE AFTER THE MERGE

Each is a commit of its own. The harnesses are in `fix-harness/` (`kh.py` runs
a kernel routine under unicorn off an assembled image; `lst.sh` assembles one):
each is red against the base and green at the tip.

| fix | bytes | check |
|---|---|---|
| **boot**: a `.rerun` starts the loading screen again (SPEC.md 18.93.1) - the latch is in the blob, the words it vouches for were in the image the second load overwrote, and the screen stayed black to the desktop | blob +8 on every kernel, no sector, 0 resident | the loader harness with a ROM that flips a head early: `[spl_live]` 1 at the handoff (0 before), the dialog and bar on the glass |
| **gfx**: a disabled glyph in white ink is stippled (SPEC.md 76.6.2) | `.text` +24 big / emu / mega, 0 small | `t_fontdis.py`: 1,500 cells a kernel against the glyph's own picture on a 1bpp plane; every live and every black cell equals the base's |
| **drv**: the Control Panel's close walk keeps its class count over the driver. **Not latent after all**: HTTPFS.DRV's close, writing its settings, answers CX = 100, which ended the walk before the joystick's and the Zip's classes | `.cold` +2, 0 small | `t_cpclosed.py` |
| **assoc**: the rebuild's "once" has a byte of its own (it was volume 7's bit in `[assoc_dead]`), and `assoc_go` keeps the app slot over a redirected volume's driver | `.cold` +6, `.bss` +1, 0 small | `t_assoc.py` |
| **desk**: kern_mega's `desk_need` saves the outer bracket's high cluster word | `.cold` +8, kern_mega only | `t_desk.py` |
| **files**: a Disk window is `W_MENUS` **and** `W_SEG` = 0 in `fm_choose` and `fm_bar_gate_x` (SPEC.md 12.3) | `.cold` +9, kern_small +4 | `t_fm.py` |
| **wm**: `wm_pref_now`'s header said a half-zero size pair is written; the code refuses it, SPEC.md 11.100.1 did not say, and no table in the tree has one. The header and SPEC.md follow the code | 0 | read; every `OS88_PREFER` site |
| **kern_mega parity**: `mou_p2_isr`, `kbm_isr`, `mou_isr`, `mou_isr_body`, `sch_rhook`, `sch_isr`, `sch_switch`, `mega_lincopy`, `dsk_xfer`, `dsk_runcap`, `dsk_next_clus_x`, and `mega_xs`, `mega_svc`, `mega_p2d` back at even shifts | `.text` -2, `.cold` +3, `.mega` 0; no other kernel moves | `tools/os88rdiff.py` and the two maps |

Together: kern_big and kern_emu +42, kern_small +4, kern_mega +51.

Left at an odd shift on kern_mega, on purpose: `mega_t08` (even now, odd at
the base), `mega_irqrom`, the `mega_pcin`/`mega_pcout` stubs and `mx_lcopy`
(a `rep movs`), a pad byte each for an entry of a few instructions.
`tests/unit/t_hotpar.py` still gates kern_big and kern_small only.

## WHAT RAN

Agents ran no rows. After the last fix, one scoped soak of the rows the notes
named and the fixes' own: **675 rows: 668 ok, 6 failed, 1 skipped**
(`win16calc`, which needs the Windows sample programs). `buildmatrix` ran alone.
Every failure was run again alone, and all six pass at the base: each is a
CHECK that carried a copy of what the pass changed, none is a kernel fault,
and no kernel hunk was reverted. Each was fixed in the row and passes now:

| row | what it had | what changed |
|---|---|---|
| `dirwsize` | the cache's claim as `mul cl` and a shift by 5 | one multiply by `DSK_RAH_SECS * 32`: the row reads either form (red with the constant halved) |
| `wakedrain` | 14 source LINES after a drain | a longer comment pushed the `EVT_WAKE` past it: it counts lines of code (red with the wake arm gone) |
| `toast` | the fault toast's `mov si, mega_fkmsg` | SI walks there off `mega_fkq`; the walker learnt `pusha`/`popa`, and the registry line follows |
| `resident` | `vid_detect` calling `bvs_apply` | it falls into it, and the walk stopped at a label `-Le` lists twice |
| `kbdlayoutfont` | `font_run_cell`'s old blank-cell arm | `FONT_BLANK_IX`'s load is left out of the slice as the range branches are |
| `smallfrag` | the icon store MUST move when Paint opens on the 128KB machine | kern_small's heap starts 1.5KB lower, so Paint's claims end below it: it stands, its bytes kept. One of the two caches must still move |

On **86Box**, beside the rows that ran there (`megafdnat`, `megarmb286`,
`megabrdg86`, `megargw86`, `megahw86`, `hma286`, `megacz`, `megacurdisk`,
`box-*` ...: all ok):

* a **286** (AMI BIOS, 12.5 MHz, 1MB) boots kern_mega through the reset path
  (the deliberate triple fault at `mega_svc_lo.r286s` and the landing behind
  it), enters protected mode and lists B: through the native floppy;
* the **386SX-16** (`vm/386sx-doom`) runs DOOM through the rewritten
  `SEG_FLAT32` / `SEG_CALL32`: title, menu, E1M1;
* the **486DX2-66** (`vm/486-vlb`) runs VoxelCopter: title, a mission, the gun;
* the only faults in the log of any of the three but the reset are the two
  #GPs `mega_strcal` raises on purpose, and the base raises the same two.

Then `make test-full`: **83 passed, 0 failed, 1 skipped** (`pd360`, which needs
the PageDesk host tool). `buildmatrix`, every knob kernel: ok, 553 s.

## LOOKED AT

MartyPC, one boot each on the VGA XT, a Hercules 5150 and kern_small on the
128KB CGA 5150; QEMU's VGA for the wide panel.

* The loading screen: the spinning digits, the bar and its percentage on VGA
  and Hercules; the desktop behind it with both drives.
* A Disk window (B:'s four folders; kern_small's A: with its six entries, sizes
  and status line), the About box (its version, build and adapter lines), and
  the Control Panel's narrow face: all eleven pages on VGA, all ten on
  Hercules (no Display page there), all five on kern_small, greyed controls
  stippled.
* The wide panel: all eleven pages, icons, wells, lists and the status line.
* Shut Down: the confirm box, then the spinner turning over "You can now turn
  off your computer." on all three.

Nothing out of place was seen on any of them.

## DEFECTS FOUND AND LEFT

Every one is in its area's DEFECTS FOUND, with the routine and the fix.

* **`cpw_paint` tests the page's and the status line's damage with a stale
  CX** (`m-cpw.md` 1): a damage rect in the lower right of the wide Control
  Panel may not be repainted. +5 to +10 of CPWIDE.DRV. Read, not yet seen on a
  machine.
* `OSAPI_XMEM_SEL` refuses a block NAMED at or above 16MB (`mega-e.md` 1,
  -4).
* The reflection and `mega_hibnc` read `.lowbss` through SS on a lent stack
  (`mega-b.md`, `mega-c.md`: big-review's BR-13, a planned batch).
* `mega_c32_busy` outlives a package closed inside a `host_cb`, and its test
  and set are not atomic (`mega-g.md` 1, 2).
* A fall-back's `[mega_fdpend]` can outlive its call: at most one spurious
  strike (`mega-d.md` 2).
* `mega_drvup` sizes a 64KB driver image as 0 (`mega-f.md` 2; none ships).
* Stale test controls: `tests/megasbgap.py`'s documented red poke, and
  `tests/kbdlayouttext.py --negative-release` (`mega-d.md`, `m-desk.md`).

## DEFERRED (sound or nearly, not built)

**LANDED AFTER THE CLOSE**, each in a commit of its own with its harness in
`fix-harness/` (the figures at the top are the close's and do not include
them). Together, the defect below included: **kern_big and kern_emu -130,
kern_small -70, kern_mega -241 in every section** (`MEGA_RESIDENT` -512, to
60,416; `tests/megaseg.txt`'s reading 3,350 to 3,296), DISKOPS.DRV -340
(-312 on kern_small) and kern_small's FILECP.DRV -44.

| batch | assembled | proof |
|---|---|---|
| `gfx-softgfx` (softgfx.inc S1-S7) | `.text` -76 big / emu / mega, -70 small; every 1bpp fill, save, restore, span and blit faster | `t_softgfx.py`, 14 planted breaks |
| `assoc`'s batch B (filecp.inc) | `.cold` -50 big / emu, -59 mega; FILECP.DRV -44 image / -28 packed (kern_small) | `t_filecp.py`, 8 planted breaks |
| `mega-b` batch 2 (the reflection, R1-R16) | kern_mega -102: `.text` -54, `.mega` -48, `MEGA_RESIDENT` -512; every reflection faster (-50 to -75 clocks on LOW_SEG) | `t_megasvc.py`, 14 planted breaks; `megarmb286` on 86Box's 286 |
| `m-disk`'s clone registers (diskops.inc) | DISKOPS.DRV -340 image / -220 to -235 packed (big, emu, mega), -312 / -223 on kern_small and its claim 16 -> 15 granules | `t_clone.py`: the real kernel over floppy images, every `int 13h` and sector compared, 14 planted breaks |
| `wm_timer` (wm-a item 18) | `.text` -2 big / emu / mega (-3 and a parity byte) | `t_wmtimer.py`, the order of the stores included |

And one defect `t_filecp.py` found, fixed in a commit of its own: **a copied
EMPTY file arrived two bytes long** on kern_big, kern_emu and kern_mega
(`fcp_xfer` loaded `FERR_IO` = 2 over the first chunk's count of 0 before it
stored it, so the create wrote two bytes of the copy buffer). `.cold` -2;
`fcpcopy` copies an empty file now and compares it.

Nothing of the five is left. One scoped soak of the rows that cover them, once,
after the last: **78 passed, 0 failed, 0 skipped** (the 1bpp fills and blits,
the copy engine on all three kernels, the cloner and the image verbs, the
reflection under Bochs and on 86Box's 286, the timers); `fcpcopy` and
`mega-fcpcopy` copied the empty file.

And about 700 smaller ideas in the notes' IDEAS lists. The largest single ones,
all estimates: `mega_claimregrowf` -95 (mega-e 35), `spl_step`'s shared frame
-82 blob (boot B), DISKOPS and FSCHECK's inline-word doors -70 and -57 image
(m-disk 1, 11), HIBER's `hbm_geom` pair -65 and `hbm_extat` -45 (m-hiber 8,
10), `.lowbss` as an RMD row -55 (vid I4), CPWIDE's page vector table -50
(m-cpw 5), `drv_fptr` and `DRVR_TITLE` -36 and -26 (drv 2, 3), `mega_capon`
-29 and faster (mega-a 4), `mega_k09`'s registers -26 and faster (mega-a 1),
the two rebase walks -26 (mega-f 33), STIKMENU.DRV's list -176 towards a
granule (m-desk).

## LEFT FOR THE OWNER

Trades the notes put to the owner, none built (bytes saved, then the price):

* kern_big's blob to six sectors, the status line in `.boot3`: a sector less
  before the bar, +430 `.boot3` and 512 bytes of boot-time lift (boot 1).
* kmain's tail into `.boot3`: -30 on every kernel, and the first desktop
  frame is drawn before the heap is compacted (core 2).
* The Dock's fourteen far doors as patched jumps: -42, self-modifying (desk).
* The `[mem_cp_busy]` guards against a relocation proc that claims or frees:
  -35 (mem 1). The package-argument guards on TASK_SPAWN / TASK_ALIVE /
  FSX_RUN: about -30 (sched 2).
* Two diagnostic counters behind their knobs: -12 on every kernel (sched 1).
* Speed for bytes: `drv_blk_call_x` -12 for 51 cycles a block call (drv);
  `dsk_clus2lba_x` -6 for 60 clocks (disk-a); the decoder's feed tests -13
  (load); three UI-pass tests -15 (ui); `wm_clip_t1` -10 and `wm_su_owed` -5
  (wm-b); kern_mega's 4-byte exception stubs -16 (mega-a 1), the floppy's
  write-flag mirror -10 (mega-d 1), `mega_ldt_alloc` and `mx_maxrun` -13
  (mega-e); HIBER.DRV `hbm_extat` -6 for 32 to 129 ms a resume (m-hiber).
* `fsx_caps` offering a mode `fsx_mode` refuses inside a real-mode bracket:
  -4 on kern_mega and a changed answer (vid).
* Whether kern_mega's parity should be gated in `t_hotpar.py`: every later
  cut would then owe it a pad.
