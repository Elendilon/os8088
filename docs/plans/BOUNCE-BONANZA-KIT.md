# BOUNCE BONANZA: the standard kit

*The contract is SPEC.md 141.37; where this plan and it disagree, it wins.
The pricing is `docs/reports/BONANZA-KIT-2026-11-17.md`. The diary entries
are in [BOUNCE-BONANZA-DIARY.md](BOUNCE-BONANZA-DIARY.md) under "the standard
kit".*

The owner (2026-11-17): build the held kit the report recommends - courses
name the kit's pieces, the pieces are copied into the course at its load,
the kit is held for the session - with ONE alignment for every play course,
and the F library as its first content. The disk is "a priority; one of
many": the goal is 14 - 20 courses, possibly on one disk.

## Where it stands

**K0 written** (SPEC.md 141.37). **K1 BUILT** (141.37.11: the tool, the kit cut, the demos re-stamped; `make bonanza` assembles again at K2, whose expander the form needs). **K2 BUILT** (141.37.13: the guest; `bz_cexp` equals the tool's expand on every shipped part under unicorn). The final pass is the owner's.

Branch `bounce-kit`, cut from `bounce-bonanza` at `03e864602`. Not merged
into `bounce-bonanza`: the owner merges.

## The owner's answers (2026-11-17, SPEC.md 141.37.12)

1. The F library: *"Whole is fine for now, we have to actually decide on,
   and make, standards. Which will probably be finished when we do real
   course design, though we could start today."* - the shipped kit keeps
   the whole F library until K3's standards replace it.
2. Re-cutting the kit: *"As un-often as possible because that takes a long
   time to run; once we have the standards set, this should only happen
   when we do a major change anyway. So for now probably when I ask for it
   only, and later, when shipping."* - `bbcourse.py kit` runs only when the
   owner asks (later: at a ship). `make` never runs it; it only reads the
   committed `kit.bzk`. A course edit between cuts is never refused: it
   names the kit's pieces it still has, by content, and keeps the rest as
   its own (bytes, not correctness).
3. BENCH: *"Yes that is fine."* - its benchmark figures move with the
   alignment.

## The shape of the work

| wave | what | depends on |
|---|---|---|
| K0 | the contract (SPEC.md 141.37 and its amendments to 141.11.4.2, 141.15.4.4, 141.22.7, 141.25.3), this plan, the diary | the report |
| K1 | the tool: the kit's source and generator, kit order, form 8, the one alignment, `--sizes`, `--selfcheck` item 17, the demos re-stamped | K0 |
| K2 | the guest: the kit's row, its fetch and hold, `bz_cxkit`, `bz_phrel`; the unicorn harnesses | K1 |
| final | the rows once (the owner's), `test-full` | K2 |
| (K3) | the designed kit and the F library's standard chutes; courses re-authored to use them | the owner's design work |

## The stories

### Wave K0: the contract

| # | story | verified by |
|---|---|---|
| K0.1 [x] | SPEC.md 141.37: the kit's source, generator and part; kit order; form 8 and its in-place argument; the hold and the memory order with the owner's high-water reasoning and every claim after a course's load; the one alignment; the tool's rules and item 17; kern_mega, kern_small, the Hercules; the report's predictions | `tools/checkdocs.py` |
| K0.2 [x] | the amendments: 141.11.4.2 (the 4-a-block bound is the author's), 141.15.4.4 (form 8), 141.22.7 (`BZ_KIT_CLAIM` in `bz_phrel`), 141.25.3 (the search superseded) | `tools/checkdocs.py` |
| K0.3 [x] | this plan; the diary's entry; the report brought onto the branch | `tools/checkdocs.py` |

### Wave K1: the tool

| # | story | verified by |
|---|---|---|
| K1.1 [x] | `bbcourse.py kit` generates `apps/bonanza/courses/kit.bzk` from KIT_POOL's nine courses compiled without the kit: blocks and masks in 3+, every FIELD table | the file; `kit_check` |
| K1.2 [x] | a play course's blocks, masks and tables in kit order; nothing else moves | item 17: the RAM form is the kit-less compile's, piece order aside, on every play course |
| K1.3 [x] | form 8 `KITREF` in `stored_form`, `expand`, `decode_part(s)`, `read_part(s)` | item 17: expands in place; red arms (a bit cleared, a kit short, a piece changed, the bitmap in place) red |
| K1.4 [x] | the one alignment: no Y0 search, `Y0` = 4 (mod 8); what changed per course reported | item 17's alignment line; item 6 |
| K1.5 [x] | `BZKIT.BIN` written, `BZ_KIT_CLAIM` and `BZ_KIT_BMB` emitted, the Makefile's row and prerequisite | `make bonanzadisk` |
| K1.6 [x] | `--sizes`: per course the kit's pieces and its own, LZB against the kit-less compile; the kit's figures | `bbcourse.py --sizes` |
| K1.7 [x] | the identities and demos re-stamped once (`author` for MOON, PEAK, PLAYGROUND) | the build's demo checks; the `ident` lines alone changed |

### Wave K2: the guest

| # | story | verified by |
|---|---|---|
| K2.1 [x] | the kit's row; fetched QUIET at the open before the bundle, held; again at a play course's load if refused; given back on kern_small | `make bonanza`; the rows `bonanzaexit`, `bonanzapath` |
| K2.2 [x] | `bz_cxkit`: the tag to the form, the bitmap to `bz_boxbuf`, the pieces from the kit | unicorn: `bz_cexp` on every shipped part equals the tool's expand; `tests/bonanza_dfield.py` |
| K2.3 [x] | `bz_phrel` counts `BZ_KIT_CLAIM` while the kit is not here | read; `bonanzapath` |
| K2.4 [x] | kern_mega: the kit's selector through `bz_kseg`, nothing through CS | `bonanzamega` |
| K2.5 [x] | the image and bss MEASURED; the copy's clocks PRICED | `make bonanza`; unicorn pricing |

### The final pass (the owner's)

`bonanzacourse`, `bonanzaexit`, `bonanzapath`, `bonanzagame`, `bonanzademo`,
`bonanzaring`, `bonanzaphys`, `bonanzamega`, `bonanzaperf`, once, after K2;
then `test-full`.

### Wave KV: seeing the kit in the course builder (the owner, 2026-11-24)

*"an iso overlay view that shows what comes from the kit ... Also, a kit tab - which shows what is in the kit."*
SPEC.md 141.58.52; branch `bb-kitview`.

| # | story | verified by |
|---|---|---|
| KV.1 [x] | the **Kit** overlay on the Iso view: the picture greyed, each block green (the kit's) or amber (its own), FIELD cells striped by their table's class, with *Masks (K)* each shipped record checkered by its mask's; the line counting each class and the bytes saved | `t_bbedit` item 28 (MILL: B 128 of 1,175, K 41 of 187, 2,664 bytes saved = `c.kit_use`); screenshots in `docs/plans/bonanza-courses/kitview/` |
| KV.2 [x] | the overlay at the kit's alignment (`dy`), and the Occluders overlay moved into the picture's lines with it (it was six lines low on MILL) | item 28's alignment check and its dy-0 red arm; `shift_occ` red by hand |
| KV.3 [x] | the **Kit** tab: every piece drawn with its index and pool users, the open course's use ringed, stale and missing pieces, the totals, the last commit; a piece shown on the Iso view | item 28's `kit_lib` counts; the window driven under Xvfb |
| KV.4 [x] | its cost: the pool through the compile cache | 42 s cold, 1.4 s warm (four cores) |

### Wave KS: the size pass (the owner, 2026-11-28)

*"a disk size pass as well - anything we can do to condense the size of courses? A better kit?"* The
research is the session's `SIZE-RESEARCH.md` (its ranks A3 and A2); the contract SPEC.md 141.37.14;
branch `bzsize-kit`, a commit a story so that either can be taken alone. No pull request (the fork's
rule): this table is the record.

| # | story | verified by |
|---|---|---|
| KS.1 [x] | **The F library stored 2-D predicted** (141.37.14): `kit_stored`, `kit_expand`; `bz_kxf` after the fetch `bz_kget` makes, once | `BONANZA.O88` 236,838 -> 235,014, `bonanza360.img` 235 -> 233 clusters, the image +65 bytes, no RAM (MEASURED). `bz_kxf` under unicorn on the stored kit = `kit_part`, every write inside the tables, 1,367,211 clk PRICED (0.29 s once, at the open); its red arm `kxfabove` red. Every piece of the twelve course parts through the package's `bz_cexp` = the tool's `expand`, and every course part byte for byte 3ab8de3's. `--selfcheck`'s section `kit`: the new item and its four negative controls |

Not done: the kit's LZB saving per course in the window (it needs the kit-less compile, `--sizes`'s); a
Hercules look at the tiles (they are CGA's, as the kit is).
