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
from penkit import DIRV                       # noqa: E402

ORIGIN = 176                                  # REGAT.md section 2: the camera's lattice (64 px of the picture)
WIDTH = 104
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
CROSS, CROSSG = 2, (32, 96)           # the slalom's crosswind: glass 4 a step against the arrows' 2, in gusts
HEADWIND = 6                          # the strait's: rubber 6 and glass 12 against 2; steel 1 (it leans through)
FLOEW, FLOEG = 6, (64, 64)            # the floes' two fans, gusting in turn
SPRING = 512
FANY = 22                             # the slalom fan's row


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


def guard(*a, keep=False, **k):
    """a rail is BYTES: every rail post is blocks and occluder records, and the RECB 8 form of one part may not
    pass 65,024 (SPEC.md 141.15.7).  So only the rails that keep a fall from being unfair are laid: the lake's
    south shore (the booms throw the ball at it), the apron the spring lands on, the plinth (REGAT.md 11)"""
    if keep:
        p.guard(*a, **k)


# 1. THE JETTY: the start, as rubber, on plain boards -----------------------------------------
p.floor("J", 6, 7, 9, 11, ZJ, "the JETTY, 3 x 4")
p.float(6, 7, 9, 11, 1)
guard(6, 7, 9, 11, sides=["-x", "+y", "-y"])
guard(8, 7, 9, 10, sides=["+x"])
p.start = (7, 9)
p.ramp("J", "x", 9, 10, 11, 11, ZJ, ZG, "the SLIPWAY, 1 wide: down onto the ice")
p.float(9, 10, 11, 11, 1)
guard(9, 10, 11, 11, sides=["-y", "+y"])
p.floor("J", 11, 10, 13, 12, ZG, "the HARD at the slipway's foot, 2 deep: plain boards for the pad and the flag")
p.float(11, 10, 13, 12, 1)
guard(11, 10, 13, 11, sides=["-y"])
guard(11, 11, 13, 12, sides=["+y"])
guard(11, 11, 12, 12, sides=["-x"])     # (the second row: the pad's rail would stand in front of it, REGAT.md 11)
p.pad("glass", 11, 10)
p.flag(12, 10, ball="glass", name="flag 0")

# 2. THE DOWNWIND REACH: the glacier's shelf, a tailwind the length of it, and THE CREVASSE ----------------------
SHELF = {8: (14, 27), 9: (13, 27), 10: (13, 27), 11: (13, 27), 12: (13, 27), 13: (15, 27)}
LIP = 27                              # the crevasse is x LIP .. LIP + 3, four tiles of open water
MX0 = LIP + 4                         # the moraine's first column
sheet("G", SHELF, ZG, thick=2)
guard(15, 13, 27, 14, sides=["+y"])
guard(13, 12, 15, 13, sides=["+y"])
guard(13, 9, 14, 10, sides=["-x"])
guard(13, 12, 14, 13, sides=["-x"])
p.floor("G", 20, 7, 21, 8, ZG, "the second fan's perch")
p.surface("ice", 20, 7, 21, 8, ICE)
p.float(20, 7, 21, 8, 2)
p.blower(13, 9, "+x", (14, 8, 21, 13), TAILWIND, flag=True)
p.blower(20, 7, "+x", (20, 8, LIP + 3, 13), TAILWIND, flag=True)   # (over the crevasse too: it carries the yacht)
p.blower(LIP - 1, 13, "up", (LIP, 8, LIP + 3, 13), DRAUGHT, top=DTOP)
# (no seracs behind the reach: a wall the ball never meets is blocks and records, REGAT.md 11)

# 3. THE MORAINE: two units over the shelf across the crevasse; deep snow to land on, a ramp down to the lake ----
p.floor("M", MX0, 7, 38, 13, ZM, "the MORAINE, across the crevasse")
p.float(MX0, 7, 38, 13, 2.5)
p.surface("sand", MX0, 8, MX0 + 4, 13, SNOW)      # deep snow: the yacht sinks onto it and stops
guard(MX0, 7, 38, 8, sides=["-y"])
guard(37, 7, 38, 13, sides=["+x"])
guard(MX0, 12, 34, 13, sides=["+y"])
p.ramp("M", "y", 34, 13, 37, 16, ZM, ZL, "the moraine's ramp down to the lake, 3 wide")
p.float(34, 13, 37, 16, 1)
guard(34, 13, 35, 16, sides=["-x"])
guard(36, 13, 37, 16, sides=["+x"])

# 4. THE BUOY SLALOM: the open lake, a crosswind in gusts, two strings of buoys from each shore in turn ----------
LX0, LX1, LY0, LY1 = 26, 37, 16, 25
p.floor("L", LX0, LY0, LX1, LY1, ZL, "the LAKE")
p.surface("sand", LX0, LY0, LX1, LY0 + 2, SNOW)   # the SHORE: deep snow where the ramp comes down (glass arrives at the
p.surface("ice", LX0, LY0 + 2, LX1, LY1, ICE)     # cap and would meet the first boom at it), then the open ice
p.float(LX0, LY0, LX1, LY1, 0.5)
p.wall(LX0 - 1, LY0 + 2, LX0, LY1, ZL + 1, col=ICE, bounce=True, note="the lee BANK: a bumper", thick=1.5)
p.floor("L", LX0 - 1, LY0, LX0, LY0 + 1, ZL, "the lake clock's tile")
p.floor("L", LX0 - 1, LY0 + 1, LX0, LY0 + 2, ZL, "the bank's end")
p.float(LX0 - 1, LY0, LX0, LY0 + 2, 0.5)
guard(LX0 - 1, LY0, 34, LY0 + 1, sides=["-y"])
guard(LX0 - 1, LY0, LX0, LY0 + 2, sides=["-x"])
guard(LX1 - 1, LY0, LX1, FANY, sides=["+x"])
guard(LX1 - 1, FANY + 1, LX1, LY1, sides=["+x"])
guard(LX0, LY1 - 1, 35, LY1, sides=["+y"], keep=True)
p.floor("L", LX1, FANY, LX1 + 1, FANY + 1, ZL, "the slalom's fan")
p.surface("ice", LX1, FANY, LX1 + 1, FANY + 1, ICE)
p.float(LX1, FANY, LX1 + 1, FANY + 1, 0.5)
guard(LX1, FANY, LX1 + 1, FANY + 1, sides=["+x", "-y", "+y"])
p.blower(LX1, FANY, "-x", (LX0, LY0 + 2, LX1 - 1, LY1 - 1), CROSS, gust=CROSSG, flag=True)
BOOMS = [(20, range(31, 37))]           # one string, from the fan's shore: round its west end
for by, xs in BOOMS:
    for bx in xs:
        p.bumper(bx, by)
p.floor("N", 35, LY1, 37, LY1 + 3, ZL, "the slalom's exit: two lanes of plain snow for the pads and the flag")
p.floor("N", 37, LY1, 38, LY1 + 1, ZL, "a stub east of the pads: no rail stands in front of them (REGAT.md 11)")
p.float(35, LY1, 38, LY1 + 3, 0.5)
guard(35, LY1, 36, LY1 + 3, sides=["-x"])
guard(36, LY1 + 1, 37, LY1 + 3, sides=["+x"])
guard(37, LY1, 38, LY1 + 1, sides=["+x", "+y", "-y"])
p.pad("rubber", 35, LY1)
p.pad("rubber", 36, LY1)                # both lanes: no glass ball leaves the lake (REGAT.md 3)
p.flag(35, LY1 + 1, name="flag 1")

# 5. THIN ICE: cracked tiles over open water; x 35 is a straight line of them -----------------------------------
TY = LY1 + 3                          # its first row
THIN = ["..###.",
        ".####.",
        "###.##",
        "###.##",
        ".###.."]
for j, row in enumerate(THIN):
    for i, ch in enumerate(row):
        if ch == "#":
            x, y = 33 + i, TY + j
            p.floor("T", x, y, x + 1, y + 1, ZL)
            p.crack(x, y)
p.float(33, TY, 39, TY + 5, 0.25)

# 6. DROP ANCHOR: the anchor rock, the steel pad, and THE STRAIT into a headwind -------------------------------
RY = TY + 5                           # the rock's first row
p.floor("R", 33, RY, 38, RY + 4, ZL, "the ANCHOR ROCK")
p.float(33, RY, 38, RY + 4, 1)
guard(33, RY, 34, RY + 4, sides=["-x"])
guard(33, RY + 3, 38, RY + 4, sides=["+y"])
guard(33, RY, 34, RY + 1, sides=["-y"])
guard(37, RY, 38, RY + 1, sides=["-y", "+x"])
guard(37, RY + 3, 38, RY + 4, sides=["+x"])
p.pad("steel", 36, RY + 2)
p.floor("L", 38, RY + 1, 47, RY + 3, ZL, "THE STRAIT: ice, 2 wide, 9 long")
p.surface("ice", 38, RY + 1, 47, RY + 3, ICE)
p.float(38, RY + 1, 47, RY + 3, 0.5)
guard(38, RY + 2, 47, RY + 3, sides=["+y"])
# (the strait's north shore is open water: its rock teeth were bytes, REGAT.md 11)
p.floor("N", 47, RY - 1, 52, RY + 4, ZL, "the BEACH")
p.float(47, RY - 1, 52, RY + 4, 1)
p.surface("sand", 48, RY, 51, RY + 4, SNOW)
guard(51, RY - 1, 52, RY + 4, sides=["+x"])
guard(47, RY + 3, 52, RY + 4, sides=["+y"])
guard(47, RY - 1, 48, RY + 1, sides=["-x"])
guard(47, RY + 3, 48, RY + 4, sides=["-x"])
p.blower(47, RY + 1, "-x", (38, RY + 1, 46, RY + 2), HEADWIND, flag=True)
p.pad("rubber", 48, RY - 1)

# 7. BEATING UPWIND: floes a tile apart, each sharing one row with the next, gusts from each side in turn --------
FY = RY - 6                           # the first floe's first row
FLOES = [(47, FY, 51, FY + 4), (42, FY - 3, 46, FY + 1)]
CUTS = ["down", "up left"]
for (x0, y0, x1, y1), cuts in zip(FLOES, CUTS):
    p.floor("F", x0, y0, x1, y1, ZL)
    for side in cuts.split():
        cx, cy = {"up": (x0, y0), "right": (x1 - 1, y0), "left": (x0, y1 - 1), "down": (x1 - 1, y1 - 1)}[side]
        p.cut(cx, cy, side)
    p.float(x0, y0, x1, y1, 0.75)
p.floor("R", 41, FY - 2, 42, FY - 1, ZL, "the west fan's rock")
p.floor("R", 51, FY + 1, 52, FY + 2, ZL, "the east fan's rock")
p.float(41, FY - 2, 42, FY - 1, 0.75)
p.float(51, FY + 1, 52, FY + 2, 0.75)
p.blower(41, FY - 2, "+x", (42, FY - 3, 50, FY + 4), FLOEW, gust=FLOEG, flag=True)
p.blower(51, FY + 1, "-x", (42, FY - 3, 50, FY + 4), FLOEW, gust=FLOEG, seed=64, flag=True)
p.flag(48, FY + 3, name="flag 2")
SPY = FY - 3
p.spring(44, SPY, SPRING)

# 8. THE LIGHTHOUSE: a rock in two steps, the tower at its back, the cup under it ------------------------------
LH = 41                               # the rock's west column; it is 6 wide
AY = SPY - 4                          # the apron's first row
p.floor("R", LH, AY, LH + 6, AY + 3, ZA, "the APRON: the spring's landing")
p.float(LH, AY, LH + 6, AY + 3, 2)
p.surface("sand", LH, AY, LH + 3, AY + 3, SNOW)
guard(LH + 5, AY, LH + 6, AY + 3, sides=["+x"], keep=True)
guard(LH + 3, AY + 2, LH + 6, AY + 3, sides=["+y"], keep=True)
guard(LH, AY, LH + 1, AY + 3, sides=["-x"])
p.ramp("R", "y", LH + 3, AY - 2, LH + 6, AY, ZT, ZA, "the rock's ramp, 3 wide")
p.float(LH + 3, AY - 2, LH + 6, AY, 3)
guard(LH + 5, AY - 2, LH + 6, AY, sides=["+x"])
TY0 = AY - 6                          # the terrace's first row
p.floor("R", LH, TY0, LH + 6, AY - 2, ZT, "the TERRACE")
p.float(LH, TY0, LH + 6, AY - 2, 3)
guard(LH, TY0, LH + 1, AY - 2, sides=["-x"])
guard(LH + 5, TY0, LH + 6, AY - 2, sides=["+x"])
guard(LH, TY0, LH + 2, TY0 + 1, sides=["-y"])
ZTOP = ZT + 4
p.floor("H", LH + 2, TY0 - 2, LH + 5, TY0 + 1, ZT + 1.5, "the LIGHTHOUSE's plinth")
p.float(LH + 2, TY0 - 2, LH + 5, TY0 + 1, 4.5)
guard(LH + 2, TY0 - 2, LH + 5, TY0 + 1, sides=["-y", "+x"], keep=True)
p.floor("H", LH + 3, TY0 - 1, LH + 4, TY0, ZTOP, "the TOWER; its top is a floor for the lamp (the last clock)")
p.float(LH + 3, TY0 - 1, LH + 4, TY0, ZTOP - ZL)
p.wall(LH, TY0 - 2, LH + 2, TY0 - 1, ZT + 2.5, col=RED, note="the keeper's cottage", thick=4)
CUP = (LH + 4, TY0 + 2)                # at the ramp's head
p.cup(*CUP)

p.clock(6, 10, ZJ, "jetty")
p.clock(LX0 - 1, LY0, ZL, "lake")
p.clock(51, RY + 3, ZL, "beach")
p.clock(LH + 3, TY0 - 1, ZTOP, "the lighthouse's lamp")


ZONE_OUT = 4


def reach_cells(p):
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture) - a `noocclude` cell
    outside it does nothing, and the tool says so (SPEC.md 141.53.1)"""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import bbcourse as B
    B.PIC_NOPLAN = True
    held, p.head = p.head, HEAD
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "regat.bbc")
        p.bbc(f, force=True)
        c = B.compile_course(open(f).read(), fname=f, occluders=False)
    p.head = held
    return {(rc.wx, rc.wy) for rc in c.reach}


def noocclude(p):
    """SPEC.md 141.53, lode/sketch.py's noocclude() taken as it is: `noocclude` on the void within 3 cells of
    the course that NO FALL REACHES - the band the tool cuts occluders for, less the fall zone of every open
    edge (ZONE_OUT cells out, as many to each side as it is out, at most 2).  A rail is a wall at every
    height, so the void behind one holds no ball; the crevasse, the floes' gaps and the spring's flight all lie
    in an open edge's zone, so the cells a ball flies over keep their masks (REGAT.md section 11)"""
    floors = set(p.cells)
    goals = {(x, y) for x0, y0, x1, y1, _z, _e, _h in p.goals for x in range(x0, x1) for y in range(y0, y1)}
    stand = floors - goals
    railed = p.rail_edges()
    zone = set()
    for (x, y) in stand:
        for side, (a, b) in DIRV.items():
            n = (x + a, y + b)
            if n in floors or n in p.walls or ((x, y), side) in railed:
                continue
            for i in range(0, ZONE_OUT):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    band -= floors | set(p.walls)
    d = [x - y for (x, y) in floors | set(p.walls)]
    band = {(x, y) for (x, y) in band if min(d) - 2 <= x - y <= max(d) + 1}   # inside the picture's width
    solid = floors | set(p.walls)
    front = {(x, y) for (x, y) in band if any((x + i, y + j) in solid for i in range(4) for j in range(4) if i or j)}
    cells = (band - zone) & reach_cells(p) & front       # (something must stand in front of a ball there)
    rows = {}
    for (x, y) in sorted(cells):
        rows.setdefault(y, []).append(x)
    runs = []
    for y in sorted(rows):
        xs = rows[y]
        s0 = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is None or x != prev + 1:
                runs.append((s0, prev + 1, y))
                s0 = x
            prev = x
    rects, open_ = [], {}
    for x0, x1, y in runs:
        k = (x0, x1)
        if k in open_ and open_[k][1] == y:
            open_[k][1] = y + 1
        else:
            if k in open_:
                rects.append((x0, open_[k][0], x1, open_[k][1]))
            open_[k] = [y, y + 1]
    rects += [(k[0], v[0], k[1], v[1]) for k, v in open_.items()]
    p.comment("the cells no ball is in (REGAT.md section 11): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


noocclude(p)

p.route = [(7.5, 9.5), (8.5, 10.5), (9, 10.5), (11.5, 10.5), (12.5, 10.5), (14.5, 10.5), (20.5, 10.5), (26.5, 10.5),
           (MX0 + 1.5, 10.5), (35.5, 11.5), (35.5, 14), (35.5, 17.5), (30.5, 18.5), (30.5, 20.5), (33.5, 22.5), (35.5, 24), (35.5, LY1 + .5), (35.5, LY1 + 2.5), (35.5, TY + 1.5), (35.5, TY + 3.5),
           (35.5, RY - .5), (35.5, RY + 1.5), (36.5, RY + 2.5), (38.5, RY + 2), (46.5, RY + 2), (49.5, RY + 2),
           (48.5, RY - .5), (48.5, FY + 2.5), (49.5, FY + .5), (43.5, FY + .5), (44.5, SPY + 1.5),
           (44.5, SPY + .5), (44.5, AY + 1.5), (LH + 4.5, AY + 1), (LH + 4.5, AY - 1),
           (LH + 4.5, TY0 + 3.5), (CUP[0] + .5, CUP[1] + .5)]

if __name__ == "__main__":
    p.head = HEAD
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "regat.bbc"))
