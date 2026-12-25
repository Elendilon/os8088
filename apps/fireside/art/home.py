#!/usr/bin/env python3
"""HOME - Santa leaves his own house. The first scene of FIRESIDE (docs/FIRESIDE-SPEC.md, docs/plans/FIRESIDE-PLAN.md 2).

    python3 home.py            paints, compiles, writes out/home.json and out/home.png
    python3 home.py look ...   while painting (see look() at the end)

From the top: the roof (units 0-240), the loft with the flue cut open (240-480), the room (480-720).
Everything is painted as its own colour, shaped, times the LIGHT that falls there (LAMP below): so a thing
that moves is lit like the thing that stands."""
import math
import os
import sys

import numpy as np
import cast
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
    calm, clipcalm, still = 0.12, 0.10, None

    soft, crisp = None, ()

    def match(self, L, z, y0, x0, gain, flat=None):
        w_ = L.shape[1]
        if (w_, x0) in self.crisp:                                       # the cast is flat colours already: the same colour is then always the same number
            return super().match(L, z, y0, x0, 0, flat)
        idx = super().match(L, z, y0, x0, gain, flat).astype(np.int32)
        if w_ == 320 and self.soft is not None:                          # the long slopes of the sky are dithered, and left so
            m = self.soft[y0:y0 + L.shape[0]]
            idx = np.where(m, super().match(L, z, y0, x0, 0.9, flat), idx)
        ids, cen = self.table[z]
        look = np.zeros(256, np.int32) - 1
        look[ids] = np.arange(len(ids))
        h, w = L.shape[:2]
        plate = w == 320
        k = np.full(L.shape[:2], self.calm if plate else self.clipcalm)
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
            cur = better(L, cur, old[key], lim)                          # (its home pose: what it differs from is what it costs)
        self.before = {key: cur, **old}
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
    L = L + tree[..., None] * np.array([0.32, 0.24, 0.12], np.float32) + np.exp(-(np.hypot((X - 44) / 58, (Y - 700) / 26)) ** 2)[..., None] * np.array([0.30, 0.21, 0.11], np.float32) + can[..., None] * np.array([0.50, 0.36, 0.17], np.float32)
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
    """Small panes, a blue night with a neighbour and a snowman, frost in the corners, a cracked pane mended with a
    paper star; a gingham frill, and a sill where things are put down."""
    s = p.s
    x0, y0, x1, y1 = WIN
    p.drop((x0 - 22, y0 - 14, x1 + 22, y1 + 18), lambda X, Y: box(X, Y, x0 - 6, y0 - 6, x1 + 6, y1 + 9, 1), 2, 3, 6, 0.6)
    w = s.win(x0 - 22, y0 - 14, x1 + 22, y1 + 14)
    X, Y = s.grid(w)
    sky = np.zeros(X.shape + (3,), np.float32) + rgb8(PANE)
    m = circle(X, Y, (295, 528), 5.0)
    sky = lerp(sky, rgb8("#34509a"), aa(m - 3.0))
    sky = lerp(sky, ramp(["#c8c8c4", "#f4f0d8", "#ffffff"], 0.7 - 0.10 * (X - 295 + Y - 528) - 0.5 * (np.hypot(X - 293, Y - 530) < 1.6)), aa(m))
    T = Y + 13.0                                                         # (she sits before the lowest panes: what is to be seen is above them)
    far = T - (555 + 3 * np.sin(X / 9.0) - 0.05 * (X - 274))
    sky = lerp(sky, ramp(["#1c2c60", "#304c88"], 0.9 - 0.06 * far), aa(-far))
    hill = T - (562 + 3.2 * np.sin(X / 14.0 + 2.4) + 0.04 * (X - 274))
    sky = lerp(sky, ramp(SNOW, 0.82 - 0.022 * np.clip(hill, 0, 26) + 0.10 * (noise(X, Y, (12, 3), 4) - 0.5)), aa(-hill))
    for x, b, h in ((249, 565, 28), (257, 566, 18), (302, 568, 26), (296, 564, 14), (276, 559, 9), (280, 560, 12)):
        f = np.clip((T - (b - h)) / h, 0, 1)
        saw = np.mod(f * max(3, int(h / 4.5)), 1.0)
        d = np.abs(X - x) - (h * 0.30) * f * (0.50 + 0.50 * saw) - 0.3
        k = (T > b - h) & (T < b) & (d < 0)
        lit = (saw < 0.34) * 0.62 * (X > x - h * 0.2 * f) + (X > x) * 0.12        # snow on every bough, the moon on its right side
        sky = np.where(k[..., None], ramp(["#081830", "#12304c", "#5478ac", "#c4d8f0"], lit + 0.10), sky)
    # the neighbours: a hut, its window, its smoke; and a snowman who looks in
    sky = lerp(sky, rgb8("#5a6ea8"), 0.7 * aa(stroke_(X, T, [(271, 552), (269, 546), (272, 541), (269, 535)], 0.8, 1.9)))
    sky = lerp(sky, rgb8("#201c34"), aa(box(X, T, 265.4, 555, 275.4, 562)))
    sky = lerp(sky, rgb8("#e4f0fc"), aa(poly(X, T, [(263.4, 556.4), (270.4, 549.4), (277.4, 556.4)])))
    sky = lerp(sky, rgb8("#ffd060"), aa(box(X, T, 268.8, 557.4, 271.8, 560.8)))
    sky = lerp(sky, rgb8("#ff9c38"), 0.55 * np.exp(-(np.hypot((X - 270) / 5, (T - 564) / 1.8)) ** 2))
    for cx, cy, r_ in ((289, 570.5, 4.6), (289, 563.5, 3.3)):
        q = circle(X, T, (cx, cy), r_)
        sky = lerp(sky, rgb8("#3c5890"), aa(q - 0.7))
        sky = lerp(sky, ramp(SNOW, 0.92 - 0.09 * (cx + 1 - X) - 0.05 * (T - cy)), aa(q))
    for d, c in ((box(X, T, 286, 559.4, 292, 561.0), "#0c1024"), (box(X, T, 287.2, 555, 290.8, 560), "#0c1024"), (box(X, T, 287.2, 558.2, 290.8, 559.4), "#c02828"), (seg(X, T, (286.4, 566.6), (291.6, 566.6)) - 0.9, "#c02828"), (seg(X, T, (290.6, 567), (291.4, 570)) - 0.8, "#c02828"),
                 (seg(X, T, (287.4, 563.8), (284.4, 564.6)) - 0.65, "#f08020"), (circle(X, T, (287.6, 562.4), 0.55), "#0c1024"), (circle(X, T, (290.0, 562.4), 0.55), "#0c1024")):
        sky = lerp(sky, rgb8(c), aa(d))
    s.paint(w, sky, aa(box(X, Y, x0, y0, x1, y1)))
    bars_x, bars_y = [x0, x0 + 19, x0 + 38, x1], [y0, y0 + 20, y0 + 40, y1]
    # snow heaped in the corners of the panes, and ferns of frost that have climbed from it
    snow = np.zeros(X.shape, np.float32)
    for i in range(3):
        for j in range(3):
            a, b = bars_x[i], bars_y[j + 1]
            ok = (X > a) & (X < bars_x[i + 1]) & (Y > bars_y[j]) & (Y <= b)
            h = 2.2 + 1.8 * rnd(i, j, 3)
            dd = b - 1 - Y - h * np.exp(-((X - a - 3) / (4 + 3 * rnd(i, j))) ** 2) - 0.8
            snow = np.where(ok, np.maximum(snow, aa(dd - 0.5)), snow)
    s.paint(w, ramp(SNOW, 0.95 - 0.10 * noise(X, Y, (5, 2), 8)), snow * 0.95)
    fern = []
    for i, j, sx, sy in ((0, 0, 1, 1), (2, 0, -1, 1), (0, 1, 1, -1), (1, 0, -1, -1)):
        ax, ay = bars_x[i] + 1 if sx > 0 else bars_x[i + 1] - 1, bars_y[j] + 2 if sy > 0 else bars_y[j + 1] - 3
        for k in range(3):
            q = 0.25 + 0.55 * k
            tip = (ax + sx * (8.5 - 1.5 * k) * math.cos(q), ay + sy * (8.5 - 1.5 * k) * math.sin(q))
            fern.append((((ax, ay), tip), 0.55, 0.80, 0))
            for f in (0.4, 0.65, 0.88):
                mx_, my_ = ax + (tip[0] - ax) * f, ay + (tip[1] - ay) * f
                for sg in (-1, 1):
                    fern.append((((mx_, my_), (mx_ + sx * 2.2 * math.cos(q + 0.9 * sg), my_ + sy * 2.2 * math.sin(q + 0.9 * sg))), 0.45, 0.66, 0))
    old = p.L[w].copy()
    p.L[w] = 1.0
    strokes(p, (x0 - 22, y0 - 14, x1 + 22, y1 + 14), fern, SNOW, over=2)
    p.L[w] = old
    # one pane is cracked; somebody has pasted a star over it
    ck = np.minimum(line(X, Y, [(254, 519), (257, 526), (253, 531), (256, 536)]), line(X, Y, [(257, 526), (264, 529)])) - 0.32
    s.paint(w, rgb8("#a8c4e8"), 0.9 * aa(ck))
    d, th, a = star(X, Y, (258.0, 527.4), 4.6, 0.5)
    s.paint(w, rgb8("#7c1c1c"), aa(d - 0.7))
    s.paint(w, ramp(["#c08838", "#f8dc90"], 0.75 - 0.08 * (X - 258 + Y - 527)), aa(d))
    # bars, frame, sill
    bars = np.full(X.shape, 99.0, np.float32)
    for x in bars_x[1:3]:
        bars = np.minimum(bars, np.maximum(np.abs(X - x) - 1.5, box(X, Y, x0, y0, x1, y1)))
    for y in bars_y[1:3]:
        bars = np.minimum(bars, np.maximum(np.abs(Y - y) - 1.6, box(X, Y, x0, y0, x1, y1)))
    s.paint(w, ramp(WOOD, 0.30 + 0.62 * relief(bars, 1.5, (-0.6, 0.6))) * 0.92, aa(bars))
    fr = cut(box(X, Y, x0 - 7, y0 - 8, x1 + 7, y1 + 7, 1.5), box(X, Y, x0, y0, x1, y1))
    side = np.abs(Y - 547) < 31
    t = 0.24 + 0.50 * relief(fr, 3.4, (-0.7, 0.5)) + 0.20 * (F.grain(np.where(side, Y, X), np.where(side, X, Y), 5, 1) - 0.5)
    p.put(w, (0.04, 0.015, 0.02), aa(fr - 0.8))
    p.put(w, ramp(WOOD, t) * 1.35, aa(fr))
    for x, y in ((x0 - 3.6, y0 + 8), (x0 - 3.6, y1 - 6), (x1 + 3.6, y0 + 8), (x1 + 3.6, y1 - 6)):
        p.put(w, ramp(HONEY, 0.62 - 0.2 * (X - x)), aa(circle(X, Y, (x, y), 1.3)))
    sill = box(X, Y, x0 - 12, y1 + 5, x1 + 12, y1 + 11, 2)
    p.put(w, (0.04, 0.015, 0.02), aa(sill - 0.8))
    p.put(w, ramp(WOOD, 0.30 + 0.5 * relief(sill, 3, (-0.4, -0.9)) + 0.20 * (noise(X, Y, (18, 1.4), 6) - 0.5)) * 1.35, aa(sill))
    # the frill: gingham, gathered, a scalloped hem; two ribbons of it tied back at the sides

    def cloth(d, u, v, fold):
        a, b = np.mod(u, 5) < 2.5, np.mod(v, 4.8) < 2.4
        t = np.clip(0.60 + 0.20 * fold, 0, 1)
        c = np.where((a & b)[..., None], ramp(RED, t + 0.02), np.where((a | b)[..., None], ramp(["#4c1418", "#944038", "#d07860", "#f4b090"], t), ramp(WHITE, t + 0.10)))
        p.put(w, INKR, aa(d - 0.8))
        p.put(w, c * 1.18, aa(d))
    for sg, xe in ((1, x0 - 1), (-1, x1 + 1)):
        q = blob(X, Y, [(xe - sg * 6, y0 - 4), (xe + sg * 8, y0 - 2), (xe + sg * 5.5, y0 + 12), (xe + sg * 0.5, y0 + 25), (xe - sg * 1.5, y0 + 34), (xe - sg * 5.5, y0 + 33), (xe - sg * 6, y0 + 16)], 6)
        fold = np.sin((X - xe) * 1.25 + 0.06 * (Y - y0) * sg)
        cloth(q, X + 0.10 * sg * (Y - y0), Y, fold)
        p.put(w, ramp(GOLD, 0.65 + 0.1 * fold), aa(np.maximum(np.abs(Y - y0 - 28 - 0.3 * sg * (X - xe)) - 1.2, q)))
    f = np.sin((X - x0) * 0.72 + 0.7 * np.sin(X * 0.11))
    hem = y0 + 3.6 + 2.0 * np.abs(np.sin((X - x0) * 0.36 + 0.35 * np.sin(X * 0.11)))
    q = np.maximum(np.maximum(y0 - 9.6 - Y, Y - hem), np.abs(X - 274.5) - 37)
    cloth(q, X, Y - 0.6 * f, f - 0.10 * (Y - y0))
    p.solid((x0 - 14, y0 - 14, x1 + 14, y0 - 3), lambda X, Y: np.minimum(np.maximum(np.abs(Y - y0 + 9.4) - 1.5, np.abs(X - 274.5) - 39), np.minimum(circle(X, Y, (x0 - 11, y0 - 9.4), 2.6), circle(X, Y, (x1 + 11, y0 - 9.4), 2.6))), HONEY, r=1.8, bias=0.05)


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
            for k in range(n):                                           # each bough lies on its own shadow
                t = (k + 0.5) / n
                q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2 + np.array([-0.5 * fire * fat, 2.2 * fat])
                out.append(((tuple(q), (q[0] + 0.6, q[1] + 1.2 * fat)), (6.4 - 3.4 * t) * fat, 0.03 + 0.10 * t, t))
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
                    tone = 0.12 + 0.50 * t + 0.10 * front + 0.17 * fire * sx * (0.4 + t) + (0.13 if v[1] < 0 else -0.08) + rng.uniform(-0.06, 0.08)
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


def orn(p, kind, x, y, z=1.0, cols=RED, turn=0.0, lit=0.42):
    """One thing on the tree, hung by a gold cap at its top, the fire on its right side."""
    s = p.s
    w = s.win(x - 9 * z, y - 10 * z, x + 9 * z, y + 11 * z)
    X, Y = s.grid(w)
    U, V = F.turned(X, Y, (x, y - 5 * z), turn)
    u, v = (U - x) / z, (V - y) / z
    lt = dict(light=(0.75, -0.55))
    P = []

    def add(d, c, **k):
        P.append((d * z, c, {**lt, **k}))
    cap = box(u, v, -1.1, -6.0, 1.1, -4.2, 0.4)
    q = np.hypot(u, v)
    glass = 0.60 - 0.44 * (q / 4.6) ** 2.4 + 0.05 * u - 0.035 * v
    glass = np.maximum(glass, 1.06 - 0.80 * np.hypot(u - 1.6, v + 1.8))
    glass = np.where((np.abs(np.hypot(u - 0.2, v - 0.2) - 3.4) < 0.5) & (u < -0.4) & (v > 0.4), glass + 0.24, glass)
    if kind == "ball":
        add(q - 4.6, cols, tone=glass)
    elif kind == "band":                                                # a painted one: a zigzag between two rings
        c = np.where((np.abs(np.abs(v) - 1.9) < 0.45)[..., None] | (np.abs(v - 0.9 * (np.abs(np.mod(u, 2.6) - 1.3) - 0.65) * 1.6) < 0.5)[..., None], ramp(GOLD, glass + 0.18), ramp(cols, glass))
        add(q - 4.7, c)
    elif kind == "melon":                                               # ribs
        a = np.abs(np.sin(u / np.sqrt(np.maximum(1 - (v / 5) ** 2, 0.05)) * 1.15))
        add(ellipse(u, v, (0, 0), 4.6, 4.9), cols, tone=glass * 0.7 + 0.26 * a)
    elif kind == "drop":                                                # a long glass drop, clear at its tip
        d = blob(u, v, [(0, -4.6), (2.6, -2.2), (2.9, 0.4), (1.2, 4.2), (0, 8.4), (-1.2, 4.2), (-2.9, 0.4), (-2.6, -2.2)], 5)
        t = 0.58 + 0.10 * u - 0.03 * v
        add(d, np.where((np.mod(v + 0.5 * u, 3.4) < 1.2)[..., None], ramp(GOLD, t + 0.1), ramp(cols, np.maximum(t, 1.0 - 0.9 * np.hypot(u - 1.0, v + 1.6)))))
    elif kind == "bell":
        d = blob(u, v, [(0, -4.6), (2.2, -3.4), (3.0, 0.2), (4.7, 3.0), (0, 3.8), (-4.7, 3.0), (-3.0, 0.2), (-2.2, -3.4)], 5)
        add(circle(u, v, (0, 4.2), 1.3), GOLD, r=1.3, bias=0.0)
        add(d, GOLD, tone=np.clip(0.44 + 0.12 * u + 0.45 * np.exp(-(((u - 1.3) / 0.7) ** 2)) - 0.18 * (np.abs(v - 2.0) < 0.4), 0, 1))
    elif kind == "bird":                                                # a cardinal, clipped to the bough
        add(stroke_(u, v, [(-2, 2), (-5, 5), (-6.4, 7.6)], 1.5, 0.9), cols, r=1.4, bias=-0.12)
        add(blob(u, v, [(1.6, -4.6), (3.4, -1.6), (3.0, 2.0), (0, 4.0), (-3.2, 3.0), (-3.0, 0), (-0.6, -2.8)], 5), cols, r=3.4, bias=0.05)
        add(blob(u, v, [(-0.6, -0.6), (-1.2, 2.4), (-4.6, 4.6), (-3.4, 0.8)], 4), cols, tone=0.30 - 0.04 * v, outline=0.4)
        add(blob(u, v, [(1.0, -4.6), (0.6, -7.6), (2.8, -5.6)], 3), cols, r=1.2, bias=0.1, outline=0.4)
        add(poly(u, v, [(3.2, -3.6), (5.6, -2.6), (3.2, -1.8)]), GOLD, tone=0.7 + 0 * u, outline=0.4)
        add(circle(u, v, (2.4, -3.4), 0.65), IRON, tone=0 * u, outline=0)
    elif kind == "man":
        for q_ in treat(u, v, 0, 0.6, "man"):
            P.append((q_[0] * z, q_[1], q_[2]))
    elif kind == "star":                                                # sawn out of a board, painted long ago
        d, th, a = star(u, v, (0, 0), 5.8, 0.48)
        add(d, cols, tone=np.clip(0.58 + 0.22 * np.where(np.mod(th * 5 / TAU, 1) < 0.5, 1, -1) + 0.02 * u, 0, 1))
    elif kind == "mitten":
        d = blob(u, v, [(-3, -4.4), (2.6, -4.4), (3.2, 1.4), (1.8, 4.8), (-1.8, 5.0), (-3.4, 1.8)], 5)
        t = 0.56 + 0.05 * u
        c = np.where((np.abs(np.mod(v, 4.4) - 2.2) + np.abs(np.mod(u, 3.0) - 1.5) < 1.1)[..., None], ramp(WHITE, t + 0.2), ramp(cols, t))
        add(blob(u, v, [(2.0, -0.4), (5.0, -1.6), (5.4, 0.8), (3.0, 2.6)], 4), cols, r=1.8, bias=0.02)
        add(d, c)
        add(box(u, v, -3.8, -6.0, 3.4, -3.4, 1), WHITE, r=1.6, bias=0.05)
    elif kind == "drum":
        add(np.maximum(np.abs(u) - 4.0, np.abs(v) - 3.4), np.where((np.abs(v - (np.abs(np.mod(u, 4.0) - 2.0) - 1.0) * 2.0) < 0.55)[..., None], ramp(GOLD, 0.8 + 0 * u), ramp(cols, 0.55 + 0.05 * u)))
        for e in (-3.4, 3.4):
            add(ellipse(u, v, (0, e), 4.4, 1.2), GOLD if e > 0 else LINEN, tone=0.70 + 0.03 * u, outline=0.5)
    elif kind == "angel":
        for sg in (-1, 1):
            add(blob(u, v, [(0, -1.6), (sg * 4.6, -4.4), (sg * 5.6, 0.4), (sg * 1.4, 2.4)], 4), WHITE, r=2, bias=0.05)
        add(blob(u, v, [(0, -2.4), (1.6, 0), (3.6, 5.6), (0, 6.6), (-3.6, 5.6), (-1.6, 0)], 5), BLUE, r=3, bias=0.12)
        add(circle(u, v, (0, -3.2), 2.1), SKIN, r=2, bias=0.1)
        add(np.abs(ellipse(u, v, (0, -6.0), 2.2, 0.9)) - 0.45, GOLD, tone=0.85 + 0 * u, outline=0.3)
    if kind not in ("man", "bird", "angel", "mitten"):
        add(cap, GOLD, tone=0.72 - 0.1 * u, outline=0.4)
    rgb, al = figure(P, X, Y, outline=0.7, line_=(0.05, 0.03, 0.04))
    p.put(w, rgb, al, lit)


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
INK = (0.05, 0.015, 0.02)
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
CONE = ["#1c0c08", "#4a2412", "#7c4420", "#ac6c34", "#dca060", "#f8d498"]


def cone(p, x, y, z=1.0, turn=0.0, lit=1.15):
    """A pine cone, scale over scale, its edges pale."""
    s = p.s
    w = s.win(x - 6 * z, y - 7 * z, x + 6 * z, y + 7 * z)
    X, Y = s.grid(w)
    U, V = F.turned(X, Y, (x, y), turn)
    u, v = (U - x) / z, (V - y) / z
    d = blob(u, v, [(0, -4.6), (2.6, -2.6), (3.4, 0.6), (1.8, 4.0), (0, 5.0), (-1.8, 4.0), (-3.4, 0.6), (-2.6, -2.6)], 4)
    row = np.floor((v + 5) / 1.9)
    e = np.mod(u + 0.95 * np.mod(row, 2), 1.9) - 0.95
    t = 0.44 + 0.30 * (np.mod(v + 5, 1.9) < 0.7) - 0.22 * (np.abs(e) > 0.7) - 0.08 * u - 0.03 * v
    rgb, al = figure([(d * z, CONE, dict(tone=t))], X, Y, outline=0.7, line_=INKR)
    p.put(w, rgb, al, lit)


def garland(p, pts, fat=0.8, seed=2, berries=True, cols=FIR, bb=None, lit=1.15, light=(-0.4, -0.9)):
    """Fir twigs tied along a line: a dark heart, lit needles over it, berries in threes, cones."""
    rng = np.random.default_rng(seed)
    L = []
    c = curve(pts, 8)
    n = int(sum(math.dist(a, b) for a, b in zip(c, c[1:])) / (1.5 * fat))
    P = [c[int(i * (len(c) - 1) / n)] for i in range(n)]
    for layer_, (lo, hi, ln0, m) in enumerate(((0.02, 0.16, 5.8, 4), (0.24, 0.42, 5.4, 4), (0.46, 0.92, 4.6, 3))):
        for i, (x, y) in enumerate(P):
            a, b = c[max(0, int(i * (len(c) - 1) / n) - 1)], c[min(len(c) - 1, int(i * (len(c) - 1) / n) + 1)]
            th = math.atan2(b[1] - a[1], b[0] - a[0])
            for j in range(m):
                q = th + rng.uniform(-1.6, 1.6) + (math.pi if rng.random() < 0.3 else 0)
                ln = ln0 * fat * rng.uniform(0.7, 1.25)
                up = math.cos(q) * light[0] + math.sin(q) * light[1]      # does this needle look at the lamp?
                if layer_ == 2 and up < 0.1:
                    continue
                e = (x + ln * math.cos(q), y + ln * math.sin(q) + 0.8 * fat)
                L.append((((x, y), e), (1.15 if layer_ < 2 else 0.8) * fat, lo + (hi - lo) * (0.5 + 0.5 * up) + rng.uniform(-0.04, 0.04), 0))
    xs, ys = [q[0] for q in c], [q[1] for q in c]
    strokes(p, bb or (min(xs) - 9, min(ys) - 9, max(xs) + 9, max(ys) + 9), L, cols, lit=lit)
    if berries:
        for i in range(4, n - 2, 11):
            x, y = P[i]
            if (i // 11) % 3 == 1:
                cone(p, x, y + 1, 0.8 * max(fat, 0.8), rng.uniform(-50, 50), lit)
                continue
            for dx, dy in ((-1.8, 0.4), (1.7, 0.2), (0.0, -2.2)):
                bx, by = x + dx, y + dy
                p.solid((bx - 4, by - 4, bx + 4, by + 4), lambda X, Y: circle(X, Y, (bx, by), 1.75), RED, r=1.6, bias=0.20, light=(-0.5, -0.8), outline=0.55)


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


def rocking_horse(X, Y, x, y, z=1.0):
    """A dapple grey on green rockers, x, y: the floor under the middle of it. He has been ridden: an ear is glued."""
    u, v = (X - x) / z, (Y - y) / z
    G = ["#54382c", "#94705c", "#ccac84", "#f0d4a4", "#fff0cc", "#fffaea"]
    P = []

    def add(d, c, **k):
        P.append((d * z, c, dict(light=(0.6, -0.65), **k)))
    q = np.hypot(u, v + 34)
    add(np.maximum(np.abs(q - 32.6) - 1.5, np.abs(u) - 19), SHAWL, r=1.6, bias=0.10)
    add(stroke_(u, v, [(-13, -20), (-18, -16), (-19, -8), (-17, -5)], 2.0, 1.2), HONEY, tone=0.5 + 0.16 * np.sin(v * 1.6 + u), outline=0.7)
    for a, k, b, sh in (((-8, -14), (-12, -8), (-13.5, -3.6), -0.22), ((8, -14), (13, -9), (14, -3.8), -0.22), ((-9, -14), (-9.5, -8), (-9.5, -2.8), 0.0), ((6, -14), (9, -8.6), (10, -3.0), 0.02)):
        add(union(taper(u, v, a, k, 3.4, 1.9), taper(u, v, k, b, 1.9, 1.4)), G, r=3, bias=sh)
        add(circle(u, v, (b[0] + 0.4, b[1] + 0.4), 1.7), WOOD, tone=0.15 + 0 * u, outline=0.4)
    add(blob(u, v, [(-12, -20), (-8, -22), (3, -21), (7, -25), (10, -32), (15, -30), (14, -22), (11, -14), (4, -11.6), (-6, -12), (-12, -14)], 6), G, r=7, bias=0.0)
    dap = np.where((np.hypot(np.mod(u + 1.2, 4.4) - 2.2, np.mod(v, 3.8) - 1.9) < 0.95) & (u < -3) & (v < -12), 1.0, 0.0)
    P.append((np.where(dap > 0, -1.0, 1.0), G, dict(tone=0.42 + 0 * u, outline=0)))
    add(blob(u, v, [(9, -33.6), (13, -36.6), (17, -34.4), (21.6, -29.4), (20.6, -26.4), (16, -27.6), (11, -27)], 5), G, r=4, bias=0.06)
    add(blob(u, v, [(10.6, -34.6), (11.0, -39.0), (13.6, -36.0)], 3), G, r=1.5, bias=0.05, outline=0.5)
    hs = np.minimum(blob(u, v, [(9, -33.6), (13, -36.6), (17, -34.4), (21.6, -29.4), (20.6, -26.4), (16, -27.6), (11, -27)], 5), blob(u, v, [(3, -21), (7, -25), (10, -32), (15, -30), (14, -22), (11, -14)], 6))
    add(np.maximum(np.abs(hs + 1.1) - 0.75, 14.4 - u + 0.22 * (v + 14)), ["#ffb060", "#ffd890"], tone=0.8 + 0 * u, outline=0)            # the fire along his neck and nose
    add(circle(u, v, (15.4, -32.4), 0.95), IRON, tone=0 * u, outline=0)
    add(circle(u, v, (20.0, -28.4), 0.6), RED, tone=0.3 + 0 * u, outline=0)
    for e, t0 in (((5.4, -34.4), 0.46), ((3.8, -30.6), 0.70), ((2.6, -27.0), 0.50)):                                                 # the mane, in locks, blown back
        r0 = (12.2 - 0.95 * (e[1] + 36), e[1] - 1.6)
        r0 = (max(5.4, min(12.0, 11.8 - 0.55 * (e[1] + 34))), e[1] - 1.8)
        add(stroke_(u, v, [r0, ((r0[0] + e[0]) / 2, e[1] - 1.8), e], 1.9, 0.7), HONEY, tone=t0 + 0.05 * (u - e[0]) * 0.5 + 0.10 * np.sin(v * 1.9 - u), outline=0.6)
    add(stroke_(u, v, [(13.4, -36.6), (15.6, -34.6)], 1.0, 0.6), HONEY, tone=0.70 + 0 * u, outline=0.4)
    pad = blob(u, v, [(-7, -22.6), (-2, -21.4), (4, -23.0), (4.8, -18), (1.4, -12.6), (-5.4, -12.8), (-7.6, -17.6)], 5)
    add(pad, SHAWL, r=3, bias=0.12)
    add(np.abs(pad + 1.3) - 0.5, GOLD, tone=0.82 + 0 * u, outline=0)
    add(np.minimum(circle(u, v, (-1.6, -14.9), 1.1), circle(u, v, (-4.6, -15.6), 0.8)), RED, tone=0.72 + 0 * u, outline=0)                      # a rose painted on it
    add(blob(u, v, [(-6.6, -25.4), (-4.4, -23.4), (1.4, -23.6), (3.6, -26.4), (4.6, -23.2), (2.6, -19.6), (-4.4, -19.4), (-6.8, -22)], 5), CRIM, r=2.4, bias=0.16)
    add(stroke_(u, v, [(-0.4, -20), (0.6, -13)], 0.6), WOOD, tone=0.4 + 0 * u, outline=0)
    add(np.abs(circle(u, v, (0.7, -11.6), 1.5)) - 0.5, GOLD, tone=0.8 + 0 * u, outline=0.3)
    add(stroke_(u, v, [(20, -29.4), (16.6, -28.6), (12, -33.0)], 0.55), RED, tone=0.55 + 0 * u, outline=0)
    add(stroke_(u, v, [(17, -28.6), (11, -24), (4, -22)], 0.5), RED, tone=0.55 + 0 * u, outline=0.3)
    return P


def nutcracker(X, Y, x, y, z=1.0):
    """A soldier with a jaw for nuts, x, y between his boots."""
    u, v = (X - x) / z, (Y - y) / z
    P = []

    def add(d, c, **k):
        P.append((d * z, c, dict(light=(0.6, -0.65), **k)))
    add(box(u, v, -6.4, -2.4, 6.4, 0.6, 0.6), SHAWL, tone=0.5 + 0.03 * u)
    for a in (-2.4, 2.4):
        add(box(u, v, a - 2.1, -14, a + 2.1, -6), WHITE, tone=0.62 + 0.09 * (u - a), outline=0.6)
        add(box(u, v, a - 2.2, -8.4, a + 2.2, -1.6, 0.8), IRON, tone=0.36 + 0.16 * (u - a), outline=0.6)
    for sg in (-1, 1):
        add(union(taper(u, v, (sg * 5.4, -24), (sg * 6.6, -18), 1.9, 1.7), taper(u, v, (sg * 6.6, -18), (sg * 5.6, -13), 1.7, 1.5)), RED, r=2, bias=0.02 + 0.06 * sg)
        add(circle(u, v, (sg * 5.6, -12), 1.7), SKIN, r=1.7, bias=0.05, outline=0.5)
        add(ellipse(u, v, (sg * 5.4, -25.2), 2.7, 1.5), GOLD, tone=0.62 + 0.10 * np.sin(u * 4), outline=0.5)
    add(blob(u, v, [(-4.8, -26), (4.8, -26), (4.6, -18), (5.4, -12.6), (-5.4, -12.6), (-4.6, -18)], 4), RED, r=4, bias=0.05)
    for b in (-23.6, -20.6, -17.6):
        add(box(u, v, -3.2, b - 0.5, 3.2, b + 0.5), GOLD, tone=0.76 + 0 * u, outline=0)
    add(box(u, v, -5.0, -16, 5.0, -14.2), WHITE, tone=0.8 + 0 * u, outline=0.3)
    add(box(u, v, -4.0, -36, 4.0, -26.4, 1.4), SKIN, tone=0.62 + 0.06 * u)
    add(blob(u, v, [(-4.4, -30), (4.4, -30), (3.4, -25), (0, -22.8), (-3.4, -25)], 4), WHITE, r=2, bias=0.02, outline=0.4)
    add(box(u, v, -2.4, -29.6, 2.4, -27.8), WHITE, tone=np.where(np.mod(u, 1.4) < 0.4, 0.3, 0.98), outline=0.5)
    add(np.maximum(np.abs(v + 30.8 - 0.10 * u * u) - 0.55, np.abs(u) - 3.0), IRON, tone=0.1 + 0 * u, outline=0)
    for a in (-1.7, 1.7):
        add(circle(u, v, (a, -33), 0.85), IRON, tone=0 * u, outline=0)
        add(circle(u, v, (a * 1.6, -31.4), 0.9), RED, tone=0.8 + 0 * u, outline=0)
    add(circle(u, v, (0, -31.9), 0.8), RED, tone=0.85 + 0 * u, outline=0)
    add(box(u, v, -4.6, -44, 4.6, -35.4, 1), IRON, tone=0.34 + 0.05 * u)
    add(box(u, v, -4.8, -37.2, 4.8, -35.4, 0.4), GOLD, tone=0.66 + 0.04 * u, outline=0.4)
    add(circle(u, v, (0, -40.4), 1.3), GOLD, r=1.3, bias=0.15, outline=0.3)
    add(ellipse(u, v, (0, -45.4), 1.5, 2.6), WHITE, r=1.5, bias=0.05, outline=0.5)
    return P


def drum(X, Y, x, y, a=11.0, h=15.0):
    """A toy drum on its side of the pile: blue, gold cord, sticks across its skin."""
    b = a * 0.30
    d = np.maximum(np.abs(X - x) - a, np.maximum(y - h - Y, ellipse(X, Y, (x, y), a, b) * (Y > y) + (Y - y) * (Y <= y)))
    sh = 0.62 + 0.026 * (X - x) - 0.5 * ((X - x) / a) ** 4
    yy = Y - b * np.sqrt(np.clip(1 - ((X - x) / a) ** 2, 0, 1))
    w_ = np.arcsin(np.clip((X - x) / a, -1, 1)) * a
    zig = np.abs(yy - (y - h / 2) - (np.abs(np.mod(w_, 7.0) - 3.5) - 1.75) * (h - 6) / 3.5) < 0.75
    rim = (yy > y - 2.6) | (yy < y - h + 2.4)
    col = np.where(rim[..., None], ramp(RED, sh), np.where(zig[..., None], ramp(GOLD, sh + 0.15), ramp(BLUE, sh * 0.86)))
    top = ellipse(X, Y, (x, y - h), a, b)
    return [(np.minimum(d, top), col, {}), (top, RED, dict(tone=sh + 0.05, outline=0.5)), (ellipse(X, Y, (x, y - h), a - 1.3, b - 0.9), LINEN, dict(tone=0.74 + 0.016 * (X - x), outline=0.3)),
            (seg(X, Y, (x - 8, y - h - 2.8), (x + 9, y - h + 0.6)) - 0.75, HONEY, dict(tone=0.7 + 0 * X, outline=0.5)), (circle(X, Y, (x + 9.4, y - h + 0.7), 1.5), HONEY, dict(tone=0.8 + 0 * X, outline=0.5)),
            (seg(X, Y, (x + 6, y - h - 3.0), (x - 7, y - h + 1.0)) - 0.75, HONEY, dict(tone=0.62 + 0 * X, outline=0.5)), (circle(X, Y, (x - 7.6, y - h + 1.2), 1.5), HONEY, dict(tone=0.72 + 0 * X, outline=0.5))]


def hatbox(X, Y, x, y, a, h, cols, acc, rib):
    """Round, striped, its lid on, a bow on the lid and a label on a string."""
    b = a * 0.28
    e = b * np.sqrt(np.clip(1 - ((X - x) / a) ** 2, 0, 1))
    d = np.maximum(np.abs(X - x) - a, np.maximum(y - h - Y, Y - y - e))
    w_ = np.arcsin(np.clip((X - x) / a, -1, 1)) * a
    sh = 0.60 + 0.028 * (X - x) - 0.45 * ((X - x) / a) ** 4
    col = np.where((np.mod(w_ + 1.3, 5.2) < 2.6)[..., None], ramp(cols, sh), ramp(acc, sh))
    lid = np.maximum(np.abs(X - x) - a - 1.2, np.maximum(y - h - 1.4 - Y, Y - (y - h + 4.6) - e))
    top = ellipse(X, Y, (x, y - h - 1.4), a + 1.2, b + 0.3)
    P = [(d, col, {}), (np.minimum(lid, top), cols, dict(tone=sh - 0.04)), (top, cols, dict(tone=0.72 + 0.014 * (X - x), outline=0.45)), (np.maximum(np.abs(X - x + 0.10 * (Y - y + h) * 3) - 1.7, top), rib, dict(tone=0.8 + 0 * X, outline=0.3))]
    P += [(q, c, {**o, "light": (0.6, -0.65)}) for q, c, o in bow(X, Y, (x, y - h - 2.2), 0.86, rib)]
    P += [(poly(X, Y, [(x + 5.4, y - h + 8.4), (x + 10.4, y - h + 6.6), (x + 12, y - h + 11.2), (x + 7, y - h + 13)]), LINEN, dict(tone=0.82 + 0 * X, outline=0.5)), (seg(X, Y, (x + 2, y - h), (x + 7.4, y - h + 8.4)) - 0.35, GOLD, dict(tone=0.7 + 0 * X, outline=0)),
          (seg(X, Y, (x + 7.6, y - h + 10.4), (x + 10.2, y - h + 9.4)) - 0.4, WOOD, dict(tone=0.2 + 0 * X, outline=0))]
    return P


def gifts_under_tree(p):
    s = p.s

    def put(bb, parts, sx, sy, a, k=1.12, lit=1.0):
        shadow_at(p, sx - 2, sy, a, 4.2, 0.8)
        w = s.win(*bb)
        X, Y = s.grid(w)
        rgb, al = figure(parts(X, Y), X, Y, outline=0.9, line_=INKR, light=(0.6, -0.65))
        p.put(w, rgb * k, al, lit)
    put((-6, 646, 34, 706), lambda X, Y: gift_parts(X, Y, 1, 671, 26, 701, FIR, RED, 7, "star", GOLD), 13, 701, 17, 1.5)
    put((52, 652, 98, 704), lambda X, Y: hatbox(X, Y, 74, 696, 11.5, 17, CRIM, LINEN, GOLD), 74, 699, 15, 1.05)
    put((28, 650, 60, 712), lambda X, Y: nutcracker(X, Y, 45, 707, 1.0), 45, 707, 10, 1.15)
    put((-6, 666, 46, 720), lambda X, Y: rocking_horse(X, Y, 17, 718, 1.04), 17, 717, 22, 1.0, 0.36)
    put((54, 688, 86, 720), lambda X, Y: drum(X, Y, 66, 713, 10.0, 13.0), 66, 716, 13, 1.05)


LETTERS = dict(S=("011", "100", "010", "001", "110"), N=("101", "111", "111", "101", "101"), R=("110", "101", "110", "101", "101"), C=("011", "100", "100", "100", "011"))


def letters(U, V, x, y, word):
    """Stitched capitals, a unit a stitch; the distance is good for paint only."""
    on = np.zeros(U.shape, bool)
    for c in word:
        i, j = np.floor(U - x).astype(int), np.floor((V - y) / 1.2).astype(int)
        m = np.array([[int(q) for q in row] for row in LETTERS[c]], bool)
        ok = (i >= 0) & (i < 3) & (j >= 0) & (j < 5)
        on |= ok & m[np.clip(j, 0, 4), np.clip(i, 0, 2)]
        x += 4
    return np.where(on, -1.0, 1.0)


def stocking(p, x, y, z, cols, kind, seed=0, toe=None, word=None):
    """Hung by its loop from a peg at (x, y), and full: knit, a ribbed cuff, heel and toe in other wool."""
    s = p.s
    w = s.win(x - 14 * z, y - 16 * z, x + 15 * z, y + 32 * z)
    X, Y = s.grid(w)
    u, v = (X - x) / z, (Y - y) / z
    p.drop((x - 16 * z, y - 2, x + 18 * z, y + 40 * z), lambda X, Y: ellipse(X, Y, (x + 1, y + 16 * z), 8 * z, 15 * z), 3, 4, 8, 0.65)
    leg = blob(u, v, [(-4.8, 4), (5.0, 4), (5.4, 13), (7.6, 18.6), (11.4, 21.6), (11.6, 26.6), (6.6, 29.0), (0, 28.6), (-4.6, 25), (-5.6, 15)], 6)
    lump = 0.10 * np.sin(v * 0.62 + 1.2 * np.sin(u * 0.5))                # it is full of lumps
    t = relief(leg * z, 6.5 * z, (-0.7, -0.45)) * 0.86 + 0.09 + lump
    purl = 0.05 * np.where(np.mod(np.floor(u) + np.floor(v / 1.2), 2) > 0, 1, -1)
    if kind == "stripe":
        col = np.where((np.mod(v + 0.25 * u + 1, 6.6) < 3.4)[..., None], ramp(cols, t), ramp(WHITE, t + 0.02))
    elif kind == "argyle":
        a = np.abs(np.mod(u + 5.2, 10.4) - 5.2) / 5.2 + np.abs(np.mod(v - 9, 11) - 5.5) / 5.5
        col = np.where((a < 0.62)[..., None], ramp(GOLD, t), ramp(cols, t + purl))
        col = np.where((np.abs(np.abs(np.mod(u, 10.4) - 5.2) / 5.2 + np.abs(np.mod(v - 9, 11) - 5.5) / 5.5 - 1) < 0.07)[..., None], ramp(RED, t + 0.1), col)
    elif kind == "flake":
        a, b = u - 0.2, v - 14.0
        q = np.minimum(np.minimum(np.abs(a), np.abs(b / 1.2)), np.abs(np.abs(a) - np.abs(b / 1.2)) * 0.8)
        fl = (q < 0.55) & (np.hypot(a, b) < 4.6)
        band = (np.abs(v - 9.6) < 0.7) | ((np.abs(v - 20.2) < 0.7) & (u < 6))
        col = np.where(fl[..., None] | band[..., None], ramp(WHITE, t + 0.08), ramp(cols, t + purl))
    else:                                                               # paws walk up it: the cat's own
        a = np.zeros(u.shape, bool)
        for cx, cy in ((-1.2, 17.5), (2.0, 11.0), (4.6, 23.0)):
            a |= np.hypot(u - cx, (v - cy) / 1.1) < 1.5
            for dx, dy in ((-1.7, -2.0), (0, -2.9), (1.7, -2.0)):
                a |= np.hypot(u - cx - dx, v - cy - dy) < 0.75
        col = np.where(a[..., None], ramp(LINEN, t + 0.12), ramp(cols, t + purl))
    line_, k = dict(tone=0 * u, outline=0), z
    P = [(np.abs(np.hypot(u - 3.4, v - 0.4) - 2.0) * z - 0.7, RED, dict(tone=0.55 * np.ones(u.shape), outline=0.4))]
    if seed == 1:                                                       # a candy cane and a wrapped parcel look out
        cane = stroke_(u, v, [(-2.0, 4), (-2.6, -4.5), (-1.0, -8.0), (2.0, -7.6), (2.6, -4.6)], 1.25)
        P.append((cane * z, np.where((np.mod(u * 0.8 + v, 3.0) < 1.5)[..., None], ramp(RED, 0.62 - 0.1 * u), ramp(WHITE, 0.9 - 0.05 * u)), dict(outline=0.6)))
        P.append((box(u, v, 0.4, -3.4, 5.4, 5) * z, BLUE, dict(tone=0.66 - 0.05 * u, outline=0.6)))
        P.append((np.maximum(np.minimum(np.abs(u - 2.9), np.abs(v + 1.4)) - 0.6, box(u, v, 0.4, -3.4, 5.4, 5)) * z, GOLD, dict(tone=0.8 + 0 * u, outline=0)))
    elif seed == 2:                                                     # a teddy with one eye sewn on again
        for e in (-3.2, 3.2):
            P.append((circle(u, v, (e, -5.6), 1.9) * z, HONEY, dict(r=2, bias=0, outline=0.6)))
            P.append((circle(u, v, (e, -5.4), 0.9) * z, HONEY, dict(tone=0.25 + 0 * u, outline=0)))
        P.append((circle(u, v, (0, -1.8), 4.8) * z, HONEY, dict(r=5, bias=0.08, outline=0.6)))
        P.append((ellipse(u, v, (0, 0.0), 2.3, 1.8) * z, LINEN, dict(tone=0.80 - 0.1 * v, outline=0)))
        for e in (-1.8, 1.8):
            P.append((circle(u, v, (e, -2.8), 0.75) * z, WOOD, line_))
        P.append((ellipse(u, v, (0, -0.7), 1.0, 0.65) * z, WOOD, line_))
        P.append((stroke_(u, v, [(5.0, 5), (6.8, 2.6), (6.6, 0.4)], 1.7) * z, HONEY, dict(r=2, bias=0.05, outline=0.6)))
    elif seed == 3:                                                     # the cat has asked for a fish
        f = blob(u, v, [(-1.6, 5), (-2.2, -1), (-3.8, -6.0), (-0.4, -4.4), (2.8, -6.6), (1.8, -1), (1.8, 5)], 4)
        P.append((f * z, ["#24303c", "#4c6478", "#88a4b0", "#c4d8d8", "#f4fcf4"], dict(r=3, bias=0.05, outline=0.6)))
        for q in (-3.4, -1.0):
            P.append((np.maximum(np.abs(u - 0.4 * q) - 0.3, np.maximum(-6 - v, v + 2.5)) * z, ["#24303c", "#4c6478"], dict(tone=0.5 + 0 * u, outline=0)))
    elif seed == 4:                                                     # a tin horn, a doll's bonnet
        P.append((stroke_(u, v, [(-1.0, 5), (-2.4, -2.0), (-4.6, -6.4)], 0.9, 2.9) * z, GOLD, dict(r=2, bias=0.06, outline=0.6)))
        P.append((circle(u, v, (2.8, -0.8), 3.4) * z, SKIN, dict(r=4, bias=0.05, outline=0.6)))
        P.append((np.maximum(circle(u, v, (2.8, -1.2), 4.0), -circle(u, v, (2.0, -0.4), 2.7)) * z, SHAWL, dict(r=3, bias=0.12, outline=0.5)))
        for e in (1.2, 3.4):
            P.append((circle(u, v, (e, -0.7), 0.6) * z, WOOD, line_))
    cuff = box(u, v, -6.8, 2.2, 6.8, 9.2, 2.2)
    rib = 0.10 * np.sin(u * 2.3)
    P += [(leg * z, col, {})]
    if toe:
        P.append((np.maximum(-blob(u, v, [(-8, 2), (8.0, 2), (8.0, 17), (4.6, 24), (8.6, 33), (-8, 33)], 4), leg + 0.3) * z, toe, dict(tone=t, outline=0.3)))
        P.append((np.maximum(ellipse(u, v, (-4.6, 24.6), 4.4, 5.0), leg + 0.3) * z, toe, dict(tone=t, outline=0.3)))
    P.append((cuff * z, WHITE, dict(tone=relief(cuff * z, 3 * z, (-0.5, -0.6)) * 0.8 + 0.18 + rib - 0.14 * (np.abs(v - 7.8) < 0.5))))
    if word:
        P.append((letters(u, v, -1.6, 2.7, word), CRIM, dict(tone=0.50 + 0 * u, outline=0)))
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR, light=(-0.6, -0.6))
    p.put(w, rgb * 1.22, al)


def candle(p, x, y, h, stick=True, saucer=False):
    """Beeswax that has run down its side, in a brass stick (or a saucer with a ring). The flame is a run."""
    s = p.s
    w = s.win(x - 10, y - h - 14, x + 11, y + 3)
    X, Y = s.grid(w)
    lt = dict(light=(-0.5, -0.8))
    if saucer:
        P = [(np.abs(np.hypot(X - x - 7.4, Y - y + 3.4) - 2.0) - 0.7, BRASS, dict(tone=0.62 + 0 * X)), (ellipse(X, Y, (x, y - 1.5), 6.8, 2.2), BRASS, dict(r=2, bias=0.02)), (ellipse(X, Y, (x, y - 2.4), 5.2, 1.2), BRASS, dict(tone=0.20 + 0 * X, outline=0)),
             (box(X, Y, x - 2.9, y - 6.4, x + 2.9, y - 2, 0.8), BRASS, dict(r=2, bias=0.10))]
        b = y - 6
    else:
        sh = lambda k: np.clip(0.52 - 0.10 * (X - x) - 0.05 * (X - x) ** 2 * k + 0.55 * (np.abs(X - x + 1.4) < 0.6), 0, 1)  # noqa: E731
        P = [(blob(X, Y, [(x - 5.6, y - 0.3), (x - 4.4, y - 2.6), (x, y - 3.6), (x + 4.4, y - 2.6), (x + 5.6, y - 0.3), (x, y + 0.4)], 4), BRASS, dict(tone=sh(0.4) - 0.05 * (Y - y + 2))),
             (taper(X, Y, (x, y - 3), (x, y - 8.5), 1.6, 1.3), BRASS, dict(tone=sh(2))), (ellipse(X, Y, (x, y - 5.6), 2.6, 1.3), BRASS, dict(tone=sh(0.8))),
             (blob(X, Y, [(x - 4.2, y - 10.4), (x + 4.2, y - 10.4), (x + 2.2, y - 7.8), (x - 2.2, y - 7.8)], 3), BRASS, dict(tone=sh(0.8) + 0.06))]
        b = y - 9.8
    wax = box(X, Y, x - 2.3, b - h, x + 2.3, b, 0.9)
    f = np.clip((Y - b + h) / h, 0, 1)
    body_ = 0.98 - 0.34 * f - 0.20 * smooth(0.2, 2.4, X - x)
    P.append((wax, LINEN, dict(tone=body_)))
    P.append((taper(X, Y, (x + 1.9, b - h + 1), (x + 2.5, b - h * 0.45), 0.8, 1.35), LINEN, dict(tone=0.86 - 0.12 * (X - x - 2), outline=0.5)))
    P.append((taper(X, Y, (x - 2.0, b - h + 1), (x - 2.4, b - h * 0.68), 0.7, 1.15), LINEN, dict(tone=0.97 + 0 * X, outline=0.4)))
    P.append((ellipse(X, Y, (x, b - h + 0.4), 1.9, 0.8), GOLD, dict(tone=0.92 + 0 * X, outline=0)))
    P.append((np.maximum(np.abs(X - x) - 0.45, np.abs(Y - b + h + 1) - 1.4), IRON, dict(tone=0.2 + 0 * X, outline=0)))
    rgb, al = figure([(d, c, {**lt, **o}) for d, c, o in P], X, Y, outline=0.75, line_=INKR)
    p.put(w, rgb * 1.08, al, 0.6)
    p.wicks.append((x, b - h - 2))


def clock(p, x, y):
    """A walnut clock, carved, five minutes to midnight. y: its foot. The pendulum behind its little door is a run."""
    s = p.s
    w = s.win(x - 20, y - 40, x + 20, y + 2)
    X, Y = s.grid(w)
    X, Y = x + (X - x) / 0.84, y + (Y - y) / 0.84
    c = (x, y - 24.5)
    q, th = np.hypot(X - c[0], Y - c[1]), np.arctan2(Y - c[1], X - c[0])
    case = blob(X, Y, [(x - 11.5, y - 3), (x - 10.4, y - 12), (x - 11.8, y - 20), (x - 10.4, y - 30), (x - 5, y - 35), (x, y - 36.5), (x + 5, y - 35), (x + 10.4, y - 30), (x + 11.8, y - 20), (x + 10.4, y - 12), (x + 11.5, y - 3)], 6)
    g = 0.14 * (noise(X, Y, (2.0, 14), 3) - 0.5)
    lt = dict(light=(-0.5, -0.8))
    P = [(np.maximum(case, Y - y + 3), WOOD, dict(tone=relief(case, 5, (-0.5, -0.8)) * 0.8 + 0.14 + g)), (box(X, Y, x - 14.5, y - 4.2, x + 14.5, y, 1), WOOD, dict(tone=0.72 - 0.10 * (Y - y + 4) + g, **lt)),
         (box(X, Y, x - 12.6, y - 6.6, x + 12.6, y - 4, 0.8), WOOD, dict(tone=0.62 - 0.08 * (Y - y + 6), **lt)),
         (blob(X, Y, [(x - 6, y - 35), (x - 3, y - 38), (x, y - 39.6), (x + 3, y - 38), (x + 6, y - 35), (x, y - 34)], 4), GOLD, dict(r=2, bias=0.05, **lt)),
         (q - 9.8, BRASS, dict(tone=0.52 - 0.34 * (np.cos(th) * 0.5 + np.sin(th) * 0.8) * np.where(q > 9, 1, -1), outline=0.6)), (q - 8.2, LINEN, dict(tone=0.95 - 0.022 * (X - x + Y - c[1]), outline=0.4))]
    for k in range(12):
        a = TAU * k / 12
        o = (math.sin(a), -math.cos(a))
        P.append((seg(X, Y, (c[0] + 6.0 * o[0], c[1] + 6.0 * o[1]), (c[0] + (7.2 if k % 3 else 7.6) * o[0], c[1] + (7.2 if k % 3 else 7.6) * o[1])) - (0.42 if k % 3 else 0.7), WOOD, dict(tone=0 * X, outline=0)))
    for a, ln, wd in ((TAU * 11 / 12, 5.8, 0.6), (TAU * 11.93 / 12, 4.0, 0.85)):
        P.append((seg(X, Y, c, (c[0] + ln * math.sin(a), c[1] - ln * math.cos(a))) - wd, IRON, dict(tone=0 * X, outline=0)))
    P.append((circle(X, Y, c, 1.1), GOLD, dict(tone=0.6 + 0 * X, outline=0)))
    door = np.maximum(ellipse(X, Y, (x, y - 11.5), 6.4, 5.4), Y - y + 7.4)
    P.append((door, GOLD, dict(tone=0.45 - 0.05 * (X - x), outline=0.6)))
    P.append((door + 1.3, ["#0c0406", "#2a100a", "#4a2010"], dict(tone=0.5 - 0.10 * (Y - y + 12), outline=0)))
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    p.put(w, rgb * 1.10, al)
    p.pend = (x, y - 14.3, F.Scene.down(aa(door + 1.6)) > 0.6, w)


def wreath(p, x, y, r):
    """Fir and holly, wound on a hoop: the sprigs that look at the candles are lit, their tips are white; berries in threes, a plaid bow."""
    s = p.s
    p.drop((x - r - 18, y - r - 14, x + r + 18, y + r + 22), lambda X, Y: np.abs(np.hypot(X - x, Y - y) - r) - 5, 2, 5, 8, 0.75)
    fir = ["#0c3820", "#18562e", "#2c7a40", "#4aa04c", "#78c458", "#b4e078", "#f8fff0"]
    ring_ = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi / 2 + TAU, 18)]
    w = s.win(x - r - 10, y - r - 10, x + r + 10, y + r + 10)
    X, Y = s.grid(w)
    p.put(w, rgb8("#0a2418"), aa(np.abs(np.hypot(X - x, Y - y) - r) - 3.4 - 0.9 * np.sin(np.arctan2(Y - y, X - x) * 15)), 0.5)
    garland(p, ring_, 1.02, 9, berries=False, lit=0.62, cols=fir, light=(-0.35, -0.93))
    rng = np.random.default_rng(3)
    L = []
    for i, a in enumerate(np.linspace(math.pi / 2 + 0.55, math.pi / 2 + TAU - 0.55, 15)):          # sprigs laid the way round, light over dark
        c = (x + (r + (-1) ** i * 1.3) * math.cos(a), y + (r + (-1) ** i * 1.3) * math.sin(a))
        f = a + math.pi / 2 + (-1) ** i * 0.42
        up = 0.5 + 0.5 * max(-1, min(1, -math.sin(a) * 0.7 - math.cos(a) * 0.4))
        for j, (o, ln) in enumerate(((-0.75, 3.4), (0.75, 3.4), (-0.38, 4.2), (0.38, 4.2), (0, 5.4))):
            e = (c[0] + ln * math.cos(f + o), c[1] + ln * math.sin(f + o))
            L.append(((c, e), 1.0, 0.50 + 0.32 * up + rng.uniform(-0.05, 0.05), 0))
            if j == 4 and up > 0.35:                                     # rime on the tip
                L.append((((c[0] * 0.45 + e[0] * 0.55, c[1] * 0.45 + e[1] * 0.55), e), 0.9, 0.98, 0))
    strokes(p, (x - r - 10, y - r - 10, x + r + 10, y + r + 10), L, fir, lit=0.45)
    for a in (-2.62, -1.95, -1.2, -0.5, 0.35, 2.78):
        bx, by = x + r * math.cos(a), y + r * math.sin(a)
        for dx, dy in ((-1.7, 0.7), (1.7, 0.6), (0.0, -1.9)):
            p.solid((bx + dx - 4, by + dy - 4, bx + dx + 4, by + dy + 4), lambda X, Y: circle(X, Y, (bx + dx, by + dy), 1.75), ["#8c1018", "#d8241c", "#ff5838", "#ffc0a0"], r=1.6, bias=0.20, light=(-0.5, -0.8), outline=0.6, lit=0.45)
    w = s.win(x - 16, y + r - 11, x + 16, y + r + 20)
    X, Y = s.grid(w)
    rgb, al = figure(bow(X, Y, (x, y + r + 0.5), 1.18), X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.8))
    pl = (np.mod(X + Y, 5.0) < 0.9) | (np.mod(X - Y, 5.0) < 0.9)
    rgb = np.where(pl[..., None], rgb * np.array([1.2, 1.5, 0.9], np.float32) + np.array([0.06, 0.05, 0.0], np.float32), rgb)
    p.put(w, rgb * 1.3, al)


def portrait(p, x, y):
    """The two of them on their wedding day, cheek to cheek, in oils: he was slim then, and his beard was brown."""
    s = p.s
    a, b = 15.4, 18.2
    p.drop((x - 20, y - 20, x + 24, y + 28), lambda X, Y: ellipse(X, Y, (x, y), a, b), 2, 4, 7, 0.65)
    w = s.win(x - 18, y - 25, x + 18, y + 21)
    X, Y = s.grid(w)
    d = ellipse(X, Y, (x, y), a, b)
    lt = np.clip(0.52 - 0.32 * ((X - x) / a * 0.5 + (Y - y) / b * 0.8), 0, 1)
    P = [(poly(X, Y, [(x, y - b - 5), (x - 5, y - b + 3), (x - 4.4, y - b + 3), (x, y - b - 3.6), (x + 4.4, y - b + 3), (x + 5, y - b + 3)]), IRON, dict(tone=0.5 + 0 * X, outline=0.3)),
         (d, GOLD, dict(tone=np.clip(lt + 0.10 * np.sin(np.arctan2((Y - y) / b, (X - x) / a) * 20), 0, 1))),
         (d + 2.7, ["#584c34", "#8c7c50", "#b8a46c"], dict(tone=np.clip(0.62 - 0.030 * (Y - y) - 0.02 * (X - x), 0, 1), outline=0.9))]
    m = lambda q: np.maximum(q, d + 2.9)  # noqa: E731
    hx, hy, sx, sy = x - 5.1, y - 3.2, x + 5.5, y - 0.6
    BR = ["#2c140c", "#502814", "#7c4420", "#a4643a"]
    FACE = ["#b05c38", "#e89c6c", "#ffc898", "#ffe4c0"]
    face = lambda cx, cy: np.clip(0.72 - 0.045 * (X - cx) - 0.05 * (Y - cy), 0, 1)  # noqa: E731
    P += [(m(blob(X, Y, [(hx - 8, y + 18), (hx - 6.6, y + 8.4), (hx - 1, y + 5), (hx + 5, y + 8), (hx + 7, y + 18)])), FIR, dict(r=5, bias=0.02, outline=0.7)),
          (m(blob(X, Y, [(sx - 8, y + 18), (sx - 5, y + 10), (sx, y + 7), (sx + 5.4, y + 9), (sx + 7.4, y + 18)])), WHITE, dict(r=5, bias=0.10, outline=0.7)),
          (m(blob(X, Y, [(sx - 5.2, sy + 1), (sx - 5.6, sy - 5), (sx - 1, sy - 8.8), (sx + 4.6, sy - 7), (sx + 7.2, sy + 0), (sx + 8, sy + 12), (sx + 4.4, sy + 9), (sx - 3.6, sy + 5)])), WHITE, dict(r=4, bias=0.12, outline=0.7)),
          (m(ellipse(X, Y, (sx - 0.2, sy - 1.4), 5.0, 5.8)), HONEY, dict(tone=0.52 - 0.03 * (Y - sy), outline=0.4)),                    # her hair, parted
          (m(ellipse(X, Y, (sx - 0.2, sy + 0.6), 4.0, 4.6)), FACE, dict(tone=face(sx, sy), outline=0)),
          (m(blob(X, Y, [(sx - 4.4, sy - 0.4), (sx - 3, sy - 4.2), (sx - 0.4, sy - 5.0), (sx + 3.4, sy - 4), (sx + 4.2, sy - 0.4), (sx + 1.8, sy - 2.4), (sx - 0.8, sy - 3.2), (sx - 2.8, sy - 1.8)], 4)), HONEY, dict(tone=0.62 - 0.04 * (X - sx), outline=0)),
          (m(ellipse(X, Y, (hx, hy - 0.8), 5.2, 6.0)), BR, dict(tone=0.42 - 0.03 * (X - hx), outline=0.6)),                             # his hair
          (m(ellipse(X, Y, (hx + 0.2, hy + 0.6), 4.2, 4.6)), FACE, dict(tone=face(hx, hy) - 0.03, outline=0)),
          (m(blob(X, Y, [(hx - 4.4, hy - 0.2), (hx - 3.6, hy - 3.6), (hx + 1.6, hy - 2.6), (hx + 4.4, hy - 0.6), (hx + 4.2, hy - 5), (hx - 2, hy - 6)], 4)), BR, dict(tone=0.55 - 0.03 * (X - hx), outline=0)),
          (m(blob(X, Y, [(hx - 4.6, hy + 0.6), (hx - 2.2, hy + 3.0), (hx + 0.2, hy + 2.2), (hx + 2.6, hy + 3.0), (hx + 4.6, hy + 0.6), (hx + 4.0, hy + 6.0), (hx + 0.2, hy + 9.4), (hx - 3.6, hy + 6.0)], 5)), BR, dict(r=4, bias=0.10, outline=0.4)),
          (m(blob(X, Y, [(hx - 2.0, y + 13.0), (hx + 0.4, y + 11.4), (hx + 2.8, y + 13.0), (hx + 0.4, y + 13.4)], 3)), RED, dict(tone=0.62 + 0 * X, outline=0.3))]
    px, py = np.floor(X), np.floor(Y / 1.2)
    dot = lambda qx, qy: np.where((px == math.floor(qx)) & (py == math.floor(qy / 1.2)), -1.0, 1.0)  # noqa: E731 one pixel, whole
    for ex, ey in ((hx - 1.8, hy + 0.3), (hx + 2.2, hy + 0.3), (sx - 2.0, sy + 0.6), (sx + 1.9, sy + 0.6)):
        P.append((dot(ex, ey), WOOD, dict(tone=0 * X, outline=0)))
    for ex, ey, c in ((sx - 0.1, sy + 3.2, "#c02c28"), (hx + 0.2, hy + 4.2, "#d8806c"), (sx - 3.0, sy + 2.2, "#f08c70"), (sx + 2.9, sy + 2.2, "#f08c70"), (sx - 4.6, sy - 6.0, "#d02c28"), (sx - 3.6, sy - 6.0, "#d02c28"), (sx - 3.6, sy - 7.2, "#ff7058")):
        P.append((dot(ex, ey), [c, c], dict(tone=0 * X, outline=0)))
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, light=(-0.5, -0.8))
    p.put(w, rgb * 1.12, al, 0.62)


def warming_pan(p, x, y):
    """Copper on a long handle: a star pricked in its lid, a dent, the candles in its belly."""
    s = p.s
    cy, R = y + 37, 13.0
    p.drop((x - 18, y - 4, x + 22, y + 62), lambda X, Y: circle(X, Y, (x, cy), R), 3, 5, 8, 0.65)
    w = s.win(x - 16, y - 4, x + 16, y + 54)
    X, Y = s.grid(w)
    q, th = np.hypot(X - x, Y - cy), np.arctan2(Y - cy, X - x)
    han = 0.62 - 0.22 * (X - x) + 0.10 * np.sin(Y * 0.9)
    t = 0.42 - 0.020 * (Y - cy) - 0.012 * (X - x)
    t = t + 0.30 * np.exp(-((q - 10.6) / 0.9) ** 2) * (np.cos(th + 2.2) > -0.2) - 0.22 * (np.abs(q - 8.8) < 0.6) + 0.34 * np.exp(-(np.hypot(X - x + 4.2, (Y - cy + 4.6) * 1.2) / 2.8) ** 2)
    t = t + 0.24 * np.exp(-(np.hypot(X - x - 3, (Y - cy - 7.4) * 1.6) / 4.0) ** 2)                     # the mantel's candles, upside down
    a = np.abs(np.mod(th * 5 / TAU + 0.25, 1) - 0.5) * 2
    dots = (np.abs(q - (4.2 + 2.2 * a)) < 0.7) & (np.mod(th * 15 / TAU, 1) < 0.62)
    t = np.where(dots, 0.10, t)
    P = [(np.abs(np.hypot(X - x, Y - y - 1) - 2.2) - 0.8, BRASS, dict(tone=0.65 + 0 * X)), (taper(X, Y, (x, y + 3.5), (x, y + 20), 1.5, 1.9), WOOD, dict(tone=han)),
         (box(X, Y, x - 2.6, y + 19, x + 2.6, y + 26, 1), COPPER, dict(tone=0.58 - 0.14 * (X - x))), (circle(X, Y, (x, y + 22), 0.7), COPPER, dict(tone=0.05 + 0 * X, outline=0)),
         (q - R, COPPER, dict(tone=np.clip(t, 0, 1)))]
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    p.put(w, rgb * 1.32, al)


STOOL = (205.0, 655.0)                          # the plate's middle, on the corner of the warm hearth


def treat(X, Y, x, y, kind):
    """What she bakes: a star with sugar, a gingerbread man, a round one with chocolate."""
    if kind == "star":
        d, th, a = star(X, Y, (x, y), 5.0, 0.52)
        return [(d * 0.8, HONEY, dict(r=2, bias=0.05, outline=0.7)), (d * 0.8 + 1.5, WHITE, dict(tone=0.86 + 0 * X, outline=0)), (circle(X, Y, (x, y), 0.8), RED, dict(tone=0.7 + 0 * X, outline=0))]
    if kind == "man":
        d = union(circle(X, Y, (x, y - 4.6), 2.9), taper(X, Y, (x, y - 2), (x, y + 2.4), 2.0, 2.4), taper(X, Y, (x - 4.2, y - 1.6), (x + 4.2, y - 1.6), 1.4, 1.4), taper(X, Y, (x, y + 2), (x - 2.6, y + 6), 1.7, 1.5), taper(X, Y, (x, y + 2), (x + 2.6, y + 6), 1.7, 1.5))
        P = [(d, ["#3c1808", "#783810", "#b0601c", "#d88c38", "#f4bc6c"], dict(r=1.8, bias=0.10, outline=0.7))]
        for a, b in ((-1.1, -5.2), (1.1, -5.2)):
            P.append((circle(X, Y, (x + a, y + b), 0.6), WHITE, dict(tone=0.95 + 0 * X, outline=0)))
        for b in (-1.2, 1.4):
            P.append((circle(X, Y, (x, y + b), 0.65), RED, dict(tone=0.7 + 0 * X, outline=0)))
        P.append((np.maximum(np.abs(Y - y + 3.4 + 0.3 * np.abs(X - x)) - 0.35, np.abs(X - x) - 1.4), WHITE, dict(tone=0.95 + 0 * X, outline=0)))
        return P
    return cookie(X, Y, x, y, 4.4, 1.0, 0.10)


def stool(p):
    """Supper for a long night, keeping warm on the hearth: cocoa with a marshmallow, a plate she has been generous with."""
    s = p.s
    x, y = STOOL
    shadow_at(p, x + 3, y + 3.4, 17, 2.6, 0.7)
    w = s.win(x - 16, y - 20, x + 24, y + 6)
    X, Y = s.grid(w)
    P = [(ellipse(X, Y, (x, y + 0.6), 12.5, 3.0), WHITE, dict(tone=0.66 - 0.02 * (X - x) - 0.06 * (Y - y))), (ellipse(X, Y, (x, y - 0.2), 9.4, 1.9), BLUE, dict(tone=0.66 + 0 * X, outline=0)), (ellipse(X, Y, (x, y - 0.2), 8.2, 1.5), WHITE, dict(tone=0.6 + 0 * X, outline=0))]
    P += treat(X, Y, x - 6.6, y - 3.6, "round") + treat(X, Y, x + 5.8, y - 4.0, "star") + treat(X, Y, x - 0.4, y - 7.4, "man")
    mx = x + 17
    mug = blob(X, Y, [(mx - 5, y - 9), (mx + 5, y - 9), (mx + 4.6, y + 1), (mx, y + 2.4), (mx - 4.6, y + 1)], 4)
    P += [(np.abs(ellipse(X, Y, (mx + 5.4, y - 4), 2.7, 3.2)) - 0.85, RED, dict(tone=0.55 + 0 * X)), (np.maximum(mug, y - 9.4 - Y), RED, dict(tone=np.clip(0.62 - 0.05 * (X - mx) + 0.3 * (np.abs(X - mx + 3) < 0.7), 0, 1)))]
    hd = np.minimum(np.hypot(X - mx + 1.3, Y - y + 4.8), np.hypot(X - mx - 1.3, Y - y + 4.8)) - 1.6
    P.append((np.minimum(hd, poly(X, Y, [(mx - 2.7, y - 4.2), (mx + 2.7, y - 4.2), (mx, y - 0.8)])), WHITE, dict(tone=0.92 + 0 * X, outline=0)))
    P += [(ellipse(X, Y, (mx, y - 9.2), 5, 1.7), WHITE, dict(tone=0.85 + 0 * X, outline=0.5)), (ellipse(X, Y, (mx, y - 9.0), 3.9, 1.1), WOOD, dict(tone=0.30 + 0 * X, outline=0)),
          (box(X, Y, mx - 2.2, y - 11.6, mx + 1.4, y - 8.8, 1), WHITE, dict(tone=0.95 - 0.1 * (X - mx), outline=0.4))]
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, light=(-0.8, -0.4))
    p.put(w, rgb * 0.98, al, 0.8)


def cookie(X, Y, x, y, r, flat=0.52, light=0.0):
    """Lying on a plate (flat 0.5) or hanging from a hook (flat 1): brown, with chocolate."""
    d = ellipse(X, Y, (x, y), r, r * flat)
    out = [(d, HONEY, dict(r=2, bias=-0.02 + light, outline=0.7))]
    for a, b in ((-0.4, -0.2), (0.35, -0.35), (0.1, 0.35), (0.6, 0.2)) + (((-0.1, -0.62), (-0.55, 0.38)) if flat > 0.9 else ()):
        out.append((circle(X, Y, (x + a * r, y + b * r * flat), 0.7 + 0.35 * (flat > 0.9)), WOOD, dict(tone=0.05 + 0 * X, outline=0)))
    return out


def basket(p, x, y):
    """Her wool: a willow basket with a hoop, balls of every colour, needles stuck in the red one. y: its foot."""
    s = p.s
    shadow_at(p, x + 2, y, 19, 4.4, 0.8)
    w = s.win(x - 21, y - 40, x + 21, y + 3)
    X, Y = s.grid(w)
    lt = dict(light=(-0.85, -0.5))
    P = [(np.maximum(np.abs(ellipse(X, Y, (x + 1, y - 13), 14.0, 21)) - 1.1, Y - y + 13), HONEY, dict(tone=np.clip(0.52 + 0.14 * np.sin((X + Y) * 1.4) - 0.02 * (X - x), 0, 1)))]
    for a, b in (((x + 3, y - 20), (x + 14, y - 35)), ((x + 1, y - 21), (x + 6, y - 38))):
        P += [(seg(X, Y, a, b) - 0.7, LINEN, dict(tone=0.86 + 0 * X, outline=0.6)), (circle(X, Y, b, 1.6), RED, dict(r=1.6, bias=0.2, outline=0.5, **lt))]
    for bx, by, r0, c, q0 in ((x + 11, y - 15, 5.0, BLUE, 0.6), (x - 8.5, y - 16, 6.4, SHAWL, 0.2), (x + 3.0, y - 20.5, 7.2, RED, 1.0), (x - 1.5, y - 14, 4.8, LINEN, 2.2), (x + 8, y - 13.4, 4.4, GOLD, 1.4)):
        q = np.hypot(X - bx, Y - by)
        u, v = (X - bx) * math.cos(q0) + (Y - by) * math.sin(q0), -(X - bx) * math.sin(q0) + (Y - by) * math.cos(q0)
        tw = np.where(u + 0.35 * v > 0, np.sin(v * 2.7 + 0.10 * u * u), np.sin(u * 2.7 + 0.10 * v * v))
        P.append((q - r0, c, dict(tone=np.clip(relief(q - r0, r0, (-0.85, -0.5)) * 0.86 + 0.13 + 0.12 * tw, 0, 1))))
    b = blob(X, Y, [(x - 15.5, y - 13), (x + 15.5, y - 13), (x + 13.6, y - 2), (x, y + 0.5), (x - 13.6, y - 2)], 5)
    row = np.floor((Y - y) / 2.7)
    fy = np.mod(Y - y, 2.7) / 2.7
    ph = (X - x) * 0.95 + math.pi * np.mod(row, 2)
    wv = np.cos(ph)
    t = 0.40 + 0.24 * wv * (1 - (2 * fy - 1) ** 2) - 0.020 * (X - x) - 0.22 * (np.abs(wv) < 0.16)
    P.append((np.maximum(b, y - 14 - Y), HONEY, dict(tone=np.clip(t, 0, 1))))
    P.append((ellipse(X, Y, (x, y - 13), 16.2, 2.1), HONEY, dict(tone=np.clip(0.60 + 0.20 * np.sin((X * 1.0 + Y * 1.4) * 1.5) - 0.018 * (X - x), 0, 1), outline=0.7)))
    P.append((stroke_(X, Y, [(x - 11, y - 12), (x - 16, y - 6), (x - 17, y + 0.4), (x - 12, y + 1.6)], 0.75), RED, dict(tone=0.62 + 0 * X, outline=0.5)))
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    p.put(w, rgb * 1.75, al)
    s.hide[s.small(w)] |= F.Scene.down(al) > 0.5


SILVER = ["#3c3448", "#7c7488", "#b8b0c0", "#e8e4ec", "#ffffff"]


def dress_tree(p, tips):
    """Forty years of ornaments, no two from the same box; tinsel wound round it. The lights and the glints are runs."""
    s = p.s
    cx, foot, tip, half = TREE
    w = s.win(0, 480, 112, 700)
    X, Y = s.grid(w)
    p.beads = []
    for y, sag in ((534, 8), (565, 10), (598, 12), (632, 13), (662, 12)):
        c = curve(swag(cx, foot, tip, half, y, sag), 3)
        d, a, side = F.along(X, Y, c)
        tw = np.sin(a * 1.05)                                           # a ribbon of tinsel turns as it goes: broad, narrow, broad
        wd = 0.75 + 1.35 * np.abs(tw)
        s.shade(w, 0.55 * aa(np.roll(d - wd - 1.0, 3, 0)), (0.01, 0.04, 0.03))
        fr = d - wd - 0.7 * (np.mod(a, 1.6) < 0.7)                       # its frayed edge
        t = np.where(tw > 0, 0.80 - 0.16 * side, 0.34 + 0.10 * side) + 0.0030 * (X - 40)
        p.put(w, rgb8("#2c1404"), 0.8 * aa(fr - 0.5), 0.5)
        p.put(w, ramp(GOLD, np.clip(t, 0, 1)), aa(fr), 0.55)
        p.beads.append(c)
    for kind, x, y, z, c, turn in (
            ("ball", 38, 526, 0.80, RED, 0), ("star", 58, 542, 0.86, GOLD, 8), ("bell", 44, 554, 0.84, GOLD, -6), ("band", 67, 572, 0.92, RED, 0), ("melon", 29, 574, 0.90, SILVER, 0),
            ("bird", 52, 584, 0.95, RED, 0), ("drop", 78, 588, 0.88, BLUE, 0), ("man", 19, 606, 0.86, RED, -6), ("ball", 74, 606, 0.98, GOLD, 0), ("mitten", 40, 612, 0.92, RED, 6), ("band", 59, 623, 1.05, BLUE, 0),
            ("angel", 86, 634, 0.95, WHITE, 0), ("ball", 14, 638, 1.02, RED, 0), ("drum", 31, 645, 0.98, SHAWL, -8), ("melon", 47, 650, 1.08, RED, 0), ("star", 70, 654, 1.0, RED, -10), ("drop", 22, 664, 0.95, RED, 0), ("ball", 92, 660, 0.94, SILVER, 0),
            ("bell", 60, 676, 0.96, GOLD, 6)):
        orn(p, kind, x, y, z, c, turn)
    for x, y, f in ((27, 592, -1), (81, 646, -1), (55, 604, 1), (36, 634, 1)):                                   # candy canes
        w2 = s.win(x - 7, y - 10, x + 7, y + 11)
        X2, Y2 = s.grid(w2)
        u, v = (X2 - x) * f, Y2 - y
        d = stroke_(u, v, [(-0.5, 7.6), (-0.8, -2.0), (0.2, -5.8), (3.2, -5.8), (3.7, -2.4)], 1.5)
        sh = 0.10 * u
        rgb, al = figure([(d, np.where((np.mod(u * 0.7 + v, 3.4) < 1.7)[..., None], ramp(RED, 0.62 + sh), ramp(WHITE, 0.82 + sh)), {})], X2, Y2, outline=0.7, line_=INKR)
        p.put(w2, rgb, al, 0.4)
    for x, y, t in ((34, 556, 20), (72, 634, -14), (52, 664, 10), (83, 604, -20)):
        cone(p, x, y, 0.95, t, 0.7)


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
        s.animate("candles", w, fn, 8, 8, 130, zone="low")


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
        s.animate("bulbs", w, fn, 4, 16, 420, zone="low")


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


def pendulum(p):
    s = p.s
    x, y, door, w0 = p.pend
    m = np.zeros((s.h, 320), bool)
    m[s.small(w0)] = door

    def fn(X, Y, k):
        q = [-1.0, -0.6, 0.0, 0.6, 1.0, 0.6, 0.0, -0.6][k] * 0.36
        bx, by = x + 9.0 * math.sin(q), y - 2 + 9.0 * math.cos(q)
        d = np.minimum(circle(X, Y, (bx, by), 1.9), seg(X, Y, (x, y - 2), (bx, by)) - 0.4)
        return ramp(GOLD, np.clip(0.80 - 0.10 * (X - bx + Y - by), 0, 1)), 1.0 * (d < 0)
    s.animate("pendulum", s.win(x - 8, y - 6, x + 8, y + 12), fn, 8, 5, 250, zone="low", free=m)


def glints(p):
    """The tinsel catches the light, here and there."""
    s = p.s
    pts = [c[i] for c in p.beads for i in range(3, len(c) - 2, 7)]
    w = s.win(0, 520, 112, 690)

    def fn(X, Y, k):
        rgb, al = np.zeros(X.shape + (3,), np.float32) + rgb8("#fff8d0"), np.zeros(X.shape, np.float32)
        for i, (a, b) in enumerate(pts):
            on = [1.0, 0.5, 0, 0, 0, 0.5][(k + 5 * i) % 6]
            x, y = math.floor(a) + 0.5, math.floor(b / 1.2) * 1.2 + 0.6
            if on:
                m = (np.abs(X - x) < 0.5) & (np.abs(Y - y) < 0.6)
                al = np.where(m, 1.0 if on == 1 else 0.6, al)
                if on == 1 and i % 3 == 0:
                    m = ((np.abs(X - x) < 1.5) & (np.abs(Y - y) < 0.6)) | ((np.abs(X - x) < 0.5) & (np.abs(Y - y) < 1.8))
                    al = np.where(m & (al == 0), 0.55, al)
        return rgb, al
    s.animate("glints", w, fn, 6, 6, 210, zone="low")


def burst(p):
    """A log has settled: sparks go up. A state: the script lets them fly (frames 1 to 6; 0 is nothing)."""
    s = p.s

    def fn(X, Y, k):
        al = np.zeros(X.shape, np.float32)
        rgb = np.zeros(X.shape + (3,), np.float32) + rgb8("#ffd860")
        if k:
            for i in range(22):
                a, v = (rnd(i, 1, 77) - 0.5) * 1.5, 0.6 + 0.8 * rnd(i, 2, 77)
                x = FC + 26 * (rnd(i, 3, 77) - 0.5) + 9 * a * k * v * 0.55
                y = 634 - 9.4 * k * v * (1 - 0.055 * k)
                m = (np.abs(X - math.floor(x) - 0.5) < 0.5) & (np.abs(Y - math.floor(y / 1.2) * 1.2 - 0.6) < 0.7)
                al = np.where(m, 1.0, al)
                rgb = np.where(m[..., None], ramp(["#fff4b0", "#ffb030", "#d8501c"], np.array((k - 1) / 5.0)), rgb)
        return rgb, al * (opening(X, Y) < -1)
    s.animate("burst", s.win(120, 586, 200, 632), fn, 7, 7, 0, kind="state", zone="low", free=~p.before)


def room_runs(p):
    s = p.s
    burst(p)
    s.animate("fire", s.win(118, 584, 202, 654), flames, 16, 31, 75, zone="low", free=~p.before)
    treestar(p)
    bulbs(p)
    glints(p)
    candle_flames(p)
    pendulum(p)
    m = mask_window(s)
    c = F.oklab(F.Scene.down(s.rgb))
    dark = (c[..., 0] < 0.50) & (c[..., 2] < -0.02)                      # the night, the woods, the far hill: against the snow and the houses no flake is seen
    m &= dark
    s.snow("pane", m, layers=((75, 1, 1.7, 0.95),), n=8, ms=110, zone="low", backs=2, seed=4, slant=0.10, tol=0.075)


# ------------------------------------------------------------------------------------------- the cat --
FUR = ["#0c080e", "#1c1620", "#322832", "#54423e", "#8c6448", "#d0986a"]
CAT = (150, 676, 208, 716)


def cat(X, Y, breath=0.0, up=0.0, look=(0, 0), eyes="shut", tail=0.0, ear=0.0, hang=None):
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
    if hang is not None:                                                # it hangs down from where she lies, and swings
        tp = [(194, 706), (199, 710), (200.5 + 0.3 * hang, 716), (200 + 0.8 * hang, 722), (198 + 1.4 * hang, 727 - 0.10 * hang * hang)]
    else:
        tp = None
    tp = tp or [(202, 706), (196, 712.5), (184, 713.5), (175, 712.5 - tail * 2.0), (169 - tail * 1.0, 709.5 - tail * 6.0)]
    d = stroke_(X, Y, tp, 3.1, 2.3) if hang is None else stroke_(X, Y, tp, 2.7, 2.0)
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
    return figure(parts, X, Y, outline=0.8, line_=(0.05, 0.02, 0.05), tones=7)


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
MOON = (52.0, 46.0, 25.0)
NIGHT = ["#050818", "#0a1030", "#121c4c", "#1e2e70", "#34488e", "#5a68a4", "#8a86b0"]
FROST = ["#0e1638", "#1c2c60", "#34508e", "#5a7cb8", "#92b0dc", "#c8dcf4", "#f4faff"]
COLDWOOD = ["#0c0a1a", "#201828", "#3a2a34", "#5c4440", "#80604c", "#a88864"]
CAPY = 90.0                                     # the top of the chimney


def ridge(X):
    return RIDGE + 2.2 * np.sin(X / 23.0 + 0.6) + 1.4 * np.sin(X / 9.7)


def church(s, x, y, z=1.0):
    """The village church, x, y its foot: a spire, a clock, three lit windows."""
    w = s.win(x - 14 * z, y - 34 * z, x + 20 * z, y + 3)
    X, Y = s.grid(w)
    u, v = (X - x) / z, (Y - y) / z
    for d, c in ((box(u, v, -4, -15, 4, 1), ramp(COLDWOOD, 0.44 - 0.05 * u)), (poly(u, v, [(-5.2, -14.5), (0, -31), (5.2, -14.5)]), ramp(FROST, np.where(u < -0.2, 0.90, 0.46))), (box(u, v, 4, -8, 15, 1), ramp(COLDWOOD, 0.34 - 0.01 * u)),
                 (poly(u, v, [(3.4, -7.4), (6, -13.4), (14, -13.4), (17, -7.4)]), ramp(FROST, 0.92 - 0.03 * (v + 13)))):
        s.paint(w, rgb8("#0a1030"), 0.8 * aa((d - 0.7) * z))
        s.paint(w, c, aa(d * z))
    for d in (box(u, v, -1.4, -6, 1.4, 1), box(u, v, 6.2, -5.4, 8.0, -1.8), box(u, v, 10.6, -5.4, 12.4, -1.8), circle(u, v, (0, -10.6), 1.5)):
        s.paint(w, rgb8("#ffc850"), aa(d * z))
    s.paint(w, rgb8("#f8e8a0"), aa(np.minimum(np.maximum(np.abs(u) - 0.4, np.abs(v + 32.6) - 2.0), np.maximum(np.abs(v + 33) - 0.4, np.abs(u) - 1.4)) * z))


def cottage(s, x, y, a, lit=0):
    """A low house: a deep hat of snow, a chimney, its window and the light that lies before it."""
    w = s.win(x - a - 6, y - 2.4 * a - 6, x + a + 6, y + 6)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#ffb040"), 0.40 * np.exp(-(np.hypot((X - x - lit) / (a * 0.7), (Y - y - 2) / 1.6)) ** 2))
    for d, c in ((box(X, Y, x + a * 0.3, y - a * 1.5, x + a * 0.62, y - a * 0.6), ramp(COLDWOOD, 0.3 + 0 * X)), (box(X, Y, x - a, y - a * 0.75, x + a, y + 1), ramp(COLDWOOD, 0.52 - 0.02 * (X - x) - 0.18 * (np.mod(Y, 2.4) < 0.7))),
                 (blob(X, Y, [(x - a - 2, y - a * 0.62), (x - a * 0.7, y - a * 1.3), (x - a * 0.1, y - a * 1.72), (x + a * 0.7, y - a * 1.28), (x + a + 2, y - a * 0.62), (x, y - a * 0.52)], 4), ramp(FROST, 0.98 - 0.34 * smooth(-a * 0.5, a, X - x) - 0.24 * smooth(-a, -a * 0.55, Y - y)))):
        s.paint(w, rgb8("#0c1434"), 0.7 * aa(d - 0.7))
        s.paint(w, c, aa(d))
    s.paint(w, rgb8("#ffd468"), aa(box(X, Y, x + lit - 1.6, y - a * 0.45, x + lit + 1.6, y - a * 0.45 + 2.6)))
    s.paint(w, rgb8("#7c4818"), 0.7 * aa(np.maximum(np.abs(X - x - lit) - 0.3, np.abs(Y - y + a * 0.45 - 1.2) - 1.4)))


def sky(p):
    s = p.s
    w = s.win(0, 0, 320, 200)
    X, Y = s.grid(w)
    t = np.clip(Y / 150, 0, 1) ** 1.25
    s.paint(w, ramp(NIGHT, t))
    mx, my, r = MOON
    q = np.hypot(X - mx, Y - my)
    s.glow(w, 0.60 * np.exp(-np.maximum(q - r, 0) / 15), rgb8("#6a86d8"))
    s.glow(w, 0.20 * np.exp(-np.maximum(q - r, 0) / 50), rgb8("#5a78d0"))
    # her face: a ball lit from the upper left, seas with soft shores, craters with a lit wall and a dark one, one with rays
    u, v = (X - mx) / r, (Y - my) / r
    n = fbm(X + 7, Y, 11, 12, 4)
    seas = np.zeros(X.shape, np.float32)
    for cx, cy, a, b, k in ((-0.32, -0.34, 0.34, 0.27, 1.0), (0.14, -0.44, 0.24, 0.20, 0.95), (-0.55, 0.12, 0.24, 0.38, 0.9), (0.36, -0.10, 0.26, 0.22, 0.9), (0.02, 0.10, 0.16, 0.13, 0.6), (0.58, 0.20, 0.17, 0.20, 0.8), (-0.18, 0.42, 0.20, 0.12, 0.5)):
        seas = np.maximum(seas, k * smooth(1.25, 0.70, np.hypot((u - cx) / a, (v - cy) / b) + 1.2 * (n - 0.5)))
    z_ = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    ball_ = np.clip(-0.42 * u - 0.38 * v + 0.82 * z_, 0, 1)
    t = 0.30 + 0.72 * ball_ ** 0.8 - 0.30 * seas + 0.10 * (n - 0.5)
    for cx, cy, cr in ((-0.05, 0.68, 0.13), (0.34, 0.48, 0.10), (-0.42, 0.62, 0.08), (0.62, -0.46, 0.08), (0.24, 0.80, 0.07), (-0.10, -0.76, 0.08), (0.66, 0.46, 0.06), (-0.80, -0.20, 0.06)):
        d = np.hypot(u - cx, v - cy) / cr
        s_ = ((u - cx) * 0.74 + (v - cy) * 0.67) / cr
        t = np.where(d < 1, t - 0.10 + 0.26 * s_, t) + np.where((d >= 1) & (d < 1.4), -0.14 * s_, 0)
        if cr > 0.12:
            t = t + 0.12 * (np.cos(np.arctan2(v - cy, u - cx) * 11 + 0.6) > 0.70) * smooth(5.0, 1.4, d) * (d > 1.4)
    s.paint(w, ramp(["#46507e", "#6c76a0", "#989eb8", "#c4c2c0", "#ece2c8", "#fff8e0", "#ffffff"], np.clip(t, 0, 1)), aa(q - r))
    rng = np.random.default_rng(12)
    p.stars = []
    for i in range(170):
        x, y = int(rng.uniform(0, 320)), int(rng.uniform(0, 108) / 1.2)
        if math.hypot(x - mx, y * 1.2 - my) < r + 9:
            continue
        b = rng.random()
        if i % 5 == 0:
            p.stars.append((x, y, i))
            continue
        s.paint((slice(y * 2, y * 2 + 2), slice(x * 2, x * 2 + 2)), rgb8("#c8d4ff"), 0.25 + 0.6 * b * b)
    # far mountains, hills before them, and their woods
    pk = 104 - 15 * np.abs(((X + 22) / 74) % 1.0 - 0.5) * 2 * (0.7 + 0.5 * F.hash2(np.floor((X + 22) / 74), 0 * X, 4)) + 9 + 4 * (noise(X, Y * 0, (9, 1), 9) - 0.5)
    ridge_ = np.mod((X + 22) / 74 + 0.05 * np.sin(Y * 0.5), 1.0)
    s.paint(w, ramp(FROST, np.where(ridge_ < 0.5, 0.42, 0.28) + 0.26 * smooth(pk + 9, pk, Y + 4 * noise(X, Y, (4, 3), 5)) * (ridge_ < 0.5)), aa(pk - Y))
    for j, (y0, a, f, ph, c0, c1) in enumerate(((112, 9, 60, 0.4, 0.36, 0.60), (124, 7, 41, 2.2, 0.50, 0.76), (137, 5, 33, 4.0, 0.60, 0.88))):
        h = y0 + a * np.sin(X / f + ph) + a * 0.5 * np.sin(X / f * 2.3 + ph * 2)
        c = ramp(FROST, c1 - (c1 - c0) * smooth(0, 16, Y - h) + 0.10 * (noise(X, Y, (16, 4), 30 + j) - 0.5))
        s.paint(w, c, aa(h - Y))
        for i in range(34):
            x = (i + 0.7 * rnd(i, j, 41)) * 320 / 34
            b = y0 + a * math.sin(x / f + ph) + a * 0.5 * math.sin(x / f * 2.3 + ph * 2) + 2 + 5 * rnd(i, j, 43)
            H = (6 + 7 * rnd(i, j, 42)) * (0.75 + 0.35 * j)
            if rnd(i, j, 44) < 0.35 or (j == 2 and 190 < x < 236):
                continue
            w2 = s.win(x - 6, b - H - 1, x + 6, b + 1)
            X2, Y2 = s.grid(w2)
            f2 = np.clip((Y2 - b + H) / H, 0, 1)
            saw = np.mod(f2 * 4, 1.0)
            d = np.abs(X2 - x) - H * 0.30 * f2 * (0.5 + 0.5 * saw) - 0.3
            s.paint(w2, ramp(["#0e1a3c", "#1c2e5a", "#7a98cc", "#c4d8f4"], 0.13 * j + (saw < 0.35) * 0.62 * (X2 < x + 1) + 0.08), aa(d) * (Y2 < b) * (Y2 > b - H))
    for x, y, a, l_ in ((242, 133, 5.0, 1), (18, 133, 5.4, -1), (118, 135, 5.6, 1), (232, 139, 6.4, -2)):
        cottage(s, x, y, a, l_)
    church(s, 207, 140, 0.86)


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
    if wear != "blanket" and not lying:                                  # the harness: a girth, a pad on the back, a breast strap with bells, a trace to the one behind
        for a, b_ in (((-16.6, -24.6), (2.6, -25.0)), ((2.6, -25.0), (10.5, -21.0)), ((10.5, -21.0), (17.6, -23.6))):
            add(np.maximum(seg(u, v, a, b_) - 0.95, trunk), RED, tone=np.clip(0.66 - 0.10 * (v - (a[1] + b_[1]) / 2), 0, 1), outline=0.45)
        add(np.maximum(stroke_(u, v, [(2.0, -32), (3.0, -25), (2.4, -16)], 1.25), trunk - 0.4), RED, tone=np.clip(0.62 - 0.05 * (u - 2.4), 0, 1), outline=0.5)
        pad = blob(u, v, [(-2.6, -32.0), (2.2, -33.4), (7.0, -31.8), (6.2, -27.4), (-1.6, -27.6)], 4)
        add(pad, CRIM, r=2, bias=0.14, outline=0.6)
        add(np.abs(pad + 1.0) - 0.42, GOLD, tone=0.80 + 0 * u, outline=0)
        for bx, by in ((2.7, -24.6), (6.8, -21.6), (10.8, -19.8), (14.6, -21.2)):
            add(circle(u, v, (bx, by), 1.25), GOLD, r=1.2, bias=0.24, outline=0.45)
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


def sleigh(X, Y, loaded=True):
    """Old red paint on wood, gold scrolls, iron-shod runners, a sack that has burst with toys. (rgb, alpha), unlit."""
    x, y = SLEIGH
    u, v = X - x, Y - y
    lt = dict(light=(-0.55, -0.83))
    P = []

    def add(d, c, **k):
        P.append((d, c, {**lt, **k}))
    SACK = ["#1a1014", "#3c2a24", "#6c5038", "#a07c50", "#ccac78", "#ecd8a8"]
    sack = blob(u, v, [(2, -26), (-2, -42), (3, -58), (14, -66), (30, -66), (42, -56), (46, -40), (42, -26)])
    # what will not go in: a cane, a doll in a bonnet, a trumpet, a bear, a parcel
    add(np.where(v < -52, stroke_(u, v, [(4, -58), (-1.5, -73), (2.6, -80), (8.6, -78), (9, -73)], 1.8), 9), np.where((np.mod(u * 0.7 + v, 4.2) < 2.1)[..., None], ramp(RED, 0.66 - 0.04 * (u - 3)), ramp(WHITE, 0.88 - 0.04 * (u - 3))))
    add(box(u, v, 31, -80, 46, -58, 1), BLUE, tone=0.60 - 0.02 * (u - 38) - 0.012 * (v + 70) + 0.26 * (np.hypot(np.mod(u, 5) - 2.5, np.mod(v + 1, 5.4) - 2.7) < 0.9))
    add(np.maximum(np.abs(u - 38.5) - 1.6, box(u, v, 31, -80, 46, -58, 1)), GOLD, tone=0.76 + 0 * u, outline=0.3)
    for d, c, o in bow(u, v, (38.5, -81), 0.72, GOLD):
        P.append((d, c, {**o, **lt}))
    add(stroke_(u, v, [(28, -60), (30, -72), (32, -82)], 1.0, 1.1), GOLD, tone=0.78 - 0.1 * (u - 30), outline=0.6)
    add(blob(u, v, [(30.6, -81), (33.4, -81.6), (36.6, -88), (32.4, -90.4), (28.0, -87)], 4), GOLD, tone=np.clip(0.72 - 0.08 * (u - 32) - 0.4 * (np.hypot(u - 32.4, (v + 88) * 1.6) < 2.6), 0, 1))
    for e in (13.0, 22.6):
        add(circle(u, v, (e, -78), 2.9), HONEY, r=2.5)
        add(circle(u, v, (e, -77.8), 1.4), HONEY, tone=0.25 + 0 * u, outline=0)
    add(circle(u, v, (17.8, -72), 7.2), HONEY, r=7, bias=0.05)                                          # a teddy bear looks out
    add(ellipse(u, v, (17.0, -69.4), 3.4, 2.7), LINEN, r=3, bias=0.05, outline=0)
    for e in (14.6, 20.2):
        add(circle(u, v, (e, -73.6), 1.05), WOOD, tone=0 * u, outline=0)
        add(circle(u, v, (e - 0.4, -74.1), 0.45), WHITE, tone=1 + 0 * u, outline=0)
    add(ellipse(u, v, (17.0, -70.8), 1.4, 0.95), WOOD, tone=0 * u, outline=0)
    add(np.maximum(np.abs(v + 68.2 - 0.12 * (u - 17) ** 2 * -1) - 0.4, np.abs(u - 17) - 1.8), WOOD, tone=0 * u, outline=0)
    for d, c, o in bow(u, v, (17.6, -64.2), 0.62, RED):
        P.append((d, c, {**o, **lt}))
    # the sack: folds from the mouth, a patch with big stitches, a rope
    ang = np.arctan2(u - 20, v + 70)
    weave = 0.035 * np.where(np.mod(np.floor(u * 0.9) + np.floor(v * 0.8), 2) > 0, 1, -1)
    t = relief(sack, 14, (-0.55, -0.83)) * 0.95 + 0.04 + 0.13 * np.sin(ang * 17 + 0.6 * np.sin(v * 0.12)) * smooth(-26, -60, v) + weave
    add(sack, SACK, tone=np.clip(t, 0, 1))
    pt = blob(u, v, [(21, -46), (33, -48.4), (35.4, -36.6), (23, -34.4)], 3)
    pl = np.where(((np.mod(u - 0.2 * v, 5) < 1.4) | (np.mod(v + 0.2 * u, 5) < 1.4))[..., None], ramp(SHAWL, 0.70 + 0 * u), ramp(CRIM, 0.56 - 0.012 * (u - 28)))
    add(pt, pl, outline=0.5)
    st = np.abs(pt) - 0.55
    add(np.maximum(st, np.sin((u + v) * 1.7) * 2 - 0.3), LINEN, tone=0.85 + 0 * u, outline=0)
    rope = stroke_(u, v, [(2.6, -57.6), (12, -61.5), (24, -62.5), (34, -61), (42.6, -55.6)], 1.7)
    add(rope, GOLD, tone=np.clip(0.52 + 0.26 * np.sin((u + v) * 2.0), 0, 1), outline=0.7)
    add(stroke_(u, v, [(12, -61), (9, -55), (10.4, -49)], 1.0, 0.8), GOLD, tone=0.5 + 0.2 * np.sin(v * 2.4), outline=0.5)
    # the body: low curl in front (left), high curl behind (right)
    bodyd = blob(u, v, [(-38, -30), (-34, -36), (-29, -33), (-27, -25), (-14, -21), (4, -24), (22, -30), (36, -40), (44, -50), (52, -48), (50, -34), (44, -18), (34, -11), (6, -9), (-20, -10), (-33, -17)], 8)
    add(bodyd, RED, tone=np.clip(relief(bodyd, 9, (-0.55, -0.83)) * 0.90 + 0.05 + 0.14 * (noise(X, Y, (24, 1.6), 5) - 0.5), 0, 1))
    in_ = np.maximum(-stroke_(u, v, [(-28, -24), (-14, -20), (4, -23), (22, -29), (36, -39), (44, -49)], 3.6), bodyd)
    s2 = np.maximum(np.maximum(-in_ - 0.0, bodyd + 1.0), 0 * u - 9)                                       # the padded edge of the seat
    add(np.maximum(bodyd + 1.2, stroke_(u, v, [(-28, -24), (-14, -20), (4, -23), (22, -29), (36, -39), (44, -49)], 1.9)), SHAWL, tone=0.62 + 0.16 * np.sin(u * 1.5), outline=0.4)
    trim = np.abs(bodyd + 2.6) - 0.85
    add(np.maximum(trim, np.maximum(bodyd, -20.6 - 0.36 * np.maximum(u, 0) - v)), GOLD, tone=0.70 - 0.004 * (u + v), outline=0)
    for c, r0, tn in (((-17, -15.6), 4.4, 1), ((1, -15.6), 5.0, -1), ((22, -19), 6.4, 1)):                # scrolls
        q, th = np.hypot(u - c[0], v - c[1]), np.arctan2(v - c[1], (u - c[0]) * tn)
        sp = np.abs(np.mod(q - r0 * 0.36 * th / math.pi + 9, r0 * 0.72) - r0 * 0.36) - 0.55
        add(np.maximum(np.maximum(sp, q - r0), bodyd + 3.4), GOLD, tone=0.76 + 0 * u, outline=0)
    for cx, cy in ((37, -28), (38.6, -26.4), (35.6, -26)):                                              # a painted sprig of holly
        add(circle(u, v, (cx, cy), 1.0), WHITE, tone=0.7 + 0 * u, outline=0)
    run = stroke_(u, v, [(-46, -16), (-44, -7), (-36, -2), (-10, -1), (24, -1), (42, -2)], 1.8, 1.6)
    for a in (-22, 4, 28):
        add(union(taper(u, v, (a, -11), (a - 2, -2), 1.6, 1.4), ellipse(u, v, (a - 1, -6.4), 2.4, 1.2)), GOLD, r=2, bias=-0.06, outline=0.6)
    add(run, IRON, tone=np.clip(0.52 + 0.30 * (np.roll(run, 1, 0) < -1.0) - 0.004 * u, 0, 1), outline=0.7)
    add(np.abs(np.hypot(u + 42.5, v + 17) - 3.0) - 1.1, IRON, r=1.4, bias=0.2, outline=0.6)
    add(circle(u, v, (-39.6, -26), 2.1), GOLD, r=2, bias=0.12, outline=0.5)                              # its bell
    rgb, al = figure(P, X, Y, outline=0.9, line_=(0.09, 0.03, 0.08))
    for x0, x1, yy in ((-37, -29, -36), (43, 53, -50)):                                                 # snow on what stands in it
        d = blob(u, v, [(x0, yy + 1), (x0 + 1, yy - 2.6), ((x0 + x1) / 2, yy - 4), (x1 - 1, yy - 2.6), (x1, yy + 1), ((x0 + x1) / 2, yy + 0.6)])
        k = aa(d)[..., None]
        rgb = rgb * (1 - k) + ramp(FROST, 0.45 + 0.6 * relief(d, 3, (-0.4, -0.9))) * k
        al = np.maximum(al, k[..., 0])
    return rgb, al


HERD = [dict(name="gazer", x0=25, y0=174, z=1.10, coat=1, head=(-1, -3), tilt=-24, eyes="up", wear="collar", legs=(2.0, 0, 0, 0)),
        dict(name="lamps", x0=80, y0=170, z=1.08, coat=4, head=(0, -1), tilt=2, eyes="open", wear="lights"),
        dict(name="rudolph", x0=29, y0=205, z=1.12, coat=3, head=(1, 0), tilt=-6, eyes="open", nose=True, wear="scarf", antler=0.86, legs=(0, -1.0, 3.2, 0)),
        dict(name="sleepy", x0=94, y0=206, z=1.16, coat=2, head=(0, 7), tilt=16, eyes="shut", wear="blanket", lying=True, antler=0.9)]
TEAM = (0, 84, 320, 208)
CACHE = {}


def one_deer(X, Y, d):
    """A deer in its own small window, kept: a pose of the team changes one of them."""
    d = {a: b for a, b in d.items() if a != "name"}
    key = repr(sorted(d.items())) + repr(X.shape)
    if key not in CACHE:
        x, y = d["x0"], d["y0"]
        m = np.s_[max(0, int((y - 92 - Y[0, 0]) / 0.6)):int((y + 6 - Y[0, 0]) / 0.6), max(0, int((x - 50 - X[0, 0]) / 0.5)):int((x + 60 - X[0, 0]) / 0.5)]
        rgb, al, an, no = deer(X[m], Y[m], **d)
        CACHE[key] = (m, moonlit(rgb), al, an, no)
    return CACHE[key]


def team(X, Y, change=None, there=True):
    """The four of them and the sleigh. change: {name: what is otherwise}."""
    rgb, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)

    def over(m, c, a):
        k = a[..., None]
        rgb[m] = rgb[m] * (1 - k) + c * k
        al[m] = np.maximum(al[m], a)
    if there:
        if "sleigh" + repr(X.shape) not in CACHE:
            c, a = sleigh(X, Y)
            CACHE["sleigh" + repr(X.shape)] = (np.s_[:, :], moonlit(c), a)
        over(*CACHE["sleigh" + repr(X.shape)])
        for d in HERD:
            over(*one_deer(X, Y, {**d, **(change or {}).get(d["name"], {})})[:3])
    return rgb, al


def tracks(p):
    """What stays when they are gone: hollows where they stood and lay, hoof marks, the two grooves of the runners."""
    s = p.s
    for d in HERD:
        x, y = d["x0"], d["y0"]
        if d.get("lying"):
            snowprint(p, x + 2, y - 5, 30, 7.0, 0.62)
            continue
        for a, b in ((-15, 1.0), (-10, -1.0), (8, 1.0), (13, -1.0)):
            snowprint(p, x + a * d["z"], y + b, 3.4, 1.7, 0.75)
        snowprint(p, x - 1, y - 0.5, 19, 2.2, 0.28)
    rng = np.random.default_rng(4)
    for i in range(26):
        x = rng.uniform(6, 132)
        snowprint(p, x, rng.uniform(171, 206), 1.9, 1.1, 0.55)
    x, y = SLEIGH
    w = s.win(120, y - 14, 320, y + 6)
    X, Y = s.grid(w)
    for dy in (-1.0, -7.4):
        g = y + dy - 0.0011 * np.maximum(236 - X, 0) ** 2
        q = np.abs(Y - g) - 1.2
        fade = smooth(128, 196, X)
        s.shade(w, 0.68 * aa(q) * fade, (0.07, 0.10, 0.30))
        s.paint(w, ramp(FROST, 0.99), 0.7 * aa(np.abs(Y - g - 1.9) - 0.5) * fade)


def paint_roof(p):
    s = p.s
    w = s.win(0, 0, 320, 240)
    p.L[w] = 1.0
    sky(p)
    roof(p)
    tracks(p)
    chimney_top(p)
    w = s.win(*TEAM)
    X, Y = s.grid(w)
    team(X, Y)
    p.antlers = {d["name"]: one_deer(X, Y, d)[3:] for d in HERD}
    if "still" in PARTS:
        s.paint(w, *team(X, Y))
    roof_runs(p)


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
    far = cy + 7.5 - 4.5 * np.exp(-((X - cx - 13) / 10) ** 2) - 3.0 * np.exp(-((X - cx + 20) / 9) ** 2)               # the valley: a far hill, the woods on it, a near one
    sky = lerp(sky, ramp(FROST, np.clip(0.50 - 0.022 * (Y - far), 0, 1)), aa(far - Y))
    wood = far + 1.0 - 2.4 * np.abs(np.mod(X / 3.1, 1) - 0.5) * 2 - 1.2 * np.sin(X * 1.7)
    sky = np.where(((Y > wood) & (Y < far + 1.6) & (np.abs(X - cx - 13) > 3))[..., None], ramp(FROST, 0.20), sky)
    hill = cy + 14 + 2.6 * np.sin((X - cx) / 8.0 + 0.6)
    sky = lerp(sky, ramp(FROST, np.clip(0.94 - 0.030 * (Y - hill) - 0.012 * (X - cx), 0, 1)), aa(hill - Y))
    hx, hy = cx + 9.0, cy + 14.0                                         # and in it a house where they are still up
    sky = lerp(sky, ramp(FROST, 0.62), aa(poly(X, Y, [(hx - 9, hy + 11), (hx - 1, hy + 4), (hx + 1.6, hy + 4), (hx - 3, hy + 11)])))
    sky = lerp(sky, ramp(WOOD, 0.34 + 0.02 * (X - hx)), aa(box(X, Y, hx - 4.6, hy - 3, hx + 4.8, hy + 4, 0)))
    sky = lerp(sky, ramp(FROST, 0.97 - 0.03 * (X - hx)), aa(poly(X, Y, [(hx - 6.4, hy - 2), (hx, hy - 8.4), (hx + 6.6, hy - 2)])))
    sky = lerp(sky, ramp(WOOD, 0.25), aa(box(X, Y, hx + 2.4, hy - 10, hx + 4.4, hy - 5.6, 0)))
    sky = lerp(sky, ramp(FROST, 0.97), aa(box(X, Y, hx + 2.0, hy - 11, hx + 4.8, hy - 9.8, 0)))
    for wx in (hx - 3.0, hx + 1.0):
        sky = lerp(sky, rgb8("#ffd060"), aa(box(X, Y, wx, hy - 0.6, wx + 2.0, hy + 1.8, 0)))
    for x, h in ((cx - 18, 30), (cx - 10, 21), (cx + 20, 25)):          # firs with their snow
        b_ = cy + 19
        f = np.clip((Y - b_ + h) / h, 0, 1)
        saw = np.mod(f * 5, 1)
        d = np.abs(X - x) - h * 0.30 * f * (0.45 + 0.55 * saw)
        on = saw < 0.42 - 0.05 * (X - x) * (f + 0.3)                      # it lies on each bough, more on the side of the moon
        sky = np.where(((d < 0) & (Y > b_ - h) & (Y < b_))[..., None], np.where(on[..., None], ramp(FROST, 0.80), ramp(["#0a1c30", "#143c40", "#205848"], 0.35 + 0.5 * saw)), sky)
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
    """A copper lantern with horn panes, a bail to carry it by, a dent, its light through the pricked chimney."""
    s = p.s
    x, y = LANTERN
    w = s.win(x - 13, 314, x + 13, y + 22)
    X, Y = s.grid(w)
    sh = 0.60 - 0.045 * (X - x) - 0.004 * (X - x) ** 2
    gl = np.clip(1.06 - 0.060 * np.hypot(X - x, (Y - y - 2) * 0.8), 0, 1)
    P = [(np.maximum(np.abs(X - x) - 0.8, np.maximum(318 - Y, Y - y + 18)), IRON, dict(tone=0.5 + 0.3 * np.sin(Y * 2.0), outline=0.5)),
         (np.maximum(np.abs(ellipse(X, Y, (x, y - 8), 7.4, 9.0)) - 0.7, Y - y + 6), IRON, dict(tone=0.72 + 0 * X, outline=0.5)),
         (blob(X, Y, [(x - 3.4, y - 13.6), (x + 3.4, y - 13.6), (x + 4.4, y - 9), (x - 4.4, y - 9)], 3), COPPER, dict(tone=sh + 0.05)),
         (blob(X, Y, [(x - 4, y - 10.6), (x + 4, y - 10.6), (x + 9.4, y - 4.6), (x - 9.4, y - 4.6)], 4), COPPER, dict(tone=sh)),
         (blob(X, Y, [(x - 7.4, y - 5), (x + 7.4, y - 5), (x + 8.6, y + 3), (x + 7.4, y + 11), (x - 7.4, y + 11), (x - 8.6, y + 3)], 5), ["#8c4408", "#d88418", "#fcbc3c", "#ffe88c", "#fffce0"], dict(tone=gl, outline=0.8))]
    for a in (-1.6, 1.6):
        P.append((circle(X, Y, (x + a, y - 11.4), 0.6), GOLD, dict(tone=1 + 0 * X, outline=0)))
    P += [(np.maximum(np.abs(np.abs(X - x) - 3.9 - 0.03 * (Y - y)) - 0.6, np.abs(Y - y - 3) - 8), COPPER, dict(tone=0.26 + 0 * X, outline=0)), (box(X, Y, x - 1.5, y + 4.4, x + 1.5, y + 11), WHITE, dict(tone=0.92 + 0 * X, outline=0)),
          (box(X, Y, x - 9.4, y + 10.6, x + 9.4, y + 13.4, 1), COPPER, dict(tone=sh)), (box(X, Y, x - 7.8, y + 13, x + 7.8, y + 16.4, 1), COPPER, dict(tone=sh - 0.10))]
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    s.paint(w, rgb, al)
    w = s.win(x - 50, y - 44, x + 50, y + 60)
    X, Y = s.grid(w)
    s.glow(w, 0.42 * np.exp(-np.hypot(X - x, Y - y - 2) / 16), rgb8("#ffa840"))


def snowshoes(p, x, y):
    """A pair, crossed on a nail: bent ash, a web of gut, leather for the foot."""
    s = p.s
    for sg in (1, -1):
        w = s.win(x - 26, y - 34, x + 26, y + 36)
        X, Y = s.grid(w)
        U, V = F.turned(X, Y, (x, y), 24 * sg)
        d = blob(U, V, [(x - 8.4, y - 12), (x - 6.4, y - 24), (x, y - 28), (x + 6.4, y - 24), (x + 8.4, y - 12), (x + 6.6, y + 6), (x + 1.4, y + 29), (x - 1.4, y + 29), (x - 6.6, y + 6)])
        s.shade(w, 0.5 * np.clip(0.5 - np.roll(np.roll(d, 5, 0), 4, 1) / 3, 0, 1) * (np.roll(d, 5, 0) > -4))
        a, b = np.abs(np.mod(U + V, 5.0) - 2.5), np.abs(np.mod(U - V, 5.0) - 2.5)
        s.shade(w, 0.35 * aa(d + 1))
        p.put(w, ramp(LINEN, np.where(a < b, 0.62, 0.42)), aa(np.minimum(a, b) - 0.48) * aa(d + 1))
        rim = np.abs(d + 1.0) - 1.55
        p.put(w, (0.04, 0.015, 0.02), aa(rim - 0.7))
        p.put(w, ramp(HONEY, np.clip(0.44 + 0.55 * (relief(rim, 1.5, (0.6, -0.6)) - 0.5) + 0.10 * np.sin(V * 0.7), 0, 1)), aa(rim))
        for yy in (-11, 7):
            bar = np.maximum(np.abs(V - y - yy) - 1.3, d + 1)
            p.put(w, (0.04, 0.015, 0.02), aa(bar - 0.6))
            p.put(w, ramp(HONEY, 0.62 - 0.2 * (V - y - yy)), aa(bar))
        pad = box(U, V, x - 3.4, y - 5, x + 3.4, y + 3, 1)
        p.put(w, (0.04, 0.015, 0.02), aa(pad - 0.6))
        p.put(w, ramp(OLD, 0.5 - 0.05 * (U - x)), aa(pad))


def garlic(p, x, y):
    """A braid of garlic."""
    s = p.s
    p.drop((x - 9, y, x + 12, y + 36), lambda X, Y: ellipse(X, Y, (x, y + 18), 5, 15), 3, 3, 5, 0.5)
    w = s.win(x - 9, y - 4, x + 9, y + 38)
    X, Y = s.grid(w)
    P = [(stroke_(X, Y, [(x, y - 2), (x + 0.6, y + 14), (x, y + 32)], 1.5), LINEN, dict(tone=0.42 + 0.2 * np.sin(Y * 1.8)))]
    for i in range(5):
        for sg in (-1, 1):
            bx, by = x + sg * (3.3 - 0.25 * i), y + 6 + 5.6 * i + 1.6 * (sg > 0)
            d = blob(X, Y, [(bx - 0.6 * sg, by - 3.4), (bx + 2.2, by - 0.8), (bx + 2.6, by + 1.4), (bx, by + 2.8), (bx - 2.6, by + 1.4), (bx - 2.2, by - 0.8)], 4)
            P.append((d, WHITE, dict(tone=np.clip(relief(d, 3, (0.8, -0.4)) * 0.9 + 0.10 - 0.12 * (np.abs(np.mod(X - bx, 1.8) - 0.9) < 0.25), 0, 1), outline=0.6)))
    rgb, al = figure(P, X, Y, outline=0.6, line_=INKR)
    p.put(w, rgb * 1.25, al)


def oranges(p, x, y):
    """Slices of orange dried for the tree, on a red ribbon: rind, white of the peel, eight parts and a clove in the middle."""
    s = p.s
    w = s.win(x - 11, y - 9, x + 11, y + 48)
    X, Y = s.grid(w)
    P = [(np.maximum(np.abs(X - x) - 0.9, np.maximum(y - 2 - Y, Y - y - 42)), RED, dict(tone=0.62 + 0 * X, outline=0.5))]
    for sg in (-1, 1):                                                  # leaves of the bay behind each
        for dy in (14.5, 28.5):
            P.append((blob(X, Y, [(x, y + dy - 1.4), (x + sg * 4, y + dy - 2.8), (x + sg * 8.2, y + dy + 0.2), (x + sg * 4, y + dy + 1.4)], 4), FIR, dict(tone=np.clip(0.70 - 0.08 * sg + 0.2 * (np.abs(Y - y - dy + 0.5) < 0.5), 0, 1), outline=0.6)))
        P.append((blob(X, Y, [(x, y + 40), (x + sg * 2, y + 42), (x + sg * 3.6, y + 47), (x + sg * 1.4, y + 46)], 3), RED, dict(tone=0.55 + 0.1 * sg + 0 * X, outline=0.4)))
    P += bow(X, Y, (x, y - 3), 0.66)
    for i, dy in enumerate((7.2, 21.4, 35.4)):
        cx, cy, rr = math.floor(x) + 0.5, math.floor((y + dy) / 1.2) * 1.2 + 0.6, 6.7
        q, th = np.hypot(X - cx, Y - cy), np.arctan2(Y - cy, X - cx)
        e = np.abs(np.mod(th * 8 / TAU + 0.5, 1) - 0.5)
        e = 0.5 - e                        # 0.5: between two parts
        gap = (0.5 - e) * TAU / 8 * q                                    # how far it is to the skin between them
        lightly = 0.07 * ((X - cx) * -0.5 - (Y - cy) * 0.6) / rr
        pulp = ramp(["#7c2c08", "#b84c0c", "#dc6c14", "#f49028"], np.clip(0.55 + 2 * lightly + 0.10 * np.clip(gap - 0.6, 0, 1), 0, 1))
        peel = ramp(["#e0a050", "#fcd890", "#fff0c4"], np.clip(0.70 + 2 * lightly, 0, 1))
        rind = ramp(["#7c2c08", "#c04c0c", "#ec7c18"], np.clip(0.50 + 3 * lightly, 0, 1))
        c = np.where((np.where(np.abs(np.abs(X - cx) - np.abs(Y - cy)) < 2, gap < 0.40, gap < 0.56) & (q < 5))[..., None], peel, pulp)
        c = np.where((q > 4.7)[..., None], peel, c)
        c = np.where((q > 5.5)[..., None], rind, c)
        c = np.where((q < 1.0)[..., None], rgb8("#3c1408"), c)
        P.append((q - rr, c, dict(outline=0.8)))
    rgb, al = figure(P, X, Y, outline=0.65, line_=INKR)
    p.put(w, rgb * 1.02, al, 0.75)


TRUNK = (38, 416, 104, 456)


def trunk(p):
    """A sea chest that has been round the world and says so: hide on its lid, iron at its corners, his letters, labels."""
    s = p.s
    x0, y0, x1, y1 = TRUNK
    shadow_at(p, (x0 + x1) / 2, y1, 40, 6, 0.85)
    w = s.win(x0 - 8, y0 - 8, x1 + 8, y1 + 4)
    X, Y = s.grid(w)
    lid = np.maximum(box(X, Y, x0 - 1.5, y0 - 2, x1 + 1.5, y0 + 26, 11), Y - y0 - 14)
    bod = box(X, Y, x0, y0 + 13, x1, y1, 1)
    grain_ = noise(X, Y, (18, 1.3), 71) - 0.5
    t = 0.56 + 0.30 * grain_ - 0.010 * (Y - y0 - 14) - 0.34 * (np.mod(Y - y0 - 13, 10.0) < 0.9) + 0.12 * (np.abs(np.mod(Y - y0 - 13, 10.0) - 1.6) < 0.6)
    lt_ = 0.76 - 0.024 * (Y - y0) + 0.26 * (noise(X, Y, (16, 1.4), 72) - 0.5) - 0.30 * (np.mod(Y - y0 + 0.5, 5.2) < 0.8)
    P = [(bod, WOOD, dict(tone=np.clip(t, 0, 1))), (lid, WOOD, dict(tone=np.clip(lt_, 0, 1)))]
    IR = ["#120c10", "#3a2c2c", "#6c5448", "#a88868", "#e0c498"]
    for x in (x0 + 9, x1 - 9):
        q = np.maximum(np.abs(X - x) - 2.8, np.minimum(lid, bod) + 0.2)
        P.append((q, IR, dict(tone=np.clip(0.60 - 0.13 * np.abs(X - x) - 0.006 * (Y - y0) + 0.18 * (X < x - 1.4), 0, 1), outline=0.5)))
        for yy in np.arange(y0 + 2.4, y1, 6.6):
            P.append((circle(X, Y, (x, yy), 1.0), GOLD, dict(tone=0.86 - 0.2 * (Y - yy), outline=0.3)))
    P.append((np.maximum(np.abs(Y - y0 - 13.6) - 1.5, np.abs(X - (x0 + x1) / 2) - 34.4), IR, dict(tone=0.62 - 0.12 * (Y - y0 - 13.6), outline=0.4)))
    for cx, sx in ((x0, 1), (x1, -1)):                                  # corner irons
        q = np.maximum(bod + 0.2, np.minimum(sx * (X - cx) - 7, 99) + 0.8 * np.maximum(y1 - 8 - Y, -3))
        P.append((q, IR, dict(tone=0.48 - 0.03 * sx * (X - cx), outline=0.5)))
        P.append((circle(X, Y, (cx + sx * 2.6, y1 - 2.8), 0.9), GOLD, dict(tone=0.8 + 0 * X, outline=0)))
    cx = (x0 + x1) / 2
    P += [(blob(X, Y, [(cx - 5, y0 + 8.6), (cx + 5, y0 + 8.6), (cx + 4.4, y0 + 19), (cx, y0 + 22.4), (cx - 4.4, y0 + 19)], 4), GOLD, dict(r=2.4, bias=0.02, outline=0.7, light=(0.3, -0.9))),
          (np.minimum(circle(X, Y, (cx, y0 + 15.4), 1.3), box(X, Y, cx - 0.6, y0 + 15.4, cx + 0.6, y0 + 19)), WOOD, dict(tone=0 * X, outline=0))]
    # labels from a journey or two, one of them torn; a big one with his letters
    lb = np.maximum(poly(X, Y, [(52, y0 + 23), (64, y0 + 22), (64.6, y0 + 31), (52.8, y0 + 32)]), -circle(X, Y, (65, y0 + 31.6), 2.8))
    P += [(lb, LINEN, dict(tone=0.70 + 0 * X, outline=0.4)), (np.maximum(np.abs(Y - y0 - 25 + 0.08 * (X - 58)) - 0.8, lb + 1.4), BLUE, dict(tone=0.55 + 0 * X, outline=0)), (np.maximum(np.abs(Y - y0 - 28.6 + 0.08 * (X - 58)) - 0.8, lb + 1.4), RED, dict(tone=0.55 + 0 * X, outline=0)),
          (circle(X, Y, (85.5, y0 + 26.6), 4.6), CRIM, dict(tone=0.62 + 0 * X, outline=0.4)), (np.abs(circle(X, Y, (85.5, y0 + 26.6), 3.2)) - 0.4, GOLD, dict(tone=0.75 + 0 * X, outline=0)), (seg(X, Y, (82.6, y0 + 28), (88.4, y0 + 25.2)) - 0.7, LINEN, dict(tone=0.8 + 0 * X, outline=0))]
    P.append((letters(X, Y, cx - 3.4, y0 + 25.6, "SC"), GOLD, dict(tone=0.80 + 0 * X, outline=0.5)))
    rgb, al = figure(P, X, Y, outline=0.9, line_=INKR)
    p.put(w, rgb * 1.22, al)
    # a lace cloth lies on it
    hem = y0 + 5.6 + 1.5 * np.abs(np.sin((X - 42) * 0.52))
    c = np.maximum(np.maximum(np.abs(X - 71) - 28.5, y0 - 3.6 - Y), Y - hem)
    p.put(w, INKR, aa(c - 0.8))
    p.put(w, ramp(LINEN, 0.80 - 0.05 * (Y - y0) + 0.10 * np.sin((X - 42) * 1.04)), aa(c))
    p.put(w, ramp(WOOD, 0.35), aa(np.maximum(np.hypot(np.mod(X - 42 - 3, 6.04) - 3.02, Y - y0 - 3.6) - 0.8, c + 0.8)))


MICEY = TRUNK[1] - 2.0


def mouse_tree(p):
    """A sprig in a thimble, dressed with what mice find: berries, a button, a crumb of tinsel."""
    s = p.s
    cx, foot, tip = 72.0, MICEY - 5, MICEY - 40
    p.solid((cx - 6, foot - 2, cx + 6, foot + 7), lambda X, Y: poly(X, Y, [(cx - 3.6, foot - 0.5), (cx + 3.6, foot - 0.5), (cx + 4.6, foot + 5.5), (cx - 4.6, foot + 5.5)]), GOLD, r=3, bias=0.0)
    L, tips = boughs(cx, foot + 2, tip, 13.5, 3, tiers=7, fat=0.62)
    strokes(p, (cx - 18, tip - 4, cx + 18, foot + 6), L, FIR, lit=1.25)
    for x, y, c in ((-5, 10, RED), (4, 15, GOLD), (-3, 20, BLUE), (7, 25, RED), (-8, 26, GOLD), (1, 28, RED)):
        orn(p, "ball", cx + x, tip + y, 0.42, c, 0, 0.5)
    w = s.win(cx - 7, tip - 7, cx + 7, tip + 6)
    X, Y = s.grid(w)
    d, _, _ = star(X, Y, (cx, tip - 0.5), 5.0)
    s.paint(w, rgb8("#7a3c08"), aa(d - 0.8))
    s.paint(w, ramp(GOLD, 0.85), aa(d))


BEDBOX = (208.0, 288.0, 402.0, 456.0)
ELF = (240, 380, 290, 432)


def patches(u, v, t, pal=(RED, LINEN, SHAWL, GOLD, BLUE), c=11.4):
    """Pinwheels: a cream half, a coloured half; some of the cloths have dots, some are checked."""
    i, j = np.floor(u / c), np.floor(v / c)
    fu, fv = u / c - i, v / c - j
    odd = (i + j) % 2 > 0
    fd = np.where(odd, 1 - fu, fu)
    kk = np.where(fd + fv > 1, 1, np.array([0, 2, 4, 3])[((np.floor(i / 2) + 2 * np.floor(j / 2)) % 4).astype(int)])
    dots = np.hypot(np.mod(u, 3.8) - 1.9, np.mod(v, 3.8) - 1.9) < 0.85
    chk = np.mod(np.floor(u / 1.9) + np.floor(v / 1.9), 2) > 0
    rgb = np.zeros(u.shape + (3,), np.float32)
    for n, col in enumerate(pal):
        rgb = np.where((kk == n)[..., None], ramp(col, t + (0.20 * dots if n in (0, 4) else 0.12 * chk if n == 2 else 0) - 0.06 * (n == 1)), rgb)
    seam = np.minimum(np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)), np.abs(fd + fv - 1) * 0.7) * c
    return rgb * (1 - 0.30 * (seam < 0.6))[..., None]


def bed(p):
    """The apprentice's bed under the round window: he has worked all the year, and sleeps through the great night."""
    s = p.s
    x0, x1, y0, y1 = BEDBOX
    shadow_at(p, 250, 460, 52, 5.5, 0.85)
    # headboard, footboard: carved, a heart sawn through
    for x, top, wd, k in ((x1 - 6, 386, 4.2, 1.0), (x0 + 3, 410, 3.6, 1.1)):
        p.solid((x - 9, top - 8, x + 9, 466), lambda X, Y: union(taper(X, Y, (x, top), (x, 462), wd, wd + 0.4), circle(X, Y, (x, top - 3), wd + 1.0)), HONEY, r=3.4, light=(-0.7, -0.6), bias=0.0)
    w = s.win(x0 - 2, 396, x1 + 2, 466)
    X, Y = s.grid(w)
    lt = dict(light=(-0.4, -0.9))
    # the bolster, the sheet, the mound of him under the quilt
    P = [(box(X, Y, x0 + 4, 440, x1 - 6, 452, 1), WOOD, dict(tone=0.52 + 0.14 * (noise(X, Y, (22, 1.6), 5) - 0.5), **lt)),
         (box(X, Y, x0 + 4, 428, x1 - 6, 441, 2), LINEN, dict(tone=0.60 + 0.10 * np.sin(X * 0.5), **lt)),
         (blob(X, Y, [(250, 424), (252, 412), (264, 408), (279, 410), (283, 420), (278, 429), (258, 430)]), WHITE, dict(r=7, bias=0.02, **lt))]
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    p.put(w, rgb * 1.35, al)
    top = [(x0 + 5, 421), (x0 + 10, 410), (222, 407), (232, 412), (243, 408), (254, 409), (260, 414), (262, 424), (263, 440), (262, 449), (240, 452), (x0 + 6, 451)]
    d = blob(X, Y, top, 6)
    hang = 2.0 * np.sin((X - x0) / 5.6) * smooth(436, 450, Y)
    d = np.where(Y > 440, np.maximum(np.maximum(x0 + 5 - X, X - 262.5), Y - 451 - hang), d)
    h = 0.62 + 0.42 * (relief(d, 9, (-0.35, -0.94)) - 0.5) * (Y < 436) + 0.14 * np.sin((X - x0) / 5.6 + 0.8) * smooth(428, 440, Y) - 0.10 * smooth(436, 452, Y)
    u, v = X - x0 - 3 + 1.6 * np.sin(Y / 7.0), Y - 404 + 1.4 * np.sin(X / 9.0)
    q = patches(u, v, h)
    q = np.where((d > -2.4)[..., None], ramp(CRIM, h), q)
    p.put(w, INKR, aa(d - 0.9))
    p.put(w, q * 1.45, aa(d))
    # turned down at the top, a stripe of sheet
    fold = stroke_(X, Y, [(257, 411), (263, 419), (264.5, 430), (264, 441)], 2.8, 2.4)
    p.put(w, INKR, aa(fold - 0.8))
    p.put(w, ramp(WHITE, 0.62 + 0.5 * (relief(fold, 2.8, (-0.5, -0.8)) - 0.5)) * 1.3, aa(fold))
    # his feet have come out at the bottom: striped socks, one with a hole
    P = []
    for fx, fy, t_ in ((214.5, 408, -14), (222.5, 406.5, 8)):
        U, V = F.turned(X, Y, (fx, fy + 6), t_)
        ft = blob(U, V, [(fx - 3.4, fy + 5), (fx - 3.8, fy - 2), (fx - 1.4, fy - 6.4), (fx + 2.6, fy - 5.6), (fx + 3.6, fy - 0.6), (fx + 3.0, fy + 5)], 5)
        P.append((ft, np.where((np.mod(V, 3.8) < 1.9)[..., None], ramp(SHAWL, 0.72 - 0.04 * (U - fx)), ramp(WHITE, 0.82 - 0.04 * (U - fx))), {}))
        P.append((blob(U, V, [(fx - 2.6, fy - 3), (fx - 1.4, fy - 6.2), (fx + 2.4, fy - 5.4), (fx + 3.0, fy - 2.4)], 4), RED, dict(r=2, bias=0.05, outline=0.3)))
    P.append((circle(X, Y, (223.6, 402.0), 1.2), SKIN, dict(tone=0.6 + 0 * X, outline=0.4)))
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR)
    p.put(w, rgb * 1.35, al)
    # on the floor: his shoes with their bells, a book fallen open
    w = s.win(222, 446, 282, 468)
    X, Y = s.grid(w)
    P = []
    for fx in (232.0, 243.0):
        P.append((blob(X, Y, [(fx + 4, 455), (fx + 4.6, 461), (fx - 4, 462), (fx - 7.4, 460), (fx - 9.4, 455.6), (fx - 8.2, 455.4), (fx - 5.6, 458), (fx - 1, 456.6), (fx, 454.6)], 5), SHAWL, dict(r=2.4, bias=0.10, **lt)))
        P.append((circle(X, Y, (fx - 9.0, 454.8), 1.4), GOLD, dict(r=1.4, bias=0.2, outline=0.4, **lt)))
        P.append((ellipse(X, Y, (fx + 2.2, 455), 2.6, 1.2), RED, dict(tone=0.6 + 0 * X, outline=0.4)))
    P += [(poly(X, Y, [(254, 460), (262, 457.6), (271, 460), (272, 463.6), (262.6, 461.6), (253, 464)]), CRIM, dict(tone=0.45 + 0 * X)), (poly(X, Y, [(255, 459), (262.4, 456.6), (270.4, 459), (271, 462), (262.6, 460), (254.4, 462.6)]), LINEN, dict(tone=np.where(np.mod(Y + 0.3 * np.abs(X - 262), 1.8) < 0.6, 0.45, 0.85), outline=0.4))]
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR)
    p.put(w, rgb * 1.5, al)


def elf(X, Y, breath=0.0, stir=0.0, snore=0):
    """The sleeper: his nightcap goes up and down with his breath. stir: he turns his nose to the wall for a moment."""
    x, y = 268.0 + 1.0 * stir, 411.0 - 0.6 * breath
    x, y = round(x), round(y / 1.2) * 1.2
    u, v = X - x, Y - y
    P = []
    lt = dict(light=(-0.8, -0.5))

    def add(d, c, **k):
        P.append((d, c, {**lt, **k}))
    add(blob(u, v, [(7, -4), (13.5, -9.5), (15.4, -8.6), (11, 0.6)], 4), SKIN, r=2.4, bias=-0.06)              # an ear for listening to toys
    hd = blob(u, v, [(-9, -1), (-7.6, -7), (0, -9.6), (7.4, -7), (9, 0), (7, 6.6), (0, 9), (-6.6, 6.4)], 6)
    add(hd, SKIN, r=8, bias=0.08)
    for cx in (-5.0, 3.6):
        P.append((np.maximum(np.hypot(u - cx, (v - 3.4) * 1.1) - 2.2, hd), ["#d86848", "#f08060"], dict(tone=0.6 + 0 * u, outline=0)))
    add(ellipse(u, v, (-2.2, 1.8), 2.4, 2.0), ["#a84c30", "#e07850", "#ffa880", "#ffd8b8"], r=2, bias=0.15, outline=0.35, line=(0.45, 0.14, 0.10))
    for ex in (-5.6, 1.8):
        add(np.maximum(np.abs(v + 0.6 + 0.16 * (u - ex) ** 2 - 1.0) - 0.55, np.abs(u - ex) - 2.5), WOOD, tone=0 * u, outline=0)
        add(np.maximum(np.abs(v + 4.6 - 0.08 * (u - ex) ** 2) - 0.6, np.abs(u - ex) - 2.0), HONEY, tone=0.42 + 0 * u, outline=0)
    add(ellipse(u, v, (-2.6, 5.8), 1.5 + 0.7 * breath, 0.9 + 0.8 * breath), RED, tone=0.05 + 0 * u, outline=0)
    # the nightcap: striped, its tail over the pillow, a bobble
    tx, ty = 14.0 - 1.0 * breath, 8.0 - 2.2 * breath
    cap = blob(u, v, [(-9.4, -4.6), (-6, -12.6), (1.6, -15.6 - breath), (9, -12.4 - breath), (14, -5 - 1.4 * breath), (tx + 1.8, ty), (tx - 1.4, ty), (9.6, -2), (8.4, -5.6), (0, -8.0)], 6)
    t = relief(cap, 6, (-0.7, -0.7)) * 0.8 + 0.14
    P.append((cap, np.where((np.mod(np.hypot(u + 3, v + 2) - 1.0, 5.4) < 2.7)[..., None], ramp(SHAWL, t), ramp(WHITE, t)), {}))
    add(circle(u, v, (tx + 0.2, ty + 1.8), 2.7), RED, r=2.7, bias=0.12)
    add(blob(u, v, [(-10.4, -4), (-7, -9), (0, -10.8), (7.4, -8.6), (10, -4), (8.6, -2.4), (5, -5.8), (0, -7.4), (-6, -5.8), (-9.2, -2.2)], 5), WHITE, r=2.2, bias=0.06)
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, tones=6)
    return np.clip(rgb * np.array([0.98, 0.90, 0.88], np.float32), 0, 1), al


def coat_on_peg(p, x, y):
    """The apprentice's green coat, a pocket with a rule in it, his hat on the same peg."""
    s = p.s
    p.drop((x - 14, y - 4, x + 16, y + 50), lambda X, Y: ellipse(X, Y, (x, y + 24), 9, 20), 3, 3, 7, 0.6)
    w = s.win(x - 14, y - 6, x + 14, y + 50)
    X, Y = s.grid(w)
    u, v = X - x, Y - y
    lt = dict(light=(-0.8, -0.3))
    fold = 0.10 * np.sin(u * 1.1 + v * 0.05)
    c = blob(u, v, [(-3, 6), (3, 6), (7.4, 11), (8.8, 26), (10.0, 40), (0, 42), (-10.0, 40), (-8.8, 26), (-7.4, 11)], 6)
    P = [(c, SHAWL, dict(tone=relief(c, 7, (-0.8, -0.3)) * 0.8 + 0.12 + fold)), (np.maximum(np.abs(u - 0.4) - 0.45, np.maximum(c + 1, 9 - v)), SHAWL, dict(tone=0.05 + 0 * u, outline=0))]
    for sg in (-1, 1):
        a = blob(u, v, [(sg * 6, 10), (sg * 9.4, 14), (sg * 10.8, 27), (sg * 9.6, 32), (sg * 6.8, 31), (sg * 6.4, 20)], 5)
        P += [(a, SHAWL, dict(tone=relief(a, 4, (-0.8, -0.3)) * 0.8 + 0.10)), (box(u, v, sg * 8.6 - 2.6, 29.6, sg * 8.6 + 2.6, 33.4, 1), LINEN, dict(r=2, bias=0.05, **lt))]
    P.append((np.maximum(np.abs(v - 38.8) - 1.8, c - 0.6), LINEN, dict(tone=0.66 + fold, outline=0.5)))
    for b in (14, 20, 26):
        P.append((circle(u, v, (-1.6, b), 0.95), GOLD, dict(tone=0.8 + 0 * u, outline=0.3)))
    P += [(box(u, v, 2.6, 25, 7.0, 31.5, 0.6), SHAWL, dict(tone=0.36 + 0 * u, outline=0.4)), (box(u, v, 4.0, 19.6, 5.6, 25.6), HONEY, dict(tone=0.72 + 0 * u, outline=0.4))]
    P += [(blob(u, v, [(-6.6, 5.6), (-5.0, -1.4), (1, -4.4), (7, -0.6), (10.6, 6.6), (12.0, 13), (9.8, 12.6), (6.6, 6.6)], 5), RED, dict(r=4, bias=0.05, **lt)), (circle(u, v, (11.0, 14.2), 1.9), GOLD, dict(r=1.9, bias=0.15, **lt)), (box(u, v, -7.2, 3.8, 7.2, 7.4, 1.6), WHITE, dict(r=2, bias=0.05, **lt))]
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR)
    p.put(w, rgb * 1.4, al)


def skis(p):
    """His, red, an S on it; hers, pine, a star. Oiled wood, worn bare at the tips and where the boots stand; a strap and its buckle."""
    s = p.s
    for x, y0, lean, own in ((51.0, 326, 4.0, "S"), (60.5, 332, 3.0, "star")):
        P = [(x + lean, y0 + 9), (x + lean * 0.6, 380), (x, 446)]
        w = s.win(x - 8, y0 - 6, x + 16, 448)
        X, Y = s.grid(w)
        mid = x + lean * (1 - np.clip((Y - y0 - 9) / (446 - y0 - 9), 0, 1))         # the middle of it, line by line
        tip = np.clip((y0 + 12 - Y) / 14.0, 0, 1)                      # the shovel: wider, then a point, bent to the wall
        half = 2.9 + 0.7 * smooth(0, 0.35, tip) - 3.4 * smooth(0.45, 1.0, tip)
        d = np.maximum(np.abs(X - mid) - half, y0 - 2 - Y)
        s.shade(w, 0.5 * np.clip(0.5 - np.maximum(np.abs(X - mid - 3) - half, y0 - Y) / 3, 0, 1), (0.05, 0.015, 0.03))
        u = (X - mid) / 2.9
        grain = noise(X * 1.0, Y, (1.3, 17), 5 + int(x))
        t = 0.52 + 0.24 * u + 0.20 * (grain - 0.5) - 0.22 * (np.abs(u - 0.02) < 0.22)
        body_ = ramp(RED if own == "S" else HONEY, np.clip(t, 0, 1))
        bare = ramp(HONEY, np.clip(0.74 + 0.2 * u + 0.3 * (grain - 0.5), 0, 1))
        wear = smooth(0.30, 0.42, tip + 0.10 * (grain - 0.5))
        rgb = lerp(body_, bare if own == "S" else ramp(RED, np.clip(0.62 + 0.25 * u, 0, 1)), wear)
        band = np.abs(Y - y0 - 18) < 0.8                                 # a painted ring under the shovel
        rgb = np.where(band[..., None], ramp(LINEN if own == "S" else SHAWL, 0.75 + 0.15 * u), rgb)
        p.put(w, INK, aa(d - 0.85))
        p.put(w, rgb * 1.12, aa(d))
        gx, gy = round(x + lean * 0.75), y0 + 24.0
        if own == "S":
            for j, row in enumerate(LETTERS["S"]):
                for i, c in enumerate(row):
                    if c == "1":
                        p.put(w, ramp(LINEN, 0.95), (np.floor(X) == gx - 1 + i) & (np.floor(Y / 1.2) == math.floor(gy / 1.2) + j))
        else:
            p.put(w, ramp(RED, 0.55), aa(star(X, Y, (gx + 0.5, gy + 3), 2.7)[0]))
        by = 372 if own == "S" else 368                                 # the binding: a toe plate, a strap, a brass buckle
        q = np.maximum(np.abs(X - mid) - 4.0, np.abs(Y - by - 0.12 * (X - mid)) - 2.6)
        p.put(w, INK, aa(q - 0.8))
        p.put(w, ramp(OLD, np.clip(0.44 + 0.07 * (X - mid) - 0.10 * (Y - by), 0, 1)) * 1.1, aa(q))
        p.put(w, ramp(GOLD, 0.86), aa(np.abs(np.maximum(np.abs(X - mid - 1.2) - 1.3, np.abs(Y - by) - 1.5)) - 0.5))




# ---------------------------------------------------------------------------- those who live up there --
OWL = (246.0, 309.0)                            # where its feet are, on the pole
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
        up = {"high": -1.6, "level": 0.0, "low": 1.4, "gift": 0.0}[at]
        dx = {"high": 0.8, "level": 0.0, "low": -0.6, "gift": 0.0}[at]
        mouse(P, X, Y, 47, y, 1.0, -1, GREY, (dx, up), "vest", arms="point" if at != "low" else "down", ear=-0.4)
        mouse(P, X, Y, 97, y, 0.96, -1, TAN, (dx, up), "apron", arms="up" if at in ("level", "gift") else "down", ear=-0.4)
        mouse(P, X, Y, 60, y + 3, 0.68, -1, TAN, (dx, up), "scarf", arms="up", hop=2.2 * (k == 1))
        mouse(P, X, Y, 84, y + 3, 0.68, -1, GREY, (dx, up), "scarf", arms="up", hop=2.2 * (k == 0))
    if at == "gift":                                                    # a crumb of cheese with a ribbon on it, for the road
        gx, gy = 109.0, y - 17.0
        P += [(poly(X, Y, [(gx - 5, gy + 3), (gx + 5, gy + 3), (gx + 5, gy - 1), (gx - 4, gy - 4)]), ["#8c5410", "#dc9c24", "#fcd050", "#fff0a0"], dict(tone=0.66 - 0.05 * (Y - gy))), (circle(X, Y, (gx + 1.6, gy + 0.8), 0.9), GOLD, dict(tone=0.25 + 0 * X, outline=0)),
              (np.maximum(np.abs(X - gx + 1) - 0.8, np.abs(Y - gy) - 3.4), RED, dict(tone=0.62 + 0 * X, outline=0.3)), (union(ellipse(X, Y, (gx - 3, gy - 4.6), 2.0, 1.3), ellipse(X, Y, (gx + 1, gy - 4.6), 2.0, 1.3)), RED, dict(tone=0.7 + 0 * X, outline=0.4))]
    rgb, al = figure(P, X, Y, outline=0.7, line_=INKR, tones=5)
    return np.clip(rgb * np.array([1.12, 0.98, 0.82], np.float32), 0, 1), al


def paint_loft(p):
    s = p.s
    w = s.win(0, 238, 320, 482)
    X, Y = s.grid(w)
    p.L[w] = loft_light(X, Y)
    loft_shell(p)
    round_window(p)
    coat_on_peg(p, 218, 330)
    skis(p)
    snowshoes(p, 96, 372)
    loft_chimney(p)
    beams(p)
    garlic(p, 46, 318)
    oranges(p, 109, 318)
    lantern(p)
    bed(p)
    trunk(p)
    mouse_tree(p)
    loft_runs(p)


def woodpile(p):
    """For the night: pine with its orange heart, white birch, one split log; moss, a mouse's hole at the bottom."""
    s = p.s
    rows = [(656, (231, 243.5, 256)), (645, (237.5, 250)), (634.5, (231.5, 243.5, 255)), (623.5, (237.5, 249)), (613.5, (232, 243))]
    w = s.win(212, 594, 284, 674)
    X, Y = s.grid(w)
    s.shade(w, 0.62 * np.clip(1.15 - poly(X, Y, [(228, 660), (228, 612), (240, 608), (254, 620), (264, 660)]) / 9, 0, 1) * (X > 224))
    for y, xs in rows:
        for x in xs:
            w = s.win(x - 9, y - 9, x + 9, y + 9)
            X, Y = s.grid(w)
            k = rnd(x, y, 5)
            r0 = 5.7 + 0.8 * rnd(x, y)
            s.paint(w, (0.05, 0.015, 0.02), aa(circle(X, Y, (x, y), r0 + 0.9)))
            rgb, a = endgrain(X, Y, (x, y), r0, int(x + y), cols=HONEY if k > 0.36 else LINEN, bark=False)
            q, th = np.hypot(X - x, Y - y), np.arctan2(Y - y, X - x)
            up = -(X - x) * 0.45 - (Y - y) * 0.75
            if k > 0.36:                                                # pine: thick flaky bark
                b = ramp(OLD, np.clip(0.42 + 0.05 * up + 0.22 * (noise(th * 9, q, (2.4, 9), int(x)) - 0.5), 0, 1))
                rgb = np.where((q > r0 - 1.5)[..., None], b, rgb)
            else:                                                       # birch: a white rind with black ticks
                b = ramp(WHITE, np.clip(0.52 + 0.06 * up, 0, 1))
                b = np.where((np.mod(th * 5 + k * 9, 1.7) < 0.32)[..., None], rgb8("#3c2c30"), b)
                rgb = np.where((q > r0 - 1.3)[..., None], b, rgb * np.array([0.92, 0.84, 0.76], np.float32))
            p.put(w, rgb * (1.02 - 0.011 * (x - 231)), a)
    for x, y in ((236, 606.5), (246, 607), (229.5, 607.5)):             # moss on the top ones
        p.solid((x - 6, y - 3, x + 6, y + 4), lambda X, Y: blob(X, Y, [(x - 4, y + 1), (x - 2, y - 1.4), (x + 2, y - 1.2), (x + 4, y + 1), (x, y + 2)], 3), SHAWL, r=2, bias=0.05, outline=0.4)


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


SMOKEN = 23


def roof_runs(p):
    s = p.s

    def smoke(X, Y, k):
        """Balls of smoke that swell as they climb, one to the left, one to the right, and overlap: what one sees is the round of
        each against the next, lit by the moon on its left; no line goes across. In 8 frames each takes the place of the next but one."""
        way = lambda h: FC + 1 + 0.10 * h + 0.0048 * h * h + 3.4 * np.sin(h / 19.0)  # noqa: E731
        H = CAPY - 3 - Y
        z, nx, ny = np.full(X.shape, -1.0, np.float32), np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32)
        for i in range(-3, 14):
            h = 30.0 * (math.exp((i + k / 4.0) / 5.2) - 1)
            if h > 125:
                continue
            R = (5.4 + 0.140 * h) * min(1.0, 0.62 + 0.05 * max(h, 0)) * (1 - 0.55 * float(smooth(74, 122, h)))
            x = way(h) + (0.30 if i % 2 else -0.30) * R
            a, b = (X - x) / R, (h - H) / R
            q = np.sqrt(np.maximum(1 - a * a - b * b, 0)) * R + 0.10 * R * (1 if i % 2 else 0)
            on = (a * a + b * b < 1) & (q > z)
            z, nx, ny = np.where(on, q, z), np.where(on, a, nx), np.where(on, b, ny)
        t = 0.60 - 0.42 * nx - 0.30 * ny - 0.16 * smooth(50, 100, H)
        return np.where((z > 0) & (H > 1), np.clip(t, 0.12, 1.0), -1.0).astype(np.float32)

    frames = {}

    def drawn(X, Y, k):
        """A place that is smoke most of the time is smoke always, its darkest when no ball is there: so the sky is in no story."""
        key = X.shape
        if key not in frames:
            q = np.stack([smoke(X, Y, i) for i in range(8)])
            some = (q > 0).mean(0) >= 0.5
            q = np.where(q > 0, q, 0.05)
            q = q * 0.60 + 0.20 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))       # softly from one to the next
            frames[key] = (q, some)
        q, some = frames[key]
        return ramp(["#36447e", "#4d5b98", "#6b7ab0", "#8b99c6", "#aab6da"], np.floor(q[k] * 7.99) / 7), 1.0 * some
    s.animate("smoke", s.win(130, 0, 250, 92), drawn, 8, SMOKEN, 170, zone="top")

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
    # the northern lights: a curtain in folds. A pixel's story is where along the folds it hangs (one of 10) and how
    # high in the curtain (one of 4): the light walks along the folds, and never comes back the same way

    def aurora(X, Y, k):
        c = np.floor(X)
        r = np.floor(Y / 1.2)
        by = F.BAYER4[r.astype(int) % 4, c.astype(int) % 4] - 0.5           # the borders between the stories are dithered: soft light, no more colours
        bx = F.BAYER4[c.astype(int) % 4, (r.astype(int) + 2) % 4] - 0.5
        fold = 30 * np.sin(c / 47.0 + 0.4) + 13 * np.sin(c / 19.0 + 1.0)
        rgb, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        top = 0.80 + 0.22 * np.sin(c / 11.0) + 0.13 * np.sin(c / 4.1) + 0.10 * np.where(np.mod(c, 9) < 2, 1, 0)      # rays stand up out of it
        for base, h, far_, ph0 in ((54 + 0.36 * fold + 0.05 * c, 50.0, 0.60, 3.0), (92 + 0.24 * fold - 0.06 * c, 56.0, 1.0, 0.0)):
            f = (base - Y) / (h * top)
            u = np.mod(np.floor(np.mod(c / 62.0 + 0.16 * np.sin(c / 23.0) + ph0 / 10, 1.0) * 10 + 0.95 * bx), 10)
            b = np.array([0.40, 0.5, 0.72, 0.95, 1.0, 0.86, 0.64, 0.48, 0.56, 0.50])[np.mod(u - k, 10).astype(int)]
            g = f + 0.20 * by * (0.35 + f)
            lev = np.digitize(g, [0.0, 0.09, 0.30, 0.58, 0.95])           # 1: the bright hem ... 4: where it goes out
            tone = np.array([0, 0.60, 1.0, 0.70, 0.46, 0])[lev] * b * far_
            col = np.stack([rgb8(q) for q in ("#000000", "#7cf0c0", "#4cf094", "#30b8a8", "#7068d0", "#000000")])[lev]
            a = np.where((lev > 0) & (lev < 5), tone * 0.80, 0)
            a = np.where((lev == 4) & (by + 0.5 > 1.25 - 1.0 * np.clip((0.95 - f) / 0.37, 0, 1)), 0, a)                  # its top thins out
            new = a > al
            rgb, al = np.where(new[..., None], col, rgb), np.maximum(al, a)
        return rgb, np.where(bx + 0.5 < smooth(92, 128, X), al, 0)
    blue = F.Scene.down(s.rgb)
    s.animate("aurora", s.win(90, 0, 320, 108), aurora, 10, 32, 260, zone="top", free=(blue[..., 2] > blue[..., 0] * 1.5))
    m = np.zeros((s.h, 320), bool)
    m[:118] = True
    s.snow("far", m, layers=((26, 1, 1.5, 0.75),), n=8, ms=100, zone="top", backs=2, seed=11, slant=0.12, tol=0.022)
    s.snow("near", m, layers=((12, 2, 3.0, 1.0),), n=8, ms=80, zone="top", backs=1, seed=12, slant=0.22, tol=0.022)


CATS = [dict(hang=0.0), dict(hang=0.0, breath=0.8), dict(hang=2.6), dict(hang=-2.4), dict(hang=0.0, ear=1.4), dict(hang=0.0, up=0.55, eyes="open", look=(-0.6, 0.6)), dict(hang=2.6, up=0.55, eyes="open", look=(-0.9, 0.7)), dict(hang=0.0, up=0.55, eyes="shut")]
SHELF = (3.0, -157.4)                           # from where she is drawn to where she lies: the mantel


def cat_on_shelf(X, Y, k):
    """She lies along the mantel among the candles, her tail over the edge. The last pose: she has gone."""
    if k >= len(CATS):
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    rgb, a = cat(X - SHELF[0], Y - SHELF[1], **CATS[k])
    return np.clip(rgb * np.array([1.22, 1.02, 0.86], np.float32), 0, 1), a


UPS = [None, dict(y=500, p=dict(cast.SANTA["stand"], scarf=1, face=dict(eyes="up", mouth="o", brow=0.8, flop=0.0))), dict(y=462, p=dict(cast.SANTA["stand"], scarf=1, face=dict(eyes="us", mouth="smile", brow=0.5))),
       dict(y=462, p=dict(cast.SANTA["stand"], scarf=1, face=dict(eyes="happy", mouth="open", brow=0.6)))]


def flue_scene(X, Y, k):
    """Up he comes: his hat, himself (he stops, and looks out at the mice), his boots."""
    if not UPS[k]:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    return cast.santa_claus(X, Y, UPS[k]["p"], (FC - 1, UPS[k]["y"]), 0.80, False, [((160, 470, 60), np.array([1.0, 0.66, 0.36]) * 2.4, 160.0, 0.3), ((-0.8, -0.3, 0.7), np.array([1.05, 0.80, 0.55]), None, 0.3)], (0.34, 0.24, 0.24))


ROOFZ = 0.62
STANDS = (178.0, 207.0)                         # between the chimney and the sleigh; his mitten then lands on the sleeper's neck
RIM = (FC + 2, CAPY + 46)


def outside(X, Y, pose, at, z=ROOFZ, flip=False):
    return cast.outdoors(X, Y, dict(cast.SANTA[pose]), at, z, flip)


def out_of_chimney(X, Y, laugh=False):
    """He has come up as far as his belt, and rests a moment on the rim."""
    rgb, al = outside(X, Y, "rooflaugh" if laugh else "roof", RIM)
    rim = CAPY + 3.2 * np.sqrt(np.clip(1 - ((X - FC) / 22) ** 2, 0, 1)) - 0.5
    return rgb, al * np.where(np.abs(X - FC) < 22, aa(Y - rim), aa(Y - CAPY + 6))


TEAMS = [dict(), dict(rudolph=dict(eyes="shut")), dict(rudolph=dict(ear=1.0)), dict(gazer=dict(eyes="shut")), dict(gazer=dict(ear=1.0)), dict(lamps=dict(chew=1.0)), dict(lamps=dict(eyes="shut", chew=0.6)), dict(sleepy=dict(ear=1.2)),
         dict(sleepy=dict(head=(1, -1), tilt=-2, eyes="open")), dict(sleepy=dict(head=(1, -1), tilt=-2, eyes="happy")),                      # 8 9 she wakes
         "aboard", "aboardlaugh", "burst", "cloud", "settle", "gone"]           # 12 13 14 15: the hoofs throw it up, it hides all of them, it comes down, and the roof is empty


def snowburst(X, Y, high):
    """What sixteen hoofs throw up: heaps of round puffs, left where the team is and right where the sleigh is. low, then high."""
    P = []
    low = [(-4, 184, 17), (14, 178, 18), (36, 176, 19), (58, 181, 18), (80, 178, 19), (100, 184, 16), (112, 194, 11), (4, 200, 18), (30, 200, 19), (56, 202, 18), (82, 201, 18), (104, 204, 11),
           (322, 184, 18), (300, 180, 18), (278, 183, 17), (258, 189, 15), (244, 197, 10), (312, 201, 16), (286, 202, 17), (260, 204, 13)]
    top = [(6, 116, 24), (34, 110, 23), (61, 118, 21), (85, 111, 22), (108, 119, 16), (0, 146, 25), (26, 140, 24), (52, 146, 24), (80, 142, 24), (106, 146, 17), (12, 166, 20), (44, 164, 20), (74, 164, 20), (102, 168, 16),
           (322, 128, 23), (300, 124, 21), (280, 134, 19), (314, 152, 22), (288, 154, 21), (264, 160, 18), (248, 176, 13), (306, 170, 18), (274, 174, 17)]
    rgb, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    row = lambda a: sorted(a, key=lambda e: (round(e[1] / 24), -e[0]))  # noqa: E731 the far ones first, and each shows its shaded side
    for x, y, q in (row(top) if high else []) + row(low):
        a, b = (X - x) / q, (Y - y) / q
        d = np.hypot(a, b)
        t = np.where(np.hypot(a + 0.20, b + 0.26) < 0.84, 1.0, np.where(np.hypot(a + 0.10, b + 0.13) < 0.93, 0.89, 0.76))       # three flat tones, in crescents: long runs, few bytes
        on = d < 1
        rgb = np.where(on[..., None], ramp(FROST, t), rgb)
        al = np.where(on, 1.0, al)
    return rgb, al * (Y > 86) * (Y < 207)


def team_pose(X, Y, k):
    q = TEAMS[k]
    if q in ("gone", "burst", "cloud", "settle"):                       # the lamps and the red nose are runs: they must be painted over with what is behind them
        a = np.zeros(X.shape, np.float32)
        for x, y in p_lamps:
            a = np.maximum(a, 1.0 * (np.hypot(X - x, Y - y) < 5))
        rgb = behind[0]
        if q == "burst":                                                # they are still there: over them
            rgb, a = team_pose(X, Y, TEAMS.index("aboard"))
        if q != "gone":
            c, al = snowburst(X, Y, q == "cloud")
            rgb, a = np.where(al[..., None] > 0, c, rgb), np.maximum(a, al)
        return rgb, a
    if isinstance(q, dict):
        return team(X, Y, q)
    rgb, al = team(X, Y, dict(sleepy=dict(head=(1, -1), tilt=-2, eyes="open")))
    c, a = outside(X, Y, q, (254, 199), 0.58)
    side = blob(X - SLEIGH[0], Y - SLEIGH[1], [(-38, -30), (-34, -36), (-29, -33), (-27, -25), (-14, -21), (4, -24), (22, -30), (36, -40), (44, -50), (52, -48), (50, -34), (44, -18), (60, 10), (-46, 10), (-40, -17)], 8)
    a = a * (1 - aa(side)) * (X < 290)                                  # he sits behind its side, before the sack
    k_ = a[..., None]
    rgb, al = rgb * (1 - k_) + c * k_, np.maximum(al, a)
    return rgb, al


p_lamps, behind = [], [None]


def little_sleigh(X, Y, x, y, z=1.0, turn=-12.0):
    """Far off, against the moon: four and a sleigh, a scarf behind them. Going left, away over the mountains."""
    U, V = F.turned(X, Y, (x, y), turn)
    u, v = (U - x) / z, (V - y) / z
    d = np.minimum(blob(u, v, [(6, -1), (8, -4), (10, -1.4), (17, -2.4), (20, -6), (21, -2), (18, 2.4), (8, 2.4)], 4), circle(u, v, (15, -6.4), 3.6))
    d = np.minimum(d, circle(u, v, (12.6, -5.6), 2.0))
    d = np.minimum(d, seg(u, v, (5, 4.2), (20, 4.0)) - 0.5)
    red = np.minimum(circle(u, v, (12.0, -4.0), 2.2), circle(u, v, (12.0, -8.0), 1.1))
    sc = stroke_(u, v, [(13, -6.6), (18, -9.4), (22, -8.0), (27, -10.6)], 1.0, 0.8)
    for i, a in enumerate((0, -9, -18, -27)):
        lift = 1.0 * math.sin(i * 1.7 + x * 0.3)
        q = np.minimum(ellipse(u, v, (a, -1 + lift), 3.2, 1.5), seg(u, v, (a - 2.4, -2 + lift), (a - 4.6, -5 + lift)) - 0.9)
        q = np.minimum(q, seg(u, v, (a - 4.4, -5 + lift), (a - 6.4, -4.4 + lift)) - 0.8)
        q = np.minimum(q, np.minimum(seg(u, v, (a - 4.4, -5.6 + lift), (a - 3.4, -8.6 + lift)) - 0.35, seg(u, v, (a - 4.6, -5.6 + lift), (a - 5.8, -8.4 + lift)) - 0.35))
        for lx, dx in ((-2.4, -3.0 if i % 2 else -1.0), (2.2, 3.0 if i % 2 else 1.0)):
            q = np.minimum(q, seg(u, v, (a + lx, -0.4 + lift), (a + lx + dx, 3.6 + lift)) - 0.5)
        d = np.minimum(d, q)
    rgb = np.where((red < 0.3)[..., None], rgb8("#a01c28"), rgb8("#141834"))
    rgb = np.where((sc < 0.2)[..., None], np.where((np.mod(u, 4) < 2)[..., None], rgb8("#d83038"), rgb8("#f4ece4")), rgb)
    return rgb, np.maximum(aa(d * z), aa(np.minimum(red, sc) * z))


WAY = [None, (117, 60, 0.92), (96, 54, 0.88), (75, 49, 0.84), (55, 44, 0.80), (35, 40, 0.76), (14, 37, 0.72), (-8, 35, 0.68)]          # up from behind the chimney, over the moon, away: never through the smoke


def mantel_mouse(X, Y, k):
    """Somebody small has smelt the cookies. 0: nobody. He comes along the mantel from the left, sits up behind the candles, goes home."""
    x = [None, 86, 98, 110, 121, 130, 138, 138][k]
    if x is None:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    y, P = MANTEL - 1.4, []
    up = k >= 6
    u, v = X - x, Y - y
    lt = dict(light=(0.3, -0.9))
    P.append((stroke_(u, v, [(-4, -1), (-9, -0.6), (-13, -2.4 if k % 2 else -0.4)], 0.6, 0.4), ["#5c2c30", "#b06c68", "#f0b0a0"], dict(tone=0.6 + 0 * u, outline=0.3)))
    if up:
        P += [(ellipse(u, v, (0, -3.6), 3.0, 3.8), GREY, dict(r=3, **lt)), (circle(u, v, (-1.2, -10.2), 2.1), GREY, dict(r=2, **lt)), (circle(u, v, (2.4, -10.4), 2.1), GREY, dict(r=2, bias=0.1, **lt)), (ellipse(u, v, (1.4, -7.6), 3.4, 2.5), GREY, dict(r=2.4, bias=0.12, **lt)),
              (circle(u, v, (2.4, -8.0), 0.7), IRON, dict(tone=0 * u, outline=0)), (circle(u, v, (4.8, -7.2 + 0.6 * (k == 7)), 0.75), RED, dict(tone=0.8 + 0 * u, outline=0)), (seg(u, v, (1, -4.6), (3.8, -5.0 - 1.0 * (k == 7))) - 0.8, GREY, dict(tone=0.7 + 0 * u, outline=0.3))]
    else:
        P += [(ellipse(u, v, (0, -2.6), 4.4, 2.6), GREY, dict(r=3, **lt)), (circle(u, v, (3.4, -6.0), 1.9), GREY, dict(r=2, bias=0.05, **lt)), (ellipse(u, v, (5.0, -3.4), 3.0, 2.0), GREY, dict(r=2, bias=0.12, **lt)),
              (circle(u, v, (5.8, -3.9), 0.65), IRON, dict(tone=0 * u, outline=0)), (circle(u, v, (8.0, -3.0), 0.7), RED, dict(tone=0.8 + 0 * u, outline=0))]
        for a in ((-2.4, 2.6) if k % 2 else (-0.6, 1.0)):
            P.append((seg(u, v, (a, -1.2), (a + (1.2 if k % 2 else -0.4), 0.2)) - 0.6, ["#8c4c48", "#e09888"], dict(tone=0.6 + 0 * u, outline=0.3)))
    rgb, al = figure(P, X, Y, outline=0.6, line_=INKR, tones=5)
    return np.clip(rgb * np.array([1.1, 0.95, 0.8], np.float32), 0, 1), al


def robin(X, Y, k):
    """On the bar of the window, outside, puffed up against the cold: he looks in, he looks away."""
    if not k:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    x, y = 272.0, 535.0
    u, v = (X - x) * (1 if k == 1 else -1), Y - y
    BR = ["#1c1420", "#44342c", "#74583c", "#a88458"]
    P = [(stroke_(u, v, [(3, -3), (7, -1.4), (9.4, 0)], 1.3, 0.8), BR, dict(r=1.4, bias=-0.1)), (ellipse(u, v, (0, -4.4), 4.8, 4.4), BR, dict(r=4, bias=0.02)), (ellipse(u, v, (-2.0, -4.0), 3.2, 3.4), ["#8c2410", "#d8481c", "#f88438"], dict(tone=0.6 - 0.06 * v - 0.3, outline=0)),
         (ellipse(u, v, (-1.6, -1.2), 2.6, 1.4), WHITE, dict(tone=0.75 + 0 * u, outline=0)), (circle(u, v, (-1.6, -8.4), 2.9), BR, dict(r=3, bias=0.08)), (ellipse(u, v, (-3.0, -7.6), 1.9, 1.9), ["#8c2410", "#d8481c", "#f88438"], dict(tone=0.55 + 0 * u, outline=0)),
         (poly(u, v, [(-4.2, -9.0), (-6.6, -8.2), (-4.2, -7.6)]), IRON, dict(tone=0.4 + 0 * u, outline=0)), (circle(u, v, (-2.2, -9.0), 0.7), IRON, dict(tone=0 * u, outline=0)), (blob(u, v, [(1.0, -6.4), (4.4, -5), (5.0, -2.0), (1.6, -2.4)], 3), BR, dict(tone=0.30 + 0 * u, outline=0.3))]
    return figure(P, X, Y, outline=0.6, line_=(0.04, 0.05, 0.14), tones=5)


def toes(X, Y, k):
    """In his sleep he is running: the socks at the foot of the bed."""
    P = []
    for fx, fy, t_, b in ((214.5, 408, -14, k == 1), (222.5, 406.5, 8, k == 2)):
        fy = fy - 1.2 * b
        t_ = t_ + (10 if b else 0)
        U, V = F.turned(X, Y, (fx, fy + 6), t_)
        ft = blob(U, V, [(fx - 3.4, fy + 5), (fx - 3.8, fy - 2), (fx - 1.4, fy - 6.4), (fx + 2.6, fy - 5.6), (fx + 3.6, fy - 0.6), (fx + 3.0, fy + 5)], 5)
        P.append((ft, np.where((np.mod(V, 3.8) < 1.9)[..., None], ramp(SHAWL, 0.72 - 0.04 * (U - fx)), ramp(WHITE, 0.82 - 0.04 * (U - fx))), {}))
        P.append((blob(U, V, [(fx - 2.6, fy - 3), (fx - 1.4, fy - 6.2), (fx + 2.4, fy - 5.4), (fx + 3.0, fy - 2.4)], 4), RED, dict(r=2, bias=0.05, outline=0.3)))
        if fx > 220:
            P.append((circle(U, V, (fx + 1.0, fy - 4.6), 1.3), SKIN, dict(tone=0.7 + 0 * X, outline=0.4)))
    rgb, al = figure(P, X, Y, outline=0.8, line_=INKR, tones=6)
    d = blob(X, Y, [(213, 421), (218, 410), (222, 407), (232, 412), (240, 409), (240, 440), (213, 440)], 6)
    return np.clip(rgb * np.array([0.92, 0.80, 0.80], np.float32), 0, 1), al * (d > 1.2)


def window_mouse(X, Y, k):
    """The one who could not sleep, at the round window, waving after them."""
    if not k:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    P = []
    mouse(P, X, Y, 247.0, 379.0, 0.86, -1, TAN, (0, -0.6), "scarf", arms="up" if k == 2 else "point", ear=-0.3)
    rgb, al = figure(P, X, Y, outline=0.7, line_=INKR, tones=5)
    return np.clip(rgb * np.array([0.92, 0.86, 0.90], np.float32), 0, 1), al


def tug(X, Y, k):
    """She has woken hungry, and here is something red and white. k 0, 1: a pull, a harder pull."""
    rgb, al = outside(X, Y, "rooflaugh" if k else "roof", STANDS)
    a, b = (168.0, 152.0), (142.5 - 1.5 * k, 171.0 - 2.0 * k)
    sag = 7 - 5 * k
    c = curve([a, ((a[0] + b[0]) / 2 + 2, (a[1] + b[1]) / 2 + sag), b], 6)
    d, s_, side = F.along(X, Y, c)
    strip = np.where((np.mod(s_, 7.0) < 3.5)[..., None], ramp(RED, 0.60 - 0.08 * side), ramp(WHITE, 0.80 - 0.08 * side))
    q, m = figure([(d - 2.6, strip * np.array([0.9, 0.92, 1.05], np.float32), {})], X, Y, outline=0.8, line_=(0.12, 0.05, 0.12))
    return rgb * (1 - m[..., None]) + q * m[..., None], np.maximum(al, m)


def clips(p):
    s = p.s
    # the roof
    w = s.win(*TEAM)
    behind[0] = s.rgb[w].copy()
    p_lamps[:] = [(x, y) for x, y in p.antlers["lamps"][0]] + [p.antlers["rudolph"][1]]
    X, Y = s.grid(w)
    keep = np.ones(X.shape, np.float32)                                 # where a run shines there is no team, but when it has gone
    for x, y in p.antlers["lamps"][0]:
        keep = keep * (np.hypot(X - round(x), Y - round(y / 1.2) * 1.2 - 1) > 2.4)
    keep = keep * (np.hypot(X - p_lamps[-1][0], Y - p_lamps[-1][1]) > 3.4)

    def fn(X, Y, k):
        rgb, a = team_pose(X, Y, k)
        return rgb, a if TEAMS[k] in ("gone", "settle", "cloud") else a * keep
    # she wakes, he climbs in, they go: one sequence, 16.6 seconds, so that what never meets is never paid for
    s.clip("team", w, fn, len(TEAMS), dither=0.0, seqs=dict(
        idle=[(0, 1300), (1, 120), (0, 800), (5, 240), (0, 240), (5, 240), (0, 240), (5, 240), (0, 900), (4, 170), (0, 170), (4, 170), (0, 1500), (3, 130), (0, 700), (7, 150), (0, 1200), (2, 170), (0, 170), (2, 170), (0, 900), (6, 140), (0, 700)],
        ready=[(0, 300)], go=[(0, 1600), (7, 170), (0, 170), (7, 170), (0, 400), (8, 1500), (9, 900), (8, 2400), (9, 160), (8, 3600), (9, 600), (10, 2200), (11, 1100), (10, 2600), (11, 500), (10, 1700), (12, 280), (13, 620), (14, 420), (15, 400)], away=[(15, 1000)]), hold="idle")
    o = cast.out_clip(s, STANDS, ROOFZ, ("stand", "pat", "laugh"), None, free=clear_of_team(s, p))
    ow, ofn, no = s.win(118, 30, 232, 214), o["fn"], o["poses"]
    small = o["win"]

    def out(X, Y, k):
        """0: nobody. 1, 2: at the rim. Then the cast's poses."""
        rgb, a = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        if k in (1, 2):
            return out_of_chimney(X, Y, k == 2)
        if k > no + 2:
            return tug(X, Y, k - no - 3)
        if k > 2:
            c, al = ofn(X, Y, k - 3)
            i0, j0 = small[0].start - ow[0].start, small[1].start - ow[1].start
            m = np.s_[max(0, i0):min(X.shape[0], i0 + al.shape[0]), max(0, j0):min(X.shape[1], j0 + al.shape[1])]
            q = np.s_[m[0].start - i0:m[0].stop - i0, m[1].start - j0:m[1].stop - j0]
            rgb[m], a[m] = c[q], al[q]
        return rgb, a
    sq = {k: [(a + 3, ms) for a, ms in v] for k, v in o["seqs"].items()}
    s.clip("him", ow, out, no + 5, dither=0.0, free=clear_of_team(s, p), seqs=dict(
        sq, out=[(0, 100), (1, 1700), (2, 1100), (1, 900), (3, 700)], tug=[(3, 300), (no + 3, 700), (no + 4, 420), (no + 3, 300), (no + 4, 420), (no + 3, 300), (no + 4, 800), (3, 300)], go=[(3, 200), (0, 300)]))
    s.lit_alone.append(ow)
    s.clip("far", s.win(0, 0, 226, 78), lambda X, Y, k: little_sleigh(X, Y, *WAY[k], turn=12) if k else (np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)), len(WAY), dither=0.0, seqs=dict(
        fly=[(0, 100)] + [(k, 560) for k in range(1, len(WAY))] + [(0, 300)]))
    # the loft
    s.clip("flue", s.win(FLUE[0] - 4, FLUE[1] - 4, FLUE[2] + 4, FLUE[3] + 10), flue_scene, len(UPS), dict(up=[(0, 100), (1, 700), (2, 2100), (3, 1100), (2, 1100), (0, 100)]), free=p.fluemask, dither=0.0)
    M = [("tree", 0), ("tree", 1), ("tree", 2), ("level", 0), ("gift", 0), None]
    s.clip("mice", s.win(*MICE), lambda X, Y, k: mice(X, Y, *M[k]) if M[k] else (np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)), len(M), dither=0.0, seqs=dict(
        idle=[(0, 700), (1, 160), (0, 160), (1, 160), (0, 1500), (2, 700), (0, 300), (2, 900), (0, 900)],
        watch=[(0, 100), (3, 1900), (4, 3200), (3, 900), (0, 200)], bed=[(5, 1000)]), hold="idle")
    s.clip("toes", s.win(204, 394, 232, 416), toes, 3, dither=0.0, seqs=dict(run=[(0, 200), (1, 170), (2, 170), (1, 170), (2, 170), (1, 170), (2, 170), (0, 300)]))
    s.clip("winmouse", s.win(232, 352, 262, 384), window_mouse, 3, dither=0.0, seqs=dict(wave=[(1, 260), (2, 260), (1, 260), (2, 260), (1, 900)]))
    s.clip("robin", s.win(258, 520, 284, 537), robin, 3, dither=0.0, seqs=dict(visit=[(0, 100), (1, 1900), (2, 1100), (1, 1500), (2, 700), (0, 200)]))
    s.clip("mouse", s.win(70, 534, 152, 556), mantel_mouse, 8, dither=0.0, seqs=dict(come=[(0, 100), (1, 110), (2, 110), (3, 110), (2, 900), (3, 110), (4, 110), (5, 110), (6, 1300), (7, 160), (6, 160), (7, 160), (6, 1100), (5, 110), (4, 110), (3, 110), (2, 110), (1, 110), (0, 200)]))
    O = [dict(), dict(lids=0.55), dict(lids=1.0), dict(look=-0.9), dict(look=0.9), dict(puff=1.2, lids=0.8)]
    s.clip("owl", s.win(226, 268, 266, 324), lambda X, Y, k: owl(X, Y, **O[k]), len(O), dict(
        idle=[(0, 1500), (1, 90), (2, 120), (1, 90), (0, 1300), (4, 1400), (0, 700), (5, 700), (0, 400)],
        watch=[(0, 100), (3, 2400), (0, 100)]), "idle")
    E = [dict(), dict(breath=0.5), dict(breath=1.0), dict(stir=1.0)]
    s.clip("elf", s.win(*ELF), lambda X, Y, k: elf(X, Y, **E[k]), len(E), dither=0.0, seqs=dict(sleep=[(0, 700), (1, 260), (2, 900), (1, 260)], stir=[(0, 200), (3, 1500), (0, 300)]), hold="sleep")
    # the room
    s.clip("cat", s.win(166, 516, 220, 580), cat_on_shelf, len(CATS) + 1, dither=0.0, seqs=dict(
        sleep=[(0, 500), (1, 900), (0, 500), (1, 900), (0, 300), (2, 260), (0, 200), (3, 260), (0, 200), (2, 260), (0, 600), (1, 900), (4, 140), (0, 140), (4, 140)],
        look=[(0, 100), (4, 160), (5, 1300), (6, 300), (5, 300), (6, 300), (5, 900), (7, 160), (5, 700), (7, 500), (0, 200)], down=[(0, 100), (5, 900), (8, 300)], gone=[(8, 1000)]), hold="sleep")
    c = cast.santa_clip(s, mrs_at=MRS_AT, acts=("warm", "look", "laugh", "evening", "away"), extra=dict(ready=[("sock", 200)]), colours=34)
    n, own = c["poses"], c["fn"]
    snug = [dict(), dict(breath=1.0), dict(up=0.5, eyes="open", look=(0.8, 0.3)), dict(up=0.5)]

    def both(X, Y, k):                                                  # when he has gone the cat has his stool
        if k < n:
            return own(X, Y, k)
        rgb, a = cat(X - SEAT[0] + 184, Y - SEAT[1] + 709.5, **snug[k - n])
        return np.clip(rgb * np.array([1.16, 0.98, 0.84], np.float32), 0, 1), a
    gone = c["seqs"]["away"][0][0]
    c.update(fn=both, poses=n + len(snug), seqs=dict(c["seqs"], cat=[(gone, 300), (n + 2, 1500), (n + 3, 500), (n, 300)], curl=[(n, 900), (n + 1, 900), (n, 900), (n + 1, 900), (n, 500)], peep=[(n, 200), (n + 2, 1700), (n + 3, 500), (n, 300)]))
    s.clip("santa", **c)
    s.clip("mrs", **cast.mrs_clip(s, at=MRS_AT, z=1.0, work="long", hold="rock5", colours=34, acts=("rock5", "blink", "santa", "us", "laugh", "evening", "stitch@green", "blink@green", "wave@green"),
                                  extra={"ready": [("knit", 200)],
                                         "doze@green": [("knit@green", 300), ("blink@green", 700)] + [("doze@green", 1500), ("doze2@green", 1500)] * 3 + [("blink@green", 400), ("knit@green", 300)]}))


MRS_AT = (268.0, 702.0)


def clear_of_team(s, p):
    """Where the team never is: his own ground on the roof."""
    w = s.win(*TEAM)
    X, Y = s.grid(w)
    m = np.ones((s.h, 320), bool)
    for k in range(len(TEAMS)):
        if TEAMS[k] not in ("gone", "burst", "cloud", "settle"):
            m[s.small(w)] &= ~(s.down(team_pose(X, Y, k)[1]) > 0.02)
    return m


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
    s.moods = ["base", "hush"]

    def relight(mood, g, rgb, win):
        f, wm, out, hi = (s.maps[k][win][..., None] for k in ("fire", "warm", "out", "high"))
        q = rgb
        if mood == "hush":
            inn = q * (0.52 + 0.54 * wm) * lerp(np.array([0.86, 0.84, 1.10], np.float32), np.array([1.06, 0.96, 0.84], np.float32), wm[..., 0])
            q = inn * (1 - out) + q * out * np.array([0.90, 0.92, 0.98], np.float32)
        if g:
            q = q * (1 + g * f * np.array([0.34, 0.25, 0.14], np.float32)) + g * f * 0.012
        return q
    s.relight = relight
    c = F.Scene.down(s.rgb)
    s.soft = (c[..., 2] > c[..., 0] * 1.25) & (F.Scene.down(Y) < 118) & ~s.hide
    s.still = np.where(s.soft, 0.0, 1.0).astype(np.float32)
    # where the eye rests: k, how much its colours count when the palette is chosen; c, how much of the calm it gets. Logs, floor and stone get all of it
    for bb, k, c in (((24, 478, 76, 514), 2.0, 0.5), ((6, 510, 104, 660), 2.0, 0.55), ((0, 655, 92, 720), 2.4, 0.4), ((84, 512, 112, 556), 2.5, 0.35), ((142, 520, 178, 556), 2.0, 0.4), ((210, 512, 240, 556), 2.5, 0.35), ((84, 484, 114, 536), 1.5, 0.5),
                     ((138, 484, 184, 530), 5.0, 0.22), ((94, 306, 122, 370), 4.0, 0.2), ((46, 322, 70, 400), 2.0, 0.35), ((0, 676, 44, 720), 4.0, 0.3), ((212, 490, 244, 534), 7.0, 0.3), ((82, 548, 238, 602), 2.4, 0.4), ((212, 492, 244, 532), 4.0, 0.25), ((234, 502, 316, 560), 2.0, 0.35), ((234, 502, 316, 524), 5.0, 0.35), ((192, 640, 224, 662), 2.0, 0.4), ((116, 616, 204, 664), 1.2, 0.5), ((282, 676, 320, 720), 1.5, 0.45),
                     ((84, 668, 130, 706), 1.5, 0.5), ((96, 678, 226, 718), 1.0, 0.7), ((236, 562, 290, 614), 1.5, 1.0),
                     ((36, 366, 118, 424), 4.0, 0.3), ((36, 412, 108, 458), 1.6, 0.45), ((70, 318, 98, 356), 12.0, 0.3), ((36, 314, 56, 354), 3.0, 0.4), ((98, 314, 122, 362), 3.0, 0.4), ((226, 268, 266, 324), 2.5, 0.35), ((206, 324, 234, 376), 2.0, 0.4),
                     ((206, 384, 292, 466), 3.5, 0.35), ((226, 324, 290, 388), 1.6, 0.5),
                     ((190, 104, 236, 146), 2.0, 0.7), ((190, 104, 262, 146), 1.6, 0.5), ((0, 90, 142, 210), 1.8, 0.45), ((226, 116, 320, 208), 1.8, 0.45), ((26, 20, 78, 72), 9.0, 0.0)):
        s.still[s.small(s.win(*bb))] *= c
        s.heavy[s.small(s.win(*bb))] = k
    s.flicker(ms=120, most=36)


def script(p):
    s = p.s
    s.view("roof", 0)
    s.view("loft", 200)
    s.view("room", 400)

    def block(*q):
        """oneof: each of q is a list of commands."""
        return [("oneof",) + tuple(len(a) for a in q)] + [c for a in q for c in a]

    def again(k, q):
        return [("times", k, len(q))] + q

    def sparks():                                                       # a log settles
        return [("sfx", "pop")] + [c for k in (1, 2, 3, 4, 5, 6) for c in (("state", "burst", k), ("wait", 0.13))] + [("state", "burst", 0)]
    small = [[("play", "santa", "look"), ("playw", "mrs", "santa"), ("wait", 2)], [("playw", "mrs", "us"), ("wait", 3)], [("playw", "cat", "look"), ("wait", 2)], sparks() + [("wait", 5)],
             [("play", "mouse", "come"), ("wait", 2.2), ("playw", "cat", "look"), ("wait", 2)], [("playw", "robin", "visit"), ("wait", 2)], [("play", "santa", "laugh"), ("wait", 0.8), ("playw", "mrs", "laugh"), ("wait", 2)]]
    s.script = [
        # an evening at home. He warms his feet, she knits; whatever happens, happens
        ("cam", 400, 0.1), ("wait", 6), ("playw", "mrs", "blink"), ("wait", 2), ("play", "santa", "look"), ("playw", "mrs", "santa"), ("wait", 3)]
    s.script += block(*small[1:]) + [("wait", 3)]
    s.script += [
        # upstairs meanwhile
        ("cam", 200, 7), ("wait", 2), ("playw", "toes", "run"), ("wait", 3), ("sfx", "snore"), ("playw", "owl", "watch"), ("wait", 2), ("playw", "elf", "stir"), ("wait", 2), ("playw", "toes", "run"), ("wait", 2), ("cam", 400, 7), ("wait", 4),
        ("playw", "mrs", "santa"), ("song",),
        # it is time. Both begin together, so both wait for a beat first
        ("loop", "santa", "ready"), ("loop", "mrs", "ready"), ("sfx", "ding"), ("wait", 10), ("play", "santa", "evening"), ("play", "mrs", "evening"), ("loop", "santa", "away"), ("loop", "mrs", "stitch@green"),
        ("wait", 5.5), ("playw", "cat", "look"), ("wait", 5.9), ("sfx", "chime"), ("wait", 2.2), ("sfx", "whoosh"), ("wait", 0.3), ("sfx", "poof"), ("state", "burst", 2), ("wait", 0.15), ("state", "burst", 4), ("wait", 0.15), ("state", "burst", 0),
        ("wait", 1.4),
        # up through the house. The mice have something for him, for the road
        ("loop", "owl", "watch"), ("loop", "mice", "watch"), ("loop", "team", "ready"), ("cam", 200, 5), ("wait", 0.6), ("sfx", "poof"), ("play", "flue", "up"), ("wait", 2.6), ("sfx", "hoho"), ("wait", 3.2), ("loop", "owl", "idle"),
        ("play", "elf", "stir"), ("sfx", "snore"), ("wait", 3), ("cam", 0, 6),
        # the roof: out he comes, and there is one who has not woken; and then she wants his scarf
        ("loop", "mice", "bed"), ("sfx", "poof"), ("playw", "him", "out"), ("sfx", "bells"), ("playw", "him", "stand"), ("play", "him", "pat"), ("play", "team", "go"), ("loop", "team", "away"), ("play", "him", "tug"), ("play", "him", "laugh"), ("play", "him", "go"),
        ("wait", 4.5), ("sfx", "bells"), ("wait", 4), ("sfx", "hoho"), ("wait", 5.0), ("sfx", "bells"), ("wait", 1.4), ("sfx", "hoho"), ("wait", 1.2),
        # sixteen hoofs in deep snow: it flies, for a moment one sees nothing at all, and the roof is empty
        ("sfx", "hoof"), ("rate", "near-0", 34), ("rate", "far-0", 45), ("wait", 3.0), ("sfx", "whoosh"), ("wait", 1.6), ("mood", "hush", 2.4), ("wait", 0.8), ("rate", "near-0", 80), ("rate", "far-0", 100), ("wait", 1.2),
        ("sfx", "bells"), ("playw", "far", "fly"), ("wait", 5), ("play", "cat", "down"), ("loop", "cat", "gone"), ("play", "santa", "cat"), ("loop", "santa", "curl"),
        # down through the house: all are in bed but one. And home; the cat has moved
        ("loop", "winmouse", "wave"), ("cam", 200, 8), ("wait", 3), ("sfx", "snore"), ("wait", 4), ("cam", 400, 8), ("wait", 6), ("playw", "santa", "peep"), ("wait", 5), ("playw", "mrs", "wave@green"), ("wait", 6)]
    late = [sparks() + [("wait", 8)], [("playw", "santa", "peep"), ("wait", 5)], [("playw", "mrs", "blink@green"), ("wait", 7)], [("playw", "robin", "visit"), ("wait", 4)], [("playw", "mouse", "come"), ("wait", 4)]]
    s.script += block(*late)
    s.script += [("playw", "mrs", "doze@green"), ("wait", 2), ("song",), ("scene", "town")]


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
    warming_pan(p, 98, 486)
    portrait(p, 228, 512)
    woodpile(p)
    mantel(p)
    wreath(p, FC, 501, 13.5)
    for x, h, q in ((94, 10, False), (105, 15, False), (221, 13, False), (231, 7, True)):
        candle(p, x, MANTEL, h, saucer=q)
    clock(p, FC, MANTEL - 1)
    garland(p, [(86, MANTEL + 4), (104, MANTEL + 10), (124, MANTEL + 3), (142, MANTEL + 9), (160, MANTEL + 3), (178, MANTEL + 9), (196, MANTEL + 3), (216, MANTEL + 10), (234, MANTEL + 4)], 0.86, 3)
    for x, y, z, c, k, i, t, q in ((113, 12, 1.10, RED, "stripe", 2, SHAWL, "S"), (135, 9, 0.88, SHAWL, "argyle", 1, RED, None), (181, 9, 0.88, BLUE, "paw", 3, None, None), (203, 12, 1.10, CRIM, "flake", 4, LINEN, "C")):
        stocking(p, x, MANTEL + y, z, c, k, i, t, q)
    rug(p)
    tips = tree(p)
    dress_tree(p, tips)
    stool(p)
    gifts_under_tree(p)
    room_runs(p)
    shadow_at(p, 270, 703, 50, 5.5, 0.62)
    basket(p, 301, 718)
    seat(p)


def seat(p):
    """His stool by the fire, a cushion on it that knows him."""
    s = p.s
    x, y = SEAT
    shadow_at(p, x, y + 23, 22, 4.4, 0.8)
    w = s.win(x - 24, y - 10, x + 24, y + 30)
    X, Y = s.grid(w)
    lt = dict(light=(0.9, -0.4))
    P = [(taper(X, Y, (x + 3, y + 3), (x + 4, y + 17), 2.2, 1.7), WOOD, dict(r=2, bias=-0.08, **lt)), (taper(X, Y, (x - 11, y + 3), (x - 15, y + 22), 2.5, 1.9), WOOD, dict(r=2, bias=0.0, **lt)), (taper(X, Y, (x + 11, y + 3), (x + 15, y + 22), 2.5, 1.9), WOOD, dict(r=2, bias=0.16, **lt)),
         (ellipse(X, Y, (x, y + 3), 18, 4.6), WOOD, dict(tone=0.40 + 0.010 * (X - x))), (ellipse(X, Y, (x, y), 18, 4.6), HONEY, dict(tone=0.62 + 0.010 * (X - x) + 0.2 * (noise(X, Y, (9, 1.2), 3) - 0.5), outline=0.4))]
    c = blob(X, Y, [(x - 17, y - 1), (x - 15.4, y - 5), (x - 6, y - 5.4), (x, y - 4.2), (x + 7, y - 5.6), (x + 15.4, y - 5.2), (x + 17, y - 1), (x + 9, y + 2.4), (x - 9, y + 2.4)], 6)
    a, b = np.mod(X - x + 1.4 * (Y - y), 7.0) < 2.2, np.mod(X - x - 1.4 * (Y - y), 7.0) < 2.2
    t = np.clip(relief(c, 4, (0.7, -0.7)) * 0.7 + 0.24, 0, 1)
    P.append((c, np.where((a & b)[..., None], ramp(GOLD, t), np.where((a | b)[..., None], ramp(SHAWL, t), ramp(CRIM, t))), {}))
    rgb, al = figure(P, X, Y, outline=0.85, line_=INKR)
    p.put(w, rgb * 0.98, al)


SEAT = (106.0, 681.0)
PARTS = ""


def build(parts="room"):
    global PARTS
    PARTS = parts
    s = Calm("home", 600, split=(165, 400), art=(76, 66, 66), runs=(16, 97, 97))
    s.dither = 0.15
    s.thrift = 0.035
    p = Pic(s)
    if "roof" in parts:
        paint_roof(p)
    if "loft" in parts:
        paint_loft(p)
        if "mice" in parts:
            for bb, fn in ((MICE, mice), (ELF, elf), ((226, 268, 266, 324), owl)):
                w = s.win(*bb)
                s.paint(w, *fn(*s.grid(w)))
    if "room" in parts:
        paint_room(p)
    if "all" in parts:
        lights(p)
        clips(p)
        cast.light(s, fire=0.5, warm=0.75, high=0.0)               # one light for the whole of a figure: a colour that moves is then the same byte
        s.crisp = {((w[1].stop - w[1].start) // F.SS, w[1].start // F.SS) for w in s.lit_alone[1:]} if len(s.lit_alone) > 2 else ()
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
    elif len(sys.argv) > 1:                       # look <out.png> <parts> <shot> ... : a line, or x0,y0,x1,y1,scale
        s, p = build(sys.argv[2])
        look(sys.argv[1], s, [tuple(int(v) for v in q.split(",")) if "," in q else int(q) for q in sys.argv[3:]])
    else:
        s, p = build("roof loft room all")
        s.save()
