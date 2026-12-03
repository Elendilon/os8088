# Bounce Bonanza: songs in their courses, the finish's tunes resident (BUILT; SPEC.md 141.50)

The owner, 2026-11-19: *"Victory/death are sounds always loaded, and each
course's song will be unique to that course. This may be part of why load
times have been going up (aside from 'more data, more props'); so as the next
piece of work then lets explore putting victory/death into the shared
resident part, and each course's song in with its course part (if that means
duplication, where one song goes in multiple course parts right now that is
fine; as I said, each course gets its own song for the release)."*

This is the exploration: what a launch spends on sound today (MEASURED), the
design, and the stories. Nothing here is built yet.

## What a launch fetches today (MEASURED, 2026-11-19)

`bz_cload` fetches, in order: the course part (and a two-part course's WORLD
part), then `bzs_gfetch`'s FOUR sound parts - `BZSND.BIN` (the bank and the
effects, 1,383 bytes), the course's song (`BZM<S>`, 0.8 - 1.3 KB), the
VICTORY fanfare (224 bytes) and TIME'S UP (152 bytes) - then the families'.
The sound part and the three songs are given back at every play's end
(`bzs_gdrop0`) and fetched again at the next launch.

Measured on MartyPC's 5150 (4.77 MHz, CGA, the 360 KB disks, `BZDEV=1`
tree at ea0c09a): a breakpoint at every `op_fetch`, guest cycles and the
floppy controller's counters (`m.disk()`) at each, to the first `bz_t0`.
Each row is the time from that fetch's start to the next one's: its read,
expand and the bookkeeping after it.

| | FIRST (pathway pad) | PEAK (free play) | MOON (free play) |
|---|---|---|---|
| course part (read, expand) | 0.67 s, 2 reads | 2.35 s, 2 reads | 2.01 s, 2 reads |
| `BZSND.BIN` | 0.09 s | **0.53 s, 1 read** | **0.45 s, 1 read** |
| the course's song | 0.07 s | **0.38 s, 1 read** | 0.07 s |
| VICTORY | 0.05 s | 0.05 s | **0.28 s, 1 read** |
| TIME'S UP (+ the families) | 0.03 s | 0.06 s | 0.05 s |
| **sound, total** | **0.24 s (12%)** | **≈1.0 s (29%)** | **≈0.85 s (29%)** |
| launch to first frame | 1.98 s (from Enter on the pad) | 3.47 s | 2.95 s |

The sound parts are small; what costs is a READ: a part whose sectors are
not in the track already read is a floppy read of its own, ~0.3 - 0.5 s on
the XT. Which ones miss depends on where each lands on the disk, so it
varies course by course - two of the four missed on PEAK and on MOON, none on
FIRST. Every launch pays it again, because every part is given back.

## The design

1. **THE SOUND PART HELD, with the finish's tunes inside it.** `BZSND.BIN`
   gains the VICTORY and TIME'S UP songs (each at a paragraph-aligned offset,
   reached by a derived segment from `OSAPI_SEG`'s `SEG_SUB`, never by
   segment arithmetic - kern_mega's rule), and is fetched ONCE at the open
   and HELD while BONANZA is open, as the balls and the kit are (141.25.5.2,
   141.37.5): the arena's floor, under `op_artop`. Cost: about **1.8 KB of
   heap held** for the package's life (1,383 + 224 + 152, rounded to
   paragraphs) against **three fetches less per launch**. Sound OFF still
   fetches nothing; kern_small plays nothing, as now.
2. **EACH COURSE'S SONG IN ITS COURSE PART.** The tool writes the course's
   song into the course part as one more directory entry (BZC2's directory,
   141.15), paragraph-aligned; `bzs_gfetch` points `bzs_mseg` at it through
   `OSAPI_SEG` instead of fetching `BZM<S>`. A song two courses share is
   COPIED into both (the owner: fine; each course gets its own song for the
   release). The pathway's and the title's parts carry theirs the same way
   (the title's `attract`). The course part grows by its song's packed
   bytes - a few hundred - and its read by at most a sector; a course demo
   on the title's chain plays its course's song from the same part.
3. **What goes**: the per-launch `BZM<S>` fetch and its drop; the fanfare's
   and TIME'S UP's fetches, drops and `bzs_vseg`/`bzs_tseg` claims (they
   become derived segments of the held sound part, re-derived when the
   arena moves - 141.25.4.2's `bz_arload`); the songs' own part rows, once
   no part needs them (`BZM<S>.BIN` stays the tool's intermediate).
4. **What stays**: the music format, the sequencer, the bank, every effect;
   `bbmusic` builds the songs as now and `bbcourse` places them.

**Predicted saving**: the sound column above less the cost of a song decoded
with its course - on PEAK and MOON about **0.8 - 1.0 s a launch**, on FIRST
about 0.2 s. To be MEASURED with the same probe after.

## Questions for the owner

- **Held memory**: is ~1.8 KB held for BONANZA's life acceptable (the kit
  and the balls already are)? The alternative - fold the two tunes into a
  sound part still fetched per launch - saves two fetches, not three.
- **Order**: songs-in-course-parts (bigger saving on the courses that miss)
  and the held sound part are independent; either can land first.

## Stories

- [x] **S1 + S2** (the owner: *"there is already a shared family/ball part
      ... it can go in that and save an extra int13h even on initial
      load"*): the sound part, VICTORY and TIME'S UP ride the RESIDENT
      BUNDLE after the balls (SPEC.md 141.50.2), their segments derived
      with `OSAPI_SEG` by `bz_bsload`; no fetch or drop at a launch, no
      new row, no new read at the open. MEASURED: PEAK 3.47 -> 2.69 s,
      MOON 2.95 -> 2.68 s.
- [x] **S3** The tool writes each course's song into its course part as
      section `S` (and the pathway's and the title's); the guest plays it
      from there (SPEC.md 141.50.3). The identity is taken without it.
- [x] **S4** The song part rows retired; `crs_arena` and `BZ_CRS_ARENA`
      count no sound. (`bzs_vseg` and `bzs_tseg` stay in `tests/pins.txt`'s
      words as the bundle's derived segments.)
- [x] **S5** MEASURED: PEAK 3.47 -> 2.29 s, MOON 2.95 -> 2.19 s, FIRST
      0.94 s (a free play); the soak's rows below in the final pass:
      `bonanzasound`, `bonanzapath`, `bonanzademo` and `bonanzaexit` in the
      final pass; the title, a course, a replay and the pathway heard.

## The courses' songs (the list, 2026-11-25)

Every course names its song with `music` (SPEC.md 141.50.3); the song is a
section of that course's part, so a song no course of a build names ships
nowhere. The manifest is `tools/bbmusic.py`'s `SONGS` (append, never insert);
the Makefile's `BZ_SONGS` is the same list.

| song | file | the courses that name it |
|---|---|---|
| 0 *Fairway* | `fairway.bmu` | the pathway; FIRST, PLAYGROUND and most of the test courses (BENCH, the props' labs) |
| 1 *Bounce Trial* | `trial.bmu` | DOWN (DOWNHILL DECISION); TRIAL, TPLY, TLFT |
| 2 *Windmill Lane* | `windmill.bmu` | MILL (WINDMILL LANE); TMIL |
| 3 *Moonlit Green* | `moonlit.bmu` | MOON |
| 4 *Summit Rush* | `summit.bmu` | SUMMIT (PEAK) |
| 5 *Victory*, 8 *Time's Up* | `victory.bmu`, `timeup.bmu` | no course may name them: the finish's tunes, in the resident bundle |
| 6 *Attract* | `attract.bmu` | the title screen |
| 7 *First Roll* | `firstroll.bmu` | ROLL (FIRST ROLL) |
| 9 *Little Hop* | `littlehop.bmu` | HOP (LITTLE HOP) |
| 10 *Kite Hill* | `kitehill.bmu` | KITE (KITE HILL), in no build yet |
| 11 *Lodestone Gorge* | `lodestone.bmu` | LODE (LODESTONE GORGE), in no build yet |
| 12 *Clockwork Keep* | `clockwork.bmu` | KEEP (CLOCKWORK KEEP), in no build yet. The SECOND song for it (2026-11-25): the owner heard the first as "almost out of tune"; this one is a gavotte in D major on the bank's phase-true patches only, 1,601 bytes, the loop 56.3 s |
| 13 *Castle Climb* | `castleclimb.bmu` | CASTL (CASTLE CLIMB, the owner's course). D aeolian at 136.5, organ, glockenspiel, harp and pedal only; four sections (the assault, the terraces, the see-saw, the keep); 1,333 bytes, the loop 32 bars, 56.2 s. Host-checked on both arms (worst sustained note +2.4 cents on the speaker, +2.1 on the AdLib; one two-bar phrase in sixteen repeats the rhythm of the one before), **not yet heard** |
| 14 *Treasure Vault* | `vault.bmu` | VAULT (TREASURE VAULT, the owner's hidden course). C lydian (G major's notes) at 91 in 4/4, music box, glockenspiel, harp and organ only; a harp glissando, the hoard (music box, hushed) and the glitter (glockenspiel 16ths over the organ); 827 bytes, the loop 12 bars, 31.6 s (one pass 34.3 s: A cut to 4 bars, 2026-12-03, the owner's trial KEPT, so the glitter plays whole in the course's 35 s; it was 16 bars, 42.2 s). Host-checked on both arms (worst sustained note +2.5 cents on the speaker, +2.1 on the AdLib); heard by the owner (the full version) |

Songs 10 - 12 (2026-11-25) are each written up in their course's sheet,
section 16 ([KITE](bonanza-courses/KITE.md), [LODE](bonanza-courses/LODE.md),
[KEEP](bonanza-courses/KEEP.md)): host-checked on both arms, **not yet heard**.
(The package figures below were taken with KEEP's FIRST song, 967 bytes; its second is
1,601, and KEEP's part 51,337 bytes, LZ4 18,572. The package was not rebuilt for it.)
MEASURED when they were added, private trees at one commit: the default
`BONANZA.O88` (177,638 bytes; 182 of the 360 KB disk's 354 clusters) and its
four disks are byte-identical with and without the three in the manifest. With
KITE, LODE and KEEP added to the eight shipped courses, the package is 216,902
bytes (220 clusters) on the placeholder song and **217,366 bytes (221
clusters)** on their own: +464 bytes, one cluster.

