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

ORIGIN = 480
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
width 128
origin %d
ball rubber
uses archway pickups seesaw spike spring tube turntable wind
palette 2 ground 1
masks banded              # over 256 occluder masks in one table: a table a band (SPEC.md 141.58.62, BTOP.md section 10)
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

# 1. THE MARQUEE: the start, and the archway into the show ------------------------------------------------------
p.floor("M", 34, 30, 39, 33, ZM, "the MARQUEE, 5 x 3: the ring's door at its back")
p.guard(34, 30, 39, 33, sides=["-x", "+x", "+y"])
p.guard(34, 30, 36, 31, sides=["-y"])
p.guard(37, 30, 39, 31, sides=["-y"])
p.start = (36, 31)
p.raw("archway rect 36 29 37 30 along y under 3")
p.uses.add("archway")
# 2. THE HUMAN CANNONBALL: a cannon on the lane, the flight over the void, the safety net -----------------------
p.floor("L", 36, 25, 37, 30, ZM, "the cannon's lane, through the archway")
p.guard(36, 25, 37, 29, sides=["-x", "+x"])
p.tube("launch", (36, 28), (36, 25), extra="speed 0 -384 768 body 2")
p.floor("P", 34, 17, 38, 21, ZN, "the SAFETY NET, 4 x 4: SAND, which takes half a bounce away")
p.surface("sand", 34, 17, 38, 21, (250, 130, 200))
p.ramp("P", "y", 34, 21, 38, 23, ZN, ZN + 1, "the net's lip: rises a unit toward the cannon, so a ball rolls back in")
for x, h in zip(range(34, 38), (4, 5, 5, 4)):
    p.wall(x, 16, x + 1, 17, ZN + h, note="the net's backdrop: a bounce off the net stops here")
p.guard(34, 17, 38, 23, sides=["+x"])
p.guard(34, 22, 36, 23, sides=["+y"])           # (the cannon's ball flies in over the +y edge at x 36)
p.guard(37, 22, 38, 23, sides=["+y"])
p.guard(34, 17, 35, 18, sides=["-x"])
p.guard(34, 19, 35, 23, sides=["-x"])
p.floor("P", 32, 18, 34, 19, ZN, "the net's apron: one lane, the flag on it, the first trampoline at its end")
p.guard(32, 18, 34, 19, sides=["-y", "+y"])
p.flag(33, 18, name="flag 0: the apron")
# 3. THE TRAMPOLINES: four 2 x 2 spring mats edge to edge, each 3/4 unit above the last, straight up the screen -----
# no gap to fall in, but every cell is a spring: the ball is in the air the whole climb and steers between bounces;
# straight, so a ball that keeps its speed takes two mats a bounce
MATS = ((30, 17), (30, 15), (30, 13), (30, 11))
for i, (x, y) in enumerate(MATS):
    p.floor("J", x, y, x + 2, y + 2, ZN + 0.75 * i, "trampoline %d" % (i + 1))
    p.float(x, y, x + 2, y + 2, thick=0.5)
    for cx in (x, x + 1):
        for cy in (y, y + 1):
            p.spring(cx, cy, SPRING)
p.guard(30, 11, 32, 19, sides=["-x", "+x"])      # the chain's rails: a bounce that drifts is turned back
p.floor("T", 22, 6, 32, 11, ZT, "the trampolines' top stage, 10 x 5")
p.float(22, 6, 32, 11, thick=2)
p.guard(22, 6, 32, 7, sides=["-y"])
p.guard(31, 6, 32, 11, sides=["+x"])
p.guard(22, 10, 30, 11, sides=["+y"])
p.guard(22, 6, 23, 7, sides=["-x"])
p.guard(22, 8, 23, 11, sides=["-x"])
# 4. THE TEETERBOARD: a weight see-saw between two stages ------------------------------------------------------
p.seesaw(18, 7, 22, 8, "x", ZT + 1, rest="+")
p.floor("H", 17, 7, 18, 8, ZT, "its neck: the teeterboard lands here")
p.guard(17, 7, 18, 8, sides=["-y", "+y"])
# 5. THE TIGHTROPE: the high platform, two pads, three ways over one gap -----------------------------------------
p.floor("H", 8, 4, 17, 9, ZT, "the HIGH PLATFORM, 9 x 5")
for x in range(8, 17):                 # the BIG TOP's gable behind the platform: a stepped tent roof, at the back
    p.wall(x, 3, x + 1, 4, ZT + 5 - abs(x - 12), note="the big top's gable")
p.guard(8, 4, 9, 9, sides=["-x"])
p.guard(16, 4, 17, 7, sides=["+x"])
p.guard(16, 8, 17, 9, sides=["+x"])
for x0, x1 in ((9, 11), (12, 15), (16, 17)):
    p.guard(x0, 8, x1, 9, sides=["+y"])
p.flag(16, 7, name="flag 1: the high platform")
p.pad("steel", 8, 8)
p.pad("glass", 15, 8)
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
p.floor("O", 11, 9, 12, 13, ZT, "the LOW WIRE, span 1: level with the platform")
p.floor("O", 11, 14, 12, 17, ZT + RISE, "span 2")
p.floor("O", 11, 18, 12, 21, ZT + 2 * RISE, "span 3: then the drop to the far platform")
if BREEZE:
    p.blower(11, 11, "-x", (11, 11, 11, 20), BREEZE, flag=True)
p.float(11, 9, 12, 21, thick=0.5)
p.pickup("hourglass", 11, 16)
# the NET: a membrane, a floor for glass alone
p.ramp("Y", "y", 15, 9, 16, 10, ZT, ZL, "down to the net: one tile, the glass pad's")
p.floor("Y", 14, 10, 17, 21, ZL, "the NET: a membrane, 3 x 11")
p.membrane(14, 10, 17, 21)
p.float(14, 9, 17, 21, thick=0.5)
# the far platform, and the one lane off it
p.floor("F", 8, 21, 17, 23, ZF, "the FAR PLATFORM")
p.guard(8, 21, 9, 23, sides=["-x"])
p.guard(8, 22, 16, 23, sides=["+y"])
p.guard(16, 21, 17, 23, sides=["+x"])
for x0, x1 in ((9, 11), (12, 14)):
    p.guard(x0, 21, x1, 22, sides=["-y"])
# 6. THE RING OF FIRE: three low hoops in a row, a pop-up spike after each -------------------------------------
p.floor("R", 16, 23, 17, 35, ZF, "the ring of fire: one lane, 12 long")
p.float(16, 23, 17, 35, thick=1)
p.pad("rubber", 16, 23)
p.flag(16, 24, name="flag 2: the ring of fire")
HOOPS = (26, 29, 32)
for y in HOOPS:
    p.archway(16, y, "y")
p.popspikes([(16, y + 1) for y in HOOPS], 128, 64, seed=0, step=96)   # a GREEN WAVE: each row drops 32 steps after the last, the pair's pace
for y0, y1 in ((23, 26), (27, 29), (30, 32), (33, 35)):
    p.guard(16, y0, 17, y1, sides=["-x", "+x"])
p.floor("F", 15, 35, 18, 38, ZF, "the hoops' landing")
p.guard(15, 35, 18, 38, sides=["-x", "+y"])
p.guard(15, 35, 16, 36, sides=["-y"])
p.guard(17, 35, 18, 36, sides=["-y", "+x"])
p.guard(17, 37, 18, 38, sides=["+x"])
p.flag(17, 36, name="flag 3: the carousel")
# 7. THE CAROUSEL: a 3 x 3 turntable --------------------------------------------------------------------------
p.floor("C", 18, 36, 20, 37, ZB, "the way to the carousel")
p.guard(18, 36, 20, 37, sides=["-y", "+y"])
p.floor("C", 20, 35, 21, 38, ZB)
p.floor("C", 21, 35, 24, 38, ZB, "the CAROUSEL, 3 x 3")
p.turntable(21, 35, 3, "o.o/ooo/...")
p.floor("C", 24, 35, 32, 38, ZB, "the ringside")
p.guard(20, 35, 21, 36, sides=["-x"])          # (the ramp comes in at row 36)
p.guard(20, 37, 21, 38, sides=["-x"])
p.guard(24, 37, 32, 38, sides=["+y"])
p.guard(31, 35, 32, 38, sides=["+x"])
p.flag(25, 36, name="flag 4: the ringside")
# 8. THE FINALE: the centre ring, a drum; the springboard for the bold, the helter-skelter for the rest ----------
p.floor("D", 23, 24, 30, 31, ZD, "the CENTRE RING, 7 x 7: a drum")
p.cut(23, 24, "up")
p.cut(23, 30, "left")
p.cut(29, 30, "down")
for r in ((24, 25, 29, 26), (24, 29, 29, 30), (24, 26, 25, 29), (28, 26, 29, 29)):
    p.surface("sand", *r, (235, 215, 140))     # the sawdust ring round the cup
p.cup(26, 27)
p.exit("EXIT 0: the centre ring")
for x, y in ((25, 26), (27, 26), (25, 28), (27, 28)):
    p.bumper(x, y)
p.floor("D", 26, 33, 27, 35, ZB, "the springboard")
p.guard(26, 33, 27, 35, sides=["-x", "+x"])
p.spring(26, 33, 640)
HY = 35 - 2 * (ZD - ZB)                 # the helter-skelter rises half a unit a tile
p.ramp("K", "y", 31, HY, 32, 35, ZD, ZB, "the helter-skelter, up beside the drum")
p.floor("K", 31, 27, 32, HY, ZD, "the balcony at its top")
p.floor("K", 30, 27, 31, 28, ZD, "the plank into the ring, between the bumpers to the cup")
p.float(31, 27, 32, 35, thick=1)
p.float(30, 27, 31, 28, thick=1)
p.guard(31, 27, 32, 35, sides=["+x"])
p.guard(31, 28, 32, 35, sides=["-x"])
p.guard(31, 27, 32, 28, sides=["-y"])
p.guard(30, 27, 31, 28, sides=["-y", "+y"])
p.guard(23, 24, 30, 31, sides=["-x", "-y"])
p.guard(29, 24, 30, 27, sides=["+x"])
p.guard(29, 28, 30, 31, sides=["+x"])
p.guard(23, 30, 26, 31, sides=["+y"])
p.guard(27, 30, 30, 31, sides=["+y"])

p.clock(38, 32, ZM, "marquee")
p.clock(16, 4, ZT, "high platform")
# (no clock at the hoops: one there shares a screen with the ring's, G10)
p.clock(22, 27, ZD + 2, "ring", own_tile=True)

p.route = [(36.5, 31.5), (36.5, 29.5), (36.5, 28.5), (35.5, 18.5), (33.5, 18.5),
           (31.5, 18.5), (31.5, 14), (31.5, 9.5), (28, 8.5), (24.5, 7.5), (22.5, 7.5),
           (16.5, 7.5), (15.5, 7.5), (15.5, 8.5), (15.5, 9.5), (15.5, 15), (15.5, 21.5), (16.5, 22.5),
           (16.5, 23.5), (16.5, 24.5), (16.5, 34.5), (16.5, 35.5), (17.5, 36.5), (19, 36.5), (20.5, 36.5),
           (24.5, 36.5), (25.5, 36.5), (31.5, 36.5), (31.5, 34), (31.5, 29.5), (31.5, 27.5), (30.5, 27.5), (29.5, 27.5), (26.5, 27.5)]
p.arcs |= {("main", 3), ("main", 6), ("main", 7)}
p.branches["STEEL"] = [(16.5, 7.5), (9.5, 7.5), (8.5, 8.5), (8.5, 14), (8.5, 21.5), (12.5, 22.5), (16.5, 22.5)]
p.branches["LOW"] = [(16.5, 7.5), (11.5, 7.5), (11.5, 8.5), (11.75, 11.5), (11.75, 16.5), (11.75, 20.5), (11.5, 21.5),
                     (16.5, 22.5)]           # (upwind of the middle: the breeze blows -x)
p.branches["LEAP"] = [(25.5, 36.5), (26.5, 35.5), (26.5, 33.5), (26.5, 29.5), (26.5, 27.5)]

if __name__ == "__main__":
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "btop.bbc"))
