"""DRAGON'S SPINE's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: on `palette 0 dim` the tool's BLK (0) is black, CYN (1) dim GREEN (the scales), MAG (2) dim RED
(the belly), WHT (3) BROWN - the brightest ink the course has, so it is the "lit" ink and the digits' ground; on
the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form is carried by brown and black as well.

The three clocks, in the course file's order, ARE the route's order: the TAIL (41, 42, the start's), the WITHERS
(19, 26, where the two roads meet) and the HEAD (17, 5, beside the cup).  So every concept's frames go 0, 1, 2
down the file.  The course's one idea is that the dragon is ASLEEP and the ball runs its back: time running out
is the dragon WAKING.

  wake    the dragon's EYE over a scale plate that carries the digits (the pick, CLOCKS.md): SHUT at the tail (a
          green lid, a black lash line), HALF OPEN at the withers (a slit of brown iris under a heavy lid), WIDE at
          the head - a brown iris, a black slit pupil, a red rim - under a black brow.  The head's clock is the
          eye the course sheet calls "the other eye", so the last one looks back at the player
  egg     a dragon's EGG in a nest, the digits on its shell: whole at the tail, CRACKED at the withers, HATCHING at
          the head (the shell's top gone, a hatchling's snout and eye over the rim, shards on the tile)
  plate   a single SCALE on a bone stake, the digits on it; it HEATS as the dragon wakes - green, brown, red

Thin parts (the nest's twigs, the shards, the stake's shadow) are PAINT (`put(..., "shadow")`), not the clock's
geometry: the guide's top note on art (a thin keyed part cuts a mask in every block it crosses).  No frame uses a
`digits` offset: the digits sit where the crystal's do, so G9 - G12 are the crystal's."""

CONCEPTS = {
    "wake": [("wake0", ""), ("wake1", ""), ("wake2", "")],
    "egg": [("egg0", ""), ("egg1", ""), ("egg2", "")],
    "plate": [("plate0", ""), ("plate1", ""), ("plate2", "")],
}
BASE = "crystal"


def _stake(B, a):
    """a 4-px bone stake from the tile to under the plate, and its shadow (paint)"""
    BLK, MAG, WHT = B.BLK, B.MAG, B.WHT
    wx0, wx1, wy0, wy1 = a.win
    a.shadow(4, 8, 2.4)
    a.column(int(a.fx) - 2, wy1 + 5, a.cy - 1, lit=WHT, shade=MAG)


def _scale(B, a, body):
    """the SCALE round the digits: a shield, round-topped and pointed below, black-edged, its left rim lit,
    BODY its ink; the window plain brown in a black frame"""
    BLK, WHT = B.BLK, B.WHT
    wx0, wx1, wy0, wy1 = a.win
    xl, xr, yt, yb = wx0 - 4, wx1 + 4, wy0 - 4, wy1 + 4
    mid = (xl + xr) / 2.0
    half = (xr - xl) / 2.0
    cells = set()
    for y in range(yt, yb + 7):
        for x in range(xl, xr + 1):
            if y <= yt + 1 and abs(x + 0.5 - mid) > half - 2 + (y - yt):
                continue                                   # the rounded top corners
            if y > yb and abs(x + 0.5 - mid) > half * (1.0 - (y - yb) / 7.0):
                continue                                   # the point
            cells.add((x, y))

    def ink(x, y):
        if x <= xl + 1 or (y <= yt + 1 and x < mid):
            return WHT                                     # the lit rim
        if x >= xr - 1 and (x + y) & 1:
            return BLK                                     # the shade
        return body(x, y)
    a.blob(cells, ink)
    a.window(WHT, BLK)
    return yt


# ---- wake: the dragon's EYE that opens (the dragon WAKING) --------------------------------------------------------------------------
WAKE_LID = {0: 9.0, 1: 0.0, 2: -9.0}               # the upper lid's edge, px below the eye's centre: shut, half, wide


def _wake(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    _stake(B, a)
    yt = _scale(B, a, lambda x, y: BLK if (x + 2 * y) % 9 == 0 else CYN)
    ex, rx, ry = a.fx - 0.5, 11.0, 5.5                 # the eye: an almond sitting on the plate's top
    ey = yt - ry + 1.5
    lid = WAKE_LID[pos]
    cells = set()
    for y in range(int(ey - ry) - 1, int(ey + ry) + 2):
        for x in range(int(ex - rx) - 1, int(ex + rx) + 2):
            u = (x + 0.5 - ex) / rx
            if abs(u) <= 1.0 and abs(y + 0.5 - ey) <= ry * (1.0 - u * u) + 0.5:
                cells.add((x, y))

    def ball(x, y):
        u, d = (x + 0.5 - ex) / rx, y + 0.5 - ey
        skin = WHT if (u < -0.45 and d < -1.5) else (BLK if (u > 0.55 and (x + y) & 1) else CYN)   # the lid:
        #                                         green scale, lit at its upper left, shaded to its right
        if pos == 0:                                       # SHUT: the crease a curve down, lashes under it
            if abs(d - 0.6 - 1.8 * (1.0 - u * u)) < 0.75 and abs(u) < 0.92:
                return BLK
            return skin
        if d < lid:
            return skin                                    # the lid, heavy at HALF
        if d < lid + 1:
            return BLK                                     # the lid's edge
        if abs(x + 0.5 - ex) < (1.0 if pos == 2 else 0.6):
            return BLK                                     # the slit pupil
        r = ((x + 0.5 - ex) / 5.0) ** 2 + (d / 5.0) ** 2
        if r <= 1.0:
            return WHT if (r < 0.55 or (x + y) & 1) else MAG   # the iris, brown fading to its red rim
        return MAG if (x + y) & 1 or pos == 2 else BLK     # the red of the eye (darker half open)
    a.blob(cells, ball)
    if pos == 0:
        for k in (-6, -2, 2, 6):                           # lashes under the shut lid
            a.put(int(ex) + k, int(ey + 3.6 - 0.02 * k * k), BLK)
    bx0, bx1 = int(ex - rx) - 2, int(ex + rx) + 3      # the BROW: a ridge of horn over the eye, three spikes on
    brow = set()                                       # it; it comes DOWN at the middle as the dragon wakes
    for x in range(bx0, bx1):
        u = (x + 0.5 - ex) / (rx + 2)
        yy = int(round(ey - ry - 1 + 2.2 * u * u - (0 if pos < 2 else 1.2 * (1 - abs(u)))))
        for k in range(4):
            brow.add((x, yy - k))
        if (x - int(ex)) % 7 in (2, 3) and abs(u) < 0.8:
            brow.add((x, yy - 4))
            if (x - int(ex)) % 7 == 3:
                brow.add((x, yy - 5))
    brow -= cells
    a.blob(brow, lambda x, y: WHT if x < ex - 3 else (MAG if (x + y) & 1 else WHT))
    return a.done(tops)


# ---- egg: the dragon's EGG that hatches ---------------------------------------------------------------------
def _egg(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    for (x, y) in B._ellipse(cx, cy - 1, 13.0, 4.6, cx - 14, cx + 14, cy - 7, cy + 5):    # the NEST (paint)
        e = ((x + 0.5 - cx) / 13.0) ** 2 + ((y + 0.5 - cy + 1) / 4.6) ** 2
        if e > 0.45:
            a.put(x, y, BLK if (x + 2 * y) % 3 == 0 else WHT, "shadow")
    if pos == 2:
        for (sx, sy) in ((-11, 2), (10, 1), (7, 3)):       # shards on the tile (paint)
            for (dx, dy, v) in ((0, 0, BLK), (1, 0, WHT), (2, 0, BLK), (1, 1, BLK)):
                a.put(int(cx) + sx + dx, cy + sy + dy, v, "shadow")
    ex, rx = fx - 0.5, (wx1 - wx0) / 2.0 + 6
    eb = cy - 3                                        # the egg's foot, in the nest
    et = wy0 - 11                                      # its top
    ecy, ery = (eb + et) / 2.0, (eb - et) / 2.0
    cut = wy0 - 3 if pos == 2 else None                # hatching: the shell over this row is gone
    cells = set()
    for y in range(et, eb + 1):
        for x in range(int(ex - rx) - 1, int(ex + rx) + 2):
            v = (y + 0.5 - ecy) / ery
            w = rx * max(0.0, 1.0 - v * v) ** 0.5
            if abs(x + 0.5 - ex) <= w and (cut is None or y >= cut + (2 if (x // 2) & 1 else 0)):
                cells.add((x, y))
    crack = set()
    if pos == 1:                                       # a zigzag crack across the shell over the digits
        for i, x in enumerate(range(int(ex - rx) + 2, int(ex + rx) - 1)):
            crack.add((x, wy0 - 4 + (1 if (i // 2) & 1 else -1)))
        for j in range(6):                             # ...and down the shell's side
            crack.add((int(ex + rx) - 3 - (j & 1), wy0 - 3 + 2 * j))
            crack.add((int(ex + rx) - 3 - (j & 1), wy0 - 2 + 2 * j))

    def shell(x, y):
        if (x, y) in crack:
            return BLK
        if x <= ex - rx + 2:
            return WHT                                     # the lit side
        if (x * x * 3 + y * 7 + x * y) % 13 == 0:
            return MAG                                     # red speckles
        if x >= ex + rx - 3 and (x + y) & 1:
            return BLK
        return CYN
    a.blob(cells, shell)
    a.window(WHT, BLK)
    if pos == 2:                                       # the HATCHLING: a snout and an eye over the broken rim
        a.pattern(("...KKKK.....",
                   "..KCCCCKK...",
                   ".KCWKCCCCKK.",
                   ".KCKKCCCCCCK",
                   "KCCCCCCCWWK.",
                   "KCCCCCCKKK..",
                   "KCCCCCCK...."), int(ex) - 6, cut - 7)
    return a.done(tops)


# ---- plate: a SCALE that heats --------------------------------------------------------------------------------
def _plate(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    _stake(B, a)
    body = (CYN, WHT, MAG)[pos]
    _scale(B, a, lambda x, y: body if (x + 2 * y) % 7 else BLK)
    return a.done(tops)


DRAW = {}
for _k in range(3):
    DRAW["wake%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _wake(B, p, x0, y0, tops, q))(_k)
    DRAW["egg%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _egg(B, p, x0, y0, tops, q))(_k)
    DRAW["plate%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _plate(B, p, x0, y0, tops, q))(_k)
