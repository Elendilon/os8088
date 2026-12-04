#!/usr/bin/env python3
"""PROTOTYPE 6, SUGAR RUSH (CANDY): a FLOW course through a sweet shop.  MEDIUM, rubber only, one exit.

The idea: the ball is a GUMBALL and every sweet passes it on to the next with its speed intact - out of the
gumball machine's chute, down the spiral, over the gumdrops, along the jelly trampolines, through the lollipop
bumpers, round the liquorice whip (a banked half-pipe), across the chocolate river (float it or hop the
marshmallows), up the candy-cane boost run and its jump, and up the three tiers of the cake to the cherry.

    python3 candy.py [--size]      # candy.bbc, candy.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

p = Proto("CANDY", "Sugar Rush", "MEDIUM",
          "You are the gumball: out of the machine, over gumdrops and jellies, round the liquorice whip, up the cake to the cherry.",
          ["rubber"], palette=os.environ.get("CANDY_PAL", "1 ground 1"), medals=(55, 70))
p.float_all(0, 0, 60, 60)


def dome(x0, y0, x1, y1, z, h):
    """an AREA hump (SPEC.md 141.44.10): a round dome on a square of cells"""
    p.raw("hump rect %d %d %d %d %g height %d" % (x0, y0, x1, y1, z, h))
    p.g("hump", at=(x0 + 1, y0 + 1), z=z, along=None, n=0, h=h)


def tier(sec, x0, y0, x1, y1, z):
    """a cake TIER: the square's four corners diagonal halves at its own height, over whatever is below"""
    p.floor(sec, x0 + 1, y0, x1 - 1, y1, z)
    p.floor(sec, x0, y0 + 1, x1, y1 - 1, z)
    p.half(sec, "down", x0, y0, z)
    p.half(sec, "left", x1 - 1, y0, z)
    p.half(sec, "right", x0, y1 - 1, z)
    p.half(sec, "up", x1 - 1, y1 - 1, z)


# 1. THE GUMBALL MACHINE: a tall tower, the start in its globe, the chute in its face ----------------------
ZG, ZT = 20, 16                     # the globe's floor; the tray under the chute's mouth
FOOT = 7                            # where the tower's faces stop
p.floor("M", 10, 4, 13, 7, ZG, "the GLOBE: the start, inside the machine")
p.float(10, 4, 13, 7, thick=ZG - FOOT)
p.guard(10, 4, 13, 7, sides=["+y", "+x"])
for x0, y0, x1, y1, z in ((9, 3, 10, 4, ZG + 5), (9, 4, 10, 6, ZG + 4), (9, 6, 10, 7, ZG + 2.5),
                          (10, 3, 12, 4, ZG + 4), (12, 3, 13, 4, ZG + 2.5)):
    p.wall(x0, y0, x1, y1, z, thick=z - FOOT, note="the machine's domed back")
p.start = (10, 5)
p.tube("drop", (12, 5), (14, 5), extra="out +x height 2 body %g" % (ZG + 0.5))
p.float(13, 5, 14, 6, thick=ZG + 0.5 - FOOT)
p.floor("S", 14, 5, 15, 7, ZT, "the tray under the mouth")
p.surface("sand", 14, 5, 15, 7, (240, 240, 250))
p.float(14, 5, 15, 7, thick=ZT - FOOT)
# the SPIRAL: three ramps round a square, 7 units down
p.ramp("S", "x", 15, 5, 19, 7, ZT, ZT - 2, "the spiral, leg 1")
p.floor("S", 19, 5, 21, 7, ZT - 2)
p.ramp("S", "y", 19, 7, 21, 11, ZT - 2, ZT - 4, "leg 2")
p.floor("S", 19, 11, 21, 13, ZT - 4)
p.ramp("S", "x", 13, 11, 19, 13, ZT - 7, ZT - 4, "leg 3, back under the machine")
p.guard(15, 5, 21, 6, sides=["-y"])
p.guard(20, 5, 21, 13, sides=["+x"])
p.guard(13, 12, 21, 13, sides=["+y"])

# 2. THE GUMDROPS: three domes on the counter in front of the machine --------------------------------------
ZC = ZT - 7                         # 9: the counter
p.floor("G", 3, 8, 13, 16, ZC, "the COUNTER, 10 x 8")
p.float(3, 8, 13, 16, thick=2)
dome(10, 9, 13, 12, ZC, 17)
dome(7, 12, 10, 15, ZC, 17)
dome(4, 9, 7, 12, ZC, 17)
p.guard(3, 8, 13, 9, sides=["-y"])
p.guard(3, 8, 4, 16, sides=["-x"])
p.guard(3, 15, 5, 16, sides=["+y"])
p.guard(6, 15, 13, 16, sides=["+y"])

# 3. THE JELLIES: a spring bed, three trampolines over nothing, a sugared landing ---------------------------
p.floor("G", 5, 16, 6, 19, ZC, "the neck: one lane, the flag")
p.floor("G", 4, 19, 6, 22, ZC, "the spring bed")
p.float(4, 16, 6, 22, thick=2)
p.flag(5, 17, name="flag 0")
for y in (19, 20, 21):
    p.spring(5, y, 640)
for x0, z in ((7, ZC + 1.5), (11, ZC + 2.5), (15, ZC + 1)):
    p.floor("J", x0, 19, x0 + 3, 22, z, "a JELLY: a trampoline")
    p.bounce(x0, 19, x0 + 3, 22)
    p.float(x0, 19, x0 + 3, 22, thick=1)
# the LIQUORICE LACE: one tile wide, under the jellies' front edge - the slow way round, and their net
p.floor("G", 5, 22, 6, 24, ZC, "the lace")
p.floor("G", 6, 23, 19, 24, ZC)
p.float(5, 22, 19, 24, thick=1)
ZL = ZC - 0.5                       # 8.5
p.floor("L", 19, 18, 25, 24, ZL, "the landing")
p.surface("sand", 19, 19, 22, 22, (240, 240, 250))

# 4. THE LOLLIPOP FOREST: bumpers on three shallow terraces -------------------------------------------------
p.ramp("L", "x", 25, 18, 26, 24, ZL, ZL - 0.5)
p.floor("L", 26, 18, 29, 24, ZL - 0.5)
p.ramp("L", "x", 29, 18, 30, 24, ZL - 0.5, ZL - 1)
p.floor("L", 30, 18, 33, 24, ZL - 1)
p.ramp("L", "x", 33, 18, 34, 24, ZL - 1, ZL - 1.5)
ZF = ZL - 1.5                       # 7
p.floor("L", 34, 18, 37, 24, ZF, "the forest's foot: the whip's mouth in its front edge")
p.wall(37, 18, 38, 24, ZF + 1, bounce=True, note="a bumper wall")
for x, y in ((26, 19), (27, 22), (28, 20), (30, 18), (31, 22), (32, 20), (35, 19)):
    p.bumper(x, y)
p.guard(19, 18, 37, 19, sides=["-y"])
p.guard(19, 23, 34, 24, sides=["+y"])
p.flag(35, 21, name="flag 1")
for x in (34, 35):
    for y in (22, 23):
        p.boost(x, y, "+y")

# 5. THE LIQUORICE WHIP: one banked chute, an S, 3 units down ------------------------------------------------
ZR = ZF - 3                         # 4: the river
p.chute(2, "bank", 8, [(35, 24, ZF), (35, 28, ZF - 1), (28, 28, ZF - 1), (28, 32, ZR)])

# 6. THE CHOCOLATE RIVER: float it, or hop the marshmallows -------------------------------------------------
p.floor("R", 26, 32, 30, 34, ZR, "the near bank")
for y in (34, 36, 38):
    p.water(26, y, 30, y + 1, ZR, ZR - 2.5, extra="ripple 27 %d" % y if y == 36 else "")
for y in (35, 37):
    p.water(26, y, 28, y + 1, ZR, ZR - 2.5)
    p.water(29, y, 30, y + 1, ZR, ZR - 2.5)
    p.floor("W", 28, y, 29, y + 1, ZR + 0.75, "a MARSHMALLOW")
p.wall(25, 34, 26, 39, ZR + 0.5, note="the river's banks")
p.wall(30, 34, 31, 39, ZR + 0.5)
p.floor("R", 25, 39, 31, 42, ZR, "the far bank")
p.flag(29, 40, name="flag 2")

# 7. CANDY CANES: a boost run, a ramp, a jump onto icing sugar ----------------------------------------------
p.floor("K", 31, 40, 34, 42, ZR, "the candy-cane run")
for x in (31, 32, 33):
    for y in (40, 41):
        p.boost(x, y, "+x")
p.ramp("K", "x", 34, 40, 36, 42, ZR, ZR + 1, "the lip")
ZI = ZR - 2                         # 2: the icing
p.floor("I", 39, 39, 46, 45, ZI, "the icing: where the jump comes down")
p.surface("sand", 39, 39, 42, 43, (240, 240, 250))

# 8. THE CAKE: three tiers, a spring's throw each, candles round the top, the cherry ------------------------
p.floor("C", 38, 30, 47, 39, ZI + 2, "the CAKE's bottom tier, 9 x 9")
p.octa(38, 30, 47, 39)
tier("C", 39, 31, 46, 38, ZI + 4)
tier("C", 40, 32, 45, 37, ZI + 6)
p.spring(42, 39, 512)
p.spring(46, 34, 512)
p.spring(43, 37, 512)
p.flag(44, 37, name="flag 3")
p.popspikes([(41, 33), (42, 33), (43, 33), (43, 34), (43, 35), (42, 35), (41, 35), (41, 34)], 128, 48, seed=0, step=16)
p.cup(42, 34)
p.exit("EXIT 0: the cherry")

p.clock(10, 6, ZG, "machine")
p.clock(19, 18, ZL, "landing")
p.clock(25, 41, ZR, "river")
p.clock(49, 32, ZI + 3, "cake", own_tile=True)

p.route = [(10.5, 5.5), (12.5, 5.5), (14.5, 5.5), (19, 6), (20, 6.2), (20, 11), (20, 12), (19, 12), (13, 12),
           (12.4, 12.6), (10.4, 13.2), (8.5, 11.2), (6.6, 12.8), (5.5, 14), (5.5, 16), (5.5, 18.5), (5.5, 20.5),
           (8.5, 20.5), (12.5, 20.5), (16.5, 20.5), (20.5, 20.5),
           (25.5, 20.5), (27.5, 21), (29.5, 19.3), (31.5, 21), (33.5, 19.6), (35, 21), (35, 23.5),
           (35, 24), (35, 27.3), (34.3, 28), (28.7, 28), (28, 28.7), (28, 31.5), (28.5, 33.5),
           (28.5, 35.5), (28.5, 37.5), (28.5, 39.5), (29.5, 41), (31, 41), (36, 41), (39.7, 41),
           (42.5, 41.5), (42.5, 39.5), (42.5, 38.5), (45.6, 38.4), (46.5, 37.5), (46.5, 34.5), (45.5, 34.5),
           (45.5, 36.6), (44.6, 37.5), (43.5, 37.5), (43.5, 36.4), (43.4, 35.5), (42.5, 34.5)]
p.branches["LACE"] = [(5.5, 20.5), (5.5, 23.5), (19.5, 23.5), (21.5, 21.5)]
p.arcs |= {("main", i) for i in (2, 17, 18, 19, 20, 35, 36, 37, 41, 44, 48, 52)}

p.beat(11.5, 5.5, "The gumball machine", "The start is in the globe at the top of the tower. Turn the handle - roll "
       "into the hole - and the ball drops out of the chute in the machine's face onto its sugared tray.", z=ZG)
p.beat(20, 9, "The spiral", "Three railed ramps round a square, seven units down to the counter. Let it run: "
       "this is where the course's speed comes from.")
p.beat(8.5, 10.5, "The gumdrops", "Three domes, two units tall, on the counter in front of the machine. Pump over "
       "their crests or slalom between them: both lines keep the spiral's speed.")
p.beat(12.5, 20.5, "The jellies", "A flag, then the spring bed throws the ball onto three jelly trampolines over "
       "nothing, rising then falling. Steer each bounce onto the next: every landing is in view, the last one sand. Lose the rhythm and the liquorice lace below is the slow way round: a walk, not a death.", z=ZC + 4)
p.beat(30, 20.5, "The lollipop forest", "Seven bumpers on three shallow terraces and a bumper wall at the foot: "
       "pinball without flippers. Any line through works; the drain is the boost pads in the front corner.")
p.beat(31.5, 28, "The liquorice whip", "Four boost pads fire the ball into one long banked chute, an S three units "
       "down over nothing. Ride high on the banks and it comes out faster than it went in.")
p.beat(28.5, 36.5, "The chocolate river", "The whip throws the ball at the river. It floats across, slowly - or "
       "hop the two marshmallows and cross dry with the speed kept. A miss is a swim, not a fall.", z=ZR + 1.5)
p.beat(37.5, 41, "Candy canes", "Six striped boost pads and a lip: a three-tile jump onto the icing sugar (sand), "
       "which stops the ball dead at the foot of the cake.", z=ZR + 2)
p.beat(46.5, 36, "The cake", "Three tiers, a spring up each, round the cake as it climbs. Eight candles circle "
       "the cherry and pop up in a wave that runs round it: step in behind the wave, and turn into the cup.", z=ZI + 3)

if __name__ == "__main__":
    p.build()
