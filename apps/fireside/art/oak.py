#!/usr/bin/env python3
"""THE OLD OAK: a giant hollow oak in the winter wood, cut open like a storybook house, where the animals keep Christmas
(docs/FIRESIDE-SPEC.md, docs/plans/FIRESIDE-PLAN.md).

600 lines, 720 units: the crown, the aurora and the owl (0-240), the rooms in the trunk (240-480), the hall among the roots (480-720).
Bracket fungi grow up the inside like a stair, from the hall to the owl.

Painted as cutaway.py is, whose pen (Fig) this borrows: every thing in its own colours, as under a good white lamp; then House lights
the picture by light(x, y, mood), and a figure in a clip has one light, that of where it is. relight() goes from the evening's light to
another mood's by the ratio of the two. Three moods: "eve" all the lamps; "night" embers, glow-worms and the aurora; "dawn".
"""
import math

import numpy as np

import cast
import cutaway as C
import firekit as F
from cutaway import At, BLACK, BLUE, CREAM, DARKW, Fig, GOLD, GREEN, HONEY, INK, IRON, LOG, RED, SNOW, STONE, WHITE, hash1, lerp3, pnoise, rings, rot
from firekit import TAU, aa, curve, ramp, rgb8, smooth, steps

SS = F.SS
W, H = 320, 720
# ------------------------------------------------------------------------------ the plan of the tree, in units --
YS = (140, 176, 210, 240, 300, 360, 420, 470, 500, 530, 560, 600, 650, 720)
LS = (96, 90, 80, 72, 64, 59, 54, 47, 38, 27, 19, 14, 11, 9)
RS = (222, 230, 242, 250, 256, 261, 266, 273, 283, 294, 302, 307, 310, 311)
WALL = 20.0                             # bark and wood, cut
FL1, FL2, HALL = 356.0, 474.0, 668.0    # the floors: the squirrels', the pantry's, and where the hall's far wall meets its floor
LAMP1, LAMP2 = (164.0, 288.0), (214.0, 396.0)
FIRE = (68.0, 662.0)
OPEN = (45.0, 634.0, 91.0, 686.0)       # the fire's mouth
DOOR = (262.0, 626.0, 33.0)             # the round door
OWL = (150.0, 196.0)
MOSS = ["#14240c", "#2c4818", "#547028", "#8c9c40", "#c8c86c"]
WOODIN = ["#26120c", "#54301c", "#845430", "#b48450", "#dcb880"]
SAP = ["#6a3816", "#a8682c", "#d89c50", "#f0c884", "#fce4b0"]
BARK = ["#180c12", "#3a2226", "#643f36", "#966c50", "#cca47c"]
EARTH = ["#1a0c0a", "#38201a", "#5a3626", "#80543a", "#a87c54"]
FUNG = ["#5a2410", "#a4501c", "#dc8c3c", "#f8c878", "#fff0c4"]
CLAY = ["#4a1c10", "#8c4020", "#c06c38", "#e4a064", "#fcd4a0"]
COPPER = ["#4a1408", "#902c10", "#cc5a24", "#f49850", "#ffdca8"]
NIGHTSNOW = ["#26346c", "#4660a0", "#7c98cc", "#b8d0ec", "#ecf6ff"]
FIRELT = (-0.9, 0.3)


def side(y, right=False):
    """The bark's outer edge."""
    y = np.asarray(y, np.float32)
    w = 1.6 * np.sin(y / 11.0 + right * 2) + 1.1 * np.sin(y / 4.7 + right) + 2.0 * np.sin(y / 31.0 + 1)
    return np.interp(y, YS, RS if right else LS).astype(np.float32) + w


def opened(X, Y):
    """Inside (d < 0) of the arch where the front of the trunk was taken off for us: it springs from the bark at either side and closes under the owl."""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    a, b = side(Y) + 8.5 + np.sin(Y / 6.0), side(Y, True) - 8.5 - np.sin(Y / 6.0)
    dy = np.clip((300.0 - Y) / 66.0, 0, 1.2)
    k = np.clip(1 - dy ** 2.7, 0, 1) ** (1 / 2.7)
    c, h = (a + b) / 2, (b - a) / 2
    d = np.abs(X - c) - h * k
    return np.maximum(d, (235.0 - Y) * 0.8).astype(np.float32)


def ground(x):
    """The snow's top outside, by the foot of the tree."""
    x = np.asarray(x, np.float32)
    return 566 + 3.0 * np.sin(x / 13.0) + 5 * smooth(200, 320, x)


def light(X, Y, m="eve", glow=0.0):
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    fire = {"eve": 1.0, "night": 0.34, "dawn": 0.40}[m] * (1 + 0.5 * glow)
    table = {"eve": 1.0, "night": 0.05, "dawn": 0.25}[m]
    low = {"eve": 1.0, "night": 0.05, "dawn": 0.3}[m]
    high = {"eve": 1.0, "night": 0.08, "dawn": 0.3}[m]
    sky = {"eve": 1.0, "night": 0.42, "dawn": 1.15}[m]
    cool = {"eve": 0.10, "night": 0.36, "dawn": 0.26}[m]
    o = np.zeros(X.shape + (3,), np.float32)

    def add(c, k):
        o[...] += np.asarray(c, np.float32) * np.asarray(k, np.float32)[..., None]
    a, b = side(Y), side(Y, True)
    ins = smooth(-1.5, 1.5, X - a) * smooth(-1.5, 1.5, b - X)                       # inside the tree
    ins = np.maximum(ins, smooth(ground(X) + 6, ground(X) + 12, Y))
    ins = np.where(Y < ground(X) + 8, smooth(1.0, -1.5, opened(X, Y)), ins)
    out = 1 - ins
    add((0.66, 0.80, 1.02), out * sky)                                                  # snow light, with the aurora's green in it, above
    if m != "dawn":
        add((0.02, 0.24, 0.12), out * smooth(250, 60, Y) * (0.8 if m == "night" else 1.0))
        if m == "night":                                                                # the lights and the moon on the bark
            add((0.22, 0.24, 0.24), out * smooth(270, 215, Y))
    else:
        add((0.62, 0.24, 0.04), out)
    add((0.16, 0.10, 0.10), ins)
    add((0.20, 0.30, 0.56), ins * cool)
    up = ins * smooth(FL1 + 7, FL1 + 3, Y)
    mid = ins * smooth(FL1 + 3, FL1 + 7, Y) * smooth(FL2 + 8, FL2 + 4, Y)
    foot = ins * smooth(FL2 + 4, FL2 + 8, Y)
    for zone, p, k in ((up, LAMP1, high), (mid, LAMP2, low)):
        d = np.hypot((X - p[0]) / 1.35, Y - p[1] - 14)
        add((1.06, 0.78, 0.48), zone * k * 1.0 / (1 + (d / 74) ** 2.0))
        add((0.24, 0.18, 0.13), zone * k)
    # glow-worms in a jar, among the shelves: they never go out
    d = np.hypot(X - 92, Y - 402)
    add((0.42, 0.62, 0.16), mid * {"eve": 0.55, "night": 1.05, "dawn": 0.5}[m] / (1 + (d / 17) ** 2.4))
    # the hall: the fire at the left, the candles on the table
    d = np.hypot((X - FIRE[0]) / 1.25, (Y - FIRE[1]) / 0.95)
    add((1.10, 0.70, 0.40), foot * fire * 0.92 / (1 + (d / 72) ** 1.9))
    d = np.hypot((X - 236) / 1.3, Y - 656)
    add((0.94, 0.74, 0.50), foot * table * 0.66 / (1 + (d / 52) ** 2.0))
    add((0.27, 0.20, 0.17), foot * {"eve": 1.0, "night": 0.30, "dawn": 0.9}[m])
    if m == "dawn":                                                                       # the sun comes in by the round window
        d = np.hypot((X - DOOR[0]) / 1.2, Y - DOOR[1] - 10)
        add((1.05, 0.66, 0.34), foot * 0.85 / (1 + (d / 58) ** 2.0))
        u = np.clip((Y - 615.0) / 100.0, 0, 1.2)                                         # it falls to the left, and widens
        c = 262.0 - 118.0 * u
        w_ = 9.0 + 27.0 * u
        bar_ = smooth(1.0, 0.72, np.abs(X - c) / w_) * (Y > 607)
        add((1.25, 0.86, 0.42), foot * bar_ * (Y > 676))
    if m == "night":
        d = np.hypot((X - 118) / 1.6, Y - 580)
        add((0.46, 0.22, 0.10), foot * 0.6 * np.exp(-(d / 50) ** 2))
    return o


def lit(rgb, at, k=0.5):
    """A figure in the light of where it stands: one light for all of it."""
    L = light(np.float32([[at[0]]]), np.float32([[at[1]]]))[0, 0]
    g = max(float(L.mean()), 1e-3)
    return np.clip(rgb * (L * k + (1 - k) * (0.62 + 0.38 * L / g * min(g, 1.1))), 0, 1)


NPOOL = 44


class House(C.House):
    def pools(self, X, Y, n=NPOOL):
        """The light in n flat pools, each its own strength in every mood: what is flat stays flat, and packs. -> {(mood, glow): light}"""
        if hasattr(self, "pool"):
            return self.pool
        keys = [(m, g) for m in ("eve", "night", "dawn") for g in (0.0, 1.0)]
        maps = [light(X, Y, *k) for k in keys]
        v = np.concatenate([np.log(np.maximum(q, 0.05)) * (1.5 if k[0] == "eve" else 0.75) for q, k in zip(maps, keys)], -1).reshape(-1, 18)
        rng = np.random.default_rng(1)
        t = v[rng.choice(len(v), 24000, replace=False)]
        c = t[rng.choice(len(t), n, replace=False)]

        def near(a):
            return np.concatenate([((q[:, None] - c[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(a, max(1, len(a) // 40000))])
        for _ in range(24):
            k = near(t)
            for i in range(n):
                if (k == i).any():
                    c[i] = t[k == i].mean(0)
                else:
                    c[i] = t[rng.integers(len(t))]
        k = near(v)
        num = np.maximum(np.bincount(k, minlength=n), 1)
        self.pool = {}
        for key, q in zip(keys, maps):
            mean = np.stack([np.bincount(k, q[..., j].reshape(-1), n) / num for j in range(3)], -1).astype(np.float32)
            self.pool[key] = mean[k].reshape(q.shape)
        return self.pool

    def finish(self):
        X, Y = self.s.grid()
        L = self.pools(X, Y)["eve", 0.0]
        e = self.em[..., None]
        self.s.rgb[...] = np.clip(self.s.rgb * (L * (1 - e) + e), 0, 1)


# ----------------------------------------------------------------------------------------------- outside: the wood --
SKYC = ["#050a22", "#081030", "#0c1840", "#142654", "#20386c", "#345488"]


def sky(hs):
    s = hs.s
    w = s.win(0, 0, 320, 580)
    X, Y = s.grid(w)
    t = Y / 250 + (F.fbm(X, Y, (150, 40), 3, 2) - 0.5) * 0.10
    c = ramp(SKYC, steps(np.clip(t * 0.9, 0, 1), 7, 0.1))
    hs.put(w, c, 1, 1)
    rng = np.random.default_rng(5)
    for _ in range(120):                                                      # stars that stand still
        x, y = rng.uniform(2, 318), rng.uniform(2, 170) if rng.uniform() < 0.8 else rng.uniform(170, 420)
        ww = s.win(int(x), int(y / 1.2) * 1.2 + 0.1, int(x) + 1, int(y / 1.2) * 1.2 + 1.1)
        b = rng.uniform(0.3, 1.0)
        if math.hypot(x - 287, y - 60) > 13:
            s.paint(ww, (0.92, 0.96, 1.0), b)


def distance(hs):
    """Hills, firs, the town's few lights, and the snow at the tree's foot."""
    s = hs.s
    hs.firs = np.zeros((s.h, 320), bool)
    w = s.win(0, 180, 320, 600)
    X, Y = s.grid(w)
    for lv, (cols, y0, a1, a2, sd) in enumerate(((["#10204c", "#1c3468", "#34548c"], 232, 9, 46, 0.6), (["#142a5c", "#26447e", "#4a70a8"], 262, 10, 33, 2.2))):
        top = y0 + a1 * np.sin(X / a2 + sd) + 3 * np.sin(X / 13.0 + sd * 3)
        hs.put(w, ramp(cols, steps(0.95 - (Y - top) / 46 + 0.2 * np.cos(X / a2 + sd), 4, 0.1)), aa(top - Y), 1)

        def trees(f, lv=lv, y0=y0, a1=a1, a2=a2, sd=sd):
            r = np.random.default_rng(10 + lv)
            for _ in range((16, 18)[lv]):
                x = r.uniform(-4, 80) if r.uniform() < 0.5 else r.uniform(244, 324)
                y = y0 + a1 * math.sin(x / a2 + sd) + 3 * math.sin(x / 13.0 + sd * 3) + r.uniform(1, 8 + 5 * lv)
                C.pine(f, x, y, r.uniform(9, 15) * (1 + 0.5 * lv), ("#0c1a3e", "#0e2046")[lv], ("#4468a0", "#6c90c0")[lv], lv)
        hs.fig(0, 190, 320, 320, trees, em=1)
    for x, y in ((14, 233), (18, 235), (21, 232.4), (26, 236), (17, 229), (30, 233.6), (9, 236.6)):
        hs.put(s.win(x, y, x + 1.6, y + 1.6), rgb8("#ffc860"), 1, 1)

    # slopes of snow, one below another, with the wood standing on them: far trunks in mist, nearer ones dark
    for lv, (y0, a1, a2, sd, cols, tk) in enumerate(((312, 7, 27, 0.4, ["#1c3870", "#34609c", "#6088bc"], "#1a3264"), (372, 8, 31, 2.0, ["#1c3a78", "#3c6cac", "#7aa4d4"], "#142a58"), (452, 7, 24, 0.9, ["#24468c", "#5484c4", "#a0c4ec"], "#0e204a"), (522, 6, 21, 2.6, ["#2c549c", "#6494d0", "#b4d4f4"], "#12285c"))):
        top = y0 + a1 * np.sin(X / a2 + sd) + 2.5 * np.sin(X / 9.0 + sd * 3)
        band = np.clip((top - Y) / 46.0, 0, 1)
        r = np.random.default_rng(60 + lv)
        for side_ in (0, 1) if lv else ():                                                # (the farthest is mist)
            x = -4.0 if side_ == 0 else 252.0
            while x < (76 if side_ == 0 else 324):
                wd = r.uniform(2.0, 3.8) + 0.7 * lv
                hgt = r.uniform(38, 60)
                foot_ = y0 + a1 * math.sin(x / a2 + sd) + 2.5 * math.sin(x / 9.0 + sd * 3)
                q = (Y - foot_ + hgt) / hgt * 6.0                                          # six skirts, each wider than the one above
                k_ = np.floor(np.clip(q, 0, 5.99))
                hw = (0.6 + 0.55 * k_ * wd * 0.62) * (0.45 + 0.75 * (q - k_)) * (1 + 0.16 * np.sin(k_ * 2.4 + x + (X > x)))
                tr = np.where(q < 5.4, np.abs(X - x) - hw, np.abs(X - x) - wd * 0.3)
                tr = np.maximum(tr, np.maximum(foot_ - hgt - Y, Y - foot_ - 2))
                hs.put(w, rgb8(tk), aa(tr), 1)
                hs.put(w, rgb8(cols[1]), 0.9 * aa(np.maximum(tr + 0.6, np.maximum(q - k_ - 0.30, X - x - 0.2))) * (q < 5.0) * (k_ > 0), 1)      # snow on the shoulders the moon sees
                x += r.uniform(12, 22) + 3 * lv
        del band
        d = top - Y
        hs.put(w, ramp(cols, steps(0.98 - (Y - top) / 40.0 + 0.16 * np.cos(X / a2 + sd), 4, 0.15)), aa(d), 1)
    # near firs, standing up either side, great and snow-laden
    for x, y, h, sd in ((-8, 474, 132, 1), (330, 480, 150, 2), (40, 430, 74, 3), (290, 408, 66, 4), (-2, 575, 104, 5), (324, 584, 116, 6), (301, 556, 46, 8)):
        bigfir(hs, x, y, h, sd)
    g = ground(X)
    d = Y - g
    hs.put(w, ramp(NIGHTSNOW, steps(0.95 - d / 15.0 + 0.16 * (F.noise(X, d, (26, 7), 5) - 0.5), 5, 0.1)), aa(-d))


def bigfir(hs, x, y, h, seed):
    """A fir of the wood: boughs that droop under their snow, one shelf over another."""
    rng = np.random.default_rng(seed)

    def draw(f):
        n = int(h / 14)
        for k in range(n):
            q = (n - 1 - k) / n
            wd = h * 0.30 * (1 - q * 0.93)
            yy = y - h * q
            for sg in (-1, 1) if k % 2 else (1, -1):
                j = rng.uniform(0.86, 1.12)
                L = wd * j
                f.blob([(x, yy - h * 0.12), (x + sg * L * 0.45, yy - h * 0.03), (x + sg * L, yy + 3.0), (x + sg * L * 0.86, yy + 6.0), (x + sg * L * 0.62, yy + 3.8), (x + sg * L * 0.4, yy + 6.6), (x + sg * L * 0.2, yy + 3.6), (x, yy + 6)],
                       ["#081830", "#0c2440", "#143450"], ink=0, r=4, n=3, k=4)
                f.blob([(x, yy - h * 0.12), (x + sg * L * 0.46, yy - h * 0.035), (x + sg * L * 0.98, yy + 2.4), (x + sg * L * 0.7, yy + 1.6), (x + sg * L * 0.5, yy + 2.6), (x + sg * L * 0.28, yy - 0.4), (x + sg * 1.0, yy - h * 0.02)],
                       ["#4c6ca8", "#88a8d4", "#d0e4f8"], ink=0, r=3, n=3, k=4, lt=(-0.3, -0.9))
        f.blob([(x - 2, y - h * 0.94), (x, y - h * 1.10), (x + 2, y - h * 0.94)], ["#88a8d4", "#d0e4f8"], ink=0, n=2, sharp=True)
    hs.firs |= hs.fig(max(0, x - h * 0.36), y - h * 1.2, min(320, x + h * 0.36), y + 10, draw, em=0.75)


# ------------------------------------------------------------------------------------------------ the tree itself --
def inwood(X, Y, seed=5, dark=0.0):
    """The hollow's far wall: old wood that flows upward, in folds, round knots."""
    wv = X + 6 * np.sin(Y / 46.0 + X / 70.0)
    g = F.grain(Y * 0.45, wv, seed, 3.2, 0.35)
    fold = 0.5 + 0.5 * np.sin(wv / 6.4 + 2.2 * np.sin(Y / 70.0) + 1.5 * F.noise(X, Y, (40, 90), seed))
    c = (X - 160) / 105.0
    t = 0.44 + 0.13 * (steps(g, 2, 0.1) - 0.5) + 0.15 * (fold - 0.5) - 0.16 * c * c - dark
    t = np.where(fold < 0.05, t - 0.13, t)
    return ramp(WOODIN, steps(t, 5, 0.1))


def trunk(hs):
    s = hs.s
    w = s.win(0, 200, 320, 720)
    X, Y = s.grid(w)
    a, b = side(Y), side(Y, True)
    earth = Y - ground(X) - 7
    # earth, with stones and small roots in it, frost at its top
    q = F.fbm(X, Y, (22, 9), 6, 3)
    d1, d2, k = F.cells(X, Y * 1.1, (17, 13), 9, 0.9)
    peb = d1 * 15 - 2.0 - 3.4 * k
    e = ramp(EARTH, steps(0.40 + 0.6 * (q - 0.5) - 0.0012 * (Y - 570), 4, 0.1))
    pb = ramp(["#2c2426", "#5c5048", "#94846c", "#c0b090"], steps(F.relief(peb, 4, (-0.4, -0.8)) + 0.1 * (k - 0.5), 4))
    hs.put(w, e, aa(-earth))
    hs.put(w, rgb8("#1a0c0a"), aa(-earth) * aa(peb - 0.9) * (k > 0.62))
    hs.put(w, pb, aa(-earth) * aa(peb) * (k > 0.62))
    s.shade(w, 0.5 * np.clip(1 - np.abs(earth) / 5.0, 0, 1) * (earth > 0))
    # the wood that is cut: bark, then pale rings running with the grain, then the hollow
    body = np.maximum(a - X, X - b)
    body = np.maximum(body, 222 - Y)
    dep = np.minimum(X - a, b - X)
    op = opened(X, Y)
    ridge = F.noise(X + 5 * np.sin(Y / 24.0), Y, (6.0, 34.0), 21)
    bark = ramp(BARK, steps(0.60 + 0.75 * (ridge - 0.5) - 0.30 * (np.abs(ridge - 0.5) < 0.045) - 0.03 * (dep - 3) * (X < 160) - 0.18 * (X > 160), 5, 0.1))
    rg = np.mod(-op + 1.0 * np.sin(Y / 21.0), 4.4)
    sap = ramp(SAP, steps(0.74 - 0.30 * (rg < 1.0) + 0.030 * op, 5, 0.1))
    hs.put(w, bark, aa(body))
    hs.put(w, sap, aa(body) * aa(op))
    s.paint(w, rgb8("#1a0a0a"), aa(np.abs(op) - 0.7) * aa(body))
    ins = op + 11.5 + 1.5 * np.sin(Y / 14.0) + 0.9 * np.sin(Y / 5.3)
    hs.put(w, inwood(X, Y), aa(body) * aa(ins))
    s.paint(w, rgb8("#1c0a08"), aa(np.abs(ins) - 0.8) * aa(body))
    s.shade(w, 0.62 * np.clip(1 + ins / 17.0, 0, 1) * (ins < 0) * (body < 0))
    # bark's plates, on the outside edge: snow lies on their shoulders
    for y in np.arange(262, 556, 13.7):
        for r in (0, 1):
            x = float(side(y, bool(r)))
            sg = 1 if r else -1
            if hash1(y, 3 + r) > 0.35:
                hs.fig(x - 9, y - 7, x + 9, y + 9, lambda f: f.blob([(x - sg * 1.5, y - 3), (x + sg * 3.4, y - 1.4), (x + sg * 4.6, y + 2.6), (x + sg * 1.4, y + 2.4), (x - sg * 1.5, y + 3.4)], NIGHTSNOW, r=3, n=4, ink=0), em=0.5)


def floors(hs):
    """Two floors of split logs across the trunk, their round ends toward us, and the ceiling of the hall."""
    s = hs.s
    for y, seed in ((FL1, 3), (FL2, 8)):
        a, b = float(side(y)) + WALL - 3, float(side(y, True)) - WALL + 3
        w = s.win(a, y - 9, b, y + 14)
        X, Y = s.grid(w)
        q = np.mod((X - 160) / (1 + (Y - y) / 30.0) + 400, 15.0)
        t = 0.62 - 0.4 * (q < 1.0) + 0.24 * (F.grain((X - 160) * 1.0, (Y - y) * 5, seed) - 0.5)
        hs.put(w, ramp(HONEY, steps(t, 5)), aa(y - 6 - Y) * aa(Y - y))
        s.shade(w, 0.5 * np.clip(1 - (Y - y + 6) / 3.0, 0, 1) * (Y > y - 6))
        n = int((b - a) / 13.2)
        for i in range(n + 1):
            x = a + 6 + i * (b - a - 12) / n
            ww = s.win(x - 8, y - 2, x + 8, y + 13)
            XX, YY = s.grid(ww)
            rgb, al, _ = rings(XX, YY, (x, y + 5.0), 6.6 + 0.6 * math.sin(i * 2.1), seed=i + seed)
            hs.put(ww, rgb, al)
        w = s.win(a - 2, y + 9, b + 2, y + 40)
        X, Y = s.grid(w)
        s.shade(w, 0.62 * np.clip(1 - (Y - y - 10) / 17.0, 0, 1) * (Y > y + 10) * (X > a) * (X < b))


def raw(hs, path, crop=(0, 0, 320, 720), scale=3, m="eve"):
    """The painting as it is lit, before it has a palette: the quick look."""
    from PIL import Image
    X, Y = hs.s.grid()
    L = light(X, Y, m)
    e = hs.em[..., None]
    im = F.Scene.down(np.clip(hs.s.rgb * (L * (1 - e) + e), 0, 1))
    x0, y0, x1, y1 = crop
    im = im[int(y0 / 1.2):int(y1 / 1.2), int(x0):int(x1)]
    q = Image.fromarray((im * 255).astype(np.uint8))
    q.resize((q.size[0] * scale, int(q.size[1] * scale * 1.2)), Image.NEAREST).save(path)


# ---------------------------------------------------------------------------------------------------- the crown --
def bough(f, pts, r0, r1, seed=1, snow=3.4, k=7, bias=0.0):
    """A limb of old oak: ridged bark running along it, and the snow that lies on top."""
    p = curve(pts, k)
    q = np.array(p)
    m = max(r0, r1) + 6
    ln = float(np.hypot(*(q[1:] - q[:-1]).T).sum())
    sl = f.box(q[:, 0].min() - m, q[:, 1].min() - m, q[:, 0].max() + m, q[:, 1].max() + m)
    if sl is None:
        return
    X, Y = f.X[sl], f.Y[sl]

    def field(dy):
        d, u, sd = F.along(X, Y + dy, p)
        rr = r0 + (r1 - r0) * np.clip(u / ln, 0, 1) ** 0.8 + 0.7 * np.sin(u / 5.0 + seed) + 0.5 * np.sin(u / 2.3)
        return d - rr, u, sd, rr
    d, u, sd, rr = field(0.0)
    f.lay(sl, rgb8("#0c0814"), aa(d - 1.0))
    ridge = F.noise(u + 40 * seed, sd * 3.0 + 2.0 * np.sin(u / 11.0), (26.0, 6.5), seed)
    t = F.relief(d, float(max(r1, 2.5)) * 1.1, (-0.35, -0.8)) * 0.85 + 0.16 + 0.42 * (ridge - 0.5) + bias
    f.lay(sl, ramp(BARK, steps(t, 5, 0.1)), aa(d))
    if snow:
        du, dd = field(snow)[0], field(-snow * 0.55)[0]
        bump = 1.1 * (F.noise(u, u * 0, 7.0, seed + 3) - 0.35)
        ds = np.maximum(du - bump * 2.0, -dd)
        f.lay(sl, ramp(NIGHTSNOW, steps(0.92 - 0.16 * np.clip(-du, 0, 6) + 0.12 * (F.noise(u, sd, (12, 3), seed) - 0.5), 5, 0.3)), aa(ds))
        f.al[sl] = np.maximum(f.al[sl], aa(ds))


def icicles(f, x0, x1, fy, seed, n=6, big=9.0):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rng.uniform(0.2, 0.8)) / n
        L = big * rng.uniform(0.45, 1.0)
        y = fy(x)
        f.blob([(x - 1.5, y - 1.5), (x + 1.5, y - 1.5), (x + 0.5, y + L * 0.6), (x, y + L), (x - 0.7, y + L * 0.5)], ["#5c84c0", "#a8ccec", "#f0fcff"], sharp=True, r=1.5, n=3, ink=0.4, line="#24407c")


def crown(hs):
    """The great limbs, bare and snow-laden; the trunk's top from outside, and the owl's front door in it."""
    s = hs.s

    def far(f):
        for pts, a, b, sd in (([(150, 150), (128, 108), (120, 70), (100, 34), (92, -6)], 8, 2.4, 3), ([(120, 76), (140, 48), (146, 18), (158, -4)], 4.0, 1.2, 4), ([(182, 150), (196, 108), (222, 78), (232, 40), (256, 4)], 8.5, 2.2, 5),
                              ([(226, 66), (206, 40), (204, 14)], 3.4, 1.0, 6), ([(232, 42), (262, 30), (286, 34)], 2.8, 0.8, 7), ([(112, 52), (84, 40), (64, 44)], 2.6, 0.8, 8)):
            bough(f, pts, a, b, sd, snow=2.2)
        for pts in ([(100, 34), (88, 22), (82, 8)], [(146, 18), (138, 6), (138, -4)], [(94, 10), (106, 2)], [(204, 24), (192, 14), (188, 2)], [(262, 30), (272, 20), (276, 10)], [(284, 34), (298, 28)], [(76, 41), (66, 30)], [(244, 22), (238, 8)], [(66, 44), (54, 52)]):
            f.stroke(pts, 1.7, "#1a1220")
            f.stroke([(x - 0.3, y - 1.1) for x, y in pts], 0.8, "#88a8d4")
    hs.fig(40, 0, 320, 160, far)

    def near(f):
        # the two great arms, and the bole
        bough(f, [(112, 214), (92, 176), (62, 152), (30, 146), (-12, 120)], 22, 9, 11, snow=5.0)
        bough(f, [(46, 149), (28, 122), (20, 96), (2, 78)], 6.0, 2.0, 12, snow=2.8)
        bough(f, [(66, 154), (50, 172), (24, 178), (2, 190)], 5.4, 1.6, 13, snow=2.8)
        bough(f, [(206, 210), (226, 172), (256, 160), (290, 158), (330, 142)], 23, 11, 14, snow=5.6)
        bough(f, [(276, 157), (292, 126), (296, 98), (316, 78)], 6.0, 2.2, 15, snow=2.8)
        bough(f, [(254, 164), (270, 184), (296, 190), (322, 206)], 5.6, 1.8, 16, snow=2.8)
        for pts in ([(20, 98), (30, 84), (28, 70)], [(8, 84), (4, 66)], [(296, 100), (284, 86), (284, 74)], [(308, 86), (318, 92)], [(24, 178), (14, 170)], [(296, 190), (308, 184)]):
            f.stroke(pts, 2.2, "#150e1a")
            f.stroke([(x - 0.3, y - 1.3) for x, y in pts], 1.0, "#a8c4e4")
    hs.fig(0, 60, 320, 236, near)

    w = s.win(52, 130, 266, 304)
    X, Y = s.grid(w)
    a = np.interp(Y, (130, 150, 172, 196, 220, 240), (138, 126, 104, 88, 78, 72)) + 1.6 * np.sin(Y / 7.0) + 1.2 * np.sin(Y / 3.1)
    b = np.interp(Y, (130, 150, 172, 196, 220, 240), (190, 198, 216, 232, 242, 250)) + 1.6 * np.sin(Y / 8.0 + 2) + 1.2 * np.sin(Y / 3.6)
    q_ = smooth(212, 236, Y)
    a, b = a * (1 - q_) + side(Y) * q_, b * (1 - q_) + side(Y, True) * q_
    foot = Y + opened(X, Y)                                                             # down to the arch where it was opened
    foot = np.where(Y > 300, Y - 9, foot)
    top = 150 + 13 * np.exp(-((X - 166) / 15.0) ** 2) - 9 * np.exp(-((X - 142) / 9.0) ** 2) - 9 * np.exp(-((X - 190) / 9.0) ** 2)
    d = np.maximum(np.maximum(np.maximum(a - X, X - b), Y - foot), top - Y)
    u = (X - (a + b) / 2) / (b - a) * 2
    ridge = F.noise(X * 1.0 + 5 * np.sin(Y / 24.0) + u * 6, Y, (6.0, 34.0), 21)
    crack = np.abs(ridge - 0.5) < 0.045
    t = 0.60 - 0.34 * u * np.abs(u) - 0.10 * u + 0.75 * (ridge - 0.5) - 0.30 * crack - 0.20 * (np.mod(Y + 9 * hash1(np.floor(X / 6.0), 3), 27) < 1.2)
    hs.put(w, rgb8("#0c0814"), aa(np.maximum(np.maximum(np.maximum(a - 1 - X, X - b - 1), Y - foot), top - 1 - Y)) * (Y < 246))
    hs.put(w, ramp(BARK, steps(t, 5, 0.1)), aa(d) * smooth(262, 244, Y))
    sn = np.maximum(np.abs(X - 166) - 17, np.maximum(top - 5 + 0.012 * (X - 166) ** 2 - Y, Y - top - 3.0 + 0.010 * (X - 166) ** 2))
    hs.put(w, ramp(NIGHTSNOW, steps(0.95 - (Y - top + 4) / 12.0, 5, 0.3)), aa(sn))
    def door(f):
        ox, oy = OWL
        # moss and snow round the hole, the swollen lip of bark, and the dark warm room
        f.blob([(ox - 27, oy + 6), (ox - 25, oy - 14), (ox - 13, oy - 29), (ox + 2, oy - 32), (ox + 17, oy - 27), (ox + 27, oy - 11), (ox + 28, oy + 8), (ox + 20, oy + 25), (ox - 2, oy + 30), (ox - 20, oy + 24)], BARK, r=7, n=5, k=8, bias=0.08, ink=1.2, line="#0c0814")
        f.blob([(ox - 20, oy + 6), (ox - 18, oy - 12), (ox - 9, oy - 23), (ox + 2, oy - 25), (ox + 13, oy - 20), (ox + 20, oy - 8), (ox + 20.5, oy + 8), (ox + 14, oy + 20), (ox - 1, oy + 22), (ox - 15, oy + 18)], ["#1c0c0a", "#46200f", "#7c4218", "#b4702c"], ink=1.2, n=5, k=8,
               tone=lambda X, Y, d: 0.86 - np.hypot(X - ox - 13, Y - oy - 4) / 38.0 + 0.05 * np.sin(np.arctan2(Y - oy, X - ox) * 7 + d * 0.4) - 0.10 * (np.mod(d, 5.5) < 0.9))
        for x, y, r in ((-24, -17, 4), (-28, -8, 3.4), (24, -18, 3.6), (29, 4, 3.2), (-26, 13, 3.6), (20, 25, 3.2)):
            f.oval((ox + x, oy + y), r * 1.3, r, MOSS, r=r, n=4, ink=0)
        # a sill of wood, with a rag rug hung on it
        f.blob([(ox - 25, oy + 17), (ox + 26, oy + 16), (ox + 27, oy + 22), (ox - 26, oy + 23)], HONEY, sharp=True, r=3, n=5, bias=-0.05)
        f.blob([(ox - 27, oy + 14), (ox - 14, oy + 13.4), (ox - 10, oy + 16), (ox - 14, oy + 18.4), (ox - 27, oy + 18)], NIGHTSNOW, r=3, n=4, ink=0)
        f.blob([(ox + 20, oy + 14), (ox + 28, oy + 13), (ox + 29, oy + 17), (ox + 21, oy + 17.6)], NIGHTSNOW, r=3, n=4, ink=0)
        # its lintel of snow
        f.blob([(ox - 24, oy - 19), (ox - 16, oy - 29), (ox - 3, oy - 35), (ox + 11, oy - 33), (ox + 23, oy - 23), (ox + 20, oy - 20.6), (ox + 10, oy - 27), (ox - 2, oy - 29.6), (ox - 13, oy - 24)], NIGHTSNOW, r=4, n=5, ink=0.6, line="#26346c", lt=(-0.4, -0.9))
    ox, oy = OWL
    hs.fig(ox - 34, oy - 40, ox + 34, oy + 34, door)
    ww = s.win(ox - 21, oy - 26, ox + 21, oy + 23)
    XX, YY = s.grid(ww)
    q = F.poly(XX, YY, curve([(ox - 20, oy + 6), (ox - 18, oy - 12), (ox - 9, oy - 23), (ox + 2, oy - 25), (ox + 13, oy - 20), (ox + 20, oy - 8), (ox + 20.5, oy + 8), (ox + 14, oy + 16), (ox - 1, oy + 16), (ox - 15, oy + 16)], 8, closed=True))
    hs.em[ww] = np.maximum(hs.em[ww], 0.9 * aa(q))

    def hangings(f):
        icicles(f, 222, 318, lambda x: float(np.interp(x, (222, 256, 290, 320), (192, 178, 172, 160))), 3, 11, 13)
        icicles(f, 4, 88, lambda x: float(np.interp(x, (4, 30, 62, 90), (136, 156, 166, 192))), 5, 9, 12)
        # a ball of mistletoe, on a red ribbon's bow
        x, y = 38.0, 176.0
        f.stroke([(x, y - 21), (x, y - 9)], 1.4, "#b81c24")
        rng = np.random.default_rng(4)
        for i in range(34):
            a_, r = rng.uniform(0, TAU), rng.uniform(1, 9.5) ** 1.0
            cx, cy = x + r * math.cos(a_), y + r * 0.92 * math.sin(a_)
            an = math.degrees(a_) + rng.uniform(-40, 40)
            f.oval((cx, cy), 4.0, 1.55, (GREEN, MOSS)[i % 2], turn=an, r=1.6, n=4, ink=0.6, bias=0.12 - 0.02 * r)
        for i in range(8):
            a_, r = rng.uniform(0, TAU), rng.uniform(1, 8)
            f.oval((x + r * math.cos(a_), y + r * math.sin(a_)), 1.35, 1.35, "#fffbe8", ink=0.5, line="#4c5838")
        C.ribbon(f, x, y - 10, 0.75, RED)
    hs.fig(0, 130, 320, 210, hangings)
    # a thin old moon, low at the left, out of the lights' way
    ww = s.win(268, 40, 310, 84)
    XX, YY = s.grid(ww)
    m = np.maximum(F.circle(XX, YY, (287, 60), 11.0), -F.circle(XX, YY, (291.6, 57.4), 10.4))
    halo = np.clip(1 - np.hypot(XX - 285, YY - 61) / 21.0, 0, 1) ** 2
    s.glow(ww, 0.35 * steps(halo, 6, 0.4) * (hs.em[ww] > 0.95), (0.7, 0.8, 1.0))
    hs.put(ww, ramp(["#c8c8b8", "#fff6d8", "#ffffff"], steps(0.8 - (XX - 280) / 30.0, 3)), aa(m) * (hs.em[ww] > 0.95), 1)


# ----------------------------------------------------------------------------------------------------- the aurora --
NA, NH, NP = 16, 7, 16                   # frames; heights and phases: 112 colours, exact


def curtains(X, Y):
    """-> (height 0..NH-1, or -1 where there is none; phase 0..1). Two folds of light, one before the other, in rays a pixel wide;
    a height falls into the next through a dither, the foot is soft, and a veil thins out above."""
    best = np.full(X.shape, -1.0, np.float32)
    ph = np.zeros(X.shape, np.float32)
    col = np.floor(X)
    for base, amp, wl, tall, sp, off, lean in ((118, 15, 118.0, 100, 74.0, 0.0, 0.0), (74, 12, 86.0, 68, -58.0, 0.4, 0.0)):
        x = X + lean * (base - Y)                                                     # rays lean
        one = F.hash2(np.floor(x), 0 * x, 31 + int(off * 10))                           # each its own
        fold = amp * np.sin(TAU * x / wl + off * 6) + 0.45 * amp * np.sin(TAU * x / (wl * 0.43) + off * 11)
        foot = base + fold + 5 * (F.noise(x, x * 0, 7.0, 3) - 0.5) + 2.6 * (one - 0.5)
        reach = tall * (0.55 + 0.45 * F.noise(x, x * 0, 19.0, int(5 + off * 10))) * (0.74 + 0.18 * F.noise(x, x * 0, 4.2, 9) + 0.16 * one)
        v = (foot - Y) / reach                                                       # 0 at its bright foot, 1 where it is gone
        h = np.where(v < 0, 1 + v * 9.0, (1 - np.clip(v, 0, 1)) ** 1.12)
        f = x / sp + 0.9 * F.noise(x, x * 0, 5.0, 11) + 0.35 * np.sin(TAU * x / wl) + 0.17 * (one - 0.5)
        m = h > best
        ph = np.where(m, f, ph)
        best = np.where(m, h, best)
    j, i = np.floor(Y / 1.2).astype(int) % 4, col.astype(int) % 4
    lev = np.floor(np.clip(best, 0, 0.999) * (NH + 0.5) - 0.5 + (F.BAYER4[j, i] - 0.5) * 0.72)
    lev = np.where(best <= 0.0, -1, np.clip(lev, -1, NH - 1))
    return lev, np.mod(ph, 1.0)


def auroracolour(lev, p):
    """A height's colour when its phase is p: green fire at the foot, teal, blue, violet, a breath of rose at the tips."""
    glow = ramp(["#3c2470", "#6a3c9c", "#3458b4", "#1c90b4", "#20c098", "#48ec88", "#d0ffb4"], lev / (NH - 1.0))
    wave = 0.5 + 0.34 * np.cos(TAU * p) + 0.20 * np.cos(TAU * (2 * p + 0.2))
    k = np.clip(0.10 + 0.92 * wave, 0, 1) * np.array([0.22, 0.38, 0.54, 0.68, 0.82, 0.94, 1.0], np.float32)[np.clip(lev, 0, NH - 1).astype(np.int32)]
    base = np.array([0.030, 0.060, 0.175], np.float32)
    return base * (1 - 0.75 * k[..., None]) + glow * k[..., None]


def aurora(hs):
    s = hs.s
    win = s.win(0, 0, 320, 170)
    X, Y = s.grid(win)
    # whole world pixels, so that its histories are exact
    Xp, Yp = np.floor(X) + 0.5, np.floor(Y / 1.2) * 1.2 + 0.6
    lev, ph = curtains(Xp, Yp)
    pq = np.floor(ph * NP) / NP
    open_ = F.Scene.down((hs.em[win] > 0.97).astype(np.float32)) > 0.99
    free = np.zeros((s.h, 320), bool)
    free[F.Scene.small(win)] = open_ & (F.Scene.down((lev >= 0).astype(np.float32)) > 0.5)
    moon = F.Scene.down((np.hypot(X - 287, Y - 60) < 11.4).astype(np.float32)) > 0.1
    free[F.Scene.small(win)] &= ~moon

    def fn(X_, Y_, k):
        s.now = "aurora"
        return auroracolour(np.maximum(lev, 0), pq - k / NA), (lev >= 0).astype(np.float32)
    s.animate("aurora", win, fn, NA, NH * NP, 440, zone="top", free=free)
    # what the plate shows there is its first frame, for the painter's quick look
    hs.first = (win, auroracolour(np.maximum(lev, 0), pq), (lev >= 0) & np.repeat(np.repeat(free[F.Scene.small(win)], SS, 0), SS, 1))


# ----------------------------------------------------------------------------------------------- small things, many --
def woodlimb(f, pts, r0, r1, seed=1, cols=WOODIN, bias=0.0, lt=(0.4, -0.8), n=6, ink=1.0):
    """A root or a rib of the tree's own wood: round, with grain that runs along it."""
    p = curve(pts, 7) if len(pts) > 2 else list(pts)
    q = np.array(p)
    ln = float(np.hypot(*(q[1:] - q[:-1]).T).sum())
    m = max(r0, r1) + 2

    def fn(X, Y):
        d, u, _ = F.along(X, Y, p)
        return d - (r0 + (r1 - r0) * np.clip(u / ln, 0, 1)) - 0.5 * np.sin(u / 7.0 + seed)

    def tone(X, Y, d):
        _, u, sd = F.along(X, Y, p)
        g = F.noise(u + 60 * seed, sd * 2.6 + 1.6 * np.sin(u / 13.0), (22.0, 4.6), seed)
        return F.relief(d, max(r1, 2.4) * 1.1, lt) * 0.9 + 0.08 + 0.40 * (g - 0.5) + bias
    return f.shape(fn, (q[:, 0].min() - m, q[:, 1].min() - m, q[:, 0].max() + m, q[:, 1].max() + m), cols, tone=tone, n=n, ink=ink)


def fungus(f, x, y, w, sg, k=1.0):
    """A bracket on the wall, a step of the stair: w wide, growing out toward the side sg."""
    f.blob([(x - sg * w * 0.42, y - 1.4 * k), (x - sg * w * 0.1, y - 3.6 * k), (x + sg * w * 0.42, y - 2.6 * k), (x + sg * w * 0.56, y + 0.4 * k), (x + sg * w * 0.36, y + 3.8 * k), (x, y + 6.0 * k), (x - sg * w * 0.36, y + 5.4 * k)],
           ["#4a2414", "#8c5028", "#c88a50", "#f0c890"], r=4 * k, n=4, k=6, bias=-0.05)
    o = f.oval((x + sg * w * 0.05, y - 0.6 * k), w * 0.50, 3.4 * k, FUNG, n=5, ink=0.8, tone=lambda X, Y, d: 0.62 - 0.30 * (np.mod(np.hypot((X - x + sg * w * 0.42) * 0.55, (Y - y) * 2.2) - 1.0, 4.2) < 1.3) + 0.014 * sg * (X - x) - 0.04 * (Y - y))
    f.stroke([(x - w * 0.46, y + 0.4 * k), (x, y + 2.9 * k), (x + w * 0.46, y + 0.4 * k)], 0.9, "#fff4d8", into=o, ends=1)


def candle(f, x, y, h=9.0, cup=True, w=1.9):
    """Its wax in an acorn's cup; -> where its flame stands."""
    if cup:
        f.blob([(x - 4.6, y - 3.4), (x + 4.6, y - 3.4), (x + 3.4, y - 0.4), (x, y + 0.6), (x - 3.4, y - 0.4)], ["#3c1c0c", "#7c4820", "#b87c3c", "#e4b468"], r=3, n=4, k=4, ink=0.9)
        for a in (-2.4, 0, 2.4):
            f.stroke([(x + a - 0.9, y - 2.4), (x + a + 0.9, y - 1.0)], 0.7, "#5a3014")
    f.shape(lambda X, Y: F.box(X, Y, x - w, y - 3 - h, x + w, y - 2.6, 0.8), (x - w, y - 3 - h, x + w, y - 2), CREAM, r=w * 1.2, n=4, ink=0.9, g=(0, -0.03, x, y - 6))
    f.oval((x + w * 0.7, y - 1.4 - h * 0.8), 0.8, 1.9, "#fffaea", ink=0.5)
    f.stroke([(x, y - 3 - h), (x + 0.2, y - 5.2 - h)], 0.8, "#301010")
    return (x + 0.2, y - 5.0 - h)


def jar(f, x, y, w, h, cols, lid=("#7c1c1c", "#c43830", "#f07858"), label=None, full=0.8, cloth=True, bits=None):
    """A stoppered glass with something good in it."""
    o = f.blob([(x - w * 0.36, y - h), (x + w * 0.36, y - h), (x + w * 0.5, y - h * 0.82), (x + w * 0.5, y - h * 0.08), (x + w * 0.4, y), (x - w * 0.4, y), (x - w * 0.5, y - h * 0.08), (x - w * 0.5, y - h * 0.82)], ["#3c5058", "#7c98a0", "#c0d8d8"], r=2.4, n=3, k=4, ink=0.9)
    f.shape(lambda X, Y: F.box(X, Y, x - w * 0.42, y - h * full, x + w * 0.42, y - 1.0, 1.2), (x - w / 2, y - h * full, x + w / 2, y), cols, r=w * 0.4, n=4, ink=0, into=o)
    if bits:
        rng = np.random.default_rng(int(x * 7 + y))
        for _ in range(int(w * h / 14)):
            f.oval((x + rng.uniform(-0.36, 0.36) * w, y - rng.uniform(0.1, full - 0.08) * h), 1.3, 1.2, bits, r=1.2, n=3, ink=0.5, into=o)
    if label:
        f.shape(lambda X, Y: F.box(X, Y, x - w * 0.30, y - h * 0.56, x + w * 0.30, y - h * 0.22, 0.5), (x - w / 2, y - h * 0.6, x + w / 2, y - h * 0.2), "#fff0cc", ink=0.5, line="#8c5830")
        f.oval((x, y - h * 0.39), w * 0.13, h * 0.08, label, ink=0)
    f.stroke([(x - w * 0.36, y - h * 0.78), (x - w * 0.38, y - h * 0.3)], 0.9, "#f4ffff", alpha=0.8)
    if cloth:
        f.blob([(x - w * 0.52, y - h * 0.90), (x - w * 0.40, y - h - 1.6), (x, y - h - 2.8), (x + w * 0.40, y - h - 1.6), (x + w * 0.52, y - h * 0.90), (x + w * 0.24, y - h * 0.96), (x, y - h * 0.90), (x - w * 0.24, y - h * 0.96)], list(lid), r=2, n=3, k=4, ink=0.8)
        f.stroke([(x - w * 0.38, y - h - 0.2), (x, y - h + 0.6), (x + w * 0.38, y - h - 0.2)], 0.9, "#f8d880")


def acorn(f, x, y, k=1.0, turn=0.0, cap=True):
    P = At((x, y), turn, k)
    f.blob(P([(-3, -1.5), (3, -1.5), (3.2, 1.6), (1.6, 4.4), (0, 5.8), (-1.6, 4.4), (-3.2, 1.6)]), ["#6a3410", "#b06a20", "#e0a040", "#fce090"], r=2.6 * k, n=4, ink=0.8, k=4)
    if cap:
        f.blob(P([(-3.8, -1.0), (-3, -3.8), (0, -5), (3, -3.8), (3.8, -1.0), (0, 0.0)]), ["#3c1c0c", "#744420", "#a87840"], r=2 * k, n=3, ink=0.8, k=4)
        f.stroke(P([(0, -4.8), (0.6, -6.8)]), 1.1 * k, "#3c1c0c")


def leafbunch(f, x, y, cols, n=7, r=8.0, seed=1):
    """A bundle of dried herbs hung head down."""
    rng = np.random.default_rng(seed)
    f.stroke([(x, y - 5), (x, y + 2)], 1.4, "#e8c078")
    for i in range(n):
        a = (i / (n - 1.0) - 0.5) * 1.3
        L = r * rng.uniform(1.2, 1.7)
        x1, y1 = x + math.sin(a) * L * 0.8, y + math.cos(a) * L
        f.stroke([(x, y), ((x + x1) / 2 + rng.uniform(-1, 1), (y + y1) / 2), (x1, y1)], 0.9, cols[0])
        for t in (0.45, 0.65, 0.85, 1.0):
            f.oval((x + (x1 - x) * t + rng.uniform(-1.4, 1.4), y + (y1 - y) * t), 1.9, 1.2, list(cols), turn=rng.uniform(20, 160), r=1.2, n=3, ink=0.35)
    f.stroke([(x - 2, y + 0.4), (x + 2, y + 0.4)], 1.8, "#c03828")


def stocking(f, x, y, k, cols, cuff=WHITE, stripe=None, full=False, seed=0, patch=False, gift=None, sg=1):
    """Hung by its loop at (x, y); full: lumpy, and something looks out of the top."""
    P = At((x, y), 0, k, sg)
    if full and gift:
        gift(f, P, k)
    b = 1.0 if full else 0.0
    leg = P([(-4.4 - b * 0.7, 3), (4.4 + b * 0.9, 3), (5 + b * 1.6, 11), (4.8 + b, 17), (8.4 + b, 19.6), (10 + b, 23.4), (7.6 + b, 26.6), (1, 27 + b), (-4.4 - b, 25), (-5.6 - b, 20), (-4.8 - b * 1.6, 11)])

    def tone(X, Y, d):
        t = F.relief(d, 3.6 * k, f.lt) * 0.85 + 0.10
        if stripe:
            t = t * 1.0
        return t + (0.10 * np.sin((X * 0.9 + Y * 1.3) / k) if full else 0)
    o = f.blob(leg, cols, tone=tone, n=4, ink=0.9, k=5)
    if stripe:
        for i in range(4):
            q = 6.4 + 5.0 * i
            f.stroke(P([(-7, q), (0, q + 0.8), (8, q)]), 2.2 * k, stripe, into=o)
    else:
        for i in range(3):
            q = 8.6 + 5.6 * i
            f.stroke(P([(-6, q), (-3, q + 1.4), (0, q), (3, q + 1.4), (6, q)]), 0.8 * k, cols[-1], into=o, k=2, alpha=0.75)
    f.oval(P(-3.4 - b, 23), 3.6 * k, 3.2 * k, list(cuff), r=2.4 * k, n=3, ink=0, into=o, bias=-0.18)
    f.oval(P(8.6 + b, 23.4), 3.0 * k, 3.6 * k, list(cuff), r=2.4 * k, n=3, ink=0, into=o, bias=-0.12)
    if patch:
        f.blob(P([(-3, 11), (1.6, 10.4), (2.2, 15), (-2.4, 15.6)]), ["#3c5c94", "#6c94c8"], sharp=True, n=2, ink=0.6, line="#f8e8b0")
    f.shape(lambda X, Y: F.box(X, Y, x - 6.2 * k, y - 0.4 * k, x + 6.2 * k, y + 5.0 * k, 1.8 * k), (x - 7 * k, y - k, x + 7 * k, y + 6 * k), list(cuff), r=2.4 * k, n=4, ink=0.9)
    f.stroke([(x - sg * 4.4 * k, y + 0.4), (x - sg * 5 * k, y - 3.0 * k), (x - sg * 3.4 * k, y - 0.4)], 0.9, "#f0d090")


# --------------------------------------------------------------------------------------------------------- the hall --
def hall(hs):
    s = hs.s
    # the floor: broad boards, worn; and a round mat of plaited rushes
    w = s.win(0, HALL - 4, 320, 720)
    X, Y = s.grid(w)
    inside = np.maximum(side(Y) + WALL - 2 - X, X - side(Y, True) + WALL - 2)
    z = (Y - HALL + 30) / 52.0
    u = (X - 160) / z
    j = np.floor(u / 23.0)
    v = np.mod(u, 23.0)
    g = F.grain(170 / z + 60 * hash1(j, 3), v + 30 * j, 6, 2.6, 0.6)
    t = 0.46 + 0.20 * (hash1(j, 8) - 0.5) + 0.16 * (steps(g, 2, 0.1) - 0.5) - 0.40 * (v < 1.0) + 0.10 * ((v > 1.0) & (v < 2.1))
    fl = np.maximum(inside, HALL + 1.5 * np.sin(X / 17.0) - Y)
    hs.put(w, ramp(HONEY, steps(t, 6, 0.2)), aa(fl))
    s.shade(w, 0.62 * np.clip(1 - (Y - HALL) / 8.0, 0, 1) * (fl < 0))
    w = s.win(84, 680, 236, 720)
    X, Y = s.grid(w)
    c, ax, ay = (160.0, 703.0), 72.0, 15.5
    q = np.hypot((X - c[0]) / ax, (Y - c[1]) / ay)
    a = np.arctan2((Y - c[1]) / ay, (X - c[0]) / ax)
    k = np.floor(q * 7)
    v = q * 7 - k
    pl = np.mod(a * (k + 1.5) * 4.6 / TAU * 6 + v * np.where(np.mod(k, 2) == 0, 1, -1), 1.0)
    t = 0.60 - 0.30 * (np.abs(v - 0.5) > 0.38) - 0.22 * (pl < 0.22)
    rgb = ramp(["#3c2c10", "#7c6428", "#b89c4c", "#e4d088"], steps(t, 4, 0.3))
    for kk, cc in ((5, RED), (2, GREEN)):
        rgb = np.where((k == kk)[..., None], ramp(cc, steps(t - 0.06, 4, 0.3)), rgb)
    s.shade(w, 0.45 * np.clip(1 - (np.hypot((X - c[0]) / ax, (Y - c[1] - 2) / ay) - 1) * ay / 2.4, 0, 1) * (q > 1))
    hs.put(w, rgb, aa((q - 1) * ay))

    def ribs(f):
        # roots that hold the hall up, and arch over it
        woodlimb(f, [(31, 676), (34, 610), (48, 548), (86, 506), (140, 490), (176, 486)], 9, 5, 3, bias=0.02)
        woodlimb(f, [(294, 676), (288, 604), (270, 548), (240, 512), (204, 494), (176, 488)], 9.5, 5, 5, bias=0.02)
        woodlimb(f, [(48, 548), (66, 530), (70, 500), (64, 484)], 5, 4, 7)
        woodlimb(f, [(272, 552), (258, 524), (258, 498), (264, 484)], 5, 4, 8)
        for x, y, r in ((40, 588, 3.0), (282, 580, 3.2), (104, 500, 2.4), (226, 505, 2.6)):       # knots
            f.oval((x, y), r, r * 1.25, ["#2a120c", "#6a3c20", "#a87440"], r=r, n=3, ink=0.6)
            f.oval((x, y), r * 0.45, r * 0.6, "#1a0a08", ink=0)
        for x, y, r in ((33, 664, 5), (40, 672, 4), (291, 668, 5), (283, 674, 4), (30, 640, 3)):                                          # moss at their feet
            f.oval((x, y), r * 1.6, r, MOSS, r=r, n=4, ink=0, bias=-0.1)
    hs.fig(18, 478, 306, 690, ribs, shadow=(0, 5, 0.45))


def hearth(hs):
    """River stones and clay, built into a root; a great bracket fungus for a mantel."""
    s = hs.s
    x0, y0, x1, y1 = OPEN
    w = s.win(18, 478, 126, 712)
    X, Y = s.grid(w)
    b = F.poly(X, Y, curve([(30, 696), (28, 650), (34, 622), (48, 606), (68, 600), (90, 606), (103, 622), (108, 650), (107, 696)], 7, closed=True))
    pipe = F.poly(X, Y, curve([(53, 616), (55, 580), (58, 540), (56, 480), (82, 480), (80, 540), (83, 580), (86, 616)], 6, closed=True))
    body = np.minimum(b, pipe)
    s.shade(w, 0.55 * np.clip(1 - np.minimum(F.poly(X, Y, curve([(34, 696), (34, 650), (40, 622), (72, 602), (110, 624), (115, 650), (114, 700)], 6, closed=True)), 99) / 7, 0, 1))
    st = C.stones(X, Y, (12.5, 10.0), 41, (0.2, 0.55))
    hs.put(w, rgb8("#1a0c0c"), aa(body - 1.0))
    hs.put(w, st, aa(body))
    s.shade(w, 0.5 * np.clip(1 + pipe / 9.0, 0, 1) * (pipe < 0) * (Y < 606) + 0.35 * np.clip(1 + b / 8.0, 0, 1) * (b < 0) * (Y > 600))
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    ay = y0 + 16
    q = np.hypot((X - cx) / r, (Y - ay) / 17.0)
    ar = np.maximum(np.where(Y < ay, (q - 1) * 18, np.abs(X - cx) - r), Y - y1)
    a = np.arctan2(Y - ay - 14, X - cx)
    vo = np.maximum(ar - 8.0, -ar)
    k = np.mod(a / 0.30, 1.0)
    jn = np.where(Y < ay + 2, np.minimum(k, 1 - k) * 0.30 * 32, 6 - np.abs(np.mod(Y - ay, 12.0) - 6))
    ident = np.where(Y < ay + 2, np.floor(a / 0.30), np.floor((Y - ay) / 12.0) + 40 * (X > cx))
    t = 0.60 + 0.20 * (hash1(ident, 3) - 0.5) - 0.5 * (jn < 0.9) + 0.18 * smooth(5, 0, ar) - 0.2 * smooth(5, 8, ar) 
    vo = np.where(Y > y1 + 1, 9, vo)
    hs.put(w, rgb8("#1a0c0c"), aa(vo - 0.9) * aa(b))
    hs.put(w, ramp(CLAY, steps(t, 5, 0.25)), aa(vo))
    row = np.floor(Y / 6.0)
    c = np.mod(X + np.mod(row, 2) * 6.0, 12.0)
    dk = 0.62 - 0.30 * ((np.mod(Y, 6.0) < 1.0) | (c < 1.0)) + 0.24 * (F.hash2(np.floor((X + np.mod(row, 2) * 6.0) / 12.0), row, 2) - 0.5) - 0.5 * np.clip(1 + ar / 12.0, 0, 1)
    hs.put(w, ramp(C.SOOT, steps(dk, 6)), aa(ar))
    hs.put(w, ramp(["#1c100e", "#4a342c", "#8c7462"], steps(0.45 + 0.5 * (F.noise(X, Y, (4, 2), 9) - 0.5), 4)), aa(ar) * aa(680 + 1.4 * np.sin(X / 4) - Y))
    h = F.poly(X, Y, curve([(24, 686), (60, 683), (108, 685), (117, 692), (110, 700), (68, 703), (26, 701)], 6, closed=True))
    s.shade(w, 0.55 * np.clip(1 - (h - 2) / 5, 0, 1) * (Y > 690))
    hs.put(w, rgb8("#1a0c0c"), aa(h - 0.9))
    hs.put(w, ramp(STONE, steps(0.66 + 0.24 * (F.noise(X, Y, (11, 3), 2) - 0.5) - 0.4 * (np.abs(np.mod(X + 0.8 * (Y - 690), 31) - 15) > 14.5) - 0.35 * (Y > 696 - 0.004 * (X - 70) ** 2), 5)), aa(h))

    def irons(f):
        f.limb([(50, 681), (88, 680)], 4.2, 3.8, ["#180806", "#3c1a10", "#74381c", "#c06a30"], g=(0, -0.07, 66, 679), n=4)
        f.limb([(56, 675), (84, 671)], 3.6, 3.4, ["#180806", "#3c1a10", "#74381c", "#c06a30"], g=(0, -0.07, 66, 672), n=4)
        for x, y, r in ((50, 681, 3.4), (56, 675, 2.9)):
            f.oval((x, y), r * 0.85, r * 1.15, ["#5a2810", "#a85c28", "#e8a858"], ink=0.8, r=3, n=3)
            f.stroke([(x - 1.2, y), (x, y - 1.6), (x + 1, y), (x, y + 1.6)], 0.6, "#6a3010", closed=True)
        # the crane, its chain, and the copper kettle
        f.stroke([(50, 640), (68, 638), (72, 641)], 2.6, "#120a0c")
        f.stroke([(50, 639.4), (68, 637.4)], 0.9, "#8c7468")
        f.stroke([(68, 638), (68, 645)], 1.4, "#6c5850")
        f.stroke([(61.5, 652), (62, 645.6), (68, 643.4), (74, 645.6), (74.5, 652)], 1.6, "#3a1a10")
        f.stroke([(61.8, 651), (62.4, 646), (68, 644), (73.6, 646)], 0.7, "#ffc890")
        f.blob([(76, 655), (82, 651), (85.4, 647), (86.4, 648.6), (83, 654), (77, 660)], COPPER, r=2, n=4, ink=0.8)
        f.blob([(60, 652), (68, 650), (76, 652), (78.6, 658), (76, 664), (68, 665.4), (60, 664), (57.4, 658)], COPPER, r=7, n=5, lt=(-0.4, 0.75), bias=0.05)
        f.stroke([(61.4, 655), (61, 659.6), (63, 662.6)], 1.3, "#ffe4b8", ends=1)
        f.oval((68, 650.6), 5.0, 1.6, COPPER, r=1.4, n=4, ink=0.7, bias=0.1)
        f.oval((68, 648.6), 1.4, 1.3, GOLD, r=1.2, n=3, ink=0.7)
    hs.kettle = hs.fig(40, 630, 96, 692, irons)
    hs.kettle[int(667 / 1.2):] = False

    def mantel(f):
        # the great bracket: three layers of growth
        for dy, e, bias in ((9.6, 0.80, -0.22), (5.4, 0.92, -0.08), (0.6, 1.0, 0.06)):
            f.blob([(68 - 42 * e, 603 + dy), (68 - 30 * e, 598.6 + dy), (68, 597 + dy), (68 + 32 * e, 598.6 + dy), (68 + 47 * e, 602.6 + dy), (68 + 40 * e, 609 + dy), (68 + 14 * e, 612 + dy), (68 - 18 * e, 612 + dy), (68 - 38 * e, 608.4 + dy)], FUNG, r=5, n=5, k=7, bias=bias,
                   tone=lambda X, Y, d, dy=dy, bias=bias: 0.62 + bias - 0.24 * (np.mod(np.hypot((X - 68) * 0.42, (Y - 596 - dy) * 2.1), 6.0) < 1.6) - 0.028 * (Y - 603 - dy) + 0.35 * (F.relief(d, 3, (0, 0.9)) - 0.5))
        f.stroke([(27, 606), (40, 611.6), (68, 613.2), (98, 611.4), (113, 605)], 1.2, "#fff6dc", ends=1)
    hs.fig(16, 590, 124, 628, mantel, shadow=(2, 7, 0.55))

    def ornaments(f):
        """On the mantel: two candles, a clock in half a walnut, a jug with fir and berries, a toadstool, a picture of Grandfather."""
        fl = [candle(f, 34, 602.6, 9), candle(f, 104, 602.6, 11)]
        # the walnut clock
        f.blob([(60, 601), (59, 592), (63, 584), (70, 581), (77, 584), (81, 592), (80, 601)], ["#4a2410", "#8c5424", "#c08a48", "#ecc080"], r=6, n=5, k=6)
        for q in ([(62, 588), (60.6, 594), (62, 599)], [(78, 588), (79.4, 594), (78, 599)], [(66, 583.4), (64, 586), (62.6, 588)], [(74, 583.4), (76, 586)]):
            f.stroke(q, 0.8, "#6a3a18")
        f.oval((70, 592), 6.8, 6.8, GOLD, r=2, n=4, ink=0.8)
        f.oval((70, 592), 5.4, 5.4, ["#e8d0a0", "#fff4d8"], r=3, n=2, ink=0.5)
        for k in range(12):
            a = k * TAU / 12
            f.oval((70 + 4.3 * math.sin(a), 592 - 4.3 * math.cos(a)), 0.45, 0.45, "#5a2814", ink=0)
        f.stroke([(70, 592), (69.2, 588.2)], 0.9, "#2a1010")
        f.stroke([(70, 592), (72.4, 590.6)], 1.1, "#2a1010")
        f.oval((70, 592), 0.8, 0.8, "#c02020", ink=0)
        f.blob([(57, 601), (83, 601), (81, 603.4), (59, 603.4)], DARKW, sharp=True, n=3, ink=0.8, bias=0.2)
        # a little jug
        for i, (dx, dy) in enumerate(((-6, -13), (-3, -17), (1, -16), (4, -13), (-1, -12))):
            f.stroke([(47, 594), (47 + dx * 0.6, 594 + dy * 0.6), (47 + dx, 594 + dy)], 1.0, "#5a3418")
            f.oval((47 + dx, 594 + dy), 1.7, 1.7, ["#8c1018", "#e02828", "#ff9078"], r=1.4, n=3, ink=0.6)
            f.oval((47 + dx * 0.7 + 1.4, 594 + dy * 0.72), 2.2, 1.0, GREEN, turn=30 * i, r=1, n=3, ink=0.4)
        f.blob([(43, 590), (51, 590), (52.4, 596), (51, 602.6), (43, 602.6), (41.6, 596)], BLUE, r=4, n=5, k=5, bias=0.06)
        f.stroke([(42.4, 595.4), (47, 597), (51.8, 595.4)], 1.2, "#fff4e0")
        f.stroke([(41.8, 593), (38.8, 594.6), (41.4, 599.6)], 1.2, "#3868b4")
        # a toadstool
        f.blob([(88.6, 602.6), (89.6, 594), (93.6, 594), (94.6, 602.6)], CREAM, r=2.4, n=4, k=4, ink=0.8)
        f.blob([(83.4, 594.6), (86, 588), (91.6, 584.6), (97.4, 588), (100, 594.6), (91.6, 596.4)], RED, r=5, n=5, k=6, bias=0.05)
        for x, y, r in ((88, 589.8, 1.2), (92.6, 587.6, 1.4), (96, 591.6, 1.1), (90.8, 593.0, 1.0), (86.2, 593.2, 0.8)):
            f.oval((x, y), r, r * 0.9, "#fff8ec", ink=0)
        return fl
    hs.flames = []
    hs.fig(22, 574, 116, 608, lambda f: hs.flames.extend(ornaments(f)), shadow=(2, 2, 0.4))

    def basket(f):
        """Cones and kindling, and the bellows against the stone."""
        for i, (x, y) in enumerate(((101, 686), (108, 684), (105, 681), (113, 687))):
            f.blob([(x - 3.4, y + 2), (x - 3, y - 2.4), (x, y - 5), (x + 3, y - 2.4), (x + 3.4, y + 2)], ["#3a1c10", "#744428", "#a87848"], r=3, n=3, ink=0.8)
            for q in (-2.6, -0.4, 1.6):
                f.stroke([(x - 2.8, y + q), (x, y + q + 1.2), (x + 2.8, y + q)], 0.7, "#2a120c")
        o = f.blob([(96, 687), (118, 687), (115.4, 700), (98.6, 700)], ["#4a2810", "#8c5c28", "#c4944c", "#ecc888"], sharp=True, n=4, tone=lambda X, Y, d: 0.55 - 0.26 * (np.mod(X + 2.6 * (np.mod(np.floor((Y - 687) / 2.6), 2)), 5.2) < 1.2) - 0.22 * (np.mod(Y - 687, 2.6) < 0.7) + 0.02 * (107 - X))
        f.limb([(95.4, 687), (118.6, 687)], 1.5, 1.5, ["#5a3414", "#a87838", "#e4bc78"], r=1.4, n=3, ink=0.8)
        del o
    hs.fig(90, 672, 124, 704, basket, shadow=(2, 2, 0.45))


def door(hs):
    """Round, of split oak, with strap hinges, a wreath's worth of holly over it, and a window no bigger than a plate."""
    s = hs.s
    x, y, r = DOOR
    w = s.win(x - r - 12, y - r - 14, x + r + 12, y + r + 14)
    X, Y = s.grid(w)
    q = np.hypot(X - x, Y - y)
    a = np.arctan2(Y - y, X - x)
    d = q - r
    s.shade(w, 0.5 * np.clip(1 - (np.hypot(X - x - 2, Y - y - 3) - r - 6) / 6, 0, 1))
    fr = np.maximum(q - r - 6.5, r - q)
    seg_ = np.mod(a / (TAU / 11), 1.0)
    hs.put(w, rgb8("#1a0a08"), aa(q - r - 7.6) * aa(Y - HALL - 3))
    hs.put(w, ramp(HONEY, steps(0.60 - 0.5 * (seg_ < 0.05) + 0.16 * (hash1(np.floor(a / (TAU / 11)), 2) - 0.5) + 0.20 * (F.grain(a * 34, q * 1.2, 9, 1.3) - 0.5) + 0.05 * (q - r - 3) * -np.sin(a), 6)), aa(fr) * aa(Y - HALL - 2.6))
    hs.doorway = (x, y, r)
    doorleaf(hs)

    def holly(f):
        for i, (dx, dy, t) in enumerate(((-15, 3.4, -30), (-9, 0.6, 14), (-4, 1.6, -20), (4, 1.6, 20), (9, 0.6, -14), (15, 3.4, 30))):
            hollyleaf(f, x + dx, y - r - 5.6 + dy, 6.0, t, 1 if dx > 0 else -1)
        for dx, dy in ((-1.6, 0.6), (1.8, 0.2), (0.2, 3.0)):
            f.oval((x + dx, y - r - 5 + dy), 1.9, 1.9, ["#8c1018", "#e02828", "#ff9078"], r=1.5, n=3, ink=0.7)
    hs.fig(x - 26, y - r - 16, x + 26, y - r + 8, holly, shadow=(1, 3, 0.5))

    def mat(f):
        o = f.blob([(238, 669), (286, 669), (292, 676), (232, 676)], ["#4a3418", "#8c6c34", "#c8a45c"], sharp=True, n=3, tone=lambda X, Y, d: 0.55 - 0.3 * (np.mod(X + Y, 3.4) < 1.0))
        f.stroke([(235.6, 673.4), (289, 673.4)], 1.0, "#b83828", into=o)
        # his boots, hers, and a very small pair
        for bx, by, k in ((230, 673, 1.0), (236.6, 675, 1.0)):
            f.blob([(bx - 2.6 * k, by - 10 * k), (bx + 2.6 * k, by - 10 * k), (bx + 2.8 * k, by - 3.6 * k), (bx + 6 * k, by - 1.6 * k), (bx + 5.6 * k, by + 0.8), (bx - 3 * k, by + 0.8)], ["#2c100a", "#5c2814", "#94481c", "#cc7c3c"], r=2.4, n=4, k=4, ink=0.8, bias=0.05)
            f.stroke([(bx - 2.6 * k, by - 9.4 * k), (bx + 2.6 * k, by - 9.4 * k)], 1.5, "#d8b080")
    hs.fig(222, 658, 296, 682, mat)


def hollyleaf(f, x, y, L, turn, sg=1):
    P = At((x, y), turn, L / 6.0, sg)
    f.blob(P([(-6, 0), (-4, -2.4), (-3, -1.4), (-1, -3.2), (0.4, -1.8), (2.6, -2.8), (3.4, -1.2), (6.4, 0), (3.4, 1.2), (2.6, 2.8), (0.4, 1.8), (-1, 3.2), (-3, 1.4), (-4, 2.4)]), GREEN, sharp=True, r=2, n=4, ink=0.8, bias=0.06)
    f.stroke(P([(-5, 0), (5.4, 0)]), 0.6, "#a4d468")


def doorleaf(hs, f=None):
    """The door, shut."""
    x, y, r = DOOR

    def draw(g):
        o = g.shape(lambda X, Y: np.maximum(np.hypot(X - x, Y - y) - r, Y - HALL - 1.6), (x - r, y - r, x + r, HALL + 2), WOODIN, n=6, ink=0.8,
                    tone=lambda X, Y, d: 0.52 - 0.5 * (np.mod(X - x + 6.0, 12.0) < 0.9) + 0.10 * (np.mod(X - x + 6.0, 12.0) > 10.6) + 0.24 * (steps(F.grain(Y + 50 * np.floor((X - x + 6.0) / 12.0), X, 14, 1.5), 3) - 0.5) + 0.10 * (hash1(np.floor((X - x + 6) / 12.0), 4) - 0.5) - 0.0022 * (X - x))
        for dy in (-15, 17):                                                   # strap hinges, curled at the end
            L = math.sqrt(max(r * r - dy * dy, 0))
            p = [(x + L, y + dy), (x + L - 22, y + dy), (x + L - 28, y + dy - 3.4), (x + L - 25, y + dy - 6)]
            g.stroke(p, 3.8, "#120a0c", into=o)
            g.stroke(p, 2.4, "#3e3440", into=o)
            g.stroke([(a, b - 0.6) for a, b in p], 0.7, "#9c9094", into=o)
            for q in (6, 14, 21):
                g.oval((x + L - q, y + dy), 0.9, 0.9, "#c0b4a8", ink=0.4)
        g.oval((x, y - 11), 10.8, 10.8, HONEY, r=3, n=5, ink=0.9)               # the little window
        g.oval((x, y - 11), 8.2, 8.2, ["#16306c", "#3058a4", "#6898d4"], n=4, ink=0.8, tone=lambda X, Y, d: (Y - y + 19) / 17.0)
        g.blob([(x - 8, y - 7), (x - 3, y - 8.6), (x + 2, y - 7), (x + 8, y - 8.4), (x + 6, y - 5), (x, y - 3), (x - 6, y - 5)], ["#a8c8f0", "#ecf6ff"], n=2, ink=0, into=g.last)
        g.stroke([(x, y - 19), (x, y - 3)], 1.7, "#7e421a")
        g.stroke([(x - 8, y - 11), (x + 8, y - 11)], 1.7, "#7e421a")
        g.stroke([(x - 7, y - 4.4), (x - 3, y - 3.6), (x + 5, y - 3.8)], 1.3, "#ecf6ff")
        g.oval((x - 22, y + 6), 3.0, 3.0, GOLD, r=2.4, n=4, ink=0.9)
        g.oval((x - 22, y + 13), 1.1, 1.6, "#120808", ink=0.6, line="#c89030")
        # a knocker: a ring in an acorn
        acorn(g, x, y + 7.4, 0.9)
        g.stroke([(x - 3, y + 10), (x - 3.4, y + 14), (x, y + 16.4), (x + 3.4, y + 14), (x + 3, y + 10)], 1.5, "#c88c28")
    if f is not None:
        draw(f)
        return
    hs.fig(x - r - 2, y - r - 2, x + r + 2, HALL + 4, draw)
    s = hs.s
    w = s.win(x - 9, y - 20, x + 9, y - 2)
    X, Y = s.grid(w)
    hs.em[w] = np.maximum(hs.em[w], aa(np.hypot(X - x, Y - y + 11) - 8.0))


STAIR = [(212, 650, 1), (200, 629, -1), (215, 608, 1), (201, 587, -1), (214, 566, 1), (200, 545, -1), (210, 524, 1), (194, 504, -1), (184, 487, 1),
         (166, 452, -1), (182, 432, 1), (166, 412, -1), (182, 392, 1), (168, 373, -1), (182, 336, 1), (166, 317, -1), (181, 298, 1), (166, 279, -1), (180, 261, 1), (168, 246, -1)]


def stairs(hs):
    """Bracket fungi, one over another, all the way up; and the holes they go through in the floors."""
    def holes(f):
        for y, x in ((FL1, 176), (FL2, 177)):
            f.blob([(x - 17, y - 7), (x + 17, y - 7), (x + 16, y + 11), (x - 16, y + 11)], ["#0c0606", "#24100a"], sharp=True, n=2, ink=1.0, tone=lambda X, Y, d: 0.2 + 0.5 * (Y - y + 7) / 18)
            for sg in (-1, 1):
                f.oval((x + sg * 16.6, y + 2), 2.4, 8.6, SAP, r=2, n=4, ink=0.8, bias=-0.1 if sg > 0 else 0.05)
    hs.fig(150, 344, 206, 492, holes)

    def draw(f):
        for x, y, sg in STAIR:
            fungus(f, x, y, 17.0, sg, 0.92)
    hs.fig(150, 236, 230, 662, draw, shadow=(1.5, 4, 0.5))


def twigtree(hs, x=171.0, y=664.0):
    """A bare birch twig, stood in somebody's lost thimble and dressed for Christmas; a coat button is its star."""
    tips = [((0, -20), (1, -52), (-1, -82)), ((0, -26), (-14, -38), (-22, -48)), ((1, -30), (13, -40), (23, -50)), ((0, -40), (-13, -52), (-19, -64)), ((1, -46), (12, -56), (18, -68)), ((0, -56), (-9, -66), (-12, -77)), ((0, -60), (8, -69), (11, -79)),
            ((-8, -33), (-20, -34), (-28, -37)), ((8, -36), (20, -36), (28, -40))]

    def twigs(f):
        for i, q in enumerate(tips):
            p = [(x + a, y + b) for a, b in q]
            f.limb(p, 2.4 if i == 0 else 1.7, 0.8, ["#4a3028", "#94786c", "#d8c4b0", "#fff4e4"], r=1.8, n=4, ink=0.9, lt=(-0.7, -0.5))
            for t in ((0.35, 0.7) if i else (0.2, 0.4, 0.55)):
                a = p[0][0] + (p[2][0] - p[0][0]) * t
                b = p[0][1] + (p[2][1] - p[0][1]) * t - 1.0
                f.stroke([(a - 0.9, b), (a + 0.9, b)], 0.8, "#3a2420")
        for a, b, c, d in ((-17, -43, -20, -52), (17, -44, 16, -53), (-16, -58, -24, -62), (15, -62, 23, -64), (-23, -35, -25, -43), (23, -38, 27, -47)):
            f.stroke([(x + a, y + b), (x + c, y + d)], 1.0, "#7c6054")
    hs.fig(x - 34, y - 92, x + 34, y - 14, twigs, shadow=(3, 4, 0.4))

    def dress(f):
        def orange(a, b, r):
            f.stroke([(x + a, y + b - r - 3), (x + a, y + b - r)], 0.7, "#f0d090")
            o = f.oval((x + a, y + b), r, r, ["#a04808", "#e88818", "#ffb840"], r=2, n=3, ink=0.8)
            f.oval((x + a, y + b), r * 0.74, r * 0.74, "#ffd070", ink=0, into=o)
            for k in range(6):
                q = k * TAU / 6 + 0.3
                f.stroke([(x + a, y + b), (x + a + r * 0.8 * math.cos(q), y + b + r * 0.8 * math.sin(q))], 0.6, "#d07010", into=o)

        def hips(a, b, n=3):
            for i in range(n):
                q = (i - (n - 1) / 2) * 2.6
                f.stroke([(x + a, y + b), (x + a + q, y + b + 2.4)], 0.6, "#4a3020")
                f.oval((x + a + q, y + b + 3.8), 1.5, 2.0, ["#8c1010", "#e03018", "#ff9068"], r=1.4, n=3, ink=0.6)

        def ball(a, b, r, cols):
            f.stroke([(x + a, y + b - r - 2.6), (x + a, y + b - r)], 0.7, "#f0d090")
            C.bauble(f, (x + a, y + b), r, cols, lt=(-0.75, 0.1))
        # a string of popcorn and cranberries
        for y0, r in ((-33, 20), (-49, 15), (-64, 10)):
            p = [(x + r * math.sin(a), y + y0 + 5.0 * math.cos(a)) for a in np.linspace(-1.45, 1.45, 17)]
            f.stroke(p, 0.7, "#e8c890", k=2)
            for i, (a, b) in enumerate(p):
                f.oval((a, b), 1.5, 1.4, "#fff4dc" if i % 3 else "#d82028", ink=0.45)
        orange(-21, -28, 4.2)
        orange(17, -45, 3.9)
        orange(-13, -59, 3.4)
        hips(24, -37)
        hips(-20, -46)
        hips(9, -66, 2)
        ball(8, -27, 3.4, BLUE)
        ball(-9, -41, 3.4, GOLD)
        ball(20, -30, 3.0, GREEN)
        ball(-26, -36, 2.6, RED)
        # a paper chain's one star, a feather, a key somebody lost
        f.stroke([(x - 2, y - 30), (x - 2, y - 26)], 0.7, "#f0d090")
        f.oval((x - 2, y - 24), 1.9, 1.9, GOLD, r=1.2, n=3, ink=0.7)
        f.oval((x - 2, y - 24), 0.8, 0.8, "#3a1c10", ink=0)
        f.stroke([(x - 2, y - 22), (x - 2, y - 15.6)], 1.3, "#dc9a20")
        f.stroke([(x - 2, y - 16.4), (x + 0.4, y - 16.4)], 1.1, "#dc9a20")
        # the button
        bx, by = x - 1.0, y - 88.0
        f.oval((bx, by), 7.0, 7.0, RED, r=2.4, n=5, ink=1.0, lt=(-0.6, -0.7), bias=0.12)
        f.oval((bx, by), 4.6, 4.6, RED, r=1.6, n=4, ink=0.6, lt=(0.6, 0.7))
        for a, b in ((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)):
            f.oval((bx + a, by + b), 0.85, 0.85, "#2a0608", ink=0)
        f.stroke([(bx - 1.4, by - 1.4), (bx + 1.4, by + 1.4)], 0.8, "#fff0c0")
        f.stroke([(bx + 1.4, by - 1.4), (bx - 1.4, by + 1.4)], 0.8, "#fff0c0")
        # the thimble: silver, its open end up, its dimpled round end in a ring of twigs on three feet
        for a in (-9, 0, 9):
            f.limb([(x + a * 0.8, y - 7), (x + a * 1.1, y + 1.4)], 1.4, 1.2, ["#4a2814", "#94602c", "#d09c58"], r=1.2, n=3, ink=0.8)
        o = f.blob([(x - 11, y - 17), (x + 11, y - 17), (x + 9.8, y - 8), (x + 8.2, y - 2.6), (x + 4.6, y + 0.4), (x - 4.6, y + 0.4), (x - 8.2, y - 2.6), (x - 9.8, y - 8)], ["#3c3c4c", "#7c7c88", "#bcb8b4", "#f0ece0", "#ffffff"], k=3, r=7, n=5, lt=(-0.9, 0.1))
        for j in range(4):
            for i in range(-4, 5):
                f.oval((x + i * 2.3 + (j % 2) * 1.15, y - 9.4 + j * 2.6), 0.7, 0.7, "#5c5c74", ink=0, into=o)
        f.shape(lambda X, Y: F.box(X, Y, x - 11.8, y - 18.4, x + 11.8, y - 15.0, 1.4), (x - 12, y - 19, x + 12, y - 15), ["#54546a", "#a8a4a8", "#e8e4dc", "#ffffff"], r=1.8, n=4, ink=0.9, lt=(-0.5, -0.8))
        f.stroke([(x - 10.6, y - 13), (x, y - 11.8), (x + 10.6, y - 13)], 1.2, "#e0b850", into=o)
        f.limb([(x - 9.4, y - 5), (x, y - 3.4), (x + 9.4, y - 5)], 1.3, 1.3, ["#4a2814", "#94602c", "#d09c58"], r=1.2, n=3, ink=0.8)
        f.oval((x, y - 18), 9.6, 2.0, ["#38201a", "#5a3626", "#80543a"], r=2, n=3, ink=0.7)
        for a in (-6, -2, 3, 7):
            f.oval((x + a, y - 18.8), 2.4, 1.3, MOSS, r=1.2, n=3, ink=0)
    hs.fig(x - 34, y - 98, x + 34, y + 4, dress, shadow=(2, 1, 0.3))
    hs.bulbs = [(x + a, y + b, i) for i, (a, b) in enumerate(((-22, -49), (23, -51), (-19, -65), (18, -69), (-12, -78), (11, -80), (-28, -38), (28, -41), (-25, -44), (27, -48), (16, -54), (-24, -63)))]


def cord(hs):
    """The cord the stockings will hang on, from the flue to a peg; two pegs, a pair of tiny boots."""
    def draw(f):
        p = [(84, 545), (112, 553), (140, 553), (160, 547)]
        f.stroke([(a, b + 1.4) for a, b in p], 1.6, "#2a120c")
        f.stroke(p, 1.2, "#e0b878")
        for x, y in ((160, 547), (85, 545)):
            f.oval((x, y), 2.6, 2.6, HONEY, r=2, n=4, ink=0.8)
    hs.fig(80, 538, 168, 562, draw, shadow=(1, 3, 0.4))


def hangings(hs):
    """What hangs from the root overhead: herbs, onions, apple rings on a string; a horn lantern; and a postage stamp in a frame."""
    def draw(f):
        # apple rings, dried
        for a, b in (((118, 500), (152, 494)), ((206, 500), (246, 516))):
            p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 11 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 15)]
            f.stroke(p, 0.8, "#e8c890", k=2)
            for i, (x, y) in enumerate(p[1:-1]):
                if i % 2 == 0:
                    f.oval((x, y + 2), 2.6, 3.1, ["#c08038", "#f0c878", "#fff0c0"], r=1.6, n=3, ink=0.7, line="#6a2c10")
                    f.oval((x, y + 2), 0.9, 1.1, "#7c4418", ink=0)
        leafbunch(f, 104, 507, ["#20401c", "#4a7434", "#94a858"], 7, 10, 2)
        leafbunch(f, 246, 522, ["#4a3060", "#7c5c98", "#b89ccc"], 7, 9, 5)
        # a plait of onions
        f.stroke([(264, 540), (264, 575)], 2.0, "#c8a868")
        for i in range(7):
            sg = -1 if i % 2 else 1
            x, y = 264 + sg * 3.2, 547 + 4.4 * i
            f.oval((x, y), 3.6, 3.4, ["#7c3010", "#c86c24", "#f0a848", "#ffe0a0"] if i % 3 else ["#6a1838", "#a83c60", "#e08098"], r=3, n=4, ink=0.8)
            f.stroke([(x, y - 3.2), (264, y - 5)], 0.8, "#e8d098")
    hs.fig(88, 488, 280, 584, draw, shadow=(2, 5, 0.45))

    def lamp(f):
        x, y = 232.0, 548.0
        f.stroke([(x, 516), (x, y - 12)], 1.2, "#6a5048")
        f.blob([(x - 6, y - 7), (x - 3, y - 12), (x + 3, y - 12), (x + 6, y - 7)], COPPER, sharp=True, r=3, n=4)
        f.shape(lambda X, Y: F.box(X, Y, x - 5, y - 7, x + 5, y + 6, 1), (x - 5, y - 7, x + 5, y + 6), ["#d87820", "#ffc850", "#fff4b0"], n=3, tone=lambda X, Y, d: 1.05 - np.hypot(X - x, (Y - y - 1) * 0.8) / 8)
        for a in (-2.4, 2.4):
            f.stroke([(x + a, y - 7), (x + a, y + 6)], 0.8, "#6a2c10")
        f.blob([(x - 6.4, y + 6), (x + 6.4, y + 6), (x + 5, y + 9), (x - 5, y + 9)], COPPER, sharp=True, r=2, n=4)
    hs.fig(218, 512, 246, 562, lamp, em=0.35)


def carvings(hs):
    """What a long line of badgers has cut in the wall: a heart with two letters, a tally of winters, a hare that somebody ran after it;
    a shelf of fungus with a candle in a bottle and a blue jug; and a crack of the old heartwood where the light does not go."""
    def cutline(f, pts, w=1.3, k=5, closed=False):
        f.stroke([(x + 0.5, y + 0.9) for x, y in pts], w * 0.9, "#d89c5c", k=k, closed=closed, alpha=0.75)
        f.stroke(pts, w, "#2c120a", k=k, closed=closed)

    def draw(f):
        x, y = 128.0, 527.0
        cutline(f, [(x, y + 8), (x - 8, y - 1), (x - 7.4, y - 7), (x - 3.4, y - 8), (x, y - 4), (x + 3.4, y - 8), (x + 7.4, y - 7), (x + 8, y - 1)], 1.4, 5, True)
        cutline(f, [(x - 4.6, y + 1), (x - 4.6, y - 4)], 1.0)
        cutline(f, [(x - 4.6, y - 4), (x - 1.8, y - 2.8), (x - 4.4, y - 1.6), (x - 1.6, y - 0.2), (x - 4.6, y + 1)], 1.0, 2)
        cutline(f, [(x + 1.6, y + 1), (x + 1.6, y - 4), (x + 3.4, y - 1.4), (x + 5.0, y - 4), (x + 5.0, y + 1)], 1.0, 1)
        for i in range(9):                                                       # winters, in fives
            a = 176 + (i % 5) * 2.8 + (i // 5) * 17
            if i % 5 == 4:
                cutline(f, [(a - 12.6, 533), (a - 1.6, 526.6)], 1.0)
            else:
                cutline(f, [(a, 526), (a + 0.4, 533)], 1.0)
        # the running hare
        cutline(f, [(134, 517), (138, 513.6), (144, 513.4), (148, 511), (151.4, 511.4), (153, 513), (150, 514.6), (146, 516.4), (139, 517)], 1.0, 5, True)
        cutline(f, [(149, 511), (145, 507.6), (142.6, 507.4)], 1.0)
        cutline(f, [(146, 516.6), (151.6, 519)], 1.0)
        cutline(f, [(137, 517), (131.4, 520.4)], 1.0)
    hs.fig(110, 502, 206, 540, draw)


def larder(hs):
    """The far wall between the flue and the tree: a niche cut in the wood, with books and a globe that is a glass marble."""
    def draw(f):
        o = f.blob([(118, 604), (117, 584), (122, 576), (134, 573), (147, 576), (152, 584), (151, 604)], ["#140807", "#2c140c", "#4a2412"], n=3, ink=1.0, k=5, tone=lambda X, Y, d: 0.75 + d / 14.0)
        f.stroke([(116.6, 603), (116, 584), (121.4, 574.8), (134, 571.4), (147.6, 574.8), (153, 584), (152.4, 603)], 2.2, "#b87c44")
        cols = [(RED, 9), (BLUE, 11), (GOLD, 8), (GREEN, 12), (C.BROWN, 10), (RED, 11)]
        x = 121.0
        for i, (c, hgt) in enumerate(cols):
            wd = (3.2, 2.6, 3.6, 2.8, 3.8, 2.4)[i]
            f.shape(lambda X, Y: F.box(X, Y, x, 600 - hgt * 1.25, x + wd, 600, 0.4), (x, 584, x + wd, 600), c, r=wd * 0.6, n=4, ink=0.7, bias=-0.05)
            f.stroke([(x + 0.6, 600 - hgt * 0.95), (x + wd - 0.6, 600 - hgt * 0.95)], 0.8, "#ffd868")
            x += wd + 0.5
        f.oval((146.4, 594.4), 4.4, 4.4, ["#0c2c50", "#2878a0", "#70d0c8", "#e8fff0"], r=4, n=4, ink=0.8)
        f.stroke([(143.4, 595.4), (146, 592.6), (149.4, 594)], 1.3, "#f8b840")
        f.oval((144.8, 592.4), 1.0, 0.9, "#ffffff", ink=0)
        f.blob([(143.4, 600), (149.4, 600), (148, 598), (144.8, 598)], GOLD, sharp=True, n=3, ink=0.7)
        f.blob([(114, 600), (155, 600), (154, 604.4), (115, 604.4)], HONEY, sharp=True, r=2, n=4, ink=0.9)
        del o
    hs.fig(110, 566, 160, 610, draw)


TOPY = 674.0                                                                          # the table's near edge


def table(hs):
    """One slab of a fallen limb, its bark still on, on legs that are roots; and the Christmas supper."""
    s = hs.s
    hs.front = np.zeros((s.h, 320), bool)

    def legs(f):
        for pts in ([(210, 680), (206, 694), (199, 708)], [(216, 680), (218, 694), (214, 707)], [(288, 680), (291, 694), (298, 708)], [(282, 680), (280, 694), (284, 707)]):
            woodlimb(f, pts, 4.4, 2.6, int(pts[0][0]), LOG, n=5)
        woodlimb(f, [(210, 694), (250, 690), (290, 694)], 2.4, 2.4, 4, LOG, n=5)
    hs.fig(192, 672, 306, 712, legs, shadow=(2, 3, 0.5))
    w = s.win(192, 660, 306, 690)
    X, Y = s.grid(w)
    top = F.poly(X, Y, curve([(201, 663), (225, 660.6), (270, 661), (299, 663), (304, 669), (300, TOPY + 1), (262, TOPY + 3.4), (225, TOPY + 3), (199, TOPY + 1), (196, 669)], 7, closed=True))
    edge = F.poly(X, Y, curve([(196, 669), (199, TOPY + 1), (225, TOPY + 3), (262, TOPY + 3.4), (300, TOPY + 1), (304, 669), (304, 675), (299, TOPY + 7.4), (262, TOPY + 9.6), (225, TOPY + 9), (200, TOPY + 7), (196, 675)], 5, closed=True))
    s.shade(w, 0.45 * np.clip(1 - np.clip(edge, 0, 99) / 6.0, 0, 1) * (Y > 676))
    hs.put(w, rgb8("#1c0a08"), aa(np.minimum(top, edge) - 1.0))
    hs.put(w, ramp(BARK, steps(0.66 - 0.05 * (Y - 675) + 0.7 * (F.noise(X, Y, (5, 3), 3) - 0.5), 5, 0.2)), aa(edge))
    g = np.hypot((X - 246) * 0.30, (Y - 668) * 2.0)
    t = 0.66 + 0.10 * (F.noise(X, Y, (30, 3), 4) - 0.5) - 0.18 * (np.mod(g + 0.7 * np.sin(X / 7.0), 3.6) < 0.9)
    hs.put(w, ramp(HONEY, steps(t, 5, 0.2)), aa(top))

    def runner(f):
        # a cloth of red checks laid along it, hanging a little over the edge
        o = f.blob([(222, 662), (276, 662), (281, TOPY + 3), (283, TOPY + 12), (274, TOPY + 14), (262, TOPY + 11.6), (249, TOPY + 14), (236, TOPY + 11.6), (224, TOPY + 14), (215, TOPY + 12), (217, TOPY + 3)], ["#9c3428", "#dcb898", "#fff0dc"], n=4, k=4, ink=0.9,
                   tone=lambda X, Y, d: 0.98 - 0.36 * (np.mod(X, 5.0) < 2.4) - 0.36 * (np.mod(Y * 1.2, 5.0) < 2.4) - 0.10 * (Y > TOPY + 3))
        f.stroke([(217, TOPY + 3), (249, TOPY + 4), (281, TOPY + 3)], 0.8, "#c08068", into=o)
    w2 = s.win(200, 612, 308, 672)
    X2, Y2 = s.grid(w2)
    s.shade(w2, 0.62 * smooth(622, 652, Y2) * smooth(202, 214, X2), (0.05, 0.02, 0.03))
    hs.front |= hs.fig(208, 658, 290, 692, runner)

    def food(f):
        fl = [candle(f, 203.6, 667.6, 9), candle(f, 300.4, 667.6, 9)]
        # a loaf, a tart with a lattice, the honey pot, chestnuts
        f.blob([(208, 674.6), (207, 670), (211, 666), (217, 665), (223, 667), (225, 671), (224, 674.6)], ["#5a2810", "#a85c20", "#e09c48", "#fcd890"], r=5, n=5, k=5)
        for x in (211.6, 216, 220.4):
            f.stroke([(x - 1, 668.4), (x + 1.4, 671.8)], 1.1, "#ffe8b8")
        f.blob([(237, 673.4), (236, 669.8), (240, 667.6), (249, 666.8), (258, 667.6), (262, 669.8), (261, 673.4), (249, 675)], ["#6a3410", "#b87028", "#ecb458", "#fff0b0"], r=3, n=4, k=5)
        o = f.oval((249, 669.6), 11, 2.3, ["#4a0c28", "#941c40", "#d84860"], r=2, n=3, ink=0.5)
        for a in range(-10, 11, 4):
            f.stroke([(249 + a - 3, 667.6), (249 + a + 3, 672)], 0.9, "#f0b860", into=o)
            f.stroke([(249 + a + 3, 667.6), (249 + a - 3, 672)], 0.9, "#f0b860", into=o)
        def honey(g):
            """A bee on its label, the dipper in it."""
            g.stroke([(268.6, 659), (273, 650)], 1.6, "#7c4418")
            g.stroke([(268.6, 659), (273, 650)], 0.7, "#e8b068")
            g.oval((273.4, 649), 1.7, 1.5, HONEY, r=1.2, n=3, ink=0.7)
            g.blob([(261.4, 659), (271.6, 659), (274, 664), (272.6, 671), (260.4, 671), (259, 664)], ["#8c4410", "#d88c1c", "#ffc840", "#fff0a0"], r=5, n=5, k=5)
            g.oval((266.5, 659), 5.2, 1.6, ["#b86c10", "#ffc840"], n=2, ink=0.8)
            g.blob([(262.4, 663), (270.6, 663), (270, 668.6), (263, 668.6)], "#fff0cc", sharp=True, ink=0.5, line="#8c5830")
            g.oval((266.4, 666), 1.9, 1.3, "#f0b020", ink=0.4)
            g.stroke([(266.2, 664.8), (266.2, 667.2)], 0.8, "#2a1408")
            g.stroke([(262, 660.4), (261, 664), (262, 666)], 1.4, "#ffd860", ends=1)
        X0 = f.X
        f.X = X0 - 16.0
        f.Y = f.Y - 3.4
        honey(f)
        f.X, f.Y = X0, f.Y + 3.4
        return fl
    hs.foods = hs.fig(198, 640, 306, 684, lambda f: hs.flames.extend(food(f)), shadow=(1, 1.5, 0.35))
    hs.front |= hs.foods
    m = np.zeros((s.h, 320), bool)
    m[F.Scene.small(w)] = F.Scene.down(aa(np.minimum(top, edge) - 1.0)) > 0.5
    hs.front |= m


# ------------------------------------------------------------------------------------------------------ the company --
BADG = ["#241a20", "#4c3e44", "#7c6c6c", "#ac9c94", "#dcd0c0"]                # his grey coat
BWHITE = ["#8c7060", "#ccb49c", "#f0e0c8", "#fffaec", "#ffffff"]
BBLACK = ["#0c080e", "#1e1822", "#382e38", "#5c5058"]
HAREC = ["#3c2014", "#7c4c28", "#b07c44", "#d8a868", "#f8d8a0"]
HOGF = ["#7c4428", "#bc7c4c", "#e4b078", "#fcdca8", "#fff0d0"]
SPINE = ["#24140e", "#4c2c1c", "#7c5030", "#b0804c", "#e0bc84"]
MOUSEC = ["#4c3834", "#846860", "#b89c8c", "#dcc8b4", "#fff0e0"]
MOLEC = ["#14101c", "#2c2636", "#4a4256", "#746a80", "#aca0b0"]
TWEED = ["#14281c", "#28482c", "#48703c", "#789c54", "#b4c884"]
SQ = ["#4c140a", "#90300c", "#cc5c18", "#f09038", "#ffcc78"]


def eye(f, P, x, y, r, look=(0, 0), kind="open", iris="#1c0c10", white="#fffcf4", lid="#2a1210", k=1.0, line=1.0):
    """An animal's eye: mostly dark, a rim of white, a light in it. kind: open, wide, shut (asleep), smile, half."""
    if kind in ("open", "wide", "half"):
        if kind == "wide":                                                                 # astonished: white all round
            f.oval(P(x, y), r * 1.28 * k, r * 1.42 * k, white, ink=0.8 * line, line=lid)
        f.oval(P(x + look[0] * 0.6, y + look[1] * 0.6), r * 0.92 * k, r * 1.14 * k, iris, ink=0)
        f.oval(P(x + look[0] * 0.6 + r * 0.10, y + look[1] * 0.6 + r * 0.52), r * 0.48 * k, r * 0.38 * k, "#8c5030", ink=0)
        f.oval(P(x + look[0] - r * 0.24, y + look[1] - r * 0.44), r * 0.40 * k, r * 0.42 * k, "#ffffff", ink=0)
        if kind == "half":
            f.stroke(P([(x - r * 1.2, y - r * 0.5), (x, y - r * 0.8), (x + r * 1.2, y - r * 0.5)]), 1.7 * k, lid)
    elif kind == "smile":
        f.stroke(P([(x - r * 1.05, y + r * 0.45), (x, y - r * 0.6), (x + r * 1.05, y + r * 0.45)]), 1.35 * k, lid)
    else:
        f.stroke(P([(x - r * 1.05, y - r * 0.1), (x, y + r * 0.65), (x + r * 1.05, y - r * 0.1)]), 1.35 * k, lid)


def badger_head(f, c, k=1.0, tilt=0.0, eyes="open", look=(0.0, 0.3), mouth="smile", specs=True, turn=0.0):
    """Full face, as broad as it is long; `turn` (-3..3) looks aside. Spectacles low on a wet black nose."""
    P = At(c, tilt, k)
    t = turn
    for sg in (-1, 1):                                                                 # ears: dark, with a white rim
        f.oval(P(sg * 14.6, -15), 5.6 * k, 5.4 * k, BWHITE, r=3 * k, n=4)
        f.oval(P(sg * 14.4, -13.8), 3.9 * k, 3.9 * k, BBLACK, r=3 * k, n=3, ink=0)
    # the ruff: grey fur, in tufts, behind the cheeks
    f.blob(P([(-17, -10), (-21, 0), (-19.4, 5), (-21, 10), (-15.6, 12), (-13, 18), (-6, 17.6), (0, 21), (6, 17.6), (13, 18), (15.6, 12), (21, 10), (19.4, 5), (21, 0), (17, -10), (0, -16)]), BADG, r=6 * k, n=5, k=4)
    h = f.blob(P([(-16.5, -4), (-15.6, -12), (-10, -19), (0, -21.4), (10, -19), (15.6, -12), (16.5, -4), (14.6, 4), (10.6, 10.4), (6.6, 15.2), (0, 17.6), (-6.6, 15.2), (-10.6, 10.4), (-14.6, 4)]), BWHITE, r=9 * k, n=5, k=8)
    # the two black bands, ear to nose, over the eyes
    for sg in (-1, 1):
        f.blob(P([(sg * 4.2 + t * 0.6, -20.4), (sg * 11.6 + t * 0.3, -17.6), (sg * 14.0, -9), (sg * 11.8 + t * 0.5, -0.6), (sg * 8.0 + t, 5.4), (sg * 5.0 + t, 10.6), (sg * 3.6 + t, 9.6), (sg * 4.4 + t, 2.4), (sg * 4.6 + t, -6), (sg * 3.4 + t, -13)]), BBLACK, r=5 * k, n=4, ink=0, into=h, bias=0.02)
    # muzzle
    f.blob(P([(-6.4 + t * 1.2, 8), (0 + t * 1.2, 5.4), (6.4 + t * 1.2, 8), (7.6 + t * 1.2, 12.4), (4.2 + t * 1.2, 16), (0 + t * 1.2, 16.8), (-4.2 + t * 1.2, 16), (-7.6 + t * 1.2, 12.4)]), BWHITE, r=5 * k, n=4, ink=0.35, line="#a08470", bias=0.06)
    n = P(t * 1.35, 7.6)
    f.blob([(n[0] - 4.0 * k, n[1] - 1.2 * k), (n[0], n[1] - 2.7 * k), (n[0] + 4.0 * k, n[1] - 1.2 * k), (n[0] + 2.4 * k, n[1] + 1.8 * k), (n[0], n[1] + 2.8 * k), (n[0] - 2.4 * k, n[1] + 1.8 * k)], BBLACK, r=2 * k, n=4, ink=0.6)
    f.oval((n[0] - 1.2 * k, n[1] - 1.2 * k), 1.1 * k, 0.6 * k, "#d8d0d8", ink=0)
    mx = t * 1.3
    if mouth == "smile":
        f.stroke(P([(mx, 10.4), (mx, 12.0)]), 0.9 * k, "#3a1c1c")
        f.stroke(P([(mx - 4.4, 11.6), (mx - 2.2, 13.4), (mx, 12.0), (mx + 2.2, 13.4), (mx + 4.4, 11.6)]), 1.1 * k, "#3a1c1c", k=3)
    elif mouth == "yawn":
        o = f.oval(P(mx, 14.2), 4.0 * k, 4.6 * k, "#5a1018", ink=0.9, line="#3a1010")
        f.oval(P(mx, 16.8), 2.8 * k, 2.0 * k, "#e87868", ink=0, into=o)
    else:                                                                              # "sing"
        f.oval(P(mx, 13.0), 2.2 * k, 1.9 * k, "#5a1018", ink=0.8, line="#3a1010")
    for sg in (-1, 1):
        x = sg * 7.4 + t
        if eyes in ("open", "wide", "half"):
            b = 1.18 if eyes == "wide" else 1.0
            f.oval(P(x, -3.6), 3.1 * b * k, 3.3 * b * k, "#fff8ea", ink=0)
            f.oval(P(x + look[0], -3.4 + look[1]), 2.1 * k, 2.4 * k, "#a8581c", ink=0, into=f.last)
            f.oval(P(x + look[0], -3.3 + look[1]), 1.35 * k, 1.75 * k, "#0c0608", ink=0)
            f.oval(P(x + look[0] - 0.9, -4.5 + look[1]), 0.95 * k, 0.95 * k, "#ffffff", ink=0)
            f.stroke(P([(x - 3.4, -5.0), (x - 0.6, -7.4), (x + 3.2, -5.4)]), 1.4 * k, "#0c080e")
        else:
            eye(f, P, x, -3.4, 2.9, look, eyes, lid="#f0e4d0", k=k)
        f.stroke(P([(x - 2.8, -9.4), (x, -10.6), (x + 2.8, -9.4)]), 1.3 * k, "#b8a898", ends=1)      # brows
        for a in (0, 1):                                                                  # whiskers
            f.stroke(P([(mx + sg * 6, 11 + a * 2), (mx + sg * 13, 10.6 + a * 3.6)]), 0.55 * k, "#f8ecd8", alpha=0.7)
    if specs:
        for sg in (-1, 1):
            x = sg * 6.4 + t
            ring = curve([P(x + 4.7 * math.cos(a), 2.6 + 3.5 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], 4, closed=True)
            f.blob(ring, "#f0d8c0", sharp=True, ink=0, alpha=0.30)
            f.stroke(ring, 1.5 * k, "#5a2c0c", k=1, closed=True)
            f.stroke(P([(x - 4.3, 1.6), (x - 2.0, -0.7), (x + 2.2, -0.7)]), 1.2 * k, "#ffd458")
        f.stroke(P([(-1.6 + t, 2.2), (1.6 + t, 2.2)]), 1.2 * k, "#c08420")
    return P


def squeezebox(f, a, b, sag=2.0):
    """A concertina between two paws: hexagon ends, red bellows with gilt folds."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(vx, vy)
    ux, uy = vx / L, vy / L

    def Q(u, v):
        s_ = sag * (1 - (2 * u / L - 1) ** 2)
        return (a[0] + ux * u - uy * (v - s_), a[1] + uy * u + ux * (v - s_) + 0.0)
    n = max(3, int(round(L / 3.4)))
    for i in range(n):
        u0, u1 = i * L / n, (i + 1) * L / n
        um = (u0 + u1) / 2
        f.blob([Q(u0, -8.2), Q(um, -9.6), Q(u1, -8.2), Q(u1, 8.2), Q(um, 9.6), Q(u0, 8.2)], ["#4a0810", "#94182024"[:7], "#d43830", "#ff7c58"], sharp=True, n=4, ink=0.7, tone=lambda X, Y, d, um=um: 0.62 - 0.10 * np.abs((X - Q(um, 0)[0]) * ux + (Y - Q(um, 0)[1]) * uy) - 0.02 * ((X - a[0]) * -uy + (Y - a[1]) * ux))
        f.stroke([Q(um, -8.6), Q(um, 8.6)], 0.9, "#ffcc50")
    for u, sg in ((0.0, -1), (L, 1)):
        f.blob([Q(u - sg * 0.6, -8.8), Q(u + sg * 4.4, -7.4), Q(u + sg * 4.4, 7.4), Q(u - sg * 0.6, 8.8)], LOG, sharp=True, r=3, n=5, ink=1.0, bias=0.12)
        for v in (-4.4, 0, 4.4):
            f.oval(Q(u + sg * 2.4, v), 0.95, 0.95, "#fff0c0", ink=0.4)


def paw(f, c, ang, k=1.0, cols=BBLACK, claws=True):
    q = math.radians(ang)
    ux, uy = math.cos(q), math.sin(q)

    def L(a, b):
        return (c[0] + (a * ux - b * uy) * k, c[1] + (a * uy + b * ux) * k)
    f.blob([L(-3, -3.4), L(2.6, -4.2), L(5.6, -2.4), L(6.0, 0.6), L(4.6, 3.4), L(-2, 3.8), L(-4, 0)], cols, r=3 * k, n=4, k=5, ink=0.9, bias=0.08)
    if claws:
        for v in (-2.4, 0, 2.4):
            f.stroke([L(5.0, v), L(7.4, v * 1.1)], 1.0 * k, "#e8dcc8")


def badger(f, at=(130.0, 706.0), k=1.0, squeeze=0.0, eyes="open", look=(-0.4, 0.4), mouth="smile", tilt=0.0, turn=-1.4, foot=0.0, box=True, sway=0.0, nod=0.0):
    """Mr. Badger at ease in a chair of bent willow. squeeze -1 (shut) .. 1 (drawn wide)."""
    def P(x, y):
        return (at[0] + x * k + sway * max(0.0, -y) / 90.0, at[1] + y * k)
    WIL = ["#3c1c0c", "#845024", "#c4884c", "#ecc48c", "#fff0c8"]
    # the chair: a hoop of willow, woven; its feet
    f.blob([P(-25, -16), P(-28, -48), P(-24, -78), (P(-12, -93)[0], P(-12, -93)[1]), P(0, -97), P(12, -93), P(24, -78), P(28, -48), P(25, -16)], ["#2c1408", "#6c3c18", "#a87038", "#d8a868"], n=4, k=7, ink=1.0,
           tone=lambda X, Y, d: 0.60 - 0.34 * (np.mod(np.floor((X - at[0] + 60) / 4.6) + np.floor((Y - at[1] + 200) / 4.0), 2) < 1) - 0.18 * (np.mod(Y - at[1] + 200, 4.0) < 0.9) - 0.12 * (np.mod(X - at[0] + 60, 4.6) < 0.8) + 0.010 * (at[0] - X))
    for sg in (1, -1):
        f.limb([P(sg * 25, -4), P(sg * 28.4, -46), P(sg * 24.6, -78), P(sg * 12, -94), P(0, -98)], 2.5 * k, 2.2 * k, WIL, r=2.2, n=5)
    for sg in (-1, 1):
        f.limb([P(sg * 22, -20), P(sg * 25, -2)], 2.6 * k, 2.2 * k, WIL, r=2.2, n=4)
        f.blob([P(sg * 25 - 3, -2.6), P(sg * 25 + 3, -2.6), P(sg * 25 + 2.4, 1.4), P(sg * 25 - 2.4, 1.4)], WIL, r=2, n=3, ink=0.8, k=3)
        f.oval(P(sg * 24.6, -80), 2.7 * k, 2.7 * k, WIL, r=2, n=4, ink=0.8)
    # a cushion's corners
    f.blob([P(-23, -22), P(23, -22), P(26, -16), P(23, -11), P(-23, -11), P(-26, -16)], BLUE, r=5, n=4, bias=0.02)
    # legs: brown cords, and slippers with a pompom; one taps
    for sg, t in ((1, 0.0), (-1, foot)):
        f.limb([P(sg * 9, -22), P(sg * 15, -17), P(sg * 14.4, -4 - t * 0.4)], 8.0 * k, 5.4 * k, ["#2c160e", "#5c341c", "#8c5a30", "#bc8c54"], r=6, n=4, lt=(-0.6, -0.6))
        c = P(sg * 15.4, 0 - t)
        f.blob([(c[0] - 7.4, c[1] - 4), (c[0] - 3.4, c[1] - 7.4 - t * 0.5), (c[0] + 3.4, c[1] - 7.4 - t * 0.5), (c[0] + 7.4, c[1] - 4), (c[0] + 7.8, c[1] + 0.6 + t * 0.6), (c[0], c[1] + 2 + t * 0.8), (c[0] - 7.8, c[1] + 0.6 + t * 0.6)], ["#4a0c1c", "#8c1c30", "#c43c48", "#ec7c74"], r=4, n=4, k=6)
        f.oval((c[0], c[1] - 5.0 - t * 0.5), 2.5, 2.3, CREAM, r=2, n=3, ink=0.7)
    # body: shirt, waistcoat with a watch chain
    sh = f.blob([P(-12, -66), P(-20, -56), P(-22, -40), P(-22, -24), P(-14, -16), P(0, -14), P(14, -16), P(22, -24), P(22, -40), P(20, -56), P(12, -66)], CREAM, r=9, n=5, k=7)
    f.blob([P(-11, -66), P(-19, -56), P(-22.4, -40), P(-22.4, -24), P(-14, -16), P(-1.4, -13), P(-1.0, -40), P(-6, -60)], TWEED, r=7, n=5, k=5, ink=0.7, into=sh)
    f.blob([P(11, -66), P(19, -56), P(22.4, -40), P(22.4, -24), P(14, -16), P(1.4, -13), P(1.0, -40), P(6, -60)], TWEED, r=7, n=5, k=5, ink=0.7, into=sh, bias=-0.06)
    for y in (-36, -28, -20):
        f.oval(P(-3.0, y), 1.5 * k, 1.5 * k, GOLD, r=1.2, n=3, ink=0.7)
    f.stroke([P(-3, -28), P(6, -23.6), P(14, -27)], 1.2, "#ffd050")
    f.stroke([P(-9, -54), P(-11, -47), P(-9, -40)], 0.8, "#b4c884", ends=1)
    # a red neckerchief
    f.blob([P(-9, -62), P(0, -58), P(9, -62), P(6, -54.6), P(1.6, -52), P(3.4, -46), P(-1, -51.4), P(-6, -46.6), P(-4, -53), P(-8, -55)], RED, r=3, n=4, k=4)
    badger_head(f, P(0.4 + nod * 0.3, -78 + nod), 1.0 * k, tilt, eyes, look, mouth, turn=turn)
    # arms: shirt sleeves with a band, paws on the box
    wide = 16.5 + 4.6 * squeeze if box else 13.0
    a, b = P(-wide, -37 - 1.5 * squeeze), P(wide, -37 + 1.0 * squeeze)
    if box:
        squeezebox(f, (a[0] + 3, a[1]), (b[0] - 3, b[1]), 2.4 - 2.4 * squeeze)
    else:
        a, b = P(-9, -27), P(9, -26)
    for sg, h in ((1, b), (-1, a)):
        sh0 = P(sg * 17.4, -56)
        el = (P(sg * 27, -39)[0] + sg * 1.6 * squeeze, P(0, -37)[1])
        w0 = (h[0] + sg * 5.4, h[1] + 0.6)
        # full at the shoulder, hanging at the elbow, gathered into a buttoned cuff; fur between that and the paw
        o = f.blob([(sh0[0] - sg * 5.4, sh0[1] - 4.6), (sh0[0] + sg * 4.4, sh0[1] - 4.0), (sh0[0] + sg * 8.8, sh0[1] + 5.0), (el[0] + sg * 6.2, el[1] - 4.0), (el[0] + sg * 6.4, el[1] + 3.4), (el[0] + sg * 1.0, el[1] + 8.4), (w0[0] + sg * 5.0, w0[1] + 7.0), (w0[0] + sg * 1.4, w0[1] + 4.6),
                    (w0[0] + sg * 1.0, w0[1] - 4.0), (el[0] - sg * 4.4, el[1] - 3.6), (sh0[0] - sg * 6.4, sh0[1] + 6.0)], CREAM, r=6, n=5, k=6, lt=(-0.7, -0.5))
        for q in ([(el[0] - sg * 3.4, el[1] - 3.0), (el[0] + sg * 1.4, el[1] - 0.8), (el[0] + sg * 5.4, el[1] - 2.6)], [(el[0] - sg * 2.0, el[1] + 0.4), (el[0] + sg * 1.6, el[1] + 2.8), (el[0] + sg * 5.0, el[1] + 2.0)], [(w0[0] + sg * 3.6, w0[1] - 1.8), (w0[0] + sg * 6.6, w0[1] + 1.4), (w0[0] + sg * 5.6, w0[1] + 5.4)],
                  [(sh0[0] + sg * 1.6, sh0[1] + 1.0), (sh0[0] + sg * 3.4, sh0[1] + 6.0), (sh0[0] + sg * 2.6, sh0[1] + 10.0)]):
            f.stroke(q, 1.1, "#c89c78", ends=1, into=o)
        f.stroke([(sh0[0] - sg * 4.6, sh0[1] + 8.4), (sh0[0] + sg * 2.0, sh0[1] + 9.8), (sh0[0] + sg * 8.6, sh0[1] + 7.6)], 2.4, "#b82028", into=o)
        f.blob([(w0[0] - sg * 2.4, w0[1] - 4.6), (w0[0] + sg * 1.8, w0[1] - 5.0), (w0[0] + sg * 2.4, w0[1] + 5.0), (w0[0] - sg * 2.0, w0[1] + 5.0)], CREAM, r=2, n=4, k=4, bias=0.08)
        f.oval((w0[0] - sg * 0.2, w0[1] + 2.4), 0.8, 0.8, "#c08030", ink=0.4)
        f.blob(furry([(w0[0] - sg * 1.6, w0[1] - 3.8), (w0[0] - sg * 4.4, w0[1] - 3.0), (w0[0] - sg * 4.4, w0[1] + 3.4), (w0[0] - sg * 1.6, w0[1] + 4.0)], 1.0, 2.2, 3), BADG, sharp=True, r=2, n=4, ink=0.7)
        paw(f, (h[0] + sg * 1.6, h[1] + 0.6), 180 if sg > 0 else 0, 0.95 * k)


def furry(pts, depth=1.4, step=3.2, k=6, only=None, closed=True):
    """A smooth outline, its edge broken into tufts. only(x, y): where."""
    p = curve(pts, k, closed)
    q = np.array(p + [p[0]] if closed else p)
    ln = np.r_[0, np.cumsum(np.hypot(*(q[1:] - q[:-1]).T))]
    area = 0.5 * float(np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1]))
    sg = 1.0 if area > 0 else -1.0
    n = max(8, int(ln[-1] / step) * 2)
    out = []
    for i in range(n):
        u = ln[-1] * i / n
        x, y = np.interp(u, ln, q[:, 0]), np.interp(u, ln, q[:, 1])
        x2, y2 = np.interp(min(u + 0.6, ln[-1]), ln, q[:, 0]), np.interp(min(u + 0.6, ln[-1]), ln, q[:, 1])
        x1, y1 = np.interp(max(u - 0.6, 0), ln, q[:, 0]), np.interp(max(u - 0.6, 0), ln, q[:, 1])
        L = math.hypot(x2 - x1, y2 - y1) + 1e-6
        nx, ny = (y2 - y1) / L * sg, -(x2 - x1) / L * sg
        if i % 2 and (only is None or only(x, y)):
            out.append((x + nx * depth + (x2 - x1) / L * depth * 0.7, y + ny * depth + (y2 - y1) / L * depth * 0.7))
        else:
            out.append((x, y))
    return out


def hare_head(f, c, k=1.0, tilt=0.0, eyes="open", look=(0, 0), mouth="smile", ears=((14, 0.0), (34, 0.9)), snow=0.0, chew=0.0, **_):
    """Three quarters, looking left: a long face, a full cheek, a great eye set high on the side. ears: (lean back in degrees, how far
    the tip is broken over) for the far one and the near one: the near one never stands straight."""
    P = At(c, tilt, k)
    for i, (x0, y0) in enumerate(((1.0, -8.0), (6.0, -7.0))):
        lean, bend = ears[i]
        q = math.radians(lean)
        m = (x0 + 14.5 * math.sin(q), y0 - 14.5 * math.cos(q))
        q2 = q + bend * 2.1
        tp = (m[0] + 14.0 * math.sin(q2), m[1] - 14.0 * math.cos(q2))
        nx, ny = math.cos(q), math.sin(q)
        mx, my = math.cos((q + q2) / 2), math.sin((q + q2) / 2)
        n2x, n2y = math.cos(q2), math.sin(q2)
        far = i == 0
        m1 = ((m[0] + tp[0]) / 2, (m[1] + tp[1]) / 2)
        o = f.blob(P([(x0 - 2.2 * nx, y0 - 2.2 * ny), ((x0 + m[0]) / 2 - 3.9 * nx, (y0 + m[1]) / 2 - 3.9 * ny), (m[0] - 3.8 * mx, m[1] - 3.8 * my), (m1[0] - 2.8 * n2x, m1[1] - 2.8 * n2y), tp,
                      (m1[0] + 2.8 * n2x, m1[1] + 2.8 * n2y), (m[0] + 3.6 * mx, m[1] + 3.6 * my), ((x0 + m[0]) / 2 + 3.8 * nx, (y0 + m[1]) / 2 + 3.8 * ny), (x0 + 2.4 * nx, y0 + 2.4 * ny)]), HAREC, r=3 * k, n=4, k=5, bias=-0.14 if far else 0.02)
        f.blob(P([(x0 - 1.4 * nx, y0 - 1.4 * ny - 2), ((x0 + m[0]) / 2 - 2.6 * nx, (y0 + m[1]) / 2 - 2.6 * ny), (m[0] - 2.4 * mx, m[1] - 2.4 * my), (m1[0] - 1.0 * n2x, m1[1] - 1.0 * n2y), (m[0] + 0.8 * mx, m[1] + 0.8 * my), ((x0 + m[0]) / 2 + 1.2 * nx, (y0 + m[1]) / 2 + 1.2 * ny)]),
               ["#7c3c34", "#c47c68", "#f0b498"], r=2, n=3, ink=0, k=4, into=o, bias=-0.1 if far else 0.05)
        t2 = (tp[0] * 0.80 + m[0] * 0.20, tp[1] * 0.80 + m[1] * 0.20)
        f.oval(P(*t2), 3.2 * k, 3.4 * k, "#2a1610", ink=0, into=o)
        if snow:
            f.oval(P(m1[0], m1[1] - 2.6), 3.6 * k, 1.9 * k, SNOW, r=1.6, n=3, ink=0.5, line="#5a6c98")
    h = f.blob(P(furry([(-15.6, 1.4), (-14.4, -2.6), (-9.6, -7.0), (-3.0, -10.6), (4.4, -10.4), (9.6, -5.6), (10.6, 1.4), (7.8, 7.6), (1.4, 10.6), (-5.0, 9.4), (-11.0, 7.0), (-15.0, 4.8)], 1.6, 3.4, 7, lambda x, y: x > 2 and y > -7)), HAREC, sharp=True, r=6 * k, n=5, bias=0.03)
    # pale round the eye, along the jaw, and the brow's darker stripe down to the nose
    f.oval(P(-2.4, -2.6), 5.6 * k, 5.2 * k, HAREC[3:] + ["#fff0c8"], n=3, r=3, ink=0, into=h)
    f.blob(P(furry([(-15.4, 3.0), (-9.0, 2.6), (-2.0, 4.6), (5.0, 5.4), (4.0, 9.6), (-3.0, 10.4), (-11.0, 7.4), (-15, 5.2)], 1.0, 3.0, 5)), CREAM, sharp=True, r=3 * k, n=4, ink=0, into=h, bias=0.0)
    f.blob(P([(-15.0, 0.0), (-13.0, -3.2), (-8.0, -6.6), (-2, -9.8), (-6.4, -4.6), (-10.6, -1.2)]), HAREC[1:4], r=2, n=3, ink=0, into=h, k=4)
    f.tint(P(1.0, 4.4), 4.6 * k, 3.2 * k, "#e87048", 0.55, into=h)
    # the far eye, just the edge of it, and the near one
    if eyes in ("open", "wide", "half"):
        f.oval(P(-11.2, -3.4), 1.6 * k, 2.2 * k, "#2a100a", ink=0.6)
        f.oval(P(-11.6, -4.2), 0.6 * k, 0.7 * k, "#ffffff", ink=0)
    else:
        f.stroke(P([(-12.6, -3.4), (-11.2, -2.6), (-10, -3.4)]), 1.1 * k, "#2a1210")
    eye(f, P, -2.6, -2.8, 3.5, look, eyes, iris="#32120a", k=k)
    f.stroke(P([(-6.2, -7.6), (-3.0, -8.8), (0.6, -7.8)]), 1.1 * k, "#6a3c1c", ends=1)
    # nose, split lip, whiskers
    f.blob(P([(-17.0, 1.2), (-15.4, -0.6), (-13.4, 0.4), (-14.2, 2.4), (-16.0, 2.8)]), ["#7c2c34", "#cc5c64", "#ffa8a0"], r=1.4, n=3, ink=0.7, k=4)
    if mouth == "smile":
        f.stroke(P([(-15.4, 3.0), (-14.0, 5.0 + chew), (-10.4, 5.8 + chew), (-8.0, 4.4)]), 1.0 * k, "#5a2418", k=3)
    elif mouth == "o":
        f.oval(P(-12.4, 5.6), 1.9 * k, 1.9 * k, "#5a1018", ink=0.6)
    elif mouth == "chatter":
        f.stroke(P([(-15.0, 5.4), (-13.4, 4.4), (-11.8, 5.8), (-10.2, 4.6), (-8.6, 5.8)]), 1.1 * k, "#5a2418", k=1)
    elif mouth == "grin":
        o = f.blob(P([(-15.0, 3.6), (-11, 4.8), (-6.4, 3.4), (-8.4, 7.6), (-12.6, 8.0)]), "#6a1018", ink=0.7)
        f.blob(P([(-14.0, 3.6), (-11.2, 4.4), (-11.6, 6.8), (-13.6, 6.2)]), "#fffaf0", sharp=True, ink=0, into=o)
    for a, b in ((-20, 1.0), (-20, 5.0), (-3, 9.4)):
        f.stroke(P([(-12.6, 3.0), ((-12.6 + a) / 2, (3.0 + b) / 2 - 0.8), (a, b)]), 0.5 * k, "#fff0d8", alpha=0.7)
    if snow:
        f.blob(P([(-9.6, -6.6), (-5, -11.4), (0, -13.4), (6, -12.4), (10.6, -6.6), (5.6, -8.4), (0, -8.8), (-5.4, -7.0)]), SNOW, r=3, n=4, ink=0.6, line="#5a6c98", lt=(-0.4, -0.9))
    return P


CHAIRH = (188.0, 706.0)


def harechair(f, at=CHAIRH):
    """The empty chair: peeled twigs, a rush seat, a small cushion with a carrot stitched on it."""
    def P(x, y):
        return (at[0] + x, at[1] + y)
    TW = ["#4a2814", "#94602c", "#d09c58", "#f4d49c"]
    for sg in (-1, 1):
        f.limb([P(sg * 11, -20), P(sg * 12.4, -40), P(sg * 11.4, -53)], 2.1, 1.8, TW, r=1.8, n=4)
        f.oval(P(sg * 11.4, -54.6), 2.6, 2.6, TW, r=2, n=4, ink=0.8)
    for y in (-48, -40, -32):
        f.limb([P(-11, y + 0.4), P(0, y - 2.0), P(11, y + 0.4)], 1.7, 1.7, TW, r=1.5, n=4, ink=0.8)
    # a heart is burnt into the top rail
    f.blob([P(0, -47.6), P(-2.6, -50.6), P(-1.6, -52), P(0, -51), P(1.6, -52), P(2.6, -50.6)], RED, n=3, r=1.5, ink=0.7, k=4)
    for sg, y in ((-1, -1), (1, -1)):
        f.limb([P(sg * 10.4, -20), P(sg * 12.2, y)], 2.1, 1.8, TW, r=1.8, n=4)
    f.limb([P(-11, -9), P(11, -9)], 1.3, 1.3, TW, r=1.2, n=3, ink=0.8)
    f.blob([P(-13, -22), P(0, -23.4), P(13, -22), P(14, -18), P(0, -16), P(-14, -18)], ["#5c4418", "#a08038", "#dcc078"], n=3, k=4, tone=lambda X, Y, d: 0.62 - 0.4 * (np.mod((X - at[0]) * 0.6 + (Y - at[1]), 2.8) < 0.9))


def hare(f, at=CHAIRH, kind="soup", eyes="open", look=(0, 0), mouth="smile", ears=((12, 0.0), (32, 0.9)), tilt=0.0, spoon=0.0, shake=0.0, chair=True, breath=0.0, toes=0.0, chew=0.0):
    """In his chair, turned to the fire, his haunches folded under him and his long feet stuck out to the warmth.
    kind: cold (hugging himself), soup (wrapped up, a bowl in his paws), sleep, carrot."""
    if chair:
        harechair(f, at)

    def P(x, y):
        return (at[0] + x + shake * (1 if y < -26 else 0), at[1] + y)
    Q = lambda q: [P(*p) for p in q]                                                       # noqa: E731
    # the scut; the far foot
    f.blob(Q(furry([(14, -30), (19, -32), (21.4, -27), (18.4, -22.6), (13.6, -24)], 1.5, 2.8, 5)), CREAM, sharp=True, r=3, n=4, bias=0.05)
    f.limb(Q([(-3, -25), (-13, -25.4), (-22, -28.4 - toes)]), 4.0, 2.7, HAREC, r=3, n=4, bias=-0.20)
    # back and chest in one line, then the haunch
    sl = -3.0 if kind == "sleep" else 0.0
    b = f.blob(Q(furry([(-7 + sl, -46), (-10.6 + sl, -39), (-9.4, -30), (-5, -21), (6, -19), (15, -22), (17, -31), (14, -41 - breath), (8 + sl, -49 - breath), (0 + sl, -51)], 1.5, 3.6, 7, lambda x, y: x > 6 or y > -34)), HAREC, sharp=True, r=9, n=5)
    f.blob(Q(furry([(-6 + sl, -48), (-10.6 + sl, -42), (-11.4 + sl, -36), (-7.6, -29), (-3.0, -31), (-1.4, -39), (-1.0 + sl, -47)], 2.2, 3.4, 5)), CREAM, sharp=True, r=4, n=4, ink=0, into=b, bias=-0.02)
    for q in ([(-8, -42), (-6.4, -38), (-8, -35)], [(-4.4, -44), (-3.4, -39), (-5, -34)]):
        f.stroke(Q(q), 0.8, "#c89c78", ends=1)
    f.blob(Q(furry([(-6, -24), (-5.4, -32), (2, -37 - breath * 0.5), (11, -34), (15.4, -27), (13, -19.4), (2, -17.6), (-5, -18.6)], 1.1, 3.6, 7, lambda x, y: x > 5)), HAREC, sharp=True, r=7, n=5, ink=0.8, bias=0.05)
    f.stroke(Q([(-3.6, -31), (3, -34.4), (9.4, -31.6)]), 0.9, "#f8d8a0", ends=1)
    # the near foot, long as his face, its sole to the fire
    f.blob(Q([(0, -24.6), (-10, -25.0), (-20, -28.6 - toes), (-25.6, -31.6 - toes * 1.4), (-28.4, -28.4 - toes * 1.4), (-27, -23.6 - toes), (-19.4, -19.6), (-8, -17.4), (1, -18)]), HAREC, r=3.6, n=5, k=6, bias=0.08)
    f.stroke(Q([(-26.6, -26.6 - toes * 1.3), (-23.4, -27.0 - toes)]), 0.8, "#5a3018")
    f.stroke(Q([(-26.4, -29.2 - toes * 1.3), (-23.2, -29.0 - toes)]), 0.8, "#5a3018")
    f.oval(P(-26.6, -26.0 - toes * 1.2), 1.4, 2.6, "#e8a088", ink=0)
    if kind in ("soup", "sleep", "carrot"):
        # a plaid blanket, over his back and the haunch, slipping off behind
        o = f.blob(Q([(-3 + sl, -51.4), (5 + sl, -51.4 - breath), (14.4, -43 - breath), (18.4, -32), (19.6, -19), (16, -10), (8.6, -11.4), (5.4, -20), (3.4, -29), (-1.0, -37), (-6.4 + sl, -44)]), ["#142c50", "#28508c", "#4c84bc", "#8cbcd8"], r=6, n=4, k=6)
        for y in (-45, -36, -27, -18):
            f.stroke(Q([(-6, y + 5), (6, y + 1), (20, y + 3)]), 1.4, "#d83c30", into=o)
        for x in (2.6, 9.6, 15.0):
            f.stroke(Q([(x - 5 + sl, -51), (x, -38), (x + 2.4, -10)]), 1.4, "#f4c850", into=o)
        for x in (8.4, 10.8, 13.2, 15.6):
            f.stroke(Q([(x, -10.8), (x + 0.5, -7.2)]), 1.0, "#8cbcd8")
    HC = P(-1.5 + sl * 1.6, -58.0 - breath * 0.4 + (3.5 if kind == "sleep" else 0.0))
    hare_head(f, HC, 1.0, tilt, eyes, look, mouth, ears, chew=chew)
    AR = dict(r=2.6, n=4)
    if kind == "cold":
        f.limb(Q([(-1, -45), (3.4, -37), (-9.6, -36)]), 3.6, 2.6, HAREC, bias=0.05, **AR)
        f.limb(Q([(-7, -42), (-12, -38.6), (-3.0, -40.6)]), 3.0, 2.4, HAREC, bias=0.0, **AR)
    elif kind == "soup":
        f.limb(Q([(-7, -43), (-14.6, -41), (-17.6, -38.6)]), 3.0, 2.3, HAREC, bias=-0.08, **AR)
        f.blob(Q([(-20.4, -39.4), (-5.6, -39.4), (-7.4, -33.0), (-10.4, -30.6), (-15.6, -30.6), (-18.6, -33.0)]), ["#5c2010", "#a84820", "#e08444", "#ffc488"], r=4, n=4, k=5)
        f.stroke(Q([(-19.2, -36), (-13, -34.4), (-6.8, -36)]), 1.0, "#fff0c8")
        f.oval(P(-13, -39.4), 7.0, 1.9, ["#a84c10", "#f0982c"], n=2, ink=0.8)
        f.oval(P(-15, -39.6), 1.0, 0.6, "#60a040", ink=0)
        f.oval(P(-10.6, -39.2), 1.0, 0.6, "#ffd880", ink=0)
        hx, hy = -8.4 - 5.0 * spoon, -41.0 - 8.6 * spoon                                   # the spoon goes up
        f.stroke([P(hx, hy), P(hx - 3.6, hy - 2.6 + 1.2 * spoon)], 1.3, "#e0dcd8")
        f.oval(P(hx - 4.8, hy - 3.2 + 1.4 * spoon), 1.9, 1.3, "#fffaf0", ink=0.6)
        f.limb(Q([(-0.6, -45), (1.4, -38 - 2 * spoon), (hx, hy)]), 3.6, 2.4, HAREC, bias=0.05, **AR)
    elif kind == "sleep":
        f.limb(Q([(-3, -43), (-3.6, -34), (-12, -31)]), 3.6, 2.4, HAREC, bias=0.05, **AR)
        f.limb(Q([(-9, -41), (-12.6, -35), (-15, -31.4)]), 3.0, 2.3, HAREC, bias=-0.08, **AR)
    elif kind == "carrot":
        f.limb(Q([(-7, -43), (-14, -41), (-15, -37)]), 3.0, 2.3, HAREC, bias=-0.08, **AR)
        carrot(f, P(-19, -34), P(-4.4, -47.6))
        f.limb(Q([(-0.6, -45), (2.6, -37), (-8.4, -40)]), 3.6, 2.4, HAREC, bias=0.05, **AR)


def carrot(f, tip, top, k=1.0):
    vx, vy = top[0] - tip[0], top[1] - tip[1]
    L = math.hypot(vx, vy)
    ux, uy = vx / L, vy / L

    def Q(u, v):
        return (tip[0] + ux * u - uy * v, tip[1] + uy * u + ux * v)
    for a, l_ in ((-0.5, 8), (0.0, 10), (0.5, 8)):
        e = (top[0] + l_ * k * math.cos(math.atan2(uy, ux) + a), top[1] + l_ * k * math.sin(math.atan2(uy, ux) + a))
        f.limb([top, ((top[0] + e[0]) / 2 + 0.8, (top[1] + e[1]) / 2), e], 1.6 * k, 1.1 * k, GREEN, r=1.4, n=3, ink=0.7, bias=0.08)
    o = f.blob([Q(0, 0), Q(L * 0.4, -2.7 * k), Q(L * 0.85, -4.2 * k), Q(L * 1.02, -2.4 * k), Q(L * 1.02, 2.4 * k), Q(L * 0.85, 4.2 * k), Q(L * 0.4, 2.7 * k)], ["#a83808", "#ec6c10", "#ff9c30", "#ffd080"], r=3 * k, n=4, k=5)
    for u in (0.35, 0.55, 0.78):
        f.stroke([Q(L * u, -3 * k), Q(L * (u + 0.03), 0.4 * k)], 0.8, "#b84808", into=o)


def hedgehog(f, at, k=1.0, eyes="open", look=(0, 0), mouth="smile", bonnet=True, ball=False, tilt=0.0, arms="fold", lean=0.0, apron=True, wide=1.0, gown=HOGF):
    """Upright behind the table: a coat of spines like a great collar, a pointed pale face."""
    def P(x, y):
        return (at[0] + x * k * wide + lean * max(0, -y) / 30.0, at[1] + y * k)
    rng = np.random.default_rng(7)
    # spines, ranks of them, from the back forward
    f.oval(P(0, -19), 20.5 * k * wide, 21.0 * k, SPINE, r=8 * k, n=4, bias=-0.10)
    for rank, (rr, m, L) in enumerate(((18.0, 21, 8.0), (14.6, 17, 7.4), (11.0, 13, 6.4))):
        for i in range(m):
            a = -math.pi * 1.14 + math.pi * 1.28 * i / (m - 1) + rng.uniform(-0.05, 0.05)
            x, y = rr * math.cos(a), -18 + rr * math.sin(a)
            x1, y1 = (rr + L) * math.cos(a), -18 + (rr + L) * math.sin(a)
            f.blob([P(x - 2.3 * math.sin(a), y + 2.3 * math.cos(a)), P(x + 2.3 * math.sin(a), y - 2.3 * math.cos(a)), P(x1, y1)], [SPINE[1 + (i + rank) % 2], SPINE[2 + (i + rank) % 2]], sharp=True, n=0, ink=0.6, tone=lambda X, Y, d: 0.55 + 0 * X)
            f.stroke([P((x + x1) / 2, (y + y1) / 2), P(x * 0.12 + x1 * 0.88, y * 0.12 + y1 * 0.88)], 1.1 * k, SPINE[4])
    # the front: a round pale belly, an apron or a jersey
    f.blob([P(-9, -14), P(-11, -6), P(-10, 2), P(10, 2), P(11, -6), P(9, -14)], gown, r=5 * k, n=4, k=5)
    if apron:
        f.blob([P(-6, -13), P(6, -13), P(8.4, 2), P(-8.4, 2)], ["#7c8cac", "#c4d0dc", "#fffaf0"], r=3 * k, n=3, k=3, ink=0.7)
        f.stroke([P(-5, -4), P(5, -4)], 0.9 * k, "#5a84bc")
    H = At(P(0, -21), tilt, k)
    h = f.blob(H([(-9.6, -5), (-6, -10.4), (0, -11.8), (6, -10.4), (9.6, -5), (9.6, 2), (6.6, 7.4), (0, 10), (-6.6, 7.4), (-9.6, 2)]), HOGF, r=6 * k, n=5, k=7, bias=0.05)
    for sg in (-1, 1):
        f.oval(H(sg * 9.0, -7.4), 3.0 * k, 3.0 * k, HOGF, r=2.4 * k, n=4, ink=0.8)
        f.oval(H(sg * 8.8, -7.0), 1.5 * k, 1.6 * k, "#b8644c", ink=0)
        f.tint(H(sg * 6.4, 3.4), 3.0 * k, 2.4 * k, "#f06048", 0.62, into=h)
        eye(f, H, sg * 4.0, -1.0, 2.4, look, eyes, iris="#1c0c10", k=k)
    f.blob(H([(-3.6, 3.0), (0, 1.0), (3.6, 3.0), (3.0, 6.2), (0, 7.4), (-3.0, 6.2)]), HOGF[2:], r=2.6 * k, n=3, ink=0.35, line="#b87850", into=h, bias=0.1)
    f.oval(H(0, 2.6), 1.9 * k, 1.6 * k, BBLACK, r=1.4 * k, n=4, ink=0.5)
    f.oval(H(-0.6, 2.0), 0.55 * k, 0.45 * k, "#ffffff", ink=0)
    if mouth == "smile":
        f.stroke(H([(-2.4, 5.2), (0, 6.8), (2.4, 5.2)]), 1.0 * k, "#6a2418", ends=1)
    elif mouth == "o":
        f.oval(H(0, 6.4), 1.4 * k, 1.6 * k, "#5a1018", ink=0.6)
    else:
        o = f.blob(H([(-3, 4.8), (0, 5.4), (3, 4.8), (1.8, 7.8), (0, 8.4), (-1.8, 7.8)]), "#6a1018", ink=0.6)
        f.oval(H(0, 8.2), 1.6 * k, 1.0 * k, "#f07868", ink=0, into=o)
    # a fringe of little spines, and the mob cap
    if bonnet:
        f.blob(H([(-10.6, -6.6), (-11, -12), (-6, -17.4), (0, -19), (6, -17.4), (11, -12), (10.6, -6.6), (5, -9.4), (0, -10.4), (-5, -9.4)]), WHITE, r=5 * k, n=5, k=6)
        f.stroke(H([(-10.4, -8.4), (-5, -11.2), (0, -12.2), (5, -11.2), (10.4, -8.4)]), 1.9 * k, "#5a94d8")
        for x in (-9, -4.6, 0, 4.6, 9):
            f.oval(H(x, -7.0 - 0.034 * (81 - x * x)), 2.0 * k, 1.5 * k, WHITE, r=1.4, n=3, ink=0.5)
    else:
        for i in range(7):
            x = -7.5 + 2.5 * i
            y = -9.4 - 0.05 * (56 - x * x) * 0.6
            f.blob(H([(x - 1.5, y + 2.0), (x + 1.5, y + 2.0), (x * 1.25, y - 4.0)]), [SPINE[2], SPINE[3]], sharp=True, n=0, ink=0.6, tone=lambda X, Y, d: 0.5 + 0 * X)
    if ball:                                                                          # a glass ball, stuck fast on the crown of his spines
        c = P(9.5, -37)
        C.bauble(f, c, 5.4 * k, RED, lt=(-0.6, 0.2))
    if arms == "fold":
        for sg in (1, -1):
            f.limb([P(sg * 9, -11), P(sg * 10.6, -4), P(sg * 4.6, -2.8)], 3.0 * k, 2.4 * k, gown, r=2.4 * k, n=4, ink=0.8, bias=0.06)
            f.oval(P(sg * 2.6, -2.4), 2.3 * k, 1.9 * k, HOGF, r=1.8, n=3, ink=0.7)
    elif arms == "up":
        for sg in (1, -1):
            f.limb([P(sg * 9, -11), P(sg * 14.6, -14), P(sg * 15, -20)], 3.0 * k, 2.4 * k, gown, r=2.4 * k, n=4, ink=0.8, bias=0.06)
            f.oval(P(sg * 15, -22), 2.3 * k, 2.3 * k, HOGF, r=1.8, n=3, ink=0.7)
    elif arms == "eat":
        for sg in (1, -1):
            f.limb([P(sg * 9, -11), P(sg * 10, -6), P(sg * 4.0, -10)], 3.0 * k, 2.4 * k, gown, r=2.4 * k, n=4, ink=0.8, bias=0.06)
            f.oval(P(sg * 2.8, -11), 2.2 * k, 2.0 * k, HOGF, r=1.8, n=3, ink=0.7)
        f.oval(P(0, -12.4), 3.4 * k, 2.7 * k, ["#7c2c12", "#c86434", "#f0a868"], r=2, n=3, ink=0.7)


def mouse(f, at, k=1.0, eyes="open", look=(0, 0), coat=RED, hat=None, tilt=0.0, arms="fold", face=0.0, mouth="smile", tail=1, hold=None):
    """Nine-tenths ears. Upright on small feet."""
    def P(x, y):
        return (at[0] + x * k, at[1] + y * k)
    if tail:
        f.stroke([P(tail * 4, -1), P(tail * 9, 0.4), P(tail * 12, -3), P(tail * 11, -7)], 1.7 * k, INK)
        f.stroke([P(tail * 4, -1), P(tail * 9, 0.4), P(tail * 12, -3), P(tail * 11, -7)], 0.9 * k, "#f0a890")
    for sg in (-1, 1):
        f.oval(P(sg * 2.6, -0.8), 2.4 * k, 1.3 * k, "#f0b098", ink=0.7)
    f.blob([P(-3.4, -12), P(-5.2, -6), P(-4.6, -1), P(4.6, -1), P(5.2, -6), P(3.4, -12)], coat, r=3.4 * k, n=4, k=5, ink=0.9)
    H = At(P(0, -16.4), tilt, k)
    for sg in (-1, 1):
        f.oval(H(sg * 6.0 + face * 0.2, -5.0), 4.3 * k, 4.5 * k, MOUSEC, r=3 * k, n=4, ink=0.9)
        f.oval(H(sg * 5.9 + face * 0.2, -4.6), 2.8 * k, 3.0 * k, ["#c87060", "#f8b8a0"], r=2, n=2, ink=0)
    h = f.blob(H([(-6, -2.4), (-3.6, -5.8), (0, -6.6), (3.6, -5.8), (6, -2.4), (5.4, 2), (2.6, 4.6), (0, 5.4), (-2.6, 4.6), (-5.4, 2)]), MOUSEC, r=4 * k, n=5, k=6, ink=0.9, bias=0.08)
    for sg in (-1, 1):
        f.tint(H(sg * 3.8 + face * 0.6, 1.8), 1.9 * k, 1.5 * k, "#f06850", 0.65, into=h)
        eye(f, H, sg * 2.5 + face * 0.7, -1.2, 1.7, look, eyes, k=k, line=0.8)
    f.oval(H(face * 1.1, 1.7), 1.2 * k, 1.0 * k, ["#c04858", "#ff90a0"], r=1, n=2, ink=0.5)
    if mouth == "smile":
        f.stroke(H([(face * 1.0 - 1.5, 3.0), (face * 1.0, 3.9), (face * 1.0 + 1.5, 3.0)]), 0.9 * k, "#5a2420", ends=1)
    elif mouth == "o":
        f.oval(H(face, 3.6), 1.0 * k, 1.2 * k, "#5a1018", ink=0.5)
    if hat is not None:
        f.blob(H([(-5.6, -4.4), (-3, -9.4), (2, -12), (7, -10.6), (9.6, -6), (7.4, -6.6), (4.4, -7.4), (5.4, -4.4)]), hat, r=3 * k, n=4, k=5, ink=0.8)
        f.limb(H([(-5.8, -4.4), (0, -6.4), (5.8, -4.4)]), 1.5 * k, 1.5 * k, WHITE, r=1.3, n=3, ink=0.7)
        f.oval(H(9.8, -5.4), 1.7 * k, 1.7 * k, WHITE, r=1.4, n=3, ink=0.7)
    if hold:
        hold(f, P)
    if arms == "fold":
        for sg in (1, -1):
            f.limb([P(sg * 3.6, -10), P(sg * 5.4, -7), P(sg * 1.6, -6.4)], 1.5 * k, 1.2 * k, coat, r=1.3, n=3, ink=0.7)
            f.oval(P(sg * 1.4, -6.4), 1.1 * k, 1.1 * k, "#f0b098", ink=0.5)
    elif arms == "up":
        for sg in (1, -1):
            f.limb([P(sg * 3.6, -10), P(sg * 7, -11.6), P(sg * 7.4, -15.4)], 1.5 * k, 1.2 * k, coat, r=1.3, n=3, ink=0.7)
            f.oval(P(sg * 7.4, -16), 1.2 * k, 1.2 * k, "#f0b098", ink=0.5)


def mole(f, at, k=1.0, eyes="shut", tilt=0.0, nose=0.0, mouth="smile", specs="up", drop=0.0, feel=0.0):
    """Black velvet, a pink nose that does his looking, a digger's paws; his lantern before him."""
    def P(x, y):
        return (at[0] + x * k, at[1] + y * k + drop * (1 if y < -8 else 0))
    f.blob([P(-13, 2), P(-14.6, -10), P(-10, -22), P(0, -26), P(10, -22), P(14.6, -10), P(13, 2)], MOLEC, r=8 * k, n=5, k=6)
    f.blob([P(-9, 2), P(-10, -8), P(0, -13), P(10, -8), P(9, 2)], ["#5c3010", "#a86424", "#e0a048"], r=4, n=3, k=4, ink=0.8)                          # a leather jerkin
    f.stroke([P(0, -12), P(0, 1)], 0.8, "#5c3010")
    H = At(P(0, -27), tilt, k)
    f.blob(H([(-11, 0), (-10, -8), (-4, -13), (4, -13), (10, -8), (11, 0), (8, 7), (0, 10), (-8, 7)]), MOLEC, r=8 * k, n=5, k=7)
    f.stroke(H([(-7, -7), (-3, -10.4), (2, -10.6)]), 1.2 * k, "#aca0b0", ends=1)
    # his snout, and the nose at its end like a flower
    f.blob(H([(-5.4, 0), (0, -2.4), (5.4, 0), (5, 5.4), (0, 8), (-5, 5.4)]), ["#4a4050", "#6c5e6c", "#94848c"], r=4 * k, n=3, k=6, ink=0)
    nx = nose
    f.oval(H(nx, 2.0), 3.3 * k, 2.8 * k, ["#b04454", "#f07c80", "#ffb8ac"], r=2.4 * k, n=3, ink=0.8)
    f.oval(H(nx - 1.0, 1.0), 0.9 * k, 0.7 * k, "#fff0ec", ink=0)
    f.oval(H(nx - 1.0, 2.8), 0.5 * k, 0.6 * k, "#7c2030", ink=0)
    f.oval(H(nx + 1.2, 2.8), 0.5 * k, 0.6 * k, "#7c2030", ink=0)
    for sg in (-1, 1):
        if eyes == "open":
            f.oval(H(sg * 5.4, -3.6), 1.5 * k, 1.7 * k, "#fff8ec", ink=0.5)
            f.oval(H(sg * 5.2, -3.4), 0.9 * k, 1.1 * k, "#0c0810", ink=0)
        else:
            f.stroke(H([(sg * 5.4 - 2, -3.4), (sg * 5.4, -2.2), (sg * 5.4 + 2, -3.4)]), 1.2 * k, "#dcd0d8")
        for a in (0, 1):
            f.stroke(H([(sg * 4.6, 3 + a * 1.6), (sg * 11, 2.4 + a * 3.6)]), 0.5 * k, "#dcd0d8", alpha=0.6)
    if mouth == "smile":
        f.stroke(H([(-2.6, 5.4), (0, 6.8), (2.6, 5.4)]), 0.9 * k, "#5a1c28", ends=1)
    else:
        f.oval(H(0, 6.4), 1.5 * k, 1.5 * k, "#5a1018", ink=0.5)
    # a red knitted cap
    f.blob(H([(-10.4, -7), (-8, -14.6), (0, -18), (8, -14.6), (10.4, -7), (0, -10.4)]), RED, r=5 * k, n=4, k=6)
    f.limb(H([(-10.6, -6.6), (0, -10.4), (10.6, -6.6)]), 2.1 * k, 2.1 * k, CREAM, r=1.8, n=4, ink=0.8)
    f.oval(H(0, -18.6), 2.8 * k, 2.7 * k, CREAM, r=2.2, n=4, ink=0.8)
    yy = -9.4 if specs == "up" else -3.0                                             # his spectacles, where he will not think of looking
    for sg in (-1, 1):
        ring = [(sg * 4.6 + 3.7 * math.cos(q), yy + 3.4 * math.sin(q)) for q in np.linspace(0, TAU, 9)[:-1]]
        if specs != "up":
            f.oval(H(sg * 4.6, yy), 3.6 * k, 3.3 * k, "#fff8ec", ink=0)
            f.oval(H(sg * 4.6 - 0.3, yy + 0.2), 1.9 * k, 2.1 * k, "#1a0c14", ink=0)
            f.oval(H(sg * 4.6 - 0.9, yy - 0.7), 0.8 * k, 0.8 * k, "#ffffff", ink=0)
        f.stroke(H(ring), 1.1 * k, "#e8c050", k=3, closed=True)
    f.stroke(H([(-1.0, yy), (1.0, yy)]), 1.0 * k, "#e8c050")
    for sg in (1, -1):                                                              # those paws
        c = P(sg * 9 + (feel if sg < 0 else -feel * 0.4), -1.4 - abs(feel) * (0.5 if sg < 0 else 0))
        f.blob([(c[0] - 4.6, c[1] + 2), (c[0] - 5, c[1] - 2), (c[0], c[1] - 3.8), (c[0] + 5, c[1] - 2), (c[0] + 4.6, c[1] + 2)], ["#b0585c", "#f0948c", "#ffc8b8"], r=3, n=3, k=5, ink=0.9)
        for a in (-3, -1, 1, 3):
            f.stroke([(c[0] + a, c[1] + 0.6), (c[0] + a * 1.2, c[1] + 3.6)], 1.0, "#fff4e4")


# ----------------------------------------------------------------------------------------------- the rooms in the trunk --
def squirrel_head(f, c, k=1.0, tilt=0.0, eyes="shut", look=(0, 0), mouth="smile", cap=None, face=0.0):
    P = At(c, tilt, k)
    for sg in (-1, 1):                                                                  # tufted ears
        f.blob(P([(sg * 3, -7), (sg * 5.4, -14), (sg * 7.4, -18), (sg * 8.6, -12), (sg * 8.4, -5)]), SQ, r=2.4 * k, n=4, k=4, ink=0.9)
        f.blob(P([(sg * 5, -7.4), (sg * 6.4, -12.4), (sg * 7.2, -7)]), "#f8c090", ink=0, sharp=True)
    h = f.blob(P([(-8.4, -3), (-6, -8.4), (0, -10), (6, -8.4), (8.4, -3), (8.8, 2.4), (5.6, 7), (0, 8.4), (-5.6, 7), (-8.8, 2.4)]), SQ, r=6 * k, n=5, k=7, ink=0.9, bias=0.04)
    f.blob(P([(-6, 2.6), (face, 0.4), (6, 2.6), (5, 6.6), (0, 8), (-5, 6.6)]), CREAM, r=3 * k, n=3, ink=0, into=h, bias=0.05)
    for sg in (-1, 1):
        eye(f, P, sg * 4.0 + face * 0.6, -1.4, 2.2, look, eyes, k=k)
        f.tint(P(sg * 6.2, 2.6), 2.2 * k, 1.8 * k, "#f05c40", 0.6, into=h)
    f.oval(P(face, 2.2), 1.5 * k, 1.1 * k, "#3a140c", ink=0)
    if mouth == "smile":
        f.stroke(P([(face - 1.8, 4.2), (face, 5.4), (face + 1.8, 4.2)]), 0.9 * k, "#6a2014", ends=1)
    elif mouth == "o":
        f.oval(P(face, 5.2), 1.3 * k, 1.4 * k, "#5a1018", ink=0.5)
    if cap:
        f.blob(P([(-8.4, -5), (-5, -11), (2, -15), (9, -14), (14, -9), (12, -8), (6, -9.4), (8.4, -5)]), cap, r=3 * k, n=4, k=5, ink=0.9)
        f.limb(P([(-8.6, -4.6), (0, -7.4), (8.6, -4.6)]), 1.9 * k, 1.9 * k, WHITE, r=1.6, n=3, ink=0.7)
        f.oval(P(14, -7.6), 2.2 * k, 2.2 * k, WHITE, r=1.8, n=3, ink=0.7)
    return P


def patchwork(X, Y, ox, oy, sag, size=5.0, seed=3):
    """Colour and tone of a quilt of patches, each with a bit of a pattern, sewn with pale thread."""
    v = Y - oy - sag(X)
    i, j = np.floor((X - ox) / size), np.floor(v / size)
    q = F.hash2(i, j, seed)
    pal = [RED, BLUE, GREEN, GOLD, CREAM, ["#3c1840", "#6c3470", "#a868a4", "#e0b0d8", "#fff0ff"]]
    a, b = np.mod(X - ox, size), np.mod(v, size)
    t = 0.56 + 0.12 * (F.hash2(i, j, seed + 1) - 0.5) + 0.14 * (np.mod(a + b, 2.6) < 1.0) * (F.hash2(i, j, seed + 2) > 0.5) - 0.16 * ((a < 0.7) | (b < 0.7))
    rgb = np.zeros(X.shape + (3,), np.float32)
    for k, c in enumerate(pal):
        rgb = np.where((np.floor(q * len(pal)) == k)[..., None], ramp(c, steps(t, 5)), rgb)
    return rgb


def hammock(f, a, b, sag, depth=9.0, seed=3, swing=0.0):
    """Hung by its two ends, of patches; what lies in it is drawn before."""
    n = 14
    top = [(a[0] + (b[0] - a[0]) * i / n + swing * math.sin(math.pi * i / n), a[1] + (b[1] - a[1]) * i / n + sag * math.sin(math.pi * i / n) ** 0.9) for i in range(n + 1)]
    low = [(x, y + depth * math.sin(math.pi * i / n) ** 0.7) for i, (x, y) in enumerate(top)]
    pts = top + low[::-1]
    sl = f.box(min(a[0], b[0]) - 4, min(a[1], b[1]) - 4, max(a[0], b[0]) + 4, max(a[1], b[1]) + sag + depth + 6)
    if sl is None:
        return
    X, Y = f.X[sl], f.Y[sl]
    d = F.poly(X, Y, pts)
    f.lay(sl, rgb8(INK), aa(d - 1.0))
    xs = np.array([p[0] for p in top])
    ys = np.array([p[1] for p in top])
    c = patchwork(X, Y, a[0] + swing, a[1], lambda x: np.interp(x, xs, ys) - a[1], 5.2, seed)
    f.lay(sl, c * (0.72 + 0.5 * F.relief(d, 6, f.lt))[..., None], aa(d))
    f.stroke(top, 1.5, "#f8e0b0", k=1)
    for p, sg in ((a, -1), (b, 1)):
        f.stroke([(p[0], p[1]), (p[0] + sg * 5, p[1] - 5)], 2.4, INK)
        f.stroke([(p[0], p[1]), (p[0] + sg * 5, p[1] - 5)], 1.3, "#d8b070")
        f.oval((p[0] + sg * 5, p[1] - 5), 2.0, 2.0, HONEY, r=1.6, n=3, ink=0.8)


H1, H2 = ((92, 292), (150, 286)), ((90, 324), (150, 330))                    # where the hammocks hang


def sleeper1(f, breath=0.0, tail=0.0, eyes="shut", up=0.0):
    """The elder squirrel, on his back, his tail over him for a quilt, and hanging down."""
    a, b = H1
    y = 300.0
    f.blob([(110, y + 6), (112, y - 7 - breath), (124, y - 10 - breath * 1.4), (138, y - 6 - breath), (144, y + 4), (130, y + 10)], SQ, r=6, n=5, k=6)
    squirrel_head(f, (106, y - 7 - up), 0.98, -10, eyes, cap=None if up else GREEN)
    f.blob([(120, y - 6), (128, y - 15 - breath), (140, y - 14 - breath), (147, y - 6), (150, y + 3), (143, y + 1), (134, y - 3), (126, y + 2)], SQ, r=5, n=5, k=6, bias=0.10)          # the tail lies on him
    for q in ([(126, y - 6), (134, y - 11 - breath), (142, y - 9)], [(130, y - 2), (138, y - 6), (146, y - 1)]):
        f.stroke(q, 0.9, "#ffcc78", ends=1)
    hammock(f, a, b, 13, 10, 3)


def sleeper2(f, breath=0.0, tail=0.0, eyes="shut"):
    """The younger, curled the other way, one arm hanging out."""
    a, b = H2
    y = 336.0
    f.blob([(104, y + 6), (104, y - 5), (116, y - 9 - breath), (128, y - 7 - breath), (134, y + 4), (120, y + 10)], ["#5c2410", "#a04c1c", "#d87c34", "#f4b060", "#ffe0a0"], r=6, n=5, k=6)
    squirrel_head(f, (133, y - 8), 0.92, 12, eyes, cap=RED)
    hammock(f, a, b, 12, 10, 9)
    f.limb([(122, y + 3), (121, y + 10), (118 + tail, y + 17)], 2.1, 1.6, SQ, r=1.8, n=4, ink=0.8)
    # his tail falls over the side
    f.blob([(104, y + 3), (99, y + 12), (96 + tail, y + 22), (100 + tail * 1.4, y + 28), (107 + tail, y + 24), (109, y + 14), (111, y + 6)], SQ, r=4, n=5, k=6, bias=0.05)
    f.stroke([(105, y + 7), (102, y + 16), (101 + tail, y + 24)], 1.0, "#ffcc78", ends=1)


def reader(f, page=0.0, eyes="half", look=(0.3, 1.2)):
    """The elder, propped up in his hammock with a book on his knees and his tail behind him for a bolster."""
    a, b = H1
    y = 300.0
    f.blob([(97, y - 2), (91, y - 12), (92, y - 24), (99, y - 29), (105, y - 25), (102, y - 18), (105, y - 8), (106, y + 2)], SQ, r=5, n=5, k=6, bias=0.04)
    f.stroke([(98, y - 4), (95, y - 14), (98, y - 24)], 1.0, "#ffcc78", ends=1)
    f.blob([(104, y + 6), (104, y - 6), (110, y - 10), (118, y - 7), (124, y + 4), (114, y + 9)], SQ, r=6, n=5, k=6)
    f.blob([(107, y - 6), (112, y - 8), (117, y - 2), (113, y + 5), (107, y + 4)], CREAM, r=4, n=3, k=5, ink=0, into=f.last)
    f.limb([(118, y + 4), (127, y - 5), (134, y + 4)], 4.4, 3.2, SQ, r=3, n=4)
    squirrel_head(f, (112, y - 16), 0.98, 8, eyes, look, cap=GREEN, face=1.2)
    f.blob([(119, y - 7), (124, y - 12.4), (128, y - 8.4), (133.4, y - 12.0), (135, y - 4), (129, y - 0.6), (124.6, y - 3)], BLUE, sharp=True, r=2, n=4, ink=0.9)
    f.blob([(120.6, y - 7.4), (124.4, y - 11.4), (128, y - 7.4), (128.6, y - 2.4), (125, y - 4.4)], CREAM[2:], sharp=True, n=2, r=2, ink=0.5, line="#8c5c3c")
    if page:
        f.blob([(128, y - 7.4), (127 + 3 * page, y - 14), (130.6 + 2 * page, y - 12), (129, y - 3)], "#fff8e8", sharp=True, ink=0.6)
    f.limb([(108, y - 5), (113, y + 0.6), (121, y - 4.4)], 2.4, 1.9, SQ, r=2, n=4, ink=0.8)
    hammock(f, a, b, 13, 10, 3)


def brusher(f, k=0.0, eyes="open"):
    """The younger one sits with the great tail in his lap and brushes it, which takes all evening."""
    a, b = H2
    y = 336.0
    f.blob([(120, y + 7), (119, y - 5), (125, y - 10), (134, y - 8), (139, y + 2), (130, y + 9)], SQ, r=6, n=5, k=6)
    squirrel_head(f, (131, y - 16), 0.94, -8, eyes, (-0.7, 0.8), cap=RED, face=-1.0)
    f.blob([(126, y + 4), (116, y + 4), (106, y - 4), (101, y - 16), (104, y - 25), (111, y - 26), (113, y - 19), (114, y - 10), (121, y - 4), (128, y - 2)], SQ, r=5, n=5, k=6, bias=0.10)
    for q in ([(122, y + 1), (110, y - 4), (105, y - 17)], [(120, y - 1), (111, y - 9), (109, y - 22)]):
        f.stroke(q, 0.9, "#ffcc78", ends=1)
    bx, by = 115.0 - 6.0 * k, y - 8.0 - 9.0 * k
    f.limb([(128, y - 6), (124, y - 1.6 - 3 * k), (bx + 4, by)], 2.5, 1.9, SQ, r=2, n=4, ink=0.8)
    f.stroke([(bx + 5.6, by + 1.0), (bx - 2.0, by - 2.4)], 2.8, INK)
    f.stroke([(bx + 5.6, by + 1.0), (bx - 2.0, by - 2.4)], 1.6, "#d89850")
    for i in range(4):
        f.stroke([(bx - 1.6 + 1.3 * i, by - 1.8 + 0.6 * i), (bx - 2.8 + 1.3 * i, by + 0.8 + 0.6 * i)], 0.8, "#fff0d8")
    hammock(f, a, b, 12, 10, 9)


def upstairs(hs):
    """The squirrels' room: hammocks (clips), a window, the clock, a bunk of matchboxes, and the winter's caps and skates on pegs."""
    s = hs.s

    def pane(f):
        c = (226.0, 288.0)
        f.oval(c, 16.5, 16.5, HONEY, n=5, ink=1.1, tone=lambda X, Y, d: 0.60 - 0.45 * (np.mod(np.arctan2(Y - c[1], X - c[0]) / (TAU / 9), 1.0) < 0.05) + 0.016 * (c[1] - Y) + 0.14 * (F.noise(X, Y, (2, 6), 3) - 0.5))
    hs.fig(206, 268, 246, 308, pane, shadow=(-2, 3, 0.45))
    c = (226.0, 288.0)
    w = s.win(c[0] - 13, c[1] - 13, c[0] + 13, c[1] + 13)
    X, Y = s.grid(w)
    q = np.hypot(X - c[0], Y - c[1])
    hill = c[1] + 6 - 2 * np.sin(X / 5.0)
    col = np.where((Y > hill)[..., None], ramp(["#7098d0", "#d8ecff"], steps(1 - (Y - hill) / 8, 3)), ramp(["#0c1c50", "#1c4080", "#3c78b4"], steps((Y - c[1] + 13) / 21, 5)))
    hs.put(w, col, aa(q - 12.4), 1)
    hs.pane = (c[0], c[1], 11.6)

    def bars(f):
        f.shape(lambda X, Y: np.abs(np.hypot(X - c[0], Y - c[1]) - 12.4) - 0.6, (c[0] - 13, c[1] - 13, c[0] + 13, c[1] + 13), INK, ink=0)
        f.stroke([(c[0], c[1] - 12), (c[0], c[1] + 12)], 1.9, "#8a5024")
        f.stroke([(c[0] - 12, c[1]), (c[0] + 12, c[1])], 1.9, "#8a5024")
        f.blob([(c[0] - 10, c[1] + 7), (c[0] - 5, c[1] + 9), (c[0] - 1, c[1] + 9), (c[0] - 1, c[1] + 11.6), (c[0] - 6, c[1] + 10.6)], "#ffffff", ink=0, sharp=True)
        f.blob([(c[0] + 1, c[1] + 9.4), (c[0] + 6, c[1] + 8.4), (c[0] + 10, c[1] + 6.6), (c[0] + 6, c[1] + 10.8), (c[0] + 1, c[1] + 11.8)], "#ffffff", ink=0, sharp=True)
        # the shutter, folded back, with a heart sawn in it
        f.blob([(244, 270), (252, 272), (252, 304), (244, 307)], BLUE, sharp=True, r=3, n=4, k=2, tone=lambda X, Y, d: 0.60 - 0.3 * (np.mod(X - 244, 4.0) < 0.8) + 0.2 * (F.noise(X, Y, (3, 12), 3) - 0.5))
        f.blob([(248, 292), (245.6, 288.6), (246.6, 286.6), (248, 288), (249.6, 286.6), (250.6, 288.8)], "#1c0c0a", ink=0)
    hs.fig(208, 264, 256, 312, bars)

    def clock(f):
        """A woodpecker keeps the time: his hole over the dial, two cones for weights."""
        x, y = 197.0, 268.0
        f.blob([(x - 9, y + 12), (x - 10, y - 4), (x - 6, y - 13), (x, y - 17), (x + 6, y - 13), (x + 10, y - 4), (x + 9, y + 12)], BARK, r=5, n=5, k=5, bias=0.10)
        f.blob([(x - 12, y - 7), (x, y - 21), (x + 12, y - 7), (x + 9, y - 6), (x, y - 16), (x - 9, y - 6)], MOSS, sharp=True, r=2, n=4)
        f.oval((x, y - 8.4), 3.3, 3.3, "#140806", ink=0.8, line="#c88c50")
        f.oval((x, y + 3), 6.8, 6.8, ["#c09468", "#f4dcac", "#fff4d8"], r=2, n=3, ink=0.9)
        for k in range(12):
            a = k * TAU / 12
            f.oval((x + 5.2 * math.sin(a), y + 3 - 5.2 * math.cos(a)), 0.55, 0.55, "#5a2410", ink=0)
        f.stroke([(x, y + 3), (x + 1.0, y - 1.4)], 1.0, "#2a1010")
        f.stroke([(x, y + 3), (x - 2.4, y + 1.6)], 1.3, "#2a1010")
        f.oval((x, y + 3), 1.0, 1.0, "#c02020", ink=0)
        for sg, L in ((-1, 22), (1, 15)):
            f.stroke([(x + sg * 5, y + 12), (x + sg * 5, y + 12 + L)], 0.8, "#c89848")
            cx, cy = x + sg * 5, y + 15 + L
            f.blob([(cx - 2, cy - 4), (cx + 2, cy - 4), (cx + 3, cy), (cx, cy + 6), (cx - 3, cy)], ["#3a1c10", "#744428", "#a87848"], r=2, n=3, ink=0.7, k=4)
            for q in (-2, 0.4, 2.6):
                f.stroke([(cx - 2.2, cy + q), (cx, cy + q + 1.0), (cx + 2.2, cy + q)], 0.6, "#2a120c")
    hs.fig(180, 244, 214, 316, clock, shadow=(-2, 3, 0.45))

    def lamp(f):
        """A firefly-yellow paper lantern on the stair's side."""
        x, y = 160.0, 296.0
        f.stroke([(150, 282), (157, 280), (x, 284), (x, y - 9)], 1.8, "#3a2016")
        f.stroke([(150, 281.4), (157, 279.4), (x, 283.4)], 0.8, "#b8885c")
        f.blob([(x - 5, y - 8), (x + 5, y - 8), (x + 7.4, y), (x + 5, y + 8), (x - 5, y + 8), (x - 7.4, y)], ["#e08c28", "#ffcc58", "#fff6b8"], n=3, k=5, ink=1.0, tone=lambda X, Y, d: 1.05 - np.hypot(X - x, Y - y - 1) / 9.5 - 0.16 * (np.mod(Y - y + 8, 4.0) < 0.9))
        for q in (-8.6, 8.6):
            f.stroke([(x - 4.4, y + q), (x + 4.4, y + q)], 1.8, "#7c4420")
        for q, w_ in ((-4.6, 6.0), (0.2, 7.2), (5.0, 6.0)):                              # its ribs, and the fireflies' own light behind the paper
            f.stroke([(x - w_, y + q), (x, y + q + 0.9), (x + w_, y + q)], 0.9, "#c06818")
        f.oval((x - 0.4, y + 2.4), 2.0, 2.4, "#fffce8", ink=0)
        f.stroke([(x, y + 9), (x, y + 14)], 1.0, "#c02828")
    hs.fig(144, 274, 172, 312, lamp, em=0.8)

    def pegs(f):
        """Skates, a scarf, a snow shovel; a drawing the small one made."""
        f.shape(lambda X, Y: F.box(X, Y, 88, 262, 148, 266, 1.0), (88, 262, 148, 266), HONEY, n=5, tone=lambda X, Y, d: 0.55 + 0.3 * (F.grain(X, Y, 3) - 0.5) - 0.05 * (Y - 264))
        for x in (95, 108, 121, 134, 143):
            f.oval((x, 265), 1.5, 1.7, HONEY, r=1.2, n=3, ink=0.7, bias=0.12)
        # skates
        for dx, dy in ((0, 0), (5, 2.4)):
            f.stroke([(95, 266), (93.4 + dx, 270 + dy)], 0.7, "#e8d8b8")
            f.blob([(91 + dx, 270 + dy), (95.4 + dx, 270 + dy), (95.8 + dx, 274 + dy), (99.6 + dx, 275.4 + dy), (99.4 + dx, 278 + dy), (91 + dx, 278 + dy)], ["#5c2814", "#a45428", "#dc8c4c"], r=2, n=3, k=3, ink=0.8)
            f.stroke([(90 + dx, 280 + dy), (100.4 + dx, 280 + dy), (101.6 + dx, 278.4 + dy)], 1.0, "#d8e4ec", k=2)
        # a long scarf
        for x0, L, c in ((107, 17, "#d03028"), (110, 13, "#d03028")):
            f.blob([(x0 - 1.8, 265), (x0 + 1.8, 265), (x0 + 2.2, 265 + L), (x0 - 2.2, 265 + L)], RED, sharp=True, r=2, n=4, ink=0.8)
            for q in range(3, int(L), 5):
                f.stroke([(x0 - 2, 266 + q), (x0 + 2, 266 + q)], 1.8, "#fff0dc", into=f.last)
        # a cap with ear flaps
        f.blob([(116, 272), (117, 267.4), (121, 265.4), (125, 267.4), (126, 272), (125.4, 276), (123.6, 275.6), (123.4, 272), (118.6, 272), (118.4, 275.6), (116.6, 276)], ["#1c2c54", "#3c5c9c", "#78a0d0"], r=3, n=3, k=4, ink=0.8)
        f.stroke([(116.4, 271.6), (125.6, 271.6)], 1.7, "#f4e8d8")
        # the drawing: a sun, a house, a squirrel as big as the house
        f.blob([(130, 266), (146.6, 267.4), (145.6, 280.6), (129.4, 279)], "#fff4dc", sharp=True, ink=0.8, line="#8c6040")
        f.oval((142, 270.6), 1.7, 1.7, "#f0a020", ink=0)
        f.stroke([(132, 277), (132, 272.6), (134.6, 270.4), (137, 272.8), (137, 277.4), (132, 277)], 0.7, "#c03020", k=1)
        f.stroke([(139.4, 277.6), (140.6, 273.6), (142.4, 277.8)], 0.8, "#c86420", k=1)
        f.stroke([(142.4, 277.4), (145, 274.6), (143.6, 272.6)], 1.2, "#c86420")
    hs.fig(84, 256, 152, 288, pegs, shadow=(-1, 3, 0.4))

    def bunk(f):
        """Three matchboxes, one on another, pulled out a little for beds."""
        for i in range(3):
            y = 351 - 13.6 * i
            f.shape(lambda X, Y: F.box(X, Y, 206, y - 12.6, 244, y, 0.8), (206, y - 13, 244, y), (["#1c3c64", "#3468a0", "#70a8d4"], ["#6a1820", "#b83438", "#ec7460"], ["#5c4410", "#b88c24", "#f0cc60"])[i], r=3, n=3, tone=lambda X, Y, d, y=y: 0.62 - 0.02 * (Y - y + 12) - 0.004 * (X - 206))
            # its label: a star, a swan, a ship
            f.oval((236, y - 6.4), 5.0, 4.2, "#fff0cc", ink=0.6, line="#5a2c14")
            if i == 0:
                f.blob([(236 + (3.2 if k % 2 == 0 else 1.4) * math.sin(k * math.pi / 5), y - 6.4 - (3.2 if k % 2 == 0 else 1.4) * math.cos(k * math.pi / 5)) for k in range(10)], "#d02828", sharp=True, ink=0)
            elif i == 1:
                f.stroke([(238.6, y - 8.4), (237.2, y - 8.8), (237.4, y - 6.4), (234.4, y - 5.2)], 1.2, "#2858a0")
                f.oval((234.6, y - 5.0), 2.2, 1.2, "#2858a0", ink=0)
            else:
                f.blob([(233, y - 5), (239, y - 5), (238, y - 3.6), (234, y - 3.6)], "#8c4418", sharp=True, ink=0)
                f.blob([(236, y - 9.6), (239, y - 5.8), (236, y - 5.8)], "#d02828", sharp=True, ink=0)
            f.stroke([(207, y - 0.8), (243, y - 0.8)], 1.3, "#5a3020")                     # the striking strip
            # the drawer, out to the left: a bed with a white sheet
            f.shape(lambda X, Y: F.box(X, Y, 196, y - 9.4, 222, y - 0.4, 0.8), (196, y - 10, 222, y), ["#8c5c30", "#d8a868", "#fce0a8"], r=2, n=3, tone=lambda X, Y, d, y=y: 0.75 - 0.045 * (Y - y + 9))
            f.blob([(198, y - 9.4), (199, y - 12.2), (204, y - 12.6), (206, y - 10), (221, y - 10.6), (221, y - 7.4), (198, y - 7.4)], WHITE, r=2, n=4, k=3, ink=0.7)
    hs.fig(190, 306, 250, 356, bunk, shadow=(-2, 2, 0.45))


def pantry(hs):
    """The lower room: shelves of the summer put by, a jar of glow-worms, sacks and a cheese; across the stair, a leaf bed with a quilt."""
    def shelves(f):
        for y in (393, 422):
            f.shape(lambda X, Y: F.box(X, Y, 74, y, 154, y + 4.4, 1), (74, y, 154, y + 5), HONEY, n=5, tone=lambda X, Y, d, y=y: 0.58 + 0.28 * (F.grain(X, (Y - y) * 2, int(y)) - 0.5) - 0.07 * (Y - y - 2))
            for x in (84, 144):
                f.stroke([(x, y + 5), (x, y + 10), (x - 5, y + 5)], 2.0, "#4a2814", k=2)
        r_ = "#8c1428"
        jar(f, 82, 392.6, 11, 16, ["#4a0818", "#9c1430", "#e04858", "#ff9c98"], label=r_, bits=["#6a0818", "#d02c40"])
        jar(f, 107, 392.6, 12, 18, ["#5c2806", "#a85810", "#e09420", "#ffc850"], lid=("#4c5c1c", "#8ca03c", "#c8d878"), label="#7c3010")
        jar(f, 121, 392.6, 10, 14, ["#241040", "#4c2878", "#8054b0", "#b890dc"], lid=("#1c3c64", "#3c70a8", "#80b0d8"), label="#5c3088", bits=["#2c1450", "#6c40a0"])
        jar(f, 135, 392.6, 11, 17, ["#1c3c14", "#487828", "#84b048", "#c8e488"], label="#487828", bits=["#2c5418", "#98c058"])
        jar(f, 148, 392.6, 9, 12, ["#6a2408", "#b85018", "#f09440", "#ffd0a0"], lid=("#6a4c10", "#c09c30", "#f0dc80"))
        # the second shelf: a cheese, a crock, acorns heaped in a dish, a row of apples, a honeycomb
        f.blob([(77, 421.6), (77, 413), (84, 409), (95, 411), (96, 421.6)], ["#a86410", "#e8ac2c", "#ffdc6c", "#fff8c0"], r=3, n=4, k=3)
        f.blob([(84, 409), (95, 411), (96, 415), (78, 414)], ["#ffe488", "#fff8c8"], sharp=True, n=2, ink=0.5)
        for a, b, r in ((82, 417.4, 1.7), (89, 418.6, 1.3), (91.6, 415.8, 1.0)):
            f.oval((a, b), r, r, "#b87818", ink=0)
        f.blob([(100, 412), (111, 412), (113, 416), (111.6, 421.8), (99.4, 421.8), (98, 416)], CLAY, r=4, n=5, k=4)
        f.stroke([(98.6, 416), (105.5, 417.6), (112.6, 416)], 1.4, "#fff0d0")
        f.blob([(99.4, 412), (105.5, 409), (111.6, 412)], ["#5c2814", "#9c5028"], n=2, ink=0.8, k=3)
        f.oval((105.5, 408.6), 1.4, 1.3, CLAY, ink=0.7, r=1, n=2)
        for a, b in ((118, 419), (122.4, 419.4), (126.8, 419), (120, 415.4), (124.6, 415.4), (122.4, 412.2)):
            acorn(f, a, b - 1.4, 0.72, turn=(a * 37) % 50 - 25)
        f.blob([(114, 418), (131, 418), (128.6, 421.8), (116.4, 421.8)], ["#1c3c64", "#4478b0", "#a8cce8"], r=2, n=3, k=3, ink=0.8)
        for a, c_ in ((136.4, RED), (143.2, ["#4c6410", "#94a828", "#d4dc60", "#fcfcb0"]), (150, RED)):
            f.oval((a, 418.2), 3.5, 3.5, c_, r=3, n=4, ink=0.8, bias=0.05)
            f.stroke([(a, 415), (a + 0.8, 413)], 0.8, "#4a2410")
        # strings of mushrooms and red peppers under the shelf
        p = [(78, 398), (92, 404), (106, 398)]
        f.stroke(p, 0.7, "#e8c890")
        for i, (x, y) in enumerate(curve(p, 4)[1:-1]):
            f.blob([(x - 2.2, y + 1.4), (x, y - 1.2), (x + 2.2, y + 1.4)], FUNG, r=1.6, n=3, ink=0.6, k=3)
            f.stroke([(x, y + 1.6), (x, y + 3.4)], 1.2, "#fff0d8")
        for i in range(6):
            x = 118 + 5.4 * i
            f.stroke([(x, 397.4), (x, 400)], 0.6, "#e8c890")
            f.blob([(x - 1.4, 400), (x + 1.4, 400), (x + 1.0, 404), (x + 0.4, 407)], ["#7c0c10", "#d82820", "#ff7850"], r=1.3, n=3, ink=0.6, k=3)
    hs.fig(70, 370, 158, 432, shelves, shadow=(-1, 4, 0.5))

    def glow(f):
        x, y = 94.0, 392.6
        f.blob([(x - 4, y - 17), (x + 4, y - 17), (x + 5.6, y - 13), (x + 5.6, y - 1), (x + 4.4, y), (x - 4.4, y), (x - 5.6, y - 1), (x - 5.6, y - 13)], ["#1c4410", "#4c8c1c", "#a8d838", "#f0ff9c"], n=4, ink=0.9, k=4, tone=lambda X, Y, d: 1.0 - np.hypot(X - x, (Y - y + 7) * 0.8) / 9.0)
        f.stroke([(x - 4, y - 14), (x - 4.4, y - 4)], 0.9, "#f8ffe0", alpha=0.8)
        f.blob([(x - 4.8, y - 16), (x, y - 20), (x + 4.8, y - 16)], ["#c8b080", "#fff0c8"], n=2, ink=0.8, k=3)
        f.stroke([(x - 4.4, y - 16.4), (x + 4.4, y - 16.4)], 1.0, "#a03028")
    hs.fig(84, 368, 104, 396, glow, em=0.6)

    def store(f):
        """On the floor: a sack of acorns, a barrel, a pumpkin, a ladder's foot."""
        f.blob([(78, 473), (75, 460), (78, 448), (84, 443), (92, 443), (98, 449), (101, 460), (99, 473)], ["#4a2c14", "#8c6030", "#c09858", "#ecd098"], r=8, n=5, k=6)
        for q in ([(82, 446), (80, 458), (82, 470)], [(94, 447), (96, 459), (94, 470)]):
            f.stroke(q, 0.9, "#6a4420", ends=1)
        f.oval((88, 443.4), 7.4, 2.8, ["#2a160c", "#5a3818"], n=2, ink=0.9)
        for a, b in ((83, 442), (87.6, 442.4), (92.4, 441.8), (85.4, 439.4), (90, 439)):
            acorn(f, a, b, 0.8, turn=(a * 53) % 60 - 30)
        f.blob([(84, 456), (92, 456), (92, 464), (84, 464)], ["#f0dcb0", "#fff4d8"], sharp=True, n=2, ink=0.6, line="#8c6030")
        acorn(f, 88, 459, 0.75)
        # the barrel
        f.blob([(107, 473), (104.6, 462), (106.6, 450), (125.4, 450), (127.4, 462), (125, 473)], LOG, n=6, k=5, tone=lambda X, Y, d: 0.62 - 0.0065 * (X - 112) ** 2 * 0.4 - 0.34 * (np.mod(X - 104, 4.6) < 0.8) + 0.18 * (F.noise(X, Y, (2, 9), 5) - 0.5))
        for y in (454, 468):
            f.stroke([(105.6, y), (116, y + 1.4), (126.6, y)], 1.8, "#3c3440")
            f.stroke([(107, y - 0.5), (114, y + 0.6)], 0.6, "#a8a0a4")
        f.oval((116, 450), 9.4, 2.7, HONEY, r=2, n=4, ink=0.9)
        f.stroke([(116, 459), (116, 463.6)], 2.4, "#c88c30")
        f.stroke([(114, 461), (118, 461)], 1.2, "#c88c30")
        # a pumpkin
        for dx, w_ in ((-8.4, 5.4), (8.4, 5.4), (-4.6, 5.8), (4.6, 5.8), (0, 5.6)):
            f.oval((142 + dx, 464), w_, 9.0, ["#8c3408", "#d86814", "#ffa030", "#ffd880"], r=4.6, n=4, ink=0.8, bias=-0.004 * dx)
        f.stroke([(142, 455.4), (143, 451.6), (146, 450)], 2.2, "#4c6420")
    hs.fig(72, 432, 158, 477, store, shadow=(2, 1, 0.45))

    def bedframe(f):
        """The hedgehogs' bed, of twigs with the bark on: posts, a rail, moss for a mattress."""
        for x in (192, 248):
            f.limb([(x, 472), (x + (1 if x > 200 else -1), 446), (x, 428)], 2.7, 2.2, BARK, r=2.2, n=5, bias=0.10)
            f.oval((x, 426), 3.2, 3.2, LOG, r=2.4, n=4, bias=0.08)
        f.blob([(194, 460), (194, 452), (204, 449), (222, 448), (240, 450), (246, 455), (246, 462)], MOSS, r=4, n=4, k=5, bias=0.04)
        f.blob([(196, 453), (197, 446.6), (204, 444.6), (212, 446.6), (213, 452), (205, 454)], WHITE, r=3, n=4, k=5)
        f.blob([(214, 452), (215, 446), (222, 444.4), (229, 446.2), (230, 451.6), (222, 453.4)], WHITE, r=3, n=4, k=5, bias=-0.05)
        f.limb([(192, 463), (220, 464.4), (248, 463)], 2.4, 2.4, BARK, r=2, n=5, bias=0.12)
    hs.fig(186, 420, 256, 476, bedframe, shadow=(-1, 2, 0.45))
    s = hs.s
    w = s.win(192, 448, 250, 474)
    X, Y = s.grid(w)
    d = F.poly(X, Y, curve([(200, 455), (222, 451.6), (244, 454), (248, 460), (247, 470), (222, 472.4), (197, 470.4), (195, 461)], 5, closed=True))
    hs.put(w, rgb8(INK), aa(d - 1))
    hs.put(w, patchwork(X, Y, 194, 452, lambda x: 0.004 * (x - 221) ** 2, 5.4, 12) * (0.70 + 0.55 * F.relief(d, 5, (-0.2, -0.9)))[..., None], aa(d))

    def bits(f):
        # over the bed: a lamp of a walnut's halves, a shelf with a picture of a hedgehog in a bonnet, a posy
        x, y = LAMP2[0] - 4, LAMP2[1] - 4
        f.stroke([(x, 369), (x, y - 9)], 1.2, "#5a4038")
        f.blob([(x - 7, y - 2), (x - 5, y - 8), (x, y - 10.4), (x + 5, y - 8), (x + 7, y - 2)], ["#4a2410", "#8c5424", "#c08a48", "#ecc080"], r=3, n=4, k=5)
        for a in (-3, 0, 3):
            f.stroke([(x + a, y - 9), (x + a * 1.5, y - 3)], 0.7, "#6a3a18")
        f.oval((236, 398), 8.4, 10, GOLD, r=2.4, n=4, ink=1.0)
        f.oval((236, 398), 6.2, 7.8, "#f4e0b8", ink=0.6, line="#6a3414")
        f.oval((236, 401), 4.6, 4.4, SPINE[1:], r=3, n=3, ink=0)
        f.oval((235.4, 401.4), 2.7, 3.0, HOGF[1:], r=2, n=3, ink=0)
        f.blob([(232, 399), (233, 395.6), (236, 394.4), (239, 396), (239.4, 399), (236, 397.4)], "#fff8f0", ink=0.4, line="#8c7468")
        f.oval((235.4, 401.6), 0.6, 0.6, "#20100c", ink=0)
        f.oval((234.2, 400), 0.4, 0.5, "#20100c", ink=0)
        f.oval((236.8, 400), 0.4, 0.5, "#20100c", ink=0)
    hs.fig(196, 364, 250, 414, bits, shadow=(-1, 3, 0.4))

    def bulb(f):
        x, y = LAMP2[0] - 4, LAMP2[1] - 4
        f.oval((x, y + 0.5), 5.0, 3.6, ["#f8a830", "#ffe480", "#fffce0"], n=3, ink=0.8, r=4, lt=(0, -1))
    hs.fig(200, 386, 222, 400, bulb, em=0.35)


# ------------------------------------------------------------------------------------------------- up in the crown --
OWLC = ["#2c1814", "#5c3a28", "#906440", "#c49860", "#f0d49c"]


def owl(f, eyes="open", look=(0.0, 0.0), tilt=0.0, wing=0.0, mouth=0, up=0.0, candle_=True, book=True, puff=0.0, page=0.0):
    """At his door, a book on the sill, a nightcap on: broad, tufted, and he misses nothing. eyes: open, wide, half, shut, or wink."""
    ox, oy = OWL

    def P(x, y):
        return (ox + 2 + x, oy + y - up * (1 if y < 14 else 0))
    # shoulders and breast: rows of feathers with a dark barb
    b = f.blob([P(-15 - puff, 18), P(-16 - puff, 4), P(-11, -6), P(0, -9), P(11, -6), P(16 + puff, 4), P(15 + puff, 18)], OWLC, r=8, n=5, k=7)
    f.blob([P(-8, 18), P(-9, 5), P(0, -2), P(9, 5), P(8, 18)], OWLC[2:] + ["#fff4d4"], r=6, n=4, k=6, ink=0, into=b)
    for j in range(4):
        for i in range(-2 - j % 2, 4):
            x, y = i * 4.4 + (j % 2) * 2.2 - 1.0, 3.4 + j * 4.2
            if abs(x) < 8.6:
                f.stroke([P(x - 1.3, y), P(x, y + 2.0), P(x + 1.3, y)], 0.9, "#7c4c2c", into=b)
    # wings, folded over the sill; one can come up
    for sg in (-1, 1):
        w_ = wing if sg > 0 else 0.0
        q = [P(sg * 12, -3), P(sg * 18, 4 - 6 * w_), P(sg * 19, 13 - 14 * w_), P(sg * (14 - 4 * w_), 21 - 22 * w_), P(sg * (9 - 2 * w_), 18 - 16 * w_), P(sg * 11, 7 - 4 * w_)]
        o = f.blob(q, OWLC, r=5, n=5, k=6, bias=-0.04 if sg > 0 else 0.03)
        for a in (4, 9, 14):
            f.stroke([P(sg * 11, a - 1 - 0.7 * a * w_), P(sg * 14.6, a + 1.8 - 0.7 * a * w_), P(sg * 18.4, a - 0.6 - 0.7 * a * w_)], 0.9, "#4a2c1c", into=o)
    H = At(P(0, -13), tilt, 1.0)
    # ear tufts, head
    for sg in (-1, 1):
        f.blob(H([(sg * 6, -8), (sg * 12, -17), (sg * 17, -21), (sg * 16.4, -12), (sg * 14, -4)]), OWLC, r=3, n=4, k=4, bias=-0.06)
    h = f.blob(H([(-16, 0), (-15, -8), (-8, -13), (0, -14), (8, -13), (15, -8), (16, 0), (13.6, 8), (6, 12.6), (0, 13.6), (-6, 12.6), (-13.6, 8)]), OWLC, r=8, n=5, k=7)
    # the discs: feathers that ray out from each eye
    for sg in (-1, 1):
        cx, cy = H(sg * 6.6, -0.6)
        f.shape(lambda X, Y: np.hypot(X - cx, (Y - cy) * 0.98) - 8.4, (cx - 9, cy - 9, cx + 9, cy + 9), ["#8c5c38", "#d4a870", "#f8dcac", "#fff6dc"], n=4, ink=0.7, line="#4a2818", into=h,
                tone=lambda X, Y, d: 0.62 + 0.16 * np.sin(np.arctan2(Y - cy, X - cx) * 15) + 0.030 * d + 0.02 * (cx - X))
    for sg in (-1, 1):
        x, y = sg * 6.4, -0.8
        k = eyes if eyes != "wink" else ("open" if sg < 0 else "smile")
        if k in ("open", "wide", "half"):
            r = 5.3 if k == "wide" else 4.7
            f.oval(H(x, y), r, r, ["#b84c08", "#f09018", "#ffcc40"], r=4, n=3, ink=1.0, line="#1c0c0c", lt=(0.4, 0.9))
            f.oval(H(x + look[0], y + look[1]), 2.5, 2.7, "#0c0608", ink=0)
            f.oval(H(x + look[0] - 1.2, y + look[1] - 1.4), 1.1, 1.1, "#ffffff", ink=0)
            if k == "half":
                f.blob(H([(x - 5.4, y - 5.4), (x + 5.4, y - 5.4), (x + 5.0, y - 0.6), (x, y + 0.6), (x - 5.0, y - 0.6)]), OWLC[1:], n=3, r=3, k=3, ink=0.7, into=h)
        elif k == "smile":
            f.stroke(H([(x - 4.4, y + 1.4), (x, y - 2.0), (x + 4.4, y + 1.4)]), 1.7, "#2c1414")
        else:
            f.stroke(H([(x - 4.4, y - 0.4), (x, y + 2.0), (x + 4.4, y - 0.4)]), 1.7, "#2c1414")
        f.blob(H([(sg * 1.6, -2.0), (sg * 5, -7.4), (sg * 13.4, -11.6), (sg * 11.6, -7.2), (sg * 5.6, -4.8)]), OWLC[:4], r=2.4, n=3, k=4, ink=0.7, bias=0.0)          # brows, that go up into the tufts
    f.blob(H([(0, 0.6), (2.6, 4.0), (0.6, 9.0 + mouth), (-0.6, 9.0 + mouth), (-2.6, 4.0)]), ["#4a3020", "#a87830", "#f4cc70"], r=2.4, n=3, k=4, ink=0.8)
    # half-moon spectacles would be the badger's: his is a cap, of blue wool, with a star
    f.blob(H([(-10.4, -9.6), (-7, -15.4), (1, -20), (9, -19.4), (15, -14.4), (18.6, -8.4), (15.4, -9.6), (10.6, -12.6), (10.4, -9.6)]), BLUE, r=4, n=5, k=6)
    f.limb(H([(-10.8, -9.4), (0, -13.6), (10.8, -9.4)]), 2.3, 2.3, WHITE, r=2, n=4, ink=0.8)
    f.oval(H(18.8, -7.0), 2.7, 2.7, WHITE, r=2, n=4, ink=0.8)
    f.oval(H(1.0, -16.4), 1.2, 1.2, "#ffe070", ink=0)
    f.oval(H(7.4, -16.0), 0.9, 0.9, "#ffe070", ink=0)
    if book:
        c = P(1, 14.6)
        f.blob([(c[0] - 12, c[1] - 2.4), (c[0] - 11, c[1] - 6.4), (c[0], c[1] - 4.4), (c[0] + 11, c[1] - 6.4), (c[0] + 12, c[1] - 2.4), (c[0] + 11, c[1] + 3.4), (c[0], c[1] + 4.6), (c[0] - 11, c[1] + 3.4)], RED, sharp=True, r=2, n=4)
        for sg in (-1, 1):
            f.blob([(c[0], c[1] - 3.6), (c[0] + sg * 5, c[1] - 5.8), (c[0] + sg * 10.4, c[1] - 5.6), (c[0] + sg * 10.6, c[1] + 1.8), (c[0] + sg * 5, c[1] + 1.4), (c[0], c[1] + 3.2)], CREAM[2:], r=2, n=3, k=3, ink=0.6, line="#8c5c3c", bias=-0.1 * (sg > 0))
            for a in (-3.0, -1.0, 1.0):
                f.stroke([(c[0] + sg * 2.4, c[1] + a - 0.2), (c[0] + sg * 8.8, c[1] + a - 1.0)], 0.6, "#a88468")
        if page:                                                                        # a leaf on its way over
            f.blob([(c[0], c[1] + 3.0), (c[0], c[1] - 3.8), (c[0] + 3.4 * page, c[1] - 9.6), (c[0] + 6.6 * page, c[1] - 10.8), (c[0] + 6.4 * page, c[1] - 3.4), (c[0] + 3.0 * page, c[1] - 1.0)], CREAM[2:] + ["#fffdf4"], r=2, n=3, k=3, ink=0.7, line="#8c5c3c")


SILL = (128.0, 212.4)                                                          # where the owl's candle stands


def robin(f, at=(78.0, 139.0), look=0.0, sing=0.0, puff=0.0, hop=0.0):
    def P(x, y):
        return (at[0] + x, at[1] + y - hop)
    for a in (-1.6, 1.6):
        f.stroke([P(a, -2), P(a - 0.4, 1.4)], 0.9, "#5a2c18")
    f.blob([P(6, -7), P(13, -5.6), P(13.6, -3.6), P(6, -3)], OWLC[:4], r=2, n=3, k=3, ink=0.8)
    f.oval(P(0, -7), 7.2 + puff, 6.8 + puff, OWLC, r=5, n=4)
    f.blob([P(-6.6 - puff, -10), P(-2, -14), P(2, -10), P(1, -4), P(-3, -1.4), P(-6.6 - puff, -4.4)], ["#8c1c08", "#d84414", "#ff7c30", "#ffb468"], r=4, n=4, k=5, ink=0, into=f.last)
    f.oval(P(-1.4, -13.4), 5.2, 4.8, OWLC, r=4, n=4)
    f.blob([P(-6.2, -13), P(-3, -15.4), P(0.2, -12.4), P(-1, -9.4), P(-5.4, -9.6)], ["#d84414", "#ff7c30", "#ffb468"], r=3, n=3, k=4, ink=0)
    x = -3.2 + look
    f.oval(P(x, -14.4), 1.2, 1.3, "#0c0608", ink=0)
    f.oval(P(x - 0.4, -14.9), 0.45, 0.45, "#ffffff", ink=0)
    f.blob([P(-6.2, -14.4), P(-9.6, -13.2 - sing), P(-6.2, -12.6)], "#5c4030", sharp=True, ink=0.5)
    if sing:
        f.blob([P(-6.2, -12.8), P(-9.0, -11.4), P(-6.0, -11.6)], "#5c4030", sharp=True, ink=0.5)
    f.blob([P(1, -9.4), P(6.4, -8), P(7.4, -4.4), P(2, -4)], OWLC[1:], r=2, n=3, k=4, ink=0.7)


def tinysack(f, c, k=1.0, turn=0.0, star=True):
    """The smallest sack Santa has: a mitten's worth of brown cloth, tied with red."""
    P = At(c, turn, k)
    SK = ["#3c2014", "#74482a", "#b07c48", "#dcb074", "#f8dca8"]
    f.blob(P([(-6.6, 5), (-7.6, 0), (-5.6, -4.6), (-1.8, -6.2), (1.8, -6.2), (5.6, -4.6), (7.6, 0), (6.6, 5), (0, 6.4)]), SK, r=4.4 * k, n=5, k=6)
    for q in ([(-3, -4.6), (-4.6, 0), (-3.6, 5)], [(3.4, -4.4), (5, 0)]):
        f.stroke(P(q), 0.8 * k, SK[1], ends=1)
    f.blob(P([(-2.2, -6), (-4.8, -10), (-1.4, -9.4), (0.4, -11), (2, -9.4), (5, -10), (2.2, -6)]), SK, r=2, n=4, k=4, ink=0.9, bias=0.1)
    f.stroke(P([(-3, -6.2), (0, -5.4), (3, -6.2)]), 1.8 * k, "#d42c2c")
    if star:
        f.blob(P([((3.4 if i % 2 == 0 else 1.5) * math.sin(i * math.pi / 5), 0.6 - (3.4 if i % 2 == 0 else 1.5) * math.cos(i * math.pi / 5)) for i in range(10)]), "#ffe070", sharp=True, ink=0)


def scaled(f, c, k, fn, turn=0.0):
    """fn(g) draws round (0, 0) at its own size; it appears round c, k times that."""
    X, Y = f.X, f.Y
    if turn:
        X, Y = F.turned(X, Y, c, turn)
    g = Fig((X - c[0]) / k, (Y - c[1]) / k, light=f.lt, ink=f.ink, w=max(1.0, 0.62 / k))
    fn(g)
    a = g.al[..., None]
    f.rgb[...] = f.rgb * (1 - a) + g.rgb * a
    f.al[...] = np.maximum(f.al, g.al)


def team2(g, beat=0.0):
    """Two of them, in the traces, treading air."""
    for i, (x, y, cols, red, horn, coll) in enumerate(((-84, 4, C.DEER[1], None, 1.0, GREEN), (-122, -2, C.DEER[0], 1, 0.8, RED))):
        s_ = beat if i else -beat
        C.deer(g, (x, y + 3 * s_), k=0.86, cols=cols, head=(-13, -56 + 2 * s_), tilt=6, coll=coll, horn=horn, red=red, legs=(-9 - 3 * s_, 8, 6 + 4 * s_, -7), feet=(-7, -3, -4 - 3 * s_, -8 + 3 * s_))
    g.stroke([(-40, -51), (-64, -34), (-92, -30), (-124, -34)], 1.4, "#8c4420")


NEAR = (268.0, 104.0, 0.56)                                                    # the hem of his coat; his scale
SLZ = 1.30                                                                     # the sleigh's own size to his


def pasted(f, rgb, al, at, k):
    """cast.py's figure comes lit; it is laid into a pose that posed() will light again."""
    v = np.maximum(lit(np.full((1, 1, 3), 0.5, np.float32), at, k)[0, 0] * 2, 0.05)
    a = np.clip(al, 0, 1)[..., None]
    f.rgb[...] = f.rgb * (1 - a) + rgb / v * a
    f.al[...] = np.maximum(f.al, a[..., 0])


def visit(f, at, z, pose, beat, lt_at, k):
    """The whole of it round one place: two of the team in the traces, himself, and the sleigh's near side over his coat."""
    x, y = at
    zz = z * SLZ
    c = (x + 5 * z, y + 28 * zz)
    scaled(f, c, zz, lambda g: (team2(g, beat), C.sleigh(g, 0, 0)))
    pasted(f, *cast.outdoors(f.X, f.Y, pose, (x, y), z), lt_at, k)
    # the sleigh's side again, for his coat goes down behind it
    g = Fig((f.X - c[0]) / zz, (f.Y - c[1]) / zz, light=f.lt, ink=f.ink, w=max(1.0, 0.62 / zz))
    C.sleigh(g, 0, 0)
    edge = F.poly(g.X, g.Y, curve([(-60, -30), (-44, -47), (-31, -43), (-28, -36), (-22, -27.5), (-10, -26), (-4, -32), (4, -38), (14, -40), (26, -42), (44, -48), (60, -40), (60, 20), (-60, 20)], 5, closed=True))
    a = (g.al * (edge < 0))[..., None]
    f.rgb[...] = f.rgb * (1 - a) + g.rgb * a


def farsleigh(f, x, y, k, beat):
    """Very small against the lights: a stroke of red, a lamp, four hearts in front, and a thread of gold behind."""
    for i in range(3):
        a = x - (13 + 7.5 * i) * k
        b = y - 1.5 * k + (0.9 if (i + beat) % 2 else -0.5) * k
        f.blob([(a - 3.4 * k, b - 1.0 * k), (a + 2.6 * k, b - 1.4 * k), (a + 3.0 * k, b + 0.8 * k), (a - 2.6 * k, b + 1.0 * k)], "#3a2018", sharp=True, ink=0)
        f.stroke([(a - 3.0 * k, b - 1 * k), (a - 4.8 * k, b - 3.4 * k)], 1.0 * k, "#3a2018")
        f.stroke([(a - 2 * k, b + 0.8 * k), (a - (3.4 if (i + beat) % 2 else 1.4) * k, b + 3.0 * k)], 0.8 * k, "#3a2018")
        f.stroke([(a + 2.4 * k, b + 0.8 * k), (a + (3.6 if (i + beat) % 2 else 1.6) * k, b + 3.0 * k)], 0.8 * k, "#3a2018")
    f.blob([(x - 5 * k, y - 3 * k), (x + 6 * k, y - 4 * k), (x + 5 * k, y + 1.6 * k), (x - 4 * k, y + 1.6 * k)], "#d02020", sharp=True, ink=0)
    f.stroke([(x - 6.4 * k, y + 2.8 * k), (x + 6 * k, y + 2.8 * k)], 0.9 * k, "#e8b040")
    f.oval((x + 0.4 * k, y - 5.4 * k), 1.9 * k, 2.0 * k, "#e02424", ink=0)
    f.oval((x - 0.4 * k, y - 4.4 * k), 1.1 * k, 1.0 * k, "#fff0dc", ink=0)
    f.oval((x - 6.0 * k, y - 4.4 * k), 1.0 * k, 1.0 * k, "#fff0a0", ink=0)
    for i in range(5):
        f.oval((x + (9 + 4.5 * i) * k, y + 1.6 * k + 1.5 * math.sin(i * 2.1 + beat * 3)), 0.8, 0.8, "#ffe890", ink=0)


# ------------------------------------------------------------------------------------------------------- the clips --
def posed(s, name, win, draw, poses, seqs, hold=None, free=None, lt=(-0.8, -0.35), k=0.5, at=None, cut=None):
    """A clip whose pose is a figure: draw(f, pose); None is nothing there."""
    q = s.small(win)
    at = at or ((q[1].start + q[1].stop) / 2, (q[0].start + q[0].stop) * 0.6)

    kept = {}

    def fn(X, Y, i):
        s.now = at
        if i not in kept:
            if poses[i] is None:
                kept[i] = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
            else:
                f = Fig(X, Y, light=lt)
                draw(f, poses[i])
                rgb, al = f.done()
                if cut is not None:
                    al = al * cut(X, Y)
                kept[i] = lit(rgb, at, k), al
        return kept[i]
    s.made = getattr(s, "made", []) + [(win, fn, len(poses), free)]
    s.clip(name, win, fn, len(poses), seqs, hold, free=free, dither=0.0)


def columns(s, a, b):
    q = np.zeros((s.h, 320), bool)
    q[:, a:b] = True
    return q


def clips_hall(hs):
    s = hs.s
    front = ~hs.front
    hs.nothing = np.zeros((s.h, 320), bool)
    # Mr. Badger: he plays, his foot goes, his head goes with it
    P = [dict(squeeze=-0.8, foot=0.0), dict(squeeze=0.1, foot=2.6), dict(squeeze=1.0, foot=0.0), dict(squeeze=0.1, foot=2.6, eyes="smile", mouth="sing"),
         dict(squeeze=-0.8, eyes="shut"), dict(squeeze=-0.8, look=(1.2, 0.0), turn=1.6, eyes="wide", mouth="sing"), dict(squeeze=-0.8, look=(1.0, 0.3), turn=1.6, eyes="smile"), dict(squeeze=-0.8, eyes="shut", mouth="yawn", tilt=-5, nod=-1.0),
         dict(box=False, eyes="shut", tilt=9, nod=3.0, turn=0.0), dict(box=False, eyes="shut", tilt=9, nod=3.0, turn=0.0, mouth="sing")]
    play = [(0, 260), (1, 240), (2, 420), (1, 240)]
    posed(s, "badger", s.win(98, 604, 164, 712), lambda f, p: badger(f, **p), P,
          dict(play=play * 2, rest=[(0, 1700), (4, 150), (0, 1200)], look=[(0, 100), (5, 1500), (6, 2600), (0, 200)], yawn=[(0, 300), (7, 1500), (4, 700), (0, 300)], sing=play + [(0, 260), (1, 240), (2, 420), (3, 240)] * 4,
               sleep=[(8, 1500), (9, 1300)], wake=[(8, 300), (7, 1700), (4, 300), (6, 1500), (0, 200)]), "play", k=0.42, at=(118, 650), free=columns(s, 0, 161))

    # the hare
    E = ((12, 0.0), (32, 0.9))
    cold = dict(kind="cold", ears=((-4, 0.75), (40, 0.9)), mouth="chatter")
    P = ["chair", dict(**cold), dict(**{**cold, "mouth": "o", "eyes": "shut"}), dict(kind="soup"), dict(kind="soup", spoon=1.0, mouth="o"), dict(kind="soup", eyes="shut", chew=0.6), dict(kind="soup", toes=2.4, eyes="smile"), dict(kind="soup", ears=((20, 0.0), (6, 0.35)), look=(0.4, -0.8)),
         dict(kind="sleep", eyes="shut", tilt=-16, ears=((58, 0.5), (74, 0.6))), dict(kind="sleep", eyes="shut", tilt=-16, mouth="o", ears=((58, 0.5), (74, 0.6))),
         dict(kind="carrot", eyes="wide", mouth="o"), dict(kind="carrot", eyes="smile", mouth="grin"), dict(kind="carrot", eyes="open", chew=0.8), ("stand", 0.0), ("stand", 1.0)]

    def drawh(f, p):
        if p == "chair":
            harechair(f)
        elif p[0] == "stand" if isinstance(p, tuple) else False:
            harechair(f)
            harestand(f, (198, 709), p[1])
        else:
            hare(f, **p)
    posed(s, "hare", s.win(156, 602, 214, 716), drawh, P,
          dict(come=[(0, 20), (13, 500), (14, 130), (13, 130), (14, 130), (13, 130), (14, 130), (13, 600), (1, 100)], cold=[(1, 110), (2, 110)] * 6 + [(1, 700)], eat=[(3, 1500), (4, 700), (5, 900), (3, 900)],
               hear=[(3, 200), (7, 1500), (3, 300)], toes=[(3, 300), (6, 1900), (3, 200)], sleep=[(8, 1700), (9, 1500)], find=[(8, 300), (10, 2200), (11, 2600)], munch=[(12, 260), (11, 340), (12, 260), (11, 900), (12, 260), (11, 340), (12, 260), (11, 2200)]), None, k=0.42, at=(172, 654), free=columns(s, 162, 208))

    # the door, and who is at it
    def drawd(f, p):
        x, y, r = DOOR
        opendoor(f)
        if p == "hare":
            harestand(f, (x + 13, HALL - 9), 0.0, snow=1)
        elif p == "hare2":
            harestand(f, (x + 13, HALL - 9), 1.0, snow=1)

    # two mice, dancing on the cloth among the supper
    mw = s.win(222, 646, 284, 682)
    J = [(0, 0, 0, 0), (2, -5, 3, 6), (0, 5, 0, -6), (3, 6, 2, -4)]                          # hop and lean of each
    PM = [("dance", 0), ("dance", 1), ("dance", 2), ("dance", 3), ("bow", 0), ("squeak", 0), None, ("nut", 1), ("nut", 2), ("nut", 3)]

    def drawm(f, p):
        h1, t1, h2, t2 = J[p[1]]
        e = dict(eyes="smile") if p[0] == "dance" else (dict(eyes="shut", tilt=16) if p[0] == "bow" else dict(eyes="wide", mouth="o"))
        a = {**dict(coat=RED, hat=None, tilt=t1, arms="up" if p[1] % 2 or p[0] == "squeak" else "fold", tail=-1, face=0.8), **e}
        b = {**dict(coat=BLUE, tilt=t2, arms="up" if not p[1] % 2 and p[0] == "dance" or p[0] == "squeak" else "fold", tail=1, face=-0.8), **e}
        if p[0] == "nut":                                                       # and one of them has a chestnut that is nobody's in particular
            x = {1: 246.0, 2: 241.0, 3: 243.5}[p[1]]
            a.update(dict(eyes="wide" if p[1] < 3 else "smile", tilt=(-5, 5, 0)[p[1] - 1], arms="fold", face=-0.9))
            b.update(dict(eyes="open", look=(-0.6, 0), arms="fold", tilt=0))
            t1, h1, t2, h2 = 0, (2, 0, 0)[p[1] - 1], 0, 0
            mouse(f, (x, 679 - h1), k=1.02, **a)
            c = (x - 1.0, 679 - h1 - 9.5)
            f.blob([(c[0] - 5, c[1] + 2.4), (c[0] - 4, c[1] - 2.6), (c[0], c[1] - 5.6), (c[0] + 4, c[1] - 2.6), (c[0] + 5, c[1] + 2.4)], ["#3a120a", "#7c2c12", "#c86434", "#f0a070"], r=3, n=4, k=5)
            f.oval((c[0], c[1] + 2.0), 3.6, 1.2, "#e8c088", ink=0)
        else:
            mouse(f, (243.5 + 0.4 * t1, 679 - h1), k=1.02, **a)
        mouse(f, (272.0 + 0.4 * t2, 679 - h2), k=0.96, **b)
    jig = [(0, 170), (1, 220), (2, 170), (3, 220)]
    posed(s, "mice", mw, drawm, PM, dict(idle=jig * 2, bow=[(0, 300), (4, 900), (0, 400)], rest=[(0, 1900), (4, 500)], door=[(0, 60), (5, 1700), (0, 200)], gone=[(6, 1000)], steal=[(0, 200), (7, 260), (8, 260), (7, 260), (8, 260), (9, 2600), (0, 300)]), "idle", k=0.45, at=(236, 662), free=~hs.nothing, lt=(-0.6, -0.5))
    X, Y = s.grid(mw)
    mice_ = np.zeros((s.h, 320), bool)
    for p in PM:
        if p is None:
            continue
        f = Fig(X, Y)
        drawm(f, p)
        mice_[F.Scene.small(mw)] |= F.Scene.down(f.al) > 0.02

    # the hedgehogs, behind the table
    hw = s.win(200, 604, 280, 680)
    M, L_ = (228.0, 667.0), (259.0, 657.0)
    PH = [((), ()), (("blink",), ("blink",)), (("eat",), ()), None, None, (("look",), ("eat",)), (("door",), ("door",)), (("up",), ("up",)), None, (("side",), ("s1",)), (("side",), ("s2",)), (("blink",), ("s3",))]

    def drawg(f, p):
        a = dict(eyes="open", look=(0.4, 0.3), k=1.14, gown=BLUE)
        b = dict(eyes="open", look=(-0.5, -0.2), bonnet=False, ball=True, apron=False, k=0.80, gown=RED)
        for w_ in p[0]:
            a.update(dict(blink=dict(eyes="shut"), eat=dict(arms="eat", eyes="shut"), look=dict(look=(1.2, 0.5), tilt=6), door=dict(eyes="wide", look=(0.9, -0.6), mouth="o"), up=dict(eyes="smile", mouth="grin", arms="up"), side=dict(look=(1.3, 0.3), eyes="open", mouth="o"))[w_])
        for w_ in p[1]:
            b.update(dict(blink=dict(eyes="shut"), eat=dict(arms="eat", eyes="smile"), up=dict(arms="up", eyes="smile", mouth="grin"), door=dict(eyes="wide", look=(0.8, -0.6), mouth="o"), s1=dict(at=(253.0, 657.0), tilt=-10, arms="up", eyes="smile"), s2=dict(at=(265.0, 657.0), tilt=12, arms="up", eyes="wide", mouth="grin"),
                          s3=dict(at=(262.0, 657.0), tilt=-5, arms="up", eyes="smile", mouth="grin"))[w_])
        hedgehog(f, M, **a)
        hedgehog(f, b.pop("at", L_), **b)
    fr = front & columns(s, 208, 277) & ~mice_
    posed(s, "hogs", hw, drawg, PH, dict(idle=[(0, 1900), (1, 150), (0, 1300)], eat=[(0, 100), (2, 1300), (0, 300)], both=[(0, 100), (5, 1500), (0, 200)], door=[(0, 100), (6, 2300), (0, 200)], cheer=[(0, 100), (7, 1500), (0, 200)], gone=[(8, 1000)], slide=[(0, 200), (9, 900), (10, 1100), (11, 900), (9, 500), (10, 1000), (11, 700), (7, 1200), (0, 200)]), "idle", k=0.45, at=(236, 660), free=fr, lt=(-0.6, -0.5))

    # the mole, who mostly sleeps, and smells everything first
    PO = [dict(), dict(drop=0.8, mouth="o"), dict(nose=1.6, tilt=5), dict(nose=-1.6, tilt=-4), dict(eyes="open", tilt=-5, nose=-0.6), dict(tilt=12, drop=2.4), dict(feel=-3.0, nose=-1.4, tilt=-6, mouth="o"), dict(feel=3.4, nose=1.6, tilt=7, mouth="o"), dict(specs="on", tilt=0)]
    posed(s, "mole", s.win(272, 618, 308, 680), lambda f, p: mole(f, (292, 668), k=0.92, **p), PO,
          dict(doze=[(0, 1500), (1, 1300)], sniff=[(0, 60), (6, 260), (7, 260), (6, 260), (7, 260), (0, 200), (8, 1900), (0, 300)], sleep=[(5, 4000)], hunt=[(0, 200)] + [(6, 420), (7, 420)] * 5 + [(0, 700), (8, 3400), (0, 300)]), "doze", k=0.45, at=(276, 660), free=front & columns(s, 277, 308) & ~mice_, lt=(-0.7, -0.4))

    x, y, r = DOOR
    dw = s.win(x - r - 1, y - r - 1, x + r + 1, HALL + 3)
    dm = np.zeros((s.h, 320), bool)
    for win, draw, poses, at_ in ((hw, drawg, PH, None), (s.win(272, 618, 308, 680), lambda f, p: mole(f, (292, 668), k=0.92, **p), PO, None)):
        X, Y = s.grid(win)
        for p in poses:
            if p is not None:
                f = Fig(X, Y)
                draw(f, p)
                dm[F.Scene.small(win)] |= F.Scene.down(f.al) > 0.02
    posed(s, "door", dw, drawd, [None, "hare", "hare2", "open"], dict(open=[(3, 500), (1, 1500), (2, 160), (1, 160), (2, 160), (1, 900), (3, 700), (0, 200)]), None, k=0.35, at=(250, 640), free=front & ~dm & ~mice_, lt=(-0.6, -0.5), cut=lambda X, Y: 1.0 * (Y < 636))

    # the stockings go up, small and great
    HUNG = [(92, 547.6, 0.98, 1, dict(cols=TWEED, stripe=None, sg=1)), (106, 551.6, 0.70, 2, dict(cols=["#241c30", "#4a4058", "#7c7088", "#b8acbc"], patch=True, sg=1)), (118, 553.2, 0.74, 1, dict(cols=BLUE, stripe="#fff0dc", sg=1)), (128.4, 553.4, 0.50, 1, dict(cols=GOLD, sg=1)),
            (137, 552.8, 0.72, 2, dict(cols=RED, stripe="#fff0dc", sg=1)), (146.6, 550.8, 0.36, 2, dict(cols=GREEN, sg=1)), (152.0, 549.4, 0.34, 2, dict(cols=RED, sg=1)), (156.6, 548.0, 0.25, 2, dict(cols=BLUE, sg=1))]

    def gifts(i):
        def book(f, P, k):
            f.shape(lambda X, Y: F.box(X, Y, P(-3.4, 0)[0], P(0, -8)[1], P(3.2, 0)[0], P(0, 4)[1], 0.5), (P(-4, 0)[0], P(0, -9)[1], P(4, 0)[0], P(0, 5)[1]), RED, r=2, n=4, ink=0.8)
            f.stroke(P([(-1.8, -6), (1.6, -6)]), 0.9, "#ffd860")

        def trowel(f, P, k):
            f.blob(P([(-2.6, 3), (-3.4, -5), (0, -11), (3.4, -5), (2.6, 3)]), IRON, r=2, n=4, k=4, ink=0.8, bias=0.2)

        def wool(f, P, k):
            f.oval(P(0, -1.6), 5.2 * k, 5.0 * k, ["#8c2050", "#d85088", "#ffa0c0"], r=3, n=3, ink=0.8)
            f.stroke(P([(-4, -3), (0, -0.6), (4, -3)]), 0.8, "#ffc8dc")
            f.stroke(P([(2, 2), (7, -11)]), 1.0, "#e8d0a0")

        def horn_(f, P, k):
            f.stroke(P([(-4, 3), (-3.4, -6), (1.4, -9.6), (4.4, -5.6)]), 4.0 * k, INK)
            f.stroke(P([(-4, 3), (-3.4, -6), (1.4, -9.6), (4.4, -5.6)]), 2.6 * k, "#fff4ec")
            for a in ((-4.6, -0.6), (-3.6, -5.6), (0.4, -9.4)):
                f.stroke(P([(a[0] - 0.8, a[1] + 0.8), (a[0] + 1.0, a[1] - 0.6)]), 1.8 * k, "#e02828")

        def root(f, P, k):
            carrot(f, P(1.0, 6), P(-2.2, -10), 0.95)

        def box_(f, P, k):
            f.shape(lambda X, Y: F.box(X, Y, P(-3.6, 0)[0], P(0, -6)[1], P(3.6, 0)[0], P(0, 3)[1], 0.4), (P(-4, 0)[0], P(0, -7)[1], P(4, 0)[0], P(0, 4)[1]), GOLD, r=2, n=3, ink=0.7)
            f.stroke(P([(0, -6), (0, 3)]), 0.9, "#c02028")
        return [book, trowel, wool, horn_, root, box_, box_, box_][i]

    def draws(f, st):
        for i, (x_, y_, k_, stage, q) in enumerate(HUNG):
            if st >= stage:
                stocking(f, x_, y_, k_, seed=i, full=st == 3, gift=gifts(i), **q)
    posed(s, "stockings", s.win(82, 532, 164, 582), draws, [None, 1, 2, 3], dict(some=[(1, 1000)], hung=[(2, 1000)], full=[(3, 1000)]), None, k=0.35, at=(118, 600), lt=(-0.7, 0.2))

    # the smallest one of all
    PT = [None, dict(eyes="open", look=(-0.4, -0.7)), dict(eyes="wide", look=(-0.3, -0.8), mouth="o", arms="up"), dict(eyes="smile", hold=1), dict(eyes="shut", hold=1), ("peep",)]

    def drawt(f, p):
        if p == ("peep",):
            mouse(f, (139, 606), k=0.86, coat=BLUE, tail=0, eyes="wide")
            f.al[f.Y > 599.6] = 0
            return
        q = dict(p)
        if q.pop("hold", None):
            q["hold"] = lambda ff, P: C.gift(ff, P(-2.6, 0)[0], P(0, -8.6)[1], P(2.8, 0)[0], P(0, -3.4)[1], GOLD, RED, dep=1.2, bow=False)
        mouse(f, (139, 600.4), k=0.86, coat=BLUE, tail=0, **q)
    posed(s, "tiny", s.win(126, 576, 153, 604), drawt, PT, dict(peep=[(5, 1700), (1, 1300), (5, 900)], see=[(1, 500), (2, 2400), (1, 700)], have=[(3, 1900), (4, 200), (3, 1500), (4, 900)]), None, k=0.35, at=(120, 612), lt=(-0.7, 0.1))


def opendoor(f):
    """The night at the door: blue snow, a lane between firs, the door leaning back on its hinges."""
    x, y, r = DOOR
    o = f.shape(lambda X, Y: np.maximum(np.hypot(X - x, Y - y) - r, Y - HALL - 1.6), (x - r, y - r, x + r, HALL + 2), ["#0c1844", "#16306c", "#2c549c", "#5c8cc8"], n=5, ink=0.8, tone=lambda X, Y, d: (Y - y + r) / (1.7 * r))
    for a, b, h in ((x - 24, y + 14, 40), (x + 18, y + 12, 46), (x + 6, y + 8, 20), (x - 10, y + 9, 22)):
        for k in range(5):
            q = k / 5.0
            f.blob([(a, b - h * q - h * 0.3), (a + h * 0.24 * (1 - q), b - h * q + 2), (a, b - h * q), (a - h * 0.24 * (1 - q), b - h * q + 2)], ["#0c2048", "#183868"], sharp=True, n=2, ink=0, into=o)
            f.stroke([(a - h * 0.16 * (1 - q), b - h * q - 1.4), (a, b - h * q - h * 0.2)], 1.2, "#a8c8f0", into=o)
    f.blob([(x - r - 4, y + 14), (x - 16, y + 9), (x, y + 13), (x + 16, y + 9), (x + r + 4, y + 13), (x + r + 4, HALL + 4), (x - r - 4, HALL + 4)], NIGHTSNOW, n=4, k=5, ink=0, into=o, tone=lambda X, Y, d: 0.95 - (Y - y - 10) / 46.0)
    for a, b in ((-20, -18), (-8, -26), (6, -20), (14, -8), (-14, -4), (2, -6), (22, -2), (-25, 2), (-2, -14)):
        f.oval((x + a, y + b), 1.0, 1.0, "#f4faff", ink=0, into=o)
    # the leaf, seen on its edge
    f.blob([(x + r - 5, y - 13), (x + r + 1, y - 10), (x + r + 1.4, y + 14), (x + r - 5, y + 20), (x + r - 9, y + 4)], WOODIN, r=3, n=5, k=4, into=o, bias=0.1)


def harestand(f, at, shake=0.0, snow=1):
    """On his hind feet, white over: just in from the wood."""
    j = 1.4 if shake else 0.0

    def P(x, y):
        return (at[0] + x + (j if y < -39 else 0), at[1] + y)
    Q = lambda q: [P(*p) for p in q]                                                       # noqa: E731
    f.blob(Q(furry([(9, -12), (14, -14), (16, -9), (12, -5.6)], 1.4, 2.8, 5)), CREAM, sharp=True, r=3, n=4)
    for dx, b in ((5, -0.18), (-3, 0.04)):
        f.blob(Q([(dx + 6, -3), (dx - 2, -6), (dx - 12, -3.6), (dx - 14, 0), (dx + 4, 1)]), HAREC, r=3, n=4, k=5, bias=b)
    b = f.blob(Q(furry([(-6, -38), (-9, -28), (-8, -14), (-5, -4), (6, -3), (11, -10), (10, -24), (5, -36), (0, -40)], 1.4, 3.6, 7)), HAREC, sharp=True, r=8, n=5)
    f.blob(Q(furry([(-5, -36), (-8.6, -27), (-7, -14), (-1, -12), (0, -24), (-1, -34)], 1.8, 3.4, 5)), CREAM, sharp=True, r=4, n=4, ink=0, into=b)
    f.blob(Q(furry([(-4, -16), (3, -20), (10, -15), (10, -6), (2, -3), (-4, -7)], 1.0, 3.6, 6, lambda x, y: x > 4)), HAREC, sharp=True, r=6, n=5, ink=0.8, bias=0.05)
    f.limb(Q([(0, -33), (3, -26), (-7, -25.6)]), 3.2, 2.4, HAREC, r=2.6, n=4, bias=0.05)
    f.limb(Q([(-5, -31), (-9, -28), (-2, -28.4)]), 2.8, 2.2, HAREC, r=2.6, n=4)
    if snow:
        f.blob(Q([(-1, -40), (5, -38.6), (9.6, -30), (8, -30), (4, -34), (-1, -36.4)]), SNOW, r=2, n=3, ink=0.5, line="#5a6c98", k=4)
        for a, c in ((-14, -20), (13, -30), (-12, -46), (15, -44)) if shake else ():
            f.oval(P(a, c), 1.3, 1.2, "#ffffff", ink=0)
    e = ((20, 0.5), (46, 0.7)) if not shake else ((-14, 0.6), (30, 0.95))
    hare_head(f, P(-1, -46), 0.94, 5 if shake else 0, "shut" if shake else "open", (0, 0), "chatter", e, snow=snow)


def fox_draw(fn):
    return lambda f, i: fn(f, i)


def clips_trunk(hs):
    s = hs.s
    PS = [("eve", {}, 0.0), ("eve", {}, 1.0), ("eve", dict(eyes="shut"), 0.5), ("eve", dict(page=0.4), 0.5), ("eve", dict(eyes="open", look=(1.4, 0.2)), 0.0), (0.0, 0.0), (1.0, 0.8), "up"]

    def draw(f, p):
        if p[0] == "eve":
            reader(f, **p[1])
            brusher(f, p[2], eyes="shut" if p[2] == 0.5 else "open")
        elif p == "up":
            sleeper1(f, 0.0, eyes="open", up=5.0)
            sleeper2(f, 0.0, 0.8)
        else:
            sleeper1(f, p[0])
            sleeper2(f, 1.0 - p[0], p[1])
    posed(s, "squirrels", s.win(82, 268, 160, 370), draw, PS, dict(eve=[(0, 420), (1, 420)] * 3 + [(0, 900), (2, 180)], page=[(0, 420), (3, 300), (0, 420), (1, 420), (0, 1200), (4, 1500), (0, 300)], sleep=[(5, 1700), (6, 1500)], up=[(5, 60), (7, 2600), (5, 300)]), "eve", k=0.45, at=(142, 306), lt=(0.5, -0.7))

    # the hedgehogs in bed: two noses over the quilt
    def drawb(f, p):
        b, e = p
        for x, y, k, bon, ball in ((205, 460, 0.62, True, False), (223, 459, 0.50, False, True)):
            rng = np.random.default_rng(3)
            for i in range(13):
                a = -math.pi * 1.05 + math.pi * 1.1 * i / 12.0
                f.blob([(x + 9 * k * 1.5 * math.cos(a - 0.12), y - 7 + 9 * k * 1.5 * math.sin(a - 0.12)), (x + 9 * k * 1.5 * math.cos(a + 0.12), y - 7 + 9 * k * 1.5 * math.sin(a + 0.12)), (x + 17 * k * 1.3 * math.cos(a), y - 7 + 17 * k * 1.3 * math.sin(a))], [SPINE[2], SPINE[3]], sharp=True, n=0, ink=0.6, tone=lambda X, Y, d: 0.5 + 0 * X)
            del rng
            hedgehog_face(f, (x, y - 7), k * 1.15, e, bon)
            if ball:
                C.bauble(f, (x + 7, y - 19), 3.4, RED, lt=(-0.3, -0.6))
        X, Y = f.X, f.Y
        top = 455.5 - 1.6 * b - 3.5 * np.exp(-((X - 206) / 11.0) ** 2) - 3.0 * np.exp(-((X - 224) / 9.0) ** 2)
        d = np.maximum(np.maximum(top - Y, 0.0) * 1.0, np.maximum(194.6 - X, X - 247.4))
        d = np.where((Y > top) & (Y < 471.4) & (X > 195) & (X < 247), -np.minimum(np.minimum(Y - top, 471.4 - Y), np.minimum(X - 194.6, 247.4 - X)), np.maximum(d, Y - 471.4))
        sl = (slice(None), slice(None))
        f.lay(sl, rgb8(INK), aa(d - 1.0))
        f.lay(sl, patchwork(X, Y, 194, 452, lambda x: -2.0 * b * np.exp(-((x - 215) / 16.0) ** 2), 5.4, 12) * (0.70 + 0.5 * F.relief(d, 5, (-0.2, -0.9)))[..., None], aa(d))
        f.stroke([(196, 457.4 - b), (206, 453.4 - 1.6 * b), (215, 456 - b), (224, 453.6 - 1.6 * b), (234, 456.4 - b), (247, 456.4)], 2.6, "#fff0dc")
    # and the mice in their matchboxes
    def drawk(f, p):
        for i, (coat, cap) in enumerate(((GOLD, None), (GREEN, RED))):
            y = 351 - 13.6 * i
            H = At((202.5, y - 12.4 - 0.5 * ((p + i) % 2)), -14, 0.80)
            for sg in (-1, 1):
                f.oval(H(sg * 6.0, -4.6), 4.0 * 0.8, 4.2 * 0.8, MOUSEC, r=2.6, n=4, ink=0.8)
                f.oval(H(sg * 5.9, -4.3), 2.4 * 0.8, 2.6 * 0.8, "#f0a890", ink=0)
            h = f.blob(H([(-6, -2.4), (-3.6, -5.8), (0, -6.6), (3.6, -5.8), (6, -2.4), (5.4, 2), (2.6, 4.6), (0, 5.4), (-2.6, 4.6), (-5.4, 2)]), MOUSEC, r=3.4, n=4, k=6, ink=0.8, bias=0.08)
            del h
            for sg in (-1, 1):
                eye(f, H, sg * 2.6, -0.8, 1.7, (0, 0), "shut", k=0.8)
            f.oval(H(0, 1.9), 0.9, 0.8, "#e07080", ink=0.4)
            if cap:
                f.blob(H([(-5.4, -4.4), (-3, -9.4), (3, -11), (9, -8), (7, -6.6), (4.4, -7.0), (5.4, -4.4)]), cap, r=2.4, n=4, k=4, ink=0.8)
            f.blob([(206, y - 8.6), (207, y - 12.0 - 0.6 * ((p + i) % 2)), (214, y - 12.6 - 0.8 * ((p + i) % 2)), (221.4, y - 10.6), (221.4, y - 6.4), (206, y - 6.4)], (RED, BLUE)[i], r=3, n=4, k=4, ink=0.8)
            f.stroke([(206.8, y - 8.6), (207.6, y - 11.6)], 1.6, "#fff0dc")
    def drawn(f, p):
        if p[0] is not None:
            drawk(f, p[0])
        if p[1] is not None:
            drawb(f, p[1])
    posed(s, "beds", s.win(188, 314, 250, 474), drawn, [None, (0, (0.0, "smile")), (0, (0.0, "shut")), (1, (1.0, "shut"))], dict(sleep=[(2, 1600), (3, 1500)], tuck=[(1, 2200), (2, 400)]), None, k=0.45, at=(206, 440), lt=(-0.4, -0.8))

    def fox(f, i):
        x, y = 316.0 - 5.0 * i, 449.0 + 1.4 * math.sin(i * 0.9)
        st = (1.4, -1.4)[i % 2]
        f.blob([(x + 5, y - 6), (x + 11, y - 9), (x + 15.4, y - 7), (x + 11, y - 4.6), (x + 5, y - 4)], SQ, r=2.4, n=4, k=4, ink=0.8)
        f.oval((x + 15, y - 7), 1.7, 1.3, "#fff4e4", ink=0)
        for a, b in ((-3.4, st), (-1.6, -st), (3.6, -st), (5.2, st)):
            f.stroke([(x + a, y - 4), (x + a + b, y + 0.6)], 1.6, "#3a1810")
        f.blob([(x - 5, y - 7), (x, y - 8), (x + 6, y - 7), (x + 6, y - 3.4), (x - 4, y - 3)], SQ, r=2.6, n=4, k=4, ink=0.8)
        f.blob([(x - 4, y - 8.4), (x - 3.6, y - 12.4), (x - 5.4, y - 10.8), (x - 7.2, y - 12.8), (x - 7.8, y - 9.4), (x - 12.0, y - 6.8), (x - 7, y - 5.4)], SQ, r=2, n=4, k=3, ink=0.8)
        f.oval((x - 9.4, y - 6.4), 1.8, 0.9, "#fff4e4", ink=0)
        f.oval((x - 7.4, y - 8.4), 0.6, 0.7, "#180808", ink=0)
        f.oval((x - 12, y - 6.8), 0.7, 0.6, "#180808", ink=0)
        f.stroke([(x - 10.6, y - 5.8), (x - 10.6, y - 4.4)], 0.6, "#2a1410")
        f.oval((x - 10.6, y - 2.6), 5.4, 4.6, "#ffb848", ink=0, alpha=0.28)
        f.oval((x - 10.6, y - 2.6), 1.8, 2.1, ["#f09020", "#ffe890"], r=1.6, n=2, ink=0.6)
    fo = np.zeros((s.h, 320), bool)
    fo[:, 270:] = True
    posed(s, "fox", s.win(268, 430, 320, 456), fox_draw(fox), [None] + list(range(9)), dict(walk=[(0, 60)] + [(i, 260) for i in range(1, 10)] + [(0, 200)], stop=[(0, 60), (1, 260), (2, 260), (3, 260), (4, 260), (5, 2600), (6, 260), (7, 260), (8, 260), (9, 260), (0, 200)]), None, k=0.6, at=(300, 440), free=hs.wood & fo & ~hs.firs, lt=(-0.7, -0.6))

    # the woodpecker says the hour
    def drawc(f, p):
        x, y = 197.0, 268.0
        X_ = x - 2 - 7.0 * p
        f.stroke([(x, y - 8.4), (X_ + 2, y - 8.8)], 4.4, INK)
        f.stroke([(x, y - 8.4), (X_ + 2, y - 8.8)], 3.0, "#241c28")
        f.oval((X_, y - 9.4), 3.6, 3.3, BBLACK, r=2.4, n=3, ink=0.8)
        f.blob([(X_ - 1.8, y - 11.4), (X_ + 1.6, y - 13.8), (X_ + 5.0, y - 12.0), (X_ + 2.6, y - 10.6)], RED, r=2, n=3, k=3, ink=0.7)
        f.oval((X_ - 1.0, y - 8.6), 1.7, 1.3, "#fff4e4", ink=0)
        f.oval((X_ - 1.4, y - 9.8), 0.8, 0.9, "#0c0608", ink=0.3, line="#fff4e4")
        f.blob([(X_ - 3.0, y - 10.0), (X_ - 8.6, y - 8.8), (X_ - 3.0, y - 8.2)], GOLD, sharp=True, n=3, ink=0.6)
    posed(s, "clock", s.win(176, 252, 204, 266), drawc, [None, 0.0, 1.0], dict(strike=[(1, 160), (2, 260), (1, 160)] * 4 + [(0, 200)]), None, k=0.45, at=(180, 296), lt=(-0.7, -0.5), free=columns(s, 183, 206))

    # the little sack comes down the stair, a step at a time
    steps_ = [(round(x - (6 if y == 261 else 0)), round((y - 9.5) / 1.2) * 1.2) for x, y, _ in STAIR][::-1]
    PK = [None] + steps_[1:17]
    PK += [(212, 168), (196, 187), (LAND[0], LAND[1] - 5), (229, 148.6)]                                                  # and before that along the bough, to the owl's door

    def drawk2(f, c):
        if c not in steps_:
            tinysack(f, c, 0.8, turn=-28 if c[1] > 145 else 4)
            return
        x, y = c
        f.oval((x, y + 11.0), 9.0, 2.7, ["#8c6018", "#f0c040", "#fff0a0"], r=2, n=3, ink=0)
        tinysack(f, c, 0.92, turn=-6)
        for a, b, r in ((-12, -6, 1.0), (11, -9, 1.0), (-9, 7, 0.8), (13, 4, 0.8), (-5, -14, 0.8), (7, -17, 1.0), (-14, 2, 0.7)):
            f.oval((x + a, y + b), r, r, "#ffe880", ink=0)
    n = len(PK) - 4
    down = [(i, 580) for i in range(1, n)]
    sw = s.win(140, 126, 250, 600)
    hs.late = np.zeros((s.h, 320), bool)                                           # where others move, its light does not go
    for win, fn, m, free in s.made:
        q = F.Scene.small(win)
        gx, gy = s.grid(win)
        for i in range(m):
            a = F.Scene.down(fn(gx, gy, i)[1]) > 0.3
            hs.late[q] |= a if free is None else a & free[q]
    def lantern_(X, Y, i):
        s.now = "asis"
        if PK[i] is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        c = PK[i]
        f = Fig(X, Y, light=(-0.6, -0.7))
        drawk2(f, c)
        al = f.al * ((X > 181) | (Y > 222))
        return np.clip(f.rgb * (np.array([1.12, 0.92, 0.55], np.float32) if c in steps_ else np.array([0.98, 0.92, 0.80], np.float32)), 0, 1), al
    s.clip("sack", sw, lantern_, len(PK),  dict(there=[(n + 2, 500)], slide=[(n + 2, 500), (n + 3, 260), (n, 220), (n + 1, 260), (0, 60)], down=[(0, 30)] + down[:-1] + [(n - 1, 4200), (0, 100)]), None, dither=0.0, free=~hs.late)


def hedgehog_face(f, c, k, eyes, bonnet):
    H = At(c, 0, k)
    h = f.blob(H([(-9.6, -5), (-6, -10.4), (0, -11.8), (6, -10.4), (9.6, -5), (9.6, 2), (6.6, 7.4), (0, 10), (-6.6, 7.4), (-9.6, 2)]), HOGF, r=6 * k, n=4, k=7, bias=0.05)
    for sg in (-1, 1):
        f.tint(H(sg * 6.4, 3.4), 3.0 * k, 2.4 * k, "#f06048", 0.62, into=h)
        eye(f, H, sg * 4.0, -1.0, 2.6, (0, 0), eyes, k=k)
    f.oval(H(0, 3.0), 2.2 * k, 1.8 * k, BBLACK, r=1.4 * k, n=3, ink=0.5)
    if bonnet:
        f.blob(H([(-10.6, -6.6), (-11, -12), (-6, -17.4), (0, -19), (6, -17.4), (11, -12), (10.6, -6.6), (5, -9.4), (0, -10.4), (-5, -9.4)]), WHITE, r=5 * k, n=4, k=6)
        f.stroke(H([(-10.4, -8.4), (-5, -11.2), (0, -12.2), (5, -11.2), (10.4, -8.4)]), 1.9 * k, "#5a94d8")


def clips_crown(hs):
    s = hs.s
    PO = [dict(look=(0.0, 1.6), eyes="half"), dict(eyes="shut"), dict(look=(1.4, -1.0)), dict(look=(-1.5, -0.4), tilt=-4), dict(eyes="wide", look=(1.6, -1.4), tilt=5), dict(eyes="wink", look=(1.4, -0.8), tilt=5), dict(eyes="shut", wing=0.0, puff=1.0, mouth=1.4),
          dict(eyes="open", look=(1.4, 1.6), wing=1.0, tilt=4), dict(look=(0.4, 1.8), book=False, sack=True), dict(look=(0.8, 1.6), eyes="half", page=1.0), dict(look=(-0.8, 1.6), eyes="half", page=-1.0)]

    def draw(f, p):
        q = dict(p)
        sk = q.pop("sack", False)
        owl(f, **q)
        if sk:
            tinysack(f, (OWL[0] + 3, OWL[1] + 10), 0.95)
        candle(f, SILL[0], SILL[1], 8.5)
    ow = s.win(122, 158, 180, 220)
    posed(s, "owl", ow, draw, PO, dict(read=[(0, 2300), (1, 170), (0, 1700), (9, 260), (10, 260), (0, 1900), (1, 170), (0, 700), (6, 1300), (0, 700)], around=[(2, 1500), (1, 150), (2, 900), (3, 1600), (1, 150), (0, 900)], see=[(4, 2600)], wink=[(4, 500), (5, 1700), (4, 500)], take=[(4, 200), (7, 900), (8, 3200), (2, 900)]), "read",
          k=0.18, at=(150, 100), lt=(-0.6, -0.1), cut=lambda X, Y: 1.0 * (F.poly(X, Y, curve([(OWL[0] - 23, OWL[1] + 6), (OWL[0] - 21, OWL[1] - 12), (OWL[0] - 12, OWL[1] - 25), (OWL[0] + 2, OWL[1] - 38), (OWL[0] + 18, OWL[1] - 36), (OWL[0] + 26, OWL[1] - 18), (OWL[0] + 28, OWL[1] + 20), (OWL[0], OWL[1] + 24), (OWL[0] - 28, OWL[1] + 20)], 6, closed=True)) < 0))

    # with him in one clip, for it is made with the first picture: a star that falls, once, high over his bough
    def drawr(f, p):
        robin(f, **{k: v for k, v in p.items() if k != "star"})
        if "star" not in p:
            return
        a, b = p["star"]
        q = [(60 - 44 * u, 6 + 25 * u ** 1.15) for u in np.linspace(max(a, 0.0), min(b, 1.0), 7)]
        for k, (w_, c_) in enumerate(((0.8, "#7090d8"), (1.1, "#c0dcff"), (1.5, "#ffffff"))):
            f.stroke(q[2 * k:], w_, c_, ends=1 if k < 2 else 0)
        if b < 1:
            f.oval(q[-1], 1.4, 1.4, "#ffffff", ink=0)
    sits = [(0, 1900), (1, 700), (0, 900), (3, 1300), (0, 700)]
    posed(s, "robin", s.win(8, 2, 98, 144), drawr, [dict(), dict(look=1.6), dict(sing=1.4), dict(puff=0.9), dict(hop=2.4), None] + [dict(star=q) for q in ((-0.1, 0.2), (0.05, 0.5), (0.35, 0.8), (0.65, 1.0))],
          dict(first=sits + [(4, 110), (0, 1400)] + sits + [(0, 900), (6, 110), (7, 110), (8, 110), (9, 140), (0, 300), (1, 1500), (0, 900), (3, 1700)] + sits + [(4, 110), (0, 900)] + sits, sit=sits, sing=[(0, 200), (2, 160), (0, 120), (2, 160), (0, 120), (2, 420), (0, 260), (2, 160), (0, 120), (2, 500), (0, 300)], away=[(4, 120), (5, 1000)], gone=[(5, 1000)]), "first", k=0.45, at=(80, 100), lt=(-0.6, -0.7))

    # the sleigh: very small and far, then here
    nx, ny, nk = NEAR
    PZ = [None]
    path = curve([(318, 26), (268, 44), (214, 34), (160, 50), (108, 40), (56, 56), (6, 40)], 3)[1:-1]
    for i, (x, y) in enumerate(path):
        PZ.append(("far", round(x), round(y / 1.2) * 1.2, 0.70, i % 2))
    nf = len(PZ)
    who = cast.SANTA
    hush = {q: v for q, v in who["lowered"].items() if q != "sack"}

    def face(**q):
        return {**hush, "face": {**hush["face"], **q}}
    PZ += [("far", 296, 60, 1.25, 0), ("near", face(eyes="us"), 0.4, 6), ("near", face(eyes="you", brow=0.4), 0.4, 2), ("near", face(eyes="you", brow=0.4), 0.4, 3), ("near", face(eyes="wink"), 0.4, 3), ("near", face(eyes="us"), 0.4, 3)]

    if GLIDE:
        PZ += [("glide", 80, -17), ("glide", 34, -8), ("glide", 8, -2)]
    still, here = PZ[nf + 5], {}

    def drawz(f, p):
        lt_at, lk = (200, 100), 0.35
        if p[0] == "glide":
            if not here:
                g = Fig(f.X, f.Y, light=f.light) if hasattr(f, "light") else Fig(f.X, f.Y, light=(-0.4, -0.8))
                drawz(g, still)
                here.update(rgb=g.rgb, al=g.al)
            dx, dy = p[1] * SS, p[2] * SS
            for a, b in ((f.rgb, here["rgb"]), (f.al, here["al"])):
                a[...] = 0
                h, w = b.shape[:2]
                a[max(0, dy):h + min(0, dy), dx:] = b[max(0, -dy):h - max(0, dy), :w - dx]
            return
        if p[0] == "far":
            farsleigh(f, p[1], p[2], p[3], p[4])
        elif p[0] == "mid":
            visit(f, p[1], p[2], "fly1", p[3], lt_at, lk)
        else:
            i = p[3]
            visit(f, (nx, ny), nk, p[1], p[2], lt_at, lk)
            hand = (nx - 30.0 * nk / 0.56, ny + 8.0 * nk / 0.56)
            if i in (2, 6):
                land = (hand[0], hand[1] + (9 if i == 6 else 16))
                f.stroke([hand, (land[0], land[1] - 6)], 0.9, "#ffe8a0")
                tinysack(f, land, 0.8)
    a, w0, e, h_, g_, o0 = range(nf, nf + 6)
    glide = [(nf + 6, 160), (nf + 7, 170), (nf + 8, 220)]
    away = np.ones((s.h, 320), bool)
    away[int(131 / 1.2):, 226:250] = False                                       # there the sack will lie
    posed(s, "sleigh", s.win(0, 12, 320, 156), drawz, PZ,
          dict(cross=[(0, 60)] + [(i, 330) for i in range(1, nf)] + [(0, 100)], come=[(0, 60)] + (glide if GLIDE else [(a, 500)]) + [(w0, 700)], wait=[(w0, 900)], lower=[(w0, 1300), (e, 1300)], hush=[(h_, 1500), (g_, 3000), (h_, 500)], hold=[(h_, 200)], bye=[(o0, 1700)], leave=[(o0, 200)] + (glide[::-1] if GLIDE else [(a, 500)]) + [(0, 100)]), None, k=0.35, at=(200, 100), lt=(-0.4, -0.8), free=away)


LAND = (238.0, 145.0)
GLIDE = True                                      # he glides in and out: the same picture, slid by whole pixels


# -------------------------------------------------------------------------------------------- colours that move --
FLAME = C.FLAME


def runs(hs):
    s = hs.s

    def tagged(tag, fn):
        def g(X, Y, k):
            s.now = tag
            return fn(X, Y, k)
        return g
    NF = 16
    fx, fy = FIRE[0], 680.0
    kettle = s.hide | hs.kettle

    def fire(X, Y, k):
        q = k / NF
        n = 0.65 * pnoise(X, Y + 72.0 * q, 7.5, 12.0, 6, 3) + 0.35 * pnoise(X + 5, Y + 144 * q, 4.4, 7.2, 10, 9)
        u = X - fx + 2.4 * np.sin(TAU * (q + (fy - Y) / 50.0)) * smooth(fy, fy - 40, Y)
        h = np.zeros(X.shape, np.float32) + 1e-3
        for c, w, a, ph in ((-15, 3.8, 30, 0.1), (-8, 4.2, 24, 0.45), (1, 4.6, 19, 0.7), (9, 4.2, 27, 0.8), (16, 3.8, 36, 0.3), (0, 19, 7, 0.0)):
            h = np.maximum(h, a * (0.82 + 0.20 * math.sin(TAU * (q * (2 if w < 6 else 1) + ph))) * np.exp(-np.abs((u - c) / w) ** 2.4))
        v = (fy - Y) / h
        b = 1.02 - v + 1.05 * (n - 0.5) * (0.35 + np.minimum(v, 2))
        return ramp(FLAME, steps(np.clip(b * 1.05, 0, 1), 6, 0.2)), aa(-(b - 0.10) * 12) * (Y < fy + 2)
    irr = [0, 1, 2, 3, 4, 5, 6, 7, 6, 7, 8, 9, 10, 11, 12, 13, 12, 13, 14, 15]
    s.animate("fire", s.win(47, 632, 90, 682), tagged("fire", fire), NF, 30, 75, zone="low", seq=irr, free=~kettle)

    def flame(c, big=1.0):
        def g(X, Y, k):
            a = k * TAU / NF
            x, y = c[0] + 0.5 * math.sin(a * 3), c[1] + 1.2 - 0.8 * math.sin(a * 2)
            d = F.poly(X, Y, [(x, y - (6.2 + math.sin(a * 5)) * big), (x + 2.1 * big, y - 0.4), (x + 1.1 * big, y + 2.0), (x - 1.1 * big, y + 2.0), (x - 2.1 * big, y - 0.4)]) - 0.3
            q = np.hypot(X - x, Y - y + 2)
            halo = 0.30 * steps(np.clip(1 - q / 9.0, 0, 1), 2)
            core = aa(d)
            return np.where((core > 0.3)[..., None], ramp(["#f07010", "#ffc838", "#fff8c0"], steps(np.clip(-d / 2.2, 0, 1), 3)), rgb8("#ffb040")), np.maximum(core, halo * (0.8 + 0.2 * math.sin(a * 4)))
        return g
    for c in hs.flames:
        s.animate("candles", s.win(c[0] - 9, c[1] - 11, c[0] + 9, c[1] + 8), tagged("candle", flame(c)), NF, 7, 130, zone="low", over=True)
    s.animate("owlight", s.win(SILL[0] - 7, SILL[1] - 26, SILL[0] + 7, SILL[1] - 9), tagged("owl", flame((SILL[0], SILL[1] - 14.6))), NF, 4, 140, zone="top", over=True)

    # glow-worms on the twig tree, green-gold, going round
    def worm(x, y, i, r=1.5, hue="#d8ff60"):
        col = rgb8(hue)

        def g(X, Y, k):
            b = max(0.12, 0.5 + 0.5 * math.cos(TAU * (k / 16.0 - (i % 4) / 4.0)))
            q = np.hypot(X - x, Y - y)
            core, halo = aa(q - r), 0.5 * steps(np.clip(1 - q / (r * 3.6), 0, 1), 3) * b
            return np.where((core > 0.4)[..., None], lerp3(col, 0.6 * b) * (0.30 + 0.70 * b), col), np.maximum(core, halo)
        return g
    for x, y, i in hs.bulbs:
        s.animate("twig", s.win(x - 6, y - 6, x + 6, y + 6), tagged("lamp", worm(x, y, i, 1.6, ("#ffd850", "#c8ff60")[i % 2])), 16, 12, 190, zone="low")
    # and on the stair, in the night, to light somebody down
    for i, (x, y, sg) in enumerate(STAIR):
        z = "low" if y > 524 else None
        s.animate("stairlow" if z else "stair", s.win(x - 14, y - 2, x + 14, y + 12), tagged("worm", worm(x - sg * 6.5, y + 6.5, i, 1.5, "#c0ff50")), 16, 5, 170, zone=z)

    def lid(X, Y, k):
        f = Fig(X, Y - (0.0 if k == 0 else -3.0), light=(-0.4, 0.75))
        f.oval((68, 650.6), 5.0, 1.6, COPPER, r=1.4, n=4, ink=0.7, bias=0.1)
        f.oval((68, 648.6), 1.4, 1.3, GOLD, r=1.2, n=3, ink=0.7)
        L = light(np.float32([[68]]), np.float32([[650]]))[0, 0]
        return np.clip(f.rgb * L, 0, 1), f.al
    s.animate("lid", s.win(61, 643, 75, 654), tagged("candle", lid), 2, 3, 0, over=True)

    def sparks(X, Y, k):
        al = np.zeros(X.shape, np.float32)
        for i in range(6):
            p = (k / NF + i * 0.377) % 1.0
            x = 68 + 15 * math.sin(i * 2.4) + 3 * math.sin(TAU * p + i)
            al = np.maximum(al, aa(np.maximum(np.abs(X - x) - 0.55, np.abs(Y - 668 + 34 * p) - 0.6)) * (1 - p) ** 0.5)
        return rgb8("#ffb040"), al
    s.animate("fire", s.win(47, 632, 90, 670), tagged("fire", sparks), NF, 30, 75, zone="low", seq=irr, free=~kettle)

    def glint(X, Y, k):
        b = max(0.0, math.cos(TAU * k / 16.0)) ** 3
        u, v = np.abs(X - 172.6), np.abs(Y - 573.4)
        d = np.minimum(np.maximum(u - 0.6, v - 5.6 * b), np.maximum(u - 5.0 * b, v - 0.7))
        return rgb8("#fff4c0"), aa(d) * (b > 0.02)
    s.animate("twig", s.win(165, 566, 180, 581), tagged("lamp", glint), 16, 12, 190, zone="low")

    def steam(X, Y, k):
        q = k / 16.0
        x0, y0 = 85.4, 646.0
        h = np.clip((y0 - Y) / 26.0, 0, 1)
        xc = x0 + 2 + (1.0 + 4 * h) * np.sin(TAU * (1.3 * h - q))
        a = smooth(1.0, 0.2, np.abs(X - xc) / (1.4 + 4.0 * h)) * 0.42 * (1 - h) * (0.6 + 0.4 * np.sin(TAU * (2 * h - q))) * (Y < y0)
        return rgb8("#f8e8d8"), a
    lights = np.concatenate([F.Scene.down(np.log(np.maximum(hs.pool[m, 0.0], 0.05))) for m in ("night", "dawn")], -1)
    s.animate("steam", s.win(78, 618, 100, 647), tagged("candle", steam), 16, 5, 120, zone="low")

    # a small enchantment about the stockings (the script runs it)
    def magic(x, y, i):
        def g(X, Y, k):
            j = k - 1 - i % 3
            b = (0, 0.6, 1.0, 0.5, 0)[j] if 0 <= j < 5 else 0
            u, v = np.abs(X - x), np.abs(Y - y)
            d = np.minimum(np.maximum(u - 0.6, v - 5.0 * b), np.maximum(u - 4.6 * b, v - 0.7))
            return lerp3(rgb8("#ffe060"), 0.6 * b), aa(d) * (b > 0) * min(1, b + 0.3)
        return g
    for i, (x, y) in enumerate(((98, 536), (113, 541), (127, 538), (142, 542), (156, 538), (164, 544), (106, 529), (120, 530), (149, 531), (163, 530), (135, 547))):
        w_ = s.win(x - 6, y - 6, x + 6, y + 6)
        sw = F.Scene.small(w_)
        d = F.Scene.down(s.rgb)[sw]
        d = np.concatenate([d, 0.5 * lights[sw]], -1)
        if i == 0:
            up_ = F.Scene.small(s.win(100, 526, 166, 549))
            wood = np.median(np.concatenate([F.Scene.down(s.rgb)[up_], 0.5 * lights[up_]], -1).reshape(-1, 9), 0)
        plain = np.zeros((s.h, 320), bool)
        plain[sw] = np.abs(d - wood).sum(-1) < 0.12
        s.animate("magic", w_, tagged("magic", magic(x, y, i)), 9, 9, 0, kind="state", zone="low", over=True, free=plain)

    aurora(hs)
    # stars that twinkle, where the lights are not
    rng = np.random.default_rng(12)
    NS = 12

    def star(x, y, i):
        x, y = int(x) + 0.5, (int(y / 1.2) + 0.5) * 1.2

        def g(X, Y, k):
            b = max(0.0, math.cos(TAU * (k / NS + (i % 4) / 4.0))) ** 2
            u, v = np.abs(X - x), np.abs(Y - y) / 1.2
            q = np.maximum(aa(np.maximum(u, v) - 0.5, 0.3), 0.75 * b * aa(np.minimum(np.maximum(u - 0.5, v - 1.6), np.maximum(u - 1.6, v - 0.5)), 0.3))
            return np.array([1, 0.98, 0.9], np.float32), q * (0.35 + 0.65 * b)
        return g
    for i in range(22):
        x, y = rng.uniform(4, 316), rng.uniform(3, 34) if i % 3 else rng.uniform(150, 196)
        s.animate("stars", s.win(x - 4, y - 4, x + 5, y + 5), tagged("star", star(x, y, i)), NS, 8, 190, zone="top", free=F.Scene.down(hs.em) > 0.97)

    # snow outside, either side of the trunk; at the panes
    e = F.Scene.down(hs.em) > 0.95
    X, Y = np.meshgrid(np.arange(320) + 0.5, (np.arange(s.h) + 0.5) * 1.2)
    a, b = side(Y), side(Y, True)
    out = ((X < a - 3) | (X > b + 3)) & (Y > 206) & (Y < 562)
    s.snow("snow", out & (F.Scene.down(hs.em) > 0.7) & (Y < 516), layers=((13, 1, 2, 0.9),), n=8, ms=105, backs=3, seed=4, slant=-0.1, tol=0.035)
    s.snow("pane", e & (np.hypot(X - DOOR[0], Y - DOOR[1] + 11) < 7.4), layers=((40, 1, 1, 1.0),), n=6, ms=130, zone="low", backs=1, seed=5, tol=0.3)


def relighter(hs):
    s = hs.s
    X, Y = s.grid()
    maps = {}
    pool = hs.pools(X, Y)
    base = np.maximum(pool["eve", 0.0], 0.05)
    e = hs.em[..., None]
    inside = (X > side(Y) + 12) & (X < side(Y, True) - 12) & (Y > 236)
    owlroom = np.hypot(X - OWL[0], Y - OWL[1]) < 32
    cold = ~(inside | owlroom)
    cold |= (np.hypot(X - 226, Y - 288) < 12.6) | (np.hypot(X - DOOR[0], Y - DOOR[1] + 11) < 8.4)
    jar_ = (np.abs(X - 94) < 7) & (Y > 372) & (Y < 393)
    lev = dict(eve=(1.0, 1.0, 1.0), night=(0.25, 0.20, 0.18), dawn=(0.45, 0.42, 0.40))

    def embers(rgb, r, win):
        o = np.clip(s.rgb[win] * r, 0, 1)
        o[..., 1] = np.minimum(o[..., 1], 0.62 * o[..., 0])
        return o + np.clip(rgb - s.rgb[win], 0, 1) * np.array([0.42, 0.10, 0.03], np.float32)

    def figlight(at, m, g):
        x, y = np.float32([[at[0]]]), np.float32([[at[1]]])
        return light(x, y, m, g)[0, 0] / np.maximum(light(x, y)[0, 0], 0.05)

    def ratio(m, g):
        r = (pool[m, g] if (m, g) in pool else light(X, Y, m, g)) / base
        a, b, c = lev[m]
        k = np.where(cold | owlroom | jar_, 1.0, np.where(Y < FL1 + 6, a, np.where(Y < FL2 + 6, b, c)))[..., None]
        sky_ = np.array({"dawn": [1.10, 1.02, 1.00], "night": [0.45, 0.50, 0.62]}.get(m, [1.0, 1.0, 1.0]), np.float32)
        q = r * (1 - e) + np.where(cold[..., None], sky_, k) * e
        shining = ((np.hypot(X - 287, Y - 60) < 11.4) | (Y > 226) & (Y < 240) & (X < 34)) & (s.rgb[..., 0] > 0.6) & cold          # the moon, the town's windows
        return np.where(shining[..., None], 1.0, q)

    def relight(m, g, rgb, win):
        if m == "eve" and not g:
            return s.rgb[win] if s.now == "worm" else rgb
        if s.now == "asis":
            return rgb
        if (m, g) not in maps:
            maps[m, g] = ratio(m, g)
        r = maps[m, g][win]
        now = s.now
        if now == "asis":
            return rgb
        if now == "magic":
            return np.clip(s.rgb[win] * r + np.clip(rgb - s.rgb[win], 0, 1), 0, 1)
        if now in ("star", "owl", "aurora"):
            return rgb
        if now == "worm":
            return rgb if m == "night" else s.rgb[win] * r
        if now == "lamp":
            return rgb if m == "eve" else s.rgb[win] * r + np.clip(rgb - s.rgb[win], 0, 1) * 0.55
        if now == "candle":
            return s.rgb[win] * r
        if now == "fire":
            if ("night", g) not in maps:
                maps["night", g] = ratio("night", g)
            return rgb if m == "eve" else embers(rgb, maps["night", g][win], win)
        if isinstance(now, tuple):
            r = r[0, 0] * 0 + figlight(now, m, g)
            r = np.maximum(r, 0.30)
            if m == "night" and now[1] < 236:
                return np.clip(rgb * np.array([0.84, 0.90, 0.98], np.float32), 0, 1)
            r = np.minimum(r, r[..., :1] * 1.45 + 0.12)
            return np.clip(rgb * r, 0, 1)
        r = np.minimum(r, r[..., :1] * 1.6 + 0.10)
        o = np.clip(rgb * r, 0, 1)
        if m == "dawn":                                                              # rose along the edge of the wood
            w_ = (e[win] * cold[win][..., None]) * (smooth(60, 230, Y[win]) * smooth(330, 240, Y[win]) + 0.55 * (Y[win] > 280))[..., None]
            o = o + (1 - o) * w_ * np.array([0.42, 0.20, 0.16], np.float32)
        return o
    s.now = None
    s.relight = relight


def calm(s, bare, tol=0.040, wide=0.055):
    """The plate's colours chosen so that they pack: a pixel keeps the colour of the one before it, or above it, when that is nearly as
    good as its own best."""
    best = s.match

    def match(L, z, y0, x0, gain, flat=None):
        out = best(L, z, y0, x0, gain, flat)
        if flat is None:
            return out
        ids, cen = s.table[z]
        look = np.zeros((256, L.shape[-1]), np.float32)
        look[ids] = cen
        hue_ = np.tile(np.array([1.0, 1.8, 1.8], np.float32), L.shape[-1] // 3)
        L, look = L * hue_, look * hue_
        d = np.sqrt(((L - look[out]) ** 2).sum(-1))
        w = np.where(bare[y0:y0 + L.shape[0], x0:x0 + L.shape[1]], wide, tol) * (0.6 + np.clip(L[..., 0], 0.2, 0.9))
        for x in range(1, L.shape[1]):
            c = out[:, x - 1]
            q = np.sqrt(((L[:, x] - look[c]) ** 2).sum(-1))
            out[:, x] = np.where(q < d[:, x] + w[:, x], c, out[:, x])
        for y in range(1, L.shape[0]):
            c = out[y - 1]
            q = np.sqrt(((L[y] - look[c]) ** 2).sum(-1))
            out[y] = np.where(q < d[y] + 0.8 * w[y], c, out[y])
        return out

    before = {}

    def match2(L, z, y0, x0, gain, flat=None):
        """A figure's pixel keeps the colour of the pose before where that is nearly right."""
        out = match(L, z, y0, x0, gain, flat)
        if flat is None and (z, y0, y0 + L.shape[0]) not in list(s.zone_rows()):
            at = (z, y0, x0, L.shape[:2])
            ids, cen = s.table[z]
            look = np.zeros((256, L.shape[-1]), np.float32)
            look[ids] = cen
            if before.get("at") != at:
                before.update(at=at, was=[])
            for q in before["was"][-1:] + before["was"][:2]:
                d = np.sqrt(((L - look[q]) ** 2).sum(-1))
                out = np.where(d < 0.045, q, out)
            before["was"].append(out)
        return out
    s.match = match2
    kits = getattr(F.thrift, "kits", F.thrift)

    def thrift(idx, tgt, pal, art, may, tol, **q):
        """The kit's, and after it no stripes: where two colours take turns pixel by pixel on a plain ground, one of them is enough."""
        kits(idx, tgt, pal, art, may, tol, **q)
        for ax in (1, 0):
            v = idx if ax else idx.T
            ok = may if ax else may.T
            m = np.zeros(v.shape, bool)
            m[:, 2:-2] = (v[:, 1:-3] == v[:, 3:-1]) & (v[:, 2:-2] == v[:, 4:]) & (v[:, 2:-2] != v[:, 1:-3]) & ok[:, 2:-2]
            m[:, ::2] = False
            to = np.roll(v, 1, 1)
            near = np.sqrt(((pal[to] - pal[v]) ** 2).sum(-1)) < 0.12
            v[m & near] = to[m & near]
        return idx
    thrift.kits = kits
    F.thrift = thrift


def paint(hs):
    X, Y = hs.s.grid()
    a, b = F.Scene.down(side(Y)), F.Scene.down(side(Y, True))
    x = F.Scene.down(X)
    hs.wood = (x < a - 2) | (x > b + 2)
    for fn in (sky, distance, trunk, floors, crown, hall):
        fn(hs)
    bare = hs.s.rgb.copy()
    for fn in (carvings, larder, hearth, door, stairs, hangings, cord, twigtree, table, upstairs, pantry):
        fn(hs)
    hs.bare = F.Scene.down((np.abs(bare - hs.s.rgb).sum(-1) < 0.004).astype(np.float32)) > 0.99                # walls, bark, snow and wood: broad tones do


def script():
    glitter = [x for k in range(1, 9) for x in (("state", "magic", k), ("wait", 0.13))] + [("state", "magic", 0)]
    rattle = [("rate", "lid", 130), ("rate", "steam", 55), ("sfx", "tick"), ("wait", 2.6), ("rate", "lid", 0), ("rate", "steam", 120)]
    # what may happen of an evening; chance says what does, one thing after another, and never long nothing
    small = [rattle, [("play", "hogs", "slide"), ("wait", 5)], [("play", "mole", "hunt"), ("wait", 4)], [("play", "mice", "steal"), ("wait", 3)], [("play", "badger", "look"), ("sfx", "pop"), ("wait", 3)], [("play", "hogs", "cheer"), ("play", "badger", "sing"), ("wait", 4)],
             [("play", "hogs", "both"), ("play", "mice", "bow"), ("wait", 2)], [("play", "badger", "sing"), ("play", "mole", "sniff"), ("wait", 4)]]
    his = [[("play", "hare", "toes"), ("wait", 2)], [("play", "hare", "hear"), ("play", "mole", "sniff"), ("wait", 3)]]                         # and once the hare is there

    def some(times, gap, what):
        body = [("oneof", *[len(q) for q in what])] + [c for q in what for c in q] + [("wait", gap)]
        return [("times", times, len(body))] + body
    return ([("cam", 0, 0.1),
             # the crown first, and the reader in it; then down the tree, past the squirrels
             # (it stands long: behind it the loader makes the rest; the owl's and the robin's holds are there from the start)
             ("wait", 20), ("play", "owl", "around"), ("wait", 8), ("loop", "robin", "sit"), ("play", "robin", "sing"), ("wait", 9), ("cam", 200, 9), ("wait", 2), ("play", "squirrels", "page"), ("wait", 2), ("play", "fox", "walk"), ("wait", 7), ("cam", 400, 7), ("wait", 2)]
            + rattle + [("play", "badger", "sing"), ("play", "mole", "hunt"), ("wait", 6), ("play", "hogs", "slide"), ("wait", 7)] + [("song",),
            # somebody at the door: a gust, and every head turns
            ("wait", 4), ("loop", "badger", "rest"), ("loop", "mice", "rest"), ("wait", 1), ("sfx", "knock"), ("wait", 1.0), ("sfx", "knock"), ("play", "mole", "sniff"), ("wait", 1.4),
            ("play", "door", "open"), ("sfx", "creak"), ("wait", 0.5), ("sfx", "whoosh"), ("rate", "candles", 45), ("rate", "steam", 45), ("play", "hogs", "door"), ("play", "mice", "door"), ("play", "badger", "look"), ("wait", 4.4), ("rate", "candles", 130), ("rate", "steam", 120),
            ("loop", "hare", "cold"), ("play", "hare", "come"), ("sfx", "thump"), ("wait", 7), ("loop", "hare", "eat"), ("sfx", "ding"), ("wait", 4), ("play", "hogs", "cheer"), ("loop", "badger", "play"), ("loop", "mice", "idle"), ("wait", 6)]
            + some([7, 8], 2, small + his) + [("song",), ("wait", 4),
            # the stockings, and to bed
            ("loop", "badger", "rest"), ("loop", "mice", "rest"), ("wait", 3), ("loop", "stockings", "some"), ("sfx", "tick"), ("wait", 3), ("play", "hogs", "cheer"), ("loop", "stockings", "hung"), ("sfx", "tick"), ("loop", "squirrels", "sleep"), ("wait", 4),
            ("loop", "beds", "sleep"), ("play", "beds", "tuck"), ("play", "badger", "yawn"), ("wait", 4), ("loop", "badger", "sleep"), ("loop", "hare", "sleep"), ("loop", "mole", "sleep"), ("wait", 5), ("cam", 200, 9),
            ("loop", "hogs", "gone"), ("loop", "mice", "gone"), ("wait", 4), ("play", "clock", "strike"), ("sfx", "ding"), ("wait", 1), ("play", "squirrels", "up"), ("wait", 5), ("mood", "night", 5), ("sfx", "snore"), ("wait", 4), ("play", "fox", "stop"), ("wait", 5), ("cam", 0, 9),
            # the great lights
            ("wait", 6), ("maybe", 60, 2), ("play", "robin", "sing"), ("wait", 4),
            ("sfx", "bells"), ("play", "owl", "around"), ("play", "sleigh", "cross"), ("wait", 5), ("loop", "robin", "gone"), ("play", "robin", "away"), ("wait", 3), ("loop", "owl", "see"), ("sfx", "bells"), ("loop", "sleigh", "wait"), ("play", "sleigh", "come"), ("wait", 5),
            ("playw", "sleigh", "lower"), ("loop", "sack", "there"), ("loop", "sleigh", "hold"), ("playw", "sleigh", "hush"), ("play", "owl", "wink"), ("wait", 3.4), ("sfx", "hoho"), ("loop", "sleigh", None), ("play", "sleigh", "bye"), ("playw", "sleigh", "leave"), ("sfx", "bells"),
            ("wait", 3), ("loop", "sack", None), ("loop", "owl", "read"), ("play", "owl", "take"), ("playw", "sack", "slide"), ("wait", 6), ("loop", "robin", "sit"), ("wait", 2),
            # down the stair, by the light it carries
            ("play", "sack", "down"), ("wait", 0.6), ("cam", 200, 3.4), ("wait", 1.0), ("cam", 400, 4.6), ("wait", 0.5), ("play", "tiny", "peep"), ("wait", 2.0), ("sfx", "chime")] + glitter + [("loop", "stockings", "full"),
            ("loop", "tiny", "have"), ("play", "tiny", "see"), ("wait", 10),
            # morning: they are all down again before it is light
            ("loop", "hogs", "idle"), ("loop", "mice", "rest"), ("loop", "beds", None), ("wait", 1), ("mood", "dawn", 9), ("wait", 8), ("loop", "hare", "munch"), ("play", "hare", "find"), ("wait", 4), ("loop", "badger", "rest"), ("play", "badger", "wake"), ("loop", "mole", "doze"), ("play", "mole", "sniff"), ("wait", 5), ("play", "hogs", "cheer"),
            ("loop", "mice", "idle"), ("play", "mice", "door"), ("wait", 5), ("loop", "badger", "play"), ("wait", 6)] + some(2, 3, small[1:]) + [("song",), ("scene", "home")])


def build():
    s = F.Scene("oak", 600, split=(170, 430), art=(57, 35, 60), runs=(32, 124, 75))
    hs = House(s)
    paint(hs)
    hs.finish()
    s.thrift = 0.035
    s.moods = ["eve", "night", "dawn"]
    relighter(hs)
    s.flicker()
    s.dither = 0.0
    calm(s, hs.bare)
    X, Y = np.meshgrid(np.arange(320) + 0.5, (np.arange(600) + 0.5) * 1.2)
    lab = F.oklab(F.Scene.down(s.rgb))
    hue = np.hypot(lab[..., 1] - 0.055, lab[..., 2] - 0.075)
    jar_ = (np.abs(X - 94) < 6) & (Y > 372) & (Y < 393)
    s.heavy *= np.where((Y > 236) & (X > side(Y) + 20) & (X < side(Y, True) - 20) & (hue > 0.05), 4.0, 1.0)
    s.heavy *= np.where(np.hypot(X - 287, Y - 60) < 13, 12.0, 1.0)
    s.heavy *= np.where((np.hypot(X - 37, Y - 175) < 13) & (hue > 0.05) | jar_, 8.0, 1.0)                                                                # the mistletoe, the glow-worms
    s.heavy *= np.where((X < side(Y)) | (X > side(Y, True)), 0.6, 1.0)
    s.heavy *= np.where((Y > 204) & (Y < 242) & (X > 60) & (X < 260), 4.0, 1.0) * np.where((Y > 482) & (Y < 517) & (X > 50) & (X < 270), 2.2, 1.0)       # where the banks of colour meet
    box_ = (X > 91) & (X < 170) & (Y > 522) & (Y < 592)                              # the wall where the enchantment waits, exactly
    s.heavy *= np.where(box_, 5.0, 1.0)
    hs.bare &= ~box_
    clips_hall(hs)
    clips_crown(hs)
    clips_trunk(hs)
    runs(hs)
    s.now = None
    s.script = script()
    s.view("crown", 0)
    s.view("trunk", 200)
    s.view("hall", 400)
    return s


if __name__ == "__main__":
    build().save()
