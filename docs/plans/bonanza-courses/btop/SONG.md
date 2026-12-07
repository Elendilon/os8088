# THE BIG TOP: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/bigtop.bmu`, song 16 in `tools/bbmusic.py`'s manifest, named by the
course's `music bigtop`. It replaces the placeholder (TIME'S UP's notes under its name).
Written from the prototype's sheet (`../protos/btop.png`, `../protos/README.md` row 2) and
`sketch.py`'s set pieces: when it was written `../BTOP.md` had no section 9 brief yet.

**The idea.** The course is a circus programme: the cannon, the trampolines, the
teeterboard, the tightrope (the signature act), the ring of fire, the carousel, the finale
in the centre ring. So the song is the BAND ORGAN's waltz, oom-pah-pah, and its sections
are acts. Its motif climbs the ladder to the platform, holds the bow at the top and steps
off it onto a half close - the act is up there and has not finished:

    d4 g4 b4 | >d2 c8 <b8 | a8 b8 a4 f+4 | a2.        (G | G | D | D)

**Its colour against its siblings.** The other new courses' songs are F major at 164
(sugarrush), C harmonic minor (hollowmanor), A minor in 7/8 (cinder), an A major galop
(roundhouse, the obvious circus form, so not this one), B aeolian (dragonspine) and a B flat
hornpipe (regatta). This is the only one in 3/4, and the only G major. It quotes no circus
tune: not *Entry of the Gladiators* (whose chromatic runs are the cliche; this song has no
accidental at all) and not *Over the Waves*, the trapeze waltz (its rising sixth and sigh;
this motif climbs a triad and falls by step).

| | |
|---|---|
| key | G major, and ONLY its seven notes in every part: no accidental is written. B is in E minor (the same notes) |
| tempo | 204.8 beats a minute, one in a bar: `groove 4`, `unit 16`, a row a 16th of 4 sub-ticks (73 ms), a beat 16, a bar of 3/4 a pattern of 12 rows, 48 sub-ticks, 0.879 s |
| form | intro 4 bars, then A 16, B 16, C 8, D 8 for ever: **the loop is 48 bars, 2,304 sub-ticks, 42.2 s**; one pass with the intro 45.7 s (`sizes`) |
| size | **1,231 bytes**, 52 patterns (`sizes`). The placeholder was 152; KEEP's song is 1,601, Castle Climb 1,333, Kite Hill 1,253, Treasure Vault 827 |
| instruments | lead `organ` (the band organ), `glock` in B, `musicbox` in C; bass `pedal`; chord `harp`; drums kick, clap, snare. Only KEEP.md section 16's phase-true patches |

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 4 | the BAND STRIKES UP | (none, then organ) | oom-pah-pah alone on G and D; in bar 4 the ringmaster's run, G A B C, up to the motif's D |
| 1 - 8 | A, the PARADE | organ | the motif and a half close on A; its answer up the D chord to C and down to G |
| 9 - 16 | A | organ | the motif's leap an octave up to G5, through Am and Em, and a close through Am, G, D to G |
| 17 - 24 | B, the TRAMPOLINES | glockenspiel | E minor: every bar a bounce, two 8ths up and a landing, each a step higher (Em, Am, D, G); then the TEETERBOARD tips, 8ths falling from E6, and a pause on the top (D, a rest) |
| 25 - 32 | B | glockenspiel | the climb again to G6, then a fall by quarters down C, G, D7 to a close on G. The bass walks root and fifth, the harp strikes once a bar and holds |
| 33 - 40 | C, the TIGHTROPE | music box, hushed (v9) | no chords, no beat: over a held pedal D the tune sways, a dotted step out and back (on D, on E, on F+, higher each time), wobbles in 8ths, and a snare roll - the drum roll before the big trick |
| 41 - 48 | D, the FINALE | organ | the motif an octave up over a louder oom-pah-pah with the snare, and a ta-da, G5 G6 and a rest, into the parade |

**The course's clock.** A bar is 48 sub-ticks; the ring of fire's pop-up spikes drop a row
every 96 (sketch.py's `popspikes(..., step=96)`), two bars of the waltz. The RATE is shared,
the phase is not tied (as KEEP's song), so nothing in the tune is written to land on a
spike.

## What was checked, on the host (the tool's model; nobody has HEARD it)

`python3 tools/bbmusic.py --selfcheck`: 29 songs, 35 effects, **0 problems**. `sizes`:
1,231 bytes, 45.7 s a pass. The rest is a scratch script over `bbmusic`'s own sequencer
(`Seq`, `Chip`) and the two WAV renders (`wav --song 16 --secs 92`, the AdLib through pyopl),
first pass and the loop again (4,800 sub-ticks):

| | speaker | AdLib |
|---|---|---|
| pitch, lead and bass | **worst 2.0 cents** (D4, the whole-Hz tone), mean 0.38, 362 tones | **worst 1.9 cents** (the F-number's rounding), 1,064 notes |
| the drum blips | the kick's D2 blip 9.8 cents (the bank's, every song's kick); clap E, snare A, kick D and B all in the key | - |
| pitch classes | the seven of G major | the seven of G major |
| notes at once | one voice | no two voices a semitone apart longer than 15 sub-ticks; 9 passing pairs (8ths) |
| what the fold puts side by side | lead-to-bass seams: unisons/octaves, whole tones, fourths, sixths; **none a semitone** | - |
| level | rms 0.188 over 30 s, sounding 91% of the time (KEEP 0.200, 91%) | rms 0.087, peak 0.49, no clipped sample (Bounce Trial 0.087); intro 0.066, A 0.078, B 0.099, C 0.069 (the hush), D 0.083 |
| load | 9.4 tones a second (Windmill Lane 8.2, Bounce Trial 21.6) | 46.7 register writes a second (Windmill Lane 37, Bounce Trial 80) |
| the loop | - | the second pass's keys equal the third's (512 keys), and the first pass's body equals the second |

**The AdLib's write rate** (`BZS_FMCAP` = 8 registers a frame, SPEC.md 142.20.4, which
`bbmusic`'s render does NOT model, so it was counted frame by frame on its `Chip`): the
first draft had a beat-two frame of 9 - 11 registers in nearly every bar (the lead's note,
the harp's three-note pah after a chord change, a clap on the same beat, the kick's key-off),
so the harp's third note would have sounded a frame (18 ms) late, rolled, all song long. Now:

- the clap is on beat THREE only (oom-pah-CLAP), the finale's snare on the and of two and
  on three, B's second kick on the and of two: no drum on the beat the harp changes chord;
- the drums' kick is gated short (`q4`), so its key-off falls before beat two;
- the harp's pahs are gated a little short of the beat (`q3`), so their key-offs fall
  before the next strike rather than on it.

With that, **every frame of the song is 8 registers or fewer except the frames that write a
patch** - the start, and each section's first lead note (the lead changes instrument:
organ, glock, music box, organ) and the clap/snare swap at the drum roll and at the loop.
Those notes follow their 11-register patch by one or two frames, as in every song here that
changes instrument (KEEP.md section 16 says the same of the clockwork song). In the capped
model: 20 key-ons a frame late and 3 two frames late over the 4,800 sub-ticks, every one at
such an edge.

## What to listen for

- **The tune.** The motif should be singable after one hearing; if A's answer (bars 5 - 8)
  sounds aimless, its `c2` over D (bar 6) is the note to change.
- **The waltz's lilt at 205.** One in a bar; if it rushes, `groove 5` is 164 BPM (a 3,000
  sub-tick loop, 54.9 s, and the course's two-bar spike rate is lost).
- **The tightrope.** Section C is meant to sound exposed (a music box and a pedal): if it is
  too thin, a harp `[d a]` held a bar at v7 would carry it.
- **The speaker.** The lead is the whole tune; the bass shows in the lead's rests, chiefly
  B's walking fifth on beat three and A's half closes.
- **On the AdLib:** that the harp's chord strikes together (the write-rate fix above), and
  that the section edges' first note is not audibly late.

Still owed: a listen on real hardware on both arms (the owner's). The renders are the tool's
square wave through one low-pass and DOSBox's OPL2, not a 5150's cone or a YM3812.
