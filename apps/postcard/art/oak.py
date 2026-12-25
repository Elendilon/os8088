#!/usr/bin/env python3
"""THE OLD OAK, its foot: a card of POSTCARDS (docs/POSTCARD-SPEC.md, ARTISTS.md). A hollow oak in the winter wood, cut open: the badger plays his
concertina by the fire, the hedgehogs and the mice are at table, the twig tree is lit; and on both sides, and over the roots, the night, the snow and the lights in the sky.

The figures are Fireside's own (apps/fireside/art/oak.py), drawn to this card's scale; the wood, the tree, the hearth and the light are this card's.
`python3 oak.py` builds it. While painting: `python3 oak.py raw OUT.png` is the painting before it has its colours.
"""
import importlib.util
import math
import os
import sys

import cardkit as K
import numpy as np

import cutaway as C
import firekit as F
from cutaway import At, BLUE, CREAM, DARKW, Fig, GOLD, GREEN, HONEY, IRON, LOG, RED, STONE, WHITE, hash1
from firekit import TAU, aa, curve, fbm, hash2, lerp, noise, ramp, rgb8, smooth, steps

_sp = importlib.util.spec_from_file_location("fs_oak", os.path.join(os.path.dirname(os.path.abspath(F.__file__)), "oak.py"))
O = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(O)

SS = F.SS
W, H = 320, 240

# ------------------------------------------------------------------------------------------------ the plan of the tree --
YS = (-10, 30, 62, 85, 108, 130, 155, 180, 196, 208, 218, 230, 244)
LS = (97, 95, 92, 86, 74, 62, 52, 45, 37, 25, 8, -14, -40)
RS = (225, 227, 230, 237, 249, 260, 269, 276, 284, 296, 312, 334, 360)
FLOOR, FRONT = 187.0, 211.0             # where the far wall meets the floor; where the floor is cut off
FIRE = (101.0, 184.0)
OPEN = (80.0, 150.0, 122.0, 194.0)      # the fire's mouth
DOOR = (234.0, 150.0, 28.0)
MOON = (40.0, 40.0, 13.0)
BADGER = (157.0, 210.0, 0.86)
TREE = (195.0, 181.0, 0.90)
FLAME = ["#4a0c08", "#9c1c08", "#dc4208", "#fc8214", "#ffbe34", "#ffec84", "#fffbe0"]
SNOWC = ["#0f1a48", "#1c2f6c", "#2f4c94", "#4a70b8", "#7ba0d8", "#b4cef2", "#eef6ff"]
BARK = ["#0a0812", "#1a1424", "#2e2430", "#4a3a40", "#6e5a58", "#988480"]
SAP = ["#5a2c14", "#96561f", "#cc8a3c", "#eebc70", "#fce0a8"]
WOOD = ["#26100a", "#4c2614", "#7a4422", "#a66c38", "#d09c5c"]


def side(y, right=False):
    """The bark's outer edge."""
    y = np.asarray(y, np.float32)
    w = 1.2 * np.sin(y / 9.0 + right * 2) + 0.8 * np.sin(y / 4.1 + right)
    return np.interp(y, YS, RS if right else LS).astype(np.float32) + w


def opened(X, Y):
    """d < 0: where the front of the trunk was taken off for us. An arch, closed at the top under the greeting."""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    a, b = side(np.minimum(Y, 202)) + 8.0, side(np.minimum(Y, 202), True) - 8.0
    k = np.clip(1 - np.clip((116.0 - Y) / 64.0, 0, 1.2) ** 2.6, 0, 1) ** (1 / 2.3)
    c, h = (a + b) / 2, (b - a) / 2
    d = np.maximum(np.abs(X - c) - h * k, 51.0 - Y)
    return d.astype(np.float32)


RIM = 7.0                               # the pale cut wood


def crest(x):
    """The top of the snow that lies before the tree."""
    x = np.asarray(x, np.float32)
    return 215.5 + 1.6 * np.sin(x / 19.0) + 1.0 * np.sin(x / 7.3 + 1) - 9.0 * smooth(66, 14, x) - 7.0 * smooth(262, 306, x)


def firelit(t, k):
    """Snow of the tone t with the fire's light on it, k: its lit side goes to gold and cream, its shadow stays a violet."""
    t = np.clip(t + 0.12 * k, 0, 1)
    warm = ramp(["#3c2c6c", "#744a80", "#b87078", "#ec9c64", "#ffc868", "#ffe490", "#fff8d8"], t)
    rose = ramp(["#241e60", "#443682", "#6c52a0", "#a07cba", "#d8a8c4", "#f8d4d4", "#fff4ec"], t)           # by way of rose: blue and gold make mud
    return lerp(lerp(ramp(SNOWC, t), rose, smooth(0.02, 0.36, k)), warm, smooth(0.34, 0.72, k))


def light(X, Y, glow=0.0):
    """The light inside, by which everything there is seen."""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    o = np.zeros(X.shape + (3,), np.float32)

    def add(c, k):
        o[...] += np.asarray(c, np.float32) * np.asarray(k, np.float32)[..., None]
    d = np.hypot((X - FIRE[0]) / 1.25, (Y - FIRE[1]) / 0.95)
    add((1.20, 0.74, 0.40), (1 + 0.32 * glow) * 1.12 / (1 + (d / 50) ** 2.0))
    d = np.hypot((X - 226) / 1.2, Y - 176)
    add((0.98, 0.78, 0.50), 0.80 / (1 + (d / 33) ** 2.2))
    d = np.hypot((X - TREE[0]) / 1.0, Y - 124)
    add((0.78, 0.60, 0.34), 0.42 / (1 + (d / 34) ** 2.2))
    add((0.21, 0.145, 0.16), 1 + 0 * X)
    return o


def lit(rgb, at, k=0.5):
    L = light(np.float32([[at[0]]]), np.float32([[at[1]]]))[0, 0]
    g = max(float(L.mean()), 1e-3)
    return np.clip(rgb * (L * k + (1 - k) * (0.62 + 0.38 * L / g * min(g, 1.1))), 0, 1)


class Room(C.House):
    """hs.em 1: painted as it is seen (the night); 0: in its own colours, seen by light()."""

    def __init__(self, s):
        super().__init__(s)
        self.touched = np.zeros((s.H, s.W), bool)

    def put(self, win, rgb, a=1.0, em=None):
        super().put(win, rgb, a, em)
        self.touched[win] |= np.broadcast_to(np.asarray(a), self.touched[win].shape) > 0.02

    def finish(self):
        X, Y = self.s.grid()
        q = light(X, Y)
        g = q.max(-1, keepdims=True)                                 # in flat pools: they pack, and a panel of wood keeps its tones
        q = q / g * (np.round(g * 11) / 11)
        e = self.em[..., None]
        self.s.rgb[...] = np.clip(self.s.rgb * (q * (1 - e) + e), 0, 1)

    def at(self, o, n, k, shine_=0.0):
        """A painter's stand-in for this room: what is drawn round `o`, at its own size, appears round `n`, k times that."""
        hs = self

        class There:
            s = hs.s

            def fig(_, x0, y0, x1, y1, fn, em=shine_, shadow=None, **q):
                m = lambda x, y: (n[0] + (x - o[0]) * k, n[1] + (y - o[1]) * k)  # noqa: E731
                a, b = m(x0, y0), m(x1, y1)

                def draw(f):
                    g = Fig((f.X - n[0]) / k + o[0], (f.Y - n[1]) / k + o[1], light=f.lt, ink=f.ink, w=max(1.0, 0.66 / k))
                    fn(g)
                    f.rgb[...], f.al[...] = g.rgb, g.al
                return hs.fig(a[0], a[1], b[0], b[1], draw, em, shadow, **q)
        return There()


# --------------------------------------------------------------------------------------------------- outside: the wood --
PINE = ("#050d1c", "#0a1a2a", "#122e38", "#1d4a48", "#33705c")
PSNOW = ("#2c417e", "#5170b2", "#88a5dc", "#c0d5f7", "#f3f8ff")


def pine(s, x, y, h, w, seed, tiers=None, snow=0.8, dim=0.0, haze="#33427c", side=1.0, green=PINE, white=PSNOW, most=9, tip=True):
    """town.py's fir, for square pixels: tiers of boughs that droop and overlap, dark inside, snow lying on each."""
    rng = np.random.default_rng(seed)
    n = tiers or max(4, int(h / 8.5))
    win = s.win(x - w * 1.25 - 2, y - h - 3, x + w * 1.25 + 2, y + 3)
    X, Y = s.grid(win)
    if not X.size:
        return win, np.zeros(X.shape, np.float32)
    hz = rgb8(haze)

    def col(r, t, k=1.0):
        c = lerp(ramp(r, np.float32(np.clip(np.round(t * 7) / 7, 0, 1))), hz, dim) * k
        return tuple(int(v * 255) for v in np.clip(c, 0, 1)) + (255,)

    def draw(d, P):
        d.polygon([P(x - w * 0.07 - 0.6, y + 1), P(x + w * 0.07 + 0.6, y + 1), P(x + 0.4, y - h * 0.8), P(x - 0.4, y - h * 0.8)], fill=col(("#0c0a14", "#2c1c20"), 0.4))
        step = h * 0.90 / n
        for k in range(n):
            f = k / (n - 1.0)
            half = w * (1 - f) ** 0.86 * rng.uniform(0.93, 1.07) + 1.1
            th = step * (2.35 - 0.75 * f)
            yb = y - h * 0.04 - step * k * (1.06 - 0.06 * f)
            yt = max(yb - th, y - h)
            m = min(max(3, int(half / 2.1)), most)
            fat = half / m
            lean = rng.uniform(-0.05, 0.05)

            def edge(u, v):
                hw = half * (0.10 + 0.24 * v + 0.66 * v ** 2.1)
                return x + hw * u + lean * half * v, yt + (yb - yt) * (v + (0.20 * (1 - u * u) - 0.05) * v)

            def blob(pts, c):
                d.polygon([P(*q) for q in (pts if fat < 2.6 else curve(pts, 4, True))], fill=c)
            teeth = []
            for j in range(m):
                a, b = -1 + 2.0 * j / m, -1 + 2.0 * (j + 1) / m
                teeth.append((a, b, (a + b) / 2 + 0.30 * (a + b) / 2 / m + rng.uniform(-0.25, 0.25) / m, rng.uniform(0.98, 1.14)))
            for a, b, c, v in teeth:
                t = 0.36 + 0.26 * c * side + 0.10 * f + rng.uniform(-0.09, 0.09)
                d.polygon([P(*edge(0, 0)), P(*edge(a, 0.55)), P(*edge(a * 1.02, 0.90)), P(*edge(c * 1.04, v)), P(*edge(b * 1.02, 0.90)), P(*edge(b, 0.55))], fill=col(green, t))
                d.polygon([P(*edge(c, 0.66)), P(*edge((a + c) / 2, 0.94)), P(*edge(c * 1.04, v)), P(*edge((b + c) / 2, 0.92))], fill=col(green, t + 0.26))
                if fat > 2.6:
                    for q in range(int(fat * 2.0)):
                        u0 = a + (b - a) * rng.uniform(0.02, 0.98)
                        x0, y0 = edge(u0, rng.uniform(0.72, 0.98))
                        d.line([P(x0, y0), P(x0 + u0 * 2.2 + rng.uniform(-0.8, 0.8), y0 + rng.uniform(1.6, 3.4))], fill=col(green, t + rng.uniform(-0.25, 0.45)), width=4)
                if rng.uniform() < 0.8:
                    d.polygon([P(*edge(a, 0.62)), P(*edge(a * 1.01, 0.93)), P(*edge(a * 0.5 + c * 0.5, 0.80))], fill=col(green, 0.02))
            for j, (a, b, c, v) in enumerate(teeth):
                if rng.uniform() > snow and 0 < j < m - 1:
                    continue
                t = 0.47 + 0.36 * c * side + 0.12 * f + rng.uniform(-0.07, 0.07)
                lo = rng.uniform(0.74, 0.90)
                pad = lambda dn: [edge(0, 0.0), edge(a, 0.40), edge(a * 1.01, lo - 0.12 + dn), edge((a + c) / 2, lo - 0.02 + dn), edge(c * 1.02, lo + 0.05 + dn), edge((b + c) / 2, lo + dn), edge(b * 1.01, lo - 0.14 + dn), edge(b, 0.40)]  # noqa: E731,B023
                if fat > 2.6:
                    blob(pad(0.045), col(white, t - 0.34))
                blob(pad(0), col(white, t))
                blob([edge(c, 0.50), edge((a + c) / 2, lo - 0.10), edge(c * 1.02, lo - 0.02), edge((b + c) / 2, lo - 0.12)], col(white, t + 0.20))
                if fat > 2.6:
                    e = c + 0.22 * (b - a) * side
                    blob([edge(e, 0.46), edge(e - 0.16 * (b - a), lo - 0.17), edge(e, lo - 0.10), edge(e + 0.2 * (b - a), lo - 0.20)], col(white, t + 0.42))
        if tip:
            d.polygon([P(x - 1.0, y - h + step * 0.9), P(x, y - h - 1.8), P(x + 1.0, y - h + step * 0.9)], fill=col(white, 0.75))
    rgb, al = F.pil(X.shape, win[1].start / SS, win[0].start / SS, draw)
    s.paint(win, rgb, al)
    return win, al


def sky(hs):
    s = hs.s
    w = s.win(0, 0, 320, 170)
    X, Y = s.grid(w)
    d = np.hypot(X - MOON[0], Y - MOON[1])
    t = 0.10 + Y / 150.0 + 0.05 * (fbm(X, Y, (70, 12), 5, 2) - 0.5)
    t = t + 0.34 * np.exp(-np.maximum(d - MOON[2], 0) / 13) + 0.12 * np.exp(-np.maximum(d - MOON[2], 0) / 40)
    hs.put(w, ramp(["#060922", "#0a1032", "#101c4c", "#1a2f6c", "#2c4a90", "#4c70b4"], steps(np.clip(t, 0, 1), 11, 0.3)), 1, 1)
    rng = np.random.default_rng(12)
    for _ in range(46):
        x, y = int(rng.uniform(0, 320)) + 0.5, int(rng.uniform(8, 84)) + 0.5
        if math.hypot(x - MOON[0], y - MOON[1]) > MOON[2] + 7:
            s.paint(s.win(x - 0.5, y - 0.5, x + 0.5, y + 0.5), (0.86, 0.92, 1.0), rng.choice([0.35, 0.6, 0.95], p=[0.5, 0.3, 0.2]))
    # the moon
    cx, cy, R = MOON
    w = s.win(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2)
    X, Y = s.grid(w)
    x, y = (X - cx) / R, (Y - cy) / R
    sea = np.zeros_like(x)
    for mx, my, ma, mb, q in ((-0.40, -0.36, 0.34, 0.26, 1.0), (0.10, -0.42, 0.24, 0.18, 0.8), (0.36, -0.10, 0.26, 0.24, 1.0), (-0.58, 0.10, 0.24, 0.34, 0.8), (-0.10, 0.34, 0.24, 0.16, 0.7)):
        sea = np.maximum(sea, q * smooth(1.2, 0.7, np.hypot((x - mx) / ma, (y - my) / mb)))
    t = 0.80 - 0.36 * sea - 0.18 * (x * 0.6 + y * 0.8) - 0.18 * smooth(0.6, 1.0, np.hypot(x, y))
    hs.put(w, ramp(["#7486b0", "#a8b4d0", "#dcdcd8", "#fff4d8", "#fffdf0"], steps(t, 6, 0.4)), aa(np.hypot(x, y) * R - R), 1)


def distance(hs):
    s = hs.s
    w = s.win(0, 80, 320, 240)
    X, Y = s.grid(w)
    # a far hill under the lights, its wood in mist
    for lv, (y0, a, wl, sd, cols, h, gap, dim, hz) in enumerate(((104, 5, 40, 0.6, ["#1c3470", "#2c4c90"], 17, 5.4, 0.62, "#2c4a8e"),
                                                                 (124, 5, 33, 2.4, ["#1a306c", "#2e529a", "#4c78bc"], 34, 11, 0.34, "#24407e"))):
        top = lambda x: y0 + a * np.sin(x / wl + sd)  # noqa: E731,B023
        rng = np.random.default_rng(31 + lv)
        x = -4.0
        while x < 324:
            if x < 92 or x > 232:
                k = int(rng.integers(4))
                q = h * (0.72, 0.9, 1.05, 1.25)[k]
                pine(s, math.floor(x) + 0.5, round(float(top(x)) + rng.uniform(1, 4)), q, q * (0.27, 0.25, 0.28, 0.24)[k], 400 + k, dim=dim, haze=hz, snow=0.75, side=-1 if x > 160 else 1)
            x += gap * rng.uniform(0.7, 1.3)
        hs.put(w, ramp(cols, steps(0.95 - (Y - top(X)) / 26.0, 4, 0.2)), aa(top(X) + 2 - Y), 1)
    hs.em[w] = 1
    # a clearing that goes back between the trees: rolls of snow, their tops in the moon
    for y0, a, wl, sd, t0 in ((140, 4, 30, 0.2, 0.52), (158, 5, 24, 1.9, 0.56), (179, 5, 27, 3.6, 0.60), (199, 4, 22, 0.4, 0.62)):
        top = y0 + a * np.sin(X / wl + sd) + 0.8 * np.sin(X / 6.0 + sd)
        d = Y - top
        t = t0 + 0.30 * np.exp(-np.maximum(d, 0) / 2.2) - 0.026 * np.maximum(d, 0) + 0.12 * np.cos(X / wl + sd) + 0.14 * (fbm(X - d * 1.5, Y, (24, 4), int(y0), 2) - 0.5)
        hs.put(w, ramp(SNOWC, steps(t, 9, 0.3)), aa(-d), 1)
    hs.slopes = s.grid()[1] > 136
    hs.trees = np.zeros((s.H, s.W), bool)
    was = s.rgb.copy()
    # the near firs, laden, at the picture's edge and by the tree
    for x, y, h, wd, sd, sg in ((62, 158, 44, 12, 3, 1), (256, 160, 40, 11, 4, -1), (30, 172, 62, 17, 5, 1), (290, 168, 66, 18, 6, -1), (6, 204, 112, 30, 7, 1), (320, 200, 118, 30, 8, -1)):
        q = s.win(x - wd, y - 4, x + wd, y + 5)
        XX, YY = s.grid(q)
        s.shade(q, 0.55 * smooth(1.0, 0.4, np.hypot((XX - x) / wd, (YY - y) / 4.5)), (0.04, 0.08, 0.24))
        q, al = pine(s, x + 0.5, y, h, wd, sd, side=sg, most=11, snow=0.9)
        hs.trees[q] |= al > 0.5
    hs.slopes &= np.abs(was - s.rgb).max(-1) < 0.004
    hs.em[w] = 1


# ------------------------------------------------------------------------------------------------------ the tree --
def trunk(hs):
    s = hs.s
    w = s.win(0, 0, 320, 240)
    X, Y = s.grid(w)
    a, b = side(Y), side(Y, True)
    body = np.maximum(a - X, X - b)
    op = opened(X, Y)
    c = np.interp(Y, YS, (np.array(LS) + np.array(RS)) / 2.0)
    flare = (X - c) / np.maximum((b - a) / 2, 1)                       # -1 .. 1 across: the ridges fan out with the roots
    u = flare * 62.0
    ridge = noise(u + 3 * np.sin(Y / 21.0), Y + 5 * np.sin(u / 9.0), (5.4, 40.0), 21)
    crack = np.abs(ridge - 0.5)
    t = 0.46 + 0.62 * (ridge - 0.5) - 0.36 * (crack < 0.05) - 0.24 * flare - 0.10 * (np.abs(flare) > 0.9)
    bark = ramp(BARK, steps(t, 6, 0.15)) * np.array([0.80, 0.92, 1.26], np.float32)
    warm = 0.95 * np.exp(-np.maximum(op, 0) / 3.6)                     # the room's light on the lips of the opening
    bark = bark * (1 - 0.6 * warm[..., None]) + ramp(["#2a1008", "#74381a", "#c07434"], t + 0.12) * warm[..., None] * 0.7
    hs.put(w, bark, aa(body), 1)
    # the moon's edge on the left of it, and snow blown against its bark
    s.paint(w, rgb8("#8ea8dc"), 0.62 * aa(np.abs(X - a - 1.0) - 0.7) * (X < 160) * (Y < 205))
    s.paint(w, rgb8("#44609c"), 0.42 * aa(np.abs(b - X - 0.9) - 0.6) * (X > 160) * (Y < 205))
    rg = np.mod(-op + 1.0 * np.sin(Y / 21.0) + 0.6 * np.sin(X / 9.0), 3.3)
    hs.put(w, ramp(SAP, steps(0.80 - 0.32 * (rg < 0.9) + 0.03 * op, 5, 0.1)), aa(body) * aa(op), 0)
    s.paint(w, rgb8("#1a0806"), aa(np.abs(op) - 0.6) * aa(body))
    ins = op + RIM + 1.0 * np.sin(Y / 11.0) + 0.7 * np.sin(Y / 4.7 + X / 9.0)
    hs.ins = ins
    hs.put(w, wall(X, Y), aa(body) * aa(ins), 0)
    s.paint(w, rgb8("#140604"), aa(np.abs(ins) - 0.8) * aa(body))
    hs.room = (ins < 0) & (body < 0)


def wall(X, Y):
    """The hollow's far side: old wood that flows upward, in broad folds."""
    wv = X + 4 * np.sin(Y / 40.0 + X / 60.0)
    g = F.grain(Y * 0.5, wv, 5, 2.6, 0.45)
    fold = 0.5 + 0.5 * np.sin(wv / 5.4 + 1.8 * np.sin(Y / 60.0) + 1.5 * noise(X, Y, (34, 80), 5))
    c = (X - 161) / 92.0
    t = 0.46 + 0.13 * (steps(g, 2, 0.1) - 0.5) + 0.17 * (fold - 0.5) - 0.12 * c * c
    t = np.where(fold < 0.05, t - 0.15, t)
    return ramp(WOOD, steps(t, 5, 0.1))


def hall(hs):
    s = hs.s
    w = s.win(20, FLOOR - 4, 300, 222)
    X, Y = s.grid(w)
    ins = hs.ins[w]
    z = (Y - FLOOR + 24) / 40.0
    u = (X - 161) / z
    j = np.floor(u / 19.0)
    v = np.mod(u, 19.0)
    g = F.grain(140 / z + 60 * hash1(j, 3), v + 30 * j, 6, 2.4, 0.6)
    t = 0.50 + 0.22 * (hash1(j, 8) - 0.5) + 0.16 * (steps(g, 2, 0.1) - 0.5) - 0.42 * (v < 1.0) + 0.12 * ((v > 1.0) & (v < 2.1))
    q = np.maximum(ins, FLOOR + 1.0 * np.sin(X / 13.0) - Y)
    hs.put(w, ramp(HONEY, steps(t, 6, 0.2)), aa(q), 0)
    s.shade(w, 0.62 * np.clip(1 - (Y - FLOOR) / 7.0, 0, 1) * (q < 0))
    # a round mat of plaited rushes
    w = s.win(118, 192, 216, 218)
    X, Y = s.grid(w)
    c, ax, ay = (166.0, 206.0), 47.0, 9.6
    q = np.hypot((X - c[0]) / ax, (Y - c[1]) / ay)
    a = np.arctan2((Y - c[1]) / ay, (X - c[0]) / ax)
    k = np.floor(q * 6)
    v = q * 6 - k
    pl = np.mod(a * (k + 1.5) * 4.0 / TAU * 6 + v * np.where(np.mod(k, 2) == 0, 1, -1), 1.0)
    t = 0.62 - 0.30 * (np.abs(v - 0.5) > 0.38) - 0.20 * (pl < 0.22)
    rgb = ramp(["#3c2c10", "#7c6428", "#b89c4c", "#e4d088"], steps(t, 4, 0.3))
    for kk, cc in ((4, RED), (2, GREEN)):
        rgb = np.where((k == kk)[..., None], ramp(cc, steps(t - 0.02, 4, 0.3)), rgb)
    s.shade(w, 0.45 * np.clip(1 - (np.hypot((X - c[0]) / ax, (Y - c[1] - 1.6) / ay) - 1) * ay / 2.2, 0, 1) * (q > 1))
    hs.put(w, rgb, aa((q - 1) * ay), 0)

    def ribs(f):
        O.woodlimb(f, [(66, 196), (69, 150), (84, 104), (116, 76), (161, 68)], 6.5, 4, 3, bias=0.0)
        O.woodlimb(f, [(258, 196), (254, 146), (240, 104), (208, 78), (161, 69)], 7, 4, 5, bias=0.0)
        O.woodlimb(f, [(84, 104), (98, 88), (100, 70)], 3.6, 3, 7)
        O.woodlimb(f, [(240, 104), (226, 84), (226, 68)], 3.6, 3, 8)
    q = hs.ins
    keep, em = s.rgb.copy(), hs.em.copy()
    hs.fig(48, 52, 276, 200, ribs, shadow=(0, 4, 0.45))
    m = (q > -0.3)
    s.rgb[m], hs.em[m] = keep[m], em[m]


def hearth(hs):
    """River stones and clay, built into a root; a great bracket fungus for a mantel."""
    s = hs.s
    x0, y0, x1, y1 = OPEN
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    w = s.win(50, 50, 150, 214)
    X, Y = s.grid(w)
    inside = aa(hs.ins[w])
    b = F.poly(X, Y, curve([(64, 204), (64, 160), (70, 143), (84, 134), (101, 132), (118, 134), (131, 144), (136, 162), (136, 204)], 7, closed=True))
    pipe = F.poly(X, Y, curve([(86, 146), (89, 118), (92, 90), (93, 50), (113, 50), (113, 90), (114, 118), (117, 146)], 6, closed=True))
    body = np.minimum(b, pipe)
    s.shade(w, 0.5 * np.clip(1 - np.maximum(body, 0) / 7, 0, 1) * inside)
    st = C.stones(X, Y, (10.5, 8.0), 41, (0.35, 0.65))
    hs.put(w, rgb8("#1a0c0c"), aa(body - 1.0) * inside, 0)
    hs.put(w, st, aa(body) * inside, 0)
    s.shade(w, inside * (0.55 * np.clip(1 + pipe / 7.0, 0, 1) * (pipe < 0) * (Y < 138) + 0.35 * np.clip(1 + b / 7.0, 0, 1) * (b < 0) * (Y > 132)))
    ay = y0 + 18
    q = np.hypot((X - cx) / r, (Y - ay) / 18.0)
    ar = np.maximum(np.where(Y < ay, (q - 1) * 18, np.abs(X - cx) - r), Y - y1)
    hs.mouth = (w, ar)
    a = np.arctan2(Y - ay - 12, X - cx)
    vo = np.maximum(ar - 7.0, -ar)
    k = np.mod(a / 0.29, 1.0)
    jn = np.where(Y < ay + 2, np.minimum(k, 1 - k) * 0.29 * 30, 5 - np.abs(np.mod(Y - ay, 10.0) - 5))
    ident = np.where(Y < ay + 2, np.floor(a / 0.29), np.floor((Y - ay) / 10.0) + 40 * (X > cx))
    t = 0.60 + 0.20 * (hash1(ident, 3) - 0.5) - 0.5 * (jn < 0.8) + 0.18 * smooth(5, 0, ar) - 0.2 * smooth(4, 7, ar)
    vo = np.where(Y > y1 + 1, 9, vo)
    hs.put(w, rgb8("#1a0c0c"), aa(vo - 0.9) * aa(b), 0)
    hs.put(w, ramp(O.CLAY, steps(t, 5, 0.25)), aa(vo), 0)
    row = np.floor(Y / 5.0)
    c = np.mod(X + np.mod(row, 2) * 5.0, 10.0)
    dk = 0.60 - 0.30 * ((np.mod(Y, 5.0) < 1.0) | (c < 1.0)) + 0.2 * (hash2(np.floor((X + np.mod(row, 2) * 5.0) / 10.0), row, 2) - 0.5) - 0.5 * np.clip(1 + ar / 9.0, 0, 1)
    hs.put(w, ramp(C.SOOT, steps(dk, 6)), aa(ar), 0)
    # coals, and two logs that burn
    cb = np.maximum(ar, 190.5 + 1.2 * np.sin(X / 3.3) - Y)
    d1, d2, kk = F.cells(X, Y, (4.0, 3.0), 7)
    t = 0.34 + 0.55 * kk * np.exp(-((X - cx) / 17) ** 2) + 0.24 * np.exp(-((X - cx) / 14) ** 2) - 0.4 * (d2 - d1 < 0.16)
    hs.put(w, ramp(FLAME, steps(t, 7)), aa(cb), 1)
    h = F.poly(X, Y, curve([(58, 197), (90, 194.4), (134, 196), (142, 200), (137, 206), (100, 208.6), (62, 207)], 6, closed=True))
    s.shade(w, 0.55 * np.clip(1 - (h - 1) / 4, 0, 1) * (Y > 200) * inside)
    hs.put(w, rgb8("#1a0c0c"), aa(h - 0.9) * inside, 0)
    hs.put(w, ramp(STONE, steps(0.70 + 0.24 * (noise(X, Y, (10, 3), 2) - 0.5) - 0.4 * (np.abs(np.mod(X + 0.8 * (Y - 200), 25) - 12) > 11.5) - 0.35 * (Y > 204.6 - 0.004 * (X - 100) ** 2), 5)), aa(h) * inside, 0)

    def irons(f):
        BURN = ["#180806", "#3c1a10", "#8c3c18", "#e8782c"]
        f.limb([(86, 194), (117, 193)], 3.4, 3.2, BURN, g=(0, -0.07, 100, 192), n=4)
        f.limb([(90, 189.4), (113, 186.4)], 3.0, 2.8, BURN, g=(0, -0.07, 100, 187), n=4)
        for x, y, q in ((86, 194, 2.8), (90, 189.4, 2.4)):
            f.oval((x, y), q * 0.85, q * 1.15, ["#5a2810", "#a85c28", "#e8a858"], ink=0.8, r=3, n=3)
    hs.logs = hs.fig(80, 182, 124, 200, irons)

    def kettle(f):
        CO = O.COPPER
        f.stroke([(82, 158), (99, 156.4), (102, 159)], 2.2, "#120a0c")
        f.stroke([(82, 157.4), (99, 155.8)], 0.9, "#8c7468")
        f.stroke([(101, 156), (101, 161)], 1.3, "#6c5850")
        f.stroke([(94.6, 168), (95.4, 162.4), (101, 160.6), (106.6, 162.4), (107.4, 168)], 1.5, "#3a1a10")
        f.stroke([(95, 167), (95.8, 162.8), (101, 161.2), (106, 162.8)], 0.7, "#ffc890")
        f.blob([(108, 170), (113, 167), (115.6, 163.4), (117, 164.8), (114, 169.4), (109, 174)], CO, r=2, n=4, ink=0.8)
        f.blob([(94, 167.6), (101, 166), (108, 167.6), (110.4, 172.4), (108, 177.6), (101, 178.8), (94, 177.6), (91.6, 172.4)], CO, r=6, n=5, lt=(-0.4, 0.75), bias=0.05)
        f.stroke([(95, 170), (94.6, 173.8), (96.4, 176.4)], 1.2, "#ffe4b8", ends=1)
        f.oval((101, 166.4), 4.4, 1.5, CO, r=1.4, n=4, ink=0.7, bias=0.1)
        f.oval((101, 164.8), 1.2, 1.1, GOLD, r=1.2, n=3, ink=0.7)
    hs.kettle = hs.fig(80, 150, 124, 182, kettle)

    def mantel(f):
        cx = 101.0
        for dy, e, bias in ((8.0, 0.80, -0.22), (4.6, 0.92, -0.08), (0.6, 1.0, 0.06)):
            f.blob([(cx - 36 * e, 137 + dy), (cx - 25 * e, 133.4 + dy), (cx, 132 + dy), (cx + 26 * e, 133.4 + dy), (cx + 38 * e, 136.6 + dy), (cx + 32 * e, 142 + dy), (cx + 11 * e, 144.4 + dy), (cx - 15 * e, 144.4 + dy), (cx - 32 * e, 141.4 + dy)], O.FUNG, r=5, n=5, k=7, bias=bias,
                   tone=lambda X, Y, d, dy=dy, bias=bias: 0.62 + bias - 0.24 * (np.mod(np.hypot((X - cx) * 0.46, (Y - 131 - dy) * 2.1), 5.4) < 1.4) - 0.028 * (Y - 137 - dy) + 0.35 * (F.relief(d, 3, (0, 0.9)) - 0.5))
        f.stroke([(cx - 35, 139), (cx - 24, 143.6), (cx, 145), (cx + 26, 143.4), (cx + 37, 138.4)], 1.1, "#fff6dc", ends=1)
    hs.fig(60, 128, 144, 158, mantel, shadow=(1.5, 5, 0.55))

    def ornaments(f):
        fl = [O.candle(f, 73, 137.4, 7, w=1.6), O.candle(f, 132, 137.4, 8, w=1.6)]
        # the walnut clock
        x, y = 101.0, 129.0
        f.blob([(x - 9, y + 8), (x - 9.6, y), (x - 6, y - 7), (x, y - 9.6), (x + 6, y - 7), (x + 9.6, y), (x + 9, y + 8)], ["#4a2410", "#8c5424", "#c08a48", "#ecc080"], r=6, n=5, k=6)
        f.oval((x, y), 6.0, 6.0, GOLD, r=2, n=4, ink=0.8)
        f.oval((x, y), 4.7, 4.7, ["#e8d0a0", "#fff4d8"], r=3, n=2, ink=0.5)
        f.stroke([(x, y), (x - 0.8, y - 3.4)], 0.9, "#2a1010")
        f.stroke([(x, y), (x + 2.2, y - 1.4)], 1.1, "#2a1010")
        f.blob([(x - 11, y + 7.4), (x + 11, y + 7.4), (x + 9.4, y + 9.6), (x - 9.4, y + 9.6)], DARKW, sharp=True, n=3, ink=0.8, bias=0.2)
        # a jug with fir and berries
        x, y = 84.0, 129.0
        for i, (dx, dy) in enumerate(((-5, -10), (-2, -13), (2, -12), (5, -9))):
            f.stroke([(x, y - 3), (x + dx, y - 3 + dy)], 1.0, "#5a3418")
            f.oval((x + dx * 0.7 + 1, y - 3 + dy * 0.72), 2.2, 1.0, GREEN, turn=30 * i, r=1, n=3, ink=0.4)
            f.oval((x + dx, y - 3 + dy), 1.6, 1.6, ["#8c1018", "#e02828", "#ff9078"], r=1.4, n=3, ink=0.6)
        f.blob([(x - 3.6, y - 4), (x + 3.6, y - 4), (x + 5, y + 2), (x + 3.6, y + 8), (x - 3.6, y + 8), (x - 5, y + 2)], BLUE, r=4, n=5, k=5, bias=0.06)
        f.stroke([(x - 4, y + 1.6), (x, y + 3), (x + 4, y + 1.6)], 1.1, "#fff4e0")
        # a toadstool
        x = 119.0
        f.blob([(x - 2.6, 137.6), (x - 1.8, 130), (x + 1.8, 130), (x + 2.6, 137.6)], CREAM, r=2.4, n=4, k=4, ink=0.8)
        f.blob([(x - 7, 131), (x - 5, 125.4), (x, 122.6), (x + 5, 125.4), (x + 7, 131), (x, 132.6)], RED, r=5, n=5, k=6, bias=0.05)
        for a, b_, q in ((-3, 127.4, 1.1), (1, 125.4, 1.2), (3.8, 129, 1.0), (-1, 130.2, 0.8)):
            f.oval((x + a, b_), q, q * 0.9, "#fff8ec", ink=0)
        return fl
    hs.flames = []
    hs.fig(62, 108, 142, 142, lambda f: hs.flames.extend(ornaments(f)), shadow=(1.5, 1.5, 0.4))


def door(hs):
    s = hs.s
    x, y, r = DOOR
    keep, em = s.rgb.copy(), hs.em.copy()
    w = s.win(x - r - 10, y - r - 10, x + r + 10, FLOOR + 6)
    X, Y = s.grid(w)
    q = np.hypot(X - x, Y - y)
    a = np.arctan2(Y - y, X - x)
    s.shade(w, 0.5 * np.clip(1 - (np.hypot(X - x + 1, Y - y - 3) - r - 5) / 5, 0, 1))
    fr = np.maximum(q - r - 5.4, r - q)
    seg_ = np.mod(a / (TAU / 11), 1.0)
    hs.put(w, rgb8("#1a0a08"), aa(q - r - 6.5) * aa(Y - FLOOR - 2), 0)
    hs.put(w, ramp(HONEY, steps(0.56 - 0.5 * (seg_ < 0.05) + 0.16 * (hash1(np.floor(a / (TAU / 11)), 2) - 0.5) + 0.20 * (F.grain(a * 34, q * 1.2, 9, 1.3) - 0.5) + 0.05 * (q - r - 3) * -np.sin(a), 6)), aa(fr) * aa(Y - FLOOR - 1.6), 0)

    def leaf(g):
        o = g.shape(lambda X, Y: np.maximum(np.hypot(X - x, Y - y) - r, Y - FLOOR - 1), (x - r, y - r, x + r, FLOOR + 2), O.WOODIN, n=6, ink=0.8,
                    tone=lambda X, Y, d: 0.52 - 0.5 * (np.mod(X - x + 5.0, 10.0) < 0.9) + 0.10 * (np.mod(X - x + 5.0, 10.0) > 8.8) + 0.24 * (steps(F.grain(Y + 50 * np.floor((X - x + 5.0) / 10.0), X, 14, 1.5), 3) - 0.5) + 0.10 * (hash1(np.floor((X - x + 5) / 10.0), 4) - 0.5) - 0.0022 * (X - x) - 0.13 - 0.010 * np.maximum(Y - y, 0))
        g.oval((x, y - 8), 10.6, 10.6, HONEY, r=3, n=5, ink=0.9)
        g.oval((x, y - 8), 8.2, 8.2, ["#101c4c", "#16306c", "#24488c"], n=3, ink=0.8, tone=lambda X, Y, d: (Y - y + 16) / 17.0)
        g.blob([(x - 8, y - 4), (x - 3, y - 5.6), (x + 2, y - 4), (x + 8, y - 5.4), (x + 6, y - 2), (x, y), (x - 6, y - 2)], ["#7ba0d8", "#dcebff"], n=2, ink=0, into=g.last)
        g.stroke([(x, y - 16), (x, y)], 1.5, "#7e421a")
        g.stroke([(x - 8, y - 8), (x + 8, y - 8)], 1.5, "#7e421a")
    hs.fig(x - r - 2, y - r - 2, x + r + 2, FLOOR + 4, leaf)
    ww = s.win(x - 9, y - 17, x + 9, y + 1)
    XX, YY = s.grid(ww)
    hs.em[ww] = np.maximum(hs.em[ww], aa(np.hypot(XX - x, YY - y + 8) - 8.0))
    m = hs.ins > -0.3
    s.rgb[m], hs.em[m] = keep[m], em[m]

    def holly(f):
        for i, (dx, dy, t) in enumerate(((-15, 3.8, -34), (-9, 0.8, 14), (-4, 1.6, -20), (4, 1.6, 20), (9, 0.8, -14), (15, 3.8, 34))):
            O.hollyleaf(f, x + dx, y - r - 5 + dy, 5.6, t, 1 if dx > 0 else -1)
        for dx, dy in ((-1.6, 0.6), (1.8, 0.2), (0.2, 3.0)):
            f.oval((x + dx, y - r - 4.4 + dy), 1.8, 1.8, ["#8c1018", "#e02828", "#ff9078"], r=1.5, n=3, ink=0.7)
    hs.fig(x - 24, y - r - 14, x + 24, y - r + 7, holly, shadow=(1, 3, 0.5))


def shelf(hs):
    """On the far wall, over the badger: a plank with jars and copper, and what hangs from the root overhead."""
    def draw(f):
        y = 104.0
        f.blob([(122, y), (172, y), (171, y + 3.4), (123, y + 3.4)], HONEY, sharp=True, r=2, n=4, ink=0.9)
        for x in (129, 165):
            f.blob([(x - 1.6, y + 3.4), (x + 1.6, y + 3.4), (x + 0.6, y + 9), (x - 0.6, y + 8)], DARKW, sharp=True, r=2, n=3, ink=0.8, bias=0.15)
        O.jar(f, 129, y, 9, 12, ["#7c2010", "#c84820", "#f09040"], label="#c03020")
        O.jar(f, 140, y, 8, 10, ["#8a4a08", "#e09820", "#ffd860"], lid=("#1c3c7c", "#3c70b8", "#8cc0f0"))
        f.blob([(145, y), (145.6, y - 6), (148, y - 8), (151, y - 8), (153.4, y - 6), (154, y)], O.COPPER, r=3, n=5, k=4)
        f.oval((149.5, y - 8), 3.0, 1.1, O.COPPER, r=1, n=3, ink=0.6)
        f.stroke([(153.8, y - 5), (157, y - 5), (156.6, y - 1.6), (154, y - 1)], 1.1, "#e08040")
        O.jar(f, 163, y, 9, 13, ["#143c1c", "#3c7c34", "#90c060"], lid=("#7a4a10", "#d09430", "#f8dc88"), label="#3c7c34")
    hs.fig(118, 86, 178, 116, draw, shadow=(2, 3, 0.5))

    def hang(f):
        # herbs, a string of onions
        O.leafbunch(f, 182, 80, ["#20401c", "#4a7434", "#94a858"], 7, 8, 2)
        for i in range(5):
            sg = -1 if i % 2 else 1
            x, y = 226 + sg * 2.4, 92 + 3.8 * i
            f.oval((x, y), 3.0, 2.9, ["#7c3010", "#c86c24", "#f0a848", "#ffe0a0"] if i % 3 else ["#6a1838", "#a83c60", "#e08098"], r=3, n=4, ink=0.8)
        f.stroke([(226, 82), (226, 90)], 1.0, "#c8a868")
    hs.fig(110, 66, 236, 114, hang, shadow=(1.5, 3, 0.4))


def table(hs):
    """One slab of a fallen limb on legs that are roots, and the Christmas supper."""
    s = hs.s
    w = s.win(180, 130, 275, 206)                                              # it is dark behind the guests: they stand out from it
    X, Y = s.grid(w)
    s.shade(w, 0.66 * smooth(138, 166, Y) * smooth(180, 194, X) * (hs.ins[w] < 0), (0.06, 0.02, 0.05))
    hs.front = np.zeros((240, 320), bool)
    TY = 191.0

    def legs(f):
        for pts in ([(206, 195), (203, 202), (199, 209)], [(252, 195), (254, 202), (258, 209)]):
            O.woodlimb(f, pts, 3.6, 2.2, int(pts[0][0]), LOG, n=5)
        O.woodlimb(f, [(206, 203), (230, 200), (252, 203)], 1.9, 1.9, 4, LOG, n=5)
    hs.fig(192, 188, 266, 214, legs, shadow=(2, 2, 0.5))
    w = s.win(188, 178, 270, 206)
    X, Y = s.grid(w)
    top = F.poly(X, Y, curve([(199, 182), (218, 180), (244, 180), (260, 182), (264, 187), (261, TY + 1), (232, TY + 3), (202, TY + 1), (195, 187)], 7, closed=True))
    edge = F.poly(X, Y, curve([(195, 187), (202, TY + 1), (232, TY + 3), (261, TY + 1), (264, 187), (264, 192), (260, TY + 6), (232, TY + 7.6), (203, TY + 6), (195, 192)], 5, closed=True))
    hs.put(w, rgb8("#1c0a08"), aa(np.minimum(top, edge) - 1.0), 0)
    hs.put(w, ramp(O.BARK, steps(0.66 - 0.05 * (Y - 192) + 0.7 * (noise(X, Y, (5, 3), 3) - 0.5), 5, 0.2)), aa(edge), 0)
    hs.put(w, ramp(HONEY, steps(0.68 - 0.18 * (np.mod(np.hypot((X - 230) * 0.3, (Y - 186) * 2.0), 3.6) < 0.9), 5, 0.2)), aa(top), 0)

    def runner(f):
        o = f.blob([(211, 181), (250, 181), (253, TY + 2.4), (254, TY + 10), (247, TY + 12), (238, TY + 10), (231, TY + 12), (222, TY + 10), (214, TY + 12), (207, TY + 10), (208, TY + 2.4)], ["#9c3428", "#dcb898", "#fff0dc"], n=4, k=4, ink=0.9,
                   tone=lambda X, Y, d: 0.98 - 0.36 * (np.mod(X, 4.0) < 2.0) - 0.36 * (np.mod(Y, 4.0) < 2.0) - 0.10 * (Y > TY + 2.4))
        f.stroke([(208, TY + 2), (231, TY + 3.2), (253, TY + 2)], 0.8, "#c08068", into=o)
    hs.front |= hs.fig(202, 178, 258, 206, runner)
    m = np.zeros((240, 320), bool)
    m[F.Scene.small(w)] = F.Scene.down(aa(np.minimum(top, edge) - 1.0)) > 0.5
    hs.front |= m

    def food(f):
        fl = [O.candle(f, 217.5, 187.5, 8, w=1.6)]
        f.blob([(196.6, 191), (195.6, 187), (199, 183.6), (204, 183), (209, 184.4), (211, 188), (210, 191)], ["#5a2810", "#a85c20", "#e09c48", "#fcd890"], r=5, n=5, k=5)
        for x in (199.6, 203.4, 207):
            f.stroke([(x - 1, 185.6), (x + 1.2, 188.4)], 1.0, "#ffe8b8")
        # a pudding with holly, in the middle
        x, y = 229.0, 191.4
        f.blob([(x - 9, y), (x - 6, y + 1.6), (x + 6, y + 1.6), (x + 9, y), (x + 5, y - 1.4), (x - 5, y - 1.4)], WHITE, r=1.4, n=4, k=4, ink=0.8)
        f.blob([(x - 6.4, y - 0.4), (x - 6.8, y - 5), (x - 4, y - 9), (x, y - 10.4), (x + 4, y - 9), (x + 6.8, y - 5), (x + 6.4, y - 0.4)], ["#2a0e08", "#5c2814", "#94501f", "#c8844a"], r=5, n=5, k=6)
        f.blob([(x - 5.4, y - 6.4), (x - 3.4, y - 9.6), (x, y - 10.8), (x + 3.4, y - 9.6), (x + 5.4, y - 6.4), (x + 3.4, y - 5), (x + 1.2, y - 6.6), (x - 1.4, y - 4.6), (x - 3.4, y - 6.8)], WHITE, r=2, n=4, k=4, ink=0.4)
        O.hollyleaf(f, x - 2.6, y - 11.4, 3.4, 20, -1)
        O.hollyleaf(f, x + 2.8, y - 11.4, 3.4, -20, 1)
        f.oval((x, y - 11.8), 1.5, 1.4, ["#8c1018", "#e02828", "#ff9078"], r=1.2, n=3, ink=0.6)
        return fl
    m = hs.fig(190, 166, 268, 196, lambda f: hs.flames.extend(food(f)), shadow=(1, 1.2, 0.35))
    hs.front |= m


def twigtree(hs):
    x, y, k = TREE
    t = hs.at((171.0, 664.0), (x, y), k, 0.34)
    O.twigtree(t)
    hs.bulbs = [(x + (a - 171.0) * k, y + (b - 664.0) * k, i) for a, b, i in t.bulbs]


def snowfront(hs):
    """The drifts before the tree, against its bark and over its roots; the room's light lies on them."""
    s = hs.s
    w = s.win(0, 185, 320, 240)
    X, Y = s.grid(w)
    # the cut edge of the floor: earth and root ends under it
    e = np.maximum(FRONT - Y + 0.8 * np.sin(X / 7.0), opened(X, np.minimum(Y, 205)))
    hs.put(w, ramp(["#1a0a06", "#3c1c10", "#6a3a1e", "#a0622e"], steps(0.72 - (Y - FRONT) / 9.0 + 0.4 * (noise(X, Y, (5, 2.4), 4) - 0.5), 4)), aa(e), 0)

    # its great roots grow out of the trunk, under their own snow
    for pts, r0, r1, sd, top in (([(56, 150), (48, 176), (38, 196), (18, 208), (-10, 214)], 7, 6, 2, 156), ([(62, 172), (57, 196), (46, 211), (24, 224), (0, 234)], 7, 5, 5, 178),
                                 ([(265, 146), (274, 172), (284, 194), (304, 207), (332, 213)], 7, 6, 8, 152), ([(259, 172), (264, 196), (276, 211), (298, 224), (320, 234)], 7, 5, 11, 178)):
        q = s.win(0, 140, 320, 240)
        XX, YY = s.grid(q)
        f = Fig(XX, YY)
        O.woodlimb(f, pts, r0, r1, sd, BARK, lt=(-0.5, -0.8), bias=0.04, ink=0.7)
        warm = 0.5 * np.exp(-np.maximum(np.abs(XX - 161) - 98, 0) / 5.0) * (YY > 150)
        c = f.rgb * np.array([0.80, 0.92, 1.26], np.float32) * (1 - warm[..., None]) + f.rgb * np.array([1.9, 1.05, 0.62], np.float32) * warm[..., None]
        hs.put(q, c, f.al * smooth(top, top + 26, YY) * (hs.ins[q] > RIM + 1.0), 1)
    hs.fig(0, 180, 320, 240, lambda f: [rootsnow(f, p_, 4.0, k_) for k_, p_ in ((3, [(37, 189), (30, 195.6), (16, 201), (-8, 207)]), (4, [(287, 188), (292, 194.6), (306, 200), (330, 205)]))], em=1)
    def tiny(f):
        x, y = 286.0, 200.0
        f.blob([(x - 6, y + 7), (x - 6.2, y - 1), (x - 3.6, y - 6.2), (x, y - 7.8), (x + 3.6, y - 6.2), (x + 6.2, y - 1), (x + 6, y + 7)], ["#4a2414", "#9a5a2c", "#e0a05c"], n=3, r=3, k=5, ink=1.0)
        o = f.blob([(x - 4, y + 7), (x - 4, y - 1), (x - 2.4, y - 4.6), (x, y - 5.8), (x + 2.4, y - 4.6), (x + 4, y - 1), (x + 4, y + 7)], ["#5a0c10", "#a81c20", "#e04430"], n=3, r=3, k=5, ink=0.7)
        f.oval((x, y - 1.4), 2.3, 2.3, ["#ffb030", "#ffe88c", "#fffbe0"], n=2, r=2, ink=0.7, into=o)
        f.oval((x + 2.4, y + 3.4), 0.7, 0.7, "#ffe070", ink=0)
    hs.fig(275, 187, 297, 211, tiny, em=1)
    c = crest(X)
    d = Y - c
    hs.put(w, (0.05, 0.03, 0.08), 0.5 * np.clip(1 - (c - Y) / 5.0, 0, 1) * (Y < c) * (opened(X, np.minimum(Y, 205)) < 2), 0)
    k = spill(X, Y)
    dd = np.maximum(Y - 212, 0)                                                  # and there lie the shadows of him and of the table, long and soft
    for x, sl, wd in ((158.0, 0.75, 22.0), (232.0, 1.7, 23.0)):
        q = np.abs(X - x - sl * dd) - wd - 0.35 * dd
        k = k * (1 - 0.62 * smooth(3.0 + 0.3 * dd, -3.0 - 0.3 * dd, q) * smooth(0, 5, dd) * (1 - 0.5 * smooth(8, 20, dd)))
    for n, (dy, sh, wl) in enumerate(((0.0, 0.0, 31.0), (6.5, 1.7, 25.0), (13.0, 3.6, 37.0))):                  # one roll of snow before another
        cc = c + dy + (0 if n == 0 else 2.6) * np.sin(X / wl + sh * 2) + (0 if n == 0 else 1.2) * np.sin(X / 9.0 + sh)
        d = Y - cc
        t = 0.60 - 0.03 * n + 0.34 * np.exp(-np.maximum(d, 0) / 1.5) - 0.045 * np.maximum(d, 0) + 0.24 * (fbm(X + 2 * d, Y, (34, 6), 3 + n, 2) - 0.5) + 0.10 * np.cos(X / wl + sh * 2)
        kk = k * (0.88 + 0.5 * np.exp(-np.maximum(d, 0) / 2.4)) + 0.22 * (fbm(X, Y, (21, 6), 23 + n, 2) - 0.5) * (k > 0.02)
        hs.put(w, firelit(steps(np.maximum(t, 0.30), 7, 0.4), np.round(np.clip(kk, 0, 1) * 8) / 8), aa(-d), 1)


def spill(X, Y):
    """How much of the room's light the snow before it gets."""
    return np.clip(0.60 * np.exp(-np.hypot((X - 286) / 13.0, (Y - 209) / 6.0) ** 2) + 1.0 * np.exp(-np.abs((X - 158) / (88.0 + 1.0 * np.maximum(Y - 212, 0))) ** 5) * np.exp(-np.maximum(Y - 214, 0) / 20.0), 0, 1)


def rootsnow(f, pts, thick, seed=1):
    """Snow lying along the top of something."""
    p = curve(pts, 8)
    q = np.array(p)
    n = noise(q[:, 0], q[:, 0] * 0, 6.0, seed)
    ends = np.minimum(np.linspace(0, 6, len(q)), np.linspace(6, 0, len(q))).clip(0, 1) ** 0.6
    up = [(x, y - (thick * (0.6 + 0.7 * v)) * e) for (x, y), v, e in zip(q, n, ends)]
    dn = [(x, y + 0.8 + 0.7 * math.sin(x * 1.3 + seed) * e) for (x, y), e in zip(q, ends)]
    f.blob(up + dn[::-1], SNOWC[2:], sharp=True, r=thick * 0.9, n=5, ink=0, lt=(-0.3, -0.9), bias=0.10)


def boughs(hs):
    """Two limbs of the oak, out into the night, under snow; icicles; and the owl's place."""
    s = hs.s

    def draw(f):
        for pts, r0, r1, sd in (([(100, 74), (84, 72), (62, 78), (40, 72), (18, 76), (-6, 70)], 6.5, 2.4, 3), ([(222, 72), (238, 68), (258, 72), (284, 66), (326, 70)], 6.5, 3.0, 6), ([(62, 78), (50, 88), (42, 91)], 2.2, 1.0, 9), ([(284, 66), (296, 56), (308, 53)], 2.2, 1.2, 4)):
            O.woodlimb(f, pts, r0, r1, sd, BARK, lt=(-0.4, -0.8), bias=0.05)
        rootsnow(f, [(88, 68), (74, 72), (62, 75.4), (40, 69.4), (18, 73.6), (-6, 67.6)], 4.4, 2)
        rootsnow(f, [(232, 65), (244, 65), (258, 68), (284, 62.4), (326, 67)], 4.6, 5)
        for x0, x1, y0, sd, n in ((22, 78, 79, 3, 7), (242, 306, 72, 5, 8)):
            O.icicles(f, x0, x1, lambda x, y0=y0: y0 + 1.0 * math.sin(x / 8.0), sd, n, 8.0)
    m = hs.fig(0, 44, 320, 104, draw, em=1.0)
    s.hide |= m
    hs.limbs = m


# ------------------------------------------------------------------------------------------------------ the company --
def lamps(hs):
    """Where the lights hang: along the cut wood of the arch, on the twig tree, and on a fir outside. -> (x, y, number, size)"""
    X, Y = hs.s.grid()
    out = []
    pts = []
    for a in np.linspace(math.pi * 0.985, math.pi * 0.015, 400):                   # the line of the arch, from the hearth's side over the top
        c = (161.0, 178.0)
        r = np.linspace(40, 150, 441)
        x, y = c[0] + r * math.cos(a), c[1] - r * math.sin(a)
        d = opened(x, y)
        k = int(np.argmax(d > -3.4))
        pts.append((x[k], y[k]))
    q = np.array(pts)
    ln = np.r_[0, np.cumsum(np.hypot(*(q[1:] - q[:-1]).T))]
    n = 29
    for i in range(n):
        u = ln[-1] * (i + 0.5) / n
        out.append((float(np.interp(u, ln, q[:, 0])), float(np.interp(u, ln, q[:, 1])) + 1.5, i, 1.0))
    hs.cordline = pts
    for j, (x, y, i) in enumerate(hs.bulbs):
        out.append((x, y, j * 3 + 1, 0.8))
    for j, (x, y) in enumerate(((31, 118), (25, 127), (35, 131), (21, 140), (31, 142), (41, 144), (17, 153), (27, 155), (38, 157), (46, 158))):
        out.append((x, y, j * 3, 0.85))
    return [(math.floor(x) + 0.5, math.floor(y) + 0.5, i, k) for x, y, i, k in out]


HUES = [("#7a0c10", "#ff3a28", "#ffd8c0"), ("#7a4a06", "#ffb820", "#fff8d0"), ("#0c5a24", "#3ce060", "#e0ffd0"), ("#123c98", "#48a0ff", "#e0f4ff")]
NL = 24


def shine(i, k):
    """How bright lamp i is in frame k: waves of eight lamps that wander along the wire."""
    return 0.16 + 0.84 * (0.5 + 0.5 * math.cos(TAU * (k / NL - (i % 8) / 8.0))) ** 1.4


def cord(hs):
    s = hs.s
    hs.lamps = lamps(hs)

    def draw(f):
        a = [q for q in hs.lamps if q[3] == 1.0]
        for p, q in zip(a, a[1:]):
            f.stroke([(p[0], p[1] - 1.5), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.6), (q[0], q[1] - 1.5)], 0.9, "#1c2c14", k=3)
    hs.fig(40, 44, 290, 200, draw)


def posed(s, name, win, draw, poses, seqs, hold=None, free=None, lt=(-0.8, -0.35), k=0.45, at=None, tint=None):
    q = s.small(win)
    at = at or ((q[1].start + q[1].stop) / 2, (q[0].start + q[0].stop) * 0.6)
    kept = {}

    def fn(X, Y, i):
        if i not in kept:
            if poses[i] is None:
                kept[i] = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
            else:
                f = Fig(X, Y, light=lt)
                draw(f, poses[i])
                rgb, al = f.done()
                kept[i] = (tint(rgb) if tint else lit(rgb, at, k)), al
        return kept[i]
    s.made = getattr(s, "made", []) + [(name, win, fn)]
    s.clip(name, win, fn, len(poses), seqs, hold, free=free, dither=0.0)


def moonlit(rgb):
    """A bird in the moonlight: blue, but for what is bright and warm of itself."""
    hot = smooth(0.35, 0.7, rgb[..., 0] - rgb[..., 2])[..., None]
    return np.clip(rgb * np.array([0.62, 0.74, 1.04], np.float32) * (1 - 0.8 * hot) + rgb * 0.95 * 0.8 * hot, 0, 1)


def inplace(f, o, n, k, fn):
    """fn(g) draws round `o` at its own size; it appears round `n`, k times that."""
    g = Fig((f.X - n[0]) / k + o[0], (f.Y - n[1]) / k + o[1], light=f.lt, ink=f.ink, w=max(1.0, 0.62 / k))
    fn(g)
    a = g.al[..., None]
    f.rgb[...] = f.rgb * (1 - a) + g.rgb * a
    f.al[...] = np.maximum(f.al, g.al)


_head = O.badger_head


def badger_head(f, c, k=1.0, tilt=0.0, eyes="open", look=(0.0, 0.3), mouth="smile", specs=True, turn=0.0):
    """His head at this size: no spectacles, that four pixels cannot draw; but a clean muzzle, and eyes with a light in them."""
    P = _head(f, c, k, tilt, "none" if eyes == "open" else eyes, look, mouth, False, turn)
    if eyes == "open":
        for sg in (-1, 1):
            x = sg * 7.4 + turn
            f.oval(P(x, -3.4), 3.7 * k, 4.0 * k, "#fff8ea", ink=0.5, line="#0c080e")
            f.oval(P(x + look[0], -3.0 + look[1]), 2.7 * k, 3.1 * k, "#8c4414", ink=0, into=f.last)
            f.oval(P(x + look[0], -3.0 + look[1]), 1.9 * k, 2.4 * k, "#0c0608", ink=0)
            f.oval(P(x + look[0] - 1.0, -4.4 + look[1]), 1.15 * k, 1.15 * k, "#ffffff", ink=0)
    if mouth == "smile":                                                        # and a smile that is seen from the back row
        m = turn * 1.3
        f.stroke(P([(m - 6.4, 9.8), (m - 5.0, 12.8), (m - 2.4, 14.2), (m, 12.8), (m + 2.4, 14.2), (m + 5.0, 12.8), (m + 6.4, 9.8)]), 1.25 * k, "#3a1c1c", k=4)
    return P


O.badger_head = badger_head


def cover(s, win, draw, poses):
    """Every pixel that some pose of a figure has."""
    m = np.zeros((240, 320), bool)
    for p in poses:
        f = Fig(*s.grid(win))
        draw(f, p)
        m[s.small(win)] |= F.Scene.down(f.al) > 0.02
    return m


def clips(hs):
    s = hs.s
    front = ~hs.front
    # Mr. Badger plays; his foot goes, his head goes with it
    G = dict(look=(1.2, 0.0), turn=1.4)
    P = [dict(squeeze=-0.8), dict(squeeze=-0.2, foot=1.4), dict(squeeze=0.4, foot=2.6), dict(squeeze=1.0, foot=1.0),
         dict(squeeze=-0.8, eyes="shut"), dict(squeeze=-0.2, foot=1.4, eyes="smile", mouth="sing"), dict(squeeze=0.4, foot=2.6, eyes="smile", mouth="sing"), dict(squeeze=1.0, foot=1.0, eyes="smile"),
         dict(squeeze=-0.8, **G), dict(squeeze=-0.2, foot=1.4, **G), dict(squeeze=0.4, foot=2.6, **G)]
    play = [(0, 210), (1, 130), (2, 150), (3, 330), (2, 140), (1, 130)]
    bx, by, bk = BADGER

    def drawb(f, p):
        inplace(f, (130.0, 706.0), (bx, by), bk, lambda g: O.badger(g, **p))
    bw = s.win(126, 116, 190, 215)
    his = cover(s, bw, drawb, P)
    posed(s, "badger", bw, drawb, P,
          dict(play=play * 3 + play[:5] + [(4, 150)], sing=([(5, 180), (6, 150), (7, 340), (6, 150)] * 4)[:-1] + [(2, 140), (1, 130)], look=[(8, 260), (9, 140), (10, 330), (9, 140)] * 3 + [(8, 300), (4, 140)], rest=[(0, 1700), (4, 150), (0, 1200)]), "play", k=0.42, at=(146, 158), free=front)
    # a mouse on the cloth, who dances
    PM = [dict(), dict(tilt=-6, h=2, arms="up", eyes="smile"), dict(tilt=0, h=0, eyes="smile"), dict(tilt=6, h=3, arms="up", eyes="smile"), dict(eyes="shut", tilt=8)]

    def drawm(f, p):
        q = dict(p)
        O.mouse(f, (254.0 + 0.3 * q.get("tilt", 0), 198 - q.pop("h", 0)), k=0.92, coat=BLUE, tail=1, face=-0.8, **q)
    mw = s.win(240, 168, 272, 201)
    hers = cover(s, mw, drawm, PM)
    posed(s, "mouse", mw, drawm, PM, dict(jig=[(2, 200), (1, 230), (2, 200), (3, 230)] * 4, rest=[(0, 2300), (4, 160), (0, 900)]), "rest", k=0.45, at=(236, 182), lt=(-0.6, -0.5))
    # mother hedgehog and a small one, behind the table
    M, L_ = (210.0, 187.0), (238.0, 185.0)
    PH = [((), ()), ("blink", "blink"), ("eat", ()), ("look", "eat"), ("up", "up"), ((), "s1"), ((), "s2")]
    A = {(): {}, "blink": dict(eyes="shut"), "eat": dict(arms="eat", eyes="smile"), "look": dict(look=(1.2, 0.5), tilt=6), "up": dict(eyes="smile", mouth="grin", arms="up"), "s1": dict(tilt=-8, arms="up", eyes="smile"), "s2": dict(tilt=8, arms="up", eyes="smile", mouth="grin")}

    def drawg(f, p):
        O.hedgehog(f, L_, **{**dict(eyes="open", look=(-0.5, -0.2), bonnet=False, ball=True, apron=False, k=0.74, gown=RED), **A[p[1]]})
        O.hedgehog(f, M, **{**dict(eyes="open", look=(0.4, 0.3), k=0.94, gown=BLUE), **A[p[0]]})
    gw = s.win(188, 132, 270, 192)
    wick = np.zeros((240, 320), bool)                                           # the candle on the table burns before her apron
    x, y = hs.flames[-1]
    wick[int(y) - 6:int(y) + 3, int(x) - 2:int(x) + 3] = True
    f = Fig(*s.grid(gw), light=(-0.6, -0.5))
    drawg(f, PH[0])
    kept = np.repeat(np.repeat((hers | his | wick)[s.small(gw)], SS, 0), SS, 1)  # where another clip has the pixels, or a flame, they are in the picture and keep still
    s.paint(gw, lit(f.rgb, (228, 172), 0.45), f.al * kept * ~np.repeat(np.repeat(hs.front[s.small(gw)], SS, 0), SS, 1))
    posed(s, "hogs", gw, drawg, PH, dict(idle=[(0, 2100), (1, 150), (0, 1500)], eat=[(0, 100), (2, 1300), (0, 300)], both=[(0, 100), (3, 1500), (0, 200)], cheer=[(0, 100), (4, 1500), (0, 200)], sway=[(5, 420), (6, 420)] * 3 + [(0, 200)]), "idle", k=0.45, at=(228, 172), free=front & ~hers & ~his & ~wick, lt=(-0.6, -0.5))
    hs.covered = his | hers | cover(s, gw, drawg, PH)
    # outside: the owl upon the limb
    PO = [dict(), dict(eyes="shut"), dict(look=(-1.6, 0.8), tilt=-6), dict(look=(1.4, 0.4), tilt=5), dict(eyes="half")]
    posed(s, "owl", s.win(264, 20, 311, 70), lambda f, p: inplace(f, (152.0, 214.0), (283.0, 64.0), 0.66, lambda g: O.owl(g, book=False, **p)), PO,
          dict(sit=[(0, 2600), (1, 170), (0, 3100), (1, 170)], left=[(4, 200), (2, 2600), (1, 160), (2, 900), (4, 160)], right=[(1, 170), (3, 2200), (1, 170), (0, 300)]), "sit", tint=moonlit, lt=(-0.7, -0.6))
    # a robin on a root
    PR = [dict(), dict(look=1.4), dict(sing=1.6, puff=0.5), dict(hop=3.0), dict(puff=0.9)]
    posed(s, "robin", s.win(16, 188, 48, 214), lambda f, p: O.robin(f, (31.0, 209.5), **p), PR,
          dict(sit=[(0, 2300), (1, 700), (0, 1600), (4, 900)], sing=[(2, 240), (0, 170), (2, 420), (0, 200), (2, 200), (0, 130), (2, 500), (0, 300)], hop=[(3, 110), (0, 260), (3, 110), (1, 700)]), "sit", tint=lambda c: np.clip(c * np.array([1.0, 0.90, 0.92], np.float32), 0, 1), lt=(0.7, -0.5))


# --------------------------------------------------------------------------------------------- what the palette moves --
def runs(hs):
    s = hs.s
    x0, y0, x1, y1 = OPEN
    cx = (x0 + x1) / 2
    BED = 192.0
    TONGUES = ((84, 20, 5.0, 0.10, 2), (89.5, 37, 6.6, 0.62, 1), (97, 25, 6.4, 0.30, 2), (105, 27, 6.8, 0.80, 1), (112, 39, 7.0, 0.45, 2), (118, 27, 5.4, 0.05, 1))
    w_, ar_ = hs.mouth

    def flames(X, Y, k, N=20):
        t = k / N
        v = np.zeros(X.shape, np.float32)
        for a0, h0, W_, ph, n in TONGUES:
            h = h0 * (0.86 + 0.20 * math.sin(TAU * (t * n + ph)) + 0.06 * math.sin(TAU * (t * 3 + ph * 2)))
            f = (BED - Y) / h
            c = a0 + (3.4 * np.sin(TAU * (t * n - 0.62 * f + ph)) + (cx - a0) * 0.10) * np.clip(f, 0, 1.3) ** 1.2
            wd = W_ * np.clip(1 - f, 0, 1) ** 0.75 * (0.62 + 1.25 * np.clip(f, 0, 1) * np.clip(1 - f, 0, 1))
            q = 1 - np.abs(X - c) / np.maximum(wd, 0.01)
            a = np.clip(q, 0, 1) ** 0.75 * (1.02 - 0.62 * np.clip(f, 0, 1)) * (f > -0.15) * (f < 1)
            v = np.maximum(v, a) + 0.22 * np.minimum(v, a)
            g = (t * n + ph + 0.35) % 1.0
            ly, lr = BED - h0 * (0.98 + 0.42 * g), 2.2 * (1 - g) ** 0.7
            lick = np.clip(1.25 - np.hypot((X - a0 - 3 * math.sin(TAU * (ph - 0.62 + g * 0.3))) / max(lr, 0.1), (Y - ly) / max(lr * 1.9, 0.1)), 0, 1) * (0.62 - 0.3 * g)
            v = np.maximum(v, lick * smooth(y0 + 3, y0 + 13, Y))
        low = 0.92 * np.clip((Y - BED + 13 + 2.6 * np.sin(X / 2.7 + TAU * t) + 1.8 * np.sin(X / 1.7 - TAU * 2 * t)) / 13.0, 0, 1) * np.clip((21.5 - np.abs(X - cx)) / 6.0, 0, 1) ** 0.5      # they grow from one bed
        v = np.maximum(v, low) + 0.12 * np.minimum(v, low)
        tone = np.floor(np.clip(v, 0, 0.999) * 7) / 6.0
        d = F.box(X, Y, x0, y0 + 0, x1, BED + 3, 14)
        return ramp(FLAME, 0.06 + 0.94 * tone), np.where(v > 0.10, 1.0, 0.0) * aa(d + 0.8)
    w = s.win(x0, y0, x1, BED + 1)                                             # what never cools has to be in the picture
    c, a = flames(*s.grid(w), 0)
    a = a * ~np.repeat(np.repeat(hs.kettle[s.small(w)], SS, 0), SS, 1)
    s.paint(w, c, a)
    s.animate("fire", s.win(x0, y0, x1, BED + 1), flames, 20, 18, 80, free=~hs.kettle)

    def candle(c, i):
        def g(X, Y, k):
            j = (k + 5 * i) % 16
            x, y = c
            lean, h = 0.8 * math.sin(TAU * j / 16), 6.6 + 0.9 * math.sin(TAU * (2 * j + 1) / 16)
            f = np.clip((y + 1.5 - Y) / h, 0, 1)
            d = np.abs(X - x - lean * f * f) - 1.9 * np.sqrt(np.clip(f + 0.12, 0, 1)) * (1 - f) ** 0.6 * 1.25
            d = np.where((Y > y + 1.6) | (Y < y + 1.5 - h), 2.0, d)
            return ramp(["#ff9a20", "#ffe060", "#fffbe0"], 0.5 - d * 0.6 + 0.2 * (f < 0.5)), aa(d, 0.8)
        return g
    for i, c in enumerate(hs.flames):
        s.animate("candles", s.win(c[0] - 5, c[1] - 8, c[0] + 5, c[1] + 3), candle(c, i), 16, 6, 120, over=True)

    def steam(X, Y, k):
        q = k / 16.0
        a0, b0 = 117.0, 163.0
        h = np.clip((b0 - Y) / 13.0, 0, 1)
        xc = a0 - 1.5 * h + (0.5 + 1.6 * h) * np.sin(TAU * (0.9 * h - q))
        a = smooth(1.0, 0.2, np.abs(X - xc) / (1.3 + 1.6 * h)) * 0.55 * (1 - 0.7 * h) * smooth(0, 0.2, h) * (0.6 + 0.4 * np.sin(TAU * (1.6 * h - q))) * (Y < b0)
        return rgb8("#e8c8b8"), a
    mouth = np.zeros((s.H, s.W), bool)
    mouth[w_] = ar_ < -1
    s.animate("candles", s.win(108, 148, 124, 164), steam, 16, 6, 120, free=(F.Scene.down(mouth.astype(np.float32)) > 0.9) & ~hs.kettle)

    # the lights: each a round of glass with a hot place in it, a ring of its own light about it, and beyond that its colour on dark wood
    seen = [q for q in hs.lamps if q[3] == 1.0 or not hs.covered[int(q[1]) - 2:int(q[1]) + 3, int(q[0]) - 2:int(q[0]) + 3].any()]
    seen = [q for n, q in enumerate(seen) if all(math.hypot(q[0] - p[0], q[1] - p[1]) > 7 for p in seen[:n])]

    def lamp(x, y, i, r):
        dark, col, hot = [rgb8(c) for c in HUES[i % 4]]
        big = r == 1.0

        def g(X, Y, k):
            b = shine(i, k)
            a, c = np.floor(X) - math.floor(x), np.floor(Y) - math.floor(y)
            d = a * a + c * c
            core = (a <= 0) & (c <= 0) & (a >= -1) & (c >= -1) & (big | (a + c > -2))
            body = lerp(dark, lerp(col, hot, max(0, b - 0.62) * 0.8), b)
            ring = lerp(np.array([0.11, 0.09, 0.17], np.float32), col, 0.20 + 0.50 * b)
            return np.where(core[..., None], lerp(col * 0.75, hot, b), np.where((d <= (5 if big else 4))[..., None], body, ring)), (d <= 10).astype(np.float32)
        return g

    dim = F.Scene.down(np.clip(s.rgb, 0, 1)).max(-1) < 0.42
    near = np.zeros((240, 320), bool)
    for q in seen:
        near[max(0, int(q[1]) - 7):int(q[1]) + 8, max(0, int(q[0]) - 7):int(q[0]) + 8] = True
    ground_ = np.median(F.Scene.down(s.rgb)[near & dim & hs.woodfree], 0)

    def halo(x, y, i, r):
        col = rgb8(HUES[i % 4][1])

        def g(X, Y, k):
            b = shine(i, k)
            a, c = np.floor(X) - math.floor(x), np.floor(Y) - math.floor(y)
            q = np.hypot(a, c) / r + (F.BAYER4[np.floor(Y).astype(int) % 4, np.floor(X).astype(int) % 4] - 0.5) * 2.6            # two steps of it, and their edges are let into each other
            f = np.where(q < 4.6, 0.62, 0.26)[..., None] * b
            return np.clip(ground_ * (1 - 0.3 * f) + col * f * 0.62, 0, 1), (q < 7.6) * 1.0
        return g
    for big in (0, 1):                                                          # bodies first of all: no ring over a lamp
        for q in seen:
            fn = lamp(*q)
            s.animate("lamps", s.win(q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fn if big else (lambda X, Y, k, fn=fn, q=q: (lambda c, a: (c, a * ((np.floor(X) - math.floor(q[0])) ** 2 + (np.floor(Y) - math.floor(q[1])) ** 2 <= (5 if q[3] == 1.0 else 4))))(*fn(X, Y, k))),
                      NL, 24, 150, over=True, free=~hs.front)
    for q in seen:
        if q[2] >= 0 and not (q[0] < 52 and q[3] < 1):
            s.animate("halo", s.win(q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10), halo(*q), NL, 16, 150, free=dim & hs.halofree)

    # the northern lights: rays that hang from the dark, and a light that wanders along the folds
    NA = 32
    win = s.win(0, 0, 320, 122)
    X, Y = s.grid(win)
    Xp, Yp = np.floor(X) + 0.5, np.floor(Y) + 0.5
    lev = np.full(X.shape, 0.0, np.float32)
    ph = np.zeros(X.shape, np.float32)
    for base, amp, wl, tall, sp, off in ((92, 9, 150.0, 74, 120.0, 0.0), (60, 8, 96.0, 50, -84.0, 0.4)):
        one = hash2(Xp, 0 * Xp, 31 + int(off * 10))
        foot = base + amp * np.sin(TAU * Xp / wl + off * 6 + 0.6) + 0.45 * amp * np.sin(TAU * Xp / (wl * 0.43) + off * 11) + 3 * (one - 0.5)
        reach = tall * (0.55 + 0.45 * noise(Xp, Xp * 0, 15.0, int(5 + off * 10))) * (0.8 + 0.3 * one)
        v = (foot - Yp) / reach
        h = np.where(v < 0, 1 + v * 8.0, (1 - np.clip(v, 0, 1)) ** 1.25)
        h = h * (0.74 + 0.16 * hash2(Xp, 0 * Xp, 71) + 0.22 * noise(Xp, Xp * 0, 2.6, 72))
        m = h > lev
        ph = np.where(m, Xp / sp + 0.5 * noise(Xp, Xp * 0, 6.0, 11) - 0.35 * np.clip(v, 0, 1), ph)
        lev = np.where(m, h, lev)
    lev = lev * smooth(12, 40, np.hypot(X - MOON[0], Y - MOON[1]) - MOON[2] + 8) * smooth(6, 14, Yp)
    by = F.BAYER4[np.floor(Yp).astype(int) % 4, np.floor(Xp).astype(int) % 4]
    NHT, NPH = 5, 8
    ray = 0.72 * hash2(Xp, 0 * Xp, 91) + 0.28 * by                       # a height gives way to the next in rays, not in dots
    lv = np.clip(np.floor(lev * NHT + (ray - 0.5) * 1.5 + 0.5), 0, NHT)
    pq = np.floor(ph * NPH + 0.9 * hash2(Xp, 0 * Xp, 57)) / NPH

    def aurora(X_, Y_, k):
        p = pq - k / NA
        wave = np.clip(0.42 + 0.40 * np.cos(TAU * p) + 0.22 * np.cos(TAU * (2 * p + 0.2)), 0, 1)
        a = (lv / NHT) ** 0.95 * (0.10 + 0.90 * wave)
        col = ramp(["#8a3cc0", "#5a50c8", "#1c98b8", "#24cc90", "#98ffb0"], lv / NHT * (0.55 + 0.45 * wave))
        bg = s.rgb[win]
        return np.clip(bg * (1 - 0.5 * a[..., None]) + col * a[..., None], 0, 1), (lv > 0).astype(np.float32)
    hs.aur = np.zeros((240, 320), bool)
    hs.aur[s.small(win)] = F.Scene.down((lv > 0).astype(np.float32)) > 0.5
    s.animate("aurora", win, aurora, NA, 18, 170, free=hs.skyfree)

    # the room's light flows over the old wood: slow waves out of the hearth
    NR = 32
    win2 = s.win(44, 48, 280, 216)
    Xr, Yr = s.grid(win2)
    d = np.hypot((Xr - FIRE[0]) / 1.15, Yr - FIRE[1])
    warp = 1.6 * fbm(Xr, Yr, (44, 34), 77, 2)
    amt = 0.42 * np.exp(-d / 110.0) + 0.06

    def flow(X, Y, k):
        q = k / NR
        a = np.cos(TAU * (d / 62.0 + warp - q)) * 0.62 + np.cos(TAU * (d / 37.0 - 1.4 * warp - 2 * q + 0.3)) * 0.38
        a = np.round(a * 4) / 4
        L = 1 + amt * a
        return np.clip(s.rgb[win2] * L[..., None] ** np.array([0.9, 1.15, 1.3], np.float32), 0, 1), 1.0
    s.animate("room", win2, flow, NR, 18, 110, free=hs.woodfree)

    # the drifts: powder that runs along them before the wind, and the warm light on them breathing
    ND = 32
    win3 = s.win(0, 128, 320, 240)
    Xd, Yd = s.grid(win3)
    sp = spill(Xd, Yd)
    fx = fbm(Xd, Yd, (30, 5), 41, 2)
    tex = noise(Xd, Yd, (7, 1.6), 43)

    def drift(X, Y, k):
        q = k / ND
        a = np.cos(TAU * (Xd / 107.0 + 1.5 * fx + Yd / 60.0 - q))
        w1 = np.clip((a - 0.25) / 0.75, 0, 1) * (0.35 + 0.95 * tex)
        b = s.rgb[win3]
        c = b + (1 - b) * (np.round(np.clip(w1, 0, 1) * 4) / 4 * 0.34)[..., None] * lerp(np.array([0.62, 0.80, 1.0], np.float32), np.array([1.0, 0.72, 0.40], np.float32), smooth(0.05, 0.4, sp))
        L = 1 + 0.20 * np.round(3 * sp * np.cos(TAU * (np.abs(Xd - 150) / 90.0 + Yd / 26.0 + fx - q))) / 3
        return np.clip(c * L[..., None], 0, 1), 1.0
    s.animate("drift", win3, drift, ND, 20, 120, free=hs.snowfree)

    snowfall(hs)


NF, NB = 7, 3


def snowfall(hs, seed=5):
    """Snow in three depths for the price of one: they share a clock and their colours, and differ in size, in how far a step takes them, and in number.
    Colours: which of 7 steps a pixel is lit in, by which of 3 tones of the night it is before."""
    s = hs.s
    rng = np.random.default_rng(seed)
    m = hs.outarea & ~(hs.aur & hs.skyfree)
    small = F.Scene.down(np.clip(s.rgb, 0, 1))
    lab = F.oklab(small)
    soft = np.zeros((240, 320), np.float32)                              # how restless the picture is there: a dot of the wrong blue is not seen among needles
    for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        soft = np.maximum(soft, np.abs(lab - np.roll(lab, (a, b), (0, 1))).max(-1))
    pts = lab[m]
    cb = F.kmeans(pts, NB, limit=6000)
    back = np.zeros((240, 320), np.int32)
    back[m] = F.assign(pts, cb)
    far = np.zeros((240, 320), np.float32)
    far[m] = np.abs(pts - cb[back[m]]).max(-1)
    ok = m & (far < 0.045 + 0.7 * np.clip(soft, 0, 0.10))
    tone = np.array([small[m][back[m] == k].mean(0) for k in range(NB)], np.float32)
    lab2 = np.full((240, 320), -1, np.int32)
    for tracks, size, speed, sl in ((20, 2, 5.0, -0.22), (52, 1, 2.6, -0.14), (56, 1, 1.4, -0.06)):
        for _ in range(tracks):
            x = rng.uniform(4, 316 + 30)
            y = 6 - rng.uniform(0, NF * speed)
            w1, sw = rng.uniform(0, TAU), rng.uniform(0.4, 1.8)
            st = int(rng.integers(NF))
            while y < 214:
                q = [(int(y) + a, int(x + sl * y + sw * math.sin(w1 + y / 15.0)) + b) for a in range(size) for b in range(size)]
                if all(0 <= a < 240 and 0 <= b < 320 and ok[a, b] and lab2[a, b] < 0 for a, b in q):
                    for a, b in q:
                        lab2[a, b] = st % NF * NB + back[a, b]
                st += 1
                y += speed
    big = np.repeat(np.repeat(lab2, SS, 0), SS, 1)
    bg = tone[np.maximum(big, 0) % NB]

    def fall(X, Y, k):
        on = (np.maximum(big, 0) // NB == k)[..., None]
        return np.where(on, bg * 0.12 + np.array([0.90, 0.95, 1.0], np.float32) * 0.88, bg), (big >= 0).astype(np.float32)
    s.animate("snow", s.all, fall, NF, NF * NB, 90, free=lab2 >= 0)


def script():
    acts = [[("play", "badger", "sing"), ("play", "hogs", "sway"), ("wait", 5)], [("play", "owl", "left"), ("wait", 4)], [("play", "robin", "sing"), ("wait", 3)], [("play", "hogs", "eat"), ("play", "mouse", "jig"), ("wait", 3)],
            [("play", "robin", "hop"), ("play", "badger", "look"), ("wait", 4)], [("play", "hogs", "cheer"), ("wait", 3)], [("play", "owl", "right"), ("wait", 4)], [("play", "hogs", "both"), ("play", "robin", "hop"), ("wait", 3)]]
    body = [("oneof", *[len(a) for a in acts])] + [c for a in acts for c in a] + [("wait", 3)]
    return [("wait", 5), ("times", 12, len(body))] + body


def paint(hs):
    s = hs.s
    small = lambda m: F.Scene.down(np.asarray(m, np.float32)) > 0.95  # noqa: E731
    X, Y = s.grid()
    out = (X < side(Y)) | (X > side(Y, True))
    sky(hs)
    was = s.rgb.copy()
    distance(hs)
    hs.skyfree = np.abs(was - s.rgb).max(-1) < 0.004                     # sky that is seen
    slopes = hs.slopes
    trunk(hs)
    hall(hs)
    hs.touched[:] = False
    for fn in (shelf, hearth, door, twigtree, table, cord):
        fn(hs)
    hs.woodfree = small((X > side(Y)) & (X < side(Y, True)) & (opened(X, Y) < -0.5) & (Y < FRONT) & ~hs.touched)
    a, b = side(Y), side(Y, True)
    hs.halofree = small((X > a) & (X < b) & (Y < FRONT) & (~hs.touched | (X < 118) & (Y < 118)) & ((opened(X, Y) < 0) | (Y < 105)))
    hs.touched[:] = False
    snowfront(hs)
    snow = Y > crest(X) + 0.5
    boughs(hs)
    hs.skyfree = small(hs.skyfree & out & (Y < 122)) & ~hs.limbs
    hs.snowfree = small(snow | (slopes & out & ~hs.touched)) & ~hs.limbs
    hs.skyarea = hs.skyfree & (F.Scene.down(np.hypot(X - MOON[0], Y - MOON[1])) > MOON[2] + 2)
    hs.outarea = small(out) & ~hs.limbs & (F.Scene.down(Y) < 212) & (F.Scene.down(np.hypot(X - MOON[0], Y - MOON[1])) > MOON[2] + 2)
    hs.lampfree = small(np.where(out, slopes | hs.trees, True)) & ~hs.front
    hs.finish()


def build(raw=None, fast=False):
    s = K.Card("oak", art=86, runs=169)
    hs = Room(s)
    paint(hs)
    if raw:
        im = F.Scene.down(np.clip(s.rgb, 0, 1))
        from PIL import Image
        q = Image.fromarray((im * 255).astype(np.uint8))
        q.resize((960, 720), Image.NEAREST).save(raw)
        return s
    X, Y = s.grid()
    more = light(X, Y, 1.0) / np.maximum(light(X, Y), 0.05)
    inside = (hs.room | (opened(X, Y) < 0)) & (Y < 214)
    sp = spill(X, Y) * (Y > 208)
    more = np.where(inside[..., None], more, 1 + 0.22 * sp[..., None])
    s.relight = lambda m, g, rgb, win: np.clip(rgb * more[win], 0, 1) if g else rgb
    s.flicker(levels=(3, 4, 6, 5, 3, 2, 4, 6, 8, 6, 5, 3, 1, 2, 4, 5), ms=120, most=30)
    s.dither = 0.35
    s.heavy *= np.where(F.Scene.down(np.hypot(X - MOON[0], Y - MOON[1])) < MOON[2] + 1, 6.0, 1.0)
    w = s.win(48, 120, 190, 214)                                               # the air before the hearth is full of its light
    X_, Y_ = s.grid(w)
    s.glow(w, 0.24 * np.exp(-np.hypot((X_ - FIRE[0]) / 1.15, Y_ - FIRE[1]) / 30.0) * inside[w], rgb8("#ff7a24"))
    s.flat |= F.Scene.down(np.asarray(inside, np.float32)) > 0.5
    if fast:
        s.thrift = 0.0
    clips(hs)
    runs(hs)
    order = ["candles", "fire", "lamps", "halo", "aurora", "snow", "drift", "room"]
    s.jobs.sort(key=lambda j: order.index(j["group"]))
    s.frame(K.FOREST)
    s.greeting("Warmest Wishes", 161, 28, 24)
    s.script = script()
    return s


if __name__ == "__main__":
    if sys.argv[1:2] == ["raw"]:
        build(sys.argv[2])
    elif sys.argv[1:2] == ["look"]:                                    # quick: no thrift, and a sheet of stills in the folder named
        s = build(fast=True)
        s.save(sys.argv[2])
        s.sheet(os.path.join(sys.argv[2], "look.png"), [dict(line=0, sec=0.0)], cols=1, scale=4)
        s.sheet(os.path.join(sys.argv[2], "crops.png"), [dict(crop=(124, 116, 268, 214), sec=1.0), dict(crop=(9, 9, 100, 110), sec=1.0), dict(crop=(54, 116, 144, 214), sec=1.0), dict(crop=(220, 9, 311, 110), sec=1.0), dict(crop=(9, 180, 110, 231), sec=1.0), dict(crop=(210, 180, 311, 231), sec=1.0)], cols=2, scale=6)
    else:
        build().save()
