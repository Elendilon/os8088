#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION (RAIL): the sketch (../RAIL.md is the design sheet).  Host-only; nothing in `make` runs it
and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/rail.bbc)

A model railway, MEDIUM, rubber and steel, two equal exits.  The track is an oval of embankment laid like a train
set, and the ball is the train.  It leaves the STATION, crosses the LEVEL CROSSING (two drawbridges out of step),
dives through the TUNNEL, takes the LOOP past the SIGNAL BOX to throw the lever that lowers the points, becomes
the locomotive (steel) for the EXPRESS and its SPIKED TRACK, and, rubber again, is flung up the INCLINE into the middle of the oval - where the ROUNDHOUSE's
turntable deals it onto one of two lines: the MOUNTAIN line (exit 0, over the tunnel's roof and up a rocky spur)
or the COAST line (exit 1, the sea wall the waves come over, a viaduct and the pier).  REFINED from the prototype
(protos/rail.png): every number here is the course as it passes the course guide (RAIL.md 10 - 13).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from penkit import DIRV                    # noqa: E402
from protokit import Proto                 # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
try:                                       # the art step's file (rail/art.py), when there
    sys.path.insert(0, HERE)
    import art as ART                      # noqa: E402
except ImportError:
    ART = None

MARGIN, ORIGIN, WIDTH = 7, None, None      # tiles of void each side (protokit's); the camera's lattice (RAIL.md 2)
MEDALS = (60, 75)
HEAD = """
# ROUNDHOUSE JUNCTION (RAIL; docs/plans/bonanza-courses/RAIL.md): a model railway.  Round the oval from the
# station - the level crossing, the tunnel, the signal box's points, the steel express up the incline - to the
# ROUNDHOUSE, whose turntable deals the ball onto the MOUNTAIN line (exit 0, the summit halt) or the COAST line
# (exit 1, the pier).  REFINED to the course guide.  Written by docs/plans/bonanza-courses/rail/sketch.py --bbc
# --force; in no build (no BZ_COURSES entry, no pathway pad).
course JUNC "Roundhouse Junction"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses %s
palette 2 ground 1
music roundhouse          # its own song (RAIL.md section 16, rail/SONG.md)
medals %d %d
limit 99
target 90
"""

OX, OY = 0, 3                        # the design's cells are laid from here (the engine wants tiles 3 .. 252)
WAIST = 4                            # rows taken out of the oval's sides at refine (RAIL.md 11): the design's rows
                                     # 18 and on move up by 4, onto the old 14 - 17, so the sides are 4 tiles shorter


def Y(y):
    """a design row -> the course's: rows to 14 as drawn, from 18 on WAIST less (nothing is drawn on 15 - 17)"""
    assert not 14 < y < 18, y
    return (y if y <= 14 else y - WAIST) + OY



class Rail(Proto):
    """the design below is written in its own cells; every method shifts them by (OX, OY)"""

    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8)
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)

    def floor(self, sec, x0, y0, x1, y1, z, note=""):
        Proto.floor(self, sec, x0 + OX, Y(y0), x1 + OX, Y(y1), z, note)

    def ramp(self, sec, axis, x0, y0, x1, y1, z0, z1, note=""):
        Proto.ramp(self, sec, axis, x0 + OX, Y(y0), x1 + OX, Y(y1), z0, z1, note)

    def wall(self, x0, y0, x1, y1, z, **k):
        Proto.wall(self, x0 + OX, Y(y0), x1 + OX, Y(y1), z, **k)

    def float(self, x0, y0, x1, y1, thick=None):
        Proto.float(self, x0 + OX, Y(y0), x1 + OX, Y(y1), thick)

    def guard(self, x0, y0, x1, y1, sides=None, height=None):
        Proto.guard(self, x0 + OX, Y(y0), x1 + OX, Y(y1), sides, height)

    def cut(self, x, y, side):
        Proto.cut(self, x + OX, Y(y), side)

    def half(self, sec, side, x, y, z):
        Proto.half(self, sec, side, x + OX, Y(y), z)

    def surface(self, name, x0, y0, x1, y1, rgb):
        Proto.surface(self, name, x0 + OX, Y(y0), x1 + OX, Y(y1), rgb)

    def flag(self, x, y, **k):
        Proto.flag(self, x + OX, Y(y), **k)

    def clock(self, x, y, z, name, **k):
        Proto.clock(self, x + OX, Y(y), z, name, **k)

    def goal(self, x0, y0, x1, y1, z, **k):
        Proto.goal(self, x0 + OX, Y(y0), x1 + OX, Y(y1), z, **k)

    def bridge(self, x0, y0, x1, y1, **k):
        Proto.bridge(self, x0 + OX, Y(y0), x1 + OX, Y(y1), **k)

    def tube(self, kind, a, b, vias=(), extra=""):
        sh = lambda q: (q[0] + OX, Y(q[1]))
        Proto.tube(self, kind, sh(a), sh(b), [sh(v) for v in vias], extra)

    def plate(self, x, y, ch):
        Proto.plate(self, x + OX, Y(y), ch)

    def pad(self, ball, x, y):
        Proto.pad(self, ball, x + OX, Y(y))

    def boost(self, x, y, face, **k):
        Proto.boost(self, x + OX, Y(y), face, **k)

    def turntable(self, x, y, size, fill, **k):
        Proto.turntable(self, x + OX, Y(y), size, fill, **k)

    def life(self, x, y, once=True):
        Proto.life(self, x + OX, Y(y), once)

    def bumper(self, x, y):
        Proto.bumper(self, x + OX, Y(y))

    def spring(self, x, y, v):
        Proto.spring(self, x + OX, Y(y), v)

    def spikes(self, x0, y0, x1, y1):
        Proto.spikes(self, x0 + OX, Y(y0), x1 + OX, Y(y1))

    def pickup(self, kind, x, y, extra=""):
        Proto.pickup(self, kind, x + OX, Y(y), extra)

    def archway(self, x, y, along, under=None):
        Proto.archway(self, x + OX, Y(y), along, under)

    def popspikes(self, cells, period, on, seed=0, step=1):
        Proto.popspikes(self, [(x + OX, Y(y)) for x, y in cells], period, on, seed, step)

    def beat(self, wx, wy, title, text, z=None):
        Proto.beat(self, wx + OX, Y(wy), title, text, z)

    def shift_marks(self):
        """the start, the route and the branches, written in the design's cells"""
        sh = lambda q: (q[0] + OX, Y(q[1])) + tuple(q[2:])
        self.start = sh(self.start)
        self.route = [sh(q) for q in self.route]
        self.branches = {n: [sh(q) for q in r] for n, r in self.branches.items()}


p = Rail("RAIL", "Roundhouse Junction", "MEDIUM",
          "A train set: round the oval to the roundhouse, whose turning bridge deals the ball onto the Mountain line or the Coast line.",
          ["rubber", "steel"], palette="2 ground 1", medals=MEDALS)
BED, DECK, ROCK, BRICK, SEA = (150, 200, 150), (205, 150, 95), (160, 160, 175), (200, 120, 100), (120, 170, 220)
for s, c in (("T", BED), ("P", DECK), ("M", ROCK), ("R", BRICK), ("C", SEA)):
    p.col(s, c)
p.uses.add("archway")                # the tunnel's pipe is rolled OVER (`top`, SPEC.md 141.12.3.7)

CURB = (235, 235, 245)               # a half-unit kerb wall: the rail on a NEAR side (+x, +y), which a guard rail
                                     # would stand in front of the ball on (occluder records: RAIL.md 11, the size)
Z0, Z1, ZP, ZS = 2, 4, 8, 6.5        # the station's level; the back of the oval; the roundhouse; the sea wall

# 1. THE STATION: two tracks along the front, a platform and the station house behind them ------------------
p.floor("T", 12, 31, 18, 33, Z0, "the STATION's two tracks")
p.floor("P", 13, 30, 18, 31, Z0, "its platform")
p.wall(15, 29, 18, 30, Z0 + 3.5, col=BRICK, note="the station house")
p.wall(12, 33, 18, 34, Z0 + 0.5, col=CURB, note="the station's front KERB (a guard rail hid the tracks: RAIL.md 11)")
p.guard(17, 30, 18, 33, sides=["+x"])            # the buffer stop
p.guard(13, 30, 15, 31, sides=["-y"])            # the platform's back, beside the station house
p.start = (14, 31)                    # the platform's west end: the train leaves westward (the prototype's (16, 31) was 2 s more)
p.floor("T", 10, 30, 12, 32, Z0, "the west curve: a 45-degree corner, as every curve of the oval")
p.floor("T", 11, 32, 12, 33, Z0)
p.cut(10, 31, "left")
p.cut(11, 32, "left")
p.half("W", "left", 12, 30, Z0)      # the curve's inside ("W": the pen writes no `way` on a split cell)
p.guard(10, 30, 11, 31, sides=["-x"])

# 2. THE LEVEL CROSSING: single track to the flag, then two drawbridges out of step ------------------------
p.floor("T", 11, 28, 12, 30, Z0, "single track: the crossing's flag")
p.flag(11, 28, name="flag 0: the crossing")
p.floor("T", 10, 27, 12, 28, Z0)
p.floor("P", 10, 24, 12, 27, Z0, "the LEVEL CROSSING: two timed drawbridges, a lane each")
p.bridge(10, 24, 11, 27, period=256, on=144, seed=0, style="picket")
p.bridge(11, 24, 12, 27, period=256, on=144, seed=128, style="picket")
p.floor("T", 10, 22, 12, 24, Z0)
p.guard(10, 22, 12, 24, sides=["-x", "+x"])
p.guard(10, 27, 12, 28, sides=["-x", "+x"])
p.ramp("T", "y", 10, 18, 12, 22, Z1, Z0, "the bank: up to the back of the oval")
p.guard(10, 18, 12, 22, sides=["-x", "+x"])
p.floor("T", 10, 11, 12, 18, Z1, "the back straight, west")
p.floor("T", 11, 10, 12, 11, Z1)
p.cut(10, 11, "up")
p.cut(11, 10, "up")
p.half("W", "up", 12, 12, Z1)        # the curve's inside
p.guard(10, 12, 11, 18, sides=["-x"])

# 3. THE TUNNEL: a pipe through a twin-humped hill; the Mountain line crosses its roof in the notch ---------
p.floor("T", 12, 10, 16, 12, Z1, "the back straight, to the tunnel's mouth")
p.guard(12, 10, 15, 11, sides=["-y"])
p.wall(16, 10, 17, 11, 7, col=ROCK, note="the hill's back")
p.wall(17, 10, 19, 11, 9.5, col=ROCK)
p.wall(20, 10, 21, 11, 9.5, col=ROCK)
p.wall(21, 10, 22, 11, 7, col=ROCK)
p.floor("T", 22, 10, 29, 12, Z1, "out of the tunnel: the east straight")
p.tube("keep", (15, 11), (22, 11), vias=[(16, 11), (20, 11)], extra="out +x body 7 %g %g top" % (ZP, ZP))   # a KEEP: the train rolls out of the far portal (the prototype's DROP put it out 1 unit up, a flight that panned the Hercules 10 columns: G3); its last leg at ZP, not 7: at 7 the floating look draws a column the deep rule has no work on, and --selfcheck's exit-mouth item fails on its control
p.flag(23, 11, name="flag 1: the points")

# 4. THE SIGNAL BOX and the POINTS: a passing loop off the line, the lever (a plate) on it, the bridge it lowers.
# The main road runs straight on to the raised drawbridge; the loop leaves it by the turnout, passes the box over
# the lever and comes back down ONTO the bridge it has just lowered (the prototype's siding was a dead end the
# ball had to reverse out of: RAIL.md 11)
p.half("W", "down", 24, 9, Z1)       # the turnout: a diagonal lead off the line ("W": no `way` on a split cell)
p.half("W", "up", 25, 9, Z1)
p.floor("T", 25, 8, 31, 9, Z1, "the LOOP past the signal box")
p.floor("T", 29, 9, 31, 10, Z1, "...and back down onto the points")
p.wall(26, 7, 28, 8, Z1 + 3, col=BRICK, note="the signal box")
p.plate(28, 8, "ring")
p.guard(30, 8, 31, 10, sides=["+x"])
p.guard(25, 8, 26, 9, sides=["-y"])
p.guard(28, 8, 31, 9, sides=["-y"])
p.floor("P", 29, 10, 31, 12, Z1, "the POINTS: a drawbridge the ring plate lowers")
p.bridge(29, 10, 31, 12, ch="ring")
p.floor("T", 31, 10, 34, 12, Z1, "the east curve")
p.floor("T", 34, 11, 35, 12, Z1)
p.cut(33, 10, "right")
p.cut(34, 11, "right")
p.half("W", "right", 32, 12, Z1)     # the curve's inside
p.guard(31, 10, 33, 11, sides=["-y"])

# 5. THE EXPRESS: a steel pad, THE SPIKED TRACK (only the locomotive rolls over it), boost pads round the curve,
# a rubber pad and up THE INCLINE.  (The prototype made the incline the steel gate; steel does not climb it,
# rubber does from rest: MEASURED, RAIL.md 3.  Railway spikes are steel's: SPEC.md 141.38, steel never dies on a
# spike's tip)
p.floor("T", 33, 12, 35, 28, Z1, "the EXPRESS straight")
p.wall(35, 12, 36, 28, Z1 + 0.5, col=CURB, note="the express's outer KERB, half a unit: a guard rail here stood in "
       "front of the outer lane's pads and hid a third of each (RAIL.md 11)")
p.guard(33, 13, 34, 25, sides=["-x"])
p.half("W", "down", 32, 25, Z1)      # the curve's inside
p.pad("steel", 33, 13)
p.pad("steel", 34, 13)
# (no boost pad right after the steel pads: a ball braked there and let go was thrown back down the express by it,
# and the camera reversed - the dither map, cam_dither on the Hercules at every tap: RAIL.md 11)
p.spikes(33, 19, 35, 23)             # the SPIKED TRACK: 4 rows, the whole width (the course's rows 15 - 18)
for y in (23, 24):
    p.boost(33, y, "+y")
    p.boost(34, y, "+y")
for x, y in ((33, 26), (34, 26), (33, 27), (34, 27)):
    p.boost(x, y, "-x", strength=40)
p.floor("T", 28, 26, 33, 28, Z1, "the run-up")
p.pad("rubber", 32, 26)              # the train is a rubber ball again before the incline
p.pad("rubber", 32, 27)
for x in (31, 30, 29, 28):
    p.boost(x, 26, "-x", strength=32)
    p.boost(x, 27, "-x", strength=32)
p.guard(28, 26, 32, 27, sides=["-y"])
p.wall(28, 28, 36, 29, Z1 + 0.5, col=CURB, note="the run-up's outer kerb, round the corner (as the express's)")
p.ramp("R", "x", 24, 26, 28, 28, ZP, Z1, "THE INCLINE: 1 a tile, four tiles")
p.guard(24, 26, 28, 28, sides=["-y"])          # the near (+y) side open: its rail cost 38 records

# 6. THE ROUNDHOUSE: a landing, the flag, the 3 x 3 turning bridge and its three stubs ----------------------
p.floor("R", 22, 25, 24, 28, ZP, "the landing")
p.guard(22, 26, 23, 28, sides=["-x"])
p.guard(22, 27, 24, 28, sides=["+y"])
p.guard(22, 25, 24, 26, sides=["-y"])
p.guard(23, 25, 24, 26, sides=["+x"])
p.floor("R", 21, 25, 22, 26, ZP, "the roundhouse road")
p.flag(21, 25, name="flag 2: the roundhouse")
p.floor("R", 18, 24, 21, 27, ZP, "the TURNTABLE's nine cells")
p.turntable(18, 24, 3, "oo./.o./.oo")
p.floor("R", 15, 25, 18, 26, ZP, "the engine shed's road")
p.archway(17, 25, "x")               # the ENGINE SHED's door
p.wall(17, 23, 19, 24, ZP + 3, col=BRICK, note="the ROUNDHOUSE: brick sheds behind the table's far corner")
p.wall(16, 24, 18, 25, ZP + 3, col=BRICK)
p.life(15, 25)

# 7. THE MOUNTAIN LINE (exit 0): a girder bridge to the tunnel's roof, then the rack climb ------------------
p.floor("P", 19, 12, 20, 24, ZP, "the Mountain line's girder bridge")
p.float(19, 12, 20, 24, thick=1)
p.guard(19, 12, 20, 24, sides=["-x"])          # one rail, on the far side: the near one cost 68 records
p.floor("M", 19, 10, 20, 11, ZP, "over the tunnel: the notch")
p.flag(19, 10, name="flag 3: the mountain's foot")
p.floor("M", 19, 9, 21, 10, ZP, "the foot")
# the climb is a SWITCHBACK of rack pitches and no Hop (the prototype's 3/4 steps and its cleft were Hops across
# the screen: G3 refused the route demo for the cleft's, 13 columns of pan - RAIL.md 11): up the screen to ledge A,
# then back along the cliff on the LEDGE ROAD, one tile wide and open on the drop, to the summit halt
p.ramp("M", "y", 19, 6, 21, 9, ZP + 1.5, ZP, "the rack, first pitch: 1/2 a tile")
p.guard(20, 6, 21, 10, sides=["+x"])
p.floor("M", 19, 4, 21, 6, ZP + 1.5, "ledge A: the switchback's turn")
p.guard(20, 4, 21, 6, sides=["+x"])
p.guard(19, 4, 21, 5, sides=["-y"])
p.ramp("M", "x", 16, 5, 19, 6, ZP + 3, ZP + 1.5, "the LEDGE ROAD, second pitch: one wide, open on the drop")
p.wall(16, 4, 19, 5, ZP + 4.5, col=ROCK, note="the cliff behind the ledge road")
p.floor("M", 11, 4, 16, 6, ZP + 3, "the SUMMIT HALT")
p.guard(11, 5, 16, 6, sides=["+y"])
p.guard(11, 4, 12, 6, sides=["-x"])
p.guard(11, 4, 16, 5, sides=["-y"])
p.goal(11, 4, 13, 6, ZP + 3, exit=0)
p.exit("EXIT 0: the summit halt")
# (the PEAKS that stood behind the summit, twelve rock walls up to Z 18, were taken out at refine: they set the
# picture's top 3 block rows higher and cost 1,478 bytes of the binding 8-byte form - RAIL.md 11; the art can paint them back)
p.wall(19, 1, 21, 3, ZP + 4, col=ROCK, note="the east crag")
p.wall(20, 0, 21, 1, ZP + 5.5, col=ROCK)

# 8. THE COAST LINE (exit 1): down to the sea wall, the waves, the viaduct, the pier ------------------------
p.floor("C", 19, 27, 20, 28, ZP, "the Coast line's road")
p.flag(19, 27, name="flag 4: the coast")
p.ramp("C", "y", 19, 28, 20, 31, ZP, ZS, "down to the sea wall")
p.guard(19, 27, 20, 31, sides=["-x"])          # the near (+x) side open: its rail cost 35 occluder records
p.floor("C", 19, 31, 32, 33, ZS, "the SEA WALL")
p.wall(19, 33, 32, 34, ZS + 0.5, col=CURB, note="the sea wall's front KERB")
p.guard(19, 31, 20, 33, sides=["-x"])
WAVE = 27                            # steps between one row rising and the next: the wave runs ALONG the wall at about a
for i, x in enumerate((21, 23, 25, 27, 29)):       # rolling ball's pace (2 tiles in 27 steps), so a ball that follows
    p.popspikes([(x, 31), (x, 32)], 128, 48, seed=(-WAVE * i) % 128, step=0)   # a wave down the wall meets every
    # row down (the prototype's seeds ran the wave AT the ball, and the search Hopped a risen row: G3, RAIL.md 3)
p.floor("P", 32, 32, 37, 33, ZS, "the VIADUCT, one tile wide")
p.float(32, 32, 37, 33, thick=1)
p.flag(32, 32, name="flag 5: the viaduct")
p.floor("P", 37, 30, 40, 33, ZS, "the PIER")
p.goal(38, 31, 40, 33, ZS, exit=1)    # straight on off the viaduct (a turn onto it took the search to a Hop: G3)
p.exit("EXIT 1: the pier")
p.guard(37, 32, 40, 33, sides=["+y"])
p.guard(39, 30, 40, 33, sides=["+x"])
p.guard(37, 30, 38, 32, sides=["-x"])   # the pier's back rails: a ball off the viaduct at speed turns on the pier
p.guard(37, 30, 39, 31, sides=["-y"])   # (its open back edges took the search to a Hop onto it: G3, RAIL.md 11)
p.wall(39, 29, 40, 30, ZS + 4.5, col=(240, 240, 250), note="the lighthouse")



def noocclude(p, keep=()):
    """SPEC.md 141.53: `noocclude` on the cells NO BALL IS IN - the void within 3 cells of the course (the band the
    tool cuts occluders for) less the FALL ZONE of every open edge.  LODE's (lode/sketch.py), with RAIL's own walls:
    a wall (a house, a hill, a crag) is never stood on.  An OPEN edge is one of a floor a ball can stand on
    with no rail, the void across it; its fall zone is the cone a ball leaving it crosses before it is killed:
    ZONE_OUT cells out, as many to each side as it is out, at most 2.  `keep`: cells a ball is in the air over (the
    cannon's arc, the spring's), whatever the edges say"""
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
            for i in range(0, ZONE_OUT):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    band -= floors | set(p.walls)
    cells = band - zone - NOOC_IDLE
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
    p.comment("the cells no ball is in (RAIL.md section 10): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


ZONE_OUT = 4
# the cells the compile reports a `noocclude` does nothing at (SPEC.md 141.53.1's note), read off the compile
# (c.nooc_idle) and left out so no statement is stale
NOOC_IDLE = {(7, 17), (7, 18), (7, 19), (7, 20), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8), (8, 9), (9, 4), (10, 4), (14,
             33), (14, 34), (14, 35), (15, 19), (15, 33), (15, 34), (15, 35), (16, 1), (16, 2), (16, 3), (16, 4), (16,
             19), (16, 33), (16, 34), (16, 35), (17, 0), (17, 1), (17, 33), (17, 34), (17, 35), (18, 0), (18, 1), (18,
             2), (18, 3), (18, 4), (18, 5), (18, 33), (18, 34), (18, 35), (19, 0), (19, 1), (19, 2), (19, 3), (19,
             33), (19, 34), (19, 35), (20, 0), (20, 1), (20, 2), (20, 33), (20, 34), (20, 35), (21, 0), (21, 1), (21,
             2), (21, 3), (21, 4), (21, 5), (21, 33), (21, 34), (21, 35), (22, 0), (22, 1), (22, 2), (22, 3), (22, 4),
             (22, 5), (22, 6), (22, 7), (22, 33), (22, 34), (22, 35), (23, 0), (23, 1), (23, 2), (23, 3), (23, 4),
             (23, 5), (23, 6), (23, 7), (23, 33), (23, 34), (23, 35), (24, 7), (24, 33), (24, 34), (24, 35), (25, 7),
             (25, 21), (25, 33), (25, 34), (25, 35), (26, 7), (26, 21), (26, 22), (26, 33), (26, 34), (26, 35), (27,
             7), (27, 22), (27, 33), (27, 34), (27, 35), (28, 7), (28, 33), (28, 34), (28, 35), (29, 7), (29, 21),
             (29, 33), (29, 34), (29, 35), (30, 7), (30, 8), (31, 8), (32, 8), (33, 8), (36, 17), (36, 18), (36, 19),
             (36, 20), (36, 21), (36, 22), (37, 17), (37, 18), (37, 19), (37, 20), (37, 21), (37, 22), (37, 23), (38,
             17), (38, 18), (38, 19), (38, 20), (38, 21), (38, 22), (38, 23), (38, 24), (38, 25), (39, 25), (39, 32),
             (39, 33), (39, 34), (40, 25), (40, 26), (40, 27), (40, 31), (40, 32), (40, 33), (40, 34), (41, 25), (41,
             26), (41, 27), (41, 28), (41, 29), (41, 30), (41, 31), (41, 32), (41, 33), (41, 34), (42, 25), (42, 26),
             (42, 27), (42, 28), (42, 29), (42, 30), (42, 31), (42, 32), (42, 33), (42, 34)}
if os.environ.get("RAIL_NOIDLE"):          # (re-reading the idle cells: every statement written)
    NOOC_IDLE = set()
KEEP_AIR = set()
noocclude(p, keep=KEEP_AIR)

# the clocks: the PICK is a railway WATER TOWER whose gauge glass drains down the course (rail/CLOCKS.md; its frames
# are drawn, priced and checked in rail/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art
# step may not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support");
# until then the course ships the tool's crystal.  `--tank` forces the names (a file that compiles only once they
# are in).  No clock moved for the art.
CLOCK_FRAMES = ("tank0", "tank1", "tank2", "tank3")    # station, signal box, pier, summit: in the file's order


def _frames():
    if "--tank" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
_N = ("station: full", "signal box: two thirds", "pier: a third", "summit: a third") if _FR[0] else \
    ("station", "signal box", "pier", "summit")
p.clock(9, 32, Z0, _N[0], own_tile=True, frame=_FR[0])
p.clock(29, 7, Z1, _N[1], own_tile=True, frame=_FR[1])   # behind the loop, by the box (G12: three left 15.0 s with no
# clock in view; one inside the oval by the pads shared a CGA window with the pier's, one east of the express
# widened the picture 16 columns, and the prototype's at (25, 7) shared one with the summit's: G10 - RAIL.md 2)
p.clock(38, 30, ZS, _N[2], frame=_FR[2])
p.clock(13, 3, ZP + 3, _N[3], own_tile=True, frame=_FR[3])

if ART:                                    # the art step's pieces (rail/art.py draws the files and places them: ART.md)
    p.comment("ART (docs/plans/bonanza-courses/rail/art.py draws the files and places them: rail/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

p.route = [(14.5, 31.5), (11.6, 31.6), (11.5, 28.5), (11.5, 26), (10.5, 25), (10.5, 23.5),
           (11, 12.5), (11.6, 11.2), (13, 10.9), (15.5, 11.5), (23.5, 11.5),
           (24.3, 10.4), (25.1, 9.4), (25.6, 8.5), (29.5, 8.5), (30, 9.5), (30, 10.8),
           (32.5, 10.8), (33.8, 11.6), (33.9, 13.5), (33.9, 25.6), (33.3, 26.8), (22.5, 26.5),
           (22.5, 25.6), (21.5, 25.5), (20.5, 25.5), (19.5, 25.5), (19.5, 24.5), (19.5, 23.5),
           (19.5, 10.5), (20, 9), (20, 5), (18.5, 5.5), (15, 5.5), (12, 5)]

p.branches["COAST"] = [(19.5, 25.5), (19.5, 26.5), (19.5, 27.5), (19.5, 31), (20.2, 31.9), (31.5, 32), (32.5, 32.5),
                       (37.5, 32.5), (38.5, 32.5)]

p.beat(15, 31.5, "The station", "Away from the platform, under the station clock, and round the west curve.")
p.beat(11, 25.5, "The level crossing", "Two drawbridges, a lane each, out of step: one is always coming down as "
       "the other goes up. Pick the lane that is down, and change lanes if it starts to lift.")
p.beat(19.5, 11.5, "The tunnel", "Into the hole at the hill's foot and out of the other side: the pipe on the "
       "hill shows the way through, to the arch in its far face. Remember the girder bridge that lands on "
       "the hill's flat roof: that is the Mountain line, crossing over.", z=10)
p.beat(27, 8.5, "The signal box", "The line ahead is open: the points are up. Take the loop past the signal box, "
       "roll over the lever (the ring plate) and come back down onto the points: they are down, and stay down.")
p.beat(33.5, 13, "The express", "Steel pads: the ball is the locomotive. Boost pads run it down the east side and "
       "over the SPIKED TRACK, which only the heavy ball walks; rubber pops on it.")
p.beat(26, 26.8, "The incline", "Rubber pads at the corner make it the light ball again, and the boost pads behind "
       "them fling it up the incline: one unit a tile, too steep to climb from a standstill.")
p.beat(21.5, 25.5, "The roundhouse", "A turning bridge: every second it swings a quarter turn round its pivot. "
       "Roll on when it lines up, wait on the pivot, and leave when it points at the line you want: Mountain "
       "(up the screen), Coast (down it), or the engine shed and its heart.")
p.beat(18, 4, "The Mountain line", "Out along the girder bridge, over the tunnel's roof, up the rack to the first "
       "ledge, then along the ledge road - one tile wide, the drop on its open side - to the summit halt.")
p.beat(25, 32, "The Coast line", "Down to the sea wall. The waves (pop-up spikes) come over it in rows that "
       "ripple along with the ball: follow a wave, never lead one.")
p.beat(34.5, 32.5, "The viaduct and the pier", "One tile wide and no rail, out over the sea, and straight on to "
       "the pier's end under the lighthouse.")

p.shift_marks()



def main():
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "rail.bbc")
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
