# Dragon's Spine: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/dragonspine.bmu`, song 25 in `tools/bbmusic.py`'s manifest, named by the
course's `music dragonspine`. It replaces the placeholder (TIME'S UP's notes under the
course's name). Written before the course's REFINE stage, so there was no section 9 brief:
the course's character is taken from the prototype (`protos/spine.py`, `protos/spine.png`,
the prototype README's row 11). If refinement retimes the spines, the one claim below that
moves is "a bar is a wave of the back".

## The idea

The course is a sleeping dragon, run from the spade of its tail to its head, while the
spines down its back rise and fall in a WAVE that travels tail to head. So the song has:

- **a HEARTBEAT**: the kick twice, lub-dub, at the top of every bar of the intro, the back
  and the scales. The dragon is asleep, not dead.
- **a RIPPLE**: under the tune the harp rolls up one chord and back down every bar, eight
  8ths, one wave a bar, like the spines.
- **a motif that is a wave**: `f+8 b8 >c+8 d4 c+8 <b8 a8 | b4. f+8 f+2` - up from the
  fifth to a crest on D and back over it, landing on the tonic and falling to rest on the
  fifth. Each time it comes back it starts HIGHER (on F+, then A, then B, then an octave
  up in A'), as the wave travels up the body to the head.

**THE BAR IS THE SPINES' PERIOD.** The prototype's back spines and the jaws' teeth run on
a 128-sub-tick period and the lesson's slow wave on 256 (`wave(back, 128, ...)`,
`wave(t, 256, ...)`, the teeth `pop(..., 128, 80, 0)`). At `groove 8` a bar of 16 rows is
exactly 128 sub-ticks, so one bar of the song is one wave of the back and two bars one
wave of the lesson: the song keeps the dragon's RATE. Its PHASE no song can hold (KEEP.md
section 16), so nothing is written to land on a spine.

## The facts

| | |
|---|---|
| key | **B aeolian**, and only its seven notes, B C+ D E F+ G A: no accidental in any part, so no A sharp ever sounds. The cadence is the old one, G and A climbing into B minor. (No other song in the game is in B: the shipped ones are in G, F, A, D, C and E, and the new siblings so far in F major and C harmonic minor) |
| tempo | 102.4 to the quarter, straight: `groove 8`, `unit 16`, a 16th one row of 8 sub-ticks (146 ms), a bar of 4/4 one pattern, 128 sub-ticks, 2.34 s |
| form | intro 2 bars, then A 8, B 8, C 4, A' 4 for ever (`loop 2`): **the loop is 24 bars, 3,072 sub-ticks, 56.2 s**; one pass with the intro **60.9 s** - a first clear of a 50 - 60 s course hears it about once |
| instruments | music box (A's lead), organ (B, the breath, A'), glockenspiel (the wingbeat), harp (the ripple, B's strikes, the jaws), pedal (the bass); kick, snare, clap. Only the bank's patches KEEP.md section 16 measured as true |
| size | **1,208 bytes** packed (`BZM25.BIN`, 26 patterns), against the placeholder's 152: +1,056 bytes in the course part. The courses' own songs run 827 (Treasure Vault) to 1,601 (Clockwork Keep); Castle Climb 1,333, Kite Hill 1,253 |

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the dragon ASLEEP | (the bass alone) | the heartbeat; the bass breathes B, F+, then D, E, C+ (the speaker plays it); the harp's ripple starts in bar 2 |
| 1 - 2 | A, THE BACK | music box | the wave on F+ over Bm, to rest on F+ |
| 3 - 4 | | | the wave on A, over D, to rest on A |
| 5 - 6 | | | the wave on B over Em, climbing on to the crest, a held B5 over G |
| 7 - 8 | | | it falls the whole octave in 8ths (A, F+m) and closes on B; a snare on three under all of A |
| 9 - 16 | B, THE SCALES | organ | steel's low road, slow and sure: in D (the same scale), quarters that walk over a walking pedal, the harp struck on two and four, the heartbeat twice a bar. D A Bm G D A G A: a half close on A |
| 17 - 18 | C, THE WINGBEAT | glockenspiel | octave leaps in 8ths, up and down the G and A chords - the wing beating - over the organ's held chord, kick and clap |
| 19 - 20 | C, THE BREATH | organ | long notes (F+ D, E C+ D E) with no chord; the bass climbs B, A, G, A; a snare gust (four 16ths) in each bar - the nostrils' headwind |
| 21 - 24 | A', THE JAWS AND THE HOARD | organ | the wave an octave up; then THE TEETH: one note snapped four times (B B F+ F+) with a harp chord, the claps clacking in the gaps and the bass growling between; a run up to the crest B; a fall onto A, left open: the loop's Bm resolves it |

The lead's rhythm changes with each section (the wave's 8ths and a held rest note; walking
quarters; octave 8ths; whole-bar breaths; snaps), and so does what is under it (the ripple;
strikes on the off-beats; a held organ chord; nothing; the jaws' chords).

## What was checked (on the host, the tool's model; NOBODY HAS HEARD IT)

`python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems.**
`python3 tools/bbmusic.py -o build/...` packs it with no error or warning.
(`--selfcheck --only apps/bonanza/music/dragonspine.bmu` reports "no victory song": that
is the one-file mode lacking the finish's tunes, not this song.)

Measured with the tool's own sequencer (`bbmusic.Seq`, `run`, `render`), one pass and the
loop twice more:

| | speaker | AdLib |
|---|---|---|
| pitch | worst sounded pitch **+2.2 cents** (D4) from the whole-Hz tone and its PIT divisor; range D3 - B6 | the F-numbers in this key: worst **+1.9 cents** (E), C+ -1.8, the rest under 1 |
| bass on the speaker | the bass sounds only where the lead rests: **every note it reaches is D3 or above** (D3, E3, F+3, B3, C+4); in the loop it speaks only in the jaws' gaps, and in the intro | - |
| seams the fold puts side by side | 8 lead-to-bass seams in the loop: 6 unisons or octaves, a fifth, a seventh; **no semitone, no tritone** | - |
| notes at once | one voice | **no two voices a semitone class apart for longer than 15 sub-ticks** anywhere in the pass |
| pitch classes | the seven of B aeolian | the seven of B aeolian |
| the loop | the second time round equals the third, tick for tick | the sequencer is the same one; loops at order row 2 |
| level | rms **0.200** over 30 s, sounding 98% (Castle Climb 0.192 and 95% on the same measure) | rms **0.090** over 30 s, peak 0.49, **no clipped sample** (Castle Climb 0.088, peak 0.49); by section: A 0.09 - 0.11, B 0.074 - 0.083, the wingbeat 0.108, the breath 0.058 (meant hushed), A' 0.063 - 0.082 |
| load | 7.7 tones a second (Clockwork Keep 7.5, Castle Climb 12.2) | 31.2 register writes a second (Clockwork Keep 32.4, Castle Climb 38.8); 22 sub-ticks in 3,328 ask more than the guest's 8 writes a frame (Castle Climb 28, Clockwork Keep 48): section changes, where a patch loads |

Two changes the measurements made: (1) the held notes first released 5 sub-ticks early
(`q5`), which let the bass through on the speaker for 2 sub-ticks at the end of every held
note - a chirp, and once a tritone (C+4 into the wingbeat's G5); they release 2 early now
(`q2`) and the bass is heard only where it is meant to be. (2) A was 4 - 5 dB louder than B
on the AdLib (music box at v14 over the ripple at v9): the lead is v13 and the ripple v7
now, A 0.09 - 0.11 against B's 0.08.

**The drums on the speaker.** Every drum blip is pitched and in the key: the kick D2 then
B1, the snare A5 then A4, the clap E5 then E4; no tom is written. A blip eats the first 2 -
3 sub-ticks of the lead note it starts with: the heartbeat (`k8 k8`) takes the head off the
first two 8ths of each bar in A and B, 2 - 3 sub-ticks of 16. The jaws' claps are written
in the lead's rests so the teeth's snaps stay whole.

## What to listen for

- The heartbeat alone at the start, then the ripple: does the harp's wave read as the
  spines going by, and is it a bed rather than a second tune (v7)?
- The motif climbing (F+, A, B) and the octave fall in bar 7: does it hum?
- B's organ against A's music box: the low road should feel heavier, not slower.
- The wingbeat's glockenspiel octaves at G6 - B6: bright enough, or shrill on the speaker?
- The breath: two bars of long organ notes with a snare gust - a held breath, or a hole?
- The jaws: four snaps with claps between. On the speaker the bass B3 / F+3 growls in the
  gaps after each clap; on the AdLib the harp chord snaps with the tune.
- The loop: A' ends open on A and the loop drops into the back's Bm with the heartbeat.
- On the AdLib the guest writes at most 8 registers a frame and the render does not model
  that: a section's first note follows its patch load by a frame or two, as in every song
  that changes instrument.

## Suite rows

Nothing here runs an emulator. The song is a section of the course part (SPEC.md 142.50.3),
so the rows that cover it are `bonanzamusic` (whose command is the `bbmusic.py
--selfcheck` run above, host only) and `bonanzasound` (the guest playing a course's song
out of its part; it plays ROLL's, so it reaches this song only through the shared
sequencer), plus the course's own rows once it has a test pathway. The lead runs them.
