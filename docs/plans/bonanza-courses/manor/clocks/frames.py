"""HOLLOW MANOR's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23).
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 1 dim` the tool's BLK (0) is black, CYN (1) dim cyan, MAG (2) dim magenta, WHT (3) light GREY
(the brightest ink the course has: moonlight); on the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so
every form is carried by grey (white there) and black as well.

The three clocks, in the course file's order: the GRAVEYARD (28, 27, the start's), the STUDY (9, 33) and the
STAIR'S HEAD (13, 14).  The ROUTE meets them graveyard (0 s), stair's head (about 20 s), study (about 28 s), so the
frames that show time running out go 0 at the graveyard, 1 at the stair's head and 2 in the study - which is why
each concept's list below reads 0, 2, 1 (the file's order).

  tallow  a TALLOW CANDLE in an iron chamberstick (the pick, CLOCKS.md): the digits on the wax; the candle BURNS
          DOWN the house - tall at the graveyard, half at the stair's head, a guttering stub in the study, its
          spilt wax spreading over the dish and a wisp of smoke over the flame
  ghost   a SHEET GHOST holding the time on its front; it FADES as the time goes - solid moonlight at the
          graveyard, a glimmer at the stair's head, barely there in the study
  case    a LONG-CASE (grandfather) CLOCK, the digits its dial; its WEIGHTS DROP as it runs down - high in the
          trunk's window at the graveyard, half way at the stair's head, on the bottom in the study

Thin parts (the chamberstick's dish and ring, the wax spilt on it, the smoke, the ghost's wisp of a shadow) are
PAINT (`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in
every block it crosses).  No frame uses a `digits` offset: the digits sit where the crystal's do, so G9 - G12 are
the crystal's."""
import math

CONCEPTS = {
    "tallow": [("tallow0", ""), ("tallow2", ""), ("tallow1", "")],
    "ghost": [("ghost0", ""), ("ghost2", ""), ("ghost1", "")],
    "case": [("case0", ""), ("case2", ""), ("case1", "")],
}
BASE = "crystal"


# ---- tallow: the TALLOW CANDLE in a chamberstick ---------------------------------------------------------------
TALLOW_TOP = {0: 13, 1: 7, 2: 2}                 # the wax's top, px over the digits' window's top row
TALLOW_POOL = {0: 0, 1: 1, 2: 2}                  # how much wax lies spilt on the dish
_FLAME = (("..W..", ".WCW.", ".WCW.", "WCMCW", "WCMCW", ".WWW."),
          ("..W..", ".WCW.", "WCMCW", "WCMCW", ".WWW."),
          (".W...", ".WW..", "WCW..", "WCMW.", ".WW.."))     # (the stub's: guttering, leaning)
_DRIPS = {0: ((-7, 3), (-2, 5), (4, 2), (7, 6)), 1: ((-6, 5), (1, 3), (6, 7)), 2: ((-5, 2), (3, 3))}


def _tallow(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    for (x, y) in B._ellipse(cx, cy - 1, 13.0, 4.6, cx - 14, cx + 14, cy - 7, cy + 5):     # the DISH (paint)
        e = ((x + 0.5 - cx) / 13.0) ** 2 + ((y + 0.5 - cy + 1) / 4.6) ** 2
        a.put(x, y, BLK if e > 0.74 else (WHT if e > 0.5 and x < cx else MAG), "shadow")
    for (x, y) in B._ellipse(cx + 15, cy - 1, 3.2, 2.6, cx + 11, cx + 19, cy - 4, cy + 2):  # its RING handle
        e = ((x + 0.5 - cx - 15) / 3.2) ** 2 + ((y + 0.5 - cy + 1) / 2.6) ** 2
        if e > 0.35:
            a.put(x, y, BLK if e > 0.75 else WHT, "shadow")
    for k in range(TALLOW_POOL[pos]):              # spilt wax on the dish, more the lower the candle
        for (x, y) in B._ellipse(cx - 7 + 12 * k, cy, 3.5, 1.6, cx - 12, cx + 12, cy - 3, cy + 3):
            a.put(x, y, WHT, "shadow")
    hb = wx1 - wx0 + 3                             # the candle as wide as the window and its edge
    xl = fx - hb // 2 - 1
    t = wy0 - TALLOW_TOP[pos]
    drips = _DRIPS[pos]
    body = {(x, y) for y in range(t, cy - 2) for x in range(xl, xl + hb + 1)}

    def wax(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the digits' field: plain wax
        if y <= t + 1:
            return CYN                             # the molten pool on top, catching the flame
        for (dx, ln) in drips:                     # the drips down from the rim, edged on their right
            xd = fx + dx
            if y <= t + 1 + ln and x in (xd, xd + 1):
                return WHT
            if y <= t + 1 + ln and x == xd + 2:
                return BLK
        if x <= xl + 2:
            return WHT                             # the lit side
        if x >= xl + hb - 3 and (x + y) & 1:
            return BLK                             # the shade
        return MAG if x >= xl + hb - 5 and (x + y) & 1 else WHT
    a.blob(body, wax)
    wk = fx - 1
    for y in range(t - 3, t):                      # the wick
        a.put(wk, y, BLK)
    fl = _FLAME[pos]
    a.pattern(fl, wk - 2 + (1 if pos == 2 else 0), t - 3 - len(fl))
    if pos == 2:                                   # the stub's smoke (paint): a wisp curling up off the flame
        for k, (dx, dy) in enumerate(((1, -9), (2, -10), (2, -11), (1, -12), (0, -13), (0, -14), (1, -15), (2, -16))):
            a.put(wk + dx, t + dy, WHT if k & 1 else CYN, "shadow")
    return a.done(tops)


# ---- ghost: the SHEET GHOST that fades ---------------------------------------------------------------------------
def _ghost(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    for (x, y) in B._ellipse(cx + 2, cy + 1, 9.0, 3.0, cx - 12, cx + 14, cy - 3, cy + 5):  # its shadow (paint)
        if (x + y) & 1 and (pos < 2 or (x + 2 * y) % 4 == 0):
            a.put(x, y, BLK, "shadow")
    gx = fx - 0.5
    rx, hy = 12.0, wy0 - 5                         # the head's half width, its centre row
    hem = cy - 7                                   # the hem's mean row: the ghost floats off its tile
    body = set()
    for y in range(int(hy - rx * 0.85) - 1, hem + 4):
        for x in range(int(gx - rx) - 1, int(gx + rx) + 2):
            u = (x + 0.5 - gx) / rx
            if abs(u) > 1.0:
                continue
            if y < hy and ((y + 0.5 - hy) / (rx * 0.85)) ** 2 + u * u > 1.0:
                continue                           # the round head
            if y > hem + 2.5 * math.sin((x - gx) * 0.85) + (1 if abs(u) > 0.8 else 0):
                continue                           # the ragged hem
            body.add((x, y))
    for s in (-1, 1):                              # the arms holding the time up, either side of it
        for k in range(5):
            for j in range(3):
                body.add((int(gx + s * (rx + 1 + k * 0.6)), wy0 + 1 + k + j))
    eyes = {(int(gx) + dx, hy + dy) for dx in (-5, -4, 3, 4) for dy in (-1, 0, 1)}

    def sheet(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the time it holds: always plain, always read
        if (x, y) in eyes:
            return BLK
        if x > gx + rx - 3 and (x + y) & 1:
            return CYN if pos else BLK             # its shade
        if pos == 0:
            return WHT
        if pos == 1:
            return CYN if (x + 2 * y) % 4 == 0 else WHT   # a glimmer: thinning
        return BLK if (x + y) & 1 else CYN         # barely there: the night through it
    a.blob(body, sheet)
    return a.done(tops)


# ---- case: the LONG-CASE CLOCK whose weights drop ----------------------------------------------------------------
CASE_DROP = {0: 0, 1: 4, 2: 8}                    # the weights' fall, px down the trunk's window


def _case(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    kx = int(fx) - 1                               # the case's axis
    B._clock_top_shadow(a, 4, 10.0, 3.4)
    plinth = {(x, y) for y in range(cy - 6, cy + 1) for x in range(kx - 7, kx + 8)}
    trunk = {(x, y) for y in range(wy1 + 3, cy - 5) for x in range(kx - 5, kx + 6)}
    hood = {(x, y) for y in range(wy0 - 4, wy1 + 4) for x in range(wx0 - 3, wx1 + 4)}
    hood |= {(x, y) for y in range(wy0 - 8, wy0 - 3) for x in range(kx - 8 + (wy0 - 3 - y), kx + 9 - (wy0 - 3 - y))}
    gy0, gy1 = wy1 + 6, cy - 9                     # the trunk's window
    wt = gy0 + 1 + CASE_DROP[pos]

    def wood(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the dial
        if kx - 3 <= x <= kx + 3 and gy0 <= y <= gy1:
            if x in (kx - 2, kx + 2) and wt <= y <= wt + 3:
                return WHT                         # the two weights
            if x in (kx - 2, kx + 2) and y < wt:
                return BLK                         # their chains
            if x == kx and y < gy1 - 2:
                return BLK                         # the pendulum's rod...
            if abs(x - kx) <= 1 and y >= gy1 - 2:
                return WHT                         # ...and its bob
            return CYN if (x + y) & 1 else BLK     # the glass, dark
        lo = min(xx for (xx, yy) in (plinth | trunk | hood) if yy == y)
        hi = max(xx for (xx, yy) in (plinth | trunk | hood) if yy == y)
        if x <= lo + 1:
            return WHT                             # the lit edge
        if x >= hi - 1 and (x + y) & 1:
            return BLK
        return MAG
    a.blob(plinth | trunk | hood, wood)
    a.pattern((".K.", "KWK", ".K."), kx - 1, wy0 - 11)     # the finial
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["tallow%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _tallow(B, p, x0, y0, tops, q))(_k)
    DRAW["ghost%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _ghost(B, p, x0, y0, tops, q))(_k)
    DRAW["case%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _case(B, p, x0, y0, tops, q))(_k)
