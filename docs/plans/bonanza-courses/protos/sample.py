#!/usr/bin/env python3
"""PROTOTYPE 1, BROADSIDE BAY (BAY): two ships, a harbour pool and a treasure island.  MEDIUM, two exits.

The idea: WATER is a floor for one ball and a trapdoor for another.  Rubber is fired ship to ship by the deck
CANNON (or swims the harbour pool, slowly), walks the PLANK in a gusting crosswind and springs onto the island:
X marks the cup.  The secret is a steel pad on the second ship: a cannonball SINKS through the same pool the
rubber ball floated over, rolls the seabed over the urchins (spikes steel rides and rubber pops on) and finds
the sunken chest.

    python3 bay.py        # bay.bbc, bay.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

p = Proto("SAMPL", "Broadside Bay (sample)", "MEDIUM",
          "Fired ship to ship, across the plank, onto the island - or go down with the cannonball to the sunken chest.",
          ["rubber", "steel"], palette="2", medals=(55, 70))
WOOD, SAND, STONE, SAIL, SEAB = (205, 150, 95), (235, 215, 140), (160, 160, 175), (240, 240, 250), (90, 110, 160)
for s, c in (("Q", STONE), ("A", WOOD), ("B", WOOD), ("P", WOOD), ("I", SAND), ("S", SEAB), ("X", (120, 200, 120))):
    p.col(s, c)

ZQ, ZD = 2, 4                       # the quay and the pool's top; the ships' decks
# 1. THE QUAY: the start, and the gangplank up to the first ship --------------------------------------------
p.floor("Q", 30, 41, 37, 45, ZQ, "the QUAY, 7 x 4")
p.guard(30, 41, 37, 45, sides=["+x", "+y", "-x"])
p.start = (35, 43)
p.ramp("P", "y", 32, 37, 34, 41, ZD, ZQ, "the gangplank, 2 wide")
p.guard(32, 37, 34, 41, sides=["-x", "+x"])
# 2. THE MINNOW: a sloop, her bow down the screen, her stern castle up it -----------------------------------
p.floor("A", 26, 33, 38, 37, ZD, "the MINNOW's deck, 12 x 4")
p.half("A", "left", 38, 33, ZD)     # the bow: two diagonals to a point
p.floor("A", 38, 34, 39, 36, ZD)
p.half("A", "up", 38, 36, ZD)
p.half("A", "left", 39, 34, ZD)
p.half("A", "up", 39, 35, ZD)
p.floor("A", 23, 33, 26, 37, ZD + 0.75, "her stern castle: a 3/4 step, every ball's Hop")
p.guard(23, 33, 38, 34, sides=["-y"])
p.guard(34, 36, 38, 37, sides=["+y"])
p.guard(23, 36, 32, 37, sides=["+y"])
p.guard(23, 33, 24, 35, sides=["-x"])
p.guard(23, 36, 24, 37, sides=["-x"])
p.wall(30, 34, 31, 35, ZD + 5, col=SAIL, note="her mast")
p.bumper(28, 35)                    # barrels on the deck
p.bumper(29, 36)
p.bumper(27, 34)
p.flag(26, 35, name="flag 0")
# the deck CANNON: from the stern castle over the pool to the galleon's deck
p.tube("launch", (25, 35), (23, 35), extra="speed -384 0 768")
# 3. THE HARBOUR POOL between the ships: rubber floats it, steel sinks -------------------------------------
p.water(19, 33, 23, 37, ZQ, ZQ - 3, extra="ripple 20 35")
p.floor("Q", 19, 32, 23, 33, ZQ, "the pool's north rim: where a ball that swam climbs out")
p.floor("Q", 21, 31, 23, 32, ZQ)
p.ramp("P", "x", 19, 31, 21, 32, ZD, ZQ, "...and its steps up to the galleon")
p.wall(19, 37, 20, 38, ZQ + 0.5, col=STONE, note="the harbour wall, either side of the seabed's arch")
p.wall(21, 37, 23, 38, ZQ + 0.5, col=STONE)
# 4. THE GALLEON: a bigger ship, a locked cabin, the plank -------------------------------------------------
p.floor("B", 8, 31, 19, 37, ZD, "the GALLEON's deck, 11 x 6")
p.floor("B", 4, 31, 8, 37, ZD + 1.5, "her quarterdeck (the cabin's roof)")
p.ramp("P", "x", 8, 34, 11, 36, ZD + 1.5, ZD, "the companionway")
p.guard(4, 31, 18, 32, sides=["-y"])
p.guard(18, 36, 19, 37, sides=["+y"])
p.guard(4, 36, 18, 37, sides=["+y"])
p.guard(4, 31, 5, 37, sides=["-x"])
p.wall(12, 33, 13, 34, ZD + 6, col=SAIL, note="her mainmast")
p.wall(15, 35, 16, 36, ZD + 4, col=SAIL, note="her foremast")
p.flag(16, 34, name="flag 1")
p.key(5, 32, "ring")                # the captain's key, on the quarterdeck
p.pad("steel", 10, 36)              # THE SECRET: a cannonball, beside the gap in the rail
p.gate(11, 31, "ring", "y")         # the plank's gate in the starboard rail
# 5. THE PLANK: one tile wide, a gusting crosswind, a spring at its end -------------------------------------
p.floor("P", 11, 25, 12, 31, ZD, "the PLANK, 1 wide, 6 long")
p.blower(12, 27, "-x", (11, 26, 11, 29), 10, gust=(64, 192), flag=True)
p.floor("P", 12, 27, 13, 28, ZD)   # the blower's own perch
p.flag(11, 30, name="flag 2")
p.spring(11, 25, 640)
# 6. TREASURE ISLAND: a beach to land on, a dune, the palm, X marks the cup ---------------------------------
p.floor("I", 8, 16, 15, 23, ZD + 2, "TREASURE ISLAND, 7 x 7")
p.octa(8, 16, 15, 23)
p.surface("sand", 10, 20, 13, 23, SAND)
p.hump(11, 19, ZD + 2, along="x", n=3, height=8)
p.wall(13, 17, 14, 18, ZD + 6, col=(120, 200, 120), note="the palm")
p.goal(9, 17, 11, 19, ZD + 2)
p.exit("EXIT 0: X marks the spot")
# 7. THE SEABED: under the pool, out its arch, over the urchins to the sunken chest -------------------------
ZS = ZQ - 3
p.arch(20, 36, "+y")
p.floor("S", 20, 37, 21, 39, ZS, "out of the arch")
p.floor("S", 19, 39, 22, 46, ZS, "the SEABED trail")
p.spikes(19, 40, 22, 42)
p.floor("S", 16, 44, 19, 48, ZS, "the wreck")
p.goal(16, 46, 18, 48, ZS, exit=1, hidden=True)
p.exit("EXIT 1: the sunken chest", hidden=True)
p.pad("rubber", 20, 44)

p.clock(30, 44, ZQ, "quay")
p.clock(8, 36, ZD, "galleon")
p.clock(14, 20, ZD + 2, "island")

p.route = [(35.5, 43.5), (33, 41.5), (33, 37.5), (33, 35.5), (29.5, 35.4), (26.5, 35.5), (25.5, 35.5), (23.5, 35.5),
           (17.5, 35.5), (13.5, 34.8), (11.5, 35), (8.5, 35), (5.5, 32.5), (8.5, 35), (11.5, 35), (11.5, 33),
           (11.5, 31.5), (11.5, 25.5), (11.5, 21.5), (11.5, 19), (10.5, 17.5)]
p.arcs |= {("main", 8), ("main", 18)}
p.branches["SWIM"] = [(23.5, 35.5), (21.5, 35.5), (21.5, 32.5), (20.5, 31.5), (18.5, 31.5), (16.5, 33.5)]
p.branches["CHEST"] = [(13.5, 34.8), (10.5, 36.5), (16, 36.2), (18.5, 35.5), (20.5, 35.5, ZD), (20.5, 35.6, ZQ), (20.5, 36.5, ZS),
                       (20.5, 39), (20.5, 43), (18.5, 45.5), (17, 47)]

p.beat(33, 39, "The gangplank", "Up from the quay onto the Minnow. Barrels (bumpers) round her mast.")
p.beat(25.5, 35.5, "The deck cannon", "Hop the 3/4 step onto the stern castle and roll into the muzzle: it fires "
       "the ball over the pool onto the galleon. Fall short and the ball FLOATS: swim to the north rim and climb its steps.", z=ZD + 1.5)
p.beat(5.5, 32.5, "The captain's key", "Up the companionway to the quarterdeck. The key opens the gate in the rail.")
p.beat(11.5, 28, "The plank", "One tile wide over the open sea, in a crosswind that gusts. Wait for the lull.")
p.beat(11.5, 22, "Spring ashore", "The spring at the plank's end throws the ball onto the beach: sand, so it "
       "lands dead. Over the dune to the cup.")
p.beat(10.5, 36.5, "The cannonball (secret)", "A steel pad by the gap in the port rail. Steel SINKS through the "
       "pool the rubber ball floated on.", z=ZD + 1)
p.beat(20.5, 41, "The seabed", "Out of the pool's arch and over the urchins: steel rides the spikes, any "
       "other ball pops. The sunken chest is exit 1.", z=ZS)

if __name__ == "__main__":
    p.build()
