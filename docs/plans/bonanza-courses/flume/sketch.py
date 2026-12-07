#!/usr/bin/env python3
"""THUNDER FLUME (FLUME): a log flume taken at speed.  HARD, rubber only, one exit.

The idea: BRAKING IS THE MISTAKE.  The ball starts at the top of a timber tower; from there it is one long
descent on trestles over a canyon, laid DOWN THE SCREEN - a banked flume that slaloms down in four legs, the
RAPIDS (a deck crossed corner to corner, boost pads between the boulders), the BROKEN TRESTLE (its corner gone:
a gap on both axes and the far side lower, cleared only at pace, and flown straight down the screen), two
SLUICES (timed drawbridges, in step) taken on the run back west under the rapids - then the WHIRLPOOL swallows the ball (a teleport
under the bowl's hole), and it falls out of the cliff as the WATERFALL into the plunge pool.  Down the log jam
(three falls, pop-up logs in a wave under each) to the dock.

REFINED to the course guide (../FLUME.md sections 10 - 13): every number here is the course as it passes.
The timber is FLOATED decks on grounded piers (deck()), so the trestles show their legs and the canyon shows
between them.

    python3 sketch.py                    # plan.png, iso.png (beside this file)
    python3 sketch.py --bbc --force      # apps/bonanza/courses/flume.bbc
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                    # noqa: E402  (Pen, and the half tile, the bumper, the teleport)
sys.path.insert(0, HERE)
try:                                          # the art step's file (flume/art.py): its paint, when there
    import art as ART                         # noqa: E402
except ImportError:
    ART = None

MARGIN = 5                                    # tiles of void each side of the extent (the reach is 3 cells, a
                                              # cell's footprint 1.5 more): the kit's 7 is a draft's allowance
ORG_DX = int(os.environ.get("FLUME_OX", "0"))  # the origin's shift off the least (FLUME.md 2: G3)
WID_DX = int(os.environ.get("FLUME_WX", "0"))
MEDALS = (55, 70)


class Flume(Proto):
    def make_head(self):
        h = Proto.make_head(self).split("\n")
        out = ["# THUNDER FLUME (FLUME; docs/plans/bonanza-courses/FLUME.md): a log flume taken at speed.  From a",
               "# timber tower, one long descent laid down the screen where BRAKING IS THE MISTAKE: the banked",
               "# flume, the rapids, the broken trestle, the sluices, the whirlpool and its waterfall, the log",
               "# jam.  REFINED to the course guide (FLUME.md sections 10 - 13).  Written by",
               "# docs/plans/bonanza-courses/flume/sketch.py --bbc --force; NOT in the build (a test pathway's",
               "# course)."]
        lo, hi = self.extent()
        for ln in h:
            if ln.startswith("#"):
                continue
            if ln.startswith("width"):
                ln = "width %d" % ((((hi - lo + 2 * MARGIN) * 16 + 63) // 64 * 8) + WID_DX)
            if ln.startswith("origin"):
                ln = "origin %d" % ((MARGIN - lo) * 16 + ORG_DX)
            if ln.startswith("medals"):
                ln = "medals %d %d" % MEDALS
            out.append(ln)
            if ln.startswith("course "):
                out.append("guide                     # a REAL course: held to the course guide's checkable rules")
            if ln.startswith("palette"):
                out.append("music thunderflume        # its own song (FLUME.md section 16)")
        return "\n".join(out)


p = Flume("FLUME", "Thunder Flume", "HARD",
          "A log flume taken at speed: one long descent from a timber tower, where braking is the mistake.",
          ["rubber"], palette=os.environ.get("FLUME_PAL", "0 dim ground 1"), medals=MEDALS)

TH = 1                              # a trestle deck's thickness


def deck(x0, y0, x1, y1, piers=(), cells=None):
    """FLOAT the rect (or the given cells) a thin timber deck, but for its PIERS: cells left grounded (a
    trestle's legs)"""
    piers = set(piers)
    want = set(cells) if cells is not None else {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
    want -= piers
    for y in sorted({c[1] for c in want}):
        xs = sorted(c[0] for c in want if c[1] == y)
        s = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is None or x != prev + 1:
                p.float(s, y, prev + 1, y + 1, thick=TH)
                s = x
            prev = x


# 1. THE TOP OF THE TOWER (the start; FLUME.md 11: the station and its lift went for the part's size) ------------
ZT = 25                             # the top of the tower
ZC = 21                             # the first drop's foot: the flume's lip at its head
p.floor("T", 8, 8, 12, 11, ZT, "the TOP of the tower, 4 x 3: the start")
p.start = (9, 9)

# 2. THE FIRST DROP and THE FLUME: four banked legs, a slalom DOWN THE SCREEN ----------------------------------
p.ramp("T", "x", 12, 9, 16, 11, ZT, ZC, "the FIRST DROP: 4 units in 4 tiles")
FL = int(os.environ.get("FLUME_FL", "4"))     # each leg's length, crease point to crease point
FDROP = float(os.environ.get("FLUME_FD", "1"))   # ...and its fall (half a unit a tile over its straight cells)
FW = [(16, 10, ZC)]
for i in range(4):
    x, y, z = FW[-1]
    FW.append((x + FL, y, z - FDROP) if i % 2 == 0 else (x, y + FL, z - FDROP))
p.chute(2, "round", 10, FW)
ZR = FW[-1][2]                      # the rapids: at the flume's last lip

# 3. THE RAPIDS: a deck crossed corner to corner, boulders (bumpers) and boost pads ---------------------------
RN = 7                              # the deck: RN x RN; the flume comes in on its top edge, second column
RX0, RY0 = FW[-1][0] - 2, FW[-1][1]
RX1, RY1 = RX0 + RN, RY0 + RN
p.floor("R", RX0, RY0, RX1, RY1, ZR, "the RAPIDS, crossed corner to corner")
p.guard(RX0, RY0, RX0 + 1, RY1, sides=["-x"])
p.flag(RX0 + 1, RY0 + 1, name="flag 1: the rapids")
PADS = int(os.environ.get("FLUME_PADS", "24"))     # the pads' strength (0: none)
BOOSTS = [(RX0 + 3, RY0 + 2, "+x"), (RX0 + 4, RY0 + 3, "+x"), (RX0 + 5, RY0 + 4, "+y"), (RX0 + 6, RY0 + 5, "+y")]
for x, y, f in BOOSTS if PADS else ():
    p.boost(x, y, f, strength=PADS)
BUMPERS = [(RX0 + 1, RY0 + 4), (RX0 + 3, RY0 + 6), (RX0 + 5, RY0 + 1), (RX0 + 6, RY0 + 2)]
for x, y in BUMPERS:
    p.bumper(x, y)
SPEEDPU = (RX0 + 2, RY0 + 4)        # the speed pickup for a player who braked
p.uses.add("pickups")
p.pickup("speed", SPEEDPU[0], SPEEDPU[1], "for 3 respawn")
p.glyphs[-1][1]["kind"] = "speed"                 # (the iso glyph reads `kind`, protokit stores `what`)

# 4. THE BROKEN TRESTLE: the deck's SE corner gone; GAP tiles of nothing on each axis, the far side DROP lower,
# an L of deck reaching back round the break (a ball off the rapids' east or south edge still lands) -----------
GAP, DROP, ARM = int(os.environ.get("FLUME_GAP", "2")), int(os.environ.get("FLUME_DROP", "6")), 3
ZL = ZR - DROP
LX0, LY0 = RX1 + GAP, RY1 + GAP     # the landing's main square
LW, ARMN = 5, 1                      # the far side's square (it lands at 34.9 - 36.2, FLUME.md 3), its north arm
p.floor("L", LX0, LY0 - GAP - ARMN, LX0 + LW, LY0 + LW, ZL, "the far side and its north arm")
p.floor("L", LX0 - GAP - ARM, LY0, LX0, LY0 + LW, ZL, "its west arm")
SY = LY0 + 1                        # the sluices' row (2 wide), out of the far side's WEST arm
p.guard(LX0 - GAP - ARM, LY0 + LW - 1, LX0 + LW, LY0 + LW, sides=["+y"])        # the far side's rails: a landing that
p.guard(LX0 + LW - 1, LY0 - GAP - ARMN, LX0 + LW, LY0 + LW, sides=["+x"])         # skids on does not go over

# 5. THE SLUICES: back west under the rapids, in step ------------------------------------------------------------
# (the course FOLDS here: the rest runs back under the trestles, so the picture is a square, not a tower -
# FLUME.md 11, the part's size)
AX1 = LX0 - GAP - ARM               # the west arm's west edge: the approach runs west from it
p.floor("L", AX1 - 3, SY, AX1, SY + 2, ZL, "the sluices' approach")
p.flag(AX1 - 2, SY, name="flag 2: the sluices")
BSTYLE = "picket"
BON = int(os.environ.get("FLUME_BON", "80"))        # each sluice down 80 of 128 steps (1.45 s)
BSEED2 = int(os.environ.get("FLUME_BS2", "36"))     # sluice 2 opens 60 steps after sluice 1: the run's pace
S1 = AX1 - 3                        # sluice 1's EAST edge
p.floor("B", S1 - 3, SY, S1, SY + 2, ZL, "sluice 1 (a drawbridge's own floor)")
p.bridge(S1 - 3, SY, S1, SY + 2, period=128, on=BON, seed=96, style=BSTYLE)
p.floor("L", S1 - 5, SY, S1 - 3, SY + 2, ZL, "the pier between the sluices")
p.wall(S1 - 5, SY - 1, S1 - 4, SY, ZL + 4, note="the sluice gantry, behind the pier: two posts and a beam")
p.wall(S1 - 4, SY - 1, S1 - 3, SY, ZL + 4)
p.floor("B", S1 - 8, SY, S1 - 5, SY + 2, ZL, "sluice 2")
p.bridge(S1 - 8, SY, S1 - 5, SY + 2, period=128, on=BON, seed=BSEED2, style=BSTYLE)

ZW = 4                              # the plunge basin

# 6. THE WHIRLPOOL, in its rock terrace ------------------------------------------------------------------------
TX1 = S1 - 8                        # the terrace's east edge (the sluices come in here)
TN, TW = 8, 10                      # the terrace: 8 rows, 10 columns (3 of sand before the bowl)
TX0, TY0 = TX1 - TW, SY - 3
PX, PY, PR, PD = TX0 + 4, TY0 + 5, 3, int(os.environ.get("FLUME_PD", "8"))    # the bowl: its centre corner, radius (tiles) and depth (px): the
                                             # STANDARD pit (SPEC.md 142.28.4), the masks' price (FLUME.md 11)
ZV = ZL + int(os.environ.get("FLUME_ZUP", "1"))   # the terrace: a step UP off the sluices (a ramp), so the ball
                                                # comes to the bowl slow - at pace it flies the rim (G3)
p.floor("V", TX0, TY0, TX1 - 1, TY0 + TN, ZV, "the whirlpool's TERRACE, 10 x 8")
p.ramp("V", "x", TX1 - 1, TY0, TX1, TY0 + TN, ZV, ZL, "the terrace's lip, up from the sluices")
p.pit(PX, PY, ZV, PR, PD)
TPAD = tuple(int(v) for v in os.environ.get("FLUME_TPAD", "%d,%d,%d,%d" % (PX - 1, PY - 1, PX + 1, PY + 1)).split(","))
WOUT = (PX + TY0 + TN + 1 - PY, TY0 + TN + 1)       # the waterfall's mouth: the cell the teleport puts the ball out on - straight
                                    # DOWN the screen from the hole (x - y the bowl's), so the camera's jump is a
                                    # vertical one (G3)
p.teleport(TPAD, WOUT, kind="launch", out="+y", extra="speed 0 0 0 height 6")
# (a LAUNCH at rest, not a DROP: the ball falls STRAIGHT down the cliff - a drop throws it out along +y, which is
# a flight across the screen, G3; FLUME.md 11)
p.surface("sand", PX + PR, TY0, TX1, TY0 + TN, (200, 180, 120))   # the terrace's entry: the sluices' pace taken
                                                                   # off before the bowl (it jumped the bowl, G3)
for x, h in zip(range(TX0, TX1), (3, 5, 6, 4, 7, 5, 4, 3, 4, 3)):               # the canyon wall behind the bowl
    p.wall(x, TY0 - 1, x + 1, TY0, ZV + h)
for y, h in zip(range(TY0, TY0 + TN), (6, 0, 4, 3, 5, 2, 3, 2)):          # ...and the crags on its west
    if h:
        p.wall(TX0 - 1, y, TX0, y + 1, ZV + h)
p.floor("V", TX0 - 1, TY0 + 1, TX0, TY0 + 2, ZV + 2, "a ledge in the crags: the terrace clock's")
p.wall(TX0 - 1, TY0 + TN, WOUT[0] + 4, TY0 + TN + 1, max(ZV + 2, ZW + 8), note="the CLIFF: the waterfall's mouth is in its face")

# 7. THE PLUNGE BASIN under the mouth -------------------------------------------------------------------------
QX, QY = WOUT[0] - 1, TY0 + TN + 1   # the basin's NW corner: the rocks' column
p.floor("P", QX + 1, QY, QX + 5, QY + 3, ZW, "the PLUNGE BASIN: wet rock under the falls (FLUME.md 11: water's swim was "
        "a flight, G3, and seconds)")
p.wall(QX, QY, QX + 1, QY + 3, ZW + 2, note="rocks: the basin's west side")
p.wall(QX + 4, QY + 1, QX + 5, QY + 3, ZW + 1.5, note="rocks: the lane out is the cliff's foot")
p.flag(QX + 4, QY, name="flag 3: the log jam")

# 8. THE LOG JAM, and the dock at its foot (FLUME.md 11: the sawmill went for the part's size) ----------------
JX = QX + 5                         # the jam: a flat run of six tiles, a row of pop-up logs on every other
p.floor("J", JX, QY, JX + 6, QY + 3, ZW, "the LOG JAM (flat: its falls were hops across the screen, G3)")
for i in range(3):
    p.popspikes([(JX + 2 * i + 1, y) for y in (QY, QY + 1, QY + 2)], 128, 48, seed=(128 - 32 * i) % 128, step=0)
    # (the logs rise in a wave that FOLLOWS the run: each row 32 steps after the last)
ZD = ZW                             # the dock
DX0 = JX + 6
p.floor("D", DX0, QY, DX0 + 3, QY + 3, ZD, "the DOCK, at the jam's foot")
p.guard(DX0, QY, DX0 + 3, QY + 3, sides=["-y", "+x", "+y"])
CUP = (DX0 + 1, QY + 1)
p.cup(*CUP)
p.exit("EXIT: the dock")

# the clocks: the PICK is a LOG ON A SAWBUCK with the saw sinking through it (flume/CLOCKS.md; its frames are drawn,
# priced and checked in flume/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art step may
# not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support"); until then
# the course ships the tool's crystal.  `--sawlog` forces the names (a file that compiles only once they are in).
# The route meets the clocks in the file's order: the saw just biting at the tower, half through at the terrace,
# all but through at the dock.  No clock moved for the art.
CLOCK_FRAMES = ("sawlog0", "sawlog1", "sawlog2")


def _frames():
    if "--sawlog" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 3
    except Exception:
        return (None,) * 3


_FR = _frames()
p.clock(12, 8, ZC, "tower", own_tile=True, frame=_FR[0])   # (off the run: at (11, 11) the demo brushed it, G11)
p.clock(TX0 - 1, TY0 + 1, ZV + 2, "terrace", frame=_FR[1])
p.clock(DX0 + 2, QY + 2, ZD, "dock", frame=_FR[2])
if ART:
    p.comment("ART (docs/plans/bonanza-courses/flume/art.py draws the files and places them: flume/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

# the timber: thin decks on piers ------------------------------------------------------------------------------
PIERS = os.environ.get("FLUME_PIERS", "few")     # (FLUME.md 11: a pier is a column to the ground plane, and
                                                # every column is occluder masks; the sheet's set is "few")
FEW = PIERS == "few"
deck(8, 8, 12, 11, piers=[(8, 10), (11, 10)])
deck(12, 9, 16, 11, piers=[] if FEW else [(14, 10)])
deck(0, 0, 0, 0, cells=[k for k, s in p.sec.items() if s == "U"],        # the flume, a pier under each corner
     piers=[(x, y) for x, y, _z in FW[1:-1]])
deck(RX0, RY0, RX1, RY1, piers=[(RX0, RY1 - 1), (RX1 - 1, RY0)] + ([] if FEW else [(RX0 + 3, RY0 + 3)]))
deck(0, 0, 0, 0, cells=[k for k, s in p.sec.items() if s == "L"],
     piers=[(LX0 + LW - 1, LY0 - 2), (LX0 - 4, LY0 + LW - 1), (S1 - 4, SY + 1)] + ([] if FEW else [
         (LX0, LY0), (AX1 - 3, SY + 1)]))
for x, y, z, _n, own, _f in p.clocks:                 # the clocks' own tiles over the canyon: floated
    if own:
        p.float(x, y, x + 1, y + 1, thick=TH)


# ---- occluders: the void no fall reaches carries no masks (lode/sketch.py's noocclude(), as candy took it) -----
ZONE_OUT = int(os.environ.get("FLUME_ZONE", "2"))
# the fall zone kept, section by section (FLUME.md section 11): where the course THROWS the ball - the trestle's
# gap, the waterfall - a fall is part of play and is drawn behind what stands in front of it; elsewhere a fall is
# a player rolling off a deck, and its void carries no masks (the owner cleans occluders by hand in the builder)
ZONES = {"R": ZONE_OUT, "L": 0}
ZONES.update({k: int(v) for k, v in (t.split("=") for t in os.environ.get("FLUME_ZONES", "").split(",") if t)})
NOOC_IDLE = {(12, 6), (13, 6), (20, 25), (15, 31), (16, 31), (17, 31), (21, 31), (22, 31), (23, 31), (18, 32), (19, 32),
             (7, 34), (7, 35), (16, 30), (18, 31), (19, 31), (20, 31), (9, 34), (9, 35)}   # the cells the compiler names IDLE for a `noocclude` (SPEC.md 142.53.1)
NOOC_PLAY = set()                   # the void cells the compiler finds the ball IN during play: they keep theirs


def reach_cells():
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture)"""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import bbcourse as B
    B.PIC_NOPLAN = True
    held = p.lines[:]
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, "flume.bbc")
        p.write_bbc(fn)
        c = B.compile_course(open(fn).read(), fname=fn, occluders=False)
    p.lines[:] = held
    return {(rc.wx, rc.wy) for rc in c.reach}


def noocclude():
    from penkit import DIRV
    floors = set(p.cells)
    stand = floors - {(x, y) for x0, y0, x1, y1, _z, _e, _h in p.goals for x in range(x0, x1) for y in range(y0, y1)}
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
    solid = floors | set(p.walls)
    band = {(x + i, y + j) for (x, y) in solid for i in range(-3, 4) for j in range(-3, 4)} - solid
    d = [x - y for (x, y) in solid]
    band = {(x, y) for (x, y) in band if min(d) - 2 <= x - y <= max(d) + 1}
    front = {(x, y) for (x, y) in band if any((x + i, y + j) in solid for i in range(4) for j in range(4) if i or j)}
    cells = (band - zone) & reach_cells() & front
    cells -= NOOC_IDLE | NOOC_PLAY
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
    p.comment("the cells no ball is in (FLUME.md section 11): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


def bowl(x, y):
    """a point in the whirlpool, with the bowl's height there"""
    r = ((x - PX) ** 2 + (y - PY) ** 2) ** 0.5
    t = min(1.0, max(0.0, (r - 1) / (PR - 1.0)))
    return (x, y, ZV - PD / 8.0 * (1 - t * t))


R = [(9.5, 9.5), (10.5, 10), (12, 10), (16, 10)]
R += [(x, y) for x, y, _z in FW[1:]]
R += [(RX0 + 3, RY0 + 2.5), (RX1 - 1, RY1 - 1), "arc", (LX0 + 1.5, LY0 + 1.5), (LX0 - .5, SY + 1),
      (AX1 - 1.5, SY + 1), (S1 - .5, SY + 1), (S1 - 3.5, SY + 1), (S1 - 5.5, SY + 1), (S1 - 8.5, SY + 1),
      (PX + 3.5, SY + 1)]
BOWL = ((2.6, -1), (.2, -1.8), (-1.7, -.6), (-1.2, 1.3), (.6, 1.4), (1.2, .1), (.3, -.5), (0, 0))
# (the line round the bowl in tiles from its centre: in along the row north of the hole, round once, down it)
R += [bowl(PX + dx, PY + dy) for dx, dy in BOWL]
R += ["arc", (WOUT[0] + .5, QY + .5, ZW),         # (the waterfall: the mouth, and down in the basin)
      (QX + 4.5, QY + .5), (JX + 2, QY + 1.5), (JX + 6, QY + 1.5), (CUP[0] + .5, CUP[1] + .5)]
for q in R:
    if q == "arc":
        p.arcs.add(("main", len(p.route)))
    else:
        p.route.append(q)

p.beat(9.5, 9.5, "The tower", "The ride starts at the top of a timber tower, 25 units up. The clock on the "
       "tower looks down the whole ride.", z=ZT)
p.beat(14, 10, "The first drop", "Four units in four tiles, straight into the flume. Nothing to steer yet: "
       "this is where the speed comes from.", z=ZT - 1)
p.beat(21, 12.5, "The flume", "A banked chute on trestles, slaloming down in four legs. Its banks are the only "
       "rails: hold the turns. Brake here and there is nothing left for the rapids.", z=ZC - 3)
p.beat(RX0 + 3.5, RY0 + 3.5, "The rapids", "A deck crossed corner to corner past the boulders: the boost pads "
       "turn the flume's run into a run down the screen, at full pace.")
p.beat(RX1 + 1, RY1 + 1, "The broken trestle", "The deck's corner is gone: two tiles of nothing each way and the "
       "far side %d units lower. Rubber clears it only flat out. A speed pickup waits for the player who braked."
       % DROP, z=ZR)
p.beat(S1 - 4, SY + 1, "The sluices", "Two drawbridges on one timer, back west under the rapids. Take both on one run: "
       "stopping on the pier costs a whole cycle.")
p.beat(PX - 2, PY - 2, "The whirlpool", "The bowl takes the ball round and down, and the hole at its centre "
       "swallows it. Its other end is the mouth in the cliff, straight below.")
p.beat(WOUT[0] + 2, WOUT[1] + .2, "The waterfall", "It comes out of a mouth high in the cliff and drops "
       "straight down to the plunge basin, six units. Out along the cliff's foot: the gap in the rocks.", z=ZW + 5)
p.beat(JX + 3, QY + 2.5, "The log jam", "Six flat tiles and three rows of logs (pop-up spikes) that "
       "surface in a wave that follows the run: go with it at pace, or wait for it to pass.")

if __name__ == "__main__":
    if sys.argv[1:2] == ["--bbc"]:
        if os.environ.get("FLUME_NOOC", "1") == "1":
            print("noocclude: %d cells in %d rects" % noocclude())
        for k in list(p.cells):                         # (no `way` inside the bowl: the kit skips section W)
            if (k[0] + .5 - PX) ** 2 + (k[1] + .5 - PY) ** 2 < (PR - 0.5) ** 2:
                p.sec[k] = "W"
        p.write_bbc(os.path.join(ROOT, "apps", "bonanza", "courses", "flume.bbc"))   # (way points: no heights)
    else:
        p.head = p.make_head()
        p.route = [q[:2] for q in p.route]              # (the sheet's drawing reads (x, y) way points)
        p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "flume.bbc"))
