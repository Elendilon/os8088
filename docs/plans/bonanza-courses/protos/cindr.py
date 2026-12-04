#!/usr/bin/env python3
"""PROTOTYPE 8, MOUNT CINDER (CINDR): climb a volcano, go down its crater, be thrown out of its side.  HARD.

    python3 cindr.py [--size]      # cindr.bbc, cindr.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

p = Proto("CINDR", "Mount Cinder", "HARD",
          "Steel walks the lava, glass rides the thermals, rubber jumps the rest - then the volcano throws you out to sea.",
          ["rubber", "steel", "glass"], palette="0 dim", medals=(60, 80))
CX, CY = 22, 22                      # the mountain's centre (a cell CORNER): every (i, j) below is from it


def X(i):
    return CX + i


def Y(j):
    return CY + j


def terrace(sec, R, cF, cT, cB, z, note=""):
    """an OCTAGON of floor: the square |i|, |j| < R with its front corner cut cF cells, its left and right
    tips cT and its back corner cB, each cut a row of HALF tiles (a straight diagonal on the screen)"""
    F, B, T = 2 * R - cF, 2 * R - cB, 2 * R - cT
    rows, halves = {}, []
    for j in range(-R, R):
        run = []
        for i in range(-R, R):
            s, d = i + j, i - j
            if s >= F or s + 2 <= -B or d >= T + 1 or d <= -T - 1:
                continue
            cuts = [side for side, on in (("up", s + 1 == F), ("down", s + 1 == -B), ("left", d == T),
                                          ("right", d == -T)) if on]
            if len(cuts) == 1:
                halves.append((cuts[0], i, j))
            elif not cuts:
                run.append(i)
        if run:
            rows[j] = (min(run), max(run) + 1)
    j = -R
    first = True
    while j < R:
        if j not in rows:
            j += 1
            continue
        k = j
        while k + 1 in rows and rows[k + 1] == rows[j]:
            k += 1
        p.floor(sec, X(rows[j][0]), Y(j), X(rows[j][1]), Y(k + 1), z, note if first else sec)
        first = False
        j = k + 1
    for side, i, j in halves:
        p.half(sec, side, X(i), Y(j), z)
    return set((i, j) for j, (a, b) in rows.items() for i in range(a, b))


def spikes(cells):
    """a field of spikes over a set of (i, j) cells: one statement a run"""
    for j in sorted(set(c[1] for c in cells)):
        run = sorted(c[0] for c in cells if c[1] == j)
        a = run[0]
        for k, i in enumerate(run):
            if k + 1 == len(run) or run[k + 1] != i + 1:
                p.spikes(X(a), Y(j), X(i + 1), Y(j + 1))
                a = run[k + 1] if k + 1 < len(run) else None


Z1, Z2, Z3, Z4, ZL = 2, 5, 8, 11, 9          # the four terraces and the lava lake in the crater
terrace("A", 13, 8, 8, 10, Z1, "TERRACE 1, the geyser field")
terrace("B", 10, 6, 6, 7, Z2, "TERRACE 2, the lava flow")
terrace("C", 7, 3, 3, 4, Z3, "TERRACE 3, the cracked ledge")
terrace("D", 5, 2, 2, 2, Z4, "THE RIM")
lake = terrace("L", 4, 2, 2, 2, ZL, "the crater's lava lake")

# 1. THE BEACH, and the jungle path along the mountain's foot -----------------------------------------------
p.floor("S", X(0), Y(16), X(5), Y(20), 0, "the BEACH")
p.floor("S", X(-5), Y(15), X(2), Y(17), 0, "the jungle path")
p.ramp("P", "y", X(-4), Y(13), X(-3), Y(15), Z1, 0, "the jungle stair, 1 wide")
p.start = (X(3), Y(18))
p.bumper(X(0), Y(15))
p.bumper(X(-2), Y(16))
p.flag(X(-4), Y(12), name="flag 0")

# 2. THE GEYSER FIELD (terrace 1): rows of steam vents across the walk, a wave ------------------------------
for k, i in enumerate((-2, 0, 2)):
    p.popspikes([(X(i), Y(j)) for j in (10, 11, 12)], 128, 72, seed=(k * 48) % 128, step=0)
for k, j in enumerate((2, 0)):
    p.popspikes([(X(i), Y(j)) for i in (10, 11, 12)], 128, 72, seed=(16 + k * 48) % 128, step=0)
p.ramp("R", "y", X(10), Y(-3), X(11), Y(0), Z2, Z1, "the stair to terrace 2")
p.floor("B", X(10), Y(-4), X(11), Y(-3), Z2, "its landing")
p.flag(X(10), Y(-4), name="flag 1")

# 3. THE LAVA FLOW (terrace 2) ------------------------------------------------------------------------------
p.pad("steel", X(8), Y(-2))
spikes(set((i, j) for i in (7, 8, 9) for j in range(-1, 4)) - {(8, 1)})
p.life(X(8), Y(1))
p.pad("rubber", X(7), Y(5))
p.flag(X(5), Y(7), name="flag 2")

# 4. THE THERMALS (terrace 2 to the rim), and the slow way round -------------------------------------------
p.pad("glass", X(3), Y(7))
p.blower(X(2), Y(7), "up", (X(1), Y(7), X(2), Y(8)), 16, top=5, lift=True, flag=True)
p.pad("rubber", X(0), Y(7))
p.ramp("R", "x", X(-3), Y(7), X(0), Y(8), Z3, Z2, "the switchback's first ramp")
p.floor("C", X(-4), Y(7), X(-3), Y(8), Z3, "its landing")
p.flag(X(-4), Y(7), name="flag 3")
for i in (-3, -2, -1, 0):
    for j in (5, 6):
        p.crack(X(i), Y(j))
p.blower(X(5), Y(2), "up", (X(5), Y(1), X(6), Y(2)), 16, top=5, lift=True, flag=True)
p.ramp("R", "y", X(5), Y(-2), X(6), Y(1), Z4, Z3, "the switchback's second ramp")
p.floor("D", X(5), Y(-3), X(6), Y(-2), Z4, "its landing")

# 5. THE RIM ------------------------------------------------------------------------------------------------
p.floor("D", X(3), Y(1), X(5), Y(3), Z4, "the balcony: where the second thermal sets glass down")
p.guard(X(3), Y(1), X(4), Y(3), sides=["-x"])
p.pad("rubber", X(4), Y(0))
p.flag(X(4), Y(-3), name="flag 4")
p.floor("D", X(0), Y(-6), X(1), Y(-5), Z4, "the wind's rock")
p.blower(X(0), Y(-6), "+y", (X(-1), Y(-5), X(1), Y(-5)), 10, gust=(64, 64), flag=True)
for (i, j), z in {(-2, -5): 13, (-3, -5): 15, (-4, -4): 14, (-5, -3): 16, (-5, -2): 13.5}.items():
    p.wall(X(i), Y(j), X(i + 1), Y(j + 1), z, note="a crag")

# 6. THE CRATER: a lake of lava, a causeway down to the throat ----------------------------------------------
p.ramp("K", "y", X(-1), Y(-4), X(0), Y(-2), Z4, ZL, "the causeway down")
throat = {(i, j) for i in (-1, 0) for j in (-1, 0)}
spikes(lake - throat - {(-1, -4), (-1, -3), (-1, -2), (3, 1), (3, 2)})

# 7. THE ERUPTION: the throat is a teleport to the vent in the mountain's side, and the vent a cannon -------
VX, VY = 11, 4
p.wall(X(VX - 1), Y(VY), X(VX), Y(VY + 1), Z2 + 0.5, note="the side vent")
p.teleport((X(-1), Y(-1), X(1), Y(1)), (X(VX), Y(VY)), kind="launch", out="+x", extra="speed 384 128 768 height 2")

# 8. THE ISLET ----------------------------------------------------------------------------------------------
IX, IY = 16, 4
p.floor("I", X(IX), Y(IY), X(IX + 6), Y(IY + 6), 0, "the ISLET")
p.octa(X(IX), Y(IY), X(IX + 6), Y(IY + 6))
p.surface("sand", X(IX + 1), Y(IY + 1), X(IX + 4), Y(IY + 4), (235, 215, 140))
p.cup(X(IX + 2), Y(IY + 4))
p.exit("EXIT 0: the islet's cup")

p.clock(X(4), Y(16), 0, "beach")
p.clock(X(7), Y(-6), Z2, "flank")
p.clock(X(-2), Y(4), Z4, "summit")
p.clock(X(IX + 4), Y(IY + 4), 0, "islet")

p.route = [(X(3.5), Y(18.5)), (X(1.5), Y(16.5)), (X(-3.5), Y(16)), (X(-3.5), Y(14)), (X(-3.5), Y(12.5)),
           (X(-2.5), Y(11.5)), (X(4.5), Y(11.5)), (X(6.5), Y(9.5)), (X(8), Y(8)), (X(9.5), Y(6.5)), (X(11.5), Y(4.5)),
           (X(11.5), Y(1)), (X(10.5), Y(0.2)), (X(10.5), Y(-3.5)), (X(9.2), Y(-3.5)), (X(8.5), Y(-2.5)),
           (X(8.5), Y(3.8)), (X(7.5), Y(5.5)), (X(6.5), Y(6.5)), (X(5.5), Y(7.5)), (X(4.2), Y(7.5)), (X(3.5), Y(7.5)),
           (X(1.9), Y(7.5)), (X(1.5), Y(6.3)), (X(3.5), Y(5.6)), (X(4.5), Y(4.6)), (X(5.4), Y(3.6)), (X(5.5), Y(2.2)),
           (X(4.0), Y(1.7)), (X(4.5), Y(0.5)), (X(4.5), Y(-2.5)), (X(3.5), Y(-3.5)), (X(2.5), Y(-4.5)),
           (X(-0.5), Y(-4.6)), (X(-0.5), Y(-2)), (X(-0.2), Y(-0.3)), (X(VX + 0.5), Y(VY + 0.5), Z1 + 2),
           (X(IX + 2.5), Y(IY + 2.5)), (X(IX + 2.5), Y(IY + 4.5))]
p.arcs |= {("main", 23), ("main", 28), ("main", 36), ("main", 37)}

if __name__ == "__main__":
    p.build()
