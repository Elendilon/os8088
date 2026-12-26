#!/usr/bin/env python3
"""firekit - the paint kit and scene compiler of the Christmas demos (docs/POSTCARD-SPEC.md).

A scene is PAINTED, in RGB, on a master canvas; this file turns it into what a 4.77 MHz 8088 with
a VGA can play: one tall picture of palette indices, colours that move by themselves, and small
redraws ("clips"). numpy and Pillow only; fixed seeds; the same bytes every run.

COORDINATES. Everything is in SQUARE UNITS: a view is 320 wide and 240 high. The card shows 320 x 200
pixels, 1.2 times as tall as wide, so a LINE is 1.2 units. A scene of 600 lines is 720 units high; the
living room is its foot. A circle drawn in units is round on the glass. The master has SS samples a
pixel each way. `win = s.win(x0, y0, x1, y1)` (units) is a pair of slices, snapped to whole pixels;
`X, Y = s.grid(win)` are the units of its samples.

THREE KINDS OF MOTION, cheapest first:
  s.animate()  the PALETTE COMPILER (Floppy Flipper's): draw a thing properly once a frame; pixels with
               the same history share a palette entry; the card then plays it by writing n colours. Any
               number of pixels, no redraw. Fire, snow, twinkling lights, water, glows, smoke, stars.
  s.snow()     falling snow by palette, layers of it, over any background.
  s.clip()     POSES that are redrawn: the character's rocking, a blink, a cat's tail, a sleigh crossing
               the moon. Only the pixels that differ from one pose to the next are written.
And THE LIGHT: s.relight(mood, glow, rgb, win) says how a painted pixel looks in a mood, and with the fire
flaring (glow = 1). Every art colour is chosen so that it can follow, and the whole room flickers.
"""
import base64
import json
import math
import os
import sys
import zlib

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("FIREKIT_OUT") or os.path.join(HERE, "out")
SS = 2
# A CARD of apps/postcard (its cardkit.py sets this) is one screen of 320 x 240 square pixels, at 60 Hz; a scene of Fireside's is 320 wide
# and any height, 1.2 units a line, at 70
CARD = os.environ.get("FIREKIT_CARD") == "1"
ASPECT = 1.0 if CARD else 1.2
TAU = 2 * math.pi
LIGHT = (-0.55, -0.83)                          # toward the light, by default: the upper left
VIEW = 240 if CARD else 200                     # lines
HZ = 59.7 if CARD else 70


def rgb8(h):
    """'#rrggbb' or a 0..255 triple -> 0..1 array."""
    if isinstance(h, str):
        h = h.lstrip("#")
        h = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return np.array(h, np.float32) / 255.0


def dac(c):
    """0..1 -> the VGA DAC's 0..63."""
    return np.clip(np.round(np.asarray(c, np.float64) * 63), 0, 63).astype(np.uint8)


def dac8(d):
    return np.round(np.asarray(d, np.float32) * 255 / 63.0).astype(np.uint8)


def oklab(rgb):
    rgb = np.asarray(rgb, np.float32)
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((np.maximum(rgb, 0) + 0.055) / 1.055) ** 2.4)
    l_ = np.cbrt(0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2])
    m_ = np.cbrt(0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2])
    s_ = np.cbrt(0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2])
    return np.stack([0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
                     1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
                     0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_], -1).astype(np.float32)


# ------------------------------------------------------------------ scalars, noise, textures --
def aa(d, w=0.6):
    """Coverage by the inside (d < 0) of a distance field."""
    return np.clip(0.5 - d / w, 0, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, f):
    f = np.asarray(f, np.float32)
    if f.ndim and f.ndim < max(np.ndim(a), np.ndim(b)) or (f.ndim and np.ndim(a) == 1):
        f = f[..., None]
    return np.asarray(a, np.float32) * (1 - f) + np.asarray(b, np.float32) * f


def ramp(cols, t):
    """cols: list of '#rrggbb' or 0..255 triples, dark to light. t 0..1 (array) -> rgb 0..1, linear between."""
    r = np.stack([rgb8(c) if isinstance(c, str) or np.max(c) > 1.01 else np.asarray(c, np.float32) for c in cols])
    t = np.clip(np.asarray(t, np.float32), 0, 1) * (len(r) - 1)
    i = np.minimum(t.astype(np.int32), len(r) - 2)
    f = (t - i)[..., None]
    return r[i] * (1 - f) + r[i + 1] * f


def steps(t, n, soft=0.15):
    """Posterise 0..1 into n flat tones with a short soft edge between: the cel look, which packs well."""
    x = np.clip(t, 0, 1) * n
    i = np.floor(x)
    f = x - i
    return np.clip((i + smooth(1 - soft, 1, f)) / (n - 1 if n > 1 else 1), 0, 1)


def hash2(i, j, seed=0):
    v = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
    return v - np.floor(v)


def noise(X, Y, cell, seed=0):
    """Smooth value noise, 0..1, features of `cell` units (cell may be (cx, cy))."""
    cx, cy = cell if isinstance(cell, tuple) else (cell, cell)
    x, y = X / cx, Y / cy
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = hash2(i, j, seed), hash2(i + 1, j, seed)
    c, d = hash2(i, j + 1, seed), hash2(i + 1, j + 1, seed)
    return ((a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy).astype(np.float32)


def fbm(X, Y, cell, seed=0, octaves=4, pers=0.5):
    out, amp, tot = 0, 1.0, 0
    c = cell if isinstance(cell, tuple) else (cell, cell)
    for o in range(octaves):
        out = out + noise(X, Y, (c[0] / 2 ** o, c[1] / 2 ** o), seed + 17 * o) * amp
        tot += amp
        amp *= pers
    return out / tot


def cells(X, Y, cell, seed=0, jitter=0.85):
    """Worley: (distance to nearest point, to second, id 0..1 of the nearest), in cells. d2 - d1 small = a joint."""
    cx, cy = cell if isinstance(cell, tuple) else (cell, cell)
    x, y = X / cx, Y / cy
    i, j = np.floor(x), np.floor(y)
    d1 = np.full(X.shape, 9.0, np.float32)
    d2, k = d1.copy(), np.zeros(X.shape, np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            px = i + a + 0.5 + (hash2(i + a, j + b, seed) - 0.5) * jitter
            py = j + b + 0.5 + (hash2(i + a, j + b, seed + 5) - 0.5) * jitter
            d = np.hypot(x - px, y - py)
            n = d < d1
            d2 = np.where(n, d1, np.minimum(d2, d))
            k = np.where(n, hash2(i + a, j + b, seed + 11), k)
            d1 = np.minimum(d1, d)
    return d1, d2, k


def grain(U, V, seed=0, scale=1.0, knots=0.5):
    """Wood, 0..1: U runs ALONG the board, V across it. Rings that bend round a few knots, and pores."""
    u, v = U / scale, V / scale
    w = v + (fbm(u, v, (60, 14), seed, 3) - 0.5) * 9
    if knots:
        cx, cy = 70.0, 16.0
        i, j = np.floor(u / cx), np.floor(v / cy)
        px, py = (i + 0.2 + 0.6 * hash2(i, j, seed + 3)) * cx, (j + 0.3 + 0.4 * hash2(i, j, seed + 4)) * cy
        on = hash2(i, j, seed + 5) < knots
        r = np.hypot((u - px) / 2.6, v - py)
        w = np.where(on, w + 5.0 * np.exp(-(r / 3.2) ** 2) * np.sign(v - py + 1e-6), w)
    rings = 0.5 + 0.5 * np.sin(w * 2.1 + noise(u, v, (30, 6), seed + 7) * 3)
    pores = noise(u, v, (9, 0.9), seed + 9)
    return np.clip(0.62 * rings + 0.38 * pores, 0, 1).astype(np.float32)


# --------------------------------------------------- distance fields, in units; d < 0 is inside --
def circle(X, Y, c, r):
    return np.hypot(X - c[0], Y - c[1]) - r


def ellipse(X, Y, c, a, b, turn=0.0):
    """turn in degrees, clockwise on the glass."""
    x, y = X - c[0], Y - c[1]
    if turn:
        q = math.radians(turn)
        x, y = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
    k = np.hypot(x / a, y / b)
    g = np.hypot(x / (a * a), y / (b * b))
    return np.where(k < 1e-3, -min(a, b), k * (k - 1) / np.maximum(g, 1e-6)).astype(np.float32)


def seg(X, Y, a, b):
    """Distance to a segment: subtract a radius for a capsule."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
    return np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))


def taper(X, Y, a, b, ra, rb):
    """A capsule whose radius goes from ra to rb: limbs, branches, antlers."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
    return np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy)) - (ra + (rb - ra) * t)


def line(X, Y, pts):
    d = seg(X, Y, pts[0], pts[1])
    for a, b in zip(pts[1:], pts[2:]):
        d = np.minimum(d, seg(X, Y, a, b))
    return d


def along(X, Y, pts):
    """(distance to a polyline, arc length of the nearest point, signed side): for ropes, garlands, tails."""
    best = np.full(X.shape, 1e9, np.float32)
    s, side, acc = np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32), 0.0
    for a, b in zip(pts, pts[1:]):
        vx, vy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(vx, vy) + 1e-9
        t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (ln * ln), 0, 1)
        d = np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))
        m = d < best
        best, s = np.where(m, d, best), np.where(m, acc + t * ln, s)
        side = np.where(m, ((X - a[0]) * vy - (Y - a[1]) * vx) / ln, side)
        acc += ln
    return best, s, side


def box(X, Y, x0, y0, x1, y1, r=0.0):
    qx = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r
    qy = np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def poly(X, Y, pts):
    d = line(X, Y, list(pts) + [pts[0]])
    inside = np.zeros(X.shape, bool)
    for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
        if a[1] != b[1]:
            inside ^= ((a[1] > Y) != (b[1] > Y)) & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(inside, -d, d).astype(np.float32)


def curve(pts, n=8, closed=False):
    """Catmull-Rom through pts: a smooth polyline. poly(X, Y, curve(pts, closed=True)) is a smooth blob:
    THE way to draw a figure's silhouette - a dress, a hat, a cat."""
    p = [np.array(q, np.float64) for q in pts]
    m = len(p)
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] for k in (-1, 0, 1, 2)) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed:
        out.append(tuple(p[-1]))
    return out


def union(*d):
    o = d[0]
    for q in d[1:]:
        o = np.minimum(o, q)
    return o


def melt(a, b, k):
    """Union with a fillet of about k units where the two meet."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def cut(a, b):
    return np.maximum(a, -b)


def turned(X, Y, c, deg):
    """The grid turned about c: draw a thing upright in the result and it appears turned by deg clockwise."""
    q = math.radians(deg)
    x, y = X - c[0], Y - c[1]
    return c[0] + x * math.cos(q) + y * math.sin(q), c[1] - x * math.sin(q) + y * math.cos(q)


# ----------------------------------------------------------------------------- shading --
def relief(d, r=6.0, light=LIGHT, dx=1 / SS, dy=ASPECT / SS, flat=0.0):
    """A distance field as a rounded body with a shoulder of r units: brightness 0..1, 0.5 = facing us.
    flat 0..1 flattens the top. light: toward the lamp (a fire at the left and below is (-0.9, 0.4))."""
    h = np.sqrt(np.clip(1 - (1 + np.clip(d, -r, 0) / r) ** 2, 0, 1)) * r * (1 - flat)
    gy, gx = np.gradient(h, dy, dx)
    k = np.hypot(*light) + 1e-6
    n = np.sqrt(gx * gx + gy * gy + 1)
    return np.clip(0.5 - 0.5 * (gx * light[0] + gy * light[1]) / k / n, 0, 1)


def figure(parts, X, Y, outline=0.9, line_=(0.10, 0.05, 0.06), light=LIGHT, r=6.0, tones=None):
    """A character from distance fields, back to front: parts = [(d, colours), ...] or [(d, colours, opts)].
    colours: a ramp (3+ '#rrggbb', dark to light), or an HxWx3 picture used as it is. opts: r (shoulder),
    flat, bias (-1..1 added to the tone), outline (0 for none), line (its colour), tone (your own 0..1 array).
    tones: posterise to that many. Returns (rgb, alpha) for paint(), clip() or animate()."""
    rgb = np.zeros(X.shape + (3,), np.float32)
    al = np.zeros(X.shape, np.float32)
    for p in parts:
        d, cols, o = p[0], p[1], (p[2] if len(p) > 2 else {})
        ol = o.get("outline", outline)
        if ol:
            a = aa(d - ol)[..., None]
            rgb = rgb * (1 - a) + np.asarray(o.get("line", line_), np.float32) * a
            al = np.maximum(al, a[..., 0])
        a = aa(d)[..., None]
        if isinstance(cols, np.ndarray) and cols.ndim == 3:
            c = cols
        else:
            t = o["tone"] if "tone" in o else relief(d, o.get("r", r), o.get("light", light), flat=o.get("flat", 0.0))
            t = t + o.get("bias", 0.0)
            n = o.get("tones", tones)
            c = ramp(cols, steps(t, n) if n else t)
        rgb = rgb * (1 - a) + c * a
        al = np.maximum(al, a[..., 0])
    return rgb, al


def pil(win_shape, x0, y0, fn, over=3):
    """fn(draw, P) draws with Pillow's ImageDraw on a layer over the window; P(x, y) turns units into its
    pixels. Returns (rgb, alpha) at master size. For hundreds of strokes this is faster than fields."""
    h, w = win_shape
    im = Image.new("RGBA", (w * over, h * over), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), lambda x, y: ((x - x0) * SS * over, (y - y0) * SS / ASPECT * over))
    a = np.asarray(im, np.float32).reshape(h, over, w, over, 4) / 255.0
    al = a[..., 3].mean((1, 3))
    c = (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(a[..., 3:].sum((1, 3)), 1e-6)
    return c, al


# --------------------------------------------------------------------------- k-means --
def seeds(L, n, rng, start=None):
    cen = [] if start is None else list(start)
    if not cen:
        cen = [L[rng.integers(len(L))]]
    d = np.full(len(L), np.inf, np.float32)
    for c in cen:
        d = np.minimum(d, ((L - c) ** 2).sum(1))
    while len(cen) < n + (0 if start is None else len(start)):
        if d.sum() <= 1e-9:
            break
        cand = rng.choice(len(L), 5, p=d / d.sum())
        opts = [np.minimum(d, ((L - L[c]) ** 2).sum(1)) for c in cand]
        b = int(np.argmin([o.sum() for o in opts]))
        cen.append(L[cand[b]])
        d = opts[b]
    return np.array(cen)


def assign(A, cen, two=False):
    out = np.empty(len(A), np.int32)
    q = (cen ** 2).sum(1)
    for i in range(0, len(A), 16384):
        a = A[i:i + 16384]
        out[i:i + 16384] = (q[None] - 2 * a @ cen.T).argmin(1)
    return out


def kmeans(L, n, seed=8088, iters=20, fixed=None, limit=14000, weight=None):
    """n centres for the rows of L (plus `fixed` ones that do not move)."""
    rng = np.random.default_rng(seed)
    p = None if weight is None else weight / weight.sum()
    sub = L if len(L) <= limit and weight is None else L[rng.choice(len(L), min(limit, len(L)), weight is not None, p)]
    k0 = 0 if fixed is None else len(fixed)
    cen = seeds(sub, n, rng, fixed)
    for _ in range(iters):
        a = assign(sub, cen)
        new = cen.copy()
        for k in range(k0, len(cen)):
            m = a == k
            if m.any():
                new[k] = sub[m].mean(0)
        if np.abs(new - cen).max() < 1e-4:
            break
        cen = new
    return cen[k0:]


BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16


def thrift(idx, tgt, pal, art, may, tol, lit=6.5, copy=12.0, reach=64, lam=3.0):
    """THE DISK'S FRIEND. A picture packs by what it repeats, and dithered colours next to each other in the palette repeat
    nothing. Here a pixel may be ANY colour within `tol` (oklab, in every light at once) of what was painted, and the one is taken
    that makes a copy of something above or beside it run on. idx (h, w) is changed in place; tgt (h, w, d) and pal (256, d):
    colours as lab_() has them; art: the palette's colours it may use; may (h, w): pixels it may touch. 0.03 to 0.035 is not seen;
    0.05 is, in small props."""
    h, w = idx.shape
    v, t, m, n = idx.reshape(-1), tgt.reshape(h * w, -1), may.reshape(-1), h * w
    e0 = ((t - pal[v]) ** 2).sum(1)
    offs = np.array([1, 2, 3, 4, 8] + [w * k + j for k in range(1, 7) for j in range(-4, 5)], np.int64)
    steps_ = np.arange(reach)
    back = -offs[:, None] + steps_[None] % offs[:, None]             # a copy of its own beginning, as LZ's
    at = int(0)
    t2 = tol * tol
    while at < n:
        r = min(reach, n - at)
        k = offs <= at
        src = v[at + back[k][:, :r]]
        same = src == v[at:at + r]
        d = ((t[at:at + r][None] - pal[src]) ** 2).sum(2)
        e = e0[at:at + r]
        ok = same | (m[at:at + r] & art[src] & ((d <= t2) | (d <= e * 1.02)))
        run = np.logical_and.accumulate(ok, 1)
        gain = np.where(run, lit - np.where(same, 0, lam * np.maximum(d - e, 0) / t2), -1e9)
        sc = np.cumsum(gain, 1) - copy
        b = int(sc.argmax()) if sc.size else 0
        if sc.size and sc.flat[b] > 0:
            o, ln = divmod(b, r)
            v[at:at + ln + 1] = src[o, :ln + 1]
            at += ln + 1
        else:
            at += 1
    return idx


# ------------------------------------------------------------------------------- the scene --
class Scene:
    """Scene(name, lines, split=(a, b), art=(common, top, low), runs=(common, top, low))

    lines: the picture's height in LINES (200 a view, 600 the usual; 800 at the most with nothing else).
    split: lines 0..a-1 are the TOP zone and b.. the LOW one, b - a >= 230; a view never shows both, so each
    has colours of its own, changed while the camera passes the middle (a = 170, b = 430 for 600 lines).
    None: one zone, and art and runs are one number each.
    The counts must fit: 1 + common art + common runs + max(top, low: art + runs) <= 256."""

    oy = 0                                                           # the unit at the picture's top: a card may be the foot of a taller painting

    def __init__(self, name, lines, split=(170, 430), art=(56, 88, 88), runs=(32, 72, 72)):
        self.name, self.h, self.split = name, lines, split
        self.nart = art if split else (art if isinstance(art, int) else sum(art[:2]), 0, 0)
        self.nrun = runs if split else (runs if isinstance(runs, int) else sum(runs[:2]), 0, 0)
        z = max(self.nart[1] + self.nrun[1], self.nart[2] + self.nrun[2])
        self.bank = 1 + self.nart[0] + self.nrun[0]                  # the first zoned colour
        assert self.bank + z <= 256, "%d colours: 256 is the most" % (self.bank + z)
        self.nzone = z
        self.H, self.W = lines * SS, 320 * SS
        self.rgb = np.zeros((self.H, self.W, 3), np.float32)
        self.moods = ["base"]
        self.maps = {}                                               # name -> master-sized 0..1 light maps, yours
        self.flat = np.zeros((lines, 320), bool)                     # pixels never dithered
        self.heavy = np.ones((lines, 320), np.float32)               # how much a pixel counts in choosing colours
        self.hide = np.zeros((lines, 320), bool)                     # in front of everything animated
        self.dither = 0.45
        self.thrift = 0.0                                            # 0.03 to 0.035: thrift() over the plate; adds about 15 s
        self.jobs, self.snows, self.clips_, self.script, self.flick = [], [], [], [], None
        self.views = []

    # -- windows -----------------------------------------------------------------
    def win(self, x0, y0, x1, y1):
        a, b = max(0, math.floor(x0)), min(320, math.ceil(x1))
        c, d = max(0, math.floor((y0 - self.oy) / ASPECT)), min(self.h, math.ceil((y1 - self.oy) / ASPECT))
        return (slice(c * SS, max(c, d) * SS), slice(a * SS, max(a, b) * SS))

    @property
    def all(self):
        return (slice(0, self.H), slice(0, self.W))

    @staticmethod
    def small(win):
        """A master window as one of world pixels."""
        return tuple(slice(q.start // SS, q.stop // SS) for q in win)

    def grid(self, win=None):
        win = win or self.all
        x = ((np.arange(win[1].start, win[1].stop) + 0.5) / SS).astype(np.float32)
        y = ((np.arange(win[0].start, win[0].stop) + 0.5) / SS * ASPECT + self.oy).astype(np.float32)
        return np.meshgrid(x, y)

    # -- paint -------------------------------------------------------------------
    def paint(self, win, rgb, a=1.0):
        v = self.rgb[win]
        a = np.clip(np.broadcast_to(np.asarray(a, np.float32), v.shape[:2]), 0, 1)[..., None]
        v += (np.asarray(rgb, np.float32) - v) * a

    def shade(self, win, a, colour=(0.02, 0.01, 0.04)):
        """Darken toward `colour` by a (0..1): cast shadows, corners."""
        self.paint(win, np.asarray(colour, np.float32), a)

    def glow(self, win, a, colour):
        """Add light: screen `colour` over the picture by a (0..1)."""
        v = self.rgb[win]
        v += (1 - v) * np.asarray(colour, np.float32) * np.clip(a, 0, 1)[..., None]

    def relight(self, mood, glow, rgb, win):
        """HOW A PAINTED PIXEL LOOKS in `mood`, with the fire flaring (glow = 1) or not (0). Replace it:
        s.relight = my_function. rgb: HxWx3 of the master window win; use s.maps["fire"][win] and the like.
        ("base", 0) should answer rgb itself."""
        return rgb

    # -- motion ------------------------------------------------------------------
    def animate(self, group, win, fn, frames, n=16, ms=60, kind="cycle", zone=None, free=None, over=False, seq=None):
        """fn(X, Y, k) -> (rgb, alpha), k = 0..frames-1, over the finished picture. Calls with one `group`
        share its n colours and its clock. zone: "top", "low" or None (the common runs; anywhere).
        free: an (h, 320) mask of where it may show. over: on top of s.hide too.
        kind "cycle": plays for ever, a frame every ms (ms may be 0 and the script starts it with "rate").
        kind "state": the script chooses the frame ("state", group, k, seconds).
        seq: the order the frames are shown in, if not 0, 1, 2 ... (a fire wants an irregular one)."""
        for j in self.jobs:
            if j["group"] == group:
                assert j["frames"] == frames and j["zone"] == zone
                break
        else:
            j = dict(group=group, frames=frames, n=n, ms=ms, kind=kind, zone=zone, seq=seq, items=[])
            self.jobs.append(j)
        j["items"].append((win, fn, free, over))

    def snow(self, group, mask, layers=((14, 1, 2.2, 0.9),), n=12, ms=70, zone=None, colour=(0.93, 0.96, 1.0), backs=2, seed=1, slant=0.0, tol=0.022):
        """Snow falling through `mask` (h, 320, bool; world pixels). layers: (flakes per 1000 pixels, size 1..3,
        lines a step, brightness) - far ones small, slow and dim, near ones big and quick. A layer costs
        n x backs colours, all of them every ms. A flake falls n steps and the next on its track follows, so it
        never stops. backs: how many tones of background it is shown against (more for a sky with a gradient). An unlit
        place has one of those tones, so a flake is left out where the picture is further than `tol` (oklab) from all
        of them: a string of dots there is a picture too varied for its backs - raise them, or mask that part out."""
        self.snows.append(dict(group=group, mask=mask, layers=layers, n=n, ms=ms, zone=zone, colour=colour, backs=backs, seed=seed, slant=slant, tol=tol))

    def clip(self, name, win, fn, poses, seqs, hold=None, free=None, dither=None):
        """A thing that is REDRAWN. fn(X, Y, k) -> (rgb, alpha) for pose k, over the finished picture; pose 0 is
        its HOME, what the picture shows when nothing plays. poses: how many. seqs: {name: [(pose, ms), ...]};
        a sequence starts and ends anywhere, the script says "play" (once, then its `hold` loop again) or
        "loop". hold: the sequence that runs by itself from the start (None: home, still).
        A step costs what CHANGES between its two poses: 1,000 pixels are about 30,000 clocks, half a refresh.
        Keep a step under 2,500 pixels, big ones at 80 ms or more; save() prints them."""
        self.clips_.append(dict(name=name, win=win, fn=fn, poses=poses, seqs=seqs, hold=hold, free=free, dither=dither))

    def flicker(self, levels=(3, 5, 2, 6, 4, 8, 3, 1, 4, 7, 5, 2), ms=110, most=44):
        """The room's light follows the fire: level 0..8 between relight(m, 0) and relight(m, 1). most: how many
        colours may move, the ones that matter."""
        self.flick = dict(levels=list(levels), ms=ms, most=most)

    def view(self, name, line):
        self.views.append((name, line))

    # -- the compiler ------------------------------------------------------------
    @staticmethod
    def down(a):
        h, w = a.shape[:2]
        return a.reshape((h // SS, SS, w // SS, SS) + a.shape[2:]).mean((1, 3))

    def states(self):
        return [(m, g) for m in self.moods for g in ((0, 1) if self.flick else (0,))]

    def feat(self, rgb, win):
        """rgb (master, HxWx3) -> world pixels x (3 x states) rgb, in every light."""
        return np.concatenate([self.down(np.clip(self.relight(m, g, rgb, win), 0, 1)) for m, g in self.states()], -1).astype(np.float32)

    def lab_(self, F):
        s = F.shape[-1] // 3
        w = [1.0 if i == 0 else 0.55 for i in range(s)]
        return np.concatenate([oklab(F[..., 3 * i:3 * i + 3]) * w[i] for i in range(s)], -1)

    def zone_rows(self):
        if not self.split:
            return [(None, 0, self.h)]
        a, b = self.split
        return [(None, a, b), ("top", 0, a), ("low", b, self.h)]

    def match(self, L, z, y0, x0, gain, flat=None):
        """Lab features (h, w, c) -> palette indices, using the colours zone z may show."""
        ids, cen = self.table[z]
        h, w = L.shape[:2]
        A = L.reshape(h * w, -1)
        c1 = assign(A, cen)
        e = A - cen[c1]
        g = np.full(len(A), gain, np.float32)
        if flat is not None:
            g[flat.reshape(-1)] = 0
        c2 = assign(A + g[:, None] * e, cen)
        v = cen[c2] - cen[c1]
        q = (e * v).sum(-1) / np.maximum((v * v).sum(-1), 1e-9)
        q0 = 0.5 / (1 + np.maximum(g, 1e-3))
        f = np.clip((q - q0) / (0.5 - q0), 0, 1) * 0.5
        yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]
        thr = BAYER4[yy % 4, xx % 4].reshape(-1)
        return ids[np.where((c2 != c1) & (f > thr), c2, c1)].reshape(h, w)

    def compile(self, verbose=True):
        say = print if verbose else (lambda *a: None)
        S = self.states()
        full = self.feat(self.rgb, self.all)
        lab = self.lab_(full)
        # the clips' poses, painted over the finished picture, are part of what the colours are chosen for
        for c in self.clips_:
            X, Y = self.grid(c["win"])
            sw = self.small(c["win"])
            base = self.rgb[c["win"]]
            c["F"], c["A"] = [], []
            for k in range(c["poses"]):
                rgb, a = c["fn"](X, Y, k)
                a = np.clip(np.broadcast_to(np.asarray(a, np.float32), X.shape), 0, 1)
                f = self.feat(base * (1 - a[..., None]) + np.asarray(rgb, np.float32) * a[..., None], c["win"])
                on = self.down(a) > 0.35
                on &= ~self.hide[sw]
                if c["free"] is not None:
                    on &= c["free"][sw]
                c["F"].append(f)
                c["A"].append(on)
        self.table, self.artpal = {}, {}
        fixed_ids, fixed_cen = np.zeros(1, np.int32), np.zeros((1, lab.shape[-1]), np.float32)
        fixed_rgb = np.zeros((1, full.shape[-1]), np.float32)
        for zi, (z, y0, y1) in enumerate(self.zone_rows()):
            P, W, R = [lab[y0:y1].reshape(-1, lab.shape[-1])], [self.heavy[y0:y1].reshape(-1)], [full[y0:y1].reshape(-1, full.shape[-1])]
            for c in self.clips_:
                sw = self.small(c["win"])
                r0, r1 = max(y0, sw[0].start) - sw[0].start, min(y1, sw[0].stop) - sw[0].start
                if r1 > r0:
                    for f, on in zip(c["F"], c["A"]):
                        q = f[r0:r1][on[r0:r1]]
                        P.append(self.lab_(q))
                        R.append(q)
                        W.append(np.full(len(q), 2.0 / max(1, c["poses"]) ** 0.5, np.float32) * self.heavy[sw][r0:r1][on[r0:r1]])
            P, W, R = np.concatenate(P), np.concatenate(W), np.concatenate(R)
            n = self.nart[0] if z is None else self.nart[1 if z == "top" else 2]
            cen = kmeans(P, n, fixed=fixed_cen, weight=W, limit=20000)
            allc = np.concatenate([fixed_cen, cen])
            a = assign(P, allc)
            first = 1 if z is None else self.bank
            ids = np.concatenate([fixed_ids, np.arange(first, first + len(cen), dtype=np.int32)])
            rgbs = np.zeros((len(cen), full.shape[-1]), np.float32)
            for k in range(len(cen)):
                m = a == k + len(fixed_cen)
                rgbs[k] = (R[m] * W[m, None]).sum(0) / W[m].sum() if m.any() else 0
            self.table[z] = (ids, allc)
            self.artpal[z] = (first, rgbs)
            if z is None:
                fixed_ids, fixed_cen = ids, allc
                fixed_rgb = np.concatenate([fixed_rgb, rgbs])
        idx = np.zeros((self.h, 320), np.uint8)
        for z, y0, y1 in self.zone_rows():
            idx[y0:y1] = self.match(lab[y0:y1], z, y0, 0, self.dither, self.flat[y0:y1])
        # palette runs
        nxt = {None: 1 + self.nart[0], "top": self.bank + self.nart[1], "low": self.bank + self.nart[2]}
        end = {None: self.bank, "top": 256 if self.split else 0, "low": 256 if self.split else 0}
        if self.split:
            end["top"] = end["low"] = self.bank + self.nzone
        self.runs = []
        label = np.zeros((self.h, 320), np.uint8)
        moods = [S.index((m, 0)) for m in self.moods]

        def alloc(name, z, n, frames, ms, kind, seq):
            i = nxt[z]
            assert i + n <= end[z], "%s: %d colours, zone %s has %d left" % (name, n, z or "common", end[z] - i)
            nxt[z] += n
            self.runs.append(dict(name=name, start=i, n=n, zone=z, ms=ms, kind=kind, frames=frames, seq=seq))
            return i
        rows = {None: (0, self.h), "top": (0, self.split[0]) if self.split else None, "low": (self.split[1], self.h) if self.split else None}
        for j in self.jobs:
            F, hist, where = j["frames"], [], []
            for win, fn, free, over in j["items"]:
                sw = self.small(win)
                X, Y = self.grid(win)
                b = self.rgb[win]
                fr = []
                for k in range(F):
                    rgb, a = fn(X, Y, k)
                    a = np.clip(np.broadcast_to(np.asarray(a, np.float32), X.shape), 0, 1)[..., None]
                    p = b * (1 - a) + np.asarray(rgb, np.float32) * a
                    fr.append(np.concatenate([self.down(np.clip(self.relight(m, 0, p, win), 0, 1)) for m in self.moods], -1))
                fr = np.array(fr, np.float32)
                yy = np.arange(sw[0].start, sw[0].stop)[:, None]
                ok = (yy >= rows[j["zone"]][0]) & (yy < rows[j["zone"]][1]) & (label[sw] == 0)
                if not over:
                    ok = ok & ~self.hide[sw]
                if free is not None:
                    ok = ok & free[sw]
                mv = ok & ((fr.max(0) - fr.min(0)).max(-1) > 0.035)
                hist.append(fr[:, mv].transpose(1, 0, 2))
                where.append((sw, mv))
            P = np.concatenate(hist)
            if not len(P):
                say("  %s: nothing moves there" % j["group"])
                continue
            q = P.reshape(len(P), -1, 3)
            L = oklab(q).reshape(len(P), -1) / math.sqrt(q.shape[1])
            cen = kmeans(L, j["n"], limit=9000)
            a = assign(L, cen)
            keep = [k for k in range(len(cen)) if (a == k).any()]
            med = []
            for k in keep:                                           # a real pixel's history, not a mean: crisp
                m = np.flatnonzero(a == k)
                med.append(P[m[((L[m] - cen[k]) ** 2).sum(1).argmin()]])
            med = np.array(med)                                      # n, frames, 3 x moods
            a = np.searchsorted(keep, a)
            i = alloc(j["group"], j["zone"], len(keep), med.transpose(1, 0, 2), j["ms"], j["kind"], j["seq"])
            at = 0
            for sw, mv in where:
                c = int(mv.sum())
                label[sw][mv] = i + a[at:at + c]
                at += c
            say("  run  %-12s %6d px %3d frames of %4s ms %3d colours %s" % (j["group"], len(P), F, j["ms"], len(keep), j["zone"] or "common"))
        for s in self.snows:
            rng = np.random.default_rng(s["seed"])
            m = s["mask"] & (label == 0) & ~self.hide
            r = rows[s["zone"]]
            m[:r[0]] = False
            m[r[1]:] = False
            ys, xs = np.nonzero(m)
            bg = np.concatenate([full[..., 3 * i:3 * i + 3] for i in moods], -1)
            B = max(1, s["backs"])
            Lb = oklab(bg[m].reshape(-1, 3)).reshape(len(ys), -1)
            cb = kmeans(Lb, B, limit=6000)
            back = np.zeros((self.h, 320), np.int32)
            back[m] = assign(Lb, cb)
            near = np.zeros((self.h, 320), bool)
            near[m] = np.abs(Lb - cb[back[m]]).reshape(len(ys), -1, 3).max((1, 2)) < s["tol"]
            off = np.array([bg[m][back[m] == k].mean(0) if (back[m] == k).any() else bg[m].mean(0) for k in range(len(cb))])
            for li, (dens, size, speed, bright) in enumerate(s["layers"]):
                n = s["n"]
                span = n * speed
                col = np.tile(np.asarray(s["colour"], np.float32), len(moods))
                fr = []
                for f in range(n):
                    fr.append([np.clip(off[b] * (1 - bright * w) + col * bright * w, 0, 1) for p in range(n) for b in range(len(cb))
                               for w in [{0: 1.0}.get((f - p) % n, 0.0)]])
                i = alloc(s["group"] + "-%d" % li, s["zone"], n * len(cb), np.array(fr, np.float32), s["ms"], "cycle", None)
                lab2 = np.zeros((self.h, 320), np.int32) - 1
                tracks = int(len(ys) * dens / 1000.0 * span / max(1, ys.max() - ys.min() + 1)) + 1
                y0, y1 = ys.min(), ys.max()
                for _ in range(tracks * 1):
                    x = rng.uniform(xs.min(), xs.max() + 1)
                    ph0, w1, sw_ = rng.uniform(0, span), rng.uniform(0, TAU), rng.uniform(0.5, 2.2)
                    y = y0 - ph0
                    st = 0
                    while y <= y1:
                        q = [(int(y) + dy, int(x + s["slant"] * (y - y0) + sw_ * math.sin(w1 + y / 17.0)) + dx)
                             for dy in range(size if size < 3 else 2) for dx in range(size if size < 3 else 3)]
                        q = [(a, b) for a, b in q if 0 <= a < self.h and 0 <= b < 320 and m[a, b]]
                        if all(near[a, b] for a, b in q):            # the whole flake, or none of it
                            for a, b in q:
                                if lab2[a, b] < 0:
                                    lab2[a, b] = i + (st % n) * len(cb) + back[a, b]
                        st += 1
                        y += speed
                k = (lab2 >= 0) & (label == 0)
                label[k] = lab2[k]
                say("  snow %-12s %6d px %3d frames of %4d ms %3d colours %s" % (s["group"], int(k.sum()), n, s["ms"], n * len(cb), s["zone"] or "common"))
        plate = np.where(label > 0, label, idx).astype(np.uint8)
        if self.thrift:
            for z, y0, y1 in self.zone_rows():
                ids, cen = self.table[z]
                pal, art = np.zeros((256, cen.shape[1]), np.float32), np.zeros(256, bool)
                pal[ids], art[ids] = cen, True
                p = plate[y0:y1].copy()
                plate[y0:y1] = thrift(p, lab[y0:y1], pal, art, label[y0:y1] == 0, self.thrift)
        # the clips, as index pictures over the labelled plate
        self.clipdata = []
        owner = np.full((self.h, 320), -1, np.int16)
        for ci, c in enumerate(self.clips_):
            sw = self.small(c["win"])
            px = []
            for f, on in zip(c["F"], c["A"]):
                L = self.lab_(f)
                im = plate[sw].copy()
                for z, y0, y1 in self.zone_rows():
                    r0, r1 = max(y0, sw[0].start) - sw[0].start, min(y1, sw[0].stop) - sw[0].start
                    if r1 > r0:
                        g = self.dither * 0.5 if c["dither"] is None else c["dither"]
                        q = self.match(L[r0:r1], z, sw[0].start + r0, sw[1].start, g)
                        im[r0:r1] = np.where(on[r0:r1], q, im[r0:r1])
                px.append(im)
            c["px"] = np.array(px)
            ch = (c["px"] != c["px"][0]).any(0)
            o = owner[sw]
            if (ch & (o >= 0)).any():
                print("  WARNING: clip %s changes %d pixels that clip %s changes too" % (c["name"], int((ch & (o >= 0)).sum()), self.clips_[int(o[ch & (o >= 0)][0])]["name"]))
            o[ch] = ci
        for c in self.clips_:
            sw = self.small(c["win"])
            plate[sw] = np.where((c["px"] != c["px"][0]).any(0) | c["A"][0], c["px"][0], plate[sw])
        for c in self.clips_:
            cost = 0
            for nm, q in c["seqs"].items():
                p = 0 if nm != c["hold"] else q[-1][0]
                for k, ms in q:
                    cost = max(cost, int((c["px"][k] != c["px"][p]).sum()))
                    p = k
            say("  clip %-12s %3d poses, %d sequences, worst step %d pixels" % (c["name"], c["poses"], len(c["seqs"]), cost))
        self.plate = plate
        self.full, self.moodix = full, moods
        used = {z: nxt[z] for z in nxt}
        say("  colours: art %s, runs common %d of %d%s" % (self.nart, used[None] - 1 - self.nart[0], self.nrun[0],
            "" if not self.split else ", top %d of %d, low %d of %d" % (used["top"] - self.bank - self.nart[1], self.nzone - self.nart[1], used["low"] - self.bank - self.nart[2], self.nzone - self.nart[2])))
        for z in ((None,) if not self.split else ("top", "low")):
            rate = sum(r["n"] * 1000.0 / r["ms"] for r in self.runs if r["zone"] in (None, z) and r["ms"] and r["kind"] == "cycle")
            rate += self.flick["most"] * 1000.0 / self.flick["ms"] if self.flick else 0
            say("  colour writes a refresh, camera at the %s: %.1f mean (48 is the most a blank takes; keep the mean under %d)" % (z or "picture", rate / HZ, 40 if CARD else 22))

    # -- playing it on the host --------------------------------------------------
    def bake(self):
        """The document: everything in plain numbers, as the player page and the packer read it."""
        S = self.states()
        nm = len(self.moods)
        zs = ("top", "low") if self.split else (None,)
        doc = dict(name=self.name, lines=self.h, split=self.split, bank=self.bank, moods=self.moods, views=self.views, script=self.script, art={}, runs=[], clips=[])
        if CARD:
            doc["view"] = VIEW
        b64 = lambda a: base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(), 9)).decode()  # noqa: E731
        doc["plate"] = b64(self.plate)
        for z in dict.fromkeys((None, *zs)):
            first, q = self.artpal[z]
            doc["art"][z or "common"] = dict(first=first, n=len(q), rgb=[b64(dac(q[:, 3 * S.index((m, 0)):][:, :3])) for m in self.moods],
                                             glow=[b64(dac(q[:, 3 * S.index((m, 1)):][:, :3])) for m in self.moods] if self.flick else None)
        if self.flick:                                               # which colours follow the fire: the ones that show it
            for z in dict.fromkeys((None, *zs)):
                first, q = self.artpal[z]
                cnt = np.bincount(self.plate.reshape(-1), minlength=256)[first:first + len(q)]
                diff = np.abs(q[:, 3 * S.index((self.moods[0], 1)):][:, :3] - q[:, :3]).max(1)
                want = self.flick["most"] // (2 if self.split else 1)
                k = np.argsort(-(diff * np.sqrt(cnt + 1)))[:want]
                doc["art"][z or "common"]["flick"] = sorted(int(first + i) for i in k if diff[i] > 0.012)
            doc["flicker"] = dict(levels=self.flick["levels"], ms=self.flick["ms"])
        for r in self.runs:
            f = np.asarray(r["frames"])
            doc["runs"].append(dict(name=r["name"], start=r["start"], n=r["n"], zone=r["zone"], ms=r["ms"], kind=r["kind"], seq=r["seq"], frames=len(f),
                                    rgb=[b64(dac(f[:, :, 3 * m:3 * m + 3])) for m in range(nm)]))
        for c in self.clips_:
            sw = self.small(c["win"])
            doc["clips"].append(dict(name=c["name"], x=sw[1].start, y=sw[0].start, w=sw[1].stop - sw[1].start, h=sw[0].stop - sw[0].start, poses=c["poses"],
                                     px=b64(c["px"]), seqs={k: [[int(a), int(b)] for a, b in v] for k, v in c["seqs"].items()}, hold=c["hold"]))
        return doc

    def palette(self, sec=0.0, mood=0, zone="top", level=None, states=None):
        """256 x 3 bytes at a time."""
        S = self.states()
        p = np.zeros((256, 3), np.float32)
        lv = 0
        if self.flick:
            lv = self.flick["levels"][int(sec * 1000 / self.flick["ms"]) % len(self.flick["levels"])] / 8 if level is None else level
        for z in (None, zone if self.split else None):
            first, q = self.artpal[z]
            a = q[:, 3 * S.index((self.moods[mood], 0)):][:, :3]
            if self.flick:
                a = a + (q[:, 3 * S.index((self.moods[mood], 1)):][:, :3] - a) * lv
            p[first:first + len(q)] = a
        for r in self.runs:
            if r["zone"] in (None, zone):
                f = np.asarray(r["frames"])
                q = r["seq"] or list(range(len(f)))
                k = (states or {}).get(r["name"], q[int(sec * 1000 / r["ms"]) % len(q)] if r["ms"] and r["kind"] == "cycle" else 0)
                p[r["start"]:r["start"] + r["n"]] = f[k][:, 3 * mood:3 * mood + 3]
        return dac8(dac(p))

    def picture(self, line=None, sec=0.0, mood=0, scale=3, poses=None, crop=None, states=None, level=None):
        """What the glass shows with `line` at the top (None: the whole picture), as an Image at the true shape.
        poses: {clip: pose}. crop: (x0, y0, x1, y1) in UNITS. states: {run: frame}. mood: its number."""
        px = self.plate.copy()
        for c in self.clips_:
            k = (poses or {}).get(c["name"], 0)
            sw = self.small(c["win"])
            ch = (c["px"] != c["px"][0]).any(0)
            px[sw] = np.where(ch, c["px"][k], px[sw])
        if self.split:
            a, b = self.palette(sec, mood, "top", level, states), self.palette(sec, mood, "low", level, states)
            m = (self.split[0] + self.split[1]) // 2
            im = np.concatenate([a[px[:m]], b[px[m:]]])
        else:
            im = self.palette(sec, mood, None, level, states)[px]
        if crop:
            im = im[max(0, int((crop[1] - self.oy) / ASPECT)):int(math.ceil((crop[3] - self.oy) / ASPECT)), int(crop[0]):int(crop[2])]
        elif line is not None:
            im = im[line:line + VIEW]
        return Image.fromarray(im).resize((im.shape[1] * scale, int(round(im.shape[0] * scale * ASPECT))), Image.NEAREST)

    def sheet(self, path, shots, cols=2, scale=3):
        """shots: a list of dicts of picture()'s arguments. One image to LOOK at."""
        ims = [self.picture(scale=scale, **q) for q in shots]
        w, h = max(i.size[0] for i in ims), max(i.size[1] for i in ims)
        r = -(-len(ims) // cols)
        o = Image.new("RGB", (cols * (w + 6) - 6, r * (h + 6) - 6), (70, 70, 80))
        for k, i in enumerate(ims):
            o.paste(i, ((k % cols) * (w + 6), (k // cols) * (h + 6)))
        o.save(path)

    def save(self, outdir=None):
        """compile, then out/<name>.json (what everything else reads) and out/<name>.png (the whole picture)."""
        outdir = outdir or OUT
        os.makedirs(outdir, exist_ok=True)
        self.compile()
        doc = self.bake()
        p = os.path.join(outdir, self.name + ".json")
        json.dump(doc, open(p, "w"), separators=(",", ":"))
        self.picture(scale=1).save(os.path.join(outdir, self.name + ".png"))
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "tools"))
            z = len(zlib.compress(self.plate.tobytes(), 9))
            say = "  plate %d bytes by deflate (a floor for the disk: 50,000 is the budget for 600 lines)" % z
            zc = sum(len(zlib.compress(np.concatenate([(c["px"][k] ^ c["px"][k - 1]) for k in range(c["poses"])]).tobytes(), 9)) for c in self.clips_)
            print(say + ", clips about %d (40,000 is the budget)" % zc)
        finally:
            pass
        return doc


if __name__ == "__main__":
    print(__doc__)
