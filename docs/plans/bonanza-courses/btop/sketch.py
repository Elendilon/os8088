#!/usr/bin/env python3
"""COURSE BTOP, THE BIG TOP: the sketch (the prototype of 2026-12-04, REFINED; ../BTOP.md is the design sheet).
Host-only; nothing in `make` runs it and it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py the
prototypes' props on top of it.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/btop.bbc)

A circus, its programme of acts laid round the centre ring.  In at the marquee, fired by the CANNON into the
safety net, up the TRAMPOLINES, over the TEETERBOARD - and then the signature act, the TIGHTROPE: three ways over
one gap, side by side, one for each ball (steel walks the HIGH WIRE in a crosswind, rubber hops the broken LOW
WIRE, glass walks the NET, a membrane).  Down through the RING OF FIRE, round on the CAROUSEL, and up the
helter-skelter to the centre ring - or off the springboard straight onto it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                 # noqa: E402  (Pen, with the props the pen-kit lacks)

ORIGIN = int(os.environ.get("BTOP_ORIGIN", 464))
HEAD = """
# Course BTOP (docs/plans/bonanza-courses/BTOP.md): THE BIG TOP, a circus of acts round the centre ring.  The
# CANNON fires the ball into the safety net, the TRAMPOLINES climb, the TEETERBOARD tips onto the high platform -
# and then the TIGHTROPE: three ways over one gap, one for each ball.  STEEL walks the HIGH WIRE in a crosswind
# that blows rubber and glass off it; RUBBER hops the broken LOW WIRE (two-tile breaks: its Hop and "and again",
# which glass and steel have not got); GLASS walks the NET, a membrane the others fall through.  The RING OF FIRE
# (hoops, pop-up spikes), the CAROUSEL, and the centre ring: up the helter-skelter, or off the springboard.
# REFINED to the course guide (BTOP.md sections 10 - 13).  Written by docs/plans/bonanza-courses/btop/sketch.py
# --bbc --force; NOT in the build (no BZ_COURSES entry, no pathway pad).
course BTOP "The Big Top"
guide                     # a REAL course: held to the course guide's checkable rules
width 120
origin %d
ball rubber
uses archway pickups seesaw spike spring tube turntable wind
palette 2 ground 1
music bigtop              # its own song (BTOP.md section 16)
medals 60 75
limit 99
target 90
""" % ORIGIN

p = Proto("BTOP", "The Big Top", "MEDIUM",
          "A circus of acts round the centre ring: cannon, trampolines, teeterboard - and a tightrope each ball "
          "walks its own way.", ["rubber", "steel", "glass"], palette="2 ground 1", medals=(60, 75))
p.head = HEAD
for s, c in (("M", (225, 90, 90)), ("L", (205, 150, 95)), ("P", (250, 130, 200)), ("J", (250, 130, 200)),
             ("T", (225, 90, 90)), ("H", (225, 90, 90)), ("E", (240, 240, 250)), ("O", (240, 240, 250)),
             ("Y", (200, 230, 250)), ("F", (225, 90, 90)), ("R", (205, 150, 95)), ("C", (225, 90, 90)),
             ("D", (235, 200, 110)), ("K", (205, 150, 95))):
    p.col(s, c)

ZM, ZN = 2, 4          # the marquee and the cannon's lane; the safety net
ZT = 7                 # the trampolines' top stage, the teeterboard, the HIGH PLATFORM and the HIGH WIRE
ZL = 6                 # the low wire, the net, the far platform and the ring of fire
ZF = int(os.environ.get("BTOP_ZF", 5))   # the far platform, the ring of fire, the carousel and the ringside
ZB = ZF
ZD = 8                 # the centre ring: a drum
SPRING = int(os.environ.get('BTOP_SPRING', 576))
WIND = 10              # the high wire's crosswind (BTOP.md section 3)

LW = int(os.environ.get("BTOP_LW", 11))   # the low wire's column
CX = int(os.environ.get("BTOP_CX", 30))   # the trampoline chain's -x column
# 1 - 2. THE HUMAN CANNONBALL: the start at the back of the cannon's lane, the flight over the void, the safety net
p.floor("L", 36, 25, 37, 31, ZM, "the cannon's lane: the start at its back")
p.guard(36, 25, 37, 31, sides=["-x", "+x", "+y"])
p.start = (36, 30)
p.tube("launch", (36, 28), (36, 25), extra="speed 0 -384 768 body 2")
p.floor("P", 34, 17, 38, 21, ZN, "the SAFETY NET, 4 x 4")
p.ramp("P", "y", 34, 21, 38, 23, ZN, ZN + 1, "the net's lip: rises a unit toward the cannon, so a ball rolls back in")
for x, h in zip(range(34, 38), (4, 5, 5, 4)):
    p.wall(x, 16, x + 1, 17, ZN + h, note="the net's backdrop: a bounce off the net stops here")
p.guard(34, 17, 38, 23, sides=["+x"])
p.guard(34, 22, 36, 23, sides=["+y"])           # (the cannon's ball flies in over the +y edge at x 36)
p.guard(37, 22, 38, 23, sides=["+y"])
p.guard(34, 17, 35, 18, sides=["-x"])
p.guard(34, 19, 35, 23, sides=["-x"])
p.floor("P", CX + 3, 18, 34, 19, ZN, "the net's apron: one lane, the flag on it, the first trampoline at its end")
# (no rails on the apron: one tile now, and rails there hide the first mat's springs)
p.flag(33, 18, name="flag 0: the apron")
# 3. THE TRAMPOLINES: four 3 x 2 spring mats edge to edge, each 3/4 unit above the last, a staircase up the screen --
# no gap to fall in, but every cell is a spring: the ball is in the air the whole climb and steers between bounces.
# Each mat sits a cell -x of the last (DG), so the climb runs up the screen rather than to its right: straight
# -y, the whole climb is one flight that drifts 7 cells right on the screen and the camera pans inside it (G3)
DG = int(os.environ.get("BTOP_DIAG", 1))     # each mat this many cells -x of the last
MATS = tuple((CX - DG * i, 17 - 2 * i) for i in range(4))
LX = CX - 3 * DG                                  # the last mat's, and the landing's, -x column
for i, (x, y) in enumerate(MATS):
    p.floor("J", x, y, x + 3, y + 2, ZN + 0.75 * i, "trampoline %d" % (i + 1))
    p.float(x, y, x + 3, y + 2, thick=0.5)
    for cx in (x, x + 1, x + 2):
        for cy in (y, y + 1):
            p.spring(cx, cy, SPRING)
p.guard(CX, 17, CX + 1, 19, sides=["-x"])     # the first mat's rail, on the far side; the others have none (a
                                                # rail a mat on the staircase cost 20 masks)
p.floor("T", 22, 7, 32, 9, ZT, "the trampolines' top stage: a walk 2 wide to the teeterboard")
p.floor("T", LX, 9, 32, 11, ZT, "...and its landing over the last mat")
p.float(22, 7, 32, 9, thick=2)
p.float(LX, 9, 32, 11, thick=2)
p.guard(22, 7, 32, 8, sides=["-y"])
p.guard(31, 7, 32, 11, sides=["+x"])
p.guard(22, 8, LX, 9, sides=["+y"])
p.guard(LX, 9, LX + 1, 11, sides=["-x"])
# (no rail on the landing's open edge (30, 10) - (31, 10): one there moved the demo's search and its trampoline
#  climb then panned the Hercules camera in the air, G3; a ball that rolls off there falls back to flag 0)
p.guard(22, 8, 23, 9, sides=["-x"])
# 4. THE TEETERBOARD: a weight see-saw between two stages ------------------------------------------------------
p.seesaw(20, 7, 22, 8, "x", ZT + 0.5, rest="+")
p.floor("H", 17, 7, 20, 8, ZT, "its neck: the teeterboard lands here")
p.guard(17, 7, 20, 8, sides=["-y", "+y"])
# 5. THE TIGHTROPE: the high platform, two pads, three ways over one gap -----------------------------------------
p.floor("H", 8, 7, 17, 8, ZT, "the HIGH PLATFORM, 9 x 2: the three wires' mouths in a row")
p.floor("H", 8, 8, 16, 9, ZT, "...its front row")
p.wall(16, 8, 17, 9, ZT + 0.5, note="a merlon on the front corner: a rail there hid the glass pad beside it")
p.guard(8, 7, 17, 8, sides=["-y"])
p.guard(8, 7, 9, 9, sides=["-x"])
for x0, x1 in ((9, LW), (LW + 1, 15)):
    p.guard(x0, 8, x1, 9, sides=["+y"])
p.flag(16, 7, name="flag 1: the high platform")
p.pad("steel", 8, 7)
p.pad("glass", 15, 8)            # (row 8, the net's mouth: the rubber way along row 7 passes it by)
# the HIGH WIRE: one tile, level, a crosswind blowing -x the length of it
p.floor("E", 8, 9, 9, 19, ZT, "the HIGH WIRE, 1 wide, 10 long")
p.float(8, 9, 9, 19, thick=0.5)
p.blower(8, 9, "-x", (8, 9, 8, 18), WIND, flag=True)
p.ramp("E", "y", 8, 19, 9, 21, ZT, ZL, "the high wire's way down: then a unit's step")
p.float(8, 19, 9, 21, thick=0.5)
# the LOW WIRE: straight off the platform, broken twice - one-tile breaks, each span 3/4 unit up: rubber's Hop and
# "and again" climb it, steel's Hop does not - and then a DROP of 3.5 units to the far platform, which glass does
# not survive
BREEZE = int(os.environ.get("BTOP_BREEZE", 0))
RISE = float(os.environ.get("BTOP_RISE", 0.75))
p.floor("O", LW, 10, LW + 1, 17, ZT + RISE, "the LOW WIRE, span 1: a break off the platform's edge first")
p.floor("O", LW, 18, LW + 1, 21, ZT + 2 * RISE, "span 2: then the drop to the far platform")
if BREEZE:
    p.blower(LW, 11, "-x", (LW, 11, LW, 20), BREEZE, flag=True)
p.float(LW, 10, LW + 1, 21, thick=0.5)
p.pickup("hourglass", LW, 16)
p.glyphs[-1][1]["kind"] = "hourglass"     # (the pen's iso() reads the word protokit's pickup() files as "what")
# the NET: a membrane, a floor for glass alone
p.ramp("Y", "y", 15, 9, 16, 10, ZT, ZL, "down to the net: one tile, the glass pad's")
p.floor("Y", 15, 10, 16, 21, ZL, "the NET: a membrane, 1 wide - the third tightrope")
p.membrane(15, 10, 16, 21)
p.float(15, 9, 16, 21, thick=0.5)
# the far platform, and the one lane off it
p.floor("F", 8, 21, 17, 23, ZF, "the FAR PLATFORM")
p.pad("rubber", 15, 21)                         # where the net comes down: every ball is rubber for the ring
p.guard(8, 21, 9, 23, sides=["-x"])
p.guard(8, 22, 16, 23, sides=["+y"])
p.guard(16, 21, 17, 23, sides=["+x"])
for x0, x1 in ((9, LW), (LW + 1, 15), (16, 17)):
    p.guard(x0, 21, x1, 22, sides=["-y"])
# 6. THE RING OF FIRE: three low hoops in a row, a pop-up spike after each -------------------------------------
p.floor("R", 16, 23, 17, 35, ZF, "the ring of fire: one lane, 12 long")
p.float(16, 23, 17, 35, thick=1)
p.flag(16, 24, name="flag 2: the ring of fire")
HOOPS = (26, 30, 33)     # (no spike in rows 28 - 30: the camera turns there on every run, and a fast ball
                         # skims the back half of a spike's cell - an air the turn would pan, G3)
for y in HOOPS:
    p.archway(16, y, "y")
p.popspikes([(16, y + 1) for y in HOOPS], 128, 64, seed=0, step=96)   # a GREEN WAVE: each row drops 32 steps after the last, the pair's pace
for y0, y1 in zip((23,) + tuple(h + 1 for h in HOOPS), HOOPS + (35,)):
    p.guard(16, y0, 17, y1, sides=["-x", "+x"])
p.floor("F", 15, 35, 18, 38, ZF, "the hoops' landing")
p.guard(15, 35, 18, 38, sides=["-x", "+y"])
p.guard(15, 35, 16, 36, sides=["-y"])
p.guard(17, 35, 18, 36, sides=["-y", "+x"])
p.guard(17, 37, 18, 38, sides=["+x"])
p.flag(17, 36, name="flag 3: the carousel")
# 7. THE CAROUSEL: a 2 x 2 turntable, its one lane round with it ------------------------------------------------
p.floor("C", 18, 36, 21, 37, ZB, "the way to the carousel")
p.guard(18, 36, 21, 37, sides=["-y", "+y"])
p.floor("C", 21, 36, 23, 38, ZB, "the CAROUSEL, 2 x 2")
p.turntable(21, 36, 2, "oo/..")
p.floor("C", 23, 36, 32, 37, ZB, "the ringside: one lane")
p.floor("C", 31, 35, 32, 36, ZB, "the helter-skelter's foot")
p.guard(23, 36, 31, 37, sides=["-y"])
p.guard(31, 35, 32, 36, sides=["-x"])
p.guard(23, 36, 32, 37, sides=["+y"])
p.guard(31, 35, 32, 37, sides=["+x"])
p.flag(25, 36, name="flag 4: the ringside")
# 8. THE FINALE: the centre ring, a drum, up the helter-skelter (the prototype's springboard is gone: BTOP.md 11) -
p.floor("D", 24, 25, 29, 30, ZD, "the CENTRE RING, 5 x 5: a drum")
p.cup(26, 27)
p.exit("EXIT 0: the centre ring")
for x, y in ((25, 26), (27, 26), (25, 28), (27, 28)):
    p.bumper(x, y)
HY = 35 - 2 * (ZD - ZB)                 # the helter-skelter rises half a unit a tile
p.ramp("K", "y", 31, HY, 32, 35, ZD, ZB, "the helter-skelter, up beside the drum")
p.floor("K", 31, 27, 32, HY, ZD, "the balcony at its top")
p.floor("K", 29, 27, 31, 28, ZD, "the plank into the ring, between the bumpers to the cup")
p.float(31, 27, 32, 35, thick=1)
p.float(29, 27, 31, 28, thick=1)
p.guard(31, 27, 32, 35, sides=["+x"])
p.guard(31, 28, 32, 35, sides=["-x"])
p.guard(31, 27, 32, 28, sides=["-y"])
p.guard(29, 27, 31, 28, sides=["-y", "+y"])
p.guard(24, 25, 29, 30, sides=["-x", "-y"])
p.guard(28, 25, 29, 27, sides=["+x"])
p.guard(28, 28, 29, 30, sides=["+x"])
p.guard(24, 29, 29, 30, sides=["+y"])

# THE CELLS NO BALL IS IN (SPEC.md 141.53; LODE.md section 11 is the method): `noocclude` on the void within 3
# cells of the course less the FALL ZONE of every open edge (ZONE_OUT cells out, widening to 2 each side) and
# less the FLIGHTS (the cannon's, the springboard's) and the clocks' tiles. A rail is a wall at every height, so
# no ball is in the void behind one: those masks and records were bytes for a ball that cannot be there
from penkit import DIRV                     # noqa: E402
ZONE_OUT = 4
FLIGHTS = {(x, y) for x in range(34, 39) for y in range(21, 26)}


def noocclude(p, keep):
    floors = set(p.cells)
    railed = p.rail_edges()
    zone = set(keep)
    for (x, y) in floors:
        for side, (a, b) in DIRV.items():
            n = (x + a, y + b)
            if n in floors or n in p.walls or ((x, y), side) in railed:
                continue
            for i in range(0, ZONE_OUT):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    cells = band - floors - set(p.walls) - zone - IDLE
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
    p.comment("the cells no ball is in (BTOP.md section 10): the void no fall reaches")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))


# the cells the tool reports a `noocclude` does NOTHING at (SPEC.md 141.53.1: no ball can be there, or nothing stands
# in front of one there): read off the full compile's `nooc_idle`, and left out so no statement is stale
IDLE = set([(5, 4), (5, 5), (5, 6), (5, 23), (5, 24), (5, 25), (6, 23), (6, 24), (6, 25), (7, 24), (7, 25), (8, 24), (8,
    25), (9, 24), (9, 25), (10, 24), (10, 25), (11, 4), (11, 25), (12, 4), (12, 36), (12, 37), (12, 38), (12, 39),
    (12, 40), (13, 4), (13, 36), (13, 38), (13, 39), (13, 40), (14, 4), (14, 39), (14, 40), (15, 4), (15, 39), (15,
    40), (16, 4), (16, 39), (16, 40), (17, 4), (17, 40), (18, 40), (19, 23), (19, 24), (21, 22), (21, 23), (21, 29),
    (21, 30), (21, 31), (22, 22), (22, 30), (22, 31), (23, 22), (23, 31), (24, 4), (24, 10), (24, 11), (24, 22),
    (25, 4), (25, 10), (25, 11), (25, 22), (25, 40), (26, 4), (26, 11), (26, 12), (26, 13), (26, 14), (26, 15), (26,
    16), (26, 17), (26, 18), (26, 19), (26, 20), (26, 21), (26, 22), (27, 4), (27, 19), (27, 38), (27, 39), (28, 4),
    (28, 38), (28, 39), (29, 4), (29, 38), (29, 39), (30, 4), (30, 23), (30, 38), (30, 39), (31, 4), (31, 23), (31,
    24), (31, 37), (31, 38), (31, 39), (32, 4), (32, 5), (32, 23), (32, 24), (32, 25), (32, 36), (32, 37), (32, 38),
    (32, 39), (33, 4), (33, 5), (33, 6), (33, 7), (33, 8), (33, 25), (33, 26), (33, 27), (33, 31), (33, 32), (33,
    33), (33, 34), (33, 35), (33, 36), (33, 37), (33, 38), (33, 39), (34, 4), (34, 5), (34, 6), (34, 7), (34, 8),
    (34, 31), (34, 32), (34, 33), (34, 34), (34, 35), (34, 36), (34, 37), (34, 38), (34, 39), (35, 32), (35, 33),
    (36, 13), (36, 31), (36, 32), (36, 33), (37, 13), (37, 30), (37, 31), (37, 32), (37, 33), (38, 13), (38, 14),
    (38, 15), (38, 27), (38, 28), (38, 29), (38, 30), (38, 31), (38, 32), (38, 33), (39, 13), (39, 14), (39, 15),
    (39, 16), (39, 17), (39, 18), (39, 19), (39, 20), (39, 21), (39, 22), (39, 23), (39, 24), (39, 25), (39, 26),
    (39, 27), (39, 28), (39, 29), (39, 30), (39, 31), (39, 32), (39, 33), (40, 13), (40, 14), (40, 15), (40, 16),
    (40, 17), (40, 18), (40, 19), (40, 20), (40, 21), (40, 22), (40, 23), (40, 24), (40, 25)])
# (cells no ball reaches since the staircase, the low wire's break and the springboard went)
IDLE |= {(13, 37), (14, 36), (14, 37), (14, 38), (15, 38), (23, 30), (24, 30), (24, 31), (25, 30), (25, 31), (25,
    32), (25, 33), (26, 24), (26, 30), (26, 31), (26, 32), (26, 33), (27, 21), (27, 22), (27, 24), (27, 30), (27,
    31), (27, 32), (27, 33), (28, 30), (28, 32), (28, 33), (29, 28), (29, 29), (29, 30), (29, 31), (29, 32), (29,
    33), (30, 28), (30, 29), (30, 30), (30, 37), (34, 9), (34, 10)}
C4 = tuple(int(v) for v in os.environ.get("BTOP_C4", "31,6").split(","))
CLOCKS = ((35, 30), C4, (8, 6), (22, 26))
noocclude(p, FLIGHTS | set(CLOCKS))

# the clocks: the clock study's pick (btop/CLOCKS.md) is a circus BASS DRUM whose drumroll builds down the
# programme - frames the tool has not got yet (clocks/frames.py, the study's scratch).  They are named here the
# moment tools/bbcourse.py knows them (CLOCKS.md, "Tool support"); until then the tool's own `ball`, which on this
# palette is a red-and-white circus ball and costs less than the default crystal (CLOCKS.md's table)
CLOCK_FRAMES = ("drum0", "drum1", "drum2", "drum3")
INTERIM = ("ball",) * 4


def _frames():
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else INTERIM
    except Exception:
        return INTERIM


_FR = _frames()
p.clock(35, 30, ZM, "the cannon", own_tile=True, frame=_FR[0])
p.clock(C4[0], C4[1], int(os.environ.get("BTOP_C4Z", ZT)), "the top stage", own_tile=True,
        frame=_FR[1])
p.clock(8, 6, ZT, "high platform", own_tile=True, frame=_FR[2])
# (no clock at the hoops: one there shares a screen with the ring's, G10)
p.clock(22, 26, ZD + 2, "ring", own_tile=True, frame=_FR[3])

import art as ART                         # noqa: E402  (the course's art: btop/art.py, ART.md)
p.comment("ART (docs/plans/bonanza-courses/btop/art.py draws the files and places them: btop/ART.md)")
for _ln in ART.lines():
    p.raw(_ln)

MX = float(os.environ.get("BTOP_MX", 31))   # the chain's line across the mats
p.route = [(36.5, 30.5), (36.5, 29.5), (36.5, 28.5), (35.5, 18.5), (33.5, 18.5),
           (MX, 18.5), (MX - 1.5 * DG, 14), (MX - 3 * DG, 9.5), (28 - 2 * DG, 8), (24.5, 7.5), (22.5, 7.5),
           (16.5, 7.5), (15.5, 7.5), (15.5, 8.5), (15.5, 9.5), (15.5, 15), (15.5, 21.5), (16.5, 22.5),
           (16.5, 23.5), (16.5, 24.5), (16.5, 34.5), (16.5, 35.5), (17.5, 36.5), (19, 36.5), (20.5, 36.5), (22, 36.5),
           (24.5, 36.5), (25.5, 36.5), (31.5, 36.5), (31.5, 34), (31.5, 29.5), (31.5, 27.5), (30.5, 27.5), (29.5, 27.5), (26.5, 27.5)]
p.arcs |= {("main", 3), ("main", 6), ("main", 7)}
p.branches["STEEL"] = [(16.5, 7.5), (9.5, 7.5), (8.5, 7.5), (8.5, 8.5), (8.5, 14), (8.5, 21.5), (12.5, 21.5), (15.5, 21.5),
                       (16.5, 22.5)]
p.branches["LOW"] = [(16.5, 7.5), (LW + 0.5, 7.5), (LW + 0.5, 8.5), (LW + 0.75, 11.5), (LW + 0.75, 16.5),
                     (LW + 0.75, 20.5), (LW + 0.5, 21.5), (15.5, 21.5), (16.5, 22.5)]

if __name__ == "__main__":
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "btop.bbc"))
