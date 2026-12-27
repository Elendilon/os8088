#!/usr/bin/env python3
"""EIGHT WAYS: the second pass's take B (FLOPPY-FLIPPER-SURF.md, 13.2), a PLANNING picture, no asset pipeline.

    python3 docs/plans/floppy-flipper/surf/eightways.py [outdir]      # writes out/eightways*.{json,png}

OUT THE BACK's table (now laid out as play/layout.json has it: what the ball meets is read from there), cut through the sea at line W, with an octopus lying on a surfboard in the middle of it. Four of his
arms go up into the air and four down into the sea, and every flipper is a paddle that one of them holds.
HOW IT IS PAINTED: pixel art, straight into palette indices, by the class Art (from outtheback.py): a shape (a distance
field), a ramp, a tone, a dark outline. ONLY WHAT IS SOLID HAS A DARK OUTLINE. Ocho's skin is not art but a RUN, "skin":
NP places along him x (dark, flesh, light, gleam, freckle), so waves of colour go out along all eight arms from his head.
What anybody does is a sprite: the pelican, the boy, gulls, clam, moray, diver; the plate is clean without them.
He is laid over the finished plate last. The sprites "gone" and "nohead" are the plate WITHOUT him, moving water and all,
so that a panel can take him, or his head, away and put him somewhere else.
Places are (world x, world line); inside a figure they are true units from its own origin.
"""
import json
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


LH = 0.84                                                               # the lighthouse is this much of what it was drawn: the blimp lies over it


def post(P):
    """The pelican's post, in the sea off the cliff."""
    P.at(0, 0)
    P.put(taper((34, 199 * 1.2), (34, 316 * 1.2), 7.5, 8.5), "pile", lambda X, Y: 0.66 - 0.07 * (X - 34) + 0.14 * np.sin(X * 2.1 + S.noise(X * 2, Y / 7, 4, 3) * 5), 1.3, name="post")
    P.put(ell(34, 199 * 1.2, 8, 2.8), "pile", 0.95, 1.2)
    P.put(ell(34, 199 * 1.2, 4.6, 1.4), "pile", 0.6)
    P.put(box(20, 230 * 1.2, 46, 235 * 1.2), "ropey", lambda X, Y: 0.9 - 0.6 * ((X * 0.6 + Y) % 3.4 < 1.0), clip="post")
    P.at(0, 0)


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
    P.at(76, 121, LH)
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


# ================================================================================= what the ball meets ==
with open(os.path.join(HERE, "play", "layout.json")) as _f:
    LAY = json.load(_f)


def chain(x, y):
    """The solid line that starts at (x, line), as the game has it: its corners."""
    out, segs = [(x, y)], [(tuple(w["a"]), tuple(w["b"])) for w in LAY["walls"]]
    while True:
        nx = next((s for s in segs if s[0] == out[-1]), None)
        if not nx:
            return out
        segs.remove(nx)
        out.append(nx[1])


def circle(cid, n=None):
    return next((c["x"], c["y"], c["r"]) for c in LAY["circles"] if c["id"] == cid and c.get("n") == n)


U = lambda pts: [(a, b * 1.2) for a, b in pts]                            # noqa: E731    world lines to true units
LEFTW, RIGHTW, TVW, LEDGEW, BOATW = [(8, 306)] + chain(40, 318), chain(312, 306), chain(88, 494) + [(202, 503), (161, 505), (120, 503), (88, 494)], [(81, 551), (97, 560), (106, 580), (126, 604), (138, 636)], [(138, 636), (196, 636), (206, 604)] + chain(214, 606)[1:]


def reef_walls(P):
    """The rock that holds the sea, exactly where the ball meets it."""
    ln = lines
    low = LEFTW[:LEFTW.index((33, 549)) + 1]
    right = RIGHTW[RIGHTW.index((296, 362)):] if (296, 362) in RIGHTW else RIGHTW[4:]

    def tone(X, Y, hi=0.0):
        v, e, s = facets(X + 6 * np.sin(Y / 19), Y, 17, 21, 1.0, 0.8)
        v2, e2, s2 = facets(X, Y, 6, 5)
        return 0.52 + 0.24 * (v - 0.5) - 0.26 * s - 0.10 * s2 - 0.35 * (e < 0.10) + hi
    mix = lambda X, Y: S.hash2(np.floor(X), np.floor(Y / 1.2), 6)                                               # noqa: E731
    foot = [(-6, 552), (24, 552), (40, 574), (84, 574)] + LEDGEW[1:] + [(142, 646), (-6, 646)]
    for pts in ([(-6, 303)] + low + [(33, 562), (-6, 562)], [(326, 352)] + right + [(326, 556)], foot, [(192, 646)] + BOATW[1:3] + [(326, 604), (326, 646)]):
        sh = poly(U(pts))
        P.put(sh, "wetrock", tone, 1.6, lit=0.30, fall=5, dith=0.5)
        P.put(sh, "reef", tone, 0, lit=0.30, fall=5, dith=0.5, mask=lambda X, Y: ln(Y) > 316 + 40 * mix(X, Y))
        P.put(sh, "reeflow", lambda X, Y: tone(X, Y, 0.10 - 0.36 * np.clip((ln(Y) - 540) / 100, 0, 1)), 0, lit=0.28, fall=5, dith=0.5, mask=lambda X, Y: ln(Y) >= 424)


def sandbank(P):
    """The shore side of the neck: a bar of sand the piles stand in, a bucket, and a crab who is waiting."""
    P.at(0, 0)
    sh = poly(U([(332, 298)] + RIGHTW[:RIGHTW.index((296, 362)) + 1] + [(312, 372), (332, 376)]))

    def tone(X, Y):
        l_ = lines(Y)
        rip = 0.10 * np.sin((l_ * 1.6 + X * 0.35 + 5 * S.noise(X, Y, 17, 3)) * 0.9)
        return 0.80 + rip + 0.24 * (S.fnoise(X, Y, 9, 4) - 0.5) - 0.5 * np.clip((l_ - 316) / 34, 0, 1)
    P.put(sh, "sand", tone, 1.6, lit=0.22, fall=6, dith=0.6, name="bank")
    P.put(sh, "wetsand", lambda X, Y: 1.0 - 0.75 * np.clip((lines(Y) - W) / 58, 0, 1) ** 0.8 + 0.12 * (S.fnoise(X, Y, 7, 4) - 0.5) + 0.05 * np.sin((lines(Y) * 1.6 + X * 0.35) * 0.9), clip="bank", dith=0.9, lit=0.12, fall=5,
          mask=lambda X, Y: lines(Y) > W + 2)


def pier(P):
    """Piles, a deck and an ice-cream hut. The deck's end, its bracket and the hut's roof are where the ball meets them."""
    P.at(0, 0)
    for nm, x, lean, r in (("pileL", 276, -1, 4.6), ("pileR", 302, 1, 4.8)):
        P.put(taper((x + lean, 170 * 1.2), (x, 314 * 1.2), r, r + 0.5), "pile", lambda X, Y, x=x: 0.62 - 0.10 * (X - x) + 0.12 * np.sin(Y / 3 + S.noise(X * 2, Y / 6, 4, 3) * 6) - 0.35 * (lines(Y) > 286), 1.2, name=nm)
        P.put(box(x - 8, 288 * 1.2, x + 8, 316 * 1.2), "weed", lambda X, Y: 0.2 + 0.7 * S.noise(X, Y, 3, 5), clip=nm, mask=lambda X, Y: lines(Y) > 291 + 6 * S.noise(X, Y * 0, 3, 7))
    P.put(cap(U([(276, 214), (302, 256)]), 1.7) | cap(U([(302, 214), (276, 256)]), 1.7), "pile", 0.4, 1.0, name="xbr")
    P.put(cap(U([(270, 266), (308, 266)]), 2.4), "pile", 0.55, 1.0, lit=0.25, fall=3)
    # the hut: ices
    P.at(294, 160)
    P.put(cap([(9, -54), (9, -80)], 0.9), "wall", 0.8, 0.9, name="flag")
    P.put(box(-23, -44, 28, 0), "teal", lambda X, Y: 0.66 - 0.010 * (X + 23), 1.2, name="hut")
    P.put(box(-23, -44, 28, 0), "teal", 0.24, clip="hut", mask=lambda X, Y: (X + 60) % 6 < 1)
    P.put(box(-23, -44, 28, -33), "teal", 0.1, clip="hut")                                                       # in the shade of its awning
    P.put(box(-16, -31, 20, -12), "ink", 0, clip="hut")
    P.put(box(-14.6, -29.6, 18.6, -13), "wood", 0.0, clip="hut")
    P.put(box(-14.6, -29.6, 18.6, -26), "ink", 0, clip="hut")
    for k, (cx, rp, v) in enumerate(((-9, "pink", 0), (-1, "hair", 1.0), (7, "weed", 1.0), (14, "white", 1.0))):          # four cones in the window
        P.put(poly([(cx - 2.8, -20), (cx + 2.8, -20), (cx, -13)]), "rock", 0.75)
        P.put(ell(cx, -21.6, 3.3), rp, v, lit=0.0)
        P.dot(cx - 1.2, -23, "wall", 4)
    P.put(box(-18, -13, 22, -9.6, 1), "wood", 0.9, 1.0, lit=0.2)
    P.at(0, 0)
    top = chain(312, 110)                                                   # its awning, down to the boy's hat
    aw = poly(U([(326, 109)] + top + [(259, 130), (279, 124), (326, 122)]))
    P.put(aw, "wall", lambda X, Y: 1.0 - 0.10 * (X > 296), 1.3, name="awn")
    P.put(aw, "vest", lambda X, Y: 0.66 - 0.16 * (X > 300), clip="awn", mask=lambda X, Y: ((X * 0.92 + 3 - 0.10 * lines(Y)) % 12) < 6)
    P.put(aw, "ink", 0, clip="awn", mask=lambda X, Y: lines(Y) > np.interp(X, [259, 279, 326], [129.4, 123.4, 121.4]))
    for x in range(262, 324, 6):                                            # its scalloped edge
        y = float(np.interp(x, [259, 279, 326], [129.6, 123.6, 121.6])) * 1.2
        P.put(ell(x + 3, y, 3.3, 3.4) & box(x - 1, y - 0.4, x + 7, y + 6), "vest" if ((x + 3) * 0.92 + 3 - 0.1 * y / 1.2) % 12 < 6 else "wall", 0.60 if ((x + 3) * 0.92 + 3 - 0.1 * y / 1.2) % 12 < 6 else 0.9, 0.9)
    end, corner = chain(248, 157)[0], chain(248, 157)[1]                     # the deck: planks, a beam, a bracket at its end
    P.put(poly(U([(corner[0] - 1, 168), (326, 168), (326, corner[1] + 0.8), (corner[0], corner[1] + 0.8), end, (end[0] + 6, 158)])), "wood", lambda X, Y: 0.40 - 0.02 * (lines(Y) - 168) + 0.10 * np.sin(Y / 1.7 + 2 * S.noise(X, Y, 30, 3)), 1.3, name="deck")
    P.put(poly(U([(end[0] - 1, 158), (326, 158), (326, 167), (end[0] + 4, 167)])), "wood", lambda X, Y: 0.74 + 0.35 * (S.hash2(np.floor(X / 11), 0 * X, 3) - 0.5) - 0.02 * (lines(Y) - 158), 1.2, name="plank")
    P.put(poly(U([(end[0] - 1, 158), (326, 158), (326, 167), (end[0] + 4, 167)])), "wood", 0.0, clip="plank", mask=lambda X, Y: (X % 11 < 1) | (lines(Y) > 165.6))
    P.put(box(240, 158 * 1.2, 330, 159.3 * 1.2), "wood", 1.0, clip="plank")
    for x in range(252, 320, 11):
        P.dot(x + 5, 163 * 1.2, "wood", 0)
    P.put(cap(U([(end[0] + 6, 168.6), (corner[0] + 3, 178.6)]), 1.2), "wood", 0.72, clip="deck")
    P.put(cap(U([(corner[0] + 1, 179), (326, 179)]), 0.8), "wood", 0.0, clip="deck")
    P.text(272, 172, "PIER 3", "ink", 0)
    P.text(272, 171, "PIER 3", "wood", 3)
    for x in (267, 300):
        P.dot(x, 173.4 * 1.2, "ink", 0)
        P.dot(x, 172.4 * 1.2, "wood", 3)


def telly(P):
    """Display 2's cabinet: a set off a boat, hung on two lines, with a boat's keel under it that carries the six shapes."""
    P.at(0, 0)
    for a, b in (((101, 426), (112, 322)), ((221, 426), (208, 322))):                                             # thin, and far behind the play: no outline
        P.put(cap(U([a, b]), 0.55), "sea", lambda X, Y: 0.86 - 0.2 * (np.floor(Y / 2.4) % 2), 0)
    for a, b in (((152, 424), (138, 409)), ((160, 424), (181, 410))):                                              # its aerial
        P.put(cap(U([a, b]), 0.55), "wall", 0.6, 0)
        P.put(ell(b[0], b[1] * 1.2, 1.6), "wall", 0.9, 0)
    out = [(a, b) for a, b in TVW[:-1]]
    sh = poly(U(out))
    sh = Sh((sh.box[0] - 2, sh.box[1] - 2, sh.box[2] + 2, sh.box[3] + 2), lambda X, Y, f=sh.f: f(X, Y) - 1.0)

    def grain(X, Y):
        return 0.56 + 0.20 * np.sin((Y + 3 * np.sin(X / 23) + 4 * S.noise(X / 6, Y, 5, 9)) / 1.9)
    P.put(sh, "tele", grain, 1.4, lit=0.35, fall=4, name="set")
    P.put(sh, "tele", 0.16, clip="set", mask=lambda X, Y: (lines(Y) > 498.6) & (np.floor(X) % 4 < 2))            # its loudspeaker is underneath
    P.put(box(90, 428.6 * 1.2, 230, 483 * 1.2, 6), "ink", 0, clip="set")
    P.put(box(91.4, 429.6 * 1.2, 228.6, 482 * 1.2, 5) - box(94.6, 431.4 * 1.2, 225.4, 480.6 * 1.2, 2), "wall", 0.45, clip="set", lit=0.35, fall=1.5)
    for x, a in ((104, (2.4, -3.6)), (217, (-3.4, -2.4))):                   # a knob to each side, under the glass
        P.at(x, 490.4)
        P.put(ell(0, 0, 5.0), "wall", 0.42, 1.0, lit=0.5, fall=4)
        P.put(cap([(0, 0), a], 0.8), "ink", 0)
    P.at(0, 0)
    for x0, n, sd in ((97, 7, 2), (196, 5, 5), (214, 4, 8)):                 # weed on its lid: low, and part of it
        for k in range(n):
            x = x0 + k * 2.4
            h = 4 + 5 * float(S.hash2(k, x0, sd))
            P.put(strand([(x, 425 * 1.2), (x + 1.4, 425 * 1.2 - h * 0.5), (x - 1, 425 * 1.2 - h)], 1.1, 0.5), "weed", 0.35 + 0.5 * float(S.hash2(x, k, 3)), 0)
    for x in RACKX:
        P.put(ell(x + 0.5, 490.2 * 1.2, 7.2), "rock", 0.10, 0.9, line="tele")
        P.put(ell(x + 0.5, 490.2 * 1.2, 7.2) - ell(x - 0.4, 489.2 * 1.2, 7.0), "tele", 0.8)


RACKX = [120, 136, 152, 168, 184, 200]
RACK = ["blue", "orange", "redwhite", "duck", "green", "paddle"]
FINBITS = ("..####..", "..#..#..", "..####..", ".######.", ".######.", "########", "########", "########", "##.##.##")
PADBITS = ("..####..", "...##...", "...##...", "...##...", "..####..", ".######.", ".######.", ".######.", "..####..")


def rack_lamps(t):
    """`finlamps`: blue, orange, red, duck, green, paddle."""
    on = [(96, 190, 255), (255, 150, 50), (255, 92, 92), (255, 248, 200), (150, 240, 90), (240, 196, 110)]
    i = t.lamprun("finlamps", 6, on, off=[K.lerp((62, 46, 58), c, 0.22) for c in on], ms=420, pattern=[[1.0 if k < n else 0.0 for k in range(6)] for n in (0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 0, 6, 0, 6, 6, 6)])
    for k, nm in enumerate(RACK):
        g = np.array([[c == "#" for c in r] for r in (PADBITS if nm == "paddle" else FINBITS)])
        y, x = 490 - 4, RACKX[k] - 3
        t.lab[y:y + 9, x:x + 8][g] = i + k


def wreck(P):
    """Half a rowing boat, on the shelf. Somebody's swimming things went down with it."""
    P.at(0, 0)
    gun = BOATW[2:]                                                          # stem, bow, and along the gunwale to the right
    keel = [(326, 612), (290, 616), (250, 619), (222, 616), (208, 610)]
    sh = poly(U(gun + [(326, 548.5)] + keel))
    P.put(sh, "timber", lambda X, Y: 0.44 + 0.22 * (S.noise(X / 9, Y + X * 0.26, 1.6, 6) - 0.5) - 0.004 * (Y - 575 * 1.2), 1.5, dith=0.4, name="boat")
    P.put(poly(U([(206, 604), (226, 588), (240, 572), (326, 548), (326, 558), (284, 569.5), (243, 581), (229, 593), (210, 606)])), "vest", lambda X, Y: 0.44 + 0.30 * (S.noise(X, Y, 5, 8) - 0.5) - 0.10 * (X > 290), clip="boat", dith=0.7)            # her top strake was red once
    for k in range(6):                                                       # strakes: they follow the sheer, and close up at the bow
        q = [(208 + 2 * k, 606 + 1.8 * k), (228 + k, 590 + 4.6 * k), (242, 574.5 + 8.2 * k), (284, 562 + 10.2 * k), (326, 549 + 12.0 * k)]
        P.put(cap(curve(U(q), 6, False), 0.75), "ink", 0, clip="boat")
        P.put(cap(curve(U([(a, b + 1.7) for a, b in q]), 6, False), 0.6), "timber", 0.80, clip="boat")
    P.put(cap(U(gun + [(326, 548.5)]), 2.0), "timber", 0.95, 0, clip="boat")
    P.put(cap(U([(a, b + 2.2) for a, b in gun + [(326, 548.5)]]), 0.7), "ink", 0, clip="boat")
    P.put(blob(*U([(252, 584), (261, 580), (270, 583), (275, 579), (280, 587), (274, 595), (266, 593), (257, 597), (249, 591)])), "ink", 0, 0, name="hole")
    P.put(ell(264, 590 * 1.2, 10), "abyss", 0.7, clip="hole")
    P.put(blob(*U([(252, 584), (261, 580), (270, 583), (275, 579), (280, 587), (274, 595), (266, 593), (257, 597), (249, 591)])) - blob(*U([(252, 585.4), (261, 581.6), (270, 584.6), (275, 580.8), (280, 589), (274, 597), (266, 595), (257, 599), (249, 592.6)])), "timber", 0.9)
    for x, y in ((236, 586), (247, 602), (292, 572), (292, 584), (292, 596), (308, 567), (308, 580), (308, 593)):                         # nails
        P.dot(x, y * 1.2, "ink", 0)
        P.dot(x + 1, y * 1.2 + 1.2, "timber", 4)


def ledge(P):
    """Sand on the shelf the clam sits on, and against the boat."""
    P.at(0, 0)
    e = [(97, 565), (106, 580), (116, 592), (126, 603)]
    for pts in ([(-6, 572), (20, 570), (50, 574), (84, 570)] + e + [(114, 607), (88, 600), (56, 603), (28, 597), (-6, 600)], [(326, 606), (290, 609), (252, 613), (222, 611), (207, 607), (204, 614), (226, 621), (262, 622), (300, 618), (326, 620)]):
        P.put(poly(curve(U(pts), 5)), "bluesand", lambda X, Y: 0.58 + 0.4 * (S.fnoise(X, Y, 11, 4) - 0.5) + 0.08 * np.sin(X / 2.6 + Y / 3) - 0.25 * np.clip((lines(Y) - 586) / 26, 0, 1), 0, lit=0.25, fall=6, dith=0.8,
              mask=lambda X, Y: X < 160 + 200 * (X > 200))


# ============================================================================ the blimp: the lid of the table ==
MIX.update({"doped": [("wall", 0), ("wall", 1), ("cloud", 0), ("cloud", 1), ("wall", 3), ("cloud", 2), ("wall", 4)], "wline": [("wall", 2)], "timber": [("rock", 0), ("rock", 1), ("orange", 0), ("rock", 2), ("rock", 3), ("rock", 4)], "brassy": [("fin", 0), ("hair", 1), ("hair", 2), ("hair", 3)]})
BLIMP = dict(x=168, y=36, rx=106, ry=35)                                  # a picture: nothing meets her but the gondola


def blimp(P):
    bx, by, rx, ry = BLIMP["x"], BLIMP["y"], BLIMP["rx"], BLIMP["ry"] * 1.2
    P.at(bx, by)
    prof = lambda X: ry * np.sqrt(np.clip(1 - (X / rx) ** 2, 0, 1))                                              # noqa: E731
    body = ell(0, 0, rx, ry)
    # the far fins, then the envelope
    for sg, v in ((-1, 0.62), (1, 0.26)):                                    # above and below: ribbed, a red rudder on the end of each
        f = poly(curve([(62, 35 * sg), (76, 47 * sg), (92, 49 * sg), (108, 47 * sg), (112, 40 * sg), (106, 26 * sg), (90, 14 * sg)], 4))
        P.put(f, "doped", lambda X, Y, v=v: v - 0.16 * (np.abs((X * 0.9 + Y * 0.5 * np.sign(Y)) % 9 - 4.5) < 0.55) + 0.05 * (X < 88), 1.3, lit=0.22, fall=3, name="vf")
        P.put(box(99, -60, 130, 60), "vest", 0.60 if sg < 0 else 0.34, clip="vf", lit=0.2)
        P.put(cap([(98.4, -60), (98.4, 60)], 0.55), "ink", 0, clip="vf")

    def skin_(X, Y):
        v = np.clip(Y / np.maximum(prof(X), 1), -1, 1)                       # round it, from the top to the belly
        u = X / rx
        nz = np.sqrt(np.clip(1 - v * v, 0, 1))
        l_ = 0.80 * -v * 0.72 + 0.52 * nz - 0.30 * u * 0.6
        bounce = 0.24 * np.clip(v - 0.72, 0, 1) / 0.28
        quilt = 0.035 * np.cos(np.arcsin(v) / math.pi * 9 * math.pi * 2) - 0.02
        return np.clip(0.42 + 0.62 * l_ + bounce + quilt, 0.02, 1)
    P.put(body, "doped", skin_, 1.5, dith=0.9, name="env")
    seam = lambda k: (lambda X, Y: np.abs(np.arcsin(np.clip(Y / np.maximum(prof(X), 1), -0.999, 0.999)) - math.pi * (k / 9 - 0.5)) * prof(X) * np.sqrt(np.clip(1 - np.clip(Y / np.maximum(prof(X), 1), -1, 1) ** 2, 0.05, 1)) < 0.55)     # noqa: E731
    for k in range(1, 9):                                                    # gores: they meet at nose and tail
        P.put(body, "doped", lambda X, Y: skin_(X, Y) - 0.20, clip="env", mask=lambda X, Y, k=k: seam(k)(X, Y) & (np.abs(X) < rx - 4), dith=0.5)
    for x in (-84, -66, 66, 84):                                             # and hoops
        P.put(body, "doped", lambda X, Y: skin_(X, Y) - 0.13, clip="env", mask=lambda X, Y, x=x: np.abs(X - x - 5 * np.sign(x) * (np.sqrt(np.clip(1 - np.clip(Y / np.maximum(prof(X), 1), -1, 1) ** 2, 0, 1)) - 1)) < 0.5, dith=0.4)
    band = lambda Y0, Y1: (lambda X, Y: (Y / np.maximum(prof(X), 1) > Y0) & (Y / np.maximum(prof(X), 1) < Y1))                         # noqa: E731
    P.put(body, "vest", lambda X, Y: 0.70 - 0.55 * np.clip((Y / np.maximum(prof(X), 1) - 0.60) / 0.2, 0, 1) - 0.0016 * X, clip="env", mask=band(0.64, 0.82), dith=0.7)
    P.put(body, "cream", lambda X, Y: 0.72 - 0.0016 * X, clip="env", mask=band(0.58, 0.63), dith=0.4)
    P.put(body, "cream", lambda X, Y: 0.46 - 0.0010 * X, clip="env", mask=band(0.83, 0.88), dith=0.4)
    # nose: a cap, battens, the mooring ring
    for a in (-34, -17, 0, 17, 34):
        P.put(cap([(-rx + 3, 0.4 * a * 0.2), (-rx + 20 - abs(a) * 0.16, a * 0.72)], 0.6), "doped", 0.22, clip="env")
    P.put(ell(-rx + 1, 0, 6.4, 8.4), "vest", 0.60, 1.2, lit=0.4, fall=5, name="nose", clip=None)
    P.put(ell(-rx - 3.6, 4, 2.6, 3.0) - ell(-rx - 3.6, 4, 1.2, 1.4), "wall", 0.3)
    # the near fin, across its tail
    fin_ = poly(curve([(58, -7), (86, -13), (108, -15), (111, -8), (111, 9), (106, 15), (84, 11), (58, 5)], 5))
    P.put(fin_, "doped", lambda X, Y: 0.86 - 0.020 * (Y + 8) - 0.05 * (np.abs((X - 58) % 11 - 5.5) < 0.6), 1.2, lit=0.2, fall=3, name="tf")
    P.put(box(94, -30, 140, 30), "vest", lambda X, Y: 0.66 - 0.014 * Y, clip="tf")
    P.put(cap([(93, -30), (93, 30)], 0.6), "ink", 0, clip="tf")
    # the sign: a brass-edged box let into his flank
    P.at(0, 0)
    dx, dy = LAY["displays"][0]
    x0, y0, x1, y1 = dx - 9, (dy - 7) * 1.2, dx + 137, (dy + 55) * 1.2
    P.put(box(x0, y0, x1, y1, 6), "vest", 0.40, 1.3, lit=0.35, fall=3, name="sign")
    P.put(box(x0 + 1.2, y0 + 1.2, x1 - 1.2, y1 - 1.2, 5) - box(x0 + 7, y0 + 6.6, x1 - 7, y1 - 6.6, 2), "vest", 0.18, clip="sign")
    P.put(box(x0 + 6.4, y0 + 5.8, x1 - 6.4, y1 - 5.8, 2), "brassy", 0.62, 0, lit=0.5, fall=1.5, clip="sign")
    P.put(box(dx - 1.4, (dy - 1.2) * 1.2, dx + 129.4, (dy + 49.2) * 1.2), "ink", 0)
    # the gondola, on struts, with somebody in it
    gx, gy, gr = circle("gondola")
    P.at(gx, gy)
    P.put(cap([(-9, -7), (-13, -15)], 0.6) | cap([(9, -7), (13, -15)], 0.6), "ink", 0)
    car = blob((-14, -7), (0, -9), (14, -7), (15, 0), (11, 8), (0, 11), (-11, 8), (-15, 0))
    P.put(car, "vest", lambda X, Y: 0.72 - 0.024 * (Y + 8) - 0.010 * X, 1.4, lit=0.35, fall=5, name="car")
    P.put(box(-10.5, -5.4, 10.5, 2.6, 2.4), "ink", 0, clip="car")
    P.put(box(-9.4, -4.6, 9.4, 1.8, 2), "deep", lambda X, Y: 0.60 + 0.02 * (X + Y), clip="car")
    P.put(ell(-1, 1.6, 4.6, 4.8), "skin", 0.72, clip="car")                 # the pilot, looking down, cap and goggles
    P.put(ell(-1, -1.8, 5.0, 3.6), "wood", 0.35, clip="car")
    for x in (-3.0, 1.2):
        P.put(ell(x, 0.4, 1.7), "eyew", 1.0, 0.5, clip="car")
        P.dot(x, 1.4, "ink", 0)
    P.put(cap([(-15, 2.4), (15, 2.4)], 1.0), "cream", 0.8, clip="car")
    P.put(ell(0, 11.6, 3.4, 1.8), "wall", 0.3, 1.0)
    P.at(0, 0)


def blimp_life(t, P, solid):
    """The sign's bulbs, a chase round its frame; the propeller behind the gondola."""
    dx, dy = LAY["displays"][0]
    n = 8
    i = t.lamprun("bulbs", n, (255, 236, 140), off=(150, 74, 40), ms=90, pattern=[[1.0 if (k - f) % n in (0, 1) else 0.45 if (k - f) % n == 7 else 0.0 for k in range(n)] for f in range(n)])
    x0, y0, x1, y1 = dx - 5, dy - 4, dx + 133, dy + 52
    ring_ = [(x0 + (x1 - x0) * k / 16, y0) for k in range(16)] + [(x1, y0 + (y1 - y0) * k / 8) for k in range(8)] + [(x1 - (x1 - x0) * k / 16, y1) for k in range(16)] + [(x0, y1 - (y1 - y0) * k / 8) for k in range(8)]
    X, Y = E.XW, E.YW
    for k, (x, y) in enumerate(ring_):
        x, y = round(x) + 0.5, round(y) + 0.5
        q = np.hypot(X - x, Y - y * 1.2)
        t.lab[q < 1.9] = i + k % n
    return i


def mooring(P):
    """The rope from her nose to the arm that has hold of it."""
    P.at(0, 0)
    a = (BLIMP["x"] - BLIMP["rx"] - 3, BLIMP["y"] + 5)
    P.put(cap(curve(U([a, (57, 58), (60, 76), (66, 90)]), 6, False), 0.75), "cream", 0.75, 0.8)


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


def sponge(P, x, line, rp, n=4, h=26, seed=1):
    """Tube sponges."""
    for k in range(n):
        a = (k - (n - 1) / 2)
        q = h * (0.65 + 0.45 * float(S.hash2(k, seed)))
        P.at(x, line)
        P.put(taper((a * 4, 2), (a * 7.4, -q), 3.2, 4.4), rp, 0.55, 1.1, lit=0.35, fall=4)
        P.put(ell(a * 7.4, -q - 1.6, 3.4, 1.8), rp, 0.0)
    P.at(0, 0)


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


def kelp(A, xs, foot, tops):
    """Three stalks and their leaves: soft, so without an outline."""
    for j, (x, h) in enumerate(zip(xs, tops)):
        A.at(x, foot)
        n = int(h / 12)
        pt = [(5.0 * sin(TAU * (0.2 - k * 0.15 + j * 0.3)) * (k / n) ** 0.7, -12 * k) for k in range(n + 1)]
        for k in range(1, n + 1):
            g = 1 if (k + j) % 2 else -1
            px, py = pt[k]
            z = 1.15 - 0.45 * k / n
            A.put(blob((px, py + 1), (px + g * 5 * z, py - 5 * z), (px + g * 12 * z, py - 7 * z), (px + g * 17 * z, py - 5 * z), (px + g * 11 * z, py - 1), (px + g * 5 * z, py + 2)), "weed", 0.62, 0, lit=0.45, fall=3, dith=0.4)
            A.put(strand([(px, py), (px + g * 7 * z, py - 3.4 * z), (px + g * 15 * z, py - 5 * z)], 0.5, 0.3), "weed", 0.0)
        A.put(strand(pt, 2.0, 1.0, 5), "weed", 0.30, 0, lit=0.3, fall=2)
        for k in range(1, n + 1):
            A.put(ell(pt[k][0] + (1.4 if (k + j) % 2 else -1.4), pt[k][1], 1.9), "weed", 1.0)
    A.at(0, 0)


def kelp_light(t, solid):
    """Its leaves are a run: three greens, in six places up the stalk, and the light goes up them."""
    A = Art(8, 440, 80, 566)
    kelp(A, (24, 34, 45), 562, (104, 74, 48))
    w = np.arange(4) + E.RAMP0["weed"]
    cols = [np.array(E.TABLE[k], np.float32) for k in w]
    fr = []
    for f in range(12):
        row = []
        for q in range(6):
            a = max(0.0, cos(TAU * (q / 6 - f / 12))) ** 2
            row += [K.lerp(cols[1 + n], K.lerp(cols[min(3, 2 + n)], (210, 255, 170), 0.25), 0.75 * a) for n in range(3)]
        fr.append(row)
    i = t.run("kelp", 18, fr, 150)
    X, Y = np.meshgrid(np.arange(A.w) + A.x0, np.arange(A.h) + A.y0)
    ph = np.floor((-(Y - 440) * 1.2 / 74 + X * 0.012) * 6 + (S.bayer(X.shape) - 0.5) * 0.9).astype(int) % 6
    sl = (slice(A.y0, A.y0 + A.h), slice(A.x0, A.x0 + A.w))
    ok = (A.ix > 0) & ~solid[sl]
    m = ok & (A.ix > w[0])
    t.lab[sl][ok] = A.ix[ok]
    t.lab[sl][m] = (i + ph * 3 + (A.ix - w[1]))[m]


def whale_lids(A, k):
    """The eye in the dark. k 0 shut .. 3 wide open, looking up."""
    A.at(*EYE)
    op = [0, 0.34, 0.72, 1.0][k]
    hw, hh = 31, 15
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
    """He lies across the whole foot of the table; one takes him for the dark: folds round an eye, and a few barnacles."""
    P.at(*EYE)
    for x, y, q in ((-41, 2, 2.2), (-36, -6, 1.7), (40, 0, 2.0), (35, -8, 1.6)):
        P.put(ell(x, y, q), "abyss", 1.0, 0)
        P.put(ell(x, y, q * 0.45), "abyss", 0)
    for k in (0, 1, 2):                                                      # the folds under where an eye might be
        P.put(strand([(-26 + 3 * k, 13 + 4 * k), (0, 17.6 + 4 * k), (26 - 3 * k, 13 + 4 * k)], 0.6, 0.6), "abyss", 0.62, 0)
    P.at(0, 0)


def P_solid(P, X, Y):
    j = np.clip((Y / 1.2).astype(int), 0, 639)
    i = np.clip(X.astype(int), 0, 319)
    return P.touch[j, i]


EYE = (167, 614)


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


def school(A, face, k, sc=1.0):
    """The table's own: nine of them, small enough to draw, in the lane beside the set. At (60, 40)."""
    A.at(60, 40)
    for j, (x, y) in enumerate(((-15, -2), (-7, -11), (-6, 6), (1, -3), (4, 12), (8, -13), (11, 4), (16, -5))):
        fish(A, sc * (x * -face + 1.4 * sin(k * 3 + j * 2)), sc * (y + 1.8 * cos(k * 3 + j * 1.3)), 0.95 * (0.5 + 0.5 * sc), face, "silver", 0.5 + 0.45 * ((j + 2 * k) % 3 == 0), 6 * sin(j + k * 3))


def bubble(A, r):
    """Clean ones: a bright rim, a glint, nothing else."""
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
    behind: [(names, i, j)]: from its point i to its point j it passes behind these remembered shapes of the plate.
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
    if behind:
        far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        way = [float(far[np.hypot(P[:, 0] - q[0], P[:, 1] - q[1] * E.ASPECT).argmin()]) for q in pts] + [1e9]
        for names, i, j in [(a, b, min(c, len(pts))) for a, b, c in behind]:
            for nm in names.split("+"):
                m = PLATE.names[nm]
                m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)      # its outline too
                free &= ~(m[j0:j1, i0:i1] & (s >= way[i]) & (s < way[j]))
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
    q = np.hypot((X + 21) / 1.5 + (Y + 49) * 0.4, (Y + 49) / 1.0)           # wet: one soft shine, where the sun is
    if abs(a) < 1:
        kk2 = m & (q < 7.5 + 5 * b)
        v[kk2] = (SK + ph * 5 + 3)[kk2]
        v[m & (q < 2.6)] = ramp("hair")[3]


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
    elif mouth == "glee":                                                   # cheeks full, and very pleased with himself
        for g in (-1, 1):
            A.put(ell(27 * g, my - 1, 13, 10), "ocho", 0.74, 0, lit=0.34, fall=9, dith=0.6)
            A.put(ell(29 * g, my, 7, 4.4), "vest", 0.86, 0)
            A.put(strand([(15 * g, my - 7), (17.6 * g, my - 1), (15 * g, my + 5)], 0.9, 0.9), "ink", 0)
        A.put(blob((-13, my - 3), (0, my), (13, my - 3), (8, my + 6), (0, my + 8), (-8, my + 6)), "vest", 0.0, 1.4, name="mouth")
        A.put(blob((-13, my - 3), (0, my), (13, my - 3), (10, my + 1.6), (0, my + 3), (-10, my + 1.6)), "wall", 1.0, clip="mouth")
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
             sour=dict(gaze=(0, -6), lid=0.50, slant=0.02, mouth="grit"), sourer=dict(gaze=(-6, 2), lid=0.52, slant=0.12, mouth="grit"),
             grin=dict(gaze=(3, 1), lid=0.10, slant=-0.05, mouth="grin"), dunk=dict(gaze=(0, 7.5), lid=0.26, slant=0.16, mouth="glee"), grit=dict(gaze=(5, 3), lid=0.30, slant=0.30, mouth="grit", low=0.10))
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


COIL = [(4, -8.5), (7.6, -12.4), (10, -7), (10.8, 5), (12.8, 11.2), (15.0, 5), (16.2, -7), (19, -13.2), (24, -14.6), (26.6, -10.8), (23.6, -9)]


SLIM = 1.0                                                                 # how wide a blade is, of what was first painted: the table's own are slimmer (fit.py)


def finart(A, look, x, line, ang, sc=1.0, grip=True, L=44.0, ph=0.0, foot=False, come=None, under=1, r0=6.8, net=False, hand=None):
    """A paddle at (x, line), its blade toward `ang` (0 right, 90 down): foot pocket, ribs, a blade that spreads to a scalloped tip.
    grip: the arm that holds it ends round the pocket. come: that arm's own points, so that its last bit is painted again without a join."""
    keep = A.o
    left = cos(math.radians(ang)) < 0
    A.at(x, line, sc, ang - 180 if left else ang, left)
    A.phase = lambda X, Y: ph + X / WAVE
    if grip:                                                              # the arm's own tip, a turn and a half round the pocket: over, behind, over, and out
        ox, oy, _, a_, fl = A.o
        if hand is not None:                                             # the hand stays as it is at rest, and only what it holds swings: that much less to change
            hl = cos(math.radians(hand)) < 0
            a_, fl = math.radians(hand - 180 if hl else hand), -1 if hl else 1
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
        A.put(blob(*[(a, b * (0.35 + 0.65 * SLIM)) for a, b in ((17, -2), (24, -7.4), (34, -10.4), (44, -9), (49, -3.5), (49, 3.5), (44, 9), (34, 10.4), (24, 7.4), (17, 2))]), "paddle", 0.62, 1.3, lit=0.34, fall=5, name="fin")
        A.put(box(39, -14, 44, 14), "vest", 0.62, clip="fin", lit=0.2)
        A.put(cap([(20, 0), (37, 0)], 0.8), "paddle", 0.2, clip="fin")
        A.put(cap([(24, -5), (34, -7.6)], 0.8), "paddle", 1.0, clip="fin")
    else:
        rp, v, rib, pocket = LOOK[look]
        half = lambda s: (7.4 + 7.8 * E.smooth(13, L - 6, s)) * (1 if s < 13 else SLIM + (1 - SLIM) * max(0, 1 - (s - 13) / 7))      # noqa: E731
        top = [(-4, -5.6), (4, -7.4), (13, -6.8)] + [(s, -float(half(s))) for s in (20, 27, 34, L - 2)]
        end = [(a, b * SLIM) for a, b in ((L + 1.6, -10.6), (L - 1.4, -7.4), (L + 1.8, -3.6), (L - 0.6, 0), (L + 1.8, 3.6), (L - 1.4, 7.4), (L + 1.6, 10.6))]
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


LOOKS = {"left": "yellow", "right": "yellow", "left2": "blue", "right2": "orange", "left3": "redwhite", "right3": "duck", "left4": "green", "right4": "paddle"}
FINS = {}                                                                  # key: pivot, length, rest, up or None, down or None, look: the layout's
for _f in LAY["fins"]:
    _s = 1 if _f["side"] == "left" else -1
    FINS[_f["key"]] = (tuple(_f["piv"]), _f["len"], _f["rest"], _f["rest"] - _s * _f["up"] if _f["up"] else None, _f["rest"] + _s * _f["down"] if _f["down"] else None, LOOKS[_f["key"]])
_P = {k: v[0] for k, v in FINS.items()}
ARMS = {  # key: points out from the head, thick at the root, at the end, which side its suckers are on, where its wave starts, what it goes behind
    "left3": ([(136, 240), (124, 226), (117, 208), (111, 190), (101, 175), (84, 160), (60, 140), (47, 122), (45, 108), (51, 98), (61, 96), _P["left3"]], 10.5, 6.0, 1, 10, [("cliff+house", 0, 7), ("tower", 0, 8)]),
    "right3": ([(184, 240), (195, 228), (203, 214), (215, 204), (232, 198), (252, 194), (272, 190), (288, 182), (300, 166), (304, 140), (303, 116), (299, 96), (289, 83), (277, 78), _P["right3"]], 10.5, 6.0, -1, 10,
               [("pileL+xbr+pileR", 0, 9), ("deck+plank+hut+awn", 0, 11), ("flag", 0, 99)]),
    "left2": ([(140, 280), (110, 276), (86, 274), (64, 272), (42, 267), (22, 259), (18, 250), (32, 243), (48, 236), (46, 228), (28, 222), (14, 215), (12, 207), (22, 203.4), (36, 203.2), (50, 205.4), _P["left2"]], 11.0, 6.6, -1, 40,
              [("post", 6, 9)]),
    "right2": ([(180, 280), (210, 276), (234, 275), (254, 272), (270, 266), (288, 258), (290, 249), (276, 243), (261, 236), (264, 228), (282, 222), (303, 216), (308, 207), (298, 203.4), (284, 203.2), (270, 205.4), _P["right2"]], 11.0, 6.6, 1, 40,
               [("pileL", 6, 9)]),
    "left4": ([(130, 306), (104, 310), (82, 315), (67, 327), (62, 344), (54, 362), (38, 380), (18, 394), (4, 410), (1, 430), (2, 454), (3, 474), (7, 488), _P["left4"]], 11.0, 6.0, 1, 40, []),
    "right4": ([(190, 306), (216, 310), (238, 315), (253, 327), (258, 344), (266, 362), (282, 380), (302, 396), (314, 418), (317, 446), (319, 470), (315, 487), _P["right4"]], 11.0, 6.0, -1, 40, []),
    "left": ([(140, 293), (116, 288), (94, 288), (77, 296), (70, 308), (75, 320), _P["left"]], 11.5, 7.4, 1, 40, []),
    "right": ([(180, 293), (204, 288), (226, 288), (243, 296), (250, 308), (245, 320), _P["right"]], 11.5, 7.4, -1, 40, [])}


def tip(key, *pts):
    x, y = _P[key]
    return [(x, y)] + [(x + a, y + b) for a, b in pts]


TIPS = {  # what an arm shows while it has no fin
    "left2": tip("left2", (12, 0), (24, -5), (28, -14), (21, -20), (15, -15)), "right2": tip("right2", (-12, 0), (-24, -5), (-28, -14), (-21, -20), (-15, -15)),
    "left3": tip("left3", (8, 5), (13, 14), (9, 22), (1, 20), (3, 13)), "right3": tip("right3", (-12, 1), (-21, 7), (-20, 16), (-12, 17), (-11, 11)),
    "left4": tip("left4", (13, 1), (25, -4), (29, -13), (22, -19), (16, -14)), "right4": tip("right4", (-12, 2), (-23, 7), (-26, 16), (-19, 21), (-13, 16))}


def armlen(key):
    P = rail(ARMS[key][0])
    return float(np.hypot(*np.diff(P, axis=0).T).sum())


def limb(A, key):
    pts, r0, r1, un, s0, beh = ARMS[key]
    arm(A, pts, r0, r1, s0, un, beh, net=key in ("left", "right", "left4", "right4"))


def board(A):
    """His board, floating: three quarters from the front, its deck in the air and its belly in the water. Origin: the waterline under him."""
    A.at(160, W)
    A.put(blob((-74, 4), (-84, 22), (-77, 29), (-62, 17), (-50, 9)), "vest", 0.40, 1.2, lit=0.2)                                      # its fin, so to speak
    hull = blob((-103, -16), (-88, 1), (-54, 13), (0, 18), (52, 14), (88, 3), (110, -20), (60, -20), (0, -20), (-60, -20))
    A.put(hull, "whitef", 1.0, 1.4, name="hull")
    wet = lambda X, Y: Y > 1                                                                                    # noqa: E731
    A.put(hull, "belly", lambda X, Y: 1.02 - 0.024 * Y - 0.0012 * X - 0.10 * np.cos(X / 7 + Y / 3), clip="hull", mask=wet, dith=0.9)
    slant = lambda a, b, c: (lambda X, Y: (np.abs(X) + c * Y > a) & (np.abs(X) + c * Y < b))                      # noqa: E731
    for a, b, rp, v in ((38, 47, "vest", 0.62), (51, 54, "vest", 0.62), (84, 130, "vest", 0.62)):                                     # painted bands
        A.put(hull, rp, v, clip="hull", mask=slant(a, b, 0.5))
        A.put(hull, rp, v - 0.3, clip="hull", mask=lambda X, Y, m=slant(a, b, 0.5): m(X, Y) & (Y > 8 - 0.0008 * X * X))
    A.put(ell(0, 9.4, 10.6, 7.4), "vest", 0.62, clip="hull")                                                                         # and a number
    A.put(ell(0, 9.4, 8.6, 5.8), "wall", 1.0, clip="hull")
    A.put(ell(0, 6.8, 3.6, 2.6) | ell(0, 11.6, 4.2, 3.0), "ink", 0, clip="hull")
    A.put(ell(0, 6.8, 1.6, 0.9) | ell(0, 11.6, 1.9, 1.2), "wall", 1.0, clip="hull")
    deck = blob((-104, -18), (-76, -28), (-30, -32), (10, -32), (60, -29), (94, -29), (115, -29), (102, -15), (60, -6), (0, -2), (-56, -5), (-92, -13))
    A.put(deck, "deckf", lambda X, Y: 0.95 + 0.012 * (Y + 6), 1.4, name="deck")
    for a, b, rp, v in ((42, 51, "vest", 0.62), (55, 58, "vest", 0.62), (88, 130, "vest", 0.72)):
        A.put(deck, rp, v, clip="deck", mask=slant(a, b, 0.0))
    A.at(0, 0)


MIX.update({"belly": [("deep", 5), ("deep", 6), ("deep", 7), ("deep", 8), ("wall", 4)], "foam": [("deep", 5), ("wall", 2), ("wall", 3), ("wall", 3), ("wall", 4)], "deckf": [("hair", 2), ("hair", 3), ("wall", 4)]})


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


PEEK = (144, 322, 36, 34)                                                   # between the two fins, under the board, over the diver: no other picture ever comes here


def peek(A, g):
    """Bent double over the edge of his board, as the TABLE has it: a small face the wrong way up, let down a few lines a picture. g -1, 0, 1: which way he looks."""
    x0, y0, w, h = PEEK
    A.phase = lambda X, Y: np.hypot(X, Y - 30) / WAVE
    A.at(x0 + w / 2, y0)
    A.put(blob((-17, -8), (17, -8), (17.2, 10), (16.6, 24), (12, 34), (0, 38.4), (-12, 34), (-16.6, 24), (-17.2, 10)), "ocho", lambda X, Y: 0.60 - 0.010 * X - 0.004 * Y, 1.2, lit=0.4, fall=8, dith=0.7, name="pk")
    for x, y, q in ((-3, 34.5, 1.8), (6, 33, 1.3), (-10, 31, 1.2)):          # freckles, on what is now underneath
        A.put(ell(x, y, q), "ocho", 0.12, 0, clip="pk")
    A.phase = Art.phase
    for s in (-1, 1):
        e = ell(8.0 * s, 20, 7.4, 8.0)
        A.put(e, "eyew", 1.0, 1.1, name="pe")
        A.put(ell(8.0 * s + 2.4 * g, 18.6, 4.6), "ink", 0, clip="pe")
        A.put(ell(8.0 * s + 2.4 * g, 18.6, 3.8), "fin", 0.75, clip="pe")
        A.put(cap([(8.0 * s + 2.4 * g - 1.8, 18.6), (8.0 * s + 2.4 * g + 1.8, 18.6)], 1.2), "ink", 0, clip="pe")
        A.dot(8.0 * s + 2.4 * g - 2, 16.4, "wall", 4)
        A.put(e & above(lambda X: 14.6 + 0.0 * X) if False else e & below(lambda X: 25.2 + 0.0 * X), "ocho", 0.42, clip="pe")                                 # his lids hang the other way
    A.put(cap([(-6, 7.4), (-2, 5.6), (4, 5.8), (7, 8.2)], 0.8), "ink", 0)      # a smile, upside down
    A.at(0, 0)


# ====================================================================== the people and the birds: all sprites ==
MIX.update({"plume": [("wall", 0), ("wall", 1), ("wall", 2), ("cloud", 1), ("wall", 3), ("wall", 4)], "bill": [("fin", 0), ("fin", 1), ("fin", 2), ("fin", 3)],
            "pouch": [("vest", 1), ("oran", 0), ("beak", 0), ("beak", 1), ("skin", 3)], "straw": [("fin", 0), ("hair", 1), ("hair", 2), ("hair", 3)], "flesh": [("skin", 0), ("skin", 1), ("skin", 2), ("skin", 3)],
            "suit": [("ink", 0), ("deep", 1), ("deep", 2), ("sky", 0), ("sky", 1)], "inky": [("ink", 0), ("deep", 0), ("deep", 1), ("wall", 0), ("wall", 1)]})
POST = (34, 197)


def joined(*q):
    s = q[0]
    for a in q[1:]:
        s = s | a
    return s


def wing(A, sh, sx, sy, name="wing"):
    """A folded wing from its shoulder (sx, sy): three rows of feathers, each lapping the next, and the dark flight feathers."""
    ux, uy = -0.80, 0.60

    def tone(X, Y):
        a, w = (X - sx) * ux + (Y - sy) * uy, -(X - sx) * uy + (Y - sy) * ux
        v = np.full(X.shape, 0.97)
        for e, n, wd, q in ((8, 0.0, 4.0, 0.80), (16, 0.5, 5.0, 0.60), (25, 0.0, 5.6, 0.13)):
            f = (w / wd + n) % 1.0
            edge = e + 3.0 * np.sin(np.pi * f)                               # each feather's end is round
            v = np.where(a > edge, q + 0.10 * (f > 0.5), v)
            v = np.where(np.abs(a - edge) < 0.75, max(0.0, q - 0.30), v)
            v = np.where((a > edge) & (a < e + 11) & (np.minimum(f, 1 - f) < 0.10), max(0.0, q - 0.22), v)
        return v
    A.put(sh, "plume", tone, 1.0, line="wline", lit=0.10, fall=4, name=name)


def stamp(A, x, line, rows, key):
    """Pixels by hand, for what is too small for anything else: rows of letters, the first at (x, line)."""
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in key:
                q, k = int(x) + i - A.x0, int(line) + j - A.y0
                if 0 <= q < A.w and 0 <= k < A.h:
                    A.ix[k, q] = ramp(key[c][0])[key[c][1]]
                    A.touch[k, q] = True


INKS = {"K": ("ink", 0), "W": ("wall", 4), "w": ("wall", 3), "s": ("skin", 1), "d": ("skin", 0), "l": ("skin", 3), "r": ("vest", 0), "R": ("vest", 2), "b": ("rock", 1), "c": ("vest", 3), "g": ("wall", 2), "o": ("oran", 0), "y": ("fin", 3),
        "a": ("fin", 1)}
PEYE = {"idle": ("..ooooooo..", ".ooooooooo.", ".KKKKKKKKKK", ".KWWWWKKKWK", ".KWWWWKKKWK", "..KWWWWWWK.", "...KKKKKK.."),            # half shut, and not on your side
        "wind": ("..ooooooo..", ".KKooooooo.", ".KWKKKKoooo", ".KWWWWKKKKK", ".KWWWWKKKWK", "..KWWWWWWK.", "...KKKKKK.."),
        "throw": ("...KKKKKK..", "..KWWWWWWK.", ".KWWWWKKKWK", ".KWWWWKKKWK", ".KWWWWWWWWK", "..KWWWWWWK.", "...KKKKKK.."),
        "hit": ("...KKKKKK..", "..KWWWWWWK.", ".KWWWWWWWWK", ".KWWWKKWWWK", ".KWWWWWWWWK", "..KWWWWWWK.", "...KKKKKK..")}



def pelican(A, pose="idle", breath=None, flinch=False):
    """He has a post, a private income of fish, and a poor opinion of you. Origin: his feet on the post. breath 0..1, winding up: how much he has in his pouch."""
    P0 = {"idle": dict(lean=0, neck=[(7, -30), (15, -40), (13, -49), (9, -56), (13, -64)], hd=(16, -65), up=[(23, -70), (34, -65), (49, -50), (60, -36), (61, -31), (56, -32), (45, -42), (31, -56), (22, -60)],
                       bag=[(22, -60), (32, -56), (46, -43), (57, -33), (48, -30), (37, -34), (27, -44), (20, -53)]),
          "wind": dict(lean=-13, neck=[(-1, -32), (6, -42), (1, -50), (-5, -56), (-3, -64)], hd=(0, -66), up=[(7, -71), (20, -66), (42, -56), (62, -46), (64, -41), (58, -41), (40, -47), (18, -57), (6, -61)],
                       bag=[(6, -61), (18, -58), (40, -48), (60, -42), (57, -30), (50, -19), (39, -15), (27, -19), (17, -33), (7, -49)]),
          "throw": dict(lean=12, neck=[(12, -29), (22, -37), (23, -46), (22, -53), (26, -60)], hd=(29, -61), up=[(33, -69), (45, -73), (60, -79), (76, -82), (80, -80), (77, -76), (63, -70), (50, -63), (38, -59)],      # (all of it under line 128: over that is the top fin's place)
                        bag=[(35, -56), (48, -54), (64, -54), (78, -54), (80, -50), (70, -43), (56, -39), (42, -43), (33, -50)]),
          "hit": dict(lean=-6, neck=[(3, -29), (8, -38), (3, -45), (0, -51), (4, -57)], hd=(7, -59), up=[(12, -67), (24, -72), (42, -80), (55, -84), (57, -80), (50, -74), (36, -66), (22, -59), (13, -57)],
                      bag=[(12, -55), (24, -54), (40, -53), (55, -48), (56, -43), (44, -40), (30, -40), (18, -44), (11, -49)])}[pose]
    if breath is not None:                                                   # an empty pouch hangs; a full one is a balloon that rests on his chest
        lo, hi = [(56, -36), (47, -31), (36, -32), (25, -39), (15, -48), (7, -56)], [(69, -35), (66, -23), (47, -14), (27, -4), (7, -10), (0, -42)]
        P0 = dict(P0, bag=[(6, -61), (18, -58), (40, -48), (60, -42)] + [(a + (c - a) * breath, b + (d - b) * breath) for (a, b), (c, d) in zip(lo, hi)])
    if flinch:                                                               # his head goes back into his shoulders, and what was in it goes into his pouch
        P0 = dict(P0, lean=-19, neck=[(-5, -32), (0, -40), (-5, -46), (-11, -50), (-9, -57)], hd=(-6, -58), up=[(a - 6, b + 7) for a, b in P0["up"]], bag=[(a - 6, b + 7) for a, b in P0["bag"]])
    if breath is not None or flinch:                                         # (what hangs lowest hangs by his chest: at line 184 and from there to the right his own fin has its place)
        P0 = dict(P0, bag=P0["bag"][:4] + [(a, min(b, -21 if a >= 50 else -14 if a >= 34 else -4)) for a, b in P0["bag"][4:]])
    x, l = POST
    A.at(x, l)
    for q, d in ((-5, 0.44), (6, 0.62)):                                                                       # webbed feet, over the edge of his post
        A.put(cap([(q, -8), (q + 0.6, -2)], 1.5), "bill", d - 0.2, 1.0)
        A.put(blob((q - 1.6, -4), (q + 2.4, -4), (q + 7.6, 1.8), (q + 5, 3.0), (q + 2.6, 2.0), (q, 3.2), (q - 2.6, 2.0), (q - 5, 2.6)), "bill", d, 1.0, lit=0.25, fall=2)
        A.put(cap([(q + 0.4, -2), (q + 0.2, 1.8)], 0.4), "bill", 0.0)
    A.at(x, l, rot=P0["lean"])
    w_ = math.radians(P0["lean"])
    un = lambda p: (p[0] * cos(w_) + p[1] * sin(w_), -p[0] * sin(w_) + p[1] * cos(w_))                             # noqa: E731    upright places, in the leaning bird's own axes
    body = blob((-19, -9), (-23, -22), (-15, -35), (-1, -41), (12, -36), (17, -22), (13, -9), (3, -4), (-9, -4))
    tail = blob((-14, -18), (-26, -8), (-32, -1), (-27, 1), (-17, -1), (-9, -6))
    neck = strand([un(p) for p in P0["neck"]], 8.6, 5.6)
    hd = un(P0["hd"])
    skull = ell(hd[0], hd[1], 9.0, 8.4)
    crest = joined(*[strand([un((P0["hd"][0] - 5, P0["hd"][1] - 6)), un((P0["hd"][0] - 11, P0["hd"][1] - 8 + 3 * k)), un((P0["hd"][0] - 15 + k, P0["hd"][1] - 4 + 5 * k))], 2.2, 0.7, 4) for k in range(2 if pose != "hit" else 3)])
    A.put(joined(tail, body, neck, skull, crest), "plume", lambda X, Y: 0.99 - 0.30 * np.clip((X - 5 - 0.1 * Y) / 14, 0, 1) * (Y > -40), 1.5, lit=0.16, fall=7, dith=0.5, name="bird")           # ONE white bird, one line round him
    A.put(strand([(un(p)[0] + 4.4, un(p)[1] + 1) for p in P0["neck"][1:]], 2.4, 1.8), "plume", 0.62, clip="bird", dith=0.6)                    # the shaded side of his neck
    wing(A, blob((-31, -3), (-26, -20), (-14, -33), (0, -34), (6, -25), (2, -13), (-10, -6), (-22, -3)), 3, -31)
    A.at(x, l)
    A.put(blob(*P0["bag"]), "pouch", lambda X, Y: 0.70 - 0.012 * (Y + 40) + 0.006 * (X - 40), 1.3, lit=0.30, fall=6, dith=0.5, name="bag")
    a, b = P0["bag"][0], P0["bag"][3]
    if breath is not None and breath > 0.3:                                  # taut, and it shines
        c = np.mean(P0["bag"], axis=0)
        A.put(ell(c[0] - 4 - 8 * breath, c[1] - 2, 2 + 5 * breath, 1.6 + 3.4 * breath), "pouch", 1.0, 0, clip="bag")
        A.put(ell(c[0] - 6 - 8 * breath, c[1] - 3, 1 + 2.2 * breath, 1 + 1.4 * breath), "wall", 1.0, 0, clip="bag")
    for k in range(1, 5) if breath is None or breath < 0.3 else ():          # it folds the way skin does
        f = k / 5
        p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        A.put(strand([(p[0], p[1] + 1), (p[0] - 1.5, p[1] + 7), (p[0] - 0.5, p[1] + 13)], 0.55, 0.3), "pouch", 0.30, clip="bag")
    A.put(blob(*P0["up"]), "bill", 0.72, 1.3, lit=0.36, fall=3, name="ub")
    u = P0["up"]
    A.put(cap([((u[0][0] + u[8][0]) / 2 + 3, (u[0][1] + u[8][1]) / 2), ((u[2][0] + u[6][0]) / 2, (u[2][1] + u[6][1]) / 2), ((u[3][0] + u[5][0]) / 2, (u[3][1] + u[5][1]) / 2)], 0.45), "bill", 0.0, clip="ub")
    A.put(ell(u[4][0] - 1.4, u[4][1] - 0.5, 3.6, 3.4), "vest", 0.55, clip="ub")                                      # the hook at its end
    h = P0["hd"]
    stamp(A, round(x + h[0] - 3), round(l + (h[1] - 6.4) / 1.2), PEYE["throw" if flinch or breath is not None and breath > 0.9 else pose], INKS)
    if breath is not None and breath > 0.7:                                  # red in the face
        A.put(ell(h[0] + 1, h[1] + 4.6, 3.4, 2.0), "vest", 0.85, 0)
    if pose == "hit" or flinch:                                              # feathers
        for q in range(9):
            a = -2.9 + 2.7 * q / 8
            rr = 30 + 16 * float(S.hash2(q, 4))
            fx, fy = -4 + rr * cos(a), -34 + rr * sin(a) * 0.9
            A.put(taper((fx, fy), (fx + 4 * cos(a + 0.9), fy + 4 * sin(a + 0.9)), 1.9, 0.7), "plume", 0.9, 0.7, line="wall")
    A.at(0, 0)


# ------------------------------------------------------------------------------------- the boy --
HIP = (248, 158)                                                             # where he sits: the deck's end


def boyface(A, x, line, mood, sc=1.0, rot=0.0, hat=True):
    """Eight and a half, seen three quarters, looking left. Origin: the middle of his face."""
    A.at(x, line, sc, rot)
    lift = 5 if mood == "hit" else 0
    A.put(blob((2, -8), (9, -7), (11, 1), (8, 6), (5, 0)), "wood", 0.42, 1.1)                                     # hair at the back
    A.put(ell(8.0, 1.6, 2.7, 3.3), "flesh", 0.62, 1.1, lit=0.3)
    A.put(ell(8.4, 1.8, 1.0, 1.6), "flesh", 0.3)
    A.put(blob((-8.6, -5), (-4, -9), (4, -9), (8.6, -4), (8.6, 3), (5.4, 8.4), (0, 10.4), (-5, 9), (-8, 5), (-9, 0)), "flesh", 0.80, 1.3, lit=0.22, fall=6, name="bf")
    A.put(blob((3, -9), (12, -7), (11, 6), (4, 11), (6.4, 4), (5.6, -3)), "flesh", 0.55, clip="bf")
    if not lift:
        A.put(box(-10, -10, 10, -5.4), "flesh", 0.45, clip="bf")                                                  # the hat's shade
        A.put(blob((-9, -5.4), (-6, -8), (-2, -5.8), (2, -8), (6, -5.4), (9, -7), (6, -10), (-7, -10)), "wood", 0.42, clip="bf")               # his fringe
    if lift or not hat:
        A.put(blob((-9.4, -3), (-10, -8), (-6, -12.4), (0, -13.6), (6, -12.6), (10.4, -8), (10, -1), (7.4, -4), (4.6, -7), (1, -5.4), (-2.6, -7.4), (-6, -5)), "wood", lambda X, Y: 0.46 - 0.02 * X, 1.1, lit=0.4, fall=4)
        A.put(joined(strand([(-3, -12), (-4, -16)], 1.4, 0.5), strand([(1, -13), (3, -17)], 1.4, 0.5)), "wood", 0.42, 0.8)
    if hat:
        hatwear(A, -lift * 1.6)
    stamp(A, round(x) - 9, round(line) - 4, BOYF[mood], INKS)


BOYF = {  # seventeen across, eleven lines: the middle of his face is at the ninth, on the fifth line
    "idle": (".................", "..ssss...ssssss..", "..KKKK...KKKKKK..", "..KKWW...KKWWW...", "..wKKW...wKKWw...", ".s....ss...s.s...", "..s.s...s...s....", "....sKKKKKKK.....", ".....KWWrWWK.....", "......KrrrK......", "................."),
    "nod": (".................", ".................", ".................", "..K..K...K....K..", "...KK.....KKKK...", ".s....ss...s.s...", "..s.s...s...s....", "......KKK........", "......KrK........", "......KKK........", "................."),
    "hit": ("...bb.....bbb....", "..KKKK...KKKKK...", ".KWWWWK.KWWWWWK..", ".KWKKWK.KWWKKWK..", ".KWWWWK.KWWWWWK..", "..KKKKss.KKKKK...", ".s....ss...s.s...", ".....KKKK........", "....KrrrrK.......", "....KrRRrK.......", ".....KKKK........"),
    "one": ("...bbb...bb......", "..b........bbb...", "..KKKK...KKKKKK..", "..WWWW...WWWWWW..", "..WKKW...WKKWWw..", "...KK.ss..KK.s...", "..s.s...s...s....", ".................", ".....KKKKKK......", "....K......K.....", "................."),
    "cheer": (".................", "...KK.....KKKK...", "..K..K...K....K..", ".................", ".cc...ss.....cc..", ".cs.KKKKKKKKKsc..", "...KWWWWrWWWWK...", "...KWWWWrWWWWK...", "....KrrRRRrrK....", ".....KKKKKKK.....", ".................")}


def hatwear(A, y=0.0):
    """A straw hat that has been sat on."""
    weave = lambda X, Y: 0.70 + 0.08 * ((np.floor(X / 1.6) + np.floor(Y / 1.6)) % 2) - 0.012 * X - 0.02 * (Y + 12)     # noqa: E731
    A.put(blob((-8.4, -8 + y), (-7, -15 + y), (-2, -18.6 + y), (4, -18 + y), (7.6, -14 + y), (8.6, -8 + y)), "straw", weave, 1.2, lit=0.3, fall=5, name="hat")
    A.put(box(-12, -10.6 + y, 12, -7.4 + y), "vest", lambda X, Y: 0.60 - 0.02 * X, clip="hat")
    A.put(blob((-17.6, -5.2 + y), (-12, -9 + y), (0, -10 + y), (12, -9.4 + y), (17.4, -6.6 + y), (13, -4.6 + y), (2, -3.6 + y), (-11, -3.2 + y)), "straw", weave, 1.2, lit=0.35, fall=3, name="brim")
    A.put(strand([(-15, -5 + y), (-4, -5.4 + y), (8, -5.8 + y), (15, -6 + y)], 0.5, 0.5), "straw", 0.3, clip="brim")
    for hx in (-16, -9.6, 9, 15):
        A.dot(hx, -3.0 + y, "straw", 1)


def boy(A, pose="idle", fins=2):
    """On the pier's end, legs over the water, rod in both hands, nothing biting. fins: how many he still has. tug: somebody has hold of one."""
    tug = pose == "tug"
    A.at(*HIP)
    far, near = (2.6, 17), (-10, 16) if not tug else (-15, 9)
    for k, (ank, knee, v) in enumerate(((far, (-2.4, 3.6), 0.50), (near, (-10, 2.8) if not tug else (-10, 1.6), 0.74))):      # far leg first
        A.at(*HIP)
        A.put(strand([(1.4 - 1.6 * k, -2), knee, ank], 4.0, 2.7, 5), "flesh", v, 1.2, lit=0.28, fall=3)
        A.put(ell(knee[0] - 0.6, knee[1] - 1.4, 2.2, 1.8), "flesh", min(1, v + 0.25))
        wx, wl = HIP[0] + ank[0], HIP[1] + ank[1] / 1.2
        if fins > k:
            finart(A, "orange", wx - (2 if tug and k else 0), wl + 0.8, (104 if not k else 116) if not (tug and k) else 172, 0.66 if not (tug and k) else 0.80, False, L=38, foot=True)
        else:                                                                # a foot, with a sticking plaster
            A.put(blob((ank[0] - 9, ank[1] + 4.4), (ank[0] - 3, ank[1] - 1), (ank[0] + 2.6, ank[1] - 1.4), (ank[0] + 3, ank[1] + 3), (ank[0] - 2, ank[1] + 6), (ank[0] - 8.6, ank[1] + 7)), "flesh", v, 1.1, lit=0.25, fall=3)
            for q in range(3):
                A.dot(ank[0] - 8.6 + 1.9 * q, ank[1] + 6.2 - 0.2 * q, "skin", 1)
            A.put(cap([(ank[0] - 4, ank[1] + 0.6), (ank[0] - 1.4, ank[1] + 3.6)], 0.9), "wall", 1.0)
    A.at(*HIP)
    A.put(blob((-10, -6), (-2, -8.4), (8, -8), (10, 1), (3, 3.4), (-9, 5.4), (-13, 1)), "suit", 0.62, 1.2, lit=0.28, fall=5, name="bs")                           # shorts
    A.put(cap([(-11, 3.4), (-9, -5)], 0.7), "wall", 0.75, clip="bs")
    lean = {"nod": 2, "hit": 3}.get(pose, 0)
    A.put(blob((-7 + lean, -19), (3 + lean, -20), (8.6, -12), (8.6, -4), (-5.6, -4), (-8.4, -12)), "bill", 0.72, 1.2, lit=0.30, fall=5, name="tee")
    A.put(box(-14, -15.4, 14, -12.8) | box(-14, -9.6, 14, -7), "vest", lambda X, Y: 0.64 - 0.02 * X, clip="tee")
    if pose == "cheer":
        for g, q in ((-1, (-19, -47)), (1, (14, -45))):
            A.put(strand([(4 * g, -17), (11 * g, -25), q], 2.9, 2.2), "flesh", 0.72 if g < 0 else 0.58, 1.1, lit=0.25)
            A.put(taper((4 * g, -17.6), (9.6 * g, -23), 4.0, 3.9), "bill", 0.70, 1.1, lit=0.3)
            A.put(ell(q[0], q[1] - 1, 2.9, 3.0), "flesh", 0.8, 1.0, lit=0.2)
        A.at(HIP[0] + 14, HIP[1] - 41, 1.0, 24)                                 # his hat, in the air
        hatwear(A, 8)
    else:                                                                   # the rod: line, float, hook
        tip = {"nod": (-41, -10), "hit": (-38, -40)}.get(pose, (-42, -22))
        rod = curve([(4, -7), (-16, -13), (-32, -19 if pose != "nod" else -14), tip], 5, False)
        A.put(cap(rod, 0.75), "wood", 0.9, 0.8)
        A.put(cap(rod[:5], 1.3), "wood", 0.35, 0.8)
        fl = -tip[1] + 6
        fl = min(fl, 14) if pose != "hit" else 2
        A.put(cap([(tip[0] + 0.5, tip[1]), (tip[0] + 0.5, fl)], 0.5), "wall", 0.9)
        A.put(ell(tip[0], fl + 2, 3.2, 4.0), "vest", 0.68, 1.0, lit=0.35, fall=3)
        A.put(ell(tip[0], fl + 4.4, 3.2, 2.0) & box(tip[0] - 6, fl + 2.6, tip[0] + 6, fl + 9), "wall", 1.0)
        A.put(cap(curve([(tip[0], fl + 7), (tip[0] + 0.4, fl + 13), (tip[0] - 2.4, fl + 15.4), (tip[0] - 4.8, fl + 13)], 5, False), 0.6), "wall", 0.45, 0)
        for a, b, c, v in (((3 + lean, -15), (1, -7), (-10, -10.6), 0.55), ((-5 + lean, -16), (-9, -8), (-17, -13), 0.76)):         # both hands on it
            A.put(strand([a, b, c], 2.8, 2.1), "flesh", v, 1.1, lit=0.25)
            A.put(ell(c[0], c[1], 2.8, 2.7), "flesh", min(1, v + 0.06), 1.0, lit=0.2)
            A.put(taper((a[0], a[1] - 0.6), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 4.0, 3.7), "bill", v, 1.1, lit=0.3)
    dx, dy, r = {"nod": (-7, -23, -16), "hit": (-1, -31, 8), "one": (-7, -26, -8), "cheer": (-2, -31, 4)}.get(pose, (-5, -28, 0))
    boyface(A, HIP[0] + dx, HIP[1] + dy / 1.2, {"tug": "idle"}.get(pose, pose), 1.0, r, pose != "cheer")
    A.at(0, 0)


def cheer(A, k):
    """He has lost both and forgiven everything: he holds up a number."""
    x, l = 286, 159
    A.at(x, l)
    for g in (-1, 1):
        A.put(taper((3.4 * g, -11), (3.8 * g, -1), 3.4, 2.6), "flesh", 0.74 if g < 0 else 0.5, 1.2, lit=0.25, fall=3)
        A.put(blob((1.4 * g, -2.4), (6 * g, -2.4), (9 * g, 1), (1.4 * g, 1.4)), "flesh", 0.66, 1.0)
    A.put(blob((-8, -17), (8, -17), (9, -8), (0, -6.6), (-9, -8)), "suit", 0.62, 1.2, lit=0.28, fall=4)
    A.put(blob((-7, -29), (7, -29), (8, -16), (-8, -16)), "bill", 0.72, 1.2, lit=0.3)
    boyface(A, x, l - 37 / 1.2 - k, "cheer", 1.0, -4 + 6 * k)
    A.at(x, l - 1.6 * k)
    A.put(box(-13, -26, 13, -8, 1), "wall", 1.0, 1.3, lit=0.1)                                                                       # out of ten
    A.put(ell(0, -21, 4.4, 3.4) | ell(0, -13.6, 5.2, 4.0), "vest", 0.62)
    A.put(ell(0, -21, 1.8, 1.1) | ell(0, -13.6, 2.3, 1.4), "wall", 1.0)
    for g in (-1, 1):
        A.put(ell(13 * g, -17, 2.8, 3.2), "flesh", 0.78, 1.0, lit=0.2)
    A.at(0, 0)


# ------------------------------------------------------------------------------------ the gulls --
GLAMP = 0
GULLF = (("KKK........KKK", ".KKKK....KKKK.", "..WWKKK.KKWW..", "..WKKW..WKKW..", "...KK....KK..."),                          # cross
         ("..KKK....KKK..", ".KWWWK..KWWWK.", ".KWKWK..KWKWK.", ".KWWWK..KWWWK.", "..KKK....KKK.."),                          # startled
         ("..............", "..gggg..gggg..", ".KKKKK..KKKKK.", "..WKKW..WKKW..", "...gg....gg..."))                          # half asleep



def gull(A, n, k):
    """Gull n of three, flap k (0 up, 1 level, 2 down): cross, startled, half asleep. Each carries a signal lamp."""
    cx, cl = ((122, 134), (202, 118), (160, 152))[n]                          # (the big ones, as the storyboards have them)
    t_ = (-8.0, 0.0, 6.5)[k]
    A.at(cx, cl + (0.8, 0, -0.8)[k])
    for s in (-1, 1):
        w = blob((3 * s, -5), (12 * s, -8 + t_ * 0.6), (21 * s, -6 + t_), (32 * s, 0 + t_ * 1.5), (36 * s, 4 + t_ * 1.6), (30 * s, 5 + t_ * 1.35), (21 * s, 5 + t_ * 0.9), (10 * s, 6 + t_ * 0.25), (3 * s, 5))
        A.put(w, "plume", 1.0 if s < 0 else 0.82, 1.3, lit=0.14, fall=4, name="w")
        sag = lambda X: t_ * np.interp(np.abs(X), [3, 12, 21, 34], [0.0, 0.45, 0.95, 1.55])                         # noqa: E731
        A.put(w, "plume", 0.50 if s < 0 else 0.40, clip="w", mask=lambda X, Y: Y > sag(X) + 0.6 + 1.0 * np.abs(np.sin(X * 0.55)))
        A.put(w, "plume", 0.22, clip="w", mask=lambda X, Y: np.abs(Y - sag(X) - 0.6 - 1.0 * np.abs(np.sin(X * 0.55))) < 0.45)
        A.put(w, "plume", 0.0, clip="w", mask=lambda X, Y: np.abs(X) > 27 + 1.5 * np.sin(Y * 1.3))
        for q in (30, 33):
            A.dot(q * s, 2.4 + t_ * float(np.interp(q, [21, 34], [0.95, 1.55])), "wall", 4)
    A.put(blob((-5, 8), (0, 6), (5, 8), (3.4, 15), (-3.4, 15)), "plume", 0.55, 1.1)                                # tail
    for s in (-1, 1):
        A.put(cap([(2.6 * s, 10), (2.0 * s, 13.6)], 0.8), "bill", 0.4, 0.6)
    lx, ly = 0.0, 16.6
    A.put(ell(lx, ly, 4.0), "brassy", 0.45, 1.0, lit=0.5, fall=2)
    sl, X, Y = A.world(ell(lx, ly, 3).box, 0)
    A.ix[sl][np.hypot(X - lx, Y - ly) < 2.7] = GLAMP + n
    A.dot(lx - 1, ly - 1.2, "wall", 4)
    A.put(joined(ell(0, 2.6, 7.0, 9.0), ell(0, -8.4, 8.2, 8.0)), "plume", lambda X, Y: 1.0 - 0.22 * (X > 3.2), 1.3, lit=0.12, fall=5, name="gb")
    stamp(A, cx - 7, round(cl + (0.8, 0, -0.8)[k] - 13.6 / 1.2), GULLF[n], INKS)
    A.put(blob((-2.8, -5.4), (0, -6.4), (2.8, -5.4), (1.6, -1.8), (0, 0.4), (-1.6, -1.8)), "bill", lambda X, Y: 0.78 - 0.5 * (X > 0.4), 0.9)
    A.dot(0, -1.0, "vest", 2)
    A.at(0, 0)


# ...and as the table has them: half the size, so that there is sky between them. Drawn at (100, 100); the game puts them where they are
OUCH = ("KKKK.KKKK", "KWWK.KWWK", "KWKK.KWKK", "KKKK.KKKK")                  # eyes like that
GULLS = (("KKK...KKK", ".WKK.KKW.", ".WWK.KWW."), ("KKK...KKK", "KWKK.KKWK", "KKK...KKK"), ("ggg...ggg", "KKK...KKK", ".WK...KW."))
MASK = ("KKKKKKKKK", "KWWKKKWWK", "KKKKKKKKK")


def tern(A, n, k=1, sit=False, thief=False, hit=False, span=1.0):
    """Gull n, flap k, or sitting with its wings folded; or the one with the mask, who has somebody's ice cream. hit: one wing up and one down, a beak like a door, and feathers.
    span: how far its wings go, of what they did; and with less than 1 its tail, and what it has, are nearer. The face is as it is."""
    A.at(100, 100)
    f, up = (lambda x: 2 + (x - 2) * span), 0 if span == 1 else 1.6
    if sit:
        for s in (-1, 1):
            A.put(blob((3 * s, -4), (7.4 * s, -1), (8.6 * s, 5), (6.6 * s, 11), (3 * s, 11)), "plume", 0.45 if s > 0 else 0.6, 1.1, lit=0.2, fall=3)
            A.put(cap([(2.2 * s, 10), (2.6 * s, 13.4)], 0.7), "bill", 0.4, 0.6)
    else:
        for s in (-1, 1):
            t_ = (-6.0, 0.0, 4.6)[k] if not hit else (-10.0 if s < 0 else 7.0)
            t_ *= 1 if span == 1 else 0.8
            w = blob((2 * s, -3), (f(8) * s, -5 + t_ * 0.6), (f(13) * s, -4 + t_), (f(17.6) * s, t_ * 1.4), (f(19.6) * s, 2.6 + t_ * 1.5), (f(16.4) * s, 3.4 + t_ * 1.3), (f(12) * s, 3.4 + t_ * 0.9), (f(6) * s, 4 + t_ * 0.25), (2 * s, 4))
            A.put(w, "plume", 1.0 if s < 0 else 0.84, 1.1, lit=0.14, fall=3, name="w")
            sag = lambda X: t_ * np.interp(np.abs(X), [2, f(8), f(14), f(22)], [0.0, 0.45, 0.95, 1.55])            # noqa: E731
            A.put(w, "plume", 0.44, clip="w", mask=lambda X, Y: Y > sag(X) + 0.8)
            A.put(w, "plume", 0.0, clip="w", mask=lambda X, Y: np.abs(X) > f(15.4))
        A.put(blob((-3.4, 5), (0, 4), (3.4, 5), (2.4, 10 - up), (-2.4, 10 - up)), "plume", 0.55, 0.9)
    if thief:
        A.put(poly([(-3.4, 11 - up), (3.4, 11 - up), (0, 21 - 2 * up)]), "hair", 0.45, 1.0, lit=0.3, fall=2, name="cone")
        A.put(ell(0, 9.4 - up, 4.6), "vest", 0.9, 1.0, lit=0.5, fall=3)
        A.put(ell(-1.4, 7.6 - up, 1.2), "wall", 1.0)
    else:
        lx, ly = 0.0, 9.0 if sit else 11.2 - up
        if n is not None:
            A.put(ell(lx, ly, 3.1), "brassy", 0.45, 0.9)
            sl, X, Y = A.world(ell(lx, ly, 3).box, 0)
            A.ix[sl][np.hypot(X - lx, Y - ly) < 2.1] = GLAMP + n
    A.put(joined(ell(0, 1.4, 4.7, 5.6), ell(0, -5.6, 6.0, 5.8)), "plume", lambda X, Y: 1.0 - 0.22 * (X > 2.4), 1.2, lit=0.12, fall=4)
    stamp(A, 96, round(100 - (9.8 if hit else 8.6) / 1.2), OUCH if hit else MASK if thief else GULLS[n], INKS)
    if hit:
        A.put(blob((-3.4, -3.0), (0, -4.4), (3.4, -3.0), (2.6, 2.6), (0, 4.4), (-2.6, 2.6)), "bill", 0.8, 0.9)
        A.put(ell(0, 0.2, 1.9, 2.5), "vest", 0.1, 0)
        for x, y, a in ((-15, -11, 0.4), (13, -14, 2.2), (18, 3, 1.2), (-11, 14, 2.8), (8, 16, 0.9)) if span == 1 else ((9, -12, 2.2), (-11, 8, 2.8), (6, 12, 0.9)):       # it moults a little
            A.put(taper((x, y), (x + 4.4 * cos(a), y + 4.4 * sin(a)), 1.7, 0.6), "plume", 0.95, 0.7, line="wall")
        A.at(0, 0)
        return
    A.put(blob((-2.0, -3.4), (0, -4.2), (2.0, -3.4), (1.1, -0.8), (0, 0.8), (-1.1, -0.8)), "bill", lambda X, Y: 0.78 - 0.5 * (X > 0.3), 0.8)
    A.at(0, 0)


def splat(A, k):
    """What a gull let go of, on his head. k 0 it lands, 1 it sits there, 2 it runs, 3 there is not much left. At (160, 220)."""
    A.at(160, 220)
    bits = {0: [ell(0, 0, 9, 4.5)] + [ell(a * 13, -5 - 4 * (1 - a * a), 1.8) for a in (-1, -0.45, 0.3, 0.9)], 1: [ell(0, 0, 9.5, 5), ell(-7, 3, 4, 3), ell(7, 2, 4.4, 3)],
            2: [ell(0, 0, 8.6, 4.6), cap([(-6, 2), (-6.6, 14)], 2.2), cap([(1, 2), (1.4, 24)], 2.6), cap([(7, 2), (7.4, 10)], 2.0), ell(1.5, 25, 3.2)],
            3: [ell(0, 1, 4.6, 2.4), cap([(1, 14), (1.4, 30)], 1.5), ell(1.6, 31, 2.5), ell(-6.6, 15, 2)]}[k]
    A.put(joined(*bits), "plume", lambda X, Y: 1.0 - 0.10 * (X > 3), 1.0, line="plume", lit=0.3, fall=3)
    if k in (1, 2):
        A.put(ell(-1, -0.6, 2.6, 1.5), "plume", 0.30)
    A.at(0, 0)


def bottle(A, k):
    """A bottle that floats on its side, with a letter in it. k: how the water has it. At (160, the waterline)."""
    A.at(160, W - 2, 1.0, (-24, -14, -4)[k])
    A.put(joined(box(-11, -4.6, 6, 4.6, 3), box(4, -2.2, 13, 2.2, 1)), "weed", 0.80, 1.2, lit=0.35, fall=4, name="glass")
    A.put(box(-8, -2.6, 3.4, 2.4, 0.8), "wall", 1.0, 0, clip="glass")
    A.put(cap([(-5.6, -0.8), (1.2, -0.8)], 0.4), "vest", 0.4, clip="glass")
    A.put(cap([(-5.6, 0.9), (-0.8, 0.9)], 0.4), "ink", 0, clip="glass")
    A.put(box(12, -2.2, 15.4, 2.2, 0.6), "timber", 0.8, 0.9)
    A.put(cap([(-8.6, -3.2), (3, -3.2)], 0.5), "wall", 1.0)
    A.at(0, 0)


# ------------------------------------------------------------------------------------- the clam --
CLAMX = LEDGEW[0][0] - 100                                                   # it was drawn with its right lip at 100


def clam(A, pose="open"):
    """A giant clam that sits with its mouth up: what falls into it, it keeps for a moment. pose open (a fin in it), bare, pearl, shut."""
    at = lambda: A.at(CLAMX, 0)                                              # noqa: E731
    at()
    hx, hy = 76, 598 * 1.2                                                   # where its ribs meet, under the sand
    lo = [(38, 555), (45, 551), (52, 549)]
    dip = [(54, 556), (57, 563), (63, 560), (69, 565), (76, 561), (82, 565), (88, 561), (94, 565), (98, 556)]
    ro = [(100, 551), (107, 554), (113, 557)]
    foot = [(116.6, 562), (117, 570), (112, 581), (102, 588), (89, 592), (76, 593), (62, 592), (49, 588), (39, 580), (33.6, 569), (34.6, 561)]
    flute = lambda X, Y: np.cos((np.arctan2(X - hx, hy - Y)) * 15.0)                                             # noqa: E731

    def shellv(base):
        def f(X, Y):
            r = np.hypot((X - hx), (Y - hy))
            return base + 0.26 * flute(X, Y) - 0.0045 * (X - hx) + 0.03 * np.cos(r / 2.2) - 0.008 * np.maximum(0, Y - 570 * 1.2)
        return f
    if pose != "shut":
        top = []                                                             # the other valve, standing up behind: a scalloped fan, and its lining
        for k in range(29):
            a = math.pi * (k / 28)
            rr = 1.0 + 0.055 * cos(a * 14)
            top.append((hx - 40.5 * rr * cos(a), 562 - 37 * rr * sin(a) ** 0.85))
        A.put(poly(U(top + [(108, 568), (44, 568)])), "shell", 0.62, 1.5, lit=0.35, fall=3, name="fan")
        inner = poly(U([(hx + (a - hx) * 0.90, 567 + (b - 567) * 0.90) for a, b in top] + [(110, 570), (42, 570)]))

        def lining(X, Y):
            r = np.hypot((X - hx) / 43, (Y - 566 * 1.2) / 49)
            return 0.10 + 0.70 * np.clip(r, 0, 1) ** 1.4 - 0.12 * np.cos(np.arctan2(566 * 1.2 - Y, X - hx) * 14) - 0.10 * (X > hx + 16)
        A.put(inner, "nacre", lining, 0, clip="fan", dith=0.6)
        A.put(blob(*U([(45, 566), (51, 555), (63, 551), (76, 553), (89, 551), (101, 555), (108, 566), (76, 574)])), "viol", lambda X, Y: 0.16 + 0.25 * np.cos(X / 3.1) - 0.012 * (Y - 560 * 1.2), clip="fan", dith=0.6)   # his mantle, and the dark of his throat
        A.put(ell(76, 565 * 1.2, 19, 9), "abyss", 0.0, clip="fan")
        if pose == "open":
            finart(A, "green", 78 + CLAMX, 566, -72, 0.84, False, L=43)
        if pose == "pearl":
            A.at(76 + CLAMX, 557)
            A.put(ell(0, 0, 9.6), "pearl", 0.70, 1.3, lit=0.9, fall=9)
            A.put(ell(1.6, 5, 5.4, 2.6), "coral", 1.0)
            A.put(ell(-3.4, -3.8, 2.6, 2.2), "wall", 1.0)
        at()
        A.put(poly(curve(U(lo + dip + ro + foot), 5)), "shell", shellv(0.50), 1.5, lit=0.26, fall=6, dith=0.5)
        lip = curve(U(lo + dip + ro), 5, False)
        A.put(cap(lip, 2.4), "viol", 0.55, 1.1, lit=0.4, fall=2.4)
        A.put(cap([(a, b - 1.1) for a, b in lip], 0.7), "viol", 1.0)
        A.at(0, 0)
        return
    rim = [(33, 561), (39, 556), (47, 562), (56, 554), (65, 562), (76, 554), (87, 562), (96, 554), (105, 562), (112, 557), (117, 562)]
    up = [(114, 550), (105, 541), (93, 535), (76, 532), (59, 535), (46, 541), (37, 551)]
    A.put(poly(curve(U(rim + foot), 5)), "shell", shellv(0.46), 1.5, lit=0.24, fall=6, dith=0.5)

    def upper(X, Y):
        a = np.arctan2(X - hx, Y - 505 * 1.2)
        return 0.66 + 0.24 * np.cos(a * 15) - 0.004 * (X - hx) + 0.03 * np.cos(np.hypot(X - hx, Y - 505 * 1.2) / 2.2) - 0.010 * (Y - 545 * 1.2)
    A.put(poly(curve(U(rim + up), 5)), "shell", upper, 1.5, lit=0.32, fall=7, dith=0.5)
    A.put(cap(curve(U(rim), 5, False), 0.9), "ink", 0)
    A.at(0, 0)


# ------------------------------------------------------------------------------------ the moray --
CAVE = (306, 542)


def cave(P):
    """His door: a hole in the rock, its edge worn smooth."""
    P.at(*CAVE)
    P.put(blob((-13, -6), (-6, -15), (6, -16), (20, -14), (20, 14), (4, 13), (-8, 10), (-14, 3)), "reeflow", 0.9, 1.3, line="abyss")
    P.put(blob((-11, -5), (-5, -13), (6, -14), (20, -12), (20, 12), (4, 11), (-7, 8.4), (-12, 3)), "abyss", 0.0)
    P.at(0, 0)


def moray(A, pose="out"):
    """Olive and gold, all teeth, no feet: the paddle is a matter of principle."""
    x, l, _ = circle("moray")
    if pose == "in":                                                         # two eyes in the dark
        A.at(x + 9, l + 1)
        A.put(blob((-12, 2), (-9, -7), (2, -10), (12, -9), (12, 9), (0, 9)), "eel", 0.0, 0)
        for ex in (-5.5, 3):
            A.put(ell(ex, -2, 2.9, 3.0), "fin", 0.95, 0.9)
            A.put(ell(ex - 0.6, -1.6, 0.9, 1.9), "ink", 0)
        A.at(0, 0)
        return
    hit = pose == "hit"
    A.at(x, l)

    def coat(base):
        def f(X, Y):
            d1, d2 = S.cells(X + 90, Y + 40, 6.4, 3)
            return base + 0.34 * ((d2 - d1) < 0.22) - 0.2 * (d1 < 0.2)
        return f
    A.put(strand([(26, -2), (17, -6), (8, -11), (0, -13)], 4, 1.4), "eel", 0.75, 1.1, lit=0.3)                       # the frill along his back
    A.put(strand([(26, 12), (17, 8), (9, 4), (2, 1)], 12, 11), "eel", coat(0.42), 1.5, lit=0.34, fall=9, dith=0.3)
    op = 7 if hit else 4
    low = blob((9, 5), (-2, 6 + op * 0.4), (-13, 6 + op), (-18, 5 + op), (-18, 8 + op), (-10, 12 + op), (2, 12 + op * 0.7), (10, 11))
    top = blob((14, -9), (5, -13), (-5, -11), (-13, -6), (-20, -3), (-22, 0.6), (-18, 3), (-6, 3), (6, 4), (14, 6))
    A.put(low | poly([(12, 0), (-17, 1), (-16, 6 + op), (4, 10 + op * 0.5)]), "vest", 0.10, 1.5)                     # the inside of that mouth
    A.put(blob((4, 7), (-6, 6 + op * 0.7), (-13, 7 + op * 0.8), (-5, 10 + op * 0.7), (6, 10)), "pink", 0)
    jaw = lambda X: 5.6 + op * np.clip((8 - X) / 26, 0, 1)                                                       # noqa: E731
    A.put(low, "eel", coat(0.34), 1.3, lit=0.25, fall=5, dith=0.3, mask=lambda X, Y: Y > jaw(X) - 0.6)
    for k in range(4):
        tx = -16 + 5 * k
        ty = float(jaw(tx))
        A.put(poly([(tx - 1.5, ty + 1), (tx + 1.5, ty + 1), (tx - 0.2, ty - 3.4)]), "wall", 1.0, 0)
    if pose == "out":                                                       # across his mouth, and his teeth are over it
        finart(A, "paddle", x - 1, l + 3.4, 157, 0.82, False, L=40)
        A.at(x, l)
    A.put(top, "eel", coat(0.50), 1.5, lit=0.34, fall=7, dith=0.3)
    for k in range(5):
        tx = -19 + 4.6 * k
        A.put(poly([(tx - 1.5, 2.0), (tx + 1.5, 2.0), (tx + 0.1, 6.0)]), "wall", 1.0, 0.5)
    e = ell(-5, -6, 4.4, 4.3)
    A.put(e, "fin", 0.92, 1.1, name="ee")
    A.put(ell(-5.8 if not hit else -5, -5.6, 1.3 if not hit else 0.9, 2.6 if not hit else 0.9), "ink", 0, clip="ee")
    if not hit:
        A.put(e & above(lambda X: -6.8 - 0.34 * (X + 5)), "ink", 0, clip="ee")
        A.put(e & above(lambda X: -7.8 - 0.34 * (X + 5)), "eel", 0.35, clip="ee")
    A.put(cap([(-18.6, -3), (-20.4, -6)], 0.9), "eel", 0.7, 0.7)                                                   # nostrils like chimneys
    if hit:
        for q in range(4):
            A.put(cap([(-14 + 6 * q, -18 - 2 * (q % 2)), (-16 + 7 * q, -23 - 3 * (q % 2))], 0.8), "wall", 1.0, 0.6)
    A.at(0, 0)


# ------------------------------------------------------------------------------------ the diver --
DIV = (160, 384)


def diver(A, k=0, face_=-1, fins=2, hit=False, at=DIV, rot=0.0, sc=1.0):
    """A visitor, who came to see an octopus. Origin: the middle of the body. face_ -1 swims left."""
    fl = face_ > 0
    s = 1 if k else -1
    w_ = math.radians(rot)

    def world(x, y):
        x = -x if fl else x
        return at[0] + sc * (x * cos(w_) - y * sin(w_)), at[1] + sc * (x * sin(w_) + y * cos(w_)) / 1.2

    def turn(a):
        return (180 - a if fl else a) + rot
    home = lambda: A.at(at[0], at[1], sc, rot, fl)                                                                # noqa: E731
    for j, (hip, knee, foot, v, a) in enumerate((((11, 2), (21, 2 + 5.5 * s), (31, 2 + 7 * s), 0.36, 2 + 20 * s), ((11, -1), (22, 1 - 5.5 * s), (32, 1 - 7 * s), 0.62, 0 - 20 * s))):         # legs: the far one first
        home()
        A.put(strand([hip, knee, foot], 5.0, 3.4), "suit", v, 1.3, lit=0.34, fall=5)
        fx, fl_ = world(foot[0] + 2.4, foot[1])
        if fins > (0 if j else 1):
            finart(A, "redwhite", fx, fl_, turn(a), 0.60 * sc, False, L=40, foot=True)
        else:
            A.put(blob((foot[0], foot[1] - 3), (foot[0] + 6, foot[1] - 2.6), (foot[0] + 9.4, foot[1] + 0.6), (foot[0] + 5, foot[1] + 3), (foot[0], foot[1] + 3)), "flesh", 0.78, 1.1, lit=0.2)
    home()
    if not hit:
        A.put(strand([(-8, 4), (-15, 11), (-25, 10 - 2 * s)], 3.6, 2.7), "suit", 0.34, 1.2, lit=0.3, fall=4)            # far arm
    A.put(blob((-14, -7), (0, -9.4), (12, -7), (15, 1), (6, 8), (-12, 7)), "suit", 0.54, 1.4, lit=0.42, fall=7, dith=0.5, name="suit")
    A.put(strand([(-13, 3), (0, 5), (14, 1.6)], 1.4, 1.2), "bill", 0.72, clip="suit")
    A.put(box(-8, -16, 13, -8, 3.8), "bill", lambda X, Y: 0.72 - 0.03 * (Y + 12), 1.3, lit=0.4, fall=4, name="tank")
    A.put(box(-3, -18, -1, -6) | box(7, -18, 9, -6), "ink", 0, clip="tank")
    A.put(cap([(-8, -12), (-11, -12)], 1.4), "wall", 0.4, 0.9)
    if hit:
        for q in (-1, 1):
            A.put(strand([(-9, 2), (-15 - 3 * q, 11), (-20 - 7 * q, 19)], 3.6, 2.7), "suit", 0.5 + 0.1 * q, 1.2, lit=0.3, fall=4)
            A.put(ell(-20.6 - 7 * q, 20.4, 3.2), "flesh", 0.8, 1.0, lit=0.2)
    else:
        A.put(strand([(-8, 4), (-17, 9 + 2 * s), (-27, 5 + 3 * s)], 3.8, 2.8), "suit", 0.60, 1.2, lit=0.34, fall=4)       # near arm
        A.put(ell(-29, 4.6 + 3 * s, 3.4, 3.0), "flesh", 0.84, 1.0, lit=0.2)
    A.put(ell(-20, -5, 9.6, 9.4), "suit", 0.44, 1.4, lit=0.40, fall=6)                                              # hood
    A.put(blob((-29, -8), (-22, -11), (-17, -8), (-17, 2), (-22, 4.4), (-28, 2)), "flesh", 0.78, 0)
    A.put(blob((-33, -12), (-23, -13), (-15, -11), (-15, -2), (-22, -0.6), (-33, -1.4)), "vest", 0.62, 1.2, lit=0.35, fall=2)      # the mask
    A.put(blob((-31.2, -10.2), (-23, -11), (-17, -9.4), (-17, -3.4), (-23, -2.4), (-31.2, -3)), "eyew", 1.0)
    for ex in (-28.0, -21.0):
        if hit and sc < 0.7:                                                 # small as he is, startled is two specks in a white mask
            A.dot(ex + (-1.0 if ex < -25 else 1.6), -6.2, "ink", 0)
        else:
            A.put(ell(ex - (0 if hit else 0.8), -6.4, 0.9 if hit else 1.5, 0.9 if hit else 2.1), "ink", 0)
    A.put(ell(-27, 2.4, 3.4, 2.6), "wall", 0.4, 1.0, lit=0.4)                                                        # the regulator, and its hose
    A.put(strand([(-24, 3.6), (-15, 5), (-10, -3), (-10, -11)], 1.2, 1.2), "wall", 0.06, 0.4)
    if hit:
        for bx_, by_, br in ((-30, -20, 3.4), (-23, -26, 2.4), (-36, -26, 2.0), (-28, -33, 1.6)):
            A.put(ell(bx_, by_, br) - ell(bx_, by_, br - (1.1 if sc > 0.7 else 2.4)), "deep", 1.0)
    A.at(0, 0)


# ------------------------------------------------------------------------------ what the sea does --
def curl(A, k):
    """What the ball rides on: all of a wave that is drawn. Going right; the game turns it round. At (160, the waterline)."""
    A.at(160, W)
    A.put(blob((-22, 4), (-15, -3), (-5, -9), (7, -11), (17, -7 + k), (21, 0), (19, 5), (0, 6)), "sea", lambda X, Y: 0.62 - 0.03 * Y, 1.0, line="deep", lit=0.3, fall=4)
    A.put(joined(*[ell(x, y + (0.9, -0.9, 0.2)[(k + j) % 3], q) for j, (x, y, q) in enumerate(((-20, 3, 2.6), (-13, -1.6, 3.0), (-5, -6.4, 3.4), (4, -9, 3.6), (12, -8, 3.8), (18, -3, 3.6), (20, 3, 3.0)))]), "white", 1.0, 0.8, line="deep", lit=0.3, fall=3)
    for j in range(6):
        A.put(ell(-24 + 9 * j + 2 * k, -10 - 6 * float(S.hash2(j, k, 4)), 1.0), "wall", 1.0)
    A.at(0, 0)


def hatch(A, q):
    """The gondola with its belly open, as it is in HANG EIGHT and at no other time; `in`: with a beach ball in the window and the pilot behind it."""
    gx, gy, gr = circle("gondola")
    A.at(gx, gy)
    if q == "open":
        for s in (-1, 1):                                                    # two doors that hang down, and the light out of it
            A.put(poly([(5.4 * s, 8.6), (10.8 * s, 6.0), (15.6 * s, 14.6), (12.4 * s, 17.2)]), "vest", 0.80 if s < 0 else 0.55, 1.1, lit=0.3, fall=3)
        A.put(poly([(-7.6, 6.6), (7.6, 6.6), (6.0, 11.4), (-6.0, 11.4)]), "ink", 0, 1.0)
        A.put(poly([(-6.4, 7.4), (6.4, 7.4), (4.6, 10.4), (-4.6, 10.4)]), "fin", 0.95, 0)
    else:
        A.put(box(-9.4, -4.6, 9.4, 1.8, 2), "deep", 0.55, 0.8)
        A.put(ell(4.6, -0.8, 4.4), "wall", 1.0, 0.9, name="bb")
        A.put(ell(4.6, -0.8, 4.4), "vest", 0.7, clip="bb", mask=lambda X, Y: np.cos(np.arctan2(Y + 0.8, X - 4.6) * 3) > 0.35)
        A.put(ell(-4.4, 1.0, 3.6, 3.8), "skin", 0.72, 0.6)
        A.put(ell(-4.4, -2.2, 4.0, 2.4), "wood", 0.35)
        for x in (-6.0, -2.8):
            A.dot(x, 0.6, "ink", 0)
    A.at(0, 0)


def swell(A, big):
    """A wave from the side, walking right: its foot is the waterline, its face streams (the sea's own run)."""
    A.at(160, W + 0.5)
    q = [(-65, 1), (-52, -3), (-38, -12), (-24, -27), (-10, -42), (6, -52), (22, -56), (36, -52), (47, -42), (53, -30)] if big else [(-35, 1), (-26, -2.4), (-16, -9), (-6, -16), (3, -19), (11, -18), (17, -12)]
    lip = [(47, -35), (39, -40), (31, -38), (27, -28), (30, -15), (40, -5), (54, -1), (65, 1)] if big else [(12, -13), (9, -9), (13, -4), (23, -1), (35, 1)]
    if big:
        A.put(poly(curve(lip[:6], 6, False) + [(49, 1), (46, -14), (49, -27)]), "sea", lambda X, Y: 0.20 + 0.012 * (X - 27), 0, dith=0.7)
    body = poly(curve(q + lip, 6, False))
    fx, fy = (38, -40) if big else (12, -14)
    rr = lambda X, Y: np.hypot((X - fx) * 0.7, Y - fy)                                                            # noqa: E731
    A.put(body, "sea", lambda X, Y: 0.40 - 0.006 * Y + 0.28 * np.exp(-((rr(X, Y) - (14 if big else 6)) / (8 if big else 5)) ** 2) + 0.06 * np.cos(np.arctan2(Y - fy, X - fx) * 11), 1.4, lit=0.15, fall=6, dith=0.6, name="wv")
    sl, X, Y = A.world(body.box, 3)
    u = np.arctan2(Y - fy, (X - fx) * 0.7)
    on = A.names["wv"][sl] & (np.cos(u * 13 + 2 * S.noise(X, Y, 9, 4)) > 0.25) & (rr(X, Y) > (7 if big else 4)) & (Y < -2)
    b = S.bayer(X.shape, (slice(sl[0].start + A.y0, None), slice(sl[1].start + A.x0, None))) - 0.5
    p = np.floor((-rr(X, Y) / (36 if big else 22)) * SEA[1] + b * 0.8).astype(int) % SEA[1]
    v = np.clip(np.floor((0.9 - rr(X, Y) / (90 if big else 44)) * (SEA[2] - 1) + 0.5 + b), 0, SEA[2] - 1).astype(int)
    A.ix[sl][on] = (SEA[0] + p * SEA[2] + v)[on]
    crest = curve(q[4 if big else 2:] + lip[:1], 6, False)
    n = len(crest)
    A.put(joined(*[ell(crest[int(j / 23 * (n - 1))][0] + 1.6 * (float(S.hash2(j, 1)) - 0.5), crest[int(j / 23 * (n - 1))][1] + 0.6, (1.6 + 3.6 * (j / 23) ** 2 * (0.6 + 0.7 * float(S.hash2(j, 2)))) * (1 if big else 0.72)) for j in range(24)]), "foam", 0.86, 1.2, lit=0.4, fall=3)
    for j in range(14 if big else 6):                                        # what falls off its lip, what is blown back
        x, y = ((46 + 14 * float(S.hash2(j, 5)), -30 + 28 * float(S.hash2(j, 6)) ** 1.3) if j % 2 else (-14 + 40 * float(S.hash2(j, 8)), -56 - 9 * float(S.hash2(j, 9)))) if big else (12 + 9 * float(S.hash2(j, 5)), -10 + 9 * float(S.hash2(j, 6)))
        A.put(ell(x, y, 0.9 + 0.8 * float(S.hash2(j, 7))), "wall", 1.0)
    for j in range(20 if big else 11):
        x = (-62 + 124 * j / 19) if big else (-33 + 66 * j / 10)
        A.put(ell(x, 0.4 + 0.8 * sin(j * 1.9), (3.6 if big else 2.6) + 1.2 * float(S.hash2(j, 11)), 2.2), "white", 0.95, 0, lit=0.35, fall=3)
    A.at(0, 0)


def splash(A, k, sc=1.0):
    """A ball going through the surface: up, out, and down again."""
    A.at(160, W, sc)
    h = lambda j, m: float(S.hash2(j, 3, m))                                                                       # noqa: E731
    r, up = (13, 17, 21)[k], (14, 27, 19)[k]
    if k < 2:
        jets = [strand([(a * r * 0.62, 2), (a * r * 0.95, -up * 0.62 * (1 - 0.3 * a * a)), (a * r * 1.45, -up * (1 - 0.35 * a * a) * (0.75 + 0.4 * h(j, 1)))], 3.4, 0.9) for j, a in enumerate(np.linspace(-1, 1, 7))]
        A.put(joined(*jets, ell(0, 1, r, 4)), "foam", lambda X, Y: 0.75 - 0.012 * Y, 1.1, line="deep", lit=0.35, fall=4)
    A.put(ell(0, 1.4, r + 3 * k, 3.6) - ell(0, 0.6, r + 3 * k - 4.5, 1.7), "white", 1.0, 0)
    for j in range((5, 11, 13)[k]):
        a = (j / (4, 10, 12)[k] - 0.5) * 2
        A.put(ell(a * r * 1.7, -up * (1.15 - 0.55 * a * a) * (0.75 + 0.5 * h(j, 5)) + (8 if k == 2 else 0), 1.2 + 0.9 * h(j, 6)), "wall", 1.0, 0.6, line="deep")
    A.at(0, 0)


def popped(A):
    """An urchin has had it."""
    A.at(160, W)
    star = poly([((19 if j % 2 else 11) * cos(TAU * j / 18), (19 if j % 2 else 11) * sin(TAU * j / 18)) for j in range(18)])
    A.put(star, "wall", 1.0, 1.5)
    A.put(ell(0, 0, 8.4), "bill", 0.95, 0)
    for j, (rp, v) in enumerate((("vest", 0.62), ("white", 1.0), ("bill", 0.7), ("white", 1.0), ("sky", 0.0), ("white", 1.0), ("vest", 0.62), ("sky", 0.0))):    # its panels, going their ways
        a = TAU * j / 8 + 0.3
        c, q = (21 * cos(a), 19 * sin(a)), a + 0.6 * (-1) ** j
        A.put(blob((c[0] + 6 * cos(q), c[1] + 6 * sin(q)), (c[0] + 3 * cos(q + 1.7), c[1] + 3 * sin(q + 1.7)), (c[0] - 5 * cos(q), c[1] - 5 * sin(q)), (c[0] + 2 * cos(q - 1.6), c[1] + 2 * sin(q - 1.6))), rp, v, 1.2, lit=0.3, fall=3)
    A.at(0, 0)


def flatball(A):
    """What is left of one, and it knows."""
    A.at(160, W, 1.0, -6)
    A.put(blob((-14, 5), (-14.5, 0), (-10, -4), (-5, -2.6), (0, -6), (6, -6), (9.6, -1.4), (14, 0.4), (15, 4.6), (8, 7), (-7, 7)), "white", 1.0, 1.3, lit=0.3, fall=5, name="fb")
    for a, b, rp, v in ((-13, -7, "vest", 0.64), (-1, 4, "bill", 0.7), (9, 13, "sky", 0.0)):
        A.put(blob((a - 1, 10), (a + 1.4, -9), (b - 1, -9), (b + 1, 10)), rp, v, clip="fb", lit=0.2)
    A.put(strand([(-12, 1.6), (-6, 3.4), (0, 1), (5, 3.4), (12, 3)], 0.6, 0.6), "wall", 0.12, clip="fb")
    A.put(cap([(-4, -3), (-3, 1.4)], 0.5) | cap([(8, -2), (5.6, 1.6)], 0.5), "wall", 0.12, clip="fb")
    A.put(cap([(1.4, -6), (2.6, -9.6)], 1.1), "wall", 1.0, 0.8)
    A.at(0, 0)


def inkpuff(A):
    """What he keeps for emergencies: once a ball."""
    A.at(160, W)
    h = lambda j, m: float(S.hash2(j, 7, m))                                                                       # noqa: E731
    P_ = [((24 * h(j, 1) + 5) * cos(j * 2.4), (15 * h(j, 2) + 3) * sin(j * 2.4), 8 + 6 * h(j, 3)) for j in range(17)]
    A.put(joined(*[ell(*p) for p in P_]), "inky", 0.2, 1.3, line="deep")
    for x, y, r in sorted(P_, key=lambda q: q[1]):
        A.put(ell(x, y, r), "inky", lambda X, Y, x=x, y=y, r=r: 0.52 - 0.50 * np.clip((Y - y) / r, -0.7, 1) - 0.25 * np.clip((X - x) / r, -0.6, 1), lit=0.35, fall=r * 0.6, dith=0.9)
    for j in range(14):
        a, f = TAU * h(j, 5), 1.2 + 0.5 * h(j, 6)
        A.put(ell(30 * f * cos(a), 19 * f * sin(a), 0.9 + 1.5 * h(j, 8)), "ink", 0)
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
            elif nm in ("sea", "current"):
                ms = int(ms * dict(squall=0.62, gold=1.2, deep=1.4)[sid])
            runs[nm] = (fr, ms)
        t.scene(sid, label, note, runs, art, art_low=[f(c) for c in t.low_art])


def top_life(t, solid, P):
    """The lighthouse's beam."""
    X, Y = E.XW, E.YW
    # the beam: it turns, so what one sees of it is its length. A place d along it is lit while cos(angle) > d
    cx, cy = 76, 121 * 1.2 - 60.5 * LH
    dx, dy = X - cx, Y - cy
    r = np.abs(dx) / 74
    side = dx < 0
    m = (np.abs(dy) < 1.6 + 0.10 * np.abs(dx)) & (np.abs(dx) > 5.5) & (r < 1) & ~solid & (P.ix < 64)
    skyix = np.isin(P.ix, ramp("skyall"))
    m &= skyix
    m &= (np.abs(dy) < 0.6 + 0.10 * np.abs(dx)) | (S.bayer(X.shape) < 0.5)
    b = S.bayer(X.shape)
    k = np.clip(np.floor(r * 5 + (b - 0.5) * 0.9), 0, 4).astype(int) + 5 * side
    v = np.isin(P.ix, ramp("skyall")[3:]).astype(int)
    fr = []
    for f in range(24):
        a = cos(TAU * f / 24)
        row = []
        for q in range(10):
            d = (q % 5 + 0.5) / 5
            on = max(0.0, min(1.0, ((-a if q >= 5 else a) - d) * 5 + 0.5)) * (0.85 - 0.45 * d)
            for w in (0, 1):
                row.append(K.lerp(E.TABLE[ramp("skyall")[2 + w]], (255, 250, 214), on * 0.78))
        fr.append(row)
    i = t.run("beam", 20, fr, 110)
    t.label(E.wwin(0, 0, 320, 640), m, i + k * 2 + v)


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
        x, y = X - 304, Y - 100 * 1.2
        w = 2.0 * np.sin(TAU * (x / 15 - k / 8)) * np.clip(x / 8, 0, 1)
        h = 5.2 - 0.27 * x
        d = np.maximum(np.abs(y - w) - h, np.maximum(-x, x - 14))
        s = np.cos(TAU * (x / 15 - k / 8))
        c = np.where((s > 0)[..., None], E.R["fin"][3], E.R["fin"][1])
        c = np.where((d > -0.1)[..., None], E.R["ink"][0], c)
        return c, (d < 1.0).astype(np.float32)
    t.animate("pennant", E.mwin(300, 89, 320, 109), fn, 8, 5, 90, free=free)


SUN = (35, 32)


def sun_rays(t, free):
    """Sixteen rays that turn; the sun itself stands still."""
    c = (SUN[0], SUN[1] * 1.2)

    X, Y = E.XW, E.YW
    r, a = np.hypot(X - c[0], Y - c[1]), (np.arctan2(Y - c[1], X - c[0]) / TAU * 16 + 0.5) % 16
    k = np.floor(a).astype(int)
    u = np.abs(a - k - 0.5) * r * TAU / 16
    m = (r > 21.5) & (r < np.where(k % 2, 27, 33)) & (u < np.where(k % 2, 1.6, 2.7) * (1 - (r - 21.5) / np.where(k % 2, 7.5, 14)) + 0.3) & free & (t.lab == 0)
    n = 8
    i = t.run("rays", n, [[K.lerp((255, 190, 60), (255, 252, 214), max(0.0, cos(TAU * (q / n - f / 16))) ** 2) for q in range(n)] for f in range(16)], 90)
    t.lab[m] = (i + k % n)[m]
    gx, gy, _ = circle("gondola")

    def prop(X, Y, k):                                                     # behind the gondola: slow, one can count its blades
        x, y = X - gx - 18.4, Y - gy * 1.2
        h = 9.5 * abs(cos(math.pi * (k + 0.5) / 6))
        return np.where((np.abs(y) < h - 1.2)[..., None], E.rc("wall", 0.62 + 0.3 * np.sign(y)), E.R["ink"][0]), ((np.abs(y) < h) & (np.abs(x) < 1.7)).astype(np.float32)
    t.animate("prop", E.mwin(gx + 14, gy - 10, gx + 24, gy + 10), prop, 6, 5, 90, free=free)


# ============================================================================ those who come and go ==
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
    edge = [(-20, 190), (18, 196), (52, 206), (92, 219), (134, 231), (180, 242), (230, 253), (282, 264), (345, 275)]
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
    n = len(E_)
    crest = []
    for j in range(44):                                                    # its crest, breaking hardest at the left and running out along the shoulder
        f = j / 43
        q = E_[min(n - 1, int(f * 0.80 * (n - 1)))]
        r = 2.4 + 9.5 * (1 - f) ** 1.7 * (0.65 + 0.6 * h(j, 5))
        crest.append((q[0] + 3 * (h(j, 6) - 0.5), q[1] + 0.35 * r - 2, r))
        if f < 0.42:                                                       # and what has already come down, on the face under it
            crest.append((q[0] - 4 + 9 * h(j, 7), q[1] + r * 1.5 + 7 * h(j, 8), r * 0.72))
    A.put(joined(*[ell(*q) for q in crest]), "foam", 0.6, 1.4)
    for x, y_, r in sorted(crest, key=lambda q: -q[1]):
        A.put(ell(x, y_, r), "foam", lambda X, Y, y_=y_, r=r: 0.72 - 0.56 * np.clip((Y - y_) / r, -0.5, 1), lit=0.34, fall=r * 0.7, dith=0.5)
    sl, X, Y = A.world((0, 200 * 1.2, 190, (W + 6) * 1.2), 0)                # and a lace of it left lying on the face, thinner the further down
    under_ = Y - np.interp(X, [q[0] for q in E_], [q[1] for q in E_])
    lace_ = S.lace((X * 0.9 + Y * 0.5) * 0.55, Y - X * 0.45, 12, 4 + k, 0.30) > 0.35 + under_ / 90 + X / 260
    A.field(lace_ & (under_ > 10) & (S.noise(X, Y, 15, 5) > 0.35), "foam", np.full(X.shape, 0.75), 0.0, sl)
    for j in range(20):                                                    # the board's own wake
        A.put(ell(30 + 46 * h(j, 11), (283 + 15 * h(j, 12)) * 1.2, 1.4 + 3.4 * h(j, 13)), "foam", 0.9, 0, lit=0.3, fall=3)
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
REST = ["pel-idle", "boy-one", "gull0-1", "gull1-0", "gull2-2", "clam-pearl", "moray-bare", "diver-l0-one"]              # all of them, going about their business


def flap(n, pts=((0, 0, 0),), loop=2.4, step=0.14, at=0):
    q = ["gull%d-%d" % (n, k) for k in (0, 1, 2, 1)]
    return along(q[at:] + q[:at], list(pts), loop, step)


def bare(*keys):
    return [("bare-" + k, 0, 0) for k in keys]


def turns(*q):
    """Poses one after another: (name, from, to)."""
    return [(n, 0, 0, a, b) for n, a, b in q]


def story(t):
    base = ["face-calm"] + REST
    lp = 2.4
    t.panel("He got the board first", "Ocho has eight feet and two fins. The fins are your flippers, and they are in the middle of the table: sky above, reef below.", 199,
            ball=[(134, 303, 0), (136, 301, 0.6), (138, 303, 1.2), (136, 305, 1.8), (134, 303, lp)], sec=0.3, hide=base + list(SIX),
            cast=looks(("calm", 0, 1.5), ("bob", 1.5, lp)) + bare("left2", "right2") + along(["ring0", "ring1"], [(105, 299, 0), (109, 299, 1.2), (105, 299, lp)], lp, 0.3) + along(["shoall0", "shoall1"], [(150, 332, 0), (120, 336, lp)], lp) +
            [("pelfin", 0, 0)], led=0)
    lp = 2.4
    t.panel("Up falls down", "A pelican throws the ball and the sky plays with it, but what goes up falls back to him. Bare arms go up there too, feeling about for a fin.", 2,
            ball=[(74, 170, 0), (74, 170, 0.35), (92, 150, 0.45), (108, 138, 0.6), (140, 124, 0.85), (166, 130, 1.0), (186, 100, 1.3), (196, 140, 1.7), (178, 202, lp)], sec=0.82, trail=4,
            hide=base + list(SIX), cast=turns(("pel-wind", 0, 0.38), ("pel-throw", 0.38, 1.1), ("pel-idle", 1.1, lp)) + bare("left3", "right3", "left2", "right2") + flap(0, loop=lp) + flap(1, loop=lp, at=1) + flap(2, loop=lp, at=2) +
            [("boy-idle", 0, 0)], led=1)
    lp = 2.3
    t.panel("Down falls up", "Under water it floats back up, and he ducks his head to look. The same fin kicks DOWN: at the clam, and the diver.", 299,
            ball=[(70, 462, 0), (88, 404, 0.4), (112, 354, 0.8), (84, 386, 1.0), (54, 402, 1.2), (47, 440, 1.5), (52, 506, lp)], sec=1.0, trail=2,
            hide=base + list(SIX) + ["left", "right"], cast=[("nohead", 0, 0), ("duck-look", 0, 0, 0, 0.75), ("duck-grin", 0, 0, 0.75, lp)] + kick("left", [0.8], lp, "a") + kick("right", [], lp) + bare("left4") +
            along(["divedown0", "divedown1"], [(0, 0, 0), (4, 3, lp / 2), (0, 0, lp)], lp, 0.3), led=2)
    lp = 2.8
    t.panel("Somebody's fin", "Six odd fins are about, and most are on somebody. Knock one loose, and an arm eases it off while he looks the other way.", 100,
            ball=[(140, 250, 0), (150, 192, 0.35), (184, 146, 0.7), (150, 130, 1.1), (118, 170, 1.6), (112, 220, 2.1), (140, 250, lp)], sec=0.36, trail=4,
            hide=base + list(SIX), cast=[("pelfin", 0, 0), ("pel-idle", 0, 0)] + looks(("innocent", 0, 2.1), ("sly", 2.1, lp)) + bare("left2", "left3", "right3") + [("boy-tug", 0, 0), ("ease", 0, 0)] + flap(0, loop=lp) + flap(1, loop=lp, at=1), led=3)
    lp = 3.0
    t.panel("One up, one down", "Every fin he finds is another flipper, up there or down here. With eight, the ball goes hand over hand.", 172, event="blush",
            ball=[(132, 312, 0), (118, 262, 0.35), (92, 208, 0.7), (150, 192, 1.05), (228, 208, 1.4), (196, 262, 1.8), (188, 312, 2.15), (160, 340, 2.35), (132, 312, lp)], sec=1.24, trail=6,
            hide=base + ["left", "right", "left2", "right2"], cast=looks(("upleft", 0, 1.0), ("up", 1.0, 1.2), ("upright", 1.2, 1.9), ("grin", 1.9, lp)) + kick("left", [0.05], lp) + kick("right", [2.15], lp) + kick("left2", [0.72], lp) + kick("right2", [1.42], lp) +
            [("pel-idle", 0, 0), ("boy-one", 0, 0)], led=4)
    lp = 2.6
    t.panel("Out of breath", "Eight bubbles, and then it goes flat and sinks to whatever lives down here. The longest arm has the moray's canoe paddle.", 440, scene="deep",
            ball=[(190, 572, 0), (206, 562, 0.7), (236, 546, 1.4), (258, 528, 1.9), (200, 558, 2.2), (170, 576, lp)], sec=1.92, trail=2, hide=base + ["right4", "left4"],
            cast=kick("right4", [1.9], lp, "a") + [("wreckfin", 0, 0), ("clam-shut", 0, 0), ("moray-bare", 0, 0)] + along(["peer"], [(0, 0, 0), (2, 3, lp / 2), (0, 0, lp)], lp, 0.2) + along(["bub1"], [(196, 552, 0), (226, 446, lp)], lp) + along(["bub0"], [(222, 556, 0), (250, 448, lp)], lp) +
            along(["bub2"], [(210, 520, 0), (236, 420, lp)], lp), hold=dict(air=7, eye=2, finlamps=10), led=5)
    lp = 2.0
    t.panel("The third wave", "Two small, then a big one, and it takes him with it. Put the ball on its shoulder and it rides to the pier.", 141, scene="squall", event="white",
            ball=[(232, 192, 0), (254, 206, lp / 2), (232, 192, lp)], sec=0.45, trail=3, hide=base + list(SIX) + ["left", "right"],
            cast=[("gone", 0, 0), ("pel-hit", 0, 0), ("boy-hit", 0, 0)] + along(["wave0", "wave1"], [(-14, 6, 0), (6, 0, lp / 2), (-14, 6, lp)], lp, 0.16) + along(["lift0", "lift1"], [(2, 4, 0), (12, -3, lp / 2), (2, 4, lp)], lp, 0.16), led=6)
    t.panel("Hang eight", "All eight, and the board, and the wave. Forty seconds, and every flipper you have is a foot on it.", 106, scene="gold", event="rings",
            ball=[(276, 200, 0), (254, 160, 0.5), (232, 120, 1.0), (254, 160, 1.5), (276, 200, lp)], sec=0.5, trail=2, hide=base + list(SIX) + ["left", "right"],
            cast=[("gone", 0, 0), ("pel-idle", 0, 0)] + along(["cheer0", "cheer1"], [(0, 0, 0)], lp, 0.2) + along(["wall0", "wall1"], [(0, 0, 0), (0, -3, lp / 2), (0, 0, lp)], lp, 0.16) + along(["ride0", "ride1"], [(0, 2, 0), (2, -2, lp / 2), (0, 2, lp)], lp, 0.16), led=7)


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
    ln, un, sea = r["current"]["frames"], r["under"]["frames"], r["sea"]["frames"]
    t.event("splash", "A ball goes through the surface", {"current": ([white(ln[k % len(ln)], a) for k, a in enumerate((0.9, 0.7, 0.8, 0.5, 0.6, 0.3, 0.15))], 70),
                                                          "under": ([white(un[k % len(un)], a) for k, a in enumerate((0.5, 0.35, 0.2, 0.1))], 80)}, "Foam along the line, light below it")
    # A WAVE IS COLOURS: 2.6 s in from the horizon, then the line goes white from end to end and the light goes down after it. 36 pictures of 100 ms
    for nm, big in (("small", 0.35), ("big", 1.0)):
        ks = range(36)
        sf = [[c for j in range(12) for v in (0, 1) for c in [tuple(np.clip(t.seafn((j + 0.5) / 12, v, (k * 0.077) % 1, 1.12 * (k / 26) ** 1.5 if k < 30 else None, big), 0, 255))]] for k in ks]
        up = [max(0.0, 1 - abs(k - 26.5) / 1.6) if k < 27 else max(0.0, 1 - (k - 26.5) / (5 + 4 * big)) for k in ks]
        t.event("wave-" + nm, "A wave comes in", {"sea": (sf, 100), "current": ([[K.lerp(q, (255, 255, 255), (0.55 + 0.45 * big) * a * (1 - 0.35 * ((j * 5 + k * 3) % 13 < 4))) for j, q in enumerate(ln[k % len(ln)])] for k, a in enumerate(up)], 100),
                                                  "under": ([white(un[k % len(un)], (0.35 + 0.45 * big) * up[max(0, k - 1)]) for k in ks], 100)}, "A line on the horizon, and then it is here")
    t.event("set", "A set comes through", {"sea": ([white(sea[(2 * k) % len(sea)], 0.32 * max(0, sin(k * 0.52)) ** 2) for k in range(24)], 60)}, "The swells close up and whiten")
    lg = r["finlamps"]
    t.event("fin", "He finds a fin", {"finlamps": ([[lg["on"][k] if (k + q) % 3 else (255, 255, 255) for k in range(6)] for q in range(14)], 80),
                                      "skin": ([skin_frames("blush")[k % 14] for k in range(20)], 60)}, "One more flipper")
    t.event("sign", "The sign flashes", {"bulbs": ([[(255, 255, 240) if q % 2 else (150, 74, 40)] * 8 for q in range(14)], 90), "gulllamp": ([[(255, 255, 240) if q % 2 else (90, 20, 30)] * 3 for q in range(14)], 90)}, "All three gulls")
    ey = r["eye"]["frames"]
    t.event("wake", "The eye opens", {"eye": ([ey[0], ey[1], ey[1], ey[2], ey[1], ey[2], ey[3], ey[3], ey[3], ey[3], ey[2], ey[1]], 160),
                                      "kelp": ([dark(q, 0.5) for q in r["kelp"]["frames"]], 100)}, "Everything down there goes quiet")
    bm = r["beam"]["frames"]
    t.event("lamp", "The lighthouse flashes", {"beam": ([white(bm[0], 0.8 if k % 2 == 0 else 0.0) for k in range(8)], 70)}, "Jackpot")


def demo(t):
    """Seventeen seconds: up, hand over hand, down, back up, and a drift that is caught."""
    q = [(74, 170, 0), (74, 170, 0.6), (100, 148, 0.75), (118, 102, 1.0), (150, 124, 1.3), (182, 112, 1.6), (170, 170, 2.0), (112, 206, 2.4), (92, 206, 2.5), (150, 176, 2.8), (178, 120, 3.1), (190, 200, 3.5), (160, 260, 3.9), (136, 303, 4.2),
         (137, 301, 4.8), (136, 304, 5.2), (150, 260, 5.4), (228, 210, 5.8), (170, 186, 6.1), (166, 312, 6.7), (150, 350, 7.0), (128, 344, 7.4), (112, 348, 7.6), (70, 400, 7.9), (44, 430, 8.1), (64, 470, 8.4), (56, 540, 8.8), (56, 552, 9.6),
         (90, 540, 9.9), (170, 580, 10.4), (244, 540, 11.0), (270, 500, 11.4), (240, 552, 11.8), (160, 560, 12.3), (74, 500, 13.0), (62, 420, 13.6), (100, 352, 14.2), (150, 322, 14.6), (150, 304, 15.0), (118, 304, 15.8), (104, 303, 16.1),
         (122, 262, 16.3), (156, 246, 16.6), (180, 270, 16.9), (176, 303, 17.2), (150, 304, 17.8), (74, 170, 18.4)]
    t.ball(q)
    t.flips = [(2.5, "left2"), (5.2, "left"), (5.8, "right2"), (8.1, "left4"), (11.4, "right4"), (16.1, "left")]


# ================================================================================================= the build ==
PLATE = None
SEA = (0, 8, 3)
AIRX = lambda k: round(113 + 13.0 * k)                                   # noqa: E731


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


def glow(t, solid):
    """What lives in the dark and lights up: specks that come and go, down by the eye."""
    n = 8
    pat = [[max(0.0, cos(TAU * (k / n - f / 16))) ** 3 for k in range(n)] for f in range(16)]
    i = t.lamprun("glow", n, [(110, 240, 220), (150, 220, 255)] * 4, off=[(10, 34, 74)] * n, pattern=pat, ms=170)
    for k in range(46):
        x, l = int(100 + 150 * float(S.hash2(k, 1))), int(534 + 96 * float(S.hash2(k, 2)))
        if not solid[l - 1:l + 2, x - 1:x + 2].any():
            t.lab[l, x] = i + k % n
            if k % 5 == 0:
                t.lab[l, x + 1] = i + k % n


def build(out):
    global PLATE, SEA, GLAMP
    t = Back(NAME, COMMON, TOP, LOW, height=640)
    t.title, t.ball_edge = "EIGHT WAYS", True
    assert t.run("skin", NP * 5, skin_frames("calm"), 130) == SK
    X, Y = E.XW, E.YW
    y = lines(Y)
    P = PLATE = Art(0, 0, 320, 640)
    paint_sky(P)
    P.at(*SUN)
    P.put(ell(0, 0, 18), "sunny", 0.9, 0, lit=0.5, fall=14)
    paint_clouds(P)
    P.field((y >= HZ) & (y < 424), "sea", np.where(y < W, 0.62 - 0.25 * (y - HZ) / (W - HZ), np.interp(y, [W, 330, 424], [0.72, 0.62, 0.42])) + 0.05 * (S.fnoise(X, Y, 50, 3) - 0.5), 0.8)
    P.field(y >= 424, "sealow", np.interp(y, [424, 500, 590, 640], [0.895, 0.84, 0.58, 0.20]) + 0.06 * (S.fnoise(X, Y, 50, 3) - 0.5), 0.9)
    pit = np.hypot((X - EYE[0]) / 1.45, (Y - (EYE[1] + 4) * 1.2)) - 34         # and a dark place at the foot of it, that comes on by degrees
    P.field((y >= 424) & (pit < 24), "sealow", np.maximum(1 / 6, np.interp(y, [424, 500, 590, 640], [0.895, 0.84, 0.58, 0.20]) * np.clip(pit / 24, 0, 1) + (1 / 6) * (1 - np.clip(pit / 24, 0, 1))), 0.9)
    P.field((y >= 424) & (pit < 0), "sealow", np.full(y.shape, 1 / 6), 0.0)
    P.touch[:] = False
    headland(P)
    post(P)
    mooring(P)
    blimp(P)
    reef_walls(P)
    pier(P)
    sandbank(P)
    rope(P, [(8, -4), (8, 304)])
    rope(P, [(312, -4), (312, 109)])
    rope(P, [(312, 181), (312, 304)])
    cave(P)
    wreck(P)
    ledge(P)
    solid0 = P.touch.copy()
    deep_whale(P)
    P.touch = solid0
    coral_fan(P, 7, 520, 26, "coral", 0.6, 1, 0.1)
    coral_fan(P, 316, 376, 20, "vest", 0.55, 7, -0.3)
    coral_fan(P, 5, 404, 22, "pink", 0, 3, 0.2)
    sponge(P, 3, 468, "fin", 3, 22, 4)
    brain(P, 318, 436, 11, "orange", 0.55, 2)
    urchin(P, 35, 307, 4.6, 1)
    urchin(P, 43, 319, 5.0, 2)
    urchin(P, 42, 333, 4.4, 3)
    crab(P, 293, 305, 0.7)
    telly(P)
    air = np.zeros((640, 320), np.int32)                                    # the breath: a lamp in each of eight clean bubbles
    for k in range(8):
        cx, cl, r = AIRX(k), 541 + round(2 * sin(k * 1.3)), 6.4 - 0.3 * k
        q = np.hypot(X - cx, Y - cl * 1.2)
        rim, gl = (q >= r) & (q < r + 1.1), np.hypot(X - cx + r * 0.36, Y - cl * 1.2 + r * 0.40) < 1.3
        P.ix[rim & (X + Y / 1.2 < cx + cl)] = ramp("deep")[7]
        P.ix[rim & (X + Y / 1.2 >= cx + cl)] = ramp("deep")[5]
        air[(q < r)] = k + 1
        air[gl] = 0
        P.ix[gl] = ramp("wall")[4]
        P.touch |= rim | gl | (q < r)
    P.at(0, 0)
    # ---------------------------------------------------------------- things that move
    solid = P.touch.copy()
    t.rgb[:] = E.up(np.concatenate([t.colours(P.ix[:424]), t.colours(P.ix[424:], "low")]))
    t.arts("eye", [(lambda A, g: (whale_lids(A, g), A)[1])(Art(130, 592, 206, 634), g) for g in (0, 1, 2, 3)], 11, 500, "state", "low")

    def ane(ph):
        A = Art(90, 560, 240, 620)
        anemone(A, 112, 594, 8.5, "coral", ph)
        anemone(A, 217, 601, 8.0, "coral", ph + 0.5)
        return A
    t.arts("anemone", [ane(k / 8) for k in range(8)], 11, 130, zone="low")

    # the waterline itself
    F = 12

    def surf_y(x, k):                                                     # everything on the surface goes to the RIGHT: played backwards, the current has turned
        u = x / 53.333 - k / F
        return W * 1.2 + 1.9 * np.sin(TAU * u + 0.55 * np.sin(TAU * u)) + 0.8 * np.sin(TAU * (x / 26.667 - k / F) + 1)

    def meniscus(X_, Y_, k):
        q = Y_ - surf_y(X_, k)
        u = (X_ / 53.333 - k / F) % 1.0                                      # where in the wave
        c = np.empty(X_.shape + (3,), np.float32)
        d = E.R["deep"]
        c[:] = d[4]
        c = np.where((q >= -1.5)[..., None], 1.0, c)
        c = np.where((q >= 1.0)[..., None], d[8], c)
        c = np.where((q >= 3.4)[..., None], d[7], c)
        c = np.where((q >= 6.0)[..., None], d[6], c)
        c = np.where(((q < -1.5) & (q > -3.6))[..., None], d[3], c)
        cap_ = (q < -1.2) & (q > -1.2 - 5.0 * np.clip(1 - np.abs(u - 0.68) / 0.13, 0, 1))                          # a little white horse on every wave
        c = np.where(cap_[..., None], 1.0, c)
        dash = (q > 6.0) & (q < 7.6) & (np.abs(u - 0.30) < 0.12) | (q > 3.4) & (q < 5.2) & (np.abs(u - 0.86) < 0.07)   # and light that goes along under it
        c = np.where(dash[..., None], 1.0, c)
        return c, ((q > -3.6) & (q < 8.4) | cap_).astype(np.float32)
    t.animate("current", E.mwin(0, W - 7, 320, W + 9), meniscus, F, 13, 85, free=~solid)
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
    ph = np.clip(np.log((z + 2.4) / 2.4) / np.log(48 / 2.4) + 0.10 * bend, 0, 0.999)                          # 0 the horizon, 1 the board
    tex = S.ripple(XX, YY * 1.0, 4.6, 3, 5) * np.clip(z / 14, 0.25, 1)
    lev = np.clip(0.15 + 0.85 * tex, 0, 1)

    def sea(p, v, f, crest=None, big=0.0):
        """Band p at time f of the loop: four swells walking in. crest: where a wave of a set has got to."""
        q = (3.6 * p - f) % 1
        c = K.grad([(8, 104, 168), (24, 156, 196), (140, 226, 224)], 0.10 + 0.8 * v)
        c = K.lerp(c, (6, 74, 140), 0.75 * max(0, 1 - abs(q - 0.86) / 0.18))
        c = K.lerp(c, (120, 226, 214), 0.75 * max(0, 1 - abs(q - 0.16) / 0.16))
        c = K.lerp(c, (255, 255, 255), max(0, 1 - abs(q - 0.05) / 0.12) * (0.35 + 0.40 * v))
        if crest is not None:
            w, d = 0.05 + 0.06 * big, p - crest                                # a dark back and face, and white on top: the sea stands up
            c = K.lerp(c, (4, 52, 112), (0.55 + 0.4 * big) * max(0, 1 - abs(d - w * 1.9) / (w * 1.8)))
            c = K.lerp(c, (10, 88, 150), (0.35 + 0.3 * big) * max(0, 1 - abs(d + w * 2.2) / (w * 2.0)))
            c = K.lerp(c, (255, 255, 255), (0.75 + 0.25 * big) * min(1, 1.5 * max(0, 1 - abs(d) / w)))
        return c
    SEA = (t.water("sea", sl, ~solid[sl] & (lines(YY) >= HZ), ph, lev, sea, 12, 2, frames=10, ms=130), 12, 2)
    t.seafn = sea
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
    f8 = [[1.0 if k < n else 0.0 for k in range(8)] for n in (8, 7, 6, 5, 4, 3, 2, 1, 0)]
    i = t.lamprun("air", 8, [(255, 110, 90), (255, 190, 80)] + [(150, 240, 250)] * 6, off=[(8, 44, 92)] * 8, pattern=f8, ms=900)
    t.lab[air > 0] = i + air[air > 0] - 1
    kelp_light(t, solid)
    glow(t, solid)
    t.zone = "top"
    top_life(t, solid, P)
    blimp_life(t, P, solid)
    GLAMP = t.lamprun("gulllamp", 3, [(255, 70, 60), (255, 220, 80), (110, 240, 130)], off=[(84, 20, 34), (96, 66, 20), (20, 70, 44)], ms=420, pattern=[[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 1, 0]])
    wind(t, solid, P)
    t.zone = None
    # ---------------------------------------------------------------- Ocho, over all of it
    d1, d2 = dots()
    t.display(*LAY["displays"][0], d1, 1600)
    t.display(*LAY["displays"][1], d2, 1600)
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

    def frames(key, up, n=5, slim=1.0):
        global SLIM
        SLIM = slim
        (x, l), L, a0, *_ = FINS[key]
        look = FINS[key][-1]
        out_ = []
        for k in range(n):
            A = Art(max(0, x - 62), l - 54, min(320, x + 62), l + 54)
            z = max(0.80, min(1.0, L / 44))                                 # a short one is a smaller fin, not a stump
            finart(A, look, x, l, a0 + (up - a0) * k / (n - 1), z, True, L / z, PH[key], come=ARMS[key][0], under=ARMS[key][3], r0=ARMS[key][2] / z, net=key in ("left", "right", "left4", "right4"))
            ys, xs = np.nonzero(A.ix)
            a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out_.append((int(A.x0 + c), int(A.y0 + a), A.ix[a:b, c:d].astype(np.uint8)))
        SLIM = 1.0
        return out_
    t.frames = {}
    for key, (piv, L, rest, up, alt, look) in FINS.items():
        for w_, q in (("", up), ("a", alt)):
            if q is not None:
                t.frames[key, q] = fr = frames(key, q)
                for k, (x, l, px) in enumerate(fr):
                    t.sprites["fin-%s-%s" % (key, w_ + str(k) if k else "0")] = dict(x=x, y=l, px=px)
    for key, (piv, L, rest, up, alt, look) in FINS.items():                   # ...and the TABLE's own, "tfin-": what a VGA has room for (fit.py)
        global SLIM
        for w_, q in (("", up), ("a", alt)):
            for k in range(3) if q is not None else ():
                (x, l), z = piv, 0.7
                A = Art(max(0, x - 62), l - 54, min(320, x + 62), l + 54)
                SLIM = 0.8
                finart(A, look, x, l, rest + (q - rest) * k / 2, z, True, L / z, PH[key], come=ARMS[key][0], under=ARMS[key][3], r0=ARMS[key][2] / z, net=key in ("left", "right", "left4", "right4"), hand=rest)
                SLIM = 1.0
                A.sprite(t, "tfin-%s-%s" % (key, w_ + str(k) if k else "0"))
    t.flippers = [dict(dict(key=key, piv=piv, len=L, rest=rest, up=alt if up is None else up, r0=6, r1=6), **(dict(alt=alt) if alt is not None and up is not None else {})) for key, (piv, L, rest, up, alt, look) in FINS.items()]
    # ---------------------------------------------------------------- the cast
    for key, pts in TIPS.items():
        A = Art(0, pts[0][1] - 60, 320, pts[0][1] + 60)
        tail = rail(ARMS[key][0])[::-1]
        far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(tail, axis=0).T))])
        tail = [(float(q[0]), float(q[1]) / E.ASPECT) for q in [tail[int(np.abs(far - m).argmin())] for m in (16, 12, 8, 4)]]
        arm(A, tail + pts, ARMS[key][2], 1.5, PH[key] * WAVE - 16, ARMS[key][3], power=1.4, root=5.0, shade=False, net=key in ("left4", "right4"))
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
    for g, nm in ((-1, "l"), (1, "r")):
        A = Art(PEEK[0], PEEK[1], PEEK[0] + PEEK[2], PEEK[1] + PEEK[3])
        peek(A, g)
        A.sprite(t, "peek-" + nm)
    A = Art(0, 400, 120, 540)
    peer(A)
    A.sprite(t, "peer", ~((np.arange(120)[None] >= 83) & (np.arange(400, 540)[:, None] >= 424)))
    def one(name, fn, x0=0, y0=0, x1=320, y1=640, keep=None):
        A = Art(x0, y0, x1, y1)
        fn(A)
        A.sprite(t, name, keep)
    for q in ("idle", "wind", "throw", "hit"):
        one("pel-" + q, lambda A: pelican(A, q), -10, 90, 130, 220)
    for k in range(6):
        one("pel-puff%d" % k, lambda A: pelican(A, "wind", k / 5), -10, 90, 130, 220)
    one("pel-flinch", lambda A: pelican(A, "wind", 0.62, True), -10, 90, 130, 220)
    for k in range(3):
        one("pouch%d" % k, lambda A: pelican(A, "wind", k / 2), -10, 90, 130, 220)
    one("pelfin", lambda A: finart(A, "blue", 31, 198.5, 9, 0.80, False, L=43), 0, 170, 110, 230)                      # what he is standing on, and will not say
    for q in ("idle", "nod", "hit", "one", "cheer", "tug"):
        n = 1 if q == "one" else 2
        one("boy-" + q, lambda A: boy(A, q, n), 180, 80, 300, 220)
        if q in ("idle", "nod", "hit", "cheer"):
            one("boy-%s-one" % q, lambda A: boy(A, q, 1), 180, 80, 300, 220)
    for n in range(3):
        for k in range(3):
            one("gull%d-%d" % (n, k), lambda A: gull(A, n, k), 60, 80, 260, 200)
    for n in range(3):
        for k in range(3):
            one("tern%d-%d" % (n, k), lambda A: tern(A, n, k), 60, 70, 140, 130)
        one("tern%d-hit" % n, lambda A: tern(A, n, 1, hit=True), 60, 70, 140, 130)
        one("tern%d-sit" % n, lambda A: tern(A, n, 1, True), 60, 70, 140, 130)
    for k in range(3):
        one("thief-%d" % k, lambda A: tern(A, None, k, False, True), 60, 70, 140, 130)
        one("bottle%d" % k, lambda A: bottle(A, k), 130, W - 24, 190, W + 20)
    for k in range(4):
        one("splat%d" % k, lambda A: splat(A, k), 130, 200, 190, 256)
    one("snack-pel", lambda A: (A.at(0, 0), fish(A, 92, 163 * 1.2, 1.5, -1, "silver", 0.8, 28)), 60, 140, 120, 190)          # what a friend has got, so one sees who is fed
    one("snack-boy", lambda A: (A.at(0, 0), fish(A, 231, 176 * 1.2, 1.4, -1, "silver", 0.8, 80)), 205, 150, 260, 200)
    for q in ("open", "bare", "pearl", "shut"):
        one("clam-" + q, lambda A: clam(A, q), -10, 500, 130, 610)
    for q in ("in", "out", "bare", "hit"):
        one("moray-" + q, lambda A: moray(A, q), 230, 500, 320, 590)
    one("wreckfin", lambda A: finart(A, "duck", 265, 590, 252, 0.80, False, L=42), 220, 530, 320, 620)
    for f, c in ((-1, "l"), (1, "r")):
        for k in (0, 1):
            one("diver-%s%d" % (c, k), lambda A: diver(A, k, f), 90, 330, 230, 430)
            one("diver-%s%d-one" % (c, k), lambda A: diver(A, k, f, 1), 90, 330, 230, 430)
            one("frog-%s%d" % (c, k), lambda A: diver(A, k, f, sc=0.56), 90, 330, 230, 430)                       # ...and as the table has him: what it can draw
            one("frog-%s%d-one" % (c, k), lambda A: diver(A, k, f, 1, sc=0.56), 90, 330, 230, 430)
    one("diver-hit", lambda A: diver(A, 0, -1, 2, True), 90, 330, 230, 430)
    one("diver-hit-one", lambda A: diver(A, 0, -1, 1, True), 90, 330, 230, 430)
    for f, c in ((-1, "l"), (1, "r")):                                       # ...and struck, either way about, no bigger than he is: his arms go out
        for nf, w in ((2, ""), (1, "-one")):
            one("frog-hit-%s%s" % (c, w), lambda A: diver(A, 0, f, nf, True, sc=0.56), 90, 330, 230, 430)
            one("swim-hit-%s%s" % (c, w), lambda A: diver(A, 0, f, nf, True, sc=0.445), 90, 330, 230, 430)
            for k in (0, 1):                                                 # WHAT THE XT HAS THE TIME FOR (FLIPPER-SPEC 120.18): some 180 addresses, and not 300
                one("swim-%s%d%s" % (c, k, w), lambda A: diver(A, k, f, nf, sc=0.445), 90, 330, 230, 430)
    for k in range(3):
        for n in range(3):
            one("bird%d-%d" % (n, k), lambda A: tern(A, n, k, span=0.72), 60, 70, 140, 130)
            one("bird%d-hit" % n, lambda A: tern(A, n, 1, hit=True, span=0.72), 60, 70, 140, 130)
        one("bandit-%d" % k, lambda A: tern(A, None, k, False, True, span=0.72), 60, 70, 140, 130)
    for k in range(3):
        one("curl%d" % k, lambda A: curl(A, k), 120, W - 30, 200, W + 14)
    q = t.sprites["curl1"]
    t.sprites["curl-l"] = dict(x=320 - q["x"] - q["px"].shape[1], y=q["y"], px=q["px"][:, ::-1].copy())
    for q in ("open", "in"):
        one("car-" + q, lambda A: hatch(A, q), 140, 60, 200, 120)
    for k in (0, 1):
        one("divedown%d" % k, lambda A: diver(A, k, -1, 2, False, (268, 388), -42, 1.05), 170, 320, 320, 450)
    for q, big in (("small", False), ("big", True)):
        one("swell-" + q, lambda A: swell(A, big), 60, W - 70, 260, W + 8)
        sp = t.sprites["swell-" + q]
        t.sprites["swell-%s-l" % q] = dict(x=320 - sp["x"] - sp["px"].shape[1], y=sp["y"], px=sp["px"][:, ::-1].copy())
    for k in range(3):
        one("splash%d" % k, lambda A: splash(A, k), 90, W - 60, 230, W + 20)
        one("spray%d" % k, lambda A: splash(A, k, (0.74, 0.70, 0.60)[k]), 90, W - 60, 230, W + 20)       # ...and as the table has it: 48 across at the most, and 27 lines
    one("pop", popped, 100, W - 50, 220, W + 50)
    one("flat", flatball, 100, W - 50, 220, W + 50)
    one("ink", inkpuff, 80, W - 60, 240, W + 60)
    one("ease", lambda A: arm(A, [_P["right2"], (243, 214), (226, 213), (208, 207), (194, 197), (187, 184), (188, 171), (195, 163), (203, 164), (205, 172), (200, 177)], 6.6, 2.2, PH["right2"] * WAVE, 1, power=1.0), 170, 130, 300, 240)
    for k in (0, 1):
        A = Art(-60, 120, 380, W + 12)
        bigwave(A, k)
        A.sprite(t, "wave%d" % k)
        A = Art(230, 60, 320, 180)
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
            A = Art(0, 0, 120, 70)
            school(A, f, k)
            A.sprite(t, "school%s%d" % (c, k))
            A = Art(0, 0, 120, 70)
            school(A, f, k, 0.8)
            A.sprite(t, "fry%s%d" % (c, k))
        A = Art(0, 0, 60, 24)
        ring(A, k)
        A.sprite(t, "ring%d" % k)
    for k, r in enumerate((2.4, 3.8, 5.4)):
        A = Art(0, 0, 20, 20)
        bubble(A, r)
        A.sprite(t, "bub%d" % k)
    t.cast = ["face-calm"] + REST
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
