# Broadside Bay: the song (`apps/bonanza/music/broadside.bmu`, song 15) - NOT YET HEARD

`music broadside`, named by `apps/bonanza/courses/bay.bbc`. It replaces the placeholder
(TIME'S UP's notes under the course's name). Written 2026-12-04 from BAY.md sections 1 and 9
(the refine agent's brief: *"a harbour at night; a hornpipe at the capstan, sly and
cheerful ... a bass that rocks like a hull at anchor ... a tune that climbs the rigging"*).
**Nobody has heard it.** Every figure below was taken on the tool's model and its renders
(`tools/bbmusic.py`'s Seq, its speaker render, and pyopl, DOSBox's OPL2), not on a 5150's
cone or a real YM3812.

## The piece

| | |
|---|---|
| key | **G mixolydian**: G A B C D E F, C major's notes with G for the tonic. The flat seventh (F natural) is the colour, and the cadence is the shanty's, F to G. No accidental is written in any part |
| tempo and metre | a **hornpipe in 4/4 at 102.4 BPM**, the dance's dotted long-short (`8.` `16`, 3 : 1). `groove 8`, `unit 16`: a 16th is a row of 8 sub-ticks, a beat 32, a bar 128, a pattern one bar (2.34 s) |
| form | intro 2 bars, then A 8, B 8, C 4, A' 4 for ever: **the loop is 24 bars, 3,072 sub-ticks, 56.2 s**; one pass with the intro **60.9 s** (`loop 2`) |
| instruments | lead **fiddle** (A, A'), glockenspiel (B), harp (C); bass harp, the organ's pedal in C; chords harp, the glockenspiel's bell in the intro, the music box's bubbles in C; kick, snare and hat |
| size | **1,518 bytes** packed (26 patterns), against Clockwork Keep's 1,601, Castle Climb's 1,333, Kite Hill's 1,253, Treasure Vault's 827. The placeholder was about 150, so the course part grows by about 1.37 KB (section *Fit* below) |

**Why these choices.** The prototypes' songs already taken: Sugar Rush F major at 164, Hollow
Manor C harmonic minor, Mount Cinder A minor in 7/8, Roundhouse an A major galop, Dragon's
Spine B aeolian at 102; and the game's own fifteen (G, F, C, A and D major, A and E minor, D
and G dorian, D aeolian, C lydian; Kite Hill the one 6/8). Nothing is mixolydian, and no song
in the game uses the **fiddle**, which is the hornpipe's own instrument. The obvious pirate
cliches were left alone on purpose: no Drunken Sailor (dorian), no 6/8 jig (Kite Hill's
metre), no minor-key "yo-ho". The sly part is the F natural: every climb comes down the far
side through it.

**The motif: the climb up the rigging.** Up the G chord to the masthead and down the other
side through the flat seventh, in the hornpipe's dotted rhythm:

    g8. b16 >d8. g16  f8. e16 d8. c16 |      (G | Dm)

It is the first bar of A, of C (an octave down: the seabed) and of A' (an octave up: the
crow's nest), so the course's one tune is heard at three heights.

| bars | section | lead | what happens, and what of the course it is |
|---|---|---|---|
| intro 1 - 2 | the HULL AT ANCHOR | (bass alone, then the fiddle's run-up D E F) | the bass rocks G3, D3; the ship's bell strikes two bells (two glockenspiel G5s) each bar. The speaker plays the rocking |
| 1 - 8 | A, the HORNPIPE | fiddle | the climb and a turn down onto A (G \| Dm, G \| F); the climb again, higher (to A5); open on a held F over a rootless G7 (B D F); the climb; a run up from A (Am \| C); the shanty cadence F to G. The harp's chords on every off-beat (oom-chk), kick on 1 and 3, snare on 4 |
| 9 - 12 | B, the CANNON | glockenspiel | the boom on beat 1 (kick, the bass, a bare fifth) and a beat of nothing; a run of 16ths up over an octave and over the top (the flight); then a landing that stops DEAD (a single note and a beat's rest: the cargo net's sand) and the ball rolling on. Twice, the second a tone lower (F) |
| 13 - 16 | B, the PLANK and the SPRING | glockenspiel | the gust: three beats of a 16th shake (E-D) over the hat's rattle; the calm: a held D and a pickup; again on A minor (C-B); then the spring, an octave leap G4 to G5 held still (dead on the beach's sand), and three notes down |
| 17 - 20 | C, the SEABED | harp, an octave down | the A tune muffled and low over the organ's soft pedal, no drums, no chords; the music box drops a bubble each half bar. Where a cannonball sinks, and where the chest's run ends (BAY.md section 9 asked for a muffled cadence: this is it, in the loop) |
| 21 - 24 | A', the CROW'S NEST | fiddle, an octave up | the climb from G5, the run up to E6, and the A tune's cadence F to G back down at the A octave, into the loop |

The lead's texture changes with each section (dotted 8ths; runs and dead stops; a shake and a
held note; the same tune low and plucked; the same tune high), and so does what is under it
(rocking bass and off-beat chords; a boom and silence; rocking with two-note chords; a held
pedal and bubbles).

**The clock.** The plank's blower runs on 256 game steps, a step is a sub-tick, and a bar is
128: **two bars are one gust and one calm**, so the song keeps the plank's RATE (BAY.md
section 9: 96 on, 160 off, 4.69 s). B's plank bars are written as gust-then-calm on that
period. Their PHASE is not tied (no song's can be: KEEP.md section 16), so the music's gust
and the blower's will drift past each other; nothing in the tune is written to land on it.

## What was checked (MEASURED on the tool's model)

`python3 tools/bbmusic.py -o build/bz-song` packs it with no error or warning;
`python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems**.

| | speaker | AdLib |
|---|---|---|
| pitch against equal temperament | **lead worst +2.5 cents** (185 tones a pass); **bass worst +3.9** (F3, the second cannon's boom; 11 tones). The bass notes the speaker ever plays: D3, F3, G3 only (it never reaches the bottom octave) | sustained notes (14 sub-ticks or more) by spectral peak on each voice's own render: **fiddle 50 notes, mean +0.1 cents, worst -2.2** (its vibrato averages out over a note); glockenspiel worst -1.2; harp lead worst +2.0; harp bass 80 notes, worst +2.1; pedal worst -1.2; music box worst +2.1 |
| what the fold puts side by side | 9 lead-to-bass seams a pass: 6 the same note or its octave, 2 a fifth, 1 a fourth; none a second | - |
| notes at once | one voice | **no two voices a semitone class apart for more than 4 sub-ticks**, anywhere in the pass |
| pitch classes | the seven of G mixolydian | the seven of G mixolydian |
| the loop | the second time round equals the third, tone for tone (476 tones) | - |
| level | rms 0.191 over 30 s, sounding 93% of the time (Keep's 0.200 and 91%) | rms 0.085, peak 0.46, no clipped sample (Clockwork Keep 0.080 / 0.41, Castle Climb 0.088 / 0.49, rendered the same way). By bar: the intro 0.055 - 0.063, A 0.086 - 0.091, B 0.082 - 0.107 (the gusts the loudest), C 0.070 - 0.075, A' 0.087 - 0.091 |
| load | 3.2 tones a second | **32.4 register writes a second** (Clockwork Keep 32, Windmill Lane 37) |

**The AdLib's write rate** (the guest writes at most 8 registers a frame, 142.20.4; the tool's
render does not model the cap, so this was counted off `bbmusic.run(..., "fm")` a sub-tick at
a time). The song was written to it:

- the harp's off-beat chords fall on rows 2, 6, 10 and 14, where no lead note (the dotted
  pairs start on 0, 3, 4, 7, ...), no bass note and no kick starts: a chord is 6 registers, a
  downbeat (lead, bass, kick) 6;
- the plank's chords are two notes, not three (its 16ths and hats are on every row); the
  cannon's boom is a bare fifth at the same volume as the chords (a new `v` costs a TL write a
  voice);
- **the first draft re-patched the drum channel every bar**: the hat and the snare are both
  `alt` instruments and share AdLib channel 6, so a hat on beat 2 and a snare on beat 4 cost
  11 registers each, 19 in a sub-tick, twice a bar through A. Now the gust rattles on the hat
  alone and everything else uses the snare (and the kick, on channel 5).

What remains over 8 is **a patch, once a section**: 12 sub-ticks in the 60.9 s pass, 163
registers in all, every one a voice's first note on a new instrument (11 registers): the
song's start (28), the bell (17), the fiddle's run-up (17), A's first harp chord (41: three
chord voices from the glockenspiel and silence), the snare's first hit (18), the glockenspiel
(14), the hats (17), C's harp, pedal and music box (29, 16), A''s fiddle and harp (27, 17) and
the snare again (18). On the guest each spills into the next frame or few, so that one note
sounds up to 73 ms late; KEEP.md section 16 says the same of every song that changes
instrument.

## Fit in the course part

A course's song is a section of its part (SPEC.md 142.50.3). MEASURED with this song
(`python3 tools/bbcourse.py --sizes apps/bonanza/courses/bay.bbc`): section `S`, the course's
song, is **1,529 bytes stored, an LZ4 share of 1,002** (LZB 843). *(Corrected 2026-12-04 by the
art step: the figures this section first quoted - a part of 53,992, an identity form of 61,995,
LZ4 15,711 before the song and 55,358 / 16,592 with it - were measured on a draft before the
refine's last change, the beach's sand on its landing rows.)* The course as the refine left it,
with this song: the part **55,134 bytes of 65,024**, its 8-byte identity form (taken without
the song, and the size that binds) **61,771**, and **LZ4 16,484** against the 90 s class's
18,825. With the art step's pieces ([ART.md](ART.md)): the part **56,894**, the identity form
**63,555** and **LZ4 17,758** (BAY.md section 10).

## What to listen for

- **The fiddle.** It is the one patch in this song with the chip's vibrato (KEEP.md section
  16 lists it among the ones its second song avoided after the owner heard the first as
  *"almost out of tune"*). Measured, it is centred: a note's mean pitch is within 2.2 cents.
  If it still reads as wavering on the real chip, the one-line fix is `voice lead organ` (the
  street organ, phase-true), and the song needs nothing else.
- **The cannon's stop.** A beat of nothing after the boom, and after the landing note. On the
  AdLib the harp and glockenspiel ring past their gates, so the silence is the speaker's
  alone; it should still read as a stop.
- **The gust.** Three beats of E-D shaking over the hat; the hat is the AdLib's alone (it has
  no speaker blip), so on the speaker the gust is the shake and nothing under it.
- **The seabed.** The muffled harp an octave down with the bubbles high above it should read
  as underwater, not as the song stopping.
- **The kick's blip on the speaker** eats the first 2 - 3 sub-ticks of the lead note it lands
  with (beats 1 and 3 in A): those notes are dotted 8ths, 24 sub-ticks, so it should be a
  thump at the start, not a lost note. No drum is under a run's first 16th except the gust's
  own kick, whose shake is the same two notes throughout.

## How to make the renders again

    python3 tools/bbmusic.py -o build/bz-song               # pack: BZM15.BIN
    python3 tools/bbmusic.py --selfcheck
    python3 tools/bbmusic.py sizes                          # BZM15.BIN 1518 bytes, 60.9 s a pass
    PYTHONPATH=<pyopl> python3 tools/bbmusic.py wav -o DIR --song 15   # 15-broadside-spk.wav, -fm.wav

The write-rate count, the speaker's pitches and seams, the clash scan and the per-voice pitch
fit were throwaway scripts over `bbmusic.run`, `bbmusic.Seq` and `bbmusic.Chip` (the last
with `Chip.ORDER` narrowed to one voice, rendered through pyopl, a Hann window and a
zero-padded FFT peak per note); they are not kept in the tree.
