#!/usr/bin/env python3
"""STUCK (a PLANNING picture, no asset pipeline). FLOPPY-FLIPPER-CHRISTMAS.md, section 5.

    OPENBLAS_NUM_THREADS=1 python3 stuck.py [outdir]

A tall old house cut open like a doll's house on Christmas Eve, and Santa wedged in its chimney. HOW IT IS PAINTED: every
still thing by class Art, straight into palette indices, one ramp a material (../surf/overunder.py's way). santa() is ONE figure whose
origin is the middle of his face: hung at any line of the flue, with a face, a pair of arms and a pair of legs of his own for each place.
What moves:
  string    the fairy lights, on the eaves, the stairs and the tree       draught   hot air going up the stovepipe, all 500 lines of it
  sparks    what goes up the flue with it                                 stars     the night light's stars, going round the bedroom
  snow, pane   the sky, and every window                                  steps, doors   lamps: twelve stairs, five soot doors
  fire, flare, coals, warm, stove   the parlour                           nose, lantern, fat, moonlit   the roof and the attic
Places are (world x, world line); inside a figure they are TRUE units from its own origin.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmaskit as X  # noqa: E402

S, K, E, C, T = X.S, X.K, X.E, X.C, X.T
TAU, sin, cos, A_ = math.tau, math.sin, math.cos, E.ASPECT
NAME = "stuck"
FL0, FL1, FCX = 230, 308, 269                                                 # the flue, inside, and its middle
RIM, MANTEL, LINTEL, HEARTH = 80, 498, 514, 605                                # the lines he passes

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(20, 12, 26)]),
          ("wall", [(66, 74, 112), (134, 150, 188), (206, 218, 236), (255, 255, 255)]),
          ("wood", [(34, 16, 18), (60, 29, 22), (94, 48, 28), (138, 78, 40), (184, 116, 60), (228, 168, 100)]),
          ("brick", [(54, 20, 28), (100, 38, 36), (152, 64, 48), (200, 104, 74)]),
          ("red", [(82, 6, 28), (148, 14, 34), (214, 34, 42), (250, 98, 78)]),
          ("skin", [(142, 62, 56), (214, 122, 90), (250, 180, 136), (255, 224, 190)]),
          ("gold", [(104, 50, 16), (204, 110, 22), (250, 188, 46), (255, 242, 156)]),
          ("green", [(8, 38, 38), (18, 78, 54), (46, 132, 66), (136, 196, 94)]),
          ("sky", [(9, 11, 40), (17, 25, 70), (30, 47, 106), (54, 82, 150)]),
          ("blue", [(26, 30, 72), (44, 64, 130), (84, 126, 194), (152, 198, 240)]),
          ("soot", [(24, 21, 32), (46, 42, 56), (80, 76, 92), (128, 126, 140)]),
          ("cream", [(110, 76, 74), (166, 126, 104), (216, 182, 144), (248, 230, 192)])]
TOP = [("slate", [(28, 32, 58), (48, 56, 92), (76, 90, 132), (118, 136, 176)]),
       ("dust", [(44, 28, 38), (80, 54, 52), (126, 90, 70), (180, 138, 98)]),
       ("deer", [(64, 32, 32), (114, 66, 42), (168, 110, 66), (220, 172, 118)]),
       ("moon", [(214, 212, 192), (255, 250, 226)]),
       ("teal", [(12, 78, 90), (56, 158, 154)])]
LOW = [("mahog", [(30, 10, 20), (56, 19, 25), (92, 35, 30), (134, 58, 38), (186, 100, 58)]),
       ("stone", [(68, 58, 72), (114, 102, 110), (170, 158, 156)]),
       ("rug", [(66, 12, 44), (126, 28, 62), (206, 104, 92)]),
       ("tile", [(46, 84, 128), (122, 172, 200)]),
       ("plum", [(32, 20, 44), (54, 33, 62), (84, 54, 84)])]
MIX = {"snow": [("blue", 1), ("blue", 2), ("blue", 3), ("wall", 2), ("wall", 3)],
       "iron": [("ink", 0), ("soot", 0), ("soot", 1), ("soot", 2), ("soot", 3), ("wall", 2)],
       "flueb": [("ink", 0), ("soot", 0), ("brick", 0), ("soot", 1), ("brick", 1), ("brick", 2)],
       "beam": [("wood", 0), ("wood", 1), ("wood", 2), ("wood", 3), ("wood", 4), ("wood", 5)],
       "attic": [("ink", 0), ("dust", 0), ("dust", 1), ("dust", 2), ("dust", 3)],
       "paper": [("ink", 0), ("blue", 0), ("blue", 0), ("blue", 1), ("blue", 1), ("blue", 2)],
       "stair": [("ink", 0), ("green", 0), ("soot", 1), ("green", 1), ("green", 2)],
       "beard": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3), ("wall", 3)],
       "black": [("ink", 0), ("soot", 0), ("soot", 1), ("soot", 2)],
       "boot": [("ink", 0), ("ink", 0), ("soot", 0), ("soot", 1), ("wall", 1)],
       "coal": [("ink", 0), ("soot", 0), ("soot", 1), ("soot", 3)],
       "catw": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3), ("wall", 3)],
       "catb": [("ink", 0), ("soot", 0), ("soot", 1), ("soot", 2), ("soot", 3)],
       "panel": [("ink", 0), ("mahog", 0), ("mahog", 1), ("mahog", 2), ("mahog", 3), ("mahog", 4)],
       "leather": [("wood", 0), ("brick", 1), ("wood", 3), ("wood", 4), ("wood", 5)],
       "fatty": [("gold", 1), ("cream", 2), ("gold", 3), ("cream", 3), ("wall", 3)],
       "brass": [("gold", 0), ("gold", 1), ("gold", 2), ("gold", 3)],
       "hair": [("brick", 1), ("gold", 0), ("gold", 1), ("wood", 5)]}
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
        self.names, self.touch = {}, np.zeros((self.h, self.w), bool)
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


    def sprite(self, t, name, keep=None):
        px = self.ix.copy()
        if keep is not None:
            px[~keep] = 0
        ys, xs = np.nonzero(px)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        t.sprites[name] = dict(x=int(self.x0 + x0), y=int(self.y0 + y0), px=px[y0:y1, x0:x1].astype(np.uint8))


# ================================================================================================ Santa ==
def strokes(A, lines, rp, k, r=0.5, clip=None):
    n = len(ramp(rp)) - 1
    for q in lines:
        A.put(strand(q, r, r) if len(q) > 2 else cap(q, r), rp, k / n, clip=clip)


def ragged(x, y, a, b, seed=4):
    return lambda X_, Y_: np.hypot((X_ - x) / a, (Y_ - y) / b) + 0.7 * S.noise(X_ * 3, Y_ * 3, 5, seed) < 1.15


def eye(A, x, y, a, b, gaze=(0, 0), lid=0.0, low=0.0, pupil=2.3, iris="blue", skin_="skin", v=0.66, slant=0.0):
    """An eye with a lid: lid 0 wide open, 1 shut. gaze -1..1."""
    A.put(ell(x, y, a, b), "wall", 1.0, 0.9, name="ey")
    A.put(ell(x + a * 0.6, y + b * 0.8, a, b * 0.8), "wall", 0.67, clip="ey")
    A.put(ell(x, y, a - 0.6, b - 0.6), "wall", 1.0, clip="ey")
    px, py = x + gaze[0] * (a - pupil * 0.8), y + gaze[1] * (b - pupil * 0.8)
    A.put(ell(px, py, pupil + 0.7, pupil + 0.8), iris, 0.5, clip="ey")
    A.put(ell(px, py, pupil * 0.75, pupil * 0.8), "ink", 0, clip="ey")
    A.dot(px - 1.0, py - 1.2, "wall", 3)
    if lid:
        y1 = y - b + 2 * b * lid
        A.put(poly([(x - a - 2, y - b - 2), (x + a + 2, y - b - 2), (x + a + 2, y1 + slant * a), (x - a - 2, y1 - slant * a)]), skin_, v, clip="ey")
        A.put(cap([(x - a, y1 - slant * a), (x + a, y1 + slant * a)], 0.55), "ink", 0, clip="ey")
    if low:
        y1 = y + b - 2 * b * low
        A.put(box(x - a - 2, y1, x + a + 2, y + b + 2), skin_, v, clip="ey")
        A.put(cap([(x - a, y1), (x + a, y1)], 0.5), skin_, 0.0, clip="ey")


FACES = {  # eyes, gaze, lid, brow (inner end up +), mouth, extras
    "worried": dict(gaze=(-0.7, 0.35), lid=0.0, brow=4.0, mouth="wobble"),
    "look": dict(gaze=(-0.85, -0.2), lid=0.18, brow=3.0, mouth="small"),
    "plead": dict(gaze=(0.0, 0.7), lid=0.0, brow=5.0, mouth="o"),
    "squash": dict(shut="><", brow=-2.0, mouth="grit", red=1),
    "bulge": dict(gaze=(0.0, -0.9), lid=0.0, brow=2.0, mouth="o", big=1.18, small=1),
    "dubious": dict(gaze=(-0.9, 0.5), lid=0.42, lid2=0.16, brow=-1.0, mouth="wry"),
    "hold": dict(gaze=(-0.2, -0.6), lid=0.0, low=0.24, brow=3.5, mouth="puff", red=1, puff=1),
    "laugh": dict(shut="^^", brow=3.0, mouth="laugh", red=1),
    "yell": dict(gaze=(0.0, 0.0), lid=0.0, brow=4.5, mouth="yell", big=1.2, small=1, red=1),
    "hot": dict(gaze=(0.5, 0.9), lid=0.0, brow=3.0, mouth="yell", big=1.1, small=1, red=1),
    "tired": dict(gaze=(-0.6, 0.6), lid=0.45, brow=2.0, mouth="wry"),
    "happy": dict(shut="^^", brow=2.0, mouth="smile"),
    "wink": dict(gaze=(-0.5, 0.2), lid=0.1, shut="w", brow=1.0, mouth="smile"),
}


def santa_face(A, look="worried", smut=0, blink=False):
    """His face, beard and all; origin between his cheeks. 48 wide, from the hat's brim at -17 to the beard's tip at 44."""
    f = FACES[look]
    red, puff = f.get("red"), f.get("puff")
    # beard, behind everything: a heap of curls, lit from the left
    B = blob((-21, -8), (-25, 4), (-26, 16), (-23, 27), (-16, 36), (-8, 41), (-1, 47), (7, 41), (15, 37), (22, 28), (26, 16), (25, 4), (21, -8), (0, -2))
    A.put(B, "beard", lambda x, y: 0.80 - 0.010 * x - 0.004 * (y - 10) + 0.10 * np.sin(x * 0.55 + 1.6 * np.sin(y * 0.16)), 1.3, lit=0.22, fall=7, dith=0.35, name="bd")
    strokes(A, [[(-18, 14), (-19, 24), (-13, 33)], [(-11, 20), (-12, 30), (-6, 38)], [(-3, 24), (-4, 34), (0, 42)], [(6, 22), (8, 31), (4, 38)], [(13, 18), (16, 27), (11, 34)], [(20, 10), (21, 20), (18, 27)]], "wall", 1, 0.5, "bd")
    strokes(A, [[(-16.6, 14), (-17.4, 23), (-12, 31)], [(-9.6, 20), (-10.4, 29), (-5, 36)], [(-1.6, 24), (-2.4, 33), (1, 39)]], "wall", 3, 0.6, "bd")
    # head
    sk = (lambda x, y: 0.72 - 0.012 * x - 0.004 * y)
    A.put(ell(0, -2, 20.5, 21), "skin", sk, 1.2, lit=0.18, fall=8, dith=0.25, name="hd")
    # the beard comes up over the cheeks at both sides
    for s in (-1, 1):
        A.put(blob((23 * s, -14), (15.6 * s, -12), (16.6 * s, 0), (13 * s, 9), (4 * s, 15), (6 * s, 24), (26 * s, 22), (26 * s, 4)), "beard", 0.85 if s < 0 else 0.60, 0, lit=0.2, dith=0.4, clip="hd+bd" if 0 else None)
        A.put(strand([(18.6 * s, -10), (19.4 * s, 0), (16.6 * s, 10)], 0.5, 0.5), "wall", 0.34 if s > 0 else 0.67)
    # mouth, below where the moustache will lie
    m = f["mouth"]
    if m in ("yell", "laugh"):
        h = 9.5 if m == "yell" else 7.0
        A.put(blob((-10, 10), (0, 9), (10, 10), (8.6, 10 + h), (0, 12 + h * 1.45), (-8.6, 10 + h)), "ink", 0, 1.0, line="red", name="mo")
        A.put(ell(0, 13 + h * 1.35, 6.4, 5.6), "red", 0.72, clip="mo", lit=0.2)
        A.put(box(-7, 9, 7, 12.4), "wall", 1.0, clip="mo")
    elif m == "o":
        A.put(ell(0, 17, 4.0, 4.6), "ink", 0, 0.9, line="red")
    elif m == "grit":
        A.put(box(-8.4, 12, 8.4, 19.6, 2.4), "wall", 1.0, 1.1, name="mo")
        strokes(A, [[(-4.4, 11), (-4.4, 21)], [(0, 11), (0, 21)], [(4.4, 11), (4.4, 21)], [(-9, 15.8), (9, 15.8)]], "wall", 1, 0.45, "mo")
    elif m == "puff":
        A.put(ell(0, 15.5, 2.6, 2.0), "red", 0.4, 0.8)
    elif m == "smile":
        A.put(blob((-8, 11), (8, 11), (5.4, 17.4), (0, 19), (-5.4, 17.4)), "red", 0.05, 0.8, name="mo") and A.put(ell(0, 19, 4.4, 2.6), "red", 0.9, clip="mo")
    elif m == "wobble":
        A.put(strand([(-6, 17), (-3, 14.6), (0, 16.6), (3, 14.6), (6, 17)], 1.0, 1.0), "red", 0.10)
    elif m == "wry":
        A.put(strand([(-5, 17), (0, 16), (6, 13.6)], 0.9, 0.9), "red", 0.10)
    else:
        A.put(strand([(-3.4, 16.4), (0, 15), (3.4, 16.4)], 1.0, 1.0), "red", 0.10)
    # cheeks
    for s in (-1, 1):
        r = (8.4, 7.6) if puff else (5.4, 4.4)
        x, y = (13.6 * s, 6.5) if puff else (11.8 * s, 5.6)
        if puff:
            A.put(ell(x, y, *r), "skin", 0.66, 1.0, lit=0.3, fall=6)
        A.put(ell(x, y + 0.4, r[0] - 1.0, r[1] - 1.0), "red" if red else "skin", (0.95 if s < 0 else 0.86) if red else 0.36, clip=None if puff else "hd", dith=0.7)
        A.put(ell(x - 1.6, y - 1.8, 1.7, 1.0), "skin", 1.0)
    # eyes
    k, small = f.get("big", 1.0), f.get("small")
    for s in (-1, 1):
        x, y, a, b = 7.4 * s, -5.6, 6.0 * k, 6.6 * k
        sh = f.get("shut")
        if sh == "w":
            sh = "^^" if s > 0 else None
        if blink and not sh:
            sh = "__"
        if sh:
            q = {"><": [(-4.4 * s + x, y - 3.4), (x + 3.4 * -s + 6 * -s * 0, y + 0.2), (-4.4 * s + x, y + 3.6)], "^^": [(x - 4.8, y + 1.6), (x, y - 2.8), (x + 4.8, y + 1.6)],
                 "__": [(x - 4.6, y + 0.4), (x, y + 2.2), (x + 4.6, y + 0.4)]}[sh]
            if sh == "><":
                q = [(x + 4.6 * s, y - 3.6), (x - 4.2 * s, y + 0.4), (x + 4.6 * s, y + 4.0)]
                A.put(cap(q, 1.0), "ink", 0)
            else:
                A.put(strand(q, 1.0, 1.0), "ink", 0)
            if sh == "__":
                A.put(strand([(x - 4.0, y - 2.4), (x, y - 3.2), (x + 4.0, y - 2.4)], 0.5, 0.5), "skin", 0.0)
        else:
            eye(A, x, y, a, b, f["gaze"], f.get("lid2", f.get("lid", 0)) if s > 0 else f.get("lid", 0), f.get("low", 0), 1.7 if small else 2.3, "blue", v=0.6)
        # brows: tufts of white
        u = f["brow"]
        yy = y - b - 1.6
        A.put(blob((x - 6.4, yy + (u if s > 0 else 0) * -0.0 + (-u * 0.45 if s > 0 else u * 0.45)), (x, yy - 3.4), (x + 6.4, yy + (u * 0.45 if s > 0 else -u * 0.45)), (x + 5, yy + 2.4 + (u * 0.45 if s > 0 else -u * 0.45)), (x, yy + 0.4), (x - 5, yy + 2.4 + (-u * 0.45 if s > 0 else u * 0.45))), "wall", 1.0, 1.0)
    # moustache: two big curls, then the nose on top of them
    for s in (1, -1):
        A.put(blob((0, 7), (7 * s, 5.4), (14 * s, 8), (20 * s, 6.4), (24 * s, 9), (20 * s, 14.4), (12 * s, 15.8), (4 * s, 13.6), (0, 11)), "beard", 0.98 if s < 0 else 0.76, 1.0, lit=0.25, fall=4, dith=0.3, name="mu")
        strokes(A, [[(5 * s, 9), (11 * s, 11.4), (18 * s, 10.6)]], "wall", 1 if s > 0 else 2, 0.45, "mu")
    A.put(ell(0, 3.4, 6.0, 5.2), "red" if red else "skin", 0.80 if red else 0.44, 1.1, lit=0.32, fall=5, dith=0.4)
    A.put(ell(-2.0, 1.4, 1.7, 1.2), "skin", 1.0)
    if smut:
        for x, y, a, b in ((-13, 6, 5, 3.4), (10, -10, 5, 2.4), (15, 2, 3, 4), (-3, 7, 3, 1.6), (12, 26, 5, 6), (-14, 24, 4, 5), (-6, 36, 4, 3))[:smut]:
            A.put(ell(x, y, a, b, x * 3), "soot", 0.36, 0, mask=ragged(x, y, a, b))


def santa_hat(A, kind="flue"):
    o = A.sub(0, -4.4)
    _hat(A, kind)
    A.o = o


def _hat(A, kind):
    """flue: folded over by the bricks; up: as it should be, bobble to the right; ball: something has landed on it."""
    if kind == "up":
        H = blob((-20, -15), (-18, -27), (-11, -37), (2, -43), (15, -42), (25, -34), (31, -24), (27, -21), (20, -27), (21, -15))
        bob = (30, -20)
    elif kind == "ball":
        H = blob((-23, -15), (-26, -22), (-20, -27), (-9, -23), (0, -21.5), (9, -23), (21, -27), (27, -22), (23, -15))
        bob = (30, -17)
    elif kind == "jump":
        H = blob((-20, -15), (-17, -27), (-9, -40), (-1, -52), (4, -53), (8, -42), (17, -28), (21, -15))
        bob = (2, -56)
    else:
        H = blob((-20, -15), (-19, -26), (-13, -34), (-2, -38), (8, -35), (15, -28), (17, -20), (21, -15))
        bob = (16.5, -25)
    A.put(H, "red", lambda x, y: 0.62 - 0.012 * x, 1.2, lit=0.34, fall=8, dith=0.3, name="ht")
    if kind == "up":
        strokes(A, [[(-8, -34), (-3, -30), (4, -31)], [(8, -39), (12, -33), (19, -31)], [(-14, -24), (-9, -22), (-4, -23)]], "red", 0, 0.6, "ht")
    elif kind == "ball":
        strokes(A, [[(-18, -24), (-14, -19)], [(18, -24), (14, -19)], [(-8, -22), (0, -19), (8, -22)]], "red", 0, 0.7, "ht")
    else:
        strokes(A, [[(-12, -31), (-4, -27), (8, -29)], [(-15, -22), (-5, -20), (6, -23)]], "red", 0, 0.7, "ht")
        strokes(A, [[(-11, -29.4), (-4, -25.4), (6, -27)]], "red", 3, 0.6, "ht")
    def fluff(x0, x1, y, r, bow=0.0, seed=0):
        n = int((x1 - x0) / 5)
        s_ = None
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            q = ell(x, y + bow * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) + 0.7 * sin(k * 2.3 + seed), r, r * 0.95)
            s_ = q if s_ is None else s_ | q
        return s_
    A.put(fluff(-20, 20, -15.5, 4.6, -2.0), "beard", lambda x, y: 0.90 - 0.011 * x - 0.03 * (y + 15), 1.1, lit=0.25, fall=4, dith=0.4, name="br")
    A.put(ell(bob[0], bob[1], 6.6, 6.4), "beard", lambda x, y: 0.85 - 0.02 * (x - bob[0]), 1.1, lit=0.3, fall=5, dith=0.4, name="bb")
    strokes(A, [[(bob[0] - 2, bob[1] + 1), (bob[0], bob[1] + 3), (bob[0] + 3, bob[1] + 2)]], "wall", 1, 0.5, "bb")


def mitten(A, x, y, rot=0.0, flat=False, sc=1.0, flip=False):
    """A green mitten, its cuff toward +y (down) at the origin; thumb to the right."""
    o = A.sub(x, y, rot, sc, flip)
    A.put(blob((3, -4), (9, -8), (10.4, -4), (6, 1)), "green", 0.52, 1.1, lit=0.3, fall=3)
    A.put(blob((-6, 0), (-7.4, -8), (-5.6, -15), (0, -17), (5.4, -14.6), (6.6, -8), (5.6, 0)), "green", 0.62, 1.1, lit=0.36, fall=5, dith=0.3, name="mt")
    strokes(A, [[(-2, -14), (-2.4, -8)], [(2, -14), (2, -9)]], "green", 0, 0.45, "mt") if flat else None
    A.put(blob((-7.6, 4), (-8.4, 0), (-6, -3), (0, -3.6), (6, -3), (8.4, 0), (7.6, 4), (0, 5)), "beard", 0.9, 1.1, lit=0.3, fall=4, name="cf")
    strokes(A, [[(-3, 3), (-2.6, 0)], [(2.6, 3), (3, 0)]], "wall", 1, 0.45, "cf")
    A.o = o


def boot(A, x, y, rot=0.0, side=1, sc=1.0, sole=False):
    """One black boot hanging from (x, y); its toe points out to `side`."""
    o = A.sub(x, y, rot, sc, side < 0)
    A.put(blob((-7, 0), (7, 0), (7.4, 12), (9, 17), (17, 18.6), (21, 23), (20.6, 28.4), (8, 29), (-6.4, 29), (-8.4, 24), (-7.6, 12)), "boot", 0.5, 1.2, line="ink", lit=0.5, fall=6, dith=0.3, name="bt")
    A.put(strand([(-4, 4), (-4.4, 14), (-4, 22)], 1.1, 0.8), "soot", 1.0, clip="bt")
    A.put(strand([(11, 21), (16, 22.4), (18, 25)], 0.8, 0.6), "wall", 0.67, clip="bt")
    A.put(box(-9, 26.8, 22, 32), "wood", 0.5, clip="bt") if not sole else None
    A.put(strand([(-9, 27), (6, 27.4), (22, 27)], 0.6, 0.6), "soot", 0.7, clip="bt")
    A.put(blob((-8.6, 3), (-9.4, -2), (-6, -5), (0, -5.6), (6, -5), (9.4, -2), (8.6, 3), (0, 4.4)), "beard", 0.88, 1.1, lit=0.3, fall=4, name="cf")
    strokes(A, [[(-4, 2.6), (-3.6, -1)], [(1.6, 3), (2, -1)], [(6, 2), (6, -1)]], "wall", 1, 0.45, "cf")
    A.o = o


def sockfoot(A, x, y, rot=0.0, side=1, wig=0.0):
    """The other boot has come off: a striped sock with a big toe through it."""
    o = A.sub(x, y, rot, 1.0, side < 0)
    for k, (tx, ty, r) in enumerate(((22, 21.4 - wig, 3.4), (23.6, 26, 2.4))):
        A.put(ell(tx, ty, r + 0.4, r), "skin", 0.85, 1.0, lit=0.3, fall=3)
    A.put(ell(23.4, 20.2 - wig, 1.4, 1.2), "skin", 1.0)
    A.put(blob((-6, 0), (6, 0), (6.6, 12), (9, 17), (18, 17.6), (21, 21), (20.6, 27), (8, 29), (-5.4, 28), (-7, 22), (-6.6, 12)), "wall", 0.98, 1.2, lit=0.35, fall=5, name="sk")
    for k in range(4):
        A.put(box(-9, 2 + 5.4 * k, 9, 4.8 + 5.4 * k), "green", 0.62, clip="sk")
    A.put(poly([(12, 14), (15.4, 14), (15.4, 32), (12, 32)]), "green", 0.62, clip="sk")
    A.put(ell(-3, 26, 5, 4), "red", 0.66, clip="sk")
    A.o = o


def santa(A, look="worried", hat="flue", arms="up", legs="hang", smut=0, grease=0, hot=0, blink=False, k=0):
    """All of him, 184 units (153 lines) from hat to boots and 76 wide, as the bricks have made him. Origin: the middle of his face.
    arms: up (flat against the bricks), rim (none here: roof() lays them on the pot), wave, pull. legs: hang, kick, tickle, tuck."""
    # legs and boots
    jig = {"hang": ((-15, 108, 6, -1), (15, 108, -6, 1)), "kick": ((-15, 106 - 7 * k, 14 - 20 * k, -1), (14, 106 - 7 * (1 - k), -(14 - 20 * (1 - k)), 1)),
           "tickle": ((-10, 104, 10 - 8 * k, -1), (15, 107, -6, 1)), "tuck": ((-14, 97 - 2 * k, 34, -1), (14, 95 + 2 * k, -34, 1))}[legs]
    for x, y, rot, s in jig:
        A.put(strand([(11 * s, 88), (14 * s, 98), (x, y)], 12.5, 9.0), "red", 0.52 if s < 0 else 0.36, 1.2, lit=0.34, fall=7, dith=0.3, name="lg%d" % s)
        strokes(A, [[(9 * s, 98), (14 * s, 101), (19 * s, 98)]], "red", 0, 0.6, "lg%d" % s)
        if hot:                                                               # singed, with the long johns looking through
            A.put(blob((8 * s, 92), (15 * s, 90), (19 * s, 96), (15 * s, 101), (9 * s, 99)), "ink", 0, 0.8, clip="lg%d" % s, name="hole")
            A.put(blob((9.4 * s, 93.4), (15 * s, 91.6), (17.4 * s, 96), (14.4 * s, 99), (10 * s, 98)), "wall", 0.98, name="hole")
            A.put(ell(13.4 * s, 95.4, 1.6), "red", 0.8)
    for x, y, rot, s in jig:
        if legs == "tickle" and s < 0:
            sockfoot(A, x, y, rot, s, 1.6 * k)
        else:
            boot(A, x, y, rot, s, 0.96)
    # arms, up on either side of his head with the palms flat on the brick
    if arms in ("up", "slip"):
        for s in (-1, 1):
            d = 3 * (k if s > 0 else 1 - k) if arms == "slip" else 0
            A.put(strand([(24 * s, 42), (33 * s, 26), (32 * s, 6), (31 * s, -10 + d)], 9.5, 6.6), "red", 0.60 if s < 0 else 0.40, 1.2, lit=0.36, fall=6, dith=0.3, name="ar%d" % s)
            strokes(A, [[(27 * s, 14), (31 * s, 17), (37 * s, 15)], [(28 * s, 25), (32 * s, 28), (38 * s, 25)]], "red", 0, 0.6, "ar%d" % s)
            mitten(A, 30.6 * s, -16 + d, 4 * s, True, 0.95, s > 0)
    # his middle, and the brick on either side of it
    BL = blob((-26, 30), (-35, 38), (-38, 50), (-38.6, 64), (-37, 78), (-30, 90), (-12, 97), (12, 97), (30, 90), (37, 78), (38.6, 64), (38, 50), (35, 38), (26, 30), (0, 26))
    A.put(BL, "red", lambda x, y: 0.60 - 0.0085 * x - 0.0035 * (y - 60) - 0.10 * (np.abs(x) > 30), 1.3, lit=0.30, fall=14, dith=0.45, name="bl")
    strokes(A, [[(-34, 44), (-28, 48), (-22, 47)], [(34, 44), (28, 48), (23, 47)], [(-37, 60), (-31, 62), (-26, 60)], [(37, 60), (31, 62), (26, 60)], [(-31, 84), (-24, 82), (-18, 85)], [(31, 84), (24, 82), (18, 85)]], "red", 0, 0.65, "bl")
    A.put(blob((-26, 40), (-17, 35), (-14, 42), (-20, 52), (-28, 54)), "red", 0.95, clip="bl", dith=0.8)
    # the fur down his front, the hem
    A.put(blob((-5, 28), (5, 28), (6.4, 50), (6.8, 66), (6, 96), (-6, 96), (-6.8, 66), (-6.4, 50)), "beard", 0.86, 0.8, lit=0.3, fall=4, dith=0.4, clip="bl", name="fr")
    hem = None
    for q in range(13):
        x = -33 + 5.5 * q
        e = ell(x, 91.5 + 6.0 * (1 - (x / 34) ** 2), 4.8, 4.4)
        hem = e if hem is None else hem | e
    A.put(hem, "beard", lambda x, y: 0.88 - 0.008 * x, 1.1, lit=0.28, fall=4, dith=0.4, name="hm")
    # belt
    A.put(poly([(-40, 66), (-20, 70.5), (0, 72), (20, 70.5), (40, 66), (40, 75.5), (20, 80), (0, 81.6), (-20, 80), (-40, 75.5)]), "boot", 0.42, 0.9, clip="bl", lit=0.4, fall=4, name="be")
    strokes(A, [[(-36, 68.6), (-20, 72.4), (-10, 73.2)]], "soot", 3, 0.55, "be")
    A.put(box(-10.5, 66.5, 10.5, 86, 2.5) - box(-6, 71, 6, 81.4, 1.2), "gold", lambda x, y: 0.72 - 0.02 * x - 0.012 * (y - 76), 1.1, lit=0.5, fall=3)
    A.put(cap([(-1, 76.4), (8, 76.4)], 1.3), "gold", 0.95, 0.6)
    if grease:                                                                 # goose fat: running down him in the light
        G = blob((-37, 46), (-31, 33), (-14, 28), (14, 28), (31, 33), (38, 46), (32, 50), (22, 45), (10, 42), (-8, 41), (-20, 46), (-32, 52))
        for x, a, b, q in ((-34, 44, 78, 3.0), (-27, 40, 58, 2.6), (-20, 40, 68, 2.8), (-12, 38, 50, 2.2), (15, 40, 57, 2.6), (22, 40, 72, 2.9), (29, 42, 54, 2.3), (35, 44, 66, 2.8)):
            G = G | taper((x, a), (x * 0.99, b), q * 1.1, q * 0.72) | ell(x * 0.99, b + 1.4, q, q * 1.15)
        A.put(G, "fatty", lambda x, y: 0.46 - 0.004 * x + 0.12 * np.sin(x * 0.5 + y * 0.13), 0.9, line="gold", lit=0.55, fall=3, dith=0.4, clip="bl")
        for x, a, b in ((-35, 48, 72), (-21, 44, 62), (-28, 44, 50), (21, 46, 66), (14, 45, 52), (34, 50, 60)):
            A.put(cap([(x - 0.6, a), (x - 0.4, b)], 0.55), "wall", 1.0)
        A.put(blob((-26, 34), (-12, 30), (2, 30), (-10, 33), n=4), "wall", 1.0, clip="bl")
        A.put(blob((-33, 88), (-30.6, 93), (-33, 96), (-35.4, 93), n=3) | blob((22, 79), (24, 83), (22, 86), (20, 83), n=3), "fatty", 0.6, 0.8, line="gold")
    if arms != "none":
        santa_face(A, look, smut, blink)
        santa_hat(A, hat)
        if hot or look in ("hold", "squash"):                                  # drops flying off his brow
            for x, y in ((-25, -22), (26, -24), (-29, -32), (30, -30)):
                A.put(blob((x, y - 3), (x + 1.8, y + 1), (x, y + 2.6), (x - 1.8, y + 1), n=3), "blue", 0.95, 0.6)


def roof_arms(A, k=0):
    """His arms over the edge of the pot, elbows out; drawn over the pot's rim. Origin: the middle of his face."""
    for s in (-1, 1):
        A.put(strand([(24 * s, 27), (40 * s, 26), (50 * s, 36)], 10.0, 8.4), "red", 0.60 if s < 0 else 0.42, 1.2, lit=0.36, fall=7, dith=0.3, name="ra%d" % s)
        strokes(A, [[(33 * s, 20), (35 * s, 26), (33 * s, 32)], [(42 * s, 22), (43 * s, 27)]], "red", 0, 0.6, "ra%d" % s)
        A.put(strand([(50 * s, 36), (40 * s, 40), (30 * s, 40)], 8.4, 7.0), "red", 0.66 if s < 0 else 0.50, 1.2, lit=0.36, fall=6, dith=0.3)
        mitten(A, 25 * s, 40.5 + (1.5 * k if s > 0 else 0), -88 * s, True, 0.95, s > 0)


def roof_shoulders(A):
    A.put(blob((-38, 44), (-36, 24), (-24, 14), (0, 12), (24, 14), (36, 24), (38, 44)), "red", lambda x, y: 0.55 - 0.008 * x, 1.3, lit=0.3, fall=9, dith=0.4)


def out_santa(A, look="happy", k=0):
    """Sat in the grate among it all: soles to us, belly in his lap, black as the cat. Origin: the middle of his face. 116 wide."""
    for s in (-1, 1):                                                          # legs, coming at us
        A.put(strand([(20 * s, 62), (34 * s, 70), (44 * s, 78)], 13, 11), "red", 0.55 if s < 0 else 0.38, 1.3, lit=0.34, fall=8, dith=0.3)
        o = A.sub(47 * s, 78, 8 * s + 4 * k * s)
        A.put(blob((-12, 2), (-12, -7), (0, -11), (12, -7), (12, 2), (0, 6)), "beard", 0.88, 1.2, lit=0.3, fall=5)
        A.put(blob((-10, -2), (-11, -14), (-5, -22), (5, -22), (11, -14), (10, -2), (9.4, 8), (6, 14), (-6, 14), (-9.4, 8)), "boot", 0.36, 1.3, lit=0.5, fall=4, name="so")
        A.put(blob((-7, 0), (-8, -12), (-3.6, -18.6), (3.6, -18.6), (8, -12), (7, 0), (0, 2)), "wood", 0.55, lit=0.3, fall=4, clip="so")
        A.put(box(-7, 5, 7, 12, 3), "wood", 0.40, clip="so", lit=0.3, fall=3)
        for y in (-13, -8, -3):
            A.put(cap([(-4.4, y), (4.4, y)], 0.6), "wood", 0.2, clip="so")
        A.o = o
    BL = blob((-22, 26), (-33, 36), (-39, 52), (-38, 68), (-24, 79), (0, 82), (24, 79), (38, 68), (39, 52), (33, 36), (22, 26), (0, 22))
    A.put(BL, "red", lambda x, y: 0.60 - 0.0085 * x - 0.0035 * (y - 56), 1.3, lit=0.32, fall=14, dith=0.45, name="bl")
    strokes(A, [[(-31, 42), (-26, 46), (-20, 45)], [(31, 42), (26, 46), (20, 45)]], "red", 0, 0.65, "bl")
    A.put(blob((-5, 24), (5, 24), (7, 46), (7.6, 62), (7, 82), (-7, 82), (-7.6, 62), (-7, 46)), "beard", 0.86, 0.8, lit=0.3, fall=4, dith=0.4, clip="bl")
    A.put(poly([(-42, 58), (-20, 65), (0, 67), (20, 65), (42, 58), (42, 67), (20, 74.4), (0, 76.6), (-20, 74.4), (-42, 67)]), "boot", 0.42, 0.9, clip="bl", lit=0.4, fall=4, name="be")
    A.put(box(-10.5, 61.5, 10.5, 81, 2.5) - box(-6, 66, 6, 76.4, 1.2), "gold", lambda x, y: 0.72 - 0.02 * x - 0.012 * (y - 71), 1.1, lit=0.5, fall=3)
    A.put(cap([(-1, 71.4), (8, 71.4)], 1.3), "gold", 0.95, 0.6)
    for s in (-1, 1):                                                          # both arms up: he is out
        y = (-14, -20)[(k + (s > 0)) % 2]
        A.put(strand([(26 * s, 36), (42 * s, 26), (47 * s, 8 + y * 0.4), (46 * s, y + 6)], 10, 7), "red", 0.60 if s < 0 else 0.42, 1.2, lit=0.36, fall=7, dith=0.3, name="ra")
        strokes(A, [[(36 * s, 24), (41 * s, 28), (46 * s, 27)]], "red", 0, 0.6, "ra")
        mitten(A, 46 * s, y, 6 * s, True, 1.0, s > 0)
    santa_face(A, look, 6)
    santa_hat(A, "up")


# ============================================================================================ the cat ==
def cat_head(A, coat="catw", look="up", eyes="wide"):
    """Origin between the eyes; 38 wide at the cheeks, the ears' tips at -23."""
    b_ = coat == "catb"
    for s in (-1, 1):
        A.put(blob((2.6 * s, -9.6), (8.6 * s, -17), (14.4 * s, -23), (16.4 * s, -12), (16 * s, -1), (8 * s, -4), n=4), coat, 0.72 if s < 0 else 0.52, 1.2, lit=0.3, fall=4, name="ear")
        A.put(blob((6.6 * s, -9.4), (13 * s, -18.6), (14 * s, -6), n=3), "skin", 0.0 if b_ else 0.40, clip="ear")
        A.put(strand([(6.4 * s, -8), (9.6 * s, -12), (10.4 * s, -8)], 0.7, 0.4), coat, 0.9 if not b_ else 0.7, clip="ear")
    A.put(blob((-18.4, 3.4), (-16, -4), (-9.4, -10), (0, -11.4), (9.4, -10), (16, -4), (18.4, 3.4), (19.6, 8), (14, 9.6), (9, 13), (0, 14.4), (-9, 13), (-14, 9.6), (-19.6, 8)), coat,
          lambda x, y: (0.60 if b_ else 0.84) - 0.013 * x - 0.010 * y, 1.2, lit=0.26, fall=6, dith=0.35, name="hd")
    strokes(A, [[(-3.0, -11), (-2.2, -6.6)], [(0, -11.4), (0, -7.4)], [(3.0, -11), (2.2, -6.6)], [(-17, 5.4), (-12.6, 6.4)], [(17, 5.4), (12.6, 6.4)]], coat, 3 if b_ else 1, 0.45, "hd")
    gz = dict(up=(0.25, -0.75), you=(0, 0.1), side=(0.8, 0.1), down=(0, 0.7))[look] if isinstance(look, str) else look
    for s in (-1, 1):
        x, y = 7.2 * s, -0.8
        if eyes == "shut":
            A.put(strand([(x - 4.4, y - 0.4), (x, y + 2.4), (x + 4.4, y - 0.4)], 0.9, 0.9), "gold" if b_ else "ink", 0.66 if b_ else 0)
            continue
        iris = "gold" if b_ else "green"
        E_ = blob((x - 5.2 * s, y + 2.6), (x - 2 * s, y - 4.6), (x + 5.2 * s, y - 4.0), (x + 4.4 * s, y + 3.4), (x, y + 5.0), n=5) if eyes == "wide" else blob((x - 5.2 * s, y + 2.4), (x - 1 * s, y - 2.2), (x + 5.4 * s, y - 2.6), (x + 3.4 * s, y + 3.4), n=5)
        A.put(E_, iris, 1.0, 1.0, name="ey")
        A.put(ell(x, y + 3.4, 5, 3), iris, 0.67, clip="ey")
        cx, cy = x + gz[0] * 2.2, y + 0.2 + gz[1] * 2.0
        A.put(ell(cx, cy, *((2.8, 3.4) if eyes == "wide" else (1.2, 3.6))), "ink", 0, clip="ey")
        if eyes == "wide":
            A.put(ell(cx - 1.1, cy - 1.4, 1.1, 1.0), "wall", 1.0, clip="ey")
        else:
            A.dot(cx - 1.6, cy - 1.0, "wall", 3)
            A.put(strand([(x - 5.6 * s, y + 1.0), (x - 1 * s, y - 2.6), (x + 6 * s, y - 3.0)], 1.0, 1.0), coat, 0.0)
    A.put(ell(-3.6, 7.6, 4.8, 3.8) | ell(3.6, 7.6, 4.8, 3.8), coat, 0.72 if b_ else 1.0, dith=0.2, name="mz")
    A.put(blob((-2.6, 3.4), (2.6, 3.4), (0, 6.2), n=3), "skin" if b_ else "red", 0.33 if b_ else 1.0, 0.6)
    A.put(strand([(-5, 9.4), (-2.4, 10.6), (0, 7.8), (2.4, 10.6), (5, 9.4)], 0.55, 0.55), "soot" if b_ else "ink", 1.0 if b_ else 0)
    for s in (-1, 1):
        A.dot(5.4 * s, 7.4, coat, 1), A.dot(7 * s, 8.6, coat, 1)
        for a, b in ((6.4, 3.6), (8.0, 8.4), (9.4, 12.4)):
            A.put(cap([(9.6 * s, a), (23.5 * s, b)], 0.4), "wall", 1.0 if b_ else 0.34)


def cat_sit(A, coat="catw", look="up", eyes="wide", smudge=0, k=0):
    """Soot, sitting, square to us with her tail round her feet. Origin between her eyes; 48 wide, 52 tall below them."""
    b_ = coat == "catb"
    dk = 0 if b_ else 1
    A.put(blob((-10, 10), (10, 10), (13, 20), (19, 30), (23, 40), (20, 48), (0, 50), (-20, 48), (-23, 40), (-19, 30), (-13, 20)), coat, lambda x, y: (0.52 if b_ else 0.74) - 0.013 * x - 0.004 * (y - 28), 1.3, lit=0.32, fall=8, dith=0.4, name="bo")
    for s in (-1, 1):                                                          # haunches, round
        A.put(ell(15 * s, 40, 8.6, 9.6), coat, (0.56 if b_ else 0.86) - 0.12 * (s > 0), clip="bo", lit=0.3, fall=5, dith=0.3)
        strokes(A, [[(9.6 * s, 47), (7.4 * s, 40), (9.4 * s, 33), (14 * s, 30.4)]], coat, dk, 0.55, "bo")
    A.put(blob((-6.4, 22), (6.4, 22), (7.4, 36), (8, 47), (-8, 47), (-7.4, 36)), coat, lambda x, y: (0.60 if b_ else 0.90) - 0.02 * x, dith=0.4, clip="bo", name="lg")
    strokes(A, [[(0, 32), (0, 47)]], coat, dk, 0.7, "bo")
    strokes(A, [[(-7.6, 30), (-7.8, 44)], [(7.6, 30), (7.8, 44)]], coat, dk, 0.45, "bo")
    # a ruff, in points
    A.put(blob((-11, 10), (11, 10), (10, 19), (6.6, 17.6), (5.2, 25), (2, 21), (0, 28), (-2, 21), (-5.2, 25), (-6.6, 17.6), (-10, 19), n=3), coat, 0.74 if b_ else 1.0, clip="bo", dith=0.3)
    for s in (-1, 1):
        A.put(ell(5.0 * s, 47.4, 5.6, 3.6), coat, (0.64 if b_ else 0.94) - 0.14 * (s > 0), 1.1, lit=0.3, fall=3)
        strokes(A, [[(3.4 * s, 47.4), (3.4 * s, 50)], [(6.4 * s, 47.4), (6.4 * s, 50)]], coat, dk, 0.4)
    A.put(strand([(20, 42), (28, 46), (24, 53), (10, 54.4), (-4, 52.6), (-13, 52 - 3.4 * k), (-17, 48.6 - 5 * k)], 4.2, 2.8), coat, 0.50 if b_ else 0.76, 1.2, lit=0.32, fall=4, dith=0.3)
    if smudge:
        for x, y, a, b in ((-9, 24, 6, 5), (10, 30, 5, 6), (-14, 38, 4, 5), (3, 17, 4, 3)):
            A.put(ell(x, y, a, b), "soot", 0.36, clip="bo", mask=ragged(x, y, a, b))
    A.put(blob((-9.4, 11), (0, 15.6), (9.4, 11), (8.4, 15), (0, 19), (-8.4, 15)), "red", 0.62, 0.9, lit=0.3)
    A.put(ell(0, 18.8, 2.8, 2.8), "gold", 0.8, 0.8, lit=0.4, fall=2) and A.dot(0, 19.6, "ink", 0)
    cat_head(A, coat, look, eyes)
    if smudge:
        for x, y, a, b in ((-10, -8, 5, 3), (9, 7, 4, 3), (-7, 8, 3, 2)):
            A.put(ell(x, y, a, b), "soot", 0.36, clip="hd", mask=ragged(x, y, a, b, 9))


def cat_loaf(A, coat="catb", look="you", eyes="half", k=0):
    """Lying along something, a paw and a tail hanging over its edge. Origin between her eyes; her body runs to the right, 62 long."""
    A.put(strand([(48, 10), (55, 14), (55 + 2 * k, 24), (50 - 3 * k, 31)], 3.8, 2.8), coat, 0.40, 1.2, lit=0.3, fall=3)
    A.put(blob((0, 4), (14, -4), (32, -7), (46, -3), (52, 6), (50, 13), (20, 14), (0, 13)), coat, lambda x, y: 0.40 - 0.02 * y + 0.08 * np.sin(x * 0.3), 1.3, lit=0.50, fall=5, dith=0.4, name="bo")
    A.put(strand([(33, 12), (32, 4), (38, -1), (46, 2)], 0.6, 0.6), coat, 0.1, clip="bo")
    A.put(strand([(6, 10), (3, 18), (4 + k, 24)], 4.2, 3.8), coat, 0.48, 1.1, lit=0.35, fall=3)
    A.put(ell(4.6 + k, 26, 4.8, 3.4), coat, 0.58, 1.1, lit=0.3, fall=3)
    A.put(ell(-9, 14.4, 6, 3.4), coat, 0.55, 1.1, lit=0.3, fall=3)
    A.put(blob((-9, 11), (0, 15), (10, 11), (9, 15), (0, 18), (-9, 15)), "red", 0.62, 0.9, lit=0.3)
    cat_head(A, coat, look, eyes)


# ======================================================================================== the reindeer ==
def deer(A, mood="look", nose=None, coat=0.0, scarf="red"):
    """A reindeer's head and neck, nose to the right and a little down, looking at what is in the pot. Origin: the eye."""
    for dx, sh in ((5.5, -0.22), (-3.0, 0.0)):                                  # antlers, the far one first
        q = None
        for p in ([(-4, -11), (-9, -22), (-6, -35), (2, -41)], [(-8, -20), (0, -24), (4, -31)], [(-7.4, -31), (-14, -36), (-15, -43)], [(-7, -16), (-15, -21), (-17, -28)]):
            z = strand([(a + dx, b) for a, b in p], 2.5, 1.3)
            q = z if q is None else q | z
        A.put(q, "cream", 0.72 + sh, 1.1, lit=0.35, fall=2.4, dith=0.2)
    A.put(blob((-14, -5), (-26, -14), (-24, -3), (-13, 2), n=4), "deer", 0.46 + coat, 1.1, lit=0.3, fall=3)
    A.put(blob((-15, -4), (-22.4, -10), (-21, -4), n=3), "skin", 0.33)
    A.put(blob((-14, -4), (-2, 8), (2, 22), (6, 44), (-34, 46), (-30, 26), (-22, 6)), "deer", lambda x, y: 0.42 + coat - 0.012 * (x + 12) - 0.003 * y, 1.3, lit=0.3, fall=8, dith=0.45, name="nk")
    A.put(blob((-4, 12), (3, 22), (8, 44), (-8, 46), (-6, 30)), "cream", 0.62, clip="nk", dith=0.5)
    A.put(blob((-14, -8), (-4, -12.6), (6, -9), (16, -1), (27, 5), (31, 11), (29, 17), (20, 19), (8, 14), (-4, 12), (-14, 6)), "deer", lambda x, y: 0.62 + coat - 0.022 * y + 0.004 * x, 1.3, lit=0.28, fall=7, dith=0.4, name="hd")
    A.put(blob((14, 5), (27, 4), (33, 12), (29, 19), (18, 19), (12, 14)), "deer", 0.96, clip="hd", dith=0.5)
    if mood == "laugh":
        A.put(blob((10, 13), (28, 16), (24, 25), (12, 22), n=4), "ink", 0, 1.0, name="mo") and A.put(ell(18, 23, 6, 3.4), "red", 0.8, clip="mo")
        A.put(blob((9, 20), (14, 25.6), (24, 27), (25, 24), (14, 22), n=3), "deer", 0.8, 0.9)
    elif mood == "chew":
        A.put(strand([(12, 15), (18, 17), (27, 15)], 0.7, 0.7), "deer", 0.0)
        A.put(taper((25, 16), (39, 21), 3.4, 1.0), "gold", 0.40, 1.0, lit=0.35, fall=2)
    else:
        A.put(strand([(12, 14), (18, 15.4), (26, 15.6)] if mood != "o" else [(18, 16), (22, 17), (25, 16)], 0.7, 0.7), "deer", 0.0)
        if mood == "o":
            A.put(ell(22, 18.4, 3.4, 3.0), "ink", 0, 0.8)
    if nose is None:
        A.put(ell(29, 7.4, 4.4, 3.8), "ink", 0, 0.8) and A.put(ell(28, 5.8, 1.3, 0.9), "wall", 0.67)
    else:                                                                      # the one that is any use as a lamp
        A.put(ell(29.5, 7.4, 6.0, 5.4), "red", 0.8, 1.0)
        sl, XX, YY = A.grid(ell(29.5, 7.4, 14, 14).box, 2)
        r = half(np.hypot(XX - 29.5, YY - 7.4))
        v = A.ix[sl]
        halo = (r < 14) & (np.clip(1 - (r - 5) / 9.0, 0, 1) * 0.8 > S.bayer(r.shape, sl)) & (r > 6)
        v[halo] = nose + 2
        v[r <= 5.6] = nose + 1
        v[half(np.hypot(XX - 28, YY - 5.6)) < 2.0] = nose
    if mood in ("laugh", "shut"):
        A.put(strand([(-4, 0), (0, -3.4), (5, 0)], 1.0, 1.0), "ink", 0)
    else:
        eye(A, 0.4, -1.6, 5.4, 5.6, (0.75, 0.25), dict(chew=0.42, sly=0.34).get(mood, 0), 0, 2.6, "wood", "deer", 0.62)
    if mood in ("look", "o"):
        A.put(strand([(-6, -9.6), (0, -11.6), (6, -9)], 1.0, 0.7), "deer", 0.0)
    A.put(strand([(-27, 24), (-14, 31), (4, 28)], 3.4, 3.4), scarf, 0.55, 1.1, lit=0.35, fall=3)
    for x, y in ((-20, 31), (-11, 34), (-1, 33)):
        A.put(ell(x, y, 3.2, 3.2), "gold", 0.66, 0.9, lit=0.5, fall=2.6)
        A.dot(x, y + 1.4, "ink", 0)


def deer_body(A, coat=0.0, blanket="green"):
    """The rest of him, behind the neck. Origin the same eye; hooves at y 66."""
    for x, d in ((-60, 1), (-24, 1), (-52, 0), (-16, 0)):
        A.put(strand([(x, 40), (x + (2 if x > -30 else -2), 52), (x, 64)], 5.4 - d, 3.0), "deer", 0.34 + coat - 0.12 * d, 1.1, lit=0.3, fall=3)
        A.put(blob((x - 3.6, 62), (x + 3.4, 62), (x + 4.6, 67), (x - 4, 67), n=3), "ink", 0, 0.8)
    A.put(blob((-68, 28), (-60, 20), (-34, 20), (-8, 18), (0, 30), (-6, 46), (-34, 50), (-60, 47)), "deer", lambda x, y: 0.50 + coat - 0.012 * (y - 26), 1.3, lit=0.3, fall=8, dith=0.45, name="bd")
    A.put(ell(-69, 26, 5, 4.4, -30), "cream", 0.85, 1.1, lit=0.3)
    A.put(blob((-56, 17), (-34, 17), (-32, 40), (-58, 40), n=2), blanket, 0.50, 1.0, clip="bd", lit=0.2, name="bl")
    A.put(box(-60, 35.4, -30, 38), "gold", 0.66, clip="bl")


# ========================================================================================== the child ==
def child_head(A, look="asleep"):
    """On the pillow; origin the middle of the face; hair all over the place, one plait."""
    A.put(blob((-15, 4), (-18, -5), (-14, -15), (-5, -19), (6, -18.6), (14, -13), (17.4, -2), (15, 6), (0, 10)), "hair", 0.36, 1.2, lit=0.4, fall=5, dith=0.3, name="hr")
    for a, b, c in (((-14, -11), (-18, -13), (-20, -10)), ((-3, -17), (-1, -20.4), (3, -21))):                      # tufts
        A.put(strand([a, b, c], 2.6, 0.9), "hair", 0.50, 0.9, lit=0.3, fall=2)
    A.put(strand([(-14, 3), (-20, 8), (-19, 15)], 3.4, 2.4), "hair", 0.50, 1.0, lit=0.4, fall=3) and A.put(ell(-19, 15, 2.6, 1.6), "red", 0.8, 0.8)
    strokes(A, [[(-17, 5), (-14.6, 6.6)], [(-20.6, 9), (-17.6, 10)]], "hair", 0, 0.5)
    A.put(ell(0, 0.6, 13.2, 12.4), "skin", lambda x, y: 0.88 - 0.012 * x - 0.008 * y, 1.0, lit=0.2, fall=6, dith=0.35, name="hd")
    A.put(blob((-14, 0), (-14.6, -9), (-7, -15.4), (4, -15.6), (12, -11), (14.6, -1), (11.4, -4.6), (9, -8), (4.6, -5.4), (2, -9), (-3, -5), (-6, -8.4), (-10.6, -4)), "hair", 0.64, 0.8, lit=0.35, fall=4, dith=0.35, name="fr")
    strokes(A, [[(-9, -13), (-8, -9)], [(-2, -14.6), (-2, -9)], [(5, -14), (6.4, -9)]], "hair", 0, 0.45, "fr")
    for s in (-1, 1):
        x = 5.4 * s
        if look == "peek" and s > 0:
            eye(A, x, 1, 3.8, 4.2, (0.5, -0.3), 0, 0, 2.0, "green")
        else:
            A.put(strand([(x - 3.8, 0.4), (x, 2.8), (x + 3.8, 0.4)], 0.85, 0.85), "ink", 0)
            A.put(cap([(x + 3.8 * s, 0.6), (x + 5.0 * s, -0.4)], 0.4), "ink", 0)
        A.put(ell(8.6 * s, 5.8, 3.0, 2.2), "red", 1.0, clip="hd", dith=0.9)
    A.put(ell(0, 4.4, 1.8, 1.3), "skin", 0.36)
    A.dot(-3.4, 4.4, "skin", 1), A.dot(3.2, 4.8, "skin", 1), A.dot(-5.4, 5.6, "skin", 1)
    if look == "asleep":
        A.put(ell(0.4, 8.6, 2.2, 1.8), "red", 0.05, 0.4)
    else:
        A.put(strand([(-3.6, 7.6), (0, 9.6), (3.8, 7.2)], 0.75, 0.75), "red", 0.1)


# ============================================================================================= the house ==
def L(x0, l0, x1, l1, r=0.0):
    """A box given in lines."""
    return box(x0, l0 * A_, x1, l1 * A_, r * 1.0)


def pool(A, x, line, r, p=1.4):
    """The light of a lamp at (x, line), 0..1, over the whole sheet."""
    return np.clip(1 - np.hypot(A.X - x, A.Y - line * A_) / r, 0, 1) ** p


def reg(A, x0, l0, x1, l1):
    y = A.Y / A_
    return (A.X >= x0) & (A.X < x1) & (y >= l0) & (y < l1)


def eaves(x):
    """The top of the roof at x, a line."""
    return 62 + 0.21 * (228 - x)


def boards(x, y, w=13.0, seed=0, across=False, grain=1.0):
    """0..1: boards standing up (or lying down), each with its own tone, grain that wanders round knots, a lit arris and a dark joint."""
    if across:
        x, y = y, x
    k = np.floor(x / w)
    f = x / w - k
    yy = y + S.hash2(k, k * 0 + 3, seed) * 300
    kn = S.hash2(k, np.floor(yy / 70), seed + 5)
    d = np.hypot((f - 0.3 - 0.4 * kn) * w, ((yy / 70) % 1 - 0.5) * 22)
    g = S.noise(x * 2.4 + 5 * np.exp(-(d / 5) ** 2), yy * 0.10 + k * 7, 3.0, seed) * 0.6 + 0.4 * S.noise(x * 4, yy * 0.22 + k * 5, 4, seed + 2)
    v = 0.5 + grain * 0.55 * (g - 0.5) + 0.22 * (S.hash2(k, k * 0, seed + 1) - 0.5)
    v = np.where(d < 1.7, v - 0.35, v)
    joint = f * w < 1.0
    lit = (f * w >= 1.0) & (f * w < 2.1)
    end = np.abs((y / 97 + S.hash2(k, k * 0 + 9, seed)) % 1 - 0.5) * 97 < 0.6
    return np.where(joint | end, -0.5, np.where(lit, v + 0.18, v))


def brickwork(x, y, w=15.0, h=8.4, seed=0):
    """(a tone a brick, how it is lit at its edges, mortar?)"""
    r = np.floor(y / h)
    u = x / w + 0.5 * (r % 2)
    k = np.floor(u)
    fx, fy = (u - k) * w, (y / h - r) * h
    t = S.hash2(k, r, seed)
    e = np.where((fy < 2.0) | (fx < 2.0), 0.16, 0) - np.where((fy > h - 1.4) | (fx > w - 1.4), 0.16, 0)
    n = (S.noise(x, y, 2.6, seed + 3) - 0.5) * 0.3
    return t, e + n, (fy < 1.0) | (fx < 1.0)


def timber(P, x0, l0, x1, l1, rp="beam", v=0.55, seed=1, top=True, up=False, line="ink", pegs=()):
    """A squared oak timber: grain along it, a bright worn edge on top, a dark one below."""
    def tone(X_, Y_):
        g = S.noise((X_ if up else Y_) * 2.2, (Y_ if up else X_) * 0.09, 3.0, seed) * 0.6 + 0.4 * S.noise((X_ if up else Y_) * 4.0, (Y_ if up else X_) * 0.2, 3, seed + 4)
        t = v + 0.42 * (g - 0.5)
        if up:
            return t + 0.22 * (X_ < x0 + 1.6) - 0.24 * (X_ > x1 - 1.6)
        return t + (0.34 if top else 0.14) * (Y_ < l0 * A_ + 2.0) - 0.24 * (Y_ > l1 * A_ - 1.8)
    P.put(L(x0, l0, x1, l1, 1.0), rp, tone, 1.2, line=line, dith=0.35)
    for x in pegs:
        P.put(ell(x, (l0 + l1) / 2 * A_, 1.7), rp, 0.15) and P.put(ell(x - 0.4, (l0 + l1) / 2 * A_ - 0.5, 0.9), rp, 0.9)


def snowcap(P, pts, h=5.0, seed=1, rp="snow"):
    """Snow lying along a line of (x, line) places: lumpy above, a blue shadow below, hanging over a little."""
    q = tr(pts)
    n = 0
    top, bot = [], []
    for a, b in zip(q, q[1:]):
        m = max(1, int(abs(b[0] - a[0]) / 4))
        for k in range(m):
            x, y = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m
            top.append((x, y - h * (0.72 + 0.4 * sin(n * 0.8 + seed) * sin(n * 0.37 + seed * 2))))
            bot.append((x, y + 1.0 + 1.6 * max(0, sin(n * 1.1 + seed))))
            n += 1
    top.append((q[-1][0], q[-1][1] - h * 0.5)), bot.append((q[-1][0], q[-1][1] + 1))
    lo = min(p[1] for p in top)
    sh = poly(top + bot[::-1])
    P.put(sh, rp, 1.0, 0.9, line="blue", lit=0.45, fall=h * 0.7, dith=0.35)
    return lo


def icicles(P, pts):
    for x, l, h in pts:
        P.put(poly([(x - 1.7, l * A_), (x + 1.7, l * A_), (x + 0.2, l * A_ + h)]), "blue", 0.9, 0.7, line="blue", lit=0.4, fall=1.5)
        P.put(cap([(x - 0.6, l * A_), (x - 0.3, l * A_ + h * 0.5)], 0.4), "wall", 1.0)


def bulbs_on(sag, n, x0, x1, line, h0=0, seed=0):
    """Places of fairy lights along a wire that hangs in loops from hooks: (wire points, bulbs)."""
    P_, B = [], []
    for k in range(n * 6 + 1):
        u = k / 6
        x = x0 + (x1 - x0) * k / (n * 6)
        y = (line(x) if callable(line) else line) + sag * 4 * (u % 1) * (1 - u % 1)
        P_.append((x, y * A_))
        if k % 3 == 1 or k % 3 == 2:
            j = (k // 3) * 2 + (k % 3 == 2)
            if k % 3 == 1:
                B.append((x, y + 3.2, (len(B) + h0) % 4, (len(B) + seed) % 3))
    return P_, B


STRING = []                                                                   # every bulb in the house


def wire(P, pts, rp="green", v=0.35):
    P.put(cap(pts, 0.55), rp, v)


def teddy(P, x, l, sc=1.0, rot=0.0):
    o = P.at(x, l, sc, rot)
    P.put(ell(-5, -17, 3) | ell(5, -17, 3), "wood", 0.72, 1.1, lit=0.3)
    P.put(ell(0, 0, 7.6, 8.4), "wood", 0.66, 1.1, lit=0.35, fall=5, dith=0.3)
    P.put(ell(0, 1, 4.4, 5), "cream", 0.75)
    P.put(ell(-8, -2, 2.8, 5, 30) | ell(8, -2, 2.8, 5, -30) | ell(-5, 8, 3.6, 3) | ell(5, 8, 3.6, 3), "wood", 0.70, 1.0, lit=0.3)
    P.put(ell(0, -12.4, 7.4, 6.6), "wood", 0.76, 1.1, lit=0.35, fall=5, dith=0.3)
    P.put(ell(0, -10, 3.4, 2.6), "cream", 0.85)
    P.put(ell(0, -11, 1.3, 0.9), "ink", 0) and P.dot(-3, -13.6, "ink", 0) and P.dot(3, -13.6, "ink", 0)
    P.dot(-3, -13.6, "ink", 0), P.dot(2.6, -13.6, "ink", 0), P.dot(-3, -12.6, "ink", 0), P.dot(2.6, -12.6, "ink", 0)
    P.put(blob((-5, -7), (0, -5.4), (5, -7), (5, -4), (0, -5), (-5, -4), n=3), "red", 0.7, 0.8)
    P.at(0, 0)


# ------------------------------------------------------------------------------------------------ the roof --
def roof(t, P):
    y = P.Y / A_
    top = eaves(P.X)
    below = (P.X < 222) & (y > top)
    # slates, each course over the next, lit along the lower edge
    u = (y - top) * A_
    row = np.floor(u / 6.4)
    fx = (P.X / 13 + 0.5 * (row % 2)) % 1 * 13
    n = S.hash2(np.floor(P.X / 13 + 0.5 * (row % 2)), row, 3)
    band = below & (u < 20)
    v = 0.30 + 0.45 * (n - 0.5) + 0.35 * ((u / 6.4) % 1 > 0.72) - 0.5 * (((u / 6.4) % 1 < 0.14) | (fx < 1.0))
    P.pix(band, "slate", v, 0.4)
    P.pix(below & (u >= 20) & (u < 21.4), "ink", 0)
    P.pix(below & (u >= 21.4) & (u < 28), "dust", 0.55 + 0.35 * (u < 23) - 0.4 * (u > 26.6) + 0.3 * (S.noise(P.X * 0.15, u * 2, 3, 2) - 0.5), 0.3)
    P.pix(below & (u >= 28) & (u < 29.4), "ink", 0)


def moon(t, P):
    P.at(40, 36)
    P.put(ell(0, 0, 28), "moon", 1.0, 0)
    for a, b, r in ((-9, -7, 5), (6, -11, 3), (9, 5, 6), (-6, 10, 4), (2, 0, 2.4), (-15, 4, 2.6), (14, -4, 2)):
        P.put(ell(a, b, r, r * 0.9), "moon", 0.0, clip=None)
        P.put(ell(a + 1, b + 1.2, r * 0.8, r * 0.7), "moon", 1.0)
    P.at(0, 0)


def village(P):
    """Roofs a long way down, and their chimneys: the rest of his round."""
    for x, l, w, h in ((2, 104, 20, 10), (58, 92, 16, 8), (72, 94, 12, 6)):
        P.put(poly([(x - w / 2, l * A_), (x, l * A_ - h), (x + w / 2, l * A_), (x + w / 2, l * A_ + 14), (x - w / 2, l * A_ + 14)]), "sky", 0.66)
        P.put(cap([(x - w / 2, l * A_), (x, l * A_ - h), (x + w / 2, l * A_)], 0.8), "blue", 1.0)
        P.put(box(x - 1.6, l * A_ + 3, x + 1.6, l * A_ + 6), "gold", 0.8)


def cowl(P):
    """The top of the stovepipe: a tin hat, and the way out."""
    P.put(L(17, 88, 43, 108), "iron", lambda x, y: 0.62 - 0.030 * np.abs(x - 26), 1.2, dith=0.3)
    P.put(L(14, 86, 46, 90.5, 1), "iron", lambda x, y: 0.75 - 0.03 * np.abs(x - 25), 1.2)
    for x in (18, 30, 42):
        P.put(L(x - 1, 78, x + 1, 87), "iron", 0.5, 0.8)
    P.put(poly(tr([(10, 78), (30, 69), (50, 78)])), "iron", lambda x, y: 0.75 - 0.018 * (x - 14), 1.2, lit=0.3, fall=3, dith=0.3)
    P.put(cap(tr([(32, 52), (32, 72)]), 1.4), "iron", 0.7, 1.0, lit=0.4, fall=2) and P.put(ell(32, 64 * A_, 2.8), "brass", 0.75, 0.9, lit=0.5, fall=3)
    snowcap(P, [(12, 77), (30, 69.5), (48, 77)], 4.0, 3)


def sleigh(P):
    """Parked badly: one runner over the edge. Behind the weathercock and the deer."""
    P.at(92, 70, 1.0, 12)
    P.put(strand([(-28, 14), (-14, 16), (12, 16), (26, 12), (31, 4), (26, 0)], 1.7, 1.2), "gold", 0.62, 1.0, lit=0.4, fall=2)
    for x in (-16, 0, 14):
        P.put(cap([(x, 6), (x + 1, 15)], 1.0), "gold", 0.4, 0.8)
    P.put(blob((-20, -14), (-10, -30), (6, -33), (17, -24), (18, -8), (0, -2), (-18, -4)), "wood", 0.62, 1.2, lit=0.34, fall=8, dith=0.4, name="sk")       # the sack
    strokes(P, [[(-8, -26), (-4, -16), (-8, -6)], [(6, -28), (6, -16), (10, -8)]], "wood", 1, 0.6, "sk")
    P.put(box(-14, -36, -4, -25), "red", 0.6, 1.0, lit=0.3) and P.put(box(-10, -36, -8, -25), "gold", 0.8)
    P.put(ell(9, -33, 5.4), "gold", 0.6, 1.0, lit=0.4)
    P.put(blob((-33, -26), (-27, -29), (-25, -14), (-10, -8), (14, -8), (22, -18), (31, -18), (26, 2), (14, 9), (-20, 9), (-30, 0)), "teal", 0.55, 1.3, lit=0.45, fall=8, dith=0.5, name="sl")
    P.put(strand([(-30, -24), (-24, -7), (-10, -4), (15, -4), (24, -12)], 1.2, 1.2), "gold", 0.8, clip="sl")
    P.put(strand([(-22, 2), (-10, 5), (12, 4), (20, 0)], 0.8, 0.8), "gold", 0.62, clip="sl")
    P.at(0, 0)
    # and the traces, off to the deer
    P.put(strand([(108, 68 * A_), (120, 63 * A_), (136, 58 * A_)], 0.8, 0.8), "red", 0.62, 0.6)


def pot(P):
    """The chimney's head: bricks corbelled out, a stone lip, snow on the lip. The front of it stands before him."""
    def br(x, y):
        a, e, m = brickwork(x, y, 13, 8.0, 7)
        return np.where(m, 0.05, 0.52 + 0.35 * (a - 0.5) + e - 0.0035 * (x - 230))
    P.put(L(216, 88, 320, 100), "brick", br, 1.3, dith=0.3)
    P.put(L(212, 80, 320, 89, 1), "cream", lambda x, y: 0.50 - 0.0028 * (x - 214) + 0.3 * (y < 98.4) - 0.3 * (y > 104.5) + 0.25 * (S.noise(x, y, 4, 3) - 0.5), 1.3, dith=0.4)


# --------------------------------------------------------------------------------------- the attic, the bedroom --
def attic(t, P):
    y = P.Y / A_
    room = (P.X > 46) & (P.X < 222) & (y > eaves(P.X) + 24) & (y < 214)
    lamp = pool(P, 200, 108, 150)
    b = boards(P.X, P.Y, 14, 11)
    v = np.where(b < 0, 0.0, 0.10 + 0.24 * b + 0.62 * lamp)
    P.pix(room, "attic", v, 0.55)
    # the floor, going away from us
    fl = reg(P, 46, 212, 222, 234)
    b = boards(P.X + (y - 212) * (P.X - 130) * 0.02, P.Y, 6.5, 4, across=True)
    P.pix(fl, "attic", np.where(b < 0, 0.05, 0.42 + 0.26 * b + 0.25 * pool(P, 170, 215, 110) + 0.010 * (y - 212)), 0.45)
    P.pix(reg(P, 46, 212, 222, 213.5), "ink", 0)
    # collar beams and a post
    P.put(poly(tr([(46, 128), (52, 126), (52, 232), (46, 232)])), "dust", 0.4, 1.0)
    timber(P, 52, 113.5, 222, 118.5, "dust", 0.55, 5, pegs=(60, 214))
    # a cobweb in the angle, and what hangs from the beam
    for a in (20, 42, 66, 88):
        P.put(cap([(52, 119 * A_), (52 + 20 * cos(math.radians(a)), 119 * A_ + 20 * sin(math.radians(a)))], 0.3), "slate", 0.9)
    for r in (7, 12, 17):
        P.put(cap([(52 + r * cos(math.radians(a)), 119 * A_ + r * 0.94 * sin(math.radians(a))) for a in (20, 31, 42, 54, 66, 77, 88)], 0.3), "slate", 0.7)


def lantern(P, x, l, i):
    """A stable lantern on a nail; its flame is a lamp of two colours."""
    P.at(x, l)
    P.put(strand([(-5, -8), (0, -17), (5, -8)], 0.7, 0.7), "soot", 0.9, 0.6)
    P.put(blob((-5, -8), (0, -12), (5, -8), n=3), "iron", 0.6, 1.0, lit=0.4)
    P.put(box(-5, -8, 5, 8, 1.4), "ink", 0, 1.0)
    P.put(box(-4, -7, 4, 7, 1), "gold", 0.66)
    v = P.grid(ell(0, 0, 9, 10).box, 0)
    sl, XX, YY = v
    a = P.ix[sl]
    q = half(np.maximum(np.abs(XX) - 4, np.abs(YY) - 7))
    f = half(np.hypot(XX / 2.3, (YY - 1) / 4.6))
    a[q < 0] = i + 1
    a[f < 1] = i
    P.put(box(-6, 7, 6, 10, 1), "iron", 0.6, 1.0, lit=0.4)
    P.put(cap([(-5, -8), (-5, 8)], 0.7) | cap([(5, -8), (5, 8)], 0.7), "iron", 0.7)
    P.at(0, 0)


def trunk(P):
    """The steamer trunk that has been round the world, open: the picture is in its lid."""
    P.put(poly(tr([(66, 214), (224, 214), (220, 222), (72, 222)])), "ink", 0)     # what it stands in
    # the box: canvas, slats, brass
    P.put(L(74, 184, 214, 216, 2), "green", lambda x, y: 0.30 + 0.16 * (S.noise(x * 2, y * 2, 2, 2) - 0.5) + 0.14 * np.clip((x - 90) / 130, 0, 1), 1.3, dith=0.5)
    for x in (88, 128, 164, 200):
        timber(P, x - 4, 184, x + 4, 216, "leather", 0.52, x, up=True)
        for l in (188, 212):
            P.put(ell(x, l * A_, 1.3), "brass", 0.8, 0.5)
    P.put(L(74, 183, 214, 187, 1), "brass", lambda x, y: 0.45 + 0.4 * (y < 222), 1.0, dith=0.4)
    for x0, x1 in ((74, 82), (206, 214)):
        P.put(L(x0, 206, x1, 216, 1), "brass", 0.62, 1.0, lit=0.4, fall=3)
    P.put(L(140, 181, 152, 195, 2), "brass", 0.62, 1.1, lit=0.45, fall=3) and P.put(ell(146, 188 * A_, 1.6) | box(145.2, 188 * A_, 146.8, 191 * A_), "ink", 0)
    # where it has been
    P.put(ell(108, 203 * A_, 8.6, 7), "red", 0.55, 0.9) and P.put(ell(108, 203 * A_, 6.6, 5) - ell(108, 203 * A_, 5.6, 4), "cream", 1.0)
    P.text(103, 200, "RIO", "cream", 3)
    P.put(L(172, 198, 194, 209), "cream", 0.9, 0.9) and P.put(L(172, 198, 194, 200), "blue", 0.66)
    P.text(174, 202, "NOME", "red", 1)
    # the lid
    P.put(blob(*tr([(72, 130), (76, 120), (100, 116), (144, 115), (188, 116), (212, 120), (216, 130), (214, 140), (74, 140)])), "leather", 0.42, 1.3, lit=0.4, fall=5, dith=0.4, name="ld")
    for x in (96, 192):
        P.put(L(x - 4, 113, x + 4, 128), "leather", 0.78, 0.9, clip="ld", lit=0.3)
    P.put(L(70, 121, 218, 185, 3), "leather", lambda x, y: 0.42 + 0.22 * (S.noise(x * 2, y * 2, 3, 6) - 0.5) - 0.0 * x + 0.20 * np.clip((x - 120) / 110, 0, 1), 1.3, dith=0.45, lit=0.25, fall=3)
    for a in (74, 212):
        P.put(cap([(a, 126 * A_), (a, 180 * A_)], 0.5), "cream", 0.66)
    for x0, l0 in ((70, 121), (208, 121), (70, 174), (208, 174)):
        P.put(L(x0, l0, x0 + 10, l0 + 11, 2), "brass", 0.62, 1.1, lit=0.5, fall=3)
        P.put(ell(x0 + 5, (l0 + 5.5) * A_, 1.4), "brass", 1.0, 0.5)
    P.put(L(78, 128, 210, 180), "ink", 0)
    for x in (112, 176):                                                       # its straps, hanging
        P.put(strand([(x, 118 * A_), (x + 1, 123 * A_)], 2.4, 2.4), "leather", 0.7, 0.9)
    # on top, where there is room for it: a hat box
    P.put(L(158, 103, 184, 115, 2), "cream", 0.66, 1.2, lit=0.3, fall=4, name="hb")
    for k in range(4):
        P.put(L(160 + 6 * k, 103, 163 + 6 * k, 115), "red", 0.6, clip="hb")
    P.put(L(156, 100, 186, 105.5, 2), "cream", 0.8, 1.1, lit=0.3, fall=3)


def fatshelf(P):
    timber(P, 190, 196, 220, 199.6, "beam", 0.62, 3)
    P.put(poly(tr([(214, 200), (220, 200), (220, 208)])), "wood", 0.4, 0.9)


def fat_tin(A, tipped=False):
    """Goose fat. Origin: the middle of the tin."""
    if tipped:
        A.sub(0, 1, -72)
    A.put(box(-9, -8, 9, 9, 1.4), "cream", 0.80, 1.2, lit=0.3, fall=4, name="tin")
    A.put(box(-9, -3.4, 9, 5), "red", 0.55, clip="tin")
    if not tipped:
        A.put(ell(0, -8.4, 9, 2.6), "fatty", 0.85, 1.1, lit=0.3)
    else:
        A.put(ell(0, -8.4, 9, 2.6), "fatty", 0.4, 1.1)
    A.put(blob((-5, 2.6), (-3, 0), (0, 0.6), (3, -2.4), (4, -1), (1.6, 2.6), (-2, 3.4), n=3), "wall", 1.0, clip="tin")       # a goose on it


def horse(A, rock=0.0):
    """Dapple grey, on rockers, with a red saddle. Origin: his middle; he stands to y 23."""
    A.sub(0, 0, rock)
    A.put(strand([(-30, 17), (-14, 23), (8, 23), (28, 15)], 2.1, 2.1), "red", 0.62, 1.1, lit=0.35, fall=2)
    for a, b in (((-13, 4), (-18, 19)), ((-9, 5), (-6, 21)), ((9, 4), (17, 18)), ((6, 5), (4, 21))):
        A.put(taper(a, b, 3.4, 1.9), "wall", 0.62, 1.1, lit=0.3, fall=2.4)
        A.put(ell(b[0], b[1], 2.4, 1.8), "ink", 0)
    A.put(blob((-20, -6), (-26, -2), (-28, 10), (-24, 12), (-21, 2), n=4), "cream", 0.8, 1.0, lit=0.3)       # tail
    A.put(blob((-19, -7), (-6, -8), (6, -9), (12, -20), (17, -25), (22, -22), (30, -12), (28, -8), (20, -11), (17, 2), (12, 8), (-14, 8), (-20, 2)), "wall", lambda x, y: 0.80 - 0.02 * y, 1.3, lit=0.3, fall=6, dith=0.3, name="ho")
    for x, y in ((-14, -2), (-9, 3), (-15, 4), (8, 0), (12, -8), (3, 5)):
        A.put(ell(x, y, 1.7), "wall", 0.40, clip="ho")
    A.put(blob((16, -26), (8, -20), (4, -9), (10, -8), (14, -16), n=4), "cream", 0.75, 0.9, lit=0.3)
    A.put(poly([(16, -24), (18, -30), (20, -24)]), "wall", 0.8, 0.9)
    A.put(ell(20.6, -18, 1.5, 1.7), "ink", 0) and A.dot(20, -18.8, "wall", 3)
    A.put(strand([(19, -23), (23, -14), (27, -14)], 0.8, 0.8), "red", 0.6) and A.put(ell(28, -10.4, 0.8), "ink", 0)
    A.put(blob((-8, -10), (4, -10), (5, 0), (-8, 1), n=3), "red", 0.6, 1.0, lit=0.35, fall=3) and A.put(cap([(-7, -1), (4, -2)], 0.6), "gold", 0.8)


def window(P, x0, l0, x1, l1, low=False, curt="red"):
    """A sash with the night behind it (left clear, for the snow), snow on its bars, curtains to either side."""
    P.put(L(x0 - 4, l0 - 4, x1 + 4, l1 + 4), "cream", 0.55, 1.2, lit=0.3, fall=2)
    P.ix[reg(P, x0, l0, x1, l1)] = 0
    P.touch[reg(P, x0, l0, x1, l1)] = False
    P.pane |= reg(P, x0, l0, x1, l1)
    # over the way: a roof, one window lit
    m = (x0 + x1) / 2
    P.put(poly(tr([(x0, l1), (x0, l1 - 9), (x0 + 9, l1 - 15), (x0 + 20, l1 - 7), (m + 6, l1 - 9), (x1 - 6, l1 - 5), (x1, l1 - 8), (x1, l1)])) & L(x0, l0, x1, l1), "blue", 0.0)
    P.put(cap(tr([(x0, l1 - 9), (x0 + 9, l1 - 15), (x0 + 20, l1 - 7), (m + 6, l1 - 9), (x1 - 6, l1 - 5), (x1, l1 - 8)]), 1.0) & L(x0, l0, x1, l1), "blue", 1.0)
    P.put(L(x0 + 7, l1 - 8, x0 + 10, l1 - 5), "gold", 0.8)
    P.put(L(m - 1.2, l0, m + 1.2, l1), "cream", 0.75) and P.put(L(x0, (l0 + l1) / 2 - 1, x1, (l0 + l1) / 2 + 1), "cream", 0.75)
    for a in (x0, m + 1.4):
        for l in ((l0 + l1) / 2 - 1, l1):
            w = m - x0 - 1.4
            P.put(blob((a, l * A_ + 0.4), (a, l * A_ - 3.6), (a + w * 0.3, l * A_ - 1.6), (a + w * 0.7, l * A_ - 1.4), (a + w, l * A_ - 3), (a + w, l * A_ + 0.4), n=3) & L(x0, l0, x1, l1), "wall", 0.95, 0)
    for s, x in ((-1, x0), (1, x1)):                                           # curtains
        q = [(x + 9 * -s * 0.6, l0 - 5), (x + 8 * s, l0 - 5), (x + 8 * s, l1 + 8), (x + 1 * s, l1 + 8), (x + 1.4 * s, l0 + (l1 - l0) * 0.62), (x - 3 * s, l0 + (l1 - l0) * 0.36)]
        P.put(poly(tr(q)), curt, lambda X_, Y_: 0.46 + 0.30 * np.sin(X_ * 1.25 + Y_ * 0.02), 1.1, dith=0.3)
        P.put(cap(tr([(x + 0 * s, l0 + (l1 - l0) * 0.62), (x + 8 * s, l0 + (l1 - l0) * 0.60)]), 1.2), "gold", 0.7, 0.6)
    P.put(cap(tr([(x0 - 11, l0 - 6), (x1 + 11, l0 - 6)]), 1.2), "gold", 0.66, 0.9)
    P.put(L(x0 - 6, l1 + 2.6, x1 + 6, l1 + 5.6), "cream", 0.8, 1.0)


def bedroom(t, P):
    y = P.Y / A_
    room = reg(P, 46, 240, 222, 351)
    lamp = pool(P, 204, 288, 150, 1.2)
    st = ((P.X // 9) % 2 == 0)
    v = 0.16 + 0.10 * st + 0.62 * lamp
    # sprigs on every other stripe
    sx, sy = P.X % 18 - 4.5, (P.Y + 9 * ((P.X // 18) % 2)) % 18 - 9
    sp = (np.abs(sx) + np.abs(sy) < 2.4) | ((np.abs(sx) < 0.6) & (sy > 0) & (sy < 5))
    P.pix(room, "paper", v + 0.16 * sp, 0.5)
    w = reg(P, 46, 322, 222, 351)
    b = boards(P.X, P.Y, 11, 21)
    P.pix(w, "blue", np.where(b < 0, 0.0, 0.10 + 0.10 * b + 0.55 * lamp), 0.6)
    timber(P, 46, 319, 222, 323, "beam", 0.42, 8)
    window(P, 96, 254, 134, 294)
    # a rag rug, slippers
    P.put(poly(tr([(150, 351), (218, 351), (222, 346), (176, 346)])), "red", lambda X_, Y_: 0.3 + 0.35 * (np.sin(Y_ * 2.2 + X_ * 0.1) > 0), 0.8)


def bed(P):
    """An iron bed under patchwork. The child is a sprite; the pillow and the hump are here."""
    # head rail and foot rail, brass knobs
    def rail(x, l0, l1, w):
        P.put(cap(tr([(x, l0), (x, l1)]), 1.7), "iron", 0.62, 1.0, lit=0.4, fall=2) and P.put(ell(x, l0 * A_ - 2, 3.0), "brass", 0.75, 1.0, lit=0.5, fall=3)
    P.put(L(54, 344, 146, 351), "ink", 0)                                     # under it, dark: and in the dark ...
    for x in (112, 118):
        P.put(ell(x, 347.4 * A_, 1.3, 1.6), "gold", 0.8)
    P.put(L(57, 318, 143, 340, 2), "cream", 0.85, 1.2, lit=0.3, fall=5)
    P.put(blob((58, 322 * A_), (60, 309 * A_), (74, 306 * A_), (92, 308 * A_), (97, 318 * A_), (92, 325 * A_), (66, 326 * A_)), "wall", 0.92, 1.2, lit=0.3, fall=6, dith=0.4)
    rail(57, 292, 349, 3), rail(145, 306, 349, 3)
    P.put(cap(tr([(57, 298), (57, 298)]), 1), "iron", 0.5)
    Q = blob((86, 330 * A_), (92, 317 * A_), (104, 311 * A_), (118, 310 * A_), (130, 312 * A_), (140, 308 * A_), (144, 316 * A_), (145, 340 * A_), (120, 344 * A_), (88, 342 * A_))
    cols = [("red", 0.6), ("cream", 0.9), ("green", 0.6), ("blue", 0.66), ("gold", 0.6), ("red", 0.9), ("blue", 0.35), ("green", 0.95), ("cream", 0.6)]
    P.put(Q, "cream", 0.6, 1.3, name="qu")
    g = 10.5
    for j in range(5):
        for i in range(7):
            x, l = 84 + i * g + (j % 2) * 0, 307 * A_ + j * g
            rp, v = cols[(i * 4 + j * 7 + i * j) % 9]
            P.put(box(x + 0.5, l + 0.5, x + g - 0.5, l + g - 0.5), rp, lambda X_, Y_, v=v: v - 0.004 * (X_ - 112) - 0.007 * (Y_ - 385), clip="qu", dith=0.4)
            k = (i + 2 * j) % 4
            if k == 0:
                P.put(ell(x + g / 2, l + g / 2, 2.2), "wall", 1.0, clip="qu")
            elif k == 2:
                P.put(poly([(x + g / 2, l + 2), (x + g - 2, l + g / 2), (x + g / 2, l + g - 2), (x + 2, l + g / 2)]), "gold" if rp != "gold" else "red", 0.8, clip="qu")
            elif k == 3 and rp != "red":
                P.put(cap([(x + 2, l + 2), (x + g - 2, l + g - 2)], 0.7) | cap([(x + g - 2, l + 2), (x + 2, l + g - 2)], 0.7), "red", 0.6, clip="qu")
    P.put(strand(tr([(92, 319), (106, 325), (120, 319), (142, 322)]), 0.6, 0.6), "ink", 0, clip="qu")
    P.put(blob((84, 330 * A_), (88, 318 * A_), (98, 312 * A_), (104, 314 * A_), (96, 322 * A_), (93, 332 * A_)), "wall", 0.95, 1.0, lit=0.3, fall=4)        # the sheet, turned back
    P.put(cap(tr([(145, 306), (145, 349)]), 1.7), "iron", 0.62, 1.0, lit=0.4, fall=2) and P.put(ell(145, 304.4 * A_, 3.0), "brass", 0.75, 1.0, lit=0.5, fall=3)
    # his stocking, on the end of it, hopeful
    P.at(149, 312)
    P.put(blob((-4, 0), (4, 0), (4.4, 12), (10, 16), (10, 21), (2, 23), (-4, 18), n=4), "green", 0.62, 1.1, lit=0.35, fall=4, name="st")
    P.put(ell(9, 19, 3.6), "red", 0.6, clip="st") and P.put(box(-5.4, -3, 5.4, 2, 1), "wall", 1.0, 1.0)
    P.at(0, 0)


def nightlight(P):
    """A tin lamp full of star holes, turning on its shelf."""
    timber(P, 190, 297, 220, 300, "beam", 0.55, 14)
    P.put(poly(tr([(214, 300), (220, 300), (220, 307)])), "wood", 0.4, 0.9)
    P.at(204, 286)
    P.put(ell(0, 11, 9, 2.6), "brass", 0.4, 1.0)
    P.put(box(-8, -9, 8, 10, 3), "gold", lambda x, y: 0.95 - 0.02 * np.abs(x) * 1.4, 1.2, name="nl")
    for x, y, r in ((-4, -3, 2.6), (4, 3, 2.6), (3, -6, 1.6), (-4, 6, 1.6)):
        P.put(starsh(x, y, r * 1.35), "wall", 1.0, clip="nl")
    P.put(blob((-9, -9), (0, -16), (9, -9), n=4), "red", 0.6, 1.1, lit=0.4, fall=4) and P.put(ell(0, -16, 2), "brass", 0.8, 0.8)
    P.at(0, 0)


def starsh(x, y, r, turn=-90):
    return poly([(x + (r if k % 2 == 0 else r * 0.45) * cos(math.radians(turn + 36 * k)), y + (r if k % 2 == 0 else r * 0.45) * sin(math.radians(turn + 36 * k))) for k in range(10)])


# --------------------------------------------------------------------------------------------------- the stairs --
SX, SY, SW, SH = 180, 380.0, 9.0, 3.45                                        # the landing's edge; a step's width and rise


def stairs(t, P, i):
    y = P.Y / A_
    room = reg(P, 46, 358, 222, 426)
    lamp = pool(P, 160, 366, 95, 1.2)
    d = ((P.X + P.Y) % 13 < 1.2) | ((P.X - P.Y) % 13 < 1.2)
    dot = np.hypot((P.X + 6.5) % 13 - 6.5, P.Y % 13 - 6.5) < 1.8
    P.pix(room, "stair", 0.22 + 0.08 * d + 0.14 * dot + 0.62 * lamp, 0.5)
    # portraits: each has slipped
    who = ((64, 385, 9, 11.5, -9), (92, 380, 10.5, 12.5, 6), (122, 374, 9, 10.5, -5))
    for k, (x, l, a, b, rot) in enumerate(who):
        P.at(x, l, 1.0, rot)
        P.put(cap([(0, -b - 8), (-a * 0.6, -b)], 0.4) | cap([(0, -b - 8), (a * 0.6, -b)], 0.4), "gold", 0.3)
        P.put(box(-a - 3, -b - 3, a + 3, b + 3, 1), "brass", 0.55, 1.2, lit=0.55, fall=3, dith=0.3)
        P.put(box(-a, -b, a, b), "wood", 0.2, 0.8, name="pt")
        if k == 0:                                                             # great-grandfather, whiskers
            P.put(ell(0, 12, 9, 7), "soot", 0.35, clip="pt") and P.put(poly([(-2, 4), (2, 4), (0, 11)]), "wall", 1.0, clip="pt")
            P.put(ell(0, -1, 5, 6), "skin", 0.72, 0.8) and P.put(blob((-6, 1), (-3, 3), (0, 2), (3, 3), (6, 1), (6, 7), (0, 5), (-6, 7), n=3), "cream", 0.9)
            P.dot(-2, -2.4, "ink", 0), P.dot(2, -2.4, "ink", 0), P.put(cap([(-3.6, -4), (-1, -3.4)], 0.5) | cap([(3.6, -4), (1, -3.4)], 0.5), "cream", 0.9)
        elif k == 1:                                                           # great-aunt, feathers
            P.put(ell(0, 13, 10, 8), "blue", 0.5, clip="pt") and P.put(ell(0, 5.6, 5, 1.8), "wall", 1.0, clip="pt")
            P.put(ell(0, -1, 5, 6.4), "skin", 0.88, 0.8) and P.put(blob((-7, -2), (-6, -8), (0, -10), (6, -8), (7, -2), (0, -5), n=3), "red", 0.45, clip="pt")
            P.put(strand([(4, -8), (8, -11), (8, -5)], 1.5, 0.8), "green", 0.9, clip="pt")
            P.dot(-2, -1.4, "ink", 0), P.dot(2, -1.4, "ink", 0), P.dot(0, 2.6, "red", 1), P.dot(-1, 2.6, "red", 1)
        else:                                                                  # and the dog that was in charge
            P.put(ell(0, 9, 7, 7), "wood", 0.62, clip="pt") and P.put(ell(-5.4, -2, 2.6, 5), "wood", 0.35, 0.6) and P.put(ell(5.4, -2, 2.6, 5), "wood", 0.35, 0.6)
            P.put(ell(0, -2, 5, 5.4), "wood", 0.75, 0.7) and P.put(ell(0, 1.4, 3, 2.4), "cream", 0.9) and P.put(ell(0, 0.2, 1.5, 1), "ink", 0)
            P.dot(-2, -3.6, "ink", 0), P.dot(2, -3.6, "ink", 0)
    P.at(0, 0)
    # the steps: a tread, a riser with a brass rod and a lamp in it, a runner of red carpet
    n = 12
    pts = [(SX, SY)]
    for k in range(n):
        pts += [(SX - SW * k, SY + SH * (k + 1)), (SX - SW * (k + 1), SY + SH * (k + 1))]
    body = tr([(222, SY)] + pts + [(SX - SW * n, 428), (222, 428)])
    P.put(poly(body), "beam", lambda X_, Y_: 0.36 + 0.24 * (S.noise(X_ * 0.2, Y_ * 2, 3, 8) - 0.5) + 0.25 * np.clip(1 - np.abs(X_ - 170) / 90, 0, 1), 1.3, dith=0.4)
    for q, (a, b) in enumerate(((112, 146), (150, 184), (188, 216))):
        la, lb = SY + max(0, SX - a) / SW * SH + 13, SY + max(0, SX - b) / SW * SH + 13
        P.put(poly(tr([(a, la), (b, lb), (b, 419), (a, 419)])), "beam", lambda X_, Y_: 0.27 + 0.24 * (S.noise(X_ * 0.2, Y_ * 2, 3, 18) - 0.5) + 0.2 * np.clip(1 - np.abs(X_ - 170) / 90, 0, 1), 0.9, lit=-0.35, fall=2, dith=0.4)
    P.put(L(SX, SY - 0.4, 222, SY + 3.2), "beam", 0.92, 0.9)
    for k in range(n):
        x1, l = SX - SW * k, SY + SH * (k + 1)
        P.put(L(x1 - SW, l - 0.4, x1, l + 2.4), "red", 0.62 + 0.38 * (k % 2 == 0) * 0, 0.9, line="ink", lit=0.4, fall=2)
        P.put(L(x1 - SW - 0.6, l + 2.4, x1, l + 4.6), "cream", 0.72)
        sl = (slice(int(l + 5.4), int(l + 8.4)), slice(int(round(x1 - SW + 2.5)), int(round(x1 - SW + 7.5))))
        P.put(L(x1 - SW + 1.5, l + 4.8, x1 - SW + 8.5, l + 8.9), "ink", 0)
        P.ix[sl] = i + n - 1 - k
        P.touch[sl] = True


def sconce(P, x, l, i):
    """A candle in a brass bracket."""
    P.at(x, l)
    P.put(strand([(0, 13), (5, 15), (0, 8)], 0.9, 0.9), "brass", 0.7, 0.8) and P.put(ell(0, 7, 4.4, 1.7), "brass", 0.75, 0.9, lit=0.4)
    P.put(box(-1.7, -3, 1.7, 7), "cream", 0.95, 0.9, lit=0.3, fall=2)
    P.at(0, 0)
    flame(P, x, l - 4, i)


def flame(P, x, l, i):
    """A candle flame: two colours and a halo of a third."""
    X_, Y_ = P.X - x, P.Y - l * A_
    d = np.hypot(X_, np.where(Y_ < 0, Y_ / 1.9, Y_ * 1.1)) - 1.9
    sl = np.s_[:]
    halo = (d < 9) & (np.clip(1 - d / 9, 0, 1) ** 2 * 0.55 > S.bayer(P.ix.shape)) & (P.ix < 96)
    P.ix[halo] = i + 2
    P.ix[d < 0.5] = i + 1
    P.ix[np.hypot(X_, (Y_ - 0.6) / 1.4) < 1.2] = i
    P.touch |= d < 0.5


def bell(P, x, l):
    P.at(x, l)
    P.put(strand([(-6, -10), (0, -14), (6, -9), (0, -6), (-4, -9), (0, -11)], 0.8, 0.8), "soot", 0.9, 0.7)
    P.put(blob((-3, -6), (3, -6), (5, 2), (8.6, 7), (-8.6, 7), (-5, 2), n=4), "brass", lambda x, y: 0.72 - 0.05 * x, 1.2, lit=0.4, fall=4, dith=0.3)
    P.put(ell(0, 8.6, 2.2), "brass", 0.4, 0.9)
    P.at(0, 0)


def sootdoor(P, l0, l1, i, x=221):
    """An iron door in the side of the flue; the lamp over it is lit when he is behind it."""
    P.put(L(x - 6, l0 - 3, x + 9, l1 + 2, 1.5), "iron", 0.55, 1.2, lit=0.5, fall=2.5)
    P.put(L(x - 3, l0, x + 9, l1), "ink", 0)
    P.put(poly(tr([(x - 3, l0), (x - 9, l0 + 2.6), (x - 9, l1 + 2.4), (x - 3, l1)])), "iron", 0.7, 1.1, lit=0.3, fall=3)          # it stands open
    P.put(cap(tr([(x - 7.4, (l0 + l1) / 2 - 2), (x - 7.4, (l0 + l1) / 2 + 3)]), 0.8), "brass", 0.8)
    d = np.hypot(P.X - x - 1, P.Y - (l0 - 6.0) * A_)
    P.put(ell(x + 1, (l0 - 6.0) * A_, 4.2), "brass", 0.5, 0.9, lit=0.5, fall=2)
    P.ix[d < 2.9] = i


# ------------------------------------------------------------------------------------------------- the parlour --
def parlour(t, P):
    y = P.Y / A_
    room = reg(P, 46, 426, 222, 606)
    fire = np.maximum(pool(P, 262, 580, 190, 1.0), 0.9 * pool(P, 30, 560, 120, 1.2))
    b = boards(P.X, P.Y, 200, 31, grain=1.2)
    # panels: fielded, 34 wide
    fx, fy = (P.X - 46) % 35, (P.Y - 486 * A_) % 62
    dx, dy = np.minimum(fx, 35 - fx), np.minimum(fy, 62 - fy)
    e = np.minimum(dx, dy)
    v = 0.22 + 0.22 * (np.clip(b, 0, 1) - 0.5) + 0.52 * fire
    lit = np.where((e > 5) & (e < 7.4), np.where((fx < 9) | (fy < 9), 0.16, -0.14), 0) + np.where((e > 3.6) & (e <= 5), -0.25, 0)
    P.pix(room, "panel", v + lit, 0.5)
    timber(P, 46, 594, 222, 604, "panel", 0.55, 9)
    window(P, 160, 506, 198, 548, curt="green")
    # the floor: boards that come toward us
    fl = reg(P, 0, 604, 320, 640)
    z = (y - 596) / 44
    u = (P.X - 160) / np.clip(z, 0.1, 9) + 600
    k = np.floor(u / 30)
    f = (u / 30 - k) * 30 * np.clip(z, 0.1, 9)
    g = 0.5 + 0.30 * (S.hash2(k, k * 0, 3) - 0.5) + 0.34 * (S.noise(u * 1.3, 90 / np.clip(z, 0.2, 9) + k * 9, 7, 4) - 0.5)
    butt = np.abs(z - 0.25 - 0.7 * S.hash2(k, k * 0 + 2, 6)) < 0.014
    lit = np.maximum(pool(P, 268, 612, 150, 1.0), 0.75 * pool(P, 30, 610, 100))
    P.pix(fl, "panel", np.where((f < 1.0) | butt, 0.10, 0.30 + 0.26 * g + 0.40 * lit + 0.10 * (f < 2.2)), 0.35)
    P.pix(reg(P, 46, 604, 222, 605.2), "ink", 0)


def rug(P):
    """In front of the hearth, hers by right."""
    q = tr([(196, 613), (312, 613), (330, 638), (178, 638)])
    P.put(poly(q), "rug", 0.5, 1.2, name="ru")
    def tone(X_, Y_):
        z = (Y_ / A_ - 596) / 44
        u = (X_ - 254) / np.clip(z, 0.1, 9)
        w = Y_ / A_
        e = np.minimum(np.minimum(126 - np.abs(u), 999), np.minimum((w - 613) * 5, (638 - w) * 4))
        k = np.abs((u / 26) % 1 - 0.5) * 2 + np.abs(((w - 613) / 12.5) % 1 - 0.5) * 2
        return np.where(e < 6, 0.0, np.where(e < 12, 1.0, np.where(k < 0.5, 1.0, np.where(k < 0.95, 0.5, 0.42))))
    P.put(poly(q), "rug", tone, clip="ru")
    for k in range(27):
        x = 179 + k * 5.6
        P.put(cap(tr([(x, 638), (x + (x - 254) * 0.01, 641)]), 0.7), "cream", 0.8)


def coalhole(P):
    """The hatch to the cellar, open. It is where a ball goes that gets between the dogs."""
    P.put(poly(tr([(114, 611), (162, 611), (172, 642), (104, 642)])), "beam", 0.6, 1.3, lit=0.3, fall=3)
    P.put(poly(tr([(118, 614), (158, 614), (165, 642), (111, 642)])), "ink", 0, name="ch")
    y0 = P.Y / A_
    for k, (x, l, r) in enumerate(((118, 640, 7), (130, 636, 6), (142, 638, 8), (156, 640, 7), (136, 642, 8), (149, 633, 5), (124, 632, 4))):
        P.put(blob((x - r, l * A_), (x - r * 0.5, l * A_ - r * 0.8), (x + r * 0.4, l * A_ - r), (x + r, l * A_ - r * 0.2), (x + r * 0.6, l * A_ + r), (x - r * 0.6, l * A_ + r), n=2), "coal", 0.45, 0.8, lit=0.55, fall=4, clip="ch")
    for x in (134, 139):                                                      # and somebody lives there
        P.dot(x, 626 * A_, "gold", 3), P.dot(x, 627 * A_, "gold", 2)


def stove(P, i):
    """The iron stove: the pipe comes out of the top of it, and a ball goes in at the foot."""
    P.put(poly(tr([(4, 604), (60, 604), (66, 611), (0, 611)])), "stone", 0.45, 1.2, lit=0.3, fall=3)
    for x in (12, 48):
        P.put(strand(tr([(x, 594), (x + (4 if x > 30 else -4), 600), (x + (6 if x > 30 else -6), 605)]), 3.4, 2.2), "iron", 0.5, 1.0, lit=0.4, fall=2)
    iron = lambda x, y: 0.56 - 0.0016 * (x - 24) ** 2 * 0.7 + 0.14 * (S.noise(x, y, 5, 3) - 0.5)                    # noqa: E731
    P.put(L(17, 494, 43, 512), "iron", lambda x, y: 0.62 - 0.03 * np.abs(x - 26), 1.2, dith=0.4)
    P.put(blob(*tr([(10, 512), (30, 507), (50, 512), (54, 520), (6, 520)])), "iron", iron, 1.2, lit=0.4, fall=4, dith=0.4)
    P.put(blob(*tr([(6, 520), (54, 520), (58, 556), (54, 594), (6, 594), (2, 556)])), "iron", iron, 1.3, lit=0.3, fall=8, dith=0.4)
    for l in (520, 594):
        P.put(L(3, l - 2.4, 57, l + 2.4, 2), "iron", 0.62, 1.1, lit=0.5, fall=2.4)
    P.put(cap(tr([(8, 520), (52, 520)]), 0.6), "brass", 0.7)
    # the door, with its window of mica
    P.put(L(10, 530, 48, 570, 5), "iron", 0.5, 1.2, lit=0.55, fall=3)
    P.put(L(14, 534, 44, 562, 4), "ink", 0, 0.6)
    g = P.grid(L(14, 534, 44, 562).box, 0)
    sl, XX, YY = g
    d = half(E.sd_box(XX, YY, 17, 537 * A_, 41, 559 * A_) - 2)
    h = half((560 * A_ - YY) / (24 * A_))
    n = S.noise(P.X[sl], P.Y[sl] * 0.6, 7, 5)
    k = np.clip(np.floor((h * 0.9 + (n - 0.5) * 0.9 + 0.05) * 7 + (S.bayer(h.shape, sl) - 0.5) * 0.9), 0, 6).astype(int)
    P.ix[sl][d < 0] = (i + k)[d < 0]
    for x in (29,):
        P.put(cap(tr([(x, 536), (x, 560)]), 1.0), "iron", 0.6, 0.5)
    P.put(cap(tr([(16, 548), (42, 548)]), 1.0), "iron", 0.6, 0.5)
    P.put(cap(tr([(46, 548), (46, 554)]), 1.4), "brass", 0.8, 0.8)
    P.text(20, 522, "OS8088", "brass", 2)
    # the ash door, open: IN
    P.put(L(34, 573, 60, 592, 2), "iron", 0.62, 1.2, lit=0.5, fall=2.5)
    P.put(L(38, 575.5, 62, 590), "ink", 0)
    P.ix[reg(P, 38, 586, 60, 590)] = i + 1
    P.ix[reg(P, 38, 588, 60, 590)] = i + 3


def bellows(P):
    P.at(70, 602, 1.0, 14)
    P.put(cap([(-14, 0), (-22, 0)], 1.8), "brass", 0.7, 1.0, lit=0.4)
    P.put(blob((-15, 0), (-6, -7), (6, -8), (13, 0), (6, 6), (-6, 5)), "leather", 0.62, 1.2, lit=0.4, fall=5, dith=0.3, name="be")
    P.put(ell(1, -1, 3), "brass", 0.7, 0.7, clip="be")
    P.put(cap([(13, 0), (22, 1)], 2.0), "wood", 0.8, 1.0, lit=0.4)
    P.at(0, 0)


def tree(P):
    """Behind everything, eight feet of fir. Its lights are the house's string."""
    cx = 104
    P.put(L(98, 588, 110, 600), "wood", 0.4, 1.0)
    P.put(poly(tr([(90, 592), (118, 592), (114, 606), (94, 606)])), "red", 0.5, 1.2, lit=0.35, fall=4) and P.put(L(89, 590, 119, 594.5, 1), "red", 0.7, 1.1, lit=0.3)
    tiers = [(502, 526, 13), (514, 545, 22), (531, 564, 29), (549, 582, 36), (566, 596, 41)]
    for q, (a, b, w) in enumerate(tiers[::-1]):
        pts, n = [(cx, a)], max(5, w // 4)
        for k in range(n + 1):
            u = -1 + 2 * k / n
            pts.append((cx - u * w, b - 5 * (1 - u * u) * 0 - (2.6 if k % 2 else -1.6) + 3 * (1 - abs(u))))
        def tone(X_, Y_, a=a, b=b, w=w):
            r = (Y_ / A_ - a) / (b - a)
            f = np.sin((X_ - cx) / np.maximum(3.0, w * r) * 7 + Y_ * 0.2) * 0.10
            return 0.42 + f - 0.009 * (X_ - cx) - 0.30 * (1 - r) + 0.20 * (S.noise(X_ * 2.5, Y_ * 1.4, 3, 9) - 0.3) + 0.10 * (r > 0.8)
        P.put(poly(tr(pts)), "green", tone, 1.2, dith=0.5, lit=0.10, fall=3)
    # tinsel, swags of it
    for a, b, w in ((522, 526, 9), (540, 546, 17), (558, 566, 24), (576, 585, 31)):
        P.put(strand(tr([(cx - w, a), (cx - w * 0.3, b + 1), (cx + w * 0.4, b), (cx + w, a - 1)]), 1.3, 1.3), "gold", lambda X_, Y_: 0.62 + 0.38 * (np.sin(X_ * 2.4) > 0.3), 0.6, name="tn%d" % b)
        for k in range(-1, 2):
            STRING.append((cx + w * 0.72 * k + (3 if k == 0 else 0), (b if k == 0 else (a + b) / 2) - 7.5, (k + a) % 4, (k + a // 3) % 3, 90))
    for x, l, rp, v in ((92, 551, "red", 0.7), (117, 553, "blue", 0.7), (84, 570, "gold", 0.6), (124, 572, "red", 0.7), (103, 571, "blue", 0.9), (73, 591, "red", 0.7), (96, 590, "gold", 0.6), (131, 590, "blue", 0.7)):
        P.put(ell(x, l * A_, 3.3), rp, v, 0.9, lit=0.35, fall=3) and P.dot(x - 1.2, l * A_ - 1.6, "wall", 3)
    P.put(starsh(cx, 500 * A_, 8.4), "gold", 0.8, 1.1, lit=0.4, fall=3) and P.put(ell(cx - 0.6, 500 * A_ - 0.6, 1.8), "gold", 1.0)


def bellboard(P, i):
    """The servants' bell board: which room is ringing. The glass is the display, and the five bells under it are lamps."""
    P.put(L(66, 484, 222, 490), "ink", 0)
    P.put(L(72.5, 421, 218, 486, 3), "beam", lambda X_, Y_: 0.50 + 0.30 * (S.noise(X_ * 0.12, Y_ * 2.4, 3, 5) - 0.5) + 0.10 * np.clip((X_ - 100) / 120, 0, 1), 1.3, lit=0.45, fall=3, dith=0.35)
    P.put(L(76, 425, 213, 479, 1), "gold", 0.5, 1.0, lit=0.5, fall=2)
    P.put(L(78, 427, 210, 477), "ink", 0)
    for x in (75.4, 214.6):
        for l in (424.6, 482):
            P.put(ell(x, l * A_, 1.5), "brass", 0.9, 0.6)
    for k in range(5):
        x = 92 + 26 * k
        P.put(cap(tr([(x, 480), (x, 487)]), 0.8), "soot", 0.9, 0.7)
        P.put(strand(tr([(x - 4, 488), (x, 484.5), (x + 4, 488)]), 0.8, 0.8), "brass", 0.62, 0.7)
        P.at(x, 494)
        P.put(blob((-2.4, -7), (2.4, -7), (4, 0), (7, 5), (-7, 5), (-4, 0), n=4), "brass", 0.4, 1.1, lit=0.4, fall=3)
        P.put(blob((-1.4, -5.6), (1.4, -5.6), (2.8, 0.4), (5, 3.8), (-5, 3.8), (-2.8, 0.4), n=4), "brass", 0.5, name="bk")
        P.ix[P.names["bk"]] = i + k
        P.put(ell(0, 6.6, 1.8), "brass", 0.5, 0.8)
        P.at(0, 0)


def hearth(P, coals):
    """Stone jambs with blue tiles, an oak mantel; and the grate."""
    # the fireback
    m = reg(P, 228, 512, 310, 606)
    a, e, mo = brickwork(P.X, P.Y, 15, 8.4, 2)
    glow = pool(P, 269, 598, 88, 1.0)
    P.pix(m, "flueb", np.where(mo, 0.04, 0.12 + 0.18 * a + 0.5 * e + 0.62 * glow), 0.5)
    for x0, x1 in ((210, 232), (306, 322)):
        P.put(L(x0, 508, x1, 606), "stone", lambda X_, Y_: 0.45 + 0.3 * (S.noise(X_, Y_, 5, 4) - 0.5) + 0.2 * (X_ < x0 + 2), 1.3, dith=0.4, lit=0.3, fall=3)
        for k in range(5):
            l = 517 + 17 * k
            if x1 < 300:
                P.put(L(x0 + 4, l, x0 + 18, l + 13), "wall", 0.8, 0.9, name="ti") and P.put(L(x0 + 4, l, x0 + 18, l + 1.3), "wall", 1.0, clip="ti")
                x, yy = x0 + 11, (l + 6.5) * A_
                if k % 5 == 0:
                    P.put(strand([(x - 5, yy + 4), (x, yy + 2), (x + 5, yy + 4)], 0.6, 0.6) | poly([(x - 3, yy + 2), (x, yy - 5), (x + 3, yy + 2)]), "tile", 0.0, clip="ti")
                elif k % 5 == 1:
                    P.put(ell(x, yy, 3) | cap([(x - 5, yy), (x + 5, yy)], 0.6) | cap([(x, yy - 5), (x, yy + 5)], 0.6), "tile", 0.0, clip="ti") and P.put(ell(x, yy, 1.6), "tile", 1.0)
                elif k % 5 == 2:
                    P.put(poly([(x - 5, yy + 1), (x + 5, yy + 1), (x + 3, yy + 4), (x - 3, yy + 4)]) | poly([(x - 0.6, yy), (x - 0.6, yy - 6), (x + 4, yy)]), "tile", 0.0, clip="ti")
                elif k % 5 == 3:
                    P.put(blob((x - 4, yy + 2), (x, yy - 1), (x + 4, yy - 4), (x + 3, yy + 1), (x, yy + 4), n=3), "tile", 0.0, clip="ti")
                else:
                    P.put(starsh(x, yy, 5.2), "tile", 0.0, clip="ti") and P.put(ell(x, yy, 1.2), "tile", 1.0)
    # logs, on a bed of coals
    r = reg(P, 238, 586, 300, 606)
    n = S.cells(P.X, P.Y, 5.4, 3)
    k = np.clip(np.floor(S.hash2(np.floor(P.X / 5), np.floor(P.Y / 5), 3) * 6), 0, 5).astype(int)
    hump = P.Y / A_ > 588.5 + 3 * np.abs((P.X - 269) / 31) ** 2 * 1.6
    P.pix(r & hump, "ink", 0)
    P.ix[r & hump & (n[1] - n[0] > 0.22)] = (coals + k)[r & hump & (n[1] - n[0] > 0.22)]
    before = P.ix.copy()
    for a, b, rr in (((248, 588), (288, 596), 4.2), ((245, 598), (294, 593), 4.8)):
        P.put(taper(*tr([a, b]), rr, rr), "wood", lambda X_, Y_: 0.35 + 0.4 * (S.noise(X_ * 0.5, Y_ * 2, 3, 2) - 0.5), 1.1, lit=-0.4, fall=4, dith=0.3)
        for q in (a, b):
            P.put(ell(q[0], q[1] * A_, rr * 0.7, rr), "wood", 0.9, 0.8) and P.put(ell(q[0], q[1] * A_, rr * 0.3, rr * 0.5), "wood", 0.5)
    for q, (x, l, rr) in enumerate(((256, 588, 3.4), (263, 586.5, 3.8), (271, 587.5, 4.2), (279, 589, 3.6), (286, 591, 3.0), (249, 591, 3.0), (267, 591.5, 3.4), (276, 592.5, 3.2), (259, 592.5, 3.0))):
        P.put(blob((x - rr, l * A_), (x - rr * 0.4, l * A_ - rr * 0.8), (x + rr * 0.6, l * A_ - rr * 0.7), (x + rr, l * A_ + rr * 0.2), (x, l * A_ + rr * 0.8), n=3), "ink", 0, 0.7, name="em")
        P.ix[P.names["em"]] = coals + (q * 5 + 2) % 6
        P.put(cap([(x - rr * 0.6, l * A_ + rr * 0.3), (x + rr * 0.5, l * A_ + rr * 0.5)], 0.6), "ink", 0, clip="em")
    for x in (240, 298):                                                      # the grate
        P.put(cap(tr([(x, 584), (x, 605)]), 1.6), "iron", 0.55, 1.0, lit=0.4, fall=2) and P.put(ell(x, 583 * A_, 2.7), "brass", 0.75, 0.9, lit=0.5, fall=2.6)
    for l in (596, 602):
        P.put(cap(tr([(240, l), (298, l)]), 1.2), "iron", 0.5, 0.8)
    P.front = (P.ix != before) & (P.Y / A_ > 583)
    # hearthstone
    P.put(poly(tr([(208, 604.6), (322, 604.6), (322, 613), (200, 613)])), "stone", lambda X_, Y_: 0.55 + 0.3 * (S.noise(X_, Y_, 6, 7) - 0.5) + 0.3 * (Y_ / A_ > 611), 1.2, dith=0.5)


def mantel(P):
    """Drawn over whoever is in the flue."""
    P.put(L(208, 503, 322, 515), "panel", lambda X_, Y_: 0.55 + 0.3 * (S.noise(X_ * 0.12, Y_ * 2, 3, 5) - 0.5) - 0.2 * (Y_ / A_ > 512.6), 1.3, dith=0.4)
    for k in range(4):                                                         # carved holly
        x = 224 + 30 * k
        for s in (-1, 1):
            P.put(blob(*[(x + s * a, 509 * A_ + b) for a, b in ((1, 0), (4, -4), (6, -2), (9, -4), (11, 0), (9, 3), (6, 2), (4, 4))], n=2), "green", 0.55, 0.8, lit=0.4, fall=2)
        P.put(ell(x - 1.4, 509 * A_, 1.6) | ell(x + 1.4, 509 * A_ - 1, 1.6), "red", 0.8, 0.6)
    P.put(L(204, 496.4, 324, 503.6, 2), "panel", lambda X_, Y_: 0.68 + 0.26 * (S.noise(X_ * 0.1, Y_ * 2, 3, 3) - 0.5) + 0.3 * (Y_ / A_ < 498.2) - 0.25 * (Y_ / A_ > 502), 1.3, dith=0.35)


def stocking(P, x, l, rp="red", v=0.6, flip=False):
    P.at(x, l, 0.95, 0, flip)
    P.put(blob((-4, 0), (4, 0), (4.4, 13), (10, 17), (10, 22), (2, 24), (-4, 19), n=4), rp, v, 1.1, lit=0.35, fall=4, name="st")
    P.put(ell(8.6, 20, 3.4), "wall", 0.95, clip="st") and P.put(box(-5.4, -3, 5.4, 2.4, 1), "wall", 1.0, 1.0)
    P.at(0, 0)


def irons(P):
    """The shovel and the poker: what the ball rolls down to the dogs on. And the feet the dogs stand on."""
    a, b = (56, 565), (84, 583)
    P.put(taper(*tr([(60, 567.5), b]), 1.8, 1.8), "iron", 0.75, 1.1, lit=0.5, fall=2)
    P.put(poly(tr([(48, 556), (56, 556), (66, 568), (62, 573), (48, 566)])), "iron", 0.68, 1.2, lit=0.5, fall=4)
    P.put(ell(b[0] - 1, b[1] * A_ - 0.6, 2.6), "brass", 0.75, 0.8, lit=0.4)
    P.put(taper(*tr([(233, 557), (192, 583)]), 1.8, 1.9), "brass", 0.72, 1.1, lit=0.5, fall=2)
    P.put(strand(tr([(233, 557), (229, 553), (224, 556)]), 1.5, 0.9), "brass", 0.7, 0.9)
    for x, s in ((88, 1), (188, -1)):
        P.put(cap(tr([(x, 590), (x, 604)]), 2.4), "iron", 0.5, 1.1, lit=0.5, fall=2.6)
        P.put(strand(tr([(x, 598), (x - 7 * s, 601), (x - 8 * s, 607)]), 2.2, 1.6) | strand(tr([(x, 598), (x + 6 * s, 602), (x + 7 * s, 607)]), 2.2, 1.6), "iron", 0.5, 1.1, lit=0.5, fall=2.2)
        P.put(ell(x, 598 * A_, 3.0), "brass", 0.75, 0.8, lit=0.5, fall=3)


# --------------------------------------------------------------------------------------- the flue and the pipe --
def flue(P):
    m = reg(P, FL0, 84, FL1, 504)
    a, e, mo = brickwork(P.X, P.Y, 15, 8.4, 2)
    y = P.Y / A_
    side = np.clip(1 - np.minimum(P.X - FL0, FL1 - P.X) / 16, 0, 1)
    v = np.where(mo, 0.02, 0.20 + 0.26 * a + 0.6 * e - 0.12 * side) + 0.42 * np.clip((y - 420) / 90, 0, 1)
    v = v - 0.25 * (S.fnoise(P.X, P.Y, 40, 3) > 0.56)                          # soot, in clouds
    P.pix(m, "flueb", v, 0.45)


def jambs(P):
    """The bricks we see cut through, either side: the walls of the flue."""
    for x0, x1, s in ((220, FL0, 1), (FL1, 320, 0)):
        def tone(X_, Y_, x0=x0, x1=x1, s=s):
            a, e, m = brickwork(X_ - x0 + 1, Y_, 40, 8.4, 5 + s)
            ed = X_ - x0 if s else x1 - X_
            inn = (x1 - X_) if s else (X_ - x0)
            return np.where(m, 0.0, 0.50 + 0.4 * (a - 0.5) + e) + 0.3 * (inn < 1.6)
        P.put(L(x0, 98 if s else 98, x1 + (0 if s else 2), 498), "brick", tone, 1.0, dith=0.3)
        P.put(L(x0 if s else FL1, 98, (x0 + 1.2) if s else FL1 + 1.4, 498), "brick", 1.0)


def pipe(P, i):
    """The stovepipe, cut open down its length: iron, and hot air going up it."""
    n = 10
    y = P.Y / A_
    m = reg(P, 19, 90, 41, 500)
    c = (P.X - 30) / 11
    P.pix(m, "black", 0.16 + 0.55 * np.exp(-((c + 0.45) / 0.30) ** 2) + 0.20 * np.exp(-((c - 0.75) / 0.2) ** 2) - 0.3 * (P.Y % 64.8 < 1.4) + 0.2 * (np.abs(P.Y % 64.8 - 2.4) < 0.9), 0.7)
    for q, (x, amp, w, off, wd) in enumerate(((26, 3.4, 41, 0.0, 2.3), (34, 3.0, 53, 2.2, 1.9), (30, 5.0, 67, 4.0, 1.4))):
        d = np.abs(P.X - x - amp * np.sin(TAU * P.Y / w + off)) - wd * (0.62 + 0.38 * np.sin(TAU * P.Y / 29 + off * 3))
        ph = np.floor((-(P.Y + 26 * q) / 66.0) * n + (S.bayer(P.ix.shape) - 0.5) * 0.8).astype(int) % n
        k = m & (d < 0)
        P.ix[k] = (i + ph)[k]
    P.touch[m] = True
    for x0, x1 in ((15, 19.4), (40.6, 45)):
        P.put(L(x0, 100, x1, 500), "iron", lambda X_, Y_, x0=x0: 0.40 + 0.34 * (X_ < x0 + 2.0) + 0.12 * (S.noise(X_, Y_, 6, 3) - 0.5), 1.1, dith=0.3)
    for l in (134, 190, 252, 306, 360, 414, 468):
        for x0, x1 in ((12.5, 20), (40, 47.5)):
            P.put(L(x0, l - 3, x1, l + 3, 1), "iron", 0.62, 1.1, lit=0.5, fall=2)
            P.put(ell((x0 + x1) / 2, l * A_, 1.2), "brass", 0.9, 0.5)
    m = reg(P, 0, 112, 12, 640)                                                # the outside wall, and behind the pipe
    a, e, mo = brickwork(P.X + 6, P.Y, 14, 8.4, 9)
    P.pix(m & (P.ix == 0), "brick", np.where(mo, 0.0, 0.40 + 0.4 * (a - 0.5) + e), 0.3)
    P.pix(reg(P, 0, 112, 48, 498) & (P.ix == 0), "ink", 0)
    # flaps: where it lets a ball out, one a floor
    for l in (172, 280):
        P.put(L(39, l - 10, 47, l + 9), "ink", 0, 1.0)
        P.ix[reg(P, 39, l - 9, 46, l + 8)] = 0
        P.pix(reg(P, 39, l - 9, 46, l + 8), "soot", 0)
        P.put(poly(tr([(45, l - 11), (58, l - 15), (59.5, l - 12.5), (46, l - 8)])), "iron", 0.8, 1.1, lit=0.4, fall=2)
        P.put(ell(46, (l - 9.6) * A_, 1.8), "brass", 0.9, 0.6)


def floors(P):
    """What is solid between the storeys: oak, a worn bright edge on top."""
    timber(P, 46, 232, 102, 240, "beam", 0.62, 3, pegs=(54, 94))
    timber(P, 134, 232, 222, 240, "beam", 0.62, 4, pegs=(142, 178))
    for x in (102, 134):                                                       # the trapdoor, down
        P.put(ell(x, 234 * A_, 2.0), "iron", 0.7, 0.8)
    P.put(poly(tr([(101, 238), (104.6, 238), (104.6, 258), (101, 258)])), "beam", 0.75, 1.1, lit=0.3, fall=2)
    timber(P, 46, 350, 148, 358, "beam", 0.62, 5, pegs=(54, 102))
    timber(P, 180, 350, 222, 358, "beam", 0.62, 6, pegs=(190,))


# ================================================================================================ flippers ==
FLEN = 44


def dog(A):
    """A fire dog: a cast-iron dachshund, forty-four units from hip to nose. Along +x from the pivot."""
    A.put(strand([(-4, -2), (-9, -7), (-9.6, -12)], 1.9, 1.2), "iron", 0.62, 1.1, lit=0.5, fall=2)         # tail, up
    for x in (-1, 28):                                                         # far legs, near legs
        A.put(strand([(x, 3), (x + 1.6, 10)], 2.8, 2.2) | ell(x + 3.4, 10.6, 3.2, 1.9), "iron", 0.40, 1.1, lit=0.4, fall=2)
    A.put(strand([(0, 0), (12, 0.8), (22, 0.4), (32, -1.4)], 6.8, 5.8), "iron", lambda x, y: 0.52 - 0.05 * y + 0.10 * np.exp(-((y + 3.6) / 1.2) ** 2) * 3, 1.3, lit=0.42, fall=5, dith=0.35, name="bd")
    A.put(ell(0.4, 0.6, 6.4, 6.6), "iron", 0.50, lit=0.35, fall=5, clip="bd")
    A.put(ell(0, 0, 2.4), "brass", 0.75, 0.8, lit=0.5, fall=2.4)
    A.put(strand([(30.4, -7), (31.6, -1), (30, 4)], 1.5, 1.5), "red", 0.62, 0.8, lit=0.3)
    A.put(ell(30.6, 5.4, 1.9), "brass", 0.95, 0.7)
    # head: domed skull, a long muzzle, an ear like a spaniel's slipper
    A.put(blob((32, -4), (34, -9), (39, -10.4), (43, -7), (50, -3.4), (53.4, -1), (52.6, 2.4), (44, 3.4), (36, 3.2), (32.4, 0)), "iron", lambda x, y: 0.62 - 0.045 * (y + 3), 1.3, lit=0.42, fall=5, dith=0.3, name="hd")
    A.put(ell(52.4, -1.4, 2.4, 2.2), "ink", 0, 0.5) and A.dot(51.8, -2.4, "wall", 2)
    A.put(strand([(43, 1.4), (48, 1.6), (51, 0.6)], 0.5, 0.5), "ink", 0)
    A.put(ell(42.2, -5.0, 2.0, 2.0), "gold", 0.85, 0.7) and A.put(ell(42.8, -4.8, 1.0, 1.2), "ink", 0)
    A.put(blob((35, -8), (38.6, -7), (39, 0), (37, 6.4), (33, 6), (32.4, -2)), "iron", 0.40, 1.1, lit=0.45, fall=3)


def racket(A):
    A.put(cap([(-5, 0), (16, 0)], 2.6), "leather", 0.40, 1.2, lit=0.4, fall=2.4)
    for x in range(-3, 14, 4):
        A.put(cap([(x, -2.4), (x + 2, 2.4)], 0.6), "red", 0.33)
    A.put(poly([(14, -2), (26, -7), (26, 7), (14, 2)]) - poly([(19, -0.4), (26, -4), (26, 4), (19, 0.4)]), "wood", 0.8, 1.2, lit=0.4)
    A.put(ell(34, 0, 13, 9.6) - ell(34, 0, 10.4, 7.2), "wood", 0.82, 1.2, lit=0.5, fall=2)
    for k in range(-3, 4):
        A.put(cap([(34 + 3.0 * k, -7.2 * math.sqrt(1 - (k / 3.6) ** 2)), (34 + 3.0 * k, 7.2 * math.sqrt(1 - (k / 3.6) ** 2))], 0.32), "cream", 1.0)
    for k in (-1, 0, 1):
        A.put(cap([(34 - 10 * (0.93 if k else 1), 3.4 * k), (34 + 10 * (0.93 if k else 1), 3.4 * k)], 0.32), "cream", 0.75)
    A.put(ell(0, 0, 2.0), "brass", 0.8, 0.8, lit=0.4)


def cock(A):
    """The weathercock: his arrow is the flipper."""
    A.put(cap([(-15, 0), (40, 0)], 1.9), "gold", 0.62, 1.2, lit=0.5, fall=2)
    A.put(poly([(36, -7), (51, 0), (36, 7), (39.4, 0)]), "gold", 0.75, 1.2, lit=0.5, fall=3)
    A.put(poly([(-15, 0), (-23, -7), (-13, -5), (-6, 0), (-13, 5), (-23, 7)]), "gold", 0.55, 1.2, lit=0.4, fall=3)
    A.put(blob((4, -3), (-4, -12), (-3, -22), (3, -14), (12, -12), (18, -20), (23, -22), (26, -16), (22, -8), (16, -2)), "gold", 0.62, 1.2, lit=0.45, fall=5, dith=0.3, name="ck")
    A.put(blob((-3, -3), (-9, -10), (-8, -21), (-2, -25), (-3, -17), (3, -10), (5, -3)), "gold", 0.40, 1.1, lit=0.5, fall=3)
    A.put(blob((18, -21), (18.6, -27), (21.6, -24), (24, -28), (26, -23), (24, -21), n=3), "red", 0.7, 1.0, lit=0.3)
    A.put(poly([(25.4, -20), (31, -18), (25.6, -16)]), "gold", 1.0, 0.9) and A.put(ell(24.6, -14, 1.8, 3), "red", 0.62, 0.7)
    A.put(ell(22.4, -19, 1.1), "ink", 0)
    A.put(ell(0, 0, 3.0), "gold", 0.95, 1.0, lit=0.4)


def sword(A):
    A.put(poly([(9, -4.4), (40, -4.0), (49, 0), (40, 4.0), (9, 4.4)]), "beam", lambda x, y: 0.86 - 0.10 * (y > 0) + 0.2 * (S.noise(x * 0.2, y * 3, 3, 2) - 0.5), 1.3, lit=0.4, fall=3, dith=0.3)
    A.put(cap([(12, 0), (42, 0)], 0.6), "wood", 0.4)
    A.put(cap([(-5, 0), (8, 0)], 2.8), "red", 0.55, 1.2, lit=0.4, fall=2)
    for x in (-3, 1, 5):
        A.put(cap([(x, -2.6), (x + 2, 2.6)], 0.6), "gold", 0.66)
    A.put(taper((8, -10), (8, 10), 2.4, 2.4), "beam", 0.7, 1.2, lit=0.4, fall=2)
    A.put(ell(0, 0, 1.6), "brass", 0.9, 0.7)


PIV = {  # key: pivot, rest, up, drawn by
    "left": ((88, 588), 24, -26, dog), "right": ((188, 588), 156, 206, dog),
    "left2": ((58, 212), 24, -28, racket), "left3": ((32, 50), 20, -30, cock), "right3": ((214, 328), 156, 206, sword)}


class House(X.Yule):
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
            A = Art(0, max(0, int(q["piv"][1]) - 60), 320, min(self.h, int(q["piv"][1]) + 60))
            a = q["rest"] + (q["up"] - q["rest"]) * k / (n - 1)
            left = cos(math.radians(q["rest"])) < 0
            A.at(q["piv"][0], q["piv"][1], 1, a - 180 if left else a, left)
            q["fig"](A)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out


# ================================================================================================ displays ==
def little(d, x, y, rows, v=15):
    for j, r in enumerate(rows):
        for k, c in enumerate(r):
            if c != ".":
                d[y + j, x + k] = v if c == "#" else v // 2 if c == "+" else 3
    return d


def stack(d, x, f, n=24):
    """The chimney, end to end, and where he is in it: f 0 top .. 1 bottom."""
    d[1:23, x - 1] = 5
    d[1:23, x + 7] = 5
    d[0, x - 2:x] = 7
    d[0, x + 7:x + 9] = 7
    y = int(round(1 + f * 12))
    fig = ["..##...", ".####..", ".+++++.", "#+++++#", "#######", "+++#+++", "#######", ".#...#.", "##...##"]
    little(d, x, y, fig, 15)
    return d


def displays():
    """Two lists: the lid of the trunk tells you what to do; the bell board keeps the score (its words start at row 7:
    the camera's last stop cuts the glass there)."""
    X_, Y_ = np.meshgrid(np.arange(64), np.arange(24))
    top, low = [], []

    def lines(*ls):
        d = K.dots()
        for x, y, s, v, c in ls:
            K.dot_text(d, x, y, s, v, E.F5, c)
        return d

    def rule(a, b, f):
        d = lines((23, 7, a, 15, True), (23, 16, b, 9, True))
        d[3, 3:43] = 5
        return stack(d, 53, f)
    for a, b, f, a2, b2 in (("STUCK", "1 OF 6", 0.0, "BALL 1", "FLOOR 6"), ("STUCK", "1 OF 6", 0.0, "BALL 1", "1,250"), ("HO", "PUSH 2", 0.12, "HO", "FLOOR 6"), ("GOOSE", "FAT 1", 0.36, "GREASE", "FLOOR 5"),
                            ("GENTLY", "SHHHH", 0.56, "GENTLY", "FLOOR 4"), ("TOO", "HOT", 0.45, "TOO HOT", "UP 1"), ("HE IS", "IN", 0.90, "DAMPER", "SHUT"), ("HO HO", "HO", 1.0, "HO HO HO", "OUT")):
        d = lines((23, 2, a, 15, True), (23, 13, b, 9, True))
        top.append(stack(d, 53, f))
        if a2 == "HO HO HO":
            q = lines((32, 7, a2, 15, True), (32, 16, "DELIVERED", 10, True))
            q[3, 3:61] = 5
        else:
            q = rule(a2, b2, f)
        if a == "TOO":
            z = top[-1]
            z[(z == 0) & (Y_ > 21 - 3.4 * (0.5 + 0.5 * np.sin(X_ / 1.7)) * (0.5 + 0.5 * np.sin(X_ / 5.0))) & (X_ < 44)] = 5
        low.append(q)
    return top, low


# ============================================================================================= what moves ==
HUES = [(255, 52, 48), (255, 190, 40), (64, 226, 104), (72, 150, 255)]
NSTAR = 12


def star_frames(n=NSTAR, warm=(255, 236, 150), back=((26, 30, 72), (44, 64, 130))):
    out = []
    for f in range(n):
        row = []
        for k in range(n):
            d = min((k - f) % n, (f - k) % n)
            row.append(K.lerp(back[0], warm, (1.0, 0.42, 0.10)[d] if d < 3 else 0.0))
        out.append(row)
    return out


def stars(P, i):
    """The night light's stars, on their way round the walls. A star's place is its number."""
    rng = np.random.default_rng(4)
    for q, (l, off, r) in enumerate(((250, 0, 4.6), (263, 5, 3.4), (277, 2, 4.8), (291, 8, 3.6), (305, 4, 4.4))):
        step = 13.2
        for k in range(14):
            x = 50 + k * step + (q % 2) * 6
            if x > 216:
                break
            g = P.grid(starsh(x, (l + 1.5 * sin(k * 0.9 + q)) * A_, r).box, 0)
            if g is None:
                continue
            sl, XX, YY = g
            m = half(E.aa(starsh(x, (l + 1.5 * sin(k * 0.9 + q)) * A_, r).f(XX, YY))) > 0.5
            ok = m & P.wallp[sl]
            P.ix[sl][ok] = i + (k * 1 + off) % NSTAR


def draught_frames(n=10, hot=1.0):
    st = [(90, 24, 26), (180, 50, 20), (240, 112, 24), (255, 190, 60), (255, 250, 190)] if hot > 0.8 else [(24, 21, 32), (58, 24, 34), (134, 44, 34), (220, 104, 44), (255, 204, 116)] if hot > 0.4 else \
        [(12, 10, 20), (18, 15, 28), (26, 22, 38), (38, 34, 52), (56, 52, 70)]
    return [[K.grad(st, max(0, 1 - ((f - k) % n) / (n * 0.62)) ** 1.3) for k in range(n)] for f in range(n)]


def fire(t, n):
    """Logs alight: tongues of different heights that lean, split and let go of bits; drawn a frame at a time, compiled."""
    F, base, cols = 16, 599, np.array([(46, 12, 18), (120, 22, 16), (206, 58, 14), (248, 118, 20), (255, 186, 52), (255, 236, 140), (255, 254, 226)], np.float32) / 255
    win = E.mwin(234, 520, 304, 602)
    T_ = [(247, 30, 6.0, .10, 1), (254, 52, 7.5, .55, 1), (262, 74, 9.0, .25, 1), (270, 64, 8.5, .80, 1), (278, 80, 9.0, .05, 1), (286, 50, 7.5, .45, 1), (293, 32, 6.0, .70, 1), (258, 38, 6.0, .90, 2), (274, 46, 7.0, .35, 2), (283, 34, 6.0, .15, 2)]

    def fn(X_, Y_, k):
        f = k / F
        up = base * A_ - Y_
        v = np.zeros(X_.shape, np.float32)
        for x, h, w, p, q in T_:
            hh = h * (1 + 0.16 * sin(TAU * (q * f + p)) + 0.08 * sin(TAU * (2 * f + 2 * p)))
            u = np.clip(up / hh, 0, 1.6)
            c = x + (4.6 * u ** 1.3) * np.sin(TAU * (q * f + p) - u * 3.6) + 1.8 * u * np.sin(TAU * (2 * f + p * 3) - u * 8)
            wd = w * np.sqrt(np.clip(1 - u, 0, 1)) * (0.80 + 0.55 * np.sin(np.clip(u, 0, 1) * math.pi))
            a = np.clip(1 - np.abs(X_ - c) / np.maximum(wd, 0.01), 0, 1) * (u < 1)
            v = np.maximum(v, a ** 0.75 * (1.10 - 0.62 * u))
            r_ = (f * q + p) % 1                                               # a bit that has let go
            d = np.hypot(X_ - c, (up - hh * (0.96 + 0.34 * r_)) / 1.8)
            v = np.maximum(v, np.clip(1 - d / (3.0 * (1 - r_) + 0.01), 0, 1) * 0.62 * (r_ < 0.8))
        body = np.clip(1 - np.abs(X_ - 270) / 30, 0, 1) ** 0.5 * np.clip(1 - np.abs(up - 6) / 17, 0, 1)
        v = np.maximum(v, body * (0.86 + 0.12 * sin(TAU * 3 * f)))
        w = np.clip(v * (0.95 + 0.07 * sin(TAU * 2 * f + 1)) * (1 + 0.04 * np.sin(X_ * 0.9 + TAU * 3 * f)), 0, 1) * (len(cols) - 1)
        i = np.clip(w.astype(int), 0, len(cols) - 2)
        return cols[i] + (cols[i + 1] - cols[i]) * (w - i)[..., None], (v > 0.10).astype(np.float32)
    t.animate("fire", win, fn, F, n, 70, free=t.hearthfree)


def step_pattern(n=12):
    return [[1.0 if k == f else 0.45 if k == f - 1 else 0.18 if k == f - 2 else 0.0 for k in range(n)] for f in range(n + 4)]


def flick(n, stops, frames=12, seed=2, lo=0.45):
    """n shades of something hot, each wandering on its own a little: coals, mica."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 1, n)
    out = []
    for f in range(frames):
        out.append([K.grad(stops, np.clip((k + 0.5) / n * (lo + (1 - lo) * (0.5 + 0.5 * sin(TAU * (f / frames + ph[k]))) + 0.12 * sin(TAU * (2 * f / frames + ph[k] * 3))), 0, 1)) for k in range(n)])
    return out


def sparks(P, i, m, n=8):
    """What goes up the flue: dots along paths that rise; a spark's place is its number."""
    rng = np.random.default_rng(12)
    for q in range(9):
        x0, k, y = rng.uniform(FL0 + 5, FL1 - 5), int(rng.integers(0, n)), 500.0
        a, w = rng.uniform(2, 6), rng.uniform(24, 60)
        while y > 100:
            x = int(x0 + a * sin(TAU * y / w))
            if m[int(y), x]:
                P.ix[int(y), x] = i + k % n
                if q % 3 == 0:
                    P.ix[int(y) - 1, x] = i + k % n
            y -= rng.uniform(3.5, 5.5)
            k += 1


def spark_frames(n=8, hot=1.0):
    return [[K.lerp((24, 21, 32), (255, 190, 70) if hot > 0.5 else (190, 70, 40), max(0, 1 - ((f - k) % n) * 0.45) * hot) for k in range(n)] for f in range(n)]


def paint(t):
    P = Art(0, 0, 320, 640)
    P.pane = np.zeros(P.ix.shape, bool)
    R = t.R = {}
    # --- the runs that art is painted with
    R["string"] = None
    t.zone = None
    R["draught"] = t.run("draught", 10, draught_frames(10, 0.5), 80)
    R["sparks"] = t.run("sparks", 8, spark_frames(8, 0.8), 90)
    R["stars"] = t.run("stars", NSTAR, star_frames(), 150)
    WARMC = (255, 214, 96)
    R["steps"] = t.lamprun("steps", 12, WARMC, (70, 34, 22), step_pattern(), 110)
    R["doors"] = t.lamprun("doors", 5, (255, 84, 44), (62, 20, 24), [[1.0 if k == j else 0.0 for k in range(5)] for j in range(5)], 900)
    cf = [[(255, 250, 214), (255, 190 + 18 * sin(f * 1.9), 70), (110 + 26 * sin(f * 1.3), 60 + 12 * sin(f * 1.3), 40)] for f in range(9)]
    R["candle"] = t.run("candle", 3, cf, 90)
    t.zone = "top"
    R["nose"] = t.run("nose", 3, [[K.lerp((255, 120, 100), (255, 240, 220), a), K.lerp((170, 16, 30), (255, 60, 50), a), K.lerp((40, 12, 40), (170, 30, 50), a)] for a in [0.5 + 0.5 * sin(TAU * f / 12) for f in range(12)]], 90)
    R["lantern"] = t.run("lantern", 2, [[(255, 246 - 20 * abs(sin(f * 1.1)), 190), (246 + 9 * sin(f * 1.7), 164 + 26 * sin(f * 1.7), 60)] for f in range(8)], 100)
    t.zone = "low"
    R["stove"] = t.run("stove", 7, flick(7, [(60, 12, 10), (170, 40, 14), (240, 110, 24), (255, 196, 60), (255, 246, 180)], 12, 3), 90)
    R["coals"] = t.run("coals", 6, flick(6, [(40, 10, 14), (130, 24, 16), (220, 70, 18), (255, 160, 50)], 14, 5), 120)
    t.zone = None
    # --- the plate, back to front
    moon(t, P)
    P.touch[:] = False                                                         # the sky is what is not touched ...
    P.moon = P.ix > 0
    P.touch |= P.moon
    village(P)
    sleigh(P)
    P.crest = P.Y / A_ < eaves(P.X) - 1.5                                      # what stands behind the roof shows only above it
    P.ix[~P.crest & (P.X < 222) & (P.Y / A_ > 60)] = 0
    attic(t, P)
    roof(t, P)
    bedroom(t, P)
    P.wallp = (P.ix > 0) & reg(P, 48, 246, 218, 318) & ~P.pane
    keep = P.ix.copy()
    stars(P, R["stars"])
    keep2 = P.ix.copy()
    P.ix[:] = keep
    window(P, 96, 254, 134, 294)
    P.wallp &= (P.ix == keep) & ~reg(P, 84, 244, 147, 302)
    P.ix[P.wallp] = keep2[P.wallp]
    stairs(t, P, R["steps"])
    parlour(t, P)
    tree(P)
    flue(P)
    P.fluem = reg(P, FL0, 98, FL1, 497) | (reg(P, 232, 515, 306, 604))
    hearth(P, R["coals"])
    P.back = P.ix.copy()
    sparks(P, R["sparks"], reg(P, FL0, 100, FL1, 497))
    jambs(P)
    # the snow on the roof, the hole in it
    P.pix(reg(P, 48, 60, 74, 130) & (P.Y / A_ > eaves(P.X) - 1) & (P.Y / A_ < eaves(P.X) + 25), "attic", 0.12)
    for x in (47, 75):
        P.put(L(x - 2, eaves(x) - 5, x + 2, eaves(x) + 24, 1), "dust", 0.75, 1.1, lit=0.4, fall=2)
    P.pix(reg(P, 49, 60, 73, 130) & (P.Y / A_ > eaves(P.X) - 1) & (P.Y / A_ < eaves(P.X) + 25), "attic", 0.10 + 0.5 * pool(P, 62, 122, 40), 0.5)
    for x in (47, 75):                                                         # the skylight: a hole with a kerb
        snowcap(P, [(x - 4, eaves(x) - 5), (x + 4, eaves(x) - 5)], 4.0, x)
    cowl(P)
    snowcap(P, [(x, eaves(x) + 1) for x in range(78, 223, 6)], 6.0, 2)
    for f, n, x0, x1, at, sag in ((0, 7, 84, 218, lambda x: eaves(x) + 3, 3), (1, 4, 130, 216, lambda x: SY + max(0, SX - x) / SW * SH + 14.5 - max(0, x - SX) * 0.1, 4)):
        w_, B = bulbs_on(sag, n, x0, x1, at, f, f)
        wire(P, w_)
        STRING.extend(B)
    trunk(P)
    fatshelf(P)
    lantern(P, 205, 104, R["lantern"])
    bed(P)
    nightlight(P)
    floors(P)
    sconce(P, 160, 370, R["candle"])
    bell(P, 200, 366)
    bellboard(P, R["doors"])
    stove(P, R["stove"])
    pipe(P, R["draught"])
    coalhole(P)
    rug(P)
    bellows(P)
    irons(P)
    for k, (a, b) in enumerate(((203, 225), (324, 346), (362, 380))):
        sootdoor(P, a, b, R["doors"] + 1 + k)
    # over whoever is in the flue
    M = Art(0, 0, 320, 640)
    pot(M)
    M.names = {}
    snowcap(M, [(211, 80), (240, 80.5), (270, 80), (300, 80.5), (321, 80)], 4.0, 5)
    icicles(M, [(216, 89, 7), (223, 89, 4), (312, 89, 8)])
    mantel(M)
    for x, l in ((217, 488), (315, 488)):
        sconce(M, x, l, R["candle"])
    stocking(M, 214, 507, "red", 0.62)
    stocking(M, 313, 507, "green", 0.62, True)
    t.mask = M
    return P


def onto(t, P):
    """The sheet on to the table, and then the light."""
    R = t.R
    M, t.front = t.mask, P.front
    full = np.where(M.ix > 0, M.ix, P.ix)
    keep = t.lab.copy()
    t.lab[:] = np.where(full >= 96, full, 0)
    art = np.where(full >= 96, 1, full)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    a, b = displays()
    t.display(80, 130, a, 900)
    t.display(80, 428, b, 900)
    # the sky, falling
    sl = E.wwin(0, 0, 320, 116)
    y = E.YW[sl] / A_
    sky = (full[sl] == 0)
    tone = np.clip(np.floor((y - 6) / 34 + (S.bayer(y.shape, sl) - 0.5) * 1.0), 0, 2).astype(int)
    SKY = [tuple(E.TABLE[E.RAMP0["sky"] + k]) for k in range(3)]
    t.zone = "top"
    t.snowfall("snow", sl, sky, SKY, tone, n=12, lanes=64, ms=80, size=0.45)
    t.zone = None
    sl = E.wwin(48, 240, 222, 560)
    pane = P.pane[sl] & (full[sl] == 0)
    t.snowfall("pane", sl, pane, [SKY[1]], np.zeros(pane.shape, int), n=10, lanes=60, ms=95, size=0.5, seed=8)
    # the string
    x0 = [(x, l) for x, l in ((80, 0), (218, 0))]
    t.lights("string", STRING, HUES, 3, "IN WAVES", r=2.0, glow=5.0)
    # the fire
    t.zone = "low"
    t.hearthfree = P.fluem & ~t.front & (M.ix == 0)
    fire(t, 24)
    t.flush_walls()
    t.compile(False)
    # a cold glint along the snow; a gold one down the tinsel and the brass
    t.zone = "top"
    sl = E.wwin(0, 40, 320, 116)
    white = np.isin(full[sl], ramp("snow")[2:]) & (E.YW[sl] / A_ > eaves(E.XW[sl]) - 8) & (E.YW[sl] / A_ < eaves(E.XW[sl]) + 6) & (E.XW[sl] > 76) & (E.XW[sl] < 222)
    white |= np.isin(full[sl], ramp("snow")[2:]) & (E.XW[sl] >= 212) & (E.YW[sl] / A_ > 74) & (E.YW[sl] / A_ < 86)
    t.glint("moonlit", sl, white, (320 - E.XW[sl]) / 150, n=2, nphase=8, ms=110, light=(255, 255, 255), gain=0.75, width=0.10, rest=10)
    t.zone = "low"
    sl = E.wwin(60, 500, 150, 600)
    tn = np.zeros(full.shape, bool)
    for k, m in P.names.items():
        if k.startswith("tn"):
            tn |= m
    tn &= (P.ix >= ramp("gold")[0]) & (P.ix <= ramp("gold")[3])
    t.glint("tinsel", sl, tn[sl], (E.XW[sl] * 0.6 + E.YW[sl]) / 60, n=2, nphase=5, ms=90, light=(255, 255, 240), gain=0.95, width=0.14, rest=2)
    t.zone = None
    # the heat on the bricks of the flue
    sl = E.wwin(FL0, 330, FL1, 498)
    lum = E.reduce2(t.rgb)[sl] @ np.array([.3, .6, .1])
    t.firelit("flue", sl, P.fluem[sl] & (lum > 0.07) & (M.ix[sl] == 0), np.clip((E.YW[sl] / A_ - 330) / 150, 0, 1), n=12, ms=100, warm=(1.45, 0.95, 0.70), low=0.7)
    # firelight, last, on what is painted by now
    t.zone = "low"
    sl = E.wwin(120, 512, 320, 640)
    X_, Y_ = E.XW[sl], E.YW[sl]
    dd = np.hypot((X_ - 268) * 1.0, (Y_ - 606 * A_) * 1.2)
    lum = E.reduce2(t.rgb)[sl] @ np.array([.3, .6, .1])
    jamb = (Y_ / A_ > 516 + 30 * S.bayer(lum.shape, sl)[::-1]) & (((X_ > 208) & (X_ < 232)) | (X_ > 306))
    m = (dd < 95 + 50 * S.bayer(lum.shape, sl)) & (lum > 0.10) & ((Y_ / A_ > 588 + 14 * S.bayer(lum.shape, sl)[::-1]) | jamb)
    t.firelit("warm", sl, m, np.clip(1.1 - dd / 130, 0, 1), n=17, ms=90)
    t.zone = None
    return full


# =================================================================================== those who come and go ==
def ours():
    """The ball: somebody's present, round, in aqua paper with white spots and a red ribbon both ways."""
    v, u = X._grid()
    m = np.zeros((X.MAPH, X.MAPW), np.uint8)
    for a in range(6):
        for b, off in ((0.30, 0), (0.70, 0.5)):
            m[np.hypot(((u * 6 - a - off - 0.5 + 3) % 6 - 3) * 0.17 * 1.0, v - b) < 0.055] = 1
    m[np.abs(v - 0.5) < 0.065] = 2
    m[(np.abs((u * 4) % 1 - 0.5) < 0.10) & (np.abs((u * 2) % 1 - 0.5) < 0.5) & (np.floor(u * 4) % 2 == 0)] = 2
    m[v < 0.12] = 3
    return m, [(48, 208, 200), (255, 255, 255), (232, 32, 56), (255, 206, 70)]


def flame_sprite(A, k):
    """The fire, when it comes up the flue after him: four frames."""
    rng = np.random.default_rng(3)
    for rp, v, sc, up in (("red", 0.62, 1.0, 1.0), ("gold", 0.33, 0.74, 0.84), ("gold", 0.70, 0.50, 0.66), ("gold", 1.0, 0.28, 0.46)):
        for q in range(6):
            x = FL0 + 7 + 13 * q
            h = (52 + 26 * S.hash2(np.float64(q), np.float64(3), 1) + 12 * sin(TAU * (k / 4 + q * 0.37))) * up
            w = 9.5 * sc
            s_ = 5 * sin(TAU * (k / 4 + q * 0.21))
            b = 500 * A_
            A.put(blob((x - w, b), (x - w * 0.9, b - h * 0.35), (x - w * 0.3 + s_ * 0.4, b - h * 0.72), (x + s_, b - h), (x + w * 0.5 + s_ * 0.3, b - h * 0.66), (x + w * 0.9, b - h * 0.3), (x + w, b), n=4), rp, v, 0)
    for q in range(7):
        x, y = FL0 + 6 + 11 * q, 500 * A_ - 70 - (17 * k + 23 * q) % 60
        A.put(ell(x + 3 * sin(k + q), y, 1.0, 1.5), "gold", 1.0 if q % 2 else 0.66)


def puff(A, r):
    """Smoke: no outline, thin at the edge."""
    f = lambda x, y: np.minimum(np.minimum(np.hypot(x + 0.5 * r, y - 0.1 * r) - 0.62 * r, np.hypot(x - 0.45 * r, y - 0.15 * r) - 0.6 * r), np.hypot(x, y + 0.35 * r) - 0.68 * r)     # noqa: E731
    b = Sh((-1.4 * r, -1.3 * r, 1.4 * r, 1.3 * r), f)
    sl, XX, YY = A.grid(b.box, 0)
    d = half(f(XX, YY)) / r
    m = (-d * 3.0 > S.bayer(d.shape, (slice(sl[0].start + A.y0, None), slice(sl[1].start + A.x0, None))))
    A.ix[sl][m] = np.where(half(XX * 0.5 + YY) < -0.1 * r, ramp("wall")[2], ramp("wall")[1])[m]


def bang(A, k):
    """What a hat says when something lands on it: rays, and the snow off the pot."""
    for q in range(9):
        a = math.radians(-172 + 20.5 * q)
        r0, r1 = (13, 22) if k == 0 else (20, 29)
        r1 += 5 * (q % 2)
        A.put(taper((r0 * 1.25 * cos(a), r0 * sin(a)), (r1 * 1.25 * cos(a), r1 * sin(a)), 1.9, 0.5), "gold", 1.0 if q % 2 else 0.66, 0.9)
    for q in range(12):
        x = -50 + 9 * q
        y = 50 + (q * 37 % 17) * (0.6 + 0.8 * k) + 8 * k
        A.put(ell(x, y, 2.6 - 0.9 * (q % 3), 2.2 - 0.7 * (q % 3)), "wall", 1.0, 0.7, line="blue")


def parcel(A, w, h, rp, v, rib="gold", rot=0.0, rv=0.8, dots=False):
    """A present. Origin: its middle."""
    A.sub(0, 0, rot)
    A.put(box(-w, -h, w, h, 0.8), rp, lambda x, y: v - 0.10 * (x > w - 2.4) - 0.12 * (y > h - 2.4), 1.2, lit=0.35, fall=3, name="pc", dith=0.2)
    if dots:
        for a in np.arange(-w + 3, w, 6):
            for b in np.arange(-h + 3, h, 6):
                A.put(ell(a, b, 1.1), "wall", 1.0, clip="pc")
    A.put(box(-1.8, -h - 0.2, 1.8, h + 0.2) | box(-w - 0.2, -1.6, w + 0.2, 1.6), rib, rv, clip="pc")
    for s in (-1, 1):
        A.put(blob((0, -h), (3 * s, -h - 6), (8 * s, -h - 6.4), (7.4 * s, -h - 1.4), n=4), rib, rv - 0.1 * (s > 0), 1.0, lit=0.4, fall=2.4)
    A.put(ell(0, -h - 1.4, 2.0), rib, rv, 0.8)


PARCELS = [(10, 8, "blue", 0.66, "wall", 1.0, 0), (8, 11, "green", 0.62, "red", 0.62, 1), (13, 6, "gold", 0.62, "red", 0.62, 0), (8, 8, "red", 0.62, "gold", 0.8, 1), (11, 9, "cream", 0.95, "green", 0.62, 0), (7, 9, "blue", 0.35, "gold", 0.8, 1)]


def duster(A):
    """A feather duster, its business end at the origin, the handle away to the left and up."""
    A.put(taper((-54, 0), (-14, 0), 1.7, 1.7), "beam", 0.75, 1.1, lit=0.4, fall=2)
    A.put(ell(-54, 0, 2.6), "beam", 0.6, 1.0, lit=0.4)
    q = None
    for a in range(-4, 5):
        z = strand([(-14, 0), (-5, a * 1.7), (5 - 0.5 * abs(a), a * 3.1)], 2.8, 2.6)
        A.put(z, ("gold", "cream")[a % 2], (0.72, 0.95)[a % 2], 0.9, lit=0.35, fall=2)
    A.put(box(-19, -2.8, -11, 2.8, 1), "red", 0.62, 1.0, lit=0.4)


def sprites(t, P):
    M = t.mask
    y = P.Y / A_
    open_ = (P.fluem | ((y < 84) & (P.X > 0))) & ~((M.ix > 0) & (y > 74))

    def put(name, at, fn, sc=1.0, box_=None, keep=None, **kw):
        b = box_ or (max(0, at[0] - 100), max(0, at[1] - 110), min(320, at[0] + 100), min(640, at[1] + 150))
        A = Art(*b)
        A.at(at[0], at[1], sc)
        fn(A, **kw)
        A.sprite(t, name, None if keep is None else keep[b[1]:b[3], b[0]:b[2]])

    def atop(A, look, hat, k=0, legs="kick", blink=False):
        o = A.o
        santa(A, look, hat, "none", legs, k=k)
        A.o = o
        roof_shoulders(A)
        santa_face(A, look, 0, blink)
        santa_hat(A, hat)
    # on the roof
    for nm, line, kw in (("top0", 45, dict(look="worried", hat="up")), ("top1", 45, dict(look="worried", hat="up", k=1)), ("topb", 45, dict(look="worried", hat="up", blink=True)), ("top2", 45, dict(look="look", hat="up", k=1))):
        put("santa-" + nm, (FCX, line), atop, keep=open_, **kw)
    put("santa-arms", (FCX, 45), roof_arms)
    put("santa-arms1", (FCX, 45), roof_arms, k=1)
    for k, (nm, line, look, hat) in enumerate((("push0", 58, "bulge", "up"), ("push1", 66, "squash", "ball"), ("push2", 66, "tired", "flue"))):
        put("santa-" + nm, (FCX, line), lambda A, look=look, hat=hat, k=k: santa(A, look, hat, "slip", "kick", k=k % 2), keep=open_)
    # in the flue
    for k in (0, 1):
        put("santa-fat%d" % k, (FCX, 154), santa, keep=open_, look="dubious", grease=1, legs="kick", k=k)
        put("santa-shh%d" % k, (FCX, 243), santa, keep=open_, look="hold", legs="tickle", k=k)
        put("santa-hot%d" % k, (FCX, 366), santa, keep=open_, look="yell", hat="jump", arms="slip", legs="tuck", k=k, hot=1, smut=2)
        put("santa-low%d" % k, (FCX, 456), santa, keep=open_, look="tired" if k == 0 else "look", legs="kick", k=k, smut=5)
        put("santa-out%d" % k, (262, 553), out_santa, k=k)
    for k in (0, 1):
        put("bang%d" % k, (262, 44), bang, box_=(190, 4, 320, 112), k=k)
    put("santa-laugh", (FCX, 243), santa, keep=open_, look="laugh", legs="tickle")
    # his audience, behind the crest of the roof
    hill = P.crest | False
    for nm, x, l, sc, mood, nose, coat, sf in (("a", 144, 37, 0.86, "chew", None, -0.10, "green"), ("b", 173, 31, 0.88, "laugh", None, 0.06, "gold"), ("c", 201, 34, 0.92, "look", 1, 0.0, "red")):
        for v, md in ((0, mood), (1, dict(chew="chew", laugh="look", look="o")[mood]), (2, "laugh" if nm != "a" else "sly")):
            def fn(A, md=md, nose=nose, coat=coat, sf=sf, nm=nm):
                o = A.o
                if nm != "a":
                    deer_body(A, coat, dict(b="red", c="green")[nm])
                A.o = o
                deer(A, md, nose and t.R["nose"], coat, sf)
            put("deer-%s%d" % (nm, v), (x, l), fn, sc, keep=hill)
    # the attic
    for k in (0, 1):
        put("horse%d" % k, (166, 212), horse, 0.92, rock=-5 + 10 * k)
    put("tin", (206, 187), fat_tin, 0.86)
    put("tin-over", (207, 186), fat_tin, 1.0, tipped=True)

    def spill(A):
        A.at(0, 0)
        A.put(strand(tr([(200, 187), (197, 190), (196.4, 204), (197, 226)]), 3.2, 4.2) | blob(*tr([(172, 233), (176, 229), (188, 226.5), (204, 226), (215, 229), (218, 233)]), n=4) | ell(180, 229 * A_, 3.6, 2.4), "fatty", 0.55, 1.0, line="gold", lit=0.55, fall=3, dith=0.4)
        A.put(strand(tr([(196, 192), (195, 206), (195.4, 222)]), 0.8, 0.8) | strand(tr([(182, 229.6), (192, 228.6), (206, 229.4)]), 0.7, 0.7), "wall", 1.0)
    put("spill", (0, 0), spill, box_=(150, 170, 240, 240))
    # the bedroom
    for nm in ("asleep", "smile", "peek"):
        def fn(A, nm=nm):
            child_head(A, nm)
            A.put(ell(16, 9, 4.2, 3.4), "skin", 0.8, 1.0, lit=0.3)
        put("child-" + nm, (79, 311), fn, 1.0)
    put("bear", (103, 320), lambda A: teddy(A, 103, 321, 0.62, 12))

    def wand(A, k=0):
        A.sub(0, 0, 25 - 7 * k)
        duster(A)
    for k in (0, 1):
        put("duster%d" % k, (252 - 3 * k, 356 - k), wand, k=k)
    # the parlour, and her
    for nm, kw in dict(white=dict(look="up"), you=dict(look="you", eyes="half"), specks=dict(look="you", smudge=1), wtail=dict(look="up", k=1), black=dict(coat="catb", look="up", eyes="wide")).items():
        put("cat-" + nm, (224, 586), cat_sit, 1.0, **kw)
    for k in (0, 1):
        put("cat-loaf%d" % k, (246, 484), cat_loaf, 0.94, k=k, eyes="half" if k == 0 else "shut")
    for k in (0, 1):
        put("cat-knee%d" % k, (238, 603), cat_loaf, 1.0, k=k, eyes="half" if k == 0 else "shut")
    for k in range(4):
        put("flare%d" % k, (0, 0), flame_sprite, box_=(220, 400, 320, 520), keep=open_, k=k)
    for k, r_ in enumerate((6, 9, 12)):
        put("puff%d" % k, (20, 20), puff, box_=(0, 0, 44, 40), r=r_)
        put("sootfall%d" % k, (20, 20), lambda A, k=k: [A.put(ell(a + k * 2, b * 2 + 6 * k, 1.5 + (a % 3) * 0.4), "ink", 0) for a, b in ((-12, -6), (-3, -9), (6, -4), (13, -8), (-8, 2), (2, 1), (10, 4), (-14, 7), (-1, 8), (7, 9))] and None, box_=(0, 0, 44, 44))
    for k, (w, h, rp, v, rib, rv, dots) in enumerate(PARCELS):
        for q, rot in enumerate((0, -24, 32)):
            put("gift%d%s" % (k, "abc"[q]), (30, 30), parcel, box_=(0, 0, 60, 60), w=w, h=h, rp=rp, v=v, rib=rib, rot=rot, rv=rv, dots=bool(dots))
    q = np.zeros(M.ix.shape, bool)
    q[480:520, 200:] = True
    A = Art(0, 0, 320, 640)
    A.ix[:] = M.ix
    A.sprite(t, "mantel", q)
    t.cast = ["horse0", "tin", "bear", "child-asleep", "cat-white"]
    deer_ = [["deer-a0", 0, 0], ["deer-b1", 0, 0], ["deer-c0", 0, 0]]
    room = [["horse0", 0, 0], ["tin", 0, 0], ["bear", 0, 0], ["child-asleep", 0, 0]]
    t.scene_cast = {"midnight": deer_ + [["santa-top0", 0, 0], ["santa-arms", 0, 0], ["cat-white", 0, 0]] + room, "roaring": deer_ + [["flare1", 0, 0], ["santa-hot0", 0, 0], ["cat-specks", 0, 0]] + room,
                    "embers": deer_ + [["santa-low0", 0, 0], ["cat-loaf0", 0, 0]] + room,
                    "dawn": deer_ + [["santa-out0", 0, 0], ["cat-knee0", 0, 0]] + room[:3] + [["child-smile", 0, 0]]}


# ================================================================================================ the light ==
DAWN = [(112, 66, 132), (222, 122, 128), (255, 184, 122), (255, 226, 164)]


def mood(scene, c, sky=None):
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    if scene == "roaring":
        k = lum / 255
        return tuple(min(255, max(0, v)) for v in (r * 1.14 + 10 * k + 4, g * 1.0 + 2, b * 0.80))
    if scene == "embers":
        q = (r * 0.76 + 2, g * 0.66 + 2, b * 0.76 + 6)
        return tuple(min(255, max(0, v)) for v in q)
    if scene == "dawn":
        if sky is not None:
            return DAWN[sky]
        k = 1 - lum / 255
        return tuple(min(255, max(0, v)) for v in (r * 1.10 + 8 + 26 * k, g * 1.06 + 4 + 16 * k, b * 0.98 + 6 + 20 * k))
    return c


def scenes(t):
    base = [tuple(c) for c in E.TABLE]
    s0 = E.RAMP0["sky"]
    sky = [base[s0 + k] for k in range(4)]
    for sid, label, note in (("midnight", "Midnight", "Snow, a fire in the grate, and boots where there should not be any."), ("roaring", "A roaring fire", "Free rides up the pipe. He would rather you did not."),
                             ("embers", "Embers", "The damper is shut. Only the tree, and two yellow eyes."), ("dawn", "First light", "He has to be out by now.")):
        art = [mood(sid, c, k - s0 if s0 <= k < s0 + 4 else None) for k, c in enumerate(base)]
        art[0] = (0, 0, 0)
        art[1] = base[1] if sid != "embers" else (14, 9, 22)
        runs = {}
        for nm, r in t.runs.items():
            fr, ms = r["frames"], r["ms"]
            if nm in ("steps", "nose"):
                continue
            if nm == "doors":                                                  # which bell is ringing: where he is
                on = dict(midnight=(0,), roaring=(3,), embers=(4,), dawn=range(5))[sid]
                runs[nm] = ([[K.lerp(r["off"][k], r["on"][k], a if k in on else 0) for k in range(5)] for a in ((1, 0.35) if sid != "dawn" else (1,))], 300)
                continue
            if nm == "string":
                fr, ms = t.light_frames(HUES, 3, dict(midnight="IN WAVES", roaring="CHASING", embers="SLO-GLO", dawn="STEADY ON")[sid])
            elif nm in ("snow", "pane"):
                tn = [mood(sid, c, k) for k, c in enumerate(sky[:3])] if nm == "snow" else [mood(sid, sky[1], 1)]
                fl = dict(midnight=(236, 244, 255), roaring=(255, 236, 214), embers=(170, 184, 226), dawn=(255, 246, 236))[sid]
                fr = t.snow_frames(tn, 12 if nm == "snow" else 10, fl)
                ms = dict(midnight=80, roaring=60, embers=110, dawn=150)[sid]
            elif nm == "draught":
                fr, ms = draught_frames(10, dict(midnight=0.5, roaring=1.0, embers=0.1, dawn=0.1)[sid]), dict(midnight=80, roaring=45, embers=160, dawn=200)[sid]
            elif nm == "sparks":
                fr, ms = spark_frames(8, dict(midnight=0.8, roaring=1.0, embers=0.12, dawn=0.05)[sid]), dict(midnight=90, roaring=55, embers=200, dawn=300)[sid]
            elif nm == "fire" and sid in ("embers", "dawn"):
                dark = [min((q[k] for q in fr), key=sum) for k in range(r["n"])]          # what is behind the flames
                dark = [mood(sid, c if sum(c) < 170 else (34, 18, 28)) for c in dark]
                fr = [[K.lerp(c, (150, 40, 22), 0.07 + 0.07 * sin(TAU * (f / 12 + k * 0.13)) if sid == "embers" else 0.0) for k, c in enumerate(dark)] for f in range(12 if sid == "embers" else 1)]
                ms = 140
            elif nm == "fire" and sid == "roaring":
                fr, ms = [[K.lerp(c, (255, 226, 130), 0.26 * min(1, max(0, (sum(c) - 180) / 300))) for c in q] for q in fr], 50
            elif nm in ("coals", "stove"):
                if sid == "embers":
                    fr = [[(min(255, c[0] * 1.1), c[1] * 0.72, c[2] * 0.7) for c in q] for q in fr] if nm == "coals" else [[(c[0] * 0.72, c[1] * 0.42, c[2] * 0.6) for c in q] for q in fr]
                    ms = 200
                elif sid == "dawn":
                    fr = [[K.lerp((40, 34, 44), (96, 84, 92), k / r["n"]) for k in range(r["n"])]] if nm == "coals" else [[(c[0] * 0.5, c[1] * 0.4, c[2] * 0.5) for c in q] for q in fr]
                elif sid == "roaring":
                    fr, ms = [[K.lerp(c, (255, 240, 170), 0.35) for c in q] for q in fr], 60
            elif nm in ("warm", "flue"):
                if sid == "roaring":
                    fr, ms = [[tuple(min(255, v * a) for v, a in zip(c, (1.34, 1.12, 0.84))) for c in q] for q in fr], 60
                elif sid == "embers":
                    fr, ms = [[tuple(v * a for v, a in zip(mood(sid, c), (0.96, 0.84, 0.86))) for c in q] for q in fr], 170
                elif sid == "dawn":
                    m = [tuple(sum(q[k][i] for q in fr) / len(fr) for i in range(3)) for k in range(r["n"])]
                    fr = [[mood(sid, (c[0] * 0.86, c[1] * 0.92, c[2] * 1.05)) for c in m]]
            else:
                fr = [[mood(sid, c) for c in q] for q in fr]
            runs[nm] = (fr, ms)
        t.scene(sid, label, note, runs=runs, art=art, art_low=[mood(sid, c) for c in t.low_art])


def events(t):
    def flash(nm, col, seq, ms=60):
        b = t.runs[nm]["frames"]
        return {nm: ([[K.lerp(c, col, a) for c in b[k % len(b)]] for k, a in enumerate(seq)], ms)}
    on = lambda n, seq: [[(255, 220, 110) if q(k) else (70, 34, 22) for k in range(n)] for q in seq]                # noqa: E731
    t.event("ho", "Ho", flash("string", (255, 255, 230), (1, .2, .9, .2, .8, .1, .5), 70), "He has moved. Everything on the house rattles.")
    t.event("steps", "Down the stairs", {"steps": (on(12, [lambda k, f=f: f - 2 < k <= f for f in range(14)]), 80)}, "One at a time, a note each.")
    t.event("shush", "The night light", {"stars": ([[K.lerp(c, (255, 255, 230), 0.5 if (k + f) % 2 else 0) for k, c in enumerate(t.runs["stars"]["frames"][f % NSTAR])] for f in range(14)], 90)}, "Not so loud.")
    t.event("bellows", "The bellows", dict({"draught": (draught_frames(10, 1.0) * 3, 40)}, **flash("fire", (255, 244, 190), (.8, .6, .7, .4, .5, .3, .2, .1), 60), **flash("warm", (255, 170, 70), (.5, .4, .45, .3, .3, .2, .1), 60)), "Up goes the fire, up goes the ball, up goes he.")
    t.event("out", "Out", dict(flash("string", (255, 255, 255), (1, 0, 1, 0, 1, 0, 1, 0, .6), 80), **flash("candle", (255, 255, 255), (.6, .3, .1))), "Seventeen hundred years, and never once like this.")


def march(names, pts, loop, step=0.12, ox=0, oy=0):
    """A thing that moves along [(x, line, sec) ...] while its poses take turns: cast entries."""
    out, k = [], 0
    while k * step < loop - 1e-6:
        a = k * step
        q = [p for p in pts if p[2] <= a + 1e-6]
        q = q[-1] if q else pts[0]
        n = next((p for p in pts if p[2] > a + 1e-6), q)
        f = 0 if n[2] <= q[2] else (a - q[2]) / (n[2] - q[2])
        out.append((names[k % len(names)], round(q[0] + (n[0] - q[0]) * f + ox), round(q[1] + (n[1] - q[1]) * f + oy), round(a, 3), round(min(loop, a + step), 3)))
        k += 1
    return out


def turns(names, loop, step, dx=0, dy=0):
    return [(names[k % len(names)], dx, dy, round(k * step, 3), round(min(loop, k * step + step), 3)) for k in range(int(math.ceil(loop / step - 1e-6)))]


def fall(x0, l0, vx, vy, t0, t1, n=6):
    """A path under the table's own gravity: 306 true units a second a second, down."""
    out = []
    for k in range(n + 1):
        s = (t1 - t0) * k / n
        out.append((round(x0 + vx * s, 1), round(l0 + (vy * s + 153 * s * s) / A_, 1), round(t0 + s, 3)))
    return out


def story(t):
    deer0, deer1, deer2 = ["deer-a0", "deer-b1", "deer-c0"], ["deer-a0", "deer-b1", "deer-c1"], ["deer-a2", "deer-b2", "deer-c2"]
    crest = lambda x: eaves(x) - 11.5                                                                           # noqa: E731
    n = 3.0
    t.panel("It had to be your chimney", "Seventeen hundred years without a hitch. He does not go up, he does not go down, and the reindeer have opinions.", 0, sec=1.28, trail=3, led=0, hold=dict(doors=0),
            ball=[(206, crest(206), 0), (170, crest(170), 0.55), (120, crest(120), 1.05), (82, crest(82), 1.35)] + fall(76, crest(80), -60, 10, 1.4, 1.62, 2) + fall(62, 100, 0, 90, 1.65, 2.2, 3) + [(66, 203, 2.4), (92, 209, 3.0)],
            cast=[(q, 0, 0) for q in deer0] + turns(["santa-top0", "santa-top1", "santa-top0", "santa-topb", "santa-top2"], n, 0.3) + turns(["santa-arms", "santa-arms1"], n, 0.6))
    n = 2.6
    t.panel("The other end", "Two iron fire dogs are your flippers. The cat is called Soot. She is white, and nobody has ever understood why.", 440, sec=0.62, trail=3, led=1, hold=dict(doors=0), up=("left",),
            ball=fall(118, 586, 52, -270, 0, 1.65, 10) + [(184, 578, 1.95), (154, 592, 2.3), (118, 586, n)],
            cast=turns(["sootfall0", "sootfall1", "sootfall2"], n, 0.18, 236, 526), hide=())
    n = 2.0
    t.panel("Push", "Each floor needs its own idea. On the roof it is simple: land on his hat, three times, hard.", 20, event="ho", sec=0.88, trail=2, led=2, hold=dict(doors=0), up=("left3",),
            ball=fall(80, 46, 236, -122, 0, 0.72, 6) + [(256, 37, 0.86)] + fall(256, 37, -190, -130, 0.95, 1.8, 6),
            cast=[(q, 0, 0, 0, 0.7) for q in deer1] + [(q, 0, 0, 0.7, n) for q in deer2] + [("santa-push0", 0, 0, 0, 0.70), ("santa-push1", 0, 0, 0.70, 1.3), ("santa-push2", 0, 0, 1.3, n), ("bang0", 0, 0, 0.72, 0.86), ("bang1", 0, 0, 0.86, 1.02)])
    n = 2.4
    t.panel("A greasy ball", "Next, the attic. Knock down the goose fat, roll the ball through it, and in at the soot door. Twice should do it.", 112, sec=1.12, trail=4, led=3, hold=dict(doors=1), up=("left2",),
            ball=[(74, 214, 0), (98, 200, 0.12)] + fall(98, 200, 78, -150, 0.12, 1.24, 8) + [(200, 222, 1.5), (212, 219, 1.9), (224, 216, 2.1), (224, 216, n)],
            cast=[("spill", 0, 0), ("tin-over", 0, 0)] + turns(["santa-fat0", "santa-fat1"], n, 0.4) + turns(["horse0", "horse1"], n, 0.4), hide=["tin", "horse0"])
    n = 2.6
    t.panel("Gently", "A child is asleep. Down here it is done with a feather duster, and he must not laugh.", 211, sec=0.8, trail=2, led=4, hold=dict(doors=2),
            ball=fall(118, 244, 10, 0, 0, 0.66, 5) + fall(125, 299, 60, -90, 0.68, 1.54, 6) + [(168, 338, 1.8), (163, 356, 1.95), (162, 379, 2.15), (142, 389, 2.4), (124, 395, n)],
            cast=turns(["santa-shh0", "santa-shh1"], n, 0.16) + turns(["duster0", "duster1"], n, 0.16) + [("child-asleep", 0, 0, 0, 1.6), ("child-smile", 0, 0, 1.6, n)], hide=["child-asleep"])
    n = 2.0
    t.panel("Hot air", "The hotter the stove, the higher the ride. But it is all one fire, and he is sitting on it. Up he goes again.", 316, scene="roaring", sec=0.9, trail=4, led=5,
            ball=[(30, 510, 0), (28, 470, 0.35), (32, 400, 0.85), (29, 340, 1.3), (30, 300, 1.6), (30, 270, n)],
            cast=turns(["flare0", "flare1", "flare2", "flare3"], n, 0.09) + march(["santa-hot0", "santa-hot1"], [(0, 26, 0), (0, 0, 0.8), (0, -8, 1.2), (0, -30, n)], n, 0.12)
            + march(["puff0", "puff0", "puff1", "puff1", "puff2", "puff2"], [(218, 440, 0), (212, 330, 1.2)], 1.2, 0.2) + march(["puff0", "puff1", "puff1", "puff2", "puff2"], [(280, 436, 0.6), (286, 300, n)], n, 0.2)[3:])
    n = 2.4
    t.panel("Put it out", "Let the fire die. Soot can close the damper, if she can be got to lie on it. She was white this morning.", 440, scene="embers", sec=1.12, trail=3, led=6, up=("right",),
            ball=fall(166, 584, 22, -262, 0, 1.62, 10) + [(184, 577, 1.95), (166, 584, n)],
            cast=turns(["santa-low0", "santa-low1"], n, 0.4) + turns(["cat-loaf0", "cat-loaf0", "cat-loaf0", "cat-loaf0", "cat-loaf1"], n, 0.4) + march(["puff0", "puff1"], [(196, 570, 0), (204, 540, n)], n, 0.3), hide=["cat-white"])
    n = 2.6
    G = []
    for q, (g, x, l) in enumerate((("gift0b", 244, 490), ("gift4a", 262, 486), ("gift3c", 281, 489), ("gift1b", 298, 484), ("gift5a", 250, 474), ("gift2b", 274, 472), ("gift1a", 236, 470), ("gift0a", 296, 466), ("gift3a", 256, 458), ("gift4c", 281, 455),
                                   ("gift2a", 66, 622), ("gift1b", 28, 624), ("gift4c", 90, 628), ("gift3a", 47, 613), ("gift5b", 78, 610), ("gift0a", 186, 626), ("gift3b", 206, 632), ("gift5a", 309, 630))):
        G.append((g, x - 30, l - 30))
    fly = march(["gift4a", "gift4b", "gift4c"], [(p[0] - 30, p[1] - 30, p[2]) for p in fall(236, 540, -70, -170, 0, 1.5, 6)], 1.5) + march(["gift3b", "gift3a", "gift3c"], [(p[0] - 30, p[1] - 30, p[2]) for p in fall(300, 480, -10, 0, 0, 0.9, 4)], 0.9) + \
        march(["gift1a", "gift1c", "gift1b"], [(p[0] - 30, p[1] - 30, p[2]) for p in fall(210, 530, -110, -150, 0.5, 2.0, 6)], 2.0)[4:] + march(["gift5a", "gift5b", "gift5c"], [(p[0] - 30, p[1] - 30, p[2]) for p in fall(250, 470, -30, 0, 1.2, 2.3, 5)], 2.3)[10:]
    t.panel("Out", "He lands in the grate with everything that was behind him. Every parcel you flip is delivered. It is Christmas morning.", 440, scene="dawn", event="out", sec=0.76, trail=0, led=7, up=("left", "right"),
            ball=fall(136, 572, -14, -252, 0, 1.65, 9) + [(104, 580, 1.9), (136, 572, n)], balls=[fall(150, 560, 22, -150, 0, 1.0, 6) + [(166, 566, 1.2), (150, 580, 1.5)] + fall(150, 580, -4, -190, 1.6, 2.6, 5)],
            cast=G[:10] + [("mantel", 0, 0)] + turns(["santa-out0", "santa-out1"], n, 0.3) + G[10:] + fly + [("cat-knee0", 0, 0, 0, 1.3), ("cat-knee1", 0, 0, 1.3, n)], hide=["cat-white"])
    t.thumb = 0
    for nm, y in (("The roof", 0), ("The attic", 112), ("The bedroom", 230), ("The parlour", 440)):
        t.view(nm, y)


def demo(t):
    c = lambda x: eaves(x) - 11.5                                                                               # noqa: E731
    p = [(206, c(206), 0), (120, c(120), 1.0), (82, c(82), 1.3), (62, 100, 1.6), (62, 202, 2.2), (92, 209, 2.6)]
    p += fall(98, 200, 78, -150, 2.7, 3.82, 8) + [(200, 222, 4.1), (160, 222, 4.5), (120, 224, 4.9)] + fall(118, 236, 10, 60, 5.0, 5.5, 4) + fall(125, 299, 60, -90, 5.55, 6.4, 6) + [(168, 338, 6.6), (163, 356, 6.75)]
    s = 6.95
    for k in range(11):                                                        # a note each
        p.append((round(160 - SW * k, 1), round(SY + SH * (k + 2) - 8.5, 1), round(s + 0.15 * k, 2)))
    p += [(60, 424, 8.65), (59, 470, 9.0), (60, 530, 9.3), (70, 564, 9.45), (96, 581, 9.8), (122, 592, 10.1)]
    p += fall(122, 588, -36, -230, 10.15, 11.6, 7) + [(66, 560, 11.75), (54, 582, 12.0), (34, 560, 12.3), (30, 480, 12.8), (29, 380, 13.4), (31, 280, 14.0), (30, 180, 14.6), (30, 80, 15.1), (50, 40, 15.35)] + fall(70, 44, 236, -122, 15.5, 16.25, 5) + [(256, 37, 16.4), (206, c(206), 16.9)]
    t.ball(p)
    t.flips = [(2.65, "left2"), (10.1, "left"), (15.45, "left3")]


def build(out):
    t = House(NAME, COMMON, TOP, LOW, height=640, led=[(24, 12, 8), (255, 176, 60)])
    t.title = "STUCK"
    t.ball_map, t.ball_hues = ours()
    P = paint(t)
    onto(t, P)
    t.flippers = [dict(key=k, piv=p, len=FLEN, rest=a, up=b, r0=6, r1=6, fig=f) for k, (p, a, b, f) in PIV.items()]
    sprites(t, P)
    scenes(t)
    events(t)
    story(t)
    demo(t)
    return t


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t = build(out)
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    t.whole(idx, os.path.join(out, NAME + "-whole.png"))
    return t, idx


if __name__ == "__main__":
    main()
