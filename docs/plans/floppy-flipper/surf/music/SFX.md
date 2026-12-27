# EIGHT WAYS: the effects

Seventy-six, for the AdLib and the PC speaker, in `bank.bmb`; which event makes which, and what the music does, in `sfx.map`. The songs and stings are [SURF-MUSIC.md](SURF-MUSIC.md)'s and
did not change. `osfx.py` checks, measures, and makes the page.

**To hear them: `python3 osfx.py page`, then `listen.html`** (4.4MB, one file, no network, not kept). Every song in both dresses, the stings, every effect on either device, and a minute and a half of a
script's play with all it asks of the sound.

- **What fires often is on one patch**, `fxhit`. Four more: `fxpipe` (bubbles, breath, whistles), `fxbird` (beaks, and a flat ball), `fxsea` (water: noise about a body that has the note's pitch) and `fxlow` (what sleeps).
  They are instruments 22 to 26, behind the songs' 21, so no song's number moved.
- **Every held pitch is A, B, D or E**, the four notes all three songs have. Two are wrong on purpose: `edge` (B flat on E) and `steal` (G sharp; no mode has a thief, so only Eight Feet is under it).
- **Nothing is under two sub-ticks.** The selfcheck hears each at 36 phases of three cards' frames, alone and after another patch.
- **The pelican's breath** is six steps up as the bars climb, each louder, and `blow` is out.
- **A buoy counts the waves**: it rings once for the first on the horizon, twice for the second, three times for the big one.
- **What is long and only scenery** (the current, a wave) has a low priority: a hit cuts it off.
- **Some play after the effect that is on** (`after=`, `fs_after`): a gull squawks, and then its light. ESCAPEMENT's tool does not know the word; 640K's PART is the like.
- **Fifteen are a clip's**, at a frame of it (`gondola@21`): the lever, the floor, the coins, the claws.

| behind the 51,200-byte map, in one chunk of 64,000 | bytes |
|---|---|
| the bank | 4,008 |
| `eightfeet` 1,944, `thirdwave` 2,420, `sundayset` 1,721 | 6,085 |
| six stings | 991 |
| **as laid, each on a paragraph, two order tables a song** | **11,168 of 12,800** |
| ...with a third, as `tools/ffescshow.py` pads a fitted song | 12,016 |

This table only ever asks for dress 0 or 1, so it does not want the third.

**Measured**
- AdLib, the loudest 50 ms: -14 to -20 dB for what matters, -30 for a key let go. Event Horizon's are -15 to -29. The band is at -11, the sea dress at -16.
- A game of 200 s: 112 effects a minute; 2.46 registers a frame against 1.74 without them; 2 of 1,000 of the tune's notes over two frames late. Never struck: 90 of 3,841 notes, 70 of them chords'; 43 without effects.
- The speaker: an effect has its one voice 18% of the time.

**What is weak**
- **No ears.** Pitch, length, level and spectrum were measured; whether a gull is a gull was not. First to judge: `gull0` to `2`, `flat`, `fxsea` as water.
- `fxsea` is a hiss up high (its weight at 7 to 8 kHz): the chip has no filter. The body under it is what is left of a wave.
- The speaker's water is jitter, and is more a rattle.
- While `spout`, `ride` or `flat` plays, a key makes no sound: higher ones hold the one channel. The ball is carried then.
