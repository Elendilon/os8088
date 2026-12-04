#!/usr/bin/env python3
"""PROTOTYPE 13, THE ALCHEMIST'S SCALES (ALCH): a see-saw that WEIGHS the ball.  HARD, two exits (1 secret).

The idea: one weight see-saw, THE GREAT SCALES, stands between the hub and two ledges.  Its far end rests UP,
beside a HIGH ledge; tipped, it lies DOWN on a LOW ledge.  Steel tips it at once and is delivered to the low
ledge (the FURNACE); glass is so light it is across before the beam moves, and reaches the high ledge (the
OBSERVATORY); rubber is in between and is tipped out.  The furnace's PLUS plate lowers a drawbridge, the
observatory holds the RING key, and both open the VAULT, which only rubber can cross.  The beam REMEMBERS: once
tipped it stays tipped, so it must be levelled again (the brass steps) before glass can use it.

The secret, "lead into gold": the furnace's lodestone drags steel off the walk.  Everywhere else that is a
fall; at the one gap in the rail, two units down on sand, is the cellar and the gold.

    python3 alch.py --size      # alch.bbc, alch.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

PAL = os.environ.get("ALCH_PAL", "1 dim")
p = Proto("ALCH", "The Alchemist's Scales", "HARD",
          "One see-saw weighs the ball: steel is tipped down to the furnace, glass is across to the observatory "
          "before it moves. Be the right ball.",
          ["rubber", "steel", "glass"], palette=PAL, medals=(70, 90))
for s, c in (("H", (200, 190, 230)), ("F", (230, 140, 110)), ("O", (150, 220, 240)), ("V", (220, 200, 120)),
             ("C", (235, 215, 140)), ("W", (240, 240, 250))):
    p.col(s, c)
BRASS, STONE = (230, 200, 90), (170, 170, 190)

# (a course's title takes no quote mark, so the DRAFT's is "The Alchemists Scales"; the sheet keeps the apostrophe)
_head = p.make_head
p.make_head = lambda: _head().replace(p.title, p.title.replace("'", ""))


def flag(x, y, name):
    """a flag AS TOUCHED (no `ball`): a respawn there is the ball that touched it"""
    p.raw("checkpoint %d %d   # %s" % (x, y, name))


p.float_all(10, 8, 54, 58)
ZH = 6                              # the hub, the beam's near end at rest, and the LOW ledge
ZP = ZH + 1                         # the beam's pivot
ZHI = ZP + 0.5                      # the HIGH ledge: half a unit under the beam's far end at rest
ZG = ZHI + 2.5                      # the observatory's gallery
ZF = ZH - 2                         # the furnace walk
ZC = ZF - 2                         # the cellar
ZV = ZH - 1                         # the vault

# 1. THE TRANSMUTATION CIRCLE: the hub, an octagon round a shallow dish; the three pads; the start porch ------
p.floor("H", 27, 28, 35, 36, ZH, "the TRANSMUTATION CIRCLE, 8 x 8")
p.octa(27, 28, 35, 36)
p.pit(31, 33, ZH, 2, 4, hole=0)     # the circle itself: a dish half a unit deep, no hole
p.start = (33, 30)
p.floor("H", 30, 26, 32, 28, ZH, "the causeway out to the Scales, 2 x 2: a pad on each lane")
p.pad("glass", 30, 27)              # the left lane: the HIGH ledge's
p.pad("steel", 31, 27)              # the right lane: the LOW ledge's
p.pad("rubber", 28, 34)             # between the west door (the way back from the observatory) and the drawbridge
p.guard(27, 29, 28, 30, sides=["-x"])
p.guard(27, 32, 28, 35, sides=["-x"])
p.guard(30, 35, 34, 36, sides=["+y"])
p.guard(34, 29, 35, 33, sides=["+x"])
p.guard(32, 28, 34, 29, sides=["-y"])
p.guard(28, 28, 29, 29, sides=["-y"])
flag(30, 29, "flag 0: the glass lane, before the beam")
flag(29, 35, "flag 3: the drawbridge's foot")

# 2. THE GREAT SCALES: a 2 x 4 weight see-saw; its near (plus) end rests DOWN on the hub -----------------------
p.seesaw(30, 22, 32, 26, "y", ZP, rest="+")
# the BRASS STEPS: two 3/4 hops up to the beam's raised near arm (a ball on it levels the Scales again)
p.floor("W", 29, 26, 30, 27, ZH + 0.75, "the brass steps")
p.floor("W", 29, 25, 30, 26, ZHI)
# the STANDARD: the brass column the beam hangs from, behind the pivot (it hides nothing: all void up-screen)
p.wall(28, 23, 29, 25, ZP + 5, col=BRASS, note="the Scales' standard", thick=6)

# 3. THE FURNACE (the LOW ledge: steel): coals, the lodestone, the PLUS plate, the flue ------------------------
p.floor("F", 31, 19, 35, 22, ZH, "the LOW ledge, 4 x 3: where the tipped beam lies down")
p.pit(33, 21, ZH, 1, 4, hole=0)     # the LOW pan: a dish under the beam's right lane
p.floor("F", 35, 20, 39, 22, ZH, "the COALS: 4 x 2 of spikes")
p.spikes(35, 20, 39, 22)
p.floor("F", 39, 19, 43, 23, ZH, "the hearth, 4 x 4")
p.guard(39, 19, 43, 23, sides=["-y", "+x"])
p.wall(36, 17, 38, 19, ZH + 6, col=STONE, note="the chimney, behind the coals", thick=9)
flag(40, 21, "flag 1: the hearth, before the lodestone")
p.ramp("F", "y", 41, 23, 43, 25, ZH, ZF, "down to the walk: 2 units in 2 tiles")
p.floor("F", 41, 25, 43, 35, ZF, "the LODESTONE WALK, 2 x 10")
p.guard(41, 23, 43, 29, sides=["+x", "-x"])
p.guard(41, 31, 43, 35, sides=["+x", "+y"])
p.guard(41, 29, 42, 33, sides=["-x"])
p.boost(41, 25, "+y")               # the bellows
p.boost(42, 25, "+y")
p.magnet(45, 29, "-x", rng=4, strength=24)
p.magnet(45, 30, "-x", rng=4, strength=24)
p.plate(42, 32, "plus")
p.tube("keep", (41, 33), (34, 33), extra="out -x")          # the FLUE, back to the hub

# 4. THE VAULT (rubber): the drawbridge, the retorts, the gap, the ring gate, the STONE: exit 0 ---------------
p.floor("V", 29, 36, 30, 39, ZH, "the DRAWBRIDGE's cells, 1 x 3")
p.bridge(29, 36, 30, 39, ch="plus")
p.floor("V", 28, 39, 31, 41, ZH, "the vault's landing")
p.ramp("V", "y", 28, 41, 30, 43, ZH, ZV)
p.floor("V", 28, 43, 30, 50, ZV, "the hall of RETORTS, 2 x 7")
for i, y in enumerate((44, 45, 46)):
    p.popspikes([(28, y), (29, y)], 128, 64, seed=32 * i, step=1)
for y in (44, 46):                 # the retorts themselves: two brass vessels behind the hall (void up-screen)
    p.wall(27, y, 28, y + 1, ZV + 2.5, col=BRASS, note="a retort", thick=4)
p.floor("V", 32, 48, 34, 50, ZV, "across the gap")
p.floor("V", 34, 48, 36, 50, ZV, "the WHEEL's cells")
p.turntable(34, 48, 2, "oo/..")
p.floor("V", 36, 49, 38, 50, ZV, "the gate's neck")
p.gate(37, 49, "ring", "x")
p.floor("V", 38, 47, 41, 51, ZV, "the STONE's dais")
p.guard(38, 47, 41, 51, sides=["-y", "+x", "+y"])
p.wall(41, 45, 43, 47, ZV + 5, col=STONE, note="the vault's tower, behind the dais", thick=7)
p.goal(39, 48, 41, 50, ZV)
p.exit("EXIT 0: the Philosopher's Stone")

# 5. THE CELLAR ("lead into gold"): 2 units under the gap in the rail, on sand; exit 1 -------------------------
p.floor("C", 43, 28, 45, 34, ZC, "the CELLAR, 2 x 6, sand")
p.floor("C", 45, 29, 46, 31, ZC + 0.75, "the lodestones' posts")
p.surface("sand", 43, 28, 45, 32, (235, 215, 140))
p.goal(43, 32, 45, 34, ZC, exit=1, hidden=True)
p.exit("EXIT 1: lead into gold", hidden=True)

# 6. THE OBSERVATORY (the HIGH ledge: glass): the lens floor, the updraft, the gallery and the RING key --------
p.floor("O", 29, 21, 31, 22, ZHI, "the HIGH ledge: the observatory's sill")
p.guard(30, 21, 31, 22, sides=["+x"])
p.floor("O", 26, 17, 31, 21, ZHI, "the observatory's floor, 5 x 4")
p.guard(26, 17, 31, 18, sides=["-y"])
p.guard(30, 17, 31, 21, sides=["+x"])
p.pit(30, 20, ZHI, 1, 4, hole=0)    # the HIGH pan: a dish beyond the beam's left lane
flag(27, 19, "flag 2: the lens's mouth")
p.floor("O", 23, 18, 26, 20, ZHI, "the LENS: 3 x 2 of membrane")
p.membrane(23, 18, 26, 20)
p.floor("O", 21, 18, 23, 21, ZHI, "the updraft's grate")
p.blower(22, 20, "up", (21, 18, 22, 19), 16, top=5, lift=True, flag=True)
p.floor("O", 17, 16, 21, 21, ZG, "the dome's GALLERY, 4 x 5")
p.cut(17, 16, "up")
p.guard(17, 16, 21, 17, sides=["-y"])
p.guard(17, 17, 18, 21, sides=["-x"])
p.key(18, 18, "ring")
p.wall(15, 15, 17, 17, ZG + 4, col=STONE, note="the dome's tower", thick=8)
# the SPYGLASS: a half-pipe from the gallery down to the circle's west door, 4 units in 8 tiles, then level
p.chute(2, "round", 8, [(19, 21, ZG), (19, 31, ZH), (27, 31, ZH)])

p.clock(28, 27, ZH, "scales", own_tile=True)
p.clock(17, 20, ZG, "gallery")
p.clock(45, 33, ZC, "cellar", own_tile=True)
p.clock(40, 47, ZV, "stone")

p.route = [(33.5, 30.5), (32.6, 31.7), (31.6, 31), (31.5, 27.5), (31.5, 26), (31.5, 22), (31.8, 20.6), (35, 21),
           (39, 21), (41.5, 21.5), (41.6, 23), (41.5, 29), (41.5, 31), (42.5, 32.5), (41.5, 33.5), (34.5, 33.5),
           (32.6, 33.4), (30.5, 29.5), (30.4, 26.5), (29.5, 26.5), (29.5, 25.5), (30.3, 25.4), (30.3, 28.5),
           (30.4, 32.6), (30.7, 30.5), (30.7, 26), (30.5, 22), (30.4, 20.5), (29, 19.2), (26, 19), (23, 19),
           (22, 19), (20, 19, ZG), (18.5, 18.5), (19, 21), (19, 30), (20, 31), (27, 31), (28.5, 34.5),
           (29.5, 35.6), (29.5, 39), (29, 41), (29, 43), (29, 48.6), (30, 49), (32, 49), (34, 48.6), (35.5, 48.6),
           (35.5, 49.5), (37.5, 49.5), (40, 49)]
p.arcs |= {("main", p.route.index((20, 19, ZG))), ("main", p.route.index((32, 49)))}
p.branches["GOLD"] = [(41.6, 26.5), (42.5, 29.5), (43.6, 29.6), (43.8, 31.5), (44, 33)]
p.arcs |= {("GOLD", 2)}

p.beat(33.6, 31.6, "The Transmutation Circle", "Start as rubber. An octagon round a mosaic dish, with a GLASS pad "
       "and a STEEL pad at the foot of the Scales' two lanes and a RUBBER pad by the drawbridge. Every room "
       "comes back here.")
p.beat(32.9, 24, "The Great Scales", "A see-saw the ball's WEIGHT tips. Its far end rests UP, level with the "
       "HIGH ledge (left lane). Tipped, it lies DOWN on the LOW ledge (right lane). STEEL tips it in 0.04 s: "
       "always the low ledge. GLASS takes 0.5 s: flat out, it is across before the beam moves. RUBBER (0.15 s) "
       "is tipped out half way up.", z=ZH)
p.beat(37, 21, "The furnace: coals", "As steel, down the tipped beam to the LOW ledge and over a bed of coals. "
       "Steel rides the spikes; rubber pops, glass shatters: nobody else gets in.")
p.beat(42, 30, "The lodestone", "Down the bellows' ramp and past two magnets that drag steel at the one gap in "
       "the rail: hug the far lane and steer away. The PLUS plate lowers the drawbridge. The flue (the pipe) "
       "carries the ball back to the circle.")
p.beat(28.5, 25.2, "The brass steps", "The beam REMEMBERS: it is still tipped, its near arm two units up, and "
       "no ball can get on. Two 3/4 hops up the brass steps and onto the raised arm: the ball's weight lays "
       "it down again.", z=ZHI + 0.4)
p.beat(24.5, 19, "The lens", "As glass, a long run and up the left lane, off the top onto the HIGH ledge. The "
       "lens is a crystal film only glass can stand on.")
p.beat(20.5, 19, "The updraft and the key", "The grate's updraft throws glass (and only glass) up to the "
       "dome's gallery and the RING key. Home down the spyglass, a half-pipe that drops four units to the "
       "circle's west door and the rubber pad.", z=ZG - 0.6)
p.beat(29, 45, "The drawbridge and the retorts", "As rubber, over the bridge the PLUS plate lowered (one tile "
       "wide), then three rows of pop-up spikes, each 0.6 s behind the last: march with the wave, or sprint "
       "the instant the first row drops.")
p.beat(33, 49, "The wheel and the Stone", "Turn, hop the two-tile gap (rubber's jump) and ride the crystal "
       "wheel a quarter turn round to the gate the RING key opened. Behind it: the Philosopher's Stone.")
p.beat(43.8, 30.5, "Lead into gold (secret)", "Stop fighting the lodestone. It drags steel off the walk at the "
       "gap in the rail: two units down, on sand, is the cellar, and the gold is exit 1.", z=ZC + 0.4)

if __name__ == "__main__":
    p.build()
