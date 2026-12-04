#!/usr/bin/env python3
"""PROTOTYPE 5, HEDGEHOP GARDENS (HEDGE): a formal garden whose hedges are a LADDER OF HEIGHTS.  MEDIUM,
rubber only, one exit.

The idea: every hedge is low enough to see over and is one of four heights over the path - 3/4 of a unit (any
Hop), 1 unit (a good Hop), 1.5 units (a Hop and its BOOST) and topiary (nobody's).  So the garden has a long
way round that hops nothing (the red route) and, for every hedge the player dares, a straighter line: the GOLD
line runs up the garden's two axes over six hedges, the lily pond's stepping stones and the ha-ha.

The garden is an L seen from its terrace: the LOWER GARDEN (gate, parterre, knot) runs up the screen to the
left, the LILY POND fills the corner, and the UPPER GARDEN (the tall hedge and its rose walk, the fountain lawn,
the ha-ha, the gazebo) runs up the screen to the right.

What a HEDGE is here: a raised FLOOR one tile thick, its top ICE.  The engine's `wall` blocks a ball at EVERY
height (SPEC.md 141.12.3.7: "a wall has no top"), so a hedge that can be hopped must be a floor.  Ice is its
look (on this palette ice is plain green, speckled: a clipped hedge, against the chequered paths) and its
manners: a ball that makes the height slides across the top and off the far side.  The yew and the topiary are
`wall`s (dithered tops): nobody's.

    python3 hedge.py --size     # hedge.bbc, hedge.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protokit
from protokit import Proto

# the sheet's branch colours: the kit's gold and green are lost on this palette's yellow and green floors
protokit.BRANCH_RGBS = [(245, 245, 255), (0, 225, 255), (150, 255, 120)]


class Garden(Proto):
    """the kit's Proto, with the sheet's own LABELS (the engine draws a key, a gate and a pickup only in play,
    so the sheet names them) and a `pickup` that does not trip over the pen's glyph call"""

    def __init__(self, *a, **k):
        Proto.__init__(self, *a, **k)
        self.labels = []         # (wx, wy, z, text, rgb)
        self.hops = []           # ((wx, wy), (wx, wy)): a Hop of the gold line, drawn as a little arc
        self._lab_done = False

    def label(self, wx, wy, text, rgb=(170, 255, 170), z=None):
        self.labels.append((wx, wy, z, text, rgb))

    def pickup(self, kind, x, y, extra=""):
        self.uses.add("pickups")
        self.lines.append("prop %s %d %d%s" % (kind, x, y, " " + extra if extra else ""))

    def _tag(self, d, x, y, t, rgb, u):
        # the first tag the sheet draws is START's, at Q(start) + (7u, -5u): from it, the picture's transform
        if not self._lab_done and t == "START":
            self._lab_done = True
            sx, sy = self.start
            sz = (self.zat(sx + 0.5, sy + 0.5) or 0) + 0.5
            ox = x - 7 * u - 16 * ((sx + 0.5) - (sy + 0.5)) * u
            oy = y + 5 * u - (8 * ((sx + 0.5) + (sy + 0.5)) - 8 * sz) * u
            def Q(wx, wy, z):
                return ox + 16 * (wx - wy) * u, oy + (8 * (wx + wy) - 8 * z) * u
            for a, b in self.hops:
                za, zb = self.znear(*a) + 0.5, self.znear(*b) + 0.5
                pa, pb = Q(a[0], a[1], za), Q(b[0], b[1], zb)
                lift = max(9 * u, 0.5 * ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** 0.5)
                n = 12
                seg = [(pa[0] + (pb[0] - pa[0]) * t / n, pa[1] + (pb[1] - pa[1]) * t / n - lift * 4 * (t / n) * (1 - t / n))
                       for t in range(n + 1)]
                d.line(seg, fill=(0, 0, 0, 255), width=int(3.6 * u), joint="curve")
                d.line(seg, fill=(255, 255, 255, 255), width=int(1.8 * u), joint="curve")
            for wx, wy, z, text, c in self.labels:
                zz = z if z is not None else self.znear(wx, wy)
                Proto._tag(d, ox + 16 * (wx - wy) * u + 3 * u, oy + (8 * (wx + wy) - 8 * zz) * u - 12 * u, text, c, u * 0.9)
        Proto._tag(d, x, y, t, rgb, u)


p = Garden("HEDGE", "Hedgehop Gardens", "MEDIUM",
           "Every hedge can be seen over, and each is one of four heights: the better the Hop, the straighter the line.",
           ["rubber"], palette="0 ground 1", medals=(32, 58))

Z = 3                               # the lawns and the paths
H1, H2, H3 = 0.75, 1.0, 1.5         # the ladder: any Hop, a good Hop, a Hop and its boost
YEW = 2.25                          # ...and what is nobody's: the yew walls and the topiary (a `wall`)
AY, BX = 36, 13                     # the lower garden's axis (along x), the upper garden's (along y)


def hedge(x0, y0, x1, y1, h, note=""):
    """a hedge that can be HOPPED: a raised floor, one tile thick"""
    p.floor("H", x0, y0, x1, y1, Z + h, note or "a hedge, %g over the path" % h)
    p.surface("ice", x0, y0, x1, y1, (60, 200, 60))


def mitre(x0, y0, x1, y1, h):
    """a hedge ring's four corners cut on the diagonal: the bed reads as an octagon"""
    for x, y, keep in ((x0, y0, "down"), (x1 - 1, y0, "left"), (x0, y1 - 1, "right"), (x1 - 1, y1 - 1, "up")):
        p.floor("L", x, y, x + 1, y + 1, Z, "a mitred corner: lawn...")
        p.half("H", keep, x, y, Z + h)


def rects(cells):
    """a set of cells as a few rects (rows of runs, merged down)"""
    out, left = [], set(cells)
    while left:
        x, y = min(left)
        y1 = y
        while (x, y1) in left:
            y1 += 1
        x1 = x + 1
        while all((x1, yy) in left for yy in range(y, y1)):
            x1 += 1
        for xx in range(x, x1):
            for yy in range(y, y1):
                left.discard((xx, yy))
        out.append((x, y, x1, y1))
    return out


# ============ THE LOWER GARDEN (x 20 - 39, y 30 - 42, its axis y = 36): the gate, the parterre, the knot =======
p.floor("G", 37, 34, 40, 39, Z, "the GARDEN GATE's terrace, 3 x 5")
p.floor("L", 20, 30, 37, 43, Z, "the lower garden, 17 x 13")
p.start = (38, 36)
p.bumper(37, 34)                    # the gate's urns
p.bumper(37, 38)
# 1. THE PARTERRE: three box beds edged at 3/4 (any Hop), and the hedge behind them
for y0 in (31, 35, 39):
    hedge(31, y0, 36, y0 + 3, H1, "a parterre bed's box hedge, 3/4")
    p.floor("L", 32, y0 + 1, 35, y0 + 2, Z, "...and its bed")
    mitre(31, y0, 36, y0 + 3, H1)
p.bounce(32, 32, 35, 33)            # the side beds are FLOWER beds: springy
p.bounce(32, 40, 35, 41)
hedge(29, 31, 30, 42, H1, "the parterre's back hedge, 3/4: the outer walks pass its two ends")
# 2. THE KNOT GARDEN: four hedges at 1 unit, three walks between them, the gaps at alternate ends
hedge(27, 30, 28, 36, H2, "the knot: its front hedge, 1 unit, a gap on the axis")
hedge(27, 37, 28, 43, H2)
hedge(25, 30, 26, 42, H2, "the knot: a gap at the left end")
hedge(23, 31, 24, 43, H2, "the knot: a gap at the right end")
hedge(21, 30, 22, 36, H2, "the knot: its back hedge, a gap on the axis")
hedge(21, 37, 22, 43, H2)
p.pickup("hourglass", 26, 30)       # the dead ends pay: time, and a life
p.pickup("hourglass", 22, 42)
# the lower garden's edges: a yew wall on the far side (it hides nothing), rails on the near ones
p.wall(22, 29, 40, 30, Z + YEW, note="the yew wall along the lower garden's far side")
for x in (25, 29, 33, 37):
    p.wall(x, 29, x + 1, 30, Z + 4.5, note="a topiary tower")
p.guard(20, 42, 37, 43, sides=["+y"])
p.guard(36, 39, 37, 43, sides=["+x"])
p.guard(36, 30, 37, 34, sides=["+x"])
p.guard(37, 34, 40, 39, sides=["+x", "+y", "-y"])
p.guard(20, 30, 22, 31, sides=["-y"])

# ============ THE LILY POND, in the corner (x 7 - 19, y 30 - 42) ===============================================
p.floor("P", 7, 30, 20, 43, Z, "the pond's lawns: the promenade round its far sides")
STONES = [(19, 36), (17, 36), (15, 36), (13, 36), (13, 34), (13, 32), (13, 30)]
pond = {(x, y) for x in range(11, 20) for y in range(30, 39)} - set(STONES) - {(11, 38)}
for r in rects(pond):
    p.water(r[0], r[1], r[2], r[3], Z, Z - 2)
for x, y in STONES:
    p.floor("S", x, y, x + 1, y + 1, Z + 0.25, "a stepping stone")
p.guard(20, 30, 21, 36, sides=["-x"])          # the pond's rail: the water is entered at the jetty alone
p.guard(20, 37, 21, 39, sides=["-x"])
p.guard(14, 29, 20, 30, sides=["+y"])
p.guard(11, 29, 13, 30, sides=["+y"])
p.guard(7, 42, 20, 43, sides=["+y"])
p.life(8, 41)
for x, y in ((10, 32), (10, 38), (12, 39), (18, 39)):
    p.bumper(x, y)                  # urns along the pond's far rim
p.hump(16, 40, Z, along="y", n=4, height=8)    # the ROLLING LAWN: two swells across the promenade
p.hump(8, 35, Z, along="x", n=4, height=8)
p.wall(6, 30, 7, 43, Z + YEW, note="the yew wall behind the pond")
for y in (32, 36, 40):
    p.wall(6, y, 7, y + 1, Z + 4.5)

# ============ THE UPPER GARDEN (x 7 - 19, its axis x = 13), up the screen to the right ==========================
p.floor("U", 7, 28, 20, 30, Z, "the walk between the pond and the tall hedge")
p.floor("U", 7, 19, 18, 27, Z, "the FOUNTAIN LAWN, behind the tall hedge")
p.floor("U", 18, 19, 19, 20, Z)
# 3. THE TALL HEDGE, 1.5 units: a Hop and its boost - or the JUMP pickup before it - or the rose walk round it
hedge(7, 27, 18, 28, H3, "the TALL HEDGE, 1.5 units")
p.pickup("jump", 13, 28, extra="for 3 respawn")
p.key(13, 26, "ring")               # the gardener's key, behind it
p.bumper(12, 26)
p.bumper(14, 26)
p.surface("sand", 13, 26, 14, 27, (200, 170, 110))
p.flag(13, 25, name="flag 1")
# 4. THE ROSE WALK round its end: three arches (no Hop under one), thorns between them
p.floor("R", 19, 19, 20, 28, Z, "the ROSE WALK, 1 wide over the void")
for y in (26, 23, 20):
    p.archway(19, y, "y")
p.float(19, 19, 20, 28, thick=1)
for y in (26, 23, 20):                         # the arches' legs stand beside the bridge, not on the ground
    p.float(18, y, 19, y + 1, thick=4)
    p.float(20, y, 21, y + 1, thick=4)
p.popspikes([(19, 24)], 128, 64, seed=0)
p.popspikes([(19, 21)], 128, 64, seed=64)
p.flag(19, 27, name="flag 0")
p.guard(19, 24, 20, 26, sides=["-x", "+x"])
p.guard(19, 21, 20, 23, sides=["-x", "+x"])
p.guard(19, 19, 20, 20, sides=["+x", "-y"])
p.guard(17, 20, 18, 27, sides=["+x"])
p.guard(18, 19, 19, 20, sides=["-y"])
# the fountain: a basin on the axis, its jet a thin tower
basin = {(x, y) for x in range(12, 15) for y in range(21, 24)} - {(13, 22)}
for r in rects(basin):
    p.water(r[0], r[1], r[2], r[3], Z, Z - 2)
p.wall(13, 22, 14, 23, Z + 4, note="the fountain's jet")
# 5. THE HA-HA: a ditch two tiles wide across the lawn, onto a lower lawn; a bridge at its far end
ZL = Z - 0.5
p.floor("V", 7, 14, 20, 17, ZL, "the LOWER LAWN, half a unit down")
p.float(7, 16, 20, 17, thick=1)
p.floor("V", 7, 17, 8, 19, Z, "the ha-ha's bridge")
p.guard(7, 17, 8, 19, sides=["+x"])
p.wall(6, 14, 7, 30, Z + YEW, note="the yew wall along the upper garden's far side")
for y in (15, 19, 23, 27):
    p.wall(6, y, 7, y + 1, Z + 4.5)
# 6. THE GATE the key opens, the steps (3/4 each) and THE GAZEBO: an octagon, the cup in it
p.floor("V", 13, 13, 14, 14, ZL + 0.75, "the gazebo's steps: 3/4 each")
p.floor("V", 13, 12, 14, 13, ZL + 1.5)
ZG = ZL + 2.25
p.floor("Z", 11, 7, 16, 12, ZG, "the GAZEBO, 5 x 5, an octagon")
p.octa(11, 7, 16, 12)
p.gate(13, 13, "ring", "y")
p.guard(12, 7, 15, 8, sides=["-y"])
p.guard(11, 8, 12, 11, sides=["-x"])
p.guard(15, 8, 16, 11, sides=["+x"])
p.guard(12, 11, 13, 12, sides=["+y"])
p.guard(14, 11, 15, 12, sides=["+y"])
p.cup(13, 9)
p.exit("THE GAZEBO: the cup")
for x, h in ((11, 3.5), (13, 5.5), (15, 3.5)):
    p.wall(x, 5, x + 1, 6, ZG + h, note="topiary behind the gazebo")
p.guard(19, 14, 20, 17, sides=["+x"])
p.guard(7, 14, 13, 15, sides=["-y"])
p.guard(14, 14, 20, 15, sides=["-y"])

p.clock(39, 34, Z, "gate")
p.clock(24, 43, Z, "knot", own_tile=True)
p.clock(8, 31, Z, "pond")
p.clock(18, 15, ZL, "lawn")

# ---- the long way round (the main route: no hedge hopped) ----------------------------------------------------
p.route = [(38.5, 36.5), (36.5, 36.5), (36.5, 42.5), (28.5, 42.5), (28.5, 36.5), (26.5, 36.5), (26.5, 42.5),
           (24.5, 42.5), (24.5, 30.5), (22.5, 30.5), (22.5, 36.5), (20.5, 36.5), (20.5, 40.5), (8.5, 40.5),
           (8.5, 29.5), (19.5, 29.4), (19.5, 27.5), (19.5, 19.5), (18.5, 19.5), (15.6, 20.4), (15.6, 25.5),
           (13.5, 25.5), (13.5, 26.5), (13.5, 25.4), (11.4, 24.6), (11.4, 20.5), (7.5, 19.5), (7.5, 16.5),
           (10.5, 15.5), (13.5, 15.5), (13.5, 11.5), (13.5, 9.5)]


def line(name, pts):
    """a branch: (x, y[, "fly"]) - "fly" marks the leg INTO that point as a flight"""
    p.branches[name] = [(q[0], q[1]) for q in pts]
    p.arcs |= {(name, i) for i, q in enumerate(pts) if len(q) > 2}


line("SWIM", [(20.5, 36.5), (19.5, 36.2), (14.2, 31.5), (13.5, 29.5)])
line("GOLD", [(38.5, 36.5), (20.5, 36.5), (13.5, 36.5), (13.5, 25.4), (15.5, 24.3), (15.5, 20.7), (13.5, 19.6),
              (13.5, 16.4), (13.5, 11.5), (13.5, 9.5)])
p.hops = [((36.4, 36.5), (34.6, 36.5)), ((32.4, 36.5), (30.4, 36.5)), ((30.3, 36.5), (28.6, 36.5)),
          ((26.4, 36.5), (24.6, 36.5)), ((24.4, 36.5), (22.6, 36.5))]
p.hops += [((a + 0.5, 36.5), (a - 1.5, 36.5)) for a in (19, 17, 15)]
p.hops += [((13.5, b + 0.5), (13.5, b - 1.5)) for b in (36, 34, 32)]
p.hops += [((13.5, 28.6), (13.5, 26.5)), ((13.5, 19.5), (13.5, 16.5))]

p.beat(38.5, 37.6, "Reading the garden", "Chequers are paths and lawns. GREEN is a clipped hedge, one tile thick, "
       "and its face says how high: 3/4 of a unit, 1 unit or 1.5. Its top is slick (ice): a ball that makes the "
       "height slides across and off the far side. Yew and topiary (dithered tops) are walls: nobody's.")
p.beat(36.5, 40, "The parterre", "Three box beds edged at 3/4, and a hedge behind them. The long way (red) goes "
       "round by the outer walk. Any Hop goes straight through the middle bed and over the back hedge. The "
       "side beds are flowers: springy.")
p.beat(24.5, 39, "The knot garden", "Four hedges at 1 unit, the gaps at alternate ends: the long way is three "
       "whole walks, there and back, all in view. A good Hop over the two middle hedges, on the axis, saves 24 "
       "tiles. Each dead end holds an hourglass.")
p.beat(16.5, 34.8, "The lily pond", "Three ways over. Hop the seven stepping stones, a tile of water between "
       "each and a turn in the middle: miss and you swim. Or swim: rubber floats, slowly. Or keep dry: the "
       "promenade round the far side, past the urns (a life at its corner).")
p.beat(8.5, 27.5, "The tall hedge", "1.5 units, wall to wall: a Hop and its boost at the first bounce. The JUMP "
       "pickup in front of it (it comes back) is for the player who cannot boost.", z=Z + 1.6)
p.beat(20.6, 25.6, "The rose walk", "The way round the tall hedge: a bridge of three rose arches. Nothing Hops "
       "under an arch, so the thorns between them (pop-up spikes, one after the other) are timed, not jumped. "
       "A flag before the first.")
p.beat(15, 25.3, "The gardener's key", "Right behind the tall hedge, between two urns, on a bed of sand: a ball "
       "that came over the top lands dead on it. The long way comes back for it round the fountain. A flag "
       "beside it.")
p.beat(13.5, 18, "The ha-ha", "A ditch two tiles wide across the whole lawn, the far lawn half a unit lower: a "
       "running Hop, anywhere along it. The cautious walk to the bridge at its far end, by the yew.", z=Z)
p.beat(13.5, 13.5, "The gate and the gazebo", "The key opens the gate on the steps: three Hops of 3/4 up into "
       "the octagon, and the cup. The topiary stands behind it, where it hides nothing.", z=ZG)

p.label(13.5, 26.5, "KEY", (255, 230, 60))
p.label(13.5, 13.5, "GATE", (255, 150, 90), z=ZG - 1)
p.label(13.5, 28.5, "JUMP", (255, 255, 255))
p.label(19.5, 24.5, "thorns", (255, 255, 255))
p.label(19.5, 21.5, "thorns", (255, 255, 255))
p.label(29.5, 33.5, "3/4: any Hop", z=Z + H1)
p.label(25.5, 33.5, "1 unit: a good Hop", z=Z + H2)
p.label(10.5, 27.5, "1.5: Hop + boost", z=Z + H3)
p.label(31.5, 29.5, "yew, topiary: nobody's", z=Z + YEW)

if __name__ == "__main__":
    p.build()
