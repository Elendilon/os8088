# The Alchemist's Scales: the song (written 2026-12-04; NOT YET HEARD)

`apps/bonanza/music/alchemist.bmu`, song 27 in `tools/bbmusic.py`'s manifest, named by the course's
`music alchemist`. It replaces the placeholder (TIME'S UP's notes under this name). The course's REFINE stage
had not run when this was written, so there was no sheet section 9 brief: the song is written from the
prototype, [../protos/README.md](../protos/README.md) (row 13) and [../protos/alch.png](../protos/alch.png).

## The idea

The course is ONE MACHINE THAT WEIGHS THE BALL. The Great Scales tip under steel down to the furnace and let
glass across to the observatory before they move; rubber is between the two; the secret is lead into gold. So
the tune is a BALANCE, and its motif is a phrase and its exact MIRROR:

| | notes | what it does |
|---|---|---|
| the WEIGHT | `e4 b4 a8 g8 \| f4 e2` | up a fifth, then steps down, and the phrygian's half step F - E lays it down: the beam tipping under steel |
| the MIRROR | `e4 <a4 b8 >c8 \| d4 e2` | the same steps degree for degree, turned upside down: it rises home, as glass is carried up |

Both pans end on the same E, the beam level. The metre is 3/4 because a balance rocks: one heavy beat and two
light ones, and the bass rocks E - B under it like the beam on its pivot. Each section is one BALL's voice:
rubber's music box in the middle of the range, steel's motif sunk into the bass, glass's glockenspiel up high,
and the gold at the end.

| | |
|---|---|
| key | **E phrygian** (C major's notes on E), ONE scale in every part. The flat second (F) is the scale, not an accidental. The single exception is on purpose: the loop's last bar is **E major** in every part at once (G sharp in the lead and the chord, no G natural anywhere), the transmutation, and the loop falls back to the phrygian |
| tempo | **117 BPM** to the quarter: `groove 7`, `unit 16`, a 16th one row of 7 sub-ticks (128 ms), a beat 28, a bar of 3/4 84 sub-ticks (1.54 s), a pattern two bars (`rows 24`, 168 sub-ticks, 3.08 s), straight |
| form | intro 2 bars, then A 8, B 8, C 8, D 8 for ever: **the loop is 32 bars, 2,688 sub-ticks, 49.2 s**; one pass with the intro 52.3 s |
| instruments | lead: music box (A), organ (B, D), glockenspiel (C). Bass: the pedal throughout. Chords: the harp throughout. Drums: kick, hat, snare |
| size | **1,065 bytes** packed (17 patterns): the siblings with real songs run 827 (Treasure Vault) to 1,601 (Clockwork Keep); Castle Climb is 1,333 |

## The sections

| bars | section | lead | what happens |
|---|---|---|---|
| intro 1 - 2 | the Scales AT REST | (the bass alone) | the pedal rocks E3 - B3 a beat at a time, the hat ticks beats two and three. The speaker plays the pendulum (`spkbass`) |
| 1 - 8 | A, the SCALES (rubber) | music box | the weight (Em, F Em), the mirror (Am, Dm Em), the weight on G (G, Am G), then a fall C B A G F onto a held E. Pedal roots rock under it, the harp strikes the bar, a kick on each pattern's first beat |
| 9 - 16 | B, the FURNACE (steel) | organ | the motif sinks INTO THE BASS: the pedal plays it alone on E, D, C and F while the lead rests, so on the speaker steel's motif is heard in the bass's own register; the organ answers each a bar later with the bellows (a quarter, two 8ths up, a quarter: F G A C, C D E G, D E F A, then B G F E). Kick on one, snare on a quarter (never the first of two 8ths) |
| 17 - 24 | C, the OBSERVATORY (glass) | glockenspiel | the mirror as a light rising run of 16ths from A4, then falling 8ths, three times a step lower (Am G, F C, G Am); then a run straight up from E5 to F6 and down to F5 over F: the phrygian door into D. Only the hat, which the speaker does not play, so the speaker has the glass tune alone |
| 25 - 32 | D, LEAD INTO GOLD | organ, an octave up | the weight and the mirror broad on A's own bass and chords, both squeezed into one bar each (Em, Am), then F major and **E major** climbing E G# B, and the loop drops back to the music box's E |

## What was checked (on the host; MEASURED on the tool's model, not heard)

- `python3 tools/bbmusic.py --selfcheck`: **29 songs, 35 effects, 0 problems** (the packed notes equal the
  source's). `--only` alone reports "no victory song", which is the one-song list's, not this song's.
- `python3 tools/bbmusic.py sizes`: `BZM27.BIN 1065 bytes: The Alchemist's Scales 52.3 s a pass, 17 patterns`.
- Both arms rendered with `tools/bbmusic.py wav --song 27 --secs 108` (the AdLib through pyopl, DOSBox's OPL2;
  the speaker the tool's square wave and one-pole cone), and the sequencer run directly (scratch script, not
  kept), over the intro and three times round the loop:

| | speaker | AdLib |
|---|---|---|
| the loop | the second time round equals the third, tone for tone (197 tones a loop) | the same sequencer; loop row 1 |
| pitch, worst sustained note above C3 | **+3.9 cents** (F3, a bass note in B's call bars: the PIT divisor's rounding; Castle Climb's worst is the same F3). Mean 0.95 cents. The kick's D2 blip is -9.7, as in every song | the F-number's rounding, as every song |
| pitch classes | E F G A B C D, and G# in the last bar only | the same |
| clashes | one voice | **no two voices a semitone apart for more than 15 sub-ticks** (drums aside): 21 passing pairs in the loop, the longest under 16 sub-ticks |
| level | rms 0.207 over 30 s, sounding 96% of the time (KEEP's figures: Clockwork 0.200, Bounce Trial 0.203) | rms 0.092 over 30 s, peak 0.50, no clipped sample (Bounce Trial 0.087, First Roll 0.112). By section: intro 0.048, A 0.108, B 0.080, C 0.103, D 0.083 |
| the write rate (AdLib) | - | **26.8 register writes a second** (Castle Climb 39.0, Clockwork Keep 32.1, Treasure Vault 31.3). Patch writes: 10 a loop (Castle 13, Clockwork 20). At 8 writes a sub-tick the longest backlog is **9 sub-ticks**, once, where A first enters after the intro (lead, three harp voices and the kick all patched together: 72 writes, as Castle Climb's 59 at its entry); each later section change is 17 - 24 writes, drained in two or three sub-ticks |

The write rate is low on purpose: the chord is the harp and the bass the pedal from first note to last, so
neither ever re-patches; the lead changes patch once a section (four a loop); the kick is on the drum channel
5 and the hat or the snare on 6, so a hit never re-patches, and the snare replaces the hat on 6 only at B's
start and the hat comes back at C's.

The speaker, traced: the intro is the pendulum E3 B3 E3 B3; in B's call bars the speaker plays the bass motif
(E3 B3 A3 G3, D3 A3 G3 F3, C3 G3 F3 E3, F3 C4 B3 A3: C3 is the lowest note the speaker reaches, +2.5 cents),
and the organ's answer takes over a bar later; everywhere else the lead is unbroken and the speaker is the
tune. Every bass note under C3 sounds only under a lead note, on the AdLib alone. The drum blips are pitched:
the kick's D and the snare's A are in the scale; no tom and no clap is written. A kick's blip takes the first
two sub-ticks of the note it falls on (a quarter in most places, an 8th in D's squeezed bar).

## What to listen for

- **Nobody has heard it.** Every figure above is the tool's model and its renders, not a 5150's cone or a
  real YM3812. A listen on both arms is the owner's.
- The motif and its mirror should be audible as ONE shape turned over (A bars 1 - 4, and again in D).
- The phrygian F - E at every cadence: it should sound like weight settling, not like a wrong note. If it
  reads as "Spanish", the cadences can move onto D - E (the mirror's ending) in A bar 2 and D bar 2.
- B: on the speaker the motif is in the bass alone for a bar, then the organ's answer; check that the speaker's
  switch from bass to lead (sub-tick 86 of the pattern) does not sound clipped.
- The last bar's E major and the drop back to E phrygian at the loop: the gold should feel earned and then
  dissolve, not sound like a mistake.
- The organ in B sits at F4 - C5 over the pedal; the organ and the pedal are additive patches on which `v`
  moves one operator of two (KEEP.md section 16), so the organ is not written softer.

## Not done

- No pointer under section 16 of `ALCH.md`: the sheet does not exist yet; the refine agent adds it.
- The manifest and the course's `music alchemist` line were already in place; no other file was touched.
- No emulator run: the guest's 8-registers-a-frame cap is modelled only as the arithmetic above.
