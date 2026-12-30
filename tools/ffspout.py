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
NRING, LINE0 = of("SP_NRING"), of("SP_LINE0")
ENTRIES = 191, 254, 255                                          # the three that take turns: nobody else's, at either end
AWRY = 5                                                         # pixels a row of it may stand off the way the ball is carried (an image's straight piece of a bend)
LAG = 3, 0, 6, 4, 1, 7, 2, 5, 8, 3, 0, 4                         # how far each of the twelve pixels of its middle is ahead


def water(x, y):
    return ENTRIES[(y + LAG[x % 12]) % ROWS // 3]


def tile(foam):
    """ROWS lines of TWIDE addresses: the left edge where a row begins at an address's pixel 0, 1, 2, 3; three of water; the right edge of one that begins at 0, 1, 2, 3. The outer two
    pixels are foam, and the water shows through here and there."""
    import numpy as np
    a = np.zeros((ROWS, 4 * TWIDE), np.uint8)
    edge = lambda x, y, far: foam if (x == far or (y + x) % 3) else water(x + 5, y)                    # noqa: E731
    for y in range(ROWS):
        for s in range(4):
            for p in range(4):
                k = p - s                                        # (its first pixel is 0)
                a[y, 4 * s + p] = edge(k, y, 0) if 0 <= k < 2 else water(k + 7, y)
                k = (16 if s else 12) + p - s                    # (...and its last WIDE - 1: in its fifth address, or its fourth)
                a[y, 4 * (7 + s) + p] = edge(k, y, WIDE - 1) if WIDE - 2 <= k < WIDE else water(k + 3, y)
        a[y, 16:28] = [water(x, y) for x in range(12)]
    return a


def band(ways):
    """{a line: the leftmost and the rightmost pixel a row of the column may have there}, over the ways a ball is carried."""
    out = {}
    for p in ways:
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            for y in range(int(y1), int(y0) + 1):
                x = x0 + (x1 - x0) * (y0 - y) / max(1, y0 - y1)
                out.setdefault(y, []).append((int(x) - WIDE // 2 - AWRY, int(x) + WIDE // 2 + AWRY))
    return out


def fins(plate, poses, ways):
    """[a flipper's (first address, addresses, [(first line, lines, bytes a line, bytes)])], or None where no column comes by it."""
    import numpy as np
    b, out = band(ways), []
    for v in poses:
        his = [q != plate for q in v[:NPOSE]]
        cells = set()
        for m in his:
            for y, x in np.argwhere(m):
                for x0, x1 in b.get(int(y), ()):
                    if x0 <= x <= x1:
                        cells.add(int(x) // 4)
        if not cells:
            out.append(None)
            continue
        a0, n = min(cells), max(cells) - min(cells) + 1
        rec = []
        for m in his:
            w = m[:, 4 * a0:4 * (a0 + n)]
            rows = np.nonzero(w.any(1))[0]
            y0, h = (int(rows[0]), int(rows[-1]) - int(rows[0]) + 1) if len(rows) else (0, 0)
            s, d = (n + 1) // 2, b""
            for y in range(y0, y0 + h):
                nib = [sum((not w[y, 4 * c + p]) << p for p in range(4)) for c in range(n)] + [15]
                d += bytes(nib[2 * k] | nib[2 * k + 1] << 4 for k in range(s))
            rec.append((y0, h, s, d))
        out.append((a0, n, rec))
    return out


def rows_for(places):
    """[(rows, the first one's place)] for the plate: `places` are (address, addresses across, lines), 80 to a line, the ones to be had first first."""
    out = [(h, a + k) for a, w, h in places for k in range(0, w - CELLS + 1, CELLS)]
    assert len(out) <= NRING, "%d places for the plate, and ffvspout.inc has %d" % (len(out), NRING)
    return out


def block(at, foam, plate, poses, ways, places):
    """The bytes (ffvspout.inc SPB_*, SPF_*): the tile's place in VRAM is `at`."""
    ring = rows_for(places)
    total = sum(n for n, _ in ring)
    assert total >= 200, "the plate has %d rows" % total
    ring += [(0, 0)] * (NRING - len(ring))
    t = tile(foam)
    f = fins(plate, poses, ways)
    head = 2 + 2 + 4 * NRING + 2 * NFIN
    pix = b"".join(bytes(t[:, p::4].reshape(-1)) for p in range(4))
    recs, datas = bytearray(), bytearray()
    size = sum(2 + 6 * NPOSE for v in f if v)
    ptr = []
    for v in f:
        if v is None:
            v = 200, 0, [(0, 0, 0, b"")] * NPOSE                 # (one no column comes by: past every address)
            size += 2 + 6 * NPOSE
            f[f.index(None)] = v
    for a0, n, rec in f:
        ptr.append(head + len(pix) + len(recs))
        recs += bytes((a0, n))
        for y0, h, s, d in rec:
            k = datas.find(d) if d else 0
            if k < 0:
                k = len(datas)
                datas += d
            recs += struct.pack("<HBBH", y0, h, s, head + len(pix) + size + k)
    assert len(recs) == size
    b = struct.pack("<HH", at, total) + b"".join(struct.pack("<HH", *v) for v in ring) + b"".join(struct.pack("<H", v) for v in ptr) + pix + bytes(recs) + bytes(datas)
    return b + bytes(len(b) & 1)
