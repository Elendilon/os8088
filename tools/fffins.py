#!/usr/bin/env python3
"""A table's own flippers on the VGA, for its table tool (docs/FLIPPER-SPEC.md 119.4, 119.5): a
flipper's poses in as many bands as the table asks, its clean copy in bands too, each its own number
of poses, their changes as lists, and two pairs that take turns in one place of the store.

A whole picture a pose, the plate among them, in; the module's bytes out. THE CLEAN COPY IS THE PLATE,
so what the plate has is what costs least: a flipper that is always there is painted on the plate at rest,
and that pose is then a band of no lines; one that may be away has the plate for that pose.
tests/flipper/ff8table.py is the worked example. tools/ffk640.py's `banded` is the older shape (three bands, a
whole box clean), which 640K and ESCAPEMENT keep.
"""
import struct

import fftable as F

PER = 4                                            # pixels an address


def differs(a, b, box):
    """The addresses of a box where two whole pictures differ: [row][address]."""
    x, y, w, h = box
    d = (a[y:y + h, x * PER:(x + w) * PER] != b[y:y + h, x * PER:(x + w) * PER])
    return d.reshape(h, w, PER).any(2)


def bands(u, most):
    """The fewest addresses that hold every true one of u, in at most `most` bands of rows, each as narrow as its rows' own."""
    keep, F.RECT_COST = F.RECT_COST, (1, 0, 1)
    try:
        return F.change_rects([list(r) for r in u], most) or [(0, 0, 0, 0)]
    finally:
        F.RECT_COST = keep


def fin(name, pics, plate, most):
    """-> a flipper's record: its box (addresses, lines), its poses' rows (what a picture check reads), and its bands
    [(row, past, address, past)], the clean copy's and each pose's."""
    import numpy as np
    ys, xs = np.nonzero(np.any([p != plate for p in pics], axis=0))
    x0, x1, y0, y1 = int(xs.min()) // PER, int(xs.max()) // PER + 1, int(ys.min()), int(ys.max()) + 1
    box = x0, y0, x1 - x0, y1 - y0
    cut = lambda p: p[y0:y1, x0 * PER:x1 * PER]                                      # noqa: E731
    u = [differs(p, plate, box) for p in pics]
    b = [bands(v, most) for v in u]
    f = dict(name=name, x=x0, y=y0, w=x1 - x0, h=y1 - y0, data=[[bytes(r) for r in cut(p)] for p in pics], ground=[bytes(r) for r in cut(plate)],
             clean=bands(np.any(u, axis=0), most), bands=b, most=most,
             rows=[(q[0][0], q[-1][1]) if q[-1][1] else (255, 0) for q in b])       # (no lines: what joins to any)
    assert f["h"] <= F.A["FFV_R80N"] if "FFV_R80N" in F.A else f["h"] <= 75, "%s: a box of %d lines is over ffvga.asm's FFV_R80N" % (name, f["h"])
    for v, q in zip(u + [np.any(u, axis=0)], b + [f["clean"]]):
        for r, c in zip(*np.nonzero(v)):
            assert any(p0 <= r < p1 and q0 <= c < q1 for p0, p1, q0, q1 in q)
    return f


def parts(f):
    """Its bands in the store's order, the clean copy's and then each pose's: ((which, of it), addresses, their rows)"""
    for k, (box, q) in enumerate(zip([f["ground"]] + f["data"], [f["clean"]] + f["bands"])):
        for j, (y0, y1, x0, x1) in enumerate(q):
            yield (k, j), (y1 - y0) * (x1 - x0), [box[r][x0 * PER:x1 * PER] for r in range(y0, y1)]


def kept(f):
    """The rows the store has of one, in its order, but for what lies beside the compose buffer."""
    return [r for key, _, rows in parts(f) if key not in f.get("side", {}) for r in rows]


def size(f):
    return sum(n for key, n, _ in parts(f) if key not in f.get("side", {}))


def places(f, at):
    """Where each band is, from the store's first address, the flipper's own beginning at `at`: [[a band] the clean copy, pose 0 ..]."""
    out, side = [[] for _ in range(len(f["bands"]) + 1)], f.get("side", {})
    for key, n, _ in parts(f):
        out[key[0]].append(side.get(key, at) & 0xFFFF)
        at += n if key not in side else 0
    return out


def beside(fins, need, strips, store):
    """What does not fit the store: `need` addresses of these flippers' bands into the STRIPS beside the compose buffer - a table's loose
    things' cells are there too (81), so it says which: [(VRAM address, addresses)]. A band is one run of addresses, so any
    strip as long as it will do. -> {VRAM address: its rows}, and each record's `side`."""
    strips, out = [list(s) for s in strips], {}
    for n, i, key, rows in sorted(((n, i, key, rows) for i, f in enumerate(fins) for key, n, rows in parts(f) if n), key=lambda v: (-v[0], v[1:3])):
        s = min((s for s in strips if s[1] >= n), key=lambda s: s[1], default=None)
        if need <= 0 or s is None:
            continue
        fins[i].setdefault("side", {})[key] = s[0] - store
        out[s[0]] = rows
        s[0], s[1], need = s[0] + n, s[1] - n, need - n
    assert need <= 0, "the store is %d addresses short, and beside the compose buffer there is no strip for them" % need
    return out


def record(f, at):
    """What FFJF_ROWS points at: a pair of lines a pose (of the table's FFJ_NPOSE), the clean copy's record, the poses' (FFBD_*)."""
    A, b = F.A, bytearray()
    for k in range(F.NPOSE):
        b += bytes(f["rows"][k] if k < len(f["rows"]) else (0, 0))
    for q, p in zip([f["clean"]] + f["bands"], places(f, at)):
        e = bytearray(A["FFBD_B"] + f["most"] * A["FFBB_SIZE"])
        e[A["FFBD_N"]] = len(q)
        for j, ((y0, y1, x0, x1), a) in enumerate(zip(q, p)):
            struct.pack_into("<BBBBH", e, A["FFBD_B"] + j * A["FFBB_SIZE"], x0, y0, x1 - x0, y1 - y0, a)
        b += e
    return bytes(b)


def changes(f, at):
    """Its changes of pose: {(a, b): [change_lists' rows]}. Every address a and b differ in once, from b's own band where it
    is in one, else from the clean copy's."""
    w, h, out, src = f["w"], f["h"], {}, places(f, at)
    get = lambda box, r, c: box[r][c * PER:c * PER + PER]                                # noqa: E731
    for a in range(len(f["data"])):
        for b in range(len(f["data"])):
            if a == b:
                continue
            u = [[get(f["data"][a], r, c) != get(f["data"][b], r, c) for c in range(w)] for r in range(h)]
            got, new = [], f["bands"][b]

            def cover(y0, y1, x0, x1, from_, stride):
                part = [u[r][x0:x1] for r in range(y0, y1)]
                if x1 > x0 and any(map(any, part)):
                    for p0, p1, q0, q1 in F.cover_rects(part):
                        got.append((x0 + q0, y0 + p0, q1 - q0, p1 - p0, from_ + p0 * stride + q0, stride, f["x"], f["y"]))
            for (y0, y1, x0, x1), p in zip(new, src[b + 1]):
                cover(y0, y1, x0, x1, p, x1 - x0)
            ends = sorted({v for q in new for v in q[:2]})
            for (y0, y1, x0, x1), p in zip(f["clean"], src[0]):       # (each clean band, cut where the pose's bands begin and end)
                cuts = [y0] + [v for v in ends if y0 < v < y1] + [y1]
                for c0, c1 in zip(cuts, cuts[1:]):
                    q = next((q for q in new if q[0] <= c0 < q[1]), None)
                    for l, r in ((x0, x1),) if q is None else ((x0, min(x1, q[2])), (max(x0, q[3]), x1)):
                        cover(c0, c1, l, r, p + (c0 - y0) * (x1 - x0) + l - x0, x1 - x0)
            seen = [[0] * w for _ in range(h)]
            for x, y, dx, dy, *_ in got:
                for r in range(y, y + dy):
                    for c in range(x, x + dx):
                        seen[r][c] += 1
            assert all(seen[r][c] == 1 if u[r][c] else seen[r][c] < 2 for r in range(h) for c in range(w)), (f["name"], a, b)
            out[a, b] = got
    return out


def change_table(fins, at):
    """Every flipper's changes as the module reads them (fftable.change_lists): (bytes, copies)."""
    got = [changes(f, p) for f, p in zip(fins, at)]
    return F.change_lists(len(fins), lambda i, a, b: got[i].get((a, b), []))


# --------------------------------------------------------------------------
# two pairs in one place (FLIPPER-SPEC 119.5; apps/flipper/ffturn.inc)
# --------------------------------------------------------------------------
RUN = 64                                           # addresses a run (TURN_RUN is its four planes' bytes)


def laid(fins, turns):
    """Where each flipper's part of the store begins, and how many addresses there are: the first ones one after another, then the
    LAST `turns` of them in two halves that begin at the same place, which is made whole runs."""
    at, end = [], 0
    for f in fins[:len(fins) - turns]:
        at.append(end)
        end += size(f)
    if turns:
        half, most = turns // 2, 0
        for q in (fins[-turns:-half], fins[-half:]):
            p = end
            for f in q:
                at.append(p)
                p += size(f)
            most = max(most, -(-(p - end) // RUN) * RUN)
        end += most
    return at, end


def turn_list(top, low, base, dst):
    """The four as ffturn.inc reads them (FFTN_*): where each pair's runs are and how many, where in VRAM they go, the view's lines
    with neither in it, and the runs a picture of each is read from: the clean copy's and each pose's own, first and one past."""
    import struct
    A, n = F.A, [len(runs(q)[0]) // (RUN * PER) for q in (top, low)]
    assert max(n) <= A["FFTN_MOST"]
    last, first = max(q["y"] + q["h"] for q in top), min(q["y"] for q in low)
    assert first - last > 200 + 32, "a view has both pairs, or nearly"
    b = struct.pack("<7H", base, n[0], base + len(runs(top)[0]), n[1], dst, last, first - 200)
    for pair in (top, low):
        at = 0
        for f in pair:
            own = {}
            for (k, _), size_, rows in parts(f):
                if (k, _) not in f.get("side", {}):
                    if size_:
                        own.setdefault(k, [at // RUN, 0])[1] = -(-(at + size_) // RUN)
                    at += size_
            assert len(f["data"]) <= A["FFTN_NP"]
            b += bytes(v for k in range(A["FFTN_NP"] + 1) for v in own.get(k, (0, 0)))
    assert len(b) == A["FFTN_SIZE"]
    return b


def flat(rows):
    b = b"".join(rows)
    return b + bytes(-len(b) % (RUN * PER))


def runs(fins):
    """A half's part of the store as RAM has it: a run after a run, each plane after plane. -> (bytes, how many)"""
    b, out = flat([r for f in fins for r in kept(f)]), bytearray()
    for i in range(0, len(b), RUN * PER):
        for p in range(PER):
            out += b[i + p:i + RUN * PER:PER]
    return bytes(out), len(b) // (RUN * PER)
