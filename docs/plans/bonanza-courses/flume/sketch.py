#!/usr/bin/env python3
"""THUNDER FLUME (FLUME): a log flume taken at speed.  HARD, rubber only, one exit.

The idea: BRAKING IS THE MISTAKE.  A lift raises the ball up a timber tower; from the top it is one long
descent on trestles over a canyon, laid DOWN THE SCREEN - a banked flume that slaloms down in four legs, the
RAPIDS (a deck crossed corner to corner, boost pads between the boulders), the BROKEN TRESTLE (its corner gone:
a gap on both axes and the far side lower, cleared only at pace, and flown straight down the screen), two
SLUICES (timed drawbridges, out of step) taken on the run - then the WHIRLPOOL swallows the ball (a teleport
under the bowl's hole), and it falls out of the cliff as the WATERFALL into the plunge pool.  Down the log jam
(three falls, pop-up logs in a wave under each) and through the SAWMILL's blades to the dock.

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

MARGIN = 5                                    # tiles of void each side of the extent (the reach is 3 cells, a
                                              # cell's footprint 1.5 more): the kit's 7 is a draft's allowance
ORG_DX = int(os.environ.get("FLUME_OX", "0"))  # the origin's shift off the least (FLUME.md 2: G3)
WID_DX = int(os.environ.get("FLUME_WX", "0"))
MEDALS = (55, 70)


class Flume(Proto):
    def make_head(self):
        h = Proto.make_head(self).split("\n")
        out = ["# THUNDER FLUME (FLUME; docs/plans/bonanza-courses/FLUME.md): a log flume taken at speed.  Up the",
               "# lift tower, then one long descent laid down the screen where BRAKING IS THE MISTAKE: the banked",
               "# flume, the rapids, the broken trestle, the sluices, the whirlpool and its waterfall, the log jam,",
               "# the sawmill.  REFINED to the course guide (FLUME.md sections 10 - 13).  Written by",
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
          "A log flume taken at speed: up the lift tower, then one long descent where braking is the mistake.",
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


# 1. THE STATION and THE LIFT HILL ---------------------------------------------------------------------------
ZS, ZT = 17, 25                     # the station, the top of the lift
ZC = 21                             # the first drop's foot: the flume's lip at its head
p.floor("S", 7, 12, 12, 16, ZS, "the STATION, 5 x 4")
p.guard(7, 12, 12, 16, sides=["-x", "+x", "+y"])
p.start = (9, 14)
p.lift(9, 11, 8, period=256)
p.lines[-1] += " dwell 16"
p.floor("T", 8, 8, 12, 11, ZT, "the TOP of the lift hill, 4 x 3")
p.guard(8, 8, 9, 11, sides=["-x"])
p.wall(8, 7, 9, 8, ZT + 5, note="the headframe's posts and its beam")
p.wall(11, 7, 12, 8, ZT + 5)
p.wall(9, 7, 11, 8, ZT + 5, thick=1)
p.flag(9, 10, name="flag 0: the top")

# 2. THE FIRST DROP and THE FLUME: four banked legs, a slalom DOWN THE SCREEN ----------------------------------
p.ramp("T", "x", 12, 9, 16, 11, ZT, ZC, "the FIRST DROP: 4 units in 4 tiles")
FL = int(os.environ.get("FLUME_FL", "5"))     # each leg's length, crease point to crease point
FDROP = float(os.environ.get("FLUME_FD", "1.5"))   # ...and its fall (half a unit a tile over its straight cells)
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

# 4. THE BROKEN TRESTLE: the deck's SE corner gone; GAP tiles of nothing on each axis, the far side DROP lower,
# an L of deck reaching back round the break (a ball off the rapids' east or south edge still lands) -----------
GAP, DROP, ARM = int(os.environ.get("FLUME_GAP", "2")), int(os.environ.get("FLUME_DROP", "6")), 3
ZL = ZR - DROP
LX0, LY0 = RX1 + GAP, RY1 + GAP     # the landing's main square
p.floor("L", LX0, LY0 - GAP - ARM, LX0 + 6, LY0 + 6, ZL, "the far side and its north arm")
p.floor("L", LX0 - GAP - ARM, LY0, LX0, LY0 + 6, ZL, "its west arm")
p.surface("sand", LX0, LY0 - GAP - ARM, LX0 + 6, LY0 + 6, (235, 215, 140))    # where the jump comes down
p.surface("sand", LX0 - GAP - ARM, LY0, LX0, LY0 + 6, (235, 215, 140))
p.guard(LX0 - GAP - ARM, LY0 + 5, LX0 + 4, LY0 + 6, sides=["+y"])        # the far side's rails: a landing that
p.guard(LX0 + 5, LY0 - GAP - ARM, LX0 + 6, LY0 + 8, sides=["+x"])         # skids on does not go over

# 5. THE SLUICES: east along the canyon, out of step ------------------------------------------------------------
SY = LY0 + 8                        # the sluices' row (2 wide)
p.floor("L", LX0 + 4, LY0 + 6, LX0 + 6, SY, ZL, "the turn to the sluices")
p.floor("L", LX0 + 4, SY, LX0 + 7, SY + 2, ZL)
p.wall(LX0 + 3, SY - 1, LX0 + 4, SY, ZL + 0.5, note="a bollard: the flag's lane")
p.flag(LX0 + 4, SY - 1, name="flag 2: the sluices")
p.guard(LX0 + 4, SY + 1, LX0 + 7, SY + 2, sides=["+y"])
BSTYLE = "picket"
S1 = LX0 + 7                        # sluice 1's west edge
p.floor("B", S1, SY, S1 + 3, SY + 2, ZL, "sluice 1 (a drawbridge's own floor)")
p.bridge(S1, SY, S1 + 3, SY + 2, period=128, on=64, style=BSTYLE)
p.floor("L", S1 + 3, SY, S1 + 6, SY + 2, ZL, "the pier between the sluices")
p.wall(S1 + 3, SY - 1, S1 + 4, SY, ZL + 4, note="the sluice gantry, behind the pier: two posts and a beam")
p.wall(S1 + 5, SY - 1, S1 + 6, SY, ZL + 4)
p.wall(S1 + 4, SY - 1, S1 + 5, SY, ZL + 4, thick=1)
p.floor("B", S1 + 6, SY, S1 + 9, SY + 2, ZL, "sluice 2")
p.bridge(S1 + 6, SY, S1 + 9, SY + 2, period=128, on=64, seed=96, style=BSTYLE)
p.floor("L", S1 + 9, SY, S1 + 12, SY + 2, ZL)
p.guard(S1 + 9, SY + 1, S1 + 12, SY + 2, sides=["+y"])
p.guard(S1 + 9, SY, S1 + 12, SY + 1, sides=["-y"])

ZW, ZB = 4, 1                       # the plunge pool's top and bed

# 6. THE WHIRLPOOL, in its rock terrace ------------------------------------------------------------------------
TX0 = S1 + 12                       # the terrace's west edge (the sluices come in here)
TX1, TY0 = TX0 + 10, SY - 3
PX, PY, PR, PD = TX0 + 5, TY0 + 5, 4, 24     # the bowl: its centre corner, radius (tiles) and depth (px)
p.floor("V", TX0, TY0, TX1, TY0 + 10, ZL, "the whirlpool's TERRACE, 10 x 10")
p.pit(PX, PY, ZL, PR, PD)
WOUT = (PX, TY0 + 11)               # the waterfall's mouth: the cell the teleport puts the ball out on
p.teleport((PX - 1, PY - 1, PX + 1, PY + 1), WOUT, kind="drop", out="+y", extra="height 6")
for x, h in zip(range(TX0, TX1), (2, 3, 5, 6, 4, 7, 5, 6, 4, 3)):         # the canyon wall behind the bowl
    p.wall(x, TY0, x + 1, TY0 + 1, ZL + h)
for y, h in zip(range(TY0 + 1, TY0 + 10), (2, 2, 0, 0, 0, 3, 2, 2, 2)):    # ...the crags on its west, but the way in
    if h:
        p.wall(TX0, y, TX0 + 1, y + 1, ZL + h)
p.floor("V", TX1 - 1, TY0 + 1, TX1, TY0 + 2, ZL + 2, "a ledge in the crags: the terrace clock's")
p.wall(TX0, TY0 + 10, TX1, TY0 + 11, max(ZL + 2, ZW + 8), note="the CLIFF: the waterfall's mouth is in its face")
p.guard(TX1 - 1, TY0 + 2, TX1, TY0 + 10, sides=["+x"])

# 7. THE PLUNGE POOL -------------------------------------------------------------------------------------------
QX, QY = PX - 3, TY0 + 11           # the pool's NW corner
p.water(QX, QY, QX + 6, QY + 4, ZW, ZB, extra="ripple %d %d" % (QX + 2, QY + 1))
p.wall(QX - 1, QY, QX, QY + 2, ZW + 4, note="rocks")
p.wall(QX - 1, QY + 2, QX, QY + 4, ZW + 2)
p.floor("P", QX, QY + 4, QX + 6, QY + 5, ZW, "the south bank")
p.floor("P", QX + 6, QY, QX + 8, QY + 5, ZW, "the east bank")
p.wall(QX + 7, QY, QX + 8, QY + 2, ZW + 1.5, note="rocks: one lane out")
p.wall(QX + 7, QY + 3, QX + 8, QY + 5, ZW + 1.5)
p.flag(QX + 7, QY + 2, name="flag 3: the log jam")

# 8. THE LOG JAM and THE SAWMILL -------------------------------------------------------------------------------
JX = QX + 8                         # the jam's first fall
for i in range(3):                  # three falls, a row of pop-up logs on the flat under each
    p.ramp("J", "x", JX + 2 * i, QY + 1, JX + 2 * i + 1, QY + 4, ZW - i, ZW - i - 1, "the log jam: fall %d" % (i + 1))
    p.floor("J", JX + 2 * i + 1, QY + 1, JX + 2 * i + 2, QY + 4, ZW - i - 1)
    p.popspikes([(JX + 2 * i + 1, y) for y in (QY + 1, QY + 2, QY + 3)], 128, 48, seed=32 * i, step=0)
ZD = 1                              # the mill yard and the dock
MX0 = JX + 6
p.floor("D", MX0, QY + 1, MX0 + 4, QY + 9, ZD, "the mill yard")
p.guard(MX0, QY + 8, MX0 + 4, QY + 9, sides=["+y"])
p.guard(MX0 + 3, QY + 1, MX0 + 4, QY + 9, sides=["+x"])
p.wall(MX0 - 3, QY + 6, MX0, QY + 10, ZD + 4, note="the SAWMILL")
p.wall(MX0 - 3, QY + 6, MX0 - 2, QY + 10, ZD + 6, note="its roof ridge, at the back")
p.windmill(MX0, QY + 7, (MX0 - 2, QY + 10), vias=[(MX0 - 2, QY + 7)])
p.floor("D", MX0 - 5, QY + 10, MX0, QY + 13, ZD, "the DOCK")
CUP = (MX0 - 4, QY + 11)
p.cup(*CUP)
p.exit("EXIT: the dock")

p.clock(11, 11, ZC, "tower", own_tile=True)
p.clock(RX0 - 2, RY0 + 3, ZR, "rapids", own_tile=True)
p.clock(TX1 - 1, TY0 + 1, ZL + 2, "terrace")
p.clock(MX0 - 5, QY + 10, ZD, "dock")

# the timber: thin decks on piers ------------------------------------------------------------------------------
deck(7, 12, 12, 16, piers=[(7, 15), (11, 15), (7, 12), (11, 12)])
deck(8, 8, 12, 11, piers=[(8, 10), (11, 10)])
deck(12, 9, 16, 11, piers=[(14, 10)])
deck(0, 0, 0, 0, cells=[k for k, s in p.sec.items() if s == "U"],        # the flume, a pier under each corner
     piers=[(x, y) for x, y, _z in FW[1:-1]])
deck(RX0, RY0, RX1, RY1, piers=[(RX0, RY1 - 1), (RX1 - 1, RY0), (RX0 + 3, RY0 + 3)])
deck(0, 0, 0, 0, cells=[k for k, s in p.sec.items() if s == "L"],
     piers=[(LX0, LY0), (LX0 + 5, LY0 + 5), (LX0 + 5, LY0 - 4), (LX0 - 4, LY0 + 5), (LX0 + 5, SY + 1),
            (S1 + 3, SY + 1), (S1 + 5, SY + 1), (S1 + 10, SY + 1)])


def bowl(x, y):
    """a point in the whirlpool, with the bowl's height there"""
    r = ((x - PX) ** 2 + (y - PY) ** 2) ** 0.5
    t = min(1.0, max(0.0, (r - 1) / (PR - 1.0)))
    return (x, y, ZL - PD / 8.0 * (1 - t * t))


R = [(9.5, 14.5), (9.5, 12.5), (9.5, 11.5, ZS), (9.5, 11.5, ZT), (9.5, 10.5), (10.5, 10), (12, 10), (16, 10)]
R += [(x, y) for x, y, _z in FW[1:]]
R += [(RX0 + 3, RY0 + 2.5), (RX1 - 1, RY1 - 1), "arc", (LX0 + 1, LY0 + 1), (LX0 + 4.5, LY0 + 4.5),
      (LX0 + 4.6, SY + 1), (S1, SY + 1), (S1 + 3, SY + 1), (S1 + 6, SY + 1), (S1 + 9, SY + 1), (TX0 + .5, SY + 1)]
R += [(PX - 3.5, PY - 2)]                   # (the bowl's points below are the sheet's: no `way` on its hole)
R += [bowl(x, y) for x, y in ((PX - 3.5, PY - 2), (PX - 1.5, PY - 3), (PX + 1, PY - 2.8), (PX + 2.6, PY - 1),
                              (PX + 2.4, PY + 1.5), (PX + .5, PY + 2.6), (PX - 1.6, PY + 2), (PX - 2.2, PY + .3),
                              (PX - 1.3, PY - 1.4), (PX + .4, PY - 1.5), (PX + 1.3, PY - .2), (PX + .5, PY + .6),
                              (PX, PY))]
R += ["arc", (WOUT[0] + .5, WOUT[1] + .05, ZW + 6), (WOUT[0] + .5, WOUT[1] + .6, ZW), (QX + 5, QY + 1.5),
      (QX + 7.5, QY + 2.5), (JX + 2, QY + 2.5), (JX + 6, QY + 2.5), (MX0 + 2, QY + 3.5), (MX0 + 2.3, QY + 6.5),
      (MX0 + .5, QY + 7.5), (MX0 - 1.5, QY + 7.5, ZD + 4), (MX0 - 1.5, QY + 9.5, ZD + 4), (MX0 - 1.5, QY + 10.5),
      (CUP[0] + 1.3, CUP[1] + .5), (CUP[0] + .5, CUP[1] + .5)]
for q in R:
    if q == "arc":
        p.arcs.add(("main", len(p.route)))
    else:
        p.route.append(q)

p.beat(9.5, 12.5, "The lift hill", "Roll onto the lift: it carries the ball eight units up the timber tower. "
       "The clock on the tower looks down the whole ride.")
p.beat(14, 10, "The first drop", "Four units in four tiles, straight into the flume. Nothing to steer yet: "
       "this is where the speed comes from.", z=ZT - 1)
p.beat(21, 12.5, "The flume", "A banked chute on trestles, slaloming down in four legs. Its banks are the only "
       "rails: hold the turns. Brake here and there is nothing left for the rapids.", z=ZC - 3)
p.beat(RX0 + 3.5, RY0 + 3.5, "The rapids", "A deck crossed corner to corner past the boulders: the boost pads "
       "turn the flume's run into a run down the screen, at full pace.")
p.beat(RX1 + 1, RY1 + 1, "The broken trestle", "The deck's corner is gone: two tiles of nothing each way and the "
       "far side %d units lower. Rubber clears it only flat out. A speed pickup waits for the player who braked."
       % DROP, z=ZR)
p.beat(S1 + 4.5, SY + 1, "The sluices", "Two drawbridges on timers, out of step. Take both on one run: "
       "stopping on the pier costs a whole cycle.")
p.beat(PX + 2, PY - 2, "The whirlpool", "The bowl takes the ball round and down, and the hole at its centre "
       "swallows it. Its other end is the mouth in the cliff, straight below.")
p.beat(WOUT[0] + 2, WOUT[1] + .2, "The waterfall", "It comes out of a mouth high in the cliff and falls into "
       "the plunge pool. Rubber floats; water kills the bounce. Swim for the gap in the rocks.", z=ZW + 5)
p.beat(JX + 3, QY + 2.5, "The log jam", "Three short falls, and under each a row of logs (pop-up spikes) that "
       "surface in a wave. Go with the wave, not into it.")
p.beat(MX0 + 1.5, QY + 6.5, "The sawmill", "The blades shut the mill's door part of each turn. Through it and "
       "out onto the dock; the cup is to one side.")

if __name__ == "__main__":
    if sys.argv[1:2] == ["--bbc"]:
        for k in list(p.cells):                         # (no `way` inside the bowl: the kit skips section W)
            if (k[0] + .5 - PX) ** 2 + (k[1] + .5 - PY) ** 2 < (PR - 0.5) ** 2:
                p.sec[k] = "W"
        p.write_bbc(os.path.join(ROOT, "apps", "bonanza", "courses", "flume.bbc"))   # (way points: no heights)
    else:
        p.head = p.make_head()
        p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "flume.bbc"))
