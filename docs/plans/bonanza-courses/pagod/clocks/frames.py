"""PORCELAIN PAGODA's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's
G23).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: on `palette 2` (mode 5's, bright, a black ground) the tool's BLK (0) is black, CYN (1) light cyan -
the cobalt of blue-and-white porcelain -, MAG (2) light RED (lacquer, an ember) and WHT (3) white - the porcelain
itself.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white, so every form is carried by white and
black as well.

The four clocks, in the course file's order: the FINIAL (15, 12), the BURNER's TOWER (30, 5), ROOF 2's EAVE
(22, 21) and the GATE and SHRINE (29, 33, the start's and the cup's).  The ROUTE meets them gate (0 s), roof 2's
eave (the climb, about 10 - 20 s), the finial (about 25 s), the tower (about 41 s) - so the frames that show time
running out go 0 at the gate, 1 at the eave, 2 at the finial, 3 at the tower, and each concept's list below reads
2, 3, 1, 0 (the file's order).

  joss    an INCENSE CLOCK (the pick, CLOCKS.md): a blue-and-white porcelain CENSER on a lacquered stand, the
          digits on its belly, and a stick of incense in its ash that BURNS DOWN the course - tall at the gate,
          three-quarters on roof 2's eave, half at the finial, a smouldering stub at the burner's tower - with its
          smoke rising off the ember, more of it the shorter the stick.  China told the hours by burning incense,
          and the course's one great fall is ridden down an incense burner's smoke.
  crack   a blue-and-white VASE, the digits on its belly, whose glaze CRACKS as the time goes - whole at the gate,
          a hairline from its lip on roof 2's eave, a branching crack at the finial, a chip out of the lip and
          the crack through to the foot at the tower: the vase the descent carries, and what a slow player
          risks.

Thin parts (the incense stick, its ember and smoke, the cracks' ends, the ash and the shadows) are PAINT
(`put(..., "shadow")`), not the clock's geometry: the guide's top note on art (a thin keyed part cuts a mask in
every block it crosses).  No frame uses a `digits` offset: the digits sit where the crystal's do, so G9 - G12 are
the crystal's."""

CONCEPTS = {
    "joss": [("joss2", ""), ("joss3", ""), ("joss1", ""), ("joss0", "")],
    "crack": [("crack2", ""), ("crack3", ""), ("crack1", ""), ("crack0", "")],
}
BASE = "crystal"


def _porcelain(B, wx0, wx1, wy0, wy1, xl, xr):
    """a lit porcelain form's ink across XL .. XR: white, its shade at the right in white and black; the digits'
    field plain white"""
    BLK, WHT = B.BLK, B.WHT

    def ink(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT
        if x >= xr - 1 and (x + y) & 1:
            return BLK
        return WHT
    return ink


# ---- joss: the INCENSE CLOCK, a censer whose stick burns down --------------------------------------------------
JOSS_STICK = {0: 22, 1: 16, 2: 10, 3: 3}          # the stick's length over the ash, px
JOSS_SMOKE = {0: 5, 1: 7, 2: 9, 3: 12}            # its smoke's rise over the ember, px
_SMOKE = ((0, -1), (1, -2), (1, -3), (0, -4), (-1, -5), (-1, -6), (0, -7), (1, -8), (1, -9), (0, -10), (-1, -11),
          (-1, -12))


def _joss(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 4, 10.0, 3.2)
    kx = int(fx) - 1                               # the stand's and the stick's axis
    # the STAND: a lacquered (red) post on a foot, a white rim of light on its left
    bot = wy1 + 4                                  # the bowl's bottom row
    stand = {(x, y) for y in range(bot, cy - 1) for x in range(kx - 2, kx + 3)}
    stand |= {(x, y) for y in range(cy - 4, cy) for x in range(kx - 6 + (cy - 1 - y), kx + 7 - (cy - 1 - y))}
    stand |= {(x, y) for y in range(bot, bot + 2) for x in range(kx - 5, kx + 6)}

    def lacquer(x, y):
        lo = min(xx for (xx, yy) in stand if yy == y)
        hi = max(xx for (xx, yy) in stand if yy == y)
        if x <= lo + 1:
            return WHT
        if x >= hi - 1 and (x + y) & 1:
            return BLK
        return MAG
    a.blob(stand, lacquer)
    # the CENSER: a round bowl, the digits on its belly between two cobalt bands, its rim and two ring ears
    top = wy0 - 4                                  # the rim's row
    bowl = set()
    for y in range(top, bot + 1):
        t = (y - top) / float(bot - top)
        hw = 13.5 - 6.0 * t * t                    # wide at the rim, round to the foot
        for x in range(int(kx - hw), int(kx + hw) + 2):
            bowl.add((x, y))
    xl = min(x for (x, _y) in bowl)
    xr = max(x for (x, _y) in bowl)
    base = _porcelain(B, wx0, wx1, wy0, wy1, xl, xr)

    def glaze(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT
        if y in (wy0 - 2, wy1 + 2):
            return CYN                             # the two cobalt bands
        if y == top + 1:
            return CYN if (x & 1) else WHT         # a key-fret under the rim
        if y > wy1 + 2:
            return CYN if (x + y) % 3 == 0 else base(x, y)   # petals round the foot
        return base(x, y)
    a.blob(bowl, glaze)
    for s in (-1, 1):                              # the ring EARS (cobalt), either side of the rim
        ex = kx + s * 15 + (1 if s > 0 else 0)
        a.pattern((".K.", "KCK", ".K."), ex - 1, top + 1)
    # the ASH in its mouth (paint), the stick standing in it
    for x in range(kx - 9, kx + 11):
        a.put(x, top - 1, BLK)
    for x in range(kx - 7, kx + 9, 3):
        a.put(x, top - 1, WHT, "shadow")
    L = JOSS_STICK[pos]
    for y in range(top - 1 - L, top - 1):
        a.put(kx, y, WHT, "shadow")                # the stick, lit on its left (white on the Hercules too)...
        a.put(kx + 1, y, MAG, "shadow")            # ...and lacquer red
    ey = top - 2 - L
    a.put(kx, ey, WHT, "shadow")                   # the EMBER
    a.put(kx, ey + 1, MAG, "shadow")
    for k, (dx, dy) in enumerate(_SMOKE[:JOSS_SMOKE[pos]]):     # the SMOKE, rising and curling (paint)
        a.put(kx + dx, ey + dy, WHT if k % 3 else CYN, "shadow")
    if pos == 3:                                   # the stub's ash fallen on the rim
        for x in (kx - 4, kx - 2, kx + 3):
            a.put(x, top - 1, WHT, "shadow")
    return a.done(tops)


# ---- crack: the blue-and-white VASE whose glaze cracks ---------------------------------------------------------
def _seg(pts):
    """the pixels of a polyline through PTS (dx, dy) - a crack's path"""
    out = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        n = max(abs(xb - xa), abs(yb - ya))
        for k in range(n + 1):
            out.append((xa + round((xb - xa) * k / float(n)), ya + round((yb - ya) * k / float(n))))
    return out


# the CRACK's path, (dx, dy) off (the axis, the digits' window's top row): it runs from the lip down the shoulder,
# then down the belly's right beside the digits, then to the foot; a branch off the shoulder to the left
_C1 = [(2, -14), (3, -12), (5, -9), (7, -6)]
_C2 = _C1 + [(10, -4), (11, -1), (12, 3)]
_CB = [(5, -9), (2, -6), (-1, -5)]
_C3 = _C2 + [(11, 8), (12, 12), (9, 16), (8, 20)]
_CRACKS = {0: [], 1: _seg(_C1), 2: _seg(_C2) + _seg(_CB), 3: _seg(_C3) + _seg(_CB) + _seg([(-11, 9), (-9, 13)])}


def _crack(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    B._clock_top_shadow(a, 4, 9.0, 3.0)
    kx = int(fx) - 1
    lip = wy0 - 15
    body = set()
    for y in range(lip, cy - 1):
        if y <= lip + 1:
            hw = 5.5                               # the lip
        elif y <= wy0 - 10:
            hw = 3.5                               # the neck
        elif y <= wy0 - 4:
            hw = 3.5 + (y - (wy0 - 10)) * 1.7     # the shoulder
        elif y <= wy1 + 4:
            hw = 13.5                              # the belly
        else:
            hw = max(6.0, 13.5 - (y - wy1 - 4) * 0.75)   # tapering to the foot
        for x in range(int(kx - hw), int(kx + hw) + 2):
            body.add((x, y))
    xl = min(x for (x, _y) in body)
    xr = max(x for (x, _y) in body)
    base = _porcelain(B, wx0, wx1, wy0, wy1, xl, xr)

    def glaze(x, y):
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return WHT
        if y in (wy0 - 2, wy1 + 2, lip + 2):
            return CYN                             # the cobalt bands
        if wy0 - 9 <= y <= wy0 - 4 and (x - kx + y) % 4 == 0:
            return CYN                             # clouds on the shoulder
        if y > wy1 + 4 and ((x - kx) % 4 == 0 or y == cy - 3):
            return CYN                             # the lotus panels round the foot
        return base(x, y)
    a.blob(body, glaze)
    for (dx, dy) in _CRACKS[pos]:                  # the CRACK, from the lip down (paint: a ball behind it is
        x, y = kx + dx, wy0 + dy                   # drawn over a thin line rather than masked)
        if (x, y) in body and not (wx0 <= x <= wx1 and wy0 <= y <= wy1):
            a.put(x, y, BLK, "shadow")
    if pos == 3:                                   # a CHIP out of the lip (red: the clay showing)
        for (x, y) in ((kx + 4, lip), (kx + 5, lip), (kx + 5, lip + 1), (kx + 6, lip)):
            a.put(x, y, MAG)
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["joss%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _joss(B, p, x0, y0, tops, q))(_k)
    DRAW["crack%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _crack(B, p, x0, y0, tops, q))(_k)
