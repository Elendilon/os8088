"""ROUNDHOUSE JUNCTION's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: on `palette 2 ground 1` the tool's BLK (0) is the table's dark BLUE on the CGA (every edge and the
digits' default ink), CYN (1) light cyan, MAG (2) light RED, WHT (3) white; on the Hercules 0 is black, 1 and 2
one grey checker, 3 white.

The four clocks, in the course file's order: the STATION (9, 31, the start), the SIGNAL BOX (29, 10, about 14 s
in), the PIER (38, 29, exit 1) and the SUMMIT halt (13, 6, exit 0).

  tank   a railway WATER TOWER: a riveted tank on a brick pier, its conical red roof and a ball finial, the digits
         on a white band round the tank, the WATER LEVEL in a gauge glass above them, and the leather hose of the
         water crane hanging off its side.  The engine has been drinking: the level FALLS down the course -
           tank0 (station)  FULL, the glass all cyan to the brim, a drip at the hose
           tank1 (signal)   two thirds
           tank2 (pier)     a third: the glass mostly empty
           tank3 (summit)   a third, as the pier's (the two finishes are the same distance on)
  sema   a SEMAPHORE SIGNAL: a lattice post (paint), a ladder, the digits on the lamp case's white face, and the
         red ARM with its white band.  The arm COMES OFF as the line clears down the course -
           sema0 (station)  ON: horizontal, danger
           sema1 (signal)   half off, 22 degrees
           sema2 / sema3    OFF: 45 degrees, line clear to the finish

Thin parts (the hose, the tank's legs' braces, the lattice post, the ladder) are PAINT (`put(..., "shadow")`), not
the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in every block it crosses)."""
import math

CONCEPTS = {
    "tank": [("tank0", ""), ("tank1", ""), ("tank2", ""), ("tank3", "")],
    "sema": [("sema0", ""), ("sema1", ""), ("sema2", ""), ("sema3", "")],
}
BASE = "crystal"
TANK_LEVEL = {0: 1.0, 1: 0.6, 2: 0.25, 3: 0.25}         # the gauge's water, a fraction of its rows
SEMA_DEG = {0: 0.0, 1: 22.0, 2: 45.0, 3: 45.0}


def _tank(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, n = a.cx, a.cy, a.fx, a.n
    wx0, wx1, wy0, wy1 = a.win
    hw = 4 * n + 5                                  # the tank's half width
    tl, tr = int(fx - hw), int(fx + hw)
    gy0, gy1 = wy0 - 9, wy0 - 3                     # the GAUGE glass's rows, over the digits' band
    rim, bot = gy0 - 2, wy1 + 3                     # the tank's top and its bottom
    B._clock_top_shadow(a, 3, 12.0, 3.6)
    # the PIER: a brick column from the tank to the tile (4 px, geometry: it is the clock's post)
    a.column(int(fx) - 2, bot + 1, cy - 2, lit=WHT, shade=MAG)
    for y in range(bot + 3, cy - 2, 4):             # its courses (paint over the post's face)
        a.put(int(fx) - 1, y, BLK, "shadow")
    for (sx, d) in ((tl + 3, -1), (tr - 3, 1)):     # two STAYS from the tank's ends to the pier's foot (paint)
        for k in range(0, cy - 3 - bot):
            x = sx + int(round(-d * k * (hw - 4) / float(max(1, cy - 3 - bot))))
            a.put(x, bot + 1 + k, BLK, "shadow")
    # the TANK: riveted iron, the white band the digits are on, the gauge glass above it
    lvl = TANK_LEVEL[pos]
    water_top = gy1 - int(round((gy1 - gy0 + 1) * lvl))       # (full: the surface row over the glass's top)
    tank = {(x, y) for y in range(rim, bot + 1) for x in range(tl, tr + 1)}

    def tink(x, y):
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return WHT                              # the digits' band
        if wx0 - 1 <= x <= wx1 + 1 and gy0 <= y <= gy1:
            if y > water_top:
                return CYN                          # the WATER in the gauge glass
            if y == water_top:
                return WHT                          # its surface, catching the light
            return WHT if (x == wx0 and y < gy0 + 3) else BLK                # the empty glass, dark; a glint
        if y in (rim, rim + 1) or y in (bot, bot - 1) or y == wy0 - 2 or y == wy1 + 2:
            return MAG                              # the iron hoops
        if x <= tl + 2:
            return WHT                              # the lit end
        if x >= tr - 2:
            return MAG if (x + y) & 1 else BLK      # the shaded end
        return MAG if (x * 3 + y) % 7 else WHT      # the plates and their rivets
    a.blob(tank, tink)
    for y in range(gy0 - 1, gy1 + 2):               # the gauge's frame
        a.put(wx0 - 2, y, BLK)
        a.put(wx1 + 2, y, BLK)
    # the ROOF: a low red cone over the rim, a ball finial
    roof = set()
    for k in range(5):
        h = hw + 2 - 3 * k
        roof |= {(x, rim - 1 - k) for x in range(int(fx - h), int(fx + h) + 1)}
    a.blob(roof, B._lit3(int(fx - hw - 2), int(fx + hw + 2)))
    a.pattern((".KK.", "KWMK", "KMMK", ".KK."), int(fx) - 2, rim - 9)
    # the water crane's HOSE off the tank's lit end (paint): an arm, a hanging leather bag, its nozzle
    for x in range(tl - 6, tl):
        a.put(x, wy0, BLK, "shadow")
        a.put(x, wy0 + 1, MAG, "shadow")
    for y in range(wy0 + 2, wy1 + 7):
        a.put(tl - 6, y, BLK, "shadow")
        a.put(tl - 5, y, MAG if y % 3 else BLK, "shadow")
    if pos == 0:                                    # a fresh drip under the nozzle: it is still filling
        a.put(tl - 6, wy1 + 9, CYN, "shadow")
        a.put(tl - 6, wy1 + 10, WHT, "shadow")
    return a.done(tops)


def _sema(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 3, 9.0, 3.0)
    px = wx1 + 3                                    # the POST's left edge, right of the lamp case
    top = wy0 - 12
    for y in range(top, cy - 1):                    # the lattice post (paint): two rails and the zigzag between
        a.put(px, y, BLK, "shadow")
        a.put(px + 3, y, BLK, "shadow")
        a.put(px + 1 + ((y // 2) % 2), y, WHT, "shadow")
    a.pattern(("KKKKKK", "KWWWWK", ".KKKK."), px - 1, top - 3)     # its cap
    for y in range(wy1 + 4, cy - 1, 3):             # the LADDER's rungs beside it (paint)
        for x in range(px + 5, px + 9):
            a.put(x, y, BLK, "shadow")
    for y in range(wy1 + 4, cy - 1):
        a.put(px + 5, y, BLK, "shadow")
        a.put(px + 8, y, BLK, "shadow")
    # the LAMP CASE round the digits (the field), its hood
    case = {(x, y) for x in range(wx0 - 2, wx1 + 3) for y in range(wy0 - 3, wy1 + 3)}
    a.blob(case, lambda x, y: WHT if (wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1) else MAG)
    hood = {(x, wy0 - 4 - k) for k in range(2) for x in range(wx0 - 1 + k, wx1 + 2 - k)}
    a.blob(hood, lambda x, y: BLK)
    # the ARM: from the post's top, pointing left over the lamp; red, a white band near its end
    ang = math.radians(SEMA_DEG[pos])
    ax, ay = px + 1, top + 2
    L = 20
    for i in range(-2, L):
        bx, by = ax - i * math.cos(ang), ay - i * math.sin(ang)        # an UPPER-quadrant arm: it rises off
        for j in range(-1, 2):
            x, y = int(round(bx - j * math.sin(ang))), int(round(by + j * math.cos(ang) * 1.0)) + (1 if j > 0 else 0)
            band = 12 <= i <= 14
            a.put(x, y, BLK if abs(j) == 1 and not band else (WHT if band else MAG))
    # the spectacle (the arm's coloured glasses) at its hinge
    a.pattern((".KK.", "KCCK", "KMMK", ".KK."), px - 3, top + 4)
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["tank%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _tank(B, p, x0, y0, tops, q))(_k)
    DRAW["sema%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _sema(B, p, x0, y0, tops, q))(_k)
