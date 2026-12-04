# THUNDER FLUME: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/thunderflume.bmu`, song 28 in `tools/bbmusic.py`'s manifest, named by the course's
`music thunderflume`. It replaces the placeholder (TIME'S UP's notes under the song's name). No other file was
touched: the manifest already listed it, and the course's `.bbc` already names it.

Written from the prototype (`protos/flume.py`, `protos/flume.png`, the prototype README's row), because the
course's REFINE stage had not run and there was no section 9 brief. If the refine changes the set pieces' ORDER,
the sections below still read in that order; nothing in the song is tied to a timer's phase (KEEP.md section 16:
no song can hold one).

## The idea

The course is a log flume taken at speed: a lift up a timber tower, then one long descent on trestles over a
canyon, and its one rule is **braking is the mistake**. So the song is a **REEL**, a fiddle tune in running
8ths that never stops for breath, in **E MIXOLYDIAN** (the major scale with a flat seventh: E F# G# A B C# D),
the mode of timber-camp fiddling, whose cadence is the hoedown's D chord to E.

Its motif is **the PLUNGE**: the top note held a beat, then six 8ths falling an octave and a step, through the
flat seventh at the bottom, and the rebound up the E chord to where it fell from:

    | E5 ---  D5  B4  A4  F#4 E4  D4 | E4 F#4 G#4 B4  E5 --- C#5 B4 |
      o5 e4   d8 <b8  a8  f+8 e8  d8 | o4 e8 f+8 g+8 b8 >e4 c+8 <b8

It is the first drop (four units in four tiles) in two bars, and it comes back an octave higher at bar 5, as the
course's falls get bigger.

## The numbers

| | |
|---|---|
| key | E mixolydian, and ONLY its seven notes in every part: no D sharp anywhere, so no major seventh rubs against the flat one |
| tempo | 204.8 beats a minute, felt in two (a reel): `groove 4`, `unit 16`, a row is a 16th of 4 sub-ticks (73 ms), a bar of 4/4 a pattern of 16 rows, 64 sub-ticks, 1.17 s |
| form | intro 2 bars, then A 8, B 8, A 8, C 8, D 4 for ever: **the loop is 36 bars, 2,304 sub-ticks, 42.2 s**; one pass with the intro 44.5 s |
| instruments | lead `fiddle` (A, B, D) and `glock` (C); bass `harp`; chords `harp`; kick and hat, kick and snare |
| size | **1,483 bytes** packed (38 patterns). The placeholder was TIME'S UP's notes, about 150; so the course part grows by about 1.3 KB uncompressed when the course is compiled. Against the others: Castle Climb 1,333, Clockwork Keep 1,601, Kite Hill 1,253, Treasure Vault 827 |
| distinct from | the fifteen shipped songs (none is mixolydian; none at 204.8; none leads on the fiddle) and the new siblings named in the brief: Sugar Rush F major 164, Hollow Manor C harmonic minor, Mount Cinder A minor in 7/8, Roundhouse Junction an A major galop |

## Section by section

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the LIFT HILL | (the bass alone) | the bass climbs the scale in quarters, E3 to E4: eight steps for the lift's eight units, over the chain's hats. Played once: `loop 2` returns past it |
| 1 - 8 | A, the FLUME | fiddle | the plunge from E5 and its rebound; a climb up the A chord; a fall and a rise over D; the plunge again from E6; a turn over D and A; the close down onto E4. Bass boom on one and three, the harp's chop on two and four, kick and hat |
| 9 - 12 | B, the RAPIDS | fiddle | a shuffle (8th, two 16ths) on one note a bar - B, A, G#: the boulders - and a scale up from A4 to A5, the boost pads. The snare on two and four, the chop moved to their off-beats |
| 13 - 14 | B, the BROKEN TRESTLE | fiddle | STOP-TIME: one hit on E6 (lead, bass and kick together) and three beats of silence - the gap - then one hit on D and a 16th run up to the far side |
| 15 - 16 | B, the landing | fiddle | an arpeggio down from E6 and up the scale; D into E |
| 17 - 24 | A again | fiddle | the flume after the jump |
| 25 - 28 | C, the SLUICES | glockenspiel | four phrases that climb a chord and step back (A, E, F#m, D-E); the hat lightens and the kick is on one only |
| 29 - 30 | C, the WHIRLPOOL | glockenspiel | 16ths that circle a chord, four times round a half bar (E, D, A, E) |
| 31 | C, the WATERFALL | glockenspiel | one bar of sixteen 16ths falling two octaves, E6 to D4, with no drum and no chord |
| 32 | C, the PLUNGE POOL | glockenspiel | a low E4 with the kick, two beats of nothing, and G#5 A5 up |
| 33 - 35 | D, the LOG JAM | fiddle | three short falls, each starting a step lower (B5, A5, G#5), each followed by a beat's rest in which the bass names where the log landed (E3, A2, G#2) |
| 36 | D, the SAWMILL | fiddle | E in chops (8th, two 16ths) with the snare's 16ths in the gaps; then B4 D5, with no drum on them, up into the plunge again |

The lead's rhythm changes with each place (running 8ths; a shuffle and a scale; stop-time; 16ths circling and
falling; falls and rests; chops), and so does what is under it.

## What was checked (each on the tool's model; nobody has HEARD it)

| | speaker | AdLib |
|---|---|---|
| packing | `python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems**; `sizes` 1,483 bytes, no warning | same |
| pitch, the tune | every lead note D4 - E6 within **2.3 cents** of equal temperament (the divisor's arithmetic, `hz_n`) | every pitch the song uses (29) within **+1.9 cents** (the F-number's rounding) |
| pitch, the bass the speaker plays | MEASURED off the speaker's own tone stream (`spkbass`, where the lead is silent): E3 - E4 in the intro, then only E3, A2 and G#2 in the log jam's rests - **all within 3 cents**. The bass goes down to E2 (-8.6 cents on the speaker) only under a lead note, where the AdLib alone plays it | - |
| the drum blips | the kick's D2 then B1 (D is this key's seventh) and the snare's A: both in the key. No tom and no clap is written (the tom falls by semitones). The blip takes the first 2 sub-ticks of the note it lands on: on the speaker the kick on one and three shortens the 8th there from 8 sub-ticks to 6 | - |
| harmony | - | one scale in every part. Notes a semitone class apart on two voices at once: **none longer than 7 sub-ticks** (six passing 8ths in a pass, each two octaves apart: D5 over the A chord's C#4, A5 over the E chord's G#3) |
| register writes | - | 55 a second over three passes (Castle Climb 39, Bounce Trial 79, Summit Rush 112). Sub-ticks over the 8-register cap: 57 in three passes (Castle Climb 80, Clockwork Keep 138, Summit Rush 392). They are (a) a patch's first use - the fiddle and the harp at the start, the glockenspiel at bar 25 and back to the fiddle at bar 33 - and channel 6 turning between hat and snare, four times a loop (A to B, B to A, D's log jam to the saw, the saw to A); and (b) beat two or four, where the lead and the three-note chop strike together (9 - 10 registers: the chop's last voice follows a frame late, a strum). No hit has every voice at once: the stop-time hits leave the chord out |
| the loop | the speaker's tones the second time round equal the third's, tone for tone | - |
| level, the first pass | rms 0.182, peak 0.21, sounding 83% of the time | rms 0.101, peak 0.54, **no clipped sample** (KEEP.md's table: Bounce Trial 0.087, Windmill Lane 0.060, First Roll 0.112). Intro 0.05; A 0.10; B 0.09; C 0.12; the waterfall 0.09; D 0.10 |

The renders (`python3 tools/bbmusic.py wav -o DIR --song 28`, pyopl on `PYTHONPATH`) were made in the session's
scratchpad and are not kept: a WAV is the tool's model (the speaker a square wave through one low-pass, the AdLib
DOSBox's OPL2), not a 5150's cone or a real YM3812.

## What to listen for, and what is open

- **The fiddle carries the chip's vibrato** (7 cents at 6.1 Hz, the bank's `fiddle`). KEEP's and CASTLE's songs
  used only the patches with none (KEEP.md section 16), after the owner heard KEEP's first song as "almost out of
  tune". A fiddle without vibrato does not sound like one, and the vibrato is centred on the note, so this song
  takes it - but it is the first thing to judge. If it reads as out of tune, `voice lead organ` is the
  one-word fallback (organ is true, and the tune sits in its range); the C section's glockenspiel is true already.
- **The stop-time at bars 13 - 14** is the course's broken trestle: three beats of silence on both arms. It should
  read as a gap you sail over, not as the song stopping. If it reads as a fault, put the hat back under it.
- **Tempo**: 204.8 is faster than any song the game ships (Summit Rush and Victory are 164). Lowering it is `groove 5` (163.8), which every row keeps;
  the loop becomes 52.7 s.
- **The speaker's kick blips** shorten the 8th on one and three of every A bar by a quarter. The tune survives
  (MEASURED off the tone stream: every note of the motif sounds), but if it chops too much on the 5150, drop the
  kick on three (`drum DA = k8 h8 r8 h8 r8 h8 r8 h8`).
- **The section 16 pointer** in `docs/plans/bonanza-courses/FLUME.md` is the refine agent's to add, with the
  course's sheet; this file is what it points at.

## The commands

    python3 tools/bbmusic.py --selfcheck                       # 29 songs, 0 problems
    python3 tools/bbmusic.py sizes | grep Thunder              # 1,483 bytes, 44.5 s a pass, 38 patterns
    PYTHONPATH=<dir with pyopl> python3 tools/bbmusic.py wav -o <dir> --song 28 [--arm spk|fm] [--secs S]

Suite rows that cover a song (the lead runs them, at the end): `bonanzamusic` (`bbmusic.py --selfcheck`, the packed notes against the source; run here by hand, 0 problems) and `bonanzasound` (the guest's sound)
and the course's own rows once FLUME is in a test build.
