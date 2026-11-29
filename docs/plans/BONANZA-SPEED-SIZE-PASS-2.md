# Bounce Bonanza: second speed pass and a size pass (2026-11-29)

Status: IN PROGRESS. Sections 1 to 9 are the first session's hand-over and
are kept as written. **Section 0a is what the second session (pass 3, same
day) landed on top of it; read it first.**

## 0a. Pass 3: what landed after the hand-over

Branch `bounce-bonanza` at 383033cc4, pushed. Every patch in section 3 is
merged; nothing in `bonanza-pass2-patches/` is still waiting.

| piece | commits | MEASURED (MartyPC, route demos through R) |
|---|---|---|
| exit check off the key map (3.5) | 61cacf1 | - |
| whole-row refill (3.3) | 3c193ca | BZDEV -289 image; physhost: every scenario equals the model |
| BZDEV test part BZTEST.BIN (section 1) | 99af8ac | BZDEV room 35 -> 402 bytes; shipped byte-identical |
| box writer and still-camera skip (3.4) | 1f091c1, 57c6557 | KEEP CGA `bz_boxw` 4,926 -> 4,147 a box |
| VGA arm (3.6) | d5bbaf4 .. b1691c4 | KEEP VGA busy mean 69,256 -> 66,285; column 23,166 -> 16,232 |
| dispatcher, one forcing rule (3.1, item 5.1) | bb4651f5e | KEEP CGA on time 88.3% -> 95.5%, late 205 -> 85 |
| wind, water, magnet (3.2) | 258bbc004 | KITE CGA 97.7% -> 98.7% |
| see-saw off-window refills dropped (5.2, owner-approved) | 42909be72 | KEEP refills asked 74 -> 31; demos old model = new at every step |
| earliest wake (5.5) | c3eb5a6bb | `bz_fstp` + tail KEEP 1,491 -> 1,102 (PREDICTED -900; a third of it) |
| kit re-cut, KIT_MIN 2 (8, owner-approved RAM) | 78c4c6357, c4a5d2aa8 | O88 -3,120 bytes; kit held +11.4KB |
| kit as each course's LZ dictionary (owner-approved) | 97437bc48, 8f137b6d1 | O88 -4,574 more; launch +20..54 ms kept, +80..369 ms moved (PRICED) |
| demos as MTF/gamma bit streams | 73782fd18 | packed demos 5,210 -> 3,352 bytes |
| `--part-alias`: 22 reserved rows share one paragraph | 73782fd18 | -416 bytes |
| blend check: an offset lattice never blends | e4508912e | CASTL, title, QSTP false findings gone |
| red trees pack like the Makefile | 383033cc4 | unpatched tree == `build/bonanza.o88` |

Sizes at 383033cc4: `BONANZA.O88` **223,088** bytes (232,932 at 3ab8de3's
merge, 236,838 at 3ab8de3), 221 of 354 clusters on `bonanza360.img`;
shipped image 53,794 + bss 9,756 (1,474 bytes under APP_MAX_SIZE).

The dictionary decides at run time (SPEC.md 137.37.16, 20.12.7.7): after the
decode it asks `MEMP_AVAIL`; if the largest free run covers the course's
arena reserve it KEEPS the course D paragraphs up its claim (no move, about
23KB held during play), else it moves down and shrinks. The suspended play's
shell part (about 12KB) is not counted in that test: an open question put to
the owner.

Retired red arms: `ttkept` and `arback` (a window cell kept from the previous
refill, impossible since every refill is whole). `pinitwk` was masked by
`bz_fwall` and is red again.

**Still owed by pass 3:**
- the scoped soak over the union (running at the time of writing,
  20261129-050204) and `test-full` once after it;
- a new dated course measurement (bzprof, 8 courses x 3 cards) on the merged
  tree, as docs/reports/, since 2026-11-29's report predates the families
  work;
- the launch times and the kept/moved choice on a real heap (an emulator
  boot), and kern_mega at run time (`bonanzamega`);
- section 5 items 3, 4, 6 and 7's remainder; KEEP's gate turn step walks all
  17 records at about 11.7k a turn (a list of only the timed bridges is the
  next lever there).

The owner's ask: one more speed pass now that real courses are in the game
(docs/reports/BONANZA-COURSE-PERF-2026-11-28.md says several run late), split
by component across agents; then a disk-size pass on the courses, the kit and
tile rendering, paying at most a little speed.

Everything below marked MEASURED was read off MartyPC or a built file by the
agent named. PREDICTED means arithmetic or a host estimate. Each speed figure
is ONE BRANCH AGAINST 3ab8de3. **The merged tree has not been measured, has
not been booted and has not been through one suite row.**

## 0. Where things stand

- Branch `bounce-bonanza`, pushed. Base of the pass: 3ab8de3.
- Seven branches merged (section 2). Five more saved as patches in
  `docs/plans/bonanza-pass2-patches/` (section 3), each made with
  `git format-patch` against 3ab8de3, so `git am -3` applies them.
- The agents' worktrees, branches and scratch directories lived in the
  session's container and are gone. The patches, this file and
  docs/reports/BONANZA-SIZE-RESEARCH-2026-11-29.md are what survived.
- `docs/plans/bonanza-pass2-patches/bzprof.py` is the profiler every figure
  here came from (section 6.3). It is a copy of a scratch script and is not
  registered anywhere.
- The shipped define set of the merged package assembles (`bonanza.bin`
  54,038 bytes against the dev art; 53,665 at 3ab8de3). A full
  `make bonanzadisk` and `make` were started on the merged tree; whether
  they finished is in the session's last message, not here. Run both again
  before trusting a disk.

## 1. THE BLOCKER: the BZDEV build does not assemble

The BZDEV=1 build fails `package too big`. It had 117 bytes under
`APP_MAX_SIZE` at 3ab8de3 (image 55,117 + bss 9,790 of 65,024). The merged
work adds about 373 image bytes, so it is about 256 bytes over.

**Every Bonanza emulator row builds the BZDEV tree through
`bonanza_ring.dev()`, so no such row can run on this commit.** That is why
nothing here has been soaked. Fix this first; nothing in sections 4 to 6 can
start before it.

Bytes each merged branch added to the image (the agents' own figures):
compose +113, scheduler +70 shipped (the agent's BZDEV image read 55,230,
so more there), physics +68, kit +65, props +37, see-saw 0 (its part grew
instead), packer 0.

Ways to make the room, in the order I would try them:

1. **Land the dispatcher patch** (section 3.1): BZDEV image -155, bss -2.
   It is also a speed win. It needs reconciling with the see-saw commit
   first, so it is not a quick fix.
2. **Land the physics refill patch** (section 3.3): BZDEV image -289,
   bss -12. Enough alone. Needs its CASTL proof.
3. **Land the exit-check patch** (section 3.5): -14. Small, proven.
4. **Land the box-writer candidate** (section 3.4): -14 image, -2 bss.
5. **Trim BZDEV-only code or bss.** BZDEV adds about 1,450 image bytes and
   102 bytes of bss over the shipped set. The scheduler agent already
   dropped a BZDEV `bz_eroom`. Candidates the agents named: LATTICE's four
   counters under BZDEV only (shipped -27 bytes), hook entries from 8 bytes
   to 7 (-52 bss, two test edits), the dead `bz_fwall` writes if the
   dispatcher patch lands, a `bz_pread` rewrite (-24), the sound's dead
   second effect slot (-43, section 5).

Items 2 and 3 together give 315 bytes and are the shortest route: 59 bytes
of room afterwards. Items 1, 2 and 3 together give 472. Do not land the VGA
patch (bss +12) or the wind patch (bss +8) until the room exists.

Remember the rule this project already has (CLAUDE.md, *Design for bytes*):
the shipped build still has about 1,280 bytes under the limit. The limit
that binds is the measuring build's, and it will bind again on the next
pass unless BZDEV-only code is moved or trimmed for good.

## 2. What is merged, and what each piece still owes

| branch | commit(s) | what | image bytes |
|---|---|---|---|
| `bzsize-kit` | f7b87aa | kit F library stored 2-D predicted, `bz_kxf` (SPEC.md 137.37.14) | +65 |
| `bzspeed-famb` | 2fb39b8, 3b507d4 | see-saw STEP sleeps to its wake and walks its plates in one walk; CELL wakes it; `bz_capture` sets `bz_fwall`; archway and glass CELL in line (SPEC.md 137.42.16, 137.42.4, 137.25.6.11) | 0 (see-saw part 888 -> 1,062) |
| `bzspeed-phys` | 6b6d9a7 | a quiet prop window runs wave 2's steps; posts, `bz_psync`, `bz_sdoor`, `bz_lrecsi` skipped when nothing needs them (SPEC.md 137.13.8) | +68 |
| `bzspeed-props` | 4a646d9 | a due lane waiting for the wheel is marked `BZ_LA_PEND` and not re-walked; clock-second loop as a byte scan; `bz_lfoot` in line (SPEC.md 137.19.10 item 15) | +37 |
| `bzspeed-compose` | c90249f | `bz_mkboxes` one-rect path; `bz_boxc`/`bz_occ` preserve CX, SI, DS only; `bz_blit` short jumps; `bz_amodel` short jumps (SPEC.md 137.11.10.1, .4, 137.25.19) | +113 |
| `bzspeed-sched` | 05db8af, 38bc77c, 9f8114e | the retrace wait runs every due step and then one step ahead (the PRE-STEP) on CGA and Hercules; the VGA keeps the 2026-11-15 rule (SPEC.md 137.4) | +70 |
| `bzsize-pack` | d5ff49f | deeper LZB parse for Bonanza's parts, host only: `os88lz.lzb_compress(deep=N)`, `os88pkg.py --part-deep`, Makefile `BZPARTDEEP` (SPEC.md 20.12.7.6, 137.15.9) | 0 |

All seven merged without a textual conflict. A clean merge is not a proof
that they work together; section 4 lists what to check.

### 2.1 Scheduler (the biggest single win, and a behaviour change)

MEASURED on one build, `bz_epol` 1 (old rule) against 0 (pre-step), route
demo through R, sound on. On time / late frames / longest late run / busy
mean / p95:

| | old rule | pre-step |
|---|---|---|
| KEEP CGA | 70.0% / 449 / 24 / 64.7k / 136.7k | 77.6% / 358 / 27 / 51.5k / 127.1k |
| MILL CGA | 90.8% / 278 / 18 / 51.3k / 89.6k | 93.6% / 198 / 9 / 42.4k / 80.2k |
| CASTL CGA | 91.8% / 257 / 10 / 49.8k / 87.8k | 93.9% / 195 / 7 / 40.1k / 78.3k |
| KITE CGA | 93.2% / 124 / 8 / 52.2k / 84.0k | 95.2% / 88 / 3 / 43.9k / 77.7k |
| DOWN CGA | 94.5% / 143 / 7 / 48.2k / 82.1k | 95.0% / 129 / 5 / 42.1k / 76.0k |
| KEEP Hercules | 72.7% / 358 / 30 / 71.4k / 154.9k | 79.5% / 285 / 27 / 54.4k / 134.6k |
| KEEP VGA | 89.1% | 87.3%, wait overruns 24 -> 56 |

Run-to-run noise is about 1.5 points. The VGA got worse, so the last commit
gates it to the old rule. `BZ_EROOM` 6500 against 8000 showed no resolvable
difference and stays at 8000.

Owed:
- The last commit (the VGA gate, +14 bytes) was assembled only. Re-measure
  KEEP on the VGA and confirm it reads as the old rule did.
- `tests/bonanza_phys.py` `cut_check` was edited (it holds a wait step's
  respawn for the frame that draws it) and not run.
- `tests/bonanza_ring.py` was edited (the step-due test is signed now) and
  not run. The agent noted that its `tpokes` list shadows the parameter, so
  that branch looks dead; look at it.
- Expected to move: `bonanzaring`'s LOW scenario lead coverage
  (`LOW_HOLD`/`LOW_DARK`: `bz_tv` comes a step earlier), `bonanzaperf`'s
  one-step-miss rule if a wait step overruns, and perf's "spare idle" line,
  which now includes steps.
- The input lead in live play is PREDICTED (about 9 ms more from key to
  glass), not measured. If the owner wants a number, measure key-to-glass
  with `m.flicker` under both `bz_epol` arms.

### 2.2 See-saw, archway, glass

MEASURED (MartyPC, CGA, route demos, the agent's hook-entry-to-retf
profiler), clocks a physics step:

| | MILL | CASTL | KEEP |
|---|---|---|---|
| see-saw STEP | 3,518 -> 354 | 5,466 -> 177 | 6,069 -> 279 |
| see-saw CELL, a refill | 5,665 -> 1,392 | 4,594 -> 1,315 | 4,795 -> 1,604 |
| `bz_fstp` whole | 7,339 -> 4,000 | 7,425 -> 1,918 | 13,543 -> 7,542 |
| every family hook | 6,491 -> 3,091 | 6,627 -> 1,010 | 14,060 -> 7,827 |

Owed:
- **CASTL's demo was not re-run on the final one-walk see-saw** (it passed
  on the earlier three-walk version). MILL and KEEP passed, plain and
  poisoned. Poisoned CASTL and the pickups scenario were also unfinished.
  `bonanzaphyshost` covers all three.
- `tools/bbcourse.py` changed the see-saw's `paras` 56 -> 68. The agent's
  BZDEV tree had `BZ_FAMP_SEESAW equ 68` hand-patched into the generated
  `bzcourse.inc`; a real course recompile was never run there. The full
  build on the merged tree is the first real one.
- A harness poke INTO a tube without `bz_capture` is not covered by the
  see-saw's wake. Check whether any test does that.
- Bundle size figures move by about +160.

### 2.3 Physics

MEASURED (KEEP CGA, 1,802 steps): step mean 23,618 -> 22,753 clocks; the
step's own code 8,242 -> 7,398. MILL was not re-measured.

Owed: nothing on exactness (KEEP and MILL demos, four test routes and 86
replays equal under unicorn; all 62 red-arm anchors still match once).
The commit message and its SPEC paragraph say +67 bytes; the measured
figure is +68. `bonanzaperf` rows that pin a step or `sim+camera` mean on a
prop course will read about 0.8k a step lower.

### 2.4 Props

MEASURED (`bz_props` clocks a frame / a late frame): KEEP 9,130 / 22.4k ->
5,400 / 12.6k; MILL 3,756 / 10.5k -> 3,337 / 9.1k. `bz_wover` stayed 0;
`bz_wlate` on KEEP 48 -> 44-45.

Exactness finished clean after the report: 6,713 old-against-new snapshots
across KEEP (both cards), MILL, CASTL, KITE, DOWN, LODE and HOP differ only
in `bz_latt` mark values, nonzero on both sides, which is the change. 36,828
helper calls: 0 differ.

Owed:
- The comparison harness's red arm was never run.
- `tests/bonanza_ring.py`: the `defer` red arm's second patch was removed
  because its anchor text is gone; that red tree was not re-assembled.
- Red arms `repeat`, `gatelate`, `lanestale`, `pskip`, `litsteps` still
  match their anchors, but their BEHAVIOUR should be re-proved with
  `--check-reds`.
- `bonanza_wheel`'s `ahead` anchor matched nothing at the base already.
- `bonanzaperf`'s `bz_props` means will drop.

### 2.5 Compose

MEASURED (box compose part a frame, all / late frames):

| | KEEP | MILL | KITE |
|---|---|---|---|
| compose part | 14,255 -> 12,738 / 22,339 -> 20,290 | 13,761 -> 12,158 / 20,055 -> 18,421 | 15,823 -> 14,140 / 25,301 -> 22,307 |
| `bz_mkboxes` a frame | 3,786 -> 2,761 | 3,538 -> 2,451 | 3,963 -> 2,856 |
| `bz_boxc` a box | 7,587 -> 7,172 | 8,243 -> 7,767 | 8,171 -> 7,688 |

Owed:
- The Hercules after-run was not made (base: KEEP compose 15,298).
- `tests/bonanza_av.py` and `bonanza_blocks` item 4 (needs the shipped
  build's link map) were not run on the final tree; items 1 to 3 passed
  before the contact path and the `bz_amodel` jumps went in.
- **`bz_boxc` and `bz_occ` now preserve only CX, SI and DS.** Check every
  caller in the MERGED tree, the scheduler's reworked loop included, for a
  register held live across them.
- The cue's rows now use the blit's own loop and its sparkles are one copy
  for both cards: PREDICTED 8 to 12 clocks a pair slower. This touches a
  detail the owner specified; it is what paid for the bytes. Section 7.
- `bonanza_ring`'s `noblank` red arm fails to find its text at the base
  already.

### 2.6 Kit (size)

MEASURED on a built package: `BONANZA.O88` 236,838 -> 235,014 bytes;
`bonanza360.img` 235 -> 233 of 354 clusters; kit part 8,031 -> 6,151.
Image +65 (the research priced 45). RAM held unchanged. `bz_kxf` is
1,367,211 clocks, 0.29 s once a session, priced under unicorn; net about
+0.15 s at the window open.

Owed:
- The agent's package was assembled from the base art with only
  `BZKIT.BIN` replaced, because its full recompile was OOM-killed. The full
  build of the merged tree is the first real one.
- `bbcourse.py --selfcheck --only kit` passed on FIRST only. Run the whole
  selfcheck and `make bonanza-course-check`.
- Exactness proofs that did run: `bz_kxf` on the stored kit equals
  `kit_part`'s RAM form byte for byte; all 16 pieces of the twelve course
  parts through the package's own `bz_cexp` equal the tool's `expand`; every
  `BZ<K>.BIN` byte-identical to 3ab8de3's.

### 2.7 Packer (size)

MEASURED on the BZDEV package: 263,231 -> 260,670 bytes (-2,561). The
shipped `BONANZA.O88` and the 360KB disk's cluster count were NOT measured;
read them off the full build. os88pkg CPU for that package 40.1 s -> 31.5 s.

Owed:
- An all-images md5 check after a full `make` was stopped part way: 45
  packages repacked and all 131 md5s equalled the baseline. Finish it. The
  flag is off by default, so no other package should move; that is the
  thing to confirm, because `os88lz.py` and `os88pkg.py` write shipped bytes
  for every package.
- The fast tier did not complete on that tree.
- Expected to move: every LZB size `bbcourse.py` prints (`--sizes`,
  selfcheck items 12, 15, 16, the course builder's "On the floppy" row),
  about 1 to 2% lower. Items 15 and 16 assert `one <= sep`; not re-run.
- `lzfmt`'s `secs` went 10 -> 12.

## 3. Saved as patches, with what each needs to land

All in `docs/plans/bonanza-pass2-patches/`, all against 3ab8de3.

### 3.1 `famcore-dispatcher-gate-spike-turntable.patch`

What: `bz_fstp` forces every STEP only on a material change or a respawn
(`bz_frst` writes `bz_fwm` 0FFh); `bz_fwall` is no longer read. Gate, spike
and turntable wake at the nearest turn of all their timers, computed in
line; `bz_ftnext`, `bz_ftnp` and `BZ_FTNEXT` are removed. Gate keeps its
bridges' next turn in a new word `bz_ftw`. `bz_fone` has its own loop.
`BZ_FWALKP` is new. `bz_fstp` now preserves only DS, SS, SP.

Bytes (BZDEV): image 55,117 -> 54,962, bss 9,790 -> 9,788; `bzf-gate`
782 -> 793 (ceiling 800), `bzf-spike` 701 -> 690, `bzf-turntable` 450 -> 426.

MEASURED before (KEEP CGA): `bz_fstp` 13,564 a step; gate STEP 17,815 a
call at 0.17 calls a step; turntable STEP 9,932 at 0.23; spike STEP 5,961
at 0.12; CELL gate / see-saw / turntable / spike 9,770 / 5,079 / 3,839 /
2,583 at 0.077 each. PREDICTED after (a unicorn instruction-byte estimate
that read the base at 10,633 against the measured 13,564): `bz_fstp`
10,633 -> 6,659; the three STEPs 5,010 -> 1,443; dispatcher 1,102 -> 695.

To land:
1. **Reconcile with the see-saw commit by hand.** This patch stops reading
   `bz_fwall`; the merged see-saw relies on `bz_capture` setting it to wake.
   Decide one rule (the see-saw sets its own wake, or `bz_fwm`), then
   re-prove `tilt_host`, MILL, KEEP and CASTL together.
2. **Check the wind patch's dependency** (3.2): wind relies on SPEC.md
   137.25.6.11 as written, that a slot whose wake is not ahead (signed 16
   bits) is called every step. A changed compare breaks it.
3. Nothing may be live across `call bz_fstp` in `bz_step` (true at 3ab8de3;
   re-check against the merged physics commit).
4. Run MILL, CASTL, KITE and DOWN demos under unicorn (only KEEP ran).
5. Measure on MartyPC. Find out why gate STEP still shows 191 calls at
   about 7.2k each when the `bz_ftw` cache should make art-frame steps
   cheap; the agent did not.
6. Two red-arm strings changed in `tests/bonanza_phys.py` (`ttfref`,
   `spfref`). SPEC.md edits will conflict with 137.25.6.11.

### 3.2 `famc-wind-water-magnet.patch`

What: wind's STEP visits only busy elements and sleeps to the next gust
turn, keeping its state in its own `bz_fwk` word, with a new CELL hook;
water's CELL returns at once when the slot's IN is 0 and no window cell is
sand and OBS; magnet's slot and wake in line with a tighter scan.

MEASURED (CGA, before -> after):

| routine | course | clocks a call | a frame | a late frame |
|---|---|---|---|---|
| `wd_step` | KITE | 4,947 every step -> 2,168 at 0.64 calls a step | 4,819 -> 1,317 | 9,945 -> 4,799 |
| `wa_cell` | DOWN | 7,171 -> 1,394 | 326 -> 63 | 4,235 -> 676 |
| `mg_step` | LODE | 1,172 -> 784 | 1,111 -> 742 | 3,209 -> 2,283 |

KITE on time 93.1% -> 96.2% (one run each). Bytes: `bzf-wind` 600 -> 887
(paras 38 -> 56), `bzf-water` 904 -> 907, `bzf-magnet` 489 -> 466; package
bss +8 (`bz_fhl`, one more hook entry: `BZ_FHENT` 52 -> 53).

To land:
1. Room in the BZDEV build for the +8 bss (section 1).
2. A full art regeneration: the agent's tree had `BZ_FHENT` and
   `BZ_FAMP_WIND` hand-patched in `bzcourse.inc`. Then `cmp` every course
   part against the base: `famv(wind)` should still be F7h, so course
   identities should not move.
3. **The magnet text in the commit has no host run** (it is the proven text
   plus a scan-loop tightening). Run `mg_host` and LODE's demo.
4. Wind's committed text was re-run on `wind_host` and KITE only; run
   PLAYGROUND and the poisoned plays.
5. Grep the tests for pins on `BZ_FHENT`, the wind part's size or paras,
   and bss offsets after `bz_fhl`; the agent did not.
6. SPEC.md: new 137.34.16, 137.36.12, 137.33.14, and the WIND row split
   out of 137.25.6.11's table, which the see-saw commit also edited.
7. New red arms in `tests/bonanza_phys.py`: `wdcell`, `wdbusy`, `wdspinb`,
   `wdnear`, `wacull`.
8. Hercules and VGA were never measured.

### 3.3 `phys-c2-refill-UNMEASURED.patch`

Applies on the merged physics commit (6b6d9a7), not on 3ab8de3. A whole-row
`bz_fill` (two MOVSW a cell, DS = course), `bz_win9i`'s six-and-three
removed, `bz_owner` on doubled indexes. BZDEV image -289, bss -12.

Equal under unicorn on FIRST, DOWN, MILL, MOON, PEAK, PLAY, ROLL, HOP, KITE,
LODE and KEEP. NOT run: CASTL, the test routes, the replays, split/FIELD and
the non-rail family scenes (`fam_host`). Never measured: the old `bz_fill`
is 4.4k a refill (MEASURED), about 1.2k PREDICTED after.

To land: run the missing proofs, measure a refill on KEEP, check it uses no
string op with ES not its own (kern_mega: no segment arithmetic), update
SPEC.md 137.13.

### 3.4 `write-candidate.patch`

`bz_boxw` rewritten: one gate, unrolled blocks for 2- to 4-word boxes
entered mid-row for part rows, a per-row ring test, `rep movsw` for the
lines after the last whole row. `bz_rbR` deleted in favour of
`mul word [bz_rb]` at its four callers. Image -14, bss -2.

Exact old against new under unicorn on 44,320 enumerated boxes on both cards
for the first version. After the 2-word block and the MUL only the quick set
ran: boxw and row equal on both cards; col, rows, misc and vr equal on the
CGA; **the Hercules col, rows, misc and vr did not run** (the case generator
failed on KEEP's 472 lines). Never measured on MartyPC.

Base figures it has to beat (MEASURED, 3ab8de3): a box, `bz_boxw` entry to
return, 5,143 on KEEP CGA and 5,062 on MILL; a CGA box on KEEP is about 58%
overhead (entry 708, exit 329, gate 388, per-line lines 638, whole-row setup
532, then 7.1 rows at 337). 12.8% of KEEP's boxes never reach the whole-row
path. `bz_row` 5,579 a row on the CGA, 9,876 on the Hercules.

To land: finish the Hercules proof, measure, write SPEC.md 137.13.4.4,
re-anchor the `fastwrap` red arm in `tests/bonanza_ring.py` (it names the
old tail), run `make` and its gates.

### 3.5 `misc-exitchk-keymap.patch`

`bz_exitchk` reads Alt+Enter's edge off its `OSAPI_KEY_MAP` copy instead of
`os88alt_edge`'s far call, behind a new `OS88ALT_MAPONLY` guard in
`apps/os88alt.inc` (other packages assemble unchanged). SPEC.md 11.2.1.1.

MEASURED before: `os88alt_edge` 650 clocks a frame on KEEP, 651 on MILL.
PREDICTED after: about 60 (`bz_exitchk` 2,959 -> about 2,370). Image -14.

Equal under unicorn from a MartyPC snapshot of KEEP's replay over 611 frames
with random held and typed keys, Alt+Enter included. One difference by
design: on the frame Alt+Enter leaves, `bz_kmap` is fresh where it was
stale; nothing reads it after a leave.

To land: this is the safest patch here. Apply, build, take the after
measurement, run `bonanzaexit`, `bonanzagame`, `bonanzatitle`, `bonanzamega`.
It touches a shared include, so `make` has to pass for every package.

### 3.6 `vga-arm.patch`

MEASURED on `os8088_xt_vga`, KEEP's route demo, clocks a call:

| vector | change | before | after |
|---|---|---|---|
| `BZV_BOXW` | sequencer index set once a box, one map-mask change a line, `P*y0` by shifts | 5,181 | 4,280 |
| `BZV_BLIT` | whole-sprite-in-box fast path; the two DIVs cached in `bz_vck` | 4,953 | 4,634 |
| `BZV_ROW` | cell by `movsb`; MUL to shifts | 5,935 | 5,368 |
| `BZV_COL` | line by `movsb`, chain entered at the first block's line | 23,274 | 16,079 |

KEEP busy mean 95.3k -> 92.2k, p95 197.8k -> 189.7k. On time read 85.8% ->
84.8% (148 -> 160 late frames), one run each, inside the 1.5 point noise;
re-measure before believing either direction. MILL and KITE not measured.
`bzvga.bin` 5,457 -> 5,607; package bss +12 (`bz_vck`). The patch adds
its own SPEC.md paragraph under the VGA arm's section.

Proof: old part against new under unicorn on a planar card model, 300 boxw,
900 blit, 300 row and 37 col scenes on KEEP: planes, map mask left behind,
package memory, registers, SP and DF all equal. `BZV_CONV` old = new. No
mutation run on that harness.

To land:
1. Room for the +12 bss (section 1).
2. `tests/bonanza_blocks.py` on a `make bonanzadisk` tree. In the agent's
   tree it failed at its `BZV_CONV` item, which the patch did not edit; the
   agent suspected a shipped-package against dev-link mismatch and did not
   check the base. Find out which.
3. Re-make the `vcolent` red arm's anchor in `tests/bonanza_ring.py` (it
   patches `.tab:   dw .k0, .k1, ...`, which no longer exists).
4. docs/HEAP-CLAIMS.md says `BZVGA.BIN` is 3,280 bytes; that was stale
   before this pass.
5. Re-measure with the scheduler's VGA gate in the same build.

## 4. Checks the MERGED tree needs before anything else lands

Nobody has run the seven merged pieces together. In order:

1. `make deps`, `make`, `make bonanzadisk`, `make KERN_SMALL=1`,
   `python3 tools/checkdocs.py`. The first two were started by the session;
   confirm they pass.
2. Fix section 1, then build the BZDEV tree (`bonanza_ring.dev()`).
3. Host exactness on the merged tree: `python3 tests/bonanza_phys.py
   --check` (the unicorn half: every family host, every demo plain and
   poisoned, the routes, the 86 replays), `bbcourse.py --selfcheck`,
   `make bonanza-course-check`, `tests/bonanza_blocks.py`,
   `tests/bonanza_av.py`.
4. Interactions to read in the source, because no test was written for
   them:
   - compose's narrower register contract on `bz_boxc`/`bz_occ` against the
     scheduler's and the props' callers;
   - the scheduler's wait steps call `bz_step` after `bz_props` has walked:
     confirm a PEND lane mark made at the top of the frame is still right
     when one or two steps run in the wait;
   - the see-saw's wake through `bz_fwall` against the physics commit's
     skipped `bz_psync` and `bz_sdoor`;
   - the scheduler's "no wait step in a frame with a respawn" against the
     see-saw's and the dispatcher's forced STEP on respawn.
5. One boot to LOOK, per adapter (CGA, Hercules, VGA), on KEEP and CASTL:
   the ball, a see-saw, a gate, the cue and its sparkles, the HUD.
6. kern_mega: `bz_kxf` reads and writes through `[bz_kseg]` only, by the
   agent's reading. Run `bonanzamega`.

## 5. Code work not started, ranked by what the profile says

The remaining late frames are not spread thin any more; they have one cause.

**A refill step on KEEP averages 80.9k clocks, more than a whole CGA frame
(79.6k).** 137 of 1,802 steps. Of that: the forced family STEP about 39k
(CELL zeroes every wake), CELL hooks 22k, the engine 9.6k (`bz_fill` 4.4k,
`bz_owner` 2.8k, `bz_wedge` 1.4k). 74 of the 139 refills are `bz_fref`
requests and 65 are cell changes. All eight real courses have rails, so
`bz_win9i` never runs incrementally on them. `BZ_EROOM` assumes a worst step
of 21.8k; KEEP's is p90 45k, p99 86k, max 125k. After the pre-step, KEEP
still has 60 to 90 wait overruns from 75k to 90k steps.

So, in order:

1. **Stop a refill forcing every family's STEP** (sections 3.1 and 3.2 are
   most of this). The dispatcher patch is the main lever on KEEP.
2. **Drop the see-saw's off-window refills.** On KEEP 49 of 74 `bz_fref`
   refills are the see-saw changing pose with no plate cell in the window;
   the model run without them is identical at every step of KEEP's demo.
   It changes the MODEL (`TiltFamily.step`), so it needs the owner's word
   (section 7) and every identity re-stamped.
3. **Pre-run a pending `bz_fref` refill in the idle wait.** Exact by
   construction; not built. It may upset glass rows that read window state.
4. **CELL walks cost about 490 clocks a record**; 16.2k of a KEEP refill is
   gate, spike and turntable. Per-family flip bitmaps: about -425 a step for
   about 100 bytes of bss.
5. **`bz_fstp` with every slot asleep is about 1,400 clocks a step** (66 to
   75% of steps after the see-saw change). One "earliest wake" word plus a
   dirty byte set by `BZ_FSETWK`: about 120. PREDICTED -900 a step on MILL,
   CASTL and KEEP. Fold it into the dispatcher work.
6. **KEEP's late frames are mostly two-box contact frames**: 264 of 452,
   busy mean 110k, compose 25k plus 11k of write. An O1 lay path for a
   second box that misses the footprint: about -110 a frame, +60 bytes.
   Three-stage sprite rows by mask class: built, exact on 304 frames, then
   removed for bytes (+375); PREDICTED -650 a blit.
7. Smaller, each measured at the base unless marked:
   - `bz_fone` POSE dispatch 1.6k a call, 0.28 a frame on KEEP;
   - `bz_ltog` + `bz_lsync` about 2.4k a see-saw lane sync, 615 a frame;
   - props `.cm` 2.3k on a column-move frame; `.lane` mark scan about 500 a
     walk on KEEP; rotors skipping range and band tests on standing frames,
     PREDICTED -200 a frame on MILL;
   - camera at rest on 75% (KEEP) and 61% (MILL) of frames: skip
     `bz_clampmv` and the dr/dc tests, PREDICTED -500, +30 bytes (built,
     287 frames of A/B, reverted);
   - sound: speaker fold only when `bzs_dirty` is set and the dead second
     effect slot removed, PREDICTED -250, -43 bytes, AdLib arm untested;
     one event byte beside each of the 17 counters, PREDICTED -450 on
     `bzs_events` (769 a frame);
   - skip `bz_snew` and `bz_flip` on a still-camera frame, PREDICTED -500;
   - box writer tail by `sub di,ax` / `loop`, PREDICTED -185 a CGA box;
   - lazy fan spin on KITE, PREDICTED -255 a step, changes `bz_fst` and the
     model; magnet "free moves", -72 a step on LODE for about 70 bytes;
   - VGA: `BZV_CAM` rest-in-dead-zone return (exact over 7,000 unicorn
     frames, PREDICTED -300 a resting axis); `bz_vfp` as a far-pointer
     table (-24 a VCALL, -83 bytes).
8. VGA, a bigger idea left alone: odd/even chained writes with a word-mode
   CRTC so one `movsw` hits both planes (box 243 -> about 118 clocks a line,
   column to about 10.5k). The upper half of the ring needs the Misc Output
   page bit, which MartyPC honours and real cards may not. It needs a field
   probe (docs/FIELD-MACHINES.md) before any code.

Refuted, do not retry: sleeping the magnet on a CELL wake (a diagonal push
moves its cell with no refill); gating `bz_input`'s int 16h on the map's
Left Shift bit (a 101-key fake unshift drops Grip); a fused kind+slope test
in `bz_blocks`; a cached ramp-stable flag; skipping `bz_derive` on
intermediate steps; a word scan of the lane marks; sound in the wait (the
earlier plan's T7 measured it worse).

## 6. Test plan

### 6.1 Per change, on the host

`make` (it runs the fast tier), `make KERN_SMALL=1`, `make bonanzadisk`,
`python3 tools/checkdocs.py`, the scoped unicorn pieces of
`tests/bonanza_phys.py --check`, `bbcourse.py --selfcheck`. One boot to
look. No soak row per change (CLAUDE.md Testing; fork rule 10).

**Do not run more than two course compiles at once.** `bbcourse.py` takes
about 2.5GB, the kit cut the same, and ten agents compiling in one 14GB
cgroup OOM-killed each other's builds at least eight times in this pass.
That is why so many reports say "the full build was not run". A fan-out
next time should give each agent the lead's built art and forbid a course
compile unless the agent changed `bbcourse.py`.

### 6.2 The soak, once, after the BZDEV build fits

One scoped run in the background (`tools/os88soak.py start -k ...`), over
the union the agents named:

bonanzaphyshost, bonanzaphys, bonanzaring, bonanzawheel, bonanzaperf,
bonanzademo, bonanzareplay, bonanzablocks, bonanzacourse, bonanzaexit,
bonanzagame, bonanzatitle, bonanzapath, bonanzamega, bonanzawide, bbgame,
bbedit, bbeditbundle, lzfmt.

Expect these to need a new number or anchor, not a code fix:
- `bonanzaperf`: step, `sim+camera`, `bz_props` and compose means lower; the
  one-step-miss rule; "spare idle" now includes steps.
- `bonanzaring`: LOW scenario lead coverage; the `defer` red arm; `noblank`
  and (in `bonanza_wheel`) `ahead` were already unanchored at the base.
- Every LZB size `bbcourse.py` prints; bundle sizes; `lzfmt`'s `secs`.

A red row there is triaged off the critical path (fork rule 10).

### 6.3 The measurement, once, on the merged tree

    cd <tree> && python3 docs/plans/bonanza-pass2-patches/bzprof.py \
        --card cga --course keep --course mill --json out.json --tag after

It builds or reuses the BZDEV tree, boots it under MartyPC, replays each
course's route demo through R under logged breakpoints (which cost the guest
nothing) and prints the on-time line, the frame's parts over all and over
late frames, and a per-routine attribution. `--sym NAME[+OFF]` looks inside
a routine. Do not add `bz_clk_sample` as a symbol: it is called about 12
times a frame in the wait and splits everything. One course is about 3.5
host minutes. Two runs of one build differ by about 1.5 points of on-time
from retrace phase; busy parts repeat closely.

Take all eight real courses (ROLL, HOP, DOWN, KITE, MILL, CASTL, LODE, KEEP)
on CGA, Hercules and VGA, against the same table in
docs/reports/BONANZA-COURSE-PERF-2026-11-28.md, and write the result as a
NEW dated report in `docs/reports/`.

Baseline taken by the session at 3ab8de3 (CGA, sound on):

| | KEEP | MILL |
|---|---|---|
| frames | 1,507 | 3,052 |
| on time | 71.6% | 91.6% |
| busy mean / p95 | 64.7k / 143k | 51.1k / 89k |
| late frames | 428 | 256 |
| sim+camera, all / late | 41,972 / 78,260 | 28,549 / 56,266 |
| box compose | 14,240 / 22,388 | 13,771 / 20,291 |
| retrace wait (idle) | 41,576 / 61,122 | 33,914 / 65,926 |
| box write | 5,181 / 8,794 | 4,467 / 7,365 |
| `bz_step` a call | 24,041 | 15,870 |
| `bz_props` a frame (late) | 8,914 (22,458) | 3,756 (10,486) |
| `bz_boxc` a box | 7,623 | 8,257 |
| `bzs_frame` | 3,610 | 3,475 |
| `bz_exitchk` | 2,959 | 2,972 |

### 6.4 Field

The pre-step's input lead and the VGA numbers are emulator figures. If the
owner keeps the pre-step, a short play on the 5150 is the real check.

## 7. Decisions that are the owner's

1. **The pre-step** (merged): on CGA and Hercules a key is read up to about
   half a refresh earlier in live play. `bz_epol` = 1 is the old rule.
2. **The cue's rows** (merged): 8 to 12 clocks a pair slower, predicted, to
   pay for compose's bytes.
3. **See-saw off-window refills** (section 5 item 2): a model change.
4. **Kit re-cut at "in two courses"**: -3,095 bytes for 11.4KB more RAM
   held and about 0.77 s at the open. Not built (OOM-killed twice).
5. **Kit as an LZ preset dictionary**: -4,762, amends the part-decompress
   contract (SPEC.md 20.12) and adds a 23KB transient peak a fetch.
6. **LZB for the code image**: -4,987, about 1.1 s more on every window
   open.
7. **Tiles rendered on the guest at load**: -13.5KB on the eight real
   courses, 1.2 to 1.8KB of code, 1 to 3.5 s more a course launch. KEEP
   gains only 520 bytes.
8. **Dropping the four prototype courses** (FIRST, MOON, PEAK, PLAY):
   -36,131 bytes.

## 8. Size pass: what is left

Research and every figure: docs/reports/BONANZA-SIZE-RESEARCH-2026-11-29.md.

Landed: the predicted F library (-1,824 MEASURED) and the deeper LZB parse
(-2,561 MEASURED on the BZDEV package).

To build, no frame cost:

- **Kit re-cut, `KIT_MIN` 2** (owner's decision 4). Set `KIT_MIN = 2`, run
  `bbcourse.py kit` ALONE (about 2.5GB), re-stamp the three authored demos,
  compare every piece against the saved base through `bz_cexp`.
- **Demos as a bit stream, decoded at load into the log form.** The
  prototype (lost with the scratch directory, so this is a rebuild): a
  recency list with gamma codes packs the twelve demos to 3,195 bytes
  against LZB's 5,210 (static Huffman 3,406); title demos 728 -> 530. No
  table in `bzcourse.inc`, so `bbgame.py` is untouched. The demo rows must
  become plain `OP_LAZY`, because a bit stream does not pack and os88pkg
  refuses it: +50 bytes of image for the standard's plain-lazy arm. The
  decoder `bz_rz` is about 115 bytes by hand count and was never assembled.
  The alternative is a 6-zero-byte prefix that keeps `OP_COMP`: about -47
  bytes of RAM, +23 bytes of disk. The frame code is untouched either way.
  Mind section 1: this adds about 165 bytes to the image.
- **Reserved rows share a paragraph** (`--part-alias`, lazy rows only; it
  needs a new paragraph in the parts standard, SPEC.md 20.12): about -336. Every table reader checked was per-row.

*Pass 3 (2026-11-29), BUILT on a branch off 7672d63da, both items above:*
the demos are streams (SPEC.md 137.14.7.7, `tools/bbdemoz.py`, beside
bbcourse's unchanged BZR1 logs, so no course compile and no identity
moved), with 8 zero bytes ahead of each so the rows stay `OP_COMP` (the
plain-lazy arm measured 49 bytes of image); and `os88pkg --part-alias`
(SPEC.md 20.12.17) gives the 22 reserved rows one paragraph. MEASURED:
`BONANZA.O88` 230,063 -> 227,699 (-1,948 the demos, -416 the rows), 360KB
disk 228 -> 226 clusters, image +73 (both builds), bss 0. Proved:
`bbdemoz.py --selfcheck` and `bonanza_phys.py --demoz` (every demo through
the guest's bz_tlog / bz_tdemo under unicorn, byte for byte, three red
arms red).

What the research ruled out: a better whole-block kit (ceiling 1,710 bytes
for a new course, 836 beyond today's), occlusion records recomputed at load
(not buildable), a Huffman stage, rep-offset LZB.

What sets a course's size is its art density, not the format: the newer
courses make about three times the blocks a tile of the prototypes (CASTL
3.24 against MOON 0.92), and animated prop poses cost 1.6 to 2.1KB a course.
That is a course-authoring lever, and it is the largest one left.

## 9. Order of work for the next session

1. `tools/session-sync.sh`, `make deps`, `make marty`.
2. `make` and `make bonanzadisk` on the branch as it is. If either fails,
   that is the first fix.
3. Land 3.5 (exit check) and prove and land 3.3 (refill): the BZDEV build
   fits again.
4. Section 4's checks on the merged tree. One boot to look per adapter.
5. Start the scoped soak (6.2) in the background.
6. Measure (6.3) and write the dated report.
7. Reconcile and land 3.1 (dispatcher), then 3.2 (wind), then 3.6 (VGA),
   then 3.4 (box writer), each proven and measured on its own.
8. Section 5 items 2 to 5, which are what KEEP's remaining late frames are.
9. Section 8 with the owner's answers to section 7.
