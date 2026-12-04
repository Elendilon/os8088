#!/usr/bin/env python3
"""PROTOTYPE 3, PINBALL PALACE (PIN): the course IS a pinball table.  MEDIUM, steel then rubber, one exit.

The idea: one table, played TWICE.  The steel ball is fired up the plunger lane, round the arch, down the top
lanes, the bumpers, the saucer and the flippers; the two LOCK lights it rolled over open the left inlane, where
the spinner throws it into the ramp up the table's side.  The lock at the ramp's top swaps it for rubber
("multiball"), which plays the table again - the magnets that saved steel do nothing for it, but it can hop the
kerb past the flippers and, at the ramp's top, the step onto the JACKPOT gallery under the backglass.

The table is laid in SCREEN coordinates (SPEC.md 141.24.4's `box`), so it is seen head-on like a real machine:
its rails run straight up the picture and hide nothing.  The playfield is four flat tiers, half a unit a step.

    python3 pin.py [--size]      # pin.bbc, pin.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from protokit import Proto

PAL = "1"
for a_ in sys.argv[1:]:
    if a_.startswith("--pal="):
        PAL = a_[6:]


SO = 20      # the sheet's s = 0 is the engine's s = SO (every cell stays inside the grid)


class Pin(Proto):
    """the table is laid in SCREEN coordinates: a = wx - wy (16 px across), s = wx + wy (8 lines down)"""

    @staticmethod
    def box_cells(a0, a1, s0, s1, chamfer=None):
        """SPEC.md 141.24.4's `box` (tools/bbcourse.py box_cells / box_chamfer): -> {cell: whole?}"""
        out = {}
        for s in range(s0 - 1, s1):
            for a in range(a0, a1 + 1):
                if (s + a) & 1:
                    continue
                cell = ((s + a) // 2, (s - a) // 2)
                cut_a, cut_s = a in (a0, a1), s + 1 in (s0, s1)
                in_a, in_s = a0 < a < a1, s0 <= s and s + 2 <= s1
                if (cut_a and (cut_s or in_s)) or (cut_s and in_a):
                    out[cell] = False
                elif in_a and in_s:
                    out[cell] = True
        if chamfer:
            n = chamfer
            c1, c2 = (a0 + s0) // 2 + n, (s0 - a1) // 2 + n
            c3, c4 = -((a0 - s1) // 2) - n, -((-a1 - s1) // 2) - n
            out = {c: v for c, v in out.items() if c1 <= c[0] < c4 and c2 <= c[1] < c3}
        return out

    def box(self, kind, sec, a0, a1, s0, s1, z=None, chamfer=None, ramp=None, note="", col=None, bounce=False):
        """kind floor | wall | hole; ramp = (s_lo, s_hi, z_lo, z_hi): a `ramp s`"""
        s0, s1 = s0 + SO, s1 + SO
        if ramp:
            ramp = (ramp[0] + SO, ramp[1] + SO, ramp[2], ramp[3])
        sh = "box %d %d %d %d" % (a0, a1, s0, s1) + (" chamfer %d" % chamfer if chamfer else "")
        cells = self.box_cells(a0, a1, s0, s1, chamfer)
        if kind == "hole":
            self.rooms.append("hole  %s" % sh)
            for c, whole in cells.items():
                if whole:
                    self.cells.pop(c, None)
                    self.walls.pop(c, None)
            return
        if ramp:
            hs = "ramp s %d %d %g %g" % ramp
        else:
            hs = "flat %g" % z
        self.rooms.append("%-5s %s  %s%s" % (kind, sh, hs, "   # " + note if note else ""))
        if bounce:
            self.rooms.append("surface bounce %s" % sh)
        for (x, y), whole in cells.items():
            if ramp:
                p0, p1, z0, z1 = ramp
                f = lambda t: z0 + (z1 - z0) * (min(max(t, p0), p1) - p0) / float(p1 - p0)
                hh = (f(x + y), f(x + y + 1), f(x + y + 2), f(x + y + 1))
            else:
                hh = (z, z, z, z)
            if kind == "wall":
                if whole or (x, y) not in self.cells:
                    self.walls[(x, y)] = max(hh)
                    if whole:
                        self.cells.pop((x, y), None)
                    if col:
                        self.wallcol[(x, y)] = col
            else:
                if whole or (x, y) not in self.walls:
                    self.cells[(x, y)] = hh
                    self.sec[(x, y)] = sec
                    if whole:
                        self.walls.pop((x, y), None)


def _write_bbc(self, out):
    """the table is diagonal, so its route runs through SPLIT cells, where a `way` may not stand (SPEC.md
    141.24.4): the draft carries no `way` list (the sheet's route is the overlay's alone)"""
    Proto.write_bbc(self, out)
    L = [ln for ln in open(out).read().split("\n") if not ln.startswith("way ")]
    open(out, "w").write("\n".join(L))


Pin.write_bbc = _write_bbc


def _tile(self, kind, sec, a, s, z, half=None, bounce=False, col=None):
    x, y = C(a, s)
    self.rooms.append("%-5s %stile %d %d  flat %g" % (kind, "half %s " % half if half else "", x, y, z))
    if bounce:
        self.rooms.append("surface bounce tile %d %d" % (x, y))
    if kind == "wall":
        if not half:
            self.cells.pop((x, y), None)
            self.walls[(x, y)] = z
            if col or bounce:
                self.wallcol[(x, y)] = col or (210, 70, 170)
    else:
        self.walls.pop((x, y), None)
        self.cells[(x, y)] = (z, z, z, z)
        self.sec[(x, y)] = sec
    return x, y


Pin.tile = _tile


def C(a, s):
    """the cell whose TOP corner is at screen (a, s); its centre is (a, s + 1)"""
    assert (a + s) % 2 == 0, (a, s)
    return (s + SO + a) // 2, (s + SO - a) // 2


def W(a, s):
    """a screen point (a, s) as world coordinates (for the route)"""
    return (s + SO + a) / 2.0, (s + SO - a) / 2.0


p = Pin("PIN", "Pinball Palace", "MEDIUM",
        "The course is a pinball table. Play it as the steel ball, light the lock, then again as rubber for the jackpot.",
        ["steel", "rubber"], palette=PAL, medals=(60, 75))
FIELD, LANE, RAMPC, GAL, GLASS = (120, 200, 230), (230, 200, 120), (220, 140, 220), (240, 240, 250), (150, 110, 200)
for s_, c_ in (("F", FIELD), ("L", LANE), ("R", RAMPC), ("G", GAL)):
    p.col(s_, c_)

# heights: the playfield steps half a unit down, head to foot (every ball rolls a half step, both ways)
ZB, ZT, Z2, Z4 = 6.5, 6, 5.5, 5          # the arch band, the top lanes, the bumpers' and saucer's tier, the slingshots'
ZK = ZB + 1                              # the kick-out ledge: a unit over the band (steel cannot hop it)
ZL = ZK + 2                              # the lock's landing, the ramp's top: two units over the ledge (no way back)
ZG = ZL + 1                              # the jackpot gallery: a unit over the landing (rubber's hop, not steel's)
PV = Z4 - 1                              # the flippers' pivot: outer ends level with the inlanes, tips a unit under it
ZP = 2                                   # the cabinet's plinth and apron
S2, S4 = 27, 41                          # where the bumpers' tier and the slingshots' tier start
SV = S4 + 6                              # the slingshots' feet: the drain's mouth
SLB = SV + 4                             # the plunger lane's foot
SE = SV + 12                             # the cabinet's foot

# 1. THE HEAD: the backglass, the jackpot gallery, the arch's housing ---------------------------------------
p.box("wall", "G", -13, 13, 3, 7, ZG + 7, note="the BACKGLASS", col=GLASS)
p.box("wall", "G", -7, 7, 3, 7, ZG + 9, note="...and its marquee", col=GLASS)
p.box("floor", "G", -11, 9, 7, 15, ZG, note="the JACKPOT gallery")
p.box("wall", "G", 9, 13, 7, 15, ZG + 1, note="the arch's housing")
# 2. THE PLAYFIELD, in tiers -------------------------------------------------------------------------------
p.box("floor", "F", -3, 11, 15, 21, ZB, note="the ARCH band, across the head")
p.box("floor", "F", -5, -3, 19, 21, ZB)
p.box("floor", "R", -7, -3, 15, 19, ZK, note="the kick-out LEDGE: a unit up, so steel cannot reach its pad")
p.box("floor", "R", -7, -5, 19, 23, ZK)
p.box("floor", "R", -11, -7, 15, 21, ZL, note="the LOCK's landing, the ramp's top")
for a0 in (-5, -1, 3):
    p.box("floor", "F", a0, a0 + 2, 21, S2, ZT, note="a top lane")
for a0 in (-3, 1, 5):
    p.box("wall", "F", a0, a0 + 2, 21, S2, ZT + 1, note="a lane divider")
p.box("wall", "F", -7, -5, 23, S2, ZK + 1)
p.box("floor", "F", -7, 7, S2, S4, Z2, note="the bumpers' and the saucer's tier")
p.box("floor", "F", -5, 5, S4, SV, Z4, note="between the slingshots; its front edge is the DRAIN's mouth")
p.box("floor", "F", 5, 7, S4, SV + 2, Z4, note="the right inlane")
p.box("floor", "F", -7, -5, S4, SV + 2, Z4, note="the left inlane")
# 3. THE PLUNGER LANE (level) and THE RAMP (two flights) ----------------------------------------------------
p.box("floor", "L", 9, 11, 21, SLB, ZB, note="the PLUNGER LANE")
p.box("floor", "R", -11, -9, 35, S4, ZL - 4, note="the RAMP: its foot")
p.box("floor", "R", -11, -9, 31, 35, ramp=(31, 35, ZL - 2, ZL - 4))
p.box("floor", "R", -11, -9, 25, 31, ZL - 2)
p.box("floor", "R", -11, -9, 21, 25, ramp=(21, 25, ZL, ZL - 2))
# 4. THE CABINET: plinth, apron, rails ----------------------------------------------------------------------
p.box("wall", "F", 7, 13, SLB, SE, ZP, note="the cabinet's plinth")
p.box("wall", "F", 9, 11, SLB, SLB + 2, ZB + 1, note="the lane's foot")
p.box("wall", "F", -13, -9, S4, SE, ZP)
p.box("wall", "F", -9, -7, SV + 2, SE, ZP)
p.box("wall", "F", -7, 7, SE - 2, SE, ZP, note="the apron")
p.box("wall", "F", 7, 9, 21, SLB, ZB + 1, note="the right rail")
p.box("wall", "F", 11, 13, 15, SLB, ZB + 1, note="the cabinet's right side")
for a0 in (-9, -13):
    if a0 == -13:
        p.box("wall", "F", a0, a0 + 2, 15, 21, ZL + 1)
    p.box("wall", "F", a0, a0 + 2, 21, 25, ramp=(21, 25, ZL + 1, ZL - 1))
    p.box("wall", "F", a0, a0 + 2, 25, 31, ZL - 1)
    p.box("wall", "F", a0, a0 + 2, 31, 35, ramp=(31, 35, ZL - 1, ZL - 3))
p.box("wall", "F", -13, -11, 7, 15, ZG + 1)
p.box("wall", "F", -9, -7, 35, SV + 2, ZL - 3, note="the left rail")
p.box("wall", "F", -13, -11, 35, S4, ZL - 3)
# the arch: a diagonal kicker across the lane's top corner
for a, s in ((11, 17), (10, 16), (9, 15)):
    p.tile("wall", "F", a, s, ZB + 1, bounce=True)
# 5. THE SLINGSHOTS: bounce walls, their points to the middle ------------------------------------------------
for sg in (1, -1):
    for a, s in ((4, S4 + 1), (4, S4 + 3), (3, S4 + 2)):
        p.tile("wall", "F", sg * a, s, Z4 + 1, bounce=True)
    for s in (S4, S4 + 2, S4 + 4):
        p.tile("wall", "F", sg * 5, s, Z4 + 1, half="left" if sg > 0 else "right")
# 6. THE SPINNER's house, the lane guide (a kerb rubber hops), the flippers' ends ------------------------------
p.tile("floor", "F", -6, S4 - 1, Z2 + 1)
for a, s in ((-7, S4), (-8, S4 + 1), (-8, S4 - 1), (-9, S4)):
    p.tile("wall", "F", a, s, Z4 + 3.5, col=(250, 250, 250))
p.tile("wall", "F", -9, S4 - 2, ZL - 3)
p.tile("wall", "F", -10, S4 - 1, ZL - 3)
p.tile("floor", "R", -11, S4 - 4, ZL - 4)   # the spinner's exit rolls out -x: a whole cell for it to roll onto
for sg in (1, -1):
    p.tile("floor", "F", sg * 6, SV + 1, Z4)
    p.tile("floor", "F", sg * 5, SV + 2, Z4)
p.tile("floor", "F", 0, SV + 7, PV - 1)
# magnet posts
MAG = [((6, S2 + 1), "+y", 2, Z2 + 1.5), ((-6, S2 + 5), "+x", 2, Z2 + 1.5), ((7, SV), "+y", 4, Z4 + 1), ((-7, SV), "+x", 4, Z4 + 1)]
for (a, s), f, n, z in MAG:
    p.tile("floor", "F", a, s, z)

# ---- props -------------------------------------------------------------------------------------------------
p.start = C(10, SLB - 3)
p.teleport(C(10, SLB - 7), C(10, SLB - 9), kind="launch", extra="speed -384 -384 768")
for (a, s), f in (((10, 32), "-x"), ((10, 30), "-y"), ((10, 26), "-x"), ((10, 24), "-y")):
    p.boost(*C(a, s), face=f)
p.plate(*C(-4, 24), ch="ring")
p.plate(*C(6, S4 - 3), ch="plus")
p.life(*C(0, 24))                          # the middle lane: EXTRA BALL
p.pickup("hourglass", *C(4, 24))           # the right lane: BONUS time
for a, s in ((0, S2 + 1), (-3, S2 + 4), (3, S2 + 4)):
    p.bumper(*C(a, s))
SP = S2 + 7                                # the saucer's centre cell
x, y = C(0, SP)
p.raw("pit rect %d %d %d %d %g depth 5" % (x - 1, y - 1, x + 2, y + 2, Z2))
p.g("pit", at=(x + 0.5, y + 0.5), z=Z2, r=1.5, hole=1)
p.teleport(C(0, SP), C(4, SP), kind="launch", extra="speed 160 0 400")
x, y = C(5, SP + 1)                        # ...onto a diamond of sand: the kicked ball lands dead by the light
p.surface("sand", x, y, x + 2, y + 2, (235, 215, 140))
for (a, s), f, n, z in MAG:
    p.magnet(*C(a, s), face=f, rng=n)
# the DROP TARGETS: a bank of pop-up spikes across the left side (steel rolls over them, rubber waits)
p.popspikes([C(-6, S2 + 7), C(-5, S2 + 8), C(-4, S2 + 9), C(-3, S2 + 10)], 128, 64, seed=0, step=16)
p.flag(*C(6, S4 + 1), ball="steel", name="flag 0")
x, y = C(4, SV + 3)
p.seesaw(x, y, x + 1, y + 4, "y", PV, rest="+", period=256, flat=16)
x, y = C(-4, SV + 3)
p.seesaw(x, y, x + 4, y + 1, "x", PV, rest="+", period=256, flat=16, seed=32)
p.gate(*C(-6, S4 + 5), ch="ring", along="y")
p.gate(*C(-6, S4 + 3), ch="plus", along="y")
p.windmill(*C(-6, S4 + 1), out=C(-10, S4 - 3))
p.teleport(C(-8, 16), C(-6, 16), out="+x")
p.pad("rubber", *C(-5, 17))
p.flag(*C(-6, 20), ball="rubber", name="flag 1")
p.cup(*C(0, 12))                           # the JACKPOT (a cup may not stand in a bowl: it is on the flat)
p.bumper(*C(-4, 8))                        # the jackpot's lamps
p.bumper(*C(4, 8))
p.exit("JACKPOT")
p.clock(*C(12, SLB - 3), z=ZB, name="start", own_tile=True)
p.clock(*C(-12, 36), z=ZL - 3.5, name="ramp", own_tile=True)
p.clock(*C(8, 8), z=ZG, name="gallery")


def route(*pts):
    """points (a, s[, z]) in the sheet's screen coordinates; the string "fly" before a point makes its leg a flight"""
    out, arcs, fly = [], set(), False
    for q in pts:
        if q == "fly":
            fly = True
            continue
        if fly:
            arcs.add(len(out))
            fly = False
        out.append(W(q[0], q[1]) + tuple(q[2:]))
    return out, arcs


RAMP_UP = [(-10, S4 - 2), (-11, S4 - 3), (-10, S4 - 5), (-10, 33), (-10, 23), (-10, 20)]
p.route, arcs = route(
    # the first pass: steel
    (10, SLB - 2), (10, SLB - 6), "fly", (10, 33), (10, 19), (8.5, 17.5), (4, 17), (-2, 18), (-3, 20), (-4, 22),
    (-4, 25), (-4, 28), (-1.5, 30.5), (-1.6, 32.6), (0, SP + 1), "fly", (5.2, SP + 2.2), (6, S4 - 2), (6, S4 + 2),
    (6, SV + 2), (5, SV + 3), (1, SV + 7), (0, SV + 8), (-1, SV + 7), (-5, SV + 3), (-6, SV + 2), (-6, S4 + 4),
    (-6, S4 + 2), *RAMP_UP, (-8, 17), (-6, 17), (-5, 18),
    # the second pass: rubber
    (-6, 21), (-4.6, 22), (-4, 24), (-4, 27), (-5, 30), (-5, 34), (-5, 36), (-5, S4 - 1), "fly", (-6, S4), (-5.6, S4 + 1.4),
    (-6, S4 + 2), *RAMP_UP, (-8.5, 17), "fly", (-7.5, 14), (0, 13))
p.arcs |= {("main", i) for i in arcs}

p.branches["BONUS"] = route((-6, 20.5), (-3.6, 20), (0, 22), (0, 27), (-1.6, 30.4), (-4, 31), (-5, 33))[0]


def beat(a, s, title, text, z=None):
    p.beat(*W(a, s), title, text, z=z)


beat(10, SLB - 6, "The plunger", "Roll into the plunger at the lane's foot. It fires the steel ball up the "
     "lane, the booster arrows carry it on, and the kicker across the top corner turns it onto the table.")
beat(-4, 25, "The top lanes", "Three lanes under the arch. The left one holds the first LOCK light: a plate "
     "to roll over. The middle lane holds an extra ball and the right one bonus time: the second ball "
     "can come back for one of them (the blue line).")
beat(0, S2 + 3.5, "The bumpers", "Three bumpers in a triangle. The magnets on the two posts tug the steel "
     "ball off its line as it passes; they do nothing to rubber.")
beat(0, SP + 1, "The saucer", "Drop into the hole. It kicks the ball out to the right (the ringed mark), "
     "onto a diamond of sand where it lands dead, beside the second LOCK light: the plate below it.", z=Z2)
beat(0, SV + 6.5, "The flippers", "A flag first. The two flippers are see-saws on a timer: they droop to a "
     "post over the drain, then come level. Cross on the level. A magnet at the head of each one pulls a "
     "steel ball back up from the drain.", z=PV)
beat(-6, S4 + 3, "The lock lane and the spinner", "With both lights lit, the two gates in the left inlane "
     "are open (the two grooves across it). Behind them the spinner takes the ball through the rail and "
     "throws it into the ramp.")
beat(-10, 28, "The ramp and the lock", "Two flights up the table's side. The lock at the top swallows the "
     "steel ball and sets it on the ledge beside a rubber pad: multiball.")
beat(-5.2, S4 - 0.6, "The second ball", "Rubber plays the table again, and no magnet will save it. The "
     "drop targets across the left side (spikes that pop up and drop) stop it where steel rolled over "
     "them: wait, or skirt the saucer's rim. Then hop the kerb here, straight into the lock lane, and "
     "leave the flippers out.")
beat(0, 13, "The jackpot", "At the ramp's top, rubber hops the one step steel could not climb, onto the "
     "gallery under the backglass. The cup is the jackpot.", z=ZG)

if __name__ == "__main__":
    p.build()
