#!/usr/bin/env python3
"""EIGHT WAYS' music on the real sequencer: apps/flipper/ffsnd.inc held to surf/music/osfx.py's model (Fitted), on the AdLib and on the speaker (FLIPPER-SPEC 120.12).

tests/ffprobe/ffp4.asm is the probe (the game's own sound module, a script of calls made to the frame) and ffp4.py its driver, as ffs5.py's for ESCAPEMENT; the songs are the
table file's own (tools/ffsurfshow.py), and the scripts what only this table does: a song in its two dresses, dived and come up again; a sting and a cut in one frame, from the table's own
song and from one mode's to the other's, and back where it was; all 76 effects, one over another. At every frame looked at, the whole of the sequencer's state is the model's.

    python3 tests/flipper/ffo5.py [fm|spk ...]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "ffprobe")]
import ffsurf              # noqa: E402
import ffsurfshow as SH    # noqa: E402

ffsurf.describe()
K, BANK, SONGS, SND, PARTS = SH.music()
import ffmusic as F        # noqa: E402

assert F is K.M, "osfx.py has another ffmusic"
_apply = F.apply_op


def apply_op(q, op, chip=None):
    if op[0] == "fit":
        q.fit = op[1]
        return None
    return _apply(q, op, chip)


F.Seq, F.apply_op = K.Fitted, apply_op                  # (ffp4.py takes them from there: the sequencer with [fs_fit])
import ffp4                # noqa: E402

FPS = {"fm": 35, "spk": 30}
NAMES = [s.id for s in SONGS]


def emit(d):
    """The parts as ffp4.asm names them, and the names its keys use"""
    d = Path(d)
    (d / "EHSND.BIN").write_bytes(SND)
    fx = list(BANK.sfx)
    L = ["FS_NSONG equ %d" % len(SONGS), "FSX_BUMP equ %d" % fx.index("bump"), "FSX_DRAIN equ %d" % fx.index("flat"), "FS_SONG_SSTART equ %d" % NAMES.index("s_fin"),
         "FS_SONG_MDILATE equ 1", "FS_SONG_MSINGUL equ 2", "FS_SONG_ATTRACT equ 0"]
    for i, s in enumerate(SONGS):
        (d / ("EHM%d.BIN" % i)).write_bytes(PARTS[s.id])
    (d / "ffsndgen.inc").write_text("\n".join(L) + "\n")


def scripts():
    fx = list(BANK.sfx).index
    no = lambda n: NAMES.index(n) + 1              # noqa: E731    (the probe's: from 1)
    bar, hold = F.FSC_BAR, F.FSC_BAR | F.FSC_HOLD
    # a game: attract's dress; the throw; under and up; a SUNDAY SET, whose end is HANG EIGHT; back to the table's own; the end
    game = [(0, "fit", 1, 0), (0, "song", no("eightfeet"), 0), (70, "fit", 0, 0), (70, "song", no("eightfeet"), 0), (75, "fx", fx("blow"), 0), (150, "fit", 1, 0), (160, "fx", fx("dive"), 0),
            (260, "fit", 0, 0), (330, "sting", no("s_fin"), 0), (430, "sting", no("s_sun"), 0), (430, "cut", no("sundayset"), hold), (560, "fit", 1, 0), (640, "fit", 0, 0),
            (720, "sting", no("s_hang"), 0), (720, "cut", no("thirdwave"), bar), (860, "fit", 1, 0), (960, "fit", 0, 0), (1040, "sting", no("s_calm"), 0), (1040, "back", 0, bar),
            (1200, "sting", no("s_lost"), 0), (1330, "fit", 1, 0), (1330, "sting", no("s_over"), 0)]
    beat = [(0, "fit", 1, 0), (0, "song", no("eightfeet"), 0)] + [(20 + 14 * i, "fx", i, 0) for i in range(len(BANK.sfx))]
    return (("game", game, sorted({e[0] + k for e in game for k in (1, 3, 14, 31, 55)})), ("effects", beat, sorted({e[0] + k for e in beat for k in (1, 6, 12)})))


def main():
    arms = [a for a in sys.argv[1:] if a in FPS] or ["fm", "spk"]
    ffp4.OUT = ROOT / "build" / "ffpo"
    F.emit, F.SONGS = emit, [n + ".bmu" for n in NAMES]
    sym = ffp4.build()
    parts = [PARTS[n] for n in NAMES]
    print("ffsnd.inc: %d bytes of code; the bank %d bytes, %d songs of %d, %d effects" % (sym["#code"], len(SND), len(parts), sum(map(len, parts)), len(BANK.sfx)))
    bad = 0
    for arm in arms:
        with ffp4.Rig(arm, sym) as r:
            for name, sc, stops in scripts():
                bad += ffp4.script_check(r, SND, parts, FPS[arm], sc, stops, name)
    print("ffo5: %s" % ("%d difference(s)" % bad if bad else "the guest's sequencer is the model's"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
