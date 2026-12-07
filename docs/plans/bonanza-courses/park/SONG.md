# Archway Park: the song (written 2026-12-07; NOT YET HEARD)

`apps/bonanza/music/archwaypark.bmu`, **song 29**, appended to `tools/bbmusic.py`'s `SONGS` (and `NON_COURSE`)
and to the Makefile's `BZ_SONGS` / `BZ_SNDPARTS`, named by the course's `music archwaypark` in
`apps/bonanza/courses/park.bbc`. It replaces `music fairway`, the song PARK borrowed when the owner's layout came
in from the course builder.

**The brief (the owner's)**: *"something upbeat and happy; I liked the music we have on Downhill Decision"*.
DOWN plays `trial`, **Bounce Trial** (D dorian funk at 136.5 BPM, the chip lead, arpeggio sparkle, slap octave
bass, off-beat stabs; `spkring`). So this is a new song in that spirit, not a copy of it.

## The idea

ARCHWAY PARK is rubber through a park of stone arches: a tube launch, two chutes, a see-saw kicked up by twin
boosts, a colonnade of walkable arches and a second goal. Sunny, so it is in a MAJOR key and it STROLLS: Trial's
tempo with a light shuffle on the 16ths. The motif is an ARCH: up the G chord to its top, a turn, and the next
bar falling home.

    g16 a16 b8 >d8 g8 e16 g16 a8 g8 e8 | d8. <b16 g4 a16 b16 a8 g8 e8 |      (chip, over G | Em)

**What it keeps from Bounce Trial**: the tempo (a beat of 24 sub-ticks, 136.5 BPM), the chip lead, the held
`chiparp` / `chiparpm` notes and `spkring` so they ring on the speaker as well, two-bar patterns, stabs on every
"and", a bass that pops its octave a 16th before the beat, and `spkbass` (the speaker's bass in the lead's
written rests). **What it changes**: major (G) instead of dorian; a shuffle (`groove 7 5`) instead of straight
funk; a tune that sings rather than a riff; the harp for the bass and stabs instead of `pluckbass` and `stab`,
which KEEP.md section 16 measured flat as they decay; a glockenspiel section.

## The numbers

| | |
|---|---|
| key | G MAJOR, and only its seven notes in every part (F sharp the one accidental, everywhere) |
| tempo | 136.5 BPM with a shuffle: `groove 7 5`, `unit 16`, a 16th 7 then 5 sub-ticks, a beat 24, a bar 96 (1.76 s); `rows 32`, two bars a pattern |
| form | intro 1 pattern, then A 4, B 4, C 4, D 4 for ever: **the loop is 32 bars, 3,072 sub-ticks, 56.2 s**; one pass with the intro **59.8 s** (`bbmusic sizes`). A first clear (about 50 - 66 s on the route demo's 49.9 s and the route's 65.9 s) hears it about once; a 90 s run once and a half |
| size | **1,884 bytes** packed, 17 order rows, 40 phrases (Bounce Trial 1,076, Sugar Rush 1,771, Pinball Palace 1,994, Roundhouse Junction 2,221). The stabs are written one event a beat with the gate cut to 6 sub-ticks (no rests to pack): 30 bytes a two-bar phrase where `r8 X8` pairs took 80 |
| voices | lead **chip** (A, B, D; `chiparp`/`chiparpm` on held notes), **glockenspiel** (C); bass **harp**; chord **harp** stabs (A, C, D) and a held **organ** (B); drums kick with snare (A), clap (B, D) or hat (intro, C) |

## Section by section

| bars | section | lead | what happens |
|---|---|---|---|
| intro | the PARK GATE | chip | the harp's bounce alone under hats (an octave up, so the speaker, which plays it, stays in range); a 16th run up the scale onto the motif |
| 1 - 8 | A, the ARCHWAYS | chip | the arch over G Em, C D; the arch again with a higher answer (G Em); C D G, the landing with an octave spring. Bouncing harp bass with octave pops, harp stabs on every "and", kick and snare |
| 9 - 16 | B, the COLONNADE | chip | a run of little arches - four 16ths up and back - each half bar ending on a held ARPEGGIATED note: C D, Bm Em, C D, Am D (the last climbing to D6). Held octaves in the bass, a held organ chord, kick and clap |
| 17 - 24 | C, the SEE-SAW and the BOOSTS | glockenspiel | octave leaps that tip up and back (Em C); the TWIN BOOSTS, two scale runs a step apart (G D); the see-saw higher; the CHUTE, a falling scale from E6 to A4, and the climb out. A lighter bass an octave up, stabs on two and four, hats |
| 25 - 32 | D, the SECOND GOAL | chip | the arch stretched into held arpeggios (G, Em, C, D), the motif's answer once more, and C D G with a run that lands on the loop's first G. Kick and clap, a clap fill |

The lead's rhythm changes each section (the arch's 16th-8th mix; running 16ths into held arpeggios; octave leaps
and scale runs; long held notes) and so does what is under it (bouncing bass and stabs; held octaves and organ;
a light rocking bass and two-and-four stabs; the bounce again with claps).

## What was checked (on the host; MEASURED on the tool's model, not heard)

- `python3 tools/bbmusic.py --selfcheck`: **30 songs, 35 effects, 0 problems**. `python3 tools/bbmusic.py -o DIR`
  packs every part (BZM29.BIN) with no error or warning.
- **The course with it** (`bbcourse.py -o DIR apps/bonanza/courses/park.bbc`, the course alone): compiles; the
  part **58,140 bytes** with the song (6,884 under 65,024), LZ4 **16,588** against the 90 s class's 18,825. The
  art and clock blocks other work is adding to `park.bbc` come out of that room.
- **Harmony** (a script over `bbmusic.source_notes`, the first pass and the loop's first pattern again): one
  semitone contact left between pitched voices, a passing 16th (F#5 in the first boost's scale run, 7
  sub-ticks, against the bass's G3). Two found in the draft were moved (the intro's pickup over a held G, now
  over D; the chute's last B against a C in the bass, now A).
- **The speaker** (`bbmusic.Seq`, `spk`, an intro and three loops): sounding **98%** of the time, **17.7 tones a
  second** (Bounce Trial 20.1 on the same count). Pitch classes the tune sends: exactly G major's seven. Every
  tone of 6 sub-ticks or more (517): worst **2.5 cents**, mean 0.75; sustained (14 or more): worst +0.7.
  **The bass it plays in the lead's rests: C3 to G4, nothing below C3** (the draft had 21 places with E2 or G2:
  A's landing bar and C's see-saw gaps fell on the bass's low root; C's bass is now an octave up and the
  landing bar's pops sit under the gaps). Drum blips: the kick's D2/B1, the snare's A, the clap's E: all in the
  key; **no tom** (the toms fall by semitones, D#3 and G#2 in the draft). The loop: the second pass equals the
  third, tone for tone (1,042 tones).
- **The AdLib**: every note's F-number within **1.9 cents** (E3). **70.3 register writes a second** (Bounce Trial
  78.8 on the same count; Hedgehop 24.5): the draft's 98 came from mixing hats with snares and claps, which share
  the AdLib's second drum channel (all `alt`), so every hit re-patched; now each section uses ONE of them beside
  the kick. What is left above the cap is the lead's patch at each `chip`/`chiparp` change - Trial's sound, and
  Trial's cost. The register stream of the second pass equals the third's exactly.
- **The renders** (`bbmusic wav --song 29 --secs 120`, DOSBox's OPL2 through `pyopl`): speaker rms **0.201**,
  peak 0.21 (Trial 0.198); AdLib rms **0.096** over 30 s, peak 0.50, no clipped sample (Trial 0.088): A 0.091,
  B 0.100, C 0.104, D 0.089. The AdLib's envelope correlation pass 1 to pass 2 is 0.936 (Trial 0.969): the noise
  drums differ hit to hit on the OPL; the registers are identical.

The renders are not committed (no song's are); they were written to a scratch directory for the owner.

## What to listen for (nobody has HEARD it)

- **The shuffle**: `groove 7 5` is meant as a stroll. If it limps, `groove 6` (straight, Trial's) is a one-line
  change and changes no length; `groove 8 4` is a harder swing.
- **The arch**: bar 1 should climb and turn at A5, bar 2 fall home - the speaker carries the same line, with
  the bass's octave pops in the quarter note's gap (`q12`).
- **B's arpeggios** on the speaker (`spkring`): they should ring through the claps as Trial's do.
- **C** is the lightest section (the bass an octave up, no backbeat, hats): it should feel like a breather on
  the see-saw, not a drop-out; on the AdLib it measured the loudest of the four (0.104), the glockenspiel.
- The kick eats the first 2 - 3 sub-ticks of the lead's downbeat note on the speaker in A and D, as in every
  song here.
