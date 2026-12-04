# HOLLOW MANOR: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/hollowmanor.bmu`, song 23 in `tools/bbmusic.py`'s manifest, named by the course's
`music hollowmanor`. It replaces the placeholder (TIME'S UP's notes under the song's name). Written before the
course's REFINE stage, so from the prototype's sheet (`../protos/manor.png`, `../protos/manor.py`'s beats and
`../protos/README.md`), not from a section 9 brief: if refinement reorders the course, the song's sections are
named for set pieces, not timed to them, and nothing needs moving.

**Nobody has heard it.** Everything below is the tool's arithmetic and its renders, read as numbers.

## The idea

A haunted house crept through and then floated over: a graveyard, a hall whose floor falls away, a stair
that will not keep still, a bookcase that is a door, then the ghost (the glass ball) over the cobweb, up the
chimney, along the ridge to ring the bell. So the tune TIPTOES and then FLOATS.

The motif is four steps up the C minor chord and a SIGH (the sixth, Ab, leaning on the fifth); the answer
creeps down onto the leading tone and STOPS there, unresolved, a foot held over a floorboard:

    g8 >c8 e-8 g8 a-4. g8 | f8 e-8 d8 c8 <b4 r4 |        Cm | G7

Why it is this course's and no sibling's: it is the only song in **harmonic minor**, and the chord the whole
piece leans on is the one that scale holds without an accidental, B D F Ab, the **diminished seventh**: the
intro climbs it, A's last phrase runs up it, the stair section sits on it, the bell's third stroke is it. The
obvious haunted-house cliche (a minor organ toccata) is avoided on purpose: the organ appears only as the
ghost's slow, held line and the bell's chords, never as a flourish.

## The figures

| | |
|---|---|
| key | C harmonic minor, ONE scale in every part: C D Eb F G Ab B. No accidental is written |
| tempo | 117.0 BPM straight: `groove 7`, `unit 16`, a 16th one row of 7 sub-ticks (128 ms), a bar of 4/4 a pattern (`rows 16`, 112 sub-ticks, 2.05 s) |
| form | intro 2 bars, then A 8, B 8, C 8, D 4 for ever (`loop 2`): **the loop is 28 bars, 3,136 sub-ticks, 57.4 s**; one pass with the intro 61.5 s |
| size | **1,661 bytes** packed (`BZM23.BIN`, 30 order rows). The largest song: Clockwork Keep 1,601, Castle Climb 1,333, Kite Hill 1,253, Treasure Vault 827 |
| voices | lead music box (A), glockenspiel (B, D), organ (C); bass harp (intro, A, C), pedal (B, D); chord harp, the glockenspiel's wisps (C), organ (D); drums kick and hat only |

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the LYCH GATE | (the harp bass alone) | the creak, C G Ab G in detached 8ths; C G, then up the diminished seventh B D F Ab into A |
| 1 - 4 | A, the TIPTOE | music box | the motif, the answer stopping on B; the motif on F minor (Ab C F Ab, the sigh G - F) and a half close on G |
| 5 - 8 | A | music box | the motif; the answer runs UP the diminished seventh instead of stopping; Ab and F minor; home to C minor. The harp walks in quarters and strikes the chord on every off-beat, softly (the hush of feet); a kick on each bar's first beat, the hat on the off-beats |
| 9 - 16 | B, the HAUNTED STAIR | glockenspiel | THREE-note figures in 16ths across a FOUR-beat bar, so the accent slips a step each beat: three see-saws a third of a swing apart. Up Ab, F minor, the diminished seventh, G; down Ab and the augmented Eb (Eb G B); a run up and back over F minor and the diminished seventh; G7. The pedal rocks a half bar each way; hat only |
| 17 - 24 | C, the GHOST | organ | the motif at HALF speed, held and floating; the harp rolls each chord in 8ths; no beat. The second half climbs (the chimney) to a held D6 over G. A glockenspiel wisp on the last beat of every other bar |
| 25 - 28 | D, the BELL | glockenspiel | a peal, four strokes a bar falling: C6 G5 Eb5 C5; C6 Ab5 Eb5 C5; B5 Ab5 F5 D5; B5 G5 F5 and a rest, over the organ's chords and the pedal; the bass's G3 is the pickup back into A |

Each section changes the lead's rhythm (detached 8ths and a sigh; running 16ths in threes; halves and wholes;
even quarters) and what is under it (walking quarters and off-beat chords; a rocking pedal and one chord a
bar; rolled 8ths and nothing else; held organ).

## What was checked (MEASURED on the tool's model)

- **Packs clean.** `python3 tools/bbmusic.py -o build/bz-song-manor` writes `BZM23.BIN` (1,661 bytes), no
  error or warning; `python3 tools/bbmusic.py --selfcheck` over the whole manifest: **29 songs, 35 effects,
  0 problems** (the packed notes are the source's). `--selfcheck --only` this file alone reports "no victory
  song", which is the one-file list's, not the song's.
- **Both arms rendered**: `python3 tools/bbmusic.py wav -o build/bz-song-manor/wav --arm spk|fm --song 23
  --secs 125` (two passes: the seam). RMS by section, the FM arm: intro 1,163, A 3,382, B 2,649, C 1,612,
  D 2,693, A again 3,382 (peak 13,105); the speaker arm 5,210 - 6,394 throughout. "A again" equals A to the
  digit: the loop returns where it should.
- **Every key is in the scale**: no note outside C D Eb F G Ab B in any voice (a throwaway script over `Seq`'s key log,
  not kept: step `bbmusic.Seq` one sub-tick at a time and read `keylog`, whose own tick field stays 0).
- **No semitone held against the tune.** Every place the lead sounds a semitone (or a seventh, or either
  plus an octave) from another voice for an 8th or longer was listed, and the chords re-voiced until three
  were left, all intended: the motif's sigh (Ab5 over the harp's G4, a minor ninth, bars 1 and 5) and the
  ghost's G5 over Ab (a major seventh, bar 18). G7 under A is struck as a bare G and F, F minor's second half
  as C F, Ab's first half as C Eb, B's G7 as G F, so the tune's passing notes rub against nothing.
- **The speaker** (`Seq.spk_choice` stepped over a pass and a loop): the lead holds it 5,730 sub-ticks of
  6,496, the bass 233 (the intro, and the last beat of A's second bar and of D: G3), the kick's blip 48.
  Every pitch the speaker sounds, at its whole-Hz tone and PIT divisor: **worst +3.0 cents** (Ab3, a bass
  note of the intro), every lead note within 1.4 cents. The bass never reaches the speaker below C3.
- **Patches**: only the five KEEP.md section 16 measured true on the tool's OPL2 (music box, glockenspiel,
  organ, harp, pedal). No pluckbass, bass, lute or stab; nothing with the chip's vibrato, no scoop, no
  arpeggio macro.
- **Drums**: the kick alone among the speaker's blips (D2 falling to B1, both in the scale); the hat is the
  chip's only. No snare (its A), clap (E) or tom. The kick sits only on a bar's first beat (in A and D) and
  never under B's runs, so the blip eats no run's first 16th; in D it lands on the peal's first stroke, which
  is a bell struck after a thump.

## What to listen for (when somebody first hears it)

- **The sigh and the stop.** Bar 1's Ab should ache over C minor, and bar 2 should hang on the B with nothing
  under the tune for a beat (the speaker plays the bass's G3 there). If the stop reads as a mistake rather
  than a held breath, fill the rest with the lead's own B tied over.
- **B's threes.** The figure should be heard as slipping against the beat, not as triplets. The hat on the
  off-beats is what keeps the four; if the hemiola blurs, put the hat on every beat instead.
- **C's level.** On the AdLib render C is about 6 dB under A (organ and rolled harp, no drums): meant as a
  hush, but if it drops out under the game's effects, raise the organ to `v13` (an additive patch: `v` moves
  one operator of two, so check the balance) or the harp roll to `v11`.
- **The bell's kick.** The peal's first stroke shares its start with the kick's blip on the speaker; if it
  sounds clipped, drop the kick from D (`drum DD`).
- **The seam.** D's last beat is a rest into A's G4; the bass's G3 pickup fills it on both arms.

## What was not done

Not heard by anyone; not built into any package (the song ships only in a course part that names it, and no
default build names it); no emulator run. The course's REFINE stage had not run, so there was no section 9
brief and no section 16 of `MANOR.md` to point here: the refine agent added the pointer since. *(The art
step, 2026-12-04: the song's 1,661 stored bytes are unchanged; MANOR.md section 10 carries the course's sizes
with the song and the art in - the binding form, the 8-byte identity form plus these bytes, and LZ4 - and they
are not repeated here, so they cannot go stale.)* The rows that cover
the song once the course is in a build are `bonanzasound` (and the course's own demo rows); the lead runs them.
