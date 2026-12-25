#!/usr/bin/env python3
"""PASS THE SPROUTS (a PLANNING picture, no asset pipeline). FLOPPY-FLIPPER-CHRISTMAS.md, section 9.

    OPENBLAS_NUM_THREADS=1 python3 sprouts.py [outdir]

Christmas dinner from straight above. HOW IT IS PAINTED: every still thing by class Art, straight into palette indices, one ramp
a material (../surf/overunder.py's way). Every guest is a sprite with states: the top of a paper crown (busy, safe), a face
turned up (watching, not safe), and what the face does next. What moves:
  candle   the flames, compiled            pool     candlelight on oak and linen       pglow   the same light, blue, round the pudding
  gravy    the river down the runner       pudding  brandy, burning                    glint   light along the silver
  lights   the bulbs on the table's edge   fire, hearth, tree, snore  the head         foil, mat, string2, plate  your place
Places are (world x, world line); inside a figure they are TRUE units from its own origin.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmaskit as X_  # noqa: E402

S, K, E, C, T = X_.S, X_.K, X_.E, X_.C, X_.T
TAU, sin, cos, A_ = math.tau, math.sin, math.cos, E.ASPECT
NAME = "sprouts"
E.F5.setdefault("J", "00111/00010/00010/00010/00010/10010/01100")
E.F5.setdefault("!", "1/1/1/1/1/0/1")
E.F5.setdefault("?", "01110/10001/00001/00110/00100/00000/00100")
E.F5.setdefault(".", "0/0/0/0/0/0/1")
E.F5.setdefault("'", "1/1/0/0/0/0/0")
E.F5.setdefault("+", "00000/00100/00100/11111/00100/00100/00000")

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(22, 10, 18)]),
          ("wall", [(66, 68, 96), (128, 136, 164), (194, 204, 222), (255, 255, 255)]),
          ("oak", [(26, 12, 14), (44, 21, 19), (68, 33, 23), (98, 50, 29), (134, 74, 38), (176, 108, 56)]),
          ("cloth", [(84, 8, 28), (122, 13, 34), (160, 22, 42), (196, 42, 54)]),
          ("red", [(118, 10, 34), (216, 30, 44), (255, 112, 88)]),
          ("green", [(10, 42, 36), (22, 90, 54), (70, 148, 58), (164, 210, 92)]),
          ("gold", [(118, 62, 18), (200, 126, 28), (250, 194, 60), (255, 242, 168)]),
          ("skin", [(142, 66, 56), (210, 126, 90), (246, 182, 136), (255, 222, 190)]),
          ("goose", [(96, 36, 14), (164, 74, 22), (218, 130, 46), (250, 194, 104)]),
          ("cream", [(204, 172, 124), (238, 216, 168), (255, 246, 218)]),
          ("blue", [(20, 26, 66), (40, 68, 134), (84, 140, 210), (172, 216, 252)]),
          ("plum", [(56, 20, 56), (122, 44, 104), (212, 106, 164)]),
          ("fur", [(32, 28, 48), (62, 58, 88)]),
          ("pink", [(244, 142, 152)])]
TOP = [("brick", [(38, 16, 20), (78, 32, 28), (120, 54, 40), (160, 84, 60)]),
       ("stone", [(52, 46, 58), (90, 82, 90), (138, 128, 126)]),
       ("fir", [(6, 26, 30), (12, 50, 46), (24, 84, 62), (54, 124, 78)]),
       ("moon", [(18, 24, 54), (36, 48, 92), (76, 98, 156)]),
       ("vel", [(22, 58, 50), (36, 96, 74)])]
LOW = [("mat", [(92, 62, 28), (142, 104, 46), (190, 150, 74), (226, 194, 118)]),
       ("knit", [(18, 60, 74), (26, 104, 112), (72, 164, 156)]),
       ("wick", [(84, 44, 20), (150, 92, 40), (206, 146, 74)]),
       ("china", [(150, 156, 190), (214, 220, 236)]),
       ("moonl", [(20, 24, 50), (40, 50, 92)])]
MIX = {"ging": [("goose", 2)],
       "white": [("wall", 1), ("wall", 2), ("wall", 3)],
       "linen": [("cream", 0), ("cream", 1), ("cream", 2), ("wall", 3)],
       "silver": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "steel": [("ink", 0), ("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "brown": [("oak", 3), ("skin", 0), ("skin", 1), ("skin", 2)],
       "brass": [("oak", 2), ("gold", 0), ("gold", 1), ("gold", 2), ("gold", 3)],
       "hairbr": [("ink", 0), ("oak", 1), ("oak", 2), ("oak", 3)],
       "hairbl": [("gold", 0), ("goose", 2), ("gold", 2)],
       "hairgi": [("goose", 0), ("goose", 1), ("goose", 2), ("goose", 3)],
       "black2": [("ink", 0), ("fur", 0), ("fur", 1), ("wall", 0)],
       "bake": [("goose", 0), ("goose", 1), ("goose", 2), ("goose", 3), ("cream", 2)],
       "pudd": [("ink", 0), ("oak", 0), ("oak", 1), ("oak", 2), ("oak", 3)],
       "mash": [("goose", 2), ("goose", 3), ("cream", 1), ("cream", 2)],
       "gravyr": [("oak", 1), ("goose", 0), ("goose", 1), ("goose", 2)],
       "blush": [("skin", 1), ("pink", 0)],
       "wine": [("plum", 0), ("red", 0), ("red", 1), ("pink", 0)],
       "lilac": [("plum", 1), ("plum", 2), ("pink", 0)],
       "crred": [("red", 0), ("red", 1), ("red", 2)],
       "crgold": [("gold", 1), ("gold", 2), ("gold", 3)],
       "crgreen": [("green", 1), ("green", 2), ("green", 3)],
       "crblue": [("blue", 1), ("blue", 2), ("blue", 3)],
       "crplum": [("plum", 1), ("plum", 2), ("pink", 0)],
       "sprout": [("green", 0), ("green", 1), ("green", 2), ("green", 3)],
       "must": [("gold", 0), ("goose", 2), ("gold", 2)],
       "santa": [("cloth", 0), ("red", 0), ("cloth", 3), ("red", 1), ("red", 2)],
       "rose": [("skin", 0), ("skin", 1), ("skin", 2), ("skin", 3)],
       "floor": [("ink", 0), ("oak", 0), ("oak", 1), ("oak", 2)]}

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



# ================================================================================================ the light ==
LEFT, RIGHT = 34, 286                                                         # the table's edges
CANDLES = [(80, 126), (240, 126), (160, 219), (50, 476)]
GOOSE, PUD, MASH = (160, 275), (208, 380), (118, 378)
D1, D2 = 142, 446                                                             # the displays' lines


def light(X, Y):
    """How bright a thing lying at (X, Y true) is, 0..1: the candles, the fire, a lamp somewhere over your place."""
    L = 0.10 + 0.55 * np.exp(-np.clip(Y - 40, 0, 999) / 42) * np.exp(-((X - 160) / 150) ** 2)
    for x, l in CANDLES:
        d2 = (X - x) ** 2 + (Y - l * A_) ** 2
        L = L + 0.42 * np.exp(-d2 / 44 ** 2) + 0.20 * np.exp(-d2 / 100 ** 2)
    L = L + 0.42 * np.exp(-((X - 160) / 105) ** 2 - ((Y - 560 * A_) / 80) ** 2) + 0.26 * np.exp(-((X - 160) / 90) ** 2 - ((Y - 330 * A_) / 120) ** 2)
    return L * (1 - 0.35 * np.clip((np.abs(X - 160) - 90) / 60, 0, 1))


def oak(X, Y):
    """0..1: wide dark boards, along the table, with grain, cathedrals, knots, a bright arris at every joint."""
    w = 42.0
    u = (X - LEFT) / w
    k = np.floor(u)
    f = u - k
    h = S.hash2(k, 0 * k, 3)
    yy = Y + 400 * h
    bend = 5.0 * (S.fnoise(X * 0.6 + 50 * h, yy * 0.05, 5, 4) - 0.5)
    ring = 0.5 + 0.5 * np.sin(((f - 0.5) * (5 + 6 * h) + 2.2 * bend + ((f - 0.5) ** 2) * 14 * np.sin(yy / 90)) * TAU * 0.55)
    fine = S.noise(X * 2.2, yy * 0.10, 3, 6)
    v = 0.42 + 0.24 * (ring - 0.5) + 0.30 * (fine - 0.5) + 0.16 * (h - 0.5)
    for kx, ky, r in ((97, 250, 4), (222, 330, 5), (102, 512, 5), (226, 150, 4), (228, 580, 4), (92, 640, 4)):      # knots
        d = np.hypot(X - kx, (Y - ky) * 0.62)
        v = np.where(d < r * 3, v + 0.22 * np.sin(d * 1.9) * np.clip(1 - d / (3 * r), 0, 1) - 0.28 * (d < r * 0.6), v)
    v = v + 0.22 * np.exp(-((f - 0.045) / 0.02) ** 2)
    return np.where((f < 0.022) | (f > 0.985), -0.5, v)


def table_tone(X, Y):
    return np.clip(0.13 + 0.60 * oak(X, Y) * (0.45 + 1.2 * light(X, Y)) + 0.30 * light(X, Y), 0, 1)


RT = 46.0                                                                     # the top corners' radius
TOP_Y = 90


def table_d(X, Y):
    return E.sd_box(X, Y, LEFT + RT, TOP_Y * A_ + RT, RIGHT - RT, 900) - RT


# =========================================================================================== the room ==
def floor(P):
    X, Y = P.X, P.Y
    w = 23.0
    k = np.floor(Y / w)
    f = Y / w - k
    h = S.hash2(k, 0 * k, 8)
    jx = (X + 97 * h) / 118.0
    j = jx - np.floor(jx)
    g = 0.38 + 0.45 * (S.fnoise(X * 0.10 + 60 * h, Y * 2.0, 4, 5) - 0.5) + 0.25 * (S.hash2(k, np.floor(jx), 2) - 0.5)
    g = np.where((f < 0.05) | (j < 0.012), -0.4, g + 0.14 * np.exp(-((f - 0.10) / 0.04) ** 2))
    glow = np.exp(-np.clip(Y - 20, 0, 999) / 60)
    P.pix(np.ones(X.shape, bool), "oak", np.clip(0.02 + 0.44 * g + 0.40 * glow * (0.3 + g), 0, 0.8), 0.8, touch=False)
    # moonlight through the window behind you: panes of it, lying across the boards
    for zone, rp, y0, y1 in (("top", "moon", 100, 196), ("low", "moonl", 520, 640)):
        for side in (0, 1):
            xx = X if not side else 320 - X
            q = (Y / A_ - xx * 0.5)
            pane = ((q % 34) > 4) & (np.abs((xx - 14) % 17 - 1) > 1.2)
            m = pane & (Y / A_ > y0) & (Y / A_ < y1) & (xx < 36) & (side == 0)
            P.pix(m, rp, np.clip(0.25 + 0.9 * g, 0, 1), 0.6, touch=False)


def hearth(P):
    """The hearth from above: a brick floor, an iron basket of logs, a brass fender; what burns on it comes later."""
    X, Y = P.X, P.Y
    y = Y / A_
    m = y < 40
    k = np.floor((y - 0) / 8.0)
    f = (y / 8.0) - k
    bx = (X + 9 * (k % 2)) / 18.0
    g = bx - np.floor(bx)
    v = 0.30 + 0.35 * S.hash2(k, np.floor(bx), 4) + 0.25 * np.exp(-((X - 160) / 110) ** 2)
    m &= (X > 34) & (X < 262)
    P.pix(m, "brick", np.where((f < 0.14) | (g < 0.07), 0.0, v), 0.7)
    P.pix(m & (y > 37), "ink", 0)
    P.at(0, 0)
    P.put(box(34, 34 * A_, 262, 39 * A_, 2), "brass", lambda X, Y: 0.45 + 0.35 * np.sin(X * 0.35) * (np.abs(Y - 36.5 * A_) < 1.6) + 0.2 * np.exp(-((X - 160) / 60) ** 2), 1.0, lit=0.5, fall=2)
    P.put(ell(148, 14, 78, 22), "ink", 0, 0, clip=None)


def logs(P):
    """Three of them, alight along the edges."""
    P.at(0, 0)
    for a, b, r in (((92, 23), (150, 27), 5.0), ((218, 22), (164, 29), 5.0), ((84, 31), (232, 32), 4.6)):
        a, b = (a[0], a[1] * A_), (b[0], b[1] * A_)
        P.put(taper(a, b, r, r), "pudd", lambda X, Y: 0.30 + 0.5 * (S.noise(X * 0.4, Y * 2, 3, 3) - 0.5), 0.8, lit=0.3, fall=3)
        P.put(taper((a[0], a[1] - r + 0.8), (b[0], b[1] - r + 0.8), 0.9, 0.9), "crred", 0.6, mask=lambda X, Y: S.noise(X, Y, 5, 2) > 0.35)
        for e in (a, b):
            P.put(ell(e[0], e[1], r * 0.7, r), "goose", 0.40, 0.8, lit=0.3)
            P.put(ell(e[0], e[1], r * 0.32, r * 0.5), "goose", 0.0)


def garland(P, pts, seed=1, r=4.2):
    """Fir along the table's edge: a dark rope of needles with light tips."""
    d = 0
    q = curve(pts, 10, False)
    n = 0
    for (x0, l0), (x1, l1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, (l1 - l0) * A_)
        m = max(1, int(L / 2.0))
        for i in range(m):
            f = i / m
            x, y = x0 + (x1 - x0) * f, (l0 + (l1 - l0) * f) * A_
            a = math.atan2((l1 - l0) * A_, x1 - x0)
            for s in (-1, 1):
                h = float(S.hash2(n, s, seed))
                b = a + s * (0.7 + 0.5 * h)
                P.put(taper((x, y), (x + (r + 3 * h) * cos(b), y + (r + 3 * h) * sin(b)), 1.1, 0.4), "green", [0.0, 0.34, 0.34, 0.67][int(h * 3.99)], 0.6 if n % 2 else 0)
            n += 1
    return d


def runner(P):
    """Red linen, gold thread, a lace edge; it goes from under Santa's glass to your own plate."""
    X, Y = P.X, P.Y
    y = Y / A_
    top, end = 116, 527
    half_ = 40
    q = np.abs(X - 160)
    m = (q < half_) & (y > top) & (y < end)
    L = light(X, Y)
    weave = 0.10 * (((X.astype(int) + (Y / A_).astype(int)) % 2) - 0.5)
    fold = 0.16 * np.sin(X / 6.1 + 1.2 * np.sin(Y / 70)) * np.sin(Y / 47 + X / 60)
    v = 0.18 + 0.62 * L + fold * 0.55 + weave
    P.sh |= (np.abs(X - 163) < half_ + 2) & (y > top) & (y < end + 4) & ~m
    lace = (q >= half_) & (q < half_ + 4.4 + 1.6 * np.sin(Y / 7.2 * TAU / 2)) & (y > top) & (y < end)
    P.pix(lace, "linen", np.clip(0.10 + 0.75 * L, 0, 0.8), 0.5)
    P.pix(lace & (np.hypot(q - half_ - 2.4, (Y % 7.2) - 1.8) < 1.0), "cloth", 0.0)
    P.pix(m, "cloth", np.clip(v, 0, 1), 0.7)
    gv = np.clip(0.05 + 0.75 * L, 0.0, 0.72)
    for a, b in ((36.4, 37.8), (25.4, 26.4)):
        P.pix(m & (q > a) & (q < b), "gold", gv, 0.4)
    # holly between the gold lines: a sprig every 30
    P.at(0, 0)
    for s in (-1, 1):
        for i, yy in enumerate(np.arange((top + 8) * A_, (end - 4) * A_, 24)):
            x = 160 + s * 31.5
            l_ = float(light(np.array([x]), np.array([yy]))[0])
            g = "gold"
            lv = float(np.clip(0.02 + 0.8 * l_, 0, 0.7))
            for b in (-1, 1):
                P.put(blob((x, yy), (x + 2.6 * b, yy - 3.4), (x + 1.2 * b, yy - 8), (x - 0.6 * b, yy - 4)), g, lv)
            P.put(ell(x, yy + 2.4, 1.3) | ell(x - 1.6, yy + 5, 1.1) | ell(x + 1.6, yy + 5, 1.1), "red", 0.5 + 0.4 * l_)
    for x in np.arange(121, 200, 3.0):                                         # the fringe at your end
        P.put(cap([(x, end * A_), (x + 0.6 * sin(x), (end + 6) * A_)], 0.7), "gold", 0.66 if int(x) % 2 else 0.4)
    P.pix((q < half_ + 2) & (y >= end - 1.2) & (y < end + 1.2), "gold", 0.66)


def shadow(P, sh, h=5.0, way=(0.75, 0.62)):
    """The shadow of a thing: what is painted there already goes darker."""
    P.cast(sh, h, way)


def dim(P):
    """Lay the shadows collected so far on what is painted: every colour becomes the next darker one of its own ramp."""
    m = P.sh
    lut = np.arange(256)
    for nm in ("oak", "cloth", "gold", "cream", "wall", "green", "blue", "mat", "brick", "stone", "moon", "moonl", "red", "goose", "wick"):
        r = ramp(nm)
        for a, b in zip(r[1:], r[:-1]):
            lut[a] = b
        lut[r[0]] = r[0] if nm in ("oak", "blue") else ramp("oak")[0]
    lut[ramp("oak")[0]] = ramp("ink")[0]
    lut[ramp("mat")[0]] = ramp("oak")[2]
    lut[ramp("cream")[0]] = ramp("oak")[4]
    o = ramp("oak")
    for k in (3, 4, 5):
        lut[o[k]] = o[k - 2]
    P.ix[m] = lut[P.ix[m]]
    P.sh[:] = False


# ======================================================================================= what is on the table ==
def leaf(P, x, y, ang, L=10, w=3.4, v=0.5):
    """A holly leaf from its stalk."""
    o = P.sub(x, y, ang)
    P.put(poly([(0, 0), (L * .18, -w * .5), (L * .30, -w), (L * .42, -w * .55), (L * .58, -w * .95), (L * .72, -w * .45), (L, 0),
                (L * .72, w * .45), (L * .58, w * .95), (L * .42, w * .55), (L * .30, w), (L * .18, w * .5)]), "green", v, 0.8, lit=0.45, fall=2.5)
    P.put(cap([(1, 0), (L * .8, 0)], 0.35), "green", min(1, v + 0.33))
    P.o = o


def holly(P, x, y, ang=0, sc=1.0, n=3):
    o = P.sub(x, y, ang, sc)
    for k in range(n):
        leaf(P, 0, 0, -90 + (k - (n - 1) / 2) * 62, 11, 3.6, 0.40 + 0.1 * (k % 2))
    for k in range(3):
        a = 90 + 120 * k
        P.put(ell(1.7 * cos(math.radians(a)), 1.7 * sin(math.radians(a)), 1.9), "red", 0.5, 0.7, lit=0.5, fall=1.5)
    P.dot(-1.2, -1.2, "red", 2)
    P.o = o


def plate(P, x, l, r, rim="blue", food=1):
    P.at(x, l)
    shadow(P, ell(0, 0, r), 4)
    dim(P)
    P.put(ell(0, 0, r), "white", lambda X, Y: 0.66 - 0.012 * X - 0.010 * Y, 1.1, lit=0.3, fall=3, dith=0.4)
    P.put(ell(0, 0, r - 1.6) - ell(0, 0, r - 2.8), rim, 0.45)
    P.put(ell(0, 0, r * 0.70), "white", lambda X, Y: 0.70 + 0.014 * X + 0.012 * Y, 0, dith=0.4)
    P.put(ell(0, 0, r * 0.70) - ell(0.6, 0.8, r * 0.70), "wall", 0.33)


def dinner(P, k):
    """What is left on somebody's plate. k: how it lies."""
    old = P.o
    P.sub(0, 0, 47 * k)
    P.put(blob((-9, -4), (-3, -8), (4, -6), (3, 0), (-5, 2)), "gravyr", 0.5, 0.5, lit=0.3, fall=3)
    P.put(blob((-8, -5), (-2, -9), (3, -6), (0, -2), (-6, -1)), "goose", 0.67, 0.7, lit=0.35, fall=3)
    P.put(blob((-5, -6), (0, -7), (1, -5), (-4, -3)), "cream", 0.5)
    for x, y in ((5, 3), (8, 0), (4, 7)):
        P.put(ell(x, y, 2.9, 2.5), "bake", 0.72, 0.7, lit=0.4, fall=2.5)
    for q in range(7):
        P.put(ell(-5 + 2.1 * (q % 4) - (q // 4), 5 + 2.1 * (q // 4), 1.2), "green", 0.67 if q % 2 else 1.0, 0.5)
    for q in range(3):
        P.put(cap([(-10 + q * 1.8, 1 + q), (-7 + q * 1.8, 4 + q)], 0.8), "ging", 0, 0.5)
    P.o = old


def candle(P, x, l, holl=True):
    P.at(x, l)
    if holl:
        for a in (20, 80, 140, 200, 260, 320):
            leaf(P, 7.5 * cos(math.radians(a)), 7.5 * sin(math.radians(a)), a + 10, 9, 3.4, 0.36)
        for a in (50, 170, 290):
            P.put(ell(9.5 * cos(math.radians(a)), 9.5 * sin(math.radians(a)), 1.9), "red", 0.5, 0.7, lit=0.5, fall=1.5)
    P.put(ell(0, 0, 10.4), "brass", 0.62, 1.1, lit=0.5, fall=3)
    P.put(ell(0, 0, 7.8), "brass", 0.42, 0, lit=-0.4, fall=2)
    P.put(blob((-5.6, -3), (0, -5.8), (5.4, -3.6), (6, 2), (3, 5.4), (-1, 6.8), (-5, 4.6)), "linen", 0.72, 0.8, lit=0.3, fall=3)
    P.put(ell(0, 0, 3.4), "cream", 0.25)


def glass(P, x, l, rp="wine", r=7.0):
    P.at(x, l)
    shadow(P, ell(0, 0, r), 5)
    dim(P)
    P.put(ell(0, 0, r), "blue", 0.67, 0.9, lit=0.5, fall=1.5)
    P.put(ell(0, 0, r - 1.6), rp, lambda X, Y: 0.5 - 0.05 * X - 0.05 * Y, 0, dith=0.5)
    P.put(strand([(-r + 2.6, 1), (-r + 3.4, -2.4), (-1, -r + 2.6)], 0.7, 0.7), "wall", 1.0)
    P.dot(r * 0.35, r * 0.4, "wall", 3)


def goose(A, eaten=0):
    """The bird, breast up, on its back along the dish. eaten: 1 a leg gone, 2 the bones."""
    if eaten < 2:
        # wings folded, then the body, then the legs
        for s in (-1, 1):
            A.put(strand([(-20, 17 * s), (-6, 24 * s), (8, 19 * s)], 5.6, 4.0), "bake", 0.42 if s > 0 else 0.56, 1.1, lit=0.4, fall=4)
        A.put(blob((-34, 0), (-30, -14), (-14, -21), (6, -20), (24, -14), (31, 0), (24, 14), (6, 20), (-14, 21), (-30, 14)), "bake",
              lambda X, Y: 0.54 - 0.010 * Y - 0.004 * X + 0.12 * (S.fnoise(X, Y, 6, 3) - 0.5) + 0.05 * np.cos(Y / 3.2) * (np.abs(Y) > 4), 1.3, lit=0.42, fall=12, dith=0.7, name="bd")
        A.put(strand([(-28, 0), (-8, -0.8), (20, 0)], 0.8, 0.8), "goose", 0.33, clip="bd")
        A.put(strand([(-24, -9), (-10, -14), (6, -13)], 1.7, 0.7), "cream", 1.0, clip="bd")
        A.put(strand([(-18, -5), (-10, -7), (-4, -6.6)], 0.8, 0.5), "cream", 1.0, clip="bd")
        for s in (-1, 1):                                                      # legs: thigh, bone, a paper frill
            if s > 0 and eaten:
                A.put(blob((12, 8), (22, 6), (25, 13), (16, 17)), "cream", 0.3, 0.9, lit=0.3, fall=3)
                A.put(ell(19, 11, 3.0), "goose", 0.33)
                continue
            A.put(strand([(6, 12 * s), (18, 13 * s), (31, 9 * s)], 8.2, 4.0), "bake", 0.60 if s < 0 else 0.45, 1.2, lit=0.42, fall=6, dith=0.6, name="lg")
            A.put(strand([(5, 12 * s - 4), (14, 12 * s - 4.4)], 1.3, 0.6), "cream", 1.0, clip="lg")
            A.put(taper((32, 9 * s), (41, 7 * s), 3.4, 4.2), "linen", 0.9, 1.0, lit=0.3, fall=2)
            for q in range(3):
                A.put(cap([(36 + q * 2.4, 8 * s - 3), (36.6 + q * 2.4, 8 * s + 3)], 0.4), "cream", 0.0)
    else:
        A.put(strand([(-30, 0), (0, -2), (28, 0)], 3.0, 2.2), "linen", 0.6, 1.1, lit=0.4, fall=2)
        for k in range(6):
            x = -20 + 8 * k
            for s in (-1, 1):
                A.put(strand([(x, 0), (x + 3, 9 * s), (x - 2, (17 - abs(k - 2)) * s)], 1.8, 1.0), "linen", 0.72 if s < 0 else 0.5, 0.9, lit=0.3, fall=2)
        A.put(ell(-34, 0, 5, 4), "linen", 0.6, 1.0, lit=0.4)


def goose_dish(P):
    x, l = GOOSE
    P.at(x, l)
    d = ell(0, 0, 48, 34)
    shadow(P, d, 6)
    dim(P)
    P.put(d, "steel", lambda X, Y: 0.55 + 0.25 * np.sin((X - Y) * 0.16) - 0.002 * X, 1.2, lit=0.5, fall=4, dith=0.5)
    P.put(ell(0, 0, 44, 30.4), "steel", 0.30, 0, lit=-0.5, fall=2)
    P.put(ell(0, 0, 42.6, 29), "steel", lambda X, Y: 0.60 - 0.2 * np.sin((X - Y) * 0.12), 0, dith=0.5)
    for k in range(44):                                                        # gadroons round the rim
        a = k * TAU / 44
        P.dot(46 * cos(a), 32 * sin(a), "wall", 3 if sin(a) + cos(a) < 0 else 0)
    n = 15
    for k in range(n):                                                         # potatoes, sprigs
        a = k * TAU / n + 0.2
        px, py = 37 * cos(a), 24.5 * sin(a)
        if k % 4 == 3:
            leaf(P, px, py, math.degrees(a) + 30, 9, 3.4, 0.5)
            leaf(P, px, py, math.degrees(a) - 40, 9, 3.4, 0.6)
            P.put(ell(px, py, 1.8), "red", 0.6, 0.6)
        else:
            P.put(ell(px, py, 5.4 + (k % 3) * 0.5, 4.6, 40 * k), "bake", 0.66 + 0.05 * (k % 3), 0.9, lit=0.42, fall=4, dith=0.4)
            P.dot(px - 1.6, py - 1.6, "cream", 2)


def mash(P):
    x, l = MASH
    P.at(x, l)
    shadow(P, ell(0, 0, 27), 6)
    dim(P)
    P.put(ell(0, 0, 27), "blue", 0.5, 1.2, lit=0.4, fall=4)
    P.put(ell(0, 0, 25.4) - ell(0, 0, 24.2), "white", 1.0)
    for k in range(16):
        a = k * TAU / 16
        P.put(ell(25 * cos(a), 25 * sin(a), 1.0), "gold", 0.7)
    P.put(ell(0, 0, 22.8), "blue", 0.2)
    P.put(blob((-21, -4), (-14, -17), (0, -22), (14, -17), (21, -5), (20, 8), (11, 19), (-2, 22), (-15, 16)), "mash",
          lambda X, Y: 0.62 + 0.20 * np.sin(np.arctan2(Y, X) * 3 + np.hypot(X, Y) * 0.55), 1.0, lit=0.55, fall=9, dith=0.7, name="ms")
    P.put(ell(1, 1, 10.5, 9.5), "mash", 0.25, 0, lit=-0.3, fall=3)
    P.put(ell(1, 2, 9, 8), "gravyr", 0.45, 0.6, lit=-0.3, fall=2, name="cr")
    P.put(strand([(-4, -1), (-1, -3.6), (3, -3.6)], 1.0, 0.5), "goose", 0.8, clip="cr")
    P.put(blob((10, 2), (18, 3), (26, 8), (27, 14), (20, 11), (12, 8)), "gravyr", 0.5, 0.6, lit=0.3, fall=3)
    for a in range(9):                                                         # chives
        P.put(cap([(-13 + 2.6 * a, -14 + 3 * sin(a * 2.2)), (-11 + 2.6 * a, -13 + 3 * sin(a * 2.2))], 0.4), "green", 0.67, clip="ms")


def pudding(P):
    x, l = PUD
    P.at(x, l)
    shadow(P, ell(0, 0, 27), 6)
    dim(P)
    P.put(ell(0, 0, 27), "steel", lambda X, Y: 0.62 + 0.22 * np.sin((X - Y) * 0.2), 1.2, lit=0.5, fall=4, dith=0.5)
    P.put(ell(0, 0, 23), "steel", 0.42, 0, lit=-0.4, fall=2)
    for k in range(9):
        a = k * TAU / 9 + 0.3
        leaf(P, 19 * cos(a), 19 * sin(a), math.degrees(a) + 55, 9, 3.4, 0.4)
    P.put(ell(0, 0, 19.5), "pudd", lambda X, Y: 0.50 + 0.30 * (S.noise(X, Y, 3, 6) - 0.5), 1.2, lit=0.6, fall=13, dith=0.6, name="pd")
    for k in range(26):
        a, r = float(S.hash2(k, 1)) * TAU, 18 * float(S.hash2(k, 2)) ** 0.6
        P.put(ell(r * cos(a), r * sin(a), 1.2), ("goose", "pudd", "red")[k % 3], 0.0 if k % 3 else 0.33, clip="pd")
    P.put(blob((-7, -6), (0, -9), (8, -6), (10, 0), (9, 6), (6, 3), (4, 8), (1, 4), (-2, 9), (-5, 4), (-9, 6), (-8, 1), (-11, -1)), "linen", 0.66, 0.9, lit=0.45, fall=4, dith=0.4)
    holly(P, 0, 1, -20, 0.95, 3)
# ============================================================================================ the family ==
WHO = {  # side (1: sits on the left), place, skin, hair, clothes, crown
    "gran": dict(side=1, at=(23, 226), skin="skin", hair="white", coat="lilac", crown="crblue"),
    "teen": dict(side=1, at=(20, 392), skin="brown", hair="hairbr", coat="blue", crown="crgold"),
    "gdad": dict(side=-1, at=(297, 487), skin="skin", hair="white", coat="green", crown="crred"),
    "aunt": dict(side=-1, at=(297, 224), skin="brown", hair="hairbr", coat="plum", crown="crgold"),
    "uncle": dict(side=-1, at=(296, 312), skin="skin", hair="hairgi", coat="must", crown="crgreen", nose=1),
    "cuz": dict(side=-1, at=(297, 404), skin="brown", hair="hairbr", coat="red", crown="crplum")}
SKV = dict(skin=0.72, brown=0.72)


def eye(A, x, y, r, s, gaze=(0, 0), lid=0.2, slant=0.0, skin="skin", v=0.66, low=0.0, small=0.52):
    """One eye. s: -1 the left one on the glass. slant > 0 is cross, < 0 is worried."""
    e = ell(x, y, r, r * 1.12)
    A.put(e, "wall", 1.0, 1.0)
    A.put(e, "wall", 0.67, mask=lambda X, Y: (X - x) + (Y - y) > r * 0.9)
    gx, gy = gaze
    A.put(ell(x + gx * r * 0.42, y + gy * r * 0.46, r * small), "ink", 0, mask=lambda X, Y: e.f(X, Y) < 0)
    A.put(ell(x + gx * r * 0.42 - r * 0.2, y + gy * r * 0.46 - r * 0.24, max(0.7, r * 0.17)), "wall", 1.0, mask=lambda X, Y: e.f(X, Y) < 0)
    if lid > 0:
        cut = lambda X, Y: Y - (y - r * 1.12 + 2.24 * r * lid - slant * (X - x) * s)                       # noqa: E731
        A.put(ell(x, y, r + 0.3, r * 1.12 + 0.3), "ink", 0, mask=lambda X, Y: (cut(X, Y) < 1.1))
        A.put(e, skin, v - 0.18, mask=lambda X, Y: cut(X, Y) < 0)
    if low > 0:
        A.put(e, skin, v, mask=lambda X, Y: Y > y + r * 1.12 - 2.24 * r * low)
        A.put(e, "ink", 0, mask=lambda X, Y: np.abs(Y - (y + r * 1.12 - 2.24 * r * low)) < 0.5)


def shut(A, x, y, w, up=True, th=0.75, rp="ink"):
    """An eye closed: happy (an arch) or asleep (a bowl)."""
    h = -w * 0.55 if up else w * 0.45
    A.put(strand([(x - w, y - h * 0.4), (x, y + h * 0.6), (x + w, y - h * 0.4)], th, th), rp, 0)


def brow(A, x, y, w, s, slant=0.0, rp="hairbr", v=0.33, th=1.4):
    A.put(strand([(x - s * w, y + slant * w), (x, y - 0.9), (x + s * w, y - slant * w * 0.5)], th, th * 0.7), rp, v, 0.6)


def mouth(A, kind, x, y, w=6.0, lip="red"):
    if kind == "o":
        A.put(ell(x, y + 1, w * 0.52, w * 0.72), "red", 0.0, 0.9)
        A.put(ell(x, y + 1 + w * 0.36, w * 0.34, w * 0.26), "red", 1.0)
    elif kind == "grin":
        q = curve([(x - w, y - 1.6), (x, y + 0.6), (x + w, y - 1.6), (x + w * 0.55, y + w * 0.62), (x, y + w * 0.85), (x - w * 0.55, y + w * 0.62)], 5)
        A.put(poly(q), "red", 0.0, 0.9, name="mo")
        A.put(box(x - w, y - 3, x + w, y + 1.7), "wall", 1.0, clip="mo")
        A.put(ell(x, y + w * 0.8, w * 0.45, w * 0.3), "red", 1.0, clip="mo")
    elif kind == "frown":
        q = curve([(x - w * 0.9, y + 2.4), (x, y - 2.2), (x + w * 0.9, y + 2.4), (x, y + 0.8)], 5)
        A.put(poly(q), "red", 0.0, 0.9)
        A.put(cap([(x - w * 0.4, y + 0.1), (x + w * 0.4, y + 0.1)], 0.6), "wall", 1.0)
    elif kind == "shout":
        q = curve([(x - w * 0.85, y + 1), (x - w * .5, y - w * 0.5), (x, y - w * 0.62), (x + w * .5, y - w * 0.5), (x + w * 0.85, y + 1), (x + w * .6, y + w * 0.75), (x, y + w * 0.55), (x - w * .6, y + w * 0.75)], 5)
        A.put(poly(q), "red", 0.0, 1.0, name="mo")
        A.put(box(x - w, y - w, x + w, y - w * 0.24), "wall", 1.0, clip="mo")
        A.put(ell(x, y + w * 0.8, w * 0.5, w * 0.36), "red", 1.0, clip="mo")
    elif kind == "smile":
        A.put(strand([(x - w, y - 1.4), (x, y + 1.6), (x + w, y - 1.4)], 0.8, 0.8), "ink", 0)
    elif kind == "wry":
        A.put(strand([(x - w * .8, y + 0.8), (x, y + 0.8), (x + w * .9, y - 1.6)], 0.8, 0.8), "ink", 0)
    elif kind == "lips":
        A.put(blob((x - w * .7, y), (x - w * .25, y - 1.8), (x, y - 1), (x + w * .25, y - 1.8), (x + w * .7, y), (x, y + 2.4)), lip, 0.6, 0.7, lit=0.3, fall=2)
        A.put(cap([(x - w * .6, y), (x + w * .6, y)], 0.4), "red", 0.0)
    else:
        A.put(cap([(x - w * .7, y), (x + w * .7, y)], 0.8), "ink", 0)


def crown_front(A, x, y, w, h, rp, rot=0.0, n=5, sag=3.0):
    """A paper crown on a face: a band that goes round the brow, torn points, a crease at each."""
    o = A.sub(x, y, rot)
    pts = []
    for k in range(2 * n + 1):
        u = -1 + k / n
        pts.append((u * w * (1.12 if k % 2 == 0 else 1.06), sag * (1 - u * u) - (h if k % 2 else h * 0.45)))
    low = [(u * w, sag * (1 - u * u)) for u in np.linspace(1, -1, 9)]
    A.put(poly(pts + low), rp, lambda X, Y: 0.55 - 0.35 * X / w, 1.1, lit=0.25, fall=2.5, name="cr", dith=0.3)
    for k in range(1, n):
        u = -1 + 2 * k / n
        A.put(cap([(u * w * 1.02, sag * (1 - u * u) - 0.5), (u * w * 1.1, sag * (1 - u * u) - h * 0.45)], 0.4), rp, 0.0, clip="cr")
    A.put(strand([(-w, 0.0), (-w * .5, sag * .75), (0, sag), (w * .5, sag * .75), (w, 0.0)], 0.7, 0.7), rp, 1.0, clip="cr")
    A.o = o


def crown_ring(A, rp, rx=16.0, ry=8.4, h=11.0, y0=3.0, inside=None):
    """And from above, on a bowed head: the far wall of it, the hair (inside()), and the near wall, points up."""
    def wall(a0, a1, m, hi, lo):
        top, low = [], []
        for k in range(2 * m + 1):
            u = -1 + k / m                                                     # evenly across, not evenly round: more points show
            x, y = rx * (0.55 * u + 0.45 * sin(u * math.pi / 2)), 0
            y = y0 + ry * math.sqrt(max(0, 1 - (x / rx) ** 2)) * (1 if a0 > a1 else -1)
            low.append((x, y))
            top.append((x * 1.07, y - (hi if k % 2 else lo)))
        return poly(top + low[::-1]), low
    far, _ = wall(math.pi, 2 * math.pi, 5, h * 1.1, h * 0.45)
    A.put(far, rp, lambda X, Y: 0.55 - 0.3 * X / rx, 1.2, lit=0.0)
    inside()
    near, low = wall(math.pi, 0, 5, h * 0.84, h * 0.36)
    A.put(near, rp, lambda X, Y: 0.60 - 0.40 * X / rx, 1.2, lit=0.25, fall=2.5, name="ct", dith=0.3)
    for x, y in low[2:-1:2]:
        A.put(cap([(x, y), (x * 1.05, y - h * 0.4)], 0.45), rp, 0.0, clip="ct")
    A.put(strand([(x, y - 0.6) for x, y in low[::2]], 0.7, 0.7, 3), rp, 1.0, clip="ct")


def cutlery(A, hx, hy, tx, ty, kind):
    o = A.sub(hx, hy, math.degrees(math.atan2(ty - hy, tx - hx)))
    if kind == "fork":
        A.put(taper((-6, 0), (9, 0), 1.0, 0.8), "silver", 0.7, 0.8)
        A.put(box(8, -2.2, 11, 2.2, 0.8), "silver", 0.7, 0.8)
        for q in (-1.7, 0, 1.7):
            A.put(cap([(10, q), (15, q)], 0.45), "silver", 1.0, 0.5)
    elif kind == "knife":
        A.put(taper((-6, 0), (4, 0), 1.3, 1.1), "silver", 0.5, 0.8)
        A.put(blob((4, -1.2), (12, -1.8), (17, 0), (12, 1.2), (4, 1.2)), "silver", 0.9, 0.8)
    A.o = o


def guest(A, who, state="crown", hold=("fork", "knife"), reach=None):
    """state: crown (busy) | a face: watch, cross, agog, glad, sly. Origin: the head. Drawn as sitting on the left."""
    q = WHO[who]
    coat, skin = q["coat"], q["skin"]
    v0 = 0.42 if coat != "green" else 0.36
    small = who == "cuz"
    A.put(blob((-26, -20), (-14, -27), (-2, -23), (2, -8), (2, 8), (-2, 23), (-14, 27), (-26, 20)), coat, v0, 1.3, lit=0.35, fall=8, dith=0.4, name="sh")
    if who == "gran":
        for k in range(9):
            a = -1.3 + k * 0.33
            A.put(ell(-8 + 9 * cos(a), 20 * sin(a), 1.4), "wall", 1.0, 0.5)
    if who == "uncle":
        for y in range(-24, 25, 6):
            A.put(cap([(-26, y), (4, y)], 0.8), coat, 0.0, clip="sh")
        for x in range(-24, 4, 6):
            A.put(cap([(x, -26), (x, 26)], 0.8), coat, 1.0, clip="sh")
    if small:
        for k in range(5):
            A.put(cap([(-26, -20 + 10 * k), (4, -18 + 9 * k)], 1.8), "wall", 1.0, clip="sh")
    if who == "gdad":
        for x in range(-24, 6, 6):
            A.put(cap([(x, -28), (x, 28)], 0.7), "gold", 0.0, clip="sh")
        for y in range(-24, 28, 7):
            A.put(cap([(-26, y), (6, y)], 0.7), "red", 0.0, clip="sh")
    for s in (-1, 1):
        ex, ey, hx, hy = (6, 26 * s, 29, 17 * s) if not small else (4, 22 * s, 24, 15 * s)
        if reach and s == reach[0]:
            ex, ey, hx, hy = reach[1:]
        A.put(strand([(-12, 20 * s), (ex, ey), (hx - 2, hy)], 6.6 if not small else 5.0, 4.6 if not small else 3.8), coat, v0 + (0.12 if s < 0 else -0.06), 1.2, lit=0.35, fall=5, dith=0.4, name="ar")
        if small:
            A.put(cap([(ex - 1, ey - 6), (ex + 2, ey + 6)], 1.8), "wall", 1.0, clip="ar")
        a = math.atan2(hy - ey, hx - ex)
        A.put(taper((hx - 2.5 * cos(a), hy - 2.5 * sin(a)), (hx - 0.5 * cos(a), hy - 0.5 * sin(a)), 4.9, 4.9) if not small else ell(hx - 2, hy, 3.8), "white" if who in ("uncle", "gdad") else coat, 0.9, 0.9, lit=0.2)
        hk = hold[0] if s < 0 else hold[1]
        if hk in ("fork", "knife"):
            cutlery(A, hx + 4, hy - 1 * s, 44, 0, hk)
        A.put(ell(hx + 3.5, hy - 0.8 * s, 4.7 if not small else 3.9, 4.3 if not small else 3.6), skin, SKV[skin], 1.1, lit=0.35, fall=4, name="hn")
        for k in range(3):
            A.put(cap([(hx + 5.4, hy - 0.8 * s - 2 + 2 * k), (hx + 8, hy - 0.8 * s - 2.2 + 2.2 * k)], 0.35), skin, 0.33, clip="hn")
    if state == "crown":
        o = A.sub(0, 0, 0, 1.08)
        head_top(A, who)
        A.o = o
    else:
        o = A.sub(1, 0, 0, flip=q["side"] < 0)                                 # faces are not mirrored: the light is from the left
        A.sub(0, 0, dict(gran=6, teen=-5, gdad=-7, aunt=-6, uncle=5, cuz=7)[who], 1.08)
        dict(gran=gran, teen=teen, gdad=gdad, aunt=aunt, uncle=uncle, cuz=cuz)[who](A, state)
        A.o = o


def head_top(A, who):
    """Bowed over their dinner: nose, ears, the top of the hair, and the crown."""
    q = WHO[who]
    skin, hair, v = q["skin"], q["hair"], SKV[q["skin"]]
    n = lambda X, Y: S.noise(X, Y, 2.4, 3) - 0.5                                                          # noqa: E731
    if who == "cuz":                                                           # two puffs
        for s in (-1, 1):
            A.put(ell(-2, 19 * s, 10.0, 9.4), hair, lambda X, Y: 0.55 + 0.6 * n(X, Y), 1.2, lit=0.55, fall=6, dith=0.4)
            A.put(ell(0, 12.4 * s, 2.8, 2.4), "red", 0.6, 0.9, lit=0.3)
    A.put(ell(18.6, 1, 5.0, 4.4), "red" if q.get("nose") else skin, 0.9 if q.get("nose") else v, 1.1, lit=0.35, fall=3)
    for s in (-1, 1):
        A.put(ell(1, 18.6 * s, 4.6, 4.2), skin, v, 1.1, lit=0.3, fall=3)
    A.put(ell(4, 0, 17, 15), skin, v, 1.2, lit=0.3, fall=7)
    A.put(ell(-1, 0, 18.4, 18.8), hair, lambda X, Y: 0.60 + 0.30 * np.sin(np.arctan2(Y + 6, X) * 13), 1.2, lit=0.45, fall=7, dith=0.2)
    if who == "uncle":
        for s in (-1, 1):
            A.put(blob((4, 13 * s), (-6, 19.5 * s), (-15, 13 * s), (-11, 9 * s)), hair, lambda X, Y: 0.62 + 0.3 * np.sin(X * 1.6), 1.0, lit=0.4, fall=3)
            A.put(strand([(17, 2.4 * s), (22, 7 * s), (19, 14 * s)], 3.0, 1.0), hair, lambda X, Y: 0.72 + 0.25 * np.sin(Y * 1.6), 1.0, lit=0.3)
        A.put(ell(21, 0, 4.8, 4.8), "red", 0.95, 1.0, lit=0.35, fall=3)
        A.put(ell(20, -1.8, 1.2), "wall", 1.0)
        A.put(ell(2.4, 0, 15.6, 16.4), skin, 0.80, 0, lit=0.42, fall=12, dith=0.2)
        A.put(ell(-5, 9.6, 5.0, 2.4, -14), "wall", 1.0)
        A.put(ell(2.4, 12.4, 1.4, 1.0), "wall", 1.0)
        A.put(strand([(-6, 5), (2, 6.8), (11, 4)], 0.5, 0.4), hair, 0.35)
        dome = lambda: A.put(ell(1.4, -5.6, 9.4, 6.0), skin, 0.72, 0.8, lit=0.4, fall=6)                    # noqa: E731
    elif who == "gdad":
        for s in (-1, 1):
            A.put(blob((5, 14 * s), (-7, 20 * s), (-16, 13 * s), (-10, 8 * s)), "white", lambda X, Y: 0.8 + 0.2 * np.sin(X * 1.5), 1.0, lit=0.35, fall=3)
            A.put(strand([(18, 1.6 * s), (23, 6 * s), (20, 15 * s)], 3.8, 1.2), "white", 0.85, 1.0, lit=0.35)
        A.put(ell(21, 0, 4.6, 4.4), "skin", 0.55, 1.0, lit=0.35, fall=3)

        def dome():
            A.put(ell(0, -0.6, 12.8, 9.0), skin, 0.74, 1.0, lit=0.4, fall=9, dith=0.3)
            for k in range(8):
                y = -8 + 2.0 * k
                A.put(strand([(-13, y + 1), (0, y - 1.5), (13, y + 1.4)], 1.0, 0.5), "white", 0.67 + 0.33 * (k % 2))
    elif who == "aunt":
        A.put(ell(-1, 0, 20, 21), hair, lambda X, Y: 0.55 + 0.35 * np.sin(np.arctan2(Y + 8, X) * 12), 1.2, lit=0.5, fall=8)
        A.put(strand([(-14, 7), (-8, 13), (2, 15.6)], 1.3, 0.5), "goose", 0.33)
        A.put(ell(8, 20.4, 2.4), "gold", 0.9, 0.8, lit=0.4)
        dome = lambda: (A.put(ell(0, -0.6, 12.8, 9.0), hair, lambda X, Y: 0.55 + 0.4 * np.sin(np.arctan2(Y + 8, X) * 11), 1.0, lit=0.45, fall=7),                      # noqa: E731
                        A.put(strand([(0, -9), (1.4, -4), (0, 6)], 0.8, 0.8), skin, 0.4), A.put(strand([(-9, -3), (-7, -6), (-3, -7.6)], 1.2, 0.6), "goose", 0.4))
    elif who == "gran":
        A.put(blob((14, -13), (4, -20), (-10, -19), (-19, -8), (-19, 9), (-10, 19), (4, 20), (14, 13), (10, 0)), "white", lambda X, Y: 0.72 + 0.6 * n(X, Y), 1.2, lit=0.45, fall=5, dith=0.4)

        def dome():
            A.put(ell(0, -0.6, 12.8, 9.0), "white", lambda X, Y: 0.72 + 0.28 * np.sin(np.arctan2(Y + 5, X) * 9), 1.0, lit=0.4, fall=6, dith=0.3)
            A.put(ell(-1, -4.6, 8.0, 6.4), "white", lambda X, Y: 0.76 + 0.32 * np.sin(np.arctan2(Y + 4.6, X + 1) + np.hypot(X + 1, (Y + 4.6) * 1.2) * 1.05), 1.2, lit=0.45, fall=5)
            holly(A, 8, -5, 25, 0.72, 2)
    elif who == "teen":
        A.put(ell(-1, 0, 20, 20), hair, lambda X, Y: 0.55 + 0.42 * np.sin(np.arctan2(Y + 6, X) * 8 + np.hypot(X, Y + 6) * 0.22), 1.2, lit=0.5, fall=7)
        for s in (-1, 1):
            A.put(box(-6, 19 * s - 5, 7, 19 * s + 5, 3.4), "red", 0.5, 1.2, lit=0.45, fall=3)
        dome = lambda: (A.put(ell(0, -0.6, 12.8, 9.0), hair, lambda X, Y: 0.55 + 0.42 * np.sin(np.arctan2(Y + 3, X + 3) * 8 + np.hypot(X, Y) * 0.4), 1.0, lit=0.45, fall=6),                # noqa: E731
                        A.put(blob((-4, -8), (-4, -15), (3, -9)) | blob((1, -8), (8, -13), (9, -6)), hair, 0.7, 0.8))
    else:
        dome = lambda: (A.put(ell(0, -0.4, 10.8, 8.0), hair, lambda X, Y: 0.55 + 0.45 * np.sin(np.arctan2(Y + 1, X) * 10), 1.0, lit=0.45, fall=6), A.put(cap([(0, -8), (0, 6)], 0.6), skin, 0.5), A.put(strand([(-7, -3), (-5, -5.6), (-2, -6.6)], 0.9, 0.5), "goose", 0.33))  # noqa: E731
    if who == "uncle":
        o = A.sub(1.4, -8, -10 * q["side"])
        crown_ring(A, q["crown"], 10.6, 5.6, 9.5, y0=2.0, inside=lambda: A.put(ell(0, 0.8, 9.4, 6.8), skin, 0.75, 0.8, lit=0.4, fall=6))
        A.o = o
        return
    o = A.sub(-1, -7.5, {"gran": -4, "aunt": 5, "teen": -10, "cuz": 8, "gdad": -6}[who] * q["side"])
    crown_ring(A, q["crown"], *((12.0, 6.0, 10.0) if who == "cuz" else (14.0, 6.8, 11.0)), y0=3.0, inside=dome)
    A.o = o


GAZE = dict(watch=(0.75, 0.35), cross=(0.25, 0.8), agog=(0.0, -0.75), glad=(0.2, 0.6), sly=(0.9, 0.2))


AWE = {}                                                                       # who -> where the thing is that they all look at


def gz(who, st):
    if who in AWE:
        return AWE[who]
    x, y = GAZE[st]
    return (x * (1 if WHO[who]["side"] > 0 else -1), y)


def gran(A, st):
    g = gz("gran", st)
    A.put(blob((-20, 6), (-24, -4), (-21, -15), (-12, -22), (0, -24), (12, -22), (21, -15), (24, -4), (20, 7), (10, 12), (-10, 12)), "white",
          lambda X, Y: 0.60 + 0.35 * np.sin(np.hypot(X * 0.8, Y + 4) * 1.0 + 2 * np.sin(np.arctan2(Y, X) * 5)), 1.3, lit=0.45, fall=8, dith=0.5)
    for s in (-1, 1):
        A.put(ell(18.5 * s, 3, 3, 4), "skin", 0.66, 1.0, lit=0.3)
        A.put(ell(18.8 * s, 8.4, 1.6), "wall", 1.0, 0.7)
    A.put(blob((-16, -9), (-8, -15), (0, -15.6), (8, -15), (16, -9), (17.6, 2), (14, 12), (6, 18.6), (0, 19.8), (-6, 18.6), (-14, 12), (-17.6, 2)), "skin", 0.80, 1.3, lit=0.28, fall=9, dith=0.15, name="fc")
    for s in (-1, 1):
        A.put(ell(11.4 * s, 8, 3.8, 3.0), "pink", 0, clip="fc")
    cross = st == "cross"
    if st == "glad":
        shut(A, -7.6, 0, 4.2)
        shut(A, 7.6, 0, 4.2)
    else:
        for s in (-1, 1):
            eye(A, 7.6 * s, 0, 5.4, s, g, dict(watch=0.18, cross=0.30, agog=0.0, sly=0.4)[st], 0.42 if cross else -0.10, "skin", 0.8, small=0.5 if st != "agog" else 0.36)
    for s in (-1, 1):                                                          # round gold rims
        A.put(ell(7.6 * s, 0.6, 7.2) - ell(7.6 * s, 0.6, 6.0), "gold", lambda X, Y: 0.40 - 0.03 * (X + Y), 0)
        brow(A, 7.8 * s, -10.2 - (3 if st == "agog" else 0) + (2.0 if cross else 0), 4.6, s, 0.42 if cross else -0.12, "white", 0.7, 1.5)
    A.put(cap([(-1.2, 0), (1.2, 0)], 0.7), "gold", 0.7)
    A.put(ell(0, 6.2, 3.2, 2.8), "rose", 0.75, 0.8, lit=0.35, fall=2)
    mouth(A, dict(watch="wry", cross="frown", agog="o", glad="smile", sly="smile")[st], 0, 12.8, 5.6 if st != "agog" else 6)
    crown_front(A, 0, -16, 16.5, 12, "crblue", -5)
    holly(A, 15, -17, 40, 0.75, 2)


def uncle(A, st):
    g = gz("uncle", st)
    hot = st == "cross"
    rp, v = ("rose", 0.62) if not hot else ("crred", 0.98)
    for s in (-1, 1):
        A.put(ell(20.5 * s, 0, 4.4, 5.4), rp, v, 1.1, lit=0.3)
        A.put(ell(20.5 * s, 0.4, 2.0, 2.8), "skin", 0.33)
        A.put(blob((15 * s, -13), (21 * s, -11), (22 * s, -4), (18 * s, -3)), "hairgi", 0.7, 1.0, lit=0.3)
    A.put(blob((-15, -14), (-8, -21), (0, -22.6), (8, -21), (15, -14), (18.6, -2), (21, 9), (15, 19), (6, 23), (-6, 23), (-15, 19), (-21, 9), (-18.6, -2)), rp, v, 1.3, lit=0.28, fall=10, dith=0.15, name="fc")
    A.put(blob((-14, 17), (-7, 20), (0, 21), (7, 20), (14, 17), (9, 24), (0, 25.4), (-9, 24)), rp, v - 0.2, 0, clip="fc")
    A.put(ell(-7, -15, 4.4, 2.0, -20), "wall", 1.0, clip="fc")
    if st == "glad":
        shut(A, -7.4, -2, 4)
        shut(A, 7.4, -2, 4)
    else:
        for s in (-1, 1):
            eye(A, 7.2 * s, -2.6, 5.4 if st != "agog" else 6.4, s, g, dict(watch=0.30, cross=0.26, agog=0.0, sly=0.45)[st], 0.40 if hot else 0.0, rp, v, small=0.5 if st != "agog" else 0.34)
    for s in (-1, 1):
        brow(A, 7.6 * s, -10.4 + (2.6 if hot else 0) - (4 if st == "agog" else 0), 5.4, s, 0.45 if hot else -0.05, "hairgi", 0.72, 2.0)
    mouth(A, dict(watch="flat", cross="shout", agog="o", glad="grin", sly="smile")[st], 0, 15.4 if not hot else 15, 7.4 if hot else 6.4)
    A.put(blob((0, 7.4), (6, 7.2), (13, 9.4), (18.6, 7.4), (20, 11.6), (14, 14.6), (6, 13.2), (0, 11.4), (-6, 13.2), (-14, 14.6), (-20, 11.6), (-18.6, 7.4), (-13, 9.4), (-6, 7.2)), "hairgi",
          lambda X, Y: 0.72 + 0.28 * np.sin(np.abs(X) * 1.1 + Y * 0.5), 1.0, lit=0.4, fall=3, dith=0.3)
    A.put(ell(0, 4.8, 4.8, 4.2), "red", 0.95, 1.0, lit=0.35, fall=3)
    A.put(ell(-1.6, 3.2, 1.2, 0.9), "wall", 1.0)
    crown_front(A, 3, -20, 11.5, 11, "crgreen", 12, 4, 2)


def aunt(A, st):
    g = gz("aunt", st)
    cross = st == "cross"
    A.put(blob((-22, 13), (-23, -4), (-19, -17), (-8, -24), (6, -24), (18, -18), (23, -4), (22, 13), (15, 15), (10, 4), (-10, 4), (-15, 15)), "hairbr",
          lambda X, Y: 0.42 + 0.28 * np.sin(np.hypot(X, Y + 30) * 0.9), 1.3, lit=0.4, fall=7, dith=0.4)
    A.put(blob((-14, -10), (-6, -15), (6, -15), (14, -10), (15.4, 1), (12, 12), (4.6, 20), (0, 21.4), (-4.6, 20), (-12, 12), (-15.4, 1)), "brown", 0.78, 1.3, lit=0.28, fall=9, dith=0.15, name="fc")
    A.put(blob((-15, -16), (4, -16), (-2, -9), (-9, -5), (-15, 2)) | blob((15, -16), (3, -16), (9, -9), (13, -4), (16, 2)), "hairbr", 0.55, 0.8, lit=0.4, fall=5)
    for s in (-1, 1):
        A.put(ell(16.6 * s, 11, 2.0), "gold", 0.7, 0.8, lit=0.4)
        A.put(ell(16.6 * s, 15.4, 2.6), "gold", 0.9, 0.8, lit=0.4)
        A.put(ell(9.6 * s, 7.6, 3.0, 2.2), "skin", 0.45, clip="fc")
        if st == "glad":
            shut(A, 6.6 * s, 0, 3.8)
        else:
            eye(A, 6.7 * s, 0, 4.9 if st != "agog" else 5.8, s, g, dict(watch=0.36, cross=0.34, agog=0.0, sly=0.5)[st], 0.42 if cross else 0.10, "plum", 0.55, small=0.52 if st != "agog" else 0.36)
            for k in (0, 1):
                A.put(cap([(6.7 * s + s * (4 + k), -3.4 + 2.4 * k), (6.7 * s + s * (7 + k), -5.6 + 2.6 * k)], 0.5), "ink", 0)
        up = 4.6 if (st == "watch" and s < 0) else 0
        brow(A, 6.9 * s, -7.6 + (2.2 if cross else 0) - up * 0.7 - (3 if st == "agog" else 0), 4.8, s, 0.45 if cross else -0.16, "hairbr", 0.0, 1.0)
    A.put(strand([(0.4, 1), (1.8, 6), (0.4, 8.4), (-1.6, 7.8)], 0.7, 0.9), "brown", 0.2, clip="fc")
    if st in ("watch", "sly"):
        mouth(A, "lips", 0.6, 13.6, 5.4)
        if st == "watch":
            A.put(cap([(4.4, 13.2), (6.2, 12)], 0.5), "ink", 0)
    else:
        mouth(A, dict(cross="shout", agog="o", glad="grin")[st], 0, 13.4, 5.6)
    crown_front(A, 0, -16.5, 16, 12, "crgold", 3)


def cuz(A, st):
    g = gz("cuz", st)
    for s in (-1, 1):
        A.put(ell(18 * s, -13, 9.4, 9.0), "hairbr", lambda X, Y: 0.55 + 0.5 * (S.noise(X, Y, 2.4, 3) - 0.5), 1.2, lit=0.5, fall=6, dith=0.6)
        A.put(ell(13.6 * s, -9.6, 2.6), "red", 0.55, 0.9, lit=0.3)
        A.put(ell(16.4 * s, 3, 2.8, 3.6), "brown", 0.7, 1.0, lit=0.3)
    A.put(blob((-14, -11), (-7, -17), (0, -18), (7, -17), (14, -11), (16.6, 0), (15, 9), (8, 16), (0, 18), (-8, 16), (-15, 9), (-16.6, 0)), "brown", 0.82, 1.3, lit=0.28, fall=8, dith=0.15, name="fc")
    A.put(blob((-15, -5), (-15, -19), (0, -21), (15, -19), (15, -5), (8, -11), (0, -12.6), (-8, -11)), "hairbr", 0.42, 0, lit=0.3, clip="fc")
    if st in ("glad", "sly"):
        for s in (-1, 1):
            shut(A, 6.6 * s, -1, 4)
    else:
        for s in (-1, 1):
            eye(A, 6.6 * s, -0.6, 5.6 if st != "agog" else 6.2, s, g, dict(watch=0.0, cross=0.34, agog=0.0)[st], 0.4 if st == "cross" else 0, "brown", 0.8, small=0.6 if st != "agog" else 0.4)
            brow(A, 6.8 * s, -8.6 + (2 if st == "cross" else 0), 3.8, s, 0.4 if st == "cross" else -0.1, "hairbr", 0.0, 1.1)
    for x, y in ((-10, 5), (-12, 7.4), (-8.4, 7.4), (10, 5), (12, 7.4), (8.4, 7.4)):
        A.dot(x, y, "skin", 0)
    A.put(ell(0, 4.6, 2.4, 2.0), "skin", 0.45, 0.7, lit=0.4, fall=2)
    if st in ("glad", "sly"):                                                  # it is IN there
        A.put(ell(-12.6, 9.4, 6.8, 6.4), "brown", 0.9, 1.0, lit=0.35, fall=5)
        A.put(ell(-12.6, 9.4, 3.2, 3.0), "green", 0.67, 0, lit=0.4, fall=3)
        mouth(A, "smile", 2, 10.6, 5.4)
    else:
        mouth(A, dict(watch="grin", cross="frown", agog="o")[st], 0, 10.0, 6.0)
        if st == "watch":
            A.put(box(-0.6, 8.6, 1.9, 11.6), "red", 0.0)
    crown_front(A, 0, -14, 13.5, 11, "crplum", -7, 5, 3)


def teen(A, st):
    g = gz("teen", st)
    A.put(blob((-22, 14), (-23, -6), (-15, -20), (0, -24), (15, -20), (23, -6), (22, 14), (14, 22), (-14, 22)), "blue", 0.36, 1.3, lit=0.4, fall=7, dith=0.4)
    A.put(blob((-15, -11), (-7, -17), (7, -17), (15, -11), (16.4, 2), (13, 12), (5, 19), (0, 20), (-5, 19), (-13, 12), (-16.4, 2)), "brown", 0.70, 1.3, lit=0.28, fall=9, dith=0.15, name="fc")
    if st == "agog":
        for s in (-1, 1):
            eye(A, 6.6 * s, 3.4, 5.6, s, g, 0, 0, "brown", 0.7, small=0.42)
    else:
        for s in (-1, 1):
            eye(A, 6.8 * s, 1, 5.0, s, g if st != "watch" else (0.1, 0.9), dict(watch=0.52, cross=0.4, glad=0.4, sly=0.5)[st], 0.3 if st == "cross" else 0.0, "brown", 0.70)
    A.put(blob((-18, 4), (-18, -14), (-8, -21), (8, -21), (18, -14), (17, 1), (12, -7), (9, 1.6), (4, -7), (0, 2.6), (-5, -6.4), (-9, 1.4), (-12, -6)), "hairbr",
          lambda X, Y: 0.42 + 0.3 * np.sin(X * 1.1 + Y * 0.3), 1.0, lit=0.45, fall=6, dith=0.3)
    A.put(strand([(0, 4), (1.6, 7.4), (-0.6, 8.4)], 0.7, 0.8), "brown", 0.2, clip="fc")
    mouth(A, dict(watch="flat", cross="frown", agog="o", glad="wry", sly="wry")[st], 0, 13.4 + (st == "agog"), 5.0)
    for s in (-1, 1):
        A.put(box(18.4 * s - 4, -5, 18.4 * s + 4, 9, 3.4), "red", 0.55, 1.2, lit=0.4, fall=3)
    crown_front(A, 0, -17, 15.5, 11, "crgold", 9)


def gdad(A, st):
    g = gz("gdad", st)
    for s in (-1, 1):
        A.put(ell(18 * s, 1, 4.6, 6.6), "rose", 0.5, 1.1, lit=0.3)
        A.put(ell(18.4 * s, 1.4, 2.0, 3.6), "skin", 0.33)
        A.put(blob((13 * s, -12), (18 * s, -12), (20 * s, -5), (15 * s, -4)), "white", 0.8, 1.0, lit=0.3)
    A.put(blob((-13, -14), (-6, -20), (6, -20), (13, -14), (16, -2), (15, 11), (9, 21), (0, 24), (-9, 21), (-15, 11), (-16, -2)), "rose", 0.55, 1.3, lit=0.28, fall=9, dith=0.15, name="fc")
    A.put(cap([(-8, -11.6), (8, -11.6)], 0.5) | cap([(-6, -9.2), (6, -9.2)], 0.45), "skin", 0.33, clip="fc")
    if st == "glad":
        for s in (-1, 1):
            shut(A, 6.6 * s, 0, 4, False)
    elif st == "sly":                                                          # asleep, or is he
        shut(A, -6.8, 0.6, 4.2, False)
        eye(A, 6.8, -0.4, 5.2, 1, (-0.9, 0.3), 0.40, 0, "rose", 0.5)
    else:
        for s in (-1, 1):
            eye(A, 6.7 * s, -0.4, 5.2 if st != "agog" else 6.2, s, g, dict(watch=0.34, cross=0.30, agog=0)[st], 0.4 if st == "cross" else 0, "rose", 0.5, small=0.5 if st != "agog" else 0.36)
    for s in (-1, 1):
        A.put(strand([(2.4 * s, -5.6 + (1.4 if st == "cross" else -5.4 if st == "agog" else 0)), (8 * s, -8.6 - (4 if st == "agog" else 0)), (14.6 * s, -5.4 - (3 if st == "agog" else 0))], 2.6, 1.2), "white", 0.85, 0.9, lit=0.35, fall=2)
    if st in ("agog", "cross"):
        mouth(A, "o" if st == "agog" else "shout", 0, 16.6, 6)
    A.put(blob((0, 8.6), (5, 8.4), (12, 11.6), (17.4, 16.8), (12.6, 17.6), (6, 15.8), (0, 13.4), (-6, 15.8), (-12.6, 17.6), (-17.4, 16.8), (-12, 11.6), (-5, 8.4)), "white",
          lambda X, Y: 0.80 + 0.22 * np.sin(np.abs(X) * 1.0 + Y * 0.4), 1.0, lit=0.35, fall=4, dith=0.3)
    A.put(ell(0, 6, 4.0, 4.4), "rose", 0.75, 1.0, lit=0.4, fall=3)
    crown_front(A, 0, -17.5, 14.5, 12, "crred", -9)


# =============================================================================================== Dickens ==
CAT = (30, 308)
MIX["crgreen3"] = [("green", 3), ("gold", 2)]


def paw(A, x, y, r=5.2, a=0):
    A.put(ell(x, y, r, r * 0.86, a), "white", 0.9, 1.1, lit=0.3, fall=4)
    for d in (-26, 14):
        b = math.radians(a + d)
        A.put(cap([(x + (r - 3.0) * cos(b), y + (r - 3.0) * sin(b)), (x + r * cos(b), y + r * sin(b))], 0.4), "wall", 0.0)


def cat(A, pose="peek"):
    """Dickens, a tuxedo, on a chair he was not offered. peek | reach | grab | smug | agog."""
    awe = pose == "awe"
    pose = "agog" if awe else pose
    agog = pose == "agog"
    A.put(strand([(-18, 24), (-22, 38), (-12, 46), (0, 44), (4, 36)], 4.4, 2.8), "black2", 0.45, 1.2, lit=0.45, fall=4)
    A.put(blob((-34, -14), (-18, -24), (-2, -20), (8, -6), (8, 12), (-2, 24), (-18, 27), (-34, 18)), "black2", 0.34, 1.3, lit=0.5, fall=10, dith=0.6)
    A.put(blob((2, -8), (10, -2), (11, 10), (4, 20), (-8, 22), (-4, 6)), "white", 0.86, 0.9, lit=0.3, fall=5)      # shirt front
    if pose in ("reach", "grab"):
        ex = [(2, 14), (22, 22), (44, 14), (66, -2), (82, -13)] if pose == "reach" else [(2, 14), (20, 24), (36, 20), (46, 8), (52, -2)]
        A.put(strand(ex, 7.4, 5.0), "black2", 0.40, 1.2, lit=0.55, fall=5, dith=0.5)
        hx, hy = ex[-1]
        if pose == "grab":
            drum(A, hx + 4, hy - 6, -50)
        A.put(taper((hx - 4, hy + 2.4), (hx, hy), 5.4, 5.6), "white", 0.80, 1.1, lit=0.3, fall=4)
        paw(A, hx + 5, hy - 2.6, 6.2, -25)
        paw(A, 8, -20, 5.0, 10)
    elif agog:
        paw(A, 20, 18, 5.6)
        paw(A, 24, -20, 5.6)
    elif pose == "peek":
        paw(A, 18, 20, 5.4, 10)
        paw(A, 20, 8, 5.4, 0)
    o = A.sub(2, -4, dict(peek=8, reach=12, grab=10, smug=-6, agog=0)[pose])   # the head
    for s in (-1, 1):
        A.put(poly([(5 * s, -12), (17.6 * s, -25.6), (19.6 * s, -4)]), "black2", 0.42, 1.3, lit=0.45, fall=5)
        A.put(poly([(9.6 * s, -12.6), (16 * s, -20.6), (16.8 * s, -8)]), "pink", 0)
        A.put(poly([(9.6 * s, -12.6), (13 * s, -16), (13.6 * s, -9)]), "fur", 1.0)
    A.put(blob((-19, 0), (-17, -10), (-8, -15), (8, -15), (17, -10), (19, 0), (18, 8), (10, 15), (0, 17), (-10, 15), (-18, 8)), "black2", 0.40, 1.3, lit=0.5, fall=9, dith=0.6, name="hd")
    for s in (-1, 1):                                                          # cheek tufts
        A.put(poly([(15 * s, 3), (22 * s, 6.4), (15.6 * s, 7.6), (20 * s, 11.6), (12 * s, 12)]), "black2", 0.40, 0)
    A.put(blob((0, -13), (1.8, -5), (3, 1), (10, 5), (11, 11), (5, 16.4), (0, 17), (-5, 16.4), (-11, 11), (-10, 5), (-3, 1), (-1.8, -5)), "white", 0.95, 0, lit=0.2, fall=6, clip="hd")
    if pose == "smug":
        for s in (-1, 1):
            shut(A, 8 * s, -2.4, 4.8, True, 1.1, "crgreen3")
    else:
        sm = dict(peek=(0.6, 0.0), reach=(0.95, -0.2), grab=(-0.5, 0.7), agog=(0, -0.6) if not awe else (1.1, 0.9))[pose]
        for s in (-1, 1):
            cx, cy, r = 8.3 * s, -2.4, 5.6 if not agog else 6.6
            e = ell(cx, cy, r, r * (0.94 if not agog else 1.05), 12 * s)
            ins = lambda X, Y, e=e: e.f(X, Y) < 0                                                         # noqa: E731
            top = lambda X, Y, cx=cx, cy=cy, r=r, s=s: Y - (cy - r * 0.45 + 0.15 * (X - cx) * s)           # noqa: E731
            A.put(e, "green", 1.0, 1.1)
            A.put(e, "gold", 0.67, mask=lambda X, Y: Y > cy + 1.6)
            pr = dict(peek=2.9, reach=3.4, grab=1.8, agog=1.4 if not awe else 4.0)[pose]
            A.put(ell(cx + sm[0] * 1.9, cy + sm[1] * 1.6, pr, max(3.4, pr) if not agog or awe else 1.6), "ink", 0, mask=ins)
            A.put(ell(cx + sm[0] * 1.9 - 1.5, cy + sm[1] * 1.6 - 1.7, 1.05), "wall", 1.0)
            if not agog:
                A.put(e, "fur", 0.0, mask=lambda X, Y: top(X, Y) < 0)
                A.put(e, "ink", 0.0, mask=lambda X, Y: np.abs(top(X, Y)) < 0.5)
    A.put(poly([(-2.6, 3.4), (2.6, 3.4), (0, 6.4)]), "pink", 0, 0.8)
    if agog:
        A.put(ell(0, 11.4, 3.0, 3.6), "red", 0.0, 0.8)
    else:
        A.put(strand([(-5.6, 9), (-2.8, 10.8), (0, 8.6)], 0.6, 0.6) | strand([(5.6, 9), (2.8, 10.8), (0, 8.6)], 0.6, 0.6) | cap([(0, 6), (0, 8.6)], 0.5), "ink", 0)
        if pose in ("reach", "smug"):
            A.put(ell(3.4 if pose == "reach" else -4.6, 11.6, 1.9, 2.4), "red", 1.0, 0.6)
    for s in (-1, 1):
        for k, yy in enumerate((5, 8.6, 12)):
            A.put(strand([(9 * s, 7 + k), (18 * s, yy), (27 * s, yy + 2 * (k - 1) - (6 if agog else 0))], 0.42, 0.3), "wall", 1.0)
        for k in range(2):
            A.dot(5.5 * s + 2 * k * s, 7.4 + k, "wall", 0)
    A.o = o
    o = A.sub(4, 17, 6)                                                        # a bow tie, naturally
    A.put(poly([(0, 0), (-9, -4.6), (-9, 4.6)]) | poly([(0, 0), (9, -4.6), (9, 4.6)]), "red", 0.5, 1.1, lit=0.4, fall=3)
    A.put(ell(0, 0, 2.4), "gold", 0.8, 0.9, lit=0.3)
    A.o = o
    if pose == "smug":                                                         # one bite gone
        A.put(strand([(6, 22), (20, 25), (30, 14)], 5.6, 4.8), "black2", 0.42, 1.2, lit=0.5, fall=4)
        drum(A, 33, 0, -78, 0.95)
        A.put(ell(29.5, -8, 3.4), "cream", 0.6, 0.6)
        paw(A, 33, 11, 5.8, -20)


def drum(A, x, y, rot, sc=1.0):
    o = A.sub(x, y, rot, sc)
    A.put(taper((8, 0), (20, 0), 2.0, 1.7), "linen", 0.8, 1.0, lit=0.3)
    A.put(ell(20.6, -1.8, 2.3) | ell(20.6, 1.8, 2.3), "linen", 0.8, 0.9, lit=0.3)
    A.put(blob((-14, 0), (-10, -8), (0, -8.6), (9, -3.4), (11, 0), (9, 3.4), (0, 8.6), (-10, 8)), "bake", 0.56, 1.2, lit=0.45, fall=6, dith=0.5)
    A.put(strand([(-9, -3.6), (-3, -5.6), (3, -4.2)], 1.1, 0.5), "cream", 1.0)
    A.o = o


# ================================================================================================= Santa ==
SANTA = (160, 50)


def santa(A, pose="in"):
    """At the head of the table, asleep with his head back. in | out: his breath; wake: he has seen something."""
    out, wake = pose == "out", pose == "wake"
    A.put(blob((-60, 22), (-44, 8), (-20, 2), (20, 2), (44, 8), (60, 22), (62, 44), (40, 54), (-40, 54), (-62, 44)), "santa", 0.42, 1.4, lit=0.3, fall=10, dith=0.5, name="bo")
    for s in (-1, 1):                                                          # braces, green
        A.put(strand([(26 * s, 4), (30 * s, 28), (26 * s, 56)], 3.6, 3.6), "green", 0.4, 1.0, lit=0.3, fall=3, clip="bo")
    for s in (-1, 1):
        A.put(strand([(50 * s, 20), (68 * s, 38), (62 * s, 56), (52 * s, 64)], 12.0, 8.6), "santa", 0.45 if s < 0 else 0.34, 1.4, lit=0.34, fall=9, dith=0.5)
        A.put(strand([(58 * s, 54), (50 * s, 65)], 9.6, 9.6), "white", 0.85, 1.2, lit=0.4, fall=5, dith=0.3)
        A.put(ell(46 * s, 71, 8.6, 7.6), "rose", 0.66, 1.2, lit=0.35, fall=6, name="hn")
        for k in range(3):
            A.put(strand([(46 * s - 5 + 4.4 * k, 73), (46 * s - 5.4 + 4.5 * k, 79)], 0.45, 0.45), "skin", 0.33)
    o = A.sub(48, 80, 24)                                                      # the last of the sherry
    A.put(ell(0, 0, 8.6, 7.6), "blue", 0.9, 1.1, lit=0.4, fall=2)
    A.put(ell(0.6, 1.0, 6.6, 5.6), "gold", 0.67, 0, lit=-0.4, fall=3)
    A.put(strand([(-5.6, 1), (-4.4, -3), (0, -5)], 0.7, 0.6), "wall", 1.0)
    A.o = o
    A.sub(0, 0, 5 if not wake else 0)                                          # the face, turned to the ceiling
    A.put(blob((-26, 12), (-29, -4), (-24, -20), (-10, -28), (10, -28), (24, -20), (29, -4), (26, 12)), "white", lambda X, Y: 0.72 + 0.25 * np.sin(np.hypot(X, Y) * 0.8 + 2 * np.sin(np.arctan2(Y, X) * 6)), 1.4, lit=0.4, fall=8, dith=0.5)
    for s in (-1, 1):
        A.put(ell(24.4 * s, 0, 4.4, 5.6), "rose", 0.6, 1.1, lit=0.3)
    A.put(blob((-21, -6), (-16, -19), (0, -23), (16, -19), (21, -6), (22, 6), (14, 16), (-14, 16), (-22, 6)), "rose", 0.72, 1.3, lit=0.26, fall=10, dith=0.15, name="fc")
    for s in (-1, 1):
        A.put(ell(14 * s, 5.4, 6.0, 4.6), "pink", 0, clip="fc")
        A.put(ell(14 * s, 6.0, 3.4, 2.4), "red", 1.0, clip="fc")
    h = 4.0 if out else 0.0                                                    # the beard: over the edge of the table; it goes up and down
    A.put(blob((-23, 2), (-27, 14), (-25, 28 - h), (-17, 42 - h), (-8, 51 - h), (1, 56 - h * 1.6), (9, 50 - h), (18, 42 - h), (25, 28 - h), (27, 14), (23, 2), (14, 9), (0, 11), (-14, 9)), "white",
          lambda X, Y: 0.74 + 0.26 * np.sin(X * 0.42 * (1 + 0.010 * Y) + 1.6 * np.sin(Y * 0.17 + X * 0.1)), 1.4, lit=0.45, fall=9, dith=0.5, name="be")
    for k in range(7):
        x = -18 + 6 * k
        A.put(strand([(x * 0.7, 20), (x * 0.95 + 2 * sin(k), 31 - h * .6), (x * 0.62, 43 - abs(x) * 0.30 - h)], 0.9, 0.4), "wall", 0.67 if k % 2 else 0.33, clip="be")
    if wake:
        for s in (-1, 1):
            eye(A, 8 * s, -4, 6.2, s, (0, 0.8), 0.0, 0, "rose", 0.7, small=0.4)
        mouth(A, "o", 0, 18, 9)
    else:
        for s in (-1, 1):
            shut(A, 8.4 * s, -3, 5.0, False, 0.9)
            A.put(strand([(4 * s, -7.0), (9 * s, -8.6), (13 * s, -6.4)], 0.5, 0.5), "skin", 0.33)
        A.put(ell(0, 18.6 if not out else 18, 4.0 if not out else 5.6, 3.2 if not out else 6.2), "red", 0.0, 1.0)
        if out:
            A.put(ell(0, 21.6, 3.4, 2.4), "red", 1.0)
    for s in (-1, 1):
        A.put(strand([(3 * s, -12 - (4 if wake else 0)), (9 * s, -15.4 - (4 if wake else 0)), (16 * s, -11 - (3 if wake else 0))], 3.2, 1.8), "white", 0.92, 1.0, lit=0.35, fall=3)
    u = -2.0 if out else 0.0
    A.put(blob((0, 9 + u), (6, 7.6 + u), (14, 10 + u), (23, 9 + u * 2), (26, 13 + u * 2), (18, 17.6 + u), (8, 17 + u), (0, 13.4 + u), (-8, 17 + u), (-18, 17.6 + u), (-26, 13 + u * 2), (-23, 9 + u * 2), (-14, 10 + u), (-6, 7.6 + u)), "white",
          lambda X, Y: 0.86 + 0.2 * np.sin(np.abs(X) * 0.7 + Y * 0.5), 1.1, lit=0.4, fall=5, dith=0.4)
    A.put(ell(0, 4.6, 6.0, 5.2), "red", 0.95, 1.1, lit=0.4, fall=4)
    A.put(ell(-2, 2.4, 1.6, 1.2), "wall", 1.0)
    crown_front(A, 3, -21, 21, 15, "crblue", 9, 6, 4)
    A.at(*SANTA)
# ================================================================================================ the slates ==
def slate(P, x0, l0, x1, l1, seed=1):
    """A split slate, its edges chipped: the cheese board. What is written on it is chalk."""
    X, Y = P.X, P.Y
    n = 2.2 * (S.noise(X, Y, 9, seed) - 0.5) + 1.4 * (S.noise(X, Y, 3.4, seed + 1) - 0.5)
    d = E.sd_box(X, Y, x0 + 3, l0 * A_ + 3, x1 - 3, l1 * A_ - 3) - 3 + n
    P.sh |= (E.sd_box(X - 3.5, Y - 4, x0 + 3, l0 * A_ + 3, x1 - 3, l1 * A_ - 3) - 3 + n < 0)
    dim(P)
    P.pix(d < 1.0, "ink", 0)
    P.pix(d < 0, "fur", 0.0)
    P.pix((d < 0) & (d > -2.6) & ((X - 160) * 0.3 + (Y - (l0 + l1) / 2 * A_) < 0), "wall", 0.33 * (S.noise(X, Y, 3, 7) > 0.35), 0)
    P.pix((d < 0) & (d > -1.1) & ((X - 160) * 0.3 + (Y - (l0 + l1) / 2 * A_) < 0) & (S.noise(X, Y, 5, 9) > 0.4), "wall", 0.67)
    P.pix((d < -2.6) & (S.noise(X, Y * 3, 7, 12) > 0.72), "fur", 1.0)


def cheeseboard(P):
    slate(P, 76, D1 - 8, 244, D1 + 56, 3)
    P.at(84, D1 + 2)                                                           # grapes, running off the corner
    for k, (x, y) in enumerate(((4, -12), (-4, -9), (9, -5), (1, -4), (-8, -2), (5, 3), (-3, 4), (-10, 6), (2, 10), (-6, 11), (-1, 17))):
        P.put(ell(x, y, 5.0), "plum", 0.5 if k % 3 else 0.25, 0.9, lit=0.55, fall=5, dith=0.4)
        P.dot(x - 1.8, y - 1.8, "pink", 0)
    P.put(strand([(4, -14), (7, -20), (5, -24)], 1.2, 1.0), "oak", 0.8, 0.8)
    P.at(234, D1 + 42)                                                         # blue cheese, and a hard one
    P.put(poly([(-10, 12), (13, 9), (6, -15)]), "linen", 0.55, 1.2, lit=0.4, fall=5, name="ch")
    for x, y in ((0, 4), (5, -4), (3, 6), (-5, 9), (8, 5), (4, -9)):
        P.put(strand([(x, y), (x + 2, y + 1.6), (x + 1, y + 3)], 0.8, 0.5), "blue", 0.33, clip="ch")
    P.put(strand([(-10, 12), (13, 9)], 1.7, 1.7), "goose", 0.67, clip="ch")
    P.at(236, D1 + 8)
    P.put(blob((-9, -8), (7, -10), (10, 0), (8, 10), (-8, 9)), "gold", 0.62, 1.2, lit=0.4, fall=5, name="ch")
    for x, y, r in ((-3, -3, 2.2), (4, 2, 1.6), (-2, 5, 1.5)):
        P.put(ell(x, y, r), "gold", 0.33, clip="ch")
    P.at(82, D1 + 45)                                                          # biscuits
    for x, y, a in ((-3, 5, 10), (2, -3, -16)):
        o = P.sub(x, y, a)
        P.put(box(-8, -8, 8, 8, 1.6), "goose", 0.85, 1.1, lit=0.3, fall=3)
        for i in (-4, 0, 4):
            for j in (-4, 0, 4):
                P.dot(i, j, "goose", 1)
        P.o = o


def chalkslate(P):
    """The children's slate, on which the after-dinner games are scored."""
    x0, x1, y0, y1 = 86, 234, (D2 - 7) * A_, (D2 + 55) * A_
    P.at(0, 0)
    shadow(P, box(x0, y0, x1, y1, 5), 5)
    dim(P)
    P.put(box(x0, y0, x1, y1, 6), "wood_", lambda X, Y: 0.62 + 0.22 * (S.noise(X * 0.3, Y * 2.2, 3, 4) - 0.5), 1.3, lit=0.45, fall=3, dith=0.4)
    P.put(box(95, D2 * A_ - 1.2, 225, (D2 + 48) * A_ + 1.2, 0.5), "ink", 0)
    for x in (x0 + 5, x1 - 5):
        for y in (y0 + 5, y1 - 5):
            P.put(ell(x, y, 1.7), "gold", 0.7, 0.8, lit=0.4)
    P.text(160, D2 + 49, "OS8088", "oak", 1, E.F3, centre=True)
    P.at(92, D2 - 4)
    holly(P, 0, 0, -30, 1.1, 3)


MIX["wood_"] = [("oak", 3), ("oak", 4), ("oak", 5), ("goose", 3)]


# ======================================================================================= the head of the room ==
def fir(P, cx, cl, R=60):
    """The tree from above: boughs in tiers, light tips, the darkest dark between them."""
    P.at(cx, cl)
    P.put(ell(0, 0, R * 0.92), "fir", 0.0)
    n = 0
    for tier, (r1, m) in enumerate(((R, 26), (R * 0.80, 21), (R * 0.60, 16), (R * 0.40, 11), (R * 0.22, 7))):
        for k in range(m):
            a = (k + 0.5 * (tier % 2)) * TAU / m + 0.1 * tier
            r = r1 * (0.92 + 0.14 * float(S.hash2(k, tier, 3)))
            c, s = cos(a), sin(a)
            v = 0.34 + 0.09 * tier
            for q in np.arange(0.35, 1.0, 0.11):
                for w in (-1, 1):
                    L = (1.15 - q) * r * 0.42 + 3
                    b = a + w * 0.62
                    P.put(taper((q * r * c, q * r * s), (q * r * c + L * cos(b), q * r * s + L * sin(b)), 1.3, 0.5), "fir", v + (0.33 if (c + s) < 0 else 0.0) * (n % 2), 0)
                    n += 1
            P.put(taper((r * 0.2 * c, r * 0.2 * s), (r * c, r * s), 1.0, 0.6), "fir", min(1, v + 0.33))
    for k, (r, a, rp) in enumerate(((50, 150, "red"), (44, 105, "gold"), (48, 195, "blue"), (30, 130, "blue"), (32, 175, "red"), (52, 125, "blue"), (26, 95, "red"), (54, 172, "gold"), (36, 80, "gold"))):
        x, y = r * cos(math.radians(a)), r * sin(math.radians(a))
        P.put(ell(x, y, 4.6), rp, 0.5, 1.0, lit=0.55, fall=5, dith=0.3)
        P.dot(x - 1.6, y - 1.8, "wall", 3)
    pts = []
    for k in range(10):
        r = 13 if k % 2 == 0 else 5.6
        pts.append((r * cos(k * TAU / 10 - 1.7), r * sin(k * TAU / 10 - 1.7)))
    P.put(poly(pts), "gold", 0.70, 1.2, lit=0.4, fall=4)
    for k in range(5):
        a = 2 * k * TAU / 10 - 1.7
        P.put(cap([(0, 0), (11 * cos(a), 11 * sin(a))], 0.4), "gold", 1.0)


def parcel(P, x, l, w, h, rot, rp, rib, v=0.5):
    P.at(x, l, 1, rot)
    shadow(P, box(-w, -h, w, h, 1), 6)
    dim(P)
    P.at(x, l, 1, rot)
    P.put(box(-w, -h, w, h, 1.2), rp, v, 1.3, lit=0.35, fall=3, name="pk")
    for i in range(-3, 4):
        for j in range(-3, 4):
            P.put(ell(i * 8 + 4 * (j % 2), j * 7, 1.1), rp, min(1, v + 0.34), clip="pk")
    P.put(box(-2.4, -h, 2.4, h) | box(-w, -2.4, w, 2.4), rib, 0.62, 0.6, clip="pk")
    for s in (-1, 1):
        P.put(blob((0, 0), (5 * s, -7), (11 * s, -6), (10 * s, 2)), rib, 0.72, 1.0, lit=0.4, fall=3)
        P.put(blob((0, 0), (4 * s, 3), (9 * s, 10), (4 * s, 9)), rib, 0.5, 0.9, lit=0.3, fall=3)
    P.put(ell(0, 0, 2.8), rib, 0.9, 0.9, lit=0.3)


def chairback(P):
    """Santa's: carved, and padded in green."""
    P.at(160, 40)
    P.put(blob((-68, 42), (-70, 14), (-52, -8), (-26, -17), (0, -20), (26, -17), (52, -8), (70, 14), (68, 42)), "oak", lambda X, Y: 0.62 + 0.2 * np.sin(np.hypot(X, Y * 1.6) * 0.5), 1.5, lit=0.5, fall=5, dith=0.5)
    P.put(blob((-59, 46), (-60, 17), (-44, 0), (0, -10), (44, 0), (60, 17), (59, 46)), "vel", 0.55, 1.2, lit=-0.4, fall=6, dith=0.6)
    for k in range(9):
        a = math.pi * (1.06 + 0.11 * k)
        P.put(ell(64.5 * cos(a), 16 + 31 * sin(a), 2.0), "gold", 0.67, 0.9, lit=0.5)


def chair(P, x, l, side):
    P.at(x, l, 1, 0, side < 0)
    P.put(blob((-29, -24), (-23, -26), (-20, 0), (-23, 26), (-29, 24)), "oak", 0.72, 1.3, lit=0.5, fall=4, dith=0.4)


# =========================================================================================== your own place ==
PIVL, PIVR, FL = (105, 590), (215, 590), 44.0
YOU = (160, 632)


def coat(P):
    """The place on your left is Santa's coat's: hung over the back of the chair, his hat on the seat."""
    P.at(17, 520)
    P.put(blob((-26, -34), (-10, -36), (6, -30), (12, -8), (11, 14), (4, 32), (-14, 36), (-26, 30)), "santa", lambda X, Y: 0.46 + 0.16 * np.sin(Y / 4.5 + X / 9), 1.4, lit=0.4, fall=10, dith=0.5, name="ct")
    P.put(strand([(-4, -36), (0, -12), (-2, 12), (-8, 37)], 4.6, 4.6), "white", lambda X, Y: 0.8 + 0.3 * (S.noise(X, Y, 3, 2) - 0.5), 1.0, lit=0.4, fall=4, dith=0.3)
    for y in (-20, -2, 16):
        P.put(ell(6.4, y, 2.3), "gold", 0.67, 1.0, lit=0.5)
    P.at(24, 548)
    P.put(blob((-14, 6), (-12, -8), (0, -14), (12, -10), (20, 0), (24, 10), (14, 8), (8, 10)), "santa", 0.62, 1.3, lit=0.45, fall=8, dith=0.4)
    P.put(strand([(-16, 8), (-2, 13), (12, 10)], 5.2, 4.8), "white", lambda X, Y: 0.85 + 0.3 * (S.noise(X, Y, 3, 2) - 0.5), 1.2, lit=0.4, fall=4)
    P.put(ell(25, 12, 5.0), "white", 0.9, 1.1, lit=0.4, fall=4)


def mat(P):
    X, Y = P.X, P.Y
    d = E.sd_box(X, Y, 88, 556 * A_ + 6, 232, 700 * A_) - 6
    P.sh |= E.sd_box(X - 2, Y - 3, 88, 556 * A_ + 6, 232, 700 * A_) - 6 < 0
    dim(P)
    c = 6.0
    i, j = np.floor(X / c), np.floor(Y / c)
    fx, fy = X / c - i, Y / c - j
    up = (i + j) % 2 == 0
    v = np.where(up, 0.55 + 0.35 * np.sin(fx * math.pi) - 0.35 * (np.abs(fy - 0.5) > 0.42) - 0.12 * (np.abs(fy * 3 % 1 - 0.5) > 0.36), 0.42 + 0.30 * np.sin(fy * math.pi) - 0.35 * (np.abs(fx - 0.5) > 0.42) - 0.12 * (np.abs(fx * 3 % 1 - 0.5) > 0.36))
    L = np.exp(-((X - 160) / 90) ** 2 - ((Y - 575 * A_) / 60) ** 2)
    P.pix(d < 1.2, "ink", 0)
    P.pix(d < 0, "mat", np.clip(v * (0.40 + 0.75 * L), 0, 1), 0.5)
    P.pix((d < 0) & (d > -4.6), "green", np.clip(0.30 + 0.33 * ((np.floor((X + Y) / 4) % 2) == 0), 0, 1))
    P.pix((d < -4.6) & (d > -5.8), "gold", 0.4)


def yourplate(P):
    P.at(*YOU)
    shadow(P, ell(0, 0, 58), 5)
    dim(P)
    P.put(ell(0, 0, 58), "chinaw", lambda X, Y: 0.74 - 0.006 * X - 0.006 * Y, 1.3, lit=0.35, fall=5, dith=0.4)
    P.put(ell(0, 0, 55.6) - ell(0, 0, 54.0), "gold", 0.67)
    P.put(ell(0, 0, 40), "chinaw", lambda X, Y: 0.60 + 0.007 * (X + Y), 0, dith=0.4)
    P.put(ell(0, 0, 41) - ell(0.8, 1.2, 40), "wall", 0.33)
    for k in range(15):                                                        # a wreath on its rim
        a = 180 + (k + 0.5) * 12
        x, y = 47.6 * cos(math.radians(a)), 47.6 * sin(math.radians(a))
        leaf(P, x - 3 * cos(math.radians(a + 90)), y - 3 * sin(math.radians(a + 90)), a + 68, 8, 2.8, 0.42)
        if k % 2:
            P.put(ell(x + 2.6 * cos(math.radians(a + 90)), y + 2.6 * sin(math.radians(a + 90)), 1.8), "red", 0.5, 0.7, lit=0.4)
    P.put(blob((-36, -6), (-30, -20), (-10, -27), (12, -25), (30, -14), (34, 2), (20, 12), (-24, 12)), "gravyr", 0.62, 0, lit=0.25, fall=3, dith=0.4)
    P.put(blob((-33, 6), (-32, -10), (-20, -16), (-8, -8), (-10, 6), (-22, 14)), "goose", lambda X, Y: 0.60 + 0.12 * np.sin(X * 0.9 + Y * 0.5), 1.1, lit=0.35, fall=5)
    P.put(strand([(-31, -8), (-21, -14), (-10, -8)], 1.5, 1.2), "cream", 0.5)
    for x, y, a in ((14, -8, 20), (24, 0, -30), (12, 4, 60)):
        P.put(ell(x, y, 7.6, 6.0, a), "bake", 0.70, 1.1, lit=0.45, fall=5, dith=0.4)
        P.put(strand([(x - 4, y - 2), (x - 1, y - 3.6), (x + 3, y - 3)], 0.8, 0.5), "cream", 1.0)
    for k in range(3):
        P.put(taper((-6 + 4.4 * k, 1), (-3 + 4.4 * k, 12), 2.4, 1.0), "goose", 0.67, 0.9, lit=0.35)


MIX["chinaw"] = [("wall", 1), ("china", 0), ("wall", 2), ("china", 1), ("wall", 3)]


def sproutdraw(A, x, y, r=8.0, rot=0):
    """One, not a ball: on a plate."""
    o = A.sub(x, y, rot)
    A.put(ell(0, 0, r, r * 0.95), "sprout", lambda X, Y: 0.58 - 0.02 * (X + Y), 1.1, lit=0.4, fall=6, dith=0.4, name="sp")
    A.put(strand([(-r, -1), (-r * .2, -r * .6), (r * .5, -r * .2), (r * .9, r * .5)], 0.6, 0.6) | strand([(-r * .3, r), (0, r * .1), (-r * .2, -r * .6)], 0.6, 0.6), "sprout", 0.33, clip="sp")
    A.put(strand([(r * .2, r * .8), (r * .3, r * .2), (r * .1, -r * .3)], 0.5, 0.4) | strand([(-r * .7, r * .4), (-r * .5, -r * .1)], 0.5, 0.4), "sprout", 1.0, clip="sp")
    A.put(ell(-r * .35, -r * .45, r * .22, r * .16), "cream", 1.0)
    A.o = o


def sleeve(P, s):
    """Your own arms, in the jumper you were given."""
    x = lambda v: 160 + s * v                                                                             # noqa: E731
    pts = [(x(150), 676 * A_), (x(116), 640 * A_), (x(72), 604 * A_)]
    P.at(0, 0)
    sh = strand(pts, 27, 17)
    shadow(P, sh, 5)
    dim(P)
    ax, ay = x(72) - x(116), (604 - 640) * A_
    L = math.hypot(ax, ay)
    ax, ay = ax / L, ay / L

    def knit(X, Y):
        u = (X - x(116)) * ax + (Y - 640 * A_) * ay
        w = -(X - x(116)) * ay + (Y - 640 * A_) * ax
        return u, w
    P.put(sh, "knit", lambda X, Y: 0.48 + 0.16 * (np.sin(knit(X, Y)[1] * 1.9) * np.sin(knit(X, Y)[0] * 1.9 + np.abs(np.sin(knit(X, Y)[1] * 0.95)) * 2)), 1.4, lit=0.35, fall=12, dith=0.5, name="sl")
    for a, b, rp, v in ((12, 14, "wall", 1.0), (30, 32, "wall", 1.0)):
        P.put(sh, rp, v, clip="sl", mask=lambda X, Y: (knit(X, Y)[0] > a) & (knit(X, Y)[0] < b))
    # a row of snowflakes and one of trees, stitched
    P.put(sh, "wall", 1.0, clip="sl", mask=lambda X, Y: ((np.abs((knit(X, Y)[1] + 40) % 12 - 6) < 1) & (np.abs(knit(X, Y)[0] - 22) < 5)) | ((np.abs((knit(X, Y)[1] + 40) % 12 - 6) < 4.4) & (np.abs(knit(X, Y)[0] - 22) < 1)) |
          (np.abs(np.abs((knit(X, Y)[1] + 40) % 12 - 6) - np.abs(knit(X, Y)[0] - 22)) < 0.7) & (np.abs(knit(X, Y)[0] - 22) < 3.6))
    P.put(sh, "red", 0.5, clip="sl", mask=lambda X, Y: (np.abs((knit(X, Y)[1] + 40) % 8 - 4) < 2) & (np.abs(knit(X, Y)[0] - 37) < 2))
    P.put(sh, "red", 0.5, clip="sl", mask=lambda X, Y: (np.abs((knit(X, Y)[1] + 36) % 8 - 4) < 2) & (np.abs(knit(X, Y)[0] - 7) < 2))


def hand(A, s):
    """Your hand on the fork (s -1) or the knife (1). The flipper turns inside it."""
    x, l = PIVL if s < 0 else PIVR
    A.at(x, l, 1, 0, s > 0)
    A.put(strand([(-22, 20), (-14, 12)], 13.5, 12), "knit", lambda X, Y: 0.40 + 0.40 * (np.floor((X - Y) * 0.34) % 2), 1.3, lit=0.3, fall=5, name="cf")
    A.put(blob((-17, 5), (-13, -5), (-4, -9.6), (3, -7), (5, 0), (4, 8), (-3, 13.4), (-12, 13.6)), "skin", 0.68, 1.3, lit=0.34, fall=8, dith=0.2, name="hn")
    for k, (x0, y0, x1, y1, r) in enumerate(((-3, 9.6, 4.6, 13.6, 2.9), (-1, 5.4, 7.6, 9.4, 3.2), (0, 1, 8.8, 4.6, 3.3))):       # fingers, curled under
        A.put(taper((x0, y0), (x1, y1), r, r - 0.3), "skin", 0.66 + 0.05 * k, 1.0, lit=0.4, fall=3)
        A.put(ell(x0 - 1, y0 - 0.8, 1.3, 1.0), "skin", 1.0)
    A.put(strand([(-7, -4.6), (3, -7.4), (14, -3.4)], 3.6, 3.0), "skin", 0.74, 1.1, lit=0.4, fall=3.4)                         # one along the back of it
    A.put(ell(13.4, -4.2, 2.1, 1.5, 24), "skin", 1.0, 0.5)
    A.put(cap([(2.6, -9.6), (3.4, -6)], 0.35) | cap([(4.4, -9.4), (5.2, -6)], 0.35), "skin", 0.33)


def cracker(A, x, l, rot, L=33, rp="red", rib="gold", half_=0, mot=1):
    """A Christmas cracker. half_: -1 or 1, only that end of it, torn."""
    A.at(x, l, 1, rot)
    clipm = None if not half_ else (lambda X, Y: X * half_ > 2.5 + 1.8 * np.sin(Y * 2.1) + 1.4 * np.sin(Y * 1.1 + 1))
    for s in (-1, 1):
        if half_ and s != half_:
            continue
        A.put(poly([(s * 19, -4), (s * L, -9.5), (s * (L - 2), -6), (s * (L + 2.5), -3), (s * (L - 1), 0), (s * (L + 2.5), 3), (s * (L - 2), 6), (s * L, 9.5), (s * 19, 4)]), rib, lambda X, Y: 0.55 + 0.35 * np.sin(Y * 1.5), 1.2, lit=0.3, fall=3, dith=0.3)
        A.put(box(min(s * 17, s * 21), -4.4, max(s * 17, s * 21), 4.4, 1.5), rib, 0.95, 1.0, lit=0.4)
    A.put(box(-18, -8.6, 18, 8.6, 2.4), rp, lambda X, Y: 0.60 - 0.055 * Y, 1.2, lit=0.3, fall=3, dith=0.4, name="bd", mask=clipm)
    for q in (-14, 14):
        A.put(box(q - 1.8, -9, q + 1.8, 9), rib, lambda X, Y: 0.72 - 0.05 * Y, clip="bd")
    if mot and not half_:
        holly(A, 0, 1.5, 0, 0.72, 3)


def boat(A):
    """Gravy, in silver."""
    A.put(strand([(-16, 0), (-25, -5), (-24, 6), (-15, 5)], 1.8, 1.8), "steel", 0.8, 1.0, lit=0.5, fall=2)
    A.put(blob((-18, 0), (-13, -10), (2, -12), (14, -8), (25, -1), (14, 7), (2, 12), (-13, 10)), "steel", 0.72, 1.3, lit=0.45, fall=5, dith=0.4)
    A.put(blob((-13, 0), (-9, -6.6), (2, -8), (11, -5.4), (18, -1), (11, 4.6), (2, 8), (-9, 6.6)), "gravyr", 0.5, 0.8, lit=-0.4, fall=4, dith=0.5)
    A.put(strand([(-7, -3), (-2, -5), (5, -4.4)], 1.1, 0.6), "goose", 1.0)


def basket(A):
    """Rolls, in a wicker basket with a cloth in it."""
    A.put(ell(0, 0, 24, 19), "wick", lambda X, Y: 0.5 + 0.4 * np.sin(np.arctan2(Y, X) * 22) * np.sin(np.hypot(X, Y * 1.26) * 1.4), 1.3, lit=0.4, fall=5, dith=0.4)
    A.put(blob((-19, -3), (-12, -13), (-2, -11), (8, -15), (18, -5), (16, 6), (7, 13), (-3, 11), (-13, 12)), "white", 0.80, 1.0, lit=0.35, fall=4, dith=0.4)
    for x, y, a in ((-7, -4, 20), (6, -5, -30), (0, 5, 5)):
        A.put(ell(x, y, 8.6, 6.2, a), "bake", 0.70, 1.1, lit=0.45, fall=6, dith=0.5)
        A.put(strand([(x - 4, y - 1.4), (x, y - 2.4), (x + 4, y - 1.4)], 0.8, 0.6), "cream", 1.0)


def bowl(A, what):
    A.put(ell(0, 0, 18, 16), "white", 0.76, 1.3, lit=0.4, fall=4, dith=0.3)
    A.put(ell(0, 0, 15.4, 13.6) - ell(0, 0, 14.4, 12.6), "red" if what != "berries" else "blue", 0.5)
    if what == "sprouts":
        for k, (x, y) in enumerate(((-7, -3), (0, -7), (7, -3), (4, 4), (-4, 4), (0, -1))):
            sproutdraw(A, x, y, 5.4, k * 70)
    elif what == "carrots":
        for k in range(8):
            a = k * 40
            o = A.sub(4.5 * cos(k * 2.2), 4 * sin(k * 2.2), a)
            A.put(taper((-5, 0), (6, 0), 2.6, 1.0), "ging", 0, 0.8)
            A.put(cap([(-4, -1), (2, -0.8)], 0.5), "goose", 1.0)
            A.o = o
    else:
        A.put(ell(0, 0, 12, 10.6), "red", 0.2, 0.7)
        for k in range(17):
            a, r = k * 2.4, 2.2 * math.sqrt(k)
            A.put(ell(r * cos(a) * 1.05, r * sin(a) * .95, 2.3), "red", 0.5, 0.6, lit=0.5, fall=2)


# ============================================================================================== the flippers ==
def tool(A, look):
    """A flipper, along +x from its pivot. The ball meets a capsule 6 thick and 44 long."""
    L = FL
    if look == "fork":
        A.put(taper((-7, 0), (14, 0), 4.0, 2.6), "steel", lambda X, Y: 0.74 - 0.10 * Y, 1.2, lit=0.3, fall=3, dith=0.3)
        A.put(taper((12, 0), (25, 0), 2.7, 3.6), "steel", lambda X, Y: 0.74 - 0.10 * Y, 1.2, lit=0.3, fall=3)
        A.put(blob((21, -1.5), (26, -6.4), (33, -7.6), (35, 0), (33, 7.6), (26, 6.4), (21, 1.5)), "steel", lambda X, Y: 0.78 - 0.045 * Y, 1.2, lit=0.4, fall=4, dith=0.4)
        for q in (-6.1, -2.05, 2.05, 6.1):
            A.put(taper((31, q), (L + 6, q * 0.94), 1.7, 1.0), "steel", 0.95 if q < 0 else 0.75, 0.9, lit=0.3, fall=1.5)
        A.put(strand([(-6, -1.4), (8, -1), (19, -0.8)], 0.7, 0.5), "wall", 1.0)
        A.put(strand([(26, -3.6), (31, -4.6)], 0.8, 0.5), "wall", 1.0)
    elif look == "knife":
        A.put(taper((-6, 0), (15, 0), 4.6, 4.4), "linen", lambda X, Y: 0.72 - 0.07 * Y, 1.3, lit=0.35, fall=4, dith=0.4)
        A.put(box(13, -4.6, 17.4, 4.6, 0.6), "gold", 0.8, 1.0, lit=0.4)
        A.put(blob((17, -4), (30, -6.6), (44, -6.6), (50, -2), (50, 3), (44, 5.4), (30, 5.2), (17, 4)), "steel", 0.76, 1.2, lit=0.3, fall=3)
        A.put(strand([(19, 3), (32, 4), (47, 3)], 0.9, 0.9), "steel", 0.45)
        A.put(blob((24, -3.6), (40, -4.6), (45, -3), (30, -1)), "wall", 1.0)
    elif look == "ladle":
        A.put(taper((-10, 0), (32, 0), 2.6, 3.2), "steel", lambda X, Y: 0.74 - 0.12 * Y, 1.2, lit=0.3, fall=3)
        A.put(ell(-10, 0, 4.4) - ell(-10, 0, 1.6), "steel", 0.75, 1.0, lit=0.4)
        A.put(ell(40, 0, 11.6, 9.8), "steel", 0.78, 1.3, lit=0.5, fall=3)
        A.put(ell(40, 0, 8.8, 7.2), "gravyr", 0.5, 0.6, lit=-0.4, fall=4, dith=0.4)
        A.put(strand([(34, -2), (37, -4.4), (42, -4.6)], 0.9, 0.6), "goose", 1.0)
    else:                                                                      # a cake slice
        A.put(taper((-12, 0), (12, 0), 4.4, 3.6), "wood_", 0.5, 1.2, lit=0.4, fall=3, dith=0.4)
        for x in (-6, 3):
            A.put(ell(x, 0, 1.2), "gold", 0.9)
        A.put(box(10, -2.6, 18, 2.6, 1), "steel", 0.75, 1.0, lit=0.3)
        A.put(poly([(16, -4), (27, -8.4), (51, -1.4), (51, 1.4), (27, 8.4), (16, 4)]), "steel", lambda X, Y: 0.76 - 0.03 * Y, 1.3, lit=0.4, fall=3, dith=0.3)
        for x, h in ((25, 4.4), (31, 3.6), (37, 2.6)):
            A.put(cap([(x, -h), (x + 2, h)], 0.9), "ink", 0)
        A.put(strand([(20, -4), (28, -6.4), (44, -2.4)], 0.7, 0.5), "wall", 1.0)


PIV = {"left": (PIVL, 28, -28, "fork"), "right": (PIVR, 152, 208, "knife"), "left2": ((47, 414), 24, -24, "ladle"), "right2": ((271, 346), 156, 204, "slice")}


class Dinner(X_.Yule):
    def index(self, gain=0.0):
        return super().index(0.0)

    def colours(self, ix, zone=None):
        tab = np.zeros((256, 3), np.float32)
        tab[:len(E.TABLE)] = E.TABLE
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix] / 255.0

    def flipper_frames(self, q, n=5):
        out = []
        for k in range(n):
            A = Art(0, max(0, int(q["piv"][1]) - 56), 320, min(self.h, int(q["piv"][1]) + 50))
            A.at(q["piv"][0], q["piv"][1], 1, q["rest"] + (q["up"] - q["rest"]) * k / (n - 1))
            tool(A, q["look"])
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out

    def whole(self, idx, path, scenes=None, sx=1, sec=0.4):
        ims, keep = [], self.cast
        for s in [q["id"] for q in self.scenes]:
            self.cast = [c if isinstance(c, str) else tuple(c) for c in self.scene_cast.get(s, keep)]
            super().whole(idx, path, [s], sx, sec)
            ims.append(S.Image.open(path).convert("RGB"))
        self.cast = keep
        o = S.Image.new("RGB", (sum(i.width + 6 for i in ims) - 6, ims[0].height))
        for k, i in enumerate(ims):
            o.paste(i, (k * (i.width + 6), 0))
        o.save(path)
def fire_fn(x0, x1, base, height, frames=20):
    """The fire: a field of heat that climbs and tears. Two copies half a loop apart are blended, so that it has no seam."""
    def fn(X, Y, k):
        f = k / frames
        up = (base * A_ - Y) / (height * A_)
        u = (X - (x0 + x1) / 2) / ((x1 - x0) / 2)
        v = 0
        for q in (0, 0.5):
            p = (f + q) % 1
            w = 1 - abs(2 * p - 1)
            yy = Y + p * height * A_ * 1.5
            n = 0.62 * S.noise(X * 1.5 + 3 * np.sin(yy / 9), yy * 0.55, 11, 5 + int(q * 4)) + 0.38 * S.noise(X * 1.3, yy * 0.75, 5.5, 9 + int(q * 4))
            v = v + w * n
        env = (1 - np.abs(u) ** 4.0) * (0.60 + 0.40 * np.abs(np.sin(X / 13.0 + 0.7)) ** 0.8)
        h = env * 1.12 - np.clip(up, 0, 2) * 0.92 + (v - 0.5) * 1.9 * np.clip(up + 0.12, 0, 1)
        cols = np.array([(84, 14, 12), (178, 38, 14), (238, 94, 20), (255, 164, 40), (255, 226, 112), (255, 252, 220)], np.float32) / 255
        p_ = np.clip(h * 1.15, 0, 0.999) * 5
        i = p_.astype(int)
        rgb = cols[i] + (cols[i + 1] - cols[i]) * (p_ - i)[..., None]
        return rgb, np.clip(h * 9, 0, 1) * (up > -0.05) * (np.abs(u) < 1)
    return fn


def frames_of(t, name):
    return t.runs[name]["frames"], t.runs[name]["ms"]


def mood(sid, c, keep=0.0):
    """One colour in a state of the room. keep: how much a face or a white thing catches of what light there is."""
    r, g, b = c
    y = (0.30 * r + 0.59 * g + 0.11 * b)
    if sid == "pudding":
        f = (0.50 + 0.52 * keep)
        n = (y * 0.34, y * 0.56, y * 1.02 + 9)
        return tuple(np.clip([f * (0.86 * q + 0.14 * p) for q, p in zip(n, c)], 0, 255))
    if sid == "gravy":
        return tuple(np.clip((r * 1.06 + 3, g * 0.97, b * 0.84), 0, 255))
    if sid == "cloth":
        return tuple(np.clip((r * 1.10 + 4, g * 1.12 + 3, b * 1.10 + 3), 0, 255))
    return tuple(c)


# ================================================================================================= what moves ==
def flame_fn(c, h=25.0, w=5.6, ph=0.0, frames=12):
    """A candle's flame, seen from a little to one side: it leans, stretches, and settles."""
    cx, cy = c[0], c[1] * A_

    def fn(X, Y, k):
        f = k / frames
        hh = h * (0.88 + 0.12 * sin(TAU * (f + ph)) + 0.06 * sin(TAU * (3 * f + ph)))
        up = (cy + 2.6 - Y) / hh
        q = np.clip(up, 0, 1)
        sway = (2.6 * sin(TAU * (f + ph)) + 1.2 * sin(TAU * (2 * f + ph * 3))) * q ** 1.5
        half = w * np.sqrt(np.clip(1 - q, 0, 1)) * (0.62 + 0.75 * np.sin(np.clip(q * 1.25 + 0.12, 0, 1) * math.pi) * 0.75)
        d = np.where((up > 0) & (up < 1), np.abs(X - cx - sway) - half, np.hypot(X - cx, Y - cy - 2.6) - w * 0.6)
        v = np.clip(-d / w * 1.25 + 0.10 - 0.25 * q, 0, 1)
        cols = np.array([(230, 92, 20), (255, 158, 36), (255, 214, 92), (255, 246, 196), (255, 255, 244)], np.float32) / 255
        p = np.clip(v * 4.6, 0, 3.999)
        i = p.astype(int)
        rgb = cols[i] + (cols[i + 1] - cols[i]) * (p - i)[..., None]
        halo = np.clip(1 - np.hypot(X - cx, (Y - cy + 8) * 0.85) / (15.5 + 1.4 * sin(TAU * (f + ph))), 0, 1)
        a = E.aa(d)
        glow = (halo ** 1.3 * 0.62) * (1 - a)
        rgb = rgb * a[..., None] + np.array([255, 150, 40], np.float32) / 255 * (1 - a)[..., None]
        return rgb, np.maximum(a, glow)
    return fn


def brandy_fn(frames=16):
    """Burning brandy: blue, round the foot of it, licking outward and up; and a little running about on top."""
    cx, cy = PUD[0], PUD[1] * A_
    rng = np.random.default_rng(4)
    ts = [(k * TAU / 14 + rng.uniform(-0.08, 0.08), (27, 19, 24, 17)[k % 4] + rng.uniform(-2, 2), (0, 0.34, 0.67)[k % 3], 1) for k in range(14)]

    def fn(X, Y, k):
        f = k / frames
        v = np.full(X.shape, -1.0, np.float32)
        for a, h, p, m in ts:
            bx, by = cx + 21 * cos(a), cy + 20.5 * sin(a)
            low = max(0, sin(a))                                               # those on the near side only creep along the dish
            dx, dy = cos(a) * 0.62, sin(a) * 0.30 - 0.95 * (1 - low) + 0.75 * low
            n = math.hypot(dx, dy)
            dx, dy = dx / n, dy / n
            hh = h * (0.80 + 0.20 * sin(TAU * (f * m + p))) * (1 - 0.62 * low)
            s = ((X - bx) * dx + (Y - by) * dy) / hh
            q = np.clip(s, 0, 1)
            t = -(X - bx) * dy + (Y - by) * dx - 3.0 * q * np.sin(TAU * (f * m + p) - s * 4)
            half = 6.2 * (1 - q) ** 0.8 * (0.80 + 0.7 * np.sin(q * math.pi))
            v = np.maximum(v, np.where((s > -0.22) & (s < 1), (1 - np.abs(t) / np.maximum(half, 0.01)) * (1.0 - 0.62 * q) * np.where(s < 0, 1 + 4 * s, 1), -1))
        cols = np.array([(28, 40, 176), (44, 98, 244), (96, 170, 255), (206, 236, 255)], np.float32) / 255
        p_ = np.clip(v * 1.3, 0, 0.999) * 3
        i = p_.astype(int)
        rgb = cols[i] + (cols[i + 1] - cols[i]) * (p_ - i)[..., None]
        return rgb, np.clip(v * 6, 0, 1)
    return fn


HUES = [(255, 44, 44), (255, 184, 40), (60, 224, 96)]
HUES4 = [(255, 44, 44), (255, 190, 40), (60, 224, 96), (70, 140, 255)]


def river(X, Y):
    """The way the gravy goes: over the edge of the mash, across the oak, down to your fork. (distance, along it)."""
    pts = tr(curve([(108, 398), (94, 408), (83, 422), (77, 440), (76, 464), (77, 490), (73, 508), (65, 526), (62, 556)], 6, False))
    d, s = E.pline_st(X, Y, pts)[:2]
    return d, s


def gravy_frames(wet=1.0, dry=None, n=8, nl=2):
    """n places along the river x nl levels (skin, gleam)."""
    out = []
    for f in range(n):
        row = []
        for k in range(n):
            p = ((k - f) % n) / n
            for j in range(nl):
                c = K.grad([(92, 36, 12), (146, 68, 20), (198, 108, 34)], 0.40 + 0.35 * j + 0.2 * math.cos(TAU * p))
                if j:
                    c = K.lerp(c, (255, 206, 130), max(0, 1 - abs(p - 0.5) / 0.2) * 0.75)
                row.append(tuple(K.lerp(dry[j], c, wet)) if dry is not None else c)
        out.append(row)
    return out


# =========================================================================================== displays, in chalk ==
def displays():
    D = []
    X, Y = np.meshgrid(np.arange(64), np.arange(24))
    rough = S.hash2(X, Y, 3)

    def chalk(d):                                                              # chalk skips
        return np.where((d > 0) & (rough < 0.10), np.maximum(d.astype(int) - 5, 1), d).astype(np.uint8)

    def spr(d, x, y):
        for j_, r in enumerate(("0011100", "0113110", "1131311", "1313131", "1133311", "0131310", "0011100")):
            for i_, c in enumerate(r):
                if c != "0" and 0 <= x - 3 + i_ < 64 and 0 <= y - 3 + j_ < 24:
                    d[y - 3 + j_, x - 3 + i_] = 15 if c == "1" else 3
    d = K.dots()                                                               # 0 the name
    K.dot_text(d, 32, 2, "PASS THE", 12, E.F5, True)
    K.dot_text(d, 32, 12, "SPROUTS", 15, E.F5, True)
    spr(d, 5, 16), spr(d, 58, 16)
    d[21, 13:51] = 6
    D.append(chalk(d))
    d = K.dots()                                                               # 1 the score
    K.dot_text(d, 32, 1, "1,250,000", 15, E.F5, True)
    d[10, 3:61] = 6
    K.dot_text(d, 3, 14, "ON YOU", 9, E.F5)
    spr(d, 45, 17), spr(d, 54, 17)
    D.append(chalk(d))
    d = K.dots()                                                               # 2 they look away
    K.dot_text(d, 32, 2, "NOBODY", 15, E.F5, True)
    K.dot_text(d, 32, 13, "LOOKING", 11, E.F5, True)
    D.append(chalk(d))
    d = K.dots()                                                               # 3 caught
    K.dot_text(d, 32, 2, "CAUGHT!", 15, E.F5, True)
    K.dot_text(d, 8, 13, "HAVE 2", 11, E.F5)
    spr(d, 49, 16), spr(d, 58, 16)
    D.append(chalk(d))
    d = K.dots()                                                               # 4 the joke
    K.dot_text(d, 32, 1, "WHAT HAS", 9, E.F3, True)
    K.dot_text(d, 32, 8, "HE GOT", 11, E.F5, True)
    K.dot_text(d, 32, 17, "A SPROUT", 15, E.F5, True)
    D.append(chalk(d))
    d = K.dots()                                                               # 5 pass
    K.dot_text(d, 32, 2, "PASS IT", 15, E.F5, True)
    for k in range(5):
        for j in range(5):
            d[16 + j - 2 + 0, 8 + 10 * k + 2 - abs(j - 2)] = 15 - 2 * k
            d[16 + j - 2 + 0, 9 + 10 * k + 2 - abs(j - 2)] = 15 - 2 * k
    D.append(chalk(d))
    d = K.dots()                                                               # 6 the tablecloth
    K.dot_text(d, 32, 1, "BOTH KEYS", 11, E.F5, True)
    K.dot_text(d, 33, 11, "PULL!", 15, E.F5, True)
    d[20, 16:48] = 8
    D.append(chalk(d))
    d = K.dots()                                                               # 7 zzz
    for x, y, v in ((6, 14, 6), (18, 11, 9), (32, 7, 12), (48, 2, 15)):
        K.dot_text(d, x, y, "Z", v, E.F5)
    d[21, 4:60] = 5
    D.append(chalk(d))
    return D


# =================================================================================== those who come and go ==
STATES = ("crown", "watch", "cross", "agog", "awe", "glad", "sly")


def at_guest(A, who):
    q = WHO[who]
    return A.at(q["at"][0], q["at"][1], 1, 0, q["side"] < 0)


def holds(who):
    return {"teen": ("game", "ladle"), "uncle": ("fork", "slice")}.get(who, ("fork", "knife"))


def reaches(who):
    if who == "teen":
        return (1, 6, 28, 23, 26)
    if who == "uncle":
        return (1, 8, 32, 22, 40)
    return None


def handheld(A):
    A.put(box(24, -20, 38, 4, 2), "wall", 0.67, 1.2, lit=0.4, fall=3)
    A.put(box(26.4, -16, 35.6, -4, 0.6), "green", 1.0, 0.7)
    A.put(cap([(28, -8), (31, -12), (34, -9)], 0.6), "green", 0.33)
    A.put(ell(28.6, 0, 1.4), "red", 0.5) and A.put(ell(33.4, 0, 1.4), "red", 0.5)


PASSING = {"cuz": (1, 10, 32, 14, 47), "gdad": (-1, 10, -32, 14, -43), "teen": (1, 10, 32, 26, 50)}


def draw_guest(A, who, st):
    at_guest(A, who)
    if st == "awe":
        x, l = WHO[who]["at"]
        a = math.atan2((PUD[1] - l) * A_, PUD[0] - x)
        AWE[who] = (cos(a), sin(a) * 0.9)
        guest(A, who, "agog", holds(who), reaches(who))
        AWE.clear()
    elif st == "pass":
        guest(A, who, "crown" if who != "gdad" else "glad", ("fork", None) if who == "cuz" else (None, None) if who == "teen" else (None, "knife"), PASSING[who])
    else:
        guest(A, who, st, holds(who), reaches(who))
    if who == "teen":
        at_guest(A, who)
        handheld(A)
        A.put(ell(28, 6, 4.2, 3.4), "brown", 0.7, 1.0, lit=0.3)
        A.put(ell(24, -8, 3.4, 4.4), "brown", 0.7, 1.0, lit=0.3)


def sprites(t, P):
    def put(name, fn, box_=(0, 0, 320, 640), keep=None):
        A = Art(*box_)
        fn(A)
        if name.startswith("crack") or name == "bang":
            foiled(t, A)
        A.sprite(t, name, keep and keep(A))
    for who in WHO:
        l = WHO[who]["at"][1]
        for st in STATES + (("pass",) if who in PASSING else ()):
            put("%s-%s" % (who, st), lambda A, w=who, s=st: draw_guest(A, w, s), (0, l - 52, 110, l + 60) if WHO[who]["side"] > 0 else (210, l - 52, 320, l + 60))
    for p in ("peek", "reach", "grab", "smug", "agog", "awe"):
        put("cat-" + p, lambda A, p=p: cat(A.at(*CAT), p), (0, CAT[1] - 60, 160, CAT[1] + 60))
    for p in ("in", "out", "wake"):
        put("santa-" + p, lambda A, p=p: santa(A.at(*SANTA), p), (60, 0, 260, 130))
    for k in range(3):
        put("goose%d" % k, lambda A, k=k: goose(A.at(*GOOSE), k), (90, 220, 230, 330))
    for s, nm in ((-1, "hand-l"), (1, "hand-r")):
        put(nm, lambda A, s=s: hand(A, s), (60, 540, 260, 640))
    for k, (x, y) in enumerate(((-16, -20), (6, -26), (24, -14))):
        put("sprout%d" % (k + 1), lambda A, x=x, y=y, k=k: sproutdraw(A.at(*YOU), x, y, 8, 40 * k), (100, 560, 220, 640))
    put("boat", lambda A: boat(A.at(100, 40)), (60, 0, 140, 80))
    put("basket", lambda A: basket(A.at(100, 540)), (60, 490, 140, 590))
    for w in ("sprouts", "carrots", "berries"):
        put("bowl-" + w, lambda A, w=w: bowl(A.at(100, 40), w), (60, 0, 140, 80))
    put("crackl", lambda A: cracker(A, CRL[0], CRL[1], 62, 33, "red", "gold"), (40, 490, 140, 600))
    put("crackr", lambda A: cracker(A, CRR[0], CRR[1], 118, 33, "green", "gold"), (180, 490, 280, 600))
    put("bang", bang, (0, 424, 320, 640))
    for k, w in enumerate((5, 8, 11)):
        put("z%d" % k, lambda A, w=w: A.at(40, 40).put(poly([(-w, -w), (w, -w), (w, -w * .5), (-w * .2, w * .5), (w, w * .5), (w, w), (-w, w), (-w, w * .5), (w * .2, -w * .5), (-w, -w * .5)]), "blue", 1.0, 1.2), (0, 0, 80, 80))
    put("riverside", lambda A: riverside(t, A), (0, 390, 320, 560))
    for k in (0, 1):
        put("steam%d" % k, lambda A, k=k: steam(A, k), (60, 330, 180, 400))
    put("pudlit", pudlit, (160, 330, 260, 430))
    put("bare", lambda A: bare(t, P, A), (0, 96, 320, 640))
    put("whip", whip, (0, 320, 320, 450))
    put("gooseair", lambda A: (blot(A, GOOSE[0] + 10, GOOSE[1] + 8, 40, 24), goose(A.at(GOOSE[0] - 4, GOOSE[1] - 16, 1.12, -12), 0)), (80, 210, 240, 330))
    AIR[:] = flying(put)


CRL, CRR = (94, 531), (226, 531)


def blot(A, x, l, a, b):
    """A shadow of something that is off the table: a checker, as the machine would draw it."""
    m = ((A.X - x) / a) ** 2 + ((A.Y - l * A_) / b) ** 2 < 1
    m &= ((A.X.astype(int) + (A.Y / A_).astype(int)) % 2) == 0
    A.pix(m, "ink", 0)


def burst(A, x, l, r, seed=1):
    pts, inn = [], []
    for k in range(22):
        a = k * TAU / 22 + 0.1 * seed
        h = 0.78 + 0.34 * float(S.hash2(k, seed))
        q = r * h if k % 2 == 0 else r * 0.56
        pts.append((q * cos(a), q * sin(a)))
        inn.append((q * 0.62 * cos(a), q * 0.62 * sin(a)))
    A.at(x, l)
    A.put(poly(pts), "red", 0.5, 1.4)
    A.put(poly([(0.86 * a, 0.86 * b) for a, b in pts]), "gold", 0.67)
    A.put(poly(inn), "gold", 1.0)
    A.put(ell(0, 0, r * 0.26), "wall", 1.0)


def bang(A):
    for (x, l), rot, rp in ((CRL, 62, "red"), (CRR, 118, "green")):
        for h in (-1, 1):
            c, s = cos(math.radians(rot)), sin(math.radians(rot))
            cracker(A, x + h * 13 * c, l + h * 13 * s / A_, rot + h * 9, 33, rp, "gold", h)
        burst(A, x, l, 25, 1 + x % 3)
    for k in range(46):                                                        # paper everywhere
        x0, l0 = (CRL if k % 2 else CRR)
        a, r = 2.399 * k, 26 + 58 * float(S.hash2(k, 9)) ** 1.1
        x, l = x0 + r * cos(a), l0 + r * sin(a) * 0.72
        if not (12 < x < 308 and 500 < l < 600) or math.hypot(x - 160, (l - 520) * A_) < 14:
            continue
        A.at(x, l, 1, 57 * k)
        A.put(box(-2.2, -1.3, 2.2, 1.3), ("blue", "red", "gold", "green", "plum", "wall")[k % 6], (0.67, 0.5, 0.67, 0.67, 1.0, 1.0)[k % 6], 0.6)
    for x, l, f, rp in ((112, 514, 1, "plum"), (212, 514, -1, "blue"), (74, 566, -1, "gold"), (246, 566, 1, "red")):           # streamers
        A.at(x, l, 1, 0, f < 0)
        A.put(strand([(0, 0), (9, -7), (15, 0), (9, 5), (12, -10), (24, -14), (29, -6), (22, -3), (26, -18), (38, -22)], 1.5, 1.2), rp, 0.7, 0.8, lit=0.3, fall=2)
    A.at(129, 551, 1, -14)                                                     # the crown: one size, too small
    A.put(blob((-15, -3), (0, -8), (15, -3), (0, 2)), "blue", 0.0, 1.2)
    crown_front(A, 0, -2, 16, 13, "crblue", 0, 6, 4)
    A.at(196, 538, 1, 12)                                                      # the joke
    A.put(box(-15, -7, 15, 7), "wall", 1.0, 1.1)
    for y, w in ((-3.4, 11), (0, 12), (3.4, 7)):
        A.put(cap([(-12, y), (-12 + 2 * w, y)], 0.5), "wall", 0.33)
    A.at(205, 560, 1, 20)                                                      # a frog that jumps. It has never jumped
    A.put(ell(0, 0, 6.4, 5), "green", 0.67, 1.1, lit=0.4, fall=4)
    for s in (-1, 1):
        A.put(strand([(4 * s, 2), (8.6 * s, 5), (6 * s, 8)], 1.6, 1.3), "green", 0.67, 0.9)
        A.put(ell(2.8 * s, -4.6, 2.2), "green", 1.0, 0.9)
        A.dot(2.8 * s, -4.8, "ink", 0)
    A.at(0, 0)


def riverside(t, A):
    """Where the gravy is, a bank round it: a dark line and a lit one. And a dish or two on their way round."""
    d, s = river(A.X, A.Y)
    w = 7.5 + 1.5 * np.sin(s / 9)
    free = ~t.P.touch[A.y0:A.y0 + A.h, A.x0:A.x0 + A.w]
    q = d - w
    A.pix(free & (q > 0) & (q < 1.4), "ink", 0)
    A.pix(free & (q > -1.5) & (q <= -0.3) & ((A.X - 60) * 0.2 + np.sin(s / 7) > 1.6), "goose", 0.8)
    for k, (x, l, r) in enumerate(((97, 428, 2.4), (63, 508, 2.0), (92, 422, 1.4))):
        A.at(x, l)
        A.put(ell(0, 0, r), "gravyr", 0.6, 0.9, lit=0.3, fall=2)
    A.at(276, 445)
    bowl(A, "berries")
    A.at(53, 443, 0.82, 4)
    boat(A)
    for (x, l), rp, f in (((284, 438), "brown", 1), ((285, 454), "skin", -1), ((46, 437), "brown", -1)):            # the thumbs over the rims
        A.at(x, l)
        A.put(ell(-3 if f > 0 or x > 200 else 3, 2 * f if x > 200 else 3, 3.4, 2.6), rp, 0.8, 1.0, lit=0.3, fall=2)
    A.at(0, 0)


def steam(A, k):
    A.at(MASH[0], MASH[1] - 6)
    for x, p in ((-7, 0), (3, 1.7), (12, 3.1)):
        A.put(strand([(x, 0), (x + 4 * sin(p + k * 2), -10), (x - 4 * sin(p + k * 2), -20), (x + 3 * sin(p + k * 2), -30)], 2.0, 0.6), "wall", 0.67, mask=lambda X, Y: ((np.floor(X * 1.0) + np.floor(Y / 1.2)) % 2) < 1)


def pudlit(A):
    """The pudding, by the light of its own brandy."""
    A.at(*PUD)
    A.put(ell(0, 0, 18.4), "pudb", lambda X, Y: 0.42 + 0.30 * (S.noise(X, Y, 3, 6) - 0.5) + 0.62 * np.clip((np.hypot(X, Y) - 11) / 8, 0, 1), 0, dith=0.7, name="pd")
    A.put(blob((-7, -6), (0, -9), (8, -6), (10, 0), (9, 6), (6, 3), (4, 8), (1, 4), (-2, 9), (-5, 4), (-9, 6), (-8, 1), (-11, -1)), "linen", 0.75, 0.9, lit=0.4, fall=4)
    holly(A, 0, 1, -20, 0.95, 3)


MIX["pudb"] = [("ink", 0), ("blue", 0), ("blue", 1), ("blue", 2), ("blue", 3)]


def bare(t, P, A):
    """What was under the runner: oak that has not seen the light for years, black, waxed, and every flame in it."""
    X, Y = A.X, A.Y
    y = Y / A_
    free = ~P.touch[A.y0:, :]
    m = free & (np.abs(X - 160) < 47) & (y > 98) & (y < 534.5)
    v = 0.02 + 0.52 * oak(X, Y) * 0.8 + 0.30 * light(X, Y)
    A.pix(m, "steel0", np.clip(v, 0, 1), 0.7)
    for x, l, w, h in ((160, 222, 5, 40), (150, 306, 3, 40), (171, 316, 2.4, 34), (143, 420, 3, 24), (168, 420, 2, 22)):                   # flames, standing in the wax
        q = np.hypot((X - x - 1.6 * np.sin(Y / 5.0)) / w, (Y - (l + 24) * A_) / h)
        A.pix(m & (q < 1) & (S.bayer(X.shape) > q ** 1.2), "brass", np.clip(0.42 - 0.42 * q, 0, 1), 0.5)
    e = np.abs(np.abs(X - 160) - 45.6) < 1.0
    A.pix(m & e, "oak", 0.8)


MIX["steel0"] = [("ink", 0), ("fur", 0), ("oak", 0), ("oak", 1), ("oak", 2), ("oak", 3)]


def whip(A):
    """The runner, on its way: gathered up in folds and gone."""
    X, Y = A.X, A.Y
    top = lambda x: 372 + 3.0 * np.sin(x / 7.0) + 2.0 * np.sin(x / 3.3 + 1)                               # noqa: E731
    f = Y / A_ - top(X)
    c = 160 + 4 * np.sin(Y / 17.0)
    q = np.abs(X - c)
    half_ = 41 + 2.5 * np.sin(Y / 4.2)
    A.pix((q < half_ + 9) & (f > -9) & (((X.astype(int) + (Y / A_).astype(int)) % 2) == 0), "ink", 0)
    A.pix((q < half_ + 6.4) & (f > -1.4), "ink", 0)
    fold = 0.75 * np.sin(f * 0.52 + 0.9 * np.sin(X / 17.0)) + 0.30 * np.sin(f * 1.15 + X / 11.0)
    v = np.clip(0.46 + 0.52 * fold, 0, 1)
    lace = (q >= half_) & (q < half_ + 5) & (f > 0)
    A.pix(lace, "linen", v, 0.4)
    A.pix((q < half_) & (f > 0), "cloth2", v, 0.4)
    for a, b in ((36.4, 38.4), (24.8, 26.4)):
        A.pix((f > 0) & (q > a) & (q < b), "gold", v * 0.8)
    A.pix((f > 0) & (np.abs(q - 31.5) < 2.4) & (np.sin(f * 0.52) > 0.2), "gold", v * 0.7)
    A.at(0, 0)
    for x in range(118, 204, 3):                                               # the fringe, trailing
        l = float(top(x)) * A_
        A.put(strand([(x, l + 1), (x + 1.5 * sin(x), l - 6), (x + 3 * sin(x * 1.3), l - 11)], 0.9, 0.7), "gold", 0.67 if x % 2 else 0.34, 0.6)
    for x, h in ((126, 26), (141, 40), (160, 30), (177, 44), (194, 28)):       # and how fast
        A.put(taper((x, 354 * A_ - h), (x, 360 * A_), 0.3, 1.1), "wall", 0.67, mask=lambda X, Y: (np.floor(Y) % 3) > 0)


MIX["cloth2"] = [("ink", 0), ("cloth", 0), ("cloth", 1), ("cloth", 2), ("cloth", 3), ("red", 1)]


def flying(put):
    """What was on the table, and is not on it for the moment."""
    L = [("air-berry", 100, 246, 14, lambda A: bowl(A, "berries")), ("air-glass", 218, 262, 7, lambda A: (A.put(ell(0, 0, 8), "blue", 0.9, 1.0, lit=0.4), A.put(ell(0, 1, 6), "wine", 0.6), A.put(blob((6, -6), (14, -13), (20, -12), (13, -5)), "wine", 0.6, 0.8), A.put(ell(23, -16, 2.4), "wine", 0.6, 0.8))),
         ("air-carrot", 214, 348, 14, lambda A: bowl(A, "carrots")), ("air-fork", 122, 330, 9, lambda A: big_fork(A)), ("air-roll", 196, 226, 7, lambda A: (A.put(ell(0, 0, 9.4, 7, -20), "bake", 0.66, 1.1, lit=0.45, fall=6), A.put(strand([(-4, -1), (0, -3), (4, -2)], 0.9, 0.6), "cream", 1.0))),
         ("air-crack", 106, 356, 12, lambda A: cracker_at(A))]
    out = []
    for nm, x, l, h, fn in L:
        def one(A, fn=fn, x=x, l=l, h=h):
            blot(A, x + 5, l + h * 0.8, 13, 9)
            A.at(x, l - 2, 1.0, 20 * sin(x))
            fn(A)
            A.at(0, 0)
        put(nm, one, (x - 50, l - 40, x + 50, l + 40))
        out += [(nm, 0, 0, 0, 0.6), (nm, 0, -5, 0.6, 1.2)]
    return out


def big_fork(A):
    A.sub(0, 0, 60)
    tool(A, "fork")


def cracker_at(A):
    x, l = A.o[0], A.o[1] / A_
    cracker(A, x, l, -28, 30, "green", "gold")


def scenes(t):
    keep = {}
    for nm in ("skin", "wall", "cream", "pink"):
        for k in range(len(E.R[nm])):
            keep[E.RAMP0[nm] + k] = 0.8
    base = [tuple(c) for c in E.TABLE]
    lts = {"candle": "IN WAVES", "gravy": "SLOW FADE", "cloth": "CHASING"}
    for sid, label, note in (("candle", "Candlelight", "Dinner. Heads go up and down on their own time."), ("pudding", "The pudding", "Lights out. One blue flame, and everybody looks at it."),
                             ("gravy", "Gravy", "The mash has burst its banks. It runs down to your end, and it is slow."), ("cloth", "The tablecloth", "Both keys, and pull.")):
        runs = {}
        for nm, r in t.runs.items():
            fr = r["frames"]
            if nm in ("lights", "treelights"):
                h, n = (HUES, 2) if nm == "lights" else (HUES4, 2)
                if sid == "pudding":
                    runs[nm] = (t.light_frames(h, n, "STEADY ON")[0], 1000)
                    runs[nm] = ([[tuple(q * 0.13 for q in c) for c in runs[nm][0][0]]], 1000)
                else:
                    runs[nm] = t.light_frames(h, n, lts[sid])
            elif nm == "pudding":
                runs[nm] = ([[tuple(K.lerp((24, 52, 128), c, min(1, max(0, (c[2] - c[0]) / 110.0)))) for c in f] for f in fr], r["ms"]) if sid == "pudding" else (fr, r["ms"])
            elif nm == "candle":
                runs[nm] = ([[mood(sid, tuple(q * 0.45 for q in c)) for c in fr[0]]], 1000) if sid == "pudding" else (fr, r["ms"])
            elif nm == "fire":
                runs[nm] = ([[tuple(q * 0.34 for q in c) for c in f] for f in fr], 110) if sid == "pudding" else (fr, r["ms"])
            elif nm == "pglow":
                if sid == "pudding":
                    runs[nm] = (t.blue, 80)
                else:
                    runs[nm] = ([[mood(sid, c) for c in f] for f in fr], r["ms"])
            elif nm == "gravy":
                runs[nm] = (gravy_frames(), 120) if sid == "gravy" else ([[mood(sid, c) for c in t.dry]], 1000)
            elif nm == "safe":
                runs[nm] = ([[mood(sid, c) for c in f] for f in fr], r["ms"])
            elif sid == "pudding" and nm in ("pool", "hearth", "mat"):
                runs[nm] = ([[mood(sid, c) for c in fr[0]]], 1000)
            else:
                runs[nm] = ([[mood(sid, c) for c in f] for f in fr], r["ms"])
        art = [mood(sid, c, keep.get(k, 0)) for k, c in enumerate(base)]
        art[0] = (0, 0, 0)
        if sid == "pudding":                                                   # what is blue already is the only thing at home in it
            for k, f in enumerate((0.8, 0.9, 0.85, 0.85)):
                art[E.RAMP0["blue"] + k] = tuple(q * f for q in E.TABLE[E.RAMP0["blue"] + k])
        t.scene(sid, label, note, runs=runs, art=art, art_low=[mood(sid, c, 0.3) for c in t.low_art])


def events(t):
    foil, ms = frames_of(t, "foil")
    mt, _ = frames_of(t, "mat")
    pl, _ = frames_of(t, "pool")
    lt = t.light_frames(HUES, 2, "STEADY ON")[0][0]
    flash = lambda fr, seq, c=(255, 250, 214): [[tuple(K.lerp(q, c, a)) for q in fr[k % len(fr)]] for k, a in enumerate(seq)]     # noqa: E731
    seq = (1, .9, .5, .75, .35, .5, .25, .2, .12, .06)
    t.event("bang", "The cracker", dict(foil=(flash(foil, seq), 60), mat=(flash(mt, [0.7 * a for a in seq]), 60), lights=([lt, [tuple(q * .3 for q in c) for c in lt]] * 6, 80)), "Both keys. A flash, a crown and a joke.")
    cd, _ = frames_of(t, "candle")
    dim_ = (.9, .55, .3, .2, .3, .5, .35, .6, .8, 1)
    t.event("gutter", "A candle is hit", dict(candle=([[tuple(q * a for q in c) for c in cd[(k * 5) % len(cd)]] for k, a in enumerate(dim_)], 70), pool=([[tuple(q * (.45 + .55 * a) for q in c) for c in pl[k % len(pl)]] for k, a in enumerate(dim_)], 70)),
            "It gutters, and the shadows jump.")
    sn, _ = frames_of(t, "snore")
    t.event("snore", "He breathes in", dict(snore=(sn[::-1] + sn, 70)), "Toward him, and away again.")
    sf = t.runs["safe"]
    on, off = sf["on"], sf["off"]
    t.event("caught", "Caught", dict(safe=([[(255, 60, 40) if (f % 2 == 0) else (90, 10, 14) for _ in on] for f in range(12)], 90)), "Every plate goes red. It comes back, and so does another.")


BASE = ["santa-in", "gran-watch", "aunt-crown", "uncle-crown", "cuz-watch", "teen-crown", "gdad-sly", "cat-reach", "goose0", "crackl", "crackr", ("boat", -41, 535), ("basket", 161, 36), "sprout1", "sprout2", "hand-l", "hand-r"]
GUESTS = ["gran-watch", "aunt-crown", "uncle-crown", "cuz-watch", "teen-crown", "gdad-sly", "cat-reach"]
SAFE = {"safe": 0}


def lit(*who):
    """Which plates glow: the run `safe`, held."""
    return sum(1 << k for k, w in enumerate(PLATES) if w[0] in who)


def story(t):
    def who(**k):
        return dict(hide=[g for g in GUESTS if g.split("-")[0] in k], cast=[("%s-%s" % (w, s), 0, 0) for w, s in k.items() if s])
    t.panel("Somebody has to eat it", "You are at the foot of the table, and it is on your plate. Your fork and your knife are the flippers. Send it up the table.", 440, sec=0.72, trail=3, led=1, up=(),
            ball=[(68, 500, 0), (58, 522, 0.14), (64, 546, 0.32), (82, 566, 0.52), (104, 572, 0.70), (134, 589, 0.98), (150, 540, 1.10), (158, 512, 1.18), (170, 546, 1.45), (188, 588, 1.75), (214, 574, 2.05)], hold={"safe": 0})
    c = who(aunt="crown", gran="watch", uncle="crown")
    t.panel("Not while they are looking", "A crown is somebody busy with their dinner. A face is somebody watching. Get it on to a plate whose owner is not looking.", 184, sec=0.44, trail=3,
            ball=[(152, 384, 0), (164, 352, 0.09), (200, 318, 0.21), (221, 286, 0.30), (229, 252, 0.39), (247, 224, 0.49), (249, 222, 0.6), (249, 222, 1.7)], hold={"safe": lit("aunt", "uncle", "teen")}, **c)
    c = who(aunt="cross", gran="agog", uncle="watch", cat="smug")
    t.panel("Caught", "She looked up. That one comes straight back, and one of hers comes with it.", 128, sec=0.42, trail=3, led=3, event="caught",
            ball=[(236, 214, 0), (200, 206, 0.20), (181, 215, 0.32), (194, 236, 0.55), (218, 262, 0.80), (222, 300, 1.12), (212, 334, 1.5)], balls=[[(240, 236, 0), (226, 250, 0.22), (221, 284, 0.62), (214, 322, 1.0), (206, 340, 1.5)]], **dict(c, hide=c["hide"] + ["goose0"], cast=c["cast"] + [("goose1", 0, 0)]))
    z = 3.2
    t.panel("Santa has had sherry", "He has finished work. Breathing in he draws the sprout to him, and breathing out he blows it down the table.", 0, sec=0.8, trail=2, led=7, hide=["santa-in"],
            ball=[(178, 125, 0), (166, 120, 0.6), (160, 110, 1.3), (160, 108, 1.6), (150, 118, 1.8), (128, 125, 2.1), (102, 124, 2.4), (62, 134, 2.8), (58, 170, 3.0), (58, 204, z)],
            cast=[("santa-in", 0, 0, 0, 1.6), ("santa-out", 0, 0, 1.6, z), ("z0", 160, 2, 0.2, z), ("z1", 172, -13, 0.6, z), ("z2", 190, -27, 1.1, z)])
    t.panel("Both at once", "Both flippers together is a third button: pull the crackers. A bang, a paper crown, and a joke. The joke is terrible.", 440, sec=0.18, trail=3, led=4, event="bang", up=("left", "right"),
            ball=[(150, 572, 0), (161, 526, 0.10), (164, 511, 0.14), (170, 530, 0.4), (176, 560, 0.7), (180, 576, 0.85)], hide=["crackl", "crackr", "gdad-sly"], cast=[("gdad-agog", 0, 0), ("bang", 0, 0)], hold={"safe": 0})
    c = who(cuz="pass", gdad="pass", teen="pass", cat="grab", uncle="glad")
    t.panel("Pass it along", "Use one dish and they all move a place round. What stops at your elbow is your save. Mind the gravy. Mind Dickens.", 290, scene="gravy", sec=0.7, trail=1, led=5,
            ball=[(100, 412, 0), (84, 426, 0.5), (77, 446, 1.1), (77, 470, 1.7), (77, 496, 2.3)], hold={"safe": lit("aunt")},
            **dict(c, hide=c["hide"] + ["left2", "goose0"], cast=c["cast"] + [("goose1", 0, 0), ("riverside", 0, 0), ("steam0", 0, 0, 0, 0.8), ("steam1", 0, 0, 0.8, 1.6), ("steam0", 0, 0, 1.6, 2.3)]))
    c = who(cuz="awe", teen="awe", gdad="awe", uncle="awe", cat="awe", aunt="awe", gran="awe")
    c["cast"].append(("pudlit", 0, 0))
    t.panel("The pudding", "Somebody turns out the lights. For as long as the brandy burns they are all looking at the pudding, and nobody at you.", 290, scene="pudding", sec=0.5, trail=4, led=2,
            ball=[(98, 470, 0), (90, 440, 0.15), (152, 400, 0.45), (164, 350, 0.65), (212, 324, 0.85), (242, 308, 1.0), (250, 306, 1.6)], hold={"safe": lit("gran", "aunt", "uncle", "cuz", "gdad", "teen")}, **c)
    c = who(cuz="agog", teen="agog", gdad="agog", uncle="agog", cat="agog", aunt="agog", gran="agog")
    t.panel("The tablecloth", "Everybody stops. Both keys, and pull. If you do it right there is nothing left on the table but oak.", 198, scene="cloth", sec=0.6, trail=2, led=6,
            ball=[(118, 330, 0), (112, 296, 0.3), (110, 288, 0.6), (112, 300, 0.9), (118, 330, 1.2)], balls=[[(214, 246, 0), (206, 232, 0.4), (208, 230, 0.7), (214, 246, 1.2)], [(222, 320, 0), (226, 300, 0.4), (225, 302, 0.7), (222, 320, 1.2)]],
            **dict(c, hide=c["hide"] + ["goose0"], cast=[("bare", 0, 0)] + c["cast"] + [("whip", 0, 0), ("gooseair", 0, 0)] + AIR), hold={"safe": 0})
    t.thumb = 1
    rest = [c for c in BASE if c not in GUESTS and c not in ("santa-in", "goose0")]
    al = lambda st: ["%s-%s" % (w, st) for w in WHO]                                                      # noqa: E731
    t.scene_cast = {"pudding": ["santa-out", "goose0", "cat-awe", "pudlit"] + al("awe") + rest,
                    "gravy": ["santa-in", "goose1", "cat-grab", "gran-crown", "aunt-watch", "uncle-glad", "cuz-pass", "gdad-pass", "teen-crown", "riverside"] + rest,
                    "cloth": ["bare", "santa-wake", "gooseair", "cat-agog"] + al("agog") + rest}
    t.scene_cast = {k: [[c, 0, 0] if isinstance(c, str) else list(c) for c in v] for k, v in t.scene_cast.items()}
    for nm, y in (("The head of the table", 0), ("The goose", 180), ("The afters", 304), ("Your place", 440)):
        t.view(nm, y)


AIR = []
PLATES = [("gran", 71, 224, 18), ("teen", 68, 366, 14), ("aunt", 249, 222, 18), ("uncle", 250, 306, 18), ("cuz", 250, 402, 18), ("gdad", 254, 484, 17)]


def moving(t, P):
    """Everything that is not a flame."""
    full = (slice(0, 640), slice(0, 320))
    X, Y = E.XW, E.YW
    free = ~P.touch
    d = table_d(X, Y)
    near = lambda x, l: np.hypot(X - x, Y - l * A_)                                                       # noqa: E731
    # common: the candles' light on oak and linen
    dc = np.min([near(x, l) for x, l in CANDLES], 0)
    dp = near(*PUD)
    px = E.reduce2(t.rgb)
    lum = px @ np.array([0.3, 0.6, 0.1], np.float32)
    # the river's bed: dry, it is only oak
    rd, rs = river(X, Y)
    m = free & (rd < 7.5 + 1.5 * np.sin(rs / 9)) & (t.lab == 0) & (Y > 396 * A_)
    lv = (lum > np.median(lum[m])).astype(int)
    k = np.floor(rs / 44.0 * 8).astype(int) % 8
    i = t.run("gravy", 16, [[(0, 0, 0)] * 16], 1000)
    t.label(full, m, i + k * 2 + lv)
    t.dry = [tuple(255 * px[m & (k == a) & (lv == b)].mean(0)) for a in range(8) for b in range(2)]
    t.runs["gravy"]["frames"] = [t.dry]
    t.pal.update({i + a: np.array(c, np.float32) for a, c in enumerate(t.dry)})
    t.riverbed = rd - (7.5 + 1.5 * np.sin(rs / 9)), rs
    pud = free & (dp < 88) & (d < 0) & (dc > 42) & (t.lab == 0)
    by = S.bayer(X.shape)
    band = np.clip(np.floor((dp - 26) / 62 * 3 + (by - 0.5) * 1.1), 0, 2).astype(int)
    cl = np.isin(P.ix, ramp("cloth"))
    ok_ = np.isin(P.ix, ramp("oak"))
    shade_ = np.where(cl, 2, np.where(ok_, np.where(lum + (by - 0.5) * 0.03 > np.median(lum[pud & ok_]), 1, 0), 3))
    pud &= ~((band == 2) & (by < np.clip((dp - 66) / 22, 0, 1)))
    cen = [tuple(255 * px[pud & (band == a) & (shade_ == c)].mean(0)) for a in range(3) for c in range(4)]
    i = t.run("pglow", 12, [cen], 1000)
    t.label(full, pud, i + band * 4 + shade_)
    t.blue = []
    for f in range(16):
        w = 0.80 + 0.20 * sin(TAU * f / 16) * cos(TAU * 3 * f / 16 + 1)
        row = []
        for a in range(3):
            for c in range(4):
                s = (1.0, 0.60, 0.26)[a] * w
                m = mood("pudding", cen[a * 4 + c])
                row.append(tuple(np.clip([m[z] + s * (0.40, 0.72, 0.62, 1.15)[c] * (44, 104, 226)[z] for z in range(3)], 0, 255)))
        t.blue.append(row)
    t.firelit("pool", full, free & (d < 0) & (dc < 42), np.clip(1.2 - dc / 42, 0, 1), n=16, low=0.88, ms=90, warm=(1.12, 1.0, 0.80))
    # light going round the silver
    wr = np.isin(P.ix, ramp("steel")[1:])
    g = GOOSE
    ring = wr & ((np.hypot((X - g[0]) / 48, (Y - g[1] * A_) / 34) < 1.0) | (dp < 27))
    th = np.where(dp < 40, np.arctan2(Y - PUD[1] * A_, X - PUD[0]), np.arctan2(Y - g[1] * A_, X - g[0])) / TAU * 2
    for k, (x, l) in enumerate(t.stars):                                       # and the stars, each when it likes
        m = wr & (near(x, l) < 5)
        ring |= m
        th = np.where(m, k * 0.381, th)
    t.glint("glint", full, ring, th, n=2, nphase=6, ms=110, gain=0.8)
    # the plates that are safe
    pm = np.zeros(X.shape, bool)
    i = t.next
    LG = (255, 214, 72)
    t.lamprun("safe", 6, [LG] * 6, [(74, 48, 40)] * 6, [[1.0 if (f >> q) & 1 else 0.0 for q in range(6)] for f in range(64)], 700)
    for q, (w, x, l, r) in enumerate(PLATES):
        e = near(x, l)
        pm = (e >= r + 0.6) & (e < r + 2.9)
        t.label(full, pm & (t.lab == 0), i + q)
    bulbs = []
    for s in (-1, 1):
        for n, l in enumerate(range(112, 552, 15)):
            if s < 0 and 462 < l < 490:
                continue
            bulbs.append((160 + s * (118.6 + 1.6 * sin(l)), l, n % 3, (n // 3) % 2, 90 + 50 * s))
    t.lights("lights", bulbs, HUES, 2, "SLO-GLO", r=1.9, glow=4.6)
    # the head of the room
    t.zone = "top"
    tb = []
    for n in range(17):
        a, r = math.radians(82 + 121 * ((n * 0.382) % 1)), 20 + 40 * ((n * 0.618 + 0.3) % 1)
        tb.append((298 + r * cos(a), 22 + r * sin(a) / A_, n % 4, (n // 4) % 2, math.degrees(a)))
    t.lights("treelights", tb, HUES4, 2, "SLO-GLO", r=2.0, glow=5.5)
    df = np.maximum(np.abs(X - 153) - 90, 0) + np.clip(Y - 40, 0, 999)
    hm = ((Y / A_ < 40) | ((d > 9) & (Y < 104 * A_))) & np.isin(P.ix, np.concatenate([ramp("brick"), ramp("oak"), ramp("vel"), ramp("gold")]))
    t.firelit("hearth", full, hm & (Y < 198 * A_), np.clip(1.1 - df / 70, 0, 1), n=10, low=0.74, ms=80)
    dm = near(160, 82)
    t.glint("snore", full, free & (Y > 98 * A_) & (Y < 138 * A_) & np.isin(P.ix, ramp("cloth")), dm / 34.0, n=2, nphase=8, ms=110, light=(226, 226, 240), gain=0.62, width=0.15)
    # your place
    t.zone = "low"
    t.foil0 = t.run("foil", 16, [[tuple(K.lerp(c, (255, 252, 224), 0.95 * max(0, 1 - abs((p - f) % 8 - 1.0) / 1.5))) for p in range(8) for c in ((206, 134, 32), (250, 200, 70))] for f in range(8)], 80)
    mm = np.isin(P.ix, ramp("mat"))
    t.firelit("mat", full, mm & (Y > 426 * A_), np.clip(1.1 - near(160, 566) / 110, 0, 1) * 0.8, n=14, low=0.84, ms=100)
    pr = np.isin(P.ix, ramp("chinaw")) & (near(*YOU) < 58) & (near(*YOU) > 41)
    gr = np.isin(P.ix, ramp("gravyr")[1:]) & (near(YOU[0], YOU[1]) < 40)
    t.glint("shine", full, gr, (X + 0.8 * Y) / 38.0, n=2, nphase=8, ms=120, gain=0.55, light=(255, 214, 150))
    t.glint("china", full, pr, np.arctan2(Y - YOU[1] * A_, X - YOU[0]) / TAU * 2, n=2, nphase=6, ms=120, gain=0.7)
    t.zone = None


def foiled(t, A):
    """Everything gold on a cracker is foil: it takes the run's colours."""
    r = list(ramp("gold"))
    for lo, a in ((r[1], 0), (r[2], 1), (r[3], 1)):
        m = A.ix == lo
        ph = np.floor(((A.X + A.Y * 0.8) / 30.0) * 8).astype(int) % 8
        A.ix[m] = (t.foil0 + ph * 2 + a)[m]


def demo(t):
    """Fork, past the goose, on to Aunt's plate while she is not looking; caught; Santa's breath; the gravy; home."""
    t.ball([(68, 500, 0), (58, 522, 0.14), (64, 546, 0.32), (82, 566, 0.52), (104, 572, 0.70), (134, 589, 0.98), (79, 500, 1.13), (74, 440, 1.27), (92, 340, 1.50), (96, 262, 1.70), (100, 226, 1.80), (71, 222, 1.92),
            (71, 222, 2.9), (98, 230, 3.05), (99, 300, 3.45), (92, 345, 3.7), (74, 398, 4.0), (84, 396, 4.12), (150, 340, 4.32), (160, 316, 4.40), (152, 336, 4.6), (160, 420, 5.1), (146, 434, 5.25), (150, 430, 5.4), (178, 436, 5.7), (206, 424, 5.95),
            (222, 338, 6.3), (222, 262, 6.55), (206, 236, 6.65), (196, 210, 6.75), (204, 224, 6.95), (222, 262, 7.25), (221, 322, 7.6), (250, 346, 7.8), (238, 348, 7.92), (222, 262, 8.15), (218, 206, 8.32), (256, 150, 8.5), (262, 116, 8.62), (236, 104, 8.8),
            (214, 124, 9.1), (166, 122, 9.6), (160, 110, 10.3), (160, 108, 10.6), (150, 118, 10.8), (106, 124, 11.4), (60, 136, 11.9), (56, 188, 12.4), (92, 206, 12.6), (98, 260, 12.95), (96, 330, 13.3), (92, 408, 13.8), (77, 446, 14.6), (77, 470, 15.2), (75, 500, 15.9), (60, 522, 16.4), (68, 500, 16.8)])
    t.flips = [(0.98, "left"), (4.0, "left2"), (7.8, "right2")]


def build(out):
    t = Dinner(NAME, COMMON, TOP, LOW, height=640, led=[(32, 28, 48), (255, 250, 236)]).dress("sprout")
    t.title = "PASS THE SPROUTS"
    P = Art(0, 0, 320, 640)
    X, Y = P.X, P.Y
    floor(P)
    hearth(P)
    P.touch[:] = False
    logs(P)
    woods = P.touch.copy()
    woods[34:] = False
    P.touch[:] = False
    # the table on its floor
    d = table_d(X, Y)
    P.sh |= (table_d(X - 5, Y - 7) < 0) | (d < 9)
    P.sh &= d > 0
    dim(P)
    fir(P, 298, 22, 62)
    parcel(P, 22, 26, 19, 17, -12, "blue", "red", 0.4)
    parcel(P, 40, 58, 14, 15, 14, "red", "gold", 0.5)
    parcel(P, 12, 66, 13, 12, -30, "green", "gold", 0.4)
    chairback(P)
    for w in WHO.values():
        chair(P, w["at"][0], w["at"][1], w["side"])
    chair(P, *CAT, 1)
    objs = P.touch.copy()
    objs0 = objs.copy()
    P.pix(d < 1.2, "ink", 0, touch=False)
    P.pix(d < 0, "oak", table_tone(X, Y), 0.75, touch=False)
    edge = (d < 0) & (d > -5.5)
    P.pix(edge, "oak", np.clip(0.35 + 0.5 * light(X, Y) + 0.35 * (d > -2.0) - 0.45 * (np.abs(d + 3.4) < 0.8), 0, 1), 0.4, touch=False)
    objs &= d > 0
    runner(P)
    dim(P)
    P.touch[:] = objs
    ground = Art(0, 0, 320, 640)
    ground.ix[:] = P.ix
    stars = []
    # the garland on its edge
    for s in (-1, 1):
        x = lambda v: 160 + s * v                                                                         # noqa: E731
        garland(P, [(x(110), 100), (x(118), 118), (x(119), 160), (x(119), 240), (x(119), 330), (x(119), 420), (x(119), 500), (x(119), 552)], 3 + s)
    cheeseboard(P)
    goose_dish(P)
    mash(P)
    pudding(P)
    for k, (w, x, l, r) in enumerate(PLATES):
        plate(P, x, l, r, ("blue", "red", "green")[k % 3])
        dinner(P, k)
    glass(P, 266, 264, "wine")
    glass(P, 86, 196, "gold", 5.4)
    glass(P, 236, 438, "ging", 6)
    for k, (x, l) in enumerate(CANDLES):
        candle(P, x, l, k < 3)
    chalkslate(P)
    coat(P)
    mat(P)
    yourplate(P)
    sleeve(P, -1)
    sleeve(P, 1)
    P.sh[:] = False                                                            # what the company throws on the table
    for fn in [lambda A, w=w: draw_guest(A, w, "crown") for w in WHO] + [lambda A: cat(A.at(*CAT), "peek"), lambda A: santa(A.at(*SANTA), "in"), lambda A: cracker(A, CRL[0], CRL[1], 62),
                                                                       lambda A: cracker(A, CRR[0], CRR[1], 118), lambda A: boat(A.at(59, 575)), lambda A: basket(A.at(261, 576))]:
        A = Art(0, 0, 320, 640)
        fn(A)
        m = A.ix > 0
        s = np.zeros(m.shape, bool)
        for k in (1, 2, 3, 4):
            s[k:, k:] |= m[:-k, :-k]
        P.sh |= s & ~m
    P.sh &= ~(np.isin(P.ix, ramp("fir")) | np.isin(P.ix, ramp("knit"))) & (d < 0)
    dim(P)
    for k in range(34):                                                        # stars out of a packet: they are flat, the ball goes over them
        x, l = 50 + 220 * float(S.hash2(k, 11)), 100 + 450 * float(S.hash2(k, 12))
        if P.touch[int(l) - 5:int(l) + 6, int(x) - 6:int(x) + 7].any() or abs(x - 160) < 48:
            continue
        P.at(x, l, 1, 90 * float(S.hash2(k, 13)))
        r = 3.8 if k % 3 else 5.0
        P.put(poly([((r if i % 2 == 0 else r * 0.42) * cos(i * TAU / 10), (r if i % 2 == 0 else r * 0.42) * sin(i * TAU / 10)) for i in range(10)]), "silver", 0.5 if k % 2 else 0.8)
        stars.append((x, l))
    P.at(0, 0)
    keep = P.touch.copy()
    P.text(160, 505, "PASS THE", "gold", 2, E.F5, centre=True)
    P.text(160, 514, "SPROUTS", "gold", 2, E.F5, centre=True)
    P.touch[:] = keep
    t.ground, t.P, t.stars = ground, P, stars
    # onto the table
    art = P.ix
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    dd = displays()
    t.display(96, D1, dd, 900)
    t.display(96, D2, [dd[1]] + dd[1:], 900)
    for k, c in enumerate(CANDLES):
        t.animate("candle", E.mwin(c[0] - 15, c[1] - 20, c[0] + 15, c[1] + 10), flame_fn(c, ph=k * 0.29), 12, 10, 80)
    t.animate("pudding", E.mwin(PUD[0] - 38, PUD[1] - 48, PUD[0] + 38, PUD[1] + 30), brandy_fn(), 16, 12, 80)
    t.zone = "top"
    t.animate("fire", E.mwin(60, 0, 246, 36), fire_fn(62, 244, 33, 36), 20, 22, 60, free=~objs0)
    t.zone = None
    t.compile()
    moving(t, P)
    t.flippers = [dict(key=k, piv=p, len=FL, rest=a, up=b, r0=6, r1=6, look=lk) for k, (p, a, b, lk) in PIV.items()]
    sprites(t, P)
    t.cast = BASE
    scenes(t)
    events(t)
    story(t)
    demo(t)
    return t, P


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t, P = build(out)
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    t.whole(idx, os.path.join(out, NAME + "-whole.png"), sx=1)
    return t, idx


if __name__ == "__main__":
    main()
