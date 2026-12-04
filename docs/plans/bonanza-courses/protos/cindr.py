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


def terrace(sec, R, cF, cL, cR, cB, z, note=""):
    """an OCTAGON of floor: the square |i|, |j| < R with its front corner cut cF cells, its left and right
    tips cL and cR and its back corner cB, each cut a row of HALF tiles (a straight line on the screen).
    Laid over a lower terrace, a half tile leaves the other half at the lower height.  -> its whole cells"""
    F, B, TL, TR = 2 * R - cF, 2 * R - cB, 2 * R - cL, 2 * R - cR
    rows, halves = {}, []
    for j in range(-R, R):
        run = []
        for i in range(-R, R):
            s, d = i + j, i - j
            if s >= F or s + 2 <= -B or d >= TR + 1 or d <= -TL - 1:
                continue
            cuts = [side for side, on in (("up", s + 1 == F), ("down", s + 1 == -B), ("left", d == TR),
                                          ("right", d == -TL)) if on]
            if len(cuts) == 1:
                halves.append((cuts[0], i, j))
            elif not cuts:
                run.append(i)
        if run:
            rows[j] = (min(run), max(run) + 1)
    j, first = -R, True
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
terrace("A", 13, 8, 6, 7, 10, Z1, "TERRACE 1, the geyser field")
terrace("B", 10, 6, 4, 5, 7, Z2, "TERRACE 2, the lava flow")
terrace("C", 7, 3, 1, 2, 4, Z3, "TERRACE 3, the cracked ledge")
terrace("D", 5, 2, 2, 2, 2, Z4, "THE RIM")
lake = terrace("L", 4, 2, 2, 2, 2, ZL, "the crater's lava lake")

# 1. THE BEACH, and the path under the mountain's first cliff ----------------------------------------------
p.floor("S", X(3), Y(13), X(8), Y(18), 0, "the BEACH")
p.floor("S", X(-7), Y(13), X(3), Y(15), 0, "the path under the cliff")
p.ramp("P", "y", X(-6), Y(11), X(-5), Y(13), Z1, 0, "the stair cut into the cliff, 1 wide")
p.start = (X(6), Y(16))
for i, j in ((2, 13), (0, 14), (-2, 13), (-4, 14)):
    p.bumper(X(i), Y(j))
p.flag(X(-6), Y(10), name="flag 0")

# 2. THE GEYSER FIELD (terrace 1): rows of steam vents across the walk, a wave ------------------------------
for k, i in enumerate((-2, 0, 2)):
    p.popspikes([(X(i), Y(j)) for j in (10, 11, 12)], 128, 72, seed=(k * 48) % 128, step=0)
for k, j in enumerate((2, 0)):
    p.popspikes([(X(i), Y(j)) for i in (10, 11, 12)], 128, 72, seed=(16 + k * 48) % 128, step=0)
p.ramp("R", "y", X(10), Y(-4), X(11), Y(-1), Z2, Z1, "the stair to terrace 2")
p.floor("B", X(10), Y(-5), X(11), Y(-4), Z2, "its landing")
p.flag(X(10), Y(-5), name="flag 1")

# 3. THE LAVA FLOW (terrace 2): seven tiles of it, two stepping stones --------------------------------------
STONES = {(8, -1), (8, 2)}
p.pad("steel", X(8), Y(-4))
spikes(set((i, j) for i in (7, 8, 9) for j in range(-3, 4)) - STONES)
p.life(X(8), Y(2))
p.pad("rubber", X(7), Y(5))
p.flag(X(5), Y(7), name="flag 2")

# 4. THE THERMALS (terrace 2 to the rim), and the slow way round -------------------------------------------
p.pad("glass", X(1), Y(7))
p.blower(X(0), Y(7), "up", (X(-1), Y(7), X(0), Y(8)), 16, top=5, lift=True, flag=True)
p.pad("rubber", X(-2), Y(7))
p.ramp("R", "x", X(-5), Y(7), X(-2), Y(8), Z3, Z2, "the switchback's first stair")
p.floor("C", X(-6), Y(7), X(-5), Y(8), Z3, "its landing")
p.flag(X(-6), Y(7), name="flag 3")
for i in (-5, -4, -3, -2):
    for j in (5, 6):
        p.crack(X(i), Y(j))
p.blower(X(5), Y(2), "up", (X(5), Y(1), X(6), Y(2)), 16, top=5, lift=True, flag=True)
p.ramp("R", "y", X(5), Y(-2), X(6), Y(1), Z4, Z3, "the switchback's last stair")
p.floor("D", X(5), Y(-3), X(6), Y(-2), Z4, "its landing")

# 5. THE RIM: three quarters of the way round the crater ----------------------------------------------------
p.floor("D", X(3), Y(1), X(5), Y(3), Z4, "the balcony: where the second thermal sets glass down")
p.guard(X(3), Y(1), X(4), Y(2), sides=["-x", "-y"])
p.pad("rubber", X(3), Y(3))
p.flag(X(2), Y(4), name="flag 4")
p.floor("D", X(2), Y(5), X(3), Y(6), Z4, "the wind's rock")
p.blower(X(2), Y(5), "-y", (X(-2), Y(4), X(2), Y(4)), 10, gust=(64, 64), flag=True)
# the CRAGS: a crown of rock outside the rim's far sides (a wall behind the walk there, and the silhouette)
CRAGS = {(-7, 2): 10, (-6, 2): 12.5, (-6, 1): 14, (-6, 0): 13, (-6, -1): 15.5, (-6, -2): 14, (-6, -3): 16.5,
         (-6, -4): 15, (-5, -5): 17.5, (-4, -6): 16, (-3, -6): 18.5, (-2, -6): 15.5, (-1, -6): 17, (0, -6): 14.5,
         (1, -6): 16, (2, -6): 13.5, (3, -6): 15, (4, -5): 13, (5, -4): 14, (6, -3): 11}
for (i, j), z in CRAGS.items():
    p.wall(X(i), Y(j), X(i + 1), Y(j + 1), z, note="a crag")
# and a ridge of rock across each lower terrace's ends: nobody walks round the back of the mountain
for cells, z in (([(-13, 5), (-12, 5), (-11, 5)], Z1), ([(10, -6), (11, -6), (12, -6)], Z1),
                 ([(-10, 4), (-9, 4), (-8, 4)], Z2), ([(7, -6), (8, -6)], Z2)):
    for k, (i, j) in enumerate(cells):
        p.wall(X(i), Y(j), X(i + 1), Y(j + 1), z + (2.5, 3.5, 2)[k], note="a ridge")

# 6. THE CRATER: a lake of lava, a causeway down to the throat ----------------------------------------------
p.ramp("K", "y", X(0), Y(-4), X(1), Y(-2), Z4, ZL, "the causeway down")
throat = {(i, j) for i in (-1, 0) for j in (-1, 0)}
spikes(lake - throat - {(0, -4), (0, -3), (0, -2), (3, 1), (3, 2)})

# 7. THE ERUPTION: the throat is a teleport to the vent in the mountain's side, and the vent a cannon -------
VX, VY = 11, 4
p.wall(X(VX - 1), Y(VY), X(VX), Y(VY + 1), Z2 + 0.5, note="the side vent")
p.teleport((X(-1), Y(-1), X(1), Y(1)), (X(VX), Y(VY)), kind="launch", out="+x", extra="speed 384 128 768 height 2")

# 8. THE ISLET ----------------------------------------------------------------------------------------------
IX, IY = 17, 5
p.floor("I", X(IX), Y(IY), X(IX + 4), Y(IY + 5), 0, "the ISLET")
p.octa(X(IX), Y(IY), X(IX + 4), Y(IY + 5))
p.surface("sand", X(IX), Y(IY + 1), X(IX + 3), Y(IY + 3), (235, 215, 140))
p.cup(X(IX + 1), Y(IY + 4))
p.exit("EXIT 0: the islet's cup")

p.clock(X(7), Y(13), 0, "beach")
p.clock(X(10), Y(-8), Z1, "flank")
p.clock(X(-7), Y(3), Z3, "ledge")
p.clock(X(IX + 3), Y(IY + 1), 0, "islet")

R = [(X(6.5), Y(16.5)), (X(4.5), Y(14.2)), (X(2.5), Y(14.5)), (X(0.5), Y(13.5)), (X(-1.5), Y(14.5)),
     (X(-3.5), Y(13.5)), (X(-5.5), Y(13.8)), (X(-5.5), Y(13)), (X(-5.5), Y(10.6)),
     (X(-4.5), Y(11.5)), (X(4.5), Y(11.5)), (X(6.5), Y(9.5)), (X(8), Y(8)), (X(9.5), Y(6.5)),
     (X(11.5), Y(4.5)), (X(11.5), Y(1.5)), (X(10.6), Y(-0.5)), (X(10.5), Y(-4.5)), (X(9.2), Y(-4.4)),
     (X(8.5), Y(-3.5)), (X(8.5), Y(4.3)), (X(7.5), Y(5.5)), (X(6.5), Y(6.5)), (X(5.5), Y(7.5)),
     (X(4.2), Y(7.6)), (X(1.5), Y(7.5)), (X(0.2), Y(7.5))]
R += [(X(-0.3), Y(6.3))]                                                 # the first thermal
p.arcs.add(("main", len(R) - 1))
R += [(X(2.5), Y(6.5)), (X(3.5), Y(6.3)), (X(4.5), Y(5.2)), (X(5.4), Y(3.6)), (X(5.6), Y(2.4))]
R += [(X(4.0), Y(1.8))]                                                  # the second thermal
p.arcs.add(("main", len(R) - 1))
R += [(X(3.5), Y(2.6)), (X(3.5), Y(3.5)), (X(2.5), Y(4.5)), (X(-2.5), Y(4.5)), (X(-3.5), Y(3.5)),
      (X(-4.5), Y(2.5)), (X(-4.5), Y(-2.5)), (X(-3.5), Y(-3.5)), (X(-2.5), Y(-4.5)), (X(0.5), Y(-4.5)),
      (X(0.5), Y(-1.8)), (X(-0.2), Y(-0.4))]
R += [(X(VX + 0.5), Y(VY + 0.5), Z1 + 2)]                                # inside the mountain
p.arcs.add(("main", len(R) - 1))
R += [(X(VX + 3.6), Y(VY + 1.5), Z1 + 8)]                                # the eruption: up to its top...
p.arcs.add(("main", len(R) - 1))
R += [(X(IX + 1.5), Y(IY + 1.8))]                                        # ...and down to the sand
p.arcs.add(("main", len(R) - 1))
R += [(X(IX + 1.5), Y(IY + 4.5))]
p.route = R
p.branches["STONE"] = [(X(8.3), Y(-3.4)), (X(8.5), Y(-0.5)), (X(8.5), Y(2.5)), (X(8.3), Y(4.4))]
p.arcs |= {("STONE", 1), ("STONE", 2), ("STONE", 3)}
p.branches["SLOW"] = [(X(0.5), Y(8.5)), (X(-1.5), Y(7.6)), (X(-2.2), Y(7.5)), (X(-5.5), Y(7.5)), (X(-5.5), Y(6.4)),
                      (X(-4.5), Y(5.8)), (X(-1.2), Y(6.1))]
p.branches["STAIR"] = [(X(6.4), Y(1.5)), (X(5.5), Y(0.8)), (X(5.5), Y(-2.5)), (X(4.5), Y(-2.5)), (X(4.5), Y(0.8))]

p.beat(X(0), Y(14), "Under the cliff", "Rubber, from the beach. Weave the boulders (bumpers) on the path under the "
       "mountain's first cliff; a one-tile stair is cut up through it.")
p.beat(X(1), Y(11.5), "The geyser field", "Three rows of steam vents (pop-up spikes) cross the terrace, each a beat "
       "behind the last: a wave rolling against you. Read it and run the gaps. No rail anywhere; two more rows "
       "guard the stair on the far side.")
p.beat(X(8.5), Y(0.5), "The lava flow", "A steel pad on the near bank: steel WALKS the lava (it rides the spikes; "
       "rubber pops, glass shatters). Stay rubber and it is three exact hops by two stepping stones - for the "
       "heart on the second.")
p.beat(X(0.5), Y(7.5), "The first thermal", "A rubber pad ends the steel; then a glass pad, and a vent that lifts "
       "ONLY glass up the three-unit wall. Steer it onto the ledge above.")
p.beat(X(-3.5), Y(5.8), "...or the switchback", "Not glass? The stair at the terrace's end, then back along the "
       "CRACKED LEDGE: every tile falls away behind the ball. Do not stop.")
p.beat(X(5.5), Y(1.6), "The second thermal", "Round the front of the mountain, and a second vent sets glass on "
       "the rim's balcony. (The stair past it is the switchback's last flight.)")
p.beat(X(0), Y(4.5), "The naked rim", "Rubber again at the pad. One tile wide: the lava lake inside, a three-unit "
       "drop outside, and a wind that gusts toward the lava. Go in the lull.")
p.beat(X(-4.5), Y(-1), "The crown", "Round the back the crags wall the outside, the lava still waits inside; then "
       "the causeway down to the mountain's throat. (A bold rubber ball leaps for the throat from the front "
       "rim instead: three tiles, over lava.)")
p.beat(X(VX + 0.5), Y(VY + 0.5), "The eruption", "The throat swallows the ball (the long dashed line: its trip inside "
       "the mountain) and the vent in the flank - the hole you rolled past on terrace 1 - fires it high over the "
       "sea.", z=Z1 + 3)
p.beat(X(IX + 1.5), Y(IY + 1.8), "The islet", "Sand, so it lands dead. Turn, and roll to the cup.")

if __name__ == "__main__":
    p.build()
