#!/usr/bin/env python3
"""THE CUTAWAY: the log cabin cut open like a doll's house, and Santa's way down the chimney (docs/FIRESIDE-SPEC.md).

600 lines, 720 units: the roof and the sky (0-240), the loft where the elves work (240-480), the room (480-720), and one
flue through all of it, open to us from the snow on its rim to the hearth.

HOW IT IS PAINTED. Things are painted in their own colours, as if under a good white lamp; House.finish() then lights the
picture: rgb * light(x, y, "base"). A figure in a clip is painted the same way and has one light, that of where it is. relight() goes from the base light to a mood's by the ratio of the two.
"""
import math

import numpy as np

import firekit as F
from firekit import TAU, aa, curve, ramp, rgb8, smooth, steps

SS = F.SS
W, H = 320, 720
# ------------------------------------------------------------------------------ the plan of the house, in units --
FX0, FX1 = 245.0, 295.0                 # the flue, inside
SX0, SX1 = 231.0, 309.0                 # the stack, outside
CHIM = 130.0                            # its rim
LOFT = 458.0                            # the loft's floor
ROOM = 660.0                            # where the room's far wall meets the floor
HEARTH = 694.0                          # the hearth stone's front edge
OPEN = (233.0, 612.0, 299.0, 684.0)     # the fire's opening
FIRE = (266.0, 664.0)
LAMP = (128.0, 306.0)                   # the lantern over the bench
MOON = (66.0, 84.0)
INK = "#2a0c10"


def roof(x):
    """The snow's top along the roof."""
    x = np.asarray(x, np.float32)
    return 217 - 13 * smooth(0, 120, x) + 1.6 * np.sin(x / 23.0) + 0.9 * np.sin(x / 9.0 + 1)


# ------------------------------------------------------------------------------------------ colours (dark to light) --
LOG = ["#2c1008", "#6a3014", "#a8602a", "#d99448", "#f6c67c"]
HONEY = ["#3a1a0a", "#7e421a", "#b87632", "#e0a454", "#fbd48c"]
DARKW = ["#1c0a08", "#401c10", "#6c341a", "#985026", "#c87c40"]
STONE = ["#2a2026", "#5a4a4a", "#8a7468", "#bca48c", "#e8d4b4"]
SOOT = ["#0c0608", "#1c1012", "#30201e", "#48322a", "#604638"]
RED = ["#4a0614", "#8a0e1c", "#c42026", "#ea4a34", "#ff8a5c"]
GREEN = ["#0a2820", "#155038", "#2a7c44", "#5aa84c", "#a4d468"]
WHITE = ["#7c6070", "#b89ea0", "#e4d2c4", "#fff4e0", "#ffffff"]
SNOW = ["#40508c", "#6c80b4", "#a4b4d8", "#dce4f0", "#ffffff"]
SKIN = ["#93402e", "#cf7a54", "#f0ac80", "#ffd2a8", "#ffe9cc"]
GOLD = ["#5a2c08", "#a05c10", "#dc9a20", "#ffd050", "#fff4b0"]
IRON = ["#100c14", "#241e2a", "#3e3642", "#645a60", "#9c9088"]
BLUE = ["#101c48", "#203c80", "#3868b4", "#6ca0d8", "#b4dcf4"]
CREAM = ["#8a5a48", "#c89c78", "#ecd0a4", "#fff0cc", "#fffaea"]
BROWN = ["#2a120c", "#5a2c18", "#8a4c26", "#b87840", "#dcA868"]


# ---------------------------------------------------------------------------------------------------- the light --
def light(X, Y, m="base", glow=0.0):
    """The light that falls at a place, rgb: 1 is a thing seen in its own colour."""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    fire = {"base": 1.0, "out": 0.0, "late": 0.92}[m] * (1 + 0.55 * glow)
    lamp = {"base": 1.0, "out": 1.0, "late": 0.35}[m]
    tree = {"base": 0.8, "out": 1.15, "late": 1.5}[m]
    o = np.zeros(X.shape + (3,), np.float32)

    def add(c, k):
        o[...] += np.asarray(c, np.float32) * np.asarray(k, np.float32)[..., None]
    out = np.maximum(smooth(18, 13, Y - roof(X)), smooth(208, 200, Y) * (X > SX0 - 2))   # the night, down to the snow's foot
    loft = (1 - out) * smooth(LOFT + 14, LOFT + 6, Y)
    room = 1 - out - loft
    # night: the moon from the upper left, and what comes up out of the flue
    add((0.80, 0.86, 1.02), out * 0.96)
    # the loft: a lantern, and a blue corner
    d = np.hypot((X - LAMP[0]) / 1.25, Y - LAMP[1] - 26)
    add((0.24, 0.17, 0.20), loft)
    add((1.0, 0.74, 0.44), loft * lamp * (1.12 / (1 + (d / 82) ** 2.2)))
    add((0.10, 0.16, 0.34), loft * np.exp(-((X - 34) ** 2 + (Y - 300) ** 2) / 2600))
    # the room
    add((0.22, 0.125, 0.125), room)
    d = np.hypot((X - FIRE[0]) / 1.15, (Y - FIRE[1]) / 0.95)
    k = 1.0 / (1 + (d / 78) ** 2.0)
    k = k * (1 - 0.45 * smooth(0, 50, 560 - Y) * smooth(SX0 - 40, SX0, X))
    add((1.18, 0.70, 0.34), room * fire * k)
    add((0.95, 0.66, 0.36), room * tree * 0.52 * np.exp(-((X - 52) ** 2 / 3600 + (Y - 600) ** 2 / 7200)))
    add((0.95, 0.62, 0.32), room * tree * 0.62 * np.exp(-((X - 42) ** 2 / 1500 + (Y - 706) ** 2 / 260)))
    add((0.12, 0.17, 0.30), room * 0.9 * np.exp(-((X - 126) ** 2 / 1500 + (Y - 536) ** 2 / 2600)))
    add((0.26, 0.17, 0.11) if m != "out" else (0.30, 0.22, 0.20), room * np.exp(-((X - 170) ** 2 / 9000 + (Y - 610) ** 2 / 8000)))
    if m == "out":
        add((0.62, 0.44, 0.30), room * np.exp(-((X - 262) ** 2 / 3000 + (Y - 640) ** 2 / 4200)))
        add((0.34, 0.24, 0.16), room)
    # inside the flue the fire's light climbs, and at its foot it is strong
    q = smooth(FX0 - 1, FX0 + 1, X) * smooth(FX1 + 1, FX1 - 1, X) * (Y > CHIM) * np.maximum(smooth(584, 582, Y), smooth(598, 600, Y) * smooth(690, 684, Y))
    add((1.10, 0.50, 0.16), q * fire * (0.95 * np.exp(-np.clip(620 - Y, 0, 900) / 105.0) + 0.16))
    add((0.18, 0.16, 0.22), q * 0.6)
    return o


def lit(rgb, at, k=0.62):
    """A figure in the light of where it stands (one light for all of it: its tones stay flat, and it can move for few bytes),
    but never quite in the dark: we want to see faces."""
    L = light(np.float32([[at[0]]]), np.float32([[at[1]]]))[0, 0]
    g = max(float(L.mean()), 1e-3)
    return np.clip(rgb * (L * k + (1 - k) * (0.62 + 0.38 * L / g * min(g, 1.1))), 0, 1)


# ------------------------------------------------------------------------------------------------ drawing figures --
def rot(p, c, deg):
    q = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q))


class Fig:
    """A picture made of parts, back to front, on a grid of units: closed curves with a few tones and an inked edge."""

    def __init__(self, X, Y, light=(-0.55, -0.83), ink=INK, w=1.0, rgb=None):
        self.X, self.Y, self.lt, self.ink, self.w = X, Y, light, ink, w
        self.rgb = np.zeros(X.shape + (3,), np.float32) if rgb is None else rgb
        self.al = np.zeros(X.shape, np.float32)
        self.last = None

    def box(self, x0, y0, x1, y1):
        m = (self.X > x0) & (self.X < x1) & (self.Y > y0) & (self.Y < y1)
        r, c = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
        if not len(r) or not len(c):
            return None
        return (slice(max(r[0] - 1, 0), r[-1] + 2), slice(max(c[0] - 1, 0), c[-1] + 2))

    def lay(self, s, c, a):
        a = np.clip(a, 0, 1)
        q = a[..., None]
        self.rgb[s] = self.rgb[s] * (1 - q) + np.asarray(c, np.float32) * q
        self.al[s] = np.maximum(self.al[s], a)

    def shape(self, fn, bb, cols, r=5.0, n=5, ink=1.0, line=None, bias=0.0, g=None, flat=0.0, tone=None, into=None, lt=None, soft=0.2, alpha=1.0, keep=True, amp=1.0):
        """fn(X, Y) -> d. r: the shoulder; n: tones; g = (dx, dy, x, y): the tone rises by 1 for dx units right of x...;
        into: only inside that earlier shape (what shape() gave back)."""
        s = self.box(bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4)
        if s is None:
            return None
        X, Y = self.X[s], self.Y[s]
        d = fn(X, Y).astype(np.float32)
        lim = 1.0
        if into is not None and into is not False:
            lim = np.zeros(X.shape, np.float32)
            full = np.full(self.X.shape, 9.0, np.float32)
            full[into[0]] = into[1]
            lim = aa(full[s])
        if ink:
            self.lay(s, rgb8(line or self.ink), aa(d - ink * self.w) * lim * alpha)
        if isinstance(cols, np.ndarray) and cols.ndim == 1 or isinstance(cols, str):
            c = rgb8(cols) if isinstance(cols, str) else cols
        else:
            t = 0.5 + (F.relief(d, r, lt or self.lt, flat=flat) - 0.5) * amp if tone is None else tone(X, Y, d)
            t = t + bias
            if g is not None:
                t = t + (X - g[2]) * g[0] + (Y - g[3]) * g[1]
            c = ramp(cols, steps(np.clip(t, 0, 1), n, soft) if n else t)
        self.lay(s, c, aa(d) * lim * alpha)
        o = (s, d)
        if keep:
            self.last = o
        return o

    def blob(self, pts, cols, k=6, sharp=False, **o):
        p = list(pts) if sharp else curve(pts, k, closed=True)
        q = np.array(p)
        return self.shape(lambda X, Y: F.poly(X, Y, p), (q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()), cols, **o)

    def oval(self, c, a, b, cols, turn=0.0, **o):
        m = max(a, b)
        return self.shape(lambda X, Y: F.ellipse(X, Y, c, a, b, turn), (c[0] - m, c[1] - m, c[0] + m, c[1] + m), cols, **o)

    def limb(self, pts, r0, r1, cols, k=6, **o):
        """A tapering tube along a smooth line."""
        p = curve(pts, k) if len(pts) > 2 else list(pts)
        q = np.array(p)
        m = max(r0, r1)
        ln = np.r_[0, np.cumsum(np.hypot(*(q[1:] - q[:-1]).T))]

        def fn(X, Y):
            d, s, _ = F.along(X, Y, p)
            return d - (r0 + (r1 - r0) * s / ln[-1])
        return self.shape(fn, (q[:, 0].min() - m, q[:, 1].min() - m, q[:, 0].max() + m, q[:, 1].max() + m), cols, **o)

    def stroke(self, pts, w, col, k=6, closed=False, into=None, alpha=1.0, ends=None):
        """A pen line of width w; ends: it thins toward both ends."""
        p = curve(pts, k, closed) if len(pts) > 2 else list(pts)
        if closed:
            p = p + [p[0]]
        q = np.array(p)
        ln = np.r_[0, np.cumsum(np.hypot(*(q[1:] - q[:-1]).T))][-1]

        def fn(X, Y):
            d, s, _ = F.along(X, Y, p)
            if ends:
                return d - w / 2 * (0.35 + 0.65 * np.sin(np.clip(s / ln, 0, 1) * math.pi) ** 0.6)
            return d - w / 2
        return self.shape(fn, (q[:, 0].min() - w, q[:, 1].min() - w, q[:, 0].max() + w, q[:, 1].max() + w), col if isinstance(col, (str, np.ndarray)) else col, ink=0, into=into, alpha=alpha, keep=False)

    def tint(self, c, a, b, col, k, turn=0.0, into=None):
        """A soft patch of colour: a blush, a shadow."""
        m = max(a, b) * 1.3
        s = self.box(c[0] - m, c[1] - m, c[0] + m, c[1] + m)
        if s is None:
            return
        d = F.ellipse(self.X[s], self.Y[s], c, a, b, turn)
        t = np.clip(-d / (min(a, b) * 0.7), 0, 1) * k
        t = np.where(self.al[s] > 0.5, t, 0)
        if into is not None:
            full = np.full(self.X.shape, 9.0, np.float32)
            full[into[0]] = into[1]
            t = t * aa(full[s])
        self.rgb[s] = self.rgb[s] * (1 - t[..., None]) + rgb8(col) * t[..., None]

    def done(self):
        return self.rgb, self.al


# ----------------------------------------------------------------------------------------------------- the house --
class House:
    """The scene, and what the painting needs: s.rgb in own colours, em where a thing shines by itself."""

    def __init__(self, s):
        self.s = s
        self.em = np.zeros((s.H, s.W), np.float32)

    def put(self, win, rgb, a=1.0, em=None):
        self.s.paint(win, rgb, a)
        a = np.clip(np.broadcast_to(np.asarray(a, np.float32), self.em[win].shape), 0, 1)
        self.em[win] = self.em[win] * (1 - a) + a * (0.0 if em is None else em)

    def fig(self, x0, y0, x1, y1, fn, em=0.0, shadow=None, hide=False, **o):
        w = self.s.win(x0, y0, x1, y1)
        X, Y = self.s.grid(w)
        f = Fig(X, Y, **o)
        fn(f)
        rgb, al = f.done()
        if shadow:
            self.cast(w, al, *shadow)
        self.put(w, rgb, al, em)
        m = np.zeros(self.s.hide.shape, bool)
        m[F.Scene.small(w)] = F.Scene.down(al) > 0.5
        if hide:
            self.s.hide |= m
        return m

    def cast(self, w, al, dx, dy, k=0.45, soft=3):
        """A shadow on the wall behind: the silhouette, moved and softened."""
        q = np.roll(al, (int(dy / F.ASPECT * SS), int(dx * SS)), (0, 1))
        for _ in range(soft):
            q = (q + np.roll(q, 2, 0) + np.roll(q, -2, 0) + np.roll(q, 2, 1) + np.roll(q, -2, 1)) / 5
        self.s.shade(w, q * k)

    def finish(self):
        X, Y = self.s.grid()
        L = light(X, Y)
        e = self.em[..., None]
        self.s.rgb[...] = np.clip(self.s.rgb * (L * (1 - e) + e), 0, 1)


def rings(X, Y, c, r, cols=("#4a200e", "#8a4a20", "#c8823a", "#eab468", "#fbd694"), seed=1):
    """The cut end of a log: rings about a heart a little off the middle, cracks, bark round it. -> rgb, alpha."""
    q = F.ellipse(X, Y, c, r, r * 0.98) + (F.noise(np.arctan2(Y - c[1], X - c[0]) * 3 + 20, Y * 0 + seed, 1.0, seed) - 0.5) * r * 0.12
    h = (c[0] + r * 0.12, c[1] - r * 0.1)
    a = np.arctan2(Y - h[1], X - h[0])
    d = np.hypot(X - h[0], Y - h[1]) + 0.5 * np.sin(a * 3 + seed) + 0.3 * np.sin(a * 5 + seed * 2)
    t = 0.72 - 0.10 * (d / r) + 0.13 * np.where(np.mod(d, 2.7) < 0.95, -1, 0.35) - 0.012 * ((X - c[0]) + (Y - c[1]))
    for k in range(3):                                                     # the checks that drying makes
        g = seed * 1.7 + k * 2.2
        da = np.abs(np.mod(a - g + math.pi, TAU) - math.pi) * d
        t = np.where((da < 0.5) & (d > r * (0.25 + 0.1 * k)) & (d < r * 0.86), 0.12, t)
    bark = smooth(-2.3, -1.6, q)
    rgb = ramp(list(cols), steps(t, 6, 0.3)) * (1 - bark[..., None]) + ramp(["#1e0a08", "#4a2414", "#7a4020"], 0.5 - 0.03 * ((X - c[0]) + (Y - c[1])) * 12 / r) * bark[..., None]
    return rgb, aa(q), q


def logwall(X, Y, pitch, y0, seed=0, cols=LOG, chink=("#5c4030", "#c8a884", "#f4e0bc"), below=0.0):
    """Round hewn logs lying one on another with chinking between. The light comes from the fire: low and right."""
    j = np.floor((Y - y0) / pitch)
    v = (Y - y0) / pitch - j
    wob = (F.noise(X, j * 9.0, (46, 1), seed) - 0.5) * 0.10
    u = np.clip((v - 0.5 + wob) / 0.395, -1.25, 1.25)                    # -1 the log's top edge, 1 its foot
    round_ = np.sqrt(np.clip(1 - u * u, 0, 1))
    t = 0.04 + 0.42 * round_ + 0.34 * np.exp(-((u + 0.36) / 0.34) ** 2) + 0.10 * np.exp(-((u - 0.80) / 0.12) ** 2) + (hash1(j, seed) - 0.5) * 0.10
    g = F.grain(X + 170 * hash1(j, seed + 3), (Y - y0) * 1.0 + 31 * j, seed + 2, 1.35, 0.55)
    t = t + 0.15 * (steps(g, 3, 0.2) - 0.55) * round_
    ck = np.abs(v - 0.62 - 0.10 * np.sin(X / 37.0 + j * 2.1)) * pitch      # one long check along some logs
    t = np.where((ck < 0.55) & (F.noise(X, j * 7, (60, 1), seed + 9) > 0.62), 0.08, t)
    rgb = ramp(list(cols), steps(t, 7, 0.2))
    m = smooth(0.95, 1.02, np.abs(u))
    c = ramp(list(chink), steps(0.80 - 0.75 * (u > 0) * smooth(1.27, 1.0, u) + 0.24 * (F.noise(X, Y, (9, 3), seed + 4) - 0.5), 5))
    return rgb * (1 - m[..., None]) + c * m[..., None]


def hash1(j, seed=0):
    return F.hash2(np.asarray(j, np.float32), 3.0, seed)


def stones(X, Y, cell, seed=0, lt=(0.5, 0.6), cols=STONE, warm=0.35, joint=0.20):
    """River stones laid in mortar: rounded, each of its own colour."""
    x = X + (F.noise(X, Y, 9, seed + 1) - 0.5) * 3.0
    y = Y + (F.noise(X, Y, 9, seed + 2) - 0.5) * 3.0
    d1, d2, k = F.cells(x, y, cell, seed, 0.7)
    c = cell[0] if isinstance(cell, tuple) else cell
    e = (d2 - d1) - joint
    d = -np.clip(e, -1, 9) * c * 0.55
    t = F.relief(np.where(d < 0, d, 0), c * 0.36, lt)
    t = 0.16 + 0.85 * t + (k - 0.5) * 0.30 + 0.10 * (F.noise(X, Y, (5, 3), seed + 6) - 0.5)
    a = ramp(list(cols), steps(t, 6, 0.3))
    b = ramp(["#2c1a1c", "#6a4438", "#a4745a", "#d8a884", "#f4d4b0"], steps(t, 6, 0.3))
    g = ramp(["#1c2030", "#3c4452", "#6a7078", "#9ca09c", "#d0d0c0"], steps(t, 6, 0.3))
    q = np.mod(k * 7.3, 1.0)[..., None]
    rgb = np.where(q < warm, b, np.where(q > 0.78, g, a))
    m = aa(e * c * 0.55, 0.9)[..., None]
    mort = ramp(["#120a0c", "#2c1e1c", "#4a3630"], 0.35 + 0.5 * F.noise(X, Y, 4, seed + 8))
    return rgb * (1 - m) + mort * m


# --------------------------------------------------------------------------------------------------------- night --
def pine(f, x, y, h, dark, tip, seed=0):
    """A small far pine with snow on its shelves."""
    n = 4 + int(h / 14)
    for k in range(n):
        q = (n - 1 - k) / n
        w = h * 0.30 * (1 - q * 0.92) * (0.9 + 0.2 * F.hash2(k, x, seed))
        yy = y - h * q
        p = [(x, yy - h * 0.34), (x + w * 0.5, yy - h * 0.08), (x + w, yy + 1.2), (x + w * 0.4, yy - 0.4), (x, yy + 1.0), (x - w * 0.4, yy - 0.4), (x - w, yy + 1.2), (x - w * 0.5, yy - h * 0.08)]
        f.blob(p, dark, sharp=True, ink=0, n=0)
        f.blob([(x - 0.4, yy - h * 0.34), (x + w * 0.10, yy - h * 0.12), (x - w * 0.42, yy - h * 0.02), (x - w * 0.86, yy + 0.8), (x - w * 0.5, yy - h * 0.10)], tip, sharp=True, ink=0, n=0)


def night(hs):
    s = hs.s
    w = s.win(0, 0, 320, 250)
    X, Y = s.grid(w)
    t = Y / 215 + (F.fbm(X, Y, (150, 30), 3, 2) - 0.5) * 0.20
    sky = ramp(["#070824", "#0e1440", "#182660", "#264486", "#4668a8", "#7c92c4", "#b4aecc"], steps(t, 9, 0.1))
    q = np.hypot(X - MOON[0], Y - MOON[1])
    dth = np.tile(F.BAYER4.repeat(SS, 0).repeat(SS, 1), (X.shape[0] // (4 * SS) + 1, X.shape[1] // (4 * SS) + 1))[:X.shape[0], :X.shape[1]] - 0.5
    ha = np.exp(-np.clip(q - 27, 0, 999) / 15.0) * smooth(84, 56, q)
    ha = np.clip(np.round(ha * 14 + dth * 1.0) / 14, 0, 1)
    sky = sky + (np.array([0.50, 0.54, 0.56], np.float32) * (0.72 * ha)[..., None]) * (1 - sky)
    hs.put(w, sky, 1, 1)
    # stars that stand still (the ones that twinkle are a run)
    rng = np.random.default_rng(5)
    for _ in range(95):
        x, y = rng.uniform(4, 316), rng.uniform(3, 150)
        if math.hypot(x - MOON[0], y - MOON[1]) < 42:
            continue
        b = rng.uniform(0.35, 1.0) * (1 - y / 190)
        ww = s.win(int(x), int(y / 1.2) * 1.2 + 0.1, int(x) + 1, int(y / 1.2) * 1.2 + 1.1)
        s.paint(ww, (0.95, 0.95, 1.0), b)
    # the moon
    ww = s.win(MOON[0] - 32, MOON[1] - 32, MOON[0] + 32, MOON[1] + 32)
    X, Y = s.grid(ww)
    d = np.hypot(X - MOON[0], Y - MOON[1]) - 27.5
    t = 0.86 - 0.006 * (X - MOON[0]) - 0.005 * (Y - MOON[1])
    for x, y, a, b in ((-9, -8, 9, 7), (4, -13, 7, 5), (9, 2, 8, 9), (-6, 8, 6, 5), (-16, 3, 4, 6), (3, 15, 7, 3.4)):
        t = t - 0.20 * smooth(1.5, -2.5, F.ellipse(X, Y, (MOON[0] + x, MOON[1] + y), a, b) + 2.2 * (F.noise(X, Y, 5, 8) - 0.5))
    hs.put(ww, ramp(["#8090b8", "#c0c4d0", "#ece4cc", "#fff6d8", "#fffdf0"], steps(t, 6, 0.4)), aa(d), 1)
    # thin cloud across it
    w = s.win(0, 56, 230, 110)
    X, Y = s.grid(w)
    for cx, cy, a, b in ((108, 74, 58, 3.0), (142, 80, 42, 2.4), (22, 92, 30, 2.2)):
        k = F.ellipse(X, Y, (cx, cy), a, b) + 3 * (F.noise(X, Y, (16, 4), cx) - 0.5)
        hs.put(w, ramp(["#5a70a8", "#a0b0d4", "#d4dcec"], steps(0.6 - (Y - cy) / 7 - (X - MOON[0]) / 260, 4)), 0.9 * aa(k), 1)
    # the hills, far to near, and what stands on them
    w = s.win(0, 120, 320, 240)
    X, Y = s.grid(w)
    for lv, (c, y0, a1, a2, sd) in enumerate(((["#2c4684", "#4a68a8", "#8098cc", "#b4c4e4"], 168, 13, 60, 1.0), (["#22386e", "#3c5a9a", "#7490c8", "#b0c4e8"], 186, 9, 41, 2.7))):
        top = y0 + a1 * np.sin(X / a2 + sd) + 4 * np.sin(X / 17.0 + sd * 3)
        d = top - Y
        slope = np.cos(X / a2 + sd)
        hs.put(w, ramp(c, steps(0.92 - (Y - top) / 34 + 0.18 * slope + 0.16 * (F.noise(X, Y - top, (26, 5), lv) - 0.5), 6, 0.3)), aa(d), 1)

        def trees(f, lv=lv, y0=y0, a1=a1, a2=a2, sd=sd):
            r = np.random.default_rng(40 + lv)
            for _ in range((34, 30)[lv]):
                x = r.uniform(-4, 232) if lv else r.uniform(-4, 322)
                if lv == 0 and 226 < x < 314:
                    continue
                y = y0 + a1 * math.sin(x / a2 + sd) + 4 * math.sin(x / 17.0 + sd * 3) + r.uniform(0, 6 + 8 * lv)
                pine(f, x, y, r.uniform(9, 15) * (1 + 0.55 * lv), ("#20386c", "#142650")[lv], ("#7c98cc", "#8cacdc")[lv], lv)
        hs.fig(0, 120, 320, 240, trees, em=1)
    # somebody lives down there
    for x, y in ((204, 173), (210, 175), (216, 172.5), (212, 169), (24, 178), (30, 180)):
        ww = s.win(x, y, x + 2, y + 2)
        hs.put(ww, rgb8("#ffc860"), 1, 1)


def roofcut(hs):
    """The snow, and the roof under it in section: shingles, boards, and the round ends of the purlins."""
    s = hs.s
    w = s.win(0, 190, 320, 272)
    X, Y = s.grid(w)
    r = roof(X)
    # boards and what is between the purlins
    d = Y - r
    base = ramp(["#120608", "#2c120c", "#4a2210"], F.grain(X, Y, 7, 1.0) * 0.8)
    hs.put(w, base, aa(-(d - 13)) * aa(d - 52))
    k = np.clip((d - 20) / 5, 0, 1)
    hs.put(w, ramp(HONEY, steps(0.75 - 0.35 * k + 0.35 * (F.grain(X, d * 1.3, 4) - 0.5) - 0.5 * (np.mod(X + 9, 47) < 1.0), 6)), aa(20 - d) * aa(d - 26))
    hs.put(w, rgb8("#200a08"), aa(np.abs(d - 26.6) - 0.6))
    # shingles: their butts in rows
    row = np.floor((d - 14) / 2.6)
    c = np.mod(X + row * 4.5, 9.0)
    hs.put(w, ramp(["#1c0c10", "#4a2824", "#7c4c3c", "#a87458"], steps(0.62 - 0.4 * (c < 0.9) - 0.25 * (np.mod(d - 14, 2.6) > 1.9) + 0.35 * (F.hash2(np.floor((X + row * 4.5) / 9.0), row, 2) - 0.5), 5)), aa(13 - d) * aa(d - 20.4))
    for i, x in enumerate(np.arange(24, 226, 40.4)):
        y = float(roof(x)) + 38
        ww = s.win(x - 13, y - 13, x + 13, y + 13)
        XX, YY = s.grid(ww)
        rgb, a, q = rings(XX, YY, (x, y), 10.4, seed=i + 2)
        s.shade(ww, 0.7 * np.clip(1 - (np.hypot(XX - x - 1, YY - y - 2) - 9) / 4, 0, 1))
        hs.put(ww, rgb, a)
    # the snow lies on it: a lit crest, blue in its thickness, and it hangs over a little
    low = 14.5 + 2.6 * np.sin(X / 11.0 + 1) + 1.6 * np.sin(X / 5.3) + 2.2 * F.noise(X, X * 0, 7, 3)
    body = np.maximum(-d, d - low)
    t = 0.98 - 0.06 * d + 0.16 * (F.noise(X, d, (24, 4), 5) - 0.5) - 0.10 * smooth(5, 0, low - d)
    hs.s.shade(w, 0.55 * np.clip(1 - (d - low) / 3.5, 0, 1) * (d > low))
    hs.put(w, ramp(SNOW, steps(t, 7, 0.35)), aa(body))


def flue(hs):
    """The stack, cut open from top to bottom."""
    s = hs.s
    w = s.win(SX0 - 3, CHIM - 12, SX1 + 3, 606)
    X, Y = s.grid(w)
    st = F.box(X, Y, SX0, CHIM, SX1, 620)
    lx = np.where(X < 270, -0.7, 0.75)
    rgb = stones(X, Y, (12.5, 10.5), 11, (-0.45, -0.7))
    hs.put(w, rgb2(rgb), aa(st - 0.0))
    # the outer edge falls away, the cut edge is bright
    e = np.minimum(X - SX0, SX1 - X)
    s.shade(w, 0.55 * np.clip(1 - e / 4.0, 0, 1) * (st < 0) * (Y > roof(X) + 4))
    # the shaft: the far side's bricks, black with soot, with rungs
    wob = 1.1 * np.sin(Y / 7.0) + 0.8 * np.sin(Y / 3.7 + 1)
    a0, a1 = FX0 + wob, FX1 + 1.0 * np.sin(Y / 6.1 + 2) + 0.7 * np.sin(Y / 3.1)
    ledge = 7.0 * np.exp(-((Y - 398) / 6.5) ** 4)                          # the smoke shelf, where one sticks
    a0, a1 = a0 + ledge, a1 - ledge
    d = np.maximum(a0 - X, X - a1)
    d = np.maximum(d, np.maximum(CHIM - 2 - Y, Y - 640))
    j = np.floor(Y / 6.2)
    c = np.mod(X + (np.mod(j, 2)) * 6, 12.0)
    v = np.mod(Y, 6.2)
    q = 0.42 + 0.30 * (F.hash2(np.floor((X + np.mod(j, 2) * 6) / 12.0), j, 4) - 0.5) - 0.30 * ((v < 1.0) | (c < 1.0)) + 0.10 * (v > 5.0)
    q = q - 0.45 * np.clip(1 + d / 9.0, 0, 1)                              # round into the corners
    hs.put(w, ramp(SOOT, steps(q, 6, 0.3)), aa(d))
    hs.put(w, rgb8("#1a0a0a"), aa(np.abs(d) - 0.9) * (Y > CHIM))
    rim = aa(np.abs(d - 2.0) - 0.8) * (Y > CHIM + 2) * (st < -1)
    s.paint(w, rgb8("#f0d0a0"), 0.35 * rim)
    for y in range(168, 600, 27):                                           # iron rungs up the far side

        def rung(f, y=y):
            f.stroke([(262, y - 1), (262, y + 3), (278, y + 3), (278, y - 1)], 2.6, "#120a0c", k=2)
            f.stroke([(262.4, y + 2.2), (277.6, y + 2.2)], 1.0, "#8a7064")
        if not 380 < y < 410:
            hs.fig(258, y - 5, 282, y + 8, rung)

    def caps(f):
        for a, b, sd in ((229, 247, 1), (293, 311, 3)):
            f.blob([(a, 131), (a - 0.5, 126), (a + 4, 122.6), (a + 10, 121.6), (b - 3, 123.4), (b + 0.5, 127), (b, 131), (b - 4, 133.4), (a + 9, 131.6), (a + 4, 134)], SNOW, r=5, n=5, lt=(-0.6, -0.8), ink=0.7, line="#28305c")
    hs.fig(222, 116, 318, 138, caps)


def hole(hs):
    """A stone is missing from the stack, up in the loft."""
    def draw(f):
        f.blob([(233, 377), (240, 375.4), (249, 376), (250, 382), (248, 388.6), (240, 389.4), (233, 387)], ["#0c0608", "#301a18"], ink=1.3, r=6, n=2)
        f.stroke([(234, 388.6), (241, 390.6), (248, 389.6)], 1.0, "#d8a070")
    hs.fig(226, 366, 254, 396, draw)


def rgb2(c):
    return np.asarray(c, np.float32)


# ------------------------------------------------------------------------------------------------------ the loft --
def loft(hs):
    s = hs.s
    w = s.win(0, 236, 320, 470)
    X, Y = s.grid(w)
    r = roof(X) + 48
    inside = np.maximum(r - Y, Y - LOFT)
    # the gable wall: wide sawn boards standing up
    j = np.floor((X + 3 * np.sin(Y / 90.0)) / 21.0)
    v = np.mod(X + 3 * np.sin(Y / 90.0), 21.0)
    g = F.grain(Y + 97 * hash1(j, 2), v + 40 * j, 3, 1.5, 0.6)
    t = 0.52 + (hash1(j, 5) - 0.5) * 0.18 + 0.20 * (steps(g, 3, 0.2) - 0.5) - 0.45 * (v < 1.0) + 0.12 * ((v > 1.0) & (v < 2.2))
    hs.put(w, ramp(HONEY, steps(t, 7, 0.3)), aa(inside))
    # under the roof's slopes: the underside of its boards, dark, running away from us
    for sg in (-1, 1):
        a, b = (122, 262), (122 + sg * 128, 388)
        n = ((X - a[0]) * (b[1] - a[1]) - (Y - a[1]) * (b[0] - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1]) * sg     # > 0 above the slope
        q = np.mod(n, 11.0)
        c = ramp(DARKW, steps(0.52 - n / 150 + 0.16 * (steps(F.grain(X * 0.7 + Y * 0.7, n, 8, 1.6), 3) - 0.5) - 0.5 * (q < 0.9), 6))
        hs.put(w, c, aa(-n) * aa(inside) * (sg * (X - 122) > 0))
        s.shade(w, 0.5 * np.clip(1 + n / 13, 0, 1) * (n < 0) * (sg * (X - 122) > 0) * (inside < 0))
    s.shade(w, 0.6 * np.clip(1 - (Y - r) / 14.0, 0, 1) * (inside < 0))
    s.shade(w, 0.55 * np.clip(1 - (SX0 - X) / 13.0, 0, 1) * (X < SX0) * (inside < 0))

    def beams(f):
        def timber(p, q, r_, seed, cols=LOG):
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L

            def tone(X, Y, d):
                u, v = (X - p[0]) * ux + (Y - p[1]) * uy, -(X - p[0]) * uy + (Y - p[1]) * ux
                lit = v if ux > 0 else -v                                    # its lower side: the lantern is under it
                return 0.42 + 0.24 * lit / r_ + 0.3 * (steps(F.grain(u + 50 * seed, v + 20, seed, 1.3), 4) - 0.55)
            f.shape(lambda X, Y: F.seg(X, Y, p, q) - r_, (min(p[0], q[0]) - r_, min(p[1], q[1]) - r_, max(p[0], q[0]) + r_, max(p[1], q[1]) + r_), cols, tone=tone, n=7, ink=1.2)
        timber((122, 262), (-8, 390), 7.5, 1)
        timber((122, 262), (252, 390), 7.5, 2)
        timber((78, 303), (166, 303), 6.0, 3)
        for c in ((86, 303), (158, 303)):                                    # pegs
            f.oval(c, 1.7, 1.7, "#e0a860", ink=0.8)
    hs.fig(0, 240, 236, 420, beams, shadow=(0, 6, 0.5))
    # the floor: a line of boards, their far edge, then their cut ends, and the joists' round ends under them
    w = s.win(0, 444, 320, 492)
    X, Y = s.grid(w)
    d = Y - LOFT
    q = np.mod((X - 160) / (1 + d / 26.0) + 400, 17.0)
    rows = ramp(HONEY, steps(0.62 - 0.4 * (q < 1.0) + 0.3 * (F.grain((X - 160) / (1 + d / 26.0) * 1.0, d * 6, 9) - 0.5), 6))
    hs.put(w, rows, aa(LOFT - 8 - Y) * aa(Y - LOFT))
    s.shade(w, 0.5 * np.clip(1 - (d + 8) / 3.0, 0, 1) * (d > -8))
    k = np.mod(X + 5, 23.0)
    hs.put(w, ramp(HONEY, steps(0.78 - 0.55 * (k < 1.1) + 0.4 * (F.hash2(np.floor(X / 1.4), np.floor((X + 5) / 23), 3) - 0.5) - 0.06 * d, 6)), aa(LOFT - Y) * aa(Y - LOFT - 5.4))
    hs.put(w, ramp(["#0c0406", "#241010"], 0.5 * F.noise(X, Y, 5, 1)), aa(LOFT + 5.4 - Y) * aa(Y - LOFT - 27))
    for i, x in enumerate(np.arange(31, 226, 38.6)):
        ww = s.win(x - 13, LOFT + 4, x + 13, LOFT + 30)
        XX, YY = s.grid(ww)
        rgb, a, q = rings(XX, YY, (x, LOFT + 16.0), 10.6, seed=i + 21)
        hs.put(ww, rgb, a)


def walls(hs, y0):
    """The side walls' logs, cut across: a pile of round ends down both edges of the picture."""
    s = hs.s
    for side, x in ((0, 4.0), (1, 316.5)):
        n = 0
        for y in np.arange(y0, 740, 22.0):
            ww = s.win(x - 15, y - 13, x + 15, y + 13)
            XX, YY = s.grid(ww)
            hs.put(ww, ramp(["#3a281e", "#8a7058", "#c0a07c"], 0.5 + 0.3 * F.noise(XX, YY, 4, 2)), aa(np.abs(XX - x) - 8.0))
        for y in np.arange(y0, 740, 22.0):
            n += 1
            ww = s.win(x - 17, y - 15, x + 17, y + 15)
            XX, YY = s.grid(ww)
            hs.s.shade(ww, 0.6 * np.clip(1 - (np.hypot(XX - x, YY - y) - 11) / 4, 0, 1))
            rgb, a, q = rings(XX, YY, (x, y), 11.4, seed=n * 1.3 + side * 5)
            hs.put(ww, rgb, a)


# ------------------------------------------------------------------------------------------------------ the room --
def room(hs):
    s = hs.s
    w = s.win(0, LOFT + 26, 320, ROOM + 2)
    X, Y = s.grid(w)
    hs.put(w, logwall(X, Y, 22.4, LOFT + 26.6, 3))
    s.shade(w, 0.62 * np.clip(1 - (Y - LOFT - 26) / 15.0, 0, 1))
    s.shade(w, 0.5 * np.clip(1 - (X - 13) / 16.0, 0, 1))
    s.shade(w, 0.35 * np.clip(1 - (ROOM - Y) / 12.0, 0, 1))
    # the floor: broad planks that run away from us
    w = s.win(0, ROOM - 2, 320, 720)
    X, Y = s.grid(w)
    z = (Y - ROOM + 34) / 60.0
    u = (X - 150) / z
    j = np.floor(u / 25.0)
    v = np.mod(u, 25.0)
    g = F.grain(180 / z + 60 * hash1(j, 3), v + 30 * j, 6, 1.7, 0.7)
    t = 0.50 + 0.22 * (hash1(j, 8) - 0.5) + 0.26 * (steps(g, 4, 0.3) - 0.5) - 0.42 * (v < 0.9) + 0.10 * ((v > 0.9) & (v < 2.0))
    e = np.abs(np.mod(180 / z + 70 * hash1(j, 4), 150.0) - 75) < 0.8            # butt joints
    t = np.where(e, 0.14, t)
    hs.put(w, ramp(HONEY, steps(t, 7, 0.3)), aa(ROOM - Y))
    s.shade(w, 0.6 * np.clip(1 - (Y - ROOM) / 7.0, 0, 1) * (Y > ROOM))

    def skirting(f):
        f.shape(lambda X, Y: F.box(X, Y, -5, ROOM - 5, 330, ROOM + 1), (-5, ROOM - 5, 325, ROOM + 1), LOG, tone=lambda X, Y, d: 0.62 - 0.08 * (Y - ROOM + 5) + 0.3 * (F.grain(X, Y, 12) - 0.5), n=6, ink=0.8)
    hs.fig(0, ROOM - 10, 320, ROOM + 6, skirting)


def rug(hs):
    """A braided rug: rounds of plait, each its own wool."""
    s = hs.s
    w = s.win(60, 672, 240, 720)
    X, Y = s.grid(w)
    c, ax, ay = (150.0, 703.0), 82.0, 17.5
    q = np.hypot((X - c[0]) / ax, (Y - c[1]) / ay)
    a = np.arctan2((Y - c[1]) / ay, (X - c[0]) / ax)
    n = 9
    j = np.floor(q * n)
    v = q * n - j
    pal = [RED, CREAM, GREEN, RED, GOLD, BLUE, CREAM, RED, GREEN]
    d = (q - 1) * ay
    s.shade(w, 0.5 * np.clip(1 - (np.hypot((X - c[0]) / ax, (Y - c[1] - 2.4) / ay) - 1) * ay / 2.5, 0, 1) * (d > 0))
    rgb = np.zeros(X.shape + (3,), np.float32)
    pl = np.mod(a * (j + 1.5) * 5.2 / TAU * 6 + v * 0.8 * np.where(np.mod(j, 2) == 0, 1, -1), 1.0)
    t = 0.60 - 0.34 * (np.abs(v - 0.5) > 0.38) - 0.22 * (pl < 0.22) + 0.08 * (pl > 0.6)
    for k in range(n):
        rgb = np.where((j == k)[..., None], ramp(pal[k], steps(t, 5, 0.3)), rgb)
    hs.put(w, rgb, aa(d))


def window(hs):
    """The cold blue beyond the glass, and the snow heaped on the sill. The night's flakes are the run's."""
    s = hs.s
    x0, y0, x1, y1 = 101.0, 503.0, 157.0, 562.0
    hs.winbox = (x0 + 5, y0 + 5, x1 - 5, y1 - 4)
    w = s.win(x0 - 14, y0 - 14, x1 + 14, y1 + 16)
    X, Y = s.grid(w)
    s.shade(w, 0.5 * np.clip(1 - (F.box(X, Y, x0 + 2, y0 + 4, x1 + 5, y1 + 6)) / 5, 0, 1))
    g = F.box(X, Y, x0 + 3, y0 + 3, x1 - 3, y1 - 3)
    sky = ramp(["#0c1848", "#1c3684", "#3866b8", "#74a4e0"], steps((Y - y0) / 62 + 0.12 * (F.noise(X, Y, (30, 9), 3) - 0.5), 9, 0.4))
    hill = 548 - 5 * np.sin(X / 13.0 + 0.6)
    sky = np.where((Y > hill)[..., None], ramp(["#6488cc", "#a4c4ee", "#e4f2ff"], steps(1.0 - (Y - hill) / 16, 4)), sky)
    hs.put(w, sky, aa(g), 1)

    def pines(f):
        for x, y, h in ((112, 549, 17), (119, 551, 24), (146, 549, 21), (139, 547, 13)):
            pine(f, x, y, h, "#102c60", "#a8ccf4", 1)
    hs.fig(x0 + 3, y0 + 3, x1 - 3, y1 - 3, pines, em=1)
    # frost creeps in from the panes' corners
    fr = ((np.abs(np.mod(X - x0 - 4, 24.5) - 12) / 12) ** 3 + (np.abs(np.mod(Y - y0 - 3, 27.5) - 14) / 14) ** 3) * 0.6 + 0.5 * (F.noise(X, Y, 3, 5) - 0.6)
    hs.put(w, rgb8("#c8e4fc"), 0.55 * steps(smooth(0.45, 0.95, fr), 3) * aa(g), 1)

    def frame(f):
        wood = dict(n=5, ink=0.9)

        def bar(a, b, c, d, seed, dark=0):
            def tone(X, Y, q):
                u, v = (X, Y) if (c - a) > (d - b) else (Y, X)
                k = (v - (b if (c - a) > (d - b) else a)) / min(c - a, d - b)
                return 0.62 - dark - 0.30 * np.abs(k - 0.55) + 0.3 * (F.grain(u, v, seed, 1.2) - 0.5)
            f.shape(lambda X, Y: F.box(X, Y, a, b, c, d, 0.6), (a, b, c, d), HONEY, tone=tone, **wood)
        bar(127.3, y0, 130.7, y1, 4)
        bar(x0, 530.2, x1, 533.4, 5)
        bar(x0 - 4, y0 - 1, x0 + 3, y1, 1)
        bar(x1 - 3, y0 - 1, x1 + 4, y1, 2)
        bar(x0 - 7, y0 - 7, x1 + 7, y0 + 1.5, 3)
        bar(x0 - 9, y1 - 2, x1 + 9, y1 + 5, 6)
        # snow in the corners of the panes and along the bars, outside
        for a, b, c in ((104.5, 126.8, 530.0), (131.0, 153.6, 530.0), (104.5, 126.8, 559.4), (131.0, 153.6, 559.4)):
            f.blob([(a, c), (a, c - 4.6), (a + 5, c - 2.6), ((a + b) / 2, c - 1.6), (b - 4, c - 2.4), (b, c - 3.8), (b, c)], ["#7ca4dc", "#c4def8", "#ffffff"], ink=0, r=2, n=3, sharp=True)
    hs.fig(x0 - 14, y0 - 14, x1 + 14, y1 + 12, frame)

    def curtains(f):
        rod = [(x0 - 13, y0 - 6), (x1 + 13, y0 - 6)]
        f.stroke(rod, 3.6, INK)
        f.stroke(rod, 1.8, "#d89030")
        for sg, x in ((1, x0 - 9), (-1, x1 + 9)):
            f.oval((x - sg * 4.6, y0 - 6), 2.6, 2.6, GOLD, r=2, n=3)
            p = [(x, y0 - 8), (x + sg * 22, y0 - 8), (x + sg * 19, y0 + 7), (x + sg * 9, y0 + 24), (x + sg * 3, y0 + 34), (x + sg * 7, y0 + 46), (x + sg * 6, y1 + 1), (x - sg * 4, y1 + 1), (x - sg * 3, y0 + 40), (x - sg * 2, y0 + 20)]

            def tone(X, Y, d, x=x, sg=sg):
                q = np.sin(((X - x) * sg / (4 + 18 * smooth(y0 + 30, y0 - 8, Y) + 5 * smooth(y0 + 36, y1, Y))) * 15)
                ch = ((np.mod(X * 1.0 + 1, 5) < 2.4).astype(np.float32) + (np.mod(Y, 5.5) < 2.7)) * 0.13
                return 0.50 + 0.22 * q - ch + 0.06
            f.blob(p, ["#5a0a18", "#a81c28", "#dc4838", "#ffb494"], tone=tone, n=5)
            f.stroke([(x - sg * 3, y0 + 33.4), (x + sg * 4.6, y0 + 35)], 3.0, "#ffd878")
    hs.fig(x0 - 18, y0 - 14, x1 + 18, y1 + 10, curtains, shadow=(1.5, 3, 0.4))


def fireplace(hs):
    s = hs.s
    x0, y0, x1, y1 = OPEN
    w = s.win(204, 584, 320, 720)
    X, Y = s.grid(w)
    # the surround, wider than the stack, of river stone
    b = F.poly(X, Y, [(215, 596), (324, 596), (324, 690), (212, 690)])
    s.shade(w, 0.5 * np.clip(1 - F.poly(X, Y, [(210, 600), (324, 600), (324, 696), (207, 694)]) / 6, 0, 1))
    hs.put(w, stones(X, Y, (15.5, 12.5), 27, (-0.35, 0.5)), aa(b))
    # the opening: an arch of dressed stones
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    ay = y0 + 16
    q = np.hypot((X - cx) / r, (Y - ay) / 16.0)
    ar = np.where(Y < ay, (q - 1) * 17, np.abs(X - cx) - r)
    ar = np.maximum(ar, Y - y1)
    a = np.arctan2(Y - ay - 22, X - cx)
    vo = np.maximum(ar - 9.5, -ar)
    k = np.mod(a / 0.235, 1.0)
    st = np.where(Y < ay + 2, np.minimum(k, 1 - k) * 0.235 * 40, np.abs(np.mod(Y - ay, 12.0) - 6) * -1 + 6)
    ident = np.where(Y < ay + 2, np.floor(a / 0.235), np.floor((Y - ay) / 12.0) + 40 * (X > cx))
    t = 0.60 + 0.20 * (hash1(ident, 3) - 0.5) - 0.5 * (st < 0.9) + 0.18 * smooth(5, 0, ar) - 0.2 * smooth(6, 9, ar) + 0.12 * (F.noise(X, Y, (5, 3), 4) - 0.5)
    vo = np.where(Y > y1 + 1, 9, vo)
    s.shade(w, 0.5 * np.clip(1 - vo / 3, 0, 1) * (b < 0))
    hs.put(w, ramp(["#2c1a1c", "#6a4438", "#a4745a", "#d8a884", "#fbdcb8"], steps(t, 6, 0.3)), aa(vo))
    # inside it: sooty brick, a fire back, and the ash
    j = np.floor(Y / 6.4)
    c = np.mod(X + np.mod(j, 2) * 6.5, 13.0)
    v = np.mod(Y, 6.4)
    dk = 0.62 - 0.30 * ((v < 1.0) | (c < 1.0)) + 0.24 * (F.hash2(np.floor((X + np.mod(j, 2) * 6.5) / 13.0), j, 2) - 0.5) - 0.5 * np.clip(1 + ar / 13.0, 0, 1)
    hs.put(w, ramp(SOOT, steps(dk, 6)), aa(ar))
    fl = np.clip((Y - 678) / 6, 0, 1)
    hs.put(w, ramp(["#1c100e", "#4a342c", "#7c6456"], steps(0.35 + 0.4 * fl + 0.5 * (F.noise(X, Y, (4, 2), 9) - 0.5), 4)), aa(ar) * aa(676 + 1.5 * np.sin(X / 5) - Y))
    hs.put(w, rgb8("#180808"), aa(np.abs(ar) - 0.7))
    # the hearth stone, thick, let into the floor
    h = F.poly(X, Y, [(208, 684), (324, 684), (324, HEARTH), (202, HEARTH)])
    f = F.poly(X, Y, [(202, HEARTH), (324, HEARTH), (324, HEARTH + 6), (202, HEARTH + 6)])
    s.shade(w, 0.6 * np.clip(1 - (f - 0) / 5, 0, 1))
    hs.put(w, ramp(STONE, steps(0.74 + 0.22 * (F.noise(X, Y, (12, 3), 2) - 0.5) - 0.4 * (np.mod(X + (Y - 684) * (266 - X) / 60, 38) < 0.9), 6)), aa(h))
    hs.put(w, ramp(STONE, steps(0.40 + 0.2 * (F.noise(X, Y, (12, 3), 2) - 0.5) - 0.3 * (np.mod(X, 38) < 0.9), 6)), aa(f))

    def irons(f):
        """The dogs and the logs on them."""
        for x in (246, 286):
            f.stroke([(x, 662), (x, 686), (x - 4, 690)], 3.4, "#0c0608", k=3)
            f.stroke([(x, 662), (x, 687)], 1.4, "#806058")
            f.oval((x, 660), 2.8, 2.8, GOLD, r=2, n=4, ink=0.8)
        f.limb([(243, 680), (290, 679)], 5.2, 5.0, ["#180806", "#3c1a10", "#74381c", "#c06a30"], g=(0, -0.06, 266, 678), n=4)
        f.limb([(247, 673), (287, 668)], 4.6, 4.4, ["#180806", "#3c1a10", "#74381c", "#c06a30"], g=(0, -0.06, 266, 671), n=4)
        for x, y in ((243, 680), (247, 673)):
            f.oval((x, y), 3.6, 4.8, ["#5a2810", "#a85c28", "#e8a858"], ink=0.8, r=3, n=3)
            f.stroke([(x - 1.6, y), (x, y - 2), (x + 1.4, y), (x, y + 2)], 0.7, "#6a3010", closed=True)
    hs.fig(236, 652, 298, 694, irons)


def mantel(hs):
    """The beam over the fire: it is in front of the flue. Everything on it and under it is too."""

    def beam(f):
        def tone(X, Y, d):
            g = steps(F.grain(X, (Y - 590) * 1.0, 31, 1.5, 0.8), 4)
            return 0.50 + 0.30 * (g - 0.5) + 0.20 * smooth(588, 584, Y) - 0.22 * smooth(594, 599, Y)
        f.shape(lambda X, Y: F.box(X, Y, 205, 584, 330, 599, 3.0) + 0.8 * np.sin(X / 13.0) * (np.abs(Y - 591) > 5), (205, 583, 322, 600), LOG, tone=tone, n=7, ink=1.2)
        f.oval((209.5, 591.5), 4.2, 6.6, ["#8a4a20", "#c8823a", "#fbd694"], r=5, n=3, ink=0.8)
        f.oval((210, 591), 2.2, 3.6, ["#a05c28", "#d89048"], r=2, n=2, ink=0, alpha=0.8)
        for x in (221, 311):                                               # corbels
            f.blob([(x - 6, 599), (x + 6, 599), (x + 4, 606), (x + 1, 611), (x - 4, 610), (x - 5, 604)], DARKW, bias=0.1)
    hs.fig(196, 578, 320, 616, beam, shadow=(-2, 7, 0.6))

    def boughs(f):
        rng = np.random.default_rng(3)
        for a, b in ((212, 238), (290, 318)):
            for _ in range(46):
                x = rng.uniform(a, b)
                y = 585 - rng.uniform(0, 3)
                ang = rng.uniform(-2.9, -0.2)
                L = rng.uniform(4, 8)
                c = [GREEN[1], GREEN[2], GREEN[3], GREEN[2]][int(rng.integers(4))]
                f.stroke([(x, y), (x + L * math.cos(ang), y + L * 0.7 * math.sin(ang) + 0.5)], 1.3, c)
            for _ in range(5):
                f.oval((rng.uniform(a + 3, b - 3), 583 - rng.uniform(0, 3)), 1.5, 1.5, "#f03828", ink=0.6)
    hs.fig(200, 572, 320, 592, boughs)

    def things(f):
        # two candles, a copper jug
        for x, h in ((226, 13), (302, 17), (311, 10)):
            f.blob([(x - 5, 583), (x + 5, 583), (x + 3, 579.5), (x - 3, 579.5)], GOLD, ink=0.9, r=3, n=4)
            f.shape(lambda X, Y: F.box(X, Y, x - 2.1, 580 - h, x + 2.1, 580.5, 0.8), (x - 2, 580 - h, x + 2, 581), CREAM, ink=0.9, r=2.4, n=4, g=(0, -0.025, x, 575))
            f.stroke([(x, 580 - h), (x + 0.3, 577.4 - h)], 0.8, "#301010")
        hs.candles = [(226.3, 566), (302.3, 562), (311.3, 569)]
    hs.fig(214, 552, 320, 586, things)

    def socks(f):
        for x, y, cols, cuff, sc, seed in ((229, 598, RED, WHITE, 1.0, 1), (303, 598, GREEN, WHITE, 1.02, 2)):
            def P(q):
                return [(x + a * sc, y + b * sc) for a, b in q]
            sg = 1 if x < 260 else -1
            leg = P([(-5.5, 3), (5.5, 3), (5.8, 14), (sg * 6 if sg > 0 else 6, 20), (6 + 5 * (sg > 0), 24), (6 + 4 * (sg > 0), 30), (0, 32), (-6 - 4 * (sg < 0), 30), (-6 - 5 * (sg < 0), 24), (-6, 18)])

            def tone(X, Y, d):
                t = F.relief(d, 4.0, f.lt)
                return t * 0.8 + 0.10 - 0.22 * (np.mod(Y - y + 1.2 * np.sin(X / 2.0), 7.0) < 1.2)
            f.blob(leg, cols, tone=tone, n=5)
            f.oval((x + sg * 6.5, y + 26.5 * sc), 4.2, 4.6, CREAM, r=3, n=4, ink=0, bias=-0.12, into=f.last)
            f.shape(lambda X, Y: F.box(X, Y, x - 7, y - 1, x + 7, y + 6.5, 2.4), (x - 7, y - 1, x + 7, y + 7), cuff, r=3, n=4)
            f.stroke([(x, y - 1), (x + 0.4, y - 4)], 1.2, "#f0d090")
    hs.sock = hs.fig(214, 592, 320, 640, socks, shadow=(-2, 3, 0.45))
    right = np.zeros(hs.sock.shape, bool)
    right[:, 270:] = True
    hs.s.hide |= hs.sock & right
    hs.sock &= ~right                                                        # (somebody will sit in front of the left one)


def swag(hs):
    """Fir and berries along the joists: the room's top edge. The lamps in it are the tree's run."""
    hs.bulbs = getattr(hs, "bulbs", [])
    pts = []
    xs = (13, 86, 159, 231)
    for a, b in zip(xs, xs[1:]):
        for k in range(24):
            q = k / 24
            pts.append((a + (b - a) * q, 484 + 13 * (1 - (2 * q - 1) ** 2)))

    def draw(f):
        rng = np.random.default_rng(9)
        for lay, cols in enumerate(((GREEN[0], GREEN[1]), (GREEN[1], GREEN[2]), (GREEN[2], GREEN[3]))):
            for k, (x, y) in enumerate(pts):
                for _ in range(3):
                    ang = rng.uniform(0, TAU)
                    L = rng.uniform(4, 7.5) * (1 - 0.18 * lay)
                    x1, y1 = x + rng.uniform(-1.5, 1.5), y + rng.uniform(-2, 1.4) - lay * 0.6
                    f.stroke([(x1, y1), (x1 + L * math.cos(ang), y1 + L * 0.75 * math.sin(ang) + 1.2)], 1.5 - 0.2 * lay, cols[int(rng.integers(2))])
        for x in xs[1:-1]:                                                   # bows
            for sg in (-1, 1):
                f.blob([(x, 486), (x + sg * 5, 481.5), (x + sg * 9, 483), (x + sg * 9, 489), (x + sg * 4, 489)], RED, r=3, n=4, ink=0.9)
                f.blob([(x, 487), (x + sg * 3, 488), (x + sg * 6, 499), (x + sg * 2, 498)], RED, r=2, n=4, ink=0.9)
            f.oval((x, 486.6), 2.4, 2.6, RED, r=2, n=3, bias=0.15, ink=0.8)
    hs.fig(8, 474, 236, 510, draw, shadow=(1, 5, 0.5))
    for k in range(5, len(pts), 8):
        x, y = pts[k]
        if min(abs(x - 86), abs(x - 159)) > 7:
            hs.bulbs.append((x, y + 2.0, len(hs.bulbs)))


# ------------------------------------------------------------------------------------------------------- the fir --
TREE = (50.0, 690.0, 512.0)              # its foot, and the star


def fir(hs, seed=4):
    """Boughs in whorls, the lowest first: each droops, lifts its tip, and hangs needles; dark in the middle, light at the tips."""
    s = hs.s
    cx, foot, top = TREE
    rng = np.random.default_rng(seed)
    w = s.win(0, 500, 112, 706)
    X, Y = s.grid(w)
    # the shade it stands in: on the wall, on the floor
    d = F.poly(X, Y, [(cx + 2, 520), (cx + 48, 684), (cx - 60, 684)])
    s.shade(w, 0.62 * np.clip(1 - d / 13, 0, 1) * smooth(696, 670, Y))
    s.shade(w, 0.6 * np.clip(-F.ellipse(X, Y, (cx - 2, 694), 58, 11) / 6, 0, 1))
    cols = [rgb8(c) for c in ("#061a18", "#0c3024", "#17502e", "#2a7436", "#50983e", "#8cbc50", "#c8dc7c")]
    M = 3
    h, ww = X.shape
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (ww * M, h * M), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    x0, y0 = w[1].start / SS, w[0].start / SS * F.ASPECT

    def P(p):
        return ((p[0] - x0) * SS * M, (p[1] - y0) * SS / F.ASPECT * M)

    def ln(a, b, wd, c):
        dr.line([P(a), P(b)], fill=tuple(int(v * 255) for v in c) + (255,), width=max(1, int(round(wd * SS * M))))
    dr.polygon([P(q) for q in ((cx, top + 8), (cx + 40, 672), (cx, 682), (cx - 42, 672))], fill=(6, 22, 22, 255))
    hs.tips = []
    n = 15
    for k in range(n):                                                      # whorls, from the foot up
        q = k / (n - 1.0)
        yc = 668 - (668 - top - 10) * q ** 0.93
        R = 46 * (1 - q) ** 0.86 + 3.5
        m = int(15 - 9 * q)
        order = sorted(range(m), key=lambda i: -abs((i + 0.5) / m - 0.5))        # the outer ones first, those toward us last
        for i in order:
            u = ((i + 0.5) / m - 0.5) * 2 + rng.uniform(-0.09, 0.09)           # -1 left .. 1 right
            near = math.sqrt(max(0.0, 1 - u * u))
            L = R * (0.35 + 0.65 * abs(u) ** 0.8) * rng.uniform(0.88, 1.12)
            dx, drop = u * R * rng.uniform(0.92, 1.1), (5 + 11 * near) * (0.35 + 0.8 * (1 - q)) + rng.uniform(-1.5, 2.5)
            a, b = np.array([cx + dx * 0.12, yc - 4]), np.array([cx + dx, yc + drop])
            mid = (a + b) / 2 + np.array([0, -3.0 - 2 * abs(u)])
            tip = b + np.array([np.sign(u) * 2.0 * abs(u), -1.5 * abs(u)])
            pts = F.curve([a, mid, b, tip], 7)
            N = len(pts)
            for lay in range(3):
                for t in range(3, N):
                    f = t / (N - 1)
                    (px, py), (qx, qy) = pts[t - 1], pts[t]
                    ang = math.atan2(qy - py, qx - px)
                    for sg in (-1, 1):
                        for _ in range(2):
                            z = ang + sg * rng.uniform(0.45, 1.0) - (0.25 * lay)
                            nl = (4.2 + 2.4 * (1 - q)) * (1 - 0.45 * f) * rng.uniform(0.7, 1.1) * (1 - 0.14 * lay)
                            tone = 0.2 + 2.2 * f + 1.2 * lay * f + 0.5 * near - 0.4 + (0.8 * u if u > 0 else 0.25 * u) + rng.uniform(-0.5, 0.5)
                            c = cols[int(np.clip(round(tone), 0, 6 if lay == 2 and f > 0.75 else 5))]
                            e = (qx + nl * math.cos(z), qy + nl * math.sin(z) * 0.9 + nl * 0.42)
                            ln((qx, qy - lay * 0.7), (e[0], e[1] - lay * 0.7), 1.15 - 0.1 * lay, c)
            hs.tips.append((float(tip[0]), float(tip[1]) + 2.5, k, u))
    a = np.asarray(im, np.float32).reshape(h, M, ww, M, 4) / 255
    al = a[..., 3].mean((1, 3))
    rgb = (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(a[..., 3:].sum((1, 3)), 1e-6)
    hs.put(w, rgb, al)

    trim(hs)


def bauble(f, c, r, cols, lt=(0.75, 0.25)):
    f.oval((c[0], c[1] - r - 0.8), 1.3, 1.2, GOLD, r=1.2, n=2, ink=0.7)
    f.oval(c, r, r, cols, r=r * 1.0, n=5, lt=lt, ink=0.9)
    f.oval((c[0] - r * 0.38, c[1] - r * 0.42), r * 0.26, r * 0.22, "#fff8f0", ink=0)
    f.stroke([(c[0] + r * 0.72, c[1] - r * 0.1), (c[0] + r * 0.55, c[1] + r * 0.5), (c[0] + r * 0.05, c[1] + r * 0.75)], 0.8, cols[-1])


def trim(hs):
    """A gold chain in swags, balls, a gingerbread man, canes, a star on top; and where the lamps will be."""
    cx, foot, top = TREE

    def chain(f):
        for y, r in ((553, 17), (585, 27), (617, 35), (648, 42)):
            p = [(cx + r * math.sin(a) * 1.0, y + 7.5 * math.cos(a) + (a * 0.6) * 3) for a in np.linspace(-1.35, 1.35, 26)]
            f.stroke([(x, y + 1.6) for x, y in p], 2.6, "#0a1c18", k=2, alpha=0.7)
            f.stroke(p, 2.2, "#8a4c10", k=2)
            for i, (x, y1) in enumerate(p):
                f.oval((x, y1), 1.25, 1.15, "#ffdc70" if i % 3 else "#fff6c8", ink=0)
    hs.fig(0, 520, 112, 672, chain)

    def balls(f):
        for x, y, r, c in ((39, 567, 4.2, RED), (62, 574, 4.6, BLUE), (24, 607, 4.8, GOLD), (52, 604, 5.2, RED), (77, 611, 4.8, GREEN), (14, 640, 5.0, BLUE), (38, 638, 5.4, GOLD), (87, 645, 5.4, RED),
                           (24, 668, 5.6, RED), (56, 671, 5.6, BLUE), (81, 672, 5.4, GOLD), (52, 541, 3.6, GOLD)):
            f.stroke([(x, y - r - 4), (x, y - r)], 0.8, "#d8b060")
            bauble(f, (x, y), r, c)
        # a gingerbread man
        x, y = 67, 640
        g = [(x - 3, y - 9), (x, y - 11), (x + 3, y - 9), (x + 3, y - 5), (x + 8, y - 5), (x + 8, y - 1), (x + 3.4, y - 0.5), (x + 6, y + 7), (x + 2, y + 8), (x, y + 3), (x - 2, y + 8), (x - 6, y + 7), (x - 3.4, y - 0.5), (x - 8, y - 1), (x - 8, y - 5), (x - 3, y - 5)]
        f.blob(g, ["#5a2810", "#9c5420", "#cc8038", "#eca858"], r=3, n=4)
        for q in ((-1.5, -8), (1.5, -8), (0, -2.4), (0, 0.6)):
            f.oval((x + q[0], y + q[1]), 0.7, 0.7, "#fff4e0", ink=0)
        f.stroke([(x - 6.6, y - 4.6), (x - 6.6, y - 1.6)], 0.8, "#fff4e0")
        f.stroke([(x + 6.6, y - 4.6), (x + 6.6, y - 1.6)], 0.8, "#fff4e0")
        for x, y, sg in ((32, 588, 1), (69, 596, -1), (10, 661, 1)):          # canes
            p = [(x, y + 12), (x, y + 1), (x + sg * 1.4, y - 2.4), (x + sg * 4.2, y - 2.4), (x + sg * 5.4, y + 0.6)]
            f.stroke(p, 4.2, INK)
            f.stroke(p, 2.6, "#fff4ec")
            for k in range(4):
                f.stroke([(x - 1.2, y + 2.4 + 2.9 * k), (x + 1.2, y + 1.2 + 2.9 * k)], 1.2, "#d81c28")
    hs.fig(0, 520, 112, 690, balls)

    def star(f):
        def pts(r0, r1):
            return [(cx + (r0 if k % 2 == 0 else r1) * math.sin(k * math.pi / 5), top - 1 - (r0 if k % 2 == 0 else r1) * math.cos(k * math.pi / 5)) for k in range(10)]
        p = pts(11.5, 4.9)
        f.blob(p, "#ffc83c", sharp=True, ink=1.2, line="#6a2c08")
        for k in range(10):                                                    # facets
            f.blob([(cx, top - 1), p[k], p[(k + 1) % 10]], ["#ffe88c", "#e89820"][k % 2], sharp=True, ink=0)
        f.oval((cx, top - 1), 1.6, 1.6, "#fffce8", ink=0)
    hs.fig(30, 494, 72, 530, star, em=0.75)
    hs.bulbs = getattr(hs, "bulbs", [])
    for x, y in ((49, 531), (42, 548), (58, 552), (31, 575), (48, 580), (70, 580), (21, 596), (40, 600), (62, 606), (81, 600), (12, 625), (28, 628), (50, 624), (72, 629), (89, 628), (19, 650), (46, 653), (66, 655), (93, 657), (8, 676), (38, 677), (70, 679), (92, 678)):
        hs.bulbs.append((x, y, len(hs.bulbs)))


# ------------------------------------------------------------------------------------------------- small things --
def gift(f, x0, y0, x1, y1, cols, rib, dep=5.0, bow=True, vert=0.5, spots=None):
    """A parcel: front, a lid's worth of top, ribbon both ways, a bow."""
    m = x0 + (x1 - x0) * vert
    f.blob([(x0 + dep, y0 - dep * 0.8), (x1 + dep * 0.3, y0 - dep * 0.8), (x1, y0), (x0, y0)], cols, sharp=True, n=0, tone=lambda X, Y, d: 0.86 + 0 * X)
    o = f.shape(lambda X, Y: F.box(X, Y, x0, y0, x1, y1, 0.8), (x0, y0, x1, y1), cols, tone=lambda X, Y, d: 0.42 + 0.30 * (X - x0) / (x1 - x0) - 0.12 * (Y - y0) / (y1 - y0) - 0.2 * np.clip(1 + d / 1.6, 0, 1) * (X < x0 + 3), n=5)
    if spots:
        for a in np.arange(x0 + 4, x1 - 1, 7.0):
            for b in np.arange(y0 + 4, y1 - 1, 6.4):
                q = a + (3.5 if int((b - y0) / 6.4) % 2 else 0)
                if abs(q - m) > 3:
                    f.oval((q, b), 1.0, 1.0, spots, ink=0, into=o)
    f.shape(lambda X, Y: F.box(X, Y, m - 2, y0, m + 2, y1), (m - 2, y0, m + 2, y1), rib, tone=lambda X, Y, d: 0.55 + 0.12 * (X - m), n=5, ink=0, into=o)
    f.shape(lambda X, Y: F.box(X, Y, x0, (y0 + y1) / 2 - 2, x1, (y0 + y1) / 2 + 2), (x0, y0, x1, y1), rib, tone=lambda X, Y, d: 0.62 + 0 * X, n=5, ink=0, into=o)
    f.blob([(m - 2, y0), (m + 2, y0), (m + 2 + dep * 0.7, y0 - dep * 0.8), (m - 2 + dep * 0.7, y0 - dep * 0.8)], rib, sharp=True, ink=0, n=0, tone=lambda X, Y, d: 0.9 + 0 * X)
    if bow:
        bx, by = m + dep * 0.35, y0 - dep * 0.6
        ribbon(f, bx, by, 1.0, rib)


def ribbon(f, x, y, k, cols):
    for sg in (-1, 1):
        f.blob([(x, y), (x + sg * 3 * k, y - 5 * k), (x + sg * 7 * k, y - 5.4 * k), (x + sg * 8 * k, y - 1.6 * k), (x + sg * 4 * k, y + 0.8 * k)], cols, r=2.4 * k, n=4, ink=0.8)
        f.blob([(x, y), (x + sg * 3 * k, y + 1.4 * k), (x + sg * 6.4 * k, y + 5.4 * k), (x + sg * 3 * k, y + 5 * k)], cols, r=2 * k, n=4, ink=0.8, bias=-0.1)
        f.stroke([(x + sg * 2.6 * k, y - 2.0 * k), (x + sg * 5.4 * k, y - 3.2 * k)], 0.9, cols[0])
    f.oval((x, y - 0.8 * k), 1.9 * k, 2.0 * k, cols, r=1.6 * k, n=3, ink=0.8, bias=0.15)


def presents(hs):
    def draw(f):
        gift(f, 7, 666, 27, 688, BLUE, GOLD, spots="#d8ecff")
        gift(f, 72, 668, 95, 690, RED, CREAM, vert=0.4)
        gift(f, 30, 672, 52, 689, GREEN, RED)
        gift(f, 55, 676, 70, 690, GOLD, BLUE, vert=0.5, bow=False)
    hs.fig(0, 650, 106, 696, draw, shadow=(-2, 2, 0.5))


def stool(hs):
    def draw(f):
        for x in (199, 225):
            f.limb([(212 + (x - 212) * 0.8, 676), (x, 703)], 2.6, 2.0, LOG, r=2, n=4, lt=FIRELT)
        f.limb([(212, 677), (212, 701)], 2.2, 1.8, DARKW, r=2, n=4)
        f.oval((212, 675), 18, 5.4, HONEY, r=4, n=5, lt=(0.7, -0.7), g=(0.012, -0.05, 212, 675))
        f.oval((212, 673.6), 13, 3.0, HONEY, r=4, n=3, ink=0, bias=0.10)
    hs.fig(190, 666, 234, 710, draw, shadow=(-3, 2, 0.45))


def cookies(f, x, y, left=2):
    f.oval((x, y), 11.5, 3.8, BLUE, r=3, n=4, bias=0.12)
    f.oval((x, y - 0.8), 8.4, 2.3, CREAM, r=2, n=3, ink=0)
    g = ["#5a2810", "#a85c24", "#d88c40", "#f0b468"]
    if left:
        f.blob([(x - 5, y - 1), (x - 4, y - 6), (x - 8, y - 7), (x - 7.4, y - 9.6), (x - 3.4, y - 9.4), (x - 3.6, y - 13), (x + 1, y - 13.4), (x + 1.4, y - 9.6), (x + 5, y - 10), (x + 5.4, y - 7.2), (x + 1.8, y - 6), (x + 3.4, y - 1)], g, r=3, n=4, ink=0.9)
        for q in ((-2.2, -11.6), (0, -11.8), (-1, -7.2), (-0.8, -4.6)):
            f.oval((x + q[0], y + q[1]), 0.7, 0.7, "#fff4e0", ink=0)
    else:
        for q in ((-4, -1.2), (0.6, -0.2), (3.8, -1.4), (-1, -1.8)):
            f.oval((x + q[0], y + q[1]), 1.0, 0.8, g[2], ink=0)


def clock(hs):
    """A cuckoo clock between the window and the stack. Its pendulum is a clip."""
    x, y = 196.0, 531.0

    def draw(f):
        f.blob([(x - 13, y - 12), (x + 13, y - 12), (x + 12, y + 14), (x - 12, y + 14)], HONEY, sharp=True, tone=lambda X, Y, d: 0.45 + 0.3 * (F.grain(Y, X, 5, 1.0) - 0.5) + 0.012 * (X - x), n=5)
        for sg in (-1, 1):                                                   # leaves carved down its sides
            for k in range(4):
                f.oval((x + sg * 13.5, y - 9 + 7 * k), 3.8, 2.7, ["#1c3418", "#3c6428", "#74983c"], turn=sg * (50 - 20 * k), r=2, n=3, ink=0.8)
        f.blob([(x, y - 27), (x + 20, y - 9), (x + 16, y - 6), (x, y - 20), (x - 16, y - 6), (x - 20, y - 9)], RED, sharp=True, n=4, r=3)
        for k in range(-4, 5):
            f.oval((x + k * 4.6, y - 27 + abs(k) * 4.2), 1.5, 1.2, "#fff0dc", ink=0)
        f.shape(lambda X, Y: F.box(X, Y, x - 4, y - 15, x + 4, y - 7, 2.5), (x - 4, y - 15, x + 4, y - 7), "#3a160c", ink=0.8)
        f.oval((x, y - 9.6), 2.0, 1.8, "#ffd040", ink=0)
        f.oval((x + 2.2, y - 9.4), 1.3, 0.7, "#e85020", ink=0)
        f.oval((x, y + 3), 9.2, 9.2, ["#a87850", "#f4dcac", "#fff4d8"], r=3, n=3)
        for k in range(12):
            a = k * TAU / 12
            f.oval((x + 7 * math.sin(a), y + 3 - 7 * math.cos(a)), 0.62, 0.62, "#4a1c10", ink=0)
        f.stroke([(x, y + 3), (x - 1.0, y - 3.4)], 1.3, "#2a1010")            # a few minutes to twelve
        f.stroke([(x, y + 3), (x - 1.6, y - 0.4)], 1.7, "#2a1010")
        f.oval((x, y + 3), 1.2, 1.2, "#b01c20", ink=0)
        for sg, L in ((-1, 34), (1, 27)):                                       # chains and cones
            f.stroke([(x + sg * 7, y + 15), (x + sg * 7, y + 15 + L)], 1.0, "#c89848")
            f.blob([(x + sg * 7, y + 13 + L), (x + sg * 7 + 2.6, y + 17 + L), (x + sg * 7 + 1.4, y + 24 + L), (x + sg * 7, y + 26 + L), (x + sg * 7 - 1.4, y + 24 + L), (x + sg * 7 - 2.6, y + 17 + L)], DARKW, r=2.4, n=4, ink=0.8, bias=0.15)
    hs.fig(x - 24, y - 32, x + 24, y + 72, draw, shadow=(-3, 4, 0.5))


# ------------------------------------------------------------------------------------------------- loft's things --
def loftthings(hs):
    s = hs.s

    def pane(f):
        """A round window under the slope, with the night in it."""
        c = (40.0, 372.0)
        f.oval(c, 17.5, 17.5, LOG, tone=lambda X, Y, d: 0.62 - 0.02 * (X - c[0]) * 0 + 0.018 * (Y - c[1]) + 0.12 * np.sin(np.arctan2(Y - c[1], X - c[0]) * 6), n=5, ink=1.2)
    hs.fig(18, 350, 62, 394, pane, shadow=(-1, 3, 0.4))
    w = s.win(22, 354, 58, 390)
    X, Y = s.grid(w)
    q = np.hypot(X - 40, Y - 372)
    hill = 381 - 2.6 * np.sin(X / 6.0)
    c = np.where((Y > hill)[..., None], ramp(["#7c9cd4", "#dcecff"], steps(1 - (Y - hill) / 9, 3)), ramp(["#101c50", "#28489c", "#5080c8"], steps((Y - 358) / 26, 6)))
    hs.put(w, c, aa(q - 13.4), 1)

    def bars(f):
        f.stroke([(40, 358), (40, 386)], 2.0, "#8a4c20")
        f.stroke([(26, 372), (54, 372)], 2.0, "#8a4c20")
        f.shape(lambda X, Y: np.abs(np.hypot(X - 40, Y - 372) - 13.6) - 0.6, (26, 358, 54, 386), INK, ink=0)
        f.blob([(29, 380), (34, 381.5), (39, 381.5), (39, 385), (34, 383.6)], "#ffffff", ink=0, sharp=True)
        f.blob([(41, 381.6), (47, 381), (51, 380), (46, 384), (41, 385)], "#ffffff", ink=0, sharp=True)
    hs.fig(22, 354, 58, 390, bars)

    def rack(f):
        """Tools on the wall over the bench: a saw, a hammer, a brace, paper on rolls."""
        f.shape(lambda X, Y: F.box(X, Y, 142, 344, 212, 349, 1), (142, 344, 212, 349), LOG, tone=lambda X, Y, d: 0.5 + 0.3 * (F.grain(X, Y, 3) - 0.5), n=5)
        # a saw
        f.blob([(150, 351), (153, 351), (170, 377), (163, 380)], ["#4a4a54", "#8c8c94", "#d0ccc4"], sharp=True, tone=lambda X, Y, d: 0.45 + 0.03 * (X - 158), n=3)
        f.blob([(146, 343), (156, 343), (157, 352), (152, 355), (146, 352)], DARKW, r=2.5, n=4, bias=0.12)
        f.oval((151.4, 348), 2.0, 1.8, "#1a0a08", ink=0)
        # a hammer
        f.stroke([(182, 351), (182, 374)], 4.0, INK)
        f.stroke([(182, 351), (182, 374)], 2.2, "#c88038")
        f.blob([(175, 348), (188, 348), (190, 350), (188, 353.5), (175, 353.5)], ["#2c2c38", "#6c6c78", "#b8b4b0"], r=2, n=3, sharp=True)
        # wrapping paper on a stick, one hanging
        for x, cols in ((198, RED), (206.4, GREEN)):
            f.shape(lambda X, Y: F.box(X, Y, x - 3.4, 349, x + 3.4, 375, 1.5), (x - 4, 349, x + 4, 375), cols, r=3.2, n=4)
            for k in range(3):
                f.oval((x - 0.4, 354 + 7.4 * k), 1.0, 1.0, "#fff0d0", ink=0)
    hs.fig(138, 338, 216, 384, rack, shadow=(3, 4, 0.45))


# ------------------------------------------------------------------------------------------------------ Mrs. Claus --
WOOL = ["#6a7090", "#a8a8b8", "#dcd8d4", "#fcf6ea", "#ffffff"]                   # white hair
SHAWL = ["#0c2c2c", "#17504a", "#2c7c62", "#62ac7c", "#acd8a0"]
FIRELT = (0.9, 0.25)


class At:
    """Local places of a head: turned, sized and put where it belongs."""

    def __init__(self, c, tilt=0.0, k=1.0, flip=1):
        self.c, self.t, self.k, self.f = c, tilt, k, flip

    def __call__(self, *p):
        if len(p) == 1 and isinstance(p[0], list):
            return [self(*q) for q in p[0]]
        x, y = rot((p[0] * self.k * self.f, p[1] * self.k), (0, 6), self.t)
        return (self.c[0] + x, self.c[1] + y)

    def turn(self, a=0.0):
        return self.t + a * self.f


def mrs_head(f, c, tilt=0.0, k=1.0, eyes="open", look=(0.0, 0.0), mouth="smile", brow=0.0):
    """Three quarters, toward the right: the far lens is narrow, the nose breaks nothing. The fire is on that side."""
    P = At(c, tilt, k)
    hair = dict(cols=WOOL, lt=(0.35, -0.8))
    # the bun, wound like yarn, with holly at its foot
    f.oval(P(-7, -26), 10.5 * k, 9.5 * k, WOOL, turn=P.turn(-14), r=7 * k, lt=(0.35, -0.8), n=5)
    for q in ([(-16, -25), (-10, -32), (-1, -31), (2, -26)], [(-15, -21), (-9, -28), (-2, -26.5), (-1, -22)], [(-11, -20), (-7, -24), (-4, -22)]):
        f.stroke(P(q), 1.0 * k, "#8c88a4", ends=1)
    # the ear and the nape's hair behind the face
    f.blob(P([(-17, -8), (-19, 2), (-16, 10), (-9, 13), (-4, 0), (-8, -14)]), WOOL, r=5, lt=(0.35, -0.8), n=5)
    # the face
    face = f.blob(P([(-13, -6), (-9, -15), (2, -18), (11, -14), (15, -5), (15.6, 3), (14.6, 9), (11, 15), (4.5, 18.6), (-3, 17.4), (-9.6, 12), (-13, 4)]), SKIN, k=8, r=9 * k, lt=(0.8, -0.1), n=5, bias=0.12, g=(0.012, -0.006, P(2, 0)[0], P(2, 0)[1]))
    f.tint(P(-3.6, 9), 6.2 * k, 4.6 * k, "#f0604c", 0.62, into=face)
    f.tint(P(13.4, 8.4), 3.6 * k, 4.2 * k, "#f0604c", 0.62, into=face)
    # the soft second chin
    f.stroke(P([(-3, 16.4), (3.6, 15.2), (9, 14.0)]), 0.8 * k, "#c8705a", into=face, ends=1)
    # the hair swept up from the brow
    f.blob(P([(-14.5, 7), (-19, -4), (-17.5, -15), (-9, -22.5), (3, -24), (12, -20.5), (16.4, -12), (16, -5), (12.4, -9.6), (6, -13), (-1, -12), (-6.6, -8), (-10, -1), (-11, 6)]), WOOL, k=8, r=6 * k, lt=(0.35, -0.8), n=5)
    for q in ([(-10.5, 2), (-14, -6), (-10, -15), (-4, -21)], [(-7, -8), (-6, -14), (1, -21)], [(1, -12.6), (4, -17), (7, -22)], [(8, -12.4), (11.6, -15), (12, -19)]):
        f.stroke(P(q), 1.0 * k, "#9894ac", ends=1)
    for q in ([(-12.6, -3), (-13, -9), (-8, -17)], [(-3, -13.6), (0, -18), (4, -22)]):
        f.stroke(P(q), 0.8 * k, "#ffffff", ends=1)
    f.oval(P(-12.4, 5.4), 3.0 * k, 4.2 * k, SKIN, r=3, n=4, ink=0.8, lt=(0.8, -0.2))
    f.stroke(P([(-13.2, 4), (-11.6, 5.4), (-12.8, 7.4)]), 0.8, "#b05c48")
    f.oval(P(-12.6, 10.8), 1.3 * k, 1.4 * k, GOLD, r=1, n=3, ink=0.7)
    # holly in her hair
    for a, b, tr in ((-12, -17, -40), (-3.6, -20.4, 24)):
        f.oval(P(a, b), 4.6 * k, 2.2 * k, GREEN, turn=P.turn(tr), r=2, n=4, ink=0.8, bias=0.1)
    for a, b in ((-8.6, -18.6), (-6.4, -20.6), (-6.4, -17.4)):
        f.oval(P(a, b), 1.6 * k, 1.6 * k, RED, r=1.4, n=3, ink=0.7, bias=0.2)
    # brows, eyes
    f.stroke(P([(-3.6, -6.4 - brow), (0.4, -8.8 - brow), (4.4, -7.6 - brow * 0.8)]), 1.7 * k, "#d4c8c8", ends=1)
    f.stroke(P([(9.4, -7.6 - brow * 0.8), (12.2, -8.6 - brow), (14.6, -6.2 - brow)]), 1.6 * k, "#d4c8c8", ends=1)
    near, far = (0.6, 0.6), (11.6, 0.4)
    for (x, y), rx, sg in ((near, 6.0, 0), (far, 4.4, 1)):
        q = P(x, y)
        f.oval(q, rx * k, 6.0 * k, "#fff4e4", ink=0, into=face, alpha=0.28)            # the glass
        ex, ey = x + 0.5 + look[0] * (1 if not sg else 0.8), y + look[1]
        if eyes == "open":
            f.oval(P(x + 0.4, y), 3.2 * k * (1 if not sg else 0.85), 3.7 * k, "#fffaf2", ink=0.8, line="#6a2c28", into=face)
            f.oval(P(ex, ey), 2.1 * k * (1 if not sg else 0.86), 2.7 * k, "#24469c", ink=0)
            f.oval(P(ex, ey + 0.2), 1.3 * k, 1.8 * k, "#100c24", ink=0)
            f.oval(P(ex - 0.8, ey - 1.1), 0.95 * k, 0.95 * k, "#ffffff", ink=0)
            f.stroke(P([(x - 3.2, y - 1.4), (x - 1.2, y - 3.9), (x + 1.8, y - 3.9), (x + 3.8, y - 1.6)]), 1.3 * k, "#4a1c1c", into=face)
        elif eyes == "half":
            f.oval(P(x + 0.4, y + 0.6), 3.2 * k * (1 if not sg else 0.85), 2.4 * k, "#fffaf2", ink=0.8, line="#6a2c28", into=face)
            f.oval(P(ex, y + 1.2), 2.0 * k * (1 if not sg else 0.86), 1.9 * k, "#24305c", ink=0)
            f.stroke(P([(x - 3.4, y - 0.4), (x, y - 1.3), (x + 3.8, y - 0.4)]), 1.5 * k, "#4a1c1c", into=face)
        elif eyes == "shut":
            f.stroke(P([(x - 3.2, y + 0.4), (x + 0.2, y + 2.2), (x + 3.6, y + 0.4)]), 1.5 * k, "#4a1c1c", into=face)
        else:                                                                            # "smile": two happy arcs
            f.stroke(P([(x - 3.2, y + 1.6), (x + 0.2, y - 1.7), (x + 3.6, y + 1.6)]), 1.6 * k, "#4a1c1c", into=face)
        # the rim: gold, lit at the top
        ring = curve([P(x + rx * math.cos(a), y + 0.2 + 6.1 * math.sin(a)) for a in np.linspace(0, TAU, 10)[:-1]], 4, closed=True)
        f.stroke(ring, 1.5 * k, "#6c3010", k=1, closed=True)
        f.stroke(P([(x - rx * 0.9, y - 3.2), (x - rx * 0.3, y - 5.7), (x + rx * 0.4, y - 5.6)]), 1.4 * k, "#ffd050")
        f.stroke(P([(x + rx * 0.5, y + 5.2), (x + rx * 0.1, y + 6.2)]), 1.2 * k, "#ffd050")
    f.stroke(P([(6.4, 0), (7.6, -0.7)]), 1.5 * k, "#6c3010")
    f.stroke(P([(-5.4, 0), (-11.4, 1.6)]), 1.3 * k, "#6c3010")
    # the nose, small and round
    f.oval(P(8.0, 5.0), 3.0 * k, 2.6 * k, SKIN, r=2.6, n=5, lt=(0.7, -0.6), ink=0, bias=0.12)
    f.stroke(P([(5.2, 5.2), (6.0, 7.4), (8.4, 7.9), (10.6, 6.8)]), 0.95 * k, "#b85c48", ends=1)
    # the mouth
    if mouth == "smile":
        f.stroke(P([(1.6, 9.8), (4.6, 12.2), (8.6, 12.4), (11.8, 9.8)]), 1.5 * k, "#a02430", ends=1)
        f.stroke(P([(1.0, 9.0), (1.4, 10.4)]), 0.9 * k, "#b85c48")
        f.stroke(P([(5.2, 14.0), (8.4, 13.9)]), 0.8 * k, "#d87c64")
    elif mouth == "grin":
        o = f.blob(P([(1.4, 9.4), (6.4, 10.6), (11.8, 9.4), (10.0, 13.6), (6.4, 14.8), (3.2, 13.4)]), "#7a1420", ink=0.8, line="#6a1820")
        f.blob(P([(2.2, 9.8), (6.4, 11.0), (11.0, 9.8), (10, 11.6), (6.4, 12.5), (3, 11.6)]), "#fffaf0", ink=0, into=o)
    elif mouth == "o":
        f.oval(P(7.0, 11.8), 2.0 * k, 2.4 * k, "#7a1420", ink=0.8, line="#6a1820")
    elif mouth == "blow":
        f.oval(P(8.0, 11.4), 1.6 * k, 1.4 * k, "#b02c38", ink=0.8, line="#7a2424")
    return P


def mug(f, c, k=1.0, cream=True, turn=0.0, steam=None):
    """A blue mug with a white heart, and what is in it."""
    P = At(c, turn, k)
    f.stroke(P([(-5.6, -2.4), (-9.6, -2.6), (-10, 2.6), (-5.6, 3.2)]), 3.6 * k, INK)
    f.stroke(P([(-5.6, -2.4), (-9.6, -2.6), (-10, 2.6), (-5.6, 3.2)]), 1.8 * k, "#5a94d8")
    b = f.blob(P([(-6.4, -6), (6.4, -6), (5.8, 5.4), (3.6, 7), (-3.6, 7), (-5.8, 5.4)]), BLUE, sharp=True, r=5 * k, n=5, lt=(0.9, 0), bias=0.12)
    f.blob(P([(0.4, 4.0), (-3.2, 0.2), (-2.6, -2.4), (-0.6, -2.4), (0.4, -1.0), (1.4, -2.4), (3.4, -2.4), (4.0, 0.2)]), "#fff4e4", ink=0, into=b)
    f.oval(P(0, -6), 6.4 * k, 2.2 * k, "#7c3c1c", ink=0.9)
    if cream:
        for x, y, r in ((-2.8, -6.8, 2.5), (2.2, -6.6, 2.7), (-0.2, -8.2, 2.3)):
            f.oval(P(x, y), r * k, r * 0.86 * k, ["#c8a08c", "#fff0dc", "#ffffff"], ink=0.7, r=2, n=3, lt=(0.6, -0.7))


CONTACT = (133.0, 706.0)


def rocking(X, Y, lean):
    """The grid seen from the chair when its top has gone `lean` pixels toward the fire. Whole lines go by whole pixels: at a rocker's few
    degrees that is what a turn looks like, nothing shimmers, and only edges are drawn again."""
    y = np.clip(CONTACT[1] - 2 - Y, 0, None) / 104.0
    return X - np.round(lean * y), Y


def chairpart(f, near):
    WD = LOG
    if not near:
        d = (9, -4.5)
        run = [(82, 693), (97, 700.5), (116, 705), (134, 706), (152, 704.4), (168, 700), (182, 692)]
        f.limb([(x + d[0], y + d[1]) for x, y in run], 2.2, 2.2, DARKW, r=2, n=4)
        f.limb([(157, 697), (156, 664), (155, 640)], 2.4, 2.0, DARKW, r=2, n=4)
        f.limb([(112, 696), (108, 660)], 2.4, 2.4, DARKW, r=2, n=4)
        # the back: posts, spindles, a carved crest with a heart cut through
        f.limb([(113, 664), (110, 620), (106, 584)], 2.4, 2.2, WD, r=2, n=5)
        th = f.blob([(88, 588), (98, 583), (108, 585), (112, 620), (114, 664), (101, 672), (95, 640)], ["#5a1018", "#8c1c20", "#b8342c", "#d8583c"], r=6, n=3, k=5)
        for y in (608, 634):
            f.stroke([(84, y + 2), (118, y - 4)], 5.0, "#f0c890", into=th)
        f.limb([(103, 700), (100, 664), (92, 620), (84, 582)], 2.9, 2.5, WD, r=2.4, n=5)
        f.blob([(79, 578), (84, 569), (96, 563), (107, 566), (111, 574), (110, 586), (97, 585), (83, 592)], WD, r=4, n=6, k=8, bias=0.05)
        f.blob([(96, 581), (91, 576), (92.5, 572.6), (95.4, 573.4), (96.4, 575.4), (97.6, 573), (100.4, 572.2), (101.4, 575.4)], "#1c0a08", ink=0.5, line="#e8a458")
        f.oval((84, 566.4), 3.0, 3.2, GOLD[1:], r=2.4, n=3)
        return
    f.limb([(82, 693), (97, 700.5), (116, 705), (134, 706), (152, 704.4), (168, 700), (182, 692)], 2.7, 2.7, WD, r=2.2, n=5, lt=(0.4, -0.8))
    f.oval((82, 692.4), 3.2, 3.2, WD, r=2.4, n=4)
    f.oval((182.4, 691.4), 3.2, 3.2, WD, r=2.4, n=4, bias=0.12)
    f.limb([(103, 701), (100.5, 668)], 2.7, 2.7, WD, r=2.2, n=5, lt=FIRELT)


def mrs(X, Y, rock=0.0, eyes="open", look=(0.0, 0.0), mouth="smile", arm="lap", tilt=0.0, nod=0.0, brow=0.0, cup=True):
    """Mrs. Claus in her chair. rock: how far its top has gone. arm: "lap", "sip", "offer", "wave" or a pair (x, y) for the mug."""
    f = Fig(*rocking(X, Y, rock), light=FIRELT)
    chairpart(f, 0)
    lag = 0.0
    H = lambda q: [(x + lag * max(0, (y - 664)) / 34 * 1.6, y) for x, y in q]            # noqa: E731
    # her shoes
    for x, y in ((166, 698.4), (178, 699.6)):
        x += lag * 1.5
        f.blob([(x - 7, y - 4), (x - 1, y - 6), (x + 5, y - 3), (x + 9, y + 0.6), (x + 7.6, y + 3.4), (x - 7, y + 3.4)], ["#1c0c10", "#3c1c1c", "#6c3428", "#b86c48"], r=3, n=4, bias=0.06)
    # the back of the dress, the skirt over the knees and down
    f.blob([(120, 616), (108, 632), (103, 652), (106, 668), (128, 674), (152, 668), (153, 640), (147, 622), (136, 614)], RED, r=10, n=5, bias=-0.04, g=(0.010, 0, 132, 640))
    sk = f.blob(H([(104, 654), (103, 666), (112, 674), (136, 676), (146, 682), (148, 696), (160, 699), (176, 698.6), (181, 694), (180, 676), (176, 662), (168, 653), (148, 650), (124, 648)]), RED, r=9, n=5, k=8, g=(0.006, -0.002, 146, 672), bias=0.02)
    for q in ([(150, 694), (153, 680), (150, 668)], [(161, 697), (165, 680), (162, 664)], [(171, 697), (174, 682), (171, 668)]):
        f.stroke(H(q), 1.5, "#74101c", into=sk, ends=1)
    # white petticoat edge
    f.stroke(H([(148.6, 696), (160, 699), (176, 698.4), (180.6, 694)]), 2.4, "#ffe8d0", into=sk)
    # apron
    ap = f.blob(H([(126, 650), (146, 648), (166, 652), (173, 661), (176, 676), (174, 688), (163, 690), (154, 684), (151, 670), (138, 667), (124, 664)]), CREAM, r=5, n=5, k=8, g=(0.006, -0.006, 150, 666), bias=0.0)
    f.stroke(H([(154.6, 684.6), (163, 690.4), (174.4, 688)]), 1.1, "#e8543c", into=ap)
    for q in ((160, 676), (168, 680), (166, 668)):
        f.oval(H([q])[0], 1.3, 1.3, "#d8303c", ink=0, into=ap)
    # near arm of the chair
    f.limb([(151, 700), (150, 668), (150, 645)], 2.6, 2.2, LOG, r=2.2, n=5, lt=FIRELT)
    spots = {"lap": (150, 640), "sip": (155, 612), "offer": (178, 634), "low": (152, 646), "blow": (156, 618)}
    m = spots[arm] if isinstance(arm, str) else arm
    # the far arm comes from under the shawl
    far = [(150, 630), (159 + (m[0] - 150) * 0.3, 645 + (m[1] - 640) * 0.45), (m[0] + 13, m[1] + 6.4)]
    f.limb(far, 5.6, 4.2, RED, r=4, n=5, bias=-0.08)
    f.oval((m[0] + 13.4, m[1] + 5.6), 2.6, 4.4, CREAM, turn=-30, r=2.4, n=4)
    # the shawl round her, crossed on her breast
    ys = nod * 0.25
    sh = f.blob([(136, 611 + ys), (122, 613 + ys), (110, 622), (103, 638), (104, 652), (114, 655), (127, 648), (140, 640), (150, 646), (156, 640), (155, 626), (148, 616 + ys)], SHAWL, r=8, n=4, k=8, g=(0.012, -0.004, 130, 632), bias=0.0)
    f.stroke([(103.6, 646), (114, 649), (128, 642), (140, 634.6), (156, 635)], 1.3, "#e8b048", into=sh)
    for x, y in ((104.6, 652), (108.4, 654.4), (112.4, 655.6), (116.6, 655), (120.8, 652.8), (125, 650.4)):
        f.stroke([(x, y), (x - 0.4 + lag * 0.4, y + 4.6)], 1.5, "#2c7c62")
    f.oval((141, 629.6 + ys), 3.0, 3.0, GOLD, r=2.4, n=4)
    f.oval((141, 629.6 + ys), 1.4, 1.4, "#e82c30", ink=0)
    # hands and the mug
    HD = At((138 + nod * 0.5, 595 + nod), tilt, 0.94)
    front = m[1] < 624
    if front:
        mrs_head(f, HD.c, tilt, 0.94, eyes, look, mouth, brow)
    if cup:
        mug(f, (m[0] + 5, m[1] - 2), 1.04, turn=-10 if arm == "sip" else 0)
    f.blob([(m[0] + 14, m[1] + 3), (m[0] + 13.4, m[1] - 2.4), (m[0] + 10, m[1] - 3.4), (m[0] + 8, m[1] - 0.6), (m[0] + 8.4, m[1] + 4), (m[0] + 11, m[1] + 5.4)], SKIN, r=3, n=4, bias=0.12)
    for k in range(2):
        f.stroke([(m[0] + 8.4, m[1] - 0.4 + 2.3 * k), (m[0] + 11, m[1] - 0.8 + 2.3 * k)], 0.7, "#b86048")
    # the near arm: sleeve, frill, hand
    el = (118 + (m[0] - 150) * 0.42, 655 + (m[1] - 640) * 0.40)
    wr = (m[0] - 9.0, m[1] + 6.6)
    f.limb([(116, 630), ((116 + el[0]) / 2 - 3, (630 + el[1]) / 2), el, ((el[0] + wr[0]) / 2, (el[1] + wr[1]) / 2 + 1.6), wr], 7.6, 4.8, RED, r=6, n=5, g=(0.004, -0.012, 122, 645), bias=0.04)
    f.oval((wr[0] + 0.6, wr[1] - 0.2), 2.9, 5.0, CREAM, turn=math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0])), r=2.4, n=4, bias=0.1)
    f.blob([(wr[0] + 1.6, wr[1] - 4), (wr[0] + 6, wr[1] - 6.4), (wr[0] + 10, wr[1] - 5.6), (wr[0] + 11.4, wr[1] - 2.4), (wr[0] + 9.6, wr[1] + 2.4), (wr[0] + 5, wr[1] + 4), (wr[0] + 1.6, wr[1] + 3)], SKIN, r=3.4, n=5, bias=0.10)
    for k in range(3):
        f.stroke([(wr[0] + 7.4 + 0.4 * k, wr[1] - 3.4 + 2.4 * k), (wr[0] + 11, wr[1] - 3.2 + 2.3 * k)], 0.7, "#b86048")
    if not front:
        mrs_head(f, HD.c, tilt, 0.94, eyes, look, mouth, brow)
    # the chair's near arm and runner are in front of her
    f.limb([(96, 662), (124, 662), (156, 662.6)], 2.6, 2.8, LOG, r=2.2, n=5, lt=(0.4, -0.8))
    f.oval((156.6, 663), 3.4, 3.6, LOG, r=2.6, n=4, bias=0.12)
    chairpart(f, 1)
    f.limb([(151, 702), (150.4, 664)], 2.6, 2.4, LOG, r=2.2, n=5, lt=FIRELT)
    return f.done()


# ----------------------------------------------------------------------------------------------------------- Santa --
BLACK = ["#0c080c", "#201a22", "#3c343c", "#6c6064", "#b0a49c"]
MITT = ["#0c2c20", "#17583c", "#2c8454", "#60b070", "#a8dc98"]
FUR = ["#8890b0", "#bcc0d0", "#e8e4e0", "#fffaf0", "#ffffff"]


def soot(f, k, seed=3, rows=None):
    """Blacken what is painted so far."""
    if k <= 0:
        return
    n = F.fbm(f.X, f.Y, (9, 7), seed, 3)
    a = np.clip(k * 1.35 - 0.55 * n * (1.4 - k), 0, 0.92)[..., None]
    g = f.rgb.mean(-1, keepdims=True)
    f.rgb[...] = f.rgb * (1 - a) + (np.array([0.10, 0.075, 0.08], np.float32) + 0.20 * g * np.array([1, 0.86, 0.8], np.float32)) * a


def santa_head(f, c, tilt=0.0, k=1.0, face=0.0, eyes="open", look=(0.0, 0.0), mouth="smile", hat=(16, 2), brow=0.0, sooty=0.0, puff=0.0, gulp=0):
    """Nearly full face; `face` (-4..4) turns it. hat: where the pompom hangs, from the crown."""
    P = At(c, tilt, k)
    fx = face
    lt = f.lt
    # the beard, in curls
    f.blob(P([(-12.6, -3), (-16, 4), (-15.6, 11), (-13, 17), (-8.4, 21.6), (-3.4, 23), (0.4, 26.4), (4.4, 23), (9.2, 21), (13.4, 16.4), (15.8, 10.6), (16, 4), (12.6, -3)]), FUR, k=8, r=8 * k, n=5, lt=lt)
    fc = f.blob(P([(-11.8, -6), (-12.4, 0), (-10.8, 6), (-5, 9), (0, 10), (5, 9), (10.8, 6), (12.4, 0), (11.8, -6), (6, -11), (-6, -11)]), SKIN, k=6, r=7 * k, n=5, lt=lt, ink=0.7, bias=0.1)
    f.tint(P(-8 + fx * 0.7, 3.4), 4.6 * k, 3.8 * k, "#ee5040", 0.75, into=fc)
    f.tint(P(8 + fx * 0.7, 3.4), 4.6 * k, 3.8 * k, "#ee5040", 0.75, into=fc)
    # curls drawn in the beard
    for q in ([(-13.6, 6), (-11.4, 11), (-12.6, 14)], [(-9, 12), (-8.4, 17), (-10, 19)], [(-3.6, 14), (-3, 19), (-5, 21.4)], [(3.6, 14), (4.6, 18), (3, 22)], [(9, 12), (9.8, 16), (8, 19)], [(13.6, 6), (12.4, 10), (13.4, 13)]):
        f.stroke(P(q), 1.0 * k, "#a0a4bc", ends=1)
    # the mouth, under the moustache
    if mouth in ("grin", "o", "laugh"):
        h = {"grin": 4.2, "laugh": 6.6, "o": 5.0}[mouth]
        w = {"grin": 5.4, "laugh": 6.2, "o": 3.2}[mouth]
        o = f.blob(P([(fx - w, 8.4), (fx, 7.4), (fx + w, 8.4), (fx + w * 0.7, 8.4 + h), (fx, 9.4 + h), (fx - w * 0.7, 8.4 + h)]), "#6a1018", ink=0.8, line="#5a1418")
        if mouth != "o":
            f.oval(P(fx, 9.6 + h), w * 0.6 * k, 2.4 * k, "#e06058", ink=0, into=o)
    else:
        f.stroke(P([(fx - 3.4, 11.4), (fx, 12.8), (fx + 3.4, 11.4)]), 1.5 * k, "#b03438", ends=1)
    # the moustache
    for sg in (-1, 1):
        f.blob(P([(fx * 1.1, 5.6), (fx + sg * 4, 4.6), (fx + sg * 9.4, 6.8), (fx + sg * 13.4, 5.2), (fx + sg * 12.4, 9.6), (fx + sg * 7, 11.6), (fx + sg * 2, 9.8)]), FUR, k=8, r=3.4 * k, n=5, lt=lt, ink=0.7, bias=0.06)
        f.stroke(P([(fx + sg * 3, 7.6), (fx + sg * 7, 8.8), (fx + sg * 10.6, 7.6)]), 0.8 * k, "#b0b4c8", ends=1)
    # brows
    for sg in (-1, 1):
        f.stroke(P([(fx + sg * 2.6, -5.8 - brow + (1.2 if brow < 0 else 0)), (fx + sg * 5.6, -8.0 - brow), (fx + sg * 9.0, -5.8 - brow)]), 2.6 * k, "#fffaf0", ends=1)
    # the hat: a sack of a cone that has fallen to one side; its fur
    hx, hy = hat
    sg = 1 if hx >= 0 else -1
    f.blob(P([(-11.6, -11), (-10.4, -20), (-5 + hx * 0.1, -27), (3 * sg + hx * 0.25, -29 + min(hy, 0) * 0.3), (hx * 0.72, -25.5 + hy * 0.35), (hx * 0.98 + sg * 1.5, -18 + hy * 0.8), (hx * 0.80, -15.4 + hy * 0.72), (hx * 0.55, -17 + hy * 0.25), (12, -11)] if abs(hx) > 7 else
                [(-11.6, -11), (-9.6, -20), (-5 + hx * 0.4, -29), (hx, -36 + hy), (5 + hx * 0.4, -29), (9.6, -20), (11.6, -11)]), RED, k=8, r=8 * k, n=5, lt=lt)
    if abs(hx) > 7:
        f.stroke(P([(sg * 1, -26.4), (hx * 0.42, -22), (hx * 0.52, -17.4)]), 1.2 * k, RED[0], ends=1)
        pom = P(hx, -15 + hy)
    else:
        pom = P(hx, -38 + hy)
    f.blob([(pom[0] + 4.7 * k * (1 + 0.08 * (i % 2)) * math.cos(i * TAU / 9), pom[1] + 4.7 * k * (1 + 0.08 * (i % 2)) * math.sin(i * TAU / 9)) for i in range(9)], FUR, r=4 * k, n=5, lt=lt)
    band = [(-13.4, -8.4), (-7, -11.6), (0, -12.8), (7, -11.6), (13.4, -8.4)]
    f.limb(P(band), 4.3 * k, 4.3 * k, FUR, r=3.6 * k, n=5, lt=lt)
    for x, y in ((-9.6, -9.6), (-4, -12), (2, -11.4), (7.6, -11.6), (11.4, -8.2)):
        f.stroke(P([(x - 1.2, y - 1), (x + 0.4, y + 0.6), (x - 0.4, y + 2)]), 0.9 * k, "#b4b8cc")
    if sooty:
        soot(f, sooty)
    # eyes last: they shine out of any soot
    for sg in (-1, 1):
        x, y = fx * 0.9 + sg * 4.9, -1.4
        if eyes in ("open", "wide") or eyes == "wink" and sg < 0:
            b = 1.0 if eyes != "wide" else 1.22
            f.oval(P(x, y), 2.9 * k * b, 3.5 * k * b, "#fffcf4", ink=0.9, line="#6a2c28")
            f.oval(P(x + look[0], y + look[1] + 0.2), 1.9 * k, 2.4 * k, "#2c58a8", ink=0)
            f.oval(P(x + look[0], y + look[1] + 0.4), 1.2 * k, 1.6 * k, "#0c0a1c", ink=0)
            f.oval(P(x + look[0] - 0.8, y + look[1] - 0.9), 0.9 * k, 0.9 * k, "#ffffff", ink=0)
        elif eyes == "shut":
            f.stroke(P([(x - 3, y), (x, y + 1.6), (x + 3, y)]), 1.5 * k, "#4a1c1c")
        elif eyes == "squeeze":
            f.stroke(P([(x - sg * -2.6, y - 2), (x - sg * 2, y), (x - sg * -2.6, y + 2)]), 1.4 * k, "#4a1c1c", k=1)
        else:
            f.stroke(P([(x - 3, y + 1.4), (x, y - 1.6), (x + 3, y + 1.4)]), 1.6 * k, "#4a1c1c")
    f.oval(P(fx * 1.25, 3.8), 3.5 * k, 3.0 * k, ["#a83430", "#dc6450", "#f89478", "#ffc8a8"], r=3 * k, n=4, lt=lt, ink=0.7, bias=0.1)
    f.oval(P(fx * 1.25 - 1.0, 2.6), 0.9 * k, 0.8 * k, "#fff0e4", ink=0)
    return P


def mitten(f, p, ang, k=1.0, thumb=1, cols=MITT):
    """A hand at p, its fingers toward ang (degrees, 0 = right, 90 = down)."""
    q = math.radians(ang)
    ux, uy = math.cos(q), math.sin(q)

    def L(a, b):
        return (p[0] + (a * ux - b * uy) * k, p[1] + (a * uy + b * ux) * k)
    f.blob([L(1, thumb * 3), L(3, thumb * 6.4), L(5.6, thumb * 6.6), L(6, thumb * 3)], cols, r=2, n=4, ink=0.9)
    f.blob([L(-3, -3.6), L(3, -4.8), L(8, -3.8), L(9.8, 0), L(8, 3.8), L(3, 4.4), L(-3, 3.6)], cols, r=4 * k, n=5, ink=1.0)


def sleeve(f, sh, el, wr, k=1.0, cuff=True, bias=0.0):
    f.limb([sh, el, wr], 7.4 * k, 6.0 * k, RED, r=6 * k, n=5, bias=bias)
    if cuff:
        d = math.atan2(wr[1] - el[1], wr[0] - el[0])
        f.oval((wr[0] + 1.5 * math.cos(d), wr[1] + 1.5 * math.sin(d)), 3.7 * k, 7.0 * k, FUR, turn=math.degrees(d), r=3.4 * k, n=5)


def santa(f, at, k=1.0, lean=0.0, feet=((-9, 0), (9, 0)), hands=((-25, -34), (25, -34)), grip=(110, 70), arms="front", head=(0, -71), sq=1.0, body=0.0, sooty=0.0, hold=None, sack=None, below=True, elbow=(None, None), thumbs=(-1, 1), **face):
    """Stout and jolly, his feet's middle at `at`. Places are from there, up is negative. body (-1..1): his buttons go to one side.
    hands: mittens; grip: which way their fingers point; arms: "front", "back" (behind the beard); hold(f, P): a thing in his hands."""
    def P(x, y):
        x, y = rot((x * k * (2 - sq), y * k * sq), (0, 0), lean)
        return (at[0] + x, at[1] + y)
    if sack:
        sack(f, P)
    bx = body * 5
    # legs and boots
    if below:
        for (x, y), sg in zip(feet, (-1, 1)):
            f.limb([P(sg * 9, -26), P((sg * 9 + x) / 2 + sg, (-24 + y - 9) / 2), P(x, y - 9)], 8.4 * k, 6.8 * k, RED, r=6 * k, n=5, bias=-0.06)
            toe = sg * 1.0 + body * 4 * (1 if body else 0)
            f.blob([P(x - 6.2, y - 12), P(x + 6.2, y - 12), P(x + 6.4, y - 5), P(x + 7 + max(toe, 0) * 1.6, y - 3), P(x + 6.4 + max(toe, 0) * 1.6, y + 0.6), P(x - 6.4 + min(toe, 0) * 1.6, y + 0.6), P(x - 7 + min(toe, 0) * 1.6, y - 3), P(x - 6.4, y - 5)], BLACK, r=5 * k, n=5, bias=0.04)
            f.limb([P(x - 6, y - 12), P(x + 6, y - 12)], 2.9 * k, 2.9 * k, FUR, r=2.6 * k, n=4)

    def arm(i):
        sg = (-1, 1)[i]
        s0 = P(sg * 14, -52)
        h = P(*hands[i])
        if elbow[i]:
            e = P(*elbow[i])
        else:
            e = ((s0[0] + h[0]) / 2 + sg * 6 * k, (s0[1] + h[1]) / 2 + 4 * k)
        a = math.atan2(h[1] - e[1], h[0] - e[0])
        wr = (h[0] - 4.4 * k * math.cos(a), h[1] - 4.4 * k * math.sin(a))
        mitten(f, h, grip[i] + lean, k, thumbs[i])
        sleeve(f, s0, e, wr, k)
    if arms == "back":
        arm(0)
        arm(1)
    # the coat
    coat = f.blob([P(-10, -60), P(-18, -54), P(-23, -42), P(-25, -30), P(-23.4, -18), P(-12, -14.4), P(0, -13.4), P(12, -14.4), P(23.4, -18), P(25, -30), P(23, -42), P(18, -54), P(10, -60)], RED, k=8, r=13 * k, n=5)
    f.limb([P(-22.4, -18.4), P(-12, -14.6), P(0, -13.4), P(12, -14.6), P(22.4, -18.4)], 4.0 * k, 4.0 * k, FUR, r=3.4 * k, n=5)
    f.limb([P(bx, -56), P(bx * 1.4, -36), P(bx * 1.2, -16)], 3.6 * k, 3.6 * k, FUR, r=3 * k, n=5, ink=0.7, into=coat)
    f.limb([P(-25.6, -29.4), P(-14, -26), P(0, -24.8), P(14, -26), P(25.6, -29.4)], 3.4 * k, 3.4 * k, BLACK, r=3 * k, n=4, ink=0.8, into=coat)
    f.shape(lambda X, Y: F.box(X, Y, P(bx * 1.3, 0)[0] - 5.4 * k, P(0, -30)[1], P(bx * 1.3, 0)[0] + 5.4 * k, P(0, -20)[1], 1.6), (P(bx * 1.3 - 6, 0)[0], P(0, -31)[1], P(bx * 1.3 + 6, 0)[0], P(0, -19)[1]), GOLD, r=2 * k, n=4)
    f.shape(lambda X, Y: F.box(X, Y, P(bx * 1.3, 0)[0] - 2.7 * k, P(0, -27.4)[1], P(bx * 1.3, 0)[0] + 2.7 * k, P(0, -22.6)[1], 0.6), (P(bx * 1.3 - 4, 0)[0], P(0, -29)[1], P(bx * 1.3 + 4, 0)[0], P(0, -21)[1]), "#2a1a14", ink=0)
    c = P(*head)
    if arms == "front":
        santa_head(f, c, sooty=0, k=k, **{q: v for q, v in face.items() if q != "k"})
        if hold:
            hold(f, P)
        arm(0)
        arm(1)
        if sooty:
            soot(f, sooty)
            santa_head(f, c, sooty=sooty, k=k, **face)
    else:
        santa_head(f, c, sooty=sooty, k=k, **face)
        if hold:
            hold(f, P)
    return P


# ---------------------------------------------------------------------------------------------------------- elves --
def elf(f, at, suit=GREEN, trim_=RED, hair=("#8a4414", "#c87024", "#f0a040"), k=1.0, lean=0.0, hands=((-14, -20), (14, -20)), grip=(60, 120), eyes="open", look=(0.0, 0.0), mouth="smile", face=2.0, tilt=0.0,
        hat=(13, 2), legs=True, feet=((-5, 0), (6, 0)), drop=0.0, brow=0.0, front=True, hold=None, elbow=(None, None), hip=0.0, neck=0.0):
    """Fifty-eight units of elf: a great head, ears, a hat with a bell, striped stockings, shoes that curl."""
    def P(x, y):
        x += hip * math.sin(math.pi * min(1.0, max(0.0, -y / 34.0)))
        x, y = rot((x * k, y * k), (0, 0), lean)
        return (at[0] + x, at[1] + y + drop)
    lt = f.lt
    if legs:
        for (x, y), sg in zip(feet, (-1, 1)):
            o = f.limb([P(sg * 4, -18), (P((sg * 4 + x) / 2 + sg, -11 + y / 2)), P(x, y - 4)], 3.2 * k, 2.8 * k, CREAM, r=2.6, n=4, ink=0.9)
            for q in range(4):
                a = P(x + (sg * 4 - x) * q / 4.0, (y - 5) - 3.4 * q)
                f.stroke([(a[0] - 3.6, a[1] + 0.4), (a[0] + 3.6, a[1] - 0.4)], 1.5 * k, trim_[2], into=o)
            s = 1 if face >= 0 else -1
            f.blob([P(x - 3.6 * s, y - 5.6), P(x + 2.4 * s, y - 5), P(x + 7 * s, y - 2.6), P(x + 10.4 * s, y - 5.4), P(x + 11 * s, y - 3), P(x + 8 * s, y + 0.6), P(x - 3.4 * s, y + 0.6), P(x - 4.4 * s, y - 2)], suit, r=2.6, n=4, ink=0.9, bias=-0.05)
            f.oval(P(x + 11 * s, y - 5.6), 1.5 * k, 1.5 * k, GOLD, r=1.2, n=3, ink=0.7)

    def arm(i):
        sg = (-1, 1)[i]
        s0, h = P(sg * 6.6, -29), P(*hands[i])
        e = P(*elbow[i]) if elbow[i] else ((s0[0] + h[0]) / 2 + sg * 2 * k, (s0[1] + h[1]) / 2 + 3 * k)
        f.limb([s0, e, h], 3.7 * k, 3.2 * k, suit, r=3 * k, n=4, ink=0.9)
        a = math.atan2(h[1] - e[1], h[0] - e[0])
        f.oval((h[0] - 0.5 * math.cos(a), h[1] - 0.5 * math.sin(a)), 1.7 * k, 3.5 * k, trim_, turn=math.degrees(a), r=1.6, n=3, ink=0.8)
        q = math.radians(grip[i])
        f.oval((h[0] + 3.0 * math.cos(q) * k, h[1] + 3.0 * math.sin(q) * k), 3.2 * k, 2.8 * k, SKIN, turn=grip[i], r=2.6, n=4, ink=0.9, bias=0.1)
    if not front:
        arm(0)
        arm(1)
    # the tunic, its belt and zigzag collar
    t = f.blob([P(-6, -33), P(-9, -26), P(-10.6, -17), P(-11.4, -11.4), P(-5, -9.6), P(0, -10.4), P(5, -9.6), P(11.4, -11.4), P(10.6, -17), P(9, -26), P(6, -33)], suit, r=6 * k, n=5, ink=1.0)
    f.limb([P(-11, -18.6), P(0, -17), P(11, -18.6)], 1.8 * k, 1.8 * k, BROWN, r=1.6, n=3, ink=0.6, into=t)
    f.oval(P(face * 0.6, -17.2), 2.3 * k, 2.2 * k, GOLD, r=1.8, n=3, ink=0.7)
    for x in (-7.4, -3.7, 0, 3.7, 7.4):
        f.blob([P(x - 2.4, -34), P(x + 2.4, -34), P(x + 0.4, -27.4 + abs(x) * 0.18)], trim_, sharp=True, r=2, n=3, ink=0.7)
    if hold and not front:
        hold(f, P)
    # the head
    HC = P(neck, -43)
    Q = At(HC, tilt + lean, k)
    fx = face
    for sg in (-1, 1):                                                                  # ears: long, out sideways, pink within
        e = Q([(sg * 10, -3), (sg * 15, -6.6), (sg * 22, -9.4), (sg * 20, -2.8), (sg * 15, 2.6), (sg * 10, 4)])
        f.blob(e, SKIN, r=3, n=4, lt=lt, ink=0.9)
        f.blob(Q([(sg * 12, -1.6), (sg * 16, -4.4), (sg * 19.4, -6.8), (sg * 17.6, -2.6), (sg * 13, 1.0)]), "#d87858", ink=0)
    fc = f.blob(Q([(-11, -6), (-12.2, 1), (-10, 8), (-4.4, 12.4), (1 + fx * 0.3, 13.4), (5.6, 12), (10.4, 8), (12.2, 1), (11, -6), (5, -11), (-5, -11)]), SKIN, k=6, r=8 * k, n=5, lt=lt, bias=0.10)
    f.tint(Q(-7 + fx * 0.8, 5.4), 4.4 * k, 3.4 * k, "#f05c48", 0.66, into=fc)
    f.tint(Q(7.4 + fx * 0.8, 5.4), 4.4 * k, 3.4 * k, "#f05c48", 0.66, into=fc)
    # a fringe
    f.blob(Q([(-12, -1), (-12.4, -9), (0, -13), (12.4, -9), (12, -1), (9.6, -5.4), (6, -4.2), (3.4, -7), (0, -4.6), (-3.4, -7), (-7, -4.0), (-9.8, -5.6)]), list(hair), r=3, n=4, lt=lt, ink=0.8, into=None)
    for sg in (-1, 1):
        x, y = fx * 0.95 + sg * 4.7, 1.0
        if eyes in ("open", "wide"):
            b = 1.0 if eyes == "open" else 1.2
            f.oval(Q(x, y), 2.8 * k * b, 3.4 * k * b, "#fffcf4", ink=0.9, line="#6a2c28")
            f.oval(Q(x + look[0], y + look[1] + 0.2), 1.8 * k, 2.3 * k, "#3a7830", ink=0)
            f.oval(Q(x + look[0], y + look[1] + 0.3), 1.1 * k, 1.5 * k, "#0c140c", ink=0)
            f.oval(Q(x + look[0] - 0.7, y + look[1] - 0.9), 0.85 * k, 0.85 * k, "#ffffff", ink=0)
            f.stroke(Q([(x - 2.6, y - 5.4 - brow), (x, y - 6.4 - brow), (x + 2.6, y - 5.4 - brow)]), 1.2 * k, hair[0], ends=1)
        elif eyes == "shut":
            f.stroke(Q([(x - 2.8, y), (x, y + 1.6), (x + 2.8, y)]), 1.4 * k, "#4a1c1c")
        elif eyes == "down":
            f.stroke(Q([(x - 3, y - 0.8), (x, y - 1.6), (x + 3, y - 0.8)]), 1.4 * k, "#4a1c1c")
            f.oval(Q(x + look[0], y + 0.8), 1.8 * k, 1.6 * k, "#24401c", ink=0)
        else:
            f.stroke(Q([(x - 2.8, y + 1.4), (x, y - 1.5), (x + 2.8, y + 1.4)]), 1.5 * k, "#4a1c1c")
    f.oval(Q(fx * 1.35, 4.8), 2.4 * k, 2.1 * k, SKIN[1:] + ["#fff4e4"], r=2, n=4, lt=lt, ink=0)
    f.stroke(Q([(fx * 1.35 - 2.2, 5.6), (fx * 1.35, 7.2), (fx * 1.35 + 2.2, 5.6)]), 0.9 * k, "#c06850", ends=1)
    mx = fx * 0.9
    if mouth == "smile":
        f.stroke(Q([(mx - 3.8, 8.0), (mx, 10.0), (mx + 3.8, 8.0)]), 1.4 * k, "#a02830", ends=1)
    elif mouth == "o":
        f.oval(Q(mx, 9.6), 1.7 * k, 2.1 * k, "#6a1018", ink=0.6, line="#5a1418")
    elif mouth == "grin":
        o = f.blob(Q([(mx - 4.4, 7.6), (mx, 8.4), (mx + 4.4, 7.6), (mx + 2.6, 11.4), (mx, 12.2), (mx - 2.6, 11.4)]), "#7a1420", ink=0.7, line="#5a1418")
        f.oval(Q(mx, 12.4), 2.6 * k, 1.8 * k, "#f07868", ink=0, into=o)
    elif mouth == "tongue":
        f.stroke(Q([(mx - 3.4, 8.8), (mx, 9.4), (mx + 3.4, 8.4)]), 1.2 * k, "#a02830", ends=1)
        f.oval(Q(mx + 3.0, 9.8), 1.4 * k, 1.7 * k, "#f07868", ink=0.6)
    # the hat
    hx, hy = hat
    f.blob(Q([(-12.4, -9), (-9, -17.6), (-2 + hx * 0.2, -24), (hx * 0.7, -25 + hy * 0.2), (hx * 1.02, -20 + hy * 0.8), (hx * 0.86, -17 + hy * 0.7), (hx * 0.55 + 1, -17), (10.4, -13), (12.4, -9)]), suit, k=8, r=6 * k, n=5, lt=lt)
    f.limb(Q([(-12.6, -7.8), (-6, -10.4), (0, -11.2), (6, -10.4), (12.6, -7.8)]), 2.7 * k, 2.7 * k, trim_, r=2.4 * k, n=4, lt=lt, ink=0.9)
    f.oval(Q(hx, -16.4 + hy), 2.6 * k, 2.6 * k, GOLD, r=2.2, n=4, lt=lt, ink=0.9)
    if front:
        if hold:
            hold(f, P)
        arm(0)
        arm(1)
    return P


# ------------------------------------------------------------------------------------------------- the sleigh, the team --
DEER = [["#3a1c18", "#6e3c24", "#a0643a", "#cc9058", "#eec490"], ["#2c1a1c", "#543430", "#805848", "#ac8468", "#d8b894"], ["#4c2a14", "#8c5422", "#c08038", "#e4ac60", "#fcdc9c"]]
HORN = ["#4a3020", "#8a6844", "#c8a678", "#f4dcb0"]


def deer(f, at, k=1.0, cols=DEER[0], head=(-20, -58), tilt=0.0, ear=0.0, blink=False, red=None, look=(-0.6, 0.3), horn=1.0, coll=RED, mouth=0.0, legs=(0, 0, 0, 0), chew=0, body=True, feet=None, tongue=False):
    """Side on, looking left and a little at us. at: where its forefeet stand. head: the head's middle from there."""
    def P(x, y):
        return (at[0] + x * k, at[1] + y * k)
    lt = f.lt
    bias = {"bias": 0.02}
    if body:
        fy = feet or (0, 0, 0, 0)
        for i, (x, far) in enumerate(((9, 1), (41, 1), (2, 0), (36, 0))):                    # legs: thin, with knees; far ones first
            y = fy[i]
            hx = 2.5 if x > 30 else 0
            q = [P(x + 2, -22), P(x + hx, -12 + y * 0.5), P(x + legs[i], -2 + y)]
            f.limb(q, 4.4 * k if x > 30 else 3.8 * k, 1.9 * k, cols, r=2.6, n=4, bias=-0.22 if far else 0.0, ink=0.9)
            f.blob([P(x + legs[i] - 2.8, -4 + y), P(x + legs[i] + 2.4, -4 + y), P(x + legs[i] + 2.6, 0.4 + y), P(x + legs[i] - 4, 0.4 + y)], ["#1c1014", "#4a3030"], r=2, n=2, ink=0.8, sharp=True)
        # tail
        f.blob([P(47, -34), P(52, -38), P(55, -34), P(51, -29), P(47, -29)], cols, r=3, n=4, bias=0.12)
        # body and neck in one line
        hx, hy = head
        barrel = curve([P(-4, -30), P(2, -38), P(16, -38.4), P(32, -40), P(44, -39), P(50, -31), P(47, -21), P(38, -18), P(28, -20.4), P(16, -17), P(4, -15.6), P(-3, -21)], 8, closed=True)
        n0, n1 = P(5, -31), P(hx + 6.5, hy + 4)
        n2 = P(hx * 0.42 + 1, (hy - 26) * 0.5 - 2)
        ln = curve([n0, n2, n1], 6)

        def trunk(X, Y):
            d, s_, _ = F.along(X, Y, ln)
            return F.melt(F.poly(X, Y, barrel), d - (9.6 * k - 4.2 * k * np.clip(s_ / (abs(hy + 27) * k), 0, 1)), 5.0 * k)
        q0, q1 = P(min(hx, 0) - 8, hy - 8), P(52, -14)
        b = f.shape(trunk, (q0[0], q0[1], q1[0], q1[1]), cols, r=9 * k, n=5, **bias)
        f.limb([P(-4.4, -23), P(-5.5 + hx * 0.12, -36), P(hx * 0.62 - 2, hy * 0.72 - 8)], 4.6 * k, 2.6 * k, WHITE[1:], r=3, n=4, ink=0, into=b, lt=lt)          # its ruff
        for x, y in ((37, -34), (41, -31), (36, -29), (30, -36)):
            f.oval(P(x, y), 1.3 * k, 1.1 * k, cols[4], ink=0, into=b)
        # harness: a strap round the barrel, a collar with bells
        f.limb([P(15, -39.6), P(17, -28), P(15, -17.4)], 1.9 * k, 1.9 * k, coll, r=1.6, n=4, ink=0.7, into=b)
        m0, m1 = n2, n0
        va = math.atan2(m0[1] - m1[1], m0[0] - m1[0])
        mc = (m0[0] * 0.55 + m1[0] * 0.45, m0[1] * 0.55 + m1[1] * 0.45)
        c0, c1 = (mc[0] - 8.4 * k * math.sin(va), mc[1] + 8.4 * k * math.cos(va)), (mc[0] + 8.8 * k * math.sin(va), mc[1] - 8.8 * k * math.cos(va))
        if c0[0] < c1[0]:
            c0, c1 = c1, c0
        cm = (mc[0] - 1.6 * k * math.cos(va), mc[1] - 3.0 * k * math.sin(va))
        f.limb([c0, cm, c1], 2.4 * k, 2.4 * k, coll, r=2, n=4, ink=0.8)
        for t in (0.1, 0.5, 0.9):
            p = (c0[0] * (1 - t) + c1[0] * t, c0[1] * (1 - t) + c1[1] * t + (3.4 * k * (1 - abs(2 * t - 1))) + 2.4 * k)
            f.oval(p, 1.9 * k, 1.9 * k, GOLD, r=1.6, n=4, ink=0.7)
    H = At(P(*head), tilt, k)
    # the far horn, the far ear
    for far in (1, 0):
        dx = 5.0 if far else 0.0
        b_ = -0.25 if far else 0.05
        L = horn
        dx = 6.0 if far else 0.0
        z = 1.25 if far else 1.0
        stem = [(3 + dx, -7), (8 * z + dx, -14 * L - 2), (10 * z + dx, -22 * L - 2), (5.6 * z + dx, -30 * L - 1)]
        tines = [((5.6 + dx, -11 * L - 2), (-1 + dx, -13.6 * L - 2), (-3.6 + dx, -18.6 * L - 2)), ((9.6 * z + dx, -18 * L - 2), (4 + dx, -20.4 * L - 2), (2.6 + dx, -25 * L - 1)),
                 ((9.6 * z + dx, -20 * L - 2), (15 * z + dx, -23 * L - 1), (15.6 * z + dx, -28 * L))]
        if far:
            tines = tines[1:]
        for q in tines + [stem]:
            f.limb(H(list(q)), 2.1 * k, 1.1 * k, HORN, r=1.5, n=3, bias=b_, ink=0.8, lt=lt)
    f.blob(H([(6, -4), (12, -9 - ear), (19, -9.4 - ear * 1.6), (17, -3.6 - ear), (11, 0)]), cols, r=2.6, n=4, lt=lt, ink=0.9)
    f.blob(H([(9, -3.6), (13, -7.4 - ear), (16.4, -7.6 - ear * 1.4), (14.4, -4 - ear * 0.7)]), "#c88878", ink=0)
    # the head: a wedge with a round soft muzzle
    h = f.blob(H([(6.4, -7.6), (0, -8.8), (-6, -5.6), (-11, -0.6), (-16, 1.0), (-18.4, 4.2), (-16.6, 8.4), (-11, 9.6), (-4, 9.2), (3, 8.4), (8, 4), (9.4, -2)]), cols, k=8, r=6 * k, n=5, lt=lt, bias=0.04)
    f.oval(H(-13.4, 5.4), 5.6 * k, 4.4 * k, WHITE[1:], turn=H.turn(-8), r=4, n=4, ink=0, into=h, alpha=0.85)
    f.stroke(H([(-14.6, 8.0 + mouth * 0.4), (-10, 7.4 + mouth), (-6.6, 5.0)]), 1.0 * k, "#4a2020", ends=1)
    if tongue:
        f.blob(H([(-14.6, 7.6), (-11, 7.4), (-11.6, 12), (-14, 12.4)]), "#f06a60", ink=0.7)
    if red is not None:
        f.oval(H(-17.6, 2.2), 4.2 * k, 3.9 * k, ["#8c0c18", "#e01c20", "#ff4c38", "#ffb498"], r=3.4 * k, n=4, lt=lt, ink=0.9)
        f.oval(H(-18.8, 0.8), 1.1 * k, 1.0 * k, "#fff0e8", ink=0)
    else:
        f.oval(H(-17.4, 2.2), 2.9 * k, 2.4 * k, ["#140c10", "#3c2c34", "#8c7c84"], r=2.2, n=3, lt=lt, ink=0.7)
    # an eye with a lash
    x, y = -3.4, -1.6
    if blink:
        f.stroke(H([(x - 2.4, y + 0.6), (x, y + 2.0), (x + 2.6, y + 0.4)]), 1.4 * k, "#241010")
    else:
        f.oval(H(x, y), 2.5 * k, 3.1 * k, "#fff6ea", ink=0.9, line="#2c1412")
        f.oval(H(x + look[0], y + look[1]), 2.1 * k, 2.7 * k, "#30160e", ink=0)
        f.oval(H(x + look[0] - 0.5, y + look[1] - 1.2), 0.95 * k, 0.95 * k, "#ffffff", ink=0)
        f.stroke(H([(x - 2.6, y - 2.6), (x, y - 3.9), (x + 3.0, y - 2.2)]), 1.1 * k, "#2c1412")
    f.tint(H(-6, 4.4), 3.2 * k, 2.4 * k, "#e86850", 0.35, into=h)


def bag(f, c, k=1.0, full=1.0):
    """The sack, tied, patched, lumpy with corners."""
    P = At(c, 0, k)
    SK = ["#3c2014", "#74482a", "#a87444", "#d4a468", "#f4d49c"]
    f.blob(P([(-15, 18), (-20, 6), (-18, -6), (-9, -14), (-3, -18), (4, -18), (10, -13), (18, -5), (20, 7), (15, 18), (0, 20)]), SK, r=10 * k, n=5, k=8)
    f.blob(P([(-3.4, -17), (-8, -24), (-3, -23), (1, -26), (4, -23), (9, -24), (4.6, -17)]), SK, r=3, n=4)
    f.limb(P([(-4.4, -17.4), (0.6, -16), (5.4, -17.4)]), 1.8 * k, 1.8 * k, RED, r=1.6, n=3, ink=0.8)
    f.blob(P([(4, 0), (12, -1), (13, 7), (5, 8)]), ["#3c5a90", "#5a84bc"], sharp=True, r=2, n=2, ink=0.8)
    for q in ((4, 0, 6, -2), (12, -1, 13.6, 1), (13, 7, 11, 9), (5, 8, 3, 6)):
        f.stroke(P([(q[0] - 1, q[1]), (q[0] + 1, q[1] + 0.6)]), 0.9, "#f4e0b8")
    for q in ([(-9, -11), (-12, 0), (-10, 12)], [(-2, -14), (-3, 0), (-1, 14)], [(6, -14), (9, -8)]):
        f.stroke(P(q), 1.0, SK[1], ends=1)


def sleigh(f, x, y):
    """Its runners' lowest place at (x, y); it looks left. Red, with gold, and a robe over the seat."""
    def P(a, b):
        return (x + a, y + b)
    # runners
    f.stroke([P(-40, -17), P(-44, -8), P(-40, -1.4), P(-28, 0), P(30, 0), P(42, -2.4)], 4.0, INK)
    f.stroke([P(-40, -17), P(-44, -8), P(-40, -1.4), P(-28, 0), P(30, 0), P(42, -2.4)], 2.2, "#c88c28")
    f.stroke([P(-42, -10), P(-39, -2.2), P(-28, -0.8), P(20, -0.8)], 0.9, "#ffe490")
    for a in (-20, 4, 26):
        f.stroke([P(a - 2, -1), P(a, -11)], 3.8, INK)
        f.stroke([P(a - 2, -1), P(a, -11)], 2.0, "#a86c20")
    # the sack behind, toys in it
    bag(f, P(17, -46), 1.0)
    # body: a swan of a line
    b = f.blob([P(-42, -38), P(-38, -44), P(-31, -43), P(-28, -36), P(-22, -27), P(-10, -25), P(-4, -32), P(4, -40), P(16, -45), P(30, -50), P(42, -52), P(45, -47), P(41, -36), P(36, -20), P(28, -11), P(-16, -10), P(-30, -14), P(-39, -24)], RED, k=8, r=11, n=5)
    f.stroke([P(-38, -40.5), P(-32, -39), P(-29, -31), P(-20, -22.6), P(-9, -21), P(-1, -28), P(7, -36), P(19, -41), P(32, -46), P(41, -48)], 1.8, "#f8c038", into=b)
    f.stroke([P(-35, -21), P(-24, -14.4), P(-14, -13.6), P(26, -14.4), P(33, -21), P(38, -36)], 1.6, "#d89428", into=b)
    # a painted flourish and a star
    f.stroke([P(2, -22), P(8, -28), P(15, -27), P(16, -21), P(11, -19)], 1.5, "#ffd860", into=b, ends=1)
    f.stroke([P(30, -26), P(24, -32), P(18, -29)], 1.4, "#ffd860", into=b, ends=1)
    c = P(-22, -20)
    f.blob([(c[0] + (4.4 if i % 2 == 0 else 1.8) * math.sin(i * math.pi / 5), c[1] - (4.4 if i % 2 == 0 else 1.8) * math.cos(i * math.pi / 5)) for i in range(10)], "#ffd860", sharp=True, ink=0)
    f.oval(P(-36, -41), 3.0, 3.0, GOLD, r=2.4, n=4)
    # a lantern on its prow
    f.stroke([P(-37, -44), P(-40, -52), P(-47, -52), P(-48, -48)], 2.4, INK)
    f.stroke([P(-37, -44), P(-40, -52), P(-47, -52), P(-48, -48)], 1.1, "#e8a838")
    f.blob([P(-51.6, -47), P(-44.4, -47), P(-45, -38), P(-51, -38)], ["#d87820", "#ffd050", "#fff8c8"], sharp=True, r=4, n=3)
    f.blob([P(-52.4, -46.6), P(-48, -50.4), P(-43.6, -46.6)], GOLD, sharp=True, n=3)
    f.stroke([P(-51.6, -37.6), P(-44.4, -37.6)], 2.0, "#a86c20")
    # snow on it
    f.blob([P(20, -46), P(30, -50.6), P(42, -53), P(45.6, -50), P(42, -48.6), P(30, -46), P(22, -43.4)], SNOW[1:], r=2, n=3, ink=0)
    # a fur robe over the edge
    f.blob([P(-6, -31), P(4, -41), P(14, -45), P(14, -36), P(9, -31), P(6, -27), P(1, -30), P(-2, -26)], FUR, r=4, n=4)


def hound(f, at=(208.0, 706.0), breath=0.0, ear=0.0, eyes="shut", tail=0.0, up=0.0, look=(0, 0), reach=0.0, chew=0.0):
    """A basset, long and low, asleep with his chin on his paws. up 0..1: he raises his head."""
    def P(x, y):
        return (at[0] + x, at[1] + y)
    CO = ["#3c1a10", "#7c3c1a", "#b8682c", "#e09c50", "#fccc88"]
    lt = f.lt
    # tail
    f.limb([P(-26, -8), P(-33, -12 - 3 * tail), P(-36 + 4 * tail, -18 - 8 * tail)], 2.6, 1.2, CO, r=2, n=4)
    # body
    b = f.blob([P(-29, 1), P(-32, -7), P(-27, -15 - breath), P(-14, -18.4 - breath * 1.3), P(0, -16.6 - breath), P(12, -13), P(15, -4), P(12, 2), P(-10, 3)], CO, k=8, r=9, n=5)
    f.blob([P(-25, -15.4 - breath), P(-12, -18.6 - breath * 1.3), P(-2, -17 - breath), P(-6, -9), P(-18, -8)], ["#1c1010", "#3a2420", "#6c4a3c"], r=6, n=3, ink=0, into=b)
    f.blob([P(-31, 2), P(-32, -6), P(-24, -9), P(-15, -6), P(-13, 2), P(-20, 4)], CO, r=6, n=5, ink=0.9)
    f.oval(P(-13, 1.6), 5.4, 2.7, WHITE[1:], r=2.4, n=3, ink=0.9)
    # paws
    f.limb([P(8, -1), P(18, 1.6), P(27, 2)], 3.6, 3.2, WHITE[1:], r=2.6, n=4, ink=0.9)
    for x in (26, 28.6):
        f.stroke([P(x, 0.4), P(x + 0.4, 3)], 0.8, "#8c6c64")
    # the head
    H = At(P(20 + reach, -8.6 - 11 * up + 0.10 * reach), -9 * up)
    if reach:
        f.limb([P(6, -10), P(14 + reach * 0.4, -9), P(16 + reach, -6)], 7.6, 6.4, CO, r=5, n=5, ink=0.9)
    f.blob(H([(-9, -7), (-2, -10.4), (6, -8), (11, -3), (18, -1.4), (20.4, 2.4), (18.6, 6.6), (10, 8.4), (-1, 8.2), (-8, 4)]), CO, k=8, r=6, n=5, lt=lt)
    f.blob(H([(4, -8.4), (11, -2.6), (18, -1.4), (20.4, 2.4), (18.6, 6.6), (10, 8.2), (7, 2), (2, -4)]), WHITE[1:], r=4, n=4, ink=0, lt=lt, into=f.last)
    f.oval(H(19.4, 0.4), 2.8, 2.5, ["#140a0c", "#3c2828", "#a08c88"], r=2.2, n=3, lt=(0.3, -0.9), ink=0.8)
    f.stroke(H([(18, 5.4 + chew), (13, 5.8 + chew), (9, 4.4)]), 0.9 + 0.5 * chew, "#5a2c24", ends=1)
    if eyes == "shut":
        f.stroke(H([(3.4, -2), (5.8, -0.6), (8.4, -1.6)]), 1.3, "#2a1210")
    else:
        f.oval(H(6, -2.4), 2.2, 2.5, "#fff8ec", ink=0.8, line="#2a1210")
        f.oval(H(6.5 + look[0], -2.4 + look[1]), 1.4, 1.7, "#24100c", ink=0)
        f.oval(H(6.0 + look[0], -3.2 + look[1]), 0.6, 0.6, "#ffffff", ink=0)
        f.stroke(H([(3.2, -5.2), (6, -6.6), (8.6, -5)]), 1.0, "#3c1a10", ends=1)
    # the ear: long as his face
    f.blob(H([(-7, -6.4), (-2, -7.4), (2, -3), (2.6 + ear, 5), (1 + ear * 1.6, 12 - 2 * ear), (-4 + ear * 1.6, 13 - 2 * ear), (-8.4 + ear, 7), (-9.4, -1)]), ["#2c100a", "#5c2810", "#8c481c", "#b8702c"], r=5, n=4, lt=lt)
    f.stroke(H([(-9, 5.6), (-6.4, 7.6)]), 2.0, "#d82028")


# --------------------------------------------------------------------------------------------------------- the train --
def track(q):
    """A place on the round track at the fir's foot, q 0..1; and how far away it is (-1 behind the tree, 1 before it)."""
    a = q * TAU
    return (43 + 27 * math.cos(a), 698.5 + 11 * math.sin(a), math.sin(a), math.atan2(11 * math.cos(a), -27 * math.sin(a)))


def rails(hs):
    s = hs.s
    w = s.win(0, 676, 106, 720)
    X, Y = s.grid(w)
    q = np.hypot((X - 43) / 27, (Y - 699.5) / 11)
    a = np.arctan2((Y - 699.5) / 11, (X - 43) / 27)
    tie = (np.mod(a / TAU * 30, 1.0) < 0.42) & (np.abs(q - 1) < 0.125 + 0.03 * np.abs(np.cos(a)))
    front = smooth(692.0, 693.5, Y)
    hs.put(w, rgb8("#5a2c14"), tie * front)
    hs.put(w, rgb8("#2a1210"), tie * front * (np.mod(a / TAU * 30, 1.0) > 0.32))
    for r in (0.93, 1.07):
        d = np.abs(q - r) * (11 + 16 * np.abs(np.cos(a)))
        hs.put(w, rgb8("#241214"), aa(d - 1.0) * front)
        hs.put(w, rgb8("#d8b088"), aa(d - 0.5) * front)


def train(f, q0):
    """Engine and two cars, seen side on as they go round; behind the parcels they are hidden."""
    cars = []
    for i, dq in enumerate((0.0, -0.088)):
        x, y, z, a = track((q0 + dq) % 1.0)
        cars.append((z, i, x, y, a))
    for z, i, x, y, a in sorted(cars):
        if y < 692.4:
            continue
        k = 0.92 + 0.12 * z
        dirn = -1 if math.sin(a) * 0 + math.cos(a) < 0 else 1
        w = 0.45 + 0.55 * abs(math.cos(a))

        def P(u, v):
            return (x + u * k * dirn * w, y + v * k)
        if i == 0:
            f.blob([P(-6.4, -11.4), P(-0.6, -11.4), P(-0.6, -2), P(-6.4, -2)], RED, sharp=True, r=2, n=4, ink=0.9)
            f.blob([P(-7.4, -12.4), P(0.4, -12.4), P(0.4, -10.8), P(-7.4, -10.8)], GOLD, sharp=True, r=1, n=3, ink=0.8)
            f.oval(P(-3.5, -7.8), 1.5 * w * k, 1.5 * k, "#ffe890", ink=0.5)
            f.blob([P(-0.6, -8), P(7, -8), P(8, -5), P(7, -2), P(-0.6, -2)], GREEN, r=2.6, n=4, ink=0.9, sharp=True)
            f.blob([P(4, -12.4), P(7.4, -12.4), P(6.6, -8), P(4.8, -8)], BLACK, r=1.4, n=3, ink=0.7, sharp=True, bias=0.2)
            f.oval(P(1.6, -8.4), 1.3, 1.2, GOLD, r=1, n=2, ink=0.6)
            f.blob([P(7.4, -3), P(10.4, 0.6), P(7, 0.6)], GOLD, sharp=True, n=2, ink=0.7)
        else:
            c = BLUE
            f.blob([P(-5.6, -7), P(5.6, -7), P(5, -1.6), P(-5, -1.6)], c, sharp=True, r=2, n=4, ink=0.9)
            for u, cc in ((-2.4, RED), (2.2, GREEN)):
                f.blob([P(u - 1.9, -10.4), P(u + 1.9, -10.4), P(u + 1.9, -7), P(u - 1.9, -7)], cc, sharp=True, r=1.4, n=3, ink=0.7)
        for u in (-3.4, 3.4):
            f.oval(P(u, -0.6), 1.9 * k * (0.4 + 0.6 * w), 1.9 * k, ["#1c1014", "#6c5450", "#d8b8a0"], r=1.4, n=3, ink=0.6)


# ---------------------------------------------------------------------------------------------------- the loft's toys --
def teddy(f, x, y, k=1.0):
    def P(a, b):
        return (x + a * k, y + b * k)
    for sg in (-1, 1):
        f.oval(P(sg * 7, -25), 3.8 * k, 3.8 * k, BROWN[1:], r=3, n=4)
        f.oval(P(sg * 7, -24.6), 1.9 * k, 1.9 * k, "#e8b080", ink=0)
        f.limb([P(sg * 7, -13), P(sg * 11, -8)], 3.8 * k, 3.6 * k, BROWN[1:], r=3, n=4)
    f.oval(P(0, -8), 9 * k, 9 * k, BROWN[1:], r=6, n=5)
    f.oval(P(0, -7), 5.4 * k, 6 * k, "#e4b078", ink=0)
    for sg in (-1, 1):
        f.oval(P(sg * 8, -2.6), 4.6 * k, 4.2 * k, BROWN[1:], r=3.4, n=4)
        f.oval(P(sg * 8.6, -2.2), 2.3 * k, 2.2 * k, "#e4b078", ink=0)
    f.oval(P(0, -20), 9.2 * k, 8 * k, BROWN[1:], r=6, n=5)
    f.oval(P(0.4, -17), 4.4 * k, 3.6 * k, "#f0c898", ink=0)
    f.oval(P(0.4, -18.8), 1.7 * k, 1.2 * k, "#2a1010", ink=0)
    f.stroke([P(-1.8, -15.6), P(0.4, -14.6), P(2.6, -15.8)], 0.9, "#5a2818")
    for sg in (-1, 1):
        f.oval(P(sg * 3.9 + 0.3, -21.4), 1.2 * k, 1.5 * k, "#180a0c", ink=0)
        f.oval(P(sg * 3.9 - 0.1, -21.9), 0.5 * k, 0.5 * k, "#ffffff", ink=0)
    ribbon(f, P(0, -11.6)[0], P(0, -11.6)[1], 0.62 * k, RED)


def cracker(f, x, y):
    """The nutcracker, at attention."""
    for sg in (-1, 1):
        f.shape(lambda X, Y: F.box(X, Y, x + sg * 3 - 2.4, y - 12, x + sg * 3 + 2.4, y - 1, 1), (x - 6, y - 12, x + 6, y), BLUE, r=2, n=4, ink=0.8)
        f.oval((x + sg * 3.4, y - 1.4), 3.4, 2.0, BLACK, r=1.6, n=3, ink=0.8)
        f.limb([(x + sg * 7.0, y - 25), (x + sg * 8.4, y - 14)], 2.3, 2.1, RED, r=2, n=4, ink=0.8)
        f.oval((x + sg * 8.5, y - 12.4), 1.9, 1.9, WHITE, r=1.6, n=2, ink=0.7)
    b = f.shape(lambda X, Y: F.box(X, Y, x - 6.2, y - 28, x + 6.2, y - 11, 2), (x - 7, y - 28, x + 7, y - 11), RED, r=5, n=5)
    for q in (-24, -20):
        f.stroke([(x - 4, y + q), (x + 4, y + q)], 1.4, "#ffd050", into=b)
    f.stroke([(x - 6, y - 14.6), (x + 6, y - 14.6)], 2.2, "#ffe8d0", into=b)
    for sg in (-1, 1):
        f.oval((x + sg * 6.8, y - 27), 2.8, 1.8, GOLD, r=1.4, n=3, ink=0.7)
    f.shape(lambda X, Y: F.box(X, Y, x - 5, y - 39, x + 5, y - 28, 2), (x - 5, y - 39, x + 5, y - 28), SKIN, r=4, n=4)
    f.blob([(x - 5.4, y - 33), (x + 5.4, y - 33), (x + 4, y - 26), (x, y - 23.4), (x - 4, y - 26)], WHITE, r=3, n=4, ink=0.7)
    f.shape(lambda X, Y: F.box(X, Y, x - 2.6, y - 32, x + 2.6, y - 29.6, 0.4), (x - 3, y - 32, x + 3, y - 29), "#fffaf0", ink=0.7, line="#701018")
    f.stroke([(x - 4.4, y - 33.2), (x, y - 34), (x + 4.4, y - 33.2)], 1.3, "#30181c")
    for sg in (-1, 1):
        f.oval((x + sg * 2.4, y - 36), 1.1, 1.3, "#101840", ink=0)
    f.blob([(x - 6, y - 38.4), (x - 6.4, y - 47), (x - 4, y - 50), (x + 4, y - 50), (x + 6.4, y - 47), (x + 6, y - 38.4)], BLACK, r=4, n=4, k=5)
    f.stroke([(x - 5.4, y - 39.4), (x + 5.4, y - 39.4)], 2.0, "#e8b030")
    f.oval((x, y - 44), 1.8, 2.0, GOLD, r=1.4, n=3, ink=0.6)


def horse(f, x, y):
    """The rocking horse: dapple grey, red saddle, a mane of wool."""
    def P(a, b):
        return (x + a, y + b)
    G = ["#5c5468", "#948c9c", "#c8c4c4", "#f0ece0", "#ffffff"]
    f.limb([P(-25, -7), P(-12, -1.4), P(2, 0), P(16, -1.6), P(27, -8)], 2.3, 2.3, RED, r=2, n=4)
    for a, b in ((-12, -4), (-7, -4), (12, -4), (17, -4)):
        s = -1 if a < 0 else 1
        f.limb([P(a * 0.8 - s, -18), P(a, -10), P(a + s * 3, -2)], 3.2, 2.0, G, r=2.4, n=4, bias=-0.12 if a in (-7, 12) else 0)
        f.oval(P(a + s * 3, -2.4), 2.2, 1.8, BLACK, ink=0.7, r=1.4, n=2)
    f.blob([P(20, -27), P(27, -30), P(30, -22), P(27, -12), P(23, -10), P(23, -18)], ["#8c4c1c", "#d08c38", "#f8d080"], r=3, n=3)
    b = f.blob([P(-16, -20), P(-12, -28), P(0, -29), P(14, -30), P(21, -25), P(19, -16), P(8, -14), P(-8, -14)], G, r=7, n=5)
    f.blob([P(-15, -20), P(-19, -34), P(-22, -42), P(-31, -36), P(-33, -39), P(-30, -45), P(-20, -51), P(-12, -49), P(-7, -40), P(-3, -29), P(-8, -20)], G, r=6, n=5)
    f.blob([P(-13, -20), P(-8, -27), P(-2, -26), P(-6, -18)], G, r=5, n=4, ink=0)
    for q in ((6, -20), (12, -24), (15, -18), (8, -26), (2, -18)):
        f.oval(P(*q), 1.6, 1.3, "#a49cac", ink=0, into=b)
    f.blob([P(-16, -52), P(-10, -53), P(-5, -45), P(-1, -36), P(0, -29), P(-5, -30), P(-8, -38), P(-12, -45)], ["#8c4c1c", "#d08c38", "#f8d080"], r=3, n=4)
    f.blob([P(-17, -50), P(-16, -56), P(-12, -51)], G, r=2, n=3, sharp=True)
    f.oval(P(-22, -43), 1.6, 1.9, "#181018", ink=0)
    f.oval(P(-22.5, -43.7), 0.6, 0.6, "#ffffff", ink=0)
    f.stroke([P(-32, -37.4), P(-28.6, -37.2)], 0.9, "#6c4850")
    f.stroke([P(-28, -45.4), P(-26, -36.8)], 1.7, "#c42026")
    f.stroke([P(-27, -40), P(-16, -36), P(-6, -31)], 1.5, "#c42026")
    f.blob([P(-4, -31), P(8, -32), P(10, -28), P(8, -18), P(0, -18), P(-3, -26)], RED, r=4, n=4)
    f.blob([P(-3, -32), P(3, -31), P(9, -34), P(11, -31), P(4, -28), P(-3, -29)], BROWN, r=2, n=4, ink=0.8)
    f.stroke([P(3, -18), P(3, -13)], 1.2, "#e8b040")
    f.stroke([P(-1, -20.4), P(8, -20.4)], 1.3, "#ffd050")


def drum(f, x, y):
    b = f.shape(lambda X, Y: F.box(X, Y, x - 10, y - 14, x + 10, y, 2.6), (x - 10, y - 14, x + 10, y), RED, r=8, n=5)
    for k in range(-2, 3):
        f.stroke([(x + k * 5 - 2.5, y - 13), (x + k * 5, y - 1), (x + k * 5 + 2.5, y - 13)], 1.0, "#ffe8c0", into=b, k=1)
    f.oval((x, y - 14), 10.6, 3.2, CREAM, r=2.4, n=4)
    f.limb([(x - 10, y - 1), (x, y + 0.8), (x + 10, y - 1)], 1.4, 1.4, GOLD, r=1.3, n=4, ink=0.7)
    f.stroke([(x - 7, y - 19), (x + 5, y - 13.6)], 1.8, "#d89850")
    f.stroke([(x + 8, y - 20), (x - 2, y - 14)], 1.8, "#b87030")


def bench(hs):
    def back(f):
        # what is under it, in its shade
        drum(f, 101, 455)
        f.oval((122, 446), 8.6, 8.6, BLUE, r=8, n=5)
        o = f.last
        f.blob([(113, 443), (131, 441), (131, 447), (113, 449.6)], "#ffd450", sharp=True, ink=0, into=o)
        f.oval((119, 441), 2.0, 1.8, "#ffffff", ink=0)
        # a crate of blocks
        f.shape(lambda X, Y: F.box(X, Y, 136, 440, 163, 456, 0.6), (136, 440, 163, 456), HONEY, tone=lambda X, Y, d: 0.45 - 0.5 * (np.mod(Y - 440, 5.4) < 0.9) + 0.2 * (F.grain(X, Y, 3) - 0.5), n=5)
        for x, y, c, tt in ((141, 436, RED, 8), (150, 437, GREEN, -10), (158, 436, GOLD, 12), (146, 430, BLUE, 20)):
            f.shape(lambda X, Y: F.box(*F.turned(X, Y, (x, y), tt), x - 4, y - 4, x + 4, y + 4, 0.8), (x - 6, y - 6, x + 6, y + 6), c, r=2.6, n=4, ink=0.8)
    hs.fig(70, 420, 182, 462, back, shadow=(0, 3, 0.4))
    w = hs.s.win(74, 418, 182, 460)
    X, Y = hs.s.grid(w)
    hs.s.shade(w, 0.42 * smooth(446, 422, Y) * smooth(76, 84, X) * smooth(178, 170, X))

    def front(f):
        for x in (81, 170):
            f.shape(lambda X, Y: F.box(X, Y, x - 4, 422, x + 4, 460, 0.8), (x - 4, 422, x + 4, 460), LOG, tone=lambda X, Y, d: 0.52 + 0.3 * (F.grain(Y, X, 5) - 0.5) + 0.05 * (x - X), n=5)
        f.shape(lambda X, Y: F.box(X, Y, 80, 446, 171, 450.5, 0.6), (80, 446, 171, 451), LOG, tone=lambda X, Y, d: 0.40 + 0.3 * (F.grain(X, Y, 9) - 0.5), n=5)
        f.shape(lambda X, Y: F.box(X, Y, 72, 415, 180, 423.5, 1.2), (72, 415, 180, 424), HONEY, tone=lambda X, Y, d: 0.50 + 0.30 * (Y < 418.6) + 0.28 * (F.grain(X, Y, 13) - 0.5) - 0.3 * (np.abs(Y - 418.6) < 0.5), n=6)
    hs.fig(66, 408, 186, 462, front)


def benchtop(f):
    teddy(f, 90, 417.6, 0.92)
    # a pot of paint and its brush, by the box
    f.stroke([(108.4, 404), (112, 393)], 1.8, "#c88038")
    f.oval((112.4, 392), 1.6, 2.4, "#e83828", ink=0.6, turn=20)
    f.shape(lambda X, Y: F.box(X, Y, 104, 407, 111.6, 417.4, 1), (104, 407, 112, 418), ["#5a4a50", "#a89c98", "#e8e0d4"], r=3, n=4)
    f.oval((107.8, 407), 3.9, 1.5, "#e83828", ink=0.7)
    f.stroke([(105.6, 407), (105.8, 411.6)], 1.4, "#e83828")


def parcels(hs):
    def draw(f):
        gift(f, 190, 438, 226, 459, RED, GOLD, bow=False, vert=0.45)
        gift(f, 178, 446, 196, 459.6, GREEN, CREAM, dep=3.4, vert=0.5)
    hs.fig(170, 424, 234, 462, draw, shadow=(0, 2, 0.4))


def lantern(hs):
    x, y = 128.0, 332.0

    def draw(f):
        f.stroke([(x, 308), (x, y - 11)], 2.2, INK)
        f.stroke([(x, 308), (x, y - 11)], 0.9, "#c89850")
        f.blob([(x - 7.6, y - 5), (x - 4, y - 10.6), (x + 4, y - 10.6), (x + 7.6, y - 5)], ["#5c2810", "#a85820", "#e09840"], sharp=True, n=4, r=3)
        f.blob([(x - 6.4, y - 5), (x + 6.4, y - 5), (x + 5.4, y + 8), (x - 5.4, y + 8)], ["#f8b040", "#ffe490", "#fffce0"], n=3, sharp=True, tone=lambda X, Y, d: 1.1 - np.hypot(X - x, (Y - y - 3) * 0.8) / 9)
        for a in (-2.6, 2.6):
            f.stroke([(x + a, y - 4.6), (x + a * 0.9, y + 8)], 1.0, "#6a2c10")
        f.blob([(x - 7, y + 8), (x + 7, y + 8), (x + 5, y + 11.4), (x - 5, y + 11.4)], ["#5c2810", "#a85820", "#e09840"], sharp=True, n=4, r=2)
    hs.fig(112, 302, 144, 348, draw, em=1)


# ------------------------------------------------------------------------------------------------------- the clips --
def posed(s, name, win, draw, poses, seqs, hold=None, free=None, lt=(-0.55, -0.7), k=0.62, dither=0.0, cut=None, at=None):
    """A clip whose pose is a figure: draw(f, pose) on a Fig, then the light of its place. cut(X, Y): where it may show."""
    q = s.small(win)
    at = at or ((q[1].start + q[1].stop) / 2, (q[0].start + q[0].stop) * 0.6)

    def fn(X, Y, i):
        s.now = at
        if poses[i] is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        f = Fig(X, Y, light=lt)
        draw(f, poses[i])
        rgb, al = f.done()
        if cut is not None:
            al = al * cut(X, Y)
        return lit(rgb, at, k), al
    s.clip(name, win, fn, len(poses), seqs, hold, free=free, dither=dither)


def clip_team(s):
    """Three deer, each with ideas of its own. A pose is what each is doing."""
    a = dict(at=(34, 212), k=0.98, cols=DEER[0], head=(-9, -58), coll=RED, horn=0.80, red=1)
    b = dict(at=(53, 208), k=0.93, cols=DEER[2], head=(10, -50), tilt=-8, coll=BLUE, horn=0.85)
    c = dict(at=(70, 205), k=1.0, cols=DEER[1], head=(0, -77), tilt=4, coll=GREEN, horn=1.12)
    P = [((), (), ()), (("ear",), (), ()), ((), ("blink",), ()), ((), (), ("blink", "ear")), (("blink",), (), ()), ((), ("chew",), ()), (("lift",), (), ("ear",)), (("lift", "blink"), (), ("ear",))]

    def draw(f, p):
        f.stroke([(40, 176), (74, 184), (104, 180)], 1.2, "#7a1c1c")                            # reins to the sleigh
        for base, what in ((c, p[2]), (b, p[1]), (a, p[0])):
            q = dict(base)
            for w in what:
                if w == "ear":
                    q["ear"] = 4.0
                elif w == "blink":
                    q["blink"] = True
                elif w == "chew":
                    q["mouth"] = 2.4
                    q["blink"] = True
                elif w == "lift":
                    q["head"] = (-8, -61)
                    q["tilt"] = 8
            deer(f, **q)
        f.stroke([(60, 187), (82, 190), (106, 184)], 1.6, "#a01c20")
    idle = [(0, 1500), (1, 130), (0, 90), (1, 130), (0, 900), (2, 160), (0, 700), (3, 170), (0, 900), (5, 220), (2, 160), (5, 220), (0, 900), (4, 180), (0, 1300), (3, 140), (0, 1000), (1, 200), (0, 200), (5, 200), (0, 300)]
    look = [(0, 160), (6, 900), (7, 170), (6, 1500), (7, 160), (6, 900), (0, 100)]
    posed(s, "team", s.win(0, 84, 136, 220), draw, P, dict(idle=idle, look=look), "idle", lt=(-0.35, -0.9), k=0.55)


def scroll(f, P):
    """The list, in his far hand; it curls at its foot."""
    o = f.blob([P(10, -50), P(27, -52), P(26, -36), P(28, -20), P(24, -13), P(12, -13), P(9, -22), P(11, -36)], CREAM, r=5, n=4, k=4, bias=0.1)
    for i, w in enumerate((11, 8, 10, 6, 9, 7)):
        f.stroke([P(13, -45 + 4.8 * i), P(13 + w, -45.4 + 4.8 * i)], 1.1, "#a05c48", into=o)
    f.limb([P(10, -50), P(27, -52)], 2.0, 2.0, CREAM, r=2, n=4)
    f.limb([P(12, -13), P(24, -13)], 1.8, 1.8, CREAM, r=2, n=4, bias=-0.1)


def clip_roofsanta(s):
    """He reads the list, laughs, and is gone from beside the sleigh and into the chimney's mouth, and the snow on its rim goes down before him."""
    st = dict(at=(207, 206), k=0.94, face=2.6, body=0.5, feet=((-10, 0), (8, -1)), hold=scroll, elbow=((-29, -39), (22, -38)))
    rd = dict(hands=((-18, -30), (19, -51)), grip=(35, 0), **st)
    wv = dict(hands=((-30, -70), (19, -51)), grip=(-95, 0), eyes="smile", mouth="laugh", **{**st, "elbow": ((-26, -48), (22, -38))})
    sh = dict(at=(270, 186), k=0.88, arms="back", feet=((-7, 0), (7, 0)), hat=(12, 0))
    up = dict(hands=((-24, -80), (24, -80)), grip=(-110, -70), **sh)
    P = [dict(look=(1.2, 0.8), eyes="open", **rd),
         dict(eyes="shut", **rd),
         dict(look=(-0.6, 0.2), eyes="open", mouth="grin", **rd),
         wv,
         None,
         dict(eyes="wide", look=(0, 1.2), mouth="o", lump=((252, 204, 4.0), (286, 200, 3.4)), **up),
         dict(eyes="open", look=(1.0, 1.4), mouth="o", **up),
         dict(eyes="smile", mouth="grin", **up)]

    def draw(f, p):
        p = dict(p)
        lump = p.pop("lump", ())
        santa(f, **p)
        for x, y, r in lump:
            f.blob([(x + r * (1 + 0.16 * (i % 2)) * math.cos(i * TAU / 7), y + r * (1 + 0.16 * (i % 2)) * math.sin(i * TAU / 7)) for i in range(7)], SNOW, r=r * 0.8, n=4, lt=(-0.6, -0.7), ink=0.7, line="#28305c")
    read = [(0, 1400), (1, 130), (0, 1300), (2, 800), (0, 900), (1, 120), (0, 1500)]
    leave = [(0, 200), (2, 500), (3, 900), (2, 200), (3, 500), (2, 300), (0, 200), (4, 90)]
    posed(s, "roofsanta", s.win(168, 14, 304, 207.6), draw, P, dict(read=read, leave=leave, mouth=[(5, 700), (6, 1500)], rim=[(6, 100)], down=[(7, 1100), (6, 500), (4, 60)], gone=[(4, 100)]), "read", lt=(-0.6, -0.75), k=0.55)


def ledge(Y):
    return 7.0 * np.exp(-((Y - 398) / 6.5) ** 4)


def clip_flue(s):
    U = dict(k=0.90, at=(270, 410), arms="back", hat=(2, 0), hands=((-19, -86), (19, -86)), grip=(-90, -90), feet=((-9, 0), (7, 1)))
    fall = {**U, "hat": (0, -6), "hands": ((-18, -90), (18, -90)), "feet": ((-7, 0), (7, 0))}
    P = [None,
         dict(eyes="open", look=(0, 1.4), mouth="o", **U),
         dict(eyes="squeeze", mouth="o", brow=-1, **{**U, "feet": ((-14, -4), (12, -3))}),
         dict(eyes="open", look=(-1.4, 0.6), mouth="smile", **U),
         dict(eyes="smile", mouth="laugh", **{**U, "feet": ((-13, -3), (7, 1))}),
         dict(eyes="wide", look=(0, 1.2), mouth="o", **{**fall, "at": (270, 296)}),
         dict(eyes="wide", look=(0, 1.2), mouth="o", **{**fall, "at": (270, 356)}),
         dict(eyes="wide", look=(0, 1.2), mouth="grin", **{**fall, "at": (270, 486)})]
    come = [(0, 620), (5, 380), (6, 360), (2, 420), (1, 700)]
    stuck = [(1, 700), (2, 170), (1, 150), (2, 170), (1, 150), (2, 170), (1, 700)]
    posed(s, "flue", s.win(243, 208, 298, 516), lambda f, p: santa(f, **p), P,
          dict(come=come, stuck=stuck, see=[(1, 100), (3, 1100), (1, 100)], poked=[(1, 60), (4, 180), (1, 120), (4, 180), (1, 60)], pop=[(1, 60), (4, 500), (1, 60), (7, 380), (0, 60)]), None, lt=(-0.5, -0.5), k=0.12, at=(262, 380),
          cut=lambda X, Y: np.where((np.abs(Y - 398) < 9) & (np.abs(X - 270) > 25.5 - ledge(Y)), 0, 1) * (X > np.where(np.abs(Y - 382) < 9, 251.0, FX0 - 0.5)) * (X < FX1 + 0.5))


def broom(f, a, b):
    """A besom from its handle's end a to its twigs at b."""
    f.stroke([a, b], 3.6, INK)
    f.stroke([a, b], 2.0, "#c8843c")
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L

    def Q(u, v):
        return (b[0] + ux * u - uy * v, b[1] + uy * u + ux * v)
    f.blob([Q(-3, -2.4), Q(4, -5.0), Q(14, -8.4), Q(15.4, -3), Q(14.4, 0), Q(16, 3), Q(14, 8.4), Q(4, 5.0), Q(-3, 2.4)], ["#5a2c0c", "#a8641c", "#e0a040", "#fcd888"], r=4, n=4, k=3)
    for v in (-4, -1, 2, 5):
        f.stroke([Q(3, v * 0.6), Q(13, v * 1.2)], 0.9, "#7c4414")
    f.stroke([Q(1.2, -4), Q(1.2, 4)], 1.8, "#d02428")


def clip_elves(s):
    def box(f, bow):
        gift(f, 113, 401, 139, 417, BLUE, GOLD, dep=4.5, bow=False, spots="#e0ecff")
        if bow == 1:
            f.stroke([(118, 398), (123, 396), (126.6, 397)], 2.2, "#ffd050")
            f.stroke([(128, 397), (133, 395), (138, 398)], 2.2, "#ffd050")
        elif bow == 2:
            ribbon(f, 127.6, 398, 0.8, GOLD)
        elif bow == 3:
            ribbon(f, 127.6, 397.4, 1.25, GOLD)

    # she bends to her work, a shoulder down, her head on one side: never square to us
    A = dict(at=(126, 428), legs=False, front=False, hip=2.0, lean=-4, tilt=9, neck=1.5, face=2.2)
    PA = [dict(hands=((-8, -30), (7, -33)), grip=(20, 150), eyes="down", look=(0.4, 0), mouth="tongue", bow=1),
          dict(hands=((-17, -34), (14, -33)), grip=(0, 170), eyes="down", mouth="tongue", bow=2),
          dict(hands=((-17, -31), (13, -31)), grip=(40, 150), eyes="smile", mouth="grin", bow=3),
          dict(hands=((-17, -31), (13, -31)), grip=(40, 150), eyes="open", look=(1.0, -1.0), mouth="o", brow=1, bow=3),
          dict(hands=((-17, -31), (13, -31)), grip=(40, 150), eyes="shut", mouth="smile", bow=3),
          dict(hands=((-20, -50), (13, -31)), grip=(-100, 150), eyes="smile", mouth="grin", bow=3)]

    def drawA(f, p):
        p = dict(p)
        bow = p.pop("bow")
        elf(f, **{**A, **p})
        f.al[f.Y > 415.5] = 0
        box(f, bow)
        for (x, y), g in zip(p["hands"], p["grip"]):                                              # her hands come round the parcel
            if y < -37:
                continue
            x, y = rot((x, y), (0, 0), p.get("lean", 0))
            a = math.radians(g)
            f.oval((126 + x + 3 * math.cos(a) + 1.6, 428 + y + 3 * math.sin(a)), 3.0, 2.7, SKIN, turn=g, r=2.4, n=4, ink=0.9, bias=0.1)
    fe = np.ones((s.h, 320), bool)
    fe[:, 153:] = False
    fe = np.ones((s.h, 320), bool)
    fe[:, 153:] = False
    tie = [(0, 700), (1, 450), (0, 300), (1, 300), (0, 500), (1, 700), (0, 100)]
    posed(s, "elfa", s.win(94, 352, 154, 418), drawA, PA,
          dict(tie=tie, done=[(0, 60), (1, 300), (2, 1400)], hear=[(2, 60), (3, 1400), (2, 100)], watch=[(2, 1300), (4, 130), (2, 900), (3, 500), (2, 60)], cheer=[(2, 170), (5, 200), (2, 30)]), "tie", lt=(-0.5, -0.8), k=0.45, free=fe)

    def drawJ(f, u):
        x, y = 165.0, 417.6
        up = [0, 27, 24][u]
        if up > 5:
            sway = [0, 2, -3][u]
            c = (x + sway, y - 17 - up)
            for k in range(int(up / 3.4)):                                                        # the spring
                yy = y - 15 - k * 3.4
                xx = x + sway * k / 8.0
                f.stroke([(xx - 4, yy), (xx + 4, yy - 1.7)], 2.4, INK)
                f.stroke([(xx - 4, yy), (xx + 4, yy - 1.7)], 1.2, "#d8d0d0")
            for sg in (-1, 1):
                f.limb([(c[0] + sg * 4, c[1] + 8), (c[0] + sg * 10, c[1] + 5 + 3 * u)], 2.4, 2.0, GOLD if sg < 0 else GREEN, r=2, n=4, ink=0.8)
                f.oval((c[0] + sg * 11, c[1] + 4 + 3 * u), 2.0, 2.0, WHITE, ink=0.7, r=1.6, n=3)
            f.blob([(c[0] - 6, c[1] + 7), (c[0] + 6, c[1] + 7), (c[0] + 5, c[1] + 15), (c[0] - 5, c[1] + 15)], RED, r=3, n=4)
            for a in range(5):
                f.blob([(c[0] + (a - 2) * 3.6 - 2.4, c[1] + 6), (c[0] + (a - 2) * 3.6 + 2.4, c[1] + 6), (c[0] + (a - 2) * 4.2, c[1] + 11)], (GOLD, GREEN)[a % 2], sharp=True, ink=0.6, r=2, n=3)
            f.oval(c, 7.4, 7.4, CREAM, r=5, n=5)
            for sg in (-1, 1):
                f.oval((c[0] + sg * 2.8, c[1] - 1), 1.1, 1.7, "#101828", ink=0)
                f.oval((c[0] + sg * 5, c[1] + 2), 1.6, 1.4, "#f0705c", ink=0)
                f.blob([(c[0], c[1] - 5), (c[0] + sg * 8, c[1] - 4), (c[0] + sg * 11.4, c[1] - 9), (c[0] + sg * 8, c[1] - 11), (c[0] + sg * 2, c[1] - 10)], (GREEN, RED)[sg > 0], r=3, n=4)
                f.oval((c[0] + sg * 11.6, c[1] - 8.6), 1.8, 1.8, GOLD, r=1.4, n=3, ink=0.7)
            f.oval((c[0], c[1] + 1), 1.7, 1.6, "#e02828", ink=0)
            f.stroke([(c[0] - 3.4, c[1] + 3.2), (c[0], c[1] + 5), (c[0] + 3.4, c[1] + 3.2)], 1.3, "#8c1c28")
            f.blob([(x - 9, y - 14), (x + 9, y - 14), (x + 13, y - 22), (x - 4, y - 23)], RED, sharp=True, n=4, bias=-0.15)
        o = f.shape(lambda X, Y: F.box(X, Y, x - 9, y - 15, x + 9, y, 1), (x - 9, y - 15, x + 9, y), RED, r=3, n=5)
        f.shape(lambda X, Y: F.box(X, Y, x - 6, y - 12, x + 6, y - 3, 0.6), (x - 6, y - 12, x + 6, y - 3), GOLD, r=3, n=4, ink=0, into=o)
        f.blob([(x + (3.8 if i % 2 == 0 else 1.7) * math.sin(i * math.pi / 5), y - 7.4 - (3.8 if i % 2 == 0 else 1.7) * math.cos(i * math.pi / 5)) for i in range(10)], "#c02028", sharp=True, ink=0)
        if up <= 5:
            f.shape(lambda X, Y: F.box(X, Y, x - 10, y - 18 - up * 0.5, x + 10, y - 14 - up * 0.5, 1), (x - 10, y - 21, x + 10, y - 14), RED, r=2, n=4, bias=0.12)
        f.stroke([(x + 9.6, y - 7), (x + 13, y - 7), (x + 13, y - 10.4)], 1.4, "#e8b040")
    fr = np.ones((s.h, 320), bool)
    fr[:, :153] = False
    fb = np.ones((s.h, 320), bool)
    fb[:, :182] = False
    posed(s, "jack", s.win(150, 352, 182, 418), drawJ, [0, 1, 2], dict(up=[(1, 160), (2, 160), (1, 160), (2, 160), (1, 900), (2, 200), (1, 300)]), None, lt=(-0.4, -0.8), k=0.6, free=fr)

    AT = (206.0, 437.0)
    old = ("#7c7c94", "#c4c4d0", "#f8f4ec")
    up = ((221, 382), (223, 423))                                                             # the broom on its twigs
    aim, in_ = ((229, 392), (192, 421)), ((248, 381), (206, 412))
    # he hangs on his broom: weight on the right leg, the left crossed behind it on its toe
    rest = dict(b=up, hands=((11, -36), (13, -29)), grip=(0, 20), hip=4.0, feet=((-1, -1.5), (5, 0)), lean=5, neck=2)
    PB = [dict(eyes="shut", mouth="smile", face=2.6, tilt=14, **rest),
          dict(eyes="shut", mouth="o", face=2.6, tilt=14, **rest),
          dict(eyes="wide", mouth="o", face=3.2, tilt=4, look=(1.0, -0.8), brow=2, **rest),
          dict(eyes="open", mouth="tongue", face=3.2, tilt=4, look=(1.2, -0.8), **{**rest, "b": aim, "hands": ((-6, -22), (11, -35)), "grip": (-40, -40)}),
          dict(eyes="open", mouth="tongue", face=3.2, tilt=4, look=(1.2, -0.8), **{**rest, "b": in_, "hands": ((6, -25), (24, -40)), "grip": (-40, -40)}),
          dict(eyes="smile", mouth="grin", face=3.2, tilt=4, **rest)]

    def drawB(f, p):
        p = dict(p)
        a, b = p.pop("b")
        elf(f, AT, suit=RED, trim_=GREEN, hair=old, hold=lambda ff, P: broom(ff, a, b), **{"hat": (-12, 3), **p})
    posed(s, "elfb", s.win(168, 354, 251, 440), drawB, PB,
          dict(doze=[(0, 900), (1, 1100), (0, 60)], wake=[(0, 60), (2, 1300)], see=[(2, 1100)], aim=[(2, 200), (3, 700)], poke=[(2, 30), (3, 60), (4, 170), (3, 170), (4, 170), (3, 200), (4, 170), (3, 170), (4, 300), (3, 150), (2, 60)], laugh=[(2, 200), (5, 1800), (2, 100)]), "doze", lt=(-0.6, -0.8), k=0.5, free=fb, at=(176, 372))


def clip_mrs(s):
    """0 is home, the chair upright; 1-3 rock it. Whatever else she does begins and ends at home, with the chair still, so that only
    her head and her arms are drawn again."""
    P = [dict(rock=a, eyes="open", look=(1.0, 0.9)) for a in (1, -1, -3, 3)]
    P += [dict(rock=1, **q) for q in (dict(eyes="shut"),                                                                                                   # 4 a blink
          dict(eyes="shut", arm="blow", mouth="blow"), dict(eyes="shut", arm="sip", mouth="blow"),                              # 5-6 cocoa
          dict(eyes="open", look=(0.3, -1.8), mouth="o", brow=1.5),                                                             # 7 the roof!
          dict(eyes="open", look=(1.3, 0.8), mouth="o", brow=1.5), dict(eyes="smile", mouth="grin"),                            # 8-9 well!
          dict(eyes="open", look=(1.3, 0.2), arm=(167, 634)), dict(eyes="smile", mouth="grin", arm=(167, 634)),                 # 10-11 for you
          dict(eyes="smile", mouth="smile", cup=False, arm=(151, 647)),
                                      dict(eyes="smile", mouth="smile", cup=False, arm=(169, 640), tilt=5))]                                                         # 12-13 with empty hands; on his arm

    def fn(X, Y, i):
        s.now = (150.0, 640.0)
        rgb, al = mrs(X, Y, **P[i])
        return lit(rgb, s.now, 0.42), al

    sway = [(0, 170), (1, 170), (2, 320), (1, 170), (0, 170), (3, 320)]
    seqs = dict(rock=sway * 2 + sway[:5] + [(0, 40), (4, 150), (0, 40), (3, 320), (0, 60)], sip=[(0, 200), (5, 800), (6, 1200), (5, 400), (9, 900), (0, 100)],
                hear=[(0, 100), (7, 2400), (0, 200)], wait=[(0, 60), (8, 1100), (0, 200)], see=[(0, 60), (8, 900), (9, 1400), (0, 200)],
                offer=[(0, 100), (10, 600), (11, 1500)], held=[(11, 150)], still=[(12, 200)], take=[(11, 900), (0, 60)], calm=[(0, 200)], touch=[(0, 100), (13, 3400), (0, 100)], glad=[(0, 100), (9, 1400), (0, 100)])
    free = np.ones((s.h, 320), bool)
    free[:, 183:] = False
    s.clip("mrs", s.win(74, 552, 193, 712), fn, len(P), seqs, "rock", free=free, dither=0.0)


def clip_room(s):
    # the hound
    up = dict(eyes="open", up=1.0, look=(0.3, -0.7), ear=0.6)
    sly = dict(eyes="open", look=(0.8, 0.5), ear=0.6)
    D = [dict(), dict(breath=0.9), dict(ear=3.0), dict(eyes="open", look=(0.4, -0.4)), dict(**up), dict(tail=1.0, **up), dict(tail=0.8),
         dict(**sly), dict(reach=20.0, **sly), dict(chew=1.4, gone=True, eyes="open", look=(0.6, -0.8)), dict(gone=True, eyes="open", look=(0.6, -0.8)), dict(gone=True), dict(gone=True, tail=0.8)]
    at = (223.0, 709.0)
    dw = s.win(183, 676, 306, 719)

    def drawD(f, p):
        p = dict(p)
        cookies(f, 292.0, 709.0, 0 if p.pop("gone", False) else 1)
        hound(f, at, **p)
    posed(s, "dog", dw, drawD, D,
          dict(sleep=[(0, 1300), (1, 1200), (0, 1300), (1, 1200), (0, 600), (2, 140), (0, 120), (2, 140), (0, 700), (1, 1200), (0, 100)], hear=[(0, 60), (3, 800), (4, 1600), (3, 400), (0, 100)], alert=[(0, 60), (3, 160), (4, 1500), (3, 60)],
               wag=[(3, 60)] + [(4, 130), (5, 130)] * 8 + [(4, 200), (3, 60)], nap=[(0, 700), (6, 180), (0, 180), (6, 180), (0, 900)],
               steal=[(0, 100), (3, 500), (7, 1100), (8, 500), (10, 200)] + [(9, 170), (10, 170)] * 6, full=[(11, 700), (12, 180), (11, 180), (12, 180), (11, 1500)]), "sleep", lt=(0.85, -0.35), k=0.6, at=(222, 700))
    X, Y = s.grid(dw)                                                                          # where the hound is, nobody else paints
    dog = np.zeros((s.h, 320), bool)
    for p in D:
        f = Fig(X, Y)
        drawD(f, p)
        dog[F.Scene.small(dw)] |= F.Scene.down(f.al) > 0.02

    def cloud(f, k, seed=1):
        """Soot, thrown up round him: one soft dark bank of puffs, its tops lit by the tree."""
        rng = np.random.default_rng(seed)
        puffs = []
        for i in range(17):
            u = (i / 16.0 - 0.5) * 2
            puffs.append((266 + 25 * u + rng.uniform(-2, 2), 684 - (6 + 26 * abs(u) ** 1.5) * rng.uniform(0.55, 1.0) * (0.6 + k), rng.uniform(6, 9)))
            puffs.append((266 + 27 * u, 688 - 7 * abs(u), 7.5))
        sl = f.box(236, 640, 300, 700)
        X, Y = f.X[sl], f.Y[sl]
        near, tone = np.full(X.shape, 9.0, np.float32), np.zeros(X.shape, np.float32)
        for x, y, q in puffs:
            d = np.hypot(X - x, (Y - y) * 1.1) / q
            m = d < near
            near, tone = np.where(m, d, near), np.where(m, 0.46 - 0.40 * (Y - y) / q - 0.22 * (X - x) / q - 0.25 * d * d, tone)
        f.lay(sl, ramp(["#120c0e", "#281c1e", "#40302f", "#5c4a46"], steps(tone, 4, 0.2)), aa((near - 1) * 7))

    def sooty(f, **p):
        """Santa in the hearth, his boots toward us."""
        q = dict(at=(266, 709), k=0.93, below=False, hands=((-24, -28), (24, -28)), grip=(100, 80), sooty=0.74, lean=0)
        q.update(p)
        santa(f, **q)
        for sg in (-1, 1):
            x, y = 266 + sg * 12.5, 687.0
            f.oval((x, y - 1), 7.4, 7.8, FUR[:4], r=3, n=3, bias=-0.45)
            f.oval((x + sg * 0.8, y), 6.6, 7.6, ["#120c10", "#2c2024", "#54403c", "#8c6c5c"], r=5, n=4, bias=0.1, turn=sg * 12)
            f.stroke([(x - 4, y + 2.4), (x + 4, y + 2.4)], 1.1, "#120c10")

    def cup(at, turn=0.0):
        return lambda f, P: mug(f, P(*at), 0.92, turn=turn)

    def onstool(f, **p):
        """Santa on the stool beside her, his knees toward us, his boots behind the hound: a big man, as tall sitting as she."""
        q = dict(at=(212, 692), k=1.12, below=False, face=-3, body=-0.5, grip=(60, 90), hands=((-17, -27), (17, -27)))
        q.update(p)
        for sg in (-1, 1):
            f.limb([(212 + sg * 13, 676), (212 + sg * 14, 700)], 8.4, 7.0, RED, r=6, n=5, bias=-0.10)
            f.blob([(212 + sg * 14 - 8, 694), (212 + sg * 14 + 8, 694), (212 + sg * 14 + 9, 706), (212 + sg * 14 - 9, 706)], BLACK, r=5, n=5)
        santa(f, **q)
        for sg in (-1, 1):                                                                     # his knees, over the coat's hem
            f.oval((212 + sg * 14, 678), 10.4, 8.6, RED, r=7, n=5, lt=(0.6, -0.7), bias=0.02)

    q = dict(hat=(-15, 4))
    M_ = dict(hands=((-12, -40), (17, -27)), grip=(10, 90), hold=cup((-2, -42)))
    SP = [None, ("cloud", dict(eyes="shut", mouth="smile", **q)), ("soot", dict(eyes="shut", mouth="smile", **q)), ("soot", dict(eyes="open", look=(0, 0.2), mouth="smile", **q)),
          ("soot", dict(eyes="open", look=(-1.5, 0.3), mouth="smile", **q)), ("soot", dict(eyes="squeeze", mouth="o", **q)),
          ("sit", dict(hands=((-19, -52), (17, -27)), grip=(180, 90), eyes="open", look=(-1.4, 0.2), mouth="grin")),                       # 6 his hand out
          ("sit", dict(eyes="open", look=(-1.4, 0.2), **M_)),                                                                             # 7 the mug
          ("sit", dict(eyes="shut", **{**M_, "hands": ((-13, -55), (17, -27)), "hold": cup((-3, -57), 8)})),                              # 8 cocoa
          ("sit", dict(eyes="open", look=(-1.4, 0.2))), ("sit", dict(eyes="shut")), ("sit", dict(eyes="smile", mouth="laugh")),           # 9-11
          ("sit", dict(eyes="smile", hands=((-17, -27), (9, -63)), grip=(60, 195), elbow=(None, (23, -46)))),                             # 12 a finger to his nose
          ("sit", dict(eyes="open", look=(1.5, 1.6), mouth="o")),                                                                         # 13 what is that dog doing?
          ("sit", dict(eyes="wink", look=(0.2, 0.2), mouth="grin"))]                                                                      # 14 between ourselves

    def fnS(X, Y, i):
        soot_ = SP[i] is not None and SP[i][0] != "sit"
        s.now = (262, 640, 1) if soot_ else (212.0, 645.0)
        if SP[i] is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        f = Fig(X, Y, light=(-0.6, -0.7) if soot_ else (0.8, -0.35))
        if soot_:
            sooty(f, **SP[i][1])
            if SP[i][0] == "cloud":
                cloud(f, 0.3, 5)
        else:
            onstool(f, **SP[i][1])
        rgb, al = f.done()
        if soot_:
            al = al * (X > 236)
        return lit(rgb, s.now, 0.16 if soot_ else 0.5), al
    fs = ~dog
    fs[:, :183] = False
    fs[int(694 / 1.2):, :236] = False
    s.clip("santa", s.win(183, 574, 312, 712), fnS, len(SP),
           dict(soot=[(0, 20), (1, 600), (2, 1000), (3, 1500), (2, 140), (3, 900), (4, 1700), (3, 500), (2, 130), (3, 700), (4, 2700), (3, 100), (5, 800), (1, 480), (0, 60)],     # all he does before he is clean, in one
                there=[(9, 200)], reach=[(6, 1100), (9, 40)], drink=[(9, 20), (7, 700), (8, 1500), (7, 700), (8, 1100), (7, 500), (9, 20)], nose=[(9, 300), (12, 1300), (9, 60)],
                stay=[(9, 1700), (10, 130), (9, 1500)], dog=[(9, 60), (13, 1300), (9, 200)], laugh=[(9, 60), (11, 1500), (9, 60)], wink=[(9, 100), (14, 1500), (9, 60)]), None, free=fs, dither=0.0)

    def pend(f, a):                                                                              # the clock's pendulum
        c = (196.0, 545.0)
        p = rot((c[0], c[1] + 24), c, a)
        f.stroke([c, p], 1.1, "#c89040")
        f.oval(p, 3.6, 3.6, GOLD, r=3, n=4, ink=0.9)
    posed(s, "clock", s.win(186, 546, 206, 576), pend, [0, -9, 9], dict(tick=[(0, 200), (1, 380), (0, 200), (2, 380)]), "tick")

    N = 14
    posed(s, "train", s.win(0, 676, 82, 720), lambda f, k: train(f, k / N), list(range(N)), dict(run=[(k, 160) for k in range(N)]), "run", lt=(0.6, -0.7), k=0.35, at=(42, 700))


# -------------------------------------------------------------------------------------------- colours that move --
def pnoise(X, Y, cx, cy, rows, seed=0):
    """Smooth noise that repeats every `rows` cells down."""
    x, y = X / cx, Y / cy
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    j0, j1 = np.mod(j, rows), np.mod(j + 1, rows)
    a, b, c, d = F.hash2(i, j0, seed), F.hash2(i + 1, j0, seed), F.hash2(i, j1, seed), F.hash2(i + 1, j1, seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def lerp3(c, f):
    return np.asarray(c, np.float32) * (1 - f) + f


FLAME = ["#8c1004", "#d83408", "#ff7a10", "#ffc030", "#fff0a0", "#fffce0"]


def runs(hs):
    s = hs.s

    def tagged(tag, fn):
        def g(X, Y, k):
            s.now = tag
            return fn(X, Y, k)
        return g
    # the fire: tongues that lean and part, noise rising through them
    NF = 16

    def fire(X, Y, k):
        q = k / NF
        n = 0.65 * pnoise(X, Y + 80.0 * q, 9.0, 80 / 6.0, 6, 3) + 0.35 * pnoise(X + 5, Y + 160 * q, 5.0, 8.0, 10, 9)
        u = X - 266 + 3.0 * np.sin(TAU * (q + (676 - Y) / 60.0)) * smooth(676, 630, Y)
        h = np.zeros(X.shape, np.float32) + 1e-3
        for c, w, a, ph in ((-16, 7, 38, 0.1), (-6, 7.5, 62, 0.45), (6, 8, 72, 0.8), (16, 6.5, 44, 0.3), (0, 24, 15, 0.0)):
            h = np.maximum(h, a * (0.82 + 0.20 * math.sin(TAU * (q * (2 if w < 8 else 1) + ph))) * np.exp(-np.abs((u - c) / w) ** 2.4))
        v = (679 - Y) / h
        b = 1.02 - v + 1.05 * (n - 0.5) * (0.35 + np.minimum(v, 2))
        return ramp(FLAME, steps(np.clip(b * 1.05, 0, 1), 6, 0.2)), aa(-(b - 0.10) * 12) * (Y < 681)

    def sparks(X, Y, k):
        al = np.zeros(X.shape, np.float32)
        for i in range(9):
            p = (k / NF + i * 0.377) % 1.0
            x = 270 + 13 * math.sin(i * 2.4) + 4 * math.sin(TAU * p + i)
            y = (640 if i % 2 else 600) - 95 * p
            al = np.maximum(al, aa(np.maximum(np.abs(X - x) - 0.55, np.abs(Y - y) - 0.6)) * (1 - p) ** 0.6)
        return rgb8("#ffb040"), al
    irr = [0, 1, 2, 3, 4, 5, 6, 7, 6, 7, 8, 9, 10, 11, 12, 13, 12, 13, 14, 15]
    s.animate("fire", s.win(236, 614, 297, 682), tagged("fire", fire), NF, 30, 75, zone="low", seq=irr, free=~hs.sock)
    s.animate("fire", s.win(247, 517, 293, 582), tagged("fire", sparks), NF, 30, 75, zone="low", seq=irr)

    def candle(c):
        def g(X, Y, k):
            a = k * TAU / NF
            x, y = c[0] + 0.5 * math.sin(a * 3), c[1] - 0.8 * math.sin(a * 2)
            d = F.poly(X, Y, [(x, y - 6.4 - math.sin(a * 5)), (x + 2.2, y - 0.4), (x + 1.2, y + 2.4), (x - 1.2, y + 2.4), (x - 2.2, y - 0.4)]) - 0.4
            return ramp(["#f07010", "#ffc838", "#fff8c0"], steps(np.clip(-d / 2.4, 0, 1), 3)), aa(d)
        return g
    for c in hs.candles:
        s.animate("candles", s.win(c[0] - 5, c[1] - 11, c[0] + 5, c[1] + 5), tagged("candle", candle(c)), NF, 5, 130, zone="low", over=True)

    # the lamps on the tree and along the beam: a run round, a run back, all together
    BULB = ["#ff3020", "#ffc020", "#30d050", "#40a0ff", "#ff60c0"]
    NL = 24

    def level(i, k):
        p = i % 3
        if k < 9:
            return 1.0 if k % 3 == p else 0.22
        if k < 18:
            return 1.0 if (17 - k) % 3 == p else 0.22
        return (1.0, 0.45, 1.0, 0.45, 1.0, 0.6)[k - 18]

    def bulb(x, y, i):
        col = rgb8(BULB[(i * 2 + i // 3) % 5])

        def g(X, Y, k):
            b = level(i, k)
            q = np.hypot(X - x, Y - y)
            core, halo = aa(q - 2.3), 0.55 * steps(np.clip(1 - q / 7.5, 0, 1), 3) * b
            c = np.where((q < 1.2)[..., None], lerp3(col, 0.8 * b), col * (0.25 + 0.75 * b))
            return np.where((core > 0.4)[..., None], c, col), np.maximum(core, halo)
        return g
    for x, y, i in hs.bulbs:
        z = "low" if y > 524 else None
        s.animate("lamps" if z else "garland", s.win(x - 8, y - 8, x + 8, y + 8), tagged("lamp", bulb(x, y, i)), NL, 18 if z else 9, 230, zone=z)

    # the night's snow
    e = F.Scene.down(hs.em) > 0.95
    X, Y = np.meshgrid(np.arange(320) + 0.5, (np.arange(s.h) + 0.5) * 1.2)
    top = e & (Y < 204) & (np.hypot(X - MOON[0], Y - MOON[1]) > 25)
    s.snow("snow", top, layers=((6, 1, 2, 0.6), (4, 2, 4, 0.95)), n=8, ms=95, zone="top", backs=4, seed=4, slant=-0.12)
    x0, y0, x1, y1 = hs.winbox
    s.snow("pane", e & (X > x0) & (X < x1) & (Y > y0) & (Y < y1), layers=((13, 1, 1, 0.6), (9, 1, 2, 1.0)), n=8, ms=105, zone="low", backs=1, seed=5, slant=-0.1, tol=0.2)
    s.snow("loftpane", e & (np.hypot(X - 40, Y - 372) < 13), layers=((22, 1, 1, 0.95),), n=8, ms=120, backs=1, seed=6, tol=0.2)

    # stars that twinkle
    rng = np.random.default_rng(12)
    NS = 12
    pts = [(rng.uniform(120, 312), rng.uniform(8, 100), i) for i in range(13)] + [(24, 20, 13), (112, 16, 14)]

    def star(x, y, i):
        x, y = int(x) + 0.5, (int(y / 1.2) + 0.5) * 1.2

        def g(X, Y, k):
            b = max(0.0, math.cos(TAU * (k / NS + (i % 4) / 4.0))) ** 2
            u, v = np.abs(X - x), np.abs(Y - y) / 1.2
            q = np.maximum(aa(np.maximum(u, v) - 0.5, 0.3), 0.75 * b * aa(np.minimum(np.maximum(u - 0.5, v - 1.6), np.maximum(u - 1.6, v - 0.5)), 0.3))
            return np.array([1, 0.98, 0.9], np.float32), q * (0.35 + 0.65 * b)
        return g
    for x, y, i in pts:
        s.animate("stars", s.win(x - 4, y - 4, x + 5, y + 5), tagged("star", star(x, y, i)), NS, 8, 190, zone="top")

    # smoke out of the flue, leaning with the wind; without a fire there is none
    NK = 16

    def smoke(X, Y, k):
        f = k / NK
        h = np.clip((127 - Y) / 84.0, 0, 1)                                              # one soft plume that sways and swells as it climbs
        xc = 270 + 12 * h * h + (1.0 + 6.0 * h) * np.sin(TAU * (1.5 * h - f))
        wd = 7.5 + 12.0 * h + (1.2 + 3.4 * h) * np.sin(TAU * (2.4 * h - f) + 1.0)
        q = np.abs(X - xc) / wd
        a = smooth(1.0, 0.25, q) * (0.66 * (1 - h) ** 1.1) * np.clip(h * 9 + 0.35, 0, 1) * (0.72 + 0.28 * np.sin(TAU * (2.4 * h - f)))
        return ramp(["#b4bcd4", "#e4e6ea"], np.clip(0.6 - (X - xc) / wd * 0.5, 0, 1)), a * (Y < 128)
    s.animate("smoke", s.win(236, 40, 320, 129), tagged("smoke", smoke), NK, 16, 120, zone="top")

    def nose(X, Y, k):                                                                              # a red nose
        q = np.hypot(X - 8, Y - 157.3)
        b = (0.15, 0.5, 1.0, 0.5)[k]
        return rgb8("#ff4030"), 0.55 * b * steps(np.clip(1 - q / 12.0, 0, 1), 4) * (q > 4.0)
    s.animate("nose", s.win(0, 142, 30, 174), tagged("nose", nose), 4, 3, 260, zone="top")

    def wick(X, Y, k):                                                                              # the lantern in the loft
        a = k * TAU / 8
        x, y = 128 + 0.7 * math.sin(a), 336.0
        d = F.poly(X, Y, [(x, y - 6 - math.sin(a * 3)), (130.6, y + 1), (129.2, y + 3.4), (126.8, y + 3.4), (125.4, y + 1)])
        return ramp(["#ff9820", "#ffd850", "#ffffe8"], steps(np.clip(-d / 2.4, 0, 1), 3)), aa(d)
    s.animate("wick", s.win(120, 324, 136, 342), tagged("wick", wick), 8, 5, 110)

    # his magic: it goes up the flue (the script runs it)
    spk = [(256, 524), (276, 530), (264, 540), (286, 544), (252, 548), (272, 554), (260, 564), (284, 566), (270, 576), (253, 576), (288, 526)]

    def magic(x, y, i):
        def g(X, Y, k):
            j = k - 1 - i % 3
            b = (0, 0.6, 1.0, 0.5, 0)[j] if 0 <= j < 5 else 0
            u, v = np.abs(X - x), np.abs(Y - y)
            d = np.minimum(np.maximum(u - 0.6, v - 5.4 * b), np.maximum(u - 5.0 * b, v - 0.7))
            return lerp3(rgb8("#ffe060"), 0.6 * b), aa(d) * (b > 0) * min(1, b + 0.3)
        return g
    for i, (x, y) in enumerate(spk):
        s.animate("magic", s.win(x - 7, y - 7, x + 7, y + 7), tagged("magic", magic(x, y, i)), 9, 5, 0, kind="state", zone="low", over=True)


# --------------------------------------------------------------------------------------------------------- the whole --
def relighter(hs):
    s = hs.s
    X, Y = s.grid()
    maps = {}
    base = np.maximum(light(X, Y), 0.05)
    e = hs.em[..., None]

    def relight(m, g, rgb, win):
        if (m == "base" and not g) or s.now in ("lamp", "candle", "star", "nose", "wick", "magic"):
            return rgb
        if (m, g) not in maps:
            maps[m, g] = (light(X, Y, m, g) / base) * (1 - e) + e
        r = maps[m, g][win]
        r = np.minimum(r, r[..., :1] * 1.25)                                   # (what the fire made orange does not turn green without it)
        if isinstance(s.now, tuple):
            r = r[0, 0] * 0 + figlight(s.now, m, g)
        if s.now == "smoke":
            return s.rgb[win] if m == "out" else rgb
        if s.now == "fire":
            if m != "out":
                return rgb
            o = np.clip(s.rgb[win] * r, 0, 1) * np.array([0.72, 0.72, 0.78], np.float32)
            o[..., 1] = np.minimum(o[..., 1], 0.66 * o[..., 0])
            return o + np.clip(rgb - s.rgb[win], 0, 1) * np.array([0.22, 0.05, 0.02], np.float32)          # embers
        o = np.clip(rgb * r, 0, 1)
        if m == "out" and s.now is None:                                          # stone that glared yellow in the fire's face is only stone
            o[..., 1] = np.where((rgb[..., 0] > 0.75) & (rgb[..., 2] < 0.75 * rgb[..., 0]), np.minimum(o[..., 1], 0.70 * o[..., 0]), o[..., 1])
        return o
    def figlight(at, m, g):
        if len(at) > 2 and m == "out":                                          # one who is only ever seen in this mood
            return np.float32([1.0, 0.97, 0.94]) * (1 + 0.1 * g)
        x, y = np.float32([[at[0]]]), np.float32([[at[1]]])
        return light(x, y, m, g)[0, 0] / np.maximum(light(x, y)[0, 0], 0.05)
    s.now = None
    s.relight = relight


def calm(s, tol=0.030):
    """The plate's colours, chosen so that they pack: a pixel keeps the colour of the one before it, or of the one above, when that is
    nearly as good as its own best. (Poses are not touched: they have to stay alike.)"""
    best = s.match

    def match(L, z, y0, x0, gain, flat=None):
        out = best(L, z, y0, x0, gain, flat)
        if flat is None:
            return out
        ids, cen = s.table[z]
        look = np.zeros((256, L.shape[-1]), np.float32)
        look[ids] = cen
        d = np.sqrt(((L - look[out]) ** 2).sum(-1))
        w = tol * (0.6 + np.clip(L[..., 0], 0.2, 0.9))
        yy, xx = np.mgrid[y0:y0 + L.shape[0], x0:x0 + L.shape[1]]
        w = np.where(yy < 204 / 1.2, 0.4 * w, w)                                 # (the sky and the snow are smooth: streaks would show)
        w = np.where(np.hypot(xx - MOON[0], yy * 1.2 - MOON[1]) < 60, 0, w)
        for x in range(1, L.shape[1]):
            c = out[:, x - 1]
            e = np.sqrt(((L[:, x] - look[c]) ** 2).sum(-1))
            m = e < d[:, x] + w[:, x]
            out[:, x] = np.where(m, c, out[:, x])
        for y in range(1, L.shape[0]):
            c = out[y - 1]
            e = np.sqrt(((L[y] - look[c]) ** 2).sum(-1))
            m = e < d[y] + 0.8 * w[y]
            out[y] = np.where(m, c, out[y])
        return out
    s.match = match


def paint(hs):
    night(hs)
    roofcut(hs)
    loft(hs)
    room(hs)
    walls(hs, 274)
    flue(hs)
    hole(hs)
    window(hs)
    rug(hs)
    fireplace(hs)
    mantel(hs)
    clock(hs)
    stool(hs)
    swag(hs)
    fir(hs)
    presents(hs)
    rails(hs)
    loftthings(hs)
    bench(hs)
    hs.fig(70, 380, 120, 420, benchtop, shadow=(2, 2, 0.4), light=(0.5, -0.8))
    hs.fig(12, 395, 74, 462, lambda f: horse(f, 44, 457), shadow=(-3, 3, 0.45), light=(0.6, -0.8))
    parcels(hs)
    lantern(hs)
    hs.fig(92, 140, 200, 212, lambda f: sleigh(f, 151, 207), shadow=(0, 1, 0.3))


def script():
    magic = [x for k in range(1, 9) for x in (("state", "magic", k), ("wait", 0.13))] + [("state", "magic", 0)]
    return [("wait", 6), ("play", "mrs", "sip"), ("wait", 8), ("sfx", "tick"), ("wait", 3),
            # something on the roof
            ("sfx", "bells"), ("play", "dog", "hear"), ("wait", 0.8), ("play", "mrs", "hear"), ("sfx", "hoof"), ("wait", 4.2), ("cam", 200, 5),
            # the last ribbon; Jack; bells again, and the old one goes back to sleep
            ("wait", 2.5), ("playw", "elfa", "done"), ("loop", "elfa", "watch"), ("wait", 0.6), ("sfx", "pop"), ("loop", "jack", "up"), ("wait", 0.3), ("play", "elfa", "hear"), ("playw", "elfb", "wake"), ("loop", "elfb", "see"), ("wait", 1.2),
            ("sfx", "bells"), ("wait", 1.5), ("loop", "jack", None), ("loop", "elfb", "doze"), ("cam", 0, 5),
            # Santa and his team
            ("wait", 6), ("sfx", "bells"), ("wait", 1), ("sfx", "hoho"), ("loop", "roofsanta", "gone"), ("playw", "roofsanta", "leave"),
            ("loop", "roofsanta", "rim"), ("play", "roofsanta", "mouth"), ("loop", "team", "look"), ("sfx", "poof"), ("wait", 0.6), ("mood", "out", 1.2), ("wait", 1.8), ("loop", "roofsanta", "gone"), ("sfx", "hoho"), ("playw", "roofsanta", "down"),
            ("sfx", "whoosh"), ("loop", "elfa", "watch"), ("pan", 200, 2.6), ("loop", "flue", "stuck"), ("play", "flue", "come"), ("wait", 1.4), ("sfx", "thump"), ("wait", 1.4),
            # stuck
            ("playw", "elfb", "wake"), ("loop", "elfb", "see"), ("wait", 2.0), ("play", "flue", "see"), ("wait", 1.0), ("loop", "elfb", "aim"), ("wait", 1.4), ("sfx", "knock"), ("play", "flue", "poked"), ("playw", "elfb", "poke"),
            ("sfx", "hoho"), ("loop", "flue", None), ("loop", "elfb", "laugh"), ("loop", "mrs", "wait"), ("loop", "dog", "alert"), ("play", "flue", "pop"), ("wait", 0.9), ("loop", "elfa", "cheer"), ("sfx", "whoosh"), ("cam", 400, 2.4),
            ("loop", "santa", "there"), ("play", "santa", "soot"), ("sfx", "thump"), ("wait", 0.3), ("sfx", "poof"), ("wait", 1.6), ("play", "mrs", "see"), ("wait", 4.6),
            # cocoa. One Santa: each thing he does ends before the next begins
            ("loop", "mrs", "held"), ("play", "mrs", "offer"), ("wait", 4.3), ("sfx", "poof"), ("loop", "dog", "wag"), ("playw", "santa", "reach"), ("loop", "mrs", "still"), ("playw", "santa", "drink"), ("loop", "mrs", "calm"), ("play", "mrs", "take"), ("playw", "santa", "reach"), ("wait", 0.8),
            # a finger to his nose
            ("loop", "dog", "sleep"), ("play", "santa", "nose"), ("wait", 1.2), ("sfx", "chime")] + magic + [
            ("mood", "late", 0.6), ("sfx", "whoosh"), ("loop", "santa", "stay"), ("playw", "mrs", "glad"), ("loop", "mrs", "rock"), ("wait", 5.0),
            # the gingerbread somebody left for him
            ("loop", "dog", "full"), ("play", "dog", "steal"), ("wait", 6.6), ("play", "santa", "dog"), ("wait", 2.0), ("play", "santa", "laugh"), ("sfx", "hoho"), ("wait", 2.4), ("loop", "mrs", "calm"), ("playw", "mrs", "touch"), ("loop", "mrs", "rock"),
            ("play", "santa", "wink"), ("wait", 1.6), ("sfx", "ding"), ("wait", 5), ("fade", "out", 2),
            ("loop", "santa", None), ("loop", "dog", "sleep"), ("loop", "elfa", "tie"), ("loop", "elfb", "doze"), ("loop", "roofsanta", "read"), ("loop", "team", "idle"), ("mood", "base", 0.1), ("wait", 1.5), ("fade", "in", 2)]


def build(parts="team roofsanta flue elves mrs room"):
    s = F.Scene("cutaway", 600, split=(170, 430), art=(80, 60, 76), runs=(24, 91, 75))
    hs = House(s)
    paint(hs)
    hs.finish()
    s.moods = ["base", "out", "late"]
    relighter(hs)
    s.flicker()
    s.dither = 0.0                                                                          # painted in tones: it needs none
    calm(s)
    X, Y = np.meshgrid(np.arange(320) + 0.5, (np.arange(600) + 0.5) * 1.2)
    s.heavy[(Y > 350) & (Y < 420) & (X > 100) & (X < 152)] = 4                                    # faces first
    s.heavy[(Y > 356) & (Y < 420) & (X > 176) & (X < 230)] = 4
    s.heavy[(Y > 290) & (Y < 350) & (X > 246) & (X < 294)] = 2.5
    s.heavy[(Y > 568) & (Y < 625) & (X > 118) & (X < 160)] = 4
    s.heavy[(Y > 612) & (Y < 668) & (X > 243) & (X < 290)] = 4
    s.heavy[(Y > 590) & (Y < 640) & (X > 194) & (X < 232)] = 4
    s.heavy[(Y > 118) & (Y < 160) & (X > 184) & (X < 232)] = 3
    lab = F.oklab(F.Scene.down(s.rgb))
    hue = np.hypot(lab[..., 1] - 0.055, lab[..., 2] - 0.075)
    s.heavy *= np.where((Y > 204) & (hue > 0.055), 2.6, 1.0)
    s.heavy *= np.where((Y > 484) & (Y < 566) & (X > 86) & (X < 172), 1.8, 1.0)
    s.heavy *= np.where((Y > 484) & (Y < 517) & (hue > 0.05) & (lab[..., 1] > 0.05) & (X > 60) & (X < 172), 5.0, 1.0)      # the bows' red and the curtains'
    for p in parts.split():
        globals()["clip_" + p](s)
    runs(hs)
    s.script = script()
    s.view("roof", 0)
    s.view("loft", 200)
    s.view("room", 400)
    return s


if __name__ == "__main__":
    build().save()
