"""SUGAR RUSH's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23).
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 1 ground 1` the tool's BLK (0) is the void's dark BLUE on the CGA (every edge, and the digits'
default ink), CYN (1) cyan, MAG (2) magenta (the shop's pink), WHT (3) white; on the Hercules 0 is black, 1 and 2
one grey checker, 3 white - so every form is carried by white and blue as well.

The three clocks, in the course file's order: the MACHINE (8, 8, beside the globe the ball starts in), the
FOREST (29, 41, west of the lollipop bumpers) and the CAKE (54, 48, east of tier 1, beside the climb).

  gumb   a GUMBALL MACHINE - the glass globe the course starts in, on a pink stand with a coin plate and a
         chute: the crystal's own silhouette (ball, post, plinth) and blocks - the digits on a white label
         across the globe; the globe EMPTIES down the course, the clock showing time running out by what it
         does, in the shop's own voice:
           gumb0 (machine)  full to the lid
           gumb1 (forest)   half: the bottom and the label's flanks; one gumball out on the tile
           gumb2 (cake)     a last few on the bottom; three gumballs out on the tile
  cndl   a BIRTHDAY CANDLE on a saucer, striped pink and white, the digits on a white band round it; it BURNS
         DOWN to the cake: tall at the machine, half at the forest, a dripping stub at the cake
  lolly  a LOLLIPOP on its stick in a sugar cube: the swirl round the label UNWINDS (is licked away) down the
         course: three turns, two, a last curl

Thin parts (the gumballs out on the tile, the saucer's rim) are PAINT (`put(..., "shadow")`), not the clock's
geometry: the guide's top note on art (a thin keyed part cuts a mask in every block it crosses).  No frame uses
a `digits` offset: the digits sit where the crystal's do, so G9 - G12 are the crystal's."""
import math

CONCEPTS = {
    "gumb": [("gumb0", ""), ("gumb1", ""), ("gumb2", "")],
    "cndl": [("cndl0", ""), ("cndl1", ""), ("cndl2", "")],
    "lolly": [("lolly0", ""), ("lolly1", ""), ("lolly2", "")],
}
BASE = "crystal"


def _label(a, x, y):
    """the digits' white label and its blue edge -> ink, or None off it"""
    BLK, WHT = 0, 3
    wx0, wx1, wy0, wy1 = a.win
    if wx0 <= x <= wx1 and wy0 <= y <= wy1:
        return WHT
    if (x in (wx0 - 1, wx1 + 1) and wy0 <= y <= wy1) or (y in (wy0 - 1, wy1 + 1) and wx0 <= x <= wx1):
        return BLK
    return None


# ---- gumb: the GUMBALL MACHINE ---------------------------------------------------------------------------------
# the globe stands OVER the digits (round them, a crystal-sized globe left a rim too thin for a gumball: the first
# draw, CLOCKS.md); the digits are the price plate on the machine's pink body
GUM_FILL = {0: -99, 1: 0, 2: 6}                   # the gumballs' top row, px off the globe's centre (0 full .. 2 few)
GUM_OUT = {0: (), 1: ((10, 2),), 2: ((10, 2), (-8, 4), (13, 5))}   # gumballs out on the tile (paint), off its centre
_GUM = (".X.", "XXX", ".X.")


def _gumb(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    B._clock_top_shadow(a, 4, 10.0, 3.4)
    for k, (dx, dy) in enumerate(GUM_OUT[pos]):     # the gumballs it has let out, on the tile (paint)
        ink = (MAG, CYN, WHT)[k % 3]
        for j, row in enumerate(_GUM):
            for i, ch in enumerate(row):
                if ch == "X":
                    a.put(cx + dx + i - 1, cy + dy + j - 2, BLK if (i, j) == (2, 2) else ink, "shadow")
    foot = {(x, y) for y in range(cy - 5, cy + 1) for x in range(cx - 7, cx + 7)}    # the foot on the tile
    a.blob(foot, lambda x, y: WHT if x < cx - 3 else (BLK if x > cx + 2 and (x + y) & 1 else MAG))
    by1 = wy1 + 7                                   # the BODY round the plate: pink, lit left, a chute under it
    body = {(x, y) for y in range(wy0 - 4, by1 + 1) for x in range(wx0 - 4, wx1 + 5)
            if not (y == by1 and x in (wx0 - 4, wx1 + 4))}

    def bodyink(x, y):
        lab = _label(a, x, y)
        if lab is not None:
            return lab
        if y <= wy0 - 3:
            return WHT if x < kx - 2 else MAG       # its lid
        if wy1 + 3 <= y <= wy1 + 5 and kx - 2 <= x <= kx + 2:
            return BLK if y > wy1 + 3 else MAG      # the chute's mouth
        if x <= wx0 - 2:
            return WHT
        if x >= wx1 + 3 and (x + y) & 1:
            return BLK
        return MAG
    a.blob(body, bodyink)
    for y in range(by1 + 1, cy - 5):                # the LEG: a pink post
        for x, ink in ((int(kx) - 2, BLK), (int(kx) - 1, WHT), (int(kx), MAG), (int(kx) + 1, MAG), (int(kx) + 2, BLK)):
            a.put(x, y, ink)
    gx0, gy0, rx, ry = kx, wy0 - 13, 12.0, 10.0     # the GLOBE over the body
    globe = {(x, y) for y in range(int(gy0 - ry) - 1, int(gy0 + ry) + 2) for x in range(int(kx - rx) - 1, int(kx + rx) + 2)
             if ((x + 0.5 - gx0) / rx) ** 2 + ((y + 0.5 - gy0) / ry) ** 2 <= 1.0}
    top = gy0 + GUM_FILL[pos]
    balls = {}                                      # the gumballs: a staggered lattice, coloured by hash
    for j, gy in enumerate(range(int(gy0 - ry) + 3, int(gy0 + ry), 3)):
        for gx in range(int(kx - rx) + 3 + (j & 1) * 2, int(kx + rx) - 1, 4):
            if gy < top or ((gx + 0.5 - gx0) / (rx - 2.5)) ** 2 + ((gy + 0.5 - gy0) / (ry - 2.5)) ** 2 > 1.0:
                continue
            ink = (MAG, WHT, BLK, MAG, WHT)[(gx * 7 + gy * 3) % 5]
            for i, row in enumerate(_GUM):
                for k, ch in enumerate(row):
                    if ch == "X":
                        balls[(gx + k - 1, gy + i - 1)] = ink

    def glass(x, y):
        if (x, y) in balls:
            return balls[(x, y)]
        u, v = (x + 0.5 - gx0) / rx, (y + 0.5 - gy0) / ry
        if -0.72 < u < -0.4 and -0.75 < v < -0.2:
            return WHT                              # the glass's glint
        if u + v > 0.75 and (x + y) & 1:
            return BLK                              # its shade
        return CYN
    a.blob(globe, glass)
    a.pattern((".KKKK.", "KWMMMK", "KMMMMK"), int(kx) - 2, int(gy0 - ry) - 3)     # the lid's knob
    return a.done(tops)


# ---- cndl: the BIRTHDAY CANDLE ---------------------------------------------------------------------------------
CNDL_TOP = {0: 20, 1: 11, 2: 4}                   # the wax's top, px over the label's top row


def _cndl(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    for (x, y) in B._ellipse(cx, cy - 1, 12.0, 4.2, cx - 13, cx + 13, cy - 6, cy + 4):   # the saucer (paint)
        e = ((x + 0.5 - cx) / 12.0) ** 2 + ((y + 0.5 - cy + 1) / 4.2) ** 2
        a.put(x, y, BLK if e > 0.72 else (WHT if x < cx else CYN), "shadow")
    hb = wx1 - wx0 + 3                              # the candle as wide as the label and its edge
    xl = fx - hb // 2 - 1
    t = wy0 - CNDL_TOP[pos]
    body = {(x, y) for y in range(t, cy - 1) for x in range(xl, xl + hb + 1)}

    def wax(x, y):
        lab = _label(a, x, y)
        if lab is not None:
            return lab
        if y <= t + 1:
            return WHT                              # the molten top
        if pos == 2 and y < wy0 - 1 and (x * 5) % 7 < 3:
            return WHT                              # the stub's drips
        if x <= xl + 2:
            return WHT if ((y - x) // 3) & 1 else CYN   # the lit side
        if x >= xl + hb - 2 and (x + y) & 1:
            return BLK
        return MAG if ((y - x) // 3) & 1 else WHT   # the spiral stripes
    a.blob(body, wax)
    wk = fx - 1
    for y in range(t - 3, t):                       # the wick
        a.put(wk, y, BLK)
    a.pattern(("..W..", ".WCW.", ".WCW.", "WCMCW", "WCMCW", ".WWW."), wk - 2, t - 9)   # the flame
    return a.done(tops)


# ---- lolly: the LOLLIPOP ---------------------------------------------------------------------------------------
LOLLY_TURNS = {0: 3.0, 1: 2.0, 2: 0.9}


def _lolly(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    rx, ry = 4 * n + 7, 10
    B._clock_top_shadow(a, 4, 9.0, 3.0)
    cube = {(x, y) for y in range(cy - 7, cy + 1) for x in range(cx - 6, cx + 7)}   # the sugar cube
    a.blob(cube, lambda x, y: WHT if x < cx + 3 else CYN)
    for y in range(fy + ry - 1, cy - 7):            # the stick
        for x, ink in ((cx - 2, BLK), (cx - 1, WHT), (cx, WHT), (cx + 1, BLK)):
            a.put(x, y, ink)
    disc = {(x, y) for y in range(fy - ry, fy + ry + 1) for x in range(fx - rx, fx + rx + 1)
            if ((x - fx + 0.5) / float(rx)) ** 2 + ((y - fy + 0.5) / float(ry)) ** 2 <= 1.0}
    turns = LOLLY_TURNS[pos]

    def swirl(x, y):
        lab = _label(a, x, y)
        if lab is not None:
            return lab
        u, v = (x - fx + 0.5) / float(rx), (y - fy + 0.5) / float(ry)
        r = math.hypot(u, v)
        th = math.atan2(v, u) / (2 * math.pi)
        s = (r * turns - th) % 1.0
        if r * turns > turns - 0.0001 + 0 or r > 1:
            return MAG
        if r * turns < 0.35 or r > turns / 3.0 + 0.001:
            return WHT if (x + y) & 1 else MAG      # the licked, plain sugar
        return MAG if s < 0.5 else WHT
    a.blob(disc, swirl)
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["gumb%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _gumb(B, p, x0, y0, tops, q))(_k)
    DRAW["cndl%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _cndl(B, p, x0, y0, tops, q))(_k)
    DRAW["lolly%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _lolly(B, p, x0, y0, tops, q))(_k)
