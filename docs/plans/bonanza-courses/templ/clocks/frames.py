"""THE SUNKEN TEMPLE's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23).
Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 2 ground 1` the tool's BLK (0) is the dark ground's BLUE on the CGA (every edge, and the digits'
default ink), CYN (1) light cyan - the course's WATER -, MAG (2) light RED - its sandstone's faces -, WHT (3) white;
on the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form is carried by white and black as well.

The three clocks, in the course file's order, which is also the order the route meets them: the TEMPLE (28, 12, the
start's, 0 s), the UNDERCROFT (28, 32, beside the plate, about 15 - 18 s) and the ALTAR (8, 13, the finish, about
38 s).  So each concept's frames read 0, 1, 2 down the file.

  flood  a STELE, the digits cut in its white face, standing in a pool of WATER THAT RISES as the time goes: the
         temple sinking.  flood0 (the temple) the water a ring round its foot; flood1 (the undercroft) half way up
         its shaft; flood2 (the altar) at the digits' sill, the stele's foot lost under a cyan flood
  sun    the SUN DISC on a staff, the digits on its white face; it is ECLIPSED as the time goes: a full sun with
         twelve rays at the temple, half its rays and a shadow over its right half at the undercroft, a dark disc
         with only a white corona at the altar
  jar    a CLEPSYDRA (the Egyptian water clock): a stone jar on a foot, the digits on its white band, a stream
         from a spout at its foot; the water's line, seen through a slot down its front, FALLS as the time goes

Thin parts (the stream, the spout's drip, the sun's rays and corona, the ripples) are PAINT (`put(..., "shadow")`),
not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in every block it crosses).  No
frame uses a `digits` offset: the digits sit where the crystal's do, so G9 - G12 are the crystal's."""
import math

CONCEPTS = {
    "flood": [("flood0", ""), ("flood1", ""), ("flood2", "")],
    "sun": [("sun0", ""), ("sun1", ""), ("sun2", "")],
    "jar": [("jar0", ""), ("jar1", ""), ("jar2", "")],
}
BASE = "crystal"


# ---- flood: the STELE in rising water ------------------------------------------------------------------------
FLOOD_UP = {0: 3, 1: 13, 2: 22}                   # the water's surface, px over the tile's floor line


def _flood(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    xl, xr = wx0 - 3, wx1 + 3                      # the stele: as wide as the window and a 2 px margin
    top = wy0 - 6
    stele = {(x, y) for y in range(top, cy - 1) for x in range(xl, xr + 1)}
    for k in range(1, 5):                          # its top, rounded in
        stele |= {(x, top - k) for x in range(xl + 2 * k, xr - 2 * k + 1)}

    def stone(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the digits' face
        if y == wy1 + 2 and xl + 2 <= x <= xr - 2:
            return BLK                             # a cut line under the face
        if x <= xl + 2:
            return WHT                             # the lit edge
        if x >= xr - 2:
            return BLK if (x + y) & 1 else MAG     # the shade
        return MAG
    a.blob(stele, stone)
    sy = cy - FLOOD_UP[pos]                        # the water's surface line
    rx = 15.0
    water = set()
    for (x, y) in B._ellipse(cx, cy - 1, rx, 5.0, cx - 16, cx + 16, cy - 7, cy + 5):   # the pool's floor
        water.add((x, y))
    for y in range(sy, cy - 1):                    # the body of water from the floor up to the surface
        for x in range(int(cx - rx), int(cx + rx) + 1):
            water.add((x, y))
    surf = B._ellipse(cx, sy, rx, 4.0, cx - 16, cx + 16, sy - 5, sy + 4)
    water |= surf
    for (x, y) in water:
        e = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - sy) / 4.0) ** 2
        if (x, y) in surf and e > 0.72 and y < sy:
            ink = WHT                              # the surface's far rim, catching the light
        elif (x, y) in surf and (x, y) in stele and y < sy:
            ink = stone(x, y)                      # the stele stands up out of the surface
        elif (x, y) in stele and x in (xl, xr):
            ink = BLK if y & 1 else CYN            # the stele's edges, seen through the water
        elif (y - sy) % 4 == 2 and (x // 2 + y) % 3:
            ink = WHT                              # the water's swell: white lines across it (the Hercules' cue)
        elif (x, y) in stele and (x + y) & 1:
            ink = MAG                              # the stele's foot, seen through the water
        else:
            ink = CYN
        a.put(x, y, ink)
    edge = {(x, y) for (x, y) in water if any((x + dx, y + dy) not in water and (x + dx, y + dy) not in stele
                                              for dx, dy in ((1, 0), (-1, 0), (0, 1)))}
    for (x, y) in edge:
        a.put(x, y, BLK)
    for k, dx in enumerate((-11, -6, 7, 12)):      # ripples on the surface (paint)
        if pos or k % 2:
            a.put(cx + dx, sy + (1 if k % 2 else -1), WHT, "shadow")
            a.put(cx + dx + 1, sy + (1 if k % 2 else -1), WHT, "shadow")
    return a.done(tops)


# ---- sun: the SUN DISC, eclipsed -------------------------------------------------------------------------------
SUN_RAYS = {0: 12, 1: 6, 2: 0}


def _sun(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 3, 7.0, 2.6)
    a.column(int(fx) - 2, wy1 + 9, cy - 2)         # the staff
    for (x, y) in B._ellipse(int(fx) - 0.5 + 0.5, cy - 1, 4.0, 2.0, cx - 6, cx + 6, cy - 4, cy + 2):
        a.put(x, y, BLK if (x + y) & 1 else MAG, "shadow")   # its socket
    r = 13.0
    disc = B._ellipse(fx, fy, r, r * 0.92, int(fx - r) - 1, int(fx + r) + 1, int(fy - r) - 1, int(fy + r) + 1)

    def face(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the digits' face: always plain, always read
        if pos == 0:
            return WHT if ((x - fx) ** 2 + (y - fy) ** 2) < 30 or x < fx - 6 else MAG
        if pos == 1:
            return (BLK if (x + y) & 1 else MAG) if x > fx + 3 else (WHT if x < fx - 6 else MAG)
        return BLK if (x + y) & 1 else CYN          # the dark sun
    a.blob(disc, face)
    n = SUN_RAYS[pos]
    for k in range(n):                             # the rays (paint), from the rim outward
        t = 2 * math.pi * k / 12.0 + (math.pi / 12 if pos == 1 else 0)
        if pos == 1 and math.cos(t) > 0.1:
            continue                               # the shadowed side has lost its rays
        for s in range(3, 8):
            a.put(int(round(fx + (r + s) * math.cos(t))), int(round(fy + (r + s) * 0.92 * math.sin(t))),
                  WHT if s < 6 else MAG, "shadow")
    if pos == 2:                                   # the corona: a broken white ring just off the rim
        for k in range(48):
            t = 2 * math.pi * k / 48.0
            if k % 3:
                a.put(int(round(fx + (r + 2) * math.cos(t))), int(round(fy + (r + 2) * 0.92 * math.sin(t))),
                      WHT, "shadow")
    return a.done(tops)


# ---- jar: the CLEPSYDRA, draining --------------------------------------------------------------------------------
JAR_LEVEL = {0: 0.1, 1: 0.5, 2: 0.88}             # the water's line down the slot, 0 its top, 1 its foot


def _jar(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 4, 10.0, 3.4)
    jx = fx - 0.5
    y_top, y_foot = wy0 - 8, cy - 5               # the jar's mouth and its foot's top
    body = set()
    for y in range(y_top, y_foot + 1):             # a tall jar: wide at the band, narrowing to the foot
        t = (y - y_top) / float(y_foot - y_top)
        hw = 9 + 4 * math.sin(math.pi * min(1.0, t * 1.15)) - (2 if t < 0.08 else 0)
        for x in range(int(jx - hw), int(jx + hw) + 1):
            body.add((x, y))
    body |= {(x, y) for y in range(y_foot, cy - 1) for x in range(int(jx - 6), int(jx + 6) + 1)}   # the foot
    s0, s1 = wy1 + 3, y_foot - 2                   # the slot down its front, under the band
    lvl = int(round(s0 + JAR_LEVEL[pos] * (s1 - s0)))

    def clay(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT                             # the band: the digits
        if y in (wy0 - 2, wy1 + 1) and wx0 - 1 <= x <= wx1 + 1:
            return BLK
        if abs(x - jx) <= 1.5 and s0 <= y <= s1:
            return BLK if y < lvl else (WHT if y == lvl else CYN)   # the slot: empty above, water below
        lo = min(xx for (xx, yy) in body if yy == y)
        hi = max(xx for (xx, yy) in body if yy == y)
        if x <= lo + 2:
            return WHT
        if x >= hi - 2 and (x + y) & 1:
            return BLK
        return MAG
    a.blob(body, clay)
    sx, sy = int(jx) + 7, y_foot - 3               # the spout, low on its right, and the stream (paint)
    a.pattern(("KKK", "KWK"), sx, sy - 1)
    n = {0: 6, 1: 4, 2: 2}[pos]
    for k in range(n):
        a.put(sx + 2 + k // 3, sy + 1 + k, CYN if k % 2 else WHT, "shadow")
    for dx in (0, 2, 4):                            # the splash on the tile
        a.put(sx + 1 + dx, cy + 2, CYN, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["flood%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _flood(B, p, x0, y0, tops, q))(_k)
    DRAW["sun%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _sun(B, p, x0, y0, tops, q))(_k)
    DRAW["jar%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _jar(B, p, x0, y0, tops, q))(_k)
