#!/usr/bin/env python3
"""COURSE HEDGE, HEDGEHOP GARDENS: the sketch (../HEDGE.md is the design sheet).  Host-only; nothing in `make`
runs it and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py the prototypes' pen on top of it.

    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/hedge.bbc)
    python3 sketch.py --sheet                   the prototype-style sheet of the course as it stands
                                                (build/bzproto/hedge-refined/sheet.png: the engine's picture,
                                                the route and the branches, the beats)

A formal garden whose hedges are a LADDER OF HEIGHTS over the path, MEASURED on the tool's model (../HEDGE.md
section 3): 3/4 of a unit (any Hop), 1 unit (a good Hop: the Hop held for its boost), 1.5 (the Hop and its boost
at one exact moment - or the JUMP pickup's Hop, easily) and the yew and the topiary (walls: nobody's).  So the
garden has a long way round that needs no Hop at all (the route demo), and, for every hedge the player dares,
a straighter line (the GOLD branch).  Rubber only, one exit.

What a HEDGE is here: a raised FLOOR one tile thick, its top ICE.  The engine's `wall` blocks a ball at EVERY
height (SPEC.md 141.12.3.7: "a wall has no top"), so a hedge that can be hopped must be a floor.  Ice is its look
on this palette (green, speckled: a clipped hedge against the chequered lawn); MEASURED, it changes nothing a ball
that crosses does (HEDGE.md section 3).

REFINED (HEDGE.md sections 10 - 13): the KNOT is a knot now (two rings round a turning sundial bed, the
MEDIUM's one real demand on the long way), the key is out of the tall hedge's shadow, and every number is the
course as it passes the course guide.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
import protokit                                                    # noqa: E402
from protokit import Proto                                         # noqa: E402
sys.path.insert(0, HERE)
try:                                       # the art step's file (hedge/art.py): its decals and gate art, when there
    import art as ART                      # noqa: E402
except ImportError:
    ART = None

protokit.BRANCH_RGBS = [(245, 245, 255), (0, 225, 255), (150, 255, 120), (255, 160, 60)]

ORIGIN = 688                      # px.  NOT free (HEDGE.md section 10, MEASURED): the reach needs 672 at least (at 656
WIDTH = 120                       # cell (4, 44)'s footprint starts at px -8) and the 960 px width allows 720 at most;
                                  # within that the origin sets where the camera's LATTICE falls on the garden (SPEC.md
                                  # 141.17.6), and 688 is the one of 672, 688 and 704 at which no Hop of the gold line
                                  # meets a pan on either card (G3).  120 columns, not the kit's 128: 1,296 bytes of map
                                  # less, part of what keeps the course ONE part
HEAD = """
# HEDGE (docs/plans/bonanza-courses/HEDGE.md): HEDGEHOP GARDENS, a formal garden whose hedges are a LADDER OF
# HEIGHTS over the path - 3/4 of a unit (any Hop), 1 (the Hop held for its boost), 1.5 (the Hop and its boost at
# the one moment, or the JUMP pickup's Hop) and the yew (a wall: nobody's).  A long way round for a beginner
# (the route demo: the parterre's walks, the knot garden's rings and its turning sundial, the lily pond's stepping
# stones, the rose walk's thorns, the ha-ha's bridge, two rolling steps to the gazebo) and, for every hedge the
# player dares, a straighter line (the GOLD branch).  Rubber only, one exit.  REFINED to the course guide
# (HEDGE.md sections 10 - 13).  Written by docs/plans/bonanza-courses/hedge/sketch.py --bbc --force; NOT in the
# build (no BZ_COURSES entry, no pathway pad).
course HEDGE "Hedgehop Gardens"
guide                     # a REAL course: held to the course guide's checkable rules
"""
TAIL = """music hedgehop           # its own song (HEDGE.md section 16)
limit 99
target 90
"""


class Garden(Proto):
    """the kit's Proto with the sheet's own LABELS (the engine draws a key, a gate and a pickup only in play)
    and the GOLD line's Hops drawn as arcs"""

    def __init__(self, *a, **k):
        Proto.__init__(self, *a, **k)
        self.labels = []
        self.hops = []
        self._lab_done = False

    def label(self, wx, wy, text, rgb=(170, 255, 170), z=None):
        self.labels.append((wx, wy, z, text, rgb))

    def _tag(self, d, x, y, t, rgb, u):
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

    def make_head(self):
        """the kit's head (width and origin from the course's extent) as a REAL course's"""
        h = Proto.make_head(self).split("\n")
        keep = [ln for ln in h if ln.split()[:1] and ln.split()[0] in ("width", "origin", "ball", "uses", "palette", "medals")]
        if ORIGIN is not None:
            keep = [("origin %d" % ORIGIN) if ln.startswith("origin") else ln for ln in keep]
        if WIDTH is not None:
            keep = [("width %d" % WIDTH) if ln.startswith("width") else ln for ln in keep]
        return HEAD.lstrip("\n") + "\n".join(keep) + "\n" + TAIL


p = Garden("HEDGE", "Hedgehop Gardens", "MEDIUM",
           "Every hedge can be seen over, and each is one of four heights: the better the Hop, the straighter the line.",
           ["rubber"], palette="0 ground 1", medals=(32, 58))

Z = 3                               # the lawns and the paths
H1, H2, H3 = 0.75, 1.0, 1.5         # the ladder: any Hop, the Hop held (its boost), the boost at one moment / JUMP
YEW = 2.25                          # ...and what is nobody's: the yew walls and the topiary (a `wall`)
AY = 36                             # the lower garden's axis (along x); the upper garden's is x = AX
AX = 13


def hedge(x0, y0, x1, y1, h, note=""):
    """a hedge that can be HOPPED: a raised floor, one tile thick, its top ice"""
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


def ring(x0, y0, x1, y1, gaps):
    """the outline of a rect, less its gaps: a hedge ring's cells"""
    return {(x, y) for x in range(x0, x1) for y in range(y0, y1)
            if x in (x0, x1 - 1) or y in (y0, y1 - 1)} - set(gaps)


# ============ THE LOWER GARDEN (x 20 - 36, y 30 - 42, its axis y = 36): the gate, the parterre, the knot =======
p.floor("G", 37, 34, 40, 39, Z, "the GARDEN GATE's terrace, 3 x 5")
p.floor("L", 20, 30, 37, 43, Z, "the lower garden, 17 x 13")
p.start = (38, 36)
p.bumper(37, 34)                    # the gate's urns
p.bumper(37, 38)
# 1. THE PARTERRE: three box beds edged at 3/4 (any Hop); walks between them and round them
for y0 in (31, 35, 39):
    hedge(31, y0, 36, y0 + 3, H1, "a parterre bed's box hedge, 3/4")
    p.floor("L", 32, y0 + 1, 35, y0 + 2, Z + H1, "...and its bed, RAISED to the box's top")   # a sunk bed was a
    # SOFTLOCK: a ball hopped into its one-tile trough had no run-up to hop out (MEASURED, HEDGE.md section 3)
    mitre(31, y0, 36, y0 + 3, H1)
p.bounce(32, 32, 35, 33)            # the side beds are FLOWER beds: springy
p.bounce(32, 40, 35, 41)
# 2. THE KNOT GARDEN: two rings of hedge round a TURNING SUNDIAL BED.  The outer ring is 1 unit, the inner 3/4;
# two spokes of the outer height cut the walk between them into an east half and a west half, so the long way
# goes IN at the east gate, rides the sundial (a 3 x 3 quarter-turn table round its fixed hub) and comes OUT at
# the west.  Each half's far end is a dead end, and each holds an hourglass
KX0, KX1, KY0, KY1 = 21, 30, 32, 41                     # the knot's square, 9 x 9, centred on the axis
TT = (KX0 + 3, KY0 + 3)                                 # the sundial: a 3 x 3 table, its hub the pivot
OUTER = ring(KX0, KY0, KX1, KY1, gaps=[(KX1 - 1, KY1 - 2), (KX0, KY0 + 1)])
# the two spokes: the north one behind the sundial, the south one off its front-left corner - never in front of
# a table cell, where a hedge would hide its ports (SPEC.md 141.43.5)
OUTER |= {(TT[0] + 1, KY0 + 1), (KX0 + 2, KY1 - 2)}
# the inner ring stands on the sundial's two BACK sides only: on its front sides it would hide the ports
INNER = ({(x, KY0 + 2) for x in range(KX0 + 2, KX1 - 2)} | {(KX0 + 2, y) for y in range(KY0 + 2, KY1 - 2)}) - {(KX0 + 2, AY)}
for r in rects(OUTER):
    hedge(r[0], r[1], r[2], r[3], H2, "the knot's outer ring and its spokes, 1 unit")
for r in rects(INNER):
    hedge(r[0], r[1], r[2], r[3], H1, "the knot's inner ring, 3/4")
p.turntable(TT[0], TT[1], 3, "ooo/oo./...")
p.flag(KX1 - 2, AY, name="flag 0")                      # the east walk, one tile wide: every line crosses it before the sundial
p.pickup("hourglass", KX1 - 4, KY0 + 1)                 # the dead ends pay: time
p.pickup("hourglass", KX0 + 1, KY1 - 2)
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
STONES = [(x, AY) for x in range(19, 12, -1)] + [(13, y) for y in range(35, 29, -1)]   # laid edge to edge: section 10
# the pond is an L along the stones' line, a tile of water either side of it: MEASURED (HEDGE.md section 10), the
# 9 x 9 pond of the pen-in cost ~870 occluder records (a swimmer is drawn half under the surface) and 2.6 KB of
# water props, and put the course in TWO PARTS.  The lawn round it is the promenade
pond = ({(x, y) for x in range(14, 20) for y in range(AY - 1, AY + 2)}
        | {(x, y) for x in range(12, 15) for y in range(30, AY + 2)}) - set(STONES)
for r in rects(pond):
    p.water(r[0], r[1], r[2], r[3], Z, Z - 2)
for x, y in STONES:
    p.floor("S", x, y, x + 1, y + 1, Z, "a stepping stone, flush with the water: a swimmer climbs out onto it")
p.guard(20, 30, 21, 36, sides=["-x"])          # the pond's rail: the water is entered at the jetty alone
p.guard(20, 37, 21, 39, sides=["-x"])
p.guard(14, 29, 20, 30, sides=["+y"])
p.guard(11, 29, 13, 30, sides=["+y"])
p.guard(19, 28, 20, 30, sides=["+x"])           # the walk's east end, and the hole between the tall hedge and the roses
p.guard(7, 42, 20, 43, sides=["+y"])
p.life(8, 41)
for x, y in ((10, 33), (10, 37), (16, 39)):
    p.bumper(x, y)                  # urns on the promenade
p.wall(6, 30, 7, 43, Z + YEW, note="the yew wall behind the pond")
for y in (32, 36, 40):
    p.wall(6, y, 7, y + 1, Z + 4.5)

# ============ THE UPPER GARDEN (x 7 - 19, its axis x = 13), up the screen to the right ==========================
p.floor("U", 7, 28, 20, 30, Z, "the walk between the pond and the tall hedge")
p.floor("U", 7, 19, 18, 27, Z, "the FOUNTAIN LAWN, behind the tall hedge")
p.floor("U", 18, 19, 19, 20, Z)
# 3. THE TALL HEDGE, 1.5 units: the Hop and its boost at the one moment - or the JUMP pickup before it - or the
# rose walk round it
hedge(7, 27, 18, 28, H3, "the TALL HEDGE, 1.5 units")
PUX = 15                            # the JUMP pickup, two tiles east of the axis: the gold line takes it on the DIAGONAL
p.pickup("jump", PUX, 28, extra="for 3 respawn")   # (-x and -y at once: straight up the screen), so its flight over the
                                    # hedge pans no column (G3; HEDGE.md section 10)
KEYY = 24                           # the gardener's key: two tiles behind the tall hedge, clear of its shadow
p.key(AX, KEYY, "ring")
p.surface("sand", AX - 1, KEYY + 1, AX + 2, 27, (200, 170, 110))   # a ball that came over the top lands dead: a
# rubber ball's bounce on the lawn after the JUMP's flight was 1.7 s in the air, and the camera panned under it (G3)
# 4. THE ROSE WALK round its end: two rows of timed thorns, rose pillars along its far side
p.floor("R", 19, 19, 20, 28, Z, "the ROSE WALK, 1 wide over the void")
THORNS = (24, 22)                   # the two rows of thorns, IN PHASE: up 1.2 s, down 1.2 s; one down-time carries a
                                    # rolling ball through both, so a ball waits once, on the cell before the first.
                                    # A spike cell that is down is a PIT a ball dips into and bounces out of - a short
                                    # flight - so the rows sit where no pan of either card's camera falls on the route
                                    # (G3; 24/21 and 22/21 met one on the Hercules, 21/20 and 22/20 made the autopilot
                                    # Hop up the walk: MEASURED, HEDGE.md section 10)
# NO ARCH over the walk (the pen-in had three): an archway's near post hides its own cell and the one behind it
# (SPEC.md 141.39), and on a walk where a ball waits, starts from a flag and dies on thorns every placement tried -
# y 27, 26, 25, 23, 22 and 20 - hid it 0.53 - 1.68 s (MEASURED, HEDGE.md section 10).  The roses climb PILLARS on
# the walk's FAR side, which hide nothing
p.float(19, 19, 20, 28, thick=1)
for y in (26, 23):                  # (not at 20: a pillar there stood in front of the turn and hid the ball 1.59 s)
    p.wall(18, y, 19, y + 1, Z + 2, note="a rose pillar")
p.popspikes([(19, THORNS[0])], 128, 64, seed=0)
p.popspikes([(19, THORNS[1])], 128, 64, seed=0)
p.flag(19, 27, name="flag 1")
p.guard(19, THORNS[0], 20, THORNS[0] + 2, sides=["-x", "+x"])
p.guard(19, THORNS[1], 20, THORNS[1] + 2, sides=["-x", "+x"])
p.guard(19, 19, 20, 20, sides=["+x", "-y"])
p.guard(17, 20, 18, 27, sides=["+x"])
p.guard(18, 19, 19, 20, sides=["-y"])
# the fountain on the axis: its jet a thin tower on a paved round (a basin of water here was 8 cells of the
# swimmer's occluders and four water props the one part could not afford: HEDGE.md section 10)
p.wall(13, 22, 14, 23, Z + 4, note="the fountain's jet")
p.flag(16, 21, name="flag 2")                           # on the lawn's east side: both lines cross it, before the ha-ha
# 5. THE HA-HA: a ditch two tiles wide across the lawn, onto a lower lawn; a bridge at its far end
ZL = Z - 0.5
p.floor("V", 7, 14, 20, 17, ZL, "the LOWER LAWN, half a unit down")
p.float(7, 16, 20, 17, thick=1)
p.floor("V", 7, 17, 8, 19, Z, "the ha-ha's bridge")
p.surface("sand", 14, 14, 17, 17, (200, 170, 110))      # where the gold line's Hop over the ha-ha lands: dead (a rubber
                                                        # ball bounced 2.7 s on the lawn, the camera panning: G3)
p.guard(7, 17, 8, 19, sides=["+x"])
p.wall(6, 14, 7, 30, Z + YEW, note="the yew wall along the upper garden's far side")
for y in (15, 19, 23, 27):
    p.wall(6, y, 7, y + 1, Z + 4.5)
# 6. THE GATE the key opens, the steps and THE GAZEBO: an octagon, the cup in it.  The steps are HALF a unit each,
# which every ball rolls up: MEASURED (HEDGE.md section 3), 3/4 steps one tile deep were not climbed from rest by
# any Hop the model was given, and two tiles deep only by a tap at each riser - a fiddle at the finish, where the
# long way promises no Hop.  The rungs of the ladder are the hedges'
SD = 1                              # a step's depth (tiles)
GY1 = 14                            # the foot of the stair: the lower lawn's back row
STEP = 0.5
for i in (1, 2):
    p.floor("V", 13, GY1 - i * SD, 14, GY1 - (i - 1) * SD, ZL + STEP * i, "the gazebo's steps, half a unit each" if i == 1 else "")
    p.guard(13, GY1 - i * SD, 14, GY1 - (i - 1) * SD, sides=["-x", "+x"])
ZG = ZL + 3 * STEP
GZ0 = GY1 - 2 * SD - 5              # the gazebo's back row
p.floor("Z", 11, GZ0, 16, GZ0 + 5, ZG, "the GAZEBO, 5 x 5, an octagon")
p.octa(11, GZ0, 16, GZ0 + 5)
_GATE_ART = getattr(ART, "GATES", {}).get("gate")
p.gate(13, GY1 - 1, "ring", "y", art=_GATE_ART)      # its art a wrought-iron garden gate (hedge/art.py, ART.md)
p.guard(12, GZ0, 15, GZ0 + 1, sides=["-y"])
p.guard(11, GZ0 + 1, 12, GZ0 + 4, sides=["-x"])
p.guard(15, GZ0 + 1, 16, GZ0 + 4, sides=["+x"])
p.guard(12, GZ0 + 4, 13, GZ0 + 5, sides=["+y"])
p.guard(14, GZ0 + 4, 15, GZ0 + 5, sides=["+y"])
p.cup(13, GZ0 + 2)
p.exit("THE GAZEBO: the cup")
for x, h in ((11, 3.5), (13, 5.5), (15, 3.5)):
    p.wall(x, GZ0 - 2, x + 1, GZ0 - 1, ZG + h, note="topiary behind the gazebo")
p.guard(19, 14, 20, 17, sides=["+x"])
p.guard(7, 14, 13, 15, sides=["-y"])
p.guard(14, 14, 20, 15, sides=["-y"])

# the clocks: the PICK is a STANDARD ROSE in a garden urn that sheds its petals down the course (hedge/CLOCKS.md;
# its frames are drawn, priced and checked in hedge/clocks/frames.py).  A clock frame is code in tools/bbcourse.py,
# which an art step may not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool
# support"); until then the course ships the tool's crystal.  `--rose` forces the names (a file that compiles only
# once they are in).  No clock moved for the art.
CLOCK_FRAMES = ("rose0", "rose1", "rose2", "rose3")


def _frames():
    if "--rose" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
ROSE = _FR[0] is not None
CLOCK_NOTE = ("gate: six roses", "knot: four roses", "pond: two roses", "lawn: bare, the petals down") \
    if ROSE else ("gate", "knot", "pond", "lawn")
p.clock(39, 34, Z, CLOCK_NOTE[0], frame=_FR[0])
p.clock(24, 43, Z, CLOCK_NOTE[1], own_tile=True, frame=_FR[1])
p.clock(11, 30, Z, CLOCK_NOTE[2], frame=_FR[2])     # by the stones' end and the walk to the roses (G12)
p.clock(18, 15, ZL, CLOCK_NOTE[3], frame=_FR[3])

if ART:
    p.comment("ART (docs/plans/bonanza-courses/hedge/art.py draws the files and places them: ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)


# ---- the long way round (the main route: no hedge hopped; the gazebo's two half-unit steps are rolled) -------
EG, WG = (KX1 - 1, KY1 - 2), (KX0, KY0 + 1)             # the knot's east and west gates
p.route = [(38.5, 36.5), (36.5, 36.5), (36.5, 38.5), (30.5, 38.5), (30.5, EG[1] + .5), (EG[0] + .5, EG[1] + .5),
           (EG[0] - .5, EG[1] + .5), (EG[0] - .5, AY + .5), (TT[0] + 2.5, AY + .5), (TT[0] + 1.5, AY + .5),
           (TT[0] + .5, AY + .5), (KX0 + 1.5, AY + .5), (KX0 + 1.5, WG[1] + .5), (WG[0] + .5, WG[1] + .5),
           (20.5, WG[1] + .5), (20.5, AY + .5), (17.5, AY + .5), (15.5, AY + .5), (13.5, AY + .5), (13.5, 33.5),
           (13.5, 31.5), (13.5, 29.5), (19.5, 29.4), (19.5, 20.5), (18.5, 19.5), (16.5, 21.5), (15.5, KEYY + .5),
           (AX + .5, KEYY + .5), (11.4, KEYY + .5), (11.4, 20.5), (7.5, 19.5), (7.5, 16.5),
           (10.5, 15.5), (13.5, 15.5), (13.5, GY1 - .5), (13.5, GY1 - 1.5), (13.5, GZ0 + 4.5), (13.5, GZ0 + 2.5)]


def line(name, pts):
    """a branch: (x, y[, "fly"]) - "fly" marks the leg INTO that point as a flight"""
    p.branches[name] = [(q[0], q[1]) for q in pts]
    p.arcs |= {(name, i) for i, q in enumerate(pts) if len(q) > 2}


line("GOLD", [(38.5, 36.5), (36.5, 36.5), (36.5, 38.5), (30.5, 38.5), (30.5, EG[1] + .5), (EG[0] - .5, EG[1] + .5),
              (EG[0] - .5, AY + .5), (TT[0] + 2.5, AY + .5), (TT[0] + .5, AY + .5), (22.5, 36.5), (22.5, 38.5), (20.5, 38.5),
              (20.5, 36.5), (13.5, 36.5), (13.5, 31.5), (13.5, 29.5), (PUX + 1.5, 29.5), (PUX + .5, 28.5), (PUX - 1.5, 26.5), (13.5, KEYY + .5),
              (15.5, KEYY + .5), (15.5, 20.5), (15.5, 15.5), (13.5, 15.5), (13.5, GZ0 + 4.5), (13.5, GZ0 + 2.5)])
p.hops = [((22.4, 38.5), (20.6, 38.5))]
p.hops += [((PUX + .4, 28.4), (PUX - 1.4, 26.6)), ((15.5, 19.3), (15.5, 15.6))]

p.beat(38.5, 37.6, "Reading the garden", "Chequers are paths and lawns. GREEN is a clipped hedge, one tile thick, "
       "and its face says how high: 3/4 of a unit, 1 unit or 1.5. Yew and topiary (dithered tops) are walls: nobody's.")
p.beat(36.5, 40, "The parterre", "Three box beds edged at 3/4. The long way goes round, by the walk between two beds. Any Hop "
       "goes straight over the middle bed. The side beds are flowers: springy.")
p.beat(24.5, 39, "The knot garden", "Two rings round a turning sundial. In at the east gate, ride the sundial's "
       "hub, out at the west. Or hop the outer ring (1 unit) on the axis. Each dead end holds an hourglass.")
p.beat(16.5, 34.8, "The lily pond", "Seven stepping stones, flush with the water: roll them (both lines do); or "
       "swim (rubber floats, slowly); or keep dry on the promenade round the far side (a life at its far corner).")
p.beat(8.5, 27.5, "The tall hedge", "1.5 units: the Hop and its boost at the one moment, or the JUMP pickup in "
       "front of it (it comes back).", z=Z + 1.6)
p.beat(20.6, 25.6, "The rose walk", "The way round the tall hedge: two rows of thorns, in step, timed and not "
       "jumped; roses on pillars along its far side. A flag at its foot.")
p.beat(15, 25.3, "The gardener's key", "Two tiles behind the tall hedge, on the axis, sand before it.")
p.beat(13.5, 18, "The ha-ha", "A ditch two tiles wide, the far lawn half a unit lower: a running Hop onto sand. Or the "
       "bridge at its far end, by the yew. A flag before it.", z=Z)
p.beat(13.5, 13.5, "The gate and the gazebo", "The key opens the gate on the steps: two half-unit steps any "
       "ball rolls up, into the octagon. The cup holes a slow ball only: too fast and it lips out.", z=ZG)

p.label(13.5, KEYY + .5, "KEY", (255, 230, 60))
p.label(13.5, 13.5, "GATE", (255, 150, 90), z=ZG - 1)
p.label(PUX + .5, 28.5, "JUMP", (255, 255, 255))
p.label(19.5, THORNS[0] + .5, "thorns", (255, 255, 255))
p.label(19.5, THORNS[1] + .5, "thorns", (255, 255, 255))
p.label(TT[0] + 1.5, TT[1] + 1.5, "sundial", (255, 255, 255))


def sheet():
    """the prototype kit's sheet of the course as it stands (the engine's own picture), into build/"""
    work = os.path.join(ROOT, "build", "bzproto", "hedge-refined")
    os.makedirs(work, exist_ok=True)
    bbc = os.path.join(work, "hedge.bbc")
    p.bbc(bbc, force=True)
    pic, meta = p.picture(bbc, work)
    p.sheet(pic, meta, os.path.join(work, "sheet.png"))
    print("sheet: %s" % os.path.join(work, "sheet.png"))


def emit(out):
    p.head = p.make_head()
    held = p.route, p.branches
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    try:
        p.bbc(out, force=True)
    finally:
        p.route, p.branches = held


if __name__ == "__main__":
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "hedge.bbc")
        if os.path.exists(out) and "--force" not in sys.argv:
            sys.exit("sketch.py: %s exists; --force to re-emit it" % out)
        emit(out)
        print("wrote %s; the route %.0f tiles%s" % (out, p.route_tiles(p.route), "".join(
            "; %s %.0f" % (n, p.route_tiles(r)) for n, r in p.branches.items())))
    elif "--sheet" in sys.argv:
        p.head = p.make_head()
        sheet()
    else:
        print(__doc__)
