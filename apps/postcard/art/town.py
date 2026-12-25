#!/usr/bin/env python3
"""THE TOWN - a card of POSTCARDS (apps/postcard/art/ARTISTS.md): FIRESIDE's town, 600 lines of it, composed anew for one glass.

The northern lights over the mountains, a great moon half behind a peak, and under them the village round its tree. What it is made of
comes from apps/fireside/art/town.py (`T` here) through a LENS, which paints a thing made in that valley's units at another size and place.
`python3 town.py` builds it; `raw` paints only (the picture before it has its colours), `plate` leaves the clips out; TOWN_TMP: where looks go.
"""
import importlib.util
import math
import os
import sys
import types

import cardkit as K
import firekit as F
import numpy as np
from firekit import (TAU, aa, along, box, circle, curve, ellipse, fbm, lerp, melt, noise, ramp, relief, rgb8, smooth, steps, taper)
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(os.path.dirname(os.path.dirname(HERE)), "fireside", "art", "town.py")
_s = importlib.util.spec_from_file_location("fs_town", _p)
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
G = T.G
TMP = os.environ.get("TOWN_TMP", "/tmp")
MOON = (241.0, 73.0, 27.0)
FA, MSA = 48, 160                                                       # the northern lights' round


# ================================================================================ the lens ==
class Lens:
    """What T paints at unit (ux, uy) comes out at pixel (px, py), k times as large. Used as `with lens:` it is a scene to T's painters."""
    now = None

    def __init__(self, s, k, u, p):
        self.s, self.k, self.u, self.p = s, k, u, p
        self.lit, self.smoke, self.fairy, self.bulbs, self.lampjobs = [], [], [], [], []

    def __enter__(self):
        Lens.now = self
        return self

    def __exit__(self, *a):
        Lens.now = None
        for q in self.lit:
            a, b = self.to(q[0], q[1]), self.to(q[2], q[3])
            self.s.lit.append((*a, *b, *q[4:]))
        for x, y, k in self.smoke:
            self.s.smoke.append((*self.to(x, y), k * self.k))
        for x, y, *q in self.fairy:
            self.s.fairy.append((*self.to(x, y), *q))
        for x, y, *q in self.bulbs:
            self.s.bulbs.append((*self.to(x, y), *q))

    def to(self, x, y):
        return (x - self.u[0]) * self.k + self.p[0], (y - self.u[1]) * self.k + self.p[1]

    def back(self, X, Y):
        return (X - self.p[0]) / self.k + self.u[0], (Y - self.p[1]) / self.k + self.u[1]

    def win(self, x0, y0, x1, y1):
        return self.s.win(*self.to(x0, y0), *self.to(x1, y1))

    def grid(self, w):
        return self.back(*self.s.grid(w))

    @property
    def rgb(self):
        return self.s.rgb

    def __getattr__(self, n):                                           # paint, shade, glow, down
        return getattr(self.s, n)


def _pil(shape, x0, y0, fn, over=3):
    q, y0 = Lens.now, y0 / 1.2                                          # (T hands over a window's corner as its units have it)

    def P(x, y):
        x, y = q.to(x, y) if q else (x, y)
        return (x - x0) * F.SS * over, (y - y0) * F.SS * over
    from PIL import ImageDraw
    h, w = shape
    im = Image.new("RGBA", (w * over, h * over), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), P)
    a = np.asarray(im, np.float32).reshape(h, over, w, over, 4) / 255.0
    al = a[..., 3].mean((1, 3))
    return (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(a[..., 3:].sum((1, 3)), 1e-6), al


# what shines on the snow: x, y, how far, how strong
LAMPS = [(152, 199, 58, 0.74), (46, 169, 27, 0.80), (96, 172, 30, 0.80), (212, 175, 30, 0.75), (246, 172, 20, 0.5), (274, 160, 20, 0.5), (91, 187, 22, 0.55), (190, 203, 22, 0.42)]


def warm(X, Y, flat=0.40):
    o = np.zeros(X.shape, np.float32)
    for x, y, r, k in LAMPS:
        d = np.hypot((X - x) / r, (Y - y) / (r * flat))
        o = 1 - (1 - o) * (1 - k * np.exp(-1.5 * d * d) * 0.95)
    return np.minimum(o, 0.55 + 0.42 * o)


def _warmth(X, Y, flat=0.42, lamps=None):
    q = Lens.now
    return warm(*(q.to(X, Y) if q else (X, Y)))


def _icefield(X, Y):
    q = Lens.now
    d = icefield(*(q.to(X, Y) if q else (X, Y)))
    return d / q.k if q else d


T.F = types.SimpleNamespace(**{k: getattr(F, k) for k in dir(F) if not k.startswith("__")})
T.F.pil, T.warmth, T.icefield = _pil, _warmth, _icefield


# ================================================================================ the sky ==
def sky(s):
    w = s.win(0, 0, 320, 150)
    X, Y = s.grid(w)
    c = ramp(["#060822", "#090d2e", "#0d1540", "#132058", "#1c3070", "#2c4688", "#40609e"], np.clip((Y - 6) / 118, 0, 1) ** 1.1)
    d = np.hypot(X - MOON[0], Y - MOON[1]) - MOON[2]
    g = np.exp(-np.maximum(d, 0) / 7) * 0.42 + np.exp(-np.maximum(d, 0) / 27) * 0.34
    c = c + (1 - c) * g[..., None] * np.array([0.42, 0.55, 0.88])
    s.paint(w, c)


def moon(s):
    keep, T.MOON = T.MOON, MOON
    T.moon(s)
    T.MOON = keep


PEAKS = [  # across, depth, height, how broad
    (0.44, 2.30, 1.30, 1.10), (0.98, 2.62, 0.80, 0.62), (2.06, 2.40, 0.96, 0.92), (-0.80, 2.60, 0.62, 0.80), (-2.45, 2.40, 0.72, 0.95), (-1.6, 2.8, 0.60, 0.8)]


def massif(s):
    """T's mountain, heights lit by the moon at the right, seen from farther off. -> the light the sky's green lays on it."""
    nz, wide, tall, foot, eye = 520, 1.20, 122.0, 126.0, 0.10
    sx = (np.arange(s.W) + 0.5) / s.W * 2 - 1
    z = np.linspace(3.5, 0.95, nz)[:, None]
    Xw = (sx[None] * z * wide).astype(np.float32)
    Z = np.broadcast_to(z, Xw.shape).astype(np.float32)

    def height(X, Z):
        base = np.zeros(X.shape, np.float32)
        wob = 0.16 * (fbm(X, Z, 0.5, 3, 3) - 0.5)
        for a, b, h, w in PEAKS:
            r_ = np.hypot(X - a + wob, (Z - b) * 0.80 + wob * 0.7) / w
            base = np.maximum(base, h * np.clip(1 - r_, 0, 1) ** 1.22 + 0.13 * h * np.exp(-(r_ * 6.0) ** 1.2))
        rough = T.ridged(X, Z, 0.52, 5, 4)
        up = np.clip(base / 0.35, 0, 1)
        return base * (0.72 + 0.50 * rough) + 0.050 * up * (T.ridged(X, Z, 0.17, 9, 2) - 0.4) + 0.055 * smooth(1.0, 1.9, Z) * fbm(X, Z, (0.3, 0.7), 21, 2)
    H = height(Xw, Z)
    e = 0.02
    hx, hz = (height(Xw + e, Z) - H) / e, (height(Xw, Z + e) - H) / e
    n = np.sqrt(hx * hx + hz * hz + 1)
    L = np.array([0.80, 0.50, 0.34])
    L = L / np.sqrt((L ** 2).sum())
    lit = np.clip((-hx * L[0] + L[1] + hz * L[2] * 0.9) / n, 0, 1)
    green = np.clip((hx * 0.62 + 0.40 + hz * 0.45) / n, 0, 1)
    rock = smooth(0.40, 0.31, 1 / n + 0.12 * (fbm(Xw, Z, 0.08, 31, 2) - 0.5)) * smooth(0.10, 0.25, H)
    snow_ = ramp(["#121c50", "#1f3074", "#36509e", "#5f7cc4", "#94b0e4", "#cadafa", "#f6faff"], steps(np.clip(0.08 + 0.98 * lit ** 1.15, 0, 1), 8, 0.4))
    stone = ramp(["#0f1238", "#1f2450", "#383c6c", "#5e5e88"], steps(np.clip(0.08 + 0.75 * lit, 0, 1), 5, 0.4))
    c = lerp(snow_, stone, rock * 0.85)
    c = lerp(c, rgb8("#3c50a0"), smooth(1.6, 3.5, Z) * 0.26)
    gl = green ** 1.6 * (1 - lit) * smooth(0.10, 0.60, H) * (1 - 0.5 * rock)
    row = np.clip((foot - (H - eye) / Z * tall) * F.SS, 0, s.H).astype(np.int32)
    lo, hi = 40 * F.SS, 130 * F.SS
    out = np.zeros((hi - lo, s.W), np.int32) - 1
    rows = np.arange(lo, hi)[:, None]
    for k in range(nz):
        out[rows >= row[k][None]] = k
    cols = np.broadcast_to(np.arange(s.W)[None], out.shape)
    on = out >= 0
    i = np.maximum(out, 0)
    pic = c[i, cols]
    edge = np.zeros(out.shape, np.float32)
    edge[2:] = ((out[2:] - out[:-2]) < -22) | (on[2:] & ~on[:-2])
    pic = lerp(pic, rgb8("#eef4ff"), edge * smooth(0.30, 0.65, lit[i, cols]) * 0.7)
    w = (slice(lo, hi), slice(0, s.W))
    X, Y = s.grid(w)
    west = smooth(175, 110, X)[..., None]                               # over there the moon does little, and the green lights do the rest
    pic = pic * (1 - west * np.array([0.50, 0.42, 0.26])) * lerp(1.0 + 0 * pic[..., 0], 0.42 + 0.72 * lit[i, cols], west[..., 0])[..., None]
    s.paint(w, pic, on.astype(np.float32))
    s.maps["alp"] = np.zeros((s.H, s.W), np.float32)
    s.maps["alp"][w] = on
    s.maps["green"] = np.zeros((s.H, s.W), np.float32)
    s.maps["green"][w] = gl[i, cols] * on


def firs(s, x0, x1, crest, h, gap, seed, **k):
    """A wood's edge: four kinds of fir on whole pixels, so that a tree that has stood before costs the disk little."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        q = int(rng.integers(0, 4))
        hh = round(h * (0.72, 0.90, 1.04, 1.22)[q])
        T.pine(s, math.floor(x) + 0.5, math.floor(crest(x) + rng.uniform(-1, 2)), hh, hh * (0.31, 0.28, 0.30, 0.27)[q], 1000 + 7 * q, **k)
        x += gap * rng.uniform(0.6, 1.4)


# ============================================================================= the valley ==
TIERS = [  # x, base, size, wall, chimney: the town that climbs the hill, far ones first
    (171, 126, 0.40, "red", 0), (193, 123, 0.40, "log", 1), (215, 122, 0.42, "ochre", 0), (238, 124, 0.42, "cream", 0), (261, 127, 0.42, "red", 0), (284, 131, 0.44, "log", 1),
    (112, 134, 0.46, "ochre", 0), (186, 140, 0.56, "cream", 1), (213, 137, 0.56, "red", 0), (240, 139, 0.58, "blue", 0), (268, 143, 0.58, "ochre", 1), (296, 147, 0.58, "log", 0)]


def lay(s, land, fn, *a, **k):
    """Paint, and note that it is snow and ice that light falls on (land), or that something stands there now."""
    was = s.rgb.copy()
    fn(*a, **k)
    s.land[s.down((np.abs(s.rgb - was).max(-1) > 0.004).astype(np.float32)) > 0.4] = land


def village(s):
    w = s.win(0, 100, 320, 150)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#46569c"), smooth(100, 122, Y) * 0.55)
    hill = lambda x: 122 - 8 * math.exp(-((x - 225) / 60.0) ** 2) + 2 * math.sin(x / 17.0)  # noqa: E731
    firs(s, -3, 324, lambda x: hill(x) - 4, 12, 4.4, 3, dim=0.55, haze="#46569c", snow=0.6)
    firs(s, -3, 324, lambda x: hill(x) + 2, 15, 5.6, 4, dim=0.32, haze="#34448a", snow=0.7)
    lay(s, True, T.ground, s, [(-5, 128), (50, 128), (100, 127), (140, 122), (190, 115), (230, 114), (280, 119), (325, 124)], 190, 11, tone=0.46, fall=0.30)
    for x, y, k, wall, ch in TIERS:
        W = 23 * k
        lay(s, False, T.cabin, s, x - W / 2, y, W, 17 * k, 13 * k, 15 * k, seed=int(x), sp=2.7 * k, wall=wall, windows=((0.27, 0.30, 5.6 * k, 6.4 * k), (0.73, 0.30, 5.6 * k, 6.4 * k), (0.5, 1.22, 4.6 * k, 5.0 * k)), side=(0.5,), sw=(5.0 * k, 5.8 * k),
                ov=2.6 * k, thick=4.8 * k, chimney=0.55 if ch else None, ck=0.92 * k, dim=0.14 * (0.75 - k) / 0.35, smoke=ch and k > 0.5)
    for x, y, h, wd, sd in ((157, 130, 20, 6, 81), (226, 133, 18, 5, 83), (251, 134, 20, 6, 84), (200, 146, 22, 7, 85), (282, 150, 24, 7, 87), (124, 141, 22, 7, 88), (90, 137, 20, 6, 89), (106, 143, 18, 6, 90), (228, 152, 24, 7, 91)):
        lay(s, False, T.pine, s, x, y, h, wd, sd, dim=0.12)
    lay(s, True, T.ground, s, [(-5, 143), (40, 142), (90, 146), (150, 146), (210, 150), (270, 153), (325, 149)], 200, 12, tone=0.46, fall=0.3)
    with Lens(s, 0.86, (38, G + 104), (32, 167)) as q:
        lay(s, False, T.church, q, 38, G + 104)
    s.clock = q.to(*T.CLOCK[:2]) + (T.CLOCK[2] * q.k,)
    lay(s, False, T.pine, s, 88, 163, 27, 8, 64)
    lay(s, False, T.pine, s, 187, 167, 34, 10, 61)
    lay(s, True, T.ground, s, [(-5, 167), (30, 169), (70, 168), (120, 171), (180, 169), (230, 171), (280, 167), (325, 170)], 236, 13, tone=0.45, fall=0.10)
    lay(s, False, T.cabin, s, 262, 163, 21, 20, 12, 13, seed=6, sp=2.4, wall="red", windows=((0.5, 0.30, 6, 6),), side=(0.5,), thick=3.8, chimney=0.4, shut=("#0c2c2c", "#2c6c58", "#5ca880"), ck=0.85)
    lay(s, False, T.pine, s, 257, 167, 38, 11, 65)
    with Lens(s, 0.86, (84, G + 125), (84, 176)) as q:
        lay(s, False, T.bakery, q, 84, G + 125)
    with Lens(s, 0.86, (222, G + 134), (193, 178)) as q:
        lay(s, False, T.cabin, q, 222, G + 134, 36, 30, 18, 19, seed=7, windows=((0.23, 0.34, 7, 7.5), (0.5, 1.20, 5.4, 5.4)), door=(0.68, 8, 12.8), side=(0.30, 0.72), chimney=0.55, shut=("#4a1018", "#a02828", "#d85c40"), lamps=6)


# --------------------------------------------------------------------------------- the ice --
def icefield(X, Y):
    pond = ellipse(X, Y, (82, 203), 58, 13.5)
    st = np.array(curve([(112, 209), (138, 214), (156, 221), (166, 232), (168, 250)], 8))
    d = np.full(X.shape, 1e9, np.float32)
    for k, (a, b) in enumerate(zip(st, st[1:])):
        f = k / (len(st) - 1.0)
        d = np.minimum(d, taper(X, Y, a, b, 7 + 8 * f, 7 + 8 * (f + 1.0 / len(st))))
    return melt(pond, d, 8) + (noise(X, Y, (13, 5), 3) - 0.5) * 2.2


def ice(s):
    w = s.win(9, 182, 210, 240)
    X, Y = s.grid(w)
    d = icefield(X, Y)
    far = icefield(X, Y - 3.0)
    drift = 1.4 * (noise(X, X * 0, (9, 1), 14) - 0.5)
    s.paint(w, T.lamplight(ramp(T.SNOW, 0.86 - 0.25 * smooth(0, 5, d)), warm(X, Y) * 0.8), aa(d - 2.8 - drift, 2.0))
    s.paint(w, rgb8("#131c4a"), aa(d - 0.6))
    n = fbm(X + 0.6 * Y, Y, (46, 6), 6, 3)
    t = 0.50 - 0.20 * smooth(190, 222, Y) + 0.18 * (n - 0.5) - 0.20 * smooth(44, 16, X)
    c = ramp(["#04203a", "#083a5a", "#12587c", "#2c80a0", "#6cbcd0", "#d8f6f6"], steps(t, 14, 0.9))
    for pts in ([(38, 204), (58, 201), (76, 206), (98, 202), (118, 207)], [(66, 194), (76, 206), (72, 215)], [(98, 202), (106, 195), (122, 198)]):
        e, _, sd = along(X, Y, curve(pts, 5))
        c = lerp(c, rgb8("#c4f0f4"), aa(e - 0.25, 0.7) * 0.5 * (0.5 + 0.5 * noise(X, Y, (12, 6), 4)))
    rng = np.random.default_rng(5)
    cut_ = np.zeros(X.shape, np.float32)
    for _ in range(9):                                                   # what the skates have written
        cx, cy, a, b = rng.uniform(52, 112), rng.uniform(197, 211), rng.uniform(8, 24), rng.uniform(2, 5)
        on = np.cos(np.arctan2((Y - cy) / b, (X - cx) / a) - rng.uniform(-3, 3)) > rng.uniform(-0.3, 0.6)
        cut_ = np.maximum(cut_, aa(np.abs(ellipse(X, Y, (cx, cy), a, b)) - 0.22, 0.6) * on)
    c = lerp(c, rgb8("#d4f4fa"), cut_ * 0.45)
    s.paint(w, c, aa(d))
    s.paint(w, rgb8("#0b1536"), aa(d) * aa(-far) * 0.70)
    for x, y, a in ((26, 211, 3.6), (32, 214, 2.4), (134, 206, 2.6), (118, 217, 3.2), (30, 197, 2.4), (187, 229, 3.0)):
        e = ellipse(X, Y, (x, y), a, a * 0.66) + (noise(X, Y, (2.4, 2), int(x)) - 0.5) * 0.9
        s.paint(w, rgb8("#0a0e28"), aa(e - 0.7))
        s.paint(w, ramp(["#1a1c3a", "#3c4268", "#7a80a4", "#b0b0c4"], relief(e, a, (0.5, -0.9))), aa(e))
        q = np.maximum(e - 0.2, Y - y + a * 0.18 + 0.5 * np.sin(X * 1.3))
        s.paint(w, T.lamplight(ramp(T.SNOW, 0.62 + 0.5 * (relief(q, a * 0.6, (0.4, -1)) - 0.4)), warm(X, Y) * 0.6), aa(q))


SNOWK = 0.92                                                            # the snowman
SNOWAT = (263.0, 233.0)


def post(s, q):
    """A street lamp; its iron is kept out of what moves about it."""
    x, y, h, big = q
    T.lantern(s, x, y, h, big)
    w = s.win(x - 8, y - h - 11, x + 8, y + 3)
    a = s.down(T.lamp_iron(*s.grid(w), x, y, h, big, 1.0)[1]) > 0.5
    s.iron[s.small(w)] |= a
    s.land[s.small(w)] &= ~a


def square(s):
    lay(s, True, T.path, s, [(196, 222), (192, 212), (180, 206), (166, 204)], 6, 5)
    lay(s, True, T.path, s, [(190, 208), (206, 198), (216, 188), (217, 178)], 5, 3.2)
    lay(s, True, T.path, s, [(130, 200), (112, 190), (104, 180)], 4.4, 3.0)
    lay(s, True, T.path, s, [(108, 188), (84, 182), (58, 176), (45, 168)], 4.2, 2.6)
    lay(s, True, ice, s)
    with Lens(s, 0.87, (153, G + 161), (152, 198)) as q:
        lay(s, False, fir, q)
    s.posts = [(189, 203, 22, 0.86), (87, 189, 19, 0.76), (129, 228, 25, 0.96), (198, 228, 25, 0.96)]
    s.iron = np.zeros((240, 320), bool)
    for q in s.posts[:2]:
        post(s, q)
    with Lens(s, 0.86, (146, G + 212), (163, 228)) as q:
        lay(s, False, T.bridge, q)
    for q in s.posts[2:]:
        post(s, q)
    lay(s, True, T.ground, s, [(-5, 212), (30, 216), (60, 222), (90, 229), (106, 238), (112, 252), (190, 252), (198, 236), (216, 229), (245, 225), (290, 223), (325, 220)], 240, 14, tone=0.50, fall=0.60, rim=0.42)
    big = dict(most=8, snow=0.92, haze="#0a1030", green=("#040a18", "#081626", "#0f2832", "#1a4444", "#2e6858"), white=("#1c2c62", "#3c5698", "#7090cc", "#aac2ee", "#e8f0ff"))
    before = s.rgb.copy()
    lay(s, False, T.pine, s, 8, 236, 122, 30, 101, tiers=8, dim=0.10, **big)
    lay(s, False, T.pine, s, 314, 236, 132, 30, 102, tiers=8, dim=0.10, **big)
    s.near = s.down((np.abs(s.rgb - before).max(-1) > 0.01).astype(np.float32)) > 0.3


def fir(s, x=153.0, y=G + 161, h=106.0, w=35.0):
    """The town's tree (T.bigfir, by night): dark within, so that its lights are what is seen of it. They are s.bulbs, and move."""
    q = s.win(x - 70, y - h - 14, x + 70, y + 12)
    X, Y = s.grid(q)
    s.shade(q, 0.62 * smooth(1.05, 0.55, np.hypot((X - x - 1) / (w * 1.12), (Y - y + 1) / 7.5)), (0.10, 0.06, 0.16))
    e = box(X, Y, x - 5, y - 4, x + 5, y + 3.4, 1.5)
    s.paint(q, rgb8("#1a0c12"), aa(e - 0.8))
    s.paint(q, ramp(["#4a2414", "#9a5a2c", "#e0a05c"], 0.55 + 0.3 * np.sin(X * 2.6) - 0.35 * (np.abs(Y - y - 0.8) < 0.7)), aa(e))
    T.pine(s, x, y, h * 0.985, w, 90, tiers=9, snow=0.40, most=13, tip=False, green=("#030c10", "#07201c", "#0e3a2e", "#1c5c46", "#3a8660"), white=("#182c58", "#2a4478", "#46609c", "#6e8ac0", "#a4bce4"))
    rows = 7
    for k in range(rows):
        f = (k + 0.62) / rows
        yy = y - h * 0.93 + h * 0.90 * f
        half = w * (f ** 0.95) * 0.90
        a, b = (x - half, yy - 1.5), (x + half, yy - 3.5)
        sag = 3.0 + half * 0.20
        on = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u))  # noqa: E731,B023
        dd, ss, _ = along(X, Y, [on(u) for u in np.linspace(0, 1, 25)])
        ln = ss.max()
        s.paint(q, rgb8("#08140e"), aa(dd - 1.1) * 0.6)
        s.paint(q, ramp(["#6a3c10", "#c88a28", "#ffe08c"], 0.5 + 0.5 * np.sin(ss * 1.9)), aa(dd - 0.55))
        m = max(2, int(ln / 9.4) + 1)
        for j in range(m):
            px, py = on((j + 0.5) / m)
            s.bulbs.append((px, py + 1.4, k, j))
        for j in range(max(1, m - 1)):
            px, py = on((j + 1.0) / m)
            py += 5.6
            if py > y - 4 or k == 0 or (j + k) % 2:
                continue
            rr = 1.7 + 0.9 * f
            e = circle(X, Y, (px, py), rr)
            col = [("#4a0818", "#b01828", "#ff6a58", "#ffe8e0"), ("#5a3408", "#c8841c", "#ffd058", "#fffbe0"), ("#141a50", "#3850b8", "#88acff", "#f0f6ff")][(j // 2 + k) % 3]
            s.paint(q, rgb8("#060a14"), aa(e - 0.6) * 0.85)
            s.paint(q, ramp(col, 0.88 - np.hypot(X - px - rr * 0.30, Y - py + rr * 0.32) / (rr * 1.65)), aa(e))
    for gx, gy, a, b, c, rb in ((131, 5.0, 8, 6, ("#5a0c1c", "#c02430", "#ff6a58"), ("#c08018", "#fff0a0")), (141.5, 6.0, 7, 8.0, ("#0c3a30", "#1f8058", "#78d8a0"), ("#a01828", "#ff6a60")),
                                (166, 5.6, 9, 5.5, ("#14246c", "#3458cc", "#8cb4ff"), ("#d0d8f0", "#ffffff")), (175.5, 4.0, 6, 6.5, ("#6a3a08", "#e0a030", "#fff0a0"), ("#a01828", "#ff6a60"))):
        T.gift(s, gx, y + gy, a, b, c, rb, int(gx))
    T.bigstar(s, x, y - h - 1.0, 8.4)


def footing(s):
    w = s.win(SNOWAT[0] - 38, SNOWAT[1] - 14, 320, 240)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#0a1236"), np.clip(aa(ellipse(X, Y, (SNOWAT[0] + 16, SNOWAT[1]), 36, 5, 4), 7.0) * 0.62, 0, 1))
    s.paint(w, rgb8("#070d2a"), aa(ellipse(X, Y, (SNOWAT[0] + 1, SNOWAT[1] + 0.4), 21.5, 3.2), 2.4) * 0.75)


def finish(s):
    """The corners fall away, and the pools are gold."""
    X, Y = s.grid()
    m = (warm(X, Y) * (1 - 0.8 * np.repeat(np.repeat(s.iron, F.SS, 0), F.SS, 1)))[..., None]
    s.rgb[:] = np.clip(s.rgb * (1 + 0.24 * m) + 0.045 * m * T.WARM, 0, 1)
    v = smooth(0.80, 1.30, np.hypot((X - 160) / 176, (Y - 128) / 150)) * smooth(90, 150, Y)
    s.shade(s.all, v * 0.45, (0.02, 0.022, 0.10))


def world(s):
    s.lit, s.smoke, s.fairy, s.bulbs, s.lampjobs = [], [], [], [], []
    sky(s)
    moon(s)
    before = s.rgb.copy()
    s.land = np.zeros((240, 320), bool)
    massif(s)
    alone = s.rgb.copy()
    village(s)
    square(s)
    s.maps["green"] *= np.abs(s.rgb - alone).max(-1) < 0.01
    X, Y = s.grid()
    s.icy = s.land & (s.down(aa(icefield(X, Y))) > 0.5)
    s.peak = s.down(s.maps["green"]) > 0.01
    finish(s)
    footing(s)
    X, Y = s.grid()
    s.star = s.down(aa(circle(X, Y, (152, 104.6), 6.0))) > 0.5
    s.open = np.abs(s.rgb - before).max(-1) < 0.02                      # where the sky is still to be seen (master)
    s.sky = s.down(s.open.astype(np.float32)) > 0.9


# ============================================================================= what moves by palette ==
def curtains(X, Y, k):
    """The northern lights at step k of FA: folds that travel along two curtains, their feet rising and falling as they pass. -> rgb light"""
    out = np.zeros(X.shape + (3,), np.float32)
    g1, g2 = grit(X, Y), grit(X + 2, Y + 1)
    ray = 0.5 + 0.5 * np.sin(X * 0.95 + 2.3 * np.sin(X / 7.3)) * np.sin(X * 0.33 + 1.1)
    for foot, amp, lam, turn, tall, tints, gain, lo, hi in (
            (lambda x: 50 + 9 * np.sin(x / 40.0 + 2.4), 4.0, 96.0, 1, 46, ["#40b8c8", "#3a78d0", "#6a50d0", "#a848c8", "#c04898"], 0.66, -60, 400),
            (lambda x: 84 - 15 * np.sin(x / 33.0 + 0.2) - 0.05 * x, 5.0, 74.0, 1, 58, ["#d0ffb8", "#58f898", "#22cc98", "#2888b8", "#5454d0", "#9448c8"], 1.18, -60, 214)):
        ph = TAU * (X / lam - turn * k / FA) + 1.1 * (ray - 0.5) + 0.62 * g1
        fy = foot(X) + amp * np.sin(ph + 0.6)
        up = fy - Y + 4.0 * g2
        w = 0.5 + 0.5 * np.cos(ph)
        h = tall * (0.62 + 0.38 * w) * (0.86 + 0.24 * ray)
        env = smooth(-4.0, 2.0, up) * np.clip(1 - np.maximum(up, 0) / h, 0, 1) ** 1.05 * smooth(lo - 20, lo + 20, X) * smooth(hi + 10, hi - 34, X)
        a = env * (0.22 + 0.78 * w ** 1.5) * (0.60 + 0.40 * ray) * gain
        c = ramp(tints, np.clip(np.maximum(up, 0) / (tall * 0.9), 0, 1) ** 0.70)
        out = out + (1 - out) * c * np.clip(a, 0, 1)[..., None]
    return out


def flow(X, k, lam=74.0, off=0.0):
    """How bright the great curtain stands over x."""
    return 0.5 + 0.5 * np.cos(TAU * (X / lam - k / FA) + off)


def grit(X, Y):
    """The kit's 4 x 4 pattern at a sample's own pixel, -0.5..0.5: tones that move are shaded into each other with it by hand."""
    return F.BAYER4[np.floor(Y).astype(np.int32) % 4, np.floor(X).astype(np.int32) % 4] - 0.5


def wave(k, n, ph):
    """A light's swell once a round, ph 0..1: up softly, down softly, and a while of rest."""
    return (0.5 + 0.5 * math.cos(TAU * (k / n - ph))) ** 1.25


HUE = [rgb8(h) for h in ("#ff3c2c", "#ffb428", "#38e468", "#4c9cff")]


def alive(s):
    aur = s.win(9, 9, 311, 126)
    AX, AY = s.grid(aur)
    open_ = s.open[aur].astype(np.float32)[..., None]
    md = np.hypot(AX - MOON[0], AY - MOON[1]) - MOON[2]
    away = smooth(6, 40, md)[..., None]                                  # by the moon there are none
    base = s.rgb[aur].copy()

    def aurora_at(k):
        return base + (1 - base) * curtains(AX, AY, k) * away * open_
    s.rgb[aur] = sum(aurora_at(k) for k in range(0, FA, 4)) / (FA / 4)

    # ---- clouds that sail past the moon
    def clouds(X, Y, k):
        d = np.hypot(X - MOON[0], Y - MOON[1]) - MOON[2]
        bend = 14 * noise(X * 0, Y, (1, 4.5), 3) + 26 * noise(X * 0, Y, (1, 2.2), 13) + 5 * np.sin(X / 23.0 + Y / 9)
        p = (X + bend) / 72.0 - k / 32.0
        p = p - np.floor(p)
        puff = smooth(0.0, 0.34, p) * smooth(0.98, 0.52, p)
        band = 0
        for y0, a, amp, sl in ((61, 3.6, 0.62, 0.10), (86, 6.5, 1.0, -0.07), (47, 3.5, 0.5, -0.05)):
            yy = y0 + 3.4 * np.sin(X / 19.0 + y0) + sl * (X - MOON[0])
            band = np.maximum(band, amp * smooth(1.0, 0.2, np.abs(Y - yy) / a * (1 + 0.7 * noise(X, Y, (20, 2.2), int(y0)))))
        near = np.exp(-np.maximum(d, 0) / 26)
        c = ramp(T.CLOUD, np.clip(0.34 + 0.50 * near - np.where(d < 0, 0.16, 0.0) + 0.10 * grit(X, Y), 0, 1))
        return c, np.clip(puff * band, 0, 1) * np.where(d < 0, 0.72, 0.85) * smooth(46, 16, d)
    s.clouds = clouds
    s.aurora = (aur, lambda x, y, k: (aurora_at(k), np.ones(x.shape, np.float32)))


def lights(s):
    """The sky's: clouds, stars, and the lights themselves."""
    s.animate("clouds", s.win(178, 34, 311, 108), s.clouds, 32, 7, 230, free=s.sky)

    # ---- stars
    rng = np.random.default_rng(77)
    tw = []
    while len(tw) < 46:
        x, y = rng.uniform(13, 307), rng.uniform(12, 84)
        if math.hypot(x - MOON[0], y - MOON[1]) > MOON[2] + 11 and all(math.hypot(x - a, y - b) > 14 for a, b, *_ in tw):
            tw.append((math.floor(x) + 0.5, math.floor(y) + 0.5, len(tw) < 9, rng.integers(0, 4), rng.integers(1, 3)))
    for x, y, big, ph, sp in tw:
        def twinkle(X, Y, k, x=x, y=y, big=big, ph=ph, sp=sp):
            b = 0.34 + 0.66 * max(0.0, math.cos(TAU * (k * sp / 16 + ph / 4))) ** 3
            dx, dy = np.abs(X - x), np.abs(Y - y)
            core = (dx < 0.5) & (dy < 0.5)
            ray = ((dx < 0.5) & (dy < 1.5)) | ((dy < 0.5) & (dx < 1.5))
            return np.broadcast_to(rgb8("#f0f6ff"), X.shape + (3,)), np.where(core, b, np.where(ray & big, max(0.0, b - 0.4) * 0.9, 0))
        s.animate("stars", s.win(x - 2, y - 2, x + 2, y + 2), twinkle, 16, 4, 170, free=s.sky)
    s.animate("aurora", *s.aurora, FA, 35, MSA, free=s.sky)


DISC = np.array([[0, 1, 1, 0], [1, 2, 2, 1], [1, 2, 2, 1], [0, 1, 1, 0]])          # a lamp of the tree: round, a core and a body
DOT = np.array([[0, 1, 0], [1, 2, 1], [0, 1, 0]])


def treelights(s):
    """The tree: eight waves of lights go round it and up it, a hue after a hue. Each lamp is round, with a core that whitens as it comes
    on; the needles about it, the snow at the tree's foot and the ice take its colour."""
    what, who = np.zeros((240, 320), np.int32), np.zeros((240, 320), np.int32)
    w = s.win(88, 100, 216, 222)
    X, Y = s.grid(w)
    v = s.rgb[w].copy()
    gl = np.zeros((8,) + X.shape, np.float32)
    for x, y, row, j in s.bulbs:
        p = (j + 3 * row) % 8
        q = DISC if row > 1 else DOT
        x0, y0 = int(round(x - q.shape[1] / 2)), int(round(y - q.shape[0] / 2))
        sl = (slice(y0, y0 + q.shape[0]), slice(x0, x0 + q.shape[1]))
        what[sl] = np.maximum(what[sl], q)
        who[sl] = p
        d = np.hypot(X - x0 - q.shape[1] / 2, Y - y0 - q.shape[0] / 2)
        gl[p] = np.maximum(gl[p], np.exp(-(d / (4.9 if row > 1 else 3.6)) ** 2))
    # in the ice they stand on their heads: dashes under one another, each a hue
    frozen = s.down(aa(icefield(*s.grid()))) > 0.9
    for i, x in enumerate(range(90, 142, 6)):
        for r_ in range(5):
            y0 = 205 + 3 * r_ + (i * 2) % 3
            wide = (4, 3, 5, 2, 3)[(r_ + i) % 5] if r_ < 3 + i % 3 else 0
            x0 = x + int(2.6 * math.sin(r_ * 2.1 + i)) - wide // 2
            for c in range(x0, x0 + wide):
                if frozen[y0, c] and not s.iron[y0, c]:
                    what[y0, c], who[y0, c] = 1, (i * 3 + 1) % 8
    big = lambda a: np.repeat(np.repeat(a, F.SS, 0), F.SS, 1)  # noqa: E731
    W2, P2 = big(what), big(who)

    def bulbs(X, Y, k):
        b = np.array([wave(k, 32, p / 8) for p in range(8)], np.float32)[P2][..., None]
        hue = np.stack(HUE)[P2 % 4]
        body = hue * (0.34 + 0.66 * b)
        core = lerp(hue * 0.62, rgb8("#fffdf0"), np.clip(b * 1.25, 0, 1))
        return np.where((W2 == 2)[..., None], core, body), (W2 > 0).astype(np.float32)
    s.animate("bulbs", s.all, bulbs, 32, 16, 95, free=~s.iron)
    own = gl.copy()
    # what they light
    snow_ = (Y > 184) * smooth(0.0, 0.25, v.mean(-1) - 0.16)
    icy = aa(icefield(X, Y))
    for i in range(18):                                                  # on the ground: a ring of coloured patches
        an = TAU * (i + 0.5) / 18
        x, y = 152 + 42 * math.cos(an), 201 + 9 * math.sin(an)
        gl[i * 3 % 8] = np.maximum(gl[i * 3 % 8], 0.85 * np.exp(-(np.hypot((X - x) / 8.5, (Y - y) / 3.6)) ** 2) * snow_ * (1 - icy))

    back = 0.46 + 1.00 * v.mean(-1, keepdims=True)

    def halo(X, Y, k):
        c = v * 0.94
        for p in range(8):                                               # as much of a needle's light as its own tone gives back
            a = np.clip(gl[p] * (0.05 + 0.95 * wave(k, 32, p / 8)) * (1 + 0.5 * grit(X, Y)), 0, 1)[..., None]
            c = lerp(c, HUE[p % 4] * back + 0.25 * v, a[..., 0] * 0.86)
        return np.clip(c, 0, 1), np.ones(X.shape, np.float32)
    # on the needles: which lamp is the nearest, and whether it is a needle or the snow on it, are all there is to know: sixteen
    # histories, exact, and their edges are shaded by a pattern
    lit = np.zeros((240, 320), np.float32)
    lit[s.small(w)] = s.down(gl.max(0))
    round_ = np.zeros((240, 320), np.float32)
    round_[s.small(w)] = s.down(own.max(0) + 0.45 * grit(X, Y))
    nearest = own.argmax(0)
    tree = np.zeros((240, 320), bool)
    tree[s.small(w)] = s.down((np.abs(X - 152) < 34 * (Y - 104) / 92 + 4).astype(np.float32))  > 0.5
    tree &= ~s.land
    tree[199:] = False
    pic = s.down(v)
    lum = pic.mean(-1)
    sel = tree[s.small(w)] & (round_[s.small(w)] > 0.44)
    cut_ = float(np.median(lum[sel]))
    tones = [pic[sel & (lum <= cut_)].mean(0), lerp(pic[sel & (lum > cut_)].mean(0), rgb8("#2c6460"), 0.6)]
    snowy = big((lum > cut_).astype(np.int32))
    near = big(nearest[::F.SS, ::F.SS])

    def needles(X, Y, k):
        out = np.zeros(X.shape + (3,), np.float32)
        for p in range(8):
            b = 0.04 + 0.96 * wave(k, 32, p / 8)
            for z in (0, 1):
                out[(near == p) & (snowy == z)] = lerp(tones[z] * 0.95, HUE[p % 4] * (0.34, 0.74)[z] + (0.02, 0.10)[z], np.float32(b * 0.88))
        return out, np.ones(X.shape, np.float32)
    s.animate("needles", w, needles, 32, 16, 95, free=tree & ~s.star & ~s.iron & (what == 0) & (round_ > 0.44))
    s.animate("halo", w, halo, 32, 12, 95, free=s.land & ~s.iron & (what == 0) & (lit > 0.13))


def lampglow(s):
    X, Y = s.grid()
    s.halo = ~s.iron & ~s.who & (np.arange(240)[:, None] < 222) & (s.down(sum(np.exp(-(np.hypot(X - x, Y - y + h) / 9.0) ** 2) for x, y, h, b in s.posts if x != 87) + (np.hypot(X - 152, Y - 104.6) < 14)) > 0.3)
    # ---- lamps, the star, the doors: they breathe, and their pools with them
    def breath(k, i):
        a = TAU * k / 24
        return (0.62 * math.sin(a + (0, 2.1, 4.2)[i % 3]) + 0.38 * math.sin(2 * a + 1.3 * i))
    heads = [(x, y - h, 13 * b, 0.55, i) for i, (x, y, h, b) in enumerate(s.posts)] + [(152, 104.6, 10, 0.80, 1), (s.clock[0], s.clock[1], 8, 0.35, 2)]

    def lamps(X, Y, k):
        v = s.rgb[s.all]
        c = v.copy()
        for i, (x, y, r, z) in enumerate(LAMPS):
            q = s.win(x - 1.6 * r, y - 0.7 * r, x + 1.6 * r, y + 0.7 * r)
            m = z * np.exp(-1.5 * (np.hypot((X[q] - x) / r, (Y[q] - y) / (0.40 * r))) ** 2) * (1 + 0.5 * grit(X[q], Y[q]))
            c[q] = c[q] * (1 + (0.26 * breath(k, i) * m)[..., None] * np.array([1.0, 0.86, 0.60]))
        for x, y, r, z, i in heads:
            q = s.win(x - 2 * r, y - 2 * r, x + 2 * r, y + 2 * r)
            m = z * np.exp(-(np.hypot(X[q] - x, Y[q] - y) / r) ** 1.5 * 1.6) * (1 + 0.9 * grit(X[q], Y[q]))
            c[q] = c[q] + (1 - c[q]) * ((0.32 + 0.32 * breath(k, i)) * m)[..., None] * rgb8("#ffb450")
        return np.clip(c, 0, 1), np.ones(X.shape, np.float32)
    s.animate("lamps", s.all, lamps, 24, 9, 140, free=~s.star & (s.land | s.halo) & ~s.icy)


def fires(s):
    # ---- windows: each with a fire of its own behind it
    for n_, (x0, y0, x1, y1, key, *_) in enumerate(s.lit):
        ph = (key * 5 + n_ * 3) % 8 / 8.0
        q = s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        A, B = s.grid(q)
        vv = s.rgb[q].copy()
        on = (vv[..., 0] > 0.50) & (vv[..., 0] > vv[..., 2] + 0.05)
        al = aa(box(A, B, x0, y0, x1, y1), 0.5) * on

        def fire(X, Y, k, vv=vv, al=al, ph=ph):
            a = TAU * (k / 32 + ph)
            b = 0.5 + 0.34 * math.sin(a) + 0.16 * math.sin(3 * a + 1)
            return np.clip(vv * lerp(np.array([0.86, 0.60, 0.40]), np.array([1.12, 1.10, 1.05]), b), 0, 1), al
        s.animate("windows", q, fire, 32, 5, 150)


def smokes(s):
    # ---- smoke
    for i, (cx, cy, z) in enumerate(s.smoke):
        size = 12 + 34 * z ** 1.3

        def smoke(X, Y, k, cx=cx, cy=cy, z=z, size=size, seed=i):
            up = cy - Y
            f = np.clip(up / size, 0, 1)
            mx = cx + 3.2 * f * np.sin(up / 9.0 + seed) + 11 * f ** 1.6
            r = (1.5 + 6.0 * f ** 0.9) * (0.4 + 0.6 * z)
            p = up / 11.0 - k / 16.0 + 0.4 * noise(X, Y, (6, 6), seed)
            lump = 0.45 + 0.55 * np.sin(math.pi * (p - np.floor(p)))
            a = smooth(1.05, 0.35, np.abs(X - mx) / (r * (0.62 + 0.45 * lump))) * smooth(-1.0, 2.5, up) * (1 - f) ** 0.8 * (0.40 + 0.60 * lump)
            return ramp(["#7c8ac4", "#dce4fc"], np.clip(0.5 + (X - mx) / r * 0.5, 0, 1)), a * 0.92
        s.animate("smoke", s.win(cx - 9, cy - size, cx + 22, cy + 1), smoke, 16, 6, 130)


def washes(s):
    # ---- and what the northern lights lay on the peaks, on the fields of snow, and on the ice
    w = s.win(9, 60, 311, 232)
    X, Y = s.grid(w)
    v = s.rgb[w].copy()
    lum = v.mean(-1)
    cold = smooth(0.02, 0.14, v[..., 2] - v[..., 0]) * smooth(0.16, 0.34, lum)
    west = smooth(250, 120, X)
    alp = 0.95 * s.maps["green"][w] * (0.35 + 0.65 * west)
    field = 0.30 * cold * (0.45 + 0.55 * west) * smooth(130, 144, Y) * (np.abs(lum - 0.40) < 0.17)
    icy = aa(icefield(X, Y))
    rip = noise(X * 0.3, Y, (8, 1.8), 51)
    streak = 0.30 + 0.70 * smooth(0.30, 0.70, noise(X, Y, (34, 2.0), 8))
    amt = np.where(icy > 0.5, 0.78 * streak * (1 - 0.55 * smooth(203, 222, Y + 9 * (noise(X, Y, (26, 3), 19) - 0.5))), np.maximum(alp, field))
    bend = np.where(icy > 0.5, 16 * (rip - 0.5), 4 * noise(X, Y, (12, 5), 6)) - 0.12 * Y

    def wash(X, Y, k):
        f = flow(X + bend, k)
        a = amt * (0.10 + 0.90 * f ** 1.4) * (1 + 0.5 * grit(X, Y))
        col = lerp(rgb8("#2c9cb8"), rgb8("#52f0a0"), f)
        return np.clip(v + a[..., None] * col * (0.30 + 0.75 * v), 0, 1), np.ones(X.shape, np.float32)
    s.animate("wash", w, wash, FA, 16, MSA, free=s.land | s.peak)


def snowfall(s, group, masks, layers, bright, n, ms, backs, tol):
    """The kit's snow, but asked for BEFORE what else moves: where a flake passes the picture keeps one of `backs` tones, so it falls
    over lamplight and northern lights as well. layers: (where, flakes per 1000 pixels, size, lines a step, seed, slant); they share
    the colours and the clock, and the big ones still fall faster."""
    pic = s.down(s.rgb)
    L = F.oklab(pic)
    cb = F.kmeans(L[masks[-1]], backs, limit=6000)
    who = F.assign(L.reshape(-1, 3), cb).reshape(240, 320)
    near = np.sqrt(((L - cb[who]) ** 2).sum(-1)) < tol
    tone = np.array([pic[near & masks[-1] & (who == b)].mean(0) for b in range(len(cb))], np.float32)
    lab = np.zeros((240, 320), np.int32) - 1
    for mask, dens, size, speed, seed, slant in layers:
        rng = np.random.default_rng(seed)
        ys, xs = np.nonzero(mask)
        span, y0, y1 = n * speed, ys.min(), ys.max()
        for _ in range(int(len(ys) * dens / 1000.0 * span / (y1 - y0 + 1)) + 1):
            x, ph0, w1, sw = rng.uniform(xs.min(), xs.max() + 1), rng.uniform(0, span), rng.uniform(0, TAU), rng.uniform(0.5, 2.2)
            y, st = y0 - ph0, 0
            while y <= y1:
                q = [(int(y) + dy, int(x + slant * (y - y0) + sw * math.sin(w1 + y / 17.0)) + dx) for dy in range(size) for dx in range(size)]
                if all(0 <= a < 240 and 0 <= b < 320 and mask[a, b] and near[a, b] and lab[a, b] < 0 for a, b in q):
                    for a, b in q:
                        lab[a, b] = (st % n) * backs + who[a, b]
                st += 1
                y += speed
    big = np.repeat(np.repeat(lab, F.SS, 0), F.SS, 1)
    on = big >= 0

    def fn(X, Y, k):
        c = tone[np.maximum(big, 0) % backs]
        fl = (on & (np.maximum(big, 0) // backs == k)).astype(np.float32) * bright
        return lerp(c, rgb8("#f4f8ff"), fl), on.astype(np.float32)
    s.animate(group, s.all, fn, n, n * backs, ms, free=(lab >= 0) & ~s.who)
    return lab >= 0


def falling(s):
    X, Y = s.grid()
    m = np.zeros((240, 320), bool)
    m[12:231, 11:309] = True
    m &= ~s.who & (s.down(aa(circle(X, Y, MOON[:2], MOON[2] + 5))) < 0.1) & ~s.star
    m &= s.down(aa(np.hypot((X - 152) / 30, (Y - 160) / 44) * 30 - 30)) < 0.5
    Y1 = np.arange(240)[:, None]
    gap = s.down((noise(X, Y, (9, 46), 31) > 0.34).astype(np.float32)) > 0.5
    low = m & (Y1 > 108)
    a = snowfall(s, "near", (low, m), ((low, 13, 2, 3, 5, 0.16), (m, 15, 1, 2, 3, 0.10)), 1.0, 5, 85, 2, 0.060)
    snowfall(s, "far", (m & ~a,), ((m & gap & ~a, 34, 1, 1, 1, 0.06),), 0.55, 5, 160, 2, 0.045)


# =============================================================================== who is about ==
def snowposes():
    """-> [(his ways, one eye shut)], sequences"""
    I = dict(gaze=(-1.2, 0.2))
    q = [(I, 0), (dict(I, lid=0.5), 0), (dict(I, lid=1.0), 0), (dict(gaze=(-2.2, 1.2)), 0), (dict(gaze=(-1.6, -2.4), look=0.35, mouth="smile"), 0), (dict(gaze=(0.2, 0.4), mouth="grin", tilt=-3), 1), (dict(gaze=(0.2, 0.4), mouth="grin", tilt=-3), 0),
         (dict(gaze=(0, 0.3), mouth="grin", arm=20, hat=2.0), 0), (dict(gaze=(0, 0.3), mouth="grin", arm=38, hat=5.0), 0), (dict(gaze=(0, 0.3), mouth="grin", arm=16, hat=5.0), 0)]
    return q, {"idle": [(0, 3600), (1, 60), (2, 110), (1, 60), (0, 2900), (3, 2200), (1, 60), (2, 110), (0, 900)], "sky": [(4, 4200), (1, 90), (2, 120), (0, 300)], "wink": [(6, 700), (5, 420), (6, 900), (0, 300)],
               "tip": [(7, 170), (8, 420), (9, 240), (8, 240), (9, 240), (8, 420), (7, 170), (6, 600), (0, 300)]}


def lensed(k, u, p, fn):
    q = Lens(None, k, u, p)

    def g(X, Y, i):
        A, B = q.back(X, Y)
        return fn(np.ascontiguousarray(A), np.ascontiguousarray(B), i)
    return g


def snowfn(poses):
    def fn(X, Y, k):
        q, wink = poses[k]
        o = T.snowman(X, Y, **q)
        if wink:
            z = T.snowman(X, Y, **dict(q, lid=1.0))
            m = (X > T.SX - 3.2)[..., None]
            o = np.where(m, z[0], o[0]), np.where(m[..., 0], z[1], o[1])
        for sx in ((-5.9, 6.3) if q.get("lid", 0) >= 0.95 else (6.3,) if wink else ()):          # shut: a dark bow
            e = np.abs(ellipse(X, Y, (T.SX - 4.2 + sx, T.SY - 71.5), 3.0, 2.8)) - 0.85
            o = T.over(o, (np.broadcast_to(rgb8("#12122a"), o[0].shape), aa(np.maximum(e, T.SY - 71.2 - Y))))
        return o
    return fn


RIDE = 30                                                                # Santa, far off, from behind one peak to behind the other
DEER = (("....#.#.", ".....##.", ".....###", "######..", "######..", ".#...##.", "#.....#."), ("....#.#.", ".....##.", ".....###", "######..", "######..", ".##.##..", "..#.#..."))
SLED = ("..##....#.....", ".####..##.....", ".#####.###...#", "#.####.####.##", "##.##########.", ".############.", "..##########..", "...#.....#..#.", ".############.")


def ride(X, Y, k):
    """By hand, pixel for pixel: four of them in line, the reins, the sleigh with the sack and the one with the cap. Each stands on the
    way where IT is, so that the whole turnout bends over the moon."""
    out, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    if k == 0:
        return out, al
    ink, x0, y0 = rgb8("#0a0c28"), int(X[0, 0]), int(Y[0, 0])
    way = lambda x: int(round(53 + 0.0088 * (x - 243) ** 2))  # noqa: E731

    def dot(x, y, c):
        if 0 <= y - y0 < X.shape[0] // F.SS and 0 <= x - x0 < X.shape[1] // F.SS:
            sl = (slice((y - y0) * F.SS, (y - y0 + 1) * F.SS), slice((x - x0) * F.SS, (x - x0 + 1) * F.SS))
            out[sl], al[sl] = c, 1.0

    def stamp(rows, x, y):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == "#":
                    dot(x + i, y + j, ink)
    x = 170 + 5 * (k - 1)                                                # the sleigh's stern
    stamp(SLED, x, way(x + 7) - 1)
    for i in range(4):
        a = x + 17 + 9 * i
        stamp(DEER[(k + i) % 2], a, way(a + 4))
        if i == 3:
            dot(a + 8, way(a + 4) + 2, rgb8("#ff4030"))
    for a in range(x + 12, x + 46):
        dot(a, way(a) + 3, ink)
    return out, al


def players(s):
    X, Y = s.grid()
    s.clip("ride", s.win(190, 48, 304, 96), ride, RIDE + 1, {"cross": [(k, 165) for k in range(1, RIDE + 1)] + [(0, 60)]}, dither=0, free=s.sky)
    N, at = 14, (60, G + 168)                                            # one goes round, slowly; one stands, and tries a turn
    way = lambda a: (80 + 25 * math.cos(a), G + 173.6 + 4.6 * math.sin(a))  # noqa: E731
    q = [[(way(TAU * k / N), -math.sin(TAU * k / N), math.sin(TAU * 3 * k / N), "glide"), (at, 1.0, 0.0, "glide")] for k in range(N)]
    q += [[q[0][0], (at, 0.0, 0.5, "glide")], [q[0][0], (at, -1.0, 0.0, "glide")]]
    sq = {"round": [(k, 300) for k in range(N)], "turn": [(N, 220), (N + 1, 260), (N, 220), (0, 300), (N, 200), (N + 1, 1400), (N, 220), (0, 700)]}
    s.clip("pond", s.win(44, 180, 122, 216), lensed(0.84, (80, G + 173.6), (84, 204), T.skaters(q)), len(q), sq, hold="round", dither=0)
    T.PLUM = ("#0a2a24", "#1c6448", "#3ca070", "#94dca0")                 # (we have no plum here)
    s.clip("singers", s.win(192, 168, 236, 202), lensed(0.86, (113, G + 145.5), (214, 197), lambda X, Y, k: T.singers(X, Y, (0, 1, 4, 2)[k])), 4, {"sky": [(3, 5200), (0, 300)], "sing": [(0, 640), (1, 640)], "howl": [(0, 300), (2, 1500), (0, 400), (2, 900), (0, 300)]}, hold="sing", dither=0)
    q, sq = snowposes()
    s.clip("snowman", s.win(226, 134, 304, 232), lensed(SNOWK, (T.SX, T.SY), SNOWAT, snowfn(q)), len(q), sq, hold="idle", dither=0)
    for c in s.clips_[1:]:
        if c["name"] != "pond":
            s.who[s.small(c["win"])] |= s.down(c["fn"](*s.grid(c["win"]), 0)[1]) > 0.35


def story(s):
    pieces = [[("play", "snowman", "wink"), ("wait", 6.0)], [("play", "snowman", "tip"), ("wait", 8.0)], [("play", "snowman", "sky"), ("wait", 7.0)], [("play", "pond", "turn"), ("wait", 7.0)], [("play", "singers", "howl"), ("wait", 7.0)]]
    life = lambda lo, hi: T.times([lo, hi], T.oneof(*pieces))  # noqa: E731
    flight = [("play", "ride", "cross"), ("wait", 0.9), ("play", "snowman", "sky"), ("wait", 0.5), ("play", "singers", "sky"), ("wait", 9.0)]
    s.script = [("wait", 7.0)] + flight + life(3, 5) + [("play", "snowman", "tip"), ("wait", 6.0)] + life(3, 5)


def raw(s, path, scale=3, crop=None):
    a = np.clip(s.down(s.rgb), 0, 1)
    if crop:
        a = a[crop[1]:crop[3], crop[0]:crop[2]]
    im = Image.fromarray((a * 255).astype(np.uint8))
    im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST).save(path)


def build():
    s = K.Card("town", art=81, runs=174)
    world(s)
    if "raw" in sys.argv:
        w = s.win(200, 120, 312, 240)
        X, Y = s.grid(w)
        s.paint(w, *lensed(SNOWK, (T.SX, T.SY), SNOWAT, snowfn(snowposes()[0]))(X, Y, 0))
        raw(s, TMP + "/raw.png")
        return s
    if "quick" in sys.argv:
        s.thrift = 0
    s.who = np.zeros((240, 320), bool)
    if "plate" not in sys.argv:
        players(s)
        story(s)
    alive(s)
    falling(s)
    lights(s)
    treelights(s)
    fires(s)
    lampglow(s)
    smokes(s)
    washes(s)
    for j in s.jobs:                                                     # nothing burns or falls behind who stands there
        j["items"] = [(w, fn, ~s.who if free is None else free & ~s.who, o) for w, fn, free, o in j["items"]]
    for q in s.snows:
        q["mask"] = q["mask"] & ~s.who
    X, Y = s.grid()
    s.heavy = 1.0 + 1.2 * s.down(np.exp(-(np.hypot((X - 152) / 30, (Y - 150) / 48)) ** 4)) + 0.8 * s.down(np.clip(warm(X, Y), 0, 1))
    s.heavy[s.near] = 1.8
    s.heavy[92:114, 142:163] = 7.0                                       # the star is gold
    s.heavy[166:202, 194:234] = 3.0
    s.heavy[160:178, 84:112] = 3.5                                       # the baker's awning
    s.flat |= s.down(aa(circle(X, Y, MOON[:2], MOON[2] - 1))) > 0.5
    s.heavy[s.sky] = 0.35                                                # (it has colours of its own)
    s.frame(K.MIDNIGHT)
    s.greeting("Season's Greetings", 160, 26, 22, foil=K.SILVER, line="#0a1030", bend=5)
    s.save(TMP if "quick" in sys.argv else None)
    return s


def looks(s):
    m = np.zeros((240, 320, 3), np.uint8)
    for i, r in enumerate(s.runs):
        m[(s.plate >= r["start"]) & (s.plate < r["start"] + r["n"])] = [(255, 255, 255), (160, 160, 160), (120, 120, 255), (255, 0, 255), (0, 200, 90), (255, 0, 0), (255, 140, 60), (255, 255, 0), (200, 120, 0), (90, 90, 160), (0, 200, 255), (60, 40, 20), (90, 90, 90)][i % 13]
    Image.fromarray(m).resize((960, 720), 0).save(TMP + "/map.png")
    s.sheet(TMP + "/a.png", [dict(line=0, sec=v) for v in (0.0, 1.5, 3.0, 4.5)], scale=3)
    if "zoom" not in sys.argv:
        return
    s.sheet(TMP + "/tree.png", [dict(crop=(100, 92, 210, 232), sec=v) for v in (0.0, 0.8, 1.6, 2.4)], cols=4, scale=5)
    s.sheet(TMP + "/sky.png", [dict(crop=(9, 9, 200, 125), sec=v) for v in (0.0, 1.6, 3.2, 4.8)], cols=2, scale=4)
    s.sheet(TMP + "/moon.png", [dict(crop=(165, 36, 311, 120), sec=v, poses=dict(ride=p)) for v, p in ((0.0, 0), (1.9, 5), (3.8, 13), (5.7, 21))], cols=2, scale=5)
    s.sheet(TMP + "/man.png", [dict(crop=(228, 132, 306, 232), poses=dict(snowman=p)) for p in (0, 2, 3, 4, 5, 6, 7, 8)], cols=4, scale=5)
    s.sheet(TMP + "/ice.png", [dict(crop=(46, 178, 122, 216), sec=p, poses=dict(pond=p)) for p in range(16)], cols=4, scale=5)
    s.sheet(TMP + "/left.png", [dict(crop=(9, 95, 130, 232), sec=v) for v in (0.0, 1.6)], cols=2, scale=6)
    s.sheet(TMP + "/right.png", [dict(crop=(170, 95, 311, 232), sec=v) for v in (0.0, 1.6)], cols=2, scale=6)


if __name__ == "__main__":
    s_ = build()
    if "raw" not in sys.argv:
        looks(s_)
