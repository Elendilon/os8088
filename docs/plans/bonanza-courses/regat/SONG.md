# GLACIER REGATTA's song: "Glacier Regatta" (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/regatta.bmu`, song 18 of `tools/bbmusic.py`'s manifest, named by the
course's `music regatta` (which `regat/sketch.py` writes). It replaces the placeholder (TIME'S
UP's notes under the course's name). The file's own header is the full account; this is the
summary, what was checked and what to listen for. Written from [REGAT.md](../REGAT.md) section
9's brief and section 1, and from the lessons of KEEP's, KITE's and CASTLE's songs. **Nobody has
heard it**: every number below is off `bbmusic`'s own sequencer and renders on the host.

## The idea

The course's one idea is that the wind is the engine and the ball is the sail. So the tune
LEANS: a sailor's HORNPIPE whose motif climbs the B flat chord and puts its top note an 8th
EARLY - on the short half of beat 2 - and holds it across beat 3, a sail filling in a gust; then
the gust drops and the tune lets go, down the scale to home:

```
b-8 >d8 f8 b-8^4 a8 g8 | f8 e-8 d8 c8 d4 <b-4 |        (over Bb | F7 Bb)
```

Every section ends with the hornpipe's three stamps (B flat, F, B flat) - the dance's own
cadence, not a quotation of any hornpipe tune (the College Hornpipe is the cliche this avoids).

| | |
|---|---|
| key | **B flat major**, and ONLY its seven notes: no accidental is written in any part. B is G minor as the aeolian (F natural). No other Bonanza song is in B flat (the fifteen are in G, D, C, F, A, E minor, A minor and the D/G/C modes) |
| tempo and lilt | 4/4 at 102.4 to the quarter. `groove 10 9 7 6`, `unit 16`: a 16th is a row, the rows of a beat are 10, 9, 7, 6 sub-ticks, so every beat is 32 and its two 8ths are **19 and 13** - the hornpipe's long-short swing is in the CLOCK, not written note by note. No other song swings its 8ths over four rows (Windmill Lane's 7 7 5 5 is a waltz's 16ths) |
| the course's clock | a bar is 128 sub-ticks, 2.34 s: the period of the course's gusting fans (64 steps on, 64 off). The RATE is the course's; the PHASE cannot be held by any song (KEEP.md section 16), so nothing is written to land on a gust |
| form | intro 2 bars, then A 8, B 8, C 4, D 4 for ever: **the loop is 24 bars, 3,072 sub-ticks, 56.2 s**; one pass with the intro 60.9 s (13 patterns of two bars). The route demo is 55.5 s, a first clear 50 - 90 s |
| size | **1,467 bytes** packed (the placeholder 152; Clockwork Keep 1,601, Castle Climb 1,333, Kite Hill 1,253, Treasure Vault 827). In REGAT's part as section `S`: **1,482 bytes of RAM, 857 LZ4** (MEASURED, `bbcourse --sizes` on the course as it stood mid-refine: the one part 60,235 bytes of 65,024, LZ4 16,414 of the class's 18,825) |
| instruments | only the bank's PHASE-TRUE patches (KEEP's second song and CASTLE's lesson): **organ** (the lead - a sailor's squeezebox), **glockenspiel** (the slalom's lead, the bells, and the chords' "pah"), **music box** (thin ice), **harp** (bass and the slalom's chords), **pedal** (the drones). No horn: the brief asked for "a horn for the lighthouse", but the horn carries a scoop and the chip's vibrato, which is what the owner heard as out of tune in KEEP's first song; the lighthouse is the organ over the pedal instead |

| bars | section | lead | what happens | chords |
|---|---|---|---|---|
| intro 1 - 2 | the START | glockenspiel | four BELLS - a ship's bell is struck in pairs - each pair answered from below by the pedal (B flat 3, F4); the pickup F A on the organ | Bb |
| 1 - 4 | A, the DOWNWIND REACH | organ | the lean on B flat; the lean again on E flat, a fourth up; a half close held on F. Harp bass on beats 1 and 3, the glockenspiel's chord on 2 and 4 (the hornpipe's oom-pah) | Bb F7-Bb, Eb F, Cm F |
| 5 - 8 | A | organ | the lean pushed higher, to F6; a fall of eight 8ths from C6; up G minor and the STAMPS, a beat's breath | Bb Eb, Cm F, Gm F, Bb |
| 9 - 12 | B, the BUOY SLALOM | glockenspiel | G minor. A bar in the GUST - a dotted note swaying down - then a bar in the LULL, even 8ths steering back up; a walking harp bass, harp chords a half bar each | Gm, Cm F, Bb Gm, Eb F |
| 13 - 16 | B | glockenspiel | the sway from D6; a fall of 8ths to A4; a climb up E flat; a half close on F and a beat's breath | Gm, F Bb, Eb F, F |
| 17 - 18 | C, THIN ICE | music box | an 8th and a rest, tiptoeing up G minor and E flat, over a pedal held on G; no chord, no beat | Gm, Eb/G |
| 19 - 20 | C, THE STRAIT | organ | the headwind: dotted steps up the scale, F4 to F5, against a pedal falling F, E flat, D, C; a kick every half bar | Bb/F F7/Eb Bb/D Cm |
| 21 - 24 | D, THE LIGHTHOUSE | organ | the lean in quarters to a held B flat (the lamp); a broad fall; a climb up C minor; the stamps and the pickup into A | Bb, Eb F, Cm F, Bb |

The lead's rhythm changes with each section (8ths with the held lean; dotted sways against even
8ths; an 8th and a rest; dotted steps; quarters). What is under it changes too (oom-pah; a
walking bass and half-bar chords; a pedal alone; a falling pedal and kicks; a pedal and the
chords).

## Both arms

- **The speaker** plays the lead, which is nearly unbroken (a note's 1 sub-tick gap is no rest
  to `spkbass`, which wants two); the bass sounds only in the bells' gaps, on thin ice (the
  pedal's G between the music box's 8ths: tip, creak, tip) and in the one-beat breaths that end
  A and B. Every bass note it can reach there is D3 or above and is none of the speaker's worst
  whole-Hz notes in that octave (E flat 3 +5.0 cents, F3 +3.9, C sharp 3 +5.1: the intro's F
  is F4, and thin ice holds G3 rather than moving to E flat 3). Its blips: the kick (D, falling)
  on bar lines and under the stamps, the snare (A, A, D) on the middle stamp - both in the key.
  No tom (its fall is chromatic) and no clap (it snaps on E natural). The hats are the AdLib's.
- **The AdLib** plays all four channels: organ or glockenspiel over the harp or pedal, the
  glockenspiel's chords below the tune in A and D, the harp's in B, hats on the swung 8ths.

## What was checked (MEASURED on the host; nobody has heard it)

| check | result |
|---|---|
| `bbmusic.py --selfcheck` (every song) | **0 problems**, 29 songs |
| `bbmusic.py -o build/...` (the packing) | no error, no warning |
| `bbmusic.py sizes` | 1,467 bytes, 60.9 s a pass, 13 patterns |
| `bbmusic.py wav --song 18` | both arms rendered (`build/regat-song/18-regatta-spk.wav`, `-fm.wav`, 64.9 s; pyopl is installed for `/usr/local/bin/python3.13`) |
| a semitone-class clash between the lead and the bass or the chords (the source's gates, one pass) | **none**. (The first draft had one: A4 over a B flat 3 in bar 14, 12 sub-ticks; the chord there is D F now) |
| the speaker's tones (`bbmusic.run(..., "spk")`, every tone written in one pass) | worst **+2.3 cents** (F5, the lead); the bass in the lead's rests: G3 8, B flat 3 2, F4 2, D3 1, A3 1. Sounding 95% of the pass. 26 drum blips, **none inside a held lead note** (each on a note's start) |
| the AdLib's pitch (the FM render's peak at each sustained note's fundamental, 105 notes of 25 sub-ticks or more) | worst **+1.9 cents** (the pedal's B flat 2), median 1.0 |
| loudness, a pattern at a time (FM render) | 66 - 69 dB RMS, every section, thin ice included; the speaker flat at 76 |
| the rhythm (the lead, one pass) | 26 bars, 13 different bar rhythms; 3 bars with the rhythm of the bar before; **0 of 12** two-bar phrases with the rhythm of the one before (Kite Hill's lesson) |
| the loop seam | D ends with the pickup F A (o4) that the intro ends with, into A's first B flat |

The checks were one scratch script over `bbmusic`'s parse, its sequencer and its renders; it
is not in the tree (the stage may touch only this file, the song and REGAT.md section 16).

## What to listen for

1. **The lean**: does the top note arriving early and held read as a sail filling, and the fall
   after it as letting go? Is the 19 : 13 swing a hornpipe's lilt, or does it limp?
2. **Tuning**, first: the owner hears out of tune as a fault. The organ's top (F6 in bar 5) and
   the glockenspiel's chords under the organ are the places to listen.
3. **B's glockenspiel lead** over the harp's chords and walking bass: does the tune stay on top?
4. **Thin ice on the speaker**: the music box's 8ths alternating with the pedal's G - a tiptoe,
   or a stutter?
5. **The stamps** with the kick and the snare under them: a dance's cadence on both arms?
6. **The length**: a 56 s loop against a 55 s demo and a 90 s first clear - does B or A wear
   thin on the second time round?
