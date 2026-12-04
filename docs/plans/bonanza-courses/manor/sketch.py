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

ZG, ZH, ZC, ZU, ZR = 4, 5, 2.5, 11, 17      # the graveyard, the hall, the cellar, the upper floor, the ridge

# ---- THE HOUSE (laid back to front: the ridge and tower furthest up the screen) -----------------------------
# 1. the ROOF: a ridge one tile wide and the slope in front of it, down to a gutter over the gallery
RY1 = 24                                    # the ridge's foot: the chimney's hearth is the next tile
p.floor("R", 8, 14, 9, RY1, ZR, "the RIDGE, 1 wide, 10 long")
p.ramp("R", "x", 9, 14, 12, 20, ZR, ZR - 3, "the roof's front slope")
p.guard(11, 14, 12, 20, sides=["+x"])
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
p.floor("U", 12, 14, 14, LY, ZU, "the GALLERY, 2 wide, no rail on the hall side")
for i, y in enumerate((16, 18)):            # the ghosts: gusts across the walk, each out of step with the last
    p.blower(12, y, "+x", (12, y, 13, y), 10, gust=(48, 80), seed=96 * i)
p.floor("U", 10, LY, 14, LY + 4, ZU, "the LIBRARY")
p.floor("U", 9, LY + 2, 10, LY + 3, ZU, "the bookcase's alcove")
p.wall(9, LY, 10, LY + 2, ZU + 3, note="bookshelves")
p.wall(9, LY + 3, 10, LY + 4, ZU + 0.75, note="a low cabinet: the alcove stays in view")

# 3. the HAUNTED STAIR: three timed see-saws end to end, along the hall's back
p.floor("S", 14, 15, 15, 16, ZU, "the stair's head")
p.seesaw(14, 16, 15, 20, "y", ZU - 1, rest="+", period=256, flat=32, seed=88, sec="W")
p.floor("S", 14, 20, 15, 21, ZU - 2, "a landing")
p.seesaw(14, 21, 15, 25, "y", ZU - 3, rest="+", period=256, flat=32, seed=176, sec="W")
p.floor("S", 14, 25, 15, 26, ZU - 4, "a landing")
p.seesaw(14, 26, 15, 30, "y", ZU - 5, rest="+", period=256, flat=32, sec="W")
p.floor("S", 14, 30, 15, 31, ZH, "the stair's foot")

# 4. the HALL: a thin floor of trapdoors
p.floor("H", 15, 15, 21, 31, ZH, "the HALL, 6 x 16")
p.float(14, 15, 21, 31, thick=0.5)
HATCH, RUG = (19, 26), [(18, 25), (18, 26), (18, 27), (19, 25), (19, 27)]
BUMP = [(17, 22), (18, 23), (16, 27)]
for x in range(15, 21):
    for y in range(21, 29):
        if (x + y) % 2 == 0 and (x, y) not in RUG + BUMP + [HATCH, (20, 26)]:
            p.crack(x, y)
for b in BUMP:
    p.bumper(*b)
p.guard(20, 23, 21, 31, sides=["+x"])       # the cellar side: the hatch is the only way down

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
STONES = [(29, 26), (28, 24), (26, 26), (27, 20)]
for x, y in STONES:
    p.wall(x, y, x + 1, y + 1, ZG + 1.25, note="a headstone")
p.start = (31, 24)

# ---- 6. THE CELLAR, in front of the hall and below its floor ------------------------------------------------
p.floor("C", 21, 23, 25, 31, ZC, "the CELLAR")
p.tube("drop", HATCH, (21, 26), extra="out +x height 1")
p.surface("sand", 21, 25, 23, 28, (235, 215, 140))
for x, y in RUG:
    p.surface("sand", x, y, x + 1, y + 1, (235, 215, 140))
p.key(22, 23, "cross")                      # the crypt's key, at the cellar's far end
p.float(21, 29, 25, 31, thick=1)          # the cellar's front: a slab, so its faces leave the chute's mouth in view
p.tube("keep", (23, 30), (26, 30))     # the COAL CHUTE: up and out by the crypt

# ---- 7. THE CRYPT (exit 1, secret) -----------------------------------------------------------------------------
p.floor("K", 25, 28, 28, 31, ZG, "the churchyard's corner by the coal chute")
p.guard(25, 28, 26, 31, sides=["-x"])       # ...and the chute's corner: the cellar is reached by the hatch alone
p.floor("K", 27, 31, 28, 32, ZG, "the crypt's door")
p.floor("K", 26, 32, 29, 35, ZG, "the CRYPT")
p.gate(27, 31, "cross", "y", art="crumble")
p.goal(26, 33, 28, 35, ZG, exit=1, hidden=True)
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
NOOC_IDLE = set()
KEEP_AIR = {(8, y) for y in range(20, HY + 2)} | {(9, HY), (9, HY + 1)}
noocclude(p, keep=KEEP_AIR)

p.flag(21, DY, name="flag 0: the door mat, before the hall")
p.flag(14, 15, name="flag 1: the stair's head, before the gallery")
p.flag(10, SY, ball="glass", name="flag 2: the study, before the cobweb")
p.flag(8, RY1 - 1, ball="glass", name="flag 3: the ridge's foot, where the ghost lands")

p.clock(29, 28, ZG, "graveyard: the start and the crypt", own_tile=True)
p.clock(13, 32, ZH, "stair foot", own_tile=True)
p.clock(9, 11, ZR, "bell")

UP = (8.5, HY + 0.4, ZR + 1)                # the draught's top: the leg into it is a flight
p.route = [(31.5, 24.5), (29.5, 24.5), (27.5, 24.5), (25.5, 23.5), (25.5, DY + 1.5),
           (24.5, DY + 1.5), (24.5, DY + 0.5), (20.5, DY + 0.5),
           (16.5, 25.5), (15.5, 29.5), (14.5, 30.5), (14.5, 15.5), (13.5, 15.5),
           (13, LY), (11.5, LY + 2.5), (9.5, LY + 2.5), (8.5, SY + 1.5), (9.5, SY + 1.5),
           (10.5, SY + 1.5), (10.5, SY + 0.5), (10.5, HY + 2.5), (8.5, HY + 1.5), (8.5, HY + 0.5),
           UP, (8.5, HY - 0.5), (8.5, 14.5), (8.5, 13.5), (7.5, 13.5), (7.5, 12)]
p.arcs |= {("main", p.route.index(UP))}
p.branches["CRYPT"] = [(20.5, DY + 0.5), (19.5, 24.5), (19.5, 26.5), (21.5, 26.5), (22.5, 23.5), (23.5, 25.5),
                       (23.5, 30.5), (26.5, 30.5), (27.5, 30.5), (27.5, 32.5), (27, 34)]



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
