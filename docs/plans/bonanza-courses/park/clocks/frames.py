"""ARCHWAY PARK's clock CONCEPTS (course 13, 2026-12-07; the method is ../../clockkit.py's, the brief the course
guide's G23: the digits fit into the art, no flat squares, something on the clock says where on the course it
stands).  Each frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's
inks BY INDEX: PARK is `palette 0`, so the tool's BLK (0) is black, CYN (1) GREEN, MAG (2) RED and WHT (3) YELLOW;
on the Hercules green and red are one grey checker and yellow is white, so every form is carried by yellow and
black as well.  The course's own stone is red: plain red left faces, red-and-black dithered right faces, tops
of yellow and green.

The four clocks, in the course file's order: THE START (23, 37, beside the start), THE CHUTE (33, 26, on a red
pillar at the top of the first chute), THE SEE-SAW (14, 21, on a pillar by the see-saw) and THE COLONNADE (5, 3,
on the ring of the branch's second goal, at the colonnade's end).

  lamp   the tool's park LAMP-POST CLOCK (FIRST ROLL's option, not chosen there): no new code, one frame for all
         four.  The baseline a new frame has to beat.
  gate   INSTALLED (tools/bbcourse.py's `_clock_gate`, drawn the same): a little red stone ARCHWAY, the
         course's own object in small: two piers and a head over a round-headed opening, the digits on a
         yellow plaque in the head, a yellow-and-green coping on top (the course's tops).  IVY climbs it as
         the park grows wilder down the course:
           gate0 (start)      bare stone
           gate1 (chute)      a sprig of ivy at the left pier's foot
           gate2 (see-saw)    ivy up both piers, a yellow flower
           gate3 (colonnade)  ivy over the head, in flower, and a pennant on the coping: the far goal
  dial   a park SUNDIAL: a red stone pedestal on a plinth, the digits on a yellow plaque on its front, a capital,
         and on top a yellow dial plate with its gnomon, whose SHADOW swings round the dial from morning to
         sunset down the course:
           dial0 (start)      morning, a long shadow to the left
           dial1 (chute)      mid-morning, shorter, up and left
           dial2 (see-saw)    afternoon, up and right
           dial3 (colonnade)  sunset, a long shadow to the right, the dial's rim lit

The leaves, the flowers, the pennant's flag and the gnomon's shadow are drawn where the stone already is (ink
on the face, no new block); the pennant's staff and the gnomon are thin parts and PAINT (the guide's note)."""
import math

CONCEPTS = {
    "lamp": [("lamp", "")] * 4,
    "gate": [("gate0", ""), ("gate1", ""), ("gate2", ""), ("gate3", "")],
    "dial": [("dial0", ""), ("dial1", ""), ("dial2", ""), ("dial3", "")],
}
BASE = "gate"                                         # installed: tools/bbcourse.py's `_clock_gate`, drawn the same


def _stone(B, xl, xr):
    """the course's stone across XL .. XR: a yellow lit edge, red, the red-and-black dither down the right"""
    def ink(x, y):
        if x == xl + 1:
            return B.WHT
        if x >= xr - 2:
            return B.MAG if (x + y) & 1 else B.BLK
        return B.MAG
    return ink


def _gate(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    X0, X1 = wx0 - 6, wx1 + 6                       # the arch's outer edges
    H0, H1 = wy0 - 4, wy1 + 4                       # the HEAD: from the coping's foot to the opening's crown
    P = 6                                           # a pier's width
    ox0, ox1 = X0 + P, X1 - P                       # the opening
    orx, ocx = (ox1 - ox0 + 1) / 2.0, (ox0 + ox1 + 1) / 2.0
    spr = H1 + int(orx * 0.8)                       # the springing line: under it the opening is straight
    a.shadow(5, 12, 3.0)
    stone = set()
    for y in range(H0, cy + 1):
        for x in range(X0, X1 + 1):
            if y > H1 and ox0 <= x <= ox1:          # the OPENING, a round head over straight jambs
                if y >= spr:
                    continue
                u = (x + 0.5 - ocx) / orx
                if u * u + ((spr - y) / (spr - H1 + 0.5)) ** 2 <= 1.0:
                    continue
            stone.add((x, y))
    ink = _stone(B, X0, X1)

    def sink(x, y):
        if wx0 - 2 <= x <= wx1 + 2 and wy0 - 2 <= y <= wy1 + 2:
            return WHT if (x in (wx0 - 2, wx1 + 2) or y in (wy0 - 2, wy1 + 2)) else BLK   # the plaque's frame
        if y > H1 and x == ox1 + 2:
            return WHT                              # the right jamb, facing the light (inside its black edge):
                                                    # the pier's edge on a red wall and on the Hercules' grey
        if y > H1 and x == ox0 - 1:
            return BLK if (x + y) & 1 else MAG
        if (y - H0) % 7 == 6 and y < cy - 2 and (x < ox0 or x > ox1 or y <= H1):
            return BLK if (x + y) & 1 else ink(x, y)   # the courses of stone, a dotted joint
        return ink(x, y)
    a.blob(stone, sink)
    a.window(WHT, None)
    kx = int(ocx)                                   # the KEYSTONE over the opening's crown
    a.pattern((".KKK.", "KWMMK", ".KMK."), kx - 2, H1 - 1)
    cop = set()                                     # the COPING: the course's tops, a block of yellow and green
    for y in range(H0 - 6, H0):
        for x in range(X0 - 2, X1 + 3):
            cop.add((x, y))
    a.blob(cop, lambda x, y: (WHT if ((x - X0 + 2 * (y - H0)) // 5) & 1 else CYN) if y < H0 - 2 else
           (MAG if (x + y) & 1 else BLK))
    if pos:                                         # IVY: leaves over the stone (ink on the face, no new block)
        def leaf(x, y, flower=False):
            """a leaf (green, black-veined) or a FLOWER (yellow with a black eye): only on stone already drawn"""
            rows = (".W.", "WKW", ".W.") if flower else (".C.", "CCC", "CKC", ".K.")
            for j, r in enumerate(rows):
                for i, ch in enumerate(r):
                    xy = (x - 1 + i, y + j)
                    if ch != "." and xy in a.out and a.layer.get(xy) != "shadow":
                        a.put(xy[0], xy[1], {"C": CYN, "K": BLK, "W": WHT}[ch])
        reach = {1: (cy - 8, None), 2: (H1 + 2, cy - 14), 3: (H0, H0)}[pos]
        for k, y in enumerate(range(cy - 4, reach[0] - 1, -4)):        # up the LEFT pier
            leaf(X0 + 1 + (k % 2) * 2, y, flower=(pos >= 2 and k == 3))
        if reach[1] is not None:                                        # up the RIGHT pier
            for k, y in enumerate(range(cy - 4, reach[1] - 1, -4)):
                leaf(X1 - 4 + (k % 2) * 2, y, flower=(pos == 3 and k == 2))
        if pos == 3:                                                    # over the head, round the plaque
            for k, x in enumerate(range(X0 + 1, X1 - 1, 4)):
                leaf(x, H0 + (k % 2), flower=(k % 3 == 1))
            sx_ = X1 - 4                                                # the PENNANT on the coping (paint):
            for y in range(H0 - 17, H0 - 6):                            # a yellow staff, black-edged right
                a.put(sx_, y, WHT, "shadow")
                a.put(sx_ + 1, y, BLK, "shadow")
            for j, r in enumerate(("KKK.....", "MMWKK...", "MMMWWKK.", "MMMMMWWK", "MMMKKK..", "KKK.....")):
                for i, ch in enumerate(r):
                    if ch != ".":
                        a.put(sx_ + 1 + i, H0 - 17 + j, {"K": BLK, "W": WHT, "M": MAG}[ch], "shadow")
    return a.done(tops)


_DIAL_SHADOW = ((-12, 2), (-7, -3), (7, -3), (12, 2))     # where the gnomon's shadow ends, from its foot


def _dial(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, MAG, WHT = B.BLK, B.MAG, B.WHT
    cx, cy, fx = a.cx, a.cy, a.fx
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    a.shadow(5, 11, 2.6)
    C0, C1 = wx0 - 3, wx1 + 3                       # the PEDESTAL's die, round the plaque
    N0, N1 = wx0 + 1, wx1 - 1                       # ...and its NECK under it, a baluster's waist
    base = {(x, y) for y in range(cy - 4, cy + 1) for x in range(C0 - 2, C1 + 3)}       # the PLINTH
    pl = _stone(B, C0 - 2, C1 + 2)
    a.blob(base, lambda x, y: WHT if y == cy - 3 and x < C1 + 1 else pl(x, y))
    die = {(x, y) for y in range(wy0 - 3, wy1 + 4) for x in range(C0, C1 + 1)}
    neck = {(x, y) for y in range(wy1 + 4, cy - 4) for x in range(N0, N1 + 1)}
    nk = _stone(B, N0, N1)
    a.blob(neck, lambda x, y: BLK if y == wy1 + 6 or (y - wy1) % 4 == 0 and x in (fx - 3, fx + 2) else nk(x, y))
    a.blob(die, _stone(B, C0, C1))
    a.window(WHT, BLK)
    cap = {(x, y) for y in range(wy0 - 5, wy0 - 2) for x in range(C0 - 2, C1 + 3)}      # the CAPITAL
    cp = _stone(B, C0 - 2, C1 + 2)
    a.blob(cap, lambda x, y: WHT if y == wy0 - 4 and x < C1 else cp(x, y))
    dy = wy0 - 9.5                                  # the DIAL PLATE: a flat disc seen from above, 1 px thick
    rx, ry = 4 * a.n + 6.5, 4.5
    face = {(x, y) for y in range(int(dy - ry) - 1, int(dy + ry) + 2) for x in range(int(kx - rx) - 1,
            int(kx + rx) + 2) if ((x + 0.5 - kx) / rx) ** 2 + ((y + 0.5 - dy) / ry) ** 2 <= 1.0}
    side = {(x, y + k) for (x, y) in face for k in (1,)} - face
    for (x, y) in side:                             # its edge under the face, black
        a.put(x, y, BLK if (x, y + 1) not in side and (x, y + 1) not in face else
              (MAG if x + 0.5 < kx + rx * 0.5 or (x + y) & 1 else BLK))
    for (x, y) in face:
        edge = any((x + ddx, y + ddy) not in face for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        a.put(x, y, BLK if edge else (MAG if pos == 3 and x + 0.5 < kx - rx * 0.45 else WHT))
    gx, gy = int(kx), int(dy)
    for ang in (200, 235, 270, 305, 340):           # the HOUR marks round the face's far half
        t = math.radians(ang)
        hx, hy = int(round(kx - 0.5 + (rx - 2.5) * math.cos(t))), int(round(dy - 0.5 + (ry - 1.6) * math.sin(t)))
        if (hx, hy) in face and a.out[(hx, hy)] != BLK:
            a.put(hx, hy, BLK)
    sx, sy = _DIAL_SHADOW[pos]                      # the gnomon's SHADOW across the face (ink on the face)
    steps = max(abs(sx), abs(sy))
    for k in range(0, steps + 1):
        x, y = gx + int(round(sx * k / float(steps))), gy + int(round(sy * k / float(steps)))
        if (x, y) in face:
            a.put(x, y, BLK)
    for j, r in enumerate(("KK....", "KWK...", "KWWK..", "KWWWK.", "KWWWWK", "KKKKKK")):  # the GNOMON (paint): a
        for i, ch in enumerate(r):                                                    # fin, lit, on the face
            if ch != ".":
                a.put(gx - 1 + i, gy - 5 + j, BLK if ch == "K" else WHT, "shadow")
    if pos == 3:                                    # the setting SUN low over the plate's left (paint)
        sxc, syc = int(kx - rx) - 2, gy - 7
        for (ddx, ddy) in ((-1, 0), (0, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
            a.put(sxc + ddx, syc + ddy, WHT if (ddx, ddy) in ((0, 0), (0, -1), (0, 1)) else MAG, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["gate%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _gate(B, p, x0, y0, tops, q))(_k)
    DRAW["dial%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _dial(B, p, x0, y0, tops, q))(_k)
