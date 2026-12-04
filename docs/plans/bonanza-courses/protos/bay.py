#!/usr/bin/env python3
"""PROTOTYPE 1, BROADSIDE BAY (BAY): two ships, a harbour pool and a treasure island.  MEDIUM, two exits.

The idea: WATER is a floor for one ball and a trapdoor for another.  Rubber is fired ship to ship by the deck
CANNON (or swims the harbour pool, slowly), takes the captain's key round the galleon, walks the PLANK in a
gusting crosswind and springs onto the island: over the dune, across the rotten rope bridge, X marks the spot.
The secret is a steel pad at the galleon's bow: a cannonball SINKS through the same pool the rubber ball
floated over, leaves by the arch at its bed, rolls the seabed over the urchins (spikes steel rides and rubber
pops on) and finds the sunken chest in the wreck.

    python3 bay.py [--size]       # bay.bbc, bay.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

PALETTE = "2 ground 1"
p = Proto("BAY", "Broadside Bay", "MEDIUM",
          "The harbour pool is a floor for rubber and a trapdoor for the cannonball: fire ship to ship, walk the "
          "plank, find the X - or sink to the sunken chest.",
          ["rubber", "steel"], palette=PALETTE, medals=(60, 78))
WOOD, SAND, STONE, SAIL, SEAB, PALM = ((205, 150, 95), (235, 215, 140), (160, 160, 175), (240, 240, 250),
                                       (90, 110, 160), (120, 200, 120))
for s, c in (("Q", STONE), ("A", WOOD), ("B", WOOD), ("P", WOOD), ("I", SAND), ("S", SEAB), ("W", (150, 120, 100))):
    p.col(s, c)


def thick(x0, y0, x1, y1, t):
    """the cells float `t` units thick (t a number, or 'ground': faces to the ground)"""
    p.floats.append("float rect %3d %3d %3d %3d thick %s" % (x0, y0, x1, y1, t))


def pole(x, y, z, note, col=None):
    """a 1 x 1 wall whose faces run to the ground: a mast, a palm's trunk (under float_all a wall would hang)"""
    p.wall(x, y, x + 1, y + 1, z, col=col or SAIL, note=note)
    thick(x, y, x + 1, y + 1, "ground")


ZQ, ZD = 2, 4                       # the quay and the pool's top (the sea's level); the ships' decks
ZC, ZQD, ZPP = ZD + 0.75, ZD + 1.5, ZD + 2.25      # the Minnow's stern castle; the galleon's quarterdeck, her poop
ZS, ZL = ZQ - 3, ZQ - 2             # the seabed (the pool's bed); the ledge that seals the pool's front
ZB, ZH = ZD + 2, ZD + 4             # the island's beaches; its two hills
p.float_all(0, 0, 64, 64)           # everything is a slab over the night sea (the ground colour IS the sea)

# 1. THE QUAY: an L of stone - the start on its short leg, a run along the long one, the gangplank ---------
p.floor("Q", 29, 41, 43, 44, ZQ, "the QUAY's long leg, 14 x 3")
p.floor("Q", 29, 44, 32, 48, ZQ, "its short leg: the start")
thick(29, 41, 43, 48, 1)
p.guard(32, 41, 43, 44, sides=["+x", "+y"])
p.guard(29, 44, 32, 48, sides=["+x", "+y", "-x"])
p.guard(29, 41, 30, 44, sides=["-x"])
p.start = (30, 46)
p.ramp("P", "y", 41, 37, 43, 41, ZD, ZQ, "the gangplank, 2 wide")
thick(41, 37, 43, 41, 0.5)
p.guard(41, 37, 43, 41, sides=["-x", "+x"])

# 2. THE MINNOW: a sloop, her pointed bow down the screen, her stern castle up it ---------------------------
p.floor("A", 29, 33, 44, 37, ZD, "the MINNOW's deck, 15 x 4")
p.half("A", "left", 44, 33, ZD)     # the bow: two diagonals to a point
p.floor("A", 44, 34, 45, 36, ZD)
p.half("A", "up", 44, 36, ZD)
p.half("A", "left", 45, 34, ZD)
p.half("A", "up", 45, 35, ZD)
p.floor("A", 25, 33, 29, 37, ZC, "her stern castle: a 3/4 step, every ball's Hop")
thick(25, 33, 46, 37, 2)
p.guard(25, 33, 44, 34, sides=["-y"])
p.guard(25, 36, 41, 37, sides=["+y"])
p.guard(43, 36, 44, 37, sides=["+y"])
p.guard(25, 33, 26, 34, sides=["-x"])
p.guard(25, 36, 26, 37, sides=["-x"])
pole(36, 33, ZD + 9, "her mast, on the far rail")
p.wall(33, 32, 39, 33, ZD + 8, col=SAIL, note="her sail, hung outboard of the far rail", thick=3)
for bx, by in ((39, 34), (38, 36), (35, 35), (33, 34), (31, 36), (30, 33)):
    p.bumper(bx, by)                # barrels on the deck
# the deck CANNON: from the stern castle over the pool to the galleon's foredeck
p.tube("launch", (27, 34), (25, 34), extra="speed -384 0 768")

# 3. THE HARBOUR POOL between the ships: rubber floats it, steel sinks --------------------------------------
p.water(21, 33, 25, 37, ZQ, ZS, extra="ripple 22 35")
p.floor("Q", 21, 32, 25, 33, ZQ, "the pool's north rim: where a ball that swam climbs out")
p.floor("Q", 23, 31, 25, 32, ZQ)
p.ramp("P", "x", 21, 31, 23, 32, ZD, ZQ, "...and its steps up to the galleon")
thick(21, 31, 25, 33, 1)
p.guard(21, 31, 25, 32, sides=["-y"])
p.guard(24, 31, 25, 33, sides=["+x"])
p.floor("Q", 21, 37, 22, 38, ZL, "the ledge that seals the pool's front (and shows its glass)")
p.floor("Q", 23, 37, 25, 38, ZL)
thick(21, 37, 25, 38, 1)
p.arch(22, 36, "+y", guard=True)
p.guard(21, 36, 22, 37, sides=["+y"])
p.guard(23, 36, 25, 37, sides=["+y"])

# 4. THE GALLEON: a stepped stern, three masts, the key on her poop, the gate in her starboard rail ---------
p.floor("B", 14, 31, 21, 37, ZD, "the GALLEON's deck")
p.floor("B", 10, 31, 13, 37, ZD)
p.floor("B", 13, 33, 14, 37, ZD)
p.floor("B", 6, 31, 10, 37, ZQD, "her quarterdeck")
p.floor("B", 3, 31, 6, 37, ZPP, "her poop: a 3/4 step more")
p.ramp("P", "x", 10, 34, 13, 36, ZQD, ZD, "the companionway, inboard of the port rail")
p.floor("B", 10, 31, 11, 33, ZC, "the starboard steps: 3/4 and 3/4 down (or a hopper's way up)")
thick(10, 31, 21, 37, 2)
thick(3, 31, 10, 37, 3)
p.floor("W", 13, 31, 14, 32, ZD + 6, "the MAINMAST: its top is the crow's nest")
thick(13, 31, 14, 32, "ground")
p.guard(13, 31, 14, 32, sides=["-x", "-y", "+x"])
p.lift(13, 32, 6, period=256, zlow=ZD)
p.life(13, 31)
pole(8, 31, ZQD + 6, "her mizzen")
p.wall(5, 30, 11, 31, ZQD + 5, col=SAIL, note="the mizzen's sail", thick=3)
pole(17, 31, ZD + 7, "her foremast")
p.wall(3, 31, 4, 32, ZPP + 2, col=SAIL, note="the stern lantern", thick=2)
p.guard(4, 31, 8, 32, sides=["-y"])
p.guard(9, 31, 13, 32, sides=["-y"])
p.guard(14, 31, 17, 32, sides=["-y"])
p.guard(18, 31, 19, 32, sides=["-y"])
p.guard(20, 31, 21, 32, sides=["-y"])
p.guard(3, 36, 21, 37, sides=["+y"])
p.guard(3, 32, 4, 37, sides=["-x"])
p.guard(20, 32, 21, 34, sides=["+x"])
p.guard(20, 36, 21, 37, sides=["+x"])
p.bumper(16, 35)
p.bumper(15, 32)
p.flag(18, 34, name="flag 0")
p.key(4, 32, "ring")                # the captain's key, on the poop
p.pad("steel", 20, 36)              # THE SECRET: a cannonball, beside the gap in the bow rail
p.gate(19, 31, "ring", "y", style="picket")         # the plank's gate in the starboard rail

# 5. THE PLANK: one tile wide, a gusting crosswind, a spring at its end -------------------------------------
p.floor("P", 19, 25, 20, 31, ZD, "the PLANK, 1 wide, 6 long")
p.floor("P", 18, 27, 19, 28, ZD, "the blower's perch, behind the plank")
thick(18, 25, 20, 31, 0.5)
p.blower(18, 27, "+x", (19, 26, 19, 29), 10, gust=(96, 160), flag=True)
p.flag(19, 30, name="flag 1")
p.spring(19, 25, 640)

# 6. TREASURE ISLAND: a horseshoe round a lagoon.  The east arm: the beach, the dune, the palm hill ---------
p.floor("I", 16, 17, 23, 23, ZB, "the landing BEACH")
p.octa(16, 17, 23, 23)
p.floor("I", 23, 19, 24, 21, ZB)
p.floor("I", 15, 19, 16, 21, ZB)
p.surface("sand", 18, 19, 21, 22, SAND)
p.hump(19, 18, ZB, along="x", n=3, height=8)
p.ramp("I", "y", 19, 13, 21, 17, ZH, ZB, "up the palm hill")
p.floor("I", 15, 9, 21, 13, ZH, "the PALM HILL")
p.floor("I", 21, 10, 22, 12, ZH)
p.cut(20, 9, "right")
p.cut(15, 12, "left")
p.cut(20, 12, "down")
pole(15, 9, ZH + 5, "a palm, on the hill's far corner", PALM)
p.wall(14, 8, 18, 9, ZH + 5.5, col=PALM, note="its fronds", thick=0.75)
p.wall(14, 9, 15, 10, ZH + 5.5, col=PALM, thick=0.75)
p.wall(18, 9, 19, 10, ZH + 2, col=PALM, note="a rock", thick=2)
# the ROPE BRIDGE: thin, rotten, over the lagoon's mouth
p.floor("P", 9, 10, 15, 11, ZH, "the ROPE BRIDGE: 6 planks, 5 of them rotten")
thick(9, 10, 15, 11, 0.5)
for bx in range(9, 14):
    p.crack(bx, 10)
p.flag(14, 10, name="flag 2")
# the west arm: the lookout hill, the path down, the cove
p.floor("I", 3, 8, 9, 13, ZH, "the LOOKOUT HILL")
p.cut(8, 8, "right")
p.cut(3, 12, "left")
pole(3, 8, ZH + 5, "a palm, on the hill's far corner", PALM)
p.wall(3, 7, 6, 8, ZH + 5.5, col=PALM, note="its fronds", thick=0.75)
p.wall(4, 8, 5, 9, ZH + 5.5, col=PALM, thick=0.75)
p.ramp("I", "y", 7, 13, 9, 17, ZH, ZB, "down to the cove")
p.floor("I", 5, 17, 11, 25, ZB, "the COVE")
p.octa(5, 17, 11, 25)
for gx, gy in ((7, 22), (9, 22), (8, 21), (8, 23)):       # X marks the spot: a cross of five goal tiles
    p.raw("goal tile %d %d flat %g" % (gx, gy, ZB))
    p.cells[(gx, gy)] = (ZB,) * 4
    p.sec[(gx, gy)] = "!"
p.goal(8, 22, 9, 23, ZB)
p.exit("EXIT 0: X marks the spot")
for sx, sy in ((7, 21), (9, 21), (7, 23), (9, 23)):
    p.surface("sand", sx, sy, sx + 1, sy + 1, SAND)

# a dinghy adrift in the lagoon: it carries the island's clock (in view from the beach to the X)
p.half("A", "down", 12, 16, ZQ + 0.5)
p.half("A", "left", 13, 16, ZQ + 0.5)
p.floor("A", 12, 17, 14, 19, ZQ + 0.5, "the dinghy")
thick(12, 16, 14, 19, 1)

# 7. THE SEABED: under the pool, out its arch, over the urchins to the wreck --------------------------------
p.floor("S", 22, 37, 23, 39, ZS, "out of the arch")
p.floor("S", 20, 39, 26, 47, ZS, "the SEABED")
p.octa(20, 39, 26, 47)
p.spikes(20, 41, 26, 43)
p.flag(22, 38, ball="steel", name="flag 3 (steel)")
thick(20, 37, 26, 47, 1)
# an anchor, lying in the sand beside the trail (scenery: a tile of void keeps it off the route)
for ax, ay in ((16, 40), (15, 41), (16, 41), (17, 41), (16, 42), (16, 43), (16, 44), (14, 43), (14, 44), (15, 45),
               (16, 45), (17, 45), (18, 44), (18, 43)):
    p.floor("S", ax, ay, ax + 1, ay + 1, ZS, "the anchor")
thick(14, 40, 19, 46, 0.5)
# the WRECK: her deck lists up out of the sand, her ribs stand along the far side
p.ramp("W", "y", 21, 47, 25, 50, ZS, ZS + 1.5, "the WRECK's listing deck")
p.floor("W", 21, 50, 25, 53, ZS + 1.5, "her poop")
p.half("W", "right", 21, 53, ZS + 1.5)
p.floor("W", 22, 53, 24, 54, ZS + 1.5)
p.half("W", "up", 24, 53, ZS + 1.5)
p.half("W", "right", 22, 54, ZS + 1.5)
p.half("W", "up", 23, 54, ZS + 1.5)
thick(21, 47, 25, 55, 1)
p.guard(24, 47, 25, 53, sides=["+x"])
for ry, rz in ((47, 1.5), (49, 2.25), (51, 3)):
    p.wall(20, ry, 21, ry + 1, ZS + rz, col=SAIL, note="a rib", thick=rz)
p.goal(22, 50, 24, 52, ZS + 1.5, exit=1, hidden=True)
p.exit("EXIT 1: the sunken chest", hidden=True)

p.clock(32, 40, ZQ, "quay", own_tile=True)
p.clock(3, 36, ZPP, "galleon")
p.clock(12, 17, ZQ + 0.5, "lagoon")
p.clock(20, 53, ZS + 1.5, "wreck", own_tile=True)

LAND, SHORE = (19.4, 34.5), (19.5, 20.6)
p.route = [(30.5, 46.5), (30.6, 42.6), (41.5, 42.4), (42, 41), (42, 37), (41.5, 35.5), (39.5, 35.4), (37.5, 34.5), (35.5, 34.3),
           (33.5, 35.5), (31.5, 34.6), (28.5, 34.5), (27.5, 34.5), (25.5, 34.5), LAND, (18.5, 34.5), (16.5, 34.2),
           (14.5, 34.6), (13, 35), (10, 35), (6.5, 35), (5, 34.5), (4.5, 32.5), (6.5, 32.5), (9.5, 32.3),
           (11.5, 32.5), (13.5, 33.6), (15.5, 33.5), (17.5, 32.6), (19.5, 32.3), (19.5, 31.5), (19.5, 25.5), SHORE,
           (19.5, 18), (19.8, 17), (20, 13), (19.5, 10.5), (15.5, 10.5), (9.5, 10.5), (8.3, 10.6), (8, 13),
           (8, 17), (8.5, 21.5), (8.5, 22.5)]
p.arcs |= {("main", p.route.index(LAND)), ("main", p.route.index(SHORE))}
p.branches["SWIM"] = [(25.5, 35.5), (24.5, 35.5), (23.5, 33.5), (23.5, 32.5), (23.5, 31.5), (21, 31.5), (20.5, 31.6)]
p.branches["CHEST"] = [(18.5, 34.5), (20.5, 36.4), (20.5, 35.5), (21.5, 35.5), (21.5, 35.5, ZS), (22.5, 36.5, ZS),
                       (22.5, 38.5), (22.5, 40.5), (23, 43.5), (23, 47.5), (23, 51)]
p.branches["NEST"] = [(14.5, 33.5), (13.5, 32.6), (13.5, 32.4, ZD + 6), (13.5, 31.5, ZD + 6)]

p.beat(42, 39.3, "The quay and the gangplank", "A run along the stones, then up the gangplank onto the Minnow's "
       "bow. Weave her deck between the barrels (bumpers); her mast and sail stand on the far rail, out of the way.")
p.beat(27, 34.5, "The deck cannon", "Hop the 3/4 step onto the stern castle and roll into the breech: the gun "
       "fires the ball over the harbour pool onto the galleon's foredeck, into a flag. Roll off the stern instead "
       "and rubber FLOATS: it swims to the north rim and climbs the steps aboard.", z=ZC + 1.5)
p.beat(4.5, 33.5, "The captain's key", "Up the companionway and the last 3/4 step onto the poop for the "
       "key, then back down the starboard steps. The key opens the gate in the rail.", z=ZPP + 1)
p.beat(13.5, 31.5, "The crow's nest", "Off the route: a lift up the mainmast to a heart, where no jump "
       "reaches.", z=ZD + 7.5)
p.beat(20.7, 27.6, "The plank", "One tile wide over open sea, in a crosswind that gusts: the blower's flag "
       "shows it. Wait for the lull and go. (The cannonball from the bow barely feels the wind: a second answer, "
       "paid for at the rope bridge.)", z=ZD)
p.beat(19.5, 22.6, "Spring ashore", "The spring at the plank's end throws the ball up the beach: sand, so it "
       "lands dead. Over the dune with some speed and up the palm hill.", z=ZB + 2.5)
p.beat(11.5, 10.5, "The rope bridge", "Five rotten planks over the lagoon's mouth: each breaks half a second "
       "after the ball touches it. Take the hill's flat as a run-up and do not stop.", z=ZH + 1.5)
p.beat(8.5, 20, "X marks the spot", "Turn down the lookout hill's path into the cove. The cross in the sand "
       "is exit 0.", z=ZB + 1.5)
p.beat(20.5, 36.5, "The cannonball (secret)", "A steel pad in the bow's corner, beside the gap in the rail the "
       "gun fired through. Roll off: steel SINKS through the pool the rubber ball floated on.", z=ZD + 4.6)
p.beat(24.6, 44.6, "The seabed", "Out of the arch at the pool's bed and over the sea urchins: steel rides the "
       "spikes, any other ball pops. Past the anchor, up the wreck's listing deck: the chest is exit 1.", z=ZS + 1)

if __name__ == "__main__":
    p.build()
