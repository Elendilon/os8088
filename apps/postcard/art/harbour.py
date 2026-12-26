#!/usr/bin/env python3
"""THE LIGHTHOUSE AT CHRISTMAS - a card of POSTCARDS (ARTISTS.md here): a snowed-in fishing harbour by night, and the beam going round.

harbour.py              builds it: out/harbour.json and .png
harbour.py raw FILE     the painting before the compiler, in seconds
harbour.py look DIR     the card into DIR, with sheets to look at
"""
import math
import os
import sys

import cardkit as K
import firekit as F
import numpy as np
from firekit import TAU, aa, along, box, cells, circle, curve, ellipse, fbm, figure, hash2, lerp, line, noise, poly, ramp, relief, rgb8, seg, smooth, steps, taper, union
from PIL import Image

HZN = 127.0                                     # the horizon
LAMP = (72.0, 47.0)                             # the light
TX, TY = 72.0, 134.0                            # the tower's foot
NB = 56                                         # frames in HALF a turn of the light: the lens throws two beams, one each way
MSB = 100                                       # ms each: 5.6 s. Two swells (NW) to the frame, so light on the water can go with the water
NW = 28                                         # frames of a swell
MSW = 100

SNOW = ("#13264a", "#23457a", "#4472a8", "#80aed4", "#c2e0f0", "#f6fcf8")
INK = (0.035, 0.05, 0.12)
WOOD = ("#120d18", "#2c1c20", "#56342a", "#86583a", "#bc8c5a", "#e8c890")
ROCK = ("#070b1a", "#121a30", "#25324c", "#445672", "#6f859c")
CREAM = ("#26304e", "#5a688a", "#98a4b4", "#d8d4c8", "#fdf4dc")
RED = ("#24060f", "#5a0f1a", "#9c1c20", "#d23a2c", "#f47a54")
DUSK = ["#22406c", "#4c4a80", "#8c5c74", "#cc8450", "#f8b850", "#ffe494"]
HUES = [rgb8(h) for h in ("#ff3a2c", "#ffb020", "#30dc68", "#3c90ff")]


class Pen:
    """A window of the painting, and shapes laid into it with a dark edge and a rounded light."""
    light = (0.55, -0.83)

    def __init__(self, s, x0, y0, x1, y1):
        self.s, self.w = s, s.win(x0, y0, x1, y1)
        self.X, self.Y = s.grid(self.w)

    def __call__(self, d, cols, t=None, ol=0.8, ink=INK, r=4.0, a=1.0, bias=0.0, n=None, light=None, soft=0.6):
        if ol:
            self.s.paint(self.w, np.asarray(ink, np.float32), aa(d - ol) * a)
        if isinstance(cols, str):
            c = rgb8(cols)
        elif isinstance(cols, np.ndarray):
            c = cols
        else:
            q = (relief(d, r, light or self.light) if t is None else t) + bias
            c = ramp(cols, steps(q, n, 0.35) if n else q)
        self.s.paint(self.w, c, aa(d, soft) * a)


def up(a):
    return np.repeat(np.repeat(a, 2, 0), 2, 1)


# ================================================================================ far things ==
def sky(s):
    w = s.win(0, 0, 320, HZN + 4)
    X, Y = s.grid(w)
    t = np.clip(Y / HZN, 0, 1)
    c = ramp(["#060e26", "#071430", "#091b39", "#0b2542", "#10334e", "#244d64", "#587686"], t ** 1.1)
    s.paint(w, c)
    s.glow(w, 0.42 * np.exp(-(((X - 226) / 74) ** 2) - ((Y - 127) / 15) ** 2), rgb8("#ff9a5c"))   # the village's own light on its sky
    rng = np.random.default_rng(5)
    s.stars = []
    for i in range(120):
        x, y = math.floor(rng.uniform(10, 310)) + 0.5, math.floor(rng.uniform(0, 1) ** 1.25 * 104 + 9) + 0.5
        b = float(rng.choice([0.25, 0.42, 0.62, 0.9], p=[0.42, 0.32, 0.18, 0.08])) * (1 - 0.6 * y / 120)
        q = s.win(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
        s.glow(q, np.full(s.grid(q)[0].shape, b, np.float32), rgb8(str(rng.choice(["#cfe0ff", "#ffffff", "#ffe8c8"]))))


def cloud(s, cx, cy, a, b, seed, k=0.8):
    """A slip of cloud, combed by the wind, lit a little from above."""
    w = s.win(cx - a, cy - b * 2, cx + a, cy + b * 2)
    X, Y = s.grid(w)
    yy = Y - cy - 3.0 * np.sin(X / 23.0 + seed)
    e = np.clip(1 - ((X - cx) / a) ** 2 - (yy / b) ** 2, 0, 1)
    f = fbm(X + yy * 2, yy * 1.0, (34, 4.2), seed, 3)
    m = smooth(0.40, 0.62, f * (0.5 + 0.7 * e)) * smooth(0, 0.3, e)
    t = np.clip(0.52 - yy / b * 0.55 + (f - 0.5) * 0.8, 0, 1)
    s.paint(w, ramp(["#102a48", "#1c4460", "#38687e", "#6c98a4"], steps(t, 5, 0.6)), m * k)


def hills(s):
    """Low hills over the water, and a village asleep but for a few windows."""
    s.far = []
    for j, (pts, tone, haze) in enumerate((
            ([(90, 117), (118, 112), (146, 115), (172, 108), (204, 113), (232, 106), (262, 111), (290, 104), (320, 109)], 0.30, 0.60),
            ([(90, 122), (130, 120), (158, 122), (186, 117), (214, 121), (240, 116), (272, 118), (300, 113), (320, 115)], 0.42, 0.30))):
        w = s.win(88, 98, 320, HZN + 1)
        X, Y = s.grid(w)
        q = np.array(curve(pts, 8))
        top = np.interp(X[0], q[:, 0], q[:, 1])[None] + (noise(X, X * 0, (5, 1), 3 + j) - 0.5) * 1.6
        d = Y - top
        fold = fbm(X + d * 1.8, Y, (17, 7), 11 + j, 3) - 0.5
        t = tone + 0.30 * np.exp(-np.maximum(d, 0) / 1.6) + fold * 0.9 - 0.012 * d
        wood = smooth(0.52, 0.60, fbm(X, Y, (9, 3.0), 23 + j, 3)) * smooth(1.0, 3.0, d)
        c = ramp(SNOW, steps(np.clip(t, 0, 1), 8, 0.5))
        c = lerp(c, rgb8("#0c2438"), wood * 0.8)
        s.paint(w, lerp(c, rgb8("#1c4c68"), haze), aa(-d, 0.8))
    p = Pen(s, 140, 100, 314, 130)
    X, Y = p.X, p.Y
    rng = np.random.default_rng(3)
    for i, (x, y, z) in enumerate([(152, 126, 0.9), (203, 126, 0.95), (210, 123.5, 0.9), (217, 126, 1.05), (231, 125.5, 1.0), (237, 123, 0.9), (296, 125, 0.95), (303, 123, 0.9), (308, 126, 1.0)]):
        wd, h = 3.0 * z, 2.6 * z
        p(box(X, Y, x - wd, y - h, x + wd, y), ("#0c1c30", "#1c3448"), t=np.full(X.shape, 0.7), ol=0.3)
        p(poly(X, Y, [(x - wd - 0.8, y - h), (x - wd * 0.4, y - h - 2.8 * z), (x + wd * 0.4, y - h - 2.8 * z), (x + wd + 0.8, y - h)]), SNOW, t=np.full(X.shape, 0.66), ol=0.2)
        for u in (-1.5, 1.5):
            if rng.uniform() < 0.72:
                s.far.append((math.floor(x + u) + 0.5, math.floor(y - 1.2) + 0.5))
    # a small church among them
    p(box(X, Y, 222.2, 112.5, 225.8, 126), ("#1c3850", "#5c8098"), t=0.45 + 0.2 * (X - 224), ol=0.3)
    p(poly(X, Y, [(221.8, 113), (224, 104.5), (226.2, 113)]), SNOW, t=np.full(X.shape, 0.62), ol=0.2)
    s.far.append((224.5, 115.5))
    for x, y in s.far:
        q = s.win(x - 3, y - 3, x + 3, y + 3)
        A, B = s.grid(q)
        s.glow(q, 0.5 * np.exp(-(np.hypot(A - x, B - y) / 1.5) ** 2), rgb8("#ff9838"))
        s.paint(q, rgb8("#ffd880"), (np.abs(A - x) < 0.5) & (np.abs(B - y) < 0.5))


# ================================================================================ the headland ==
CREST = [(0, 121), (24, 123), (52, 129), (84, 131), (118, 130), (142, 133), (156, 141), (166, 152)]
SHORE = [(0, 186), (24, 183), (44, 179), (66, 180), (88, 174), (110, 172), (132, 165), (152, 160), (168, 155), (176, 153)]


def shoreline(X):
    q = np.array(curve(SHORE, 8))
    return np.interp(X, q[:, 0], q[:, 1]) + 2.4 * (noise(X, X * 0, (8, 1), 41) - 0.5) + 1.4 * (noise(X, X * 0, (3, 1), 42) - 0.5)


def headland(s):
    """A shoulder of deep snow, and under it a heap of boulders down to the water, each with its own snow."""
    w = s.win(0, 112, 184, 200)
    X, Y = s.grid(w)
    q = np.array(curve(CREST, 8))
    top = np.interp(X, q[:, 0], q[:, 1]) + (noise(X, X * 0, (11, 1), 7) - 0.5) * 1.4
    foot = shoreline(X) - 7
    d = np.maximum(np.maximum(top - Y, Y - foot), X - 164)
    f = np.clip((Y - top) / np.maximum(foot - top, 1), 0, 1)
    roll = fbm(X + (Y - top) * 1.6, Y, (38, 9), 14, 2) - 0.5
    ts = 0.72 - 0.34 * f + 0.62 * roll + 0.22 * np.exp(-np.maximum(Y - top, 0) / 1.8) - 0.20 * smooth(34, 0, X)
    s.paint(w, np.asarray(INK, np.float32), aa(d - 0.6) * 0.5)
    s.paint(w, ramp(SNOW, steps(ts, 10, 0.45)), aa(d))
    # the boulders, from the back to the front
    rng = np.random.default_rng(21)
    q = np.array(curve(SHORE, 8))
    stones = []
    for row, (up_, r0, r1, gap) in enumerate(((13.0, 6.0, 10.0, 21.0), (6.0, 7.5, 13.5, 17.0), (-0.5, 3.0, 7.5, 15.0))):
        x = -4.0 + 4 * row
        while x < 172:
            y = np.interp(x, q[:, 0], q[:, 1]) - up_ * (1 - 0.45 * smooth(120, 170, x)) + rng.uniform(-1.6, 1.6)
            k = 1 - 0.42 * smooth(110, 172, x)
            stones.append((y, x + rng.uniform(-2, 2), rng.uniform(r0, r1) * k, rng.integers(1 << 20)))
            x += gap * k * rng.uniform(0.75, 1.25)
    s.stones = sorted(stones)
    for y, x, r, seed in s.stones:
        g = np.random.default_rng(seed)
        p = Pen(s, x - r * 1.7 - 2, y - r * 1.2 - 2, x + r * 1.7 + 2, y + r * 1.1 + 3)
        X, Y = p.X, p.Y
        n = 7
        pts = []
        for j in range(n):
            an = TAU * (j + g.uniform(-0.25, 0.25)) / n
            z = g.uniform(0.82, 1.08)
            pts.append((x + r * 1.34 * z * math.cos(an), y + r * (0.86 if math.sin(an) < 0 else 0.72) * z * math.sin(an)))
        d = poly(X, Y, curve(pts, 5, True))
        # a stone has planes: facets that take the light one by one
        fac = np.zeros(X.shape, np.float32)
        best = np.full(X.shape, -9.0, np.float32)
        for nx, ny, off, lum in ((0.1, -1.0, 0.18, 0.70), (0.9, -0.35, 0.16, 0.86), (-0.9, -0.25, 0.22, 0.34), (0.35, 0.8, 0.30, 0.24), (-0.4, 0.8, 0.22, 0.12)):
            h = ((X - x) / (r * 1.34) * nx + (Y - y) / r * ny) - off * 0.4 + 0.06 * (noise(X, Y, 3.0, seed % 97) - 0.5)
            fac, best = np.where(h > best, lum, fac), np.maximum(h, best)
        t = fac * 0.88 + 0.10 * (noise(X, Y, (4, 2), seed % 89) - 0.5) - 0.22 * smooth(y - r * 0.2, y + r * 0.8, Y)
        p(d, ROCK, t=steps(t, 6, 0.3), ol=0.9, ink=(0.02, 0.03, 0.07))
        if r > 3.2:
            lip = y - r * g.uniform(0.02, 0.30) + 0.10 * (X - x) * g.uniform(-1, 1) + 1.3 * np.sin(X / 2.6 + seed % 7) * min(1, r / 7)
            e = np.maximum(d - 0.3, Y - lip)
            t = 0.72 + 0.022 * (X - x) - 0.40 * np.clip((Y - y + r * 0.8) / (r * 0.9), 0, 1) + 0.25 * np.exp(-((d + 0.8) / 0.9) ** 2) * (Y < y - r * 0.3)
            p(e, SNOW, t=steps(t, 8, 0.4), ol=0.5, ink=(0.05, 0.09, 0.19))
    w = s.win(0, 140, 184, 200)
    X, Y = s.grid(w)
    s.shade(w, 0.62 * smooth(7, 0, shoreline(X) - Y) * (Y < shoreline(X) + 4) * (X < 176) * (np.abs(s.rgb[w] - s.before[w]).max(-1) > 0.02), (0.01, 0.05, 0.09))


def tower(s):
    """Stout, white with two red bands, a green door with a wreath, a gallery, a copper lantern."""
    p = Pen(s, 40, 20, 106, 142)
    X, Y = p.X, p.Y
    top, foot = 64.0, TY
    v = np.clip((Y - top) / (foot - top), 0, 1)
    R = 11.0 + 6.4 * v ** 1.25 + 1.6 * smooth(0.9, 1.0, v)
    u = (X - TX) / R
    round_ = np.sqrt(np.clip(1 - u * u, 0, 1))
    t = 0.18 + 0.52 * round_ + 0.34 * u - 0.20 * smooth(-0.45, -1.0, u)
    sag = 1.6 * round_                                                      # its courses bend round it
    yy = Y - sag
    joint = np.abs((yy / 5.2) - np.round(yy / 5.2)) < 0.085
    ang = np.arcsin(np.clip(u, -1, 1)) * 3.2 + 0.5 * (np.round(yy / 5.2 + 0.5) % 2)
    joint |= (np.abs(ang - np.round(ang)) < 0.07) & (np.abs(u) < 0.95)
    band = ((yy > 74) & (yy < 88)) | ((yy > 103) & (yy < 117))
    t = t - 0.07 * joint - 0.05 * noise(X, Y, (5, 9), 4) - 0.10 * smooth(5, 0, Y - top - 1)
    c = np.where(band[..., None], ramp(RED, steps(t + 0.05, 9, 0.5)), ramp(CREAM, steps(t, 9, 0.5)))
    d = np.maximum(np.abs(X - TX) - R, np.maximum(top - Y, Y - foot - 1.5 * round_))
    p(d, c)
    # its windows, going up round the stair
    for wx, wy in ((TX + 3, 96), (TX - 3, 79.5)):
        p(union(box(X, Y, wx - 2.4, wy - 2.4, wx + 2.4, wy + 4.4), circle(X, Y, (wx, wy - 2.4), 2.4)), "#141226", ol=1.0, ink=rgb8("#8a94a8"))
        p(union(box(X, Y, wx - 1.6, wy - 2.2, wx + 1.6, wy + 3.8), circle(X, Y, (wx, wy - 2.2), 1.6)), ("#d06a1c", "#ffc048", "#fff0a8"), t=np.clip(0.95 - np.hypot(X - wx, Y - wy - 1.5) / 5, 0, 1), ol=0)
        p(box(X, Y, wx - 0.3, wy - 4, wx + 0.3, wy + 4), "#5a2c1c", ol=0, a=0.8)
        p(box(X, Y, wx - 3.0, wy + 4.2, wx + 3.0, wy + 5.8, 0.6), "#d4e8f4", ol=0.3)
    s.towin = [(TX + 3, 97), (TX - 3, 80.5)]
    # the door, its wreath, a step
    dx, dy = TX + 1.0, foot + 0.6
    e = union(box(X, Y, dx - 5.2, dy - 11, dx + 5.2, dy + 1), circle(X, Y, (dx, dy - 11), 5.2))
    p(e, ("#7c8898", "#c8ccc8", "#f4ecd8"), t=0.55 + 0.4 * (X - dx) / 5, ol=0.7)
    e = union(box(X, Y, dx - 3.8, dy - 11, dx + 3.8, dy + 1), circle(X, Y, (dx, dy - 11), 3.8))
    p(e, ("#052018", "#0c4030", "#1c6c4c", "#40a070"), t=0.62 - 0.35 * (np.abs(((X - dx) / 1.9) % 1 - 0.5) > 0.38) - 0.25 * (Y < dy - 11), ol=0.5)
    q = np.abs(np.hypot(X - dx, Y - dy + 9.0) - 2.2)
    p(q - 0.95, ("#0a3818", "#289048", "#8cdc6c"), t=0.25 + 0.75 * noise(X, Y, 1.0, 3), ol=0.4)
    p(circle(X, Y, (dx, dy - 6.6), 0.9), "#ff4030", ol=0.2)
    p(circle(X, Y, (dx + 2.6, dy - 4.4), 0.5), "#ffd868", ol=0)
    p(box(X, Y, dx - 6.4, dy + 0.4, dx + 6.4, dy + 2.6, 0.8), SNOW, t=0.92 - 0.25 * (Y - dy), ol=0.5)
    # the gallery: corbels, a deck with snow on it, a rail
    gy = 62.0
    for j in range(-5, 6):
        x = TX + 13.4 * math.sin(j * 0.29)
        p(taper(X, Y, (TX + 11 * math.sin(j * 0.29), gy + 6), (x, gy + 1.5), 0.6, 1.3), CREAM, t=np.full(X.shape, 0.42 + 0.05 * j), ol=0.4)
    p(box(X, Y, TX - 15.5, gy - 0.6, TX + 15.5, gy + 2.6, 0.8), ("#1a1c34", "#3c4458", "#7c8894", "#c4c8c4"), t=0.45 + 0.022 * (X - TX) - 0.2 * (Y - gy), ol=0.8)
    # the lantern room; what shines in it is `lamp`
    p(box(X, Y, TX - 9.4, gy - 5.2, TX + 9.4, gy, 0.5), RED, t=0.40 + 0.34 * np.clip(u, -1, 1) * 1.2 + 0.1, ol=0.7)
    p(box(X, Y, TX - 8.2, 39.5, TX + 8.2, gy - 5), "#f0c060", ol=0.7)
    roof = poly(X, Y, curve([(TX - 11, 40.4), (TX - 8.2, 34.5), (TX - 3.4, 30.4), (TX, 29.0), (TX + 3.4, 30.4), (TX + 8.2, 34.5), (TX + 11, 40.4)], 6) + [(TX, 41.4)])
    p(roof, RED, r=9, bias=0.02, ol=0.8)
    cap = np.maximum(roof + 0.2, Y - 34.4 - 1.3 * np.sin(X * 0.9) - 0.05 * (X - TX))
    p(cap, SNOW, t=0.72 + 0.03 * (X - TX) - 0.03 * (Y - 30), ol=0.3)
    p(seg(X, Y, (TX, 21.5), (TX, 29)) - 0.55, "#c8a050", ol=0.4)
    p(circle(X, Y, (TX, 27.2), 1.7), ("#6a3c10", "#d49838", "#fff0a0"), ol=0.5, r=2)
    s.shade(p.w, 0.30 * aa(d) * smooth(7, 0, Y - gy - 2.6) * (Y > gy + 2.6), (0.03, 0.05, 0.14))


def spiral(s):
    """A cord of lamps wound up the tower: the near half of each turn is seen."""
    p = Pen(s, 48, 60, 96, 140)
    X, Y = p.X, p.Y
    turns, n = 4.35, 600
    pts, j, gone = [], 0, 0.0
    for i in range(n + 1):
        f = i / n
        y = 123.5 - f * 53.0
        v = (y - 64.0) / (TY - 64.0)
        R = 11.0 + 6.4 * v ** 1.25 + 1.1
        a = TAU * turns * f + 2.75
        at = (TX + R * math.sin(a), y + 1.8 * math.cos(a), math.cos(a))
        if pts:
            gone += math.hypot(R * TAU * turns / n * 1.0, 0.1)
        pts.append(at)
        if gone > 7.4:
            gone = 0.0
            j += 1
            if at[2] > 0.10 and all(abs(at[0] - a) > 4.6 or abs(at[1] - b) > 7 for a, b in s.towin):
                s.bulbs.append((at[0], at[1], j, 1.2))
    run = []
    for x, y, z in pts:
        if z > -0.05:
            run.append((x, y))
            if any(abs(x - a) < 3.8 and abs(y - b) < 6.4 for a, b in s.towin):
                run.pop()
                if len(run) > 2:
                    p(line(X, Y, run[::4] + run[-1:]) - 0.75, ("#0c3020", "#207048", "#5cb070"), t=0.2 + 0.8 * noise(X, Y, 1.3, 6), ol=0.4)
                run = []
        elif len(run) > 2:
            p(line(X, Y, run[::4] + run[-1:]) - 0.75, ("#0c3020", "#207048", "#5cb070"), t=0.2 + 0.8 * noise(X, Y, 1.3, 6), ol=0.4)
            run = []
        else:
            run = []


def lens(X, Y, k):
    """The lamp room at frame k: the great lens goes round in it, its bull's eye a bar of white that crosses the glass."""
    th = math.pi * k / NB
    x, y = X - TX, Y - 47.8
    glass_ = aa(box(X, Y, TX - 8.0, 39.8, TX + 8.0, 56.0), 0.5)
    front = max(0.0, math.sin(th))
    cx = math.cos(th) * 5.2
    body = np.exp(-(np.hypot(x / 7.0, y / 9.0)) ** 2 * 1.2)
    eye = np.exp(-((x - cx) / 2.8) ** 2 - (y / 6.0) ** 2) * (0.22 + 0.95 * smooth(-0.25, 0.7, math.sin(th)))
    t = 0.30 + 0.34 * body + 0.75 * eye + 0.35 * front ** 6 * body
    t = t - 0.10 * (np.abs(np.mod(y / 2.4, 1) - 0.5) > 0.36)
    t = t + 0.42 * np.exp(-((x + cx) / 3.2) ** 2 - (y / 6.0) ** 2) * (1 - front)      # (the other bull's eye, seen from behind through the glass)
    c = ramp(["#5a2410", "#b05818", "#f0a030", "#ffdc70", "#fff8d0", "#ffffff"], t)
    for bx in (-8, -4.2, 0, 4.2, 8):
        c = lerp(c, rgb8("#40181c") * (1 + 1.2 * front ** 4), aa(np.abs(x - bx) - 0.42, 0.5) * (0.95 - 0.55 * front ** 4 * (abs(bx) < 5)))
    c = lerp(c, rgb8("#40181c"), aa(np.abs(y - 0.2) - 0.35, 0.5) * 0.7)
    return c, glass_


def rail(s):
    p = Pen(s, 50, 50, 94, 66)
    X, Y = p.X, p.Y
    s.railed = np.zeros((240, 320), bool)
    for x in range(57, 88):                                                   # on whole pixels: between the bars the night is the night
        post = x in (57, 61, 66, 72, 78, 83, 87)
        s.railed[54:61 if post else 55, x] = True
    q = up(s.railed)
    s.rgb[q] = np.where((s.grid()[1] < 55)[q][..., None], rgb8("#6c86a8"), rgb8("#26344e"))
    p(np.maximum(np.abs(Y - 60.8) - 1.0 - 0.4 * np.sin(X), np.abs(X - TX) - 15.6), SNOW, t=0.78 + 0.012 * (X - TX), ol=0.3)


def lampwarm(s, X, Y):
    """Where the lamps of the place fall: 0..1. The list is (x, y on the ground, reach, strength, how flat)."""
    o = np.zeros(X.shape, np.float32)
    for x, y, r, k, q in s.lamps:
        d = np.hypot((X - x) / r, (Y - y) / (r * q))
        o = 1 - (1 - o) * (1 - k * np.exp(-1.7 * d * d))
    for x in (102.0, 130.0) if s.panes_lit else ():                                                  # and the windows' own shapes, laid out on the snow
        o = np.maximum(o, 0.66 * aa(poly(X, Y, [(x - 4.4, 135.5), (x + 4.4, 135.5), (x + 8.5, 143.5), (x - 6.0, 143.5)]), 2.2) * (1 - 0.35 * smooth(136, 144, Y)))
    return o


def lamplight(c, k):
    k = np.clip(k, 0, 1)
    lum = np.asarray(c, np.float32).mean(-1, keepdims=True)
    warm = ramp(DUSK, k ** 0.85) * (0.36 + 1.25 * lum)
    return np.clip(lerp(np.asarray(c, np.float32), np.maximum(warm, c * 0.55), smooth(0.02, 0.45, k)), 0, 1)


def warmed(s, w, m=1.0):
    X, Y = s.grid(w)
    s.rgb[w] = lamplight(s.rgb[w], lampwarm(s, X, Y) * m)


def pane(p, s, x0, y0, x1, y1, mull=(1, 1), frame="#d8d4c8", sill=True, curtain=True):
    X, Y = p.X, p.Y
    d = box(X, Y, x0, y0, x1, y1)
    p(d - 0.9, frame, ol=0.5)
    f = np.clip(1 - np.hypot((X - (x0 + x1) / 2) / (x1 - x0), (Y - (y0 * 0.35 + y1 * 0.65)) / (y1 - y0)), 0, 1)
    c = ramp(["#b04a14", "#f09028", "#ffcc58", "#fff4b8"], f * 1.2)
    if curtain:
        u = np.abs(X - (x0 + x1) / 2) / (x1 - x0) * 2
        c = np.where((u > 0.95 - 0.40 * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 0.6)[..., None], ramp(["#8a2414", "#e05c28"], 0.5 + 0.5 * np.sin(X * 3.1)), c)
    p(d, c, ol=0, soft=0.5)
    for q in range(mull[0]):
        z = x0 + (x1 - x0) * (q + 1) / (mull[0] + 1)
        p(np.maximum(np.abs(X - z) - 0.32, d), frame, ol=0, a=0.9)
    for q in range(mull[1]):
        z = y0 + (y1 - y0) * (q + 1) / (mull[1] + 1)
        p(np.maximum(np.abs(Y - z) - 0.32, d), frame, ol=0, a=0.9)
    if sill:
        p(box(X, Y, x0 - 1.6, y1 + 0.9, x1 + 1.6, y1 + 2.5, 0.7), "#d4e8f4", ol=0.3)
    s.lit.append((x0, y0, x1, y1))


def cottage(s):
    """The keeper's cottage: whitewashed stone, low and long, under a roof of deep snow, its door open to the light."""
    x0, x1, y1, y0 = 91.0, 141.0, 134.0, 113.0
    p = Pen(s, 84, 78, 152, 142)
    X, Y = p.X, p.Y
    # a chimney at each end of the ridge, the near one smoking
    for cx, h in ((98.0, 15.5), (134.0, 17.0)):
        e = box(X, Y, cx - 3.4, 100 - h, cx + 3.4, 102)
        d1, d2, idd = cells(X, Y, (3.2, 2.7), 3)
        p(e, ("#1c1c34", "#4c5068", "#8c909c", "#ccc8bc"), t=0.30 + 0.4 * idd + 0.06 * (X - cx) - 0.5 * (d2 - d1 < 0.14), ol=0.7)
        p(box(X, Y, cx - 4.3, 98.6 - h, cx + 4.3, 101.4 - h, 0.6), ("#241a2c", "#6a4a4c", "#a47c68"), t=0.6 + 0.08 * (X - cx), ol=0.6)
        p(box(X, Y, cx - 4.0, 96.6 - h, cx + 4.0, 99.2 - h, 1.2), SNOW, t=0.80 + 0.03 * (X - cx), ol=0.4)
        if cx > 110:
            p(box(X, Y, cx - 1.5, 93.6 - h, cx + 1.5, 97.2 - h, 0.4), ("#3c1c18", "#94482c", "#d88850"), t=0.5 + 0.25 * (X - cx), ol=0.5)
    s.chimney = (134.0, 93.6 - 17.0)
    # walls
    e = box(X, Y, x0, y0 - 3, x1, y1 + 1)
    row = (Y - y0) / 3.4
    u = X / 6.5 + 0.5 * (np.floor(row) % 2)
    t = 0.60 + 0.10 * (hash2(np.floor(u), np.floor(row), 3) - 0.5) * 2 - 0.12 * (np.abs(row - np.round(row)) < 0.11) - 0.08 * (np.abs(u - np.round(u)) < 0.06) + 0.004 * (X - 116)
    t = t - 0.42 * smooth(y0 + 5.5, y0 - 1, Y)
    p(e, CREAM, t=t)
    # roof: a slope of snow with a hanging edge
    rf = poly(X, Y, curve([(86.5, 114.5), (88.4, 107.5), (94.6, 99.6)], 5) + curve([(95.6, 97.6), (106, 96.6), (118, 97.6), (130, 96.4), (138.4, 97.8)], 5) + curve([(142.0, 104.5), (146.0, 113.5)], 4) + curve([(146.0, 114.6), (138, 116.4), (128, 115.4), (117, 116.9), (106, 115.4), (95, 116.9), (87, 115.6)], 5))
    f = (Y - 97) / 19.0
    t = 0.90 - 0.46 * f + 0.34 * (fbm(X + Y, Y, (22, 8), 5, 2) - 0.5) + 0.12 * np.exp(-((Y - 98.4) / 1.4) ** 2) - 0.25 * smooth(2.3, 0.0, -rf) * (f > 0.6)
    p(rf, SNOW, t=steps(t, 10, 0.4), ol=0.8)
    for j in range(11):
        ix = 90 + 5.0 * j + 2.4 * hash2(j, 3)
        ln = 1.6 + 3.4 * hash2(j, 7)
        p(taper(X, Y, (ix, 116), (ix, 116 + ln), 0.7, 0.1), "#b4dcf4", ol=0)
    # door, ajar on a warm room; windows
    dx = 116.0
    p(box(X, Y, dx - 4.6, y1 - 14.4, dx + 4.6, y1 + 1, 0.5), ("#0a2c30", "#1c5c5c", "#48988c"), t=0.6 + 0.05 * (X - dx), ol=0.6)
    p(box(X, Y, dx - 3.4, y1 - 13.2, dx + 3.4, y1 + 1), ("#7c1c18", "#b83828", "#e06c40"), t=0.62 - 0.4 * (np.abs(((X - dx) / 1.7) % 1 - 0.5) > 0.40), ol=0.4)
    q = np.abs(np.hypot(X - dx, Y - y1 + 9.0) - 1.9)
    p(q - 0.9, ("#0a3818", "#289048", "#8cdc6c"), t=0.25 + 0.75 * noise(X, Y, 1.0, 5), ol=0.4)
    p(circle(X, Y, (dx, y1 - 6.8), 0.8), "#ffd040", ol=0.2)
    pane(p, s, 98, 119.5, 106, 127.5)
    pane(p, s, 126, 119.5, 134, 127.5)
    # drift against the wall
    b = y1 + 1.0 - 3.0 * noise(X, X * 0, (8, 1), 5) * smooth(4, 8, np.abs(X - dx))
    p(np.maximum(b - Y, np.maximum(Y - y1 - 4, np.abs(X - 116) - 27)), SNOW, t=np.full(X.shape, 0.70), ol=0, soft=1.0)
    s.eaves = [((88.5, 115.2), (116.5, 115.8), 7), ((116.5, 115.8), (145, 115.0), 7)]


# ================================================================================ the boats ==
class Local(Pen):
    """A pen in a thing's own units: x to the right (or the left: flip), y down, its scale k."""

    def __init__(self, s, ox, oy, k, x0, y0, x1, y1, flip=False):
        g = -1 if flip else 1
        a, b = sorted((ox + g * x0 * k, ox + g * x1 * k))
        super().__init__(s, a, oy + y0 * k, b, oy + y1 * k)
        self.X, self.Y = (self.X - ox) / k * g, (self.Y - oy) / k
        self.o, self.k, self.g = (ox, oy), k, g
        self.light = (0.55 * g, -0.83)

    def __call__(self, d, *a, **q):
        super().__call__(d * self.k, *a, **q)

    def at(self, x, y):
        return self.o[0] + self.g * x * self.k, self.o[1] + y * self.k


def Pen_(s, x0, y0, x1, y1):
    return Local(s, 0, 0, 1.0, x0, y0, x1, y1)


def rope(p, a, b, sag, r=0.35, col="#0c1626", al=0.9):
    pts = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + sag * 4 * f * (1 - f)) for f in np.linspace(0, 1, 9)]
    p(line(p.X, p.Y, pts) - r / p.k, col, ol=0, a=al)
    return pts


def strung(s, p, a, b, sag, gap, first=0, size=1.15, r=0.3, ends=(0.5, 0.5)):
    """A cord of coloured lamps from a to b: their hues go R, gold, green, blue, and the light runs along it."""
    pts = rope(p, a, b, sag, r, "#0a2420")
    q = [p.at(*z) for z in pts]
    L = sum(math.dist(u, v) for u, v in zip(q, q[1:]))
    n = max(2, int(round((L - (ends[0] + ends[1]) * gap) / gap)) + 1)
    step = (L - (ends[0] + ends[1]) * gap) / (n - 1)
    for i in range(n):
        at = ends[0] * gap + i * step
        for u, v in zip(q, q[1:]):
            ln = math.dist(u, v)
            if at <= ln + 1e-6:
                f = at / ln
                s.bulbs.append((u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, first + i, size))
                break
            at -= ln


HULLS = {
    "red": (("#24060f", "#5a0f1a", "#94201f", "#c83c2a", "#f08050"), ("#0a1c2c", "#14384a", "#286878")),
    "blue": (("#06122a", "#0f2c54", "#1c4f86", "#3a7cb4", "#88bcdc"), ("#1c0a10", "#5a1a1c", "#9c3428")),
}
NOEL = {"N": "10011101101110011001", "O": "111101101101111", "E": "111100110100111", "L": "100100100100111"}


def boat(s, ox, oy, k=1.0, flip=False, hull="red", name="NOEL", sail="#a04c2c", bulbs=1.25, gap=8.2):
    p = Local(s, ox, oy, k, -50, -100, 56, 8, flip)
    X, Y = p.X, p.Y
    cols, boot = HULLS[hull]
    sheer = curve([(-44, -26), (-31, -20.5), (-13, -16.0), (8, -14.6), (26, -16.2), (40, -20)], 6)
    far_ = curve([(-43, -26), (-28, -23.0), (-10, -20.0), (8, -18.8), (25, -20), (39, -22.5)], 6)
    bot = curve([(40, -20), (40.5, -9), (37, 3), (10, 4), (-20, 4), (-34, 3), (-39.5, -8), (-44, -26)], 6)
    # rigging behind, the masts
    p(taper(X, Y, (-10, -17), (-10, -92), 1.5, 0.8), WOOD, t=0.52 + 0.30 * (X + 10), ol=0.5)
    p(taper(X, Y, (33, -18), (33, -61), 1.25, 0.7), WOOD, t=0.52 + 0.34 * (X - 33), ol=0.5)
    # the mizzen: a small tan sail, set to hold her steady
    e = poly(X, Y, curve([(34.6, -57), (34.4, -44), (34.4, -29.5)], 4) + curve([(35, -29), (43, -28.0), (51, -30.0)], 4) + curve([(50.6, -31), (43, -43), (34.8, -57)], 5))
    t = 0.60 - 0.020 * (X - 40) + 0.12 * np.sin((X - 34) * 0.55 + Y * 0.10) - 0.16 * (np.abs(((Y + 0.18 * X) / 6.2) % 1 - 0.5) > 0.44)
    s.sails |= s.down_at(p.w, aa(e))
    p(e, [rgb8(sail) * 0.24 + np.array([0, 0.01, 0.05]), rgb8(sail) * 0.62, rgb8(sail), np.clip(rgb8(sail) * 1.5 + 0.04, 0, 1)], t=t, ol=0.6)
    p(taper(X, Y, (33, -27.6), (52, -29.6), 0.9, 0.7), WOOD, t=np.full(X.shape, 0.62), ol=0.5)
    p(np.maximum(np.abs(Y + 28.9 + 0.105 * (X - 33)) - 0.55 - 0.25 * np.sin(X * 1.3), np.maximum(35 - X, X - 51)), SNOW, t=np.full(X.shape, 0.80), ol=0)
    # her deck, seen a little from above, and the far bulwark
    p(poly(X, Y, far_ + sheer[::-1]), ("#140e16", "#38242a", "#5c4038"), t=0.36 + 0.25 * smooth(-22, -16, Y), ol=0.5)
    rope(p, (-43, -26), (-28, -23.2), 0, 0.6, "#a8cce4")
    p(line(X, Y, far_) - 0.75, SNOW, t=np.full(X.shape, 0.58), ol=0)
    # a hatch, and what is on it: presents
    p(box(X, Y, -30, -26, -19, -18), WOOD, t=0.42 + 0.02 * (X + 24), ol=0.6)
    p(box(X, Y, -31, -27.6, -18, -25.2, 1.0), SNOW, t=0.82 + 0.01 * (X + 24) - 0.10 * (Y + 27), ol=0.5)
    for bx, by, bw, bh, c, rb in ((-27.0, -27.2, 5.4, 4.8, ("#0c3c28", "#1c7c48", "#5cc478"), "#ffd860"), (-21.6, -27.0, 4.4, 6.2, ("#54101c", "#b02430", "#f06850"), "#f8f0d8"), (-24.8, -31.8, 4.0, 3.4, ("#1c2c6c", "#3860b4", "#80b0f0"), "#ffe080")):
        p(box(X, Y, bx - bw / 2, by - bh, bx + bw / 2, by), c, t=0.5 + 0.11 * (X - bx) + 0.04 * (by - Y), ol=0.5)
        p(np.maximum(np.abs(X - bx) - 0.5, box(X, Y, bx - bw / 2, by - bh, bx + bw / 2, by)), rb, ol=0)
        p(union(ellipse(X, Y, (bx - 1.0, by - bh - 0.5), 1.0, 0.7, 24), ellipse(X, Y, (bx + 1.0, by - bh - 0.5), 1.0, 0.7, -24)), rb, ol=0.3)
    # the net, in a heap with its corks
    e = poly(X, Y, curve([(-6.6, -17), (-6, -22), (-1.6, -24.6), (3.0, -23), (5.4, -17)], 5, True))
    p(e, ("#0c1c20", "#204038", "#4c7058"), t=0.40 + 0.35 * ((np.abs(((X + Y) / 1.7) % 1 - 0.5) > 0.34) | (np.abs(((X - Y) / 1.7) % 1 - 0.5) > 0.34)), ol=0.5)
    for cx, cy in ((-4.4, -21.6), (-1, -20.4), (2.2, -21.6), (3.4, -18.6), (-3.2, -18.4)):
        p(circle(X, Y, (cx, cy), 0.95), "#e89048", ol=0.3)
    p(np.maximum(e, Y + 22.4 + 0.5 * np.sin(X * 1.2)), SNOW, t=np.full(X.shape, 0.80), ol=0)
    # the wheelhouse
    p(box(X, Y, 8.4, -40, 28.4, -15), CREAM, t=0.56 + 0.012 * (X - 18) - 0.20 * (np.abs((X / 2.5) % 1 - 0.5) > 0.42) - 0.34 * smooth(-35.5, -39.5, Y), ol=0.8)
    p(box(X, Y, 8.4, -22.8, 28.4, -21.4), cols, t=np.full(X.shape, 0.66), ol=0)
    pane(p, s, 10.8, -35.2, 17.0, -27.4, (0, 0), "#7c4428", False, False)
    pane(p, s, 19.8, -35.2, 26.0, -27.4, (1, 0), "#7c4428", False, False)
    if k == 1:
        s.panes = [(*p.at(10.8, -35.2), *p.at(17.0, -27.4))]
    p(poly(X, Y, curve([(5.6, -39.4), (7.0, -44.2), (13, -45.6), (23, -45.2), (30.4, -43.4), (31.2, -39.4), (27, -38.4), (22, -39.2), (16, -38.3), (10, -39.4)], 5, True)), SNOW,
      t=steps(0.92 - 0.075 * (Y + 45) + 0.006 * (X - 18), 8, 0.4), ol=0.7)
    p(box(X, Y, 24.0, -50.4, 26.4, -44.2), ("#1c1c2c", "#4c4c5c", "#8c8c98"), t=0.5 + 0.3 * (X - 25), ol=0.5)
    p(box(X, Y, 23.2, -51.6, 27.2, -50.0, 0.6), SNOW, t=np.full(X.shape, 0.86), ol=0.4)
    # the near side: planks that follow the sheer
    d = np.maximum(poly(X, Y, sheer + bot[1:]), Y - 1.6)
    q = np.array(sheer)
    o = np.argsort(q[:, 0])
    down = Y - np.interp(X, q[o, 0], q[o, 1])
    t = 0.60 - 0.020 * down + 0.10 * np.sin((X + 6) / 24.0) - 0.20 * smooth(-31, -45, X) - 0.17 * (np.abs((down / 3.5) % 1 - 0.5) > 0.40)
    t = t + 0.06 * (noise(X, Y, (12, 1.6), 5) - 0.5)
    p(d, cols, t=steps(t, 9, 0.4), ol=0.9)
    p(np.maximum(d, np.abs(down - 1.5) - 1.5), CREAM, t=0.70 - 0.11 * (down - 1.0), ol=0)
    p(np.maximum(d, np.abs(down - 3.4) - 0.35), INK_, ol=0, a=0.7)
    p(np.maximum(d, -1.6 - Y), boot, t=0.65 - 0.12 * (Y + 1.6), ol=0)
    p(np.maximum(d, np.abs(Y + 2.1) - 0.5), CREAM, t=np.full(X.shape, 0.66), ol=0)
    wave = 0.35 * np.sin(X * 0.9)
    p(np.maximum(np.abs(down + 0.5 + wave) - 0.95, np.maximum(-43.5 - X, X - 40)), SNOW, t=0.86 - 0.12 * (down + 0.5), ol=0.35)
    p(taper(X, Y, (-44.2, -29.0), (-39.6, -7), 1.0, 0.7), WOOD, t=np.full(X.shape, 0.55), ol=0.4)
    p(circle(X, Y, (-44.2, -29.4), 1.4), SNOW, t=np.full(X.shape, 0.86), ol=0.4)
    if name and k == 1:
        for j, ch in enumerate(name):
            a, b = p.at(-32.5 + 5.0 * j + (j > 0), -12.4 + 0.75 * j)
            a, b = math.floor(a), math.floor(b)
            m = len(NOEL[ch]) // 5
            for q in range(5 * m):
                if NOEL[ch][q] == "1":
                    s.paint(s.win(a + q % m, b + q // m, a + q % m + 1, b + q // m + 1), rgb8("#f4e4b8"))
    # a wreath at the bow, fenders
    q = np.abs(np.hypot(X + 38.6, Y + 17.2) - 2.7)
    p(q - 1.2, ("#0a3818", "#289048", "#8cdc6c"), t=0.20 + 0.8 * noise(X, Y, 1.1, 3), ol=0.5)
    p(union(ellipse(X, Y, (-39.8, -13.9), 1.3, 0.8, 30), ellipse(X, Y, (-37.4, -13.9), 1.3, 0.8, -30)), "#ff5040", ol=0.3)
    for fx in (0.5, 24):
        sy = float(np.interp(fx, q_x(sheer), q_y(sheer)))
        rope(p, (fx, sy), (fx, sy + 6), 0, 0.3, "#d8c8a0")
        p(ellipse(X, Y, (fx, sy + 8.4), 2.1, 3.2), ("#2c2430", "#8c7c70", "#dccab0"), ol=0.5, r=3)
    # shrouds and stays: a fir tree of lamps
    top = (-10, -88)
    p(circle(X, Y, (-10, -92.5), 1.0), "#ffe890", ol=0)
    feet = [(-43.6, -28.5, 0, 0.0), (-29.5, -20.4, 2, 0.0), (0.5, -17.0, 1, 0.0), (15.0, -45.6, 3, 0.0)]
    for x, y, h, sag in feet:
        strung(s, p, top, (x, y), sag, gap, h, bulbs, ends=(1.35 if h % 2 else 0.85, 1.5 if y > -40 else 0.5))
    strung(s, p, top, (33, -61), 5.0, gap, 2, bulbs, ends=(1.1, 0.7))
    strung(s, p, (33, -61), (40, -21), -1.5, gap, 1, bulbs, ends=(0.6, 0.5))
    s.stars_.append((*p.at(-10, -94.0), 2.6 * k ** 0.5))
    return p


INK_ = np.array(INK, np.float32)


def q_x(c):
    return [a for a, _ in c]


def q_y(c):
    return [b for _, b in c]


# ================================================================================ the jetty ==
def deck(s):
    """Old timber, in the near corner: planks across, a beam, piles that go down into the water, snow where nobody walked."""
    p = Pen(s, 190, 176, 320, 240)
    X, Y = p.X, p.Y
    A, B, C, D = (207, 210), (218, 199), (321, 192), (321, 206)              # near left, far left, far right, near right
    front = lambda X: 210 - (X - 207) * (4 / 114.0)  # noqa: E731
    back = lambda X: 199 - (X - 218) * (7 / 103.0)  # noqa: E731
    for px, w_, y1 in ((214, 3.2, 240), (247, 3.4, 240), (283, 3.6, 240)):
        t = 0.44 + 0.13 * (X - px) - 0.35 * smooth(206, 240, Y) + 0.12 * (noise(X, Y, (1.6, 14), 6) - 0.5)
        p(box(X, Y, px - w_, 206, px + w_, y1), WOOD, t=t)
        s.piles.append((px, w_))
    e = poly(X, Y, [A, B, C, D])
    f = (front(X) - Y) / np.maximum(front(X) - back(X), 1)                    # 0 at the near edge
    u = (X - f * 11) / 7.6
    i = np.floor(u)
    t = 0.50 + 0.20 * (hash2(i, 0 * i, 3) - 0.5) - 0.36 * (np.abs(u - np.round(u)) < 0.07) - 0.12 * f + 0.10 * (noise((X - f * 11) * 1.0, f, (1.3, 0.6), 4) - 0.5)
    p(e, WOOD, t=t)
    # snow on it, trodden in the middle
    m = 0.5 + 0.8 * (fbm(X, Y, (16, 4), 8, 2) - 0.5) - 0.45 * smooth(268, 280, X)
    sn = smooth(0.08, -0.08, m - 0.40 - 0.75 * np.abs(f - 0.42) + 0.10 * (np.abs(u - np.round(u)) < 0.10))
    p(np.maximum(e, 0.5 - sn), SNOW, t=steps(0.72 - 0.20 * f + 0.35 * (fbm(X, Y, (12, 3), 18, 2) - 0.5), 8, 0.4), ol=0)
    b = np.maximum(np.abs(Y - front(X) - 2.9) - 2.7, 207 - X)
    p(b, WOOD, t=0.50 - 0.09 * (Y - front(X) - 2) + 0.20 * (F.grain(X, Y, 5, 1.0, 0.2) - 0.5) - 0.5 * (np.abs(((X - 207) / 33.0) % 1 - 0.5) > 0.49))
    p(np.maximum(np.abs(Y - front(X) - 0.2 - 0.5 * np.sin(X * 0.45) * np.sin(X * 0.13)) - 1.1, 206.6 - X), SNOW, t=0.86 - 0.12 * (Y - front(X)), ol=0.3)
    for j in range(9):
        ix = 211 + 12.5 * j + 4 * hash2(j, 3)
        p(taper(X, Y, (ix, front(ix) + 5.4), (ix, front(ix) + 7.4 + 4 * hash2(j, 5)), 0.75, 0.1), "#a8d4ec", ol=0)
    # the mooring post, with her line round it
    p(box(X, Y, 211, 191, 217.6, 209, 0.8), WOOD, t=0.52 + 0.11 * (X - 214.3) - 0.10 * smooth(200, 209, Y) + 0.2 * (noise(X, Y, (1.2, 12), 9) - 0.5))
    p(box(X, Y, 209.9, 188.4, 218.7, 192.4, 1.7), SNOW, t=0.90 - 0.09 * (Y - 189) + 0.02 * (X - 214), ol=0.5)
    for j in range(3):
        p(np.maximum(np.abs(Y - 198.0 - 1.7 * j - 0.10 * (X - 214.3) ** 2 * -0.5) - 0.75, np.abs(X - 214.3) - 3.9), ("#6a4c30", "#c8a470", "#f0dca8"), t=0.5 + 0.12 * (X - 214.3), ol=0.4)
    s.post = (214.3, 188.6)


def barrel(s, x=288.0, y=205.0):
    """The harbour's own tree: a little fir in a herring barrel."""
    p = Pen(s, x - 26, y - 72, x + 26, y + 5)
    X, Y = p.X, p.Y
    p.s.shade(p.w, 0.55 * aa(ellipse(X, Y, (x - 3, y + 0.6), 14, 2.8), 3))
    h = 16.0
    v = np.clip((y - Y) / h, 0, 1)
    R = 7.4 + 2.0 * np.sin(math.pi * v)
    u = (X - x) / R
    t = 0.24 + 0.46 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 0.20 * u - 0.26 * (np.abs(np.arcsin(np.clip(u, -1, 1)) * 3.4 % 1 - 0.5) > 0.42)
    bend = 1.5 * np.sqrt(np.clip(1 - u * u, 0, 1))
    p(np.maximum(np.abs(X - x) - R, np.maximum(y - h - Y, Y - y - bend)), WOOD, t=t)
    for b in (3.0, 12.4):
        p(np.maximum(np.abs(Y - y + b - bend) - 0.9, np.abs(X - x) - R - 0.2), ("#141828", "#4c5468", "#a8b0b8"), t=0.35 + 0.5 * np.sqrt(np.clip(1 - u * u, 0, 1)) * (u > -0.9) + 0.2 * u, ol=0.4)
    fir(s, x, y - h + 3.0, 43, 15.5, 4)
    p(ellipse(X, Y, (x, y - h + 0.6), 7.6, 1.9), SNOW, t=0.74 + 0.02 * (X - x), ol=0.4)
    # its lamps: round it in three rings, and a star
    for ring, (yy, r, n) in enumerate(((y - 21.5, 12.6, 5), (y - 30.5, 9.4, 4), (y - 39.0, 6.4, 3), (y - 46.5, 3.0, 2))):
        for j in range(n):
            q = -1 + 2.0 * (j + 0.5) / n
            s.bulbs.append((x + r * q, yy + 3.4 * math.sqrt(1 - q * q) + 0.8 * (ring % 2), ring + 2 * j, 1.3))
    s.stars_.append((x, y - h - 40.5, 2.4))


def fireside(name):
    """A module of props/, whatever else is called so here."""
    import importlib.util
    key = "fireside_" + name
    if key not in sys.modules:
        q = importlib.util.spec_from_file_location(key, os.path.join(os.path.dirname(os.path.abspath(__file__)), "props", name + ".py"))
        sys.modules[key] = importlib.util.module_from_spec(q)
        q.loader.exec_module(sys.modules[key])
    return sys.modules[key]


def star(s, x, y, r):
    w = s.win(x - 12, y - 12, x + 12, y + 12)
    X, Y = s.grid(w)
    d = np.hypot(X - x, Y - y)
    s.glow(w, 0.55 * np.exp(-(d / (2.6 * r)) ** 1.4), rgb8("#ffc860"))
    a = np.arctan2(X - x, -(Y - y))
    e = d - r * (0.62 + 1.25 * np.abs(np.cos(a * 2.5)) ** 3.0)
    s.paint(w, rgb8("#7c4410"), aa(e - 0.6) * 0.8)
    s.paint(w, ramp(["#ffb838", "#fff0a0", "#ffffff"], 1.25 - d / (1.7 * r)), aa(e))


def fir(s, x, y, h, w, seed, **k):
    """town.py's pine; its last line speaks of lines 1.2 units high."""
    T = fireside("town")
    kit = F.pil
    T.F.pil = lambda shape, a, b, fn, over=3: kit(shape, a, b / 1.2, fn, over)
    q = dict(snow=0.85, side=1.0, green=("#04101c", "#081e2c", "#0f3840", "#1c5850", "#348068"), white=("#1c3c6c", "#3c6ca4", "#74a8d0", "#b8dcf0", "#f4fcfa"))
    q.update(k)
    T.pine(s, x, y, h, w, seed, **q)
    T.F.pil = kit


def gear(s):
    """Crab pots, one on another, and a coil of rope."""
    p = Pen(s, 228, 176, 276, 212)
    X, Y = p.X, p.Y
    s.shade(p.w, 0.5 * aa(ellipse(X, Y, (262, 203.0), 15, 2.4), 3))
    for x, y, w_, h in ((268, 202, 8.6, 10.5), (258.0, 203.4, 7.6, 9.0)):
        e = np.maximum(ellipse(X, Y, (x, y - h * 0.42), w_, h * 0.62), Y - y)
        p(e, ("#0c1424", "#1c2c3c"), t=np.full(X.shape, 0.4), ol=0.8)
        net_ = (np.abs(((X - x) * 0.9 + Y) / 2.6 % 1 - 0.5) > 0.36) | (np.abs(((X - x) * 0.9 - Y) / 2.6 % 1 - 0.5) > 0.36)
        s.paint(p.w, rgb8("#7c8c78"), aa(e) * net_ * 0.8)
        for q in (-0.92, 0.0, 0.92):
            k = np.abs((X - x) / w_ - q * np.sqrt(np.clip(1 - ((Y - y + h * 0.42) / (h * 0.62)) ** 2, 0, 1))) * w_
            s.paint(p.w, rgb8("#c09058"), aa(k - 0.65) * aa(e))
        p(box(X, Y, x - w_ - 0.6, y - 1.8, x + w_ + 0.6, y + 0.3, 0.4), WOOD, t=0.62 + 0.02 * (X - x), ol=0.5)
        p(np.maximum(e - 0.5, Y - y + h * 0.80 - 0.5 * np.sin(X * 1.1)), SNOW, t=0.86 + 0.01 * (X - x), ol=0.4)


def build_far(s):
    sky(s)
    s.plain = s.rgb.copy()
    cloud(s, 244, 70, 82, 7.5, 3, 0.95)
    cloud(s, 168, 86, 58, 5.0, 8, 0.75)
    cloud(s, 286, 92, 44, 4.0, 12, 0.7)
    hills(s)
    w = s.win(0, HZN, 320, 240)
    X, Y = s.grid(w)
    s.paint(w, ramp(["#2c6478", "#17465c", "#0d2e46", "#081e34"], np.clip((Y - HZN) / 60, 0, 1)))


class Harbour(K.Card):
    """The kit's card, and a boat that rocks: her poses are her own pixels, lamps and all, turned by a hair on whole pixels (each column up or
    down, then each row along), so her lamps burn on as they go. The riding light hangs plumb in them."""
    SWAY = (0.0, 0.0084, 0.0166, -0.0084, -0.0166)

    def compile(self, verbose=True):
        super().compile(verbose)
        c = {q["name"]: q for q in self.clips_}
        if "noel" not in c:
            return
        sea, light = c["noel"], c["lantern"]
        self.clips_.remove(light)
        others = np.zeros((240, 320), bool)
        for q in self.clips_:
            others[self.small(q["win"])] |= (q["px"] != q["px"][0]).any(0) | q["A"][0]
        M = self.noel & ~others & ~self.nearer & ~self.hide
        lw = self.small(light["win"])
        lamp = [np.nonzero(a) for a in light["A"]]
        hung = np.zeros((240, 320), bool)
        hung[lw] = light["A"][0]
        off = M | hung
        bare = self.plate.copy()                                              # what is behind her: the nearest thing that is not she
        done = ~off
        for d in range(1, 7):
            for dy, dx in ((0, d), (0, -d), (d, 0), (-d, 0)):
                got = np.roll(~off & ~others & ~self.nearer, (dy, dx), (0, 1)) & ~done
                bare[got] = np.roll(self.plate, (dy, dx), (0, 1))[got]
                done |= got
        ys, xs = np.nonzero(M)
        no = others | self.nearer | self.hide
        px = []
        for k, a in enumerate(self.SWAY):
            im = np.where(off, bare, self.plate)
            yy = ys + np.round(a * (xs - 190.0)).astype(int)
            xx = xs - np.round(a * (yy - 164.0)).astype(int)
            ok = ~no[yy, xx]
            im[yy[ok], xx[ok]] = self.plate[ys[ok], xs[ok]]
            ly, lx = lamp[k][0] + lw[0].start, lamp[k][1] + lw[1].start
            gy, gx = ly + int(np.round(a * (235 - 190.0))), lx - int(np.round(a * (151 - 164.0)))
            ok = ~no[gy, gx]
            im[gy[ok], gx[ok]] = light["px"][k][lamp[k]][ok]
            px.append(im if k else self.plate.copy())
        sw = self.small(sea["win"])
        sea["px"] = np.array([p[sw] for p in px])
        st = [int((sea["px"][a] != sea["px"][b]).sum()) for a, b in ((0, 1), (1, 2), (0, 3), (3, 4))]
        if verbose:
            print("  the boat's steps: %s pixels" % st)


def scene():
    s = Harbour("harbour", art=58, runs=197)
    s.sails = np.zeros((240, 320), bool)

    def at(w, a):
        m = np.zeros((240, 320), bool)
        m[s.small(w)] = s.down(a) > 0.6
        return m
    s.down_at = at
    s.panes_lit = True
    s.lit, s.lamps, s.bulbs, s.stars_, s.piles = [], [], [], [], []
    return s


def world(s):
    build_far(s)
    s.before = s.rgb.copy()
    headland(s)
    for x, y, h, w, k in ((41, 128, 50, 13, 6), (14, 128, 66, 17, 3), (28, 132, 42, 12, 9)):
        fir(s, x, y, h, w, k)
    cottage(s)
    tower(s)
    spiral(s)
    rail(s)
    for a, b, first in s.eaves:
        strung(s, Pen_(s, 80, 108, 156, 126), a, b, 1.0, 7.0, first, 0.95)
    s.lamps += [(102, 138, 30, 0.34, 0.34), (130, 138, 30, 0.34, 0.34), (TX + 1, 138, 18, 0.55, 0.42)]
    warmed(s, s.win(60, 128, 170, 182))
    boat(s, 266, 153, 0.62, True, "blue", None, bulbs=0.85, gap=7.0)
    was, first = s.rgb.copy(), len(s.bulbs)
    boat(s, 184, 180, 1.0, False, "red")
    s.noel = s.down((np.abs(s.rgb - was).max(-1) > 0.012).astype(np.float32)) > 0.3
    x, y = pixels(s.all)
    for a, b, *_ in s.bulbs[first:]:
        s.noel |= np.hypot(x - math.floor(a) - 0.5, y - math.floor(b) - 0.5) < 2.4
    a, b, r = s.stars_[-1]
    s.noel |= np.hypot(x - a, y - b) < 6.0
    s.noel &= y < 183
    was = s.rgb.copy()
    deck(s)
    gear(s)
    s.lamps[:] = [(289, 204, 58, 0.50, 0.30)]                                 # the little tree lights the planks and the pots
    s.panes_lit = False
    w = s.win(204, 184, 312, 216)
    warmed(s, w, (np.abs(s.rgb[w] - was[w]).max(-1) > 0.012) * 1.0)           # (the jetty and what is on it, not the sea behind)
    barrel(s)
    s.nearer = s.down((np.abs(s.rgb - was).max(-1) > 0.012).astype(np.float32)) > 0.3


# ============================================================================= what moves by palette ==
CAM = (44.0, 112.0)                            # for the light's sake the eye is here, and this far


def pixels(w):
    """The middles of a window's own pixels."""
    q = F.Scene.small(w)
    x, y = np.arange(q[1].start, q[1].stop) + 0.5, np.arange(q[0].start, q[0].stop) + 0.5
    return tuple(v.astype(np.float32) for v in np.meshgrid(x, y))


def beam(x, y, k):
    """How the air shines at a pixel with the light at frame k (a fraction will do): (the core, the soft light round it), 0..1. A cone from
    the lamp, turning level, in perspective: at k = 0 it goes off to the right, half of NB later it comes over our heads, at NB it goes
    left, and then away over the hills."""
    cx, foc = CAM
    th = math.pi * k / NB + 0 * x
    v = np.stack([(x - cx) / foc, (HZN - y) / foc, np.ones_like(x)], -1)
    v /= np.sqrt((v * v).sum(-1, keepdims=True))
    L = np.array([(LAMP[0] - cx) / foc, (HZN - LAMP[1]) / foc, 1.0])
    b = np.stack([np.cos(th), 0 * th, -np.sin(th)], -1)
    be, d, e = (v * b).sum(-1), v @ L, b @ L
    s2 = np.maximum(1 - be * be, 1e-3)
    s = (d * be - e) / s2
    lam = d + s * be
    s = np.where((s > 0) & (lam > 0.02), s, 0.0)
    lam = np.where(s > 0, lam, d)
    rho = np.sqrt((((lam[..., None] * v - L - s[..., None] * b)) ** 2).sum(-1))
    away = 0.30 + 0.70 * smooth(-0.9, 0.0, np.sin(th))                        # over the hills it has less to shine on
    a = away * smooth(0.0, 0.05, s) / (1 + 0.42 * s) * (0.92 + 0.25 * (1 - be) / 2)
    return a * np.exp(-1.2 * (rho / (0.026 + 0.066 * s)) ** 2), a * np.exp(-1.2 * (rho / (0.060 + 0.165 * s)) ** 2)


def both(x, y, k):
    """The two beams, one each way."""
    a, b = beam(x, y, k), beam(x, y, k + NB)
    return a[0] + b[0], a[1] + b[1]


def rays(x, y):
    """Fine threads of light and less light, all from the lamp: (how much late each is, how bright)."""
    a = np.arctan2(y - LAMP[1], x - LAMP[0])
    r = np.hypot(x - LAMP[0], y - LAMP[1])
    late = 2.0 * (noise(a * 34 + 200, r / 90.0, 1.0, 77) - 0.5) + 1.6 * (noise(a * 90 + 700, r / 60.0, 1.0, 78) - 0.5)
    haze = fbm(x + 30, y * 1.8, (46, 20), 91, 3) - 0.5                        # breath in the air
    return late * smooth(6, 30, r), 1 + 0.55 * (noise(a * 60 + 300, r / 70.0, 1.0, 79) - 0.5) + 0.9 * haze


def shared(P, n, x, y, gain=2.2):
    """n histories for the rows of P (pixels, frames, 3), and every pixel one of the two that it lies between, by a dither: so an edge
    in the light is a thinning of dots, and nowhere a step."""
    m = len(P)
    L = F.oklab(P).reshape(m, -1) / math.sqrt(P.shape[1])
    move = (P.max(1) - P.min(1)).max(-1)
    cen = F.kmeans(L, n, limit=12000, weight=0.25 + move)
    a = F.assign(L, cen)
    mean = np.stack([P[a == k].mean(0) if (a == k).any() else P[0] * 0 for k in range(len(cen))])
    e = L - cen[a]
    b = F.assign(L + gain * e, cen)
    v = cen[b] - cen[a]
    q = (e * v).sum(-1) / np.maximum((v * v).sum(-1), 1e-9)
    q0 = 0.5 / (1 + gain)
    f = np.clip((q - q0) / (0.5 - q0), 0, 1) * 0.5
    a = np.where((b != a) & (q > 0.14) & (f > F.BAYER4[y % 4, x % 4]), b, a)    # (never with one far off: that is a stray spark)
    return mean[a]


def played(s, group, w, frames, mask, n):
    """Pictures of a window's own pixels, NB of them, shown as n colours: `shared`, then the kit's own way."""
    frames = np.asarray(frames, np.float32)
    q = s.small(w)
    on = mask[q] & ((frames.max(0) - frames.min(0)).max(-1) > 0.035)
    yy, xx = np.nonzero(on)
    frames[:, yy, xx] = shared(frames[:, yy, xx].transpose(1, 0, 2), n, xx, yy).transpose(1, 0, 2)
    free = np.zeros((240, 320), bool)
    free[q] = on
    s.animate(group, w, lambda X, Y, k: (up(frames[k]), np.ones(X.shape, np.float32)), len(frames), n, MSB, free=free)


CREAMY = rgb8("#fff4d4")


def sweep(s):
    """The light in the air, over sky, stars, cloud and far hills."""
    w = s.win(9, 9, 311, HZN)
    x, y = pixels(w)
    base = s.down(s.rgb[w])
    cloudy = np.clip(s.misty[s.small(w)] * 5, 0, 1)
    late, bright = rays(x, y)
    r = np.hypot(x - LAMP[0], y - LAMP[1])
    calm = 1 - 0.34 * smooth(14, 4, box(x, y, 134, 25, 292, 43, 6))              # behind the words it holds back a little
    frames = []
    for k in range(NB):
        core, soft = both(x, y, k + late)
        f = max(0.0, math.sin(math.pi * k / NB)) ** 6                         # when it looks at us
        core = 1.0 * core * bright * (1 + 0.5 * cloudy) + f * 0.88 * np.exp(-(r / 15.0) ** 1.4)
        soft = 0.62 * soft * bright * (1 + 1.3 * cloudy) + f * 0.74 * np.exp(-(r / 36.0) ** 1.8) + 0.26 * np.exp(-r / 7.0)
        core = core * calm
        soft, core = np.clip(soft, 0, 0.9)[..., None], np.clip(core, 0, 0.95)[..., None]
        c = base + (1 - base) * (rgb8("#5c8cac") * 0.55 + CREAMY * 0.25) * soft
        frames.append(c * (1 - core) + CREAMY * core)
    played(s, "beam", w, frames, s.air, 56)


def spacing(dy):
    return 2.4 + 0.115 * dy


def water(s, first=False):
    """The swell: it comes to us, crest behind crest, each broken where it likes, and carries what shines over it in pieces."""
    w = s.win(9, HZN, 311, 232)
    x, y = pixels(w)
    dy = y - HZN
    sp = spacing(dy)
    u = (x - 130) / sp
    P = np.log(sp / 2.4) / 0.115 + 0.025 * u
    P = P + 0.9 * (noise(u, P, (8.0, 3.0), 3) - 0.5) + 0.42 * (noise(u, P, (2.4, 1.3), 5) - 0.5)
    NP = 10
    q = np.floor(np.mod(P, 1.0) * NP) / NP
    amp = smooth(0.30, 0.72, noise(u, P, (3.6, 1.0), 9))                       # crests of their own length
    amp = np.round((0.25 + 0.75 * amp) * (0.35 + 0.65 * smooth(0, 16, dy)) * 3) / 3
    NR = 6                                                                    # the mirror's own ripples: two to a crest, so they go at half its pace
    P2 = 2 * P + 0.5 * (noise(u, P, (1.1, 0.9), 14) - 0.5)
    q2 = np.floor(np.mod(P2, 1.0) * NR) / NR
    row = np.floor(P2)
    jig = (hash2(row, 0 * row, 5) - 0.5) * (1.2 + 0.030 * dy) + 0.8 * np.sin(P * 1.9 + x * 0.05)
    # what is mirrored: under a light a row of lens-shaped pieces, one a crest
    near, hue = np.full(x.shape, 9.0, np.float32), np.zeros(x.shape, np.int32)
    for X0, yw, ln, wd, h, k in s.mirror:
        dd = (y - yw) / ln
        e = np.abs(x + jig - X0) / (wd * k * np.clip(1.12 - dd, 0.05, 1) ** 0.5 * (0.45 + 0.75 * hash2(row, 0 * row + round(X0), 8))) + 9 * (dd < -0.02) + 9 * (dd > 1)
        near, hue = np.minimum(near, e), np.where(e < near, h, hue)
    near = np.where(near < 0.55, 0.3, np.where(near < 1.12, 0.85, 9.0))
    tint, hullk = np.zeros(x.shape + (3,), np.float32), np.zeros(x.shape + (1,), np.float32)
    for x0, x1, yw, h, c, k in s.shades:
        dd = (y - yw) / h
        m = smooth(-2, 2, x + jig - x0) * smooth(2, -2, x + jig - x1) * (dd > -0.3) * np.clip(1.2 - dd, 0, 1) * k
        m = np.round(m * 3)[..., None] / 3
        tint, hullk = tint * (1 - m) + rgb8(c) * m, np.maximum(hullk, m)
    deep = np.clip(dy / 100, 0, 1)
    base = ramp(["#4c7480", "#2c5a6e", "#174460", "#0f304c", "#0b233e"], np.round(deep ** 0.7 * 8) / 8)
    base = base * (1 - hullk) + tint
    far = near > 2
    base = np.where(far[..., None], base, rgb8("#0d2c46") * 0.55 + base * 0.45)
    amp = np.where(far, amp, 1 / 3)
    sh = s.shoreq[s.small(w)]                                                 # how far from the rocks, in pixels
    foamy = noise(x, y, (3.0, 1.6), 31)
    under = np.clip(y - 177, 0, None)
    lane = np.exp(-(np.abs(x - 72 + jig * 1.5) / (7.0 + 0.40 * under)) ** 2.4)  # under the lamp: how much of its light the water turns to us
    when = passes(x, np.maximum(y, 179)) - NB * 0.5
    s.pathway = np.zeros((240, 320), bool)
    s.pathway[s.small(w)] = (lane > 0.10) & (y > 172)
    if first:
        return
    frames, lane_ = [], []
    for k in range(NB):
        k, turn = k, since(k, NB * 0.5 + 0.55 * when)
        ph = np.mod(q - k / NW, 1.0)                                          # 0 the crest's face, then its back
        crest = np.exp(-((ph - 0.20) / 0.11) ** 2)
        trough = np.exp(-((ph - 0.66) / 0.20) ** 2)
        c = base * (1 - 0.30 * amp * trough)[..., None] + (np.array([0.11, 0.25, 0.29]) * (amp * crest)[..., None]) * (0.55 + 0.9 * (1 - deep))[..., None]
        p2 = np.mod(q2 - k / NW, 1.0)
        wide = 1.22 * np.exp(-((p2 - 0.5) / 0.24) ** 2)                       # how wide the mirror's piece is just here
        on = smooth(0.32, -0.42, near - wide) * (0.30 + 0.70 * wide / 1.22)
        c = c * (1 - 0.75 * on[..., None]) + np.stack(WATERHUES)[hue] * on[..., None] * 0.95
        reach = 2.0 + 2.8 * (0.5 + 0.5 * math.cos(TAU * k / NW))
        f = smooth(0.9, -0.9, sh - reach * (0.35 + 1.2 * foamy))
        lace = 0.45 * smooth(1.2, 0.0, np.abs(sh - reach * 1.5 - 1.5 * foamy)) * (foamy > 0.45)
        c = lerp(c, np.broadcast_to(rgb8("#a8d4e4"), c.shape), np.maximum(f * 0.80, lace))
        if k < NW:
            frames.append(up(np.clip(c, 0, 1)))
        light = lane * np.exp(-(turn / 7.0) ** 2)                             # the crests catch it first and keep it longest: broken, and it goes with them
        p3 = np.mod(q2 - k / NW + 0.5 * (noise(u, P, (1.7, 0.8), 71) - 0.5), 1.0)
        on = smooth(0.62, 0.30, np.abs(p3 - 0.5) * 2 - 0.75 * light + 0.35) * smooth(0.04, 0.30, light)
        lane_.append(c * (1 - 0.94 * on[..., None]) + CREAMY * 0.94 * on[..., None] + rgb8("#3c6480") * (0.5 * light * (1 - on))[..., None])
    free = np.zeros((240, 320), bool)
    free[s.small(w)] = s.sea[s.small(w)]

    def fn(X, Y, k):
        return frames[k], np.ones(X.shape, np.float32)
    m = np.zeros((240, 320), bool)
    m[s.small(w)] = near < 2
    played(s, "path", w, np.clip(lane_, 0, 1), s.sea & s.pathway, 13)
    free &= ~s.pathway
    for h, n in ((0, 6), (1, 7), (2, 5), (3, 5)):                             # each hue its own colours: the many gold would eat the few blue
        g = m.copy()
        g[s.small(w)] &= (hue == h) | ((hue == 4) & (h == 1))
        s.animate("mirror%d" % h, w, fn, NW, n, MSW, free=free & g)
    s.animate("water", w, fn, NW, 15, MSW, free=free & ~m)


WATERHUES = [rgb8(h) for h in ("#e84c38", "#ffb848", "#38c878", "#6cc0ff", "#ffe8b0")]


def reflections(s):
    """The list of what the water carries: x, the waterline under it, how long, how wide, its hue, how strong."""
    m = []
    for j in range(8):                                                        # her lamps, a colour beside a colour
        m.append((145 + 11.0 * j, 183, (22, 32, 46, 52, 48, 50, 34, 26)[j], 3.6, (0, 3, 2, 1, 0, 1, 2, 0)[j], 1.0))
    for j in range(5):
        m.append((244 + 9.6 * j, 155, (15, 24, 28, 24, 16)[j], 2.6, (2, 1, 0, 3, 2)[j], 1.0))
    m += [(264, 216, 16, 5.0, 1, 1.0), (300, 214, 18, 4.0, 1, 1.0), (235, 184, 20, 3.0, 1, 1.0), (102, 176, 40, 4.4, 1, 1.0), (130, 170, 52, 4.4, 1, 1.0), (72, 184, 46, 5.5, 4, 1.0)]
    m += [(a, HZN, 11, 0.8, 1, 1.0) for a, b in s.far]
    s.mirror = m
    s.shades = [(147, 224, 181, 17, "#38101c", 0.95), (241, 287, 154, 9, "#0c1c40", 0.9), (0, 164, 176, 22, "#061828", 0.8)]


def shore(s):
    """Distance from each water pixel to what stands in it (the rocks, the hulls, the piles), by growing."""
    land = ~s.sea.copy()
    land[:int(HZN) + 6] = False
    d = np.full(land.shape, 99.0, np.float32)
    d[land] = 0
    for _ in range(14):
        for dy, dx, c in ((0, 1, 1), (0, -1, 1), (1, 0, 1.7), (-1, 0, 1.7)):
            d = np.minimum(d, np.roll(d, (dy, dx), (0, 1)) + c)
    x = np.arange(320)[None]
    y = np.arange(240)[:, None]
    s.shoreq = d + np.where((x < 146 + 0 * y) & (y > 140) & (y < 206), 0.0, 99.0)   # surf at the rocks, not at a hull


def glows(s):
    """What each lamp throws on the paint round it, for good: the wider, fainter part of its halo."""
    for x, y, i, z in s.bulbs:
        w = s.win(x - 9, y - 9, x + 9, y + 9)
        X, Y = s.grid(w)
        v = s.rgb[w]
        a = 0.30 * z * np.exp(-(np.hypot(X - x, Y - y) / (3.2 * z)) ** 1.6)
        v += (1 - v) * HUES[i % 4] * a[..., None] * (0.35 + 0.9 * v)


def lamps(s):
    """The lamps on the cords: a hot heart, a round body, and what they throw on their neighbours, a slow wave along the string."""
    N = 24
    dark = s.down(s.rgb).mean(-1)
    for x, y, i, z in s.bulbs:
        cx, cy = math.floor(x), math.floor(y)                                 # on whole pixels: then it is round
        w = s.win(cx - 3, cy - 3, cx + 4, cy + 4)
        q = s.small(w)
        x_, y_ = pixels(w)
        d = np.hypot(x_ - cx - 0.5, y_ - cy - 0.5)
        big = z > 1.0
        lev = np.where(d < 0.5, 0, np.where(d < (1.1 if big else 0.9), 1, np.where(d < (2.3 if big else 1.5), 2, 3)))
        on_tower = abs(x - TX) < 20 and y < TY and x < 92
        free = np.zeros((240, 320), bool)
        free[q] = lev < (2 if on_tower else 3)
        snow_ = dark[q] > 0.42
        hue = HUES[i % 4]
        L, S = up(lev), up(snow_)

        def fn(X, Y, k, L=L, S=S, hue=hue, i=i):
            b = 0.5 + 0.5 * math.cos(TAU * (k / N - (i % 4) / 4.0))
            b = 0.22 + 0.78 * b ** 1.3
            heart = lerp(hue * 0.75, lerp(hue, rgb8("#ffffff"), 0.72), b)
            body = hue * (0.42 + 0.58 * b)
            ring = np.where(S[..., None], rgb8("#7ea4cc") * (1 - 0.45 * b) + hue * 0.55 * b, rgb8("#0f2c44") * (1 - 0.4 * b) + hue * 0.44 * b)
            c = np.where((L == 0)[..., None], heart, np.where((L == 1)[..., None], body, ring))
            return c, np.ones(X.shape, np.float32)
        s.animate("lamps", w, fn, N, 16, 115, free=free)
    gold = HUES[1]
    for x, y, r in s.stars_:
        w = s.win(x - 9, y - 9, x + 9, y + 9)
        x_, y_ = pixels(w)
        d = np.hypot(x_ - x, y_ - y)
        a = np.arctan2(x_ - x, -(y_ - y))
        e = d - r * (0.62 + 1.25 * np.abs(np.cos(a * 2.5)) ** 3.0)
        lev = up(np.where(d < 0.55 * r, 0, np.where(e < 0, 1, 2)))
        free = np.zeros((240, 320), bool)
        free[s.small(w)] = (e >= 0) & (e < 1.3)

        def fs(X, Y, k, L=lev):
            b = 0.22 + 0.78 * (0.5 + 0.5 * math.cos(TAU * (k / N - 0.25))) ** 1.3
            heart = lerp(gold * 0.75, lerp(gold, rgb8("#ffffff"), 0.72), b)
            ring = rgb8("#0f2c44") * (1 - 0.4 * b) + gold * 0.44 * b
            return np.where((L == 0)[..., None], heart, np.where((L == 1)[..., None], gold * (0.42 + 0.58 * b), ring)), np.ones(X.shape, np.float32)
        s.animate("lamps", w, fs, N, 16, 115, free=free)


def lamproom(s):
    w = s.win(TX - 9, 39, TX + 9, 57)
    s.animate("lens", w, lambda X, Y, k: lens(X, Y, k), NB, 5, MSB, free=s.glassy)


def passes(x, y):
    """The frame at which the light goes over a place on the water or the ground (its foot at y)."""
    cx, foc = CAM
    z = 51.0 / np.maximum(y - HZN, 1.5)
    return np.mod(np.arctan2(1 - z, (x - cx) / foc * z - (LAMP[0] - cx) / foc) / math.pi * NB, NB)


def since(k, t0):
    return np.mod(k - t0 + NB / 2, NB) - NB / 2


def sparks(s):
    """What the light finds as it goes round: snowflakes in the air, that blaze while they fall through it, and ripples on the water. All dark till then."""
    rng = np.random.default_rng(17)
    T = 3.5                                                                   # frames a flake is in one place: 16 moments in the half turn
    t0 = np.full((240, 320), -1.0, np.float32)
    x, y = pixels(s.win(9, 9, 311, HZN))
    reach = np.stack([both(x, y, k)[1] for k in range(NB)])
    top, when = reach.max(0), reach.argmax(0)
    s.beamtop = np.zeros((240, 320), np.float32)
    s.beamtop[9:int(HZN), 9:311] = top
    misty = np.abs(s.misty)[9:int(HZN), 9:311]
    n = 0
    while n < 270:
        a, b = rng.uniform(12, 308), rng.uniform(12, 108)
        i, j = int(b) - 9, int(a) - 9
        if top[i, j] < 0.30 or math.hypot(a - LAMP[0], b - LAMP[1]) < 20 or misty[i, j] > 0.03:
            continue
        n += 1
        m = round(when[i, j] / T)
        for q in (-1, 0, 1):
            yy, xx = int(b + 3 * q), int(a - 0.8 * q)
            for e in range(2 if n % 3 == 0 else 1):
                if 9 <= yy < HZN and 9 <= xx + e < 311 and s.air[yy, xx + e]:
                    t0[yy, xx + e] = (m + q) % 16 * T
    w = s.win(9, HZN, 311, 232)
    x, y = pixels(w)
    dy = y - HZN
    sp = spacing(dy)
    u, P = (x - 130) / sp, np.log(sp / 2.4) / 0.115
    ph = np.mod(2 * P + 0.9 * (noise(u, P, (3.0, 1.2), 44) - 0.5), 1.0)
    dash = (np.abs(ph - 0.5) < 0.18) & (noise(u, 2 * P, (1.5, 0.9), 47) > 0.62) & (dy > 5) & s.clearwater[s.small(w)] & ~s.pathway[s.small(w)]
    k = np.round(passes(x, y) / T) % 16 * T
    t0[s.small(w)] = np.where(dash & s.sea[s.small(w)], k, t0[s.small(w)])
    free = t0 >= 0
    w = s.win(9, 9, 311, 232)
    tt, v = up(t0)[w], up(s.down(s.rgb))[w]
    rest = lerp(v, rgb8("#0c2844"), 0.7)

    def fn(X, Y, k):
        d = since(k, tt)
        b = np.where(np.abs(d) < T / 2 + 0.01, 1.0, 0.52 * np.exp(-(d / 4.5) ** 2))
        return lerp(rest, np.broadcast_to(rgb8("#fffcec"), v.shape), b), np.ones(X.shape, np.float32)
    s.animate("sparks", w, fn, NB, 16, MSB, free=free)


def lit(s):
    """And what stands where it passes: the crests of the drifts, the snow on the stones, the boats and the jetty, the sails."""
    v = s.down(s.rgb)
    y, x = np.mgrid[0:240, 0:320].astype(np.float32)
    lum = v.mean(-1)
    solid = ~s.air & ~s.sea
    white = (lum > 0.68) & (v[..., 2] > v[..., 0] + 0.03) & solid & (y > HZN) & ~((x > 52) & (x < 148) & (y < 135)) & ~((x > 190) & (x < 215) & (y < 165)) & ~((x > 246) & (x < 263) & (y < 146))
    sail = s.sails & solid
    t0 = 47.0 - np.clip((x - 8) / 150, 0, 1) * 42 + 8 * (noise(x, y, (26, 7), 61) - 0.5)
    t0 = np.where((x > 137) & (y > 141) | (x > 150), 3.0, t0)
    t0 = np.where((x > 228) & (y < 158), 54.0, t0)
    t0 = np.where((x > 206) & (y > 158) & ~((x < 226) & (y < 180)), 10.0, t0)
    t0 = np.where(t0 < 50, np.round(t0 / 8) * 8, 54)
    s.white = white
    tone = np.where((lum > 0.82)[..., None], rgb8("#dceef2"), rgb8("#b4d4ea"))
    tone = np.where(sail[..., None], np.where((lum > 0.30)[..., None], rgb8("#a8502c"), rgb8("#7c3420")), tone)
    t2, tone, gain = up(t0), up(tone), up(np.where(sail, 0.40, 0.85))

    def fn(X, Y, k):
        b = np.exp(-(since(k, t2) / 4.6) ** 2) * gain
        return tone + (1 - tone) * rgb8("#fff0c4") * b[..., None], np.ones(X.shape, np.float32)
    s.animate("lit", s.all, fn, NB, 10, MSB, free=white | sail)


def smoke(s):
    cx, cy = s.chimney
    size, N = 33.0, 16

    def fn(X, Y, k):
        out, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        for j in range(6, -1, -1):                                             # seven puffs on one path, each growing into the next one's place
            f = (j + k / N) / 7.0
            px = cx + 1.0 + 25 * f ** 1.7 + 1.6 * math.sin(f * 9)
            py = cy - 1.0 - size * f ** 0.80
            r = 1.4 + 5.6 * f ** 0.85
            d = np.hypot((X - px) / 1.15, Y - py) - r + 1.8 * (noise(X - px, Y - py, 3.2, 70 + j * 0) - 0.5)
            t = np.clip(0.50 + 0.45 * ((X - px) * 0.55 - (Y - py) * 0.83) / r, 0, 1)
            a = aa(d, 1.6) * (1 - f) ** 0.9 * 0.95
            out = out * (1 - a[..., None]) + ramp(["#24466c", "#6a94b8", "#d0e4ee"], t) * a[..., None]
            al = 1 - (1 - al) * (1 - a)
        return out / np.maximum(al, 1e-3)[..., None], al
    s.animate("smoke", s.win(cx - 8, cy - size - 9, cx + 42, cy + 1), fn, N, 5, 150, free=s.air)


def flurry(s):
    """Snow near to us, soft and slow, in front of the night. Two tones of night it may be seen against, and nowhere else."""
    N, S_ = 5, 2
    rng = np.random.default_rng(23)
    lab, bk = np.full((240, 320), -1, np.int32), np.zeros((240, 320), np.int32)
    v = s.down(s.rgb)
    backs = np.stack([rgb8("#0b2540"), rgb8("#133f5a")])
    deep = np.clip((np.arange(240) + 0.5 - HZN) / 100, 0, 1)
    sea_ = np.broadcast_to(ramp(["#3f7c8c", "#28627a", "#174a66", "#0f3552", "#0a2640"], deep ** 0.7)[:, None], v.shape)
    v = np.where(s.sea[..., None], sea_, v)
    L = F.oklab(v)
    d = np.stack([np.sqrt(((L - F.oklab(b)) ** 2).sum(-1)) for b in backs])
    bk[:] = d.argmin(0)
    ok = d.min(0) < 0.055
    yy = np.arange(240)[:, None]
    ok[:72, 270:] = False
    ok &= np.hypot(np.arange(320)[None] - LAMP[0], yy - LAMP[1]) > 54
    ok &= ~s.pathway
    ok &= s.clearwater & ~s.hide & (s.beamtop < np.where(yy > 70, 0.36, 0.26))
    ok[:9], ok[232:], ok[:, :9], ok[:, 311:] = False, False, False, False
    for t in range(900):
        x, y, q, sw = rng.uniform(10, 310), rng.uniform(4, 222), rng.uniform(0.8, 2.6), rng.uniform(0, TAU)
        big, st, n = t % 5 < 2 and (s.beamtop[int(y), int(x)] < 0.2 or y > 86), int(rng.integers(0, N)), int(rng.integers(8, 24))
        if s.sea[int(y), int(x)] and rng.uniform() < 0.5:
            continue
        cs = []
        for i in range(n):                                                     # a little way down, then it is another's turn
            yi, xi = int(y), int(x + q * math.sin(sw + y / 17.0))
            c = [(yi, xi)] + ([(yi, xi + 1), (yi + 1, xi), (yi + 1, xi + 1)] if big else [])
            if not all(0 <= a < 239 and 0 <= b < 319 and ok[a, b] and lab[max(a - 1, 0):a + 2, max(b - 1, 0):b + 2].max() < 0 for a, b in c):
                break
            cs.append((c, (st + i) % N))
            y += S_
        if len(cs) >= 5:
            for c, p in cs:
                for a, b in c:
                    lab[a, b] = p
    free = lab >= 0
    lab2, bg = up(lab), up(backs[bk])

    def fn(X, Y, k):
        b = np.where(np.mod(k - lab2, N) == 0, 0.80, 0.0)
        return lerp(bg, np.broadcast_to(rgb8("#dcecf8"), bg.shape), b), np.ones(X.shape, np.float32)
    s.animate("snow", s.all, fn, N, 10, 95, free=free)


def masks(s):
    """Where the sky is still sky, and the sea sea, after all is painted."""
    same = s.down((np.abs(s.rgb - s.before).max(-1) < 0.012).astype(np.float32)) > 0.9
    s.air, s.sea = same.copy(), same.copy()
    s.air[int(HZN):] = False
    s.sea[:int(HZN)] = False
    X, Y = s.grid()
    g = s.down(lens(X, Y, 0)[1]) > 0.6
    s.glassy = g & ~s.railed
    s.glassy[57:] = False
    x, y = np.arange(320)[None], np.arange(240)[:, None]
    s.misty = (s.down(s.rgb) - s.down(s.plain)).mean(-1)
    m = np.ones((240, 320), bool)
    for X0, yw, ln, wd, h, k in s.mirror:
        m &= ~((np.abs(x - X0) < wd + 1.5) & (y > yw - 3) & (y < yw + ln))
    s.clearwater = m
    for q in s.stars_:                                                        # (their light lies on the sky: it is still the sky)
        star(s, *q)
        a, b = int(q[0]), int(q[1])
        s.air[b - 4:b + 5, a - 4:a + 5] = False
        s.sea[b - 4:b + 5, a - 4:a + 5] = False


# ================================================================================ who lives here ==
FUR = ("#3c1410", "#94401c", "#dc7c30", "#ffbc68")
BIB = ("#7888a0", "#d8dce0", "#ffffff")
BLACK = ("#08080e", "#08080e")
WHITE = ("#ffffff", "#ffffff")


def cat(X, Y, at, tail=0.0, head="left", eyes="open", ear=0.0):
    """The ship's cat, who waits. Ginger, a white bib, a red scarf; she sits with her tail over the edge of the planks."""
    x, y = X - at[0], Y - at[1]
    P = []
    f = lambda d, c, **o: P.append((d, c, o))  # noqa: E731
    flat = lambda v: np.full(X.shape, v, np.float32)  # noqa: E731
    tl = curve([(5.5, -2.0), (10.0, -0.8), (13.4 + 0.6 * tail, -2.6 - 0.6 * abs(tail)), (15.0 + 0.7 * tail, -6.2 - 1.5 * tail), (13.0 + 2.2 * tail, -9.6 - 1.7 * tail)], 6)
    d, s_, _ = along(x, y, tl)
    f(d - 1.55 + 0.03 * s_, FUR, tone=np.clip(0.62 - 0.32 * (np.abs((s_ / 3.6) % 1 - 0.5) > 0.32), 0, 1))
    d = poly(x, y, curve([(-4.6, -14.5), (0.5, -15.5), (5.0, -11.5), (7.6, -5.5), (7.8, -0.6), (3, 0.6), (-4.8, 0.6), (-6.6, -2), (-6.4, -9)], 6, True))
    f(d, FUR, tone=np.clip(relief(d, 5, (0.5, -0.8)) + 0.10 - 0.30 * (np.abs(((x * 0.35 + y) / 3.4) % 1 - 0.5) > 0.33) * (d < -0.4), 0, 1))
    f(poly(x, y, curve([(-6.2, -13), (-3.0, -13), (-2.6, -7), (-4.4, -3), (-6.6, -6)], 5, True)), BIB, r=2, outline=0, bias=0.15)
    f(taper(x, y, (-4.4, -7), (-5.2, -0.6), 1.5, 1.1), FUR, r=2, outline=0.5, bias=0.12)
    f(ellipse(x, y, (-6.0, -0.2), 1.9, 1.1), BIB, r=1, outline=0.5, bias=0.2)
    f(ellipse(x, y, (4.2, 0.0), 2.9, 1.2), BIB, r=1, outline=0.5, bias=0.1)
    hx, hy = dict(left=(-4.6, -19.0), us=(-3.4, -19.2), up=(-4.0, -19.6), gull=(-4.8, -19.4))[head]
    q = math.radians(dict(left=0, us=0, up=16, gull=10)[head])
    u, v = (x - hx) * math.cos(q) + (y - hy) * math.sin(q), -(x - hx) * math.sin(q) + (y - hy) * math.cos(q)
    side = head != "us"
    for ex, k in ((-2.6 if side else -3.4, 0.0), (2.6 if side else 3.3, ear)):
        f(poly(u, v, [(ex - 2.1, -2.6), (ex - 0.2 + k * 1.6, -7.6 + abs(k)), (ex + 2.2, -2.8)]), FUR, tone=flat(0.72))
        f(poly(u, v, [(ex - 0.8, -3.2), (ex + 0.1 + k * 1.4, -6.0 + abs(k)), (ex + 1.2, -3.2)]), ("#d88078", "#d88078"), tone=flat(0.5), outline=0)
    d = poly(u, v, curve([(-5.2, -0.4), (-3.9, -3.7), (0, -4.7), (3.9, -3.7), (5.3, 0), (3.8, 3.4), (0, 4.4), (-3.8, 3.4)], 6, True))
    mark = (np.abs(np.abs(u + (1.6 if side else 0)) - 1.1) < 0.42) & (v < -2.0)
    f(d, FUR, tone=np.clip(relief(d, 4, (0.5, -0.8)) + 0.16 - 0.32 * mark - 0.25 * ((np.abs(v - 0.8) < 0.45) & (u > 3.2)), 0, 1))
    m = -2.9 if side else 0.0
    f(ellipse(u, v, (m, 2.2), 2.6, 1.9), BIB, r=2, outline=0, bias=0.2)
    f(ellipse(u, v, (m - (0.8 if side else 0), 0.9), 0.85, 0.65), ("#e06c70", "#ff9a94"), tone=flat(0.5), outline=0)
    for ex, w_ in (((-3.6, 0.75), (0.5, 1.15)) if side else ((-2.1, 1.1), (2.1, 1.1))):
        if eyes == "shut":
            f(np.maximum(np.abs(v + 0.6 - 0.25 * (u - ex) ** 2) - 0.38, np.abs(u - ex) - w_ - 0.4), BLACK, tone=flat(0), outline=0)
        else:
            f(ellipse(u, v, (ex, -0.9), w_, 1.35), ("#a8e058", "#e8ff90"), tone=np.clip(0.5 - v * 0.3, 0, 1), outline=0.45)
            f(ellipse(u, v, (ex - (0.3 if side else 0), -0.9), 0.5, 1.2), BLACK, tone=flat(0), outline=0)
    f(np.maximum(np.abs(y + 14.3 - 0.10 * (x + 3)) - 1.35, np.abs(x + 2.4) - 5.0), RED[1:], tone=np.clip(0.62 + 0.05 * x + 0.25 * np.sin(x * 2.0), 0, 1), outline=0.5)
    f(taper(x, y, (1.6, -13.4), (3.6, -8.4), 1.2, 1.6), RED[1:], tone=np.clip(0.60 + 0.25 * np.sin(y * 2.0), 0, 1), outline=0.5)
    c, a = figure(P, X, Y, outline=0.7, line_=(0.13, 0.04, 0.06))
    near = smooth(-7, 9, x)[..., None] * smooth(2, -20, y)[..., None]          # the tree's light on her back and her ear
    return np.clip(c * (1 + 0.16 * near) + np.array([0.09, 0.05, 0.0]) * near, 0, 1), a


FEATHER = ("#6c84a8", "#c0d0e0", "#ffffff")
SLATE = ("#40587c", "#8ca4c0", "#d0dee8")
BEAK = ("#c86c18", "#ffc040")


def gull(X, Y, at, head="left", wing=0.0):
    """On his own post, and he will not be moved off it."""
    x, y = X - at[0], Y - at[1]
    P = []
    f = lambda d, c, **o: P.append((d, c, o))  # noqa: E731
    flat = lambda v: np.full(X.shape, v, np.float32)  # noqa: E731
    for lx in (-0.6, 1.4):
        f(seg(x, y, (lx, -3.4), (lx - 0.2, 0.2)) - 0.42, BEAK, tone=flat(0.7), outline=0)
    f(poly(x, y, [(4.0, -7.0), (10.2, -4.6), (9.6, -3.4), (4.0, -3.8)]), ("#0c1428", "#38465c"), tone=flat(0.4), outline=0.4)
    f(poly(x, y, curve([(-4.2, -8.2), (-1.8, -10.4), (3.4, -8.6), (7.0, -5.4), (3.0, -3.0), (-1.6, -2.8), (-4.4, -5.2)], 6, True)), FEATHER, r=4, bias=0.12)
    if wing > 0:
        d = poly(x, y, curve([(-1.0, -9.6), (1.4, -14 - 4 * wing), (7 + 2 * wing, -18 - 3 * wing), (9.4 + wing, -15 - 2 * wing), (6.4, -10), (4.0, -6.2)], 5, True))
        f(d, SLATE, tone=np.clip(0.8 + 0.05 * (y + 12), 0, 1))
    else:
        f(poly(x, y, curve([(-1.4, -8.8), (2.8, -8.4), (7.4, -5.2), (3.0, -4.4), (-0.8, -5.6)], 6, True)), SLATE, tone=np.clip(0.60 - 0.12 * (y + 6.4), 0, 1), outline=0.4)
    (hx, hy), g, up_ = dict(left=((-4.0, -12.2), -1, 0), back=((-2.8, -12.4), 1, 0), low=((-4.8, -10.6), -1, -0.5), cry=((-3.8, -13.4), -1, 0.9), preen=((1.0, -10.2), 1, -0.7))[head]
    f(taper(x, y, (hx + 0.5, hy + 0.6), (-2.4, -7.6), 2.0, 2.5), FEATHER, tone=flat(0.86), outline=0.6)
    f(circle(x, y, (hx, hy), 2.5), FEATHER, r=2.4, bias=0.22, outline=0.6)
    bx, by = hx + g * 2.0, hy + 0.5
    f(taper(x, y, (bx, by), (bx + g * 3.4, by + 0.4 - 2.4 * up_), 0.95, 0.35), BEAK, tone=flat(0.75), outline=0.4)
    if head == "cry":
        f(taper(x, y, (bx, by + 1.0), (bx + g * 2.6, by + 0.9), 0.7, 0.3), BEAK, tone=flat(0.4), outline=0.4)
    f(circle(x, y, (hx + g * 0.8, hy - 0.5), 0.55), BLACK, tone=flat(0), outline=0)
    return figure(P, X, Y, outline=0.6, line_=(0.06, 0.09, 0.18))


def seal(X, Y, at, up_, look=-1.0, eyes="open"):
    """Somebody from below comes to see the lights. up_: how far out, 0..1."""
    x, y = X - at[0], Y - at[1]
    P = []
    f = lambda d, c, **o: P.append((d, c, o))  # noqa: E731
    flat = lambda v: np.full(X.shape, v, np.float32)  # noqa: E731
    h = 11.5 * up_
    sea_ = y - 0.5 - 0.5 * np.sin(x * 0.7)
    cols = ("#141c30", "#3c4c64", "#7c90a4", "#c8d8e0")
    if up_ > 0:
        d = poly(x, y, curve([(-5.6, 3), (-5.2, 5 - h), (-3.2, 1.2 - h), (0, 0 - h), (3.2, 1.2 - h), (5.2, 5 - h), (5.6, 3)], 6, True))
        f(np.maximum(d, sea_), cols, tone=np.clip(relief(d, 5, (0.55, -0.8)) + 0.05 - 0.3 * ((noise(x, y + h, 1.7, 5) > 0.72) & (y + h > 6)), 0, 1))
        q = look * 1.1
        f(np.maximum(union(ellipse(x, y, (q - 1.4, 7.4 - h), 2.2, 1.7), ellipse(x, y, (q + 1.4, 7.4 - h), 2.2, 1.7)), sea_), cols[1:], r=2, outline=0, bias=0.22)
        f(np.maximum(ellipse(x, y, (q, 6.0 - h), 1.3, 0.8), sea_), BLACK, tone=flat(0), outline=0)
        for ex in (-2.7, 2.7):
            c = (ex + q * 0.6, 4.3 - h)
            if eyes == "shut":
                f(np.maximum(np.maximum(np.abs(y - c[1]) - 0.4, np.abs(x - c[0]) - 1.2), sea_), BLACK, tone=flat(0), outline=0)
            else:
                f(np.maximum(circle(x, y, c, 1.25), sea_), BLACK, tone=flat(0), outline=0)
                f(np.maximum(circle(x, y, (c[0] + 0.5, c[1] - 0.5), 0.5), sea_), WHITE, tone=flat(0), outline=0)
    for r, k in ((8.0 + 1.5 * up_, 0.9), (11.5 + 2 * up_, 0.5)):
        e = np.abs(ellipse(x, y, (0, 1.4), r, r * 0.26)) - 0.42
        f(np.where((y > 0.6) | (np.abs(x) > 6), e, 9.0), ("#4c98ac", "#a8d8e0"), tone=flat(k), outline=0)
    return figure(P, X, Y, outline=0.6, line_=(0.03, 0.06, 0.13))


def keeper(X, Y, at, arm=0.0, look=0.0):
    """The keeper comes out on his gallery in oilskins, white beard and all, and swings a lantern to the boats."""
    x, y = X - at[0], Y - at[1]
    P = []
    f = lambda d, c, **o: P.append((d, c, dict(dict(outline=0.5), **o)))  # noqa: E731
    navy = ("#0c2450", "#1f4c90", "#4c88cc")
    f(poly(x, y, curve([(-2.8, 0), (-2.6, -5), (-1.4, -7.4), (1.4, -7.4), (2.8, -5), (3.0, 0)], 5, True)), navy, r=2.5)
    f(circle(x, y, (look * 0.4, -9.2), 2.2), ("#a85c48", "#f0b490", "#ffdcc0"), r=2)
    f(np.maximum(ellipse(x, y, (look * 0.5, -7.6), 2.2, 2.0), -8.6 - y), ("#a8b4c4", "#f0f4f4", "#ffffff"), r=2, outline=0)
    f(union(np.maximum(ellipse(x, y, (0, -10.4), 2.4, 2.2), y + 10.2), box(x, y, -3.3, -10.7, 3.3, -9.8, 0.4)), ("#a87010", "#f4bc28", "#fff08c"), r=1.6)
    f(circle(x, y, (look * 0.6 + 0.9, -9.0), 0.4), BLACK, tone=np.zeros(X.shape), outline=0)
    if arm > 0:
        hx, hy = 4.6 + 1.0 * math.cos(arm * 3), -6.0 - 5.4 * arm
        f(taper(x, y, (2.0, -6.2), (hx, hy), 1.2, 0.8), navy, r=1)
        f(circle(x, y, (hx + 0.6, hy + 2.6), 1.5), ("#ff9c28", "#fff4a8", "#ffffff"), tone=np.clip(1.2 - np.hypot(x - hx - 0.6, y - hy - 2.6) / 2, 0, 1), outline=0.5)
    return figure(P, X, Y, outline=0.5, line_=(0.04, 0.05, 0.13))


def lantern(X, Y, at, turn):
    """The riding light under the mizzen's boom: it hangs plumb, she does not."""
    q = math.radians(turn)
    x, y = X - at[0], Y - at[1]
    x, y = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
    flat = lambda v: np.full(X.shape, v, np.float32)  # noqa: E731
    P = [(seg(x, y, (0, 0), (0, 3.4)) - 0.55, ("#6c5438", "#c8a878"), dict(tone=flat(0.7), outline=0)),
         (box(x, y, -1.9, 3.0, 1.9, 4.2, 0.4), ("#5c3010", "#d89838", "#fff0a0"), dict(tone=np.clip(0.55 + 0.2 * x, 0, 1))),
         (box(x, y, -2.1, 4.2, 2.1, 8.2, 0.6), ("#f08020", "#ffc850", "#fffbd8", "#ffffff"), dict(tone=np.clip(1.15 - np.hypot(x, y - 6.2) / 2.6, 0, 1))),
         (box(x, y, -1.9, 8.0, 1.9, 9.1, 0.4), ("#5c3010", "#d89838", "#fff0a0"), dict(tone=np.clip(0.4 + 0.2 * x, 0, 1)))]
    return figure(P, X, Y, outline=0.6, line_=(0.16, 0.08, 0.06))


def skipper(X, Y, at, dx, mug=0.0):
    """Somebody in the wheelhouse, dark against his lamp: a cap, a pipe, a mug of something hot."""
    x0, y0, x1, y1 = at
    x, y = X - (x0 + x1) / 2 - dx, Y - y1
    d = union(circle(x, y, (0, -4.6), 1.7), box(x, y, -2.1, -6.6, 1.7, -5.4, 0.4), poly(x, y, [(-2.8, 0.5), (-2.4, -2.2), (0, -3.2), (2.4, -2.2), (2.8, 0.5)]))
    if mug:
        d = union(d, box(x, y, -3.6, -4.8, -1.8, -3.0, 0.2))
    d = np.maximum(d, box(X, Y, x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.2))
    return np.broadcast_to(rgb8("#5a2414"), X.shape + (3,)), aa(d, 0.6)


def nobody(X):
    return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)


def crisp(fn):
    """A figure's pixels are its own or the picture's, none between: a step costs less, and nothing smears."""
    def g(X, Y, k):
        rgb, a = fn(X, Y, k)
        m = F.Scene.down(a)
        c = F.Scene.down(rgb * a[..., None]) / np.maximum(m, 1e-3)[..., None]
        return up(c), up((m > 0.5).astype(np.float32))
    return g


def players(s):
    c = (236.0, 206.5)
    CP = [dict(), dict(tail=0.5), dict(tail=1.0), dict(tail=-0.5), dict(eyes="shut"), dict(ear=0.7), dict(head="us"), dict(head="us", eyes="shut"), dict(head="gull"), dict(head="gull", tail=1.0), dict(head="up"), dict(head="us", tail=1.0)]
    s.clip("cat", s.win(c[0] - 14, c[1] - 30, c[0] + 20, c[1] + 3), crisp(lambda X, Y, k: cat(X, Y, c, **CP[k])), len(CP), {
        "tail": [(1, 190), (2, 420), (1, 190), (0, 300), (3, 380), (0, 240)],
        "slow": [(1, 260), (2, 900), (1, 260), (0, 200)],
        "blink": [(4, 170), (0, 100)],
        "ear": [(5, 140), (0, 110), (5, 140), (0, 100)],
        "us": [(4, 130), (6, 1900), (7, 180), (6, 1100), (11, 380), (6, 700), (4, 130), (0, 100)],
        "gull": [(8, 1200), (9, 330), (8, 330), (9, 330), (8, 900), (0, 100)],
        "sky": [(10, 2300), (4, 140), (0, 100)]})
    g = (s.post[0] + 0.2, s.post[1] + 0.2)
    GP = [dict(), dict(head="back"), dict(head="low"), dict(head="cry"), dict(head="preen"), dict(head="cry", wing=0.4), dict(head="cry", wing=1.0)]
    s.clip("gull", s.win(g[0] - 13, g[1] - 24, g[0] + 13, g[1] + 1), crisp(lambda X, Y, k: gull(X, Y, g, **GP[k])), len(GP), {
        "look": [(1, 1500), (0, 200)],
        "preen": [(1, 260), (4, 420), (1, 160), (4, 520), (1, 200), (0, 200)],
        "peer": [(2, 1100), (0, 200)],
        "cry": [(3, 300), (0, 160), (3, 420), (0, 200)],
        "flap": [(5, 130), (6, 170), (5, 130), (6, 170), (5, 140), (3, 420), (0, 200)]})
    b = (106.0, 211.0)
    SP = [None, dict(up_=0.0), dict(up_=0.35), dict(up_=0.8), dict(up_=1.0, look=1.0), dict(up_=1.0, look=1.0, eyes="shut"), dict(up_=1.0, look=-1.0)]
    s.clip("seal", s.win(b[0] - 15, b[1] - 14, b[0] + 15, b[1] + 6), crisp(lambda X, Y, k: seal(X, Y, b, **SP[k]) if SP[k] else nobody(X)), len(SP), {
        "visit": [(1, 420), (2, 260), (3, 220), (4, 2400), (5, 170), (4, 1500), (6, 1700), (5, 170), (4, 1200), (3, 240), (2, 260), (1, 500), (0, 100)]})
    n = (235.0, 151.0)
    s.clip("lantern", s.win(n[0] - 7, n[1], n[0] + 7, n[1] + 12), crisp(lambda X, Y, k: lantern(X, Y, n, (0, 7, 13, -7, -13)[k])), 5, {
        "sway": [(0, 260), (1, 300)]})                                       # (Harbour.compile puts it into the boat)
    s.clip("noel", s.win(132, 76, 246, 188), lambda X, Y, k: nobody(X), 5, {
        "sway": [(0, 420), (1, 460), (2, 980), (1, 460), (0, 420), (3, 460), (4, 980), (3, 460)]}, hold="sway")
    z = s.panes[0]
    s.clip("skipper", s.win(z[0] - 1, z[1] - 1, z[2] + 1, z[3] + 1), crisp(lambda X, Y, k: skipper(X, Y, z, *((9, 0), (3.6, 0), (0.6, 0), (0.6, 1))[k]) if k else nobody(X)), 4, {
        "tea": [(1, 260), (2, 1700), (3, 900), (2, 1500), (3, 1100), (2, 900), (1, 260), (0, 100)]})
    k_ = (TX + 13.0, 60.4)
    KP = [None, dict(), dict(arm=0.5, look=1.0), dict(arm=1.0, look=1.0), dict(look=-1.0)]
    s.clip("keeper", s.win(k_[0] - 5, k_[1] - 16, k_[0] + 9, k_[1] + 1), crisp(lambda X, Y, k: keeper(X, Y, k_, **KP[k]) if KP[k] is not None else nobody(X)), len(KP), {
        "wave": [(4, 900), (1, 700), (2, 260), (3, 360), (2, 260), (3, 360), (2, 260), (3, 700), (2, 220), (1, 1500), (4, 900), (0, 100)]})


def oneof(*blocks):
    return [("oneof", *[len(b) for b in blocks])] + [c for b in blocks for c in b]


def times(k, block):
    return [("times", k, len(block))] + block


def story():
    play = lambda who, what, then: [("play", who, what), ("wait", then)]  # noqa: E731
    small = oneof(play("cat", "tail", 2.6), play("cat", "blink", 1.8), play("cat", "ear", 2.2), play("gull", "look", 2.6), play("cat", "slow", 2.6), play("gull", "peer", 2.4))
    a = times([3, 5], small)
    return ([("wait", 2.5)] + a + play("keeper", "wave", 2.0) + play("cat", "sky", 5.5) + a
            + play("seal", "visit", 2.2) + play("cat", "tail", 2.4) + play("cat", "us", 6.0) + play("skipper", "tea", 3.0) + a
            + oneof(play("cat", "gull", 1.6) + play("gull", "flap", 3.4), play("gull", "preen", 3.0), play("gull", "cry", 1.2) + play("cat", "gull", 3.6))
            + play("skipper", "tea", 2.0) + a + [("maybe", 60, 2)] + play("keeper", "wave", 7.5) + a)


def raw(s, path, scale=4, crop=None):
    a = np.clip(s.down(s.rgb), 0, 1)
    if crop:
        a = a[crop[1]:crop[3], crop[0]:crop[2]]
    im = Image.fromarray((a * 255).astype(np.uint8))
    im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST).save(path)


def build():
    s = scene()
    world(s)
    reflections(s)
    masks(s)
    glows(s)
    shore(s)
    lamps(s)
    water(s, True)
    lamproom(s)
    smoke(s)
    sparks(s)
    flurry(s)
    lit(s)
    sweep(s)
    water(s)
    s.frame(K.TEAL)
    s.dither, s.thrift = 0.25, 0.0                                             # (the disk has room for every pixel as it was painted)
    s.greeting("Peace on Earth", 212, 34, 24)
    players(s)
    s.script = story()
    return s


if __name__ == "__main__":
    if "raw" in sys.argv:
        s = scene()
        world(s)
        raw(s, sys.argv[2])
    else:
        s = build()
        if "look" in sys.argv:
            s.save(sys.argv[2])
            s.sheet(sys.argv[2] + "/look.png", [dict(line=0, sec=q) for q in (0.05, 1.0, 1.9, 2.6)], 2, 3)
            for n, c in (("a", (8, 20, 150, 140)), ("b", (134, 80, 312, 190)), ("c", (190, 135, 312, 232)), ("d", (8, 130, 200, 232))):
                s.sheet(sys.argv[2] + "/z%s.png" % n, [dict(crop=c, sec=0.8)], 1, 8)
            for c in s.clips_:
                q = s.small(c["win"])
                s.sheet(sys.argv[2] + "/c-%s.png" % c["name"], [dict(crop=(q[1].start, q[0].start, q[1].stop, q[0].stop), poses={c["name"]: k}) for k in range(c["poses"])], 6, 8)
            s.sheet(sys.argv[2] + "/turn.png", [dict(line=0, sec=q * MSB / 1000 + 0.01) for q in range(0, NB, 4)], 4, 2)
        else:
            s.save()
