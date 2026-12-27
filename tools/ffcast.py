#!/usr/bin/env python3
"""Floppy Flipper's CAST on the VGA (FLIPPER-SPEC 121): what stands in one place and changes its
picture, as apps/flipper/ffcast.inc reads it from RAM (FFC_CAST; ffabi.inc FFCB_* is the layout).

    python3 tools/ffcast.py --selfcheck [--break]   EIGHT WAYS' own cast cut, packed, read back
                                                    and changed from every pose to every other

A table's tool:  box = Box("face", [plate with pose 0, plate with pose 1, ...], sprite=None)
                 blocks = build([box, ...], second=(where, how many bytes))
                 checked(boxes, blocks, others)     # raises on any address that is not right
Each pose is the WHOLE TABLE, lines x 320 palette indices, as it is to be on the glass with the
box in that pose and all else as the plate has it; pose 0 is the plate itself.

How a box is cut. An address (four pixels) shows, over the poses, some of them alike: which are
alike is its KIND. Addresses of one kind can be one PIECE and nothing is ever written that
is as it should be; pieces of few addresses cost more than they save, so the two that cost least
together are joined, and again, inside a band of lines (BAND), up to MAXA addresses. A piece keeps
each different picture of itself once.

A picture is written in passes: every address its commonest colour on all four planes at once, then
for each plane the pixels that are another. TIMES are the tower's own, by MartyPC (121.6)."""
import argparse
import base64
import hashlib
import json
import pickle
import random
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
BAND, MAXA = 12, 90             # lines a piece may span; addresses it may have
T_ITEM, T_BYTE, T_ONE, T_PASS, T_ALL = 54, 14, 51, 86, 670       # clocks: an item, a byte of a run, a pixel by itself, a plane, a piece
MARGIN = 1.03                   # (what a piece's price has over it; a timer's tick is in the engine's own margin)
LINE = 1213                     # 1/16 PIT counts a line of the view (ffvga.asm's card block)
WORTH = 12                      # clocks of an average change that a byte is worth
_A = {}


def abi():
    if not _A:
        import fftable
        _A.update(fftable.A)
    return _A


class Box:
    def __init__(self, name, poses, sprite=None, names=None):
        self.name, self.sprite = name, sprite
        self.poses = [np.asarray(p, np.uint8).reshape(-1, 4) for p in poses]
        self.names = list(names) if names else ["%d" % i for i in range(len(poses))]
        assert all(p.shape == self.poses[0].shape for p in self.poses) and len(poses) > 1, name


# --- a picture's stream -------------------------------------------------------------------------
def runs(ads):
    out = []
    for a in ads:                                                # (none over a line's end: the careful way reads by lines)
        if out and out[-1][0] + out[-1][1] == a and a % 80 and out[-1][1] < 48:
            out[-1][1] += 1
        else:
            out.append([a, 1])
    return out


def items(at, todo, px):
    """The items that write `todo`'s runs, ascending: groups of single pixels where three are together. -> bytes, clocks"""
    a_ = abi()
    out, t, i = bytearray(), 0, 0

    def go(to):
        nonlocal at, t
        while to - at > 255:
            out.extend((255, a_["FFCE_EVEN"]))
            at += 255
            t += T_ITEM
        d = to - at
        return d
    while i < len(todo):
        k = i
        while k < len(todo) and todo[k][1] == 1 and k - i < a_["FFCE_ONES"] and (k == i or todo[k][0] - todo[k - 1][0] < 256):
            k += 1
        if k - i >= 3:
            d = go(todo[i][0])
            out.extend((d, a_["FFCE_ONE"] - 8 * (k - i)))
            at += d
            t += T_ITEM
            for a, _ in todo[i:k]:
                out.extend((a - at, px[a]))
                at = a
                t += T_ONE
            i = k
            continue
        a, n = todo[i]
        d = go(a)
        out.extend((d, a_["FFCE_ODD"] - n // 2 if n & 1 else a_["FFCE_EVEN"] - n // 2))
        out.extend(px[a + j] for j in range(n))
        at, t, i = a + n, t + T_ITEM + T_BYTE * n, i + 1
    return bytes(out), t


def stream(ads, val, org):
    """A picture of these addresses, val[address] = its four pixels, reckoned from `org`. -> (bytes, clocks)"""
    a_ = abi()
    com = {a: Counter(val[a]).most_common(1)[0][0] for a in ads}
    todo = [(15, ads, com)]
    for p in range(4):
        d = [a for a in ads if val[a][p] != com[a]]
        if d:
            todo.append((1 << p, d, {a: val[a][p] for a in d}))
    out, t = bytearray(), T_ALL
    for mask, d, px in todo:
        r = runs(d)
        both, ones, many = items(org, r, px), [q for q in r if q[1] == 1], [q for q in r if q[1] > 1]
        head = bytes((mask, a_["FFCE_PASS"]))
        way = [(head + both[0], T_PASS + both[1])]
        if len(ones) > 2 and many:                                  # (the plane twice, the single ones first)
            x, y = items(org, ones, px), items(org, many, px)
            way.append((head + x[0] + head + y[0], 2 * T_PASS + x[1] + y[1]))
        b, c = min(way, key=lambda w: w[1] + 4 * len(w[0]))
        out += b
        t += c
    return bytes(out + bytes((0, a_["FFCE_END"]))), t


def played(s, at, org, glass):
    """The tower, on the host: stream s from byte `at` onto glass (addresses x 4). -> the addresses it wrote"""
    a_ = abi()
    di, mask, seen = None, 0, set()
    while True:
        d, e = s[at], s[at + 1]
        at += 2
        if e == a_["FFCE_END"]:
            return seen
        if e == a_["FFCE_PASS"]:
            di, mask = org, d
            continue
        di += d
        if e > a_["FFCE_PASS"]:
            k = a_["FFCE_ONE"] - e
            assert k % 8 == 0 and 0 < k // 8 <= a_["FFCE_ONES"], "no such entry %d" % e
            for _ in range(k // 8):
                di += s[at]
                for p in range(4):
                    if mask >> p & 1:
                        glass[di, p] = s[at + 1]
                seen.add(di)
                at += 2
            continue
        n = 2 * (a_["FFCE_EVEN"] - e) if e <= a_["FFCE_EVEN"] else 2 * (a_["FFCE_ODD"] - e) + 1
        assert 0 <= n <= a_["FFCE_RUN"], "no such entry %d" % e
        for _ in range(n):
            for p in range(4):
                if mask >> p & 1:
                    glass[di, p] = s[at]
            seen.add(di)
            di, at = di + 1, at + 1


# --- a box cut in pieces ------------------------------------------------------------------------
def cut(box):
    """[(addresses, each pose's picture, the pictures)]: pose 0's is picture 0."""
    V = np.stack(box.poses)
    n = len(V)
    key = hashlib.sha256(repr((n, V.shape, BAND, MAXA, WORTH, T_ITEM, T_BYTE, T_ONE, T_PASS, T_ALL, sorted((k, v) for k, v in abi().items() if k.startswith("FFCE_")),
                               hashlib.sha256(Path(__file__).read_bytes()).hexdigest())).encode() + V.tobytes()).hexdigest()[:24]
    kept = ROOT / "build/ffcast" / key
    if kept.exists():
        return pickle.loads(kept.read_bytes())
    diff = (V != V[0]).any(0).any(1)
    ch = [int(a) for a in np.nonzero(diff)[0]]
    assert ch, "%s: no pose of it differs from the first" % box.name
    val = [{a: tuple(int(q) for q in V[i, a]) for a in ch} for i in range(n)]
    memo = {}

    def price(ads):
        ads = tuple(sorted(ads))
        if ads not in memo:
            org, d, ids, size = ads[0] // 80 * 80, {}, [], 14
            for i in range(n):
                k = tuple(val[i][a] for a in ads)
                if k not in d:
                    b, t = stream(ads, val[i], org)
                    d[k] = len(d), t
                    size += len(b) + 2
                ids.append(d[k][0])
            t = [0] * len(d)
            for j, c in d.values():
                t[j] = c
            mean = sum(t[ids[j]] for i in range(n) for j in range(n) if ids[i] != ids[j]) / (n * (n - 1))
            memo[ads] = size + n + mean / WORTH, ids
        return memo[ads][0]
    out = []
    for y in range(ch[0] // 80, ch[-1] // 80 + 1, BAND):
        kinds = {}
        for a in ch:
            if y <= a // 80 < y + BAND:
                seen = {}
                kinds.setdefault(tuple(seen.setdefault(val[i][a], len(seen)) for i in range(n)), []).append(a)
        part = []
        for ads in kinds.values():                                  # (a kind of too many addresses, by lines)
            while len(ads) > MAXA:
                stop = MAXA
                while stop > 1 and ads[stop] // 80 == ads[stop - 1] // 80 and stop > MAXA - 40:
                    stop -= 1
                part.append(ads[:stop])
                ads = ads[stop:]
            part.append(ads)
        while len(part) > 1:
            part.sort(key=lambda p: (len(p), p))
            best = None
            for i in range(min(6, len(part))):
                for j in range(i + 1, len(part)):
                    if len(part[i]) + len(part[j]) <= MAXA:
                        g = price(part[i] + part[j]) - price(part[i]) - price(part[j])
                        if best is None or g < best[0]:
                            best = g, i, j
            if best is None or best[0] >= 0:
                break
            _, i, j = best
            part = [p for k, p in enumerate(part) if k not in (i, j)] + [part[i] + part[j]]
        out += part
    got = []
    for ads in sorted((sorted(p) for p in out), key=lambda p: (p[0] // 80, p[0])):   # (from the top down: the order they are written in)
        price(ads)
        ids = memo[tuple(ads)][1]
        got.append((ads, ids, [val[ids.index(k)] for k in range(max(ids) + 1)]))
        got[-1] = ads, ids, [{a: v[a] for a in ads} for v in got[-1][2]]
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(pickle.dumps(got))
    return got


def clear_of(boxes, others=None, say=None):
    """AN ADDRESS IS ONE THING'S. The boxes, each shown nowhere that `others` (a mask of addresses: the flippers' bands, the displays)
    or a box before it in the list writes: there its poses are cut, and the plate or that other thing stands. It is said how many, for
    a picture that is cut is the artist's to move."""
    taken = np.zeros(len(boxes[0].poses[0]), bool) if others is None else np.asarray(others, bool).reshape(-1).copy()
    out = []
    for b in boxes:
        mine = (np.stack(b.poses) != b.poses[0]).any(0).any(1)
        both = mine & taken
        if both.any():
            y = np.nonzero(both)[0] // 80
            (say or print)("  %s: CUT at %d addresses, lines %d to %d, that are another's" % (b.name, both.sum(), y.min(), y.max()))
            poses = [p.copy() for p in b.poses]
            for p in poses:
                p[both] = b.poses[0][both]
            b = Box(b.name, poses, b.sprite, b.names)
        taken |= mine
        out.append(b)
    return out


# --- the blocks ---------------------------------------------------------------------------------
def block(boxes, base, first_box=0):
    """These boxes, the table's from `first_box` on, as one block at `base` of its segment. -> (bytes, a line a box for the report)"""
    a_, cuts, at = abi(), [cut(b) for b in boxes], 0
    npc = sum(map(len, cuts))
    head = bytearray(a_["FFCB_SIZE"])
    xs, ps = a_["FFCX_SIZE"] * len(boxes), a_["FFCP_SIZE"] * npc
    tail, where, lines = bytearray(), {}, []
    first = a_["FFCB_SIZE"] + xs + ps

    def put(b, even=False):
        if even and (base + first + len(tail)) & 1:
            tail.append(0)
        if b not in where or even:
            where[b] = base + first + len(tail)
            tail.extend(b)
        return where[b] & 0xFFFF                                    # (a block of over 64KB is refused by its size: build())
    X, P, k = bytearray(), bytearray(), 0
    for b, c in zip(boxes, cuts):
        ids = put(bytes(p[1][i] for i in range(len(b.poses)) for p in c))
        every = [a for p in c for a in p[0]]
        X += struct.pack("<HHBBBBHBB", min(every) // 80, max(every) // 80 + 1, min(a % 80 for a in every), max(a % 80 for a in every) + 1,
                         k, len(c), ids, 255 if b.sprite is None else b.sprite, len(b.poses))
        t = []
        for ads, idp, pics in c:
            org = ads[0] // 80 * 80
            got = [stream(ads, v, org) for v in pics]
            places = put(struct.pack("<%dH" % len(got), *(put(s) for s, _ in got)), True)
            cost = round(max(q for _, q in got) * MARGIN / 4)
            xs_ = [a % 80 for a in ads]
            P += struct.pack("<HHBBHHHBB", ads[0] // 80, ads[-1] // 80 + 1, min(xs_), max(xs_) + 1, org, cost, places, -(-cost * 16 // LINE), first_box + len(X) // a_["FFCX_SIZE"] - 1)
            t.append([q for _, q in got])
        n = len(b.poses)
        way = [(sum(t[j][p[1][z]] for j, p in enumerate(c) if p[1][a] != p[1][z]), sum(len(p[0]) for p in c if p[1][a] != p[1][z]))
               for a in range(n) for z in range(n) if a != z]
        lines.append("%-14s %2d poses, %2d pieces, %4d addresses; a change %.1fk clocks in the mean (%d addresses), %.1fk at most (%d)"
                     % (b.name, n, len(c), sum(len(p[0]) for p in c), sum(w[0] for w in way) / len(way) / 1000, sum(w[1] for w in way) / len(way),
                        max(way)[0] / 1000, max(w[1] for w in way)))
        k += len(c)
    struct.pack_into("<2sBBHH", head, 0, b"CB", len(boxes), npc, base + a_["FFCB_SIZE"], base + a_["FFCB_SIZE"] + len(X))
    return bytes(head + X + P + tail), lines


def build(boxes, room=None, second=None, report=None):
    """The table's cast: [block 0], or [block 0, block 1] with second = (where in the palette's segment, how many bytes): the last
    boxes go there when all do not fit `room`, the chunk's. Box and pose numbers are the order they were given in."""
    a_ = abi()
    room = room or 0xFB00
    for n in range(len(boxes), 0, -1):
        b0, l0 = block(boxes[:n], 0)
        if len(b0) > room:
            continue
        out, lines = [b0], l0
        if n < len(boxes):
            assert second, "the cast is over its %d bytes: %d boxes of %d fit" % (room, n, len(boxes))
            b1, l1 = block(boxes[n:], second[0], n)
            assert len(b1) <= second[1], "the cast's second block is %d bytes, and has room for %d" % (len(b1), second[1])
            b0 = bytearray(b0)
            struct.pack_into("<H", b0, a_["FFCB_NEXT"], second[0])
            out, lines = [bytes(b0), b1], l0 + l1
        np_ = sum(b[a_["FFCB_NP"]] for b in out)
        assert np_ <= a_["FFCB_MAXP"], "%d pieces: the module has room for %d (FFCB_MAXP)" % (np_, a_["FFCB_MAXP"])
        assert len(boxes) <= a_["FFCB_MAXB"], "%d boxes: the module has room for %d" % (len(boxes), a_["FFCB_MAXB"])
        if report:
            for x in lines:
                report("  " + x)
            report("  %d pieces; %s bytes" % (np_, " and ".join("%d" % len(b) for b in out)))
        return out
    raise AssertionError("no box of the cast fits its room")


class Reader:
    """The blocks as ffcast.inc reads them: nothing here is the builder's."""

    def __init__(self, blocks, bases=(0, 0)):
        a_ = abi()
        self.box, self.piece = [], []
        for b, base in zip(blocks, bases):
            w = lambda o: struct.unpack_from("<H", b, o - base)[0]          # noqa: E731
            assert b[:2] == b"CB"
            nb, np_ = b[a_["FFCB_NB"]], b[a_["FFCB_NP"]]
            k0 = len(self.piece)
            for i in range(nb):
                o = w(base + a_["FFCB_BOXES"]) + i * a_["FFCX_SIZE"]
                p, n, m = b[o - base + a_["FFCX_P"]], b[o - base + a_["FFCX_N"]], b[o - base + a_["FFCX_POSES"]]
                ids = w(o + a_["FFCX_IDS"]) - base
                self.box.append((k0 + p, [list(b[ids + j * n:ids + (j + 1) * n]) for j in range(m)]))
            for i in range(np_):
                o = w(base + a_["FFCB_PIECES"]) + i * a_["FFCP_SIZE"]
                f = {n: w(o + a_["FFCP_" + n]) for n in ("Y0", "Y1", "ORG", "COST", "PICS")}
                f.update(X0=b[o - base + a_["FFCP_X0"]], X1=b[o - base + a_["FFCP_X1"]], BOX=b[o - base + a_["FFCP_BOX"]], b=b, base=base)
                self.piece.append(f)
        self.shown = [0] * len(self.piece)

    def write(self, p, pic, glass):
        f = self.piece[p]
        at = struct.unpack_from("<H", f["b"], f["PICS"] - f["base"] + 2 * pic)[0] - f["base"]
        self.shown[p] = pic
        return played(f["b"], at, f["ORG"], glass)


def price(reader, p, pic):
    """What piece p's picture is reckoned to take, clocks: its stream read again."""
    a_, f = abi(), reader.piece[p]
    s, t = f["b"], T_ALL
    at = struct.unpack_from("<H", s, f["PICS"] - f["base"] + 2 * pic)[0] - f["base"]
    while s[at + 1] != a_["FFCE_END"]:
        e, at = s[at + 1], at + 2
        if e == a_["FFCE_PASS"]:
            t += T_PASS
        elif e > a_["FFCE_PASS"]:
            k = (a_["FFCE_ONE"] - e) // 8
            t, at = t + T_ITEM + k * T_ONE, at + 2 * k
        else:
            n = 2 * (a_["FFCE_EVEN"] - e) if e <= a_["FFCE_EVEN"] else 2 * (a_["FFCE_ODD"] - e) + 1
            t, at = t + T_ITEM + n * T_BYTE, at + n
    return t


def checked(boxes, blocks, others=None, second=0, rounds=300, seed=1):
    """Every address any piece may write is its own, in its box and in no other's nor in `others` (a mask of addresses that something
    else writes: the flippers' lists, the displays); and from any pose to any other, and to another before the last was whole, the
    glass is the pose, to the pixel. Raises AssertionError. -> how many changes were made"""
    r = Reader(blocks, (0, second))
    assert len(r.box) == len(boxes)
    glass, mine, rnd, n = boxes[0].poses[0].copy(), {}, random.Random(seed), 0
    plate = glass.copy()
    for b, (k, ids) in zip(boxes, r.box):
        assert (b.poses[0] == plate).all(), "%s: pose 0 is not the plate" % b.name
        for j, _ in enumerate(ids[0]):
            f, t = r.piece[k + j], glass.copy()
            assert r.box[f["BOX"]][0] == k, "%s: a piece says it is another box's" % b.name
            for q in range(max(i[j] for i in ids) + 1):
                for a in r.write(k + j, q, t):
                    assert mine.setdefault(a, k + j) == k + j, "%s: address %d (line %d) is in two pieces" % (b.name, a, a // 80)
                    assert f["Y0"] <= a // 80 < f["Y1"] and f["X0"] <= a % 80 < f["X1"], "%s: address %d is out of its piece's box" % (b.name, a)
            r.shown[k + j] = 0
    if others is not None:
        bad = [a for a in mine if others.reshape(-1)[a]]
        assert not bad, "the cast and something else both write %d addresses, the first on line %d at %d" % (len(bad), bad[0] // 80, bad[0] % 80 * 4)
    order = [(i, a, z) for i, b in enumerate(boxes) for a in range(len(b.poses)) for z in range(len(b.poses)) if a != z]
    now = [0] * len(boxes)

    def change(i, to, some=None):
        k, ids = r.box[i]
        todo = [k + j for j, q in enumerate(ids[to]) if r.shown[k + j] != q]
        for p in todo if some is None else todo[:some]:
            r.write(p, ids[to][p - k], glass)
        now[i] = to

    def right(i):
        k, ids = r.box[i]
        m = [a for a, p in mine.items() if k <= p < k + len(ids[0])]
        return (glass[m] == boxes[i].poses[now[i]][m]).all()
    for i, a, z in order:
        for to in (a, z):
            change(i, to)
            n += 1
            assert right(i), "%s: from %s to %s is wrong" % (boxes[i].name, boxes[i].names[a], boxes[i].names[z])
    for _ in range(rounds):
        i = rnd.randrange(len(boxes))
        change(i, rnd.randrange(len(boxes[i].poses)), rnd.randrange(6))
        change(i, rnd.randrange(len(boxes[i].poses)))
        n += 2
        assert right(i), "%s: a change begun and another asked for is wrong" % boxes[i].name
    want = plate.copy()
    for i, b in enumerate(boxes):
        d = (b.poses[now[i]] != plate).any(1)
        want[d] = b.poses[now[i]][d]
    assert (glass == want).all(), "the table is not its boxes' poses"
    return n


# --- EIGHT WAYS' own, for the check ---------------------------------------------------------------
def eightways():
    d = json.loads((ROOT / "docs/plans/floppy-flipper/surf/out/eightways.json").read_text())
    plate = np.frombuffer(zlib.decompress(base64.b64decode(d["idx"])), np.uint8).reshape(-1, 320)

    def on(name):
        a, s = plate.copy(), d["sprites"][name]
        b = np.frombuffer(base64.b64decode(s["px"]), np.uint8).reshape(s["h"], s["w"])
        y, x = max(0, s["y"]), max(0, s["x"])
        b = b[y - s["y"]:len(a) - s["y"], x - s["x"]:320 - s["x"]]
        w = a[y:y + b.shape[0], x:x + b.shape[1]]
        w[b > 0] = b[b > 0]
        return a
    face = "calm left right up upleft upright downleft downright grin sour sourer blush fright grit dunk".split()
    sets = (("face", ["face-" + f for f in face]), ("pelican", ["pouch0", "pouch1", "pouch2", "pel-flinch", "pel-throw"]),
            ("boy", ["boy-idle-one", "boy-nod-one", "boy-hit-one", "boy-cheer-one"]), ("clam", ["clam-open", "clam-pearl", "clam-shut"]),
            ("moray", ["moray-out", "moray-in", "moray-hit", "moray-bare"]))
    base = plate.copy()
    for _, names in sets:                                                    # (each set's first is what the plate is to have)
        a = on(names[0])
        base[a != plate] = a[a != plate]
    out = []
    for name, names in sets:
        first = on(names[0])
        poses = []
        for q in names:
            a, b = on(q), base.copy()
            d_ = (a != plate) | (first != plate)
            b[d_] = a[d_]
            poses.append(b)
        out.append(Box(name, poses, names=names))
    return out


def selfcheck(spoil=False):
    boxes = eightways()
    blocks = build(boxes, 0xFB00, (4096, 20000), print)
    if spoil:
        b = bytearray(blocks[0])
        b[len(b) // 2] ^= 1
        blocks[0] = bytes(b)
    n = checked(boxes, blocks, None, 4096)
    print("  %d changes, every pose to every other and some begun and left: each is its picture" % n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--break", dest="spoil", action="store_true")
    a = ap.parse_args()
    if not a.selfcheck:
        ap.error("a table's tool imports this; --selfcheck is what it does by itself")
    try:
        selfcheck(a.spoil)
    except AssertionError as e:
        sys.exit("RED: %s" % e)
    print("green")
