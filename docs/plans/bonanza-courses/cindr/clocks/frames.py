"""MOUNT CINDER's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23
and CINDR.md section 9: "a smoking cone that erupts as time runs out (the plume grows), or a lava hourglass").
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 0 dim` the tool's BLK (0) is black (every edge and the digits' ink), CYN (1) dim green, MAG (2)
dim RED, WHT (3) BROWN, the brightest ink the course has - the lava's glow here; on the Hercules 0 is black, 1 and
2 one grey checker, 3 white.

The three clocks, in the course file's order: the BEACH (22, 41, the start), the cracked LEDGE (28, 23, terrace 3,
in view from the lava flow to the rim) and the ISLET (42, 33, the finish).

  bcn    the tool's own CASTLE beacon (`bcn0` embers, `bcn1` a small flame, `bcn2` a tall one): a fire basket,
         which on this palette burns brown and red.  No new code; installable today.
  hour   the tool's own hourglass (`hourp` full, `hourk` half run, `hourc` run out; the last two `ink white`):
         the "lava hourglass" of the brief, brown sand in green glass.  No new code.
  cone   a little VOLCANO, a dark cone of red rock, the digits on a seam of glowing LAVA across its flank; its
         plume grows down the course, as the mountain does once the ball goes down its throat:
           cone0 (beach)   a CURL of ash out of the crater
           cone1 (ledge)   a tall COLUMN of ash, the crater glowing
           cone2 (islet)   ERUPTING: a fountain of lava, two streams down the flanks, flying bombs - the finish
                           is the eruption the course ends in

Thin parts (the ash, the fountain, the bombs) are PAINT (`put(..., "shadow")`), not the clock's geometry: the
guide's top note on art (a thin keyed part cuts a mask in every block it crosses)."""
import math

CONCEPTS = {
    "bcn": [("bcn0", ""), ("bcn1", ""), ("bcn2", "")],
    "hour": [("hourp", ""), ("hourk", "ink white"), ("hourc", "ink white")],
    "cone": [("cone0", ""), ("cone1", ""), ("cone2", "")],
}
BASE = "crystal"


def _cone(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, GRN, RED, GLO = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    top, bot = wy0 - 7, cy - 1                      # the crater's lip and the foot
    mid = wy0 - 1                                   # where the crater's cap meets the flank
    ht, hm, hb = 4 * n - 0.5, 4 * n + 2.5, 4 * n + 10.5   # the half width at the lip, there and at the foot

    def half(y):
        if y <= mid:
            return ht + (hm - ht) * ((y - top) / float(mid - top)) ** 0.6     # the cap, rounding out
        t = (y - mid) / float(bot - mid)
        return hm + (hb - hm) * t ** 2.6           # concave flanks, flaring at the foot, as a cinder cone's
    cone = {(x, y) for y in range(top, bot + 1)
            for x in range(int(math.floor(kx - half(y) + 0.5)), int(math.floor(kx + half(y) + 0.5)))
            if not (y == top and (x * 5) % 3 == 0)}        # a ragged lip
    reach = (wy1 + 4, wy1 + 11, bot - 1)[pos]       # how far the lava runs down the flank
    flows = set()
    for k, s in enumerate((-0.45, 0.4)):
        for y in range(wy1 + 3, reach + 1):
            x = int(math.floor(kx + s * half(y) + 0.5))
            flows |= {(x, y), (x - 1 if s < 0 else x + 1, y)} if pos == 2 else {(x, y)}
    seam = {(x, y) for y in range(wy0 - 1, wy1 + 3) for x in range(wx0 - 2, wx1 + 3)
            if (wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1)
            and not (x in (wx0 - 1, wx1 + 1) and y in (wy0 - 1, wy1 + 1))
            or (wx0 + 2 <= x <= wx1 - 2 and y == wy1 + 2)}   # a breach in the cone's front: the digits' field

    mouth = B._ellipse(kx, top + 1.5, ht - 2.0, 1.8, int(kx - ht), int(kx + ht) + 1, top, top + 3)

    def ink(x, y):
        if (x, y) in mouth:
            return GLO if pos and (x + y) & 1 else RED    # the crater's mouth, glowing once it smokes
        if (x, y) in seam:
            return GLO                              # the lava lake in the crater: the digits' field
        if (x, y) in flows:
            return GLO
        u = (x + 0.5 - kx) / half(y)
        if u > 0.4:
            return BLK                              # the shaded flank: black, so the cone stands off a grey
        if u < -0.7 and (x + y) & 1:                # ground on the Hercules
            return GLO                              # the lit flank
        return RED                                  # the rock
    a.blob(cone, ink)
    if pos == 0:                                    # a CURL of ash (paint)
        for k in range(12):
            sx = int(kx + 1 + 2.5 * math.sin(k * 0.6))
            if k % 3 != 2:
                a.put(sx, top - 2 - k, GLO, "shadow")
    elif pos == 1:                                  # a COLUMN of ash, dithered, widening as it rises
        for k in range(22):
            w = 1.5 + k * 0.28
            xc = kx + 2.0 * math.sin(k * 0.35)
            for x in range(int(xc - w), int(xc + w) + 1):
                y = top - 2 - k
                a.put(x, y, GLO if (x + y) & 1 else BLK, "shadow")   # ash: bright and black, on any ground
    else:                                           # ERUPTING: a fountain and flying bombs (paint)
        for k in range(14):
            w = 1.0 + 0.35 * k if k < 9 else 4.0 - 0.6 * (k - 9)
            for x in range(int(kx - w), int(kx + w) + 1):
                y = top - 1 - k
                edge = abs(x + 0.5 - kx) > w - 1.0
                a.put(x, y, BLK if edge else GLO, "shadow")
        for (gx, gy) in ((-12, -18), (11, -21), (-7, -24), (15, -12), (-15, -9)):
            a.put(int(kx) + gx, top + gy, GLO, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["cone%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _cone(B, p, x0, y0, tops, q))(_k)
