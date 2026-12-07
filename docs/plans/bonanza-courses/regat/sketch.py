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
import art as ART                             # noqa: E402  (the course's art: regat/art.py, ART.md)

ORIGIN = 304                                  # REGAT.md section 2: the camera's lattice (64 px of the picture)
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
CROSS, CROSSG = 1, (64, 64)           # the slalom's crosswind: glass 4 a step against the arrows' 2, in gusts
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
    pass 65,024 (SPEC.md 142.15.7).  So only the rails that keep a fall from being unfair are laid: the lake's
    south shore (the booms throw the ball at it), the apron the spring lands on, the plinth (REGAT.md 11)"""
    if keep:
        p.guard(*a, **k)


# 1. THE JETTY: the start, as rubber, on plain boards -----------------------------------------------------------
p.floor("J", 6, 7, 9, 11, ZJ, "the JETTY, 3 x 4")
p.float(6, 7, 9, 11, 1)
p.start = (7, 9)
p.ramp("J", "x", 9, 10, 11, 11, ZJ, ZG, "the SLIPWAY, 1 wide: down onto the ice")
p.float(9, 10, 11, 11, 1)
p.floor("J", 11, 10, 13, 12, ZG, "the HARD at the slipway's foot, 2 deep: the glass pad, the flag, a fan")
p.float(11, 10, 13, 12, 1)
p.pad("glass", 11, 10)
p.flag(12, 10, ball="glass", name="flag 0")

# 2. THE DOWNWIND REACH, DOWN THE SCREEN: a square shelf crossed corner to corner by two fans (+x and +y) -------
# (G3, REGAT.md section 11: a flight ACROSS the screen pans the camera; one along the diagonal +x +y does not
# move the ball's px at all.  Both fans push a ball the same on each axis, so it sails the diagonal.)
SX0, SY0, SN = 13, 10, 6                  # the shelf: SN x SN tiles from (SX0, SY0); its diagonal x - y = 3
GAP = 4                                   # the crevasse: GAP tiles of water on EACH axis, corner to corner
MX0, MY0, MN_ = SX0 + SN + GAP, SY0 + SN + GAP, 5   # the moraine's main square: MN_ x MN_ from its NW corner
ARM = 3                                   # and its two ARMS, reaching back toward the shelf ARM tiles on each side:
                                          # a ball off the shelf's diagonal (it sails the line it came in on)
                                          # leaves by the shelf's east or south edge and still has GAP tiles of
                                          # water to float over, and lands on an arm (REGAT.md section 3)
p.floor("G", SX0, SY0, SX0 + SN, SY0 + SN, ZG, "the SHELF: ice, crossed corner to corner")
p.surface("ice", SX0, SY0, SX0 + SN, SY0 + SN, ICE)
p.float(SX0, SY0, SX0 + SN, SY0 + SN, 2)
p.floor("G", 16, SY0 - 1, 17, SY0, ZG, "the +y fan's perch")
p.surface("ice", 16, SY0 - 1, 17, SY0, ICE)
p.float(16, SY0 - 1, 17, SY0, 2)
REACH = (SX0, SY0, MX0, MY0)              # the fans' region: the shelf and the gap (they carry the yacht over it)
p.blower(12, 11, "+x", REACH, TAILWIND, flag=True)
p.blower(16, SY0 - 1, "+y", REACH, TAILWIND, flag=True)
UPR = (SX0 + 2, SY0 + 2, MX0, MY0)        # the draught: the gap's square, its corridors and the shelf's SE part
p.blower(SX0 + SN - 3, SY0 + SN - 1, "up", UPR, DRAUGHT, top=DTOP)

# 3. THE MORAINE: 2.5 units over the shelf across the crevasse; deep snow to land in, a ramp down to the lake -
p.floor("M", MX0, MY0 - ARM, MX0 + MN_, MY0 + MN_, ZM, "the MORAINE and its north arm, across the crevasse")
p.floor("M", MX0 - ARM, MY0, MX0, MY0 + MN_, ZM, "its west arm")
p.float(MX0 - ARM, MY0 - ARM, MX0 + MN_, MY0 + MN_, 2.5)
p.surface("sand", MX0, MY0 - ARM, MX0 + MN_, MY0 + MN_, SNOW)  # deep snow, all of it: the yacht sinks in and stops
p.surface("sand", MX0 - ARM, MY0, MX0, MY0 + MN_, SNOW)
RX = MX0 + 1                              # the ramp's west column
p.ramp("M", "y", RX, MY0 + MN_, RX + 3, MY0 + MN_ + 3, ZM, ZL, "the moraine's ramp down to the lake, 3 wide")
p.float(RX, MY0 + MN_, RX + 3, MY0 + MN_ + 3, 1)

# 4. THE BUOY SLALOM: a lake, a string of buoys from the fan's shore, a crosswind; a racing line of SNOW round
# the string's west end (the ball holds a line on snow; the ice beside it is where the gust puts you) -----------
LX0, LX1 = MX0 - 1, MX0 + 7               # the lake's columns
LY0, LY1 = MY0 + MN_ + 3, MY0 + MN_ + 10  # and rows: the ramp's foot is its first row
p.floor("L", LX0, LY0, LX1, LY1, ZL, "the LAKE")
p.surface("ice", LX0, LY0, LX1, LY1, ICE)
p.surface("sand", LX0, LY0, LX1, LY0 + 2, SNOW)     # the SHORE: deep snow where the ramp comes down (glass at the cap)
p.surface("normal", LX0, LY0 + 2, LX0 + 2, LY1, SNOW)  # the racing line: down the west side...
p.surface("normal", LX0, LY1 - 1, LX1, LY1, SNOW)      # ...and along the south shore to the exit
p.float(LX0, LY0, LX1, LY1, 0.5)
p.wall(LX0 - 1, LY0 + 2, LX0, LY1, ZL + 1, col=ICE, bounce=True, note="the lee BANK: a bumper", thick=1.5)
p.floor("L", LX0 - 1, LY0, LX0, LY0 + 2, ZL, "the bank's end: the lake clock's tile")
p.float(LX0 - 1, LY0, LX0, LY0 + 2, 0.5)
guard(LX0, LY1 - 1, LX1, LY1, sides=["+y"], keep=True)
FANY = LY0 + 1
p.floor("L", LX1, FANY, LX1 + 1, FANY + 1, ZL, "the slalom's fan")
p.surface("ice", LX1, FANY, LX1 + 1, FANY + 1, ICE)
p.float(LX1, FANY, LX1 + 1, FANY + 1, 0.5)
p.blower(LX1, FANY, "-x", (LX0, LY0 + 1, LX1, LY1 - 1), CROSS, gust=CROSSG, flag=True)
BOOMY = LY0 + 3
for bx in range(LX0 + 3, LX1):
    p.bumper(bx, BOOMY)
EY = LY1 - 1                              # the exit lane's row: east out of the lake's SE corner
p.floor("N", LX1, EY, LX1 + 3, EY + 1, ZL, "the slalom's exit: a lane of plain snow, the pad and flag 1")
p.float(LX1, EY, LX1 + 3, EY + 1, 0.5)
p.pad("rubber", LX1, EY)                  # the only way off the lake: no glass ball leaves it (REGAT.md 3)
p.flag(LX1 + 2, EY, name="flag 1")

# 5. THIN ICE: cracked tiles over the water; row EY is a straight line of them ------------------------------------
TX = LX1 + 3                              # its first column
THIN = [".##.#",
        "#####",
        "#.##."]
for j, row in enumerate(THIN):
    for i, ch in enumerate(row):
        if ch == "#":
            x, y = TX + i, EY - 1 + j
            p.floor("T", x, y, x + 1, y + 1, ZL)
            p.crack(x, y)
p.float(TX, EY - 1, TX + 5, EY + 2, 0.25)

# 6. DROP ANCHOR: the anchor rock, the steel pad, and THE STRAIT into a headwind -------------------------------
RX0 = TX + 5
p.floor("R", RX0, EY - 1, RX0 + 3, EY + 2, ZL, "the ANCHOR ROCK")
p.float(RX0, EY - 1, RX0 + 3, EY + 2, 1)
p.pad("steel", RX0 + 1, EY)
STX0, STX1 = RX0 + 3, RX0 + 11
p.floor("L", STX0, EY, STX1, EY + 2, ZL, "THE STRAIT: ice, 2 wide, 8 long")
p.surface("ice", STX0, EY, STX1, EY + 2, ICE)
p.float(STX0, EY, STX1, EY + 2, 0.5)
BX0, BY0 = STX1, EY - 2                   # the BEACH: 4 x 5
p.floor("N", BX0, BY0, BX0 + 4, BY0 + 5, ZL, "the BEACH")
p.float(BX0, BY0, BX0 + 4, BY0 + 5, 1)
p.surface("sand", BX0 + 2, BY0 + 2, BX0 + 4, BY0 + 5, SNOW)
p.blower(BX0, EY, "-x", (STX0, EY, STX1, EY + 2), HEADWIND, flag=True)
p.pad("rubber", BX0 + 1, BY0 + 1)

# 7. THE FLOES, UP THE SCREEN: each floe's corner a tile of water from the next on both axes; two fans gust
# together behind you (-x and -y: the hop's own diagonal) ---------------------------------------------------------
F1 = (BX0 - 5, BY0 - 5, BX0 - 1, BY0 - 1)          # 4 x 4, its SE corner (BX0 - 2, BY0 - 2)
F2 = (F1[0] - 5, F1[1] - 5, F1[0] - 1, F1[1] - 1)
for (x0, y0, x1, y1) in (F1, F2):
    p.floor("F", x0, y0, x1, y1, ZL)
    p.float(x0, y0, x1, y1, 0.75)
FLAG2 = (BX0 + 3, BY0 + 1)                 # on the beach, east of the gust: a floe fall restarts both hops
for (x0, y0, x1, y1) in (F1, F2):
    p.surface("sand", x1 - 2, y1 - 2, x1, y1, SNOW)  # snow on the SE 2 x 2, where a hop lands; the rest is run-up
FREG = (F2[0], F2[1], BX0 + 2, BY0 + 1)       # INCLUSIVE: the gust reaches the beach's pad, not the strait
p.floor("R", BX0, F1[1] + 1, BX0 + 1, F1[1] + 2, ZL, "the east fan's rock")
p.float(BX0, F1[1] + 1, BX0 + 1, F1[1] + 2, 0.75)
p.floor("R", F1[0] + 1, BY0, F1[0] + 2, BY0 + 1, ZL, "the south fan's rock")
p.float(F1[0] + 1, BY0, F1[0] + 2, BY0 + 1, 0.75)
p.blower(BX0, F1[1] + 1, "-x", FREG, FLOEW, gust=FLOEG, flag=True)
p.blower(F1[0] + 1, BY0, "-y", FREG, FLOEW, gust=FLOEG, flag=True)
p.flag(*FLAG2, name="flag 2")
SPX, SPY = F2[0], F2[1]                   # the spring: the second floe's NW corner
p.spring(SPX, SPY, SPRING)

# 8. THE LIGHTHOUSE: the apron the spring throws you onto, a ramp, the terrace, the tower, the cup --------------
AX1, AY1 = SPX - 1, SPY - 1               # the apron's SE corner (exclusive): one tile of water from the spring
AX0, AY0 = AX1 - 5, AY1 - 5
p.floor("R", AX0, AY0, AX1, AY1, ZA, "the APRON: the spring's landing")
p.float(AX0, AY0, AX1, AY1, 2)
p.surface("sand", AX1 - 3, AY1 - 3, AX1, AY1, SNOW)  # deep snow where the spring puts you down
guard(AX1 - 1, AY0, AX1, AY1 - 3, sides=["+x"], keep=True)   # the SE 3 x 3 is open: the spring comes in over it
guard(AX0, AY1 - 1, AX1 - 3, AY1, sides=["+y"], keep=True)
p.ramp("R", "y", AX0 + 1, AY0 - 2, AX0 + 4, AY0, ZT, ZA, "the rock's ramp, 3 wide")
p.float(AX0 + 1, AY0 - 2, AX0 + 4, AY0, 3)
TY0 = AY0 - 6                             # the terrace's first row
p.floor("R", AX0 - 1, TY0, AX1, AY0 - 2, ZT, "the TERRACE")
p.float(AX0 - 1, TY0, AX1, AY0 - 2, 3)
ZTOP = ZT + 4
LH = AX0 - 1
p.floor("H", LH + 2, TY0 - 1, LH + 5, TY0 + 1, ZT + 1.5, "the LIGHTHOUSE's plinth")
p.float(LH + 2, TY0 - 1, LH + 5, TY0 + 1, 4.5)
p.floor("H", LH + 3, TY0 - 1, LH + 4, TY0, ZTOP, "the TOWER; its top is a floor for the lamp (the last clock)")
p.float(LH + 3, TY0 - 1, LH + 4, TY0, ZTOP - ZL)
p.wall(LH, TY0 - 2, LH + 2, TY0 - 1, ZT + 2.5, col=RED, note="the keeper's cottage", thick=4)
CUP = (AX0 + 2, AY0 - 3)                  # at the ramp's head
p.cup(*CUP)

# the clocks: the clock study's pick (regat/CLOCKS.md) is ICE YACHTS whose sails fill down the course and the
# LIGHTHOUSE'S LAMP at the finish - frames the tool has not got yet (clocks/frames.py, the study's scratch).  They
# are named here the moment tools/bbcourse.py knows them (CLOCKS.md, "Tool support"); until then the tool's crystal
CLOCK_FRAMES = ("sail0", "sail1", "sail2", "light3")


def _frames():
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
p.clock(6, 10, ZJ, "jetty: a yacht moored, its sail slack", frame=_FR[0])
p.clock(LX0 - 1, LY0, ZL, "lake: the sail drawing", frame=_FR[1])
p.clock(BX0 + 3, BY0, ZL, "beach: the sail full", frame=_FR[2])   # the NE corner: a post hides what is up-screen of it
p.clock(LH + 3, TY0 - 1, ZTOP, "the lighthouse's lamp, lit", frame=_FR[3])

p.comment("ART (docs/plans/bonanza-courses/regat/art.py draws the files and places them: regat/ART.md)")
for _ln in ART.lines():
    p.raw(_ln)


ZONE_OUT = 4


def reach_cells(p):
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture) - a `noocclude` cell
    outside it does nothing, and the tool says so (SPEC.md 142.53.1)"""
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
    """SPEC.md 142.53, lode/sketch.py's noocclude() taken as it is: `noocclude` on the void within 3 cells of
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

p.route = [(7.5, 9.5), (8.5, 10.5), (9, 10.5), (11.5, 10.5), (12.5, 10.5), (13.5, 10.5),
           (SX0 + SN - .5, SY0 + SN - 3.5 + 3), (MX0 + 1, MY0 + 1), (RX + 1.5, MY0 + MN_ - .5),
           (RX + 1.5, LY0 + .5), (LX0 + 1, LY0 + 1), (LX0 + 1, LY1 - .5), (LX1 - 1, LY1 - .5),
           (RX0 + 1.5, EY + .5), (STX0 + .5, EY + 1), (BX0 + .5, EY + 1), (BX0 + .5, BY0 + 1.5),
           (BX0 + 1.5, BY0 + 1.5), (BX0 + .5, BY0 + .5), (F1[2] - .5, F1[3] - .5), (F1[0] + .5, F1[1] + .5),
           (F2[2] - .5, F2[3] - .5), (SPX + .5, SPY + .5), (AX1 - 1.5, AY1 - 1.5), (AX0 + 2.5, AY0 + .5),
           (CUP[0] + .5, CUP[1] + .5)]

if __name__ == "__main__":
    p.head = HEAD
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "regat.bbc"))
