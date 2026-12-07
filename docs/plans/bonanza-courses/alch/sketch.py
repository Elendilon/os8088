#!/usr/bin/env python3
"""THE ALCHEMIST'S SCALES (ALCH): the sketch (../ALCH.md is the design sheet).  Host-only; nothing in `make` runs it
and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/alch.bbc)

One weight see-saw, THE GREAT SCALES, stands between the hub (the Transmutation Circle) and two ledges.  Its far
end rests UP, beside the HIGH ledge (its left lane); tipped, it lies DOWN on the LOW ledge (its right lane).  STEEL
tips it at once and is laid down to the FURNACE; GLASS is so light it is across before the beam moves and reaches
the OBSERVATORY; RUBBER is in between and is tipped out.  The observatory holds the RING key; the furnace's PLUS
plate lowers the drawbridge; both open the VAULT, which only rubber crosses (a hop over a gap).  The beam
REMEMBERS: tipped, it stays tipped until a respawn, so the BRASS STEPS climb to its raised arm to level it again.
The secret, "lead into gold": the lodestone drags steel off the furnace walk at the one gap in its rail, down to the
cellar's sand and the gold (exit 1, hidden).  REFINED from the prototype (protos/alch.py, protos/alch.png): every
number here is the course as it passes the course guide (ALCH.md 10 - 13).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from penkit import DIRV                    # noqa: E402
from protokit import Proto                 # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
try:                                       # the art step's file (alch/art.py), when there
    sys.path.insert(0, HERE)
    import art as ART                      # noqa: E402
except ImportError:
    ART = None

MARGIN = int(os.environ.get("ALCH_MARGIN", "5"))  # tiles of void each side: the reach is 3 cells, a cell's footprint
ORIGIN, WIDTH = None, None                      # 1.5 more (candy's 5); the kit's 7 is a draft's allowance (ALCH.md 2)
ORG_DX, WID_DX = 0, 0                           # the origin's and width's shift off the least (ALCH.md 2: G3)
PSEED, PWAVE = 0, 32                       # the retorts' phase: the first row's seed, and each next row's step
TOWERS = int(os.environ.get("ALCH_TOWERS", "0"))   # the three STONE towers (chimney, vault, dome): set dressing,
                                                  # off for the binding size (ALCH.md 10); the art step prices them
HEAD = """
# THE ALCHEMIST'S SCALES (ALCH; docs/plans/bonanza-courses/ALCH.md): one see-saw weighs the ball.  STEEL tips the
# Great Scales at once and is laid down to the furnace (coals, the lodestone walk, the PLUS plate); GLASS is across
# before the beam moves and reaches the observatory (the lens, the updraft, the RING key); RUBBER, tipped out of
# both, is the one ball that hops the vault's gap to the Philosopher's Stone (exit 0).  The secret, lead into gold:
# let the lodestone drag the steel ball off the walk to the cellar (exit 1, hidden).  REFINED to the course guide.
# Written by docs/plans/bonanza-courses/alch/sketch.py --bbc --force; in no build (no BZ_COURSES entry, no pad).
course ALCH "The Alchemists Scales"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses %s
palette 1 dim
music alchemist           # its own song (ALCH.md section 16)
medals %d %d
limit 99
target 90
"""
MEDALS = (66, 86)


class Alch(Proto):
    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8) + int(os.environ.get("ALCH_WX", WID_DX))
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16 + int(os.environ.get("ALCH_OX", ORG_DX))
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)


p = Alch("ALCH", "The Alchemist's Scales", "HARD", "", ["rubber", "steel", "glass"])
for s, c in (("H", (200, 190, 230)), ("F", (230, 140, 110)), ("O", (150, 220, 240)), ("V", (220, 200, 120)),
             ("C", (235, 215, 140)), ("W", (240, 240, 250))):
    p.col(s, c)
BRASS, STONE = (230, 200, 90), (170, 170, 190)
p.scale = 1.0


def flag(x, y, name):
    """a flag AS TOUCHED (no `ball`): a respawn there is the ball that touched it"""
    p.raw("checkpoint %d %d   # %s" % (x, y, name))


p.float_all(10, 8, 54, 58)
ZH = 6                              # the hub, the beam's near end at rest, and the LOW ledge
ZP = ZH + 1                         # the beam's pivot
ZHI = ZP + 0.5                      # the HIGH ledge: half a unit under the beam's far end at rest (ALCH.md 3: at
#                                     8 or 8.5 glass holding the pair is tipped short of it; at 7.5 it rolls on)
ZG = ZH + 4.0                       # the observatory's gallery
ZT = ZH + 0.5                       # the hearth: level with the coals' tops (off them is no drop: G3)
ZF = ZT - 1                         # the furnace walk
ZC = ZF - 2                         # the cellar
ZV = ZH                             # the vault's hall: level with the landing (a step down set rubber bouncing: G3)
ZL = ZV + 0.75                      # across the one-tile gap, a LEDGE 0.75 up: rubber's Hop from the run down the hall
ZA = ZL + 0.25                        # the wheel, the gate and the Stone's dais: a quarter unit up off the ledge
                                    # (ALCH.md 3; a unit up wanted a late "and again" the autopilot never presses)

# 1. THE TRANSMUTATION CIRCLE: the hub, an octagon; the three pads on the run-ups; the start ---------------------
p.floor("H", 27, 28, 35, 36, ZH, "the TRANSMUTATION CIRCLE, 8 x 8")
p.octa(27, 28, 35, 36)
p.start = (34, 29)                  # the circle's east side: the glass lane's run-up starts with a -x leg (ALCH.md 2: G3)
p.floor("H", 30, 26, 32, 28, ZH, "the causeway out to the Scales, 2 x 2")
GLASS_PAD, STEEL_PAD, RUBBER_PAD = (30, 29), (31, 31), (29, 34)
p.pad("glass", *GLASS_PAD)          # the LEFT lane's run-up: the HIGH ledge's
p.pad("steel", *STEEL_PAD)          # the RIGHT lane's: the LOW ledge's
p.pad("rubber", *RUBBER_PAD)        # between the west door (home from the observatory) and the drawbridge
p.guard(27, 29, 28, 30, sides=["-x"])
p.guard(27, 32, 28, 35, sides=["-x"])
p.guard(30, 35, 34, 36, sides=["+y"])
p.guard(34, 29, 35, 33, sides=["+x"])     # (none at (34, 33): the flue's last pipe stands there)
p.guard(34, 34, 35, 35, sides=["+x"])
p.guard(32, 28, 34, 29, sides=["-y"])
p.guard(28, 28, 30, 29, sides=["-y"])
p.guard(28, 35, 29, 36, sides=["+y"])
p.guard(30, 27, 31, 28, sides=["-x"])     # the causeway's sides (its -x at y 26 is the brass steps')
p.guard(31, 26, 32, 28, sides=["+x"])
flag(31, 28, "flag 0: the glass lane, before the beam")
flag(29, 35, "flag 3: the drawbridge's foot")

# 2. THE GREAT SCALES: a 2 x 4 weight see-saw; its near (plus) end rests DOWN on the hub -----------------------
p.seesaw(30, 22, 32, 26, "y", ZP, rest="+")
# the BRASS STEPS: two half-unit steps (a staircase: half a unit is a climb) up to a landing beside the beam's
# raised near arm; a ball rolled +x onto it lays the Scales back to rest (ALCH.md 3: the pen-in's 3/4 steps wanted
# a Hop on the move, and no ball's Hop from rest climbs 3/4)
p.floor("W", 29, 26, 30, 27, ZH + 0.5, "the brass steps")
p.floor("W", 29, 24, 30, 26, ZH + 1.0)
p.guard(29, 24, 30, 25, sides=["-y"])
p.guard(29, 25, 30, 27, sides=["-x"])     # (the standard stands beside the landing: its -x is a wall)
# the STANDARD: the brass column the beam hangs from, behind the pivot (it hides nothing: all void up-screen)
p.wall(28, 23, 29, 25, ZP + 5, col=BRASS, note="the Scales' standard", thick=6)

# 3. THE FURNACE (the LOW ledge: steel): coals, the lodestone, the PLUS plate, the flue ------------------------
p.floor("F", 31, 19, 35, 22, ZH, "the LOW ledge, 4 x 3: where the tipped beam lies down")
p.floor("F", 35, 20, 39, 22, ZH, "the COALS: 4 x 2 of spikes")
p.spikes(35, 20, 39, 22)
p.floor("F", 39, 20, 43, 23, ZT, "the hearth, 4 x 3 (G3: a row less on the picture's right, ALCH.md 2)")
p.guard(39, 20, 43, 23, sides=["-y", "+x"])
p.guard(31, 19, 35, 20, sides=["-y"])
if TOWERS:
    p.wall(36, 17, 38, 19, ZH + 6, col=STONE, note="the chimney, behind the coals", thick=9)
flag(40, 21, "flag 1: the hearth, before the lodestone")
p.ramp("F", "y", 41, 23, 43, 25, ZT, ZF, "down to the walk: a unit in 2 tiles")
p.floor("F", 41, 25, 43, 35, ZF, "the LODESTONE WALK, 2 x 10")
p.guard(41, 23, 43, 29, sides=["+x", "-x"])
p.guard(41, 31, 43, 35, sides=["+x", "+y"])
p.guard(41, 29, 42, 33, sides=["-x"])
p.boost(41, 25, "+y")               # the bellows
p.boost(42, 25, "+y")
MAG = 24
p.magnet(45, 29, "-x", rng=4, strength=MAG)
p.magnet(45, 30, "-x", rng=4, strength=MAG)
p.plate(42, 32, "plus")
p.tube("keep", (41, 33), (34, 34), vias=[(34, 33)], extra="out -x")   # the FLUE, back to the hub: its last leg runs
# +y down the hub's east wall, so its mouth at (34, 34) has the pipe BEHIND it (ALCH.md 10: straight in along -x the
# body hid the ball coming out, 40% seen against 50%)

# 4. THE VAULT (rubber): the drawbridge, the retorts, the GAP onto a ledge, the wheel, the ring gate, the Stone: exit 0
# (ALCH.md 3: the pen-in's two-tile gap across the hall was nobody's from a standing start.  Now the gap is one tile
# straight on down the hall onto a LEDGE 0.75 up: rubber's Hop off the run down the hall; glass's lower Hop only from
# a standstill at the hall's end, and steel's never.  Steel rides the retorts' spikes; the ledge stops it)
p.floor("V", 29, 36, 30, 39, ZH, "the DRAWBRIDGE's cells, 1 x 3")
p.bridge(29, 36, 30, 39, ch="plus")
# the hall laid +x off the landing (the old one transposed about the landing): the run in comes LEFT (the flue,
# the drawbridge), so a flight down the hall goes RIGHT, back across the camera's band (G3)
p.floor("V", 28, 39, 31, 42, ZH, "the vault's landing")
HX = 37                             # the hall's end (the gap is the tile at HX): 6 x 2 (G3: the gap's Hop
#                                     inside the camera's band, ALCH.md 2)
p.floor("V", 31, 40, HX, 42, ZV, "the hall of RETORTS, %d x 2, on from the landing" % (HX - 31))
RX = HX - 5                     # the first retort's column
for i, x in enumerate((RX, RX + 1, RX + 2)):
    p.popspikes([(x, 40), (x, 41)], 128, 64, seed=(PSEED + PWAVE * i) % 128, step=1)
for x in (RX, RX + 2):          # the retorts: brass vessels on the hall's -y side (void up-screen)
    p.wall(x, 39, x + 1, 40, ZH + 1.5, col=BRASS, note="a retort", thick=4)
LX = HX + 1                     # the ledge, across the one-tile gap
p.floor("V", LX, 40, LX + 2, 42, ZL, "across the gap: the LEDGE")
p.floor("V", LX, 42, LX + 2, 44, ZA, "the WHEEL's cells")
p.turntable(LX, 42, 2, "../oo turn ccw")      # counter-clockwise: the pen-in's wheel, mirrored with the hall (ALCH.md 11)
p.floor("V", LX + 1, 44, LX + 2, 46, ZA, "the gate's neck")
p.gate(LX + 1, 45, "ring", "y")
p.floor("V", LX - 1, 46, LX + 3, 49, ZA, "the STONE's dais")
p.guard(LX - 1, 46, LX + 3, 49, sides=["-x", "+y", "+x"])
p.guard(LX + 1, 40, LX + 2, 42, sides=["+x"])
p.goal(LX, 47, LX + 2, 49, ZA)
STONE_CLOCK = (LX + 2, 48)
GAP = (HX + 1.5, 41)
VROUTE = [(29.5, 39), (29.5, 40.8), (32, 41), (HX - 0.5, 41), GAP, (LX + 0.6, 41.5), (LX + 0.6, 43),
          (LX + 1.5, 43.5), (LX + 1.5, 45.5), (LX + 1, 48)]
NOOC_V = {(HX, 40), (HX, 41), (LX, 44)}
p.exit("EXIT 0: the Philosopher's Stone")

# 5. THE CELLAR ("lead into gold"): 2 units under the gap in the rail, on sand; exit 1 -------------------------
p.floor("C", 43, 28, 45, 34, ZC, "the CELLAR, 2 x 6, sand")
p.floor("C", 45, 29, 46, 31, ZC + 0.75, "the lodestones' posts")
p.surface("sand", 43, 31, 45, 32, (235, 215, 140))   # sand past the magnets' rows only: on sand in their
#                                     field a steel ball is held at the posts for good (ALCH.md 3)
p.goal(43, 32, 45, 34, ZC, exit=1, hidden=True)
p.exit("EXIT 1: lead into gold", hidden=True)

# 6. THE OBSERVATORY (the HIGH ledge: glass): the lens floor, the updraft, the gallery and the RING key --------
p.floor("O", 29, 21, 31, 22, ZHI, "the HIGH ledge: the observatory's sill")
p.guard(30, 21, 31, 22, sides=["+x"])
K = 2                               # the lens, the updraft and the gallery 2 tiles nearer the sill (G3)
p.floor("O", 26 + K, 17, 31, 21, ZHI, "the observatory's floor, %d x 4" % (5 - K))
p.guard(26 + K, 17, 31, 18, sides=["-y"])
p.guard(30, 17, 31, 21, sides=["+x"])
flag(27 + K, 19, "flag 2: the lens's mouth")
p.floor("O", 23 + K, 18, 26 + K, 20, ZHI, "the LENS: 3 x 2 of membrane")
p.membrane(23 + K, 18, 26 + K, 20)
p.floor("O", 21 + K, 18, 23 + K, 21, ZHI, "the updraft's grate")
p.blower(22 + K, 20, "up", (21 + K, 18, 22 + K, 19), 16, top=5, lift=True, flag=True)
# the gallery on the grate's -y side: the ball comes in LEFT along the lens and the updraft carries it RIGHT (-y)
# onto the gallery, back across the camera's band (G3)
p.floor("O", 17 + K, 12, 23 + K, 18, ZG, "the dome's GALLERY, 6 x 6")
p.cut(17 + K, 12, "up")
p.guard(17 + K, 12, 23 + K, 13, sides=["-y"])
p.guard(17 + K, 13, 18 + K, 18, sides=["-x"])
p.guard(22 + K, 13, 23 + K, 18, sides=["+x"])
p.key(19 + K, 14, "ring")
if TOWERS:
    p.wall(15 + K, 11, 17 + K, 13, ZG + 4, col=STONE, note="the dome's tower", thick=8)
# the gallery's ARM down its -x side to the spyglass, out to the grate's -x edge: its face stops a ball that runs
# on -x over the grate, so the ball is still in the updraft when it lets go (ALCH.md 3: with void there, glass
# had to let go of -x inside 0.1 s)
p.floor("O", 17 + K, 18, 21 + K, 21, ZG, "the gallery's arm down to the spyglass")
p.guard(17 + K, 18, 18 + K, 21, sides=["-x"])
p.guard(19 + K, 20, 21 + K, 21, sides=["+y"])   # (the spyglass takes x 19 - 20)
# the SPYGLASS: a half-pipe from the gallery's arm down to the circle's west door, 4 units in 10 tiles, then level
p.chute(2, "round", 8, [(18 + K, 21, ZG), (18 + K, 31, ZH), (26, 31, ZH)])   # (it ends at the door: run into
#                                     the circle it hid the ball 0.66 s behind its own lip, ALCH.md 10)
GALLERY_CLOCK = (17 + K, 16)
OBS_ROUTE = [(22 + K, 16.5, ZG), (19.5 + K, 14.5), (18 + K, 17), (18 + K, 20), (18.5 + K, 30), (19 + K, 31.5)]

# the clocks: the clock study's pick (alch/CLOCKS.md) is a little BALANCE whose lead pan sinks as time runs out,
# the gold pan heaped and down in the cellar - tools/bbcourse.py's `bal0` - `bal3`.  Named here when the tool knows
# them; with a tool that has not got them, the tool's default crystal (CLOCKS.md, "Tool support")
CLOCK_FRAMES = ("bal0", "bal1", "bal3", "bal2")     # the circle, the gallery, the cellar, the Stone


def _frames():
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
p.clock(28, 29, ZH, "circle", frame=_FR[0])         # on the circle's north-west corner: in the start's window,
#                                     out of the cellar's and the Stone's (G9, G10); at (29, 32) its post hid the ball
#                                     coming in from the spyglass for 0.6 s (ALCH.md 10)
p.clock(GALLERY_CLOCK[0], GALLERY_CLOCK[1], ZG, "gallery", frame=_FR[1])
p.clock(46, 27, ZC, "cellar", own_tile=True, frame=_FR[2])   # the secret finish's own, in its window (SPEC.md 142.22.6)
p.clock(STONE_CLOCK[0], STONE_CLOCK[1], ZA, "stone", frame=_FR[3])

# THE ROUTE (the demo): glass first (the beam at rest), then steel (it tips it), then rubber
UP = (22 + K, 19)                       # the updraft's flight
p.route = [(34.5, 29.5), (30.5, 29.5), (30.5, 27), (30.5, 22), (30.5, 21.5), (29, 19.5), (26 + K, 19), (23 + K, 19), UP] + OBS_ROUTE + [(27, 31.5), (29.5, 31.5), (31.5, 31.5),
           (31.5, 27), (31.5, 22), (31.8, 20.6), (35, 21), (39, 21), (41.5, 21.5), (41.6, 23), (41.5, 29), (41.5, 31),
           (42.5, 32.5), (41.5, 33.5), (34.5, 34.5), (31, 34.5), (29.5, 34.5), (29.5, 35.6)] + VROUTE
p.arcs |= {("main", p.route.index(UP)), ("main", p.route.index(GAP))}
p.branches["GOLD"] = [(41.6, 26.5), (42.5, 29.5), (43.6, 29.6), (43.8, 31.5), (44, 33)]
p.arcs |= {("GOLD", 2)}


ZONE_OUT = int(os.environ.get("ALCH_ZONE", "0"))
# the fall zone kept, section by section (ALCH.md section 10): H the circle, W the brass steps, F the furnace and its
# walk, V the vault, C the cellar, O the observatory.  Where a fall is part of play (the walk's gap the lodestone
# drags steel through, the vault's gap) the void keeps its masks; elsewhere a fall is a player rolling off a floor
# and its void carries none (the owner cleans occluders by hand in the course builder)
ZONES = {s: ZONE_OUT for s in "HWFVCO!"}
ZONES.update({k: int(v) for k, v in (t.split("=") for t in os.environ.get("ALCH_ZONES", "").split(",") if t)})
NOOC_IDLE = {(14, 17), (15, 22), (17, 13), (18, 13), (21, 15), (22, 15), (24, 35), (25, 35), (25, 36), (25, 47),
             (25, 48), (26, 25), (31, 52), (33, 25), (34, 26), (36, 22), (38, 16), (38, 34), (38, 45), (38, 46),
             (39, 16), (44, 25), (45, 26), (26, 14), (34, 36), (40, 43)}   # the cells the compiler names idle for a statement (c.nooc_idle)
NOOC_PLAY = NOOC_V   # void cells the compiler finds the ball IN during play (the gap, the wheel): keep
                                    # their masks


def reach_cells(p):
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture) - a `noocclude` cell outside
    it does nothing, and the tool says so (SPEC.md 142.53.1).  candy/sketch.py's"""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import bbcourse as B
    B.PIC_NOPLAN = True
    held, p.head = (p.head, p.route, p.branches), p.make_head()
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "alch.bbc")
        p.bbc(f, force=True)
        c = B.compile_course(open(f).read(), fname=f, occluders=False)
    p.head, p.route, p.branches = held
    return {(rc.wx, rc.wy) for rc in c.reach}


def noocclude(p, keep=()):
    """SPEC.md 142.53, candy/sketch.py's (after LODE's): `noocclude` on the void within 3 cells of the course that NO
    FALL REACHES - the band the tool cuts occluders for, less the fall zone of every open edge (ZONES[section] cells
    out, as many to each side as it is out, at most 2), and only where the reach holds the cell and something stands
    in front of it.  `keep`: cells a ball is in the air over, whatever the edges say"""
    floors = set(p.cells)
    goals = {(x, y) for x0, y0, x1, y1, _z, _e, _h in p.goals for x in range(x0, x1) for y in range(y0, y1)}
    stand = floors - goals
    railed = p.rail_edges()
    zone = set(keep)
    for (x, y) in stand:
        for side, (a, b) in DIRV.items():
            n = (x + a, y + b)
            if n in floors or n in p.walls or ((x, y), side) in railed:
                continue
            for i in range(0, ZONES.get(p.sec.get((x, y)), ZONE_OUT)):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    band -= floors | set(p.walls)
    solid = floors | set(p.walls)
    front = {(x, y) for (x, y) in band if any((x + i, y + j) in solid for i in range(4) for j in range(4) if i or j)}
    cells = (band - zone) & reach_cells(p) & front
    cells -= NOOC_IDLE
    cells -= NOOC_PLAY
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
    p.comment("the cells no ball is in (ALCH.md section 10): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


KEEP_AIR = set()                    # the cells a ball flies over (none: the updraft and the gap are over floors/edges)
if "--bbc" in sys.argv:             # (the pictures need no statement: and the reach is a compile)
    noocclude(p, keep=KEEP_AIR)

if ART:
    p.comment("ART (docs/plans/bonanza-courses/alch/art.py draws the files and places them: ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)


def main():
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "alch.bbc")
        if os.path.exists(out) and "--force" not in sys.argv:
            sys.exit("sketch.py: %s exists; --force to re-emit it" % out)
        p.head = p.make_head()
        held = p.route, p.branches
        p.route = [(q[0], q[1]) for q in p.route]
        p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
        try:
            p.bbc(out, force=True)
        finally:
            p.route, p.branches = held
        lo, hi = p.extent()
        print("%s: wx - wy %d .. %d (%d tiles across)" % (out, lo, hi, hi - lo))
        return
    o = sys.argv[1] if len(sys.argv) > 1 else HERE
    p.head = p.make_head()
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    p.iso(os.path.join(o, "iso.png"))
    p.plan(os.path.join(o, "plan.png"))


if __name__ == "__main__":
    main()
