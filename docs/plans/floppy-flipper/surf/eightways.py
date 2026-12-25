#!/usr/bin/env python3
"""EIGHT WAYS: the second pass's take B (FLOPPY-FLIPPER-SURF.md, 13.2), a PLANNING picture, no asset pipeline.

    python3 docs/plans/floppy-flipper/surf/eightways.py [outdir]      # writes out/eightways*.{json,png}

OUT THE BACK's table, cut through the sea at line W, with an octopus lying on a surfboard in the middle of it. Four of his
arms go up into the air and four down into the sea, and every flipper is a paddle that one of them holds.
HOW IT IS PAINTED: pixel art, straight into palette indices, by the class Art (from outtheback.py): a shape (a distance
field), a ramp, a tone, a dark outline. ONLY WHAT IS SOLID HAS A DARK OUTLINE. Ocho's skin is not art but a RUN, "skin":
NP places along him x (dark, flesh, light, gleam, freckle), so waves of colour go out along all eight arms from his head.
He is laid over the finished plate last. The sprites "gone" and "nohead" are the plate WITHOUT him, moving water and all,
so that a panel can take him, or his head, away and put him somewhere else.
Places are (world x, world line); inside a figure they are true units from its own origin.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import surfkit as S  # noqa: E402

K, E, C, T = S.K, S.E, S.C, S.T
TAU, sin, cos = math.tau, math.sin, math.cos

W = 308                                                 # the waterline
HZ = 262                                                # the horizon
PL, PR, PY = 98, 222, 335                              # the main fins' pivots
BD = 9                                                  # the banner hangs this much lower than its numbers
NAME = "eightways"
SK, NP = 96, 7                                          # his skin: the first run there is; places along him from wave to wave
WAVE = 96.0                                             # true units from crest to crest

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(22, 16, 40)]),
          ("wall", [(44, 52, 78), (92, 108, 138), (148, 168, 194), (206, 222, 236), (255, 255, 255)]),
          ("skin", [(104, 46, 44), (186, 104, 74), (240, 168, 118), (255, 220, 178)]),
          ("hair", [(120, 72, 30), (188, 128, 48), (236, 190, 92), (255, 238, 164)]),
          ("fin", [(172, 78, 8), (236, 140, 12), (255, 200, 24), (255, 238, 96)]),
          ("vest", [(106, 18, 50), (184, 30, 58), (240, 66, 70), (255, 150, 136)]),
          ("oran", [(246, 112, 24)]),
          ("rock", [(46, 34, 46), (86, 64, 66), (134, 102, 88), (182, 146, 112), (222, 192, 148)]),
          ("sky", [(52, 126, 214), (92, 168, 238), (140, 204, 250), (188, 228, 254), (226, 244, 255)]),
          ("deep", [(3, 12, 38), (5, 26, 66), (6, 46, 98), (8, 72, 132), (12, 104, 160), (26, 140, 182), (66, 180, 198),
                    (126, 216, 212), (196, 246, 230)]),
          ("weed", [(14, 52, 44), (30, 96, 54), (86, 152, 58), (172, 212, 88)]),
          ("pink", [(255, 120, 150)])]
TOP = [("az", [(16, 66, 168), (26, 86, 188), (38, 106, 202)]),
       ("sun", [(255, 214, 120), (255, 244, 190)]),
       ("beak", [(224, 120, 60), (255, 170, 96)]),
       ("grass", [(116, 172, 66), (190, 220, 104)]),
       ("wood", [(74, 48, 46), (126, 86, 66), (178, 130, 92), (220, 180, 132)]),
       ("cloud", [(158, 186, 222), (192, 212, 238), (238, 246, 254)])]
LOW = [("abyss", [(1, 3, 14), (2, 7, 24), (4, 15, 40), (9, 29, 60)]),
       ("coral", [(92, 16, 70), (172, 36, 96), (240, 88, 120), (255, 168, 160)]),
       ("orange", [(150, 54, 20), (228, 104, 32), (255, 176, 84)]),
       ("viol", [(56, 28, 104), (108, 62, 168), (178, 132, 224)]),
       ("pearl", [(196, 176, 222), (240, 226, 236)])]
# ramps made of other ramps' colours
MIX = {"skyall": [("az", 0), ("az", 1), ("az", 2), ("sky", 0), ("sky", 1), ("sky", 2), ("sky", 3), ("sky", 4)],
       "skylow": [("sky", 0), ("sky", 1), ("sky", 2), ("sky", 3), ("sky", 4)],
       "cumulus": [("sky", 2), ("cloud", 0), ("cloud", 1), ("sky", 4), ("wall", 4)],
       "cumlow": [("sky", 2), ("wall", 3), ("sky", 4), ("wall", 4)],
       "cream": [("rock", 2), ("rock", 4), ("hair", 3), ("wall", 4)],
       "white": [("wall", 1), ("wall", 2), ("wall", 3), ("wall", 4)],
       "wetrock": [("ink", 0), ("rock", 0), ("wall", 0), ("rock", 1), ("rock", 2), ("rock", 3), ("rock", 4)],
       "reef": [("deep", 0), ("deep", 1), ("wall", 0), ("deep", 3), ("wall", 1), ("deep", 6)],
       "reeflow": [("abyss", 0), ("abyss", 1), ("deep", 1), ("viol", 0), ("wall", 0), ("wall", 1), ("deep", 6)],
       "sea": [("deep", 0), ("deep", 1), ("deep", 2), ("deep", 3), ("deep", 4), ("deep", 5), ("deep", 6), ("deep", 7), ("deep", 8)],
       "sealow": [("abyss", 0), ("abyss", 1), ("abyss", 2), ("deep", 1), ("deep", 2), ("deep", 3), ("deep", 4)],
       "sand": [("rock", 2), ("rock", 3), ("rock", 4), ("hair", 3), ("skin", 3)],
       "navy": [("ink", 0), ("deep", 1), ("deep", 2), ("deep", 3)],
       "teal": [("deep", 3), ("deep", 5), ("deep", 6), ("deep", 7)],
       "eyew": [("wall", 2), ("wall", 3), ("wall", 4)],
       "whale": [("ink", 0), ("deep", 0), ("deep", 1), ("wall", 0), ("deep", 3), ("wall", 1), ("wall", 2)]}


def ramp(name):
    if name in MIX:
        return np.array([E.RAMP0[n] + k for n, k in MIX[name]], np.int16)
    n = len(E.R[name])
    return np.arange(E.RAMP0[name], E.RAMP0[name] + n, dtype=np.int16)


# ================================================================= shapes: a box round it, and a distance ==
class Sh:
    def __init__(self, box, f):
        self.box, self.f = box, f

    def __or__(self, o):
        a, b = self.box, o.box
        return Sh((min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), lambda X, Y: np.minimum(self.f(X, Y), o.f(X, Y)))

    def __sub__(self, o):
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), -o.f(X, Y)))

    def __and__(self, o):
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), o.f(X, Y)))


def ell(x, y, a, b=None, rot=0.0):
    b = a if b is None else b
    r = max(a, b)
    c, s = cos(math.radians(rot)), sin(math.radians(rot))
    return Sh((x - r, y - r, x + r, y + r),
              lambda X, Y: E.sd_ell((X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c, (0, 0), a, b))


def cap(pts, r):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return Sh((min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r), lambda X, Y: E.sd_pline(X, Y, pts) - r)


def taper(a, b, ra, rb):
    r = max(ra, rb)

    def f(X, Y):
        vx, vy = b[0] - a[0], b[1] - a[1]
        t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy), 0, 1)
        return np.hypot(X - a[0] - t * vx, Y - a[1] - t * vy) - (ra + (rb - ra) * t)
    return Sh((min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r), f)


def poly(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return Sh((min(xs), min(ys), max(xs), max(ys)), lambda X, Y: E.sd_poly(X, Y, pts))


def curve(pts, n=6, closed=True):
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        g = (lambda j: pts[j % m]) if closed else (lambda j: pts[min(max(j, 0), m - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                                    + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def blob(*pts, n=6):
    return poly(curve(pts, n))


def strand(pts, r0, r1, n=6):
    """A line that tapers along a curve."""
    P = curve(pts, n, False)
    m = len(P) - 1
    s = None
    for i in range(m):
        q = taper(P[i], P[i + 1], r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m)
        s = q if s is None else s | q
    return s


def box(x0, y0, x1, y1, r=0.0):
    return Sh((x0, y0, x1, y1), lambda X, Y: E.sd_box(X, Y, x0 + r, y0 + r, x1 - r, y1 - r) - r)


# ==================================================================================== the pixel painter ==
class Art:
    """A sheet of palette indices over the world rectangle (x0, y0)-(x1, y1); 0 is clear."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.w, self.h = x0, y0, x1 - x0, y1 - y0
        self.ix = np.zeros((self.h, self.w), np.int16)
        self.names, self.touch = {}, np.zeros((self.h, self.w), bool)
        self.at(0, 0)

    def at(self, x, line, sc=1.0, rot=0.0, flip=False):
        self.o = (x, line * E.ASPECT, sc, math.radians(rot), -1 if flip else 1)
        return self

    phase = staticmethod(lambda X, Y: X * 0.0)                          # "ocho", as a ramp: where along the wave, in waves

    def light(self):
        """The way to the sun in the figure's own turn."""
        a, fl = self.o[3], self.o[4]
        c, s, (lx, ly) = cos(a), sin(a), C.LIGHT
        return (lx * c + ly * s) * fl, -lx * s + ly * c

    def world(self, b, pad):
        """The window round a box of the figure's, with its units at WORLD resolution."""
        g = self.grid(b, pad)
        if g is None:
            return None
        sl, X, Y = g
        q = lambda v: v.reshape(v.shape[0] // 2, 2, v.shape[1] // 2, 2).mean((1, 3))                        # noqa: E731
        return sl, q(X), q(Y)

    def grid(self, b, pad):
        ox, oy, sc, a, fl = self.o
        c, s = cos(a), sin(a)
        P = [(ox + sc * (fl * x * c - y * s), oy + sc * (fl * x * s + y * c)) for x in (b[0], b[2]) for y in (b[1], b[3])]
        pad += 1.5
        i0 = max(0, int(math.floor(min(p[0] for p in P) - pad)) - self.x0)
        i1 = min(self.w, int(math.ceil(max(p[0] for p in P) + pad)) - self.x0)
        j0 = max(0, int(math.floor((min(p[1] for p in P) - pad) / E.ASPECT)) - self.y0)
        j1 = min(self.h, int(math.ceil((max(p[1] for p in P) + pad) / E.ASPECT)) - self.y0)
        if i1 <= i0 or j1 <= j0:
            return None
        X, Y = np.meshgrid((np.arange(2 * i0, 2 * i1) + 0.5) / 2 + self.x0, ((np.arange(2 * j0, 2 * j1) + 0.5) / 2 + self.y0) * E.ASPECT)
        X, Y = (X - ox) / sc, (Y - oy) / sc
        return (slice(j0, j1), slice(i0, i1)), (X * c + Y * s) * fl, -X * s + Y * c

    def put(self, sh, rp, v=0.5, out=0.0, line="ink", lit=0.0, fall=6.0, dith=0.0, name=None, clip=None, under=False, mask=None):
        """Fill `sh` with ramp `rp` at tone v (0..1, or fn(X, Y) in the figure's own units). lit: how much the edge
        turned to the light is lighter and the far one darker, over `fall` units. out: a dark outline, units. dith: 0
        hard bands, 1 dithered. mask: fn(X, Y) -> bool, where it may go (true units of the figure). name: remember this shape; clip: paint only inside a remembered one."""
        g = self.grid(sh.box, out * self.o[2])
        if g is None:
            return self
        sl, X, Y = g
        d = sh.f(X, Y).astype(np.float32) * self.o[2]
        half = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2).mean((1, 3))                    # noqa: E731
        t = np.broadcast_to(np.asarray(v(X, Y) if callable(v) else v, np.float32), d.shape)
        if lit:
            gy, gx = np.gradient(d, 0.6, 0.5)
            n = np.hypot(gx, gy) + 1e-6
            lx, ly = self.light()
            t = t + lit * (gx * lx + gy * ly) / n * np.clip(1 + d / fall, 0, 1)
        skin = rp == "ocho"
        r = np.arange(4, dtype=np.int16) if skin else ramp(rp)
        m = half(E.aa(d)) > 0.5
        old = self.ix[sl]
        b = S.bayer(m.shape, (slice(sl[0].start + self.y0, None), slice(sl[1].start + self.x0, None))) - 0.5
        q = np.clip(np.floor(half(t) * (len(r) - 1) + 0.5 + b * dith), 0, len(r) - 1).astype(int)
        if skin:
            r = r[q] + SK + 5 * (np.floor(half(self.phase(X, Y)) * NP + b * 0.9).astype(int) % NP)
        else:
            r = r[q]
        ok = np.ones(m.shape, bool)
        if clip:
            for nm in clip.split("+"):
                ok &= self.names[nm][sl]
        if under:
            ok &= old == 0
        if mask:
            ok &= half(mask(X, Y).astype(np.float32)) > 0.5
        if out:
            o = (half(E.aa(d - out * self.o[2])) > 0.5) & ok
            old[o] = ramp(line)[0]
            self.touch[sl] |= o
        old[m & ok] = r[m & ok]
        self.touch[sl] |= m & ok
        if name:
            k = np.zeros(self.ix.shape, bool)
            k[sl] = m & ok
            self.names[name] = k
        return self

    def dot(self, x, y, rp, k):
        """One pixel, at figure units."""
        ox, oy, sc, a, fl = self.o
        px, py = ox + sc * (fl * x * cos(a) - y * sin(a)), (oy + sc * (fl * x * sin(a) + y * cos(a))) / E.ASPECT
        i, j = int(math.floor(px)) - self.x0, int(math.floor(py)) - self.y0
        if 0 <= i < self.w and 0 <= j < self.h:
            self.ix[j, i] = ramp(rp)[k]
            self.touch[j, i] = True

    def text(self, x, y, s, rp, k, font=None, sx=1, sy=1, centre=False):
        m = E.scale_mask(E.text_mask(s, font or E.F3), sx, sy)
        if centre:
            x -= m.shape[1] // 2
        j, i = int(y) - self.y0, int(x) - self.x0
        v = self.ix[j:j + m.shape[0], i:i + m.shape[1]]
        m = m[:v.shape[0], :v.shape[1]]
        v[m] = ramp(rp)[k]
        self.touch[j:j + m.shape[0], i:i + m.shape[1]] |= m

    def field(self, mask, rp, v, dith=1.0, sl=None):
        """Whole-sheet painting at world resolution: mask and v are arrays of the sheet's (or window's) shape."""
        r = ramp(rp)
        sl = sl or (slice(0, self.h), slice(0, self.w))
        b = S.bayer(v.shape, (slice(sl[0].start + self.y0, None), slice(sl[1].start + self.x0, None))) - 0.5
        q = np.clip(np.floor(v * (len(r) - 1) + 0.5 + b * dith), 0, len(r) - 1).astype(int)
        self.ix[sl][mask] = r[q][mask]

    def sprite(self, t, name, keep=None):
        px = self.ix.copy()
        if keep is not None:
            px[~keep] = 0
        ys, xs = np.nonzero(px)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        t.sprites[name] = dict(x=int(self.x0 + x0), y=int(self.y0 + y0), px=px[y0:y1, x0:x1].astype(np.uint8))


def facets(X, Y, cell, seed=0, sx=1.0, sy=1.0):
    """Broken rock: (a tone of its own for each lump, 0..1; how near its edge, 0 at the edge; which side of the lump, -1 lit .. 1)."""
    x, y = X / cell / sx, Y / cell / sy
    i, j = np.floor(x), np.floor(y)
    d1, d2 = np.full(X.shape, 9.0), np.full(X.shape, 9.0)
    val, side = np.zeros(X.shape), np.zeros(X.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            px = i + a + 0.5 + (S.hash2(i + a, j + b, seed) - 0.5) * 0.9
            py = j + b + 0.5 + (S.hash2(i + a, j + b, seed + 5) - 0.5) * 0.9
            d = np.hypot(x - px, y - py)
            m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d))
            val = np.where(m, S.hash2(i + a, j + b, seed + 9), val)
            side = np.where(m, (x - px) * 0.6 + (y - py) * 0.9, side)
            d1 = np.where(m, d, d1)
    return val, d2 - d1, np.clip(side * 1.6, -1, 1)


# ======================================================================================== the sky ==
def lines(a):
    return a / E.ASPECT


def paint_sky(P):
    X, Y = E.XW, E.YW
    y = lines(Y)
    v = np.clip(y / HZ, 0, 1)
    n = S.fnoise(X, Y * 2.2, 90, 5) - 0.5
    P.field(y < 200, "skyall", np.clip(0.02 + 0.92 * v ** 1.05 + 0.05 * n, 0, 1), 0.9)
    P.field((y >= 200) & (y < HZ + 6), "skylow", np.clip((0.02 + 0.92 * v ** 1.05 + 0.05 * n - 3 / 7) / (4 / 7), 0, 1), 0.9)


def cloud(P, x, line, sc, puffs, base=0.0, rp="cumulus", flip=False):
    """A cumulus: puffs (x, y, r), the far ones first; a flat, blue foot."""
    P.at(x, line, sc, flip=flip)
    for px, py, r in puffs:
        q = ell(px, py, r, r * 0.92) & box(-200, -200, 200, base)
        P.put(q, rp, lambda X, Y, r=r, py=py: 0.70 - 0.5 * np.clip((Y - py) / r, -0.5, 1) + 0.10 * (S.noise(X * sc + x, Y * sc, 7, 3) - 0.5), lit=0.42, fall=r * 0.8, dith=0.7)
    P.at(0, 0)


BIG = [(-34, -10, 14), (30, -12, 15), (-18, -24, 17), (14, -28, 19), (0, -40, 15), (-44, -4, 9), (44, -5, 10), (-26, -8, 13), (24, -7, 13), (-8, -13, 17), (9, -11, 15), (52, -2, 6)]
SMALL = [(-16, -5, 8), (14, -6, 9), (0, -11, 12), (-6, -4, 8), (8, -3, 8), (24, -2, 5)]


def paint_clouds(P):
    cloud(P, 176, 176, 1.25, BIG)
    cloud(P, 262, 128, 0.9, BIG, flip=True)
    cloud(P, 122, 122, 0.8, SMALL)
    cloud(P, 214, 92, 0.75, SMALL, flip=True)
    cloud(P, 18, 92, 0.9, SMALL)
    # the far bank along the horizon
    for q in ((112, 262, 0.8, SMALL), (206, 262, 1.0, SMALL), (236, 262, 0.7, BIG), (150, 262, 0.5, BIG), (292, 262, 0.9, SMALL)):
        cloud(P, *q, rp="cumlow")


def headland(P):
    """The cliff, and on it the lighthouse: far away, so no dark outline."""
    edge = [(-4, 112), (16, 108), (40, 112), (70, 119), (91, 123), (97, 129), (91, 140), (94, 158), (84, 176), (88, 196), (78, 214), (82, 236), (72, 252), (78, 268), (-4, 268)]
    sh = poly([(a, b * 1.2) for a, b in edge])

    def rock(X, Y):
        xx = X + 9 * np.sin(Y / 23) + 5 * np.sin(Y / 9)
        v, e, s = facets(xx, Y, 15, 4, 0.8, 2.1)
        strata = 0.10 * np.sin((Y + 5 * np.sin(X / 17)) / 4.2)
        far = np.clip((lines(Y) - 110) / 160, 0, 1)
        return 0.62 + 0.30 * (v - 0.5) - 0.24 * s + strata - 0.45 * (e < 0.10) - 0.25 * (X > 78 - 0.05 * Y) - 0.10 * far
    P.put(sh, "cliffy", rock, 0.9, line="farline", lit=0.18, fall=5, dith=0.5, name="cliff")
    # turf, hanging over the edge
    def turf(X, Y):
        lim = 112 + 0.11 * np.clip(X, 0, 100) + 5.0 * S.noise(X, X * 0, 6, 2) + 3 * S.noise(X, X * 0, 2.5, 8)
        return lines(Y) < lim + 1
    P.put(sh, "turf", lambda X, Y: 0.55 + 0.8 * (S.noise(X, Y, 5, 12) - 0.4) + 0.2 * (X < 60), clip="cliff", mask=turf, dith=0.6)
    P.put(sh, "cliffy", 0.05, clip="cliff", mask=lambda X, Y: turf(X, Y - 2.0) & ~turf(X, Y))
    # a path and a cottage
    P.at(28, 111)
    P.put(box(-11, -10, 11, 0) | poly([(-13, -9), (-8, -17), (9, -17), (13, -9)]), "white", 0.95, 0.8, line="farline", name="house")
    P.put(box(3, -10, 11, 0), "white", 0.5)
    P.put(poly([(-13, -9), (-8, -17), (9, -17), (13, -9)]), "vest", 0.62, 0.8, line="farline")
    P.put(poly([(3, -9), (5, -17), (9, -17), (13, -9)]), "vest", 0.3)
    P.put(box(-7, -7, -3, -3) | box(5, -6, 8, 0), "deep", 0.4)
    # the lighthouse
    P.at(76, 121)
    tw = poly([(-9, 0), (-6.4, -52), (6.4, -52), (9, 0)])
    P.put(tw, "white", 1.0, 0.9, line="farline", name="tower")
    for k in range(3):
        P.put(box(-12, -48 + 17 * k, 12, -39 + 17 * k), "vest", 0.62, clip="tower")
    P.put(poly([(2, 0), (2.4, -52), (8, -52), (10, 0)]), "white", 0.62, clip="tower", mask=lambda X, Y: ((Y + 48) % 17 > 9))
    P.put(poly([(2, 0), (2.4, -52), (8, -52), (10, 0)]), "vest", 0.34, clip="tower", mask=lambda X, Y: ((Y + 48) % 17 <= 9))
    P.put(box(-2.2, -30, 0.8, -25) | box(-2.2, -9, 1.2, 0), "ink", 0)
    P.put(box(-9, -55.5, 9, -52), "wall", 0.1, 0)
    P.put(box(-5, -66, 5, -55), "hair", 1.0, 0.9, line="farline", name="glass")
    P.put(box(-0.6, -66, 0.6, -55) | box(3, -66, 5, -55), "hair", 0.45, clip="glass")
    P.put(poly([(-7, -65), (0, -74), (7, -65)]), "vest", 0.5, 0.9, line="farline")
    P.put(poly([(1, -65), (0, -74), (7, -65)]), "vest", 0.25)
    P.put(cap([(0, -74), (0, -79)], 0.5), "wall", 0.2)
    P.put(cap([(-9, -58.5), (9, -58.5)], 0.4), "wall", 0.1)
    P.at(0, 0)


def rope(P, pts, r=2.7):
    """A thick white rope: a rail of this table."""
    Q = [(a, b * 1.2) for a, b in pts]
    s = cap(Q, r)

    def tw(X, Y):
        d, st, side = E.pline_stn(X, Y, Q)
        u = (st / 7.0 + side * d / (3.2 * r)) % 1.0
        return 0.92 - 0.75 * np.clip(np.abs(u - 0.5) * 2 - 0.55, 0, 1) / 0.45 - 0.35 * np.clip(-side * d / r, 0, 1)
    P.put(s, "ropey", tw, 1.1)


def plane(P):
    """The biplane, and its banner's frame: display 1 is the banner."""
    P.at(0, BD)
    P.put(cap([(238, 26 * 1.2), (252, 37 * 1.2), (262, 40 * 1.2)], 0.4) | cap([(238, 50 * 1.2), (252, 37 * 1.2)], 0.4), "ink", 0)
    s = box(97, 8 * 1.2, 239, 68 * 1.2, 2)
    wav = blob(*[(a, b * 1.2) for a, b in ((97, 9), (132, 7), (168, 9), (204, 7), (239, 9), (240, 38), (239, 67), (204, 69), (168, 67), (132, 69), (97, 67), (96, 38))])
    P.put(wav, "cream", lambda X, Y: 0.86 + 0.13 * np.sin(X / 11 + 0.6), 1.2, dith=0.5, name="cloth")
    P.put(s, "vest", 0.62, clip="cloth", mask=lambda X, Y: (np.floor((X + Y) / 7) % 2 == 0) & ((np.abs(lines(Y) - 38) > 26.4) | (np.abs(X - 168) > 66)))
    P.put(box(102.6, 12.6 * 1.2, 233.4, 63.4 * 1.2, 1), "ink", 0)
    P.put(cap([(238.5, 9 * 1.2), (238.5, 67 * 1.2)], 1.6), "wood", 0.7, 1.0, lit=0.3, fall=2)
    P.at(284, 40 + BD)
    P.put(poly([(-24, -3), (-31, -13), (-25, -13), (-15, -4)]), "vest", 0.45, 1.1, lit=0.2)                          # the tail
    P.put(cap([(-27, -1), (-17, -1)], 1.6), "vest", 0.7, 1.0)
    P.put(blob((-26, -3), (-8, -8), (8, -9), (18, -7), (20, 0), (17, 6), (4, 8), (-12, 4), (-26, 0)), "vest", 0.62, 1.2, lit=0.34, fall=6)
    P.put(cap([(-22, -1), (12, 1)], 0.9), "wall", 0.95)
    P.put(cap([(-1, 8), (-3, 14)], 0.8) | cap([(6, 8), (6, 14)], 0.8), "wall", 0.1)
    P.put(ell(1, 15, 3.6), "ink", 0)
    P.put(ell(1, 15, 1.4), "wall", 0.7)
    for x in (-6, 9):
        P.put(cap([(x, -20), (x + 2, 7)], 0.6), "wood", 0.3)
    P.put(ell(-5, -10.5, 4.4, 4.6), "skin", 0.7, 1.0, lit=0.2)                                                      # the pilot
    P.put(ell(-5.4, -12.6, 4.6, 3.4), "rock", 0.35, 0.8)
    P.put(ell(-2.6, -10.6, 1.8), "eyew", 1.0, 0.7)
    P.put(strand([(-8, -7), (-15, -9), (-21, -5), (-27, -8)], 1.7, 0.8), "hair", 1.0, 0.8)
    P.put(box(-10, -22.5, 14, -19, 1.5), "fin", 0.75, 1.1, lit=0.25, fall=2)
    P.put(box(-9, 4.6, 13, 7.6, 1.5), "fin", 0.6, 1.1, lit=0.25, fall=2)
    P.put(ell(20, -1, 2.6, 5), "wall", 0.6, 1.0, lit=0.3)
    P.at(0, 0)


def pier(P):
    """Planks, piles and a boy: solid, so outlined."""
    P.at(0, 0)
    for x, lean in ((268, -2), (296, 1)):                                                                            # the piles
        P.put(taper((x + lean, 160 * 1.2), (x, 338 * 1.2), 4.8, 5.4), "pile", lambda X, Y, x=x: 0.62 - 0.10 * (X - x) + 0.12 * np.sin(Y / 3 + S.noise(X * 2, Y / 6, 4, 3) * 6) - 0.35 * (lines(Y) > 286), 1.2, name="pile%d" % x)
        P.put(box(x - 8, 292 * 1.2, x + 8, W * 1.2 + 4), "weed", lambda X, Y: 0.2 + 0.7 * S.noise(X, Y, 3, 5), clip="pile%d" % x, mask=lambda X, Y: lines(Y) > 293 + 6 * S.noise(X, Y * 0, 3, 7))
    P.put(cap([(268, 178 * 1.2), (296, 230 * 1.2)], 1.8) | cap([(296, 178 * 1.2), (268, 230 * 1.2)], 1.8), "pile", 0.4, 1.0, name="xbr")
    P.put(cap([(262, 238 * 1.2), (302, 238 * 1.2)], 2.6), "pile", 0.55, 1.0, lit=0.25, fall=3)
    # the hut at the pier's end: ices
    P.at(292, 152)
    P.put(box(-17, -42, 24, 0), "teal", 0.62, 1.2, name="hut")
    P.put(box(-17, -42, 24, 0), "teal", 0.30, clip="hut", mask=lambda X, Y: (X + 60) % 6 < 1)
    P.put(box(-12, -31, 20, -14), "ink", 0, clip="hut")
    P.put(box(-10, -29, 18, -16), "rock", 0.15, clip="hut")
    P.put(box(-13, -15, 22, -12), "wood", 0.9, 0.8)
    for k, (cx, rp, v) in enumerate(((-4, "pink", 0), (3, "hair", 1.0), (10, "weed", 1.0))):                              # three cones in the window
        P.put(poly([(cx - 2.6, -20), (cx + 2.6, -20), (cx, -14)]), "rock", 0.75)
        P.put(ell(cx, -21.6, 3.2), rp, v)
    P.put(cap([(11, -44), (11, -72)], 0.9), "wall", 0.8, 0.9, name="flag")
    aw = poly([(-21, -31), (-16, -44), (24, -44), (26, -31)])
    P.put(aw, "wall", 1.0, 1.2, name="awn")
    P.put(aw, "vest", 0.62, clip="awn", mask=lambda X, Y: ((X + 70 + (Y + 44) * -0.30 * np.sign(3 - X)) % 11 < 5.5))
    P.put(aw, "vest", 0.2, clip="awn", mask=lambda X, Y: (Y > -33.5) & (np.floor((X + 70) / 5.5) % 2 == 0))
    P.at(0, 0)
    P.put(box(232, 151 * 1.2, 330, 160 * 1.2, 1), "wood", lambda X, Y: 0.70 + 0.35 * (S.hash2(np.floor(X / 11), 0 * X, 3) - 0.5) - 0.16 * ((lines(Y) - 151) / 9), 1.2, name="deck")
    P.put(box(232, 151 * 1.2, 330, 160 * 1.2), "wood", 0.0, clip="deck", mask=lambda X, Y: (X % 11 < 1) | (lines(Y) > 158.6))
    P.put(box(232, 151 * 1.2, 330, 152.2 * 1.2), "wood", 1.0, clip="deck")


BOY = (243, 152, 1.2)


def boy(A, mood="wait"):
    """He is fishing, and he has seen nothing. One foot has a sticking plaster on it; the other had better have a fin."""
    A.at(*BOY)
    A.put(taper((3, -3), (2, 14), 3.9, 2.6), "skin", 0.45, 1.1, lit=0.25, fall=3)
    A.put(blob((-4, 16), (1, 12), (5, 14), (4, 18), (-3, 19)), "skin", 0.62, 1.0, lit=0.2, fall=3)
    A.put(cap([(0, 14), (2.4, 16.4)], 0.8), "wall", 1.0)
    A.put(strand([(3, -3), (-4, 1), (-9, 9)], 4.2, 2.8), "skin", 0.68, 1.1, lit=0.25, fall=3)
    A.put(blob((-16, 9), (-10, 7), (-6, 9), (-8, 13), (-15, 14)), "skin", 0.85, 1.0, lit=0.2, fall=3)
    A.put(blob((-6, -7), (8, -8), (10, 1), (-1, 3), (-7, 1)), "navy", 0.9, 1.1, lit=0.2, fall=4)
    A.put(blob((-4, -22), (6, -22), (9, -8), (-4, -6)), "fin", 0.78, 1.1, lit=0.3, name="tee")
    A.put(box(-8, -17, 12, -14.5) | box(-8, -11.6, 12, -9.6), "wall", 1.0, clip="tee")
    A.put(ell(3.6, -27.4, 1.9, 2.3), "skin", 0.4, 0.8)
    A.put(ell(-0.8, -28, 6.8, 6.6), "skin", 0.74, 1.1, lit=0.25, fall=5, name="boyface")
    A.put(ell(-4.6, -25, 2.0, 1.4), "vest", 1.0, clip="boyface")
    A.put(taper((-6.6, -27.4), (-8.6, -26.4), 1.5, 1.2), "skin", 0.80, 0.7)
    if mood == "wait":
        A.put(ell(-3.9, -29, 1.7, 2.1), "eyew", 1.0)
        A.dot(-4.9, -28.6, "ink", 0)
        A.put(cap([(-5.6, -23.4), (-3, -23.0)], 0.5), "skin", 0.0)
    else:                                                                  # and now he has
        A.put(ell(-3.4, -29, 2.5, 3.0), "eyew", 1.0, 0.7)
        A.dot(-4.0, -26.6, "ink", 0)
        A.put(ell(-4.0, -23.2, 1.5, 1.9), "vest", 0.0)
    A.put(blob((-14, -31), (-6, -33.4), (-5, -40), (3, -41), (6.4, -33.4), (13, -30), (0, -29.4)), "hair", 0.8, 1.1, lit=0.3, fall=3, name="hat")
    A.put(cap([(-6, -33.6), (6, -33.6)], 1.0), "vest", 0.5, clip="hat")
    A.put(cap([(-4, -11), (-36, -33)], 0.8), "wood", 0.85, 0.8)
    A.put(cap([(1, -18), (4, -12.6), (-5, -11.4)], 2.2), "skin", 0.6, 1.0)
    A.put(cap([(1, -19), (3, -15)], 3.0), "fin", 0.66, 0.9)
    A.at(0, 0)
    x = BOY[0] - 36 * BOY[2]
    A.put(cap([(x, 119 * 1.2), (x, 134 * 1.2)], 0.28), "wall", 1.0)                                               # his line
    A.put(ell(x, 135 * 1.2, 3.4, 4.2), "vest", 0.7, 1.0, lit=0.3, fall=3)
    A.put(ell(x, 137.4 * 1.2, 3.4, 2.0) & box(x - 9, 136 * 1.2, x + 11, 143 * 1.2), "wall", 1.0)
    A.put(cap(curve([(x, 139 * 1.2), (x + 0.4, 147 * 1.2), (x - 2.6, 150 * 1.2), (x - 5.6, 147 * 1.2)], 5, False), 0.9), "wall", 0.7, 0.8)


def pelican(P):
    """On his post, of which he has a poor opinion."""
    P.at(0, 0)
    P.put(taper((33, 196 * 1.2), (33, 316 * 1.2), 7.5, 8.5), "pile", lambda X, Y: 0.66 - 0.07 * (X - 33) + 0.14 * np.sin(X * 2.1 + S.noise(X * 2, Y / 7, 4, 3) * 5), 1.3, name="post")
    P.put(ell(33, 196 * 1.2, 8, 2.8), "pile", 0.95, 1.2)
    P.put(ell(33, 196 * 1.2, 4.6, 1.4), "pile", 0.6)
    P.put(box(20, 214 * 1.2, 46, 219 * 1.2), "ropey", lambda X, Y: 0.9 - 0.6 * ((X * 0.6 + Y) % 3.4 < 1.0), clip="post")
    P.at(34, 194)
    for x in (-6, 5):                                                                                               # orange feet, webbed: fins, more or less
        P.put(poly([(x - 1, -4), (x + 1.5, -4), (x + 8, 3), (x - 5, 3)]), "fin", 0.45, 1.1, lit=0.2)
    P.put(blob((-26, 2), (-18, -14), (-6, -10), (-10, -2)), "white", 0.6, 1.2)                                        # tail
    P.put(blob((-19, -10), (-17, -30), (-4, -40), (10, -38), (16, -24), (12, -7), (0, -2), (-12, -3)), "white", 0.97, 1.3, lit=0.14, fall=9, name="body")
    P.put(blob((0, 0), (14, -6), (18, -24), (12, -20), (4, -9)), "white", 0.6, clip="body")
    P.put(blob((-20, -9), (-19, -28), (-8, -36), (3, -30), (5, -18), (-6, -8), (-20, 0)), "white", 0.72, 1.1, lit=0.2, fall=6, name="wing")
    for k in range(4):
        P.put(strand([(-4 + 2.4 * k, -30 + 3.6 * k), (-9 + 1.4 * k, -18 + 2 * k), (-19, -8 + 2.2 * k)], 1.0, 0.8), "wall", 0.25 if k else 0.5, clip="wing")
    P.put(blob((-20, -8), (-12, -13), (-6, -8), (-19, 1)), "wall", 0.0, clip="wing")
    neck = strand([(6, -30), (15, -42), (10, -54), (15, -62)], 7.0, 5.6)
    P.put(neck, "white", 0.95, 1.2, lit=0.18, fall=6, name="neck")
    P.put(strand([(12, -30), (20, -43), (15, -54), (20, -60)], 2.6, 2.0), "white", 0.62, clip="neck")
    P.put(ell(17, -48, 10, 9.6), "white", 1.0, 1.2, lit=0.18, fall=7, name="head")
    P.put(blob((9, -55), (2, -62), (7, -61), (6, -66), (13, -57)), "hair", 0.75, 1.0)
    P.put(ell(21, -47.4, 4.6, 3.6), "beak", 1.0, clip="head")
    P.put(ell(19.6, -49.4, 3.2), "eyew", 1.0, 0.7)
    P.put(ell(20.6, -48.8, 1.6), "ink", 0)
    P.put(box(15, -54, 25, -50.4), "white", 0.66, clip="head", mask=lambda X, Y: np.hypot(X - 19.6, Y + 49.4) < 4.2)
    P.put(cap([(16, -50.2), (23.6, -50.2)], 0.6), "ink", 0)
    P.put(blob((24, -47), (34, -40), (52, -24), (62, -17), (50, -15), (36, -19), (26, -30), (22, -40)), "beak", lambda X, Y: 0.9 - 0.02 * (Y + 40) - 0.4 * (np.abs((X + Y) % 8 - 4) < 0.6), 1.2, lit=0.2, name="pouch")
    P.put(blob((22, -51), (30, -47), (48, -31), (63, -18), (65, -13.6), (60, -15), (44, -26), (24, -43)), "fin", 0.72, 1.2, lit=0.3, fall=3, name="bill")
    P.put(ell(63, -15.6, 2.6, 2.2), "vest", 0.6, clip="bill")
    P.at(0, 0)


def gull(A, wing, x=0, line=0):
    """A gull seen from below and before, gliding: wing -1 (down) .. 1 (up)."""
    A.at(x, line)
    for s in (-1, 1):
        t = -8 * wing
        A.put(blob((3 * s, -3), (12 * s, -6 + t * 0.7), (20 * s, -4 + t), (31 * s, 2 + t * 1.5), (33 * s, 4 + t * 1.5), (20 * s, 4 + t * 0.9), (9 * s, 4 + t * 0.2), (3 * s, 4)), "white", 1.0 if s < 0 else 0.70, 1.2, lit=0.12, name="w")
        A.put(blob((24 * s, -4 + t * 1.2), (36 * s, 0 + t * 1.6), (35 * s, 8 + t * 1.5), (26 * s, 4 + t * 1.2)), "wall", 0.0, clip="w")
        A.put(blob((8 * s, 1 + t * 0.2), (22 * s, 1 + t), (25 * s, 6 + t), (8 * s, 6)), "wall", 0.5, clip="w")
    A.put(blob((-5, 6), (0, 3), (5, 6), (4, 13), (-4, 13)), "white", 0.65, 1.1)
    A.put(ell(0, 2, 6, 8.6), "white", 1.0, 1.2, lit=0.2, fall=5)
    A.put(ell(0, -6, 5.0, 4.6), "white", 1.0, 1.2, lit=0.15)
    A.put(poly([(-2.4, -5), (2.4, -5), (0, 0.6)]), "fin", 0.45, 0.8)
    A.dot(-3, -6.6, "ink", 0)
    A.dot(2.6, -6.6, "ink", 0)


def perched(A, x, line, k=0):
    """A gull who has found somewhere to stand."""
    A.at(x, line)
    for q in (-2, 3):
        A.put(cap([(q, -6), (q, 0)], 0.7), "fin", 0.45, 0.6)
        A.put(cap([(q - 3, 0), (q + 1, 0)], 0.8), "fin", 0.45, 0.6)
    A.put(blob((-9, -17), (-3, -21), (8, -17), (19, -9), (10, -6), (-2, -5), (-9, -10)), "white", 1.0, 1.2, lit=0.15, fall=5)

# ==================================================================================== under the water ==
def wallx(y, side):
    if side < 0:
        a = np.interp(y, [296, 306, 330, 352, 380, 424, 470, 520, 552, 580, 606, 625, 641], [30, 43, 46, 36, 20, 11, 10, 14, 24, 46, 76, 100, 118])
        return a + 5 * (S.noise(y * 1.2, y * 0, 13, 3) - 0.5) + 3 * (S.noise(y * 1.2, y * 0, 5, 7) - 0.5)
    a = np.interp(y, [306, 330, 352, 380, 424, 470, 500, 530, 556, 580, 606, 625, 641], [281, 283, 294, 306, 311, 311, 306, 300, 292, 276, 250, 232, 218])
    return a - 5 * (S.noise(y * 1.2, y * 0, 13, 13) - 0.5) - 3 * (S.noise(y * 1.2, y * 0, 5, 17) - 0.5)


def reef_walls(P):
    ys = np.arange(298, 642, 2.0)
    for side in (-1, 1):
        xs = wallx(ys, side)
        ed = -6 if side < 0 else 326
        ok = ys >= (298 if side < 0 else 304)
        sh = poly([(ed, ys[ok][0] * 1.2)] + [(float(a), b * 1.2) for a, b in zip(xs[ok], ys[ok])] + [(ed, 641 * 1.2)])

        def tone(X, Y, hi=0.0):
            v, e, s = facets(X + 6 * np.sin(Y / 19), Y, 17, 21, 1.0, 0.8)
            v2, e2, s2 = facets(X, Y, 6, 5)
            return 0.52 + 0.24 * (v - 0.5) - 0.26 * s - 0.10 * s2 - 0.35 * (e < 0.10) + hi
        mix = lambda X, Y: S.hash2(np.floor(X), np.floor(Y / 1.2), 6)                                               # noqa: E731
        P.put(sh, "wetrock", tone, 1.4, lit=0.30, fall=5, dith=0.5)
        P.put(sh, "reef", tone, 0, lit=0.30, fall=5, dith=0.5, mask=lambda X, Y: lines(Y) > 316 + 40 * mix(X, Y))
        P.put(sh, "reeflow", lambda X, Y: tone(X, Y, 0.10 - 0.36 * np.clip((lines(Y) - 540) / 100, 0, 1)), 0, lit=0.28, fall=5, dith=0.5, mask=lambda X, Y: lines(Y) >= 424)


def sandbank(P):
    """The shore side of the neck: a bar of sand the piles stand in, a bucket, and a crab who is waiting."""
    P.at(0, 0)
    sh = blob(*[(a, b * 1.2) for a, b in ((332, 296), (312, 299), (294, 303), (280, 311), (270, 322), (268, 332), (276, 341), (292, 349), (306, 360), (332, 372))])

    def tone(X, Y):
        l_ = lines(Y)
        rip = 0.10 * np.sin((l_ * 1.6 + X * 0.35 + 5 * S.noise(X, Y, 17, 3)) * 0.9)
        return 0.80 + rip + 0.24 * (S.fnoise(X, Y, 9, 4) - 0.5) - 0.5 * np.clip((l_ - 316) / 34, 0, 1)
    P.put(sh, "sand", tone, 1.4, lit=0.22, fall=6, dith=0.6, name="bank")
    P.put(sh, "wetsand", lambda X, Y: 1.0 - 0.75 * np.clip((lines(Y) - W) / 52, 0, 1) ** 0.8 + 0.12 * (S.fnoise(X, Y, 7, 4) - 0.5) + 0.05 * np.sin((lines(Y) * 1.6 + X * 0.35) * 0.9), clip="bank", dith=0.9, lit=0.12, fall=5,
          mask=lambda X, Y: lines(Y) > W + 2)
    P.at(312, 302)
    P.put(poly([(-6, -13), (6, -13), (4.4, 0), (-4.4, 0)]), "fin", 0.75, 1.1, lit=0.25)
    P.put(ell(0, -13, 6, 1.6), "fin", 0.2, 0.8)
    P.at(0, 0)


def crab(A, x, line, snap):
    """He bursts beach balls."""
    A.at(x, line)
    for s in (-1, 1):
        for k in range(3):
            A.put(strand([(6 * s, 1), ((12 + 2 * k) * s, -3 + 2 * k), ((14 + 2 * k) * s, 4 + 1.2 * k)], 1.1, 0.7, 3), "vest", 0.4, 0.7)
        A.put(strand([(7 * s, -3), (14 * s, -7), (13 * s, -13)], 1.6, 1.8, 3), "vest", 0.55, 0.9)
        o = 0.5 + 0.9 * snap
        A.put(blob((11 * s, -12), (9 * s - o * s, -19), (12 * s, -23), (12.6 * s, -17)) | blob((13 * s, -12), (18 * s + o * s, -18), (16 * s, -23), (13.6 * s, -17)), "vest", 0.72, 1.0, lit=0.25, fall=3)
    A.put(blob((-9, -1), (-6, -6), (0, -7.4), (6, -6), (9, -1), (5, 4), (-5, 4)), "vest", 0.66, 1.2, lit=0.35, fall=5)
    for s in (-1, 1):
        A.put(cap([(2.6 * s, -6), (3 * s, -10)], 0.6), "vest", 0.4, 0.6)
        A.put(ell(3 * s, -11, 2.0), "eyew", 1.0, 0.7)
        A.dot(3 * s - 0.6, -11, "ink", 0)
    A.put(cap([(-3, 0.6), (0, -0.4), (3, 0.6)], 0.5), "vest", 0.0)


def urchin(P, x, line, r, seed=0):
    P.at(x, line)
    s = None
    for k in range(17):
        a = TAU * k / 17 + float(S.hash2(k, seed)) * 0.2
        q = taper((0, 0), (r * 1.9 * cos(a), r * 1.9 * sin(a)), 1.3, 0.35)
        s = q if s is None else s | q
    P.put(s, "urch", 0.45, 0.8)
    P.put(ell(0, 0, r), "urch", 0.55, 0.6, lit=0.5, fall=r)
    P.put(ell(-r * 0.3, -r * 0.4, 1.0), "pink", 0)
    P.at(0, 0)


def coral_fan(P, x, line, h, rp="coral", v=0.6, seed=1, lean=0, out=0.9, depth=4):
    """Branching coral."""
    P.at(x, line)
    segs = []

    def grow(px, py, a, ln, r, k):
        qx, qy = px + ln * sin(a), py - ln * cos(a)
        segs.append(taper((px, py), (qx, qy), r, max(0.9, r * 0.8)))
        if k:
            n = 2 + (S.hash2(px * 3.1, py * 1.7, seed) > 0.6)
            for i in range(int(n)):
                j = (i - (n - 1) / 2) * 0.80 + (float(S.hash2(qx, i + qy, seed)) - 0.5) * 0.4
                grow(qx, qy, a + j, ln * 0.80, max(0.9, r * 0.74), k - 1)
    grow(0, 0, lean, h * 0.30, h * 0.05 + 0.9, depth - 1)
    s = segs[0]
    for q in segs[1:]:
        s = s | q
    P.put(s, rp, lambda X, Y: v + 0.35 * np.clip(-Y / h, 0, 1) - 0.1, out, lit=0.25, fall=3)
    P.at(0, 0)


def brain(P, x, line, r, rp, v=0.55, seed=0):
    """A dome of brain coral."""
    P.at(x, line)

    def tone(X, Y):
        d1, d2 = S.cells(X + 40, Y * 1.2 + 90, 5.0, seed)
        return v + 0.16 * np.cos(d1 * 9) - 0.25 * (Y + r * 0.5) / r
    P.put(ell(0, 0, r, r * 0.8) & box(-r, -r, r, r * 0.35), rp, tone, 1.1, lit=0.35, fall=r * 0.7)
    P.at(0, 0)


def shelves(P):
    """Sand lies on what steps the walls have: pale, and the light finds it."""
    P.at(0, 0)
    for pts in (((-4, 560), (20, 566), (48, 577), (82, 585), (112, 596), (128, 603), (118, 609), (92, 604), (60, 599), (30, 592), (-4, 588)),
                ((324, 566), (300, 572), (274, 579), (246, 586), (222, 594), (208, 601), (220, 606), (248, 602), (276, 596), (324, 592))):
        sh = blob(*[(a, b * 1.2) for a, b in pts])
        P.put(sh, "bluesand", lambda X, Y: 0.60 + 0.4 * (S.fnoise(X, Y, 11, 4) - 0.5) + 0.08 * np.sin(X / 2.6 + Y / 3) - 0.5 * np.clip((np.abs(X - 160) < 60) * (1 - np.abs(X - 160) / 60) * 1.2, 0, 1),
              1.3, lit=0.25, fall=6, dith=0.7)


def sponge(P, x, line, rp, n=4, h=26, seed=1):
    """Tube sponges."""
    for k in range(n):
        a = (k - (n - 1) / 2)
        q = h * (0.65 + 0.45 * float(S.hash2(k, seed)))
        P.at(x, line)
        P.put(taper((a * 4, 2), (a * 7.4, -q), 3.2, 4.4), rp, 0.55, 1.1, lit=0.35, fall=4)
        P.put(ell(a * 7.4, -q - 1.6, 3.4, 1.8), rp, 0.0)
    P.at(0, 0)


def telly(P):
    """Display 2's cabinet: a set off a boat, hung from fishing floats."""
    P.at(0, 0)
    for a, b in (((88, 432), (76, 409)), ((250, 432), (262, 407))):
        P.put(cap([(a[0], a[1] * 1.2), (b[0], b[1] * 1.2)], 0.7), "ropey", 0.7, 0.8)
    for x, l, r in ((76, 402, 9), (262, 400, 9.6)):
        P.at(x, l)
        P.put(ell(0, 0, r), "glassy", 0.45, 1.2, lit=0.4, fall=8, name="fl")
        P.put(cap([(-r, -3), (r, 4)], 0.5) | cap([(-r, 5), (r, -5)], 0.5) | cap([(-3, -r), (3, r)], 0.5), "ropey", 0.6, clip="fl")
        P.put(ell(-3, -3.6, 2.2, 1.6), "wall", 1.0, clip="fl")
    P.at(0, 0)
    P.put(cap([(150, 428 * 1.2), (132, 408 * 1.2)], 0.7) | cap([(158, 428 * 1.2), (184, 410 * 1.2)], 0.7), "wall", 0.6, 0.8)                                        # its aerial
    for x, l in ((132, 408), (184, 410)):
        P.put(ell(x, l * 1.2, 1.8), "wall", 0.8, 0.8)
    P.put(blob((140, 430 * 1.2), (146, 425 * 1.2), (162, 425 * 1.2), (168, 430 * 1.2)), "wall", 0.2, 1.0, lit=0.3)
    P.put(box(84, 426 * 1.2, 254, 486 * 1.2, 7), "tele", lambda X, Y: 0.62 + 0.18 * np.sin((Y + 3 * np.sin(X / 23) + 4 * S.noise(X / 6, Y, 5, 9)) / 1.9), 1.5, lit=0.35, fall=4, name="set")
    P.put(box(90, 429.4 * 1.2, 230, 482.6 * 1.2, 6), "ink", 0, clip="set")
    P.put(box(91.4, 430.4 * 1.2, 228.6, 481.6 * 1.2, 5) - box(94.6, 431.4 * 1.2, 225.4, 480.6 * 1.2, 2), "wall", 0.45, clip="set", lit=0.35, fall=1.5)
    for l in (441, 456):
        P.at(242, l)
        P.put(ell(0, 0, 6.4), "wall", 0.4, 1.1, lit=0.5, fall=4)
        P.put(cap([(0, 0), (2.4, -4)] if l < 450 else [(0, 0), (-3.4, -3)], 0.9), "ink", 0)
    P.at(0, 0)
    P.put(box(234, 466 * 1.2, 251, 480 * 1.2), "ink", 0, clip="set", mask=lambda X, Y: (np.floor(Y) % 3 == 0))
    for x0, n, sd in ((86, 9, 2), (200, 6, 5), (246, 5, 8)):                                                        # weed on its lid
        for k in range(n):
            x = x0 + k * 2.6
            h = 6 + 9 * float(S.hash2(k, x0, sd))
            P.put(strand([(x, 427 * 1.2), (x + 2, 427 * 1.2 - h * 0.5), (x - 1.5, 427 * 1.2 - h)], 1.2, 0.5), "weed", 0.35 + 0.5 * float(S.hash2(x, k, 3)), 0.6)
    # legs, splayed; and the surf log hangs beneath
    for a, b in (((104, 487), (98, 499)), ((234, 487), (241, 499))):
        P.put(taper((a[0], a[1] * 1.2), (b[0], b[1] * 1.2), 2.6, 1.5), "tele", 0.5, 1.1, lit=0.3)


RACKX = [107, 126, 145, 164, 183, 202]
RACK = ["blue", "redwhite", "green", "orange", "paddle", "duck"]
FINBITS = ("..####..", "..#..#..", "..####..", ".######.", ".######.", "########", "########", "########", "##.##.##")
PADBITS = ("..####..", "...##...", "...##...", "...##...", "..####..", ".######.", ".######.", ".######.", "..####..")


def rack(P):
    """What he is still short of: six burnt shapes on a plank, a lamp each."""
    P.at(0, 0)
    for x in (112, 200):
        P.put(cap([(x, 487 * 1.2), (x, 498 * 1.2)], 0.6), "ropey", 0.6, 0.7)
    P.put(blob(*[(a, b * 1.2) for a, b in ((94, 500), (112, 496), (156, 497), (198, 495), (214, 500), (213, 516), (196, 520), (152, 518), (110, 521), (93, 515))]), "tele",
          lambda X, Y: 0.45 + 0.25 * np.sin((Y + 5 * S.noise(X / 7, Y, 5, 2)) / 1.4), 1.3, lit=0.3, fall=3)
    for x in RACKX:
        P.put(ell(x + 0.5, 508.2 * 1.2, 8.8), "rock", 0.10, 0.9)


def rack_lamps(t):
    on = [(96, 190, 255), (255, 92, 92), (150, 240, 90), (255, 150, 50), (240, 196, 110), (255, 248, 200)]
    i = t.lamprun("fins", 6, on, off=[K.lerp((62, 46, 58), c, 0.22) for c in on], ms=420, pattern=[[1.0 if k < n else 0.0 for k in range(6)] for n in (0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 0, 6, 0, 6, 6, 6)])
    for k, nm in enumerate(RACK):
        g = np.array([[c == "1" or c == "#" for c in r] for r in (PADBITS if nm == "paddle" else FINBITS)])
        y, x = 508 - 4, RACKX[k] - 3
        t.lab[y:y + 9, x:x + 8][g] = i + k


def wreck(P):
    """Half a rowing boat, on the shelf. Somebody's swimming things went down with it."""
    P.at(268, 588, rot=-9)
    P.put(blob((-46, -4), (-30, -23), (0, -27), (40, -31), (62, -34), (62, 14), (20, 16), (-20, 14)), "tele", lambda X, Y: 0.46 + 0.35 * (S.noise(X / 7, Y + X * 0.05, 2.2, 6) - 0.5) - 0.006 * (Y + 10), 1.4, name="boat")
    for k, y in enumerate((-27, -18, -9, 0, 9)):                                                                  # strakes
        P.put(cap([(-50, y + 9.5), (0, y + 2), (64, y - 2)], 0.8), "ink", 0, clip="boat")
        P.put(cap([(-50, y + 11.4), (0, y + 3.9), (64, y - 0.1)], 0.7), "tele", 0.85, clip="boat")
    P.put(cap(curve([(-46, -4), (-30, -23), (0, -27.4), (40, -31), (62, -34)], 5, False), 2.0), "tele", 0.92, 1.0, lit=0.3, fall=2)
    P.put(blob((-16, -17), (-8, -20), (-2, -15), (3, -17), (6, -8), (1, -2), (-5, -4), (-12, 0), (-19, -7)), "ink", 0, 0, name="hole")
    P.put(ell(-7, -8, 9), "abyss", 0.6, clip="hole")
    for a, b in (((18, -22), (17, -8)), ((40, -26), (39, -12))):
        P.put(cap([a, b], 1.0), "ink", 0, clip="boat")
    P.at(0, 0)


def clam(A, gape):
    """The giant clam: gape 0 shut .. 1 open, a pearl in the violet."""
    A.at(74, 566)
    wd, n = 40, 5

    def zig(x):
        return 5.2 * np.cos(np.clip(x / wd, -1, 1) * math.pi * n) * np.clip(1.15 - np.abs(x / wd), 0, 1)

    def shell(k):
        """k -1 the upper valve, 1 the lower: its rim is the zigzag, its back a scalloped bow."""
        def f(X, Y):
            u = np.clip(X / wd, -1, 1)
            back = 21 * np.clip(1 - u * u, 0, 1) ** 0.5 * (1 + 0.10 * np.cos(u * math.pi * n)) + 1
            d1 = (Y * k - back) * 0.8
            d2 = (zig(X) - Y) * k * 0.72
            return np.maximum(np.maximum(d1, d2), np.abs(X) - wd)
        return Sh((-wd - 2, -30, wd + 2, 30), f)

    def ribs(k, v):
        def f(X, Y):
            u = X / wd / np.clip(1.12 - 0.014 * np.abs(Y), 0.6, 1.2)
            return v + 0.30 * np.cos(u * math.pi * n) * k * -1 - 0.010 * Y + 0.10 * np.sin(np.hypot(X, Y * 1.6) / 1.7) - 0.18 * (u > 0.45)
        return f
    if not gape:
        A.put(shell(1), "shell", ribs(1, 0.42), 1.4, lit=0.22, fall=5, dith=0.4)
        A.put(shell(-1), "shell", ribs(-1, 0.60), 1.4, lit=0.30, fall=6, dith=0.4)
        return
    # open: the upper valve stands up behind, and shows its lining
    h, m = 41 * gape + 3, 7

    def fan(X, Y):
        a = np.arctan2(-(Y - 6) * 40 / h, X)
        r = np.hypot(X, (Y - 6) * 40 / h)
        return np.maximum((r - 38 - 3.4 * np.cos(a * 2 * m - math.pi)) * min(1, h / 40), Y - 8)

    def lining(X, Y):
        a = np.arctan2(-(Y - 6) * 40 / h, X)
        r = np.hypot(X, (Y - 6) * 40 / h)
        return 0.16 + 0.60 * np.clip(r / 38, 0, 1) - 0.20 * np.cos(a * 2 * m) + 0.10 * (X < 0) - 0.35 * np.clip((r - 33) / 3, 0, 1) * 0
    f = Sh((-46, -h - 8, 46, 10), fan)
    A.put(f, "shell", 0.75, 1.4, name="fan", lit=0.35, fall=3)
    A.put(Sh(f.box, lambda X, Y: fan(X, Y) + 3.0), "nacre", lining, clip="fan", dith=0.5)
    A.put(cap([(-34, 1), (34, 1)], 7.5), "viol", 0.0, clip=None, mask=lambda X, Y: Y < 6)
    z = [(x, float(zig(x)) * 0.7 - 2.5) for x in np.linspace(-35, 35, 36)]
    A.put(cap(z, 5.2), "viol", 0.5, 1.0, lit=0.4, fall=4)
    A.put(cap([(a, b - 3) for a, b in z], 1.0), "viol", 1.0)
    if gape > 0.6:
        A.put(ell(0, -13.5, 9.2), "pearl", 0.75, 1.2, lit=0.9, fall=9)
        A.put(ell(-3.2, -17, 2.4), "wall", 1.0)
        A.put(ell(3, -9.6, 3.4, 2.4), "coral", 1.0)
    A.put(shell(1), "shell", ribs(1, 0.42), 1.4, lit=0.22, fall=5, dith=0.4)


CAVE = (296, 543)


def moray(A, k):
    """His cave in the right-hand wall; k: how far he is out of it, 0..3."""
    for x, l, r in ((CAVE[0], CAVE[1], 16),):
        A.at(x, l)
        A.put(ell(0, 0, r, r * 0.95), "abyss", 0.0, 1.0, line="viol")
        A.put(ell(0, 0, r, r * 0.95) - ell(1.4, 2, r, r * 0.95), "reeflow", 0.55)
    if k:
        A.at(*CAVE)
        L = [0, 9, 20, 27][k]
        neck = strand([(4, 1), (-L * 0.45, 3), (-L * 0.8, -2), (-L, -4)], 8.4, 7.0)
        A.put(neck, "eel", 0.55, 1.3, lit=0.32, fall=8, name="eel")
        for q in range(9):
            A.put(ell(-L * 0.9 + q * 5.0, -2 + 4.4 * sin(q * 2.2), 1.4), "eel", 0.12, clip="eel")
        A.o = (CAVE[0] - L, CAVE[1] * 1.2 - 4, 1.0, 0.0, 1)
        op = k == 3
        A.put(blob((8, 8), (-4, 9 + 3 * op), (-16, 6 + 5 * op), (-15, 3 + 3 * op), (0, 1)), "eel", 0.4, 1.2, lit=0.2)
        if op:
            A.put(poly([(-15, 0), (4, 0), (0, 5), (-14, 7)]), "vest", 0.2)
        A.put(blob((9, -8), (0, -10), (-9, -8), (-19, -3), (-19, 1), (-8, 3), (8, 4)), "eel", 0.62, 1.2, lit=0.3, fall=6)
        for q in range(4):
            A.put(poly([(-17 + 4 * q, 0.5), (-14.6 + 4 * q, 0.5), (-15.6 + 4 * q, 3.6)]), "wall", 1.0)
        A.put(ell(-7, -5, 3.4), "fin", 1.0, 0.9)
        A.put(ell(-8, -4.8, 1.3, 1.7), "ink", 0)
        A.put(box(-11, -9.4, -3, -6.2), "eel", 0.4, clip=None, mask=lambda X, Y: np.hypot(X + 7, Y + 5) < 3.9)
        A.dot(-17.4, -2.6, "ink", 0)


def anemone(A, x, line, r, rp, ph, seed=0):
    """Tentacles that sway; ph 0..1."""
    A.at(x, line)
    A.put(blob((-r * 0.7, 0), (r * 0.7, 0), (r * 0.9, r * 0.8), (-r * 0.9, r * 0.8)), rp, 0.2, 1.1, lit=0.2)
    for row, m in ((0, 7), (1, 8)):
        for i in range(m):
            a = (i + 0.5 * row) / (m - 1) * 2 - 1 if m > 1 else 0
            a = max(-1.05, min(1.05, a))
            sway = 2.6 * sin(TAU * (ph + 0.13 * i))
            h = r * (1.25 - 0.5 * a * a) * (1 - 0.32 * row)
            bx, tx = a * r * 0.62, a * r * 1.25 + sway
            A.put(strand([(bx, 1 + 2 * row), ((bx + tx) / 2 + a * 2, -h * 0.55), (tx, -h)], 2.0, 1.5, 4), rp, 0.42 + 0.22 * row, 0.8, lit=0.25, fall=3)
            A.put(ell(tx, -h, 1.9), rp, 1.0)


def kelp(A, ph, xs, foot, tops):
    for j, (x, h) in enumerate(zip(xs, tops)):
        A.at(x, foot)
        n = int(h / 12)
        pt = [(5.5 * sin(TAU * (ph - k * 0.16 + j * 0.3)) * (k / n) ** 0.7 + k * 0.4, -12 * k) for k in range(n + 1)]
        A.put(strand(pt, 1.7, 0.9, 3), "weed", 0.33, 0.8)
        for k in range(1, n + 1):
            s = 1 if (k + j) % 2 else -1
            px, py = pt[k]
            dr = 2.4 * sin(TAU * (ph - k * 0.16 - 0.1 + j * 0.3))
            A.put(blob((px, py), (px + s * 6, py - 5), (px + s * 13 + dr, py - 5 + s * dr * 0.4), (px + s * 7, py + 0.5)), "weed", 0.5 + 0.12 * ((k * 7 + j) % 3), 0.8, lit=0.3, fall=3)
            A.put(ell(px + s * 1.6, py, 1.7), "weed", 1.0)


def whale_lids(A, k):
    """The eye in the dark. k 0 shut .. 4 wide open, looking up."""
    A.at(170, 610)
    op = [0, 0.30, 0.5, 0.82, 1.0][k]
    hw, hh = 34, 15
    if op:
        up, dn = -hh * op, hh * 0.72 * op
        sh = blob((-hw, 1), (-hw * 0.6, up * 0.8), (0, up * 1.12), (hw * 0.6, up * 0.8), (hw, 1), (hw * 0.55, dn), (0, dn * 1.2), (-hw * 0.55, dn))
        A.put(sh, "ink", 0, 1.4, line="abyss", name="eye")
        A.put(sh, "gold", 0.35, clip="eye")
        g = -3.0 * op
        A.put(ell(0, g, 17), "eyeb", 0.35, clip="eye")
        A.put(ell(0, g, 17), "eyeb", lambda X, Y: 0.62 + 0.38 * np.cos(np.arctan2(Y - g, X) * 14) * (np.hypot(X, Y - g) > 8), clip="eye")
        A.put(ell(0, g, 7.8), "ink", 0, clip="eye")
        A.put(ell(-5, g - 5.4, 3.0, 2.4), "wall", 1.0, clip="eye")
        A.put(ell(4.4, g + 4.6, 1.5), "wall", 0.5, clip="eye")
        A.put(strand([(-hw, 1), (-hw * 0.6, up * 0.8), (0, up * 1.12), (hw * 0.6, up * 0.8), (hw, 1)], 1.6, 1.6), "abyss", 1.0)
    else:
        A.put(strand([(-hw, -1), (-hw * 0.5, 4), (0, 5.6), (hw * 0.5, 4), (hw, -1)], 1.5, 1.5), "ink", 0)
        A.put(strand([(-hw, -3.5), (-hw * 0.5, 1.6), (0, 3.2), (hw * 0.5, 1.6), (hw, -3.5)], 0.9, 0.9), "abyss", 1.0)


def deep_whale(P):
    """He lies across the whole foot of the table; one takes him for the dark."""
    P.at(170, 610)
    sh = blob((-190, 40), (-120, 2), (-60, -26), (0, -34), (70, -28), (130, 0), (190, 40), (0, 70))

    def tone(X, Y):
        wr = 0.10 * np.cos((np.hypot(X / 1.7, Y - 2) - 20) / 1.9) * (np.hypot(X / 1.7, Y) > 21) * (np.hypot(X / 1.7, Y) < 42)
        return 0.56 + 1.5 * wr + 0.3 * (S.fnoise(X + 200, Y, 14, 6) - 0.5) - 0.006 * np.abs(X)
    P.put(sh, "whalelow", tone, 0, lit=0.3, fall=9, dith=0.7, mask=lambda X, Y: ~P_solid(P, X + 170, Y + 610 * 1.2))
    for x, y, r in ((-44, -14, 3.4), (-52, -9, 2.6), (-38, -21, 2.4), (52, -13, 3.2), (60, -6, 2.4), (45, -20, 2.2), (-61, -2, 2.2)):
        P.put(ell(x, y, r), "reeflow", 0.62, 0.8, line="abyss")
        P.put(ell(x, y, r * 0.45), "abyss", 0)
    P.at(0, 0)


def P_solid(P, X, Y):
    j = np.clip((Y / 1.2).astype(int), 0, 639)
    i = np.clip(X.astype(int), 0, 319)
    return P.touch[j, i]



def fish(A, x, y, sc=1.0, face=-1, rp="silver", v=0.7, rot=0):
    o = A.o
    A.o = (o[0] + x, o[1] + y, sc, math.radians(rot), face * -1)
    A.put(poly([(5, 0), (10, -3.6), (8.6, 0), (10, 3.6)]), rp, v - 0.2, 0.7)
    A.put(blob((-7, 0), (-3, -3.2), (3, -2.6), (6.4, 0), (3, 2.6), (-3, 3.2)), rp, v, 0.8, lit=0.45, fall=3)
    A.dot(-4.4, -0.6, "ink", 0)
    A.o = o


def shoal(A, face, k):
    A.at(60, 40)
    for j in range(17):
        a, r = j * 2.4, 5.6 * math.sqrt(j)
        x, y = r * cos(a) * 1.75 + 2 * sin(k * 2 + j), r * sin(a) * 0.95 + 1.6 * cos(k * 2 + j * 1.3)
        fish(A, x, y, 0.92, face, "silver", 0.45 + 0.5 * ((j + 2 * k) % 4 == 0) + 0.12 * (j % 2), 7 * sin(j + k * 2))


def bubble(A, r):
    A.at(10, 10)
    A.put(ell(0, 0, r) - ell(0, 0, r - 1.2), "deep", 0.92)
    A.put(ell(-r * 0.35, -r * 0.35, max(0.8, r * 0.24)), "wall", 1.0)


def ring(A, k):
    """What a bobbing ball does to the surface."""
    A.at(30, 12)
    a = 13 + 3.5 * k
    A.put(ell(0, 0, a, 3.6 + 0.6 * k) - ell(0, 0.4, a - 2.4, 2.0 + 0.6 * k), "white", 1.0)
    A.put(ell(0, 0, a - 5, 1.6), "deep", 0.95)


# =================================================================================== the storyboard's help ==
def along(names, pts, loop, step=0.14, ox=0, oy=0):
    """A thing that moves along [(dx, dy, sec) ...] while its poses `names` take turns: cast entries."""
    out, k = [], 0
    while k * step < loop - 1e-6:
        a = k * step
        q = [p for p in pts if p[2] <= a + 1e-6][-1]
        n = next((p for p in pts if p[2] > a + 1e-6), q)
        f = 0 if n is q else (a - q[2]) / (n[2] - q[2])
        out.append((names[k % len(names)], round(q[0] + (n[0] - q[0]) * f + ox), round(q[1] + (n[1] - q[1]) * f + oy), round(a, 3), round(min(loop, a + step), 3)))
        k += 1
    return out


# ============================================================================================== his skin ==
SKIN = {  # dark, flesh, light, gleam
    "calm": [(118, 26, 40), (204, 66, 38), (246, 124, 58), (255, 184, 116)],
    "cream": [(186, 92, 50), (250, 178, 100), (255, 222, 160), (255, 246, 216)],
    "blush": [(150, 18, 72), (236, 54, 98), (255, 124, 146), (255, 206, 204)],
    "white": [(116, 122, 166), (188, 196, 222), (238, 242, 250), (255, 255, 255)],
    "dark": [(52, 12, 34), (104, 26, 38), (156, 48, 42), (206, 96, 62)],
    "ochre": [(124, 66, 20), (214, 142, 36), (252, 202, 84), (255, 240, 170)],
    "night": [(40, 18, 74), (90, 46, 120), (150, 92, 164), (214, 168, 220)],
    "sandy": [(120, 88, 72), (178, 142, 108), (214, 182, 140), (240, 218, 180)]}


def skin(mood):
    """fn(p, k): p = 0..1 the place in the wave now passing, k = 0..3 a tone, 4 a freckle."""
    def fn(p, k):
        g = lambda m, q=k: SKIN[m][min(q, 3)] if q < 4 else K.lerp(SKIN[m][0], SKIN[m][1], 0.35)               # noqa: E731
        w = 0.5 + 0.5 * cos(TAU * p)
        if mood == "calm":
            return K.lerp(g("calm"), g("cream"), 0.34 * max(0, w * 1.7 - 0.7))
        if mood == "blush":
            c = K.lerp(g("calm"), g("blush"), min(1, 1.5 * w))
            return K.lerp(c, (255, 240, 220), 0.7 * max(0, w * 4 - 3.0)) if k < 4 else K.lerp(c, (255, 226, 160), 0.6)
        if mood == "white":
            return K.lerp(g("white"), g("night"), 0.22 * (1 - w)) if k < 4 else (134, 146, 196)
        if mood == "hunt":
            q = p % 1
            c = g("cream") if q < 0.30 else g("dark") if q > 0.44 else g("calm")
            return c if k < 4 else (255, 132, 24)
        if mood == "rings":
            c = K.lerp(g("ochre"), g("calm"), 0.55 * w)
            return c if k < 4 else K.lerp((24, 70, 200), (120, 244, 255), min(1, 1.6 * w))
        if mood == "night":
            c = K.lerp(g("night"), (120, 120, 240), 0.22 * w)
            return c if k < 4 else K.lerp((60, 80, 190), (120, 250, 240), min(1, 1.6 * w))
        c = K.lerp(g("sandy"), g("calm"), 0.12 * w)                       # hiding: he is the cliff
        return c
    return fn


def skin_frames(mood, frames=14):
    fn = skin(mood)
    return [[tuple(fn(((q + 0.5) / NP - f / frames) % 1, k)) for q in range(NP) for k in range(5)] for f in range(frames)]


# ============================================================================================== his arms ==
def rail(pts, step=3.0):
    """A smooth line through (x, line) points: true units, evenly dense."""
    Q = [np.array(E.T(p)) for p in pts]
    Q = [2 * Q[0] - Q[1]] + Q + [2 * Q[-1] - Q[-2]]
    out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        n = max(2, int(np.hypot(*(c - b)) / step))
        for k in range(n):
            u = k / n
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out.append(Q[-2])
    return np.array(out)


def nearest(X, Y, P):
    """The nearest point of the line P: distance, arc length there, side (+1 right of the way), the way, the whole length."""
    best = np.full(X.shape, 1e9)
    s, sd, ux, uy = np.zeros(X.shape), np.ones(X.shape), np.zeros(X.shape), np.zeros(X.shape)
    acc = 0.0
    for a, b in zip(P, P[1:]):
        v = b - a
        ln = float(np.hypot(*v)) or 1e-6
        f = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / (ln * ln), 0, 1)
        d = np.hypot(X - a[0] - f * v[0], Y - a[1] - f * v[1])
        m = d < best
        best = np.where(m, d, best)
        s = np.where(m, acc + f * ln, s)
        sd = np.where(m, np.where(-(X - a[0]) * v[1] + (Y - a[1]) * v[0] >= 0, 1.0, -1.0), sd)
        ux, uy = np.where(m, v[0] / ln, ux), np.where(m, v[1] / ln, uy)
        acc += ln
    return best, s, sd, ux, uy, acc


LIT = (-0.50, -0.62, 0.60)                                                # toward the sun


def arm(A, pts, r0, r1, s0=0.0, under=1, behind=(), power=0.85, root=0.0, shade=True, net=False, span=None):
    """One arm, in whole pixels: rounded, freckled, wet, its suckers along the side `under` (+1 right of the way out).
    behind: [(names, f0, f1)]: between those parts of its length it passes behind these remembered shapes of the plate.
    span: only what lies between these two lengths along it, in true units."""
    P = rail(pts)
    xs, ys = P[:, 0], P[:, 1] / E.ASPECT
    pad = max(r0, r1) + 6
    i0, i1 = max(A.x0, int(xs.min() - pad)), min(A.x0 + A.w, int(xs.max() + pad) + 1)
    j0, j1 = max(A.y0, int(ys.min() - pad)), min(A.y0 + A.h, int(ys.max() + pad) + 1)
    if i1 <= i0 or j1 <= j0:
        return P
    X, Y = np.meshgrid(np.arange(i0, i1) + 0.5, (np.arange(j0, j1) + 0.5) * E.ASPECT)
    sl = (slice(j0 - A.y0, j1 - A.y0), slice(i0 - A.x0, i1 - A.x0))
    v = A.ix[sl]
    Q, off = P, 0.0
    if span:
        at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        m = (at >= span[0]) & (at <= span[1])
        Q, off = P[m], float(at[m][0])
    d, s, side, ux, uy, L = nearest(X, Y, Q)
    cut = np.zeros(X.shape, bool)
    if span:                                                              # no round end where it only goes on out of sight
        cut = ((s <= 1e-6) & (span[0] > 0)) | ((s >= L - 1e-4) & (span[1] < at[-1]))
        s, L = s + off, float(at[-1])
    r = r0 + (r1 - r0) * np.clip(s / L, 0, 1) ** power
    free = (s >= root) & ~cut
    for names, f0, f1 in behind:
        for nm in names.split("+"):
            free &= ~(PLATE.names[nm][j0:j1, i0:i1] & (s / L >= f0) & (s / L < f1))
    if shade:                                                             # his shade on another arm of his own
        dd, ss, *_ = nearest(X - 2.4, Y - 3.6, P)
        q = (dd < r0 + (r1 - r0) * np.clip(ss / L, 0, 1) ** power) & free & (v >= SK) & ((v - SK) % 5 < 4) & ((v - SK) % 5 > 0)
        v[q] -= 1
    u = np.clip(d / r, 0, 1)
    nx, ny = -uy * side * u, ux * side * u
    l_ = nx * LIT[0] + ny * LIT[1] + np.sqrt(np.clip(1 - u * u, 0, 1)) * LIT[2]
    body = d < r
    b = S.bayer(X.shape, (slice(j0, j1), slice(i0, i1))) - 0.5
    tone = np.clip(0.12 + 1.02 * l_, 0, 1)
    if net:                                                               # under water the sun comes in threads
        dp = Y - W * 1.2
        tone = np.where(dp > 0, tone - 0.10 + 0.42 * (S.caustic(X, Y, 15, 5) > 0.42) * np.clip(1 - dp / 170, 0, 1) * (l_ > 0.25), tone)
    k = np.clip(np.floor(tone * 4 + b * 0.5), 0, 3).astype(int)
    q = side * d * under
    pit = np.maximum(10.0, r * 2.3)
    for row, off in ((-0.42, 0.0), (0.02, 0.5)):                           # freckles: rings, two rows, by turns
        c = (np.floor(s / pit - off) + 0.5 + off) * pit
        h = S.hash2(np.floor(s / pit - off), 3 + 7 * off + s0, 4)
        rr = np.hypot(s - c, q - row * r)
        big = np.clip(r * 0.34, 1.3, 3.8) * (0.35 + 0.8 * h)
        k = np.where(body & (rr < big) & ((rr > big - 1.5) | (big < 2.0)) & (h > 0.30) & (r > 3), 4, k)
    ph = np.floor((s + s0) / WAVE * NP + b * 0.9).astype(int) % NP

    def wp(m, c):
        m = m & free
        v[m] = np.broadcast_to(np.asarray(c), v.shape)[m]
        A.touch[sl] |= m
    a_ = lambda n, i: ramp(n)[i]                                          # noqa: E731
    wp(d < r + 1.25, a_("ink", 0))
    strip = body & (q > r * 0.52)                                          # the pale underside, and the suckers along it
    wp(body & ~strip, SK + ph * 5 + k)
    wp(strip, np.where(tone > 0.40, a_("vest", 3), a_("vest", 1)))
    sp = np.maximum(4.2, r * 1.06)
    pr = np.arange(0, L + 1, 0.5)                                          # they sit closer as he thins
    rr_ = r0 + (r1 - r0) * np.clip(pr / L, 0, 1) ** power
    cnt = np.concatenate([[0], np.cumsum(0.5 / np.maximum(4.2, rr_ * 1.06))])[:-1]
    f = np.interp(s, pr, cnt)
    c = s + (np.floor(f) + 0.5 - f) * sp
    rad = np.clip(sp * 0.36, 1.4, 3.6)
    rr = np.hypot(s - c, q - r * 0.80)
    wp((rr < rad + 0.9) & (d < r + 1.5) & (q > 0) & (s > root + 1), np.where(d > r - 0.4, a_("ink", 0), a_("vest", 1)))
    wp((rr < rad) & (d < r + 0.6) & (q > 0) & (s > root + 1), np.where((l_ < 0.45) & (rr > rad - 1.1) & (r > 5.5), a_("skin", 2), a_("skin", 3)))
    wp((np.hypot(s - c - 0.3, q - r * 0.80 - 0.3) < rad * 0.45) & (r > 5.0), a_("vest", 2))
    wp(body & (l_ > 0.93) & (S.noise(s, s * 0 + L, 9, 2) > 0.45) & (q < r * 0.36) & (r > 3.5), a_("hair", 3))       # wet: a broken line of light
    return P


# =============================================================================================== his head ==
HEAD = [(0, -66), (24, -63), (43, -50), (52, -30), (50, -10), (47, 8), (52, 24), (42, 34), (0, 37), (-42, 34), (-52, 24), (-47, 8), (-50, -10), (-52, -30), (-43, -50), (-24, -63)]
EX, REX, REY = 25.0, 18.5, 17.0


def head(A, soft=1.0):
    """The big soft head and the two bulges his eyes sit in; the origin is between his eyes, true units."""
    sl, X, Y = A.world((-62, -74, 62, 46), 3)
    dome = E.sd_poly(X, Y, curve(HEAD, 4))
    brow = [E.sd_ell(X, Y, (g * EX, -4), REX + 5.5, REY + 6.0) for g in (-1, 1)]
    k = np.clip(6 - np.abs(np.minimum(*brow) - dome), 0, 9)
    d = np.minimum(dome, np.minimum(*brow)) - k * k / 24
    z = A.o[2]
    f = np.clip(-dome / 40, 0, 1)
    hz = 40 * np.sqrt(f * (2 - f))
    for b in brow:
        q = np.clip(-b / 14, 0, 1)
        hz = np.maximum(hz, 16 + 26 * np.sqrt(q * (2 - q)) * (b < 0)) * 0.6 + (hz + 10 * q) * 0.4
    for _ in range(3):
        hz = (hz + np.roll(hz, 1, 0) + np.roll(hz, -1, 0) + np.roll(hz, 1, 1) + np.roll(hz, -1, 1)) / 5
    a, fl = A.o[3], A.o[4]
    gy, gx = np.gradient(hz, E.ASPECT / z, 1.0 / z)                       # in the picture, so the sun stands still when he turns over
    l_ = (-gx * LIT[0] - gy * LIT[1] + 0.85) / np.sqrt(gx * gx + gy * gy + 1.0)
    tone = np.clip(0.16 + 0.70 * l_ * soft - 0.003 * np.clip(Y - 6, 0, 60), 0, 1)
    tone = np.maximum(tone, 0.30 + 0.10 * (X < 0) + 0.2 * np.clip((-dome - 8) / 10, 0, 1) - 0.4 * np.clip((dome + 7) / 5, 0, 1))      # the sand throws some light back up
    b = S.bayer(X.shape, (slice(sl[0].start + A.y0, None), slice(sl[1].start + A.x0, None))) - 0.5
    kk = np.clip(np.floor(tone * 4 + b * 0.75), 0, 3).astype(int)
    for x, y, r in ((2, -50, 5.0), (-14, -52, 3.0), (17, -48, 3.6), (-4, -38, 2.4), (9, -36, 1.8), (-32, -41, 3.2), (35, -38, 3.4), (-43, -27, 2.4), (45, -24, 2.6), (-24, -31, 1.8), (26, -29, 1.8), (0, -26, 1.8),
                    (-41, 24, 3.0), (42, 23, 2.6), (-47, 14, 1.8), (46, 13, 1.8)):
        rr = np.hypot(X - x, Y - y)
        kk = np.where((rr < r) & ((rr > r - 1.6) | (r < 2)), 4, kk)
    ph = np.floor(np.hypot(X * 0.95, Y + 56) / WAVE * NP + b * 0.9).astype(int) % NP
    v, tc = A.ix[sl], A.touch[sl]
    v[d < 1.4 / z] = ramp("ink")[0]
    tc |= d < 1.4 / z
    m = d < 0
    v[m] = (SK + ph * 5 + kk)[m]
    g = (np.abs(np.hypot(X / 1.12 + 2, Y + 14) - 38.0) < 1.1 / z) & (X < -10) & (X > -33) & (Y < -30) & (S.noise(X, Y, 5, 1) > 0.25) & m & (abs(a) < 1)
    v[g] = ramp("hair")[3]


def below(fn, b=(-70, -70, 70, 70)):
    """A half plane: y greater than fn(x)."""
    return Sh(b, lambda X, Y: fn(X) - Y)


def above(fn, b=(-70, -70, 70, 70)):
    return Sh(b, lambda X, Y: Y - fn(X))


def face(A, gaze=(0, 0), lid=0.34, slant=0.10, mouth="wry", small=1.0, low=0.0, eyes=(1, 1), blush=0):
    """His eyes and his mouth. gaze: true units; lid: how far down, 0..1; slant > 0 is cross, < 0 is sorry; low: the lower lid."""
    A.phase = lambda X, Y: np.hypot(X * 0.95, Y + 56) / WAVE
    if blush:
        for g in (-1, 1):
            A.put(ell(39 * g, 21, 8.5, 5), "vest", 0.72, dith=0)
            A.put(ell(38 * g, 20, 5, 2.6), "vest", 1.0, dith=0)
    for g, op in zip((-1, 1), eyes):
        e = ell(g * EX, -1, REX, REY)
        A.put(e, "eyew", 1.0, 1.5, name="eye")
        lt = lid if op else 1.05
        ly = lambda X, g=g, lt=lt: -1 - REY + 2 * REY * lt - slant * (X - g * EX) * g - 0.012 * (X - g * EX) ** 2 * (lt < 0.9) + 1.0       # noqa: E731
        A.put(e & below(lambda X: 9 - 0.030 * (X - g * EX + 5) ** 2 + 4), "eyew", 0.45, clip="eye")
        gx, gy = g * EX + gaze[0], -1 + gaze[1]
        A.put(ell(gx, gy, 11.0 * small), "ink", 0, clip="eye")
        A.put(ell(gx, gy, 9.6 * small), "fin", 0.30, clip="eye")
        A.put(ell(gx, gy + 1.8 * small, 8.4 * small, 7.4 * small), "fin", 0.66, clip="eye")
        A.put(ell(gx, gy + 5.0 * small, 5.6 * small, 3.0 * small), "fin", 1.0, clip="eye")
        A.put(cap([(gx - 4.2 * small, gy), (gx + 4.2 * small, gy)], 3.0 * small), "ink", 0, clip="eye")              # an octopus's pupil: a bar
        A.put(ell(gx - 4.4, gy - 4.8, 2.7, 2.4), "wall", 1.0, clip="eye")
        A.put(ell(gx + 5.0, gy + 4.2, 1.2), "wall", 1.0, clip="eye")
        A.put(e & above(lambda X, ly=ly: ly(X) + 4.0), "eyew", 0.0, clip="eye", mask=lambda X, Y, ly=ly, gx=gx, gy=gy: np.hypot(X - gx, Y - gy) > 11 * small)
        A.put(e & above(lambda X, ly=ly: ly(X) + 1.5), "ink", 0, clip="eye")
        A.put(e & above(ly), "ocho", lambda X, Y, g=g: 0.52 - 0.012 * (X - g * EX) - 0.012 * (Y + 10), clip="eye", dith=0.6)
        if lt > 0.2:
            A.put(e & Sh((-70, -70, 70, 70), lambda X, Y, ly=ly: np.abs(Y - ly(X) + 4.8) - 0.7), "ocho", 0.0, clip="eye")
        if low:
            l2 = lambda X, g=g: -1 + REY - 2 * REY * low + 0.014 * (X - g * EX) ** 2                                 # noqa: E731
            A.put(e & below(lambda X, l2=l2: l2(X) - 1.5), "ink", 0, clip="eye")
            A.put(e & below(l2), "ocho", 0.5, clip="eye")
    my = 24.0
    if mouth == "wry":
        A.put(strand([(-13, my + 2.5), (-5, my + 4.0), (5, my + 2.4), (13, my - 2.6)], 1.0, 1.2), "ink", 0)
        A.put(cap([(12, my - 4.4), (15.4, my - 1.4)], 0.9), "ink", 0)
    elif mouth == "smile":
        A.put(strand([(-14, my - 2.4), (-7, my + 2.6), (0, my + 4), (7, my + 2.6), (14, my - 2.4)], 1.1, 1.1), "ink", 0)
        for g in (-1, 1):
            A.put(cap([(12.6 * g, my - 3.8), (15.6 * g, my - 1.6)], 0.9), "ink", 0)
    elif mouth == "grin":
        A.put(blob((-21, my - 6), (-10, my - 3.4), (0, my - 2.6), (10, my - 3.4), (21, my - 6), (16, my + 6), (6, my + 11), (-6, my + 11), (-16, my + 6)), "vest", 0.0, 1.5, name="mouth")
        A.put(blob((-21, my - 6), (-10, my - 3.4), (0, my - 2.6), (10, my - 3.4), (21, my - 6), (17, my + 0.4), (0, my + 2.0), (-17, my + 0.4)), "wall", 1.0, clip="mouth")
        A.put(ell(2, my + 11, 10, 5.4), "vest", 0.72, clip="mouth")
    elif mouth == "o":
        A.put(ell(0, my + 2, 6.6, 7.0), "vest", 0.0, 1.4)
        A.put(ell(0, my + 6, 4, 2.6), "vest", 0.6)
    elif mouth == "whistle":                                                # nothing to see here
        A.put(ell(5, my, 6.2, 5.4), "ocho", 0.72, 1.2, lit=0.2)
        A.put(ell(5.6, my, 2.4, 2.2), "ink", 0)
    elif mouth == "grit":
        A.put(blob((-15, my - 3), (0, my - 4.4), (15, my - 3), (15, my + 5), (0, my + 5.6), (-15, my + 5)), "wall", 1.0, 1.5, name="mouth")
        for x in (-10, -5, 0, 5, 10):
            A.put(box(x - 0.45, my - 6, x + 0.45, my + 7), "wall", 0.2, clip="mouth")
        A.put(box(-17, my + 0.4, 17, my + 1.3), "wall", 0.2, clip="mouth")
    elif mouth == "puff":                                                   # holding a breath he does not need
        A.put(cap([(-4, my + 1), (4, my + 1)], 1.2), "ink", 0)
        for g in (-1, 1):
            A.put(strand([(6 * g, my - 3), (8.6 * g, my + 1), (6 * g, my + 5)], 0.8, 0.8), "ocho", 0.0)
    A.phase = Art.phase


FACES = dict(calm=dict(gaze=(-1, 2), lid=0.42, slant=0.05), bob=dict(gaze=(1, 6), lid=0.42, slant=0.0), up=dict(gaze=(0, -5), lid=0.14, slant=-0.06, mouth="smile"),
             left=dict(gaze=(-6.5, 1), lid=0.34), right=dict(gaze=(6.5, 1), lid=0.34), upleft=dict(gaze=(-6, -5), lid=0.18, slant=0.0, mouth="smile"), upright=dict(gaze=(6, -5), lid=0.18, slant=0.0, mouth="smile"),
             downleft=dict(gaze=(-5, 6), lid=0.36, slant=0.08, mouth="smile"), downright=dict(gaze=(5, 6), lid=0.36, slant=0.08, mouth="smile"),
             innocent=dict(gaze=(-7, -5), lid=0.20, slant=-0.16, mouth="whistle"), sly=dict(gaze=(6.5, -3), lid=0.46, slant=0.26, mouth="smile"),
             blush=dict(gaze=(-2, 4), lid=0.40, slant=-0.22, mouth="smile", low=0.12, blush=1), fright=dict(gaze=(0, -2), lid=-0.05, slant=-0.10, mouth="o", small=0.62),
             grin=dict(gaze=(3, 1), lid=0.10, slant=-0.05, mouth="grin"), grit=dict(gaze=(5, 3), lid=0.30, slant=0.30, mouth="grit", low=0.10))
HY = 262                                                                  # the line between his eyes, on the board



# ================================================================================================= fins ==
def peer(A):
    """And further still: all the way down past the side of the telly, because it has been gone rather a long time."""
    A.phase = lambda X, Y: np.hypot(X, Y) / WAVE
    A.at(44, 440)
    A.put(blob((-26, 34), (-22, 4), (0, -30), (40, -60), (76, -40), (52, -10), (38, 12), (34, 34)), "ocho", lambda X, Y: 0.55 - 0.006 * X - 0.10 * np.cos((Y - 0.5 * X) / 4.2), 1.3, lit=0.35, fall=9, dith=0.8)
    A.phase = Art.phase
    A.at(43, 484, 0.80, 170)
    head(A)
    face(A, gaze=(-7, -5), lid=0.10, slant=-0.16, mouth="grit")
    A.at(0, 0)


MIX.update({"blue": [("deep", 2), ("sky", 0), ("sky", 1), ("sky", 3)], "oranf": [("fin", 0), ("oran", 0), ("oran", 0), ("fin", 1), ("hair", 2)],
            "whitef": [("wall", 2), ("wall", 3), ("wall", 4)], "paddle": [("skin", 0), ("skin", 1), ("hair", 1), ("hair", 2), ("hair", 3)], "greenf": [("weed", 0), ("weed", 1), ("weed", 2), ("weed", 3)]})
LOOK = {"yellow": ("fin", 0.70, ("fin", 0.0), ("wall", 0.08)), "blue": ("blue", 0.55, ("blue", 0.0), ("fin", 0.8)), "green": ("greenf", 0.66, ("greenf", 0.0), ("ink", 0.0)),
        "orange": ("oranf", 0.42, ("fin", 0.0), ("deep", 0.28)), "redwhite": ("whitef", 0.9, ("vest", 0.62), ("wall", 0.02)), "duck": ("whitef", 0.9, ("sky", 0.0), ("vest", 0.62))}


COIL = [(4.5, -8.5), (8.5, -12.6), (11.2, -7), (12.2, 5), (14.6, 11.4), (17.2, 5), (18.6, -7), (22, -13.4), (27.5, -14.4), (30, -10.2), (26.8, -8.4)]


def finart(A, look, x, line, ang, sc=1.0, grip=True, L=44.0, ph=0.0, foot=False, come=None, under=1, r0=6.8, net=False):
    """A paddle at (x, line), its blade toward `ang` (0 right, 90 down): foot pocket, ribs, a blade that spreads to a scalloped tip.
    grip: the arm that holds it ends round the pocket. come: that arm's own points, so that its last bit is painted again without a join."""
    keep = A.o
    left = cos(math.radians(ang)) < 0
    A.at(x, line, sc, ang - 180 if left else ang, left)
    A.phase = lambda X, Y: ph + X / WAVE
    if grip:                                                              # the arm's own tip, a turn and a half round the pocket: over, behind, over, and out
        ox, oy, _, a_, fl = A.o
        out = lambda s, y: (ox + sc * (fl * s * cos(a_) - y * sin(a_)), (oy + sc * (fl * s * sin(a_) + y * cos(a_))) / E.ASPECT)     # noqa: E731
        g = -3 if look == "paddle" else 0
        tail = rail(come)[::-1]                                           # the arm as it is painted, its last bit again: so there is no join
        far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(tail, axis=0).T))])
        tail = [(float(q[0]), float(q[1]) / E.ASPECT) for q in [tail[int(np.abs(far - m).argmin())] for m in (16, 12, 8, 4)]]
        way = tail + [(x, line)] + [out(q + g, y) for q, y in COIL]
        P = rail(way)
        at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        a1, a2 = [float(at[np.hypot(P[:, 0] - q[0], P[:, 1] - q[1] * E.ASPECT).argmin()]) for q in (out(COIL[1][0] + g, COIL[1][1]), out(COIL[4][0] + g, COIL[4][1]))]
        spans = {1: (a1 - 7, a2 + 7), 2: (0, a1), 3: (a2, 999)}
        front = lambda k: arm(A, way, r0 * sc, 1.2 * sc, ph * WAVE, under, power=0.8, root=5.0 if k == 2 else 0, shade=False, net=net, span=spans[k])      # noqa: E731
        front(1)
    if look == "paddle":
        A.put(cap([(-15, 0), (24, 0)], 2.5), "paddle", 0.55, 1.2, lit=0.45, fall=3)
        A.put(cap([(-16, -3.6), (-16, 3.6)], 2.6), "paddle", 0.55, 1.2, lit=0.4, fall=3)
        A.put(blob((17, -2), (24, -7.4), (34, -10.4), (44, -9), (49, -3.5), (49, 3.5), (44, 9), (34, 10.4), (24, 7.4), (17, 2)), "paddle", 0.62, 1.3, lit=0.34, fall=5, name="fin")
        A.put(box(39, -14, 44, 14), "vest", 0.62, clip="fin", lit=0.2)
        A.put(cap([(20, 0), (37, 0)], 0.8), "paddle", 0.2, clip="fin")
        A.put(cap([(24, -5), (34, -7.6)], 0.8), "paddle", 1.0, clip="fin")
    else:
        rp, v, rib, pocket = LOOK[look]
        half = lambda s: 7.4 + 7.8 * E.smooth(13, L - 6, s)                                                    # noqa: E731
        top = [(-4, -5.6), (4, -7.4), (13, -6.8)] + [(s, -float(half(s))) for s in (20, 27, 34, L - 2)]
        end = [(L + 1.6, -10.6), (L - 1.4, -7.4), (L + 1.8, -3.6), (L - 0.6, 0), (L + 1.8, 3.6), (L - 1.4, 7.4), (L + 1.6, 10.6)]
        A.put(poly(curve(top, 4, False) + end + curve([(a, -b) for a, b in top[::-1]], 4, False)), rp, lambda X, Y: v - 0.012 * Y + 0.004 * (X - 24), 1.35, lit=0.30, fall=4, name="fin")
        if look == "redwhite":
            for s in (18, 29.5, 41):
                A.put(box(s, -18, s + 5.8, 18), "vest", lambda X, Y: 0.64 - 0.014 * Y, clip="fin")
        elif look == "duck":
            A.put(box(L - 4.6, -18, L + 4, 18), "blue", 0.45, clip="fin")
            d = blob((22, 2.6), (25, 7.2), (34, 7.2), (39, 1.4), (35, 1.4), (32, 0)) | ell(26.6, -2.6, 4.7)
            A.put(d, "fin", 0.70, 0.9, lit=0.25, fall=3)
            A.put(poly([(23, -4.2), (23, 0), (18.4, -1.0)]), "oran", 0, 0.7)
            A.put(ell(25.4, -3.8, 1.1), "ink", 0)
        if look != "duck":
            for m in (-0.50, 0.0, 0.50):
                pts = [(s, float(half(s)) * m) for s in (17, 26, 34, L - 4)]
                A.put(cap(pts, 0.72), rib[0], rib[1], clip="fin")
        for g, q in ((-1, 0), (1, 1)):                                    # its rails: the lit one and the other
            pts = [(s, g * (float(half(s)) - 1.0)) for s in (11, 20, 27, 34, L - 2)]
            A.put(cap(pts, 0.9), rib[0] if q or look in ("redwhite", "duck") else rp, rib[1] if q or look in ("redwhite", "duck") else 1.0, clip="fin")
        A.put(box(-6, -9, 14.5, 9), pocket[0], lambda X, Y: pocket[1] + 0.10 - 0.02 * Y, clip="fin", lit=0.2)
        A.put(cap([(13.8, -9), (15.2, 0), (13.8, 9)], 0.9), "ink", 0, clip="fin")
        A.put(cap([(2, -5), (10, -5.2)], 0.9), pocket[0], min(1.0, pocket[1] + 0.4), clip="fin")
        if not grip:
            A.put(ell(0, 0, 4.8, 4.4), "ink", 0, 0)
            if foot:
                A.put(ell(-0.6, 0, 3.9, 3.8), "skin", 0.68, 0)
    if grip:
        front(2)
        front(3)
    A.phase = Art.phase
    A.o = keep


FINS = {  # key: pivot, length, rest, up, (alt), look. Under water things fall up, so there a paddle rests raised and kicks down
    "left": ((PL, PY), 51, 12, -36, 50, "yellow"), "right": ((PR, PY), 51, 168, 216, 130, "yellow"),
    "left2": ((60, 206), 46, 24, -26, None, "blue"), "right2": ((256, 208), 46, 156, 206, None, "orange"),
    "left3": ((98, 117), 45, 24, -28, None, "redwhite"), "right3": ((274, 88), 45, 172, 203, None, "duck"),
    "left4": ((40, 428), 46, -18, 34, None, "green"), "right4": ((268, 511), 46, 196, 140, None, "paddle")}
ARMS = {  # key: points out from the head, thick at the root, at the end, which side its suckers are on, where its wave starts, what it goes behind
    "left3": ([(136, 240), (124, 226), (117, 208), (111, 190), (101, 175), (84, 160), (62, 140), (54, 118), (58, 103), (72, 98), (88, 95), (98, 103), (98, 117)], 10.5, 6.6, 1, 10,
              [("cliff+house", 0.0, 0.66), ("tower", 0.0, 0.66), ("pel", 0.0, 1.0)]),
    "right3": ([(184, 240), (195, 228), (203, 213), (213, 200), (229, 191), (249, 186), (270, 182), (288, 168), (296, 148), (296, 122), (294, 104), (287, 91), (274, 88)], 10.5, 6.6, -1, 10,
               [("pile268+xbr", 0.0, 0.8), ("pile296", 0.0, 0.62), ("deck+hut", 0.0, 0.80), ("flag", 0, 1), ("awn", 0.0, 0.80)]),
    "left2": ([(140, 280), (110, 276), (86, 274), (64, 272), (42, 267), (22, 257), (20, 249), (34, 244), (48, 236), (44, 229), (23, 221), (19, 213), (30, 208), (46, 206), (60, 206)], 11.0, 6.6, -1, 40,
              [("post", 0.50, 0.66), ("post", 0.83, 0.93)]),
    "right2": ([(180, 280), (210, 276), (234, 275), (252, 273), (266, 268), (281, 258), (282, 250), (270, 245), (255, 239), (258, 231), (274, 224), (283, 215), (276, 208), (266, 207), (256, 208)], 11.0, 6.6, 1, 40,
               [("pile268", 0.56, 0.72), ("pile268", 0.88, 0.965)]),
    "left4": ([(130, 306), (104, 310), (82, 316), (70, 330), (67, 348), (58, 366), (43, 380), (29, 394), (22, 412), (28, 424), (40, 428)], 11.0, 6.6, 1, 40, []),
    "right4": ([(190, 306), (216, 310), (238, 316), (250, 330), (253, 348), (262, 366), (280, 382), (297, 400), (304, 424), (302, 450), (307, 478), (303, 502), (289, 515), (268, 511)], 11.0, 6.6, -1, 40, []),
    "left": ([(140, 293), (116, 290), (97, 294), (85, 307), (82, 321), (86, 332), (98, 335)], 11.5, 7.4, 1, 40, []),
    "right": ([(180, 293), (204, 290), (223, 294), (235, 307), (238, 321), (234, 332), (222, 335)], 11.5, 7.4, -1, 40, [])}
TIPS = {  # what an arm shows while it has no fin
    "left2": [(60, 206), (72, 206), (84, 201), (88, 192), (81, 186), (75, 191)], "right2": [(256, 208), (244, 208), (232, 203), (228, 194), (235, 188), (241, 193)],
    "left3": [(98, 117), (100, 127), (109, 132), (118, 128), (117, 120), (110, 120)], "right3": [(274, 88), (262, 89), (252, 85), (249, 76), (257, 72), (262, 77)],
    "left4": [(40, 428), (53, 429), (65, 424), (69, 415), (62, 409), (56, 414)], "right4": [(268, 511), (256, 507), (245, 510), (241, 519), (248, 525), (255, 520)]}


def armlen(key):
    P = rail(ARMS[key][0])
    return float(np.hypot(*np.diff(P, axis=0).T).sum())


def limb(A, key):
    pts, r0, r1, un, s0, beh = ARMS[key]
    arm(A, pts, r0, r1, s0, un, beh, net=key in ("left", "right", "left4", "right4"))


def board(A):
    """His board, floating: three quarters from the front, its deck in the air and its belly in the water. Origin: the waterline under him."""
    A.at(160, W)
    A.put(blob((-74, 6), (-86, 28), (-78, 36), (-62, 22), (-50, 12)), "vest", 0.40, 1.2, lit=0.2)                                      # its fin, so to speak
    hull = blob((-103, -16), (-88, 3), (-54, 20), (0, 27), (52, 21), (88, 5), (110, -20), (60, -20), (0, -20), (-60, -20))
    A.put(hull, "whitef", 1.0, 1.4, name="hull")
    wet = lambda X, Y: Y > 1                                                                                    # noqa: E731
    A.put(hull, "belly", lambda X, Y: 1.02 - 0.024 * Y - 0.0012 * X - 0.10 * np.cos(X / 7 + Y / 3), clip="hull", mask=wet, dith=0.9)
    slant = lambda a, b, c: (lambda X, Y: (np.abs(X) + c * Y > a) & (np.abs(X) + c * Y < b))                      # noqa: E731
    for a, b, rp, v in ((38, 47, "vest", 0.62), (51, 54, "vest", 0.62), (84, 130, "vest", 0.62)):                                     # painted bands
        A.put(hull, rp, v, clip="hull", mask=slant(a, b, 0.5))
        A.put(hull, rp, v - 0.3, clip="hull", mask=lambda X, Y, m=slant(a, b, 0.5): m(X, Y) & (Y > 12 - 0.0010 * X * X))
    A.put(ell(0, 11.5, 13, 11.4), "vest", 0.62, clip="hull")                                                                         # and a number
    A.put(ell(0, 11.5, 10.4, 9.0), "wall", 1.0, clip="hull")
    A.put(ell(0, 7.4, 4.6, 4.0) | ell(0, 15.0, 5.4, 4.6), "ink", 0, clip="hull")
    A.put(ell(0, 7.4, 2.0, 1.6) | ell(0, 15.0, 2.5, 1.9), "wall", 1.0, clip="hull")
    deck = blob((-104, -18), (-76, -28), (-30, -32), (10, -32), (60, -29), (94, -29), (115, -29), (102, -15), (60, -6), (0, -2), (-56, -5), (-92, -13))
    A.put(deck, "deckf", lambda X, Y: 0.95 + 0.012 * (Y + 6), 1.4, name="deck")
    for a, b, rp, v in ((42, 51, "vest", 0.62), (55, 58, "vest", 0.62), (88, 130, "vest", 0.72)):
        A.put(deck, rp, v, clip="deck", mask=slant(a, b, 0.0))
    A.at(0, 0)


MIX.update({"belly": [("deep", 5), ("deep", 6), ("deep", 7), ("deep", 8), ("wall", 4)], "foam": [("wall", 1), ("wall", 2), ("wall", 3), ("wall", 3), ("wall", 4)], "deckf": [("hair", 2), ("hair", 3), ("wall", 4)]})


def ocho(A, withhead=True):
    """All of him, on his board."""
    for k in ("left3", "right3"):
        limb(A, k)
    for k in ("left2", "right2", "left4", "right4"):
        limb(A, k)
    board(A)
    for k in ("left", "right"):
        limb(A, k)
    # where eight arms meet: a soft web, seen when his head is somewhere else
    A.phase = lambda X, Y: np.hypot(X, Y) / WAVE
    A.at(160, 287)
    A.put(blob((-34, 9), (-37, -2), (-25, -14), (0, -19), (25, -14), (37, -2), (34, 9), (0, 14)), "ocho", lambda X, Y: 0.55 - 0.014 * Y, 1.3, lit=0.5, fall=12, dith=0.8)
    for x, y, r in ((-14, -4, 3.4), (4, -8, 2.6), (17, -1, 3.0)):
        A.put(ell(x, y, r) - ell(x, y, r - 1.5), "ocho", 0.0)
    A.phase = Art.phase
    if withhead:
        A.at(160, HY)
        head(A)
    A.at(0, 0)
    # the surface passes in front of him
    A.ix[W - 1 - A.y0:W + 1 - A.y0] = 0


def refract(A, by=3, over=26):
    """What is under the water is not quite where it looks."""
    for j in range(over):
        n = int(round(by * (1 - j / over)))
        if n:
            y = W + 2 + j - A.y0
            A.ix[y] = np.roll(A.ix[y], n)


def duckhead(A, **f):
    """He has put his head under to see where it went: upside down, over the front of his board."""
    A.phase = lambda X, Y: np.hypot(X, Y) / WAVE
    A.at(160, W + 2)
    A.put(blob((-37, -22), (39, -22), (55, 4), (68, 28), (68, 48), (-12, 48), (-20, 26), (-38, 4)), "ocho", lambda X, Y: 0.52 - 0.007 * X - 0.10 * np.cos(Y / 4.2 + X * X / 700), 1.3, lit=0.35, fall=9, dith=0.8, name="neck")
    for y in (3, 14, 25):                                                  # folds, where he is bent double
        A.put(strand([(-36 + 0.8 * y, y - 3), (-12 + 0.8 * y, y + 3), (16 + 0.8 * y, y + 3.4), (46 + 0.8 * y, y - 2)], 0.5, 0.9), "ocho", 0.0, clip="neck")
    A.phase = Art.phase
    A.at(188, W + 62, 0.90, 176)
    head(A)
    face(A, **f)
    A.at(0, 0)


# ========================================================================================= the build ==
MIX.update({"cliffy": [("rock", 1), ("rock", 2), ("rock", 3), ("rock", 4), ("skin", 3), ("hair", 3)],
            "turf": [("weed", 1), ("weed", 2), ("grass", 0), ("grass", 1)],
            "farline": [("wall", 0)],
            "urch": [("ink", 0), ("vest", 0), ("wall", 1), ("pink", 0)],
            "wetsand": [("deep", 3), ("deep", 4), ("deep", 5), ("deep", 6), ("deep", 7), ("deep", 8), ("skin", 3)],
            "bluesand": [("deep", 3), ("deep", 4), ("deep", 5), ("deep", 6), ("deep", 7), ("deep", 8)],
            "ropey": [("rock", 1), ("rock", 3), ("rock", 4), ("wall", 3), ("wall", 4)],
            "pile": [("rock", 0), ("rock", 1), ("rock", 2), ("rock", 3), ("rock", 4)],
            "glassy": [("weed", 0), ("weed", 1), ("deep", 6), ("deep", 7), ("deep", 8)],
            "tele": [("rock", 0), ("orange", 0), ("rock", 2), ("orange", 1), ("orange", 2)],
            "shell": [("viol", 0), ("wall", 1), ("pearl", 0), ("pearl", 1), ("wall", 4)],
            "nacre": [("viol", 0), ("coral", 1), ("coral", 2), ("coral", 3), ("pearl", 1), ("wall", 4)],
            "eel": [("weed", 0), ("weed", 1), ("weed", 2), ("weed", 3), ("hair", 3)],
            "whale2": [("ink", 0), ("deep", 1), ("wall", 0), ("deep", 3), ("wall", 1), ("wall", 2), ("wall", 3)],
            "pleat": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3), ("sky", 4)],
            "silver": [("deep", 3), ("wall", 1), ("wall", 2), ("deep", 8), ("wall", 4)],
            "sunny": [("fin", 2), ("sun", 0), ("fin", 3), ("sun", 1), ("wall", 4)],
            "whalelow": [("abyss", 0), ("abyss", 1), ("abyss", 2), ("abyss", 3), ("wall", 0)],
            "gold": [("fin", 0), ("fin", 1), ("fin", 2)],
            "eyeb": [("fin", 0), ("fin", 1), ("fin", 2), ("fin", 3)]})


class Back(S.Surf):
    def flipper_frames(self, q, n=5):
        """The paddles are Art too, in exact colours, and the hand that holds one is his skin."""
        return self.frames[q["key"], q["up"]]

    def index(self, gain=0.0):
        """Every pixel is one of the art's colours already: look it up. (The kit's matching to them is slow, and exact here.)"""
        return super().index(0.0)

    def colours(self, ix, zone=None):
        tab = np.array(E.TABLE + [(0, 0, 0)] * (64 - len(E.TABLE)), np.float32)
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix % 64] / 255.0

    def arts(self, group, arts, n, ms, kind="cycle", zone=None, flat=True, free=None):
        """A moving thing whose frames are Art sheets, all over one window."""
        a = arts[0]
        self.zone = zone
        win = E.mwin(a.x0, a.y0, a.x0 + a.w, a.y0 + a.h)
        pics = [(E.up(self.colours(q.ix, zone)), E.up((q.ix > 0).astype(np.float32))) for q in arts]

        un = np.zeros((a.h, a.w), bool)                                 # one flat colour behind all it may cover: fewer
        for q in arts:                                                  # different histories, so nothing is left behind
            un |= q.ix > 0
        if flat:
            v = self.rgb[win]
            u2, v0 = E.up(un), v.copy()
            for j in np.nonzero(u2.any(1))[0]:                          # ... line by line, so that no patch shows
                near = slice(max(0, j - 9), j + 10)
                c, cnt = np.unique(v0[near][u2[near]], axis=0, return_counts=True)
                v[j][u2[j]] = c[cnt.argmax()]

        def fn(X_, Y_, k):
            rgb, al = pics[k]
            return rgb, al
        self.animate(group, win, fn, len(arts), n, ms, kind, free=free)
        self.zone = None


def light_shafts(X, Y):
    """How much sun comes down here, 0..1, and where along the shimmer."""
    dep = np.maximum(0, Y - W * 1.2)
    u = X - 0.42 * dep
    b = S.noise(u, u * 0, 23, 31) * 0.7 + S.noise(u, u * 0, 9, 33) * 0.45
    return np.clip((b - 0.52) * 2.6, 0, 1) * np.clip(1 - dep / 260, 0, 1) ** 0.8, u


MOOD = {
    "squall": dict(sky=[(40, 50, 66), (52, 64, 80), (66, 80, 96), (84, 100, 114), (108, 126, 138), (136, 154, 162), (166, 182, 186), (198, 210, 210)],
                   cloud=[(70, 82, 98), (104, 118, 132), (168, 180, 186)],
                   sea=[(4, 14, 24), (8, 24, 38), (12, 40, 56), (18, 58, 74), (26, 80, 94), (46, 106, 116), (84, 142, 146), (142, 186, 184), (206, 228, 224)],
                   all=lambda c: K.lerp(tuple(v * f for v, f in zip(c, (0.90, 0.90, 0.92))), K.grad([(0, 0, 0), (214, 226, 232)], sum(c) / 765), 0.14)),
    "gold": dict(sky=[(54, 44, 116), (88, 58, 134), (130, 74, 144), (184, 90, 136), (232, 118, 110), (252, 158, 96), (255, 200, 116), (255, 234, 166)],
                 cloud=[(178, 96, 132), (236, 142, 130), (255, 224, 176)],
                 sea=[(12, 10, 42), (22, 20, 76), (30, 40, 116), (38, 66, 148), (66, 96, 168), (126, 122, 164), (214, 154, 132), (255, 204, 126), (255, 242, 190)],
                 all=lambda c: tuple(min(255, v * f + g) for v, f, g in zip(c, (1.02, 0.82, 0.66), (8, 2, 14)))),
    "deep": dict(sky=[(4, 6, 26), (6, 10, 38), (8, 18, 54), (12, 30, 74), (18, 46, 96), (26, 66, 116), (42, 92, 138), (72, 128, 164)],
                 cloud=[(16, 34, 78), (34, 62, 110), (92, 134, 176)],
                 sea=[(0, 2, 12), (2, 6, 28), (4, 14, 48), (6, 26, 72), (8, 46, 100), (12, 88, 138), (24, 160, 184), (80, 236, 226), (196, 255, 244)],
                 all=lambda c: tuple(min(255, v * f + g) for v, f, g in zip(c, (0.72, 0.74, 0.96), (6, 10, 26))))}


def moods(t):
    """The whole light changes: sky and cloud by the list, everything blue by how bright it is, the rest through a filter."""
    lum = lambda c: c[0] * 0.30 + c[1] * 0.59 + c[2] * 0.11                                                          # noqa: E731
    base = [tuple(c) for c in E.TABLE]
    dp = [lum(base[i]) for i in ramp("sea")]
    sk = {int(i): k for k, i in enumerate(ramp("skyall"))}
    cl = {int(i): k for k, i in enumerate(ramp("cloud"))}
    t.scene("noon", "Noon", "Hard sun")
    for sid, label, note in (("squall", "A squall", "The gulls sit down; the lamp is lit"), ("gold", "Gold", "The last good hour"), ("deep", "The deep", "He is on his way up")):
        m = MOOD[sid]

        def f(c, m=m):
            w = min(1.0, max(0.0, (c[2] - c[0] - 24) / 50.0))
            q = float(np.interp(lum(c), dp, range(len(dp))))
            i = min(int(q), len(dp) - 2)
            return K.lerp(m["all"](c), K.lerp(m["sea"][i], m["sea"][i + 1], q - i), w)
        art = [m["sky"][sk[i]] if i in sk else m["cloud"][cl[i]] if i in cl else f(c) for i, c in enumerate(base)]
        art[0] = (0, 0, 0)
        runs = {}
        for nm, r in t.runs.items():
            fr = [[f(c) for c in q] for q in r["frames"]]
            ms = r["ms"]
            if nm == "beam":
                on = {"squall": 1.25, "gold": 1.0, "deep": 1.4}[sid]
                s0 = [m["sky"][2], m["sky"][3]]
                fr = []
                for q in r["frames"]:
                    row = []
                    for k, c in enumerate(q):
                        b0 = E.TABLE[ramp("skyall")[2 + k % 2]]
                        a = max(0.0, min(1.0, (c[0] - b0[0]) / (255.0 - b0[0]) * on))
                        row.append(K.lerp(s0[k % 2], (255, 248, 206), a))
                    fr.append(row)
            elif nm == "wind":
                fr = [[K.lerp(m["sky"][2 + k % 2], m["cloud"][2], max(0.0, (c[0] - E.TABLE[ramp("skyall")[2 + k % 2]][0]) / 200.0)) for k, c in enumerate(q)] for q in r["frames"]]
                ms = int(ms * dict(squall=0.4, gold=1.3, deep=1.3)[sid])
            elif nm == "skin":
                fr = skin_frames({"squall": "hunt", "gold": "rings", "deep": "night"}[sid])
                ms = dict(squall=70, gold=110, deep=150)[sid]
            elif r["kind"] == "lamp" or nm in ("eye",):
                fr = r["frames"]
            elif nm == "rays":
                fr = [[m["sky"][1] if c[2] > c[0] else K.lerp(m["sky"][1], c, dict(squall=0.12, gold=1.0, deep=0.25)[sid]) for c in q] for q in r["frames"]]
            elif nm in ("sea", "line"):
                ms = int(ms * dict(squall=0.62, gold=1.2, deep=1.4)[sid])
            runs[nm] = (fr, ms)
        t.scene(sid, label, note, runs, art, art_low=[f(c) for c in t.low_art])


def top_life(t, solid, P):
    """What moves up there: the sun's rays, the lighthouse's beam, the propeller, bulbs along the pier, balls in the pouch."""
    X, Y = E.XW, E.YW
    # the beam: it turns, so what one sees of it is its length. A place d along it is lit while cos(angle) > d
    cx, cy = 76, 121 * 1.2 - 60.5
    dx, dy = X - cx, Y - cy
    r = np.abs(dx) / 74
    side = dx < 0
    m = (np.abs(dy) < 1.6 + 0.13 * np.abs(dx)) & (np.abs(dx) > 6.5) & (r < 1) & ~solid & (P.ix < 64)
    skyix = np.isin(P.ix, ramp("skyall"))
    m &= skyix
    m &= (np.abs(dy) < 0.6 + 0.10 * np.abs(dx)) | (S.bayer(X.shape) < 0.5)
    b = S.bayer(X.shape)
    k = np.clip(np.floor(r * 6 + (b - 0.5) * 0.9), 0, 5).astype(int) + 6 * side
    v = np.isin(P.ix, ramp("skyall")[3:]).astype(int)
    fr = []
    for f in range(24):
        a = cos(TAU * f / 24)
        row = []
        for q in range(12):
            d = (q % 6 + 0.5) / 6
            on = max(0.0, min(1.0, ((-a if q >= 6 else a) - d) * 5 + 0.5)) * (0.85 - 0.45 * d)
            for w in (0, 1):
                row.append(K.lerp(E.TABLE[ramp("skyall")[2 + w]], (255, 250, 214), on * 0.78))
        fr.append(row)
    i = t.run("beam", 24, fr, 110)
    t.label(E.wwin(0, 0, 320, 640), m, i + k * 2 + v)
    # bulbs from the hut to the boy's post
    n = 7
    i = t.lamprun("bulbs", n, [(255, 236, 130), (255, 120, 110), (130, 240, 170), (120, 210, 255), (255, 236, 130), (255, 150, 220), (130, 240, 170)], ms=160,
                  pattern=[[1.0 if (k + f) % 3 else 0.15 for k in range(n)] for f in range(3)])
    for k in range(n):
        x, l = BULBS[k]
        t.lab[(np.hypot(X - x, Y - l * 1.2) < 2.8)] = i + k


BULBS = [(260.5 + 9 * k, 155.8) for k in range(7)]


def wind(t, solid, P):
    """High cloud, drawn out thin and going by: two colours of sky, lightened as the wind goes through them."""
    X, Y = E.XW, E.YW
    sk = ramp("skyall")
    y = lines(Y)
    st = S.fnoise(X * 0.32 + Y * 0.16, Y * 1.5 - X * 0.10, 11, 41)
    m = (st > 0.50 + 0.10 * (S.bayer(X.shape) - 0.5) + 0.16 * np.abs(y - 100) / 60) & (y > 62) & (y < 190) & ~solid & (t.lab == 0) & np.isin(P.ix, sk[2:5])
    v = (P.ix >= sk[3]).astype(int)
    k = np.floor((X / 96 + 0.5 * S.noise(X, Y, 40, 3)) * 7 + S.bayer(X.shape) * 0.9).astype(int) % 7
    fr = []
    for f in range(14):
        row = []
        for q in range(7):
            p = ((f / 14) - (q + 0.5) / 7) % 1.0
            a = 0.16 + 0.44 * max(0.0, 1 - abs(p - 0.4) / 0.4) ** 1.2
            row += [K.lerp(E.TABLE[sk[2 + w]], (236, 246, 255), a) for w in (0, 1)]
        fr.append(row)
    i = t.run("wind", 14, fr, 190)
    t.label(E.wwin(0, 0, 320, 640), m, i + k * 2 + v)


def pennant(t, free):
    def fn(X, Y, k):
        x, y = X - 304, Y - 97 * 1.2
        w = 2.0 * np.sin(TAU * (x / 15 - k / 8)) * np.clip(x / 8, 0, 1)
        h = 5.2 - 0.27 * x
        d = np.maximum(np.abs(y - w) - h, np.maximum(-x, x - 14))
        s = np.cos(TAU * (x / 15 - k / 8))
        c = np.where((s > 0)[..., None], E.R["fin"][3], E.R["fin"][1])
        c = np.where((d > -0.1)[..., None], E.R["ink"][0], c)
        return c, (d < 1.0).astype(np.float32)
    t.animate("pennant", E.mwin(300, 86, 320, 106), fn, 8, 6, 90, free=free)


def sun_rays(t, free):
    """Sixteen rays that turn; the sun itself stands still."""
    c = (38, 38 * 1.2)

    def fn(X, Y, k):
        r, a = np.hypot(X - c[0], Y - c[1]), np.arctan2(Y - c[1], X - c[0])
        u = np.abs(((a / TAU * 12 + k / 8) % 1.0) - 0.5)
        lng = np.floor(a / TAU * 12 + k / 8) % 2
        far = 27 + 7 * lng
        on = (r > 21) & (r < far) & (u * r * TAU / 12 < 2.9 * (1 - (r - 21) / (far - 20)) + 0.4)
        col = np.where((r < 25)[..., None], np.array((255, 240, 170)) / 255, np.array((255, 214, 120)) / 255)
        return col, on.astype(np.float32)
    t.animate("rays", E.mwin(0, 0, 80, 76), fn, 8, 8, 110, free=free)

    def prop(X, Y, k):
        x, y = X - 306.4, Y - ((40 + BD) * 1.2 - 1)
        a = np.abs(x * 3.2 + 0 * y) < 2.6
        on = a & (np.abs(y) < 15)
        w = 0.5 + 0.5 * np.cos(TAU * (y / 11 + k / 4))
        return E.rc("wall", 0.55 + 0.45 * w), on & (np.abs(y) > 3)
    t.animate("prop", E.mwin(300, 24 + BD, 314, 60 + BD), prop, 4, 5, 50, free=free)


# ============================================================================ those who come and go ==
def diver(A, k=0):
    """A visitor. Origin: the middle of him or her; swims to the left, or did until just now."""
    s = 1 if k else -1
    A.put(strand([(14, 3), (27, 6 + 5 * s), (39, 8 + 2 * s)], 5.0, 3.4), "ink", 0, 1.0)
    A.put(strand([(14, -1), (28, 1 - 5 * s), (40, -2 - 5 * s)], 5.4, 3.6), "navy", 0.7, 1.2, lit=0.3, fall=5)
    A.put(blob((-14, -7), (0, -9), (15, -6), (17, 3), (4, 8), (-13, 6)), "navy", 0.62, 1.3, lit=0.4, fall=7, name="suit")
    A.put(strand([(-12, 1), (0, 3), (15, 0)], 1.2, 1.2), "fin", 0.7, clip="suit")
    A.put(box(-9, -15, 13, -7, 3.6), "fin", 0.66, 1.2, lit=0.4, fall=4, name="tank")
    A.put(box(-3, -16, -1, -6) | box(7, -16, 9, -6), "ink", 0, clip="tank")
    A.put(strand([(-9, 4), (-18, 11 + 2 * s), (-27, 9 - 3 * s)], 3.6, 2.6), "navy", 0.7, 1.1, lit=0.3, fall=4)
    A.put(ell(-29, 8 - 3.4 * s, 3.4, 3.0), "skin", 0.8, 0.9, lit=0.2)
    A.put(ell(-21, -5, 9.4, 9.0), "navy", 0.62, 1.2, lit=0.3, fall=5)
    A.put(ell(-24, -4, 7.0, 7.4), "skin", 0.75, 0, lit=0.2)
    A.put(blob((-34, -12), (-22, -13), (-14.5, -11), (-14.5, -1), (-22, 0.6), (-34, 0)), "vest", 0.62, 1.1, lit=0.3, fall=2)
    A.put(blob((-32.4, -10.4), (-22, -11.4), (-16.4, -9.6), (-16.4, -2.4), (-22, -1), (-32.4, -1.8)), "eyew", 1.0)
    for x in (-28.4, -21.6):
        A.put(ell(x, -5.6, 1.3, 1.9), "ink", 0)
    A.put(ell(-26, 2.0, 3.2, 2.4), "wall", 0.4, 0.8)
    A.put(strand([(-23, 3), (-14, 4), (-10, -8)], 1.2, 1.2), "wall", 0.1, 0.5)


def bigwave(A, k, f=1.0):
    """The third wave, and he is in front of it. It walks to the right; its face is a run of the sea's own colours, so it streams."""
    A.at(160, W + 2, 1.0)
    back = [(-176, 6), (-150, -6), (-122, -24), (-92, -52), (-58, -86), (-18, -112), (26, -124), (62, -123), (94, -113), (118, -93), (130, -66)]
    lip = [(118, -76), (102, -90), (85, -93), (70, -84), (62, -66), (63, -44), (74, -24), (96, -8), (130, 2), (176, 7)]
    body = poly(curve(back + lip, 7, False))
    A.put(poly(curve(lip[:9], 7, False) + [(142, 3), (131, -30), (132, -60)]), "sea", lambda X, Y: 0.20 + 0.26 * np.clip((X - 62) / 70, 0, 1) + 0.10 * np.cos(np.hypot(X - 150, Y + 40) / 3.6), dith=0.7)          # the far wall of the tube

    def flow(X, Y):                                                       # how far up the face, bent toward the lip
        return np.hypot((X - 92) * 0.62, Y + 92) + 9 * S.noise(X, Y, 26, 4)

    def glass(X, Y):
        u = np.arctan2(Y + 92, (X - 92) * 0.62) * 17 + 5 * S.noise(X, Y, 21, 7)
        st = np.cos(u * 1.0) * 0.5 + np.cos(u * 2.3 + 1) * 0.3
        r = flow(X, Y)
        return 0.30 + 0.0038 * (-Y) + 0.10 * st + 0.34 * np.exp(-((r - 26) / 15) ** 2) + 0.12 * (Y < -84) * (X > 60)
    A.put(body, "sea", glass, 1.5, lit=0.16, fall=9, dith=0.6, name="wv")
    sl, X, Y = A.world(body.box, 3)
    u = np.arctan2(Y + 92, (X - 92) * 0.62) * 17 + 5 * S.noise(X, Y, 21, 7)
    r = flow(X, Y)
    on = A.names["wv"][sl] & ((np.cos(u * 1.0) * 0.5 + np.cos(u * 2.3 + 1) * 0.5) > 0.34) & (r > 9) & (Y < -3)
    b = S.bayer(X.shape, (slice(sl[0].start + A.y0, None), slice(sl[1].start + A.x0, None))) - 0.5
    p = np.floor((-r / 58) * SEA[1] + b * 0.8).astype(int) % SEA[1]
    q = np.clip(np.floor((0.75 - r / 190) * (SEA[2] - 1) + 0.5 + b), 0, SEA[2] - 1).astype(int)
    A.ix[sl][on] = (SEA[0] + p * SEA[2] + q)[on]
    top = curve([(-64, -79), (-52, -89), (-36, -101), (-18, -110), (26, -122), (62, -121), (94, -111), (117, -92), (129, -66)], 7, False)
    A.put(cap(top, 3.4), "white", 0.98, 1.0, lit=0.1)
    A.put(cap([(a - 0.8, b_ + 4.4) for a, b_ in top[14:-4]], 1.8), "wall", 0.70, clip="wv")
    for j in range(12):                                                    # the sheet of the lip, coming down in ropes
        i = int((0.62 + 0.36 * j / 11) * (len(top) - 1))
        A.put(taper(top[i], (top[i][0] + 5 - 9 * (1 - j / 11), top[i][1] + 15 + 7 * float(S.hash2(j, 4))), 2.4, 0.6), "white", 0.8, clip="wv")
    n = len(top)
    for j in range(46):
        a = j / 45
        i = int(a * (n - 1))
        r_ = 2.4 + 7.0 * a ** 3 * (0.4 + 0.9 * float(S.hash2(j, k)))
        A.put(ell(top[i][0] + 3 * (float(S.hash2(j, k, 4)) - 0.5), top[i][1] + 1.5, r_), "white", 0.88, 0, lit=0.55, fall=5)
    for j in range(30):                                                    # what falls off the lip
        A.put(ell(112 + 30 * float(S.hash2(j, k, 5)), -66 + 60 * float(S.hash2(j, k, 6)) ** 1.3, 0.9 + 1.7 * float(S.hash2(j, k, 7))), "wall", 1.0)
    for j in range(22):                                                    # and is blown back
        A.put(ell(-40 + 90 * float(S.hash2(j, k, 8)), -124 - 20 * float(S.hash2(j, k, 9)), 1.1), "wall", 1.0)
    for j in range(34):
        x = -174 + 348 * j / 33
        A.put(ell(x, 4 + 1.4 * sin(j * 1.9 + k * 2), 5 + 3 * float(S.hash2(j, k, 11)), 3.4), "white", 0.95, 0, lit=0.35, fall=4)


def shoulder(A, k):
    """The same wave a moment later and from in front: it is breaking behind him, and he is on what is left."""
    A.at(0, 0)
    edge = [(-20, 192), (18, 194), (52, 201), (92, 213), (134, 226), (180, 239), (230, 252), (282, 264), (345, 275)]
    E_ = curve([(a, b * 1.2) for a, b in edge], 7, False)
    body = poly(E_ + [(345, (W + 9) * 1.2), (-20, (W + 9) * 1.2)])

    def flow(X, Y):                                                       # lines drawn up the face, from the foot at the right to the lip at the left
        return (X * 0.55 + Y) / 1.0 + 11 * S.noise(X, Y, 30, 4), (X * 0.9 - Y * 0.62) + 7 * S.noise(X, Y, 22, 7)

    def deep_(X, Y):
        return Y - np.interp(X, [q[0] for q in E_], [q[1] for q in E_])

    def glass(X, Y):
        a, c = flow(X, Y)
        q = deep_(X, Y)
        return 0.30 + 0.42 * np.exp(-(q / 22) ** 2) + 0.09 * np.cos(a / 5.5) + 0.06 * np.cos(a / 2.7 + 1) - 0.0009 * q + 0.10 * np.clip((X - 120) / 200, 0, 1)
    A.put(body, "sea", glass, 1.5, lit=0.1, fall=6, dith=0.6, name="wv")
    sl, X, Y = A.world(body.box, 3)
    a, c = flow(X, Y)
    on = A.names["wv"][sl] & ((np.cos(a / 5.5) * 0.5 + np.cos(a / 2.7 + 1) * 0.5) > 0.36) & (deep_(X, Y) > 7)
    b = S.bayer(X.shape, (slice(sl[0].start + A.y0, None), slice(sl[1].start + A.x0, None))) - 0.5
    p = np.floor((-c / 62) * SEA[1] + b * 0.8).astype(int) % SEA[1]
    q = np.clip(np.floor((0.9 - deep_(X, Y) / 150) * (SEA[2] - 1) + 0.5 + b), 0, SEA[2] - 1).astype(int)
    A.ix[sl][on] = (SEA[0] + p * SEA[2] + q)[on]
    A.put(cap(E_[14:], 2.6), "white", 0.95, 1.0, lit=0.1)
    h = lambda j, m: float(S.hash2(j, k * 3, m))                           # noqa: E731
    for j in range(30):                                                    # spray over it
        A.put(ell(2 + 130 * h(j, 1), (180 + 34 * h(j, 1) - 26 * h(j, 2)) * 1.2, 0.9 + 1.4 * h(j, 3)), "wall", 1.0)
    puffs = [(-6 + 82 * h(j, 5) ** 1.1, 190 + 122 * h(j, 6), 8 + 10 * h(j, 7)) for j in range(64)]
    puffs = sorted((q for q in puffs if q[0] < 44 + 0.30 * (q[1] - 192) - q[2] * 0.4), key=lambda q: q[1] - 0.8 * q[2])
    m = None
    for x, l, r in puffs:
        m = ell(x, l * 1.2, r) if m is None else m | ell(x, l * 1.2, r)
    A.put(m, "foam", 0.5, 1.4, name="foam")
    for x, l, r in puffs:                                                  # white water: lumps like cloud, with bubbles in it
        A.put(ell(x, l * 1.2, r), "foam", lambda X, Y, l=l, r=r: 0.58 - 0.66 * np.clip((Y - l * 1.2) / r + 0.15, -0.5, 1) + 0.22 * (S.noise(X, Y, 5, 3) - 0.5), lit=0.30, fall=r * 0.7, dith=0.9)
    for j in range(26):                                                    # and is thrown forward
        A.put(ell(70 + 64 * h(j, 11), (232 + 70 * h(j, 12)) * 1.2, 1 + 2.4 * h(j, 13)), "white", 0.95, 0, lit=0.2, fall=2)
    for j in range(36):
        x = 60 + 270 * j / 35
        A.put(ell(x, (W + 4 + 1.2 * sin(j * 1.9 + k * 2)) * 1.2, 5 + 3 * h(j, 9), 3.6), "white", 0.95, 0, lit=0.35, fall=4)


def surfboard(A, x, line, rot, L=104, w=17, number=True):
    """The board by itself, seen from its side and above."""
    A.at(x, line, 1.0, rot)
    A.put(blob((-L + 8, 6), (-L + 16, 24), (-L + 24, 27), (-L + 34, 8)), "vest", 0.4, 1.2, lit=0.2)
    out = blob((-L, 2), (-L * 0.7, -w * 0.62), (-L * 0.2, -w * 0.9), (L * 0.35, -w * 0.8), (L * 0.8, -w * 0.62), (L + 4, -w * 0.9), (L * 0.86, w * 0.18), (L * 0.4, w * 0.66), (-L * 0.2, w * 0.74), (-L * 0.75, w * 0.6))
    A.put(Sh((out.box[0], out.box[1], out.box[2], out.box[3] + 6), lambda X, Y: out.f(X, Y - 5)), "whitef", 0.4, 1.4)
    A.put(out, "deckf", lambda X, Y: 0.90 + 0.02 * Y, 1.4, name="deck")
    for a, b in ((0.34, 0.42), (0.46, 0.49), (0.80, 1.4)):
        A.put(out, "vest", lambda X, Y: 0.66 - 0.02 * Y, clip="deck", mask=lambda X, Y, a=a, b=b: (np.abs(X) + 0.35 * Y > a * L) & (np.abs(X) + 0.35 * Y < b * L))
    A.put(strand([(-L * 0.8, 2), (0, -1), (L * 0.8, -8)], 0.6, 0.6), "wall", 0.4, clip="deck")
    if number:
        A.put(ell(0, 0, 14, 9.6), "vest", 0.62, clip="deck")
        A.put(ell(0, 0, 11.4, 7.6), "wall", 1.0, clip="deck")
        A.put(ell(0.6, -3, 4.4, 2.9) | ell(0, 2.6, 5.2, 3.2), "ink", 0, clip="deck")
        A.put(ell(0.6, -3, 2.0, 1.1) | ell(0, 2.6, 2.4, 1.2), "wall", 1.0, clip="deck")
    A.at(0, 0)


def cheer(A, k):
    """The boy, who has lost a fin and forgiven everything: he holds up a number."""
    A.at(262, 151, 1.15)
    for g in (-1, 1):
        A.put(taper((3 * g, -10), (3.6 * g, -1), 3.2, 2.4), "skin", 0.68 if g < 0 else 0.45, 1.1, lit=0.25, fall=3)
        A.put(blob((1 * g, -2), (6 * g, -2), (8 * g, 1), (1 * g, 1)), "skin", 0.6, 0.9)
    A.put(blob((-7, -15), (7, -15), (8, -7), (0, -6), (-8, -7)), "navy", 0.9, 1.1, lit=0.2, fall=4)
    A.put(blob((-6, -26), (6, -26), (7, -14), (-7, -14)), "fin", 0.78, 1.1, lit=0.3)
    A.put(ell(0, -31, 6.8, 6.6), "skin", 0.76, 1.1, lit=0.25, fall=5)
    for g in (-1, 1):
        A.put(ell(2.6 * g, -32, 1.3, 1.7), "ink", 0)
    A.put(ell(0, -27.6, 2.8, 2.0), "vest", 0.0)
    y = -1.6 * k
    A.put(blob((-13, -34 + y), (-6, -36 + y), (-5, -43 + y), (4, -44 + y), (6, -36 + y), (13, -34 + y), (0, -32.6 + y)), "hair", 0.8, 1.1, lit=0.3, fall=3)
    A.at(262, 151 - 2 * k, 1.15)
    A.put(box(-12, -25, 12, -7, 1), "wall", 1.0, 1.2, lit=0.1)                                                                       # out of ten
    A.put(ell(0, -19.6, 4.4, 3.4) | ell(0, -12.6, 5.2, 4.0), "vest", 0.62)
    A.put(ell(0, -19.6, 1.8, 1.1) | ell(0, -12.6, 2.3, 1.4), "wall", 1.0)
    for g in (-1, 1):
        A.put(ell(12 * g, -16, 2.6, 3.0), "skin", 0.7, 0.9, lit=0.2)
    A.at(0, 0)


def rider(A, k=0):
    """HANG EIGHT. He is up. Nobody had told him about standing up, so he has done it with all of them."""
    bx, by = 164, 268 + k
    surfboard(A, bx, by, 9, 112, 19)
    hx, hy = 156, 186 + k
    J = (hx + 2, hy + 36)
    ph = 40
    far = [("left3", [(hx - 26, hy + 14), (hx - 52, hy + 6), (hx - 66, hy - 16), (hx - 62, hy - 38)], "redwhite", -112), ("right3", [(hx + 26, hy + 14), (hx + 54, hy + 8), (hx + 70, hy - 12), (hx + 66, hy - 36)], "duck", -66)]
    mid = [("left2", [(hx - 26, hy + 26), (hx - 56, hy + 28), (hx - 80, hy + 16), (hx - 98, hy + 2)], "blue", 205), ("right2", [(hx + 28, hy + 26), (hx + 58, hy + 30), (hx + 82, hy + 22), (hx + 102, hy + 6)], "orange", -28)]
    near = [("left4", [(hx - 22, hy + 32), (hx - 50, hy + 42), (hx - 64, hy + 58), (hx - 78, hy + 62)], "green", 168), ("right4", [(hx + 24, hy + 32), (hx + 52, hy + 46), (hx + 64, hy + 64), (hx + 76, hy + 74)], "paddle", 14),
            ("left", [(hx - 10, hy + 36), (hx - 22, hy + 52), (hx - 26, hy + 66), (hx - 34, hy + 72)], "yellow", 152), ("right", [(hx + 14, hy + 36), (hx + 28, hy + 54), (hx + 30, hy + 70), (hx + 38, hy + 80)], "yellow", 26)]
    for grp in (far, mid, near):
        for key, pts, lk, ang in grp:
            pts = [(J[0], J[1] - 6)] + pts
            un = 1 if pts[-1][0] < hx else -1
            arm(A, pts, 11.5, 6.6, ph, un, power=1.0)
            finart(A, lk, pts[-1][0], pts[-1][1], ang, 1.0, ph=1.0, come=pts, under=un, r0=6.6)
    A.at(hx, hy, 0.98, 5)
    head(A)
    face(A, **FACES["grin"])
    A.at(0, 0)


def lifted(A, k=0):
    """The wave has got under him. He is holding on with six."""
    tilt = -21
    bx, by = 128, 226 + 2 * k
    A.phase = lambda X, Y: np.hypot(X, Y) / WAVE
    J = (bx - 2, by - 12)
    for pts, lk, ang in (([J, (bx - 34, by - 34), (bx - 58, by - 54), (bx - 78, by - 48 - 3 * k)], "yellow", 168 - 10 * k), ([J, (bx + 36, by - 44), (bx + 62, by - 58), (bx + 84, by - 56 + 3 * k)], "yellow", -34 + 12 * k)):
        un = 1 if pts[-1][0] < bx else -1
        arm(A, pts, 11, 6.6, 40, un, power=1.0)
        finart(A, lk, pts[-1][0], pts[-1][1], ang, 1.0, ph=1.0, come=pts, under=un, r0=6.6)
    surfboard(A, bx, by, tilt, 100, 17)
    t_ = math.radians(tilt)

    def on(u, v):                                                          # a place on the board: along it, and up from it
        return (bx + u * cos(t_) + v * sin(t_), by + (u * sin(t_) - v * cos(t_)) / 1.2)
    for u, s, e in ((-62, -1, 14), (-40, -1, 13), (44, 1, 13), (66, 1, 12)):                                       # four arms over the edge, holding on for dear life
        arm(A, [on(u * 0.35, 14), on(u * 0.8, 8), on(u, -4), on(u + 3 * s, -20), on(u - 7 * s, -26), on(u - 10 * s, -18)], 9.5, 2.0, 40, s, power=1.4)
    A.phase = Art.phase
    h = on(2, 42)
    A.at(h[0], h[1], 0.86, tilt * 0.8)
    head(A)
    face(A, **FACES["fright"])
    A.at(0, 0)


# =========================================================================================== displays ==
def dots():
    """Pairs of 64 x 24 pictures: the banner's, and the television's."""
    F5, D, X = E.F5, K.dots, K.dot_text

    def swell(d, y, v=9, a=1.4, n=16):
        for i in range(64):
            d[int(round(y + a * sin(TAU * i / n))), i] = v
        return d

    def bits(d, x, y, rows, v):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == "#" and 0 <= y + j < 24 and 0 <= x + i < 64:
                    d[y + j, x + i] = v

    def feet(d, n, y=14):
        for k in range(8):
            bits(d, 8 * k, y, [r[:7] + "." for r in ("..###...", "..#.#...", "..###...", ".#####..", ".#.#.#..", ".#.#.#..", "##.#.##.", "#..#..#.", "###.###.")], 14 if k < n else 3)
        return d

    def arrows(d, y, up, v=12):
        for i, x in enumerate((8, 20, 32, 44, 56)):
            for q in range(3):
                d[y + (q if up else 2 - q), x - q:x + q + 1] = v - 3 * q
        return d
    out = []
    a = X(D(), 32, 2, "EIGHT", 11, F5, True)
    X(a, 32, 11, "WAYS", 15, F5, True)
    swell(swell(a, 21, 8), 22, 5, 1.0, 11)
    a[11:18, 0:16] = np.where(a[11:18, 0:16] > 9, a[11:18, 0:16], 0)
    out.append((a, feet(X(D(), 32, 3, "1,250,000", 15, F5, True), 2)))
    a = X(D(), 32, 2, "UP", 15, F5, True)
    arrows(X(a, 32, 11, "FALLS DOWN", 11, None, True), 19, False)
    out.append((a, feet(X(D(), 32, 3, "1,310,000", 15, F5, True), 4)))
    a = X(D(), 32, 2, "DOWN", 15, F5, True)
    arrows(X(a, 32, 11, "FALLS UP", 11, None, True), 19, True)
    b = arrows(X(D(), 32, 1, "DOWN", 15, F5, True), 19, True)
    X(b, 32, 11, "FALLS UP", 11, None, True)
    out.append((a, b))
    a = X(D(), 32, 2, "A FIN", 15, F5, True)
    X(a, 32, 13, "SOMEBODY HAS IT", 9, None, True)
    out.append((a, feet(X(D(), 32, 3, "FIN 5", 15, F5, True), 5)))
    a = X(D(), 32, 2, "PASS IT", 15, F5, True)
    X(a, 32, 13, "X4", 12, F5, True)
    out.append((a, feet(X(D(), 32, 3, "1,900,000", 15, F5, True), 8)))
    b = X(D(), 2, 2, "AIR", 15, F5)
    X(b, 40, 4, "SINKS", 9)
    for i in range(8):
        cx, on = 6 + 7 * i, i < 1
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if 1.7 < math.hypot(dx, dy) < 2.9 or (on and math.hypot(dx, dy) <= 1.8):
                    b[17 + dy, cx + dx] = (13 if on else 4)
    a = X(D(), 32, 4, "AIR", 15, F5, True)
    out.append((X(a, 32, 14, "ALMOST GONE", 9, None, True), b))
    a = X(D(), 32, 1, "THE THIRD", 12, None, True)
    X(a, 32, 8, "WAVE", 15, F5, True)
    out.append((swell(swell(a, 19, 12, 2.0, 21), 22, 6, 1.0, 11), swell(X(D(), 32, 2, "HOLD ON", 15, F5, True), 17, 9, 3.0, 30)))
    out.append((feet(X(D(), 32, 3, "HANG EIGHT", 15, F5, True), 8), feet(X(D(), 32, 3, "HANG EIGHT", 15, F5, True), 8)))
    return [p[0] for p in out], [p[1] for p in out]


# ========================================================================================= the storyboard ==
def kick(key, at, loop, way="", keep=0.20):
    """A paddle at rest, and kicked at these seconds: cast entries. way "a": the other way."""
    out, u = [], 0.0
    n = lambda k: "fin-%s-%s" % (key, way + str(k) if k else "0")                                                  # noqa: E731
    for a in at:
        out += [(n(0), 0, 0, u, a - 0.05), (n(2), 0, 0, a - 0.05, a), (n(4), 0, 0, a, a + keep), (n(3), 0, 0, a + keep, a + keep + 0.07), (n(1), 0, 0, a + keep + 0.07, a + keep + 0.14)]
        u = a + keep + 0.14
    return out + [(n(0), 0, 0, u, loop + 1)]


def looks(*q):
    """His faces, one after another: (name, from, to)."""
    return [("face-" + n, 0, 0, a, b) for n, a, b in q]


SIX = ("left2", "right2", "left3", "right3", "left4", "right4")
FLAP = ["gull0", "gull1", "gull2", "gull1"]
GULLS = ["gull0", "gull1", "gull2"]


def bare(*keys):
    return [("bare-" + k, 0, 0) for k in keys]


def story(t):
    base = ["face-calm", "boy"] + GULLS
    lp = 2.4
    t.panel("He got the board first", "Ocho has eight feet and two fins. The fins are your flippers, and they are in the middle of the table: sky above, reef below.", 197,
            ball=[(134, 303, 0), (136, 301, 0.6), (138, 303, 1.2), (136, 305, 1.8), (134, 303, lp)], sec=0.3, hide=base + list(SIX),
            cast=looks(("calm", 0, 1.5), ("bob", 1.5, lp)) + bare("left2", "right2") + along(["ring0", "ring1"], [(105, 299, 0), (109, 299, 1.2), (105, 299, lp)], lp, 0.3) + along(["shoall0", "shoall1"], [(150, 332, 0), (120, 336, lp)], lp) +
            [("boy", 0, 0), ("boyfin", 0, 0)], led=0)
    lp = 2.4
    t.panel("Up falls down", "Kick it up and it flies, off the gulls, and falls back to him. Bare arms go up there too, feeling about for a fin.", 24,
            ball=[(140, 226, 0), (136, 176, 0.3), (128, 128, 0.62), (134, 108, 0.85), (160, 112, 1.15), (180, 142, 1.5), (184, 226, 2.0), (184, 260, lp)], sec=0.72, trail=4,
            hide=base + list(SIX), cast=[("pelfin", 0, 0)] + bare("left3", "right3", "left2", "right2") + along(FLAP, [(64, 62, 0), (100, 50, lp)], lp) + along(FLAP, [(130, 100, 0), (112, 88, 1.15), (124, 74, 1.5), (130, 100, lp)], lp) + along(FLAP[1:], [(150, 64, 0), (186, 60, lp)], lp) +
            [("boy", 0, 0), ("boyfin", 0, 0)], led=1)
    lp = 2.3
    t.panel("Down falls up", "Under water it floats back up, and he ducks his head to look. The same fin kicks DOWN: at the clam, and the diver.", 299,
            ball=[(70, 462, 0), (92, 408, 0.4), (120, 361, 0.8), (88, 386, 1.0), (54, 400, 1.2), (47, 440, 1.5), (52, 506, lp)], sec=1.0, trail=2,
            hide=base + list(SIX) + ["left", "right"], cast=[("nohead", 0, 0), ("duck-look", 0, 0, 0, 0.75), ("duck-grin", 0, 0, 0.75, lp)] + kick("left", [0.8], lp, "a") + kick("right", [], lp) + bare("left4") +
            along(["diver0", "diver1"], [(0, 0, 0), (4, 3, lp / 2), (0, 0, lp)], lp, 0.3), led=2)
    lp = 2.8
    t.panel("Somebody's fin", "Six odd fins are about, and most are on somebody. Knock one loose, and an arm eases it off while he looks the other way.", 100,
            ball=[(140, 250, 0), (150, 192, 0.35), (178, 152, 0.7), (150, 136, 1.1), (118, 170, 1.6), (112, 220, 2.1), (140, 250, lp)], sec=0.36, trail=4,
            hide=base + list(SIX), cast=looks(("innocent", 0, 2.1), ("sly", 2.1, lp)) + [("pelfin", 0, 0)] + bare("left2", "left3", "right3") + [("boy", 0, 0), ("boyfin", 0, 0, 0, 1.0), ("boyfin", -1, 1, 1.0, 1.3), ("boyfin", 0, 0, 1.3, 1.6), ("boyfin", -1, 2, 1.6, lp), ("ease", 0, 0)] +
            along(FLAP, [(60, 74, 0), (96, 66, lp)], lp), led=3)
    lp = 3.0
    t.panel("One up, one down", "Every fin he finds is another flipper, up there or down here. With eight, the ball goes hand over hand.", 172, event="blush",
            ball=[(150, 324, 0), (120, 262, 0.35), (86, 206, 0.7), (150, 192, 1.05), (228, 206, 1.4), (190, 262, 1.8), (180, 326, 2.15), (160, 350, 2.35), (150, 324, lp)], sec=1.24, trail=6,
            hide=base + ["left", "right", "left2", "right2"], cast=looks(("upleft", 0, 1.0), ("up", 1.0, 1.2), ("upright", 1.2, 1.9), ("grin", 1.9, lp)) + kick("left", [0.0 + 0.05], lp) + kick("right", [2.15], lp) + kick("left2", [0.72], lp) + kick("right2", [1.42], lp) +
            [("boy", 0, 0)], led=4)
    lp = 2.6
    t.panel("Out of breath", "Eight bubbles, and then it goes flat and sinks to whatever lives down here. The longest arm has the moray's canoe paddle.", 440, scene="deep",
            ball=[(190, 568, 0), (194, 558, 0.7), (210, 550, 1.4), (221, 542, 1.9), (170, 560, 2.2), (150, 566, lp)], sec=1.92, trail=2, hide=base + ["right4", "left4"],
            cast=kick("right4", [1.9], lp) + [("wreckfin", 0, 0)] + along(["peer"], [(0, 0, 0), (2, 3, lp / 2), (0, 0, lp)], lp, 0.2) + along(["bub1"], [(196, 548, 0), (190, 450, lp)], lp) + along(["bub0"], [(210, 540, 0), (216, 452, lp)], lp) + along(["bub2"], [(180, 530, 0), (176, 446, lp)], lp),
            hold=dict(clam=0, breath=7, eye=3, moray=4, fins=10), led=5)
    lp = 2.0
    t.panel("The third wave", "Two small, then a big one, and it takes him with it. Put the ball on its shoulder and it rides to the pier.", 141, scene="squall", event="white",
            ball=[(232, 192, 0), (254, 206, lp / 2), (232, 192, lp)], sec=0.45, trail=3, hide=base + list(SIX) + ["left", "right"],
            cast=[("gone", 0, 0)] + along(["wave0", "wave1"], [(-14, 6, 0), (6, 0, lp / 2), (-14, 6, lp)], lp, 0.16) + along(["lift0", "lift1"], [(2, 4, 0), (12, -3, lp / 2), (2, 4, lp)], lp, 0.16), led=6)
    t.panel("Hang eight", "All eight, and the board, and the wave. Forty seconds, and every flipper you have is a foot on it.", 106, scene="gold", event="rings",
            ball=[(276, 186, 0), (254, 158, 0.5), (232, 120, 1.0), (254, 158, 1.5), (276, 186, lp)], sec=0.5, trail=2, hide=base + list(SIX) + ["left", "right"],
            cast=[("gone", 0, 0)] + along(["cheer0", "cheer1"], [(24, 0, 0)], lp, 0.2) + along(["wall0", "wall1"], [(0, 0, 0), (0, -3, lp / 2), (0, 0, lp)], lp, 0.16) + along(["ride0", "ride1"], [(0, 2, 0), (2, -2, lp / 2), (0, 2, lp)], lp, 0.16), led=7)


def happenings(t):
    """One-shots."""
    r = t.runs
    white = lambda fr, k: [K.lerp(c, (255, 255, 255), k) for c in fr]                                                # noqa: E731
    dark = lambda fr, k: [K.lerp(c, (0, 0, 0), k) for c in fr]                                                       # noqa: E731

    def mood(eid, label, note, m, n, ms):
        f = skin_frames(m)
        t.event(eid, label, {"skin": ([f[k % len(f)] for k in range(n)], ms)}, note)
    mood("blush", "He blushes", "You did something good", "blush", 48, 65)
    mood("white", "He goes white", "The ball is as good as lost", "white", 40, 60)
    mood("hunt", "He is hunting", "Stripes run out along every arm, toward the thing worth hitting", "hunt", 60, 55)
    mood("rings", "Blue rings", "He means it", "rings", 40, 60)
    mood("hide", "What octopus?", "Press nothing for three seconds and he is the cliff", "sandy", 24, 120)
    ln, un, sea = r["line"]["frames"], r["under"]["frames"], r["sea"]["frames"]
    t.event("splash", "A ball goes through the surface", {"line": ([white(ln[k % len(ln)], a) for k, a in enumerate((0.9, 0.7, 0.8, 0.5, 0.6, 0.3, 0.15))], 70),
                                                          "under": ([white(un[k % len(un)], a) for k, a in enumerate((0.5, 0.35, 0.2, 0.1))], 80)}, "Foam along the line, light below it")
    t.event("set", "A set comes through", {"sea": ([white(sea[(2 * k) % len(sea)], 0.32 * max(0, sin(k * 0.52)) ** 2) for k in range(24)], 60)}, "The swells close up and whiten")
    cl = r["clam"]["frames"]
    t.event("clam", "The clam opens", {"clam": ([cl[0], cl[2], cl[4], white(cl[4], 0.35), cl[4], white(cl[4], 0.2), cl[4], cl[4], cl[4], cl[2], cl[0]], 170)}, "A pearl, or air, or a green fin")
    lg = r["fins"]
    t.event("fin", "He finds a fin", {"fins": ([[lg["on"][k] if (k + q) % 3 else (255, 255, 255) for k in range(6)] for q in range(14)], 80),
                                      "skin": ([skin_frames("blush")[k % 14] for k in range(20)], 60)}, "One more flipper")
    ey = r["eye"]["frames"]
    t.event("wake", "The eye opens", {"eye": ([ey[0], ey[1], ey[2], ey[1], ey[2], ey[3], ey[4], ey[4], ey[4], ey[4], ey[3], ey[1]], 160),
                                      "kelp": ([dark(q, 0.5) for q in r["kelp"]["frames"]], 60)}, "Everything down there goes quiet")
    bm = r["beam"]["frames"]
    t.event("lamp", "The lighthouse flashes", {"beam": ([white(bm[0], 0.8 if k % 2 == 0 else 0.0) for k in range(8)], 70)}, "Jackpot")


def demo(t):
    """Seventeen seconds: up, hand over hand, down, back up, and a drift that is caught."""
    q = [(136, 303, 0), (137, 301, 0.5), (136, 304, 0.9), (110, 250, 1.15), (86, 200, 1.45), (140, 150, 1.8), (150, 120, 2.05), (136, 118, 2.2), (126, 114, 2.3), (180, 84, 2.7), (236, 88, 3.05), (190, 120, 3.4), (222, 206, 3.95),
         (180, 178, 4.3), (166, 240, 4.7), (164, 312, 5.0), (160, 356, 5.3), (158, 366, 5.5), (142, 340, 5.9), (110, 380, 6.15), (62, 402, 6.35), (66, 436, 6.6), (110, 540, 7.1), (180, 566, 7.6), (236, 530, 8.1), (252, 494, 8.5),
         (236, 556, 8.9), (150, 570, 9.4), (78, 548, 9.8), (76, 546, 10.4), (66, 500, 11.0), (56, 440, 11.6), (66, 404, 12.0), (130, 356, 12.6), (156, 322, 13.0), (166, 304, 13.3), (150, 303, 13.9), (118, 304, 14.6), (110, 303, 14.9),
         (122, 262, 15.1), (156, 246, 15.4), (180, 270, 15.7), (176, 303, 16.0), (150, 304, 16.6), (136, 303, 17.2)]
    t.ball(q)
    t.flips = [(0.9, "left"), (1.45, "left2"), (2.3, "left3"), (3.05, "right3"), (3.95, "right2"), (6.6, "left4"), (8.5, "right4"), (14.9, "left")]


# ================================================================================================= the build ==
PLATE = None
SEA = (0, 10, 3)


def named(P, name, *fns):
    """Paint these and remember every pixel they touched."""
    was = P.ix.copy()
    for f in fns:
        f(P)
    P.names[name] = P.ix != was


def darker():
    """Each art colour's neighbour toward the dark: a cast shadow is a table of 64."""
    t_ = np.arange(64)
    for nm, cols in COMMON + TOP:
        a = E.RAMP0[nm]
        for k in range(len(cols)):
            t_[a + k] = a + max(0, k - 1)
    return t_


def build(out):
    global PLATE, SEA
    t = Back(NAME, COMMON, TOP, LOW, height=640)
    t.title, t.ball_edge = "EIGHT WAYS", True
    assert t.run("skin", NP * 5, skin_frames("calm"), 130) == SK
    X, Y = E.XW, E.YW
    y = lines(Y)
    P = PLATE = Art(0, 0, 320, 640)
    paint_sky(P)
    P.at(38, 38)
    P.put(ell(0, 0, 18), "sunny", 0.9, 0, lit=0.5, fall=14)
    paint_clouds(P)
    P.field((y >= HZ) & (y < 424), "sea", np.where(y < W, 0.62 - 0.25 * (y - HZ) / (W - HZ), np.interp(y, [W, 330, 424], [0.72, 0.62, 0.42])) + 0.05 * (S.fnoise(X, Y, 50, 3) - 0.5), 0.8)
    P.field(y >= 424, "sealow", np.interp(y, [424, 500, 590, 640], [0.98, 0.90, 0.60, 0.20]) + 0.06 * (S.fnoise(X, Y, 50, 3) - 0.5), 0.9)
    P.touch[:] = False
    headland(P)
    plane(P)
    reef_walls(P)
    named(P, "hutall", pier)
    P.names["deck"] = P.names["hutall"] & (E.YW < 162 * 1.2) & (E.XW > 230)
    sandbank(P)
    named(P, "pel", pelican)
    rope(P, [(3, 0), (3, 300)])
    rope(P, [(317, 0), (317, 100)])
    deep_whale(P)
    shelves(P)
    coral_fan(P, 22, 516, 34, "coral", 0.6, 1, 0.3)
    coral_fan(P, 313, 372, 22, "vest", 0.55, 7, -0.5)
    coral_fan(P, 20, 400, 26, "pink", 0, 3, 0.4)
    sponge(P, 12, 462, "fin", 3, 24, 4)
    brain(P, 22, 572, 18, "orange", 0.55, 2)
    wreck(P)
    brain(P, 238, 603, 13, "coral", 0.5, 3)
    coral_fan(P, 116, 598, 24, "orange", 0.7, 9, -0.2)
    urchin(P, 40, 304, 5.0, 1)
    urchin(P, 44, 320, 5.6, 2)
    urchin(P, 39, 337, 4.6, 3)
    crab(P, 296, 302, 0.7)
    telly(P)
    rack(P)
    for k in range(8):
        P.at(97 + 13.6 * k, 536 + 3 * sin(k * 1.3))
        r = 6.6 - 0.35 * k
        P.put(ell(0, 0, r), "deep", 0.12, 0)
        P.put(ell(0, 0, r + 1.1) - ell(0, 0, r - 0.2), "deep", 0.80)
        P.put(ell(-r * 0.35, -r * 0.4, r * 0.28), "wall", 1.0)
    P.at(0, 0)
    for x, l in BULBS:
        P.put(ell(x, l * 1.2, 2.8), "wall", 0.0, 0.8)
    # ---------------------------------------------------------------- things that move
    solid = P.touch.copy()
    t.rgb[:] = E.up(np.concatenate([t.colours(P.ix[:424]), t.colours(P.ix[424:], "low")]))
    box_ = (30, 512, 118, 600)
    t.arts("clam", [(lambda A, g: (clam(A, g), A)[1])(Art(*box_), g) for g in (0, 0, 0.45, 1.0, 1.0)], 13, 600, "state", "low")
    t.arts("moray", [(lambda A, g: (moray(A, g), A)[1])(Art(246, 520, 320, 566), g) for g in (0, 0, 0, 1, 3)], 11, 500, "state", "low")
    t.arts("eye", [(lambda A, g: (whale_lids(A, g), A)[1])(Art(130, 588, 212, 630), g) for g in (0, 1, 2, 3, 4)], 11, 500, "state", "low")

    def ane(ph):
        A = Art(100, 540, 260, 600)
        anemone(A, 140, 594, 13, "coral", ph)
        anemone(A, 204, 592, 12, "coral", ph + 0.5)
        return A
    t.arts("anemone", [ane(k / 8) for k in range(8)], 7, 130, zone="low")

    def kel(ph):
        A = Art(8, 424, 76, 548)
        kelp(A, ph, (24, 38, 50), 543, (84, 66, 46))
        return A
    t.arts("kelp", [kel(k / 10) for k in range(10)], 8, 120, zone="low")
    # the waterline itself
    F = 12

    def surf_y(x, k):
        return W * 1.2 + 1.7 * np.sin(TAU * (x / 80 - k / F)) + 0.9 * np.sin(TAU * (x / 32 + k / F) + 1)

    def meniscus(X_, Y_, k):
        q = Y_ - surf_y(X_, k)
        c = np.empty(X_.shape + (3,), np.float32)
        d = E.R["deep"]
        c[:] = d[4]
        c = np.where((q >= -1.5)[..., None], 1.0, c)
        c = np.where((q >= 1.0)[..., None], d[8], c)
        c = np.where((q >= 3.4)[..., None], d[7], c)
        c = np.where((q >= 6.0)[..., None], d[6], c)
        c = np.where(((q < -1.5) & (q > -3.6))[..., None], d[3], c)
        return c, ((q > -3.6) & (q < 8.4)).astype(np.float32)
    t.animate("line", E.mwin(0, W - 6, 320, W + 9), meniscus, F, 9, 90, free=~solid)
    t.zone = "top"
    sun_rays(t, ~solid)
    pennant(t, ~solid)
    t.zone = None
    t.compile()
    # the sea behind him: swells walking in
    sl = E.wwin(0, HZ, 320, W + 3)
    XX, YY = E.XW[sl], E.YW[sl]
    z = np.maximum(lines(YY) - HZ, 0.2)
    bend = 0.10 * np.sin(XX / 47 + 1) + 0.06 * np.sin(XX / 21) + 0.16 * (S.noise(XX, YY * 0, 60, 4) - 0.5)
    ph = 1.55 * np.log(z + 2.4) + bend
    tex = S.ripple(XX, YY * 1.0, 4.6, 3, 5) * np.clip(z / 14, 0.25, 1)
    lev = np.clip(0.15 + 0.85 * tex, 0, 1)

    def sea(p, v):
        c = K.grad([(8, 104, 168), (24, 156, 196), (140, 226, 224)], 0.10 + 0.8 * v)
        c = K.lerp(c, (6, 74, 140), 0.75 * max(0, 1 - abs(p - 0.86) / 0.16))
        c = K.lerp(c, (120, 226, 214), 0.75 * max(0, 1 - abs(p - 0.16) / 0.14))
        return K.lerp(c, (255, 255, 255), max(0, 1 - abs(p - 0.05) / 0.10) * (0.50 + 0.50 * v))
    SEA = (t.water("sea", sl, ~solid[sl] & (lines(YY) >= HZ), ph, lev, sea, 10, 3, ms=120), 10, 3)
    # sun in the water
    sl = E.wwin(0, W - 2, 320, 640)
    XX, YY = E.XW[sl], E.YW[sl]
    s, u = light_shafts(XX, YY)
    net = S.caustic(XX, YY, 19, 5) * np.clip(1 - (YY - W * 1.2) / 150, 0, 1)
    dep = np.clip((lines(YY) - W) / 170, 0, 1)
    on = np.maximum(s * 0.85, net * 0.95) > S.bayer(s.shape, sl) * 0.42 + 0.24

    def under(p, v):
        b = K.grad([(40, 158, 190), (14, 110, 164), (7, 62, 118)], v)
        hi = K.grad([(190, 248, 232), (90, 200, 210), (26, 130, 178)], v)
        q = max(0, 1 - abs(p - 0.3) / 0.3)
        return K.lerp(b, hi, q ** 1.3)
    t.water("under", sl, on & ~solid[sl], u / 74 + 0.25 * S.noise(XX, YY, 40, 9), dep, under, 11, 2, ms=110)
    t.zone = "low"
    rack_lamps(t)
    breath = np.zeros((640, 320), np.int32)
    for k in range(8):
        cx, cy, r = 97 + 13.6 * k, 536 + 3 * sin(k * 1.3), 6.6 - 0.35 * k
        q = np.hypot(X - cx, Y - cy * 1.2)
        gl = np.hypot(X - cx + r * 0.35, Y - cy * 1.2 + r * 0.4) < r * 0.28
        breath[(q < r) & ~gl] = k + 1
    f8 = [[1.0 if k < n else 0.0 for k in range(8)] for n in (8, 7, 6, 5, 4, 3, 2, 1, 0)]
    i = t.lamprun("breath", 8, [(255, 110, 90), (255, 190, 80)] + [(150, 240, 250)] * 6, off=[(6, 40, 92)] * 8, pattern=f8, ms=900)
    t.lab[breath > 0] = i + breath[breath > 0] - 1
    t.zone = "top"
    top_life(t, solid, P)
    wind(t, solid, P)
    t.zone = None
    # ---------------------------------------------------------------- Ocho, over all of it
    d1, d2 = dots()
    t.display(104, 14 + BD, d1, 1600)
    t.display(96, 432, d2, 1600)
    clean = t.index()
    clean[clean == 0] = 1
    O, B = Art(0, 0, 320, 640), Art(0, 0, 320, 640)
    ocho(O)
    ocho(B, False)
    for q in (O, B):
        refract(q)
    dk = darker()

    def shadow(A):
        """What he throws on rock, wood and cloth: three pixels right and down, one shade."""
        m = np.zeros((640, 320), bool)
        m[3:, 3:] = A.ix[:-3, :-3] > 0
        m &= (A.ix == 0) & P.touch & (P.ix < 64) & (t.lab == 0)
        m[424:] = False
        A.ix[m] = dk[P.ix[m]]
    shadow(O)
    shadow(B)
    m = O.ix > 0

    def patch(name, m_, px):
        ys, xs = np.nonzero(m_)
        a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        t.sprites[name] = dict(x=int(c), y=int(a), px=np.where(m_, px, 0)[a:b, c:d].astype(np.uint8))
    patch("gone", m | (B.ix > 0), clean)
    patch("nohead", O.ix != B.ix, np.where(B.ix > 0, B.ix, clean))
    t.lab[m] = O.ix[m]
    # ---------------------------------------------------------------- the paddles
    PH = {k: (ARMS[k][4] + armlen(k)) / WAVE for k in ARMS}

    def frames(key, up, n=5):
        (x, l), L, a0, *_ = FINS[key]
        look = FINS[key][-1]
        out_ = []
        for k in range(n):
            A = Art(max(0, x - 62), l - 54, min(320, x + 62), l + 54)
            finart(A, look, x, l, a0 + (up - a0) * k / (n - 1), 1.0, True, L, PH[key], come=ARMS[key][0], under=ARMS[key][3], r0=ARMS[key][2], net=key in ("left", "right", "left4", "right4"))
            ys, xs = np.nonzero(A.ix)
            a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out_.append((int(A.x0 + c), int(A.y0 + a), A.ix[a:b, c:d].astype(np.uint8)))
        return out_
    t.frames = {}
    for key, (piv, L, rest, up, alt, look) in FINS.items():
        t.frames[key, up] = frames(key, up)
        for w_, q in (("", up), ("a", alt)):
            if q is not None:
                t.frames[key, q] = fr = frames(key, q)
                for k, (x, l, px) in enumerate(fr):
                    t.sprites["fin-%s-%s" % (key, w_ + str(k) if k else "0")] = dict(x=x, y=l, px=px)
    t.flippers = [dict(dict(key=key, piv=piv, len=L, rest=rest, up=up, r0=6, r1=6), **(dict(alt=alt) if alt else {})) for key, (piv, L, rest, up, alt, look) in FINS.items()]
    # ---------------------------------------------------------------- the cast
    for key, pts in TIPS.items():
        A = Art(0, pts[0][1] - 60, 320, pts[0][1] + 60)
        arm(A, pts, 6.6, 1.5, PH[key] * WAVE, ARMS[key][3] * (1 if key in ("left3", "right3") else -1), power=1.0, shade=False)
        A.sprite(t, "bare-" + key)
    for nm, f in FACES.items():
        A = Art(90, HY - 40, 230, HY + 44)
        A.at(160, HY)
        face(A, **f)
        A.sprite(t, "face-" + nm)
    for nm, f in (("look", dict(gaze=(6, -4), lid=0.16, slant=-0.05, mouth="puff")), ("grin", dict(gaze=(7, -2.5), lid=0.22, slant=0.10, mouth="smile"))):
        A = Art(90, W + 1, 260, 440)
        duckhead(A, **f)
        A.sprite(t, "duck-" + nm)
    A = Art(0, 400, 120, 540)
    peer(A)
    A.sprite(t, "peer", ~((np.arange(120)[None] >= 83) & (np.arange(400, 540)[:, None] >= 424)))
    for nm, f in (("boy", "wait"), ("boyup", "seen")):
        A = Art(180, 80, 280, 200)
        boy(A, f)
        A.sprite(t, nm)
    A = Art(0, 170, 100, 240)                                             # what the pelican is standing on, and will not say
    finart(A, "blue", 33, 200, 21, 0.86, False)
    A.sprite(t, "pelfin")
    A = Art(190, 530, 320, 620)
    finart(A, "duck", 268, 588, 247, 0.84, False)
    A.sprite(t, "wreckfin")
    A = Art(170, 130, 280, 220)
    finart(A, "orange", 230, 163, 171, 0.86, False, foot=True)
    A.sprite(t, "boyfin")
    A = Art(170, 130, 300, 240)
    arm(A, [(256, 208), (242, 213), (226, 212), (208, 206), (194, 196), (186, 183), (185, 170), (191, 160), (199, 160), (203, 167), (199, 174)], 6.6, 2.2, PH["right2"] * WAVE, 1, power=1.0)
    A.sprite(t, "ease")
    for k in (0, 1):
        A = Art(170, 330, 320, 450)
        s_, tw = 1 if k else -1, -42                                       # head down, feet up: a visitor who has stopped, and is looking
        A.at(265, 392, 1.1, tw)
        diver(A, k)
        o, w_ = A.o, math.radians(tw)
        for fx, fy, a in ((38, 8 + 2 * s_, 16 + 14 * s_), (39, -2 - 5 * s_, -4 - 14 * s_)):
            finart(A, "redwhite", 265 + 1.1 * (fx * cos(w_) - fy * sin(w_)), 392 + 1.1 * (fx * sin(w_) + fy * cos(w_)) / 1.2, a + tw, 0.66, False, foot=True)
        A.o = o
        A.sprite(t, "diver%d" % k)
        A = Art(-60, 120, 380, W + 12)
        bigwave(A, k)
        A.sprite(t, "wave%d" % k)
        A = Art(200, 60, 320, 160)
        cheer(A, k)
        A.sprite(t, "cheer%d" % k)
        A = Art(0, 160, 320, W + 12)
        shoulder(A, k)
        A.sprite(t, "wall%d" % k)
        A = Art(-40, 80, 360, 340)
        rider(A, k)
        A.sprite(t, "ride%d" % k)
        A = Art(-40, 80, 360, 340)
        lifted(A, k)
        A.sprite(t, "lift%d" % k)
        for f, c in ((-1, "l"), (1, "r")):
            A = Art(0, 0, 120, 70)
            shoal(A, f, k)
            A.sprite(t, "shoal%s%d" % (c, k))
        A = Art(0, 0, 60, 24)
        ring(A, k)
        A.sprite(t, "ring%d" % k)
    for k, r in enumerate((2.4, 3.8, 5.4)):
        A = Art(0, 0, 20, 20)
        bubble(A, r)
        A.sprite(t, "bub%d" % k)
    for k, w in enumerate((0.8, 0.1, -0.6)):
        A = Art(0, 0, 90, 70)
        gull(A, w, 45, 34)
        A.sprite(t, "gull%d" % k)
    t.cast = ["face-calm", "boy", ["gull0", 84, 52], ["gull1", 136, 84], ["gull2", 148, 54]]
    fc = lambda n: ["face-" + n] + t.cast[1:]                                                                          # noqa: E731
    t.scene_cast = {"noon": t.cast, "squall": fc("grit"), "gold": fc("blush"), "deep": fc("sly")}
    moods(t)
    happenings(t)
    story(t)
    for nm, top in (("The sky", 0), ("Ocho", 190), ("The shallows", 299), ("The reef", 440)):
        t.view(nm, top)
    demo(t)
    idx = t.save(out)
    return t, idx


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    TT, IX = build(OUT)
    TT.whole(IX, os.path.join(OUT, NAME + "-whole.png"), sx=1)
    TT.storyboard(IX, os.path.join(OUT, NAME + "-story.png"))
