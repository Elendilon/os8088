# THE SUNKEN TEMPLE: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/sunkentemple.bmu`, song 24 of `tools/bbmusic.py`'s manifest, "The Sunken Temple";
the course will name it with `music sunkentemple` (the refine stage's `templ/sketch.py` writes that line:
neither the prototype's draft nor a course file carries it yet). The file's own header is the full account;
this is the summary and what was checked.

Written before the course's refine stage, so from the prototype alone: [../protos/README.md](../protos/README.md)
(row 10), `protos/templ.py`'s docstring and `protos/templ.png`. When the refine stage writes TEMPL.md's
section 9, this song should be read against it (see *What to listen for* and *Still owed*).

## The idea

The course is ONE POOL CROSSED TWICE: swum OVER as rubber for the ring key, then sunk UNDER as steel to the
plate that lowers rubber's drawbridge, and back up the lift and both flights to the altar. So the tune has a
SURFACE. The motif rises from E4, the water line, and comes back to it - up a fifth, a ripple, down the
steps:

    e4 b4. a8 g8 a8 | b8 >c8 <b8 a8 g4 e4 |          (A, over the water: the recorder)

and in the dive the same two bars are played as their REFLECTION, mirrored about that E4 step for step (B4,
four steps above, becomes A3, four below), so the tune hangs under the surface upside down, on the organ,
low, in A minor's colour on E minor's notes:

    e4 <a4. b8 >c8 <b8 | a8 g8 a8 b8 >c4 e4 |        (C, under the water: the organ)

Over and under is the course's one idea, and it is this song's: no other course is about a mirror. The
intro plays the motif an octave down on the harp before the flute has it, the reflection before the thing.

## The facts

| | |
|---|---|
| key | E aeolian, ONE scale in every part (E F# G A B C D), no accidental anywhere. Deliberately no D sharp: harmonic minor's augmented second is the "snake charmer" cliché, the cheap way to say temple. The cadence is the modal one, D to Em |
| tempo | 4/4 at 117.0 BPM: `groove 7`, a 16th one row of 7 sub-ticks, a bar a pattern (16 rows, 112 sub-ticks, 2.05 s) |
| form | intro 2 bars, then A 8, B 8, C 4, D 8 for ever: **the loop is 28 bars, 3,136 sub-ticks, 57.4 s**; one pass with the intro 61.5 s |
| instruments | lead RECORDER (A, B, D) and ORGAN (C); bass PEDAL (the harp in the intro); chord HARP (struck chords, then drips) and GLOCKENSPIEL (C's bubbles); drums kick, two TOMS, hat |
| bytes | **1,567** packed (30 patterns). Against the others: Clockwork Keep 1,601, Castle Climb 1,333, Little Hop 1,309, Kite Hill 1,253, Lodestone Gorge 1,092, Treasure Vault 827 |

| bars | section | lead | what happens | chords |
|---|---|---|---|---|
| intro 1 - 2 | the temple at rest | (none: the harp in the bass) | the motif an octave down, E3 - C4, on the harp alone, which the speaker plays (`spkbass`); a low tom each bar | - |
| 1 - 8 | A, the FLIGHTS | recorder, E4 - E5 | the motif on E; again a step lower on D to a half close on F#; a run up to D5; down the steps to a held E and a beat of the bass | Em, C Em, D, D, C G, Am D, Em, Em |
| 9 - 16 | B, the SWIM | recorder, G4 - G5 | long floating notes in G major's light (the same seven notes): a whole bar of A held at bar 12; the harp DRIPS, one 16th on each off 8th up and down the chord; the pedal held; only a soft hat, so the speaker's float is unbroken; it ends on a held G while the bass steps down B3 A3 G3 E3 into the water | G, C Am, Em, D, G D, C Am, G D, G |
| 17 - 20 | C, the DIVE | organ, E3 - E4 | the REFLECTION: the motif mirrored, sinking to the bed (E3) and rising out by the arch; no chord, a tom like a heartbeat, and the glockenspiel's bubbles going UP (A5 C6 E6) while the tune goes down | Am, Am C, Am D, Em |
| 21 - 28 | D, the RETURN | recorder, E5 - F#6 | the motif an octave up, then new answers that climb (the lift, the flights, the bridges, the sun disc) to F#6 over a D major half bar, and a CASCADE down the E minor chord, E6 B5 G5 E5 B4 G4 F#4, that lands on the motif's E4 at the loop: the way back down the flights | Em, C Em, C, D, Em Am, C Am, G D, Em |

What changes section to section, so the 57 s does not repeat itself (the owner's complaint about Kite Hill's
first version): the lead's instrument (flute, flute, organ, flute) and register (E4, G5, E3, E6); the
rhythm under it (the pedal in halves and the harp on two and four; held pedal and 16th drips; a drone and
bubbles; the pedal pumping octaves in quarters with the toms); and the drums (kick and tom; a hat alone; a
tom alone; kick, tom and hats). MEASURED on the lead over the loop: 28 bars, **15 different bar rhythms**,
the commonest 6 bars (the motif's own, its identity: A1, A3, B5, C1, D1, D5), and **no two-bar phrase with
the rhythm of the one before it** (0 of 13; Kite Hill's revision 0 of 17, Castle Climb 1 of 15, by the same
script).

## In tune

The rules KEEP.md section 16 found, kept:

- **One scale in every part.** Its two semitones are F# - G and B - C; no two parts hold either pair longer
  than a passing 8th. (A7's dotted G sits over E minor, not over D, for that reason.)
- **The patches.** Harp, organ, pedal and glockenspiel, which KEEP measured true; and the RECORDER, which
  carries the chip's vibrato (7 cents either way, centred) but no scoop and no settling: Kite Hill's lead,
  the temple flute here. No pluckbass, bass, lute, stab or horn; no arpeggio macro.
- **The speaker.** The lead is the tune, E3 to F#6. `spkbass` gives it the bass only where the lead rests
  (the intro, A's last beat, B's last half bar), and every bass note it can reach there is E3, G3, A3 or B3:
  this key's bottom octave is 6 - 10 cents out on the speaker (E2 -8.6, F#2 +9.3, B2 -6.7), so the pedal
  plays down there only under a lead note, where the AdLib alone sounds it.
- **The drums are pitched and in the key.** The kick falls from D2, the toms are E3 and A2, both in E
  aeolian, so the TOMS can be the temple's drums (none of the five course songs since KEEP uses them; KEEP's D major could not). No snare or clap is written. A
  blip falls only on a lead note's start or in a rest, never inside a held note: the bars whose third or
  fourth beat is inside a held note take the drum pattern without the tom (`DA0`), and the swim and the
  cascade's run carry no blip at all.

## What was checked, on the host (MEASURED on the tool's model; nobody has heard it)

`python3 tools/bbmusic.py -o build/song` packs it with no error or warning; `python3 tools/bbmusic.py
--selfcheck`: **29 songs, 35 effects, 0 problems**. Both arms rendered to WAV (`wav --song 24 --secs 122`:
the pass and a loop more) and read back, and the sequencer's model stepped for the intro and three loops
(`scratchpad/templ/check.py`, `lev.py`, `bal.py`, not kept in the tree):

| | speaker | AdLib |
|---|---|---|
| pitch | worst tone **+2.5 cents** (C4, 27 sub-ticks); 171 sustained tones (14 sub-ticks or more), 394 of 6 or more, mean 0.86 cents; none below E3 | the F-number tables' rounding, as every song (KEEP: +2.1 worst) |
| notes | the seven pitch classes of E aeolian and no other | 1,351 keys over intro and three loops: no tuned note outside the scale; 51 semitone-class overlaps between parts, the longest **13 sub-ticks** (a passing 8th) |
| the tune | every one of 246 lead keys (intro and two loops) sounds at its sub-tick, 66 of them after a drum's blip; no blip inside a lead note | - |
| the loop | the speaker's second loop equals its third, tone for tone; no note of any part held across the loop point | the same keys |
| level | rms 0.198, **-14.0 dB** (Clockwork Keep -14.4, Castle Climb -14.5), sounding **96%** of a loop; each section -13.8 to -14.5 | rms 0.120, **-18.4 dB**, peak 0.45, nothing clipped (Kite Hill -17.5, Lodestone -17.9, First Roll -19.0; Clockwork -22.5, Castle -21.7). By section: intro -26.0, A -17.5, B -18.1, **C -23.4** (the dive on the organ, hushed: on purpose), D -17.2 |
| balance | - | the lead alone 4.9 dB over the accompaniment alone (Kite Hill 5.0; Castle Climb -4.2, whose organ lead sits in its band) |
| load | 6.0 tone writes a second | 29.7 register writes a second (Clockwork 32.4, Castle 38.8); 43 sub-ticks of a pass ask for more than the guest's 8 a frame (Clockwork 48, Castle 28): every section's first note behind its patch, as in every song that changes instrument |

**Not checked**: the course compile with the song in its part. Neither `protos/templ.bbc` nor a
`apps/bonanza/courses/templ.bbc` names `music sunkentemple` yet, so no part carries it; the refine stage's
compile is where its 1,567 bytes (less, LZ4-packed in the part) are first counted.

## What to listen for

- **The reflection.** Bars 17 - 18 should be heard as bars 1 - 2 upside down. If it reads only as "a low
  tune", the mirror is not landing; the cheapest fix is to give C the recorder too (the same voice, so the
  ear hears the same line turned over) and keep the organ for the pad under it.
- **The swim's float on the speaker**: B is the longest stretch with no blip (16.4 s), and bar 12 holds an
  A4 for 2.05 s. KITE found 3.6 s a drone; 2 s should not be.
- **The recorder's level against the pedal and the harp** on a real YM3812: on the render the flute
  carries the AdLib mix by about 5 dB, which is Kite Hill's balance.
- **The cascade into the loop** (bar 28 into bar 1): E6 down two octaves to F#4 and the motif's E4. It is
  the seam a player hears every 57 s.
- **The toms on a 5150's cone**: pitched blips falling by semitones from E3 and A2 - the course's temple
  drums. They are the speaker's only percussion besides the kick.

## Against the course (PREDICTED; the course is not refined yet)

The prototype guessed 48 s on the autopilot for 119 tiles; the brief is 50 - 60 s for a first clear and
90 s for a normal player. The loop is 57.4 s, so a first clear hears it about once and a normal player
about one and a half times. The song's sections are not tied to the course's (no song can hold a timer's
PHASE, KEEP.md section 16), but its ORDER is the course's: the flights (A), the swim (B), the dive (C) and
the return over the bridge to the altar (D). A song row is 7 sub-ticks and a bar 112; if the refine stage
times the second bridge or the sun disc's quarter-turn to 56, 112 or 224 steps, the song keeps its RATE.

## Still owed

- A LISTEN on both arms, the owner's: the renders are `24-sunkentemple-spk.wav` and `24-sunkentemple-fm.wav`,
  made by `python3 tools/bbmusic.py wav -o DIR --song 24 [--secs 122]`; the speaker's is a square wave
  through one low-pass, the AdLib's DOSBox's OPL2, neither a 5150's cone nor a real chip.
- Reading against TEMPL.md's section 9 once the refine stage writes it, and a pointer under its section 16
  (the refine agent adds it).
- The guest: `bonanzamusic` (the bbmusic selfcheck) covers the song now; `bonanzasound` plays another
  course's song; the frame cost on the XT is not measured (PREDICTED low: 6 speaker writes a second).
