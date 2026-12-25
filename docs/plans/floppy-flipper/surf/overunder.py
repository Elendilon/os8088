#!/usr/bin/env python3
"""HANG EIGHT, take A: OVER AND UNDER (a PLANNING picture, no asset pipeline). FLOPPY-FLIPPER-SURF.md, section 13.1.

    OPENBLAS_NUM_THREADS=1 python3 overunder.py [outdir]

A diver's photograph with half the lens in the water: above the waterline (W) a beach climbs away from the sea, below it
the sea is cut open and Ocho lies at the bottom of it. HOW IT IS PAINTED: every still thing by class Art, straight into
palette indices, one ramp a material (outtheback.py's way). What moves:
  beach, beach2  heights x (shade, dark, sand, light): front() says how far up the sea is, tide() what colour that makes a height
  skin, arms     places along an arm x (dark, flesh, light, freckle); `arms` are the two on the sand, which can hide
  under, under2  the light that comes down through the water; `line` the cut edge of it
Places are (world x, world line); inside a figure they are TRUE units from its own origin.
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
TAU, sin, cos, A_ = math.tau, math.sin, math.cos, E.ASPECT
W = 309                                                                       # the waterline
NAME = "overunder"

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(24, 14, 40)]),
          ("wall", [(62, 72, 106), (126, 144, 176), (198, 214, 230), (255, 255, 255)]),
          ("sand", [(134, 90, 66), (188, 140, 96), (226, 184, 124), (246, 212, 152), (255, 236, 190)]),
          ("shade", [(148, 108, 112), (184, 144, 128)]),
          ("sea", [(4, 12, 42), (5, 30, 76), (6, 58, 116), (10, 92, 152), (22, 132, 182), (62, 176, 200), (128, 216, 212), (204, 248, 232)]),
          ("skin", [(126, 58, 56), (204, 118, 84), (246, 176, 130), (255, 220, 184)]),
          ("red", [(114, 14, 46), (204, 34, 50), (248, 88, 76), (255, 152, 128)]),
          ("rust", [(94, 24, 40), (180, 56, 34), (238, 118, 54), (255, 190, 122)]),
          ("yellow", [(198, 106, 10), (255, 188, 20), (255, 238, 120)]),
          ("green", [(12, 80, 64), (40, 158, 84), (160, 224, 96)]),
          ("blue", [(20, 40, 128), (34, 100, 212), (118, 188, 255)]),
          ("rock", [(54, 36, 50), (104, 74, 70), (158, 116, 88), (208, 166, 122)]),
          ("pink", [(216, 60, 122), (255, 152, 180)])]
TOP = [("sky", [(64, 152, 232), (120, 194, 250), (184, 226, 254)]),
       ("teal", [(0, 92, 108), (0, 148, 146), (96, 210, 190)]),
       ("plank", [(104, 84, 88), (160, 138, 130), (210, 190, 172)]),
       ("palm", [(18, 66, 48), (60, 128, 50), (142, 190, 70)]),
       ("glass", [(16, 40, 72), (40, 84, 126), (240, 206, 150), (250, 246, 226)])]
LOW = [("abyss", [(1, 4, 18), (3, 12, 38), (8, 26, 62)]),
       ("coral", [(110, 18, 82), (188, 44, 110), (246, 112, 146)]),
       ("orange", [(156, 56, 20), (232, 112, 34), (255, 182, 92)]),
       ("viol", [(50, 28, 104), (100, 62, 172), (166, 126, 226)]),
       ("eel", [(26, 58, 40), (76, 122, 40), (176, 190, 58)]),
       ("pearl", [(226, 214, 238)])]
MIX = {"white": [("wall", 1), ("wall", 2), ("wall", 3)],
       "sea2": [("sea", 5), ("wall", 2), ("sea", 7), ("wall", 3), ("wall", 3)],
       "sun": [("sand", 1), ("sand", 2), ("sand", 3), ("sand", 4)],
       "wetrock": [("ink", 0), ("rock", 0), ("wall", 0), ("rock", 1), ("rock", 2), ("rock", 3), ("sand", 3)],
       "reef": [("sea", 0), ("rock", 0), ("sea", 2), ("wall", 0), ("sea", 3), ("wall", 1), ("sea", 6)],
       "reeflow": [("abyss", 0), ("abyss", 1), ("abyss", 2), ("viol", 0), ("wall", 0), ("viol", 1), ("wall", 1), ("sea", 6)],
       "sealow": [("abyss", 0), ("abyss", 1), ("abyss", 2), ("sea", 1), ("sea", 2), ("sea", 3), ("sea", 4)],
       "paint": [("wall", 1), ("wall", 2), ("sand", 4), ("wall", 3)],
       "cream": [("sand", 1), ("sand", 3), ("sand", 4), ("wall", 3)],
       "wood": [("rock", 0), ("rock", 1), ("rock", 2), ("rock", 3), ("sand", 3)],
       "burnt": [("red", 1), ("red", 2), ("red", 3), ("skin", 3)],
       "sunburn": [("skin", 1), ("red", 2), ("red", 3), ("skin", 3)],
       "navy": [("ink", 0), ("sea", 1), ("blue", 0), ("blue", 1)],
       "black2": [("ink", 0), ("wall", 0), ("wall", 1)],
       "gold": [("yellow", 0), ("yellow", 1), ("yellow", 2), ("sand", 4)],
       "straw": [("sand", 0), ("yellow", 0), ("sand", 2), ("yellow", 2), ("sand", 4)],
       "orang": [("rust", 1), ("rust", 2), ("rust", 3), ("sand", 4)],
       "org": [("rust", 0), ("rust", 1), ("rust", 2), ("rust", 3)],
       "far": [("sea", 3), ("sea", 4), ("sea", 5), ("sea", 6)],
       "silver": [("sea", 3), ("wall", 1), ("wall", 2), ("sea", 7), ("wall", 3)],
       "bluesand": [("sea", 3), ("sea", 4), ("sea", 5), ("sea", 6), ("sea", 7)],
       "lowsand": [("abyss", 2), ("sea", 2), ("sea", 3), ("sea", 4), ("sea", 5), ("sea", 6)],
       "shell": [("viol", 0), ("viol", 1), ("viol", 2), ("pearl", 0), ("wall", 3)],
       "nacre": [("coral", 0), ("coral", 1), ("coral", 2), ("pink", 1), ("pearl", 0), ("wall", 3)],
       "tele": [("rock", 0), ("orange", 0), ("rock", 2), ("orange", 1), ("orange", 2)]}
RUNR = {}                                                                     # ramps made of the runs' colours


def ramp(name):
    if name in RUNR:
        return RUNR[name]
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


def tr(pts):
    """(x, line) places -> true units."""
    return [(a, b * A_) for a, b in pts]


# ==================================================================================== the pixel painter ==
half = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2).mean((1, 3))                             # noqa: E731


class Art:
    """A sheet of palette indices over the world rectangle (x0, y0)-(x1, y1); 0 is clear."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.w, self.h = x0, y0, x1 - x0, y1 - y0
        self.ix = np.zeros((self.h, self.w), np.int16)
        self.names, self.touch, self.sh = {}, np.zeros((self.h, self.w), bool), np.zeros((self.h, self.w), bool)
        self.X, self.Y = np.meshgrid(np.arange(x0, x1) + 0.5, (np.arange(y0, y1) + 0.5) * A_)               # true units
        self.at(0, 0)

    def at(self, x, line, sc=1.0, rot=0.0, flip=False):
        self.o = (x, line * A_, sc, math.radians(rot), -1 if flip else 1)
        return self

    def sub(self, x, y, rot=0.0, sc=1.0, flip=False):
        """The origin moved to a place in the figure, and turned. Returns the old one."""
        old = self.o
        ox, oy, s0, a, fl = old
        self.o = (ox + s0 * (fl * x * cos(a) - y * sin(a)), oy + s0 * (fl * x * sin(a) + y * cos(a)), s0 * sc, a + fl * math.radians(rot), -fl if flip else fl)
        return old

    def grid(self, b, pad):
        ox, oy, sc, a, fl = self.o
        c, s = cos(a), sin(a)
        P = [(ox + sc * (fl * x * c - y * s), oy + sc * (fl * x * s + y * c)) for x in (b[0], b[2]) for y in (b[1], b[3])]
        pad += 1.5
        i0 = max(0, int(math.floor(min(p[0] for p in P) - pad)) - self.x0)
        i1 = min(self.w, int(math.ceil(max(p[0] for p in P) + pad)) - self.x0)
        j0 = max(0, int(math.floor((min(p[1] for p in P) - pad) / A_)) - self.y0)
        j1 = min(self.h, int(math.ceil((max(p[1] for p in P) + pad) / A_)) - self.y0)
        if i1 <= i0 or j1 <= j0:
            return None
        X, Y = np.meshgrid((np.arange(2 * i0, 2 * i1) + 0.5) / 2 + self.x0, ((np.arange(2 * j0, 2 * j1) + 0.5) / 2 + self.y0) * A_)
        X, Y = (X - ox) / sc, (Y - oy) / sc
        return (slice(j0, j1), slice(i0, i1)), (X * c + Y * s) * fl, -X * s + Y * c

    def put(self, sh, rp, v=0.5, out=0.0, line="ink", lit=0.0, fall=6.0, dith=0.0, name=None, clip=None, under=False, mask=None):
        """Fill `sh` with ramp `rp` at tone v (0..1, or fn(X, Y) in the figure's own units). lit: how much the edge
        turned to the light is lighter and the far one darker, over `fall` units. out: a dark outline, units. dith: 0
        hard bands, 1 dithered. name: remember this shape; clip: paint only inside remembered ones ("a+b")."""
        g = self.grid(sh.box, out * self.o[2])
        if g is None:
            return self
        sl, X, Y = g
        d = sh.f(X, Y).astype(np.float32) * self.o[2]
        t = np.broadcast_to(np.asarray(v(X, Y) if callable(v) else v, np.float32), d.shape)
        if lit:
            gy, gx = np.gradient(d, 0.6, 0.5)
            n = np.hypot(gx, gy) + 1e-6
            t = t + lit * (gx * C.LIGHT[0] + gy * C.LIGHT[1]) / n * np.clip(1 + d / fall, 0, 1)
        r = ramp(rp)
        m = half(E.aa(d)) > 0.5
        old = self.ix[sl]
        b = S.bayer(m.shape, (slice(sl[0].start + self.y0, None), slice(sl[1].start + self.x0, None))) - 0.5
        q = np.clip(np.floor(half(t) * (len(r) - 1) + 0.5 + b * dith), 0, len(r) - 1).astype(int)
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
        old[m & ok] = r[q][m & ok]
        self.touch[sl] |= m & ok
        if name:
            k = np.zeros(self.ix.shape, bool)
            k[sl] = m & ok
            self.names[name] = k
        return self

    def dot(self, x, y, rp, k):
        """One pixel, at figure units."""
        ox, oy, sc, a, fl = self.o
        px, py = ox + sc * (fl * x * cos(a) - y * sin(a)), (oy + sc * (fl * x * sin(a) + y * cos(a))) / A_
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

    def pix(self, m, rp, v=0.5, dith=0.0, touch=True):
        """Whole-sheet painting at world resolution: m, v of the sheet's shape, on its own X, Y."""
        r = ramp(rp)
        if not m.any():
            return self
        v = np.broadcast_to(np.asarray(v, np.float32), m.shape)
        b = S.bayer(m.shape, (slice(self.y0, None), slice(self.x0, None))) - 0.5
        q = np.clip(np.floor(v * (len(r) - 1) + 0.5 + b * dith), 0, len(r) - 1).astype(int)
        self.ix[m] = r[q][m]
        if touch:
            self.touch |= m
        return self

    def cast(self, sh, h=8.0, way=(0.85, 0.42)):
        """The shadow a thing h units tall throws on the sand, down to the right: marked, and painted by the beach."""
        g = self.grid(sh.box, h + 2)
        if g is None:
            return self
        sl, X, Y = g
        m = np.zeros((sl[0].stop - sl[0].start, sl[1].stop - sl[1].start), bool)
        for q in np.arange(0, h + 0.1, 1.5):
            m |= half(E.aa(sh.f(X - way[0] * q, Y - way[1] * q) * self.o[2])) > 0.5
        self.sh[sl] |= m
        return self

    def sprite(self, t, name, keep=None):
        px = self.ix.copy()
        if keep is not None:
            px[~keep] = 0
        ys, xs = np.nonzero(px)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        t.sprites[name] = dict(x=int(self.x0 + x0), y=int(self.y0 + y0), px=px[y0:y1, x0:x1].astype(np.uint8))


def facets(X, Y, cell, seed=0, sx=1.0, sy=1.0):
    """Broken rock: (a tone of its own for each lump, 0..1; how near its edge, 0 at the edge; which side of it, -1 lit .. 1)."""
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


# ============================================================================================= the tide ==
EDGE = np.array([181, 194, 207, 219, 231, 243, 255, 267, 279, 291, 304, 322], float)      # the bands' limits, common lines
EDGE2 = np.array([100, 118, 134, 149, 165, 181, 194, 207, 219], float)                    # and in the top zone; three are both's
NV = 4                                                                        # shade, dark, sand, light
MS, NF = 80, 81                                                               # the loop is 6.5 s: small, small, big
TIDES = dict(morning=(262, (26, 38, 92)), high=(246, (40, 58, 128)), gold=(266, (24, 34, 84)), moon=(270, (22, 28, 56)))


def shore(X, Y):
    """The beach's height, as the line the sea would have to come up to."""
    y = Y / A_
    return y + 6 * (X - 160) / 160 - 5 * np.sin(X / 31 + 0.6) - 2.8 * np.sin(X / 12.5 + 2) - 8 * (S.noise(X, Y, 44, 5) - 0.5) - 3 * (S.noise(X, Y, 14, 6) - 0.5)


def bump(t):
    """How far a wave has run, 0..1; t in waves since it broke."""
    if t < 0 or t > 2.7:
        return 0.0
    return sin(math.pi / 2 * t / 0.95) if t < 0.95 else 0.5 + 0.5 * cos(math.pi * (t - 0.95) / 1.75)


def front(scene, f, n=NF):
    """Where the water's edge is at frame f, and whether it is coming up."""
    L, amps = TIDES[scene]

    def at(u):
        return L - max(a * bump((u - i) % 3 + q) for i, a in enumerate(amps) for q in (0, 3))
    u = 3.0 * (f % n) / n
    return at(u), at(u + 0.03) < at(u) - 0.05


def swells(scene, f, n=NF):
    """The crests on their way in over the shallows, as (line, how high 0..1)."""
    L, amps = TIDES[scene]
    u, out = 3.0 * (f % n) / n, []
    for i, a in enumerate(amps):
        t = (u - i) % 3 - 3                                                    # < 0: not yet broken
        if t > -1.0:
            out.append((L + (326 - L) * -t, min(1.0, 0.35 + a / 90) * (1 + 0.7 * t)))
    return out


DRY = [(176, 134, 126), (230, 188, 128), (246, 212, 152), (255, 232, 184)]
WET = [(104, 76, 84), (152, 110, 86), (180, 138, 106), (212, 180, 150)]


def tide_colour(c, j, e, up, since, L, sw, wide=11.0):
    """The colour of ground at height c (a line), texture j 0..3: e is the water's edge, sw the swells."""
    if c < e:                                                                 # bare
        return DRY[j] if since is None else K.lerp(WET[j], DRY[j], min(0.62, 0.02 + 0.30 * since))
    dd, sd = c - e, c - L
    w = K.lerp(WET[j], (128, 224, 208), min(0.92, 0.36 + dd / 30))
    if sd > -14:
        w = K.lerp(w, (30, 178, 196), min(0.95, (sd + 14) / 34))
    if sd > 16:
        w = K.lerp(w, (8, 118, 176), min(0.8, (sd - 16) / 50))
    w = K.lerp(w, (0, 70, 120), (0.36, 0.11, 0, 0)[j])
    w = K.lerp(w, (226, 255, 240), (0, 0, 0.08, 0.55)[j])
    white = 0.0
    for p, h in sw:                                                           # a crest: a dark face, a bright lip, lace behind it
        q = c - p
        if -13 < q < -2:
            w = K.lerp(w, (4, 96, 150), 0.55 * h)
        white = max(white, h * (0.3 + 0.75 * h) * max(0, 1 - abs(q - 1) / 5.0) * (0.75, 0.9, 1, 1)[j], h * max(0, 1 - abs(q - 12) / 15) * (0, 0, 0.12, 0.8)[j])
    if up:
        white = max(white, (0.80, 0.86, 1, 1)[j] if dd < wide else math.exp(-(dd - wide) / 20) * (0.12, 0.2, 0.55, 1.0)[j])
    else:
        white = max(white, 0.9 * max(0, 1 - dd / 5.5))
        s = max(0.0, cos(TAU * (c / 34 - since_u(dd)))) ** 4
        white = max(white, s * (0, 0.06, 0.25, 0.85)[j] * math.exp(-max(0, sd) / 30))
    return K.lerp(w, (255, 255, 255) if j else (196, 218, 236), min(1, white))


def since_u(dd):
    return dd / 60


def tide_frames(scene, edges, n=NF, reach=None):
    """The program of one strip of heights. reach(f) -> (edge, coming) replaces the tide's own (an event)."""
    L = TIDES[scene][0]
    fr = [(reach or (lambda f: front(scene, f, n)))(f) for f in range(n)]
    last, out = [None] * (len(edges) - 1), []
    for lap in range(2):                                                      # twice round, so that the loop closes
        for f, (e, up) in enumerate(fr):
            row, sw = [], swells(scene, f, n) if not reach else getattr(reach, "sw", lambda f: [])(f)
            for k in range(len(edges) - 1):
                a, b = edges[k], edges[k + 1]
                if e < (a + b) / 2:
                    last[k] = lap * n + f
                since = None if last[k] is None else (lap * n + f - last[k]) * 3.0 / NF
                for j in range(NV):
                    cs = [tide_colour(a + (b - a) * q, j, e, up, 0 if a <= e <= b and since is None and not up else since, L, sw, max(11.0, 1.15 * (b - a))) for q in (0.12, 0.37, 0.62, 0.87)]
                    row.append(tuple(sum(c[i] for c in cs) / 4 for i in range(3)))
            if lap:
                out.append([mood(scene, c) for c in row])
    return out


# --------------------------------------------------------------------------------------- the light, by moods --
NIGHT = [(0, 2, 14), (3, 8, 34), (8, 24, 66), (16, 50, 104), (32, 86, 146), (70, 136, 190), (150, 200, 232), (226, 244, 255)]


def mood(scene, c):
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    if scene == "high":                                                       # noon: harder, and the greens go blue
        r, g, b = lum + (r - lum) * 1.12, lum + (g - lum) * 1.10, lum + (b - lum) * 1.14
        r, g, b = r * 0.98, g * 1.0, b * 1.05 + 4
    elif scene == "gold":
        k = 1 - lum / 255
        w = min(1, max(0, (b - r - 10) / 70))                                 # what is blue goes to violet and rose
        o = (r * 1.03 + 8 + 14 * k, g * 0.80 - 2, b * 0.60 + 12 + 26 * k)
        q = K.grad([(16, 10, 48), (34, 26, 94), (58, 58, 144), (102, 92, 174), (174, 130, 184), (238, 170, 172), (255, 226, 190)], lum / 255)
        r, g, b = K.lerp(o, q, 0.85 * w)
    elif scene == "moon":
        q = K.grad(NIGHT, (lum / 255) ** 1.12 * 0.90)
        r, g, b = K.lerp((r * 0.46, g * 0.52, b * 0.74), q, 0.66)
    return tuple(min(255.0, max(0.0, v)) for v in (r, g, b))


# ============================================================================================ Ocho's skin ==
FLESH = {  # dark, flesh, light, gleam
    "calm": [(110, 28, 38), (196, 66, 36), (242, 124, 58), (255, 192, 126)],
    "blush": [(146, 14, 70), (236, 50, 96), (255, 126, 146), (255, 216, 208)],
    "white": [(112, 116, 164), (192, 200, 226), (244, 248, 253), (255, 255, 255)],
    "dark": [(44, 10, 34), (90, 22, 38), (138, 42, 40), (196, 84, 60)],
    "cream": [(176, 88, 44), (248, 186, 104), (255, 230, 170), (255, 250, 226)],
    "sand": [(188, 138, 94), (228, 186, 126), (244, 210, 150), (255, 232, 184)],
    "gold": [(156, 40, 30), (244, 96, 28), (255, 160, 52), (255, 226, 130)],
    "night": [(40, 16, 70), (104, 46, 112), (176, 90, 142), (232, 172, 206)]}


def skin(state):
    """fn(p, tone, freckle): p = 0..1 the place in the wave now passing."""
    def fn(p, v, spot):
        g = lambda m, q=v: K.grad(FLESH[m], q)                                                        # noqa: E731
        w = 0.5 + 0.5 * cos(TAU * p)
        if state == "calm":
            c = K.lerp(g("calm"), g("cream"), 0.24 * max(0, w * 1.6 - 0.6))
            return K.lerp(c, (124, 24, 42), 0.62) if spot else c
        if state == "blush":
            c = K.lerp(K.lerp(g("calm"), g("blush"), min(1, 1.5 * w)), (255, 236, 220), max(0, w * 4 - 3.2))
            return K.lerp(c, (255, 226, 160), 0.6) if spot else c
        if state == "white":
            c = K.lerp(g("white"), g("night"), 0.16 * (1 - w))
            return K.lerp(c, (120, 130, 184), 0.55) if spot else c
        if state == "hunt":
            q = p % 1
            c = g("cream") if q < 0.34 else g("dark") if q > 0.5 else g("calm")
            return K.lerp(c, (255, 120, 20), 0.75) if spot else c
        if state == "flash":
            c = K.lerp(g("gold"), g("cream"), 0.5 * max(0, w * 1.6 - 0.6))
            return K.lerp(c, (150, 30, 30), 0.6) if spot else c
        if state == "rings":
            c = K.lerp(g("calm"), g("gold"), 0.35 + 0.5 * w)
            return K.lerp((20, 60, 200), (110, 240, 255), min(1, 1.5 * w)) if spot else c
        if state == "night":
            c = K.lerp(g("night"), (110, 130, 240), 0.22 * w)
            return (90, 236, 232) if spot and w > 0.4 else (60, 70, 160) if spot else c
        c = K.lerp(g("sand"), (255, 244, 206), 0.10 * w)                       # he is not here
        return K.lerp(c, (196, 146, 100), 0.6) if spot else c
    return fn


NP, NH, NS = 6, 4, 5                                                           # places: arms, head, the arms on the sand
TONES, HTONES = (0.06, 0.40, 0.76), (0.0, 0.22, 0.44, 0.66, 0.92)


def skin_frames(state, n, tones, frames=18):
    fn = skin(state)
    return [[tuple(fn(((k + 0.5) / n - f / frames) % 1, v, sp)) for k in range(n) for v, sp in [(q, 0) for q in tones] + [(0.5, 1)]] for f in range(frames)]


WAVE = 96.0                                                                   # true units from crest to crest along an arm
LX, LY, LZ = -0.50, -0.62, 0.60


def dense(pts, step=3.0):
    """A smooth line through (x, line) points: true units, evenly dense."""
    P = [np.array(p, float) for p in tr(pts)]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        n = max(2, int(np.hypot(*(c - b)) / step))
        for k in range(n):
            u = k / n
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out.append(P[-2])
    return np.array(out)


def along(X, Y, P):
    """Nearest point of the line P: distance, arc length there, side (+1 right of the way), way (ux, uy), total length."""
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


SKIN = {}                                                                     # name -> (first index, places)


def arm(A, pts, r0, r1, skin_="skin", s0=0.0, under=1, power=0.85, root=0, line="ink", hole=0, shade=True, trim="skin"):
    """One arm in whole pixels: rounded, freckled, wet, suckers along the side `under` (+1 is right of the way out).
    root: start it this far along; hole: it comes up out of the dark over this many units."""
    base, n = SKIN[skin_]
    P = dense(pts)
    pad = int(max(r0, r1) + 14)
    q = [(int(p[0]), int(p[1] / A_)) for p in P]
    i0, i1 = max(A.x0, min(a for a, _ in q) - pad) - A.x0, min(A.x0 + A.w, max(a for a, _ in q) + pad) - A.x0
    j0, j1 = max(A.y0, min(b for _, b in q) - pad) - A.y0, min(A.y0 + A.h, max(b for _, b in q) + pad) - A.y0
    if i1 <= i0 or j1 <= j0:
        return P
    sl = (slice(j0, j1), slice(i0, i1))
    X, Y, ix = A.X[sl], A.Y[sl], A.ix[sl]
    d, s, side, ux, uy, L = along(X, Y, P)
    r = r0 + (r1 - r0) * np.clip(s / L, 0, 1) ** power
    if root:
        d = np.where(s < root, 99, d)
    b = S.bayer(X.shape, (slice(j0 + A.y0, None), slice(i0 + A.x0, None))) - 0.5

    def ink(m, rp, v):
        z = ramp(rp)
        ix[m] = z[np.clip(np.floor(np.broadcast_to(v, m.shape) * (len(z) - 1) + 0.5), 0, len(z) - 1).astype(int)][m]
        A.touch[sl] |= m
    if shade:                                                                 # he throws a shade on whatever of his is beneath
        d2, s2, *_ = along(X - 3, Y - 4, P)
        q2 = (d2 < r0 + (r1 - r0) * np.clip(s2 / L, 0, 1) ** power) & (s2 > root)
        for bb, nn in SKIN.values():
            on = q2 & (ix >= bb) & (ix < bb + nn * 4) & ((ix - bb) % 4 > 0) & ((ix - bb) % 4 < 3) & (nn != NH)
            ix[on] -= 1
    u = np.clip(d / r, 0, 1)
    nx, ny = -uy * side * u, ux * side * u
    l_ = nx * LX + ny * LY + np.sqrt(np.clip(1 - u * u, 0, 1)) * LZ
    body = d < r
    tone = np.clip(0.13 + 1.08 * l_, 0, 1)
    k = np.clip(np.floor(tone * 3 + b * 0.45), 0, 2).astype(int)
    q = side * d * under
    pit = np.maximum(9.0, r * 2.1)
    for row, off in ((-0.44, 0.0), (0.04, 0.5), (-0.10, 0.23)):               # freckles: rings, two rows, by turns
        c = (np.floor(s / pit - off) + 0.5 + off) * pit
        h = S.hash2(np.floor(s / pit - off), 3 + 7 * off, 4)
        rr = np.hypot(s - c, q - row * r)
        big = np.clip(r * 0.36, 1.4, 4.4) * (0.30 + 0.85 * h) * (0.55 if off == 0.23 else 1)
        k = np.where(body & (rr < big) & ((rr > big - 1.6) | (big < 2.1)) & (h > 0.18) & (r > 3), 3, k)
    ph = np.floor((s + s0) / WAVE * n + b * 0.9).astype(int) % n
    ink(d < r + 1.25, line, 0.0)
    strip = body & (q > r * 0.40)                                             # the pale underside, and the suckers on it
    if trim == "sand":
        ink(strip, "sand", np.where(tone > 0.42, 0.75, 0.42))
    else:
        ink(strip, "org", np.where(tone > 0.42, 1.0, 0.62))
    sp0 = np.arange(0, L + 1, 0.5)
    rr_ = r0 + (r1 - r0) * np.clip(sp0 / L, 0, 1) ** power
    cnt = np.concatenate([[0], np.cumsum(0.5 / np.maximum(4.0, rr_ * 0.86))])[:-1]
    f = np.interp(s, sp0, cnt)
    sp = np.maximum(4.0, r * 0.86)
    c = s + (np.floor(f) + 0.5 - f) * sp
    rad = np.clip(sp * 0.44, 1.5, 4.2)
    rr = np.hypot(s - c, q - r * 0.74)
    ink((rr < rad + 0.9) & (d < r + 1.8) & (q > 0), "sand" if trim == "sand" else "rust", 0.25 if trim == "sand" else 0.10)
    ink((rr < rad) & (d < r + 1.1) & (q > 0), "sand", 1.0)
    if trim != "sand":
        ink((rr < rad) & (rr > rad - 1.1) & (d < r + 1.1) & (q > 0) & (l_ < 0.5) & (r > 6), "pink", 1.0)
        ink((np.hypot(s - c - 0.3, q - r * 0.74 - 0.3) < rad * 0.45) & (r > 5.0), "red", 0.95)
    else:
        ink((np.hypot(s - c - 0.3, q - r * 0.74 - 0.3) < rad * 0.45) & (r > 5.0), "sand", 0.3)
    m = body & ~strip
    ix[m] = (base + ph * 4 + k)[m]
    A.touch[sl] |= m
    g = body & (l_ > 0.92) & (S.noise(s, s * 0 + L, 9, 2) > 0.42) & (q < r * 0.36) & (r > 2.5)
    ink(g, "sand", 1.0)
    if hole:
        ink(body & (s < root + hole) & ((X.astype(int) + (Y / A_).astype(int)) % 2 == 0), "ink", 0)
        ink((d < r + 1.25) & (s + 4 * b < root + hole * 0.4), "ink", 0)
    return P


# ================================================================================================= the fins ==
FL = 44


def fin(A, look, L=FL, curl="skinA", up=1, foot=None):
    """A SWIM FIN lying along +x from its foot pocket at the origin: ribs, thick rails, a blade that spreads to a scalloped
    tip. curl: the ramp of the arm's last turn round it (None: nobody has it). up: which side of it is up on the glass."""
    w = L / 44.0
    X = lambda v: v * w                                                       # noqa: E731
    if look == "paddle":
        A.put(blob((X(17), -3), (X(24), -8), (X(36), -10), (X(46), -7), (X(48), 0), (X(46), 7), (X(36), 10), (X(24), 8), (X(17), 3)), "wood", 0.72, 1.3, lit=0.3, fall=5, name="bl")
        A.put(box(X(30), -12, X(35), 12) | box(X(38), -12, X(40), 12), "red", 0.6, clip="bl")
        A.put(strand([(X(18), 0), (X(46), 0)], 1.6, 0.5), "wood", 0.95, clip="bl")
        A.put(cap([(-8, 0), (X(22), 0)], 3.2), "wood", 0.62, 1.2, lit=0.5, fall=3)
        A.put(cap([(-8, 0), (X(22), 0)], 0.6), "wood", 0.95)
    else:
        body, v0, rib, pocket, pv = dict(yellow=("yellow", 0.55, ("yellow", 0), "yellow", 0.0), blue=("blue", 0.5, ("blue", 0), "blue", 0.0), green=("green", 0.5, ("green", 0), "green", 0.0),
                                         orange=("rust", 0.72, ("rust", 1), "rust", 0.1), red=("white", 1.0, ("red", 1), "red", 0.34), duck=("white", 1.0, ("blue", 2), "blue", 0.5),
                                         frog=("black2", 0.5, ("ink", 0), "ink", 0.0))[look]
        sh = blob((X(6), -6.2), (X(16), -6.6), (X(28), -11.2), (X(41), -15.2), (X(46.4), -13), (X(44), -8.0), (X(47.6), -4.2), (X(44.6), 0), (X(47.6), 4.2), (X(44), 8.0), (X(46.4), 13),
                  (X(41), 15.2), (X(28), 11.2), (X(16), 6.6), (X(6), 6.2))
        A.put(sh, body, lambda x, y: v0 - 0.20 * y * up / 11 - 0.10 * (x > X(33)), 1.3, lit=0.0, name="bl")
        if look == "red":
            for a in (18, 31):
                A.put(poly([(X(a), -16), (X(a + 7), -16), (X(a + 7), 16), (X(a), 16)]), "red", lambda x, y: 0.42 - 0.3 * (y * up > 5), clip="bl")
        if look == "blue":
            A.put(poly([(X(33), -16), (X(37), -16), (X(37), 16), (X(33), 16)]), "wall", 1.0, clip="bl")
        if look == "duck":                                                     # a duck on it, the right way up
            A.put(poly([(X(19), -16), (X(22), -16), (X(22), 16), (X(19), 16)]) | poly([(X(41), -16), (X(44), -16), (X(44), 16), (X(41), 16)]), "blue", 0.6, clip="bl")
            o = A.sub(X(33), 0.6 * up, 0, 1.18)
            y = lambda v: v * up                                               # noqa: E731
            A.put(blob((-7, y(-3.4)), (-3, y(0)), (1, y(-1)), (5.6, y(1.4)), (3, y(5.4)), (-3, y(5.4)), (-6.6, y(2))) | ell(2.4, y(-3.6), 3.4, 3.3), "yellow", 0.55, 1.0, line="rust")
            A.put(poly([(5, y(-4.4)), (9.4, y(-3)), (5, y(-1.8))]), "rust", 0.7)
            A.dot(3, y(-4.4), "ink", 0)
            A.put(cap([(-3, y(2.6)), (0.6, y(2.2))], 0.6), "yellow", 0.0)
            A.o = o
        else:
            for y0, y1 in ((-3.0, -8.6), (3.0, 8.6), (0, 0)):                 # ribs: a dark line and a light one beside it
                a = [(X(17), y0), (X(30), (y0 + y1) / 2), (X(40.5), y1)]
                A.put(strand([(p, q - 0.9 * up) for p, q in a], 0.55, 0.5), body, 1.0 if look != "frog" else 0.8, clip="bl")
                A.put(strand(a, 0.6, 0.7), rib[0], rib[1] / max(1, len(ramp(rib[0])) - 1), clip="bl")
        A.put(strand([(X(8), -6), (X(19), -7.4), (X(31), -11.8), (X(42.6), -14.4)], 1.5, 1.1) if up > 0 else strand([(X(8), 6), (X(19), 7.4), (X(31), 11.8), (X(42.6), 14.4)], 1.5, 1.1),
              body, 1.0, clip="bl")
        A.put(strand([(X(8), 6), (X(19), 7.4), (X(31), 11.8), (X(42.6), 14.4)], 1.6, 1.4) if up > 0 else strand([(X(8), -6), (X(19), -7.4), (X(31), -11.8), (X(42.6), -14.4)], 1.6, 1.4),
              rib[0], rib[1] / max(1, len(ramp(rib[0])) - 1), clip="bl")
        # the foot pocket: a shoe of thicker rubber, open at the heel
        x0 = 4.0 if curl and curl != "skin" else -6.4
        A.put(blob((x0, -3.6), (x0 + 2.4, -6.8), (9, -7.4), (16.6, -6.0), (19.0, 0), (16.6, 6.0), (9, 7.4), (x0 + 2.4, 6.8), (x0, 3.6)), pocket, pv + 0.18, 1.2, lit=0.34, fall=4, name="pk")
        A.put(strand([(13.4, -5), (15.4, 0), (13.4, 5)], 0.6, 0.6), body, 0.9, clip="pk")
        if foot:                                                               # the heel shows over the strap
            A.put(ell(-6.4, 0, 4.6, 4.6), foot, 0.62, 0.9, lit=0.4, fall=4)
        elif not curl:
            A.put(ell(-1.6, 0, 4.8, 4.2), "ink", 0, 0.8)
    if curl == "skin":
        return
    if curl:                                                                   # the arm itself goes on round it, thinner all the way, and its tip sticks out
        ox, oy, sc, an, fl = A.o
        sand_ = curl.startswith("arm")
        kw = dict(skin_="arms", line="sand", trim="sand") if sand_ else dict(skin_="skin")

        def coil(pts, r0, r1, root, s0):
            P = [(ox + sc * (fl * a * cos(an) - b * up * sin(an)), (oy + sc * (fl * a * sin(an) + b * up * cos(an))) / A_) for a, b in pts]
            arm(A, P, r0 * sc, r1 * sc, s0=s0, under=up * fl, power=1.0, root=root, shade=False, **kw)
        coil([(14.6, 6.0), (15.4, 11.0), (19.0, 15.0), (23.8, 15.2), (25.6, 11.6), (22.6, 9.8), (20.8, 11.6)], 2.2, 0.9, 0, 40)
        coil([(11.0, 9.0), (12.8, 4.6), (15.0, -1.6), (16.8, -7.4)], 3.1, 2.3, 0, 24)
        coil([(-9, 0), (-3.0, 0.4), (2.4, -0.8), (6.4, -4.6), (8.4, -9.2)], 6.4, 3.6, 3, 0)


# =============================================================================================== Ocho's head ==
HX, HY = 160, 598
HEAD = [(0, -40), (24, -38), (45, -26), (55, -7), (52, 11), (62, 36), (-62, 36), (-52, 11), (-55, -7), (-45, -26), (-24, -38)]   # from between his eyes, lines
EX, EY, REX, REY = 26.5, -6.5, 19.5, 17.5


def head(A, c=(HX, HY), z=1.0, tilt=0.0, skin_="head", chin=36):
    """The big soft head: two bulges for eyes, freckles. On the plate it has 5 tones of its own; a sprite has the arms' 3."""
    base, n = SKIN[skin_]
    X0, Y0 = (A.X - c[0]) / z, (A.Y - c[1] * A_) / z
    X, Y = X0 * cos(tilt) + Y0 * sin(tilt), -X0 * sin(tilt) + Y0 * cos(tilt)
    H = [(a, min(b, chin)) for a, b in HEAD]
    dome = E.sd_poly(X, Y, curve(tr(H), 5))
    brow = [E.sd_ell(X, Y, (sg * EX, EY * A_ - 3), REX + 5.0, REY + 5.5) for sg in (-1, 1)]
    k = np.clip(5 - np.abs(np.minimum(*brow) - dome), 0, 9)
    d = np.minimum(dome, np.minimum(*brow)) - k * k / 20
    f = np.clip(-dome / 36, 0, 1)
    hz = 36 * np.sqrt(f * (2 - f))
    for b in brow:
        q = np.clip(-b / 13, 0, 1)
        hz = np.maximum(hz, 14 + 24 * np.sqrt(q * (2 - q)) * (b < 0)) * 0.6 + (hz + 10 * q) * 0.4
    for _ in range(2):
        hz = (hz + np.roll(hz, 1, 0) + np.roll(hz, -1, 0) + np.roll(hz, 1, 1) + np.roll(hz, -1, 1)) / 5
    gy, gx = np.gradient(hz, A_ / z, 1.0 / z)
    l_ = (-gx * LX - gy * LY + 0.85) / np.sqrt(gx * gx + gy * gy + 1.0)
    tone = np.clip(0.06 + 0.88 * l_ - 0.010 * np.clip(Y - 6, 0, 60), 0, 1)
    b = S.bayer(X.shape, (slice(A.y0, None), slice(A.x0, None))) - 0.5
    nt = 5 if n == NH else 3
    kk = np.clip(np.floor(tone * nt + b * 0.7), 0, nt - 1).astype(int)
    for x, y, r in ((1, -30, 4.8), (-13, -33, 3.2), (15, -31, 3.6), (0, -17, 3.2), (-7, -37, 1.8), (9, -37, 1.9), (-40, -23, 2.8), (42, -21, 3.0), (-29, -32, 2.2), (30, -32, 2.4),
                    (-50, 3, 2.4), (51, 3, 2.4), (-38, 20, 3.4), (40, 20, 3.0), (0, -5, 2.0), (-49, 15, 1.9), (49, 13, 1.8), (-24, 26, 2.2), (28, 27, 2.4)):
        rr = np.hypot(X - x, Y - y * A_)
        kk = np.where((rr < r) & ((rr > r - 1.7) | (r < 2)), nt, kk)
    ph = np.floor(np.hypot(X * 0.95, Y + 40 * A_) / WAVE * n + b * 0.9).astype(int) % n
    A.pix(d < 1.4 / z, "ink", 0)
    m = d < 0
    A.ix[m] = (base + ph * (nt + 1) + kk)[m]
    A.touch |= m
    A.pix((np.abs(np.hypot(X / 1.25, Y + 2) - 36.0) < 1.0 / z) & (X < -9) & (X > -31) & (Y < -8) & (S.noise(X, Y, 5, 1) > 0.25) & m, "sand", 1.0)
    for sg in (-1, 1):
        A.pix(E.sd_ell(X, Y, (sg * EX, EY * A_), REX, REY) < 1.3 / z, "ink", 0)


LIDS = dict(rust=("org", 0.40, 0.70), pink=("red", 0.68, 1.0), white=("wall", 0.62, 1.0), dark=("org", 0.0, 0.34))


def face(A, c=(HX, HY), z=1.0, gaze=(0, 0), lid=0.30, slant=0.10, lids="rust", mouth="wry", small=1.0, low=0.0, tilt=0.0, eyes=(1, 1), lid2=None):
    """His eyes and mouth. gaze: true units; lid: how far down, 0..1 (lid2: the right one); slant > 0 is cross, < 0 sorry; low: the lower lid."""
    X0, Y0 = (A.X - c[0]) / z, (A.Y - c[1] * A_) / z
    X, Y = X0 * cos(tilt) + Y0 * sin(tilt), -X0 * sin(tilt) + Y0 * cos(tilt)
    px = 1.0 / z
    rp, v0, v1 = LIDS[lids]
    for sg, op, L in zip((-1, 1), eyes, (lid, lid if lid2 is None else lid2)):
        x, y = X - sg * EX, Y - EY * A_
        inn = E.sd_ell(X, Y, (sg * EX, EY * A_), REX, REY)
        q, inn = inn, inn < 0
        gx, gy = gaze
        L = L if op else 1.0
        ly = -REY + 2 * REY * L - slant * x * sg - 0.010 * x * x * (L < 0.9) + 1.0
        l2 = REY - 2 * REY * low + 0.012 * x * x
        A.pix(inn, "wall", 1.0)
        A.pix(inn & ((y < ly + 5) | ((q > -2.4) & (x + y > 0))), "wall", 0.66)
        iq, th = np.hypot(x - gx, y - gy), np.arctan2(y - gy, x - gx)
        A.pix(inn & (iq < 11.8 * small), "ink", 0)
        ir = inn & (iq < 11.8 * small - 1.2 * px)
        A.pix(ir, "yellow", 0.5)
        A.pix(ir & (y - gy > 3.5), "yellow", 1.0)
        A.pix(ir & ((y - gy < -2.5) | ((iq > 7.6 * small) & (np.sin(th * 14) > 0.3))), "yellow", 0.0)
        A.pix(inn & (np.hypot(np.maximum(np.abs(x - gx) - 4.4 * small, 0), y - gy) < 3.4 * small), "ink", 0)            # an octopus's pupil: a bar
        A.pix(inn & (np.hypot(x - gx + 4.6, y - gy + 5.2) < 2.8), "wall", 1.0)
        A.pix(inn & (np.hypot(x - gx - 5.0, y - gy - 4.4) < 1.3), "sand", 1.0)
        A.pix(inn & (y < ly + 1.7 * px), "ink", 0)
        A.pix(inn & (y < ly), rp, np.where(x + 0.7 * y < -9, v1, v0))
        A.pix(inn & (y < ly) & (np.abs(y - ly + 4.5 + 0.004 * x * x) < 0.7 * px) & (L > 0.25), rp, max(0, v0 - 0.35))   # a fold in it: heavy
        A.pix(inn & (y > l2 - 1.6 * px), "ink", 0)
        A.pix(inn & (y > l2), rp, v0)
    my = 18.0 * A_
    if mouth == "wry":
        m = (np.abs(Y - (my + 2.0 - 0.10 * X - 0.016 * (X - 1) ** 2)) < 1.1) & (np.abs(X - 1) < 12)
        m |= np.hypot(X - 13.5, Y - (my - 2.6)) < 1.6
    elif mouth == "smile":
        m = (np.abs(Y - (my - 0.030 * X * X + 2.5)) < 1.2) & (np.abs(X) < 14)
        m |= (np.abs(np.abs(X) - 14) < 1.6) & (np.abs(Y - my + 3.5) < 1.6)
    elif mouth == "grin":
        a = np.maximum(-(Y - my + 4 + 0.012 * X * X), np.hypot(X / 1.6, Y - my + 4) - 11)
        A.pix(a < 1.2, "ink", 0)
        A.pix(a < 0, "red", 0.0)
        A.pix((a < 0) & (Y > my + 1.5) & (np.hypot(X - 2, Y - my - 8) < 7.6), "pink", 0.0)
        A.pix((a < 0) & (Y < my - 1.2), "wall", 1.0)
        return
    elif mouth == "o":
        a = E.sd_ell(X, Y, (0, my), 6.5, 6.4)
        A.pix(a < 1.3, "ink", 0)
        A.pix(a < -1, "red", 0.0)
        return
    elif mouth == "tongue":                                                    # concentrating
        m = (np.abs(Y - (my - 0.012 * X * X + 1.0)) < 1.1) & (np.abs(X) < 12)
        A.pix(E.sd_ell(X, Y, (9, my + 2.4), 4.2, 5.0) < 1.1, "ink", 0)
        A.pix(E.sd_ell(X, Y, (9, my + 2.4), 4.2, 5.0) < 0, "red", 0.75)
        A.pix(m, "ink", 0)
        return
    else:
        m = (np.abs(Y - my + np.sin(X * 1.1)) < 1.2) & (np.abs(X) < 10)
    A.pix(m, "ink", 0)


# ===================================================================================== under the water ==
def wallx(y, side):
    if side < 0:
        a = np.interp(y, [306, 318, 345, 372, 396, 416, 440, 480, 530, 566, 590, 612, 640], [26, 30, 27, 32, 27, 22, 22, 20, 18, 25, 46, 74, 100])
        return a + 5 * (S.noise(y * 1.2, y * 0, 13, 3) - 0.5) + 3 * (S.noise(y * 1.2, y * 0, 5, 7) - 0.5)
    a = np.interp(y, [306, 318, 345, 366, 390, 412, 440, 480, 530, 566, 590, 612, 640], [294, 290, 293, 287, 292, 299, 299, 300, 302, 295, 274, 246, 220])
    return a - 5 * (S.noise(y * 1.2, y * 0, 13, 13) - 0.5) - 3 * (S.noise(y * 1.2, y * 0, 5, 17) - 0.5)


def deep(P):
    """The water itself, still: pale where the sand slopes up behind it to the beach, then blue, then ink."""
    X, Y = P.X, P.Y
    y = Y / A_
    n = S.fnoise(X, Y, 50, 3) - 0.5
    slope = E.smooth(372, 312, y + 10 * np.sin(X / 47 + 1) + 16 * n)           # the sea bed, far off, coming up into the light
    v = np.interp(y, [W, 330, 380, 424], [0.76, 0.66, 0.52, 0.42]) + 0.06 * n + 0.10 * slope + 0.10 * slope * (S.ripple(X, Y * 2.4, 8, 14, 10) - 0.4)
    P.pix((y >= W - 2) & (y < 424), "sea", v, 0.85, False)
    P.pix(y >= 424, "sealow", np.interp(y, [424, 500, 590, 640], [0.94, 0.80, 0.50, 0.16]) + 0.06 * n, 0.9, False)
    for k, (yy, amp, v0) in enumerate(((372, 20, 0.0), (398, 16, -0.055))):    # far reefs, a shade darker each
        top = yy + amp * (S.fnoise(X + 90 * k, X * 0, 46, 60 + k) - 0.5) * 2 - 26 * E.smooth(70, 170, np.abs(X - 160)) + 5 * (S.noise(X, X * 0, 7, 70 + k) - 0.5)
        m = (y > top) & (y < 424)
        P.pix(m, "sea", v - 0.085 + v0 - 0.12 * np.clip((y - top) / 60, 0, 1) + 0.05 * (y - top < 2.5), 0.7, False)
        m = (y > top) & (y >= 424)
        P.pix(m, "sealow", np.interp(y, [424, 500, 590, 640], [0.80, 0.70, 0.46, 0.14]) + 0.4 * v0, 0.7, False)


def reef(P):
    ys = np.arange(W - 1, 642, 2.0)
    for side in (-1, 1):
        xs = wallx(ys, side)
        ed = -6 if side < 0 else 326
        sh = poly([(ed, ys[0] * A_)] + [(float(a), b * A_) for a, b in zip(xs, ys)] + [(ed, 641 * A_)])

        def tone(X, Y, hi=0.0):
            v, e, s = facets(X + 6 * np.sin(Y / 19), Y, 17, 21, 1.0, 0.8)
            v2, e2, s2 = facets(X, Y, 6, 5)
            return 0.56 + 0.24 * (v - 0.5) - 0.28 * s - 0.10 * s2 - 0.36 * (e < 0.10) + hi
        P.put(sh, "reef", tone, 1.4, lit=0.34, fall=5, dith=0.5)
        P.put(sh, "reeflow", lambda X, Y: tone(X, Y, 0.12 - 0.34 * np.clip((Y / A_ - 540) / 100, 0, 1)), 0, lit=0.30, fall=5, dith=0.5, mask=lambda X, Y: Y / A_ >= 424)


def hole(P, x, line, r, rp="viol", low=True):
    """Where an arm comes out of the reef: a crust of coral round the dark."""
    P.at(x, line)
    cr = blob(*[(cos(a) * (r + 3.6 + 2.2 * float(S.hash2(k, x))), sin(a) * (r + 3 + 2.0 * float(S.hash2(k, line)))) for k, a in enumerate(np.arange(9) * TAU / 9)])
    P.put(cr, rp, 0.55, 1.2, lit=0.55, fall=4)
    P.put(ell(0, 0, r, r * 0.95), "ink", 0)
    P.put(ell(0, 0, r, r * 0.95) - ell(1.2, 1.6, r, r * 0.95), rp, 0.2)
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
    P.at(x, line)

    def tone(X, Y):
        d1, d2 = S.cells(X + 40, Y * 1.2 + 90, 5.0, seed)
        return v + 0.16 * np.cos(d1 * 9) - 0.25 * (Y + r * 0.5) / r
    P.put(ell(0, 0, r, r * 0.8) & box(-r, -r, r, r * 0.35), rp, tone, 1.1, lit=0.35, fall=r * 0.7)
    P.at(0, 0)


def sponge(P, x, line, rp, n=4, h=26, seed=1):
    for k in range(n):
        a = (k - (n - 1) / 2)
        q = h * (0.65 + 0.45 * float(S.hash2(k, seed)))
        P.at(x, line)
        P.put(taper((a * 4, 2), (a * 7.4, -q), 3.2, 4.4), rp, 0.55, 1.1, lit=0.35, fall=4)
        P.put(ell(a * 7.4, -q - 1.6, 3.4, 1.8), rp, 0.0)
    P.at(0, 0)


def weed(P, x, line, h, n=4, seed=1, rp="green"):
    """A tuft of ribbon weed, leaning with the swell."""
    P.at(x, line)
    for k in range(n):
        q = float(S.hash2(k, seed))
        dx, hh = (k - (n - 1) / 2) * 4.4, h * (0.6 + 0.5 * q)
        P.put(strand([(dx, 0), (dx + 3 + 4 * q, -hh * 0.35), (dx - 1 + 3 * q, -hh * 0.7), (dx + 5 + 4 * q, -hh)], 2.0, 0.6), rp, 0.25 + 0.5 * (k % 2), 0.8, lit=0.3, fall=2.5)
    P.at(0, 0)


def den(P):
    """The foot of it: two banks of sand the light still finds, and between them the hole he lives in, with what he has collected."""
    P.at(0, 0)
    pit = blob(*tr([(40, 646), (52, 606), (82, 578), (122, 562), (160, 558), (198, 562), (238, 578), (268, 606), (280, 646)]))
    P.put(pit, "abyss", lambda X, Y: 0.55 - 0.7 * np.clip((Y / A_ - 562) / 50, 0, 1) + 0.25 * (facets(X, Y, 15, 8)[1] < 0.12) * (Y / A_ < 606), 1.4, line="abyss", dith=0.6)
    for pts in (((-4, 578), (22, 576), (44, 582), (62, 592), (76, 606), (84, 622), (80, 646), (-4, 646)), ((324, 578), (298, 576), (276, 582), (258, 592), (244, 606), (236, 622), (240, 646), (324, 646))):
        P.put(blob(*tr(pts)), "lowsand", lambda X, Y: 0.86 - 0.55 * np.clip((Y / A_ - 580) / 56, 0, 1) + 0.10 * np.sin((Y * 1.3 + X * 0.5 + 6 * S.noise(X, Y, 19, 3)) * 0.6) + 0.35 * (S.fnoise(X, Y, 8, 4) - 0.5),
              1.4, lit=0.25, fall=6, dith=0.7)
    # the collection: a teapot, half a cassette ... no: a disk, and a picture of somebody surfing
    P.at(40, 588)
    P.put(ell(-12, -1, 6.5, 6) - ell(-12, -1, 3.4, 3), "blue", 0.5, 1.0, lit=0.4)
    P.put(taper((8, 2), (19, -8), 3.2, 1.8), "blue", 0.6, 1.0, lit=0.4, fall=3)
    P.put(ell(0, 0, 12.5, 10), "blue", 0.55, 1.1, lit=0.45, fall=7, name="pot")
    for a in range(5):
        P.put(ell(0.5 + 3.2 * cos(a * TAU / 5), 1 + 3.2 * sin(a * TAU / 5), 2.1), "red", 0.7, clip="pot")
    P.put(ell(0.5, 1, 1.7), "yellow", 1.0, clip="pot")
    P.put(ell(0, -8.6, 7, 2.6), "blue", 0.9, 1.0)
    P.put(ell(0, -12, 2), "yellow", 0.5, 0.9)
    P.at(281, 590, rot=13)
    P.put(box(-13, -13, 13, 13, 1), "black2", 0.5, 1.2, lit=0.3, fall=2, name="dk")
    P.put(box(-11, -11.4, 11, -4), "sand", 1.0, clip="dk")
    P.put(box(-11, -11.4, 11, -10), "red", 0.6, clip="dk")
    P.put(ell(0, 2.4, 4.4), "ink", 0, clip="dk")
    P.put(ell(0, 2.4, 3.2), "wood", 0.5, clip="dk")
    P.put(ell(0, 2.4, 1.6), "ink", 0, clip="dk")
    P.put(box(-1.2, 7.4, 1.2, 12), "ink", 0, clip="dk")
    P.at(0, 0)


def telly(P):
    """Display 2: a television somebody threw off a boat."""
    x0, y0 = 96, D2
    P.at(0, 0)
    P.put(cap(tr([(150, y0 - 4), (128, y0 - 21)]), 0.8) | cap(tr([(160, y0 - 4), (190, y0 - 19)]), 0.8), "wall", 0.7, 0.8)
    for x, l in ((128, y0 - 21), (190, y0 - 19)):
        P.put(ell(x, l * A_, 2.0), "wall", 1.0, 0.8)
    P.put(box(84, (y0 - 5) * A_, 254, (y0 + 54) * A_, 7), "tele", lambda X, Y: 0.62 + 0.18 * np.sin((Y + 3 * np.sin(X / 23) + 4 * S.noise(X / 6, Y, 5, 9)) / 1.9), 1.5, lit=0.35, fall=4, name="set")
    P.put(box(90, (y0 - 2) * A_, 230, (y0 + 50.6) * A_, 6), "ink", 0, clip="set")
    P.put(box(91.4, (y0 - 1.6) * A_, 228.6, (y0 + 49.6) * A_, 5) - box(94.6, (y0 - .6) * A_, 225.4, (y0 + 48.6) * A_, 2), "wall", 0.45, clip="set", lit=0.35, fall=1.5)
    for l in (y0 + 9, y0 + 24):
        P.at(242, l)
        P.put(ell(0, 0, 6.4), "wall", 0.4, 1.1, lit=0.5, fall=4)
        P.put(cap([(0, 0), (2.4, -4)] if l < y0 + 20 else [(0, 0), (-3.4, -3)], 0.9), "ink", 0)
    P.at(0, 0)
    P.put(box(234, (y0 + 34) * A_, 251, (y0 + 48) * A_), "ink", 0, clip="set", mask=lambda X, Y: (np.floor(Y) % 3 == 0))
    weed(P, 96, y0 - 4, 15, 6, 2)
    weed(P, 212, y0 - 4, 13, 4, 5)
    weed(P, 247, y0 - 4, 19, 4, 8)


D2 = 434


# ==================================================================================== the front, and the sand ==
def palm(P, x, line, h, lean, sc=1.0, seed=1):
    P.at(x, line, sc)
    tx, ty = lean, -h
    tr_ = strand([(0, 0), (lean * 0.15, -h * 0.4), (lean * 0.55, -h * 0.75), (tx, ty)], 4.4, 2.6)
    P.put(tr_, "wood", lambda X, Y: 0.62 + 0.2 * np.sin(Y * 1.1 + X * 0.2), 1.2, lit=0.4, fall=4)
    for k, a in enumerate((200, 160, 232, 128, 262, 20, -22, 52, -50, 84)):
        q = math.radians(a + 8 * float(S.hash2(k, seed)))
        r = 30 + 8 * float(S.hash2(k, seed, 3))
        ex, ey = tx + r * cos(q), ty + r * 0.62 * sin(q) + 7
        mx, my = tx + r * 0.55 * cos(q), ty + r * 0.5 * sin(q) - 5
        rib = curve([(tx, ty), (mx, my), (ex, ey)], 7, False)
        s = None
        for i, (px, py) in enumerate(rib):
            f = i / (len(rib) - 1)
            ln = 9.5 * sin(math.pi * min(1, 0.18 + 0.86 * f)) + 1.5
            for d in (-1, 1):
                g = taper((px, py), (px + ln * 0.55 * cos(q) + d * ln * 0.25 * sin(q), py + ln * 0.85), 1.2, 0.4)
                s = g if s is None else s | g
        P.put(s, "palm", 0.30 + 0.45 * (sin(q) < 0.2), 0.8, lit=0.35, fall=3)
        P.put(strand([(tx, ty), (mx, my), (ex, ey)], 0.8, 0.4), "palm", 1.0)
    for a, b in ((-3, 3), (3, 4), (0, 6)):
        P.put(ell(tx + a, ty + b, 3.2), "wood", 0.35, 0.8, lit=0.4)
    P.at(0, 0)


def hut(P, x, w, c, line=79, h=50):
    """A beach hut: striped boards, a white gable, a round window, a number."""
    P.at(x, line)
    P.put(poly([(0, 0), (0, -h), (w / 2, -h - 15), (w, -h), (w, 0)]), "wall", 1.0, 1.2, name="hut")
    for k in range(int(w // 6) + 1):
        if k % 2 == 0:
            P.put(box(k * 6, -h - 16, k * 6 + 5.6, 1), c[0], c[1], clip="hut")
    P.put(poly([(w * 0.7, 0), (w * 0.7, -h - 4), (w, -h), (w, 0)]), c[0], max(0, c[1] - 0.4), clip="hut", mask=lambda X, Y: (np.floor(X / 6) % 2 == 0))
    P.put(cap([(-2.4, -h + 1.4), (w / 2, -h - 16), (w + 2.4, -h + 1.4)], 1.7), "wall", 0.75, 1.1, lit=0.3, fall=2)
    P.put(box(w / 2 - 6, -34, w / 2 + 6, 0), c[0], c[1] * 0.6, 1.1, lit=0.3, fall=2)
    P.put(ell(w / 2, -h - 3, 3.4), "sky", 0.2, 1.0, lit=0.5)
    P.put(ell(w / 2 + 3.4, -16, 1.1), "yellow", 1.0)
    P.at(0, 0)


def shop(P):
    """The surf shop: display 1 is its sign. In the window, the board he wants."""
    P.at(0, 0)
    body = box(84, 8 * A_, 303, 81 * A_)
    P.put(body, "teal", lambda X, Y: 0.55 - 0.30 * ((Y % 7.2) > 5.8) + 0.10 * (S.noise(X, Y * 6, 30, 3) - 0.5), 1.4, name="shop")
    P.put(poly(tr([(78, 9), (94, -4), (294, -4), (309, 9)])), "plank", lambda X, Y: 0.5 + 0.4 * ((X % 9) < 4.5), 1.3)
    P.put(box(78, 8.4 * A_, 309, 11.6 * A_), "wall", 1.0, 1.1)
    P.put(box(84, 11.8 * A_, 303, 15 * A_), "teal", 0.05, clip="shop")
    # the sign: a wooden frame with the display in it, and its trade beneath
    P.put(box(89, 14.5 * A_, 231, 66 * A_, 3), "wood", lambda X, Y: 0.66 + 0.10 * np.sin(Y * 2.2 + 2 * S.noise(X / 7, Y, 6, 4)), 1.4, lit=0.35, fall=4, name="sign")
    P.put(box(94.5, 17 * A_, 225.5, 67 * A_, 1), "ink", 0)
    P.put(box(89, 67.4 * A_, 231, 80 * A_, 2), "wall", 1.0, 1.2, lit=0.0)
    P.text(160, 70, "FINS BOARDS REPAIRS", "blue", 0, E.F5, centre=True)
    # the window
    P.put(box(240, 24 * A_, 298, 78 * A_, 1), "wall", 0.9, 1.3, lit=0.2, fall=2)
    P.put(box(243.5, 27 * A_, 294.5, 75 * A_), "glass", lambda X, Y: 0.30 + 0.10 * (Y / A_ < 40), 0.8, name="win")
    P.put(box(243.5, 68 * A_, 294.5, 75 * A_), "glass", 0.72, clip="win")
    P.at(0, 0)
    n = 9                                                                      # its awning
    for k in range(n):
        x = 237 + 64 * k / n
        q = 64 / n
        P.put(poly(tr([(x + 2.5 * (0.5 - k / n), 17), (x + q + 2.5 * (0.5 - k / n), 17), (x + q, 30), (x, 30)])) | ell(x + q / 2, 30 * A_, q / 2, 3.4), "red" if k % 2 == 0 else "wall", 0.55 if k % 2 == 0 else 1.0, 1.0)
    P.put(box(238, 15.6 * A_, 300, 17.6 * A_), "red", 0.2, 0.9)


def shopboard(P, x=269, line=52, sc=0.68, rot=5):
    """THE surfboard."""
    P.at(x, line, sc, rot=rot)
    surfboard(P)
    P.at(0, 0)


def surfboard(P, half_=11.0, L=44):
    """Origin at its middle, nose up."""
    sh = blob((0, -L), (half_ * 0.62, -L * 0.72), (half_, -L * 0.15), (half_ * 0.94, L * 0.4), (half_ * 0.6, L * 0.88), (0, L), (-half_ * 0.6, L * 0.88), (-half_ * 0.94, L * 0.4), (-half_, -L * 0.15), (-half_ * 0.62, -L * 0.72))
    P.put(sh, "cream", 0.95, 1.4, name="bd")
    P.put(sh, "cream", lambda X, Y: 0.95 - 0.6 * (X > half_ * 0.62), clip="bd")
    P.put(box(-half_ * 0.66, -L, -half_ * 0.30, L) | box(half_ * 0.30, -L, half_ * 0.66, L), "sea", 0.72, clip="bd")
    P.put(box(-half_, L * 0.30, half_, L * 0.40) | box(-half_, L * 0.46, half_, L * 0.50), "red", 0.5, clip="bd")
    P.put(box(-0.7, -L, 0.7, L), "rock", 0.4, clip="bd")
    P.put(ell(0, -L * 0.42, half_ * 0.62), "red", 0.45, 0, clip="bd")
    P.put(ell(0, -L * 0.42, half_ * 0.36), "yellow", 0.6, 0, clip="bd")


def promenade(P):
    X, Y = P.X, P.Y
    y = Y / A_
    P.pix(y < 84, "sky", np.clip(y / 60, 0, 1), 0.9, False)
    P.at(0, 0)
    for x, l, r in ((8, 26, 9), (20, 22, 12), (34, 26, 9), (50, 14, 7), (60, 11, 9), (71, 14, 6)):                      # a cloud or two
        P.put(ell(x, l * A_, r * 1.3, r) & box(0, 0, 90, (26 if x < 40 else 15) * A_), "white", 1.0, 0)
    hut(P, 2, 24, ("red", 0.55), 80, 46)
    hut(P, 28, 24, ("yellow", 0.5), 80, 46)
    hut(P, 54, 24, ("blue", 0.5), 80, 46)
    palm(P, 312, 82, 62, -5, 1.0, 5)
    shop(P)
    palm(P, 62, 86, 72, 14, 0.95, 2)
    # the boardwalk, seen steeply, its rail and the steps
    P.put(box(-4, 81 * A_, 324, 91.5 * A_), "plank", lambda X, Y: 0.86 - 0.5 * ((X + 0.6 * (Y - 100)) % 11 < 1.1) + 0.2 * (S.hash2(np.floor((X + 0.6 * (Y - 100)) / 11), 3) - 0.5) - 0.5 * (Y / A_ < 82.4), 1.3)
    P.put(box(-4, 91.5 * A_, 324, 95 * A_), "plank", lambda X, Y: 0.25 + 0.1 * (X % 11 < 1.2), 1.0)
    for k in range(3):
        P.put(box(132 - 2 * k, (91 + 3 * k) * A_, 170 + 2 * k, (94 + 3 * k) * A_), "plank", 1.0 - 0.15 * k, 1.1)
        P.put(box(132 - 2 * k, (92.6 + 3 * k) * A_, 170 + 2 * k, (94 + 3 * k) * A_), "plank", 0.35)
    P.cast(box(-4, 90 * A_, 324, 95 * A_), 7)
    P.cast(box(128, 95 * A_, 174, 101 * A_), 5)


def log(P, pts, r0, r1, seed=1):
    """Driftwood: grey-gold, grained, cracked: a wall."""
    P.at(0, 0)
    pts = tr(pts)
    s = strand(pts, r0, r1, 5)
    P.cast(s, 8)
    P.put(s, "wood", lambda X, Y: 0.68 + 0.16 * np.sin((X * 0.25 + Y) * 1.3 + 5 * S.noise(X * 0.5, Y, 9, seed)) * (S.noise(X, Y, 8, seed + 2) > 0.35), 1.3, lit=0.45, fall=r0)
    for p, r in ((pts[0], r0), (pts[-1], r1)):
        P.put(ell(p[0], p[1], r * 0.62, r * 0.5), "wood", 0.95, 0.8)
        P.put(ell(p[0], p[1], r * 0.3, r * 0.22), "wood", 0.4)


def dunegrass(P, x, line, n, h, seed=1):
    P.at(x, line)
    for k in range(n):
        q = float(S.hash2(k, seed))
        a = (k / max(1, n - 1) - 0.5) * 2
        P.put(strand([(a * n * 0.6, 0), (a * n * 0.9 + 2 * (q - 0.5), -h * (0.5 + 0.2 * q)), (a * n * 1.6 + 4 * (q - 0.3), -h * (0.7 + 0.4 * q))], 1.0, 0.4, 4), "green", 0.35 + 0.6 * (k % 2), 0.6)
    P.at(0, 0)


def groyne(P):
    """The breakwater down the right-hand side: old posts and planks, green at the foot. A wall."""
    for k in range(9):
        y = 104 + 24 * k
        x = 308 + 2.0 * sin(k * 1.7)
        if k == 3:
            continue                                                           # the gap an arm uses
        P.at(x, y)
        b = box(-5.4, -12, 5.4, 19, 2.0)
        P.cast(b, 6, (-0.2, 0.9))
        P.put(b, "wood", lambda X, Y: 0.50 + 0.15 * np.sin(X * 2.0 + S.noise(X, Y, 7, k) * 3) - 0.25 * (Y > 8), 1.3, lit=0.35, fall=4, name="po")
        P.put(ell(0, -12, 5.4, 4.0), "wood", 0.86, 1.2)
        P.put(ell(0.4, -12, 2.6, 1.8) - ell(0.4, -12, 1.6, 1.0), "wood", 0.5)
        if y > 205:
            P.put(blob((-6, 6), (-2, 2), (2, 6), (6, 3), (6, 20), (-6, 20)), "green", 0.25, clip="po")
            P.put(ell(-2.6, 0, 1.6), "wall", 0.7, 0.6)
    P.at(0, 0)


def rocks(P):
    """The knuckles of reef that come up through the sand at the sides: his holes are in them."""
    def rock(x, line, a, b, seed):
        P.at(x, line)
        sh = blob(*[(a * cos(q) * (0.86 + 0.28 * float(S.hash2(k, seed))), b * sin(q) * (0.86 + 0.28 * float(S.hash2(k, seed + 3)))) for k, q in enumerate(np.arange(9) * TAU / 9)])
        P.cast(sh, 9)
        P.put(sh, "wetrock", lambda X, Y: 0.60 + 0.24 * (facets(X + x, Y + line, 11, seed)[0] - 0.5) - 0.24 * facets(X + x, Y + line, 11, seed)[2] - 0.34 * (facets(X + x, Y + line, 11, seed)[1] < 0.12) - 0.3 * np.clip(Y / b, -0.3, 1),
              1.4, lit=0.35, fall=6, dith=0.3)
        P.at(0, 0)
    for q in ((4, 296, 24, 20, 4), (2, 268, 19, 20, 5), (6, 240, 22, 19, 6), (3, 214, 20, 17, 7), (316, 298, 22, 17, 9), (319, 206, 15, 14, 3)):
        rock(*q)


# ============================================================================================ the people ==
def person_eye(A, x, y, r=2.6, gaze=(0, 0), lid=0.0, skin_="skin", v=0.66):
    A.put(ell(x, y, r, r * 1.1), "wall", 1.0, 0.8)
    A.put(ell(x + gaze[0] * r * 0.5, y + gaze[1] * r * 0.5, r * 0.46), "ink", 0)
    if lid:
        A.put(box(x - r - 1, y - r * 1.1 - 1, x + r + 1, y - r * 1.1 + 2.2 * r * lid) & ell(x, y, r + 0.6, r * 1.1 + 0.6), skin_, v)
        A.put(cap([(x - r, y - r * 1.1 + 2.2 * r * lid), (x + r, y - r * 1.1 + 2.2 * r * lid)], 0.5), "ink", 0)


def towel(A):
    q = [(-29, -52), (25, -54), (33, 36), (-35, 38)]
    A.cast(poly(q), 2.5)
    A.put(poly(q), "wall", 1.0, 1.2, name="tw")
    for k in range(5):
        a, b = k / 5 + 0.02, k / 5 + 0.12
        A.put(poly([(q[0][0] + 54 * a, -56), (q[0][0] + 54 * b, -56), (q[3][0] + 68 * b, 42), (q[3][0] + 68 * a, 42)]), "green", 0.5, clip="tw")
    A.put(strand([(-28, -30), (-10, -36), (4, -34)], 1.4, 0.4) | strand([(20, 6), (28, 0), (31, -4)], 1.4, 0.4), "wall", 0.66, clip="tw")
    for k in range(10):
        A.put(cap([(-33 + k * 7.2, 38), (-33.4 + k * 7.4, 42)], 0.9), "wall", 0.72, 0.6)


def floyd(A, pose="asleep"):
    """Floyd, face down, his feet toward us. asleep: both fins on; half: one on its way off; bare: gone; wakes: he has noticed."""
    towel(A)
    A.put(blob((-8, -30), (8, -31), (20, -22), (22, -6), (17, 8), (0, 13), (-17, 9), (-23, -4), (-21, -20)), "wall", 0.33, 0, clip="tw")     # what he lies in: his own shade
    wake = pose == "wakes"
    # arms: folded under his chin
    A.put(strand([(-18, -22), (-27, -34), (-15, -45), (-4, -46)], 5.6, 4.2), "burnt", 0.52, 1.2, lit=0.35, fall=5)
    A.put(strand([(17, -23), (27, -35), (17, -46), (5, -47)], 5.6, 4.2), "burnt", 0.35, 1.2, lit=0.3, fall=5)
    # his back, done on one side: a vest's worth of white in the middle
    A.put(blob((-10, -36), (10, -36), (20, -28), (22, -14), (19, 2), (0, 8), (-19, 2), (-22, -13), (-20, -28)), "burnt", lambda X, Y: 0.56 - 0.010 * X - 0.004 * Y, 1.3, lit=0.35, fall=9, dith=0.5, name="bk")
    A.put(strand([(-9, -37), (-10.5, -22), (-8, -10)], 2.3, 2.3) | strand([(9, -37), (10.5, -22), (8, -10)], 2.3, 2.3) | blob((-12, -14), (0, -9), (12, -14), (14, 8), (-14, 8)), "skin", 0.98, clip="bk")
    A.put(strand([(0, -28), (0.6, -18), (0, -6)], 0.7, 0.7), "red", 0.36, clip="bk")
    A.put(cap([(-15, -3), (-10, -1)], 0.6) | cap([(15, -3), (10, -1)], 0.6), "skin", 0.33, clip="bk")
    # legs
    for s in (-1, 1):
        A.put(strand([(9 * s, 8), (12.5 * s, 22), (13.5 * s, 38)], 8.6, 4.8), "burnt", 0.52 if s < 0 else 0.34, 1.2, lit=0.38, fall=6, name="lg")
        A.put(strand([(9 * s - 3, 22), (11 * s - 2.6, 27)], 1.0, 0.4) | strand([(9.5 * s - 2, 19), (13.5 * s - 1, 20)], 0.6, 0.6), "red", 0.36, clip="lg")
    A.put(blob((-19, 0), (0, 3), (19, 0), (22.5, 14), (18, 22), (5, 22), (0, 15), (-5, 22), (-18, 22), (-22.5, 14)), "red", 0.42, 1.3, lit=0.35, fall=6, name="tr")
    for x, y in ((-14, 7), (-4, 9), (7, 6), (15, 12), (-15, 17), (9, 17)):
        for q in range(5):
            A.put(ell(x + 2.5 * cos(q * TAU / 5 + x), y + 2.3 * sin(q * TAU / 5 + x), 1.5), "yellow", 0.8, clip="tr")
        A.dot(x, y, "red", 0)
    A.put(strand([(-19, 0), (0, 3.4), (19, 0)], 1.3, 1.3), "wall", 1.0, 0.7)
    # head
    A.sub(1, -43, 0)
    if wake:
        A.put(ell(-13.5, 0, 3, 4), "burnt", 0.5, 1.0) and A.put(ell(13.5, 0, 3, 4), "burnt", 0.3, 1.0)
        A.put(ell(0, -1, 13, 12.6), "burnt", 0.62, 1.3, lit=0.3, fall=8, name="hd")
        A.put(ell(0, -9, 9, 4.4), "skin", 1.0, clip="hd")
        for q in (-1, 1):
            A.put(blob((9 * q, -9), (14 * q, -6), (13.4 * q, 1), (10.6 * q, -2)), "rock", 0.7, 0.8)
            person_eye(A, 5 * q, -3, 4.0, (-0.6 if q < 0 else -0.7, 0.8))
            A.put(cap([(2.4 * q, -9.6), (8 * q, -10.6)], 0.9), "rock", 0.33)
        A.put(ell(0, 2, 3.1, 2.7), "red", 0.75, 0.8, lit=0.3)
        A.put(ell(0, 7.6, 3.4, 2.8), "red", 0.0, 0.7)
    else:                                                                      # his cheek on his arm, his mouth open
        A.put(ell(-1, -2, 13, 12), "burnt", 0.60, 1.3, lit=0.3, fall=8, name="hd")
        A.put(blob((-13, -8), (-6, -15), (6, -15), (12, -8), (10, -4), (0, -8), (-10, -3)), "rock", 0.72, clip="hd")
        A.put(ell(0, -11, 6.4, 3.4), "skin", 1.0, clip="hd")
        A.put(ell(10.4, -1, 2.6, 3.6), "burnt", 0.4, 0.9)
        A.put(blob((-13, 0), (-18, 1.6), (-17, 4.4), (-12, 4.6)), "red", 0.9, 1.0, lit=0.3)
        A.put(strand([(-9.6, -1.6), (-7, 0), (-4, -1.4)], 0.7, 0.7) | strand([(-10, -5), (-7, -6), (-3.6, -5)], 0.9, 0.9), "ink", 0, clip="hd")
        A.put(ell(-9, 7, 2.6, 2.2), "red", 0.0, 0.6)
    # his feet
    o = A.at(*FLOYD).o
    for s in (-1, 1):
        x, y = 13.8 * s, 40
        if s > 0 or pose == "asleep":
            A.sub(x, y, 90 - 13 * s, 0.86)
            fin(A, "blue", FL, None, 1, "burnt")
        else:                                                                  # a bare foot: heel up, toes in the sand
            A.put(blob((x - 4.6, y - 3), (x + 4, y - 4), (x + 5, y + 5), (x + 5.4, y + 14), (x - 1, y + 18), (x - 7.4, y + 13), (x - 5, y + 4)), "skin", 0.95, 1.2, lit=0.3, fall=4, name="ft")
            A.put(ell(x, y - 0.4, 3.6, 3.4), "skin", 0.62, clip="ft") and A.put(ell(x + 0.6, y + 11, 4.4, 2.6), "skin", 0.62, clip="ft")
            toes = None
            for k in range(5):
                q = ell(x - 7 + 3.1 * k, y + 17 + 1.0 * (k in (1, 2, 3)) - 0.6 * k, 1.9 + 0.6 * (k == 4))
                toes = q if toes is None else toes | q
            A.put(toes, "skin", 0.95, 1.0)
            A.put(blob((x - 6, y + 9), (x + 4, y + 7), (x + 5, y + 15), (x - 5, y + 17)), "skin", 0.95)
            for k in range(4):
                A.put(cap([(x - 5.4 + 3.1 * k, y + 16.6), (x - 5.4 + 3.1 * k, y + 18.6)], 0.4), "skin", 0.33)
            if pose == "half":
                A.sub(x - 3.5, y + 17, 106, 0.86)
                fin(A, "blue", FL, None, 1, None)
        A.o = o


FLOYD, MABEL, GIRL, GUARD, DUTCH = (104, 150), (252, 122), (230, 221), (46, 117), (204, W)
CASTLE, BUCKET, CRAB, GULL, FLOP = (185, 214), (268, 222), (92, 252), (23, 226), (164, 252)


def mabel(A, pose="reads"):
    """Mabel in a deck chair, who swims a mile before breakfast, with a paperback and a cup of tea."""
    A.cast(box(-20, 8, 20, 34) | poly([(-22, -30), (22, -30), (20, 30), (-20, 30)]), 8)
    # the chair: canvas behind her, the frame in front
    A.put(poly([(-20, -34), (20, -34), (17, 24), (-17, 24)]), "wall", 1.0, 1.2, name="cv")
    for k in range(4):
        A.put(poly([(-20 + 11.4 * k, -34), (-14.6 + 11.4 * k, -34), (-12.6 + 9.8 * k, 24), (-17 + 9.8 * k, 24)]), "yellow", 0.5, clip="cv")
    for s in (-1, 1):
        A.put(taper((23 * s, -35), (19 * s, 36), 2.3, 2.3), "wood", 0.72, 1.1, lit=0.4, fall=2)
    A.put(taper((-24, -35), (24, -35), 2.2, 2.2), "wood", 0.85, 1.1, lit=0.4, fall=2)
    # legs, feet and all: they come right at us
    for s in (-1, 1):
        A.put(strand([(6 * s, 8), (12 * s, 13), (10.4 * s, 30)], 7.6, 5.2), "skin", 0.78 if s < 0 else 0.6, 1.2, lit=0.35, fall=6, name="lg")
        A.put(ell(11.6 * s, 13, 3.4, 2.6), "skin", 1.0, clip="lg")
    # her costume: navy, with white spots and a skirt
    A.put(blob((-9, -22), (9, -22), (15, -10), (14, 0), (17, 10), (0, 14), (-17, 10), (-14, 0), (-15, -10)), "blue", 0.42, 1.3, lit=0.38, fall=7, name="cs")
    for x, y in ((-9, -14), (0, -11), (9, -14), (-11, -4), (-3, -2), (6, -4), (12, 2), (-12, 6), (-4, 7), (5, 6)):
        A.put(ell(x, y, 1.4), "wall", 1.0, clip="cs")
    A.put(strand([(-16, 9), (-8, 12), (0, 11), (8, 12), (16, 9)], 1.6, 1.6), "wall", 1.0, clip="cs")
    A.put(blob((-6, -24), (6, -24), (5, -17), (0, -14), (-5, -17)), "skin", 0.66, 0.9)
    # head: the cap has flowers on it
    o = A.sub(0, -33)
    A.put(ell(0, 0, 11.6, 11.4), "skin", 0.80, 1.3, lit=0.25, fall=7, name="hd")
    A.put(blob((3, -12), (13, -8), (13, 6), (4, 12), (8, 2)), "skin", 0.5, clip="hd")
    A.put(ell(-7, 4.6, 2.6, 2), "red", 1.0, clip="hd") and A.put(ell(6.4, 4.6, 2.6, 2), "red", 0.95, clip="hd")
    A.put(blob((-13, -1), (-15, -11), (-8, -20), (2, -21), (12, -16), (15, -2), (8, -7), (0, -8.4), (-8, -7)), "wall", 1.0, 1.2, lit=0.4, fall=5, name="cp")
    for x, y, rp, v in ((-9.4, -10, "pink", 0.0), (-0.4, -16.4, "blue", 0.5), (9, -10.6, "pink", 0.0)):
        for q in range(5):
            A.put(ell(x + 2.4 * cos(q * TAU / 5 - 1.5), y + 2.4 * sin(q * TAU / 5 - 1.5), 1.7), rp, v)
        A.put(ell(x, y, 1.2), "yellow" if rp != "yellow" else "red", 0.9)
    up = pose != "reads"
    for s in (-1, 1):                                                          # spectacles, up at the corners
        A.put(blob((1.0 * s, -3.6), (9.6 * s, -6.4), (9 * s, 0.6), (5 * s, 2.2), (1.4 * s, 0.8)), "wall", 1.0, 1.0, line="red", name="sp")
        A.put(ell(5 * s + (0 if not up else -1.6), -1.4 + (1.2 if not up else -0.8), 1.5), "ink", 0)
        if not up:
            A.put(box(0, -7, 11, -2.4) if s > 0 else box(-11, -7, 0, -2.4), "skin", 0.66, clip="sp")
    A.put(ell(0, 2.4, 2.1, 1.9), "skin", 0.45)
    if up:
        A.put(cap([(-2, 7), (2.4, 6.4)], 0.9), "red", 0.33)
    A.o = o
    # the book, held up in her left hand; tea in the other
    if pose == "card":
        card(A, 0, -9, "8")
        for s in (-1, 1):
            o = A.sub(10.4 * s, 32, 90 - 15 * s, 0.84)
            fin(A, "green", FL, None, 1, "skin")
            A.o = o
        return
    bx, by = (0, -15) if not up else (3, -7)
    A.put(taper((15, -14), (21, -4), 4.0, 3.6), "skin", 0.62, 1.2, lit=0.3) and A.put(taper((21, -4), (bx + 9, by + 5), 3.6, 3.2), "skin", 0.62, 1.2, lit=0.3)
    o = A.sub(bx, by, -4)
    A.put(box(-11, -7.5, 11, 8, 1), "red", 0.45, 1.2, name="bo")
    A.put(box(-11, -7.5, 0, 8), "red", 0.70, clip="bo") and A.put(box(-0.7, -8, 0.7, 9), "red", 0.0, clip="bo")
    A.put(ell(-7.2, -1.4, 2.0) | ell(-4.4, -1.4, 2.0) | poly([(-9, -0.6), (-2.6, -0.6), (-5.8, 4.6)]), "yellow", 0.8, clip="bo")
    for y in (-4, -1, 2):
        A.put(cap([(2.6, y), (8.8, y)], 0.5), "sand", 1.0, clip="bo")
    A.put(ell(9.6, 5, 3.3, 2.6), "skin", 0.8, 1.0)
    A.o = o
    A.put(taper((-15, -14), (-23, -2), 4.0, 3.4), "skin", 0.86, 1.2, lit=0.3) and A.put(taper((-23, -2), (-27, -10), 3.4, 3.0), "skin", 0.86, 1.2, lit=0.3)
    A.put(blob((-34, -20), (-24, -20), (-25.4, -12.6), (-32.6, -12.6)), "wall", 1.0, 1.1, lit=0.2) and A.put(ell(-29, -20, 4.6, 1.5), "rust", 0.35, 0.7)
    A.put(ell(-23, -16.4, 2.2) - ell(-23, -16.4, 1.0), "wall", 1.0, 0.7) and A.put(ell(-28, -11.6, 6.6, 1.6), "wall", 0.72, 0.8)
    for s in (-1, 1):                                                          # the fins
        o = A.sub(10.4 * s, 32, 90 - 15 * s, 0.84)
        fin(A, "green", FL, None, 1, "skin")
        A.o = o


def castle(A):
    """Hers. Four turrets and a flag."""
    A.sub(0, 0, 0, 0.88)
    def tower(x, y, r, h):
        A.cast(box(x - r, y - 3, x + r, y + 2), h * 0.6)
        A.put(poly([(x - r * 0.86, y - h), (x + r * 0.86, y - h), (x + r * 1.1, y), (x - r * 1.1, y)]) | ell(x, y, r * 1.1, r * 0.45), "sun", lambda X, Y: 0.72 - 0.42 * (X - x) / r - 0.3 * (S.hash2(np.floor(X), np.floor(Y), 3) > 0.9), 1.2, line="rock")
        A.put(ell(x, y - h, r * 1.06, r * 0.46), "sun", 1.0, 1.0, line="rock") and A.put(ell(x, y - h, r * 0.66, r * 0.26), "sun", 0.1)
        for k in (-1, 0, 1):
            A.put(box(x + k * r * 0.66 - 1.4, y - h - 3.4 + abs(k), x + k * r * 0.66 + 1.4, y - h + 1.8), "sun", 0.95 - 0.25 * (k + 1))
    A.put(ell(0, 4, 31, 10), "shade", 0.0, 0)
    A.put(ell(-1, 3, 28, 8.4), "sun", 0.35, 0)
    tower(-10, -5, 5.4, 13)
    tower(11, -5, 5.4, 13)
    A.put(box(-13, -11, 14, 3), "sun", lambda X, Y: 0.58 - 0.012 * X, 1.2, line="rock") and A.put(ell(0, 3, 3.6, 6), "rock", 0.33, clip=None)
    for k in range(5):
        A.put(box(-12 + 5.6 * k, -14, -9 + 5.6 * k, -10), "sun", 0.8)
    tower(-17, 5, 6.4, 14)
    tower(18, 5, 6.4, 14)
    A.put(cap([(0, -12), (0, -31)], 0.7), "wood", 0.5, 0.7) and A.put(poly([(0.6, -31), (12, -28), (0.6, -24)]), "red", 0.45, 0.9)


def girl(A, pose="digs"):
    """Six years old, in charge of a castle, and of two duck fins."""
    A.cast(ell(0, 12, 14, 7), 5)
    for s in (-1, 1):                                                          # squatting: knees up, fins flat before her
        o = A.sub(8.6 * s, 17, 90 - 24 * s, 0.66)
        fin(A, "duck", FL, None, 1, "skin")
        A.o = o
    A.put(ell(-9, 11, 6.4, 6), "skin", 0.85, 1.1, lit=0.3) and A.put(ell(9, 11, 6.4, 6), "skin", 0.66, 1.1, lit=0.3)
    A.put(blob((-9, -4), (9, -4), (12, 8), (7, 15), (-7, 15), (-12, 8)), "pink", 0.0, 1.2, name="ds")
    A.put(blob((2, -5), (10, -4), (13, 8), (7, 16), (4, 6)), "red", 0.33, clip="ds") and A.put(box(-10, 1, 10, 3.4), "pink", 1.0, clip="ds")
    for s in (-1, 1):
        A.put(strand([(11 * s, -14), (16.5 * s, -10), (18 * s, -3)], 3.2, 1.6), "yellow", 0.3 if s > 0 else 0.55, 1.0, lit=0.3)
        A.put(ell(12 * s, -13, 1.8), "blue", 0.6, 0.7)
    A.put(ell(0, -15, 12, 11), "skin", 0.85, 1.3, lit=0.25, fall=7, name="hd")
    A.put(blob((3, -26), (14, -22), (13, -6), (3, -3), (9, -12)), "skin", 0.60, clip="hd")
    glad = pose != "digs"
    for s in (-1, 1):
        A.put(ell(4.7 * s, -12.2, 2.1, 2.7), "ink", 0) and A.dot(4.7 * s - 0.8, -13.6, "wall", 3)
        A.put(ell(7.6 * s, -9.4, 2.2, 1.6), "red", 1.0, clip="hd")
    A.dot(-3, -10.6, "skin", 1), A.dot(2.6, -10.6, "skin", 1), A.dot(0.4, -11.6, "skin", 1)
    if glad:
        A.put(blob((-4.4, -9), (4.4, -9), (2.4, -5), (-2.4, -5)), "red", 0.0, 0.5) and A.put(box(-1.4, -9, 0.6, -7.6), "wall", 1.0)
    else:                                                                      # the tip of the tongue: this is hard
        A.put(strand([(-3, -7.6), (0, -7), (3, -8)], 0.6, 0.6), "red", 0.0) and A.put(ell(2.6, -6.4, 1.5, 1.6), "red", 0.9, 0.4)
    A.put(ell(0, -21, 19, 5.4), "yellow", 0.62, 1.2, lit=0.4, fall=5) and A.put(blob((-10.6, -21), (-8, -30), (0, -32.6), (8, -30), (10.6, -21), (0, -18.6)), "yellow", 0.85, 1.2, lit=0.4, fall=6)
    A.put(strand([(-10.4, -22), (0, -20), (10.4, -22)], 1.5, 1.5), "red", 0.45)
    A.put(strand([(-9, -1), (-15, 3), (-14, 9)], 3.2, 2.8), "skin", 0.85, 1.0, lit=0.3)
    A.put(strand([(9, -1), (17, 1), (21, -6)], 3.2, 2.8), "skin", 0.72, 1.0, lit=0.3)
    A.put(cap([(20, 0), (25, -14)], 1.3), "red", 0.45, 1.0) and A.put(blob((22, -13), (29, -11), (30, -22), (26, -25), (22, -20)), "red", 0.62, 1.0, lit=0.4)


def bucket(A):
    A.cast(ell(0, 6, 7, 4), 7)
    A.put(ell(0, -8, 8.6, 9) - ell(0, -8, 7.2, 7.6), "wall", 0.7, 0.7)
    A.put(poly([(-9, -8), (9, -8), (6.6, 8), (-6.6, 8)]), "blue", 0.5, 1.2, lit=0.35, name="bk") and A.put(ell(0, -8, 9, 3), "blue", 0.0, 1.1)
    A.put(poly([(3.4 * (1 if k % 2 else 2.1) * sin(k * TAU / 10) * 0.62, 1 - 3.4 * (1 if k % 2 else 2.1) * cos(k * TAU / 10) * 0.62) for k in range(10)]), "yellow", 0.6, clip="bk")


def chair(P):
    """The lifeguard's tower: white boards, an orange pair hung on a nail, and what it says."""
    P.at(*GUARD)
    P.cast(poly([(-17, -4), (17, -4), (21, 42), (-21, 42)]), 9)
    P.put(poly([(-15, -46), (17, -46), (17, -4), (-15, -4)]), "white", 0.6, 1.2, name="bk")
    for y in (-40, -29, -18):
        P.put(box(-15, y + 9, 17, y + 10.4), "wall", 0.33, clip="bk")
    for a, b in (((-15, -6), (-21, 40)), ((17, -6), (23, 40))):
        P.put(taper(a, b, 2.6, 2.8), "white", 0.95 if a[0] < 0 else 0.6, 1.2, lit=0.4, fall=3)
    for y, w0 in ((12, 18), (25, 20)):
        P.put(cap([(-w0, y), (w0 + 2, y)], 2.0), "white", 0.8, 1.1, lit=0.4, fall=2)
    P.put(box(-14, 27, 16, 38, 1), "red", 0.42, 1.0)
    P.text(GUARD[0] + 1, GUARD[1] + 24.6, "ALL OK", "wall", 3, E.F3, centre=True)
    P.put(poly([(-19, -7), (21, -7), (23, 0), (-21, 0)]), "white", 1.0, 1.2, lit=0.2, fall=3)
    P.at(0, 0)


def guard(A, pose="away"):
    """The lifeguard, keeping a sharp look-out. The other way."""
    # legs down over the seat's edge
    for s in (-1, 1):
        A.put(strand([(5 * s, -10), (8 * s, -5), (8 * s, 14)], 5.0, 3.6), "skin", 0.5 if s > 0 else 0.68, 1.2, lit=0.35, fall=4)
        A.put(blob((8 * s - 3.4, 13), (8 * s + 3.4, 13), (8 * s + 4.6, 20), (8 * s - 4.6, 20)), "skin", 0.6, 1.0, lit=0.3)
    A.put(blob((-11, -14), (11, -14), (13, -3), (5, -1.5), (0, -7), (-5, -1.5), (-13, -3)), "red", 0.45, 1.2, lit=0.35, name="sh")
    A.put(blob((-14, -34), (14, -34), (12, -22), (10, -12), (-10, -12), (-12, -22)), "wall", 1.0, 1.2, lit=0.25, fall=7, name="vs")
    A.put(blob((4, -36), (15, -34), (12, -10), (5, -11), (8, -24)), "wall", 0.66, clip="vs")
    A.put(box(-1.4, -29, 1.8, -19) | box(-5, -26, 5.4, -22.6), "red", 0.5, clip="vs")
    o = A.sub(0, -44)
    if pose == "away":                                                         # three quarters away to the left, glasses up
        A.put(ell(1, 0, 9.6, 10.4), "skin", 0.58, 1.3, lit=0.3, fall=6, name="hd")
        A.put(blob((-9, -4), (-6, -12), (3, -13), (11, -8), (12, 2), (8, 6), (7, -3), (0, -6)), "yellow", 0.5, 1.0, lit=0.4, fall=4)
        A.put(ell(6.4, 1.6, 2.0, 2.8), "skin", 0.4, 0.8)
        A.put(blob((-10, 3), (-13.6, 5), (-12, 7.4), (-8, 6)), "wall", 1.0, 0.9)
        A.put(strand([(-8, 9.2), (-4.6, 9.6)], 0.8, 0.8), "ink", 0)
        A.o = o
        A.put(strand([(-13, -32), (-22, -30), (-15, -42)], 4.2, 3.2), "skin", 0.72, 1.2, lit=0.35) and A.put(strand([(12, -31), (8, -27), (-7, -39)], 4.2, 3.2), "skin", 0.6, 1.2, lit=0.35)
        A.put(box(-23, -48.6, -9, -43.4, 1.4) | box(-22, -42.6, -9.6, -38.4, 1.4), "black2", 0.5, 1.1, lit=0.5, fall=2)
        A.put(ell(-23, -46, 1.8, 2.8) | ell(-22, -40.4, 1.6, 2.4), "blue", 1.0, 0.8)
        A.put(ell(-10.6, -42, 3.2, 4.4), "skin", 0.8, 1.0, lit=0.3)
    else:                                                                      # holding up a number
        A.put(ell(0, 0, 10, 10.6), "skin", 0.68, 1.3, lit=0.3, fall=6)
        A.put(blob((-10, -2), (-9, -10), (0, -13.4), (9, -10), (10, -2), (5, -7), (-4, -7)), "yellow", 0.5, 1.0, lit=0.4, fall=4)
        for s in (-1, 1):
            person_eye(A, 4 * s, -0.6, 2.7, (0.4, 0.6))
        A.put(blob((-3, 2), (3, 2), (2, 5), (-2, 5)), "wall", 1.0, 0.7) and A.put(ell(0, 8, 2.6, 2.0), "red", 0.0)
        A.o = o
        card(A, 0, -20, "9")


def card(A, x, y, s):
    """Somebody's opinion, on a piece of card, held up in both hands."""
    for k in (-1, 1):
        A.put(strand([(x + 12 * k, y - 9), (x + 19 * k, y + 2), (x + 12 * k, y + 7)], 3.8, 2.8), "skin", 0.7 if k < 0 else 0.55, 1.1, lit=0.3)
    h = 7 + 5.6 * len(s)
    A.put(box(x - h, y - 11, x + h, y + 10, 1), "wall", 1.0, 1.3, lit=0.0)
    ox, oy, *_ = A.o
    A.text(int(ox + x), int((oy + y) / A_) - 7, s, "ink", 0, E.F5, 2, 2, True)
    for k in (-1, 1):
        A.put(ell(x + (h - 1) * k, y + 6, 2.8, 3.2), "skin", 0.8, 0.9)


def dutch(A, pose="calm"):
    """Dutch, a photographer and a gentleman, treading water. Half of him is in each picture."""
    lost = pose != "calm"
    # below: an old striped costume, legs going round, and red and white fins
    for s, k in ((-1, 0), (1, 1)):
        a = [(-6, 24), (-15, 34), (-13, 48)] if s < 0 else [(6, 24), (13, 36), (7, 48)]
        A.put(strand(a, 6.4, 4.2), "skin", 0.5 if s > 0 else 0.7, 1.1, line="sea", lit=0.35, fall=5)
        fx, fy, fa = (-13, 50, 118) if s < 0 else (7, 50, 78)
        if s < 0 and lost:
            A.put(blob((-18, 47), (-9, 47), (-9, 56), (-15, 62), (-21, 57)), "skin", 0.8, 1.0, line="sea", lit=0.3, fall=4)
            if pose == "half":
                o = A.sub(-19, 63, 112, 0.74)
                fin(A, "red", FL, None, 1, None)
                A.o = o
            continue
        o = A.sub(fx, fy, fa, 0.74)
        fin(A, "red", FL, None, 1, "skin")
        A.o = o
    A.put(blob((-13, -2), (13, -2), (14, 12), (12, 24), (6, 30), (0, 25), (-6, 30), (-12, 24), (-14, 12)), "wall", 0.95, 1.2, line="sea", lit=0.3, fall=7, name="cs")
    for y in (4, 12, 20, 28):
        A.put(box(-20, y - 2, 20, y + 2), "sea", 0.36, clip="cs")
    for s in (-1, 1):                                                          # arms, sculling
        A.put(strand([(12 * s, 1), (22 * s, 8), (31 * s, 4)], 4.4, 3.2), "skin", 0.7 if s < 0 else 0.5, 1.1, line="sea", lit=0.35, fall=4)
        A.put(ell(33 * s, 3.4, 4.0, 2.8), "skin", 0.7, 1.0, line="sea")
    # above
    A.put(blob((-13, 1.6), (-11, -7), (-5, -10), (5, -10), (11, -7), (13, 1.6)), "wall", 1.0, 1.2, name="ch") and A.put(box(-14, -6, 14, -2.0), "sea", 0.36, clip="ch")
    A.put(ell(-11.4, -21, 2.6, 3.6), "skin", 0.6, 1.0) and A.put(ell(11.4, -21, 2.6, 3.6), "skin", 0.4, 1.0)
    A.put(blob((-11, -22), (-10, -33), (0, -38), (10, -33), (11, -22), (9, -12), (0, -7), (-9, -12)), "skin", 0.74, 1.3, lit=0.28, fall=7, name="hd")
    A.put(blob((4, -38), (13, -32), (12, -12), (3, -6), (7, -20)), "skin", 0.5, clip="hd")
    A.put(blob((-11, -27), (-10, -35), (0, -39.6), (10, -35), (11, -27), (6, -32), (-5, -32)), "rock", 0.0, 1.0, lit=0.35, fall=4)                  # hair, wet, parted
    A.put(strand([(-7, -36), (0, -34.6), (7, -36.4)], 0.6, 0.6), "wall", 0.4)
    A.put(blob((-9, -35), (9, -35), (10, -29.6), (4, -29), (0, -30.6), (-4, -29), (-10, -29.6)), "blue", 1.0, 1.4, lit=0.35, name="ms") and A.put(box(-6, -34, -3, -29), "wall", 1.0, clip="ms")
    for s in (-1, 1):
        person_eye(A, 4.4 * s, -22.4, 2.7, ((0.3, 0.1) if pose == "calm" else (-0.7, 1.0)), 0.40 if pose == "calm" else 0.0)
        A.put(strand([(1.8 * s, -26.8), (5 * s, -27.8), (8 * s, -26.4)] if pose == "calm" else [(1.8 * s, -28.6), (5 * s, -29.4), (8 * s, -27.6)], 1.1, 0.8), "rock", 0.0)
    A.put(blob((-2.4, -20), (2.4, -20), (3.4, -16), (0, -14.4), (-3.4, -16)), "red", 0.95, 0.8, lit=0.35)
    if pose != "calm":
        A.put(ell(0, -9.4, 3.4, 2.8), "red", 0.0, 0.7)
    for s in (-1, 1):                                                          # the moustache
        A.put(strand([(0, -13.6), (6 * s, -11.4), (11.6 * s, -13.6), (13.8 * s, -18.4), (11.4 * s, -20)], 2.5, 0.8), "rock", 0.33 if s < 0 else 0.0, 1.0, lit=0.4, fall=3)


def gull(A, k=0):
    """On a rock, looking at somebody's lunch."""
    A.put(cap([(-2, 8), (-2, 14)], 0.7) | cap([(3, 8), (3, 14)], 0.7), "yellow", 0.3, 0.6)
    A.put(blob((12, -2), (4, -8), (-8, -6), (-12, 2), (-6, 9), (4, 9), (12, 4), (21, 1), (20, -1.4)), "wall", 1.0, 1.2, lit=0.3, fall=6)
    A.put(blob((14, -3), (3, -6), (-5, -1), (2, 5), (12, 3), (23, -1)), "wall", 0.36, 0.9, lit=0.35) and A.put(poly([(14, -2.4), (25, -2), (14, 2)]), "ink", 0)
    hx, hy = (-11, -13) if not k else (-14, -10)
    A.put(taper((-8, -2), (hx, hy), 5.4, 5.2), "wall", 1.0, 1.1, lit=0.2) and A.put(taper((-8, -1), (hx + 0.6, hy + 1), 4.6, 4.2), "wall", 1.0)
    A.put(poly([(hx - 4, hy - 1.8), (hx - 13, hy + 1.6 + 2 * k), (hx - 4, hy + 2.4)]), "yellow", 0.6, 0.9)
    A.put(ell(hx - 1, hy - 1.4, 1.5), "yellow", 1.0, 0.7) and A.dot(hx - 1.4, hy - 1.4, "ink", 0)


def crab(A, snap=0.0):
    A.cast(ell(0, 3, 11, 4), 3)
    for s in (-1, 1):
        for k in range(3):
            A.put(strand([(6 * s, 1), ((12 + 2 * k) * s, -3 + 2 * k), ((14 + 2 * k) * s, 4 + 1.2 * k + (snap if k % 2 else -snap))], 1.1, 0.7, 3), "red", 0.33, 0.7)
        A.put(strand([(7 * s, -3), (14 * s, -7), (13 * s, -13)], 1.6, 1.8, 3), "red", 0.45, 0.9)
        o = 0.5 + 0.9 * snap
        A.put(blob((11 * s, -12), (9 * s - o * s, -19), (12 * s, -23), (12.6 * s, -17)) | blob((13 * s, -12), (18 * s + o * s, -18), (16 * s, -23), (13.6 * s, -17)), "red", 0.62, 1.0, lit=0.25, fall=3)
    A.put(blob((-9, -1), (-6, -6), (0, -7.4), (6, -6), (9, -1), (5, 4), (-5, 4)), "red", 0.5, 1.2, lit=0.4, fall=5)
    for s in (-1, 1):
        A.put(cap([(2.6 * s, -6), (3 * s, -10)], 0.6), "red", 0.4, 0.6) and A.put(ell(3 * s, -11, 2.0), "wall", 1.0, 0.7) and A.dot(3 * s - 0.6, -11, "ink", 0)
    A.put(cap([(-3, 0.6), (0, -0.4), (3, 0.6)], 0.5), "red", 0.0)


def flipflop(A):
    A.put(blob((-5, -11), (3, -12), (6.4, -5), (4.6, 5), (3, 12), (-4, 11.6), (-5, 3), (-7, -4)), "sea", 0.72, 1.2, lit=0.3, fall=3, name="s")
    A.put(strand([(-6.4, -1), (-3, -6), (0, -8.4), (3, -5), (5.4, 1)], 1.2, 1.2), "pink", 0.0, 0.8)


def icekid(A, pose="licks"):
    """A boy with an ice cream. Then without."""
    A.cast(box(-7, 18, 7, 24), 10)
    for s in (-1, 1):
        A.put(taper((4.4 * s, 8), (5 * s, 22), 3.8, 3.0), "skin", 0.7, 1.1, lit=0.3) and A.put(blob((5 * s - 3.6, 21), (5 * s + 3.4, 21), (5 * s + 4 * s, 26), (5 * s - 3.6, 26)), "blue", 0.6, 0.9)
    A.put(blob((-9, 1), (9, 1), (11, 13), (1, 14), (0, 9), (-1, 14), (-11, 13)), "green", 0.5, 1.2, lit=0.3)
    A.put(blob((-9, -12), (9, -12), (10, 4), (-10, 4)), "wall", 1.0, 1.2, lit=0.3, name="ts")
    for y in (-8, -2):
        A.put(box(-12, y, 12, y + 3), "red", 0.6, clip="ts")
    A.put(ell(0, -22, 11, 10.6), "skin", 0.8, 1.3, lit=0.3, fall=7, name="hd") and A.put(ell(10.6, -21, 2.2, 3), "skin", 0.5, 0.8)
    A.put(blob((-11, -22), (-11, -31), (0, -35), (11, -31), (11, -22), (6, -27), (-2, -26), (-7, -27)), "rust", 0.40, 1.0, lit=0.35, fall=5)
    agog = pose != "licks"
    if pose == "hat":
        o = A.sub(0, -36, 180)
        icecream(A)
        A.o = o
    for s in (-1, 1):
        person_eye(A, 4.2 * s, -21, 3.2 if agog else 2.4, (0.9 if agog else 0.3, 0.3))
    if agog:
        A.put(ell(0, -14.6, 3.0, 3.4), "red", 0.0, 0.7)
        if pose == "card":
            card(A, 0, 0, "10")
        else:
            A.put(strand([(-9, -9), (-17, -14), (-18, -22)], 3.2, 2.8), "skin", 0.8, 1.1, lit=0.3) and A.put(strand([(9, -9), (16, -15), (18, -22)], 3.2, 2.8), "skin", 0.7, 1.1, lit=0.3)
    else:
        A.put(strand([(-3, -15), (0, -14), (4, -15.4)], 0.7, 0.7), "red", 0.0)
        A.put(strand([(-9, -9), (-14, -3), (-10, -5)], 3.2, 2.8), "skin", 0.8, 1.1, lit=0.3) and A.put(strand([(9, -9), (16, -5), (15, -11)], 3.2, 2.8), "skin", 0.7, 1.1, lit=0.3)
        o = A.sub(15, -16)
        icecream(A)
        A.o = o


def icecream(A):
    A.put(poly([(-4.6, 0), (4.6, 0), (0, 13)]), "wood", 0.7, 1.0, lit=0.3, name="cn")
    A.put(cap([(-4, 2), (2, 8)], 0.4) | cap([(4, 2), (-2, 8)], 0.4), "wood", 0.3, clip="cn")
    A.put(ell(0, -3, 5.8, 5.4), "pink", 1.0, 1.1, lit=0.4, fall=4) and A.put(ell(0.6, -9, 4.4, 4.2), "sand", 1.0, 1.0, lit=0.3, fall=4) and A.put(ell(0.6, -13.6, 1.6), "red", 0.6, 0.7)


UMB = ((166, 112, 20), (196, 164, 18))


def umbrellas(t, P):
    """Bumpers: beach umbrellas from the front and above. Six colours go round, so they spin."""
    i = t.umb0
    for n, (x, l, r) in enumerate(UMB):
        P.at(x, l)
        P.cast(ell(3, r * 0.95, r, r * 0.6), 9)
        P.put(cap([(0, 0), (2, r * 1.2)], 1.4), "wood", 0.7, 0.9, lit=0.3, fall=1.5)
        rim = ell(0, 0, r, r * 0.74)
        for k in range(8):
            a = (k + 0.5) * TAU / 8 + 0.2 * n
            rim = rim | ell(r * 0.93 * cos(a), r * 0.70 * sin(a) + 1.2 * (sin(a) > 0), r * 0.20, r * 0.17)
        P.put(rim, "wall", 1.0, 1.4, name="um")
        X, Y = P.X - x, P.Y - l * A_
        ay = -r * 0.26                                                          # the point is nearer the top: one sees it from in front
        a = np.arctan2((Y - ay) / 0.74, X)
        m = P.names["um"]
        P.ix[m] = (i + np.floor((a / TAU * 8 + 0.4 * n) * 3).astype(int) % 6)[m]
        sh = m & ((X * 0.45 + (Y - ay) * 0.75) > r * 0.44) & ((X.astype(int) + (Y / A_).astype(int)) % 2 == 0)
        P.pix(sh, "red", 0.0)
        P.at(x, l)
        P.put(ell(0, ay, 3.4, 2.8), "yellow", 0.7, 1.0, lit=0.4)
    P.at(0, 0)


def lampshell(P, x, line, r, idx, turn=-90):
    """A scallop in the sand: a lamp with ribs."""
    P.at(x, line)
    w = (np.abs(P.X - x) < 3 * r) & (np.abs(P.Y - line * A_) < 3 * r)
    X, Y = P.X - x, P.Y - line * A_
    a = math.radians(turn)
    s_, n = X * cos(a) + Y * sin(a) + r * 0.7, -X * sin(a) + Y * cos(a)
    q, th = np.hypot(s_, n), np.arctan2(n, s_)
    rim = r * 1.55 * (1 + 0.06 * np.cos(th * 11)) * np.cos(np.clip(th, -1.2, 1.2)) ** 0.35
    d = np.where(np.abs(th) < 1.15, q - rim, 9)
    d = np.where(w, np.minimum(d, np.maximum(np.abs(n) - r * 0.42, np.abs(s_) - 1.8)), 9)
    P.sh |= np.roll(np.roll(d < 1.2, 2, 0), 2, 1)
    P.pix(d < 1.2, "ink", 0)
    P.ix[d < 0] = idx
    P.pix((d < 0) & (np.abs(np.sin(th * 5.5)) < 0.30) & (q > r * 0.4), "wall", 1.0)
    P.at(0, 0)


# ===================================================================================== who lives down there ==
def moray(A, k=1):
    """He has the frogman's fin. He has no feet. It is the principle of the thing."""
    A.at(308, 505)
    L = (34, 48)[k]
    A.put(strand([(6, 4), (-L * 0.25, 10), (-L * 0.55, 6), (-L * 0.80, -4)], 10.5, 9.5), "eel", 0.55, 1.3, lit=0.40, fall=9, name="e")
    A.put(strand([(8, -7), (-L * 0.25, -2), (-L * 0.55, -6), (-L * 0.75, -13)], 3.4, 2.0), "eel", 0.2, 1.1)
    for q in range(11):
        A.put(ell(-L * 0.76 + q * 4.6, 2 + 6 * sin(q * 2.2), 1.5 + 0.7 * (q % 2)), "eel", 1.0, clip="e")
    A.sub(-L * 0.84, -8)
    o = A.o
    A.sub(-21, 6, 172, 0.92)                                                   # and here is the fin
    fin(A, "frog", FL, None, -1, None)
    A.o = o
    A.put(blob((12, 8), (-4, 13), (-20, 12), (-21, 8.4), (0, 4)), "eel", 0.4, 1.2, lit=0.2)
    A.put(poly([(-20, 3), (6, 1), (2, 8), (-19, 9)]), "red", 0.0)
    A.put(blob((14, -9), (4, -13.6), (-8, -11), (-24, -4), (-24.6, 1.6), (-8, 4.4), (12, 6)), "eel", 0.60, 1.3, lit=0.35, fall=7, name="hd")
    for x, y in ((8, -4), (4, 1), (10, -9)):
        A.put(ell(x, y, 1.7), "eel", 1.0, clip="hd")
    for q in range(5):
        A.put(poly([(-22 + 4.6 * q, 1.6), (-18.8 + 4.6 * q, 1.8), (-20.4 + 4.6 * q, 6.4)]), "wall", 1.0, 0.4)
        A.put(poly([(-19 + 4.6 * q, 10.4), (-16 + 4.6 * q, 10.4), (-17.6 + 4.6 * q, 6.8)]), "wall", 0.9)
    A.put(ell(-5, -7, 4.6), "yellow", 0.9, 1.1) and A.put(ell(-6.4, -6.6, 1.6, 2.4), "ink", 0)
    A.put(box(-12, -13, 2, -8.6), "eel", 0.42, mask=lambda X, Y: np.hypot(X + 5, Y + 7) < 4.7)
    A.put(cap([(-10, -8.4), (0, -8.8)], 0.7), "ink", 0)
    A.dot(-22, -2.6, "ink", 0)


def clam(A, gape=1.0):
    """The lock: he keeps balls the way others keep pearls."""
    zig = lambda x: 3.2 * np.abs(((np.asarray(x) / 9.0 + 0.5) % 1.0) - 0.5) * 2                          # noqa: E731
    xs = np.linspace(-27, 27, 40)
    ribs = lambda X, Y: 0.55 + 0.30 * np.cos(np.arctan2(X, 20 - np.abs(Y)) * 12) - 0.010 * np.abs(Y)       # noqa: E731
    top = -4 - 15 * gape
    A.put(ell(0, top * 0.5, 25, 11 + 5 * gape), "coral", 0.0, 1.2)
    A.put(poly([(x, top + float(zig(x))) for x in xs] + [(25, top - 8), (15, top - 15), (0, top - 18), (-15, top - 15), (-25, top - 8)]), "shell", ribs, 1.3, lit=0.35, fall=6, dith=0.4)
    A.put(cap([(x, top + 4 + float(zig(x))) for x in xs], 2.4), "nacre", 0.6)
    A.put(ell(0, -4, 8.4), "pearl", 0.5, 1.1, name="p") and A.put(ell(0, -4, 8.4), "nacre", lambda X, Y: 0.90 - 0.05 * (X + Y + 4), clip="p") and A.put(ell(-3, -7.4, 2.0), "wall", 1.0)
    A.put(poly([(x, 1 - float(zig(x)) * 0.8) for x in xs] + [(26, 9), (16, 17), (0, 20), (-16, 17), (-26, 9)]), "shell", ribs, 1.3, lit=0.35, fall=6, dith=0.4)
    A.put(cap([(x, 1.4 - float(zig(x)) * 0.8) for x in xs], 1.0), "nacre", 0.9)


def anemone(A, x, line, r, rp, ph):
    """Tentacles that sway; ph 0..1."""
    A.at(x, line)
    A.put(blob((-r * 0.7, 0), (r * 0.7, 0), (r * 0.9, r * 0.8), (-r * 0.9, r * 0.8)), rp, 0.2, 1.1, lit=0.2)
    for row, m in ((0, 7), (1, 8)):
        for i in range(m):
            a = max(-1.05, min(1.05, (i + 0.5 * row) / (m - 1) * 2 - 1))
            sway = 2.8 * sin(TAU * (ph + 0.13 * i))
            h = r * (1.25 - 0.5 * a * a) * (1 - 0.32 * row)
            bx, tx = a * r * 0.62, a * r * 1.25 + sway
            A.put(strand([(bx, 1 + 2 * row), ((bx + tx) / 2 + a * 2, -h * 0.55), (tx, -h)], 2.0, 1.5, 4), rp, 0.42 + 0.22 * row, 0.8, lit=0.25, fall=3)
            A.put(ell(tx, -h, 1.9), rp, 1.0)


def fish(A, x, y, sc=1.0, face_=-1, rp="silver", v=0.7, rot=0):
    o = A.o
    A.o = (o[0] + x, o[1] + y, sc, math.radians(rot), face_ * -1)
    A.put(poly([(5, 0), (10, -3.6), (8.6, 0), (10, 3.6)]), rp, v - 0.2, 0.7)
    A.put(blob((-7, 0), (-3, -3.2), (3, -2.6), (6.4, 0), (3, 2.6), (-3, 3.2)), rp, v, 0.8, lit=0.45, fall=3)
    A.dot(-4.4, -0.6, "ink", 0)
    A.o = o


def shoal(A, face_, k, n=15):
    A.at(60, 40)
    for j in range(n):
        a, r = j * 2.4, 5.8 * math.sqrt(j)
        fish(A, r * cos(a) * 1.8 + 2 * sin(k * 2 + j), r * sin(a) * 0.95 + 1.6 * cos(k * 2 + j * 1.3), 0.95, face_, "silver", 0.45 + 0.5 * ((j + 2 * k) % 4 == 0) + 0.12 * (j % 2), 7 * sin(j + k * 2))


def bubble(A, r):
    A.at(10, 10)
    A.put(ell(0, 0, r), "sea", 0.60)
    A.put(ell(0, 0, r) - ell(0, 0, r - 1.2), "sea", 1.0)
    A.put(ell(-r * 0.35, -r * 0.35, max(0.8, r * 0.24)), "wall", 1.0)


def splash(A, k):
    A.at(40, 40)
    for j in range(13):
        a = (j / 12 - 0.5) * 2
        h = (18 + 12 * float(S.hash2(j, 3))) * (1 - 0.45 * a * a) * (0.7 + 0.5 * k)
        A.put(strand([(a * 9, 2), (a * 15, -h * 0.7), (a * (21 + 5 * k), -h * (0.95 - 0.2 * k))], 2.2, 0.7), "white", 0.95, 0, lit=0.2)
        A.put(ell(a * (24 + 5 * k), -h - 3 + 4 * k * abs(a), 1.3), "wall", 1.0)
    A.put(ell(0, 2, 20, 3.4), "white", 1.0, 0, lit=0.2)


def finboard(P, i0):
    """Eight fins cut in a plank: the ones he has are lit."""
    y = D2 + 61
    P.at(0, 0)
    P.put(box(86, (y - 5) * A_, 210, (y + 9) * A_, 5), "tele", lambda X, Y: 0.30 + 0.12 * np.sin(Y * 1.7 + 2 * S.noise(X / 7, Y, 5, 3)), 1.3, lit=0.35, fall=3)
    for x in (98, 198):
        P.put(cap(tr([(x, y - 12), (x, y - 5)]), 0.8), "wall", 0.4, 0.6)
    for k in range(8):
        P.at(95.5 + 15 * k, y + 1.5)
        sh = blob((-2.6, -6.6), (2.6, -6.6), (3, -1), (5.6, 6), (2.4, 5), (0, 7), (-2.4, 5), (-5.6, 6), (-3, -1))
        P.put(sh, "ink", 0, 0.9, name="fl")
        P.ix[P.names["fl"]] = i0 + k
    P.at(0, 0)


# ============================================================================================ the canvases ==
def beach(t, P, solid):
    """Sand, shallows, wet and dry: whatever nobody has painted between the boardwalk and the cut."""
    X, Y = P.X, P.Y
    y = Y / A_
    c = shore(X, Y)
    net = S.caustic(X, Y * 1.5, 19, 2)
    grain = S.fnoise(X, Y, 34, 3) - 0.5
    rip = S.ripple(X, Y * 1.5, 7.5, 4)
    lace = S.lace(X, Y * 1.35, 11, 6, 0.42)
    low, far = E.smooth(150, 240, c), E.smooth(232, 286, c)                    # dry sand is quiet, the wet is laced, the shallows are netted with light
    calm = E.smooth(0.35, 0.62, S.fnoise(X, Y * 1.6, 60, 77, 2))
    v = 0.60 + 1.0 * grain + 0.40 * (rip - 0.3) * (1 - low) + (0.55 * lace + 0.35 * net - 0.38) * low * (1 - far)
    v = v + far * (0.10 + 0.62 * np.clip(net * 1.5 - 0.35, 0, 1) * calm + 0.42 * (S.ripple(X, Y * 1.7, 9, 14, 12) - 0.25) - 0.9 * grain)
    v = np.where(S.hash2(np.floor(X), np.floor(y), 8) > 0.985, 0.36, v)         # grit
    for x0, y0, n, a in t.prints:                                              # footprints: a dent, dark on its lit side
        for k in range(n):
            px, py = x0 + k * 7.5 * cos(a) + (3.2 if k % 2 else -3.2) * sin(a), y0 * A_ + k * 7.5 * sin(a) - (3.2 if k % 2 else -3.2) * cos(a)
            u, w = (X - px) * cos(a) + (Y - py) * sin(a), -(X - px) * sin(a) + (Y - py) * cos(a)
            q = np.hypot(u / 3.0, w / 1.7)
            v = np.where(q < 1, 0.33, np.where((q < 1.7) & (u + w > 0), 1.0, v))
    v = np.clip(v, 0.334, 1)
    b = S.bayer(X.shape) - 0.5
    lv = np.clip(np.floor(v * (NV - 1) + 0.5 + b * 0.62), 1, NV - 1).astype(int)
    lv = np.where(P.sh & ~solid, 0, lv)

    def bands(edges, m, i):
        u = np.interp(c, edges, np.arange(len(edges)))
        q = np.clip(np.floor(u + b * 0.34), 0, len(edges) - 2).astype(int)
        t.lab[m] = (i + q * NV + lv)[m]
    nat = ~solid & (y > 82) & (y < W + 1.5)
    i = t.run("beach", (len(EDGE) - 1) * NV, tide_frames("morning", EDGE), MS)
    bands(EDGE, nat & (y >= 200), i)
    t.zone = "top"
    i = t.run("beach2", (len(EDGE2) - 1) * NV, tide_frames("morning", EDGE2), MS)
    bands(EDGE2, nat & (y < 200), i)
    t.zone = None


def shafts(X, Y):
    """How much sun comes down here, 0..1, and where along the shimmer: they lean to the right, and spread."""
    dep = np.maximum(0, Y - W * A_)
    u = (X + 60) / (1 + dep / 700) - 0.40 * dep
    b = S.noise(u, u * 0, 27, 31) * 0.75 + S.noise(u, u * 0, 9, 33) * 0.42
    return np.clip((b - 0.55) * 3.2, 0, 1) * np.clip(1 - dep / 330, 0, 1) ** 0.7, u


def under_fn(low):
    def fn(p, v):
        b = K.grad([(8, 74, 134), (6, 50, 104)] if low else [(46, 164, 198), (22, 128, 184), (12, 96, 156)], v)
        hi = K.grad([(44, 142, 188), (14, 84, 142)] if low else [(220, 255, 240), (124, 216, 220), (62, 170, 204)], v)
        q = max(0, 1 - abs(p - 0.3) / 0.36)
        return K.lerp(b, hi, 0.12 + 0.88 * q ** 1.3)
    return fn


def underlight(t, solid):
    for z, y0, y1 in ((None, W + 2, 424), ("low", 424, 600)):
        t.zone = z
        sl = E.wwin(0, y0, 320, y1)
        XX, YY = E.XW[sl], E.YW[sl]
        s, u = shafts(XX, YY)
        dep = (YY / A_ - W)
        net = S.caustic(XX, YY * 1.7, 24, 5, 2.6) * np.clip(1 - dep / 74, 0, 1)
        on = np.maximum(s * 0.92, net * 0.9) > S.bayer(s.shape, sl) * 0.46 + 0.22
        t.water("under2" if z else "under", sl, on & ~solid[sl], u / 70 + 0.25 * S.noise(XX, YY, 40, 9), np.clip((dep - (115 if z else 0)) / (170 if z else 115), 0, 1), under_fn(bool(z)), 8, 2, ms=120)
    t.zone = None


def meniscus(t, P, solid):
    """The cut edge of the sea: a dark line, a white one along which the light runs, and glass under it. Painted, not drawn: 5 places x 2."""
    X, Y = P.X, P.Y
    q = Y - W * A_ - 1.4 * np.sin(X / 13) - 0.9 * np.sin(X / 5.3 + 1)
    free = ~solid

    def fn(p, v):
        w = 0.5 + 0.5 * cos(TAU * p)
        return K.lerp((140, 226, 220), (255, 255, 255), 0.35 + 0.65 * w) if v > 0.5 else K.lerp((70, 184, 204), (188, 248, 234), w)
    i = t.run("line", 10, [[fn((k + 0.5) / 5 - f / 10, v) for k in range(5) for v in (0, 1)] for f in range(10)], 110)
    b = S.bayer(X.shape) - 0.5
    ph = np.floor(X / 64 * 5 + b * 0.8).astype(int) % 5
    P.pix(free & (q > -4.0) & (q < -1.8), "sea", 3 / 7, touch=False)
    core, glass = free & (q >= -1.8) & (q < 1.6), free & (q >= 1.6) & (q < 5.4)
    t.lab[core] = (i + ph * 2 + 1)[core]
    t.lab[glass] = (i + ph * 2)[glass]
    return free & (q > -4.0) & (q < 5.4)


# ================================================================================================ the build ==
class Beach(S.Surf):
    def index(self, gain=0.0):
        return super().index(0.0)

    def colours(self, ix, zone=None):
        tab = np.zeros((256, 3), np.float32)
        tab[:len(E.TABLE)] = E.TABLE
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix] / 255.0

    def arts(self, group, arts, n, ms, kind="cycle", zone=None, free=None):
        """A moving thing whose frames are Art sheets, all over one window."""
        a = arts[0]
        self.zone = zone
        win = E.mwin(a.x0, a.y0, a.x0 + a.w, a.y0 + a.h)
        pics = [(E.up(self.colours(q.ix, zone)), E.up((q.ix > 0).astype(np.float32))) for q in arts]
        self.animate(group, win, lambda X_, Y_, k: pics[k], len(arts), n, ms, kind, free=free)
        self.zone = None

    def whole(self, idx, path, scenes=None, sx=1, sec=0.4):
        """Each scene with those who are there in it."""
        ims, keep = [], self.cast
        for s in [q["id"] for q in self.scenes]:
            self.cast = self.scene_cast.get(s, keep)
            super().whole(idx, path, [s], sx, sec)
            ims.append(S.Image.open(path).convert("RGB"))
        self.cast = keep
        o = S.Image.new("RGB", (sum(i.width + 6 for i in ims) - 6, ims[0].height))
        for k, i in enumerate(ims):
            o.paste(i, (k * (i.width + 6), 0))
        o.save(path)

    def flipper_frames(self, q, n=5):
        out = []
        for k in range(n):
            A = Art(0, max(0, int(q["piv"][1]) - 56), 320, min(self.h, int(q["piv"][1]) + 56))
            A.at(q["piv"][0], q["piv"][1], 1, q["rest"] + (q["up"] - q["rest"]) * k / (n - 1))
            fin(A, q["look"], q["len"], q["curl"], 1 if cos(math.radians(q["rest"])) > 0 else -1)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out


PIV = {  # key: pivot, rest, up, look, curl
    "left": ((104, 533), 25, -27, "yellow", "skinA"), "right": ((216, 533), 155, 207, "yellow", "skinA"),
    "left2": ((30, 410), 28, -26, "red", "skinB"), "right2": ((292, 398), 152, 206, "frog", "skinB"),
    "left3": ((34, 288), 26, -30, "green", "skinB"), "right3": ((286, 288), 154, 210, "duck", "skinB"),
    "left4": ((30, 172), 26, -30, "blue", "armA"), "right4": ((290, 160), 154, 210, "orange", "armA")}
HEAD_S = 74.0
ARMS = [  # key, points out from him, thick at the root, at the end, sucker side, where its wave starts, canvas, hole
    ("left4", [(8, 206), (4, 192), (4, 174), (10, 158), (22, 157), (30, 172)], 8.2, 6.2, 1, 40, "arms", 14),
    ("right4", [(317, 198), (318, 184), (315, 162), (308, 146), (297, 146), (290, 160)], 8.2, 6.2, -1, 40, "arms", 14),
    ("left3", [(20, 386), (12, 368), (8, 344), (8, 318), (9, 292), (14, 275), (26, 274), (34, 288)], 9.4, 6.6, 1, 330, "skin", 16),
    ("right3", [(300, 376), (309, 360), (313, 338), (312, 314), (311, 290), (306, 275), (294, 274), (286, 288)], 9.4, 6.6, -1, 330, "skin", 16),
    ("left2", [(120, 632), (66, 634), (28, 616), (9, 584), (5, 540), (8, 494), (6, 452), (5, 418), (10, 397), (22, 395), (30, 410)], 11, 6.8, 1, HEAD_S, "skin", 0),
    ("right2", [(200, 632), (254, 634), (292, 616), (311, 584), (315, 540), (312, 494), (314, 450), (316, 410), (311, 386), (299, 383), (292, 398)], 11, 6.8, -1, HEAD_S, "skin", 0),
    ("left", [(132, 612), (92, 614), (64, 598), (51, 562), (50, 526), (58, 503), (74, 499), (88, 516), (104, 533)], 12.5, 7.4, 1, HEAD_S, "skin", 0),
    ("right", [(188, 612), (228, 614), (256, 598), (269, 562), (270, 526), (262, 503), (246, 499), (232, 516), (216, 533)], 12.5, 7.4, -1, HEAD_S, "skin", 0)]


# ================================================================================== displays ==
def fin_dots(d, x, y, on):
    for j, r in enumerate(("0110", "0110", "0110", "0110", "1111", "1111", "1001")):
        for k, c in enumerate(r):
            if c == "1":
                d[y + j, x + k] = 15 if on else 3
    return d


def displays():
    D = []
    X, Y = np.meshgrid(np.arange(64), np.arange(24))
    # 0 the name, on a swell
    d = K.dots()
    K.dot_text(d, 32, 2, "HANG", 15, E.F5, True)
    K.dot_text(d, 32, 10, "EIGHT", 15, E.F5, True)
    h = 20 + 1.6 * np.sin(X / 5.0)
    d[(Y >= h) & (Y < h + 1.2)] = 12
    d[Y >= h + 1.2] = 4
    D.append(d)
    # 1 the score, and eight fins
    d = K.dots()
    K.dot_text(d, 32, 1, "1,250,000", 15, E.F5, True)
    for k in range(8):
        fin_dots(d, 4 + 7 * k + k // 4, 14, k < 2)
    d[10, 3:61] = 5
    D.append(d)
    # 2 the third wave
    d = K.dots()
    K.dot_text(d, 2, 1, "THIRD", 15, E.F5)
    K.dot_text(d, 2, 9, "WAVE", 15, E.F5)
    q = np.hypot((X - 50) / 1.1, Y - 11)
    d[(q < 9.4) & (q > 6) & ((X > 45) | (Y < 8)) & (Y < 21)] = 11
    d[(q > 8.2) & (q < 9.4) & (Y < 12)] = 15
    d[(X - 36) / 8.0 + (Y - 24) / 10.0 > 0.45 - 0.02 * X + (Y < 16) * 9] = 7
    d[21:, :] = np.maximum(d[21:, :], 7)
    D.append(d)
    # 3 whose it was
    d = K.dots()
    K.dot_text(d, 32, 1, "FLOYDS", 8, E.F5, True)
    K.dot_text(d, 32, 10, "BLUE FIN", 15, E.F5, True)
    for k in range(8):
        d[20:22, 5 + 7 * k:9 + 7 * k] = 15 if k < 2 else 3
    D.append(d)
    # 4 three
    d = K.dots()
    K.dot_text(d, 32, 1, "FLIPPER 3", 15, E.F5, True)
    for k in range(8):
        fin_dots(d, 4 + 7 * k + k // 4, 13, k < 3)
    D.append(d)
    # 5 the slow puncture
    d = K.dots()
    K.dot_text(d, 4, 2, "SLOW", 15, E.F5)
    K.dot_text(d, 4, 13, "SINKER", 9, E.F5)
    for x, y, r in ((52, 18, 3.4), (55, 11, 2.2), (51, 6, 1.6), (54, 2, 1.0)):
        q = np.hypot(X - x, Y - y)
        d[(q < r + 0.5) & (q > r - 0.8)] = 13
    D.append(d)
    # 6 all of them
    d = K.dots()
    K.dot_text(d, 32, 1, "HANG EIGHT", 15, E.F5, True)
    K.dot_text(d, 4, 13, "X8", 15, E.F5)
    for k in range(8):
        fin_dots(d, 20 + 5 * k + (k // 4), 12, True)
    D.append(d)
    return D


# ================================================================================== those who come and go ==
def tip(A, pts, r0=6.8, r1=1.6, skin_="skin", under=1, s0=0.0, root=0, trim="skin", line="ink"):
    arm(A, pts, r0, r1, skin_, s0, under, 1.0, root, line, trim=trim)


def ring(A, x, line, a, k=0):
    """Where something comes through the surface."""
    A.at(x, line)
    A.put(ell(0, 0, a, 3.4 + 0.5 * k) - ell(0, 0.4, a - 2.2, 1.7 + 0.5 * k), "wall", 1.0)
    A.at(0, 0)


def whitewater(A, x0, x1, top, foot, seed=1):
    """The biggest wave of the day, from behind: a hill of glass going up the beach, white all along the top."""
    X, y = A.X, A.Y / A_
    u = (X - (x0 + x1) / 2) / ((x1 - x0) / 2)
    crest = top + 20 * np.abs(u) ** 2.4 + 5 * np.sin(X / 17 + seed) + 3 * np.sin(X / 7.3)
    base = foot + 5 * np.sin(X / 23) + 2.5 * np.sin(X / 9)
    d = (y - crest) / np.maximum(4, base - crest)
    m = (d > 0) & (d < 1) & (np.abs(u) < 1.03)
    streak = np.sin((X * 0.55 - (y - top) * 0.35 * u + 9 * S.noise(X, y * 0.5, 23, 4)) * 0.55)
    lace = S.lace(X, y * 1.5, 13, 5, 0.42)
    A.pix(m, "sea", 0.86 - 0.36 * np.clip(d, 0, 1) ** 0.8 + 0.07 * streak + 0.10 * (S.noise(X, y, 9, 2) - 0.5), 0.6)
    A.pix(m & (lace * (1.15 - 1.0 * np.abs(d - 0.30) * 2.2) > 0.62), "sea", 1.0)
    A.pix(m & (lace * (1.0 - d * 2.4) > 0.42), "wall", 1.0)
    puff = np.zeros(X.shape)
    for k in range(64):                                                        # the lip: billows
        px = x0 + (x1 - x0) * (k + 0.5) / 64
        uu = (px - (x0 + x1) / 2) / ((x1 - x0) / 2)
        c = top + 20 * abs(uu) ** 2.4 + 5 * sin(px / 17 + seed) + 3 * sin(px / 7.3)
        r = 5.0 + 6.0 * float(S.hash2(k, seed))
        cy = c + 3 - 5 * float(S.hash2(k, seed, 3))
        q = np.hypot(X - px, (y - cy) * A_) / r
        lit = 0.86 - 0.80 * np.clip(((X - px) * 0.5 + (y - cy) * 1.1) / r, -0.4, 1) + 0.12 * (S.noise(X, y, 4, k) - 0.5)
        puff = np.where(q < 1, lit, puff)
    A.pix(puff > 0, "sea2", puff, 0.6)
    for k in range(90):                                                        # and what blows off it
        px = x0 + (x1 - x0) * float(S.hash2(k, 5))
        py = top - 2 - 30 * float(S.hash2(k, 6)) ** 2 + 20 * abs((px - 160) / 160) ** 2.4
        A.pix(np.hypot(X - px, (y - py) * A_) < 0.9 + 1.5 * float(S.hash2(k, 7)), "wall", 1.0)
    rag = (d > 0.93 - 0.10 * S.noise(X, y, 7, 8)) & (d < 1) & (np.abs(u) < 1.03)
    A.pix(rag, "wall", 1.0)


def rider(A):
    """HANG EIGHT: he is on it, a fin on every arm."""
    cx, cy = 166, 180
    whitewater(A, -8, 328, 206, 294)
    A.at(172, 235, 1.0, 76)
    A.put(blob((0, -132), (18, -92), (27, -20), (25, 52), (14, 112), (0, 128), (-14, 112), (-25, 52), (-27, -20), (-18, -92)), "ink", 0, 0)
    A.at(168, 230, 1.0, 76)
    surfboard(A, 25, 128)
    A.at(0, 0)
    for x, l, r in ((40, 262, 13), (56, 267, 10), (26, 254, 12), (72, 268, 7), (16, 265, 12)):               # its tail throws foam
        A.at(x, l)
        A.put(ell(0, 0, r), "sea2", 0.72, 0, lit=0.75, fall=8, dith=0.5)
    A.at(0, 0)
    far = [([(cx - 22, cy + 22), (116, 184), (90, 174), (76, 156)], "green", 232, -1), ([(cx + 22, cy + 22), (216, 184), (242, 172), (256, 154)], "orange", -58, 1),
           ([(cx - 26, cy + 26), (108, 202), (80, 198), (58, 190)], "blue", 192, -1), ([(cx + 26, cy + 26), (224, 200), (252, 194), (274, 184)], "red", -12, 1)]
    near = [([(cx - 24, cy + 25), (124, 214), (96, 220), (70, 226)], "duck", 166, -1), ([(cx + 24, cy + 25), (208, 210), (236, 212), (262, 216)], "frog", 14, 1),
            ([(cx - 11, cy + 29), (144, 222), (126, 234), (116, 238)], "yellow", 146, -1), ([(cx + 11, cy + 29), (190, 220), (206, 230), (216, 236)], "paddle", 40, 1)]
    for pts, lk, ang, un in far:
        arm(A, pts, 11, 6.0, "skin", 20, un)
        A.at(pts[-1][0], pts[-1][1], 0.98, ang)
        fin(A, lk, FL, "skinA", 1 if cos(math.radians(ang)) > 0 else -1)
        A.at(0, 0)
    head(A, (cx, cy), 0.98, -0.06, "skin", 34)
    for pts, lk, ang, un in near:
        arm(A, pts, 12.5, 6.2, "skin", 20, un, root=8)
        A.at(pts[-1][0], pts[-1][1], 0.98, ang)
        fin(A, lk, FL, "skinA", 1 if cos(math.radians(ang)) > 0 else -1)
        A.at(0, 0)
    face(A, (cx, cy), 0.98, (1, -1), 0.06, -0.14, mouth="grin", tilt=-0.06)


def sprites(t):
    def put(name, at, fn, sc=1.0, box_=None, keep=None, **kw):
        A = Art(*(box_ or (max(0, at[0] - 90), max(0, at[1] - 100), min(320, at[0] + 90), min(640, at[1] + 100))))
        A.at(at[0], at[1], sc)
        fn(A, **kw)
        A.sprite(t, name, keep and keep(A))
    for p in ("asleep", "half", "wakes"):
        put("floyd-" + p, FLOYD, floyd, pose=p)
    for p in ("reads", "peeks", "card"):
        put("mabel-" + p, MABEL, mabel, pose=p)
    for p in ("digs", "glad"):
        put("girl-" + p, GIRL, girl, pose=p)
    put("castle", CASTLE, castle)
    put("bucket", BUCKET, bucket)
    for p in ("away", "card"):
        put("guard-" + p, GUARD, guard, pose=p)
    for p in ("calm", "half", "bare"):
        put("dutch-" + p, DUTCH, dutch, pose=p)
    for k in (0, 1):
        put("gull%d" % k, GULL, gull, k=k)
        put("crab%d" % k, CRAB, crab, snap=float(k))
        put("shoal-l%d" % k, (60, 40), lambda A, k=k: shoal(A, -1, k), box_=(0, 0, 120, 70))
        put("shoal-r%d" % k, (60, 40), lambda A, k=k: shoal(A, 1, k), box_=(0, 0, 120, 70))
        put("splash%d" % k, (40, 40), lambda A, k=k: splash(A, k), box_=(0, 0, 80, 50))
        put("ring%d" % k, (30, 12), lambda A, k=k: ring(A, 30, 12, 13 + 3 * k, k), box_=(0, 0, 60, 24))
        put("moray%d" % k, (0, 0), lambda A, k=k: moray(A, k), box_=(180, 440, 320, 540))
    for k, h in enumerate((7, 13)):                                            # a wave going through under the lens: the cut edge itself goes up
        A = Art(0, W - 24, 320, W + 4)
        q = A.Y / A_ - (W - h) - 1.6 * np.sin(A.X / 19 + k) - 0.8 * np.sin(A.X / 7)
        free = (A.X > 26) & (A.X < 292)
        m = free & (q > 0)
        A.pix(m, "sea", 0.78 + 0.05 * np.sin((A.X * 0.5 + q) * 0.5), 0.8)
        A.pix(m & (S.caustic(A.X, A.Y * 1.7, 22, 8, 2.8) > 0.5), "sea", 1.0)
        A.pix(free & (q > -2.6) & (q <= 0), "sea", 3 / 7)
        A.pix(free & (q > 0) & (q < 2.6), "wall", 1.0)
        A.sprite(t, "lift%d" % k)
    put("flop", FLOP, flipflop, 0.9)
    put("kid-licks", (160, 176), icekid)
    for p in ("agog", "hat", "card"):
        put("kid-" + p, (160, 176), icekid, pose=p)
    put("cone", (30, 30), icecream, box_=(0, 0, 60, 60))
    for k, r in enumerate((2.2, 3.4, 5.0)):
        put("bub%d" % k, (0, 0), lambda A, r=r: bubble(A, r), box_=(0, 0, 20, 20))
    # his arms, where they have no fin yet, or are up to something
    tips = {"tip-left3": ([(34, 288), (50, 296), (66, 292), (70, 281), (62, 274), (55, 280)], 6.8, 1), "tip-right3": ([(286, 288), (270, 296), (254, 292), (250, 281), (258, 274), (265, 280)], 6.8, -1),
            "tip-left2": ([(30, 410), (46, 420), (62, 418), (68, 407), (61, 399), (54, 405)], 7.0, 1), "tip-right2": ([(292, 398), (276, 408), (260, 406), (254, 395), (261, 387), (268, 393)], 7.0, -1)}
    for nm, (pts, r, un) in tips.items():
        put(nm, (0, 0), lambda A, pts=pts, r=r, un=un: tip(A, pts, r, 1.6, under=un, s0=10, root=3), box_=(0, 200, 320, 460))
    for nm, pts, un in (("tip-left4", [(30, 172), (46, 180), (60, 178), (66, 168), (59, 161), (52, 167)], 1), ("tip-right4", [(290, 160), (274, 168), (260, 166), (254, 156), (261, 149), (268, 155)], -1)):
        put(nm, (0, 0), lambda A, pts=pts, un=un: tip(A, pts, 6.4, 1.6, "arms", un, 10, 3, "sand", "sand"), box_=(0, 100, 320, 240))

    def reach(A):                                                              # sand, going for Floyd's fin
        tip(A, [(30, 172), (44, 184), (58, 196), (74, 204), (88, 203), (93, 194), (87, 188), (81, 193)], 6.4, 1.8, "arms", -1, 10, 3, "sand", "sand")
    put("reach", (0, 0), reach, box_=(0, 100, 200, 240))

    for nm, pts, un in (("den-l", [(16, 512), (34, 520), (44, 510), (40, 497), (30, 497), (31, 506)], 1), ("den-r", [(302, 540), (284, 548), (276, 537), (281, 525), (291, 527), (289, 535)], -1)):
        put(nm, (0, 0), lambda A, pts=pts, un=un: tip(A, pts, 6.6, 1.6, "skin", un, 60, 0), box_=(0, 460, 320, 600), keep=lambda A: t.behind[460:600])

    def scope(A):                                                              # one arm's end, up through the surface, having a look round
        tip(A, [(122, 326), (121, 306), (117, 282), (121, 258), (135, 249), (148, 257), (144, 269), (136, 266)], 8.0, 2.2, "skin", 1, 30)
    under_ = lambda A: np.broadcast_to((A.Y / A_ < W + 1), A.ix.shape)          # noqa: E731
    put("scope", (0, 0), scope, box_=(100, 230, 200, 340), keep=under_)

    def scope2(A):                                                             # and what is under it, going down out of sight
        arm(A, [(121, 306), (123, 328), (117, 350), (102, 372), (78, 392), (54, 406), (34, 416)], 8.0, 9.0, "skin", 44, -1)
    put("scope-below", (0, 0), scope2, box_=(0, 300, 200, 440), keep=lambda A: ~under_(A))

    def tug(A):                                                                # Dutch, from below
        tip(A, [(30, 410), (56, 424), (92, 424), (126, 410), (148, 390), (160, 371), (172, 362), (182, 368), (177, 377), (170, 373)], 7.0, 2.4, "skin", 1, 10, 3)
    put("tug", (0, 0), tug, box_=(0, 320, 240, 460))

    def shop1(A):                                                              # night: two of them are out
        tip(A, [(150, 316), (158, 286), (142, 252), (158, 214), (200, 190), (228, 160), (226, 124), (246, 104), (262, 84), (258, 64), (250, 66)], 9.5, 2.6, "skin", -1, 0)

    def shop2(A):
        pts = [(96, 318), (90, 288), (112, 258), (98, 224), (108, 186), (98, 152), (112, 128)]
        arm(A, pts, 9.0, 5.2, "skin", 30, 1)
        A.at(112, 128, 0.9, -70)
        fin(A, "paddle", FL, "skinB", 1)
        A.at(0, 0)
    put("shop1", (0, 0), shop1, box_=(80, 40, 320, 340), keep=under_)
    put("shop2", (0, 0), shop2, box_=(40, 60, 200, 340), keep=under_)
    A = Art(0, 80, 320, 330)
    rider(A)
    A.sprite(t, "rider")
    for nm, kw in dict(calm=dict(gaze=(0, -4), lid=0.28), left=dict(gaze=(-6, -4), lid=0.26), right=dict(gaze=(6, -4), lid=0.26), up=dict(gaze=(0, -7), lid=0.10, slant=-0.05, mouth="o"),
                       sly=dict(gaze=(-6, -3), lid=0.40, slant=0.30, lids="dark", mouth="smile"), blush=dict(gaze=(-4, 4), lid=0.36, slant=-0.22, lids="pink", mouth="smile", low=0.12),
                       fright=dict(gaze=(0, -7), lid=-0.05, slant=-0.12, lids="white", mouth="o", small=0.62), sleep=dict(gaze=(0, 0), lid=0.66, slant=-0.05),
                       wink=dict(gaze=(3, -2), lid=0.24, mouth="smile", eyes=(1, 0)), aim=dict(gaze=(5, -6), lid=0.44, lid2=0.12, slant=0.05, mouth="tongue")).items():
        put("face-" + nm, (HX, HY), lambda A, kw=kw: face(A, **kw))
    t.cast = ["castle", "bucket", "girl-digs", "gull0", "floyd-asleep", "mabel-reads", "guard-away", "crab0", "flop", "dutch-calm", "moray0", "face-calm", ("shoal-l0", 35, 330)]
    t.scene_cast = {"high": [[c, 0, 0] for c in ("castle", "bucket", "girl-glad", "gull1", "floyd-half", "mabel-peeks", "guard-away", "crab1", "dutch-half", "moray1", "face-aim")],
                    "gold": [[c, 0, 0] for c in ("castle", "gull0", "floyd-wakes", "mabel-reads", "guard-away", "crab0", "dutch-bare", "moray0", "face-blush")],
                    "moon": [[c, 0, 0] for c in ("castle", "shop1", "shop2", "moray0", "face-sly")]}


# =========================================================================================== the story ==
EN, EMS = 54, 60                                                              # a wave as an event: 3.24 s


def surge(scene, amp, start=0.55, up=0.95, down=1.7):
    """reach() for tide_frames: one wave, from the cut to the top of its run and back."""
    L = TIDES[scene][0]

    def fn(f):
        s = f * EMS / 1000
        if s < start:
            return L + 3, False
        k = (s - start) / up
        if k < 1:
            return L + 3 - (amp + 3) * sin(math.pi / 2 * k), True
        return L + 3 - (amp + 3) * (0.5 + 0.5 * cos(math.pi * min(1, (s - start - up) / down))), False

    def sw(f):
        s = f * EMS / 1000
        return [(322 - (322 - L) * s / start, 1.0)] if s < start else []
    fn.sw = sw
    return fn


def riding(x, reach, t0, t1, ahead=3.0, behind=11.0, lead=(), floor=W - 6, drift=0.0):
    """The way a ball in the wash goes, out of the very numbers that paint it: at the front as it runs up, left where it
    turned, then down again in the water that drains."""
    pts, y = [tuple(p) for p in lead], None
    s = t0
    while s <= t1 + 1e-6:
        e, up = reach(int(round(s * 1000 / EMS)))[:2]
        xx = x + drift * (s - t0)
        col = np.arange(90, 330, 1.0)
        c = shore(np.full(col.shape, xx, np.float32), (col * A_).astype(np.float32))
        edge = float(np.interp(e, np.maximum.accumulate(c), col))
        want = edge + ahead if up else edge + behind
        y = want if y is None else min(y, want) if up else max(y, want)
        y = min(y, floor)
        pts.append((round(xx + 2.5 * sin(s * 3.1), 1), round(y, 1), round(s, 2)))
        s += 0.12
    return pts


def march(names, pts, loop, step=0.15, ox=0, oy=0):
    """A thing that moves along [(dx, dy, sec) ...] while its poses take turns: cast entries."""
    out, k = [], 0
    while k * step < loop - 1e-6:
        a = k * step
        q = [p for p in pts if p[2] <= a + 1e-6][-1]
        n = next((p for p in pts if p[2] > a + 1e-6), q)
        f = 0 if n is q else (a - q[2]) / (n[2] - q[2])
        out.append((names[k % len(names)], round(q[0] + (n[0] - q[0]) * f + ox), round(q[1] + (n[1] - q[1]) * f + oy), round(a, 3), round(min(loop, a + step), 3)))
        k += 1
    return out


def bubbles(path, every=0.2, life=2.1):
    """The slow puncture: what comes out of the ball as it goes along a path, and goes straight up."""
    out, loop, k = [], path[-1][2], 0
    pos = lambda s: [np.interp(s, [p[2] for p in path], [p[i] for p in path]) for i in (0, 1)]      # noqa: E731
    while k * every < loop:
        t0 = k * every
        x, y = pos(t0)
        for j in range(int(life / 0.15)):
            yy = y - 10 - 2.7 * j
            if yy > W + 6 and t0 + 0.15 * j < loop:
                out.append(("bub%d" % ((k * 2) % 3), round(x - 10 + 4 * sin(k * 2.4) + 2 * sin(j + k)), round(yy - 8), round(t0 + 0.15 * j, 2), round(t0 + 0.15 * j + 0.15, 2)))
        k += 1
    return out


UP6 = ["left2", "right2", "left3", "right3", "left4", "right4"]


def story(t):
    F = ["face-calm"]
    SH = ["shoal-l0"]
    n = 2.4
    t.panel("Eight feet, two fins", "Ocho has watched the surfers for years. He has eight feet and two fins, and those two are your flippers.", 430, sec=0.55, trail=3, led=1,
            ball=[(196, 498, 0), (170, 520, 0.5), (146, 545, 0.8), (150, 506, 1.2), (200, 500, 1.7), (196, 498, n)], hide=UP6 + F, cast=[("face-calm", 0, 0, 0, 1.0), ("face-left", 0, 0, 1.0, n), ("den-l", 0, 0), ("den-r", 0, 0)])
    t.panel("They are all up there", "The other six are on the beach, on somebody's feet. He knows. He has been looking.", 193, sec=3.3, led=0,
            ball=[(90, 306, 0), (91, 303, 1.2), (90, 306, 2.4)], hide=UP6 + SH, cast=[("scope-below", 0, 0), ("scope", 0, 0), ("ring0", 91, 298, 0, 1.2), ("ring1", 91, 298, 1.2, 2.5), ("tip-left3", 0, 0), ("tip-left2", 0, 0), ("tip-right3", 0, 0), ("tip-right2", 0, 0)]
            + march(["shoal-r0", "shoal-r1"], [(180, 368, 0), (200, 362, 2.4)], 2.4, 0.3))
    small = surge("morning", 60)
    t.panel("Catch one", "Kick the ball up to the surface as a wave comes in. Too early and it bobs there. Too late and it sinks.", 201, event="wave", sec=0.80, trail=3, led=2, up=("left3",),
            ball=riding(112, small, 0.60, 2.7, ahead=10, drift=8, lead=[(70, 352, 0), (76, 322, 0.18), (92, 296, 0.40)]), hide=["left2", "right2", "right3", "left4", "right4", "crab0", "flop", "dutch-calm"] + SH,
            cast=[("lift0", 0, 0, 0.10, 0.25), ("lift1", 0, 0, 0.25, 0.65), ("lift0", 0, 0, 0.65, 0.95), ("splash0", 52, 264, 0.10, 0.34), ("splash1", 52, 264, 0.34, 0.7), ("tip-right3", 0, 0), ("tip-right2", 0, 0)]
            + march(["shoal-r0", "shoal-r1"], [(120, 306, 0), (160, 318, 2.7)], 2.7, 0.3) + march(["bub1"], [(66, 344, 0), (70, 304, 2.7)], 2.7, 0.3) + march(["bub0"], [(76, 336, 0), (82, 306, 2.0)], 2.0, 0.2))
    big = surge("high", 122)
    t.panel("It takes you up", "Two small ones, then a big one. It carries the ball up the sand, in among the towels, and back down again.", 94, scene="high", event="big", sec=1.02, trail=4, led=2,
            ball=riding(150, big, 0.55, 2.95, ahead=11, drift=-1), hide=["left4", "right4", "girl-digs", "mabel-reads", "crab0"],
            cast=[("girl-glad", 0, 0), ("mabel-reads", 0, 0, 0, 1.1), ("mabel-peeks", 0, 0, 1.1, 3.3)])
    t.panel("Nobody is looking", "An arm the colour of sand, a man who is fast asleep. This is how you win a fin.", 80, sec=2.6, led=3, ball=[(164, 236, 0), (160, 228, 0.9), (164, 236, 1.8)],
            hide=["left4", "right4", "floyd-asleep"], cast=[("floyd-asleep", 0, 0, 0, 0.7), ("floyd-half", 0, 0, 0.7, 2.0), ("reach", 0, 0), ("tip-right4", 0, 0)])
    t.panel("Now you have three", "He pulls it on, and from now on there is another flipper there, on your left key. Somebody noticed.", 80, event="flash", sec=0.63, trail=1, led=4, up=("left4",),
            ball=[(60, 160, 0), (84, 136, 0.2), (146, 132, 0.45), (206, 130, 0.7), (222, 150, 1.1), (166, 196, 1.6), (90, 204, 2.1), (52, 178, 2.4)], hide=["right4", "floyd-asleep"],
            cast=[("floyd-wakes", 0, 0), ("kid-agog", 0, -6, 0, 1.0), ("kid-hat", 0, -6, 1.0, 2.7), ("cone", 134, 118, 0, 0.35), ("cone", 119, 98, 0.35, 0.8), ("cone", 134, 112, 0.8, 1.0), ("tip-right4", 0, 0)])
    fall = [(134, 312, 0), (130, 334, 0.7), (136, 358, 1.5), (128, 380, 2.3), (124, 398, 3.0)]
    t.panel("Then it sinks", "Sooner or later it goes under, and everything slows down: a slow puncture, time to aim, and Dutch's foot.", 233, sec=1.65, trail=0, led=5,
            ball=fall, scene="gold", hide=["left2", "right2", "right3", "dutch-calm"] + SH, cast=[("dutch-half", 0, 0), ("tug", 0, 0), ("tip-right2", 0, 0), ("tip-right3", 0, 0)]
            + bubbles(fall)
            + march(["shoal-l0", "shoal-l1"], [(196, 384, 0), (176, 380, 3.0)], 3.0, 0.3))
    ride = [("rider", 0, round(8 - 6 * sin(k * 0.45)), 0.15 * k, 0.15 * k + 0.15) for k in range(18)]
    t.panel("Hang eight", "All eight, and the board, and the biggest wave of the day. For forty seconds every flipper is a foot on it.", 72, scene="high", event="eight", sec=0.9, trail=4, led=6,
            ball=[(62, 140, 0), (104, 92, 0.4), (190, 92, 0.9), (222, 96, 1.2), (256, 122, 1.45), (278, 148, 1.6), (240, 108, 1.9), (150, 92, 2.2), (92, 112, 2.5), (62, 140, 2.7)],
            hide=UP6 + ["girl-digs", "castle", "bucket", "guard-away", "mabel-reads", "floyd-asleep", "crab0", "gull0", "flop", "dutch-calm"],
            cast=[("guard-card", 0, 0), ("mabel-card", 0, 0), ("floyd-wakes", 0, 0), ("kid-card", 46, -44)] + ride)
    t.thumb = 1
    for nm, y in (("The beach", 60), ("The waterline", 206), ("The blue", 300), ("The den", 430)):
        t.view(nm, y)


def scenes(t):
    base = [tuple(c) for c in E.TABLE]
    for sid, label, note, st in (("morning", "Morning", "Everybody is out. Small, small, big.", "calm"), ("high", "High tide", "Noon. The third wave goes right up among the towels.", "calm"),
                                 ("gold", "Gold", "The last good hour, and he has nearly all of them.", "rings"), ("moon", "Moonlight", "Nobody about. His arms go shopping.", "night")):
        runs = dict(beach=(tide_frames(sid, EDGE), MS if sid != "moon" else 110), beach2=(tide_frames(sid, EDGE2), MS if sid != "moon" else 110))
        if sid == "moon":                                                      # nobody is there to throw a shadow
            for k in ("beach", "beach2"):
                for fr in runs[k][0]:
                    for i in range(0, len(fr), 4):
                        fr[i] = K.lerp(fr[i], fr[i + 1], 0.8)
        runs["skin"] = (skin_frames(st, NP, TONES), dict(calm=130, hunt=70, rings=80, night=120)[st])
        runs["head"] = (skin_frames(st, NH, HTONES), runs["skin"][1])
        runs["arms"] = (skin_frames("sand" if sid in ("morning", "high") else st, NS, TONES), 130)
        for nm, r in t.runs.items():
            if nm not in runs:
                runs[nm] = ([[mood(sid, c) for c in q] for q in r["frames"]] if r["kind"] != "lamp" else r["frames"], r["ms"])
        art = [mood(sid, c) for c in base]
        art[0] = (0, 0, 0)
        t.scene(sid, label, note, runs=runs, art=art, art_low=[mood(sid, c) for c in t.low_art])


def events(t):
    def wave(scene, amp):
        r = surge(scene, amp)
        return {k: (tide_frames(scene, e, EN, r), EMS) for k, e in (("beach", EDGE), ("beach2", EDGE2))}
    t.event("wave", "A small wave", wave("morning", 60), "Enough to put a ball on the sand.")
    t.event("big", "The third wave", wave("high", 122), "All the way up to the towels.")
    t.event("eight", "The biggest wave of the day", wave("high", 150), "The one he has been waiting for.")
    up = skin_frames("flash", NS, TONES)
    sand = skin_frames("sand", NS, TONES)
    t.event("flash", "An arm gives itself away", {"arms": ([up[k % 18] if (k > 5 or k % 2) else [K.lerp(c, (255, 255, 230), 0.6) for c in up[k]] for k in range(26)] + [[K.lerp(a, b, k / 6) for a, b in zip(up[0], sand[0])] for k in range(6)], 90)},
            "Orange for as long as it moves. Then it is sand.")
    for eid, st, label, note in (("blush", "blush", "He blushes", "Somebody looked at him."), ("hunt", "hunt", "He means it", "Stripes run out along every arm, toward the thing worth hitting."), ("fright", "white", "He goes white", "The ball is going down the middle.")):
        t.event(eid, label, {"skin": (skin_frames(st, NP, TONES) * 2, 60), "head": (skin_frames(st, NH, HTONES) * 2, 60)}, note)
    ln = t.runs["line"]["frames"]
    un = t.runs["under"]["frames"]
    t.event("splash", "Through the surface", {"line": ([[K.lerp(c, (255, 255, 255), a) for c in ln[k % 10]] for k, a in enumerate((1, .8, .9, .6, .7, .4, .2))], 70),
                                              "under": ([[K.lerp(c, (235, 255, 246), a) for c in un[k % 8]] for k, a in enumerate((.5, .35, .2, .1))], 80)}, "And everything slows down.")


def demo(t):
    """The loop: fin, surface, wave, beach, back down, slow through the water, fin."""
    big = surge("morning", 92)
    # the table's own third wave breaks 4.32 s into its 6.48 s; meet it there
    def tide(f):
        return front("morning", f * EMS / MS)
    p = [(150, 440, 0), (142, 500, 0.9), (138, 543, 1.3), (150, 500, 1.55), (196, 420, 2.0), (214, 366, 2.3), (160, 330, 2.75), (96, 300, 3.3), (88, 303, 3.9)]
    ride = riding(146, tide, 4.44, 8.4, drift=-2, behind=8)
    p += [(120, 305, 4.2)] + ride
    x, y, s = p[-1]
    p += [(130, 330, s + 0.8), (140, 362, s + 1.8), (134, 396, s + 2.8), (146, 430, s + 3.8), (150, 440, s + 4.1)]
    t.ball(p)
    t.flips = [(1.3, "left"), (2.3, "right2"), (3.3, "left3")]


def build(out):
    t = Beach(NAME, COMMON, TOP, LOW, height=640, led=[(10, 22, 30), (150, 255, 224)])
    t.title = "HANG EIGHT"
    t.ball_edge = True
    t.ball_hues = [(255, 252, 240), (238, 40, 60), (255, 214, 30), (40, 80, 214)]
    t.prints = [(150, 108, 9, 1.75), (226, 188, 6, 2.6), (72, 206, 6, 0.5)]
    P = Art(0, 0, 320, 640)
    # his skins first: everything of his names their colours
    for nm, n, tones, st, z in (("skin", NP, TONES, "calm", None), ("arms", NS, TONES, "sand", "top"), ("head", NH, HTONES, "calm", "low")):
        t.zone = z
        SKIN[nm] = (t.run(nm, n * (len(tones) + 1), skin_frames(st, n, tones), 130), n)
    t.zone = None
    t.zone = "top"
    rw = [(255, 70, 66), (232, 44, 54), (196, 24, 46), (255, 255, 255), (244, 246, 250), (212, 222, 236)]
    t.umb0 = t.run("umb", 6, K.rotate(rw), 260)
    LS = [(255, 120, 170), (255, 220, 90), (120, 240, 220)]
    t.shell0 = t.lamprun("shells", 3, LS, [K.lerp((150, 110, 110), c, 0.35) for c in LS], [[1.0 if (f // 2) % 3 == k else 0.2 for k in range(3)] for f in range(6)], 200)
    t.zone = "low"
    FC = [(255, 206, 40), (255, 206, 40), (240, 52, 60), (150, 170, 200), (70, 210, 110), (255, 250, 230), (60, 140, 255), (255, 130, 50)]
    t.fins0 = t.lamprun("fins", 8, FC, [K.lerp((40, 26, 30), c, 0.16) for c in FC], [[1.0 if k < 2 or (k == 2 and f % 2) else 0.0 for k in range(8)] for f in range(2)], 420)
    t.zone = None
    s0, a0 = SKIN["skin"][0], SKIN["arms"][0]
    RUNR.update(skinA=np.array([s0 + 8, s0 + 9, s0 + 10]), skinB=np.array([s0 + 12, s0 + 13, s0 + 14]), armA=np.array([a0 + 12, a0 + 13, a0 + 14]))
    promenade(P)
    shopboard(P)
    deep(P)
    P.touch[:] = False
    P.touch[:82] = True
    P.touch[82:96] = P.ix[82:96] > 0
    reef(P)
    groyne(P)
    rocks(P)
    log(P, [(-4, 104), (12, 110), (16, 130), (6, 148)], 5.5, 4.0, 2)
    for x, l, n, h in ((14, 108, 8, 17), (300, 106, 7, 16), (284, 102, 6, 12)):
        dunegrass(P, x, l, n, h, x)
    den(P)
    for x, l, r, lo in ((16, 384, 11, 0), (303, 374, 11, 0)):
        hole(P, x, l, r, "pink" if not lo else "viol")
    for x, l, r in ((9, 203, 9), (317, 194, 9)):
        hole(P, x, l, r, "rock")
    coral_fan(P, 30, 346, 30, "pink", 0.4, 3, 0.4)
    coral_fan(P, 291, 344, 28, "red", 0.75, 7, -0.5)
    coral_fan(P, 296, 440, 30, "orange", 0.6, 4, -0.4)
    coral_fan(P, 24, 470, 34, "coral", 0.6, 1, 0.3)
    sponge(P, 26, 452, "yellow", 3, 22, 4)
    brain(P, 26, 560, 16, "orange", 0.55, 2)
    brain(P, 296, 560, 17, "coral", 0.5, 3)
    coral_fan(P, 250, 594, 30, "viol", 0.7, 5, 0.1)
    coral_fan(P, 74, 596, 26, "orange", 0.7, 9, -0.2)
    telly(P)
    for k, pts, r0, r1, un, w0, sk, ho in ARMS:
        arm(P, pts, r0, r1, sk, w0, un, line="sand" if sk == "arms" else "ink", trim="sand" if sk == "arms" else "skin", hole=ho)
    z = P.ix[200:] >= T.BANK                                                   # the arms on the sand stop at their holes
    z[224:] = False
    P.ix[200:][z] = 1
    head(P)
    P.at(50, 470, 0.84)
    P.put(blob((-56, 16), (-30, 10), (6, 12), (30, 17), (16, 24), (-20, 30), (-56, 34)), "reeflow", 0.62, 1.3, lit=0.4, fall=6)
    clam(P)
    P.at(0, 0)
    umbrellas(t, P)
    chair(P)
    for f, at in ((floyd, FLOYD), (mabel, MABEL), (girl, GIRL), (castle, CASTLE), (bucket, BUCKET), (crab, CRAB)):
        A = Art(0, 0, 320, 640).at(*at)
        f(A)
        P.sh |= A.sh & ~(A.ix > 0)
    P.sh[205:] = False                                                         # below that the sea comes over it
    for x, l, k, a in ((88, 104, 0, -100), (214, 126, 1, -80), (150, 176, 2, -95)):
        lampshell(P, x, l, 7.0, t.shell0 + k, a)
    finboard(P, t.fins0)
    solid = P.touch.copy()
    edge = meniscus(t, P, solid)
    # onto the table
    keep = t.lab.copy()
    t.lab[:] = np.where(P.ix >= 96, P.ix, 0)
    t.lab[keep > 0] = keep[keep > 0]
    art = np.where(P.ix >= 96, 1, P.ix)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    dd = displays()
    t.display(96, 18, dd, 900)
    t.display(96, D2, dd, 900)
    solid |= t.lab > 0
    beach(t, P, solid | edge)
    underlight(t, solid)
    t.flippers = [dict(key=k, piv=p, len=FL, rest=a, up=b, r0=6, r1=6, look=lk, curl=cu) for k, (p, a, b, lk, cu) in PIV.items()]
    t.behind = ~((P.touch) & ((P.X < 24) | (P.X > 296)))                      # what comes out from behind his arms and the reef
    sprites(t)
    scenes(t)
    events(t)
    story(t)
    demo(t)
    return t, P


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t, P = build(out)
    idx = t.save(out)
    if t.panels:
        t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    if t.scenes:
        t.whole(idx, os.path.join(out, NAME + "-whole.png"))
    return t, idx


if __name__ == "__main__":
    main()
