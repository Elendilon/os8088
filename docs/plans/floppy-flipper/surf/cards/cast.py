#!/usr/bin/env python3
"""The cast of EIGHT WAYS' small cards: who is drawn again over sprops.py, and every pose of him (docs/FLIPPER-SPEC.md 126.14). scards.py runs it for the game, ../trial-small/small.py for its page.

Everybody who changes is a BOX that stands in one place, or a STAMP: a whole picture with its own flat ground round it (the sky's one tone, the deep's black), that covers where it was a move ago. Neither needs
a mask, nor to keep what is under it. So the plate has flat sky where the gulls go and black water where the diver swims."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import scards as C                     # noqa: E402
import sprops as M                     # noqa: E402
from spen import *                     # noqa: E402,F401,F403
from scards import E, SEA              # noqa: E402

SKIN = (2, "chk")


# ------------------------------------------------------------------------------------- the plate: what gives way
def clouds(P):
    """Round the small one in the middle the birds go; nothing else of the sky between the cliff and the pier has a cloud where a bird can be."""
    for q in ((151, 147, 0.66, E.SMALL), (284, 124, 0.60, E.BIG, True), (18, 92, 0.8, E.SMALL)):
        C.cloud(P, *q)
    for q in ((116, 262, 0.95, E.SMALL), (212, 262, 0.95, E.SMALL), (240, 262, 0.66, E.BIG)):
        C.cloud(P, *q)


def water(P):
    """Light at the top of it, in steps, and over by line 364: the diver's lane is black, side to side."""
    P.put(box(-2, SEA * A, 322, 772), 0, 0)
    dp = lambda Y: Y / A - SEA                                                       # noqa: E731

    def shafts(X, Y):
        d, o = dp(Y), np.zeros(X.shape, int)
        for x0, w in ((92, 16), (128, 9), (196, 18), (232, 8)):
            u = X - x0 - d * 0.42
            o = np.where((u > -0.02 * d) & (u < w + 0.16 * d) & (d < 50 + 5 * np.sin(X * 0.9)), np.where(d < 34, 2, 1), o)
        return o
    P.put(box(-2, SEA * A, 322, 772), lambda X, Y: [(dp(Y) >= 0, 0), (dp(Y) < 44, ("wide", 0, 1)), (shafts(X, Y) == 1, ("wide", 0, 1)), (dp(Y) < 22, ("dot", 0, 1)), (shafts(X, Y) == 2, ("qtr", 0, 1)), (dp(Y) < 9, ("chk", 0, 1))],
          lambda X, Y: [(dp(Y) >= 0, 0), (dp(Y) < 30, "far"), (shafts(X, Y) == 1, "far"), (shafts(X, Y) == 2, "wide"), (dp(Y) < 9, 0.25)])


# ------------------------------------------------------------------------------------- the pelican: the VGA's, compact, for the ball bounces off him
PX, PY = 33, 197
BODY = [(-22, -12), (-25, -28), (-18, -46), (-4, -56), (12, -54), (22, -40), (24, -22), (19, -7), (4, -2), (-12, -4)]
BAGS = ([(3, -62), (12, -50), (16, -40), (16.6, -34), (14.6, -30), (9, -38), (1, -50)], [(3, -62), (12, -50), (16, -40), (16.6, -30), (13, -21), (4, -27), (-3, -45)],
        [(3, -62), (12, -50), (15.4, -38), (16.4, -24), (13, -12.6), (0, -14), (-9, -32), (-6, -50)], [(3, -62), (12, -50), (15.4, -38), (16.4, -22), (13, -8), (3, -4), (-13, -12), (-17, -32), (-9, -52)])
PEL = dict(idle=(0, "half"), blink=(0, "shut"), puff1=(1, "ball"), puff2=(2, "ball"), puff3=(3, "wide"), throw=(1, "wide"), flinch=(1, "shock"), fed=(1, "glad"))


def pelican_body(P):
    P.at(PX, PY)
    for q in (-7, 6):
        P.put(blob((q - 1.6, -5), (q + 2.4, -5), (q + 7.6, 1.2), (q + 5, 2.4), (q + 2.6, 1.6), (q, 2.6), (q - 2.6, 1.6), (q - 5, 2.0)), 2, 0.5, 1.2)
    bird = blob((-18, -20), (-28, -10), (-31, -2), (-25, 0), (-14, -4), (-8, -10)) | blob(*BODY) | ell(-1, -66, 9.6, 9.0) | strand([(-8, -44), (-10, -54), (-4, -62)], 11, 7)
    P.put(bird, 3, 1, 1.5, name="bird")
    P.put(bird.where(lambda X, Y: Y > -7.5), ("chk", 3, 1), 0.75, clip="bird")
    w = blob((-29, -4), (-26, -22), (-18, -38), (-9, -38), (-8, -26), (-13, -13), (-20, -5))
    P.put(w, ("chk", 3, 1), 0.75, 1.0, name="wing", clip="bird")
    P.put(w.where(lambda X, Y: Y > -13 - 0.5 * (X + 20)), 0, 0, clip="wing")
    P.put(cap([(-24, -21), (-17, -17), (-12, -20)], 0.7) | cap([(-22, -29), (-16, -25), (-10, -28)], 0.7), 0, 0, clip="wing")


def pelican(P, q="idle"):
    k, eye = PEL[q]
    P.at(PX, PY)
    if q in ("flinch", "throw"):                           # his crest on end
        for a, b in ((-6, -12), (0, -14.5), (6, -12.5)):
            P.put(taper((-1 + a * 0.5, -72), (-1 + a, -72 + b * 0.75), 2.0, 0.7), 3, 1, 1.1)
    else:
        P.put(taper((-8, -70), (-15, -67), 2.6, 0.8), 3, 1, 1.1)
    P.put(ell(-1, -66, 8.8, 8.2), 3, 1)
    if q == "flinch":                                      # ...and what it did to his pouch: a dent
        bag = blob((3, -62), (12, -50), (15.4, -38), (16.4, -26), (14.4, -13), (7, -12), (7, -24), (-3, -28), (-9, -38), (-5, -52))
    else:
        bag = blob(*BAGS[k])
    bag = bag.where(lambda X, Y: X < 17.4)                  # (not beside the tip of his bill: the box of the second fin on the left begins there)
    P.put(bag, 2, 0.5, 1.4, name="bag")
    if k >= 2:
        P.put(ell(-1 - 1.5 * (k - 2), -36, 2.6 + 0.6 * k, 3.4 + 0.8 * k, 20), 3, 1, clip="bag")
        P.put(bag - blob(*[(a - 3, b - 4) for a, b in BAGS[k]]), ("chk", 2, 0), 0.25, clip="bag")
    elif q != "flinch":
        for u in (0.34, 0.62):
            P.put(cap([(2 + 20 * u, -56 + 28 * u), (-3 + 19 * u, -46 + 24 * u)], 0.7), 0, 0, clip="bag")
    if q == "fed":                                         # somebody's tail
        P.put(poly([(8, -58), (5, -70), (12, -66), (17, -70), (14, -54)]), 1, 0.5, 1.3)
    P.put(blob((2, -70), (10, -66), (20, -48), (29, -28), (28, -22), (22, -24), (12, -42), (2, -58)), ("chk", 3, 2), 1, 1.4, name="ub")
    P.put(cap([(6, -62), (15, -46), (24, -28)], 0.7), 0, 0, clip="ub")
    P.put(ell(26.6, -25.2, 3.6, 3.6), 2, 0, clip="ub")
    ex, ey = 0.6, -67
    r = 6.4 if eye in ("wide", "shock") else 5.6
    if eye == "glad":
        P.put(ell(ex, ey, 5.6), 3, 1)
        P.put(strand([(ex - 4, ey + 1.4), (ex, ey - 2.4), (ex + 4, ey + 1.4)], 1.1, 1.1), 0, 0)
        return
    P.put(ell(ex, ey, r), 3, 1, 1.3, name="ey")
    if eye == "shut":
        P.put(ell(ex, ey, r), 2, 0.5, clip="ey")
        P.put(cap([(ex - 5, ey + 1.6), (ex + 5, ey + 1.6)], 0.8), 0, 0)
        return
    d = dict(half=(2.0, 0.9, 2.5), ball=(2.2, 0.6, 2.7), wide=(1.4, 0, 2.2), shock=(0, 0, 1.4))[eye]
    P.put(ell(ex + d[0], ey + d[1], d[2]), 0, 0, clip="ey")
    if eye == "half":
        P.put(ell(ex, ey, r).where(lambda X, Y: Y < ey - 1.4), 2, 0.5, clip="ey")
        P.put(cap([(ex - r, ey - 1.4), (ex + r, ey - 1.4)], 0.7), 0, 0, clip="ey")


# ------------------------------------------------------------------------------------- Ocho
EYES = dict(M.EYES, sour=(0, 3.4, .56, 0, 1))              # (UNMOVED: two lids level and heavy, and a look at you under them)


def mouth(P, q="wry"):
    if q != "flat":
        return M.mouth(P, q)
    P.at(160, 262)
    y = 25.0
    P.put(cap([(-15, y), (15, y)], 1.7), 0, 0)
    for g in (-1, 1):
        P.put(cap([(15 * g, y - 1.4), (17.4 * g, y + 2.6)], 1.2), 0, 0)


# ------------------------------------------------------------------------------------- the boy: his body, his legs and the pier stand; his head and his arms change
HIP = M.HIP


def boy_body(P):
    P.at(*HIP)
    P.put(blob((-9, -6), (-2, -8.4), (9, -8), (10, -2), (-8, -2)), 1, 0.25, 1.4)
    P.put(blob((-7, -21), (3, -22), (9, -13), (9, -4), (-6, -4), (-8.6, -13)), 3, 1, 1.5, name="tee")
    for y in (-18, -11.6):
        P.put(box(-14, y, 16, y + 3.2), 2, 0, clip="tee")


# ------------------------------------------------------------------------------------- the clam: shut, his edges meet; a Hercules has thin flutes
RIM = [(18, 555), (25, 551), (33, 549), (36, 556), (41, 562), (48, 560), (56, 565), (64, 560), (71, 562), (77, 556), (81, 551), (87, 553), (93, 557)]


def flutes(P, sh, name, hx, hy, up):
    f = lambda X, Y: np.cos(np.arctan2(X - hx, (hy - Y) * up) * 15.0)                 # noqa: E731
    P.put(sh.where(lambda X, Y: f(X, Y) < (-0.55 if P.cga else -0.84)), 1, 0, clip=name)


def clam_low(P):
    P.at(0, 0)
    foot = [(96, 562), (97, 570), (92, 581), (82, 588), (69, 592), (56, 593), (42, 592), (29, 588), (19, 580), (13.6, 569), (14.6, 561)]
    sh = poly(curve(U(RIM + foot), 5))
    P.put(sh, 3, 1, 1.7, name="low")
    flutes(P, sh, "low", 56, 600 * A, 1)
    P.put(sh.where(lambda X, Y: Y > 584 * A), ("chk", 1, 3), "chk", clip="low")


def clam(P, q="fin"):
    if q not in ("half", "shut"):
        keep, M.clam_low = M.clam_low, clam_low
        try:
            M.clam(P, q)
        finally:
            M.clam_low = keep
        return
    P.at(0, 0)
    dy = 0 if q == "shut" else -8
    up = [(94, 548), (85, 539), (73, 534), (56, 531), (39, 534), (26, 539), (17, 549)]
    if dy:
        P.put(poly(U([(20, 545), (92, 545), (89, 566), (23, 566)])), 0, 0)
    clam_low(P)
    sh = poly(curve(U([(a, b + dy + 0.6) for a, b in RIM + up]), 5))
    P.put(sh, 3, 1, 1.7, name="up")
    flutes(P, sh, "up", 56, (600 + dy) * A, 1)
    P.put(cap(curve(U([(a, b + dy - 1.6) for a, b in up[1:-1]]), 5, False), 0.6), 1, 0, clip="up")


# ------------------------------------------------------------------------------------- the whale: his eye in the pit, and his spout
def spout(P, q="none"):
    """What the ball is thrown up on: a dome, a tree of water, and drops."""
    if q == "none":
        return
    P.at(166, 595, 0.9)
    foam = lambda *c: join(*[ell(*v) for v in c])                                    # noqa: E731
    if q == "up":
        s = blob((-13, 2), (-10, -11), (-4, -17), (4, -18), (10, -12), (13, 2))
        P.put(s, 1, 0.75, name="w")
        P.put(foam((-9, -13, 4), (-2, -19, 5), (6, -17, 4.6), (11, -10, 3.4)), 3, 1)
        P.put(cap([(-4, 0), (-3, -12)], 1.0) | cap([(4, 0), (3.6, -11)], 1.0), 0, 0, clip="w")
    elif q == "full":                                      # a jet that opens, falls over to both sides, and comes apart
        s = poly([(-6, 2), (-3.4, -20), (-5, -44), (5, -44), (3.4, -20), (6, 2)])
        P.put(s, 1, 0.75, name="w")
        P.put(cap([(-1.6, 0), (-1.4, -46)], 0.8) | cap([(2.0, 0), (1.8, -46)], 0.8), 3, 1, clip="w")
        for g in (-1, 1):
            P.put(strand([(2 * g, -36), (4 * g, -50), (10 * g, -56), (15 * g, -49), (16.4 * g, -40)], 4.0, 1.5), 3, 1)
            P.put(strand([(3 * g, -40), (6 * g, -49), (10 * g, -50), (12 * g, -44)], 1.6, 0.9), 1, 0)
            for x, y, r in ((16, -33, 1.7), (13, -27, 1.4), (17, -23, 1.3), (11, -37, 1.4)):
                P.put(ell(x * g, y - 2 * (g > 0), r, r * 1.5), 1 if y == -27 else 3, 1)
        P.put(foam((0, -52, 4.4), (-10, 0, 3), (10, 0, 3), (-5, 1, 3), (5, 1, 3)), 3, 1)
    else:
        for x, y, r in ((-12, -44, 1.8), (-5, -52, 2.0), (4, -47, 2.4), (12, -50, 1.6), (-13, -28, 2.2), (-3, -34, 1.8), (8, -30, 2.4), (14, -20, 1.8), (-8, -14, 2.4), (3, -16, 1.8), (-2, -4, 2.4), (10, -6, 2.0)):
            P.put(ell(x, y, r, r * 1.4), 1 if int(x) % 2 else 3, 1)


# ------------------------------------------------------------------------------------- stamps
#  a gull from the side, for a bird is known by its bill and its back: twenty-four across and sixteen lines, by hand, going right
GULL = dict(up="""
......KKK...............
......KKKKK.............
......KKKWWKK...........
.......KWWWWWK..KKKKK...
.......KgWWWWWKKWWWWWK..
........KgWWWWWKWWKWWoo.
KKKK....KgWWWWWWWWWWWooo
KWWWKKKKKKWWWWWWWWWWoo..
.KWWWWWWWWWWWWWWWWWK....
..KKWWWWWWWWWWWWWWK.....
....KKggWWWWWWWgKK......
......KKKgggggKK........
.........KKKKK..........
........................
........................
........................""", level="""
........................
........................
........................
................KKKKK...
...............KWWWWWK..
........KKKKKKKKWWKWWoo.
KKKKKKKKWWWWWWWWWWWWWooo
KWWWKKKWWWWWWWWWWWWWoo..
.KWWWKKKggWWWWWWWWWK....
..KKWWWWKKKKKKWWWWK.....
....KKggWWWWWWWgKK......
......KKKgggggKK........
.........KKKKK..........
........................
........................
........................""", down="""
........................
........................
........................
................KKKKK...
...............KWWWWWK..
...............KWWKWWoo.
KKKK....KKKKKKKWWWWWWooo
KWWWKKKKWWWWWWWWWWWWoo..
.KWWWWWWWWWWWWWWWWWK....
..KKWWWWWWWWWWWWWWK.....
....KKKWWWWWWgWWKK......
......KWWWWWgKKK........
.....KWWWWWgK...........
....KKKWWgKK............
....KKKKKK..............
....KKK.................""", hit="""
.WW.KKK......KKK.....WW.
.WW.KKKK....KKKK.....WW.
....KWWWK..KWWWK........
.....KWWWKKWWWK..KKKKK..
......KgWWWWWgK.KWWWWWK.
KKK...KgWWWWWgKKWKWWKWK.
KWWK...KWWWWWWWKWWKKWWoo
.KWWKKKKWWWWWWWWWKWWKWK.
..KWWWWWWWWWWWWWWWWWWWoo
....KKWWWWWWWWWWWWWWKK..
.....KKggWWWWWWWgKKK....
.WW....KKKggggKKK...WW..
.WW.......oKKo......WW..
..........o..o..........
.........oo.oo..........
........................""")


def finer(rows):
    """A Hercules has two dots for a pixel and one and a half lines for a line: the picture made four times as large with its corners cut, and looked at in the Hercules's places."""
    a = np.array([list(r) for r in rows])
    for _ in range(2):
        p = np.pad(a, 1, mode="edge")
        up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        ok = (up != dn) & (lf != rt)
        b = np.repeat(np.repeat(a, 2, 0), 2, 1)
        b[::2, ::2] = np.where(ok & (lf == up), lf, a)
        b[::2, 1::2] = np.where(ok & (up == rt), rt, a)
        b[1::2, ::2] = np.where(ok & (lf == dn), lf, a)
        b[1::2, 1::2] = np.where(ok & (dn == rt), rt, a)
        a = b
    n = int(len(rows) * HY + 0.5)
    n += n % 2
    return ["".join(a[min(len(a) - 1, int((k + 0.5) * len(a) / n)), 1::2]) for k in range(n)]


def gull(card, q, left=False):
    t = GULL[q]
    if card.name == "herc" and q == "hit":                 # (a crossed eye is lost between its lines: a round one)
        t = t.replace("KKWKWWKWK.", "KKWWKKWWK.").replace("WWKWWKWK.", "WWWWWWWK.")
    rows = [r[::-1] if left else r for r in t.split()]
    assert all(len(r) == 24 for r in rows) and len(rows) == 16, (q, [len(r) for r in rows])
    if card.name == "cga":
        return np.array([[{".": 1, "K": 0, "W": 3, "g": 1 if (i + j) % 2 else 3, "o": 2}[c] for i, c in enumerate(r)] for j, r in enumerate(rows)], np.uint8)
    rows = finer(rows)
    sky = lambda i, j: (i + 2 * j) % 4 == 0                                          # noqa: E731     (scards.SKYH: at an even line and a whole byte it is the plate's own)
    return np.array([[{".": sky(i, j), "K": 0, "W": 1, "g": (i + j) % 2, "o": 1}[c] for i, c in enumerate(r)] for j, r in enumerate(rows)], np.uint8)


def diver(P, q, z=0.92):
    """A visitor who came to see an octopus. l or r: which way; 0, 1: his kick; x: with one fin left; hitl, hitr. He is as long as the lane lets him be, and black water is all the line he has."""
    hit, right = q[:3] == "hit", ("r" in q[-2:] if q[:3] == "hit" else q[0] == "r")
    P.at(64, 64, z, 0, right)
    k, one = (0, False) if hit else (int(q[1]), q[-1] == "x")
    s = 1 if k else -1
    for j, (hip, foot, a) in enumerate((((5, 2), (10.4, 2.0 + 2.6 * s), 16 * s), ((5, 0), (10.4, 1.4 - 2.6 * s), -16 * s))):
        P.put(taper(hip, foot, 2.4, 1.9), 1, 0.5, 0.9)
        if one and j:
            P.put(ell(foot[0] + 2.0, foot[1], 2.4, 1.8), 3, 1)
            continue
        ca, sa = cos(rad(a)), sin(rad(a))
        t = [(foot[0] + u * ca - v * sa, foot[1] + u * sa + v * ca) for u, v in ((0, -1.3), (4.4, -2.6), (7.0, -3.6), (6.2, 0), (7.0, 3.6), (4.4, 2.6), (0, 1.3))]
        P.put(poly(t), 2 if P.cga else 1, 1, 0.9, name="fi")
        P.put(cap([(foot[0] + 1.0 * ca, foot[1] + 1.0 * sa), (foot[0] + 5.4 * ca, foot[1] + 5.4 * sa)], 0.7), 3, 0, clip="fi")
    P.put(ell(0.4, 1.0, 7.4, 3.9), 1, 0.5, 1.0)            # his suit
    P.put(cap([(-2.4, -4.2), (5.4, -3.6)], 2.2), 3, 1, 1.0, name="tank")
    P.put(box(0, -9, 2, 0), 2, 0, clip="tank")
    hx, hy = -9.4, -1.6
    if hit:
        for g, h in ((-1, (-7.6, -9.6)), (1, (3.4, -10.4))):
            P.put(strand([(-3 + 2 * g, -1), (-3 + 5 * g, -5.4), h], 1.8, 1.5), 1, 0.5, 0.9)
            P.put(ell(h[0], h[1], 2.0), 3, 1)
        hx = -10.0
    else:
        P.put(strand([(-3, 3), (-8, 6.4), (-13.4, 6.0)], 1.7, 1.3), 1, 0.5, 0.9)
        P.put(ell(-14, 5.6, 1.8), 3, 1)
    P.put(ell(hx, hy, 5.8, 5.6), 1, 0.5, 1.0)              # hood, then a mask as large as his face
    P.put(ell(hx - 1.0, hy, 5.0, 4.4), 3, 1, 0.9, lc=2, lh=0, name="ma")
    if hit:
        for g in (-1, 1):
            P.put(box(hx - 1.6 + 2.4 * g, hy - 2.2, hx - 0.4 + 2.4 * g, hy + 1.4), 0, 0)
        for x, y in ((-15, -9), (-1, -11.4), (12, -8), (-16, 7)):
            P.put(ell(x, y, 1.3), 1, 1)
    else:
        P.put(box(hx - 4.0, hy - 1.4, hx - 2.2, hy + 2.0) | box(hx + 0.2, hy - 1.4, hx + 1.6, hy + 2.0), 0, 0)
        for x, y in (((-4, -9), (-1, -11.4)) if k else ((-3, -10.4), (0, -8.4))):
            P.put(ell(x, y, 1.1), 1, 1)


FISH = ("...WWWW..R", ".WWrWWWWRR", "WKWrWWWWR.", ".WWrWWWWRR", "...WWWW..R")


def shoal(P, side, q):
    """Friends' fish: out from behind a rock, and back. none, half, a, b: six in two rows that close up and open."""
    if q == "none":
        return
    at = dict(half=((0, 2), (-3, 9), (1, 16)), a=((13, 0), (24, 4), (9, 7), (21, 11), (13, 14), (26, 18)), b=((11, 1), (25, 2), (13, 8), (24, 11), (10, 15), (22, 20)))[q]
    for k, (x, y) in enumerate(at):
        x = 21 + x if side == "l" else 299 - x - 10
        c = {"W": 3, "K": 0, "r": 1, "R": 1} if k % 2 else {"W": 1, "K": 0, "r": 3, "R": 3}
        P.bits(x, 424 + y, FISH, c, {"W": 1, "K": 0, "r": 0 if k % 2 else 1, "R": 1}, mirror=side == "l")


def splat(P, q="none"):
    if q == "none":
        return
    P.at(160, 220)
    b = dict(land=[ell(0, 2, 10, 4.6), taper((-8, 1), (-15, -5), 2.6, 0.9), taper((8, 1), (15.6, -3), 2.6, 0.9), taper((-2, 0), (-4.4, -9), 2.8, 0.9), taper((4, 0), (8, -8), 2.4, 0.8), ell(-13, 7, 1.7), ell(13.6, 6, 1.9)],
             sit=[ell(0, 1.6, 11, 4.6), ell(-2, -1.6, 7, 3.6), ell(9, 4, 3.6, 2.6), ell(-8, 4.4, 4, 3)],
             run=[ell(0, 1.0, 10, 4.8), ell(-1, -2.6, 6, 3.6), cap([(-7, 2), (-7.4, 8)], 2.2), cap([(1, 2), (1.6, 22)], 2.0), ell(1.7, 23, 2.8, 3.2), cap([(7.6, 2), (7.8, 13)], 1.8), ell(7.9, 13.6, 2.3)])[q]
    P.put(join(*b), 3, 1, 1.4)
    if q != "land":
        P.put(cap([(-5, 0.4), (3, 1.0)], 0.7), 1, 0)


# ------------------------------------------------------------------------------------- what stood in their way
def kelp(P):
    """The kelp from line 466 down, where the shoal does not come; the coral and the anemones as they were."""
    def put(sh, *a, **k):
        b = sh.box
        if P.o[:2] == (0, 0) and b[2] < 62 and b[1] / A < 464:      # (an anemone is drawn about its own place)
            return P
        return Pen.put(P, sh, *a, **k)
    P.put = put
    KELP(P)
    del P.put


KELP = C.kelp


def telly(P):
    """Its two aerials end at line 416, under the diver's lane."""
    def put(sh, *a, **k):
        return P if P.o[:2] == (0, 0) and sh.box[3] / A < TELLYCUT else Pen.put(P, sh, *a, **k)
    P.put = put
    TELLY(P)
    del P.put
    for a, b in (((152, 426), (143, 417)), ((160, 426), (174, 417))):
        P.put(cap(U([a, b]), 0.6), 3, 1)
        P.put(ell(b[0], b[1] * A, 1.9), 3, 1)


TELLY, TELLYCUT = C.telly, 426


# ------------------------------------------------------------------------------------- what goes about, as the game has it
SOLID = {"gull": [q + d for d in "rl" for q in ("up", "level", "down", "hit")], "diver": ["l0", "l1", "l0x", "l1x", "r0", "r1", "r0x", "r1x", "hitl", "hitr"]}


def divers(card):
    """-> ({picture: pixels, black round him where he comes from}, {l, r: the left edge from his place, card pixels}, his first line from it)"""
    raw = {}
    for q in SOLID["diver"]:
        p = Pen(card)
        diver(p, q)
        raw[q] = p.buf
    ys = np.nonzero(np.any([v != HOLE for v in raw.values()], 0))[0]
    y0, y1, m, ox, out = int(ys.min()) - ROWL[card.name], int(ys.max()) + 1 + ROWL[card.name], 4 * card.sx, {}, {}
    for d in "lr":                                         # black round him only where he comes from
        q = {k: v for k, v in raw.items() if d in k.replace("hit", "")}
        xs = np.nonzero(np.any([v != HOLE for v in q.values()], 0))[1]
        x0, x1 = int(xs.min()) // m * m, -(-(int(xs.max()) + 1) // m) * m
        x0, x1 = (x0, x1 + m) if d == "l" else (x0 - m, x1)
        ox[d] = x0 - 64 * card.sx
        out.update({k: np.where(v == HOLE, 0, v)[y0:y1, x0:x1] for k, v in q.items()})
    return out, ox, y0 - card.line(64)


STAMPY = -7                                                # a stamp's first line from a gull's place
HALF = dict(cga=8, herc=12)


def places(card):
    """The model's twelve places round the cloud, where the card can have them, a stamp's corner: a whole byte, a line with the sky's tone in step; clear of every box and off no tone but the sky's."""
    pts = C.L["gulls"]["places"]

    def at(x, y):                                          # (x, y: where a stamp begins, world pixels; not over what the top pair of fins can write)
        x = min(200 if y < 100 else 196, max(112 if y < 128 else 0, int(round(x / 4)) * 4))
        return x * card.sx, card.line(y) // 2 * 2
    P = [at(x - 12, y + STAMPY) for x, y in pts]
    mid = [at((ax + bx) / 2 - 12, (ay + by) / 2 + STAMPY) for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1])]
    return P, mid


def perches(card):
    """...as the game has them (ffocx.inc ffox_perches): [(x of the middle, 1: it goes left, the line of the middle)]"""
    P = places(card)[0]
    return [(x // card.sx + 12, int(P[(k + 1) % 12][0] < x), y + HALF[card.name]) for k, (x, y) in enumerate(P)]


def solid(card):
    """THE STAMPS: {id: {picture: (pixels, its left edge from its place in world pixels, its first line from it)}}. A gull's place is the middle of its picture."""
    ps, ox, oy = divers(card)
    out = {"gull": {q: (gull(card, q[:-1], q[-1] == "l"), -12, -HALF[card.name]) for q in SOLID["gull"]}}
    out["diver"] = {q: (ps[q], ox["r" if "r" in q else "l"] // card.sx, oy) for q in SOLID["diver"]}
    return out


def lane(card):
    """Every place the model has the diver in, as the game tells it: [(x, line, l or r)]"""
    pts = [m for m in C.L["movers"] if m[0] == "diver"][0][3]
    n = 22
    return [(int(ax + (bx - ax) * k / n + 2) // 4 * 4, card.line(ay + (by - ay) * k / n), "r" if bx > ax else "l") for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]) for k in range(n + 1)]


def flat(card, g, ls):
    """Nothing stands where a stamp may be: the plate g has the sky's tone round every gull and black round the diver."""
    ink = 1 if card.name == "cga" else pattern("stag", *np.meshgrid(np.arange(24 * card.sx), np.arange(26)))
    for x, _, y in perches(card):
        for p, hx, hy in ls["gull"].values():
            h, w = p.shape
            a = g[y + hy:y + hy + h, (x + hx) * card.sx:(x + hx) * card.sx + w]
            assert (a == ink).all(), "%s: the sky is not flat at %d, %d" % (card.name, x, y)
    for x, y, d in lane(card):
        for q, (p, hx, hy) in ls["diver"].items():
            if q in (d + "0", d + "1", "hit" + d):
                for m in (-1, 0, 1):
                    a = g[y + m + hy:y + m + hy + p.shape[0], (x + hx) * card.sx:(x + hx) * card.sx + p.shape[1]]
                    assert not a.any(), "%s: the lane is not black at %d, %d" % (card.name, x, y)


def loose():
    """[(id, fn, pictures, what moves it, how often)], the stamps first."""
    had = {r[0]: r for r in LOOSE()}
    return [("gull", None, SOLID["gull"], "the three of them; EV GULL", "one of the three an image, in turn"),
            ("diver", None, SOLID["diver"], "the diver; x: he has one fin left", "5 moves a second")] + [had[k] for k in ("bottle", "crest", "spray", "drop", "flat")]


LOOSE = M.loose


# ------------------------------------------------------------------------------------- the records
def records():
    M.PROPS.clear()
    M.loose = loose
    M.EYES.update(EYES)
    C.clouds, C.water, C.kelp, C.telly = clouds, water, kelp, telly
    M.STATIC[:] = [("pelican", pelican_body), ("moray", M.cave)]
    M.records()
    P = {r["id"]: r for r in M.PROPS}
    P["pelican"].update(fn=pelican, poses=list(PEL))
    P["mouth"].update(fn=mouth, poses=["wry", "smile", "grin", "o", "grit", "flat"])
    for e in ("eye_l", "eye_r"):
        P[e]["poses"] = [q for q in P[e]["poses"] if q not in ("none",)]
    P["clam"].update(fn=clam)
    P["splat"].update(fn=splat)
    M.STATIC.append(("clam", None))
    for d in "lr":
        M.add("shoal_" + d, lambda Q_, q, d=d: shoal(Q_, d, q), ["none", "half", "a", "b"], "the shoal", "")
    M.add("spout", spout, ["none", "up", "full", "drops"], "EV SPOUT", "a mode")
    return P
