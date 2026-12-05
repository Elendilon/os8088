"""THE ALCHEMIST'S SCALES' clock CONCEPTS (2026-12-05; the method is ../../clockkit.py's, the brief the course
guide's G23 and ALCH.md section 9: "an hourglass is KEEP's; this place suits an ALEMBIC that distils as time runs
out, or a balance whose pans tip").  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's
digits' blocks, in the course's inks BY INDEX: on `palette 1 dim` the tool's BLK (0) is black (every edge and the
digits' ink), CYN (1) dim CYAN (glass), MAG (2) dim MAGENTA (the elixir, iron's and brass's shade), WHT (3) light
GREY, the brightest ink the course has (brass, a glint, gold); on the Hercules 0 is black, 1 and 2 one grey
checker, 3 white.

The four clocks, in the course file's order: the CIRCLE (28, 29, the start), the dome's GALLERY (19, 16), the
CELLAR (46, 27, the secret finish's own) and the STONE's dais (40, 48, the main finish).

  hour   the tool's own hourglass (`hourp` full, `hourk` half run, `hourc` run out; the last two `ink white`):
         KEEP's object.  No new code; the baseline a new frame has to beat.
  alem   an ALEMBIC on a brazier: a round glass cucurbit, the digits on its belly, its still-head on a neck and
         a beak running down to a little receiver flask on the tile.  The elixir boils off down the course:
           alem0 (circle)   the cucurbit full, one drop at the beak, the receiver empty
           alem1 (gallery)  two thirds, drops falling, the receiver a third full
           alem2 (Stone)    a third, the receiver full, vapour over the head - the main finish
           alem3 (cellar)   a third, the receiver holds GOLD, sparkles - lead into gold, the secret finish
  bal    a little BALANCE, the course's Great Scales in small: a brass standard, the digits on its plate, a beam
         on its pivot and two pans on chains, a lead weight in the left pan, which wins as time runs out:
           bal0 (circle)    the beam level
           bal1 (gallery)   tipping, the lead pan 3 px down
           bal2 (Stone)     tipped, the lead pan down on its stop
           bal3 (cellar)    the GOLD pan heaped and down: lead into gold outweighs the lead

Thin parts (the beak, the drops, the receiver, the vapour; the beam, the chains, the pans and what is in them) are
PAINT (`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask
in every block it crosses).  The faces are the cucurbit, its neck and head and the brazier; the standard and its
plate."""
import math

CONCEPTS = {
    "hour": [("hourp", ""), ("hourk", "ink white"), ("hourc", "ink white"), ("hourc", "ink white")],
    "alem": [("alem0", ""), ("alem1", ""), ("alem3", ""), ("alem2", "")],
    "bal": [("bal0", ""), ("bal1", ""), ("bal3", ""), ("bal2", "")],
}
BASE = "crystal"

ALEM_LIQ = (9, 6, 3, 3)                  # the elixir's depth in the cucurbit, rows over its bottom edge
ALEM_RCV = (0, 1, 3, 3)                  # the receiver's fill, rows (3 full)


def _alem(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    rx, ry, fc = 4 * n + 6, 13, fy + 3              # the CUCURBIT: a round bulb, the digits on its upper belly
    kx = fx - 0.5
    bt, bb = fc + ry - 3, cy - 1                    # the BRAZIER: from under the flask's belly to the tile

    def bw(y):                                      # its half width: a fire-box, a foot flaring
        return 6.5 if y < bb - 1 else 8.5
    box = {(x, y) for y in range(bt, bb + 1)
           for x in range(int(math.floor(kx - bw(y) + 0.5)), int(math.floor(kx + bw(y) + 0.5)))}
    mo0, mo1 = bb - 8, bb - 3                       # the fire-box's mouth

    def iron(x, y):
        if mo0 <= y <= mo1 and abs(x + 0.5 - kx) < 3.5 - (1 if y == mo0 else 0):
            return WHT if (x + y) & 1 or y >= mo1 - 1 else MAG     # the fire, glowing
        if x + 0.5 - kx < -4.5:
            return WHT                              # the lit edge
        if x + 0.5 - kx > 3.0:
            return MAG if (x + y) & 1 else BLK      # the shade
        return MAG
    a.blob(box, iron)
    liq = fc + ry - 1 - ALEM_LIQ[pos]               # the elixir's surface row
    flask = set()
    for y in range(fc - ry, fc + ry + 1):
        for x in range(fx - rx, fx + rx + 1):
            ux, uy = (x - fx + 0.5) / float(rx), (y - fc + 0.5) / float(ry)
            if ux * ux + uy * uy <= 1.0:
                flask.add((x, y))

    def glass(x, y):
        ux, uy = (x - fx + 0.5) / float(rx), (y - fc + 0.5) / float(ry)
        d = ux * ux + uy * uy
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return WHT if wx0 <= x <= wx1 and wy0 <= y <= wy1 else BLK     # the digits on a LABEL, edged
        if y > liq:
            return MAG if (x + y) & 1 or y == liq + 1 else BLK      # the elixir, dark (a quarter on the Hercules)
        if y == liq:
            return WHT if (x + y) & 1 else MAG      # ...boiling at its surface
        if d > 0.62 and ux + uy < -0.55:
            return WHT                              # the rim of light, upper left
        if d > 0.58 and ux + uy > 0.35:
            return MAG if (x + y) & 1 else CYN      # the shade, lower right
        return CYN
    a.blob(flask, glass)
    top = fc - ry                                   # the NECK and the still-HEAD on it
    neck = {(x, y) for y in range(top - 4, top + 1) for x in range(fx - 2, fx + 2)}
    hy = top - 7
    head = {(x, y) for y in range(hy - 4, hy + 4) for x in range(fx - 7, fx + 7)
            if ((x + 0.5 - kx) / 6.5) ** 2 + ((y + 0.5 - hy) / 3.6) ** 2 <= 1.0}
    a.blob(neck | head, lambda x, y: WHT if (x - fx, y - hy) in ((-3, -2), (-2, -2), (-4, -1)) else CYN)
    bx0, by0 = fx + 5, hy                           # the BEAK (paint): down to the right, clear of the flask
    bx1 = fx + 15
    for x in range(bx0, bx1 + 1):
        y = by0 + int(round((x - bx0) * 0.8))
        a.put(x, y - 1, BLK, "shadow")
        a.put(x, y, WHT if x < bx0 + 4 else CYN, "shadow")
        a.put(x, y + 1, BLK, "shadow")
    tip = by0 + int(round((bx1 - bx0) * 0.8)) + 2
    rcx, rcy = bx1, cy - 2                          # the RECEIVER on the tile (paint)
    rtop = rcy - 6
    drops = {0: (tip,), 1: (tip, tip + 6, tip + 12), 2: (tip, tip + 7), 3: (tip, tip + 7)}[pos]
    for dy in drops:
        if dy < rtop - 1:
            a.put(bx1, dy, WHT, "shadow")
            a.put(bx1, dy + 1, CYN, "shadow")
    for y in range(rtop, rcy + 4):
        for x in range(rcx - 5, rcx + 6):
            if y < rcy - 2:
                if abs(x - rcx) <= 1:               # its neck
                    a.put(x, y, BLK if abs(x - rcx) == 1 else CYN, "shadow")
                continue
            e = ((x + 0.5 - rcx - 0.5) / 4.6) ** 2 + ((y + 0.5 - rcy - 0.5) / 3.3) ** 2
            if e > 1.0:
                continue
            fill = y >= rcy + 3 - ALEM_RCV[pos] * 2
            if e > 0.62:
                ink = BLK
            elif fill:
                ink = (WHT if pos == 3 else MAG)
            else:
                ink = WHT if x < rcx - 1 and y < rcy else CYN
            a.put(x, y, ink, "shadow")
    if pos == 3:                                    # GOLD: sparkles round the receiver
        for (gx, gy) in ((-6, -7), (5, -9), (7, -3)):
            for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                a.put(rcx + gx + dx, rcy + gy + dy, WHT if (dx, dy) == (0, 0) else BLK if dx else WHT, "shadow")
    if pos == 2:                                    # VAPOUR over the head (paint)
        for k in range(9):
            a.put(fx - 1 + int(round(2 * math.sin(k * 0.8))), hy - 6 - k, WHT if k & 1 else CYN, "shadow")
    return a.done(tops)


def _paint(B, a, rows, x, y):
    """a hand-drawn pattern as PAINT, its top-left at (x, y): K black, W white (grey), M magenta, C cyan"""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                a.put(x + i, y + j, {"K": B.BLK, "W": B.WHT, "M": B.MAG, "C": B.CYN}[ch], "shadow")


BAL_TILT = (0, 3, 6, -6)                    # the beam's drop at its LEFT end, px (the right end rises as much)


def _bal(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    foot = {(x, y) for y in range(cy - 5, cy + 1) for x in range(cx - 9, cx + 9)
            if ((x + 0.5 - cx) / 8.5) ** 2 + ((y + 0.5 - cy + 3) / 3.2) ** 2 <= 1.0}      # the round FOOT
    a.blob(foot, lambda x, y: WHT if y < cy - 3 and x < cx + 2 else (MAG if (x + y) & 1 or x < cx else BLK))
    py0, py1 = wy0 - 3, wy1 + 3                     # the PLATE round the window
    a.column(fx - 2, py1 + 1, cy - 5, WHT, MAG)     # the STANDARD, the plate to the foot
    pv = py0 - 6                                    # the PIVOT
    a.column(fx - 2, pv + 1, py0 - 1, WHT, MAG)
    for y in range(py0, py1 + 1):
        for x in range(wx0 - 3, wx1 + 4):
            if x in (wx0 - 3, wx1 + 3) or y in (py0, py1):
                if not (x in (wx0 - 3, wx1 + 3) and y in (py0, py1)):
                    a.put(x, y, BLK)
            elif (x == wx0 - 2 or y == py0 + 1) and not (x == wx1 + 2 or y == py1 - 1):
                a.put(x, y, WHT)
            else:
                a.put(x, y, MAG if (x + y) & 1 or x < wx1 + 2 else BLK)
    a.window(WHT, BLK)
    a.pattern((".KK.", "KWWK", "KWMK", ".KK."), fx - 2, pv - 2)      # the pivot's boss
    t = BAL_TILT[pos]
    L = 19                                          # the BEAM (paint), its arms L px each side of the pivot
    ends = {}
    for x in range(fx - L, fx + L + 1):
        y = pv + int(round(t * (fx - x) / float(L)))
        if fx - 2 <= x <= fx + 1:
            continue                                # (the boss is in front of it)
        a.put(x, y - 1, BLK, "shadow")
        a.put(x, y, WHT, "shadow")
        a.put(x, y + 1, BLK, "shadow")
        ends[x] = y
    for ex in (fx - L, fx + L):                     # the CHAINS and the PANS (paint)
        ey = ends[ex]
        for k in range(2, 9):
            a.put(ex - k // 2, ey + k, BLK if k & 1 else WHT, "shadow")
            a.put(ex + k // 2, ey + k, BLK if k & 1 else WHT, "shadow")
        pyc = ey + 10
        for y in range(pyc - 1, pyc + 3):
            for x in range(ex - 6, ex + 7):
                e = ((x - ex) / 6.2) ** 2 + ((y - pyc + 1) / 3.0) ** 2
                if e > 1.0 or y < pyc - 1:
                    continue
                if y == pyc - 1:
                    ink = WHT if abs(x - ex) < 6 else BLK     # the pan's lit rim
                elif e > 0.6:
                    ink = BLK
                else:
                    ink = MAG
                a.put(x, y, ink, "shadow")
        if ex < fx:                                 # the LEAD WEIGHT in the left pan
            _paint(B, a, (".KKK.", "KWMMK", "KMMMK"), ex - 2, pyc - 4)
        elif pos == 3:                              # GOLD heaped in the right pan, sparkling
            _paint(B, a, ("..KWK..", ".KWWWK.", "KWWKWWK"), ex - 3, pyc - 4)
            for (gx, gy) in ((-5, -8), (4, -10)):
                for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    a.put(ex + gx + dx, pyc + gy + dy, WHT if (dx, dy) == (0, 0) or not dx else BLK, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["alem%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _alem(B, p, x0, y0, tops, q))(_k)
    DRAW["bal%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _bal(B, p, x0, y0, tops, q))(_k)
