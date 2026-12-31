#!/usr/bin/env python3
"""Build the CAST'S TEST TABLE's file (FLIPPER-SPEC 121.7): python3 tests/flipper/ff8castt.py --build DIR -o DIR/EIGHTC.FFT [--report]

ff8table.py's table, and on the VGA what EIGHT WAYS has that stands in one place and changes its picture, as painted
(surf/out/eightways.json): his face in fifteen, the pelican, the boy, the clam and the moray; and its last four flippers, won and
lost by the cast's writer and not by a pose of the store. tests/flipper/ff8cast.py drives it.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import fftable as F                                                  # noqa: E402
import ff8table as T8                                                # noqa: E402
import ffcast as C                                                   # noqa: E402

A = T8.A
_P = {}
_PICTURE, _SHOW, _PAGES = T8.picture, T8.flip_chunk, F.help_words        # (Event Horizon's pages, for the cast's claim to be lent to)


def with_cast(ground):
    """A table with every one of the cast in its first pose."""
    import numpy as np
    out, plain = ground.copy(), _PICTURE()[0]
    for b in _P["cast"]:
        p = b.poses[0].reshape(plain.shape)
        d = np.repeat((p != _P["idx"]).reshape(len(p), -1, 4).any(2), 4, 1)
        out[d] = p[d]
    return out


def picture():
    """ff8table's, the last four flippers on the store's plate as they rest: the cast has them (and their FIN_AWAY is no pose of theirs)."""
    if "art" not in _P:
        import numpy as np
        import base64
        import json
        import zlib
        plate, poses, pal = _PICTURE()
        d = json.loads((T8.SURF / "out/eightways.json").read_text())
        _P["idx"] = np.frombuffer(zlib.decompress(base64.b64decode(d["idx"])), np.uint8).reshape(T8.LINES, 320)
        _P["cast"] = C.eightways()
        bare = with_cast(plate)                                       # what the glass has as a game begins: none of the last four
        full = bare.copy()
        late = [n for n, _ in T8.FINS[-T8.TURNS:]]
        for n in late:
            m = poses[n][0] != plate
            full[m] = poses[n][0][m]
        out = {}
        for n, p in poses.items():                                    # (each pose where it differs from its own ground, onto the full table)
            rest = poses[n][0 if n in late else 2]
            out[n] = []
            for q in p[:-1] if n in late else p:
                a = full.copy()
                m = q != rest
                a[m] = q[m]
                out[n].append(a)
        _P["art"], _P["bare"] = (full, out, pal), bare
        _P["fins"] = []
        for n in late:
            a = bare.copy()
            m = poses[n][0] != plate
            a[m] = poses[n][0][m]
            _P["fins"].append(a)
    return _P["art"]


def others(but=None):
    """What else writes the glass: the flippers' bands (but one's) and the displays."""
    import numpy as np
    used = np.zeros((T8.LINES, 80), bool)
    for i, f in enumerate(T8.sprites("vga")):
        for q in [f["clean"]] + f["bands"] if i != but else []:
            for y0, y1, x0, x1 in q:
                used[f["y"] + y0:f["y"] + y1, f["x"] + x0:f["x"] + x1] = True
    for x, y in F.DISPLAYS:
        used[y:y + 48, x // 4:x // 4 + 32] = True
    return used


def boxes():
    """The cast's boxes, on this table: pose 0 is the plate as it is loaded."""
    if "boxes" not in _P:
        import numpy as np
        picture()
        bare, out = _P["bare"], []
        _P["report"] = []
        for b in _P["cast"]:
            first, poses = b.poses[0].reshape(bare.shape), []
            for p in b.poses:
                p, a = p.reshape(bare.shape), bare.copy()
                d = np.repeat((p != first).reshape(len(p), -1, 4).any(2), 4, 1)
                a[d] = p[d]
                poses.append(a)
            out.append(C.Box(b.name, poses, names=b.names))
        out = C.clear_of(out, others(), _P["report"].append)
        for i, (n, _) in enumerate(T8.FINS[-T8.TURNS:]):
            k = T8.NFL - T8.TURNS + i
            out += C.clear_of([C.Box("fin " + n, [bare, _P["fins"][i]], sprite=k)], others(k), _P["report"].append)
        assert len(out) == A["F8_BOXES"]
        _P["boxes"] = out
    return _P["boxes"]


def cast():
    """-> the blocks, the second to lie behind all else in the ball's chunk (this table has no palette by state)."""
    if "blocks" not in _P:
        at = len(T8.ball_chunk("vga"))
        _P["at"] = at + (at & 1)
        _P["blocks"] = C.build(boxes(), 0xFB00, (_P["at"], 0xFB00 - _P["at"]), _P["report"].append)
        mine = [b for b in boxes() if b.sprite is None]               # (a flipper's own box is where its poses are)
        two = C.build(mine, 0xFB00, (0, 0xFB00))
        C.checked(mine, two, others(), 0, 20)
        _P["changes"] = C.checked(boxes(), _P["blocks"], None, _P["at"])
    return _P["blocks"]


def ball_chunk(card):
    b = T8.ball_chunk(card)
    if card != "vga" or len(cast()) < 2:
        return b
    return b + bytes(_P["at"] - len(b)) + cast()[1]


def flip_chunk(card, store):
    b = bytearray(_SHOW(card, store))
    if card == "vga":                                                 # (the pose of theirs that is the plate, the store's: at rest)
        at, = struct.unpack_from("<H", b, A["FFJ_FLS"])
        assert struct.unpack_from("<H", b, at + 2)[0] == 4
        struct.pack_into("<H", b, at + 2, 1)
    return bytes(b)


def art(card):
    if card != "vga":
        return T8.art(card)
    picture()
    return [bytes(r) for r in _P["bare"]], picture()[2]


def describe():
    T8.picture = picture
    T8.describe()
    F.use(TABLE=dict(name=b"THE CAST", code="ff8cast"), art=art, ball_chunk=ball_chunk, flip_chunk=flip_chunk, cast_chunk=lambda: cast()[0], help_words=_PAGES)
    return F


if __name__ == "__main__":
    describe()
    cast()
    print("\n".join("ff8castt:" + v for v in _P["report"]) + "\nff8castt: %d changes on the host, each its picture" % _P["changes"])
    F.main()
