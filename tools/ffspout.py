#!/usr/bin/env python3
"""EIGHT WAYS' SPOUT ON A VGA (FLIPPER-SPEC 126.11): what apps/flipper/ffvspout.inc has from the table's file - the tile the column is copied from, and which pixels of the flippers it passes
behind are the flipper's. tools/ffsurf.py lays it behind the clips; it reads apps/flipper/ffvspout.inc for the numbers both have.

    python3 tools/ffspout.py [out.png]      the tile, its three pictures, and where the column meets a flipper
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / "apps/flipper/ffvspout.inc").read_text()


def of(name):
    return int(re.search(r"^%s\s+equ (\d+)\b" % name, SRC, re.M).group(1))


CELLS, WIDE, ROWS, TWIDE, FIN0, NFIN, NPOSE = (of(n) for n in ("SP_CELLS", "SP_WIDE", "SP_TROWS", "SP_TWIDE", "SP_FIN0", "SP_NFIN", "SPF_NPOSE"))
NRING, T0, MOUTHX, MOUTHY, FOOT, Z0, NZ = (of(n) for n in ("SP_NRING", "SP_T0", "SP_MOUTHX", "SP_MOUTHY", "SP_FOOT", "SP_Z0", "SP_NZ"))
SIDES = [(of("SP_UPL"), of("SP_ROWL"), of("SP_OFFL")), (of("SP_UPR"), of("SP_ROWR"), 0)]      # the left way and the right one: where the column's middle is once it is upright, the row over which that is, how far it is beside the ball under it
ENTRIES = 191, 254, 255                                          # the three that take turns: nobody else's, at either end
AWRY = 3                                                         # pixels a row of it may stand off the way the ball is carried (an image's straight piece of a bend)
LAG = 3, 0, 6, 4, 1, 7, 2, 5, 8, 3, 0, 4                         # how far each of twelve pixels across is ahead


def water(x, y):
    return ENTRIES[(y + LAG[x % 12]) % ROWS // 3]


def tile(foam):
    """ROWS lines of TWIDE addresses: the left edge of a row that begins at an address's pixel 1, 2, 3, and at its first; two of water; the right edge of one that begins at 0; water; the right edge
    of one that begins at 1, 2, 3 (its fifth). The outer two pixels are foam, and the water shows through here and there."""
    import numpy as np
    a = np.zeros((ROWS, 4 * TWIDE), np.uint8)

    def pixel(k, y):                                             # (a row's k-th)
        if 1 < k < WIDE - 2:
            return water(k, y)
        return foam if k in (0, WIDE - 1) or (y + k) % 3 else water(k + 5, y)
    first = {c: 4 * i - s for c, i, s in ((0, 0, 1), (1, 0, 2), (2, 0, 3), (T0, 0, 0), (4, 1, 0), (5, 2, 0), (T0 + 3, 3, 0), (7, 3, 0), (8, 4, 1), (9, 4, 2), (10, 4, 3))}
    for c, k0 in first.items():
        for y in range(ROWS):
            for p in range(4):
                k = k0 + p
                a[y, 4 * c + p] = pixel(k, y) if 0 <= k < WIDE and c != 7 else water(k, y)
    return a


def band(way, side):
    """{a line: the leftmost and the rightmost pixel the column may have there}, over the way a ball is carried on that side (0 the left one): under the ball where it leans, and then upright."""
    out, (up, row, off) = {}, SIDES[side]
    for (x0, y0), (x1, y1) in zip(way, way[1:]):
        for y in range(int(y0), int(y1) - 1, -1):
            r, x = y + FOOT, x0 + (x1 - x0) * min(1, max(0, (y0 - y) / max(1, y0 - y1)))
            if r < row:
                assert abs(x - up) <= 4, "at line %d the ball is at %d and the column at %d" % (y, x, up)
                out[r] = up - WIDE // 2, up + WIDE // 2 - 1
            else:
                a = 0 if x0 == x1 else AWRY
                l, h = int(x) + off - WIDE // 2 - a, int(x) + off + WIDE // 2 - 1 + a
                out[r] = min(l, out.get(r, (l, h))[0]), max(h, out.get(r, (l, h))[1])
    return out


def fins(plate, poses, ways):
    """[a flipper's (first line, the one past its last, [(first line, lines, their words)])]: of each pose, over the lines it has pixels in the column's upright place on its side, the
    pixels of the column's four addresses that are not its, a nibble an address, the first lowest."""
    import numpy as np
    out, bands = [], [band(w, s) for s, w in enumerate(ways)]
    for i, v in enumerate(poses):
        side = (FIN0 + i) & 1
        his = [q != plate for q in v[:NPOSE]]
        up, row, _ = SIDES[side]
        for y, (l, h) in bands[side].items():
            assert y < row or not any(m[y, l:h + 1].any() for m in his), "flipper %d is by a row that leans, %d" % (FIN0 + i, y)
        rec = []
        for m in his:
            w = m[:row, up - WIDE // 2:up + WIDE // 2]
            rows = np.nonzero(w.any(1))[0]
            assert len(rows)
            y0, h = int(rows[0]), int(rows[-1]) - int(rows[0]) + 1
            rec.append((y0, h, b"".join(struct.pack("<H", sum((not w[y, k]) << k for k in range(16))) for y in range(y0, y0 + h))))
        lo, hi = min(r[0] for r in rec), max(r[0] + r[1] for r in rec)
        assert Z0 <= lo and hi <= Z0 + NZ
        out.append((lo, hi, rec))
    return out


def rows_for(places):
    """[(rows, the first one's place)] for the plate: `places` are (address, addresses across, lines), 80 to a line, the ones to be had first first."""
    out = [(h, a + k) for a, w, h in places for k in range(0, w - CELLS + 1, CELLS)]
    assert len(out) <= NRING, "%d places for the plate, and ffvspout.inc has %d" % (len(out), NRING)
    return out


def block(at, foam, plate, poses, ways, places, blurs):
    """The bytes (ffvspout.inc SPB_*, SPF_*): the tile's place in VRAM is `at`; `ways` the left one and the right one."""
    ring = rows_for(places)
    total = sum(n for n, _ in ring)
    ring += [(0, 0)] * (NRING - len(ring))
    t = tile(foam)
    low = bytes(next(i for i, row in enumerate(reversed(v)) if sum(q != 255 for q in row) > 5) for v in blurs)      # (a blurred ball's frames: the lines under it that have no more than what it trails)
    assert len(low) == 24 and max(low) < 6
    pix = b"".join(bytes(t[:, p::4].reshape(-1)) for p in range(4))
    recs, datas = bytearray(), bytearray()
    first = 2 + 2 + 4 * NRING + NFIN * (4 + 6 * NPOSE) + len(low) + len(pix)
    for lo, hi, rec in fins(plate, poses, ways):
        recs += struct.pack("<HH", lo, hi)
        for y0, h, d in rec:
            k = datas.find(d)
            while k > 0 and k & 1:
                k = datas.find(d, k + 1)
            if k < 0:
                k = len(datas)
                datas += d
            recs += struct.pack("<HHH", y0, h, first + k)
    b = struct.pack("<HH", at, total) + b"".join(struct.pack("<HH", *v) for v in ring) + bytes(recs) + low + pix + bytes(datas)
    assert len(b) == first + len(datas)
    return b + bytes(len(b) & 1)
