# Porcelain Pagoda: the song (`pagoda.bmu`, song 26; NOT YET HEARD)

`apps/bonanza/music/pagoda.bmu`, named by the course's `music pagoda`. It was written at the SONG stage
before the course's REFINE stage had run, so there was no section 9 brief. The brief was taken from the
prototype: `protos/README.md` row 12, `protos/pagod.py` and the sheet `protos/pagod.png`.

## The idea

The course is ONE BUILDING TWICE. The pagoda's five roofs are climbed as rubber up the left faces: stepping
stones, a spring, a lift, the bracket steps and the boost hop, and the roof cannon. Then the ball is carried down
the other side as a porcelain vase (glass), which shatters on any fall of 3 units.

The song follows the same two halves:

- **Five notes, one for each roof.** Every part uses E major pentatonic (E F+ G+ B C+) and nothing else. The
  scale has no semitone, so no two voices can ever rub: the song is as clean as the glaze. The chords are built
  from the same five notes (E, C+m, a bare B fifth, F+ B C+), so the harmony is open and bell-like rather than a
  run of cadences.
- **The motif is the climb.** It goes five notes up the scale to the top roof and looks back down:
  `e8 f+8 g+8 b8 >c+4 | <b4 g+8 f+8 e4` (over E | C+m).
- **The glass rule is in the tune.** From the vase onward (sections B, C and D) the lead never FALLS by more
  than one step of the scale. It may leap up, but every way down is a step, just as every way down the pagoda
  is a drop the vase survives. The incense burner's great fall of 6 units becomes a run of 16ths down two
  octaves, each note a single step, so the great fall is taken softly. The same run opens the song as the
  garden's wind chimes.

**Not the cliché.** A pentatonic scale for a pagoda is the obvious choice. It was taken for its lack of
semitones, which keeps the porcelain clean, and NOT for "the East". The song uses no parallel-fourths riff, no
gong, no koto-style tremolo and no "oriental" four-note hook. It is a waltz on a harp and a music box.

**Distinct from its siblings.** The other new course songs are Sugar Rush (F major at 164), Hollow Manor
(C harmonic minor) and Mount Cinder (A minor in 7/8). This is the game's only pentatonic song and the only
one in E major. The game's other 3/4 song is Windmill Lane, a C major street-organ waltz with oom-pah-pah and
stabs. This one has no stab and no organ.

## The numbers

| | |
|---|---|
| key | E major pentatonic, only its five notes, in every part, the drum blips included |
| tempo | 117 BPM in 3/4: `groove 7`, `unit 16`, `rows 12`, `measure 12`. A 16th is 7 sub-ticks; a bar is 84 sub-ticks (1.54 s) and is one pattern |
| form | intro 2 bars, then A 8, B 8, C 8, D 8 for ever (`loop 2`). **The loop is 32 bars, 2,688 sub-ticks, 49.2 s**; one pass with the intro is 52.3 s |
| instruments | harp (lead of A and the intro's stones; struck chords), music box (lead of B and D; the chimes' echo and chords in C), glockenspiel (lead of C; the intro's chimes), pedal (bass). These are four of the five patches KEEP.md section 16 measured as true. The song has no organ: Treasure Vault already puts the glockenspiel over the organ |
| drums | the hat (chip only) and the CLAP, whose speaker blip is E5 then E4, the key's own tonic. No kick (its blip is D), snare (A) or tom is written, so even the blips are from the five notes |
| size | **1,460 bytes** packed, 34 patterns. For comparison: Clockwork Keep 1,601, Castle Climb 1,333, Mount Cinder 1,355, Sugar Rush 1,771, Treasure Vault 827. The course part grows by that much |

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 | the GARDEN GATE | glockenspiel | the wind chimes ring down the scale from E6 to E4, every note a step (the burner's fall, heard first) |
| intro 2 | | harp | the stepping stones: two level 8ths and three rising; the bass's B3 sounds in the rest |
| 1 - 4 | A, the CLIMB | harp | the motif; its answer; the motif a step higher; a turn on F+ B C+ |
| 5 - 8 | A | harp | the SPRING (an octave leap with rests round it), the LIFT (three slow quarters up), the BOOST HOP, the CANNON (E5 B5 E6 and a clap roll in its rest). The clap is on beat 3 |
| 9 - 12 | B, the VASE | music box | hushed; each phrase walks down one step at a time and waits; only a hat is tapped |
| 13 - 16 | B | music box | the BALANCE BEAM (tiptoeing 8ths), the PAPER SCREEN, the INCENSE BURNER (the two-octave fall in 16ths), and the vase set down on a held E4 |
| 17 - 22 | C, the WIND CHIMES | glockenspiel | three times: a bar with a gust (eight 16ths, the hat rattling with them) and then a bar to cross in its lull. The music box clinks an echo of each gust in the gust's rest. The last gust is the highest (to G+6) |
| 23 - 24 | C | glockenspiel | up past the chimes in 8ths, and down one step into the garden |
| 25 - 28 | D, the KOI POND | music box | over the harp rippling in 8ths: the motif BACKWARDS (the five roofs from the top down, each a step), then a float on a held F+ |
| 29 - 32 | D, the SHRINE | music box | the motif itself, looking back up at the pagoda; the turn to the cup; a clap (in the lead's rest) as the vase drops in; and B3 up to E4, the first stepping stone again |

The lead's rhythm changes with each section: bouncing 8ths with leaps and rests (A); slow, dotted and
waiting (B); a 16th gust followed by a quarter-note crossing (C); flowing 8ths over the ripple (D). The
accompaniment changes too: a waltz bass with a harp chord a bar and claps (A); a held bass and a soft struck
chord (B); a bass in quarters with the music box's echo and chords (C); a held pedal under the harp's ripple (D).

**The loop seam.** The only lead fall of more than a step after the vase is the pickup at the very end:
D's E6, a rest, then B3 rising to E4 into the climb. This is deliberate. The loop is a new ball at the gate,
rubber again.

## What was checked (MEASURED on the tool's model, host only)

- **Packing.** `python3 tools/bbmusic.py -o build/pagod-snd` packs the song with no error and no warning.
- **Selfcheck.** `python3 tools/bbmusic.py --selfcheck` reports 29 songs, 35 effects, 0 problems.
- **Harmony.** A script over `bbmusic.source_notes` checked one pass:
  - the pitch classes sounded are exactly {E, F+, G+, B, C+};
  - there are **0 sub-ticks** with two pitched voices a semitone class apart;
  - the lead falls more than one scale step only once in B, C and D: the seam described above. The first
    draft had two more such falls (G+5 to E5 at the end of the first gust, and in bar 22), and both were
    rewritten to step through F+.
- **Speaker arm** (the tool's sequencer, intro plus three loops, 8,232 sub-ticks):
  - It sounds 94% of the time, and its longest silence is 2 sub-ticks.
  - The worst sustained tone (14 sub-ticks or more) is **+2.9 cents** (G+3, a bass note in a rest). Every
    tone of 6 sub-ticks or more has a worst error of +2.9 cents and a mean of 0.71.
  - The lowest note it plays is E3: every bass note written under a lead rest is E3 or higher. B2, E2 and F+2
    are 6 to 10 cents out on the speaker, and the AdLib alone plays them, under the lead.
  - Pitch classes sounded: the five.
  - The second loop equals the third, tone for tone (325 tones).
  - Of the 152 lead keys a pass, 6 start under a clap blip.
- **AdLib arm.**
  - The worst F-number error over the notes used (MIDI 37 to 92) is 1.9 cents.
  - The register writes of loop 3 equal loop 2's (1,641 writes a loop).
  - The busiest sub-tick has 70 writes: a section change, where every voice is re-patched at once. Mount
    Cinder's has 69 to 71, Treasure Vault's 57. The guest spreads these at 8 a frame, which the render does
    not model.
- **Renders**, `tools/bbmusic.py wav --song 26 --secs 104`, both arms (pyopl from a scratch directory through
  `PYTHONPATH`):

  | | whole | intro | A | B | C | D | loop envelope correlation |
  |---|---|---|---|---|---|---|---|
  | speaker | rms 0.192 (-14.4 dB), peak 0.21 | 0.192 | 0.196 | 0.196 | 0.190 | 0.191 | 0.9986 |
  | AdLib | rms 0.095 (-20.4 dB), peak 0.44, no clipped sample | 0.086 | 0.094 | 0.099 | 0.093 | 0.100 | 0.9990 |

  On the AdLib, each voice was also rendered alone (scratch copies of the song with the other columns blanked).
  The first draft's harp lead in A was barely above the pedal (rms 0.051 against 0.046), so the harp lead was
  raised from v13 to v15 and the glockenspiel lead from v11 to v13. After that change the lead alone reads
  0.067 to 0.082 per section, against the bass's 0.046, the chords' 0.014 to 0.026 and the drums' 0.003 to
  0.022: **the lead is the loudest voice in every section.**

**Nobody has HEARD it.** Every figure above comes from the tool's model and its renders: for the speaker, a
square wave through one low-pass filter; for the AdLib, DOSBox's OPL2. Neither is a 5150's cone or a real
YM3812. A listen on both arms is owed.

## What to listen for

- **The intro's chime fall and the burner's fall (B, bar 15)** are the same eleven notes, on the glockenspiel
  and then on the music box. Listen for whether the second is heard as the first coming back.
- **A on the speaker.** The clap on beat 3 takes the first 2 or 3 sub-ticks of the lead note that starts
  there (6 keys a pass). If it chips the climb's tune, move the clap to the 8th after (`h8 h8 h8 h8 h8 c8`).
- **B's waits.** The rests in bars 10, 12 and 14 let the pedal's F+3, G+3 and G+3 through on the speaker.
  Check that they sound like waiting, not like a gap.
- **The harp lead.** Is it bright enough at v15 against the pedal on the AdLib? If not, `voice lead` could
  become the music box for A as well, at the cost of A and B sounding alike.
- **The 3/4 at 117 BPM over a HARD course of about 60 to 90 s.** One loop is 49 s, so a first clear hears it
  about one and a half times. `groove 8` (102 BPM, a 56.3 s loop) is a one-word change if it feels hurried.
- **The section changes.** 70 register writes at once on the AdLib means that the first note of B, C and D may
  follow its patch by a frame or two.

## Covered by

The suite rows that cover a song are `bonanzasound` (MartyPC) and `bbmusic --selfcheck` (the `bonanzamusic`
row's command). Once the course is on the test pathway, `bonanzacourse`, `bonanzapath` and `bonanzaexit` will
also play it. No emulator was run here. The song ships in no default build (song 26 is in the manifest, and
only `pagod.bbc` names it), so no default image changes.
