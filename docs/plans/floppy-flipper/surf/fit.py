#!/usr/bin/env python3
"""Does the picture fit a VGA: every sprite of ../out/eightways.json that a pose store would hold, in addresses (4 pixels by a line), against what there is.
A pose is kept as what differs from its set's first one, in at most five bands of lines, each as wide as it needs (FLIPPER-SPEC 80), and the first as one clean box.
  python3 fit.py"""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "out", "eightways.json")))
S = D["sprites"]
CLAIM = 60000                                                              # a claim is under 64KB: one for the cast, one for the loose things
STORE, BESIDE = 107 * 80, 64 * 72                                         # 110: lines 712 to 818; and what lies beside the compose buffer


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


def exact(names):
    """bytes, each pose kept as the runs that differ from the first, four pixels an address and two bytes a line"""
    A = [sheet(n) for n in names]
    t = 0
    for a in A[1:]:
        d = (a != A[0]).reshape(640, 80, 4).any(2)
        t += 4 * int(d.sum()) + 2 * int(d.any(1).sum())
    return t


def main():
    bad = []
    print("THE FINS, in the card's memory: a clean copy and each place it swings to, five bands at most, in addresses")
    f = {}
    for k, names in FINS.items():
        c, d = group(names)
        f[k] = c + sum(d)
        print("  %-8s %5d + %-24s = %5d" % (k, c, " ".join(map(str, d)), f[k]))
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
    print("  their pictures, in RAM: %d bytes of a claim's %d" % (lb, CLAIM))
    if lb > CLAIM:
        bad.append("the loose pictures are %d bytes over" % (lb - CLAIM))
    print("THE CAST, in RAM, as what differs:")
    t = 0
    for k, names in CAST.items():
        n = exact(names)
        t += n
        A = [sheet(q).reshape(640, 80, 4) for q in names]                    # the dearest change of one picture for another, in images of 25,000 clocks at 68 an address
        w = max(int((a != b).any(2).sum()) for a in A for b in A)
        print("  %-28s %5d bytes in %d pictures; the dearest change %4d addresses, %d image(s)" % (k, n, len(names) - 1, w, -(-w * 68 // 25000)))
    a = sheet("face-calm").reshape(640, 80, 4).any(2)                      # the plate has his head with no face on it
    for k, n in (("...no face at all", 4 * int(a.sum()) + 2 * int(a.any(1).sum())), ("...and it is under the board", whole(["peek-l"]) + exact(["peek-l", "peek-r"]))):
        t += n
        print("  %-28s %5d bytes" % (k, n))
    print("  together %d of a claim's %d" % (t, CLAIM))
    if t > CLAIM:
        bad.append("the cast is %d bytes over" % (t - CLAIM))
    print("IT FITS" if not bad else "DOES NOT FIT: " + "; ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
