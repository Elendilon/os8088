#!/usr/bin/env python3
"""PROTOTYPE 6, SUGAR RUSH (CANDY): a FLOW course through a sweet shop.  MEDIUM, rubber only, one exit.

The idea: the ball is a GUMBALL and every sweet passes it on to the next with its speed intact - out of the
gumball machine's chute, down the spiral, over the gumdrops, along the jelly trampolines, through the lollipop
bumpers, round the liquorice whip (a banked half-pipe), across the chocolate river (float it or hop the
marshmallows), up the candy-cane boost run and its jump, and up the three tiers of the cake to the cherry.

    python3 candy.py [--size]      # candy.bbc, candy.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                    # noqa: E402  (Pen, and the half tile, the bumper)
from penkit import DIRV                       # noqa: E402
sys.path.insert(0, HERE)
try:                                          # the art step's file (candy/art.py): its decals, when there
    import art as ART                         # noqa: E402
except ImportError:
    ART = None

ORG_DX, WID_DX = 32, 0                                # the origin's and width's shift off the least (CANDY.md 2: G3)
MARGIN = 5                                    # tiles of void each side of the extent (the reach is 3 cells, a
                                              # cell's footprint 1.5 more): the kit's 7 is a draft's allowance


class Candy(Proto):
    def make_head(self):
        h = Proto.make_head(self).split("\n")
        out = ["# SUGAR RUSH (CANDY; docs/plans/bonanza-courses/CANDY.md): a FLOW course through a sweet shop.",
               "# You are the gumball: out of the machine, over gumdrops and jellies, round the liquorice whip,",
               "# across the chocolate river, up the cake to the cherry.  REFINED to the course guide (CANDY.md",
               "# sections 10 - 13).  Written by docs/plans/bonanza-courses/candy/sketch.py --bbc --force; NOT in",
               "# the build (a test pathway's course)."]
        for l in h:
            if l.startswith("#"):
                continue
            lo, hi = self.extent()
            if l.startswith("width"):
                l = "width %d" % ((((hi - lo + 2 * MARGIN) * 16 + 63) // 64 * 8) + int(os.environ.get("CANDY_WX", WID_DX)))
            if l.startswith("origin"):
                l = "origin %d" % ((MARGIN - lo) * 16 + int(os.environ.get("CANDY_OX", ORG_DX)))
            out.append(l)
            if l.startswith("course "):
                out.append("guide                     # a REAL course: held to the course guide's checkable rules")
            if l.startswith("palette"):
                out.append("music sugarrush           # its own song (CANDY.md section 16)")
        return "\n".join(out)


p = Candy("CANDY", "Sugar Rush", "MEDIUM",
          "You are the gumball: out of the machine, over gumdrops and jellies, round the liquorice whip, up the cake to the cherry.",
          ["rubber"], palette=os.environ.get("CANDY_PAL", "1 ground 1"), medals=(55, 70))
p.float_all(0, 0, 70, 70)
p.scale = 1
p.plan_s = 14


def dome(cx, cy, z, h=12):
    """a GUMDROP: a 2 x 2 dome (SPEC.md 142.44), its crest on the corner (cx, cy)"""
    p.raw("hump %d %d %g height %d" % (cx, cy, z, h))
    p.g("hump", at=(cx, cy), z=z, along=None, n=0, h=h)


def tier(sec, x0, y0, x1, y1, z):
    """a cake TIER: a plain square at its own height over whatever is below. Its corners are NOT cut:
    a diagonal half at a tier's corner wedged the ball against its face (CANDY.md 3)"""
    p.floor(sec, x0, y0, x1, y1, z)


# 1. THE GUMBALL MACHINE: the start in its globe, the chute in its face ------------------------------------
ZG, ZT = 16, 13                     # the globe's floor; the tray under the chute's mouth
FOOT = 9                            # where the tower's faces stop
GX, GY = 9, 5                       # the globe: 3 x 3
p.floor("M", GX, GY, GX + 3, GY + 3, ZG, "the GLOBE: the start, inside the machine")
p.float(GX, GY, GX + 3, GY + 3, thick=ZG - FOOT)
p.guard(GX, GY, GX + 3, GY + 3, sides=["+x"])
for x0, y0, x1, y1, z in ((GX - 1, GY - 1, GX, GY, ZG + 4), (GX - 1, GY, GX, GY + 2, ZG + 3),
                          (GX - 1, GY + 2, GX, GY + 3, ZG + 2), (GX, GY - 1, GX + 2, GY, ZG + 3),
                          (GX + 2, GY - 1, GX + 3, GY, ZG + 2)):
    p.wall(x0, y0, x1, y1, z, thick=z - FOOT, note="the machine's domed back")
p.start = (GX, GY + 1)
TIN = (GX + 2, GY + 2)              # the coin slot: the globe's front corner
p.tube("drop", TIN, (TIN[0], TIN[1] + 2), extra="out +y height 2 body %g" % (ZG + 0.5))
# the chute's body stops at the TRAY's floor: the exit mouth's sill is measured from the face's foot, so a
# body face run down to FOOT put the arch 4 units under the tray, hidden (selfcheck 3 V, the MOUTHS)
p.float(TIN[0], TIN[1] + 1, TIN[0] + 1, TIN[1] + 2, thick=ZG + 0.5 - ZT)
# the TRAY and the SPIRAL: down the screen (+y), then across (+x) to the spring bed
TX0 = GX + 1                        # the spiral's two lanes: x TX0, TX0 + 1
TY = GY + 4                         # the tray's row (the tube's mouth)
p.floor("S", TX0, TY, TX0 + 2, TY + 1, ZT, "the tray under the mouth")
p.surface("sand", TX0, TY, TX0 + 2, TY + 1, (240, 240, 250))
SL = 4                              # leg 1's rows
p.ramp("S", "y", TX0, TY + 1, TX0 + 2, TY + 1 + SL, ZT, ZT - 2, "the spiral, leg 1")
p.floor("S", TX0, TY + 1 + SL, TX0 + 2, TY + 3 + SL, ZT - 2)
p.ramp("S", "x", TX0 + 2, TY + 1 + SL, TX0 + 6, TY + 3 + SL, ZT - 2, ZT - 4, "leg 2")
p.guard(TX0, TY, TX0 + 1, TY + 3 + SL, sides=["-x"])
p.guard(TX0, TY + 2 + SL, TX0 + 6, TY + 3 + SL, sides=["+y"])
ZB = ZT - 4                         # 9: the spring bed

# 2. THE JELLIES: a spring bed, three trampolines over nothing STRAIGHT DOWN THE SCREEN, a sugared landing ------
# (laid along +x+y so the bouncing never pans the camera across: G3, CANDY.md 2 and 11)
BX, BY0 = TX0 + 6, TY + SL          # the bed's NW corner: 5 x 5, the spiral comes in on its rows 1 and 2
p.floor("G", BX, BY0, BX + 5, BY0 + 5, ZB, "the spring bed")
SPB = [(BX + 3 + a, BY0 + 3 + b) for a in (0, 1) for b in (0, 1)]   # its SE corner 2 x 2: the void in front
for x, y in SPB:
    p.spring(x, y, 640)
p.wall(BX + 5, BY0, BX + 6, BY0 + 3, ZB + 1, bounce=True, note="a gumdrop curb: the spiral's speed stops here")
JZ = (ZB + 2, ZB + 1, ZB)         # whole units: every floor on the 8 px block grid
JD = 3                              # each jelly 4 x 4, one diagonal of 3 on from the last: they overlap a corner; one void cell off the bed
for i, z in enumerate(JZ):
    x0, y0 = BX + 6 + JD * i, BY0 + 6 + JD * i
    p.floor("J", x0, y0, x0 + 4, y0 + 4, z, "a JELLY: a trampoline")
    p.bounce(x0, y0, x0 + 4, y0 + 4)
    p.float(x0, y0, x0 + 4, y0 + 4, thick=1)
LX0, LY0 = BX + 6 + 3 * JD, BY0 + 6 + 3 * JD     # the landing: past the last jelly's corner
ZL = ZB - 1
# the LIQUORICE LACE: a 3-wide band beside the jellies on their +y side, bed to landing - the slow way round
LACE = []
for y in range(BY0 + 5, LY0 + 5):
    x1 = BX + (y - BY0) - 4             # the band: (y - BY0) - (x - BX) is 5, 6 or 7
    LACE.append((x1 - 3, y))
    p.floor("G", x1 - 3, y, x1, y + 1, ZB, "the lace" if y == BY0 + 5 else "")
    p.float(x1 - 3, y, x1, y + 1, thick=1)
p.floor("L", LX0, LY0, LX0 + 5, LY0 + 5, ZL, "the landing")
p.surface("sand", LX0, LY0, LX0 + 3, LY0 + 3, (240, 240, 250))
p.flag(LX0 + 3, LY0 + 3, name="flag 0")   # on the landing's line, past the sand
p.guard(LX0 + 4, LY0, LX0 + 5, LY0 + 5, sides=["+x"])   # a long last jelly bounce stops at the landing's far edge
JY1 = LY0 + 4                       # (the landing's last row: the counter starts under it)

# 3. THE GUMDROPS AND THE LOLLIPOP FOREST: down the counter, round the domes, through the bumpers ------------
CY0 = JY1 + 1                       # the counter's first row: on from the landing, level
ZC = ZL
p.floor("D", LX0 - 1, CY0, LX0 + 6, CY0 + 6, ZC, "the COUNTER: three gumdrops")
dome(LX0 + 1, CY0 + 2, ZC, 11)
dome(LX0 + 4, CY0 + 3, ZC, 11)
dome(LX0 + 1, CY0 + 5, ZC, 11)
ZF = ZC - 1
p.ramp("F", "y", LX0 - 1, CY0 + 6, LX0 + 6, CY0 + 7, ZC, ZF)
FY0 = CY0 + 7
p.floor("F", LX0 - 1, FY0, LX0 + 6, FY0 + 5, ZF, "the LOLLIPOP FOREST: bumpers")
for x, y in ((LX0, FY0 + 1), (LX0 + 2, FY0 + 3), (LX0 + 4, FY0 + 1), (LX0, FY0 + 4)):
    p.bumper(x, y)
p.wall(LX0 - 1, FY0 + 5, LX0 + 4, FY0 + 6, ZF + 1, bounce=True, note="a bumper wall")
for y in (FY0 + 3, FY0 + 4):
    p.boost(LX0 + 5, y, "+x")
p.flag(LX0 + 4, FY0 + 4, name="flag 1")

# 4. THE LIQUORICE WHIP: one banked chute, an S, down over nothing --------------------------------------------
WX = LX0 + 6
ZR = ZF - 3                         # the river
p.chute(2, "bank", 8, [(WX, FY0 + 4, ZF), (WX + 3, FY0 + 4, ZF - 1), (WX + 3, FY0 + 8, ZR)])

# 5. THE CHOCOLATE RIVER: float it, or hop the marshmallows --------------------------------------------------
RX0, RY0 = WX + 1, FY0 + 8
p.floor("R", RX0, RY0, RX0 + 4, RY0 + 1, ZR, "the near bank")
for i in range(5):
    y = RY0 + 1 + i
    if i in (1, 3):
        p.water(RX0, y, RX0 + 2, y + 1, ZR, ZR - 2)
        p.water(RX0 + 3, y, RX0 + 4, y + 1, ZR, ZR - 2)
        p.floor("W", RX0 + 2, y, RX0 + 3, y + 1, ZR + 1, "a MARSHMALLOW")
    else:
        p.water(RX0, y, RX0 + 4, y + 1, ZR, ZR - 2, extra="ripple %d %d" % (RX0 + 1, y) if i == 2 else "")
p.wall(RX0 - 1, RY0 + 1, RX0, RY0 + 6, ZR + 1, note="the river's banks")
p.wall(RX0 + 4, RY0 + 1, RX0 + 5, RY0 + 6, ZR + 1)
FB = RY0 + 6
p.floor("R", RX0 - 1, FB, RX0 + 5, FB + 2, ZR, "the far bank")
p.flag(RX0 + 4, FB + 1, name="flag 2")         # in line with the cane run

# 6. CANDY CANES: a boost run, a lip, a jump onto icing sugar ----------------------------------------------
KX = RX0 + 5
p.floor("K", KX, FB, KX + 3, FB + 2, ZR, "the candy-cane run")
for x in (KX, KX + 1, KX + 2):
    for y in (FB, FB + 1):
        p.boost(x, y, "+x")
LIP, LIPH, GAP, ZDROP = 2, 1, 1, 3  # the lip's length and rise; the gap to the icing (CANDY.md 3)
p.ramp("K", "x", KX + 3, FB, KX + 3 + LIP, FB + 2, ZR, ZR + LIPH, "the lip")
ZI = ZR - ZDROP
IX0 = KX + 3 + LIP + GAP
p.floor("I", IX0, FB - 2, IX0 + 8, FB + 2, ZI, "the icing: where the jump comes down")
p.surface("sand", IX0, FB - 2, IX0 + 8, FB + 2, (240, 240, 250))
p.wall(IX0 + 8, FB - 2, IX0 + 9, FB + 2, ZI + 1, bounce=True, note="a gumdrop wall at the icing's end")

CSEED = int(os.environ.get("CANDY_SEED", "0"))
# 7. THE CAKE: three tiers sharing their back corner, climbed STRAIGHT UP THE SCREEN (-x-y), a spring block
# at each tier's front corner, candles round the cherry (G3: a climb along -y panned 16 - 22 columns)
X0, Y0 = IX0 - 5, FB - 12       # the bottom tier's NW corner: S1 sits on the icing at its SE corner
ZK = (ZI + 2, ZI + 4, ZI + 6)
tier("C", X0, Y0, X0 + 10, Y0 + 10, ZK[0])
tier("C", X0, Y0, X0 + 8, Y0 + 8, ZK[1])
tier("C", X0, Y0, X0 + 6, Y0 + 6, ZK[2])
CUP = (X0 + 2, Y0 + 2)
CAKESPR = 704
S1, S2, S3 = (X0 + 10, Y0 + 10), (X0 + 8, Y0 + 8), (X0 + 6, Y0 + 6)   # each a 2 x 2 block's NW cell
for s_ in (S1, S2, S3):
    for a in (0, 1):
        for b in (0, 1):
            p.spring(s_[0] + a, s_[1] + b, CAKESPR)
ring = [(CUP[0] + a, CUP[1] + b) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
p.popspikes(ring, 128, 48, seed=CSEED, step=16)  # seed: the front candle is DOWN as the demo arrives (CANDY.md 3)
p.wall(X0 - 1, Y0 - 1, X0 + 10, Y0, ZK[2] + 2, note="the cake board's backdrop: an overshoot off the top tier stops here")
p.wall(X0 - 1, Y0, X0, Y0 + 10, ZK[2] + 2)
p.cup(*CUP)
p.exit("EXIT 0: the cherry")

# the clocks: the PICK is a GUMBALL MACHINE whose globe empties down the course (candy/CLOCKS.md; its frames are
# drawn, priced and checked in candy/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art
# step may not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support");
# until then the course ships the tool's crystal.  `--gumb` forces the names (a file that compiles only once they
# are in).  No clock moved for the art.
CLOCK_FRAMES = ("gumb0", "gumb1", "gumb2")


def _frames():
    if "--gumb" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 3
    except Exception:
        return (None,) * 3


_FR = _frames()
CLOCK_NOTE = ("machine: the globe full", "forest: half empty", "cake: a last few") if _FR[0] else \
    ("machine", "forest", "cake")
p.clock(GX - 1, GY + 3, ZG, CLOCK_NOTE[0], own_tile=True, frame=_FR[0])
p.clock(LX0 - 2, FY0 + 1, ZF, CLOCK_NOTE[1], own_tile=True, frame=_FR[1])
p.clock(X0 + 10, Y0 + 6, ZK[0] + 1, CLOCK_NOTE[2], own_tile=True, frame=_FR[2])

ZONE_OUT = int(os.environ.get("CANDY_ZONE", "2"))
# the fall zone kept, section by section (CANDY.md section 11): where the course THROWS the ball - the jellies, the
# canes' jump, the cake's springs - a fall off an edge is part of play and is drawn behind what is in front of it;
# elsewhere a fall is a player rolling off a floor on purpose, and its void carries no masks (the owner cleans
# occluders by hand in the course builder)
ZONES = {"J": 0, "K": ZONE_OUT, "I": ZONE_OUT, "C": ZONE_OUT}
ZONES.update({k: int(v) for k, v in (t.split("=") for t in os.environ.get("CANDY_ZONES", "").split(",") if t)})


def reach_cells(p):
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture) - a `noocclude` cell
    outside it does nothing, and the tool says so (SPEC.md 142.53.1)"""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import bbcourse as B
    B.PIC_NOPLAN = True
    held, p.head = p.head, p.make_head()
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "candy.bbc")
        p.bbc(f, force=True)
        c = B.compile_course(open(f).read(), fname=f, occluders=False)
    p.head = held
    return {(rc.wx, rc.wy) for rc in c.reach}


# the cells the compiler names IDLE for a statement (SPEC.md 142.53.1: no ball can be there, or nothing stands
# in front of one there) at this layout: this sketch's `front` test is coarser than the compiler's, so they go
NOOC_IDLE = {(6, 2), (7, 2), (7, 9), (7, 10), (8, 2), (8, 8), (9, 2), (10, 2), (11, 2), (11, 17), (12, 11),
             (12, 19), (13, 10), (13, 11), (13, 20), (14, 21), (15, 22), (16, 23), (17, 24), (18, 25), (19, 26),
             (20, 27), (21, 28), (22, 29), (23, 30), (24, 31), (25, 32), (26, 19), (27, 19), (27, 33), (27, 34),
             (29, 22), (29, 41), (30, 22), (32, 25), (34, 46), (34, 47), (35, 45), (35, 46), (37, 40), (38, 40),
             (56, 49)}

# the void cells the compiler finds the ball IN during play (the route's and the lace's flights between the
# jellies, whose fall zone is 0): they keep their occluders
NOOC_PLAY = {(20, 18), (21, 18), (21, 19)}

def noocclude(p):
    """SPEC.md 142.53, lode/sketch.py's noocclude() taken as it is: `noocclude` on the void within 3 cells of
    the course that NO FALL REACHES - the band the tool cuts occluders for, less the fall zone of every open
    edge (ZONE_OUT cells out, as many to each side as it is out, at most 2).  A rail is a wall at every
    height, so the void behind one holds no ball; the jellies' gaps, the canes' jump and the cake's springs all lie in an open
    edge's zone, so the cells a ball flies over keep their masks (CANDY.md section 11)"""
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
            for i in range(0, ZONES.get(p.sec.get((x, y)), 0)):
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
    cells -= NOOC_IDLE                                 # (the compiler's own idle verdict, SPEC.md 142.53.1)
    cells -= NOOC_PLAY                                 # (the compiler's: the ball is there in play)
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
    p.comment("the cells no ball is in (CANDY.md section 11): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


noocclude(p)
if ART:
    p.comment("ART (docs/plans/bonanza-courses/candy/art.py draws the files and places them: candy/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

p.route = [(GX + .5, GY + 1.5), (TIN[0] + .5, TIN[1] + .5), (TX0 + 1, TY + .5), (TX0 + 1, TY + 2 + SL),
           (BX + 5, BY0 + 5), (BX + 8, BY0 + 8), (BX + 8 + JD, BY0 + 8 + JD), (BX + 8 + 2 * JD, BY0 + 8 + 2 * JD),
           (LX0 + 3.5, LY0 + 3.5), (LX0 + 2.5, CY0 + 2), (LX0 + 2.5, CY0 + 5.5),
           (LX0 + 3, FY0 + 2), (LX0 + 4.5, FY0 + 4.5), (WX + .5, FY0 + 4.5), (WX + 3, FY0 + 4.5),
           (WX + 3, FY0 + 8), (RX0 + 1.5, RY0 + 1),
           (RX0 + 1.5, RY0 + 4), (RX0 + 1.5, FB + .8), (RX0 + 4.5, FB + 1.5), (KX + 1, FB + 1.5), (KX + 4, FB + 1.5),
           (IX0 + 1.5, FB + 1.5), (IX0 + 7, FB + 1.5), (S1[0] + 1, S1[1] + 1), (CUP[0] + .5, CUP[1] + .5)]
p.branches["LACE"] = [(BX + 2.5, BY0 + 2.5), (BX + 1, BY0 + 4.5), (BX + .5, BY0 + 6.5), (LX0 - 1.5, LY0 + 4.5), (LX0 + 2.5, CY0 + 2)]

if __name__ == "__main__":
    p.head = p.make_head()
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "candy.bbc"))
