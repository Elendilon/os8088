"""BROADSIDE BAY's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23).
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 2 ground 1` the tool's BLK (0) is the night sea's dark BLUE on the CGA (every edge, and the
digits' default ink), CYN (1) light cyan, MAG (2) light RED, WHT (3) white; on the Hercules 0 is black, 1 and 2
one grey checker, 3 white - so every form is carried by white and black as well.

The four clocks, in the course file's order: the MINNOW (38, 31, the start), the GALLEON's poop (8, 36), the COVE
(13, 20, the X's) and the WRECK (25, 48, the sunken chest's).

  keg    a POWDER KEG on a low cradle, the digits on its white middle hoop; a FUSE from its bung BURNS DOWN the
         course - the clock shows time running out by what it does, in the course's own voice (the broadside):
           keg0 (minnow)   a LONG fuse curling up, a first spark at its tip
           keg1 (galleon)  half the fuse left, the spark bigger
           keg2 (cove)     a STUB, the spark flaring: the X is the last chance
           keg3 (wreck)    the keg went down with the ship: no fuse, weed on its staves, BUBBLES rising
  bell   a SHIP'S BELL on a bracket (BAY.md 9's proposal), the digits on its white waist band; the bracket says
         where: a sloop's rope (minnow), a lantern over it (galleon), crossed oars in the sand (cove), weed and a
         list (wreck)
  helm   a SHIP'S WHEEL on a pedestal, the digits on its white hub; the wheel TURNS a spoke's eighth along the
         course, and the wreck's has lost two handles

Thin parts (the fuse, the spark, the bubbles, the bell's rope and oars, the wheel's spokes and handles) are PAINT
(`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in every
block it crosses).  The keg stands on its tile: it is tall enough that its top hoop, painted white, is the digits'
field at the clocks' usual height (no `digits` offset)."""
import math

CONCEPTS = {
    "keg": [("keg0", ""), ("keg1", ""), ("keg2", ""), ("keg3", "")],
    "bell": [("bell0", ""), ("bell1", ""), ("bell2", ""), ("bell3", "")],
    "helm": [("helm0", ""), ("helm1", ""), ("helm2", ""), ("helm3", "")],
}
BASE = "crystal"

# ---- keg -------------------------------------------------------------------------------------------------------
# the fuse as a polyline off the bung (dx, dy px from the bung's top), drawn to FUSE_LEN[pos] of its points
_FUSE = [(0, 0), (0, -2), (1, -4), (3, -5), (5, -5), (6, -7), (6, -9), (5, -11), (3, -12), (1, -12), (0, -14),
         (0, -16), (1, -18), (3, -19)]
FUSE_LEN = {0: 14, 1: 8, 2: 3, 3: 0}
_SPARK = {0: ("..W..", ".WMW.", "..W.."),
          1: ("W...W", ".WMW.", "WMWMW", ".WMW.", "W...W"),
          2: ("..W...W..", "W..WMW..W", ".WMWWWMW.", "..WWKWW..", ".WMWWWMW.", "W..WMW..W", "..W...W..")}


def _keg(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5                                   # the keg's axis
    top, bot = wy0 - 6, cy - 2                      # its lid's rim row and its foot, on the tile
    hw0 = 4 * a.n + 4.0                             # its half width at the ends; it bulges 2.5 px at the middle
    B._clock_top_shadow(a, 5, 13.0, 4.0)

    def half(y):
        t = (y + 0.5 - top) / float(bot - top)
        return hw0 + 2.5 * math.sin(math.pi * min(1.0, max(0.0, t)))
    body = {(x, y) for y in range(top, bot + 1) for x in range(int(math.floor(kx - half(y) + 0.5)),
                                                             int(math.floor(kx + half(y) + 0.5)))}
    band = set(range(wy0 - 1, wy1 + 2))            # the top hoop's band, painted white: the digits' field
    hoops = {bot - 5, bot - 4}                      # an iron hoop near the foot, and one under the band
    mid = (wy1 + 2 + bot - 6) // 2
    hoops |= {mid, mid + 1}
    weed = {int(kx - 6), int(kx - 1), int(kx + 5)}

    def ink(x, y):
        u = (x + 0.5 - kx) / half(y)                # -1 .. 1 across the staves
        if y in band:
            return WHT
        if y in hoops:
            return BLK if (y - min(hoops)) % 2 else (WHT if u < -0.2 else CYN)
        if pos == 3 and x in weed and (y + x) % 5 != 0 and y < bot - 3:
            return CYN                              # weed hanging off the wreck's keg
        if (abs(u + 0.3) < 0.08 or abs(u - 0.3) < 0.08) and (y & 1):
            return BLK                              # two staves' seams, a dotted line each
        if u < -0.78:
            return WHT                              # the lit side
        if u > 0.5 and (x + y) & 1:
            return BLK                              # the shade
        return MAG
    a.blob(body, ink)
    lid = B._ellipse(kx, top + 0.5, hw0 - 0.5, 2.6, int(kx - hw0) - 1, int(kx + hw0) + 1, top - 3, top + 2)
    for (x, y) in lid:                              # the lid: a lit ellipse over the body's top row
        edge = any((x + dx, y + dy) not in lid for dx, dy in ((1, 0), (-1, 0), (0, -1)))
        a.put(x, y, BLK if edge else (WHT if x < kx - 3 else CYN))
    bx, by = int(kx) + 3, top - 2                   # the BUNG, right of the lid's middle
    a.pattern(("KWK", "KMK"), bx - 1, by - 1)
    n = FUSE_LEN[pos]
    if n:                                           # the FUSE (paint): a white cord with a dark side
        pts = [(bx + dx, by - 1 + dy) for dx, dy in _FUSE[:n]]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            m = max(abs(xb - xa), abs(yb - ya), 1)
            for k in range(m + 1):
                x, y = int(round(xa + (xb - xa) * k / float(m))), int(round(ya + (yb - ya) * k / float(m)))
                a.put(x, y, WHT, "shadow")
                if (x + 1, y) not in a.out:
                    a.put(x + 1, y, BLK, "shadow")
        sx, sy = pts[-1]
        rows = _SPARK[min(pos, 2)]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".":
                    a.put(sx - len(r) // 2 + i, sy - len(rows) // 2 + j - 1,
                          {"W": WHT, "M": MAG, "K": BLK}[ch], "shadow")
    else:                                           # the wreck: bubbles rising off it (paint)
        for (dx, dy, r) in ((-2, -5, 1), (2, -11, 1), (-1, -18, 2), (3, -25, 1)):
            ox, oy = bx + dx, by + dy
            for y in range(oy - r - 1, oy + r + 2):
                for x in range(ox - r - 1, ox + r + 2):
                    d = math.hypot(x - ox, y - oy)
                    if d <= r + 0.5:
                        a.put(x, y, BLK if d < r - 0.4 else WHT, "shadow")
    return a.done(tops)


# ---- bell ------------------------------------------------------------------------------------------------------
def _bell(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    crown, lip = wy0 - 8, wy1 + 5
    B._clock_top_shadow(a, 3, 10.0, 3.4)

    def half(y):
        t = (y + 0.5 - crown) / float(lip - crown)
        return 4.0 + 8.5 * t ** 0.7 + (3.0 if y >= lip - 2 else 0.0)
    body = {(x, y) for y in range(crown, lip + 1) for x in range(int(math.floor(kx - half(y) + 0.5)),
                                                                int(math.floor(kx + half(y) + 0.5)))}
    metal = CYN if pos == 3 else MAG

    def ink(x, y):
        if wy0 - 1 <= y <= wy1 + 1 and abs(x + 0.5 - kx) < half(y) - 1.2:
            return WHT                              # the waist band: the digits' field
        u = (x + 0.5 - kx) / half(y)
        if u < -0.55:
            return WHT
        if u > 0.5 and (x + y) & 1:
            return BLK
        if pos == 3 and (x * 3 + y * 5) % 7 == 0:
            return CYN
        return metal
    a.blob(body, ink)
    a.pattern(("KKK", "KWK", "KKK"), int(kx) - 1, crown - 3)            # the crown's eye
    post = cx - 16 + 2 if pos != 2 else None
    if pos in (0, 1, 3):                            # the BRACKET: a post at the tile's left, an arm over the bell
        px_ = cx - 12
        for y in range(crown - 6, cy - 1):
            a.put(px_, y, BLK, "shadow")
            a.put(px_ + 1, y, WHT, "shadow")
        for x in range(px_, int(kx) + 2):
            a.put(x, crown - 6, BLK, "shadow")
            a.put(x, crown - 5, WHT, "shadow")
        for y in range(crown - 4, crown - 3):
            a.put(int(kx), y, BLK, "shadow")
    if pos == 0:                                    # a bell-rope hanging off its lip
        for y in range(lip + 1, lip + 9):
            a.put(int(kx) + 6 + (y % 2), y, WHT, "shadow")
    if pos == 1:                                    # a lantern on the arm's end
        a.pattern(("..K..", ".KWK.", "KWMWK", "KWWWK", ".KKK."), cx - 14, crown - 12)
    if pos == 2:                                    # two OARS crossed over it, their blades in the sand
        for s in (-1, 1):
            for k in range(0, 40):
                x, y = int(kx + s * (12 - k * 0.6)), crown - 8 + k
                if y < cy:
                    a.put(x, y, WHT, "shadow")
                    a.put(x + 1, y, BLK, "shadow")
    return a.done(tops)


# ---- helm ------------------------------------------------------------------------------------------------------
def _helm(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    kx, ky = fx - 0.5, fy - 0.5
    R = 15.0
    B._clock_top_shadow(a, 3, 10.0, 3.4)
    for y in range(int(ky) + 8, cy - 1):            # the pedestal
        for k, ink in enumerate((BLK, WHT, MAG, MAG, BLK)):
            a.put(int(kx) - 2 + k, y, ink)
    ang0 = pos * math.pi / 32
    for i in range(8):                              # the spokes and their handles (paint)
        if pos == 3 and i in (2, 5):
            continue
        t = ang0 + i * math.pi / 4
        for r in range(9, 22):
            x, y = int(round(kx + r * math.cos(t))), int(round(ky + 0.8 * r * math.sin(t)))
            a.put(x, y, WHT if r < 19 else MAG, "shadow")
    rim = {(x, y) for y in range(int(ky - R), int(ky + R) + 1) for x in range(int(kx - R) - 1, int(kx + R) + 2)
           if 12.0 <= math.hypot(x + 0.5 - kx, (y + 0.5 - ky) / 0.8) <= R}
    a.blob(rim, lambda x, y: WHT if x < kx - 6 else MAG)
    hub = {(x, y) for y in range(a.win[2] - 1, a.win[3] + 2) for x in range(a.win[0] - 1, a.win[1] + 2)
           if math.hypot((x + 0.5 - kx) / 11.0, (y + 0.5 - ky) / 7.0) <= 1.0}
    a.blob(hub, lambda x, y: WHT)
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["keg%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _keg(B, p, x0, y0, tops, q))(_k)
    DRAW["bell%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _bell(B, p, x0, y0, tops, q))(_k)
    DRAW["helm%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _helm(B, p, x0, y0, tops, q))(_k)
