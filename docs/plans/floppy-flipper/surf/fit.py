#!/usr/bin/env python3
"""Does the picture fit a VGA: every sprite of ../out/eightways.json that a pose store would hold, in addresses (4 pixels by a line), against what there is.
A pose is kept as what differs from its set's first one, in at most five bands of lines, each as wide as it needs (FLIPPER-SPEC 80), and the first as one clean box.
  python3 fit.py
This was the budget the picture was cut to. What the table then came to is tools/ffsurf.py's to say, as it is packed, and FLIPPER-SPEC 120.17 and 120.18 have it: the gulls, the diver and the shoal
are drawn again, smaller, for their clocks; and the loose things share one cell."""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "out", "eightways.json")))
S = D["sprites"]
TURNS = 18826                                                              # FLIPPER-SPEC 119.5, as built
CAST_ROOM, LOOSE_ROOM = 88000, 24000                                       # docs/reports/FLIPPER-MEMORY-2026-12-27.md: with 454KB free before the game, and its changes A and B
STORE, BESIDE = 107 * 80, 64 * 72                                         # 110: lines 712 to 818; and what lies beside the compose buffer


PLATE = None


def sheet(name, base=None):
    a = np.zeros((640, 320), np.uint8) if base is None else base.copy()
    s = S[name]
    b = np.frombuffer(base64.b64decode(s["px"]), np.uint8).reshape(s["h"], s["w"])
    y0, x0 = max(0, s["y"]), max(0, s["x"])
    b = b[y0 - s["y"]:640 - s["y"], x0 - s["x"]:320 - s["x"]]
    m = b > 0
    a[y0:y0 + b.shape[0], x0:x0 + b.shape[1]][m] = b[m]
    return a


def bands(m, n=5):
    """The least addresses that cover the mask with n boxes one under the other."""
    a = m.reshape(640, 80, 4).any(2)
    ys = np.nonzero(a.any(1))[0]
    if not len(ys):
        return 0
    a = a[ys[0]:ys[-1] + 1]
    H = len(a)
    lo = np.where(a.any(1), a.argmax(1), 99)
    hi = np.where(a.any(1), 79 - a[:, ::-1].argmax(1), -1)
    cost = np.full((H + 1, H + 1), 1 << 30)
    for i in range(H):
        L, R = 99, -1
        for j in range(i, H):
            L, R = min(L, lo[j]), max(R, hi[j])
            cost[i, j + 1] = 0 if R < 0 else (R - L + 1) * (j + 1 - i)
    best = cost[0].copy()
    for _ in range(n - 1):
        best = np.minimum(best, np.array([min(best[i] + cost[i, j] for i in range(j + 1)) for j in range(H + 1)]))
    return int(best[H])


def group(names):
    """-> (the clean box, each pose's bands against the first)"""
    A = [sheet(n) for n in names]
    u = np.zeros((640, 320), bool)
    for a in A:
        u |= a > 0
    d = [bands(a != A[0]) for a in A[1:]]
    any_ = np.zeros((640, 320), bool)
    for a in A[1:]:
        any_ |= a != A[0]
    return bands(any_), d


def fin(key, ways):
    return ["tfin-%s-0" % key] + ["tfin-%s-%s%d" % (key, w, k) for w in ways for k in (1, 2)]


FINS = {k: fin(k, w) for k, w in (("left", ("", "a")), ("right", ("", "a")), ("left2", ("",)), ("right2", ("",)), ("left3", ("",)), ("right3", ("",)), ("left4", ("a",)), ("right4", ("a",)))}
CAST = {  # what stands in one place and changes its picture: kept in RAM as what differs from the first
    "Ocho looks about": ["face-calm", "face-left", "face-right", "face-up", "face-upleft", "face-upright", "face-downleft", "face-downright"],
    "...and feels": ["face-calm", "face-grin", "face-sour", "face-sourer", "face-blush", "face-fright", "face-grit", "face-dunk"],
    "the pelican": ["pouch0", "pouch1", "pouch2", "pel-flinch", "pel-throw"], "the boy": ["boy-idle-one", "boy-nod-one", "boy-hit-one", "boy-cheer-one"],
    "the clam": ["clam-open", "clam-pearl", "clam-shut"], "the moray": ["moray-out", "moray-in", "moray-hit", "moray-bare"]}
LOOSE = {  # what may be anywhere: whole pictures, in RAM; the first of each is the size of its cell
    "gulls": ["tern0-0", "tern0-1", "tern0-2", "tern0-hit", "thief-0"], "diver": ["frog-%s%d" % (c, k) for c in "lr" for k in (0, 1)] + ["frog-hit-l", "frog-hit-r"],
    "shoal": ["schooll0", "schoolr0", "schooll1", "schoolr1"], "bottle": ["bottle0", "bottle2"], "crest": ["curl1", "curl-l"]}


FACES = [("tern0-0", "tern1-0"), ("tern0-0", "tern2-0"), ("tern0-0", "thief-0")] + [("frog-%s%d" % (c, k), "frog-%s%d-one" % (c, k)) for c in "lr" for k in (0, 1)] + [("frog-%s0" % c, "frog-hit-" + c) for c in "lr"]
# one bird: a face and a lamp, or a mask and an ice cream, laid over it; the diver's foot when its fin is gone, and the front half of him when he is struck
PARTLY = {"thief-0", "frog-hit-l", "frog-hit-r"}                          # in the lists for their size: kept as those parts


def part(a, b):
    """bytes of the box that holds what b has and a has not"""
    d = sheet(a) != sheet(b)
    ys, xs = np.nonzero(d)
    return int((ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 3))


def whole(names):
    """bytes, each picture whole"""
    return sum(S[n]["w"] * S[n]["h"] for n in names)


def listed(a, m):
    """bytes of picture a where m says, as the writer that was timed takes it: a run of addresses, each its commonest colour for all four planes and then the pixels that are another"""
    a, d = a.reshape(640, 80, 4), m.reshape(640, 80, 4).any(2)
    t = 0
    for y in np.nonzero(d.any(1))[0]:
        xs = np.nonzero(d[y])[0]
        t += 2 + 2 * int(1 + (np.diff(xs) > 1).sum())
        for x in xs:
            most = int(np.bincount(a[y, x]).max())
            t += 1 if most == 4 else 2 + 4 - most
    return t


def exact(names):
    """bytes of a set that goes there AND BACK: each picture where it differs from the first, and the first wherever any does"""
    A = [sheet(n, PLATE) for n in names]                                    # as each stands on the table
    u = np.zeros((640, 320), bool)
    for a in A[1:]:
        u |= a != A[0]
    return sum(listed(a, a != A[0]) for a in A[1:]) + listed(A[0], u)


def main():
    global PLATE
    import zlib
    PLATE = np.frombuffer(zlib.decompress(base64.b64decode(D["idx"])), np.uint8).reshape(640, 320)
    bad = []
    print("THE FINS, in the card's memory: a clean copy and each place it swings to, five bands at most, in addresses")
    f = {}
    for k, names in FINS.items():
        c, d = group(names)
        f[k] = c + sum(d)
        print("  %-8s %5d + %-24s = %5d" % (k, c, " ".join(map(str, d)), f[k]))
    # (tools/fffins.py cuts them for the engine: 8,248 at six bands, the six that are not won put there by the cast's writer; 9,022 at seven without it, of the 9,195 there is: FLIPPER-SPEC 119.7)
    ends = max(f["left3"] + f["right3"], f["left4"] + f["right4"])          # the top pair and the bottom are never in one view: they take turns in one place
    fins = f["left"] + f["right"] + f["left2"] + f["right2"] + ends
    size = lambda n: ((S[n]["w"] + 7) // 4) * (S[n]["h"] + 1)                                                  # noqa: E731    a cell: any of four places across
    big = {k: max(size(n) for n in v) for k, v in LOOSE.items()}
    # a cell to make it in, and what is under it kept: the gulls one cell and three saves, the diver and the shoal one each, the bottle and the crest one between them
    under = ((S["peek-l"]["w"] + 3) // 4) * S["peek-l"]["h"]                 # what his face under the board lies over, kept in the card
    cells = under + big["gulls"] * 4 + big["diver"] * 2 + big["shoal"] * 2 + max(big["bottle"], big["crest"]) * 2
    print("  the store %d of the %d there is (lines 712 to 818, and beside the compose buffer)" % (fins, STORE + BESIDE))
    print("LOOSE THINGS, and under the board: cells and what is under them %d addresses: %s" % (cells, ", ".join("%s %d" % q for q in big.items())))
    left = STORE + BESIDE - fins - cells
    print("  LEFT IN THE CARD: %d" % left)
    if left < 0:
        bad.append("the card is %d addresses short" % -left)
    lb = sum(S[n]["w"] * S[n]["h"] + 2 * S[n]["h"] for v in LOOSE.values() for n in v if n not in PARTLY) + sum(part(*q) for q in FACES)
    print("  their pictures, in RAM: %d bytes of %d" % (lb, LOOSE_ROOM))
    if lb > LOOSE_ROOM:
        bad.append("the loose pictures are %d bytes over" % (lb - LOOSE_ROOM))
    print("THE CAST, in RAM, there and back:")
    t = 0
    for k, names in CAST.items():
        n = exact(names)
        t += n
        A = [sheet(q).reshape(640, 80, 4) for q in names]                    # the dearest change of one picture for another, in images of 25,000 clocks at the 64 an address that was timed
        w = max(int((a != b).any(2).sum()) for a in A for b in A)
        print("  %-28s %5d bytes in %d pictures; the dearest change %4d addresses, %d image(s)" % (k, n, len(names) - 1, w, -(-w * 64 // 25000)))
    a = sheet("face-calm").reshape(640, 80, 4).any(2)                      # the plate has his head with no face on it
    for k, n in (("...no face at all", listed(PLATE, sheet("face-calm") > 0)), ("...and it is under the board", whole(["peek-l"]) + exact(["peek-l", "peek-r"]))):
        t += n
        print("  %-28s %5d bytes" % (k, n))
    t += TURNS
    print("  %-28s %5d bytes: the pairs at the top and the bottom, whichever is not in the card" % ("fins that take turns", TURNS))
    print("  together %d of %d" % (t, CAST_ROOM))
    if t > CAST_ROOM:
        bad.append("the cast is %d bytes over" % (t - CAST_ROOM))
    print("IT FITS" if not bad else "DOES NOT FIT: " + "; ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
