#!/usr/bin/env python3
"""NO PEEKING (a PLANNING picture, no asset pipeline): FLOPPY-FLIPPER-CHRISTMAS.md, section 8.

    OPENBLAS_NUM_THREADS=1 python3 nopeek.py [outdir]

A printed Advent calendar, 24 doors, in a carved oak frame. HOW IT IS PAINTED: class Art (surf/overunder.py's) puts palette
indices straight down, one ramp a material. Two halves of the palette never mix:
  CARD ramps   the printed inks. The scenes change these: dusk, night, the twenty-fourth.
  ROOM ramps   what is behind the doors, and the oak. They keep their colour whatever the card does, so a room stays lit.
What moves (common): glow (lamplight), fire, bulbs, paper (the oiled windows: three lamps by three tones, and a shadow),
num (a lamp for each door's number and its perforations), oak (firelight on the frame), glit (glitter).
Places are (world x, world line); inside a figure or a room they are TRUE units from its own origin.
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
TAU, sin, cos, pi, A_ = math.tau, math.sin, math.cos, math.pi, E.ASPECT
NAME = "nopeek"

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(26, 14, 30)]),
          # -- the card
          ("wall", [(172, 140, 118), (216, 190, 150), (242, 224, 186), (255, 248, 228)]),          # paper
          ("brick", [(92, 14, 32), (150, 24, 40), (202, 40, 48), (240, 104, 84)]),                 # crimson
          ("teal", [(6, 44, 62), (14, 76, 90), (30, 112, 118), (96, 168, 160)]),
          ("ochre", [(140, 78, 18), (216, 146, 34), (252, 206, 88)]),
          ("snow", [(84, 116, 170), (146, 182, 220), (204, 226, 244), (250, 252, 255)]),
          ("fir", [(12, 56, 36), (34, 104, 52), (104, 160, 74)]),
          # -- the rooms, and the oak
          ("wood", [(24, 11, 12), (50, 24, 18), (88, 46, 26), (134, 78, 40), (186, 124, 68)]),
          ("red", [(74, 12, 26), (134, 24, 34), (198, 46, 44), (242, 118, 84)]),
          ("amber", [(112, 60, 26), (184, 112, 42), (240, 176, 80), (255, 230, 158)]),
          ("green", [(16, 44, 34), (38, 86, 52), (104, 146, 78)]),
          ("blue", [(26, 36, 66), (56, 88, 126), (122, 164, 190)]),
          ("skin", [(150, 78, 58), (226, 150, 108), (255, 208, 164)]),
          ("lace", [(196, 176, 160), (255, 246, 222)])]
TOP = [("sky", [(16, 22, 58), (26, 40, 92), (48, 74, 132), (92, 116, 164)]),
       ("moon", [(150, 120, 60), (222, 190, 110), (255, 240, 184)]),
       ("deer", [(82, 44, 34), (134, 78, 48), (186, 124, 78), (232, 186, 132)]),
       ("smoke", [(70, 76, 110), (120, 124, 152)]),
       ("plum", [(70, 30, 74), (124, 58, 110), (190, 110, 150)])]
LOW = [("face", [(132, 52, 48), (200, 98, 74), (240, 156, 116), (255, 206, 164), (255, 236, 206)]),
       ("beard", [(134, 130, 156), (196, 192, 204), (238, 232, 230)]),
       ("coat", [(66, 6, 26), (122, 12, 34), (184, 26, 40), (228, 62, 54), (255, 134, 104)]),
       ("brass", [(110, 62, 18), (206, 146, 40), (255, 232, 140)])]
MIX = {"card": [("wall", 0), ("wall", 1), ("wall", 2), ("wall", 3)],
       "oak": [("wood", 0), ("wood", 1), ("wood", 2), ("wood", 3), ("wood", 4), ("amber", 3)],
       "gild": [("ochre", 0), ("ochre", 1), ("ochre", 2), ("wall", 3)],
       "frost": [("snow", 0), ("snow", 1), ("snow", 2), ("snow", 3)],
       "wool": [("lace", 0), ("lace", 1)],
       "cream": [("amber", 1), ("amber", 2), ("amber", 3), ("lace", 1)],
       "honey": [("wood", 1), ("wood", 2), ("amber", 0), ("amber", 1), ("amber", 2), ("amber", 3)],
       "rose": [("red", 0), ("red", 1), ("red", 2), ("skin", 0), ("red", 3), ("skin", 1)],
       "moss": [("ink", 0), ("green", 0), ("green", 1), ("green", 2), ("amber", 2)],
       "night": [("ink", 0), ("blue", 0), ("blue", 1), ("blue", 2)],
       "slate": [("ink", 0), ("blue", 0), ("blue", 1), ("blue", 2), ("lace", 1)],
       "gold": [("amber", 0), ("amber", 1), ("amber", 2), ("amber", 3)],
       "copper": [("red", 0), ("skin", 0), ("amber", 1), ("skin", 2)],
       "white": [("blue", 2), ("lace", 0), ("lace", 1)],
       "dark": [("black", 0), ("ink", 0), ("wood", 0), ("wood", 1)],
       "kraft": [("wall", 0), ("wall", 1)],
       "whisk": [("beard", 0), ("beard", 1), ("beard", 2), ("wall", 3)]}
RUNR = {}                                                                     # ramps made of the runs' colours
CARD = ("wall", "brick", "teal", "ochre", "snow", "fir")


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


def lb(x0, l0, x1, l1, r=0.0):
    """A box given in world lines."""
    return box(x0, l0 * A_, x1, l1 * A_, r)


def lp(*pts):
    return poly(tr(pts))


# ======================================================================================= light, by moods ==
def mood(scene, c):
    """What a scene does to an ink of the card."""
    r, g, b = c
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    if scene == "third":                                                      # the lamps have just been lit
        return tuple(K.lerp((r * 0.60 + 4, g * 0.60 + 4, b * 0.70 + 12), K.grad([(8, 12, 36), (40, 62, 104), (128, 142, 172), (236, 220, 206)], lum / 255), 0.30))
    if scene == "twelfth":                                                    # dusk
        k = lum / 255
        q = (r * 0.66 + 4, g * 0.60 + 2, b * 0.74 + 16)
        return tuple(K.lerp(q, K.grad([(18, 10, 40), (64, 44, 100), (138, 118, 170), (232, 214, 226)], k), 0.34))
    if scene == "night":
        k = lum / 255
        q = (r * 0.40, g * 0.42, b * 0.60 + 12)
        return tuple(K.lerp(q, K.grad([(6, 8, 30), (20, 32, 78), (56, 84, 142), (140, 172, 214)], k), 0.58))
    if scene == "naughty":                                                    # the lamps go red
        return (min(255, r * 0.90 + 8), g * 0.56, b * 0.54 + 10)
    if scene == "xmas":                                                       # the hall doors are open
        q = (min(255, r * 1.00 + 10), g * 0.84 + 2, b * 0.62)
        cold = min(1.0, max(0.0, (b - r - 6) / 50))                           # snow goes rose and gold, not grey
        return tuple(K.lerp(q, K.grad([(20, 14, 44), (82, 50, 92), (182, 118, 122), (246, 200, 150), (255, 240, 200)], lum / 255), 0.85 * cold))
    return c


def lampmood(scene, c):
    """And to a thing lit by its own lamp, or the oak: very little."""
    if scene == "night":
        return (c[0] * 0.92, c[1] * 0.88, c[2] * 0.96)
    if scene == "naughty":
        return (min(255, c[0] * 0.94), c[1] * 0.70, c[2] * 0.62)
    return c


SCENES = ("first", "third", "twelfth", "night", "naughty", "xmas")
HUES = [(255, 56, 44), (255, 184, 40), (60, 214, 96), (70, 140, 255)]
NPH = 3
NUMC = [1, 14, 16, 22, 5, 9, 13, 19, 7, 4, 24, 8]                             # the doors whose number is a lamp of the common palette
NUMT = [6, 23, 12, 17, 3, 11, 20]
NUML = [15, 18, 21, 10, 2]
TODAY = dict(first=15, third=5, twelfth=22, night=9, naughty=5, xmas=24)

I0 = {}                                                                       # run name -> its first index


def num_frames(scene, doors, n=12):
    off = mood(scene, (250, 226, 178))
    out = []
    for f in range(n):
        w = 0.5 + 0.5 * cos(TAU * f / n)
        out.append([K.lerp((255, 150, 20), (255, 255, 214), w) if TODAY[scene] == d else off for d in doors])
    return out


GLOW = [(66, 26, 22), (108, 48, 26), (152, 78, 34), (200, 118, 48), (236, 160, 72), (253, 200, 110), (255, 230, 164), (255, 248, 216)]


def glow_frames(scene="first", n=16):
    out = []
    for f in range(n):
        w = 0.5 * sin(TAU * f / n) + 0.3 * sin(TAU * 3 * f / n + 1) + 0.2 * sin(TAU * 5 * f / n + 2)
        out.append([lampmood(scene, tuple(min(255, v * (0.955 + 0.055 * w * (1.5 - 0.1 * k))) for v in c)) for k, c in enumerate(GLOW)])
    return out


def paper_frames(scene="first", n=18):
    """0 a shadow; then three lamps by three tones."""
    lit = scene in ("night", "twelfth", "xmas")
    out = []
    for f in range(n):
        row = [(58, 22, 30) if scene == "night" else (74, 30, 34) if lit else mood(scene, (34, 62, 90))]
        for L in range(3):
            w = 0.6 * sin(TAU * (f / n + L / 3)) + 0.4 * sin(TAU * (3 * f / n + L * 0.21))
            for k, c in enumerate([(176, 88, 36), (240, 158, 60), (255, 220, 128)] if lit else [(52, 88, 118), (74, 116, 144), (108, 150, 172)]):
                b = 1 + (0.06 * w if lit else 0.02 * w)
                c = c if lit else mood(scene, c)
                out_c = tuple(min(255, v * b) for v in c)
                row.append(tuple(v * q for v, q in zip(out_c, (.93, .80, .74))) if scene == "twelfth" else out_c)
        out.append(row)
    return out


def glit_frames(scene="first", n=18):
    out = []
    for f in range(n):
        row = []
        for k in range(6):
            d = (f - k * 3) % n
            b = (1.0, 0.75, 0.35)[d] if d < 3 else 0.0
            base = mood(scene, [(204, 226, 244), (250, 252, 255), (146, 182, 220), (204, 226, 244), (255, 240, 200), (170, 200, 230)][k])
            row.append(K.lerp(base, [(255, 255, 255), (255, 210, 120), (255, 255, 255), (120, 255, 250), (255, 255, 255), (255, 170, 210)][k] if b < 1 else (255, 255, 255), b))
        out.append(row)
    return out


FUNC = dict(first="TWINKLE", third="SLO-GLO", twelfth="IN WAVES", night="SLOW FADE", naughty="SEQUENTIAL", xmas="CHASING")


def common_runs(t):
    t.zone = None
    for nm, n, fr, ms in (("glow", 8, glow_frames(), 90), ("paper", 10, paper_frames(), 110), ("num", len(NUMC), num_frames("first", NUMC), 70), ("glit", 6, glit_frames(), 90)):
        I0[nm] = t.run(nm, n, fr, ms, "lamp" if nm == "num" else "cycle")
    fr, ms = t.light_frames(HUES, NPH, FUNC["first"], 24, 0.22)
    I0["bulbs"] = t.run("bulbs", 4 * NPH * 2, fr, ms, "lamp")
    t.zone = "top"
    I0["numt"] = t.run("numt", len(NUMT), num_frames("first", NUMT), 70, "lamp")
    t.zone = "low"
    I0["numl"] = t.run("numl", len(NUML), num_frames("first", NUML), 70, "lamp")
    I0["twist"] = t.run("twist", 6, twist_frames(), 130)
    t.zone = None
    RUNR["twist"] = np.arange(I0["twist"], I0["twist"] + 6)
    g = I0["glow"]
    RUNR.update(glow=np.arange(g, g + 8), pool=np.arange(g + 1, g + 6), atticglow=np.arange(I0["paper"] + 1, I0["paper"] + 4), lamp=np.arange(g + 5, g + 8), warm=np.arange(g, g + 5), glit=np.arange(I0["glit"], I0["glit"] + 6))
    for d in range(1, 25):
        for q, nm in ((NUMC, "num"), (NUMT, "numt"), (NUML, "numl")):
            if d in q:
                RUNR["n%d" % d] = np.array([I0[nm] + q.index(d)])


def bulb(A, x, line, h, p, ang=90, r=2.2, glow=4.6):
    """A fairy light on any Art sheet: a core and a dithered glow."""
    a = math.radians(ang)
    U, V = A.X - x, A.Y - line * A_
    s, q = U * cos(a) + V * sin(a), -U * sin(a) + V * cos(a)
    d = np.hypot(np.where(s > 0, s / 1.7, s), q) - r
    i = I0["bulbs"] + ((h % 4) * NPH + p % NPH) * 2
    b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
    A.ix[(d < glow) & (d >= 0.4) & (np.clip(1 - d / max(glow, .1), 0, 1) ** 1.5 * 0.75 > b)] = i + 1
    A.ix[d < 0.4] = i
    A.touch |= d < 0.4


def swag(A, pts, n, seed=0, sag=5.0, wire="ink", green=False, r=2.2, glow=4.6):
    """A string of lights hung from point to point."""
    k = seed
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        w = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, 12)]
        A.put(cap(tr(w), 0.55), wire, 0)
        for j in range(n):
            u = (j + 0.5) / n
            bulb(A, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u) + 1.6, k, k, r=r, glow=glow)
            k += 1


# ================================================================================================ the card ==
def prt(P, sh, rp, v=0.5, key=True, out=1.0, slip=(1.1, 0.7), **kw):
    """Printed: the ink a hair off its key line, and bare paper showing where it missed."""
    if key:
        P.put(sh, "ink", 0, out)
    P.put(sh, "wall", 1.0)
    dx, dy = slip
    P.put(Sh(sh.box, lambda X_, Y_: np.maximum(sh.f(X_ - dx, Y_ - dy), sh.f(X_, Y_))), rp, v, **kw)


def snowcap(P, x0, x1, line, h=5.0, seed=1, drip=3.0, icicles=True, glint=True):
    """Glitter snow lying on an edge."""
    n = lambda X_: S.noise(X_, 0 * X_, 9, seed)                                # noqa: E731
    top = lambda X_: line * A_ - h * (0.55 + 0.6 * n(X_)) * np.sqrt(np.clip(np.minimum(X_ - x0, x1 - X_) / 5.0, 0, 1))      # noqa: E731
    bot = lambda X_: line * A_ + 1.0 + drip * S.noise(X_, 0 * X_ + 9, 5, seed + 3) ** 2                                     # noqa: E731
    sh = Sh((x0, line * A_ - h * 1.4, x1, line * A_ + drip + 2), lambda X_, Y_: np.maximum(np.maximum(top(X_) - Y_, Y_ - bot(X_)), np.maximum(x0 - X_, X_ - x1)))
    P.put(sh, "frost", lambda X_, Y_: 1.0 - 0.62 * np.clip((Y_ - top(X_)) / (h + drip) - 0.15, 0, 1), 1.0, dith=0.5)
    if icicles:
        rng = np.random.default_rng(seed)
        x = x0 + 3
        while x < x1 - 3:
            ln = rng.uniform(2.5, 7.5)
            if rng.random() < 0.55:
                y = line * A_ + 1
                P.put(poly([(x - 1.3, y), (x + 1.3, y), (x, y + ln)]), "frost", 0.85, 0.8)
            x += rng.uniform(4, 9)
    if glint:
        sparkle(P, x0, line - h / A_, x1, line + 1, int((x1 - x0) * 0.22), seed)


def sparkle(P, x0, l0, x1, l1, n, seed=1, on=("snow",)):
    """Glitter: single grains of a run, on snow only."""
    rng = np.random.default_rng(seed + 77)
    ok = set(int(ramp("snow")[k]) for k in (1, 2, 3))
    for _ in range(n):
        x, y = int(rng.uniform(x0, x1)) - P.x0, int(rng.uniform(l0, l1)) - P.y0
        if 0 <= x < P.w and 0 <= y < P.h and int(P.ix[y, x]) in ok:
            P.ix[y, x] = I0["glit"] + rng.integers(0, 6)


LX0, LX1, RX0, RX1 = 22, 86, 234, 298                                         # the two columns of doors
ROWS = [116, 168, 220, 272, 332, 384]
DH = 44
BAY = (110, 122, 210, 310)
DOORS = {11: (LX0, 116, "shut"), 1: (LX0, 168, "toy"), 16: (LX0, 220, "panel"), 5: (LX0, 272, "stable"), 13: (LX0, 332, "gift"), 7: (LX0, 384, "shop"),
         20: (RX0, 116, "curtain"), 14: (RX0, 168, "shut2"), 22: (RX0, 220, "arch"), 9: (RX0, 272, "panel2"), 19: (RX0, 332, "ice"), 4: (RX0, 384, "oven"),
         15: (17, 442, "low"), 18: (239, 442, "low2"), 6: (24, 64, "attic"), 23: (232, 64, "attic2")}


def number(P, n, cx, line, sc=2, ground="ink"):
    """Its number, in a run's colour, with a shadow."""
    s, r = str(n), "n%d" % n
    w = (len(s) * 6 - 1) * sc
    x, y = int(cx - w / 2), int(line)
    m = E.scale_mask(E.text_mask(s, E.F5), sc, sc)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2)):
        j, i = y + dy - P.y0, x + dx - P.x0
        v = P.ix[j:j + m.shape[0], i:i + m.shape[1]]
        v[m[:v.shape[0], :v.shape[1]]] = ramp(ground)[0]
    P.text(x, y, s, r, 0, E.F5, sc, sc)


def perf(P, n, x0, l0, x1, l1):
    """The perforations round a door: they light with its number."""
    c = int(ramp("n%d" % n)[0])
    for x in range(x0 - 2, x1 + 2):
        if (x - x0) % 4 < 2:
            P.ix[l0 - 2, x] = P.ix[l1 + 1, x] = c
    for y in range(l0 - 2, l1 + 2):
        if (y - l0) % 3 < 2:
            P.ix[y, x0 - 2] = P.ix[y, x1 + 1] = c


def shutdoor(P, n):
    x, y, st = DOORS[n]
    w, h = 64, DH
    u, v = x + w / 2, y * A_
    H = h * A_
    P.put(lb(x - 3, y - 2, x + w + 3, y + h + 2), "ink", 0)
    P.at(x, y)
    B = lambda a, b, c, d, r=0.0: box(a, b, c, d, r)                           # noqa: E731
    if st in ("shut", "shut2"):                                               # two leaves, louvred, a heart cut in each
        rp = "brick" if st == "shut" else "fir"
        P.put(B(0, 0, w, H), "ink", 0)
        for k in (0, 1):
            a = 1 + k * 32
            prt(P, B(a, 1, a + 30, H - 1), rp, 0.62, key=False)
            for j in range(6):
                yy = 23 + j * 4.6
                P.put(B(a + 5, yy, a + 25, yy + 1.8), rp, 0.22)
                P.put(B(a + 5, yy + 1.8, a + 25, yy + 2.8), rp, 1.0)
        for a in (6, 58):
            P.put(cap([(a, 9), (a, 13)], 1.4), "ochre", 0.6, 0.8)
    elif st == "toy":                                                         # gingerbread and icing
        prt(P, B(0, 0, w, H), "ochre", 0.10, key=False)
        for k in range(11):
            for yy in (3, H - 3):
                P.put(ell(2 + 6 * k, yy, 3.4, 3.0), "wall", 1.0, 0.6)
        for s in (-1, 1):
            a = 32 + 19 * s
            P.put(blob((a, 48), (a - 9, 37), (a - 7, 30), (a - 2, 31), (a, 34), (a + 2, 31), (a + 7, 30), (a + 9, 37)), "brick", 0.65, 1.2, lit=.4, fall=4)
            P.put(cap(curve([(a - 6, 36), (a, 43), (a + 6, 36)], 4, False), .8), "wall", 1.0)
        P.put(cap([(32, 24), (32, H - 6)], 1.0), "wall", 1.0)
        for k in range(4):
            P.put(ell(32, 27 + 6 * k, 2.4), ("brick", "fir")[k % 2], 0.7, 0.6, lit=.5, fall=2)
    elif st in ("panel", "panel2", "arch"):
        rp = dict(panel="ochre", panel2="brick", arch="brick")[st]
        prt(P, B(0, 0, w, H), rp, 0.52, key=False)
        for a, b, c, d in ((5, 24, 29, H - 4), (35, 24, 59, H - 4), (5, 4, 18, 20), (46, 4, 59, 20)):
            P.put(B(a, b, c, d), rp, 0.12)
            P.put(B(a + 1.5, b + 1.8, c, d), rp, 1.0)
            P.put(B(a + 1.5, b + 1.5, c - 1.4, d - 1.4), rp, 0.55)
        P.put(ell(55, 34, 2.2), "ochre", 0.95, 1.0)
        if st == "arch":
            P.put(ell(32, 38, 9.5), "ink", 0)
            for k in range(14):
                a = TAU * k / 14
                P.put(ell(32 + 7 * cos(a), 38 + 7 * sin(a), 3.1), "fir", 0.35 + 0.6 * (k % 2), 0)
            for k in range(5):
                a = TAU * k / 5 + 0.6
                P.put(ell(32 + 7.4 * cos(a), 38 + 7.4 * sin(a), 1.4), "brick", 0.9)
            P.put(blob((32, 46), (27, 43), (26, 48), (32, 47), (38, 48), (37, 43)), "brick", 0.8, 0.8)
    elif st == "stable":                                                      # planks, strap hinges, a horseshoe of holly
        for k in range(8):
            P.put(B(k * 8, 0, k * 8 + 8, H), "fir", 0.55 + 0.12 * (k % 3 - 1))
            P.put(B(k * 8, 0, k * 8 + 0.9, H), "fir", 0.0)
        for yy in (9, 43):
            P.put(cap([(1, yy), (30, yy)], 1.6), "ink", 0)
            P.put(ell(31, yy, 3), "ink", 0)
            P.put(ell(4, yy, 0.9), "snow", 0.6)
        P.put(B(0, 28, w, 29.2), "fir", 0.0)
        P.put(ell(56, 34, 2.4), "ochre", 0.9, 1.0)
    elif st == "gift":                                                        # wrapped, with a bow on it
        prt(P, B(0, 0, w, H), "ochre", 0.95, key=False)
        for a in range(4):
            for b in range(4):
                P.put(ell(6 + a * 17.5, 6 + b * 14 + (a % 2) * 5, 2.0), "brick", 0.55)
        P.put(B(27, 0, 37, H), "brick", 0.62)
        P.put(B(0, 31, w, 40), "brick", 0.62)
        for s in (-1, 1):
            P.put(blob((32, 33), (32 + 6 * s, 23), (32 + 17 * s, 24), (32 + 17 * s, 35), (32 + 6 * s, 37)), "brick", 0.72, 1.0, lit=0.4, fall=4)
            P.put(blob((32, 36), (32 + 8 * s, 40), (32 + 11 * s, 50), (32 + 5 * s, 48)), "brick", 0.45, 1.0)
        P.put(ell(32, 34, 3.6), "brick", 0.8, 1.0)
    elif st == "shop":                                                        # a shop: a blind drawn down, OS8088 TOYS
        prt(P, B(0, 0, w, H), "teal", 0.30, key=False)
        P.put(B(4, 25, 60, H - 4), "wall", 0.72, 1.0)
        for k in range(6):
            P.put(B(4, 29 + k * 4, 60, 30 + k * 4), "wall", 0.35)
        P.text(x + 32, y + 27, "TOYS", "brick", 1, E.F5, centre=True)
        for k in range(8):
            P.put(ell(4 + k * 8, 22, 4.4, 4.0), "brick" if k % 2 else "wall", 0.7 if k % 2 else 1.0, 0.7)
        P.put(B(0, 0, w, 21), "teal", 0.30)
    elif st == "curtain":                                                     # a window, curtains drawn
        P.put(B(0, 0, w, H), "wall", 0.95)
        P.put(B(4, 4, 60, H - 4), "teal", 0.2, 0.8)
        for s in (0, 1):
            f = lambda X_, Y_: 0.5 + 0.42 * np.sin(X_ * 1.15 + 0.7 * np.sin(Y_ * 0.1))      # noqa: E731
            P.put(B(4 + 28 * s, 4, 32 + 28 * s, H - 4), "brick", f)
        P.put(B(4, 4, 60, 8), "ochre", 0.6)
        for k in range(10):
            P.put(ell(7 + 5.6 * k, 9, 2.6, 2.2), "ochre", 0.9, 0.5)
        P.put(B(31.2, 4, 32.8, H - 4), "ink", 0)
    elif st == "ice":                                                         # frosted: somebody inside likes it cold
        prt(P, B(0, 0, w, H), "snow", 0.42, key=False)
        for k in range(3):
            for j in range(2):
                a, b = 4 + k * 19.4, 23 + j * 14
                P.put(B(a, b, a + 17, b + 12), "snow", lambda X_, Y_: 0.5 + 0.7 * (np.hypot((X_ - 32) / 34, (Y_ - 28) / 28) - 0.4), dith=0.9)
                P.put(B(a, b, a + 17, b + 1), "snow", 0)
        for k in range(9):
            P.put(poly([(3 + 7 * k, 0), (9 + 7 * k, 0), (6 + 7 * k, 5 + 5 * ((k * 5) % 3))]), "snow", 1.0)
    elif st == "oven":                                                        # an iron oven door
        prt(P, B(0, 0, w, H), "brick", 0.30, key=False)
        P.put(B(4, 22, 60, H - 4, 3), "ink", 0, 1.0)
        P.put(B(5.5, 23.5, 59, H - 5, 3), "teal", 0.2)
        for k in range(5):
            P.put(cap([(14 + 9 * k, 30), (14 + 9 * k, 42)], 1.5), "ochre", 0.75, 0.7)
        P.put(cap([(18, 26), (46, 26)], 1.3), "snow", 0.7, 0.8)
    elif st in ("low", "low2"):                                               # half doors in the wall, at mouse height
        rp = "fir" if st == "low" else "ochre"
        P.put(B(0, 0, w, H), "brick", 0.25)
        P.put(B(3, 3, 61, H, 0) if st == "low2" else ell(32, 34, 29, 32) & B(0, 0, w, H), "ink", 0)
        q = B(5, 5, 59, H) if st == "low2" else ell(32, 35, 26.5, 30) & B(0, 0, w, H)
        prt(P, q, rp, 0.5, key=False)
        for k in range(1, 7):
            P.put(B(5 + k * 8, 4, 5.9 + k * 8, H) & q, rp, 0.0)
        for yy in (30, 45):
            P.put(cap([(7, yy), (24, yy)], 1.5), "ink", 0)
        P.put(ell(52, 36, 2.3), "ochre" if st == "low" else "snow", 0.9, 1.0)
    elif st in ("attic", "attic2"):
        rp = "teal" if st == "attic" else "fir"
        P.put(B(0, 0, w, H), "wall", 0.9)
        prt(P, B(3, 3, 61, H - 2), rp, 0.35, key=False)
        for k in (0, 1):
            a = 5 + 28 * k
            P.put(B(a, 24, a + 26, H - 5), rp, 0.0)
            P.put(B(a + 1.4, 25.4, a + 25, H - 6), rp, 0.72)
            P.put(cap([(a + 3, 27), (a + 23, H - 8)], 0.9), rp, 0.1)
            P.put(cap([(a + 23, 27), (a + 3, H - 8)], 0.9), rp, 0.1)
    P.at(0, 0)
    number(P, n, u, y + 3)
    perf(P, n, x, y, x + w, y + h)


def sill(P, x0, x1, line, seed):
    """A ledge the ball lands on: stone, thick, with snow on it."""
    P.put(lb(x0 + 2, line + 4, x1 + 3, line + 9), "teal", 0.0)                  # its shadow on the wall
    P.put(lb(x0, line, x1, line + 5), "card", 0.62, 1.0, lit=0.5, fall=3)
    for x in (x0 + 8, x1 - 8):
        P.put(lp((x - 4, line + 5), (x + 4, line + 5), (x + 2, line + 9), (x - 2, line + 9)), "card", 0.3, 0.9)
    snowcap(P, x0 - 1, x1 + 1, line, 5.5, seed)


def wallwork(P):
    """The house front: teal, a brick picked out here and there, darker toward the edges."""
    m = (P.Y / A_ >= 108) & (P.Y / A_ < 440)
    l_ = P.Y / A_
    vig = 0.46 - 0.10 * np.clip(np.abs(P.X - 160) / 150, 0, 1) ** 2
    P.pix(m, "teal", vig, 0.0)
    row = np.floor(l_ / 6)
    col = np.floor((P.X + 7 * (row % 2)) / 14)
    h = S.hash2(col, row, 4)
    fx, fy = (P.X + 7 * (row % 2)) % 14, l_ % 6
    edge = (fy >= 5) | (fx < 1)
    clump = S.noise(P.X, P.Y, 38, 9) > 0.50
    P.pix(m & (h > 0.86) & ~edge, "teal", 0.72)
    P.pix(m & (h < 0.13) & ~edge, "teal", 0.12)
    P.pix(m & edge & clump, "teal", 0.10)
    P.pix(m & (fy < 1) & clump & (h > 0.5) & ~edge, "teal", 0.75)


def sky(P):
    m = P.Y / A_ < 112
    P.pix(m, "sky", np.clip((P.Y / A_ - 8) / 78, 0, 1) * 0.98, 0.9)
    rng = np.random.default_rng(12)
    for _ in range(26):
        x, y = rng.uniform(18, 302), rng.uniform(14, 52)
        P.dot(x, y * A_, "moon", int(rng.integers(0, 3)))


def gable(P, cx, apex, foot, half_, rp="brick"):
    """A roof end: the wall with an attic door in it, tiles down either side, a thick fall of snow."""
    P.put(lp((cx, apex + 5), (cx + half_ - 5, foot), (cx + half_ - 7, 114), (cx - half_ + 7, 114), (cx - half_ + 5, foot)), "teal", 0.40, 1.0)
    for j in range(6):
        P.put(lp((cx - 6 - 5 * j, apex + 17 + 8 * j), (cx + 6 + 5 * j, apex + 17 + 8 * j), (cx + 6 + 5 * j, apex + 17.8 + 8 * j), (cx - 6 - 5 * j, apex + 17.8 + 8 * j)), "teal", 0.1)
    P.put(ell(cx, (apex + 24) * A_, 7.5), "wall", 0.95, 1.1, lit=.4, fall=2)      # a round window of paper
    P.put(ell(cx, (apex + 24) * A_, 5.4), "ink", 0)
    P.put(ell(cx, (apex + 24) * A_, 5.2), "atticglow", lambda X_, Y_: 1.0 - .8 * np.hypot(X_ - cx, Y_ - (apex + 24) * A_) / 5.2, dith=.5)
    P.put(cap([(cx, (apex + 24) * A_ - 5), (cx, (apex + 24) * A_ + 5)], .5), "wall", .95); P.put(cap([(cx - 5, (apex + 24) * A_), (cx + 5, (apex + 24) * A_)], .5), "wall", .95)
    ln = math.hypot(half_, (foot - apex) * A_)
    for s in (-1, 1):
        a, b = (cx, apex * A_), (cx + s * half_, foot * A_)
        n = (s * (foot - apex) * A_ / ln, -half_ / ln)                         # outward
        P.put(poly([a, b, (b[0] - n[0] * 7, b[1] - n[1] * 7 + 2), (a[0], a[1] + 11)]), "brick", 0.45, 1.0)
        for k in range(1, 12):                                                # tiles
            u = k / 12
            q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            P.put(cap([q, (q[0] - n[0] * 6, q[1] - n[1] * 6)], 0.55), "brick", 0.0)
        w = strand([(a[0] - s * 1, a[1] - 2), (a[0] + (b[0] - a[0]) * .33, a[1] + (b[1] - a[1]) * .33 - 3.0), (a[0] + (b[0] - a[0]) * .7, a[1] + (b[1] - a[1]) * .7 - 2.5), (b[0] + s * 1, b[1] - 1)], 4.2, 5.4)
        P.put(w, "frost", 0.80, 1.1, lit=0.34, fall=5, dith=0.4)
    P.put(ell(cx, apex * A_ - 1, 6.0, 5.0), "frost", 0.95, 1.0, lit=0.2)
    sparkle(P, cx - half_, apex - 6, cx + half_, foot + 6, 260, int(cx))


def hood(P, x0, x1, line, h, n, rp="brick"):
    """A striped awning."""
    w = (x1 - x0) / n
    P.put(lb(x0, line, x1, line + h - 2), "ink", 0, 1.0)
    for k in range(n):
        q, v = (rp, 0.62) if k % 2 == 0 else ("wall", 0.95)
        P.put(lb(x0 + k * w, line, x0 + (k + 1) * w, line + h - 3), q, v)
        P.put(ell(x0 + (k + 0.5) * w, (line + h - 3) * A_, w / 2, 3.4), q, v, 0.8)
        P.put(lb(x0 + k * w + 0.4, line, x0 + (k + 1) * w - 0.4, line + h - 4), q, v)
    P.put(lb(x0, line, x1, line + 1), "wall", 1.0)


# ============================================================================ the windows of oiled paper ==
LAMPS = [(140, 134), (190, 188), (184, 262)]
STAIR = [((164, 172), (201, 220), 8), ((150, 224), (120, 264), 7), ((124, 266), (152, 304), 7)]       # flights: from, to, steps


def glassmask(P):
    """Where the paper is, between the glazing bars."""
    l_ = P.Y / A_
    x0, y0, x1, y1 = BAY
    m = (P.X > x0) & (P.X < x1) & (l_ > y0) & (l_ < y1)
    m &= np.hypot((P.X - 160) / 50, np.minimum(0, (l_ - 140) / 18)) < 1         # the head of it is an arch
    for x in (135, 185):
        m &= np.abs(P.X - x) > 1
    for y in (178, 229):
        m &= np.abs(l_ - y) > 0.8
    return m


def paper_ix(X_, l_, dith):
    """Which colour of the run the paper has there: the lamp of its storey, by how near it is."""
    f = np.where(l_ < 176, 0, np.where(l_ < 227, 1, 2))
    lx, ly = np.array([p[0] for p in LAMPS])[f], np.array([p[1] for p in LAMPS])[f]
    d = np.hypot(X_ - lx, (l_ - ly) * A_)
    v = np.clip(2.35 - d / 23.0, 0, 2) + (dith - 0.5) * 0.9
    return I0["paper"] + 1 + f * 3 + np.clip(np.floor(v + 0.5), 0, 2).astype(int)


def sil_people(Q):
    """The household, as shadows. Lines are floors: 172, 224, 306."""
    F = lambda sh: Q.put(sh, "ink", 0)                                          # noqa: E731
    # tea is being poured
    Q.at(124, 172)
    F(blob((-3, -27), (3, -27), (5, -22), (3, -16), (8, -7), (11, 0), (-10, 0), (-7, -8), (-3, -16), (-5, -22)))          # bodice, waist, skirt
    F(cap([(-.5, -28), (0, -31)], 1.6)); F(ell(.6, -34, 4.0, 4.4)); F(poly([(4, -35.5), (6.6, -33), (4, -32)])); F(ell(-3.6, -37.5, 2.8)); F(ell(-.5, -37, 4, 2.6))
    F(strand([(2, -25), (6, -20), (12, -25), (15, -28)], 1.7, 1.0))
    F(ell(18.5, -28, 3.6, 3.0)); F(cap([(15.5, -30), (14.2, -27), (16, -25)], .7)); F(strand([(21, -28), (24, -30.5), (26, -30)], 1.1, .6)); F(ell(18.5, -31.8, 1))
    F(cap([(26.4, -29.4), (26.4, -18)], 0.5))
    Q.at(148, 172)                                                             # the table, the cup, a cake
    F(cap([(-8, -14.5), (8, -14.5)], 1.0)); F(poly([(-8, -14), (8, -14), (7, -9), (5, -11), (2, -8.5), (-1, -11), (-4, -8.5), (-7, -10)])); F(cap([(0, -14), (0, -1)], 1.1)); F(cap([(-4, 0), (4, 0)], .9))
    F(blob((1.5, -19), (6.5, -19), (6.5, -15), (1.5, -15))); F(ell(4, -20, 1)); F(poly([(-4, -17.5), (0, -17.5), (-1, -15), (-3, -15)]))
    # a child who should be in bed, and somebody who never is
    Q.at(180, 224, 1, 0, True)
    F(blob((-3, -20), (3, -20), (5, -10), (8, 0), (-7, 0), (-5, -10))); F(ell(0, -24, 4.4, 4.6)); F(poly([(4, -25), (6, -23.4), (4, -22.4)]))
    F(strand([(3, -28), (-3, -31), (-7, -28), (-8, -22)], 2.8, .7)); F(ell(-8.2, -21, 1.6))
    F(strand([(1, -18), (5, -15), (9.5, -18)], 1.5, 1.0)); F(cap([(11, -18), (11, -24)], 0.9)); F(cap([(8.5, -17.5), (13.5, -17.5)], 0.7))
    F(poly([(11, -30), (12.2, -26), (11, -24.6), (9.8, -26)]))
    Q.at(157, 224)
    sitcat(Q, F, 0.95)
    # the household round the tree
    Q.at(189, 306)
    for k in range(5):
        w, y = 6 + 3.6 * k, -58 + 11 * k
        F(poly([(0, y - 14), (w * .5, y - 2), (w, y + 3.5), (w * .35, y + 1.5), (0, y + 4), (-w * .35, y + 1.5), (-w, y + 3.5), (-w * .5, y - 2)]))
    F(box(-2, -12, 2, -6)); F(poly([(-6, -8), (6, -8), (4.6, 0), (-4.6, 0)]))
    Q.at(169, 306)                                                             # up a pair of steps: the star
    for a, b in ((-8, 1.4), (6, 0)):
        F(cap([(a, 0), (b - .6, -31)], .8))
    for k in range(4):
        F(cap([(-7 + 2.0 * k, -5 - 7 * k), (5 - 1.4 * k, -5 - 7 * k)], .55))
    F(box(-3, -32, 4, -30.4))
    for a in (-1.4, 2.4):
        F(cap([(a, -39), (a, -33)], 1.1)); F(cap([(a, -32.6), (a + 1.6, -32.6)], .8))
    F(blob((-2.6, -50), (3, -50), (5.4, -37.6), (-4.8, -37.6))); F(ell(.6, -54.6, 3.7, 3.9)); F(poly([(3.4, -55.6), (5.8, -54), (3.4, -53)]))
    F(strand([(-2, -57), (-5.4, -56), (-6.4, -51)], 1.4, .6)); F(strand([(2, -49), (7, -55), (11.6, -63)], 1.5, .9)); F(strand([(-2, -48), (-6, -45), (-7, -41)], 1.4, .8))
    for a in np.arange(0, TAU, TAU / 5):
        F(poly([(13.6 + 5 * sin(a), -67 - 5 * cos(a)), (13.6 + 1.9 * sin(a + .6), -67 - 1.9 * cos(a + .6)), (13.6 + 1.9 * sin(a - .6), -67 - 1.9 * cos(a - .6))]))
    Q.at(151, 306)                                                             # he has hold of the steps
    F(blob((-4.6, -30), (3.6, -30), (5, -22), (4.4, -13), (-5, -13), (-6, -22)))
    for q in (-2.6, 2.0):
        F(strand([(q, -14), (q - .2, -7), (q + .2, -1)], 2.3, 1.5)); F(cap([(q + .2, -.8), (q + 2.6, -.6)], 1.1))
    F(ell(.6, -35, 4.0, 4.3)); F(poly([(3.6, -36.4), (6.6, -34.4), (3.6, -33.4)])); F(blob((-3.4, -36), (-3, -40), (1, -40.4), (4, -38.4), (0, -37.4)))
    F(strand([(2.6, -28), (7, -25), (12, -27)], 1.7, 1.1))
    Q.at(0, 0)


def sitcat(Q, F, s=1.0):
    """A cat sitting, as a shadow: ears, neck, haunch, tail."""
    z = lambda *p: blob(*[(a * s, b * s) for a, b in p])                        # noqa: E731
    F(z((0, -14), (4, -13), (4.6, -6), (5, 0), (-7, 0), (-9.5, -4), (-8, -9), (-4, -12)))
    F(ell(3 * s, -16.5 * s, 4.2 * s, 3.8 * s))
    for a in (-1, 3.6):
        F(poly([((a + .2) * s, -18.5 * s), ((a + 1) * s, -23.5 * s), ((a + 3.8) * s, -19 * s)]))
    F(strand([(-8 * s, -1.4 * s), (-13 * s, -1.4 * s), (-15 * s, -6 * s), (-13 * s, -10 * s)], 1.5 * s, 0.9 * s))


def bay(P):
    """The great stair window. The house is hollow, and here one sees it."""
    x0, y0, x1, y1 = BAY
    P.put(lb(x0 - 7, 140, x1 + 11, y1 + 8), "teal", 0.0)
    fr = Sh((x0 - 8, 112 * A_, x1 + 8, (y1 + 4) * A_), lambda X_, Y_: np.maximum(np.where(Y_ < 140 * A_, (np.hypot((X_ - 160) / 56, (Y_ - 140 * A_) / 27.0) - 1) * 40, np.abs(X_ - 160) - 56), Y_ - (y1 + 4) * A_))
    P.put(fr, "wall", 0.82, 1.2, lit=0.45, fall=4)
    P.put(Sh(fr.box, lambda X_, Y_: fr.f(X_, Y_) + 2.6), "brick", 0.55)
    P.put(Sh(fr.box, lambda X_, Y_: fr.f(X_, Y_) + 4.4), "wall", 0.98)
    g = glassmask(P)
    l_ = P.Y / A_
    Q = Art(0, 0, 320, 640)
    F = lambda sh: Q.put(sh, "ink", 0)                                          # noqa: E731
    sil_people(Q)
    F(lb(108, 172, 165, 175)); F(lb(148, 224, 212, 227)); F(lb(108, 264, 126, 267)); F(lb(108, 306, 212, 312))
    for (ax, ay), (bx, by), n in STAIR:                                        # steps, a string under them, banisters
        dx, dy = (bx - ax) / n, (by - ay) / n
        F(lp((ax, ay + 1), (bx, by + 1), (bx, by + 6.5), (ax, ay + 6.5)))
        for k in range(n):
            xa, xb = sorted((ax + dx * k, ax + dx * (k + 1)))
            F(lb(xa, ay + dy * (k + 0.55), xb, ay + dy * (k + 1.0) + 3.5))
            F(lb((xa + xb) / 2 - .5, ay + dy * (k + .5) - 11, (xa + xb) / 2 + .5, ay + dy * (k + 1)))
        F(cap(tr([(ax, ay - 11), (bx, by - 11)]), 1.0))
        F(cap(tr([(bx, by - 12), (bx, by)]), 1.3)); F(ell(bx, (by - 14) * A_, 2))
    for k in range(9):                                                         # a paper chain
        c = (114 + 6 * k, (131 + 3.5 * sin(pi * (k % 4.5) / 4.5)) * A_)
        F(ell(*c, 2.3) - ell(*c, 1.2))
    s = Q.ix > 0
    P.ix[g] = paper_ix(P.X, l_, S.bayer(P.X.shape))[g]
    P.ix[g & s] = I0["paper"]
    P.glass, P.people = g, s
    snowcap(P, 118, 202, 118, 6.0, 31, icicles=False)
    P.put(lb(x0 - 8, 311, x1 + 8, 315), "wall", 0.72, 1.0, lit=.4, fall=2)       # flat: the ball rolls over the window
    snowcap(P, x0 - 6, x1 + 6, 312, 3.0, 33, 1.0, icicles=False)


# ================================================================================================== the oak ==
def oakframe(P):
    """The carved frame: a bead, a sunk band with holly cut in it, leaf after leaf, and a rope along the inner edge."""
    X_, l_ = P.X, P.Y / A_
    side = np.minimum(X_, 320 - X_)
    m = (side < 14) | (l_ < 12)
    horiz = l_ * A_ < side
    s = np.where(horiz, X_, P.Y)                                               # along the wood
    u = np.where(horiz, l_ * A_, side)                                         # and across it
    flip = np.where(horiz | (X_ < 160), 1.0, -1.0)
    grain = S.fnoise(np.where(horiz, s * .10, u * 1.8 + 40 * (X_ > 160)), np.where(horiz, u * 1.8, s * 0.10), 3.2, 7) - 0.5
    v = 0.20 + 0.42 * grain
    v = np.where(u < 3.2, .56 - .13 * (u - 1.0) * flip + .3 * grain, v)
    v = np.where((u >= 3.2) & (u < 4.2), .02, v)
    rope = (s / 5.0 + (u - 12) * .22 * flip) % 1
    v = np.where(u >= 10.6, .30 + .55 * np.sin(rope * pi) - .5 * (rope < .16), v)
    v = np.where((u >= 9.8) & (u < 10.6), .02, v)
    P.pix(m, "oak", np.clip(v, 0, 1), 0.35)
    P.oak = m
    for x, sg in ((7.0, 1), (313.0, -1)):
        for k in range(22):
            y = 30 + 30 * k
            P.at(x, y, 1.0, 0, sg < 0)
            for d, b in ((-1, 0), (1, 15 / A_ * 1.0)):
                old = P.sub(0, b * A_, 90 - 24 * d)
                P.put(blob((-1, 0), (3, -2.6), (4.6, -1.8), (6.6, -3.2), (8.4, -1.8), (10.2, -2.4), (13.5, 0), (10.2, 2.4), (8.4, 1.8), (6.6, 3.2), (4.6, 1.8), (3, 2.6), n=3), "oak", .55, .9, line="ink", lit=.55, fall=3)
                P.put(cap([(1, 0), (11, 0)], .4), "oak", .15)
                P.o = old
            P.put(ell(0, 13.6, 1.9), "oak", .85, .7, lit=.7, fall=2); P.put(ell(0, 28.6, 1.9), "oak", .85, .7, lit=.7, fall=2)
    P.at(0, 0)
    P.pix(((side >= 13.5) & (side < 14.5) & (l_ > 11)) | ((l_ >= 11.4) & (l_ < 12.4) & (side > 13)), "ink", 0)
    dd = np.minimum(np.where(X_ < 160, side - 14.5, 99), (l_ - 12) * 1.2)
    P.pix(~m & (dd >= 0) & (dd < 5) & (S.bayer(X_.shape) > dd / 5.0), "ink", 0)


def firebough(P, x0, x1, line, seed=1, sag=6, thick=6.0):
    """Fir laid along the top of the frame."""
    rng = np.random.default_rng(seed)
    for _ in range(int((x1 - x0) * 1.5)):
        u = rng.random()
        x = x0 + (x1 - x0) * u
        y = line + sag * 4 * u * (1 - u) + rng.normal(0, thick * 0.35)
        a = rng.uniform(-0.6, 0.6) + (pi if rng.random() < 0.5 else 0)
        ln = rng.uniform(5, 9)
        q = (x + ln * cos(a), y + ln * 0.5 * sin(a) + 2.2)
        P.put(strand([(x, y * A_), ((x + q[0]) / 2, (y + q[1]) / 2 * A_ - 0.8), (q[0], q[1] * A_)], 1.3, 0.5), "moss", float(rng.choice([0.25, 0.25, 0.5, 0.5, 0.75])))
    for k in range(int((x1 - x0) / 26)):
        x = x0 + 13 + 26 * k + rng.uniform(-4, 4)
        u = (x - x0) / (x1 - x0)
        y = line + sag * 4 * u * (1 - u) + 1
        for a in (0, 2.1, 4.2):
            P.put(ell(x + 2 * cos(a), y * A_ + 2 * sin(a), 1.7), "red", 0.75, 0.7, lit=0.5, fall=1.5)


# ================================================================================================== roof, street ==
def chimney(P, x0, x1, top, foot, n):
    P.put(lb(x0, top, x1, foot), "brick", 0.40, 1.0)
    for r in range(int((foot - top) / 5) + 1):
        y = top + r * 5
        P.put(lb(x0, y, x1, y + 0.9), "brick", 0.05)
        for k in range(4):
            x = x0 + (k + 0.5 * (r % 2)) * 8
            if x < x1:
                P.put(lb(x, y, x + 0.9, y + 5), "brick", 0.05)
            if S.hash2(k, r, n) > 0.7:
                P.put(lb(x + 1, y + 1, min(x1, x + 8), y + 5), "brick", 0.72)
    P.put(lb(x0 - 3, top - 3, x1 + 3, top + 2), "wall", 0.4, 1.0, lit=0.4, fall=3)
    for x in ((x0 + x1) / 2 - 6, (x0 + x1) / 2 + 6):
        P.put(lb(x - 3, top - 11, x + 3, top - 4), "ochre", 0.35, 0.9, lit=0.4, fall=3)
    snowcap(P, x0 - 3, x1 + 3, top - 3, 5, n)
    a, b = (x0 + x1) / 2 - 9, top + 3
    P.put(lb(a - 1, b - 1, a + 19, b + 17), "ink", 0)
    prt(P, lb(a, b, a + 18, b + 16), "fir", 0.45, key=False)
    number(P, n, a + 9.5, b + 3, 1)
    perf(P, n, int(a), int(b), int(a) + 18, int(b) + 16)


def reindeer(A, look=0, blink=False, nose=False):
    """Standing on the ridge, facing you. About 40 units tall from the hoof."""
    for s in (-1, 1):
        A.put(strand([(4 * s, -30), (9 * s, -37), (8 * s, -45)], 1.2, 0.8), "deer", 0.95, 0.9)
        A.put(strand([(9 * s, -37), (14 * s, -41)], 0.9, 0.6), "deer", 0.95, 0.8)
        A.put(strand([(6 * s, -33), (12 * s, -35)], 0.8, 0.6), "deer", 0.95, 0.7)
    for x in (-6, -2.4, 2.4, 6):
        A.put(taper((x, -8), (x, 0), 1.8, 1.3), "deer", 0.35, 1.0)
        A.put(ell(x, 0, 1.8, 1.2), "ink", 0)
    A.put(blob((-8, -16), (0, -20), (8, -16), (9, -8), (5, -5), (-5, -5), (-9, -8)), "deer", 0.45, 1.1, lit=0.4)
    A.put(blob((-4, -15), (0, -18), (4, -15), (3, -7), (-3, -7)), "deer", 0.95)
    for s in (-1, 1):
        A.put(blob((4 * s, -27), (11 * s, -30), (12 * s, -27), (6 * s, -23)), "deer", 0.4, 1.0)
        A.put(blob((6 * s, -27), (10 * s, -28.5), (7 * s, -25)), "deer", 1.0)
    A.put(blob((-6, -28), (0, -31), (6, -28), (5, -20), (3, -14), (-3, -14), (-5, -20)), "deer", 0.62, 1.1, lit=0.35)
    A.put(ell(0, -16, 4.6, 3.8), "deer", 1.0, 0.8)
    A.put(ell(0, -17.6, 2.6, 2.0), "brick", 0.9 if nose else 0.7, 0.7, lit=0.5, fall=2)
    for s in (-1, 1):
        if blink:
            A.put(cap([(3.2 * s - 1.4, -23), (3.2 * s + 1.4, -23)], .6), "ink", 0)
        else:
            A.put(ell(3.2 * s, -23.5, 2.1, 2.5), "wall", 1.0, 0.6)
            A.put(ell(3.2 * s + look, -23.0, 1.2, 1.6), "ink", 0)
    A.put(cap([(-7, -11), (0, -9), (7, -11)], 1.2), "brick", 0.6, 0.7)
    A.put(ell(0, -7.6, 1.7), "ochre", 1.0, 0.8)


def sleigh(P):
    """Parked on the ridge, full; door 3 is on the biggest parcel."""
    P.at(190, 47)
    P.put(blob((-22, -26), (-14, -38), (2, -42), (15, -36), (18, -20), (6, -12), (-16, -12)), "brick", 0.42, 1.2, lit=0.35, fall=9)
    for k, (x, y, w, h, rp, v) in enumerate(((-21, -40, 10, 10, "ochre", .9), (8, -47, 11, 12, "teal", .8))):
        P.put(box(x, y, x + w, y + h), rp, v, 1.0, lit=0.3, fall=4)
        P.put(box(x + w / 2 - 1, y, x + w / 2 + 1, y + h), "wall" if k else "brick", 0.9)
    P.at(0, 0)
    P.put(lb(180, 10, 195, 25), "ink", 0, 1.0)
    prt(P, lb(180, 10, 195, 25), "wall", 0.6, key=False)
    number(P, 3, 188, 14, 1)
    perf(P, 3, 182, 12, 193, 23)
    P.at(190, 47)
    P.put(blob((-30, -22), (-24, -14), (18, -14), (28, -30), (31, -26), (24, -4), (-22, -4), (-31, -12)), "brick", 0.68, 1.2, lit=0.4, fall=6)
    P.put(cap([(-22, -9), (21, -9)], 0.8), "ochre", 1.0)
    P.put(cap(curve([(-30, 0), (0, 1), (24, 0), (34, -5), (33, -11)], 5, False), 1.3), "ochre", 0.9, 0.9)
    for x in (-18, 14):
        P.put(cap([(x, -4), (x, 0)], 1.1), "ochre", 0.6, 0.6)
    P.at(0, 0)


def theatre(P):
    """Display 1 is the stage of a puppet theatre in a long dormer: boards, footlights, crimson curtains tied back."""
    P.put(lb(86, 53, 234, 116), "teal", 0.05, 1.2)
    P.put(lb(88, 47, 232, 113), "ochre", 0.45, 1.0, lit=0.4, fall=3)
    P.put(lb(94, 52, 226, 107), "black", 0)
    P.put(lb(92, 106, 228, 112), "ochre", 0.35, 0.8, lit=.4, fall=2)
    for s in (0, 1):                                                          # pilasters, barley-sugar
        x = 91 if not s else 229
        for k in range(12):
            y = 58 + k * 4.4
            P.put(lb(x - 2.6, y, x + 2.6, y + 3.8, 1.5), "ochre", 0.95 if k % 2 else 0.5)
    for s in (-1, 1):                                                         # the curtains, over the ends of the glass
        c = 160 + 66 * s
        w = lambda X_, Y_: 0.52 + 0.45 * np.sin((X_ + 0.10 * (Y_ - 66) * s) * 1.25)       # noqa: E731
        P.put(blob((c + 2 * s, 61), (c - 9 * s, 61), (c - 8 * s, 82), (c - 3 * s, 100), (c - 5 * s, 116), (c - 5 * s, 127), (c + 2 * s, 127)), "brick", w, 0.9)
        P.put(cap([(c - 5 * s, 101), (c + 1 * s, 98)], 1.4), "ochre", 0.95, 0.6)
    for k in range(9):                                                        # a pelmet in swags
        x = 98 + k * 15.5
        P.put(ell(x, 51 * A_, 8.4, 6.2) & lb(80, 51, 240, 70), "brick", lambda X_, Y_, x=x: 0.85 - 0.5 * np.clip(np.hypot((X_ - x) / 8, (Y_ - 61) / 7), 0, 1), 0.8, lit=0.3, fall=3)
        P.put(ell(x + 7.75, 51 * A_ + 3.4, 1.5, 2.4), "ochre", 0.95, 0.5)
    P.put(lb(90, 46, 230, 51), "ochre", 0.72, 0.8, lit=0.4, fall=3)
    snowcap(P, 82, 238, 46.5, 9, 41, icicles=False)


def roof(P):
    P.put(lp((92, 54), (228, 54), (246, 112), (74, 112)), "brick", 0.42, 1.0)      # the long roof between
    for j in range(8):
        for k in range(16):
            P.put(ell(80 + k * 11 + 5.5 * (j % 2), (60 + j * 7) * A_, 5.0, 4.0) & lb(76, 60 + j * 7, 244, 70 + j * 7), "brick", 0.5 + 0.14 * (S.hash2(k, j, 3) - .5), 0.6)
    chimney(P, 98, 122, 26, 60, 12)
    chimney(P, 224, 246, 26, 62, 17)
    theatre(P)
    sleigh(P)
    P.at(141, 44)
    reindeer(P, 0)
    P.at(0, 0)
    gable(P, 55, 17, 74, 39)
    gable(P, 265, 17, 74, 39)


def drainpipe(P, x):
    P.put(lb(x - 2.5, 118, x + 2.5, 434), "ink", 0)
    P.put(lb(x - 1.7, 118, x + 1.7, 434), "teal", lambda X_, Y_: np.clip(0.85 - np.abs(X_ - x + 0.7) * 0.40, 0, 1))
    for y in range(140, 430, 48):
        P.put(lb(x - 4, y, x + 4, y + 5), "teal", 0.55, 0.9, lit=0.4, fall=2)


def frontdoor(P):
    """The twenty-fourth. Two leaves, a wreath as big as a cartwheel."""
    P.put(lb(106, 340, 221, 436), "teal", 0.0)
    P.put(lb(104, 328, 216, 436), "wall", 0.80, 1.2, lit=0.4, fall=4)
    P.put(lb(108, 332, 212, 436), "brick", 0.2)
    P.at(160, 0)
    for s in (-1, 1):
        a, b = sorted((s * 1, s * 49))
        P.put(lb(a, 334, b, 434), "brick", 0.62, 1.0, lit=0.3, fall=4)
        for (u0, u1, v0, v1) in ((8, 42, 340, 356), (8, 42, 362, 398), (8, 42, 404, 428)):
            p, q = sorted((s * u0, s * u1))
            P.put(lb(p, v0, q, v1), "brick", 0.15)
            P.put(lb(p + 1.5, v0 + 1.3, q, v1), "brick", 1.0)
            P.put(lb(p + 1.5, v0 + 1.3, q - 1.5, v1 - 1.3), "brick", 0.60)
        for v in (345, 420):
            P.put(ell(s * 47, v * A_, 1.6, 4), "ochre", 0.8, 0.8)
        P.put(ell(s * 6, 412 * A_, 3.0), "ochre", 0.95, 1.0, lit=0.4, fall=3)
    P.at(0, 0)
    P.put(lb(159.3, 334, 160.7, 434), "ink", 0)
    P.at(160, 378)
    rng = np.random.default_rng(9)
    P.put(ell(3, 4, 27) - ell(3, 4, 13), "brick", 0.0)
    for k in range(230):
        a, r = rng.uniform(0, TAU), rng.uniform(14.5, 23.5)
        x, y = r * cos(a), r * sin(a)
        b = a + pi / 2 + rng.uniform(-0.7, 0.7)
        P.put(taper((x, y), (x + 7 * cos(b), y + 7 * sin(b)), 1.4, 0.4), "fir", float(np.clip(0.45 - 0.30 * (cos(a) * .55 + sin(a) * .83) + rng.uniform(-.3, .3), 0, 1)))
    for k in range(9):
        a = TAU * k / 9 + 0.35
        for q in (0, .16, .08):
            P.put(ell((19 + 14 * (q - .08)) * cos(a + q), (19 + 14 * (q - .08)) * sin(a + q), 2.0), "brick", 0.8, 0.8, lit=0.5, fall=2)
    for s in (-1, 1):
        P.put(blob((0, 22), (6 * s, 30), (13 * s, 38), (8 * s, 40), (2 * s, 30)), "brick", 0.55, 1.1, lit=.3)
        P.put(blob((0, 20), (8 * s, 12), (16 * s, 14), (15 * s, 25), (6 * s, 25)), "brick", 0.75, 1.1, lit=0.4, fall=4)
    P.put(ell(0, 21, 3.6), "brick", 0.8, 1.0, lit=.4, fall=3)
    P.at(0, 0)
    number(P, 24, 160.5, 368, 2)
    perf(P, 24, 111, 334, 209, 432)
    P.put(lb(104, 322, 216, 331), "wall", 0.92, 1.1, lit=0.3, fall=3)
    P.text(160, 323, "NO PEEKING", "brick", 1, E.F5, centre=True)


def nutcracker(P, x, foot, flip=False):
    """A soldier, 52 lines tall, who holds up the corner of the shop."""
    P.at(x, foot, 1.05, 0, flip)
    for s in (-1, 1):
        P.put(box(2.9 * s - 2.2, -17, 2.9 * s + 2.2, -3), "wall", 0.95, 1.0, lit=.3, fall=3)
        P.put(box(2.9 * s - 2.6, -7, 2.9 * s + 2.6, 0), "ink", 0, .4)
        P.put(box(2.9 * s - 1.6, -6, 2.9 * s - .6, -1), "snow", 0.4)
    P.put(box(-5.6, -34, 5.6, -16, 1.5), "brick", 0.68, 1.1, lit=.35, fall=4)
    P.put(cap([(0, -33), (0, -17)], .6), "ochre", 0.9)
    for k in range(4):
        P.put(cap([(-3.4, -31 + 3.6 * k), (3.4, -31 + 3.6 * k)], .55), "ochre", 0.9)
    P.put(box(-5.8, -20, 5.8, -17.6), "ink", 0); P.put(box(-1.6, -20.4, 1.6, -17.2), "ochre", .9)
    for s in (-1, 1):
        P.put(cap([(7 * s, -31), (7.2 * s, -21)], 1.9), "brick", 0.5, 0.9, lit=.3, fall=3)
        P.put(ell(7.2 * s, -19, 1.8), "wall", 1.0, .7)
        P.put(ell(6.4 * s, -33, 2.8, 1.7), "ochre", 0.9, .7)
    P.put(box(-4.4, -47, 4.4, -34, 2), "wall", 0.62, 1.0, lit=.3, fall=3)
    P.put(blob((-4.8, -39), (0, -40), (4.8, -39), (3, -33), (0, -31), (-3, -33)), "snow", 0.95, 0.6)
    P.put(box(-2.6, -38, 2.6, -35.4), "ink", 0)
    P.put(box(-2.0, -37.8, 2.0, -36.4), "wall", 1.0)
    for s in (-1, 1):
        P.put(ell(2 * s, -43, 1.4, 1.5), "wall", 1.0); P.put(ell(2 * s + .3, -42.8, .8, 1.0), "ink", 0)
        P.put(cap([(1 * s, -45.4), (3.4 * s, -46)], .5), "ink", 0)
        P.put(ell(3.2 * s, -40.4, 1.1), "brick", .95)
    P.put(ell(0, -41, 1.0, 1.5), "wall", 0.3)
    P.put(blob((-5, -46), (-5.6, -56), (0, -58), (5.6, -56), (5, -46)), "ink", 0, 1.0)
    P.put(cap([(-3.6, -55), (-3.6, -48)], .7), "snow", 0.1)
    P.put(box(-5, -48.6, 5, -46.6), "ochre", 0.85); P.put(ell(0, -51.5, 1.8), "ochre", 1.0, .4)
    P.at(0, 0)


def basement(P):
    """The foot of the house: big stones. Display 2 is the window of the toyshop in the cellar, between two soldiers."""
    m = (P.Y / A_ >= 434) & (P.Y / A_ < 508)
    l_ = P.Y / A_ - 434
    row = np.floor(l_ / 12)
    col = np.floor((P.X + 14 * (row % 2)) / 28)
    fx, fy = (P.X + 14 * (row % 2)) % 28, l_ % 12
    v = 0.26 + 0.18 * (S.hash2(col, row, 8) - 0.5) + 0.35 * ((fy < 1.2) | (fx < 1.2)) - 0.4 * ((fy > 10.8) | (fx > 26.8)) + 0.22 * (S.noise(P.X, P.Y, 5, 4) - .5)
    P.pix(m, "teal", np.clip(v, 0, 1), 0.5)
    P.put(lb(82, 432, 238, 494), "ink", 0)
    P.put(lb(84, 434, 236, 495), "fir", 0.35, 0, lit=.4, fall=3)
    P.put(lb(94, 437, 226, 490), "ochre", 0.7, 1.0, lit=.5, fall=2)
    P.put(lb(95.5, 439, 224.5, 488.6), "black", 0)
    P.put(lb(80, 431, 240, 437), "wall", 0.8, 1.0, lit=.4, fall=3)
    for x, f in ((89, False), (231, True)):
        nutcracker(P, x, 491, f)
    P.put(lb(82, 489, 238, 498), "wall", 0.75, 1.0, lit=.4, fall=3)
    P.text(160, 489, "OS8088 TOYS", "brick", 1, E.F5, centre=True)


def candystick(P, pts, r=3.4, pitch=9.0):
    """A stick of rock, twisted red and white: whatever is made of it, the ball bounces off."""
    pts = tr(curve(pts, 6, False))
    P.put(cap([(a + 2.4, b + 3.4) for a, b in pts], r), "frost", 0.0)
    P.put(cap(pts, r), "ink", 0, 1.2)
    b = cap(pts, r)

    def turn(X_, Y_):
        d, s = E.pline_st(X_, Y_, pts)
        q = np.zeros(X_.shape)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):                          # which side of the stick
            v = ((X_ - ax) * (by - ay) - (Y_ - ay) * (bx - ax)) / (math.hypot(bx - ax, by - ay) + 1e-6)
            m = np.abs(np.abs(v) - d) < 1e-4
            q[m] = v[m]
        return (np.floor(((s / pitch + q / r * 0.30) % 1.0) * 6) % 6) / 5.0
    P.put(b, "twist", turn)


def pavement(P):
    l_ = P.Y / A_
    e = 500 + 2.0 * np.sin(P.X / 17) + 2 * S.noise(P.X, 0 * P.X, 12, 3)
    g = l_ > e
    n = S.fnoise(P.X, P.Y * 1.6, 40, 11) - 0.5
    lamp = np.exp(-(np.hypot(P.X - 160, (l_ - 500) * 1.4) / 70) ** 2)
    v = 0.40 + 0.7 * n + 0.34 * lamp - 0.30 * np.clip((l_ - 540) / 100, 0, 1) - 0.22 * np.clip(np.abs(P.X - 160) / 150, 0, 1) ** 2
    P.pix(g, "frost", np.clip(v, 0.02, 1), 0.9)
    P.pix(np.abs(l_ - e) < 1.0, "frost", 1.0)
    sparkle(P, 16, 494, 304, 640, 420, 5)


# ======================================================================================== the jumping jack ==
JX, JY = 160, 575                                                             # the tip of his nose
ELBOW = 56
FL = 44


def curls(A, pts, r, rp="whisk", v=0.8, out=1.2, seed=0):
    """Cotton-wool: a row of round curls, each with a turn in it."""
    for k, p in enumerate(pts):
        q = r * (0.86 + 0.28 * S.hash2(np.array(k), np.array(seed), 3))
        A.put(ell(p[0], p[1], q), rp, v, out, lit=0.42, fall=q * 0.9)
    for k, p in enumerate(pts):
        q = r * (0.86 + 0.28 * S.hash2(np.array(k), np.array(seed), 3))
        a = 0.6 + k * 2.1
        A.put(cap([(p[0] + q * .55 * cos(a + u), p[1] + q * .55 * sin(a + u)) for u in (0, .8, 1.6, 2.4)], 0.5), rp, 0.30)


def head(A, gaze=(0, 0), lid=0.18, brow=0.0, lift=0.0, mouth="open", puff=0.0, eyes="open", blush=0.6, small=1.0, wink=0):
    """Santa as a printed scrap. brow > 0 frowns; lift raises the brows; lid 0..1 is how far down the upper lids are."""
    W_ = 41 + 5 * puff
    # the card he is cut from
    hair = [(-W_ - 5, -6), (-W_ - 9, 8), (-W_ - 12, 24), (-W_ - 10, 41), (-W_ - 1, 56), (-32, 68), (-16, 76), (0, 79)]
    ring = hair + [(-x, y) for x, y in hair[:-1]][::-1]
    edge = None
    for x, y in ring:
        q = ell(x, y, 13.5)
        edge = q if edge is None else edge | q
    hat = blob((-47, -46), (-41, -66), (-22, -83), (8, -88), (37, -80), (56, -62), (62, -44), (59, -32), (30, -54), (0, -56), (-30, -52))
    pom = ell(62, -29, 10)
    brim = blob((-49, -42), (-25, -52), (0, -55), (25, -52), (49, -42), (51, -32), (25, -39), (0, -42), (-25, -39), (-51, -32))
    sh = edge | hat | pom | ell(0, 5, W_ + 4, 60)
    big = Sh(tuple(np.array(sh.box) + np.array([-6, -6, 9, 9])), lambda X_, Y_: sh.f(X_, Y_) - 3.0)
    A.put(Sh(big.box, lambda X_, Y_: sh.f(X_ - 4, Y_ - 5) - 3.0), "frost", 0.0)
    A.put(big, "card", 1.0, 1.0, line="ink")
    A.put(Sh(big.box, lambda X_, Y_: sh.f(X_, Y_) - 1.4), "card", 0.55)
    # beard
    A.put(blob((-40, -4), (-52, 24), (-46, 50), (-24, 70), (0, 76), (24, 70), (46, 50), (52, 24), (40, -4)), "whisk", 0.62, 1.2)
    curls(A, ring, 10.5, v=0.72)
    curls(A, [(-38, 20), (-41, 38), (-31, 54), (-15, 63), (0, 66), (15, 63), (31, 54), (41, 38), (38, 20)], 9.5, v=0.82, seed=4)
    # face
    A.put(blob((-W_, -34), (0, -54), (W_, -34), (W_ + 1, -8), (W_ - 5, 10), (22, 24), (0, 28), (-22, 24), (-W_ + 5, 10), (-W_ - 1, -8)), "face", 0.76, 1.2, lit=0.26, fall=14, name="face")
    A.put(ell(0, -52, 52, 11), "face", 0.38, clip="face")                     # the shade of the brim
    dots = lambda X_, Y_: (np.floor(X_ / 1.0) + np.floor(Y_ / 1.2)) % 2 < 1     # noqa: E731
    for s in (-1, 1):                                                        # cheeks, in the printer's dots
        c = (s * (30 + 3 * puff), 1 - 1 * puff)
        A.put(ell(c[0], c[1], 13.5 + 5 * puff, 11.5 + 4 * puff), "coat", 1.0, mask=dots, clip="face")
        A.put(ell(c[0], c[1], 9.5 + 5 * puff, 8 + 4 * puff), "coat", 0.98, clip="face")
        A.put(ell(c[0] - 3.5, c[1] - 3, 3.8, 2.6), "face", 1.0, clip="face")
    # eyes
    for s in (-1, 1):
        ex, ey = 17 * s, -21
        if lid > 1:
            A.put(ell(ex, ey, 11, 12), "face", 0.52, lit=.3)
            A.put(cap(curve([(ex - 10, ey + 3), (ex, ey + 9), (ex + 10, ey + 3)], 5, False), 1.3), "ink", 0)
        elif eyes == "happy" or (wink and wink == s):
            A.put(cap(curve([(ex - 9, ey + 3), (ex - 5, ey - 4), (ex, ey - 6), (ex + 5, ey - 4), (ex + 9, ey + 3)], 5, False), 1.7), "ink", 0)
            A.put(cap(curve([(ex - 8, ey + 8), (ex, ey + 5), (ex + 8, ey + 8)], 5, False), 0.8), "face", 0.25)
        else:
            A.put(ell(ex, ey, 11, 12.5), "wall", 1.0, 1.5, name="eye")
            A.put(ell(ex, ey - 8, 12, 6), "wall", 0.45, clip="eye")
            q = (ex + gaze[0], ey + gaze[1])
            A.put(ell(q[0], q[1], 6.6 * small), "blue", 0.45, 1.0, clip="eye")
            A.put(ell(q[0] + .6, q[1] + 1.6, 5.0 * small, 4 * small), "blue", 1.0, clip="eye")
            A.put(ell(q[0], q[1], 3.7 * small), "ink", 0, clip="eye")
            A.put(ell(q[0] - 2.6, q[1] - 2.9, 1.9), "wall", 1.0, clip="eye")
            A.put(ell(q[0] + 2.4, q[1] + 2.4, 0.9), "wall", 1.0, clip="eye")
            y0 = ey - 13 + 25 * lid
            f = lambda X_, Y_, s=s, y0=y0, ex=ex: Y_ - y0 - brow * 9 * -s * (X_ - ex) / 11.0          # noqa: E731
            A.put(Sh((ex - 12, ey - 14, ex + 12, ey + 14), f), "face", 0.55, 1.5, clip="eye", lit=.2)
            A.put(cap(curve([(ex - 9, ey + 13.5), (ex, ey + 15.5), (ex + 9, ey + 13.5)], 4, False), 0.7), "face", 0.2)
        # the brows, of the same cotton wool
        yb = ey - 16 - 5 * lift + 3 * max(0, brow)
        P_ = [(ex - 13 * s, yb + 8.5 * brow + 1), (ex - 5 * s, yb - 2 + 2 * brow), (ex + 5 * s, yb - 2.5 - 2 * brow), (ex + 14 * s, yb + 3 - 5 * brow)]
        A.put(strand(P_, 5.0, 3.4), "whisk", 0.9, 1.2, lit=0.4, fall=5)
        for u in (0.25, 0.5, 0.75):
            a, b = P_[0], P_[3]
            A.put(cap([(a[0] + (b[0] - a[0]) * u, yb - 3 + 6 * brow * (0.5 - u)), (a[0] + (b[0] - a[0]) * u + 2.5 * s, yb + 2 + 6 * brow * (.5 - u))], 0.45), "whisk", 0.3)
    if brow > 0.4:                                                            # a crease between
        for s in (-1, 1):
            A.put(cap([(2.4 * s, -36), (3.0 * s, -29)], 0.8), "face", 0.15)
    # mouth
    m = {"open": (15, 11, 45), "wide": (20, 16.5, 47), "grin": (20, 9, 41), "o": (8.5, 9, 45), "full": (0, 0, 44), "shut": (0, 0, 44), "smile": (0, 0, 43)}[mouth]
    if m[0]:
        a, b, y = m
        q = ell(0, y, a, b) if mouth != "grin" else blob((-20, 35), (0, 38), (20, 35), (15, 47), (0, 52), (-15, 47))
        A.put(Sh((-a - 5, y - b - 5, a + 5, y + b + 6), lambda X_, Y_: q.f(X_, Y_) - 2.6), "coat", 0.98, 1.0, lit=0.4, fall=3)
        A.put(q, "coat", 0.10, 1.0, name="hole")
        A.put(ell(0, y + 2, a * .72, b * .72), "ink", 0, clip="hole")
        A.put(ell(0, y + b * 1.02, a * 0.72, b * 0.62), "coat", 0.92, 0.8, lit=.4, fall=4, clip="hole")
        A.put(box(-a * .8, y - b - 1, a * .8, y - b * 0.50, 1.5), "wall", 1.0, 0.7, clip="hole")
    elif mouth == "shut":
        A.put(cap(curve([(-13, 47), (-6, 42.5), (0, 41.5), (6, 42.5), (13, 47)], 4, False), 1.5), "ink", 0)
        A.put(cap(curve([(-7, 50), (0, 48.5), (7, 50)], 4, False), 2.0), "coat", 0.9, .6)
    elif mouth in ("full", "smile"):
        A.put(cap(curve([(-15, 38), (-8, 45), (0, 47), (8, 45), (15, 38)], 4, False), 1.7), "ink", 0)
        if mouth == "full":                                                  # and some of it is round his mouth
            A.put(cap(curve([(-7, 51), (0, 53), (7, 51)], 4, False), 2.0), "coat", 0.9, .6)
            for x, y, r in ((-17, 40, 3.2), (16, 42, 3.6), (10, 51, 2.2), (-10, 52, 2.0), (-22, 46, 1.6), (21, 49, 1.5)):
                A.put(ell(x, y, r), "brass", 0.0, 0.4)
        else:
            A.put(cap(curve([(-7, 51), (0, 53), (7, 51)], 4, False), 2.0), "coat", 0.9, .6)
    # moustache and nose
    up = 2.5 if mouth in ("grin", "full", "smile", "wide") else -3.5 if mouth == "shut" else 0
    for s in (-1, 1):
        w = blob((0, 12), (12 * s, 11), (27 * s, 17 - up), (41 * s, 14 - 3 * up), (48 * s, 7 - 4 * up), (45 * s, 21 - 2 * up), (32 * s, 31 - up), (15 * s, 32), (3 * s, 27))
        A.put(w, "whisk", 0.92, 1.3, lit=0.36, fall=8)
        for k in range(3):
            A.put(cap(curve([(6 * s, 17 + 4 * k), (18 * s, 19 + 4 * k), (31 * s, 22 + 2.5 * k - up), (40 * s, 17 + k - 2 * up)], 4, False), 0.5), "whisk", 0.35)
    A.put(ell(0, 6, 10.5, 9.2), "face", 0.58, 1.3, lit=0.50, fall=9)
    A.put(ell(0, 8.5, 7.5, 5), "coat", 0.96, mask=dots)
    A.put(ell(-3.4, 1.8, 3.0, 2.0), "face", 1.0)
    # the hat
    A.put(hat, "coat", lambda X_, Y_: 0.62 - 0.25 * np.clip((Y_ + 66) / 26, -1, 1) + 0.16 * np.sin(X_ * 0.16 + 1.6), 1.3, lit=0.40, fall=11)
    A.put(cap(curve([(8, -82), (24, -68), (30, -54)], 5, False), 0.7), "coat", 0.0)
    A.put(cap(curve([(36, -74), (45, -60), (46, -48)], 5, False), 0.7), "coat", 0.0)
    curls(A, [(-44 + 8.8 * k, -45 - 11 * sin(pi * (k + .5) / 11)) for k in range(11)], 7.6, v=0.86, seed=9)
    curls(A, [(62, -29)], 9.5, v=0.86, seed=2)
    # a sprig
    for a in (-160, -20):
        old = A.sub(-22, -72, a)
        A.put(blob((2, 0), (5, -3.2), (7, -2.2), (9, -3.6), (11, -1.6), (14, 0), (11, 1.6), (9, 3.6), (7, 2.2), (5, 3.2), n=3), "fir", 0.6, 1.0, lit=.4, fall=3)
        A.put(cap([(3, 0), (11, 0)], .4), "fir", 1.0)
        A.o = old
    A.put(box(6, -81, 23, -64), "ink", 0)                                     # what he keeps under it
    A.put(box(7, -80, 22, -65), "coat", 0.35)
    ox, oy = A.o[0] + 14.5, A.o[1] / A_ - 72.5 / A_ - 3.5
    number(A, 2, ox, oy, 1)
    for a in (0, 2.1, 4.2):
        A.put(ell(-22 + 2.4 * cos(a), -72 + 2.4 * sin(a), 2.1), "wall", 0.95, 0.8, lit=.5, fall=2)


def forearm(A, L=FL):
    """A cardboard forearm along +x from its pin, mitten at the end; +y is the under side."""
    sh = taper((0, 0), (24, 0), 7.4, 6.2) | taper((30, 0), (L - 1, 0), 6.0, 7.0) | taper((31, -3), (35, -11), 2.6, 3.0)
    A.put(Sh(sh.box, lambda X_, Y_: sh.f(X_, Y_) - 1.3), "card", 1.0, 0.9)
    A.put(taper((0, 0), (24, 0), 7.0, 5.8), "brick", 0.60, lit=0.36, fall=5)
    for x in (9, 16):
        A.put(cap(curve([(x, -5), (x + 1.6, 0), (x, 5)], 4, False), .6), "brick", 0.2)
    A.put(taper((31, -3), (35, -11), 2.4, 2.8), "fir", 0.75, 0.8, lit=.35, fall=3)
    A.put(taper((31, 0), (L - 1, 0), 5.6, 6.6), "fir", 0.55, 0.9, lit=0.40, fall=5)
    A.put(cap(curve([(37, -3), (41, -4), (45, -2)], 4, False), .5), "fir", 1.0)
    A.put(box(23, -7.6, 30, 7.6, 3), "wall", 0.92, 1.0, lit=0.35, fall=4)
    A.put(ell(0, 0, 3.6), "ochre", 0.62, 1.0, lit=0.6, fall=3)
    A.put(cap([(-1.8, .6), (1.8, -.6)], .6), "ink", 0)


def jackbody(P):
    """What does not move of him: shoulders, upper arms, the string."""
    P.at(JX, JY)
    for s in (-1, 1):
        sh = taper((ELBOW * s, 19), (62 * s, 60), 8.4, 11) | taper((62 * s, 60), (40 * s, 90), 12, 26)
        P.put(Sh(sh.box, lambda X_, Y_, sh=sh: sh.f(X_ - 4, Y_ - 5) - 2), "frost", 0.0)
        P.put(Sh(sh.box, lambda X_, Y_, sh=sh: sh.f(X_, Y_) - 2.4), "card", 1.0, 1.0)
        P.put(sh, "coat", 0.52, 0.8, lit=0.36, fall=8)
        P.put(cap(curve([(57 * s, 34), (64 * s, 37), (69 * s, 35)], 4, False), .7), "coat", 0.05)
        P.put(cap(curve([(55 * s, 47), (63 * s, 51), (71 * s, 49)], 4, False), .7), "coat", 0.05)
    P.at(0, 0)


POSES = dict(
    calm=dict(gaze=(0, -3), lid=0.16, mouth="open"),
    left=dict(gaze=(-5, 1), lid=0.18, mouth="open"),
    right=dict(gaze=(5, -4), lid=0.12, mouth="open", lift=0.4),
    blink=dict(gaze=(0, 0), lid=1.05, mouth="open"),
    glare=dict(gaze=(-6, -1), lid=0.34, brow=1.0, mouth="shut", small=0.86),
    glare2=dict(gaze=(0, 0), lid=0.38, brow=1.1, mouth="shut", small=0.8),
    wide=dict(gaze=(0, 5), lid=-0.05, lift=1.0, mouth="wide", small=1.1),
    munch=dict(eyes="happy", lift=0.7, mouth="full", puff=1.0),
    munch2=dict(eyes="happy", lift=0.4, mouth="smile", puff=0.6),
    joy=dict(gaze=(0, -4), lid=-0.05, lift=1.0, mouth="grin", puff=0.4, small=1.25),
    awe=dict(gaze=(0, -6), lid=-0.05, lift=1.0, mouth="o"))


def pinned(t, up):
    """Where his forearms are with those keys up: the face goes behind them."""
    m = np.zeros((640, 320), bool)
    for q in t.flippers:
        if q["key"] in ("left", "right"):
            x, y, px = t.poses[q["key"]][-1 if q["key"] in up else 0]
            m[y:y + px.shape[0], x:x + px.shape[1]] |= px > 0
    return m


WAYS = {"": (), "L": ("left",), "R": ("right",), "LR": ("left", "right")}


def jacks(t):
    """Every face, cut round his arms for each way they may be held."""
    t.poses = {q["key"]: t.flipper_frames(q) for q in t.flippers}
    for nm, kw in POSES.items():
        A = Art(70, 470, 250, 640).at(JX, JY)
        head(A, **kw)
        for w, up in WAYS.items():
            A.sprite(t, "jack-" + nm + w, ~pinned(t, up)[470:640, 70:250])


# ============================================================================================= the singers ==
def singer(A, who="girl", sing=0):
    """A printed scrap: one caroller, 56 units tall, the feet at the origin."""
    girl = who == "girl"
    coat, cv = ("teal", 0.62) if girl else ("fir", 0.32)
    old = A.o
    if girl:
        body = blob((-6, -32), (6, -32), (10, -20), (13, -4), (0, -1), (-13, -4), (-10, -20))
    else:
        body = blob((-7, -32), (7, -32), (9, -18), (9, -10), (0, -8), (-9, -10), (-9, -18))
    hd = ell(0, -41, 10, 10)
    allsh = body | hd | ell(0, -46, 11, 8) | box(-7, -8, 7, 1)
    A.put(Sh(allsh.box, lambda X_, Y_: allsh.f(X_ - 3, Y_ - 3) - 2), "frost", 0.0)
    A.put(Sh(tuple(np.array(allsh.box) + np.array([-3, -3, 3, 3])), lambda X_, Y_: allsh.f(X_, Y_) - 2.4), "card", 1.0, 0.9)
    for s in (-1, 1):                                                        # boots
        if not girl:
            A.put(taper((3.6 * s, -11), (3.8 * s, -4), 3.0, 2.6), "teal", 0.25, 1.0, lit=.3, fall=3)
        A.put(blob((2 * s, -4), (6 * s, -4), (8 * s, 0), (2 * s, 0)), "ink", 0, .8)
        A.put(cap([(3 * s, -3), (4.6 * s, -3)], .5), "snow", 0.3)
    A.put(body, coat, cv, 1.1, lit=0.38, fall=6, name="body")
    if girl:
        for k in range(6):                                                   # fur at the hem
            A.put(ell(-11 + 4.4 * k, -4 + 1.6 * sin(pi * (k + .5) / 6), 2.9), "wall", 0.98, 0.8, lit=.3, fall=3)
        for k in range(3):
            A.put(ell(0, -27 + 7 * k, 1.3), "ochre", 0.95, .4)
        A.put(cap([(-5, -21), (-8, -8)], .5), coat, 0.1, clip="body")
        A.put(cap([(5, -21), (8, -8)], .5), coat, 0.1, clip="body")
    else:
        A.put(cap([(0, -30), (0, -10)], .6), coat, 0.0)
        for k in range(3):
            A.put(ell(2.6, -26 + 6 * k, 1.2), "ink", 0)
    # head
    A.put(hd, "face", 0.72, 1.1, lit=0.3, fall=8)
    for s in (-1, 1):
        A.put(ell(6.6 * s, -36.4, 2.2, 1.9), "coat", 1.0)
        if girl:                                                             # eyes shut, for the high notes
            A.put(cap(curve([(4 * s - 2, -39.4), (4 * s, -41.6), (4 * s + 2, -39.4)], 4, False), .65), "ink", 0)
            continue
        A.put(ell(3.8 * s, -40.4, 1.5, 2.2), "ink", 0)
        A.dot(3.8 * s - .6, -41.4, "wall", 3)
    A.put(ell(0, -37.8, 1.2, .9), "face", 0.4)
    if sing:
        A.put(ell(0, -34.0, 2.0, 2.2), "ink", 0)
    else:
        A.put(ell(0, -34.4, 1.7, 1.0), "ink", 0)
    if girl:                                                                 # a bonnet, curls, a bow under the chin
        for s in (-1, 1):
            for k in range(3):
                A.put(ell(8.2 * s, -44 + 4 * k, 2.3), "ochre", 0.62, 0.7, lit=.4, fall=2)
        bon = ell(0, -45.5, 11.5, 11) - ell(0, -38.0, 9.4, 11.4)
        A.put(bon, "brick", 0.62, 1.1, lit=0.4, fall=5)
        A.put(cap(curve([(-10.4, -41), (-8.4, -48.6), (0, -52.0), (8.4, -48.6), (10.4, -41)], 5, False), 1.0), "wall", 0.98)
        for s in (-1, 1):
            A.put(blob((0, -28.6), (5 * s, -31), (6 * s, -27), (4 * s, -25.6)), "brick", 0.75, 0.8)
        A.put(ell(0, -28.4, 1.4), "brick", 0.9, .6)
    else:                                                                    # a muffler, a cap with a bobble
        A.put(cap(curve([(-7, -30), (0, -28.4), (7, -30)], 4, False), 2.3), "fir", 1.0, 1.0, lit=.4, fall=3)
        A.put(ell(0, -47, 10.6, 8.2) & box(-12, -60, 12, -47), "brick", 0.62, 1.1, lit=.4, fall=5)
        A.put(cap([(-9.6, -47.6), (9.6, -47.6)], 1.7), "wall", 0.9, 0.9, lit=.3, fall=2)
        A.put(ell(0, -56, 3.0), "wall", 0.95, 0.9, lit=.4, fall=3)
    # hands and what they hold
    if girl:
        A.put(taper((-7, -28), (-11, -20), 2.8, 2.4), coat, 0.75, 1.0, lit=.3, fall=3)
        A.put(taper((7, -28), (13, -21), 2.8, 2.4), coat, 0.5, 1.0, lit=.3, fall=3)
        A.put(ell(-11.5, -18.6, 2.1), "wall", 1.0, .8)
        A.put(ell(14, -19.6, 2.1), "wall", 1.0, .8)
        A.put(cap([(14, -18), (14, -15)], .6), "ink", 0)
        A.put(box(10.4, -15, 17.6, -3), "ochre", 0.4, 1.0)
        A.put(box(11.6, -13.4, 16.4, -4.6), "lamp", 0.5)
        A.put(ell(14, -8.6, 1.5, 2.8), "lamp", 1.0)
        A.put(poly([(9.6, -15), (18.4, -15), (14, -19)]), "ochre", 0.7, .8)
    else:
        A.put(taper((-7, -28), (-6, -20), 2.8, 2.4), coat, 0.75, 1.0, lit=.3, fall=3)
        A.put(poly([(-10, -25), (0, -22.6), (10, -25), (10, -14), (0, -11.6), (-10, -14)]), "brick", 0.6, 1.0)
        A.put(poly([(-8.6, -25), (0, -22.6), (8.6, -25), (8.6, -15.6), (0, -13.4), (-8.6, -15.6)]), "wall", 0.98)
        A.put(cap([(0, -22), (0, -13.6)], .6), "wall", 0.0)
        for k in range(3):
            for a in (-1, 1):
                A.put(cap([(2.4 * a, -20.6 + 2.6 * k), (6.6 * a, -21.8 + 2.6 * k)], .55), "ink", 0)
        for s in (-1, 1):
            A.put(ell(8.6 * s, -18.6, 2.3), "brick", 0.8, .8, lit=.4, fall=2)
    A.o = old


def drift(P, pts, seed=1):
    """A bank of snow with a crisp edge."""
    sh = blob(*tr(pts))
    P.put(Sh(sh.box, lambda X_, Y_: sh.f(X_ - 3, Y_ - 4)), "frost", 0.0)
    x0, y0, x1, y1 = sh.box
    P.put(sh, "frost", lambda X_, Y_: 0.98 - 0.55 * np.clip((Y_ - y0) / (y1 - y0), 0, 1) + 0.3 * (S.noise(X_, Y_, 9, seed) - .5), 1.1, lit=.30, fall=6, dith=.6)
    sparkle(P, x0, y0 / A_, x1, y1 / A_, int((x1 - x0) * (y1 - y0) / 24), seed)


def street(P):
    """The pavement's things: the lanes in sticks of rock, two singers on the snow heaps, the coal hole and the pillar box."""
    for s in (-1, 1):
        f = lambda x: JX + s * (JX - x)                                      # noqa: E731
        drift(P, [(f(a), b) for a, b in ((49, 556), (54, 546), (70, 541), (84, 548), (94, 562), (88, 573), (62, 567))], 5 + s)
        candystick(P, [(f(43), 520), (f(43), 548), (f(46), 562), (f(58), 572), (f(94), 584)])
        for q in ((43, 519),):
            P.put(ell(f(q[0]), q[1] * A_, 5.2), "ochre", 0.75, 1.1, lit=.5, fall=4)
    # the coal hole, by the left outlane: an iron lid
    P.put(ell(31, 618 * A_, 15.5, 11.5), "frost", 0.0)
    P.put(ell(30, 616 * A_, 15.5, 11.5), "teal", 0.35, 1.2, lit=.5, fall=3)
    P.put(ell(30, 616 * A_, 12.4, 8.8), "teal", 0.0)
    for k in range(-3, 4):
        P.put(cap([(30 + 4 * k, 616 * A_ - 7), (30 + 4 * k, 616 * A_ + 7)], 0.7) & ell(30, 616 * A_, 11.6, 8), "teal", 0.62)
    number(P, 21, 30.5, 612, 1)
    # the pillar box at the end of the right one
    P.at(290, 646)
    P.put(ell(4, -4, 16, 6), "frost", 0.0)
    P.put(box(-12, -56, 12, 6, 2), "brick", 0.60, 1.2, lit=.38, fall=8)
    P.put(ell(0, -56, 14, 6.5), "brick", 0.78, 1.2, lit=.45, fall=5)
    P.put(ell(0, -57.6, 11, 3.6), "frost", 0.9)
    P.put(box(-13, -53, 13, -49.6), "brick", 0.35, .8)
    P.put(box(-8, -46, 8, -41.6, 1), "ink", 0, .8)
    P.put(cap([(-8, -47), (8, -47)], .6), "brick", 1.0)
    P.put(box(-7.4, -38, 7.4, -23), "wall", 0.98, .9)
    P.at(0, 0)
    number(P, 10, 290, 646 - 36.4 / A_ + 1, 1)


def wrapper(A, k):
    """What is left of it: red and gold foil, in the air."""
    pts = [[(-6, -3), (-1, -5), (6, -2), (4, 3), (-2, 4), (-5, 2)], [(-5, -1), (0, -5), (5, -4), (6, 2), (0, 2), (-3, 5)], [(-6, 0), (-2, -3), (5, -4), (3, 0), (6, 3), (-3, 3)]][k]
    A.put(poly(pts), "brick" if k != 1 else "ochre", .75, 1.1, lit=.7, fall=3)
    A.put(poly([pts[0], pts[1], (0, 0)]), "ochre" if k != 1 else "brick", .95)
    A.put(poly([pts[3], pts[4], (0, 0)]), "ochre" if k != 1 else "brick", .6)
    A.put(cap([pts[1], (0, 0), pts[4]], .4), "wall", 1.0)


# ==================================================================================================== fire ==
FIRE = {}                                                                     # name -> labels of the run, 0 where it never burns
FN = 16
HOT = [(24, 9, 14), (92, 18, 12), (186, 44, 12), (244, 110, 18), (255, 184, 48), (255, 236, 132), (255, 254, 226)]


def loopnoise(x, y, py, seed):
    """Value noise that repeats every py cells going up."""
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = S.hash2(i, j % py, seed), S.hash2(i + 1, j % py, seed)
    c, d = S.hash2(i, (j + 1) % py, seed), S.hash2(i + 1, (j + 1) % py, seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def blaze(w, h, f, seed=1, cell=6.0, lean=0.0):
    """One frame of a log fire, w by h pixels, its foot on the last line: tongues that climb, tear off and go out."""
    x, y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    up = (h - y) / h
    u = (x - w / 2) / (w / 2)
    x = x + lean * up * up * 6 + 1.6 * np.sin(TAU * (f / FN) + up * 5) * up
    s = f / FN
    n = 0.62 * loopnoise(x / cell, (y * 1.2) / (cell * 1.7) + s * 3, 3, seed) + 0.38 * loopnoise(x / (cell * .5) + 9, (y * 1.2) / (cell * .9) + s * 7, 7, seed + 5)
    body = 1.18 - (np.abs(u) ** 2.4) * 0.75 - up * (0.92 + 0.35 * np.abs(u))
    v = body + (n - 0.52) * (0.55 + 1.55 * up)
    return np.clip(v, 0, 1)


def flameform(w, h, f, tall):
    """A candle's flame."""
    x, y = np.meshgrid(np.arange(w) + .5 - w / 2, h - np.arange(h) - .5)
    sway = 0.8 * sin(TAU * f / FN) + 0.4 * sin(TAU * 3 * f / FN + 1)
    hh = tall * (0.90 + 0.12 * sin(TAU * 2 * f / FN))
    q = np.clip(y / hh, 0, 1.2)
    half_ = w * 0.40 * np.sqrt(np.clip(1 - q, 0, 1)) * (0.55 + 0.9 * np.sin(np.clip(q * 1.5, 0, 1) * pi / 2 + .5))
    d = np.abs(x - sway * q) / np.maximum(half_, .05)
    return np.where((d < 1.05) & (q < 1), 0.92 - 0.42 * d * d, 0)


def firelight(t):
    """Every fire on the table is one run of 24 colours, compiled together."""
    items = {"hall": [blaze(50, 40, f, 3, 7.5) for f in range(FN)], "hearth": [blaze(20, 15, f, 8, 4.4) for f in range(FN)],
             "range": [blaze(14, 9, f, 5, 3.6) for f in range(FN)], "candle": [flameform(5, 8, f, 7.4) for f in range(FN)],
             "flame2": [flameform(5, 8, (f + 6) % FN, 6.8) for f in range(FN)]}
    H_, W_ = [], []
    hot = np.array(HOT, np.float32) / 255
    for nm, fr in items.items():
        v = np.array(fr, np.float32)
        p = v * (len(hot) - 1)
        i = np.clip(p.astype(int), 0, len(hot) - 2)
        rgb = hot[i] + (hot[i + 1] - hot[i]) * (p - i)[..., None]
        on = v.max(0) > 0.10
        H_.append(rgb[:, on].transpose(1, 0, 2))
        W_.append((nm, on))
    Q = np.concatenate(H_)
    lab, cen = T.crisp(Q, 24)
    i0 = I0["fire"] = t.run("fire", 24, [[tuple(255 * c) for c in cen[:, k]] for k in range(FN)], 75)
    at = 0
    for nm, on in W_:
        m = np.zeros(on.shape, np.int16)
        c = int(on.sum())
        m[on] = i0 + lab[at:at + c]
        FIRE[nm] = m
        at += c


def burn(A, name, x, y, flip=False, clip=None):
    """A fire set down with the middle of its foot at a place in the figure."""
    m = FIRE[name][:, ::-1] if flip else FIRE[name]
    ox, oy, sc, a, fl = A.o
    px, py = ox + sc * fl * x, (oy + sc * y) / A_
    j, i = int(round(py)) - m.shape[0] - A.y0, int(round(px - m.shape[1] / 2)) - A.x0
    j0, i0 = max(0, -j), max(0, -i)
    v = A.ix[j + j0:j + m.shape[0], i + i0:i + m.shape[1]]
    q = m[j0:j0 + v.shape[0], i0:i0 + v.shape[1]]
    v[q > 0] = q[q > 0]


# ================================================================================================== rooms ==
RW, RH = 64.0, DH * A_


def shell(A, wall="honey", lamp=(32, 8), v=0.62, side=None, floor="honey", back=(11, 7, 53, 37), paper=None, reach=40.0, fv=0.55, boards=True, dado=None, ceil=0.06):
    """A room in one-point perspective, lit by its own lamp: darkest at the front, where the card is cut."""
    x0, y0, x1, y1 = back
    lx, ly = lamp

    def light(X_, Y_, k=1.0):
        return np.exp(-((np.hypot(X_ - lx, (Y_ - ly)) * k) / reach) ** 2)
    front = lambda X_, Y_: np.clip(np.minimum(np.minimum(X_, RW - X_), np.minimum(Y_, RH - Y_)) / 9.0, 0, 1)       # noqa: E731
    side = side or wall
    A.put(box(0, 0, RW, RH), "ink", 0)
    A.put(poly([(0, 0), (RW, 0), (x1, y0), (x0, y0)]), side, lambda X_, Y_: ceil + 0.45 * light(X_, Y_, 1.6), dith=.8)
    for s in (0, 1):
        p = [(0, 0), (x0, y0), (x0, y1), (0, RH)] if not s else [(RW, 0), (x1, y0), (x1, y1), (RW, RH)]
        A.put(poly(p), side, lambda X_, Y_: (0.02 + v * 0.62 * light(X_, Y_, 1.1)) * (0.35 + 0.65 * front(X_, Y_)), dith=.8)
    f = (lambda X_, Y_: v * (0.38 + 0.80 * light(X_, Y_)) + (paper(X_, Y_) if paper else 0))
    A.put(box(x0, y0, x1, y1), wall, f, dith=.7)
    if dado:                                                                 # panelling below the paper
        yd = y1 - (y1 - y0) * 0.34
        A.put(box(x0, yd, x1, y1), dado, lambda X_, Y_: 0.30 + 0.42 * light(X_, Y_), dith=.5)
        A.put(box(x0, yd - 1, x1, yd + .3), dado, 0.85)
        for k in range(5):
            A.put(box(x0 + 2 + 8.4 * k, yd + 2, x0 + 2.8 + 8.4 * k, y1 - 1.5), dado, 0.1)

    def boardtone(X_, Y_):
        z = (Y_ - y1) / (RH - y1)
        u = (X_ - 32) / (21 + 11 * z)
        k = np.abs((u * 4) % 1 - .5) > 0.45
        t_ = fv * (0.40 + 0.75 * light(X_, Y_, 0.8)) * (1 - 0.45 * z * z)
        return np.where(k & boards, t_ * 0.45, t_ + 0.10 * (S.hash2(np.floor(u * 4), 0 * u, 5) - .5))
    A.put(poly([(x0, y1), (x1, y1), (RW, RH), (0, RH)]), floor, boardtone, dith=.6)
    A.put(box(x0, y1 - 1.1, x1, y1 + .2), dado or side, 0.18)
    for a, b in (((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x1, y0))):
        A.put(cap([a, b], .5), "ink", 0)


def halo(A, x, y, r, k=0.62):
    """The glow round a flame: the lamplight run, dithered over whatever is there."""
    ox, oy, sc, a, fl = A.o
    X_, Y_ = (A.X - ox) / sc * fl - x, (A.Y - oy) / sc - y
    d = np.hypot(X_, Y_) / r
    b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
    m = (d < 1) & (np.clip(1 - d, 0, 1) ** 1.3 * k > b) & (A.ix > 0) & A.names.get("room", np.ones(A.ix.shape, bool))
    A.ix[m] = (I0["glow"] + np.clip((5.5 - 4.5 * d), 2, 6).astype(int))[m]


def oillamp(A, x, y, hang=True):
    """A lamp hanging from the ceiling."""
    if hang:
        A.put(cap([(x, 0), (x, y - 4)], .4), "ink", 0)
    halo(A, x, y, 13)
    A.put(poly([(x - 6, y), (x + 6, y), (x + 2.6, y - 4.6), (x - 2.6, y - 4.6)]), "green", 0.9, 0.7, lit=.3, fall=3)
    A.put(ell(x, y + .8, 3.6, 2.0), "lamp", 0.9)


def candle(A, x, y, h=5, nm="candle", rp="lace"):
    A.put(box(x - 1.1, y - h, x + 1.1, y), rp, 0.9, .5)
    halo(A, x, y - h - 3, 8, .55)
    burn(A, nm, x, y - h)


def folk(A, x, y, sc=1.0, coat=("red", .62), hair=("wood", .5), hands=((-7.5, -12), (7.5, -12)), skirt=True, apron=False, cap_=None, beard=None, specs=False,
         mouth="smile", eyes="open", flip=False, tilt=0, bun=False, look=0, legs=("wood", .3), collar=True, small=False):
    """Somebody who lives behind a door: 37 units tall, a big head, hands where they are wanted."""
    old = A.sub(x, y, 0, sc, flip)
    rp, cv = coat
    if skirt:
        body = blob((-4.5, -21), (4.5, -21), (7, -13), (9, -2), (0, 0), (-9, -2), (-7, -13))
    else:
        for s in (-1, 1):
            A.put(taper((2.6 * s, -9), (2.9 * s, -2), 2.4, 2.0), legs[0], legs[1], 1.0, lit=.3, fall=3)
            A.put(blob((1 * s, -2.6), (4 * s, -2.8), (6 * s, 0), (1 * s, 0)), "ink", 0, .4)
        body = blob((-5, -21), (5, -21), (6.5, -14), (6, -7), (0, -6), (-6, -7), (-6.5, -14))
    A.put(body, rp, cv, 1.1, lit=.42, fall=5, name="b")
    if apron:
        A.put(blob((-3.6, -18), (3.6, -18), (5.4, -8), (5.8, -1), (-5.8, -1), (-5.4, -8)), "lace", 0.9, .6, lit=.35, fall=5, clip="b")
    elif not skirt:
        A.put(cap([(0, -19), (0, -7)], .5), rp, 0.0, clip="b")
        for k in range(2):
            A.put(ell(1.8, -16 + 5 * k, .8), "amber", 1.0)
    for s, hnd in zip((-1, 1), hands):
        if hnd:
            A.put(taper((4.8 * s, -19), hnd, 2.4, 2.0), rp, min(1, cv + (.14 if s < 0 else -.06)), 1.0, lit=.35, fall=3)
            A.put(ell(hnd[0], hnd[1], 1.9), "skin", 0.9, .8, lit=.3, fall=2)
    if collar:
        A.put(ell(0, -21, 4, 1.8), "lace", 0.9, .7)
    A.sub(0, -28, tilt)
    if bun:
        A.put(ell(0, -8.5, 3.2), hair[0], hair[1], 1.0, lit=.4, fall=3)
    A.put(ell(0, -1.2, 7.4, 7.2), hair[0], hair[1], 1.0, lit=.35, fall=4)
    A.put(ell(0, 0.6, 6.3, 6.0), "skin", 0.80, .8, lit=.30, fall=6, name="f")
    if cap_ is None:
        A.put(blob((-6.6, -1), (-5, -6.6), (0, -7.6), (5, -6.6), (6.6, -1), (3, -4.0), (-1, -3.4)), hair[0], hair[1], 0, lit=.3, fall=3)
    for s in (-1, 1):
        A.put(ell(4.0 * s, 2.6, 1.7, 1.3), "red", 0.95, clip="f")
        if eyes == "open":
            A.put(ell(2.5 * s + look, 0.2, 1.0, 1.5), "ink", 0)
        elif eyes == "shut":
            A.put(cap([(2.6 * s - 1.3, .4), (2.6 * s, 1.1), (2.6 * s + 1.3, .4)], .45), "ink", 0)
        elif eyes == "wide":
            A.put(ell(2.6 * s, 0, 1.9, 2.1), "lace", 1.0, 0); A.put(ell(2.6 * s + look * .8, 0.2, 1.1, 1.3), "ink", 0)
    if specs:
        for s in (-1, 1):
            A.put(ell(2.6 * s, .4, 2.5) - ell(2.6 * s, .4, 1.8), "amber", 1.0)
    A.put(ell(look * .6, 2.0, 1.2, .9), "skin", 0.4)
    if beard:
        A.put(blob((-6.4, 2), (-3, 3.4), (0, 3.6), (3, 3.4), (6.4, 2), (5, 8), (0, 11.5), (-5, 8)), beard, 0.95, .9, lit=.4, fall=4)
        A.put(ell(0, 5.2, 1.5, .8), "red", 0.4)
    elif mouth == "o":
        A.put(ell(0, 4.6, 1.3, 1.5), "ink", 0)
    elif mouth == "smile":
        A.put(cap(curve([(-2.0, 4.0), (0, 5.0), (2.0, 4.0)], 3, False), .45), "red", 0.1)
    if cap_ == "night":
        A.put(strand([(0, -8), (6, -11), (11, -7), (12, 0)], 5.4, 1.2), "red", 0.7, 1.0, lit=.4, fall=4)
        A.put(cap([(-6.4, -4.6), (0, -6.6), (6.4, -4.6)], 1.6), "lace", 0.95, .8)
        A.put(ell(12, 2, 2.2), "lace", 1.0, .8)
    elif cap_ == "cook":
        for q in (-4, 4, 0):
            A.put(ell(q, -11 - (q == 0) * 1.4, 4.4), "lace", 0.95, .9, lit=.35, fall=4)
        A.put(box(-5.6, -9.4, 5.6, -4.6), "lace", 0.9, .9, lit=.2, fall=3)
    elif cap_ == "elf":
        A.put(poly([(-7.4, -3.6), (7.4, -3.6), (5, -10), (-3, -17), (-1, -10)]), "green", 0.7, 1.0, lit=.4, fall=4)
        A.put(cap([(-6.8, -3.6), (6.8, -3.6)], 1.2), "red", 0.7, .7); A.put(ell(-3, -17.4, 1.6), "amber", 1.0, .7)
        for s in (-1, 1):
            A.put(poly([(5.6 * s, -1), (11 * s, -4), (6 * s, 3)]), "skin", 0.75, .8)
    elif cap_ == "mob":
        A.put(ell(0, -5, 8, 5.4) & box(-9, -12, 9, -2.6), "lace", 0.95, .9, lit=.35, fall=4)
        A.put(cap([(-7, -2.8), (7, -2.8)], .8), "red", 0.8)
    A.o = old


CATR = "slate"


def catface(A, x, y, sc=1.0, eyes="open", tilt=0, look=0, mouth=None):
    """Her: blue, cream at the bib and muzzle, four stripes, eyes like lamps. The same drawing every time; that is the joke."""
    old = A.sub(x, y, tilt, sc)
    for s in (-1, 1):
        A.put(poly([(3.0 * s, -6.6), (9.6 * s, -14.5), (10.2 * s, -2.5)]), CATR, 0.50, 1.1, lit=.3, fall=3)
        A.put(poly([(5.4 * s, -7.0), (8.6 * s, -11.2), (8.8 * s, -5)]), "skin", 0.55)
    A.put(blob((-10.6, 0), (-9, -6), (-4, -8.6), (4, -8.6), (9, -6), (10.6, 0), (8.4, 5.6), (4, 8), (-4, 8), (-8.4, 5.6)), CATR, 0.62, 1.1, lit=.35, fall=6, name="cf")
    for k in (-3, 0, 3):
        A.put(taper((k, -9), (k * .7, -4.6 + abs(k) * .2), .9, .5), "ink", 0, clip="cf")
    for s in (-1, 1):
        for k in (0, 3):
            A.put(taper((11 * s, .4 + k), (7.8 * s, .8 + k * .8), .8, .3), "ink", 0, clip="cf")
        A.put(ell(2.3 * s, 4.2, 3.1, 2.6), "lace", 1.0, .6)
    A.put(ell(0, 6.4, 2.6, 1.8), "lace", 1.0, 0)
    A.put(poly([(-1.5, 1.4), (1.5, 1.4), (0, 3.2)]), "red", 0.95, .5)
    A.put(cap([(0, 3.4), (0, 4.6)], .35), "ink", 0)
    A.put(cap(curve([(-2.6, 5.0), (-1.2, 5.6), (0, 4.8), (1.2, 5.6), (2.6, 5.0)], 3, False), .4), "ink", 0)
    for s in (-1, 1):
        if eyes == "shut":
            A.put(cap(curve([(4.6 * s - 2.4, -1.6), (4.6 * s, -.2), (4.6 * s + 2.4, -1.6)], 3, False), .7), "ink", 0)
        else:
            A.put(ell(4.6 * s, -1.4, 2.9, 2.8 if eyes == "wide" else 2.4), "amber", 1.0, .9)
            A.put(ell(4.6 * s, -.4, 2.6, 1.4), "amber", 0.7)
            A.put(ell(4.6 * s + look, -1.4, 1.7 if eyes == "wide" else 0.8, 2.1), "ink", 0)
            A.put(ell(4.6 * s - .9, -2.5, .6), "lace", 1.0)
        for a in (-.12, .12):
            A.put(cap([(5.4 * s, 4 + a * 6), (13.5 * s, 3.4 + a * 26)], .3), "lace", 1.0)
    A.o = old


def cat(A, x, y, pose="sit", sc=1.0, eyes="open", flip=False, look=0):
    old = A.sub(x, y, 0, sc, flip)
    if pose == "sit":                                                        # upright, square to you, tail round her feet
        A.put(blob((-5.6, -20), (5.6, -20), (9.4, -11), (11.6, -4), (10, 0), (-10, 0), (-11.6, -4), (-9.4, -11)), CATR, 0.50, 1.2, lit=.38, fall=6, name="cb")
        for s in (-1, 1):
            A.put(ell(8.4 * s, -4.6, 4.4, 5.0), CATR, 0.55, 1.0, lit=.35, fall=4, clip="cb")
            for k in (0, 1):
                A.put(taper((11 * s, -12 + 3.6 * k), (7 * s, -11 + 3.6 * k), 1.0, .4), "ink", 0, clip="cb")
        A.put(blob((-4.4, -19), (4.4, -19), (4.8, -11), (0, -6), (-4.8, -11)), "lace", 0.95, 0, lit=.3, fall=5, clip="cb")
        for s in (-1, 1):
            A.put(taper((2.8 * s, -12), (3.0 * s, -1.6), 2.6, 2.6), CATR, 0.62, .9, lit=.35, fall=3)
            A.put(ell(3.2 * s, -1, 3.2, 1.9), "lace", 0.95, .8, lit=.2, fall=2)
        A.put(strand([(10, -2), (14, .4), (6, 2.2), (-4, 1.6)], 2.2, 1.7), CATR, 0.55, 1.0, lit=.35, fall=3)
        A.put(strand([(0, 2.0), (-4, 1.6)], 1.8, 1.6), "ink", 0)
        catface(A, 0, -24.5, 1.0, eyes, 0, look)
    elif pose == "loaf":                                                     # asleep, a loaf
        A.put(blob((-15, 0), (-17, -6), (-12, -13), (0, -14.5), (10, -11), (15, -4), (14, 0)), CATR, 0.55, 1.2, lit=.42, fall=7, name="cb")
        for k in range(4):
            A.put(taper((-11 + 5.4 * k, -14), (-12.4 + 5.4 * k, -7.5), 1.1, .4), "ink", 0, clip="cb")
        A.put(strand([(-14, -1), (-6, 1.4), (4, .6)], 2.4, 1.6), CATR, 0.45, 1.0, lit=.3, fall=3)
        catface(A, 10, -8, 0.88, eyes, 6)
    elif pose == "peek":                                                     # over the sill: head and two paws
        catface(A, 0, -8, 1.0, eyes, 0, look)
        for s in (-1, 1):
            A.put(ell(9.5 * s, 0, 4.0, 3.0), "lace", 0.95, 1.1, lit=.3, fall=3)
            for k in (-1.2, 1.2):
                A.put(cap([(9.5 * s + k, .4), (9.5 * s + k, 2.4)], .35), "ink", 0)
    elif pose == "walk":                                                     # past, with her tail up
        for x_, v in ((-9, .3), (8, .3), (-6, .55), (11, .55)):
            A.put(taper((x_, -9), (x_ + (1 if v > .4 else -2), -1), 2.3, 1.7), CATR, v, 1.0, lit=.3, fall=3)
            A.put(ell(x_ + (2 if v > .4 else -1), -.8, 2.4, 1.4), "lace", .95, .7)
        A.put(strand([(-12, -14), (-17, -22), (-15, -31), (-18, -35)], 2.4, 1.6), CATR, 0.5, 1.1, lit=.35, fall=3)
        A.put(blob((-14, -14), (-8, -18.5), (4, -17.5), (13, -18), (14, -10), (6, -6), (-6, -7), (-13, -8)), CATR, 0.58, 1.2, lit=.42, fall=6, name="cb")
        for k in range(4):
            A.put(taper((-9 + 5 * k, -20), (-9.6 + 5 * k, -11.5), 1.1, .4), "ink", 0, clip="cb")
        catface(A, 14, -21, 0.92, eyes, 0, look)
    A.o = old


def hearth(A, x, y, w=20, h=17, nm="hearth", rp="red"):
    """A small fireplace against the back wall: x, y the middle of its foot."""
    A.put(box(x - w / 2 - 4, y - h - 4, x + w / 2 + 4, y), rp, lambda X_, Y_: 0.42 + 0.18 * (((X_ // 4) + (Y_ // 2.4)) % 2), 1.0, lit=.3, fall=3)
    A.put(box(x - w / 2, y - h, x + w / 2, y), "dark", 0.0, .8)
    halo(A, x, y - 6, w * .95, .5)
    A.put(box(x - w / 2, y - h, x + w / 2, y), "ink", 0)
    burn(A, nm, x, y)
    A.put(cap([(x - w * .3, y - 1), (x + w * .3, y - 1.4)], 1.2), "wood", 0.5, .5)
    A.put(box(x - w / 2 - 6, y - h - 7, x + w / 2 + 6, y - h - 4), "honey", 0.62, 1.0, lit=.4, fall=2)


def fairytree(A, x, y, h=26, seed=0, r=1.3):
    """A small tree with its own bulbs."""
    w = h * .42
    A.put(box(x - 1.2, y - 5, x + 1.2, y), "wood", 0.4, .6)
    A.put(poly([(x - 3.6, y - 3), (x + 3.6, y - 3), (x + 2.8, y + 1), (x - 2.8, y + 1)]), "red", 0.7, .8)
    for k in range(4):
        ww, yy = w * (.36 + .215 * k), y - h + h * (.26 + .20 * k)
        A.put(blob((x, yy - h * .27), (x + ww * .5, yy - 2), (x + ww, yy + 1.4), (x + ww * .4, yy + .8), (x, yy + 2.4), (x - ww * .4, yy + .8), (x - ww, yy + 1.4), (x - ww * .5, yy - 2), n=3), "green", 0.45 + .1 * (k % 2), 1.0, lit=.4, fall=4)
    ox, oy, sc, a, fl = A.o
    for k in range(9):
        u = (k + 1) / 9.5
        xx = x + w * .78 * u * sin(k * 2.3)
        yy = y - h * .98 + h * .86 * u
        bulb(A, ox + sc * fl * xx, (oy + sc * yy) / A_, k + seed, k, 90, r, 1.6)
    star(A, x, y - h - 1, 3.0)


def star(A, x, y, r, rp="lamp", v=.9, out=.7):
    A.put(poly([(x + (r if k % 2 == 0 else r * .42) * sin(TAU * k / 10), y - (r if k % 2 == 0 else r * .42) * cos(TAU * k / 10)) for k in range(10)]), rp, v, out)


def night_window(A, x0, y0, x1, y1, moon=False):
    A.put(box(x0 - 1.4, y0 - 1.4, x1 + 1.4, y1 + 1.4), "lace", 0.2, .8)
    A.put(box(x0, y0, x1, y1), "night", lambda X_, Y_: 0.32 + 0.4 * (Y_ - y0) / (y1 - y0), dith=.5)
    if moon:
        A.put(ell(x1 - 4, y0 + 4, 2.4), "lace", 1.0)
    for k in range(6):
        A.dot(x0 + (k * 7.3) % (x1 - x0), y0 + (k * 4.1) % (y1 - y0), "lace", 1)
    A.put(box((x0 + x1) / 2 - .5, y0, (x0 + x1) / 2 + .5, y1), "lace", 0.6)
    A.put(box(x0, (y0 + y1) / 2 - .5, x1, (y0 + y1) / 2 + .5), "lace", 0.6)
    A.put(blob((x0, y1), (x0 + 3, y1 - 2.4), ((x0 + x1) / 2, y1 - 1.4), (x1 - 2, y1 - 2.6), (x1, y1)), "lace", 1.0)


# ------------------------------------------------------------------------------------- who lives behind what --
def stripes(k=.10, w=3.0):
    return lambda X_, Y_: k * np.sign(np.sin(X_ * TAU / w))


def spots(k=.22, w=5.0):
    return lambda X_, Y_: k * (np.hypot((X_ % w) - w / 2, ((Y_ + (np.floor(X_ / w) % 2) * w / 2) % w) - w / 2) < 1.0)


def room5(A, k=0):
    """The kitchen: the pudding is out of the pot."""
    shell(A, "honey", (30, 14), .66, floor="rose", reach=36, fv=.62)
    A.put(box(12, 10, 52, 11.6), "honey", 0.8, .8)                              # copper on a rail
    for x, r in ((15, 3.2), (45, 2.8), (51, 2.6)):
        A.put(cap([(x, 11), (x, 15)], .5), "ink", 0); A.put(ell(x, 17, r), "copper", 0.62, .9, lit=.6, fall=3)
    A.put(box(39, 23, 58, 45, 1), "slate", 0.18, 1.1, lit=.4, fall=3)            # the range
    A.put(box(42, 32, 55, 41), "ink", 0, .5); halo(A, 48, 36, 13, .5); A.put(box(42, 32, 55, 41), "ink", 0); burn(A, "range", 48.5, 41)
    for x in (44.6, 48.5, 52.4):
        A.put(cap([(x, 32), (x, 41)], .4), "slate", 0.1)
    A.put(box(43, 19.6, 53, 24, 1), "copper", 0.5, .9, lit=.5, fall=2); A.put(cap([(41.6, 19.6), (54.4, 19.6)], .8), "copper", 0.9, .6)
    for q in range(3):                                                       # steam
        A.put(strand([(45 + 3 * q, 18), (46.4 + 3 * q, 15), (44.6 + 3 * q, 12), (46 + 3 * q, 9)], .8, .4), "white", .3 + .2 * (q % 2))
    folk(A, 24, 50, 1.0, ("blue", .75), ("copper", .4), ((-10, -8), (10, -8)), apron=True, cap_="cook", mouth="o", look=.4)
    A.at(A.o[0], (A.o[1] + 3.4) / A_)
    A.put(ell(24, 41.0, 11.5, 2.6), "lace", 0.9, 1.0, lit=.3, fall=2)            # the pudding, with its holly
    A.put(ell(24, 36.0, 8.0, 6.8) & box(8, 20, 40, 40.8), "wood", 0.62, 1.1, lit=.7, fall=6)
    for x, y in ((20, 37), (27, 38), (24, 35.6), (29, 35), (21.4, 33.6)):
        A.put(ell(x, y, .7), "ink", 0)
    A.put(blob((17.0, 34), (19, 30), (24, 28.8), (29, 30), (31.0, 34), (28.2, 32.6), (26.4, 35), (24, 32.6), (21.4, 34.8), (19.6, 32.4)), "lace", 1.0, .4, lit=.2)
    for a in (-2.4, 2.4):
        A.put(blob((24, 28.4), (24 + a, 26), (24 + 2.2 * a, 26.4), (24 + 1.4 * a, 28.6), n=3), "green", 0.8, .5)
    A.put(ell(24, 27.8, 1.3), "red", 0.8, .4)


def room11(A, k=0):
    """The top of the stairs."""
    shell(A, "moss", (18, 14), .72, floor="rose", paper=stripes(.09, 5), reach=34, dado="honey")
    A.put(box(33, 13, 50, 37.4, 0) | ell(41.5, 14, 8.5, 6), "honey", .55, 1.0, lit=.4)
    A.put(box(35, 14, 48, 37.4) | ell(41.5, 14.4, 6.5, 4.8), "ink", 0)
    for q in range(5):                                                       # going down
        A.put(box(35 + q * 1.4, 37 - q * 3.4, 48, 38.4 - q * 3.4), "honey", max(0, .55 - .13 * q))
    A.put(cap([(18, 9), (18, 14)], .6), "amber", .8, .5)
    candle(A, 18, 18, 4)
    A.put(ell(18, 18.6, 3.6, 1.2), "amber", .8, .7)
    folk(A, 17, 49, .92, ("blue", .85), ("wood", .6), ((-6, -13), (7, -13)), cap_="night", mouth="o", look=.8)
    A.put(ell(24, 38.4, 2.6, 3.0), "copper", .6, .8, lit=.4); A.put(ell(24, 35, 2.2), "copper", .7, .8)          # a bear, by the arm
    A.put(ell(22.4, 33.4, .9), "copper", .6, .5); A.put(ell(25.6, 33.4, .9), "copper", .6, .5)


def room1(A, k=0):
    """Grandfather by the fire, and the paper."""
    shell(A, "rose", (44, 28), .60, floor="honey", paper=spots(.15, 6), reach=34, dado="honey")
    hearth(A, 42, 39, 15, 13)
    A.put(ell(42, 13, 5.2, 4.6), "amber", .5, .9, lit=.4); A.put(ell(42, 13, 3.8, 3.3), "slate", .4)
    for q, c in ((34, "red"), (39, "green"), (45, "red"), (50, "green")):
        A.put(blob((q, 21), (q + 2.6, 21), (q + 2.6, 25), (q + 4, 26.4), (q + 1, 27), n=3), c, .8, .7)
    A.put(blob((6, 50), (4, 34), (7, 22), (15, 18), (23, 21), (25, 34), (26, 50)), "green", .55, 1.2, lit=.4, fall=7)
    A.put(ell(6, 38, 3.4, 5), "green", .75, 1.0, lit=.4)
    folk(A, 16, 51, .94, ("blue", .7), ("lace", .6), ((-5, -12), (6, -13)), skirt=False, beard="lace", specs=True, eyes="shut", tilt=8)
    A.put(ell(25, 38, 3.4, 5), "green", .65, 1.0, lit=.4)
    A.put(poly([(8, 37), (22, 38), (23, 46), (7, 45)]), "lace", .8, .8)
    for q in range(3):
        A.put(cap([(10, 39.6 + 2 * q), (20, 40.2 + 2 * q)], .3), "ink", 0)
    for x, y, r in ((24, 14, 1.4), (27.4, 10.4, 1.9)):
        A.text(int((A.o[0] + x)), int((A.o[1] + y) / A_), "Z", "lamp", 2)


def room14(A, k=0):
    """A goose, asleep, in the best bed. It is not going to be anybody's dinner."""
    shell(A, "slate", (12, 26), .62, floor="honey", paper=spots(.2, 7), reach=34)
    A.put(box(18, 12, 60, 40, 3), "honey", .42, 1.1, lit=.4, fall=4)
    A.put(box(21, 15, 57, 38, 2), "honey", .66)
    A.put(ell(38, 29, 16, 7), "lace", .7, 1.0, lit=.3, fall=5)
    A.put(blob((26, 33), (30, 27), (40, 26), (48, 29), (50, 36), (40, 40), (28, 39)), "lace", .95, 1.1, lit=.35, fall=6)      # her breast
    A.put(strand([(38, 32), (35, 25), (36, 19), (41, 18)], 3.6, 2.8), "lace", 1.0, 1.0, lit=.35, fall=3)
    A.put(ell(41.6, 17.6, 4.4, 3.9), "lace", 1.0, 1.0, lit=.3, fall=4)
    A.put(blob((44.6, 16), (51, 18.4), (50.6, 20.4), (44.6, 20.4), n=3), "amber", .72, .9, lit=.3)
    A.put(cap([(45, 19), (50, 19.4)], .3), "ink", 0)
    A.put(cap(curve([(40.6, 16.6), (42.0, 17.6), (43.4, 16.6)], 3, False), .5), "ink", 0)
    A.put(strand([(39.6, 13.6), (33, 10), (28, 14), (27, 20)], 4.0, 1.0), "red", .72, 1.0, lit=.4, fall=4)
    A.put(cap([(36.6, 15.4), (41, 12.6), (44.4, 13.6)], 1.3), "lace", 1.0, .7); A.put(ell(27, 21.6, 1.9), "lace", 1.0, .7)
    A.put(blob((14, 52), (15, 40), (24, 35.4), (40, 37), (55, 35), (63, 42), (63, 52)), "red", .6, 1.2, lit=.35, fall=7, name="q")    # a quilt
    for a in range(6):
        for b in range(3):
            if (a + b) % 2:
                A.put(poly([(14 + 9 * a + b, 36 + 6 * b), (23 + 9 * a + b, 36 + 6 * b), (23 + 9 * a + b, 42 + 6 * b), (14 + 9 * a + b, 42 + 6 * b)]), ("amber", "green", "blue")[a % 3], .75, clip="q")
    A.put(cap([(4, 40), (13, 40)], 1.2), "honey", .7, .8); A.put(cap([(8.5, 40), (8.5, 51)], 1.2), "honey", .4, .8)
    candle(A, 8.5, 39, 5)


def room16(A, k=0):
    """The workshop: the last soldier wants a face."""
    shell(A, "moss", (30, 12), .55, floor="honey", reach=36)
    for y in (15, 24):
        A.put(box(11, y, 53, y + 1.4), "honey", .7, .6)
    for q, (x, y, rp) in enumerate(((14, 15, "red"), (19, 15, "blue"), (45, 15, "amber"), (50, 15, "red"), (13.5, 24, "amber"), (47, 24, "green"), (51, 24, "blue"))):
        if q % 2:
            A.put(ell(x, y - 2.8, 2.6), rp, .8, .8, lit=.5, fall=2)
        else:
            A.put(box(x - 2, y - 5, x + 2, y), rp, .75, .8, lit=.4, fall=2); A.put(ell(x, y - 6.6, 1.7), "skin", .9, .6)
    folk(A, 22, 49, 1.0, ("green", .62), ("copper", .55), ((-4, -12), (12, -13)), skirt=False, cap_="elf", look=1.0)
    A.put(box(4, 39, 60, 42.4), "honey", .72, 1.0, lit=.3, fall=2)
    A.put(box(7, 42.4, 57, 52.8), "honey", .25, .6)
    A.put(box(12, 45, 26, 50), "honey", .42, .8); A.put(ell(19, 47.4, 1), "amber", 1)
    # the soldier
    A.put(box(39.4, 30, 42, 39), "blue", .7, .8); A.put(box(43, 30, 45.6, 39), "blue", .5, .8)
    A.put(box(38.4, 20, 46.6, 31, 1), "red", .75, 1.0, lit=.4, fall=3); A.put(cap([(39, 23), (46, 29)], .6), "lace", 1.0)
    A.put(ell(42.5, 16.6, 3.6), "skin", 1.0, .9, lit=.2); A.put(box(39, 7, 46, 14.6, 1), "blue", .3, .9, lit=.5, fall=3); A.put(cap([(39, 14.4), (46, 14.4)], .7), "amber", 1.0)
    A.put(ell(41.2, 16.4, .7), "ink", 0)
    A.put(cap([(33.6, 35.6), (38, 27)], .55), "amber", .9, .4); A.put(ell(38.4, 26, 1.1), "ink", 0)
    for x, rp in ((49, "red"), (53, "amber"), (57, "blue")):
        A.put(box(x - 1.7, 35.4, x + 1.7, 39), "lace", .6, .7); A.put(ell(x, 35.4, 1.7, .8), rp, .9)
    oillamp(A, 30, 9)


def room22(A, k=0, cat_=True):
    """An upright piano with candles; somebody is on top of it."""
    shell(A, "rose", (32, 20), .64, floor="honey", paper=stripes(.08, 6), reach=33)
    A.put(box(12, 20, 54, 47, 1), "honey", .34, 1.2, lit=.35, fall=5)
    A.put(box(10, 17.6, 56, 20.6), "honey", .66, 1.0, lit=.4, fall=2)
    A.put(box(16, 23, 50, 31), "honey", .52, .6)
    A.put(poly([(26, 22), (41, 22), (42, 31), (25, 31)]), "lace", 1.0, .8); A.put(cap([(33.5, 22), (33.5, 31)], .4), "lace", 0)
    for y in (24.4, 26.8, 29):
        A.put(cap([(27.4, y), (32, y)], .3), "ink", 0); A.put(cap([(35, y), (40, y)], .3), "ink", 0)
    A.put(box(9, 34, 57, 38.6), "lace", 1.0, 1.0)
    for x in range(16):
        A.put(box(10.4 + 3 * x, 34, 11.0 + 3 * x, 38.6), "lace", 0)
        if x % 7 not in (2, 6):
            A.put(box(11.8 + 3 * x, 34, 13.4 + 3 * x, 36.6), "ink", 0)
    for x in (18, 48):
        candle(A, x, 30, 4, "candle" if x < 30 else "flame2")
    if cat_:
        cat(A, 34, 17.4, "loaf", .72, "shut")
    A.put(blob((21, 53), (23, 42), (33, 38), (43, 42), (45, 53)), "green", .6, 1.1, lit=.4, fall=6)                    # her back, her hair up
    for s in (-1, 1):
        A.put(taper((33 + 8 * s, 43), (33 + 15 * s, 38), 2.8, 2.0), "green", .66, 1.0, lit=.35, fall=3); A.put(ell(33 + 16 * s, 37.2, 1.9), "skin", .95, .7)
    A.put(taper((33, 41), (33, 36), 2.6, 2.4), "skin", .7, .9)
    A.put(ell(33, 31, 6.4, 6.6), "copper", .52, 1.1, lit=.45, fall=5); A.put(ell(33, 25.4, 3.6, 3.2), "copper", .66, 1.0, lit=.45, fall=3)
    A.put(cap([(29, 27.4), (37, 27.4)], .7), "red", .9, .4)


def room9(A, k=0):
    """The hall: coats, boots, and a dog who has been told there will be a walk."""
    shell(A, "honey", (32, 10), .60, floor="slate", reach=36, dado="moss", fv=.75, paper=stripes(.05, 8))
    A.put(box(12, 12.6, 52, 14), "honey", .85, .6)
    for x, rp, v in ((16, "red", .6), (23, "blue", .6), (46, "green", .6)):
        A.put(blob((x - 1.4, 14), (x + 1.4, 14), (x + 4, 19), (x + 4.4, 31), (x - 4.4, 31), (x - 4, 19)), rp, v, .9, lit=.4, fall=4)
        A.put(cap([(x, 17), (x, 30)], .4), rp, 0)
    A.put(ell(46, 13.6, 5, 1.6), "wood", .5, .8); A.put(ell(46, 12.0, 3, 2.6), "wood", .7, .8, lit=.4)
    for x in (49, 54):                                                       # wellingtons
        A.put(blob((x - 2, 36), (x + 2, 36), (x + 2, 43), (x + 5, 45.4), (x + 5, 47.4), (x - 2, 47.4), n=3), "red" if x == 49 else "red", .55 if x > 50 else .75, 1.0, lit=.5, fall=3)
    # the dog
    A.put(strand([(17, 45), (11, 43), (8, 37)], 1.8, 1.0), "copper", .7, 1.0, lit=.3)
    A.put(blob((22, 28), (32, 28), (37, 38), (37, 49), (17, 49), (17, 40)), "copper", .62, 1.2, lit=.4, fall=6)
    A.put(blob((24, 30), (30, 30), (31, 42), (27, 46), (23, 42)), "lace", .85, 0, lit=.3)
    for x in (23, 31):
        A.put(taper((x, 40), (x, 48), 2.6, 2.4), "copper", .72, .9, lit=.3, fall=3); A.put(ell(x, 49, 3.4, 2.0), "lace", .9, .8)
    A.put(ell(27, 22.6, 8, 7.4), "copper", .72, 1.1, lit=.35, fall=5)
    for s in (-1, 1):
        A.put(blob((27 + 5 * s, 17), (27 + 10 * s, 17), (27 + 12.4 * s, 25), (27 + 9.4 * s, 29), (27 + 7 * s, 23)), "copper", .3, 1.0, lit=.3, fall=3)
        A.put(ell(27 + 3.2 * s, 21, 1.7, 2.0), "ink", 0); A.put(ell(27 + 3.2 * s - .5, 20.2, .6), "lace", 1)
        A.put(cap([(27 + 1.8 * s, 17.4), (27 + 4.4 * s, 16.6)], .6), "copper", 0)
    A.put(ell(27, 26.4, 4.4, 3.6), "lace", .95, .7, lit=.2); A.put(ell(27, 24.4, 2.1, 1.5), "ink", 0)
    A.put(blob((25.4, 28.4), (28.6, 28.4), (28.2, 32.6), (27, 33.4), (25.8, 32.6), n=3), "red", .95, .7)
    A.put(cap(curve([(20, 29), (18, 33), (24, 35.6), (32, 34), (35, 29)], 4, False), .8), "red", .75, .5)       # the lead, in his mouth
    oillamp(A, 34, 8)


def room13(A, k=0):
    """The plumber. He said nine o'clock."""
    shell(A, "slate", (14, 10), .74, floor="moss", reach=40, paper=lambda X_, Y_: -.22 * (((X_ % 5) < .7) | ((Y_ % 5) < .7)), boards=False, fv=.8)
    for q, a in enumerate((-15, -9, -4, 4, 9, 14)):                           # the tap, or what was the tap
        top = 9 - abs(a) * -.25
        A.put(strand([(44, 23), (44 + a * .45, top), (44 + a * .9, top + 4), (44 + a * 1.15, 24)], 1.2, .8), "white", 1.0 if q % 2 else .5)
    A.put(box(28, 23, 60, 28, 1), "lace", .95, 1.1, lit=.3, fall=3)            # the sink
    A.put(box(42.6, 19.6, 45.4, 23.4), "amber", .8, .8)
    A.put(box(31, 28, 57, 47), "honey", .40, 1.0)
    A.put(box(33, 30, 55, 47), "ink", 0)
    A.put(cap(curve([(46, 30), (46, 35), (50, 38), (50, 46)], 4, False), 2.0), "amber", .7, .9, lit=.5, fall=2)
    # his legs and a good deal of his back
    A.put(blob((25, 41), (31, 33.6), (39, 34), (43, 40), (41, 48.6), (27, 50)), "red", .66, 1.1, lit=.35, fall=5)
    A.put(blob((22, 42), (27, 36.6), (31, 36), (31.4, 43), (30, 50), (22, 50)), "skin", .85, 1.0, lit=.25, fall=4)
    A.put(cap(curve([(28.6, 38), (26.6, 40.6), (26.4, 43.4)], 3, False), .6), "skin", 0)
    A.put(blob((14, 41), (24, 39), (27, 44), (26, 51), (14, 51)), "blue", .66, 1.1, lit=.35, fall=5)
    for y0, y1, v in ((42, 43.4, .45), (47, 48.6, .75)):
        A.put(taper((18, y0), (10, y1), 4.2, 3.4), "blue", v, 1.1, lit=.35, fall=4)
        A.put(blob((9, y1 - 3.4), (9.6, y1 + 3.2), (3, y1 + 3.2), (1.6, y1 - 5), (5, y1 - 6)), "wood", .62, 1.0, lit=.4)
    A.put(box(50, 42, 60, 51, 1), "slate", .6, 1.0, lit=.5, fall=3); A.put(ell(55, 42, 4.8, 1.4), "white", 1, .5)
    A.put(box(8, 27, 21, 36.6, 1), "red", .7, 1.0, lit=.4, fall=3); A.put(cap([(11.6, 27), (11.6, 24.4), (17.4, 24.4), (17.4, 27)], .7), "ink", 0); A.put(box(13, 30, 16, 32), "amber", 1)
    oillamp(A, 14, 9)


def room19(A, k=0):
    """Somebody who likes it cold: the window open, the fan on, an ice in a glass."""
    shell(A, "night", (44, 16), .86, floor="night", reach=44, paper=spots(.12, 8), fv=.9, ceil=.1)
    night_window(A, 36, 10, 51, 26, True)
    A.put(blob((8, 51), (5, 36), (9, 22), (20, 19), (32, 22), (35, 36), (34, 51)), "red", .55, 1.2, lit=.4, fall=7)     # his armchair
    A.put(ell(20, 43, 11.5, 9.5), "white", .95, 1.2, lit=.40, fall=9)
    A.put(ell(20, 27.6, 7.8, 7.2), "white", .98, 1.1, lit=.36, fall=7)
    for s in (-1, 1):
        A.put(ell(20 + 2.7 * s, 26, 1.1, 1.4), "ink", 0)
        A.put(ell(20 + 15 * s, 41, 3.6, 5), "red", .72, 1.0, lit=.4)
    A.put(poly([(20, 27.4), (27.4, 29.4), (20, 30)]), "amber", .75, .8)
    for q in range(5):
        A.put(ell(16.4 + 1.8 * q, 31.6 + .9 * sin(pi * q / 4), .6), "ink", 0)
    A.put(cap(curve([(13.6, 34), (20, 36.4), (26.4, 34)], 4, False), 2.0), "green", .75, 1.0, lit=.3, fall=2); A.put(taper((24, 35), (26, 44), 2.0, 2.4), "green", .6, .9)
    for y in (40, 45):
        A.put(ell(20, y, 1.1), "ink", 0)
    A.put(box(14, 13.6, 26, 21), "ink", 0, .3); A.put(cap([(11, 21), (29, 21)], 1.1), "ink", 0); A.put(cap([(14.6, 19), (25.4, 19)], .9), "red", .8)
    A.put(strand([(30, 40), (36, 37), (39, 34)], .9, .7), "wood", .6, .4)
    A.put(poly([(37, 27), (44, 27), (41.4, 33.6), (39.6, 33.6)]), "slate", .85, .8); A.put(cap([(40.5, 33.6), (40.5, 37)], .6), "slate", .9, .4)
    for x, y, rp in ((38.8, 25.6, "skin"), (42, 25.4, "lace"), (40.4, 23.4, "red")):
        A.put(ell(x, y, 2.1), rp, .95, .7, lit=.3)
    A.put(ell(53, 38, 7.4) - ell(53, 38, 6.2), "slate", .9, .8)                  # the fan
    for q in range(4):
        a = TAU * q / 4 + .4
        A.put(blob((53, 38), (53 + 5.6 * cos(a), 38 + 5.6 * sin(a)), (53 + 5 * cos(a + .7), 38 + 5 * sin(a + .7)), n=3), "slate", .75, .5)
    A.put(ell(53, 38, 1.4), "amber", .9, .5); A.put(cap([(53, 46), (53, 50)], 1.2), "slate", .5, .7)


def room7(A, k=0):
    """The toy shelf: a drum, which is a bumper, and a jack in a box who is not a relation."""
    shell(A, "moss", (32, 8), .74, floor="honey", reach=38, paper=lambda X_, Y_: .25 * (np.hypot((X_ % 8) - 4, (Y_ % 8) - 4) < 1.1), fv=.7)
    A.put(ell(22, 47, 17, 4), "ink", 0)
    A.put(box(7, 30, 37, 45) | ell(22, 45, 15, 4.4), "red", .62, 1.2, lit=.35, fall=8, name="drum")
    A.put(ell(22, 45, 15, 4.4) - ell(22, 42.6, 15.4, 4.2), "amber", .85, .5)
    for q in range(6):
        x = 8 + 5.6 * q
        A.put(cap([(x, 33), (x + 2.8, 45.4), (x + 5.6, 33)], .6), "lace", 1.0, clip="drum")
    A.put(ell(22, 30, 15.8, 5.4), "amber", .75, 1.1, lit=.4, fall=2); A.put(ell(22, 29.6, 13.6, 4.2), "lace", lambda X_, Y_: 1.0 - .4 * (Y_ > 31))
    for a, b in (((8, 15), (19, 28)), ((36, 14), (25, 28))):
        A.put(cap([a, b], .9), "honey", .8, .7); A.put(ell(*b, 2.0), "red", .8, .8, lit=.5)
    A.put(box(41, 35, 58, 50), "blue", .7, 1.2, lit=.35, fall=4); star(A, 49.5, 42.6, 4.6, "amber", .9, .6)
    A.put(poly([(41, 35), (58, 35), (61, 28), (58, 26)]), "blue", .4, 1.0)
    for q in range(4):
        A.put(ell(49.5, 33.4 - 2.6 * q, 3.2, 1.6), "amber", .5 + .25 * (q % 2), .8)
    A.put(ell(49.5, 19.6, 5.4, 5.2), "skin", .95, 1.0, lit=.3)
    for s in (-1, 1):
        A.put(ell(49.5 + 2.1 * s, 18.8, .9, 1.3), "ink", 0); A.put(ell(49.5 + 3.4 * s, 21.4, 1.2), "red", .95)
        A.put(strand([(49.5 + 3 * s, 15.4), (49.5 + 8 * s, 12), (49.5 + 9.6 * s, 17)], 2.8, .9), "red" if s < 0 else "green", .75, .9, lit=.4, fall=3); A.put(ell(49.5 + 9.6 * s, 18, 1.3), "amber", 1, .5)
        A.put(poly([(49.5, 24.6), (49.5 + 7 * s, 24), (49.5 + 4 * s, 28)]), "lace", .9, .7)
    A.put(cap(curve([(47, 22), (49.5, 23.6), (52, 22)], 3, False), .6), "red", .4); A.put(ell(49.5, 20.6, 1.1), "red", .9)


def room4(A, k=0):
    """The oven. Some of them have got out."""
    shell(A, "rose", (32, 26), .52, floor="honey", reach=34, paper=lambda X_, Y_: -.16 * ((((X_ + 3.5 * (np.floor(Y_ / 3.4) % 2)) % 7) < .7) | ((Y_ % 3.4) < .6)), fv=.66)
    A.put(box(17, 14, 47, 38) | ell(32, 15, 15, 9), "red", .30, 1.1, lit=.4)
    A.put(box(20, 16, 44, 36) | ell(32, 17, 12, 7), "ink", 0, .6)
    halo(A, 32, 28, 18, .75)
    A.put(box(21, 17, 43, 35.6) | ell(32, 18, 11, 6), "ink", 0)
    burn(A, "hearth", 32, 36)
    A.put(box(14, 36, 50, 39), "slate", .5, 1.0, lit=.4, fall=2)

    def ginger(x, y, sc, a, run, scared=False):
        old = A.sub(x, y, a, sc)
        for s in (-1, 1):
            A.put(taper((2 * s, -5), (4.6 * s, -.4 - (3 if s == run else 0)), 2.4, 2.4), "copper", .62, .9)
            A.put(taper((2.4 * s, -10), (7.4 * s, -13.0 + 3 * (s == run)), 2.0, 2.2), "copper", .62, .9)
        A.put(ell(0, -8, 3.8, 5.0), "copper", .62, .9); A.put(ell(0, -16, 4.9, 4.7), "copper", .66, 1.0, lit=.3)
        A.put(ell(0, -8, 3.6, 4.8), "copper", .62)
        for s in (-1, 1):
            A.put(ell(1.8 * s, -16.8, .9), "lace", 1.0); A.put(cap([(4.2 * s - .8, -2.6 - (2.6 if s == run else 0)), (4.2 * s + 1, -2.2 - (2.6 if s == run else 0))], .5), "lace", 1)
        A.put(ell(0, -13.6, 1.1, 1.2) if scared else cap(curve([(-2, -14.4), (0, -13.2), (2, -14.4)], 3, False), .5), "lace", 1.0)
        for q in (0, 1):
            A.put(ell(0, -9.4 + 3 * q, .8), "red", .9)
        A.o = old
    ginger(12, 51, 1.05, -8, 1)
    ginger(33, 52, 1.12, 4, -1, True)
    ginger(54, 49, .95, 14, 1)


def mouse(A, x, y, sc=1.0, coat="red", flip=False):
    old = A.sub(x, y, 0, sc, flip)
    A.put(strand([(-4, -1), (-9, 0), (-11, -4)], .7, .4), "skin", .5, .4)
    A.put(blob((-4, -10), (4, -10), (5.4, 0), (-5.4, 0)), coat, .65, .9, lit=.4, fall=3)
    for s in (-1, 1):
        A.put(ell(4 * s, -17.4, 3.2), "slate", .55, .9, lit=.3); A.put(ell(4 * s, -17, 1.9), "skin", .7)
        A.put(ell(4 * s, -6, 1.3), "skin", .9, .5)
    A.put(blob((-4.6, -13), (0, -17), (4.6, -13), (2.4, -9.4), (0, -8), (-2.4, -9.4)), "slate", .80, .9, lit=.25, fall=3)
    A.put(ell(0, -10.2, 2.2, 1.5), "lace", .9)
    for s in (-1, 1):
        A.put(ell(2.1 * s, -13.0, .9, 1.3), "ink", 0)
    A.put(ell(0, -9.0, 1.1, .9), "red", .95)
    A.o = old


def room15(A, k=0):
    """Christmas dinner, at mouse height."""
    shell(A, "honey", (30, 14), .64, floor="honey", reach=36, paper=spots(.16, 6))
    fairytree(A, 55, 42, 29, 1)
    for q in range(8):
        A.put(ell(8 + 5.4 * q, 8 + 3.4 * sin(pi * q / 7), 2.7) - ell(8 + 5.4 * q, 8 + 3.4 * sin(pi * q / 7), 1.5), ("red", "green", "amber")[q % 3], .85)
    mouse(A, 10, 41, 1.12, "blue"); mouse(A, 26.5, 39, 1.12, "green"); mouse(A, 42.5, 41, 1.12, "red", True)
    A.put(blob((1, 53), (3, 38.6), (49, 38.6), (51, 53)), "lace", .92, 1.1, lit=.3, fall=4)
    for q in range(6):
        A.put(poly([(3 + 8 * q, 41.6), (11 + 8 * q, 41.6), (7 + 8 * q, 47)]), "red", .75)
    A.put(poly([(18, 40), (35, 40), (35, 33.4), (31, 33)]), "amber", .85, 1.0, lit=.4, fall=3)                     # the cheese, carved
    for x, y in ((26, 38.4), (31, 36.4), (33, 39)):
        A.put(ell(x, y, 1.1), "amber", .3)
    for x in (9, 43):
        A.put(ell(x, 39, 4.0, 1.4), "slate", .9, .7); A.put(ell(x, 38, 1.7, 1.2), "amber", .9, .5)
    candle(A, 18, 38.6, 4); candle(A, 35.4, 34, 3, "flame2")


def room18(A, k=0):
    """Laundry day. He has only the one suit."""
    shell(A, "slate", (32, 30), .60, floor="rose", reach=38, paper=stripes(.08, 5))
    A.put(cap(curve([(3, 6), (32, 9), (61, 5)], 5, False), .4), "ink", 0)
    A.put(blob((33, 8), (47, 8), (53, 16), (56, 24), (52, 26), (47, 18), (47.6, 33), (32.4, 33), (33, 18), (28, 26), (24, 24), (27, 16)), "red", .72, 1.1, lit=.4, fall=6)
    A.put(box(31.6, 30, 48.4, 33.6, 1), "lace", 1, .8); A.put(box(32.6, 23, 47.4, 25.6), "ink", 0); A.put(box(38, 22.4, 42, 26.2), "amber", 1, .4)
    A.put(cap([(40, 9), (40, 22)], 1.2), "lace", 1.0)
    for x in (25.4, 54.4):
        A.put(ell(x, 25.4, 2.6, 2.0), "lace", 1.0, .7)
    for x in (34, 46):
        A.put(cap([(x, 6.6), (x, 9.6)], .6), "amber", 1)
    folk(A, 15, 53, 1.0, ("green", .7), ("lace", .7), ((-4, -14), (17, -10)), apron=True, bun=True, specs=True, look=.6)
    A.put(box(25, 43, 63, 45.8, 1), "lace", .8, 1.0, lit=.3); A.put(cap([(33, 46), (54, 53)], .8), "honey", .6, .6); A.put(cap([(54, 46), (33, 53)], .8), "honey", .6, .6)
    A.put(blob((30, 43), (31, 38.6), (40, 38), (44, 43)), "slate", .55, .9, lit=.5, fall=3); A.put(cap([(32.6, 37), (39, 35.8)], .9), "honey", .7, .6)
    A.put(blob((46, 43), (47, 39.4), (59, 39), (61, 43)), "red", .7, .9, lit=.4, fall=3); A.put(box(56, 38.6, 60.6, 43, 1), "lace", 1, .6)


def room6(A, k=0):
    """The attic: she is looking for one particular star."""
    shell(A, "honey", (12, 34), .52, floor="honey", reach=34, back=(11, 9, 53, 38))
    A.put(poly([(24, 6), (56, 6), (50, 28), (28, 28)]), "honey", .5, 1.0)
    A.put(poly([(26, 7), (54, 7), (48.6, 26), (29.6, 26)]), "night", lambda X_, Y_: .30 + .02 * Y_, .6, dith=.6)
    for q in range(12):
        A.dot(29 + (q * 6.7) % 20, 9 + (q * 4.3) % 15, "lace", q % 2)
    star(A, 41, 13, 3.8, "lamp", 1.0, .4)
    A.put(cap([(40, 7), (39.6, 26)], .5), "honey", .5)
    folk(A, 19, 51, .98, ("red", .7), ("amber", .55), ((-6, -12), (9, -20)), eyes="shut", look=.8, tilt=-6)
    A.put(cap([(35, 36), (30, 51)], .9), "honey", .6, .7); A.put(cap([(35, 36), (40, 51)], .9), "honey", .6, .7)
    A.put(taper((25, 32), (45, 23), 2.0, 3.4), "amber", .62, 1.1, lit=.55, fall=3); A.put(taper((43.4, 23.8), (46.4, 22.4), 3.8, 3.8), "amber", .85, .8)
    A.put(box(48, 40, 60, 50), "wood", .6, 1.0, lit=.4); A.put(box(48, 43, 60, 44.6), "amber", .6)
    candle(A, 53, 40, 4)


def room23(A, k=0):
    """A door. Behind it, a door."""
    old = A.o
    for q in range(4):
        z = .42 ** q
        A.o = (old[0] + old[2] * 22.6 * (1 - z) / .58, old[1] + old[2] * 9.0 * (1 - z) / .58, old[2] * z, old[3], old[4])
        w = ("rose", "moss", "slate", "honey")[q]
        A.put(box(0, 0, 64, 53), "ink", 0, 1.6 / z if q else 0)
        shell(A, w, (14, 14), .74, floor="honey", reach=44, paper=spots(.16, 7) if q < 2 else None)
        if q < 2:
            A.put(ell(13.6, 14, 2.4), "lamp", .9, .7)
            A.put(poly([(22.6, 8.6), (14.6, 5.6), (14.6, 42), (22.6, 37)]), ("green", "red")[q], .62, 1.1 if q == 0 else 1.6, lit=.3)
            A.put(ell(16.6, 24, 1.3 + q), "amber", 1.0, 0)
    A.o = old
    folk(A, 54, 53, .86, ("green", .7), ("copper", .6), ((-9, -17), (6, -12)), skirt=False, eyes="wide", mouth="o", look=-.9)


def room20(A, k=0):
    """Bath night, in the hat. He is singing."""
    shell(A, "slate", (32, 9), .80, floor="lace", reach=42, paper=lambda X_, Y_: -.24 * (((X_ % 6) < .7) | ((Y_ % 6) < .7)), boards=False, fv=.6)
    A.put(blob((18, 34), (18, 27), (24, 24), (40, 24), (46, 27), (46, 34)), "skin", .80, 1.1, lit=.35, fall=8)                       # shoulders
    A.put(taper((44, 28), (53, 19), 3.4, 2.8), "skin", .85, 1.1, lit=.35, fall=3); A.put(cap([(54, 18), (56, 7)], 1.0), "honey", .8, .7); A.put(ell(56, 6, 3.6, 2.2), "lace", .9, .9)
    A.put(ell(32, 17, 8.4, 8), "skin", .86, 1.1, lit=.3, fall=6)
    for s in (-1, 1):
        A.put(ell(32 + 5.6 * s, 18.6, 2.3, 1.7), "red", .95)
        A.put(cap(curve([(32 + 3.4 * s - 1.6, 16), (32 + 3.4 * s, 14.6), (32 + 3.4 * s + 1.6, 16)], 3, False), .6), "ink", 0)
        A.put(cap([(32 + 1.8 * s, 12.6), (32 + 5.4 * s, 12.2)], .9), "lace", 1)
    A.put(blob((23, 19), (28, 21), (32, 20), (36, 21), (41, 19), (41.6, 27), (37, 33), (32, 35), (27, 33), (22.4, 27)), "lace", 1.0, 1.0, lit=.35, fall=6)
    A.put(ell(32, 25.4, 2.7, 3.0), "red", .05, .5); A.put(ell(32, 27, 1.7, 1.1), "red", .95)
    A.put(ell(32, 18.6, 2.2, 1.9), "skin", .5, .6, lit=.4, fall=2)
    A.put(strand([(32, 7), (40, 4), (46, 9), (46, 16)], 6.6, 1.3), "red", .72, 1.1, lit=.4, fall=5); A.put(cap([(24.4, 10.8), (32, 8.6), (39.6, 10.8)], 2.1), "lace", 1.0, 1.0, lit=.3, fall=2); A.put(ell(46, 17.6, 2.5), "lace", 1, .8)
    A.put(blob((7, 33), (57, 33), (55, 44), (47, 48.4), (17, 48.4), (9, 44)), "lace", .95, 1.2, lit=.45, fall=8)
    A.put(cap([(6, 33), (58, 33)], 1.7), "lace", 1.0, 1.0, lit=.3, fall=2)
    for s in (-1, 1):
        A.put(blob((32 + 14 * s, 47), (32 + 20 * s, 46), (32 + 21 * s, 52), (32 + 17 * s, 52), n=3), "amber", .75, .9, lit=.4)
    for x, y, r in ((13, 30.6, 3.6), (18, 29, 3.2), (23, 31.6, 2.6), (42, 31, 3.0), (47, 29.6, 3.4), (52, 31, 3)):
        A.put(ell(x, y, r), "white", 1.0, .7, lit=.35, fall=3)
    A.put(ell(12, 24.6, 3.8, 2.8), "amber", .95, .8, lit=.3); A.put(ell(15, 21.4, 2.1), "amber", 1.0, .7); A.put(poly([(16.8, 20.8), (19.4, 21.6), (16.8, 22.4)]), "red", .9, .3); A.dot(15.4, 21, "ink", 0)
    for q, (x, y) in enumerate(((6, 9), (12, 13), (52, 40))):
        if q < 2:
            A.put(ell(x, y + 3, 1.3, 1.0), "lamp", 1); A.put(cap([(x + 1.1, y + 3), (x + 1.1, y - 2), (x + 3.4, y - 1)], .45), "lamp", 1)


ROOMS = {1: room1, 4: room4, 5: room5, 6: room6, 7: room7, 9: room9, 11: room11, 13: room13, 14: room14, 15: room15, 16: room16, 18: room18, 19: room19, 20: room20, 22: room22, 23: room23}


def opened(t, name, n, how=1.0, fn=None, extra=None, spill=1.0, without=None):
    """The sprite that covers a shut door: the room, the card's cut edge, the flap folded back, and light on the card round it.
    how < 1: ajar, and only a slice of it to be seen."""
    x, y, _ = DOORS[n]
    z = int(16 + 14 * (spill - 1))
    A = Art(max(0, x - 26), max(0, y - z), min(320, x + 90 + z), min(640, y + DH + z)).at(x, y)
    m = (A.X >= x) & (A.X < x + 64) & (A.Y >= y * A_) & (A.Y < (y + DH) * A_)
    A.names["room"] = m
    (fn or ROOMS[n])(A)
    if extra:
        extra(A)
    A.ix[~m] = 0
    if how < 1:                                                               # what the flap still covers
        cut = (A.X - x) / 64 < how if not hinge_right(n) else (A.X - x) / 64 > 1 - how
        m &= cut
        A.ix[~m] = 0
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 0) & np.roll(m, -1, 1))
    A.ix[edge] = ramp("ink")[0]
    r = np.roll(edge, 1, 0) & m & ~edge
    A.ix[r] = ramp("lace")[0]                                                # the thickness of the card
    r = np.roll(edge, 1, 1) & m & ~edge
    A.ix[r] = ramp("lace")[0]
    if spill:
        l_ = A.Y / A_
        dx = np.maximum(np.maximum(x - A.X, A.X - x - 64), 0)
        dy = np.maximum(np.maximum(y - l_, l_ - y - DH), 0)
        d = np.hypot(dx, dy) / np.where(l_ > y + DH, 11.0 * spill, 4.0 * spill ** 1.7)
        b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
        g = ~m & (d < 1) & (np.clip(1 - d, 0, 1) ** 1.1 * (0.40 if spill == 1 else 0.95) > b) & (A.ix == 0) & (A.X > 15) & (A.X < 305)
        A.ix[g] = I0["glow"] + np.clip((5.6 if spill == 1 else 7) - 5 * d, 1, 6).astype(int)[g]
    # the flap
    s = 1 if hinge_right(n) else -1
    hx = (RW if s > 0 else 0) if how >= 1 else (RW * (1 - how) if s > 0 else RW * how)
    wd = 12 if how >= 1 else -min(26, 64 * (1 - how) * .96) * 1.0
    if how >= 1:
        q = poly([(hx, 0), (hx + s * wd, -4.5), (hx + s * wd, RH + 4.5), (hx, RH)])
        A.put(Sh(tuple(np.array(q.box) + np.array([-2, 0, 4, 6])), lambda X_, Y_: q.f(X_ - 2, Y_ - 4)), "ink", 0, mask=lambda X_, Y_: (np.floor(X_) + np.floor(Y_ / A_)) % 2 < 1)
        A.put(q, "card", lambda X_, Y_: .16 + .40 * np.clip(s * (X_ - hx) / wd, 0, 1), 1.0, dith=.5)
        A.put(cap([(hx + s * wd, -4.5), (hx + s * wd, RH + 4.5)], .7), "card", 1.0)
        A.put(cap([(hx + s * 1.0, 1), (hx + s * 1.0, RH - 1)], .5), "card", 0.0)
        for k in range(4):                                                   # a verse nobody has read
            yy = 16 + 5 * k
            A.put(cap([(hx + s * 3.6, yy), (hx + s * (9.4 - (k % 2) * 1.6), yy - s * 0 + (.5 if k > 1 else -.5))], .45), "brick", .5)
        star(A, hx + s * 6.4, 8, 2.6, "ochre", .6, 0)
    A.sprite(t, name, None if without is None else ~without[A.y0:A.y0 + A.h, A.x0:A.x0 + A.w])
    return name


def room22c(A, k=0):
    """The same cat."""
    shell(A, "honey", (32, 20), .92, floor="honey", reach=34, paper=spots(.12, 7))
    halo(A, 32, 20, 24, .5)
    for s in (-1, 1):                                                        # crimson curtains, tied
        w = lambda X_, Y_: .45 + .40 * np.sin(X_ * 1.3 + .1 * Y_)            # noqa: E731
        A.put(blob((32 + 30 * s, 3), (32 + 13 * s, 3), (32 + 16 * s, 14), (32 + 25 * s, 24), (32 + 23 * s, 38), (32 + 30 * s, 40)), "red", w, 1.1)
        A.put(cap([(32 + 23 * s, 24), (32 + 30 * s, 22.6)], 1.2), "amber", .9, .7)
    A.put(box(2, 1.6, 62, 5, 1), "honey", .7, 1.0, lit=.4, fall=2)
    A.put(box(2, 45, 62, 53), "honey", .55, 1.1, lit=.4, fall=3)
    A.put(blob((7, 48), (9, 42.4), (32, 41), (55, 42.4), (57, 48), (32, 49.6)), "green", .75, 1.1, lit=.4, fall=4)
    for s in (-1, 1):
        A.put(ell(32 + 25 * s, 48, 1.8, 2.6), "amber", .9, .7)
    cat(A, 32, 47, "sit", 1.16, "shut" if k == 1 else "open", look=.0 if k != 2 else 1.4)


def bulb_row(A, x0, x1, y):
    ox, oy, sc, a, fl = A.o
    for k in range(5):
        x = x0 + (x1 - x0) * (k + .5) / 5
        bulb(A, ox + sc * x, (oy + sc * (y + 2 + 1.5 * (k % 2))) / A_, k, k, 90, 1.2, 1.8)


def hinge_right(n):
    return DOORS[n][0] < 160 and n not in (15, 6)


# ====================================================================================== the twenty-fourth ==
HX0, HX1, HY0, HY1 = 96, 224, 325, 436


def saint(A, x, y, sc=1.0, wink=False):
    """The real one, with the cat."""
    old = A.sub(x, y, 0, sc)
    for s in (-1, 1):                                                        # boots, knees
        A.put(taper((8 * s, -26), (9 * s, -12), 8.0, 6.4), "red", .55, 1.2, lit=.4, fall=6)
        A.put(blob((3 * s, -15), (15 * s, -15), (15.6 * s, -5), (19 * s, -2), (18 * s, 1), (2.6 * s, 1)), "ink", 0, 1.0)
        A.put(cap(curve([(6 * s, -13), (6.6 * s, -6)], 3, False), 1.2), "blue", .6)
        A.put(blob((2.4 * s, -18), (15.6 * s, -18), (15.8 * s, -13.6), (2.4 * s, -13.6)), "lace", .95, 1.0, lit=.4, fall=3)
    A.put(blob((-14, -56), (0, -60), (14, -56), (22, -44), (24, -30), (20, -21), (0, -18), (-20, -21), (-24, -30), (-22, -44)), "red", .66, 1.3, lit=.42, fall=12, name="coat")
    A.put(box(-3.4, -60, 3.4, -18), "lace", .95, .8, lit=.3, fall=3)
    A.put(blob((-24, -26), (0, -21.6), (24, -26), (22, -19), (0, -15.4), (-22, -19)), "lace", .95, 1.1, lit=.4, fall=4)
    A.put(blob((-24, -35), (0, -31), (24, -35), (24, -30.4), (0, -26), (-24, -30.4)), "ink", 0, .6)
    A.put(box(-5, -35, 5, -26, 1), "amber", .85, 1.0, lit=.4, fall=2); A.put(box(-2.4, -32.6, 2.4, -28.6), "ink", 0)
    # one hand up, in a white glove
    A.put(taper((18, -52), (30, -53), 7.0, 6.0), "red", .60, 1.2, lit=.42, fall=6)
    A.put(taper((30, -53), (33, -68), 6.0, 5.2), "red", .70, 1.2, lit=.42, fall=6)
    A.put(cap([(28.6, -70.4), (37.6, -69)], 2.6), "lace", .98, 1.0, lit=.4, fall=3)
    A.put(ell(33.4, -77, 5.0, 5.2), "white", .95, 1.2, lit=.45, fall=5)
    for q, an in enumerate((-22, -4, 14, 32)):
        A.put(taper((30.4 + 2.2 * q, -80), (30.4 + 2.2 * q + 6 * sin(math.radians(an)), -86.4 + .8 * abs(q - 1.4)), 1.8, 1.6), "white", .95, 1.0, lit=.4, fall=2)
    A.put(taper((29.6, -76), (25.4, -79.6), 1.9, 1.6), "white", .9, 1.0, lit=.4, fall=2)
    # the other has the list
    A.put(taper((-19, -51), (-29, -40), 7.0, 6.2), "red", .74, 1.2, lit=.42, fall=6)
    A.put(taper((-29, -40), (-23, -31), 6.0, 5.2), "red", .62, 1.2, lit=.42, fall=6)
    A.put(cap([(-26.6, -26.8), (-18.4, -30.4)], 2.4), "lace", .98, 1.0, lit=.4, fall=3)
    A.put(blob((-27, -26), (-14, -25), (-13, -12), (-14.6, 1), (-12, 8), (-26, 8), (-28, 0), (-26.6, -13)), "lace", .95, 1.1, lit=.3, fall=5)
    A.put(ell(-19, 8, 8, 2.2), "white", .5, 1.0)
    for q in range(6):
        A.put(cap([(-24, -16 + 3.8 * q), (-17 + 2 * (q % 2), -15.6 + 3.8 * q)], .55), "ink" if q != 2 else "red", 0 if q != 2 else .8)
    A.put(ell(-20, -24.6, 5.0, 4.4), "white", .95, 1.1, lit=.45, fall=4)
    for q in range(3):
        A.put(cap([(-22.6 + 2.6 * q, -24), (-22.6 + 2.6 * q, -20.4)], .4), "white", 0)
    # beard, face, hat
    A.put(blob((-15, -72), (-19, -60), (-13, -46), (0, -38), (13, -46), (19, -60), (15, -72)), "lace", .95, 1.3, lit=.42, fall=9)
    for k in range(6):
        u = -10 + 4 * k
        A.put(cap(curve([(u, -56), (u * .9 + 1, -50), (u * .7, -44.6 + abs(u) * .12)], 4, False), .5), "white", .5)
    A.put(blob((-14, -80), (0, -87), (14, -80), (14.4, -68), (9, -61), (0, -59), (-9, -61), (-14.4, -68)), "skin", .84, 1.2, lit=.34, fall=9, name="hf")
    for s in (-1, 1):
        A.put(ell(9.4 * s, -66.4, 4.2, 3.4), "red", .97, clip="hf"); A.put(ell(8.6 * s, -67.4, 1.2, .9), "skin", 1.0)
        if wink and s < 0:
            A.put(cap(curve([(-9.2, -71.8), (-5.6, -74.6), (-2.0, -71.8)], 4, False), .9), "ink", 0)
        else:
            A.put(ell(5.6 * s, -73, 3.4, 3.7), "lace", 1.0, .9); A.put(ell(5.6 * s - .4, -72.6, 2.3, 2.7), "blue", .5); A.put(ell(5.6 * s - .4, -72.6, 1.4, 1.8), "ink", 0); A.put(ell(5.6 * s - 1.2, -73.8, .8), "lace", 1.0)
        A.put(strand([(2.2 * s, -79.4), (6 * s, -81.2), (10.6 * s, -78.6)], 1.8, 1.2), "lace", 1.0, .8)
    A.put(ell(0, -55.4, 5.4, 4.2), "red", .06, .9); A.put(ell(0, -53.0, 3.6, 1.7), "red", .95); A.put(box(-3.8, -58.6, 3.8, -56.4, .5), "lace", 1.0)
    for s in (-1, 1):
        A.put(blob((0, -63.4), (6 * s, -64), (13 * s, -61), (19 * s, -64.4), (16 * s, -57.4), (8 * s, -56), (1 * s, -59.4)), "lace", 1.0, 1.1, lit=.4, fall=4)
    A.put(ell(0, -65.8, 4.0, 3.5), "skin", .55, 1.0, lit=.5, fall=4)
    A.put(blob((-14.6, -84), (-12, -94), (-2, -101), (10, -100), (19, -92), (23, -80), (20, -75), (13, -84), (0, -88)), "red", .66, 1.3, lit=.42, fall=8)
    A.put(blob((-16.4, -82), (-9, -87.6), (0, -89.4), (9, -87.6), (16.4, -82), (16.6, -77.6), (9, -82.4), (0, -84), (-9, -82.4), (-16.6, -77.6)), "lace", .97, 1.2, lit=.4, fall=4)
    A.put(ell(22.6, -73.6, 4.4), "lace", .98, 1.1, lit=.42, fall=4)
    A.o = old


def hall(A, wink=False):
    """Behind the twenty-fourth: oak, a fire one could roast an ox at, the tree, and him. 128 by 133 units."""
    W_, H_ = HX1 - HX0, (HY1 - HY0) * A_
    x0, y0, x1, y1 = 18, 14, 110, 101
    lx, ly = 34, 84                                                          # the light is the fire's

    def light(X_, Y_, k=1.0):
        return np.exp(-(np.hypot(X_ - lx, (Y_ - ly) * .9) * k / 62) ** 2) + .55 * np.exp(-(np.hypot(X_ - 96, Y_ - 56) / 34) ** 2)
    A.put(box(0, 0, W_, H_), "ink", 0)
    A.put(poly([(0, 0), (W_, 0), (x1, y0), (x0, y0)]), "honey", lambda X_, Y_: .05 + .30 * light(X_, Y_), dith=.6)
    for k in range(6):                                                       # beams
        u = k / 5
        A.put(poly([(W_ * u - 3, 0), (W_ * u + 3, 0), (x0 + (x1 - x0) * u + 2, y0), (x0 + (x1 - x0) * u - 2, y0)]), "honey", .12, .5)
    for p in ([(0, 0), (x0, y0), (x0, y1), (0, H_)], [(W_, 0), (x1, y0), (x1, y1), (W_, H_)]):
        A.put(poly(p), "honey", lambda X_, Y_: .06 + .52 * light(X_, Y_), dith=.7)
    A.put(box(x0, y0, x1, y1), "honey", lambda X_, Y_: .16 + .62 * light(X_, Y_), dith=.7)
    for a in range(6):                                                       # panelling
        for b in range(4):
            px, py = x0 + 2 + a * 15.2, y0 + 3 + b * 21
            A.put(box(px, py, px + 13, py + 18), "honey", lambda X_, Y_: .02 + .40 * light(X_, Y_), dith=.6)
            A.put(box(px + 1, py + 1.2, px + 13, py + 18), "honey", lambda X_, Y_: .22 + .72 * light(X_, Y_), dith=.6)
            A.put(box(px + 1, py + 1.2, px + 12, py + 17), "honey", lambda X_, Y_: .14 + .62 * light(X_, Y_), dith=.7)
    A.put(poly([(x0, y1), (x1, y1), (W_, H_), (0, H_)]), "honey", lambda X_, Y_: np.where((((X_ - 64) / (46 + 18 * (Y_ - y1) / (H_ - y1)) * 5) % 1) < .06, .05, .12 + .68 * light(X_, Y_)), dith=.7)
    A.put(blob((30, H_), (34, 104), (92, 104), (106, H_)), "red", lambda X_, Y_: .40 + .4 * light(X_, Y_), .8, dith=.7)                   # a rug
    A.put(cap([(35, 107), (92, 107)], 1.0), "amber", .8); A.put(cap([(32.6, 111), (95, 111)], .7), "amber", .6)
    # the fireplace
    A.put(box(6, 48, 62, 106), "slate", lambda X_, Y_: .42 + .22 * S.hash2(np.floor((X_ + 5 * (np.floor(Y_ / 7) % 2)) / 11), np.floor(Y_ / 7), 3) - .3 * ((Y_ % 7 < 1) | (((X_ + 5 * (np.floor(Y_ / 7) % 2)) % 11) < 1)), 1.4, lit=.35, fall=5)
    A.put(box(11, 66, 57, 106) | ell(34, 68, 23, 9), "ink", 0, 1.0)
    halo(A, 34, 90, 40, .9)
    A.put(box(12.4, 67, 55.6, 106) | ell(34, 69, 21.4, 8), "ink", 0)
    burn(A, "hall", 34, 104)
    for a, b, r in (((17, 103), (52, 101), 3.0), ((20, 98), (47, 102), 2.6)):
        A.put(cap([a, b], r), "wood", .45, 1.0, lit=.5, fall=3); A.put(ell(b[0], b[1], r), "amber", .3, .6)
    for x in (13, 24, 44, 55):
        A.put(cap([(x, 96), (x, 107)], 1.0), "slate", .3, .8, lit=.5); A.put(ell(x, 95, 1.8), "amber", .9, .7)
    A.put(cap([(12, 101), (56, 101)], .8), "slate", .5, .6)
    A.put(box(2, 42, 66, 49, 1), "honey", .72, 1.3, lit=.4, fall=3)
    for k in range(8):                                                       # fir along it, and four stockings
        
        for q in range(7):
            aa = -.5 + .3 * q + (pi if q % 2 else 0)
            A.put(taper((6 + 8 * k, 42), (6 + 8 * k + 6.5 * cos(aa), 42 + 4.0 * sin(aa)), 1.4, .5), "green", (.3, .55, .8)[(q + k) % 3], .3)
        A.put(ell(6 + 8 * k, 42.6, 1.5), "red", .8, .5)
    for k, rp in enumerate(("red", "green", "amber", "blue")):
        x = 10 + 14 * k
        A.put(blob((x - 2.6, 48), (x + 3, 48), (x + 3, 57), (x + 8, 60.6), (x + 5, 64), (x - 1.6, 61), n=4), rp, .72, 1.0, lit=.45, fall=4); A.put(box(x - 3.4, 47, x + 3.8, 51, 1), "lace", 1.0, .8)
    for x, h, nm in ((9, 7, "candle"), (58, 7, "flame2"), (16.6, 5, "flame2")):
        candle(A, x, 40, h, nm)
    A.put(ell(36, 25, 12, 10), "amber", .55, 1.2, lit=.45, fall=3); A.put(ell(36, 25, 9.4, 7.6), "night", .6)           # over it, a picture: a tall merry house in the snow
    A.put(poly([(30, 30), (30, 24), (33, 19), (36, 24), (39, 19), (42, 24), (42, 30)]), "red", .7, .5); A.put(box(27.6, 29.6, 44.4, 31), "lace", 1)
    for x in (31.6, 35.4, 39):
        A.put(box(x, 25, x + 2, 27.6), "amber", 1)
    # the tree
    tx, ty = 103, 116
    A.put(box(tx - 3, 98, tx + 3, 114), "wood", .5, 1.0)
    rngt = np.random.default_rng(6)
    TIER = [(9 + 4.4 * k, 32 + 13.0 * k) for k in range(6)]
    for w, y in TIER[::-1]:                                                  # from the bottom up, each a skirt of needles
        A.put(poly([(tx, y - 18), (tx + w, y + 3), (tx, y + 7), (tx - w, y + 3)]), "green", .10, 1.2)
        for q in range(int(w * 2.6)):
            u = rngt.uniform(-1, 1)
            z = rngt.uniform(0, 1) ** .7
            xx, yy = tx + u * w * z * .86, y - 16 + 19 * z + 3 * (1 - abs(u)) * z
            A.put(taper((xx, yy), (xx + u * 4.5, yy + 4.2), 1.3, .5), "green", float(np.clip(.52 - .34 * u - .1 + rngt.uniform(-.25, .25), 0, 1)))
    ox, oy, sc, a_, fl = A.o
    for k, (w, y) in enumerate(TIER):                                        # tinsel and bulbs
        c = curve([(tx - w * .70, y), (tx, y + 5.4), (tx + w * .74, y - 1.6)], 6, False)
        A.put(cap(c, .6), "amber", .9)
        for q in range(2 + k // 2):
            u = (q + .5) / (2 + k // 2)
            pt = c[int(u * (len(c) - 1))]
            bulb(A, ox + pt[0], (oy + pt[1] + 2) / A_, q + k, q + 2 * k, 90, 1.7, 3.0)
    for k in range(9):
        u = (k * .618) % 1
        yy = 34 + 66 * ((k + .5) / 9)
        xx = tx + (u - .5) * (8 + .62 * (yy - 30))
        A.put(ell(xx, yy, 2.3), ("red", "amber", "blue")[k % 3], .75, .9, lit=.6, fall=2)
    halo(A, tx, 14, 12, .5)
    star(A, tx, 13, 6.4)
    for x, y, w, h, rp, r2 in ((92, 108, 12, 10, "red", "amber"), (113, 107, 13, 14, "amber", "red"), (94, 119, 11, 12, "blue", "amber"), (106, 120, 17, 11, "green", "red")):
        A.put(box(x, y, x + w, y + h), rp, .72, 1.1, lit=.35, fall=4); A.put(box(x + w / 2 - 1.3, y, x + w / 2 + 1.3, y + h), r2, .85)
        for s in (-1, 1):
            A.put(ell(x + w / 2 + 2.6 * s, y - 1, 2.4, 1.6), r2, .9, .7, lit=.4)
    saint(A, 70, 130, 1.0, wink)
    cat(A, 25, 131, "sit", 1.0, "shut" if wink else "open", look=.6)


def hallsprites(t):
    for nm, wink in (("hall", False), ("hall-wink", True)):
        A = Art(70, 306, 250, 452).at(HX0, HY0)
        m = (A.X >= HX0) & (A.X < HX1) & (A.Y >= HY0 * A_) & (A.Y < HY1 * A_)
        A.names["room"] = m
        hall(A, wink)
        A.ix[~m] = 0
        edge = m & ~(np.roll(m, 1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 0) & np.roll(m, -1, 1))
        A.ix[edge] = ramp("ink")[0]
        A.ix[np.roll(edge, 1, 0) & m & ~edge] = ramp("lace")[0]
        w, h = HX1 - HX0, (HY1 - HY0) * A_
        b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
        l_ = A.Y / A_
        d = np.hypot(np.maximum(np.maximum(HX0 - A.X, A.X - HX1), 0), np.maximum(np.maximum(HY0 - l_, l_ - HY1), 0)) / np.where(l_ > HY1, 16, 9)
        g = ~m & (d < 1) & (np.clip(1 - d, 0, 1) * .5 > b) & (l_ < 437)
        A.ix[g] = I0["glow"] + np.clip(5.6 - 4 * d, 2, 5).astype(int)[g]
        for s, hx in ((-1, 0), (1, w)):                                      # the two leaves, swung wide
            q = poly([(hx, 0), (hx + s * 13, -9), (hx + s * 13, h + 6), (hx, h)])
            A.put(q, "brick", lambda X_, Y_, hx=hx, s=s: .30 + .34 * np.clip(s * (X_ - hx) / 13, 0, 1), 1.2)
            for y in (16, 66):
                A.put(poly([(hx + s * 3, y), (hx + s * 10.4, y - 4), (hx + s * 10.4, y + 42), (hx + s * 3, y + 40)]), "brick", .85, .6); A.put(poly([(hx + s * 4, y + 1.6), (hx + s * 9.8, y - 2), (hx + s * 9.8, y + 40), (hx + s * 4, y + 38)]), "brick", .48)
            A.put(cap([(hx + s * 13, -9), (hx + s * 13, h + 6)], .8), "card", 1.0)
        A.sprite(t, nm)


# =========================================================================================== the other ones ==
def shadows(t, P):
    """The ball behind the picture: one sprite for each place on its way down, cut to the paper it passes."""
    route = [(108, 163), (120, 164), (134, 164), (148, 164), (160, 164), (169, 168), (176, 174), (184, 183), (192, 192), (199, 203), (202, 213), (194, 215), (182, 216), (168, 216), (156, 216),
             (147, 221), (139, 231), (131, 241), (122, 252), (118, 257), (128, 263), (136, 274), (145, 286), (152, 296), (166, 298), (182, 298), (198, 298), (212, 298)]
    pts = tr(route)
    out = []
    for k, (x, y) in enumerate(pts):
        A = Art(100, 118, 220, 316)
        g = P.glass[118:316, 100:220]
        d = np.hypot(A.X - x, A.Y - y)
        b = S.bayer(A.X.shape, (slice(118, None), slice(100, None)))
        l_ = A.Y / A_
        f = np.where(l_ < 176, 0, np.where(l_ < 227, 1, 2))
        A.ix[g & (d < 13) & (d >= 9.4)] = (I0["paper"] + 3 + 3 * f)[g & (d < 13) & (d >= 9.4)]
        A.ix[g & (d < 13) & (d >= 11) & (b > .5)] = 0
        A.ix[g & (d < 9.4)] = I0["paper"]
        th = np.arctan2(A.Y - y, A.X - x) + k * .55 + d * .10                  # foil lets a little red through
        A.ix[g & (d < 8.2) & (np.sin(th * 4) > .15)] = ramp("red")[1]
        A.ix[g & (np.hypot(A.X - x + 3, A.Y - y + 3.6) < 2.0)] = ramp("red")[2]
        for back, k0 in ((1, .55), (2, .28)):                                 # it has just been there
            if k >= back:
                e = np.hypot(A.X - pts[k - back][0], A.Y - pts[k - back][1])
                w = g & (e < 9.5) & (A.ix == 0) & (k0 > b)
                A.ix[w] = I0["paper"]
        if (A.ix > 0).any():
            A.sprite(t, "shade%d" % k)
            out.append(k)
    t.shade = out


def cane(A, L=FL):
    """A candy cane on the drainpipe, hooked by its crook. +x is out along it."""
    pts = [(-1, 0), (L, 0)]
    hook = curve([(6, 0), (-3, -1), (-10, -6), (-11.6, -14), (-6, -20.5), (2.6, -19.6), (6, -12.6)], 5, False)
    body = cap(pts, 5.0) | cap(hook, 4.0)
    A.put(Sh(body.box, lambda X_, Y_: body.f(X_, Y_) - 1.0), "lace", 1.0, 1.3)
    A.put(body, "white", .95, lit=.4, fall=5)
    A.put(cap(pts, 5.0), "red", .64, lit=.45, fall=5, mask=lambda X_, Y_: ((X_ + Y_ * .9) / 11) % 1 < .5)
    A.put(cap(hook, 4.0), "red", .64, lit=.45, fall=5, mask=lambda X_, Y_: ((np.arctan2(Y_ + 10.5, X_ + 3) * 11) / 11.5) % 1 < .5)
    A.put(ell(0, 0, 2.6), "amber", .7, .9, lit=.5, fall=2)


def leak(t, n):
    """Today's door: the light behind it gets out round the edge."""
    x, y, _ = DOORS[n]
    A = Art(max(0, x - 18), max(0, y - 16), min(320, x + 82), min(640, y + DH + 16))
    l_ = A.Y / A_
    dx = np.maximum(np.maximum(x - A.X, A.X - x - 64), 0)
    dy = np.maximum(np.maximum(y - l_, l_ - y - DH), 0)
    d = np.hypot(dx, dy)
    b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
    ray = .55 + .45 * np.cos(np.arctan2(l_ - y - DH / 2, A.X - x - 32) * 26)
    m = (d > 0) & (d < 17) & (np.clip(1 - d / (9 + 8 * ray), 0, 1) ** 1.0 * .95 > b) & (A.X > 14.5) & (A.X < 305.5)
    A.ix[m] = (I0["glow"] + np.clip(7.2 - d * .36, 2, 7).astype(int))[m]
    A.ix[(d > 0) & (d < 2.2) & (A.X > 14.5) & (A.X < 305.5)] = I0["glow"] + 6
    A.sprite(t, "leak%d" % n)


def ajar(t, name, n, how, fn=None):
    """A door that somebody is opening: how much of the room there is to see."""
    x, y, _ = DOORS[n]
    s = 1 if hinge_right(n) else -1
    A = Art(max(0, x - 30), max(0, y - 14), min(320, x + 94), min(640, y + DH + 16)).at(x, y)
    m = (A.X >= x) & (A.X < x + 64) & (A.Y >= y * A_) & (A.Y < (y + DH) * A_)
    A.names["room"] = m
    (fn or ROOMS[n])(A)
    A.ix[~m] = 0
    hx = RW if s > 0 else 0
    fx = hx - s * RW * (1 - how)                                              # where the free edge has got to
    lift = 7 * min(1, how * 2.2)
    b = S.bayer(A.X.shape, (slice(A.y0, None), slice(A.x0, None)))
    l_ = A.Y / A_
    d = np.hypot(np.maximum(np.maximum(x - A.X, A.X - x - 64), 0), np.maximum(np.maximum(y - l_, l_ - y - DH), 0)) / 14
    side_ = (A.X < x + fx + 6) if s > 0 else (A.X > x + fx - 6)
    g = ~m & (d < 1) & (np.clip(1 - d, 0, 1) * .55 > b) & side_ & (A.X > 14.5) & (A.X < 305.5)
    A.ix[g] = I0["glow"] + np.clip(6.4 - 4 * d, 2, 6).astype(int)[g]
    q = poly([(hx, 0), (fx, -lift), (fx, RH + lift), (hx, RH)])
    # the front of the door goes round with it: the plate's own pixels, squeezed
    A.put(q, "ink", 0, 1.2)
    u = np.clip((A.X - x - hx) / (fx - hx + 1e-6), 0, 1)                      # 0 at the hinge
    k = 1 + 2 * lift / RH * u
    v = ((A.Y - y * A_) - RH / 2) / k + RH / 2
    on = (u > 0) & (u < 1) & (v > 0) & (v < RH)
    sx = np.clip((x + hx - s * u * 64), x, x + 63).astype(int)
    sy = np.clip(y + v / A_, y, y + DH - 1).astype(int)
    A.ix[on] = t.P.ix[sy, sx][on]
    A.put(cap([(fx, -lift), (fx, RH + lift)], 1.0), "card", 1.0, .8)
    A.sprite(t, name)


# ============================================================================================= the displays ==
def displays():
    D = []
    Xd, Yd = np.meshgrid(np.arange(64), np.arange(24))

    def new(*lines):
        d = K.dots()
        for s, y, v in lines:
            K.dot_text(d, 32, y, s, v, E.F5, True)
        return d
    # 0 the date
    d = K.dots()
    m = E.scale_mask(E.text_mask("1", E.F5), 2, 2)
    d[1:15, 50:60][m] = 15
    K.dot_text(d, 4, 4, "DEC", 15, E.F5)
    d[2:13, 24:44] = 3; d[2:4, 24:44] = 9; d[5:12, 26:42] = 0
    for k in range(8):
        d[6 + 3 * (k // 4):8 + 3 * (k // 4), 27 + 4 * (k % 4):29 + 4 * (k % 4)] = 15 if k == 0 else 5
    K.dot_text(d, 32, 17, "ONE A DAY", 9, E.F5, True)
    D.append(d)
    # 1 the score, and twenty-four doors
    d = new(("1,250,000", 1, 15))
    for k in range(24):
        x, y = 3 + 5 * (k % 12), 11 + 6 * (k // 12)
        d[y:y + 5, x:x + 4] = 13 if k < 11 else 4
        if k < 11:
            d[y + 1:y + 5, x + 1:x + 3] = 0
    D.append(d)
    # 2 the pudding
    d = K.dots()
    K.dot_text(d, 2, 2, "DOOR 5", 15, E.F5); K.dot_text(d, 2, 13, "PUDDING", 9, E.F5)
    q = np.hypot((Xd - 54) / 1.1, Yd - 14)
    d[q < 7.4] = 6; d[(q < 7.4) & (Yd < 11 + 1.6 * np.sin(Xd * 1.5))] = 15; d[4:7, 53:56] = 11; d[21:23, 45:64] = 9
    D.append(d)
    # 3 behind the picture: a stair and a shadow
    d = new(("BEHIND THE", 1, 9), ("PICTURE", 10, 15))
    for k in range(10):
        d[19 + k // 2 - 1:, 6 * k:6 * k + 6] = np.maximum(d[19 + k // 2 - 1:, 6 * k:6 * k + 6], 4)
    D.append(d)
    # 4 naughty
    d = K.dots()
    K.dot_text(d, 2, 1, "NAUGHTY", 15, E.F5); K.dot_text(d, 2, 12, "LIST", 9, E.F5)
    m = E.scale_mask(E.text_mask("1", E.F5), 2, 2)
    d[9:23, 28:38][m] = 15
    for s in (0, 1):
        x = 47 + 9 * s
        q = np.hypot(Xd - x, Yd - 14)
        d[q < 4] = 12; d[np.hypot(Xd - x + 1, Yd - 15) < 1.8] = 0
        up = (Yd - 9) - (Xd - x) * (.7 if s == 0 else -.7)
        d[(np.abs(Xd - x) < 5) & (up < 1.5)] = 0; d[(np.abs(Xd - x) < 5) & (np.abs(up) < 1.4)] = 15
    D.append(d)
    # 5 the cat
    d = K.dots()
    K.dot_text(d, 2, 1, "THAT CAT", 15, E.F5); K.dot_text(d, 2, 10, "AGAIN", 15, E.F5); K.dot_text(d, 2, 18, "7 OF 9", 7, E.F3)
    h = (np.hypot((Xd - 54) / 1.25, Yd - 16) < 6)
    for s in (-1, 1):
        h |= (Yd > 6) & (Yd < 14) & (np.abs(Xd - 54 - 5 * s) < (Yd - 6) * .45)
    d[h] = 9
    for s in (-1, 1):
        d[14:16, 54 + 3 * s - 1:54 + 3 * s + 2] = 15; d[14:16, 54 + 3 * s] = 0
    d[18, 53:56] = 15
    D.append(d)
    # 6 chocolate
    d = new(("CHOCOLATE", 2, 15), ("THANK YOU", 13, 8))
    D.append(d)
    # 7 the twenty-fourth
    d = K.dots()
    m = E.scale_mask(E.text_mask("24", E.F5), 2, 2)
    d[1:15, 2:2 + m.shape[1]][m] = 15
    K.dot_text(d, 2, 17, "COME IN", 9, E.F5)
    for k in range(4):
        w = (Yd - (1 + 4 * k)) * 1.3
        d[(Yd >= 1 + 4 * k) & (Yd < 8 + 4 * k) & (np.abs(Xd - 51) < w)] = 7
    d[19:23, 50:53] = 4
    for x, y in ((49, 8), (53, 11), (47, 14), (55, 17), (51, 5), (50, 17)):
        d[y, x] = 15
    D.append(d)
    return D


# ============================================================================================= what moves ==
def twist_frames(scene="first"):
    cols = [(226, 40, 48), (238, 62, 60), (255, 246, 228), (255, 252, 240), (236, 218, 200), (184, 22, 40)]
    return [[mood(scene, c) for c in q] for q in K.rotate(cols)]


def foot_frames(n=6):
    return [[tuple(K.lerp((110, 54, 20), (255, 240, 170), max(0, 1 - ((f - k) % n) * .3))) for k in range(n)] for f in range(n)]


def strings(P):
    """The one long string of lights: down both drainpipes, round the great door, round the shop, along the roof."""
    k = 0
    for x, s in ((98, 1), (222, -1)):
        pts = [(x + 4 * s * (1 if q % 2 else -1), 128 + 15.2 * q) for q in range(20)]
        P.put(cap(tr(curve(pts, 4, False)), .55), "ink", 0)
        for q, (a, b) in enumerate(pts):
            bulb(P, a, b, q, q, 0 if (q % 2) == (s > 0) else 180, 2.1, 4.4)
    for q in range(11):                                                       # round the door
        for x, s in ((106, 1), (214, -1)):
            bulb(P, x, 338 + 9 * q, q + (s < 0), q, 90, 1.7, 3.0)
    for q in range(18):
        bulb(P, 86 + 8.7 * q, 436.6, q, q, 90, 1.9, 3.6)
    for cx in (58, 262):
        for s in (-1, 1):
            for q in range(5):
                u = (q + .9) / 5.6
                bulb(P, cx + s * (46 * u) - s * 3, 17 + 61 * u + 7.5, q, q, 90, 1.6, 3.0)


def moving(t, P):
    """Everything that is only a palette and was not laid with the art."""
    t.flush_walls()
    # snow over the roofs, in the sky's own two tones
    sl = E.wwin(14, 12, 306, 112)
    ids = [int(v) for v in ramp("sky")]
    ix = P.ix[12:112, 14:306]
    m = np.isin(ix, ids)
    l_ = np.arange(12, 112)[:, None]
    tone = np.clip((l_ - 14) / 60 * 2 + (S.bayer(ix.shape, sl) - .5) * 1.1, 0, 1.99).astype(int)
    t.zone = "top"
    t.snowfall("snow", sl, m, [(20, 30, 74), (44, 68, 126)], tone, 12, 60, 85, 5, size=.5)
    i = t.run("foots", 6, foot_frames(), 90)                                  # footlights
    for k in range(20):
        t.lab[108:110, 100 + 6 * k:102 + 6 * k] = i + k % 6
    sl = E.wwin(86, 44, 234, 114)
    t.glint("gilt", sl, np.isin(P.ix[sl], [int(v) for v in ramp("ochre")]), (E.XW[sl] + E.YW[sl] * .6) / 90, n=3, nphase=8, ms=70, rest=14)
    t.zone = "low"
    sl = E.wwin(16, 432, 304, 640)
    t.glint("brasses", sl, np.isin(P.ix[sl], [int(v) for v in ramp("ochre")]) & ~((E.XW[sl] > 236) & (E.YW[sl] < 490 * A_)), (E.XW[sl] + E.YW[sl] * .5) / 110, n=3, nphase=8, ms=80, rest=12)
    sl = E.wwin(14, 500, 306, 640)
    d = np.hypot(E.XW[sl] - 160, (E.YW[sl] - 496 * A_) * 1.15)
    snow_ = np.isin(P.ix[500:640, 14:306], [int(v) for v in ramp("frost")])
    t.firelit("shoplight", sl, snow_ & (d < 150), np.clip(1.25 - d / 120, 0, 1), n=22, ms=95, warm=(1.34, 1.00, 0.66), low=.92, seed=4)
    t.zone = None
    sl = E.wwin(0, 0, 320, 640)
    y = E.YW[sl] / A_
    t.firelit("oak", sl, np.isin(P.ix, [int(v) for v in ramp("oak")]) & P.oak, np.clip(.30 + .8 * y / 640, 0, 1), n=12, ms=90, warm=(1.36, 1.02, .66), low=.72)


# ================================================================================================ the table ==
class Calendar(X.Yule):
    def index(self, gain=0.0):
        """What was painted as an index stays that index, though another ramp may hold a colour as near."""
        out = super().index(0.0)
        ix = self.P.ix
        keep = (self.lab == 0) & (ix > 0) & (ix < 64) & ~np.isin(ix, ramp("sky"))
        out[keep] = ix[keep]
        return out

    def colours(self, ix, zone=None):
        tab = np.zeros((256, 3), np.float32)
        tab[:len(E.TABLE)] = E.TABLE
        if zone == "low":
            tab[48:48 + len(self.low_art)] = self.low_art
        return tab[ix] / 255.0

    def flipper_frames(self, q, n=5):
        out = []
        for k in range(n):
            A = Art(max(0, int(q["piv"][0]) - 60), max(0, int(q["piv"][1]) - 56), min(320, int(q["piv"][0]) + 60), min(self.h, int(q["piv"][1]) + 56))
            a = q["rest"] + (q["up"] - q["rest"]) * k / (n - 1)
            A.at(q["piv"][0], q["piv"][1], 1, a if q["rest"] < 90 else a - 180, flip=q["rest"] >= 90)
            q["art"](A)
            ys, xs = np.nonzero(A.ix)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out.append((int(A.x0 + x0), int(A.y0 + y0), A.ix[y0:y1, x0:x1].astype(np.uint8)))
        return out

    def whole(self, idx, path, scenes=None, sx=1, sec=0.4):
        """Each scene with the doors that are open in it."""
        ims, keep = [], self.cast
        for s in [q["id"] for q in self.scenes]:
            self.cast = [tuple(c) for c in self.scene_cast.get(s, keep)]
            super().whole(idx, path, [s], sx, sec)
            ims.append(S.Image.open(path).convert("RGB"))
        self.cast = keep
        o = S.Image.new("RGB", (sum(i.width + 6 for i in ims) - 6, ims[0].height))
        for k, i in enumerate(ims):
            o.paste(i, (k * (i.width + 6), 0))
        o.save(path)


def plate(t):
    P = Art(0, 0, 320, 640)
    sky(P)
    wallwork(P)
    roof(P)
    for x0, x1 in ((14, 90), (230, 306)):                                    # the eaves: a ledge each side, open between
        P.put(lb(x0, 111, x1, 116), "wall", 0.75, 1.0, lit=.4, fall=3)
        snowcap(P, x0, x1, 112, 6, 51 + x0)
    for x in (98, 222):
        drainpipe(P, x)
    bay(P)
    frontdoor(P)
    basement(P)
    pavement(P)
    for n in DOORS:
        shutdoor(P, n)
    for k, y in enumerate(ROWS):
        for x0, x1 in ((LX0 - 5, LX1 + 4), (RX0 - 4, RX1 + 5)):
            sill(P, x0, x1, y + DH + 2, 60 + k * 2 + (x0 > 160))
    strings(P)
    street(P)
    jackbody(P)
    P.at(JX, JY)
    head(P, **POSES["calm"])
    P.at(0, 0)
    oakframe(P)
    firebough(P, 0, 320, 3, 3, sag=2, thick=4)
    for q in range(15):
        bulb(P, 12 + 21.2 * q, 9 + 1.5 * sin(q), q, q, 90, 2.0, 3.6)
    return P


def blit(t, P):
    t.lab[:] = np.where(P.ix >= 96, P.ix, 0)
    art = np.where(P.ix >= 96, 1, P.ix)
    t.rgb[:] = E.up(np.concatenate([t.colours(art[:424]), t.colours(art[424:], "low")]))


def sprites(t):
    jacks(t)
    for who, x in (("girl", 71), ("boy", 249)):
        for k in (0, 1):
            A = Art(20, 480, 300, 600).at(x, 558)
            singer(A, who, k)
            A.sprite(t, "%s%d" % (who, k))
    for n in ROOMS:
        opened(t, "open%d" % n, n)
    opened(t, "open5b", 5, spill=2.6)
    for q in t.flippers:
        if q["key"] == "left2":                                               # the flaps beside it go behind it
            ps = t.flipper_frames(q)
            for nm, k in (("c", 0), ("u", -1)):
                m = np.zeros((640, 320), bool)
                x, y, px = ps[k]
                m[y:y + px.shape[0], x:x + px.shape[1]] = px > 0
                for n in (13, 7):
                    opened(t, "open%d%s" % (n, nm), n, without=m)
    for k in range(3):
        opened(t, "cat%d" % k, 22, fn=lambda A, k=k: room22c(A, k))
    for n in (15, 5, 9, 22, 24):
        if n in DOORS:
            leak(t, n)
    for n, h in ((5, .30), (5, .68), (18, .34), (18, .46), (9, .5)):
        ajar(t, "ajar%d-%d" % (n, round(h * 100)), n, h)
    hallsprites(t)
    shadows(t, t.P)
    for k in range(3):
        A = Art(140, 560, 180, 590).at(160, 575)
        wrapper(A, k)
        A.sprite(t, "foil%d" % k)
    t.cast = ["girl0", "boy1"]


OPENIN = dict(first=[], third=[15], twelfth=[1, 14, 16, 5, 9, 13, 19, 4, 7, 6, 11, 15], night=[11, 9, 23], naughty=[], xmas=[1, 14, 16, 5, 9, 13, 19, 4, 7, 6, 23, 11, 20, 15, 18, 22])


def scenes(t):
    base = [tuple(c) for c in E.TABLE]
    names = []
    for nm, cols in COMMON:
        names += [nm] * len(cols)
    names += ["pad"] * (48 - len(names))
    for nm, cols in TOP:
        names += [nm] * len(cols)
    words = dict(third=("Lighting-up time", "The third of December, a quarter to four."), first=("The first", "Every door is shut. One of them has a light behind it."), twelfth=("The twelfth", "Dusk. Half of the house is open, and it is a warren."),
                 night=("Every window lit", "Midnight, blue as ink, and the lamps are on behind the paper."), naughty=("Naughty", "Somebody opened a door that was not today's."),
                 xmas=("The twenty-fourth", "The great doors are open and the whole card is lit by the fire inside."))
    skies = dict(third=[(12, 18, 54), (40, 52, 104)], first=[(20, 30, 74), (44, 68, 126)], twelfth=[(30, 18, 66), (84, 48, 110)], night=[(6, 8, 30), (14, 22, 62)], naughty=[(34, 8, 26), (70, 16, 34)], xmas=[(18, 20, 58), (62, 50, 96)])
    for sid in SCENES:
        m = lambda c: mood(sid, c)                                            # noqa: E731
        runs = dict(glow=(glow_frames(sid), 90), paper=(paper_frames(sid), 110), glit=(glit_frames(sid), 90 if sid != "xmas" else 60), twist=(twist_frames(sid), 130 if sid != "xmas" else 60),
                    num=(num_frames(sid, NUMC), 70), numt=(num_frames(sid, NUMT), 70), numl=(num_frames(sid, NUML), 70),
                    bulbs=t.light_frames(HUES if sid != "naughty" else [(255, 40, 30)] * 4, NPH, FUNC[sid], 24, .22), snow=(t.snow_frames(skies[sid], 12, (236, 244, 255) if sid != "naughty" else (255, 170, 150), .55, 2 if sid == "night" else 1), 85))
        runs["shoplight"] = ([[m(c) for c in q] for q in t.runs["shoplight"]["frames"]], 95)
        for q in ("gilt", "brasses"):
            runs[q] = ([[m(c) for c in f] for f in t.runs[q]["frames"]], t.runs[q]["ms"])
        runs["oak"] = ([[lampmood(sid, tuple(min(255, v * (1.18 if sid == "xmas" else .86 if sid in ("night", "naughty") else .92)) for v in c)) for c in q] for q in t.runs["oak"]["frames"]], 90)
        art = [m(c) if n in CARD + ("moon", "deer", "smoke", "plum", "sky") else lampmood(sid, c) if n not in ("black", "pad") else c for n, c in zip(names, base)]
        t.scene(sid, words[sid][0], words[sid][1], runs=runs, art=art, art_low=[m(c) for c in t.low_art])


def events(t):
    def num(d, n=36):
        out = []
        for f in range(n):
            w = 1.0 if (f // 2) % 2 or f > 14 else 0.0
            w *= min(1, (n - f) / 8)
            out.append([K.lerp((250, 226, 178), (255, 255, 200), w) if q == d else (250, 226, 178) for q in NUMC])
        return out
    gl = t.runs["glow"]["frames"]
    burst = [[tuple(min(255, v * (1.55 - .55 * f / 11)) for v in c) for c in gl[f % 16]] for f in range(12)]
    t.event("opens", "A door opens", {"num": (num(5), 70), "glow": (burst, 60)}, "Its number flashes, and the light of the room falls out on the snow.")
    red = [[(255, 40, 30) if (f // 2 + k // 2) % 2 else (70, 8, 10) for k in range(4 * NPH * 2)] for f in range(24)]
    t.event("caught", "Naughty", {"bulbs": (red, 80), "glow": ([[(c[0], c[1] * .5, c[2] * .4) for c in gl[f % 16]] for f in range(24)], 80)}, "Every bulb on the house goes red, twice.")
    fr = t.runs["bulbs"]["frames"]
    n = len(fr[0])
    t.event("yum", "Chocolate", {"bulbs": ([[tuple(K.lerp((60, 20, 10), HUES[(k // 2 // NPH)], 1.0 if (k // 2 + f) % 3 == 0 else .15)) for k in range(n)] for f in range(24)], 60),
                                 "glit": ([[(255, 255, 255) if (k + f) % 3 == 0 else (255, 214, 130) for k in range(6)] for f in range(24)], 60)}, "He has had one. Every light runs round the house.")
    pf = t.runs["paper"]["frames"]
    t.event("lamps", "Somebody goes up with a lamp", {"paper": ([[tuple(K.lerp((40, 40, 60), c, 1.0 if k == 0 or f > 4 + 7 * ((k - 1) // 3) else .25)) for k, c in enumerate(paper_frames("night")[f % 18])] for f in range(30)], 70)},
            "The storeys light one after another.")


def off(s):
    return (-60, -60, s)


def story(t):
    sh = [("shade%d" % k, 0, 0, round(.55 + .11 * i, 2), round(.66 + .11 * i, 2)) for i, k in enumerate(t.shade)]
    end = .55 + .11 * len(t.shade)
    sing = [("girl1", 0, 0, 0, .5), ("girl0", 0, 0, .5, 1.0), ("boy0", 0, 0, 0, .5), ("boy1", 0, 0, .5, 1.0), ("girl1", 0, 0, 1.0, 1.6), ("boy0", 0, 0, 1.0, 1.6)]
    t.panel("The first of December", "Twenty-four doors, all shut, and a light behind one. The cardboard Santa has your flippers for arms, and he would like your chocolate.", 440, scene="first", sec=.40, led=0, trail=3,
            ball=[(134, 566, 0), (106, 522, .22), (76, 494, .40), (104, 508, .7), (132, 548, 1.1), (140, 574, 1.35)], hide=["girl0", "boy1"], cast=[("leak15", 0, 0), ("jack-left", 0, 0)] + sing)
    t.panel("One a day", "Hit the door that is lit and it opens for good. The card is flat. What is behind it is not.", 232, scene="third", event="opens", sec=.75, trail=3,
            ball=[(104, 290, 0), (130, 300, .2), (164, 340, .55), (182, 372, .85), (188, 410, 1.1), (180, 424, 1.2), (160, 400, 1.6), (142, 424, 2.05), (134, 424, 2.4)],
            cast=[("ajar5-30", 0, 0, 0, .12), ("ajar5-68", 0, 0, .12, .28), ("open5b", 0, 0, .28, 9)], hide=["left2"])
    t.panel("Behind the picture", "The house is hollow. In at 11 it goes, and its shadow comes down the stairs behind the paper, past the tea, past the cat, looking for a way out.", 114, scene="night", sec=.92,
            ball=[(150, 116, 0), (112, 138, .22), (90, 150, .34), (62, 152, .5, 5.0), off(.5), off(round(end, 2)), (262, 306, round(end, 2), 5.0), (238, 306, round(end + .15, 2)), (222, 316, round(end + .35, 2)), (214, 330, round(end + .5, 2))],
            cast=[("open11", 0, 0), ("open9", 0, 0), ("open14", 0, 0)] + sh)
    t.panel("Out at another", "In at one door, out at 19. Some doors hold things that play: this candy cane is one more flipper, on your left key.", 300, scene="twelfth", sec=.58, trail=4, led=1, up=("left2",),
            ball=[(262, 364, 0, 6), (232, 362, .12), (178, 368, .34), (130, 372, .5), (166, 340, .7), (204, 318, .9), (216, 306, 1.1), (214, 340, 1.4), (212, 420, 1.8)],
            cast=[("open13u", 0, 0), ("open19", 0, 0), ("open4", 0, 0), ("open7u", 0, 0)])
    t.panel("Peeking", "Number 18 is not today's. It opens all the same, and pays three times over. He saw. It goes on the list.", 440, scene="naughty", event="caught", sec=.55, trail=3, led=4,
            ball=[(196, 560, 0), (214, 522, .2), (243, 494, .36), (218, 512, .6), (196, 548, 1.0), (186, 584, 1.3), (180, 588, 1.4), (196, 560, 1.6)], cast=[("ajar18-34", 0, 0, 0, .4), ("ajar18-46", 0, 0, .4, 9), ("jack-glare", 0, 0)])
    t.panel("That cat again", "By the twelfth it is a warren of your own digging. She was painted on the card once. She is behind a different door every day.", 214, scene="twelfth", sec=.8, trail=3,
            ball=[(150, 412, 0), (120, 380, .2), (112, 330, .45), (100, 296, .7), (112, 280, .9), (100, 330, 1.4), (112, 380, 1.8), (130, 408, 2.05), (150, 412, 2.2)],
            cast=[("open16", 0, 0), ("cat0", 0, 0, 0, 1.2), ("cat1", 0, 0, 1.2, 1.4), ("cat2", 0, 0, 1.4, 9), ("open5", 0, 0), ("open9", 0, 0), ("open13c", 0, 0), ("open19", 0, 0), ("open4", 0, 0), ("open7c", 0, 0)])
    scraps = []
    for q in range(5):                                                       # the foil comes out again
        for i in range(12):
            a = .66 + .14 * i
            u = i / 11
            scraps.append(("foil%d" % ((q + i) % 3), round((-1) ** q * (16 + (34 + 13 * q) * u ** .7)), round(26 - (70 + 12 * (q % 3)) * u + (76 + 8 * q) * u * u), round(a, 2), round(a + .14, 2)))
    t.panel("Chocolate", "Miss it, and it goes where he has wanted it to go since the first of the month.", 440, scene="xmas", event="yum", sec=.58, trail=2, led=6,
            ball=[(190, 510, 0), (168, 556, .3), (161, 592, .5), (160, 614, .62, 7), off(.62), off(2.4)], cast=[("jack-wide", 0, 0, 0, .62), ("jack-munch", 0, 0, .62, 1.5), ("jack-munch2", 0, 0, 1.5, 9), ("open15", 0, 0), ("open18", 0, 0)] + scraps)
    t.panel("The twenty-fourth", "The great doors, and the real thing: a fire, a tree, and him, with the cat. Then the list is read, and every peek shuts a door for good.", 294, scene="xmas", sec=.62, trail=3, led=7,
            ball=[(214, 300, 0), (218, 352, .3), (204, 400, .55), (186, 424, .72), (168, 414, .86), (150, 424, 1.0, 8), (140, 414, 1.3, 6), (140, 414, 2.4, 6)],
            hide=["left2"], cast=[("open13", 0, 0), ("open19", 0, 0), ("open4", 0, 0), ("open7", 0, 0), ("hall", 0, 0, 0, 1.6), ("hall-wink", 0, 0, 1.6, 2.0), ("hall", 0, 0, 2.0, 9)])
    t.thumb = 0
    for nm, y in (("The roof", 0), ("The stairs", 112), ("The street", 290), ("The jumping jack", 440)):
        t.view(nm, y)
    t.scene_cast = {s: [["open%d%s" % (n, "c" if n in (13, 7) else ""), 0, 0] for n in OPENIN[s]] + [["girl1", 0, 0], ["boy0", 0, 0]] + {"first": [["leak15", 0, 0]], "third": [["leak5", 0, 0]], "twelfth": [["cat0", 0, 0]], "night": [["shade9", 0, 0], ["leak5", 0, 0]], "naughty": [["ajar18-46", 0, 0], ["jack-glare", 0, 0]],
                                                                                                         "xmas": [["hall", 0, 0], ["jack-joy", 0, 0]]}[s] for s in SCENES}


def demo(t):
    """Round the table: off the arm, up the lane, in at a door, down behind the paper, out, and home."""
    t.ball([(138, 584, 0), (106, 522, .25), (76, 494, .42), (110, 516, .75), (150, 580, 1.2), (176, 586, 1.35), (184, 500, 1.6), (176, 410, 1.95), (196, 320, 2.4), (206, 230, 2.95), (190, 140, 3.7), (150, 80, 4.4), (112, 58, 5.0),
            (102, 100, 5.7), (98, 138, 6.1), (70, 152, 6.4), (108, 163, 6.8), (164, 166, 7.4), (202, 213, 8.0), (156, 216, 8.6), (118, 257, 9.2), (152, 296, 9.8), (212, 298, 10.5), (240, 300, 10.8), (216, 334, 11.2), (172, 366, 11.6), (132, 378, 11.85),
            (186, 330, 12.2), (214, 316, 12.45), (210, 420, 13.1), (200, 500, 13.6), (178, 560, 14.0), (152, 586, 14.3), (138, 584, 14.5)])
    t.flips = [(0.05, "left"), (1.4, "right"), (11.9, "left2"), (14.4, "left")]


def build(out):
    t = Calendar(NAME, COMMON, TOP, LOW, height=640, led=[(18, 8, 10), (255, 206, 110)])
    t.title = "NO PEEKING"
    t.dress("foil")
    common_runs(t)
    firelight(t)
    t.P = P = plate(t)
    blit(t, P)
    dd = displays()
    t.display(96, 57, dd, 900)
    t.display(96, 440, dd, 900)
    for x0, x1 in ((96, 106), (214, 224)):                                    # the curtains hang over the ends of the glass
        v = P.ix[57:105, x0:x1]
        w = t.lab[57:105, x0:x1]
        u = (v > 0) & (v != ramp("black")[0])
        w[u] = 0
    moving(t, P)
    t.flippers = [dict(key="left", piv=(JX - ELBOW, 588), len=FL, rest=24, up=-28, r0=6, r1=6, art=forearm),
                  dict(key="right", piv=(JX + ELBOW, 588), len=FL, rest=156, up=208, r0=6, r1=6, art=forearm),
                  dict(key="left2", piv=(100, 388), len=FL, rest=26, up=-28, r0=6, r1=6, art=cane)]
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
    t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    t.whole(idx, os.path.join(out, NAME + "-whole.png"))
    return t, idx


if __name__ == "__main__":
    main()
