"""THUNDER FLUME's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23).
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 0 dim ground 1` the tool's BLK (0) is the dark BLUE of the canyon's void (every edge, and the
digits), CYN (1) dim green, MAG (2) dim red (the trestles' faces), WHT (3) BROWN - the brightest ink the course has,
its timber.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white, so every form is carried by brown
(white there) and blue (black) as well.

The three clocks, in the course file's order, which is the route's: the TOWER (12, 8, the start's), the TERRACE
(4, 26, on the crag ledge over the whirlpool, about 25 s in) and the DOCK (25, 36, by the cup).

  sawlog  a LOG ON A SAWBUCK, the digits on its sawn END GRAIN, a two-man crosscut saw standing in a cut half
          way along it (the pick, CLOCKS.md).  The SAW SINKS as the time goes: its teeth just biting at the
          tower, half through at the terrace, all but through at the dock, and the sawdust under the cut grows
          from a pinch to a heap.  Sawmill country, and a thing that is visibly being finished.
  gauge   a SLUICE GAUGE: a timber board on a post, marked in feet, standing in a pool, the digits on the board.
          The WATER DRAINS: the wet stain reaches the digits at the tower, half way down at the terrace, and the
          board is dry over a puddle at the dock.

Thin parts (the sawbuck's legs, the saw's handles, the sawdust, the gauge's post foot and its pool) are PAINT
(`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in
every block it crosses).  No frame uses a `digits` offset: the digits sit where the crystal's do, so G9 - G12 are
the crystal's."""

CONCEPTS = {
    "sawlog": [("sawlog0", ""), ("sawlog1", ""), ("sawlog2", "")],
    "gauge": [("gauge0", ""), ("gauge1", ""), ("gauge2", "")],
}
BASE = "crystal"


# ---- sawlog: the LOG ON A SAWBUCK and the saw sinking through it ------------------------------------------------
SAWLOG_CUT = {0: 2, 1: 9, 2: 16}                  # the saw's teeth, px below the log's top at the cut
SAWLOG_DUST = {0: 2.5, 1: 5.0, 2: 7.5}            # the sawdust heap's half width under the cut
SAWLOG_RX, SAWLOG_RY = 12.5, 11.0                 # the end grain's half axes, round the digits
SAWLOG_DX, SAWLOG_DY = 16.0, -8.0                 # the log's length, back up the screen to the right (along -y)
SAWLOG_AT = 0.5                                   # the cut, along the log


def _sawlog(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    ex, ey = fx - 0.5, fy - 0.5                    # the end grain's centre
    rx, ry = SAWLOG_RX, SAWLOG_RY
    slope = SAWLOG_DY / SAWLOG_DX

    def disc(t):
        """the log's cross-section a fraction T along it"""
        ox, oy = ex + SAWLOG_DX * t, ey + SAWLOG_DY * t
        return {(x, y) for y in range(int(oy - ry) - 1, int(oy + ry) + 2)
                for x in range(int(ox - rx) - 1, int(ox + rx) + 2)
                if ((x + 0.5 - ox) / rx) ** 2 + ((y + 0.5 - oy) / ry) ** 2 <= 1.0}

    def paint_blob(cells, ink):
        """a blob as PAINT: the log's length behind its end (CLOCKS.md: keyed, it hid the dock's ball for 17 gu)"""
        for (x, y) in cells:
            edge = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            a.put(x, y, BLK if edge else ink(x, y), "shadow")

    def body(t0, t1):
        s = set()
        for k in range(0, 23):
            s |= disc(t0 + (t1 - t0) * k / 22.0)
        return s
    bot = int(ey + ry)                             # the end's bottom row
    # the SAWBUCK (paint): an X of two poles under each end of the log, standing on the tile
    for (bx, by) in ((ex - 2, bot - 3), (ex + SAWLOG_DX * 0.62 - 2, bot + SAWLOG_DY * 0.62 - 3)):
        h = int(cy + 1 - by)
        for k in range(h + 1):
            for sg in (-1, 1):
                x, y = int(round(bx + sg * (k * 0.4 - 2.0))), int(by + k)
                a.put(x, y, BLK, "shadow")
                a.put(x + 1, y, MAG, "shadow")
    # the SAWDUST under the cut (paint): a heap on the tile, a pinch at the tower and a pile at the dock
    dx0, dy0 = ex + SAWLOG_DX * SAWLOG_AT - 4, cy - 1
    dr = SAWLOG_DUST[pos]
    for (x, y) in B._ellipse(dx0, dy0, dr, dr * 0.5, int(dx0 - dr) - 1, int(dx0 + dr) + 1, int(dy0 - 5), int(dy0 + 5)):
        e = ((x + 0.5 - dx0) / dr) ** 2 + ((y + 0.5 - dy0) / (dr * 0.5)) ** 2
        a.put(x, y, BLK if e > 0.75 else (MAG if (x + 2 * y) % 4 == 0 else WHT), "shadow")

    def bark(x, y):
        t = min(1.0, max(0.0, (x + 0.5 - ex) / SAWLOG_DX))
        v = (y + 0.5 - ey - SAWLOG_DY * t) / ry   # -1 the log's top line, +1 its underside
        if v < -0.62:
            return WHT                             # the lit top
        if v > 0.35:
            return MAG if (x + y) & 1 else BLK     # the shade under it
        if int(round(y - slope * x)) % 4 == 0:
            return BLK                             # the bark's furrows, along the log
        return MAG
    paint_blob(body(SAWLOG_AT, 1.0), bark)             # the log behind the cut
    # the SAW: a crosscut blade standing in the cut, a handle up at each end; it sinks as the time goes
    kx = ex + SAWLOG_DX * SAWLOG_AT
    ky = ey + SAWLOG_DY * SAWLOG_AT
    ktop = int(ky - ry)                            # the log's top at the cut
    teeth = ktop + SAWLOG_CUT[pos]
    blade = {(x, y) for x in range(int(kx - 20), int(kx + 21)) for y in range(teeth - 7, teeth + 1)
             if y >= teeth - 7 + abs(x - kx) // 8}

    def steel(x, y):
        if y == teeth:
            return BLK if x & 1 else WHT           # the teeth
        if y <= teeth - 7 + abs(x - kx) // 8 + 1:
            return WHT                             # its back, catching the light
        return CYN if (x + y) & 1 else WHT         # the blade (green-grey steel; a checker on the Hercules)
    for (x, y) in blade:
        edge = any((x + dx, y + dy) not in blade for dx, dy in ((1, 0), (-1, 0), (0, -1)))
        a.put(x, y, BLK if edge and y != teeth else steel(x, y), "shadow")   # (paint: thin, and it keeps the
        #                                                 dock's ball in sight behind the clock - CLOCKS.md)
    for hx in (int(kx - 22), int(kx + 21)):        # the handles (paint: thin), upright at the blade's ends
        for y in range(teeth - 14, teeth - 3):
            for k, ink in enumerate((BLK, WHT, MAG, BLK)):
                a.put(hx + k - 1, y, ink, "shadow")
    # the log in front of the cut, over the blade's foot; the KERF round it, as deep as the saw
    front = body(0.0, SAWLOG_AT)
    paint_blob(front, bark)
    for (x, y) in disc(SAWLOG_AT):
        if y <= teeth and x >= kx - 1 and (x, y) in front:
            e = ((x + 0.5 - kx) / rx) ** 2 + ((y + 0.5 - ky) / ry) ** 2
            if e > 0.8:
                a.put(x, y, BLK, "shadow")         # the kerf: a dark line down the log's far side

    def grain(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the digits' field: plain fresh wood
        e = ((x + 0.5 - ex) / rx) ** 2 + ((y + 0.5 - ey) / ry) ** 2
        if e > 0.8:
            return MAG if (x + y) & 1 else BLK     # the bark's rim
        for ring in (0.38, 0.6):                   # the growth rings
            if abs(e - ring) < 0.05:
                return MAG
        return WHT
    a.blob(disc(0.0), grain)
    return a.done(tops)


# ---- gauge: a SLUICE GAUGE whose water drains -------------------------------------------------------------------
GAUGE_WET = {0: 0, 1: 5, 2: 11}                    # the wet line, px below the digits' window's bottom


def _gauge(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    pr = 12.0 - 3.0 * pos                          # the pool round its foot (paint), shrinking to a puddle
    for (x, y) in B._ellipse(cx, cy, pr, pr * 0.45, int(cx - pr) - 1, int(cx + pr) + 1, cy - 6, cy + 6):
        e = ((x + 0.5 - cx) / pr) ** 2 + ((y + 0.5 - cy) / (pr * 0.45)) ** 2
        a.put(x, y, WHT if (e > 0.75 and (x + y) % 3 == 0) or (0.3 < e < 0.36 and x & 1) else BLK, "shadow")
    xl = int(fx) - 2                               # the post, to the tile
    for y in range(wy1 + 6, cy):
        for k, ink in enumerate((BLK, WHT, MAG, BLK)):
            a.put(xl + k, y, ink)
    bx0, bx1, by0, by1 = wx0 - 6, wx1 + 3, wy0 - 9, wy1 + 14     # the BOARD: ticks down its left, the digits on it
    wet = wy1 + 2 + GAUGE_WET[pos]
    board = {(x, y) for x in range(bx0, bx1 + 1) for y in range(by0, by1 + 1)}

    def plank(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT
        if x <= bx0 + 3:                           # the scale: a tick every 2 px, a long one every 8
            return BLK if (y - by0) % 2 == 0 and (x <= bx0 + 2 or (y - by0) % 8 == 0) else WHT
        if y < wy0 - 2 and (y - by0) % 8 == 0 and x < bx0 + 9:
            return BLK                             # the foot marks
        if y >= wet:
            return MAG if (x + y) & 1 else BLK     # wet timber, under the water's line
        if y == wet - 1:
            return CYN                             # the slime line it left
        return WHT
    a.blob(board, plank)
    a.pattern(("KWK", "WWW", "KWK"), fx - 1, by0 - 3)     # the cap bolt
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["sawlog%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _sawlog(B, p, x0, y0, tops, q))(_k)
    DRAW["gauge%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _gauge(B, p, x0, y0, tops, q))(_k)
