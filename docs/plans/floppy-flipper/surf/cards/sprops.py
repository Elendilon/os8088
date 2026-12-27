#!/usr/bin/env python3
"""EIGHT WAYS on the small cards: all that changes. scards.py runs this; CARDS.md has the table of it.

    a BOX    stands in one place; a pose is the plate with the thing in it, kept whole: whole bytes across, whole scroll rows
    LOOSE    may be anywhere; a picture with holes, 32 pixels wide at most a piece (apps/flipper/ffloose.inc FFLO_MAXW), standing on a whole byte

A box's pose is the whole table painted again with that thing in that pose, so whatever lies over it does so in every one of them, and a pose can
leave nothing of another."""
import scards as C
from spen import *  # noqa: F401,F403
from scards import CIRC, E, FIN, SEA, arm  # noqa: F401

OC, OH = 2, "chk"                                          # his skin: on a CGA, on a Hercules


# ===================================================================== his face, in two boxes: any eyes go with any mouth
EX, RX, RY, EY = 24.3, 17.4, 15.4, -3.0
EYES = dict(  # where he looks (true units), how far his lids are down, how they lean, how big his eyes' dark is
    calm=(-1, 2, .40, .05, 1), left=(-7.5, 1, .30, .05, 1), right=(7.5, 1, .30, .05, 1), up=(0, -5.5, .10, -.06, 1), upleft=(-7, -5, .14, 0, 1), upright=(7, -5, .14, 0, 1),
    downleft=(-6, 6, .34, .08, 1), downright=(6, 6, .34, .08, 1), shut=(0, 0, 1.02, 0, 1), wide=(0, -1, -.1, 0, .56), cross=(5, 3, .30, .34, 1), sour=(0, -4.5, .24, -.34, 1),
    glad=None, none=None)


def eye(P, g, q="calm"):
    """One of them, g -1 the left, 1 the right: so he can wink."""
    P.at(160, 262)
    if q == "none":
        return
    for g in (g,):
        x = g * EX
        e = ell(x, EY, RX, RY)
        if q == "glad":                                    # shut with joy: an arch
            P.put(strand([(x - 13, 4), (x - 8, -6), (x, -9.4), (x + 8, -6), (x + 13, 4)], 2.0, 2.0), 0, 0)
            P.put(strand([(x - 13, 6.6), (x - 8, -2.6), (x, -5.8), (x + 8, -2.6), (x + 13, 6.6)], 0.9, 0.9), 3, 1)
            continue
        gx, gy, lid, slant, small = EYES[q]
        P.put(e, 3, 1, 2.0, name="eye")
        P.put(ell(x + gx, EY + gy, 11.0 * small), 0, 0, clip="eye")
        if small > 0.8:
            P.put(ell(x + gx, EY + gy, 9.2 * small), 1, 0.5, clip="eye")
            P.put(ell(x + gx, EY + gy, 7.0, 4.4), 0, 0, clip="eye")
        P.put(ell(x + gx - 3.6 * small, EY + gy - 4.4 * small, 3.0 * small, 2.8 * small), 3, 1, clip="eye")
        if lid > 0:
            ly = lambda X, lid=lid, x=x, g=g: EY - RY + 2 * RY * lid - slant * (X - x) * g                                      # noqa: E731
            P.put(e.grow(0.5).where(lambda X, Y: Y < ly(X) + 2.0), 0, 0)
            P.put(e.grow(0.2).where(lambda X, Y: Y < ly(X)), OC, 0.75)
            if q == "shut":
                P.put(strand([(x - 14, 1), (x - 7, 6.5), (x + 7, 6.5), (x + 14, 1)], 1.4, 1.4), 0, 0)


def mouth(P, q="wry"):
    P.at(160, 262)
    m = 24.6
    if q == "wry":
        P.put(strand([(-13, m + 2), (-5, m + 4.0), (5, m + 2.4), (12.6, m - 2.0)], 1.3, 1.3), 0, 0)
        P.put(cap([(11.4, m - 4.2), (14.8, m - 0.6)], 1.1), 0, 0)
    elif q == "smile":
        P.put(strand([(-15, m - 2.6), (-7, m + 3.2), (0, m + 4.6), (7, m + 3.2), (15, m - 2.6)], 1.4, 1.4), 0, 0)
    elif q == "grin":
        sh = blob((-17.4, m - 5), (-10, m - 4), (0, m - 3.4), (10, m - 4), (17.4, m - 5), (13, m + 3.6), (6, m + 6.4), (-6, m + 6.4), (-13, m + 3.6))
        P.put(sh, 0, 0, 1.6, name="mo")
        P.put(sh.where(lambda X, Y: Y < m + 1.2 - 0.008 * X * X), 3, 1, clip="mo")
        P.put(ell(1, m + 7.4, 8, 4.4), 2 if P.cga else 1, 0.5, clip="mo")
    elif q == "o":
        P.put(ell(0, m + 1.0, 6.0, 5.6), 0, 0, 1.4, lc=3, lh=1)
    elif q == "grit":
        sh = blob((-15, m - 3.6), (0, m - 4.2), (15, m - 3.6), (15, m + 4.6), (0, m + 5.2), (-15, m + 4.6))
        P.put(sh, 3, 1, 1.8, name="mo")
        P.put(sh.where(lambda X, Y: (np.abs(Y - m - 0.6) < 0.7) | (np.mod(X + 2.5, 5) < 1.0)), 0, 0, clip="mo")


# ===================================================================== the eight fins
KEYS = ["left", "right", "left2", "right2", "left3", "right3", "left4", "right4"]
WHOSE = dict(left="yellow", right="yellow", left2="blue", right2="orange", left3="redwhite", right3="duck", left4="green", right4="paddle")


def ang(key, k):
    """Where a fin points, in degrees: 0 at rest, 1 and 2 on its way up, -1 and -2 down (the bottom pair has only down: 1 and 2)."""
    _, side, _, _, rest, up, down = FIN[key]
    s = 1 if side == "left" else -1
    return rest - s * up * k / 2 if k > 0 and up else rest + s * down * abs(k) / 2


def fin(P, key, k=0):
    """A fin in its place. k None: it is not won yet, and the arm has nothing to hold."""
    _, side, piv, ln, *_ = FIN[key]
    s = 1 if side == "left" else -1
    if k is None:                                          # the end of his arm, curled up on nothing
        t = [(a * s, b) for a, b in ((-1, 0), (9, 3), (19, 0), (24, -8), (20, -15.6), (12, -14), (11, -8))]
        if key in ("left3", "right3"):
            t = [(a * s, b) for a, b in ((-1, -2), (8, 2), (14, 10), (13, 19), (5, 22), (1, 16), (5, 12))]
        arm(P, None, pts=[(piv[0] + a, piv[1] + b / A) for a, b in t], r=(6.2, 2.6), under=-s)
        P.at(*piv)
        P.put(taper(t[0], t[1], 5.2, 5.2), OC, OH)         # (no line where it goes on)
        return
    P.at(piv[0], piv[1], ln / 50.0 if ln < 45 else 1.0, ang(key, k) - (0 if s > 0 else 180), s < 0)
    blade(P, WHOSE[key])
    # his hand, which stays as it is: a turn of the arm round the pocket
    P.at(*piv)
    for x, r in ((1.0, 6.0), (6.4, 5.4)):
        P.put(ell(x * s, 0, 3.6, r + 2.2, 0), OC, OH, 1.3)
        P.put(ell(x * s - 0.4, r - 0.6, 1.5), 3, 1)
        P.put(ell(x * s - 0.4, 1.4, 1.2), 3, 1)


def blade(P, look, L=49.5, foot=False):
    """A fin from its pocket, at the origin, to a scalloped tip."""
    if look == "paddle":
        P.put(cap([(-3, 0), (26, 0)], 2.4), 3, 1, 1.5)
        P.put(blob((18, -2), (25, -6.4), (36, -8), (47, -7), (51, -3), (51, 3), (47, 7), (36, 8), (25, 6.4), (18, 2)), 3, 1, 1.6, name="fin")
        P.put(box(38, -14, 45, 14), 2, 0, clip="fin")
        P.put(cap([(20, 0), (35, 0)], 0.8), 0, 0, clip="fin")
        return
    top = [(0, -4.6), (4, -5.8), (12, -5.2), (20, -4.8), (30, -5.6), (40, -7.0), (L - 1, -8.2)]
    end = [(L + 1.6, -7.8), (L - 1.8, -4.0), (L + 1.6, 0), (L - 1.8, 4.0), (L + 1.6, 7.8)]
    sh = poly(curve(top, 4, False) + end + curve([(a, -b) for a, b in top[::-1]], 4, False))
    c, h, rib, hrib = dict(yellow=(3, 1, 2, 0), blue=(1, "row", 0, 0), orange=(2, 1, 3, 0), redwhite=(3, 1, None, None), duck=(3, 1, None, None), green=(("chk", 1, 3), 0.75, 0, 0))[look]
    P.put(sh, c, h, 1.6, name="fin")
    if look == "redwhite":
        for x in (17, 29, 41):
            P.put(box(x, -18, x + 6, 18), 2, 0, clip="fin")
    elif look == "duck":
        P.put(box(L - 6, -18, L + 4, 18), 1, "chk", clip="fin")
        P.put(ell(27, -1.4, 4.0) | blob((26, 2), (28, 5), (36, 5), (41, 0), (35, 1)), 2, 0, clip="fin")                      # a duck
        P.put(poly([(24.6, -3), (24.6, 1), (19.4, -0.4)]), 0, 0)
        P.put(ell(26.4, -2.2, 0.9), 0 if P.cga else 1, 1)
    else:
        for m in (-0.42, 0.42):
            P.put(cap([(18, 5.0 * m), (30, 6 * m), (L - 5, 8.0 * m)], 0.8), rib, hrib, clip="fin")
    P.put(box(-6, -9, 13, 9), 2 if look == "yellow" else c, 0.5 if look == "yellow" else h, clip="fin")
    P.put(cap([(14.4, -9), (14.4, 9)], 0.8), 0, 0, clip="fin")
    if foot:
        P.put(ell(-0.4, 0, 4.2, 4.0), 3, 1, 1.0)


# ===================================================================== the pelican
def pelican_body(P):
    """He stands on his post, in the plate; only his head changes."""
    P.at(34, 197)
    for x in (-5, 6):
        P.put(cap([(x, -8), (x + 0.6, -2)], 1.4), 2, 0, 1.0)
        P.put(blob((x - 1.6, -4), (x + 2.4, -4), (x + 7.6, 1.8), (x + 3, 2.4), (x - 5, 2.6)), 2, 0, 1.0, lh=1)
    bird = blob((-14, -18), (-26, -8), (-32, -1), (-27, 1), (-17, -1), (-9, -6)) | blob((-19, -9), (-23, -22), (-15, -35), (-1, -41), (12, -36), (17, -22), (13, -9), (3, -4), (-9, -4))
    P.put(bird, 3, 1, 1.7, name="bird")
    w = blob((-31, -3), (-26, -20), (-14, -33), (0, -34), (6, -25), (2, -13), (-10, -6), (-22, -3))
    P.put(w, 3, 1, 1.2, lc=1, lh=0, name="wing", clip="bird")
    P.put(w.where(lambda X, Y: -0.80 * (X - 3) + 0.60 * (Y + 31) > 21), 0, 0, clip="wing")
    for d in (9, 15):                                      # two rows of feathers
        P.put(w.where(lambda X, Y, d=d: np.abs(-0.80 * (X - 3) + 0.60 * (Y + 31) - d - 2.0 * np.sin((0.6 * X + 0.8 * Y) / 1.5)) < 0.8), 1, 0, clip="wing")


PEL = dict(  # neck, head, bill (its tip), how full his pouch is, how his eye is
    idle=([(7, -32), (14, -41), (12, -50), (10, -57), (14, -63)], (17, -65), (60, -36), 0.0, "half"), look=([(7, -32), (14, -41), (12, -50), (10, -57), (14, -63)], (17, -65), (60, -36), 0.0, "ball"),
    puff1=([(1, -32), (8, -42), (4, -50), (0, -56), (3, -62)], (6, -65), (60, -48), 0.25, "ball"), puff2=([(1, -32), (8, -42), (4, -50), (0, -56), (3, -62)], (6, -65), (61, -50), 0.6, "ball"),
    puff3=([(1, -32), (7, -42), (2, -50), (-2, -56), (1, -62)], (4, -65), (61, -52), 1.0, "wide"), throw=([(10, -31), (20, -38), (22, -45), (22, -51), (24, -56)], (27, -58), (62, -77), 0.35, "wide"),
    flinch=([(-1, -33), (3, -40), (0, -45), (-2, -49), (0, -53)], (4, -57), (54, -43), 0.8, "wide"), fed=([(7, -32), (14, -41), (12, -50), (10, -57), (14, -63)], (17, -65), (60, -40), 0.3, "glad"))


def pelican(P, q="idle"):
    neck, hd, tip, full, eye = PEL[q]
    P.at(34, 197)
    P.put(strand(neck, 8.4, 5.6) | ell(hd[0], hd[1], 9.0, 8.4), 3, 1, 1.7, name="neck")
    P.put(strand(neck[:2], 7.6, 7.2), 3, 1)                # no line where it leaves his body
    for k in range(1 if q != "flinch" else 3):             # a crest; on end, when he is struck
        P.put(taper((hd[0] - 5, hd[1] - 4), (hd[0] - 15 + 3 * k, hd[1] - 5 - 6 * k), 3.4, 0.8), 3, 1, 1.4)
    P.put(ell(hd[0], hd[1], 8.4, 7.8), 3, 1)
    x0, y0, dx, dy = hd[0] + 5, hd[1] + 3, tip[0] - hd[0] - 5, tip[1] - hd[1] - 3
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    at = lambda u, v: (x0 + ux * u * n - uy * v, y0 + uy * u * n + ux * v)                                                    # noqa: E731    along the bill, and under it
    sag = 7 + 21 * full
    if q == "throw":
        sag = 9
    bag = blob(at(0.02, 0), at(0.5, 1), at(0.96, 0), at(0.84, sag * 0.62), at(0.52, sag), at(0.16, sag * 0.82), at(-0.04, sag * 0.35))
    P.put(bag, 2, 0.5, 1.6, name="bag")
    if full > 0.5:
        P.put(ell(*at(0.36, sag * 0.34), 4.6 + 3 * full, 2.0 + 1.4 * full, math.degrees(math.atan2(uy, ux))), 3, 1, clip="bag")
    elif full < 0.3:
        for u in (0.25, 0.48, 0.70):
            P.put(cap([at(u, 2), at(u - 0.04, sag * 0.9)], 0.7), 0, 0, clip="bag")
    bill = blob(at(-0.06, -4.2), at(0.3, -3.8), at(0.75, -2.6), at(1.0, -2.4), at(1.04, 0.6), at(0.98, 3.6), at(0.93, 0.6), at(0.4, 0.8), at(-0.04, 1.2))
    P.put(bill, 3, 1, 1.5, name="bill")
    P.put(ell(*at(0.99, 1.0), 3.0), 2, 0, clip="bill")
    if q == "fed":                                         # and a tail sticks out of it
        u, v = at(0.52, -2.0)
        P.put(poly([(u - 2.4, v + 1), (u - 5, v - 11), (u + 0.6, v - 7.6), (u + 7, v - 9.6), (u + 2.4, v + 2.4)]), 1, 0.5, 1.4)
    ex, ey = hd[0] + 0.6, hd[1] - 2.0
    r = 6.0 if eye == "wide" else 5.4
    if eye == "glad":
        P.put(strand([(ex - 4, ey + 1), (ex, ey - 2.4), (ex + 4, ey + 1)], 1.2, 1.2), 0, 0)
        return
    P.put(ell(ex, ey, r), 3, 1, 1.3, name="ey")
    P.put(ell(ex + (0 if eye == "wide" else 1.8), ey + (0 if eye == "wide" else 0.8), 1.7 if eye == "wide" else 2.7), 0, 0, clip="ey")
    if eye == "half":                                      # and not on your side
        P.put(ell(ex, ey, r).where(lambda X, Y: Y < ey - 1.6 + 0.18 * (X - ex)), 2, 0.5, clip="ey")
        P.put(cap([(ex - r, ey - 2.4), (ex + r, ey - 0.6)], 0.7), 0, 0)
    if q == "puff3":
        P.put(ell(ex - 0.6, ey + 7.6, 4.0, 1.8), 2, "chk")


def pelfin(P, q="on"):
    """The blue one, on his foot."""
    if q == "on":
        P.at(34, 199, 0.62, 128)
        blade(P, "blue", 44, True)


# ===================================================================== the boy
HIP = (250, 158)


def boy(P, q="idle"):
    """He sits on the end of the pier and fishes. His legs are another box."""
    hx, hl = HIP
    P.at(hx, hl)
    lean = {"nod": 1, "hit": 4}.get(q, 0)
    P.put(blob((-9, -6), (-2, -8.4), (9, -8), (10, -2), (-8, -2)), 1, 0.25, 1.4)                                                # shorts
    P.put(blob((-7 + lean, -21), (3 + lean, -22), (9, -13), (9, -4), (-6, -4), (-8.6, -13)), 3, 1, 1.5, name="tee")
    for y in (-18, -11.6):
        P.put(box(-14, y, 16, y + 3.2), 2, 0, clip="tee")
    fx, fy, rot = {"idle": (-5, -31, 0), "nod": (-8, -26, -18), "hit": (1, -30, 10), "cheer": (-1, -32, 4), "fed": (-4, -31, 6)}[q]
    if q in ("cheer", "fed"):
        for g, h in ((-1, (-18, -45)), (1, (16, -46))) if q == "cheer" else ((1, (14, -42)),):
            P.put(strand([(4 * g, -18), (12 * g, -25), h], 3.0, 2.4), 3, 1, 1.4)
            P.put(ell(h[0], h[1], 3.4), 3, 1, 1.2)
        if q == "fed":                                     # a fish by its tail
            P.put(poly([(14, -42), (10, -47), (18, -47)]), 1, 1, 1.0)
            P.put(blob((14, -42), (18, -36), (17, -27), (14, -23), (11, -27), (10, -36)), 1, 1, 1.3)
            P.put(ell(13, -28, 1.1), 0, 0)
    if q != "cheer":
        tip = dict(nod=(-34, -17), hit=(-28, -42)).get(q, (-34, -26))
        rod = [(6, -7), (-14, -13 if q != "hit" else -20), tip]
        P.put(cap(curve(rod, 5, False), 1.0), 2, 1, 1.0)
        fl = -9 if q != "hit" else -20
        P.put(cap([(tip[0], tip[1]), (tip[0], fl)], 0.6), 0, 1, 0 if P.cga else 0.7)
        P.put(ell(tip[0], fl + 2, 3.4, 4.0), 2, 0, 1.2, lh=1)
        P.put(ell(tip[0], fl + 4, 3.4, 2.0), 3, 1)
        P.put(strand([(-5 + lean, -17), (-9, -9), (-14, -12)], 2.9, 2.3), 3, 1, 1.4)
        P.put(ell(-14, -12.4, 2.9), 3, 1, 1.2)
    P.at(hx + fx, hl + fy / A, 1.0, rot)                   # his head
    P.put(ell(8.4, 1.0, 2.8, 3.4), 3, 1, 1.3)
    P.put(blob((-9, -5), (-4, -9), (4, -9), (9, -4), (9, 3), (5.4, 8.4), (0, 10.4), (-5, 9), (-8.6, 5), (-9.4, 0)), 3, 1, 1.5, name="bf")
    P.put(ell(-5.6, 4.6, 2.2, 1.6) | ell(4.4, 4.8, 2.6, 1.8), 2 if P.cga else None, None, clip="bf")
    P.put(blob((-9.4, -4), (-10, -9), (0, -12), (10.4, -8), (10, -2), (6, -6.4), (0, -6), (-6, -7)), 2, 0)
    hat = -1.4
    if q == "hit":
        hat = -4
    if q != "cheer":
        P.put(blob((-8.4, -8 + hat), (-7, -15 + hat), (-2, -18.6 + hat), (4, -18 + hat), (7.6, -14 + hat), (8.6, -8 + hat)), ("chk", 3, 2), 0.75, 1.5, name="hat")
        P.put(box(-12, -10.6 + hat, 12, -7.4 + hat), 0, 0, clip="hat")
        P.put(blob((-17, -5.2 + hat), (-12, -8.6 + hat), (0, -9.6 + hat), (12, -9 + hat), (17, -6.6 + hat), (13, -4.6 + hat), (2, -3.6 + hat), (-11, -3.2 + hat)), ("chk", 3, 2), 1, 1.4)
    if q == "hit":
        for x in (-4.4, 3.6):
            P.put(ell(x, -0.6, 3.3, 3.6), 3, 1, 1.2)
            P.put(ell(x - 0.4, -0.4, 1.0), 0, 0)
        P.put(ell(-1, 6.2, 2.2, 2.4), 0, 0)
    elif q in ("cheer", "fed"):
        for x in (-4.6, 3.6):
            P.put(strand([(x - 2.8, 0), (x, -2.6), (x + 2.8, 0)], 0.9, 0.9, 3), 0, 0)
        P.put(blob((-5, 3), (4, 3), (2, 7.6), (-3, 7.6)), 0, 0)
    elif q == "nod":
        for x in (-4.6, 3.6):
            P.put(strand([(x - 2.6, -0.6), (x, 1.4), (x + 2.6, -0.6)], 0.9, 0.9, 3), 0, 0)
        P.put(ell(-1.6, 6.4, 1.5), 0, 0)
    else:
        for x in (-5.0, 3.2):
            P.put(box(x - 1.0, -1.6, x + 1.0, 2.4), 0, 0)
        P.put(cap([(-4.4, 6.2), (1.6, 5.8)], 0.8), 0, 0)


def legs(P, q="two"):
    """...and swings his feet, with an orange fin on each, or on one."""
    n, k = (2 if q[:3] == "two" else 1), q[-1] == "b"
    for j, (ax, ay) in enumerate(((2.6, 14), (-9, 14)) if not k else ((-1, 15), (-13, 11.6))):
        P.at(*HIP)
        P.put(strand([(-1 - 4 * j, 5), (-2 - 7 * j, 6), (ax, ay)], 3.8, 2.8), 3, 1, 1.4)
        P.at(HIP[0] + ax, HIP[1] + ay / A, 0.30, 140 if not k or j else 128)
        if n > j:
            blade(P, "orange", 40, True)
        else:
            P.put(ell(8, 0, 13, 7), 3, 1, 3.6)
            P.put(cap([(2, -5), (8, 5)], 2.4), 2, 0)
    P.at()


# ===================================================================== the clam
def clam_low(P):
    """What of him never moves: the lower valve, fluted, in the sand."""
    P.at(0, 0)
    foot = [(96, 562), (97, 570), (92, 581), (82, 588), (69, 592), (56, 593), (42, 592), (29, 588), (19, 580), (13.6, 569), (14.6, 561)]
    rim = [(18, 555), (25, 551), (33, 549), (36, 556), (41, 562), (48, 560), (56, 565), (64, 560), (71, 562), (77, 556), (81, 551), (87, 553), (93, 557)]
    sh = poly(curve(U(rim + foot), 5))
    P.put(sh, 3, 1, 1.7, name="low")
    hx, hy = 56, 600 * A
    fl = lambda X, Y: np.cos(np.arctan2(X - hx, hy - Y) * 15.0)                                                               # noqa: E731
    P.put(sh.where(lambda X, Y: fl(X, Y) < -0.55), 1, 0, clip="low")
    P.put(sh.where(lambda X, Y: (Y > 584 * A) & (fl(X, Y) >= -0.55)), ("chk", 1, 3), "chk", clip="low")


def clam(P, q="fin"):
    P.at(0, 0)
    hx = 56
    if q in ("shut", "half"):
        dy = 0 if q == "shut" else -9
        rim = [(13, 561), (19, 556), (27, 562), (36, 554), (45, 562), (56, 554), (67, 562), (76, 554), (85, 562), (92, 557), (97, 562)]
        up = [(94, 550), (85, 541), (73, 536), (56, 533), (39, 536), (26, 541), (17, 551)]
        if dy:
            P.put(poly(U([(20, 548), (92, 548), (88, 562), (24, 562)])), 0, 0)
        sh = poly(curve(U([(a, b + dy) for a, b in rim + up]), 5))
        P.put(sh, 3, 1, 1.7, name="up")
        P.put(sh.where(lambda X, Y: np.cos(np.arctan2(X - hx, Y - (505 + dy) * A) * 15) < -0.55), 1, 0, clip="up")
    else:                                                  # the other valve, up behind: a fan, its lining, the dark of his throat
        top = []
        for k in range(29):
            a = math.pi * k / 28
            rr = 1 + 0.055 * cos(a * 14)
            top.append((hx - 38.0 * rr * cos(a), 562 - 36 * rr * sin(a) ** 0.85))
        P.put(poly(U(top + [(88, 566), (24, 566)])), 3, 1, 1.7, name="fan")
        P.put(poly(U([(hx + (a - hx) * 0.86, 566 + (b - 566) * 0.86) for a, b in top] + [(90, 568), (22, 568)])), ("chk", 2, 3), 0.5, clip="fan")
        P.put(ell(hx, 566 * A, 27, 16), 0, 0, clip="fan")
        if q == "fin":
            P.at(58, 566, 0.80, -72)
            blade(P, "green", 47)
        elif q == "pearl":
            P.at(56, 555)
            P.put(ell(0, 0, 9.4), 3, 1, 1.6)
            P.put(ell(2.6, 3.6, 5.0, 3.0), 1, 0.5)
            P.put(ell(-3.4, -3.6, 2.4), 3, 1)
    clam_low(P)


# ===================================================================== the moray, and what is in the wreck
def cave(P):
    P.at(306, 542)
    P.put(blob((-13, -6), (-6, -15), (6, -16), (20, -14), (20, 14), (4, 13), (-8, 10), (-14, 3)), 0, 0, 1.6, lc=1, lh=1)


def moray(P, q="out"):
    """All teeth, no feet: the paddle is a matter of principle."""
    x, l, _ = CIRC[("moray", None)]
    if q == "in":                                          # two eyes in the dark
        for ex in (4, 14):
            P.at(x + ex, l + 1)
            P.put(ell(0, 0, 3.6, 4.0), 3, 1)
            P.put(ell(-0.6, 0.4, 1.2, 2.4), 0, 0)
        return
    hit = q == "hit"
    P.at(x - 2, l)
    P.put(strand([(26, 12), (17, 8), (9, 4), (2, 1)], 12, 11), 1, 0.5, 1.7, name="ne")
    op = 7 if hit else 3
    low = blob((9, 5), (-2, 6 + op * 0.4), (-13, 6 + op), (-18, 5 + op), (-18, 8 + op), (-10, 12 + op), (2, 12 + op * 0.7), (10, 11))
    top = blob((14, -9), (5, -13), (-5, -11), (-13, -6), (-20, -3), (-22, 0.6), (-18, 3), (-6, 3), (6, 4), (14, 6))
    P.put(low | poly([(12, 0), (-17, 1), (-16, 6 + op), (4, 10 + op * 0.5)]), 0, 0, 1.6)
    P.put(low.where(lambda X, Y: Y > 5.6 + op * np.clip((8 - X) / 26, 0, 1)), 1, 0.5, 1.2)
    if q == "out":                                         # across his mouth
        P.at(x - 3, l + 4.0, 0.80, 157)
        blade(P, "paddle")
        P.at(x - 2, l)
    P.put(top, 1, 0.5, 1.7, name="to")
    for a, b in ((10, -8), (4, -2), (18, 6), (12, 10), (22, 14)):          # spots
        P.put(ell(a, b, 1.6), 0, 0)
    for k in range(5):
        tx = -19 + 4.6 * k
        P.put(poly([(tx - 1.7, 2.0), (tx + 1.7, 2.0), (tx + 0.1, 6.6)]), 3, 1)
        if hit or q == "bare":
            P.put(poly([(tx - 0.4, 6 + op), (tx + 3.0, 6 + op), (tx + 1.3, 2.4 + op)]), 3, 1)
    e = ell(-5, -6.4, 5.0, 4.8)
    P.put(e, 3, 1, 1.4, name="ee")
    P.put(ell(-5.8 if not hit else -5, -6, 1.7 if not hit else 1.2, 3.0 if not hit else 1.2), 0, 0, clip="ee")
    if not hit:
        P.put(e.where(lambda X, Y: Y < -7.6 - 0.34 * (X + 5)), 2 if P.cga else 0, 0, clip="ee")
    if hit:
        for j in range(3):
            P.put(cap([(-13 + 7 * j, -17), (-16 + 9 * j, -22)], 1.0), 3, 1)


GOLD = ("..W....W.", ".WWW..W..", "..W.WWW..", "WWWWWWWWW", ".WWWWWWW.")


def boatfin(P, q="fin"):
    """The duck, in the hole in the wreck; and when it is won, what was behind it."""
    if q == "fin":
        P.at(262, 591, 0.62, -108)
        blade(P, "duck", 46)
    elif q in ("gold", "glint"):
        P.at(265, 589)
        for x, y in ((-9, 3), (-3, 5), (3, 4), (8, 2), (-5, 0), (1, 0), (-1, -4)):
            P.put(ell(x, y, 2.6, 2.0), 3 if (x + y) % 2 or q == "glint" else 2, 1 if (x + y) % 2 or q == "glint" else 0.5, 0.8)
        if q == "glint":
            P.put(cap([(1, -10), (1, 0)], 0.8) | cap([(-5, -5), (7, -5)], 0.8), 3, 1)


# ===================================================================== lamps
FINBITS = E.FINBITS
PADBITS = E.PADBITS


def finlamp(P, k, q="off"):
    x, on = C.RACKX[k], q == "on"
    P.at(x + 0.5, 489.6)
    P.put(ell(0, 0, 5.4), 3 if on else 0, 1 if on else 0, 0)
    P.bits(x - 3, 485, PADBITS if k == 5 else FINBITS, {"#": 0 if on else 1}, {"#": 0 if on else 1})


BUBX = [117 + 12 * k for k in range(8)]
BUBY = [542, 544, 543, 541, 540, 541, 543, 543]


def bubble(P, k, q="off"):
    """A breath: eight of them, and the last two are red."""
    P.at(BUBX[k] + 0.5, BUBY[k])
    s = ell(0, 0, 5.6)
    if q == "on":
        P.put(s, 2 if k < 2 else 1, 1, name="bub")
        P.put(ell(-1.8, -2.0, 1.5), 3, 0 if k >= 2 else 0)
    else:
        P.put(s - ell(0, 0, 4.4), 1, "chk")


GULLX = 249


def gulllamp(P, k, q="off"):
    """Which gulls are lit: on her flank, beside the sign."""
    y, on = (24, 35.5, 47)[k], q == "on"
    P.at(GULLX + 0.5, y)
    P.put(box(-6, -5, 6, 5, 2), 2 if on else 3, 0 if on else 1, 1.0)
    P.put(strand([(-4.4, 1), (-2.2, -2.2), (0, 1), (2.2, -2.2), (4.4, 1)], 0.9, 0.9, 3), 3 if on else 0, 1 if on else 0)


def push(P, q="off"):
    """The push is ready: on the set's loudspeaker."""
    on = q == "on"
    P.at()
    P.put(box(151, 496.2 * A, 171, 503.4 * A, 2), 3 if on else 0, 1 if on else 0, 0)
    P.text(161, 497, "PUSH", 0 if on else 1, 0 if on else 1, centre=True)


# ===================================================================== what the water does
def peek(P, q="none"):
    """Bent double over the edge of his board: a small face the wrong way up, let down a step a picture. a, b: how far; l, r: down, and which way he looks."""
    if q == "none":
        return
    up = dict(a=-20, b=-10).get(q, 0)
    g = dict(l=-1, r=1).get(q, 0)
    P.at(160, 324 + up / A)
    P.put(blob((-13.4, -12), (13.4, -12), (13.8, 10), (13.4, 22), (10, 31), (0, 35), (-10, 31), (-13.4, 22), (-13.8, 10)).where(lambda X, Y: Y > -up), OC, OH, 1.4, name="pk")
    P.put(strand([(-5, 8.4), (0, 6.2), (5, 8.4)], 1.0, 1.0, 3), 0, 0, clip="pk")
    for s in (-1, 1):
        P.put(ell(6.6 * s, 19, 6.0, 7.0), 3, 1, 1.4, clip="pk", name="pe")
        P.put(ell(6.6 * s + 2.0 * g, 17.6, 3.0, 3.4), 0, 0, clip="pe")
        P.put(ell(6.6 * s + 2.0 * g - 1, 16.4, 1.0), 3, 1, clip="pe")


def splat(P, q="none"):
    """What a gull let go of. land, sit, run."""
    if q == "none":
        return
    P.at(160, 220)
    b = dict(land=[ell(0, 0, 9, 4.5)] + [ell(a * 13, -5 - 4 * (1 - a * a), 1.9) for a in (-1, -0.45, 0.3, 0.9)], sit=[ell(0, 0, 9.5, 5), ell(-7, 3, 4, 3), ell(7, 2, 4.4, 3)],
             run=[ell(0, 0, 8.6, 4.6), cap([(-6, 2), (-6.6, 13)], 2.2), cap([(1, 2), (1.4, 21)], 2.6), cap([(7, 2), (7.4, 9)], 2.0), ell(1.5, 21.6, 3.2)])[q]
    P.put(join(*b), 3, 1, 1.4)


# ===================================================================== the records
PROPS = []

# WHAT GOES FIRST when there is less room, a picture at a time: (prop or loose thing, its pose; None the whole of it, which then stands as the plate has it).
# What says "I did a thing" - who is struck, whose fin is gone, that he looks at the ball - goes last.
DROP = [("sun", None), ("clam", "half"), ("swell", "in1"), ("fin_left4", "down1"), ("fin_right4", "down1"), ("fin_left3", "up1"), ("fin_right3", "up1"), ("pelican", "puff2"), ("boatfin", "glint"),
        ("splat", "land"), ("peek", "b"), ("eyes", "downleft"), ("eyes", "downright"), ("fin_left2", "up1"), ("fin_right2", "up1"), ("eye", "e1"), ("eyes", "sour"), ("shoal", "l1"), ("shoal", "r1"), ("boy", "fed"),
        ("thief", "thief1"), ("pelican", "fed"), ("crab", None), ("legs", "twob"), ("legs", "oneb"), ("surf_l", "b"), ("surf_r", "b"), ("eyes", "cross"), ("bulbs_top", None), ("bulbs_foot", None),
        ("spray", "s1"), ("jet", "j1"), ("bottle", "b1"), ("crest", None), ("mouth", "grit"), ("eyes", "upleft"), ("eyes", "upright"), ("swell", "in2"), ("fin_left", "up1"), ("fin_right", "up1"), ("fin_left", "down1"),
        ("fin_right", "down1"), ("pelican", "puff1"), ("moray", "in"), ("splat", "run"), ("clam", "pearl"), ("swell", None), ("eye", None), ("splat", None), ("drop", None), ("cone", None), ("boy", "nod"), ("peek", "a"),
        ("diver", "l1x"), ("diver", "r1x"), ("diver", "l1"), ("diver", "r1"), ("mouth", "o"), ("eyes", "shut"), ("jet", None), ("surf_m", None), ("thief", "thief2"), ("gull", "g1"), ("legs", None), ("shoal", None),
        ("peek", None), ("eyes", "wide"), ("pelican", "puff3"), ("spray", None), ("surf_l", None), ("surf_r", None), ("boy", "cheer"), ("bottle", None), ("thief", None), ("clam", "bare"), ("boatfin", None), ("mouth", None),
        ("pelican", "throw"), ("eyes", None), ("clam", None), ("diver", None), ("moray", None), ("boy", None), ("pelican", None), ("gull", None), ("breath", None), ("push", None)]


def add(pid, fn, poses, driver, often, cls="FAST", play=None, note="", drop="", layer=True, herc33=None):
    """fn(P, pose); poses: the first is the plate's. layer: standing() puts it in the plate."""
    PROPS.append(dict(id=pid, kind="box", fn=fn, poses=list(poses), driver=driver, often=often, cls=cls, play=play or {}, note=note, drop=drop, layer=layer, herc33=herc33))


def finposes(key):
    if key in ("left", "right"):
        return dict(rest=0, up1=1, up2=2, down1=-1, down2=-2)
    if key in ("left4", "right4"):
        return dict(bare=None, rest=0, down1=-1, down2=-2)
    return dict(bare=None, rest=0, up1=1, up2=2)


def records():
    for key in KEYS:
        fp = finposes(key)
        add("fin_" + key, lambda P, q, key=key, fp=fp: fin(P, key, fp[q]), fp, "the fin's place, the nearest" + ("" if key in ("left", "right") else "; bare till it is won"), "every stroke", "MUST")
    for d, g in (("l", -1), ("r", 1)):
        add("eye_" + d, lambda P, q, g=g: eye(P, g, q), ["calm", "left", "right", "up", "upleft", "upright", "downleft", "downright", "shut", "wide", "cross", "sour", "glad", "none"], "where the ball is; how he takes it", "a look when the ball is somewhere else: 1 to 4 a second")
    add("mouth", mouth, ["wry", "smile", "grin", "o", "grit", "none"], "with his eyes", "with a feeling")
    add("pelican", pelican, ["idle", "puff1", "puff2", "puff3", "throw", "flinch", "fed"], "EV PELICAN, the pull, LAUNCH", "a serve; when he is hit")
    add("pelfin", pelfin, ["on", "off"], "his fin is won", "once a round", "SLOW")
    add("boy", boy, ["idle", "nod", "hit", "cheer", "fed"], "EV BOY; HANG EIGHT", "nods every 9 s; when he is hit")
    add("legs", legs, ["two", "twob", "one", "oneb"], "his fin is won; he swings them", "every second or so", "SLOW")
    add("clam", clam, ["fin", "bare", "pearl", "half", "shut"], "EV SHUT; the fin is won; the pearl is there", "when something falls in")
    add("moray", moray, ["out", "in", "hit", "bare"], "EV MORAY; the paddle is won", "ducks every 7 s; when he is hit")
    add("boatfin", boatfin, ["fin", "gold", "glint", "none"], "the duck fin is won; gold", "now and then", "SLOW")
    for k in range(6):
        add("finlamp%d" % k, lambda P, q, k=k: finlamp(P, k, q), ["off", "on"], "fin %d is won" % (k + 2), "now and then", "SLOW")
    for k in range(8):
        add("breath%d" % k, lambda P, q, k=k: bubble(P, k, q), ["on", "off"], "breath left > %d" % k, "one a second under water", "FAST")
    for k in range(3):
        add("gull%d" % k, lambda P, q, k=k: gulllamp(P, k, q), ["off", "on"], "gull %d is lit" % k, "when one is hit", "SLOW")
    add("push", push, ["off", "on"], "the push is ready", "when it is used and when it is back", "SLOW")
    add("peek", peek, ["none", "a", "b", "l", "r"], "the ball is deep", "a step every other image")
    add("splat", splat, ["none", "land", "sit", "run"], "a gull let go", "once in 80 s at most")
    add("swell", swell, ["calm", "in1", "in2", "in3"], "a wave: how far it has come", "three steps in 2.6 s, every 25 s", layer=False)
    for d in "lmr":
        add("surf_" + d, lambda P, q, d=d: surf(P, d, q), ["a", "b", "white"] if d != "m" else ["a", "white"], "always; a wave is here", "1 a second", "SLOW", layer=False)
    add("sun", lambda P, q: C.sun(P, int(q[1])), ["r0", "r1"], "always", "2 a second", "SLOW", layer=False)
    for d in ("top", "foot"):
        add("bulbs_" + d, lambda P, q, d=d: C.bulbs(P, int(q[1]), d), ["b0", "b1"], "HANG EIGHT, a SUNDAY SET", "6 a second then", "SLOW", layer=False)
    add("car", lambda P, q: C.gondola(P, q), ["shut", "open", "in"], "HANG EIGHT; the ball is in it", "a mode", "SLOW", layer=False)
    add("crab", lambda P, q: C.crab(P, int(q[1])), ["c0", "c1"], "the ball is at his edge", "now and then", layer=False)
    add("eye", lambda P, q: C.eye(P, int(q[1])), ["e0", "e1", "e2"], "EV KNOCK; the spout", "when it is knocked", layer=False)


STATIC = [("pelican", pelican_body), ("clam", None), ("moray", cave)]


def standing():
    if not PROPS:
        records()
    o = []
    for r in PROPS:
        if r["layer"]:
            for n, f in STATIC:
                if n == r["id"] and f:
                    o.append((None, f))
            o.append((r["id"], r["fn"]))
    return o


# ===================================================================== a wave, which on a VGA is only colours
def swell(P, q="calm"):
    """What is seen of the far sea, left of him, and the white line that comes in over it. in1 to in3: how near. (On his right the board's end hides it.)"""
    x0, x1 = 12, 64
    P.at()
    if q == "calm":
        return
    w = lambda X, Y: (X >= x0) & (X < x1) & (Y / A < 301.6)                                                                   # noqa: E731
    y, t = dict(in1=(273, 1.8), in2=(284, 3.2), in3=(294, 5.0))[q]
    P.put(box(x0 - 40, (y - t) * A, x1 + 40, (y + t * 2.2) * A).where(w), 0, 0)
    P.put(box(x0 - 40, (y - t * 0.5) * A, x1 + 40, (y + t * 0.5) * A).where(w), 3, 1)
    P.put(box(x0 - 40, (y + t * 0.5) * A, x1 + 40, (y + t * 1.3) * A).where(w), ("chk", 0, 1), "chk")


def surf(P, part, q="a"):
    """The line of the surface. a, b: it drifts; white: the wave is here."""
    x0, x1 = dict(l=(44, 80), m=(144, 176), r=(240, 276))[part]
    P.at()
    w = lambda X, Y: (X >= x0) & (X < x1)                                                                                     # noqa: E731
    if q == "b":
        P.put(box(0, 306.6 * A, 320, 308.4 * A).where(w), 0, 0)
        P.put(box(0, 306.6 * A, 320, 308.4 * A).where(lambda X, Y: w(X, Y) & (np.floor((X + 6) / 3) * 7 % 11 < 8)), 3, 1)
    elif q == "white":
        P.put(box(0, 303 * A, 320, 311.6 * A).where(lambda X, Y: w(X, Y) & (Y / A > 306.0 + 1.4 * np.sin(X * 0.55))), 3, 1)


# ===================================================================== loose things. Drawn about (LX, LL), a whole byte; the engine puts them where they are
LX, LL = 64, 64
LOOSE = []


WING = {  # the wing's front edge from the shoulder to the tip, and how deep it is there: a beat's three heights, and the one that is thrown up, the one that is thrown down
    "0": [(0, -1, 6), (5, -7.0, 6.2), (10, -11.4, 5), (14.4, -12.6, 1.4)], "1": [(0, -1, 6), (5, -4.8, 6), (10, -4.6, 5), (14.4, -1.0, 1.4)],
    "2": [(0, -1, 6), (5, -2.4, 6), (10, 1.6, 5), (14.2, 8.0, 1.4)], "up": [(0, -1, 6), (4, -8.0, 6), (8, -14.0, 5), (12.4, -17.6, 1.4)], "down": [(0, -1, 6), (5, 1.6, 6), (9.4, 7.4, 5), (13, 13.4, 1.4)]}


# WHAT AN XT HAS THE TIME FOR (FLIPPER-SPEC 124.6): birds, diver and shoal are 24 pixels across, not 32, as the VGA's are smaller too
SPAN, RISE, SMALL = 0.66, 0.76, 0.76


def gull(P, q):
    """A bird before anything else: two long wings with dark ends, and between them a small head, a bill and a wedge of tail. Three heights of a beat; struck; or in a
    mask, with somebody's ice cream."""
    thief, hit = q[:5] == "thief", q == "hit"
    P.at(LX, LL)
    P.put(poly([(-1.2, 4), (1.2, 4), (2.8, 9), (0, 7.8), (-2.8, 9)]), 3, 1, 1.3)                                                       # his tail
    for s in (-1, 1):
        w = [(1.2 + (a - 1.2) * SPAN if a else 0, b * RISE, d if a < 14 else d) for a, b, d in (WING["up" if s < 0 else "down"] if hit else WING[q[-1]])]
        q_ = [(a, b) for a, b, _ in w] + [(a - 0.6 * (k == 3), b + d) for k, (a, b, d) in list(enumerate(w))[::-1]]
        P.put(poly([(a * s, b) for a, b in q_]), 3, 1, 1.4, name="w")
        P.put(poly([(a * s, b) for a, b in q_]).where(lambda X, Y: (np.abs(X) > (7.4 if not hit else 6.2)) & (P.cga or np.abs(X) < (8.8 if not hit else 7.6))), 0, 0, clip="w")    # (a Hercules's sky is dark: a bar there, not an end)
        if P.cga:                                          # the shade under it
            P.put(poly([(a * s, b) for a, b in q_]).where(lambda X, Y, w=w: Y > np.interp(np.abs(X), [p[0] for p in w], [p[1] + p[2] - 1.5 for p in w])), 1, None, clip="w")
    P.put(ell(0, 2.0, 3.4, 4.4), 3, 1, 1.2)                # body, then head
    hy = -3.6
    P.put(ell(0, hy, 3.5, 3.5), 3, 1, 1.2)
    if thief:
        P.put(box(-4.4, hy - 2.0, 4.4, hy + 0.7), 0, 0)
        for s in (-1, 1):
            P.put(box(1.8 * s - 0.6, hy - 1.2, 1.8 * s + 0.6, hy), 3, 1)
        P.put(poly([(-2.8, 9), (2.8, 9), (0, 15)]), 2, 0.5, 1.2)
        P.put(ell(0, 8.2, 3.7, 3.0), 3, 1, 1.2)
    else:
        for s in (-1, 1):
            P.put(box(1.9 * s - 0.7, hy - 1.8, 1.9 * s + 0.7, hy + 0.2), 0, 0)
    if hit:
        P.put(poly([(-2.2, hy + 0.8), (2.2, hy + 0.8), (1.2, hy + 5.0), (-1.2, hy + 5.0)]), 2, 0, 1.0)                      # a beak like a door
        for x, y in ((5.0, -8), (7.4, -3.4), (-7.6, 6)):     # and feathers
            P.put(taper((x, y), (x + 2.6, y - 2.8), 1.6, 0.5), 3, 1, 1.0)
    else:
        P.put(poly([(-1.8, hy + 0.8), (1.8, hy + 0.8), (0, hy + 4.6)]), 2, 0, 0.8 if P.cga else 0)


def diver(P, q):
    """A visitor who came to see an octopus: a mask, a tank, and red and white fins. q: l or r, his kick, how many fins; or hitl, hitr."""
    hit, right = q[:3] == "hit", ("r" in q[-2:] if q[:3] == "hit" else q[0] == "r")
    P.at(LX, LL, 0.94 * SMALL, 0, right)
    k, one = (0, False) if hit else (int(q[1]), q[-1] == "x")
    s = 1 if k else -1
    for j, (hip, foot, a) in enumerate((((3, 2), (8.4, 2.4 + 3.4 * s), 12 * s), ((3, -1), (8.4, 0.6 - 3.4 * s), -14 * s))):
        P.put(taper(hip, foot, 3.0, 2.4), 1, 0.75, 1.2)
        if one and j:                                      # a bare foot
            P.put(ell(foot[0] + 2.4, foot[1], 3.0, 2.2), 3, 1, 1.0)
            continue
        ca, sa = cos(rad(a)), sin(rad(a))
        t = [(foot[0] + u * ca - v * sa, foot[1] + u * sa + v * ca) for u, v in ((0, -1.8), (6.6, -3.6), (7.0, 0), (6.6, 3.6), (0, 1.8))]
        P.put(poly(t), 3, 1, 1.3, name="fi")
        P.put(cap([(foot[0] + 4.0 * ca - 6 * -sa, foot[1] + 4.0 * sa - 6 * ca), (foot[0] + 4.0 * ca + 6 * -sa, foot[1] + 4.0 * sa + 6 * ca)], 0.8), 2, 0, clip="fi")
    P.put(ell(-1, 0.6, 7.0, 4.8), 1, 0.75, 1.4)
    P.put(box(-4, -9.2, 5.4, -4.2, 2.2), 2, 1, 1.3)        # his tank
    if hit:
        for g in (-1, 1):
            P.put(strand([(-3, 2), (-5 - 2 * g, 8), (-7 - 4 * g, 12)], 1.9, 1.5, 3), 1, 0.5, 1.1)
            P.put(ell(-7.4 - 4 * g, 12.6, 1.9), 3, 1, 1.0)
    else:
        P.put(strand([(-3, 3), (-8, 7.6 + s), (-13, 6.4 - s)], 1.9, 1.5, 3), 1, 0.5, 1.1)
        P.put(ell(-13.2, 6.4 - s, 1.8), 3, 1, 1.0)
    P.put(ell(-8, -1.6, 6.0, 6.0), 1, 0.25, 1.4)            # hood and mask
    P.put(blob((-15, -5.6), (-9, -6.4), (-5.6, -5), (-5.6, 1.2), (-9, 2.6), (-14.6, 1.8)), 2, 1, 1.2, lh=0)
    P.put(blob((-14, -4.4), (-9, -5.2), (-6.8, -4), (-6.8, 0.2), (-9, 1.4), (-13.6, 0.8)), 3, 1)
    for x in (-12.2, -8.6):
        P.put(ell(x, -1.8, 1.4 if hit else 1.0, 1.4 if hit else 1.7), 0, 0)
    if hit:
        for x, y, r in ((-13, -11, 2.2), (-8, -14, 1.6)):
            P.put(ell(x, y, r) - ell(x, y, r - 1.2), 1, 1)


def fish(P, x, y, right, c):
    P.at(LX + x, LL + y / A, 0.84, 0, right)
    P.put(poly([(2.4, 0), (6.4, -3.0), (6.4, 3.0)]) | ell(-0.6, 0, 4.4, 2.7), c, 1 if c == 3 else 0.5, 1.1)
    P.put(ell(-2.4, -0.4, 0.8), 0, 0)


def shoal(P, q):
    k = int(q[1])
    for j, (x, y) in enumerate(((-8, -1), (-3, -10), (-1, 7), (2, -2), (7, -9), (7.6, 4), (-7, 12))):
        x, y = 0.88 * SMALL * (x + (1.2 if (j + k) % 2 else 0)), SMALL * (y + (1.4 if (j + k) % 2 else -0.6))
        fish(P, x if q[0] == "l" else -x, y, q[0] == "r", 3 if (j + k) % 3 == 0 or not P.cga else 1)


def bottle(P, q):
    P.at(LX, LL, 1.0, -22 if q == "b0" else -6)
    P.put(box(-9, -4.4, 5, 4.4, 3) | box(3, -2.0, 9.6, 2.0, 0.6), 1, "chk", 1.5, name="g")
    P.put(box(-6.6, -2.4, 3, 2.4), 3, 1, clip="g")
    P.put(cap([(-4.6, 0), (1.4, 0)], 0.6), 2, 0, clip="g")
    P.put(box(8.6, -2.0, 11, 2.0), 2, 1, 1.0)


def crest(P, q):
    """What the ball rides: all of a wave that is drawn."""
    P.at(LX, LL, 0.94, 0, q == "l")
    P.put(blob((-15, 6), (-9, -1), (0, -7), (9, -7), (14, -1), (13, 6)), 1, 0.25, 1.2)
    for x, y, r in ((-12, 3.4, 2.2), (-7, -1.6, 2.6), (-1, -5.6, 2.9), (6, -7, 3.1), (11.4, -3.6, 3.0), (12.6, 2, 2.4)):
        P.put(ell(x, y, r), 3, 1)


def spray(P, q):
    """The surface as something goes through it."""
    P.at(LX, LL)
    k = int(q[1])
    for j, x in enumerate(np.linspace(-12.6, 12.6, 9)):
        h = (13 - abs(x)) * (1.0 if k == 0 else 0.55) + 2
        P.put(taper((x * (0.55 + 0.45 * k), 5), (x, 5 - h - (j % 2) * 3), 1.5, 0.7), 3 if j % 2 == 0 else 1, 1)
    P.put(cap([(-13, 5.4), (13, 5.4)], 0.9), 3, 1)


def jet(P, q):
    """The spout, a length of it: under the ball all the way up."""
    P.at(LX, LL)
    k = int(q[1])
    P.put(box(-7, -14, 7, 14), 1, 0.5)
    for j in range(5):
        y = -12 + 6 * j + 3 * k
        P.put(cap([(-5 + 3 * (j % 2), y), (3 + 2 * (j % 2), y - 2)], 1.2), 3, 1)
    for s in (-1, 1):
        for j in range(5):
            P.put(ell(6.2 * s, -12 + 6 * j + (3 * k if s > 0 else 0), 1.8), 3, 1)


def cone(P, q="cone"):
    P.at(LX, LL)
    P.put(poly([(-3.4, 0), (3.4, 0), (0, 9)]), 2, 0.5, 1.3)
    P.put(ell(0, -1.4, 4.4, 4.0), 3, 1, 1.3)


def drop(P, q="drop"):
    P.at(LX, LL)
    P.put(ell(0, 1, 2.6, 2.8) | poly([(-2, 0), (2, 0), (0, -5)]), 3, 1, 1.2)


def flat(P, q="flat"):
    """The ball with the air gone out of it, in its place as it sinks: a dent, a crease, and the stripes run together."""
    P.at(LX, LL)
    P.put(blob((-7.4, 1.2), (-5.6, -3.0), (-1.4, -1.4), (2.6, -4.0), (6.8, -1.4), (7.6, 2.4), (3.0, 4.6), (-4.0, 4.6)), 3, 1, 1.5, name="fb")
    P.put(poly([(-3.4, -3), (0.6, -3), (3.4, 5), (-1.6, 5)]), 2, 0.5, clip="fb")
    P.put(strand([(-5.4, 1.4), (-1.0, 0.0), (5.6, 1.6)], 0.8, 0.8), 0, 0, clip="fb")


def loose():
    """[(id, fn, pictures, what moves it, how often)]"""
    return [("gull", gull, ["g0", "g1", "g2", "hit"], "the three of them; EV GULL", "one of the three an image, in turn"),
            ("thief", gull, ["thief0", "thief1", "thief2"], "one of the three, in a mask", "the same"),
            ("diver", diver, ["l0", "l1", "l0x", "l1x", "r0", "r1", "r0x", "r1x", "hitl", "hitr"], "the diver; x: he has one fin left", "4 kicks a second, 17 moves"),
            ("shoal", shoal, ["l0", "l1", "r0", "r1"], "the shoal, when there is no diver in the lane", "the same"),
            ("bottle", bottle, ["b0", "b1"], "a message", "as it drifts"), ("crest", crest, ["r", "l"], "under a ridden ball", "a ride"),
            ("spray", spray, ["s0", "s1"], "SPLASH, SURFACE, DUNK", "0.2 s as the ball goes through"), ("jet", jet, ["j0", "j1"], "the spout", "half a second"),
            ("cone", cone, ["cone"], "stop thief: dropped", "once"), ("drop", drop, ["drop"], "let go", "once"), ("flat", flat, ["flat"], "out of breath", "all the way down")]
