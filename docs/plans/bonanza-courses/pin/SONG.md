# Pinball Palace: the song (`pinball.bmu`, NOT YET HEARD)

`apps/bonanza/music/pinball.bmu`, song 17 in `tools/bbmusic.py`'s manifest, named by the
course's `music pinball`. Written 2026-12-04 from [PIN.md](../PIN.md) section 9 (the refine
stage's song brief) and section 1. It replaces the placeholder (TIME'S UP's notes under this
name). **Nobody has heard it.** Every figure below was taken on the tool's model
(`bbmusic.Seq`, its speaker fold and its AdLib arm) or on `bbmusic.py wav`'s renders (a square
wave through one low-pass for the speaker, DOSBox's OPL2 through pyopl for the AdLib). None
comes from a 5150's speaker or a real YM3812.

## The idea

The course is a 1970s electro-mechanical pinball table, played twice: steel through the
bumpers, the flippers, the ramp and the lock, then rubber for the jackpot. The brief asked for
"bright, busy, a little brash, and a little lonely when the ball drains", about 130 - 140 BPM,
and a rising four-note "ding ding ding DING" score-reel chime that answers itself a step
higher each time.

So the motif is **three 8ths up a chord and a DING on the octave**, on the glockenspiel:
`e g+ b >E`. Each bar of the A section answers it a step higher, the way a score reel climbs:
the DINGs go **E5, F+5, G+5, A5**, then from the top back down **E6, D6, C+6, B5**, the ball
rolling back to the flippers. Every section after that is one of the table's set pieces in the
order the route demo plays them.

| | |
|---|---|
| key | **E mixolydian** (E F+ G+ A B C+ D), the arcade's rock-and-roll colour: the D chord under the E (bVII - I). The second ball is **A mixolydian** (A B C+ D E F+ G). No other song in the game or among the thirteen new ones is mixolydian (the nearest are D dorian, G dorian, C lydian) |
| tempo | **136.5 BPM**, straight and driving: `groove 6`, `unit 16`, a 16th one row of six sub-ticks (110 ms), a bar 96 sub-ticks (1.76 s), a pattern two bars |
| form | intro 2 bars, then A 8, B 4, C 4, D 2, E 6, F 4 for ever: **the loop is 28 bars, 2,688 sub-ticks, 49.2 s**; one pass with the intro 2,880 sub-ticks, 52.7 s |
| instruments | lead **glockenspiel** (the chime), **organ** for the flippers and the lock, **music box** for the drain; bass and chords **harp**; drums kick, snare, hat |
| size | **1,994 bytes** packed since the ART stage's cuts (2,299 as written; the placeholder was 152). Its LZ4 alone is **1,024** (1,119 as written; in the part, as section S, it was 1,100 before the cuts) |

## Section by section

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the PLUNGER | glock | the bass pulled back: eight E3s (a volume ramp v8 to v15 until the ART stage's cuts), over kick and the flippers' hats (`DB`); then the launch, a 16th run up the E chord from E3 to B5. Played once: no slow intro, the tune is in by the second bar |
| 1 - 8 | A, the BUMPERS | glock | the motif climbing a step a bar (E D E A), then from the top back down (E D A E). A boogie bass in octaves (E3 E2 E3 E2 B2 E3 D3 B2), the harp's chord stabs on the off-beats, kick and snare busy |
| 9 - 12 | B, the FLIPPERS | organ | a held note and a flick: `e2.` and two 16ths and an 8th, then `e4. f+8 e2`; the same figure a step up. A throbbing B pedal in octave 8ths, A over B then B minor 7: the two-bar "tense, held" figure the brief asked for. Kick and hats, no snare |
| 13 - 16 | C, the RAMP | glock | rising 16th runs, each bar a step higher (E, F+m, A, D), the bass pumping octaves under them, four on the floor under 16th hats. It stops on D6 with half a bar of bass alone |
| 17 - 18 | D, the LOCK | organ | a fanfare: `d8. d16 d8 f+8 a4 >d4` on D, then the same rhythm on E7 (B B B D E), the dominant of the new key. A snare roll |
| 19 - 24 | E, the SECOND BALL | glock | the motif again a fourth up, in A mixolydian: DINGs A5, B5, C+6, D6, C+6, then home through E (the pivot bar, E mixolydian's) to a held E6. The flippers' kick and hats (`DB`) and NO chord stabs since the ART stage's cuts: lighter than A |
| 25 - 27 | F, the JACKPOT | glock | the chime rung in 16ths, `e g+ b >e` three times and a DING, over big chords struck twice a bar (E, D, A), kick and snare on every 8th |
| 28 | F, the DRAIN | music box | the motif slowed to quarters, alone over a soft bass, the drums out: the "little lonely" moment. Then the loop goes back to A, whose first 8th is a rest, and the plunger fires again |

## Why it is in tune (each MEASURED on the tool's model)

The rules are KEEP.md section 16's.

- **Only the patches KEEP.md section 16 measured as true**: glockenspiel, harp, organ, music
  box (true to under half a cent, D2 to D6). No `pluckbass`, `bass`, `lute` or `stab` (they
  drift flat as they decay), and nothing with the chip's vibrato (trumpet, horn, recorder,
  fiddle, strings, chip).
- **One scale at a time in every part.** E mixolydian, and A mixolydian for bars 19 - 23; the
  key changes in every part on the same bar. The AdLib arm sounds exactly those eight pitch
  classes (E F+ G+ A B C+ D, and G only in A mixolydian's bars).
- **The drums the speaker blips are in both keys.** The kick falls from D, the snare snaps A
  to A. D and A are notes of E mixolydian and of A mixolydian; that is one reason for the mode.
  No tom (its fall is chromatic) and no clap.
- **No two voices a semitone class apart for longer than a passing 16th.** Over a whole pass:
  9 such pairs, each 5 sub-ticks, every one a 16th of the ramp's runs passing over a chord tone.
  The first draft had 14, five of them 11 sub-ticks long: the bass's passing G+ under an A
  chord, C+ under D and F+ under G, and a chord stab on G+ under the bass walking to A. The
  bass now walks by sixths (A A E F+ E, D D A B A, G G D B G), and that stab is gone.
- **The speaker.** `spkbass` gives it the bass only where the lead rests. All 62 bass tones it
  plays are C3 or above (none in the bottom octave, where its whole Hz are up to 11 cents
  out). Worst sustained tone (6 sub-ticks or more) **+2.9 cents** (a bass G+3), lead **+2.0**
  (E4). The lead-to-bass seams it plays side by side: a unison or octave 8 times, a fourth or
  fifth 12, a third or sixth 21, a whole tone 6. None is a semitone or a tritone.

## What else was checked

| check | result |
|---|---|
| `python3 tools/bbmusic.py --selfcheck` | 29 songs, 35 effects, 0 problems |
| `python3 tools/bbmusic.py -o <dir>` (the pack) | no error, no warning; `BZM17.BIN` 2,299 bytes as written, **1,994 after the ART stage's cuts** (selfcheck 0 problems after them too) |
| size against the existing songs | the largest: Clockwork Keep 1,601, Castle Climb 1,333, Little Hop 1,309, Kite Hill 1,253. It plays 28 bars of loop with few repeated phrases (the A riff's three bass phrases and the drum patterns are shared) |
| the loop, speaker | the second pass equals the third, tone for tone; envelope correlation 1.0000 over 49.2 s |
| the loop, AdLib | envelope correlation 0.9999 over 49.2 s (the harp's and the glock's rings carrying across the seam) |
| level, speaker | rms 0.191, sounding 92% of the time (Clockwork Keep 0.200 and 91%); every section 0.18 - 0.20 |
| level, AdLib | rms 0.097, peak 0.50, no clipped sample (Bounce Trial 0.087, First Roll 0.112, Clockwork Keep 0.079). By section: intro 0.079, A 0.102, B 0.070, C 0.108, D 0.081, E 0.098, F 0.121, the drain 0.068. The first draft was 0.107 with the jackpot at 0.138; the glock went from v14 to v13 and the jackpot's chords from v9 to v8 so the bumpers' and boosts' effects are not masked |
| speaker load | 10.3 tones a second, drum blips included (Clockwork Keep 7.5, Bounce Trial 21.6) |

### The AdLib's write rate (the guest's cap of 8 registers a batch)

`bbmusic.py`'s `Chip` writes every register a voice needs, but the guest
(`bzsound.inc`, `.want`/`.cap`) serves the voices in the order effect, lead, drums, bass, chord.
It writes a patch at most a cap's worth at a time, and it stops serving once a batch holds more
than four registers. The render does not model this, so a scratch simulator of that loop (one
batch a sub-tick, and again one every three sub-ticks for a slow frame) measured how late each
keyed note reaches the chip, beside songs that ship:

| one batch a sub-tick | registers a second | batches over 4 | notes late, mean | latest | 3 sub-ticks late or more |
|---|---|---|---|---|---|
| **Pinball Palace** | 57.4 | 8.9% | 0.30 | 6 (a chord voice) | 16 of 860 |
| Castle Climb | 38.5 | 4.7% | 0.31 | 8 | 6 of 518 |
| Clockwork Keep | 32.0 | 5.5% | 0.50 | 8 | 30 of 551 |
| Bounce Trial | 78.5 | 10.6% | 0.34 | 5 | 3 of 689 |
| First Roll | 88.0 | 16.6% | 1.17 | 10 | 113 of 652 |

The lead is never more than one sub-tick late, and the drums are on time. What waits is the
harp chord's upper voices behind a beat where lead, drum and bass all strike: a strum of 1 - 2
sub-ticks (18 - 37 ms). At one batch every three sub-ticks it is mean 1.5 and at most 21 (Castle
Climb's 30, First Roll's 30, Clockwork Keep's 25). The worst places are the first notes after an
instrument change (glock to organ at the flippers and the lock, organ to glock at the ramp),
which follow their 11-register patch, as in every song that changes instrument. The first draft
put the jackpot's chords on the organ: three chord patches behind a lead of unbroken 16ths, 42
sub-ticks late at the slow rate. They are on the harp now, which the chord voice already holds.
The hats and the snare share the AdLib's second drum channel (both `alt`), so no pattern mixes
them: the only drum patch is at a section's start (intro and B, C, E hats; A, D, F snare).

## What to listen for

- **The DINGs climbing** in A (E F+ G+ A, then E D C+ B from the octave): if the tune does not
  read as "the score going up", the motif has failed.
- **The flippers' figure** on the organ: it should feel held and tense over the B pedal, not
  slow.
- **The key change at the second ball** (bar 19): A mixolydian after the lock's E7 should sound
  like a lift, and the pivot bar on E (bar 24) like coming home.
- **The drain bar** on the music box: one quiet bar. Is it lonely, or does it read as a
  mistake?
- **On the speaker** the glock's melody is a square wave held for its whole gate. The
  off-beat chord stabs do not exist there (the speaker plays no chord). The bass is heard only
  in the lead's 8th rests at the start of each motif bar, in the intro, at the ramp's end and
  where a bar ends on a rest.
- **On the AdLib**, the chord stabs against the bumpers' own sounds in a real run: the bumper
  effect is TITHE's bell, which sits near the glock's register.

## What it costs the course (MEASURED, `bbcourse.py --strict -o`, the course as the ART stage leaves it)

As written, the song left the course **151 bytes** of LZ4 under the 90 s class (the refine's
course: part 54,979, LZ4 18,674, section S 1,100). The ART stage needed bytes, so it took the
cuts this section listed, and two more of the same kind (MEASURED on the song alone,
`bbmusic.py emit` and `packed_len`):

| cut | bytes | LZ4 alone |
|---|---|---|
| as written | 2,299 | 1,119 |
| (1) the second ball's drums `DE` -> the flippers' `DB` | 2,226 | 1,102 |
| (2) the second ball's chord stabs `CE1` - `CE3` -> none | 2,124 | 1,078 |
| (3) the intro's volume ramp -> a steady v12 | 2,115 | 1,049 |
| (4) the jackpot's first bass `BF1` was `BA1` note for note: it plays `BA1` | 2,064 | 1,043 |
| (5) the intro's drums `DI` -> the flippers' `DB` | **1,994** | **1,024** |

None of them changes a lead note, a bass note or the form; the hats/snare rule (one patch at a
section's start) still holds. The AdLib renders, the level table and the cap simulation above
were taken on the song AS WRITTEN and were not re-run after the cuts (the cuts only take voices
away). The whole song is only about 1,020 of the course's LZ4, so no cut that keeps the tune
gives back more than about 100: the rest of the ART stage's room came from the course
(pin/ART.md section 1).

With the art in, the course is part **54,722 bytes** in RAM with the song, its 8-byte
identity form with the song **61,974** (3,050 under 65,024: the figure that binds, pin/ART.md),
and **LZ4 18,763**: 62 under the 18,825 class.

## Still owed

A listen on real hardware, on both arms, is the owner's. The cap simulator is a scratch script
(not in the tree). It copies `bzsound.inc`'s serving loop as read and has not been checked
against the guest instruction for instruction.

## How it was checked (the commands)

```sh
python3 tools/bbmusic.py --selfcheck
python3 tools/bbmusic.py --only apps/bonanza/music/pinball.bmu sizes
/usr/local/bin/python3.13 tools/bbmusic.py wav --only apps/bonanza/music/pinball.bmu -o <dir> --secs 105
```
