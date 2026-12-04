#!/usr/bin/env python3
"""HOLLOW MANOR (MANOR): the sketch (../MANOR.md is the design sheet).  Host-only; nothing in `make` runs it and it
ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/manor.bbc)

A haunted house in doll's-house cutaway.  HARD, two exits (one secret).  Every haunting is a prop used as a house
would use it: a hall of TRAPDOORS (cracks), a HAUNTED STAIR (timed see-saws), GHOSTS on the gallery (gusting
blowers), a BOOKCASE that is a door (a teleport), and then the rubber ball becomes the GHOST (glass) to cross the
COBWEB (a membrane) and rise up the CHIMNEY on its draught to the ridge and the belfry (exit 0).  The SECRET is the
one thing the house has taught the player not to do: go down a trapdoor - an open HATCH in the hall drops the ball
into the CELLAR, the crypt's key and the coal chute out to the CRYPT (exit 1, hidden).  One floor a cell, so the
cellar lies in front of the hall and lower, never under it (MANOR.md 12).  REFINED from the prototype
(protos/manor.png; this file was protos/manor.py): every number here is the course as it passes the course guide
(MANOR.md 10 - 13).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from penkit import DIRV                    # noqa: E402
from protokit import Proto                 # noqa: E402
sys.path.insert(0, HERE)
try:                                        # the art step's file (manor/art.py): its decals, when there
    import art as ART                       # noqa: E402
except ImportError:
    ART = None

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
MARGIN, ORIGIN, WIDTH = 7, None, None   # tiles of void each side (protokit's); the camera's lattice (MANOR.md 2)
HEAD = """
# HOLLOW MANOR (MANOR; docs/plans/bonanza-courses/MANOR.md): a haunted house in doll's-house cutaway.  Trapdoors,
# a stair that will not keep still, ghosts on the gallery, a bookcase that is a door - then cross the cobweb and
# rise up the chimney as the GHOST (glass) to the belfry (exit 0).  The secret: down the open hatch, through the
# cellar to the crypt (exit 1, hidden).  REFINED to the course guide.  Written by
# docs/plans/bonanza-courses/manor/sketch.py --bbc --force; in no build (no BZ_COURSES entry, no pathway pad).
course MANOR "Hollow Manor"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses %s
palette 1 dim
music hollowmanor         # its own song (MANOR.md section 16)
medals %d %d
limit 99
target 90
"""
MEDALS = (60, 78)


class Manor(Proto):
    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8)
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)


p = Manor("MANOR", "Hollow Manor", "HARD", "", ["rubber", "glass"])
for s in "GHCURSTK":
    p.col(s, (150, 150, 170))

ZG, ZH, ZC, ZU, ZR = 4, 5, 2.5, 9, 15       # the graveyard, the hall, the cellar, the upper floor, the ridge

# ---- THE HOUSE (laid back to front: the ridge and tower furthest up the screen) -----------------------------
# 1. the ROOF: a ridge one tile wide and the slope in front of it, down to a gutter over the gallery
RY1 = 24                                    # the ridge's foot: the chimney's hearth is the next tile
p.floor("R", 8, 14, 9, RY1, ZR, "the RIDGE, 1 wide, 10 long")
p.ramp("R", "x", 9, 14, 11, 20, ZR, ZR - 2, "the roof's front slope, down to the gutter")
p.guard(10, 14, 11, 20, sides=["+x"])       # the GUTTER: a slip off the ridge's front costs the climb back
p.floor("R", 9, 18, 10, 19, ZR, "the weathercock's dormer")
p.blower(9, 18, "-x", (8, 17, 8, 19), 6, gust=(48, 80), flag=True)
# the BELL TOWER at the ridge's far end
p.floor("T", 7, 11, 10, 14, ZR, "the BELFRY, 3 x 3")
p.wall(6, 10, 10, 11, ZR + 6, note="the tower's back walls")
p.wall(6, 11, 7, 14, ZR + 6)
p.wall(6, 10, 7, 11, ZR + 9, note="the spire")
p.goal(7, 11, 8, 13, ZR)
p.gate(8, 14, "ring", "y", art="door")
p.bumper(8, 12)                             # the BELL: it rings when the ball strikes it

# 2. the GALLERY and the LIBRARY: the upper floor, open to the hall
LY = 20                                     # the library's first row
p.floor("U", 11, 14, 14, 16, ZU, "the GALLERY's head, off the stair's head")
p.floor("U", 11, 16, 13, LY, ZU, "the GALLERY, 2 wide, no rail on the stair well's side")
# (a tile of void, x 13, between the gallery and the stair's top flight: the STAIR WELL, so the flight leaves at its
# head and nowhere else - MANOR.md 11)
for i, y in enumerate((16, 18)):            # the ghosts: gusts across the walk, each out of step with the last
    p.blower(11, y, "+x", (11, y, 12, y), 10, gust=(48, 80), seed=96 * i)
p.floor("U", 10, LY, 14, LY + 4, ZU, "the LIBRARY")
p.floor("U", 9, LY + 2, 10, LY + 3, ZU, "the bookcase's alcove")
p.wall(9, LY, 10, LY + 2, ZU + 3, note="bookshelves")
p.wall(9, LY + 3, 10, LY + 4, ZU + 0.75, note="a low cabinet: the alcove stays in view")

# 3. the HAUNTED STAIR: two timed see-saws end to end, along the hall's back (the prototype's three: MANOR.md 11)
FY = 25                                     # the stair's foot
p.floor("S", 14, 15, 15, 16, ZU, "the stair's head: the CRYPT's key lies by it")
p.wall(14, 14, 15, 15, ZU + 3, note="the stair's back wall: a climb held on does not ride off the head's back")
p.key(13, 15, "cross")                      # beside it, the stair carries the crypt's key (MANOR.md 11): every climber takes it
# THE WAVE (MANOR.md 3): the upper flight's seed is 48 steps behind the lower's, so a ball that rolls on as the lower
# flight comes down to it meets the upper one coming down too
p.seesaw(14, 16, 15, 20, "y", ZU - 1, rest="+", period=256, flat=32, seed=208, sec="W")
p.floor("S", 14, 20, 15, 21, ZU - 2, "the landing")
p.seesaw(14, 21, 15, FY, "y", ZU - 3, rest="+", period=256, flat=32, sec="W")
p.floor("S", 14, FY, 15, FY + 1, ZH, "the stair's foot")

# 4. the HALL: a thin floor of trapdoors
p.floor("H", 15, 15, 21, FY + 1, ZH, "the HALL, 6 x 11")
p.float(14, 15, 21, FY + 1, thick=0.5)
HATCH, RUG = (19, 24), [(18, 23), (18, 24), (18, 25), (19, 23), (19, 25)]
BUMP = [(18, 21), (17, 24)]                 # the CANDLESTICKS, one each side of the walk
WALK = [(20, 20), (20, 21), (20, 22), (19, 22), (18, 22), (17, 22), (16, 22), (15, 22), (15, 23), (15, 24),
        (15, 25)]                           # the BOARDS THAT HOLD: a walk with no trapdoor in it (MANOR.md 3)
for x in range(15, 21):
    for y in range(20, FY + 1):
        if (x + y) % 2 == 0 and (x, y) not in RUG + BUMP + WALK + [HATCH, (20, 24)]:
            p.crack(x, y)
for b in BUMP:
    p.bumper(*b)
p.guard(20, 23, 21, FY + 1, sides=["+x"])   # the cellar side: the hatch is the only way down

# the front door, its mat and its step
DY = 20                                     # the front door's row
p.floor("H", 21, DY, 24, DY + 1, ZH, "the door and its mat")
p.wall(23, DY - 1, 24, DY, ZH + 2, note="the door's jambs")
p.wall(23, DY + 1, 24, DY + 2, ZH + 2)
p.floor("G", 24, DY - 1, 25, DY + 3, ZH - 0.5, "the step")
p.gate(23, DY, "plus", "x", art="door")
p.plate(24, DY + 1, "plus")                 # the KNOCKER: on the step, in the line up from the graveyard

# ---- 5. THE GRAVEYARD: in at the lych gate, round the railing, up to the step ------------------------------------
p.floor("G", 25, DY - 1, 29, 22, ZG, "the GRAVEYARD's upper row")
p.floor("G", 25, 22, 32, 28, ZG, "the GRAVEYARD's lower row")
p.wall(32, 22, 33, 23, ZG + 2.5, note="the lych gate's posts: the start is inside it")
p.wall(32, 26, 33, 27, ZG + 1.5)
p.wall(32, 23, 33, 26, ZG + 0.75, note="the lych gate, shut behind the player: a low sill, not a rail (MANOR.md 11: rails cost)")
p.guard(25, DY + 3, 26, 28, sides=["-x"])   # the cellar side
STONES = [(29, 26), (27, 26), (30, 22), (27, 20)]
for x, y in STONES:
    p.wall(x, y, x + 1, y + 1, ZG + 1.25, note="a headstone")
p.start = (31, 24)

# ---- 6. THE CELLAR, in front of the hall and below its floor ------------------------------------------------
CY1 = 29                                    # the cellar's front row (exclusive)
p.floor("C", 21, 23, 25, CY1, ZC, "the CELLAR")
p.tube("drop", HATCH, (21, 24), extra="out +x height 1")
p.surface("sand", 21, 23, 23, 26, (235, 215, 140))     # the COAL HEAP the hatch drops the ball on: it lands dead
for x, y in RUG:
    p.surface("sand", x, y, x + 1, y + 1, (235, 215, 140))
p.float(21, CY1 - 2, 25, CY1, thick=1)      # the cellar's front: a slab, so its faces leave the chute's mouth in view
p.guard(21, CY1 - 1, 24, CY1, sides=["+y"])   # the cellar's front, up to the chute's hole (MANOR.md B11)
p.wall(21, 22, 24, 23, ZH, note="the cellar's back wall, under the porch")
p.tube("keep", (24, CY1 - 1), (25, CY1 - 1))    # the COAL CHUTE: a hole in the cellar's corner up to the churchyard (no body: MANOR.md B11)

# ---- 7. THE CRYPT (exit 1, secret) -----------------------------------------------------------------------------
p.floor("K", 25, CY1 - 1, 28, CY1, ZG, "the churchyard's corner by the coal chute")
p.floor("K", 27, CY1, 28, CY1 + 1, ZG, "the crypt's door")
p.floor("K", 26, CY1 + 1, 29, CY1 + 4, ZG, "the CRYPT")
p.gate(27, CY1, "cross", "y", art="crumble")
p.goal(26, CY1 + 2, 28, CY1 + 4, ZG, exit=1, hidden=True)
p.exit("EXIT 1: the crypt", hidden=True)

# ---- 8. THE CHIMNEY, THE COBWEB, THE STUDY ---------------------------------------------------------------------
HY = RY1                                    # the hearth's row
p.floor("U", 8, HY, 9, HY + 1, ZU, "the HEARTH")
p.floor("U", 8, HY + 1, 12, HY + 3, ZU, "the chimney breast")
p.wall(7, HY - 1, 8, HY + 2, ZR + 3, note="the chimney's shoulders")
p.wall(7, HY, 8, HY + 1, ZR + 6, note="the chimney stack")
p.blower(8, HY, "up", (8, HY, 8, HY), 96, top=7, lift=True)   # the DRAUGHT: glass rises 7 (MANOR.md 3)
SY = HY + 6                                 # the study's first row
p.floor("U", 10, HY + 3, 11, SY, ZU, "the COBWEB (a membrane: glass only)")
p.membrane(10, HY + 3, 11, SY)
p.floor("U", 9, SY, 12, SY + 3, ZU, "the STUDY: a room with no door")
p.floor("U", 8, SY + 1, 9, SY + 2, ZU, "the bookcase, from behind")
p.wall(8, SY, 9, SY + 1, ZU + 3, note="the same bookshelves")
p.wall(8, SY + 2, 9, SY + 3, ZU + 0.75)
p.teleport((9, LY + 2), (8, SY + 1), out="+x")
p.key(9, SY + 1, "ring")                    # the belfry's key, where the bookcase puts the ball out
p.pad("glass", 10, SY + 1)                  # ...and beside it the GHOST
def noocclude(p, keep=()):
    """SPEC.md 141.53: `noocclude` on the cells NO BALL IS IN - the void within 3 cells of the course (the band the
    tool cuts occluders for) less the FALL ZONE of every open edge.  LODE's (lode/sketch.py) and BAY's: a wall (a
    shelf, a jamb, a headstone, a chimney) is never stood on.  An OPEN edge is one of a floor a ball can stand on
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
    p.comment("the cells no ball is in (MANOR.md section 10): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


ZONE_OUT = 4
# the cells the compile reports a `noocclude` does nothing at (SPEC.md 141.53.1's note), read off the compile
# (c.nooc_idle) and left out so no statement is stale
NOOC_IDLE = {(3, 7), (3, 8), (3, 9), (3, 10), (3, 11), (3, 12), (3, 13), (3, 14), (3, 15), (3, 16), (4, 7), (4, 8),
             (5, 7), (5, 34), (5, 35), (6, 7), (6, 34), (6, 35), (7, 7), (7, 33), (8, 7), (9, 7), (10, 7), (10, 8),
             (10, 9), (11, 7), (11, 8), (12, 7), (12, 8), (14, 35), (18, 31), (19, 31), (20, 30), (20, 31), (23, 12),
             (23, 33), (23, 34), (23, 35), (24, 33), (24, 34), (24, 35), (25, 33), (25, 34), (25, 35), (26, 33),
             (31, 16), (31, 35), (33, 21), (33, 22), (33, 23), (33, 24), (34, 19), (34, 20), (34, 21), (34, 22),
             (34, 23), (34, 24), (34, 30), (35, 19), (35, 20), (35, 21), (35, 22), (35, 23), (35, 24),
             (21, 30), (21, 31)}    # (the cellar rail's, MANOR.md B11)
KEEP_AIR = {(8, y) for y in range(20, HY + 2)} | {(9, HY), (9, HY + 1)}
noocclude(p, keep=KEEP_AIR)

p.flag(21, DY, name="flag 0: the door mat, before the hall")
p.flag(14, 15, name="flag 1: the stair's head, before the gallery")
p.flag(10, SY, ball="glass", name="flag 2: the study, before the cobweb")
p.flag(8, RY1 - 1, ball="glass", name="flag 3: the ridge's foot, where the ghost lands")

# the clocks: the PICK is a TALLOW CANDLE that burns down the house (manor/CLOCKS.md; its frames are drawn, priced
# and checked in manor/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art step may not
# change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support"); until then the
# course ships the tool's crystal.  `--tallow` forces the names (a file that compiles only once they are in).  The
# route meets the clocks graveyard, stair's head, study: the candle is tall, half, a stub in that order.  No clock
# moved for the art.
CLOCK_FRAMES = ("tallow0", "tallow2", "tallow1")


def _frames():
    if "--tallow" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 3
    except Exception:
        return (None,) * 3


_FR = _frames()
p.clock(28, 27, ZG, "graveyard: the start, the hall and the crypt", own_tile=True, frame=_FR[0])
p.clock(9, SY + 3, ZU, "the study, on a tile of its own in front of the bookcase", own_tile=True, frame=_FR[1])
p.clock(13, 14, ZU, "the stair's head, the gallery and the belfry", frame=_FR[2])
if ART:
    p.comment("ART (docs/plans/bonanza-courses/manor/art.py draws the files and places them: manor/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

p.route = [(31.5, 24.5), (28.5, 23.5), (25.5, 22.5), (25.5, DY + 1.5),
           (24.5, DY + 1.5), (24.5, DY + 0.5), (20.5, DY + 0.5),
           (20.5, 22.5), (17.5, 22.5), (15.5, 22.5), (15.5, FY - 0.5), (14.5, FY + 0.5), (14.5, 20.5), (14.5, 15.5), (12.5, 15.5), (12, 18),
           (12, LY), (11.5, LY + 2.5), (9.5, LY + 2.5), (8.5, SY + 1.5), (9.5, SY + 1.5),
           (10.5, SY + 1.5), (10.5, SY + 0.5), (10.5, HY + 2.5), (11.5, HY + 1.5), (9.5, HY + 0.5), (8.5, HY - 0.5), (8.5, 14.5),
           (8.5, 13.5), (7.5, 13.5), (7.5, 12)]
p.arcs |= {("main", p.route.index((8.5, HY - 0.5)))}     # the leg up the draught is a flight
p.branches["CRYPT"] = [(15.5, FY - 0.5), (14.5, FY + 0.5), (14.5, 20.5), (14.5, 15.5), (13.5, 15.5), (14.5, 15.5), (15.5, 15.5), (17.5, 19.5),
                       (20.5, 19.5), (20.5, 22.5), (19.5, 22.5), (19.5, 24.5),
                       (21.5, 24.5), (22.5, 26.5), (23.5, CY1 - 0.5), (26.5, CY1 - 0.5), (27.5, CY1 - 0.5), (27.5, CY1 + 1.5),
                       (27, CY1 + 3)]



def main():
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "manor.bbc")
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
