#!/usr/bin/env python3
"""HEARTH - the great room, straight on, round a big fire. A scene of FIRESIDE (docs/POSTCARD-SPEC.md).

    python3 hearth.py            paints, compiles, writes out/hearth.json and out/hearth.png
    python3 hearth.py look ...   while painting (see look() at the end)

From the top: the roof (units 0-240), the loft with the flue cut open (240-480), the room (480-720).
Everything is painted as its own colour, shaped, times the LIGHT that falls there (LAMP below): so a thing
that moves is lit like the thing that stands."""
import math
import os
import sys

import numpy as np
import firekit as F
from firekit import aa, box, circle, cut, curve, ellipse, fbm, lerp, line, noise, poly, ramp, relief, rgb8, seg, smooth, steps, taper, union

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 2 * math.pi

# --------------------------------------------------------------------------- the colours, dark to light --
WOOD = ["#1a0806", "#38140a", "#5c2a10", "#864418", "#b06628", "#d69248", "#f2c07c"]
OLD = ["#140808", "#2c140e", "#4a2616", "#6c3c20", "#925a30", "#b88050", "#dcae7c"]
HONEY = ["#2a0c04", "#5a2408", "#8e4410", "#c06c1c", "#e49a38", "#f8c868", "#ffeeb0"]
STONES = [["#150e12", "#352a2c", "#5e4f4c", "#8c7a70", "#b8a694", "#e2d4bc"],
          ["#140d0c", "#3a2820", "#664a38", "#947056", "#c09a78", "#e8caa0"],
          ["#10101a", "#2a2c38", "#4c5260", "#767e8a", "#a4acb0", "#d8dcd4"],
          ["#180c0c", "#402426", "#704644", "#a0706a", "#c89c90", "#ecccb8"],
          ["#121008", "#322c20", "#5a5240", "#887e64", "#b4aa8a", "#e0d8b4"]]
MORTAR = ["#0e0808", "#241614", "#40302a"]
RED = ["#24040a", "#560812", "#92121c", "#c82a26", "#ee5a3a", "#ff9c70"]
CRIM = ["#1c0410", "#480a1c", "#7c1228", "#ac2234", "#d64a48", "#f68c78"]
WHITE = ["#54404c", "#94787c", "#ccb4a8", "#f0e0cc", "#fff6e4", "#ffffff"]
LINEN = ["#4a2c30", "#846054", "#bc9878", "#e6caa0", "#fcecc8", "#fffaea"]
SKIN = ["#6a2418", "#a84c30", "#dc8458", "#f8b484", "#ffd4a8", "#ffecd0"]
FIR = ["#03100e", "#08221a", "#103a26", "#1e5832", "#38803e", "#6cac50", "#b4dc80"]
SHAWL = ["#04141a", "#0a2e30", "#14504a", "#267862", "#4aa880", "#94d8a8"]
GOLD = ["#2c1004", "#6a3408", "#a86a10", "#e0a424", "#fcd85c", "#fffac0"]
BRASS = GOLD
COPPER = ["#280a06", "#5c1e0c", "#9a3e18", "#d06a2c", "#f6a05c", "#ffdca8"]
BLUE = ["#060a1e", "#0e1a40", "#1c3268", "#305494", "#5484c0", "#94bce4"]
SNOW = ["#16204a", "#2c427c", "#4e6eac", "#86a6d4", "#c0d6f0", "#eef6ff"]
IRON = ["#08060a", "#1a161c", "#322c34", "#544c54", "#867c80", "#c4b8b0"]


# ------------------------------------------------------------------------------ small tools of our own --
def rnd(*a):
    """A number 0..1 that belongs to these numbers."""
    return float(F.hash2(np.float64(a[0]), np.float64(a[1] if len(a) > 1 else 0), a[2] if len(a) > 2 else 0))


class Calm(F.Scene):
    """A scene whose picture packs: a pixel takes the colour of the pixel above it, or beside it, when that is very
    nearly as good as its own best; and a pose takes what the pose before it had. calm: how nearly (oklab), less
    where s.heavy says the eye rests. Smooth shading turns into quiet steps, and the plate loses a quarter."""
    calm, clipcalm, still = 0.085, 0.10, None

    soft = None

    def match(self, L, z, y0, x0, gain, flat=None):
        w_ = L.shape[1]
        idx = super().match(L, z, y0, x0, gain, flat).astype(np.int32)
        if w_ == 320 and self.soft is not None:                          # the long slopes of the sky are dithered, and left so
            m = self.soft[y0:y0 + L.shape[0]]
            idx = np.where(m, super().match(L, z, y0, x0, 0.9, flat), idx)
        ids, cen = self.table[z]
        look = np.zeros(256, np.int32) - 1
        look[ids] = np.arange(len(ids))
        h, w = L.shape[:2]
        plate = w == 320
        k = (self.calm if plate else self.clipcalm) / np.sqrt(self.heavy[y0:y0 + h, x0:x0 + w])
        if plate and self.still is not None:
            k = k * self.still[y0:y0 + h]
        cur = look[idx]
        lim = np.sqrt(((L - cen[cur]) ** 2).sum(-1)) + k

        def better(A, a, b, m):
            """b where the colours A are within m of it, a elsewhere"""
            return np.where(((A - cen[b]) ** 2).sum(-1) < m * m, b, a)
        key = (h, w, z, y0, x0)
        old = getattr(self, "before", {})
        if not plate and key in old:
            cur = better(L, cur, old[key], lim)
        for y in range(1, h):
            cur[y] = better(L[y], cur[y], cur[y - 1], lim[y])
        for x in range(1, w):
            cur[:, x] = better(L[:, x], cur[:, x], cur[:, x - 1], lim[:, x] * 0.8)
        if not plate and key in old:
            cur = better(L, cur, old[key], lim)
        self.before = {**old, key: cur}
        return ids[cur]


class Pic:
    """The scene and the light on it: every put() is multiplied by the light."""

    def __init__(self, s):
        self.s = s
        self.L = np.ones(s.rgb.shape, np.float32)
        self.wicks = []

    def lit(self, rgb, win, k=1.0):
        q = rgb * (1 + (self.L[win] - 1) * k)
        return q / (1 + 0.22 * np.maximum(q - 0.55, 0))                 # a shoulder: what is bright stays coloured

    def put(self, win, rgb, a=1.0, lit=1.0):
        rgb = np.broadcast_to(np.asarray(rgb, np.float32), self.L[win].shape)
        self.s.paint(win, self.lit(rgb, win, lit) if lit else rgb, a)

    def solid(self, bb, fn, cols, r=5.0, lit=1.0, **o):
        """fn(X, Y) -> d. Painted with a shoulder and an outline, in the light."""
        w = self.s.win(*bb)
        X, Y = self.s.grid(w)
        rgb, a = figure([(fn(X, Y), cols, o)], X, Y, r=r, outline=o.get("outline", 0.8))
        self.put(w, rgb, a, lit)

    def drop(self, bb, fn, dx, dy, soft, k, colour=(0.05, 0.015, 0.03)):
        """The shadow a thing throws: its field moved and blurred."""
        w = self.s.win(*bb)
        X, Y = self.s.grid(w)
        self.s.shade(w, k * np.clip(0.5 - fn(X - dx, Y - dy) / soft, 0, 1), colour)


def logs(X, Y, edges, seed=0, cols=OLD, chink=2.2, up=0.45):
    """A wall of round hewn logs lying one on another; edges: the joints' y, top to bottom."""
    rgb = np.zeros(X.shape + (3,), np.float32)
    for i, (y0, y1) in enumerate(zip(edges, edges[1:])):
        wob = (noise(X, Y * 0 + i * 9, (47, 1), seed + i) - 0.5) * 2.2
        wo2 = (noise(X, Y * 0 + i * 9, (53, 1), seed + i + 40) - 0.5) * 2.0
        a, b = y0 + wob + chink / 2, y1 + wo2 - chink / 2
        m = (Y >= y0 - 2.5) & (Y < y1 + 2.5)
        v = (Y - (a + b) / 2) / ((b - a) / 2)
        nz = np.sqrt(np.clip(1 - v * v, 0, 1))
        t = 0.12 + 0.62 * nz ** 0.8 - 0.30 * v * up / 0.45
        k0 = rnd(i, seed, 3)
        xs = X + 90 * k0
        streak = noise(xs, Y + 0.02 * X, (38, 1.5), seed + i * 3) - 0.5
        adze = noise(xs, Y, (15, 6.5), seed + i * 5 + 1) - 0.5
        t = t + 0.15 * streak + 0.16 * adze * nz + (k0 - 0.5) * 0.10
        c = noise(xs, Y - 0.05 * xs, (52, 1.9), seed + i * 7 + 2)      # long checks in the old wood
        t = np.where((c > 0.80) & (np.abs(v) < 0.75), t - 0.26, t)
        t = np.where((np.roll(c, 2, 0) > 0.80) & (c <= 0.80) & (np.abs(v) < 0.75), t + 0.10, t)
        for j in range(3):                                              # knots
            kx, kv = 320 * (j + rnd(i, j, seed + 5)) / 3 + 10, (rnd(i, j, seed + 6) - 0.5) * 0.9
            q = np.hypot((X - kx) / 1.5, (v - kv) * (b - a) / 2)
            t = np.where(q < 3.6, t + 0.10 * np.sin(q * 3.2) - 0.20 * (q < 1.3) - 0.05, t)
        q = ramp(cols, steps(np.clip(t, 0, 1), 9, 0.4))
        q = q * (1 + (rnd(i, seed, 8) - 0.5) * np.array([0.10, 0.18, 0.26], np.float32))
        on = aa(np.maximum(a - Y, Y - b), 1.0)[..., None]
        rgb = np.where(m[..., None], rgb * (1 - on) + q * on, rgb)
        gap = (Y >= b - 0.6) & (Y < y1 + 3)                              # the chinking under this log, in its shadow
        z = np.clip((Y - b) / (chink + 0.6), 0, 1)
        ck = ramp(["#1a0a08", "#4c3222", "#8c6a48", "#b8946a"], z * 0.95 + (noise(X, Y, (9, 3), seed + 90) - 0.5) * 0.3)
        rgb = np.where((gap & (on[..., 0] < 0.6))[..., None], ck, rgb)
    return rgb


def pack(x0, y0, x1, y1, sizes, seed, wide=1.35, keep=None):
    """River stones laid like a mason lays them: big ones first, small ones in the gaps."""
    rng = np.random.default_rng(seed)
    out = []
    for r, tries in sizes:
        for _ in range(tries):
            q = r * rng.uniform(0.85, 1.12)
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if keep and not keep(x, y, q):
                continue
            if all(math.hypot((x - a) / wide, y - b) > (q + c) * 0.97 for a, b, c, *_ in out):
                out.append((x, y, q, rng.uniform(-14, 14), rng.uniform(0.85, 1.18), rng.integers(0, 1000)))
    return out


def stones(X, Y, pts, wide=1.35, joint=0.85, light=(-0.4, -0.9), seed=0, r=4.2, index=False):
    """(rgb, distance to the nearest stone's edge, its number) for a wall of packed stones."""
    d1 = np.full(X.shape, 99.0, np.float32)
    d2, k = d1.copy(), np.zeros(X.shape, np.int32)
    for i, (x, y, q, turn, asp, _) in enumerate(pts):
        a = math.radians(turn)
        u, v = X - x, Y - y
        u, v = (u * math.cos(a) + v * math.sin(a)) / (wide * asp), (-u * math.sin(a) + v * math.cos(a)) * asp ** 0.5
        d = (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 2.4) - q
        n = d < d1
        d2 = np.where(n, d1, np.minimum(d2, d))
        k = np.where(n, i, k)
        d1 = np.minimum(d1, d)
    d = np.maximum(joint - (d2 - d1) * 0.55, d1 - 2.4)
    t = relief(d, r, light, flat=0.15)
    num = np.array([p[5] for p in pts])[k]
    rgb = ramp(MORTAR, noise(X, Y, (5, 3), seed) * 0.9)
    tone = 0.56 * t + 0.20 + 0.14 * (noise(X + num * 7, Y, (7, 4), seed + 1) - 0.5) + 0.20 * ((num % 7) / 6.0 - 0.5)
    tone = np.where(d > -1.5, tone - 0.10, tone)
    tone = steps(tone, 8, 0.4)
    for j, c in enumerate(STONES):
        m = np.array([0, 1, 0, 1, 3, 2, 4, 1, 0, 3])[num % 10] == j
        rgb = np.where((m & (d < 0.35))[..., None], ramp(c, tone), rgb)
    return (rgb, d, num, k) if index else (rgb, d, num)


def endgrain(X, Y, c, r, seed=0, cols=HONEY, bark=True):
    """The sawn end of a log: rings a little off centre, a check or two, bark round it. (rgb, alpha)"""
    x, y = X - c[0], Y - c[1]
    q = np.hypot(x, y) * (1 + 0.06 * (noise(np.arctan2(y, x) * 3 + 9, X * 0, (1.3, 1), seed) - 0.5))
    ox, oy = (rnd(seed, 1) - 0.5) * r * 0.3, (rnd(seed, 2) - 0.5) * r * 0.3
    f = q / r
    e = np.hypot(x - ox * (1 - f), y - oy * (1 - f))
    t = 0.66 - 0.20 * f + 0.13 * np.sin(e * TAU / max(1.9, r / 4.0)) - 0.05 * (x + y) / r
    th = np.mod(np.arctan2(y - oy, x - ox) - rnd(seed, 3) * TAU, TAU)
    t = np.where((np.minimum(th, TAU - th) * e < 0.55) & (e < r * 0.8), 0.15, t)
    rgb = ramp(cols, t)
    if bark:
        rgb = np.where((q > r - max(1.3, r * 0.15))[..., None], ramp(OLD, 0.34 - 0.24 * (x + y) / r / 1.4 + 0.2 * (noise(X, Y, 2, seed) - 0.5)), rgb)
    return rgb, aa(q - r)


# ================================================================================ THE ROOM, 480-720 ==
FLOOR = 646.0                                   # where the wall meets it
FC = 160.0                                      # the middle of the hearth
SPRING, CROWN, SILL = 612.0, 586.0, 652.0       # the arch: where it springs, its top; the fire's floor
HALF = 41.0
MANTEL = 554.0
VX, VY = 160.0, 552.0                           # the floor's vanishing point
PANE = "#1a2c6e"                                # one flat blue behind the falling snow, so that no flake leaves a trace
WIN = (246, 517, 303, 576)                      # the window's glass and bars


def opening(X, Y, grow=0.0):
    """The fire's mouth: a wide arch."""
    h = HALF + grow
    a = np.maximum(ellipse(X, Y, (FC, SPRING), h, SPRING - CROWN + grow), Y - SPRING)
    return np.minimum(a, box(X, Y, FC - h, SPRING - 1, FC + h, SILL + 8))


def body(X, Y):
    """The fireplace's outline in the room: jambs, and the breast that narrows upward."""
    k = smooth(MANTEL + 2, 500, Y) * 10
    return np.where(Y > MANTEL + 4, np.abs(X - FC) - 66, np.abs(X - FC) - (55 - k))


def room_light(X, Y):
    """The light in the room: the fire, the tree, the candles, a breath of blue from the window. HxWx3."""
    amb = np.array([0.31, 0.205, 0.225], np.float32)
    d = np.hypot((X - FC) / 1.25, (Y - 640) * np.where(Y > 640, 1.5, 0.95))
    fire = np.exp(-(d / 82) ** 1.5)
    pool = np.exp(-(((X - FC) / 92) ** 2 + ((Y - 672) / 34) ** 2)) * (Y > FLOOR - 2)
    tree = np.exp(-(np.hypot((X - 60) / 1.0, (Y - 590) / 1.5) / 58) ** 2)
    can = np.exp(-(np.hypot((X - FC) / 1.7, Y - 532) / 40) ** 2)
    win = np.exp(-(np.hypot(X - 274, Y - 548) / 46) ** 2)
    L = amb + fire[..., None] * np.array([1.32, 0.86, 0.44], np.float32) + pool[..., None] * np.array([0.66, 0.40, 0.16], np.float32)
    L = L + tree[..., None] * np.array([0.32, 0.24, 0.12], np.float32) + can[..., None] * np.array([0.50, 0.36, 0.17], np.float32)
    L = L + win[..., None] * np.array([0.07, 0.10, 0.18], np.float32)
    L = L * (1 - 0.50 * smooth(506, 480, Y))[..., None] * (1 - 0.30 * smooth(110, 172, np.abs(X - FC)))[..., None]
    return L.astype(np.float32)


def room_wall(p):
    s = p.s
    w = s.win(0, 470, 320, FLOOR + 3)
    X, Y = s.grid(w)
    p.put(w, logs(X, Y, [471, 492, 513, 535, 556, 578, 600, 622, 648], 3))


def room_floor(p):
    s = p.s
    w = s.win(0, FLOOR, 320, 720)
    X, Y = s.grid(w)
    z = 60.0 / (Y - VY)                                                  # depth: 1 near the camera's foot
    u = (X - VX) * z
    wide = 13.5
    n = np.floor(u / wide)
    v = u - n * wide
    k = F.hash2(n, n * 0, 5)
    t = 0.44 + 0.22 * (k - 0.5) + 0.30 * (F.grain(z * 260 + 70 * k, u + 31 * k, 9, 1.0, 0.4) - 0.5)
    e = np.minimum(v, wide - v) / z
    t = np.where(e < 0.9, t - 0.34, t)
    t = np.where((v / z > 0.9) & (v / z < 2.0), t + 0.13, t)
    at = np.mod(z * 1.0 + 0.37 * k * 3, 0.42)                            # butt joints, each board its own
    at = np.where(at < 0.0035 / z * 1.6, 1, 0)
    t = np.where(at > 0, t - 0.3, t)
    rgb = ramp(WOOD, steps(t, 9, 0.4))
    p.put(w, rgb)
    # the polish: the fire's streak in the boards
    g = np.exp(-(((X - FC) / 44) ** 2)) * smooth(716, 664, Y) * (0.55 + 0.45 * (noise(X, Y, (26, 2.2), 77) > 0.45))
    s.glow(w, 0.34 * g, rgb8("#ff9a38"))
    s.shade(w, 0.62 * smooth(FLOOR + 9, FLOOR, Y) * smooth(60, 78, np.abs(X - FC)))


def window(p):
    """Small panes, a blue night, a hill with pines, snow in the corners of the bars; red curtains."""
    s = p.s
    x0, y0, x1, y1 = WIN
    w = s.win(x0 - 22, y0 - 14, x1 + 22, y1 + 14)
    X, Y = s.grid(w)
    p.drop((x0 - 22, y0 - 14, x1 + 22, y1 + 18), lambda X, Y: box(X, Y, x0 - 6, y0 - 6, x1 + 6, y1 + 9, 1), 2, 3, 6, 0.6)
    # the night
    sky = np.zeros(X.shape + (3,), np.float32) + rgb8(PANE)
    m = circle(X, Y, (290, 530), 5.2)
    sky = lerp(sky, rgb8("#34509a"), aa(m - 3.6))
    sky = lerp(sky, rgb8("#f4f2dc"), aa(m))
    hill = Y - (560 + 5 * np.sin(X / 13.0 + 1) - 0.10 * (X - 274))
    sky = lerp(sky, ramp(SNOW, 0.62 - 0.05 * np.clip(hill, 0, 9) + 0.1 * noise(X, Y, (12, 3), 4)), aa(-hill))
    for x, b, h in ((251, 565, 26), (259, 566, 17), (299, 566, 22), (292, 564, 13)):
        f = (Y - (b - h)) / h
        saw = np.mod(f * 5, 1.0)
        d = np.abs(X - x) - (h * 0.30) * np.clip(f, 0, 1) * (0.55 + 0.45 * saw)
        k = (f > 0) & (f < 1)
        sky = np.where((k & (d < 0))[..., None], ramp(["#0a1a30", "#12304a", "#6c94c4"], (saw > 0.72) * 0.55 + (X < x) * 0.3), sky)
    hut = box(X, Y, 270, 556.5, 278, 561)
    roof = poly(X, Y, [(268, 557), (274, 551.5), (280, 557)])
    sky = lerp(sky, rgb8("#1a1a34"), aa(hut))
    sky = lerp(sky, rgb8("#dcecfc"), aa(roof))
    sky = lerp(sky, rgb8("#ffd060"), aa(box(X, Y, 272.4, 558, 275.6, 561)))
    s.paint(w, sky, aa(box(X, Y, x0, y0, x1, y1)))
    # frost and snow lying in the corner of every pane
    bars_x = [x0, x0 + 19, x0 + 38, x1]
    bars_y = [y0, y0 + 20, y0 + 40, y1]
    snow = np.zeros(X.shape, np.float32)
    for i in range(3):
        for j in range(3):
            a, b = bars_x[i], bars_y[j + 1]
            h = 3.4 + 2.2 * rnd(i, j, 3)
            dd = np.maximum(b - 1 - Y - h * np.exp(-((X - a - 3) / (5 + 3 * rnd(i, j))) ** 2) - 1.2, 0)
            ok = (X > a) & (X < bars_x[i + 1]) & (Y > bars_y[j]) & (Y <= b)
            snow = np.where(ok, np.maximum(snow, aa(dd - 0.5)), snow)
    s.paint(w, ramp(SNOW, 0.95 - 0.10 * noise(X, Y, (5, 2), 8)), snow * 0.95)
    # bars, frame, sill: hewn wood, warm this side
    bars = np.full(X.shape, 99.0, np.float32)
    for x in bars_x[1:3]:
        bars = np.minimum(bars, np.maximum(np.abs(X - x) - 1.5, box(X, Y, x0, y0, x1, y1)))
    for y in bars_y[1:3]:
        bars = np.minimum(bars, np.maximum(np.abs(Y - y) - 1.6, box(X, Y, x0, y0, x1, y1)))
    s.paint(w, ramp(WOOD, 0.34 + 0.5 * relief(bars, 1.5, (-0.6, 0.6)))*0.85, aa(bars))
    fr = cut(box(X, Y, x0 - 7, y0 - 8, x1 + 7, y1 + 7, 1.5), box(X, Y, x0, y0, x1, y1))
    t = 0.24 + 0.50 * relief(fr, 3.4, (-0.7, 0.5)) + 0.16 * (F.grain(np.where(np.abs(Y - 547) < 31, Y, X), np.where(np.abs(Y - 547) < 31, X, Y), 5, 1) - 0.5)
    p.put(w, (0.04, 0.015, 0.02), aa(fr - 0.8))
    p.put(w, ramp(WOOD, t) * 1.35, aa(fr))
    sill = box(X, Y, x0 - 12, y1 + 5, x1 + 12, y1 + 11, 2)
    p.put(w, (0.04, 0.015, 0.02), aa(sill - 0.8))
    p.put(w, ramp(WOOD, 0.30 + 0.5 * relief(sill, 3, (-0.4, -0.9)) + 0.12 * (noise(X, Y, (18, 1.4), 6) - 0.5)) * 1.35, aa(sill))


def fireplace(p):
    s = p.s
    w = s.win(84, 476, 236, 664)
    X, Y = s.grid(w)
    b = body(X, Y)
    b = b + (noise(X, Y, (30, 13), 9) - 0.5) * 2.4
    s.shade(w, 0.72 * np.clip(1 - b / 13, 0, 1) * (Y < FLOOR + 2) * (0.4 + 0.6 * (X > FC)))
    pts = pack(86, 474, 234, 664, ((10.5, 60), (8.2, 200), (6.2, 700), (4.6, 1500), (3.4, 1800)), 31)
    rgb, d, num = stones(X, Y, pts)
    p.put(w, rgb, aa(b))
    # the arch: cut stones standing round the fire's mouth
    q = opening(X, Y)
    ring = np.maximum(-q, q - 13)
    th = np.where(Y < SPRING, np.arctan2((SPRING - Y) / (SPRING - CROWN + 6), (X - FC) / (HALF + 6)), np.where(X > FC, -(Y - SPRING) / 40.0, math.pi + (Y - SPRING) / 40.0))
    n = 11
    u = (th / math.pi) * n
    j = np.floor(u + 0.0)
    f = np.abs(u - j - 0.5)
    gap = (0.5 - f) * 9.0
    key = j == 5
    dd = np.maximum(np.maximum(q - 12.0 - 2.5 * key - 1.5 * F.hash2(j, j * 0, 4), -q - 0.0), 0.75 - gap)
    p.put(w, ramp(MORTAR, 0.2), aa(ring - 2) * (Y < SILL))
    base = F.hash2(j, j * 0, 7)
    t = 0.26 + 0.52 * relief(dd, 3.6, (-0.5, -0.8), flat=0.2) + 0.16 * (base - 0.5) + 0.14 * (noise(X, Y, (5, 3), 5) - 0.5)
    vs = np.where((np.mod(j, 3) == 0)[..., None], ramp(STONES[1], t), np.where((np.mod(j, 3) == 1)[..., None], ramp(STONES[0], t), ramp(STONES[2], t)))
    # the fire paints the inner edge of every one of them
    vs = vs + 0.45 * np.exp(-np.maximum(q, 0) / 2.4)[..., None] * rgb8("#ff8c30")
    p.put(w, vs, aa(dd) * (Y < SILL + 3) * aa(b))
    # inside: sooted brick, lit from the fire's bed
    m = aa(q)
    row = np.floor((Y - 580) / 6.0)
    bu = np.mod(X + 5.5 * np.mod(row, 2), 11.0)
    br = np.minimum(np.minimum(bu, 11 - bu), np.minimum(np.mod(Y - 580, 6), 6 - np.mod(Y - 580, 6)))
    lit = np.exp(-(np.hypot((X - FC) / 34, (Y - 646) / 42)) ** 2)
    kb = F.hash2(np.floor((X + 5.5 * np.mod(row, 2)) / 11), row, 3)
    t = 0.06 + 0.74 * lit + 0.12 * (kb - 0.5) - 0.17 * (br < 0.8)
    inside = ramp(["#0a0406", "#260a08", "#54180a", "#96380e", "#d8701c", "#ffb040"], t)
    side = smooth(HALF - 9, HALF - 2, np.abs(X - FC)) * (Y > CROWN)
    inside = inside * (1 - 0.5 * side)[..., None]
    s.paint(w, inside, m)
    s.shade(w, 0.8 * m * smooth(-7, 0, q) * smooth(SPRING + 22, SPRING - 4, Y), (0.02, 0.005, 0.01))
    # the hearth: one great slab, a step high, its front lit
    w = s.win(78, 644, 242, 676)
    X, Y = s.grid(w)
    top = poly(X, Y, [(96, 648), (224, 648), (233, 661), (87, 661)])
    front = box(X, Y, 86, 660, 234, 667.5, 1)
    s.shade(w, 0.6 * np.clip(1 - box(X, Y, 88, 662, 234, 668) / 7, 0, 1) * (Y > 660))
    jx = np.minimum(np.abs(X - (128 + (Y - 648) * -0.35)), np.abs(X - (188 + (Y - 648) * 0.32)))
    t = 0.72 + 0.18 * (noise(X, Y, (22, 4), 3) - 0.5) + 0.10 * (noise(X, Y, (6, 2), 4) - 0.5) - 0.4 * (jx < 0.7)
    p.put(w, ramp(STONES[1], t) * 0.9, aa(top))
    t = 0.40 + 0.16 * (noise(X, Y, (9, 5), 8) - 0.5) + 0.35 * smooth(662.5, 660, Y) - 0.18 * smooth(664, 668, Y) - 0.3 * (np.minimum(np.abs(X - 124), np.abs(X - 192)) < 0.8)
    p.put(w, ramp(STONES[0], t), aa(front))
    w = s.win(118, 644, 202, 660)
    X, Y = s.grid(w)
    s.glow(w, 0.75 * np.exp(-((X - FC) / 30) ** 2 - ((Y - 649) / 7) ** 2), rgb8("#ffa040"))
    return b


def rug(p):
    """Braided wool: rings of colour, every braid a slanted twist."""
    s = p.s
    c, a, b, core = (160, 698), 66.0, 18.5, 30.0
    w = s.win(c[0] - a - 6, c[1] - b - 5, c[0] + a + 6, c[1] + b + 6)
    X, Y = s.grid(w)
    q = np.hypot(np.maximum(np.abs(X - c[0]) - core, 0) / (a - core), (Y - c[1]) / b)
    d = (q - 1) * b
    s.shade(w, 0.55 * np.clip(1 - ((np.hypot(np.maximum(np.abs(X - c[0] - 1) - core, 0) / (a - core), (Y - c[1] - 2.4) / b) - 1) * b) / 3, 0, 1))
    n = 8
    k = np.clip(np.floor(q * n), 0, n - 1).astype(int)
    f = q * n - k
    th = np.arctan2((Y - c[1]) / b, (X - c[0]) / a)
    arc = np.where(np.abs(X - c[0]) < core, X * np.sign(Y - c[1] + 1e-3), th * (k + 0.6) * 5.5)
    tw = np.mod(arc / 4.2 + f * 0.9 * np.where(k % 2 == 0, 1, -1), 1.0)
    look = [CRIM, LINEN, CRIM, FIR, LINEN, CRIM, BLUE, CRIM]
    t = 0.50 + 0.17 * np.sin(tw * TAU) - 0.34 * (np.abs(f - 0.5) * 2) ** 5
    rgb = np.zeros(X.shape + (3,), np.float32)
    for i in range(n):
        lo = 0.9 if look[i] is not LINEN else 0.80
        rgb = np.where((k == i)[..., None], ramp(look[i], t * lo), rgb)
    p.put(w, rgb, aa(d, 0.8))


def mantel(p):
    """Half a great log, flat side up, on two stubs whose sawn ends look at us."""
    s = p.s
    y0, y1, x0, x1 = MANTEL, MANTEL + 13, 84, 236
    p.drop((x0 - 6, y0, x1 + 10, y1 + 26), lambda X, Y: box(X, Y, x0 + 3, y0, x1 - 3, y1, 4), 2, 8, 12, 0.75)
    for x in (104, 216):
        w = s.win(x - 12, y1 - 6, x + 12, y1 + 16)
        X, Y = s.grid(w)
        rgb, a = endgrain(X, Y, (x, y1 + 3.5), 8.0, x)
        p.put(w, (0.04, 0.015, 0.02), aa(circle(X, Y, (x, y1 + 3.5), 9)))
        p.put(w, rgb, a)
    w = s.win(x0 - 6, y0 - 6, x1 + 6, y1 + 6)
    X, Y = s.grid(w)
    wob = (noise(X, Y * 0, (31, 1), 4) - 0.5) * 2.6
    d = np.maximum(box(X, Y, x0, y0 - 8, x1, y1 + wob, 6.5), y0 - Y)
    v = np.clip((Y - y0) / (y1 - y0 + wob), 0, 1)
    t = 0.78 - 0.62 * v ** 1.3 + 0.20 * (noise(X, Y, (34, 1.6), 5) - 0.5) + 0.14 * (noise(X, Y, (12, 5), 6) - 0.5)
    c = noise(X + 40, Y - 0.03 * X, (50, 2.0), 15)
    t = np.where(c > 0.80, t - 0.25, t)
    p.put(w, (0.04, 0.015, 0.02), aa(d - 0.8))
    p.put(w, ramp(HONEY, steps(t, 9, 0.4)) * 0.92, aa(d))
    top = box(X, Y, x0 + 0.5, y0 - 2.2, x1 - 0.5, y0 + 1.0, 1)           # its flat top, seen from just above
    p.put(w, ramp(HONEY, 0.80 + 0.2 * (noise(X, Y, (20, 1), 8) - 0.5)), aa(top))


# ---------------------------------------------------------------------------------------- the tree --
TREE = (49.0, 686.0, 499.0, 50.0)               # the trunk's x, the foot of the lowest boughs, the tip, the half width


def shade_of(cols, t):
    """One colour of a ramp as Pillow wants it."""
    c = ramp(cols, np.array([t]))[0]
    return tuple(int(v * 255) for v in c) + (255,)


def boughs(cx, foot, tip, half, seed=1, tiers=12, cols=FIR, fire=1, fat=1.0, droop=1.0):
    """A fir's boughs as strokes: [(points, width, tone)], back to front. Returns also the tips, for things to hang on."""
    rng = np.random.default_rng(seed)
    out, tips = [], []
    H = foot - tip
    for i in range(tiers):
        f = i / (tiers - 1.0)                                            # 0 the lowest tier
        y = foot - 20 * fat - (H - 24 * fat) * f ** 0.92
        ln = half * (1 - f) ** 0.86 + 5 * fat
        m = 11 if f < 0.75 else 7
        az = sorted(np.linspace(-1, 1, m) + rng.uniform(-0.07, 0.07, m), key=lambda a: -abs(a))
        for a in az:
            L = ln * rng.uniform(0.84, 1.10)
            sx, front = math.sin(a * 1.45), math.cos(a * 1.45)
            ex, ey = L * sx, (L * 0.30 + L * 0.30 * front) * droop + 6 * fat * front
            p0 = np.array([cx + sx * 1.5, y - 3 * fat])
            p1 = np.array([cx + ex * 0.55, y + ey * 0.42])
            p2 = np.array([cx + ex, y + ey - 2.0 * fat * abs(sx)])
            n = max(5, int(np.hypot(*(p2 - p0)) / (1.35 * fat)))
            for k in range(n + 1):
                t = k / n
                q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2
                d = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
                d = d / (np.hypot(*d) + 1e-6)
                nl = (6.6 - 2.6 * t) * fat * (0.6 + 0.4 * min(1, 1.6 * (1 - f) + 0.3))
                for sg in (-1, 1):
                    r = rng.uniform(-0.25, 0.25)
                    c, s_ = math.cos(0.85 * sg + r), math.sin(0.85 * sg + r)
                    v = np.array([d[0] * c - d[1] * s_, d[0] * s_ + d[1] * c])
                    e = q + v * nl * rng.uniform(0.8, 1.15) + np.array([0, 0.9 * fat])
                    tone = 0.10 + 0.42 * t + 0.10 * front + 0.13 * fire * sx * (0.4 + t) + (0.10 if v[1] < 0 else -0.06) + rng.uniform(-0.06, 0.08)
                    out.append(((tuple(q), tuple(e)), 1.05 * fat, tone, t))
            out.append(((tuple(p2 - d * 5 * fat), tuple(p2 + d * 2.4 * fat)), 1.2 * fat, 0.62 + 0.12 * fire * sx + 0.1 * front, 1.0))
            tips.append((float(p2[0]), float(p2[1]), f, a))
    out.append((((cx, tip + 9 * fat), (cx, tip - 2 * fat)), 1.6 * fat, 0.6, 1.0))
    return out, tips


def strokes(p, bb, list_, cols, over=2, lit=1.0):
    s = p.s
    w = s.win(*bb)
    x0, y0 = w[1].start / F.SS, w[0].start / F.SS * F.ASPECT
    tab = [shade_of(cols, k / 31.0) for k in range(32)]

    def fn(d, P):
        k = F.SS * over
        for (a, b), wd, tone, _ in list_:
            d.line([P(*a), P(*b)], fill=tab[int(np.clip(tone, 0, 1) * 31)], width=max(1, int(round(wd * k * 0.92))))
    rgb, a = F.pil((w[0].stop - w[0].start, w[1].stop - w[1].start), x0, y0, fn, over)
    p.put(w, rgb, np.clip(a * 1.25, 0, 1), lit)
    return w, a


def swag(cx, foot, tip, half, y, sag, seed=0):
    """The line of a garland round a cone at height y: from its left edge to its right, sagging."""
    f = (foot - y) / (foot - tip)
    h = half * (1 - f) ** 0.86 * 0.93 + 2
    return [(cx + h * math.sin(a), y + sag * math.cos(a) + 5 * math.sin(a)) for a in np.linspace(-1.5, 1.5, 22)]


def ball(p, x, y, r, cols, lit=0.35):
    """A glass ball: dark rim, the room in it, the fire's glint on the right, a cap."""
    s = p.s
    w = s.win(x - r - 3, y - r - 4, x + r + 3, y + r + 3)
    X, Y = s.grid(w)
    q = np.hypot(X - x, Y - y) / r
    t = 0.60 - 0.46 * q ** 2.5 + 0.20 * ((X - x) - (Y - y) * 0.6) / r
    t = np.maximum(t, 1.05 - 3.2 * np.hypot((X - x) / r - 0.34, (Y - y) / r + 0.36))
    t = np.where((np.abs(np.hypot((X - x) / r - 0.05, (Y - y) / r - 0.05) - 0.72) < 0.13) & (X < x) & (Y > y), t + 0.22, t)
    p.put(w, (0.05, 0.02, 0.04), 0.8 * aa(np.hypot(X - x, Y - y) - r - 0.6), lit)
    p.put(w, ramp(cols, t), aa(np.hypot(X - x, Y - y) - r), lit)
    p.put(w, ramp(GOLD, 0.7), aa(box(X, Y, x - 1.0, y - r - 1.4, x + 1.0, y - r + 0.2)), lit)


def tree(p):
    s = p.s
    cx, foot, tip, half = TREE
    # its shadow on the wall and the floor: away from the fire
    p.drop((0, 480, 120, 700), lambda X, Y: poly(X, Y, [(cx, tip + 10), (cx + 44, foot - 14), (cx - 60, foot - 10)]), -9, 6, 26, 0.72)
    w = s.win(0, 676, 118, 714)
    X, Y = s.grid(w)
    s.shade(w, 0.75 * np.clip(1.1 - np.hypot((X - cx + 6) / 58, (Y - 695) / 14), 0, 1))
    # the trunk in an old coopered bucket
    p.solid((cx - 8, 660, cx + 8, 700), lambda X, Y: box(X, Y, cx - 4, 660, cx + 4, 696), OLD, r=4, light=(0.9, 0))
    w = s.win(cx - 18, 684, cx + 18, 714)
    X, Y = s.grid(w)
    d = np.maximum(np.maximum(np.abs(X - cx) - (15 - 0.12 * (Y - 690)), 689 - Y), Y - 708 - 0.012 * (15 ** 2 - (X - cx) ** 2) + 1)
    v = (X - cx) / 15
    st = np.mod(np.arcsin(np.clip(v, -1, 1)) * 5, 1.0)
    p.put(w, (0.04, 0.015, 0.02), aa(d - 0.8))
    p.put(w, ramp(OLD, 0.42 + 0.30 * v - 0.25 * (st < 0.12)), aa(d))
    p.put(w, ramp(BRASS, 0.45 + 0.3 * v), aa(np.maximum(d, np.abs(Y - 700 - 1.5 * (1 - v * v)) - 1.3)))
    list_, tips = boughs(cx, foot, tip, half, 5)
    strokes(p, (0, 480, 118, 712), list_, FIR)
    # depth: the heart of it is dark
    w = s.win(0, 480, 118, 712)
    X, Y = s.grid(w)
    return tips

# ------------------------------------------------------------------------------------- Mrs. Claus --
GROUND, ROLL, MX = 702.0, 150.0, 268.0          # the floor under her runners, their radius, where they stand
MRS = (206, 552, 320, 712)                      # her window
INKR = (0.13, 0.03, 0.05)                       # outlines: dark wine, never black
FIRELEFT = (-0.97, 0.10)


def roll(pt, deg):
    """Where a point of the resting chair is when it has rolled by deg (back is +)."""
    q = math.radians(deg)
    x, y = pt[0] - MX, pt[1] - (GROUND - ROLL)
    return MX + ROLL * q + x * math.cos(q) - y * math.sin(q), GROUND - ROLL + x * math.sin(q) + y * math.cos(q)


def unroll(X, Y, deg):
    q = math.radians(deg)
    x, y = X - MX - ROLL * q, Y - (GROUND - ROLL)
    return MX + x * math.cos(q) + y * math.sin(q), GROUND - ROLL - x * math.sin(q) + y * math.cos(q)


def near_(X, Y, c, grow, fn):
    """fn's field near the points c, 99 elsewhere: most of a figure's window is not near any one part of it."""
    xs, ys = [q[0] for q in c], [q[1] for q in c]
    m = (X > min(xs) - grow) & (X < max(xs) + grow) & (Y > min(ys) - grow) & (Y < max(ys) + grow)
    o = np.full(X.shape, 99.0, np.float32)
    if m.any():
        o[m] = fn(X[m], Y[m])
    return o


def blob(X, Y, pts, n=6):
    c = curve(pts, n, closed=True)
    return near_(X, Y, c, 14, lambda x, y: poly(x, y, c))


def figure(parts, X, Y, outline=0.9, line_=(0.10, 0.05, 0.06), light=F.LIGHT, r=6.0, tones=None):
    """firekit's figure(), which see, but each part is worked only where it is: the same picture, four times as fast."""
    rgb = np.zeros(X.shape + (3,), np.float32)
    al = np.zeros(X.shape, np.float32)
    H, W = X.shape
    for p in parts:
        d, cols, o = p[0], p[1], (p[2] if len(p) > 2 else {})
        ol = o.get("outline", outline)
        on = d < ol + 0.6
        ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
        if not len(ys):
            continue
        q = (slice(max(0, ys[0] - 2), min(H, ys[-1] + 3)), slice(max(0, xs[0] - 2), min(W, xs[-1] + 3)))
        d, c0, a0 = d[q], rgb[q], al[q]
        if ol:
            a = aa(d - ol)[..., None]
            c0 = c0 * (1 - a) + np.asarray(o.get("line", line_), np.float32) * a
            a0 = np.maximum(a0, a[..., 0])
        a = aa(d)[..., None]
        if isinstance(cols, np.ndarray) and cols.ndim == 3:
            c = cols[q]
        else:
            t = np.broadcast_to(o["tone"], X.shape)[q] if "tone" in o else relief(d, o.get("r", r), o.get("light", light), flat=o.get("flat", 0.0))
            bi = o.get("bias", 0.0)
            t = t + (bi[q] if np.ndim(bi) else bi)
            c = ramp(cols, steps(t, tones, 0.2) if tones else t)
        rgb[q] = c0 * (1 - a) + c * a
        al[q] = np.maximum(a0, a[..., 0])
    return rgb, al


def stroke_(X, Y, pts, w0, w1=None, n=6):
    """A tapering brush stroke along a curve: distance field."""
    c = curve(pts, n)
    tot = sum(math.dist(u, v) for u, v in zip(c, c[1:]))

    def fn(x, y):
        d, a, _ = F.along(x, y, c)
        return d - (w0 + ((w0 if w1 is None else w1) - w0) * a / tot)
    return near_(X, Y, c, w0 + 10, fn)


def layer(rgb, d, col, a=1.0):
    """Paint a flat colour or a picture inside d < 0 on a figure's own canvas."""
    k = (aa(d) * a)[..., None]
    return rgb * (1 - k) + np.asarray(col, np.float32) * k


def mrs_head(X, Y, at, eyes="down", mouth="smile", z=1.13, brow=0.0):
    """Her head, three quarters to the left, upright, on whole pixels. Returns (rgb, alpha)."""
    hx, hy = round(at[0]), round(at[1] / 1.2) * 1.2
    x, y = (X - hx) / z, (Y - hy) / z
    px = 1 / z
    hair = blob(x, y, [(-11, -9), (-6, -16), (3, -18.5), (12, -15.5), (17.5, -7), (17, 3), (13, 10), (6, 12), (0, 0)])
    bun = blob(x, y, [(3, -18), (2, -25), (8, -30), (15, -28.5), (18, -22), (15, -16), (9, -14)])
    face = blob(x, y, [(-10.5, -10), (-13.4, -3), (-13.6, 4), (-12.8, 9), (-9.5, 14), (-4, 16.4), (3, 14.6), (8.5, 9), (10.5, 1), (8, -8), (0, -13)])
    out = np.minimum(np.minimum(hair, bun), np.minimum(face, ellipse(x, y, (-13.0, 4.0), 3.3, 3.0)))
    al = aa((out - 0.9) * z)
    rgb = np.zeros(X.shape + (3,), np.float32) + np.asarray(INKR, np.float32)
    # bun: a coil
    a = np.arctan2(y + 22, x - 9.5)
    q = np.hypot(x - 9.5, y + 22)
    t = relief(bun, 6, FIRELEFT, 0.5 / z, 0.6 / z) * 0.75 + 0.30 + 0.12 * np.sin(q * 2.0 + a)
    rgb = layer(rgb, bun * z, ramp(WHITE, t))
    # hair at the back
    wave = np.sin((y * 0.9 + x * 0.35) * 1.05 + 1.4 * np.sin(x * 0.35))
    t = relief(hair, 9, FIRELEFT, 0.5 / z, 0.6 / z) * 0.80 + 0.24 + 0.07 * wave
    rgb = layer(rgb, hair * z, ramp(WHITE, t))
    # face
    t = 0.60 + 0.75 * (relief(face, 9, FIRELEFT, 0.5 / z, 0.6 / z) - 0.5) - 0.006 * (y - 2) - 0.012 * np.clip(x - 2, 0, 9)
    skin = ramp(SKIN, t)
    for cx, cy, r, k in ((1.6, 8.2, 5.0, 0.62), (-10.8, 9.0, 3.4, 0.5)):              # rosy cheeks
        g = np.exp(-(np.hypot(x - cx, (y - cy) * 1.15) / r) ** 2 * 1.2)
        skin = lerp(skin, rgb8("#f4644c"), g * k)
    rgb = layer(rgb, face * z, skin)
    # the parting: two wings of hair over the forehead
    wing = blob(x, y, [(-11.6, -6), (-10.8, -11.5), (-5, -16.5), (3, -18), (12, -14), (15.5, -5), (13.6, 5), (10, 7), (8.6, 0), (4.5, -6), (-2, -9.4), (-7, -8.6)])
    t = relief(wing, 6, (-0.6, -0.5), 0.5 / z, 0.6 / z) * 0.8 + 0.30 + 0.09 * np.sin((x * 0.55 + y * 1.25) * 0.85 + 0.6 * np.sin(x * 0.3))
    rgb = layer(rgb, (wing - 0.75) * z, rgb8("#a06450"), 0.8)
    rgb = layer(rgb, wing * z, ramp(WHITE, t))
    # nose
    nose = ellipse(x, y, (-13.0, 4.0), 3.3, 3.0)
    rgb = layer(rgb, np.maximum(nose - 0.7, 0.4 - (x + 13) * 0.6 - (y - 4) * 0.8) * z, rgb8("#c05c40"))
    rgb = layer(rgb, nose * z, lerp(ramp(SKIN, 0.62 - 0.07 * (x + 14) - 0.07 * (y - 4)), rgb8("#f87850"), 0.35 * np.ones(x.shape)))
    rgb = layer(rgb, (np.hypot(x + 14.0, y - 2.8) - 0.7) * z, rgb8("#ffe8c8"))
    # eyes: above the spectacles
    DK = rgb8("#2a1014")
    gx, gy = {"down": (0, 0), "shut": (0, 0), "happy": (0, 0), "up": (-0.7, -0.9), "fire": (-1.0, 0.1), "us": (0.5, 0.1), "wide": (-0.9, -0.3)}[eyes]
    for ex, ey, w in ((-9.4, -2.4, 0.82), (-0.6, -2.4, 1.0)):
        if eyes in ("down", "shut"):
            d = np.abs(y - ey - 1.2 + 0.10 * (x - ex) ** 2 * -0.8) - 0.62 * px
            d = np.maximum(d, np.abs(x - ex) - 3.0 * w)
            rgb = layer(rgb, np.maximum(np.abs(y - ey + 0.9) - 2.0, np.abs(x - ex) - 3.0 * w) * z, ramp(SKIN, 0.50 * np.ones(x.shape)), 0.55)
            rgb = layer(rgb, d * z, DK)
        elif eyes == "happy":
            d = np.abs(y - ey + 0.6 - 0.16 * (x - ex) ** 2) - 0.70 * px
            rgb = layer(rgb, np.maximum(d, np.abs(x - ex) - 3.1 * w) * z, DK)
        else:
            big = 1.18 if eyes == "wide" else 1.0
            e = ellipse(x, y, (ex, ey - 0.3), 2.9 * w * big, 2.9 * big)
            rgb = layer(rgb, (e - 0.55) * z, rgb8("#8a4030"))
            rgb = layer(rgb, e * z, rgb8("#fffaf0"))
            rgb = layer(rgb, np.maximum(circle(x, y, (ex + gx * w, ey + gy), 1.95 * big), e) * z, rgb8("#2c3c6c"))
            rgb = layer(rgb, np.maximum(circle(x, y, (ex + gx * w, ey + gy), 1.2 * big), e) * z, rgb8("#140a18"))
            rgb = layer(rgb, circle(x, y, (ex + gx * w - 0.8, ey + gy - 0.9), 0.62) * z, rgb8("#ffffff"))
            rgb = layer(rgb, np.maximum(np.abs(y - ey + 2.9 * big - 0.12 * (x - ex) ** 2) - 0.55, np.abs(x - ex) - 3.3 * w) * z, DK)
        b = np.abs(y - ey + 5.2 + brow - 0.07 * (x - ex + 0.4) ** 2) - 0.62
        rgb = layer(rgb, np.maximum(b, np.abs(x - ex) - 3.0 * w) * z, rgb8("#fff6e0"))
    # spectacles, low on the nose: gold wire, a glint
    for ex, ey, r, sx in ((-9.6, 4.9, 3.6, 0.78), (-1.4, 5.0, 4.2, 1.0)):
        q = np.hypot((x - ex) / sx, y - ey)
        rgb = layer(rgb, (q - r) * z, rgb8("#fff4d8"), 0.20)
        ring = np.abs(q - r) - 0.52
        rgb = layer(rgb, np.maximum(ring - 0.35, 0 * ring - 9) * z, rgb8("#7a3c10"), 0.55)
        rgb = layer(rgb, ring * z, ramp(GOLD, 0.72 - 0.05 * (x - ex + y - ey)))
        rgb = layer(rgb, np.maximum(np.abs((x - ex) + (y - ey) * 0.8 + 1.6) - 0.5, q - r + 1.2) * z, rgb8("#ffffff"), 0.75)
    rgb = layer(rgb, (seg(x, y, (-6.9, 4.0), (-5.6, 4.0)) - 0.5) * z, rgb8("#e0a424"))
    rgb = layer(rgb, (seg(x, y, (2.8, 4.2), (9.8, 0.4)) - 0.42) * z, rgb8("#c88820"))
    # mouth
    if mouth == "smile":
        d = stroke_(x, y, [(-10.4, 10.4), (-8, 12.2), (-5, 12.4), (-1.8, 10.2)], 0.6)
    elif mouth == "small":
        d = stroke_(x, y, [(-9.0, 10.8), (-7, 11.5), (-4.6, 10.7)], 0.55)
    elif mouth == "o":
        d = ellipse(x, y, (-7.0, 11.2), 1.7, 1.9)
    else:                                                               # laugh
        d = np.maximum(ellipse(x, y, (-6.6, 9.6), 4.6, 4.0), 9.6 - y)
        rgb = layer(rgb, (d - 0.5) * z, rgb8("#8a2820"))
    rgb = layer(rgb, d * z, rgb8("#8a1c20"))
    if mouth == "laugh":
        rgb = layer(rgb, np.maximum(d, ellipse(x, y, (-6.4, 13.6), 2.6, 1.8)) * z, rgb8("#f06a60"))
        rgb = layer(rgb, np.maximum(d, y - 10.7) * z, rgb8("#fff4e0"))
    # a sprig of holly by the bun
    for a, b in (((3.5, -17), (-3.0, -20)), ((4.5, -17), (1.5, -23.5))):
        d = seg(x, y, a, b) - 1.9 * np.clip(1 - np.abs(np.hypot(x - a[0], y - a[1]) / 6.5 - 0.5) * 1.6, 0.1, 1)
        rgb = layer(rgb, (d - 0.5) * z, rgb8("#0a2018"))
        rgb = layer(rgb, d * z, ramp(FIR, 0.62 - 0.05 * (x + y + 18)))
        al = np.maximum(al, aa((d - 0.5) * z))
    for cx, cy in ((4.6, -17.6), (2.4, -16.2)):
        rgb = layer(rgb, (np.hypot(x - cx, y - cy) - 1.7) * z, ramp(RED, 0.72 - 0.16 * (x - cx + y - cy)))
    return rgb, al


def mrs_body(X, Y, knit=0, hands=True):
    """Mrs. Claus in her rocking chair, at rest, without her head. knit: the needles' beat 0..3."""
    o = dict(line=INKR, light=FIRELEFT)
    parts = []

    def add(d, cols, **k):
        parts.append((d, cols, {**o, **k}))
    cyc = GROUND - ROLL

    def runner(dx, dy, a0, a1):
        q = np.hypot(X - MX - dx, Y - cyc - dy)
        th = np.degrees(np.arctan2(X - MX - dx, Y - cyc - dy))
        d = np.maximum(np.abs(q - ROLL + 2.3) - 2.3, np.maximum(a0 - th, th - a1) * 2.6)
        return d
    # the far side of the chair
    add(runner(-15, -6, -12, 21), HONEY, r=3, bias=-0.34)
    add(taper(X, Y, (284, 650), (293, 584), 2.4, 2.2), HONEY, r=3, bias=-0.22)
    add(taper(X, Y, (243, 660), (240, 690), 2.2, 2.0), HONEY, r=3, bias=-0.3)
    add(taper(X, Y, (283, 655), (285, 691), 2.2, 2.0), HONEY, r=3, bias=-0.4)
    # spindles and the crest of the back, a quilt thrown over it
    for f in (0.2, 0.4, 0.6, 0.8):
        a, b = (284 + 14 * f, 652 + 6 * f), (293 + 17 * f, 590 + 6 * f)
        add(taper(X, Y, a, b, 1.3, 1.1), HONEY, r=2, bias=-0.16, outline=0.7)
    add(taper(X, Y, (299, 661), (311, 592), 2.7, 2.4), HONEY, r=3, bias=-0.02)
    crest = blob(X, Y, [(286, 592), (288, 581), (294, 576), (303, 576), (312, 582), (317, 590), (315, 599), (306, 596), (296, 592)])
    add(crest, HONEY, r=5, bias=0.04)
    # the seat, a cushion on it
    add(poly(X, Y, [(240, 659), (283, 651), (302, 660), (262, 670)]), HONEY, r=3, bias=-0.1)
    add(blob(X, Y, [(268, 656), (284, 650), (298, 654), (303, 661), (290, 667), (270, 669)]), SHAWL, r=5, bias=-0.1)
    # slippers and striped stockings
    def foot(x, y, b):
        leg = taper(X, Y, (x + 6, y - 14), (x + 3, y - 2), 4.2, 3.6)
        st = np.where(np.mod(Y * 0.96 + X * 0.2, 5.0) < 2.5, 0.0, 1.0)[..., None]
        add(leg, lerp(ramp(RED, 0.66 + b - 0.04 * (X - x - 4)), ramp(WHITE, 0.72 + b - 0.04 * (X - x - 4)), st))
        add(blob(X, Y, [(x - 11, y + 1), (x - 8, y - 4), (x, y - 5), (x + 7, y - 4), (x + 8, y + 2), (x, y + 4), (x - 8, y + 4)]), SHAWL, r=3.4, bias=0.10 + b)
        add(np.hypot(X - x + 9.4, Y - y + 3.4) - 2.3, WHITE, r=2, bias=0.1)
    foot(219, 692, 0.02)
    foot(236, 698, 0.04)
    # the skirt: falls from her knees in deep folds
    skirt = blob(X, Y, [(296, 648), (299, 660), (283, 670), (272, 684), (268, 693), (252, 694), (236, 690), (222, 685), (217, 674), (219, 658), (228, 646), (246, 641), (272, 638)])
    fan = np.arctan2(X - 243, np.maximum(Y - 618, 1))
    fold = np.sin(fan * 26 + 0.8 * np.sin(Y * 0.09)) * smooth(650, 676, Y)
    t = relief(skirt, 13, FIRELEFT) * 0.80 + 0.10 + 0.17 * fold - 0.0040 * np.clip(X - 262, 0, 60)
    add(skirt, RED, tone=steps(t, 9, 0.5))
    hem = np.maximum(skirt, -(skirt + 4.2) ) + 99.0 * ((Y < 682) | (X > 258))
    add(hem, WHITE, tone=0.30 + 0.35 * fold + 0.42 * relief(skirt, 9, FIRELEFT), outline=0.4)
    # the apron, linen, a frill round it
    ap = blob(X, Y, [(262, 641), (259, 656), (257, 672), (255, 684), (241, 685), (227, 680), (224, 668), (227, 652), (238, 645), (252, 641)])
    fr = np.sin(np.arctan2(Y - 664, X - 243) * 30)
    add(ap - 1.6 - 0.9 * fr, LINEN, tone=0.52 + 0.20 * fr + 0.40 * (relief(ap, 9, FIRELEFT) - 0.5), outline=0.7)
    t = relief(ap, 12, FIRELEFT) * 0.72 + 0.24 + 0.11 * np.sin(fan * 22 + 1.5) * smooth(650, 672, Y)
    add(ap, LINEN, tone=t, outline=0.0)
    # the body
    torso = blob(X, Y, [(262, 610), (280, 609), (293, 618), (298, 634), (298, 654), (278, 656), (256, 648), (250, 634), (252, 620)])
    add(torso, RED, r=12, bias=-0.04)
    # far arm
    add(union(taper(X, Y, (257, 623), (246, 638), 7.0, 5.4), taper(X, Y, (246, 638), (243, 640), 5.4, 4.6)), RED, r=6, bias=0.06)
    # shawl: knitted, over both shoulders, a brooch
    sh = blob(X, Y, [(258, 610), (272, 606), (288, 611), (299, 624), (301, 640), (295, 646), (286, 640), (276, 634), (266, 640), (260, 645), (253, 636), (248, 626), (250, 616)])
    kn = 0.0
    edge = np.abs(sh + 3.2) - 0.8
    add(sh, SHAWL, tone=relief(sh, 11, FIRELEFT) * 0.86 + 0.10 + kn + 0.20 * (edge < 0) - 0.16 * smooth(0.55, 1, np.sin(np.arctan2(Y - 604, X - 268) * 11)) * smooth(612, 622, Y))
    add(np.maximum(stroke_(X, Y, [(268, 611), (263, 624), (261, 642)], 0.7), sh), SHAWL, tone=0.1 * np.ones(X.shape), outline=0)
    add(blob(X, Y, [(253, 611), (262, 607), (270, 612), (263, 619), (255, 618)]), WHITE, r=4, bias=0.1, outline=0.6)
    add(circle(X, Y, (261, 620), 2.6), GOLD, r=2.4, bias=0.12, outline=0.6)
    # the knitting: hangs from the needles across her lap and down past her knee
    ku = [(0.0, 0.0), (0.7, -0.6), (0.2, -1.0), (-0.6, -0.4)][knit % 4] if hands else (0.0, 0.0)
    hn, hf = (258 + ku[0], 640 + ku[1]), (243 - ku[0] * 0.8, 638 - ku[1])
    P = curve([(251, 640), (243, 649), (234, 656), (229, 668), (227, 683)], 6)
    d, a, side = F.along(X, Y, P)
    wd = 8.2 + 1.2 * np.sin(a * 0.12)
    sc = d - wd
    sc = np.maximum(sc, 2.0 - a)
    sc = np.where(Y > 640, sc, np.maximum(sc, 640 - Y))
    band = np.mod(a, 13.0) < 6.5
    rib = np.sin(side * 1.9 + 0.6 * np.sin(a * 2.4))
    t = 0.60 + 0.03 * rib - 0.030 * side * 1.0
    col = np.where(band[..., None], ramp(RED, t + 0.06), ramp(WHITE, t + 0.14))
    add(sc, col, outline=0.9)
    # needles
    for a_, b_ in (((hn[0] + 5, hn[1] - 10), (hf[0] - 3, hf[1] + 6)), ((hf[0] - 5, hf[1] - 10), (hn[0] + 1, hn[1] + 6))):
        add(seg(X, Y, a_, b_) - 0.62, GOLD, tone=0.82 * np.ones(X.shape), outline=0.7)
        add(circle(X, Y, a_, 1.5), RED, r=1.5, bias=0.2, outline=0.5)
    # hands
    for (hx, hy), b in ((hf, 0.10), (hn, 0.02)):
        h = blob(X, Y, [(hx - 5, hy + 1), (hx - 4, hy - 3.4), (hx + 1, hy - 4.4), (hx + 5, hy - 2), (hx + 5, hy + 2.8), (hx, hy + 4)])
        add(h, SKIN, r=4, bias=b, line=(0.30, 0.07, 0.05))
        for k in (0, 1):
            add(np.maximum(seg(X, Y, (hx - 5, hy - 0.6 + 2.1 * k), (hx - 1, hy - 0.9 + 2.1 * k)) - 0.35, h), SKIN, tone=0.22 * np.ones(X.shape), outline=0)
    # near arm, over it all: a full sleeve, a white cuff
    el = (289, 646)
    up_ = taper(X, Y, (288, 625), el, 9.4, 7.6)
    lo_ = taper(X, Y, el, (268, 643), 7.4, 5.2)
    arm = F.melt(up_, lo_, 4)
    t = relief(arm, 8, FIRELEFT) * 0.85 + 0.08 + 0.09 * np.sin((X * 0.5 + Y) * 0.7) * smooth(-1, -5, arm)
    add(np.maximum(arm, 636 + 0.42 * (X - 288) - 0.02 * (X - 288) ** 2 - Y), RED, tone=steps(t, 9, 0.5))
    add(taper(X, Y, (266.6, 638.2), (268.8, 646.2), 3.0, 3.0), WHITE, r=3.2, bias=0.16)
    # the near side of the chair
    rail = stroke_(X, Y, [(306, 640), (292, 652), (274, 654), (262, 653), (256, 655)], 2.6, 3.0)
    add(taper(X, Y, (262, 655), (262, 692), 2.3, 2.7), HONEY, r=3, bias=0.08)
    for y in (662, 676, 684):
        add(ellipse(X, Y, (262, y), 3.8, 1.7), HONEY, r=2, bias=0.14, outline=0.5)
    add(taper(X, Y, (300, 661), (302, 692), 2.4, 2.7), HONEY, r=3, bias=-0.12)
    add(taper(X, Y, (262, 680), (301, 681), 1.5, 1.5), HONEY, r=2, bias=-0.08, outline=0.6)
    add(rail, HONEY, r=3.4, bias=0.16)
    add(runner(0, 0, -14.5, 18.5), HONEY, r=3, bias=0.10)
    return figure(parts, X, Y, outline=0.9, line_=INKR, tones=6)


def fig_light(X, Y):
    """The light on somebody who sits by the fire: hot on the left, wine-dark on the right."""
    k = smooth(318, 214, X)[..., None]
    return (np.array([0.66, 0.50, 0.52], np.float32) * (1 - k) + np.array([1.14, 0.98, 0.80], np.float32) * k)


BODIES = {}


def mrs_pose(X, Y, rock=0.0, eyes="down", mouth="smile", knit=0, nod=0.0, brow=0.0):
    """She and the chair, rolled by rock degrees. The body is drawn once and TURNED BY WHOLE PIXELS, so a step of the
    rocking changes only what has edges; the head stays upright and moves by whole pixels too."""
    key = (X.shape, float(X[0, 0]), float(Y[0, 0]), knit % 3)
    if key not in BODIES:
        rgb, a = mrs_body(X, Y, knit % 3)
        a = np.clip(a, 0, 1)
        d = F.Scene.down(a)
        BODIES[key] = (F.Scene.down(rgb * a[..., None]) / np.maximum(d, 1e-3)[..., None], np.where(d > 0.5, 1.0, np.where(d > 0.2, d, 0)))
    c, d = BODIES[key]
    x, y = X[::2, ::2] + 0.25, Y[::2, ::2] + 0.3
    u, v = unroll(x, y, rock)
    i, j = np.round((v - y[0, 0]) / 1.2).astype(int), np.round(u - x[0, 0]).astype(int)
    ok = (i >= 0) & (i < d.shape[0]) & (j >= 0) & (j < d.shape[1])
    i, j = np.clip(i, 0, d.shape[0] - 1), np.clip(j, 0, d.shape[1] - 1)
    rgb, al = c[i, j], np.where(ok, d[i, j], 0)
    rgb, al = np.repeat(np.repeat(rgb, 2, 0), 2, 1), np.repeat(np.repeat(al, 2, 0), 2, 1)
    hx, hy = roll((262, 591 + nod), rock)
    hr, ha = mrs_head(X, Y, (hx, hy), eyes, mouth, brow=brow)
    sd = np.hypot((X - round(hx) - 2) / 13, (Y - hy - 19) / 5.5) < 1    # her chin's shadow on the shawl
    rgb = np.where((sd & (Y > hy + 6))[..., None], rgb * 0.62, rgb)
    rgb = rgb * (1 - ha[..., None]) + hr * ha[..., None]
    q = rgb * np.round(fig_light(X, Y) * 14) / 14
    return np.clip(q / (1 + 0.22 * np.maximum(q - 0.6, 0)), 0, 1), np.maximum(al, ha)


# ------------------------------------------------------------------------------- the room's furniture --
def garland(p, pts, fat=0.8, seed=2, berries=True, cols=FIR, bb=None, lit=1.15):
    """Fir twigs tied along a line, berries and cones among them."""
    rng = np.random.default_rng(seed)
    L = []
    c = curve(pts, 8)
    n = int(sum(math.dist(a, b) for a, b in zip(c, c[1:])) / (1.5 * fat))
    P = [c[int(i * (len(c) - 1) / n)] for i in range(n)]
    for i, (x, y) in enumerate(P):
        a, b = c[max(0, int(i * (len(c) - 1) / n) - 1)], c[min(len(c) - 1, int(i * (len(c) - 1) / n) + 1)]
        th = math.atan2(b[1] - a[1], b[0] - a[0])
        for j in range(5):
            q = th + rng.uniform(-1.5, 1.5) + (math.pi if rng.random() < 0.35 else 0)
            ln = 5.2 * fat * rng.uniform(0.7, 1.25)
            e = (x + ln * math.cos(q), y + ln * math.sin(q) + 1.0 * fat)
            tone = 0.18 + 0.12 * j - 0.26 * math.sin(q) + rng.uniform(-0.08, 0.08)
            L.append((((x, y), e), 1.0 * fat, tone, 0))
    xs, ys = [q[0] for q in c], [q[1] for q in c]
    strokes(p, bb or (min(xs) - 9, min(ys) - 9, max(xs) + 9, max(ys) + 9), L, cols, lit=lit)
    if berries:
        for i in range(3, n, 9):
            x, y = P[i]
            for k in range(rng.integers(1, 4)):
                bx, by = x + rng.uniform(-2.5, 2.5), y + rng.uniform(-2, 2.5)
                p.solid((bx - 4, by - 4, bx + 4, by + 4), lambda X, Y: circle(X, Y, (bx, by), 1.55 * max(fat, 0.75)), RED, r=1.6, bias=0.22, light=(-0.5, -0.8), outline=0.5)


def bow(X, Y, c, z=1.0, cols=RED):
    """Parts of a ribbon bow for figure()."""
    x, y = (X - c[0]) / z, (Y - c[1]) / z
    out = []
    for sg in (-1, 1):
        t = blob(x, y, [(0, 0), (sg * 4, 5), (sg * 7, 12), (sg * 4.4, 11), (sg * 2.6, 13), (sg * 0.6, 5)], 4)
        out.append((t * z, cols, dict(r=2.5 * z, bias=-0.08)))
    for sg in (-1, 1):
        l_ = blob(x, y, [(0, 0), (sg * 3.5, -4.6), (sg * 8.5, -5.2), (sg * 9.6, -0.6), (sg * 7, 3.2), (sg * 3, 2.2)], 4)
        out.append((l_ * z, cols, dict(r=3 * z, bias=0.12)))
        i_ = ellipse(x, y, (sg * 6.2, -1.0), 2.0, 1.5)
        out.append((i_ * z, cols, dict(tone=0.16 * np.ones(X.shape), outline=0)))
    out.append((ellipse(x, y, (0, -0.4), 2.2, 2.4) * z, cols, dict(r=2 * z, bias=0.2)))
    return out


def gift_parts(X, Y, x0, y0, x1, y1, paper, ribbon, top=6.0, kind="plain", accent=None, tie=True):
    """A wrapped box: its front, its top seen from above, ribbon and bow. (x0, y0): the front's upper left."""
    k = 0.10
    f = box(X, Y, x0, y0, x1, y1, 0.8)
    s_ = (x1 - x0) * 0.10
    t = poly(X, Y, [(x0, y0), (x0 + s_, y0 - top), (x1 - s_, y0 - top), (x1, y0)])
    tone = 0.50 - 0.16 * (Y - y0) / (y1 - y0) + 0.10 * (X - x0) / (x1 - x0)
    acc = accent or GOLD
    fr, tp = ramp(paper, tone), ramp(paper, tone * 0 + 0.74)
    if kind == "dots":
        u, v = np.mod(X - x0 + 3.2 * np.mod(np.floor((Y - y0) / 4.6), 2), 6.4) - 3.2, np.mod(Y - y0, 4.6) - 2.3
        fr = np.where((np.hypot(u, v) < 1.25)[..., None], ramp(acc, tone + 0.25), fr)
    elif kind == "stripe":
        fr = np.where((np.mod(X - x0, 6.0) < 2.4)[..., None], ramp(acc, tone + 0.2), fr)
        tp = np.where((np.mod((X - (x0 + x1) / 2) * (1 + 0.012 * (y0 - Y)) + 99, 6.0) < 2.4)[..., None], ramp(acc, tone * 0 + 0.85), tp)
    elif kind == "check":
        a, b = np.mod(X - x0, 7) < 2.5, np.mod(Y - y0, 6) < 2.2
        fr = np.where((a ^ b)[..., None], ramp(acc, tone), fr)
        fr = np.where((a & b)[..., None], ramp(acc, tone - 0.18), fr)
    elif kind == "star":
        u, v = np.mod(X - x0, 9) - 4.5, np.mod(Y - y0, 8) - 4
        q, th = np.hypot(u, v), np.arctan2(v, u)
        fr = np.where((q < 1.7 + 1.0 * np.cos(th * 5 + 1.57))[..., None], ramp(acc, tone + 0.25), fr)
    out = [(f, fr, dict(outline=0.9)), (t, tp, dict(outline=0.9))]
    mx = (x0 + x1) / 2
    if tie:
        rw = max(1.5, (x1 - x0) * 0.065)
        out += [(np.maximum(np.abs(X - mx) - rw, f + 0.3), ramp(ribbon, tone + 0.18), dict(outline=0.4)),
                (np.maximum(np.abs(X - mx) - rw * 0.92, t + 0.2), ramp(ribbon, tone * 0 + 0.85), dict(outline=0.3))]
        out += bow(X, Y, (mx, y0 - top * 0.62), max(0.62, (x1 - x0) / 34.0), ribbon)
    return out


def shadow_at(p, x, y, a, b, k=0.6):
    w = p.s.win(x - a * 1.3, y - b * 1.6, x + a * 1.3, y + b * 1.6)
    X, Y = p.s.grid(w)
    p.s.shade(w, k * np.clip(1.25 - np.hypot((X - x) / a, (Y - y) / b), 0, 1), (0.05, 0.012, 0.02))


def gifts_under_tree(p):
    s = p.s
    for x0, y0, x1, y1, a, b, tp, kind, acc in (
            (2, 672, 27, 703, CRIM, GOLD, 7, "star", GOLD), (64, 676, 88, 702, BLUE, WHITE, 6, "star", WHITE),
            (24, 690, 47, 711, LINEN, RED, 6, "stripe", RED), (70, 694, 101, 712, FIR, GOLD, 6, "check", RED),
            (-8, 697, 19, 717, SHAWL, RED, 6, "dots", WHITE), (45, 700, 68, 717, RED, WHITE, 6, "dots", WHITE)):
        shadow_at(p, (x0 + x1) / 2 - 2, y1, (x1 - x0) * 0.62, 4.5, 0.8)
        w = s.win(x0 - 4, y0 - 24, x1 + 4, y1 + 4)
        X, Y = s.grid(w)
        rgb, al = figure(gift_parts(X, Y, x0, y0, x1, y1, a, b, tp, kind, acc), X, Y, outline=0.9, line_=INKR, light=(0.7, -0.7))
        p.put(w, rgb * 1.12, al)


def stocking(p, x, y, z, cols, kind, seed=0):
    """Hung by its loop from a peg at (x, y), full to the brim."""
    s = p.s
    w = s.win(x - 14 * z, y - 9 * z, x + 15 * z, y + 32 * z)
    X, Y = s.grid(w)
    u, v = (X - x) / z, (Y - y) / z
    p.drop((x - 16 * z, y - 2, x + 18 * z, y + 40 * z), lambda X, Y: ellipse(X, Y, (x + 1, y + 16 * z), 8 * z, 15 * z), 2, 4, 8, 0.6)
    leg = blob(u, v, [(-4.6, 4), (4.8, 4), (5.2, 14), (7.4, 19), (10.4, 23), (8.4, 28), (1, 28.6), (-4.4, 25), (-5.4, 15)], 6)
    t = relief(leg * z, 6 * z, (-0.6, -0.6)) * 0.85 + 0.10
    if kind == "stripe":
        col = np.where((np.mod(v + 0.25 * u, 6.0) < 3.0)[..., None], ramp(cols, t), ramp(WHITE, t))
    elif kind == "argyle":
        a = (np.abs(np.mod(u + 4, 8) - 4) + np.abs(np.mod(v, 9) - 4.5) * 0.9) < 2.6
        col = np.where(a[..., None], ramp(GOLD, t + 0.05), ramp(cols, t))
    elif kind == "flake":
        a = np.minimum(np.abs(np.abs(u) - np.abs(np.mod(v + 1, 8) - 4)), 9) < 0.7
        col = np.where(a[..., None], ramp(WHITE, t + 0.05), ramp(cols, t))
    else:
        a = (np.hypot((u - 0.4) / 1.5, v - 14) < 2.0) | ((np.abs(u + 3.2) < 1.2 - 0.6 * (u + 3.2)) & (np.abs(v - 14) < 1.8 * (-(u + 2.0)) / 1.4))
        col = np.where(a[..., None], ramp(WHITE, t + 0.05), ramp(cols, t))
    parts = [(np.abs(np.hypot(u, v - 1.0) - 1.8) * z - 0.6, RED, dict(tone=0.5 * np.ones(u.shape), outline=0.4))]
    if seed == 1:                                                       # a candy cane and a parcel look out
        cane = stroke_(u, v, [(-1.5, 4), (-2.0, -3.5), (-0.6, -6.4), (2.0, -5.6), (2.2, -3.4)], 1.1)
        parts.append((cane * z, np.where((np.mod(u * 0.8 + v, 2.6) < 1.3)[..., None], ramp(RED, 0.6 + 0 * u), ramp(WHITE, 0.85 + 0 * u)), dict(outline=0.6)))
        parts.append((box(u, v, 0.6, -1.4, 4.4, 5) * z, BLUE, dict(tone=0.62 + 0 * u, outline=0.6)))
    elif seed == 2:                                                     # a teddy
        for e in (-2.6, 2.6):
            parts.append((circle(u, v, (e, -3.6), 1.5) * z, HONEY, dict(r=2, bias=0, outline=0.6)))
        parts.append((circle(u, v, (0, -0.8), 3.7) * z, HONEY, dict(r=4, bias=0.1, outline=0.6)))
        parts.append((ellipse(u, v, (0, 0.6), 1.7, 1.3) * z, LINEN, dict(tone=0.7 + 0 * u, outline=0)))
        for e in (-1.5, 1.5, 0):
            parts.append((circle(u, v, (e, -1.6 + 1.7 * (e == 0)), 0.6) * z, RED, dict(tone=0 * u, outline=0)))
    elif seed == 3:
        parts.append((circle(u, v, (-1.5, 1.0), 3.0) * z, RED, dict(r=3, bias=0.15, outline=0.6)))
        parts.append((circle(u, v, (2.6, 1.6), 2.4) * z, GOLD, dict(r=3, bias=0.1, outline=0.6)))
    parts += [(leg * z, col, {}), (np.maximum(ellipse(u, v, (0.4, 24), 7, 6), leg + 0.4) * z + 99 * (u > -1.2), cols, dict(tone=t * 0.8, outline=0.3)),
              (box(u, v, -6.4, 2.0, 6.4, 8.4, 2.4) * z, WHITE, dict(r=3 * z, bias=0.05 + 0.10 * (noise(X, Y, 1.7, seed) - 0.5)))]
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.7))
    p.put(w, rgb * 1.2, al)


def candle(p, x, y, h, stick=True):
    """Beeswax in a brass stick, foot at y. The flame is a run."""
    s = p.s
    w = s.win(x - 9, y - h - 12, x + 9, y + 3)
    X, Y = s.grid(w)
    parts = []
    b = y
    if stick:
        parts = [(ellipse(X, Y, (x, y - 1), 5.2, 1.8), BRASS, dict(r=2, bias=0)), (taper(X, Y, (x, y - 2), (x, y - 8), 2.2, 1.1), BRASS, dict(r=2, bias=0.05)),
                 (ellipse(X, Y, (x, y - 5), 2.2, 1.1), BRASS, dict(r=2, bias=0.15)), (ellipse(X, Y, (x, y - 8.6), 3.6, 1.3), BRASS, dict(r=2, bias=0.15))]
        b = y - 9
    wax = box(X, Y, x - 1.9, b - h, x + 1.9, b, 0.8)
    parts.append((wax, LINEN, dict(tone=np.clip(0.98 - 0.35 * (Y - b + h) / h - 0.08 * (X - x), 0, 1))))
    parts.append((np.maximum(np.abs(X - x) - 0.45, np.abs(Y - b + h + 1) - 1.4), IRON, dict(tone=0.2 + 0 * X, outline=0)))
    rgb, al = figure(parts, X, Y, outline=0.7, line_=INKR, light=(-0.5, -0.8))
    p.put(w, rgb, al, 0.6)
    p.wicks.append((x, b - h - 2))


def clock(p, x, y):
    """A small walnut clock, five minutes to midnight. y: its foot."""
    s = p.s
    w = s.win(x - 16, y - 27, x + 16, y + 2)
    X, Y = s.grid(w)
    c = (x, y - 12.5)
    case = blob(X, Y, [(x - 13, y - 2.5), (x - 11, y - 10), (x - 9.5, y - 19), (x, y - 24), (x + 9.5, y - 19), (x + 11, y - 10), (x + 13, y - 2.5)], 6)
    q = np.hypot(X - c[0], Y - c[1])
    parts = [(np.minimum(np.maximum(case, Y - y + 2), box(X, Y, x - 14, y - 4, x + 14, y, 1)), WOOD, dict(r=4, bias=0.12)), (circle(X, Y, (x, y - 25), 1.8), BRASS, dict(r=2, bias=0.2)),
             (q - 8.4, BRASS, dict(r=1.6, bias=0.1, outline=0.6)), (q - 6.9, LINEN, dict(tone=0.92 - 0.03 * (X - x + Y - y), outline=0.3))]
    for k in range(12):
        a = TAU * k / 12
        parts.append((circle(X, Y, (c[0] + 5.4 * math.sin(a), c[1] - 5.4 * math.cos(a)), 0.55 if k % 3 else 0.8), WOOD, dict(tone=0 * X, outline=0)))
    for a, ln in ((TAU * 11 / 12, 4.8), (TAU * 11.9 / 12, 3.4)):
        parts.append((seg(X, Y, c, (c[0] + ln * math.sin(a), c[1] - ln * math.cos(a))) - 0.62, WOOD, dict(tone=0 * X, outline=0)))
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.8))
    p.put(w, rgb * 1.05, al)


def wreath(p, x, y, r):
    s = p.s
    p.drop((x - r - 14, y - r - 10, x + r + 14, y + r + 16), lambda X, Y: np.abs(np.hypot(X - x, Y - y) - r) - 4, 2, 5, 7, 0.7)
    garland(p, [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi / 2 + TAU, 16)], 0.95, 9, lit=1.0, cols=["#06180f", "#0e3020", "#1a5232", "#2e7a40", "#58a44c", "#a0d468", "#d8f4a0"])
    w = s.win(x - 14, y + r - 9, x + 14, y + r + 18)
    X, Y = s.grid(w)
    rgb, al = figure(bow(X, Y, (x, y + r + 0.5), 1.05), X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.8))
    p.put(w, rgb * 1.25, al)


def portrait(p, x, y):
    """Himself, in oils, a good deal slimmer, in an oval gilt frame."""
    s = p.s
    p.drop((x - 14, y - 16, x + 16, y + 22), lambda X, Y: ellipse(X, Y, (x, y), 10, 13), 2, 3, 6, 0.6)
    w = s.win(x - 13, y - 16, x + 13, y + 16)
    X, Y = s.grid(w)
    d = ellipse(X, Y, (x, y), 10.5, 13.5)
    parts = [(d, GOLD, dict(r=3, bias=-0.02)), (d + 2.8, FIR, dict(tone=0.30 - 0.02 * (Y - y), outline=0.5))]
    m = lambda q: np.maximum(q, d + 3.0)  # noqa: E731
    parts += [(m(blob(X, Y, [(x - 7, y + 12), (x - 5, y + 5), (x, y + 3), (x + 5, y + 5), (x + 7, y + 12)])), RED, dict(r=5, bias=0.05, outline=0.4)),
              (m(ellipse(X, Y, (x, y - 1), 3.4, 4)), SKIN, dict(r=4, bias=0.1, outline=0.4)),
              (m(blob(X, Y, [(x - 3.6, y - 0.4), (x, y + 1.4), (x + 3.6, y - 0.4), (x + 3, y + 5), (x, y + 7), (x - 3, y + 5)])), WHITE, dict(r=3, bias=0.12, outline=0.3)),
              (m(blob(X, Y, [(x - 4, y - 3.5), (x - 1, y - 8.6), (x + 4, y - 7), (x + 6, y - 2), (x + 3.6, y - 3.5)])), RED, dict(r=3, bias=0.1, outline=0.4)),
              (m(seg(X, Y, (x - 3.4, y - 3.4), (x + 3.4, y - 3.4)) - 1.0), WHITE, dict(r=2, bias=0.1, outline=0.3)),
              (circle(X, Y, (x - 1.4, y - 1.2), 0.55), WOOD, dict(tone=0 * X, outline=0)), (circle(X, Y, (x + 1.4, y - 1.2), 0.55), WOOD, dict(tone=0 * X, outline=0))]
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.8))
    p.put(w, rgb * 1.3, al)


def warming_pan(p, x, y):
    """Copper on a long handle, on its peg."""
    s = p.s
    p.drop((x - 14, y - 4, x + 18, y + 62), lambda X, Y: circle(X, Y, (x, y + 33), 10), 3, 4, 7, 0.6)
    w = s.win(x - 14, y - 4, x + 14, y + 58)
    X, Y = s.grid(w)
    q = np.hypot(X - x, Y - y - 33)
    parts = [(circle(X, Y, (x, y), 2.2), WOOD, dict(r=2)), (taper(X, Y, (x, y + 2), (x, y + 24), 1.2, 1.7), WOOD, dict(r=2, bias=0.15)),
             (q - 11, COPPER, dict(tone=np.clip(0.46 + 0.020 * (X - x) - 0.012 * (Y - y - 33) + 0.16 * (np.abs(q - 9) < 0.8) - 0.18 * (np.abs(q - 7.4) < 0.7) + 0.5 * np.exp(-(np.hypot(X - x - 4, (Y - y - 29)) / 2.6) ** 2), 0, 1)))]
    for k in range(8):
        a = TAU * k / 8
        parts.append((circle(X, Y, (x + 4.2 * math.cos(a), y + 33 + 4.2 * math.sin(a)), 0.6), COPPER, dict(tone=0.08 + 0 * X, outline=0)))
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=(0.5, -0.7))
    p.put(w, rgb * 1.3, al)


STOOL = (113.0, 664.0)                          # the middle of its top


def stool(p):
    """A three-legged stool: a plate of cookies, a mug of milk. (The cookies on top belong to the hook's clip.)"""
    s = p.s
    x, y = STOOL
    shadow_at(p, x - 4, y + 33, 17, 4.5, 0.75)
    w = s.win(x - 20, y - 20, x + 20, y + 38)
    X, Y = s.grid(w)
    parts = [(taper(X, Y, (x + 2, y + 2), (x + 3, y + 26), 1.9, 1.5), WOOD, dict(r=2, bias=-0.05)), (taper(X, Y, (x - 10, y + 2), (x - 14, y + 32), 2.2, 1.7), WOOD, dict(r=2, bias=0.05)),
             (taper(X, Y, (x + 10, y + 2), (x + 14, y + 32), 2.2, 1.7), WOOD, dict(r=2, bias=0.2)), (ellipse(X, Y, (x, y + 3), 16, 4.4), WOOD, dict(tone=0.30 + 0.012 * (X - x))),
             (ellipse(X, Y, (x, y), 16, 4.4), HONEY, dict(tone=0.62 + 0.012 * (X - x) + 0.16 * (noise(X, Y, (9, 1.2), 3) - 0.5), outline=0.4))]
    parts += [(ellipse(X, Y, (x + 3, y - 1.2), 10.4, 2.9), WHITE, dict(tone=0.70 + 0.02 * (X - x))), (ellipse(X, Y, (x + 3, y - 1.9), 7.6, 1.8), BLUE, dict(tone=0.62 + 0 * X, outline=0))]
    mug = box(X, Y, x - 14, y - 11, x - 6, y + 1.0, 1.4)
    parts += [(np.abs(ellipse(X, Y, (x - 14.4, y - 5), 2.6, 3.2)) - 0.8, RED, dict(tone=0.45 + 0 * X)), (mug, RED, dict(tone=0.52 + 0.05 * (X - x + 10))), (ellipse(X, Y, (x - 10, y - 11), 4, 1.3), WHITE, dict(tone=0.9 + 0 * X, outline=0.4))]
    parts += [cookie(X, Y, x - 1.5, y - 3.4, 4.1), cookie(X, Y, x + 7.0, y - 3.4, 4.1)]
    parts = [q for g in parts for q in (g if isinstance(g, list) else [g])]
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=(0.6, -0.7))
    p.put(w, rgb * 1.1, al, 0.8)


def cookie(X, Y, x, y, r, flat=0.52, light=0.0):
    """Lying on a plate (flat 0.5) or hanging from a hook (flat 1): brown, with chocolate."""
    d = ellipse(X, Y, (x, y), r, r * flat)
    out = [(d, HONEY, dict(r=2, bias=-0.02 + light, outline=0.7))]
    for a, b in ((-0.4, -0.2), (0.35, -0.35), (0.1, 0.35), (0.6, 0.2)) + (((-0.1, -0.62), (-0.55, 0.38)) if flat > 0.9 else ()):
        out.append((circle(X, Y, (x + a * r, y + b * r * flat), 0.7 + 0.35 * (flat > 0.9)), WOOD, dict(tone=0.05 + 0 * X, outline=0)))
    return out


def basket(p, x, y):
    """Her wool: a willow basket of balls. y: its foot."""
    s = p.s
    shadow_at(p, x + 3, y, 17, 4, 0.75)
    w = s.win(x - 17, y - 26, x + 17, y + 3)
    X, Y = s.grid(w)
    parts = []
    for bx, by, r, c in ((x - 7, y - 15, 6, CRIM), (x + 7, y - 15, 6, WHITE), (x, y - 18, 6.6, RED), (x + 11, y - 12, 4, SHAWL)):
        q = np.hypot(X - bx, Y - by)
        tw = 0.10 * np.sin((X - bx) * 1.5 + (Y - by) * 1.1 + 2.0 * np.sin((Y - by) * 0.45))
        parts.append((q - r, c, dict(tone=relief(q - r, r, FIRELEFT) * 0.8 + 0.16 + tw)))
    b = blob(X, Y, [(x - 13, y - 12), (x + 13, y - 12), (x + 11, y - 1), (x, y + 0.5), (x - 11, y - 1)], 5)
    row = np.floor((Y - y) / 2.6)
    weave = np.sin((X - x) * 1.5 + math.pi * np.mod(row, 2))
    parts.append((np.maximum(b, y - 13 - Y), HONEY, dict(tone=0.36 + 0.16 * weave - 0.014 * (X - x) - 0.10 * (np.mod(Y - y, 2.6) < 0.7))))
    parts.append((ellipse(X, Y, (x, y - 12), 13.6, 1.9), HONEY, dict(tone=0.55 + 0.18 * np.sin((X + Y) * 1.6) - 0.012 * (X - x), outline=0.6)))
    rgb, al = figure(parts, X, Y, outline=0.8, line_=INKR, light=FIRELEFT)
    p.put(w, rgb * 1.5, al)


def dress_tree(p, tips):
    """Beads, balls, canes, a bird; the lights are runs and come later."""
    s = p.s
    cx, foot, tip, half = TREE
    w = s.win(0, 480, 112, 700)
    X, Y = s.grid(w)
    p.beads = []
    for y, sag in ((534, 8), (565, 10), (598, 12), (632, 13), (662, 12)):
        c = curve(swag(cx, foot, tip, half, y, sag), 3)
        d, a, _ = F.along(X, Y, c)
        b = np.hypot(d, (np.mod(a, 3.2) - 1.6)) - 1.35
        s.shade(w, 0.45 * aa(d - 2.4), (0.01, 0.04, 0.03))
        p.put(w, ramp(GOLD, 0.62 - 0.22 * d + 0.004 * (X - 40)), aa(b), 0.5)
        p.beads.append(c)
    R, G_, B_, S_ = RED, GOLD, BLUE, ["#3c3448", "#7c7488", "#b8b0c0", "#e8e4ec", "#ffffff"]
    for x, y, r, c in ((38, 527, 3.4, R), (59, 541, 3.6, B_), (44, 555, 3.8, G_), (66, 571, 4.0, R), (30, 573, 4.0, S_), (50, 588, 4.4, R), (20, 604, 4.2, G_), (74, 603, 4.3, S_),
                       (38, 617, 4.6, B_), (60, 623, 4.8, G_), (84, 634, 4.6, R), (14, 637, 4.6, R), (44, 648, 5.0, R), (69, 655, 4.8, B_), (24, 661, 4.8, S_), (92, 662, 4.4, G_)):
        ball(p, x, y, r, c)
    for x, y, f in ((74, 584, 1), (27, 592, -1), (55, 604, 1), (80, 648, -1), (31, 636, 1)):                  # candy canes
        w2 = s.win(x - 7, y - 9, x + 7, y + 10)
        X2, Y2 = s.grid(w2)
        u, v = (X2 - x) * f, Y2 - y
        d = stroke_(u, v, [(-0.5, 7), (-0.8, -2.0), (0.2, -5.4), (3.0, -5.4), (3.4, -2.6)], 1.3)
        rgb, al = figure([(d, np.where((np.mod(u * 0.7 + v, 3.2) < 1.6)[..., None], ramp(RED, 0.62 + 0 * u), ramp(WHITE, 0.8 + 0 * u)), {})], X2, Y2, outline=0.6, line_=INKR)
        p.put(w2, rgb, al, 0.4)


def star(X, Y, c, r, inner=0.44, pts=5):
    q, th = np.hypot(X - c[0], Y - c[1]), np.arctan2(X - c[0], -(Y - c[1]))
    a = np.abs(np.mod(th * pts / TAU + 0.5, 1.0) - 0.5) * 2              # 0 at a point, 1 between
    x, y = q * np.cos(a * math.pi / pts), q * np.sin(a * math.pi / pts)
    ix, iy = r * inner * math.cos(math.pi / pts), r * inner * math.sin(math.pi / pts)
    nx, ny = iy, r - ix
    return (x - r) * nx / math.hypot(nx, ny) + y * ny / math.hypot(nx, ny), th, a


def joists(p):
    """The loft's floor seen from under it: one great beam, and the sawn ends of the joists that lie on it."""
    s = p.s
    for x in (6, 40, 74, 246, 280, 314):
        w = s.win(x - 14, 478, x + 14, 508)
        X, Y = s.grid(w)
        s.shade(w, 0.7 * np.clip(1.4 - np.hypot(X - x - 1, Y - 497) / 11, 0, 1))
        s.paint(w, (0.05, 0.015, 0.02), aa(circle(X, Y, (x, 492), 9.0)))
        rgb, a = endgrain(X, Y, (x, 492), 8.2, x + 3)
        p.put(w, rgb * 1.3, a)
    w = s.win(0, 468, 320, 489)
    X, Y = s.grid(w)
    rgb = logs(X, Y, [466, 486], 21, WOOD, 1.0)
    p.put(w, rgb * 1.1, (Y < 486))
    s.paint(w, (0.03, 0.01, 0.015), (Y >= 485.4) * 0.9)
    w = s.win(0, 487, 320, 500)
    s.shade(w, 0.6 * smooth(499, 487, s.grid(w)[1]))

# ------------------------------------------------------------------------------------------- the fire --
FLAME = ["#4a0c08", "#9c1c08", "#dc4208", "#fc8214", "#ffbe34", "#ffec84", "#fffbe0"]
BED = 646.0


def firelogs(p):
    """Three logs on brass-headed dogs over a bed of coals: what stands still behind and before the flames."""
    s = p.s
    w = s.win(116, 610, 204, 662)
    X, Y = s.grid(w)
    m = aa(opening(X, Y))
    bed = blob(X, Y, [(124, 652), (130, 644), (145, 641), (160, 643), (178, 641), (191, 645), (197, 652)])
    d1, d2, k = F.cells(X, Y, (4.6, 3.4), 7)
    t = 0.30 + 0.55 * k * np.exp(-((X - FC) / 26) ** 2) + 0.28 * np.exp(-((X - FC) / 22) ** 2) - 0.4 * (d2 - d1 < 0.16)
    s.paint(w, ramp(FLAME, t), aa(bed) * m)
    for a, b, r in (((138, 630), (184, 634), 5.0), ((190, 637), (140, 640), 5.0), ((133, 645), (187, 647.5), 4.6)):
        d = seg(X, Y, a, b) - r
        th = math.atan2(b[1] - a[1], b[0] - a[0])
        v = (-(X - a[0]) * math.sin(th) + (Y - a[1]) * math.cos(th)) / r
        u = (X - a[0]) * math.cos(th) + (Y - a[1]) * math.sin(th)
        t = 0.36 + 0.40 * v + 0.22 * (noise(u, v * 5, (9, 1.6), 3) - 0.5)                  # lit from below: it burns there
        crack = noise(u, v * 6, (5, 2.4), 9)
        col = ramp(["#0a0406", "#2a0e08", "#5c2008", "#a8440c", "#f08424"], t)
        col = np.where(((crack > 0.66) & (v > -0.3))[..., None], ramp(FLAME, 0.5 + 0.3 * v), col)
        s.paint(w, (0.05, 0.01, 0.01), aa(d - 0.8) * m)
        s.paint(w, col, aa(d) * m)
        if a[1] > 643:
            p.before = np.zeros((s.h, 320), bool)                       # what stands before the flames
            p.before[s.small(w)] |= s.down(aa(d) * m) > 0.5
        e = a if a[0] < b[0] else b
        rgb, al = endgrain(X, Y, (e[0] + 0.5, e[1]), r - 0.3, int(e[0]))
        s.paint(w, rgb * np.array([0.95, 0.72, 0.55], np.float32), al * m)


def dogs(p):
    """The andirons: they stand before the fire, so nothing burns over them."""
    s = p.s
    for x in (129, 191):
        w = s.win(x - 8, 616, x + 8, 664)
        X, Y = s.grid(w)
        parts = [(stroke_(X, Y, [(x - 6, 658), (x - 4, 654), (x, 652.5), (x + 4, 654), (x + 6, 658)], 1.5), IRON, dict(r=2, bias=0.05)),
                 (taper(X, Y, (x, 652), (x, 630), 1.7, 1.4), IRON, dict(r=2, bias=0.05)), (ellipse(X, Y, (x, 641), 2.7, 1.5), BRASS, dict(r=2)),
                 (ellipse(X, Y, (x, 630), 2.6, 1.2), BRASS, dict(r=2)), (circle(X, Y, (x, 625), 3.7), BRASS, dict(r=3.6, bias=0.05))]
        rgb, al = figure(parts, X, Y, outline=0.8, line_=(0.10, 0.02, 0.02), light=(0.9 if x < FC else -0.9, -0.1))
        s.paint(w, rgb, al)
        p.before[s.small(w)] |= s.down(al) > 0.5


TONGUES = ((133, 24, 6.5, 0.10, 2), (142, 36, 8.0, 0.62, 1), (152, 47, 9.0, 0.30, 2), (163, 54, 10.0, 0.80, 1), (173, 44, 9.0, 0.45, 2), (182, 33, 8.0, 0.05, 1), (189, 21, 6.0, 0.55, 2))


def flames(X, Y, k, frames=16):
    """Tongues that stretch, lean and let go of their tips; six flat tones, the hottest low and in the middle."""
    t = k / frames
    v = np.zeros(X.shape, np.float32)
    for x0, H, W, ph, n in TONGUES:
        h = H * (0.86 + 0.20 * math.sin(TAU * (t * n + ph)) + 0.06 * math.sin(TAU * (t * 3 + ph * 2)))
        f = (BED - Y) / h
        cx = x0 + (4.6 * np.sin(TAU * (t * n - 0.62 * f + ph)) + (FC - x0) * 0.22) * np.clip(f, 0, 1.3) ** 1.2
        wd = W * np.clip(1 - f, 0, 1) ** 0.75 * (0.62 + 1.25 * np.clip(f, 0, 1) * np.clip(1 - f, 0, 1))
        q = 1 - np.abs(X - cx) / np.maximum(wd, 0.01)
        a = np.clip(q, 0, 1) ** 0.75 * (1.02 - 0.62 * np.clip(f, 0, 1)) * (f > -0.15) * (f < 1)
        v = np.maximum(v, a) + 0.22 * np.minimum(v, a)
        g = (t * n + ph + 0.35) % 1.0                                    # the tip that has let go
        ly, lr = BED - H * (0.98 + 0.42 * g), 2.9 * (1 - g) ** 0.7
        lick = np.clip(1.25 - np.hypot((X - x0 - (FC - x0) * 0.25 - 4 * math.sin(TAU * (ph - 0.62 + g * 0.3))) / max(lr, 0.1), (Y - ly) / max(lr * 1.9, 0.1)), 0, 1) * (0.62 - 0.3 * g)
        v = np.maximum(v, lick)
    v = v * smooth(CROWN + 2, CROWN + 15, Y + 0 * X)
    tone = np.floor(np.clip(v, 0, 0.999) * 7) / 6.0
    return ramp(FLAME, 0.06 + 0.94 * tone), np.where(v > 0.10, 1.0, 0.0) * aa(opening(X, Y) + 1.0)


def candle_flames(p):
    s = p.s
    for i, (x, y) in enumerate(p.wicks):
        w = s.win(x - 26, y - 26, x + 26, y + 22)
        X, Y = s.grid(w)
        s.glow(w, 0.34 * np.exp(-np.hypot(X - x, Y - y + 2) / 8.0), rgb8("#ff9c38"))
        w = s.win(x - 9, y - 11, x + 9, y + 5)

        def fn(X, Y, k, x=x, y=y, i=i):
            j = (k + 3 * i) % 8
            lean, h = 0.9 * math.sin(TAU * j / 8), 6.4 + 0.9 * math.sin(TAU * (2 * j + 1) / 8)
            f = np.clip((y + 1.5 - Y) / h, 0, 1)
            d = np.abs(X - x - lean * f * f) - 1.75 * np.sqrt(np.clip(f + 0.12, 0, 1)) * (1 - f) ** 0.6 * 1.25
            d = np.where((Y > y + 1.6) | (Y < y + 1.5 - h), 2.0, d)
            return ramp(["#ff9a20", "#ffe060", "#fffbe0"], 0.5 - d * 0.6 + 0.2 * (f < 0.5)), aa(d, 0.8)
        s.animate("candles", w, fn, 8, 10, 130, zone="low")


# light bulbs on the tree: four colours, two circuits each, chasing down the wire
BULBS = [["#5a0810", "#ff3820", "#ffb8a0"], ["#5a3c04", "#ffc020", "#fff6c0"], ["#0a3c18", "#38e050", "#d0ffc8"], ["#0c2060", "#3c90ff", "#c8e8ff"]]


def bulbs(p):
    s = p.s
    cx, foot, tip, half = TREE
    n = 0
    p.bulbs = []
    for j, (y, sag) in enumerate(((520, 6), (549, 9), (581, 11), (614, 12), (647, 13), (672, 9))):
        c = curve(swag(cx, foot, tip, half, y, sag), 2)
        tot = sum(math.dist(a, b) for a, b in zip(c, c[1:]))
        acc, want = 0.0, 4.0
        for a, b in zip(c, c[1:]):
            ln = math.dist(a, b)
            while want <= acc + ln:
                f = (want - acc) / ln
                p.bulbs.append((round(a[0] + (b[0] - a[0]) * f) + 0.5, round((a[1] + (b[1] - a[1]) * f) / 1.2) * 1.2 + 0.6, n))
                n += 1
                want += 11.5
            acc += ln
    for x, y, i in p.bulbs:
        w = s.win(x - 6, y - 6, x + 6, y + 6)

        def fn(X, Y, k, x=x, y=y, i=i):
            on = [1.0, 0.55, 0.12, 0.55][(k + 2 * (i // 4 % 2) + (i % 4 == 1) + 3 * (i % 4 == 2)) % 4]
            c = BULBS[i % 4]
            q = np.hypot(X - x, Y - y)
            core = ramp(c, 0.10 + 0.84 * on)
            halo = lerp(rgb8("#0c2a1c"), rgb8(c[1]), 0.42 * on)
            return np.where((q < 1.7)[..., None], core, halo), np.where(q < 2.9, 1.0, 0.0)
        s.animate("bulbs", w, fn, 4, 20, 420, zone="low")


def treestar(p):
    s = p.s
    c = (TREE[0], 494.0)
    w = s.win(c[0] - 40, c[1] - 14, c[0] + 40, c[1] + 40)
    X, Y = s.grid(w)
    s.glow(w, 0.50 * np.exp(-np.hypot(X - c[0], Y - c[1]) / 13.0), rgb8("#ffb440"))
    w = s.win(c[0] - 18, c[1] - 14, c[0] + 18, c[1] + 18)

    def fn(X, Y, k):
        d, th, a = star(X, Y, c, 10.5)
        b = [0.0, 0.5, 1.0, 0.5][k]
        t = 0.62 + 0.20 * np.sign(np.sin(th * 5)) * np.where(np.mod(th * 5 / TAU, 1) < 0.5, 1, 1) + 0.10 * b
        rgb = np.where((d < 0)[..., None], ramp(GOLD, t), np.where((d < 0.9)[..., None], rgb8("#7a3c08"), rgb8("#ffd060")))
        ray = np.zeros(X.shape)
        for j in range(5):
            q = TAU * (j + 0.5) / 5
            ray = np.maximum(ray, seg(X, Y, (c[0] + 7.5 * math.sin(q), c[1] - 7.5 * math.cos(q)), (c[0] + 12 * math.sin(q), c[1] - 12 * math.cos(q))) < 0.6)
        return rgb, np.where(d < 0.9, 1.0, ray * [0, 0.5, 1.0, 0.5][k])
    s.animate("star", w, fn, 4, 8, 300, zone="low")


def room_runs(p):
    s = p.s
    s.animate("fire", s.win(118, 584, 202, 654), flames, 16, 34, 75, zone="low", free=~p.before)
    treestar(p)
    bulbs(p)
    candle_flames(p)
    m = mask_window(s)
    r, g, b = (F.Scene.down(s.rgb)[..., i] for i in range(3))
    sky = np.stack([r, g, b], -1)
    m &= np.abs(sky - rgb8(PANE)).max(-1) < 0.02
    s.flat |= m
    s.snow("pane", m, layers=((40, 1, 1.3, 0.75), (14, 2, 2.1, 1.0)), n=10, ms=90, zone="low", backs=1, seed=4, slant=0.10)

# ------------------------------------------------------------------------------------------- the cat --
FUR = ["#0c080e", "#1c1620", "#322832", "#54423e", "#8c6448", "#d0986a"]
CAT = (150, 676, 208, 716)


def cat(X, Y, breath=0.0, up=0.0, look=(0, 0), eyes="shut", tail=0.0, ear=0.0):
    """She sleeps on the rug, curled, and wakes: up 0 (chin on her paws) to 1 (head high)."""
    parts = []
    lt = dict(light=(-0.45, -0.85))
    bx, by = 184.0, 697.0
    b = breath
    # the back of her
    bod = blob(X, Y, [(164, 707), (163, 699), (168, 692 - b * 0.5), (178, 687 - b), (190, 686.5 - b), (201, 692 - b * 0.6), (204.5, 701), (200, 709), (186, 711.5), (172, 711)])
    fur = 0.05 * np.sin((X * 0.8 + Y * 1.4) * 1.3 + 2 * np.sin(X * 0.4))
    t = relief(bod, 10, (-0.45, -0.85)) * 0.95 - 0.13 + fur
    parts.append((bod, FUR, dict(tone=t)))
    hip = blob(X, Y, [(187, 704), (190, 696), (197, 694), (203, 700), (202, 708), (193, 711)])
    parts.append((hip, FUR, dict(r=7, bias=-0.10, outline=0.35, **lt)))
    # tail: round her front, its tip beats
    tp = [(202, 706), (196, 712.5), (184, 713.5), (175, 712.5 - tail * 2.0), (169 - tail * 1.0, 709.5 - tail * 6.0)]
    d = stroke_(X, Y, tp, 3.1, 2.3)
    parts.append((d, FUR, dict(r=3, bias=0.02, **lt)))
    parts.append((np.maximum(d, np.hypot(X - tp[-1][0], Y - tp[-1][1]) - 5), WHITE, dict(r=3, bias=0.05, outline=0, **lt)))
    # head
    hx = round(170 - 1.0 * up)
    hy = round((701 - 13.5 * up - 0.4 * b) / 1.2) * 1.2
    if up > 0.05:                                                       # neck, white bib, a red collar with a bell
        nk = F.melt(taper(X, Y, (hx + 1, hy + 4), (173, 703), 5.6, 8.0), circle(X, Y, (173, 704), 7), 3)
        parts.append((nk, FUR, dict(r=6, bias=-0.06, **lt)))
        parts.append((blob(X, Y, [(hx - 3, hy + 6), (hx + 3, hy + 6), (174, 702), (171, 709), (166, 708), (165.5, 702)]), WHITE, dict(r=4, bias=-0.02, outline=0, **lt)))
        parts.append((np.maximum(seg(X, Y, (hx - 5, hy + 7.4), (hx + 6, hy + 7.4)) - 1.1, nk), RED, dict(r=1.4, bias=0.2, outline=0.3)))
        parts.append((circle(X, Y, (hx - 0.5, hy + 9.2), 1.5), GOLD, dict(r=1.5, bias=0.2, outline=0.4)))
    for px_, py_ in ((165, 709.5), (173, 711)):                         # paws
        parts.append((ellipse(X, Y, (px_, py_), 4.6, 2.5), WHITE, dict(r=2.6, bias=0.0, **lt)))
    x, y = X - hx, Y - hy
    for sg in (-1, 1):
        lean = ear * (sg == 1)
        e = blob(x, y, [(sg * 7.6, -2.0), (sg * (7.9 + lean), -9.6 + lean * 1.5), (sg * 6.6, -10.2 + lean * 1.5), (sg * 1.8, -5.6)], 4)
        parts.append((e, FUR, dict(r=3, bias=0.06, **lt)))
        parts.append((blob(x, y, [(sg * 6.4, -4.4), (sg * (6.7 + lean), -8.0 + lean), (sg * 3.6, -5.6)], 3), ["#5a2c2c", "#a05c50", "#d89080"], dict(tone=0.5 + 0 * x, outline=0)))
    hd = blob(x, y, [(-8.4, -1), (-6.5, -5.8), (0, -7.2), (6.5, -5.8), (8.4, -1), (7.4, 3.4), (3.2, 6.6), (-3.2, 6.6), (-7.4, 3.4)])
    parts.append((hd, FUR, dict(r=7, bias=-0.02, **lt)))
    mz = blob(x, y, [(0, -5.0), (1.2, -1.0), (4.4, 1.4), (4.6, 4.4), (2.0, 6.2), (-2.0, 6.2), (-4.6, 4.4), (-4.4, 1.4), (-1.2, -1.0)])
    parts.append((np.maximum(mz, hd), WHITE, dict(r=4, bias=0.05, outline=0, **lt)))
    gx, gy = look
    for sg in (-1, 1):
        ex, ey = sg * 4.0, -1.2
        if eyes == "shut":
            parts.append((np.maximum(np.abs(y - ey - 1.8 + 0.24 * (x - ex) ** 2) - 0.62, np.abs(x - ex) - 2.5), LINEN, dict(tone=0.42 + 0 * x, outline=0)))
        else:
            q = ellipse(x, y, (ex, ey), 2.7, 2.6 if eyes == "wide" else 1.9)
            parts.append((q, GOLD, dict(tone=0.72 - 0.05 * (y - ey), outline=0.5, line=(0.03, 0.01, 0.02))))
            parts.append((np.maximum(ellipse(x, y, (ex + gx, ey + gy), 1.55 if eyes == "wide" else 0.95, 2.1), q), FUR, dict(tone=0 * x, outline=0)))
            parts.append((circle(x, y, (ex + gx - 0.9, ey + gy - 1.1), 0.55), WHITE, dict(tone=1 + 0 * x, outline=0)))
    parts.append((blob(x, y, [(-1.4, 1.2), (1.4, 1.2), (0, 2.9)], 2), ["#a04840", "#e8806c", "#ffb8a0"], dict(tone=0.5 + 0 * x, outline=0)))
    parts.append((np.maximum(np.abs(y - 4.6 + 0.35 * np.abs(np.abs(x) - 1.5)) - 0.4, np.abs(x) - 2.6), FUR, dict(tone=0.35 + 0 * x, outline=0)))
    return figure(parts, X, Y, outline=0.8, line_=(0.05, 0.02, 0.05))


def cat_pose(X, Y, **k):
    rgb, a = cat(X, Y, **k)
    return np.clip(rgb * np.array([1.18, 1.0, 0.84], np.float32), 0, 1), a


def mask_window(s):
    m = np.zeros((s.h, 320), bool)
    x0, y0, x1, y1 = WIN
    m[int(y0 / 1.2) + 1:int(y1 / 1.2), x0:x1] = True
    return m


# ============================================================================== THE ROOF, 0-240 ==
RIDGE, EAVE = 146.0, 212.0
NIGHT = ["#050818", "#0a1030", "#121c4c", "#1e2e70", "#34488e", "#5a68a4", "#8a86b0"]
FROST = ["#0e1638", "#1c2c60", "#34508e", "#5a7cb8", "#92b0dc", "#c8dcf4", "#f4faff"]
COLDWOOD = ["#0c0a1a", "#201828", "#3a2a34", "#5c4440", "#80604c", "#a88864"]
CAPY = 90.0                                     # the top of the chimney


def ridge(X):
    return RIDGE + 2.2 * np.sin(X / 23.0 + 0.6) + 1.4 * np.sin(X / 9.7)


def sky(p):
    s = p.s
    w = s.win(0, 0, 320, 200)
    X, Y = s.grid(w)
    t = np.clip(Y / 150, 0, 1) ** 1.25
    s.paint(w, ramp(NIGHT, t))
    mx, my, r = 57.0, 47.0, 25.0
    q = np.hypot(X - mx, Y - my)
    s.glow(w, 0.60 * np.exp(-np.maximum(q - r, 0) / 15), rgb8("#6a86d8"))
    s.glow(w, 0.22 * np.exp(-np.maximum(q - r, 0) / 60), rgb8("#5a78d0"))
    sea = fbm(X, Y, 15, 12, 3)
    t = 0.86 - 0.34 * smooth(0.50, 0.68, sea) - 0.10 * smooth(-10, 26, (X - mx) * 0.6 + (Y - my))
    for cx, cy, cr in ((-9, 9, 4), (8, -10, 3), (11, 8, 5), (-3, -15, 2.4), (2, 16, 2.6)):
        d = np.hypot(X - mx - cx, Y - my - cy)
        t = t - 0.09 * (d < cr) + 0.12 * ((np.abs(d - cr) < 0.8) & (X - mx - cx + Y - my - cy > 0))
    s.paint(w, ramp(["#7c86b0", "#b4b8cc", "#e8e4d4", "#fff8e0", "#ffffff"], t), aa(q - r))
    rng = np.random.default_rng(12)
    p.stars = []
    for i in range(150):
        x, y = int(rng.uniform(0, 320)), int(rng.uniform(0, 108) ** 1.0 / 1.2)
        if math.hypot(x - mx, y * 1.2 - my) < r + 9:
            continue
        b = rng.random()
        if i % 5 == 0:
            p.stars.append((x, y, i))
            continue
        s.paint((slice(y * 2, y * 2 + 2), slice(x * 2, x * 2 + 2)), rgb8("#c8d4ff"), 0.25 + 0.6 * b * b)
    # far hills, one behind another, and their woods
    for j, (y0, a, f, ph, c0, c1) in enumerate(((112, 9, 60, 0.4, 0.40, 0.60), (124, 7, 41, 2.2, 0.52, 0.74), (137, 5, 33, 4.0, 0.60, 0.86))):
        h = y0 + a * np.sin(X / f + ph) + a * 0.5 * np.sin(X / f * 2.3 + ph * 2)
        c = ramp(FROST, c1 - (c1 - c0) * smooth(0, 16, Y - h) + 0.10 * (noise(X, Y, (16, 4), 30 + j) - 0.5))
        s.paint(w, c, aa(h - Y))
        for i in range(34):
            x = (i + 0.7 * rnd(i, j, 41)) * 320 / 34
            b = y0 + a * math.sin(x / f + ph) + a * 0.5 * math.sin(x / f * 2.3 + ph * 2) + 2 + 5 * rnd(i, j, 43)
            H = (6 + 7 * rnd(i, j, 42)) * (0.75 + 0.35 * j)
            if rnd(i, j, 44) < 0.35:
                continue
            w2 = s.win(x - 6, b - H - 1, x + 6, b + 1)
            X2, Y2 = s.grid(w2)
            f2 = np.clip((Y2 - b + H) / H, 0, 1)
            saw = np.mod(f2 * 4, 1.0)
            d = np.abs(X2 - x) - H * 0.30 * f2 * (0.5 + 0.5 * saw) - 0.3
            s.paint(w2, ramp(["#0e1a3c", "#1c2e5a", "#7a98cc"], 0.16 * j + (saw < 0.35) * 0.5 * (X2 < x + 1) + 0.1), aa(d) * (Y2 < b) * (Y2 > b - H))
    # a village asleep in the valley, its windows lit
    for x, y, a in ((196, 137, 5), (207, 139, 6), (217, 136, 4.5), (18, 134, 5), (118, 136, 5)):
        w2 = s.win(x - 9, y - 16, x + 9, y + 3)
        X2, Y2 = s.grid(w2)
        s.paint(w2, ramp(COLDWOOD, 0.35), aa(box(X2, Y2, x - a, y - 4, x + a, y + 2)))
        s.paint(w2, ramp(FROST, 0.9 - 0.25 * (X2 > x)), aa(poly(X2, Y2, [(x - a - 1.5, y - 3), (x, y - 4 - a), (x + a + 1.5, y - 3)])))
        s.paint(w2, rgb8("#ffc850"), aa(box(X2, Y2, x - 2.0, y - 2.0, x + 0.4, y + 0.6)))


def roof(p):
    """Deep snow on old shakes; where the chimney is warm and where the wind has been, the wood shows."""
    s = p.s
    w = s.win(0, 134, 320, 242)
    X, Y = s.grid(w)
    top = ridge(X)
    v = np.clip((Y - top) / (EAVE - top), 0, 1.2)
    # courses of shakes, taller toward the eave, each with the snow that lies on it
    edges = [138, 146, 154.5, 163.5, 173, 183, 193.5, 204.5, 216.5]
    lump = fbm(X, Y, (52, 24), 21, 2)
    deep = 0.02 + 0.98 * noise(X, Y, (30, 24), 35) + 0.35 * smooth(158, 142, Y) - 0.55 * np.exp(-(np.hypot((X - 160) / 52, (Y - 180) / 24)) ** 2)
    rgb = np.zeros(X.shape + (3,), np.float32)
    for n, (y0, y1) in enumerate(zip(edges, edges[1:])):
        h = y1 - y0
        wide = 7.5 + n * 0.75
        q = (X - 160) * (1 - 0.012 * (n - 4)) + 40 + 11.3 * n
        i = np.floor(q / wide)
        fx = q - i * wide
        k = F.hash2(i, i * 0 + n, 7)
        edge = y1 - 1.8 * k                                             # each shake a little longer or shorter
        m = (Y >= y0 - 2) & (Y < edge)
        t = 0.50 + 0.34 * k + 0.24 * (noise(X, Y, (1.3, 11), 5) - 0.5) + 0.16 * (Y > edge - 2.0)
        t = np.where(np.minimum(fx, wide - fx) < 0.6, 0.06, t)
        c = ramp(COLDWOOD, t)
        d = deep + 0.24 * (k - 0.5)
        lo = y0 + np.clip(d, 0, 1.25) * h + 0.8 * np.sin(q * 0.9)       # the snow's lower edge on this course
        f = np.clip((Y - y0) / h, 0, 1)
        sn = ramp(FROST, steps(np.clip(0.84 - 0.34 * f ** 2 - 0.60 * (lump - 0.5) - 0.16 * smooth(60, 300, X) + 0.08 - 0.10 * smooth(lo - 2.6, lo, Y), 0, 1), 8, 0.6))
        on = aa(Y - lo, 1.2)
        c = c * (1 - 0.6 * smooth(lo + 3.0, lo, Y) * (1 - on))[..., None]     # its shadow on the wood
        c = lerp(c, sn, on)
        rgb = np.where(m[..., None], c, rgb)
        rgb = np.where(((Y >= edge) & (Y < edge + 1.3))[..., None], np.where((d > 1.0)[..., None], ramp(FROST, 0.50 + 0 * X), ramp(COLDWOOD, 0.02 + 0 * X)), rgb)
    s.paint(w, rgb, aa(top + 5 - Y))
    crest = np.maximum(top - Y, Y - top - 8 - 3 * noise(X, Y * 0, (21, 1), 6))      # the ridge: a long pillow
    s.paint(w, ramp(FROST, 0.98 - 0.45 * smooth(top + 2, top + 10, Y)), aa(crest))
    # under the eave: rafter tails, sawn round
    e = s.win(0, 214, 320, 246)
    XE, YE = s.grid(e)
    s.paint(e, ramp(["#04040c", "#0e0a14", "#1c1216"], 0.5 + 0.5 * (noise(XE, YE, (30, 3), 3) - 0.5)), aa(216 - YE) * (YE < 242))
    for j in range(11):
        x = 5 + j * 31
        w2 = s.win(x - 12, 214, x + 12, 244)
        X2, Y2 = s.grid(w2)
        s.paint(w2, (0.03, 0.02, 0.05), aa(circle(X2, Y2, (x, 229), 10.2)))
        rgb, al = endgrain(X2, Y2, (x, 229), 9.3, j + 50)
        s.paint(w2, rgb * np.array([0.66, 0.60, 0.70], np.float32), al)
        s.shade(w2, 0.75 * al * smooth(231, 220, Y2), (0.03, 0.03, 0.10))
    # the lip of snow over them, and icicles
    lip = EAVE + 6 + 3.5 * np.sin(X / 15.0 + 1) + 2.4 * np.sin(X / 6.1) - 1.0
    d = np.maximum(Y - lip, EAVE - 9 + 2.0 * np.sin(X / 19.0) - Y)
    u = np.clip((Y - EAVE + 9) / (lip - EAVE + 9), 0, 1)
    s.paint(w, ramp(FROST, np.clip(0.98 - 0.80 * u ** 2.4, 0.12, 1)), aa(d))
    rng = np.random.default_rng(8)
    for j in range(46):
        x = 3 + j * 7.0 + rng.uniform(-2, 2)
        ln = rng.uniform(4, 15) * (0.6 + 0.6 * math.sin(j * 1.3) ** 2)
        y0 = EAVE + 5 + 3.5 * math.sin(x / 15.0 + 1) + 2.4 * math.sin(x / 6.1) - 1.6
        w2 = s.win(x - 3, y0 - 1, x + 3, y0 + ln + 1)
        X2, Y2 = s.grid(w2)
        f = np.clip((Y2 - y0) / ln, 0, 1)
        d = np.abs(X2 - x) - 1.7 * (1 - f)
        s.paint(w2, ramp(FROST, 0.62 + 0.35 * (X2 < x) - 0.25 * f), aa(d) * (Y2 > y0) * (Y2 < y0 + ln))


def chimney_top(p):
    s = p.s
    w = s.win(112, 76, 224, 206)
    X, Y = s.grid(w)
    b = np.maximum(np.abs(X - FC) - 29 - (Y - CAPY) * 0.02, np.maximum(CAPY + 5 - Y, Y - 186)) + (noise(X, Y, (16, 9), 9) - 0.5) * 2.0
    s.shade(w, 0.55 * np.clip(1 - ellipse(X, Y, (174, 184), 32, 8) / 8, 0, 1) * (b > 0), (0.03, 0.04, 0.14))
    rgb, d, num = stones(X, Y, pack(128, 92, 192, 190, ((8.0, 60), (6.2, 260), (4.8, 900), (3.4, 1500)), 77), light=(-0.55, -0.8))
    moon = np.array([0.62, 0.66, 0.92], np.float32) * (1.12 - 0.5 * smooth(140, 192, X))[..., None]
    s.paint(w, rgb * moon, aa(b))
    # snow caught on some of its stones
    cap = (np.roll(d, 3, 0) > -0.6) & (d < -0.3) & (num % 4 == 0)
    s.paint(w, ramp(FROST, 0.9), cap * 0.9 * aa(b + 1))
    # the slab on top, the mouth with the fire's glow in it
    slab = box(X, Y, 126, CAPY, 194, CAPY + 8, 2)
    s.paint(w, (0.04, 0.04, 0.10), aa(slab - 1))
    s.paint(w, ramp(STONES[2], 0.66 - 0.05 * (Y - CAPY) - 0.004 * (X - 126) + 0.2 * (noise(X, Y, (9, 3), 2) - 0.5)), aa(slab))
    m = ellipse(X, Y, (FC, CAPY - 0.5), 21, 4.2)
    s.paint(w, ramp(STONES[0], 0.42), aa(m - 2.6))
    s.paint(w, ramp(["#2a0a08", "#7c2408", "#e87820"], 0.3 + 0.8 * smooth(CAPY - 4, CAPY + 3, Y) * np.exp(-((X - FC) / 14) ** 2)), aa(m))
    sn = blob(X, Y, [(123.5, 97), (122.5, 89), (128, 83), (140, 81.5), (152, 83.5), (166, 82.6), (180, 84.4), (191, 84), (197.5, 89), (197, 95), (191, 97.5), (185, 94.6), (176, 95.6), (165, 94.0), (153, 96.4), (145, 94.4), (138, 99.5), (131, 95.5)])
    sn = np.maximum(sn, -(m - 1.2))                                     # one cap of snow, melted round the mouth, heavy on the weather side
    t = 0.92 - 0.050 * np.clip(Y - 88, 0, 12) - 0.10 * smooth(150, 200, X) + 0.16 * (relief(sn, 4, (-0.4, -0.9)) - 0.5)
    s.paint(w, (0.07, 0.09, 0.24), 0.8 * aa(sn - 0.8) * (Y > CAPY + 2))
    s.paint(w, ramp(FROST, t), aa(sn))
    s.paint(w, rgb8("#f0a060"), 0.55 * aa(sn) * np.exp(-np.maximum(m - 1.2, 0) / 1.3))
    dr = blob(X, Y, [(122, 192), (127, 181), (138, 178), (150, 184), (168, 185), (182, 179), (194, 183), (200, 193), (160, 200)])      # a drift against its foot
    s.paint(w, ramp(FROST, 0.34 + 0.62 * relief(dr, 7, (-0.5, -0.85))), aa(dr))


def deer(X, Y, x0, y0, z=1.0, flip=1, coat=0, head=(0.0, 0.0), tilt=0.0, eyes="open", ear=0.0, nose=False, wear="collar", lying=False, legs=(0.0, 0.0, 0.0, 0.0), antler=1.0, chew=0.0, blinkon=None):
    """A reindeer, x0, y0 between its hooves, facing right (flip -1: left). coat 0..4. head: moved by, tilt: degrees, down +."""
    COATS = [["#1a0e14", "#40241c", "#704428", "#a06c40", "#cc9c68", "#f0d0a0"], ["#120c18", "#2a1c24", "#4c3430", "#745444", "#a0806a", "#d4bc9c"],
             ["#281a24", "#5c4444", "#94786a", "#c4a88e", "#e8d4b8", "#fff4e0"], ["#200c10", "#54201a", "#8c3e24", "#bc6838", "#e09a60", "#fcd09c"],
             ["#14121e", "#302e3e", "#565460", "#868488", "#b8b4b0", "#ecE8e0"]]
    C, CR = COATS[coat], ["#5c4a50", "#a08c84", "#d8c8b0", "#f8ecd4", "#ffffff"]
    u, v = (X - x0) / z * flip, (Y - y0) / z
    lt = dict(light=(-0.55 * flip, -0.83))
    P = []

    def add(d, c, **k):
        P.append((d * z, c, {**lt, **k}))
    if lying:
        nb, hb = (12, -16), (19 + head[0], -27 + head[1])
        add(blob(u, v, [(-19, -4), (-21, -11), (-15, -18), (-2, -19), (10, -19), (17, -13), (17, -4), (8, 0), (-10, 0)]), C, r=9, bias=-0.04)
        add(blob(u, v, [(-19, -3), (-16, -11), (-7, -12), (-1, -5), (-4, 0), (-15, 0.5)]), C, r=6, bias=-0.02, outline=0.4)
        add(taper(u, v, (10, -3), (24, -1.4), 2.8, 2.0), C, r=3, bias=-0.05)
        add(taper(u, v, (23, -1.4), (26, -1.2), 2.0, 1.8), C, tone=0.05 + 0 * u)
        add(blob(u, v, [(-20, -12), (-25, -15), (-24, -9)]), CR, r=2)
    else:
        nb, hb = (12, -26), (20 + head[0], -40 + head[1])
        # hind leg: thigh, stifle forward, hock back, cannon down. Fore leg: upper arm, knee, cannon.
        def leg(hip, knee, hock, hoof, w, far):
            d = F.melt(taper(u, v, hip, knee, w, w * 0.62), taper(u, v, knee, hock, w * 0.60, 1.75), 2.5)
            d = F.melt(d, taper(u, v, hock, hoof, 1.8, 1.45), 1.2)
            add(d, C, r=3.4, bias=-0.26 if far else -0.02, outline=0.7 if far else 0.42)
            hf = blob(u, v, [(hoof[0] - 1.9, hoof[1] - 2.8), (hoof[0] + 1.6, hoof[1] - 2.8), (hoof[0] + 3.0, hoof[1] + 1.0), (hoof[0] - 2.0, hoof[1] + 1.0)], 3)
            add(hf, C, tone=0.03 + 0.10 * (u < hoof[0]), outline=0.5)
        h0, h1, f0, f1 = legs                                           # each leg: how far its foot is lifted and moved
        leg((-10, -22), (-5.5, -15.5), (-11.5 + h0, -9 - h0 * 0.3), (-9.5 + h0 * 1.4, -0.8 - abs(h0) * 0.5), 5.4, 1)
        leg((11, -21), (11.5, -15), (13.0 + f0 * 1.2, -9 - abs(f0) * 0.6), (12.0 + f0 * 0.5, -0.8 - abs(f0) * 1.3), 3.8, 1)
        trunk = blob(u, v, [(-16.5, -21), (-18.2, -27), (-14, -32), (-5, -31.6), (4, -30.4), (9.5, -32.5), (hb[0] - 9, hb[1] + 9), (hb[0] - 6, hb[1] + 1), (hb[0] + 2, hb[1] + 5), (nb[0] + 8, nb[1] - 3), (nb[0] + 7.6, nb[1] + 5),
                            (13, -15.6), (4, -16.4), (-5, -19), (-11, -19)], 6)
        add(trunk, C, r=9, bias=0.02)
        add(np.maximum(blob(u, v, [(-7, -20.5), (4, -17.6), (13, -16.4), (12, -13), (-4, -14)]), trunk), CR, r=4, bias=-0.26, outline=0)
        add(blob(u, v, [(hb[0] + 1, hb[1] + 5), (nb[0] + 8, nb[1] - 4), (nb[0] + 8, nb[1] + 3.5), (nb[0] + 4.4, nb[1] + 8.4), (nb[0] + 2, nb[1] + 1), (hb[0] - 3, hb[1] + 8)]), CR, r=4, bias=-0.06, outline=0)
        add(blob(u, v, [(-16.6, -30), (-20.6, -33.4), (-22.8, -28), (-19, -24.4)]), CR, r=3)
        leg((-11.6, -23), (-7.5 + h1 * 0.4, -15), (-15.5 + h1, -9 - h1 * 0.3), (-13.8 + h1 * 1.4, 1.0 - abs(h1) * 0.5), 7.2, 0)
        add(ellipse(u, v, (-11.8, -24.0), 6.2, 6.8, 20), C, r=6, bias=0.04, outline=0)
        leg((9.5, -22), (8.0, -15), (9.0 + f1 * 1.2, -9 - abs(f1) * 0.6), (8.0 + f1 * 0.5, 1.0 - abs(f1) * 1.3), 4.6, 0)
        add(ellipse(u, v, (9.8, -23.4), 4.2, 5.2, -12), C, r=5, bias=0.03, outline=0)
    if wear == "blanket":
        yy = -9 if lying else -22
        bl = blob(u, v, [(-9, yy - 10), (6, yy - 10), (8, yy + 1), (7, yy + 5), (-10, yy + 5), (-11, yy)])
        add(bl, np.where(((np.abs(v - yy - 2.4) < 0.75) | (np.abs(u + 7) < 0.7) | (np.abs(u - 4) < 0.7))[..., None], ramp(GOLD, 0.66 + 0 * u), ramp(CRIM, 0.62 - 0.03 * (v - yy))), r=5)
    # neck and its ruff
    if lying:
        add(blob(u, v, [(hb[0] - 6, hb[1] + 1), (hb[0] + 2, hb[1] + 6), (nb[0] + 9, nb[1] - 2), (nb[0] + 7, nb[1] + 8), (nb[0] - 2, nb[1] + 9), (nb[0] - 7, nb[1]), (nb[0] - 5, nb[1] - 5)]), C, r=7, bias=0.0, outline=0.5)
        add(blob(u, v, [(hb[0] + 1, hb[1] + 5), (nb[0] + 8, nb[1] - 3), (nb[0] + 8, nb[1] + 5), (nb[0] + 3, nb[1] + 8), (nb[0] + 1, nb[1] - 1), (hb[0] - 3, hb[1] + 7)]), CR, r=4, bias=-0.08, outline=0)
    # the head's own frame
    q = math.radians(tilt)
    a, b = u - hb[0], v - hb[1]
    a, b = a * math.cos(q) + b * math.sin(q), -a * math.sin(q) + b * math.cos(q)
    AN = ["#3a2420", "#7a5a44", "#b89470", "#e8d0a8", "#fff4d8"]
    for sg, bi in ((1, -0.22), (-1, 0.06)):                             # antlers: the far one leans on, the near one back
        ox, k = 1.0 + 1.6 * sg, antler
        g = lambda x, y: (ox + (x * sg + (0 if sg > 0 else 0)) * k, -6 + (y + 6) * k)  # noqa: E731
        main = stroke_(a, b, [(ox, -6), g(5.5, -11), g(10.5, -18), g(10, -26), g(6.5, -31)], 1.65, 0.7, 5)
        t1 = stroke_(a, b, [g(3.4, -9), g(2.2, -14), g(3.8, -19)], 1.1, 0.6, 4)
        t2 = stroke_(a, b, [g(10.3, -18.5), g(15.5, -21), g(17, -26)], 1.15, 0.6, 4)
        t3 = stroke_(a, b, [g(10.4, -23), g(5.4, -24), g(3.2, -27)], 1.0, 0.55, 4)
        add(union(main, t1, t2, t3), AN, r=1.6, bias=0.10 + bi, outline=0.7)
    ea = blob(a, b, [(-4, -4), (-9, -7.5 + 3 * ear), (-13.5, -6 + 6 * ear), (-10, -2.6 + 3 * ear), (-5, -1)])
    add(ea, C, r=2.5, bias=0.02)
    add(ea + 1.4, ["#6c3c3c", "#b07468", "#e0a890"], tone=0.5 + 0 * a, outline=0)
    jaw = chew
    hd = blob(a, b, [(-7.6, -1), (-6.2, -7.2), (0, -9), (5.6, -7), (9.6, -2.6), (13.6, -1.0), (15.4, 3.0), (13.2, 6.8 + jaw), (7, 8.0 + jaw), (0, 7.6), (-5.6, 4.8)])
    add(hd, C, r=7, bias=0.05)
    add(np.maximum(blob(a, b, [(8.4, -1), (12.6, -2), (17, 2), (15, 8 + jaw), (6, 9 + jaw), (5, 4)]), hd), CR, r=4, bias=-0.03, outline=0)
    add(np.maximum(stroke_(a, b, [(7, 4.6 + jaw * 0.5), (10, 5.2 + jaw * 0.5), (13.4, 3.8)], 0.42), hd), C, tone=0.12 + 0 * a, outline=0)
    if nose:
        add(circle(a, b, (14.2, 0.6), 3.5), ["#7c0410", "#d81820", "#ff5038", "#ffc0a0"], r=3, bias=0.12, outline=0.7, line=(0.24, 0.02, 0.05))
    else:
        add(ellipse(a, b, (13.8, 0.4), 2.5, 2.0), ["#0c0810", "#2a2028", "#8c7c80"], r=2, bias=-0.05, outline=0)
    ex, ey = 3.2, -2.2
    if eyes == "shut":
        add(np.maximum(np.abs(b - ey - 1.4 + 0.20 * (a - ex) ** 2) - 0.5, np.abs(a - ex) - 2.4), C, tone=0 * a, outline=0)
    elif eyes == "happy":
        add(np.maximum(np.abs(b - ey + 0.8 - 0.20 * (a - ex) ** 2) - 0.6, np.abs(a - ex) - 2.5), C, tone=0 * a, outline=0)
    else:
        gx, gy = dict(open=(0.6, 0.0), up=(0.5, -0.9), back=(-0.8, 0.1), down=(0.7, 0.8), us=(-0.1, 0.1))[eyes]
        e = ellipse(a, b, (ex, ey), 2.8, 3.1)
        add(e, WHITE, tone=0.95 + 0 * a, outline=0.6, line=(0.08, 0.04, 0.06))
        add(np.maximum(ellipse(a, b, (ex + gx, ey + gy), 1.75, 2.1), e), C, tone=0 * a, outline=0)
        add(circle(a, b, (ex + gx - 0.6, ey + gy - 0.9), 0.62), WHITE, tone=1 + 0 * a, outline=0)
    # what it wears
    cx, cy = nb[0] + (hb[0] - nb[0]) * 0.42, nb[1] + (hb[1] - nb[1]) * 0.42
    th = math.atan2(hb[1] - nb[1], hb[0] - nb[0]) + math.pi / 2
    c0, s0 = math.cos(th), math.sin(th)
    if wear in ("collar", "blanket", "lights"):
        l_ = seg(u, v, (cx - 5.6 * c0, cy - 5.6 * s0), (cx + 5.6 * c0, cy + 5.6 * s0)) - 1.5
        add(l_, RED, r=1.6, bias=0.10, outline=0.6)
        add(circle(u, v, (cx + 4.4 * c0, cy + 4.4 * s0 + 2.0), 2.0), GOLD, r=2, bias=0.18, outline=0.6)
    elif wear == "scarf":
        l_ = seg(u, v, (cx - 6 * c0, cy - 6 * s0), (cx + 6 * c0, cy + 6 * s0)) - 2.6
        st = lambda k: np.where((np.mod(k, 4.4) < 2.2)[..., None], ramp(SHAWL, 0.70 + 0 * u), ramp(WHITE, 0.80 + 0 * u))  # noqa: E731
        add(poly(u, v, [(cx - 5, cy + 1), (cx - 1, cy + 3), (cx - 2.5, cy + 14), (cx - 7.5, cy + 12.6)]) - 0.4, st(v), outline=0.7)
        add(l_, st((u - cx) * c0 + (v - cy) * s0 + 9), outline=0.7)
    p_an = [(hb[0] + x * math.cos(q) - y * math.sin(q), hb[1] + x * math.sin(q) + y * math.cos(q)) for x, y in
            ((-5, -11), (-10.5, -18), (-10, -25), (-6.5, -30), (-16.5, -24), (7, -11), (12.5, -18), (12, -25), (9, -30), (18.5, -24), (-4, -18), (5.5, -18), (-1, 0) , (1, -7))[:12]]
    return (*figure(P, X, Y, outline=0.8, line_=(0.09, 0.05, 0.11)), [(x0 + flip * z * a, y0 + z * b) for a, b in p_an], (x0 + flip * z * (hb[0] + 15 * math.cos(q)), y0 + z * (hb[1] + 15 * math.sin(q))))


def moonlit(rgb, k=1.0):
    q = rgb * np.array([0.88, 0.90, 1.08], np.float32) * k
    return np.clip(q, 0, 1)


def snowprint(p, x, y, a, b=3.2, k=0.55):
    """What stands in snow has sunk a little: a blue hollow, a bright near edge."""
    w = p.s.win(x - a * 1.4, y - b * 2, x + a * 1.4, y + b * 2)
    X, Y = p.s.grid(w)
    q = np.hypot((X - x) / a, (Y - y) / b)
    p.s.shade(w, k * np.clip(1.3 - q, 0, 1), (0.07, 0.10, 0.30))
    p.s.paint(w, ramp(FROST, 0.98), 0.7 * np.exp(-((q - 1.05) / 0.14) ** 2) * (Y > y))


SLEIGH = (274.0, 201.0)


def sleigh(p):
    """Old red paint on wood, gold scrolls, iron-shod runners, a sack that has burst with toys."""
    s = p.s
    x, y = SLEIGH
    snowprint(p, x, y - 1, 42, 4)
    w = s.win(x - 46, y - 82, 320, y + 6)
    X, Y = s.grid(w)
    u, v = X - x, Y - y
    lt = dict(light=(-0.55, -0.83))
    P = []

    def add(d, c, **k):
        P.append((d, c, {**lt, **k}))
    # sack and toys
    sack = blob(u, v, [(2, -26), (-2, -42), (3, -58), (14, -66), (30, -66), (42, -56), (46, -40), (42, -26)])
    add(blob(u, v, [(8, -60), (4, -72), (10, -76), (15, -68), (17, -62)]), CRIM, r=4)                   # a horse's red mane... a stocking doll's hat
    add(box(u, v, 24, -82, 39, -62, 1), BLUE, r=3, bias=0.05)
    add(np.maximum(np.abs(u - 31.5) - 1.5, box(u, v, 24, -82, 39, -62, 1)), GOLD, tone=0.7 + 0 * u, outline=0)
    add(np.maximum(np.abs(v + 74) - 1.5, box(u, v, 24, -82, 39, -62, 1)), GOLD, tone=0.7 + 0 * u, outline=0)
    for e in (13.5, 21.5):
        add(circle(u, v, (e, -76), 2.6), HONEY, r=2.5)
    add(circle(u, v, (17.5, -71), 6.4), HONEY, r=6, bias=0.04)                                          # a teddy bear looks out
    add(ellipse(u, v, (16.6, -68.6), 3.0, 2.4), LINEN, r=3, bias=0.05, outline=0)
    for e in (14.4, 19.6):
        add(circle(u, v, (e, -72.4), 0.95), WOOD, tone=0 * u, outline=0)
    add(ellipse(u, v, (16.4, -69.8), 1.2, 0.8), WOOD, tone=0 * u, outline=0)
    add(np.where(v < -55, stroke_(u, v, [(4, -60), (0, -74), (4, -80), (9, -78), (9, -74)], 1.6), 9), np.where((np.mod(u * 0.7 + v, 4) < 2)[..., None], ramp(RED, 0.6 + 0 * u), ramp(WHITE, 0.85 + 0 * u)))
    t = relief(sack, 14, (-0.55, -0.83)) * 0.9 + 0.06 + 0.10 * np.sin(np.arctan2(u - 20, v + 70) * 17) * smooth(-30, -60, v)
    add(sack, ["#1a1014", "#3c2a24", "#6c5038", "#a07c50", "#ccac78", "#ecd8a8"], tone=t)
    add(stroke_(u, v, [(3, -58), (12, -61.5), (24, -62.5), (34, -61), (42, -56)], 1.5), GOLD, r=1.6, bias=0.05, outline=0.6)
    pt = blob(u, v, [(24, -44), (33, -46), (35, -36), (26, -34)])
    add(pt, RED, r=3, bias=-0.05, outline=0.6)
    # the body: low curl in front (left), high curl behind (right)
    bodyd = blob(u, v, [(-38, -30), (-34, -36), (-29, -33), (-27, -25), (-14, -21), (4, -24), (22, -30), (36, -40), (44, -50), (52, -48), (50, -34), (44, -18), (34, -11), (6, -9), (-20, -10), (-33, -17)], 8)
    add(bodyd, RED, tone=relief(bodyd, 9, (-0.55, -0.83)) * 0.85 + 0.06 + 0.06 * (noise(X, Y, (22, 2), 5) - 0.5))
    trim = np.abs(bodyd + 2.6) - 0.85
    add(np.maximum(trim, bodyd), GOLD, tone=0.68 - 0.004 * (u + v), outline=0)
    for c, r0, tn in (((-16, -15.5), 4.4, 1), ((2, -16), 4.8, -1), ((22, -20), 6.0, 1)):                # scrolls
        q, th = np.hypot(u - c[0], v - c[1]), np.arctan2(v - c[1], (u - c[0]) * tn)
        sp = np.abs(np.mod(q - r0 * 0.36 * th / math.pi + 9, r0 * 0.72) - r0 * 0.36) - 0.55
        add(np.maximum(np.maximum(sp, q - r0), bodyd + 3.6), GOLD, tone=0.72 + 0 * u, outline=0)
    # a holly wreath on its cheek
    # runners
    run = stroke_(u, v, [(-46, -16), (-44, -7), (-36, -2), (-10, -1), (24, -1), (42, -2)], 1.8, 1.6)
    for a in (-22, 4, 28):
        add(taper(u, v, (a, -11), (a - 2, -2), 1.6, 1.4), GOLD, r=2, bias=-0.1, outline=0.6)
    add(run, IRON, r=2, bias=0.18, outline=0.7)
    add(np.abs(np.hypot(u + 42.5, v + 17) - 3.0) - 1.1, IRON, r=1.4, bias=0.2, outline=0.6)
    rgb, al = figure(P, X, Y, outline=0.9, line_=(0.09, 0.03, 0.08))
    s.paint(w, moonlit(rgb), al)
    # snow on what stands in it
    for x0, x1, yy in ((-37, -29, -36), (43, 53, -50)):
        d = blob(u, v, [(x0, yy + 1), (x0 + 1, yy - 2.6), ((x0 + x1) / 2, yy - 4), (x1 - 1, yy - 2.6), (x1, yy + 1), ((x0 + x1) / 2, yy + 0.6)])
        s.paint(w, ramp(FROST, 0.45 + 0.6 * relief(d, 3, (-0.4, -0.9))), aa(d))


def paint_roof(p):
    s = p.s
    w = s.win(0, 0, 320, 240)
    p.L[w] = 1.0
    sky(p)
    roof(p)
    chimney_top(p)
    sleigh(p)
    herd(p)
    roof_runs(p)


HERD = [dict(name="gazer", x0=25, y0=174, z=1.10, coat=1, head=(-1, -3), tilt=-24, eyes="up", wear="collar", legs=(2.0, 0, 0, 0)),
        dict(name="lamps", x0=80, y0=170, z=1.08, coat=4, head=(0, -1), tilt=2, eyes="open", wear="lights", legs=(0, 0, 0, 0)),
        dict(name="sleepy", x0=29, y0=205, z=1.16, coat=2, head=(0, 7), tilt=16, eyes="shut", wear="blanket", lying=True, antler=0.9),
        dict(name="rudolph", x0=94, y0=203, z=1.12, coat=3, head=(1, 0), tilt=-6, eyes="open", nose=True, wear="scarf", antler=0.86, legs=(0, -1.0, 3.2, 0))]


def herd(p):
    s = p.s
    p.antlers = {}
    for d in HERD:
        k = {a: b for a, b in d.items() if a != "name"}
        x, y = d["x0"], d["y0"]
        snowprint(p, x + 1, y, 23 if not d.get("lying") else 27, 3.4)
        w = s.win(x - 46, y - 84, x + 50, y + 5)
        X, Y = s.grid(w)
        rgb, al, an, no = deer(X, Y, **k)
        s.paint(w, moonlit(rgb), al)
        p.antlers[d["name"]] = (an, no)


# ----------------------------------------------------------------------------------------- Santa --
SANTA = (118, 4, 262, 196)                      # his window
SX, SY = 214.0, 190.0                           # where he stands
COAL = ["#06060e", "#16141e", "#2c2a38", "#50505e", "#8c909c"]
BEARD = ["#5a6890", "#8c9cc4", "#c0cce4", "#e8eef8", "#ffffff", "#ffffff"]


def santa_head(P, X, Y, hx, hy, z=1.0, eyes="open", mouth="smile", brow=0.0, flop=0.0, cheeks=0.5, light=(-0.55, -0.83), tilt=0.0):
    """His head, three quarters to the left, upon the list P of figure() parts. (hx, hy): between his eyes."""
    hx, hy = round(hx), round(hy / 1.2) * 1.2
    x, y = (X - hx) / z, (Y - hy) / z
    if tilt:
        q = math.radians(tilt)
        x, y = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
    lt = dict(light=light)

    def add(d, c, **k):
        P.append((d * z, c, {**lt, **k}))
    # the hat's tail hangs behind him, on the right, and swings
    tx, ty = 19 + 3 * flop, 1 - 6 * flop
    hat = blob(x, y, [(-10.5, -8), (-8, -17), (0, -24.5), (9, -24), (16, -15), (tx + 1.5, ty - 4), (tx - 2.5, ty - 2), (11, -9), (9, -5), (0, -7.5)])
    add(hat, RED, r=6, bias=-0.02)
    add(circle(x, y, (tx, ty + 1.5), 4.2), BEARD, r=4, bias=0.02)
    face = blob(x, y, [(-11.5, -4), (-12.4, 2), (-10, 9), (0, 11), (10, 7), (11, -4), (0, -8)])
    skin = ramp(SKIN, 0.44 + 0.60 * (relief(face, 8, light, 0.5 / z, 0.6 / z) - 0.5) + 0.10 - 0.010 * np.clip(x, -8, 12))
    for cx, cy, r_ in ((3.6, 4.2, 4.4), (-9.6, 4.0, 3.0)):
        skin = lerp(skin, rgb8("#e8403c"), cheeks * np.exp(-(np.hypot(x - cx, y - cy) / r_) ** 2 * 1.2))
    add(face, skin)
    # beard: one great cloud
    bd = blob(x, y, [(10.8, -5), (13.0, 3), (13.6, 12), (9.5, 21), (1.5, 26.5), (-5, 28), (-9, 23), (-13.2, 16), (-13.8, 9), (-11.6, 5.0), (-7.5, 7.6), (-1, 7.8), (5.5, 7.0), (8.6, 1.5)])
    wv = 0.10 * np.sin((x * 0.9 + 1.8 * np.sin(y * 0.33)) * 1.25)
    add(bd, BEARD, tone=np.clip(relief(bd, 9, light, 0.5 / z, 0.6 / z) * 0.9 + 0.16 + wv * smooth(8, 12, y), 0, 1), outline=0.7, line=(0.16, 0.16, 0.30))
    # mouth, under the moustache
    if mouth == "laugh":
        d = ellipse(x, y, (-4.6, 11.4), 4.2, 3.6)
        add(d, ["#3c0810", "#7a1420", "#c04848"], tone=0.25 + 0.16 * (y - 10), outline=0.5)
    elif mouth == "o":
        add(ellipse(x, y, (-5.0, 11.2), 2.0, 2.4), ["#3c0810", "#7a1420"], tone=0.2 + 0 * x, outline=0.5)
    elif mouth == "smile":
        add(np.maximum(ellipse(x, y, (-4.8, 10.6), 3.2, 1.9), 10.0 - y), ["#7a1420", "#c04848"], tone=0.6 + 0 * x, outline=0.3)
    for sg in (1, -1):
        w_ = 1.0 if sg > 0 else 0.72
        m = blob(x, y, [(-5.4, 6.0), (-5.4 + sg * 4 * w_, 5.0), (-5.4 + sg * 9.5 * w_, 7.4), (-5.4 + sg * 11.5 * w_, 4.0), (-5.4 + sg * 10.4 * w_, 10.6), (-5.4 + sg * 5 * w_, 10.8), (-5.4, 9.0)], 5)
        add(m, BEARD, r=3, bias=0.16, outline=0.55, line=(0.34, 0.36, 0.55))
    # nose
    add(ellipse(x, y, (-7.4, 3.2), 3.6, 3.2), ["#7c2418", "#c85038", "#f08060", "#ffb090", "#ffe0c8"], r=3.4, bias=0.10, outline=0.5, line=(0.50, 0.16, 0.12))
    # eyes and brows
    for ex, w_ in ((-10.0, 0.78), (-2.2, 1.0)):
        ey = -1.0
        if eyes == "shut":
            add(np.maximum(np.abs(y - ey - 0.8 + 0.12 * (x - ex) ** 2) - 0.6, np.abs(x - ex) - 2.5 * w_), WOOD, tone=0 * x, outline=0)
        elif eyes == "happy":
            add(np.maximum(np.abs(y - ey + 0.6 - 0.18 * (x - ex) ** 2) - 0.7, np.abs(x - ex) - 2.7 * w_), WOOD, tone=0 * x, outline=0)
        elif eyes == "squeeze":
            f = 1 if ex > -5 else -1
            add(np.maximum(np.abs(np.abs(y - ey) - 0.62 * np.clip((x - ex) * f + 2.0, 0, 9)) - 0.55, np.abs(x - ex) - 2.2 * w_), WOOD, tone=0 * x, outline=0)
        else:
            gx, gy = dict(open=(-0.6, 0.1), us=(0.3, 0.1), down=(-0.8, 0.9), up=(-0.2, -1.0), right=(1.0, 0.3), wide=(-0.4, 0.2))[eyes]
            e = ellipse(x, y, (ex, ey), 2.6 * w_, 3.0 if eyes == "wide" else 2.5)
            add(e, WHITE, tone=1 + 0 * x, outline=0.5, line=(0.36, 0.12, 0.12))
            add(np.maximum(ellipse(x, y, (ex + gx * w_, ey + gy), 1.7, 1.9), e), ["#101430", "#2c4c94"], tone=0.25 + 0 * x, outline=0)
            add(circle(x, y, (ex + gx * w_ - 0.6, ey + gy - 0.7), 0.6), WHITE, tone=1 + 0 * x, outline=0)
        by = ey - 4.9 - brow
        add(stroke_(x, y, [(ex - 3.4 * w_, by + 1.4), (ex, by - 0.6), (ex + 3.4 * w_, by + 1.0)], 1.35, 1.1, 4), BEARD, r=1.4, bias=0.2, outline=0.45, line=(0.34, 0.32, 0.50))
    # the hat's fur
    add(blob(x, y, [(-13.2, -8.0), (-9, -12.8), (0, -14.0), (9, -12.2), (13.2, -7), (12.0, -3.0), (6, -7.2), (0, -8.8), (-7, -8.2), (-12, -4.8)]), BEARD, r=3.2, bias=0.05)


def mitt(P, X, Y, x, y, turn=0.0, light=(-0.55, -0.83), grip=False):
    """A black mitten. turn: degrees, 0: fingers to the left."""
    q = math.radians(turn)
    u, v = (X - x) * math.cos(q) + (Y - y) * math.sin(q), -(X - x) * math.sin(q) + (Y - y) * math.cos(q)
    P.append((blob(u, v, [(3.5, -3), (-1, -4.2), (-6 + 1.6 * grip, -3), (-6.4 + 1.8 * grip, 1.4), (-2, 3.8), (3.5, 3)]), COAL, dict(r=3.4, bias=0.06, light=light)))
    P.append((blob(u, v, [(0, -3), (-2.8, -6.0 + 2 * grip), (-4.6, -5.0 + 2 * grip), (-3.0, -2)]), COAL, dict(r=2, bias=0.12, light=light, outline=0.5)))


def arm(P, X, Y, a, e, h, light=(-0.55, -0.83), r0=8.0, r1=6.0, bias=0.0, grip=False):
    """Shoulder, elbow, wrist; the mitten goes on in the forearm's direction."""
    d = F.melt(taper(X, Y, a, e, r0, r1 + 0.6), taper(X, Y, e, h, r1 + 0.6, r1 - 0.6), 3)
    P.append((d, RED, dict(r=6, bias=bias, light=light)))
    ln = math.dist(e, h) + 1e-6
    ux, uy = (h[0] - e[0]) / ln, (h[1] - e[1]) / ln
    mitt(P, X, Y, h[0] + ux * 5.0, h[1] + uy * 5.0, math.degrees(math.atan2(-uy, -ux)), light, grip)
    P.append((seg(X, Y, (h[0] - uy * 3.6, h[1] + ux * 3.6), (h[0] + uy * 3.6, h[1] - ux * 3.6)) - 3.1, BEARD, dict(r=3, bias=0.05, light=light)))


def boots(P, X, Y, x, y, up=(0, 0), wide=9.5):
    for sg, h in ((1, up[1]), (-1, up[0])):
        bx = x + sg * wide
        P.append((taper(X, Y, (bx - 0.5, y - 26 - h), (bx, y - 11 - h), 8.4, 7.6), RED, dict(r=6, bias=-0.16 if sg > 0 else -0.04)))
        P.append((blob(X, Y, [(bx + 5.6, y - 11 - h), (bx + 6, y - 1 - h), (bx + 5, y + 1.6 - h), (bx - 9, y + 1.6 - h), (bx - 11, y - 2 - h), (bx - 7.5, y - 5.4 - h), (bx - 5.6, y - 11 - h)]), COAL, dict(r=5, bias=0.02)))
        P.append((seg(X, Y, (bx - 5.6, y - 11.5 - h), (bx + 5.6, y - 11.5 - h)) - 2.9, BEARD, dict(r=3, bias=0.02)))


def coat(P, X, Y, x, y, b=0.0, light=(-0.55, -0.83)):
    """The great red coat: x, y between his feet. b: breath."""
    c = blob(X, Y, [(x - 17, y - 21), (x - 25 - b, y - 31), (x - 25.5 - b, y - 42), (x - 19, y - 55), (x - 9, y - 63), (x + 7, y - 63), (x + 17, y - 54), (x + 21.5, y - 40), (x + 21, y - 28), (x + 18.5, y - 21), (x, y - 18.5)])
    P.append((c, RED, dict(r=15, bias=-0.02, light=light)))
    fr = np.maximum(np.abs(X - x + 11 + 0.004 * (Y - y + 40) ** 2) - 2.9, np.maximum(c + 0.4, -(Y - y + 60)))
    P.append((fr, BEARD, dict(r=3, bias=0.02, light=light, outline=0.4)))
    belt = np.maximum(np.abs(Y - y + 36 - 5.0 * (1 - ((X - x + 2) / 24) ** 2)) - 3.1, c)
    P.append((belt, COAL, dict(tone=0.42 - 0.010 * (X - x) - 0.03 * (Y - y + 32), outline=0.5)))
    bk = box(X, Y, x - 16.5, y - 36, x - 6.5, y - 26.5, 1)
    P.append((bk, GOLD, dict(r=2, bias=0.10, light=light, outline=0.6)))
    P.append((bk + 2.6, COAL, dict(tone=0.3 + 0 * X, outline=0)))
    hem = np.maximum(np.abs(Y - y + 21.5 - 2.6 * (1 - ((X - x) / 21) ** 2)) - 3.4, seg(X, Y, (x - 18, y - 20), (x + 18, y - 20)) - 5.4)
    P.append((hem, BEARD, dict(tone=0.62 - 0.012 * (X - x) - 0.10 * (Y - y + 20) + 0.16 * (noise(X, Y, 2.4, 9) - 0.5), outline=0.8)))


def rod_parts(P, X, Y, hand, tip, bend=0.0, line_to=None):
    """A bamboo rod, bent by what hangs on it, and the line."""
    mx, my = (hand[0] + tip[0]) / 2, (hand[1] + tip[1]) / 2
    ln = math.dist(hand, tip)
    nx, ny = -(tip[1] - hand[1]) / ln, (tip[0] - hand[0]) / ln
    bt = (hand[0] - (tip[0] - hand[0]) * 0.22, hand[1] - (tip[1] - hand[1]) * 0.22)
    d = stroke_(X, Y, [bt, hand, (mx + nx * bend, my + ny * bend), tip], 1.7, 0.55)
    if line_to:
        P.append((np.maximum(np.abs(X - math.floor(tip[0]) - 0.5) - 0.5, np.maximum(tip[1] - Y, Y - line_to)), BEARD, dict(tone=0.62 + 0 * X, outline=0)))
    P.append((d, HONEY, dict(r=1.6, bias=0.18, outline=0.6)))


def santa(X, Y, pose="stand", eyes="open", mouth="smile", brow=0.0, flop=0.0, b=0.0, dx=0.0, dy=0.0, lean=0.0, near="hip", rod=None, tilt=0.0, bite=None):
    """pose: stand, leap (in the air), stuck (in the chimney). near: what his near arm does. rod: (tip x, tip y, the
    turn of the reel). bite: a cookie in his hand, how much of it is gone."""
    P = []
    x, y = SX + dx, SY + dy
    if pose == "stuck":
        x, y = FC + dx, CAPY + 33 + dy
        U, V = F.turned(X, Y, (FC, CAPY), lean)
        coat(P, U, V, x, y, b)
        if near == "push":
            arm(P, U, V, (x + 14, y - 53), (x + 31, y - 49), (x + 26, y - 41), bias=-0.06)
            arm(P, U, V, (x - 15, y - 53), (x - 32, y - 49), (x - 27, y - 41), bias=0.04)
        else:
            arm(P, U, V, (x + 14, y - 54), (x + 29, y - 60), (x + 31, y - 72), bias=-0.04)
            arm(P, U, V, (x - 15, y - 54), (x - 30, y - 60), (x - 32, y - 72), bias=0.04)
        santa_head(P, U, V, x - 4, y - 71, 1.0, eyes, mouth, brow, flop, 0.75, tilt=tilt)
        rgb, al = figure(P, X, Y, outline=0.9, line_=(0.13, 0.03, 0.10), tones=6)
        rim = CAPY + 3.2 * np.sqrt(np.clip(1 - ((X - FC) / 22) ** 2, 0, 1)) - 0.5          # below the rim there is only chimney
        return rgb, al * np.where(np.abs(X - FC) < 22, aa(Y - rim), aa(Y - CAPY + 1.5))
    U, V = F.turned(X, Y, (x, y), lean) if lean else (X, Y)
    far, sh = (x - 17, y - 53), (x + 14, y - 53)
    if near == "peek":
        arm(P, U, V, far, (x - 29, y - 58), (x - 33, y - 66))
    elif pose == "leap":
        arm(P, U, V, far, (x - 29, y - 60), (x - 35, y - 71))
    elif rod is None and near != "belly":
        arm(P, U, V, far, (x - 28, y - 43), (x - 27, y - 32), bias=0.02)
    boots(P, U, V, x, y, (9, 14) if pose == "leap" else (0, 0))
    coat(P, U, V, x, y, b)
    if rod is not None:
        hd = (x - 25, y - 46)
        rod_parts(P, U, V, hd, rod[:2], 6, CAPY + 2)
        arm(P, U, V, far, (x - 29, y - 42), (x - 25.6, y - 42.5), grip=True, bias=0.05, r0=7)
    elif near == "belly":
        arm(P, U, V, far, (x - 30, y - 44), (x - 22, y - 36), bias=0.05)
    santa_head(P, U, V, x - 5, y - 70 + 0.3 * b, 1.0, eyes, mouth, brow, flop, tilt=tilt)
    if rod is not None:
        ux, uy = hd[0] - rod[0], hd[1] - rod[1]
        k_ = math.hypot(ux, uy)
        c = (hd[0] + ux / k_ * 13, hd[1] + uy / k_ * 13 + 2)             # the reel, and the hand that turns it
        P.append((circle(U, V, c, 4.6), GOLD, dict(r=3.5, bias=0.06)))
        P.append((circle(U, V, c, 1.2), COAL, dict(tone=0.2 + 0 * U, outline=0)))
        a = TAU * rod[2]
        k = (c[0] + 4.6 * math.cos(a), c[1] + 4.6 * math.sin(a))
        arm(P, U, V, sh, (x + 19, y - 36), (k[0] + 10, k[1] + 1), grip=True, bias=0.02)
    elif pose == "leap":
        arm(P, U, V, sh, (x + 27, y - 60), (x + 32, y - 73))
    elif near == "hip":
        arm(P, U, V, sh, (x + 29, y - 42), (x + 20, y - 34), bias=-0.02)
    elif near == "nose":
        arm(P, U, V, sh, (x + 18, y - 40), (x + 5, y - 52), bias=0.02)
        P.append((taper(U, V, (x - 2, y - 57), (x - 8.5, y - 66), 1.9, 1.6), COAL, dict(r=2, bias=0.12)))
    elif near == "up":                                                  # he has it: one finger to heaven
        arm(P, U, V, sh, (x + 28, y - 60), (x + 26, y - 74))
        P.append((taper(U, V, (x + 24.8, y - 83), (x + 24.4, y - 92), 1.9, 1.6), COAL, dict(r=2, bias=0.12)))
    elif near in ("wave", "wave2"):
        arm(P, U, V, sh, (x + 30, y - 58), (x + 28 + (7 if near == "wave" else -3), y - 72))
    elif near == "belly":
        arm(P, U, V, sh, (x + 26, y - 41), (x + 12, y - 36))
    elif near == "peek":
        arm(P, U, V, sh, (x + 3, y - 55), (x - 13, y - 58))
    elif near == "eat":
        arm(P, U, V, sh, (x + 18, y - 39), (x + 6, y - 48), bias=0.02)
        ck = cookie(U, V, x - 3.5, y - 56.5, 6.8, 1.0, 0.22)
        if bite:
            ck = [(np.maximum(q[0], bite - np.hypot(U - x + 7.5, V - y + 60.5)), *q[1:]) for q in ck]
        P += ck
    return figure(P, X, Y, outline=0.9, line_=(0.13, 0.03, 0.10), tones=6)


def santa_pose(X, Y, k):
    rgb, al = santa(X, Y, **k)
    return moonlit(rgb, 1.06), al


# ============================================================================== THE LOFT, 240-480 ==
LFLOOR = 440.0                                  # where its back wall meets its floor
LANTERN = (84.0, 338.0)
ROUND = (257.0, 356.0, 25.0)                    # the round window
FLUE = (142.0, 270.0, 178.0, 446.0)             # the chimney cut open


def loft_light(X, Y):
    amb = np.array([0.42, 0.29, 0.31], np.float32)
    a = np.exp(-(np.hypot((X - LANTERN[0]) / 1.05, Y - LANTERN[1] - 10) / 62) ** 1.7)
    b = np.exp(-(np.hypot((X - 66) / 1.5, (Y - 412)) / 34) ** 2)            # the mice's candle
    f = np.exp(-(np.hypot((X - FC) / 0.9, (Y - 452) / 1.7) / 46) ** 2)
    m = np.exp(-(np.hypot(X - ROUND[0] - (Y - 356) * 0.05, (Y - 372) / 1.35) / 46) ** 2)
    L = amb + a[..., None] * np.array([1.15, 0.80, 0.40], np.float32) + b[..., None] * np.array([0.42, 0.30, 0.14], np.float32)
    L = L + f[..., None] * np.array([0.60, 0.32, 0.14], np.float32) + m[..., None] * np.array([0.34, 0.40, 0.62], np.float32)
    return (L * (1 - 0.45 * smooth(268, 240, Y))[..., None]).astype(np.float32)


def loft_shell(p):
    s = p.s
    # the back wall
    w = s.win(0, 284, 320, LFLOOR + 3)
    X, Y = s.grid(w)
    p.put(w, logs(X, Y, [284, 303, 321, 340, 358, 377, 396, 414, 440], 60) * 0.95)
    # the underside of the roof: boards, and the round rafters that carry them, running away from us
    w = s.win(0, 238, 320, 296)
    X, Y = s.grid(w)
    f = np.clip((Y - 240) / 52, 0, 1)                                    # 0 at the front, 1 at the wall plate
    u = (X - FC) / (1 - 0.20 * f)
    bd = np.mod(Y + 0.6 * np.sin(u / 40), 8.6)
    t = 0.34 - 0.16 * f + 0.16 * (noise(X, Y, (30, 1.5), 61) - 0.5) + 0.10 * (F.hash2(np.floor(Y / 8.6), np.floor(u / 90), 3) - 0.5) - 0.24 * (bd < 0.9)
    p.put(w, ramp(OLD, t))
    for x in (-132, -88, -44, 0, 44, 88, 132):
        d = np.abs(u - x) - 5.2
        s.shade(w, 0.5 * np.clip(1 - (np.abs(u - x - 5) - 5) / 5, 0, 1))
        v = (u - x) / 5.2
        t = 0.52 - 0.34 * v * (1 if x > -76 else -1) - 0.42 * v * v + 0.14 * (noise(u, Y, (1.6, 26), 62) - 0.5)
        p.put(w, (0.04, 0.015, 0.02), aa(d - 0.8))
        p.put(w, ramp(WOOD, t), aa(d))
    # the wall plate they rest on
    w = s.win(0, 284, 320, 304)
    X, Y = s.grid(w)
    p.put(w, logs(X, Y, [286, 301], 64, WOOD, 1.0), aa(np.maximum(286 - Y, Y - 301)))
    s.shade(s.win(0, 300, 320, 310), 0.5 * smooth(309, 301, s.grid(s.win(0, 300, 320, 310))[1]))
    # the floor
    w = s.win(0, LFLOOR, 320, 470)
    X, Y = s.grid(w)
    z = 30.0 / (Y - 398)
    u = (X - FC) * z
    n = np.floor(u / 12.0)
    v = u - n * 12.0
    k = F.hash2(n, n * 0, 65)
    t = 0.46 + 0.22 * (k - 0.5) + 0.26 * (F.grain(z * 190 + 70 * k, u + 31 * k, 66, 1.0, 0.4) - 0.5) - 0.36 * (np.minimum(v, 12 - v) / z < 0.9)
    p.put(w, ramp(WOOD, steps(t, 9, 0.4)))
    s.shade(w, 0.6 * smooth(LFLOOR + 7, LFLOOR, Y))


def loft_chimney(p):
    """The chimney goes up through the house; its front is left out here, so that one sees what comes down it."""
    s = p.s
    w = s.win(100, 238, 220, 478)
    X, Y = s.grid(w)
    b = np.abs(X - FC) - 46 + (Y < 300) * 0 + (noise(X, Y, (30, 13), 9) - 0.5) * 2.4
    s.shade(w, 0.70 * np.clip(1 - b / 12, 0, 1) * (0.35 + 0.65 * (X > FC)))
    pts = pack(108, 236, 212, 480, ((10.0, 80), (8.0, 260), (6.0, 900), (4.4, 1900), (3.3, 2000)), 91)
    rgb, d, num, k = stones(X, Y, pts, index=True)
    p.put(w, rgb, aa(b))
    # whole stones are left out, so the edge is theirs
    x0, y0, x1, y1 = FLUE
    gone = np.array([x0 - 3 < q[0] < x1 + 3 and y0 < q[1] < y1 for q in pts])[k]
    gone |= (np.abs(X - FC) < 16) & (Y > y0 - 2) & (Y < y1 + 4)
    gone &= (np.abs(X - FC) < 29) & (Y > y0 - 8) & (Y < y1 + 8)
    lit = np.clip(0.06 + 0.94 * np.exp(-(456 - Y) / 80.0), 0, 1)
    row = np.floor(Y / 6.4)
    bu = np.mod(X + 5.5 * np.mod(row, 2), 11.0)
    br = np.minimum(np.minimum(bu, 11 - bu), np.minimum(np.mod(Y, 6.4), 6.4 - np.mod(Y, 6.4)))
    kb = F.hash2(np.floor((X + 5.5 * np.mod(row, 2)) / 11), row, 13)
    t = 0.10 + 0.58 * lit ** 1.2 + 0.10 * (kb - 0.5) - 0.10 * (br < 0.8)
    soot = ["#070306", "#200a0a", "#4c180c", "#8c380e", "#d87020", "#ffb448"]
    s.paint(w, ramp(soot, t), gone)
    far = np.ones(gone.shape, bool)                                     # how thick the wall is: the cut faces catch the glow
    for q in range(1, 9):
        far &= np.roll(gone, q, 1) & np.roll(gone, -q, 1)
    face = gone & ~far
    t = 0.20 + 0.72 * lit + 0.16 * (F.hash2(np.floor(Y / 5.4), 0 * X + (X > FC), 9) - 0.5) - 0.22 * (np.mod(Y, 5.4) < 0.9)
    s.paint(w, ramp(["#12080a", "#3c160e", "#80361a", "#c4682e", "#f8b058"], t), face)
    up_ = gone & ~np.roll(gone, 12, 0)                                   # under the top edge it is black
    s.shade(w, 0.75 * up_, (0.02, 0.008, 0.012))
    edge = (~gone) & (np.roll(gone, 3, 0) | np.roll(gone, 2, 1) | np.roll(gone, -2, 1) | np.roll(gone, -3, 0)) & (b < 0)
    s.paint(w, (0.05, 0.015, 0.015), 0.85 * edge)
    p.fluemask = np.zeros((s.h, 320), bool)
    p.fluemask[s.small(w)] = F.Scene.down(far.astype(np.float32)) > 0.9
    w = s.win(136, 396, 184, 456)
    X, Y = s.grid(w)
    s.glow(w, 0.40 * np.exp(-np.hypot((X - FC) / 16, (Y - 454) / 26) ** 2), rgb8("#ff8c28"))


def round_window(p):
    s = p.s
    cx, cy, r = ROUND
    p.drop((cx - 40, cy - 40, cx + 46, cy + 50), lambda X, Y: circle(X, Y, (cx, cy), r + 6), 3, 5, 8, 0.7)
    w = s.win(cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9)
    X, Y = s.grid(w)
    q = np.hypot(X - cx, Y - cy)
    sky = np.zeros(X.shape + (3,), np.float32) + rgb8(PANE)
    hill = cy + 13 + 3 * np.sin(X / 9.0)
    sky = lerp(sky, ramp(FROST, 0.80 - 0.02 * (Y - hill)), aa(hill - Y))
    for x, h in ((cx - 16, 26), (cx - 9, 17), (cx + 17, 22)):
        b_ = cy + 18
        f = np.clip((Y - b_ + h) / h, 0, 1)
        saw = np.mod(f * 5, 1)
        d = np.abs(X - x) - h * 0.30 * f * (0.5 + 0.5 * saw)
        sky = np.where(((d < 0) & (Y > b_ - h) & (Y < b_))[..., None], ramp(["#0c1838", "#163058", "#7a9ccc"], 0.15 + 0.55 * (saw < 0.3)), sky)
    s.paint(w, sky, aa(q - r))
    s.paint(w, ramp(FROST, 0.96), aa(np.maximum(q - r, cy + r - 6.5 - 0.05 * (X - cx) ** 2 * -1 - Y)))
    bars = np.minimum(np.abs(X - cx), np.abs(Y - cy)) - 1.6
    s.paint(w, ramp(OLD, 0.42 + 0.3 * relief(bars, 1.6, (-0.8, -0.2))), aa(np.maximum(bars, q - r)))
    ring = np.maximum(q - r - 7, r - q)
    th = np.arctan2(Y - cy, X - cx)
    j = np.abs(np.mod(th * 8 / TAU, 1.0) - 0.5) * 2
    t = 0.30 + 0.5 * relief(ring, 3.4, (-0.9, -0.3)) + 0.14 * (noise(th * 26, q, (5, 1.5), 7) - 0.5) - 0.3 * (j > 0.97)
    p.put(w, (0.04, 0.015, 0.02), aa(ring - 0.8))
    p.put(w, ramp(WOOD, t) * 1.3, aa(ring))
    p.roundsky = (w, F.Scene.down(aa(np.maximum(q - r + 0.6, -bars + 0.4))) > 0.6)


def beams(p):
    """The frame that stands in front: two posts, their knees, a pole between the posts and the chimney."""
    s = p.s
    # poles
    for x0, x1, y in ((30, 114, 316), (206, 290, 312)):
        p.drop((x0, y - 6, x1, y + 16), lambda X, Y: box(X, Y, x0, y - 3, x1, y + 3), 1, 6, 5, 0.5)
        p.solid((x0 - 2, y - 6, x1 + 2, y + 6), lambda X, Y: np.maximum(np.abs(Y - y - 0.8 * np.sin(X / 17.0)) - 3.0, np.maximum(x0 - X, X - x1)), HONEY, r=3, bias=-0.06)
    for x, sg in ((26, 1), (296, -1)):
        w = s.win(x - 26, 238, x + 60, 470) if sg > 0 else s.win(x - 60, 238, x + 26, 470)
        X, Y = s.grid(w)
        fire = (0.95 * sg, -0.1)
        knee = stroke_(X, Y, [(x + sg * 4, 330), (x + sg * 11, 296), (x + sg * 30, 266), (x + sg * 54, 247)], 6.6, 6.0)
        post = np.maximum(np.abs(X - x - 1.0 * np.sin(Y / 31.0)) - 9.6, Y - 456)
        s.shade(w, 0.45 * np.clip(1 - (np.abs(X - x + 9 * sg) - 9) / 9, 0, 1) * (Y > 300) * (Y < 456))
        for d, vert in ((knee, 0), (post, 1)):
            g = noise(X, Y, (1.7, 34) if vert else (4, 4), 70 + vert)
            t = relief(d, 9 if vert else 6, fire) * 0.80 + 0.06 + 0.22 * (g - 0.5)
            if vert:
                c = noise(X, Y, (2.2, 60), 73)
                t = np.where(c > 0.82, t - 0.2, t)
                for kx, ky in ((x - 2, 372), (x + 3, 286), (x + 1, 428)):
                    q = np.hypot(X - kx, (Y - ky) / 1.5)
                    t = np.where(q < 3.6, t + 0.12 * np.sin(q * 3.2) - 0.12 * (q < 1.4), t)
            p.put(w, (0.04, 0.015, 0.02), aa(d - 0.9))
            p.put(w, ramp(WOOD, steps(t, 9, 0.4)) * 1.1, aa(d))
        for yy in (312, 330):                                           # treenails
            p.solid((x - 6, yy - 4, x + 6, yy + 4), lambda X, Y: circle(X, Y, (x + sg * 2, yy), 1.7), HONEY, r=1.7, bias=0.1)
    # the front beam, high up, deep in shade
    w = s.win(0, 240, 320, 256)
    X, Y = s.grid(w)
    p.put(w, logs(X, Y, [234, 253], 66, WOOD, 1.0) * 1.0, aa(Y - 252.5))
    s.shade(s.win(0, 251, 320, 262), 0.6 * smooth(261, 252, s.grid(s.win(0, 251, 320, 262))[1]))


def lantern(p):
    s = p.s
    x, y = LANTERN
    w = s.win(x - 12, 314, x + 12, y + 20)
    X, Y = s.grid(w)
    P = [(np.maximum(np.abs(X - x) - 0.7, np.maximum(318 - Y, Y - y + 12)), IRON, dict(tone=0.6 + 0 * X, outline=0.5)),
         (np.abs(ellipse(X, Y, (x, y - 11), 5, 5)) - 0.6, IRON, dict(tone=0.7 + 0 * X, outline=0.5)),
         (poly(X, Y, [(x - 3, y - 12), (x + 3, y - 12), (x + 8, y - 6), (x - 8, y - 6)]), COPPER, dict(r=3, bias=0.05)),
         (blob(X, Y, [(x - 6, y - 6), (x + 6, y - 6), (x + 7.4, y + 2), (x + 6, y + 9), (x - 6, y + 9), (x - 7.4, y + 2)], 4), GOLD, dict(tone=1.0 - 0.055 * np.hypot(X - x, (Y - y - 2) * 0.9), outline=0.7)),
         (np.maximum(np.abs(np.abs(X - x) - 3.6) - 0.5, np.abs(Y - y - 1.5) - 7), COPPER, dict(tone=0.3 + 0 * X, outline=0)),
         (box(X, Y, x - 8, y + 9, x + 8, y + 13, 1), COPPER, dict(r=2, bias=0.05))]
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR)
    s.paint(w, rgb, al)
    w = s.win(x - 46, y - 44, x + 46, y + 56)
    X, Y = s.grid(w)
    s.glow(w, 0.42 * np.exp(-np.hypot(X - x, Y - y - 2) / 15), rgb8("#ffa840"))


def snowshoes(p, x, y):
    s = p.s
    for sg in (1, -1):
        w = s.win(x - 26, y - 32, x + 26, y + 34)
        X, Y = s.grid(w)
        U, V = F.turned(X, Y, (x, y), 26 * sg)
        d = blob(U, V, [(x - 7.6, y - 14), (x - 5, y - 24), (x + 5, y - 24), (x + 7.6, y - 14), (x + 6.6, y + 4), (x + 1.4, y + 26), (x - 1.4, y + 26), (x - 6.6, y + 4)])
        s.shade(w, 0.45 * np.clip(0.5 - (np.roll(np.roll(d, 5, 0), 3, 1)) / 3, 0, 1) * (np.roll(d, 5, 0) > -4))
        net = np.minimum(np.abs(np.mod(U + V, 4.6) - 2.3), np.abs(np.mod(U - V, 4.6) - 2.3))
        p.put(w, ramp(LINEN, 0.42), aa(net - 0.42) * aa(d + 1))
        p.put(w, (0.04, 0.015, 0.02), aa(np.abs(d + 0.8) - 1.9))
        p.put(w, ramp(HONEY, 0.40 + 0.5 * relief(np.abs(d + 0.8) - 1.3, 1.3, (0.6, -0.6))), aa(np.abs(d + 0.8) - 1.3))
        for yy in (-10, 6):
            bar = np.maximum(np.abs(V - y - yy) - 1.1, d)
            p.put(w, ramp(HONEY, 0.55), aa(bar))


def herbs(p, x, y, kind):
    """Bunches hung to dry from the pole."""
    rng = np.random.default_rng(int(x))
    L = []
    sun = 1 if LANTERN[0] > x else -1                                    # the lantern's side of the bunch
    for i in range(60):
        a = rng.uniform(-0.50, 0.50) * (1 if i > 16 else 0.8)
        ln = rng.uniform(13, 27) * (1 - 0.35 * abs(a))
        e = (x + ln * math.sin(a), y + ln * math.cos(a))
        lit = 0.30 + 0.62 * a * sun + 0.25 * (i / 60.0)
        L.append((((x + 1.5 * a, y), e), 0.8, lit - 0.12, 0))
        for k in range(3):
            f = rng.uniform(0.45, 1.0)
            q = (x + ln * f * math.sin(a), y + ln * f * math.cos(a))
            L.append(((q, (q[0] + rng.uniform(-2.6, 2.6), q[1] + rng.uniform(0.5, 3))), 1.6, lit + 0.10 * f + rng.uniform(-0.06, 0.12), 1))
    cols = {0: ["#0c1810", "#24402a", "#4c7040", "#86a060", "#c8d498"], 1: ["#1c1020", "#442850", "#7a4c84", "#b080b0", "#e4c0dc"], 2: ["#280c08", "#601c10", "#a03820", "#d86838", "#f8b070"]}[kind]
    strokes(p, (x - 16, y - 3, x + 16, y + 32), L, cols, lit=1.2)
    p.solid((x - 4, y - 5, x + 4, y + 6), lambda X, Y: box(X, Y, x - 2, y - 3, x + 2, y + 2.4), RED, r=1.5, bias=0.1)


TRUNK = (38, 416, 104, 456)


def trunk(p):
    """An old sea chest with a round lid. The mice keep Christmas on it."""
    s = p.s
    x0, y0, x1, y1 = TRUNK
    shadow_at(p, (x0 + x1) / 2, y1, 40, 6, 0.8)
    w = s.win(x0 - 6, y0 - 8, x1 + 8, y1 + 4)
    X, Y = s.grid(w)
    lid = np.maximum(box(X, Y, x0 - 1, y0 - 2, x1 + 1, y0 + 26, 11), Y - y0 - 14)
    bod = box(X, Y, x0, y0 + 13, x1, y1, 1)
    pl = np.mod(X - x0, 11)
    t = 0.46 + 0.16 * (noise(X, Y, (16, 1.4), 71) - 0.5) - 0.012 * (Y - y0 - 14)
    P = [(bod, WOOD, dict(tone=t - 0.3 * (np.mod(Y - y0, 12.5) < 0.9))), (lid, WOOD, dict(tone=0.64 - 0.020 * (Y - y0) + 0.14 * (noise(X, Y, (16, 1.4), 72) - 0.5) - 0.25 * (np.mod(Y - y0, 6.5) < 0.8)))]
    for x in (x0 + 8, x1 - 8):
        P.append((np.maximum(np.abs(X - x) - 2.4, np.minimum(lid, bod) + 0.3), COPPER, dict(tone=0.58 - 0.010 * (Y - y0), outline=0.4)))
        for yy in range(int(y0) + 3, int(y1), 7):
            P.append((circle(X, Y, (x, yy), 0.8), GOLD, dict(tone=0.8 + 0 * X, outline=0)))
    P.append((np.maximum(np.abs(Y - y0 - 13.6) - 1.4, np.abs(X - (x0 + x1) / 2) - 34), COPPER, dict(tone=0.5 + 0 * X, outline=0.4)))
    P.append((box(X, Y, 67, y0 + 9, 75, y0 + 20, 1.5), GOLD, dict(r=2, bias=0.05, outline=0.7)))
    P.append((np.minimum(circle(X, Y, (71, y0 + 15), 1.2), box(X, Y, 70.4, y0 + 15, 71.6, y0 + 18)), WOOD, dict(tone=0 * X, outline=0)))
    rgb, al = figure(P, X, Y, outline=0.9, line_=INKR)
    p.put(w, rgb * 1.1, al)
    # a corner of lace hangs out of it, a cloth lies on it
    c = blob(X, Y, [(44, y0 - 3), (70, y0 - 4.4), (97, y0 - 3), (99, y0 + 4), (92, y0 + 7), (84, y0 + 4.5), (76, y0 + 7.4), (68, y0 + 4.6), (60, y0 + 7.4), (52, y0 + 4.6), (45, y0 + 6.6), (42, y0 + 2)])
    p.put(w, INKR, aa(c - 0.8))
    p.put(w, ramp(LINEN, 0.70 - 0.05 * (Y - y0) + 0.10 * np.sin(X * 0.8)), aa(c))


MICEY = TRUNK[1] - 2.0


def mouse_tree(p):
    """A sprig in a thimble, dressed with what mice find: berries, a button, a crumb of tinsel."""
    s = p.s
    cx, foot, tip = 72.0, MICEY - 5, MICEY - 40
    p.solid((cx - 6, foot - 2, cx + 6, foot + 7), lambda X, Y: poly(X, Y, [(cx - 3.6, foot - 0.5), (cx + 3.6, foot - 0.5), (cx + 4.6, foot + 5.5), (cx - 4.6, foot + 5.5)]), GOLD, r=3, bias=0.0)
    L, tips = boughs(cx, foot + 2, tip, 13.5, 3, tiers=7, fat=0.62)
    strokes(p, (cx - 18, tip - 4, cx + 18, foot + 6), L, FIR, lit=1.25)
    for x, y, c in ((-5, 10, RED), (4, 15, GOLD), (-3, 20, BLUE), (7, 25, RED), (-8, 26, GOLD), (1, 28, RED)):
        ball(p, cx + x, tip + y, 1.8, c, 0.5)
    w = s.win(cx - 7, tip - 7, cx + 7, tip + 6)
    X, Y = s.grid(w)
    d, _, _ = star(X, Y, (cx, tip - 0.5), 5.0)
    s.paint(w, rgb8("#7a3c08"), aa(d - 0.8))
    s.paint(w, ramp(GOLD, 0.85), aa(d))


def quilt(p):
    """Grandmother's quilt over its rack: patches, each its own cloth."""
    s = p.s
    x0, x1, y0, y1 = 212.0, 300.0, 398.0, 452.0
    shadow_at(p, 256, 459, 52, 5, 0.75)
    for x in (x0 - 3, x1 + 3):
        p.solid((x - 5, y0 - 9, x + 5, 466), lambda X, Y: union(taper(X, Y, (x, y0 - 2), (x, 460), 2.4, 2.8), circle(X, Y, (x, y0 - 4), 3.6)), HONEY, r=3)
    p.solid((x0 - 4, y0 - 3, x1 + 4, y0 + 5), lambda X, Y: box(X, Y, x0 - 2, y0 - 1.5, x1 + 2, y0 + 2), HONEY, r=2)
    w = s.win(x0, y0 - 6, x1, y1 + 8)
    X, Y = s.grid(w)
    fold = np.sin((X - x0) / 6.6 + 0.4 * np.sin(Y / 13.0))
    d = np.maximum(np.maximum(x0 + 4 - X, X - x1 + 4), np.maximum(y0 - 3.4 - Y, Y - y1 - 2.6 * fold * smooth(y0, y1, Y)))
    u = (X - x0 - 4) + 0.9 * fold * smooth(y0, y1, Y)
    v = Y - y0 + 4
    c = 11.4
    i, j = np.floor(u / c), np.floor(v / c)
    fu, fv = u / c - i, v / c - j
    odd = (i + j) % 2 > 0                                               # pinwheels: a cream half, a coloured half
    fd = np.where(odd, 1 - fu, fu)
    diag = fd + fv > 1
    pal = [RED, LINEN, SHAWL, GOLD, BLUE]
    kk = np.where(diag, 1, np.array([0, 2, 4, 3])[((np.floor(i / 2) + 2 * np.floor(j / 2)) % 4).astype(int)])
    t = 0.56 + 0.17 * fold * smooth(y0 - 4, y0 + 14, Y) - 0.10 * smooth(y0 + 20, y1, Y)
    dots = (np.hypot(np.mod(u, 3.8) - 1.9, np.mod(v, 3.8) - 1.9) < 0.8)
    rgb = np.zeros(X.shape + (3,), np.float32)
    for n, col in enumerate(pal):
        q = ramp(col, t + (0.20 if n in (0, 4, 2) else 0) * dots - 0.12 * (n == 1))
        rgb = np.where((kk == n)[..., None], q, rgb)
    seam = np.minimum(np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)), np.abs(fd + fv - 1) * 0.7) * c
    rgb = rgb * (1 - 0.32 * (seam < 0.6))[..., None]
    bind = d > -2.4
    rgb = np.where(bind[..., None], ramp(CRIM, t), rgb)
    p.put(w, INKR, aa(d - 0.9))
    p.put(w, rgb * 1.55, aa(d))


def skis(p):
    for x, y0, lean in ((52, 330, 5), (60, 334, 4)):
        P = [(x + lean + 2, y0 - 2), (x + lean, y0 + 8), (x, 444)]
        p.drop((x - 8, y0 - 6, x + 20, 448), lambda X, Y: stroke_(X, Y, P, 2.4), 3, 2, 3, 0.4)
        p.solid((x - 6, y0 - 6, x + 14, 448), lambda X, Y: stroke_(X, Y, P, 2.3, 2.3), RED if x == 52 else HONEY, r=2, light=(0.8, -0.3), bias=0.0)


# ---------------------------------------------------------------------------- those who live up there --
OWL = (232.0, 309.0)                            # where its feet are, on the pole
PLUME = ["#170e10", "#3c2620", "#6c4a34", "#a07850", "#d0ac7c", "#f4dfb4"]


def owl(X, Y, look=0.0, lids=0.0, puff=0.0, hop=0.0):
    """She sits on the pole and sees everything. look -1..1: her face turned; lids 0..1."""
    x, y = X - OWL[0], Y - OWL[1] + hop
    P = []
    lt = dict(light=(-0.8, 0.0))
    b = blob(x, y, [(-10 - puff, -16), (-9, -26), (0, -31), (9, -26), (10.5 + puff, -16), (8, -4), (0, 0), (-8, -4)])
    P.append((stroke_(x, y, [(3, -6), (5, 4), (4, 9)], 3.6, 2.6), PLUME, dict(r=3, bias=-0.12, **lt)))
    P.append((b, PLUME, dict(r=9, bias=-0.06, **lt)))
    row = np.floor((y + 30) / 3.6)
    u = np.mod(x + 2.0 * np.mod(row, 2), 4.0) - 2.0
    v = np.mod(y + 30, 3.6)
    chest = blob(x, y, [(-6.5, -16), (0, -19), (6.5, -16), (6, -5), (0, -1.5), (-6, -5)])
    P.append((np.maximum(chest, b), PLUME, dict(tone=0.80 - 0.02 * x - 0.36 * (np.hypot(u, v) > 2.1) * (v > 1), outline=0)))
    for sg in (-1, 1):
        wg = blob(x, y, [(sg * 6, -18), (sg * (10.5 + puff), -17), (sg * (11 + puff), -9), (sg * 7, -1.5), (sg * 5.4, -8)])
        P.append((wg, PLUME, dict(tone=np.clip(0.34 - 0.03 * x * 0.5 + 0.12 * np.sin(y * 1.6 + np.abs(x) * 0.9), 0, 1), outline=0.6)))
    hx = 2.4 * look
    X1, Y1 = x - hx, y + 24
    hd = blob(X1, Y1, [(-11, -8.6), (-6, -7.2), (0, -7.6), (6, -7.2), (11, -8.6), (10.6, 1), (7, 6), (0, 7.6), (-7, 6), (-10.6, 1)])
    P.append((hd, PLUME, dict(r=7, bias=0.0, **lt)))
    for sg in (-1, 1):
        ex, ey = sg * 4.6 + look * 1.0, 0.0
        q = np.hypot(X1 - ex, Y1 - ey)
        P.append((np.maximum(q - 5.2, (ex - X1) * sg - 4.6), PLUME, dict(tone=0.84 - 0.06 * q + 0.05 * np.sin(np.arctan2(Y1 - ey, X1 - ex) * 12), outline=0.4)))
        P.append((q - 3.2, GOLD, dict(tone=0.74 - 0.04 * (Y1 - ey), outline=0.6, line=(0.06, 0.02, 0.03))))
        P.append((np.hypot(X1 - ex - look * 1.0, Y1 - ey - 0.3) - 1.7, IRON, dict(tone=0 * x, outline=0)))
        P.append((np.hypot(X1 - ex - look * 1.0 + 0.8, Y1 - ey + 0.8) - 0.6, WHITE, dict(tone=1 + 0 * x, outline=0)))
        if lids:
            P.append((np.maximum(q - 3.7, Y1 - ey - (-3.6 + 7.4 * lids)), PLUME, dict(tone=0.60 + 0 * x, outline=0)))
            P.append((np.maximum(np.abs(Y1 - ey - (-3.6 + 7.4 * lids)) - 0.45, np.abs(X1 - ex) - 3.2), PLUME, dict(tone=0.05 + 0 * x, outline=0)))
        P.append((stroke_(X1, Y1, [(sg * 1.0 + look, -2.6), (sg * 6, -6.0), (sg * 11, -9)], 1.5, 0.7), PLUME, dict(tone=0.62 + 0 * x, outline=0.4)))
    P.append((blob(X1, Y1, [(-1.6 + look, 0.6), (1.6 + look, 0.6), (look * 1.3, 5.2)], 3), GOLD, dict(tone=0.55 + 0 * x, outline=0.5)))
    for sg in (-1, 1):
        P.append((np.minimum(ellipse(x, y, (sg * 3.4 - 1.2, 0.2), 1.3, 2.0), ellipse(x, y, (sg * 3.4 + 1.2, 0.2), 1.3, 2.0)), GOLD, dict(tone=0.5 + 0 * x, outline=0.5)))
    return figure(P, X, Y, outline=0.8, line_=INKR)


GREY = ["#1c161e", "#443a42", "#7a6c6e", "#b09c92", "#dcc8b0", "#fff0d8"]
TAN = ["#24120c", "#5a321c", "#946038", "#c89460", "#ecc490", "#ffe8c4"]


def mouse(P, X, Y, x, y, z=1.0, flip=1, cols=GREY, look=(0, 0), wear=None, ear=0.0, arms="down", eyes="open", hop=0.0):
    """A mouse on its hind legs, x, y between its feet, facing left (flip 1) or right (-1)."""
    u, v = (X - x) / z * flip, (Y - y + hop) / z
    lt = dict(light=(0.5 * flip, -0.75))

    def add(d, c, **k):
        P.append((d * z, c, {**lt, **k}))
    add(stroke_(u, v, [(5, -1.6), (11, -0.6), (14, -4), (12.6, -8)], 0.95, 0.55), ["#5c2c30", "#b06c68", "#f0b0a0"], r=1, bias=0.1, outline=0.5)
    bd = blob(u, v, [(-4.4, -12), (3.6, -12.6), (6.6, -6), (5.4, -0.4), (0, 0.6), (-5.2, -0.4), (-6, -5.6)])
    add(bd, cols, r=5)
    add(np.maximum(ellipse(u, v, (-3.4, -5), 3.0, 4.6), bd), cols, tone=0.86 + 0 * u, outline=0)
    add(union(ellipse(u, v, (-4.6, -0.2), 3.0, 1.2), ellipse(u, v, (2.4, 0), 3.0, 1.2)), ["#8c4c48", "#e09888", "#ffc8b4"], r=1.2, outline=0.5)
    if wear == "scarf":
        add(seg(u, v, (-5.0, -12.0), (4.6, -12.0)) - 1.6, RED, r=1.6, bias=0.15, outline=0.5)
        add(poly(u, v, [(2, -12), (5.4, -12), (7.4, -5), (4.4, -4.6)]), RED, r=1.6, bias=0.05, outline=0.5)
    elif wear == "apron":
        add(blob(u, v, [(-5, -9), (1.4, -9), (2.4, -1.4), (-6, -1.4)]), LINEN, r=2, bias=0.05, outline=0.5)
    elif wear == "vest":
        add(np.maximum(blob(u, v, [(-2.4, -12), (4, -12.4), (6.8, -6), (5.6, -3), (-0.4, -3.4)]), bd), SHAWL, r=3, bias=0.05, outline=0.4)
    hx, hy = -1.4 + look[0], -17.4 + look[1]
    a, b = u - hx, v - hy
    for sx, sy, r_, bi in ((5.4, -5.4 + ear, 4.4, -0.1), (-2.6, -6.6 + ear * 0.6, 4.4, 0.05)):
        add(circle(a, b, (sx, sy), r_), cols, r=4, bias=bi)
        add(circle(a, b, (sx - 0.5, sy + 0.3), r_ - 1.7), ["#8c4440", "#d88478", "#ffb8a4"], tone=0.5 - 0.05 * b, outline=0)
    hd = blob(a, b, [(-10, 2.2), (-6.4, -2.0), (-1, -5.2), (4.6, -4), (6.4, 0.6), (3.6, 4.8), (-3, 5.0), (-8.6, 4.2)])
    add(hd, cols, r=5, bias=0.05)
    add(np.maximum(blob(a, b, [(-10, 2.4), (-5, 1.8), (0, 4), (-3, 5.6), (-8.4, 4.6)]), hd), cols, tone=0.9 + 0 * a, outline=0)
    add(circle(a, b, (-9.6, 1.9), 1.5), ["#7c2430", "#e86078", "#ffc0c8"], r=1.5, bias=0.2, outline=0.4)
    if eyes == "open":
        add(ellipse(a, b, (-3.4, -0.6), 1.35, 1.7), IRON, tone=0 * a, outline=0)
        add(circle(a, b, (-3.9, -1.2), 0.6), WHITE, tone=1 + 0 * a, outline=0)
    else:
        add(np.maximum(np.abs(b + 0.2 - 0.25 * (a + 3.4) ** 2 * (1 if eyes == "happy" else -1)) - 0.5, np.abs(a + 3.4) - 1.9), IRON, tone=0 * a, outline=0)
    if arms == "down":
        add(taper(u, v, (-1, -9.6), (-6, -6.4), 1.7, 1.3), cols, r=1.6, bias=0.05, outline=0.6)
    elif arms == "up":
        add(taper(u, v, (-3, -10.4), (-8.6, -14.4), 1.7, 1.3), cols, r=1.6, bias=0.05, outline=0.6)
    elif arms == "point":
        add(taper(u, v, (-2, -10), (-10, -11), 1.7, 1.2), cols, r=1.6, bias=0.05, outline=0.6)


MICE = (36, 366, 118, 424)


def mice(X, Y, at="tree", k=0):
    """Father in his vest, mother in her apron, three little ones; what they look at is what we look at."""
    P = []
    y = MICEY + 1.6
    if at == "tree":                                                    # round their tree; k: who moves
        mouse(P, X, Y, 47, y, 1.0, -1, GREY, (0, 0.6 * (k == 1)), "vest", ear=0.6 * (k == 2), eyes="shut" if k == 3 else "open")
        mouse(P, X, Y, 97, y, 0.96, 1, TAN, (0.4 * (k == 2), 0), "apron", ear=0.7 * (k == 1), eyes="happy" if k in (2, 3) else "open")
        mouse(P, X, Y, 60, y + 3, 0.68, -1, TAN, (0, -0.6), "scarf", arms="up" if k in (1, 2) else "down", hop=1.6 * (k == 1))
        mouse(P, X, Y, 84, y + 3, 0.68, 1, GREY, (0, -0.6), "scarf", arms="up" if k in (2, 3) else "down", hop=1.6 * (k == 3))
    else:                                                               # everyone to the chimney
        up = {"high": -1.6, "level": 0.0, "low": 1.4}[at]
        dx = {"high": 0.8, "level": 0.0, "low": -0.6}[at]
        mouse(P, X, Y, 47, y, 1.0, -1, GREY, (dx, up), "vest", arms="point" if at != "low" else "down", ear=-0.4)
        mouse(P, X, Y, 97, y, 0.96, -1, TAN, (dx, up), "apron", arms="up" if at == "level" else "down", ear=-0.4)
        mouse(P, X, Y, 60, y + 3, 0.68, -1, TAN, (dx, up), "scarf", arms="up", hop=2.2 * (k == 1))
        mouse(P, X, Y, 84, y + 3, 0.68, -1, GREY, (dx, up), "scarf", arms="up", hop=2.2 * (k == 0))
    rgb, al = figure(P, X, Y, outline=0.7, line_=INKR, tones=5)
    return np.clip(rgb * np.array([1.12, 0.98, 0.82], np.float32), 0, 1), al


def paint_loft(p):
    s = p.s
    w = s.win(0, 238, 320, 482)
    X, Y = s.grid(w)
    p.L[w] = loft_light(X, Y)
    loft_shell(p)
    round_window(p)
    snowshoes(p, 80, 384)
    skis(p)
    loft_chimney(p)
    beams(p)
    herbs(p, 216, 316, 2)
    herbs(p, 46, 320, 0)
    herbs(p, 108, 320, 2)
    lantern(p)
    quilt(p)
    trunk(p)
    mouse_tree(p)
    loft_runs(p)


def woodpile(p):
    """Split birch and pine for the night, stacked against the wall."""
    s = p.s
    rows = [(656, (231, 243, 255)), (645.5, (237, 249, 261)), (635, (231.5, 243, 255)), (624.5, (237.5, 249)), (614.5, (232, 243.5))]
    s.shade(s.win(222, 604, 272, 668), 0.45 * np.ones(s.rgb[s.win(222, 604, 272, 668)].shape[:2]))
    for y, xs in rows:
        for x in xs:
            w = s.win(x - 9, y - 9, x + 9, y + 9)
            X, Y = s.grid(w)
            r = 5.6 + 0.7 * rnd(x, y)
            s.paint(w, (0.05, 0.015, 0.02), aa(circle(X, Y, (x, y), r + 0.9)))
            rgb, a = endgrain(X, Y, (x, y), r, int(x + y))
            p.put(w, rgb * (0.92 - 0.012 * (x - 231)), a)


# ==================================================================================== WHAT MOVES ==
def loft_runs(p):
    s = p.s
    m = np.zeros((s.h, 320), bool)
    w, k = p.roundsky
    m[s.small(w)] = k
    m &= np.abs(F.Scene.down(s.rgb) - rgb8(PANE)).max(-1) < 0.02
    s.flat |= m
    s.snow("round", m, layers=((55, 1, 1.8, 0.85),), n=8, ms=110, zone=None, backs=1, seed=6)
    x0, y0, x1, y1 = FLUE

    def sparks(X, Y, k):
        rgb = np.zeros(X.shape + (3,), np.float32)
        al = np.zeros(X.shape, np.float32)
        for i in range(5):
            x = 149 + 5.2 * i
            y = y1 + 6 - ((rnd(i, 2, 5) * 192 + 24.0 * k / 8) % 192)
            for j in range(8):                                          # one track, eight sparks on it
                yy = y1 + 6 - ((rnd(i, 2, 5) * 24 + 24 * j + 24.0 * k / 8))
                if rnd(i, j, 6) < 0.40 or not 352 < yy < 418:
                    continue
                xx = math.floor(x + 3.5 * math.sin(yy / 23.0 + i)) + 0.5
                on = (np.abs(X - xx) < 0.5) & (np.abs(Y - yy) < 1.0)
                rgb[on] = rgb8("#ff9a28")
                al[on] = 1
        return rgb, al
    s.animate("sparks", s.win(140, 346, 180, y1 + 6), sparks, 8, 8, 95, zone=None, free=p.fluemask)


def roof_runs(p):
    s = p.s

    def smoke(X, Y, k):
        """Puffs that swell as they climb. A pixel's story is WHEN a puff passes (one of 8) and how near the middle of
        the plume it is (one of 3): 24 stories, 24 colours, and so every edge is exactly where it was drawn."""
        h = CAPY - 2 - Y
        x = FC + 1 + 0.10 * h + 0.0048 * h * h + 3.4 * np.sin(h / 19.0)
        R = 7.0 + 0.19 * h
        d = np.abs(X - x) / R
        he = np.maximum(h + 0.42 * R * np.minimum(d * d, 1.1), 0)                         # a puff's front is round: its sides come later
        ph = 3.7 * np.log1p(he / 26.0)
        p = np.floor(np.mod(ph, 1.0) * 8)
        q = np.mod(p - k, 8)                                            # 0: its front is here
        swell = np.array([0.80, 0.98, 1.05, 1.02, 0.94, 0.84, 0.74, 0.70])[q.astype(int)]
        fade = smooth(112, 58, h) * smooth(-1, 7, h)
        lean = np.where(X < x, 0.10, -0.06)                             # the moon is on the left of it
        edge, mid, core = swell * (0.55 + 0.45 * fade), swell * 0.80 * fade + lean, (swell * 0.62 + lean * 1.4) * fade
        tone = np.array([2, 3, 4, 4, 3, 3, 2, 1])[q.astype(int)]          # light on its brow, dark behind it, where the next one comes
        tone = np.clip(tone - np.where(d < core, 0, np.where(d < mid, 1, 2)), 0, 4)
        rgb = np.stack([rgb8(c) for c in ("#3c4a88", "#56649c", "#7482b2", "#949fc8", "#b2bbda")])[tone.astype(int)]
        return rgb, 1.0 * (d < edge) * (h > 1) * (fade > 0.04)
    s.animate("smoke", s.win(130, 0, 250, 92), smoke, 8, 24, 150, zone="top")

    def twinkle(X, Y, k):
        rgb = np.zeros(X.shape + (3,), np.float32) + rgb8("#dfe8ff")
        al = np.zeros(X.shape, np.float32)
        px, py = np.floor(X).astype(int), np.floor(Y / 1.2).astype(int)
        for x, y, i in p.stars:
            b = [0.25, 0.6, 1.0, 0.6][(k + i // 5) % 4]
            al = np.where((px == x) & (py == y), b, al)
            if i % 15 == 0:
                al = np.where(((np.abs(px - x) + np.abs(py - y)) == 1), max(0, b - 0.55), al)
        return rgb, al
    s.animate("stars", s.win(0, 0, 320, 112), twinkle, 4, 6, 260, zone="top", free=~s.hide)
    an, _ = p.antlers["lamps"]
    for i, (x, y) in enumerate(an):
        x, y = round(x) + 0.0, round(y / 1.2) * 1.2

        def lamp(X, Y, k, x=x, y=y, i=i):
            on = 1.0 if (k + i) % 4 in (0, 1) else 0.12
            q = np.hypot(X - x, Y - y - 1)
            return np.where((q < 1.5)[..., None], ramp(BULBS[i % 4], 0.12 + 0.86 * on), rgb8("#1a1c40")), aa(q - 2.0)
        s.animate("antlers", s.win(x - 4, y - 4, x + 4, y + 5), lamp, 4, 7, 380, zone="top")
    _, (nx, ny) = p.antlers["rudolph"]

    def nose(X, Y, k):
        b = [0.0, 0.35, 0.8, 1.0, 0.8, 0.35][k]
        q = np.hypot(X - nx, Y - ny)
        c = ramp(["#a01018", "#e82820", "#ff7850"], 0.15 + 0.75 * b - 0.10 * (X - nx + Y - ny) * 0.4)
        c = np.where((np.hypot(X - nx + 1.2, Y - ny + 1.4) < 0.9)[..., None], rgb8("#ffe0d0"), c)
        return c, aa(q - 3.4)
    s.animate("nose", s.win(nx - 5, ny - 5, nx + 5, ny + 5), nose, 6, 5, 170, zone="top")
    m = np.zeros((s.h, 320), bool)
    m[:120] = True
    s.snow("far", m, layers=((16, 1, 1.5, 0.75),), n=8, ms=100, zone="top", backs=3, seed=11, slant=0.12)
    s.snow("near", m, layers=((9, 2, 3.0, 1.0),), n=8, ms=80, zone="top", backs=2, seed=12, slant=0.22)


HOME = -0.38                                     # six angles, evenly apart, and home is one of them
MRS_POSES = [dict(rock=HOME, **q) for q in (
    dict(), dict(eyes="shut"),                                          # 0 home, 1
    dict(eyes="fire", mouth="small"),                                   # 2 she hears something
    dict(eyes="up", mouth="small", brow=0.8),                           # 3 over her spectacles
    dict(eyes="wide", mouth="o", brow=1.4),                             # 4
    dict(eyes="fire", mouth="smile", brow=0.4),                         # 5
    dict(eyes="up", mouth="smile", brow=1.0),                           # 6
    dict(eyes="us", mouth="smile", brow=0.3),                           # 7
    dict(eyes="happy", mouth="laugh", brow=0.5),                        # 8
    dict(eyes="happy", mouth="laugh", nod=1.2, brow=0.5))] + [          # 9
    dict(rock=0.38, knit=1), dict(rock=1.14, knit=1), dict(rock=1.9, knit=1), dict(rock=-1.9), dict(rock=-1.14)]   # 10-14 the swing


CAT_POSES = [dict(), dict(breath=0.6), dict(breath=1.2), dict(ear=1.4), dict(up=0.5), dict(up=1.0, eyes="open", look=(-0.5, -0.7)), dict(up=1.0, eyes="wide", look=(-0.7, -0.5)),
             dict(up=1.0, eyes="wide", look=(-0.7, 0.2), tail=1.0), dict(up=1.0, eyes="open", look=(0.8, -0.4)), dict(up=1.0, eyes="shut")]
HOOK = (94, 582, 206, 696)
BOXW, BOXH = 23.0, 17.0


def hook_scene(X, Y, k):
    """The line in the fire's mouth: the parcel comes down, swings out over the fire, stands on the hearth; the hook goes for a cookie."""
    #   (line's end x, y, what hangs on it, the parcel's place on the floor or None, the cookie on the plate, seen only in the mouth)
    G, STAND = "gift", (145.0, 688.0)
    T = [(None, 0, None, None, 1, 0), (161, 596, G, None, 1, 1), (154, 611, G, None, 1, 1), (149, 632, G, None, 1, 0),
         (145, 661, G, None, 1, 0), (145, 646, "hook", STAND, 1, 0), (124, 640, "hook", STAND, 1, 0), (116, 657, "hook", STAND, 1, 0),
         (117, 642, "cookie", STAND, 0, 0), (146, 622, "cookie", STAND, 0, 0), (159, 600, "cookie", STAND, 0, 1), (None, 0, None, STAND, 0, 0)]
    hx, hy, what, stand, plate, behind = T[k]
    P = []

    def parcel(x, y):
        return gift_parts(X, Y, x - BOXW / 2, y - BOXH, x + BOXW / 2, y, SHAWL, RED, 6, "plain", GOLD)
    if stand:
        P += [((ellipse(X, Y, (stand[0], stand[1] + 0.5), 15, 2.6)), IRON, dict(tone=0 * X, outline=0))] + parcel(*stand)
    if plate:
        P += cookie(X, Y, STOOL[0] + 2.6, STOOL[1] - 5.0, 4.1)
    n = len(P)
    if hx is not None:
        top = (FC + (hx - FC) * 0.25, CROWN + 3)
        P.append((seg(X, Y, top, (hx, hy)) - 0.42, WHITE, dict(tone=0.72 + 0 * X, outline=0.35, line=(0.10, 0.04, 0.05))))
        if what == G:
            P += parcel(hx, hy + BOXH + 9.5)
        P.append((np.maximum(np.abs(np.hypot(X - hx, Y - hy - 2.2) - 2.0) - 0.62, -(Y - hy - 1.6) * (X > hx) * 1.0), IRON, dict(tone=0.95 + 0 * X, outline=0.4)))
        if what == "cookie":
            P += cookie(X, Y, hx, hy + 10.5, 7.4, 1.0, 0.18)
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, light=(0.5, -0.6))
    if behind:
        still = (Y > 640) & ((X < 128) | (stand is not None) * (Y > 652) * (X < 164))
        al = al * np.where(still, 1, aa(opening(X, Y) + 0.5) * (Y < SILL))
    rgb = rgb * np.array([1.16, 1.0, 0.82], np.float32)
    return np.clip(rgb, 0, 1), al


FLUEY = [274, 295, 316, 337, 358, 379, 400, 421, 440]
FLUEUP = [428, 393, 358, 323, 286]


def flue_scene(X, Y, k):
    """What comes down the chimney, and what goes up it."""
    P = []
    n = len(FLUEY)
    if k:
        gift = k <= n
        y = FLUEY[k - 1] if gift else FLUEUP[k - 1 - n]
        x = FC + (1 if k % 2 else -1)
        P.append((np.maximum(np.abs(X - 160.5) - 0.5, Y - y + 8), WHITE, dict(tone=0.66 + 0 * X, outline=0)))
        if gift:
            P += gift_parts(X, Y, x - 9, y - 1, x + 9, y + 12, SHAWL, RED, 5, "plain", GOLD)
        else:
            P += cookie(X, Y, x, y + 3.5, 8.6, 1.0, 0.24)
        P.append((np.maximum(np.abs(np.hypot(X - x, Y - y + 7) - 1.8) - 0.6, 0 * X - 9), IRON, dict(tone=0.95 + 0 * X, outline=0.4)))
    else:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, light=(0, 0.9))
    warm = np.clip((Y - 268) / 180, 0, 1)[..., None]
    return np.clip(rgb * (np.array([0.80, 0.62, 0.58], np.float32) * (1 - warm) + np.array([1.2, 0.95, 0.72], np.float32) * warm), 0, 1), al


SANTA_POSES = [dict(), dict(eyes="shut"), dict(eyes="us"), dict(eyes="up", mouth="o", brow=0.8),                                                   # 0-3 at his ease
               dict(near="wave", eyes="us", mouth="laugh"), dict(near="wave2", eyes="us", mouth="laugh"),                                         # 4 5
               dict(near="up", eyes="wide", mouth="laugh", brow=1.0),                                                                             # 6 he has it
               dict(near="nose", eyes="up", mouth="none", brow=0.5), dict(near="nose", eyes="happy", mouth="smile"),                              # 7 8 a finger aside of his nose
               dict(near="eat", eyes="open", mouth="laugh"), dict(near="eat", eyes="happy", mouth="smile", bite=7.0),                             # 9 10
               dict(near="belly", eyes="down", mouth="o", brow=0.6), dict(near="belly", eyes="happy", mouth="laugh"),                             # 11 12
               dict(near="none", rod=(160, 56, 0.0)), dict(near="none", rod=(160, 56, 0.5)),                                                      # 13 14 he fishes
               dict(near="none", rod=(160, 56, 0.5), eyes="wide", mouth="o", brow=1.0),                                                           # 15 a bite
               dict(pose="stuck", near="air", eyes="wide", mouth="o", brow=1.0),                                                                  # 16 in the chimney, and stuck
               dict(pose="stuck", near="push", eyes="us", mouth="o", brow=0.8),                                                                   # 17
               dict(pose="stuck", near="push", eyes="squeeze", mouth="none", brow=-0.8),                                                          # 18
               dict(pose="stuck", near="push", eyes="squeeze", mouth="o", brow=0.4, flop=0.7)]                                                    # 19


def clips(p):
    s = p.s
    # the roof
    s.clip("santa", s.win(*SANTA), lambda X, Y, k: santa_pose(X, Y, SANTA_POSES[k]), len(SANTA_POSES), dither=0.0, seqs=dict(
        # every sequence starts and ends at ease (0) or fishing (13): only what lies side by side costs the engine room
        idle=[(0, 1100), (1, 120), (0, 700)],
        greet=[(0, 200), (2, 500), (4, 200), (5, 200), (4, 200), (5, 200), (4, 200), (5, 220), (4, 300), (2, 600), (0, 300)],
        eye=[(0, 100), (3, 1100), (0, 120), (3, 500), (11, 800), (3, 500), (0, 100)],
        # "and laying his finger aside of his nose": he is in the chimney. As far as he goes
        chimney=[(0, 100), (7, 600), (8, 700), (16, 800), (17, 600), (18, 170), (19, 170), (18, 170), (19, 170), (18, 170), (17, 500), (16, 500), (17, 250), (18, 170), (19, 170), (18, 170), (19, 170), (18, 170), (17, 1200), (16, 350), (0, 400)],
        belly=[(0, 100), (11, 900), (12, 170), (11, 130), (12, 170), (11, 130), (12, 700), (0, 200)],
        think=[(0, 200), (7, 900), (8, 500), (7, 700), (0, 300)],
        aha=[(0, 100), (6, 1200), (0, 150)],
        fish=[(13, 240), (14, 240)],
        bite=[(13, 200), (15, 220), (14, 120), (15, 220), (14, 120), (15, 600), (13, 100)],
        eat=[(0, 100), (9, 900), (10, 300), (9, 200), (10, 300), (9, 200), (10, 500), (0, 120), (12, 170), (11, 130), (12, 700), (0, 200)]), hold="idle")

    def headclip(name, var, seqs, hold):
        d = {a: b for a, b in next(q for q in HERD if q["name"] == name).items() if a != "name"}
        z = d["z"]
        hx, hy = d["x0"] + z * (20 + d["head"][0]) if not d.get("lying") else d["x0"] + z * (19 + d["head"][0]), d["y0"] + z * ((-40 if not d.get("lying") else -27) + d["head"][1])
        bb = (hx - 17, hy - 12, hx + 19, hy + 11)

        def fn(X, Y, k):
            rgb, al, _, no = deer(X, Y, **{**d, **var[k]})
            if d.get("nose"):
                al = al * (np.hypot(X - no[0], Y - no[1]) > 4.4)         # the nose is a run: it stays as it is
            return moonlit(rgb), al * (box(X, Y, *bb) < -1)
        s.clip(name, s.win(*bb), fn, len(var), seqs, hold)
    headclip("rudolph", [dict(), dict(eyes="shut"), dict(ear=1.0), dict(eyes="us"), dict(eyes="up")], dict(idle=[(0, 1600), (1, 110), (0, 700), (2, 160), (0, 160), (2, 160), (0, 1500), (3, 900), (1, 110), (3, 500)], up=[(4, 2200), (1, 110), (4, 900)], us=[(3, 1500), (1, 110), (3, 300)]), "idle")
    headclip("gazer", [dict(), dict(eyes="shut"), dict(ear=1.0), dict(eyes="back")], dict(idle=[(0, 2300), (1, 130), (0, 1500), (2, 180), (0, 900), (3, 800), (1, 110)]), "idle")
    headclip("lamps", [dict(), dict(chew=1.0), dict(eyes="shut", chew=0.6), dict(eyes="us")], dict(idle=[(0, 260), (1, 260), (0, 260), (1, 260), (0, 260), (1, 260), (2, 130), (0, 900), (3, 1100)]), "idle")
    headclip("sleepy", [dict(), dict(ear=1.2), dict(ear=-0.6)], dict(idle=[(0, 2600), (1, 140), (2, 140), (0, 2100)]), "idle")
    # the loft
    s.clip("flue", s.win(FLUE[0] - 4, FLUE[1] - 4, FLUE[2] + 4, FLUE[3] + 10), flue_scene, 1 + len(FLUEY) + len(FLUEUP), dict(
        down=[(k, 420) for k in range(1, len(FLUEY) + 1)] + [(0, 100)],
        up=[(k, 420) for k in range(len(FLUEY) + 1, 1 + len(FLUEY) + len(FLUEUP))] + [(0, 100)]), free=p.fluemask)
    M = [("tree", 0), ("tree", 1), ("level", 0), ("low", 1)]
    s.clip("mice", s.win(*MICE), lambda X, Y, k: mice(X, Y, *M[k]), len(M), dither=0.0, seqs=dict(
        idle=[(0, 700), (1, 160), (0, 160), (1, 160), (0, 1500)],
        watch=[(0, 100), (2, 1500), (3, 1500), (2, 300), (0, 200)]), hold="idle")
    O = [dict(), dict(lids=0.55), dict(lids=1.0), dict(look=-0.9), dict(look=-0.9, lids=1.0), dict(look=0.9), dict(puff=1.2, lids=0.8)]
    s.clip("owl", s.win(214, 268, 250, 324), lambda X, Y, k: owl(X, Y, **O[k]), len(O), dict(
        idle=[(0, 1500), (1, 90), (2, 120), (1, 90), (0, 1300), (5, 1400), (0, 500), (1, 90), (2, 120), (0, 700), (6, 600), (0, 400)],
        watch=[(0, 100), (3, 1500), (4, 110), (3, 900), (0, 100)]), "idle")
    # the room
    s.clip("cat", s.win(*CAT), lambda X, Y, k: cat_pose(X, Y, **CAT_POSES[k]), len(CAT_POSES), dict(
        sleep=[(0, 420), (1, 320), (2, 640), (1, 320), (0, 420), (1, 320), (2, 640), (1, 320), (0, 300), (3, 130), (0, 130), (3, 130), (0, 200)],
        wake=[(0, 100), (3, 200), (4, 260), (5, 600)], look=[(5, 100), (6, 700), (7, 180), (6, 200), (7, 200), (6, 900), (9, 120), (5, 200)],
        us=[(5, 100), (8, 1200), (9, 140), (8, 700), (5, 200)], doze=[(5, 700), (9, 500), (4, 700), (0, 400)]), "sleep")
    s.clip("mrs", s.win(*MRS), lambda X, Y, k: mrs_pose(X, Y, **MRS_POSES[k]), len(MRS_POSES), dither=0.0, seqs=dict(
        rock=[(0, 115), (10, 115), (11, 145), (12, 370), (11, 145), (10, 115), (0, 115), (14, 145), (13, 370), (14, 145)],
        hear=[(0, 300), (2, 700), (1, 120), (3, 900), (0, 200)], wide=[(0, 100), (4, 900), (3, 700), (0, 100)], watch=[(0, 200), (5, 1300), (1, 120), (5, 900), (6, 900), (0, 200)],
        laugh=[(0, 200), (8, 150), (9, 150), (8, 150), (9, 150), (8, 150), (9, 150), (8, 400), (0, 300)], us=[(0, 200), (7, 1300), (1, 130), (7, 900), (0, 200)]), hold="rock")
    s.clip("hook", s.win(*HOOK), hook_scene, 12, dict(
        fish=[(0, 100), (1, 420), (2, 320), (1, 320), (2, 320), (3, 260), (4, 900), (5, 1700), (6, 420), (7, 700), (8, 1100), (9, 320), (10, 340), (11, 300)],
        stand=[(11, 1000)]))


def lights(p):
    """What the light does: base; hush, lamps low; dawn. And the fire's flaring in each."""
    s = p.s
    X, Y = s.grid()
    d = np.hypot((X - FC) / 1.25, (Y - 640) * np.where(Y > 640, 1.4, 0.95))
    room = smooth(470, 490, Y)
    fire = np.exp(-(d / 92) ** 1.6) * room
    fire = np.maximum(fire, 0.8 * np.exp(-(np.hypot((X - FC) / 26, (Y - 456) / 60)) ** 2) * (Y < 470) * (Y > 260))
    s.maps["fire"] = fire.astype(np.float32)
    s.maps["warm"] = np.clip(1.05 * fire + 0.55 * np.exp(-(np.hypot((X - 50) / 60, (Y - 590) / 110)) ** 2) * room + 0.9 * np.exp(-(np.hypot(X - LANTERN[0], Y - 370) / 66) ** 2) * (Y > 238) * (Y < 470), 0, 1).astype(np.float32)
    s.maps["out"] = (1 - smooth(214, 240, Y)).astype(np.float32)
    s.maps["high"] = np.clip(1 - Y / 150, 0, 1).astype(np.float32)
    x0, y0, x1, y1 = WIN
    s.maps["glass"] = ((X > x0) & (X < x1) & (Y > y0) & (Y < y1) | (np.hypot(X - ROUND[0], Y - ROUND[1]) < ROUND[2])).astype(np.float32)
    s.moods = ["base", "hush", "dawn"]

    def relight(mood, g, rgb, win):
        f, wm, out, hi, gl = (s.maps[k][win][..., None] for k in ("fire", "warm", "out", "high", "glass"))
        q = rgb
        if mood == "hush":
            inn = q * (0.40 + 0.62 * wm) * lerp(np.array([0.86, 0.84, 1.10], np.float32), np.array([1.06, 0.96, 0.84], np.float32), wm[..., 0])
            q = inn * (1 - out) + q * out * np.array([0.80, 0.84, 0.94], np.float32)
        elif mood == "dawn":
            lum = q.mean(-1, keepdims=True)
            blue = np.clip((q[..., 2:3] - q[..., 0:1]) * 3.0, 0, 1)
            day = q * np.array([1.12, 0.98, 0.94], np.float32) + (0.10 + 0.62 * (1 - hi) ** 2) * blue * np.array([1.0, 0.46, 0.22], np.float32) * (0.45 + lum)
            w = np.maximum(out, gl * blue)
            q = day * w + (q * 1.10 + 0.012) * (1 - w)
        if g:
            q = q * (1 + g * f * np.array([0.34, 0.25, 0.14], np.float32) * (0.75 if mood == "dawn" else 1.0)) + g * f * 0.012
        return q
    s.relight = relight
    c = F.Scene.down(s.rgb)
    s.soft = (c[..., 2] > c[..., 0] * 1.25) & (F.Scene.down(Y) < 118) & ~s.hide
    s.still = np.where(s.soft, 0.0, 1.0).astype(np.float32)
    # where the eye rests, the colours are chosen with more care
    for bb, k in (((236, 562, 290, 614), 8.0), ((236, 614, 290, 660), 2.5), ((8, 500, 100, 690), 2.0), ((150, 676, 208, 716), 1.6), ((36, 366, 118, 424), 4.0), ((72, 324, 96, 354), 14.0), ((214, 268, 250, 316), 2.5), ((210, 392, 302, 456), 4.0),
                  ((230, 330, 284, 382), 2.0), ((32, 314, 62, 350), 4.0), ((94, 314, 124, 350), 4.0), ((190, 104, 236, 146), 6.0), ((186, 146, 240, 190), 1.6), ((138, 14, 184, 62), 3.0), ((0, 90, 130, 206), 1.3), ((98, 152, 128, 188), 3.5), ((30, 20, 84, 74), 3.0), ((144, 272, 176, 440), 2.0)):
        s.heavy[s.small(s.win(*bb))] = k
    s.flicker(ms=120, most=36)


def script(p):
    s = p.s
    s.view("roof", 0)
    s.view("loft", 200)
    s.view("room", 400)
    s.script = [
        # the room, quiet. She knits, the cat sleeps, the snow falls.
        ("wait", 6), ("sfx", "creak"), ("wait", 2), ("play", "mrs", "us"), ("wait", 4),
        # a thump on the roof
        ("sfx", "bells"), ("wait", 1.2), ("sfx", "thump"), ("play", "cat", "wake"), ("playw", "mrs", "hear"), ("loop", "cat", "look"), ("loop", "mrs", "watch"), ("wait", 1.0),
        ("cam", 200, 5), ("wait", 3.0), ("play", "owl", "watch"), ("wait", 2), ("cam", 0, 5),
        # himself
        ("sfx", "hoho"), ("playw", "santa", "greet"), ("playw", "santa", "eye"), ("play", "rudolph", "up"),
        ("play", "santa", "chimney"), ("wait", 1.4), ("sfx", "chime"), ("wait", 1.6), ("sfx", "poof"), ("wait", 2.0), ("play", "rudolph", "us"), ("wait", 4.2), ("sfx", "pop"), ("playw", "santa", "belly"),
        ("playw", "santa", "think"), ("sfx", "chime"), ("loop", "santa", "aha"), ("wait", 1.4),
        # he goes fishing
        ("loop", "santa", "fish"), ("sfx", "tick"), ("wait", 2.6), ("loop", "owl", "watch"), ("cam", 200, 4.5), ("wait", 0.4), ("loop", "mice", "watch"), ("play", "flue", "down"), ("wait", 4.3), ("loop", "mice", "idle"),
        ("loop", "mrs", "hear"), ("cam", 400, 4.5), ("loop", "owl", "idle"),
        ("play", "hook", "fish"), ("loop", "hook", "stand"), ("play", "mrs", "wide"), ("wait", 2.4), ("sfx", "ding"), ("loop", "mrs", "watch"), ("loop", "cat", "us"), ("wait", 2.2),
        # and the hook does not go home with nothing
        ("sfx", "tick"), ("wait", 3.0), ("sfx", "meow"), ("wait", 0.8), ("playw", "mrs", "laugh"), ("loop", "mrs", "us"),
        ("cam", 200, 4), ("loop", "mice", "watch"), ("play", "flue", "up"), ("play", "owl", "watch"), ("wait", 2.6), ("loop", "mice", "idle"), ("cam", 0, 4),
        ("playw", "santa", "bite"), ("sfx", "hoho"), ("loop", "santa", "idle"), ("playw", "santa", "eat"), ("play", "rudolph", "us"), ("wait", 0.8),
        # home again. The lamps go down
        ("loop", "mrs", "rock"), ("cam", 400, 7), ("sfx", "meow"), ("play", "cat", "look"), ("play", "mrs", "watch"), ("wait", 2.6), ("play", "cat", "us"), ("playw", "mrs", "laugh"), ("loop", "cat", "sleep"), ("play", "cat", "doze"),
        ("wait", 1), ("mood", "hush", 3), ("wait", 5), ("sfx", "chime"), ("play", "mrs", "us"), ("wait", 4.5),
        # and Christmas morning: up through the house to the pink snow, where he waves
        ("mood", "dawn", 6), ("wait", 5), ("cam", 0, 10), ("sfx", "bells"), ("play", "rudolph", "us"), ("playw", "santa", "greet"), ("sfx", "hoho"), ("wait", 0.8), ("fade", "out", 2.5),
        ("loop", "hook", None), ("mood", "base", 0.1), ("cam", 400, 0.5), ("wait", 0.6), ("fade", "in", 2)]


# ------------------------------------------------------------------------------------- putting it together --
def paint_room(p):
    s = p.s
    w = s.win(0, 470, 320, 720)
    X, Y = s.grid(w)
    p.L[w] = room_light(X, Y)
    room_wall(p)
    window(p)
    room_floor(p)
    fireplace(p)
    firelogs(p)
    dogs(p)
    joists(p)
    warming_pan(p, 97, 487)
    portrait(p, 230, 514)
    woodpile(p)
    mantel(p)
    for x, z, c, k, i in ((115, 1.06, RED, "stripe", 2), (136, 0.90, SHAWL, "argyle", 1), (182, 0.90, BLUE, "flake", 3), (203, 1.06, CRIM, "fish", 1)):
        stocking(p, x, MANTEL + 8 + 4 * (z > 1), z, c, k, i)
    wreath(p, FC, 505, 14.5)
    for x, h in ((94, 11), (104, 15), (216, 15), (226, 11)):
        candle(p, x, MANTEL, h)
    clock(p, FC, MANTEL - 1)
    garland(p, [(86, MANTEL + 4), (104, MANTEL + 10), (124, MANTEL + 3), (142, MANTEL + 9), (160, MANTEL + 3), (178, MANTEL + 9), (196, MANTEL + 3), (216, MANTEL + 10), (234, MANTEL + 4)], 0.8, 3)
    rug(p)
    tips = tree(p)
    dress_tree(p, tips)
    stool(p)
    gifts_under_tree(p)
    room_runs(p)
    shadow_at(p, 184, 711, 26, 4.5, 0.75)
    shadow_at(p, 270, 703, 50, 5.5, 0.62)
    basket(p, 303, 717)
    w = s.win(284, 688, 320, 720)
    X, Y = s.grid(w)
    s.hide[s.small(w)] |= F.Scene.down(aa(np.minimum(blob(X, Y, [(289, 705), (317, 705), (314, 716), (303, 717.5), (292, 716)], 5), np.minimum(circle(X, Y, (303, 699), 6.8), np.minimum(circle(X, Y, (296, 702), 6.2), circle(X, Y, (310, 702), 6.2)))))) > 0.5
    if 'mrs' in PARTS:
        ww = s.win(*MRS)
        s.paint(ww, *mrs_pose(*s.grid(ww)))
        ww = s.win(*CAT)
        s.paint(ww, *cat_pose(*s.grid(ww)))


PARTS = ""


def build(parts="room"):
    global PARTS
    PARTS = parts
    s = Calm("hearth", 600, split=(165, 400), art=(76, 80, 71), runs=(16, 83, 92))
    s.dither = 0.15
    p = Pic(s)
    if "roof" in parts:
        paint_roof(p)
    if "loft" in parts:
        paint_loft(p)
        if "mice" in parts:
            for bb, fn in ((MICE, mice), ((214, 268, 250, 324), owl)):
                w = s.win(*bb)
                s.paint(w, *fn(*s.grid(w)))
    if "room" in parts:
        paint_room(p)
    if "all" in parts:
        lights(p)
        clips(p)
        script(p)
    return s, p


def look(path, s, shots, scale=3, cols=2):
    """What the master looks like at 320x200, before any palette: quick."""
    from PIL import Image
    ims = []
    small = F.Scene.down(np.clip(s.rgb, 0, 1))
    for q in shots:
        if isinstance(q, (int, float)):
            im, k = small[int(q):int(q) + 200], scale
        else:
            x0, y0, x1, y1, k = q
            im = small[int(y0 / 1.2):int(math.ceil(y1 / 1.2)), int(x0):int(x1)]
        im = F.dac8(F.dac(im))
        ims.append(Image.fromarray(im).resize((im.shape[1] * k, round(im.shape[0] * k * 1.2)), Image.NEAREST))
    w, h = max(i.size[0] for i in ims), max(i.size[1] for i in ims)
    r = -(-len(ims) // cols)
    o = Image.new("RGB", (min(cols, len(ims)) * (w + 6) - 6, r * (h + 6) - 6), (70, 70, 80))
    for k, i in enumerate(ims):
        o.paste(i, ((k % cols) * (w + 6), (k // cols) * (h + 6)))
    o.save(path)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "c":     # c <out.png> <parts> <line,sec[,mood]> ...: compiled
        s, p = build(sys.argv[3])
        s.compile()
        shots = []
        for a in sys.argv[4:]:
            v = [float(q) for q in a.split(",") if "=" not in q]
            z = dict(q.split("=") for q in a.split(",") if "=" in q)
            o = dict(line=int(v[0]), sec=v[1]) if len(v) == 2 else dict(crop=v[:4], sec=v[4])
            shots.append(dict(o, mood=int(z.pop("mood", 0)), poses={k: int(n) for k, n in z.items()}))
        s.sheet(sys.argv[2], shots, scale=3)
        if s.clips_:
            c = s.clips_[-2]
            print("  rock:", [int((c["px"][a[0]] != c["px"][b[0]]).sum()) for a, b in zip(c["seqs"]["rock"], c["seqs"]["rock"][1:])])
            def pairs(c):
                q = {(a[0], b[0]) for v in c["seqs"].values() for a, b in zip(v, v[1:])} | {(v[-1][0], w[0][0]) for v in c["seqs"].values() for w in c["seqs"].values()} | {(0, v[0][0]) for v in c["seqs"].values()} | {(v[-1][0], 0) for v in c["seqs"].values()}
                n = 0
                for a, b in q:
                    m = c["px"][a] != c["px"][b]
                    n += len(F.zlib.compress(np.packbits(m).tobytes(), 9)) + len(F.zlib.compress(c["px"][b][m].tobytes(), 9)) if a != b else 0
                return len(q), n
            print("  pairs:", [(c["name"],) + pairs(c) for c in s.clips_], sum(pairs(c)[1] for c in s.clips_))
            print("  packed:", [(c["name"], len(F.zlib.compress(np.concatenate([(c["px"][k] ^ c["px"][k - 1]) for k in range(c["poses"])]).tobytes(), 9))) for c in s.clips_], len(F.zlib.compress(s.plate.tobytes(), 9)))
    elif len(sys.argv) > 1:                       # look <out.png> <parts> <shot> ... : a line, or x0,y0,x1,y1,scale
        s, p = build(sys.argv[2])
        look(sys.argv[1], s, [tuple(int(v) for v in q.split(",")) if "," in q else int(q) for q in sys.argv[3:]])
    else:
        s, p = build("roof loft room all")
        s.save()
