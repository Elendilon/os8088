#!/usr/bin/env python3
"""BROADSIDE BAY (BAY): the sketch (../BAY.md is the design sheet).  Host-only; nothing in `make` runs it and it
ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/bay.bbc)
    python3 sketch.py --bbc ... --keg           ...with the KEG clocks named even before the tool has them (it
                                                names them by itself once it does: CLOCKS.md)

Two ships, a harbour pool and a treasure island.  The pool between the ships is a FLOOR for rubber and a TRAPDOOR
for steel.  The start is on the Minnow's foredeck (an open front edge and a hatch); rubber is fired ship to ship by
the deck CANNON (or swims the pool), takes the captain's key on the galleon's poop, walks the PLANK in a gusting
crosswind and SPRINGS ashore: up the hill, across the ROPE BRIDGE of cracked planks, and X marks the spot (exit 0).
The secret: a steel pad, the cannonball rack on the quarterdeck by the key.  A cannonball rolls out through the
galleon's open bow, SINKS through the same pool the rubber ball floated on, leaves by the arches at its bed, rolls
the seabed over the urchins and finds the sunken chest in the wreck (exit 1, hidden).  REFINED from the prototype
(protos/bay.py, protos/bay.png): every number here is the course as it passes the course guide (BAY.md 10 - 13).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from penkit import DIRV                    # noqa: E402
from protokit import Proto                 # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
try:                                       # the art step's file (bay/art.py): its decals and clock frames, when there
    sys.path.insert(0, HERE)
    import art as ART                      # noqa: E402
except ImportError:
    ART = None

MARGIN, ORIGIN, WIDTH = 7, 560, 104     # tiles of void each side (protokit's); the camera's lattice (BAY.md section 2)
HEAD = """
# BROADSIDE BAY (BAY; docs/plans/bonanza-courses/BAY.md): two ships, a harbour pool and a treasure island.  The
# pool is a FLOOR for rubber and a TRAPDOOR for steel.  Rubber is fired ship to ship by the deck CANNON (or swims
# the pool), takes the captain's KEY, walks the PLANK in a gusting crosswind and SPRINGS ashore: up the hill,
# across the ROPE BRIDGE of cracked planks, X marks the spot (exit 0).  The secret: a steel pad by the key - a
# cannonball sinks through the pool, out by the arches at its bed, over the urchins to the sunken chest (exit 1,
# hidden).  REFINED to the course guide.  Written by docs/plans/bonanza-courses/bay/sketch.py --bbc --force; in no
# build (no BZ_COURSES entry, no pathway pad).
course BAY "Broadside Bay"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses %s
palette 2 ground 1
music broadside           # its own song (BAY.md section 16)
medals %d %d
limit 99
target 90
"""


class Bay(Proto):
    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8)
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)


MEDALS = (60, 78)
p = Bay("BAY", "Broadside Bay", "MEDIUM", "", ["rubber", "steel"])
WOOD, SAND, STONE, SAIL, SEAB, PALM = ((205, 150, 95), (235, 215, 140), (160, 160, 175), (240, 240, 250),
                                       (90, 110, 160), (120, 200, 120))
for s, c in (("Q", STONE), ("A", WOOD), ("B", WOOD), ("P", WOOD), ("I", SAND), ("S", SEAB), ("W", (150, 120, 100))):
    p.col(s, c)
p.scale = 1.0


def thick(x0, y0, x1, y1, t):
    """the cells float `t` units thick (t a number, or 'ground': faces to the ground)"""
    p.floats.append("float rect %3d %3d %3d %3d thick %s" % (x0, y0, x1, y1, t))


def pole(x, y, z, note, col=None):
    """a 1 x 1 wall whose faces run to the ground: a mast, a palm's trunk (under float_all a wall would hang)"""
    p.wall(x, y, x + 1, y + 1, z, col=col or SAIL, note=note)
    thick(x, y, x + 1, y + 1, "ground")


ZQ, ZD = 2, 4                       # the quay and the pool's top (the sea's level); the ships' decks
ZC, ZQD, ZPP = ZD + 0.75, ZD + 1.5, ZD + 2      # the galleon's starboard steps; her quarterdeck, her poop
ZK = ZD + 1                         # the Minnow's stern castle: a ramp up from her deck
ZS, ZL = ZQ - 3, ZQ - 2             # the seabed (the pool's bed); the ledge that seals the pool's front
ZB, ZH = ZD + 2, ZD + 4             # the island's beaches; its two hills
p.float_all(0, 0, 64, 64)           # everything is a slab over the night sea (the ground colour IS the sea)

# 1. (the pen-in's QUAY and the refine's pier and 1-wide gangplank are gone: the picture did not fit one part with
# them, BAY.md 11.)  THE START is on the Minnow's foredeck, the bow's open point behind it
p.start = (40, 35)

# 2. THE MINNOW: a sloop, her bow up the screen to the right, her stern castle (and the CANNON) to the left -----
MX1 = 42                            # her deck's east end; the bow's two halves beyond it
p.floor("A", 29, 33, MX1, 37, ZD, "the MINNOW's deck")
p.half("A", "left", MX1, 33, ZD)    # the bow: two diagonals to a point
p.floor("A", MX1, 34, MX1 + 1, 36, ZD)
p.half("A", "up", MX1, 36, ZD)
p.half("A", "left", MX1 + 1, 34, ZD)
p.half("A", "up", MX1 + 1, 35, ZD)
p.floor("A", 25, 33, 29, 37, ZK, "her stern CASTLE, a unit up: the cannon's deck")
p.ramp("A", "x", 29, 34, 31, 36, ZK, ZD, "the ladder up to it, 2 wide (the pen-in's 3/4 step wanted a Hop to 0.2 s)")
thick(25, 33, MX1 + 2, 37, 2)
p.guard(25, 33, MX1, 34, height=1.5, sides=["-y"])
# (no rail on her near side: the deck's front edge is OPEN - her hazard, with the hatch: BAY.md 11)
p.guard(25, 33, 26, 34, height=1.5, sides=["-x"])
p.guard(25, 36, 26, 37, height=1.5, sides=["-x"])
pole(35, 33, ZD + 6, "her mast, on the far rail")
p.wall(32, 32, 38, 33, ZD + 5, col=SAIL, note="her sail, hung outboard of the far rail", thick=3)
p.rooms.append("hole  rect  33  34  36  35          # the HATCH: her hold is open, three tiles along her middle")
for _c in ((33, 34), (34, 34), (35, 34)):
    p.cells.pop(_c, None)
for bx, by in ((36, 36), (32, 36), (31, 33)):
    p.bumper(bx, by)                # barrels on the deck, either side of the hatch
# the deck CANNON: from the stern castle over the pool to the galleon's foredeck (MEASURED: BAY.md section 3)
p.tube("launch", (27, 34), (25, 34), extra="speed -384 0 704")

# 3. THE HARBOUR POOL between the ships: rubber floats it, steel sinks ----------------------------------------
p.water(21, 33, 25, 37, ZQ, ZS, extra="ripple 22 35")
p.floor("Q", 21, 32, 25, 33, ZQ, "the pool's north rim: where a ball that swam climbs out")
p.floor("Q", 23, 31, 25, 32, ZQ)
p.ramp("P", "x", 21, 31, 23, 32, ZD, ZQ, "...and its steps up to the galleon")
thick(21, 31, 25, 33, 1)
p.guard(21, 31, 25, 32, height=1.5, sides=["-y"])
p.guard(24, 31, 25, 33, height=1.5, sides=["+x"])   # the rim's east end is open void (the castle starts at y 33)
p.floor("Q", 21, 37, 22, 38, ZL, "the ledge that seals the pool's front (and shows its glass)")
p.floor("Q", 24, 37, 25, 38, ZL)
thick(21, 37, 25, 38, 1)
p.arch(22, 36, "+y", guard=True)   # two arches side by side: the way out is 2 wide (a 1-wide arch under water jammed a
p.arch(23, 36, "+y", guard=True)   # diagonal, BAY.md 11)
p.guard(21, 36, 22, 37, height=1.5, sides=["+y"])
p.guard(24, 36, 25, 37, height=1.5, sides=["+y"])

# 4. THE GALLEON: a stepped stern, three masts, the key on her poop, the gate in her starboard rail ----------------
p.floor("B", 13, 31, 21, 37, ZD, "the GALLEON's deck")
p.floor("B", 10, 31, 13, 37, ZQD, "her quarterdeck")
p.floor("B", 8, 31, 10, 37, ZPP, "her poop: a half step more (rolled up: the pen-in's 3/4 wanted a Hop to the step)")
p.ramp("P", "x", 13, 34, 16, 36, ZQD, ZD, "the companionway, inboard of the port rail")
p.floor("B", 13, 31, 14, 33, ZC, "the starboard steps: 3/4 and 3/4 down (or a hopper's way up)")
thick(13, 31, 21, 37, 2)
thick(8, 31, 13, 37, 3)
pole(16, 31, ZD + 7, "her MAINMAST, on the starboard rail (the pen-in's crow's nest and its lift are gone: BAY.md 11)")
pole(11, 31, ZQD + 5, "her mizzen")
p.guard(8, 31, 11, 32, height=1.5, sides=["-y"])
p.guard(12, 31, 16, 32, height=1.5, sides=["-y"])
p.guard(17, 31, 18, 32, height=1.5, sides=["-y"])
p.guard(20, 31, 21, 32, height=1.5, sides=["-y"])
# (no rail on her near side: an open edge 6 tiles from the line - BAY.md 11)
p.guard(8, 31, 9, 37, height=1.5, sides=["-x"])
p.guard(8, 36, 10, 37, height=1.5, sides=["+y"])   # the poop's front rail only: the falls off her stern corner set the picture's left edge (BAY.md 2)
# (her starboard bow is open to the pool rim and the pool: no rail - a 2 unit drop onto the rim, or a swim)
p.bumper(17, 36)
p.surface("sand", 17, 33, 21, 36, (200, 190, 160))     # the CARGO NET the cannon fires into: the ball lands dead
p.key(8, 32, "ring")                # the captain's key, on the poop
p.pad("steel", 11, 36)              # THE SECRET: a cannonball in the rack on the quarterdeck's open front, by the key
                                    # (the pen-in's, in the bow: its run was 23 s, under G1's 25, BAY.md 11)
_GATE_ART = getattr(ART, "GATES", {}).get("gate")
p.gate(19, 31, "ring", "y", **({"art": _GATE_ART} if _GATE_ART else {"style": "picket"}))   # the plank's gate in
#                                   the starboard rail: its art the rail's own gate (bay/art.py, ART.md)

# 5. THE PLANK: one tile wide, a gusting crosswind, a spring at its end ------------------------------------------
PY0 = 24                            # the plank's far end (the spring)
p.floor("P", 19, PY0, 20, 31, ZD, "the PLANK, 1 wide")
p.floor("P", 18, PY0 + 2, 19, PY0 + 3, ZD, "the blower's perch, behind the plank")
thick(18, PY0, 20, 31, 0.5)
p.flag(19, 30, name="flag 0: the plank's first board")
p.pad("rubber", 19, 29)             # the plank is RUBBER's: a cannonball that comes this way is a rubber ball again
p.blower(18, PY0 + 2, "+x", (19, PY0 + 1, 19, PY0 + 4), 10, gust=(96, 160), seed=128, flag=True)
p.spring(19, PY0, 480)

# 6. TREASURE ISLAND: a horseshoe round a lagoon.  The east arm: the beach, the dune, the palm hill ---------------
p.floor("I", 16, 17, 23, 23, ZB, "the landing BEACH")
p.octa(16, 17, 23, 23)
p.floor("I", 23, 19, 24, 21, ZB)
p.floor("I", 15, 19, 16, 21, ZB)
p.surface("sand", 18, 20, 21, 23, SAND)                # the landing rows only: a row of plain beach before the
# ramp lets the ball leave the sand rolling (from rest on the sand the climb was so slow that a tap against it
# rolled the ball back down and turned the camera: --camcheck's DITHER MAP, BAY.md 11)
# (the pen-in's DUNE, a hump across the beach, is gone: from the dead landing on the sand no arrow got over it, BAY.md 11)
p.ramp("I", "y", 19, 13, 21, 17, ZH, ZB, "up the palm hill")
p.floor("I", 15, 10, 21, 13, ZH, "the HILL, 3 deep: the bridge leaves from its back row")
# (the pen-in's hill was a row deeper with a bump east, (21, 10 - 12): the falls off them set the picture's right edge
# past the one camera lattice that frames every flight, BAY.md 2)
p.guard(15, 10, 21, 11, height=1.5, sides=["-y"])     # its back rail: the climb from the beach runs on into it
# (its north-east corner is square: cut, a ball climbing the ramp's east lane ran off the diagonal, BAY.md 3)
p.cut(15, 12, "left")
p.cut(20, 12, "down")
p.wall(23, 20, 24, 21, ZB + 2, col=PALM, note="a palm stump on the beach's east point (the pen-in's palms: BAY.md 11)")
thick(23, 20, 24, 21, 2)
# the ROPE BRIDGE: thin, rotten, over the lagoon's mouth
p.floor("P", 11, 10, 15, 11, ZH, "the ROPE BRIDGE: 4 planks, 3 of them rotten")
thick(11, 10, 15, 11, 0.5)
for bx in range(11, 14):
    p.crack(bx, 10)
p.flag(14, 10, name="flag 1: the bridge's sound board")
# the west arm: the lookout hill, the path down, the cove
p.floor("I", 5, 8, 11, 13, ZH, "the LOOKOUT HILL")
p.cut(10, 8, "right")
p.cut(5, 12, "left")
p.ramp("I", "y", 9, 13, 11, 17, ZH, ZB, "down to the cove")
p.floor("I", 7, 17, 13, 24, ZB, "the COVE")
p.octa(7, 17, 13, 24)
for gx, gy in ((9, 20), (11, 20), (10, 19), (10, 21)):       # X marks the spot: a cross of five goal tiles
    p.raw("goal tile %d %d flat %g" % (gx, gy, ZB))
    p.cells[(gx, gy)] = (ZB,) * 4
    p.sec[(gx, gy)] = "!"
p.goal(10, 20, 11, 21, ZB)
# 7. THE SEABED: under the pool, out its arch, over the urchins to the wreck --------------------------------------
p.floor("S", 22, 37, 24, 39, ZS, "out of the arches")
p.floor("S", 20, 39, 26, 44, ZS, "the SEABED")
p.octa(20, 39, 26, 44)
p.spikes(20, 40, 26, 42)
p.flag(22, 39, ball="steel", name="flag 2 (steel): the seabed")
thick(20, 37, 26, 44, 1)
WY = 44                             # the wreck's foot
p.ramp("W", "y", 21, WY, 25, WY + 3, ZS, ZS + 1.5, "the WRECK's listing deck")
p.floor("W", 21, WY + 3, 25, WY + 6, ZS + 1.5, "her poop")
thick(21, WY, 25, WY + 6, 1)
p.guard(24, WY, 25, WY + 6, height=1.5, sides=["+x"])
p.goal(22, WY + 3, 24, WY + 5, ZS + 1.5, exit=1, hidden=True)



def noocclude(p, keep=()):
    """SPEC.md 142.53: `noocclude` on the cells NO BALL IS IN - the void within 3 cells of the course (the band the
    tool cuts occluders for) less the FALL ZONE of every open edge.  LODE's (lode/sketch.py), with BAY's own walls:
    a wall (a mast, a sail, a palm, a rib) is never stood on.  An OPEN edge is one of a floor a ball can stand on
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
    p.comment("the cells no ball is in (BAY.md section 10): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


ZONE_OUT = 4
# the cells the compile reports a `noocclude` does nothing at (SPEC.md 142.53.1's note: no ball can be there, or
# nothing stands in front of one), read off the compile (c.nooc_idle) and left out so no statement is stale
NOOC_IDLE = {(2, 5), (2, 15), (4, 26), (5, 28), (5, 29), (5, 30), (5, 31), (5, 32), (5, 33), (5, 34), (5, 35),
             (5, 36), (5, 37), (5, 38), (5, 39), (6, 28), (6, 29), (6, 30), (6, 37), (6, 38), (6, 39), (7, 28),
             (7, 38), (7, 39), (8, 28), (9, 28), (10, 28), (11, 28), (12, 28), (13, 5), (13, 28), (17, 7), (18, 7),
             (18, 52), (19, 7), (20, 7), (21, 7), (21, 8), (22, 7), (23, 7), (24, 28), (25, 14), (25, 25), (25, 28),
             (25, 49), (26, 28), (26, 48), (26, 49), (26, 50), (27, 28), (27, 29), (27, 30), (27, 48), (27, 49),
             (27, 50), (27, 51), (27, 52), (28, 30), (28, 46), (29, 29), (29, 30), (30, 29), (30, 30), (31, 29),
             (31, 30), (32, 29), (32, 30), (33, 29), (34, 29), (35, 29)}
KEEP_AIR = {(x, y) for x in range(20, 28) for y in range(32, 37)} | {(19, y) for y in range(21, 25)} | \
           {(x, 23) for x in range(16, 24)}
noocclude(p, keep=KEEP_AIR)

# the clocks: the PICK is the POWDER KEG whose fuse burns down the course (bay/CLOCKS.md; its frames are drawn,
# priced and checked in bay/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art step may
# not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support"); until then
# the course ships the tool's crystal.  `--keg` forces the names (a file that compiles only once they are in).
# No clock moved for the art.
CLOCK_FRAMES = ("keg0", "keg1", "keg2", "keg3")


def _frames():
    if "--keg" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
KEG = _FR[0] is not None
CLOCK_NOTE = ("minnow: a long fuse", "galleon: half the fuse", "cove: a stub, flaring", "wreck: sunk, bubbling") \
    if KEG else ("minnow", "galleon", "cove", "wreck")
p.clock(38, 31, ZD, CLOCK_NOTE[0], own_tile=True, frame=_FR[0])
p.clock(8, 36, ZPP, CLOCK_NOTE[1], frame=_FR[1])
p.clock(13, 20, ZB, CLOCK_NOTE[2], own_tile=True, frame=_FR[2])
p.clock(25, WY + 4, ZS + 1.5, CLOCK_NOTE[3], own_tile=True, frame=_FR[3])

if ART:
    p.comment("ART (docs/plans/bonanza-courses/bay/art.py draws the files and places them: ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

LAND, SHORE = (19.4, 34.5), (19.5, 20.6)
p.route = [(40.5, 35.5), (37.5, 35.5), (33.5, 35.5), (31.5, 34.5), (29.5, 34.5), (28.5, 34.5), (27.5, 34.5), (25.5, 34.5), LAND,
           (18.5, 34.5), (16.5, 34.6), (14.5, 34.6), (12, 34.5), (10.5, 34.5), (9.5, 34.5), (8.5, 33.5), (8.5, 31.5), (10.5, 31.5),
           (12.5, 31.8), (14.5, 33.6), (17.5, 33.5), (19.5, 32.3), (19.5, 31.5),
           (19.5, PY0 + .5), SHORE, (19.5, 17), (19.5, 11), (15.5, 10.5), (10.3, 10.5),
           (10, 13), (10, 17), (10.5, 19.5), (10.5, 20.5)]
p.arcs |= {("main", p.route.index(LAND)), ("main", p.route.index(SHORE))}
p.branches["SWIM"] = [(25.5, 35.5), (24.5, 35.5), (23.5, 33.5), (23.5, 32.5), (23.5, 31.5), (21, 31.5), (20.5, 31.6)]
p.branches["CHEST"] = [(8.5, 31.5), (10.5, 33.5), (11.5, 36.4), (13.5, 35.5), (16.5, 35.5), (19.5, 35.5), (20.5, 35.5),
                       (21.5, 35.5), (21.5, 35.5, ZS), (23, 35.5, ZS),
                       (23, 38.5), (22.5, 40.5), (23, 42.5), (23, WY + .5), (23, WY + 4)]


def main():
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "bay.bbc")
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
        print("%s: wx - wy %d .. %d (%d tiles across), wx + wy %d .. %d" % (out, lo, hi, hi - lo,
              min(x + y for x, y in list(p.cells) + list(p.walls)), max(x + y for x, y in list(p.cells) + list(p.walls))))
        return
    o = sys.argv[1] if len(sys.argv) > 1 else HERE
    p.head = p.make_head()
    p.route = [(q[0], q[1]) for q in p.route]       # (the pen draws a way as a point: a branch's z is the tool's)
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    p.iso(os.path.join(o, "iso.png"))
    p.plan(os.path.join(o, "plan.png"))


if __name__ == "__main__":
    main()
