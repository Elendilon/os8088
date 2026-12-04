#!/usr/bin/env python3
"""PROTOTYPE 14, THUNDER FLUME (FLUME): a log flume taken at speed.  HARD, rubber only, one exit.

The idea: BRAKING IS THE MISTAKE.  A lift raises the ball up a timber tower; from the top it is one long
descent on trestles over a canyon - a banked flume with a hairpin, a straight of boost pads between rocks, a
BROKEN TRESTLE to jump (three tiles: rubber clears it only at full pace and only because the far side is lower),
two SLUICES (timed drawbridges, out of step) read from above and taken on the run - then the WHIRLPOOL swallows
the ball (a drop tube whose pads floor the bowl's hole), the rock carries it, and it falls out of the cliff as
the WATERFALL into the plunge pool.  Down the log jam (three falls, pop-up spikes in a wave under each) and
through the SAWMILL's blades to the dock.

The timber is FLOATED decks on grounded piers (deck()), so the trestles show their legs and the canyon shows
between them.  The lift's slab is a sprite: the still picture shows its shaft, not the slab.

    python3 flume.py [--size]        # flume.bbc, flume.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

p = Proto("FLUME", "Thunder Flume", "HARD",
          "A log flume taken at speed: up the lift tower, then one long descent where braking is the mistake.",
          ["rubber"], palette=os.environ.get("FLUME_PAL", "0 dim ground 1"), medals=(55, 70))

ZS, ZT = 17, 25                     # the station, the top of the lift
ZC = 21                             # the flume's lip where the first drop ends
ZR = 14                             # the rapids
ZL = 12                             # the far side of the broken trestle, the sluices, the whirlpool's terrace
ZW, ZB = 4, 1                       # the plunge pool's top and bed
ZD = 1                              # the dock
BSTYLE = "picket"                   # the sluices: slatted timber
TH = 1                              # a trestle deck's thickness


def deck(x0, y0, x1, y1, piers=()):
    """FLOAT the rect a thin timber deck, but for its PIERS: cells left grounded (a trestle's legs)"""
    piers = set(piers)
    for y in range(y0, y1):
        x = x0
        while x < x1:
            if (x, y) in piers:
                x += 1
                continue
            e = x
            while e < x1 and (e, y) not in piers:
                e += 1
            p.float(x, y, e, y + 1, thick=TH)
            x = e


# 1. THE STATION and THE LIFT HILL ---------------------------------------------------------------------------
p.floor("S", 7, 12, 12, 16, ZS, "the STATION, 5 x 4")
p.guard(7, 12, 12, 16, sides=["-x", "+x", "+y"])
p.start = (9, 14)
p.lines.append("prop platform 9 11 8 period 256 dwell 16")
p.g("lift", at=(9, 11), rise=8, z=ZS)
p.floor("T", 8, 8, 12, 11, ZT, "the TOP of the lift hill, 4 x 3")
p.guard(8, 8, 9, 11, sides=["-x"])
p.wall(8, 7, 9, 8, ZT + 5, note="the headframe's posts and its beam")
p.wall(11, 7, 12, 8, ZT + 5)
p.wall(9, 7, 11, 8, ZT + 5, thick=1)
p.flag(9, 10, name="flag 0: the top")
# 2. THE FIRST DROP and THE FLUME ----------------------------------------------------------------------------
p.ramp("T", "x", 12, 9, 16, 11, ZT, ZC, "the FIRST DROP: 4 units in 4 tiles")
p.chute(2, "bank", 8, [(16, 10, ZC), (28, 10, 16), (28, 14, 15), (18, 14, 15), (18, 18, ZR)])
# 3. THE RAPIDS ------------------------------------------------------------------------------------------------
p.floor("R", 16, 18, 27, 21, ZR, "the RAPIDS, 12 x 3")
p.floor("R", 27, 19, 28, 20, ZR, "...and where the deck broke: a splintered point")
p.half("R", "left", 27, 18, ZR)
p.half("R", "up", 27, 20, ZR)
p.guard(16, 20, 20, 21, sides=["+y"])
p.guard(16, 18, 17, 21, sides=["-x"])
p.bumper(20, 18)
p.bumper(20, 20)
p.flag(20, 19, name="flag 1: the gate rocks")
for x, y in ((21, 19), (23, 18), (25, 20), (27, 19)):
    p.boost(x, y, "+x", strength=40)
for x, y in ((22, 20), (24, 19), (25, 18), (26, 20)):
    p.bumper(x, y)
p.uses.add("pickups")                # (the kit's pickup() trips on its own glyph: the line by hand)
p.lines.append("prop speed 22 18 for 3 respawn")
# 4. THE BROKEN TRESTLE ----------------------------------------------------------------------------------------
p.floor("L", 31, 17, 37, 22, ZL, "the far side, 6 x 5: two units down")
p.surface("sand", 31, 17, 34, 22, (235, 215, 140))
# 5. THE SLUICES -----------------------------------------------------------------------------------------------
p.floor("L", 35, 22, 37, 27, ZL, "the turn to the sluices")
p.wall(36, 24, 37, 25, ZL + 0.5, note="a bollard: the flag's lane")
p.flag(35, 24, name="flag 2: the sluices")
p.floor("L", 32, 25, 35, 27, ZL)
p.floor("B", 29, 25, 32, 27, ZL, "sluice 1 (a drawbridge's own floor)")
p.bridge(29, 25, 32, 27, period=128, on=64, style=BSTYLE)
p.floor("L", 26, 25, 29, 27, ZL, "the pier between the sluices")
p.wall(26, 24, 27, 25, ZL + 4, note="the sluice gantry, behind the pier: two posts and a beam")
p.wall(28, 24, 29, 25, ZL + 4)
p.wall(27, 24, 28, 25, ZL + 4, thick=1)
p.floor("B", 23, 25, 26, 27, ZL, "sluice 2")
p.bridge(23, 25, 26, 27, period=128, on=64, seed=96, style=BSTYLE)
p.floor("L", 20, 25, 23, 27, ZL)
p.guard(20, 26, 23, 27, sides=["+y"])
p.guard(20, 25, 23, 26, sides=["-y"])
# 6. THE WHIRLPOOL, in its rock terrace ------------------------------------------------------------------------
PX, PY, PR, PD = 15, 28, 4, 24      # the bowl: its centre corner, radius (tiles) and depth (px)
p.floor("W", 10, 23, 20, 33, ZL, "the whirlpool's TERRACE, 10 x 10")
p.pit(PX, PY, ZL, PR, PD)
p.teleport((PX - 1, PY - 1, PX + 1, PY + 1), (15, 34), kind="drop", out="+y", extra="height 6")
for y, h in zip(range(23, 33), (6, 7, 5, 6, 4, 0, 4, 3, 2, 2)):          # the canyon wall behind the bowl
    if h:
        p.wall(10, y, 11, y + 1, ZL + h)
for x, h in zip(range(11, 16), (5, 6, 4, 3, 2)):
    p.wall(x, 23, x + 1, 24, ZL + h)
p.floor("W", 10, 28, 11, 29, ZL + 2, "a ledge in the crags: the terrace clock's")
for y, h in zip(range(16, 23), (3, 6, 5, 8, 6, 8, 7)):                    # ...and on up the canyon to the station
    p.wall(9, y, 10, y + 1, ZL + h)
    p.wall(10, y, 11, y + 1, ZL + h - 3)
p.wall(10, 33, 20, 34, ZL + 2, note="the CLIFF: the waterfall's mouth is in its face")
p.guard(19, 27, 20, 33, sides=["+x"])
# 7. THE PLUNGE POOL -------------------------------------------------------------------------------------------
p.water(13, 34, 19, 38, ZW, ZB, extra="ripple 15 35")
p.wall(12, 34, 13, 36, ZW + 4, note="rocks")
p.wall(12, 36, 13, 38, ZW + 2)
p.floor("P", 13, 38, 19, 39, ZW, "the south bank")
p.floor("P", 19, 34, 21, 39, ZW, "the east bank")
p.wall(20, 34, 21, 36, ZW + 1.5, note="rocks: one lane out")
p.wall(20, 37, 21, 39, ZW + 1.5)
p.flag(20, 36, name="flag 3: the log jam")
# 8. THE LOG JAM and THE SAWMILL -------------------------------------------------------------------------------
for i in range(3):                  # the LOG JAM: three falls, a row of pop-up logs on the flat under each
    p.ramp("J", "x", 21 + 2 * i, 35, 22 + 2 * i, 38, ZW - i, ZW - i - 1, "the log jam: fall %d" % (i + 1))
    p.floor("J", 22 + 2 * i, 35, 23 + 2 * i, 38, ZW - i - 1)
    p.popspikes([(22 + 2 * i, y) for y in (35, 36, 37)], 128, 48, seed=32 * i, step=0)
p.floor("D", 27, 35, 31, 43, ZD, "the mill yard")
p.guard(27, 42, 31, 43, sides=["+y"])
p.guard(30, 35, 31, 43, sides=["+x"])
p.wall(24, 40, 27, 44, ZD + 4, note="the SAWMILL")
p.wall(24, 40, 25, 44, ZD + 6, note="its roof ridge, at the back")
p.windmill(27, 41, (25, 44), vias=[(25, 41)])
p.floor("D", 22, 44, 27, 47, ZD, "the DOCK")
p.cup(23, 45)
p.exit("EXIT: the dock")

p.clock(11, 11, ZC, "tower", own_tile=True)
p.clock(28, 17, ZR, "stump", own_tile=True)
p.clock(10, 28, ZL + 2, "terrace")
p.clock(22, 44, ZD, "dock")

# the timber: thin decks on piers ------------------------------------------------------------------------------
deck(7, 12, 12, 16, piers=[(7, 15), (11, 15), (7, 12), (11, 12)])
deck(8, 8, 12, 11, piers=[(8, 10), (11, 10)])
deck(12, 9, 16, 11, piers=[(14, 10)])
deck(16, 9, 29, 11, piers=[(x, 10) for x in (20, 24, 28)])
deck(27, 11, 29, 15, piers=[(28, 14)])
deck(17, 13, 27, 15, piers=[(x, 14) for x in (17, 21, 25)])
deck(17, 15, 19, 18, piers=[(18, 17)])
deck(16, 18, 28, 21, piers=[(x, 20) for x in (16, 20, 24)] + [(27, 19)])
deck(31, 17, 37, 22, piers=[(31, 21), (36, 21)])
deck(35, 22, 37, 27, piers=[(36, 26)])
deck(32, 25, 35, 27, piers=[(32, 26)])
deck(26, 25, 29, 27, piers=[(26, 26), (28, 26)])
deck(20, 25, 23, 27, piers=[(22, 26)])


def bowl(x, y):
    """a point in the whirlpool, with the bowl's height there"""
    r = ((x - PX) ** 2 + (y - PY) ** 2) ** 0.5
    t = min(1.0, max(0.0, (r - 1) / (PR - 1.0)))
    return (x, y, ZL - PD / 8.0 * (1 - t * t))


R = [(9.5, 14.5), (9.5, 12.5), (9.5, 11.5, ZS), (9.5, 11.5, ZT), (9.5, 10.5), (10.5, 10), (12, 10), (16, 10),
     (27, 10), (28, 11), (28, 13), (27, 14), (19, 14), (18, 15), (18, 18), (18.6, 19.3), (20.5, 19.5),
     (22, 19.2), (23.5, 18.6), (25, 19.2), (27.5, 19.5), (28, 19.5),
     "arc", (31.8, 19.5), (34.5, 19.5), (35.6, 21), (35.5, 24.5), (34.6, 26), (32, 26), (29, 26), (26, 26),
     (23, 26), (19.6, 26)]
R += [bowl(x, y) for x, y in ((18.5, 26), (16.5, 25), (14, 25.2), (12.4, 27), (12.6, 29.5), (14.5, 30.6), (16.6, 30),
                              (17.2, 28.3), (16.3, 26.6), (14.6, 26.5), (13.7, 27.8), (14.5, 28.6), (15, 28))]
R += ["arc", (15.5, 34.05, ZW + 6), (15.5, 34.6, ZW), (18, 35.5), (20.5, 36.5), (23, 36.5), (27, 36.5),
      (29, 37.5), (29.3, 40.5), (27.5, 41.5), (25.5, 41.5, ZD + 4), (25.5, 43.5, ZD + 4), (25.5, 44.5),
      (24.8, 45.5), (23.5, 45.5)]
for q in R:
    if q == "arc":
        p.arcs.add(("main", len(p.route)))
    else:
        p.route.append(q)

p.beat(9.5, 12.5, "The lift hill", "Roll onto the lift: it carries the ball eight units up the timber tower. "
       "The clock on the tower looks down the whole ride.")
p.beat(14, 10, "The first drop", "Four units in four tiles, straight into the flume. Nothing to steer yet: "
       "this is where the speed comes from.", z=ZT - 1)
p.beat(28, 12, "The flume", "A banked chute on trestles, falling all the way. Its banks are the only rails: hold "
       "the turn through the hairpin and the back straight. Brake here and there is nothing left for the rapids.", z=17)
p.beat(23.5, 19.5, "The rapids", "Past the gate rocks, boost pads between boulders (bumpers). Weave at full "
       "pace: every pad you hit is speed for the jump.")
p.beat(29.5, 19.5, "The broken trestle", "The deck ends. Three tiles of nothing, and the far side two units "
       "lower: rubber clears it only flat out. A speed pickup waits for the player who braked.", z=ZR + 1)
p.beat(27.5, 26, "The sluices", "Two drawbridges on timers, out of step. Read them from the rapids above, "
       "then take both on one run: stopping on the pier costs a whole cycle.")
p.beat(13, 26, "The whirlpool", "The bowl takes the ball round and down, and the hole at its centre swallows "
       "it. Its other end is the mouth in the cliff, straight below.")
p.beat(17, 34.2, "The waterfall", "It comes out of a mouth high in the cliff and falls into the plunge pool. "
       "Rubber floats; water kills the bounce. Swim for the gap in the rocks.", z=ZW + 5)
p.beat(24, 36.5, "The log jam", "Three short falls, and under each a row of logs (pop-up spikes) that surface in a wave. Go with "
       "the wave, not into it.")
p.beat(28.5, 41.5, "The sawmill", "The blades shut the mill's door part of each turn. Through it and out onto "
       "the dock; the cup is to one side.")

if __name__ == "__main__":
    p.build()
