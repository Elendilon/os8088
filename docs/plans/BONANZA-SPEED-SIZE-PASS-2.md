# Bounce Bonanza: second speed pass and a size pass (2026-11-29)

Status: IN PROGRESS. The session that started this pass ran out of capacity
before the final measurement and the soak. This file is the hand-over: what
landed, what each agent measured, what is unproven, and what to do next.

The owner's ask: one more speed pass now that real courses are in the game
(docs/reports/BONANZA-COURSE-PERF-2026-11-28.md says several run late), split
by component across agents; then a disk-size pass on the courses, the kit and
tile rendering, paying at most a little speed.

## 0. READ FIRST: the BZDEV build does not assemble at this commit

The shipped define set assembles (`bonanza.bin` 54,038 bytes against the dev
art, 53,665 at 3ab8de3). The BZDEV=1 build fails `package too big`: it had
117 bytes under `APP_MAX_SIZE` at 3ab8de3 (image 55,117 + bss 9,790 of
65,024) and the merged work adds about 373, so it is about 256 bytes over.
**Every Bonanza emulator row uses the BZDEV tree (`bonanza_ring.dev()`), so
those rows cannot run until room is made.** Nothing in this pass has been
through a soak row.

Ways to make the room, cheapest first:

1. `docs/plans/bonanza-pass2-patches/phys-c2-refill-UNMEASURED.patch`: a whole-row
   `bz_fill`, `bz_win9i`'s six-and-three removed, `bz_owner` on doubled
   indexes. BZDEV image -289 bytes, bss -12, which is enough alone. Equal to
   the model under unicorn on eleven courses; NOT run on CASTL, the test
   routes, the replays, split/FIELD or `fam_host`, and never measured for
   speed (predicted 4.4k -> 1.2k a refill). Prove it, then land it.
2. `docs/plans/bonanza-pass2-patches/write-candidate.patch`: the box writer rewrite, -14 image, -2 bss.
3. Trim BZDEV-only code (BZDEV adds about 1,450 image bytes and 102 of bss).

## 1. What landed (merged into `bounce-bonanza`)

| branch | commit(s) | what | bytes (image) |
|---|---|---|---|
| `bzsize-kit` | f7b87aa | kit F library stored 2-D predicted, `bz_kxf` (SPEC.md 137.37.14) | +65 |
| `bzspeed-famb` | 2fb39b8, 3b507d4 | see-saw STEP sleeps to its wake, one walk; archway and glass CELL in line (SPEC.md 137.42.16) | 0 (see-saw part +174) |
| `bzspeed-phys` | 6b6d9a7 | a quiet prop window runs wave 2's steps; posts, `bz_psync`, `bz_sdoor` skipped when nothing needs them (SPEC.md 137.13.8) | +68 |
| `bzspeed-props` | 4a646d9 | a due lane waiting for the wheel is marked PEND and not re-walked; clock-second loop as a byte scan (SPEC.md 137.19.10 item 15) | +37 |
| `bzspeed-compose` | c90249f | `bz_mkboxes` one-rect path; `bz_boxc`/`bz_occ` push less; `bz_blit` short jumps (SPEC.md 137.11.10) | +113 |
| `bzsize-pack` | d5ff49f | deeper LZB parse for Bonanza's parts, host only (SPEC.md 20.12.7.6, 137.15.9) | 0 |
| `bzspeed-sched` | 05db8af, 38bc77c, 9f8114e | the retrace wait runs every due step and then ONE STEP AHEAD (the pre-step) on CGA and Hercules; VGA keeps the old rule (SPEC.md 137.4) | +70 |

All seven merged without a conflict. The merged tree's shipped define set
assembles; the full `make bonanzadisk` and `make` were run once on the merge
(see section 5 for their result).

## 2. Measured by the agents (MartyPC, route demo through R, sound on)

Each figure is one agent's branch against 3ab8de3, not the merged tree. The
merged tree has NOT been measured.

Scheduler, one build, old rule against pre-step (on time / late frames /
busy mean):

| | old | pre-step |
|---|---|---|
| KEEP CGA | 70.0% / 449 / 64.7k | 77.6% / 358 / 51.5k |
| MILL CGA | 90.8% / 278 / 51.3k | 93.6% / 198 / 42.4k |
| CASTL CGA | 91.8% / 257 / 49.8k | 93.9% / 195 / 40.1k |
| KITE CGA | 93.2% / 124 / 52.2k | 95.2% / 88 / 43.9k |
| DOWN CGA | 94.5% / 143 / 48.2k | 95.0% / 129 / 42.1k |
| KEEP Hercules | 72.7% / 358 / 71.4k | 79.5% / 285 / 54.4k |
| KEEP VGA | 89.1% | 87.3% (worse, so the VGA is gated off) |

Run-to-run noise is about 1.5 points.

Families, clocks a physics step, every family hook together: MILL 6,491 ->
3,091; CASTL 6,627 -> 1,010; KEEP 14,060 -> 7,827.

Physics, KEEP CGA, clocks a step: 23,618 -> 22,753.

Props, `bz_props` clocks a frame / a late frame: KEEP 9,130 / 22.4k ->
5,400 / 12.6k; MILL 3,756 / 10.5k -> 3,337 / 9.1k.

Compose, box compose part a frame: KEEP 14,255 -> 12,738; MILL 13,761 ->
12,158; KITE 15,823 -> 14,140.

Kit: `BONANZA.O88` 236,838 -> 235,014 bytes; RAM held unchanged; about
+0.15 s at the window open (priced under unicorn).

## 3. One behaviour change for the owner to accept or refuse

The pre-step: in live play on CGA and Hercules a step run in the wait reads
the keys up to about half a refresh earlier than a step at the top of the
frame would (predicted about 9 ms more from key to glass; not measured).
Replays and demos are unaffected. `bz_epol` = 1 is the old rule.

Compose also changed one owner-specified detail: the cue's rows use the
blit's own loop, about 8 to 12 clocks a pair more (predicted).

## 4. Unproven, owed before this pass is called done

- See-saw: CASTL's demo on the final one-walk version was not re-run (it
  passed on the earlier three-walk version). MILL and KEEP passed.
- Props: the old-against-new comparison had finished CASTL, DOWN, HOP and
  KEEP CGA with only `bz_latt` mark differences; KITE, LODE and MILL were
  still running. Its red arm was never run. The `defer` red arm's second
  patch in `tests/bonanza_ring.py` was removed and not re-assembled.
- Compose: Hercules after-run not made; `bonanza_blocks` item 4 and
  `bonanza_av` not run on the final tree.
- Scheduler: the last commit (VGA gate) assembled only. `bonanza_phys`
  `cut_check` and `bonanza_ring` were edited and not run. Expected to move:
  `bonanzaring`'s LOW scenario lead coverage, `bonanzaperf`'s one-step-miss
  rule and its "spare idle" line.
- Kit: the package was assembled from the base art with only the kit part
  replaced; `--selfcheck --only kit` passed on FIRST only.
- The merged tree as a whole: no emulator run, no soak row.

Rows to soak once BZDEV fits: bonanzaphyshost, bonanzaphys, bonanzaring,
bonanzawheel, bonanzaperf, bonanzademo, bonanzareplay, bonanzablocks,
bonanzacourse, bonanzaexit, bonanzagame, bonanzapath, bonanzamega,
bonanzawide.

## 5. Not landed

- Box write (`docs/plans/bonanza-pass2-patches/write-candidate.patch`): `bz_boxw` rewritten with
  unrolled blocks and one gate; exact on the CGA, Hercules col/rows/vr not
  run, never measured. `tests/bonanza_ring.py`'s `fastwrap` red arm needs a
  new anchor.
- Kit re-cut at MIN 2 (-3,095 bytes, +11.4KB RAM held): the cut was
  OOM-killed twice. To resume: `KIT_MIN = 2`, `bbcourse.py kit` alone (about
  2.5GB), re-stamp the three authored demos, compare piece for piece.
- Wind, water and magnet (`docs/plans/bonanza-pass2-patches/famc-wind-water-magnet.patch`,
  on 3ab8de3): wind's STEP only at its wake, water's CELL cull, a tighter
  magnet STEP. Measured on its branch: `wd_step` on KITE 4,819 -> 1,317
  clocks a frame, `wa_cell` on DOWN 7,171 -> 1,394 a call, `mg_step` on LODE
  1,172 -> 784; KITE on time 93.1% -> 96.2% (one run each). Held back
  because it adds a hook entry (`BZ_FHENT` 52 -> 53, bss +8, `bbcourse.py`
  changes), its full build never ran, and the final magnet text has no host
  run. Its SPEC.md edits touch 137.25.6.11, which the see-saw commit also
  edited. Wind relies on the dispatcher calling a slot whose wake is not
  ahead on every step.
- Demos as a bit stream and the reserved rows sharing a paragraph: scripts
  only, in the session's scratch directory, which did not survive it. The
  measured prototype: a recency list with gamma codes packs the twelve demos
  to 3,195 bytes against LZB's 5,210; the demo rows must become plain
  `OP_LAZY` (+50 bytes of image), and `bz_rz` is about 115 bytes.
- The dispatcher with gate, spike and turntable
  (`docs/plans/bonanza-pass2-patches/famcore-dispatcher-gate-spike-turntable.patch`,
  on 3ab8de3): `bz_fstp` forces every STEP only on a material change or a
  respawn; the three families wake at the nearest turn of their timers;
  `bz_ftnext` and `BZ_FTNEXT` removed. BZDEV image -155 bytes, bss -2, which
  is most of the room section 0 needs. Exact on KEEP's demo and the three
  families' host scenes; NOT run on MILL, CASTL, KITE or DOWN and never
  measured on MartyPC (a host estimate says `bz_fstp` 10,633 -> 6,659 a step
  on KEEP). **It does not compose with the see-saw commit as it stands**:
  it stops reading `bz_fwall`, which the see-saw's `bz_capture` wake now
  sets, so the two must be reconciled by hand and re-proved together.
- The VGA arm (`docs/plans/bonanza-pass2-patches/vga-arm.patch`, on
  3ab8de3): `BZV_BOXW` 5,181 -> 4,280 clocks a call, `BZV_BLIT` 4,953 ->
  4,634, `BZV_ROW` 5,935 -> 5,368, `BZV_COL` 23,274 -> 16,079 (measured,
  KEEP on `os8088_xt_vga`); busy mean 95.3k -> 92.2k. On time read 85.8% ->
  84.8% in one run each, inside the noise. `bzvga.bin` +150, package bss
  +12 (which the BZDEV build has no room for). Same card bytes under unicorn
  on KEEP. Held back because it reported after the final build started;
  `bonanzablocks` was not run and the `vcolent` red arm's anchor in
  `tests/bonanza_ring.py` must be re-made.
- `bz_exitchk` off the key map (`docs/plans/bonanza-pass2-patches/misc-exitchk-keymap.patch`,
  on 3ab8de3): Alt+Enter's edge read from the `OSAPI_KEY_MAP` copy instead
  of `os88alt_edge`'s far call (a new `OS88ALT_MAPONLY` guard in
  `apps/os88alt.inc`). `os88alt_edge` measured 650 clocks a frame; about 60
  predicted after, not re-measured. Image -14 bytes. Equal under unicorn
  over 611 frames with random keys. Held back because it reported after the
  final build started. Built and reverted by the same agent, unmeasured: a
  camera rest path (predicted -500 on at-rest frames, +30 bytes), the
  speaker fold only when dirty (-250, -43 bytes), a byte-wide sound event
  sum (-68).

Findings worth building next (all measured at 3ab8de3 unless marked):

- A refill step on KEEP averages 80.9k clocks, more than a CGA frame: the
  forced family STEP about 39k (CELL zeroes every wake), CELL hooks 22k,
  engine 9.6k. All eight real courses have rails, so `bz_win9i` never runs
  incrementally on them. This is what the remaining late frames are.
- `bz_fstp` costs about 1,400 clocks a step with every slot asleep; one
  "earliest wake" word would return in about 120 (predicted -900 a step).
- On KEEP 49 of 74 `bz_fref` refills are the see-saw changing pose with no
  plate cell in the window; the model is identical without them. It is a
  model change, so the owner's call.
- Gate STEP 17,350 and CELL 9,407 a call on KEEP; turntable STEP 9,961;
  spike STEP 5,559.
- Pre-running a pending `bz_fref` refill in the idle wait (not built).
- `BZ_EROOM` assumes a worst step of 21.8k; KEEP's is p90 45k, max 125k.
- KEEP's late frames are mostly two-box contact frames (264 of 452).

## 6. Size pass

Research: docs/reports/BONANZA-SIZE-RESEARCH-2026-11-29.md. Landed: the
predicted F library (-1,824) and the deeper LZB parse (-2,561 measured on
the BZDEV package). Still to build at no frame cost: the kit re-cut (-3,095)
and demos as a bit stream (-1,804). For the owner to decide: kit as an LZ preset dictionary (-4,762,
amends the part-decompress contract), LZB for the code image (-4,987, +1.1 s
a window open), tiles rendered on the guest (-13.5KB, +1 to 3.5 s a launch),
dropping the four prototype courses (-36,131).
