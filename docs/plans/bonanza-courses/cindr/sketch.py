#!/usr/bin/env python3
"""COURSE CINDR, MOUNT CINDER: the sketch (the guide's pipeline step 2; ../CINDR.md is the design sheet).
Host-only; nothing in `make` runs it and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py the
prototypes' props on top of it (a diagonal half tile, a bumper, a cracked tile, a teleport, a life).

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/cindr.bbc)

Climb a volcano in three balls, go down its crater and be thrown out of its side.  The one idea: the MOUNTAIN
SORTS THE BALLS.  Its lava (spikes) is a floor only STEEL can walk; its thermals (updrafts) lift only GLASS up
its cliffs; RUBBER jumps the rest.  The beach and the boulders; the geyser field; the lava flow as steel; the
first thermal as glass (or the switchback and the cracked ledge as rubber); the second thermal; the naked rim in
a gusting wind as rubber; the crown; the throat, which throws the ball out of the flank and over the sea to the
islet.  REFINED (CINDR.md sections 10 - 13): every number here is the course as it passes the course guide.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                    # noqa: E402  (Pen, and the half tile, the bumper, the crack ...)

ORIGIN = 464                                  # CINDR.md section 2: the camera's lattice (64 px of the picture)
WIDTH = 112
HEAD = """
# MOUNT CINDER (CINDR; docs/plans/bonanza-courses/CINDR.md): climb a volcano in three balls, go down its crater
# and be thrown out of its side.  The MOUNTAIN SORTS THE BALLS: its lava (spikes) is a floor only STEEL can
# walk, its thermals (updrafts) lift only GLASS up its cliffs, and RUBBER jumps the rest.  The beach and the
# boulders, the geyser field, the lava flow as steel, the thermals as glass (or the switchback and the cracked
# ledge as rubber), the naked rim in a gusting wind, the crown, and the throat that fires the ball out of the
# flank, over the sea, onto the islet.  REFINED to the course guide (CINDR.md sections 10 - 13).  Written by
# docs/plans/bonanza-courses/cindr/sketch.py --bbc --force; NOT in the build (a test pathway's course).
course CINDR "Mount Cinder"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses glass life spike tube wind
palette 0 dim             # the void is the night sea
music cinder              # its own song (CINDR.md section 16)
medals 60 80
limit 99
target 90
""" % (WIDTH, ORIGIN)


class Cinder(Proto):
    def make_head(self):
        return HEAD


p = Cinder("CINDR", "Mount Cinder", "HARD", "", ["rubber", "steel", "glass"])
p.scale = 1
p.plan_s = 14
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


Z1, Z2, Z3, Z4, ZL = 3, 5, 8, 11, 9          # the four terraces and the lava lake in the crater (terrace 1 is 2
                                            # under terrace 2, so its stair can be half a unit a tile: CINDR.md 11)
terrace("A", 13, 8, 6, 7, 10, Z1, "TERRACE 1, the geyser field")
terrace("B", 10, 6, 4, 5, 7, Z2, "TERRACE 2, the lava flow")
terrace("C", 7, 3, 1, 2, 4, Z3, "TERRACE 3, the cracked ledge")
terrace("D", 5, 2, 2, 2, 2, Z4, "THE RIM")
lake = terrace("L", 4, 2, 2, 2, 2, ZL, "the crater's lava lake")

# 1. THE BEACH, and the stair cut up the mountain's first cliff -----------------------------------------------
BX0, BY0, BX1, BY1 = 22, 37, 29, 42         # the BEACH: black sand under the cliff (CINDR.md section 1)
ZB = 1                                      # the beach, a unit over the sea
p.floor("S", BX0, BY0, BX1, BY1, ZB, "the BEACH")
SX = 23                                     # the stair: 3 wide (x SX .. SX + 2), 4 long at half a unit a tile
p.ramp("P", "y", SX, 33, SX + 3, BY0, Z1, ZB, "the stair cut into the cliff, 3 wide")
p.start = (25, 38)                          # (at (24, 38) a Hercules dither sample on the stair reversed;
                                            # at (24, 39) the Hercules panned in the second thermal: CINDR.md 11)
for x, y in ((22, 38), (26, 38)):           # two boulders at the stair's foot
    p.bumper(x, y)
p.flag(27, 32, name="flag 0")             # on terrace 1 where the route crosses it (the stair's head is a corner
                                            # the autopilot cuts: a flag no route touches is refused, CINDR.md 11)

# 2. THE GEYSER FIELD (terrace 1): steam vents across the band, a wave rolling against you -------------------
GEYSER_P, GEYSER_ON = 128, 64               # up 64 steps of every 128 (1.2 s of 2.3)
GEYSER_ROWS = (25, 23)                      # two rows across the right band (x 32 .. 34), nearest first, a plain
                                            # row between them to wait on (24) and one above (22) before the stair.
                                            # Every cell round them is whole (a half tile beside a timed cell
                                            # crashed the route search's STANDS), so the front band is a run
GEYSER_S0, GEYSER_LAG = 42, 28              # the first row's seed; each row up the band opens LAG steps after the
                                            # one below it - the gap climbs the mountain at 2 tiles in 0.5 s: ride it
for k, y in enumerate(GEYSER_ROWS):
    p.popspikes([(x, y) for x in (32, 33, 34)], GEYSER_P, GEYSER_ON, seed=(GEYSER_S0 - GEYSER_LAG * k) % 128, step=0)
p.ramp("R", "y", 32, 19, 34, 23, Z2, Z1, "the stair to terrace 2, 2 wide, half a unit a tile")
# (a slow rubber ball climbs it; at one unit a tile, the pair held stopped it at y 18.5: CINDR.md section 11)
p.floor("B", 32, 17, 34, 19, Z2, "its landing, two rows deep")
p.flag(32, 18, name="flag 1")             # on the landing's front row, which the route crosses

# 3. THE LAVA FLOW (terrace 2): six rows of it from cliff to edge, two stepping stones -----------------------
LAVA = (29, 19, 32, 25)                     # x 29 .. 31 (terrace 3's cliff to terrace 2's edge), y 19 .. 24
STONES = {(30, 20), (30, 21), (30, 23), (30, 24)}   # x 30: two stones two tiles long, two one-row Hops
p.pad("steel", 31, 18)                      # at the flow's head, beside the stair's landing (the route turns
                                            # through the landing; rubber, for the stones, passes it on row 17)
spikes({(x - CX, y - CY) for x in range(LAVA[0], LAVA[2]) for y in range(LAVA[1], LAVA[3])} -
       {(x - CX, y - CY) for x, y in STONES})
for (x, y) in sorted(STONES):                # the stones stand as high as the lava's crust rides (steel on the
    p.floor("S", x, y, x + 1, y + 1, Z2 + 0.5, "a stone")   # tips is half a unit up): no step anywhere in the flow
p.ramp("F", "y", LAVA[0], LAVA[3], LAVA[2], LAVA[3] + 1, Z2 + 0.5, Z2,
       "the flow's foot: ash, down half a unit to the bank (a drop here was a flight, and the camera panned: G3)")
p.life(30, 21)                              # a heart on the first stone: rubber's reward
p.surface("sand", LAVA[0], LAVA[3], LAVA[2], LAVA[3] + 1, (120, 90, 70))   # ash: steel slows where it steps off
for x in (29, 30):                          # the flow's foot: two rubber pads across the whole bank (a cut:
    p.pad("rubber", x, 26)                  # no steel ball leaves terrace 2's lava for the rim, CINDR.md 11)
p.guard(30, 26, 31, 27, sides=["+y"])       # and steel that slid past the ash stays on terrace 2
p.flag(27, 29, name="flag 2")

# 4. THE THERMALS (terrace 2 to the rim), and the slow way round -------------------------------------------
THERMAL, TTOP = 16, 4
p.pad("glass", X(1), Y(7))
p.blower(X(0), Y(7), "up", (21, 29, 23, 30), THERMAL, top=TTOP, lift=True, flag=True)
p.pad("rubber", X(-2), Y(7))
p.ramp("R", "x", X(-5), Y(7), X(-2), Y(8), Z3, Z2, "the switchback's first stair")
p.floor("C", X(-6), Y(7), X(-5), Y(8), Z3, "its landing")
for i in (-5, -4, -3, -2):
    for j in (5, 6):
        p.crack(X(i), Y(j))
p.pad("glass", 24, 28)                      # the cracked ledge's end: rubber that took the slow way round becomes
                                            # glass for the second thermal (the prototype's last stair, rubber's way
                                            # to the rim, is gone: the planner hopped its foot, CINDR.md section 11)
p.blower(X(5), Y(3), "up", (27, 24, 28, 25), THERMAL, top=TTOP, lift=True, flag=True)   # 2 x 2: glass rises
                                            # straight up the screen (G3), then steps -y onto the balcony

# 5. THE RIM: the front, in a gusting wind, and the left side ---------------------------------------------
p.floor("D", X(3), Y(1), X(5), Y(3), Z4, "the balcony: where the second thermal sets glass down")
p.guard(25, 23, 26, 25, sides=["-x", "-y"])      # the balcony's lava side: glass that drifts too far stops
p.pad("rubber", X(3), Y(3))
p.flag(X(2), Y(4), name="flag 3")
p.floor("D", 21, 27, 22, 28, Z4, "the wind's rock (west of the glass landing: it stood in the way at (24, 27))")
RIMWIND, RIMGUST = 5, (64, 64)              # rubber 5 a step toward the lava in a gust; the pair held INTO it is 5.6:
                                            # lean into the gust and coast, roll in the lull (CINDR.md section 3)
p.blower(21, 27, "-y", (20, 26, 23, 26), RIMWIND, gust=RIMGUST, flag=True)
CRAGS = {(-7, 2): 10, (-6, 2): 12.5, (-6, 1): 14, (-6, 0): 13, (-6, -1): 15.5, (-6, -2): 14, (-6, -3): 16.5,
         (-6, -4): 15, (-5, -5): 17.5, (-4, -6): 16, (-3, -6): 18.5, (-2, -6): 15.5, (-1, -6): 17, (0, -6): 14.5,
         (1, -6): 16, (2, -6): 13.5, (3, -6): 15, (4, -5): 13, (5, -4): 14, (6, -3): 11}
for (i, j), z in CRAGS.items():
    p.wall(X(i), Y(j), X(i + 1), Y(j + 1), z, note="a crag")
for cells, z in (([(-13, 5), (-12, 5), (-11, 5)], Z1), ([(10, -6), (11, -6), (12, -6)], Z1),
                 ([(-10, 4), (-9, 4), (-8, 4)], Z2), ([(7, -6), (8, -6)], Z2)):
    for k, (i, j) in enumerate(cells):
        p.wall(X(i), Y(j), X(i + 1), Y(j + 1), z + (2.5, 3.5, 2)[k], note="a ridge")

# 6. THE CRATER: a lake of lava, a causeway from the rim's front, in the wind, down to the throat ------------
CWX = 21                                    # the causeway's column
p.floor("K", CWX, 25, CWX + 1, 26, Z4, "the causeway's head, off the windy rim")
p.ramp("K", "y", CWX, 23, CWX + 1, 25, ZL, Z4, "the causeway down, 1 wide over the lava")
throat = {(i, j) for i in (-1, 0) for j in (-1, 0)}
spikes(lake - throat - {(CWX - CX, y - CY) for y in (23, 24, 25)} - {(3, 1), (3, 2)})

# the lake holds no ball at rest (rubber and glass burst on it, steel never reaches the rim): no records for a
# ball in its cells (SPEC.md 142.53) - the throat and the causeway keep theirs
LAKE_NOOCC = sorted({(x + CX, y + CY) for (x, y) in lake - throat - {(3, 1), (3, 2)}} -
                    {(x, y) for x in (23, 24) for y in (23, 24)})   # the balcony's lake side: glass passes over it
for _y in sorted({y for _x, y in LAKE_NOOCC}):
    _xs = sorted(x for x, y in LAKE_NOOCC if y == _y and not (x == CWX and y in (23, 24, 25)))
    _a = _xs[0]
    for _k, _x in enumerate(_xs):
        if _k + 1 == len(_xs) or _xs[_k + 1] != _x + 1:
            p.raw("noocclude rect %d %d %d %d" % (_a, _y, _x + 1, _y + 1))
            _a = _xs[_k + 1] if _k + 1 < len(_xs) else None

# 7. THE ERUPTION: the throat is a teleport to the vent in the mountain's side, and the vent a cannon -------
VX, VY = 11, 4
LAUNCH = (256, 96, 768)                     # the vent's throw: 4.5 tiles out, 1.6 across, 1.35 s in the air
p.wall(X(VX - 1), Y(VY), X(VX), Y(VY + 1), Z1 + 3.5, note="the side vent")
p.teleport((X(-1), Y(-1), X(1), Y(1)), (X(VX), Y(VY)), kind="launch", out="+x", extra="speed %d %d %d height 2" % LAUNCH)

# 8. THE ISLET ----------------------------------------------------------------------------------------------
ISL = (35, 22, 44, 35)                      # the ISLET: x 35 .. 43, y 22 .. 34
p.floor("I", *ISL, 0, "the ISLET")
p.guard(*ISL, sides=["+x", "-y", "+y"])  # a rail on three sides (the throw comes in over the open -x)
for (x0, y0, x1, y1) in ((ISL[0], ISL[1], ISL[2], 30), (ISL[0], 30, 41, 31), (42, 30, ISL[2], 31),
                         (ISL[0], 31, ISL[2], ISL[3])):  # black sand all over (the cup's tile aside): a throw
    p.surface("sand", x0, y0, x1, y1, (235, 215, 140))    # comes down soft and stays
CUP = (41, 30)                              # where the throw comes to rest
p.cup(*CUP)

# the clocks: the clock study's pick (cindr/CLOCKS.md) is a little VOLCANO whose plume grows down the course -
# frames the tool has not got yet (clocks/frames.py, the study's scratch).  They are named here the moment
# tools/bbcourse.py knows them (CLOCKS.md, "Tool support"); until then the tool's default crystal, the cheapest
CLOCK_FRAMES = ("cone0", "cone1", "cone2")
INTERIM = (None,) * 3


def _frames():
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else INTERIM
    except Exception:
        return INTERIM


_FR = _frames()
p.clock(22, 41, ZB, "beach", frame=_FR[0])   # the beach's far corner: in the start's window, 20 columns from the next
p.clock(28, 23, Z3, "ledge", frame=_FR[1])   # terrace 3, behind the second thermal: in view from the flow to the rim
p.clock(42, 33, 0, "islet", frame=_FR[2])    # low on the islet: 200 lines under the bank clock (G10)

import art as ART                            # noqa: E402  (the course's art: cindr/art.py, ART.md)
p.comment("ART (docs/plans/bonanza-courses/cindr/art.py draws the files and places them: cindr/ART.md)")
for _ln in ART.lines():
    p.raw(_ln)

p.route = [(25.5, 38.5), (24.5, 32.4), (27.5, 32.2), (33.5, 26.5), (32.8, 17.5), (31.5, 18.5),
           (30.5, 26.3), (29.3, 26.5), (29.4, 27.5), (28.5, 28.5), (27.5, 29.5), (23.5, 29.5), (22.3, 29.5), (22.5, 27.6), (22.4, 28.6),
           (25.5, 28.5), (26.5, 27.0), (27.0, 25.5), (26.3, 23.8), (25.5, 25.5), (24.5, 26.5), (21.5, 26.5),
           (21.5, 24.0), (21.5, 22.5), (39.5, 28.5), (CUP[0] + 0.5, CUP[1] + 0.5)]
# each branch forks at a main way and ends on one, so its run rejoins the route and finishes in the cup
p.branches["STONE"] = [(32.5, 17.5), (30.5, 17.5), (30.5, 20.8), (30.5, 23.8), (30.3, 26.3)]   # rubber over the stones
p.branches["SLOW"] = [(27.5, 29.5), (22.5, 30.5), (20.5, 29.6), (19.8, 29.5), (16.5, 29.5), (16.5, 28.5),
                      (21.6, 28.5), (22.4, 28.6)]   # rubber: the switchback, rolling over the cracks, glass at
                                                    # the ledge's end, and back on the route for the second thermal

if __name__ == "__main__":
    p.head = HEAD
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "cindr.bbc"))
