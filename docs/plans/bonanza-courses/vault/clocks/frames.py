# TREASURE VAULT's clock CONCEPTS (the owner's own course, the HIDDEN one behind CLOCKWORK KEEP's treasury; the
# brief is the course guide's G23, ../../castle/clocks/frames.py the precedent, ../../clockkit.py the kit that
# compiles and draws them).  The course has ONE clock, at (10, 14) on the vault floor, so a concept is one frame.
#
# Palette 0 with `ground 15`: the tool's inks BY INDEX are, on the CGA, BLK = WHITE (the ground: colour 0 is the
# background register's, and this course sets it to bright white), CYN = GREEN, MAG = RED, WHT = YELLOW (the GOLD);
# on the Hercules BLK is black, green and red are one grey checker and yellow is white.  So the "black" edges are
# white lines on the CGA, and the digits' default ink (BLK) is WHITE there and black on the Hercules.  The digits
# therefore sit on RED or GREEN (white on colour, black on grey); never on gold, where white on yellow is lost.
#
#   chest   A TREASURE CHEST, lid thrown open: the digits on the lid's RED VELVET lining, a gold rim round it, the
#           mouth heaped with gold coins (an emerald and a ruby among them) that spill on to the floor; a red-
#           lacquered box with gold straps and a gold lock plate.  INSTALLED: tools/bbcourse.py's `chest`
#           (`_clock_chest`, SPEC.md 142.18.5.2) - named here, drawn there.
#   crown   A CROWN on a cushion on a gold post: the digits on the red velvet CAP inside the crown, gold arches and
#           points round it, a gem band below, an orb and cross on top.  Scratch: DRAW below.
#   sack    A MONEY SACK, green burlap tied with a gold cord, the digits on its belly, coins spilled at its foot.
#           Scratch: DRAW below.
import math

CONCEPTS = {
    "chest": [("chest", "")],
    "crown": [("crown", "")],
    "sack": [("sack", "")],
}
BASE = "chest"


def _coin(a, B, x, y, part="geo"):
    """a coin lying on the floor, 5 x 3: gold, its rim the ground ink"""
    a.pattern((".KKK.", "KWWWK", ".KKK."), x - 2, y - 1)
    if part != "geo":
        for dx in range(-2, 3):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) in a.layer:
                    a.layer[(x + dx, y + dy)] = part


def _clock_crown(B, p, x0, y0, tops):
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    a = B._ClockArt(p, x0, y0)
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    hw = 4 * n + 6.0                                # the crown's half width
    band0, band1 = wy1 + 2, wy1 + 6                 # the gem band, under the cap
    B._clock_top_shadow(a, 3, 10.0, 3.4)
    for (x, y) in B._ellipse(cx - 0.5, cy - 1.5, 6.0, 2.4, cx - 7, cx + 7, cy - 5, cy + 2):   # the post's foot
        a.put(x, y, BLK if y >= cy or x in (cx - 6, cx + 5) else (WHT if x < cx - 2 else MAG))
    cush = B._ellipse(kx, band1 + 5.5, hw + 3, 4.2, int(kx - hw) - 4, int(kx + hw) + 4, band1 + 1, band1 + 10)
    a.column(cx - 2, band1 + 9, cy - 3, WHT, MAG)
    a.blob(cush, lambda x, y: WHT if y == band1 + 3 and (x & 1) else (CYN if x + 0.5 < kx + 4 else
                                                                      (CYN if (x + y) & 1 else BLK)))
    for s in (-1, 1):                               # the cushion's tassels
        tx = int(kx + s * (hw + 3))
        a.pattern(("K", "W", "W", "K"), tx, band1 + 5)
    cap = {(x, y) for (x, y) in B._ellipse(kx, wy1 + 1, hw - 1, wy1 - wy0 + 6, int(kx - hw), int(kx + hw),
                                             wy0 - 8, band0)}
    a.blob(cap, lambda x, y: MAG)                   # the red velvet cap
    for s in (-1, 1):                               # the gold arches over the cap, from the band to the top
        for k in range(22):
            t = k / 21.0
            ax = kx + s * (hw - 1) * math.cos(0.5 * math.pi * t) * 0.92
            ay = band0 - (band0 - (wy0 - 7)) * math.sin(0.5 * math.pi * t)
            if not (wx0 - 1 <= ax <= wx1 + 1 and wy0 - 1 <= ay <= wy1 + 1):
                a.put(int(ax), int(ay), WHT)
                a.put(int(ax) + s, int(ay), BLK)
    a.pattern(("..K..", ".KWK.", "KWWWK", ".KWK.", "KWWWK", "KWWWK", ".KKK."), fx - 3, wy0 - 14)  # orb and cross
    band = {(x, y) for y in range(band0, band1 + 1) for x in range(int(kx - hw) - 1, int(kx + hw) + 2)}

    def gem(x, y):
        u = int(x - kx + 100) % 6
        if y == band0 + 2 and u in (2, 3):
            return MAG if (x // 6) & 1 else CYN
        return WHT
    a.blob(band, gem)
    for k in range(-2, 3):                          # the points: five, a gold fleur on each
        px = int(kx + k * (hw / 2.2))
        if abs(k) == 2 or k == 0:
            a.pattern((".K.", "KWK", "KWK"), px - 1, band0 - 3)
    return a.done(tops)


def _clock_sack(B, p, x0, y0, tops):
    BLK, CYN, MAG, WHT = B.BLK, B.CYN, B.MAG, B.WHT
    a = B._ClockArt(p, x0, y0)
    cx, cy, fx, fy, n = a.cx, a.cy, a.fx, a.fy, a.n
    wx0, wx1, wy0, wy1 = a.win
    kx = fx - 0.5
    B._clock_top_shadow(a, 4, 12.0, 3.8)
    rb = 4 * n + 8.0                                # the belly's half width
    by = fy + 4.0                                   # its middle
    bot = cy - 1

    def half(y):
        if y >= by:
            t = (y - by) / float(bot - by)
            return rb * math.sqrt(max(0.0, 1.0 - t ** 4))
        t = (by - y) / float(by - (wy0 - 7))
        return 2.5 + (rb - 2.5) * math.cos(0.5 * math.pi * min(1.0, t)) ** 0.8
    body = {(x, y) for y in range(wy0 - 7, bot + 1)
            for x in range(int(math.floor(kx - half(y) + 0.5)), int(math.floor(kx + half(y) + 0.5)))}

    def sink(x, y):
        if wx0 - 1 <= x <= wx1 + 1 and wy0 - 1 <= y <= wy1 + 1:
            return CYN
        if x + 0.5 > kx + half(y) - 3.5:
            return CYN if (x + y) & 1 else BLK      # the shaded side
        if x + 0.5 < kx - half(y) + 2.5 and y > wy0:
            return WHT if (x + y) & 1 else CYN      # the lit side
        if (x - y) % 7 == 0 and y > wy1 + 2:
            return BLK                              # the burlap's folds
        return CYN
    a.blob(body, sink)
    neck = wy0 - 8
    a.pattern(("KKKKKKKKK", "KWWWWWWWK", "KKKKKKKKK"), fx - 5, neck)                # the gold cord
    a.pattern(("..K...K..", ".KCK.KCK.", "KCCCKCCCK", "KCKCKCKCK", ".K.K.K.K."), fx - 5, neck - 5)   # the tuft
    a.pattern(("KW", "KW", ".KW", "..KW"), fx + 3, neck + 3)                          # the cord's ends
    for (dx, dy) in ((-17, -1), (15, 1), (-12, 3), (19, -2)):                         # the spilled coins
        _coin(a, B, cx + dx, cy + dy, "shadow")
    return a.done(tops)


DRAW = {"crown": _clock_crown, "sack": _clock_sack}
