# Sugar Rush: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/sugarrush.bmu`, song 20 in `tools/bbmusic.py`'s manifest, named by the course's
`music sugarrush`. It replaces the placeholder (TIME'S UP's notes under the course's name). It was written
before the course's REFINE stage, so there was no sheet section 9 to follow: the brief was the prototype,
`protos/candy.py`, its sheet `protos/candy.png` and the prototype README's line (*a flow course: gumdrop humps,
jelly trampolines, a liquorice chute, lollipop bumpers*). If refinement moves or cuts a set piece, the
section names below are the prototype's.

## The idea

The ball is a GUMBALL and every sweet passes it on with its speed. So the tune never stops moving, and its
motif is the gumball BOUNCING: a note, a quick drop and straight back up, a catch of breath while the ball is
in the air, up again, and a roll down the chord.

    c8 <a16 >c16 r16 <a16 >c8 | d8 c8 <a8 f8          (glockenspiel, over F)

The 16th rest is the ball in the air; on the speaker the bass fills it (`spkbass`), so even the one-voice arm
bounces. The motif returns three ways: in A on F, C, G minor and D minor; in D as the cake's three tiers
(B flat, C, D minor), each a step higher, ending on the bars' held top note; and as the cherry, the bounce on
F with the top F held.

## The numbers

| | |
|---|---|
| key | F major, and ONLY its seven notes in every part: no accidental is written anywhere |
| tempo | 164 BPM straight: `groove 5`, `unit 16`, a 16th one row of 5 sub-ticks (92 ms), a bar of 4/4 a pattern (80 sub-ticks, 1.46 s) |
| form | intro 1 bar, then A 8, B 8, C 8, D 8 for ever: **the loop is 32 bars, 2,560 sub-ticks, 46.9 s**; one pass with the intro **48.3 s** (`bbmusic sizes`) |
| size | **1,771 bytes**, 33 patterns. The largest song so far: Clockwork Keep 1,601, Castle Climb 1,333, Treasure Vault 827. It is all unique lead material (32 different bars); the course part carries it as section S (in the part it costs **1,792** bytes, the figure CANDY.md's binding size adds: 60,979 at the refine, 61,939 with the art) |
| voices | lead glockenspiel (A, the lollipops, D), music box (the jellies), organ (C); bass harp (bouncing octaves), pedal (C); chord music box (pops on two and four), organ (held, C and D); drums kick, hat, clap, snare |

Every patch is one of the five KEEP.md section 16 measured TRUE on the tool's OPL2 (glockenspiel, music box,
harp, organ, pedal). No pluckbass, bass, lute or stab (flat as they decay), nothing with the chip's vibrato,
no scoop, no arpeggio macro. The obvious candy-shop cliches were avoided on purpose: no celesta "sugar plum"
pastiche, no circus calliope or oom-pah (that is THE BIG TOP's ground), no chip-arpeggio sparkle.

## Section by section

| bars | section | lead | what happens |
|---|---|---|---|
| intro | the GUMBALL MACHINE | glockenspiel | four hat clicks (the handle turns), then six notes falling down the F chord from C6 onto C4: the drop onto the tray. The harp's F, C under the clicks is what the speaker plays |
| 1 - 8 | A, the SPIRAL and the GUMDROPS | glockenspiel | the bounce on F, C, Gm, C (an 8th pickup into each answer), on Dm and Bb, a run over C, and a close on F with an octave pop. Harp in bouncing 8th octaves; music-box chords on two and four; kick, hat, clap |
| 9 - 12 | B, the JELLIES | music box | three trampolines rising: a low note, a leap of a tenth, a hang, a slip back (Bb, C, Dm, each top a step higher); then a fall down the scale onto the sugared landing (a held C). The bass holds the root and bounces to its octave |
| 13 - 16 | B, the LOLLIPOP FOREST | glockenspiel | pinball without flippers: 16ths with rests between them ricocheting across the chord, a fall to the drain (Dm into F), a half close on C. 16th hats |
| 17 - 20 | C, the LIQUORICE WHIP | organ | the course's one slow breath: long notes swinging up and down the S (Dm, Bb, Gm, C) over the pedal and a held organ chord; half-time drums |
| 21 - 24 | C, the CHOCOLATE RIVER | organ | floating; two marshmallow hops (G up to D, A up to E, each with a gap); four 8ths climbing into the canes |
| 25 - 28 | D, the CANDY CANES | glockenspiel | stripes: two notes alternating in 16ths, a chord higher every half bar (F, C, Dm); then the lip and the jump, G C E G up to a held C7, under a snare fill |
| 29 - 32 | D, the CAKE and the CHERRY | glockenspiel | the bounce three times, a tier higher each time (Bb, C, Dm), the top note of each held; the cherry: the bounce on F with F6 held, a snare fill, and round to A |

The lead's rhythm changes with each section (the bounce's 8th-16th-rest; leaps and hangs; ricochets; long
notes; 16th stripes) and so does what is under it (bouncing harp and pops; held root and octave; driving 16th
hats; pedal and a held organ chord, half time; organ and the bouncing harp together).

## What was checked (on the host; MEASURED on the tool's model, not heard)

- `python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems** (the packed notes equal the
  source's). `python3 tools/bbmusic.py -o <scratch>` packs every part with no error or warning.
- **Harmony** (a script over `bbmusic.source_notes`, the first pass and the loop's first bar again): **no two
  pitched voices a semitone class apart at any sub-tick**. The draft had two (an E passing over D minor in
  B's third jelly - the chord there is now a bare fifth D A D - and the lead's A against a C7 chord's B flat
  in bar 7, now a plain C chord); both were moved. The only semitone contacts left are the clap's speaker
  pitch (E3) against an F, a drum, not a note.
- **The speaker arm** (`bbmusic.run(..., "spk")`, the guest's sequencer, an intro and three loops, 7,760
  sub-ticks): 1,569 tones, sounding 89% of the time, 11.0 tones a second (Windmill Lane 8.2, Bounce Trial
  21.6). Sustained tones (14 sub-ticks or more): 77, **worst +3.8 cents** (F3, the harp's bass in a lead
  rest); every tone of 6 sub-ticks or more: 477, worst +3.8, mean 0.79. The lowest note it plays is C3 (every
  bass note is written C3 or above). Pitch classes sounded: exactly F major's seven. **The loop: the second
  pass equals the third, tone for tone (769).**
- **The renders** (`bbmusic wav --song 20 --secs 100`, both arms; DOSBox's OPL2 through `pyopl`, installed in
  this container for it): the speaker rms 0.195, peak 0.22 (Castle Climb 0.191); the AdLib rms **0.114**, peak
  0.55, no clipped sample (Castle Climb 0.088, First Roll 0.112): A 0.118, B 0.124, C 0.084 (the slow
  section, by design), D 0.108. The AdLib's loop: envelope correlation **0.9995** between the first and second
  time round over 40 s. The bass, chord and drum volumes were each taken down one step after the first render
  read 0.119.
- Drum blips on the speaker: the kick's D, the snare's A and the clap's E are all in F major; no tom is
  written. A kick lands on A's first note in every bar, so the speaker's bounce loses its first two or three
  sub-ticks of the bar's first 8th there (the guide's note); the bounce figure itself (the 16ths) is clear of
  kicks.

## What to listen for (nobody has HEARD it)

Every figure above is the tool's model: a square wave through one low-pass for the speaker, DOSBox's OPL2
for the AdLib; not a 5150's cone or a real YM3812. On real hardware, both arms:

- the bounce: does the 16th rest read as the ball in the air, or as a stumble? On the speaker the harp's
  note fills it; if that blurs the figure, the bass under that row could rest instead.
- the tempo: 164 BPM is quick on purpose (a sugar rush). If it tires over a 50 - 60 s first clear, `groove 6`
  (136.5 BPM) is a one-word change and the loop becomes 56.3 s.
- C, the whip and the river, is the one quiet stretch (rms 0.084 against 0.11 - 0.12): it should feel like
  a breath, not a drop-out.
- the organ's additive patch: `v` moves only one operator, so its level in C was not tunable finely.
- the AdLib writes at most 8 registers a frame, which the render does not model: a section's first note
  after a change of instrument (A to B's music box, B to the glockenspiel, C's organ) may follow its patch by
  a frame or two, as in every song that changes instrument.

## The clock

A row is 5 sub-ticks and a bar 80. The prototype's timed props (the cake's candle wave) were never measured,
so nothing here is written to land on a machine's beat; a song's PHASE cannot be held against a timer by any
song (KEEP.md section 16). If refinement settles a timer on a multiple of 80 sub-ticks, the song keeps its
RATE.
