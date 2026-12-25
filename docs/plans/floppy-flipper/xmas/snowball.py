#!/usr/bin/env python3
"""SNOWBALL (a PLANNING picture, no asset pipeline). FLOPPY-FLIPPER-CHRISTMAS.md, section 6.

    OPENBLAS_NUM_THREADS=1 python3 snowball.py [outdir]

Moon-blue snow above, an amber log cabin below, and a ball that grows in the one and melts in the other. HOW IT IS PAINTED:
the snow is a HEIGHT FIELD (drifts, the groomed run, footprints) lit from the upper left; everything else by class Art (from
../surf/overunder.py), straight into palette indices, one ramp a material. Hob's body lies on the plate, her forearms and
paws are the flippers, and her head is a sprite for each thing she thinks. What moves:
  common  lights (tree, eaves, mantel), yard (snow falling), frost, spill (the door's light on the snow), glow (the room), tinsel, icicles, candle, order
  top     aurora, flakes, run (light going down the groomed track), lanterns (the four sizes), ice
  low     fire, warm (firelight on floor and rug), fur (firelight on the cat), pane (snow at the window)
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
NAME = "snowball"

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(20, 12, 32)]),
          ("wall", [(46, 42, 62), (88, 84, 106), (134, 130, 150), (184, 180, 194), (232, 228, 232)]),
          ("snow", [(26, 44, 104), (52, 82, 156), (92, 130, 200), (142, 182, 230), (198, 224, 250), (255, 255, 255)]),
          ("night", [(8, 12, 40), (16, 26, 70)]),
          ("wood", [(24, 10, 12), (46, 20, 16), (76, 36, 20), (112, 58, 28), (152, 86, 42), (194, 124, 64), (232, 174, 104)]),
          ("red", [(78, 8, 24), (146, 16, 32), (214, 34, 42), (252, 98, 76)]),
          ("green", [(8, 32, 36), (14, 66, 50), (36, 112, 62), (112, 176, 86)]),
          ("gold", [(150, 76, 16), (226, 140, 24), (255, 204, 64), (255, 244, 176)]),
          ("skin", [(168, 84, 66), (236, 150, 112), (255, 206, 168)]),
          ("carrot", [(204, 84, 16), (255, 150, 44)]),
          ("pink", [(186, 80, 104), (246, 158, 168)]),
          ("cream", [(150, 128, 124), (218, 200, 180), (252, 244, 226)]),
          ("eye", [(136, 170, 40), (226, 236, 104)]),
          ("teal", [(24, 104, 122), (92, 200, 198)])]
TOP = [("sky", [(6, 8, 34), (12, 18, 58), (22, 34, 88), (40, 58, 126), (74, 96, 168)]),
       ("ice", [(36, 92, 142), (76, 150, 186), (140, 206, 220), (214, 246, 246)]),
       ("fir", [(6, 26, 40), (12, 50, 58), (24, 82, 80)]),
       ("plum", [(62, 44, 104), (112, 80, 150)])]
LOW = [("rug", [(58, 10, 26), (98, 16, 30), (142, 30, 36), (186, 62, 48)]),
       ("navy", [(20, 20, 48), (34, 44, 88), (64, 84, 132)]),
       ("brick", [(44, 24, 26), (84, 42, 34), (126, 66, 46), (168, 98, 66), (204, 138, 96)]),
       ("tan", [(170, 132, 84), (214, 180, 122)]),
       ("coal", [(12, 6, 10), (240, 90, 20)])]
MIX = {"fur": [("ink", 0), ("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3), ("wall", 4)],
       "white": [("wall", 2), ("wall", 3), ("wall", 4), ("snow", 5)],
       "beard": [("cream", 0), ("cream", 1), ("cream", 2), ("snow", 5)],
       "pack": [("snow", 1), ("snow", 2), ("snow", 3), ("snow", 4), ("snow", 5), ("snow", 5)],
       "steel": [("ink", 0), ("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3), ("snow", 5)],
       "logs": [("ink", 0), ("wood", 0), ("wood", 1), ("wood", 2), ("wood", 3), ("wood", 4)],
       "dark": [("ink", 0), ("wood", 0), ("wood", 1), ("wood", 2), ("wood", 3)],
       "coat": [("red", 0), ("red", 1), ("red", 2), ("red", 3)],
       "coal2": [("ink", 0), ("wall", 0), ("wall", 1), ("wall", 3)],
       "amber": [("gold", 0), ("gold", 1), ("gold", 2), ("gold", 3)],
       "nightfir": [("night", 0), ("green", 0), ("green", 1), ("green", 2)],
       "blush": [("skin", 0), ("skin", 1), ("skin", 2), ("cream", 2)],
       "hare": [("wood", 2), ("wood", 3), ("wood", 4), ("wood", 5), ("wood", 6)],
       "wool": [("green", 1), ("green", 2), ("green", 3)]}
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


def hsh(k, s=0):
    return float(S.hash2(np.float64(k), np.float64(s), 3))


def lines(*pts):
    """A closed smooth shape from (x, line) points."""
    return blob(*tr(pts))


# ================================================================================ the snow: a height field ==
RUN = [(2, 36), (26, 52), (64, 68), (112, 81), (168, 92), (226, 99), (270, 106), (291, 122), (274, 138), (226, 143), (176, 144), (134, 155), (112, 172)]
RUNP = dense(RUN, 3.0)
YARD = (100, 274)                                                             # the snowman's place


def run_width(f):
    """Half the width of the groomed run, f 0..1 along it: as wide as the ball will be."""
    return 8.0 + 13.0 * np.clip(f * 1.12, 0, 1) ** 1.1


def ridge(x):
    """Where the hill meets the sky, a line for each x."""
    return 34 + 7 * np.sin(x / 47 + 0.4) + 4 * np.sin(x / 19 + 2) - 12 * np.exp(-((x - 4) / 34.0) ** 2) + 10 * np.clip((x - 150) / 100, 0, 1)


def snow_height(X, Y):
    H = 9.0 * S.fnoise(X, Y * 1.35, 58, 4) + 2.6 * S.noise(X, Y * 1.3, 15, 8)
    y = Y / A_
    for k, (x0, x1, yy, amp, h) in enumerate(((-20, 150, 214, 7, 7), (120, 340, 162, 6, 5), (90, 340, 246, 6, 7), (-20, 200, 306, 5, 6), (170, 340, 312, 4, 5))):
        c = yy + amp * np.sin(X / 33 + k * 1.7) + 3 * np.sin(X / 13 + k)       # drifts: a lip, and a hollow under it
        w = np.clip((X - x0) / 40, 0, 1) * np.clip((x1 - X) / 40, 0, 1)
        d = (y - c)
        H += w * h * np.where(d > 0, np.exp(-d / 13.0), 0)
    return H


def footprints(H, X, Y, pts, r=2.6, gap=9.0):
    P = dense(pts, gap)
    for k, (a, b) in enumerate(zip(P, P[1:])):
        v = (b - a) / (np.hypot(*(b - a)) + 1e-6)
        s = 3.0 if k % 2 else -3.0
        cx, cy = a[0] - v[1] * s, a[1] + v[0] * s
        j, i = int(cy / A_) - 20, int(cx)                                      # the field starts at line 20
        w = (slice(max(0, j - 6), j + 7), slice(max(0, i - 7), i + 8))
        q = np.hypot(X[w] - cx, (Y[w] - cy) * 0.8)
        H[w] -= 3.0 * np.clip(1.3 - q / r, 0, 1)


def snowfield(P):
    """Lines 20 to 346, x 0 to 320: height, light, tone."""
    sl = (slice(20, 346), slice(None))
    X, Y = P.X[sl], P.Y[sl]
    y = Y / A_
    H = snow_height(X, Y)
    d, s, sd, ux, uy, L = along(X, Y, RUNP)
    f = s / L
    w = run_width(f)
    q = d * sd
    end = np.clip((1 - f) * 7, 0, 1)                                           # it runs out on to the hill
    inn = E.smooth(1.5, -1.5, d - w)
    H += end * (-7.0 * inn + 3.4 * np.exp(-((d - w - 3.0) / 2.2) ** 2))
    H += end * inn * 0.34 * np.cos(TAU * q / 3.6)
    rr = np.hypot(X - YARD[0], (Y - YARD[1] * A_) * 1.55)                       # three rings trodden in the yard
    for r in (13, 23, 34):
        H -= 2.0 * np.exp(-((rr - r) / 1.8) ** 2)
    pd = np.hypot((X - 78) / 58.0, (y - 184) / 21.0)
    H += 5.0 * np.exp(-((pd - 1.09) / 0.07) ** 2)
    footprints(H, X, Y, [(128, 322), (140, 306), (150, 292), (146, 274), (138, 268)])
    footprints(H, X, Y, [(178, 322), (196, 304), (216, 296), (240, 304)])
    footprints(H, X, Y, [(140, 262), (150, 240), (140, 224), (122, 210)], 2.0, 8)
    gy, gx = np.gradient(H, A_, 1.0)
    l_ = -(gx * -0.62 + gy * -0.78)
    V = 0.33 + 0.34 * l_ + 0.10 * (S.fnoise(X, Y, 70, 9) - 0.5) - 0.07 * np.clip((np.abs(X - 160) - 90) / 70, 0, 1)
    V = np.where(inn * end > 0.5, V - 0.11 - 0.05 * (q < 0), V)
    V += 0.36 * end * np.exp(-((d - w - 2.2) / 1.5) ** 2) * (sd > 0)            # the crisp near lip of it
    V -= 0.22 * end * np.exp(-((d - w + 0.6) / 1.2) ** 2) * (sd < 0)
    V = np.where((S.hash2(np.floor(X), np.floor(y), 5) > 0.997) & (V > 0.35), 1.0, V)
    m = np.zeros(P.ix.shape, bool)
    m[sl] = y > ridge(X)
    v = np.zeros(P.ix.shape, np.float32)
    v[sl] = V
    P.pix(m, "snow", np.clip(v, 0.02, 1.0), 0.5, False)
    P.runinfo = (sl, inn * end > 0.5, s, q, w, L)


def sky(P):
    X, y = P.X, P.Y / A_
    m = y < 70
    P.pix(m, "sky", np.clip(0.05 + y / 62 + 0.07 * (S.fnoise(X, y * 3, 40, 2) - 0.5), 0, 1), 0.9, False)
    for k in range(70):
        x, l = int(320 * hsh(k, 1)), int(44 * hsh(k, 2) ** 1.3)
        P.ix[l, x] = ramp("snow")[4 if k % 3 else 5]
        if k % 11 == 0 and 0 < x < 319 and l > 0:
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                P.ix[l + b, x + a] = ramp("snow")[2]
    for far, peaks in ((1, ((10, 16, 34), (58, 10, 40), (96, 20, 30), (150, 9, 46), (206, 17, 34), (262, 8, 44), (318, 15, 36))), (0, ((-6, 27, 30), (34, 24, 26), (80, 28, 30), (124, 24, 28), (178, 30, 30), (300, 26, 34)))):
        top = np.full(X.shape, 99.0)
        side = np.zeros(X.shape)
        for k, (px, py, half_w) in enumerate(peaks):                           # each a peak: lit on the left, blue on the right
            rag = 2.6 * (S.noise(X, X * 0 + k, 5, 7 + k) - 0.5)
            c = py + np.abs(X - px) / half_w * (62 - py) * 0.72 + rag
            sp = px + 0.5 * (y - py) + 5 * (S.noise(X * 0 + k * 9, y * 1.0, 6, 3) - 0.5)                     # the spur that parts them
            nearer = c < top
            side = np.where(nearer, np.where(X < sp, 1.0, 0.0), side)
            top = np.where(nearer, c, top)
        m = (y > top) & (y < 70)
        gully = S.noise(X * 1.4 + 0.9 * y, y * 0.8, 5, 12)
        snowy = np.where(side > 0, 0.62 - 0.30 * (gully > 0.62), 0.24 - 0.10 * (gully > 0.60)) - 0.014 * np.clip(y - top, 0, 30)
        if far:
            P.pix(m, "sky", np.clip(0.62 + 0.36 * side - 0.2 * (gully > 0.62), 0, 1), 0.4, False)
        else:
            P.pix(m, "snow", np.clip(snowy, 0, 1), 0.5, False)


def fir(P, x, line, h, w=None, tiers=4, seed=1, snow_=1.0, lean=0.0, rp="nightfir", out=1.2, v=0.5, sc=1.0, trunk=True):
    """A stout fir with snow lying on it. h, w: true units."""
    w = w or h * 0.86
    P.at(x, line, sc)
    if trunk:
        P.put(box(-w * 0.07, -h * 0.12, w * 0.07, 2), "logs", 0.4, out, lit=0.3, fall=2)
    for k in range(tiers):
        f = k / tiers
        yb, yt = -h * (0.08 + 0.80 * f), -h * min(1.0, 0.08 + 0.80 * f + 0.46 - 0.06 * k)
        hw = w / 2 * (1 - 0.80 * f)
        dx = lean * h * f
        dx1 = lean * h * min(1.0, f + 0.46)
        n = max(4, int(hw / 3.4))
        bot = []
        for i in range(2 * n + 1):                                             # boughs: a ragged hem
            u = -1 + i / n
            sag = h * 0.055 * (1 - u * u)
            bot.append((dx + u * hw, yb + sag + (2.6 if i % 2 else -1.6) + 1.6 * (hsh(i + 9 * k, seed) - 0.5)))
        P.put(poly([(dx1, yt)] + [(dx + hw * 0.42, (yt + yb) / 2 - h * 0.01)] + bot[::-1] + [(dx - hw * 0.42, (yt + yb) / 2 - h * 0.01)]), rp,
              lambda X, Y: v + 0.10 - 0.55 * np.clip((X - dx) / hw, -0.4, 1) * 0.6 - 0.35 * np.clip((yb - Y) / (yb - yt) - 0.55, 0, 1) + 0.24 * (S.noise(X * 1.5 + Y * 0.7, Y * 0.8, 3.0, seed) - 0.5), out, name="tier", dith=0.5)
        if snow_:
            sh = None
            m = max(3, int(hw / 4.2))
            for i in range(-m, m + 1):                                         # pillows of it along each bough
                u = i / m
                if hsh(i + 31 * k, seed + 5) > 0.55 + 0.5 * snow_:
                    continue
                cx = dx + u * hw * 0.86
                cy = yb - (yb - yt) * 0.10 - (1 - abs(u)) * (yb - yt) * 0.30 + 1.5 * (hsh(i, seed + k) - 0.5)
                q = ell(cx, cy, hw * 0.21 + 1.6, (h * 0.045 + 1.4) * (0.8 + 0.5 * hsh(i, seed + 2 * k)), rot=16 * u)
                sh = q if sh is None else sh | q
            top = ell(dx1, yt + h * 0.035, hw * 0.16 + 1.6, h * 0.06 + 0.8)
            sh = top if sh is None else (sh | top if k == tiers - 1 else sh)
            P.put(sh, "pack", lambda X, Y: 0.60 - 0.42 * np.clip((X - dx) / hw, -0.5, 1), 0.0, lit=0.34, fall=3.2, dith=0.4)
    P.at(0, 0)


def lantern(P, x, line, idx, sc=1.0, h=20):
    """A lamp on a post, with snow on its hat. idx: the lamp's colour (a run's)."""
    P.at(x, line, sc)
    P.put(box(-1.2, -h, 1.2, 2), "logs", 0.6, 0.9)
    P.put(box(-4, -h - 9, 4, -h + 1, 1), "ink", 0, 0.9)
    RUNR["_l"] = np.array([idx], np.int16)
    P.put(box(-2.8, -h - 8, 2.8, -h, 0.6), "_l", 0)
    P.put(box(-0.5, -h - 8, 0.5, -h), "ink", 0)
    P.put(poly([(-6, -h - 8), (0, -h - 13), (6, -h - 8)]), "ink", 0, 0.8)
    P.put(ell(-0.4, -h - 11.4, 4.8, 2.6), "pack", 0.8, 0, lit=0.3, fall=2)
    P.at(0, 0)


def frame(P, x, line, rp="logs", v=0.62):
    """A wooden frame for a display whose glass is at (x, line)."""
    a, b = tr([(x, line), (x + 128, line + 48)])
    P.at(0, 0)
    P.put(box(a[0] - 8, a[1] - 8, b[0] + 8, b[1] + 8, 3), rp, lambda X, Y: v + 0.20 * (S.fnoise(X * 0.4, Y * 3.2, 5, 7) - 0.5), 1.5, lit=0.30, fall=4, name="fr", dith=0.4)
    for sx in (a[0] - 4.2, b[0] + 4.2):                                        # the uprights go the other way
        P.put(box(sx - 3.8, a[1] - 8, sx + 3.8, b[1] + 8), rp, lambda X, Y: v + 0.02 + 0.20 * (S.fnoise(X * 3.2, Y * 0.4, 5, 9) - 0.5), clip="fr", lit=0.25, fall=2, dith=0.4)
        for yy in (a[1] - 4, b[1] + 4):
            P.put(ell(sx, yy, 1.5), "gold", 0.66, 0.6)
    P.put(box(a[0] - 2, a[1] - 2, b[0] + 2, b[1] + 2), "ink", 0)
    P.at(0, 0)


def signpost(P):
    """Display 1: the trail map at the top of the run, on two posts, with snow lying on it."""
    x, l = 176, 20
    for xx in (190, 290):
        P.at(xx, l + 52)
        P.put(box(-4, -2, 4, 14), "logs", 0.55, 1.2, lit=0.4, fall=3)
        P.put(ell(0, 14, 9, 3.6), "pack", 0.7, 0, lit=0.4, fall=3)
    frame(P, x, l)
    pts = [(166, 13), (172, 8), (190, 7), (206, 9), (230, 6), (252, 8), (276, 6), (300, 8), (312, 12), (314, 17), (306, 16), (290, 19), (270, 15.5), (244, 18), (216, 15.5), (196, 18), (178, 15), (168, 18)]
    P.put(lines(*pts), "pack", 0.72, 1.2, lit=0.42, fall=6, dith=0.4)
    for k, xx in enumerate((186, 206, 262, 296)):
        P.put(poly(tr([(xx - 1.8, 16.5), (xx + 1.8, 16.5), (xx, 23 + 3 * (k % 2))])), "ice", 0.8, 0.7)


SLATE = (96, 444)


def easel(P):
    """Display 2: the children's blackboard, on its easel. It stands on the floor, and its legs show."""
    x, l = SLATE
    P.at(0, 0)
    P.put(poly(tr([(80, 508), (92, 492), (238, 492), (240, 508)])), "ink", 0, 0, mask=lambda X, Y: (np.floor(X) + np.floor(Y / A_)) % 2 < 1)
    for a, b in (((104, 430), (90, 509)), ((216, 430), (230, 509))):
        P.put(taper(*tr([a, b]), 3.4, 3.8), "wood", 0.5, 1.3, lit=0.5, fall=3)
    P.put(cap(tr([(98, 502), (222, 502)]), 2.2), "wood", 0.36, 1.1, lit=0.3, fall=2)
    frame(P, x, l, "wood", 0.55)
    P.put(box(100, 497.4 * A_, 220, 501.6 * A_, 1), "wood", 0.66, 1.2, lit=0.4, fall=2)     # the ledge, and what is on it
    P.put(box(112, 494.6 * A_, 122, 497 * A_, 1), "cream", 1.0, 0.8) and P.put(box(126, 495 * A_, 131, 497 * A_, 1), "red", 0.8, 0.8)
    P.put(box(186, 492.8 * A_, 206, 497 * A_, 1), "wood", 0.8, 0.9) and P.put(box(186, 495 * A_, 206, 497 * A_), "cream", 0.5)


def pond(P):
    X, y = P.X, P.Y / A_
    d = np.hypot((X - 78) / 57.0, (y - 184) / 20.5) + 0.05 * (S.noise(X, y, 14, 2) - 0.5)
    m = d < 1
    P.pix(d < 1.035, "snow", 0.02, 0, False)
    v = 0.36 + 0.34 * np.clip((184 - y) / 22, -1, 1) + 0.10 * (S.fnoise(X * 0.5, y * 3, 9, 4) - 0.5)
    v += 0.35 * (np.abs(np.sin((X * 0.55 + y * 1.6) / 17.0)) < 0.10)              # long reflections
    P.pix(m & (y < T.TOP1), "ice", np.clip(v, 0, 0.92), 0.8, False)
    P.pix(m & (y >= T.TOP1), "snow", 0.2, 0.5, False)
    for a, b, r in (((92, 178), 1.1, 15), ((62, 188), 0.7, 11), ((84, 190), 0.9, 19)):                       # what skates have written on it
        q = np.hypot((X - a[0]), (y - a[1]) * 2.2)
        P.pix(m & (np.abs(q - r) < 0.7) & (np.arctan2(y - a[1], X - a[0]) < 2.2 * b) & (y < T.TOP1), "ice", 1.0, 0, False)
    return m & (y < T.TOP1)


def owltree(P):
    """An old dead pine on the left with a box in it."""
    P.at(0, 0)
    P.put(lines((-4, 84), (14, 82), (20, 92), (17, 112), (20, 136), (26, 150), (-4, 150)), "logs", lambda X, Y: 0.44 + 0.3 * (S.fnoise(X * 2.6, Y * 0.35, 7, 3) - 0.5), 1.4, lit=0.35, fall=8, dith=0.6)
    P.put(lines((-4, 78), (8, 76), (18, 80), (22, 86), (12, 88), (4, 86), (-4, 90)), "pack", 0.7, 1.1, lit=0.4, fall=5)
    P.put(strand(tr([(12, 134), (28, 128), (38, 118)]), 3.0, 1.2), "logs", 0.5, 1.1, lit=0.3, fall=2)
    P.put(strand(tr([(16, 129.6), (28, 125), (36, 117)]), 1.6, 0.8), "pack", 0.8, 0)
    P.at(*OWL)
    P.put(box(-15, -17, 15, 18, 1), "logs", lambda X, Y: 0.68 + 0.16 * (S.fnoise(X * 2.6, Y * 0.35, 5, 3) - 0.5), 1.3, lit=0.3, fall=3, name="bx")
    P.put(poly([(-19, -14), (-15, -21), (15, -21), (19, -14)]), "logs", 0.4, 1.2, lit=0.3)
    P.put(blob((-19, -16), (-15, -24), (0, -27), (15, -24), (19, -16), (7, -17), (-6, -15.4)), "pack", 0.75, 1.1, lit=0.35, fall=4)
    P.put(ell(0, -1, 11.0), "ink", 0, 0.8)
    P.put(ell(0, -1, 11.0) - ell(1, 0.6, 10.6), "logs", 1.0)
    P.put(cap([(-6, 14), (6, 14)], 1.2), "logs", 0.9, 0.7)
    P.at(0, 0)


OWL = (26, 112)


def owl(A, pose="looks"):
    """In the box: two eyes and an opinion."""
    A.put(blob((-9.6, 10), (-10.4, -2), (-7, -10), (0, -12.4), (7, -10), (10.4, -2), (9.6, 10), (0, 12)), "white", lambda X, Y: 0.80 - 0.7 * ((np.floor(X / 2) + 2 * np.floor(Y / 2.4)) % 5 == 0) * (Y > 3), 1.0, lit=0.35, fall=5)
    for s in (-1, 1):
        A.put(ell(4.4 * s, -2, 5.0), "white", 0.98, 0.5, line="wall", lit=0.1)
        if pose == "blink":
            A.put(ell(4.4 * s, -2, 3.6), "white", 0.8, 0.4)
            A.put(strand([(4.4 * s - 3, -2), (4.4 * s, -0.8), (4.4 * s + 3, -2)], 0.6, 0.6), "ink", 0)
        else:
            gz = 1.0 if pose == "looks" else 0
            A.put(ell(4.4 * s, -2, 3.7), "gold", 0.66, 0.7)
            A.put(ell(4.4 * s + gz, -1.8 + 0.4 * gz, 2.0 if gz else 2.8), "ink", 0)
            A.dot(4.4 * s + gz - 1, -3, "snow", 5)
    A.put(poly([(-1.8, -0.6), (1.8, -0.6), (0, 4.0)]), "carrot", 1.0, 0.5)
    for s in (-1, 1):
        A.put(strand([(1.2 * s, -4.6), (5 * s, -7.4), (9.4 * s, -8.4)], 1.1, 0.7), "wall", 0.25)


# ======================================================================================= the yard, common colours ==
def logpile(P):
    P.at(270, 292)
    P.put(ell(4, 9, 42, 8), "snow", 0.08, 0, mask=lambda X, Y: Y > 2)
    n = 0
    for row, (cnt, y0) in enumerate(((4, 0), (3, -13), (2, -26))):
        for k in range(cnt):
            x = (k - (cnt - 1) / 2) * 15.4 + 2 * (hsh(k, row) - 0.5)
            P.put(ell(x, y0, 7.6), "logs", 0.36, 1.3, lit=0.4, fall=3)
            P.put(ell(x, y0, 5.9), "wood", lambda X, Y, x=x, y0=y0: 0.72 + 0.10 * np.cos(np.hypot(X - x + 0.6, Y - y0 - 0.4) * 2.7) - 0.02 * (X - x))
            P.put(ell(x + 0.4, y0 + 0.4, 1.0), "wood", 0.4)
            for a in range(3):
                b = 6.28 * hsh(n, a)
                P.put(cap([(x + 1.6 * cos(b), y0 + 1.6 * sin(b)), (x + 5.4 * cos(b), y0 + 5.4 * sin(b))], 0.35), "wood", 0.4)
            n += 1
    P.put(blob((-19, -31), (-14, -38), (0, -40), (13, -38), (19, -31), (14, -29), (8, -31), (0, -28), (-8, -31), (-13, -28.5)), "pack", 0.75, 1.2, lit=0.4, fall=5)
    P.put(blob((-30, -15), (-24, -22), (-16, -20), (-17, -16), (-24, -14)) | blob((30, -15), (24, -22), (16, -20), (17, -16), (24, -14)), "pack", 0.72, 1.0, lit=0.35, fall=4)
    P.at(0, 0)


def barrel(P, x=210, line=306, sc=1.0):
    P.at(x, line, sc)
    P.put(ell(4, 11, 15, 4), "snow", 0.08)
    P.put(blob((-9, -13), (9, -13), (12, 0), (9, 12), (-9, 12), (-12, 0)), "logs", lambda X, Y: 0.60 + 0.12 * (np.floor((X + 13) / 4.4) % 2) - 0.4 * np.clip((X - 1) / 12, 0, 1), 1.3, lit=0.25, fall=4, name="br")
    for y in (-8, 7):
        P.put(cap([(-14, y), (0, y + 1.6), (14, y)], 1.3), "steel", 0.62, clip="br", lit=0.2)
    P.put(blob((-10, -12), (-8, -18), (0, -20), (8, -18), (10, -12), (4, -11), (-3, -12.6)), "pack", 0.76, 1.1, lit=0.4, fall=4)
    P.at(0, 0)


def order(t, P):
    """A board on a post by the place in the yard: which of the three he wants next."""
    i = t.lamprun("order", 3, [(255, 236, 150)] * 3, [(40, 44, 84)] * 3, [[1.0, 0.0, 0.0]] * 5 + [[1.0, 1.0, 0.0]] * 5 + [[1.0, 1.0, 1.0 if k % 2 else 0.1] for k in range(8)], 200)
    P.at(44, 268)
    P.put(ell(3, 1, 9, 3), "snow", 0.08)
    P.put(box(-2.4, -20, 2.4, 1), "logs", 0.6, 1.2, lit=0.3, fall=2)
    P.put(box(-11, -52, 11, -14, 2), "logs", lambda X, Y: 0.60 + 0.2 * (S.fnoise(X * 3, Y * 0.4, 5, 3) - 0.5), 1.4, lit=0.3, fall=3, dith=0.4)
    for k, (y, r) in enumerate(((-24, 7.6), (-36.4, 5.6), (-45.6, 3.9))):
        RUNR["_l"] = np.array([i + k], np.int16)
        P.put(ell(0, y, r), "_l", 0, 1.0)
    P.put(blob((-14, -50), (-12, -56), (0, -59), (12, -56), (14, -50), (5, -51), (-4, -49.6)), "pack", 0.8, 1.1, lit=0.4, fall=4)
    P.at(0, 0)


def sledge(P):
    P.at(172, 262, 1, 6, True)
    P.put(blob((-22, 8), (24, 8), (28, 12), (-20, 12)), "snow", 0.1)
    for y in (-4.5, 7):
        P.put(strand([(-22, y), (12, y), (22, y - 1), (27, y - 6), (24, y - 9)], 1.3, 1.3), "red", 0.6, 1.0)
    for k in range(5):
        P.put(box(-19 + 7.4 * k, -6, -13.6 + 7.4 * k, 8, 0.6), "wood", 0.72, 1.0, lit=0.3, fall=2)
    P.at(0, 0)


def banks(P):
    """The sides of the table out of doors: banks of snow, crisp, with a dark wood behind them."""
    for side in (-1, 1):
        ys = np.arange(60 if side > 0 else 150, 336, 4.0)
        q = lambda y: 9 + 5 * sin(y / 17.0 + side) + 3 * sin(y / 7.1) + (6 if side < 0 and y > 210 else 0)              # noqa: E731
        pts = [(q(y) if side < 0 else 320 - q(y) * 0.8, y) for y in ys]
        ed = -8 if side < 0 else 328
        P.put(poly(tr([(ed, ys[0])] + pts + [(ed, 336)])), "nightfir", lambda X, Y: 0.30 + 0.5 * (S.noise(X, Y, 4, 3) - 0.5), 0)
        for k, y in enumerate(np.arange(ys[0] + 16, 340, 21)):
            fir(P, (2 if side < 0 else 318) + side * 2 * (k % 2), y, 34, 30, 3, 40 + k, 0.7, v=0.36)
        P.put(strand(tr(pts), 4.2, 4.2, 1), "pack", 0.66, 1.3, lit=0.5, fall=5, dith=0.4)
        P.put(strand(tr([(a - 1.2, b) for a, b in pts]), 1.0, 1.0, 1), "snow", 1.0)


def eaves(P):
    """The wall of the cabin, from the yard to the room: snow, logs lit blue above and amber below, a door in the middle."""
    P.at(0, 0)

    def logs(X, Y):
        y = Y / A_ - 343
        k = np.floor(y / 11)
        f = y / 11 - k
        g = S.fnoise(X * 0.30 + 40 * k, Y * 3.0, 6, 3) - 0.5
        lit = np.exp(-((f - 0.20) / 0.17) ** 2) * 0.34
        return np.clip(0.30 + lit * (1.15 - 0.15 * k) - 0.42 * np.clip(f - 0.62, 0, 1) - 0.5 * (f < 0.06) + 0.22 * g, 0, 1)
    P.put(box(-4, 340 * A_, 324, 376 * A_), "logs", logs, 0, dith=0.5, name="wall")
    P.put(box(-4, 365 * A_, 324, 376 * A_), "wood", lambda X, Y: logs(X, Y) + 0.16, 0, dith=0.5, mask=lambda X, Y: ((Y / A_ - 343) / 11 % 1) > 0.42)  # the room's light on the underside
    P.put(box(-4, 343 * A_, 324, 376 * A_), "snow", 0.32, 0, mask=lambda X, Y: (np.abs((Y / A_ - 343) / 11 % 1 - 0.16) < 0.07) & (S.noise(X * 0.3, Y * 2, 4, 6) > 0.42))   # and the moon's on top
    for y in (354, 365):
        P.put(cap(tr([(-4, y), (324, y)]), 0.7), "ink", 0)
    for x in (40, 222):                                                        # little windows, lit
        P.at(x, 360)
        P.put(box(-14, -12, 14, 13, 1), "logs", 0.7, 1.3, lit=0.3, fall=2)
        P.put(box(-11, -9, 11, 10), "gold", lambda X, Y: 0.70 - 0.25 * np.hypot(X / 11, (Y - 2) / 10), 0.8, dith=0.6)
        P.put(box(-1, -9, 1, 10) | box(-11, -0.6, 11, 1.2), "logs", 0.5)
        P.put(blob((-15, 11), (-6, 9), (6, 10.4), (15, 10), (15, 14), (-15, 14)), "pack", 0.8, 0.8)
    P.at(84, 361)                                                              # the letter box
    P.put(box(-17, -8, 17, 9, 2), "gold", 0.4, 1.2, lit=0.5, fall=3, name="lb")
    P.put(box(-13, -4.6, 13, 0.8, 1), "ink", 0)
    P.put(box(-13, -4.6, 13, -2.4), "gold", 0.0)
    P.text(84, 361 + 2.0, "LETTERS", "ink", 0, centre=True)
    P.at(268, 336)                                                             # the chimney
    P.put(poly([(-17, -22), (17, -22), (19, 12), (-19, 12)]), "steel", lambda X, Y: 0.30 + 0.34 * facets(X, Y, 9, 4, 1.2, 0.8)[0] - 0.4 * (facets(X, Y, 9, 4, 1.2, 0.8)[1] < 0.12), 1.4, lit=0.3, fall=5, dith=0.4)
    P.put(box(-21, -27, 21, -19, 2), "steel", 0.62, 1.3, lit=0.4, fall=3)
    P.put(ell(0, -26, 15, 5), "ink", 0, 0.8)
    P.put(ell(0, -25, 12, 3.4), "red", 0.33) and P.put(ell(0, -24.6, 8, 2), "carrot", 0.0)
    P.put(blob((-22, -26), (-17, -31), (-12, -29), (-14, -24)) | blob((22, -26), (16, -31), (11, -29), (14, -24)), "pack", 0.8, 1.0, lit=0.3)
    P.at(0, 0)
    for a, b in ((-6, 131), (189, 247), (289, 326)):                           # snow along the top of the wall, thick and sagging
        top = [(x, 327 + 2.4 * sin(x / 11.0) + 1.6 * sin(x / 5.3 + 1)) for x in np.arange(a, b + 1, 7)]
        bot = [(x, 344 + 3.0 * abs(sin(x / 8.0 + 0.7)) + 1.2 * sin(x / 3.9)) for x in np.arange(a, b + 1, 5)][::-1]
        P.put(poly(tr([(a, 335)] + top + [(b, 333)] + bot)), "pack", lambda X, Y: 0.92 - 0.62 * np.clip((Y / A_ - 327) / 20, 0, 1) + 0.10 * (S.noise(X, Y, 9, 2) - 0.5), 1.4, lit=0.25, fall=4, dith=0.5)
    P.put(box(139, 332 * A_, 181, 376 * A_), "gold", lambda X, Y: 0.60 + 0.25 * np.clip((Y / A_ - 340) / 40, 0, 1) - 0.3 * np.abs(X - 160) / 21, 0, dith=0.7)
    for x in (134, 186):                                                       # the door: two posts with snow on them
        P.at(x, 354)
        P.put(box(-5, -26, 5, 26, 1), "logs", lambda X, Y: 0.55 + 0.22 * (S.fnoise(X * 3, Y * 0.4, 5, 3) - 0.5), 1.4, lit=0.5, fall=4)
        P.put(blob((-8, -24), (-6, -31), (0, -33), (6, -31), (8, -24), (2, -23), (-3, -24.4)), "pack", 0.8, 1.1, lit=0.4, fall=4)
    P.at(0, 0)


def icicles(P):
    was = P.ix.copy()
    for k, x in enumerate((104, 113, 121, 199, 206, 242, 10, 20, 60, 66, 300, 311)):
        h = 9 + 9 * hsh(k, 6)
        P.at(x, 346)
        P.put(poly([(-2.6, -3), (2.6, -3), (0.2, h)]), "snow", lambda X, Y: 0.86 - 0.25 * (X > 0.4), 0.8)
    P.at(0, 0)
    P.ice = P.ix != was


def door(A, pose="shut"):
    """The two leaves. shut; open: swung in, seen edge on."""
    for s in (-1, 1):
        if pose == "shut":
            q = [(-20.5, -22), (-0.6, -26), (-0.6, 26), (-20.5, 26)]
        else:
            q = [(-20.5, -22), (-11, -16), (-11, 34), (-20.5, 26)]
        q = [(a * -s, b) for a, b in q]
        A.put(poly(q), "logs", lambda X, Y: 0.66 + 0.10 * (np.floor(np.abs(X) / 5) % 2) - 0.40 * (np.abs(X) % 5 < 0.8) + 0.16 * (S.fnoise(X * 3, Y * 0.4, 5, 3) - 0.5), 1.3, lit=0.25, fall=3, name="lf")
        for y in (-14, 17):
            A.put(box(-20, y - 1.6, 20, y + 1.6), "steel", 0.4, clip="lf", lit=0.3)
        A.put(ell((3.4 if pose == "shut" else 13) * s, 5, 1.7), "gold", 0.8, 0.8)
    if pose == "shut":
        A.put(ell(0, -8, 9, 9) - ell(0, -8, 4.4, 4.4), "green", lambda X, Y: 0.5 + 0.5 * (S.noise(X, Y, 2.2, 3) - 0.5), 1.1, lit=0.3, fall=3)
        A.put(poly([(0, 0), (-6, 3), (-5, -3)]) | poly([(0, 0), (6, 3), (5, -3)]), "red", 0.75, 0.9)
        for a in range(5):
            A.dot(6.6 * cos(a * 1.25 + 3.4), -8 + 6.6 * sin(a * 1.25 + 3.4), "red", 3)


# ============================================================================================== the room ==
FIRE = (285, 548)                                                             # the middle of the fire's foot


def near_fire(X, Y):
    return np.clip(1.10 - np.hypot(X - FIRE[0], Y - (FIRE[1] - 16) * A_) / 175.0, 0, 1)


def floor(P):
    X, Y = P.X, P.Y
    y = Y / A_
    m = y >= 376
    w = 23.0
    k = np.floor(X / w)
    f = X / w - k
    jy = (Y + 77 * S.hash2(k, 0 * k, 5)) / 88
    joint = np.floor(jy)
    jy = jy - joint
    g = S.fnoise(X * 2.6 + 31 * k, Y * 0.17 + 9 * joint, 7, 6)
    knot = np.hypot((X - (k + 0.3 + 0.4 * S.hash2(k, joint, 4)) * w) * 1.6, (jy - 0.5) * 88 * 0.7)
    v = 0.35 + 0.34 * (g - 0.5) + 0.10 * (S.hash2(k, joint, 2) - 0.5) + 0.34 * near_fire(X, Y)
    v += 0.05 * np.cos(np.minimum(knot, 9) * 1.6) * (knot < 9) * (S.hash2(k, joint, 8) > 0.5)
    v += 0.11 * np.exp(-((f - 0.07) / 0.03) ** 2)
    v += 0.24 * np.exp(-np.hypot((X - 160) / 52, (y - 384) / 34) ** 2)            # what comes in at the door
    v += 0.10 * np.exp(-np.hypot((X - 48) / 50, (y - 440) / 34) ** 2)             # and what the tree gives
    v -= 0.26 * E.smooth(388, 376, y)
    v = np.where((f < 0.035) | (jy < 0.014), 0.0, v)
    P.pix(m, "logs", np.clip(v, 0, 0.86), 0.55, False)


def sidelogs(P):
    """The side walls of the room: a log standing on its end each side, thick."""
    for s in (-1, 1):
        x0, x1 = (-4, 11) if s < 0 else (309, 324)
        P.at(0, 0)
        P.put(box(x0, 374 * A_, x1, 644 * A_), "logs", lambda X, Y: 0.32 + 0.18 * np.cos((X - (4 if s < 0 else 314)) / 6.0) + 0.26 * (S.fnoise(X * 2.2, Y * 0.2, 7, 11) - 0.5) + 0.18 * near_fire(X, Y), 1.5, dith=0.5)
        P.put(cap(tr([(10.2 if s < 0 else 309.8, 376), (10.2 if s < 0 else 309.8, 642)]), 0.8), "wood", 0.72)


def threshold(P):
    """Inside the door: a mat, his wet prints from it to the chair, and her dish."""
    P.at(160, 391)
    P.put(poly([(-27, -7), (27, -7), (32, 9), (-32, 9)]), "coat", lambda X, Y: 0.30 + 0.10 * (np.floor(Y / 2) % 2), 1.3, lit=0.25, fall=3, name="mt")
    P.put(poly([(-22, -4), (22, -4), (26, 6), (-26, 6)]) - poly([(-20, -2.6), (20, -2.6), (24, 4.6), (-24, 4.6)]), "gold", 0.4, clip="mt")
    for k in range(15):
        P.put(cap([(-32 + 4.57 * k, 9), (-32.6 + 4.66 * k, 12)], 0.6), "gold", 0.33)
    P.text(160, 391 - 2, "WIPE", "gold", 2, centre=True)
    for x, y, r in ((-14, -4, 5), (25, 5, 6), (-24, 7, 3)):
        P.put(ell(x, y, r, r * 0.5), "snow", 0.9, 0.7, line="snow", lit=0.2)
    for k, (x, l) in enumerate(((180, 400), (188, 408), (201, 408), (207, 417), (220, 415))):
        P.at(x, l, 1, 62 if k % 2 else 74)
        P.put(ell(0, 0, 2.8, 4.8) | ell(0, 7.6, 2.4, 2.4), "snow", 0.2, 0, dith=0.4)
        P.put(cap([(-1.2, -2), (-1.0, 2)], 0.5), "snow", 0.8)
    P.at(116, 410)
    P.put(ell(2, 6, 17, 4), "ink", 0)
    P.put(blob((-15, -4), (15, -4), (17, 6), (0, 9), (-17, 6)), "teal", 0.4, 1.3, lit=0.45, fall=4)
    P.put(ell(0, -4, 14.6, 4.4), "teal", 0.9, 1.1) and P.put(ell(0, -3.4, 11.6, 3.0), "ink", 0)
    P.put(cap([(-7, -4.4), (5, -5.4)], 0.8) | cap([(-3, -7), (-2, -2.6)], 0.6) | cap([(0, -7.4), (1, -3)], 0.6) | cap([(3, -7.4), (4, -3)], 0.6) | poly([(-7, -4.4), (-11, -7), (-10.6, -2)]) | ell(6.6, -5.6, 2.8, 2.2), "cream", 1.0, 0.7)
    P.text(116, 411, "HOB", "cream", 2, centre=True)
    P.at(0, 0)


def baubles(P, pts):
    for k, (x, l, rp) in enumerate(pts):
        P.at(x, l)
        P.put(ell(0, 0, 3.4), rp, 0.66, 0.8, lit=0.4, fall=3)
        P.dot(-1.2, -1.6, "snow", 5)
    P.at(0, 0)


def parcel(P, x, line, w, h, rp, bow, rot=0, v=0.6):
    P.at(x, line, 1, rot)
    P.put(box(-w / 2, -h, w / 2, 0), rp, v, 1.3, lit=0.25, fall=4, name="pc")
    P.put(box(-w / 2, -h, w / 2, -h + 3), rp, min(1, v + 0.3), clip="pc")
    P.put(box(-1.8, -h, 1.8, 0) | box(-w / 2, -h * 0.55, w / 2, -h * 0.55 + 3), bow, 0.8, clip="pc")
    P.put(ell(-3.6, -h - 2, 4, 2.4, 24) | ell(3.6, -h - 2, 4, 2.4, -24), bow, 0.8, 1.0, lit=0.4, fall=2)
    P.at(0, 0)


TREE = (50, 470)


def tree(P):
    x, l = TREE
    P.at(x, l)
    P.put(blob((-11, -4), (11, -4), (8, 12), (-8, 12)), "red", 0.5, 1.3, lit=0.4, fall=4)
    P.put(box(-13, -7, 13, -1.6, 1), "red", 0.75, 1.1, lit=0.3)
    P.at(0, 0)
    fir(P, x, l - 3, 100, 78, 5, 7, 0, 0, "green", 1.3, 0.52)
    P.at(x, l - 3)
    for k, (y0, w_) in enumerate(((-17, 30), (-38, 23), (-58, 17))):           # tinsel
        P.put(strand([(-w_, y0 - 5), (-w_ * 0.4, y0 + 3), (w_ * 0.4, y0 + 3), (w_, y0 - 5)], 1.2, 1.2), "gold", lambda X, Y: 0.5 + 0.5 * np.sin(X * 2.1), 0.5, line="green")
    baubles(P, [(x - 26, l - 14, "red"), (x + 8, l - 10, "gold"), (x + 27, l - 17, "teal"), (x - 9, l - 27, "gold"), (x + 17, l - 33, "red"), (x - 20, l - 38, "teal"), (x + 3, l - 45, "red"), (x - 9, l - 57, "gold"), (x + 9, l - 63, "teal")])
    star = [((8.4 if i % 2 == 0 else 3.6) * sin(i * TAU / 10), -103 - (8.4 if i % 2 == 0 else 3.6) * cos(i * TAU / 10)) for i in range(10)]
    P.at(x, l - 3)
    P.put(poly(star), "gold", 0.8, 1.1, lit=0.35, fall=4)
    P.at(0, 0)
    pts = []
    for row, (y0, w_, n) in enumerate(((-9, 34, 9), (-26, 27, 7), (-46, 20, 6), (-64, 13, 4), (-80, 7, 3))):
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            pts.append((x + u * w_ + 1.5 * (hsh(i, row) - 0.5), l - 3 + (y0 + 5 * (1 - u * u)) / A_, (i + row) % 4, (i * 2 + row) % 3))
    parcel(P, 24, 482, 22, 20, "red", "cream", -4)
    parcel(P, 56, 488, 26, 12, "green", "red", 0, 0.66)
    parcel(P, 74, 480, 15, 15, "teal", "gold", 5)
    return pts


def fireplace(P):
    """In the right-hand wall: river stones, an oak mantel, stockings."""
    P.at(0, 0)

    def st(X, Y):
        v, e, s = facets(X, Y, 12, 6, 1.35, 0.9)
        return 0.42 + 0.34 * (v - 0.5) - 0.20 * s - 0.5 * (e < 0.10) + 0.20 * near_fire(X, Y)
    P.put(box(243, 470 * A_, 326, 562 * A_), "brick", st, 1.5, lit=0.25, fall=4, dith=0.5)
    arch = [(257, 553), (257, 510), (262, 497), (274, 489), (287, 487), (300, 489), (311, 497), (314, 510), (314, 553)]
    op = lines(*arch)
    P.put(op, "coal", 0.0, 1.6)
    P.put(op, "brick", lambda X, Y: 0.34 * np.clip(1 - np.hypot(X - FIRE[0], Y - 545 * A_) / 60, 0, 1) - 0.25 * (facets(X, Y, 8, 3, 1.6, 0.7)[1] < 0.14), dith=0.6)
    Q = dense([(257, 520)] + arch[1:-1] + [(314, 520)], 2)
    d, s, sd, ux, uy, L = along(P.X, P.Y, Q)
    up = (sd < 0) & (P.Y / A_ < 520)
    P.pix((d < 9.2) & up, "ink", 0)
    P.pix((d < 8) & up, "brick", 0.70 - 0.6 * ((s % 8.4) < 1.2) + 0.12 * near_fire(P.X, P.Y) - 0.03 * d, 0.4)
    P.put(box(238, 553 * A_, 326, 564 * A_, 2), "brick", lambda X, Y: 0.72 - 0.4 * (Y / A_ > 558) + 0.14 * (S.noise(X, Y, 6, 3) - 0.5), 1.4, lit=0.3, fall=3, dith=0.4)
    P.put(box(238, 462 * A_, 326, 471 * A_, 2), "wood", lambda X, Y: 0.52 + 0.24 * (S.fnoise(X * 0.4, Y * 3.0, 6, 4) - 0.5), 1.5, lit=0.45, fall=4, dith=0.4)
    P.put(box(244, 471 * A_, 326, 474.5 * A_), "ink", 0)
    for k, (x, rp) in enumerate(((254, "red"), (272, "green"), (290, "red"), (306, "teal"))):                # stockings
        P.at(x, 474, 0.86, 4 * (k % 2) - 2)
        P.put(blob((-5, 0), (5, 0), (5, 14), (10, 19), (8, 24), (0, 24), (-5, 18)), rp, 0.55, 1.2, lit=0.4, fall=4, name="so")
        P.put(box(-6, -2, 6, 4, 1), "cream", 0.9, 1.0)
        P.put(box(-8, 9, 12, 11.4), "cream", 0.8, clip="so")
    for x in (296, 311):                                                       # candles
        P.at(x, 462)
        P.put(box(-2.4, -10, 2.4, 0), "cream", 0.9, 1.1, lit=0.3)
        P.put(box(-4, -1.6, 4, 0.4), "gold", 0.5, 0.9)
    P.at(0, 0)
    return op


FLOGS = [((262, 551), (300, 544), 4.6), ((308, 551), (272, 543), 4.6), ((268, 552), (304, 552), 4.4)]


def firelogs(P):
    s = None
    for a, b, r in FLOGS:
        q = taper(*tr([a, b]), r, r * 0.9)
        P.put(q, "brick", lambda X, Y: 0.34 + 0.5 * (S.noise(X, Y, 3.2, 5) > 0.62), 1.1, lit=0.5, fall=3)
        P.put(ell(a[0], a[1] * A_, r * 0.75), "brick", 0.8, 0.6)
        s = q if s is None else s | q
    return s


RUGC = (160, 578)


def rug(P):
    """A braided rag rug, oval."""
    X, y = P.X, P.Y / A_
    u, v = (X - RUGC[0]) / 118.0, (y - RUGC[1]) / 72.0
    r = np.hypot(u, v)
    th = np.arctan2(v, u)
    m = (r < 1) & (y >= T.LOW0)
    P.pix((np.hypot((X - RUGC[0] - 1) / 121.0, (y - RUGC[1] - 3) / 75.0) < 1) & (y >= T.LOW0), "ink", 0)
    q = r * 15.0
    k = np.floor(q)
    f = q - k
    arc = th * (k + 0.5) * 6.2
    tw = np.abs(((arc / TAU * 3.0 + f * 0.9 + 0.5 * k) % 1) - 0.5) * 2         # the plait
    tone = 0.30 + 0.42 * tw * np.sin(np.clip(f, 0, 1) * math.pi) + 0.22 * near_fire(X, P.Y) - 0.30 * (f < 0.13)
    cols = ["rug", "rug", "rug", "navy", "tan", "rug", "rug", "navy", "rug", "rug", "tan", "navy", "rug", "tan", "rug"]
    for i, rp in enumerate(cols):
        P.pix(m & (k == i), rp, np.clip(tone + (0.12 if rp == "rug" else -0.05 if rp == "tan" else 0.0), 0, 1), 0.5)
    P.rugm = m


PANE = (15, 500, 57, 547)


def window(P):
    """In the left-hand wall: the night, and it is snowing."""
    P.at(0, 0)
    P.put(box(10, 496 * A_, 62, 553 * A_, 2), "logs", 0.62, 1.5, lit=0.35, fall=4, dith=0.3)
    P.put(box(PANE[0], PANE[1] * A_, PANE[2], PANE[3] * A_), "night", 1.0, 1.0)
    P.put(lines((13, 547.6), (13, 535), (24, 532), (36, 537), (48, 533), (59, 538), (59, 547.6)), "snow", lambda X, Y: 0.62 - 0.3 * np.clip((Y / A_ - 535) / 12, 0, 1), 0, dith=0.5)
    fir(P, 45, 540, 34, 26, 3, 3, 0.9, v=0.5, out=0.6)
    fir(P, 27, 535, 20, 15, 3, 5, 0.9, v=0.5, out=0.4)


def panebars(P):
    P.at(0, 0)
    P.put(box(35, 500 * A_, 37.4, 547 * A_) | box(15, 522 * A_, 57, 524 * A_), "logs", 0.7, 0.6)
    P.put(box(8, 547 * A_, 65, 553 * A_, 1.5), "wood", 0.55, 1.4, lit=0.45, fall=3)
    for s, x in ((1, 8), (-1, 64)):                                             # curtains, tied back
        P.put(lines((x, 494), (x + 13 * s, 494), (x + 11 * s, 508), (x + 4 * s, 522), (x + 5 * s, 534), (x + 8 * s, 551), (x - 2 * s, 551), (x - 3 * s, 522)),
              "coat", lambda X, Y: 0.44 + 0.24 * np.sin(X * 1.15 + Y * 0.05), 1.3, lit=0.2, fall=4)
        P.put(cap(tr([(x - 2 * s, 521), (x + 6 * s, 524)]), 1.5), "gold", 0.6, 0.8)
    P.put(cap(tr([(6, 494), (66, 494)]), 1.6), "gold", 0.4, 1.0, lit=0.4)


def fender(P):
    """What brings the ball to her paws: on the right a brass rail, on the left somebody's knitted draught excluder."""
    P.at(0, 0)
    pts = tr([(246, 500), (246, 514), (240, 524), (226, 533)])
    P.put(strand([(a + 2, b + 5) for a, b in pts], 3.6, 3.6), "ink", 0)
    P.put(strand(pts, 3.4, 3.4), "gold", 0.45, 1.3, lit=0.62, fall=3.4)
    P.put(ell(246, 499 * A_, 5.0), "gold", 0.6, 1.3, lit=0.5, fall=4)
    line = [(74, 498), (73, 512), (79, 523), (95, 532)]
    P.put(strand([(a + 2, b + 5) for a, b in tr(line)], 6, 5.4), "ink", 0)
    d, s, sd, ux, uy, L = along(P.X, P.Y, dense(line, 2))
    r = 6.6
    P.pix(d < r + 1.3, "ink", 0)
    band = np.floor((s + 2 * np.cos(d * 0.5)) / 6.5) % 3
    tone = 0.62 - 0.45 * (d / r) * np.where(sd > 0, 1, -0.4) + 0.12 * np.cos(s * 2.1) * np.cos(d * 1.9)
    for i, rp in enumerate(("coat", "wool", "cream")):
        P.pix((d < r) & (band == i), rp, np.clip(tone, 0, 1), 0.3)
    P.at(74, 494)                                                               # it is a snake, and it has a face
    P.put(ell(0, 0, 9.0, 8.4), "wool", 0.6, 1.3, lit=0.4, fall=6)
    for a in (-1, 1):
        P.put(ell(3.8 * a, -3.4, 2.7), "cream", 1.0, 0.8)
        P.put(ell(3.8 * a + 0.8, -3.0, 1.2), "ink", 0)
    P.put(strand([(-4, 3.6), (0, 5.2), (4, 3.2)], 0.6, 0.6), "ink", 0)
    P.at(0, 0)


def clutter(P):
    """Round the edges: his boots drying, logs in a basket, wool."""
    P.at(290, 614)
    P.put(blob((-20, -10), (20, -10), (17, 16), (-17, 16)), "tan", lambda X, Y: 0.15 + 0.75 * ((np.floor(X / 4) + np.floor(Y / 3)) % 2), 1.4, lit=0.3, fall=5)
    for k, (x, y, r) in enumerate(((-11, -14, 6), (1, -17, 7), (12, -13, 6), (-5, -23, 5.6), (7, -25, 5.4))):
        P.put(ell(x, y, r), "logs", 0.45, 1.2, lit=0.3, fall=3)
        P.put(ell(x, y, r - 1.7), "wood", lambda X, Y, x=x, y=y: 0.75 + 0.12 * np.cos(np.hypot(X - x, Y - y) * 2.6))
    P.put(blob((-21, -11), (0, -9), (21, -11), (20, -6), (0, -4), (-20, -6)), "tan", 0.7, 1.2, lit=0.3)
    for k, x in enumerate((254, 270)):
        P.at(x, 578 + 2 * k)
        P.put(blob((-6, -22), (6, -22), (5.4, -6), (5, 4), (-12, 5), (-13, -1), (-6, -6)), "coal2", 0.34, 1.3, lit=0.5, fall=4, name="bt")
        P.put(box(-8, -25, 8, -19, 2), "cream", 0.9, 1.1, lit=0.3, fall=2)
        P.put(box(-14, 3, 7, 6), "ink", 0, clip="bt")
        P.put(strand([(-10, 0), (-8, -2)], 0.8, 0.8), "wall", 1.0)
    P.at(290, 624)
    P.put(box(-13, -4.6, 13, 4.6, 1), "cream", 0.9, 1.0)
    P.text(290, 624 - 2, "OS8088", "ink", 0, centre=True)
    P.at(30, 612)                                                               # wool, and what it was going to be
    P.put(strand([(12, 8), (26, 14), (38, 6), (50, 13)], 0.9, 0.9), "teal", 0.9, 0.7)
    P.put(cap([(-4, 10), (22, -20)], 1.1) | ell(22, -20, 2.2), "tan", 0.8, 0.9, lit=0.3)
    P.put(cap([(6, 12), (-18, -18)], 1.1) | ell(-18, -18, 2.2), "tan", 0.8, 0.9, lit=0.3)
    P.put(ell(0, 0, 14, 13), "teal", 0.4, 1.3, lit=0.5, fall=9, dith=0.4, name="wl")
    for k in range(5):
        P.put(strand([(-13, -8 + 5 * k), (0, -9 + 5 * k), (13, -6 + 5 * k)], 0.5, 0.5), "teal", 1.0, clip="wl")
        P.put(strand([(-10 + 5 * k, -13), (-6 + 5 * k, 0), (-11 + 5 * k, 13)], 0.45, 0.45), "teal", 0.0, clip="wl")
    P.at(0, 0)


# ================================================================================================= Hob ==
PL, PR, FL, REST, UP = (106, 534), (214, 534), 44, 24, -28
HEAD = (160, 588)


def fuzz(sh, amp=1.1, cell=2.3, seed=1):
    """Fur: an edge that is not quite an edge."""
    return Sh((sh.box[0] - amp, sh.box[1] - amp, sh.box[2] + amp, sh.box[3] + amp), lambda X, Y: sh.f(X, Y) + amp * 2 * (S.noise(X + 50, Y + 70, cell, seed) - 0.5))


def coat_(v, k=0.22, sx=1.0, sy=1.0, seed=3):
    """Its texture."""
    return lambda X, Y: v + k * (S.noise(X * sx + 40, Y * sy + 90, 2.6, seed) - 0.5)


def firelight(A, x0=168, x1=214, only=None):
    """Whatever is grey and turned to the fire is given the run that flickers: two strengths of it."""
    a, b = RUNR["fur1"], RUNR["fur2"]
    w0 = E.RAMP0["wall"]
    m = (A.ix >= w0) & (A.ix < w0 + 5) & (A.Y / A_ >= T.LOW0)
    if only is not None:
        m &= only
    f = np.clip((A.X - x0) / (x1 - x0), 0, 1) * 2 + (S.bayer(A.ix.shape, (slice(A.y0, None), slice(A.x0, None))) - 0.5) * 0.8
    for r, lo, hi in ((a, 0.55, 1.45), (b, 1.45, 9)):
        q = m & (f >= lo) & (f < hi)
        A.ix[q] = r[A.ix[q] - w0]


def stripes(A, pts, clip, r=1.6, v=0.0):
    for p in pts:
        A.put(strand(p, r, r * 0.45), "wall", v, clip=clip, dith=0.3)


def hob_body(P):
    """Hob on her back: a great deal of stomach, two hind feet in the air, and the upper halves of her forelegs."""
    # her tail, out over the rug
    P.at(0, 0)
    P.put(blob(*tr([(74, 646), (78, 618), (92, 604), (118, 598), (202, 598), (230, 604), (246, 618), (250, 646)])), "ink", 0, 0, mask=lambda X, Y: (np.floor(X) + np.floor(Y / A_)) % 2 < 1)
    P.at(160, 640)
    P.put(fuzz(blob((-74, 10), (-68, -22), (-48, -40), (-20, -48), (20, -48), (48, -40), (68, -22), (74, 10))), "wall", coat_(0.50), 1.4, lit=0.34, fall=16, dith=0.7, name="bd")
    for s in (-1, 1):
        stripes(P, [[(70 * s, -24 + 12 * k), (58 * s, -20 + 12 * k), (46 * s, -17 + 12 * k)] for k in range(3)], "bd", 2.6)
    P.put(fuzz(blob((-40, 12), (-36, -20), (-22, -40), (0, -46), (22, -40), (36, -20), (40, 12)), 2.0), "white", lambda X, Y: 0.86 - 0.010 * X + 0.30 * (S.noise(X * 1.8 + 9, Y * 0.7, 3.4, 3) - 0.5), clip="bd", dith=0.7)
    # forelegs, shoulder to elbow; the paws go on from here
    for piv, s in ((PL, -1), (PR, 1)):
        pts = [(160 + 34 * s, 622), (160 + 50 * s, 606), (160 + 60 * s, 574), (piv[0], piv[1])]
        P.at(0, 0)
        sh = strand(tr(pts), 13.5, 8.6, 5)
        P.put(fuzz(sh, 0.8), "ink", 0, 1.4, mask=lambda X, Y, s=s: (Y / A_ < 607) | ((X - 160) * s > 50))
        P.put(fuzz(sh, 0.8), "wall", coat_(0.52), 0, lit=0.42, fall=9, dith=0.6, name="arm")
        for l, a in ((604, 0), (588, 1), (573, 2), (558, 3)):
            cx = 160 + s * (51 + 2.6 * a)
            P.put(strand(tr([(cx - 13, l - 1), (cx, l + 3), (cx + 13, l - 1)]), 1.7, 1.2), "wall", 0.0, clip="arm", dith=0.3)
        P.names["arms" + str(s)] = P.names["arm"]


def hind_foot(A):
    """A sole, with everything a cat has on it."""
    A.put(fuzz(blob((-10, 16), (-12, 2), (-9, -10), (0, -14), (9, -10), (12, 2), (10, 16)), 0.6), "wall", 0.62, 1.3, lit=0.4, fall=6)
    A.put(blob((-8, 10), (-9.4, 0), (-6, -9), (0, -11), (6, -9), (9.4, 0), (8, 10), (0, 13)), "white", 0.85, 0, dith=0.4)
    for x, y in ((-6.6, -8), (-2.4, -11.4), (2.4, -11.4), (6.6, -8)):
        A.put(ell(x, y, 3.0, 3.6), "white", 0.92, 0.9, lit=0.3, fall=2)
        A.put(ell(x, y - 0.4, 1.7, 2.1), "pink", 0.8)
    A.put(blob((-5, 4), (-4.4, -2), (0, -4.6), (4.4, -2), (5, 4), (0, 3)), "pink", lambda X, Y: 0.8 - 0.6 * (Y > 1.6), 0.7, line="wall")


def paw(A, up=1, tone=0.0):
    """A foreleg from the elbow to the claws, along +x: the main flippers. We see the pads: she is on her back."""
    y = lambda v: v * up                                                       # noqa: E731
    A.put(taper((-0.5, 0), (32, 0), 8.6, 7.4), "ink", 0, 1.3, mask=lambda X, Y: X > 5)
    A.put(taper((-0.5, 0), (32, 0), 8.6, 7.4), "wall", coat_(0.52, 0.18), 0, lit=0.42, fall=7, dith=0.5, name="fa")
    for x in (3.5, 11.5, 19.5):
        A.put(strand([(x + 2.4, y(-9)), (x, y(0)), (x + 2.0, y(9))], 1.5, 1.2), "wall", 0.0, clip="fa")
    m = blob((22.5, -5), (25, -8.6), (33, -10.4), (41, -9.6), (45.5, -5), (46.5, 0), (45.5, 5), (41, 9.6), (33, 10.4), (25, 8.6), (22.5, 5), (24.5, 0))
    toes = None
    for v in (-7.2, -2.5, 2.5, 7.2):
        q = ell(44.0 - 0.10 * abs(v) ** 1.5, v, 4.2, 3.3)
        toes = q if toes is None else toes | q
    A.put(m | toes, "white", 0.86, 1.3, lit=0.34, fall=5, name="mt", dith=0.4)
    for v in (-4.9, 0, 4.9):
        A.put(cap([(43, v), (48.4, v * 1.06)], 0.55), "wall", 0.25, clip="mt")
    for v in (-7.2, -2.5, 2.5, 7.2):
        A.put(ell(43.2 - 0.10 * abs(v) ** 1.5, v, 2.0, 1.55), "pink", 0.9)
    A.put(blob((29.5, 0), (31, -4.6), (35.5, -6), (38.6, -2.8), (38.0, 0), (38.6, 2.8), (35.5, 6), (31, 4.6)), "pink", 0.8, 0.6, line="wall", lit=0.3, fall=2.5)


def hob(A, mood="up"):
    """Her head, chin and all. Moods: up (watching), cross, bliss, shock, plead."""
    o = A.o
    flat = mood in ("cross",)
    half_ = mood in ("shock",)
    fz = 1.0 if mood != "shock" else 2.2
    # ears
    for s in (-1, 1):
        if flat:
            e = [(-20, -20), (-34, -28), (-55, -23), (-47, -14), (-38, -6)]
            i = [(-27, -20), (-36, -24.5), (-50, -21.5), (-43, -16), (-36, -11)]
        elif half_:
            e = [(-12, -25), (-25, -40), (-46, -42), (-45, -26), (-38, -8)]
            i = [(-20, -25), (-28, -35), (-41, -37), (-40, -26), (-34, -15)]
        else:
            e = [(-9, -26), (-19, -42), (-33, -50), (-39, -32), (-40, -8)]
            i = [(-17, -27), (-22, -37), (-31, -43), (-34, -30), (-33, -17)]
        P_ = lambda q: poly([(a * -s, b) for a, b in q])                       # noqa: E731
        A.put(fuzz(P_(curve(e, 4)), 0.6), "wall", 0.44, 1.4, lit=0.35, fall=6, dith=0.5)
        A.put(P_(curve(i, 4)), "pink", lambda X, Y: 0.55 + 0.35 * (S.noise(X * 2, Y * 0.6, 3, 4) - 0.5), dith=0.8)
        if not flat:
            A.put(strand([(16 * s, -25), (-24 * -s, -29), (-28 * -s, -36)], 1.6, 0.6) | strand([(-20 * -s, -22), (-28 * -s, -25), (-32 * -s, -31)], 1.6, 0.6), "white", 0.8)
    # skull and cheeks
    puff = 3 if mood in ("cross", "shock") else 0
    sk = blob((0, -31), (17, -30), (31, -21), (39, -7), (45 + puff, 9), (42 + puff, 18), (31, 26), (15, 31), (0, 32),
              (-15, 31), (-31, 26), (-42 - puff, 18), (-45 - puff, 9), (-39, -7), (-31, -21), (-17, -30))
    A.put(fuzz(sk, fz), "wall", coat_(0.54, 0.24), 1.5, lit=0.30, fall=18, dith=0.7, name="hd")
    # the M, and the bars on her cheeks
    st = [[(-15, -30), (-13, -22), (-15, -15)], [(-5, -32), (-6, -24), (-3, -16)], [(5, -32), (6, -24), (3, -16)], [(15, -30), (13, -22), (15, -15)]]
    for s in (-1, 1):
        st += [[(47 * s, 4), (37 * s, 1), (28 * s, 0)], [(49 * s, 13), (39 * s, 11), (30 * s, 9)], [(45 * s, 22), (37 * s, 19), (29 * s, 17)], [(36 * s, -16), (31 * s, -13), (28 * s, -8)]]
    stripes(A, st, "hd", 2.0)
    # white: muzzle, chin, a flame up between the eyes
    A.put(fuzz(blob((0, -10), (4, 0), (12, 4), (19, 11), (16, 19), (9, 24), (6, 30), (0, 31.5), (-6, 30), (-9, 24), (-16, 19), (-19, 11), (-12, 4), (-4, 0)), 0.8), "white",
          lambda X, Y: 0.92 - 0.006 * X - 0.012 * np.clip(Y - 12, 0, 30) + 0.12 * (S.noise(X * 2, Y, 3, 8) - 0.5), clip="hd", dith=0.6)
    eyes(A, mood)
    # nose and mouth
    A.put(blob((-4.6, 3.6), (0, 2.8), (4.6, 3.6), (2.6, 7.4), (0, 8.8), (-2.6, 7.4)), "pink", lambda X, Y: 0.9 - 0.6 * (Y > 6.4), 1.1, line="ink")
    A.dot(-1.6, 4.4, "cream", 2)
    if mood == "cross":
        A.put(strand([(0, 9), (0, 12), (-6, 14), (-13, 20)], 0.9, 0.7) | strand([(0, 12), (6, 14), (13, 20)], 0.9, 0.7), "ink", 0)
        for s in (-1, 1):
            A.put(poly([(5.4 * s, 14.2), (9.4 * s, 16.4), (7.0 * s, 20.6)]), "snow", 1.0, 0.7)
    elif mood == "bliss":
        A.put(strand([(0, 9), (0, 12), (-5, 16.4), (-11, 15), (-15, 10)], 0.9, 0.7) | strand([(0, 12), (5, 16.4), (11, 15), (15, 10)], 0.9, 0.7), "ink", 0)
        A.put(blob((-3.6, 14.4), (3.6, 14.4), (3.4, 20), (0, 22), (-3.4, 20)), "pink", 0.9, 0.8)
    elif mood == "shock":
        A.put(cap([(0, 8), (0, 11)], 0.7), "ink", 0)
        A.put(ell(0, 17, 5.2, 6.2), "ink", 0, 0.6) and A.put(ell(0, 19.6, 3.4, 2.8), "red", 0.66)
        for s in (-1, 1):
            A.put(poly([(1.6 * s, 11.6), (4.4 * s, 12.8), (2.8 * s, 16)]), "snow", 1.0)
    else:
        A.put(strand([(0, 9), (0, 12), (-4, 15), (-9, 14.4), (-12, 11.4)], 0.9, 0.6) | strand([(0, 12), (4, 15), (9, 14.4), (12, 11.4)], 0.9, 0.6), "ink", 0)
    for s in (-1, 1):                                                          # whiskers, and where they come from
        for q in ((9, 8.6), (12.6, 10.6), (9.6, 11.8)):
            A.dot(q[0] * s, q[1], "wall", 1)
        dy = dict(cross=7, bliss=-3, shock=-8).get(mood, 0)
        for y0, y1, y2 in ((8, 4, 0 + dy), (10.6, 9, 8 + dy), (13, 15, 18 + dy)):
            A.put(strand([(14 * s, y0), (34 * s, y1), (58 * s, y2)], 0.62, 0.45), "snow", 1.0)
    A.o = o


def eyes(A, mood):
    EX, EY, RX, RY = 17.5, -5.0, 11.4, 10.6
    for s in (-1, 1):
        if mood == "bliss":                                                    # shut, and very pleased
            A.put(strand([((EX - 10) * s, EY + 3), ((EX - 5) * s, EY - 3.4), (EX * s, EY - 5), ((EX + 6) * s, EY - 3), ((EX + 11) * s, EY + 3.4)], 1.5, 1.1), "ink", 0)
            A.put(strand([((EX + 9.4) * s, EY + 1.6), ((EX + 13) * s, EY - 0.6)], 0.8, 0.5), "ink", 0)
            continue
        e = ell(EX * s, EY, RX, RY if mood != "cross" else RY * 0.92, rot=-12 * s)
        A.put(e, "ink", 0, 1.7)
        gx, gy = dict(up=(-1.6 * s, -4.2), cross=(-3.4 * s, -2.4), shock=(-1.0 * s, -2.0), plead=(0, -4)).get(mood, (0, 0))
        A.put(e, "eye", lambda X, Y: 0.95 - 0.9 * (Y < EY - 5.6) - 0.6 * (np.hypot(X - EX * s - gx, Y - EY - gy) < (6.4 if mood != "shock" else 10)), dith=0.8, name="ey")
        pw, ph = dict(up=(4.4, 7.0), cross=(1.7, 7.4), shock=(8.2, 8.0), plead=(6.6, 7.6)).get(mood, (4, 7))
        A.put(ell(EX * s + gx, EY + gy, pw, ph), "ink", 0, clip="ey")
        A.put(ell(EX * s + gx - 3.0, EY + gy - 3.2, 2.2, 2.0), "snow", 1.0, clip="ey")
        A.put(ell(EX * s + gx + 3.4, EY + gy + 3.4, 1.0, 1.0), "snow", 0.8, clip="ey")
        lid = dict(up=0.16, cross=0.40, shock=-0.1, plead=0.1).get(mood, 0.2)
        sl_ = dict(up=0.05, cross=0.46, plead=-0.25).get(mood, 0.0)
        ly = lambda X: EY - RY + 2 * RY * lid - sl_ * (X - EX * s) * s         # noqa: E731
        big = ell(EX * s, EY, RX + 1.5, RY + 1.5, rot=-12 * s)
        A.put(big, "ink", 0, mask=lambda X, Y: Y < ly(X) + 1.7)
        A.put(big, "wall", lambda X, Y: 0.60 - 0.3 * (Y > ly(X) - 3), mask=lambda X, Y: Y < ly(X), dith=0.4)
        if mood == "cross":
            A.put(ell(EX * s, EY + RY + 0.6, RX, 4.4), "wall", 0.45, clip="ey") and A.put(strand([((EX - 9) * s, EY + 7.4), (EX * s, EY + 5.6), ((EX + 9) * s, EY + 7.4)], 0.7, 0.7), "ink", 0)


def tail(A, k=0):
    """Out across the rug, and never quite still."""
    a = (0, 5, -4)[k]
    pts = [(236, 630), (256, 622), (272, 606 + a * 0.4), (270 + a, 588 + a), (256 + 1.6 * a, 580)]
    sh = strand(tr(pts), 7.4, 5.6, 6)
    A.at(0, 0)
    A.put(fuzz(sh, 1.0), "wall", coat_(0.52), 1.3, lit=0.42, fall=6, dith=0.6, name="tl")
    P_ = dense(pts, 9)
    for q, r in zip(P_[1:], P_[2:]):
        n = (r - q) / np.hypot(*(r - q))
        A.put(cap([(q[0] - n[1] * 8, q[1] + n[0] * 8), (q[0] + n[1] * 8, q[1] - n[0] * 8)], 1.7), "wall", 0.0, clip="tl")
    A.put(ell(pts[-1][0], pts[-1][1] * A_, 7), "wall", 0.05, clip="tl")


# =============================================================================================== Santa ==
SANTA = (258, 417)


def chair(P):
    P.at(*SANTA)
    P.put(blob((-44, 44), (44, 44), (52, 52), (-54, 54)), "ink", 0, 0, mask=lambda X, Y: (np.floor(X) + np.floor(Y)) % 2 < 1)
    for s in (-1, 1):
        P.put(box(33 * s - 3, 36, 33 * s + 3, 47), "wood", 0.5, 1.2, lit=0.4)
    P.put(blob((-34, 40), (-36, -10), (-37, -38), (-28, -50), (0, -54), (28, -50), (37, -38), (36, -10), (34, 40)), "green", 0.52, 1.5, lit=0.36, fall=9, dith=0.5, name="ch")
    for x in (-18, 0, 18):
        for y in (-40, -28):
            P.put(ell(x + (9 if y == -28 else 0), y, 1.3), "green", 0.0, clip="ch")
    P.put(box(-30, 22, 30, 42, 3), "green", 0.45, 1.2, lit=0.3, fall=5)
    for s in (-1, 1):
        P.put(blob((26 * s, -4), (32 * s, -12), (43 * s, -12), (47 * s, -3), (44 * s, 4), (43 * s, 41), (28 * s, 41)), "green", 0.55, 1.4, lit=0.4, fall=6, dith=0.5)
        P.put(ell(36.6 * s, -3.4, 7.4, 6.8), "green", 0.72, 1.0, lit=0.3, fall=4)
        P.put(ell(36.6 * s, -3.4, 2.2), "gold", 0.7, 0.8)
    P.at(0, 0)


def tub(A, part=None):
    """Hot water, for the feet. part 0: what is behind them; 1: what is in front."""
    if part != 1:
        A.put(ell(-2, 34, 25, 7.0), "wood", 0.35, 1.4)
        A.put(ell(-2, 34, 22, 5.2), "teal", lambda X, Y: 0.5 + 0.5 * (np.sin(X * 0.7 + Y) > 0.6))
    if part != 0:
        A.put(blob((-27, 35), (-14, 39.6), (-2, 40.6), (10, 39.6), (23, 35), (20.6, 53), (10, 56), (-2, 57), (-14, 56), (-24.6, 53)), "wood", lambda X, Y: 0.62 + 0.12 * np.cos(X * 1.05) - 0.012 * X, 1.4, lit=0.25, fall=6, name="tub", dith=0.4)
        for y in (42.5, 51):
            A.put(strand([(-28, y - 3.4), (-2, y + 1.4), (24, y - 3.4)], 1.4, 1.4), "steel", 0.7, clip="tub")


def santa(A, pose="bliss"):
    """Work done. He is as wide as the chair, his boots are drying and his feet are in the tub."""
    st = pose == "startled"
    # the body
    A.put(blob((-23, 14), (-26, 0), (-21, -14), (-10, -21), (10, -21), (21, -14), (26, 0), (23, 14), (10, 20), (-10, 20)), "red", 0.52, 1.5, lit=0.42, fall=13, dith=0.6, name="bd")
    A.put(blob((-4, -20), (4, -20), (6, 0), (5, 20), (-5, 20), (-6, 0)), "cream", 0.95, clip="bd", dith=0.3)
    A.put(strand([(-26, 9), (0, 13.4), (26, 9)], 2.8, 2.8), "coal2", 0.35, clip="bd", lit=0.2)
    A.put(box(-5, 9.4, 5, 16.4, 1) - box(-2.4, 11.6, 2.4, 14.2), "gold", 0.8, 0.8)
    tub(A, 0)
    lift = -9 if st else 0
    for s in (-1, 1):
        x = 10.5 * s - 1
        A.put(strand([(8 * s, 12), (13 * s, 18 + lift), (12.4 * s, 24 + lift)], 9.6, 8.4), "red", 0.52, 1.3, lit=0.42, fall=7, dith=0.4)
        A.put(taper((x + 1.6 * s, 24 + lift), (x, 35 + lift), 5.0, 4.2), "skin", 0.62, 1.2, lit=0.4, fall=4)
        A.put(cap([(x + 1.6 * s - 7, 23 + lift), (x + 1.6 * s + 7, 24 + lift)], 2.4), "red", 0.75, 1.1, lit=0.3, fall=2)
        if st:
            A.put(blob((x - 4, 24), (x + 4, 24), (x + 6, 31), (x + 4, 35), (x - 6, 35), (x - 7, 31)), "skin", 0.72, 1.2, lit=0.3, fall=4)
            for k in range(4):
                A.put(ell(x - 5 + 3 * k, 35.4, 1.7), "skin", 0.8, 0.6)
    tub(A, 1)
    # arms
    if st:
        for s in (-1, 1):
            A.put(strand([(19 * s, -12), (31 * s, -18), (34 * s, -32)], 7.0, 5.6), "red", 0.56, 1.3, lit=0.42, fall=6)
            A.put(cap([(29.4 * s, -33), (38.4 * s, -32)], 2.9), "cream", 0.9, 1.1, lit=0.3, fall=2)
            A.put(blob((30 * s, -37), (29 * s, -44), (34 * s, -47), (40 * s, -43), (39 * s, -36)), "skin", 0.75, 1.2, lit=0.3, fall=3)
    else:
        A.put(strand([(20, -10), (30, -2), (34, -8)], 7.0, 5.4), "red", 0.42, 1.3, lit=0.4, fall=6)
        A.put(ell(37, -10, 5, 4.4), "skin", 0.7, 1.1, lit=0.3, fall=3)
        A.put(cap([(31.4, -11.6), (33.4, -3)], 2.6), "cream", 0.85, 1.0, lit=0.3)
    # head
    A.sub(0, -28 + (-2 if st else 0), 0 if st else 5)
    A.put(blob((-13, -4), (-15, 8), (-13, 20), (-6, 28), (0, 31), (6, 28), (13, 20), (15, 8), (13, -4), (0, -6)), "beard", lambda X, Y: 0.80 - 0.008 * X + 0.34 * (S.noise(X * 1.3 + 0.25 * Y, Y * 0.5, 3.0, 3) - 0.5), 1.3, lit=0.3, fall=7, dith=0.6)
    A.put(ell(0, -2, 11.4, 11.0), "blush", 0.70, 0, lit=0.25, fall=7, name="fc")
    for s in (-1, 1):
        A.put(ell(7.0 * s, 2.0, 3.8, 3.0), "red", 1.0, clip="fc")
        A.put(ell(7.0 * s, 1.8, 3.0, 2.2), "skin", 0.5, clip="fc")
        if st:
            A.put(ell(4.6 * s, -3.8, 3.4, 4.0), "snow", 1.0, 0.8)
            A.put(ell(4.0 * s - 0.6, -3.0, 1.3), "ink", 0)
        else:
            A.put(strand([(2.0 * s, -3.2), (4.8 * s, -5.2), (7.8 * s, -2.8)], 0.9, 0.7), "ink", 0)
        A.put(strand([(1.8 * s, -8.0 - 2 * st), (5.4 * s, -9.6 - 2 * st), (9.4 * s, -7.0 - 2 * st)], 1.7, 1.2), "beard", 1.0, 0.5, line="cream")
    if st:
        A.put(ell(0, 9.4, 3.6, 4.4), "red", 0.0, 0.8)
    for s in (-1, 1):
        A.put(blob((0, 4), (6 * s, 3.6), (13 * s, 7.4), (15 * s, 5.0), (12 * s, 11.6), (5 * s, 10)), "beard", 0.95, 0.9, line="cream", lit=0.3, fall=3)
    A.put(ell(0, 1.4, 3.7, 3.1), "red", 0.95, 0.9, lit=0.4, fall=3)
    # the hat, which has slipped
    hat = blob((-13, -8), (-12, -18), (-4, -25), (8, -24), (18, -17), (23, -6), (19, -4), (14, -10), (12, -8)) if not st else blob((-12, -13), (-9, -26), (0, -36), (12, -42), (16, -39), (12, -26), (12, -13))
    A.put(hat, "red", 0.55, 1.4, lit=0.42, fall=7, dith=0.4)
    A.put(ell(21, -3, 4.6) if not st else ell(16, -42, 4.6), "beard", 0.95, 1.1, lit=0.3, fall=4)
    A.put(strand([(-13, -8), (0, -11), (13, -8)], 3.6, 3.6) if not st else strand([(-13, -12), (0, -14.4), (13, -12)], 3.6, 3.6), "beard", 0.92, 1.2, lit=0.3, fall=3)
    A.at(*SANTA)
    if not st:                                                                 # the cocoa
        A.put(strand([(-20, -10), (-28, 0), (-16, 4)], 7.0, 5.4), "red", 0.6, 1.3, lit=0.42, fall=6)
        A.put(box(-17, -8, -5, 5, 2), "teal", 0.8, 1.2, lit=0.4, fall=4) and A.put(ell(-11, -8, 6, 2), "wood", 0.35, 0.8)
        A.put(ell(-11, -8.6, 3.4, 1.3), "cream", 1.0)
        A.put(cap([(-17.6, -1), (-15, 7)], 2.6), "cream", 0.9, 1.0, lit=0.3)
        A.put(ell(-11, 1.4, 6.0, 4.2), "skin", 0.75, 1.1, lit=0.3, fall=3)


def cocoa(A):
    """What was in the mug."""
    A.at(0, 0)
    A.put(blob((10, 26), (16, 18), (26, 14), (30, 20), (22, 24), (16, 32)), "wood", 0.45, 1.0, lit=0.4, fall=3)
    for x, y, r in ((34, 12, 2.4), (30, 27, 1.8), (6, 34, 2.0), (22, 8, 1.4)):
        A.put(ell(x, y, r), "wood", 0.5, 0.7)
    A.sub(8, 40, -110)
    A.put(box(-6, -6.5, 6, 6.5, 2), "teal", 0.8, 1.2, lit=0.4, fall=4) and A.put(ell(0, -6.5, 6, 2), "ink", 0, 0.8)


# =========================================================================================== the snowman ==
def snowman(A, parts=3, pose="keen", warm=False, arms=True):
    """Built from what you delivered. pose: keen (goalkeeper), sorry (dripping), cocoa (he has decided to stay)."""
    drip = pose == "sorry"
    balls = [(0, -20, 23, 21), (0, -52, 16.5, 15.6), (0 + (2 if drip else 0), -77, 12.6, 12)]
    snow_ = lambda x, y, a: (lambda X, Y: 0.70 - 0.42 * ((X - x) * 0.55 + (Y - y) * 0.85) / a + 0.10 * (S.noise(X, Y, 4.5, 3) - 0.5))           # noqa: E731
    if arms and parts > 1:
        for s in (-1, 1):
            up = dict(keen=-26, sorry=-8, cocoa=4, bare=-16, storm=-26 if s < 0 else -4)[pose]
            hx, hy = 41 * s, -54 + up * 0.7
            A.put(strand([(13 * s, -53), (26 * s, -56 + 0.2 * up), (hx, hy)], 1.8, 1.4), "logs", 0.6, 1.0, lit=0.4, fall=2)
            if pose == "bare":
                for a, b in ((8, -7), (9, 2), (3, -10)):
                    A.put(taper((hx, hy), (hx + a * s, hy + b), 1.2, 0.7), "logs", 0.6, 0.8)
            else:                                                              # goalkeeper's mittens
                A.put(blob((hx - 7, hy + 5), (hx - 9, hy - 6), (hx - 3, hy - 13), (hx + 5, hy - 13), (hx + 9, hy - 5), (hx + 6, hy + 5)), "red", 0.6, 1.4, lit=0.42, fall=6, dith=0.4)
                A.put(ell(hx - 8.4 * s, hy - 1, 3.6, 4.8, 20 * s), "red", 0.66, 1.2, lit=0.4, fall=4)
                A.put(cap([(hx - 6, hy + 5), (hx + 6, hy + 5)], 2.8), "cream", 0.9, 1.1, lit=0.3, fall=2)
    for k in range(parts):
        x, y, a, b = balls[k]
        A.put(ell(x, y, a, b), "pack", snow_(x, y, a), 1.4, dith=0.7, name="b%d" % k)
        if warm:                                                               # the fire is on his left hand side, our right
            A.put(ell(x, y, a, b) - ell(x - a * 0.20, y - 1, a * 0.93, b * 1.02), "cream", 1.0, clip="b%d" % k, dith=0)
            A.put(ell(x, y, a, b) - ell(x - a * 0.09, y - 0.5, a * 0.97, b), "carrot", 1.0, clip="b%d" % k)
    if parts > 1:
        for y in (-57, -48):
            A.put(ell(-1, y, 2.0), "coal2", 0.4, 0.5, lit=0.5, fall=2)
    if parts > 2:
        x, y = balls[2][:2]
        for q in ([(-15, -66), (-4, -62), (8, -62), (15, -66)],):              # scarf
            A.put(strand(q, 4.0, 4.0), "teal", 0.5, 1.3, lit=0.5, fall=3, name="sc")
            blow = pose == "storm"                                             # its loose end
            A.put(strand([(8, -62), (12, -52), (10, -40)] if not blow else [(10, -63), (24, -68), (38, -61), (52, -66)], 3.8, 4.2), "teal", 0.5, 1.2, lit=0.5, fall=3, name="s2")
            for i in range(3):
                A.put(cap([(4, -55 + 5 * i), (18, -56 + 5 * i)] if not blow else [(22 + 11 * i, -74), (24 + 11 * i, -54)], 1.0), "gold", 0.66, clip="s2")
                A.put(cap([(-10 + 8 * i, -70), (-9 + 8 * i, -56)], 1.0), "gold", 0.66, clip="sc")
        for s in (-1, 1):
            if pose == "cocoa":
                A.put(strand([(x + 2.4 * s, y - 2), (x + 5 * s, y - 4), (x + 7.6 * s, y - 2)], 0.9, 0.7), "ink", 0)
            else:
                A.put(ell(x + 5.0 * s, y - 3, 2.6 if pose != "sorry" else 2.2, 3.2 if pose != "sorry" else 2.4), "ink", 0)
                A.dot(x + 5.0 * s - 0.8, y - 4.4, "snow", 5)
            br = dict(keen=2.6, sorry=-2.8, cocoa=-0.8, bare=0.6, storm=-3.2)[pose]
            A.put(taper((x + 2.0 * s, y - 8.6 + 0.4 * br), (x + 8.4 * s, y - 8.6 - 0.8 * br), 1.1, 0.8), "logs", 0.3)
        nose = [(x - 1, y - 1.4), (x - 19, y + 2.6 + (9 if drip else 0)), (x - 0.4, y + 4)]
        A.put(poly(nose), "carrot", lambda X, Y: 1.0 - 0.9 * (Y > y + 1.6 + (X - x) * (-0.1 if not drip else -0.5)), 1.1)
        n = 6
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            yy = y + 6.6 + (2.6 * (1 - u * u) if not drip else -2.0 * (1 - u * u) + 2)
            A.put(ell(x + 7.4 * u + 0.6, yy, 1.1), "ink", 0)
        o = A.sub(x + (1 if pose != "storm" else 10), y - (11 if pose != "storm" else 20), dict(sorry=9, storm=34).get(pose, -8))                        # an old top hat, with holly in it
        A.put(blob((-9.6, 0), (-8.6, -15), (-10, -20), (0, -21), (10, -20), (8.6, -15), (9.6, 0)), "coal2", 0.34, 1.4, lit=0.55, fall=5, dith=0.3, name="ht")
        A.put(box(-11, -6, 11, -1.4), "red", 0.66, clip="ht")
        A.put(ell(0, 0.4, 15.5, 3.2), "coal2", 0.36, 1.3, lit=0.5, fall=2.5)
        A.put(ell(6, -5, 3.6, 1.9, -30) | ell(10, -7, 3.6, 1.9, 20), "green", 0.8, 0.7) and A.put(ell(7.6, -4, 1.5), "red", 0.9, 0.5)
        A.o = o
    if pose == "cocoa":
        o = A.sub(-46, -58)
        A.put(box(-6, -7, 6, 7, 2), "teal", 0.8, 1.2, lit=0.4, fall=4) and A.put(ell(0, -7, 6, 2), "wood", 0.35, 0.8)
        A.o = o
        wisp(A.at(A.o[0] - 50, A.o[1] / A_ - 60))
    if drip:
        for x0, y0, r in ((-14, -5, 1.6), (12, -2, 1.7), (-3, 0, 1.6), (-10, -39, 1.5), (9, -38, 1.4), (-7, -65.5, 1.3), (19, -8, 1.4)):
            A.put(poly([(x0 - r, y0), (x0, y0 - 3.4 * r), (x0 + r, y0)]) | ell(x0, y0 + 0.6, r, r * 1.1), "snow", 0.62, 0.7, line="snow")


def manskit(A):
    """What he will need: a hat and a carrot, on the sledge."""
    A.put(blob((-13, 0), (-12, -12), (-13, -17), (-3, -18), (7, -17), (6, -12), (7, 0)), "coal2", 0.34, 1.3, lit=0.55, fall=5, dith=0.3, name="ht")
    A.put(box(-14, -6, 8, -1.6), "red", 0.66, clip="ht")
    A.put(ell(-3, 0.4, 14.5, 3.2), "coal2", 0.36, 1.2, lit=0.5, fall=2.5)
    A.put(poly([(12, -4), (33, 1), (13, 4)]), "carrot", lambda X, Y: 1.0 - (Y > 1), 1.1)
    A.put(strand([(12, 0), (7, -5)], 1.8, 0.8) | strand([(12, 0), (6, 1)], 1.6, 0.8), "green", 0.8, 0.7)


def doorburst(A, r=1.0):
    """What a boulder makes of a front door: a leaf each way, and snow."""
    for k in range(18):
        a = k / 18 * TAU
        q = 27 * r * (0.8 + 0.35 * hsh(k, 21))
        A.put(ell(q * cos(a), q * 0.8 * sin(a), 5 + 5 * hsh(k, 22)), "pack", 0.7, 0.9, line="snow", lit=0.42, fall=5, dith=0.4)
    for s, x, y, rot in ((-1, -40, -2, -34), (1, 40, 2, 30)):
        o = A.sub(x * r, y * r, rot * r)
        A.put(poly([(-10.5, -25), (10.5, -25), (10.5, 12), (6, 16), (3, 10), (-2, 20), (-5, 13), (-10.5, 24)]), "wood", lambda X, Y: 0.60 + 0.12 * (np.floor((X + 20) / 5) % 2) - 0.45 * ((X + 20) % 5 < 0.8) + 0.2 * (S.fnoise(X * 3, Y * 0.4, 5, 3) - 0.5), 1.4, lit=0.3, fall=3, name="lf")
        for yy in (-17, 4):
            A.put(box(-20, yy - 1.8, 20, yy + 1.8), "steel", 0.5, clip="lf", lit=0.3)
        A.put(ell(-7 * s, -6, 1.8), "gold", 0.8, 0.8)
        A.o = o
    splinters(A, 50 * r, 5, 9)
    for k in range(26):
        a, q = TAU * hsh(k, 23), r * (38 + 26 * hsh(k, 24))
        A.put(ell(q * cos(a), q * 0.8 * sin(a), 0.9 + 1.8 * hsh(k, 25)), "snow", 1.0, 0.6, line="snow")


def wind(A, seed=1):
    """Lines of it, as they are drawn."""
    for k in range(7):
        y, x, ln = 100 * hsh(k, seed) - 50, 60 * hsh(k, seed + 1) - 70, 40 + 60 * hsh(k, seed + 2)
        A.put(strand([(x, y), (x + ln * 0.35, y - 2.4), (x + ln * 0.7, y + 1.6), (x + ln, y)], 0.4, 1.0), "snow", 1.0 if k % 2 else 0.8)
        if k % 3 == 0:
            A.put(strand([(x + ln, y), (x + ln + 8, y - 5), (x + ln + 3, y - 11), (x + ln - 4, y - 6)], 1.0, 0.5), "snow", 1.0)


def toss(A):
    """The room, as it goes by."""
    splinters(A, 66, 8, 12)
    for k in range(30):
        a, q = TAU * hsh(k, 43), 58 + 30 * hsh(k, 44)
        A.put(ell(q * cos(a), q * 0.8 * sin(a), 1.2 + 3.4 * hsh(k, 45)), "pack", 0.8, 0.8, line="snow", lit=0.3, fall=2)


def wisp(A, k=0):
    """A little steam."""
    y = -5 * k
    for x, h, r in ((-6, 0, 1.0), (1, -4, 1.3), (8, 1, 0.9)):
        A.put(strand([(x, y + h), (x + 3.2, y + h - 5), (x - 1.4, y + h - 11), (x + 2.0, y + h - 17)], r * (1 - 0.15 * k), 0.4), "cream", 1.0 if k < 2 else 0.6)


def beam(A):
    """The plough's headlight, on falling snow."""
    d = (A.X - 289), (A.Y - 218 * A_)
    a = np.arctan2(d[1], -d[0])
    q = np.hypot(*d)
    m = (np.abs(a - 0.30) < 0.30) & (q > 5) & (q < 150)
    v = np.clip(1.05 - q / 150, 0, 1) * np.clip(1.5 - np.abs(a - 0.30) / 0.22, 0, 1)
    b = S.bayer(A.ix.shape, (slice(A.y0, None), slice(A.x0, None)))
    A.pix(m & (v > b), "gold", np.clip(v * 0.9 + 0.1, 0, 1), 0.3)


def strobe(A, r):
    """Where the ball was, and how big."""
    A.put(ell(0, 0, r), "snow", 0.05, 0)
    A.put(ell(0, 0, r - 0.8), "pack", lambda X, Y: 0.62 - 0.4 * (X * 0.5 + Y * 0.8) / r, 0, dith=0.5)


def puddle(A, a=19, b=10):
    q = blob((-a, 0), (-a * 0.8, -b * 0.8), (-a * 0.2, -b * 0.75), (a * 0.3, -b), (a * 0.9, -b * 0.6), (a, b * 0.2), (a * 0.5, b * 0.7), (0, b * 0.65), (-a * 0.5, b))
    A.put(q, "snow", 0.12, 0.9, line="ink", name="pd")
    A.put(q, "snow", lambda X, Y: 0.30 + 0.16 * np.sin(X * 0.4 + Y * 0.9), 0, mask=lambda X, Y: q.f(X, Y) < -1.2, dith=0.4)
    A.put(strand([(-a * 0.75, -b * 0.1), (-a * 0.55, -b * 0.5), (-a * 0.1, -b * 0.45)], 1.0, 0.7), "snow", 1.0, clip="pd")
    A.put(ell(a * 0.45, b * 0.1, a * 0.22, b * 0.16) | ell(a * 0.3, b * 0.38, a * 0.12, b * 0.1), "gold", 0.7, clip="pd")


def drop(A, r=2.2):
    A.put(poly([(-r, 0), (0, -r * 2.6), (r, 0)]) | ell(0, 0.5, r), "snow", 0.62, 0.7, line="snow")
    A.dot(-0.8, -0.4, "snow", 5)


# ============================================================================== those who live up the hill ==
def hare(A, pose="eyes"):
    """He has seen the carrot. pose: eyes, holds."""
    A.put(ell(3, 1, 14, 3), "snow", 0.08)
    A.put(ell(-11, -5, 3.6), "cream", 1.0, 1.0, lit=0.3, fall=3)
    A.put(blob((-11, 0), (-12, -9), (-6, -17), (2, -19), (7, -12), (8, 0)), "hare", coat_(0.42, 0.3), 1.2, lit=0.4, fall=6, dith=0.5)
    A.put(ell(-4, -4, 6.4, 5.6), "hare", 0.48, 0.8, lit=0.4, fall=5) and A.put(ell(1, -0.4, 6.4, 2.2), "hare", 0.6, 0.9, lit=0.3)
    A.put(blob((3, -12), (7, -11), (8, -3), (4, -2)), "cream", 0.9)
    for a, b in ((-2, -46), (7, -47)):                                         # ears
        A.put(strand([(4 if a < 0 else 6, -27), (a + 1, -36), (a, b)], 3.0, 2.0), "hare", 0.5, 1.2, lit=0.35, fall=3)
        A.put(strand([(4 if a < 0 else 6, -29), (a + 1, -36), (a, b + 2)], 1.2, 0.8), "pink", 0.6)
        A.put(ell(a, b, 2.0, 2.6), "ink", 0)
    A.put(ell(6, -24, 8.4, 7.6), "hare", coat_(0.56, 0.2), 1.3, lit=0.35, fall=6, dith=0.4)
    A.put(ell(12, -21, 4.4, 3.6), "cream", 0.95, 0.6, line="hare")
    A.put(ell(15.4, -23, 1.7, 1.3), "pink", 0.2, 0.6)
    A.put(ell(7.4, -26, 3.3, 3.7), "cream", 1.0, 0.9)
    A.put(ell(8.6, -26, 2.1, 2.6), "ink", 0) and A.dot(7.8, -27.4, "snow", 5)
    A.put(box(11.4, -18.4, 14, -15.6), "snow", 1.0, 0.5)
    if pose == "holds":
        A.put(poly([(10, -13), (30, -8), (11, -6)]), "carrot", lambda X, Y: 1.0 - (Y > -8.6), 1.1)
        A.put(strand([(10, -10), (4, -13)], 1.8, 0.8) | strand([(10, -10), (4, -8)], 1.6, 0.8), "green", 0.8, 0.7)
    A.put(taper((4, -13), (13, -10), 2.8, 2.6), "hare", 0.6, 1.0, lit=0.35, fall=3)


def skater(A, pose="glide", k=0):
    """A girl on the pond who has it to herself. glide, turn, cling (in a storm, to whatever there is)."""
    if pose == "cling":
        A.sub(0, 0, -78)
    else:
        A.put(ell(0, 1.4, 12, 2.4), "snow", 0.14)
    bl = lambda s, x, y, r=0: A.put(box(x - 5, y, x + 5, y + 1.4), "steel", 1.0, 0.7)                     # noqa: E731
    if pose == "glide":
        A.put(strand([(-1, -13), (-9, -10), (-17, -13)], 3.0, 2.3), "cream", 0.6, 1.1, lit=0.3, fall=3)
        A.put(blob((-19, -17), (-15, -16.5), (-15.4, -10), (-20, -11)), "wood", 0.5, 1.0) and A.put(cap([(-21.4, -17), (-21.6, -9)], 0.8), "steel", 1.0, 0.6)
        A.put(strand([(1, -13), (3, -7), (1.6, -3)], 3.2, 2.4), "cream", 0.9, 1.1, lit=0.3, fall=3)
    else:
        for s in (-1, 1):
            A.put(strand([(2.4 * s, -13), (3.4 * s, -7), (3.0 * s, -3)], 3.0, 2.4), "cream", 0.9, 1.1, lit=0.3, fall=3)
            A.put(blob((3 * s - 3, -5), (3 * s + 3, -5), (3 * s + 4, -0.4), (3 * s - 3, -0.4)), "wood", 0.5, 1.0) and bl(s, 3 * s, -0.2)
    if pose == "glide":
        A.put(blob((-1.6, -5), (4, -5), (6, -0.6), (-2, -0.6)), "wood", 0.5, 1.0) and bl(1, 2, -0.4)
    ar = dict(glide=((-15, -25), (15, -27)), turn=((-13, -31), (13, -31)), cling=((-5, -62), (4, -64)))[pose]
    for s, q in zip((-1, 1), ar):
        A.put(taper((5 * s, -26), q, 3.4, 2.8), "red", 0.5 if s < 0 else 0.42, 1.2, lit=0.4, fall=3)
        A.put(ell(q[0], q[1], 3.0), "teal", 0.9, 1.0, lit=0.3, fall=2)
    A.put(blob((-5, -29), (5, -29), (7, -20), (11, -12), (0, -9.4), (-11, -12), (-7, -20)), "red", 0.55, 1.3, lit=0.42, fall=6, dith=0.4, name="ct")
    A.put(strand([(-11, -12), (0, -9.6), (11, -12)], 2.0, 2.0), "cream", 0.95, 0.9)
    for y in (-24, -18):
        A.put(ell(0, y, 1.0), "gold", 0.8)
    A.put(ell(0, -35, 8.0, 7.8), "skin", 0.86, 1.2, lit=0.22, fall=5, name="fc")
    for s in (-1, 1):
        A.put(blob((7 * s, -38), (9.4 * s, -33), (8.6 * s, -27), (5.6 * s, -30)), "gold", 0.25, 1.0, lit=0.3, fall=2)
        A.put(ell(5.2 * s, -32.0, 1.8, 1.3), "skin", 0.4, clip="fc")
        if pose == "cling":
            A.put(ell(3.0 * s, -36, 1.9, 2.2), "snow", 1.0, 0.6) and A.put(ell(3.0 * s, -36, 0.9), "ink", 0)
        elif pose == "turn":
            A.put(strand([(1.6 * s, -35.4), (3.0 * s, -36.6), (4.6 * s, -35.4)], 0.6, 0.6), "ink", 0)
        else:
            A.put(ell(3.1 * s, -34.6, 1.25, 1.9), "ink", 0)
    if pose == "cling":
        A.put(ell(0, -31.4, 2.4, 2.8), "red", 0.0, 0.5)
    else:
        A.put(strand([(-2.6, -31.8), (0, -30.2), (2.6, -31.8)], 0.7, 0.7), "red", 0.3)
    A.put(blob((-8.6, -39), (-8, -46), (0, -50), (8, -46), (8.6, -39), (0, -41.4)), "teal", 0.5, 1.2, lit=0.42, fall=4)
    A.put(strand([(-8.6, -39.6), (0, -42), (8.6, -39.6)], 1.9, 1.9), "teal", 1.0, 0.9) and A.put(ell(0, -51, 3.4), "cream", 1.0, 1.0, lit=0.3, fall=3)
    A.put(strand([(-6, -27), (0, -25.4), (6, -27)], 1.9, 1.9), "gold", 0.66, 0.9)
    A.put(strand([(-4, -26.6), (-13, -29), (-22, -25 - 3 * k)], 1.8, 2.3), "gold", 0.66, 0.9)


def plough(P):
    """The village snowplough, asleep in a drift on the right with its lights on. Its blade is a flipper."""
    P.at(0, 0)
    P.put(ell(300, 234 * A_, 34, 9), "snow", 0.10, 0, dith=0.5)
    P.at(304, 212)
    P.put(blob((-14, 12), (24, 12), (24, 24), (-10, 24), (-16, 18)), "coal2", 0.3, 1.4, lit=0.4, fall=4)
    for x in (-8, 3, 14):
        P.put(ell(x, 18, 4.4), "steel", 0.6, 1.0, lit=0.4, fall=3) and P.put(ell(x, 18, 1.4), "ink", 0)
    P.put(blob((-17, 12), (-17, -4), (-12, -8), (4, -8), (4, 12)), "red", 0.62, 1.4, lit=0.42, fall=6, dith=0.4, name="hd")
    for k in range(4):
        P.put(box(-14, -3 + 3.4 * k, -4, -1.4 + 3.4 * k), "ink", 0, clip="hd")
    P.put(box(0, -30, 26, 12, 3), "red", 0.6, 1.4, lit=0.42, fall=6, dith=0.4)
    P.put(box(4, -26, 26, -9, 2), "ink", 0)
    RUNR["_l"] = np.array([P.candle], np.int16)
    P.put(box(5.4, -24.8, 26, -10, 1.4), "gold", lambda X, Y: 0.72 - 0.02 * (X - 5), dith=0.6)
    P.put(ell(13, -13, 4.4, 5) | box(7, -10.6, 20, -9), "ink", 0) and P.put(blob((8, -16.6), (13, -21), (18, -16.6)), "ink", 0)       # somebody in it, in a cap
    P.put(ell(-13.6, 7.4, 4.0, 4.4), "steel", 0.7, 1.1) and P.put(ell(-14.2, 7.4, 2.8, 3.2), "_l", 0)
    P.put(blob((-3, -29), (2, -36), (14, -39), (28, -37), (28, -28), (14, -30), (6, -27.6)), "pack", 0.8, 1.2, lit=0.4, fall=5)
    P.put(blob((-17, -5), (-13, -11), (-4, -12), (2, -8), (-6, -7)), "pack", 0.8, 1.0, lit=0.4, fall=4)
    P.at(0, 0)


def blade(A, up=1, L=44):
    """The plough's blade, along +x: a flipper."""
    y = lambda v: v * up                                                       # noqa: E731
    A.put(taper((0, 0), (12, 0), 5.6, 4.4), "steel", 0.5, 1.3, lit=0.45, fall=4)
    A.put(blob((7, y(-7.5)), (16, y(-8.4)), (32, y(-8)), (45, y(-6)), (48, y(0)), (45, y(6)), (32, y(6)), (14, y(6.4)), (8, y(4))), "carrot", 0.9, 1.4, lit=0.5, fall=4, name="bl")
    for x in (16, 26, 36):
        A.put(poly([(x, y(-9)), (x + 4.6, y(-9)), (x + 1.6, y(8)), (x - 3, y(8))]), "ink", 0, clip="bl")
    A.put(strand([(7, y(-7)), (30, y(-8)), (47, y(-4))], 1.6, 1.4), "steel", 1.0, clip="bl")
    A.put(ell(0, 0, 3.0), "steel", 0.9, 0.9)


def shovel(A, up=1, L=44):
    """A snow shovel, along +x from its grip."""
    A.put(cap([(0, 0), (24, 0)], 2.6), "wood", 0.72, 1.2, lit=0.5, fall=2.6)
    A.put(cap([(-2, -5.4), (-2, 5.4)], 2.4), "red", 0.6, 1.2, lit=0.4, fall=2)
    A.put(blob((20, -5), (25, -8.6), (44, -9.2), (47.6, -5), (47.6, 5), (44, 9.2), (25, 8.6), (20, 5)), "steel", 0.66, 1.4, lit=0.42, fall=4, dith=0.3, name="sh")
    for v in (-4, 0, 4):
        A.put(cap([(26, v), (41, v)], 0.7), "steel", 0.95, clip="sh")
    A.put(blob((30, -10 * up), (40, -11.4 * up), (47, -8 * up), (45, -4 * up), (36, -5 * up)), "pack", 0.8, 0.9, lit=0.3, fall=3)


# ================================================================================ snow in the air, and splinters ==
def splinters(A, r, seed=1, n=9):
    for k in range(n):
        a = k / n * TAU + 0.6 * hsh(k, seed)
        q = r * (0.75 + 0.5 * hsh(k, seed + 1))
        o = A.sub(q * cos(a), q * 0.85 * sin(a), 360 * hsh(k, seed + 2))
        ln = 7 + 10 * hsh(k, seed + 3)
        A.put(poly([(-ln, -2.4), (-ln * 0.4, -3), (ln, -1.6), (ln * 0.7, 0), (ln, 2.6), (-ln * 0.8, 2.6)]), "wood", 0.62, 1.2, lit=0.35, fall=3)
        A.put(cap([(-ln * 0.7, 0), (ln * 0.6, 0.4)], 0.4), "wood", 0.3)
        A.o = o


def bigone(A, rot=0.0):
    """It has not stopped growing, and it has been through everything on the way down. R: true units."""
    c, R = A.o, 50
    A.sub(0, 0, rot)

    def out(a, f=1.0, turn=0):
        return A.sub(R * f * cos(math.radians(a)), R * f * sin(math.radians(a)), a + 90 + turn)
    o = out(-34, 0.84, 6)                                                      # a fir off the hill, snow and all
    A.put(box(-3.4, -8, 3.4, 10), "logs", 0.5, 1.3, lit=0.3)
    for w, y in ((20, -8), (16, -19), (11.5, -30), (7, -40)):
        A.put(poly([(0, y - 19), (w * 0.55, y - 8), (w, y), (w * 0.62, y + 3), (w * 0.3, y), (0, y + 3.4), (-w * 0.3, y), (-w * 0.62, y + 3), (-w, y), (-w * 0.55, y - 8)]), "nightfir", lambda X, Y, w=w: 0.86 - 0.5 * (X > w * 0.25), 1.3, dith=0.3)
        A.put(ell(-w * 0.5, y - 5, w * 0.36, 3) | ell(w * 0.42, y - 4.4, w * 0.3, 2.6) | ell(0, y - 11, w * 0.26, 3), "pack", 0.8, 0, lit=0.3, fall=3)
    A.o = o
    o = out(-116, 0.88, 0)                                                     # Santa, from the knees up as it were
    for s in (-1, 1):
        lean = 5 * s
        A.put(taper((9 * s, 8), (12 * s + lean * 0.4, -16), 10.4, 8.6), "red", 0.6, 1.4, lit=0.42, fall=7, dith=0.4)
        A.put(cap([(12 * s + lean * 0.4 - 8, -18), (12 * s + lean * 0.4 + 8, -18)], 3.3), "cream", 0.95, 1.2, lit=0.3, fall=2)
        x = 13 * s + lean * 0.6
        A.put(taper((x, -21), (x + lean * 0.3, -28), 5.4, 4.8), "skin", 0.7, 1.2, lit=0.3)
        o2 = A.sub(x + lean * 0.4, -30, 16 * s)
        A.put(blob((-5.4, 2), (5.4, 2), (7.2, -8), (5, -16), (-5, -16), (-7.2, -8)), "skin", 0.8, 1.3, lit=0.3, fall=5)
        A.put(blob((-3, -1), (3, -1), (3.4, -8), (-3.4, -8)), "skin", 0.55, 0, dith=0.5)
        for k in range(5):
            A.put(ell(-6 + 3.0 * k, -17.4 - 0.7 * (2 - abs(k - 2)), 2.0 + 0.7 * (k == (0 if s > 0 else 4))), "skin", 0.9, 0.8)
        A.o = o2
    A.o = o
    o = out(172, 0.86)                                                         # and somebody's tail
    A.put(fuzz(strand([(0, 6), (-3, -14), (6, -28), (2, -42), (-9, -45)], 8.0, 5.6), 0.8), "wall", coat_(0.52), 1.4, lit=0.42, fall=6, dith=0.5, name="tl")
    for y in (-3, -13, -23, -33):
        A.put(strand([(-14, y + 1), (2, y - 2), (18, y + 1)], 2.1, 2.1), "wall", 0.0, clip="tl")
    A.put(ell(-9, -44, 7), "wall", 0.05, clip="tl")
    A.o = o
    o = out(14, 0.90)                                                          # the snowplough's blade
    A.sub(2, -2, -74, 1.05)
    blade(A)
    A.o = o
    A.o = c
    A.put(fuzz(ell(0, 0, R, R * 0.985), 2.0, 8), "pack", lambda X, Y: 0.58 - 0.62 * (X * 0.50 + Y * 0.86) / R + 0.62 * (S.fnoise(X + 60 + rot * 2, Y + 90, 13, 4) - 0.5), 1.7, dith=0.7, name="bg")
    A.sub(0, 0, rot)
    for k in range(13):                                                        # hollows and lumps, twigs and a trodden mark or two
        a, q = TAU * hsh(k, 61), R * (0.25 + 0.62 * hsh(k, 62))
        x, y, r = q * cos(a), q * sin(a), 3 + 6 * hsh(k, 63)
        A.put(ell(x, y, r, r * 0.55), "pack", 0.22, clip="bg", dith=0.5) and A.put(ell(x + 1.2, y + 1.8, r, r * 0.5), "pack", 0.60, clip="bg", dith=0.5)
    A.put(strand([(-30, -20), (-22, -24), (-12, -22)], 1.2, 0.7) | strand([(-22, -24), (-20, -31)], 0.8, 0.5), "logs", 0.6, clip="bg")
    o = A.sub(26, 6, 14, 1.08)                                                # he can still see out
    A.put(blob((-16, 4), (-17, -8), (-8, -18), (8, -18), (17, -8), (16, 4), (10, 17), (0, 22), (-10, 17)), "pack", 0.0, clip="bg")
    A.put(blob((-12, -3), (-14, 8), (-8, 16), (0, 20), (8, 16), (14, 8), (12, -3)), "beard", lambda X, Y: 0.85 + 0.3 * (S.noise(X * 1.3, Y * 0.5, 3, 3) - 0.5), 1.3, lit=0.3, fall=6, dith=0.5)
    A.put(ell(0, -3, 10.6, 10), "blush", 0.72, 0, lit=0.25, fall=6)
    for s in (-1, 1):
        A.put(ell(4.4 * s, -5, 3.6, 4.2), "snow", 1.0, 0.8) and A.put(ell(4.0 * s - 0.8, -5.4, 1.4), "ink", 0)
        A.put(strand([(1.8 * s, -11), (5.4 * s, -13), (9 * s, -11)], 1.6, 1.2), "beard", 1.0, 0.5, line="cream")
        A.put(blob((0, 2.6), (6 * s, 2.4), (12.6 * s, 6), (6 * s, 8)), "beard", 0.95, 0.8, line="cream")
    A.put(ell(0, 10, 4, 4.6), "red", 0.0, 0.8) and A.put(ell(0, 0.6, 3.5, 3), "red", 0.95, 0.9, lit=0.4, fall=3)
    A.o = o
    o = A.sub(-19, 24, -8, 0.62)                                              # and she is not pleased
    A.put(ell(0, 2, 50, 37), "pack", 0.0, clip="bg")
    hob(A, "cross")
    A.put(blob((-20, -24), (-14, -33), (0, -36), (14, -33), (20, -24), (8, -20), (-8, -21)), "pack", 0.85, 1.6, lit=0.3, fall=5)
    A.o = o
    o = A.sub(8, 42, 8, 0.8)
    paw_up(A)
    A.o = c


def paw_up(A):
    """One white foot, holding on."""
    A.put(blob((-9, 8), (-9, -5), (-4, -9), (4, -9), (9, -5), (9, 8)), "white", 0.86, 1.4, lit=0.3, fall=4, dith=0.3, name="pu")
    for x in (-6.2, -2.1, 2.1, 6.2):
        A.put(ell(x, -7, 2.4, 2.8), "white", 0.95, 0.9)


def smash(A, yard):
    """What is left of the front of the house."""
    X, y = A.X, A.Y / A_
    edge = lambda k: (112 + 10 * hsh(k, 5), 246 - 12 * hsh(k, 6))              # noqa: E731
    hole = np.zeros(X.shape, bool)
    for k in range(6):
        a, b = edge(k)
        hole |= (y >= 326 + 9 * k) & (y < 335 + 9 * k) & (X > a) & (X < b)
    rows = np.clip(652 - y.astype(int), 262, 325)
    seen = yard[rows, X.astype(int)]
    keep = hole & (y < 378)
    A.ix[keep] = seen[keep]
    A.pix(keep & ~np.isin(seen, ramp("snow")), "snow", 0.4, 0.5)
    A.pix(hole & (y >= 376), "logs", 0.2, 0.4)
    for k in range(3):
        a, b = edge(2 * k)
        for x, s in ((a, -1), (b, 1)):
            A.at(x, 348 + 11 * k)
            A.put(poly([(9 * s, -6.4), (0, -5.6), (-6 * s, -3), (-1 * s, -0.6), (-9 * s, 2), (-2 * s, 5), (9 * s, 6)]), "wood", lambda X, Y: 0.75 + 0.3 * (S.noise(X * 0.4, Y * 3, 3, 4) - 0.5), 1.3, lit=0.2, fall=3)
    A.at(0, 0)


# ============================================================================================ the light, by moods ==
MORN = [(24, 14, 62), (60, 40, 116), (124, 80, 152), (206, 122, 164), (250, 176, 164), (255, 208, 196), (255, 246, 238)]
STORM = [(6, 10, 30), (20, 32, 66), (48, 70, 118), (98, 126, 172), (172, 196, 224), (250, 252, 255)]


def mood(sid, c):
    r, g, b = c
    lum = (0.30 * r + 0.59 * g + 0.11 * b) / 255
    cold = min(1.0, max(0.0, (b - r - 6) / 60)) * min(1.0, max(0.0, (b - g - 14) / 11))                   # snow and night: not teal, not fur
    if sid == "blizzard":
        q = K.grad(STORM, min(1, lum * 0.92 + 0.07))
        r, g, b = K.lerp((r * 0.80, g * 0.84, b * 0.98), q, 0.30 + 0.55 * cold)
    elif sid == "fire":                                                        # everything that is not in the fire's reach goes darker, the rest to gold
        r, g, b = K.lerp((r * 1.10 + 10, g * 0.97 + 1, b * (0.70 + 0.12 * lum ** 3)), c, 0.9 * cold)
    elif sid == "late":                                                        # the lamp is out: what is bright stays, what is not goes blue
        k = 0.42 + 0.50 * min(1, lum * 1.15) ** 0.8
        r, g, b = K.lerp((r * k * 0.86, g * k * 0.90, b * k * 1.10 + 7), c, 0.45 * cold)
    elif sid == "morning":
        q = K.grad(MORN, min(1, lum * 1.02 + 0.02))
        o = (r * 1.02 + 8, g * 1.00 + 6, b * 0.92 + 12)
        r, g, b = K.lerp(o, q, 0.92 * cold if lum < 0.93 else 0.70)
    return tuple(min(255.0, max(0.0, v)) for v in (r, g, b))


# ============================================================================================ what moves ==
def flakes(t, P, name, y0, y1, set_, free, n=8, lanes=70, size=0.4, seed=5, ms=85, drift=5.0, step=1.0):
    """Snow falling over whatever is there: where a flake's path crosses one of the still colours in `set_`, that pixel
    is given (that colour, place along the path). Nothing is repainted, and what is solid stays in front."""
    cols = [ramp(a)[k] for a, k in set_]
    zone = t.zone
    tab = [t.low_art[c - 48] if zone == "low" and c >= 48 else E.TABLE[c] for c in cols]
    t.fall[name] = (tab, n)
    i = t.run(name, n * len(cols), X_.Yule.snow_frames(tab, n), ms)
    rng = np.random.default_rng(seed)
    x_, w_ = free
    for q in range(lanes):
        x0, big = rng.uniform(x_, x_ + w_), rng.random() < size
        st = (rng.uniform(2.4, 3.4) if big else rng.uniform(1.5, 2.3)) * step
        a, wl = rng.uniform(0.4, 1) * drift, rng.uniform(40, 90)
        y, k = y0 - rng.uniform(0, 20), int(rng.integers(0, n))
        while y < y1:
            x = int(x0 + a * sin(TAU * y / wl))
            for dx, dy in (((0, 0), (1, 0), (0, 1), (1, 1)) if big else ((0, 0),)):
                u, v = x + dx, int(y) + dy
                if x_ <= u < x_ + w_ and y0 <= v < y1 and P.ix[v, u] in cols and not P.touch[v, u]:
                    t.lab[v, u] = i + cols.index(P.ix[v, u]) * n + k % n
            y += st
            k += 1
    return i


FURC = [(46, 42, 62), (88, 84, 106), (134, 130, 150), (184, 180, 194), (232, 228, 232)]
FN = 16


def wob(f, n=FN):
    f = f / n
    return min(1, max(0, 0.5 + 0.26 * sin(TAU * f) + 0.16 * sin(TAU * 3 * f + 1.1) + 0.12 * sin(TAU * 5 * f + 2.3)))


def fur_frames(gain=1.0):
    out = []
    for f in range(FN):
        row = []
        for s in (0.5, 1.0):
            for c in FURC:
                k = s * gain * (0.45 + 0.75 * wob(f + 2))
                row.append(tuple(min(255, v) for v in (c[0] * (1 + 0.42 * k) + 34 * k, c[1] * (1 + 0.10 * k) + 8 * k, c[2] * (1 - 0.32 * k))))
        out.append(row)
    return out


def flame_frame(X, Y, f):
    """One frame of the fire, f 0..1: tongues that lean, lick up and let go."""
    x0, x1, base, h = 259, 312, 552, 52
    up = (base * A_ - Y) / (h * A_)
    v = np.full(X.shape, -1.0, np.float32)
    for k, (x, hh, p, r) in enumerate(((266, 0.60, 0.1, 1), (274, 0.86, 0.55, 2), (283, 1.0, 0.0, 1), (291, 0.90, 0.35, 2), (299, 0.76, 0.8, 1), (306, 0.55, 0.3, 2), (287, 0.7, 0.62, 1))):
        q = hh * (0.84 + 0.16 * sin(TAU * (f * r + p)))
        u = np.clip(up / q, 0, 1.5)
        sway = 4.0 * u ** 1.4 * np.sin(TAU * (f * r + p) - u * 4.0) + 2.2 * u * np.sin(TAU * (2 * f + p) - u * 8)
        wid = 8.0 * np.sqrt(np.clip(1 - u, 0, 1)) * (0.72 + 0.5 * np.sin(np.clip(u, 0, 1) * math.pi))
        v = np.maximum(v, 1 - np.abs(X - x - sway) / np.maximum(wid, 0.01) * np.where(u < 1, 1, 9))
        for j in (0, 1):                                                       # a scrap of flame that has let go, rising
            w = (f * r + p + 0.5 * j) % 1
            cy = base * A_ - (0.55 + 0.75 * w) * hh * h * A_
            e = 1 - np.hypot((X - x - 3 * sin(9 * w + k)) / (3.0 * (1 - w) + 0.2), (Y - cy) / (5.5 * (1 - w) + 0.2))
            v = np.maximum(v, e * 0.8)
    w = np.clip(v * (1.15 - np.clip(up, 0, 1) * 0.78) * 1.3, 0, 1)
    cols = np.array([(70, 12, 10), (176, 34, 10), (244, 98, 14), (255, 172, 36), (255, 234, 124), (255, 255, 232)], np.float32) / 255
    pos = w * 5
    i = np.clip(pos.astype(int), 0, 4)
    return cols[i] + (cols[i + 1] - cols[i]) * (pos - i)[..., None], (v > 0.02) * 1.0


# ================================================================================================ displays ==
def disc(d, x, y, r, v=15):
    Y, X = np.mgrid[0:24, 0:64]
    q = np.hypot(X - x, (Y - y) * A_)
    d[q < r] = v
    d[(q < r) & (X - x + Y - y > r * 0.62)] = max(1, v - 6)
    return d


def displays():
    D = []
    F5 = E.F5
    d = K.dots()                                                               # 0 the name, and the hook
    K.dot_text(d, 32, 1, "SNOWBALL", 15, F5, True)
    for x, r in ((5, 1.6), (15, 3.0), (30, 4.8), (50, 7.0)):
        disc(d, x, 23 - r, r, 13)
    d[23] = 6
    D.append(d)
    d = K.dots()                                                               # 1 the score
    K.dot_text(d, 32, 2, "1,250,000", 15, F5, True)
    d[11, 3:61] = 5
    K.dot_text(d, 4, 15, "BALL 1", 10, F5)
    for k, r in enumerate((1.3, 2.0, 2.8)):
        disc(d, 45 + 6 * k + k, 21.5 - r, r, 9)
    D.append(d)
    d = K.dots()                                                               # 2 a boulder
    disc(d, 13, 12, 10.5, 14)
    K.dot_text(d, 44, 3, "BIG", 15, F5, True)
    K.dot_text(d, 44, 14, "X100", 11, F5, True)
    D.append(d)
    d = K.dots()                                                               # 3 melting
    K.dot_text(d, 32, 1, "MELTING", 15, F5, True)
    for k in range(6):
        disc(d, 6 + 10.2 * k, 21.6 - (4.6 - 0.72 * k), 4.6 - 0.72 * k, 14 if k < 4 else 5)
    D.append(d)
    d = K.dots()                                                               # 4 what he still needs
    for k, (w, on) in enumerate((("BODY", 1), ("MIDDLE", 1), ("HEAD", 0))):
        K.dot_text(d, 24, 0 + 8 * k, w, 15 if on else 6, F5)
    disc(d, 11, 18.5, 5.4, 15)
    disc(d, 11, 10.0, 4.0, 15)
    Y, X = np.mgrid[0:24, 0:64]
    q = np.hypot(X - 11, Y - 3.4)
    d[(q < 3.2) & (q > 2.0)] = 6
    D.append(d)
    d = K.dots()                                                               # 5 the goalkeeper
    K.dot_text(d, 32, 1, "GOALIE", 15, F5, True)
    K.dot_text(d, 5, 13, "IN", 9, F5)
    K.dot_text(d, 49, 13, "38", 15, F5)
    D.append(d)
    d = K.dots()                                                               # 6 the storm
    K.dot_text(d, 32, 3, "BLIZZARD", 15, F5, True)
    K.dot_text(d, 32, 14, "GROWS X3", 10, F5, True)
    rng = np.random.default_rng(4)
    for _ in range(34):
        x, y = rng.integers(0, 63), rng.integers(0, 24)
        if not d[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
            d[y, x] = 7
    D.append(d)
    d = K.dots()                                                               # 7 the big one
    K.dot_text(d, 32, 1, "THE BIG", 15, F5, True)
    K.dot_text(d, 32, 12, "ONE", 15, F5, True)
    for s in (-1, 1):
        disc(d, 32 + 22 * s, 16, 6.5, 12)
    D.append(d)
    return D


# =========================================================================================== the table ==
class Snow(X_.Yule):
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
            A = Art(0, max(0, int(q["piv"][1]) - 56), 320, min(self.h, int(q["piv"][1]) + 56))
            A.at(q["piv"][0], q["piv"][1], 1, q["rest"] + (q["up"] - q["rest"]) * k / (n - 1))
            q["look"](A, 1 if cos(math.radians(q["rest"])) > 0 else -1)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out

    def whole(self, idx, path, scenes=None, sx=1, sec=0.4):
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


def sprites(t):
    def put(name, at, fn, sc=1.0, box_=None, rot=0.0, lit=None, flip=False, **kw):
        A = Art(*(box_ or (max(0, int(at[0]) - 90), max(0, int(at[1]) - 100), min(320, int(at[0]) + 90), min(640, int(at[1]) + 100))))
        A.at(at[0], at[1], sc, rot, flip)
        fn(A, **kw)
        if lit:
            firelight(A, *lit)
        A.sprite(t, name)
    for m in ("up", "cross", "bliss", "shock"):
        put("hob-" + m, HEAD, hob, mood=m, lit=(160, 214))
    for k in range(3):
        put("tail%d" % k, (0, 0), tail, box_=(180, 540, 320, 640), k=k, lit=(214, 262))
    for s, nm in ((-1, "foot-l"), (1, "foot-r")):
        put(nm, (160 + 62 * s, 627), hind_foot, rot=14 * s, lit=(170, 214))
    for p in ("bliss", "startled"):
        put("santa-" + p, SANTA, santa, pose=p)
    put("cocoa", (0, 0), cocoa, box_=(0, 0, 60, 60))
    for p in ("looks", "blink", "stares"):
        put("owl-" + p, OWL, owl, pose=p)
    put("hare-eyes", (214, 272), hare, flip=True)
    put("hare-holds", (150, 306), hare, pose="holds", flip=True)
    for p, k in (("glide", 0), ("glide", 1), ("turn", 0)):
        for fl in (False, True):
            put("skate-%s%d%s" % (p, k, "-l" if fl else ""), (78, 186), skater, 1.0, pose=p, k=k, flip=fl)
    put("skate-cling", (100, 100), skater, 1.15, pose="cling")
    put("door-shut", (160, 354), door)
    put("door-open", (160, 354), door, pose="open")
    put("man1", (YARD[0], YARD[1] + 4), snowman, 1.1, parts=1)
    put("man2", (YARD[0], YARD[1] + 4), snowman, 1.1, parts=2, pose="bare")
    put("man3", (YARD[0], YARD[1] + 4), snowman, 1.1, parts=3, pose="keen")
    put("man-storm", (YARD[0], YARD[1] + 4), snowman, 1.1, parts=3, pose="storm")
    put("kit", (172, 256), manskit)
    put("tub", SANTA, tub)
    put("toss", (178, 372), toss)
    for k in range(3):
        put("wisp%d" % k, (100, 100), wisp, k=k)
    for p in ("keen", "sorry", "cocoa"):
        put("man-" + p, (160, 563), snowman, 1.1, pose=p, warm=True)
    put("puddle", (100, 100), puddle)
    put("puddles", (100, 100), puddle, a=7, b=4.4)
    put("drop", (20, 20), drop, box_=(0, 0, 40, 40))
    for k in range(3):
        put("big%d" % k, (170, 386), bigone, rot=(-8, 6, 20)[k], box_=(60, 280, 280, 480))
    put("burst0", (160, 356), doorburst, r=0.8)
    put("burst1", (160, 356), doorburst, r=1.1)
    for k in range(3):
        put("wind%d" % k, (160, 230), wind, seed=30 + 7 * k, box_=(0, 130, 320, 340))
    put("beam", (0, 0), beam, box_=(100, 180, 320, 330))
    for k, (f, r) in enumerate(STROBE):
        x, y = run_at(f)
        put("strobe%d" % k, (x, y), strobe, r=r)
    A = Art(0, 300, 320, 420)
    smash(A, t.plate)
    A.sprite(t, "smash")

    def heap(A):                                                               # what a boulder leaves on you
        A.put(blob((-17, 3), (-14, -6), (-5, -11), (5, -10), (14, -5), (18, 4), (8, 6), (0, 3.6), (-9, 6)), "pack", 0.8, 1.2, lit=0.4, fall=5, dith=0.4)
        for x, y, r in ((-24, 8, 2.4), (22, 9, 2.8), (30, 20, 1.8), (-31, 18, 2.0)):
            A.put(ell(x, y, r), "pack", 0.8, 0.8, lit=0.3, fall=2)
    put("heap", (160, 564), heap)

    def snout(A):
        A.put(blob((-7, 2.6), (-5, -2), (0, -3.6), (5, -2), (7, 2.6), (0, 1.4)), "pack", 0.85, 0.9, lit=0.3, fall=2)
    put("snout", (160, 590), snout)
    t.cast = ["owl-looks", "door-shut", "santa-bliss", "tail0", "hob-up", "foot-l", "foot-r"]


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


def round_pond(loop, n=12):
    """Once round the ice."""
    out = []
    for k in range(n):
        a = TAU * k / n + 2.2
        x, y = 34 * cos(a), 9 * sin(a)
        right = -sin(a) > 0
        nm = "skate-turn0" if abs(sin(a)) < 0.4 else "skate-glide%d" % (k % 2)
        out.append((nm + ("" if right else "-l"), round(x), round(y), round(loop * k / n, 3), round(loop * (k + 1) / n, 3)))
    return out


def run_at(f):
    s = np.concatenate([[0], np.cumsum(np.hypot(*(RUNP[1:] - RUNP[:-1]).T))])
    return float(np.interp(f * s[-1], s, RUNP[:, 0])), float(np.interp(f * s[-1], s, RUNP[:, 1])) / A_


STROBE = [(0.10, 4.5), (0.19, 5.6), (0.29, 7.0), (0.41, 8.6), (0.55, 10.6)]


def run_path(t0, t1, f0, f1, n=14, r0=5.0, r1=14.0):
    """Down the groomed run, growing: gathering speed and size."""
    d = np.hypot(*(RUNP[1:] - RUNP[:-1]).T)
    s = np.concatenate([[0], np.cumsum(d)])
    out = []
    for k in range(n + 1):
        u = k / n
        f = f0 + (f1 - f0) * (0.45 * u + 0.55 * u * u)
        x, y = (np.interp(f * s[-1], s, RUNP[:, i]) for i in (0, 1))
        out.append((round(float(x), 1), round(float(y) / A_, 1), round(t0 + (t1 - t0) * u, 2), round(r0 + (r1 - r0) * f, 1)))
    return out


def story(t):
    tl = march(["wisp0", "wisp1", "wisp2"], [(136, 346, 0), (136, 346, 9)], 9, 0.3) + [("tail0", 0, 0, 0, 0.5), ("tail1", 0, 0, 0.5, 0.8), ("tail0", 0, 0, 0.8, 1.6), ("tail2", 0, 0, 1.6, 1.9), ("tail0", 0, 0, 1.9, 9)]
    p = run_path(0, 3.0, 0.03, 1.0, r0=4.0, r1=16.0) + [(100, 186, 3.3, 16)]
    was = []
    for k, (f, r) in enumerate(STROBE):                                        # each picture of it stays when it has gone by
        x, y = run_at(f)
        was.append(("strobe%d" % k, 0, 0, next(q[2] for q in p if q[0] > x + r + 6 or q[2] >= 3.0), 3.3))
    t.panel("Let it roll", "The ball is a snowball. Every yard it rolls down the hill, it grows.", 2, sec=2.42, led=0, trail=2, ball=p, cast=was + round_pond(3.3))
    b = [(166, 262, 0, 16), (161, 300, 0.4, 17), (160, 330, 0.62, 18), (160, 354, 0.78, 18), (160, 358, 1.0, 18), (156, 400, 1.3, 17.5), (150, 440, 1.6, 17), (150, 452, 2.4, 16.4)]
    t.panel("In by the door", "Grown to a boulder, it goes through whatever is there. The front door, for instance.", 241, event="doorway", sec=0.98, led=2, trail=0, ball=b,
            hide=["door-shut", "santa-bliss"], cast=[("door-shut", 0, 0, 0, 0.72), ("santa-bliss", 0, 0, 0, 0.8), ("santa-startled", 0, 0, 0.8, 2.4), ("cocoa", 190, 366, 0.8, 1.5), ("burst0", 0, 0, 0.72, 0.86), ("burst1", 0, 2, 0.86, 1.25)],
            )
    t.panel("Hob does not like snow", "Her paws are your flippers. A boulder is too big to fall between them. That is the good news.", 440, sec=0.3, led=2,
            ball=[(160, 521, 0, 20), (160, 523, 0.5, 20), (160, 521, 1.0, 20)], hide=["hob-up", "tail0"], cast=[("hob-cross", 0, 0)] + tl, front=[("heap", 0, 0), ("snout", 0, 0)])
    m = [(156, 520, 0, 14), (152, 526, 1.0, 11), (146, 531, 2.0, 8.5), (143, 534, 3.0, 6)]
    t.panel("Then it melts", "Indoors it shrinks, and drips. In twelve seconds this one fits between her paws, and she knows it.", 440, scene="fire", sec=2.1, led=3,
            ball=m, hide=["hob-up", "tail0"], cast=[("hob-bliss", 0, 0), ("puddle", 78, 409), ("puddles", 52, 414), ("puddles", 108, 408), ("puddles", 62, 428)] + tl + march(["wisp0", "wisp1", "wisp2"], [(52, 413, 0), (43, 428, 3.0)], 3.0, 0.25), front=march(["drop"], [(124, 522, 0), (132, 556, 0.6), (124, 522, 0.61), (132, 556, 1.2), (124, 522, 1.21), (132, 556, 1.8), (124, 522, 1.81), (132, 556, 2.4), (124, 522, 2.41), (132, 556, 3.0)], 3.0, 0.1))
    h = [(230, 143, 0, 10.5), (190, 144, 0.25, 10.8), (150, 151, 0.5, 11.2), (128, 163, 0.75, 11.5), (112, 184, 1.0, 11.5), (101, 203, 1.2, 11.5), (101, 203, 2.4, 11.5)]
    t.panel("Build him", "Leave a boulder in the yard and it stays: his body. Then a middle. Then a head, if it is the right size.", 150, sec=0.84, led=4, trail=3, ball=h,
            hold={"order": 5}, cast=[("man2", 0, 0), ("kit", 0, 0), ("hare-eyes", 0, 0)])
    sv = [(214, 446, 0, 8), (204, 498, 0.25, 8), (201, 509, 0.32, 8), (211, 474, 0.6, 8), (217, 443, 0.9, 8), (214, 446, 1.4, 8)]
    t.panel("He comes in", "Finished, he walks in at the door and keeps goal for you. It is warm in here. He has forty seconds.", 440, scene="late", sec=0.42, led=5, trail=2, ball=sv,
            hide=["hob-up", "tail0"], cast=[("hob-shock", 0, 0), ("drop", 132, 552), ("drop", 146, 556), ("drop", 153, 550), ("man-keen", 0, 0, 0, 0.9), ("man-sorry", 0, 0, 0.9, 1.4)] + tl)
    bz = [(262, 142, 0, 9), (216, 144, 0.45, 11), (176, 146, 0.85, 13), (142, 160, 1.2, 15), (137, 182, 1.5, 16), (140, 200, 1.8, 17)]
    gust = [("wind%d" % ((q + i + m) % 3), -150 + 170 * m + 26 * q, 24 * m - 14 + 6 * i, 0.1 * q + 0.8 * i, 0.1 * q + 0.1 + 0.8 * i) for i in range(3) for q in range(8) for m in (0, 1) if 0.1 * q + 0.8 * i < 1.8]
    t.panel("Blizzard", "In a storm everything grows three times as fast. Find it, if you can, and hold on to something.", 130, scene="blizzard", sec=1.24, led=6, trail=2, ball=bz,
            cast=[("beam", 0, 0)] + gust + [("man-storm", 0, 0), ("skate-cling", 176, 104)])
    t.panel("The big one", "The last ball does not stop growing. It has the fir, the plough, the front of the house, Santa, and somebody else.", 300, scene="morning", sec=0.4, led=7,
            hide=["santa-bliss", "door-shut"], cast=[("smash", 0, 0), ("tub", 0, 0), ("toss", 0, 0)] + march(["big0", "big1", "big2"], [(2, -6, 0), (4, 8, 2.5)], 2.5, 0.4))
    t.thumb = 2
    for nm, y in (("The run", 2), ("The hill", 120), ("The house", 280), ("The hearth", 440)):
        t.view(nm, y)


def scenes(t):
    base = [tuple(c) for c in E.TABLE]
    HU = [(255, 44, 44), (255, 176, 30), (60, 226, 96), (70, 140, 255)]
    for sid, label, note, func in (("moonlight", "Moonlight", "A still, cold night, and a fire indoors.", "IN WAVES"), ("blizzard", "Blizzard", "It snows on everything, and for thirty seconds nothing melts.", "TWINKLE"),
                                   ("fire", "Fire high", "Somebody has put a log on. It melts twice as fast.", "SLOW FADE"), ("late", "Lamps out", "He is indoors, it is past midnight, and only the fire and the tree are awake.", "SLOW FADE"),
                                   ("morning", "Morning", "The sun is on the snow, and it is the last ball.", "CHASING")):
        runs = {}
        for nm, r in t.runs.items():
            fr, ms = r["frames"], r["ms"]
            if nm in t.fall:
                tab, n = t.fall[nm]
                ev = 4 if sid == "blizzard" else 1
                fr = X_.Yule.snow_frames([mood(sid, c) for c in tab], n, (255, 255, 255), 0.55, 1)
                if ev > 1:                                                     # two places in eight, and a long tail behind each
                    fr = [[K.lerp(mood(sid, c), (255, 255, 255), {0: 1.0, 1: 0.25}.get((f - k) % 4, 0.0)) for c in tab for k in range(n)] for f in range(n)]
                    ms = 40
                runs[nm] = (fr, ms)
                continue
            if nm == "lights":
                fr, ms = X_.Yule.light_frames(HU, 3, func)
                runs[nm] = (fr, ms)
                continue
            if nm == "aurora" and sid == "morning":
                runs[nm] = ([[mood(sid, (22, 34, 88))] * r["n"]], 1000)
                continue
            if nm in ("warm", "glow", "spill") and sid == "late":              # the fire has the room to itself
                runs[nm] = ([[K.lerp(mood(sid, c), (c[0], c[1] * 0.90, c[2] * 0.72), 0.62) for c in q] for q in fr], ms)
                continue
            if nm == "fur":
                fr = fur_frames(1.5 if sid in ("fire", "late") else 0.6 if sid == "blizzard" else 1.0)
            if r["kind"] == "lamp" or nm in ("fire", "candle"):
                runs[nm] = (fr if sid != "blizzard" else [[K.lerp(c, (30, 20, 40), 0.25) for c in q] for q in fr], ms if sid != "fire" else int(ms * 0.8))
                continue
            runs[nm] = ([[mood(sid, c) for c in q] for q in fr], ms)
        art = [mood(sid, c) for c in base]
        art[0] = (0, 0, 0)
        t.scene(sid, label, note, runs=runs, art=art, art_low=[mood(sid, c) for c in t.low_art])
    t.scene_cast = {"moonlight": [[c, 0, 0] for c in t.cast + ["skate-glide0", "hare-eyes", "man2"]],
                    "blizzard": [[c, 0, 0] for c in ("owl-stares", "door-shut", "santa-bliss", "tail1", "hob-up", "foot-l", "foot-r", "man3")] + [["skate-cling", 34, 58]],
                    "fire": [[c, 0, 0] for c in ("owl-blink", "door-shut", "santa-bliss", "tail2", "man-sorry", "hob-shock", "foot-l", "foot-r")],
                    "late": [[c, 0, 0] for c in ("owl-stares", "door-shut", "santa-bliss", "tail1", "man-keen", "hob-shock", "foot-l", "foot-r")],
                    "morning": [[c, 0, 0] for c in ("owl-blink", "door-open", "santa-startled", "tail0", "man-cocoa", "hob-up", "foot-l", "foot-r", "skate-turn0", "man3", "hare-holds")]}


def events(t):
    fw = lambda nm, c, a: [[K.lerp(q, c, k) for q in t.runs[nm]["frames"][i % len(t.runs[nm]["frames"])]] for i, k in enumerate(a)]         # noqa: E731
    t.event("size", "One size up", {"lanterns": ([[(255, 255, 220)] * 4 if k % 2 else [(90, 50, 30)] * 4 for k in range(8)], 70), "run": (fw("run", (255, 255, 255), (.9, .7, .8, .5, .6, .3, .2, .1)), 80)},
            "The ball has grown: the four lanterns down the run light one after another.")
    t.event("log", "A log on the fire", {"fire": (fw("fire", (255, 250, 200), (.5, .4, .3, .35, .2, .1)), 80), "warm": (fw("warm", (255, 190, 90), (.4, .45, .35, .3, .25, .2, .15, .1, .05)), 90), "fur": (fw("fur", (255, 190, 110), (.4, .4, .3, .3, .2, .2, .1, .1)), 90)},
            "Everything in the room jumps gold, and whatever is snow had better leave.")
    t.event("gust", "A gust", {"yard": ([[K.lerp(c, (255, 255, 255), 0.75 if (k - f) % 3 == 0 else 0.1) for k, c in enumerate(t.runs["yard"]["frames"][0])] for f in range(24)], 35)}, "The snow comes down all at once.")
    t.event("doorway", "The door opens", {"spill": ([[K.lerp(c, (255, 236, 170), a) for c in t.runs["spill"]["frames"][0]] for a in (.2, .5, .8, .9, .8, .7, .6, .5, .4, .3, .2, .1)], 90)}, "Amber, all the way up the yard.")


def demo(t):
    p = [q for q in run_path(0, 3.2, 0.05, 1.0)]
    p += [(100, 196, 3.6, 14), (134, 236, 4.1, 15), (160, 300, 4.7, 17), (160, 352, 5.0, 17), (152, 420, 5.6, 16.5), (150, 500, 6.1, 16), (158, 526, 6.4, 15.5), (150, 529, 8.2, 11), (142, 533, 9.4, 8),
          (168, 440, 9.75, 8), (176, 352, 10.1, 7.5), (196, 284, 10.45, 7.5), (232, 246, 10.8, 8.5), (250, 226, 11.1, 9), (280, 180, 11.4, 9.5), (278, 140, 11.7, 10), (216, 144, 12.1, 11), (150, 151, 12.5, 12), (126, 178, 12.8, 13), (150, 236, 13.1, 13.4), (160, 330, 13.5, 14), (160, 420, 14.0, 13.5),
          (134, 500, 14.5, 12.8), (140, 526, 14.8, 12)]
    t.ball(p)
    t.flips = [(9.4, "left"), (11.1, "right2")]


def build(out):
    t = Snow(NAME, COMMON, TOP, LOW, height=640, led=[(22, 26, 34), (246, 244, 226)])
    t.title = "SNOWBALL"
    t.dress("snow")
    t.fall = {}
    P = Art(0, 0, 320, 640)
    # runs that the painting itself names
    t.zone = None
    HU = [(255, 44, 44), (255, 176, 30), (60, 226, 96), (70, 140, 255)]
    P.candle = t.lamprun("candle", 2, [(255, 238, 160), (255, 190, 80)], [(150, 60, 14), (120, 40, 10)], [[0.95, 0.7], [0.75, 0.9], [1.0, 0.6], [0.85, 1.0], [0.7, 0.8], [1.0, 0.9]], 110)
    SP = [ramp("snow")[k] for k in (1, 2, 3)]
    sp0 = t.run("spill", 6, [[tuple(K.lerp(K.lerp(E.TABLE[c], (255, 176, 84), a), (255, 210, 120), 0.35 * wob(f + 5) * a)) for a in (0.42, 0.80) for c in SP] for f in range(16)], 110)
    t.zone = "top"
    LC = [(255, 214, 110), (255, 190, 80), (255, 160, 60), (255, 120, 50)]
    lan = t.lamprun("lanterns", 4, LC, [K.lerp((30, 26, 50), c, 0.30) for c in LC], [[1.0 if k <= f // 3 else 0.0 for k in range(4)] for f in range(15)], 220)
    NR = 10
    rc_ = [E.TABLE[ramp("snow")[k]] for k in (1, 2, 4)]
    run0 = t.run("run", NR, [[K.lerp(rc_[1], (255, 255, 255), max(0, 1 - abs((k - f) % NR - 5) / 2.4) * 0.8) for k in range(NR)] for f in range(NR)], 90)
    t.zone = "low"
    RUNR["fur1"] = np.arange(5) + t.run("fur", 10, fur_frames(), 90)
    RUNR["fur2"] = RUNR["fur1"] + 5
    t.zone = None
    # ------------------------------------------------------------------ out of doors
    sky(P)
    snowfield(P)
    ice = pond(P)
    P.touch[:] = False
    for k, (x, l, h, ln) in enumerate(((66, 47, 36, 0.10), (90, 52, 28, -0.06), (112, 50, 40, 0.08), (140, 55, 32, 0.12), (156, 58, 26, 0.0), (40, 38, 22, 0.05))):
        fir(P, x, l, h, None, 3, k, 1.0, ln)
    signpost(P)
    owltree(P)
    banks(P)
    for x, l, h, w, sd in ((186, 190, 54, 48, 11), (238, 187, 50, 44, 12), (206, 232, 52, 48, 13)):
        P.at(x, l)
        P.put(ell(5, 0, w * 0.62, 7), "snow", 0.05, 0, dith=0.4)
        fir(P, x, l, h, w, 4, sd, 1.0)
    plough(P)
    for (x, l), k in (((58, 48), 0), ((158, 72), 1), ((306, 146), 2), ((150, 134), 3)):
        lantern(P, x, l, lan + k)
    logpile(P)
    sledge(P)
    order(t, P)
    barrel(P)
    eaves(P)
    icicles(P)
    outside = P.touch.copy()
    # ------------------------------------------------------------------ indoors
    P.touch[376:] = False
    floor(P)
    rug(P)
    P.touch[376:] = False
    sidelogs(P)
    threshold(P)
    bulbs = tree(P)
    chair(P)
    fire = fireplace(P)
    logs = firelogs(P)
    window(P)
    easel(P)
    glass = P.ix.copy()
    panebars(P)
    clutter(P)
    fender(P)
    hob_body(P)
    firelight(P, 168, 230, P.names["bd"] | P.names["arms1"])
    # ------------------------------------------------------------------ on to the table
    solid = P.touch.copy()
    t.plate = P.ix.copy()
    t.lab[:] = np.where(P.ix >= 96, P.ix, t.lab)
    art = np.where(P.ix >= 96, 1, P.ix)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    # light going down the run
    sl, inn, s, q, w, L = P.runinfo
    m = np.zeros((640, 320), bool)
    ph = np.zeros((640, 320), int)
    m[sl] = inn & ((q / 3.6 + 0.02) % 1 < 0.30) & (S.noise(s, q * 9, 7, 3) > 0.30)
    ph[sl] = np.floor(s / 64 * NR).astype(int) % NR
    m &= ~solid & (P.Y / A_ < T.TOP1) & (P.Y / A_ > 40)
    t.lab[m] = run0 + ph[m]
    # sparks of frost
    tw = t.run("frost", 6, [[K.lerp((140, 180, 236), (255, 255, 255), max(0.0, 1 - abs((k * 4 - f + 12) % 24 - 12) / 3.0)) for k in range(6)] for f in range(24)], 90)
    for k in range(150):
        x, l = int(14 + 288 * hsh(k, 71)), int(62 + 266 * hsh(k, 72))
        if P.ix[l, x] in ramp("snow")[2:5] and not solid[l, x] and not m[l, x]:
            t.lab[l, x] = tw + k % 6
            if k % 7 == 0:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not solid[l + b, x + a]:
                        t.lab[l + b, x + a] = tw + k % 6
    # the door's light on the yard
    X, y = P.X, P.Y / A_
    g = np.clip(1.25 - np.hypot((X - 160) / (26 + 0.7 * np.clip(334 - y, 0, 99)), (334 - y) / 46.0), 0, 1) * (y < 340) * (y > 280)
    b = S.bayer(X.shape)
    for k, c in enumerate(SP):
        mm = (P.ix == c) & ~solid & (g > 0.12 + 0.5 * b)
        t.lab[mm] = sp0 + k
        t.lab[mm & (g > 0.55 + 0.4 * b)] = sp0 + 3 + k
    dd = displays()
    t.display(176, 20, dd, 900)
    t.display(SLATE[0], SLATE[1], dd, 900)
    # snow falling, out of doors and at the window
    P.touch = solid | (t.lab > 0)
    flakes(t, P, "yard", 60, 330, [("snow", 1), ("snow", 2), ("snow", 3)], (12, 296), 8, 74)
    t.zone = "top"
    flakes(t, P, "flakes", 0, 60, [("sky", 1), ("sky", 2), ("sky", 3)], (0, 320), 8, 60, seed=8)
    # the northern lights
    asl = E.wwin(0, 0, 320, 40)
    AX, AY = E.XW[asl], E.YW[asl] / A_
    curtain = 13 + 7 * np.sin(AX / 41 + 1) + 4 * np.sin(AX / 17)
    lev = np.exp(-np.clip(AY - curtain, 0, 99) / 6.0) * np.exp(-np.clip(curtain - AY, 0, 99) / 11.0) * (0.55 + 0.6 * S.fnoise(AX, AY * 0.1, 13, 5))
    am = np.isin(P.ix[asl], ramp("sky")) & ~solid[asl] & (lev > 0.16 + 0.12 * S.bayer(AX.shape))
    sky_ = [(12, 18, 58), (22, 34, 88)]

    def aurora(p, v):
        c = K.grad([(26, 60, 104), (40, 150, 132), (120, 232, 170)], v)
        return K.lerp(K.lerp(sky_[1], c, 0.55 + 0.45 * v), (150, 110, 200), 0.45 * max(0, 1 - abs(p - 0.5) / 0.3))
    t.water("aurora", asl, am, AX / 90 + 0.2 * np.sin(AY / 6), np.clip(lev * 1.3, 0, 1), aurora, 5, 3, ms=190)
    isl = E.wwin(16, 160, 140, 200)
    t.glint("ice", isl, ice[isl] & ~solid[isl], (E.XW[isl] * 0.7 + E.YW[isl]) / 60, 2, 4, 170, gain=0.55, rest=3, width=0.2)
    t.zone = "low"
    flakes(t, P, "pane", PANE[1], PANE[3], [("night", 1)], (PANE[0], PANE[2] - PANE[0]), 8, 22, 0.3, 4)
    t.lab[(P.ix != glass) & (P.X < 70) & (y > 490) & (y < 556)] = 0            # the curtains are in front of it
    # the fire
    win = E.mwin(252, 484, 318, 556)
    GX, GY = E.XM[win], E.YM[win]
    free = np.zeros((640, 320), bool)
    ws = E.wwin(252, 484, 318, 556)
    free[ws] = (fire.f(E.XW[ws], E.YW[ws]) < -0.5) & (logs.f(E.XW[ws], E.YW[ws]) > 1.0)
    frames = [flame_frame(GX, GY, k / 16) for k in range(16)]
    t.animate("fire", win, lambda a_, b_, k: frames[k], 16, 22, 70, free=free, over=True)
    t.zone = None
    for x in (296, 311):                                                        # the mantel's candles
        d = np.hypot((X - x) / np.where(y < 449, 1.5, 2.2), (P.Y - 449 * A_) / 5.0)
        t.lab[(d < 1.7) & (d >= 1) & (S.bayer(X.shape) < 0.4)] = P.candle + 1
        t.lab[d < 1] = P.candle + 1
        t.lab[(np.hypot((X - x) / 1.3, (P.Y - 450.4 * A_) / 2.6) < 1)] = P.candle
    t.compile()
    # tinsel, and ice along the eaves
    tsl = E.wwin(10, 380, 92, 472)
    tin = np.isin(P.ix, ramp("gold")) & solid
    t.glint("tinsel", tsl, tin[tsl], (E.XW[tsl] + 0.6 * E.YW[tsl]) / 46, 2, 4, 110, gain=0.8, rest=2)
    isl = E.wwin(0, 340, 320, 366)
    t.glint("icicles", isl, P.ice[isl] & (P.ix[isl] >= ramp("snow")[3]), (E.XW[isl]) / 160, 1, 6, 120, gain=0.9, rest=6, light=(120, 200, 255), width=0.1)
    # firelight
    t.zone = "low"
    fsl = E.wwin(12, 424, 309, 640)
    FX, FY = E.XW[fsl], E.YW[fsl]
    st_ = near_fire(FX, FY)
    t.firelit("warm", fsl, ~solid[fsl] & (st_ > 0.20 + 0.2 * S.bayer(FX.shape, fsl)), st_, 22, 16, 90, low=0.74)
    t.zone = None
    gsl = E.wwin(12, 378, 309, 424)
    gx, gy = E.XW[gsl], E.YW[gsl] / A_
    dg = np.clip(1.2 - np.hypot(gx - 160, (gy - 380) * 1.3) / 74, 0, 1)
    t.firelit("glow", gsl, ~solid[gsl] & (dg > 0.15), dg, 14, 16, 120, low=0.80, seed=5)
    # the lights: on the tree, along the eaves, along the mantel
    string = [(x, 345.5 + 3 * abs(sin(x / 13.0)), k % 4, k % 3) for k, x in enumerate(list(range(8, 130, 12)) + list(range(196, 316, 12)))]
    mant = [(244 + 9.6 * k, 470.5 + 1.8 * (k % 2), (k + 1) % 4, k % 3) for k in range(8)]
    t.lights("lights", bulbs, HU, 3, "IN WAVES", 2.0, glow=4.6)
    n0 = t.runs["lights"]["start"]
    for x, l, h, p in string + mant:
        d = np.hypot(X - x, P.Y - l * A_)
        t.lab[(d < 4.4) & (np.clip(1 - d / 4.4, 0, 1) * 0.9 > b)] = n0 + (h * 3 + p) * 2 + 1
        t.lab[d < 1.9] = n0 + (h * 3 + p) * 2
    t.flippers = [dict(key="left", piv=PL, len=FL, rest=REST, up=UP, r0=8, r1=8, look=paw), dict(key="right", piv=PR, len=FL, rest=180 - REST, up=180 - UP, r0=8, r1=8, look=paw),
                  dict(key="left2", piv=(26, 296), len=44, rest=26, up=-26, r0=6, r1=7, look=shovel), dict(key="right2", piv=(288, 220), len=44, rest=154, up=206, r0=6, r1=7, look=blade)]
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
