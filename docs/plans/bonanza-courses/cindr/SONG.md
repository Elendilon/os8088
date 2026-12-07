# MOUNT CINDER: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/cinder.bmu`, song 22 of `tools/bbmusic.py`'s manifest, "Mount Cinder". The course
will name it with `music cinder` (the refine stage's `sketch.py` writes that line). The file's own header is
the full account; this is the summary, what was checked and what to listen for.

The course's REFINE stage had not run when this was written, so there was no sheet section 9 to work from.
The brief was the prototype: [../protos/README.md](../protos/README.md) row 8 and the sheet
[../protos/cindr.png](../protos/cindr.png) (beats 1 - 10). If refinement moves a set piece, the song does
not need to follow it beat for beat: nothing in it is timed to the course.

## The idea

A HARD climb up a volcano with three balls: the beach and the boulders under the cliff, the geyser field,
the lava flow only steel can walk, the thermals only glass can ride, the cracked ledge, the naked rim in a
gusting wind, the crown, and the throat that throws the ball out of the mountain's flank, over the sea, onto
an islet of sand.

So the song is in **SEVEN**: seven 8ths a bar grouped 2 + 2 + 3. It is the only song of the game in seven
(the shipped fifteen are in two, three or four; of the thirteen siblings, the two written so far, Sugar Rush
and Hollow Manor, are not either). The ground under a volcano does not keep an even step: the long third
group is a hitch in every bar - the lava's bubble - and after a few bars the foot expects it. A HARD course
gets the restless meter; the tune itself stays plain enough to hum.

**The motif climbs and slips back**, in the 2 + 2 + 3:

    e4 a4 b8 >c8 <b8 | a4 g4 e4.        (over A minor)

up a fourth, a turn at the top, and down again to where it started - a ball that does not make the step
first time. Its second statement gets further (up to D, then E5) before it falls. In the eruption the same
motif comes back an octave up on the trumpet.

## The numbers

| | |
|---|---|
| key | A minor (aeolian), and only its seven notes, but for one chord: the E MAJOR under C's last bar (its G sharp is in the chord channel alone, which the speaker never plays) |
| meter and tempo | 7/8, grouped 2 + 2 + 3. `groove 6`, `unit 16`, `rows 14`, `measure 14`: a 16th is a row of 6 sub-ticks (110 ms), an 8th 12, a bar 84 sub-ticks, **1.54 s** (39 bars a minute, 273 eighths a minute); a pattern is one bar |
| form | intro 2 bars, A 8, B 8, C 8, D 8; `loop 0`, so the loop is the WHOLE song, the intro included: **34 bars, 2,856 sub-ticks, 52.3 s** a pass - one pass for the autopilot's 30 - 40 s, about one and a half for a first clear of 50 - 60 s |
| size | **1,355 bytes** packed (`bbmusic sizes`; 34 order rows, 69 phrases). Beside its peers: Castle Climb 1,333, Kite Hill 1,253, Lodestone Gorge 1,092, Clockwork Keep 1,601, Treasure Vault 827. The course part carries it as its section `S` (SPEC.md 142.50.3) |
| instruments | lead: music box (A), glockenspiel (B), harp (C), trumpet (D). Bass: harp, the pedal in B's lava and in C. Chords: harp (A), organ (B, D), strings (C). Drums: kick, snare, hat, both toms |

| bars | section | lead | what happens |
|---|---|---|---|
| 1 - 2 | intro, the RUMBLE | (none: the bass is the speaker's) | the harp bass alone: A3, A3, an octave DROP to A2, then G3 E3 G3, over toms on the three groups (A2, A2, E3) |
| 3 - 10 | A, the CLIMB (beach, cliff, geysers) | music box | the motif and its answer over Am Am F C, F Dm Em Am. The bass is the rumble's figure on each root; the harp strikes the chord on the 2nd and 3rd groups, never the first, which is the kick's. The E over the F chord (a major seventh, never a minor ninth) is the heat shimmer |
| 11 - 14 | B, the LAVA | glockenspiel | three heavy HOPS a bar - steel's slow walk, rubber's stepping stones (E A C / B G E / F A D / C A E) - over a pedal bass in 3 + 2 + 2 against the tune's 2 + 2 + 3: the ground and the ball disagree. Organ held, kicks with the bass |
| 15 - 18 | B, the THERMALS | glockenspiel | 16th arpeggios rising two octaves to a held note - glass carried up the wall by the vent - Am, F, C, and Em ending on a held E6: the ledge |
| 19 - 26 | C, the RIM | harp | the wind: no drum but a hat (the chip's alone), a strings pad swelling under each bar (the gust), and three notes a bar whose last is cut short; in the gap the bass sounds one high note of the chord (on the speaker too): the lull you go in. The last bar is E major under E B E: the throat |
| 27 - 34 | D, the ERUPTION | trumpet | the motif an octave up over the organ, the toms and the snare; a 16th scale from E4 up to A5 with no drum under it (the launch), the A5 held for most of the last bar (the flight over the sea), and two soft bass notes in its release, E3 and A3 (the sand: it lands dead), which run straight into the rumble |

## Why it is this course's, and not a sibling's

- The meter is the course: HARD, uneven ground, a hitch you learn.
- Each section is a ball and a place: the music box climbs (rubber), the glockenspiel hops then rises
  (steel's walk, glass's thermals), the harp waits for the lull (the rim's gusting wind), the trumpet
  erupts. The three-ball idea is in the arrangement, not only in the tune.
- The obvious volcano cliche - Phrygian or harmonic-minor "danger" scales, tribal tom grooves - is avoided:
  it is plain A minor with one major chord at the throat, and the toms are a colour on four bars of
  eight. Dragon's Spine and the Sunken Temple are likelier homes for an exotic scale.
- Against the shipped songs: Castle Climb is D aeolian in four on the organ; Lodestone Gorge G dorian in a
  heavy four on the horn; Summit Rush a trumpet in four. Nothing else is in seven.

## In tune (MEASURED on the tool's model; nobody has heard it)

KEEP.md section 16 measured the bank: harp, organ, pedal, glockenspiel and music box hold their pitch to
under half a cent; the LUTE reads 17 - 28 cents flat in its attack and the PLUCK BASS and held BASS 22 - 34
cents flat in their low octave. The first draft of this song had the lute as A's lead and the pluck bass
under everything; both are gone. What remains with a wobble is the chip's own 7-cent vibrato (a wobble
about the true pitch, not a detune) on two patches: the trumpet of D (as Summit Rush's, which the owner has
heard) and the strings pad of C.

| check | result |
|---|---|
| `bbmusic --selfcheck` | 29 songs, 35 effects, **0 problems** (the packed notes are the source's, both arms' output well formed) |
| `bbmusic -o build/bonanza-art` | packs with no error or warning; `BZM22.BIN` 1,355 bytes |
| the speaker, worst sustained note (6 sub-ticks or more) against equal temperament | **+2.5 cents** (C4, a bass note in C's gap); the lead's worst +2.0. The bass notes the speaker plays are A2 (exactly 110 Hz), E3, G3, A3, C4, D4, E4 - none of the bottom octave's -8 to -11 cent notes |
| the AdLib's F-numbers, every note the song keys (C2 - A6, 35 notes) | worst **1.9 cents** |
| the speaker's share of a pass (2,856 sub-ticks) | lead 2,265, bass 268 (the intro and the gaps), drum blips 152; never silent more than 2 sub-ticks (the articulation gaps) |
| lead keys a pass | 140; 92 sound at their sub-tick, 48 start under a drum's 2 - 3 sub-tick blip (Lodestone Gorge: 81 of 161). The launch's 16th run has no drum on it |
| the loop | the speaker's tones of pass 2 are pass 1's exactly; the AdLib's register writes of pass 3 are pass 2's exactly (pass 1 differs only by the first patch loads). Nothing is held across the loop point: the last sub-tick is silent and the first is the tom |
| harmony | semitone clashes between voices held longer than 15 sub-ticks: 5, all the intended E over an F chord (a major seventh, the E above); none a minor ninth. A draft had C over a G chord's B and B over an A minor chord's C in C; the tune was changed there |
| loudness, renders (`bbmusic wav`, 56.3 s) | speaker RMS -14.4 dB, peak 0.21; AdLib RMS -18.2 dB, peak 0.58, nothing clipped |
| the lead over the band, AdLib, section by section (each channel rendered alone, RMS) | A: lead -19.2 dB against bass -26.7, chords -29.5, drums -33.1. Lava -21.4 / -29.0 / -26.6 / -29.8. Thermals -18.9 / -27.1 / -26.6 / -34.3. Rim -24.7 / -29.1 / -32.5 / -43.1. Eruption -16.3 / -26.8 / -26.6 / -28.1. The lead is the loudest channel in every section (the lute was 8.5 dB UNDER the band in A, which is the other reason it went) |
| register writes | 2,390 a pass; four sub-ticks a pass carry a big batch (69 - 71 writes), the section changes, where every voice is re-patched at once. Castle Climb's biggest is 46 and Treasure Vault's 57: the frame cost of those four sub-ticks on the XT is NOT measured |

The FM render needs pyopl, which this box did not have: it was installed into a scratch directory
(`pip install --target`) and put on `PYTHONPATH` for the render only. The renders are
`build/cinder-wav/22-cinder-spk.wav` and `22-cinder-fm.wav` in the course's worktree
(`python3 tools/bbmusic.py wav -o DIR --song 22`), not committed.

## What to listen for

1. **Does the seven feel like a hitch or a stumble?** The long group is the third. If it reads as a
   mistake rather than a step, the cure is the drums: put the snare on the third group's second 8th too.
2. **The music box as the climbing lead.** It is the loudest of the true patches; it is also the night's
   instrument in Moonlit Green and Treasure Vault. If it sounds too gentle for a volcano, the glockenspiel
   can take A as well (B would then want the harp).
3. **The rim's gaps.** Each bar of C stops its third note early and the bass's one high note fills the hole
   on both arms. It should sound like a breath held, not like a wrong note.
4. **The trumpet's vibrato and the strings'**: the only two non-true patches. If either reads as out of
   tune, the organ can take D's lead and the organ C's pad (both true), at the cost of a quieter eruption.
5. **The speaker in A and D**: a kick or snare blip at the head of 48 of 140 tune notes. If the tune reads as
   choppy there, move the snare off the 2nd group.
6. **The section changes**: four sub-ticks a pass re-patch every voice at once (69 - 71 register writes).
   Listen at bars 11, 19 and 27 (and the loop) for a late or smeared downbeat on the XT; MartyPC's
   `bonanzasound` row and a frame-cost probe are the ones to ask.

## What was not done

- Nobody has HEARD it, on either arm.
- No emulator was run (the brief): the song in the guest - `bonanzasound`, and the course's own rows once
  the course exists - is the lead's final pass.
- The course has not been refined yet, so the song was not compiled into the course part and its part size
  with the song is not known; the course's `.bbc` (which will say `music cinder`) is the refine stage's.
- The pointer in the course sheet's section 16 (`docs/plans/bonanza-courses/CINDR.md`) is left to the
  refine stage, which writes that sheet.

## Suite rows that cover it

`bonanzamusic` is `bbmusic --selfcheck` (every song in the manifest, this one included): run here by
hand as the host check it is, 0 problems. `bonanzasound` (BONANZA's sound held to `bbmusic.Seq` on
MartyPC) is the emulator's; once MOUNT CINDER is a course on the test pathway, its course rows
(`bonanzacourse`, `bonanzapath`, `bonanzaexit`: KEEP.md section 10's list) carry the song in its part.
No emulator row was run here.
