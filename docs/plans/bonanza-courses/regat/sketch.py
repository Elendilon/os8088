#!/usr/bin/env python3
"""COURSE REGAT, GLACIER REGATTA: the sketch (the guide's pipeline step 2; ../REGAT.md is the design sheet).
Host-only; nothing in `make` runs it and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py the
prototypes' props on top of it (a diagonal half tile, a bumper, a cracked tile).

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/regat.bbc)

A frozen lake raced like a regatta.  The one idea: ICE + WIND = SAILING.  On ice the arrows hardly bite (one
unit of force an arrow, against four to eight on snow, and nothing brakes), so the WIND is the engine - and the
ball decides what it does to you: glass is pushed twice as hard as rubber (the ice yacht), steel a quarter (the
anchor).  The jetty; the DOWNWIND REACH and the CREVASSE as glass (the crevasse's draught lifts only glass); the
BUOY SLALOM in a gusting crosswind, as glass; THIN ICE as rubber; the STRAIT into a headwind as steel; the FLOES
in gusts from each side, as rubber; the LIGHTHOUSE.  REFINED (REGAT.md sections 10 - 13): every number here is
the course as it passes the course guide.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                    # noqa: E402  (Pen, and the half tile, the bumper, the crack)

ORIGIN = 304                                  # REGAT.md section 2: the camera's lattice (64 px of the picture)
WIDTH = 120
HEAD = """
# GLACIER REGATTA (REGAT; docs/plans/bonanza-courses/REGAT.md): a frozen lake raced like a regatta.  ICE +
# WIND = SAILING: on ice the arrows hardly bite and nothing brakes, so the WIND is the engine, and the ball you
# are decides what it does to you - glass is pushed twice as hard as rubber (the ice yacht), steel a quarter
# (the anchor).  The DOWNWIND REACH and the CREVASSE as glass (its draught lifts glass alone), the BUOY SLALOM
# in a gusting crosswind as glass, THIN ICE as rubber, the STRAIT into a headwind as steel, the FLOES in gusts
# from each side as rubber, the LIGHTHOUSE.  REFINED to the course guide (REGAT.md sections 10 - 13).  Written
# by docs/plans/bonanza-courses/regat/sketch.py --bbc --force; NOT in the build (a test pathway's course).
course REGAT "Glacier Regatta"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses glass spring wind
palette 1 ground 1        # the void is the lake's open water
music regatta             # its own song (REGAT.md section 16)
medals 60 78
limit 99
target 90
""" % (WIDTH, ORIGIN)


class Regatta(Proto):
    def make_head(self):
        return HEAD


p = Regatta("REGAT", "Glacier Regatta", "MEDIUM", "", ["rubber", "glass", "steel"])
ICE, SNOW, ROCK, WOOD, RED = (190, 235, 250), (245, 245, 250), (150, 150, 165), (200, 150, 95), (220, 80, 80)
for s, c in (("J", WOOD), ("G", ICE), ("L", ICE), ("N", SNOW), ("M", SNOW), ("R", ROCK), ("F", SNOW), ("T", ICE),
             ("H", (235, 235, 240))):
    p.col(s, c)
p.scale = 1
p.plan_s = 16

ZJ, ZG, ZM, ZL = 4.5, 3.5, 6, 3       # the jetty; the glacier's SHELF; the MORAINE across the crevasse; the LAKE
ZA, ZT = ZL + 2, ZL + 3               # the lighthouse's apron and terrace
TAILWIND = 6                          # the reach's two fans: glass 12 a step, rubber 6, steel 1 (REGAT.md 3)
DRAUGHT, DTOP = 15, 3                 # the crevasse's updraft: glass 30 a step against gravity's 24 (it rises),
                                      # rubber 15 and steel 3 (they fall); its top 3 units over the shelf
CROSS, CROSSG = 2, (64, 64)           # the slalom's crosswind: glass 4 a step against the arrows' 2, in gusts
HEADWIND = 6                          # the strait's: rubber 6 and glass 12 against 2; steel 1 (it leans through)
FLOEW, FLOEG = 6, (64, 64)            # the floes' two fans, gusting in turn
SPRING = 512


def sheet(sec, rows, z, ice=True, thick=None):
    """a floor with an irregular shore: rows = {wy: (x0, x1)}; where the shore steps ONE cell between two rows
    the step is filled with a diagonal half tile (the prototype's)"""
    ys = sorted(rows)
    for y in ys:
        x0, x1 = rows[y]
        p.floor(sec, x0, y, x1, y + 1, z)
    halves = []
    for y in ys:
        x0, x1 = rows[y]
        for yy, upper in ((y - 1, True), (y + 1, False)):
            if yy not in rows:
                continue
            a0, a1 = rows[yy]
            if a0 == x0 - 1:
                halves.append((x0 - 1, y, "right" if upper else "down"))
            if a1 == x1 + 1:
                halves.append((x1, y, "up" if upper else "left"))
    laid = []
    for x, y, side in halves:
        if (x, y) not in p.cells:
            p.half(sec, side, x, y, z)
            laid.append((x, y))
    xs0, xs1 = min(r[0] for r in rows.values()) - 1, max(r[1] for r in rows.values()) + 1
    if ice:
        for y in ys:
            p.surface("ice", rows[y][0], y, rows[y][1], y + 1, ICE)
        for x, y in laid:
            p.surface("ice", x, y, x + 1, y + 1, ICE)
    if thick:
        p.float(xs0, ys[0], xs1, ys[-1] + 1, thick)


# 1. THE JETTY and the BOATHOUSE: the start, as rubber, on plain boards -----------------------------------------
p.floor("J", 4, 8, 9, 12, ZJ, "the JETTY, 5 x 4")
p.float(4, 8, 9, 12, 1)
p.guard(4, 8, 9, 12, sides=["-x", "+y", "-y"])
p.guard(8, 8, 9, 10, sides=["+x"])
p.guard(8, 11, 9, 12, sides=["+x"])
p.wall(4, 5, 8, 8, ZJ + 2.5, col=RED, note="the BOATHOUSE", thick=3.5)
p.wall(4, 6, 8, 7, ZJ + 3.5, col=RED, note="its ridge", thick=4.5)
p.start = (5, 10)
p.ramp("J", "x", 9, 10, 11, 11, ZJ, ZG, "the SLIPWAY, 1 wide: down onto the ice")
p.float(9, 10, 11, 11, 1)
p.guard(9, 10, 11, 11, sides=["-y", "+y"])
p.floor("J", 11, 10, 13, 11, ZG, "the HARD at the slipway's foot: plain boards for the pad and the flag")
p.float(11, 10, 13, 11, 1)
p.guard(11, 10, 13, 11, sides=["-y", "+y"])
p.pad("glass", 11, 10)
p.flag(12, 10, ball="glass", name="flag 0")

# 2. THE DOWNWIND REACH: the glacier's shelf, a tailwind the length of it, and THE CREVASSE ----------------------
SHELF = {8: (14, 27), 9: (13, 27), 10: (13, 27), 11: (13, 27), 12: (13, 27), 13: (15, 27)}
LIP = 27                              # the crevasse is x LIP .. LIP + 3, four tiles of open water
MX0 = LIP + 4                         # the moraine's first column
sheet("G", SHELF, ZG, thick=2)
p.guard(15, 13, 27, 14, sides=["+y"])
p.guard(13, 12, 15, 13, sides=["+y"])
p.guard(13, 9, 14, 10, sides=["-x"])
p.guard(13, 11, 14, 13, sides=["-x"])
p.floor("G", 20, 7, 21, 8, ZG, "the second fan's perch")
p.surface("ice", 20, 7, 21, 8, ICE)
p.float(20, 7, 21, 8, 2)
p.blower(13, 9, "+x", (14, 8, 21, 13), TAILWIND, flag=True)
p.blower(20, 7, "+x", (20, 8, LIP + 3, 13), TAILWIND, flag=True)   # (over the crevasse too: it carries the yacht)
p.blower(LIP - 1, 13, "up", (LIP, 8, LIP + 3, 13), DRAUGHT, top=DTOP)
# the glacier's seracs: its broken face, behind the reach (up the screen of it: they hide nothing)
for x0, x1, h in ((14, 16, 2.5), (16, 17, 4), (17, 19, 3), (22, 24, 3.5), (24, 25, 2), (25, 27, 4.5)):
    p.wall(x0, 6, x1, 8, ZG + h, col=ICE, thick=h + 2)
for x0, x1, h in ((15, 17, 5.5), (17, 20, 4.5), (20, 22, 6.5), (22, 25, 5), (25, 26, 6)):
    p.wall(x0, 4, x1, 6, ZG + h, col=ICE, thick=h + 2)

# 3. THE MORAINE: two units over the shelf across the crevasse; deep snow to land on, a ramp down to the lake ----
p.floor("M", MX0, 7, 38, 13, ZM, "the MORAINE, across the crevasse")
p.float(MX0, 7, 38, 13, 2.5)
p.surface("sand", MX0, 8, MX0 + 4, 13, SNOW)      # deep snow: the yacht sinks onto it and stops
p.guard(MX0, 7, 38, 8, sides=["-y"])
p.guard(37, 7, 38, 13, sides=["+x"])
p.guard(MX0, 12, 34, 13, sides=["+y"])
p.ramp("M", "y", 34, 13, 37, 16, ZM, ZL, "the moraine's ramp down to the lake, 3 wide")
p.float(34, 13, 37, 16, 1)
p.guard(34, 13, 35, 16, sides=["-x"])
p.guard(36, 13, 37, 16, sides=["+x"])

# 4. THE BUOY SLALOM: the open lake, a crosswind in gusts, strings of buoys from each shore in turn --------------
LX0, LX1, LY0, LY1 = 26, 37, 16, 33
p.floor("L", LX0, LY0, LX1, LY1, ZL, "the LAKE")
p.surface("sand", LX0, LY0, LX1, LY0 + 2, SNOW)   # the SHORE: deep snow where the ramp comes down (glass arrives at the
p.surface("ice", LX0, LY0 + 2, LX1, LY1, ICE)     # cap and would meet the first boom at it), then the open ice
p.float(LX0, LY0, LX1, LY1, 0.5)
p.wall(LX0 - 1, LY0 + 2, LX0, LY1, ZL + 1, col=ICE, bounce=True, note="the lee BANK: a bumper", thick=1.5)
p.floor("L", LX0 - 1, LY0, LX0, LY0 + 1, ZL, "the lake clock's tile")
p.floor("L", LX0 - 1, LY0 + 1, LX0, LY0 + 2, ZL, "the bank's end")
p.float(LX0 - 1, LY0, LX0, LY0 + 2, 0.5)
p.guard(LX0 - 1, LY0, 34, LY0 + 1, sides=["-y"])
p.guard(LX0 - 1, LY0, LX0, LY0 + 2, sides=["-x"])
p.guard(LX1 - 1, LY0, LX1, 24, sides=["+x"])
p.guard(LX1 - 1, 25, LX1, LY1, sides=["+x"])
p.guard(LX0, LY1 - 1, 35, LY1, sides=["+y"])
p.guard(36, LY1 - 1, LX1, LY1, sides=["+y"])
p.floor("L", LX1, 24, LX1 + 1, 25, ZL, "the slalom's fan")
p.surface("ice", LX1, 24, LX1 + 1, 25, ICE)
p.float(LX1, 24, LX1 + 1, 25, 0.5)
p.guard(LX1, 24, LX1 + 1, 25, sides=["+x", "-y", "+y"])
p.blower(LX1, 24, "-x", (LX0, 19, LX1 - 1, 30), CROSS, gust=CROSSG, flag=True)
BOOMS = [(19, range(32, 37)), (22, range(26, 31)), (26, range(32, 37)), (29, range(27, 32))]
for by, xs in BOOMS:
    for bx in xs:
        p.bumper(bx, by)
p.floor("N", 35, LY1, 36, LY1 + 3, ZL, "the slalom's exit: one lane of plain snow for the pad and the flag")
p.float(35, LY1, 36, LY1 + 3, 0.5)
p.guard(35, LY1, 36, LY1 + 3, sides=["-x", "+x"])
p.pad("rubber", 35, LY1)
p.flag(35, LY1 + 1, name="flag 1")

# 5. THIN ICE: cracked tiles over open water --------------------------------------------------------------------
THIN = ["..###.",
        ".####.",
        "###.##",
        "##.###",
        ".###.."]
for j, row in enumerate(THIN):
    for i, ch in enumerate(row):
        if ch == "#":
            x, y = 33 + i, 36 + j
            p.floor("T", x, y, x + 1, y + 1, ZL)
            p.crack(x, y)
p.float(33, 36, 39, 41, 0.25)

# 6. DROP ANCHOR: the anchor rock, the steel pad, and THE STRAIT into a headwind -------------------------------
p.floor("R", 33, 41, 38, 45, ZL, "the ANCHOR ROCK")
p.float(33, 41, 38, 45, 1)
p.guard(33, 41, 34, 45, sides=["-x"])
p.guard(33, 44, 38, 45, sides=["+y"])
p.guard(33, 41, 34, 42, sides=["-y"])
p.guard(37, 41, 38, 42, sides=["-y", "+x"])
p.guard(37, 44, 38, 45, sides=["+x"])
p.pad("steel", 36, 43)
p.floor("L", 38, 42, 47, 44, ZL, "THE STRAIT: ice, 2 wide, 9 long")
p.surface("ice", 38, 42, 47, 44, ICE)
p.float(38, 42, 47, 44, 0.5)
p.guard(38, 43, 47, 44, sides=["+y"])
for x0, x1, h in ((38, 40, 2), (40, 41, 3), (41, 43, 1.5), (43, 44, 3.5), (44, 46, 2), (46, 47, 1)):
    p.wall(x0, 41, x1, 42, ZL + h, col=ROCK, thick=h + 1)
p.floor("N", 47, 40, 52, 45, ZL, "the BEACH")
p.float(47, 40, 52, 45, 1)
p.surface("sand", 48, 41, 51, 45, SNOW)
p.guard(51, 40, 52, 45, sides=["+x"])
p.guard(47, 44, 52, 45, sides=["+y"])
p.guard(47, 40, 48, 42, sides=["-x"])
p.guard(47, 44, 48, 45, sides=["-x"])
p.blower(47, 42, "-x", (38, 42, 46, 43), HEADWIND, flag=True)
p.pad("rubber", 48, 40)

# 7. BEATING UPWIND: floes a tile apart, each sharing one row with the next, gusts from each side in turn -----------------------------------------
FLOES = [(47, 35, 51, 39), (42, 32, 46, 36), (47, 29, 51, 33), (42, 27, 46, 30)]   # each shares a row with the next
CUTS = ["down", "up left", "right down", "up"]
for (x0, y0, x1, y1), cuts in zip(FLOES, CUTS):
    p.floor("F", x0, y0, x1, y1, ZL)
    for side in cuts.split():
        cx, cy = {"up": (x0, y0), "right": (x1 - 1, y0), "left": (x0, y1 - 1), "down": (x1 - 1, y1 - 1)}[side]
        p.cut(cx, cy, side)
    p.float(x0, y0, x1, y1, 0.75)
p.floor("R", 41, 31, 42, 32, ZL, "the west fan's rock")
p.floor("R", 51, 34, 52, 35, ZL, "the east fan's rock")
p.float(41, 31, 42, 32, 0.75)
p.float(51, 34, 52, 35, 0.75)
p.blower(41, 31, "+x", (42, 28, 50, 38), FLOEW, gust=FLOEG, flag=True)
p.blower(51, 34, "-x", (42, 28, 50, 38), FLOEW, gust=FLOEG, seed=64, flag=True)
p.flag(48, 38, name="flag 2")
p.spring(44, 27, SPRING)

# 8. THE LIGHTHOUSE: a rock in two steps, the tower at its back, the cup under it ------------------------------
p.floor("R", 42, 23, 49, 26, ZA, "the APRON: the spring's landing")
p.float(42, 23, 49, 26, 2)
p.surface("sand", 42, 23, 46, 26, SNOW)
p.guard(48, 23, 49, 26, sides=["+x"])
p.guard(46, 25, 49, 26, sides=["+y"])
p.guard(42, 23, 43, 26, sides=["-x"])
p.ramp("R", "y", 46, 21, 49, 23, ZT, ZA, "the rock's ramp, 3 wide")
p.float(46, 21, 49, 23, 3)
p.guard(48, 21, 49, 23, sides=["+x"])
p.floor("R", 42, 16, 49, 21, ZT, "the TERRACE")
p.float(42, 16, 49, 21, 3)
p.guard(42, 16, 43, 21, sides=["-x"])
p.guard(48, 16, 49, 21, sides=["+x"])
p.guard(42, 16, 45, 17, sides=["-y"])
ZTOP = ZT + 7
p.floor("H", 45, 14, 48, 17, ZT + 1.5, "the LIGHTHOUSE's plinth")
p.float(45, 14, 48, 17, 4.5)
p.floor("H", 46, 15, 47, 16, ZTOP, "the TOWER; its top is a floor for the lamp (the last clock)")
p.float(46, 15, 47, 16, ZTOP - ZL)
p.wall(43, 13, 45, 15, ZT + 2.5, col=RED, note="the keeper's cottage", thick=4)
p.cup(43, 18)

# bergs: scenery in the open water (walls: nothing to stand on)
for bx, by, w, d, h in ((20, 18, 2, 2, 1.5), (18, 23, 1, 2, 1), (26, 36, 2, 2, 1.75), (29, 38, 1, 1, 0.75),
                       (31, 4, 2, 1, 1.5), (33, 3, 1, 1, 0.75), (53, 27, 2, 2, 1.5)):
    p.wall(bx, by, bx + w, by + d, ZL - 0.5 + h, col=ICE, thick=h + 0.25)

p.clock(4, 11, ZJ, "jetty")
p.clock(LX0 - 1, LY0, ZL, "lake")
p.clock(51, 44, ZL, "beach")
p.clock(46, 15, ZTOP, "the lighthouse's lamp")

p.route = [(5.5, 10.5), (9, 10.5), (11.5, 10.5), (12.5, 10.5), (14.5, 10.5), (20.5, 10.5), (26.5, 10.5),
           (MX0 + 1.5, 10.5), (35.5, 11.5), (35.5, 14), (35.5, 17.5), (30.5, 18.5), (30.5, 19.5), (33.5, 21),
           (33.5, 22.5), (30.5, 24.5), (30.5, 26.5), (33.5, 28), (34.5, 29.5), (35.5, 31.5), (35.5, LY1 + .5),
           (35.5, LY1 + 2.5), (35.5, 36.5), (36.5, 37.5), (37.5, 38.5), (36.5, 39.5), (35.5, 40.5), (35.5, 42.5),
           (36.5, 43.5), (38.5, 43), (46.5, 43), (49.5, 43), (48.5, 40.5), (48.5, 37.5), (49.5, 35.5),
           (43.5, 35.5), (43.5, 32.5), (49.5, 32.5), (49.5, 29.5), (44.5, 29.5), (44.5, 27.5), (44.5, 24.5), (47.5, 24), (47.5, 22), (47.5, 19.5),
           (43.5, 18.5)]

if __name__ == "__main__":
    p.head = HEAD
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "regat.bbc"))
