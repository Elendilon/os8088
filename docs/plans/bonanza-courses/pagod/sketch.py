#!/usr/bin/env python3
"""COURSE PAGOD, PORCELAIN PAGODA (../PAGOD.md): climb as rubber, come down as glass.  HARD, one exit.

The idea: ONE BUILDING IS TWO COURSES.  A five-roofed pagoda is climbed up its left faces with rubber's whole
repertoire (stepping stones, a spring, a lift, bracket steps and a boost hop, a roof cannon).  On the finial
terrace the ball becomes GLASS - a porcelain vase to be carried down to the garden shrine - and the way down
the other side is a different game: glass shatters on any fall of 3 units, slides on glazed tiles, is blown
about by wind.  (The prototype was protos/pagod.py; this is it refined - PAGOD.md section 11.)  Every set piece of the descent is a prop that happens to suit glass: two 2.5-unit drops onto
glazed eaves, a balance beam the vase is too light to tip, a paper screen only glass can cross, one great
6-unit fall that only the incense burner's rising air makes survivable, a porch under the wind chimes, and the
koi pond the vase floats over to the shrine.

    python3 sketch.py                 # plan.png, iso.png, the drops and the clocks' spacing
    python3 sketch.py --bbc --force   # apps/bonanza/courses/pagod.bbc
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto                 # noqa: E402
try:                                       # the art step's file (pagod/art.py): its decals, when there
    sys.path.insert(0, HERE)
    import art as ART                      # noqa: E402
except ImportError:
    ART = None

p = Proto("PAGOD", "Porcelain Pagoda", "HARD",
          "Climb the five roofs as rubber; carry the vase down the other side as glass - no fall of 3 units, ever.",
          ["rubber", "glass"], palette=os.environ.get("PAGOD_PAL", "2"), medals=(60, 78))
for s in "GSTEPCK":
    p.col(s, (200, 200, 200))

# ---- the heights (units) ---------------------------------------------------------------------------------
ZG = 2                              # the garden, the gate, the pond's top
Z1, Z2 = 5, 8                       # roofs 1 and 2 (the spring climbs 3)
Z3L, Z3 = 11, 12                    # roof 3: its LEFT terrace (the lift climbs 3) and its right eave, a unit higher
Z4, Z5 = 14.5, 17                   # roofs 4 and 5: 2.5 apart, the most a vase can fall
ZP = 10                             # the two side towers' roofs: level with the beam's low end (no drop: G3)
ZC = 4                              # the burner's court and the chime walk (the great fall: 6)
OX, OY = 10, 12                     # the pagoda's back corner: every roof is a square from it
S1, S2, S3, S4, S5, SF = 15, 13, 11, 9, 7, 4      # the five roofs and the finial's body: each a ring 2 wide


def X(n):
    return OX + n


def Y(n):
    return OY + n


# ---- the glass rules, checked here --------------------------------------------------------------------------
G, SHATTER = 24, 552                # gravity a step and glass's shatter speed (1/256 px a step; 8 px a unit)


def impact(units, v0=0, push=0, free=0.0):
    """the landing speed of a fall of `units`: `free` units of it in still air, the rest in an updraft
    pushing `push` a step against gravity (SPEC.md 141.34.4, 141.11.8.5)"""
    left, v, air = units * 8 * 256, v0, free * 8 * 256
    while left > 0:
        v += G - (push if air <= 0 else 0)
        left -= v
        air -= v
    return v


DROPS = []                          # (what, units): every drop the vase takes on the route


def drop(what, z0, z1):
    DROPS.append((what, z0 - z1))
    assert z0 - z1 < 3 and impact(z0 - z1) < SHATTER, "%s: %g units shatters the vase" % (what, z0 - z1)


# =========================================== THE PAGODA ======================================================
def roof(size, z, note):
    p.floor("T", X(0), Y(0), X(size), Y(size), z, note)


def horn(x, y, z):
    """an upturned eave: the corner tile a block a unit proud"""
    p.wall(X(x), Y(y), X(x + 1), Y(y + 1), z + 1)


roof(S1, Z1, "roof 1 (the plinth), 15 x 15")
roof(S2, Z2, "roof 2, 13 x 13")
roof(S3, Z3, "roof 3, 11 x 11: its right eave")
p.floor("T", X(0), Y(S4), X(S3), Y(S3), Z3L, "roof 3's LEFT terrace, a unit lower (the lift's top)")
roof(S4, Z4, "roof 4, 9 x 9")
roof(S5, Z5, "roof 5, the finial terrace, 7 x 7")
for size, z in ((S1, Z1), (S2, Z2), (S3, Z3), (S4, Z4), (S5, Z5)):
    if size not in (S3, S4):        # (roof 3's left corner is the TOP STEP, roof 4's the cannon's muzzle)
        horn(0, size - 1, z)
    if size != S3:                  # (roof 3's front corner is where the lift comes up)
        horn(size - 1, size - 1, z)
    if size != S5:
        horn(size - 1, 0, z)
p.wall(X(0), Y(0), X(SF), Y(SF), Z5 + 2.5, note="the finial's body")
p.wall(X(0), Y(0), X(2), Y(2), Z5 + 4.5, note="...its neck")
p.wall(X(0), Y(0), X(1), Y(1), Z5 + 8.5, note="...and its spire")

# the plinth's balustrade (nothing crosses a guard rail: no rubber ball leaves the pagoda for the garden)
GXN = 6                             # the stepping stones' columns (6, 7): the one gap in the balustrade
p.guard(X(1), Y(S1 - 1), X(GXN), Y(S1), sides=["+y"])
p.guard(X(GXN + 2), Y(S1 - 1), X(S1 - 1), Y(S1), sides=["+y"])
p.guard(X(S1 - 1), Y(1), X(S1), Y(S1 - 1), sides=["+x"])
# each roof's front corner is fenced off its right eave: the left terrace is the climb's, the eave the descent's
for a, b in ((S1, S2), (S2, S3), (S3, S4), (S4, S5)):
    p.guard(X(b), Y(b - 1), X(a), Y(b), sides=["+y"])

# =========================================== 1. THE GARDEN GATE ==============================================
# 2 x 2 stones laid EDGE TO EDGE in a ZIGZAG up the screen (-x, -y, -x, ...), the void on both sides: every Hop up
# runs up the screen and the stones keep to one screen column (LESSONS G3).  (The prototype's one-tile GAPS went:
# from a 2 - 3 tile run-up rubber clears a level one-tile gap on 2 Hop steps of 60, MEASURED, and the route
# search fell in every time - PAGOD.md section 11)
STONES = ((10, 19, ZG), (10, 17, ZG), (8, 17, ZG + 0.75), (8, 15, ZG + 1.5), (6, 15, ZG + 2.25))
for i, (a, b, z) in enumerate(STONES):
    p.floor("G", X(a), Y(b), X(a + 2), Y(b + 2), z, "stepping stone %d%s" % (i + 1, ", 3/4 up" if z > ZG else ""))
YA, YB = 12, 19                     # the GATE's yard: pagoda (12 - 14, 19 - 21)
p.floor("G", X(YA), Y(YB), X(YA + 3), Y(YB + 3), ZG, "the GATE's yard, 3 x 3")
p.start = (X(YA + 2), Y(YB + 1))
p.wall(X(YA + 2), Y(YB - 1), X(YA + 3), Y(YB), ZG + 3, note="the gate's post")

# =========================================== 2. THE CLIMB (rubber) ===========================================
# roof 1's left terrace (y 13 - 14 of the pagoda): two stone lanterns to weave, the SPRING at its far end
SPX = 4                             # the spring's column: a short walk to it, so the camera is not catching up
p.bumper(X(SPX + 1), Y(14))         # (a pan still owed from a long walk is spent in the flight: G3)
p.bumper(X(SPX - 2), Y(14))
p.spring(X(SPX), Y(13), 640)
p.surface("sand", X(SPX - 1), Y(11), X(SPX + 2), Y(13), (235, 215, 140))      # roof 2's landing
p.flag(X(SPX + 3), Y(12), name="flag 0")
p.bumper(X(SPX + 3), Y(11))         # a lantern beside the flag: every ball passes it
# roof 2's left terrace (y 11 - 12): the LIFT, in a shaft against roof 3's wall
LX = 10                             # (at the terrace's end: three tiles of ground to the bracket, where the
                                    # camera catches up with the ride before the Hop, G3)
p.rooms.append("hole  tile %d %d          # the lift's shaft" % (X(LX), Y(11)))
p.cells.pop((X(LX), Y(11)))
p.lift(X(LX), Y(11), 3, period=128, zlow=Z2)
# roof 3's left terrace (y 9 - 10): the BRACKET - ONE Hop of 1.25 units off three tiles of run-up (rubber's BOOST;
# glass makes 0 of 720 tries, MEASURED: the climb's strict lock) - and then the STAIR, a ramp up to roof 4's height
# and the TOP STEP, a balcony a tile proud of the pagoda's face.  (Two brackets in a row panned the camera in the
# second Hop's flight on both cards: every Hop along x is a flight ACROSS the screen, G3.  PAGOD.md section 11)
B1 = Z3L + 1.25
p.floor("S", X(5), Y(9), X(8), Y(11), B1, "the BRACKET: 1.25 up, three tiles of run-up off the lift")
p.floor("S", X(4), Y(9), X(5), Y(11), B1 + 0.25, "...its last tile a 2 px climb higher, the stair's foot")
p.ramp("S", "x", X(0), Y(9), X(4), Y(11), Z4, B1 + 0.25, "the STAIR: a ramp up to roof 4's height")
p.floor("T", X(-1), Y(9), X(0), Y(11), Z4, "the TOP STEP: roof 4's height, a balcony a tile proud of the face")
# roof 4's left terrace (y 7 - 8): the roof CANNON
p.flag(X(-1), Y(10), name="flag 1")
p.bumper(X(3), Y(7))
p.tube("launch", (X(0), Y(8)), (X(1), Y(8)), extra="speed 0 -256 680")
p.surface("sand", X(1), Y(4), X(4), Y(7), (235, 215, 140))        # the cannon's landing on roof 5

# =========================================== 3. THE TOP ======================================================
PY = 4                              # the pad's row: the one gap in the terrace's east rail
# the clocks: the PICK is the INCENSE CLOCK, a porcelain censer whose stick burns down the course (pagod/CLOCKS.md;
# its frames are drawn, priced and checked in pagod/clocks/frames.py).  A clock frame is code in tools/bbcourse.py,
# which an art step may not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool
# support"); until then the course ships the tool's crystal.  `--joss` forces the names (a file that compiles only
# once they are in).  No clock moved for the art.  File order: finial, tower, roof 2's eave, gate - the route meets
# them gate (0), eave (1), finial (2), tower (3).
CLOCK_FRAMES = ("joss2", "joss3", "joss1", "joss0")


def _frames():
    if "--joss" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 4
    except Exception:
        return (None,) * 4


_FR = _frames()
p.clock(X(5), Y(0), Z5, "finial", frame=_FR[0])
p.pad("glass", X(S5 - 1), Y(PY))
p.guard(X(S5 - 1), Y(0), X(S5), Y(PY), sides=["+x"])
# (no rail on row PY + 1: it hid 26% of the pad's mark; row PY + 2 is the horn)

# =========================================== 4. THE DESCENT (glass) ==========================================
# a. GLAZED EAVES: roof 5 -> roof 4's right eave -> roof 3's right eave, 2.5 units each, onto ice
drop("roof 5 to roof 4's glazed eave", Z5, Z4)
drop("roof 4's eave to roof 3's glazed eave", Z4, Z3)
# (laid DOWN THE SCREEN: the vase leaves the pad on the diagonal, +x and +y together, so neither drop pans)
p.surface("ice", X(S5), Y(4), X(S4), Y(7), (200, 240, 255))
p.surface("ice", X(S4), Y(6), X(S3), Y(9), (200, 240, 255))
BX = S4                             # the beam's column: roof 3's eave's inner lane
p.flag(X(BX), Y(1), ball="glass", name="flag 2 (glass)")
p.guard(X(BX), Y(0), X(BX + 1), Y(2), sides=["+x"])       # the beam's lane: every vase passes the flag
# b. THE BALANCE BEAM: 4 long, 1 wide, its near end up at roof 3's eave, its far end down over the first tower
p.seesaw(X(BX), Y(-4), X(BX + 1), Y(0), "y", Z3 - 1)
assert Z3 - 2 == ZP                 # the beam's low end is level with the first tower: the vase rolls on
p.floor("P", X(BX - 1), Y(-7), X(BX + 3), Y(-4), ZP, "the FIRST TOWER's roof, 4 x 3")
# c. THE PAPER SCREEN: a membrane, 1 wide and 6 long, to the far tower
MX = BX + 3
p.floor("P", X(MX), Y(-6), X(MX + 6), Y(-5), ZP, "the PAPER SCREEN (a membrane over the void)")
p.membrane(X(MX), Y(-6), X(MX + 6), Y(-5))
TX = MX + 6
p.floor("P", X(TX), Y(-7), X(TX + 3), Y(-4), ZP, "the BURNER's TOWER, 3 x 3")
p.flag(X(TX), Y(-6), ball="glass", name="flag 3 (glass)")
p.clock(X(TX + 2), Y(-7), ZP, "tower", frame=_FR[1])
# d. THE INCENSE BURNER: the great fall, 6 units, down a column of rising air
p.floor("C", X(TX - 1), Y(-3), X(TX + 4), Y(2), ZC, "the BURNER's court, an octagon 5 across")
p.octa(X(TX - 1), Y(-3), X(TX + 4), Y(2))
CHIME_SEEDS = (0, 64)
WIND = 10                           # the burner's strength: glass feels 2 x 10 against gravity's 24
p.blower(X(TX + 1), Y(-2), "up", (X(TX), Y(-3), X(TX + 2), Y(0)), WIND, top=ZP - ZC + 1, flag=True)
FALL = ZP - ZC
assert FALL >= 6 and impact(FALL) >= SHATTER, "the fall must be one only the smoke saves"
assert impact(FALL, push=2 * WIND, free=1.0) < SHATTER, "the smoke must carry the vase down"
assert 2 * WIND < G, "the vase must come DOWN the column, not hover in it"
# e. WIND CHIMES: the CHIME WALK straight on from the court, 2 wide and 6 long, no rail on its +x side; two sets of
# chimes on posts beside it gust across it (glass is blown twice as hard as rubber: cross each in its lull)
WA, WB0, WB1 = TX, 2, 8               # the walk: pagoda (18 - 19, 2 - 7)
p.floor("C", X(WA), Y(WB0), X(WA + 2), Y(WB1), ZC, "the CHIME WALK, 2 x 6")
for i, bb in enumerate((3, 6)):
    p.floor("C", X(WA - 1), Y(bb), X(WA), Y(bb + 1), ZC, "a chime post")
    p.blower(X(WA - 1), Y(bb), "+x", (X(WA), Y(bb - 1), X(WA + 1), Y(bb + 1)), 8, gust=(64, 64),
             seed=CHIME_SEEDS[i] or None, flag=True)

# =========================================== 5. THE GARDEN ===================================================
drop("the walk's step down into the koi pond", ZC, ZG)
KX, KY = WA, WB1                      # the pond: pagoda (18 - 20, 8 - 10), the walk's end drops into it
p.water(X(KX), Y(KY), X(KX + 3), Y(KY + 1), ZG, ZG - 2, extra="ripple %d %d" % (X(KX + 2), Y(KY)))
p.water(X(KX), Y(KY + 1), X(KX + 2), Y(KY + 2), ZG, ZG - 2)
p.water(X(KX), Y(KY + 2), X(KX + 3), Y(KY + 3), ZG, ZG - 2)
p.wall(X(KX - 1), Y(KY), X(KX), Y(KY + 3), ZG + 0.5, note="the pond's rocks")
p.wall(X(KX + 3), Y(KY), X(KX + 4), Y(KY + 3), ZG + 0.5, note="the pond's rocks")
p.wall(X(KX + 2), Y(KY + 1), X(KX + 3), Y(KY + 2), ZG + 1, note="the lantern in the pond")
p.wall(X(KX + 2), Y(KY - 1), X(KX + 3), Y(KY), ZG + 0.5, note="(beside the walk's end: a water cell is sealed at its bed)")
SX, SY = KX - 1, KY + 3                   # the shrine's garden: pagoda (17 - 22, 11 - 16)
p.floor("K", X(SX), Y(SY), X(SX + 6), Y(SY + 6), ZG, "the SHRINE's garden, an octagon 6 x 6")
p.octa(X(SX), Y(SY), X(SX + 6), Y(SY + 6))
p.wall(X(SX), Y(SY + 2), X(SX + 1), Y(SY + 4), ZG + 3, note="the shrine")
p.cup(X(SX + 2), Y(SY + 2))
p.exit("EXIT: the garden shrine")
# the clocks (G9 - G12, finish rule): one on roof 2's right eave in view of the whole climb, one in the garden in
# front of the shrine for the start and the cup - each over 200 lines from the next up the screen, so no CGA
# window holds two (G10)
p.clock(X(S2 - 1), Y(S3 - 2), Z2, "roof 2's eave", own_tile=True, frame=_FR[2])
p.clock(X(YA + 7), Y(YB + 2), ZG, "gate and shrine", own_tile=True, frame=_FR[3])
if ART:
    p.comment("ART (docs/plans/bonanza-courses/pagod/art.py draws the files and places them: pagod/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

# =========================================== the sheet ========================================================
bx, px = X(BX + 0.5), X(S1 + 0.9)
p.route = [
    (X(YA + 2.5), Y(YB + 1.5)), (X(YA + 0.5), Y(YB + 1.5)), (X(11), Y(20)), (X(11), Y(18)),            # 0-3 the gate, the level stones
    (X(9), Y(18)), (X(9), Y(16)), (X(7), Y(16)), (X(7), Y(14.5)),                                    # 4-7 the rising stones
    (X(6.5), Y(13.5)), (X(SPX + 0.5), Y(13.5)),                                                        # 8-9 roof 1
    (X(SPX + 0.5), Y(12)),                                                                             # 11 the spring's flight
    (X(4.5), Y(12.5)), (X(LX + 0.5), Y(12.5)), (X(LX + 0.5), Y(11.5), Z2), (X(LX + 0.5), Y(11.5), Z3L),    # 12-15 the lift
    (X(LX + 0.5), Y(9.3)), (X(6.5), Y(10)), (X(2), Y(10)), (X(-0.5), Y(10)),                          # 16-19 the brackets
    (X(0.5), Y(9.5)), (X(0.5), Y(8.5)),                                                                # 20-21 the top step, the cannon
    (X(2.5), Y(5.5)),                                                                                  # 24 its throw
    (X(5.5), Y(5.5)), (X(6.5), Y(PY + 0.5)),                                                           # 25-26 the pad
    (X(7.5), Y(PY + 1.5)), (X(8.5), Y(PY + 2.5)), (X(9.5), Y(PY + 3.5)), (bx, Y(3.5)),                # 27-30 the eaves
    (bx, Y(0.5)), (bx, Y(-2)), (bx, Y(-4.05)), (bx, Y(-4.6)),                                          # 31-34 the beam
    (X(MX - 0.5), Y(-5.5)), (X(TX + 0.5), Y(-5.5)), (X(TX + 1.5), Y(-5)), (X(TX + 1.5), Y(-4.05)),     # 35-38 the screen
    (X(TX + 1.5), Y(-1.5)),                                                                            # 39 the great fall
    (X(TX + 0.5), Y(1.5)), (X(WA + 0.5), Y(2.5)), (X(WA + 0.5), Y(7.5)),                               # 40-42 the chime walk
    (X(WA + 0.5), Y(KY + 1.5)), (X(SX + 2.5), Y(SY + 1)), (X(SX + 2.5), Y(SY + 2.5)),                   # 43-45 the pond, the cup
]
p.arcs |= {("main", i) for i in (2, 3, 4, 5, 6, 7, 12, 19, 20, 21, 25, 29, 31, 35, 40)}

p.beat(X(9), Y(17), "The garden gate", "Stepping stones to the pagoda's foot, 2 x 2 and edge to edge in a zigzag up the "
       "screen: two level ones to find the range, then three that each climb 3/4 of a unit - a Hop each.")
p.beat(X(1.5), Y(12), "Spring to roof 2", "Along the plinth, round the stone lanterns, to the spring at its far "
       "end: it throws the ball 3 units up the wall, and the player steers it onto roof 2's sand.", z=Z2 + 2.5)
p.beat(X(7), Y(9.5), "Lift and bracket steps", "A lift in a shaft carries the ball 3 units up roof 3's wall, "
       "where no jump goes. Then the BRACKET, 1.25 units up off three tiles of run-up: Hop, and press again "
       "at the bounce for the BOOST (glass never makes it). A stair rolls on up to the top step.", z=Z3L + 2.2)
p.beat(X(1.5), Y(8.5), "The roof cannon", "Roll into the muzzle on roof 4: it fires the ball over the last wall "
       "onto the finial terrace's sand. The climb is done.", z=Z4 + 1)
p.beat(X(6.5), Y(PY + 0.5), "The vase", "The only gap in the terrace's rail is the GLASS pad. From here down the "
       "ball is porcelain and the same building is another course: any fall of 3 units breaks it.", z=Z5 + 1.5)
p.beat(X(8.5), Y(PY + 0.5), "Glazed eaves", "Two drops of 2.5 units each, onto eaves two tiles wide and glazed "
       "(ice). Each is survivable. Land moving and the vase slides off the far edge: off the second eave that "
       "is 4 units.", z=Z4)
p.beat(bx, Y(-2), "The balance beam", "A see-saw out over nothing to the first tower, its low end level "
       "with the tower's roof: the vase rolls on. Tipped back it still lands softly (MEASURED).", z=Z3 + 0.8)
p.beat(X(MX + 3), Y(-5.5), "The paper screen", "A membrane one tile wide and six long: a floor for glass alone. "
       "Rubber and steel would fall through it.", z=ZP)
p.beat(X(TX + 1.5), Y(-1.5), "The incense burner", "The one great fall: 6 units, twice what breaks the vase. The "
       "burner's rising air starts a tile out from the tower: LEAP into the smoke and it sets the vase down softly. "
       "Creep off the edge and it falls outside the column.", z=ZC + 3.5)
p.beat(px, Y(8), "Wind chimes, koi pond, shrine", "The chime walk: two tiles wide, no rail, and two sets of "
       "chimes that gust across it in turn (glass is blown twice as hard as rubber: cross each in its lull). "
       "Then down 2 units into the koi pond, where the vase floats: sail past its lantern to the shrine's cup.")

HEADX = ["guide", "music pagoda"]
ORIGIN = int(os.environ.get("PAGOD_ORIGIN", 432))   # the camera's lattice: G3 on both cards (PAGOD.md section 2)


def head():
    h = p.make_head().split("\n")
    h = [l for l in h if not l.startswith("#")]
    h = [("origin %d" % ORIGIN if l.startswith("origin ") else "width 128" if l.startswith("width ") else l)
         for l in h]
    i = h.index("ball rubber")
    return "\n".join(["# Course PAGOD (docs/plans/bonanza-courses/PAGOD.md): written by pagod/sketch.py --bbc --force"]
                     + h[:i + 1] + HEADX + h[i + 1:]) + "\n"


if __name__ == "__main__":
    p.head = head()
    if "--bbc" in sys.argv:
        p.route = [(q[0], q[1]) for q in p.route]
        p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "pagod.bbc"))
        sys.exit(0)
    for what, units in DROPS:
        print("  glass drop: %-44s %g units, lands at %d of %d" % (what, units, impact(units), SHATTER))
    print("  the great fall: %g units; in still air %d, down the smoke %d (a tile of still air first)"
          % (FALL, impact(FALL), impact(FALL, push=2 * WIND, free=1.0)))
    p.route = [(q[0], q[1]) for q in p.route]
    p.main(HERE, os.path.join(ROOT, "apps", "bonanza", "courses", "pagod.bbc"))      # iso.png, plan.png
