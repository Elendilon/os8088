#!/usr/bin/env python3
"""EIGHT WAYS on the two small cards: the CGA's 320 x 640 in four colours, the Hercules's 640 x 1000 in one bit.

    python3 docs/plans/floppy-flipper/surf/cards/scards.py          # everything: out/ew-*-plate.png, out/ew-props.json, out/props/, the sheets
    python3 docs/plans/floppy-flipper/surf/cards/scards.py plate    # the two plates alone

CARDS.md says what was chosen and why. NO PIXEL COMES FROM THE COLOUR PICTURE: every part is drawn again from ../model/olayout.py's numbers (what
the ball meets) and from the ones ../eightways.py lays its figures out by (how his arms run), with a fixed answer on each card. This file is what stands still;
sprops.py is all that changes, and draws its first pose into the plate, so the two are one picture."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SURF = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, SURF, os.path.join(SURF, "model")]
from spen import *  # noqa: E402,F403
import spen as Q  # noqa: E402
import olayout  # noqa: E402
import eightways as E  # noqa: E402  (its numbers; nothing of it is painted)
from PIL import Image  # noqa: E402

OUT = os.path.join(HERE, "out")
L = olayout.layout()
SEA, HZ = L["sea"], E.HZ                                   # the waterline, the horizon
FIN = {f[0]: f for f in L["fins"]}
CIRC = {(c[3], c[4]): c[:3] for c in L["circles"]}
D1, D2 = L["displays"]

# (name, port 3D8h, port 3D9h, the 16-colour number of each of the picture's four)
# The background register's low four bits are the first of them: BLUE is the sea, and costs no pixel. A mood is two OUTs in the retrace.
SETS = [("day: cyan, red, white on blue", 0x2E, 0x31, (1, 11, 12, 15)), ("a wave is here: the light goes down into the sea", 0x2E, 0x39, (9, 11, 12, 15)), ("SUNDAY SET: the sun is low and the sea purple", 0x2E, 0x35, (5, 11, 12, 15)),
        ("HANG EIGHT: he is pink with it", 0x2A, 0x31, (1, 11, 13, 15)), ("HANG EIGHT, its other beat", 0x2A, 0x35, (5, 11, 13, 15)), ("flat, and the game over: the light goes", 0x2E, 0x21, (1, 3, 4, 7))]
CGA_RGB = [(0, 0, 0), (0, 0, 170), (0, 170, 0), (0, 170, 170), (170, 0, 0), (170, 0, 170), (170, 85, 0), (170, 170, 170),
           (85, 85, 85), (85, 85, 255), (85, 255, 85), (85, 255, 255), (255, 85, 85), (255, 85, 255), (255, 255, 85), (255, 255, 255)]


# ===================================================================== air
def rows(X, Y):
    return Y / A


def sky(P):
    def cga(X, Y):
        y = Y / A
        return [(y < 700, 1), (y < 44, ("far", 1, 0)), (y < 22, ("wide", 1, 0)), (y < 9, ("qtr", 1, 0))]
    P.put(box(-2, -2, 322, HZ * A), cga, SKYH)


SKYH = "stag"


def sun(P, k=0):
    """Eight long rays and eight short, and they change places."""
    P.at(36, 38)
    for j in range(16):
        a, long_ = 2 * math.pi * j / 16 - math.pi / 2, (j + k) % 2 == 0
        r1 = 27.5 if long_ else 22.5
        P.put(taper((19.5 * cos(a), 19.5 * sin(a)), (r1 * cos(a), r1 * sin(a)), 2.1 if long_ else 1.6, 0.6), 3, 1, 1.0 if not P.cga else 0)
    P.put(ell(0, 0, 16), 3, 1, 1.3)
    P.at()


def cloud(P, x, line, sc, puffs, flip=False):
    P.at(x, line, sc, flip=flip)
    base = box(-200, -200, 200, 0)
    allp = join(*[ell(a, b, r, r * 0.92) for a, b, r in puffs]) & base
    P.put(allp, 3, 1, 1.3 / sc if not P.cga else 0, name="cloud")
    under = lambda X, Y: join(*[ell(a - 0.25 * r, b - 0.42 * r, r * 0.98, r * 0.86) for a, b, r in puffs]).f(X, Y) > 0                     # noqa: E731
    P.put(allp.where(under), ("row", 3, 1), "row3", clip="cloud")
    P.at()


def clouds(P):
    for q in ((176, 176, 1.2, E.BIG), (262, 128, 0.85, E.BIG, True), (122, 118, 0.75, E.SMALL), (214, 96, 0.7, E.SMALL, True), (18, 92, 0.8, E.SMALL)):
        cloud(P, *q)
    for q in ((118, 262, 0.8, E.SMALL), (212, 262, 0.9, E.SMALL), (240, 262, 0.6, E.BIG)):
        cloud(P, *q)


def farsea(P):
    """Stripes that open out toward you."""
    y0 = HZ
    P.put(box(-2, y0 * A, 322, (SEA + 1) * A), 0, 0)
    y, t = y0 + 1, 1.0
    while y < SEA:
        P.put(box(-2, y * A, 322, (y + max(1.0, 0.45 * t)) * A), 1 if y < 290 else ("row", 1, 1), 1 if y < 270 else "chk")
        y, t = y + t + 1.0, t + 0.55


def headland(P):
    edge = [(-4, 112), (16, 108), (40, 112), (70, 119), (91, 123), (97, 129), (91, 140), (94, 158), (84, 176), (88, 196), (78, 214), (82, 236), (72, 252), (78, 268), (-4, 268)]
    sh = poly(U(edge))
    P.put(sh, ("chk", 3, 2), 0.5, 1.4, name="cliff")
    # its cracks: a few long ones, that say it is tall, and the shade beside them
    cr = [[(22, 122), (30, 146), (24, 170), (31, 200), (26, 232), (30, 268)], [(52, 124), (57, 148), (50, 172), (58, 198), (51, 226), (56, 268)], [(78, 128), (72, 150), (77, 172), (68, 196), (73, 220), (64, 268)],
          [(30, 146), (44, 158), (50, 172)], [(57, 148), (68, 158), (77, 172)], [(31, 200), (44, 208), (51, 226)], [(58, 198), (66, 208), (73, 220)], [(4, 150), (14, 160), (24, 170)], [(6, 214), (16, 222), (26, 232)]]
    for q in cr:
        w = [(a + 4.4, b + 1.5) for a, b in q]
        P.put(poly(U(q + w[::-1])), 3, 1, clip="cliff")
        P.put(cap(U(q), 0.7), 0, 0, clip="cliff")
    P.put(poly(U([(88, 118), (100, 129), (94, 140), (97, 158), (87, 176), (91, 196), (81, 214), (85, 236), (75, 252), (82, 268), (66, 268), (74, 236), (70, 214), (79, 196), (76, 176), (85, 158), (82, 140)])), 2, 0.25, clip="cliff")
    turf = lambda X, Y: Y / A < 113 + 0.11 * np.clip(X, 0, 100) + 3.0 * np.sin(X * 0.55) + 2 * np.sin(X * 1.3)                               # noqa: E731
    P.put(sh.where(turf), ("chk", 0, 1), 0.25, clip="cliff")
    P.put(sh.where(lambda X, Y: turf(X, Y) & ~turf(X, Y + 1.6)), 0, 0, clip="cliff")
    # a cottage
    P.at(28, 111)
    P.put(box(-11, -10, 11, 0), 3, 1, 1.2)
    P.put(poly([(-13, -9), (-8, -17), (9, -17), (13, -9)]), 2, "row", 1.2)
    P.put(box(-7, -7, -3, -3) | box(4, -7, 8, 0), 0, 0)
    # the lighthouse
    P.at(76, 121, 0.84)
    tw = poly([(-9, 0), (-6.4, -52), (6.4, -52), (9, 0)])
    P.put(tw, 3, 1, 1.4, name="tower")
    for k in range(3):
        P.put(box(-12, -48 + 17 * k, 12, -39 + 17 * k), 2, 0, clip="tower")
    P.put(box(-2.2, -30, 1.2, -24) | box(-2.2, -9, 1.6, 0), 0, 0)
    P.put(box(-5, -66, 5, -55), 3, 1, 1.4)
    P.put(box(-1, -66, 1, -55), 0, 0)
    P.put(box(-9, -56, 9, -52), 0, 0)
    P.put(poly([(-8, -65), (0, -76), (8, -65)]), 2, "chk", 1.2)
    P.at()


def post(P):
    P.put(taper((34, 199 * A), (34, 316 * A), 7.5, 8.5), 2, 0.5, 1.4, name="post")
    P.put(box(20, 200 * A, 30.5, 320 * A), 3, 1, clip="post")
    for x in (34, 38):
        P.put(cap(U([(x, 206), (x + 0.6, 230), (x - 0.4, 262), (x, 314)]), 0.5), 0, 0, clip="post")
    P.put(ell(34, 199 * A, 8, 2.8), 3, 1, 1.2)


def rope(P):
    """The two rails of the sky: a white rope, laid."""
    for x in (8, 312):
        s = cap([(x, -4), (x, 306 * A)], 2.9)
        P.put(s, 3, 1, 1.4, name="rope")
        P.put(s.where(lambda X, Y: ((Y + 1.3 * X) % 8) < 2.6), 2, 0, clip="rope")


def pier(P):
    for nm, x, lean, r in (("pileL", 276, -1, 4.8), ("pileR", 302, 1, 5.0)):
        P.put(taper((x + lean, 170 * A), (x, 314 * A), r, r + 0.5), 2, 0.5, 1.4, name=nm)
        P.put(box(x - 9, 170 * A, x - 2, 316 * A), 3, 1, clip=nm)
        P.put(cap(U([(x + 1, 184), (x + 1.4, 300)]), 0.5), 0, 0, clip=nm)
    P.put(cap(U([(272, 266), (308, 266)]), 2.4), 2, 0.5, 1.3)
    P.at(294, 160)
    P.put(cap([(9, -54), (9, -80)], 0.9), 3, 1, 1.0)
    P.put(box(-23, -44, 28, 0), ("col", 1, 0), "col", 1.4, name="hut")
    P.put(box(-23, -44, 28, -33), 0, 0, clip="hut")
    P.put(box(-16, -31, 20, -11), 0, 0, 1.0, lc=3, lh=1)
    for cx, c, h in ((-9, 2, 0.5), (-1, 3, 1), (7, 1, "row"), (15, 3, 1)):                                                   # four cones in the window
        P.put(poly([(cx - 2.8, -20), (cx + 2.8, -20), (cx, -13)]), 2 if c != 2 else 3, "chk")
        P.put(ell(cx, -22.4, 3.4), c, h)
    P.at()
    aw = poly(U([(326, 109), (312, 110), (278, 114), (258, 126), (259, 130), (279, 124), (326, 122)]))
    P.put(aw, 3, 1, 1.5, name="awn")
    P.put(aw.where(lambda X, Y: ((X * 0.92 + 3 - 0.12 * Y) % 12) < 6), 2, "chk" if False else 0, clip="awn")
    for x in range(262, 324, 6):
        y = float(np.interp(x, [259, 279, 326], [129.6, 123.6, 121.6])) * A
        red = ((x + 3) * 0.92 + 3 - 0.12 * y) % 12 < 6
        P.put(ell(x + 3, y, 3.3, 3.4) & box(x - 1, y - 0.4, x + 7, y + 6), 2 if red else 3, 0 if red else 1, 1.0)
    P.put(cap(U([(326, 109), (312, 110), (278, 114), (258, 126)]), 1.3), 3, 1, 1.0)
    # the deck: what the ball meets is its top edge, its end and the bracket under it
    P.put(poly(U([(261, 168), (326, 168), (326, 181), (262, 181), (248, 157), (254, 158)])), 2, 0.5, 1.4, name="deck")
    P.put(poly(U([(247, 158), (326, 158), (326, 167), (252, 167)])), 3, 1, 1.4, name="plank")
    for x in range(258, 326, 11):
        P.put(box(x, 158 * A, x + 1, 167 * A), 0, 0, clip="plank")
    P.text(272, 171, "PIER 3", 3, 1, back=(0, 0))


def crab(P, k=0):
    """He is waiting. k 1: snap."""
    P.at(290, 303)
    for s in (-1, 1):
        for j in range(3):
            P.put(strand([(6 * s, 1), ((12 + 2 * j) * s, -3 + 2 * j), ((14 + 2 * j) * s, 4 + 1.2 * j)], 1.2, 0.8, 3), 2, 1)
        P.put(strand([(7 * s, -3), (14 * s, -6), (13 * s, -11)], 1.9, 2.1, 3), 2, 0.5, 1.0)
        o = 4.2 * k                                        # a claw: a round thing with a bite out of it
        P.put(ell(13 * s, -17, 5.2, 6.0) - poly([(13 * s, -15), (13 * s - 2 - o, -28), (13 * s + 2 + o, -28)]), 2, 1, 1.1)
    P.put(blob((-10, -1), (-6, -7), (0, -8), (6, -7), (10, -1), (5, 5), (-5, 5)), 2, 0.5, 1.3)
    for s in (-1, 1):
        P.put(ell(3.6 * s, -9.6, 2.7), 3, 1, 1.1)
        P.put(ell(3.6 * s - 0.6, -9.2, 1.1), 0, 0)
    P.put(cap([(-3, 1.4), (0, 0), (3, 1.4)], 0.7), 0, 0)
    P.at()


def urchin(P, x, line, r, seed):
    P.at(x, line)
    for k in range(13):
        a = 2 * math.pi * k / 13 + seed
        P.put(taper((0, 0), (r * 2.0 * cos(a), r * 2.0 * sin(a)), 1.5, 0.5), 2, 1)
    P.put(ell(0, 0, r), 2, 0, 1.0, lh=1)
    P.put(ell(-r * 0.3, -r * 0.4, 1.4), 3, 1)
    P.at()


# ===================================================================== water
def water(P):
    """Light at the top of it, and less the further down: three depths and four shafts, and then nothing, so that a ball is all there is to see."""
    P.put(box(-2, SEA * A, 322, 772), 0, 0)
    dp = lambda Y: Y / A - SEA                                                                                                # noqa: E731

    def shafts(X, Y):
        d = dp(Y)
        o = np.zeros(X.shape, int)
        for x0, w, ln in ((92, 16, 120), (128, 9, 100), (196, 18, 130), (232, 8, 90)):
            u = X - x0 - d * 0.42
            m = (u > -0.02 * d) & (u < w + 0.16 * d) & (d < ln + 10 * np.sin(X * 0.9))
            o = np.where(m, np.where(d < ln * 0.45, 2, 1), o)
        return o

    def cga(X, Y):
        d, s = dp(Y), shafts(X, Y)
        return [(d >= 0, 0), (d < 46, ("wide", 0, 1)), (s == 1, ("wide", 0, 1)), (d < 22, ("dot", 0, 1)), (s == 2, ("qtr", 0, 1)), (d < 9, ("chk", 0, 1))]

    def herc(X, Y):
        d, s = dp(Y), shafts(X, Y)
        return [(d >= 0, 0), (d < 30, "far"), (s == 1, "far"), (s == 2, "wide"), (d < 9, 0.25)]
    P.put(box(-2, SEA * A, 322, 772), cga, herc)


def rock(P, pts, seed, edge=None):
    """Wet rock: dark, its stones an outline here and there. edge: the side of it the ball meets, in a clear line."""
    sh = poly(U(pts))
    P.put(sh, 0, 0, 1.0, name="rock")
    rng = np.random.default_rng(seed)
    b = sh.box
    cs = []
    for y in np.arange(b[1], b[3], 15.0):
        for x in np.arange(b[0], b[2], 15.0):
            cs.append((x + rng.uniform(1, 14), y + rng.uniform(1, 14)))
    cs = np.array(cs)

    def cells(X, Y):
        d = np.hypot(X[..., None] - cs[:, 0], Y[..., None] - cs[:, 1])
        d.sort(axis=-1)
        return d[..., 1] - d[..., 0]

    def f(card, X, Y):
        e = cells(X, Y)
        i = np.argmin(np.hypot(X[..., None] - cs[:, 0], Y[..., None] - cs[:, 1]), -1)
        lit = (X - cs[i, 0]) * 0.6 + (Y - cs[i, 1]) < -1.5
        far = Y / A
        if card:
            return [(e > -1, 0), (lit & (e > 2.2), ("qtr", 0, 1)), (lit & (e > 2.2) & (far > 430), ("dot", 0, 1))]
        return [(e > -1, 0), (lit & (e > 2.2), 0.25), (lit & (e > 2.2) & (far > 430), "wide")]
    P.put(sh, lambda X, Y: f(1, X, Y), lambda X, Y: f(0, X, Y), clip="rock")
    if edge:
        P.put(cap(U(edge), 1.5), 1, 1, clip=None)


LW, RW = E.LEFTW, E.RIGHTW


def rocks(P):
    low = LW[:LW.index((33, 549)) + 1]
    right = RW[RW.index((296, 362)):]
    rock(P, [(-6, 303)] + low + [(33, 562), (-6, 562)], 3, low)
    rock(P, [(326, 352)] + right + [(326, 556)], 4, right)
    rock(P, [(-6, 552), (24, 552), (40, 574), (84, 574)] + E.LEDGEW[1:] + [(142, 646), (-6, 646)], 5)
    rock(P, [(192, 646)] + E.BOATW[1:3] + [(326, 604), (326, 646)], 6)
    P.put(cap(U([(97, 560)] + E.LEDGEW[2:]), 1.4), 1, 1)
    P.put(cap(U(E.BOATW[:3]), 1.4), 1, 1)


def foam(P):
    """The surface: a line of light from side to side, broken where it goes over his board."""
    P.at()
    P.put(box(12, 306.6 * A, 312, 308.4 * A).where(lambda X, Y: (np.floor(X / 3) * 7 % 11 < 8) & (np.abs(X - 160) > 84)), 3, 1)


def sand(P):
    pts = RW[:RW.index((296, 362)) + 1]
    sh = poly(U([(332, 298)] + pts + [(312, 372), (332, 376)]))
    P.put(sh, 3, 1, 1.4, name="bank")
    P.put(sh.where(lambda X, Y: Y / A > SEA + 2), ("chk", 1, 3), 0.75, clip="bank")
    P.put(sh.where(lambda X, Y: Y / A > 336), 1, 0.5, clip="bank")
    P.put(sh.where(lambda X, Y: Y / A > 352), ("chk", 0, 1), 0.25, clip="bank")
    P.put(sh.where(lambda X, Y: (Y / A < SEA + 1) & ((X * 3 + Y * 5) % 23 < 2)), 2, 0, clip="bank")
    P.put(cap(U(pts), 1.5), 3, 1)


def seabed(P):
    """Pale sand on both shelves."""
    e = [(97, 565), (106, 580), (116, 592), (126, 603)]
    for pts in ([(-6, 572), (20, 570), (50, 574), (84, 570)] + e + [(114, 607), (88, 600), (56, 603), (28, 597), (-6, 600)], [(326, 606), (290, 609), (252, 613), (222, 611), (207, 607), (204, 614), (226, 621), (262, 622), (300, 618), (326, 620)]):
        P.put(poly(curve(U(pts), 5)), ("chk", 1, 3), 0.75, 1.2, name="shelf")
        P.put(poly(curve(U(pts), 5)).where(lambda X, Y: (Y + 3 * np.sin(X / 7)) % 9 < 1.7), 1, 0.25, clip="shelf")


def kelp(P):
    for x, top, foot, c in ((24, 450, 562, 1), (36, 470, 560, 1), (47, 506, 558, 1)):
        st = [(x + 4 * math.sin((y - top) / 13), y) for y in range(top, foot, 8)]
        P.put(cap(U(st), 0.8), c, 1)
        for k, (a, b) in enumerate(st[1:]):
            s = 1 if k % 2 else -1
            P.put(blob((a, b * A), (a + 4 * s, b * A - 4.4), (a + 9 * s, b * A - 5.4), (a + 6 * s, b * A - 0.6)), c, 1 if k % 3 else 0.5)
    for x, line, h, c in ((310, 374, 24, 2),):                                 # a red coral
        for a in (-1.0, -0.45, 0.05, 0.5, 1.0):
            P.put(strand([(x, line * A), (x + h * 0.4 * a, line * A - h * 0.5), (x + h * 0.55 * a, line * A - h * (1 - 0.2 * abs(a)))], 1.7, 1.1), c, 1)
    for x, line in ((113, 596), (217, 602)):                                   # an anemone at each lip of the pit
        P.at(x, line)
        for k in range(-5, 6):
            P.put(strand([(k * 1.4, 0), (k * 2.4, -9 + abs(k) * 0.6), (k * 2.9 + (k % 2) * 1.4, -15 + abs(k) * 1.3)], 1.3, 1.0, 3), 2 if k % 2 else 3, 1 if k % 2 else 0.5)
        P.put(blob((-9, -2), (9, -2), (7, 6), (-7, 6)), 2, 0.5, 1.2)
        P.at()


RACKX = E.RACKX


def telly(P):
    for a, b in (((152, 424), (138, 409)), ((160, 424), (181, 410))):
        P.put(cap(U([a, b]), 0.6), 3, 1)
        P.put(ell(b[0], b[1] * A, 1.9), 3, 1)
    out = poly(U(E.TVW[:-1])).grow(1.0)
    P.put(out, 2, 0.5, 1.6, name="set")
    P.put(cap(U([(88, 494), (88, 432), (96, 425), (226, 425), (234, 432), (234, 494)]), 1.6), 3, 1, clip="set")
    P.put(cap(U([(88, 494), (120, 503), (161, 505), (202, 503), (234, 494)]), 1.6), 3, 1, clip="set")
    P.put(box(91, 429 * A, 231, 483.4 * A, 5), 3, 1, clip="set")
    P.put(box(93, 430.4 * A, 229, 482 * A, 4), 0, 0, clip="set")
    P.put(box(130, 498.6 * A, 192, 502.6 * A).where(lambda X, Y: np.floor(X) % 4 < 2), 0, 0, clip="set")
    for x, a in ((104, (2.4, -3.6)), (217, (-3.4, -2.4))):
        P.at(x, 490.4)
        P.put(ell(0, 0, 5.0), 3, 1, 1.2)
        P.put(cap([(0, 0), a], 0.9), 0, 0)
    P.at()


def wreck(P):
    gun = E.BOATW[2:]
    keel = [(326, 612), (290, 616), (250, 619), (222, 616), (208, 610)]
    P.put(poly(U(gun + [(326, 548.5)] + keel)), 2, 0.5, 1.6, name="boat")
    for k in range(6):
        q = [(208 + 2 * k, 606 + 1.8 * k), (228 + k, 590 + 4.6 * k), (242, 574.5 + 8.2 * k), (284, 562 + 10.2 * k), (326, 549 + 12.0 * k)]
        if k == 1:
            P.put(poly(curve(U(q), 6, False) + curve(U([(a, b - 7) for a, b in q[::-1]]), 6, False)), ("chk", 2, 3), 0.75, clip="boat")
        P.put(cap(curve(U(q), 6, False), 0.9), 0, 0, clip="boat")
    P.put(cap(U(gun + [(326, 548.5)]), 2.2), 3, 1, clip="boat")
    P.put(blob(*U([(252, 584), (261, 580), (270, 583), (275, 579), (280, 587), (274, 595), (266, 593), (257, 597), (249, 591)])), 0, 0, 1.4, lc=3, lh=1)


def pit(P):
    """The foot of the table: black, with two folds somebody might be lying in."""
    P.put(poly(U([(112, 590), (222, 590), (208, 646), (134, 646)])), 0, 0)


def eye(P, k=0):
    """What sleeps down there. k 0 shut, 1 half, 2 wide."""
    P.at(*E.EYE)
    hw, hh = 31, 15
    if k:
        op = (0, 0.5, 1.0)[k]
        up, dn = -hh * op, hh * 0.72 * op
        sh = blob((-hw, 1), (-hw * 0.6, up * 0.8), (0, up * 1.12), (hw * 0.6, up * 0.8), (hw, 1), (hw * 0.55, dn), (0, dn * 1.2), (-hw * 0.55, dn))
        P.put(sh, 3, 1, 1.6, lc=1, lh=0, name="eye")
        P.put(ell(0, -3 * op, 15), 2, 0.5, clip="eye")
        P.put(ell(0, -3 * op, 8), 0, 0, clip="eye")
        P.put(ell(-5, -3 * op - 5, 3), 3, 1, clip="eye")
    else:
        P.put(strand([(-hw, -3), (-hw * 0.5, 3), (0, 5), (hw * 0.5, 3), (hw, -3)], 1.4, 1.4), 1, 1)
        for x in (-20, -10, 0, 10, 20):
            y = 5 - 8 * (x / 31.0) ** 2
            P.put(cap([(x, y), (x * 1.12, y + 5.5)], 0.8), 1, 1)
    P.at()


# ===================================================================== the lid: the airship
def blimp(P):
    bx, by, rx, ry = 168, 36, 106, 42
    P.at(bx, by)
    for sg in (-1, 1):
        f = blob((62, 35 * sg), (76, 47 * sg), (92, 49 * sg), (108, 47 * sg), (112, 40 * sg), (106, 26 * sg), (90, 14 * sg), n=4)
        P.put(f, 3, 1, 1.5, name="vf")
        P.put(box(98, -60, 130, 60), 2, "row", clip="vf")
        P.put(cap([(98, -60), (98, 60)], 0.6), 0, 0, clip="vf")
    prof = lambda X: ry * np.sqrt(np.clip(1 - (X / rx) ** 2, 0, 1))                                                            # noqa: E731
    v = lambda X, Y: Y / np.maximum(prof(X), 1)                                                                               # noqa: E731
    body = ell(0, 0, rx, ry)
    P.put(body, 3, 1, 1.6, name="env")
    P.put(body.where(lambda X, Y: v(X, Y) > 0.70), ("chk", 3, 1), "chk", clip="env")
    P.put(body.where(lambda X, Y: (v(X, Y) > 0.50) & (v(X, Y) < 0.70)), 2, 0, clip="env")
    for g in (-0.62, -0.25, 0.14):
        P.put(body.where(lambda X, Y, g=g: (np.abs(v(X, Y) - g) * prof(X) < 0.6) & (np.abs(X) < 100)), 1, "col", clip="env")
    P.put(ell(-rx + 1, 0, 6.4, 8.4), 2, 0.5, 1.3)
    fin_ = blob((58, -7), (86, -13), (108, -15), (111, -8), (111, 9), (106, 15), (84, 11), (58, 5))
    P.put(fin_, 3, 1, 1.4, name="tf")
    P.put(box(94, -30, 140, 30), 2, "row", clip="tf")
    P.at()
    dx, dy = D1
    P.put(box(dx - 9, (dy - 7) * A, dx + 137, (dy + 55) * A, 6), 2, 0.5, 1.6, name="sign")
    P.put(box(dx - 2, (dy - 1.8) * A, dx + 130, (dy + 49.8) * A, 1), 3, 1)
    P.put(box(dx - 0.6, (dy - 0.6) * A, dx + 128.6, (dy + 48.6) * A), 0, 0)
    P.put(cap(curve(U([(59, 41), (57, 58), (60, 76), (66, 92)]), 6, False), 0.7), 3, 1, 1.0)


def bulbs(P, k=0, part="top"):
    """The lamps round the sign, two by two."""
    dx, dy = D1
    x0, y0, x1, y1 = dx - 5.5, dy - 4, dx + 133.5, dy + 52
    ring = [(x0 + (x1 - x0) * j / 16, y0) for j in range(17)] + [(x1 - (x1 - x0) * j / 16, y1) for j in range(17)]
    for j, (x, y) in enumerate(ring):
        if (y == y0) != (part == "top"):
            continue
        on = (j // 2 + (k if part == "top" or x < 214 else 0)) % 2 == 0                                                       # (the last few at the foot stand still: a fin's box is there)
        P.put(ell(round(x) + 0.5, (round(y) + 0.5) * A, 1.9), 3 if on else 0, 1 if on else 0)


def gondola(P, pose="shut"):
    """Shut, but in HANG EIGHT: then two doors hang from its belly with the light between them (open), and a ball that is in is at the window beside the pilot (in)."""
    gx, gy, _ = CIRC[("gondola", None)]
    P.at(gx, gy)
    if pose != "shut":
        for s in (-1, 1):
            P.put(poly([(5.0 * s, 7.6), (11.0 * s, 5.6), (15.6 * s, 14.2), (11.8 * s, 16.8)]), 3, 1, 1.5)
    P.put(cap([(-9, -7), (-13, -15)], 0.8) | cap([(9, -7), (13, -15)], 0.8), 0, 0)
    P.put(blob((-14, -7), (0, -9), (14, -7), (15, 0), (11, 8), (0, 11), (-11, 8), (-15, 0)), 2, 1, 1.6, name="car")
    P.put(box(-10.5, -5.4, 10.5, 2.6, 2.4), 0, 0, clip="car")
    P.put(ell(-1, 1.6, 4.6, 4.8), 3, 1, clip="car")
    P.put(ell(-1, -2.4, 5.0, 3.0), 2, 0.5, clip="car")
    for x in (-3.4, 1.4):
        P.put(ell(x, 0.6, 1.0), 0, 0)
    P.put(cap([(-15, 4.6), (15, 4.6)], 0.8), 3, 0, clip="car")
    if pose != "shut":
        P.put(poly([(-7.6, 6.0), (7.6, 6.0), (5.8, 12.0), (-5.8, 12.0)]), 0, 0, 1.0)
        P.put(poly([(-5.8, 7.4), (5.8, 7.4), (4.4, 10.8), (-4.4, 10.8)]), 3, 1)
    if pose == "in":
        P.put(ell(5.4, -1.2, 4.6, 4.6), 3, 1, 1.2, name="bb")
        P.put(ell(5.4, -1.2, 4.6, 4.6).where(lambda X, Y: np.cos(np.arctan2(Y + 1.2, X - 5.4) * 3) > 0.3), 2, 0, clip="bb")
    P.at()


# ===================================================================== him
def rail(pts, step=3.0):
    p = [np.array((a, b * A), float) for a, b in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out, at = [], []
    for i, (a, b, c, d) in enumerate(zip(p, p[1:], p[2:], p[3:])):
        n = max(2, int(np.hypot(*(c - b)) / step))
        for k in range(n):
            u = k / n
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
            at.append(i + u)
    return np.array(out + [p[-2]]), np.array(at + [len(pts) - 1.0])


def arm(P, key=None, span=(0, 99), pts=None, r=None, under=1):
    """One arm: a solid, a shade along the side away from the sun, freckles, and pale suckers along the under side. span: from its point i to its point j."""
    if key:
        pts, r0, r1, under = E.ARMS[key][:4]
    else:
        r0, r1 = r
    R, at = rail(pts)
    ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(R, axis=0).T))])
    rr = r0 + (r1 - r0) * (ln / ln[-1]) ** 0.85
    q = [k for k in range(len(R)) if span[0] <= at[k] <= span[1]]
    segs = [(R[a], R[b], rr[a], rr[b]) for a, b in zip(q, q[1:])]
    body = join(*[taper(tuple(a), tuple(b), ra, rb) for a, b, ra, rb in segs])
    P.at()
    P.put(body, 2, OCHO, 1.5, name="arm")
    # the shade: what the same arm, moved toward the sun, leaves
    lit = join(*[taper((a[0] - 2.6, a[1] - 3.4), (b[0] - 2.6, b[1] - 3.4), ra, rb) for a, b, ra, rb in segs])
    P.put(body - lit, ("chk", 2, 0), 0.25, clip="arm")
    s, n = ln[q[0]] + 3, 0
    while s < ln[q[-1]] - 1:
        k = min(len(R) - 2, int(np.searchsorted(ln, s)))
        d = R[k + 1] - R[max(0, k - 1)]
        d = d / (np.hypot(*d) or 1)
        nx, ny = -d[1] * under, d[0] * under
        rk = rr[k]
        x, y = R[k][0] + nx * rk * 0.70, R[k][1] + ny * rk * 0.70
        z = min(3.0, max(1.7, rk * 0.33))
        P.put(ell(x, y, z), 3, 1)
        if n % 3 == 1 and rk > 6:
            x, y = R[k][0] - nx * rk * 0.35, R[k][1] - ny * rk * 0.35
            P.put(ell(x, y, 2.4) - ell(x, y, 1.0), 0, 0, clip="arm")
        s += max(5.4, rk * 1.05)
        n += 1


OCHO = "chk"


def arms_far(P):
    arm(P, "left3")
    arm(P, "right3")


def arm_tip(P):
    arm(P, "left3", (7.2, 99))


def arms_behind(P):
    arm(P, "left2", (5, 10))
    arm(P, "right2", (5, 10))


def arms_mid(P):
    """In front of the posts, but for the turn that goes behind them."""
    for k in ("left2", "right2"):
        arm(P, k, (9.0, 99))
        arm(P, k, (0, 6.0))
    arm(P, "left4")
    arm(P, "right4")


def board(P):
    P.at(160, SEA)
    P.put(blob((-74, 4), (-84, 22), (-77, 29), (-62, 17), (-50, 9)), 2, 0.5, 1.4)
    hull = blob((-103, -16), (-88, 1), (-54, 13), (0, 18), (52, 14), (88, 3), (110, -20), (60, -20), (0, -20), (-60, -20))
    P.put(hull, 3, 1, 1.6, name="hull")
    P.put(hull.where(lambda X, Y: Y > 1), ("chk", 3, 1), 0.75, clip="hull")
    band = lambda a, b, c: (lambda X, Y: (np.abs(X) + c * Y > a) & (np.abs(X) + c * Y < b))                                     # noqa: E731
    for a, b in ((38, 47), (52, 55), (84, 130)):
        P.put(hull.where(band(a, b, 0.5)), 2, 0 if a != 84 else 0.5, clip="hull")
    P.put(ell(0, 9.0, 11.0, 7.6), 2, 0, clip="hull")
    P.put(ell(0, 9.0, 9.0, 6.2), 3, 1, clip="hull")
    P.put(ell(0, 6.6, 3.6, 2.7) | ell(0, 11.4, 4.2, 3.1), 0, 0, clip="hull")
    P.put(ell(0, 6.6, 1.6, 0.9) | ell(0, 11.4, 1.9, 1.2), 3, 1, clip="hull")
    deck = blob((-104, -18), (-76, -28), (-30, -32), (10, -32), (60, -29), (94, -29), (115, -29), (102, -15), (60, -6), (0, -2), (-56, -5), (-92, -13))
    P.put(deck, 3, 1, 1.5, name="deck2")
    for a, b in ((42, 51), (56, 59), (88, 130)):
        P.put(deck.where(band(a, b, 0.0)), 2, 0 if a != 88 else 0.5, clip="deck2")
    P.at()


def arms_near(P):
    arm(P, "left")
    arm(P, "right")
    P.at(160, 287)
    P.put(blob((-34, 9), (-37, -2), (-25, -14), (0, -19), (25, -14), (37, -2), (34, 9), (0, 14)), 2, OCHO, 1.5)
    P.at()


HEADSH = blob(*E.HEAD, n=4) | ell(-25, -4, 23, 22) | ell(25, -4, 23, 22)


def head(P):
    P.at(160, 262)
    P.put(HEADSH, 2, OCHO, 1.7, name="head")
    P.put(HEADSH - blob(*[(a * 0.99 - 6, b * 0.99 - 6) for a, b in E.HEAD], n=4), ("chk", 2, 0), 0.25, clip="head")
    P.put(ell(-21, -47, 13, 7.5, -24), ("chk", 2, 3), 0.75, clip="head")
    P.put(ell(-23, -49, 6.5, 3.4, -24), 3, 1, clip="head")
    for x, y, r in ((12, -52, 3.2), (24, -46, 2.4), (35, -36, 3.2), (43, -24, 2.2), (-38, -30, 2.6), (-43, -20, 2.0)):
        P.put(ell(x, y, r) - ell(x, y, r - 1.7), 0, 0, clip="head")
    P.at()


# ===================================================================== the picture
def layers():
    """The plate from the back: [(name or None, what draws it)]. What is later lies over."""
    import sprops as M
    o = [(None, f) for f in (sky,)]
    o += [("sun", lambda P, q: sun(P, int(q[1])))] + [(None, f) for f in (clouds, farsea)]
    o += [("swell", M.swell)] + [(None, f) for f in (arms_far, headland, arm_tip, arms_behind, post, pier, blimp)]
    o += [("bulbs_" + d, lambda P, q, d=d: bulbs(P, int(q[1]), d)) for d in ("top", "foot")] + [("car", gondola)]
    o += [(None, f) for f in (water, rocks, pit, seabed, wreck, sand)]
    o += [("eye", lambda P, q: eye(P, int(q[1]))), (None, kelp), (None, telly)]
    o += [(None, lambda P: [urchin(P, *q) for q in ((36, 303, 5.5, 0.1), (42, 316, 6.0, 0.5), (45, 331, 5.0, 0.9))]), ("crab", lambda P, q: crab(P, int(q[1])))]
    o += [(None, f) for f in (arms_mid, board, foam)]
    o += [("surf_" + d, lambda P, q, d=d: M.surf(P, d, q)) for d in "lmr"]
    o += [(None, f) for f in (arms_near, head)]
    o += M.standing()
    o += [(None, rope)]
    return o


def plate(card, poses=None, clip=None):
    """The whole table. poses: {a prop: the pose to have it in}, its first if it is not named. clip: only this much of it, the rest left a HOLE."""
    import sprops as M
    P = Pen(card, clip=clip)
    if not M.PROPS:
        M.records()
    first = {r["id"]: r["poses"][0] for r in M.PROPS}
    first.update(poses or {})
    for n, f in layers():
        P.at()
        f(P, first[n]) if n else f(P)
    if clip:
        return P.buf
    assert not (P.buf == HOLE).any()
    return P.buf


# ===================================================================== to look at, and to write
def pal(card, mood=0):
    return np.array([CGA_RGB[c] for c in SETS[mood][3]] if card.name == "cga" else [(0, 0, 0), (255, 255, 255)], np.uint8)


def look(card, a, z=3, mood=0):
    """A card's pixels at a tube's shape: z screen pixels a world pixel."""
    return Image.fromarray(pal(card, mood)[a]).resize((a.shape[1] // card.sx * z, int(round(a.shape[0] / card.sy * A * z))), Image.NEAREST)


def save(a, colours, path):
    im = Image.fromarray(np.ascontiguousarray(a.astype(np.uint8)), "P")
    im.putpalette([int(v) for v in np.array(colours).reshape(-1)])
    im.save(path, optimize=True, bits=1 if len(colours) == 2 else 2)


def main():
    import cast
    cast.records()
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ["plate"]:
        for cn, card in CARDS.items():
            save(plate(card), pal(card), os.path.join(OUT, "ew-%s-plate.png" % cn))
        return
    import sbuild
    sbuild.everything()


if __name__ == "__main__":
    sys.modules["scards"] = sys.modules["__main__"]        # (sprops.py and sbuild.py import this file: one copy of it)
    main()
