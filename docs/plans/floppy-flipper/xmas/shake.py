#!/usr/bin/env python3
"""DO NOT SHAKE (a PLANNING picture, no asset pipeline). FLOPPY-FLIPPER-CHRISTMAS.md, section 7.

    OPENBLAS_NUM_THREADS=1 python3 shake.py [outdir]

Lower Wobbling, population 31, inside a tall snow globe on a dark oak mantelpiece; and the Duchess, outside it. HOW IT IS
PAINTED: every still thing by class Art (../surf/overunder.py's), straight into palette indices, one ramp a material.
What moves by palette:
  fall, fallT, fallL  flakes going down, as places along their lanes, over each tone of ground they cross (one for each zone)
  side, sideL         the same, along lanes that lie ACROSS the table: a shake, and "down is that way"
  tree                the village tree's lights, and their reflections in the ice and the bunting
  win, lamp, smoke    windows, the three street lamps, chimneys
  pupil               the Duchess's eye: rings that go from iris to black
  bokeh, hearth       the room outside, out of focus
Places are (world x, world line); inside a figure they are TRUE units from its own origin (feet, usually), y down.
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
NAME = "shake"

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(16, 12, 34)]),
          ("wall", [(66, 76, 112), (134, 150, 188), (204, 218, 238), (255, 255, 255)]),
          ("snow", [(24, 34, 84), (38, 56, 120), (62, 88, 160), (100, 134, 202), (156, 190, 236), (220, 236, 255)]),
          ("wood", [(34, 16, 20), (66, 32, 26), (106, 56, 34), (154, 92, 52), (206, 144, 86)]),
          ("red", [(88, 10, 32), (160, 20, 38), (224, 48, 46), (255, 128, 100)]),
          ("gold", [(120, 56, 20), (204, 112, 20), (255, 176, 40), (255, 222, 110), (255, 248, 204)]),
          ("green", [(8, 38, 42), (16, 82, 60), (48, 140, 76), (146, 206, 100)]),
          ("skin", [(172, 92, 78), (238, 166, 128), (255, 218, 184)]),
          ("blue", [(34, 46, 138), (60, 106, 220), (138, 190, 255)]),
          ("pink", [(222, 104, 130), (255, 188, 194)]),
          ("plum", [(58, 24, 70), (114, 50, 118), (184, 104, 172)]),
          ("stone", [(74, 66, 92), (122, 112, 134), (178, 166, 176)]),
          ("teal", [(14, 108, 122), (84, 192, 186)]),
          ("brown", [(118, 66, 54)]),
          ("orange", [(242, 122, 44)])]
TOP = [("room", [(14, 8, 18), (28, 15, 26), (50, 25, 30), (82, 41, 34)]),
       ("fur", [(96, 88, 124), (142, 132, 166), (190, 180, 204), (232, 222, 232)]),
       ("furw", [(214, 150, 116), (255, 212, 172)]),
       ("iris", [(20, 70, 48), (58, 138, 56), (142, 200, 62), (224, 244, 134)]),
       ("cold", [(26, 38, 82), (58, 86, 142)])]
LOW = [("oak", [(30, 12, 12), (56, 24, 16), (90, 42, 22), (134, 70, 34), (182, 106, 56), (230, 160, 98)]),
       ("brass", [(90, 50, 18), (158, 100, 30), (222, 168, 62), (255, 232, 154)]),
       ("ice", [(22, 52, 104), (40, 88, 146), (86, 148, 198), (164, 214, 242)]),
       ("glow", [(66, 16, 16), (124, 36, 22)])]
MIX = {"white": [("snow", 3), ("wall", 1), ("wall", 2), ("wall", 3)],
       "cap": [("snow", 2), ("snow", 3), ("snow", 4), ("snow", 5), ("wall", 3)],
       "ground": [("snow", 0), ("snow", 1), ("snow", 2), ("snow", 3), ("snow", 4)],
       "pool": [("snow", 2), ("snow", 3), ("stone", 2), ("skin", 2), ("gold", 4)],
       "furc": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "fure": [("fur", 0), ("fur", 1), ("fur", 2), ("fur", 3)],
       "furt": [("fur", 0), ("fur", 0), ("fur", 1), ("fur", 2), ("fur", 3), ("wall", 3)],
       "furh": [("fur", 1), ("furw", 0), ("furw", 1), ("furw", 1)],
       "void": [("ink", 0), ("glow", 0), ("glow", 1), ("oak", 3), ("orange", 0)],
       "furp": [("plum", 0), ("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "furpw": [("plum", 0), ("wood", 3), ("skin", 1), ("skin", 2), ("gold", 4)],
       "pinkp": [("plum", 1), ("plum", 2), ("pink", 0), ("pink", 1), ("wall", 3)],
       "black2": [("ink", 0), ("wall", 0), ("wall", 1)],
       "ink2": [("ink", 0), ("ink", 0), ("plum", 0), ("wall", 0)],
       "cream": [("stone", 2), ("skin", 2), ("gold", 4), ("wall", 3)],
       "brick": [("red", 0), ("wood", 2), ("skin", 0), ("skin", 1)],
       "night": [("ink", 0), ("snow", 0), ("snow", 1), ("snow", 2)],
       "tile": [("plum", 0), ("red", 0), ("red", 1), ("skin", 0), ("red", 3)],
       "slate": [("ink", 0), ("snow", 0), ("snow", 1), ("snow", 2), ("snow", 3)],
       "wal2": [("plum", 0), ("stone", 0), ("stone", 1), ("stone", 2)],
       "dark": [("brown", 0), ("skin", 0), ("skin", 1)],
       "straw": [("gold", 0), ("gold", 1), ("gold", 2), ("gold", 3)],
       "orang": [("red", 1), ("orange", 0), ("gold", 2), ("gold", 3)],
       "tealy": [("green", 0), ("teal", 0), ("teal", 1), ("wall", 2)],
       "pinky": [("plum", 1), ("pink", 0), ("pink", 1), ("wall", 3)],
       "irisd": [("green", 0), ("iris", 0), ("iris", 1), ("iris", 2), ("iris", 3)],
       "icef": [("snow", 0), ("ice", 0), ("ice", 1), ("ice", 2), ("ice", 3), ("snow", 5)]}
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


L = lambda line: line * A_                                                    # noqa: E731  a line, in true units


def union(shapes):
    s = None
    for q in shapes:
        s = q if s is None else s | q
    return s


def bil(X, Y, cell, seed=0):
    return S.fnoise(X, Y, cell, seed)


# ===================================================================================== the glass and the room ==
DX, DY, RX, RY = 160.0, 183.0, 149.5, 174.0                                   # the dome: centre and half axes, true units


def dome(X, Y):
    """Distance outside the glass (negative inside)."""
    return np.where(Y > DY, np.abs(X - DX) - RX, E.sd_ell(X, Y, (DX, DY), RX, RY))


def room(P):
    """What is outside, seen through the back of the globe: out of focus, bent, warm below, cold at the window."""
    X, Y = P.X, P.Y
    top = Y / A_ < 200
    m = top
    q = np.hypot((X - 70) / 1.35, (Y - 225) / 1.0)                             # the fire is somewhere down there, to the left
    v = np.clip(1.12 - q / 205, 0, 1) * 0.92 + 0.10 * (bil(X, Y, 60, 3) - 0.5)
    for x0, sl in ((-20, 0.32), (92, 0.22), (206, 0.12), (300, 0.0)):          # beams, bent by the glass
        d = np.abs(X - (x0 + 60) - (Y - 90) * sl - 0.0012 * (Y - 90) ** 2) - 11
        v = v - 0.26 * np.clip(1 - d / 9, 0, 1)
    P.pix(m, "room", np.clip(v, 0, 1), 1.6, touch=False)
    # a window, night outside it, its bars soft
    wx, wy = (X - 86) + 0.0016 * (Y - 86) ** 2, (Y - 92)
    w = np.maximum(np.abs(wx) - 27, np.abs(wy) - 38)
    w = np.where(wy < -18, np.hypot(wx, (wy + 18) * 1.35) - 27, w)
    b = S.bayer(X.shape) - 0.5
    pane = (w + b * 7 < 0) & (np.abs(wx) + b * 3 > 2.6) & (np.abs(wy + 6) + b * 3 > 2.4) & (np.abs(wy - 16) + b * 3 > 2.4)
    P.pix((w + b * 9 < 6) & (w + b * 7 >= 0) & top, "wood", 0.30, touch=False)
    P.pix((w + b * 7 < 0) & ~pane & top, "wood", 0.2, touch=False)
    P.pix(pane & top, "coldr", np.clip(0.75 - wy / 70 - wx / 120, 0, 1), 1.2, touch=False)
    # their tree: a great soft dark shape on the right
    tr = np.abs(X - 246) - (Y - 34) * 0.36
    tr = np.maximum(tr, 30 - Y)
    P.pix((tr + b * 13 + 7 * np.sin(Y / 9) < 0) & top, "green", np.clip(0.26 - (X - 236) / 260, 0, 0.4), 0.9, touch=False)


BOKEH = [(246, 42, 6.5, 0), (232, 72, 8, 1), (262, 80, 9, 2), (243, 101, 7.5, 3), (274, 112, 9.5, 0), (218, 112, 8, 2), (254, 132, 9, 1),
         (284, 142, 8, 3), (226, 145, 9.5, 0), (207, 152, 7, 3), (268, 164, 9, 2), (244, 170, 8, 1)]


def bokeh(P, i0):
    """Lights out of focus are discs, a little brighter at the rim."""
    b = S.bayer(P.X.shape)
    for k, (x, y, r, h) in enumerate(BOKEH):
        d = np.hypot(P.X - x, (P.Y - y)) - r
        m = (d < 0) & ((d > -1.5) | (b < 0.62)) & (P.Y / A_ < 200)
        P.ix[m] = i0 + h * 2 + (k // 2) % 2


def hearth(P, i0, n=6):
    """The fire is out of sight, down on the left; its light on whatever is there, in n steps, none of them where the flakes go."""
    X, Y = P.X, P.Y
    q = np.hypot((X - 34) / 1.5, (Y - 214) / 1.0) + 9 * (bil(X, Y, 34, 21) - 0.5)
    b = S.bayer(X.shape)
    v = np.clip(1.0 - q / 74, 0, 1) * n
    m = (v + b * 1.0 > 1.0) & (Y / A_ < 200) & (P.ix < 96)
    P.ix[m] = (i0 + np.clip(np.floor(v + b - 1), 0, n - 1)).astype(int)[m]


def corners(P):
    """Outside the glass: the chimney breast, oak panels, sharp because nothing bends them; firelight up the left."""
    X, Y = P.X, P.Y
    d = dome(X, Y)
    out = d > 2.0
    gr = S.fnoise(X * 0.5, Y * 5, 9, 5) - 0.5
    lit = np.clip(1.0 - np.hypot(X - 0, (Y - 330) * 0.42) / 170, 0, 1)
    v = 0.26 + 0.34 * lit + 0.30 * gr
    k = np.floor(Y / 34)
    f = Y / 34 - k
    v = np.where(f < 0.05, 0.02, np.where(f < 0.10, v + 0.22, v))
    P.pix(out, "wood", np.clip(v, 0, 1), 0.7)
    # a moulding bent round in each top corner, and a sprig of holly tucked behind the globe
    for s in (-1, 1):
        fr = E.sd_box(X, Y, 160 + s * 160 - 26, -30, 160 + s * 160 + 26, 58)
        m = out & (np.abs(fr) < 3.2)
        P.pix(m, "wood", np.where(fr > 1.2, 0.05, np.where(fr > -1.0, 0.95, 0.5)))
        P.pix(out & (fr < -3.2), "wood", np.clip(v * 0.75, 0, 1), 0.7)
    # the glass: a bright line, a dark one inside it
    side = X < 160
    hi = 0.5 + 0.5 * np.sin(Y / 37 + 1.2) * np.where(side, 1, 0.7)
    P.pix((d <= 2.0) & (d > 0.7), "snow", np.clip(0.62 + 0.3 * hi, 0, 1))
    P.pix((d <= 0.7) & (d > -0.9), "white", np.clip(0.66 + 0.5 * hi, 0, 1))
    P.pix((d <= -0.9) & (d > -2.0), "snow", 0.4)
    P.pix((d <= 3.2) & (d > 2.0), "ink", 0)


def shine(P):
    """Reflections on the FRONT of the glass, over everything: long soft curves."""
    X, Y = P.X, P.Y
    e = dome(X, Y)
    b = S.bayer(X.shape)
    m1 = (e < -7) & (e > -10.5) & (X < 160) & (Y > 60) & (Y < 175) & (b < 0.72)
    m2 = (e < -13) & (e > -14.6) & (X < 160) & (Y > 84) & (Y < 140) & (b < 0.6)
    m3 = (e < -8) & (e > -9.6) & (X > 160) & (Y > 90) & (Y < 150) & (b < 0.5)
    return m1 | m2 | m3


# ============================================================================================ the ground ==
def horizon(X):
    """The line where the hill stops and the room begins."""
    return 166 + 9 * np.cos((X - 160) / 48) * -1 + 5 * np.sin(X / 23.0) - 8 * np.exp(-((X - 160) / 70) ** 2)


BANKS = [(208, 5, 30, 0.6), (270, 6, 41, 2.0), (304, 5, 60, 0.9), (398, 4, 52, 2.6)]   # lines where the ground steps down


def ground(P):
    """Snow at night: blue folds, a lit lip on every step, footprints, and pools of lamplight."""
    X, Y = P.X, P.Y
    y = Y / A_
    d = dome(X, Y)
    m = (y > horizon(X)) & (d < 0) & (y < 606)
    v = 0.40 + 0.36 * (bil(X, Y * 1.7, 46, 11) - 0.5) + 0.10 * np.sin(X / 31 + Y / 47)
    for l, a, w, p in BANKS:
        e = y - (l + a * np.sin(X / w + p) + 0.5 * a * np.sin(X / (w * 0.37) + 2 * p))
        v = v + 0.30 * np.exp(-np.clip(e, 0, 99) / 2.4) * (e > 0) - 0.30 * np.exp(-np.clip(-e, 0, 99) / 6) * (e <= 0) * 1.0
        v = v + 0.16 * np.exp(-np.clip(e, 0, 99) / 14) * (e > 0)
    v = v - 0.22 * np.clip(1 + d / 26, 0, 1)
    e = y - horizon(X)
    v = v + 0.35 * np.exp(-e / 2.2)
    P.pix(m, "ground", np.clip(v, 0.12, 0.86), 0.55, touch=True)
    sp = S.hash2(np.floor(X), np.floor(y), 7) > 0.9965                         # crystals
    P.pix(m & sp, "snow", 1.0)


def pool(P, x, line, rx, ry, k=1.0):
    """Lamplight on snow."""
    X, Y = P.X, P.Y
    q = np.hypot((X - x) / rx, (Y / A_ - line) / ry)
    b = S.bayer(X.shape) - 0.5
    lo, hi = E.RAMP0["snow"], E.RAMP0["snow"] + 5
    on = (P.ix >= lo) & (P.ix <= hi)
    v = np.clip((1 - q) * 1.25 * k, 0, 1)
    P.pix(on & (v + b * 0.22 > 0.16), "pool", np.clip(0.30 + 0.62 * v, 0, 1), 0.9)


def cobbles(P, shape, v0=0.42, seed=2):
    """Setts somebody has swept; the snow lies in the joints and along the edge."""
    X, Y = P.X, P.Y
    d = shape(X, Y / A_)
    j = np.floor(Y / 6.4)
    u = X / 8.2 + 0.5 * (j % 2) + 0.13 * np.sin(j * 1.7)
    i = np.floor(u)
    fx, fy = u - i, Y / 6.4 - j
    joint = (fx < 0.13) | (fy < 0.16)
    n = S.hash2(i, j, seed)
    v = v0 + 0.42 * (n - 0.5) + 0.20 * (fy < 0.42) * (fx < 0.75) - 0.1 * (fy > 0.8)
    edge = d + 5.5 * (S.noise(X, Y, 9, 4) - 0.5) + 3 * (n - 0.5)
    m = (edge < 0) & (dome(X, Y) < -2)
    P.pix(m & ~joint, "wal2", np.clip(v, 0, 1), 0.3)
    P.pix(m & joint, "night", 0.36)
    P.pix(m & (edge > -2.2), "snow", 0.62)
    P.pix(m & joint & (n > 0.62) & (fy < 0.16), "snow", 0.6)


def tracks(P, pts, step=7.0, seed=1):
    """Footprints: pairs, a dark blue hollow and a lit lip."""
    q = curve(tr(pts), 8, False)
    acc, k = 0.0, 0
    for a, b in zip(q, q[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc < ln:
            f = acc / ln
            ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
            s = 1 if k % 2 else -1
            x, y = a[0] + (b[0] - a[0]) * f - uy * 2.4 * s, a[1] + (b[1] - a[1]) * f + ux * 2.0 * s
            P.put(ell(x, y, 1.7, 1.5), "snow", 0.2, under=False)
            P.dot(x, y + 1.7, "snow", 4)
            acc += step
            k += 1
        acc -= ln


# ======================================================================================== toy buildings ==
def snowline(P, pts, r=3.4, seed=1, drip=1.0, rp="cap", v=0.80):
    """Snow lying along a roof line (true units): thick, rounded, bright above and blue below, with a dark line under it."""
    q = curve(pts, 5, False) if len(pts) > 2 else pts
    s = cap(q, r)
    P.put(s, rp, v, 1.1, line="ink", lit=0.42, fall=r * 1.3)
    rng = np.random.default_rng(abs(seed))
    n = max(1, int(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) / 15))
    for _ in range(n):                                                         # lumps
        k = rng.integers(0, len(q) - 1)
        f = rng.random()
        x, y = q[k][0] + (q[k + 1][0] - q[k][0]) * f, q[k][1] + (q[k + 1][1] - q[k][1]) * f
        P.put(ell(x, y + 0.6, r * rng.uniform(1.0, 1.5), r * rng.uniform(0.9, 1.15)), rp, v, 0, lit=0.42, fall=r * 1.3)


def icicles(P, x0, x1, y, seed=1, n=None, long=8.0):
    rng = np.random.default_rng(abs(seed))
    n = n or int((x1 - x0) / 6)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rng.uniform(0.2, 0.8)) / n
        h = rng.uniform(0.35, 1.0) * long
        P.put(poly([(x - 1.5, y), (x + 1.5, y), (x + 0.2, y + h)]), "snow", 0.82, 0.5)
        P.dot(x, y + 1, "wall", 3)


def window(P, x, line, w, h, k=0, arch=False, sill=True, bars=(1, 1)):
    """A lit window: a frame, panes in the window run k, snow on the sill. (x, line): its middle."""
    y = L(line)
    s = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    if arch:
        s = s | ell(x, y - h / 2, w / 2, w / 2 * 1.1)
    P.put(s, "wood", 0.55, 2.4, lit=0.3, name="wn")
    P.put(s, "win%d" % k, lambda X, Y: 0.85 - (Y - y + h / 2) / h * 0.75 + 0.1 * np.sin(X), 0, dith=0.7, name="wn")
    for q in range(1, bars[0] + 1):
        xx = x - w / 2 + w * q / (bars[0] + 1)
        P.put(box(xx - 0.55, y - h, xx + 0.55, y + h), "wood", 0.25, clip="wn")
    for q in range(1, bars[1] + 1):
        yy = y - h / 2 + h * q / (bars[1] + 1)
        P.put(box(x - w, yy - 0.6, x + w, yy + 0.6), "wood", 0.25, clip="wn")
    if sill:
        P.put(cap([(x - w / 2 - 1.5, y + h / 2 + 1.6), (x + w / 2 + 1.5, y + h / 2 + 1.6)], 1.7), "cap", 0.8, 0.8, lit=0.3, fall=2)


def door(P, x, line, w, h, rp="green", v=0.45, wreath=True, arch=False):
    """(x, line): the middle of its foot."""
    y = L(line)
    s = box(x - w / 2, y - h, x + w / 2, y)
    if arch:
        s = s | ell(x, y - h, w / 2, w / 2.2)
    P.put(s, "wal2", 0.75, 3.2, lit=0.3)
    P.put(s, rp, v, 0.9, lit=0.25, fall=3, name="dr")
    for q in (-1, 1):
        for a, b in ((0.10, 0.44), (0.54, 0.90)):
            P.put(box(x + q * w * 0.24 - w * 0.15, y - h * b, x + q * w * 0.24 + w * 0.15, y - h * a), rp, max(0.0, v - 0.3), clip="dr")
    P.dot(x + w * 0.34, y - h * 0.48, "gold", 3)
    if wreath:
        wreath_(P, x, y - h * 0.72, w * 0.26)
    P.put(box(x - w / 2 - 3, y - 1, x + w / 2 + 3, y + 2.4), "wal2", 0.9, 0.9)


def wreath_(P, x, y, r):
    P.put(ell(x, y, r + 1.4) - ell(x, y, max(0.5, r - 1.4)), "green", lambda X, Y: 0.55 + 0.35 * np.sin(X * 2.4) * np.sin(Y * 2.6), 0.8)
    for k in range(4):
        P.dot(x + r * cos(k * TAU / 4 + 0.4), y + r * sin(k * TAU / 4 + 0.4), "red", 2)
    P.put(ell(x - 1.2, y + r + 0.6, 1.3, 0.9) | ell(x + 1.2, y + r + 0.6, 1.3, 0.9), "red", 0.7)


def wall_tex(kind, x0, y0, seed=0):
    """fn(X, Y) -> tone, for a wall."""
    if kind == "brick":
        def fn(X, Y):
            j = np.floor((Y - y0) / 4.0)
            u = (X - x0) / 7.0 + 0.5 * (j % 2)
            i = np.floor(u)
            return np.where(((Y - y0) / 4.0 - j < 0.24) | (u - i < 0.12), 0.16, 0.42 + 0.44 * (S.hash2(i, j, seed) - 0.35) + 0.0 * X)
    elif kind == "stone":
        def fn(X, Y):
            j = np.floor((Y - y0) / 7.0)
            u = (X - x0) / 11.0 + 0.5 * (j % 2) + 0.2 * np.sin(j * 2.1)
            i = np.floor(u)
            f, g = u - i, (Y - y0) / 7.0 - j
            return np.where((g < 0.15) | (f < 0.09), 0.10, 0.50 + 0.36 * (S.hash2(i, j, seed) - 0.5) + 0.16 * (g < 0.36) - 0.12 * (g > 0.84))
    elif kind == "plank":
        def fn(X, Y):
            j = np.floor((Y - y0) / 5.0)
            g = (Y - y0) / 5.0 - j
            return np.where(g < 0.2, 0.12, 0.5 + 0.2 * (S.hash2(j, j * 0, seed) - 0.5) + 0.12 * (g < 0.42) + 0.18 * (S.noise(X * 0.3, Y * 3, 5, seed) - 0.5))
    else:                                                                      # plaster
        def fn(X, Y):
            return 0.62 + 0.25 * (S.noise(X, Y, 9, seed) - 0.5) - 0.004 * (Y - y0)
    return fn


def shingles(x0, y0, seed=0, base=0.42, w=6.0, h=4.6):
    def fn(X, Y):
        j = np.floor((Y - y0) / h)
        u = (X - x0) / w + 0.5 * (j % 2)
        i = np.floor(u)
        f, g = u - i, (Y - y0) / h - j
        return np.where((g > 0.80) | (f < 0.10) & (g > 0.3), 0.04, base + 0.30 * (S.hash2(i, j, seed) - 0.5) + 0.14 * (g < 0.4))
    return fn


def house(P, x0, x1, eaves, base, peak, wall="plaster", wrp="cream", roof="tile", over=5.0, px=None, timber=None, seed=1, shade=0.0, snow=3.6, chimney=None,
          roofv=0.42):
    """A gabled toy house seen from the front. Lines for eaves, base and peak. The roof edges are what the ball meets."""
    ye, yb, yp = L(eaves), L(base), L(peak)
    px = (x0 + x1) / 2 if px is None else px
    if chimney:
        cx, cl = chimney
        P.put(box(cx - 5, L(cl), cx + 5, ye), "brick", wall_tex("brick", cx - 5, L(cl), 3), 1.2, lit=0.35, fall=4)
        P.put(box(cx - 6.4, L(cl) - 2, cx + 6.4, L(cl) + 2.4), "wal2", 0.8, 1.1, lit=0.3)
        for q in (-2.6, 2.6):
            P.put(box(cx + q - 1.6, L(cl) - 6, cx + q + 1.6, L(cl) - 2), "tile", 0.6, 0.9, lit=0.3)
        P.put(cap([(cx - 5.4, L(cl) - 2.2), (cx + 5.4, L(cl) - 2.2)], 1.2), "cap", 0.9)
    body = poly([(x0, ye), (px, yp + 6), (x1, ye), (x1, yb), (x0, yb)])
    tx = wall_tex(wall, x0, ye, seed)
    P.put(body, wrp, lambda X, Y: tx(X, Y) - shade - 0.22 * np.exp(-np.clip(Y - ye + 2, 0, 99) / 5) - 0.12 * (X - x0) / (x1 - x0), 1.3, lit=0.18, fall=5, name="hs")
    if timber:
        for a, b in timber:
            P.put(cap([(a[0], L(a[1])), (b[0], L(b[1]))], 1.7), "wood", 0.30, 0, lit=0.25, clip="hs")
    # the roof as a thick band down either side of the gable, its tiles showing, then the snow on it
    for s, xe in ((-1, x0 - over), (1, x1 + over)):
        yy = ye + (over * (ye - yp) / max(1, abs(px - (x0 if s < 0 else x1))))
        P.put(poly([(px, yp - 1), (xe, yy), (xe - s * 1.5, yy + 5.5), (px, yp + 9)]), roof, shingles(x0, yp, seed, roofv + (0.12 if s < 0 else -0.12)), 1.2, lit=0.2)
        snowline(P, [(px, yp - 2.5), (px + (xe - px) * 0.5, yp + (yy - yp) * 0.5 - 3.0), (xe + s * 0.5, yy - 1.5)], snow, seed + s)
        a, b = sorted((xe, xe - s * 14))
        icicles(P, a + 1, b, yy + 3.5, seed + 5 * s, 3, 7)


def sign(P, x, line, w, h, s, rp="green", v=0.3, trp="gold", tk=3, font=None):
    y = L(line)
    P.put(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 1.5), rp, v, 1.3, lit=0.3, fall=3)
    P.put(box(x - w / 2 + 1.4, y - h / 2 + 1.4, x + w / 2 - 1.4, y + h / 2 - 1.4) - box(x - w / 2 + 2.4, y - h / 2 + 2.4, x + w / 2 - 2.4, y + h / 2 - 2.4), trp, 0.6)
    f = font or E.F5
    n = E.text_mask(s, f).shape
    P.text(x - n[1] // 2, line - n[0] / 2 + 0.5, s, trp, tk, f)


# ------------------------------------------------------------------------------------------ what stands where --
D1, D2 = (96, 206), (96, 442)                                                 # the two displays
LAMPS = [(98, 352), (222, 346), (50, 452)]                                   # the feet of the three street lamps (bumpers)
TREE = (160, 384)                                                             # the foot of the village tree
STEEPLE = (160, 104)


def church(P):
    """St Swithin's: a steeple, a belfry with its bell, a nave with the hymn board for a front."""
    x = 160
    # nave
    ye, yp = L(203), L(172)
    P.put(poly([(92, ye), (x, yp), (228, ye), (228, L(290)), (92, L(290))]), "wal2", lambda X, Y: wall_tex("stone", 92, L(180), 4)(X, Y) - 0.10 * (X > 160) - 0.0010 * (X - 92), 1.4, lit=0.2, name="hs")
    # tower
    P.put(box(137, L(151), 183, L(200)), "wal2", lambda X, Y: wall_tex("stone", 137, L(151), 9)(X, Y) + 0.10 - 0.010 * (X - 137), 1.4, lit=0.3, fall=6)
    P.put(box(150, L(159), 170, L(180)) | ell(x, L(159), 10, 11), "ink2", 0.18, 2.2, line="stone", name="bf")
    P.put(box(150, L(159), 170, L(180)) | ell(x, L(159), 10, 11), "ink2", lambda X, Y: 0.05 + 0.5 * np.clip((Y - L(166)) / 20, 0, 1), 0.8, dith=0.8, name="bf")
    # spire: slates in two faces, a lit one and a dark one
    P.put(poly([(132, L(151)), (x, L(108)), (188, L(151)), (178, L(154)), (142, L(154))]), "slate", lambda X, Y: shingles(132, L(100), 3, 0.62, 7, 5)(X, Y) - 0.32 * (X > x + (Y - L(108)) * 0.10), 1.4, lit=0.16)
    snowline(P, [(x - 1, L(112)), (148, L(132)), (133, L(150))], 2.9, 3)
    snowline(P, [(x + 1, L(112)), (172, L(132)), (187, L(150))], 2.3, 4)
    icicles(P, 134, 186, L(154), 8, 8, 8)
    # the nave's snow, thick enough to roll on
    for s in (-1, 1):
        snowline(P, [(x + s * 24, L(181)), (x + s * 48, L(190)), (x + s * 74, L(203))], 4.4, 12 + s)
        icicles(P, *sorted((x + s * 52, x + s * 76)), L(204) + 1, 30 + s, 4, 8)
    # weathercock on its ball
    P.put(cap([(x, L(108)), (x, L(97))], 0.9), "gold", 0.35, 0.8)
    P.put(ell(x, L(107), 2.4), "gold", 0.7, 0.8, lit=0.3)
    P.put(blob((x - 9, L(93)), (x - 5, L(89)), (x - 1, L(92)), (x + 4, L(91)), (x + 6, L(87)), (x + 9, L(88)), (x + 8, L(92)), (x + 4, L(97)), (x - 3, L(97))), "gold", 0.66, 1.0, lit=0.4, fall=3)
    P.put(poly([(x + 9, L(88.5)), (x + 12, L(90)), (x + 9, L(91))]), "orang", 0.5, 0.6)
    P.put(ell(x + 6.6, L(86.6), 1.7, 1.7) | ell(x + 8.6, L(87), 1.2, 1.4), "red", 0.7, 0.6)
    hymnboard(P)
    # the porch: warm, and open
    P.put(box(140, L(272), 180, L(291)) | ell(x, L(272), 20, 15), "wal2", 0.86, 2.0, lit=0.3, fall=4)
    P.put(box(145, L(273), 175, L(291)) | ell(x, L(273), 15, 11), "win0", lambda X, Y: 0.95 - np.abs(X - x) / 26 - (L(291) - Y) / 60, 1.0, dith=0.8, name="po")
    for s in (-1, 1):                                                          # its doors, folded back
        P.put(poly([(x + s * 15, L(266)), (x + s * 9, L(272)), (x + s * 9, L(291)), (x + s * 15, L(292))]), "red", 0.45 if s < 0 else 0.2, 0.8, clip=None)
    P.put(cap([(136, L(292)), (184, L(292))], 2.2), "wal2", 0.9, 1.0, lit=0.3)
    P.put(cap([(131, L(296)), (189, L(296))], 2.4), "wal2", 0.75, 1.0, lit=0.3)
    snowline(P, [(140, L(266)), (149, L(259.5)), (160, L(257.8)), (171, L(259.5)), (180, L(266))], 2.6, 21)


def candle(P, x, y, k):
    """y: the foot of the wax, true units."""
    P.put(box(x - 1.8, y - 11, x + 1.8, y), "cream", 0.75, 0.8, lit=0.3, fall=2)
    P.put(blob((x - 1.9, y - 14), (x, y - 19.5), (x + 1.9, y - 14), (x, y - 11.6)), "lamp%d" % k, 1.0, 0.6, line="orange")
    P.put(ell(x, y + 0.6, 3.6, 1.4), "gold", 0.55, 0.8, lit=0.4)


def hymnboard(P):
    """The church has no west window: it has the board. A blind arcade of five gothic arches, carved out of the front, and what they
    frame is display 1; each arch keeps a pane of old glass over it, and the piers stand on the plinth."""
    x0, y0, x1, y1 = D1[0], L(D1[1]), D1[0] + 128, L(D1[1] + 48)
    st = wall_tex("stone", 92, L(180), 4)
    P.put(box(x0 - 9, y0 - 8, x1 + 9, y1 + 9), "wal2", lambda X, Y: st(X, Y) + 0.16, 1.3, lit=0.2)
    P.put(box(x0 - 2, y0 - 2, x1 + 2, y1 + 2, 1), "wal2", 0.05, 0)
    P.put(box(x0, y0, x1, y1), "black", 0)
    for s in (-1, 1):                                                          # clustered shafts, base and capital
        for q in (0, 4):
            xx = 160 + s * (66 + q)
            P.put(box(xx - 1.8, y0 - 4, xx + 1.8, y1 + 5), "wal2", 0.92 - 0.2 * (s > 0), 0.7, lit=0.35, fall=2)
        for yy in (y0 - 4, y1 + 5):
            P.put(box(160 + s * 68 - 6, yy - 2, 160 + s * 68 + 6, yy + 2, 1), "wal2", 1.0, 0.9, lit=0.3, fall=2)
        P.put(cap([(160 + s * 63, y0 - 6), (160 + s * 74, y0 - 6)], 1.5), "cap", 0.9)
    P.put(cap([(x0 - 6, y1 + 6), (x1 + 6, y1 + 6)], 2.6), "wal2", 0.85, 1.0, lit=0.35, fall=2.5)
    for k in range(16):                                                        # dog-tooth along the sill
        P.put(poly([(x0 + 1 + 8 * k, y1 + 8), (x0 + 5 + 8 * k, y1 + 4.5), (x0 + 9 + 8 * k, y1 + 8)]), "wal2", 0.25)
    n, w = 8, 16.0
    for k in range(n):                                                         # the heads of the arches, hanging over the top of it
        xc = x0 + w * (k + 0.5)
        P.put((ell(xc - 5, y0 + 1, 12.5, 12.5) & ell(xc + 5, y0 + 1, 12.5, 12.5)) & box(xc - 9, y0 - 12, xc + 9, y0 - 0.5), "win%d" % (k % 3), 0.3, 1.5, line="stone")
        P.put(ell(xc, y0 - 5.4, 2.6), ("red", "blue", "green", "gold")[k % 4], 0.6, 0.6)
        P.put(cap([(xc + w / 2, y0 - 8), (xc + w / 2, y0 - 1)], 0.9), "wal2", 0.95, 0.5) if k < n - 1 else None


def bell(A, dx=0.0):
    """At (160, 166), swung by dx."""
    A.put(blob((-3, -7), (3, -7), (4.6, 0), (7.6, 5.4), (-7.6, 5.4), (-4.6, 0)), "gold", 0.62, 0.9, lit=0.4, fall=4)
    A.put(ell(0.6 - dx, 6.8, 2.0), "gold", 0.35, 0.7)
    A.put(cap([(-7, 4), (7, 4)], 0.7), "gold", 0.95)


def houses(P):
    # left, top: a tall thin one, plum timber
    house(P, 14, 58, 172, 236, 146, "plaster", "cream", "tile", 5, px=33, seed=2, shade=0.28, chimney=(50, 150),
          timber=[((14, 192), (60, 192)), ((36, 160), (36, 192)), ((22, 192), (22, 236)), ((50, 192), (50, 236)), ((22, 236), (36, 206))])
    window(P, 36, 181, 11, 12, 1, sill=True)
    window(P, 30, 207, 10, 15, 0)
    window(P, 46, 207, 10, 15, 2)
    # left, below: brick, squat
    house(P, 14, 50, 232, 266, 210, "brick", "brick", "slate", 5, px=28, seed=5, shade=0.02)
    window(P, 24, 248, 12, 15, 2, arch=True)
    window(P, 42, 248, 9, 14, 1)
    st = wall_tex("stone", 8, L(266), 6)                                       # its garden wall: the gate hangs on the end of it
    P.put(box(8, L(265), 31, L(284)), "wal2", lambda X, Y: st(X, Y) + 0.08, 1.3, lit=0.25)
    P.put(box(27, L(259), 37, L(285), 1), "wal2", lambda X, Y: 0.85 - 0.05 * (X - 27), 1.3, lit=0.35, fall=3)
    snowline(P, [(10, L(264)), (28, L(264))], 2.8, 71)
    P.put(ell(32, L(258), 5.4, 3.4), "cap", 0.9, 1.0, lit=0.4, fall=3)
    # right, top
    house(P, 264, 306, 176, 240, 148, "plank", "tealy", "tile", 5, px=288, seed=8, shade=0.12, chimney=(270, 156), roofv=0.5)
    window(P, 286, 184, 12, 13, 2, arch=True)
    window(P, 275, 209, 11, 15, 1)
    window(P, 296, 209, 10, 15, 0)
    # right, below
    house(P, 272, 306, 236, 292, 214, "plaster", "pinky", "slate", 5, px=294, seed=11, shade=0.42, timber=[((272, 262), (306, 262)), ((290, 236), (290, 262))])
    window(P, 281, 250, 10, 13, 0)
    window(P, 298, 250, 9, 13, 1)
    door(P, 290, 291, 14, 24, "red", 0.5)


def baker(P):
    """Crumb & Daughter: a shop window full of loaves."""
    house(P, 14, 84, 330, 396, 298, "brick", "brick", "slate", 6, px=46, seed=21, chimney=(68, 300))
    window(P, 46, 322, 15, 13, 1, arch=True)
    sign(P, 48, 344, 62, 12, "BAKER", "blue", 0.0)
    # the shop window
    x0, x1, y0, y1 = 18, 62, L(354), L(384)
    P.put(box(x0, y0, x1, y1), "wood", 0.5, 2.2, lit=0.3)
    P.put(box(x0, y0, x1, y1), "win1", lambda X, Y: 0.95 - (Y - y0) / 50, 0, dith=0.7, name="sw")
    P.put(box(x0, L(369), x1, L(370.6)), "wood", 0.4, clip="sw")
    P.put(box(x0, L(383), x1, L(386)), "wood", 0.4)
    for x, y, a, b, rp, v in ((26, 366, 5, 3.6, "orang", 0.45), (37, 366, 4.6, 4, "straw", 0.5), (49, 365.6, 6.4, 3.2, "orang", 0.45), (57, 366.4, 3, 3, "straw", 0.6),
                              (25, 380, 4.4, 5, "red", 0.6), (36, 380.5, 5, 4.4, "wood", 0.55), (48, 380, 4.4, 5, "pinky", 0.6), (57, 380, 3.4, 5, "green", 0.55)):
        P.put(ell(x, L(y), a, b), rp, v, 0.7, lit=0.4, fall=3, clip="sw")
        if y > 370:
            P.put(ell(x, L(y) - b * 0.6, a * 0.7, b * 0.36), "wall", 1.0, clip="sw")
    P.put(cap([(x0 + 14, y0), (x0 + 14, y1)], 0.6) | cap([(x0 + 30, y0), (x0 + 30, y1)], 0.6), "wood", 0.3, clip="sw")
    P.put(cap([(x0 - 2, y1 + 3), (x1 + 2, y1 + 3)], 2.0), "cap", 0.8, 0.8, lit=0.3, fall=2)
    door(P, 73.5, 394, 13, 28, "red", 0.42)


def inn(P):
    """The Wobbling Man. Its door is a scoop."""
    house(P, 236, 306, 324, 392, 290, "plaster", "cream", "tile", 6, px=272, seed=31, shade=0.22, chimney=(296, 292),
          timber=[((236, 344), (306, 344)), ((272, 300), (272, 326)), ((240, 324), (240, 392)), ((302, 324), (302, 392)), ((254, 324), (264, 344)), ((290, 324), (280, 344)), ((270, 344), (270, 392))])
    window(P, 260, 333, 11, 12, 0, sill=False)
    window(P, 285, 333, 11, 12, 1, sill=False)
    # bow window
    window(P, 287, 367, 23, 25, 2, bars=(3, 2))
    # the door: open, and somebody has the fire lit in there
    x, y = 254, L(391)
    s = box(x - 10, y - 24, x + 10, y) | ell(x, y - 24, 10, 8)
    P.put(s, "wood", 0.55, 3.0, lit=0.35)
    P.put(s, "win0", lambda X, Y: 0.35 + 0.65 * np.exp(-np.hypot(X - x - 2, (Y - y + 7) * 0.8) / 9), 0.9, dith=0.7, name="id")
    P.put(ell(x + 3, y - 6, 4, 4.4), "orang", 0.4, clip="id")
    P.put(poly([(x - 10, y - 30), (x - 4.6, y - 26), (x - 4.6, y), (x - 10, y + 1)]), "green", 0.45, 0.7, lit=0.3)
    P.put(cap([(x - 14, y + 1.6), (x + 14, y + 1.6)], 2.2), "wal2", 0.9, 1.0, lit=0.3)


def innsign(A, a=0.0):
    """Hung from (0, 0): a board with a wobbling man on it."""
    A.put(cap([(0, 0), (16, 0)], 1.2), "ink2", 0.9, 0.8)
    old = A.sub(5, 0, a)
    A.put(cap([(-4, 0), (-4, 5)], 0.5) | cap([(4, 0), (4, 5)], 0.5), "wall", 0.4)
    A.put(box(-8.5, 4, 8.5, 24, 2), "red", 0.42, 1.2, lit=0.3, fall=3, name="bd")
    A.put(box(-7, 5.5, 7, 22.5, 1.5) - box(-6, 6.5, 6, 21.5, 1), "gold", 0.7)
    A.put(ell(0, 17, 4, 3.8), "gold", 0.8, 0.5) and A.put(ell(0, 10.6, 2.8), "skin", 0.8, 0.5)
    A.put(ell(-1.2, 10.4, 0.6), "ink", 0) and A.put(ell(1.2, 10.4, 0.6), "ink", 0)
    A.put(cap([(-8, 3.6), (8, 3.6)], 1.5), "cap", 0.9, 0.7)
    A.o = old


def village_tree(P):
    """The tree in the square: five tiers of boughs, each with snow along its hem and a string of lights."""
    x, base = TREE
    yb = L(base)
    P.put(ell(x, yb + 1, 30, 7), "snow", 0.12)
    P.put(box(x - 15, yb - 9, x + 15, yb + 3, 3), "red", 0.42, 1.3, lit=0.35, fall=5, name="tb")
    P.put(box(x - 15, yb - 5.6, x + 15, yb - 2.6), "gold", 0.6, clip="tb")
    P.put(box(x - 4, yb - 16, x + 4, yb - 8), "wood", 0.4, 1.0, lit=0.3)
    tiers = [(30, 37, 27), (47, 32, 26), (63, 26, 24), (77, 20, 21), (89, 13, 20)]       # up from the foot; half width; height
    for k, (u, w, h) in enumerate(tiers):
        y0 = yb - u + 16
        n = 7 - k // 2
        pts = [(x, y0 - h - 6)]
        for q in range(n + 1):                                                 # a scalloped, drooping hem
            f = q / n
            pts.append((x + w - 2 * w * f, y0 + 4 * (1 - abs(2 * f - 1)) - 0.5))
            if q < n:
                g = (q + 0.5) / n
                pts.append((x + w - 2 * w * g, y0 + 4 * (1 - abs(2 * g - 1)) - 5))
        P.put(poly(pts), "green", lambda X, Y: 0.42 - (X - x) / w * 0.22 + 0.5 * (S.noise(X * 1.2 + (Y - y0) * 0.9 * np.sign(X - x), Y * 0.7, 4.2, 6) - 0.5) - 0.18 * np.clip((y0 - h + 10 - Y) / 12, 0, 1), 1.3, dith=0.4, name="tr")
        for q in range(n):                                                     # snow on the ends of the boughs
            g = (q + 0.5) / n
            xx, yy = x + w - 2 * w * g, y0 + 4 * (1 - abs(2 * g - 1)) - 6.5
            P.put(ell(xx, yy, w / n * 0.72, 2.3), "cap", 0.78, 0, lit=0.4, fall=2.5)
    star(P, x, yb - 89 + 16 - 28, 7.5, "star", 1.0)
    return [(x + w * g, (yb - u + 16 + 5 * (1 - abs(g)) - 1) / A_) for u, w, h in tiers for g in np.linspace(-0.86, 0.86, max(3, int(w / 5.2)))]


def star(P, x, y, r, rp="gold", v=0.95):
    P.put(poly([(x + r * (1 if k % 2 == 0 else 0.45) * sin(k * TAU / 10), y - r * (1 if k % 2 == 0 else 0.45) * cos(k * TAU / 10)) for k in range(10)]), rp, v, 1.0, lit=0.3, fall=3)


def lamppost(P, k):
    """A bumper: a stone collar deep in snow, an iron post, a lantern with a hat of snow. Its light is run "lamp"."""
    x, base = LAMPS[k]
    y = L(base)
    P.put(ell(x, y + 1.5, 15, 8), "snow", 0.10)
    P.put(ell(x, y, 11.5, 7.4), "wal2", lambda X, Y: 0.50 + 0.35 * np.sin(np.arctan2(Y - y, X - x) * 5), 1.3, lit=0.3)
    P.put(ell(x, y - 1.2, 9.4, 5.6), "lamp%d" % k, 0.0, 0.9)
    P.put(ell(x, y - 1.6, 6.6, 3.8), "cap", 0.85, 0.8, lit=0.4, fall=4)
    P.put(cap([(x, y - 2), (x, y - 42)], 1.5), "ink2", 0.75, 1.0, lit=0.35, fall=2)
    P.put(ell(x, y - 10, 3, 2), "ink2", 0.8, 0.8) and P.put(cap([(x - 6, y - 38), (x + 6, y - 38)], 1.0), "ink2", 0.8, 0.8)
    yy = y - 50
    b = S.bayer(P.X.shape)
    g = np.hypot(P.X - x, P.Y - yy)
    P.ix[(g < 17) & (np.clip(1 - g / 18, 0, 1) ** 1.3 * 0.95 > b)] = ramp("lamp%d" % k)[0]
    P.put(poly([(x - 5.6, yy - 6.5), (x + 5.6, yy - 6.5), (x + 4, yy + 7), (x - 4, yy + 7)]), "ink2", 0.6, 1.5)
    P.put(poly([(x - 4.6, yy - 5.5), (x + 4.6, yy - 5.5), (x + 3.2, yy + 6), (x - 3.2, yy + 6)]), "lamp%d" % k, 1.0)
    P.put(cap([(x, yy - 6), (x, yy + 6)], 0.4), "ink2", 0.6)
    P.put(poly([(x - 7.4, yy - 6.5), (x, yy - 13), (x + 7.4, yy - 6.5)]), "ink2", 0.7, 1.0)
    P.put(blob((x - 7, yy - 8), (x - 3, yy - 12.5), (x, yy - 14.6), (x + 3, yy - 12.5), (x + 7, yy - 8)), "cap", 0.85, 0.8, lit=0.35, fall=3)


def stall(P):
    """Hot chestnuts, right; the awning over it is a flipper (drawn elsewhere)."""
    P.put(box(274, L(414), 306, L(448)), "wood", wall_tex("plank", 274, L(414), 5), 1.3, lit=0.2)
    P.put(box(277, L(418), 304, L(431)), "win2", 0.6, 1.0, dith=0.6)
    P.put(box(271, L(431), 307, L(434)), "wood", 0.8, 1.2, lit=0.4)
    P.put(ell(284, L(429), 6, 3), "ink2", 0.8, 0.8) and P.put(ell(284, L(427.6), 5, 2), "orang", 0.4)
    for q in (-3, 0, 3):
        P.dot(284 + q, L(427.4), "wood", 1)
    P.put(ell(298, L(427.8), 4, 4), "red", 0.6, 0.8, lit=0.4)
    P.put(cap([(301, L(402)), (301, L(416))], 2.0), "wood", 0.6, 1.0, lit=0.4)
    P.text(281, 437, "HOT", "gold", 3, E.F3)
    P.text(281, 443, "NUTS", "gold", 3, E.F3)


def bandstand(P):
    """Its front is display 2; its roof keeps the snow, and the ball."""
    x = 160
    for q in (102, 218):
        P.put(cap([(q, L(424)), (q, L(440))], 2.0), "wall", 0.7, 1.0, lit=0.3)
    P.put(box(100, L(424), 220, L(440)), "ink2", 0.3, 0)
    P.put(poly([(84, L(425)), (120, L(410)), (200, L(410)), (236, L(425)), (232, L(429)), (88, L(429))]), "red", lambda X, Y: 0.42 + 0.26 * (np.floor((X - x) / (6 + (Y - L(410)) * 0.22)) % 2 > 0), 1.4, lit=0.2)
    snowline(P, [(86, L(423)), (103, L(415)), (122, L(408)), (160, L(405.5)), (198, L(408)), (217, L(415)), (234, L(423))], 4.6, 41)
    icicles(P, 90, 230, L(429), 44, 18, 6)
    # what is between the posts is display 2: the opening of the bandstand itself, footlights along it
    x0, y0, x1, y1 = D2[0], L(D2[1]), D2[0] + 128, L(D2[1] + 48)
    P.put(box(x0 - 3, y0 - 6, x1 + 3, y1 + 2), "ink", 0, 1.0)
    P.put(box(x0, y0, x1, y1), "black", 0)
    for s in (-1, 1):                                                          # turned posts, red and white, all the way down
        xx = 160 + s * 69
        P.put(box(xx - 4, L(427), xx + 4, L(493)), "white", lambda X, Y: 0.95 - 0.10 * (X - xx), 1.2, lit=0.3, fall=3, name="ps")
        for k in range(8):
            yy = L(430) + 11 * k
            P.put(poly([(xx - 6, yy + 5), (xx + 6, yy - 2), (xx + 6, yy + 3.4), (xx - 6, yy + 10.4)]), "red", 0.6 - 0.25 * (s > 0), clip="ps")
        P.put(box(xx - 6, L(490), xx + 6, L(495), 1), "wood", 0.8, 1.0, lit=0.35, fall=3)
        P.put(poly([(xx - s * 4, L(431)), (xx - s * 16, L(431)), (xx - s * 4, L(441))]), "gold", 0.45, 0.9, lit=0.3)
    P.put(box(94, L(430), 226, L(435)), "red", 0.36, 1.0)                       # the valance
    for k in range(13):
        P.put(ell(98 + 10.35 * k, L(436), 5, 5), "red" if k % 2 == 0 else "white", 0.55 if k % 2 == 0 else 0.85, 0.9, lit=0.3, fall=3)
    P.put(box(90, L(491), 230, L(498), 1), "wood", lambda X, Y: 0.62 + 0.3 * (S.noise(X * 0.2, Y * 2, 5, 3) - 0.5), 1.3, lit=0.4, fall=3)
    for k in range(9):                                                         # footlights
        P.put(ell(104 + 14 * k, L(490.6), 3.0, 2.4), "lamp%d" % (k % 3), 1.0, 0.8)
    snowline(P, [(90, L(498)), (160, L(499)), (230, L(498))], 2.6, 61)


def pond_d(X, Y):
    """The ice, a long pond with a wavering shore."""
    y = L(546)
    th = np.arctan2((Y - y) * 2.0, X - 160)
    return E.sd_ell(X, Y, (160, y), 143, 62) + 3.2 * np.sin(th * 5 + 0.6) + 2.0 * np.sin(th * 9 + 2)


def pond(P):
    X, Y = P.X, P.Y
    y = Y / A_
    d = pond_d(X, Y)
    b = S.bayer(X.shape) - 0.5
    ice = (d < 0) & (y < 592)
    P.ice = ice & (d < -4)
    v = 0.52 - (y - 500) / 330 + 0.34 * (S.noise(X * 0.35, Y * 1.6, 16, 9) - 0.5)
    P.pix((d < 5) & (y < 592), "cap", np.clip(0.95 - 0.10 * d, 0, 1), 0.5)
    P.pix(ice, "icef", np.clip(v, 0.12, 0.74), 0.7)
    P.pix(ice & (d > -5), "icef", 0.06)                                        # the shore's shade
    P.pix(ice & (d > -6.2) & (d <= -5), "icef", 0.8)
    # skate marks: big loops
    for (cx, cy, a, c, r) in ((78, 526, 34, 11, 0.2), (244, 524, 40, 11, -0.3), (160, 524, 60, 11, 0), (118, 514, 30, 7, 0.4), (206, 530, 34, 8, 0.2)):
        q = np.abs(E.sd_ell(X + (Y - L(cy)) * r, Y, (cx, L(cy)), a, L(c)))
        P.pix(ice & (d < -7) & (q < 0.6) & (S.noise(X, Y, 14, cx) > 0.36), "icef", 0.82)


def banks(P):
    """The snow that leads the ball to the skis: the two walls of the bottom."""
    for s in (-1, 1):
        x = lambda v: 160 + s * (160 - v)                                      # noqa: E731,B023
        top = [(x(8), L(512)), (x(28), L(518)), (x(56), L(525)), (x(84), L(533)), (x(103), L(543))]
        P.put(blob(*(top + [(x(100), L(556)), (x(88), L(570)), (x(70), L(582)), (x(60), L(600)), (x(8), L(602))])), "ground", lambda X, Y: 0.70 - (Y - L(522)) / 130 + 0.34 * (S.noise(X, Y, 22, 8) - 0.5) - 0.10 * (s > 0), 1.4, lit=0.25, fall=12, dith=0.6)
        for k in range(3):                                                     # bulrushes, frozen in
            xx = x(80 + 5 * k)
            P.put(strand([(xx, L(588 - k)), (xx + 2 * s, L(576 - 2 * k)), (xx + 4 * s, L(566 - 3 * k))], 0.9, 0.5), "straw", 0.3, 0.5)
            P.put(cap([(xx + 3 * s, L(571 - 3 * k)), (xx + 4 * s, L(566 - 3 * k))], 1.5), "wood", 0.5, 0.6)
        snowline(P, [(q[0], q[1] - 1) for q in top], 4.4, 51 + s)


def hole(P):
    """The hole in the ice is the drain."""
    x, y = 160, L(575)
    P.put(ell(x, y, 23, 13), "snow", 0.9, 1.0, lit=0.3, fall=6)
    P.put(ell(x, y + 1, 19.5, 10.4), "icef", 0.1, 0.8)
    P.put(ell(x, y + 2.4, 18, 8.6), "ink", 0)
    P.put(cap([(x - 9, y + 4), (x - 2, y + 5)], 0.5) | cap([(x + 3, y), (x + 9, y + 1)], 0.5), "ice", 0.3)


def foot(P, plate_=True):
    """Turned oak, a brass plate, and the mantelpiece it stands on. The rings bow down in front, as rings do."""
    X, Y = P.X, P.Y
    bow = 7.0 * np.sqrt(np.clip(1 - ((X - 160) / 158) ** 2, 0, 1)) - 7.0
    y = Y / A_ - bow
    gr = S.fnoise(X * 0.10, Y * 2.4 + 6 * np.sin(X / 90), 7, 13) - 0.5
    lit = np.clip(1.05 - np.hypot(X - 20, (Y - L(650)) * 1.4) / 260, 0, 1)
    prof = [(592, 596, 0.95, 0.62), (596, 599, 0.25, 0.10), (599, 604, 0.60, 0.86), (604, 606, 0.34, 0.16), (606, 623, 0.56, 0.40), (623, 627, 0.86, 0.24)]
    edge = {592: 146, 596: 143, 599: 149, 604: 147, 606: 154, 623: 157}
    P.pix((y >= 588.5) & (Y / A_ < 640), "ink", 0)
    m = (y >= 627)                                                             # the mantel: dark, waxed, the foot upside down in it
    P.pix(m, "oak", np.clip(0.66 * lit + 0.42 * gr + 0.16 - 0.30 * np.exp(-(y - 627) / 3.5) + 0.35 * (np.abs(Y / A_ - 637.5) < 0.8), 0, 1), 0.8)
    for a, b, v0, v1 in prof:
        f = np.clip((y - a) / (b - a), 0, 1)
        m = (y >= a) & (y < b) & (np.abs(X - 160) < edge[a])
        shade = 1 - 0.75 * (np.abs(X - 150) / 160) ** 2.6
        P.pix(m, "oak", np.clip(((v0 + (v1 - v0) * f) + 0.34 * gr) * (0.55 + 0.55 * lit) * shade + 0.05, 0, 1), 0.8)
    m = (y >= 588.5) & (y < 592) & (np.abs(X - 160) < 147)
    P.pix(m, "brass", np.clip(0.80 - 0.4 * (y - 589) / 3 - np.abs(X - 130) / 260 + 0.12 * np.sin(X / 7), 0, 1), 0.6)
    P.pix((y >= 587) & (y < 588.5) & (np.abs(X - 160) < 149), "white", 0.7)
    a, b, c, e = 78, L(605.5), 242, L(622.5)
    P.put(box(a, b, c, e, 3), "brass", lambda X_, Y_: 0.62 + 0.2 * np.sin(X_ / 19 + Y_ / 9) - (Y_ - b) / 60, 1.4, lit=0.4, fall=3, name="plate")
    P.put(box(a + 1.6, b + 1.6, c - 1.6, e - 1.6, 2) - box(a + 2.6, b + 2.6, c - 2.6, e - 2.6, 2), "brass", 0.05)
    for x in (a + 5.5, c - 5.5):
        P.put(ell(x, (b + e) / 2, 1.8), "brass", 0.95, 0.7, lit=0.3)
    P.text(160 - 71, 607.6, "DO NOT SHAKE", "oak", 0, E.F5, 2, 2)


# ================================================================================== the people of Lower Wobbling ==
SKINS = {"p": ("skin", 1.0, 0.5), "t": ("skin", 0.5, 0.0), "d": ("dark", 0.35, 0.0)}
WHO = dict(  # coat ramp, tone; hat kind, ramp; skin; hair ramp, tone; extras; size
    vicar=("ink2", 0.75, "bald", None, "p", ("stone", 1.0), ("collar", "specs"), 1.0),
    lady=("plum", 0.5, "bonnet", "pink", "p", ("stone", 1.0), ("bag", "specs"), 0.98),
    boy=("red", 0.66, "bobble", "blue", "p", ("orang", 0.4), ("scarf-gold",), 0.80),
    girl=("teal", 1.0, "bobble", "red", "d", ("ink2", 0.3), ("scarf-red", "plaits"), 0.80),
    baker=("wall", 0.85, "chef", "wall", "t", ("wood", 0.4), ("tash", "apron"), 1.06),
    police=("blue", 0.0, "helmet", "blue", "p", ("wood", 0.5), ("buttons", "tash"), 1.08),
    post=("red", 0.36, "cap", "red", "d", ("ink2", 0.2), ("satchel",), 1.0),
    farmer=("green", 0.66, "flat", "wood", "p", ("orang", 0.3), ("beard", "scarf-red"), 1.04),
    smith=("wood", 0.8, "flat", "ink2", "t", ("ink2", 0.3), ("scarf-gold", "beard"), 1.06),
    ada=("gold", 0.42, "beret", "red", "p", ("wood", 0.2), ("scarf-blue", "bob"), 0.98),
    doctor=("stone", 0.5, "top", "ink2", "d", ("ink2", 0.2), ("scarf-red", "specs"), 1.04),
    nurse=("blue", 0.5, "bonnet", "wall", "t", ("wood", 0.6), ("scarf-red", "bob"), 0.96),
    fisher=("gold", 0.5, "souwester", "gold", "p", ("wall", 0.8), ("beard",), 1.06),
    tot=("orange", 0.0, "bobble", "green", "t", ("ink2", 0.2), ("scarf-gold",), 0.66))


def person(A, who, pose="stand", face_="calm", gaze=(0, 0), arms=None, skates=False, look=1):
    """One of the thirty-one. Origin between the feet. pose: stand, walk, grab (holding on to something at the right, blown off the
    feet to the left), float, hang (arms straight up), sit. face_: calm glad agog shut cross smug."""
    coat, cv, hat, hrp, sk, hair, extra, sc = WHO[who]
    old = A.o
    A.o = (old[0], old[1], old[2] * sc * 1.22, old[3], old[4])
    srp, sv, sd = SKINS[sk]
    glove = ("red", 0.7) if coat not in ("red",) else ("green", 0.7)
    hipy, shy = -9.0, -17.5
    legs = dict(stand=[(-2.6, 0), (2.6, 0)], walk=[(-5, -0.6), (4, 0)], float=[(-7, -1), (7, -3)], hang=[(-2.4, 1.5), (3, 0.5)], sit=[(5, -4), (8, -3)], grab=[(-3.4, 1), (2.6, 2.5)])[pose]
    knees = dict(stand=[(-2.5, -5), (2.5, -5)], walk=[(-3, -5), (4, -5)], float=[(-5, -5), (5, -6)], hang=[(-3, -4), (3.4, -4.4)], sit=[(4, -8.6), (6, -7.4)], grab=[(-4, -4), (3, -3.5)])[pose]
    for (fx, fy), (kx, ky) in zip(legs, knees):
        A.put(strand([(kx * 0.7, hipy + 1), (kx, ky), (fx, fy - 1.5)], 2.1, 1.8), "ink2" if coat != "ink2" else "wal2", 0.55 if coat != "ink2" else 0.3, 0.9)
        A.put(ell(fx + 0.9 * look, fy - 1.0, 2.9, 1.9), "wood", 0.35, 0.8, lit=0.3, fall=2)
        if skates:
            A.put(cap([(fx - 2.6, fy + 1.6), (fx + 4.0, fy + 1.6)], 0.7), "wall", 1.0)
    if "plaits" in extra:
        for s in (-1, 1):
            A.put(strand([(5.4 * s, -21), (7.6 * s, -17), (7.0 * s, -13)], 1.7, 1.1), hair[0], hair[1], 0.8)
            A.put(ell(7.2 * s, -13.6, 1.3), "red", 0.8, 0.5)
    if "bob" in extra:
        A.put(ell(0, -22.4, 7.6, 7.2), hair[0], hair[1], 0.9, lit=0.3, fall=3)
    up = arms or dict(stand=[(-7.4, -10.5), (7.4, -10.5)], walk=[(-8, -11), (8, -13)], float=[(-12, -22), (12, -21)], hang=[(-3.6, -35), (3.6, -35)],
                      sit=[(6, -12), (9, -13)], grab=[(10, -23), (11, -18)])[pose]
    hi = [q[1] < -19 for q in up]

    def armd(k):
        s = -1 if k == 0 else 1
        x, y = up[k]
        sx = 4.8 * s
        mid = ((sx + x) / 2 + 1.6 * s, (shy + 1.5 + y) / 2 + (1.0 if not hi[k] else 0.0))
        if hi[k] and pose == "hang":
            mid = (6.8 * s, -26)
        A.put(strand([(sx, shy + 1.8), mid, (x, y)], 2.4, 1.9), coat, cv * (1.0 if s < 0 else 0.8), 0.95, lit=0.3, fall=2.5)
        A.put(ell(x, y, 2.1), glove[0], glove[1], 0.8, lit=0.3, fall=2)
    for k in (0, 1):
        if hi[k]:
            armd(k)
    A.put(blob((-4.4, shy), (4.4, shy), (6.4, -12), (7.0, -6.0), (0, -4.8), (-7.0, -6.0), (-6.4, -12)), coat, lambda X, Y: cv + 0.10 - 0.028 * X, 1.1, lit=0.32, fall=4, name="ct")
    if "apron" in extra:
        A.put(blob((-3.4, -15), (3.4, -15), (5, -6), (-5, -6)), "snow", 0.8, clip="ct")
    if "buttons" in extra or coat in ("plum", "gold", "green"):
        for yy in (-14, -11, -8):
            A.dot(0.2, yy, "gold", 3)
    if "satchel" in extra:
        A.put(cap([(-4, -17), (5, -8)], 0.7), "wood", 0.7, clip="ct") and A.put(box(3.4, -10, 9, -5, 1), "wood", 0.72, 0.9, lit=0.3, fall=2)
    if "bag" in extra:
        A.put(box(5.4, -9, 10.6, -5, 1), "ink2", 0.6, 0.8, lit=0.3, fall=2) and A.put(ell(8, -9.2, 1.8, 1.8) - ell(8, -9.2, 1.1, 1.1), "gold", 0.5)
    for k in (0, 1):
        if not hi[k]:
            armd(k)
    hy = -22.6
    if "plaits" in extra:
        A.put(ell(0, hy - 0.6, 7.0, 6.8), hair[0], hair[1], 0.9)
    A.put(ell(0, hy, 7.0, 6.6), srp, sv, 0.9, lit=0.22, fall=5, name="hd")
    A.put(blob((2.6, hy - 6), (7, hy - 4), (7, hy + 4), (2, hy + 6.6), (4.4, hy)), srp, sd, clip="hd")
    if "beard" in extra:
        A.put(blob((-6.6, hy), (-3.4, hy + 1.6), (0, hy + 1.0), (3.4, hy + 1.6), (6.6, hy), (5.6, hy + 6), (0, hy + 9), (-5.6, hy + 6)), hair[0], hair[1], 0.8, lit=0.3, fall=4)
    elif hat != "bald" and "bob" not in extra and "plaits" not in extra:
        for s in (-1, 1):
            A.put(ell(6.2 * s, hy - 0.6, 1.4, 2.6), hair[0], hair[1], 0)
    if hat == "bald":
        for s in (-1, 1):
            A.put(ell(6.2 * s, hy + 0.6, 1.9, 3.0), hair[0], hair[1], 0.7)
    A.put(ell(-3.9, hy + 2.4, 1.5, 1.0) | ell(3.7, hy + 2.4, 1.5, 1.0), "pink", 0.0 if sk != "p" else 0.6, clip="hd")
    feat(A, hy, face_, gaze, "beard" in extra, "tash" in extra, "specs" in extra, sk)
    for e in extra:
        if e.startswith("scarf"):
            c = e.split("-")[1]
            A.put(blob((-5.4, -17.6), (0, -16.4), (5.4, -17.6), (5.2, -14.8), (0, -13.6), (-5.2, -14.8)), c, 0.62, 0.8, lit=0.3, fall=2)
            tail = [(-3.6, -15), (-5, -11), (-4.4, -8)] if pose in ("stand", "walk", "sit") else [(-4, -15.4), (-10, -14), (-15, -16.5)]
            A.put(strand(tail, 1.7, 1.5), c, 0.5, 0.8, lit=0.3, fall=2)
    if "collar" in extra:
        A.put(box(-2.4, -17.2, 2.4, -15.4, 0.5), "wall", 1.0, 0.6)
    hatd(A, hat, hrp, hy - (0 if hat in ("bobble", "bonnet") else 1.9 if hat != "chef" else 1.2), pose)
    A.o = old


def feat(A, hy, f, gaze, beard, tash, specs, sk):
    gx, gy = gaze
    if specs:                                                                  # round glasses: two white discs, so that the eyes can be seen
        for s in (-1, 1):
            A.put(ell(2.9 * s, hy - 0.4, 2.6, 2.6), "wall", 0.72, 0.8, line="gold")
    if f in ("agog", "cross"):
        for s in (-1, 1):
            A.put(ell(2.5 * s, hy - 0.6, 2.1, 2.4 if f == "agog" else 1.9), "wall", 1.0, 0.55)
            A.dot(2.5 * s + gx * 0.8 - 0.1, hy - 0.6 + gy * 0.9, "ink", 0)
            A.dot(2.5 * s + gx * 0.8 - 0.1, hy + 0.5 + gy * 0.9, "ink", 0)
            if f == "cross":
                A.put(cap([(0.8 * s, hy - 2.0), (4.4 * s, hy - 3.4)], 0.55), "ink", 0)
            else:
                A.put(cap([(1.6 * s, hy - 4.5), (3.8 * s, hy - 4.1)], 0.45), "ink", 0)
        if f == "agog":
            A.put(ell(0, hy + 3.7, 1.6, 1.9), "red", 0.0, 0.3)
        else:
            A.put(strand([(-2, hy + 4.2), (0, hy + 3.2), (2, hy + 4.2)], 0.5, 0.5), "ink", 0)
    elif f == "shut":
        for s in (-1, 1):
            A.put(strand([(1.0 * s, hy - 0.2), (2.6 * s, hy - 1.4), (4.2 * s, hy - 0.2)], 0.5, 0.5), "ink", 0)
        A.put(blob((-2.6, hy + 2.6), (2.6, hy + 2.6), (0, hy + 5.2)), "red", 0.0, 0.3)
    else:
        for s in (-1, 1):
            A.put(ell(2.5 * s + gx * 0.7, hy - 0.4 + gy * 0.5, 0.95, 1.5), "ink", 0)
            if f == "smug":
                A.put(cap([(1.2 * s, hy - 2.0), (4.0 * s, hy - 2.0)], 0.6), "ink", 0)
        if f == "glad":
            A.put(blob((-2.5, hy + 2.4), (2.5, hy + 2.4), (1.2, hy + 4.6), (-1.2, hy + 4.6)), "red", 0.0, 0.3)
            A.dot(0, hy + 2.8, "wall", 3)
        elif not beard:
            A.put(strand([(-1.6, hy + 2.8), (0, hy + 3.5), (1.6, hy + 2.8)], 0.45, 0.45), "red", 0.0)
    A.put(ell(0.2, hy + 1.3, 1.2, 1.0), "pink", 0.0 if sk == "p" else 0.4)
    if tash:
        A.put(strand([(-3.6, hy + 2.6), (0, hy + 2.0), (3.6, hy + 2.6)], 1.0, 1.0), "wood", 0.2)


def hatd(A, h, rp, hy, pose):
    if h == "bobble":
        A.put(blob((-6.8, hy - 1.8), (-5.6, hy - 6.6), (0, hy - 8.8), (5.6, hy - 6.6), (6.8, hy - 1.8), (0, hy - 3.2)), rp, 0.6, 0.95, lit=0.35, fall=4)
        A.put(strand([(-6.4, hy - 2.6), (0, hy - 4.0), (6.4, hy - 2.6)], 1.5, 1.5), "wall", 0.9, 0.6)
        x, y = (0, hy - 10) if pose in ("stand", "walk", "sit") else (-4, hy - 10)
        A.put(ell(x, y, 2.5), "wall", 0.95, 0.8, lit=0.3, fall=3)
    elif h == "bonnet":
        A.put(blob((-7.4, hy + 1), (-6.6, hy - 5.6), (0, hy - 8.4), (6.6, hy - 5.6), (7.4, hy + 1), (5, hy - 2.6), (0, hy - 4.4), (-5, hy - 2.6)), rp, 0.75, 0.95, lit=0.35, fall=4)
        A.put(ell(4.6, hy - 5, 1.8), "red", 0.8, 0.6)
    elif h == "chef":
        A.put(box(-5.2, hy - 7.6, 5.2, hy - 2.8, 1), rp, 0.9, 0.9, lit=0.3)
        A.put(ell(-3.6, hy - 9.6, 3.6, 3.2) | ell(3.4, hy - 9.6, 3.6, 3.2) | ell(0, hy - 11.4, 3.8, 3.2), rp, 0.95, 0.9, lit=0.35, fall=4)
    elif h == "helmet":
        A.put(blob((-6.4, hy - 2.6), (-5, hy - 9), (0, hy - 12.4), (5, hy - 9), (6.4, hy - 2.6)), rp, 0.35, 0.95, lit=0.5, fall=5)
        A.put(cap([(-7, hy - 2.6), (7, hy - 2.6)], 1.0), "ink2", 0.3, 0.7) and A.put(ell(0, hy - 6.4, 1.6, 1.9), "gold", 0.8, 0.4) and A.put(ell(0, hy - 12.6, 1.2), "gold", 0.6, 0.5)
    elif h in ("cap", "flat"):
        A.put(blob((-6.8, hy - 2.4), (-6, hy - 6.4), (0, hy - 8.0), (6, hy - 6.4), (6.8, hy - 2.4), (0, hy - 3.4)), rp, 0.6, 0.95, lit=0.35, fall=4)
        A.put(cap([(-4.6, hy - 2.2), (5, hy - 2.2)], 1.1), "ink2" if h == "cap" else rp, 0.2, 0.6)
        if h == "cap":
            A.dot(0, hy - 5, "gold", 3), A.dot(-1, hy - 5, "gold", 3)
    elif h == "beret":
        A.put(ell(1.4, hy - 5.6, 7.4, 3.6, 10), rp, 0.62, 0.95, lit=0.35, fall=4) and A.dot(1.4, hy - 9.6, "red", 0)
    elif h == "top":
        A.put(box(-4.6, hy - 14, 4.6, hy - 4, 0.8), rp, 0.6, 0.95, lit=0.4, fall=3) and A.put(box(-4.6, hy - 6.4, 4.6, hy - 4.4), "red", 0.6)
        A.put(cap([(-7, hy - 3.8), (7, hy - 3.8)], 1.1), rp, 0.7, 0.8)
    elif h == "souwester":
        A.put(blob((-9, hy - 1.4), (-5, hy - 5), (0, hy - 9), (5, hy - 5), (9, hy - 1.4), (0, hy - 3.2)), rp, 0.6, 0.95, lit=0.35, fall=4)


def goose(A, alarmed=False):
    A.put(cap([(-1.5, -4), (-2, 0)], 0.7) | cap([(2, -4), (2, 0)], 0.7) | cap([(-2, 0), (0.6, 0)], 0.7) | cap([(2, 0), (4.6, 0)], 0.7), "orange", 0, 0.5)
    A.put(blob((-10, -10), (-3, -11), (5, -10), (7, -6), (2, -2.6), (-5, -3)), "wall", 0.95, 1.1, lit=0.35, fall=5)
    A.put(blob((-6, -8.6), (0, -9), (2, -6), (-3, -4.6)), "wall", 0.66)
    A.put(strand([(5, -8), (8, -13), (7, -19)] if not alarmed else [(4, -8), (6, -15), (5, -23)], 2.3, 1.7), "wall", 0.95, 1.0, lit=0.3, fall=3)
    y = -20 if not alarmed else -24
    A.put(ell(7.4, y, 3.0, 2.6), "wall", 1.0, 1.0)
    A.put(poly([(9.6, y - 1), (14, y + 0.4), (9.6, y + 1.8)]) if not alarmed else poly([(9.6, y - 1), (14, y - 3), (11, y), (14, y + 2.6), (9.6, y + 1.6)]), "orange", 0, 0.6)
    A.dot(8, y - 0.6, "ink", 0)


def dog(A, pose="stand"):
    """The inn's terrier."""
    for x in (-5, -3, 3, 5):
        A.put(cap([(x, -5), (x + (2 if pose == "fly" and x > 0 else -2 if pose == "fly" else 0), -0.6)], 1.2), "wall", 0.8, 0.7)
    A.put(strand([(-6, -8), (-10, -13)], 1.2, 0.8), "wall", 0.9, 0.7)
    A.put(ell(0, -7, 7.4, 3.8), "wall", 0.92, 1.0, lit=0.3, fall=3, name="db") and A.put(ell(-2, -8, 3, 3), "wood", 0.7, clip="db")
    A.put(ell(7, -12, 4.2, 3.8), "wall", 0.95, 0.9, lit=0.3, fall=3, name="dh") and A.put(ell(5, -13.4, 2.6, 2.6), "wood", 0.7, clip="dh")
    A.put(ell(10.4, -10.6, 2.6, 2.0), "wall", 0.9, 0.7) and A.put(ell(12.4, -11.4, 1.0), "ink", 0)
    A.put(blob((3, -15.6), (5.4, -15), (4, -10)), "wood", 0.5, 0.7) and A.dot(8, -12.8, "ink", 0)


def fishing(A, face_="calm", gaze=(-0.8, 0.8)):
    """Old Perch, on his box, with a hole in the ice and all the time in the world. Origin: his seat on the ice."""
    A.put(box(-7, -9, 8, 0, 1), "wood", 0.72, 1.1, lit=0.3, fall=3) and A.put(box(-7, -5.4, 8, -4.2), "wood", 0.3)
    o = A.sub(0.5, -5.4, 0, 1.0, True)
    person(A, "fisher", "sit", face_, (-gaze[0], gaze[1]), arms=[(5, -11), (8, -12.4)])
    A.o = o
    A.put(strand([(-8, -21), (-22, -33), (-34, -36)], 0.9, 0.5), "wood", 0.8, 0.5)
    A.put(cap([(-34, -36), (-34, -4)], 0.35), "wall", 0.9)


# ================================================================================================== the Duchess ==
def streaks(X, Y, cx, cy, n=46, long=0.10, seed=3, twist=0.0):
    """Fur that grows away from a place: fine lines along the radius, 0..1."""
    th = np.arctan2(Y - cy, X - cx)
    r = np.hypot(X - cx, Y - cy)
    u = (th + twist * r / 100) * n / TAU * 3.0
    a = S.noise(u * 1.0 + 200, r * long, 1.0, seed)
    b = S.noise(u * 0.45 + 90, r * long * 0.7, 1.0, seed + 5)
    return 0.6 * a + 0.4 * b


def ragged(d, X, Y, cx, cy, n=60, amp=5.0, seed=1):
    """An edge broken into tufts."""
    th = np.arctan2(Y - cy, X - cx) * n / TAU
    k = np.floor(th)
    f = th - k
    return d - amp * (0.5 + 0.8 * S.hash2(k, k * 0, seed)) * (1 - np.abs(2 * f - 0.8 - 0.4 * S.hash2(k, k * 0 + 3, seed))) + amp * 0.35


def fur(A, m, v, warm=None, dith=0.8, rp="furt"):
    """Paint fur of tone v where m; warm 0..1: how much of it the fire has."""
    A.pix(m, rp, np.clip(v, 0, 1), dith)
    if warm is not None:
        w = m & (warm > S.bayer(m.shape))
        A.pix(w, "furh", np.clip(v * 1.02, 0, 1), dith)


IRIS_B = [0.13, 0.24, 0.35, 0.46, 0.57, 0.68, 0.79, 0.90]                     # the pupil's rings, as shares of its widest


def cat_iris(A, X, Y, c, rx, ry, pw, ph, idx, run=None, slit=0.4, inside=None):
    """An iris at c, radii rx, ry; its pupil at widest pw x ph. run: first index of the pupil's rings (2 tones each); without a run
    the pupil is drawn open by `slit` 0..1."""
    x, y = X - c[0], Y - c[1]
    q = np.hypot(x / rx, y / ry)
    m = (q < 1) if inside is None else inside
    th = np.arctan2(y * rx / ry, x)
    fib = 0.55 * S.noise(th * 17 + 60, q * 3.0, 1.0, 5) + 0.45 * S.noise(th * 37 + 90, q * 5, 1.0, 9)
    v = 0.86 - 0.50 * q ** 2.6 + 0.42 * (fib - 0.5) + 0.12 * np.clip(y / ry, -1, 1)
    v = v - 0.55 * np.clip((q - 0.90) / 0.10, 0, 1)
    A.pix(m, "irisd", np.clip(v, 0, 1), 0.7)
    # the pupil: a slit that opens. ring k: |x| under a_k at that height
    lens = np.sqrt(np.clip(1 - (y / ph) ** 2, 0, 1))

    def half_w(f):
        return pw * f * lens ** (1.0 + 0.55 * (1 - f)) + 0.0
    if run is None:
        A.pix(m & (np.abs(x) < np.maximum(1.0 * (lens > 0.2), half_w(slit))), "ink2", 0.0)
        return
    b = S.bayer(X.shape)
    tone = (v + 0.30 * (b - 0.5) > 0.60).astype(int)
    band = np.full(X.shape, -1)
    for k in range(len(IRIS_B) - 1, -1, -1):
        band = np.where(np.abs(x) < half_w(IRIS_B[k]), k, band)
    A.pix(m & (np.abs(x) < half_w(0.13)), "ink", 0)
    A.ix[m & (band > 0)] = (run + (band - 1) * 2 + tone)[m & (band > 0)]


def pupil_frames(opens, tones=((34, 104, 52), (166, 214, 70))):
    """opens: a list of how many rings (0..7) are black."""
    out = []
    for o in opens:
        row = []
        for k in range(7):
            b = min(1.0, max(0.0, o - k))
            row += [tuple(K.lerp(c, E.TABLE[1], b)) for c in tones]
        out.append(row)
    return out


EYE_S = 0.80                                                                  # how much of the sky it takes


def the_eye(A, run, lid=0.0):
    """She has seen that. One eye, all of the sky. lid 0..1: how far the upper lid has come down."""
    A.at(160 - 160 * EYE_S, (100 - 98 * EYE_S) / A_, EYE_S)
    X, Y = (A.X - A.o[0]) / EYE_S, (A.Y - A.o[1]) / EYE_S
    c = (160.0, 98.0)
    x, y = X - c[0], Y - c[1]
    tilt = -0.10                                                              # the outer corner (left) rides higher
    yy = y - x * tilt
    f = np.clip(1 - (x / 134) ** 2, 0, None)
    top = -86 * (1 - lid) * f ** 0.62 + 40 * lid * f ** 0.7
    bot = 78 * f ** 0.72
    inside = (yy > top) & (yy < bot) & (np.abs(x) < 134)
    gap = np.where(np.abs(x) < 134, np.minimum(yy - top, bot - yy), -np.hypot(np.abs(x) - 134, yy) * 1.0)
    gap = np.where(gap < 0, np.maximum(gap, -np.hypot(x / 1.35, yy) * 9), gap)
    e = -np.minimum(np.abs(np.hypot(x / 134, yy / np.where(yy < 0, 86, 78)) - 1) * 80, 99)                    # outside: how far
    out_ = np.where(inside, 0, -e)
    # fur: out from the eye, up over the brow, down the cheek toward the nose at the right
    st = 0.55 * streaks(X, Y, 168, 104, 120, 0.05, 3, 0.25) + 0.45 * streaks(X, Y, 168, 104, 50, 0.04, 8, 0.25)
    sh = 0.80 + 0.95 * (st - 0.5) - 0.30 * np.exp(-out_ / 15) - 0.16 * np.clip((X - 170) / 150, 0, 1) - 0.12 * np.clip((60 - Y) / 60, 0, 1)
    fold = np.abs(np.hypot(x / 134, (yy + 4) / 86) - 1.23) * 70                # the crease above the lid
    sh = np.where(yy < 10, sh - 0.24 * np.exp(-(fold / 5) ** 2), sh)
    warm = np.clip(0.95 - np.hypot((X - 10) / 1.2, Y - 235) / 160, 0, 0.75) * 0.9
    fur(A, np.ones(X.shape, bool), sh, warm, 0.45, "fure")
    # the rim: dark, wet, pink inside at the inner corner
    A.pix(~inside & (out_ < 9.5), "ink2", np.where(out_ < 5.5, 0.3, 0.75), 0.9)
    A.pix(~inside & (out_ < 5.0) & (yy > -30), "pinky", np.clip(0.25 + 0.25 * (yy > 20), 0, 1), 0.6)
    A.pix(~inside & (out_ < 1.8), "ink", 0)
    A.pix(inside, "ink2", 0.35)
    q = np.hypot(x / 119, y / 97)
    cat_iris(A, X, Y, c, 119, 97, 78, 90, 0, run, inside=inside & (q < 1))
    A.pix(inside & (q >= 1) & (q < 1.035), "ink", 0)
    A.pix(inside & (q >= 1.035), "pinky", np.where(x > 0, np.clip(0.62 - (q - 1) * 3, 0.0, 1), 0.0), 0.8)
    # the lid's shade on the ball of the eye
    b = S.bayer(X.shape)
    d = yy - top
    m = inside & (d < 20) & (np.clip(1 - d / 20, 0, 1) ** 1.2 * 0.95 > b)
    A.pix(m, "ink", 0)
    # what is in it: the window, the fire, and a small round village
    for i in (0, 1):
        for j in (0, 1):
            A.put(poly([(112 + 15 * i, 46 + 17 * j), (125 + 15 * i, 43 + 17 * j), (125.5 + 15 * i, 58 + 17 * j), (112.5 + 15 * i, 61 + 17 * j)]), "fur", 1.0 if j == 0 else 0.67)
    A.put(blob((196, 150), (206, 138), (214, 126), (217, 134), (211, 148), (201, 158)), "furw", 0.0) and A.put(blob((200, 150), (208, 141), (213, 132), (213, 138), (208, 148)), "furw", 1.0)


def duchess(A, lid=0.45, gaze=(0.0, 0.0), slit=0.35, mood_="haughty", run=None):
    """Her whole face, 230 across: a long-haired white cat who has never once been told no. Origin: the bridge of her nose."""
    ox, oy, sc = A.o[:3]
    X, Y = (A.X - ox) / sc, (A.Y - oy) / sc
    st = streaks(X, Y, 0, 14, 70, 0.075, 7)
    lightx = np.clip(0.5 - X / 240, 0, 1)
    warm0 = np.clip((-X + Y * 0.6 - 10) / 170, 0, 0.7)
    # ruff, behind everything
    d = ragged(E.sd_ell(X, Y, (0, 86), 128, 66), X, Y, 0, 60, 44, 11, 4)
    A.pix(d < 1.6, "ink", 0)
    fur(A, d < 0, 0.44 + 0.5 * (streaks(X, Y, 0, 10, 50, 0.05, 2) - 0.5) + 0.12 * lightx, warm0)
    collar(A)
    # ears
    for s in (-1, 1):
        e = E.sd_poly(X, Y, curve([(s * 38, -58), (s * 62, -98), (s * 80, -112), (s * 92, -92), (s * 97, -44), (s * 84, -26)], 5))
        A.pix(e < 1.8, "ink", 0)
        fur(A, e < 0, 0.62 + 0.4 * (st - 0.5) - 0.18 * (s > 0), warm0 * 0.7)
        i = E.sd_poly(X, Y, curve([(s * 52, -58), (s * 68, -88), (s * 79, -99), (s * 86, -84), (s * 87, -46), (s * 74, -36)], 5))
        A.pix(i < 0, "pinky", np.clip(0.52 - 0.012 * i * 0 - 0.012 * (Y + 100) * 0.4 + 0.12 * (s < 0), 0, 1), 0.7)
        for k in range(6):                                                     # tufts across the ear
            A.put(strand([(s * (46 + 5 * k), -36 - 2 * k), (s * (54 + 5 * k), -58 - 3 * k), (s * (66 + 4 * k), -76 + 3 * k)], 2.6, 0.5), "furt", 0.92 - 0.05 * (k % 2) - 0.15 * (s > 0), 0)
    # the head: broad, cheeks out to here
    d = np.minimum(E.sd_ell(X, Y, (0, -10), 100, 72), np.minimum(E.sd_ell(X, Y, (-66, 26), 60, 46), E.sd_ell(X, Y, (66, 26), 60, 46)))
    d = np.where(Y > -30, ragged(d, X, Y, 0, 6, 62, 9, 6), ragged(d, X, Y, 0, 6, 70, 3.0, 6))
    v = 0.86 + 0.40 * (st - 0.5) - 0.34 * np.exp(d / 13.0) - 0.20 * np.clip(X / 110, 0, 1) - 0.12 * np.clip(-(Y + 40) / 50, 0, 1)
    v = v - 0.20 * np.exp(-((np.abs(X) - 26 - 0.10 * (Y + 60)) / 7) ** 2) * (Y < -28) * (Y > -74)            # the brow's two furrows
    A.pix((d < 1.8) & (d >= 0) & (Y < 20), "ink", 0)
    A.pix((d < 2.2) & (d >= 0) & (Y >= 20), "fur", 0.0)
    fur(A, d < 0, v, warm0 * np.clip(-d / 4, 0.3, 1))
    # eyes
    for s in (-1, 1):
        cx, cy = s * 45, -8
        x, y = (X - cx) * s, Y - cy                                            # x grows outward
        yy = y + 0.20 * x
        f = np.clip(1 - (x / 32) ** 2, 0, None)
        top, bot = -23 * f ** 0.6 * (1 - lid) + 13 * lid * f ** 0.6, 19 * f ** 0.7
        ins = (yy > top) & (yy < bot) & (np.abs(x) < 32)
        full = (yy > -23 * f ** 0.6) & (yy < 19 * f ** 0.7) & (np.abs(x) < 32)
        grow = np.zeros(X.shape, bool)
        for k in range(1, 5):                                                  # her eyeliner is her own
            for ax in (0, 1):
                for w in (-k, k):
                    grow |= np.roll(full, w, ax)
        A.pix(grow & ~full & (d < 0), "ink2", 0.45)
        A.pix(full & ~ins, "furt", np.clip(0.55 - 0.02 * (yy - top) + 0.3 * (st - 0.5), 0.2, 1), 0.7)          # the lid
        A.pix(ins, "ink2", 0.0)
        gx, gy = gaze[0] * 9 * s, gaze[1] * 5
        qi = np.hypot((x - gx) / 25, (y - gy) / 23)
        cat_iris(A, (X - cx) * s + 500, Y, (500 + gx, cy + gy), 25, 23, 17, 21, 0, None, slit, ins & (qi < 1))
        d2 = yy - top
        A.pix(ins & (d2 < 2.6), "ink", 0)
        A.pix(ins & (d2 < 6) & (S.bayer(X.shape) < 0.5), "ink", 0)
        edge = full & ~ins & (np.abs(yy - top) < 2.4)
        A.pix(edge, "ink", 0)
        A.put(ell(cx - 8 + gaze[0] * 9, cy - 5 + lid * 8 + gaze[1] * 5, 4.2, 4.6), "wall", 1.0, clip=None) if lid < 0.75 else None
        A.put(ell(cx + 7 + gaze[0] * 9, cy + 9 + gaze[1] * 5, 2.2, 2.0), "gold", 0.8) if lid < 0.75 else None
        A.pix((np.hypot(x + 33, yy - 3) < 4.5), "pinky", 0.33)                 # the inner corner
    # bridge and nose
    A.pix((np.abs(X) < 10 + 0.05 * (Y + 20)) & (Y > -34) & (Y < 26) & (d < 0) & (S.bayer(X.shape) < 0.30), "furt", 0.6)
    A.put(ell(-20, 42, 25, 19), "furt", 0.95, 0, lit=0.28, fall=14, dith=0.8) and A.put(ell(20, 42, 25, 19), "furt", 0.80, 0, lit=0.28, fall=14, dith=0.8)
    A.put(blob((-14, 62), (0, 57), (14, 62), (10, 73), (0, 76), (-10, 73)), "furt", 0.78, 0, lit=0.3, fall=8, dith=0.8)
    if mood_ == "haughty":
        A.put(strand([(-30, 58), (-20, 62), (-7, 60), (0, 50)], 1.2, 1.2), "ink", 0) and A.put(strand([(30, 58), (20, 62), (7, 60), (0, 50)], 1.2, 1.2), "ink", 0)
    else:                                                                      # she likes the bell
        A.put(strand([(-34, 50), (-24, 60), (-8, 61), (0, 50)], 1.2, 1.2), "ink", 0) and A.put(strand([(34, 50), (24, 60), (8, 61), (0, 50)], 1.2, 1.2), "ink", 0)
    A.put(cap([(0, 38), (0, 52)], 1.0), "ink", 0)
    A.put(blob((-13, 24), (0, 21), (13, 24), (9, 33), (0, 39), (-9, 33)), "pinky", 0.42, 1.5, lit=0.45, fall=6, dith=0.5)
    A.put(ell(-5, 32, 2.2, 1.4, 20) | ell(5, 32, 2.2, 1.4, -20), "red", 0.0) and A.put(ell(-4, 25.4, 3.4, 1.3), "pinky", 1.0)
    for s in (-1, 1):
        for k, (px, py) in enumerate(((24, 38), (31, 43), (26, 47), (35, 36), (18, 44))):
            A.put(ell(s * px, py, 1.1), "fur", 0.0)
        for k, (y0, y1, y2, ln) in enumerate(((34, 18, 16, 112), (40, 34, 42, 120), (45, 50, 66, 108), (30, 6, -8, 92))):
            A.put(strand([(s * 30, y0), (s * 72, y1), (s * ln, y2)], 1.7, 1.0, 8), "wall", 1.0, 0.9, line="fur")
        for k in range(2):
            A.put(strand([(s * (36 + 9 * k), -36), (s * (44 + 12 * k), -62), (s * (62 + 16 * k), -84)], 1.5, 0.9, 8), "wall", 1.0, 0.9, line="fur")


def collar(A):
    """Velvet, a gold bell, and a crown on the tag. She is a Duchess."""
    A.put(strand([(-92, 74), (-62, 93), (-30, 105), (0, 109), (30, 105), (62, 93), (92, 74)], 7.0, 7.0), "red", 0.4, 1.4, lit=0.35, fall=5)
    for k in range(7):
        A.put(ell(-66 + 22 * k, 92 + 17 * (1 - ((k - 3) / 3.0) ** 2), 2.4), "wall", 1.0, 0.6)
    A.put(ell(0, 122, 11, 11), "gold", 0.6, 1.4, lit=0.45, fall=8) and A.put(cap([(-10, 121), (10, 121)], 1.0), "gold", 0.1) and A.put(ell(0, 128, 2.2) | box(-0.8, 128, 0.8, 133), "ink", 0)
    A.put(ell(-4, 116, 3, 2), "gold", 1.0)


def paw(A, claws=0.0):
    """Pressed to the glass, from where you are: toes, beans and all. Origin: the middle of the big pad. Common colours only."""
    ox, oy = A.o[0], A.o[1]
    X, Y = A.X - ox, A.Y - oy
    toes = [(-47, -34, 23, 27, -24), (-17, -58, 24, 29, -7), (18, -57, 24, 29, 8), (48, -31, 22, 26, 26)]
    # the arm, up and away to the right
    ax = np.array([(10, 20), (40, -14), (82, -70), (150, -150)], float)
    da, s_, *_ = along(X, Y, ax)
    da = da - (47 + 0.06 * s_)
    d = np.minimum(E.sd_ell(X, Y, (0, 6), 60, 46), da)
    dt = [None] * 4
    for k, (tx, ty, a, b, r) in enumerate(toes):
        c, s = cos(math.radians(r)), sin(math.radians(r))
        dt[k] = E.sd_ell((X - tx) * c + (Y - ty) * s, -(X - tx) * s + (Y - ty) * c, (0, 0), a, b)
    allp = np.minimum(d, np.minimum.reduce(dt))
    A.pix(allp < 2.0, "ink", 0)
    st = streaks(X, Y, -6, 40, 60, 0.07, 5)
    warm = np.clip((-X - 0.2 * Y - 20) / 100, 0, 0.6)

    def furc(m, v):
        A.pix(m, "furp", np.clip(v, 0, 1), 0.7)
        A.pix(m & (warm * (v > 0.5) > S.bayer(m.shape)), "furpw", np.clip(v, 0, 1), 0.7)
    q_ = da + 47 + 0.06 * s_                                                   # across the arm
    sg = np.where((X + 60) * 0.7 - Y * 0.7 > 0, 1, 1)
    fa = 0.5 * S.noise((X * 0.72 + Y * 0.70) / 2.4, s_ / 26, 1.0, 4) + 0.5 * S.noise((X * 0.72 + Y * 0.70) / 6.0, s_ / 40, 1.0, 6)
    k_ = np.clip((s_ - 30) / 40, 0, 1) * sg
    st = st * (1 - k_) + (fa * 1.3 - 0.15) * k_
    del q_
    furc(d < 0, 0.80 + 0.46 * (st - 0.5) - 0.32 * np.exp(np.clip(d, -99, 0) / 9) - 0.10 * np.clip((X - 20) / 90, 0, 1) - 0.12 * np.clip((s_ - 60) / 140, 0, 1))
    for k, (tx, ty, a, b, r) in enumerate(toes):
        A.pix((dt[k] < 1.5) & (dt[k] >= 0) & (allp < 2), "ink", 0)
        u = streaks(X, Y, tx, ty + 6, 30, 0.10, 11 + k)
        furc(dt[k] < 0, 0.92 + 0.30 * (u - 0.5) - 0.42 * np.exp(dt[k] / 6.0) - 0.05 * k)
    if claws:
        for k, (tx, ty, a, b, r) in enumerate(toes):
            o = A.sub(tx, ty, r)
            A.put(blob((-2.4, -b + 7), (2.4, -b + 7), (1.6, -b - 5 * claws), (0, -b - 11 * claws)), "cream", 0.9, 1.0, lit=0.3, fall=2)
            A.o = o
    # beans, squashed flat: pale where the glass presses, a wet rim of light
    for tx, ty, a, b, r in toes:
        o = A.sub(tx, ty, r)
        A.put(blob((-9, -6), (0, -14), (9, -6), (10, 6), (0, 12), (-10, 6)), "pinkp", 0.52, 1.6, line="plum", lit=0.34, fall=7, dith=0.5)
        A.put(ell(0, -1, 5.6, 6.6), "pinkp", 0.75) and A.put(strand([(-6, -7), (-3, -10.6), (1, -11.4)], 1.2, 0.7), "wall", 1.0)
        A.o = o
    big = blob((-26, 14), (-30, 2), (-22, -10), (-10, -15), (0, -21), (10, -15), (22, -10), (30, 2), (26, 14), (13, 13), (0, 18), (-13, 13))
    A.put(big, "pinkp", 0.52, 1.8, line="plum", lit=0.34, fall=10, dith=0.5)
    A.put(blob((-17, 6), (-15, -3), (0, -11), (15, -3), (17, 6), (0, 8)), "pinkp", 0.75)
    A.put(strand([(-22, -3), (-15, -9), (-6, -13)], 1.6, 0.8), "wall", 1.0)


# ============================================================================================== Santa, and his sleigh ==
def reindeer(A, k=0, red=False):
    """Pressed tin, and somebody's idea of a reindeer: jointed at the hip, rivets, a painted eye. Faces right."""
    for x, a in ((-8, 14 - 26 * k), (-4, -16 + 26 * k), (8, -20 + 26 * k), (11, 16 - 26 * k)):
        o = A.sub(x, -2, a)
        A.put(strand([(0, 0), (1.4, 6), (0, 12)], 2.0, 1.2), "wood", 0.60 if x in (-8, 8) else 0.38, 0.9, lit=0.3, fall=2) and A.put(box(-1.7, 11, 1.7, 13.6, 0.5), "ink", 0)
        A.o = o
    A.put(blob((-12, -8), (-4, -9), (8, -9), (12, -6), (11, 1), (3, 1), (-8, 2), (-13, -2)), "wood", 0.70, 1.1, lit=0.4, fall=5, name="rb")
    A.put(blob((-7, -10), (5, -10), (4, -3), (-6, -2.6)), "green", 0.55, 0.0, clip="rb") and A.put(cap([(-7, -3), (4.4, -3.4)], 0.7), "gold", 0.8, clip="rb")
    A.put(ell(-8, -3, 1.0) | ell(8, -4, 1.0), "gold", 0.9, 0.3)
    A.put(ell(-13, -7, 2.4, 1.8, 30), "wall", 0.9, 0.7)
    A.put(taper((9, -6), (14, -16), 4.0, 2.8), "wood", 0.74, 1.0, lit=0.35, fall=4) and A.put(strand([(8, -11), (12, -9.6), (15, -10.6)], 1.2, 1.2), "red", 0.6, 0.6)
    for q in ((0, 0), (-3, 1.5)):                                              # antlers
        A.put(strand([(13 + q[0], -20 + q[1]), (11 + q[0], -26), (14 + q[0], -31)], 1.0, 0.7) | strand([(11.4 + q[0], -25), (7.6 + q[0], -28)], 0.8, 0.6) | strand([(12 + q[0], -28), (17 + q[0], -28)], 0.8, 0.6), "gold", 0.45, 0.8)
    A.put(blob((10.4, -21), (15, -21.6), (20, -18), (24, -15.4), (22.6, -12.4), (16, -12.4), (11, -15)), "wood", 0.80, 1.0, lit=0.35, fall=4)
    A.put(ell(9.6, -20.6, 2.8, 1.4, 24), "wood", 0.5, 0.7)
    A.put(ell(23.4, -14.8, 2.2, 2.0), "red" if red else "ink2", 0.85 if red else 0.2, 0.7, lit=0.4, fall=2)
    A.put(ell(16.6, -18, 1.7, 1.9), "wall", 1.0, 0.5) and A.dot(17.2, -17.8, "ink", 0)


def santa(A, face_="jolly"):
    """Him, sitting down, facing right-ish. Origin: the seat."""
    A.put(blob((-10, -14), (-4, -20), (5, -20), (11, -13), (13, -2), (9, 4), (-9, 4), (-13, -2)), "red", 0.60, 1.2, lit=0.35, fall=7)
    A.put(cap([(1, -16), (2, 3)], 1.9), "wall", 0.95, 0.5) and A.put(cap([(-12, -3), (12, -3)], 2.0), "ink2", 0.3, 0.6) and A.put(box(-1, -5, 5, -1, 0.6), "gold", 0.8, 0.6)
    A.put(ell(0, -27, 8.6, 8.4), "skin", 1.0, 1.0, lit=0.25, fall=6, name="sh") and A.put(blob((4, -34), (10, -31), (9, -22), (4, -21)), "skin", 0.5, clip="sh")
    A.put(blob((-9.6, -29), (-6, -24.6), (0, -25.6), (6, -24.6), (9.6, -29), (10, -20), (5, -13), (0, -9.6), (-5, -13), (-10, -20)), "wall", 0.96, 1.0, lit=0.4, fall=7)
    A.put(strand([(-6.6, -22.4), (-3, -24.4), (0, -23.4), (3, -24.4), (6.6, -22.4)], 1.9, 1.9), "wall", 1.0, 0.7, line="wall") and A.put(ell(0.6, -25.6, 2.3, 1.9), "red", 0.95, 0.6, lit=0.3)
    A.put(ell(-5.6, -25.4, 2.0, 1.3) | ell(6, -25.4, 2.0, 1.3), "pink", 0.5, clip="sh")
    wide = face_ != "jolly"
    for s in (-1, 1):
        if wide:
            A.put(ell(3.3 * s + 0.4, -29, 2.5, 2.8), "wall", 1.0, 0.6) and A.put(ell(3.3 * s + 1.0 * (1 if face_ == "right" else -1 if face_ == "left" else 0) + 0.4, -29.4, 1.0, 1.3), "ink", 0)
            A.put(cap([(1.6 * s + 0.4, -34), (5.2 * s + 0.4, -33.4)], 0.9), "wall", 1.0)
        else:
            A.put(strand([(1.8 * s + 0.4, -28.4), (3.4 * s + 0.4, -30), (5.0 * s + 0.4, -28.4)], 0.6, 0.6), "ink", 0) and A.put(cap([(1.8 * s + 0.4, -32.4), (5.2 * s + 0.4, -31.8)], 0.9), "wall", 1.0)
    A.put(ell(0.6, -19.4, 1.9 if wide else 2.6, 2.2 if wide else 1.4), "red", 0.0)
    A.put(blob((-8.4, -33), (-7, -40), (-1, -45), (-10, -47), (-18, -41), (-16, -39), (-10, -42), (-4, -43), (6, -39), (9, -33)), "red", 0.66, 1.1, lit=0.35, fall=6)
    A.put(strand([(-9, -33), (0, -35.6), (9.4, -33)], 2.3, 2.3), "wall", 0.96, 0.8, lit=0.3, fall=3) and A.put(ell(-17.4, -39.4, 3.2), "wall", 0.96, 0.8, lit=0.3, fall=3)


def sleigh(A, k=0, face_="jolly"):
    """Santa, a sack, two reindeer, all in painted tin, on an arc of wire; a key in the side. Faces right. Origin: under the seat."""
    A.put(strand([(-10, 10), (16, 12), (44, 6), (74, 0)], 0.6, 0.6), "gold", 0.3)
    for q in ((33, 2), (62, -4)):
        o = A.sub(q[0], q[1], -5)
        reindeer(A, k if q[0] == 33 else 1 - k, q[0] == 62)
        A.o = o
    A.put(strand([(4, -6), (20, -9), (40, -10), (72, -17)], 0.7, 0.7), "red", 0.66, 0.5)
    A.put(blob((-34, -20), (-24, -31), (-12, -26), (-8, -12), (-14, -2), (-32, -4)), "wood", 0.62, 1.2, lit=0.4, fall=8) and A.put(strand([(-25, -30), (-20, -27), (-15, -28)], 1.2, 1.2), "gold", 0.7, 0.6)
    A.put(box(-30, -34, -22, -27, 0.6), "blue", 0.55, 1.0, lit=0.3) and A.put(box(-27, -34, -25, -27), "gold", 0.9) and A.put(ell(-16, -30, 4.2), "green", 0.8, 0.9, lit=0.4, fall=4)
    santa(A, face_)
    A.put(blob((-37, -14), (-33, -16), (-29, -6), (-12, -4), (6, -6), (13, -14), (18, -14), (17, -4), (9, 8), (-24, 8), (-35, 0)), "red", 0.45, 1.3, lit=0.4, fall=6, name="sl")
    A.put(strand([(-34, -12), (-29, -3), (-12, -1), (6, -3), (15, -12)], 1.0, 1.0) | strand([(-30, 4), (-10, 5.6), (10, 4)], 0.8, 0.8), "gold", 0.75, clip="sl")
    A.put(blob((-20, 2), (-15, -1), (-10, 2), (-15, 5)), "gold", 0.9, clip="sl")
    A.put(strand([(-38, 13), (-26, 14.6), (6, 14.6), (20, 12), (25, 5), (21, 1)], 1.4, 1.2), "gold", 0.7, 1.0, lit=0.4, fall=2)
    for x in (-24, -6, 9):
        A.put(cap([(x, 7), (x, 14)], 0.9), "gold", 0.4, 0.7)
    o = A.sub(1, 2, 90 * k + 20)                                               # the key goes round
    A.put(ell(-3.6, 0, 3.4, 2.6) - ell(-3.6, 0, 1.5, 1.1), "wall", 0.75, 0.8) and A.put(ell(3.6, 0, 3.4, 2.6) - ell(3.6, 0, 1.5, 1.1), "wall", 0.75, 0.8)
    A.put(ell(0, 0, 1.6), "wall", 0.4, 0.7)
    A.o = o


# ================================================================================================ snow, as light ==
NF = 8


def lanes(n=NF, seed=5, count=64, across=False, step=2.35, drift=5.0, size=0.42):
    """Where the flakes go: -1, or the place 0..n-1 along its way. Down the table; across=True: along it to the LEFT."""
    H, W = 640, 320
    place = np.full((H, W), -1, np.int32)
    rng = np.random.default_rng(seed)
    a_, b_ = (W, H) if across else (H, W)                                      # along, across
    for q in range(count):
        c0, big = (q + rng.uniform(0, 1)) / count * b_, rng.random() < size
        a, wl, ph = rng.uniform(0.4, 1.2) * drift, rng.uniform(46, 110), rng.uniform(0, TAU)
        st = rng.uniform(0.9, 1.3) * step * (1.15 if big else 0.85)
        s, k = -rng.uniform(0, 20), int(rng.integers(0, n))
        shape = ((0, 0), (1, 0), (0, 1), (1, 1)) if big else ((0, 0), (1, 0)) if rng.random() < 0.4 else ((0, 0),)
        while s < a_:
            c = c0 + a * sin(TAU * s / wl + ph)
            for i, j in shape:
                y, x = (int(c) + i, W - 1 - int(s) - j) if across else (int(s) + j, int(c) % W + i)
                if 0 <= y < H and 0 <= x < W:
                    place[y, x] = k % n
            s += st
            k += 1
    return place


def snow_run(tones, n=NF, way=1, every=1, flake=(244, 250, 255), tail=0.0, frames=None):
    """One place in n lit, or `every` of them. way: +1 down the lane, -1 back up it, 0 none in the air."""
    out = []
    for f in range(frames or n):
        row = []
        for c in tones:
            for k in range(n):
                u = (k - way * f) % (n // every)
                b = 0.0 if way == 0 else 1.0 if u == 0 else tail if u == (n // every - 1 if way > 0 else 1) else 0.0
                row.append(tuple(K.lerp(c, flake, b)))
        out.append(row)
    return out


class Globe(X_.Yule):
    def index(self, gain=0.0):
        return super().index(0.0)

    def colours(self, ix, zone=None):
        tab = np.zeros((256, 3), np.float32)
        tab[:len(E.TABLE)] = E.TABLE
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix] / 255.0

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

    def flipper_frames(self, q, n=5):
        out = []
        for k in range(n):
            A = Art(0, max(0, int(q["piv"][1]) - 60), 320, min(self.h, int(q["piv"][1]) + 60))
            f = -1 if cos(math.radians(q["rest"])) < 0 else 1
            a = q["rest"] + (q["up"] - q["rest"]) * k / (n - 1)
            A.at(q["piv"][0], q["piv"][1], 1, a if f > 0 else a - 180, f < 0)
            q["art"](A)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out


# ================================================================================================ the flippers ==
def ski(A):
    """An old ski, its tail stuck in the snow, and a boot still in the binding. Along +x from the pivot, 44 to the tip."""
    A.put(blob((-15, -4), (0, -5.6), (24, -5.4), (38, -4.6), (45, -3.4), (49.5, 0), (45, 3.4), (38, 4.6), (24, 5.4), (0, 5.6), (-15, 4)), "orang", lambda X, Y: 0.62 - 0.06 * Y, 1.4, lit=0.4, fall=3, name="sk")
    A.put(box(-20, -1.3, 40, 1.1), "red", 0.36, clip="sk") and A.put(box(-20, -1.3, 40, -0.4), "red", 1.0, clip="sk")
    A.put(blob((38, -5), (52, -5), (52, 5), (38, 5), (41, 0)), "gold", 0.85, clip="sk") and A.put(cap([(39.6, -5), (41.4, 0), (39.6, 5)], 0.6), "red", 0.1, clip="sk")
    for x in (28, 33):
        A.put(cap([(x, -6), (x, 6)], 0.7), "gold", 1.0, clip="sk")
    A.put(box(-6, -7, 11, 7, 1.5), "ink2", 0.6, 1.0, lit=0.4, fall=2)
    A.put(blob((-6, -5), (2, -5.6), (9, -4.6), (13, -1), (12, 4), (4, 5.6), (-6, 5)), "wood", 0.62, 1.1, lit=0.4, fall=4)     # the boot
    A.put(ell(-3, 0, 4.4, 4.2), "ink", 0, 0) and A.put(ell(-3, 0, 5.0, 4.8) - ell(-3, 0, 3.6, 3.4), "wall", 0.85, 0.6)
    A.put(cap([(3, -4.6), (3, 4.6)], 0.6) | cap([(6, -4), (6, 4.6)], 0.6), "gold", 0.8)


def gate(A):
    """The churchyard gate, off its latch: four white palings on two rails."""
    for y in (-4.4, 4.0):
        A.put(cap([(0, y), (34, y)], 1.7), "cream", 0.40, 1.1, lit=0.3, fall=2)
    for k in range(4):
        x = 7.5 + 8.4 * k
        A.put(poly([(x - 2.7, -8), (x, -11.5), (x + 2.7, -8), (x + 2.7, 8), (x - 2.7, 8)]), "cream", lambda X, Y: 1.0 - 0.10 * (X - x), 1.1, lit=0.2, fall=2)
        A.put(blob((x - 2.8, -8), (x, -12), (x + 2.8, -8), (x, -7)), "cap", 1.0)
    A.put(ell(0, 0, 5), "ink2", 0.7, 1.0, lit=0.5, fall=4) and A.put(ell(0, 0, 1.8), "gold", 0.8, 0.5)


def awning(A):
    """The chestnut man's awning, red and white, scalloped."""
    A.put(poly([(-3, -6), (41, -4.6), (43, 2), (43, 5), (-3, 6)]), "white", 0.9, 1.3, name="aw")
    for k in range(4):
        x = 2 + 12 * k
        A.put(poly([(x - 1, -8), (x + 5, -8), (x + 5, 12), (x - 1, 12)]), "red", 0.60, clip="aw")
    for k in range(7):
        x = 2.4 + 6.2 * k
        A.put(ell(x, 5.4, 3.1, 4.2), "red" if (k % 2 == 0) else "white", 0.5 if k % 2 == 0 else 0.7, 0.9, lit=0.3, fall=3)
    A.put(cap([(-2, -5.4), (41, -4.2)], 1.7), "cap", 0.95, 0.8, lit=0.35, fall=2)
    A.put(ell(0, 0, 4.4), "ink2", 0.7, 1.0, lit=0.5, fall=4) and A.put(ell(0, 0, 1.6), "gold", 0.8, 0.5)


PIV = {"left": ((104, 540), 24, -28, ski), "right": ((216, 540), 156, 208, ski), "left2": ((33, 268), 24, -28, gate), "right2": ((301, 404), 152, 206, awning)}
LEN = dict(left=44, right=44, left2=34, right2=42)


def displays():
    """What the church board and the bandstand say. 64 x 24 dots, painted, not just lettered."""
    D = []
    X, Y = np.meshgrid(np.arange(64), np.arange(24))

    def txt(d, x, y, s, v=15, c=False, f=None):
        K.dot_text(d, x, y, s, v, f or E.F5, c)

    def ring(d, x, y, r, v, w=1.0):
        q = np.hypot(X - x, Y - y)
        d[np.abs(q - r) < w * 0.6] = v
    # 0 a globe, and what it says underneath
    d = K.dots()
    q = np.hypot(X - 11, Y - 10)
    d[(q < 9)] = 2
    ring(d, 11, 10, 9, 11)
    d[(Y > 13 + np.abs(X - 11) * 0.12) & (q < 8.4)] = 8
    for x, y, h in ((8, 13, 5), (11, 13, 9), (15, 13, 6)):
        d[(np.abs(X - x) <= (Y - (y - h)) * 0.4) & (Y <= y) & (Y > y - h)] = 13
    d[19:22, 5:18] = 9
    d[22, 4:19] = 14
    for x, y in ((6, 5), (13, 4), (16, 8), (9, 7)):
        d[y, x] = 15
    txt(d, 26, 2, "DO NOT", 9)
    txt(d, 26, 13, "SHAKE", 15)
    D.append(d)
    # 1 the score, and three shakes left
    d = K.dots()
    txt(d, 32, 1, "1,250,000", 15, True)
    d[10, 3:61] = 5
    for k in range(3):
        x = 10 + 13 * k
        q = np.hypot(X - x, Y - 16)
        d[q < 4.4] = 5
        ring(d, x, 16, 4.4, 14)
        d[21:23, x - 4:x + 5] = 11
        d[15, x - 1] = d[17, x + 1] = d[14, x + 2] = 15
    txt(d, 45, 13, "X 1", 9)
    D.append(d)
    # 2 blizzard
    d = K.dots()
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y = rng.integers(0, 61), rng.integers(0, 24)
        d[y, x:x + int(rng.integers(1, 4))] = int(rng.choice([4, 6, 9]))
    for y0, s, x in ((1, "BLIZZARD", 32), (11, "PAYS X5", 32)):
        m = E.text_mask(s, E.F5)
        x0 = x - m.shape[1] // 2
        d[y0 - 1:y0 + 8, x0 - 2:x0 + m.shape[1] + 2] = 0
        txt(d, x, y0, s, 15, True)
    d[21:, :] = np.maximum(d[21:, :], (7 + 3 * np.sin(X[21:] / 4.0)).astype(np.uint8))
    D.append(d)
    # 3 a door, a drift, and a spade
    d = K.dots()
    d[2:22, 4:16] = 5
    d[3:22, 5:15] = 9
    d[11, 13] = 15
    d[(Y > 13 + 3 * np.cos((X - 9) / 5.0)) & (X < 24)] = 14
    txt(d, 27, 2, "DIG IT", 9)
    txt(d, 27, 13, "OUT", 15)
    d[11 + np.arange(7), 51 + np.arange(7) // 2] = 12
    d[17:23, 52:58] = 12
    d[21:23, 52] = d[21:23, 57] = 0
    D.append(d)
    # 4 an eye
    d = K.dots()
    y = (Y - 11.5) * 1.0
    f = np.clip(1 - ((X - 31.5) / 30.0) ** 2, 0, 1)
    ins = np.abs(y) < 11.4 * f ** 0.7
    d[ins] = 6
    q = np.hypot(X - 31.5, y * 1.05)
    d[ins & (q < 13)] = 11
    d[ins & (q < 13) & ((X + Y) % 3 == 0)] = 14
    d[ins & (np.abs(X - 31.5) < 5.0 * np.sqrt(np.clip(1 - (y / 11) ** 2, 0, 1)))] = 0
    d[4:7, 25:28] = 15
    d[(np.abs(np.abs(y) - 11.4 * f ** 0.7) < 0.7)] = 15
    D.append(d)
    # 5 which way is down
    d = K.dots()
    txt(d, 40, 1, "DOWN IS", 15, True)
    a = (np.abs(Y - 14) <= (X - 3)) & (X < 14) & (np.abs(Y - 14) < 8)
    d[a | ((np.abs(Y - 14) < 3.2) & (X >= 14) & (X < 34))] = 15
    d[(np.abs(Y - 14) < 3.2) & (X >= 22) & (X < 34) & (X % 4 > 1)] = 7
    txt(d, 38, 11, "LEFT", 11)
    D.append(d)
    # 6 how far it is
    d = K.dots()
    txt(d, 32, 1, "ONE INCH", 15, True)
    d[17:19, 0:44] = 10
    d[19:24, 40:44] = 6
    q = np.hypot(X - 41, (Y - 12))
    d[(q < 4.6) & (Y < 16)] = 4
    ring(d, 41, 12, 4.6, 14)
    d[15:17, 37:46] = 12
    txt(d, 49, 13, "OH", 8)
    D.append(d)
    return D


# ================================================================================== things that come and go ==
def flake(A, r, k=0):
    """A flake near enough to see: a soft lump, or a six-pointed star."""
    if k == 0:
        A.put(ell(0, 0, r, r), "snow", 0.8, 0) and A.put(ell(-r * 0.2, -r * 0.2, r * 0.6, r * 0.6), "wall", 1.0)
        return
    arms = None
    for q in range(3):
        a = q * TAU / 6 + 0.2
        s = cap([(-r * cos(a), -r * sin(a)), (r * cos(a), r * sin(a))], 0.55)
        arms = s if arms is None else arms | s
    A.put(arms, "wall", 1.0)
    for q in range(6):
        a = q * TAU / 6 + 0.2
        for b in (-0.5, 0.5):
            A.put(cap([(r * 0.55 * cos(a), r * 0.55 * sin(a)), (r * 0.9 * cos(a + b), r * 0.9 * sin(a + b))], 0.45), "wall", 1.0)


def flurry(A, seed, n=34, w=320, h=200, way=0.0):
    """A sheet of near flakes, for the front of the glass; the big ones smeared the way they are going (way: degrees, None: still)."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y, r = rng.uniform(14, w - 14), rng.uniform(4, h - 4), rng.choice([1.2, 1.7, 2.4, 3.4], p=[0.30, 0.34, 0.26, 0.1])
        A.at(x + A.x0, y + A.y0)
        if way is not None and r > 1.5:
            a = math.radians(way + rng.uniform(-9, 9))
            A.put(taper((0, 0), (-r * 4.4 * cos(a), -r * 4.4 * sin(a)), r * 0.9, r * 0.25), "snow", 0.8, 0)
        flake(A, r, 0)


def swirl(A, cx, cy, phase=0.0, turns=1.15, r0=16, r1=170, seed=1, n=560, sq=0.60):
    """Snow going round: three arms of flakes, each smeared along the way it is going. phase: thirds of a turn."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        f = rng.random() ** 0.8
        arm = rng.integers(0, 3)
        w = rng.normal(0, 1)
        th = (arm + phase) * TAU / 3 + f * turns * TAU + 0.12 * w
        r = r0 + (r1 - r0) * f + rng.normal(0, 5.0)
        x, y = cx + r * cos(th), cy + r * sin(th) * sq
        q = float(rng.choice([0.7, 1.1, 1.7, 2.6], p=[0.38, 0.32, 0.2, 0.10]))
        A.at(x, y)
        ln = (4 + 9 * f) * (1.0 if q > 1 else 0.6)                             # it goes anticlockwise: the smear is behind it
        tx, ty = sin(th), -cos(th) * sq * A_
        if q > 1:
            A.put(strand([(0, 0), (-tx * ln * 0.5 + 0.4, -ty * ln * 0.5), (-tx * ln, -ty * ln)], q * 0.8, 0.4, 3), "snow", 0.8)
        flake(A, q)


def drift(A, top, foot, seed=1, fade=15.0):
    """Settled snow: its top edge, left to right, in (x, line) places. It has no lower edge: it goes over into the ground."""
    q = curve(tr(top), 6, False)
    body = poly(q + [(q[-1][0], L(foot)), (q[0][0], L(foot))])
    y0 = min(p[1] for p in q)
    A.at(0, 0)
    b = lambda X, Y: (Y < L(foot) - fade * (S.bayer(X.shape)))                 # noqa: E731
    A.put(cap(q, 1.5), "ink", 0)
    A.put(body, "cap", lambda X, Y: 0.96 - 0.5 * (Y - y0) / (L(foot) - y0) + 0.30 * (S.noise(X, Y * 1.6, 15, seed) - 0.5), 0, lit=0.25, fall=7, dith=0.7, name="dr", mask=b)
    A.put(cap([(p[0], p[1] + 1.6) for p in q], 1.7), "wall", 1.0, clip="dr")


def roofcap(A, pts, r=8.0, seed=1):
    """A foot of new snow along a roof line, (x, line)."""
    A.at(0, 0)
    q = tr(pts)
    snowline(A, [(x, y - r * 0.55) for x, y in q], r, seed)


def snowman(A, fear=False):
    for y, r in ((-7, 9.4), (-20, 7.0), (-31, 5.4)):
        A.put(ell(0, y, r, r * 0.94), "cap", 0.92, 1.1, lit=0.4, fall=r)
    A.put(strand([(-6, -21), (-13, -26), (-16, -31)], 0.9, 0.6) | strand([(6, -21), (13, -25), (17, -23)], 0.9, 0.6), "wood", 0.4, 0.6)
    A.put(poly([(0, -31.6), (9, -29.6), (0, -28.8)]), "orange", 0, 0.7)
    for s in (-1, 1):
        A.put(ell(2.2 * s, -33, 1.0 if not fear else 1.5, 1.3), "ink", 0)
    for y in (-23, -19, -15):
        A.put(ell(0.4, y, 0.9), "ink", 0)
    A.put(strand([(-5, -26.4), (0, -25), (5, -26.4)], 1.7, 1.7) | strand([(4, -26), (6, -19)], 1.6, 1.4), "red", 0.6, 0.8, lit=0.3)
    A.put(box(-4, -44, 4, -36, 0.6), "ink2", 0.6, 0.9, lit=0.4) and A.put(cap([(-6.4, -36), (6.4, -36)], 1.0), "ink2", 0.7, 0.8) and A.put(box(-4, -38.6, 4, -37), "red", 0.6)


def fir(P, x, line, h=46, w=15):
    y = L(line)
    P.put(ell(x, y + 1, w * 0.9, 3), "snow", 0.1)
    P.put(box(x - 2, y - 8, x + 2, y), "wood", 0.4, 0.9)
    for k in range(4):
        f = k / 4
        yy = y - 6 - f * h * 0.80
        ww = w * (1 - 0.72 * f)
        P.put(poly([(x, yy - h * 0.34), (x + ww, yy), (x + ww * 0.4, yy - 2), (x, yy + 1), (x - ww * 0.4, yy - 2), (x - ww, yy)]), "green", lambda X, Y: 0.40 - (X - x) / w * 0.24, 1.2, dith=0.4)
        P.put(strand([(x - ww * 0.94, yy - 1), (x - ww * 0.4, yy - h * 0.17), (x, yy - h * 0.34)], 1.5, 1.8), "cap", 0.9)
        P.put(strand([(x + ww * 0.94, yy - 1), (x + ww * 0.55, yy - h * 0.12)], 1.2, 1.2), "cap", 0.6)


def robin(A):
    A.put(blob((-5, -4), (0, -7), (5, -5), (4, -1), (-2, 0)), "wood", 0.55, 0.9, lit=0.3, fall=3, name="rb") and A.put(ell(3, -3, 3, 3), "red", 0.7, clip="rb")
    A.put(ell(4, -7.4, 2.8, 2.6), "wood", 0.6, 0.9, lit=0.3, fall=2, name="rh") and A.put(ell(5.6, -6.4, 2.2, 2.2), "red", 0.7, clip="rh") and A.dot(5, -8, "ink", 0) and None
    A.put(poly([(6.4, -8), (9, -7), (6.4, -6.4)]), "gold", 0.5)


def spade(A):
    A.put(cap([(0, 0), (0, -17)], 1.0), "wood", 0.75, 0.8) and A.put(blob((-4, 0), (4, 0), (3.6, 7), (0, 10), (-3.6, 7)), "wall", 0.5, 0.9, lit=0.4, fall=3)


def mantel_edge(A):
    """The end of the mantelpiece, seen from just below it: and nothing after it. Then the arm that comes out of the dark. Lines 588 to 640."""
    X, Y = A.X, A.Y
    y = Y / A_
    e = 92 + 3 * np.sin(Y / 9)
    void = (y > 622) & (X > 78)
    glow = np.clip(1 - np.hypot((X - 190) / 170, (y - 662) / 42), 0, 1)
    A.pix(void, "void", np.clip(glow * 1.5, 0, 1), 0.9)
    gr = S.fnoise(X * 0.10, Y * 2.4 + 6 * np.sin(X / 90), 7, 13) - 0.5
    m = (y > 626) & (X < e)
    A.pix(m, "oak", np.clip(0.62 + 0.5 * gr - 0.35 * (y > 634) + 0.3 * ((y > 633) & (y < 635)) - 0.2 * np.exp(-(y - 626) / 2), 0, 1), 0.8)
    A.pix(m & (X > e - 2.4), "oak", 0.95)
    A.pix((y > 626) & (X >= e) & (X < e + 1.6), "ink", 0)


def santas_arm(A):
    """A red sleeve, a white cuff, and a hand that has done this before. Under the foot of the globe, from the right."""
    A.at(0, 0)
    Lx = lambda *p: tr(p)                                                      # noqa: E731
    # the sleeve
    A.put(blob(*Lx((262, 594), (292, 584), (330, 578), (330, 648), (270, 650), (252, 640))), "red", lambda X, Y: 0.62 - 0.006 * (Y - L(590)) + 0.16 * np.sin(X / 7 + Y / 15), 1.6, lit=0.4, fall=14, dith=0.5, name="sv")
    for q in ((280, 590, 276, 612, 284, 634), (300, 586, 298, 606, 306, 628), (316, 584, 314, 600, 319, 616)):
        A.put(strand(tr([(q[0], q[1]), (q[2], q[3]), (q[4], q[5])]), 1.7, 0.7), "red", 0.05, clip="sv")
        A.put(strand(tr([(q[0] - 4, q[1]), (q[2] - 4, q[3]), (q[4] - 4, q[5])]), 1.4, 0.5), "red", 0.95, clip="sv")
    # the palm and fingers: under the foot, their ends coming up in front of it
    A.put(blob(*Lx((246, 612), (222, 616), (196, 624), (180, 632), (184, 646), (250, 648))), "skin", lambda X, Y: 0.86 - 0.012 * (Y - L(618)), 1.5, lit=0.35, fall=10, dith=0.6)
    for k, (x0, x1, dy) in enumerate(((206, 178, 0), (190, 157, 1), (172, 136, 3), (156, 117, 6))):
        pts = tr([(x0 + 26, 634 + dy * 0.6), (x1 + 14, 636 + dy * 0.5), (x1 + 3, 631 + dy * 0.6), (x1, 622 + dy * 0.7)])
        A.put(strand(pts, 7.4 - 0.3 * k, 5.4 - 0.2 * k), "skin", lambda X, Y: 0.95 - 0.02 * (Y - L(624)), 1.4, lit=0.4, fall=5, dith=0.5)
        x, yy = pts[-1]
        A.put(ell(x - 0.4, yy - 2.4, 3.0, 3.6), "pink", 1.0, 0.7, line="skin") and A.put(ell(x - 1.2, yy - 3.6, 1.3, 1.6), "wall", 1.0)
        A.put(cap([(x1 + 9, L(634 + dy * .5)), (x1 + 12, L(637 + dy * .5))], 0.5), "skin", 0.0)
    th = tr([(244, 618), (236, 606), (222, 598), (209, 599)])
    A.put(strand(th, 9.0, 6.0), "skin", 0.95, 1.5, lit=0.4, fall=6, dith=0.5) and A.put(ell(207, L(598) + 0.6, 3.6, 3.0), "pink", 1.0, 0.7, line="skin") and A.put(ell(206, L(598) - 0.4, 1.6, 1.2), "wall", 1.0)
    A.put(cap([(224, L(601)), (225, L(605))], 0.6) | cap([(228, L(602)), (228, L(606))], 0.5), "skin", 0.0)
    # the cuff
    rng = np.random.default_rng(4)
    s = None
    for k in range(9):
        q = ell(256 + rng.uniform(-3, 3), L(586) + 8.4 * k, 14 + rng.uniform(-1.5, 2), 9)
        s = q if s is None else s | q
    A.put(s, "white", lambda X, Y: 0.95 - 0.014 * (X - 246) - 0.0022 * (Y - L(590)) + 0.5 * (S.noise(X, Y, 5, 3) - 0.5), 1.6, lit=0.45, fall=9, dith=0.8)


def wire(A):
    """What the sleigh runs along: an arc of wire over the steeple, from one side of the glass to the other."""
    A.at(0, 0)
    A.put(cap([(x, 100 + ((x - 160) / 66) ** 2 * 39) for x in range(48, 276, 6)], 0.55), "stone", 0.6, mask=lambda X, Y: (np.hypot(X - 160, Y - 100) > 0) & (dome(X, Y) < -3))


def sprites(t, P):
    def put(name, at, fn, sc=1.0, box_=None, keep=None, rot=0.0, flip=False, **kw):
        A = Art(*(box_ or (max(0, int(at[0]) - 60), max(0, int(at[1]) - 60), min(320, int(at[0]) + 60), min(640, int(at[1]) + 60))))
        A.at(at[0], at[1], sc, rot, flip)
        fn(A, **kw)
        A.sprite(t, name, keep and keep(A))

    def folk(name, who, at, pose="stand", face_="calm", gaze=(0, 0), rot=0.0, flip=False, **kw):
        put(name, at, lambda A: person(A, who, pose, face_, gaze, **kw), rot=rot, flip=flip)
        return name
    t.folk, t.put_ = folk, put
    # whatever is nearer than the back of the glass, so that she can go by behind it
    A = Art(0, 0, 320, 200)
    ix = np.where(t.lab[:200] > 0, t.lab[:200], P.ix[:200])
    A.ix = np.where(P.front[:200], ix, 0)
    A.sprite(t, "front")
    put("bell0", (160, 167), bell, 0.9)
    put("bell1", (160, 167), bell, 0.9, rot=24, dx=4)
    put("bell2", (160, 167), bell, 0.9, rot=-24, dx=-4)
    for nm, a in (("sign", 0), ("sign-l", 62), ("sign-r", -30)):
        put(nm, (241, 336), innsign, flip=True, a=a)
    # the Duchess
    zone_ = (0, 0, 320, 200)
    for nm, kw in dict(haughty=dict(lid=0.45, gaze=(0.7, 0.25)), look=dict(lid=0.10, gaze=(0.75, 0.7), slit=0.85), soft=dict(lid=0.80, gaze=(0, 0.2), mood_="soft")).items():
        put("duchess-" + nm, (116, 90), lambda A, kw=kw: duchess(A, **kw), 0.80, box_=zone_)
    run = t.runs["pupil"]["start"]
    put("eye", (0, 0), lambda A: the_eye(A, run), box_=zone_)
    put("eye-blink", (0, 0), lambda A: the_eye(A, run, 0.55), box_=zone_)
    big = (0, 100, 320, 420)
    put("paw", (212, 262), lambda A: paw(A, 0.0), 1.0, box_=big)
    put("paw-out", (212, 262), lambda A: paw(A, 0.7), 1.0, box_=big)
    for k, f in ((0, "jolly"), (1, "jolly")):
        put("sleigh%d" % k, (226, 106), sleigh, 0.86, box_=zone_, k=k, face_=f)
        put("sleigh-look%d" % k, (226, 106), sleigh, 0.86, box_=zone_, k=k, face_="left")
    put("wire", (0, 0), wire, box_=(182, 0, 320, 200))
    # snow in front of the glass
    for k in range(3):
        put("flurry%d" % k, (0, 0), lambda A, k=k: flurry(A, 20 + k, 40, way=(-80, -100, -60)[k]), box_=(0, 0, 320, 200))
        put("side%d" % k, (0, 0), lambda A, k=k: flurry(A, 30 + k, 46, way=180), box_=(14, 0, 306, 200), keep=lambda A: ~((A.X > 92) & (A.X < 228) & (A.Y > L(156))))
    for k in range(3):
        put("swirl%d" % k, (0, 0), lambda A, k=k: swirl(A, 160, 520, -k / 3, seed=3), box_=(13, 432, 307, 587), keep=lambda A: ~((A.X > 92) & (A.X < 228) & (A.Y < L(494))))
    put("edge", (0, 0), mantel_edge, box_=(0, 580, 320, 640))
    put("arm", (0, 0), santas_arm, box_=(60, 520, 320, 640))


# ======================================================================================================= moods ==
GRP = {}


def mood(sid, c, group=None):
    r, g, b = c
    lum = (0.30 * r + 0.59 * g + 0.11 * b) / 255
    cool = min(1.0, max(0.0, (b - r) / 70))
    if group in ("black", "ink") or sid == "still":
        return tuple(map(float, c))
    if sid == "flurry":                                                        # the air is full of light things
        k = 0.13 + 0.13 * cool
        r, g, b = K.lerp((r, g, b), (166, 196, 240), k)
    elif sid == "settled":                                                     # it has stopped: bright, still, pale
        if cool:
            r, g, b = K.lerp((r, g, b), (255 * (r / 255) ** 0.66, 255 * (g / 255) ** 0.66, 255 * (b / 255) ** 0.78), cool)
        r, g, b = r * 1.02, g * 1.02, b * 1.02
    elif sid == "looking":
        if group in ("iris", "fur", "furw", "pink"):
            return (r * 0.96, g * 0.96, b * 0.96)
        r, g, b = K.lerp((r * 0.60, g * 0.66, b * 0.70), (16, 58, 62), 0.16 + 0.10 * cool)
    elif sid == "side":                                                        # rolled over toward the fire
        r, g, b = r * 0.92 + 0.42 * b * cool * (1 - 0.6 * lum) + 6, g * (0.78 + 0.13 * lum) + 0.03 * b, b * 0.86 + 6
    elif sid == "caught":                                                      # lit from underneath by it
        w = 1 - cool
        r, g, b = r * (1.0 + 0.10 * w) + 0.22 * b * cool, g * (0.98 - 0.06 * cool), b * (0.92 - 0.10 * w)
    return tuple(min(255.0, max(0.0, v)) for v in (r, g, b))


SCENES = (("still", "A still night", "Snow coming down in its own time, and everybody about their business."),
          ("flurry", "A blizzard", "Three shakes. Everything is worth five times as much, if you can find it."),
          ("settled", "It lies where it falls", "The snow is down, and it is not where it was."),
          ("looking", "She is looking", "Lamps out. Nobody moves."),
          ("side", "On its side", "Twelve seconds. Down is to the left."),
          ("caught", "Caught", "Once. Next time there is nobody there."))


def scenes(t):
    for sid, label, note in SCENES:
        runs = {}
        for nm, r in t.runs.items():
            fr, ms = r["frames"], r["ms"]
            if nm in t.tones:
                tn = [mood(sid, E.TABLE[E.RAMP0[n] + k] if n != "ice" else t.low_art[E.RAMP0[n] + k - 48]) for n, k in t.tones[nm]]
                fk = mood(sid, (244, 250, 255)) if sid != "side" else (255, 226, 214)
                n = NF
                if sid == "still":
                    fr, ms = snow_run(tn, n, 1 if nm != "side" else 0, 1, fk), 95
                elif sid == "flurry":                                          # up, and across, at once
                    fr, ms = snow_run(tn, n, -1 if not nm.startswith("side") else 1, 2, (250, 253, 255)), 45 if not nm.startswith("side") else 55
                elif sid == "settled":
                    fr, ms = snow_run(tn, n, 0), 1000
                elif sid == "looking":                                         # a held breath: it hangs there
                    fr, ms = [snow_run(tn, n, 1 if not nm.startswith("side") else 0, 1, K.lerp(tn[-1], (200, 236, 226), 0.8))[0]], 1000
                elif sid == "side":
                    fr, ms = snow_run(tn, n, 0 if not nm.startswith("side") else 1, 2, fk), 50
                else:
                    fr, ms = snow_run(tn, n, -1 if not nm.startswith("side") else 0, 2, (255, 240, 222)), 110
            elif nm == "tree":
                fn = dict(still="IN WAVES", flurry="TWINKLE", settled="SLO-GLO", looking="STEADY ON", side="CHASING", caught="COMBINATION")[sid]
                fr, ms = t.light_frames(t.hues, 3, fn, off=0.5)
                if sid == "looking":
                    fr = [[tuple(v * 0.30 for v in c) for c in q] for q in fr]
            elif nm in ("win", "lamp"):
                if sid == "looking":                                           # everybody has blown the candle out but one
                    fr = [[K.lerp((14, 22, 30), c, 0.26 if (nm, k) not in (("win", 0), ("win", 1)) else 0.9) for k, c in enumerate(q)] for q in fr]
                elif sid == "flurry" and nm == "lamp":
                    fr = [[K.lerp(c, (255, 255, 255), 0.2) for c in q] for q in fr]
            elif nm == "pupil":
                pass
            else:
                fr = [[mood(sid, c, "furw" if nm == "x" else None) for c in q] for q in fr]
            runs[nm] = (fr, ms)
        names = [n for n, q in COMMON for _ in q] + [n for n, q in TOP for _ in q]
        art = [mood(sid, c, names[k]) for k, c in enumerate(E.TABLE)]
        t.scene(sid, label, note, runs=runs, art=art, art_low=[mood(sid, c) for c in t.low_art])


def events(t):
    base = lambda k: t.runs[k]["frames"]                                       # noqa: E731
    # a shake: all the snow there is, up at once, and then across
    def burst(nm, up):
        tn = [E.TABLE[E.RAMP0[n] + k] if n != "ice" else t.low_art[E.RAMP0[n] + k - 48] for n, k in t.tones[nm]]
        a = snow_run(tn, NF, -1 if up else 1, 4, (255, 255, 255)) * 2
        b = snow_run(tn, NF, -1 if up else 1, 2, (250, 253, 255)) * 2
        return a + b
    t.event("shake", "Shake it", {k: (burst(k, not k.startswith("side")), 40) for k in t.tones}, "Up it all goes.")
    t.event("eye", "The pupil opens", {"pupil": (pupil_frames([0.6, 0.6, 0.7, 0.8, 1.2, 2.0, 3.2, 4.6, 5.8, 6.6, 7, 7, 6.8, 6.9, 7, 7, 7, 6.9, 7, 7, 6.8, 7, 7, 7]), 95)}, "She saw that.")
    t.event("bump", "A street lamp is hit", {"lamp": ([[(255, 255, 255) if f % 2 == 0 and k in (2, 3) else c for k, c in enumerate(base("lamp")[0])] for f in range(6)], 70)}, "Ting.")
    t.event("bell", "The church bell", {"win": ([[K.lerp(c, (255, 255, 240), a) for c in base("win")[0]] for a in (0.9, 0.6, 0.8, 0.4, 0.6, 0.3, 0.4, 0.1)], 120)}, "She likes the bell. She looks away.")
    t.event("snuff", "Lamps out", {"win": ([[K.lerp(c, (12, 18, 40), min(1, 0.25 * f + 0.12 * (k // 2))) for k, c in enumerate(base("win")[0])] for f in range(8)] * 2, 110)}, "Everybody pretends to be out.")


# ======================================================================================================== the story ==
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


def bob(name, loop, ax=0.0, ay=1.6, per=1.2, ph=0.0, step=0.2, ox=0, oy=0):
    n = max(1, round(loop / per))
    out, k = [], 0
    while k * step < loop - 1e-6:
        u = TAU * (n * k * step / loop + ph)
        out.append((name, round(ox + ax * sin(u)), round(oy + ay * sin(u + 0.6)), round(k * step, 3), round(min(loop, k * step + step), 3)))
        k += 1
    return out


def story(t):
    f = t.folk
    # -- 1: everybody, going about
    crowd = [f("a-baker", "baker", (28, 402), face_="glad"), f("a-post", "post", (84, 401), "walk", gaze=(1, 0)), f("a-boy", "boy", (134, 401), face_="glad", gaze=(0.6, -1), arms=[(-7.4, -10.5), (9, -26)]),
             f("a-girl", "girl", (184, 402), face_="glad", gaze=(-0.6, -1)), f("a-lady", "lady", (110, 400), face_="calm", gaze=(1, 0)), f("a-police", "police", (250, 456), face_="smug"),
             f("a-vicar", "vicar", (126, 326), face_="calm", gaze=(0, 1)), f("a-ada", "ada", (194, 326), "walk", face_="glad"), f("a-doctor", "doctor", (24, 470), "walk", gaze=(1, 0)),
             f("a-farmer", "farmer", (268, 482), face_="cross", gaze=(1, 0.5))]
    t.put_("a-goose", (293, 484), goose, flip=True)
    t.put_("a-dog", (68, 482), dog)
    ice = [f("b-nurse", "nurse", (92, 516), "walk", "glad", (1, 0), arms=[(-10, -15), (11, -17)], skates=True), f("b-tot", "tot", (162, 524), "float", "agog", (0, 1), skates=True), f("b-doc", "ada", (226, 514), "walk", "glad", (-1, 0), flip=True, arms=[(-10, -14), (11, -18)], skates=True)]
    t.put_("b-fish", (206, 583), fishing)
    t.put_("b-man", (36, 572), snowman)
    t.put_("b-robin", (278, 526), robin)
    bank = [f("b-kid", "boy", (60, 578), face_="glad", gaze=(-1, -0.4), flip=True), f("b-kid2", "girl", (292, 578), face_="glad", gaze=(-1, 0))]
    base = ["bell0", "sign", "sleigh0"] + crowd + ["a-goose", "a-dog"] + ice + ["b-fish", "b-man", "b-robin"] + bank
    t.cast = list(base)
    n = 2.6
    t.panel("Lower Wobbling", "Population 31. It is always Christmas Eve here, and it is always just about to snow.", 292, scene="still", event="bump", sec=0.29, trail=4, led=1,
            ball=[(262, 404, 0), (212, 366, 0.13), (197, 384, 0.30), (176, 396, 0.45), (150, 390, 0.62), (124, 396, 0.8), (102, 404, 0.95), (82, 422, 1.1), (69, 443, 1.22), (86, 430, 1.4), (82, 456, 1.7), (76, 500, 2.1), (76, 520, n)], up=("right2",), hide=["b-nurse", "b-doc"])
    # -- 2: shake it
    loop = 2.4
    fl = [f("c-nurse", "nurse", (92, 528), "float", "agog", (0, 1), rot=38, skates=True), f("c-ada", "ada", (252, 512), "float", "shut", rot=-46, skates=True),
          f("c-police", "police", (68, 482), "grab", "agog", (-0.4, 0.6), rot=44), f("c-lady", "lady", (268, 482), "grab", "agog", (0.4, 0.6), rot=52, flip=True), f("c-boy", "boy", (52, 556), "float", "glad", rot=-24), f("c-girl", "girl", (276, 566), "float", "glad", rot=30)]
    t.put_("c-fish", (206, 583), fishing, face_="agog", gaze=(-0.4, -1))
    t.put_("c-man", (30, 584), snowman, fear=True, rot=-16)
    t.put_("c-goose", (40, 520), goose, alarmed=True, rot=-30)
    off = [c for c in base if c not in ("bell0", "sign", "sleigh0")]
    cast = []
    for k, q in enumerate(fl):
        cast += bob(q, loop, 3 + k % 3, 3.0, 1.2, k * 0.17) if q not in ("c-police", "c-lady") else bob(q, loop, 1.2, 1.2, 0.6, k * 0.3)
    cast += ["c-fish", "c-man"] + bob("c-goose", loop, 4, 4, 1.2, 0.4)
    cast = [(c, 0, 0) if isinstance(c, str) else c for c in cast]
    cast += [("swirl%d" % (k % 3), 0, 0, 0.1 * k, 0.1 * k + 0.1) for k in range(24)]
    sw = [(160 + 40 * cos(TAU * u * 2 + 2.4), 521 - 17 * sin(TAU * u * 2 + 2.4), u * loop) for u in np.linspace(0, 1, 25)]
    t.panel("Shake it", "Every other table punishes you for that. Here it is a button: up goes the snow, round goes the ball, and everything pays.", 440, scene="flurry", event="shake", sec=0.9, trail=6, led=2,
            ball=sw, hide=off, cast=cast)
    # -- 3: it lies where it falls
    B = (0, 180, 320, 420)
    A = lambda nm, fn: t.put_(nm, (0, 0), fn, box_=B)                          # noqa: E731
    A("d-church", lambda Q: (roofcap(Q, [(96, 198), (110, 192), (134, 183)], 7, 3), roofcap(Q, [(186, 183), (210, 192), (224, 198)], 5, 4)))
    A("d-left", lambda Q: (roofcap(Q, [(10, 228), (28, 211), (44, 225), (56, 237)], 7, 5), drift(Q, [(12, 254), (22, 249), (34, 252), (46, 262), (60, 277), (72, 288)], 298, 6)))
    A("d-right", lambda Q: (roofcap(Q, [(266, 238), (282, 224), (294, 215), (310, 232)], 6, 9),))
    A("d-roofs", lambda Q: (roofcap(Q, [(10, 328), (26, 314), (46, 299), (66, 315), (88, 332)], 8, 11), drift(Q, [(12, 380), (28, 372), (48, 370), (64, 362), (78, 361), (90, 374), (104, 398)], 412, 12)))
    A("d-inn", lambda Q: (roofcap(Q, [(232, 324), (252, 307), (272, 291), (292, 306), (312, 324)], 7, 13), drift(Q, [(226, 402), (238, 384), (252, 376), (266, 380), (284, 386), (307, 384)], 412, 14)))
    A("d-lane", lambda Q: drift(Q, [(80, 356), (87, 343), (96, 334), (104, 328), (114, 326), (125, 327), (134, 334), (142, 347), (152, 368)], 386, 15, 14))
    A("d-lip", lambda Q: drift(Q, [(104, 335), (110, 328), (115, 328), (121, 331), (127, 328), (132, 330), (138, 340)], 354, 16, 14))
    A("d-porch", lambda Q: drift(Q, [(140, 292), (150, 283), (164, 278), (178, 284), (190, 293)], 298, 17, 6))
    who = [f("e-vicar", "vicar", (160, 285), face_="agog", gaze=(-0.8, 1)), f("e-boy", "boy", (98, 384), face_="glad", gaze=(0.6, -1), arms=[(-7.4, -10.5), (9, -28)]), f("e-police", "police", (190, 336), face_="cross", gaze=(-0.8, 0.8), arms=[(-9, -13), (-4, -10)]),
           f("e-post", "post", (62, 378), face_="agog", gaze=(0, 1), arms=[(-11, -21), (11, -21)]), f("e-lady", "lady", (214, 398), face_="cross", gaze=(1, 0)), f("e-baker", "baker", (128, 402), face_="cross", gaze=(-1, 0.4)), f("e-tot", "tot", (268, 388), face_="glad", arms=[(-10, -24), (10, -24)])]
    t.put_("e-spade", (178, 332), spade, rot=24)
    t.put_("e-spade2", (116, 400), spade, rot=30)
    del who
    t.panel("It lies where it falls", "Then it comes down, and not where it was. That was the baker's door. That is your ball, up to its waist.", 203, scene="settled", sec=0.5, led=3,
            ball=[(121, 325, 0), (122, 324, 0.1), (120, 325, 0.2), (121, 325, 1.6), (123, 324, 1.7), (121, 325, 2.4)], hide=off + ["sign"],
            cast=[("sign", 0, 0), ("d-church", 0, 0), ("d-left", 0, 0), ("d-right", 0, 0), ("d-inn", 0, 0), ("e-tot", 0, 0, 0, 1.2), ("e-tot", 0, -2, 1.2, 2.4), ("e-vicar", 0, 0), ("d-porch", 0, 0), ("e-post", 0, 0, 0, 0.6), ("e-post", 0, -1, 0.6, 1.2), ("e-post", 0, 0, 1.2, 2.4), ("d-roofs", 0, 0),
                  ("d-lane", 0, 0), ("e-boy", 0, 0), ("e-police", 0, 0), ("e-spade", 0, 0, 0, 1.2), ("e-spade", -2, -3, 1.2, 2.4), ("e-lady", 0, 0), ("e-baker", 0, 0), ("e-spade2", 0, 0)], front=[("d-lip", 0, 0)])
    # -- 4: something large and soft
    loop = 3.6
    t.panel("Something large and soft", "The room is out there too, bent by the glass. Now and then the Duchess goes by. Ring the bell: she likes the bell.", 0, scene="still", event="bell", sec=1.05, trail=3, led=0,
            ball=[(70, 146, 0), (96, 128, 0.35), (122, 138, 0.7), (138, 150, 0.9), (120, 138, 1.15), (98, 150, 1.5), (76, 150, 1.8), (70, 146, loop)], hide=["bell0", "sleigh0"],
            cast=march(["duchess-haughty"], [(-56, 4, 0), (-6, 0, 1.0), (0, 0, 1.8), (6, 0, 2.4), (60, 4, loop)], loop, 0.1) + [("front", 0, 0), ("wire", 0, 0)]
            + march(["sleigh-look0", "sleigh-look1"], [(-8, -5, 0), (0, 0, 1.0), (4, 3, 2.4), (6, 4, loop)], loop, 0.2) + [("bell1" if k % 2 else "bell2", 0, 0, 0.2 * k, 0.2 * k + 0.2) for k in range(18)])
    # -- 5: the eye
    t.put_("g-lamp", (0, 0), lambda A: A.put(box(150, L(159), 170, L(180)) | ell(160, L(159), 10, 11), "win0", lambda X, Y: np.clip((Y - L(152)) / 30, 0, 1), dith=0.7), box_=(120, 100, 200, 178))
    t.put_("g-peek", (160, 183), lambda A: person(A, "vicar", "stand", "agog", (0, -1)), 0.78, box_=(120, 100, 200, 178))
    loop = 2.4
    t.panel("She saw that", "Each shake is a movement in the corner of an eye. The eye is taller than the church, and the pupil is opening.", 0, scene="looking", event="eye", sec=1.05, trail=4, led=4,
            ball=[(62, 150, 0), (70, 100, 0.3), (92, 60, 0.7), (118, 42, 1.05), (150, 40, 1.35), (192, 62, 1.7), (232, 112, 2.05), (252, 150, loop)], hide=["bell0", "sleigh0"], cast=[("eye", 0, 0), ("front", 0, 0), ("g-lamp", 0, 0), ("g-peek", 0, 0)])
    # -- 6: the paw
    sl = [f("h-vicar", "vicar", (100, 292), "float", "agog", (1, -0.4), rot=28), f("h-police", "police", (66, 322), "float", "agog", (1, 0), rot=60), f("h-boy", "boy", (30, 300), "float", "shut", rot=80), f("h-lady", "lady", (124, 340), "float", "agog", (1, 0), rot=40),
          f("h-baker", "baker", (30, 344), "float", "agog", (1, 0), rot=66)]
    t.put_("h-goose", (92, 262), goose, alarmed=True, rot=34)
    t.panel("The paw", "Pat. The globe rocks, the street tips, and Lower Wobbling goes sliding off to one side of its own square.", 150, scene="flurry", event="shake", sec=0.85, trail=5, led=4,
            ball=[(124, 182, 0), (106, 190, 0.3), (86, 204, 0.6), (77, 226, 0.95), (76, 250, 1.25), (74, 246, 1.5), (76, 251, loop)], hide=off + ["sign", "bell0"],
            cast=[("bell1", 0, 0), ("sign-l", 0, 0)] + march(["side0", "side1", "side2"], [(0, 150, 0), (0, 150, loop)], loop, 0.1) + sum([march([q], [(26 - 4 * k, -8, 0), (0, 0, 0.8), (-3, 2, loop)], loop, 0.1) for k, q in enumerate(sl + ["h-goose"])], []) , front=[(c[0], c[1], c[2], c[3], c[4]) for c in march(["paw"], [(60, -40, 0), (0, 0, 0.5), (0, 0, loop)], loop, 0.1)])
    # -- 7: down is that way
    loop = 2.4
    h = lambda nm, w, x, l, face_="agog", g=(0.4, 0.8), pose="hang", **k: f("i-" + nm, w, (x, l), pose, face_, g, rot=90, **k)      # noqa: E731
    hang = [h("police", "police", 172, 326), h("doc", "doctor", 201, 378), h("lady", "lady", 159, 379), h("tot", "tot", 131, 380, "shut")]
    h("baker", "baker", 90, 366, "calm", (0, 0), "stand")
    h("boy", "boy", 237, 447)
    t.put_("i-goose", (30, 402), goose, rot=90)
    t.put_("i-dog", (90, 390), dog, rot=90)

    def pile(Q):                                                              # snow lying on what is now the floor
        X, Y = Q.X, Q.Y
        for x0, w, a, b in ((11, 15, 0, 640), (87, 5, 334, 352), (87, 5, 372, 396)):
            e = X - x0 - w - 3.0 * np.sin(Y / 17) - 2.0 * np.sin(Y / 7.3 + 1) - 3 * (S.noise(X * 0.2, Y, 12, 3) - 0.5)
            y = Y / A_
            e = np.maximum(e, np.maximum(a - y, y - b) * 1.2)
            m = (X > x0)
            Q.pix(m & (e < 1.3), "ink", 0)
            Q.pix(m & (e < 0), "cap", np.clip(0.95 + 0.030 * e, 0, 1), 0.6)
            Q.pix(m & (e < 0) & (e > -2), "wall", 1.0)
    t.put_("i-pile", (0, 0), pile, box_=(0, 150, 320, 520))
    t.panel("Down is that way", "She has rolled it over. For twelve seconds down is LEFT: for the snow, for the ball, and for Lower Wobbling.", 284, scene="side", sec=0.62, trail=6, led=5,
            ball=[(258, 398, 0), (200, 396, 0.35), (140, 394, 0.6), (103, 397, 0.75), (116, 402, 0.95), (90, 414, 1.2), (60, 432, 1.5), (34, 440, 1.7), (42, 444, 1.9), (34, 448, loop)], hide=off + ["sign"],
            cast=[("sign-l", 0, 0), ("i-pile", 0, 0)] + [("side%d" % (k % 3), 0, 284, 0.1 * k, 0.1 * k + 0.1) for k in range(24)] + [("i-goose", 0, 0), ("i-dog", 0, 0), ("i-baker", 0, 0)] + sum([bob(q, loop, 1.0, 1.4, 0.8, k * 0.2) for k, q in enumerate(hang + ["i-boy"])], []))
    # -- 8: the edge
    loop = 3.0
    up = [f("j-nurse", "nurse", (70, 520), "float", "glad", (0.4, 1), rot=-10, skates=True), f("j-ada", "ada", (236, 512), "float", "glad", (0, 1), rot=12, skates=True), f("j-lady", "lady", (32, 492), "float", "agog", (0.6, 1), rot=14),
          f("j-boy", "boy", (62, 574), "stand", "glad", (1, 1), arms=[(-10, -24), (10, -24)]), f("j-girl", "girl", (254, 580), "stand", "glad", (0.4, 1), arms=[(-10, -24), (10, -24)]), f("j-police", "police", (280, 494), "float", "agog", (0, 1), rot=-16)]
    t.put_("j-fish", (206, 583), fishing, face_="agog", gaze=(0.4, 1))
    t.put_("j-man", (36, 576), snowman)
    t.panel("The edge", "Each time it is a little nearer the edge of the mantelpiece. The fourth time it goes over, and somebody catches it.", 440, scene="caught", sec=0.7, trail=3, led=6,
            ball=[(120, 520, 0), (138, 506, 0.8), (168, 510, 1.6), (150, 528, 2.4), (120, 520, loop)], hide=off, cast=[("j-man", 0, 0), ("j-fish", 0, 0)] + sum([bob(q, loop, 1.5, 2.6, 1.5, k * 0.21) for k, q in enumerate(up)], []) + [("edge", 0, 0), ("arm", 0, 0)])
    c3 = lambda *q: [[n_, 0, 0] for n_ in q]                                  # noqa: E731
    t.scene_cast = {"flurry": c3("bell1", "sign-l", "sleigh-look0", "paw", "c-nurse", "c-ada", "c-police", "c-lady", "c-boy", "c-girl", "c-fish", "c-man", "c-goose", "swirl0"),
                    "settled": c3("bell0", "sign", "sleigh0", "d-church", "d-left", "d-right", "d-inn", "e-tot", "e-vicar", "d-porch", "e-post", "d-roofs", "d-lane", "d-lip", "e-boy", "e-police", "e-spade", "e-lady", "e-baker", "e-spade2", "b-man", "b-fish", "b-robin"),
                    "looking": c3("eye", "front", "g-lamp", "g-peek", "sign", "b-man", "c-fish"),
                    "side": c3("bell2", "sign-l", "i-pile", "i-goose", "i-dog", "i-baker", "i-police", "i-doc", "i-lady", "i-tot", "i-boy", "c-fish"),
                    "caught": c3("bell0", "sign", "sleigh0", "j-man", "j-fish", "j-nurse", "j-ada", "j-lady", "j-boy", "j-girl", "j-police", "edge", "arm")}
    t.thumb = 4


# ================================================================================================ all together ==
def plate(t):
    P = Art(0, 0, 320, 640)
    RUNR["coldr"] = np.array([E.RAMP0["room"] + 1, E.RAMP0["cold"], E.RAMP0["cold"] + 1, E.RAMP0["snow"] + 3], np.int16)
    WN = [[(255, 190, 70), (255, 226, 130)], [(250, 160, 56), (255, 208, 104)], [(255, 176, 84), (255, 236, 168)]]
    fr = []
    for f in range(24):
        row = []
        for k, (a, b) in enumerate(WN):
            q = 1 - 0.13 * (0.5 + 0.5 * sin(TAU * (f * (k + 1) / 24 + 0.3 * k))) - (0.08 if (f + 7 * k) % 24 in (3, 4) else 0)
            row += [tuple(c * q for c in a), tuple(c * q for c in b)]
        fr.append(row)
    i = t.run("win", 6, fr, 130)
    for k in range(3):
        RUNR["win%d" % k] = np.array([i + 2 * k, i + 2 * k + 1], np.int16)
    fr = []
    for f in range(12):
        row = []
        for k in range(3):
            q = 1 - 0.10 * (0.5 + 0.5 * sin(TAU * (f / 12 + 0.33 * k)))
            row += [(236 * q, 150 * q, 84 * q), (255, 238 * q + 8, 160 * q)]
        fr.append(row)
    i = t.run("lamp", 6, fr, 140, "lamp")
    for k in range(3):
        RUNR["lamp%d" % k] = np.array([i + 2 * k, i + 2 * k + 1], np.int16)
    i = t.run("star", 2, [[K.lerp((214, 140, 40), (255, 250, 210), 0.5 + 0.5 * cos(TAU * (f / 10 + 0.4 * k))) for k in (1, 0)] for f in range(10)], 110)
    RUNR["star"] = np.array([i, i + 1], np.int16)
    t.zone = "top"
    t.rim0 = t.run("rim", 10, [[K.lerp((156, 190, 236), (255, 255, 255), max(0, 1 - abs((f + 0.5) / 10 - (k + 0.5) / 10) / 0.16) if f < 11 else 0) for k in range(10)] for f in range(26)], 80)
    BK = [(255, 70, 64), (255, 180, 60), (70, 210, 110), (90, 150, 255)]
    fr = [[tuple(K.lerp((40, 20, 30), c, 0.40 + 0.42 * (0.5 + 0.5 * cos(TAU * (f / 16 - h / 4 - p / 2))) - 0.0)) for h, c in enumerate(BK) for p in range(2)] for f in range(16)]
    t.bokeh0 = t.run("bokeh", 8, fr, 150)
    HE = [(84, 38, 30), (112, 50, 32), (146, 66, 34), (184, 88, 38), (220, 118, 48), (246, 160, 76)]
    wob = [0.72 + 0.16 * sin(TAU * f / 16) + 0.10 * sin(TAU * 3 * f / 16 + 1.1) + 0.08 * sin(TAU * 5 * f / 16 + 2.3) for f in range(16)]
    t.hearth0 = t.run("hearth", 6, [[tuple(K.lerp((40, 20, 26), c, max(0, min(1, w * (0.72 + 0.07 * k)) + 0.1))) for k, c in enumerate(HE)] for w in wob], 90)
    t.zone = None
    t.run_pupil(t)
    room(P)
    bokeh(P, t.bokeh0)
    hearth(P, t.hearth0)
    wire(P)
    P.touch[:] = False
    ground(P)

    houses(P)
    cobbles(P, lambda X, y: np.hypot((X - 160) / 1.7, (y - 384) * 1.15) - 34)
    cobbles(P, lambda X, y: np.abs(X - 160 - 6 * np.sin(y / 9)) - 13 - (y > 330) * 20 + (y < 294) * 99)
    tracks(P, [(74, 402), (96, 394), (120, 392)])
    tracks(P, [(240, 398), (222, 402), (198, 392)])
    tracks(P, [(66, 292), (84, 300), (120, 306), (150, 316)])
    tracks(P, [(250, 300), (226, 306), (190, 304)])
    for x, l, rx, ry in ((98, 354, 44, 24), (222, 348, 42, 24), (50, 454, 40, 20), (254, 394, 34, 12), (74, 397, 26, 10), (160, 300, 44, 16), (40, 392, 34, 10), (292, 446, 30, 12), (30, 286, 24, 8), (290, 293, 24, 8)):
        pool(P, x, l, rx, ry)
    church(P)
    baker(P)
    inn(P)
    bulbs = village_tree(P)
    stall(P)
    bandstand(P)
    pond(P)
    for k in range(3):
        lamppost(P, k)
    hole(P)
    banks(P)
    corners(P)
    e = dome(P.X, P.Y)                                                         # a gleam that goes over the top of the glass, left to right, and rests
    ph = np.clip((np.arctan2(P.X - 160, L(178) - P.Y) / math.pi + 0.5) * 10 + (S.bayer(P.X.shape) - 0.5) * 0.8, 0, 9.99).astype(int)
    m = (e <= 0.7) & (e > -0.9) & (P.Y / A_ < 178)
    P.ix[m] = (t.rim0 + ph)[m]
    foot(P)
    P.bulbs = bulbs
    SM = [K.lerp((62, 74, 130), (176, 184, 214), 0.5 + 0.5 * cos(TAU * k / 6)) for k in range(6)]
    i = t.run("smoke", 6, [[SM[(k - f) % 6] for k in range(6)] for f in range(6)], 150)
    b = S.bayer(P.X.shape) - 0.5
    for x, l, h, s in ((52.6, 143, 62, 1), (272.6, 149, 58, -1), (70.6, 293, 50, 1), (298, 285, 46, -1)):
        u = (L(l) - P.Y) / L(1) / h                                            # 0 at the pot, 1 where it has gone
        c = x + s * (5 * u + 5.0 * np.sin(u * 7) * u)
        w = 1.6 + 6.5 * u + 1.6 * np.sin(u * 19)
        q = np.abs(P.X - c) / np.maximum(w, 0.1)
        m = (u > 0) & (u < 1) & (q < 1) & (1.15 - 0.9 * u - 0.45 * q ** 2 > b + 0.5) & (dome(P.X, P.Y) < -3) & (P.ix < 96)
        P.ix[m] = (i + np.floor(u * 15 - q * 1.2 + b * 0.5).astype(int) % 6)[m]
        P.smoke = getattr(P, "smoke", False) | m
    P.front = P.touch & ~(P.smoke & (P.Y / A_ < horizon(P.X)))
    fir(P, 292, 584, 44, 13)
    fir(P, 20, 581, 34, 9)
    return P


def demo(t):
    """The loop: a ski, the square, a lamp, the church roof, over the steeple, down the stair of roofs, home. A shake on the way."""
    t.ball([(262, 506, 0), (226, 526, 0.35), (190, 541, 0.55), (120, 498, 0.78), (82, 468, 0.92), (78, 430, 1.1), (94, 398, 1.25), (100, 366, 1.4), (122, 392, 1.7), (160, 394, 2.0),
            (214, 398, 2.4), (246, 416, 2.65), (268, 410, 2.85), (240, 400, 2.95), (200, 350, 3.12), (206, 304, 3.3), (244, 262, 3.5), (248, 200, 3.75), (236, 146, 4.0), (200, 78, 4.4),
            (160, 62, 4.7), (112, 84, 5.1), (84, 140, 5.5), (74, 190, 5.8), (66, 230, 6.0), (56, 264, 6.15), (74, 200, 6.4), (100, 120, 6.8), (140, 70, 7.2), (180, 70, 7.55), (224, 124, 8.0),
            (248, 190, 8.4), (246, 250, 8.7), (222, 300, 9.0), (201, 322, 9.15), (199, 352, 9.3), (206, 392, 9.6), (228, 406, 9.8), (246, 436, 10.05), (258, 470, 10.3), (268, 498, 10.5), (262, 506, 10.6)])
    t.flips = [(0.56, "right"), (2.86, "right2"), (6.16, "left2")]


def build(out):
    t = Globe(NAME, COMMON, TOP, LOW, height=640, led=[(16, 10, 26), (255, 186, 70)])
    t.title = "DO NOT SHAKE"
    t.dress("bauble")

    def run_pupil(t_):
        t_.zone = "top"
        t_.run("pupil", 14, pupil_frames([1.5, 1.6, 1.8, 2, 2, 1.8, 1.6, 1.5]), 160)
        t_.zone = None
    t.run_pupil = run_pupil
    P = plate(t)
    fall, side = lanes(), lanes(seed=9, count=120, across=True, step=2.7, drift=7)
    G = [("snow", 1), ("snow", 2), ("snow", 3)]
    IC = [("ice", 1), ("ice", 2)]
    t.tones = dict(fall=G, side=G, fallT=[("room", 0), ("room", 1), ("room", 2)], fallL=IC, sideL=IC)
    t.hues = [(255, 48, 40), (255, 190, 40), (60, 224, 110), (90, 150, 255)]
    lab = np.where(P.ix >= 96, P.ix, 0).astype(np.int32)
    rows = np.arange(640)[:, None]
    for nm, z, pl in (("fall", None, fall), ("side", None, side), ("fallT", "top", fall), ("fallL", "low", fall), ("sideL", "low", side)):
        t.zone = z
        tn = t.tones[nm]
        cols = [E.TABLE[E.RAMP0[n] + k] if n != "ice" else t.low_art[E.RAMP0[n] + k - 48] for n, k in tn]
        i = t.run(nm, NF * len(tn), snow_run(cols, way=0 if nm.startswith("side") else 1), 95)
        for k, (n, q) in enumerate(tn):
            m = (P.ix == E.RAMP0[n] + q) & (pl >= 0) & (lab == 0)
            if z:
                m &= (rows < 200) if z == "top" else (rows >= 424)
            lab[m] = (i + k * NF + pl)[m]
    t.zone = None
    t.lab[:] = lab
    art = np.where(P.ix >= 96, 1, P.ix)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    keep = t.lab.copy()
    t.lab[:] = 0
    more = [(94 + 11.0 * k, 428.0 + 2.4 * (k % 2)) for k in range(13)]
    i = t.lights("tree", [(x, y, k % 4, (k * 2 + k // 5) % 3, 90) for k, (x, y) in enumerate(P.bulbs + more)], t.hues, 3, "IN WAVES", r=1.9, glow=4.4, off=0.5)
    t.lab[:] = np.where(t.lab > 0, t.lab, keep)
    for k, (x, _) in enumerate(more):                                          # and again, upside down, in the ice
        h, p = (len(P.bulbs) + k) % 4, ((len(P.bulbs) + k) * 2 + (len(P.bulbs) + k) // 5) % 3
        for j in range(16 + 5 * (k * 7 % 4)):
            w = 0.9
            xx = 160 + (x - 160) * 0.88 + 1.2 * sin(j * 0.7 + 2 * k)
            for u in range(int(round(xx - w)), int(round(xx + w)) + 1):
                y = 500 + j
                if k % 2 == 0 and P.ice[y, u] and j % 4 != 3 and (1.25 - j / 24) > S._B[y % 4, u % 4]:
                    t.lab[y, u] = i + (h * 3 + p) * 2 + (0 if j < 7 and abs(u - xx) < 0.8 else 1)
    for x, y in (D1, D2):
        t.lab[y:y + 48, x:x + 128] = 0
    dd = displays()
    t.display(*D1, dd, 900)
    t.display(*D2, dd, 900)
    t.zone = "low"
    sl = E.wwin(0, 592, 320, 640)
    pl = (P.names["plate"] | False)[592:640]
    # the label's shine: 3 shades of brass x 6 places, one pass and a rest
    br = [t.low_art[E.RAMP0["brass"] + k - 48] for k in range(4)]
    fr = [[K.lerp(br[k], (255, 250, 214), 0.85 * math.exp(-((f / 8 - (p + 0.5) / 6) / 0.13) ** 2) * (0.4 + 0.2 * k) if f < 11 else 0) for k in range(1, 4) for p in range(6)] for f in range(-2, 24)]
    i = t.run("brass", 18, fr, 70)
    q = P.ix[592:640] - E.RAMP0["brass"]
    ph = np.clip(np.floor((E.XW[sl] - 78 + 0.6 * (E.YW[sl] - L(606))) / 170 * 6 + (S.bayer(q.shape, sl) - 0.5) * 0.9), 0, 5).astype(int)
    m = pl & (q >= 1) & (q < 4)
    t.lab[sl][m] = (i + (q - 1) * 6 + ph)[m]
    dd_ = np.hypot(E.XW[sl] - 20, (E.YW[sl] - L(652)) * 1.3)
    t.firelit("oakfire", sl, ~pl & (P.ix[592:640] >= 48), np.clip(1.15 - dd_ / 230, 0, 1), n=14, ms=95)
    t.zone = None
    t.flippers = [dict(key=k, piv=p, len=LEN[k], rest=a, up=b, r0=6, r1=6, art=f) for k, (p, a, b, f) in PIV.items()]
    sprites(t, P)
    scenes(t)
    events(t)
    story(t)
    demo(t)
    for nm, y in (("The sky", 0), ("The hill", 150), ("The square", 292), ("The pond", 440)):
        t.view(nm, y)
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
