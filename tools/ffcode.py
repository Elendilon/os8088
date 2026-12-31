#!/usr/bin/env python3
"""Floppy Flipper's packer for 8086 CODE, and one module told as its difference from another
(docs/FLIPPER-SPEC.md 126.16; apps/flipper/ffcode.inc unpacks both). FLIPPER.O88's parts go through it
(os88pkg.py --part-packer); a table's file is tools/ffpack.py's.

    python3 tools/ffcode.py --selfcheck BUILD       every part packed and unpacked, by the reference

A CODE STREAM is tools/ffpack.py's, with four tables more. Its symbols are matches, as there, and INSTRUCTIONS:
an opcode by table A, then the bytes that belong to it, each by the table of what it is. So a byte is
looked for among its like: 7.3 bits a byte are 6.2.

    byte 1                  (a stream of ffpack.py's begins with 9 or more)
    word z, word n          the stream's bytes, with this; the output's, without the hole
    word h                  the hole's place: zeros up to where what is behind it ends the output
    byte k                  offsets with a code
    8 bytes six times       the first code of each length: MR, B, HI, LO, A and table B's
    k words                 the offsets, negated
    the six tables, in that order: MR the byte behind an opcode; B a byte's constant or displacement, and a constant's
                            or a call's high byte; HI an address's high byte; LO a word's low byte, and a short jump's
    symbols                 until n bytes are made
    PAD bytes               so that no symbol begun before them reads past the end

What an opcode has behind it is `KINDS`; behind the byte that follows it, what that byte says. A match may end inside an
instruction: what comes then is taken for an opcode, on both sides alike.

A stream is unpacked in the output's own place, out of the hole: at its end (on a 512-byte line) the tables, before them
256 bytes of KINDS, before those the stream, moved there. `check` does it as the 8088 does.

A DIFFERENCE is a code stream (module C), and behind it

    word d0, word d1        where C is unpacked to, in the output's place, and where the lists are
    a stream of ffpack.py's the CODE that makes the module, apps/flipper/ffdiff.asm (it is there once, in the output's own
                            place, and no byte of the spine), and the lists: three words, where the
                            blocks and the places begin (from here), and how many addresses there are;
                            the shifts, words (from, shift), rising from (0, 0), and 0FFFFh; the addresses;
                            the places; the blocks

THE BLOCKS: count i and i bytes that are new, count s of C's bytes to pass over, count n of C's bytes to take; n = 0 ends it.
(A count: a byte, or from 0E0h on, 5 bits high and a byte.)
THE ADDRESSES are where a word of C's says one, and it has moved: a byte each, how far on behind the last (255: and
no address there). An address has moved by the last shift that is not from above it.
THE PLACES, a byte each, how far on (6 bits), and what (2): 1 a call's or a jump's distance, to a place that has moved, 2 a byte
that is another one (it follows), 3 nothing, only on, 0 no more.
"""
import argparse
import difflib
import hashlib
import struct
import subprocess
import sys
import tempfile
from functools import lru_cache
from operator import add
from pathlib import Path

import ffpack as F

MR, B, HI, LO = range(4)
ORDER = (MR, B, HI, LO)
FIELD = 215                     # clocks: a byte behind an opcode
LIT = 175                       # ...an opcode
MATCH = 480
PAD = 12
ROOM = 5 * 512                  # the tables, and
KROOM = 256
K_MR, K_LO, K_B, K_AD, K_F6 = 1, 2, 4, 8, 16


# --------------------------------------------------------------------------
# what is behind an opcode
# --------------------------------------------------------------------------
# (kind, how many opcodes), from 40h on; the 64 before them are eight times ROW
ROW = [(K_MR, 4), (K_B, 1), (K_LO | K_B, 1), (0, 2)]
RUNS = [(0, 48), (K_LO, 16), (K_MR | K_B, 1), (K_MR | K_LO | K_B, 1), (K_MR | K_B, 2), (K_MR, 12), (0, 16),
        (K_AD, 4), (0, 4), (K_B, 1), (K_LO | K_B, 1), (0, 6), (K_B, 8), (K_LO | K_B, 8),
        (0, 2), (K_LO | K_B, 1), (0, 1), (K_MR, 2), (K_MR | K_B, 1), (K_MR | K_LO | K_B, 1), (0, 8),
        (K_MR, 4), (0, 12), (K_LO, 4), (K_B, 4), (K_LO | K_B, 2), (0, 1), (K_LO, 1), (0, 10),
        (K_MR | K_B | K_F6, 1), (K_MR | K_LO | K_B | K_F6, 1), (0, 6), (K_MR, 2)]
KINDS = [k for k, n in ROW * 8 + RUNS for _ in range(n)]
assert len(KINDS) == 256


def behind(src, i):
    """The bytes behind the opcode at i: [(its table, its place)]; None where the end cuts them."""
    out, k, p = [], KINDS[src[i]], i + 1
    if k & K_MR:
        out.append((MR, p))
        if p >= len(src):
            return None
        m = src[p]
        p += 1
        if k & K_F6 and m & 0x30:
            k = 0
        if m < 0xC0:
            d = (LO, HI) if m & 0x80 or m & 0xC7 == 6 else (B,) if m & 0x40 else ()
            for t in d:
                out.append((t, p))
                p += 1
    for bit, t in ((K_LO, LO), (K_B, B), (K_AD, LO), (K_AD, HI)):
        if k & bit:
            out.append((t, p))
            p += 1
    return out if p <= len(src) else None


# --------------------------------------------------------------------------
# the parse: ffpack.py's, an instruction a step where it has a literal
# --------------------------------------------------------------------------
def parse(m, la, own, lb, lt, ops):
    np, src, n, c = m.np, m.src, m.n, F.CLOCKS
    B2, C2, INF = F.B2, F.C2, F.INF
    ra, rl = la.get(F.RAW, 10) * B2 + 8 * B2 + c["raw"] * C2, la.get(F.LONG, 10) * B2 + 8 * B2 + c["long"] * C2
    lit = [(la[s] * B2 if s in la else ra) + LIT * C2 for s in range(256)]
    tl = [[(t[s] * B2 if s in t else t.get(F.RAW, 10) * B2 + 8 * B2 + c["raw"] * C2) + FIELD * C2 for s in range(256)] for t in lt]
    lens = np.array([(la[F.LEN + v] * B2 if F.LEN + v in la else rl) + (MATCH + c["byte"] * v) * C2 for v in range(2, F.TOPLEN + 1)], np.int64)
    esc = lb.get(255, 10) * B2 + 8 * B2 + c["high"] * C2
    high = np.array([lb[h] * B2 if h in lb and h != 255 else esc for h in range(256)], np.int64) + 8 * B2 + c["high"] * C2
    offc = np.where(m.near > 0, high[m.near >> 8], INF)
    pick = m.near.copy()
    r = m.runs(own)
    code = [lb[256 + k] * B2 for k in range(len(own))]
    for k in sorted(range(len(own)), key=lambda k: -code[k]):
        for v in range(2, F.TOPLEN + 1):
            w = np.nonzero((r[k] >= v) & (offc[v - 2] >= code[k]))[0]
            if not len(w):
                break
            offc[v - 2, w] = code[k]
            pick[v - 2, w] = own[k]
    many = (offc < INF).sum(0)
    offc += lens[:, None]
    rows, many = offc.T.tolist(), many.tolist()
    longs = {}
    for p, (got, d) in m.far.items():
        longs[p] = [(int(high[d >> 8]), got, d)]
    for k in range(len(own)):
        for p in np.nonzero(r[k] > F.TOPLEN)[0].tolist():
            longs.setdefault(p, []).append((code[k], int(r[k, p]), own[k]))
    best, step, off = [0] * (n + F.TOPLEN + 2), [1] * n, [0] * n
    wide, fixed = rl + 16 * B2 + c["high"] * C2, MATCH * C2
    for i in range(n - 1, -1, -1):
        if ops[i] is None:
            b = INF                                 # (an instruction the end cuts)
        else:
            step[i] = 1 + len(ops[i])
            b = lit[src[i]] + best[i + step[i]]
            for t, p in ops[i]:
                b += tl[t][src[p]]
        w = many[i]
        if w:
            ways = list(map(add, rows[i][:w], best[i + 2:i + 2 + w]))
            v = min(ways)
            if v < b:
                b = v
                step[i] = k = ways.index(v) + 2
                off[i] = -k
        for oc, got, d in longs.get(i, ()):
            v = oc + fixed + (la[F.LEN + got] * B2 if got <= F.TOP and F.LEN + got in la else rl if got < 256 else wide) + F.copy(got) * C2 + best[i + got]
            if v < b:
                b, step[i], off[i] = v, got, d
        best[i] = b
    assert best[0] < INF, "the end cuts an instruction, and no match has it"
    out, i = [], 0
    while i < n:
        k, d = step[i], off[i]
        out.append((i, k, int(pick[k - 2, i]) if d < 0 else d))
        i += k
    return out


def plan(src, way, ops):
    lits, lens, offs, ts = {}, {}, {}, [{} for _ in ORDER]
    for i, k, o in way:
        if o:
            lens[k] = lens.get(k, 0) + 1
            offs[o] = offs.get(o, 0) + 1
            continue
        lits[src[i]] = lits.get(src[i], 0) + 1
        for t, p in ops[i]:
            ts[t][src[p]] = ts[t].get(src[p], 0) + 1
    return (F.plan_a(lits, lens),) + tuple(F.plan_b(offs)) + ([F.plan_a(t, {}) if t else {0: 1, 1: 1} for t in ts],)


def write(src, way, ops, hole, la, own, lb, lt):
    out = F.Bits()
    for ls in lt + [la, lb]:
        for v in F.firsts(ls):
            out.put(v, 8)
    for o in own:
        out.put(-o & 0xFFFF, 16)
    for ls, n in [(t, 512) for t in lt + [la]] + [(lb, 256 + len(own))]:
        for v, k in F.table_nibbles(ls, n):
            out.put(v, k)
    ca, cb, ct = F.codes(la), F.codes(lb), [F.codes(t) for t in lt]
    at = {o: 256 + i for i, o in enumerate(own)}

    def byte(c, v):
        if v in c:
            out.put(*c[v])
        else:
            out.put(*c[F.RAW])
            out.put(v, 8)
    for i, v, o in way:
        if not o:
            byte(ca, src[i])
            for t, p in ops[i]:
                byte(ct[t], src[p])
            continue
        if v <= F.TOP and F.LEN + v in ca:
            out.put(*ca[F.LEN + v])
        else:
            out.put(*ca[F.LONG])
            out.put(v if v < 256 else 0, 8)
            if v > 255:
                out.put(v, 16)
        if o in at:
            out.put(*cb[at[o]])
            continue
        h = o >> 8
        if h in cb and h != 255:
            out.put(*cb[h])
        else:
            out.put(*cb[255])
            out.put(h, 8)
        out.put(o & 255, 8)
    z = out.done() + bytes(PAD)
    return struct.pack("<BHHHB", 1, len(z) + 8, len(src), hole, len(own)) + z


def pack(body, room, before=b""):
    """`body` as a code stream, to be unpacked in `room` bytes, with `before` before them (ffpack.py's). The longest run of
    zeros is the hole, where the room has too little behind the body."""
    body = bytes(body)
    src, hole = body.rstrip(b"\0"), 0
    hole = len(src)
    if room - len(src) < ROOM + KROOM + 511 + 8:
        at, n = max(((i, n) for i, n in zeros(src)), key=lambda t: t[1])
        assert room == len(body) and not len(body) - len(src), "the room is all the body's"
        src, hole = src[:at] + src[at + n:], at
    else:
        # (an instruction the end would cut has its last bytes made too, zeros, in the room there is)
        i = 0
        while i < len(src):
            q = behind(src + bytes(8), i)
            i += 1 + len(q)
        src += bytes(i - len(src))
        hole = len(src)
    m, ops = F.Matches.behind(before, src) if before else F.Matches(src), [behind(src, i) for i in range(len(src))]
    la = {s: 6 for s in range(256)}
    la.update({F.LEN + v: 6 for v in range(2, 34)})
    own, lb, lt = [], {h: 6 for h in range(256)}, [{s: 6 for s in range(256)} for _ in ORDER]
    got = None
    for _ in range(F.ROUNDS):
        way = parse(m, la, own, lb, lt, ops)
        la, own, lb, lt = plan(src, way, ops)
        z = write(src, way, ops, hole, la, own, lb, lt)
        w = len(z) * F.BYTE + clocks(way, ops)
        if got is None or w < got[0]:
            got = w, z
        else:
            break
    return got[1]


def clocks(way, ops):
    return sum(MATCH + F.copy(k) if o else LIT + FIELD * len(ops[i]) for i, k, o in way)


def zeros(b):
    i = 0
    while i < len(b):
        if b[i]:
            i += 1
            continue
        j = i
        while j < len(b) and not b[j]:
            j += 1
        yield i, j - i
        i = j


# --------------------------------------------------------------------------
# the reference unpacker, in the output's own place
# --------------------------------------------------------------------------
def over(mem, at, di, room):
    """The code stream at mem[at:], unpacked to mem[di:di + room], as apps/flipper/ffcode.inc does it. Every
    byte that is read must be as it was written: ValueError where it is not."""
    one, z, n, hole, k = struct.unpack_from("<BHHHB", mem, at)
    assert one == 1
    top = (di + room - ROOM) & ~511
    end = top - KROOM
    put = end - z
    if put < di or di + n + 8 > end or put > at and at + z > put:
        raise ValueError("no room")
    s = bytes(mem[at:at + z])
    mem[put:end] = s
    mem[end:di + room] = b"\xEE" * (di + room - end)
    bit = 8 * 8

    def bits(v):
        nonlocal bit
        x = int.from_bytes(s[bit >> 3:(bit >> 3) + 4], "little") >> (bit & 7) & (1 << v) - 1
        bit += v
        return x

    def table(count, first):
        ls, i = {}, 0
        while i < count:
            v = bits(4)
            if v == 15:
                i += 8 + bits(8)
            elif v > 8:
                i += v - 7
            else:
                if v:
                    ls[i] = v
                i += 1
        assert i == count and first == F.firsts(ls)
        look = [None] * 256
        for sy, (c, l) in F.codes(ls).items():
            for j in range(c, 256, 1 << l):
                look[j] = sy, l
        return look

    def symbol(look):
        nonlocal bit
        sy, l = look[bits(8)]
        bit += l - 8
        return sy
    first = [bytes(bits(8) for _ in range(8)) for _ in range(6)]
    own = [-bits(16) & 0xFFFF for _ in range(k)]
    tabs = [table(512, f) for f in first[:5]]
    tb, a = table(256 + k, first[5]), tabs[4]
    p, last = di, di + n

    def store(b):
        nonlocal p
        if p >= put + (bit >> 3):
            raise ValueError("the output is over the stream at %d" % p)
        mem[p] = b
        p += 1

    def byte(look):
        v = symbol(look)
        v = v if v < F.RAW else bits(8)
        store(v)
        return v
    while p < last:
        assert bit >> 3 <= z - PAD
        y = symbol(a)
        if y <= F.RAW:
            y = y if y < F.RAW else bits(8)
            store(y)
            q = KINDS[y]
            if q & K_MR:
                v = byte(tabs[MR])
                if q & K_F6 and v & 0x30:
                    q = 0
                if v < 0xC0:
                    if v & 0x80 or v & 0xC7 == 6:
                        byte(tabs[LO])
                        byte(tabs[HI])
                    elif v & 0x40:
                        byte(tabs[B])
            if q & K_LO:
                byte(tabs[LO])
            if q & K_B:
                byte(tabs[B])
            if q & K_AD:
                byte(tabs[LO])
                byte(tabs[HI])
            continue
        v = y - F.LEN
        if y == F.LONG:
            v = bits(8) or bits(16)
        o = symbol(tb)
        if o > 255:
            o = own[o - 256]
        else:
            o = (bits(8) if o == 255 else o) << 8
            o |= bits(8)
        assert v > 1 and o and p - o >= 0 and p + v <= last
        for _ in range(v):
            store(mem[p - o])
    assert p == last and bit + 7 >> 3 == z - PAD, (p, last, bit, z)
    tail = n - hole
    mem[di + room - tail:di + room] = bytes(mem[last - tail:last])
    mem[di + hole:di + room - tail] = bytes(room - tail - hole)


# --------------------------------------------------------------------------
# a module as its difference from another
# --------------------------------------------------------------------------
W = lambda b, p: b[p] | b[p + 1] << 8                # noqa: E731
HEAD = 0x42                     # a module's header (FFM_*): words, then its code


def instructions(b):
    """[(its place, its bytes without what its addresses are, [(a word's place, is it a distance)])] from HEAD on."""
    out, i = [], HEAD
    while i < len(b):
        q, ws, key, p = behind(b, i) or [], [], [b[i]], i + 1
        j = 0
        while j < len(q):
            t, p = q[j]
            two = t == LO and j + 1 < len(q) and q[j + 1][0] in (HI, B) and q[j + 1][1] == p + 1
            if two:
                ws.append((p, b[i] in (0xE8, 0xE9)))
                key.append("w")
            else:
                key.append(b[p])
            j += 1 + two
        n = 1 + len(q)
        out.append((i, tuple(key), ws))
        i += n
    out.append((len(b), None, []))
    return out


def shifts(pairs):
    """{address: {what it became: uses}} -> [(from, shift)], the fewest bytes: a shift is 3, an address it misses 3."""
    cur = {0: (0, None)}
    for w in sorted(pairs):
        uses = sum(pairs[w].values())
        sh = {(v - w) & 0xFFFF: c for v, c in pairs[w].items()}
        low = min(cur.items(), key=lambda t: (t[1][0], t[0]))
        new = {}
        for s in sorted(set(cur) | set(sh)):
            a = cur.get(s)
            if a is None or a[0] > low[1][0] + 3:
                a = low[1][0] + 3, (w, s, low[1][1])
            new[s] = a[0] + 3 * (uses - sh.get(s, 0)), a[1]
        cur = new
    p, out = min(cur.items(), key=lambda t: (t[1][0], t[0]))[1][1], []
    while p:
        out.append(p[:2])
        p = p[2]
    return out[::-1]


def moved(sh, a):
    s = 0
    for f, d in sh:
        if f > a:
            break
        s = d
    return (a + s) & 0xFFFF


def count(v):
    assert v < 0x2000
    return bytes([v]) if v < 0xE0 else bytes([0xE0 | v >> 8, v & 255])


@lru_cache(None)
def maker():
    """apps/flipper/ffdiff.asm, assembled."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["nasm", "-f", "bin", "-w+error", "-o", d + "/x", str(MAKER)], check=True)
        return Path(d + "/x").read_bytes()


MAKER = Path(__file__).resolve().parents[1] / "apps/flipper/ffdiff.asm"
LEAST = 6                       # fewer bytes than this in a row are not taken from C


def lists(c, h):
    """What makes h of c: the lists' bytes."""
    ic, ih = instructions(c), instructions(h)
    same = difflib.SequenceMatcher(None, [t[1] for t in ic[:-1]], [t[1] for t in ih[:-1]], autojunk=False)
    blocks, words, pairs = [[0, 0, HEAD]], [(p, p, False) for p in range(8, HEAD, 2)], {}
    for i, j, k in same.get_matching_blocks():
        n = ic[i + k][0] - ic[i][0]
        if not k or n < LEAST:
            continue
        blocks.append([ic[i][0], ih[j][0], n])
        words += [(p, q, d) for t in range(k) for (p, d), (q, _) in zip(ic[i + t][2], ih[j + t][2])]
    ref = []
    for p, q, far in words:
        w, v = W(c, p), W(h, q)
        if w == v:
            continue
        if far:
            w, v = (w + p + 2) & 0xFFFF, (v + q + 2) & 0xFFFF
        ref.append((p, q, far, w, v))
        pairs.setdefault(w, {}).setdefault(v, 0)
        pairs[w][v] += 1
    sh = shifts(pairs)
    # the blocks' bytes as they come out, and what is still another byte
    place = {p: 1 if far else 0 for p, q, far, w, v in ref if moved(sh, w) == v}
    new = {}
    for a, b, n in blocks:
        got = bytearray(c[a:a + n])
        for p in range(a, a + n - 1):
            if p in place:
                w = W(c, p)
                v = (moved(sh, (w + p + 2) & 0xFFFF) - (p + b - a + 2)) & 0xFFFF if place[p] else moved(sh, w)
                struct.pack_into("<H", got, p - a, v)
        new.update({a + i: h[b + i] for i in range(n) if got[i] != h[b + i]})
    ad, at = bytearray(), 0
    for p in sorted(p for p, t in place.items() if not t):
        ad += b"\xFF" * ((p - at) // 255) + bytes([(p - at) % 255])
        at = p + 2
    at, pl = 0, bytearray()
    for p, t in sorted([(p, 1) for p, t in place.items() if t] + [(p, 2) for p in new]):
        gap = p - at
        pl += bytes([63 << 2 | 3]) * (gap // 63) + bytes([gap % 63 << 2 | t])
        if t == 2:
            pl.append(new[p])
        at = p + 3 - t
    pl += bytes([63 << 2 | 3]) * ((len(c) - at) // 63 + 1) + b"\0"      # (the end: behind all of C)
    bl, ci, hi = bytearray(), 0, 0
    for a, b, n in blocks:
        assert a >= ci and b >= hi
        bl += count(b - hi) + h[hi:b] + count(a - ci) + count(n)
        ci, hi = a + n, b + n
    bl += count(len(h) - hi) + h[hi:] + count(0) + count(0)
    s = b"".join(struct.pack("<HH", *t) for t in [(0, 0)] + sh) + b"\xFF\xFF"
    n = 6 + len(s) + len(ad)
    return struct.pack("<HHH", n + len(pl), n, sum(not t for t in place.values())) + s + bytes(ad) + bytes(pl) + bytes(bl)


def apply(mem, d0, d1, room):
    """The lists at mem[d1:] done to C at mem[d0:], into mem[0:room], as ffdiff.asm does it. (What it writes over must
    have been read: `diff` holds the bytes to the module's.)"""
    assert mem[d1:d1 + len(maker())] == maker()
    d1 += len(maker())
    si, pl, n = d1 + W(mem, d1), d1 + W(mem, d1 + 2), W(mem, d1 + 4)
    sh, p = [], d1 + 6
    while W(mem, p) != 0xFFFF:
        sh.append((W(mem, p), W(mem, p + 2)))
        p += 4
    p, di = p + 2, d0
    assert d0 >= 512
    while n:
        di += mem[p]
        if mem[p] < 255:
            struct.pack_into("<H", mem, di, moved(sh, W(mem, di)))
            di, n = di + 2, n - 1
        p += 1
    p, di = pl, d0
    while mem[p]:
        di += mem[p] >> 2
        if mem[p] & 3 == 1:
            struct.pack_into("<H", mem, di, moved(sh, (W(mem, di) + di - d0 + 2) & 0xFFFF))
            di += 2
        elif mem[p] & 3 == 2:
            di, p = di + 1, p + 1
        p += 1
    di, cp, at, kind = 0, d0, d0, None

    def cnt():
        nonlocal si
        v = mem[si]
        si += 1
        if v >= 0xE0:
            v = (v & 31) << 8 | mem[si]
            si += 1
        return v

    def nxt():
        nonlocal pl, at, kind
        while True:
            v = mem[pl]
            pl += 1
            at += v >> 2
            kind = v & 3
            if kind < 3:
                return
    nxt()
    while True:
        for _ in range(cnt()):
            mem[di] = mem[si]
            di, si = di + 1, si + 1
        cp += cnt()
        n = cnt()
        if not n:
            break
        by = di - cp
        for _ in range(n):
            mem[di] = mem[cp]
            di, cp = di + 1, cp + 1
        while at < cp:
            q = at + by
            if kind == 2:
                mem[q] = mem[pl]
                pl += 1
                at += 1
            else:
                struct.pack_into("<H", mem, q, (W(mem, q) - q - 2) & 0xFFFF)
                at += 2
            nxt()
    mem[di:room] = bytes(room - di)


def diff(zc, c, h):
    """h's stream behind c's, zc: to be read together."""
    x = maker() + lists(c.rstrip(b"\0"), h.rstrip(b"\0"))
    d1 = len(h) - len(x)
    d0 = d1 - len(c.rstrip(b"\0"))
    assert d0 > 0
    return zc + struct.pack("<HH", d0, d1) + F.pack(x)


# --------------------------------------------------------------------------
# what os88pkg.py asks for
# --------------------------------------------------------------------------
def unpack(z, n, apart=False):
    """The n bytes of a part's stream, unpacked in place: it lies at the end of the output's (or, `apart`, elsewhere, as what
    "Reload tables" keeps does)."""
    if z[0] != 1:
        return F.unpack(z, n)
    gap = 70000 if apart else 0
    mem = bytearray(b"\xDD" * (n + gap + len(z)))
    at = n + gap if apart else n - len(z)
    mem[at:at + len(z)] = z
    zc = W(z, 1)
    if zc == len(z):
        over(mem, at, 0, n)
        return bytes(mem[:n])
    d = at + zc
    d0, d1 = W(z, zc), W(z, zc + 2)
    over(mem, at, d0, n - (len(z) - zc) - d0)
    if mem[d:d + len(z) - zc] != z[zc:]:
        raise ValueError("the lists' stream is gone")
    mem[d1:n] = F.unpack(z[zc + 4:], n - d1)       # (over itself: ffpack.py's `ahead`)
    apply(mem, d0, d1, n)
    return bytes(mem[:n])


def ahead(z, n):
    """0: it can be unpacked in place."""
    if z[0] != 1:
        return F.ahead(z, n)
    try:
        unpack(z, n)
    except ValueError:
        return 1
    return 0


SELF = hashlib.sha256(Path(__file__).read_bytes() + MAKER.read_bytes() + F.SELF).digest()


def kept(where, make, *what):
    """make(), kept in `where` by what goes in and by this file."""
    at = Path(where) / "ffpack" / hashlib.sha256(SELF + b"".join(hashlib.sha256(w).digest() for w in what)).hexdigest()
    if not at.exists():
        at.parent.mkdir(parents=True, exist_ok=True)
        at.write_bytes(make())
    return at.read_bytes()


OF = {3: 2}                     # the Hercules's module is told by the CGA's, the row before it


def part(body, where, row=None, bodies=None):
    """tools/os88pkg.py --part-packer's: (a part's stream, how many of its first bytes are the last row's own stream)."""
    if row in OF:
        c = bodies[OF[row]]
        zc = part(c, where)[0]
        return kept(where, lambda: diff(zc, c, body), zc, c, body), len(zc)
    return kept(where, lambda: pack(body, len(body)), body), 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("build", nargs="?", default="build", type=Path)
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    names = ["ffeng", "ffvga", "ffcga", "ffherc", "ffshell"]
    bodies = [(a.build / (n + ".bin")).read_bytes() for n in names]
    for i, n in enumerate(names):
        z, old = part(bodies[i], a.build, i, bodies)
        assert unpack(z, len(bodies[i])) == bodies[i] == unpack(z, len(bodies[i]), True)
        print("ffcode: %-7s %6d -> %6d%s" % (n, len(bodies[i]), len(z) - old, " behind the last one's" if old else ""))


if __name__ == "__main__":
    sys.exit(main())
