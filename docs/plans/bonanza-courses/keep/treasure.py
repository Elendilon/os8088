#!/usr/bin/env python3
"""CLOCKWORK KEEP's TREASURE ROOM: coins heaped round the VAULT finish (the owner, 2026-12-01: *"Can we get some
'treasure room' Vault art? A pile of coins wrapping around the finish line in the Vault maybe?"*).  Host only;
nothing in `make` runs it.  This file is the artwork's SOURCE (ART.md, "The treasure room"); the two `.bba` files
it writes are committed in apps/bonanza/courses/:

    python3 docs/plans/bonanza-courses/keep/treasure.py              write keep_hoard.bba and keep_coins.bba,
                                                                     print the `art` lines
    python3 docs/plans/bonanza-courses/keep/treasure.py --y0 N       ...placed for a picture whose Y0 is N

The pieces are drawn for the treasury of the owner's KEEP (2026-12-01): the room is cells x 40 - 42, y 18 - 20
on a floor at 10, the finish `goal rect 41 19 42 21` (cells (41, 19) and (41, 20)) down its middle, entered
from (41, 21) through the cross gate (`prop gate 41 21 ... along y`).  The coins lie on the floor cells the ball
does not need - the back corner (40, 18), the back row (41 - 42, 18), the west column's back cell (40, 19) and
the east column (42, 19 - 20) - heaped against the guard rails, highest in the corner, where an open chest
spills them.  (40, 20) stays bare: the gate's arch stands over it on the screen.  The goal cells, the gate and
the way from the gate to the goal are never painted.

A HEAP is a height field: cones on the floor, one silhouette for all of them, white on its lit (left) flanks
and cyan on its shaded (right) ones, a black line round it (its foot a shadow on the floor) and coins' rims
drawn over it as little black smiles.  It reads on the scene's white and cyan floor, and on the Hercules - where
cyan and magenta are one grey checker - as white coins with grey shade and black rims.  Glints - white
four-point stars - sit over the black above the heaps."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, W                             # noqa: E402

X0 = 496                                  # the course's `origin`
Y0 = -60                                  # the owner's KEEP's picture (bbedjob picture's meta y0, 2026-12-01)
ZC = 10                                   # the treasury's floor
GOAL = ((41, 19), (41, 20))

_GLINT = ("...K...", "..KWK..", ".KKWKK.", "KWWWWWK", ".KKWKK.", "..KWK..", "...K...")
_GLINT_S = (".K.", "KWK", ".K.")
_LID = ("....KKKKKKKKKKKKKKKKKK....",      # the chest's lid, open and leaning back against the rails
        "...KMMMMMMMMMMMMMMMMMMMMK...",
        "...KMKMMMMMMMMMMMMMMMKMMK...",
        "..KMMKMMMMMMMMMMMMMMMKMMMK..",
        "..KKKKKKKKKKKKKKKKKKKKKKKK..")
_BOX = ("KKKKKKKKKKKKKKKKKKKKKKKKKKKK",   # the box: plank sides, iron straps, a white lock plate
        "KWWWWWWWWWWWWWWWWWWWWWWWWWWK",
        "KMMMMKMMMMMMMMMMMMMMMMKMMMMK",
        "KMMMMKMMMMMMMKKKMMMMMMKMMMMK",
        "KMMMMKMMMMMMKKWKKMMMMMKMMMMK",
        "KMMMMKMMMMMMMKWKMMMMMMKMMMMK",
        "KMMMMKMMMMMMMKKKMMMMMMKMMMMK",
        "KMMMMKMMMMMMMMMMMMMMMMKMMMMK",
        "KWWWWWWWWWWWWWWWWWWWWWWWWWWK",
        "KKKKKKKKKKKKKKKKKKKKKKKKKKKK")


def _rnd(*k):
    """a deterministic hash of integers -> 0 - 1"""
    h = 2166136261
    for v in k:
        h = ((h ^ (v & 0xFFFF)) * 16777619) & 0xFFFFFFFF
        h ^= h >> 13
    return (h & 0xFFFF) / 65536.0


def _screen(a, b, z=0.0):
    """a floor point (a, b in cells, a cell's centre at integers) z px above the floor -> picture (x, y)"""
    return 16 * (a - b) + X0, 8 * (a + b) + 8 - 8 * ZC + Y0 - z


def _in_goal(a, b, m=0.12):
    return any(gx - 0.5 - m < a < gx + 0.5 + m and gy - 0.5 - m < b < gy + 0.5 + m for gx, gy in GOAL)


def _gate_box():
    """the picture box the treasury gate's arch stands in (the prop at (41, 21), `along y`): no coin is
    painted there - the gate is in front of the floor it overlaps on the screen"""
    gx, gy = _screen(41, 21)
    return gx - 18, gy - 38, gx + 17, gy + 6


def _goal_px(x, y):
    """a picture pixel on a goal cell's top (or its 1 px border): left to the finish, whatever stands nearby"""
    for gx, gy in GOAL:
        cx, cy = _screen(gx, gy)
        if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0:
            return True
    return False


def _floor_ok(a, b):
    """a floor point of the treasury a coin may lie on: not the goal, not (40, 20) under the gate's arch, and
    inside the rails"""
    if _in_goal(a, b) or (a < 40.62 and b > 19.38):
        return False
    return 39.55 <= a <= 42.36 and 17.55 <= b <= 20.36


def _heap(s, cones, seed, step=0.025):
    """HEAPS of coins: CONES [(a, b, h, r)] - a pile at floor point (a, b), h px high, r cells round - as one
    silhouette, white on its lit (left) flanks and cyan on its shaded (right) ones, a black line round it (its
    foot a shadow on the floor) and coins' rims drawn over it as little black smiles -> the heap's pixels"""
    gx0, gy0, gx1, gy1 = _gate_box()
    best = {}                                 # pixel -> (the depth it was drawn at, its cone's screen x, r)
    a = min(c[0] - c[3] for c in cones)
    while a < max(c[0] + c[3] for c in cones):
        b = min(c[1] - c[3] for c in cones)
        while b < max(c[1] + c[3] for c in cones):
            if _floor_ok(a, b):
                h, cone = 0.0, None
                for c in cones:
                    d = ((a - c[0]) ** 2 + (b - c[1]) ** 2) ** 0.5
                    if d < c[3] and c[2] * (1 - d / c[3]) > h:
                        h, cone = c[2] * (1 - d / c[3]), c
                if cone:
                    x, y = _screen(a, b)
                    x, y = int(round(x)), int(round(y))
                    h += _rnd(seed, x, 77) * 1.6   # the coins on its crest: a rough top line
                    for z in range(int(h) + 1):
                        best[(x, y - z)] = (a + b, _screen(cone[0], cone[1])[0], cone[3])
            b += step
        a += step
    def free(p):
        return not (gx0 <= p[0] <= gx1 and gy0 <= p[1] <= gy1) and not _goal_px(*p)
    mask = {p for p in best if free(p)}
    for p in mask:
        _d, cx, r = best[p]
        s.pix[p] = C if p[0] > cx + 1 else W
    for (x, y) in mask:                       # the black line round it, never into the gate's box
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask and free(q):
                s.pix[q] = K
    _rims(s, mask, seed)
    return mask


def _rims(s, mask, seed):
    """coins' rims over MASK: little black smiles on a staggered grid, one in nine left out"""
    xs, ys = [x for x, _y in mask], [y for _x, y in mask]
    for row, y in enumerate(range(min(ys) + 1, max(ys) + 1, 3)):
        for col, x in enumerate(range(min(xs) - 6 + 3 * (row & 1), max(xs) + 1, 5)):
            x += int(_rnd(seed, row, col, 1) * 2)
            rim = [(x - 2, y), (x + 2, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)]
            face = [(x - 1, y - 1), (x, y - 1), (x + 1, y - 1), (x - 1, y), (x, y), (x + 1, y)]
            if all(p in mask for p in rim + face) and _rnd(seed, row, col, 2) > 0.11:
                for p in rim:
                    s.pix[p] = K


def hoard():
    """the back of the room: an open chest in the far corner (40, 18) and its coins heaped behind and round
    it, along both back rails - the back row (41 - 42, 18) and the west column's back cell (40, 19)"""
    s = A.Sheet(X0, Y0)
    _heap(s, ((39.85, 17.85, 16, 0.75), (40.95, 17.75, 19, 0.7), (41.9, 17.85, 13, 0.6),
              (42.3, 18.45, 8, 0.45), (40.15, 18.85, 9, 0.45)), 7)
    cx, cy = (int(round(v)) for v in _screen(40, 18))    # the corner tile's centre: the chest stands on it
    bx, by = cx - 14, cy - 8                  # the box's top-left; its foot on the tile's middle
    s.pat(_LID, bx, by - 9)
    dome = {(x, y) for x in range(bx + 2, bx + 26) for y in range(by - 5, by + 1)
            if ((x - bx - 13.5) / 12.5) ** 2 + ((y - by - 0.5) / 5.5) ** 2 <= 1.0}
    for p in dome:                            # the coins heaped in it, over its lip
        s.pix[p] = W
    s.outline(dome)
    _rims(s, dome, 5)
    s.pat(_BOX, bx, by + 1)
    _heap(s, ((40.45, 18.45, 4, 0.3), (40.15, 18.6, 3, 0.25)), 9)   # spilled at its foot
    for gx, gy, big in ((-30, -18, True), (5, -29, True), (36, -11, True), (-17, -27, False), (22, -21, False)):
        s.pat(_GLINT if big else _GLINT_S, cx + gx - (3 if big else 1), cy + gy - (3 if big else 1))
    return s.write("keep_hoard", "CLOCKWORK KEEP: the treasure room's hoard - an open chest in the far corner\n"
                   "and coins heaped along both back rails (keep/treasure.py)")


def coins():
    """the east side: coins drifted against the east rail on (42, 19) and (42, 20), low enough to leave the
    goal beside them clear"""
    s = A.Sheet(X0, Y0)
    _heap(s, ((42.3, 19.05, 6, 0.42), (42.3, 19.75, 5, 0.38), (42.2, 20.25, 3, 0.25)), 11)
    return s.write("keep_coins", "CLOCKWORK KEEP: the treasure room's coins drifted against its east rail\n"
                   "(keep/treasure.py)")


def lines():
    return [hoard(), coins()]


if __name__ == "__main__":
    if "--y0" in sys.argv:
        Y0 = int(sys.argv[sys.argv.index("--y0") + 1])
    for ln, cell in zip(lines(), ("42 18", "42 20")):
        print(ln + " on " + cell)               # (SPEC.md 142.58.88: each stands on the front-most cell it lies on -
        #                                         the back rails behind the coins, the east and front ones in front)
