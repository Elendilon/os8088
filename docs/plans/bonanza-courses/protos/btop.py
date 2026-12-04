#!/usr/bin/env python3
"""PROTOTYPE 2, THE BIG TOP (BTOP): a circus, its programme of acts laid round the centre ring.  MEDIUM, one exit.

The idea: every act uses ONE prop the way a circus would, and the acts stand in an oval round the centre ring
(a tall drum, the king pole at its back corner), so the whole picture is a big top seen from above.  In at the marquee,
fired by the CANNON into the safety net, up the TRAMPOLINES, over the TEETERBOARD - and then the signature act,
the TIGHTROPE: three ways over one gap, side by side, one for each ball.  Down through the RING OF FIRE and
over the CAROUSEL to the finale, the helter-skelter round the drum to the cup.

    python3 btop.py --size        # btop.bbc, btop.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

p = Proto("BTOP", "The Big Top", "MEDIUM",
          "A circus of acts round the centre ring: cannon, trampolines, teeterboard - and a tightrope each ball walks its own way.",
          ["rubber", "steel", "glass"], palette="2 ground 1", medals=(60, 75))
STAGE, MAT, WIRE, DRUM, POLE, RAMP = (225, 90, 90), (250, 130, 200), (240, 240, 250), (235, 200, 110), (250, 250, 250), (205, 150, 95)
for s, c in (("M", STAGE), ("N", MAT), ("T", STAGE), ("H", STAGE), ("W", WIRE), ("F", STAGE), ("L", RAMP), ("D", DRUM),
             ("R", RAMP)):
    p.col(s, c)

ZM, ZN = 2, 4                       # the marquee and the cannon's lane; the safety net
ZT = 7                              # the trampolines' top stage, the teeterboard's two ends and the HIGH PLATFORM
ZL = 6                              # the low wire, the glass net, the far platform and the ring of fire
ZB = 5                              # the carousel and the ringside
ZD = 8                              # the centre ring: a drum


def hoop(x, y, along):
    """a low archway whose legs HANG (3 units: down to the lane), so it reads as a hoop and hides one cell"""
    p.archway(x, y, along)
    for a, b in (((0, -1), (0, 1)) if along == "x" else ((-1, 0), (1, 0))):
        p.floats.append("float tile %d %d thick 3" % (x + a, y + b))


# 1. THE MARQUEE: the start, and the archway into the show -------------------------------------------------
p.floor("M", 34, 33, 39, 38, ZM, "the MARQUEE, 5 x 5")
p.octa(34, 33, 39, 38)
p.start = (36, 36)
p.floor("L", 36, 29, 38, 33, ZM, "the way in, 2 wide")
p.uses.add("archway")
p.raw("archway rect 36 32 38 33 along y under 3")
# 2. THE HUMAN CANNONBALL: a cannon on the lane, the flight over the void, the safety net ------------------
p.floor("L", 36, 25, 37, 29, ZM, "the cannon's lane")
p.tube("launch", (36, 28), (36, 25), extra="speed 0 -384 768 body 2")
p.floor("N", 34, 17, 38, 22, ZN, "the SAFETY NET's stage, 4 x 5")
p.bounce(34, 17, 38, 22)
for x, h in zip(range(34, 38), (4, 5, 5, 4)):
    p.wall(x, 16, x + 1, 17, ZN + h, note="the net's backdrop: a bounce off the net stops here")
p.guard(34, 17, 38, 22, sides=["+x"])
p.floor("N", 33, 17, 34, 20, ZN, "the net's apron")
p.flag(33, 18, name="flag 0: the net")
# 3. THE TRAMPOLINES: five mats over the open, each half a unit up, a staircase up the screen ---------------
MATS = ((30, 17), (30, 14), (27, 14), (27, 11), (24, 11))
for i, (x, y) in enumerate(MATS):
    p.floor("N", x, y, x + 2, y + 2, ZN + 0.5 * (i + 1), "trampoline %d" % (i + 1))
    p.bounce(x, y, x + 2, y + 2)
    p.float(x, y, x + 2, y + 2, thick=0.5)
p.floor("T", 22, 6, 26, 10, ZT, "the trampolines' top stage, 4 x 4")
p.float(22, 6, 26, 10, thick=2)
# 4. THE TEETERBOARD: a weight see-saw between two stages --------------------------------------------------
p.seesaw(18, 7, 22, 8, "x", ZT + 1, rest="+")
# 5. THE TIGHTROPE: the high platform, three pads, three ways over one gap ---------------------------------
p.floor("H", 8, 4, 17, 9, ZT, "the HIGH PLATFORM, 9 x 5")
p.floor("H", 17, 7, 18, 8, ZT, "its neck: the teeterboard lands here")
for x in range(8, 17):                 # the BIG TOP's gable behind the platform: a stepped tent roof, at the back
    p.wall(x, 3, x + 1, 4, ZT + 5 - abs(x - 12), note="the big top's gable")
p.flag(16, 7, name="flag 1: the high platform")
p.pad("steel", 8, 8)
p.pad("glass", 15, 8)
Y0, Y1 = 9, 21                      # the gap: the wires run y = 9 .. 20
# the HIGH WIRE: one tile, level, a hard crosswind
p.floor("W", 8, Y0, 9, Y1, ZT, "the HIGH WIRE, 1 wide, 12 long")
p.float(8, Y0, 9, Y1, thick=0.5)
p.blower(8, Y0, "-x", (8, Y0, 8, Y1 - 1), 10, flag=True)
p.ramp("W", "y", 8, Y1, 9, Y1 + 2, ZT, ZL, "the high wire's way down")
p.floor("F", 8, Y1 + 2, 10, Y1 + 3, ZL, "...and its landing")
# the LOW WIRE: no wind, two one-tile gaps
p.ramp("W", "y", 11, Y0, 12, Y0 + 1, ZT, ZL, "down onto the low wire")
p.floor("W", 11, Y0 + 1, 12, Y0 + 4, ZL, "the LOW WIRE")
p.floor("W", 11, Y0 + 5, 12, Y0 + 8, ZL)
p.floor("W", 11, Y0 + 9, 12, Y1, ZL)
p.float(11, Y0, 12, Y1, thick=0.5)
p.uses.add("pickups")              # (the kit's pickup() trips on its own glyph: the statement, raw)
p.raw("prop hourglass 11 %d" % (Y0 + 6))
# the NET: a membrane, a floor for glass alone
p.ramp("W", "y", 14, Y0, 17, Y0 + 2, ZT, ZL, "down to the net")
p.floor("W", 14, Y0 + 2, 17, Y1, ZL, "the NET: a membrane")
p.membrane(14, Y0 + 2, 17, Y1)
p.float(14, Y0, 17, Y1, thick=0.5)
# the far platform, and the one lane off it
p.floor("F", 9, Y1, 17, Y1 + 2, ZL, "the FAR PLATFORM")
p.flag(16, Y1 + 1, name="flag 2: the ring of fire")
# 6. THE RING OF FIRE: three low hoops in a row, a pop-up spike after each ----------------------------------
YH = Y1 + 2                         # 23
p.floor("L", 16, YH, 17, YH + 12, ZL, "the ring of fire: one lane, 12 long")
p.float(16, YH, 17, YH + 12, thick=1)
p.pad("rubber", 16, YH)
for i in range(3):
    hoop(16, YH + 2 + 4 * i, "y")
p.popspikes([(16, YH + 3 + 4 * i) for i in range(3)], 128, 64, seed=0, step=48)
p.floor("F", 15, 35, 18, 38, ZL, "the hoops' landing")
p.flag(17, 36, name="flag 3: the carousel")
# 7. THE CAROUSEL: a 3 x 3 turntable ----------------------------------------------------------------------
p.ramp("L", "x", 18, 36, 20, 37, ZL, ZB, "down to the carousel")
p.floor("F", 20, 35, 21, 38, ZB)
p.floor("F", 21, 35, 24, 38, ZB, "the CAROUSEL, 3 x 3")
p.turntable(21, 35, 3, "ooo/.oo/...")
p.floor("F", 24, 35, 31, 38, ZB, "the ringside")
# 8. THE FINALE: the centre ring, a drum; a spring for the bold, the helter-skelter for the rest ------------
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
p.floor("D", 31, 22, 32, 23, ZD + 7, "the KING POLE: a lone pillar at the balcony's back corner, the finish clock on its top")
p.floor("F", 26, 33, 27, 35, ZB, "the springboard")
p.spring(26, 33, 640)
p.flag(30, 35, name="flag 4: the helter-skelter")
p.ramp("R", "y", 30, 29, 31, 35, ZD, ZB, "the helter-skelter, up the drum's side")
p.floor("R", 30, 23, 31, 29, ZD, "the balcony, level with the ring")
p.floor("R", 25, 23, 30, 24, ZD, "...and round the back")
p.float(30, 23, 31, 35, thick=1)
p.float(25, 23, 30, 24, thick=1)
p.guard(30, 23, 31, 35, sides=["+x"])
p.guard(25, 23, 31, 24, sides=["-y"])

p.clock(34, 35, ZM, "marquee")
p.clock(16, 4, ZT, "high platform")
p.clock(15, 37, ZL, "hoops")
p.clock(31, 22, ZD + 7, "ring")

p.route = [(36.5, 36.5), (37, 33), (37, 30), (36.5, 28.5), (36.5, 25.5), (36.5, 20), (34.5, 18.5), (33.5, 18.5),
           (31, 18), (31, 15), (28, 15), (28, 12), (25, 12), (25, 9), (24, 7.5), (22.5, 7.5), (18.5, 7.5), (16.5, 7.5),
           (11.5, 7.5), (11.5, 9.5), (11.5, 12.5), (11.5, 14.5), (11.5, 16.5), (11.5, 18.5), (11.5, 21.5), (16.5, 22.5),
           (16.5, 34.5), (16.5, 36.5), (18, 36.5), (20.5, 36.5), (24.5, 36.5), (30.5, 36.5), (30.5, 29),
           (30.5, 23.5), (26.5, 23.5), (26.5, 27.5)]
p.arcs |= {("main", 5), ("main", 8), ("main", 9), ("main", 10), ("main", 11), ("main", 12), ("main", 13),
           ("main", 21), ("main", 23)}
p.branches["STEEL"] = [(11.5, 7.5), (8.5, 8.5), (8.5, 21), (8.5, 23.5), (9.5, 23.5), (10.5, 22.5), (16.5, 22.5)]
p.branches["GLASS"] = [(16.5, 7.5), (15.5, 8.5), (15.5, 21), (16.5, 22.5)]
p.branches["LEAP"] = [(26.5, 36), (26.5, 33.5), (26.5, 29.5), (26.5, 27.5)]
p.arcs |= {("LEAP", 2)}

p.beat(37.5, 30.5, "The marquee", "Three tiles of roll room, then in under the archway. The show is a ring: every "
       "act stands round the centre drum, in view from the first second.")
p.beat(36.5, 26.5, "The human cannonball", "Roll into the breech. The cannon throws the ball six tiles over the void "
       "into the SAFETY NET: a trampoline floor, so it lands bouncing, with a backdrop to stop it. A flag on the apron.",
       z=ZM + 2.5)
p.beat(29.5, 15, "The trampolines", "Five bouncy mats over nothing, a tile apart and half a unit up each time, "
       "zigzagging up the screen. Rubber's act: Hop at the bounce and it climbs.", z=ZN + 2)
p.beat(20, 7.5, "The teeterboard", "A see-saw between two stages, its far end in the air. Roll up it: past the pivot "
       "the ball's weight tips it down onto the high platform.", z=ZT + 2)
p.beat(8.5, 14.5, "The tightrope: the HIGH WIRE", "Three ways over one gap, side by side, a pad at the mouth of two. "
       "STEEL takes this one: a tile wide, 12 long, in a steady crosswind it leans into. Rubber and glass are blown off.",
       z=ZT + 1)
p.beat(11.5, 15.5, "The LOW WIRE", "No wind, but the wire is broken twice. RUBBER (the ball you arrive as) hops the "
       "two one-tile gaps; steel cannot. An hourglass on the middle span pays for the nerve.")
p.beat(15.5, 15.5, "The NET", "A membrane: a floor for GLASS, thin air for the others. Broad and level - the easy "
       "walk, for the ball that must not fall. A rubber pad on the one lane off the far platform ends all three.")
p.beat(16.5, 30.5, "The ring of fire", "Three low hoops in a row, pop-up spikes after each. Under a hoop the ball "
       "cannot Hop, so the spikes are timed, not jumped.", z=ZL + 3.5)
p.beat(22.5, 36.5, "The carousel", "A 3 x 3 turntable, a quarter turn a second: step on, ride the pivot round, step "
       "off onto the ringside.", z=ZB + 1.5)
p.beat(30.5, 31.5, "The finale", "Up the helter-skelter round the drum and in from the back - or off the springboard "
       "straight onto it. The cup sits in a sawdust ring (sand), four juggler's clubs (bumpers) round it; the king "
       "pole, at the balcony's back corner, carries the finish clock.", z=ZD)

if __name__ == "__main__":
    p.build()
