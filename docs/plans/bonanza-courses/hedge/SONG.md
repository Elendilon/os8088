# HEDGEHOP GARDENS: the song (`hedgehop`, song 19; written 2026-12-04, NOT YET HEARD)

`apps/bonanza/music/hedgehop.bmu`, named by the course's `music hedgehop` (the line `sketch.py` writes). It
replaces the placeholder (TIME'S UP's notes under this name). The manifest entry (`tools/bbmusic.py`'s `SONGS`,
index 19) was there already; nothing else changed. Written from the prototype's sheet
([../protos/hedge.png](../protos/hedge.png), [../protos/README.md](../protos/README.md)) and `sketch.py`'s
sections (the parterre, the knot garden and its turning sundial, the lily pond, the rose walk, the ha-ha, the
gazebo), because the course's own sheet (`../HEDGE.md`) had no section 9 brief when the song was written.

**Nobody has heard it.** Every figure below is the tool's model and its renders: the speaker a square wave
through one low-pass, the AdLib DOSBox's OPL2 through pyopl. A listen on both arms is the owner's.

## The idea

The course is a formal garden whose hedges are a LADDER OF HEIGHTS: 3/4 of a unit (any Hop), 1 (a good Hop),
1.5 (the Hop and its boost at once), and the yew nobody clears. The better the Hop, the straighter the line.

So the tune is a **minuet** (the dance of a formal garden, and the only 3/4 song in the game), and its motif
is **a hop that grows**: from the same C, up a third and back, up to the sixth, up to the octave, each in the
dotted skip (`c4 e8. c16`), then a reach for the top that falls back to the dominant: the yew.

    c4 e8. c16 e4 | c4 f8. c16 a4 | c4 g8. c16 >c4 | <b4. a8 g4 |      the hop grows, and the yew
    c4 e8. c16 e4 | c4 f8. c16 a4 | g4 >c8. <g16 >e4 | d8 c8 <b4 >c4 |   the tall hop clears it, home

The answer's tallest hop (G5 to E6, a sixth) is the 1.5-unit hedge.

| | |
|---|---|
| key | C MAJOR, and only its seven notes in every part: no accidental is written anywhere |
| metre and tempo | 3/4 at 126 to the quarter. `groove 7 6`, `unit 16`: a 16th is 7 then 6 sub-ticks, an 8th 13, a beat 26, a bar 78 (1.43 s). The 7-6 lilt makes the dotted skip lean a little long |
| pattern | `rows 24`, `measure 12`: two bars a pattern |
| form | intro 2 bars, then A 8, B 8, C 8, A' 8 for ever: **the loop is 32 bars, 2,496 sub-ticks, 45.7 s**; one pass with the intro 48.6 s |
| instruments | harp (lead A, chords, the pond's bass), glockenspiel (lead B), music box (lead C), organ (lead A'), pedal (bass). Only the five patches KEEP.md section 16 measured true |
| drums | kick and hat only (kick on the speaker D2 to B1, in the key; the hat is the chip's alone). No snare, clap or tom |
| size | **1,129 bytes** packed (17 order rows, 37 phrases). Vault 827, Castle Climb 1,333, Clockwork Keep 1,601, Kite Hill 1,253, Lodestone 1,092 |

## The sections

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the GARDEN GATE | harp | a roll up the C chord in 8ths to a held C6; the pedal's G answers in the rest (the speaker plays it) |
| 1 - 8 | A, the PARTERRE | harp | the motif and the yew, then the motif and the tall hop home. Oom-pah-pah: the pedal holds the root, the harp strikes a two-note chord on 2 and 3, a kick on 1, hats after. C F, C G, C F, C G-C |
| 9 - 16 | B, the KNOT GARDEN | glockenspiel | running 8ths that go ROUND: three steps down, back up, a hop out of the ring, one ring a bar and a step lower each bar (the turning sundial), then up the C chord. Am G, F Em, Dm G, C G; a harp triad on beat 2 |
| 17 - 24 | C, the LILY POND | music box | stepping stones: two notes and a rest of water, and in each rest the bass (harp, plucked) answers with one note. On the speaker that is one voice: stone, stone, plop. No chord, a hat alone. C F, Dm G, F C, Dm G |
| 25 - 32 | A', the GAZEBO | organ | the ladder climbed in one go: the dotted skip up the C, F, G and C chords to G6, a fall from F6 over G7, and the tall hop home, over a walking pedal |

Each section changes the lead's rhythm (quarters with the dotted skip; even 8ths; quarters and rests; the
skip in every beat) and what is under it (held root and pah-pahs; a triad a bar; the bass's answers alone; a
walking bass and pah-pahs).

**Distinct from its siblings.** The game's songs are in 4/4, 6/8 (Kite Hill) and 7/8 (Cinder); this is the
one 3/4. No other song is in plain C major (Treasure Vault is C lydian, G major's notes). The new courses'
songs already written: Sugar Rush F major 164, Hollow Manor C harmonic minor, Cinder A minor 7/8, Roundhouse
A major galop, Dragon's Spine B aeolian, Regatta B flat hornpipe, Sunken Temple E minor 117.

**Timers.** A bar is 78 sub-ticks, a pattern 156. The song keeps no machine's phase (KEEP.md section 16: no
song can); nothing in it is written to land on the knot garden's turning sundial or the rose walk's thorns.

## What was checked (host only; MEASURED on the tool's model)

| check | result |
|---|---|
| `python3 tools/bbmusic.py --selfcheck` | 29 songs, 35 effects, 0 problems |
| `python3 tools/bbmusic.py -o DIR` (the packing) | no error, no warning; `bzsnd.inc`: song 19, 1,129 bytes, 48.6 s a pass |
| pitch classes sounded, both arms | the seven of C major |
| the speaker's pitch, every tone it sends | worst **+2.5 cents** (C4, a bass answer); the lead's worst -1.0 (D5). The kick's blips (B1 +7.4, D2 -9.8) are the bank's |
| the speaker's bass (`spkbass`, only in lead rests) | D3, G3, A3, C4 only: all C3 or above |
| the AdLib's pitch (F-number rounding, C2 to G6 in this key) | worst 1.9 cents |
| voices a semitone class apart at once (lead, bass, chord) | 2 places in the pass, each 12 sub-ticks: a passing 8th of the glockenspiel against the harp's triad (B over C, C over B). Clockwork Keep has 11, the longest 15 |
| **the AdLib write rate** (BZS_FMCAP: 8 registers a frame; the render does not model it, so it was counted off the tool's `Chip`) | **no frame of the music asks more than 8 registers**, except the 13 frames a pass where an instrument changes (an 11-register patch, which the guest writes a cap's worth at a time, the note a frame or two late, as in every song that changes instrument). 24.6 registers a second (Clockwork Keep 32, Treasure Vault 32, Windmill Lane 37). Two things got it there: every kick is an 8th (so its key-off is not on the next beat), and no hat falls where a walking bass note and a two-note chord already start |
| the loop | envelope correlation pass 2 to pass 3: speaker 0.9998, AdLib 0.9999 over 45.7 s |
| level, 30 s from the end of the intro | speaker rms 0.193, sounding 94%, peak 0.21 (Treasure Vault 0.188, 94%); AdLib rms 0.077, peak 0.31, no clipped sample (Treasure Vault 0.085, peak 0.39). By section on the AdLib: A 0.071, B 0.081, C 0.081, A' 0.066 |
| the course compiled with it | see the end of this file |

## What to listen for (the owner's)

- Does the dotted skip read as a HOP at this lilt (`groove 7 6`), or does it want a harder one (`7 5`, Little
  Hop's, would make it a jig)?
- The yew: bar 4 of A should sound like a reach that falls short (B, A, G on the dominant), and bar 8 like
  the tall hop made (G up to E6, home on C).
- The knot garden's rings on the glockenspiel: round, not busy. If busy, the triad could move to beat 1.
- The pond on the SPEAKER: stone, stone, and the bass's plop in each rest. The plop is a plucked harp on
  the AdLib and the same square wave on the speaker.
- The kick's speaker blip eats the first two or three sub-ticks of each downbeat's lead note (the guide's
  note); in the pond there is no kick, on purpose.
- On the AdLib the organ in A' is the one additive patch in the lead; it may want `v` lower if it sits above
  the harp's pah-pahs (a `v` moves one operator of two, README's note).

## Commands

    python3 tools/bbmusic.py --selfcheck
    python3 tools/bbmusic.py -o build/snd                              # the packing
    python3 tools/bbmusic.py sizes | grep BZM19
    /usr/local/bin/python3.13 tools/bbmusic.py wav -o DIR --song 19 --secs 100   # both arms (numpy, pyopl)

## The course compiled with it

`python3 tools/bbcourse.py -o DIR hedge.bbc` on a copy of the refine stage's `apps/bonanza/courses/hedge.bbc`
as it stood at 2026-12-04 (the course was still being refined, so these are that draft's figures, not the
course's final ones): compiled, no error; the part **56,145 bytes, LZ4 15,486** against the 90 s class's
18,825, the song inside it as its section `S`. The route demo there was 49.2 s, so one pass of the song (48.6 s)
covers the demo and the loop comes back to the parterre as the cup is reached.

*(The art step, 2026-12-04: the course as it stands, its art in, compiles with the song to ONE part of
**56,033** bytes (the refine's final course without art: 55,729), LZ4 **15,739** (15,459), the song's
section `S` 1,138 bytes. The binding figure is the 8-byte identity form with the song, **64,537** of
65,024: HEDGE.md section 10.)*
