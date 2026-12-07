#!/usr/bin/env python3
"""PINBALL PALACE (PIN): the sketch and the course (../PIN.md is the design sheet).  Host-only; nothing in `make`
runs it and it ships nothing.  ../protos/protokit.py (on ../penkit.py) is the pen; this was ../protos/pin.py.

    python3 sketch.py                       sheet.png here: the course's picture, its route and beats (and
                                            build/bzproto/pin/: the picture job's cga.png, herc.png)
    python3 sketch.py --bbc [OUT] --force   the engine course, apps/bonanza/courses/pin.bbc

The course IS a pinball table, laid square to the SCREEN with `floor box` (SPEC.md 142.24.4), so it is seen
head-on like a real machine, and played TWICE.  The STEEL ball is fired up the plunger lane, round the arch,
down a top lane (the first LOCK light), through the bumpers, into the saucer that kicks it out by the second
light, down the right inlane, across the two see-saw FLIPPERS over the drain (magnets at their heads save
steel), up the left inlane through the two gates the lights opened, into the spinner and up the RAMP to the
LOCK.  The lock swallows the steel ball and serves a RUBBER one into the plunger lane's trough: multiball.
Rubber is fired up the lane again, and hops the one step steel could not climb, past the drop targets, into
the JACKPOT gallery under the backglass.

A box lays whole cells inside and halves along its edges, and every `way`, prop, flag, pad and clock stands
on a WHOLE cell (`write_bbc` refuses a way on a split one; the compiler refuses the rest): the lanes are one
diamond wide, so their whole cells are the column down their middle.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from protokit import Proto  # noqa: E402

MARGIN = int(os.environ.get("PIN_MARGIN", 9))   # tiles of void right of the table (make_head): 9 is protokit's width 96; 4 (width 88) fails G3 on the Hercules (MEASURED: the window then pans 3 columns in the rubber launch's flight)
SO = 20      # the sheet's s = 0 is the engine's s = SO (every cell stays inside the grid)
BBC = os.path.join(ROOT, "apps", "bonanza", "courses", "pin.bbc")

HEAD = """# PINBALL PALACE (PIN; docs/plans/bonanza-courses/PIN.md): the course IS a pinball table, seen head-on (laid
# square to the screen with `box`, SPEC.md 142.24.4) and played TWICE.  STEEL: the plunger, the arch, a top lane
# (the first LOCK light), the bumpers, the saucer (it kicks out by the second light), the right inlane, the two
# see-saw FLIPPERS over the drain (magnets save steel), the left inlane's gates, the spinner, the RAMP, the LOCK.
# The lock serves a RUBBER ball into the plunger's trough: rubber is fired again and hops, past the drop
# targets, into the JACKPOT gallery steel could not climb to.  Written by
# docs/plans/bonanza-courses/pin/sketch.py --bbc --force; NOT in the build (no BZ_COURSES entry, no pad).
"""


class Pin(Proto):
    """the table is laid in SCREEN coordinates: a = wx - wy (16 px across), s = wx + wy (8 lines down)"""

    def __init__(self, *a, **k):
        Proto.__init__(self, *a, **k)
        self.whole = {}           # (wx, wy) -> True (a whole cell) / False (a split one), the last statement's

    @staticmethod
    def box_cells(a0, a1, s0, s1):
        """SPEC.md 142.24.4's `box` (tools/bbcourse.py box_cells): -> {cell: whole?}"""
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
        return out

    def box(self, kind, sec, a0, a1, s0, s1, z=None, ramp=None, note="", col=None, bounce=False):
        """kind floor | wall | hole; ramp = (s_lo, s_hi, z_lo, z_hi): a `ramp s`"""
        s0, s1 = s0 + SO, s1 + SO
        if ramp:
            ramp = (ramp[0] + SO, ramp[1] + SO, ramp[2], ramp[3])
        sh = "box %d %d %d %d" % (a0, a1, s0, s1)
        cells = self.box_cells(a0, a1, s0, s1)
        if kind == "hole":
            self.rooms.append("hole  %s" % sh)
            for c, whole in cells.items():
                if whole:
                    self.cells.pop(c, None)
                    self.walls.pop(c, None)
                    self.whole.pop(c, None)
            return
        hs = ("ramp s %d %d %g %g" % ramp) if ramp else ("flat %g" % z)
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
            self.whole[(x, y)] = whole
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

    def tile(self, kind, sec, a, s, z, half=None, bounce=False, col=None):
        x, y = C(a, s)
        self.rooms.append("%-5s %stile %d %d  flat %g" % (kind, "half %s " % half if half else "", x, y, z))
        if bounce:
            self.rooms.append("surface bounce tile %d %d" % (x, y))
        self.whole[(x, y)] = not half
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

    def make_head(self):
        """protokit's head (width and origin from the extent) with the course's own lines"""
        L = [ln for ln in Proto.make_head(self).split("\n") if not ln.startswith("#")]
        lo, hi = self.extent()                     # the picture's RIGHT margin: MARGIN tiles of void past the
        width = (((7 - lo + hi + MARGIN) * 16 + 63) // 64) * 8      # table, where protokit takes 7 (the reach is
        L = [("width %d" % width) if ln.startswith("width ") else ln for ln in L]   # 3 cells and a half; the
        #     left margin, and so the origin and the camera's 64 px lattice, stay protokit's: the art stage)
        L.insert(1, "guide                     # a REAL course: held to the course guide's checkable rules")
        L.append("music pinball             # its own song (pin/SONG.md, the song stage's)")
        return HEAD + "\n".join(L)

    def write_bbc(self, out):
        Proto.write_bbc(self, out)
        bad = []
        for ln in open(out).read().split("\n"):
            w = ln.split()
            if w[:1] == ["way"]:
                c = (int(w[1]), int(w[2]))
                if not self.whole.get(c):
                    bad.append(c)
        if bad:
            sys.exit("pin: way points on split cells (SPEC.md 142.24.4 refuses them): %s" % bad)
        # a branch forks at a named main point (SPEC.md 142.58.82): BONUS at the rubber pass's way, the LAST of
        # the main ways on its first cell
        L = open(out).read().split("\n")
        mains = [tuple(map(int, ln.split()[1:3])) for ln in L if ln.startswith("way ") and "branch" not in ln]
        done = set()
        for i, ln in enumerate(L):
            w = ln.split()
            if w[:1] == ["way"] and "branch" in w and w[4] not in done:
                done.add(w[4])
                c = (int(w[1]), int(w[2]))
                L[i] = ln + " from %d" % (len(mains) - mains[::-1].index(c))
        open(out, "w").write("\n".join(L))


def C(a, s):
    """the cell whose TOP corner is at screen (a, s); its centre is (a, s + 1)"""
    assert (a + s) % 2 == 0, (a, s)
    return (s + SO + a) // 2, (s + SO - a) // 2


def W(a, s):
    """a screen point (a, s) as world coordinates (for the sheet's beats)"""
    return (s + SO + a) / 2.0, (s + SO - a) / 2.0


def M(a, s):
    """the CENTRE of the cell whose top is at (a, s), as world coordinates: a way point"""
    x, y = C(a, s)
    return x + 0.5, y + 0.5


p = Pin("PIN", "Pinball Palace", "MEDIUM",
        "The course is a pinball table. Play it as the steel ball, light the lock, then again as rubber for the jackpot.",
        ["steel", "rubber"], palette="1", medals=(60, 75))
FIELD, LANE, RAMPC, GAL, GLASS = (120, 200, 230), (230, 200, 120), (220, 140, 220), (240, 240, 250), (150, 110, 200)
for s_, c_ in (("F", FIELD), ("L", LANE), ("R", RAMPC), ("G", GAL)):
    p.col(s_, c_)

# heights: the playfield steps half a unit down, head to foot (every ball rolls a half step, both ways)
ZB, ZT, Z2, Z4 = 6.5, 6, 5.5, 5          # the arch band, the top lanes, the bumpers' and saucer's tier, the slingshots'
ZG = ZB + 1                              # the JACKPOT gallery: a unit over the band (rubber's Hop climbs it, steel's not)
ZL = ZB                                  # the lock's landing, the ramp's top (walled off the band)
RF, RM = Z4 - 0.5, Z2                    # the ramp's foot and its middle flat: two flights of a unit
ZQ = ZB + 1                              # the TROUGH beside the plunger lane's foot: a unit up (steel never climbs in)
PV = Z4                                  # the flippers' pivot: level with the inlanes and the post between their tips
ZP = 2                                   # the cabinet's plinth and apron
S2, S4 = 27, 41                          # where the bumpers' tier and the slingshots' tier start
SV = S4 + 6                              # the slingshots' feet: the drain's mouth
SLB = SV + 4                             # the plunger lane's foot
SE = SV + 12                             # the cabinet's foot

# 1. THE HEAD: the backglass, the jackpot gallery, the housings -------------------------------------------
p.box("wall", "G", -13, 13, 3, 7, ZG + 7, note="the BACKGLASS", col=GLASS)
if os.environ.get("PIN_MARQUEE", "0") == "1":     # (cut in the art stage's size pass: the JACKPOT sign is the head now)
    p.box("wall", "G", -7, 7, 3, 7, ZG + 9, note="...and its marquee", col=GLASS)
p.box("floor", "G", -5, 9, 7, 15, ZG, note="the JACKPOT gallery")
p.box("wall", "G", 9, 13, 7, 15, ZG + 1, note="the arch's housing")
p.box("wall", "G", -13, -5, 7, 15, ZG + 1, note="the lock's housing")
p.box("wall", "G", -5, -1, 13, 15, ZG + 0.5, note="the gallery's lip (a kerb): open only before the cup")
p.box("wall", "G", 1, 9, 13, 15, ZG + 0.5)
# 2. THE PLAYFIELD, in tiers -------------------------------------------------------------------------------
p.box("floor", "F", -3, 11, 15, 21, ZB, note="the ARCH band, across the head")
p.box("floor", "F", -5, -3, 19, 21, ZB)
p.tile("floor", "F", 0, 14, ZB)          # the GAP in the lip, a whole notch at the band's height (the planner
#                                          stands the ball on the cell before the drop targets: never a split one)
p.box("wall", "F", -7, -3, 15, 19, ZL + 1, note="the lock's wall")
p.box("wall", "F", -7, -5, 19, 23, ZL + 1)
p.box("floor", "R", -11, -7, 15, 21, ZL, note="the LOCK's landing, the ramp's top")
for a0 in (-5, -1, 3):
    p.box("floor", "F", a0, a0 + 2, 22, S2, ZT, note="a top lane")
    p.box("floor", "F", a0, a0 + 2, 21, 22, ramp=(21, 22, ZB, ZT))    # its mouth: a slope, not a drop (the ball
    #                                       stays on the ground as it turns in off the band: G3, a pan mid-flight)
for a0 in (-3, 1, 5):
    p.box("wall", "F", a0, a0 + 2, 21, S2, ZT + 1, note="a lane divider")
p.box("wall", "F", -7, -5, 23, S2, ZL + 1)
p.box("floor", "F", -7, 7, S2, S4, Z2, note="the bumpers' and the saucer's tier")
p.box("floor", "F", -5, 5, S4, SV, Z4, note="between the slingshots; its front edge is the DRAIN's mouth")
p.box("floor", "F", 5, 7, S4, SV + 2, Z4, note="the right inlane")
p.box("floor", "F", -7, -5, S4, SV + 2, Z4, note="the left inlane")
# 3. THE PLUNGER LANE (level), its TROUGH, and THE RAMP (two flights) ----------------------------------------
p.box("floor", "L", 9, 11, 21, SLB, ZB, note="the PLUNGER LANE")
p.box("floor", "L", 11, 15, SLB - 11, SLB - 3, ZQ, note="the TROUGH: the lock serves the rubber ball here")
p.box("floor", "R", -11, -9, 35, S4, RF, note="the RAMP: its foot")
p.box("floor", "R", -11, -9, 33, 35, ramp=(33, 35, RM, RF))
p.box("floor", "R", -11, -9, 25, 33, RM)
p.box("floor", "R", -11, -9, 23, 25, ramp=(23, 25, ZL, RM))
p.box("floor", "R", -11, -9, 21, 23, ZL)
# 4. THE CABINET: plinth, apron, rails ----------------------------------------------------------------------
p.box("wall", "F", 7, 17, SLB, SE, ZP, note="the cabinet's plinth")
p.box("wall", "F", 9, 11, SLB, SLB + 2, ZB + 1, note="the lane's foot")
p.box("wall", "F", -13, -9, S4, SE, ZP)
p.box("wall", "F", -9, -7, SV + 2, SE, ZP)
p.box("wall", "F", -7, 7, SE - 2, SE, ZP, note="the apron")
p.box("wall", "F", 7, 9, 21, SLB, ZB + 1, note="the right rail")
p.box("wall", "F", 11, 13, 15, SLB - 11, ZQ + 1, note="the cabinet's right side")
p.box("wall", "F", 13, 17, SLB - 13, SLB - 11, ZQ + 1, note="the trough's head, side and foot")
p.box("wall", "F", 15, 17, SLB - 11, SLB, ZQ + 1)
p.box("wall", "F", 11, 15, SLB - 3, SLB, ZQ + 1)
for a0 in (-9, -13):
    if a0 == -13:
        p.box("wall", "F", a0, a0 + 2, 15, 21, ZL + 1)
    p.box("wall", "F", a0, a0 + 2, 21, 23, ZL + 1)
    p.box("wall", "F", a0, a0 + 2, 23, 25, ramp=(23, 25, ZL + 1, RM + 1))
    p.box("wall", "F", a0, a0 + 2, 25, 33, RM + 1)
    p.box("wall", "F", a0, a0 + 2, 33, 35, ramp=(33, 35, RM + 1, RF + 1))
p.box("wall", "F", -9, -7, 35, SV + 2, Z2 + 1, note="the left rail")
p.box("wall", "F", -13, -11, 35, S4, RF + 1)
# the arch: a diagonal kicker across the lane's top corner
for a, s in ((11, 17), (10, 16), (9, 15)):
    p.tile("wall", "F", a, s, ZB + 1, bounce=True)
# 5. THE SLINGSHOTS: bounce walls, their points to the middle ------------------------------------------------
for sg in (1, -1):
    for a, s in ((4, S4 + 1), (4, S4 + 3), (3, S4 + 2)):
        p.tile("wall", "F", sg * a, s, Z4 + 1, bounce=True)
    for s in (S4, S4 + 2, S4 + 4):
        p.tile("wall", "F", sg * 5, s, Z4 + 1, half="left" if sg > 0 else "right")
# 6. THE SPINNER's house, the lane guide, the flippers' ends --------------------------------------------------
p.tile("floor", "F", -6, S4 - 1, Z2 + 1)
for a, s in ((-7, S4), (-8, S4 + 1), (-8, S4 - 1), (-9, S4)):
    p.tile("wall", "F", a, s, Z4 + 3.5, col=(250, 250, 250))
p.tile("wall", "F", -9, S4 - 2, Z2 + 0.5)
p.tile("wall", "F", -10, S4 - 1, Z2 + 0.5)
p.tile("floor", "R", -11, S4 - 4, RF)   # the spinner's exit rolls out -x: a whole cell for it to roll onto
for sg in (1, -1):
    p.tile("floor", "F", sg * 6, SV + 1, Z4)
    p.tile("floor", "F", sg * 5, SV + 2, Z4)
p.tile("floor", "F", 0, SV + 7, PV)       # the post between the flippers' tips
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
p.flag(*C(6, S4 + 1), ball="steel", name="flag 0")
x, y = C(4, SV + 3)
p.seesaw(x, y, x + 1, y + 4, "y", PV, rest="+", period=128, flat=52)
x, y = C(-4, SV + 3)
p.seesaw(x, y, x + 4, y + 1, "x", PV, rest="-", period=128, flat=52, seed=32)
p.gate(*C(-6, S4 + 5), ch="ring", along="y")
p.gate(*C(-6, S4 + 3), ch="plus", along="y")
p.windmill(*C(-6, S4 + 1), out=C(-10, S4 - 3))
for (a, s), f in (((-10, S4 - 5), "-x"), ((-10, 28), "-y"), ((-10, 26), "-x")):
    p.boost(*C(a, s), face=f)
# THE LOCK: a teleport on the landing serves the ball into the trough, over the RUBBER pad
QO = C(14, SLB - 9)                        # the trough's top cell: the lock's exit; it rolls the ball +y,
p.teleport(C(-8, 16), QO, out="+y")        # over the pad and down a unit into the lane under the plunger
p.pad("rubber", QO[0], QO[1] + 1)
p.flag(*C(12, SLB - 7), ball="rubber", name="flag 1")   # past the pad, off the lock's OUT (a flag there is ink
#                                          where the OUT must not be a hole: --selfcheck courses item 3)
# the DROP TARGETS: pop-up spikes on the band before the gallery's gap (steel rolls over them, rubber waits)
p.popspikes([C(-1, 15), C(0, 16), C(1, 15)], 64, 32, seed=0, step=0)
p.cup(*C(0, 10))                           # the JACKPOT
p.bumper(*C(-4, 8))                        # the jackpot's lamps
p.bumper(*C(4, 8))
p.exit("JACKPOT")
# the clocks are SCORE-REEL BACKBOXES (pin/CLOCKS.md): white digits on a black reel window, the ball-in-play lamps
# going out down the table (three, two, one).  Frames the tool has not got yet (clocks/frames.py, the study's
# scratch): until tools/bbcourse.py has `reel0` - `reel2` the course names the stock crystal, and a re-emit
# picks the frames up by itself the moment the tool has the names
CLOCK_FRAMES = ("reel0", "reel1", "reel2")


def _frames():
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES):
            return tuple("%s ink white" % f for f in CLOCK_FRAMES)
    except Exception:
        pass
    return (None,) * 3


_FR = _frames()
p.clock(*C(14, SLB + 1), z=ZP - 0.5, name="start", own_tile=True, frame=_FR[0])
p.clock(*C(-8, 36), z=RF, name="ramp", own_tile=True, frame=_FR[1])
p.clock(*C(8, 8), z=ZG, name="gallery", frame=_FR[2])


# THE CELLS NO BALL IS IN (SPEC.md 142.53; LODE.md section 11 is the method, btop/sketch.py's the same function):
# `noocclude` on the void within 3 cells of the table less the FALL ZONE of every open edge (ZONE_OUT cells out,
# widening to 2 each side).  The cabinet is walled all round, so the only open edges are the drain's (the
# flippers and the slingshots' feet) and nothing else: the masks and records cut for a ball outside the cabinet,
# which no ball can be, were bytes (the ART stage's size pass, pin/ART.md)
from penkit import DIRV                     # noqa: E402
ZONE_OUT = 4


def noocclude(p, keep=()):
    floors = set(p.cells)
    zone = set(keep)
    for (x, y) in floors:
        for side, (a, b) in DIRV.items():
            n = (x + a, y + b)
            if n in floors or n in p.walls:
                continue
            for i in range(0, ZONE_OUT):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    cells = band - floors - set(p.walls) - zone - set(CLOCK_TILES) - IDLE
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
    p.comment("the cells no ball is in (PIN.md section 11, the art stage): the void outside the cabinet")
    for x0, y0, x1, y1 in sorted(rects, key=lambda r: (r[1], r[0])):
        p.raw("noocclude rect %d %d %d %d" % (x0, y0, x1, y1))
    return len(cells), len(rects)


IDLE = set()                  # cells the full compile reports a `noocclude` does nothing at (left out: no stale line)
CLOCK_TILES = (C(14, SLB + 1), C(-8, 36))
if os.environ.get("PIN_NOOCC", "0") == "1":     # (MEASURED: it saves nothing here - no ball position is outside the cabinet)
    noocclude(p)

# THE ART (pin/art.py draws the files and places them; pin/ART.md): paint only, no mask
sys.path.insert(0, HERE)
import art as ART                           # noqa: E402
if os.environ.get("PIN_ART", "1") == "1":
    p.comment("ART (docs/plans/bonanza-courses/pin/art.py draws the files and places them: pin/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)


def route(*pts):
    """points (a, s) in the sheet's screen coordinates, each the TOP of a whole cell (its centre is the way);
    the string "fly" before a point makes its leg a flight on the sheet"""
    out, arcs, fly = [], set(), False
    for q in pts:
        if q == "fly":
            fly = True
            continue
        if fly:
            arcs.add(len(out))
            fly = False
        out.append(M(q[0], q[1]))
    return out, arcs


LAUNCH = [(10, SLB - 5), (10, SLB - 7), "fly", (10, 34), (10, 22), (8, 18), (4, 18)]
p.route, arcs = route(
    # the first pass: steel
    *LAUNCH, (-2, 18), (-4, 22), (-4, 24), (-4, 28), (-2, 30), (0, 32), "fly", (5, SP + 1),
    (6, S4 - 3), (6, S4 + 1), (6, SV - 1), (5, SV + 2), (0, SV + 7), (-5, SV + 2), (-6, SV - 1), (-6, S4 + 3),
    (-6, S4 + 1), (-10, S4 - 5), (-10, 30), (-10, 26), (-10, 18), (-8, 16),
    # the second pass: rubber
    (14, SLB - 9), (12, SLB - 7), (10, SLB - 5), (10, SLB - 7), "fly", (10, 34), (10, 22), (8, 18), (4, 18), (0, 18), (0, 16),
    (0, 12), (0, 10))
p.arcs |= {("main", i) for i in arcs}

p.branches["BONUS"] = route((4, 18), (0, 22), (0, 24), (0, 18), (0, 16), (0, 12), (0, 10))[0]
BONUS_FROM = (4, 18)          # the branch forks at the RUBBER pass's visit of this way (the steel pass makes one too)


def beat(a, s, title, text, z=None):
    p.beat(*W(a, s), title, text, z=z)


beat(10, SLB - 6, "The plunger", "Roll into the plunger at the lane's foot. It fires the steel ball up the "
     "lane, the booster arrows carry it on, and the kicker across the top corner turns it onto the table.")
beat(-4, 25, "The top lanes", "Three lanes under the arch. The left one holds the first LOCK light: a plate "
     "to roll over. The middle lane holds an extra ball and the right one bonus time.")
beat(0, S2 + 3.5, "The bumpers", "Three bumpers in a triangle. The magnets on the two posts tug the steel "
     "ball off its line as it passes; they do nothing to rubber.")
beat(0, SP + 1, "The saucer", "Drop into the hole. It kicks the ball out to the right, onto a diamond of sand "
     "where it lands dead, beside the second LOCK light: the plate below it.", z=Z2)
beat(0, SV + 6.5, "The flippers", "A flag first. The two flippers are see-saws on a timer: they droop to a "
     "post over the drain, then come level. Cross on the level. A magnet at the head of each one pulls a "
     "steel ball back up from the drain.", z=PV)
beat(-6, S4 + 3, "The lock lane and the spinner", "With both lights lit, the two gates in the left inlane "
     "are open. Behind them the spinner takes the ball through the rail and throws it onto the ramp.")
beat(-10, 28, "The ramp and the lock", "Two flights up the table's side. The lock at the top swallows the "
     "steel ball and serves a rubber one into the trough beside the plunger: multiball.")
beat(12, SLB - 8, "The second ball", "Rubber, from the trough: fire it up the lane again. No magnet will "
     "save it now.")
beat(0, 13, "The jackpot", "The gallery is a step steel could not climb. The drop targets guard its one "
     "gap: wait for them to drop, and Hop up to the cup.", z=ZG)

if __name__ == "__main__":
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else BBC
        if os.path.exists(out) and "--force" not in sys.argv:
            sys.exit("sketch.py: %s exists; --force to re-emit it" % out)
        p.write_bbc(out)
        print("wrote %s" % out)
    else:
        work = os.path.join(ROOT, "build", "bzproto", "pin")
        os.makedirs(work, exist_ok=True)
        tmp = os.path.join(work, "pin.bbc")
        p.write_bbc(tmp)
        pic, meta = p.picture(tmp, work)
        p.sheet(pic, meta, os.path.join(HERE, "sheet.png"))
        p._crop.save(os.path.join(work, "crop.png"))
        print("sheet.png; the route %.0f tiles%s" % (p.route_tiles(p.route), "".join(
            "; %s %.0f" % (n, p.route_tiles(r)) for n, r in p.branches.items())))
