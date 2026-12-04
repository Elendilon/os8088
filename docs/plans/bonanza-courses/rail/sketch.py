#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION (RAIL): the sketch (../RAIL.md is the design sheet).  Host-only; nothing in `make` runs it
and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/rail.bbc)

A model railway, MEDIUM, rubber and steel, two equal exits.  The track is an oval of embankment laid like a train
set, and the ball is the train.  It leaves the STATION, crosses the LEVEL CROSSING (two drawbridges out of step),
dives through the TUNNEL, takes the points onto the SIDING to throw the lever at the SIGNAL BOX, becomes the
locomotive (steel) for the EXPRESS and is flung up the INCLINE into the middle of the oval - where the ROUNDHOUSE's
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
course RAIL "Roundhouse Junction"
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


class Rail(Proto):
    """the design below is written in its own cells; every method shifts them by (OX, OY)"""

    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8)
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)

    def floor(self, sec, x0, y0, x1, y1, z, note=""):
        Proto.floor(self, sec, x0 + OX, y0 + OY, x1 + OX, y1 + OY, z, note)

    def ramp(self, sec, axis, x0, y0, x1, y1, z0, z1, note=""):
        Proto.ramp(self, sec, axis, x0 + OX, y0 + OY, x1 + OX, y1 + OY, z0, z1, note)

    def wall(self, x0, y0, x1, y1, z, **k):
        Proto.wall(self, x0 + OX, y0 + OY, x1 + OX, y1 + OY, z, **k)

    def float(self, x0, y0, x1, y1, thick=None):
        Proto.float(self, x0 + OX, y0 + OY, x1 + OX, y1 + OY, thick)

    def guard(self, x0, y0, x1, y1, sides=None, height=None):
        Proto.guard(self, x0 + OX, y0 + OY, x1 + OX, y1 + OY, sides, height)

    def cut(self, x, y, side):
        Proto.cut(self, x + OX, y + OY, side)

    def half(self, sec, side, x, y, z):
        Proto.half(self, sec, side, x + OX, y + OY, z)

    def surface(self, name, x0, y0, x1, y1, rgb):
        Proto.surface(self, name, x0 + OX, y0 + OY, x1 + OX, y1 + OY, rgb)

    def flag(self, x, y, **k):
        Proto.flag(self, x + OX, y + OY, **k)

    def clock(self, x, y, z, name, **k):
        Proto.clock(self, x + OX, y + OY, z, name, **k)

    def goal(self, x0, y0, x1, y1, z, **k):
        Proto.goal(self, x0 + OX, y0 + OY, x1 + OX, y1 + OY, z, **k)

    def bridge(self, x0, y0, x1, y1, **k):
        Proto.bridge(self, x0 + OX, y0 + OY, x1 + OX, y1 + OY, **k)

    def tube(self, kind, a, b, vias=(), extra=""):
        sh = lambda q: (q[0] + OX, q[1] + OY)
        Proto.tube(self, kind, sh(a), sh(b), [sh(v) for v in vias], extra)

    def plate(self, x, y, ch):
        Proto.plate(self, x + OX, y + OY, ch)

    def pad(self, ball, x, y):
        Proto.pad(self, ball, x + OX, y + OY)

    def boost(self, x, y, face, **k):
        Proto.boost(self, x + OX, y + OY, face, **k)

    def turntable(self, x, y, size, fill, **k):
        Proto.turntable(self, x + OX, y + OY, size, fill, **k)

    def life(self, x, y, once=True):
        Proto.life(self, x + OX, y + OY, once)

    def bumper(self, x, y):
        Proto.bumper(self, x + OX, y + OY)

    def spring(self, x, y, v):
        Proto.spring(self, x + OX, y + OY, v)

    def pickup(self, kind, x, y, extra=""):
        Proto.pickup(self, kind, x + OX, y + OY, extra)

    def archway(self, x, y, along, under=None):
        Proto.archway(self, x + OX, y + OY, along, under)

    def popspikes(self, cells, period, on, seed=0, step=1):
        Proto.popspikes(self, [(x + OX, y + OY) for x, y in cells], period, on, seed, step)

    def beat(self, wx, wy, title, text, z=None):
        Proto.beat(self, wx + OX, wy + OY, title, text, z)

    def shift_marks(self):
        """the start, the route and the branches, written in the design's cells"""
        sh = lambda q: (q[0] + OX, q[1] + OY) + tuple(q[2:])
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

Z0, Z1, ZP, ZS = 2, 4, 8, 6.5        # the station's level; the back of the oval; the roundhouse; the sea wall

# 1. THE STATION: two tracks along the front, a platform and the station house behind them ------------------
p.floor("T", 12, 31, 18, 33, Z0, "the STATION's two tracks")
p.floor("P", 13, 30, 18, 31, Z0, "its platform")
p.wall(15, 29, 18, 30, Z0 + 3.5, col=BRICK, note="the station house")
p.guard(12, 32, 18, 33, sides=["+y"])
p.guard(17, 30, 18, 33, sides=["+x"])            # the buffer stop
p.start = (16, 31)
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
p.tube("drop", (15, 11), (22, 11), vias=[(16, 11), (20, 11)], extra="out +x height 1 body 7 %g 7 top" % ZP)
p.flag(23, 11, name="flag 1: the points")

# 4. THE SIGNAL BOX and the POINTS: a siding off the line, the lever (a plate), the bridge it lowers --------
p.half("W", "down", 24, 9, Z1)       # the turnout: a diagonal lead off the line ("W": no `way` on a split cell)
p.half("W", "up", 25, 9, Z1)
p.floor("T", 25, 8, 30, 9, Z1, "the SIDING")
p.wall(26, 7, 28, 8, Z1 + 3, col=BRICK, note="the signal box")
p.plate(28, 8, "ring")
p.guard(25, 8, 30, 9, sides=["+x"])
p.floor("P", 29, 10, 31, 12, Z1, "the POINTS: a drawbridge the ring plate lowers")
p.bridge(29, 10, 31, 12, ch="ring")
p.floor("T", 31, 10, 34, 12, Z1, "the east curve")
p.floor("T", 34, 11, 35, 12, Z1)
p.cut(33, 10, "right")
p.cut(34, 11, "right")
p.half("W", "right", 32, 12, Z1)     # the curve's inside
p.guard(31, 10, 33, 11, sides=["-y"])

# 5. THE EXPRESS: a steel pad, boost pads down the east side and round the curve, up THE INCLINE ------------
p.floor("T", 33, 12, 35, 28, Z1, "the EXPRESS straight")
p.guard(34, 12, 35, 28, sides=["+x"])
p.guard(33, 13, 34, 25, sides=["-x"])
p.half("W", "down", 32, 25, Z1)      # the curve's inside
p.guard(33, 27, 35, 28, sides=["+y"])
p.pad("steel", 33, 13)
p.pad("steel", 34, 13)
for y in (15, 17, 19, 21, 23):
    p.boost(33, y, "+y")
    p.boost(34, y, "+y")
for x, y in ((33, 26), (34, 26), (33, 27), (34, 27)):
    p.boost(x, y, "-x", strength=40)
p.floor("T", 28, 26, 33, 28, Z1, "the run-up")
for x in (32, 31, 30, 29, 28):
    p.boost(x, 26, "-x", strength=32)
    p.boost(x, 27, "-x", strength=32)
p.guard(28, 26, 32, 27, sides=["-y"])
p.guard(28, 27, 33, 28, sides=["+y"])
p.ramp("R", "x", 24, 26, 28, 28, ZP, Z1, "THE INCLINE: 1 a tile, four tiles")
p.guard(24, 26, 28, 28, sides=["-y", "+y"])

# 6. THE ROUNDHOUSE: a landing, the flag, the 3 x 3 turning bridge and its three stubs ----------------------
p.floor("R", 22, 25, 24, 28, ZP, "the landing")
p.pad("rubber", 23, 26)
p.pad("rubber", 23, 27)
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
p.guard(19, 12, 20, 24, sides=["-x", "+x"])
p.floor("M", 19, 10, 20, 11, ZP, "over the tunnel: the notch")
p.flag(19, 10, name="flag 3: the mountain's foot")
p.floor("M", 19, 9, 21, 10, ZP, "the foot")
p.ramp("M", "y", 19, 7, 21, 9, ZP + 1, ZP, "the rack, first pitch: 1/2 a tile")
p.guard(20, 7, 21, 10, sides=["+x"])
p.floor("M", 19, 5, 21, 7, ZP + 1, "ledge A")
p.guard(20, 5, 21, 7, sides=["+x"])
p.floor("M", 19, 3, 21, 5, ZP + 1.75, "ledge B: a 3/4 step")
p.guard(20, 3, 21, 5, sides=["+x"])
p.floor("M", 16, 3, 18, 5, ZP + 1.75, "ledge C: across the cleft, a one-tile gap")
p.float(17, 3, 18, 5, thick=1)       # (a lip: the black notch under it says GAP, not step)
p.ramp("M", "x", 14, 3, 16, 5, ZP + 2.75, ZP + 1.75, "the rack, second pitch")
p.floor("M", 12, 3, 14, 5, ZP + 2.75, "ledge D")
p.floor("M", 12, 1, 14, 3, ZP + 3.5, "the SUMMIT HALT: a last 3/4 step")
p.goal(10, 1, 12, 3, ZP + 3.5, exit=0)
p.exit("EXIT 0: the summit halt")
for x, z in ((10, 13), (11, 14.5), (12, 13.5), (13, 15), (14, 16.5), (15, 18), (16, 17), (17, 15)):
    p.wall(x, 0, x + 1, 1, z, col=ROCK, note="the peaks" if x == 10 else "")
for x, z in ((14, 14), (15, 16), (16, 15), (17, 13)):
    p.wall(x, 1, x + 1, 3, z, col=ROCK)
p.wall(19, 1, 21, 3, ZP + 4, col=ROCK, note="the east crag")
p.wall(20, 0, 21, 1, ZP + 5.5, col=ROCK)

# 8. THE COAST LINE (exit 1): down to the sea wall, the waves, the viaduct, the pier ------------------------
p.floor("C", 19, 27, 20, 28, ZP, "the Coast line's road")
p.flag(19, 27, name="flag 4: the coast")
p.ramp("C", "y", 19, 28, 20, 31, ZP, ZS, "down to the sea wall")
p.guard(19, 27, 20, 31, sides=["-x", "+x"])
p.floor("C", 19, 31, 32, 33, ZS, "the SEA WALL")
p.guard(19, 32, 32, 33, sides=["+y"])
p.guard(19, 31, 20, 33, sides=["-x"])
for i, x in enumerate((21, 23, 25, 27, 29)):
    p.popspikes([(x, 31), (x, 32)], 128, 48, seed=(i * 40) % 128, step=0)
p.floor("P", 32, 32, 37, 33, ZS, "the VIADUCT, one tile wide")
p.float(32, 32, 37, 33, thick=1)
p.flag(32, 32, name="flag 5: the viaduct")
p.floor("P", 37, 30, 40, 33, ZS, "the PIER")
p.goal(38, 30, 40, 32, ZS, exit=1)
p.exit("EXIT 1: the pier")
p.guard(37, 32, 40, 33, sides=["+y"])
p.guard(39, 30, 40, 33, sides=["+x"])
p.wall(39, 29, 40, 30, ZS + 4.5, col=(240, 240, 250), note="the lighthouse")

# the clocks
p.clock(9, 32, Z0, "station", own_tile=True)
p.clock(29, 8, Z1, "signal box")
p.clock(39, 32, ZS, "pier")
p.clock(13, 1, ZP + 3.5, "summit")

p.route = [(16.5, 31.5), (11.6, 31.6), (11.5, 28.5), (11.5, 27.5), (11.5, 26), (10.5, 25), (10.5, 23.5),
           (11, 22), (11, 18), (11, 12.5), (11.6, 11.2), (13, 10.9), (15.5, 11.5), (22.5, 11.5), (23.5, 11.5),
           (24.3, 10.4), (25.1, 9.4), (25.6, 8.5), (28.5, 8.5), (25.9, 8.6), (25.3, 9.6), (26, 10.7),
           (32.5, 10.8), (33.8, 11.6), (33.9, 13.5), (33.9, 25.6), (33.3, 26.8), (28, 26.8), (24, 26.8),
           (23.2, 26.6), (22.5, 25.6), (21.5, 25.5), (20.5, 25.5), (19.5, 25.5), (19.5, 24.5), (19.5, 23.5),
           (19.5, 11.5), (19.5, 10.5), (19.9, 9.5), (20, 5.5), (20, 4.5), (19.6, 3.9), (17.5, 3.9), (16, 3.9),
           (13.5, 3.9), (12.8, 3.4), (12.6, 2.4), (11, 2)]
p.arcs |= {("main", 40), ("main", 42), ("main", 46)}
p.branches["COAST"] = [(19.5, 25.5), (19.5, 26.5), (19.5, 27.5), (19.5, 31), (20.2, 31.9), (31.5, 32), (32.5, 32.5),
                       (37.5, 32.5), (38.3, 31.6), (39, 31)]

p.beat(15, 31.5, "The station", "Away from the platform, under the station clock, and round the west curve.")
p.beat(11, 25.5, "The level crossing", "Two drawbridges, a lane each, out of step: one is always coming down as "
       "the other goes up. Pick the lane that is down, and change lanes if it starts to lift.")
p.beat(19.5, 11.5, "The tunnel", "Into the hole at the hill's foot and out of the other side: the pipe on the "
       "hill shows the way through, to the arch in its far face. Remember the girder bridge that lands on "
       "the hill's flat roof: that is the Mountain line, crossing over.", z=10)
p.beat(27, 8.5, "The signal box", "The line ahead is open: a drawbridge is up. Take the points onto the siding "
       "and roll over the lever (the ring plate): the bridge comes down, and stays down.")
p.beat(33.5, 18, "The express", "A steel pad: the ball is the locomotive. Boost pads run it down the east side "
       "and throw it round the curve; the rail on the outside of the bend catches it.")
p.beat(26, 26.8, "The incline", "One unit a tile, too steep to climb from a standstill: the boost pads' speed "
       "carries the heavy ball up it. Rubber again at the top, and the buffers stop it.")
p.beat(21.5, 25.5, "The roundhouse", "A turning bridge: every second it swings a quarter turn round its pivot. "
       "Roll on when it lines up, wait on the pivot, and leave when it points at the line you want: Mountain "
       "(up the screen), Coast (down it), or the engine shed and its heart.")
p.beat(18, 4, "The Mountain line", "Out along the girder bridge, over the tunnel's roof, and up the spur: a "
       "pitch of rack, a 3/4 step, a one-tile cleft to hop, a second pitch, a last step to the summit halt.")
p.beat(25, 32, "The Coast line", "Down to the sea wall. The waves (pop-up spikes) come over it in rows that "
       "ripple along: follow a wave, never lead one.")
p.beat(34.5, 32.5, "The viaduct and the pier", "One tile wide and no rail, out over the sea, then a turn on the stone pier "
       "under the lighthouse to the finish.")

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
