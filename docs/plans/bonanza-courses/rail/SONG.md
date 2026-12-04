# Roundhouse Junction: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/roundhouse.bmu`, song 21 in `tools/bbmusic.py`'s manifest, named by the course's
`music roundhouse`. It replaces the placeholder (TIME'S UP's notes under the course's name). It was written
before the course's REFINE stage, so there was no sheet section 9 brief. The course's character comes from
[../protos/README.md](../protos/README.md) and [../protos/rail.py](../protos/rail.py) / `rail.png`: a train
set where the ball is the train. Its stations are a STATION, a LEVEL CROSSING (two drawbridges out of step, period 256),
a TUNNEL, a SIGNAL BOX whose lever throws the POINTS, an EXPRESS up an INCLINE, and a ROUNDHOUSE turntable
that deals the ball onto the MOUNTAIN line (a rack climb to the summit halt) or the COAST line (the sea
wall's spikes, period 128; the viaduct; the pier).

Nobody has heard it. Every figure below comes from the tool's model and renders: the speaker is a square
wave through one low-pass, and the AdLib is DOSBox's OPL2 through `pyopl`.

## The idea

A **railway galop**. The galop was the nineteenth century's railway dance (Lumbye's *Copenhagen Steam
Railway Galop*, 1847), so it is a toy train's own music. It also differs in idiom from every song the game
has: a gavotte, a waltz, a funk vamp, a shuffle, a march, two 6/8s. The motif is the **turntable**. A
melodic TURN (upper note, note, lower note, note; the ornament is literally called a turn) follows a climb
up the chord as the train pulls out:

    e8 a8 >c+8 e8 | f+16 e16 d16 e16 a8 e8 |      (over A | A)

The answer has the same shape on the dominant, as a galop's strain does. The B strain is the turntable
itself: glockenspiel 16ths that go ROUND each chord, which then DEALS twice, once onto a climbing ending (the
Mountain line) and once onto a falling one (the Coast line). The course's one choice is in the tune.

| | |
|---|---|
| key | A major, and ONLY its seven notes: no accidental in any part. The trio's tunnel is F sharp minor, the same seven notes. Before this, only Little Hop (a hard skip at 149) was in A major |
| tempo | 2/4 at 204.8 to the quarter, 102.4 bars a minute (a galop's): `groove 4`, `unit 16`, a 16th one row of 4 sub-ticks (73 ms), a bar 8 rows (32 sub-ticks, 0.59 s), a pattern 4 bars (`rows 32`, 128 sub-ticks, 2.34 s) |
| form | intro 8 bars, then A 16, B 24, A 16, C 24 for ever: **the loop is 80 bars, 20 patterns, 2,560 sub-ticks, 46.9 s**; one pass with the intro **51.6 s** |
| instruments | organ (lead, the whistle), glockenspiel, harp, pedal: only the bank's patches MEASURED true (KEEP.md section 16). Drums kick, snare, hat; no tom, no clap |
| size | **2,221 bytes** packed (22 order rows, 49 phrases), **1,139 bytes LZ4** (`os88lz.lz4_compress`). Beside the others: Clockwork Keep 1,601 / 1,054, Castle Climb 1,333 / 1,089, Kite Hill 1,253 / 740, Treasure Vault 827 / 584. The largest song before compression and about the same as Castle Climb after it: the 16th circles and the 8th hats are many events, and a galop repeats its strains, which LZ4 takes back |

## Section by section

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the STATION | organ | the guard's WHISTLE: E5 over the organ's A C+, "toot, toooot" |
| intro 3 - 8 | the engine pulls away | (the bass alone) | the pedal chuffs A3 E3 in quarters with kick and snare, then 8ths, then 16ths under hats, and runs up the scale E3 to D4 into the train's first note. The speaker plays all of it (`spkbass`) |
| A 1 - 8 | the MAIN LINE | organ | the motif on A and on E; a fall down E7 and a climb up the scale; an open held E |
| A 9 - 16 | | organ | the motif again; D, the turn on E, the leading note, and a close on A4. The pedal runs E3 to A3 in the last rest |
| B 1 - 8 | the TURNTABLE | glockenspiel | 16ths round D, D, A, A; then Bm, E, A, and a held B with E's pickup, over the organ held, a chord a bar |
| B 9 - 12 | the MOUNTAIN line | glockenspiel | 8th arpeggios climbing D, E, F+m to E6 held: the summit halt |
| B 13 - 20 | the turntable again | glockenspiel | as B 1 - 8 |
| B 21 - 24 | the COAST line | glockenspiel | arpeggios falling from D6 in waves, D, A, E, and home on A |
| A | | organ | as above |
| C 1 - 8 | the TUNNEL (trio, F+ minor) | harp | quarters and 8ths low in the fourth octave, no chord, only hats in the dark and the pedal chuffing 8ths; ends open on C+ |
| C 9 - 12 | the SIGNAL BOX | glockenspiel | the BELL CODE for an express: four rings of E6, and the bass answers four beats (B3, then G+3) in the gaps, which is what the speaker plays |
| C 13 - 16 | the POINTS | glockenspiel | the lever thrown: 8ths over E, D, E, and the bass up E7 |
| C 17 - 20 | the EXPRESS | organ | 16ths up A and D, the full chuff (kick, hat, snare, hat) |
| C 21 - 24 | the INCLINE and the WHISTLE | organ | 16ths up E to E6, down, the whistle held (E6 over the organ's G+ B), a snare roll, and the bass chuffs up E7 (E3 G+3 B3 D4) into A |

Under A and the express, the pedal is on the beat and the harp chord on the off-beats: the galop's oom-pah,
which is also a locomotive's beat. Under B the organ holds a chord a bar. Under the tunnel there is no chord.
The lead's rhythm changes each section: 8ths and turns, 16th circles, quarters, single rings, 16th runs.

**The timetable.** A song row is a whole number of physics sub-ticks, and so are the course's machines. A
pattern (four bars, 128 sub-ticks) is the sea wall's spike period in the prototype, and two patterns are the
level crossing's 256. The song keeps the railway's RATE. No song can hold the PHASE (the guide's note), so
nothing is written to land on a machine. If REFINE retimes those props the song does not need to change: the
tie is only a nicety.

## What was checked (all on the host, MEASURED on the tool's model)

`python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems** (with `--only` on this file
alone, the one red item is "no victory song": that comes from the one-file list, not from this song).
`python3 tools/bbmusic.py sizes`: 2,221 bytes, 51.6 s a pass, 22 patterns. Renders:
`python3 tools/bbmusic.py wav -o build/rail-song --song 21 --secs 100` (both arms, 100 s, three loops'
worth). A host script read the source timeline and both arms' event streams. It is not kept in the tree (the
stage may touch only these two files); its method is KEEP.md section 16's.

| | speaker | AdLib |
|---|---|---|
| pitch classes sounded | the seven of A major, sustained and blips alike | the seven of A major (source) |
| worst pitch, sustained notes (6 sub-ticks or more) | **+3.0 cents** (G+3, 208 Hz: the PIT divisor's whole Hz); mean 0.99 | **+1.92 cents** (E3, the F-number's rounding) over the 33 notes used, C+2 to B6 |
| the speaker's low octave | **no sustained tone below D3**: every bass note the speaker can reach (in a lead rest) is D3 or above and a note of its chord | - |
| two parts a semitone apart | - | 14 overlaps in the whole song, the longest **3 sub-ticks** (a passing 16th against an off-beat chord); none held, none over 15 |
| the loop | pass 2 equals pass 3 tone for tone (925 tones) | (the same sequencer) |
| level | rms 0.180 over 30 s, sounding 89 % (Clockwork Keep 0.200 / 91 %) | rms 0.096, peak 0.46, no clipped sample (Bounce Trial 0.087, First Roll 0.112) |
| load | **19.6 tones a second** (Bounce Trial 21.7, Castle Climb 12.3) | **93.5 register writes a second** (Bounce Trial 78.6, Castle Climb 38.6) |

**The AdLib's write load is the one figure that stands out.** 4.7 % of sub-ticks ask for more than 8
registers (Bounce Trial 1.6 %, Clockwork Keep 1.5 %). The guest writes at most 8 a frame and defers the
rest (KEEP.md section 16), and the render does not model that. The cause is the galop's backbeat. The hat and
the snare both live on the alternate drum channel (`alt`), so each hat-to-snare change and back re-patches it
(11 registers): four times a pattern, at rows 12, 14, 28 and 30. PREDICTED effect: that snare, and the
hat after it, sound a frame (18 ms) late on the AdLib. The speaker is untouched. If a listen finds the
backbeat dragging, the cure is in the song: put the kick (its own channel) on the even bars' second beat
instead of the snare, or drop the hat after each snare.

## On the speaker

`spkbass`: the lead is the tune, and the bass plays wherever the lead rests for two sub-ticks. The song uses
that on purpose in four places: the intro's departure (six bars of bass alone, A3 E3 accelerating), the run
into each close (E3 F+3 G+3 A3), the signal box (the bass's four answering beats between the bell's), and
the chuffs up E7 after the whistle. The kick's blip (D then B) and the snare's (A) are in the key. They are
kept to a bar's first beat and the even bars' second beat, and they eat the first two or three sub-ticks of the
tune note they land on (the guide's note). The steady chuff is the HAT, which the speaker does not play, so
the tune is unbroken between them.

## What to listen for

- **The whistle and the departure** (the first 4.7 s): does the bass's acceleration read as an engine
  pulling out on the speaker? It is the only place the speaker plays the bass alone for bars.
- **The turn in the motif** (`f+ e d e`): it is 16ths at 73 ms. On the speaker it must be four notes, not
  a smear; on the AdLib the organ's attack must not swallow it.
- **The off-beat harp** under the organ on the AdLib: it should bounce, not ring into the next beat (the harp
  rings past its gate, a struck patch). If it clouds, `q` cannot shorten what the patch rings. The fix would be
  the organ at `v9` for the off-beats, as the B strain's chords are.
- **The backbeat on the AdLib** (above): one frame late, by prediction.
- **The bell code** (C 9 - 12): rings and answers alternate. On the speaker they are one voice taking turns,
  which is the effect.
- **The loop seam**: the incline's last bar (bass E3 G+3 B3 D4) into the main line's E4 A4. It should
  sound like the train coming round the oval again.

## Not done

Not heard, on either arm, by anybody. Not checked against the refined course's real timings (REFINE has not
run): if the course's crossing or spikes move off 256 / 128, nothing here breaks. The section 16 pointer in
`RAIL.md` is the REFINE agent's to add, since that sheet does not exist yet.
