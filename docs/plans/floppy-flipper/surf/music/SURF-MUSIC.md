# EIGHT WAYS: the music

**Status: chosen by the owner (2026-12-25), from five.** *Eight Feet* is the table's, *Third Wave* HANG EIGHT's, *Sunday Set* the SUNDAY SET's.
*Slack Tide* and *Other People's Feet* are kept as sources and are not on the page. All are original, and play inside the
table's page (`../play/`, `mkplay.py`), on its AdLib and PC speaker.

## The idea: the music dives

Every song has **two dresses that share every beat**. `air` is the band. `sea` is the same bars as they are heard under water:
the tune at a note a beat on a soft bar, an octave down and no higher than D5; one long bass note a half bar; the chords as a
pad; no drums but a slow heart and bubbles going up. The page changes dress when the ball has been under for a fifth of a second and back when it surfaces.

- **The sea dress is not written, it is made** (`omusic.py`, `under()`), from the air's. It cannot be another tune, and a song
  has to be composed once. At each place it keeps the first of the tune's notes that belongs to the chord, because a passing note held long rubs.
- **A pattern is half a bar** in the packed song, so a change falls within 0.7 to 1.2 s of the ball going under, by song. ESCAPEMENT's change at a bar.
- The engine has all of this already: order tables a fitting, `[fs_fit]` (FLIPPER-SPEC 115.2). It is one byte to write when the ball crosses the line.

| measured, AdLib | above | under |
|---|---|---|
| where the sound's weight lies | 1,100 to 1,750 Hz | 310 to 360 Hz |
| loudness, rms | 0.12 to 0.18 | 0.07 to 0.10 |

## The five

| song | what it is | key, pace | a pass | bytes packed |
|---|---|---|---|---|
| **Eight Feet** `eightfeet` | a sunny stomp: twangy guitar, then a combo organ. The most like a theme tune | A, 149 | 51.6 s | 1,944 |
| **Third Wave** `thirdwave` | surf at full tilt: the tune picked in 16ths over a galloping bass; a lift in long notes; a drum break with the guitar falling | E with a flat second, 164 | 52.7 s | 2,420 |
| **Slack Tide** `slacktide` | lap steel and ukulele, the 8ths swung. He is lying on the board | F, 96 | 59.8 s | 1,315 |
| **Other People's Feet** `otherfeet` | the heist: a walking bass, a clarinet on tiptoe that waits, and an innocent organ in the middle | D minor, 126 | 60.9 s | 1,957 |
| **Sunday Set** `sundayset` | steel pan and hand drums, everything leaning three, three and two | C, 117 | 65.6 s | 1,721 |

The bank was 518 bytes with a stand-in for an effect; it is 4,008 with the 76 effects of [SFX.md](SFX.md), and the songs did not change.
A mode's song is cut in at the next half bar and holds the table's, which goes on from where it stopped when the mode ends.

## The stings

Once, over whatever is playing, which then goes on. One dress each, and the band's own instruments, which are on the chip already.

| sting | when | length | bytes |
|---|---|---|---|
| `s_fin` | a fin won | 0.7 s | 106 |
| `s_hang` | HANG EIGHT begins: Third Wave's own scale, up and down | 2.9 s | 321 |
| `s_sun` | a SUNDAY SET begins: three, three and two | 2.1 s | 148 |
| `s_calm` | either ends | 1.8 s | 110 |
| `s_lost` | a ball lost | 1.8 s | 100 |
| `s_over` | the game over | 4.1 s | 206 |

## Checked

- `python3 omusic.py check [-v]` (a sting is cut into Eight Feet, as it is in play): ffmusic's own analysis of each song in each dress: no two voices rub, the tune never crosses the bass, no note is
  dropped on the AdLib at 35 frames a second. One finding stands: a key of Other People's Feet is struck three frames late, once a pass.
- `python3 ocheck.py`: the page's sequencer plays the packed songs; the chosen three and the stings, 10,521 notes, twice round each in each dress, every one at its sub-tick.
- On the PC speaker the sea dress is a plucked note and its octave below, not a drone.

`python3 omusic.py emit` writes `songs.json`, which the page is built from.
