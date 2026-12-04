"""PINBALL PALACE's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in palette 1's
inks BY INDEX (0 black, 1 cyan, 2 magenta, 3 white; on the Hercules 1 and 2 are one grey checker).

The three clocks, in the course file's order: the START (43, 29, on the cabinet's plinth by the plunger), the
RAMP (24, 32, beside the ramp's foot) and the GALLERY (18, 10, the jackpot gallery, the finish).

  reel   a SCORE-REEL BACKBOX on a leg: a magenta cabinet with a chrome (white) bezel, the digits WHITE on the
         black reel window (`ink white`), and over the window the BALL-IN-PLAY lamps.  What runs out is the
         balls, as on a real table: three lamps lit at the start, two at the ramp, ONE at the gallery - last
         ball.  The gallery's (reel2) adds a lit "tilt" bar under the window: the last chance.
  pop    a POP BUMPER standing on its tile: a white cap carrying the digits (black), a magenta skirt and a ring
         of lamps round it; the ring goes OUT lamp by lamp down the course (six, four, two).

Thin parts (the backbox's leg, the bumper's stem) are PAINT (`put(..., "shadow")`), not the clock's geometry:
the guide's top note on art (a thin keyed part cuts a mask in every block it crosses)."""

CONCEPTS = {
    "reel": [("reel0", "ink white"), ("reel1", "ink white"), ("reel2", "ink white")],    # the pick
    "pop": [("pop0", ""), ("pop1", ""), ("pop2", "")],
}
BASE = "crystal"
BALLS = {0: 3, 1: 2, 2: 1}                             # reel: the ball-in-play lamps lit at each position
RING = {0: 6, 1: 4, 2: 2}                              # pop: the ring's lamps still lit


def _reel(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy = a.cx, a.cy
    wx0, wx1, wy0, wy1 = a.win
    bx0, bx1, by0, by1 = wx0 - 4, wx1 + 4, wy0 - 9, wy1 + 4        # the backbox
    a.shadow(4, 8, 2.4)
    for y in range(by1 + 1, cy - 1):                   # the LEG (paint): dark, lit, shaded, dark
        for k, ink in enumerate((BLK, WHT, MAG, BLK)):
            a.put(cx - 2 + k, y, ink, "shadow")
    for x in range(cx - 5, cx + 5):                    # its foot plate (paint)
        a.put(x, cy - 2, BLK, "shadow")
        a.put(x, cy - 1, WHT if x < cx else MAG, "shadow")
    box = {(x, y) for x in range(bx0, bx1 + 1) for y in range(by0, by1 + 1)}

    def ink(x, y):
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return BLK                                 # the reel window: the digits are white on it
        if x in (wx0 - 2, wx1 + 2) and wy0 - 2 <= y <= wy1 + 2 or y in (wy0 - 2, wy1 + 2) and wx0 - 2 <= x <= wx1 + 2:
            return WHT                                 # the chrome bezel
        if x <= bx0 + 1:
            return WHT                                 # the cabinet's lit edge
        if x >= bx1 - 1:
            return MAG if (x + y) & 1 else BLK         # ...and its shaded one
        return MAG
    a.blob(box, ink)
    n = BALLS[pos]                                     # the BALL-IN-PLAY lamps over the window
    mid = (bx0 + bx1) // 2
    for i, lx in enumerate((mid - 7, mid - 1, mid + 5)):
        lit = i < n
        for dx in range(3):
            for dy in range(3):
                a.put(lx + dx, by0 + 2 + dy, (WHT if (dx, dy) != (2, 2) else CYN) if lit else BLK)
    if pos == 2:                                       # the last ball: a lit bar under the window
        for x in range(wx0 + 1, wx1):
            a.put(x, wy1 + 3, WHT)
    return a.done(tops)


def _pop(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy = a.cx, a.cy
    fx, fy = a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    rx = (wx1 - wx0) / 2.0 + 5
    a.shadow(4, 9, 2.6)
    for y in range(wy1 + 8, cy - 1):                   # the STEM (paint)
        for k, ink in enumerate((BLK, WHT, MAG, BLK)):
            a.put(cx - 2 + k, y, ink, "shadow")
    skirt = B._ellipse(fx + 0.0, wy1 + 4.0, rx + 3, 4.5, int(fx - rx - 4), int(fx + rx + 4), wy1, wy1 + 9)
    a.blob(skirt, B._lit3(int(fx - rx - 3), int(fx + rx + 3)))
    lamps = [int(fx - rx + 1 + i * (2 * rx - 2) / 5.0) for i in range(6)]
    for i, lx in enumerate(lamps):                     # the ring's lamps on the skirt's rim
        lit = i < RING[pos]
        for dx in range(2):
            a.put(lx + dx, wy1 + 6, WHT if lit else BLK)
            a.put(lx + dx, wy1 + 7, (CYN if lit else BLK))
    cap = B._ellipse(fx + 0.0, (wy0 + wy1) / 2.0, rx, (wy1 - wy0) / 2.0 + 3, int(fx - rx - 1), int(fx + rx + 1),
                     wy0 - 4, wy1 + 4)
    cap |= {(x, y) for x in range(wx0 - 1, wx1 + 2) for y in range(wy0 - 1, wy1 + 2)}
    a.blob(cap, lambda x, y: WHT if x < fx + rx - 3 else CYN)
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["reel%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _reel(B, p, x0, y0, tops, q))(_k)
    DRAW["pop%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _pop(B, p, x0, y0, tops, q))(_k)
