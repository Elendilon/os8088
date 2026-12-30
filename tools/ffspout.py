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
NCHG, FOOT = of("SPF_NCHG"), of("SP_FOOT")
NRING, T0, MOUTHX, MOUTHY = of("SP_NRING"), of("SP_T0"), of("SP_MOUTHX"), of("SP_MOUTHY")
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


def band(ways):
    """{a line: the leftmost and the rightmost pixel a row of the column may have there}, over the ways a ball is carried: it stands under that."""
    out = {}
    for p in ways:
        snap = lambda x: (int(x) - 6 + (p[-1][0] > 160) & ~3) + WIDE // 2      # noqa: B023, E731    (ffv_sp: upright it is on whole addresses, and stays on them till the ball is six pixels off)
        ax = None
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            up = abs(x1 - x0) * 8 < y0 - y1
            x0 = x0 if up or ax is None else ax                      # (out of where it stood)
            for y in range(int(y0), int(y1) - 1, -1):
                x = x0 + (x1 - x0) * min(1, max(0, (y0 - y) / max(1, y0 - y1)))
                if up:
                    ax = snap(x) if ax is None or abs(int(x) - ax) > 5 else ax
                    x, off = ax, 0
                else:
                    ax, off = None, AWRY
                out.setdefault(y + FOOT, []).append((int(x) - WIDE // 2 - off, int(x) + WIDE // 2 + (off or 3)))      # (five addresses are kept of a row, where it has four too)
    return out


def fins(plate, poses, ways, wrote):
    """[a flipper's (first address, addresses, [(first line, lines, bytes a line, bytes)], the line its changes are told from, {(a, b): (first line, lines)})], or None where no
    column comes by it. wrote[i](a, b): the rectangles (address, line, addresses, lines) that change from pose a to pose b writes on the glass."""
    import numpy as np
    b, out = band(ways), []
    for i, v in enumerate(poses):
        his = [q != plate for q in v[:NPOSE]]
        cells = set()
        for m in his:
            for y, x in np.argwhere(m):
                for x0, x1 in b.get(int(y), ()):
                    if x0 <= x <= x1:
                        cells |= {c for l, r in b[int(y)] if (l < 160) == (x0 < 160) for c in range(l // 4, r // 4 + 1)}   # (every one a column can be on there)
        if not cells:
            out.append(None)
            continue
        a0, n = min(cells), max(cells) - min(cells) + 1
        assert n <= 8, "flipper %d has %d addresses a column can be on, from %d" % (i + FIN0, n, a0)
        rec, lines, lo = [], {}, min(int(np.nonzero(m.any(1))[0][0]) for m in his) - 16
        for p in range(NCHG):
            for q in range(NCHG):
                bits = {}                                        # (a line: the record's addresses that are written, a bit each)
                for x, y0, w, h in wrote[i](p, q):
                    for y in range(y0, y0 + h):
                        v = sum(1 << c - a0 for c in range(max(x, a0), min(x + w, a0 + n)))
                        if v and y in b:
                            bits[y] = bits.get(y, 0) | v
                y0, h = (min(bits), max(bits) + 1 - min(bits)) if bits else (lo, 0)
                lines[p, q] = y0, h, bytes(bits.get(y, 0) for y in range(y0, y0 + h)) if p < NPOSE and q < NPOSE else None      # (one that comes or goes: all of them)
        whole = [v for y, k, _ in lines.values() if k for v in (y, y + k)]
        lines[NCHG, 0] = min(whole), max(whole) - min(whole), None
        for m in his:
            w = m[:, 4 * a0:4 * (a0 + n)]
            rows = np.nonzero(w.any(1))[0]
            y0, h = (int(rows[0]), int(rows[-1]) - int(rows[0]) + 1) if len(rows) else (0, 0)
            s, d = n // 2 + 1, b""
            for y in range(y0, y0 + h):
                nib = [sum((not w[y, 4 * c + p]) << p for p in range(4)) for c in range(n)] + [15] * 5
                d += bytes(nib[2 * k] | nib[2 * k + 1] << 4 for k in range(s))
            rec.append((y0, h, s, d))
        assert n <= 8 and all(0 <= y - lo < 256 and k < 256 for y, k, _ in lines.values()), (i, a0, n, lo, [(k, v[:2]) for k, v in lines.items()])
        out.append((a0, n, rec, lo, lines))
    return out


def rows_for(places):
    """[(rows, the first one's place)] for the plate: `places` are (address, addresses across, lines), 80 to a line, the ones to be had first first."""
    out = [(h, a + k) for a, w, h in places for k in range(0, w - CELLS + 1, CELLS)]
    assert len(out) <= NRING, "%d places for the plate, and ffvspout.inc has %d" % (len(out), NRING)
    return out


def block(at, foam, plate, poses, ways, places, wrote, blurs):
    """The bytes (ffvspout.inc SPB_*, SPF_*): the tile's place in VRAM is `at`."""
    ring = rows_for(places)
    total = sum(n for n, _ in ring)
    assert total == of("SP_PLACES"), "the plate has %d rows" % total
    ring += [(0, 0)] * (NRING - len(ring))
    t = tile(foam)
    f = fins(plate, poses, ways, wrote)
    low = bytes(next(i for i, row in enumerate(reversed(v)) if sum(q != 255 for q in row) > 5) for v in blurs)      # (a blurred ball's frames: the lines under it that have no more than what it trails)
    assert len(low) == 24 and max(low) < 6
    head = 2 + 2 + 4 * NRING + 2 * NFIN + len(low)
    pix = b"".join(bytes(t[:, p::4].reshape(-1)) for p in range(4))
    recs, datas = bytearray(), bytearray()
    f = [v or (200, 0, [(0, 0, 0, b"")] * NPOSE, 0, {}) for v in f]       # (one no column comes by: past every address)
    size = len(f) * (2 + 6 * NPOSE + 2 + 4 * (NCHG * NCHG + 1))
    ptr = []
    for a0, n, rec, lo, lines in f:
        ptr.append(head + len(pix) + len(recs))
        recs += bytes((a0, n))
        for y0, h, s, d in rec:
            k = datas.find(d) if d else 0
            if k < 0:
                k = len(datas)
                datas += d
            recs += struct.pack("<HBBH", y0, h, s, head + len(pix) + size + k)
        recs += struct.pack("<H", lo & 0xFFFF)
        for k in range(NCHG * NCHG + 1):
            y, h, d = lines.get(divmod(k, NCHG), (lo, 0, None))
            at_ = 0
            if d:
                at_ = datas.find(d)
                if at_ < 0:
                    at_ = len(datas)
                    datas += d
                at_ += head + len(pix) + size
            recs += struct.pack("<BBH", y - lo, h, at_)
    assert len(recs) == size
    b = struct.pack("<HH", at, total) + b"".join(struct.pack("<HH", *v) for v in ring) + b"".join(struct.pack("<H", v) for v in ptr) + low + pix + bytes(recs) + bytes(datas)
    return b + bytes(len(b) & 1)
