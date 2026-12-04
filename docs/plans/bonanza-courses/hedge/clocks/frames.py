"""HEDGEHOP GARDENS' clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: on `palette 0 ground 1` the tool's BLK (0) is the void's dark BLUE on the CGA (every edge, and the
digits' default ink), CYN (1) light GREEN, MAG (2) light RED, WHT (3) YELLOW; on the Hercules 0 is black, 1 and 2
one grey checker, 3 white - so every form is carried by yellow and blue as well.

The four clocks, in the course file's order: the GATE terrace (39, 34, the start), the KNOT's south corner
(24, 43), the POND's north corner (11, 30) and the LOWER LAWN under the gazebo (18, 15).

  rose   a STANDARD ROSE - a clipped round head on a stem in a terracotta pot, the crystal's own shape and
         blocks - the digits on a yellow label across the head; the roses FALL down the course - the clock shows
         time running out by what it does, in the garden's own voice:
           rose0 (gate)   in full bloom, six roses round the label
           rose1 (knot)   four roses, two petals on the tile
           rose2 (pond)   two roses, a scatter of petals round the pot
           rose3 (lawn)   bare: no rose left, the petals in a ring round the pot
  dial   a SUNDIAL on a baluster, the digits on the front of its yellow dial plate; the gnomon's SHADOW swings
         round the plate's back and lengthens from morning (gate) to evening (lawn)
  puff   a DANDELION CLOCK - the English garden's own clock, blown to tell the hour - in the same urn, the digits
         on its rim; the seed head is blown away down the course: full, half, a few seeds, a bare head

(The first draw of `rose`, a rose bush over a tall urn, cost about 700 bytes of the 8-byte form more than the
crystal and was redrawn in the crystal's silhouette: CLOCKS.md.)  Thin parts (fallen petals, the dial's shadow is ink on the plate, the dandelion's drifting seeds) are
PAINT (`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask
in every block it crosses).  The urn stands on its tile: its rim band, painted yellow, is the digits' field at the
clocks' usual height (no `digits` offset)."""
import math

CONCEPTS = {
    "rose": [("rose0", ""), ("rose1", ""), ("rose2", ""), ("rose3", "")],
    "dial": [("dial0", ""), ("dial1", ""), ("dial2", ""), ("dial3", "")],
    "puff": [("puff0", ""), ("puff1", ""), ("puff2", ""), ("puff3", "")],
}
BASE = "crystal"


# ---- the URN (rose and puff share it) ------------------------------------------------------------------------
def _urn(B, a):
    """a terracotta garden urn under the digits: a lip, the YELLOW rim band (the digits' field), a bowl that
    narrows to a short stem, a square foot on the tile.  -> (the urn's axis x, the lip's top row)"""
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    hb = 4 * a.n + 3.0                              # the band's half width
    lip0 = wy0 - 3                                  # the lip: two rows over the band
    bowl1 = wy1 + 8                                 # the bowl's foot, where the stem starts
    foot0, foot1 = cy - 4, cy - 1                   # the foot plate, on the tile
    B._clock_top_shadow(a, 4, 12.0, 3.8)

    def half(y):
        if y <= wy1 + 1:
            return hb + (1.0 if y < wy0 - 1 else 0.0)
        if y <= bowl1:                              # the bowl rounds in to the stem
            t = (y - wy1 - 1) / float(bowl1 - wy1 - 1)
            return 2.5 + (hb - 2.5) * math.cos(0.5 * math.pi * t) ** 0.8
        if y < foot0:
            return 2.5 + (0.0 if y < foot0 - 2 else 1.5)
        return hb - 2.0
    body = {(x, y) for y in range(lip0, foot1 + 1) for x in range(int(math.floor(kx - half(y) + 0.5)),
                                                                int(math.floor(kx + half(y) + 0.5)))}

    def ink(x, y):
        u = (x + 0.5 - kx) / half(y)
        if wy0 - 1 <= y <= wy1 + 1:
            return WHT                              # the rim band: the digits' field
        if y < wy0 - 1:
            return WHT if u < -0.3 else MAG         # the lip, lit
        if y == wy1 + 3 and abs(u) < 0.85:
            return BLK if x & 1 else MAG            # a bead under the band
        if u < -0.6:
            return WHT                              # the lit side
        if u > 0.45 and (x + y) & 1:
            return BLK                              # the shade
        return MAG
    a.blob(body, ink)
    return kx, lip0, hb


# ---- rose ----------------------------------------------------------------------------------------------------
# a STANDARD ROSE: a clipped round head on a stem in a terracotta pot - the shape of the tool's own crystal (ball,
# post, plinth), so it sits in the crystal's blocks and costs what the crystal does; the digits on a yellow label
# across the head.  The roses round the label fall as the course goes on (the petals are paint on the tile)
_BLOOMS = [(0, -8), (-11, -4), (11, -4), (-11, 4), (11, 4), (0, 8)]      # (dx, dy) off the face, in pruning order
ROSE_N = {0: 6, 1: 4, 2: 2, 3: 0}
_FALLEN = {0: (), 1: ((-8, 3), (9, 1)), 2: ((-9, 3), (-4, 5), (6, 4), (11, 1)),
           3: ((-10, 2), (-6, 5), (-1, 6), (4, 5), (9, 3), (12, 0))}


def _rose(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    rx, ry = 4 * n + 7, 10
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 4, 10.0, 3.4)
    for (dx, dy) in _FALLEN[pos]:                   # fallen petals on the tile (paint)
        x, y = cx + dx, cy + dy - 1
        for (ddx, ddy, ink) in ((0, 0, MAG), (1, 0, MAG), (0, 1, BLK), (1, 1, MAG)):
            a.put(x + ddx, y + ddy, ink, "shadow")
    pot = set()                                     # the POT on the tile, where the crystal's plinth is
    for y in range(cy - 10, cy + 1):
        hw = 7.5 - 0.25 * (y - (cy - 10)) if y > cy - 9 else 8.5
        pot |= {(x, y) for x in range(int(cx - hw), int(cx + hw) + 1)}

    def potink(x, y):
        if y <= cy - 9:
            return WHT if x < cx - 2 else MAG       # its rim, lit
        if x < cx - 4:
            return WHT
        if x > cx + 3 and (x + y) & 1:
            return BLK
        return MAG
    a.blob(pot, potink)
    dish_y = fy + ry - 1
    for y in range(dish_y, cy - 10):                # the STEM, green, a blue edge each side
        a.put(cx - 2, y, BLK)
        a.put(cx - 1, y, CYN)
        a.put(cx, y, CYN if y & 1 else BLK)
        a.put(cx + 1, y, BLK)
    head = {(x, y) for y in range(fy - ry, fy + ry + 1) for x in range(fx - rx, fx + rx + 1)
            if ((x - fx + 0.5) / float(rx)) ** 2 + ((y - fy + 0.5) / float(ry)) ** 2 <= 1.0}

    def leaf(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                              # the label: the digits' field
        if x in (wx0 - 1, wx1 + 1) and wy0 <= y <= wy1 or y in (wy0 - 1, wy1 + 1) and wx0 <= x <= wx1:
            return BLK                              # its edge
        u, v = (x - fx + 0.5) / float(rx), (y - fy + 0.5) / float(ry)
        if u + v < -0.9 and (x * 3 + y) % 3 == 0:
            return WHT                              # sun on the leaves
        if u + v > 0.45 and (x + y) & 1:
            return BLK                              # the shade
        if (x * 5 + y * 3) % 11 == 0:
            return BLK                              # the leaves' texture
        return CYN
    a.blob(head, leaf)
    for dx, dy in _BLOOMS[:ROSE_N[pos]]:            # the roses: red, a yellow heart, a blue ring
        a.pattern((".KKK.", "KMWMK", "KMMMK", ".KKK."), fx + dx - 2, fy + dy - 2)
    return a.done(tops)


# ---- puff (a dandelion clock) ---------------------------------------------------------------------------------
PUFF_KEEP = {0: 1.0, 1: 0.5, 2: 0.18, 3: 0.0}


def _puff(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    kx, lip0, hb = _urn(B, a)
    for y in range(lip0 - 2, lip0):                 # a tuft of leaves in the urn
        for x in range(int(kx - hb) + 1, int(kx + hb)):
            a.put(x, y, CYN if (x + y) % 3 else BLK)
    hx, hy = int(kx), lip0 - 16                     # the seed head's centre, on a stalk
    for y in range(hy + 2, lip0 - 2):
        a.put(hx, y, CYN)
        a.put(hx + 1, y, BLK)
    a.pattern(("KKK", "KMK", "KKK"), hx - 1, hy - 1)            # the head's core
    keep = PUFF_KEEP[pos]
    for i in range(24):                             # the seeds: rays with a yellow tuft, the right ones blown first
        t = 2 * math.pi * i / 24.0
        rank = (math.cos(t) + 1.0) / 2.0            # 1 at the right, 0 at the left
        if rank > keep * 1.0001 + (0.0 if keep < 1 else 1):
            if pos in (1, 2) and i % 5 == 0:        # ...and some of those drift off to the right (paint)
                sx, sy = hx + 14 + i, hy - 6 + (i * 7) % 13
                a.put(sx, sy, WHT, "shadow")
                a.put(sx - 1, sy + 1, BLK, "shadow")
            continue
        for r in range(2, 8):
            a.put(int(round(hx + r * math.cos(t))), int(round(hy + 0.9 * r * math.sin(t))), BLK if r < 7 else WHT)
    return a.done(tops)


# ---- dial (a sundial) -----------------------------------------------------------------------------------------
_SHADOW = {0: (-2.4, 0.45), 1: (-1.7, 0.75), 2: (-0.9, 0.95), 3: (-0.25, 1.15)}    # its angle (rad) and its reach


def _dial(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    pcy = fy - 3.0                                  # the dial plate: an ellipse, the digits on its front half
    prx, pry = 4 * a.n + 7.0, 10.0
    B._clock_top_shadow(a, 4, 11.0, 3.6)
    stem0 = int(pcy + pry) + 1
    for y in range(stem0, cy - 3):                  # the baluster: a turned stone post
        t = (y - stem0) / float(max(1, cy - 4 - stem0))
        hw = 3.0 + 2.5 * math.sin(math.pi * t)
        for x in range(int(kx - hw), int(kx + hw) + 1):
            e = x in (int(kx - hw), int(kx + hw))
            a.put(x, y, BLK if e else (WHT if x < kx - 1 else (BLK if (x + y) & 1 and x > kx + 1 else MAG)))
    foot = {(x, y) for y in range(cy - 4, cy) for x in range(int(kx) - 7, int(kx) + 8)}
    a.blob(foot, lambda x, y: WHT if x < kx - 3 else MAG)
    rim = {(x, y) for y in range(int(pcy + pry) - 1, int(pcy + pry) + 2) for x in range(int(kx - prx) + 2,
                                                                                         int(kx + prx) - 1)}
    a.blob(rim, lambda x, y: MAG)                   # the plate's thickness, red
    plate = B._ellipse(kx, pcy, prx, pry, int(kx - prx) - 1, int(kx + prx) + 1, int(pcy - pry) - 1, int(pcy + pry))
    ang, reach = _SHADOW[pos]
    gx, gy = kx, pcy - 4.0                          # the gnomon's foot, the plate's back half

    def face(x, y):
        dx, dy = x + 0.5 - gx, (y + 0.5 - gy) * 2.0
        if y < wy0 - 1:
            r = math.hypot(dx, dy)
            if r > 2 and r < reach * prx and abs(math.atan2(dy, dx) - ang) < 0.12 + 0.6 / max(r, 1.0):
                return BLK if (x + y) & 1 or r < 6 else CYN       # the gnomon's shadow
            if abs(dy) < 1.0 and (x % 4 == 0):
                return MAG                                         # hour marks along the back
        return WHT
    a.blob(plate, face)
    for k in range(7):                              # the gnomon: a red blade standing on the plate
        for x in range(int(gx) - 1, int(gx) + 1 + (6 - k) // 2):
            a.put(x, int(gy) - k, MAG if x > int(gx) - 1 else BLK)
    if pos == 3:                                    # evening: the first star over it (paint)
        a.pattern(("..W..", ".WWW.", "..W.."), int(kx) + 12, int(pcy - pry) - 10)
        for j in range(3):
            for i in range(5):
                if (i, j) in ((2, 0), (1, 1), (2, 1), (3, 1), (2, 2)):
                    a.layer[(int(kx) + 12 + i, int(pcy - pry) - 10 + j)] = "shadow"
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["rose%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _rose(B, p, x0, y0, tops, q))(_k)
    DRAW["dial%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _dial(B, p, x0, y0, tops, q))(_k)
    DRAW["puff%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _puff(B, p, x0, y0, tops, q))(_k)
