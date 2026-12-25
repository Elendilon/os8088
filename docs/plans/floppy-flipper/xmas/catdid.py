#!/usr/bin/env python3
"""THE CAT DID IT (a PLANNING picture, no asset pipeline): section 4 of ../../FLOPPY-FLIPPER-CHRISTMAS.md.

    OPENBLAS_NUM_THREADS=1 python3 catdid.py [outdir]

One tall fir in a panelled room. HOW IT IS PAINTED: class Art (surf/overunder.py's way), straight into palette indices, one ramp a
material. The tree is some hundreds of sprays of needles, the lowest layer first, each with its own shade on what is under it.
What moves: `fur` (5 tones x 3 places, how near the fire she is), `lights` (4 hues x 3 phases), `fire`, firelight on still art,
tinsel, snow, the star, the loops of ribbon. Places are (world x, world line); inside a figure they are TRUE units.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmaskit as XK  # noqa: E402

S, K, E, C, T = XK.S, XK.K, XK.E, XK.C, XK.T
TAU, sin, cos, A_ = math.tau, math.sin, math.cos, E.ASPECT
NAME = "catdid"

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(22, 9, 16)]),
          ("wall", [(92, 78, 92), (164, 146, 150), (224, 208, 196), (255, 252, 240)]),
          ("wood", [(38, 17, 18), (60, 27, 22), (88, 43, 28), (124, 66, 36), (166, 98, 50), (212, 148, 84)]),
          ("fir", [(5, 20, 26), (8, 36, 36), (13, 58, 44), (26, 86, 50), (56, 122, 56), (112, 164, 66), (190, 214, 112)]),
          ("frost", [(24, 80, 96), (84, 154, 160)]),
          ("red", [(72, 8, 26), (138, 14, 32), (208, 32, 40), (252, 98, 74)]),
          ("gold", [(92, 46, 14), (168, 96, 18), (232, 160, 32), (255, 214, 88), (255, 246, 190)]),
          ("ging", [(112, 42, 18), (168, 74, 22), (218, 112, 32), (246, 154, 60), (255, 206, 128)]),
          ("night", [(10, 13, 38), (20, 32, 78), (44, 70, 134), (112, 154, 210)]),
          ("skin", [(178, 88, 74), (236, 152, 124), (255, 206, 178)]),
          ("eye", [(116, 172, 34), (214, 240, 84)])]
TOP = [("linen", [(120, 96, 84), (186, 160, 128), (232, 212, 172)]),
       ("teal", [(8, 70, 78), (24, 124, 120), (110, 196, 170)])]
LOW = [("rug", [(58, 10, 34), (104, 18, 40), (150, 40, 44), (30, 28, 70), (196, 140, 72)]),
       ("teal", [(8, 62, 74), (18, 112, 116), (92, 188, 168)]),
       ("viol", [(56, 26, 88), (104, 54, 140), (176, 124, 206)])]
MIX = {"white": [("wall", 1), ("wall", 2), ("wall", 3)],
       "cream": [("ging", 4), ("wall", 2), ("wall", 3)],
       "oak": [("ink", 0), ("wood", 0), ("wood", 1), ("wood", 2), ("wood", 3), ("wood", 4), ("wood", 5)],
       "dark": [("black", 0), ("ink", 0), ("wood", 0), ("wood", 1), ("wood", 2)],
       "face": [("skin", 0), ("skin", 1), ("skin", 2)],
       "beard": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "coat": [("red", 0), ("red", 1), ("red", 2), ("red", 3)],
       "brass": [("gold", 0), ("gold", 1), ("gold", 2), ("gold", 3), ("gold", 4)],
       "iron": [("ink", 0), ("night", 0), ("wall", 0), ("wall", 1), ("wall", 2)]}
RUNR = {}                                                                     # ramps made of the runs' colours


def ramp(name):
    if name in RUNR:
        return RUNR[name]
    if name in MIX:
        return np.array([E.RAMP0[n] + k for n, k in MIX[name]], np.int16)
    return np.arange(E.RAMP0[name], E.RAMP0[name] + len(E.R[name]), dtype=np.int16)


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


# ================================================================================================ colours that move ==
FUR = [(104, 38, 18), (164, 70, 22), (216, 108, 30), (246, 152, 58), (255, 204, 128)]      # stripe, shade, coat, lit, cream
NP = 3                                                                        # places: far from the fire, between, near


def fire_wob(f, n):
    """How bright a fire is, 0..1, n frames to the loop."""
    a = TAU * f / n
    return 0.5 + 0.24 * sin(a) + 0.15 * sin(3 * a + 1.1) + 0.11 * sin(5 * a + 2.3)


def fur_frames(mood="warm", n=16):
    out = []
    for f in range(n):
        w = fire_wob(f, n)
        row = []
        for p in range(NP):
            s = p / (NP - 1)
            for k, c in enumerate(FUR):
                if mood == "warm":
                    q = 0.80 + s * (0.10 + 0.34 * w)
                    v = (c[0] * q * 1.02, c[1] * q * (1 - 0.03 * s), c[2] * q * (1 - 0.20 * s * w))
                    if p == 0:
                        v = K.lerp(v, (70, 52, 92), 0.16)
                elif mood == "dark":                                          # the room is out: what the bulbs on the tree give her
                    q = 0.86 + 0.12 * s
                    on = 0.5 + 0.5 * sin(TAU * (f / n + p / 3))                # red on this side of her, gold on that, by turns
                    v = K.lerp((c[0] * q, c[1] * q * 0.92, c[2] * q * 1.1), [(150, 40, 90), (70, 90, 110), (214, 120, 40)][p], 0.10 + 0.24 * on * (0.4 + 0.15 * k))
                else:                                                         # every light there is
                    q = 1.0 + 0.10 * s * w
                    v = (c[0] * q, c[1] * q, c[2] * q)
                row.append(v)
        out.append(row)
    return out


HUES = [(255, 44, 40), (255, 176, 30), (52, 214, 84), (66, 132, 255)]
NPH = 3
WASH = [(255, 60, 50), (255, 130, 60), (170, 70, 230), (60, 120, 255)]


# ===================================================================================================== Figgy ==
def firefur(A, near):
    """The coat, painted at place 0, is moved to its place by how near the fire each pixel is (near: 0..1, sheet-shaped)."""
    b = RUNR["fur"][0]
    m = (A.ix >= b) & (A.ix < b + 5)
    d = S.noise(A.X * 1.5, A.Y * 0.6, 5.0, 11) - 0.5 + 0.30 * (S.bayer(A.ix.shape, (slice(A.y0, None), slice(A.x0, None))) - 0.5)
    p = np.clip(np.floor(np.broadcast_to(near, A.ix.shape) * NP + d * 1.2), 0, NP - 1).astype(np.int16)
    A.ix[m] += p[m] * 5


def furry(X, Y, seed=0, cell=3.4):
    """A little unevenness, along the lie of the coat."""
    return (S.noise(X * 1.6, Y * 0.7, cell, seed) - 0.5) * 0.30


def cat_head(A, x, y, z=1.0, rot=0.0, gaze=(0, 0), pupil=0.35, lid=0.12, slant=0.22, ears="up", mouth="shut", brow=0.0, low=0.0, wink=None, whisk=0.0):
    """Her face, from the bridge of her nose. gaze: where she looks, units; pupil: 0.2 a slit, 1 all pupil; lid, low: how far the lids are
    down and up (0..1); slant: which way her lids lean, + cross; ears: up, one, back, flat, perk; mouth: shut, smug, open, wild, o."""
    old = A.sub(x, y, rot, z)
    F = "fur"
    # ears, behind
    tips = {"up": ((-25, -37), (25, -37)), "one": ((-25, -37), (38, -25)), "back": ((-36, -27), (36, -27)), "flat": ((-43, -17), (43, -17)), "perk": ((-22, -41), (22, -41))}[ears]
    for s, (tx, ty) in zip((-1, 1), tips):
        a, b = (28 * s, -6), (6 * s, -19)
        A.put(blob(a, ((a[0] + tx) / 2 + 2.4 * s, (a[1] + ty) / 2 - 1), (tx, ty), ((b[0] + tx) / 2 - 1.0 * s, (b[1] + ty) / 2 - 2.6), b, (14 * s, -6), n=4), F, 0.52, 1.3, lit=0.45, fall=5, name="ear")
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1
        q = lambda p, f=0.60: (cx + (p[0] - cx) * f, cy + (p[1] - cy) * f + 1.0)                       # noqa: E731
        A.put(blob(q(a), q((tx, ty), 0.74), q(b), n=4), "face", 0.30 if s > 0 else 0.55, clip="ear")
        A.put(strand([q(b, 0.5), q((tx, ty), 0.42)], 1.5, 0.4), "cream", 0.6, clip="ear")
    # the skull and its ruff
    H = [(0, -21.5), (13, -21), (23, -14.5), (28.5, -4), (32, 5), (40, 11), (34, 14.4), (38, 20.6), (28.4, 22), (16, 28.4), (0, 30)]
    H = H + [(-a, b) for a, b in H[-2:0:-1]]
    A.put(poly(curve(H, 5)), F, lambda X, Y: 0.58 - 0.0045 * Y + furry(X, Y, 3), 1.4, lit=0.26, fall=11, dith=0.2, name="hd")
    # tabby: the M, and the cheeks
    st = strand([(0, -21), (0, -11)], 1.7, 0.8)
    for s in (-1, 1):
        st = st | strand([(7 * s, -21), (6.4 * s, -13), (4.2 * s, -9.4)], 1.9, 0.8) | strand([(15 * s, -19), (13 * s, -13.6)], 1.9, 0.8)
        st = st | strand([(30 * s, 2), (24 * s, 3.4), (20.6 * s, 3.0)], 1.6, 0.6) | strand([(33 * s, 12), (27 * s, 10.6), (21 * s, 9.4)], 1.7, 0.6)
        st = st | strand([(29 * s, 20), (24 * s, 17.4), (20 * s, 15)], 1.5, 0.5)
    A.put(st, F, 0.06, clip="hd")
    A.put(blob((-3.6, -7), (0, -10), (3.6, -7), (4.6, 4), (0, 8), (-4.6, 4)), F, 0.86, clip="hd")
    # muzzle
    A.put(ell(0, 21.5, 8.4, 6.0) | ell(-7.2, 14.6, 9.2, 7.0) | ell(7.2, 14.6, 9.2, 7.0), "cream", 0.55, name="mz", clip="hd")
    A.put(ell(-7.2, 14.0, 8.4, 6.0) | ell(7.0, 14.0, 7.6, 5.6) | ell(-1, 22.4, 6.0, 3.6), "cream", 1.0, clip="hd")
    if mouth in ("open", "wild", "o"):
        if mouth == "o":
            A.put(ell(0, 22.5, 4.6, 5.0), "red", 0.0, 0.9)
            A.put(ell(0, 24.6, 3.0, 2.2), "skin", 0.5)
        else:
            w, h = (9.0, 8.0) if mouth == "open" else (13.5, 11.0)
            A.put(blob((-w, 17.6), (-w * 0.4, 19.4), (0, 17.8), (w * 0.4, 19.4), (w, 17.6), (w * 0.72, 19 + h * 0.75), (0, 19 + h), (-w * 0.72, 19 + h * 0.75)), "red", 0.0, 1.2, name="mo")
            A.put(ell(0, 19.4 + h * 0.86, w * 0.56, h * 0.44), "skin", 0.45, clip="mo")
            for s in (-1, 1):
                A.put(poly([(s * w * 0.66, 18), (s * w * 0.36, 18.6), (s * w * 0.48, 23.4)]), "wall", 1.0, clip="mo")
    else:
        up = 2.0 if mouth == "smug" else 0.4
        A.put(strand([(0, 12), (0, 16.6)], 0.65, 0.65) | strand([(0, 16.6), (-3.6, 19.2), (-8.0, 18.4), (-10.6, 17.4 - up)], 0.75, 0.6) | strand([(0, 16.6), (3.6, 19.2), (8.0, 18.4), (10.6, 17.4 - up)], 0.75, 0.6), "ink", 0)
    A.put(blob((-4.6, 7.6), (0, 6.8), (4.6, 7.6), (2.4, 11.2), (0, 12.6), (-2.4, 11.2), n=4), "face", 0.42, 1.0, name="ns")
    A.put(ell(-1.6, 8.6, 1.6, 0.9), "face", 1.0, clip="ns")
    for s in (-1, 1):
        for a, b in ((7.0, 13.2), (10.8, 12.2), (9.2, 16.0)):
            A.dot(a * s, b, "ging", 1)
    # eyes
    for s in (-1, 1):
        ex, ey = 13.4 * s, -1.2
        shut = wink == s or lid >= 0.95
        if shut:
            c = (0.5, 6.0, 0.0) if mouth != "smug" else (5.0, -3.0, 2.0)               # asleep, the lids hang; content, they are pushed up
            A.put(strand([(ex - 8.4 * s, ey + c[0]), (ex, ey + c[1]), (ex + 9.4 * s, ey + c[2])], 1.3, 1.1), "ink", 0)
            continue
        full = blob((ex - 9.4 * s, ey + 3.6), (ex - 5 * s, ey - 5.6), (ex + 1.6 * s, ey - 9.0), (ex + 8.6 * s, ey - 5.4), (ex + 9.6 * s, ey - 0.4), (ex + 5 * s, ey + 6.0), (ex - 3.4 * s, ey + 7.2))
        top, bot = ey - 9.4 + 17 * lid, ey + 7.6 - 15 * low
        cut = Sh((ex - 14, ey - 14, ex + 14, ey + 12), lambda X, Y, s=s, ex=ex: np.maximum(top - slant * 9 * ((X - ex) * s / -9.0) * 1.0 - Y, Y - bot))
        A.put(full, "ink", 0, 1.5, clip=None, name="ey0")
        A.put(full, F, 0.34, clip="ey0")
        e = full & cut
        A.put(e, "ink", 0, 1.1, clip="ey0")
        A.put(e, "eye", lambda X, Y: 0.2 + 0.075 * (Y - ey + 2) + 0.30 * (np.hypot(X - ex, Y - ey) < 6), name="ey", dith=0.6)
        A.put(e & Sh((ex - 14, top - 9, ex + 14, top + 12), lambda X, Y, s=s, ex=ex: Y - (top - slant * 9 * ((X - ex) * s / -9.0)) - 1.7), "fir", 4 / 6, clip="ey")
        gx, gy = ex + gaze[0], ey + gaze[1]
        pr = 1.3 + 6.0 * pupil
        A.put(ell(gx, gy, pr, 6.9 if pupil < 0.8 else 7.3), "ink", 0, clip="ey")
        r = 1.5 + 0.9 * pupil
        A.put(ell(gx - 2.6, gy - 3.2, r, r), "wall", 1.0, clip="ey")
        if pupil > 0.7:
            A.put(ell(gx + 3.0, gy + 3.2, 1.2, 1.1), "eye", 1.0, clip="ey")
    # whiskers over everything
    for s in (-1, 1):
        for a, b, c, d in ((13, 13, 45, 6 - 9 * whisk), (13.4, 15.4, 47, 14.6 - 8 * whisk), (12.4, 17.6, 43, 24 - 6 * whisk)):
            A.put(strand([(a * s, b), ((a + c) / 2 * s, (b + d) / 2 - 2.4), (c * s, d)], 0.62, 0.42), "wall", 1.0 if s < 0 else 0.7)
    A.o = old


def paw(A, x, y, r=7.0, rot=0.0, beans=False, claws=False, v=0.72):
    """A front paw, toes toward +y. beans: we see it from beneath."""
    old = A.sub(x, y, rot, r / 7.0)
    toes = None
    for k, (a, b) in enumerate(((-5.2, 3.0), (-1.9, 5.0), (1.9, 5.0), (5.2, 3.0))):
        if claws:
            A.put(poly([(a - 1.2, b + 2.4), (a + 1.2, b + 2.4), (a * 1.25, b + 6.6)]), "wall", 1.0, 0.8)
        q = ell(a, b, 2.9, 3.4)
        toes = q if toes is None else toes | q
    A.put(ell(0, 0, 7.0, 6.2) | toes, "cream", 0.95, 1.2, lit=0.4, fall=4, name="pw")
    if beans:
        A.put(blob((-3.6, 1.6), (0, -2.6), (3.6, 1.6), (0, 3.0), n=4), "face", 0.4, clip="pw")
        for a, b in ((-5.4, 3.8), (-1.9, 6.0), (1.9, 6.0), (5.4, 3.8)):
            A.put(ell(a, b, 1.35, 1.5), "face", 0.45, clip="pw")
    else:
        for a in (-3.4, 0, 3.4):
            A.put(cap([(a, 4.0), (a * 1.08, 8.4)], 0.5), "ging", 0.1, clip="pw")
    A.o = old


def leg(A, pts, r0, r1, v=0.5, rings=0, out=1.4):
    """A limb of coat, with stripes across it."""
    P = curve(pts, 6, False)
    A.put(strand(pts, r0, r1), "fur", lambda X, Y: v + furry(X, Y, 7), out, lit=0.34, fall=min(r0, r1) * 0.9, dith=0.2, name="lg")
    n = len(P)
    for k in range(rings):
        i = int((k + 0.7) / (rings + 0.5) * (n - 2))
        (ax, ay), (bx, by) = P[i], P[i + 1]
        ln = math.hypot(bx - ax, by - ay) or 1
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        w = max(r0, r1)
        A.put(strand([(ax - uy * w, ay + ux * w), (ax + ux * 1.6, ay + uy * 1.6), (ax + uy * w * 0.1, ay - ux * w * 0.1)], 1.7, 0.7), "fur", 0.06, clip="lg")


def tail(A, pts, r0=6.5, r1=5.2, rings=6):
    """A thick ringed tail; the end of it is dark."""
    P = curve(pts, 7, False)
    A.put(strand(pts, r0, r1), "fur", lambda X, Y: 0.52 + furry(X, Y, 9), 1.4, lit=0.36, fall=5, dith=0.2, name="tl")
    n = len(P)
    for k in range(rings):
        i = int((k + 0.6) / rings * (n - 2))
        (ax, ay), (bx, by) = P[i], P[min(n - 1, i + 1)]
        ln = math.hypot(bx - ax, by - ay) or 1
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        w = r0 + 1
        A.put(strand([(ax - uy * w, ay + ux * w), (ax + ux * 1.4, ay + uy * 1.4), (ax + uy * w, ay - ux * w)], 1.7, 1.5), "fur", 0.06, clip="tl")
    A.put(ell(P[-1][0], P[-1][1], r1 + 2, r1 + 2), "fur", 0.10, clip="tl")


def stripes(A, lines, clip, w=2.0, w1=0.7):
    s = None
    for ln in lines:
        q = strand(ln, w, w1)
        s = q if s is None else s | q
    A.put(s, "fur", 0.06, clip=clip)


def fig_curl(A, face=None, hx=-12, hy=-6, reach=None, tw=0.0, rot=0.0):
    """Curled round the foot of the tree: about 124 wide and 62 high, from the middle of her. reach: a paw goes out to (x, y)."""
    F = "fur"
    A.put(ell(4, 24, 66, 9), "dark", 0.0)
    body = blob((-52, 14), (-46, -8), (-22, -24), (12, -31), (42, -25), (60, -6), (62, 12), (50, 25), (10, 29), (-36, 27))
    A.put(body, F, lambda X, Y: 0.52 - 0.004 * Y + furry(X, Y, 5, 4.4), 1.5, lit=0.36, fall=16, dith=0.25, name="bd")
    stripes(A, [[(20 + 9 * k, -34 + 1.1 * k * k), (22 + 10 * k, -22 + 3 * k), (18 + 9.4 * k, -8 + 3 * k)] for k in range(4)] + [[(-2, -32), (3, -24), (2, -14)]], "bd", 2.3, 0.6)
    # the haunch
    A.put(ell(37, 6, 23, 20), F, lambda X, Y: 0.60 - 0.007 * Y + furry(X, Y, 6, 4.4), 1.3, lit=0.34, fall=12, dith=0.25, name="hn")
    stripes(A, [[(57, -8), (46, -4), (38, 1)], [(61, 4), (50, 6), (42, 9)], [(59, 16), (50, 15), (44, 17)]], "hn", 2.2, 0.6)
    A.put(blob((14, 22), (22, 17), (38, 18), (43, 25), (36, 30), (18, 30)), "cream", 0.8, 1.2, lit=0.3, fall=4)
    # the tail comes round in front
    tail(A, [(60, 10), (64, 24), (44, 33), (14, 34 + tw), (-16, 34 - tw), (-42, 30 - 2 * tw)], 6.8, 5.6, 9)
    # paws under her chin
    if reach is None:
        for x in (-28, -8):
            A.put(blob((x - 8, 15), (x, 11), (x + 9, 15), (x + 10, 24), (x, 28), (x - 9, 24)), "cream", 0.9, 1.2, lit=0.3, fall=4, name="pw")
            A.put(cap([(x - 3, 23), (x - 3, 27)], 0.5) | cap([(x + 3, 23), (x + 3, 27)], 0.5), "ging", 0.1, clip="pw")
    cat_head(A, hx, hy, 1.0, rot, **(face or {}))
    if reach is not None:
        (x, y), way = reach, 1 if reach[0] > 0 else -1
        leg(A, [(8 * way, 22), (x * 0.5 + 6 * way, (22 + y) / 2 + 5), (x, y)], 8.5, 6.6, 0.55, 4)
        a = math.degrees(math.atan2(y - 22, x - 14 * way)) - 90
        paw(A, x + 3 * way, y - 2, 7.6, a, claws=True)


def fig_shelf(A, face=None, push=0.0):
    """Sitting on the shelf, a great pear of a cat, one paw on a bauble. The origin is the shelf's top under her; about 84 wide, 84 high."""
    F = "fur"
    tail(A, [(26, -6), (41, -2), (45, 12), (39, 27), (44, 40), (53, 38)], 6.6, 5.2, 7)
    body = blob((-31, 0), (-37, -14), (-31, -34), (-18, -48), (18, -48), (31, -34), (38, -14), (33, 0), (0, 3))
    A.put(body, F, lambda X, Y: 0.52 - 0.0035 * (Y + 24) + furry(X, Y, 5, 4.4), 1.5, lit=0.36, fall=15, dith=0.25, name="bd")
    stripes(A, [[(sg * 40, -30 + 9 * k), (sg * 29, -27 + 9 * k), (sg * 21, -23 + 9 * k)] for k in range(4) for sg in (-1, 1)], "bd", 2.2, 0.6)
    A.put(blob((-13, -40), (13, -40), (17, -22), (15, -6), (0, 2), (-15, -6), (-17, -22)), "cream", lambda X, Y: 0.86 - 0.010 * np.abs(X + 3) + furry(X, Y, 8), clip="bd", dith=0.5)
    for a, b in ((-6, -30), (2, -25), (-3, -18), (7, -16), (-9, -12), (3, -9)):
        A.put(strand([(a - 2, b), (a, b + 2.4), (a + 2, b)], 0.6, 0.6), "cream", 0.5, clip="bd")
    for sg in (-1, 1):                                                         # hind feet, hanging over the edge a little
        A.put(ell(sg * 25, -3, 14, 8), F, 0.56, 1.3, lit=0.3, fall=6)
        paw(A, sg * 22, 1, 8.0)
    leg(A, [(14, -36), (15, -20), (11, -6)], 7.6, 6.4, 0.55, 3)
    paw(A, 10, -2, 7.0)
    cat_head(A, -2, -62, 1.0, -4, **(face or {}))
    # the arm that does it
    x = -48 - push
    leg(A, [(-20, -30), (-34, -22), (x + 5, -17)], 8.2, 6.4, 0.60, 3)
    paw(A, x + 2, -16, 7.4, 90)


def fig_wiggle(A, sway=0.0, face=None, tx=0.0):
    """About to go: chin on the floor, behind in the air, and it wags. The origin is between her paws on the floor; 100 wide, 100 high."""
    F = "fur"
    A.put(ell(0, 0, 58, 9), "dark", 0.0)
    bx = 10 * sway
    tail(A, [(bx * 0.9, -66), (bx + 4 + 6 * sway, -84), (bx - 6 + 12 * sway + tx, -100), (bx + 6 + 16 * sway + tx, -114)], 6.4, 5.4, 6)
    # the behind: two great haunches and the back between
    A.put(blob((bx - 40, -34), (bx - 34, -62), (bx - 14, -74), (bx + 14, -74), (bx + 34, -62), (bx + 40, -34), (bx * 0.4 + 26, -14), (bx * 0.4 - 26, -14)), F,
          lambda X, Y: 0.44 - 0.004 * (Y + 40) + furry(X, Y, 5, 4.4), 1.5, lit=0.38, fall=14, dith=0.25, name="bd")
    stripes(A, [[(bx - 20 + 10 * k, -78), (bx * 0.8 - 14 + 7 * k, -62), (bx * 0.6 - 9 + 4.5 * k, -48)] for k in range(5)], "bd", 2.1, 0.8)
    stripes(A, [[(bx + sg * 44, -52 + 10 * k), (bx + sg * 32, -48 + 10 * k), (bx + sg * 25, -42 + 9 * k)] for k in range(3) for sg in (-1, 1)], "bd", 2.2, 0.6)
    for sg in (-1, 1):                                                         # hind feet, planted
        A.put(ell(bx * 0.3 + sg * 43, -5, 12, 7), "cream", 0.75, 1.3, lit=0.35, fall=5)
    # shoulders, low
    A.put(blob((-40, -4), (-37, -24), (-18, -36), (18, -36), (37, -24), (40, -4), (0, 2)), F, lambda X, Y: 0.54 - 0.004 * (Y + 16) + furry(X, Y, 6, 4.4), 1.4, lit=0.34, fall=12, dith=0.25, name="sh")
    stripes(A, [[(sg * 42, -22 + 8 * k), (sg * 32, -19 + 8 * k), (sg * 25, -14 + 7 * k)] for k in range(2) for sg in (-1, 1)], "sh", 2.1, 0.6)
    cat_head(A, 0, -27, 1.02, 0, **(face or dict(pupil=1.0, lid=-0.10, slant=0.05, ears="perk", gaze=(0, -1.5))))
    for sg in (-1, 1):
        paw(A, sg * 21, -1, 9.0)


def fig_fly(A, k=0, face=None):
    """She has gone: all four corners of her, coming at you. The origin is her middle; some 190 wide."""
    F = "fur"
    tail(A, [(14, 30), (34, 52), (62, 62 - 6 * k), (84, 52 - 12 * k), (88, 36 - 14 * k), (78, 30 - 12 * k)], 7.2, 5.6, 9)
    q = 5 * k
    for sg, hx, hy in ((-1, -72, 57), (1, 70, 70)):                             # hind legs
        leg(A, [(sg * 22, 24), (sg * 46, 36 + q), (hx, hy + q)], 15, 8.4, 0.44, 4)
        paw(A, hx + 3 * sg, hy + q + 3, 10.5, -38 * sg, beans=True, claws=True)
    body = blob((-32, -26), (32, -26), (44, 4), (41, 32), (18, 47), (-18, 47), (-41, 32), (-44, 4))
    A.put(body, F, lambda X, Y: 0.50 - 0.003 * Y + furry(X, Y, 5, 4.4), 1.5, lit=0.36, fall=13, dith=0.25, name="bd")
    stripes(A, [[(sg * 49, -8 + 11 * j), (sg * 38, -4 + 11 * j), (sg * 28, 1 + 10 * j)] for j in range(4) for sg in (-1, 1)], "bd", 2.3, 0.6)
    for sg, hx, hy in ((-1, -82, -46), (1, 84, -34)):                           # and arms, wide
        leg(A, [(sg * 20, -14), (sg * 48, -22 - q), (hx, hy - q)], 13, 8.4, 0.58, 4)
        paw(A, hx + 5 * sg, hy - q - 4, 11.5, 180 + 52 * sg, beans=True, claws=True)
    A.put(blob((-13, -24), (13, -24), (26, 2), (27, 14), (21, 32), (0, 41), (-21, 32), (-27, 14), (-26, 2)), "cream", lambda X, Y: 0.90 - 0.008 * np.abs(X + 3) - 0.004 * Y + furry(X, Y, 8), clip="bd", dith=0.5)
    for a, b in ((-8, 4), (4, 9), (-3, 17), (9, 20), (-10, 24), (1, 30)):
        A.put(strand([(a - 2.4, b), (a, b + 2.8), (a + 2.4, b)], 0.6, 0.6), "cream", 0.5, clip="bd")
    cat_head(A, 0, -40, 1.18, 6 * (1 - 2 * k), **(face or dict(pupil=0.95, lid=-0.05, slant=0.25, ears="flat", mouth="wild", whisk=1, gaze=(0, 0.5))))


def fig_lunge(A, k=0, face=None):
    """Flat out along the floor after a ball that is going the other way. The origin is the floor under her chest; 190 wide."""
    F = "fur"
    A.put(ell(-34, 3, 72, 6), "ink", 0)
    tail(A, [(-86, -12), (-106, -18), (-114, -36 - 5 * k), (-104, -52 - 6 * k), (-93, -54 - 9 * k)], 6.8, 5.6, 8)
    A.put(blob((-96, -2), (-98, -20), (-80, -38), (-46, -39), (-14, -37), (12, -24), (16, 0), (-30, 4)), F, lambda X, Y: 0.52 - 0.004 * (Y + 18) + furry(X, Y, 5, 4.4), 1.5, lit=0.36, fall=15, dith=0.25, name="bd")
    stripes(A, [[(-56 + 11 * j, -43), (-54 + 11 * j, -30), (-58 + 10 * j, -16)] for j in range(5)], "bd", 2.3, 0.6)
    A.put(ell(-73, -16, 24, 20), F, lambda X, Y: 0.60 - 0.007 * (Y + 16) + furry(X, Y, 6, 4.4), 1.3, lit=0.34, fall=12, dith=0.25, name="hn")
    stripes(A, [[(-90, -32), (-80, -27), (-72, -21)], [(-96, -20), (-85, -17), (-77, -12)], [(-94, -8), (-84, -7), (-77, -3)]], "hn", 2.2, 0.6)
    A.put(blob((-74, -5), (-58, -8), (-40, -6), (-36, 0), (-42, 5), (-72, 5)), "cream", 0.85, 1.3, lit=0.35, fall=5)
    leg(A, [(6, -8), (30, -4), (50, -2)], 8.0, 6.6, 0.40, 3)
    paw(A, 54, -2, 7.4, -90)
    y = -30 + 13 * k
    leg(A, [(20, -8), (42, -14), (62, y + 3)], 9.0, 6.8, 0.58, 3)
    paw(A, 67, y, 8.4, -122 + 26 * k, claws=True)
    cat_head(A, 0, -32, 1.02, 5, **(face or {}))


def fig_top(A, face=None, w=0.0):
    """On the very top, and content. The origin is where the tree's tip would be: she is sitting on it."""
    F = "fur"
    tail(A, [(30, 4), (47, 8), (52, 24), (44, 38), (48, 52 + 3 * w), (60, 54 + 6 * w)], 6.8, 5.4, 8)
    body = blob((-42, 10), (-41, -10), (-28, -28), (-10, -35), (16, -35), (32, -26), (43, -8), (43, 10), (26, 19), (-24, 19))
    A.put(body, F, lambda X, Y: 0.54 - 0.0045 * Y + furry(X, Y, 5, 4.4), 1.5, lit=0.36, fall=15, dith=0.25, name="bd")
    stripes(A, [[(sg * 46, -14 + 8 * k), (sg * 35, -11 + 8 * k), (sg * 27, -6 + 7 * k)] for k in range(3) for sg in (-1, 1)], "bd", 2.2, 0.6)
    A.put(blob((-15, -16), (15, -16), (18, 2), (8, 14), (-8, 14), (-18, 2)), "cream", lambda X, Y: 0.86 - 0.010 * np.abs(X + 3) + furry(X, Y, 8), clip="bd", dith=0.5)
    for sg in (-1, 1):
        A.put(ell(sg * 27, 13, 13, 8.5), F, 0.6, 1.3, lit=0.3, fall=6)
        paw(A, sg * 26, 17, 8.0, beans=True)
        paw(A, sg * 8.4, 10, 7.6)
    cat_head(A, 0, -40, 1.0, -3, **(face or dict(lid=1.0, mouth="smug")))


def look_poses(path):
    t = base()
    A = Art(0, 0, 320, 600)
    A.pix(np.ones(A.ix.shape, bool), "oak", 0.35)
    fig_curl(A.at(80, 60), dict(gaze=(-4, 3), pupil=0.55, lid=0.22))
    fig_shelf(A.at(250, 100), dict(gaze=(0, 0), pupil=0.3, lid=0.30, mouth="shut"))
    fig_wiggle(A.at(80, 210), 1)
    fig_top(A.at(230, 200))
    fig_fly(A.at(160, 330), 0)
    fig_curl(A.at(80, 460), dict(gaze=(5, -1), pupil=0.6, lid=0.1), hx=-4, reach=(70, -6))
    fig_curl(A.at(230, 460), dict(lid=1.0), hy=2, rot=5)
    firefur(A, np.clip((A.X % 160) / 160, 0, 1))
    buf = np.zeros((640, 320), np.uint8)
    buf[:600] = A.ix
    t.picture(buf, 0.3, crop=(0, 0, 320, 260), sx=5).save(path + "1.png")
    t.picture(buf, 0.3, crop=(0, 240, 320, 500), sx=5).save(path + "2.png")


def look_heads(path):
    t = base()
    A = Art(0, 0, 320, 200)
    A.pix(np.ones(A.ix.shape, bool), "oak", 0.35)
    kws = [dict(), dict(gaze=(-4, 3), pupil=0.55, lid=0.22), dict(ears="one", gaze=(4, 2), pupil=0.5, lid=0.38), dict(lid=1.0),
           dict(pupil=1.0, lid=-0.1, slant=0, ears="perk", gaze=(0, -1)), dict(pupil=0.9, lid=0, ears="flat", mouth="wild", slant=0.3, whisk=1), dict(lid=1, mouth="smug"), dict(wink=1, mouth="smug", lid=0.3)]
    for k, kw in enumerate(kws):
        cat_head(A.at(42 + 80 * (k % 4), 50 + 90 * (k // 4)), 0, 0, 0.9, **kw)
    firefur(A, np.clip((A.X % 80) / 80, 0, 1))
    buf = np.zeros((640, 320), np.uint8)
    buf[:200] = A.ix
    t.picture(buf, 0.3, crop=(0, 0, 320, 200), sx=5).save(path)


# ================================================================================================ the room ==
FX, FY = 284, 474                                                             # the middle of the fire
PIV = {"left3": ((150, 162), 46, 24), "left2": ((149, 264), 56, 24), "left1": ((148, 368), 64, 24), "left": ((146, 540), 58, 24)}   # tier: hinge, length, slope at rest
UPA = -28
LOOPS = [(114, 116), (206, 116), (92, 216), (228, 216), (82, 322), (117, 306), (203, 306), (221, 326), (52, 462), (78, 497), (262, 456), (244, 494)]      # where a hung ball's middle is


def light(X, L):
    """How much light there is on the wall: the fire's, a little of the window's, and dark in the corners."""
    d = np.hypot(X - FX, (L - FY) * A_)
    v = 0.30 + 0.62 * np.exp(-(d / 120.0) ** 1.5)
    v = v + 0.16 * np.exp(-(np.hypot(X - 70, (L - 60) * A_) / 90) ** 2) + 0.14 * np.exp(-(np.hypot(X - 262, (L - 60) * A_) / 80) ** 2)
    return v - 0.10 * np.clip((40 - X) / 40, 0, 1) * (L < 420)


def grain(X, Y, seed=0, across=False):
    """-0.5..0.5: the figure in dark oak."""
    if across:
        X, Y = Y, X
    w = X + 5 * (S.noise(X, Y * 0.12, 16, seed + 5) - 0.5)
    g = 0.55 * S.noise(w * 3.0, Y * 0.13, 7, seed) + 0.45 * S.noise(w * 5.5, Y * 0.3, 6, seed + 2)
    return g - 0.5


def panels(P):
    """Raised and fielded panels, floor to beam."""
    X, Y = P.X, P.Y
    L = Y / A_
    P.pix(np.ones(P.ix.shape, bool), "oak", np.clip(light(X, L) * 0.86 + 0.34 * grain(X, Y, 1), 0, 1), 0.3)
    for x0, x1 in ((4, 100), (108, 212), (220, 316)):
        for y0, y1 in ((20, 102), (112, 208), (218, 330), (342, 452), (462, 556)):
            for a, b in (((x0, (x0 + x1) // 2 - 3), (y0, y1)), (((x0 + x1) // 2 + 3, x1), (y0, y1))):
                m = (X >= a[0]) & (X < a[1]) & (L >= b[0]) & (L < b[1])
                e = np.minimum(np.minimum(X - a[0], a[1] - X), np.minimum(L - b[0], b[1] - L) * A_)
                g = grain(X, Y, 10 + a[0] + b[0])
                v = light(X, L) * 0.90 + 0.34 * g
                lt = np.where((np.abs(X - (a[0] + a[1]) / 2) / (a[1] - a[0]) > np.abs(L - (b[0] + b[1]) / 2) / (b[1] - b[0])), np.where(X < (a[0] + a[1]) / 2, -1, 0.6), np.where(L < (b[0] + b[1]) / 2, -1, 1))
                v = np.where(e < 1.5, 0.05, v)
                v = np.where((e >= 1.5) & (e < 6), light(X, L) * 0.8 + 0.20 * lt + 0.2 * g, v)
                v = np.where((e >= 6) & (e < 7.2), v * 0.55 + (lt > 0) * 0.16, v)
                P.pix(m, "oak", np.clip(v, 0, 1), 0.3)


def dim(P, m):
    """A soft shadow: every other pixel of m goes to ink."""
    P.ix[m & ((P.X.astype(int) + (P.Y / A_).astype(int)) % 2 == 0)] = ramp("ink")[0]


HALF = lambda X, Y: (X.astype(int) + (Y / A_).astype(int)) % 2 == 0           # noqa: E731


def beam(P, y0, y1, v=0.5, seed=3):
    L = P.Y / A_
    m = (L >= y0) & (L < y1)
    k = (L - y0) / (y1 - y0)
    P.pix(m, "oak", np.clip(v + 0.55 * grain(P.X, P.Y, seed, True) + 0.18 * (k < 0.14) - 0.30 * (k > 0.86) + 0.05 * np.sin(P.X / 9 + 3 * np.sin(P.X / 31)), 0, 1), 0.35)
    P.pix((L >= y1) & (L < y1 + 1), "ink", 0)
    dim(P, (L >= y1 + 1) & (L < y1 + 6))


def plank(A, x0, y0, x1, y1, v=0.6, seed=0, out=1.3, rp="oak", name="pk"):
    """A piece of polished oak, its grain along it, a bright upper edge. True units from the origin."""
    w, h = x1 - x0, y1 - y0
    A.put(box(x0, y0, x1, y1, min(1.5, h / 3)), rp, lambda X, Y: v + 0.5 * grain(X + seed * 7, Y, seed, w > h) + 0.26 * (Y < y0 + 1.6) - 0.22 * (Y > y1 - 1.8), out, name=name, dith=0.3)


# ------------------------------------------------------------------------------------------- the tree --
SKIRTS = [(52, 140, 5, 50), (182, 240, 34, 68), (288, 342, 50, 84), (392, 520, 62, 122)]           # from line, to line, half as wide there, and there


def tree_half(l):
    """Half the tree's width at a line: four skirts of boughs, each wider than the last."""
    best = 0
    for y0, y1, a, b in SKIRTS:
        if y0 <= l <= y1:
            best = max(best, a + (b - a) * ((l - y0) / (y1 - y0)) ** 0.85)
    return best


def spray(P, x, l, ang, ln, tone, seed=0, cool=0.0, warm=0.0, shade=True, own=None):
    """One spray of needles from (x, line): a drooping stem and needles both sides, dark below, light above and at the tip."""
    fir, fr = ramp("fir"), ramp("frost")
    a = math.radians(ang)
    px, py = x, l * A_
    n = int(ln / 1.5)
    pts = {}
    for k in range(n):
        u = k / n
        aa = a + (0.35 * u * (1 if cos(a) > 0 else -1) if abs(cos(a)) > 0.25 else 0)
        px += 1.5 * cos(aa)
        py += 1.5 * sin(aa)
        nl = (6.6 * (1 - 0.62 * u)) * (0.72 + 0.28 * ((seed * 7 + k * 3) % 5) / 4)
        for sg in (-1, 1):
            b = aa + sg * 0.62
            upper = sin(b) < sin(aa) if abs(cos(aa)) > 0.3 else sg * (1 if cos(aa) >= 0 else -1) < 0
            for q in range(int(nl) + 1):
                i, j = int(px + q * cos(b)), int((py + q * sin(b)) / A_)
                t = tone + (0.9 if upper else -0.7) + 1.5 * u + (0.8 if q > nl - 2 else 0)
                pts[(i, j)] = max(t, pts.get((i, j), -9))
    if shade:
        for (i, j) in pts:
            ii, jj = i + 2 - P.x0, j + 3 - P.y0
            if 0 <= ii < P.w and 0 <= jj < P.h:
                v = P.ix[jj, ii]
                if fir[0] < v <= fir[6]:
                    P.ix[jj, ii] = max(fir[0], v - 1)
                elif fr[0] <= v <= fr[1]:
                    P.ix[jj, ii] = fir[1]
    for (i, j), t in pts.items():
        ii, jj = i - P.x0, j - P.y0
        if 0 <= ii < P.w and 0 <= jj < P.h:
            k = int(max(0, min(6, round(t))))
            v = fir[k]
            if cool and k >= 3 and (i * 3 + j * 5 + seed) % 7 < 7 * cool:
                v = fr[min(1, k - 3)]
            elif warm and k >= 5 and (i * 3 + j * 5 + seed) % 9 < 9 * warm:
                v = ramp("gold")[2 if k < 6 else 3]
            P.ix[jj, ii] = v
            P.touch[jj, ii] = True


def tree(P):
    rng = np.random.default_rng(12)
    # the dark inside of it, and what little one sees there
    L = P.Y / A_
    hw = np.array([max((a + (b - a) * min(1, max(0, (l - y0) / (y1 - y0))) if y0 - 4 <= l <= y1 + 26 else 0) for y0, y1, a, b in SKIRTS) for l in range(640)])
    m = np.abs(P.X - 160) < hw[np.minimum(L.astype(int), 639)] * 0.80 - 2 + 4 * S.noise(P.X, P.Y, 6, 3)
    P.pix(m & (L > 60) & (L < 556), "fir", 0.0)
    for k in range(230):
        l = rng.uniform(70, 548)
        w = hw[int(l)] * 0.72
        x = rng.uniform(-w, w)
        spray(P, 160 + x, l, 90 - 72 * x / max(w, 1), rng.uniform(14, 24), rng.uniform(-0.3, 1.0), k, shade=False)
    trunk(P)
    for y0, y1, a, b in SKIRTS:
        rows = int((y1 - y0) / 6.4)
        for r in range(rows, -1, -1):
            f = r / rows
            l = y0 + (y1 - y0) * f
            half_ = a + (b - a) * f ** 0.85
            cnt = max(1, int(2 * half_ / 8.4))
            for q in sorted(range(cnt + 1), key=lambda q: -abs(q - cnt / 2)):  # the outer ones first: the middle hangs in front
                x = -half_ + 2 * half_ * q / cnt + rng.uniform(-3, 3)
                e = x / half_
                near = math.exp(-(math.hypot(160 + x - FX, (l - FY) * A_) / 95) ** 2)
                win = math.exp(-(math.hypot(160 + x - 92, (l - 160) * A_) / 74) ** 2)
                tone = 0.55 + 2.0 * f ** 1.6 + 0.5 * abs(e) + rng.uniform(-0.5, 0.5) + (0.6 if y0 < 60 else 0) + 1.5 * near + 0.4 * win
                spray(P, 160 + x * (1 - 0.16 * abs(e)), l - 15 + rng.uniform(-3, 3), 90 - 66 * e + rng.uniform(-9, 9), 15 + 11 * abs(e) + rng.uniform(-2, 4), tone, int(rng.integers(0, 99)),
                      cool=0.75 * win if e < 0.1 else 0, warm=0.26 * near if e > -0.2 else 0)


def trunk(P):
    X, L = P.X, P.Y / A_
    w = 6.0 + 10.0 * np.clip((L - 100) / 480, 0, 1) + 1.0 * np.sin(L / 9) + 9 * np.clip((L - 566) / 24, 0, 1) ** 2
    u = (X - 160) / w
    m = (np.abs(u) < 1) & (L > 78) & (L < 590)
    ridge = S.noise(X * 3.1 + 3 * np.sin(L / 13), P.Y * 0.26, 7, 4) * 0.7 + 0.3 * S.noise(X * 5, P.Y * 0.8, 6, 9)
    v = 0.30 + 0.34 * (1 - np.abs(u + 0.25)) + 0.75 * (ridge - 0.5) + 0.26 * np.clip(u, 0, 1) * np.exp(-((L - 440) / 90) ** 2)
    P.pix((np.abs(u) < 1 + 1.5 / w) & (L > 78) & (L < 590), "ink", 0)
    P.pix(m, "oak", np.clip(v, 0.06, 1), 0.3)


HEART = ("01101100", "11111110", "11111110", "01111100", "00111000", "00010000")


def gable(P, x, l, w=14.0, h=15.0, k=0):
    """A little carved gable over a pair of hinges: nothing can stand on it. Apex at (x, l)."""
    A = P.at(x, l)
    h = h * A_
    A.put(poly([(0, 1), (w - 1, h), (w - 1, h + 10), (0, h + 14), (-w + 1, h + 10), (-w + 1, h)]), "oak", lambda X, Y: 0.36 + 0.5 * grain(X, Y, 30 + k), 1.2, lit=0.1, dith=0.3)
    for sg in (-1, 1):
        A.put(poly([(0, -3.4), (sg * (w + 3), h - 1), (sg * (w + 1.4), h + 3.2), (0, 2.6)]), "wood", lambda X, Y, sg=sg: (1.0 if sg < 0 else 0.72) - 0.40 * (np.floor(np.abs(X) / 3.2) % 2), 1.3)
    A.put(ell(0, -3.2, 2.7), "gold", 0.8, 1.1, lit=0.4, fall=2)
    for b, row in enumerate(HEART):
        for a, c in enumerate(row):
            if c == "1":
                P.ix[int(l + 10 + b), int(x - 4 + a)] = ramp("red")[3 if (a in (1, 2) and b < 2) else 2]


def hinge(P, x, l):
    P.at(x, l).put(ell(0, 0, 8.6, 8.2), "oak", 0.34, 1.3, lit=0.3, fall=5)


# ------------------------------------------------------------------------------------- what is on the walls --
WIN = (16, 118, 90, 196)


def window(P):
    x0, y0, x1, y1 = WIN
    A = P.at(0, 0)
    y0u, y1u = y0 * A_, y1 * A_
    A.put(box(x0 - 7, y0u - 9, x1 + 7, y1u + 5), "oak", lambda X, Y: 0.62 + 0.4 * grain(X, Y, 41), 1.5, lit=0.25, fall=4, dith=0.3)
    A.put(box(x0, y0u, x1, y1u), "night", 0.2, 1.4, name="gl")
    X, L = P.X, P.Y / A_
    g = P.names["gl"]
    hill = 172 + 7 * np.sin(X / 17 + 1.0) + 2 * np.sin(X / 6)
    P.pix(g & (L > hill), "night", 0.62 + 0.16 * np.sin(X / 9 + L / 5), 0.5)
    hill2 = 184 + 4 * np.sin(X / 13 + 4)
    P.pix(g & (L > hill2), "frost", 1.0)
    P.pix(g & (L > hill2 + 3), "wall", 0.72, 0.5)
    for k, (x, h) in enumerate(((24, 15), (32, 22), (80, 18), (87, 12))):      # firs out there
        for j in range(h):
            w = 1 + int((j % 6) * 0.7 + j * 0.16)
            P.pix(g & (np.abs(X - x) < w) & (L.astype(int) == 186 - h + j), "night", 0.0 if k % 2 else 0.33)
    P.pix(g & (np.abs(X - 66) < 7) & (L > 176) & (L < 186), "night", 0.0)       # and one house, with somebody up
    P.pix(g & (np.abs(X - 66) < 10 - (177 - L)) & (L > 169) & (L <= 177), "wall", 0.95)
    P.pix(g & (((np.abs(X - 63.5) < 1.6) | (np.abs(X - 69.5) < 1.6)) & (L > 178) & (L < 183)), "gold", 0.75)
    P.names["sky"] = g & (L < hill)
    A.put(ell(75, 134 * A_, 7.4), "wall", 1.0, clip="gl")
    A.put(ell(71.6, 132.6 * A_, 6.2), "night", 0.2, clip="gl")
    P.names["sky"] &= ~(np.hypot(X - 75, P.Y - 134 * A_) < 8.4)
    A.put(box(50.5, y0u, 54.5, y1u), "oak", lambda X, Y: 0.66 + 0.3 * grain(X, Y, 42), 1.0, lit=0.2, fall=2, name="bar")      # bars
    P.names["sky"] &= ~P.names["bar"]
    A.put(box(x0, 155 * A_ - 2, x1, 155 * A_ + 2), "oak", lambda X, Y: 0.66 + 0.3 * grain(X, Y, 43, True), 1.0, lit=0.2, fall=2, name="bar")
    P.names["sky"] &= ~P.names["bar"]
    mid = 155 * A_ - 2
    for cx, cy, sx in ((x0, y1u, 1), (54.5, y1u, 1), (x0, mid, 1), (x1, y1u, -1), (50.5, y1u, -1), (x1, mid, -1), (54.5, mid, 1), (50.5, mid, -1)):      # snow in the corners of the panes
        A.put(blob((cx - 1 * sx, cy + 1), (cx - 1 * sx, cy - 10), (cx + 5 * sx, cy - 4.6), (cx + 14 * sx, cy - 2.4), (cx + 17 * sx, cy + 1)), "wall", 0.9, clip="gl", name="fr")
        P.names["sky"] &= ~P.names["fr"]
        A.put(strand([(cx, cy - 8), (cx + 6 * sx, cy - 3.6), (cx + 15 * sx, cy - 1.6)], 0.8, 0.5), "frost", 1.0, clip="gl", name="fr")
        P.names["sky"] &= ~P.names["fr"]
    # curtains
    A.put(poly(curve(tr([(0, 104), (16, 104), (22, 126), (12, 158), (9, 170), (14, 186), (18, 208), (0, 208)]), 4)), "red", lambda X, Y: 0.40 + 0.34 * np.sin(X * 0.95 + 3 * np.sin(Y / 40)), 1.4, dith=0.4, name="cu")
    A.put(strand(tr([(0, 166), (8, 170), (14, 167)]), 2.4, 2.0), "gold", 0.6, 1.0, lit=0.4, fall=2)
    A.put(poly(curve(tr([(90, 104), (104, 104), (106, 130), (103, 164), (106, 206), (96, 208), (94, 166), (97, 136)]), 4)), "red", lambda X, Y: 0.40 + 0.34 * np.sin(X * 0.95 + 2 * np.sin(Y / 50)), 1.4, dith=0.4)
    A.put(box(0, 101 * A_, 106, 105 * A_, 2), "gold", 0.45, 1.3, lit=0.45, fall=2)
    A.put(ell(107, 103 * A_, 4.2), "gold", 0.6, 1.2, lit=0.5, fall=3)
    # the sill, and a candle in the window
    plank(A, 4, 200 * A_, 102, 208 * A_, 0.66, 44)
    A.put(box(35, 186 * A_, 41, 200 * A_, 1), "cream", 0.75, 1.1, lit=0.3, fall=3)
    A.put(ell(38, 200 * A_ - 1, 8, 2.6), "gold", 0.5, 1.1, lit=0.4, fall=2)


BELLS = [(28, 238), (70, 246), (42, 290)]


def bell(P, x, l, r=12.0, rp="gold"):
    A = P.at(x, l)
    A.put(blob((-r * 0.42, -r * 0.92), (r * 0.42, -r * 0.92), (r * 0.72, -r * 0.1), (r * 1.08, r * 0.62), (-r * 1.08, r * 0.62), (-r * 0.72, -r * 0.1)), rp, 0.52, 1.5, lit=0.55, fall=r * 0.7, name="be")
    P.bell |= P.names["be"]
    A.put(ell(0, r * 0.86, r * 0.24), "gold", 0.4, 1.2, lit=0.4, fall=2)
    A.put(ell(0, r * 0.62, r * 1.10, r * 0.26), rp, 0.25, 1.3)
    A.put(ell(0, r * 0.58, r * 0.9, r * 0.13), "ink", 0)
    A.put(strand([(-r * 0.36, -r * 0.62), (-r * 0.5, -r * 0.1), (-r * 0.76, r * 0.36)], r * 0.12, r * 0.08), "gold", 1.0, clip="be")
    for sg in (-1, 1):
        A.put(blob((0, -r), (sg * r * 0.8, -r * 1.5), (sg * r * 0.95, -r * 0.95)), "red", 0.6 if sg < 0 else 0.42, 1.2)
    A.put(ell(0, -r * 1.05, r * 0.24), "red", 0.8, 1.0)


def bells(P):
    A = P.at(0, 0)
    for x, l in BELLS:
        A.at(0, 0)
        A.put(cap(tr([(x, 209), (x, l - 12)]), 0.9), "red", 0.6, 0.9)
        A.put(ell(x + 6, l * A_ + 6, 12, 11), "ink", 0, mask=HALF)
        bell(P, x, l)


def lightbox(P):
    """The box the lights came in, on its nail: eight buttons, and a hole for the ball."""
    A = P.at(40, 378, 1, -2)
    A.put(box(-31, -39, 37, 47), "ink", 0, mask=HALF)
    A.put(box(-35, -42, 35, 42, 2), "red", lambda X, Y: 0.50 - 0.002 * Y + 0.10 * (S.noise(X, Y, 9, 6) - 0.5), 1.5, lit=0.2, fall=3, name="bx")
    A.put(box(-31, -38, 31, -20, 1), "cream", 0.9, name="lb")
    A.put(box(-31, -16, 31, 12, 1), "night", 0.1, 0.8, line="gold")
    A.put(box(-15, 17, 15, 39, 10), "ink", 0, 1.6, line="gold")
    A.put(box(-12, 21, 12, 39, 9), "black", 0)
    P.text(41, 378 - 31, "LIGHTS", "red", 1, E.F5, centre=True)
    P.text(41, 378 - 23, "8 FUNCTIONS", "ink", 0, E.F3, centre=True)
    for k in range(8):
        x, y = -23 + 15.4 * (k % 4), -8.5 + 12.4 * (k // 4)
        A.put(ell(x, y, 4.6), "gold", 0.4, 0.9, lit=0.5, fall=2)
        P.buttons.append((40 + x, 378 + y / A_, k % 4, k % NPH))
    A.at(0, 0)
    A.put(strand(tr([(70, 350), (84, 340), (92, 350), (100, 344)]), 1.0, 1.0), "fir", 0.5, 0.8)


def wool(P, x, l, r=11.0):
    """A shot to this settles her: blue wool, with two needles through it, and a tail of it hanging down."""
    A = P.at(x, l)
    A.put(ell(4, 5, r, r), "ink", 0, mask=HALF)
    A.put(strand(tr([(16, -17), (10, -13), (8, -8)]), 0.8, 0.8), "night", 0.8, 0.8)
    for sg in (-1, 1):
        A.put(cap([(-15 * sg, -13), (15 * sg, 9)], 0.9), "ging", 0.9, 1.0)
        A.put(ell(-15 * sg, -13, 2.0), "red", 0.8, 0.9)
    A.put(ell(0, 0, r), "night", lambda X, Y: 0.62 - 0.02 * X - 0.02 * Y, 1.4, lit=0.3, fall=7, name="wo", dith=0.3)
    for k in range(-3, 4):
        A.put(strand([(k * 3.6 - 6, -r), (k * 3.6 + 1.5, 0), (k * 3.6 - 3, r)], 0.5, 0.5), "night", 0.1 if k % 2 else 0.98, clip="wo")
    for k in range(3):
        A.put(strand([(-r, 2 + 3.4 * k), (-1, -2 + 3.6 * k), (r, 3 + 3.2 * k)], 0.55, 0.55), "night", 0.98 if k != 1 else 0.1, clip="wo")
    A.put(strand([(4, r - 1), (9, r + 6), (3, r + 11), (8, r + 17)], 0.8, 0.8), "night", 0.75, 0.8)


def portrait(P, x, l):
    """Figgy, aged ten weeks."""
    A = P.at(x, l)
    A.put(ell(3, 5, 17, 20), "ink", 0, mask=HALF)
    A.put(ell(0, 0, 17, 20), "gold", 0.42, 1.5, lit=0.55, fall=4)
    A.put(ell(0, 0, 12.6, 15.6), "gold", 0.10, 0.9)
    A.put(ell(0, 0, 11.6, 14.6), "teal", 0.30, name="pt")
    for k in range(12):
        a = TAU * k / 12
        A.put(ell(14.8 * cos(a), 17.8 * sin(a), 1.2), "gold", 0.9)
    A.put(blob((-9, 16), (-6, 6), (6, 6), (9, 16)), "fur", 0.5, 0.8, clip="pt")
    A.put(ell(0, 11, 3.4, 4.6), "cream", 0.9, clip="pt")
    for sg in (-1, 1):
        A.put(poly([(8.6 * sg, -3), (8.4 * sg, -12.6), (1.6 * sg, -7)]), "fur", 0.52, 0.9, clip="pt")
        A.put(poly([(7.2 * sg, -5), (7.4 * sg, -10), (3.6 * sg, -6.6)]), "face", 0.4, clip="pt")
    A.put(ell(0, 0, 9.4, 7.6), "fur", 0.58, 0.9, lit=0.2, fall=4, name="kh")
    A.put(cap([(0, -8), (0, -5)], 0.5) | cap([(-3, -7.4), (-2.6, -5)], 0.5) | cap([(3, -7.4), (2.6, -5)], 0.5), "fur", 0.06, clip="kh")
    A.put(ell(0, 4.6, 3.8, 2.6), "cream", 1.0, clip="kh")
    for sg in (-1, 1):
        A.put(ell(4.2 * sg, -0.4, 2.9, 3.1), "eye", 0.6, 0.6)
        A.put(ell(4.2 * sg, -0.4, 1.9, 2.5), "ink", 0)
        A.dot(4.2 * sg - 0.9, -1.6, "wall", 3)
    A.dot(-0.4, 3.0, "skin", 1)
    A.dot(0.5, 3.0, "skin", 1)


CARDS = [(232, 0), (250, 1), (268, 2), (286, 3), (304, 4)]


def cards(P):
    A = P.at(0, 0)
    A.put(strand(tr([(214, 126), (240, 134), (268, 136), (296, 133), (322, 124)]), 0.8, 0.8), "gold", 0.6, 0.8)
    for x, k in CARDS:
        A.at(x, 134 + (1.6 if k in (1, 2, 3) else -0.5), 1, (4, -3, 2, -4, 3)[k])
        A.put(box(-7, 2, 10, 30), "ink", 0, mask=HALF)
        bg = (("linen", 1.0), ("night", 0.4), ("teal", 0.45), ("wall", 1.0), ("red", 0.5))[k]
        A.put(box(-8, 0, 8, 27, 0.6), "wall", 1.0, 1.1)
        A.put(box(-6.6, 1.6, 6.6, 25.4), bg[0], bg[1], name="cd")
        if k == 0:                                                             # a robin
            A.put(ell(0.6, 14, 4.8, 5.4), "wood", 0.6, 0.7)
            A.put(ell(-1, 15.6, 3.6, 3.8), "red", 0.85)
            A.dot(-2, 11, "ink", 0)
            A.put(poly([(-4.0, 11.6), (-6.4, 12.6), (-4.0, 13.4)]), "gold", 0.6)
            A.put(cap([(-1.6, 19), (-1.6, 22.6)], 0.4) | cap([(1.6, 19), (1.6, 22.6)], 0.4), "ink", 0)
        elif k == 1:                                                           # a snowman
            A.put(ell(0, 19, 5, 4.6) | ell(0, 11.6, 3.4, 3.4), "wall", 1.0)
            A.put(box(-3, 5, 3, 8.4) | box(-4.6, 8, 4.6, 9.2), "ink", 0)
            for a, b, c, n in ((-1.6, 11, "ink", 0), (1.2, 11, "ink", 0), (0, 13, "ging", 3)):
                A.dot(a, b, c, n)
        elif k == 2:                                                           # a tree
            A.put(poly([(0, 4), (5.6, 13), (2.6, 13), (6, 20), (-6, 20), (-2.6, 13), (-5.6, 13)]), "fir", 0.8)
            A.put(ell(0, 4.4, 1.6), "gold", 0.8)
            for a, b, c, n in ((-2, 12, "red", 2), (2, 16, "gold", 3), (-2.6, 18, "red", 2)):
                A.dot(a, b, c, n)
        elif k == 3:                                                           # a candle and holly
            A.put(box(-1.8, 9, 1.8, 20), "red", 0.66)
            A.put(ell(0, 6.4, 1.6, 2.6), "gold", 0.7)
            A.put(blob((-6, 20), (0, 18.6), (6, 20), (0, 22.6)), "fir", 0.6)
        else:                                                                  # a star
            star(A, 0, 13.4, 5.8, "gold", 0.8, 0)
        A.put(box(-1.2, -3.4, 1.2, 3), "oak", 0.95, 0.8)


def star(A, x, y, r, rp="gold", v=0.7, out=1.2, rot=0.0, n=5, inner=0.46, name=None):
    pts = []
    for k in range(2 * n):
        a = math.radians(rot - 90 + 180.0 * k / n)
        q = r if k % 2 == 0 else r * inner
        pts.append((x + q * cos(a), y + q * sin(a)))
    A.put(poly(pts), rp, v, out, name=name)


def shelf(P):
    A = P.at(0, 0)
    for x in (226, 304):
        A.put(blob(*tr([(x - 5, 93), (x + 5, 93), (x + 3, 101), (x - 3, 111), (x - 7, 104)])), "oak", 0.6, 1.3, lit=0.3, fall=4)
    dim(P, (P.Y / A_ > 93) & (P.Y / A_ < 101) & (P.X > 214))
    plank(A, 211, 86 * A_, 324, 93 * A_, 0.74, 5)


def sampler(P, x, y, bez=6):
    """Display 1 is needlework: linen, in a carved frame, on a cord from the beam. The words are its stitches."""
    A = P.at(0, 0)
    u0, u1 = y * A_, (y + 48) * A_
    c = x + 64
    for sg in (-1, 1):
        A.put(cap([(c, 8 * A_), (c + sg * 46, u0 - bez)], 0.7), "gold", 0.45, 0.9)
    A.put(ell(c, 8 * A_, 2.6), "gold", 0.7, 1.1, lit=0.4, fall=2)
    A.put(box(x - bez + 4, u0 - bez + 5, x + 128 + bez + 4, u1 + bez + 7), "ink", 0, mask=HALF)
    A.put(box(x - bez, u0 - bez, x + 128 + bez, u1 + bez, 2), "oak", lambda X, Y: 0.72 + 0.4 * grain(X, Y, 51, True), 1.4, lit=0.35, fall=5, dith=0.3)
    A.put(box(x - 2, u0 - 2, x + 130, u1 + 2), "linen", 0.5, 1.0)
    for cx in (x - 3, x + 131):
        for cy in (u0 - 3, u1 + 3):                                            # turned roses at the corners
            A.put(ell(cx, cy, 5.0), "oak", 0.85, 1.1, lit=0.5, fall=3)
            A.put(ell(cx, cy, 1.8), "gold", 0.7, 0.7)
    for k in range(11):                                                        # and a leaf carved between
        xx = x + 11 + 10.6 * k
        for cy in (u0 - 4, u1 + 4):
            A.put(ell(xx, cy, 3.0, 1.3, 24 if k % 2 else -24), "oak", 0.28)


# ------------------------------------------------------------------------------------------ Santa and his chair --
CHAIR = (269, 318)


def armchair(A):
    """A wing chair in green tartan, from the front. The origin is the floor under it."""
    def tartan(X, Y):
        a, b = np.abs((X + 100) % 15 - 7.5), np.abs((Y + 200) % 15 - 7.5)
        return 0.40 + 0.13 * (a < 2.2) + 0.13 * (b < 2.2) - 0.20 * (a > 6) - 0.20 * (b > 6)
    A.put(ell(0, 0, 50, 5), "ink", 0)
    for x in (-32, 32):
        A.put(ell(x, 1, 4, 4.4), "oak", 0.6, 1.3, lit=0.4)
    A.put(blob((-34, -8), (-40, -60), (-42, -100), (-28, -122), (0, -126), (28, -122), (42, -100), (40, -60), (34, -8)), "fir", tartan, 1.5, lit=0.24, fall=9, name="bk")
    A.put(box(-60, -140, 60, 20), "gold", 0.5, clip="bk", mask=lambda X, Y: (np.abs((X + 100) % 15 - 3.7) < 0.55) | (np.abs((Y + 200) % 15 - 3.7) < 0.55))
    A.put(box(-60, -140, 60, 20), "red", 0.6, clip="bk", mask=lambda X, Y: (np.abs((X + 100) % 15 - 11.2) < 0.55) | (np.abs((Y + 200) % 15 - 11.2) < 0.55))


def chair_arms(A):
    for sg in (-1, 1):
        A.put(blob((sg * 24, -4), (sg * 24, -44), (sg * 28, -53), (sg * 40, -54), (sg * 45, -46), (sg * 43, -4)), "fir", 0.46, 1.5, lit=0.35, fall=7, name="ar", dith=0.4)
        A.put(box(-60, -60, 60, 0), "gold", 0.5, clip="ar", mask=lambda X, Y: (np.abs((X + 100) % 15 - 3.7) < 0.55) | (np.abs((Y + 200) % 15 - 3.7) < 0.55))
        A.put(ell(sg * 34.5, -47, 7.4, 7), "fir", 0.6, 1.2, lit=0.4, fall=4)
        A.put(ell(sg * 34.5, -47, 2), "gold", 0.6, 0.8)


def santa_head(A, x, y, z=1.0, rot=0.0, eyes="shut", mouth="o", hat=1, look_=(0, 0)):
    """Santa, from between his eyes. eyes: shut, wide, glad; mouth: o, laugh, snore. hat: which way it flops."""
    old = A.sub(x, y, rot, z)
    A.put(blob((-19, 4), (-23, 18), (-17, 34), (-6, 43), (0, 46), (6, 43), (17, 34), (23, 18), (19, 4)), "beard", lambda X, Y: 0.86 - 0.006 * Y - 0.008 * X + 0.34 * (S.noise(X * 1.2, Y * 0.6, 5, 3) - 0.5), 1.4, lit=0.3, fall=9, name="bd", dith=0.3)
    for a in (-14, -7, 0, 7, 14):
        A.put(strand([(a, 20), (a * 1.05 + 1.4, 29), (a * 0.7, 37)], 0.6, 0.4), "beard", 0.36, clip="bd")
    A.put(blob((-16, -10), (-18, 2), (-15, 13), (0, 17), (15, 13), (18, 2), (16, -10), (0, -14)), "face", lambda X, Y: 0.72 - 0.012 * X, 1.2, lit=0.2, fall=8, name="fc", dith=0.3)
    for sg in (-1, 1):
        A.put(ell(sg * 11, 7.4, 4.6, 3.8), "red", 0.98, clip="fc", mask=lambda X, Y: ((X * 2).astype(int) + (Y * 2).astype(int)) % 2 == 0)
    if eyes in ("wide", "peek"):
        if eyes == "peek":
            A.put(strand([(2.8, 0.6), (7, 3.6), (11.4, 0.6)], 0.9, 0.9), "ink", 0)
        for sg in (-1, 1) if eyes == "wide" else (-1,):
            A.put(ell(sg * 6.4, -1, 5.2, 6.0), "wall", 1.0, 1.0)
            A.put(ell(sg * 6.4 + look_[0], -0.6 + look_[1], 2.0, 2.4), "night", 0.0)
            A.dot(sg * 6.4 + look_[0] - 0.8, -1.6 + look_[1], "wall", 3)
    else:
        c = -3.4 if eyes == "glad" else 3.0
        for sg in (-1, 1):
            A.put(strand([(sg * 2.8, 0.6), (sg * 7, 0.6 + c), (sg * 11.4, 0.6)], 0.9, 0.9), "ink", 0)
    lift = {"wide": 4.4, "glad": 2.4, "peek": 2.4}.get(eyes, 0)
    for sg in (-1, 1):
        A.put(strand([(sg * 2.8, -5.4 - lift), (sg * 7.4, -7.6 - lift), (sg * 13, -4.6 - lift * 0.6)], 2.2, 1.4), "beard", 1.0, 1.0)
    if mouth == "laugh":
        A.put(blob((-7, 15), (0, 16.4), (7, 15), (4.6, 23), (0, 25), (-4.6, 23)), "red", 0.05, 1.1, name="mo")
        A.put(ell(0, 23, 3.8, 2.2), "red", 0.9, clip="mo")
    else:
        A.put(ell(0, 19, *((3.6, 4.4) if mouth == "o" else (2.6, 2.4))), "red", 0.0, 1.0)
    for sg in (-1, 1):                                                         # moustache
        A.put(blob((0, 9.6), (sg * 8, 8.4), (sg * 17, 13), (sg * 21, 11), (sg * 17, 18), (sg * 8, 17.4), (sg * 1, 14.4)), "beard", 0.95 if sg < 0 else 0.80, 1.1, lit=0.25, fall=4)
    A.put(ell(0, 7, 4.8, 4.2), "face", 0.55, 1.1, lit=0.5, fall=4)
    A.put(ell(-1.4, 5.6, 1.4, 1.1), "face", 1.0)
    by, f = -14, hat                                                           # the hat
    A.put(blob((-17 * f, by), (-15 * f, by - 15), (-2 * f, by - 26), (14 * f, by - 23), (25 * f, by - 10), (28 * f, by + 2), (21 * f, by + 1), (15 * f, by - 5), (17 * f, by)), "red", 0.62, 1.4, lit=0.34, fall=8, name="ht", dith=0.3)
    A.put(strand([(6 * f, by - 22), (12 * f, by - 14), (17 * f, by - 9)], 1.0, 0.6), "red", 0.1, clip="ht")
    A.put(ell(25 * f, by + 6, 6, 5.8), "beard", 0.95, 1.3, lit=0.4, fall=4)
    A.put(strand([(-18, by + 1.4), (0, by - 3.0), (18, by + 1.4)], 5.0, 5.0), "beard", 0.95, 1.3, lit=0.4, fall=4)
    A.o = old


def mitten(A, x, y, rot=0.0, z=1.0, rp="fir", v=0.62):
    old = A.sub(x, y, rot, z)
    A.put(ell(5.0, 3.0, 3.2, 5.0, 30), rp, v, 1.2, lit=0.3, fall=3)
    A.put(blob((-5.6, -2), (-6.2, 6), (-3, 12), (3, 12), (6, 6), (5.4, -2)), rp, v, 1.2, lit=0.35, fall=4)
    A.put(box(-7, -6.4, 7, -0.6, 2.6), "beard", 0.95, 1.2, lit=0.35, fall=3)
    A.o = old


def santa_sit(A, pose="asleep"):
    """In the chair: a great red belly, a mug on it, thick socks toward the fire."""
    armchair(A)
    for sg in (-1, 1):
        A.put(strand([(sg * 12, -30), (sg * 21, -18), (sg * 19, -6)], 10.5, 8.0), "red", 0.52 if sg < 0 else 0.42, 1.3, lit=0.35, fall=7)
        A.put(ell(sg * 20, 0, 9.6, 7.0), "beard", 0.72, 1.3, lit=0.4, fall=5, name="so")
        A.put(box(-40, -7, 40, 8), "red", 0.6, clip="so", mask=lambda X, Y: (Y % 5) < 1.7)
    A.put(blob((-27, -26), (-29, -48), (-19, -70), (0, -76), (19, -70), (29, -48), (27, -26), (0, -18)), "red", lambda X, Y: 0.58 - 0.004 * X - 0.003 * (Y + 48), 1.4, lit=0.36, fall=13, dith=0.4, name="by")
    A.put(strand([(0, -76), (1.6, -48), (0, -20)], 4.2, 4.2), "beard", 0.95, clip="by")
    A.put(strand([(-30, -32), (0, -25), (30, -32)], 3.4, 3.4), "ink", 0, clip="by")
    A.put(box(-5.4, -31.6, 5.4, -22.6, 1.4), "gold", 0.75, 0.9, lit=0.3, fall=2)
    A.put(box(-2.6, -29, 2.6, -25.2), "ink", 0)
    chair_arms(A)
    if pose in ("asleep", "peek"):
        A.put(strand([(-24, -64), (-30, -50), (-14, -42)], 8.0, 6.0), "red", 0.58, 1.3, lit=0.36, fall=6)
        A.put(strand([(24, -64), (33, -54), (40, -46)], 8.0, 6.4), "red", 0.46, 1.3, lit=0.36, fall=6)
        mitten(A, -8, -43, -84, 0.92)
        A.put(ell(28.6, -58, 4.4, 4.6) - ell(28.6, -58, 2.2, 2.4), "wall", 0.9, 1.0)          # the mug, on the arm of the chair
        A.put(box(30, -67, 44, -50, 2), "wall", lambda X, Y: 0.98 - 0.022 * (X - 30), 1.2, name="mg")
        A.put(ell(37, -67, 7, 2.2), "wood", 0.5, 1.0)
        star(A, 37, -58, 4.2, "red", 0.7, 0)
        mitten(A, 40, -47, 176, 1.0)
        santa_head(A, 1, -91, 0.98, 7, "shut" if pose == "asleep" else "peek", "snore", 1, (-1.8, 0.8))
    else:                                                                      # both arms up, and the cocoa too
        for sg in (-1, 1):
            A.put(strand([(sg * 22, -64), (sg * 38, -70), (sg * 40, -86)], 8.4, 6.6), "red", 0.58 if sg < 0 else 0.46, 1.3, lit=0.36, fall=6)
            mitten(A, sg * 40, -91, 180 + 14 * sg, 1.0)
        santa_head(A, 0, -92, 1.02, -4, *(("wide", "o") if pose == "up" else ("glad", "laugh")), -1, (-1.6, 0.4))


def santa_stand(A, k=0):
    """On his feet, from the waist up, applauding. The origin is his belt."""
    A.put(blob((-34, 8), (-37, -24), (-24, -54), (0, -62), (24, -54), (37, -24), (34, 8)), "red", lambda X, Y: 0.58 - 0.004 * X - 0.003 * (Y + 28), 1.4, lit=0.36, fall=14, dith=0.4, name="by")
    A.put(strand([(0, -60), (1.6, -26), (0, 10)], 4.6, 4.6), "beard", 0.95, clip="by")
    A.put(strand([(-38, 0), (0, 6), (38, 0)], 3.8, 3.8), "ink", 0, clip="by")
    A.put(box(-6.4, -1, 6.4, 10, 1.4), "gold", 0.75, 0.9, lit=0.3, fall=2)
    A.put(box(-3.2, 2, 3.2, 7), "ink", 0)
    santa_head(A, 0, -74, 1.12, -6, "glad", "laugh", 1)
    g = 3 + 11 * k
    for sg in (-1, 1):
        A.put(strand([(sg * 30, -46), (sg * 37, -26), (sg * (g + 15), -20)], 9.6, 7.4), "red", 0.60 if sg < 0 else 0.48, 1.4, lit=0.36, fall=7)
        mitten(A, sg * (g + 8), -24, 180 - sg * 34, 1.12)


# ------------------------------------------------------------------------------------------- the fireplace --
HEARTH = (256, 426, 312, 496)                                                 # its opening


def fireplace(P):
    X, L = P.X, P.Y / A_
    A = P.at(0, 0)
    m = (X > 236) & (L > 386) & (L < 514)                                      # the chimney breast: brick
    row = np.floor(L / 7)
    bx, by = (X + (row % 2) * 8) % 16, L % 7
    tone = 0.40 + 0.26 * (S.hash2(np.floor((X + (row % 2) * 8) / 16), row, 5) - 0.5) + 0.40 * np.exp(-(np.hypot(X - FX, (L - FY) * A_) / 62) ** 2) + 0.12 * (S.noise(X, P.Y, 3, 8) - 0.5)
    tone = tone + 0.12 * (by < 2) - 0.10 * (by > 5)
    P.pix(m, "red", np.clip(tone * 0.80, 0, 0.72), 0.5)
    P.pix(m & ((bx < 1) | (by < 1)), "ink", 0)
    P.pix((X > 234) & (X <= 236) & (L > 386) & (L < 514), "ink", 0)
    x0, y0, x1, y1 = HEARTH                                                    # an arch of lighter brick round the opening
    c = ((x0 + x1) / 2, (y0 + 20) * A_)
    ang = np.arctan2(P.Y - c[1], X - c[0])
    q = np.where(P.Y < c[1], np.hypot(X - c[0], P.Y - c[1]) - 28, np.abs(X - c[0]) - 28)
    q = np.where(L < y1, q, 99)
    inside, ring = q < 0, (q >= 0) & (q < 8)
    seg = np.where(P.Y < c[1], np.floor(ang * 5.1), np.floor(L / 7))
    P.pix(ring, "ging", np.clip(0.16 + 0.34 * S.hash2(seg, seg * 0, 3) + 0.05 * q, 0, 1), 0.4)
    edge = np.where(P.Y < c[1], np.abs((ang * 5.1) % 1) < 0.12, (L % 7) < 1)
    P.pix(ring & (edge | (q < 1) | (q > 7)), "ink", 0)
    P.pix(inside, "black", 0)
    P.pix(inside & (L > 436), "dark", 0.25 + 0.4 * S.noise(X, P.Y, 7, 2) * np.clip((L - 436) / 40, 0, 1), 0.7)
    P.names["hearth"] = inside
    A.put(poly(tr([(238, 496), (322, 496), (322, 514), (230, 514)])), "red", lambda X, Y: np.where(((X - 0.55 * (Y - 496 * A_)) % 17 < 1.2) | (np.abs(Y - 505 * A_) < 0.7), 0, 0.10 + 0.22 * S.noise(X, Y, 5, 3) + 0.26 * np.exp(-((X - FX) / 28) ** 2) * (Y < 505 * A_)), 1.4, dith=0.5)
    plank(A, 226, 378 * A_, 326, 386 * A_, 0.82, 7)                            # the mantel
    A.put(box(234, 386 * A_, 326, 390 * A_), "oak", 0.40, 1.2)
    for k in range(9):
        A.put(box(238 + 10 * k, 386 * A_ + 1, 243 + 10 * k, 390 * A_ + 0.6), "oak", 0.72)


def mantel(P):
    """What stands on it: a clock that says five to twelve, holly, a brass candlestick."""
    A = P.at(272, 378)
    dim(P, (P.X > 254) & (P.X < 297) & (P.Y / A_ > 340) & (P.Y / A_ < 377) & (np.hypot(P.X - 275, P.Y - 358 * A_) < 24))
    A.put(blob((-22, 0), (-20, -8), (-14, -12), (-13, -24), (0, -37), (13, -24), (14, -12), (20, -8), (22, 0)), "oak", lambda X, Y: 0.66 + 0.5 * grain(X, Y, 23) - 0.006 * X, 1.4, lit=0.4, fall=5, dith=0.3)
    A.put(ell(0, -20, 11.4), "gold", 0.6, 1.1, lit=0.5, fall=2)
    A.put(ell(0, -20, 9.2), "wall", 0.96, 0.7)
    for k in range(12):
        a = TAU * k / 12
        A.dot(7.4 * sin(a) - 0.3, -20 - 7.4 * cos(a), "ink", 0)
    A.put(cap([(0, -20), (-2.6, -26.6)], 0.6) | cap([(0, -20), (-1.0, -24.4)], 0.9), "ink", 0)
    A.put(ell(0, -20, 1.1), "red", 0.7)
    A.put(ell(0, -39, 2.0), "gold", 0.8, 1.0)
    for x, h in ((244, 25), (302, 19)):
        A.at(x, 378)
        A.put(ell(0, -1.6, 6.4, 2.4), "gold", 0.5, 1.1, lit=0.5, fall=2)
        A.put(box(-1.4, -9, 1.4, -2), "gold", 0.7, 0.9)
        A.put(box(-2.6, -9 - h, 2.6, -9, 1), "red", 0.72, 1.1, lit=0.3, fall=2)
        A.put(strand([(-2.4, -9 - h), (-2.6, -h - 2)], 1.0, 0.7), "red", 1.0)
        A.put(ell(0, -14 - h, 2.6, 4.6), "gold", 0.72, name="_f")
        A.put(ell(0, -12.6 - h, 1.4, 2.6), "gold", 1.0, name="_f")
        P.ix[(np.hypot(P.X - x, P.Y - (378 * A_ - 13 - h)) < 12) & (P.ix < 48) & ~P.names["_f"] & (S.bayer(P.ix.shape) < 0.22) & (P.Y < 378 * A_ - 9 - h)] = ramp("gold")[1]
    for x, a in ((256, -160), (262, -30), (250, -20), (290, -160), (296, -24), (312, -150), (317, -40)):        # holly
        A.at(x, 377, 1, a)
        A.put(blob((-1, 0), (3, -3.4), (5, -2.4), (8, -4), (10, -1.6), (14, 0), (10, 1.6), (8, 4), (5, 2.4), (3, 3.4)), "fir", 0.62, 1.0, lit=0.4, fall=3)
        A.put(cap([(0, 0), (12, 0)], 0.4), "fir", 0.95)
    for x, l in ((258, 376), (261, 377), (293, 376), (290, 377.4), (314, 376)):
        A.at(x, l).put(ell(0, 0, 2.1), "red", 0.75, 0.9, lit=0.4, fall=2)
    A.at(0, 0)


STOCK = [(247, "red", "F"), (270, "fir", "S"), (294, "red", "N")]


def stockings(P):
    A = P.at(0, 0)
    for x, rp, ch in STOCK:
        A.at(x, 390)
        A.put(blob((-6, 3), (6, 3), (6.4, 19), (14, 25), (13.4, 32), (2, 32.4), (-6.4, 26)), rp, 0.58, 1.4, lit=0.4, fall=6, name="sk", dith=0.3)
        A.put(ell(12, 29, 5.4, 6) | ell(-4.6, 28, 5, 5), "gold", 0.6, clip="sk")
        A.put(box(-8, -2, 8, 7, 2.4), "beard", 0.92, 1.2, lit=0.3, fall=3)
        P.text(x + 1, 398, ch, "wall", 3, E.F5, centre=True)
    A.at(0, 0)


def logs(P):
    """In front of the flames: two logs on iron dogs, and the ash."""
    A = P.at(FX, 490)
    A.put(ell(0, 5, 26, 5), "wall", 0.1, 0.8)
    for x0, x1, y0, y1, r in ((-23, 20, -1, -4, 5.4), (-17, 24, -9.6, -7, 4.8)):
        A.put(strand([(x0, y0), (0, (y0 + y1) / 2 + 0.6), (x1, y1)], r, r), "wood", lambda X, Y: 0.30 + 0.5 * grain(X, Y * 2, 61, True), 1.3, lit=0.3, fall=4, name="lo", dith=0.3)
        A.put(ell(x0, y0, 3.6, r), "ging", 0.6, 1.1, lit=0.2)
        A.put(ell(x0, y0, 1.8, r * 0.5), "ging", 0.25)
    for x in (-24, 24):
        A.put(strand([(x, 6), (x, -8), (x * 0.92, -13)], 1.5, 1.5), "iron", 0.5, 1.0)
        A.put(ell(x * 0.92, -14, 2.6), "gold", 0.7, 1.0, lit=0.4, fall=2)


# ------------------------------------------------------------------------------------------------ the foot --
BOARD = 68                                                                    # where the sideboards end: the drains are 19 wide


def floor(P):
    """Boards, going away from us; a rug with a border."""
    X, L = P.X, P.Y / A_
    d = np.maximum(L - 540, 1) / 100
    u = (X - 160) / d
    k = np.floor(u / 34)
    f = u / 34 - k
    v = 0.40 + 0.30 * (S.noise(u * 1.4, 60 / d + k * 31, 8, 6) - 0.5) + 0.16 * (S.hash2(k, k * 0, 3) - 0.5) + 0.18 * np.clip((X - 150) / 170, 0, 1) - 0.25 * np.clip((590 - L) / 20, 0, 1)
    P.pix(L >= 566, "oak", np.clip(np.where(f < 0.05, 0.05, v), 0, 1), 0.4)
    P.pix((L >= 556) & (L < 566), "oak", np.clip(0.42 + 0.3 * grain(X, P.Y, 71, True) + 0.3 * (L < 557.5), 0, 1), 0.2)
    P.pix((L >= 565) & (L < 567), "ink", 0)
    e = np.hypot((X - 160) / 158, (L - 614) / 40)
    P.pix(e < 1.012, "ink", 0)
    r0 = ramp("rug")
    wv = (X.astype(int) + L.astype(int)) % 2 == 0
    a = np.arctan2((L - 614) * 4, X - 160)
    z = np.where(e < 0.70, np.where(wv, 1, 0), np.where(e < 0.735, 4, np.where(e < 0.90, np.where((a * 16) % 1 + np.abs(e - 0.82) * 9 < 0.75, 2, 3), np.where(e < 0.94, 4, np.where(wv, 1, 2)))))
    z = np.where((e < 0.70) & (e > 0.50) & (np.abs(((a * 11) % 1) - 0.5) + np.abs(e - 0.60) * 6 < 0.34), 4, z)
    P.ix[e < 1] = r0[z][e < 1]


TRACK = (160, 604, 126, 20)                                                   # the oval: middle, half as wide, half as deep (lines)


def rail(th, off=0.0):
    """A place on the track: th 0 is its right-hand end, 90 degrees nearest us. off: true units outward."""
    cx, cy, a, b = TRACK
    return cx + (a + off) * cos(th), cy + (b + off * 0.45) * sin(th)


def track(P):
    A = P.at(0, 0)
    n = 96
    for k in range(n):
        th = TAU * k / n
        p, q = rail(th, -5.0), rail(th, 5.4)
        A.put(taper(tr([p])[0], tr([q])[0], 1.0, 1.2), "wood", 0.55, 0.7)
    for off, v in ((-2.6, 0.45), (2.8, 0.9)):
        pts = tr([rail(TAU * k / 120, off) for k in range(121)])
        A.put(cap([(x + 0.4, y + 1.0) for x, y in pts], 0.8), "ink", 0)
        A.put(cap(pts, 0.65), "wall", v, name="rl")
        P.shine |= P.names["rl"]


def station(P, x):
    """A halt under a drain: a platform, and a lamp on a post."""
    A = P.at(x, 583)
    A.put(box(-23, 0, 23, 7), "wood", lambda X, Y: np.where(Y < 1.8, 1.0, np.where(X % 6 < 1, 0.1, 0.5 + 0.3 * S.noise(X, Y, 3, 4))), 1.2, dith=0.3)
    sg = 1 if x < 160 else -1
    A.put(cap([(sg * 19, 0), (sg * 19, -10)], 1.1), "fir", 0.6, 1.0)
    A.put(blob((sg * 19 - 3.6, -9), (sg * 19 + 3.6, -9), (sg * 19 + 2.6, -16), (sg * 19 - 2.6, -16), n=2), "gold", 0.9, 1.1)
    A.put(poly([(sg * 19 - 5, -16), (sg * 19 + 5, -16), (sg * 19, -20)]), "fir", 0.5, 1.0)
    P.lamps_.append((x + sg * 19, 583 - 12.5 / A_))


def sideboard(P, side):
    """Dark, carved, waxed: its sloping lid brings the ball in from the wall to the bough's reach. side -1: left."""
    A = P.at(0 if side < 0 else 320, 0, 1, 0, side > 0)
    r = side > 0
    A.put(poly(tr([(0, 524), (BOARD - 3, 556), (BOARD - 3, 603), (0, 603)])), "oak", lambda X, Y: 0.44 + 0.42 * grain(X, Y, 80 + side) + 0.10 * r, 1.4, dith=0.3, name="sb")
    A.put(box(7, 559 * A_, BOARD - 9, 598 * A_, 1), "oak", lambda X, Y: 0.36 + 0.4 * grain(X, Y, 90 + side) + 0.10 * r, 1.2, lit=-0.4, fall=3, dith=0.3)
    A.put(box(12, 564 * A_, BOARD - 14, 593 * A_, 1), "oak", lambda X, Y: 0.54 + 0.4 * grain(X, Y, 95 + side) + 0.12 * r, 0.9, lit=0.4, fall=4, dith=0.3)
    cx, cy = (BOARD - 3) / 2, 578.5 * A_
    for k in range(8):                                                         # a star, cut in the door
        a = TAU * k / 8
        A.put(blob((cx, cy), (cx + 8 * cos(a - 0.22), cy + 8 * sin(a - 0.22)), (cx + 14 * cos(a), cy + 14 * sin(a)), (cx + 8 * cos(a + 0.22), cy + 8 * sin(a + 0.22)), n=3), "oak", 0.86 if k in (4, 5, 6, 7) else 0.24, 0.6)
    A.put(ell(cx, cy, 3), "gold", 0.6, 0.9, lit=0.5, fall=2)
    A.put(strand(tr([(-4, 520), (6, 523), (BOARD - 6, 553)]), 4.4, 4.4), "oak", lambda X, Y: 0.74 + 0.5 * grain(X, Y - 0.55 * X, 85, True), 1.6, lit=0.30, fall=4, dith=0.3, name="ld")
    P.wax |= P.names["ld"]
    A.put(strand(tr([(-4, 518), (6, 521), (BOARD - 7, 551)]), 0.8, 0.8), "ging", 1.0, clip="ld")
    A.put(ell(BOARD - 4.4, 554 * A_, 5.4), "gold", 0.55, 1.4, lit=0.55, fall=4)
    for x in (8, BOARD - 10):
        A.put(ell(x, 605 * A_, 5, 4), "oak", 0.6, 1.3, lit=0.4)


def parcel(A, x, l, w, h, rp, v, rib, rv=0.7, seed=0, bow=True, pat=None):
    """A wrapped box standing on line l: a front, a lid seen a little from above, a ribbon and a bow."""
    A.at(x, l)
    d = min(8, w * 0.22)
    A.put(box(-w / 2 + 3, -h + 4, w / 2 + 4, 2), "ink", 0, mask=HALF)
    A.put(box(-w / 2, -h, w / 2, 0), rp, lambda X, Y: v - 0.004 * X + 0.05 * (S.noise(X, Y, 6, seed) - 0.5), 1.3, lit=0.12, fall=2, name="pf", dith=0.3)
    if pat == "stripe":
        A.put(box(-w / 2, -h, w / 2, 0), rp, min(1, v + 0.36), clip="pf", mask=lambda X, Y: ((X + Y) % 9) < 3)
    elif pat == "dot":
        A.put(box(-w / 2, -h, w / 2, 0), "wall", 0.95, clip="pf", mask=lambda X, Y: np.hypot((X + 4 * (np.floor(Y / 6) % 2)) % 8 - 4, Y % 6 - 3) < 1.25)
    elif pat == "star":
        A.put(box(-w / 2, -h, w / 2, 0), "gold", 0.75, clip="pf", mask=lambda X, Y: (np.abs((X + 5 * (np.floor(Y / 8) % 2)) % 10 - 5) + np.abs(Y % 8 - 4)) < 1.6)
    A.put(poly([(-w / 2, -h), (-w / 2 + d, -h - d * 0.8), (w / 2 - d * 0.2, -h - d * 0.8), (w / 2, -h)]), rp, min(1, v + 0.22), 1.3)
    A.put(box(-2.6, -h - d * 0.8, 2.6, 0), rib, rv, 0.7)
    if bow:
        for sg in (-1, 1):
            A.put(blob((0, -h - d * 0.5), (sg * 7, -h - d * 0.5 - 7), (sg * 11, -h - d * 0.5 - 2), (sg * 5, -h - d * 0.5 + 1.4)), rib, rv + (0.12 if sg < 0 else -0.10), 1.1, lit=0.3, fall=3)
        A.put(ell(0, -h - d * 0.5 - 0.6, 2.7), rib, min(1, rv + 0.2), 1.0)


D2 = 440


def label(P):
    """The largest parcel is tied to the trunk, in among the boughs, and display 2 is its gift tag: card, an eyelet, string."""
    A = P.at(0, 0)
    x0, x1, y0, y1 = 87, 233, D2 - 14, D2 + 55
    u = lambda l: l * A_                                                       # noqa: E731
    A.put(box(x0 + 4, u(y0) + 5, x1 + 5, u(y1) + 7, 3), "ink", 0)
    lid = poly([(x0, u(y0)), (x0 + 12, u(y0 - 9)), (x1 - 8, u(y0 - 9)), (x1, u(y0))])
    A.put(lid, "red", 0.80, 1.5, name="ld", dith=0.4)
    A.put(box(x0, u(y0), x1, u(y1), 1), "red", lambda X, Y: 0.44 - 0.0010 * (Y - u(y0)) + 0.0014 * (X - 160), 1.5, lit=0.2, fall=4, name="pf", dith=0.5)
    A.put(box(x0, u(y0 - 9), x1, u(y1)), "gold", 0.55, clip="pf+ld", mask=lambda X, Y: (np.abs((X + 7 * (np.floor(Y / 10) % 2)) % 14 - 7) + np.abs(Y % 10 - 5)) < 1.7)
    for a, b in ((99, 108), (212, 221)):                                      # two ribbons round it
        A.put(box(a, u(y0), b, u(y1)), "gold", 0.55, 0.9, lit=0.25, fall=2)
        A.put(poly([(a, u(y0)), (a + 3 + (5 if a < 160 else -4), u(y0 - 9)), (b + (6 if a < 160 else -3), u(y0 - 9)), (b, u(y0))]), "gold", 0.8, 0.9)
    # the tag, askew only at its corners: the engine's dots are square to the glass
    A.put(poly([(92, u(D2 - 1)), (97, u(D2 - 5)), (223, u(D2 - 5)), (228, u(D2 - 1)), (228, u(D2 + 50)), (224, u(D2 + 53)), (96, u(D2 + 53)), (92, u(D2 + 50))]), "cream", 0.80, 1.4, lit=0.2, fall=3)
    A.put(strand([(160, u(D2 - 9)), (150, u(D2 - 15)), (156, u(D2 - 21)), (160, u(D2 - 24))], 1.0, 0.9) | strand([(160, u(D2 - 9)), (170, u(D2 - 14)), (164, u(D2 - 20)), (160, u(D2 - 24))], 1.0, 0.9), "gold", 0.75, 0.9)
    for sg in (-1, 1):                                                         # the bow
        c = 160
        A.put(blob((c, u(y0 - 5)), (c + sg * 15, u(y0 - 15)), (c + sg * 25, u(y0 - 9)), (c + sg * 14, u(y0 - 2))), "gold", 0.70 if sg < 0 else 0.52, 1.4, lit=0.4, fall=6)
        A.put(blob((c + sg * 6, u(y0 - 5.6)), (c + sg * 14, u(y0 - 10)), (c + sg * 18, u(y0 - 8)), (c + sg * 12, u(y0 - 4.6))), "gold", 0.18)
    A.put(ell(160, u(y0 - 4.6), 6, 5), "gold", 0.75, 1.3, lit=0.45, fall=4)


def ribbon(P, x, l, idx):
    """A loop of ribbon on the tree. (x, l) is the middle of the ball it will hold; idx: the lamp of its glow."""
    RUNR["_l"] = np.array([idx], np.int16)
    A = P.at(x, l)
    A.put(ell(0, 1, 12.6, 12.6) - ell(0, 1, 9.6, 9.6), "_l", 0.0)
    A.put(ell(0, 0, 8.6, 9.0) - ell(0, 0, 5.8, 6.2), "red", lambda X, Y: 0.70 - 0.02 * X - 0.02 * Y, 1.1)
    for sg in (-1, 1):
        A.put(blob((0, -10), (sg * 8, -15.6), (sg * 11.4, -10), (sg * 5, -7.4)), "red", 0.78 if sg < 0 else 0.55, 1.2, lit=0.3, fall=3)
        A.put(poly([(0, -9.6), (sg * 7.4, -2.4), (sg * 3.2, -1.4)]), "red", 0.45, 0.9)
    A.put(ell(0, -10, 3.0, 2.8), "gold", 0.8, 1.0, lit=0.4, fall=2)


def swags():
    """The strings of lights: [(x, line, hue, phase, angle)], and the wires, as point lists."""
    out, wires, n = [], [], 0
    for y, w0, sag, lean in ((86, 0.80, 9, 5), (122, 0.86, 12, -6), (190, 0.90, 13, 6), (229, 0.92, 14, -7), (292, 0.92, 14, 6), (330, 0.94, 15, -6), (389, 0.98, 10, 5), (505, 0.92, 9, -4)):
        w = tree_half(y + 6) * w0
        pts = [(160 + w * u, y + sag * (1 - u * u) + lean * u) for u in np.linspace(-1, 1, 41)]
        wires.append(pts)
        ln = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], (b[1] - a[1]) * A_) for a, b in zip(pts, pts[1:])])])
        m = int(ln[-1] / 12.5)
        for k in range(m + 1):
            s_ = ln[-1] * k / m
            out.append((float(np.interp(s_, ln, [p[0] for p in pts])), float(np.interp(s_, ln, [p[1] for p in pts])) + 3.0, n % 4, (n // 2) % NPH, 90 + 16 * ((n % 3) - 1)))
            n += 1
    return out, wires


def tinsel(P, pts, r=2.6, seed=0):
    """A rope of tinsel: short bright hairs both sides of a line."""
    Q = np.array(tr(curve(pts, 6, False)))
    rng = np.random.default_rng(seed)
    g = ramp("gold")
    for a, b in zip(Q, Q[1:]):
        n = max(1, int(np.hypot(*(b - a)) * 2.4))
        for k in range(n):
            x, y = a + (b - a) * k / n
            th = rng.uniform(0, TAU)
            q = r * rng.uniform(0.5, 1.25)
            for s_ in np.arange(0, q, 0.7):
                i, j = int(x + s_ * cos(th)), int((y + s_ * sin(th)) / A_)
                if 0 <= i < P.w and 0 <= j < P.h:
                    P.ix[j, i] = g[int(rng.choice([0, 1, 2, 3, 3]))]
                    P.tins[j, i] = True


# ================================================================================================= the boughs ==
def bough(A, x, l, ang, L, way):
    """A FLIPPER: a fir bough from its hinge, out along ang (degrees, 90 is down): bright needles standing off a brown stem, a fan of
    them at the end, a red bow. The ball meets a plain capsule of radius 6; the needles stand a little past it."""
    a = math.radians(ang)
    fir = ramp("fir")
    ox, oy = x, l * A_
    ux, uy = cos(a), sin(a)
    pts = {}

    def dab(px, py, t):
        q = (int(math.floor(px)), int(math.floor(py / A_)))
        pts[q] = max(t, pts.get(q, -9))
    for s_ in np.arange(3, L + 1, 0.45):                                       # the dark of it, close to the stem
        w = 6.2 * min(1.0, 0.5 + s_ / 20)
        for q in np.arange(-w, w + 0.1, 0.5):
            dab(ox + ux * s_ - uy * q, oy + uy * s_ + ux * q, 1.6 + 0.8 * (((-uy * 0 + ux) * q) < 0))
    needles_ = [(k * 2.15 + 3.0, sg * (0.88 + 0.10 * ((k * 3) % 5 - 2) / 2), 11.6 * min(1.0, 0.45 + k * 0.10) * (0.88 + 0.12 * ((k * 7 + sg) % 4) / 3)) for k in range(int((L - 5) / 2.15) + 1) for sg in (-1, 1)]
    needles_ += [(L - 4, b, 10.4 - 1.4 * abs(b)) for b in (-0.95, -0.62, -0.30, 0.0, 0.30, 0.62, 0.95)]
    for n, (s_, b, nl) in enumerate(needles_):
        c, d = cos(a + b), sin(a + b)
        up = d < uy + 0.02 if abs(ux) > 0.2 else b < 0
        for q in np.arange(1.0, nl, 0.5):
            t = (4.1 if up else 2.9) + 1.1 * (q / nl) + 0.9 * (q > nl - 2.6) + 0.5 * ((n // 2) % 2) * (1 if up else 0.6)
            if up and q > nl - 2.2 and n % 4 < 3:                              # cotton-wool snow, on the boughs that move and no others
                t = 9
            dab(ox + ux * s_ + c * q, oy + uy * s_ + d * q, t)
    for (i, j) in pts:                                                         # a dark line round it
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) not in pts:
                ii, jj = i + di - A.x0, j + dj - A.y0
                if 0 <= ii < A.w and 0 <= jj < A.h:
                    A.ix[jj, ii] = ramp("ink")[0]
    for (i, j), t in pts.items():
        ii, jj = i - A.x0, j - A.y0
        if 0 <= ii < A.w and 0 <= jj < A.h:
            A.ix[jj, ii] = ramp("wall")[3 if (i + j) % 3 else 2] if t > 8 else fir[int(max(1, min(6, round(t))))]
    A.at(x, l, 1, ang)
    A.put(strand([(0, 0), (L * 0.5, 0), (L * 0.92, 0)], 2.4, 0.7), "wood", 0.55, 0.0)
    A.put(strand([(4, -0.9), (L * 0.6, -0.5)], 0.6, 0.4), "wood", 0.95)
    A.put(ell(0, 0, 5.4), "wood", lambda X, Y: 0.56 + 0.10 * np.cos(np.hypot(X, Y) * 2.6), 1.3, lit=0.35, fall=3)
    A.at(x + ux * 15 , l + uy * 15 / A_, 0.82, (ang - 180 if way < 0 else ang) + 4 * way)    # the bow, right way up
    for sg in (-1, 1):
        A.put(poly([(0, 0), (sg * 6.6, 7.6), (sg * 2.4, 8.4)]), "red", 0.42, 0.9)
        A.put(blob((0, 0), (sg * 7, -5.0), (sg * 9.6, 0), (sg * 6, 3.4)), "red", 0.80 if sg < 0 else 0.60, 1.2, lit=0.3, fall=3)
    A.put(ell(0, 0, 2.6), "gold", 0.8, 1.0, lit=0.4, fall=2)


class Tree(XK.Yule):
    @staticmethod
    def light_frames(hues, nphase=4, func="IN WAVES", frames=24, off=0.20):
        """The kit's eight functions, in deeper glass: less white in the bulb, more of its colour on the needles round it."""
        fn, ms = XK.functions(len(hues), nphase, frames)[func]
        n = 1 if func == "STEADY ON" else frames * (4 if func == "COMBINATION" else 1)
        out = []
        for f in range(n):
            row = []
            for h, c in enumerate(hues):
                for q in range(nphase):
                    b = max(0.0, min(1.0, fn(f / n, h, q)))
                    b = 0.24 + 0.76 * b
                    row += [K.lerp([v * 0.26 for v in c], K.lerp(c, (255, 255, 255), 0.18), b), K.lerp([v * 0.10 for v in c], [v * 0.74 for v in c], b ** 1.2)]
            out.append(row)
        return out, ms

    def colours(self, ix, zone=None):
        tab = np.zeros((256, 3), np.float32)
        tab[:len(E.TABLE)] = E.TABLE
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix] / 255.0

    def flipper_frames(self, q, n=5):
        out = []
        for k in range(n):
            l = q["piv"][1]
            A = Art(0, max(0, l - 60), 320, min(640, l + 60))
            bough(A, q["piv"][0], l, q["rest"] + (q["up"] - q["rest"]) * k / (n - 1), q["len"], 1 if q["key"].startswith("right") else -1)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out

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


# ============================================================================================== the light, by moods ==
def mood(scene, c):
    r, g, b = c[:3]
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    k = lum / 255
    if scene == "tree":                                                        # the lamps are out: snow light on edges, colour still in the shadows
        q = K.grad([(2, 3, 14), (10, 16, 52), (26, 46, 116), (74, 108, 190), (196, 216, 255)], k ** 1.05)
        z = 0.56 + 0.36 * k
        v = K.lerp((r * z * 0.90, g * z, b * z * 1.15), q, 0.40)
    elif scene == "did":                                                       # a lamp has gone over: long shadows, blue, and hard light from the hearth
        q = K.grad([(8, 6, 26), (44, 26, 66), (122, 70, 88), (226, 164, 130), (255, 236, 206)], k)
        v = K.lerp((r * 0.98, g * 0.88, b * 0.90), q, 0.36)
    elif scene == "on":                                                        # turned down a little, for the lights
        v = (r * 0.88, g * 0.90, b * 0.97 + 2)
    elif scene == "steady":                                                    # everything there is, on
        v = (r * 1.10 + 10, g * 1.06 + 5, b * 0.98 + 2)
    else:
        v = (r, g, b)
    return tuple(min(255.0, max(0.0, q)) for q in v)


PAPER = [(238, 220, 178), (120, 16, 34)]                                      # the tag and the sampler: linen, and red thread


def paper_frames(scene, n=16):
    out = []
    for f in range(n):
        w = fire_wob(f, n)
        q = dict(tree=0.66, did=0.88, steady=1.03).get(scene, 0.90) + 0.07 * w
        out.append([mood("lamp" if scene != "tree" else "x", tuple(v * q for v in K.lerp(PAPER[0], PAPER[1], (k / 15.0) ** 0.9))) for k in range(16)])
    if scene == "tree":
        out = [[(r * 0.92, g * 0.92, b * 1.16) for r, g, b in q] for q in out]
    return out


# ================================================================================================= displays ==
def stitch(d):
    """The weave of the linen, where nothing is sewn."""
    Y, X = np.mgrid[0:24, 0:64]
    d[(d == 0) & ((X + Y) % 2 == 0)] = 1
    d[(d == 0) & (X % 4 == 1) & (Y % 4 == 2)] = 2
    return d


GL = {"cat": ["1.....1", "11...11", "1111111", "1.111.1", "1111111", ".11111.", "..111.."], "heart": ["11.11", "11111", "11111", ".111.", "..1.."], "tree": ["...1...", "..111..", ".11111.", "..111..", ".11111.", "1111111", "...1..."],
      "ball": ["..1..", ".111.", "11111", "11111", ".111."]}


def glyph(d, x, y, name, v=15):
    for j, r in enumerate(GL[name]):
        for k, c in enumerate(r):
            if c == "1":
                d[y + j, x + k] = v
    return d


def displays():
    top, low = [], []

    def border(d):
        for k in range(0, 64, 4):
            for j in (0, 23):
                d[j, k:k + 2] = 9
        for k in range(1, 23, 4):
            for i in (0, 63):
                d[k:k + 2, i] = 9
        return d

    def two(a, b, extra=None):
        d = border(K.dots())
        K.dot_text(d, 32, 3, a, 15, E.F5, True)
        K.dot_text(d, 32, 13, b, 15, E.F5, True)
        if extra:
            extra(d)
        return stitch(d)
    top.append(two("BLESS", "THIS TREE", lambda d: (glyph(d, 5, 3, "tree", 10), glyph(d, 52, 3, "tree", 10))))
    top.append(two("SHE HAS", "BEEN TOLD"))
    top.append(two("IN WAVES", "BALL 1"))
    top.append(two("STEADY ON", "X 5", lambda d: (glyph(d, 8, 14, "heart", 11), glyph(d, 51, 14, "heart", 11))))

    def tag(big, small, extra=None, font=E.F5):
        d = K.dots()
        K.dot_text(d, 32, 2, big, 15, font, True)
        d[11, 3:61:2] = 6
        K.dot_text(d, 32, 14, small, 12, E.F5, True)
        if extra:
            extra(d)
        return d
    low.append(tag("1,250,000", "HUNG 3"))
    low.append(tag("HUNG 8", "FIGGY", lambda d: glyph(d, 3, 14, "cat", 12)))
    low.append(tag("NO", "NO FIGGY NO"))
    low.append(tag("TIER THREE", "HANG IT UP"))
    low.append(tag("THE CAT", "DID IT", lambda d: (glyph(d, 3, 14, "cat", 15), glyph(d, 54, 14, "cat", 15))))
    low.append(tag("MIND THE", "TRAIN"))
    return top, low


# =========================================================================================== putting it together ==
def flames(t):
    """The fire: two tongues of it behind the logs, leaning as it breathes, and sparks."""
    x0, y0, x1, y1 = HEARTH
    N = 16
    rng = np.random.default_rng(4)
    ts = [(FX + dx, h, p, r, w) for dx, h, p, r, w in ((-15, 30, .1, 1, 7), (-6, 47, .45, 1, 9), (5, 55, .8, 1, 9.5), (13, 40, .25, 2, 8), (20, 25, .6, 1, 6), (0, 32, .0, 2, 10), (-20, 17, .7, 2, 5.5))]
    sp = [(rng.uniform(-15, 15), rng.uniform(0, 1), rng.uniform(-5, 5)) for _ in range(6)]
    cols = np.array([(50, 8, 8), (150, 24, 10), (232, 78, 12), (255, 150, 28), (255, 222, 96), (255, 255, 224)], np.float32) / 255
    base_ = 488 * A_

    def fn(X, Y, k):
        f = k / N
        up = base_ - Y
        v = np.full(X.shape, -1.0, np.float32)
        lean = 3.0 * sin(TAU * f)
        for x, h, p, r, w in ts:
            hh = h * (0.84 + 0.16 * sin(TAU * (f * r + p)))
            q = np.clip(up / hh, 0, 1.5)
            sway = lean * q ** 1.5 + 3.4 * q ** 1.3 * np.sin(TAU * (f * r + p) - q * 4.4)
            half_ = w * np.sqrt(np.clip(1 - q, 0, 1)) * (0.62 + 0.55 * np.sin(np.clip(q, 0, 1) * math.pi))
            v = np.maximum(v, np.where(q < 1, 1 - np.abs(X - x - sway) / np.maximum(half_, 0.05), -1))
        z = np.clip(v * 1.35 * (1.10 - np.clip(up / 56, 0, 1) * 0.66), 0, 1) * 5
        i = np.clip(z.astype(int), 0, 4)
        rgb = cols[i] + (cols[i + 1] - cols[i]) * (z - i)[..., None]
        a = E.aa(-v * 7) * (up > -4)
        for sx, p, d in sp:
            u = (f + p) % 1
            q = np.hypot(X - FX - sx - d * u * 2, up - 20 - 44 * u) - 0.8
            m = E.aa(q)
            rgb = np.where(m[..., None] > 0.4, cols[4] * (1 - 0.6 * u), rgb)
            a = np.maximum(a, m)
        g = 0.5 + 0.5 * sin(TAU * f + 1)                                       # the back of the grate glows
        gl = np.clip(1 - np.hypot((X - FX) / 30, (up - 12) / 44), 0, 1) * (0.55 + 0.30 * g)
        rgb = np.where((a > 0.02)[..., None], rgb, np.array((0.62, 0.15, 0.04), np.float32))
        return rgb, np.maximum(a, gl)
    free = np.zeros((640, 320), bool)
    free[t.P.names["hearth"] & ~t.logs] = True
    t.animate("fire", E.mwin(x0 - 1, 428, x1 + 1, 496), fn, N, 19, 75, free=free)


def loopframes(pat, n=12, ms=120, on=(255, 226, 120)):
    return [[K.lerp((40, 22, 24), on, v) for v in row] for row in pat], ms


def painting(t):
    P = Art(0, 0, 320, 640)
    t.P = P
    P.buttons, P.lamps_ = [], []
    P.shine, P.wax = np.zeros(P.ix.shape, bool), np.zeros(P.ix.shape, bool)
    P.tins, P.bell = np.zeros(P.ix.shape, bool), np.zeros(P.ix.shape, bool)
    panels(P)
    beam(P, 0, 13)
    window(P)
    cards(P)
    shelf(P)
    bells(P)
    lightbox(P)
    wool(P, 24, 436)
    portrait(P, 28, 486)
    fireplace(P)
    stockings(P)
    mantel(P)
    Q = Art(0, 0, 320, 640)
    Q.names = P.names
    logs(Q)
    t.logs = Q.ix > 0
    P.ix[t.logs] = Q.ix[t.logs]
    floor(P)
    track(P)
    rails = P.ix.copy()
    for x in (77, 243):
        station(P, x)
    L = P.Y / A_
    wall_ = P.ix.copy()
    P.touch[:] = False
    bellx = P.ix.copy()
    tree(P)
    t.treem = P.ix != wall_
    m = np.zeros(P.ix.shape, bool)                                            # its shadow on the wall and what hangs there
    m[7:, 6:] = t.treem[:-7, :-6]
    m2 = m & ~t.treem & (L < 556) & ~P.names["hearth"] & ~P.names["sky"]
    dim(P, m2)
    label(P)
    for x, l, a, ln, tone in ((78, 432, 40, 26, 3.0), (242, 432, 140, 26, 3.6), (84, 494, 10, 30, 3.2), (236, 494, 170, 30, 3.6), (100, 500, 30, 24, 3.0), (222, 500, 150, 24, 3.4), (120, 502, 60, 20, 2.8), (200, 502, 120, 20, 3.0)):
        spray(P, x, l, a, ln, tone, int(x))                                    # boughs in front of its corners: it is IN the tree
    bulbs, wires = swags()
    for w in wires:
        P.at(0, 0).put(cap(tr(w), 0.6), "ink", 0)
    for pts, sd in (([(118, 136), (138, 146), (160, 149), (184, 145), (203, 134)], 1), ([(100, 200), (126, 214), (160, 219), (196, 213), (219, 199)], 2), ([(84, 336), (118, 352), (160, 358), (204, 352), (238, 335)], 3), ([(98, 389), (126, 400), (160, 404), (196, 400), (226, 388)], 4)):
        tinsel(P, pts, 2.8, sd)
    snap = P.ix.copy()
    for k, (q, ln, sl_) in enumerate(PIV.values()):
        x, l = q
        for sg in (-1, 1):
            hinge(P, 160 + sg * (160 - x), l)
        gable(P, 160, l - 21, k=k)
    for s_ in (-1, 1):
        sideboard(P, s_)
    A = P.at(0, 0)
    before = P.ix.copy()
    parcel(A, 20, 638, 34, 22, "teal", 0.42, "red", 0.66, 1, pat="dot")
    parcel(A, 304, 638, 30, 26, "viol", 0.40, "gold", 0.6, 2, pat="star")
    parcel(A, 274, 640, 26, 15, "red", 0.50, "gold", 0.65, 3, pat="stripe")
    A.at(0, 0)
    P.names["gifts"] = P.ix != before
    for x in (0, 315):                                                        # the sides of the table: a waxed post, a bright edge
        P.pix((P.X >= x) & (P.X < x + 5), "oak", np.clip(0.42 + 0.4 * grain(P.X, P.Y, 99 + x), 0, 1), 0.3)
        P.pix((P.X >= (4 if x == 0 else 315)) & (P.X < (5 if x == 0 else 316)), "gold", 0.45)
        P.pix((P.X >= (5 if x == 0 else 314)) & (P.X < (6 if x == 0 else 315)), "ink", 0)
    sampler(P, 8, 24)
    P.shine &= P.ix == rails
    P.tins &= P.ix == snap
    P.bell &= P.ix == bellx
    return P, bulbs


def build(out):
    t = base()
    P, bulbs = painting(t)
    i0 = t.run("loops", 12, loopframes([[1.0 if (k * 5 + f) % 12 < 2 else 0.35 for k in range(12)] for f in range(12)])[0], 160, "lamp")
    for k, (x, l) in enumerate(LOOPS):
        ribbon(P, x, l, i0 + k)
    X, L = P.X, P.Y / A_
    # onto the table
    t.lab[:] = np.where(P.ix >= 96, P.ix, 0)
    art = np.where(P.ix >= 96, 1, P.ix)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))
    a, b = displays()
    t.display(8, 24, a, 1600)
    t.display(96, D2, b, 1600)
    t.runs["paper"] = dict(name="paper", start=80, n=16, ms=110, frames=paper_frames("lamp"), kind="cycle", zone=None)
    flames(t)
    t.compile()
    full = (slice(0, 640), slice(0, 320))
    # firelight: on the panelling and the tree round the hearth, on the beam and the shelf, on the rug
    d = np.hypot(X - FX, (L - FY) * A_)
    near = np.clip(1.25 - d / 128, 0, 1)
    ok = t.lab == 0
    t.firelit("glow", full, ok & ((d < 128) | (X > 253) & (L > 540)) & (L > 366) & ~((X > 85) & (X < 236) & (L > D2 - 26) & (L < D2 + 57)) & ~P.names["hearth"] & (X > 172) & ((L < 556) | ((X > 253) & (L < 606))), near, n=14, ms=95)
    t.zone = "top"
    d2 = np.hypot(X - 262, (L - 96) * A_)
    t.firelit("lamp", full, (t.lab == 0) & (L < 110) & (X > 178) & (d2 < 96) & ~t.treem, np.clip(1.1 - d2 / 96, 0, 1) * 0.6, n=14, ms=130, low=0.86)
    sky = P.names["sky"] & (L < 199.5)
    tone = np.clip(((L - 118) / 60 * 3 + (S.bayer(L.shape) - 0.5) * 0.9).astype(int), 0, 2)
    t.snow0 = [(10, 13, 38), (18, 28, 70), (34, 54, 112)]
    t.snowfall("snow", full, sky, t.snow0, tone, n=10, lanes=150, ms=90, size=0.45)
    # the star
    q, th = np.hypot(X - 160, (L - 34) * A_), np.arctan2((L - 34) * A_, X - 160)
    ST = Art(120, 0, 200, 80)
    star(ST.at(160, 34), 0, 0, 17, "gold", 0.4, 1.4, name="st", inner=0.44)
    st = np.zeros((640, 320), bool)
    st[0:80, 120:200] = ST.names["st"]
    edge = np.zeros((640, 320), bool)
    edge[0:80, 120:200] = (ST.ix > 0) & ~ST.names["st"]
    k5 = (th + math.pi / 2) / TAU * 10
    facet = (np.floor(k5).astype(int) % 2)
    i = t.run("star", 12, star_frames(0), 110, "lamp")
    t.star0 = i
    E_ = E.up(edge.astype(np.float32)) > 0
    t.rgb[E_] = E.R["ink"][0]
    t.lab[edge] = 0
    ray = (q > 15) & (q < 44) & ~st & ~edge & (np.abs(((th + math.pi / 2) / TAU * 5 + 0.5) % 1 - 0.5) * q * 1.25 < 1.5 + 0.0 * q) & (t.lab == 0) & (S.bayer(L.shape) < 1.3 - q / 40)
    t.lab[ray] = (i + 8 + np.clip((q - 15) / 7.4, 0, 3).astype(int))[ray]
    t.lab[st] = (i + np.clip((q / 4.6).astype(int), 0, 3) + 4 * facet)[st]
    fl = Art(20, 160, 60, 205)
    fl.at(38, 181)
    fl.put(ell(0, 0, 2.6, 4.8), "gold", 0.7, name="a")
    fl.put(ell(0, 1.4, 1.4, 2.8), "gold", 1.0, name="b")
    i = t.lamprun("candle", 3, [(255, 150, 40), (255, 236, 170), (120, 70, 60)], None, [[v, 1, v * 0.8] for v in (1, .8, .95, .7, 1, .9, .75)], 90)
    for nm, k in (("a", 0), ("b", 1)):
        t.lab[160:205, 20:60][fl.names[nm]] = i + k
    halo = (np.hypot(X - 38, (L - 181) * A_) < 12) & (t.lab == 0) & (S.bayer(L.shape) < 0.42) & ~(np.abs(X - 38) < 3.4)
    t.lab[halo] = i + 2
    # the rug, and the floor
    t.zone = "low"
    t.glint("rails", full, P.shine, np.arctan2((L - TRACK[1]) / TRACK[3], (X - TRACK[0]) / TRACK[2]) / TAU * 2, n=2, nphase=8, ms=70, width=0.13)
    t.glint("wax", full, P.wax & (t.lab == 0), np.abs(X - 160) / -80, n=2, nphase=6, ms=95, gain=0.6, width=0.13, rest=14)
    d3 = np.hypot(X - 262, (L - 560) * A_)
    t.firelit("rug", full, (t.lab == 0) & (L >= 556) & (((X > 66) & (X < 254)) | (L >= 606)) & ~P.names["gifts"], np.clip(1.12 - d3 / 170, 0, 1), n=28, ms=95)
    i = t.lamprun("halts", 2, [(255, 220, 120)] * 2, None, [[1, .3], [1, .3], [.3, 1], [.3, 1]], 700)
    for k, (x, l) in enumerate(P.lamps_):
        t.lab[(np.hypot(X - x, (L - l) * A_) < 2.7)] = i + k
        t.lab[(np.hypot(X - x, (L - l) * A_) < 9) & (S.bayer(L.shape) < 0.3) & (t.lab == 0)] = i + k
    t.zone = None
    g = P.tins | P.bell
    t.glint("tinsel", full, g & (t.lab == 0), X / 46 + L / 90, n=3, nphase=4, ms=110, gain=0.95, width=0.18, blend=0.5)
    keep = [b_ for b_ in bulbs if t.lab[int(b_[1]), int(b_[0])] < 80 or t.lab[int(b_[1]), int(b_[0])] >= 96]
    zone_ok = [b_ for b_ in keep if all(math.hypot(b_[0] - x, (b_[1] - l) * A_) > 13 for x, l in LOOPS) and all(not (abs(b_[0] - 160) < 21 and q[1] - 30 < b_[1] < q[1] + 11) for q, _, _ in PIV.values())]
    t.lights("lights", zone_ok + [(x, l, h, p) for x, l, h, p in P.buttons], HUES, NPH, "SLOW FADE", r=3.0, glow=7.0)
    for b_ in zone_ok:                                                        # a glint on each bulb's glass
        P.at(0, 0)
        i, j = int(b_[0] - 1.4), int(b_[1] - 0.8)
        if t.lab[j, i] >= 96:
            t.lab[j, i] = 0
            t.rgb[2 * j:2 * j + 2, 2 * i:2 * i + 2] = E.R["wall"][3]
    t.flippers = []
    for nm, (q, ln, sl_) in PIV.items():
        n = nm[4:]
        t.flippers.append(dict(key="left" + n, piv=q, len=ln, rest=180 - sl_, up=180 - UPA, r0=6, r1=6))
        t.flippers.append(dict(key="right" + n, piv=(320 - q[0], q[1]), len=ln, rest=sl_, up=UPA, r0=6, r1=6))
    sprites(t)
    scenes(t)
    events(t)
    story(t)
    demo(t)
    return t


def star_frames(lit, n=12):
    out = []
    for f in range(n):
        w = 0.5 + 0.5 * sin(TAU * f / n)
        row = []
        for facet in range(2):
            for r in range(4):
                if lit:
                    row.append(K.lerp((255, 214, 90), (255, 255, 244), min(1, 0.25 + 0.55 * (1 - r / 3) + 0.35 * max(0, cos(TAU * (f / n * 2 - r / 4))) - 0.25 * facet)))
                else:
                    row.append(K.lerp((104, 62, 26), (188, 132, 54), min(1, 0.15 + 0.40 * (1 - facet) + 0.12 * (3 - r) / 3 + 0.35 * max(0, cos(TAU * (f / n - r / 4 - facet * 0.3)) - 0.7))))
        for r in range(4):
            row.append(K.lerp((84, 44, 28), (255, 236, 150), max(0, 0.5 + 0.5 * cos(TAU * (f / n - r / 4)))) if lit else (50, 27, 23))
        out.append(row)
        del w
    return out


# ================================================================================================ the train ==
def wheels(A, xs, r=4.4, k=0):
    for x in xs:
        A.put(ell(x, -r, r), "red", 0.55, 1.1, lit=0.4, fall=3)
        A.put(ell(x, -r, r * 0.42), "gold", 0.65, 0.5)
        a = k * 1.0 + 0.5
        A.put(cap([(x - 3 * cos(a), -r - 3 * sin(a)), (x + 3 * cos(a), -r + 3 * sin(a))], 0.5), "red", 0.0)


def loco(A, k=0):
    """The engine, and the mouse who drives it. The origin is on the rail, under its middle; it goes to the right."""
    A.put(ell(0, 1, 19, 2.4), "ink", 0)
    A.put(box(-16, -9, 15, -5.4, 1), "red", 0.45, 1.2, lit=0.3, fall=2)
    A.put(poly([(14, -8), (20.4, -0.6), (14, -0.6)]), "gold", 0.45, 1.1, lit=0.3, fall=2)
    A.put(box(-8, -21, 14, -9, 5.6), "fir", 0.62, 1.3, lit=0.42, fall=5, name="bo")
    for x in (-2, 4):
        A.put(box(x, -22, x + 1.4, -8), "gold", 0.8, clip="bo")
    A.put(box(9.6, -21.6, 15, -8.6, 3), "iron", 0.3, 1.2, lit=0.4, fall=3)
    A.put(ell(15.4, -15, 2.2, 3.6), "gold", 0.95, 1.0)
    A.put(poly([(9.6, -21), (14.2, -21), (15.8, -30), (8, -30)]), "iron", 0.25, 1.2, lit=0.4, fall=3)
    A.put(box(7.4, -32, 16.4, -29.4, 1), "red", 0.7, 1.0)
    A.put(ell(1.2, -22.4, 3.4, 3.6), "gold", 0.62, 1.1, lit=0.5, fall=3)
    A.put(box(-17, -28, -6, -9, 1), "red", 0.60, 1.3, lit=0.3, fall=3)          # the cab
    A.put(box(-15, -26, -8, -17.4, 1), "night", 0.1, 0.7)
    A.put(ell(-13.6, -24.0, 2.2) | ell(-9.4, -24.4, 2.2), "wall", 0.35, 0.7)    # a mouse
    A.put(ell(-13.6, -24.0, 1.0) | ell(-9.4, -24.4, 1.0), "face", 0.5)
    A.put(ell(-11.2, -20.4, 3.4, 3.2), "wall", 0.45, 0.7)
    A.put(ell(-8.0, -19.8, 1.0), "face", 0.4)
    A.dot(-10.4, -21.2, "ink", 0)
    A.put(box(-19, -31, -4, -28, 1.2), "fir", 0.5, 1.2, lit=0.3, fall=2)
    wheels(A, (-11.4, -1, 9), 4.6, k)
    A.put(cap([(-11.4 + cos(k), -4.6 + sin(k)), (9 + cos(k), -4.6 + sin(k))], 0.8), "wall", 0.95, 0.6)


def wagon(A, kind, k=0):
    A.put(ell(0, 1, 13, 2.2), "ink", 0)
    A.put(cap([(-15, -7), (15, -7)], 0.8), "ink", 0)
    if kind == "straw":
        for a in range(-10, 11, 2):
            h = 5 + 3.4 * S.hash2(a * 1.0, 3.0, 4)
            A.put(strand([(a, -17), (a * 1.18 + 1.2 * sin(a), -19 - h)], 1.3, 0.5), "gold", 0.45 + 0.4 * ((a // 2) % 2), 0.8)
        A.put(blob((-12, -15), (-10, -20.4), (0, -21.6), (10, -20.4), (12, -15)), "gold", lambda X, Y: 0.55 + 0.9 * (S.noise(X * 1.6, Y * 3, 3, 3) - 0.5), 1.0, dith=0.4)
        A.put(box(-12.6, -17, 12.6, -6.6, 1), "night", 0.75, 1.3, lit=0.35, fall=3)
        A.put(box(-12.6, -12.4, 12.6, -11.4), "night", 0.3)
    elif kind == "gifts":
        A.put(box(-10, -22, -1, -14), "fir", 0.7, 1.1, lit=0.3) and A.put(box(-6.4, -22, -4.8, -14), "gold", 0.75)
        A.put(box(0, -25, 9, -14), "wall", 0.9, 1.1, lit=0.2) and A.put(box(3.8, -25, 5.4, -14), "red", 0.6)
        A.put(ell(-5.6, -23.4, 2.2) | ell(4.6, -26.4, 2.2), "red", 0.7, 0.9)
        A.put(box(-12.6, -16, 12.6, -6.6, 1), "ging", 0.45, 1.3, lit=0.35, fall=3)
        A.put(box(-12.6, -11.8, 12.6, -10.8), "ging", 0.1)
    elif kind == "coal":
        A.put(blob((-12, -13), (-9, -19), (-3, -20.4), (4, -19), (9, -20), (12, -13)), "iron", lambda X, Y: 0.20 + 0.6 * (S.noise(X, Y, 3, 6) - 0.4), 1.1)
        A.put(box(-12.6, -15, 12.6, -6.6, 1), "fir", 0.55, 1.3, lit=0.35, fall=3)
        A.put(box(-12.6, -11.4, 12.6, -10.2), "gold", 0.6)
    else:
        A.put(box(-12, -24, 12, -6.6, 1.4), "red", 0.55, 1.3, lit=0.35, fall=3)
        for x in (-8.6, 2.6):
            A.put(box(x, -20.6, x + 6, -13.4, 1), "gold", 0.92, 0.8)
        A.put(box(-14, -27, 14, -23.6, 1.6), "iron", 0.4, 1.2, lit=0.3, fall=2)
        A.put(ell(-12.6, -11, 1.7), "red", 1.0, 0.8)
    wheels(A, (-7, 7), 3.9, k)


def puff(A, r, v=0.62):
    """Steam: round, lit from above, its edge broken."""
    A.put(ell(0, 0, r) | ell(r * 0.8, r * 0.25, r * 0.7) | ell(-r * 0.8, r * 0.3, r * 0.62), "wall", lambda X, Y: v - 0.03 * Y / r * 6 - 0.02 * X, 0.0, dith=0.5,
          mask=lambda X, Y: S.noise(X + 40, Y, 2.4, int(r * 7)) > 0.30)


def zed(A, r):
    A.put(cap([(-r, -r), (r, -r), (-r, r), (r, r)], max(0.8, r * 0.26)), "wall", 1.0, 1.0)


def hung(t, A, k):
    """A bauble on its hook: the very ball you played."""
    R = [(0.3, 1.2), (-0.4, 0.9), (0.15, 1.5), (0.6, 1.1)][k % 4]
    a, b = R
    M = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]])
    A.put(ell(0, 0, 9.3), "ink", 0)
    x, y = int(A.o[0]) - A.x0, int(round(A.o[1] / A_)) - A.y0
    for i, j, c in t.ball_px(M, 8.0):
        A.ix[y + j, x + i] = c
    A.put(box(-2.6, -10.8, 2.6, -7.4, 0.8), "gold", 0.8, 0.9, lit=0.3, fall=2)
    A.put(ell(0, -12.0, 1.9) - ell(0, -12.0, 0.9), "gold", 0.6, 0.5)


def ringing(A, side):
    """A bell caught in the middle of its swing."""
    P = A
    P.bell = np.zeros(P.ix.shape, bool)
    x, l = A.o[0], A.o[1] / A_
    o = A.sub(0, -30, 13 * side)
    A.put(cap([(0, 0), (0, 16)], 0.9), "red", 0.6, 0.9)
    q = A.sub(0, 30)
    r = 12.0
    A.put(blob((-r * 0.42, -r * 0.92), (r * 0.42, -r * 0.92), (r * 0.72, -r * 0.1), (r * 1.08, r * 0.62), (-r * 1.08, r * 0.62), (-r * 0.72, -r * 0.1)), "gold", 0.70, 1.5, lit=0.5, fall=8, name="be")
    A.put(ell(-side * 4, r * 0.95, r * 0.24), "gold", 0.4, 1.2, lit=0.4, fall=2)
    A.put(ell(0, r * 0.62, r * 1.10, r * 0.26), "gold", 0.35, 1.3)
    A.put(strand([(-r * 0.36, -r * 0.62), (-r * 0.5, -r * 0.1), (-r * 0.76, r * 0.36)], 1.5, 1.0), "gold", 1.0, clip="be")
    for sg in (-1, 1):
        A.put(blob((0, -r), (sg * r * 0.8, -r * 1.5), (sg * r * 0.95, -r * 0.95)), "red", 0.6 if sg < 0 else 0.42, 1.2)
    for sg in (-1, 1):
        for k in (17, 21.5):
            pts = [(sg * k * cos(math.radians(a)), 3 + k * sin(math.radians(a))) for a in (-30, -10, 10, 30)]
            A.put(strand(pts, 0.8, 0.8), "gold", 0.95 if k < 20 else 0.6)
    del x, l, o, q


def needles(A, seed, n=16):
    """Bits of the tree, coming down with the rest."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y, a, ln = rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(0, TAU), rng.uniform(3, 7)
        A.put(strand([(x, y), (x + ln * cos(a), y + ln * sin(a))], 0.8, 0.5), "fir", float(rng.choice([0.7, 0.85, 1.0])), 0.5)
    for _ in range(3):
        x, y, a = rng.uniform(-55, 55), rng.uniform(-55, 55), rng.uniform(0, 360)
        o = A.sub(x, y, a, 0.8)
        for k in range(7):
            for sg in (-1, 1):
                A.put(strand([(k * 2.2, 0), (k * 2.2 + 4, sg * (6 - 0.6 * k))], 0.8, 0.5), "fir", 0.9 if sg < 0 else 0.6, 0.4)
        A.put(cap([(-2, 0), (15, 0)], 0.8), "wood", 0.6)
        A.o = o


def sprites(t):
    def put(nm, at, fn, *a, box_=None, near=0.5, **kw):
        x0, y0, x1, y1 = box_ or (0, max(0, at[1] - 140), 320, min(640, at[1] + 90))
        A = Art(x0, y0, x1, y1).at(*at)
        fn(A, *a, **kw)
        firefur(A, near(A) if callable(near) else near)
        A.sprite(t, nm)
    fire_ = lambda A: np.clip(0.15 + (A.X - 110) / 150, 0, 1)                   # noqa: E731
    for nm, kw in dict(told=dict(face=dict(gaze=(-4.5, -3.5), pupil=0.45, lid=0.26, slant=0.10)), one=dict(face=dict(gaze=(-4.5, 0), pupil=0.45, lid=0.40, ears="one", slant=0.05)),
                       asleep=dict(face=dict(lid=1.0), hy=2, rot=5), after=dict(face=dict(gaze=(5.4, 0.5), pupil=0.85, lid=-0.05, slant=0.05, ears="perk", mouth="open"), hx=-6, reach=(62, -4)),
                       after2=dict(face=dict(gaze=(5.4, 2.0), pupil=0.85, lid=-0.05, slant=0.05, ears="perk", mouth="o"), hx=-4, reach=(70, 6))).items():
        put("cat-" + nm, (160, 597), fig_curl, near=fire_, **kw)
        if nm in ("told", "asleep"):
            put("cat-" + nm + "2", (160, 597), fig_curl, near=fire_, tw=1.6, **kw)
    for k, p in enumerate((0, 5, 10)):
        put("shelf%d" % k, (260, 86), fig_shelf, near=lambda A: np.clip(0.9 - (A.Y - 20) / 160, 0.2, 0.9), face=dict(gaze=(0, 0), pupil=0.32, lid=0.30 + 0.06 * k, slant=0.12, mouth="shut" if k < 2 else "smug"), push=p)
    li = t.runs["lights"]["start"]

    def agog(A, sway):
        fig_wiggle(A, sway)
        o = A.sub(0, -27, 0, 1.02)
        for sg in (-1, 1):
            for j, (a, b) in enumerate(((-3.4, 2.6), (0.6, 4.6), (4.0, 1.4), (3.4, -3.4))):
                RUNR["_l"] = np.array([li + (j * NPH + j % NPH) * 2], np.int16)
                A.put(ell(13.4 * sg + a, -2.4 + b, 1.1, 1.2), "_l", 0)
        A.o = o
    for k, sw in enumerate((-1, 0, 1)):
        put("wig%d" % k, (160, 630), agog, near=fire_, sway=sw)
    for k in (0, 1):
        put("fly%d" % k, (136, 304), fig_fly, k, near=lambda A: np.clip(0.2 + (A.X - 60) / 170, 0, 1))
        put("top%d" % k, (160, 76), fig_top, near=0.55, w=k)
        put("clap%d" % k, (270, 204), santa_stand, k)
    put("nick", CHAIR, santa_sit)

    def lurk(A, gx):
        cat_head(A, 0, 0, 0.80, -4, gaze=(gx, -4.6), pupil=0.75, lid=0.04, slant=0.12, ears="perk")
        for x, l, a, ln, tn in ((86, 392, 14, 24, 2.4), (88, 384, -8, 18, 1.6), (150, 392, 166, 24, 2.0), (92, 404, -12, 26, 3.0), (146, 404, 196, 26, 2.4), (100, 409, -48, 20, 3.0), (118, 414, -92, 18, 2.6), (134, 410, -130, 18, 2.8)):
            spray(A, x, l, a, ln, tn, x)
    for k in (0, 1):
        put("lurk%d" % k, (118, 391), lurk, 1.0 - 2.4 * k, near=0.5)
    A = Art(80, 270, 160, 345)                                                 # a hook taken: rings of sparks
    for j in range(8):
        a = TAU * j / 8 + 0.3
        A.at(117, 306).put(strand([(13 * cos(a), 13 * sin(a)), (19 * cos(a), 19 * sin(a))], 1.1, 0.5), "gold", 1.0, 0.7)
    A.sprite(t, "spark0")
    A = Art(80, 260, 160, 355)
    for j in range(8):
        a = TAU * j / 8 + 0.3
        A.at(117, 306).put(strand([(20 * cos(a), 20 * sin(a)), (25 * cos(a), 25 * sin(a))], 0.9, 0.4), "gold", 0.8, 0.6)
    A.sprite(t, "spark1")
    put("nick-up", CHAIR, santa_sit, "up")
    put("nick-peek", CHAIR, santa_sit, "peek")
    put("nick-glad", CHAIR, santa_sit, "cheer")
    for k in (0, 1):
        put("lunge%d" % k, (146, 612), fig_lunge, k, near=lambda A: np.clip(0.1 + (A.X - 60) / 190, 0, 1), face=dict(gaze=(5.0, -1.5 + 2.5 * k), pupil=0.75, lid=-0.02, slant=0.18, ears="back" if k else "perk", mouth="open" if k else "shut"))
    A = Art(0, 200, 320, 410)                                                  # the tree, where she goes through it
    rng = np.random.default_rng(9)
    for r_, ln, tn in ((92, 34, 0.4), (74, 36, 1.4), (54, 36, 2.6)):
        for k in range(30):
            a = TAU * (k + rng.uniform(0, 1)) / 30
            x, y = 136 + 0.80 * r_ * cos(a), 306 + 0.62 * r_ * sin(a)
            if 40 < x < 232:
                spray(A, x, y, math.degrees(a) + rng.uniform(-14, 14), ln * rng.uniform(0.8, 1.15), tn + rng.uniform(-0.4, 0.6), k)
    A.sprite(t, "crash")
    A = Art(0, 0, 320, 200)                                                    # glory: short rays, and sparks in the air all round
    q, th = np.hypot(A.X - 161, A.Y - 15 * A_), np.arctan2(A.Y - 15 * A_, A.X - 161)
    ray = (np.abs(((th / TAU * 20 + 0.25) % 1) - 0.5) * q / 20 * TAU < 1.25) & (q > 22) & (q < 46) & (A.X > 146)
    A.ix[ray] = (t.star0 + 8 + np.clip((q - 22) / 7, 0, 3).astype(int))[ray]
    rng = np.random.default_rng(21)
    for k in range(40):
        x, y = rng.uniform(150, 312), rng.uniform(16, 84)
        r_ = int(rng.choice([1, 2, 2, 3, 4]))
        for d in range(-r_, r_ + 1):
            for i, j in ((int(x) + d, int(y)), (int(x), int(y) + d)):
                if 0 <= i < 320 and 0 <= j < 200:
                    A.ix[j, i] = t.star0 + 8 + (k + abs(d) // 2) % 4
    A.sprite(t, "glory")
    A = Art(120, 0, 200, 50).at(161, 15, 1, -3)                                # the star, worn
    star(A, 0, 0, 15.5, "gold", 0.4, 1.5, name="st")
    th, q = np.arctan2(A.Y - 15 * A_, A.X - 161), np.hypot(A.X - 161, A.Y - 15 * A_)
    A.ix[A.names["st"]] = (t.star0 + np.clip((q / 4.2).astype(int), 0, 3) + 4 * (np.floor((th + math.pi / 2) / TAU * 10).astype(int) % 2))[A.names["st"]]
    A.sprite(t, "crown")
    for k, (x, l) in enumerate(LOOPS):
        put("hung%d" % k, (x, l), lambda A, k=k: hung(t, A, k))
    for k in (0, 1):
        put("loco%d" % k, (60, 60), loco, k * 1.6, box_=(0, 0, 120, 100))
        for w in ("straw", "gifts", "coal", "van"):
            put(w + "%d" % k, (60, 60), wagon, w, k * 1.6, box_=(0, 0, 120, 100))
        put("ring-l%d" % k, BELLS[0], ringing, 1 if k else -1)
        put("ring-r%d" % k, BELLS[1], ringing, -1 if k else 1)
    for k, r in enumerate((2.4, 3.8, 5.4)):
        put("puff%d" % k, (40, 40), puff, r, 0.80 - 0.10 * k, box_=(0, 0, 80, 80))
        put("zed%d" % k, (40, 40), zed, 2.4 + 1.1 * k, box_=(0, 0, 80, 80))
        put("need%d" % k, (80, 80), needles, k + 3, box_=(0, 0, 160, 160))
    t.cast = ["cat-told", "nick"]
    t.scene_cast = {"on": [["cat-told", 0, 0], ["nick", 0, 0]] + [["hung%d" % k, 0, 0] for k in (2, 3, 5)], "tree": [["wig0", 0, 0], ["nick", 0, 0]] + [["hung%d" % k, 0, 0] for k in range(1, 12) if k != 6],
                    "did": [["nick-up", 0, 0], ["crash", 0, 0], ["fly0", 0, 0]], "steady": [["glory", 0, 0], ["top0", 0, 0], ["crown", 0, 0]] + [["hung%d" % k, 0, 0] for k in range(12)] + [["nick-glad", 0, 0]], "lamp": [["cat-told", 0, 0], ["nick", 0, 0]] + [["hung%d" % k, 0, 0] for k in (3, 5, 9)]}


def scenes(t):
    base_ = [tuple(c) for c in E.TABLE]
    chase = [[1.0 if (k * 5 + f) % 12 < 2 else 0.30 for k in range(12)] for f in range(12)]
    for sid, label_, note, func in (("lamp", "Lamplight", "Late. A fire, a bare tree, and the box is open.", "SLOW FADE"), ("on", "Lights on", "In waves, up the tree.", "IN WAVES"),
                                    ("tree", "Only the tree", "Every lamp in the room is out.", "TWINKLE"), ("did", "The cat did it", "Half the strings are dead, and she has sat on the box.", "COMBINATION"),
                                    ("steady", "Steady on", "All of it, at once, and somebody on top.", "STEADY ON")):
        lf, ms = t.light_frames(HUES, NPH, func)
        if sid == "lamp":                                                      # asleep, nearly
            lf = [[K.lerp((6, 6, 10), c, 0.66) for c in q] for q in lf]
        if sid == "did":
            lf = [[c if (k // (2 * NPH)) in (0, 2) else K.lerp((8, 8, 12), c, 0.10) for k, c in enumerate(q)] for q in lf]
        if sid == "steady":
            lf = [[K.lerp(c, (255, 255, 255), 0.28 if (k // 2 + f) % 9 == 0 and k % 2 == 0 else 0.0) for k, c in enumerate(lf[0])] for f in range(9)]
            ms = 110
        runs = {"lights": (lf, ms), "fur": (fur_frames({"tree": "dark", "steady": "bright"}.get(sid, "warm")), 90), "paper": (paper_frames(sid), 110),
                "star": (star_frames(sid == "steady"), 110), "loops": (loopframes([[1.0] * 12] * 1 if sid == "steady" else chase)[0], 160)}
        for nm, r in t.runs.items():
            if nm not in runs:
                fr = r["frames"] if r["kind"] == "lamp" else [[mood(sid, c) for c in q] for q in r["frames"]]
                if nm == "fire" and sid == "tree":
                    fr = [[K.lerp((c[0] * 0.55, c[1] * 0.30, c[2] * 0.25), (0, 0, 0), 0.15) for c in q] for q in r["frames"]]
                elif sid == "tree" and nm == "rug":            # what is left on the floor and the wall is the tree's own colours, going round
                    m_, wash = len(r["frames"][0]), []
                    for f in range(24):
                        row = []
                        for k, c in enumerate(r["frames"][0]):
                            a = (f / 24 + (k * 7 % m_) / m_ * 0.5) * 4
                            h = K.lerp(WASH[int(a) % 4], WASH[(int(a) + 1) % 4], a % 1)
                            lum = (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255
                            row.append(K.lerp(mood(sid, c), [min(255, q * (0.10 + 1.5 * lum)) for q in h], 0.24))
                        wash.append(row)
                    runs[nm] = (wash, 170)
                    continue
                elif nm == "glow" and sid == "tree":                          # the embers still have something to say
                    fr = [[K.lerp(mood(sid, c), (c[0] * 0.62, c[1] * 0.40, c[2] * 0.34), 0.62) for c in q] for q in r["frames"]]
                elif nm == "fire":
                    fr = r["frames"]
                elif nm == "snow":
                    fr = r["frames"]
                runs[nm] = (fr, r["ms"])
        art = [mood(sid, c) for c in base_]
        if sid == "tree":
            for k in range(2):
                art[E.RAMP0["eye"] + k] = K.lerp(art[E.RAMP0["eye"] + k], base_[E.RAMP0["eye"] + k], 0.85)
        art[0] = (0, 0, 0)
        t.scene(sid, label_, note, runs=runs, art=art, art_low=[mood(sid, c) for c in t.low_art])


def events(t):
    lamps = lambda s_: t.scenes[[q["id"] for q in t.scenes].index(s_)]["runs"]  # noqa: E731
    full = t.light_frames(HUES, NPH, "STEADY ON")[0][0]
    t.event("hang", "Hung", {"lights": ([[K.lerp(c, (255, 255, 255), 0.5 * w) for c in full] if w > 0.05 else full for w in (1, .8, .6, .4, .3, .2, .1, 0)], 90),
                             "loops": ([[K.lerp((90, 50, 24), (255, 250, 210), max(0, cos(TAU * (k / 12 + f / 6)))) for k in range(12)] for f in range(18)], 60)}, "Every light on the tree answers.")
    b = t.runs["tinsel"]["frames"]
    t.event("bells", "Bells", {"tinsel": ([[K.lerp(c, (255, 250, 214), a) for c in b[f % len(b)]] for f, a in enumerate((.9, .3, .8, .2, .7, .2, .5, .1, .3, .1))], 70)}, "Three of them, and she counts them all.")
    dead = [K.lerp((8, 8, 12), c, 0.10) for c in full]
    fl = lamps("did")["lights"]["frames"]
    t.event("pounce", "She has gone", {"lights": ([[K.lerp(c, (255, 255, 255), 0.6) for c in full], dead, full, dead, dead, full, dead] + fl[:14], 70),
                                       "loops": ([[(255, 240, 190) if (k + f) % 3 == 0 else (50, 26, 26) for k in range(12)] for f in range(12)], 80)}, "Everything you hung, at once.")
    s1, s0 = star_frames(1), star_frames(0)
    t.event("star", "The star is lit", {"star": ([s0[0], s1[0], s0[1], s1[1], s0[2]] + [[K.lerp(c, (255, 255, 255), max(0, 0.7 - 0.06 * f)) for c in s1[f % 12]] for f in range(20)], 90)}, "Santa does it, with a long match.")
    fr = t.runs["fire"]["frames"]
    t.event("log", "A log falls in", {"fire": ([[tuple(min(255, v * q) for v in c) for c in fr[(f * 2) % 16]] for f, q in enumerate((1.7, 1.6, 1.5, 1.4, 1.3, 1.2, 1.15, 1.1, 1.05, 1.0))], 75)}, "Sparks.")


def steps(names, fn, loop, step=0.15):
    """Cast entries for a thing that moves by fn(seconds) -> (dx, dy), its poses taking turns."""
    out, k = [], 0
    while k * step < loop - 1e-6:
        x, y = fn(k * step)
        out.append((names[k % len(names)], round(x), round(y), round(k * step, 3), round(min(loop, (k + 1) * step), 3)))
        k += 1
    return out


def train(x_of, loop, order=("loco", "straw", "gifts", "coal", "van"), step=0.1, gap=27.5):
    """The train on the front of the oval, its engine at x_of(seconds): each car where the track is."""
    out = []
    cx, cy, a, b = TRACK

    def at(x):
        u = max(-0.985, min(0.985, (x - cx) / a))
        return cy + b * math.sqrt(1 - u * u)
    for c, nm in list(enumerate(order))[::-1]:
        def f(s_, c=c):
            x = x_of(s_) - gap * c - (4 if c else 0)
            return x - 60, at(x) - 60 + 1
        out += steps([nm + "0", nm + "1"], f, loop, step)
    for k in range(int(loop / 0.3)):                                           # and its steam
        t0 = k * 0.3
        x = x_of(t0) + 12
        for j in range(5):
            if t0 + 0.15 * j < loop:
                out.append(("puff%d" % min(2, j // 2), round(x - 40 - 5 * j), round(at(x_of(t0)) - 28 - 4 * j - 40), round(t0 + 0.15 * j, 2), round(min(loop, t0 + 0.15 * j + 0.15), 2)))
    return out


def off(key, s_, r=14.6):
    """Where the ball's middle is when it lies on a bough at rest, s_ true units out from the hinge."""
    for q in FL:
        if q["key"] == key:
            a = math.radians(q["rest"])
            x, y = q["piv"][0] + s_ * cos(a), q["piv"][1] * A_ + s_ * sin(a)
            nx, ny = (sin(a), -cos(a)) if cos(a) > 0 else (-sin(a), cos(a))
            return round(x + r * nx, 1), round((y + r * ny) / A_, 1)


FL = []
LUP = ("left", "left1", "left2", "left3")
RUP = ("right", "right1", "right2", "right3")


def fall(x0, y0, vx, vy, t0, t1, n=6):
    """A ball in the air: lines, lines a second; gravity is the engine's."""
    return [(round(x0 + vx * (t1 - t0) * k / n, 1), round(y0 + vy * (t1 - t0) * k / n + 127.5 * ((t1 - t0) * k / n) ** 2, 1), round(t0 + (t1 - t0) * k / n, 2)) for k in range(n + 1)]


def story(t):
    FL[:] = t.flippers
    H = lambda *ks: [("hung%d" % k, 0, 0) for k in ks]                          # noqa: E731
    Z = steps(["zed0", "zed1", "zed2"], lambda s_: (280 - 40 + 8 * s_, 236 - 40 - 12 * s_), 1.8, 0.6)
    roll = [off("left", 6) + (0,), off("left", 14) + (0.42,), off("left", 30) + (0.80,), off("left", 54) + (1.15,)]
    x, y = roll[-1][:2]
    roll += [(x - 12, y + 9, 1.32), (77, 575, 1.55), (77, 604, 1.72), (77, 604, 2.4)]
    t.panel("She has been told", "Your flippers are the boughs of the tree. They point outward, so the ball is lost at the sides. The middle is safe, and has Figgy in it.", 440, scene="on", sec=0.62, led=0, trail=2, ball=roll,
            hide=["cat-told"], cast=[("cat-told", 0, 0, 0, 1.2), ("cat-told2", 0, 0, 1.2, 2.4)] + H(8, 11) + train(lambda s_: 100.0, 2.4))
    push = [(214, 79, 0), (209, 79, 0.9), (204, 79, 1.1)] + [(203, 79.5, 1.2)] + fall(202, 80, -22, 10, 1.25, 1.95)
    t.panel("How a ball begins", "She sits on the shelf, she looks straight at you, and she pushes the next bauble off the edge.", 0, sec=0.98, led=0, ball=push,
            cast=[("shelf0", 0, 0, 0, 0.9), ("shelf1", 0, 0, 0.9, 1.1), ("shelf2", 0, 0, 1.1, 1.95)])
    up = [(104, 350, 0), (107, 326, 0.14), (111, 311, 0.28), (115, 304, 0.42), (117, 306, 0.54), (117, 306, 2.4)]
    t.panel("Hang it up", "Bring the ball gently to a lit loop and it stays there, shining, for the rest of the game. You get another. Somebody is counting.", 200, scene="on", event="hang", sec=0.58, trail=4, led=3, ball=up, up=LUP,
            cast=[("lurk0", 0, 0, 0, 0.9), ("lurk1", 0, 0, 0.9, 2.4), ("spark0", 0, 0, 0.54, 0.72), ("spark1", 0, 0, 0.72, 0.86)] + H(2, 3, 7, 4) + Z)
    shot = [(120, 234, 0), (104, 196, 0.10), (92, 160, 0.20), (86, 136, 0.28), (80, 128, 0.36)] + fall(80, 128, 26, 0, 0.36, 0.80)[1:] + [(100, 178, 1.0), (116, 212, 1.3), (120, 234, 1.5)]
    t.panel("Climb", "One key lifts every bough on its side. Go up tier by tier: the higher you hang it, the more it pays. The bells wake her a little.", 110, scene="on", event="bells", sec=0.11, trail=4, ball=shot, up=LUP,
            hide=["nick", "cat-told"], cast=[("nick", 0, 0, 1.2, 1.5), ("nick-peek", 0, 0, 0, 1.2)] + H(1, 3, 5) + [("ring-l0", 0, 0, 0, 0.2), ("ring-l1", 0, 0, 0.2, 0.4), ("ring-l0", 0, 0, 0.4, 0.6), ("ring-r1", 0, 0, 0, 0.2), ("ring-r0", 0, 0, 0.2, 0.4), ("ring-r1", 0, 0, 0.4, 0.6)])
    x, y = off("right", 56)
    drop = [(x - 14, y - 7, 0), (x, y, 0.22), (x + 12, y + 9, 0.38), (243, 572, 0.58), (243, 603, 0.76), (243, 603, 2.2)]
    t.panel("Mind the train", "It stops under each drain in turn. Lose the ball while the straw wagon is there, and it is carried round and thrown back.", 440, sec=0.56, trail=3, led=5, ball=drop,
            hide=["cat-told"], cast=[("lunge0", 0, 0, 0, 0.62), ("lunge1", 0, 0, 0.62, 2.2)] + H(9) + train(lambda s_: 274.5, 2.2, ("loco", "straw", "gifts")))
    held = [(122, 520, 0), (131, 523, 0.5), (134, 525, 0.8), (133, 525, 2.4)]
    t.panel("She is wiggling", "Every bauble you hang is one more thing to look at. Ears, pupils, behind: they tell you how long you have.", 440, scene="tree", sec=0.9, led=1, ball=held, up=LUP + RUP,
            hide=["cat-told"], cast=steps(["wig0", "wig1", "wig2", "wig1"], lambda s_: (0, 0), 2.4, 0.12) + H(8, 9, 10, 11))
    rain = [fall(92, 216, -26, -40, 0, 1.1), fall(228, 216, 20, -70, 0, 1.2), fall(82, 322, -30, -90, 0, 1.2), fall(203, 290, 16, -150, 0, 1.2), fall(114, 206, -62, -30, 0, 1.0), fall(236, 320, 14, -120, 0, 1.2)]
    fly = steps(["fly0", "fly1"], lambda s_: (0, 10 - 26 * s_ + 40 * s_ * s_), 1.2, 0.12)
    t.panel("The cat did it", "Then she goes. Everything you ever hung on the tree comes down at once: a multiball of exactly the size you had the nerve to build.", 200, scene="did", event="pounce", sec=0.38, trail=2,
            ball=fall(168, 214, 62, -60, 0, 1.2), balls=rain, up=("left1", "right2"), hide=["nick", "cat-told"],
            cast=[("nick-up", 0, 0), ("crash", 0, 0)] + steps(["need0"], lambda s_: (-40, 170 + 90 * s_), 1.2, 0.12) + steps(["need1"], lambda s_: (104, 150 + 110 * s_), 1.2, 0.12), front=fly)
    ride = [(100, 172, 0), (76, 120, 0.2), (72, 98, 0.35), (76, 92, 0.48), (92, 100, 0.7), (100, 128, 0.95), (98, 160, 1.15), (100, 172, 1.25)]
    t.panel("Steady on", "Twelve hung, and no cat? Look up. Every light is on, every loop pays, and Santa has woken for it.", 0, scene="steady", sec=0.46, trail=3, led=3, ball=ride, up=("left3",),
            hide=["cat-told", "nick"], cast=[("glory", 0, 0)] + H(0, 1, 2, 3) + steps(["clap0", "clap1"], lambda s_: (0, 0), 1.25, 0.16) + [("top0", 0, 0, 0, 0.6), ("top1", 0, 0, 0.6, 1.25), ("crown", 0, 0)])
    t.thumb = 1
    for nm, y in (("The top", 0), ("The window", 110), ("The hearth", 290), ("The foot", 440)):
        t.view(nm, y)


def demo(t):
    """Sixteen seconds: off the shelf, down the tiers, a bough, up again, one hung; the next is lost past the tip, and the train has it."""
    p = [(214, 79, 0), (207, 79, 0.9)] + fall(202, 80, -14, 10, 1.0, 1.72)
    a, b = off("right3", 20), off("right3", 45)
    p += [(a[0], a[1], 1.85), (b[0], b[1], 2.45)] + fall(b[0] + 6, b[1] + 2, 22, 30, 2.52, 3.05)
    a, b = off("right2", 48), off("right2", 14)
    p += [(a[0], a[1], 3.2), (b[0], b[1], 4.1), (a[0], a[1], 4.9)] + fall(a[0] + 4, a[1], 10, -285, 5.0, 5.5)              # up, outside the tier above
    x, y = p[-1][:2]
    p += fall(x, y, -42, -157, 5.5, 6.05)[1:] + [(206, 113, 6.15), (206, 116, 6.3), (206, 116, 7.5)]                             # hung
    p += [(214, 79, 7.52), (207, 79, 8.3)] + fall(202, 80, -66, 0, 8.35, 8.99)                                                 # the next: on to the little gable
    a, b = off("left3", 26), off("left3", 46)
    p += [(136, 122, 9.2), (a[0], a[1], 9.45), (b[0], b[1], 9.8)] + fall(b[0] - 6, b[1] + 3, -20, 60, 9.88, 10.7)[1:] + [(73, 380, 10.95), (71, 440, 11.15), (66, 520, 11.4)]
    a, b = off("left", 50), off("left", 22)
    p += [(80, 538, 11.55), (a[0], a[1], 11.7), (b[0], b[1], 12.2), (a[0], a[1], 12.7), (77, 566, 12.95), (77, 603, 13.15), (77, 603, 14.0), (96, 606, 14.5), (160, 607, 15.3), (224, 606, 16.0), (243, 603, 16.3)]
    t.ball(p)
    t.flips = [(4.95, "right2"), (12.2, "left")]


def base():
    t = Tree(NAME, COMMON, TOP, LOW, height=640, led=PAPER).dress("bauble")
    t.title = "THE CAT DID IT"
    t.ball_edge = True
    i = t.run("fur", 5 * NP, fur_frames(), 90)
    RUNR["fur"] = np.arange(i, i + 5, dtype=np.int16)
    return t


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t = build(out)
    idx = t.save(out)
    if t.panels:
        t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    if t.scenes:
        t.whole(idx, os.path.join(out, NAME + "-whole.png"))
    return t, idx


if __name__ == "__main__":
    main()
