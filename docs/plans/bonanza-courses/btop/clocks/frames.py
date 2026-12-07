"""THE BIG TOP's clock CONCEPTS (2026-12-04; the method is ../../clockkit.py's, the brief the course guide's G23
and BTOP.md section 9: "a circus drum on a stand, the digits across its skin; or a ringmaster's top hat").  Each
frame is drawn with the tool's own _ClockArt round clock_face_geom's digits' blocks, in the course's inks BY
INDEX: on `palette 2 ground 1` the tool's BLK (0) is the tent's dark BLUE on the CGA (every edge and the digits'
default ink), 1 light cyan, 2 light RED, 3 white; on the Hercules 0 is black, 1 and 2 one grey checker, 3 white.

The four clocks, in the course file's order: the CANNON (35, 30, the start), the TOP STAGE (31, 6), the HIGH
PLATFORM (8, 6, the tightrope's mouth) and the CENTRE RING (22, 26, the finish).

  ball   the tool's own `ball` (LITTLE HOP's rubber ball, SPEC.md 142.18.5.2) - which on this palette is a RED
         AND WHITE circus ball, the seal's: colour 2 above and below a white band, the digits on the band.  No
         new code; installable today.
  drum   a circus BASS DRUM stood on its rim, its white skin to the screen carrying the digits, its red hoop
         laced white with the zig-zag of its cords; its two feet are paint.  The DRUMROLL builds down the
         programme, which is what a ringmaster's band does before the big trick:
           drum0 (cannon)   the mallet RESTING across the drum's foot
           drum1 (stage)    the mallet RAISED over its shoulder
           drum2 (platform) STRIKING: the mallet on the skin's edge, two beat marks - the tightrope's roll
           drum3 (ring)     TA-DA: a cymbal on top and a burst of stars - the finale
  hat    a ringmaster's TOP HAT, red, its broad white band the digits' field, upside down on the tile as a
         conjuror's is; a RABBIT comes out of it down the course:
           hat0 nothing; hat1 the ears' tips; hat2 the ears; hat3 the ears and a white wand's sparkle

Thin parts (mallets, cords, feet, ears, wands, stars) are PAINT (`put(..., "shadow")`), not the clock's geometry:
the guide's top note on art (a thin keyed part cuts a mask in every block it crosses), and this course has 23
masks to spare."""
import math

CONCEPTS = {
    "ball": [("ball", ""), ("ball", ""), ("ball", ""), ("ball", "")],
    "drum": [("drum0", ""), ("drum1", ""), ("drum2", ""), ("drum3", "")],
    "hat": [("hat0", ""), ("hat1", ""), ("hat2", ""), ("hat3", "")],
}
BASE = "crystal"


def _drum(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, RED, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    a.shadow(4, 10, 2.4)
    X0, X1 = wx0 - 4, wx1 + 4                       # the SHELL, seen from the side: a drum lying across
    Y0, Y1 = wy0 - 8, wy1 + 8
    ery = (Y1 - Y0) / 2.0
    ecy = (Y0 + Y1 + 1) / 2.0
    body = {(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)}
    head = B._ellipse(X0 + 0.5, ecy, 4.0, ery + 0.5, X0 - 5, X0 + 5, Y0 - 1, Y1 + 2)   # the near HEAD, lit
    body |= head
    body |= B._ellipse(X1 + 0.5, ecy, 4.0, ery + 0.5, X1 - 5, X1 + 5, Y0 - 1, Y1 + 2)   # the far end's curve

    def ink(x, y):
        if (x, y) in head and ((x + 0.5 - X0 - 0.5) / 4.0) ** 2 + ((y + 0.5 - ecy) / (ery + 0.5)) ** 2 <= 1.0:
            if ((x + 0.5 - X0 - 0.5) / 2.6) ** 2 + ((y + 0.5 - ecy) / (ery - 1.5)) ** 2 <= 1.0:
                return WHT                          # the skin
            return RED                              # its hoop
        if X1 - 2 <= x:
            return WHT if y in (Y0 + 1, Y1 - 1) else (RED if (x + y) & 1 else BLK)   # the far HOOP, in shade
        if wy0 - 1 <= y <= wy1 + 1 and wx0 - 1 <= x <= wx1 + 1:
            return WHT                              # the field
        if y in (Y0 + 1, Y1 - 1, wy0 - 2, wy1 + 2):
            return WHT                              # the hoops' edges, top and bottom
        if Y0 + 1 < y < wy0 - 2 or wy1 + 2 < y < Y1 - 1:
            k = (x - X0) % 8                        # the CORDS: a white zig-zag over the red shell
            yy = y - (Y0 + 2 if y < wy0 else wy1 + 3)
            if k == yy or k == 7 - yy:
                return WHT
            return RED if x < X1 - 5 or (x + y) & 1 else BLK
        return WHT if wy0 - 1 <= y <= wy1 + 1 else RED
    a.blob(body, ink)
    for side in (-1, 1):                            # the STAND: two splayed legs crossed under it (paint)
        for i in range(cy - 2 - Y1):
            x = int(fx) + side * (2 + i // 2)
            y = Y1 + 1 + i
            a.put(x, y, BLK, "shadow")
            a.put(x + 1, y, WHT if side < 0 else RED, "shadow")
    if pos == 0:                                    # the MALLET at rest, lying across the drum's top
        stick = [(int(fx) - 8 + i, Y0 - 2) for i in range(14)]
        knob = (int(fx) + 8, Y0 - 3)
    elif pos == 1:                                  # RAISED: up past the drum's far end
        stick = [(X1 + 3 + i // 3, int(ecy) - i) for i in range(13)]
        knob = (X1 + 3 + 4, int(ecy) - 14)
    else:                                           # STRIKING the near head
        stick = [(X0 - 12 + i, Y0 - 8 + i // 2) for i in range(10)]
        knob = (X0 - 4, Y0 - 3)
    for (x, y) in stick:
        a.put(x, y, BLK, "shadow")
        a.put(x, y + 1, WHT, "shadow")
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                a.put(knob[0] + dx, knob[1] + dy, BLK if dx * dx + dy * dy > 2 else WHT, "shadow")
    if pos == 2:                                    # BEAT marks off the struck head
        for (dx, dy) in ((-8, 2), (-8, 6), (-7, 10)):
            for i in range(3):
                a.put(X0 + dx + i, int(ecy) + dy - 4, WHT, "shadow")
    if pos == 3:                                    # TA-DA: a cymbal over it, and stars
        for x in range(int(fx) - 9, int(fx) + 10):
            for y in range(Y0 - 5, Y0 - 2):
                if y == Y0 - 5 and abs(x - fx) > 4:
                    continue
                a.put(x, y, BLK if y == Y0 - 3 or abs(x - fx) > 8 else (WHT if x < fx else CYN), "shadow")
        for x in (int(fx),):
            for y in range(Y0 - 2, Y0):
                a.put(x, y, BLK, "shadow")
        for (sx, sy) in ((-17, -6), (16, -10), (19, 0), (-19, 3), (2, -14)):
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                a.put(int(fx) + sx + dx, int(fy) + sy + dy, WHT, "shadow")
    return a.done(tops)


def _hat(B, p, x0, y0, tops, pos):
    a = B._ClockArt(p, x0, y0)
    BLK, CYN, RED, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    cx, cy, fx, fy = a.cx, a.cy, a.fx, a.fy
    wx0, wx1, wy0, wy1 = a.win
    a.shadow(5, 10, 2.6)
    X0, X1 = wx0 - 4, wx1 + 4                       # the CROWN round the band
    Ytop, Ybot = wy0 - 7, cy - 4                    # the hat stands on its crown... no: on its BRIM, mouth up
    brim = B._ellipse((X0 + X1 + 1) / 2.0, Ybot + 0.0, (X1 - X0) / 2.0 + 6, 3.2, X0 - 8, X1 + 8, Ybot - 4, Ybot + 4)
    a.blob(brim, lambda x, y: WHT if x < X0 - 2 else (RED if x < X1 + 2 or (x + y) & 1 else BLK))
    crown = {(x, y) for x in range(X0, X1 + 1) for y in range(Ytop, Ybot)}

    def cink(x, y):
        if wy0 - 1 <= y <= wy1 + 1:
            return WHT                              # the BAND: the digits' field
        if x <= X0 + 2:
            return WHT                              # the light down its left
        if x >= X1 - 2:
            return RED if (x + y) & 1 else BLK
        return RED
    a.blob(crown, cink)
    mouth = B._ellipse((X0 + X1 + 1) / 2.0, Ytop + 0.0, (X1 - X0) / 2.0 + 0.5, 2.6, X0, X1 + 1, Ytop - 3, Ytop + 3)
    for (x, y) in mouth:
        a.put(x, y, BLK if y >= Ytop - 1 else (RED if (x + y) & 1 else BLK))
    mx = (X0 + X1 + 1) // 2
    ears = {1: 3, 2: 9, 3: 9}.get(pos, 0)          # the RABBIT's ears (paint) out of the mouth
    for side in (-1, 1):
        ex = mx + side * 3
        for i in range(ears):
            x = ex + (side if i > ears - 3 else 0)
            y = Ytop - 2 - i
            a.put(x - 1, y, BLK, "shadow")
            a.put(x, y, WHT, "shadow")
            a.put(x + 1, y, (RED if 1 < i < ears - 1 else WHT), "shadow")
            a.put(x + 2, y, BLK, "shadow")
    if pos == 3:                                    # the WAND across the brim and its sparkle
        for i in range(12):
            a.put(X1 + 2 + i, Ybot - 6 - i // 2, BLK if i < 9 else WHT, "shadow")
            a.put(X1 + 2 + i, Ybot - 5 - i // 2, WHT if i < 9 else BLK, "shadow")
        sx, sy = X1 + 15, Ybot - 13
        for d in range(-3, 4):
            a.put(sx + d, sy, WHT, "shadow")
            a.put(sx, sy + d, WHT, "shadow")
    return a.done(tops)


DRAW = {}
for _k in range(4):
    DRAW["drum%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _drum(B, p, x0, y0, tops, q))(_k)
    DRAW["hat%d" % _k] = (lambda q: lambda B, p, x0, y0, tops: _hat(B, p, x0, y0, tops, q))(_k)
