#!/usr/bin/env python3
"""SANTA'S FLIGHT HOME - the last card of POSTCARDS (ARTISTS.md here): Christmas night, the work done, and over a sea of moonlit cloud the sleigh goes home.

They hang in the picture, and the world goes by: every bank of cloud goes past at the pace of its distance, a head of it taking the place of the next
in NF frames, so that all the sea is on one clock. The dust pours along a ribbon that begins at the runners, comes round in front of us, and goes
away down through the gap in the clouds to the last village they were at.

`python3 flight.py` builds it. While painting: `flight.py raw OUT.png [x0 y0 x1 y1 zoom]` is the painting before it has its colours; `flight.py look DIR` is the card
without the disk's thrift, and pictures of it.
"""
import math
import os
import sys

import cardkit as K
import numpy as np
from PIL import Image

import firekit as F
from firekit import (TAU, aa, along, box, circle, curve, cut, ellipse, fbm, hash2, lerp, line, melt, noise, poly, ramp, relief, rgb8, seg, smooth, steps,
                     taper, union)

INK = np.array((0.075, 0.035, 0.125), np.float32)
MOON = (90.0, 92.0, 49.0)
RIME = rgb8("#fff2d4")                               # the moon's light on an edge
AMBER = np.array((1.0, 0.62, 0.22), np.float32)
LOOK = dict(paper=K.CREAM, band=["#0e0826", "#24164e", "#40307a"], foil=K.GOLD)

SLEIGH, TILT = (86.0, 161.0), -9.0                   # the middle of its floor; how it climbs


# ====================================================================================================== a pen ==
class Fig:
    """A figure in units of its own (u forward, to the right; v down), turned and put where it is wanted. Shapes are laid on back to front, each with its dark edge,
    the moon's light from above and behind, and the lantern's from the front."""
    key = (-0.42, -0.91)

    def __init__(self, X, Y, at, turn=0.0, S=1.0, lamp=None, night=0.0):
        q = math.radians(turn)
        x, y = X - at[0], Y - at[1]
        self.S, self.at, self.q = S, at, q
        self.U, self.V = (x * math.cos(q) + y * math.sin(q)) / S, (-x * math.sin(q) + y * math.cos(q)) / S
        self.X, self.Y = X, Y
        self.rgb, self.al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        self.lamp, self.night = lamp, night

    def to(self, u, v):
        u, v = u * self.S, v * self.S
        return self.at[0] + u * math.cos(self.q) - v * math.sin(self.q), self.at[1] + u * math.sin(self.q) + v * math.cos(self.q)

    def __call__(self, d, cols, r=4.0, ol=0.85, ink=INK, bias=0.0, t=None, n=0, flat=0.0, add=0.0, amber=1.0, soft=0.6, a=1.0, key=None):
        d = d * self.S
        if ol:
            m = (aa(d - ol) * a)[..., None]
            self.rgb = self.rgb * (1 - m) + np.asarray(ink, np.float32) * m
            self.al = np.maximum(self.al, m[..., 0])
        m = (aa(d, soft) * a)[..., None]
        if isinstance(cols, np.ndarray):
            c = cols
        else:
            cols = (cols, cols) if isinstance(cols, str) else cols
            q = (relief(d, r * self.S, key or self.key, flat=flat) if t is None else t) + bias + add
            c = ramp(cols, steps(q, n, 0.4) if n else q)
        if self.night:
            c = lerp(c, c * np.array((0.55, 0.62, 0.95), np.float32) + np.array((0.02, 0.03, 0.10), np.float32), self.night)
        if self.lamp and amber:
            for lx, ly, reach, k, col in self.lamp:
                e = np.hypot(self.X - lx, self.Y - ly)
                h = relief(d, r * self.S, (0.96, 0.10), flat=flat) if t is None else 0.6
                w = np.clip(h * 1.6 - 0.35, 0, 1.2) * np.exp(-(e / reach) ** 1.5) * k * amber
                c = c + (c * 0.75 + 0.10) * np.asarray(col, np.float32) * w[..., None]
        self.rgb = self.rgb * (1 - m) + np.clip(c, 0, 1) * m
        self.al = np.maximum(self.al, m[..., 0])

    def line(self, pts, w, col, a=1.0):
        d = (line(self.U, self.V, pts) - w) * self.S
        m = (aa(d) * a)[..., None]
        self.rgb = self.rgb * (1 - m) + (rgb8(col) if isinstance(col, str) else col) * m
        self.al = np.maximum(self.al, m[..., 0])

    def rimmed(self, k=0.55):
        """The moon stands behind them: a thin bright edge along all that looks up."""
        a = self.al
        up = np.minimum(np.roll(a, 2, 0), np.roll(np.roll(a, 1, 0), 1, 1))
        e = np.clip(a - up, 0, 1) * (a > 0.5)
        self.rgb = lerp(self.rgb, np.broadcast_to(RIME, self.rgb.shape), e * k)
        return self.rgb, self.al


# ====================================================================================================== colours ==
RED = ("#3a0618", "#7a0c20", "#b81826", "#e43a30", "#ff8a66")
GOLD = ("#5e300c", "#b06c18", "#eeb03c", "#ffe48c", "#fffbe0")
FURW = ("#6a72b0", "#a8b2de", "#dfe6fa", "#ffffff")
SKIN = ("#9a4438", "#d87c5c", "#f8b48c", "#ffdcbc")
GLOVE = ("#0a2c2c", "#1a6048", "#4aa878")
BLACK = ("#120c1c", "#2c2234", "#6a5c74")
LEAF = ("#0a3426", "#167048", "#3cb068", "#a0eca0")
CANVAS = ("#33201e", "#6a4630", "#a07444", "#d8a868", "#f4d8a0")
HORN = ("#4a2c24", "#94683e", "#d8b078", "#fff0cc")
PALE = ("#7a6470", "#c0a89c", "#f0e0c8", "#fffaf0")
COATS = dict(rudolph=("#3a1820", "#7c3a24", "#b8662e", "#e49c54", "#ffd89c"),
             dasher=("#2a1824", "#583430", "#8c5c40", "#c08c60", "#f0cc9c"),
             dancer=("#2e2030", "#62483e", "#9a7656", "#ceaa80", "#f8e4c0"),
             comet=("#22162a", "#443038", "#6c5050", "#9c7c70", "#d8bca0"),
             vixen=("#2c1a20", "#6a3c2c", "#a06a40", "#d09c66", "#fcd8a4"))


def scroll(c, r0, r1, a0, a1, n=22):
    return [(c[0] + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ====================================================================================================== the sleigh ==
LIP = [(-51, -46), (-48, -37), (-41, -27), (-29, -20.5), (-12, -17), (8, -15.5), (23, -17), (34, -23), (40.5, -32), (44, -41)]
HULL = LIP + [(50, -38), (51.5, -26), (47, -11), (36, 0), (17, 4.6), (-10, 6), (-33, 4), (-45, -4), (-52, -17), (-55, -33)]
RUNNER = [(-55, 9), (-46, 15.5), (-24, 18), (12, 18), (38, 15.5), (53, 8), (60.5, -3), (59, -12), (53.5, -13.5), (51.5, -9.5)]
LAMP = (60.5, -40.0)


def sleigh_back(f):
    """What is behind those who sit in it."""
    U, V = f.U, f.V
    f(poly(U, V, curve([(-49, -44), (-40, -40), (-20, -28), (10, -24), (36, -26), (43, -38), (40, -10), (-44, -8)], 6, True)), ("#1c0614", "#46081a", "#6c1020"), r=6)


def sack(f):
    """All but empty: it lies over the back like a tired cat, one last small parcel in its mouth (somebody has kept it)."""
    U, V = f.U, f.V
    q = poly(U, V, curve([(-61, -22), (-63, -34), (-58, -46), (-50, -53), (-40, -54), (-31, -48), (-28, -36), (-32, -24), (-44, -18), (-54, -16)], 6, True))
    fold = 0.13 * np.sin((U + 45) * 0.55 + 1.2 * np.sin(V * 0.16)) + 0.07 * np.sin(U * 1.1 - V * 0.5)
    f(q, CANVAS, r=8, add=fold)
    f(box(U, V, -58.5, -36, -50.5, -27.5, 1.0), ("#5a1c1c", "#9c3a2c", "#d8705c"), r=2, ol=0, add=0.10 * np.sign(np.sin(U * 1.6) * np.sin(V * 1.6)))
    m = np.abs(box(U, V, -59.2, -36.7, -49.8, -26.8, 1.0))
    f(np.where(np.sin((U + V) * 2.6) > 0, m - 0.35, 9.0), "#f0d8a0", ol=0)


def santa(f, hand=None, face="jolly", tilt=0.0, bob=0.0, look="ahead"):
    """He sits a little turned to us. hand: where the far hand is (None: at the reins). look: "ahead", "us", "down" (at the one who sleeps)."""
    U, V = f.U, f.V
    # the far arm
    if hand is None:
        arm(f, (17, -41), (30, -34), (37.5, -33.5), 0.92, -0.16)
    # the coat, stout
    coat = poly(U, V, curve([(-11, -12), (-13, -27), (-8, -39), (2, -45.5), (13, -45.5), (21, -39), (26.5, -28), (26, -12)], 7, True))
    f(coat, RED, r=11)
    f(np.maximum(np.abs(U - 17.6 + 0.012 * (V + 26) ** 2 - 0.10 * (V + 26)) - 2.6, coat + 0.2), FURW, r=2.4, ol=0.35)
    f(np.maximum(np.abs(V + 21.6 + 0.06 * (U - 8)) - 1.7, coat + 0.2), BLACK, r=1.8, ol=0)
    f(np.abs(box(U, V, 13.2, -24.8, 19.8, -18.6, 1.0)) - 0.75, GOLD, r=1.2, ol=0.35)
    if hand is not None:
        el = (0.5 * (17 + hand[0]) + 4.0, 0.5 * (-41 + hand[1]) + 5.0)
        arm(f, (18, -40), el, hand, 0.95, -0.04, open_=True)


def arm(f, sh, el, ha, thick=1.0, bias=0.0, open_=False):
    U, V = f.U, f.V
    q = math.atan2(ha[1] - el[1], ha[0] - el[0])
    cu = (el[0] + (ha[0] - el[0]) * 0.78, el[1] + (ha[1] - el[1]) * 0.78)
    f(melt(taper(U, V, sh, el, 6.6 * thick, 5.2 * thick), taper(U, V, el, cu, 5.2 * thick, 4.3 * thick), 1.5), RED, r=5.5, bias=bias)
    n = (math.cos(q + math.pi / 2), math.sin(q + math.pi / 2))
    f(taper(U, V, (cu[0] - n[0] * 2.6, cu[1] - n[1] * 2.6), (cu[0] + n[0] * 2.6, cu[1] + n[1] * 2.6), 2.6, 2.6), FURW, r=2.6, bias=bias * 0.6, ol=0.6)
    m = (ha[0] + 1.6 * math.cos(q), ha[1] + 1.6 * math.sin(q))
    if open_:                                                                # a mitten that waves
        d = union(ellipse(U, V, m, 4.2, 3.7, math.degrees(q)), taper(U, V, m, (m[0] + 4.6 * math.cos(q - 1.1), m[1] + 4.6 * math.sin(q - 1.1)), 1.7, 1.5))
    else:
        d = union(ellipse(U, V, m, 4.1, 3.5, math.degrees(q)), taper(U, V, m, (m[0] + 2.8 * math.cos(q - 1.2), m[1] + 2.8 * math.sin(q - 1.2)), 1.6, 1.3))
    f(d, GLOVE, r=3.2, bias=bias, ol=0.7)


HEAD = (11.5, -57.5)
BIG = 1.12


def santa_head(f, face="jolly", look="ahead", tilt=0.0, bob=0.0):
    """Three quarters to the right. (0, 0) of P is between his eyes and his ear."""
    q = math.radians(tilt)
    c, s = math.cos(q), math.sin(q)
    x, y = f.U - HEAD[0], f.V - HEAD[1] - bob
    x, y = (x * c + y * s) / BIG, (-x * s + y * c) / BIG
    # the hat's bag, blown back
    f(poly(x, y, curve([(10.5, -6.5), (9.5, -13), (3, -18.5), (-6, -19.5), (-15, -17), (-21.5, -13.5), (-23, -10.5), (-19, -9.6), (-13.5, -9.0), (-10.5, -5.0), (-9, -3.5)], 7, True)), RED, r=7)
    f.line([tuple(p) for p in [(HEAD[0] + BIG * (a * c - b * s), HEAD[1] + bob + BIG * (a * s + b * c)) for a, b in ((-6, -8.5), (-8.5, -13), (-13, -14.5))]], 0.4, "#7a0c20", 0.8)
    f(circle(x, y, (-24.2, -11.5), 3.9) + (noise(x, y, 1.8, 4) - 0.5) * 1.0, FURW, r=3.4)
    # his hair and his ear
    f(ellipse(x, y, (-7.4, 1.5), 4.6, 7.0, 10) + (noise(x, y, (2, 3), 5) - 0.5) * 1.0, FURW, r=4)
    # the face
    f(poly(x, y, curve([(-7, -7), (3, -8.5), (10.6, -5.5), (12.2, 0.5), (11.4, 6), (4, 9), (-5, 8)], 7, True)), SKIN, r=8, bias=0.06)
    f(ellipse(x, y, (-6.2, 2.0), 2.2, 2.9, 8), SKIN, r=2, ol=0.5)
    f(ellipse(x, y, (-5.9, 2.2), 1.0, 1.6, 8), "#c06a50", ol=0, a=0.7)
    # the beard: one big soft wave, blown a little back
    w = [(-8.0, 3.5), (-10.4, 10), (-10.8, 17), (-6.5, 23.0), (1.0, 25.4), (8.5, 22.4), (12.8, 15), (13.6, 8), (12.6, 4.6), (8.6, 7.0), (3.0, 7.6), (-1.6, 6.2), (-4.0, 1.4), (-5.6, -2.0), (-7.4, -1.0)]
    b = poly(x, y, curve(w, 7, True))
    lock = 0.10 * np.sin(np.hypot(x - 20, y + 6) * 1.25 + 0.6 * np.sin(y * 0.5)) - 0.05
    f(b, FURW, r=8, bias=0.07, add=lock)
    # cheeks
    for cx, cy, rx in ((1.6, 4.0, 3.5), (12.0, 3.8, 1.8)):
        f(ellipse(x, y, (cx, cy), rx, 2.7), ("#e85a4c", "#ff8470", "#ffb8a0"), r=2.6, ol=0)
    # the mouth, then the moustache over it
    if face == "ho":
        f(ellipse(x, y, (8.4, 11.0), 3.2, 3.0), ("#4a0818", "#90202c"), r=2, ol=0.4)
        f(ellipse(x, y, (8.6, 12.6), 2.0, 1.2), "#f08078", ol=0)
    else:
        f(ellipse(x, y, (8.4, 9.8), 3.4, 1.9), ("#6a0c1c", "#c8403c"), r=1.5, ol=0.3)
    f(union(poly(x, y, curve([(7.8, 5.2), (3.0, 5.4), (-2.6, 8.6), (-5.0, 8.2), (-2.4, 11.6), (2.6, 10.4), (7.2, 8.8)], 6, True)), poly(x, y, curve([(8.2, 5.2), (11.4, 5.4), (14.6, 7.8), (16.2, 6.6), (15.4, 9.8), (12.0, 9.6), (8.6, 8.4)], 6, True))), FURW, r=2.4, bias=0.16, ol=0.55,
      add=0.06 * np.sin(np.hypot(x - 8, y - 2) * 2.2))
    # the nose
    f(ellipse(x, y, (8.2, 3.4), 2.9, 2.4), ("#c04c3c", "#f4806a", "#ffb8a0", "#fff0e4"), r=2.8, ol=0.5, ink=np.array((0.45, 0.12, 0.12), np.float32))
    # the eyes
    for ex, w_, near in ((3.4, 2.15, True), (10.3, 1.7, False)):
        ey = -0.7
        if face == "ho" or (face == "wink" and near) or face == "shut":
            f(np.maximum(np.abs(ellipse(x, y, (ex, ey + 1.5), w_ + 0.4, 2.3)) - 0.55, y - ey - 0.6), "#2a0e1c", ol=0)
        else:
            f(ellipse(x, y, (ex, ey), w_, 2.55), "#ffffff", ol=0.45, ink=np.array((0.30, 0.10, 0.14), np.float32), amber=0)
            gx, gy = dict(ahead=(0.8, 0.0), us=(-0.55, 0.45), down=(-0.9, 0.9))[look]
            f(ellipse(x, y, (ex + gx, ey + gy), 1.3, 1.85), "#12204c", ol=0, amber=0)
            f(circle(x, y, (ex + gx - 0.5, ey + gy - 0.8), 0.55), "#ffffff", ol=0, amber=0)
    up_ = dict(jolly=-0.5, ho=-1.2, wink=-0.9, shut=0.0).get(face, 0)
    for ex, a_, w_ in ((3.0, -10, 3.0), (10.8, 14, 2.1)):
        f(ellipse(x, y, (ex, -4.6 + up_), w_, 1.2, a_), FURW, r=1.2, ol=0.35, bias=0.2)
    # the hat's fur
    f(taper(x, y, (-9.4, -5.4), (11.6, -8.6), 3.5, 3.3) + (noise(x, y, 2.2, 7) - 0.5) * 1.1, FURW, r=3.6, bias=0.04)


SCARF = [(3, -41), (-7, -47), (-17, -54.5), (-28, -59), (-39, -59.5), (-49, -57), (-57, -57.5), (-63, -60.5)]


def scarf_path(ph, amp=1.0):
    """It streams out behind him: a wave runs down it. ph 0..1."""
    out = []
    for i, (u, v) in enumerate(SCARF):
        k = max(0, i - 2.5) / 4.5
        out.append((u + 1.2 * k * math.cos(TAU * (ph - i * 0.20)), v + amp * (1.0 + 4.2 * k) * k ** 0.5 * math.sin(TAU * (ph - i * 0.20)) if k else v))
    return curve(out, 8)


def scarf_tail(f, ph):
    """The one that is on the needles in the hearth's card: red and white, and a fringe."""
    U, V = f.U, f.V
    p = scarf_path(ph)
    d, s, side = along(U, V, p)
    L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
    half = 3.6 + 0.9 * smooth(20, L, s) + 0.5 * np.sin(s * 0.16 + 1)
    e = np.where(s < L - 0.05, d - half, np.maximum(d - half, 0) + 9)
    white = np.mod(s, 13.0) > 6.5
    tone = np.clip(0.55 - 0.50 * np.clip(side / half, -1, 1) * 1 + 0.20 * np.sin(s * 0.19 - TAU * ph + 1.2), 0, 1)
    rib = 0.07 * np.sin(s * 2.1)
    c = np.where(white[..., None], ramp(FURW, tone * 0.85 + 0.16 + rib), ramp(RED, tone * 0.85 + 0.10 + rib))
    f(e, c, ol=0.8)
    a, b = p[-2], p[-1]
    n = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    for i in range(5):
        o = (i - 2) * 1.9
        q = (b[0] - dy * o, b[1] + dx * o)
        f(taper(U, V, q, (q[0] + dx * 5.0 - 0.15 * o * dy, q[1] + dy * 5.0 + 0.7 * math.sin(TAU * (ph - 1.45) + i * 0.4)), 0.85, 0.6), RED[2:] if i % 2 else FURW[1:], r=1, ol=0.4)


def scarf_neck(f):
    U, V = f.U, f.V
    d, s, side = along(U, V, curve([(-3, -46), (2, -40), (10, -36.5), (19, -38), (24, -43)], 8))
    white = np.mod(s + 2, 10.5) > 5.2
    tone = np.clip(0.62 - 0.45 * side / 4.2, 0, 1)
    f(d - 4.2, np.where(white[..., None], ramp(FURW, tone), ramp(RED, tone)))


PATCH = [("#7a1420", "#c43030", "#f07c60"), ("#1c2c6c", "#3c5cb4", "#90b4ec"), ("#7c5818", "#d8a438", "#ffe49c"), ("#0e4838", "#2c8c60", "#90dca0"), ("#8a7c78", "#dccbb4", "#fff8e8"), ("#54245c", "#9450a0", "#d8a0dc")]


def sleeper(f, nod=0.0, yawn=0.0, eyes="shut"):
    """The youngest of the workshop, under the quilt, his head on the empty sack. nod: how far his head has sunk."""
    U, V = f.U, f.V
    hx, hy = -25.0 - 1.4 * nod, -40.5 + 1.6 * nod
    q = math.radians(-14 - 10 * nod + 12 * yawn)
    c, s = math.cos(q), math.sin(q)
    x, y = (U - hx) / 1.14, (V - hy) / 1.14
    x, y = x * c + y * s, -x * s + y * c
    # the cap, its end hanging down
    f(poly(x, y, curve([(8.5, -4.2), (6.5, -10.5), (-0.5, -14.0), (-8, -12.5), (-14, -7.0), (-17.0, 0.5), (-15.4, 1.6), (-11.4, -3.0), (-8.6, -3.2)], 7, True)), LEAF, r=5)
    f(circle(x, y, (-16.6, 2.6), 2.3), GOLD, r=2, ol=0.6)
    # ears, the near one long
    f(poly(x, y, curve([(-6.0, -1.4), (-11.0, -3.6), (-14.0, -2.4), (-11.0, 1.8), (-6.0, 2.8)], 6, True)), SKIN, r=2, ol=0.6)
    f(ellipse(x, y, (0.4, 0.4), 8.2, 7.4), SKIN, r=7, bias=0.09)
    f(poly(x, y, curve([(-7.4, -3.6), (-7.2, 0.6), (-5.0, -1.4), (-3.6, -3.4), (0, -4.6)], 5, True)), ("#7a3414", "#c8742c", "#f8b850"), r=2, ol=0)
    f(taper(x, y, (-8.6, -3.6), (8.4, -4.6), 2.2, 2.1) + (noise(x, y, 2, 9) - 0.5) * 0.7, FURW, r=2.4, ol=0.6)
    for cx in (-3.2, 6.6):
        f(ellipse(x, y, (cx, 3.2), 2.2, 1.7), "#ff6e60", ol=0, a=0.9)
    for ex, w_ in ((-1.6, 2.3), (5.4, 1.8)):
        if eyes == "shut":
            f(np.maximum(np.abs(ellipse(x, y, (ex, -0.9), w_, 2.0)) - 0.50, -0.1 - y), "#30101c", ol=0, amber=0)
        elif eyes == "half":
            f(np.maximum(ellipse(x, y, (ex, 0.4), w_ - 0.5, 1.8), 0.3 - y), "#221430", ol=0, amber=0)
            f(box(x, y, ex - w_ + 0.2, -0.3, ex + w_ - 0.2, 0.3), "#30101c", ol=0, amber=0)
        else:
            f(ellipse(x, y, (ex, 0.2), w_ - 0.5, 2.0), "#1a1030", ol=0, amber=0)
            f(circle(x, y, (ex - 0.5, -0.5), 0.6), "#ffffff", ol=0, amber=0)
    f(ellipse(x, y, (2.5, 2.3), 1.5, 1.2), ("#f08a70", "#ffd0b4"), r=1, ol=0.25, ink=np.array((0.55, 0.22, 0.20), np.float32))
    if yawn > 0:
        f(ellipse(x, y, (2.6, 5.4), 1.3 + 0.7 * yawn, 0.5 + 1.8 * yawn), ("#54101c", "#a02c34"), r=1.5, ol=0.3)
    else:
        f(np.maximum(np.abs(ellipse(x, y, (2.6, 3.4), 2.1, 1.9)) - 0.45, 4.4 - y), "#7a2420", ol=0)


def quilt(f, over_=False):
    """It comes up to his chin, and one end of it hangs down over the side (over_)."""
    U, V = f.U, f.V
    if over_:
        q = poly(U, V, curve([(-37, -26), (-31, -24), (-22, -20.5), (-13, -18.5), (-10.4, -15), (-11, -6), (-12, 0.6), (-16.5, 2.2), (-21, 0.8), (-26, 1.6), (-30.4, -0.8), (-34.4, -1.6), (-36.6, -8), (-37.6, -18)], 7, True))
    else:
        q = poly(U, V, curve([(-40, -30), (-33, -33.6), (-25, -32.4), (-15, -33.6), (-7, -29), (-5, -19), (-6, -12), (-38, -14)], 7, True))
    a, b = U + 0.10 * V + 1.0 * np.sin(V * 0.23), V - 0.20 * U + 1.2 * np.sin(U * 0.26)
    P = 7.6
    i, j = np.floor(a / P), np.floor(b / P)
    who = np.mod(i * 2 + j * 3 + (i // 3), 6).astype(int)
    fold = relief(q * f.S, 7) + 0.13 * np.sin((U + 0.2 * V) * 0.70) + 0.06
    c = np.zeros(U.shape + (3,), np.float32)
    for k, cols in enumerate(PATCH):
        c = np.where((who == k)[..., None], ramp(cols, fold), c)
    u, v = np.mod(a / P, 1) - 0.5, np.mod(b / P, 1) - 0.5                    # a star or a square in the middle of a patch
    c = np.where(((np.abs(u) + np.abs(v) < 0.24) & (np.mod(i + j, 2) == 0))[..., None], ramp(("#b8a090", "#fff0d8", "#ffffff"), fold), c)
    seam = np.minimum(np.abs(np.abs(u) - 0.5), np.abs(np.abs(v) - 0.5)) * P
    c = lerp(c, np.broadcast_to(rgb8("#fff0d8"), c.shape) * (0.45 + 0.5 * np.clip(fold, 0, 1))[..., None], 0.55 * aa(seam - 0.2, 0.9))
    f(q, c)
    if over_:
        f(np.maximum(np.abs(q + 1.0) - 1.0, -(V + 14)), ("#b8a090", "#fff0d8", "#ffffff"), t=fold, ol=0)


def hull(f):
    U, V = f.U, f.V
    q = poly(U, V, curve(HULL, 6, True))
    f(q, RED, r=9, bias=0.0)
    # a long light along its shoulder, and what the snow light throws up from below
    f(np.maximum(np.abs(q + 6.2) - 0.9, -(V + 34)), "#ff9c78", ol=0, a=0.30)
    f(np.abs(q + 3.7) - 0.55, GOLD[2:], r=1, ol=0)
    vine = [scroll((-37, -8.5), 6.4, 0.8, 190, 640), scroll((-14, -5.0), 5.0, 0.8, 20, -430), scroll((8, -4.6), 5.2, 0.8, 180, 620), scroll((32, -10.0), 6.6, 0.8, -10, -450)]
    f(union(*[line(U, V, v) for v in vine]) - 0.62, GOLD[2:], r=1, ol=0)
    for x, y in ((-25.5, -3.0), (-2.6, -1.0), (19.6, -5.4)):                 # holly berries of gold between
        f(union(circle(U, V, (x, y), 1.3), circle(U, V, (x + 2.6, y - 1.2), 0.9)), GOLD[1:], r=1, ol=0)
    f(union(line(U, V, curve(LIP, 7)) - 1.75, line(U, V, scroll((-54.4, -46.4), 3.9, 1.0, 0, -420)) - 1.4, line(U, V, scroll((48.2, -41.6), 4.2, 1.0, 180, 600)) - 1.4), GOLD, r=1.8, ol=0.7)


def runners(f):
    U, V = f.U, f.V
    f(line(U, V, [(p[0] + 5, p[1] - 4.5) for p in curve(RUNNER[:-3], 7)]) - 1.1, GOLD[:3], r=1.4, ol=0.6, bias=-0.15)
    for a, b in (((-31, 4), (-34, 17.0)), ((3, 5), (2, 18)), ((33, 0), (35.5, 16))):
        f(union(taper(U, V, a, b, 1.5, 1.3), circle(U, V, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1), 2.1)), GOLD, r=1.6, ol=0.6)
    f(union(line(U, V, curve(RUNNER, 8)) - 1.65, circle(U, V, (52.6, -9.0), 2.3)), GOLD, r=1.8, ol=0.75)


def lantern(f):
    U, V = f.U, f.V
    x, y = LAMP
    f(line(U, V, curve([(48, -44), (52, -51), (57.5, -53.5), (60.5, -51.5), (60.5, -49)], 7)) - 0.9, GOLD, r=1.1, ol=0.55)
    f(box(U, V, x - 4.2, y - 5.2, x + 4.2, y + 5.4, 1.4), ramp(["#d86a14", "#ffa42c", "#ffe078", "#fffce8"], np.clip(1.25 - np.hypot((U - x) * 1.1, V - y - 0.8) / 5.2, 0, 1)), ol=0.8, amber=0)
    for dx in (-4.0, 0, 4.0):
        f(np.maximum(np.abs(U - x - dx) - 0.42, np.abs(V - y) - 5.2), "#6a3a10", ol=0, a=1 if dx else 0.45, amber=0)
    f(poly(U, V, [(x - 5.4, y - 5.0), (x - 2.2, y - 8.6), (x + 2.2, y - 8.6), (x + 5.4, y - 5.0)]), GOLD, r=1.6, ol=0.6)
    f(box(U, V, x - 5.0, y + 4.8, x + 5.0, y + 6.8, 0.7), GOLD, r=1.2, ol=0.6)


# ====================================================================================================== the team ==
def deer(X, Y, at, S=1.0, turn=0.0, ph=0.0, who="dasher", night=0.0, ear=0.0, eye="open", nod=0.0, lamp=None, legs=True, tongue=False):
    """A reindeer at a gallop, to the right; at: the middle of its body. ph: where it is in its stride, 0..1."""
    f = Fig(X, Y, at, turn, S, lamp, night)
    U, V = f.U, f.V
    coat, a = COATS[who], TAU * ph
    dark = "#1c1020", "#3a2a34", "#7c6c70"

    def leg(hx, hy, front, q, big):
        sw, lift = math.sin(a + q), max(0.0, math.cos(a + q))
        if front:
            th = 24 + 44 * sw
            kn = th - (10 + 92 * lift)
        else:
            th = -20 + 36 * sw
            kn = th - (24 + 50 * lift)
        th, kn = math.radians(th), math.radians(kn)
        k = (hx + 9.0 * math.sin(th), hy + 9.0 * math.cos(th))
        e = (k[0] + 9.4 * math.sin(kn), k[1] + 9.4 * math.cos(kn))
        g = (e[0] + 2.4 * math.sin(kn + 0.3), e[1] + 2.4 * math.cos(kn + 0.3))
        d = melt(taper(U, V, (hx, hy), k, big, 1.75), taper(U, V, k, e, 1.7, 1.2), 1.0)
        return d, taper(U, V, e, g, 1.35, 1.9), taper(U, V, (e[0] - 1.2 * math.sin(kn), e[1] - 1.2 * math.cos(kn)), e, 1.5, 1.5)
    # the far legs
    for q in (leg(8.0, 2.5, True, 0.95, 3.0), leg(-9.0, 0.5, False, 3.95, 3.8)):
        f(q[1], dark, r=1.6, ol=0.6)
        f(q[0], coat, r=2.4, bias=-0.26, ol=0.6)
    hx, hy = 18.5, -17.5
    q = math.radians(-nod)
    R = lambda u, v: (hx + (u - hx) * math.cos(q) + (v - hy) * math.sin(q), hy - (u - hx) * math.sin(q) + (v - hy) * math.cos(q))  # noqa: E731
    big = dict(rudolph=0.80, dasher=1.0, dancer=0.92, comet=1.08, vixen=0.94)[who]

    def antler(dx, bias):
        b = [(15.0 + dx, -22.0), (11.6 + dx, -26.0), (7.0 + dx, -29.6 * 1), (4.6 + dx, -35.0), (6.8 + dx, -40.0)]
        b = [R(u, -22.0 + (v + 22.0) * big) for u, v in b]
        d = union(*[taper(U, V, b[i], b[i + 1], 1.45 - 0.18 * i, 1.28 - 0.20 * i) for i in range(4)])
        for (u0, v0), (u1, v1) in (((13.4, -24.2), (18.0, -28.2)), ((11.0, -26.8), (13.0, -33.6)), ((6.6, -30.2), (1.4, -31.6)), ((5.0, -34.4), (0.6, -38.0))):
            d = np.minimum(d, taper(U, V, R(u0 + dx, -22 + (v0 + 22) * big), R(u1 + dx, -22 + (v1 + 22) * big), 1.05, 0.55))
        f(d, HORN, r=1.5, bias=bias, ol=0.6)
    antler(4.2, -0.30)
    # the far ear
    f(melt(taper(U, V, R(17.0, -21.6), R(12.6, -25.0), 1.5, 0.7), circle(U, V, R(15.0, -23.2), 1.6), 1), coat, r=1.8, bias=-0.2, ol=0.6)
    # tail
    f(melt(ellipse(U, V, (-16.6, -6.6), 4.0, 2.3, 28), circle(U, V, (-14.4, -4.5), 2.0), 1), PALE, r=2.2, ol=0.7)
    body = poly(U, V, curve([(11.5, -7.5), (14.2, -1.5), (11.4, 5.4), (4.5, 6.6), (-4, 4.6), (-10, 5.4), (-15.0, 1.0), (-14.0, -5.6), (-7.5, -7.4), (2.5, -6.4)], 6, True))
    neck = taper(U, V, (8.5, -2.0), (17.2, -15.0), 6.4, 4.2)
    trunk = melt(body, neck, 4)
    l1, l2 = leg(9.4, 3.2, True, 0.0, 3.6), leg(-10.2, 0.4, False, 3.1, 5.0)
    for l in (l1, l2):
        f(l[1], dark, r=1.8, ol=0.7)
    whole = melt(melt(trunk, l1[0], 1.6), l2[0], 1.6)
    f(whole, coat, r=7, bias=0.04)
    # the haunch and the shoulder: a soft line, no more
    for l, c0, c1 in ((l1, (9.4, 3.2), 4.6), (l2, (-10.2, 0.4), 5.6)):
        f(np.maximum(np.abs(l[0] - 0.1) - 0.45, np.maximum(whole + 1.0, -(V - c0[1] + 3.4))), coat[0], ol=0, a=0.42)
    f(np.maximum(ellipse(U, V, (1.5, 5.9), 11.0, 2.8), trunk + 0.6), PALE, r=3, ol=0, bias=-0.16)
    ruff = poly(U, V, curve([(18.6, -12.4), (19.0, -6.0), (16.0, 0.4), (11.6, 3.2), (11.0, -2.0), (13.4, -8.0)], 5, True)) + (noise(U, V, 1.9, 3) - 0.5) * 1.8
    f(np.maximum(ruff, whole - 0.7), PALE, r=3.6, ol=0)
    if who in ("dancer", "vixen"):                                           # a few pale spots on the back
        for i in range(7):
            f(circle(U, V, (-11.5 + 2.9 * i, -3.6 + 1.5 * ((i * 5) % 3 - 1)), 0.7), PALE[2], ol=0, a=0.75)
    # harness: girth, a little cloth, the collar and its bells
    g = np.maximum(np.abs(U - 1.0 - 0.25 * V) - 1.5, trunk)
    f(g, RED[1:], t=np.clip(0.66 - V / 15, 0, 1), ol=0.35)
    f(np.maximum(box(U, V, -4.6, -12.0, 6.4, -2.4, 2.0), trunk - 0.5), RED[1:], t=np.clip(0.55 - (V + 5) / 9, 0, 1), ol=0.5)
    f(np.maximum(np.abs(box(U, V, -4.6, -12.0, 6.4, -2.4, 2.0) + 1.2) - 0.45, trunk - 0.4), GOLD[2:], r=1, ol=0)
    c0, c1 = (8.4, -10.8), (15.6, 2.6)
    f(np.maximum(seg(U, V, c0, c1) - 1.8, whole - 0.6), RED[1:], t=np.clip(0.55 - V / 18, 0, 1), ol=0.4)
    for i in range(4):
        z = 0.16 + 0.26 * i
        f(circle(U, V, (c0[0] + (c1[0] - c0[0]) * z + 1.0, c0[1] + (c1[1] - c0[1]) * z + 0.7), 1.5), GOLD[1:], r=1.5, ol=0.45)
    # the head
    head = melt(ellipse(U, V, R(19.2, -18.6), 5.9, 5.3, 12), taper(U, V, R(21.6, -17.0), R(28.6, -13.6), 4.2, 3.4), 2.0)
    f(head, coat, r=4.8, bias=0.09)
    f(np.maximum(ellipse(U, V, R(28.2, -12.6), 5.2, 3.3, 20), head + 0.3), PALE, r=3, ol=0)
    f(np.maximum(ellipse(U, V, R(22.4, -19.4), 3.6, 3.9), head + 0.4), coat[3:], r=3, ol=0, a=0.6)   # a paler ring round the eye
    antler(0.0, 0.06)
    e0, e1 = R(15.6, -21.0), R(8.6, -22.6 - 4.6 * ear)
    d = melt(taper(U, V, e0, e1, 2.0, 0.7), circle(U, V, ((e0[0] * 0.6 + e1[0] * 0.4), (e0[1] * 0.6 + e1[1] * 0.4)), 2.5), 1.2)
    f(d, coat, r=2, ol=0.65, bias=0.05)
    f(d + 1.25, "#e89c90", ol=0, a=0.8)
    # mouth, eye, nose
    m = [R(24.0, -11.0), R(27.0, -10.2), R(30.0, -11.0)]
    f.line(curve(m, 5), 0.42, "#4a2030", 0.9)
    if tongue:
        f(ellipse(U, V, R(27.4, -9.0), 1.7, 2.2), ("#c03850", "#ff8c98"), r=1.4, ol=0.35)
    e = R(22.0, -19.2)
    if eye == "shut":
        f(np.maximum(np.abs(circle(U, V, (e[0], e[1] - 0.6), 2.0)) - 0.5, e[1] - 0.5 - V), "#1c0c1c", ol=0)
    elif eye == "happy":
        f(np.maximum(np.abs(circle(U, V, (e[0], e[1] + 1.2), 2.0)) - 0.5, V - e[1] - 0.6), "#1c0c1c", ol=0)
    else:
        f(ellipse(U, V, e, 2.2, 2.8), "#fffaf0", ol=0.45)
        f(ellipse(U, V, (e[0] + 0.6, e[1] + 0.15), 1.5, 2.05), "#1c1026", ol=0)
        f(circle(U, V, (e[0] + 0.1, e[1] - 0.9), 0.65), "#ffffff", ol=0)
        f.line(curve([R(19.2, -21.4), R(21.4, -22.9), R(24.2, -21.8)], 5), 0.42, coat[0])
    n = R(31.6, -15.0)
    if who == "rudolph":
        t_ = np.clip(1.12 - np.hypot(U - n[0] + 0.6, V - n[1] + 0.8) / 4.0, 0, 1)
        f(circle(U, V, n, 3.0), ramp(["#a80c1c", "#ff2420", "#ff7a5c", "#fff4e8"], t_), ol=0.45, ink=np.array((0.36, 0.02, 0.06), np.float32), amber=0)
    else:
        f(ellipse(U, V, n, 2.1, 1.7, 14), ("#140c18", "#3a2c38", "#a090a0"), r=1.6, ol=0.35)
    if who == "vixen":                                                       # a sprig of holly behind her ear
        for w_, z in ((-28, -1.0), (28, 1.6)):
            f(ellipse(U, V, R(14.4 + z, -23.6), 2.6, 1.1, w_), LEAF[1:], r=1.2, ol=0.35)
        f(circle(U, V, R(15.0, -23.2), 1.1), ("#a01020", "#ff5040"), r=1, ol=0.3)
    f.rimmed(0.5)
    f.nose, f.collar = f.to(*n), f.to(10.5, -7.5)
    f.trace = f.to(-3.0, 0.8)
    return f


#        who, at, size, phase of its stride, how much the night has of it
TEAM = [("comet", (187, 131), 1.06, 0.55, 0.42), ("dasher", (173, 145), 1.14, 0.05, 0.0),
        ("dancer", (236, 109), 1.00, 0.30, 0.38), ("vixen", (222, 122), 1.07, 0.80, 0.0),
        ("rudolph", (270, 98), 1.04, 0.42, 0.0)]


def lamps():
    f = Fig(np.zeros((2, 2), np.float32), np.zeros((2, 2), np.float32), SLEIGH, TILT)
    return [(*f.to(*LAMP), 46.0, 0.85, AMBER)]


def crew(X, Y, k=0, ph=0.0, **p):
    """Sleigh and all. -> colour, coverage."""
    f = Fig(X, Y, SLEIGH, TILT, 1.0, lamps())
    runners(f)
    sleigh_back(f)
    sack(f)
    scarf_tail(f, ph)
    santa(f, p.get("hand"))
    scarf_neck(f)
    santa_head(f, p.get("face", "jolly"), p.get("look", "ahead"), p.get("tilt", 0.0), p.get("bob", 0.0))
    sleeper(f, p.get("nod", 0.0), p.get("yawn", 0.0), p.get("eyes", "shut"))
    quilt(f)
    hull(f)
    quilt(f, True)
    arm(f, (3, -38), (15, -27.5), (31, -30.5))
    lantern(f)
    f.rimmed(0.5)
    return f.rgb, f.al


def reins(X, Y, swing=0.0):
    f = Fig(X, Y, SLEIGH, TILT)
    c, a = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    h = f.to(34, -31)
    for (who, at, S, ph, night), sag in zip(TEAM, (3, 6, 4, 7, 4)):
        q = (at[0] + 9 * S, at[1] - 12 * S)
        p = curve([h, ((h[0] + q[0]) / 2, (h[1] + q[1]) / 2 + sag + swing * (1 if sag > 5 else 0.6)), q], 9)
        d = line(X, Y, p)
        c, a = lerp(c, rgb8("#1c0c1c"), aa(d - 0.8, 0.8) * 0.5), np.maximum(a, aa(d - 0.8, 0.8) * 0.5)
        m = aa(d - 0.38, 0.7)
        c, a = lerp(c, rgb8("#c87848" if not night else "#8a5048"), m), np.maximum(a, m)
    return c, a


REACH = (34, 48, 44, 32)                             # how far a reindeer reaches from its middle: left, up, right, down
_kept = {}


def one(s, i, beat=0.0, **p):
    """The i-th of the team, painted once a pose. -> window, colour, coverage."""
    key = (i, round(beat, 4), tuple(sorted(p.items())))
    if key not in _kept:
        who, at, S, ph, night = TEAM[i]
        w = s.win(at[0] - REACH[0] * S, at[1] - REACH[1] * S, at[0] + REACH[2] * S, at[1] + REACH[3] * S)
        q = dict(eye=("open", "happy", "open", "open", "open")[i], tongue=who == "dasher")
        q.update(p)
        f = deer(*s.grid(w), at, S, -16.0, ph + beat, who, night, lamp=lamps(), **q)
        _kept[key] = w, f.rgb, f.al, f
    return _kept[key]


class Players:
    """Everybody, on a glass of their own over the picture: in any pose of any of them."""

    def __init__(self, s):
        self.s = s
        self.cw = s.win(8, 66, 156, 194)
        self.home = crew(*s.grid(self.cw))
        self.tie = reins(*s.grid())

    def glass(self, w, poses=None, party=None, swing=None):
        """A window with all of them in it. poses: {who in TEAM: arguments}; party: crew()'s; -> colour (times coverage), coverage."""
        s = self.s
        C, A = np.zeros((s.H, s.W, 3), np.float32), np.zeros((s.H, s.W), np.float32)

        def lay(w1, c, a):
            C[w1] = C[w1] * (1 - a[..., None]) + c * a[..., None]
            A[w1] = 1 - (1 - A[w1]) * (1 - a)
        lay(s.all, *(self.tie if swing is None else reins(*s.grid(), swing)))
        for i in range(len(TEAM)):
            q = one(s, i, **(poses or {}).get(i, {}))
            lay(*q[:3])
        if party is None:
            lay(self.cw, *self.home)
        else:                                                                # (only what is looked at is painted again)
            lay(self.cw, *self.home)
            a = (slice(max(w[0].start, self.cw[0].start), min(w[0].stop, self.cw[0].stop)), slice(max(w[1].start, self.cw[1].start), min(w[1].stop, self.cw[1].stop)))
            C[a], A[a] = 0, 0
            C2, A2 = self.under(a)
            c, al = crew(*s.grid(a), **party)
            C[a], A[a] = C2 * (1 - al[..., None]) + c * al[..., None], 1 - (1 - A2) * (1 - al)
        return C[w], A[w]

    def under(self, w):
        """The same without the sleigh."""
        s = self.s
        if not hasattr(self, "_u"):
            C, A = np.zeros((s.H, s.W, 3), np.float32), np.zeros((s.H, s.W), np.float32)
            for q in [(s.all, *self.tie)] + [one(s, i)[:3] for i in range(len(TEAM))]:
                a = q[2]
                C[q[0]] = C[q[0]] * (1 - a[..., None]) + q[1] * a[..., None]
                A[q[0]] = 1 - (1 - A[q[0]]) * (1 - a)
            self._u = C, A
        return self._u[0][w], self._u[1][w]


# ====================================================================================================== the night ==
def sky(s):
    X, Y = s.grid()
    t = Y / 160 + 0.05 * (fbm(X, Y, (90, 30), 4, 3) - 0.5)
    c = ramp(["#0a0826", "#120e38", "#1b1850", "#28266c", "#3a3c8c", "#5058a8"], t)
    mx, my, mr = MOON
    r = np.hypot(X - mx, Y - my)
    c = c + (1 - c) * rgb8("#8c94dc") * (0.55 * np.exp(-np.maximum(r - mr, 0) / 26))[..., None]
    c = c + (1 - c) * rgb8("#c8b8dc") * (0.35 * np.exp(-np.maximum(r - mr, 0) / 7))[..., None]
    s.paint(s.all, c)
    # the moon: huge and soft, its seas faint
    d = r - mr
    x, y = (X - mx) / mr, (Y - my) / mr
    seas = smooth(0.50, 0.66, fbm(x + 3, y + 1, (0.62, 0.55), 12, 4)) * smooth(1.0, 0.75, np.hypot(x, y))
    m = 0.93 - 0.16 * np.hypot(x + 0.25, y + 0.3) ** 2 - 0.34 * seas
    s.paint(s.all, ramp(["#8c86b8", "#c4b4cc", "#ecd8c8", "#fff0d0", "#fffbec"], m), aa(d, 1.2))


# ====================================================================================================== the sea of cloud ==
NF, MS = 20, 110                                     # frames of the world's loop, ms each: everything that streams is on it
TOP, FOOT = 126, 232                                 # the lines the sea has
SEA = ("#120c34", "#1f1a56", "#332f82", "#4c55aa", "#7088cf", "#9db8ee", "#d2e2ff", "#fbfdff")
LIT = ("#240e30", "#5a2444", "#a04c38", "#d88430", "#f8b440", "#ffd870", "#fff0b0", "#fffbe8")
ROSE = ("#190d38", "#34195a", "#623674", "#a05a80", "#d08a88", "#f0bc9c", "#ffe4c8", "#fff8ee")
GAP = (240.0, 188.0)                     # where one sees down to the world


def hump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


# a bank of it: how near; the middle of it and half its height, at x. They stand still, and what they are made of goes by
BANKS = [
    (0.27, lambda x: 147.0 + 2.0 * np.sin(x / 23.0) - 4.0 * hump(x, 293, 20), lambda x: 3.0 + 5.5 * hump(x, 296, 22) + 3.0 * hump(x, 20, 20)),
    (0.24, lambda x: 151.5 - 1.0 * np.sin(x / 31 + 1), lambda x: 3.6 + 0 * x),
    (0.32, lambda x: 156.5 - 1.6 * np.sin(x / 43 + 4) - 2 * hump(x, 60, 30), lambda x: 4.8 + 0.8 * np.sin(x / 27)),
    (0.44, lambda x: 163.0 - 2.4 * np.sin(x / 52 + 2.2) - 2 * hump(x, 296, 30), lambda x: 6.8 + 1.2 * np.sin(x / 33 + 1)),
    (0.62, lambda x: 173.0 - 3.6 * np.sin(x / 60 + 0.6) + 1 * hump(x, 232, 40), lambda x: 9.6 + 1.6 * np.sin(x / 41 + 2) - 13 * np.exp(-((x - 240) / 48) ** 4)),
    (0.90, lambda x: 189.0 - 5.0 * np.sin(x / 70 + 3.6) - 5 * hump(x, 318, 40), lambda x: 14.0 + 2.4 * np.sin(x / 50 + 4) - 18 * np.exp(-((x - 243) / 56) ** 4)),
    (1.30, lambda x: 216.0 - 6.0 * np.sin(x / 64 + 5.4) - 7 * hump(x, 312, 26) + 11 * hump(x, 240, 48), lambda x: 20.0 + 3 * np.sin(x / 47 + 1) - 4 * hump(x, 240, 40)),
]
APART = 25.0                                         # from a head of it to the next but one, in the nearest but one bank


class Sea:
    """Its tones, 0..1, and how gold it is, for every pixel and frame."""

    def __init__(self, s):
        self.s, self.w = s, s.win(0, TOP, 320, FOOT)
        X, Y = self.X, self.Y = s.grid(self.w)
        self.bumps = []
        for j, b in enumerate(BANKS):
            c = 9.5 * b[0] ** 0.8 + 2
            self.bumps.append([(fbm(X, Y, (c * (1.5 if j < 4 else 1), c * 0.8), q + j, 3) - 0.5) * (1.5 if j < 4 else 0.95) for q in (3, 18)])

    def bank(self, j, k):
        sc, yc, Rf = BANKS[j]
        X, Y, P = self.X, self.Y, APART * sc
        z = np.full(X.shape, -1e3, np.float32)
        nx, ny, al, z2 = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X), z.copy()
        off = (j * 0.37) % 1
        for i in range(-6, int(2 * 340 / P) + 6):
            x = (i / 2 + off - k / NF) * P
            R = float(Rf(x)) if -30 * sc - 4 < x < 324 + 30 * sc else 0
            if R < 2.2:
                continue
            q = i % 2
            a = x * 0.05 / sc + q * math.pi + j
            y, r, up = float(yc(x)) + 0.40 * R * math.sin(a), R * (0.88 + 0.18 * math.sin(a * 1.7 + 1 + q)), 0.38 * R * math.cos(a)
            sl = (slice(max(0, int((y - r * 1.3 - TOP) * 2)), max(0, int((y + r * 1.3 - TOP) * 2) + 2)), slice(max(0, int((x - r * 1.3) * 2)), max(0, int((x + r * 1.3) * 2) + 2)))
            if not X[sl].size:
                continue
            u, v = (X[sl] - x) / r + self.bumps[j][0][sl], (Y[sl] - y) / r + self.bumps[j][1][sl]
            d = u * u + v * v
            h = np.where(d < 1, np.sqrt(np.maximum(1 - d, 0)) * r + up, -1e3)
            on = h > z[sl]
            z2[sl] = np.where(on, z[sl], np.maximum(z2[sl], h))
            nx[sl], ny[sl], z[sl] = np.where(on, u, nx[sl]), np.where(on, v, ny[sl]), np.where(on, h, z[sl])
            al[sl] = np.maximum(al[sl], smooth(1.0, 0.86, np.sqrt(d)))
        return nx, ny, np.exp(-np.minimum(z - z2, 50) / (1.6 * max(sc, 0.5))), al

    def frame(self, k, below, gold):
        """below: the tone of what lies under it all; gold: where the dust's light falls. -> tone, gold, how much of the pixel is cloud"""
        X, Y = self.X, self.Y
        T, W, A = below.copy(), 0.55 * gold, np.zeros_like(X)
        for j, (sc, yc, Rf) in enumerate(BANKS):
            nx, ny, fold, al = self.bank(j, k)
            R0 = Rf(X)
            low = np.clip((Y - yc(X)) / np.maximum(R0, 1), -1.3, 1.7)
            al = np.maximum(al, smooth(0, 0.35, low) * smooth(1.7, 1.0, low) * smooth(2.5, 5, R0)) * smooth(1.72, 0.9, low)
            side = np.clip((X - MOON[0]) / 110, -0.8, 1)
            t = 0.47 - 0.28 * nx * side - 0.34 * ny - 0.23 * low - 0.13 * fold
            t = t * (0.74 + 0.36 * hump(X, MOON[0] + 10, 100)) + 0.02
            far = 1 - smooth(0.22, 0.7, sc)
            t = t * (1 - 0.35 * far) + 0.20 * far * (0.7 + 0.5 * hump(X, MOON[0] + 10, 100))
            T, A = T + (t - T) * al, np.maximum(A, al)
            W = W + (gold * np.clip(0.80 - 0.5 * ny - 0.35 * fold, 0.1, 1.2) - W) * al
        return T - 0.10 * W, np.clip(W, 0, 1), A


def tinted(t, w):
    """From the moon's blue to the dust's gold, by way of rose."""
    a, b, c = ramp(SEA, t), ramp(ROSE, t), ramp(LIT, t)
    w = np.asarray(w, np.float32)
    return np.where((w < 0.45)[..., None], lerp(a, b, np.clip(w / 0.45, 0, 1)), lerp(b, c, np.clip((w - 0.45) / 0.45, 0, 1)))


def histories(T, W, n, x, y, gain=2.2):
    """n histories of tone and gold for the pixels (pixels, frames), and every pixel one of the two that it lies between, by a dither (harbour.py's `shared`); a mean is
    taken of tones and not of colours, so that no grey comes between white and violet."""
    P = tinted(T, W)
    L = F.oklab(P).reshape(len(P), -1) / math.sqrt(T.shape[1])
    move = (P.max(1) - P.min(1)).max(-1)
    cen = F.kmeans(L, n, limit=12000, weight=0.25 + move)
    a = F.assign(L, cen)
    m = [np.stack([q[a == k].mean(0) if (a == k).any() else q[0] * 0 for k in range(len(cen))]) for q in (T, W)]
    e = L - cen[a]
    b = F.assign(L + gain * e, cen)
    v = cen[b] - cen[a]
    q = (e * v).sum(-1) / np.maximum((v * v).sum(-1), 1e-9)
    q0 = 0.5 / (1 + gain)
    f = np.clip((q - q0) / (0.5 - q0), 0, 1) * 0.5
    far = np.sqrt((v * v).sum(-1))
    a = np.where((b != a) & (far < 1.25 * np.median(far[b != a])) & (q > 0.14) & (f > F.BAYER4[y % 4, x % 4]), b, a)
    return tinted(m[0], m[1])[a]


def shared(P, n, x, y, gain=2.2):
    """The same for colours (pixels, frames, 3)."""
    L = F.oklab(P).reshape(len(P), -1) / math.sqrt(P.shape[1])
    cen = F.kmeans(L, n, limit=12000)
    a = F.assign(L, cen)
    mean = np.stack([P[a == k].mean(0) if (a == k).any() else P[0] * 0 for k in range(len(cen))])
    e = L - cen[a]
    b = F.assign(L + gain * e, cen)
    v = cen[b] - cen[a]
    q, q0 = (e * v).sum(-1) / np.maximum((v * v).sum(-1), 1e-9), 0.5 / (1 + gain)
    f = np.clip((q - q0) / (0.5 - q0), 0, 1) * 0.5
    return mean[np.where((b != a) & (q > 0.14) & (f > F.BAYER4[y % 4, x % 4]), b, a)]


def rim_shadow():
    """The shadow that cardkit's frame throws on the picture, 0..1, for what is worked out before it is there."""
    X, Y = np.meshgrid(np.arange(320) + 0.5, np.arange(240) + 0.5)
    d = -box(X, Y, 0, 0, 320, 240, 7.0) - K.EDGE
    return (0.55 * np.exp(-np.maximum(d, 0) / 2.6) + 0.30 * np.exp(-np.maximum(d, 0) / 9.0)).astype(np.float32)


def up2(a):
    return np.repeat(np.repeat(a, 2, 0), 2, 1)


def play(s, group, w, frames, mask, n, ms=MS, over_=False):
    """Pictures of a window's own pixels (frames, h, w, 3) as a run of n colours. mask: (240, 320), where."""
    s.paint(w, up2(frames[0]), up2(mask[s.small(w)].astype(np.float32)))
    s.animate(group, w, lambda X, Y, k: (up2(frames[k]), np.ones(X.shape, np.float32)), len(frames), n, ms, free=mask, over=over_)


# ====================================================================================================== the ribbon of dust ==
WAKE = [(44, 181), (30, 185), (19, 192), (15.5, 201), (23, 210), (42, 216), (72, 218), (108, 214.5), (144, 208), (176, 201), (204, 195.5), (226, 192.0), (244, 189.5)]


def wake(X, Y):
    """-> how far along it (its own steps, which grow short as it goes away), how far across (-1..1 its edges), how wide."""
    p = curve(WAKE, 12)
    d, s, side = along(X, Y, p)
    L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
    f = s / L
    wide = np.interp(f, [0, 0.06, 0.16, 0.30, 0.5, 0.75, 1.0], [2.5, 5.5, 9.0, 10.5, 8.0, 4.2, 1.2])
    pace = np.interp(f, [0, 0.3, 0.5, 0.75, 1.0], [1.0, 1.25, 1.0, 0.6, 0.3])
    ss = np.linspace(0, L, 400)
    way_ = np.cumsum(1 / np.interp(ss / L, [0, 0.3, 0.5, 0.75, 1.0], [1.0, 1.25, 1.0, 0.6, 0.3])) * L / 400
    return np.interp(s, ss, way_), np.where(side < 0, -d, d) / wide, wide, f


def raw(s, path, crop=None, zoom=3):
    a = np.clip(s.down(s.rgb), 0, 1)
    if crop:
        a = a[crop[1]:crop[3], crop[0]:crop[2]]
    im = Image.fromarray((a * 255).round().astype(np.uint8))
    im.resize((im.size[0] * zoom, im.size[1] * zoom), 0).save(path)


DUST = ("#7a3414", "#c06a1c", "#f0a430", "#ffd45c", "#fff0a4", "#ffffff")


def ribbon(s, X, Y):
    """-> the pixels it has, and pictures of them: dust in grains, thick in the middle, streaming."""
    x, y = s.down(X), s.down(Y)
    way_, side, wide, f = wake(x, y)
    grain, late = hash2(np.floor(x), np.floor(y), 3), hash2(np.floor(x), np.floor(y), 8)
    thick = np.clip(1.05 - np.abs(side) ** 1.3, 0, 1) * np.interp(f, [0, 0.05, 0.3, 0.8, 1.0], [0.55, 0.9, 1.0, 1.0, 0.9])
    # it runs in strands that wind about each other
    strand = 0.5 + 0.5 * np.cos(side * 5.2 + 1.5 * np.sin(way_ / 17.0))
    on = (thick * (0.35 + 0.65 * strand) > 0.10 + 0.72 * grain) & (side ** 2 < 1.7) & (f < 0.995)
    fr = []
    for k in range(NF):
        ph = way_ / 30.0 - k / NF + 0.18 * (late - 0.5) + 0.12 * side
        wave = 0.5 + 0.5 * np.cos(TAU * ph)
        fine = 0.5 + 0.5 * np.cos(TAU * (way_ / 15.0 - 2 * k / NF + 0.5 * late + 0.3 * strand))
        fr.append(ramp(DUST, 0.16 + 0.34 * thick * strand + 0.36 * wave ** 2 + 0.20 * fine ** 2 - 0.10 * grain))
    return on, np.stack(fr)


def glints(s, seat, back, name, spots, n, near_=False):
    """Small stars that come and go where the stream carries them: (x, y, when, size). back: a picture (240, 320, 3) of what is there when they are gone."""
    lab = np.full((240, 320), -1, np.int32)
    lv = np.zeros((240, 320), np.float32)
    for x, y, t, z in spots:
        x, y = int(x), int(y)
        q = [(0, 0, 1.0)] + ([(d, 0, 0.6) for d in (-1, 1)] + [(0, d, 0.6) for d in (-1, 1)] if z > 0 else []) + ([(d, 0, 0.3) for d in (-2, 2)] + [(0, d, 0.3) for d in (-2, 2)] if z > 1 else [])
        if (lab[max(0, y - 3 - z):y + 4 + z, max(0, x - 3 - z):x + 4 + z] >= 0).any() and near_:
            continue
        if not all(0 <= y + b < 240 and 0 <= x + a < 320 and seat[y + b, x + a] and lab[y + b, x + a] < 0 for a, b, _ in q):
            continue
        for a, b, v in q:
            lab[y + b, x + a], lv[y + b, x + a] = int(t * NF) % NF, v
    fr = []
    for k in range(NF):
        age = np.mod(k - lab, NF)
        up_ = np.interp(age, [0, 1, 2, 3, 5, 7, NF - 1, NF], [0.55, 1.0, 1.0, 0.55, 0.2, 0, 0, 0.55])
        a = np.where(lv < 0.9, np.clip((up_ - (1 - lv) * 0.75) / 0.6, 0, 1), up_)
        if near_:
            a = np.where(a > 0.45, 0.6 + 0.4 * a, 0)
        c = lerp(np.broadcast_to(rgb8("#ffc850"), lab.shape + (3,)), rgb8("#ffffff"), np.clip(a * lv * 1.2, 0, 1))
        fr.append(lerp(back, c, a))
    play(s, name, s.all, np.array(fr, np.float32), lab >= 0, n, over_=True)
    return lab >= 0


def land(X, Y):
    """The world, far below: snowy fields, woods, a river with the moon in it. -> tone, gold."""
    x, y = X - GAP[0], Y - GAP[1]
    t = 0.36 + 0.10 * (noise(X, Y, (21, 4.4), 5) - 0.5) + 0.05 * smooth(-16, 14, y)
    wood = smooth(0.53, 0.57, fbm(X, Y, (17, 4.8), 47, 3))
    t = np.where(wood > 0.5, 0.13 + 0.08 * noise(X, Y, (2.4, 1.6), 9), t)
    ry = [(-70, 15), (-44, 11.0), (-22, 10.5), (-4, 6.0), (-10, 1.6), (-28, -1.4), (-24, -5.6), (2, -7.0), (26, -8.6), (60, -13)]
    d, s_, _ = along(X, Y, curve([(GAP[0] + a, GAP[1] + b) for a, b in ry], 8))
    half = np.interp(y, [-13, 0, 15], [0.6, 1.3, 2.6])
    t = np.where(d < half, 0.64 + 0.14 * np.sin(s_ * 0.5), np.where(d < half + 1.0, 0.16, t))
    g = np.zeros_like(t)
    for a, b, k in HAMLETS:
        g = np.maximum(g, 0.85 * k ** 0.5 * np.exp(-((x - a) / (8.5 * k)) ** 2 - ((y - b) / (3.6 * k)) ** 2))
    return t + 0.06 * g, g


HAMLETS = [(10, 1.0, 1.0), (-38, 4.0, 0.7), (37, -4.0, 0.85), (-6, -10.0, 0.6), (32, 8.5, 0.75)]


def homes(rng):
    """Their windows: x, y."""
    out = []
    for a, b, k in HAMLETS:
        for i in range(int(16 * k)):                                         # in little streets, a gap between door and door
            out.append((int(GAP[0] + a + 2 * (i % 6 - 2.5) * k + rng.integers(0, 2)), int(GAP[1] + b + 2 * (i // 6 - 1) * k + 0.5)))
    return list(dict.fromkeys(out))


def stars(s, clear):
    """clear: (240, 320) where there is nothing but sky."""
    rng = np.random.default_rng(12)
    pic = s.down(s.rgb)
    N = 24
    move, still = [], []
    for i in range(330):
        x, y = int(rng.uniform(10, 310)), int(rng.uniform(10, 148) ** 1.0)
        b = rng.uniform(0, 1) ** 2.2
        if rng.uniform() > 1.15 - y / 170 or math.hypot(x - MOON[0], y - MOON[1]) < MOON[2] + 8 + 22 * (1 - b):
            continue
        if box(np.float32(x), np.float32(y), 52, 14, 268, 42, 5) < 0 and b > 0.10:
            continue
        z = 1 if b > 0.55 else 0
        if math.hypot(x - 295, y - 74) < 15:
            continue
        q = [(x, y)] + [(x + a, y + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))] * z
        if not all(clear[c, a] for a, c in q):
            continue
        (move if b > 0.24 else still).append((x, y, b, z, rng.uniform()))
        for a, c in q:
            clear[c, a] = False
    for x, y, b, z, ph in still:
        s.paint(s.win(x, y, x + 1, y + 1), rgb8("#b4bcf4"), 0.22 + 1.6 * b)
    lab, lv = np.full((240, 320), -1.0, np.float32), np.zeros((240, 320), np.float32)
    for x, y, b, z, ph in move:
        lab[y, x], lv[y, x] = ph, 0.55 + 0.45 * b
        if z:
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                lab[y + c, x + a], lv[y + c, x + a] = ph, 0.28 * b
    fr = []
    for k in range(N):
        tw = 0.45 + 0.55 * np.cos(TAU * (k / N - np.round(lab * 4) / 4)) ** 2 * (0.6 + 0.4 * np.cos(TAU * (k / N - np.round(lab * 4) / 4)))
        fr.append(lerp(pic, rgb8("#f0f2ff"), np.clip(lv * tw * 1.15, 0, 1)))
    s.paint(s.all, up2(fr[0]), up2((lab >= 0).astype(np.float32)))
    s.animate("stars", s.all, lambda X, Y, k: (up2(fr[k]), np.ones(X.shape, np.float32)), N, 6, 130, free=lab >= 0)


def veils(s, clear):
    """High and thin, long breaths of it go by under the stars, half as fast as the farthest of the sea."""
    X, Y = np.meshgrid(np.arange(320) + 0.5, np.arange(240) + 0.5)
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    pic = s.down(s.rgb)
    r = np.hypot(X - MOON[0], Y - MOON[1])
    here = smooth(58, 92, Y + 0.10 * (X - 160) + 9 * np.sin(X / 47)) * smooth(MOON[2] + 1, MOON[2] + 5, r)
    slope = Y - 0.13 * (X - 160) + 2.5 * np.sin(X / 38)
    row = slope / 13.0
    j = np.floor(row)
    v = np.abs(row - j - 0.5) * 2                                            # 0 in the middle of a streak
    ph = X / 74.0 + 0.41 * j + 0.10 * np.sin(slope * 0.9) + 0.10 * (fbm(X, Y, (22, 3.0), 77, 3) - 0.5) * 4
    fr = []
    for k in range(NF):
        u = np.mod(ph + k / NF, 1.0) - 0.5
        a = np.clip(1.25 - np.hypot(u / 0.40, v / 0.95) ** 1.5, 0, 1) * here
        fr.append(lerp(pic, rgb8("#a4aef0"), 0.40 * a))
    n, (lx, ly) = one(s, 4)[3].nose, lamps()[0][:2]                            # but what the two lights fall on is theirs
    mine = np.minimum(np.hypot(X - n[0], Y - n[1]) / 26.0, np.hypot(X - lx, Y - ly) / 26.0)
    mask = clear & (here > 0.15) & (Y < 150) & (mine > 0.72 + 0.45 * hash2(np.floor(X), np.floor(Y), 3))
    fr = np.array(fr, np.float32) * (1 - 0.9 * rim_shadow())[..., None]
    yy, xx = np.nonzero(mask & ((fr.max(0) - fr.min(0)).max(-1) > 0.04))
    P = fr[:, yy, xx].transpose(1, 0, 2)
    fr[:, yy, xx] = shared(P, 14, xx, yy).transpose(1, 0, 2)
    on = np.zeros((240, 320), bool)
    on[yy, xx] = True
    play(s, "veil", s.all, fr, on, 11, 2 * MS)


# ====================================================================================================== the players ==
BEATS, STRIDE = 6, 110


def company(s):
    """Who moves, and how. A clip has the pixels that its poses change, no more; a pixel that two of them want is the first one's."""
    P = s.players = Players(s)
    s.who, s.swept = np.zeros((240, 320), bool), np.zeros((240, 320), bool)
    C, A = P.glass(s.all)
    s.who = s.down(A) > 0.35
    home = s.down(C), s.down(A)

    def clip(name, box_, poses, seqs, hold=None):
        """poses: the arguments of glass(), the first of them {} (home)."""
        w = s.win(*box_)
        q = [P.glass(w, **p) for p in poses]
        sw = s.small(w)
        sm = [(s.down(c), s.down(a)) for c, a in q]
        ch = np.zeros(sm[0][1].shape, bool)
        for c, a in sm[1:]:
            ch |= (np.abs(c - sm[0][0]).max(-1) > 0.03) | (np.abs(a - sm[0][1]) > 0.10)
        lost = int((ch & s.swept[sw]).sum())
        ch &= ~s.swept[sw]
        s.swept[sw] |= ch
        out = []
        for c, a in q:                                                       # crisp: a pixel is theirs or the picture's
            a1 = s.down(a)
            out.append((up2(np.clip(s.down(c) / np.maximum(a1, 1e-3)[..., None], 0, 1)), up2(((a1 > 0.45) & ch).astype(np.float32))))
        s.clip(name, w, lambda X, Y, k: out[k], len(out), seqs, hold=hold, dither=0.0)
        if lost:
            print("  clip %s: %d pixels are another's" % (name, lost))

    # The gallop is one clip, for the five of them are in front of each other everywhere, and clips keep no step with one another. Half of the team moves at a
    # time, the others half a beat later: so no step is large, and there is life in it.
    a, b = (1, 4), (0, 2, 3)
    q = [{}]
    for n in range(1, 2 * BEATS):
        q.append(dict(poses={**{i: dict(beat=((n + 1) // 2 % BEATS) / BEATS) for i in a}, **{i: dict(beat=(n // 2) / BEATS) for i in b}}))
    clip("gallop", (140, 84, 311, 178), q, {"gallop": [(n, STRIDE // 2) for n in range(2 * BEATS)]}, "gallop")
    clip("ear", (262, 50, 311, 92), [{}, dict(poses={4: dict(ear=0.8)}), dict(poses={4: dict(eye="shut")}), dict(poses={4: dict(eye="happy")})], {
        "flick": [(1, 130), (0, 110), (1, 150), (0, 100)], "blink": [(2, 160), (0, 100)], "glad": [(2, 90), (3, 1700), (2, 90), (0, 100)]})
    SC = 6
    clip("scarf", (9, 96, 66, 132), [dict(party=dict(ph=k / SC)) if k else {} for k in range(SC)], {"stream": [(k, 150) for k in range(SC)]}, "stream")
    us = dict(look="us", tilt=2.0)
    clip("santa", (62, 74, 142, 146), [{}] + [dict(party=q) for q in (
        dict(face="shut"), us, dict(us, face="wink"), dict(us, hand=(33, -56)), dict(us, hand=(38, -52), face="ho"), dict(face="ho", tilt=-3.0), dict(look="down", tilt=6.0))], {
        "blink": [(1, 150), (0, 100)],
        "wink": [(1, 120), (2, 1300), (3, 620), (2, 900), (1, 120), (0, 100)],
        "wave": [(1, 120), (2, 700), (4, 260), (5, 300), (4, 260), (5, 300), (4, 260), (5, 300), (4, 260), (2, 1100), (1, 120), (0, 100)],
        "laugh": [(6, 900), (0, 160), (6, 700), (0, 100)],
        "care": [(1, 130), (7, 2400), (1, 130), (7, 700), (0, 100)]})
    clip("sleeper", (30, 108, 78, 146), [{}] + [dict(party=q) for q in (dict(nod=0.55), dict(yawn=0.5), dict(yawn=1.0), dict(eyes="half"), dict(eyes="open"))], {
        "nod": [(1, 1500), (0, 100)],
        "yawn": [(4, 700), (2, 260), (3, 1100), (2, 260), (4, 400), (0, 600), (1, 1600), (0, 100)],
        "peep": [(4, 200), (5, 1500), (4, 260), (0, 120), (4, 160), (5, 900), (4, 300), (0, 100)]})
    clip("reins", (130, 96, 184, 142), [{}, dict(swing=1.8), dict(swing=-1.6)], {"swing": [(0, 330), (1, 330), (0, 330), (2, 330)]}, "swing")
    # a star that falls, now and then
    a, b = (176.0, 45.0), (232.0, 63.0)

    def fall(X, Y, k):
        if not k:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        at = k / 6.0
        d, s_, _ = along(X, Y, [a, b])
        L = math.dist(a, b)
        q = s_ / L
        tail = np.clip(1 - (at - q) / 0.42, 0, 1) * (q <= at + 0.01) * (1 - 0.8 * smooth(0.7, 1.0, at))
        m = aa(d - 0.35, 0.8) * tail + aa(np.hypot(X - a[0] - (b[0] - a[0]) * at, Y - a[1] - (b[1] - a[1]) * at) - 0.9) * (at < 0.9)
        base = s.rgb[s.win(170, 42, 240, 66)]
        m = np.clip(m, 0, 1)
        return lerp(base, rgb8("#fff8e0"), m), up2((s.down(m) > 0.12).astype(np.float32))
    s.clip("shoot", s.win(170, 42, 240, 66), fall, 7, {"fall": [(k, 70) for k in range(1, 7)] + [(0, 60)]}, dither=0.0)
    s.swept[42:66, 172:238] |= s.down(aa(line(*s.grid(s.win(172, 42, 238, 66)), [a, b]) - 1.6)) > 0.1
    s.who &= ~s.swept


def script(s):
    W = lambda x: ("wait", x)  # noqa: E731
    P = lambda who, what, then: [("play", who, what), W(then)]  # noqa: E731

    def oneof(*b):
        return [("oneof", *[len(q) for q in b])] + [c for q in b for c in q]
    small = oneof(P("ear", "flick", 2.4), P("santa", "blink", 2.6), P("ear", "blink", 2.2), P("sleeper", "nod", 3.0), P("shoot", "fall", 2.6))
    some = lambda a, b: [("times", [a, b], len(small))] + small  # noqa: E731
    s.script = ([W(4.0)] + P("santa", "wave", 5.5) + some(2, 4) + P("sleeper", "yawn", 2.2) + P("santa", "care", 6.0) + some(2, 4) + P("shoot", "fall", 0.9)
                + P("ear", "glad", 3.4) + some(1, 3) + P("santa", "laugh", 5.0) + some(2, 4) + P("sleeper", "peep", 4.6) + P("santa", "wink", 5.4) + some(2, 5))


def lights(s):
    """The lantern and the red nose breathe, on all that is near them: the room's fire of this card."""
    X, Y = s.grid()
    (lx, ly, *_), n = lamps()[0], one(s, 4)[3].nose
    L = np.exp(-(np.hypot(X - lx, Y - ly) / 30.0) ** 1.3)
    r = np.hypot(X - n[0], Y - n[1])
    N = np.exp(-(r / 11.0) ** 1.15)
    bright = s.down(s.rgb).mean(-1)
    s.maps = dict(lantern=L * 0.55, nose=N * 0.75)

    def relight(mood, glow, rgb, win):
        if not glow:
            return rgb
        a, b = s.maps["lantern"][win][..., None], s.maps["nose"][win][..., None]
        rgb = lerp(rgb, rgb * np.array((1.55, 1.18, 0.62), np.float32) + np.array((0.24, 0.12, 0.0), np.float32), a[..., 0])
        return rgb + (rgb * 0.45 + 0.24) * np.array((1.0, 0.10, 0.12), np.float32) * b
    s.relight = relight
    s.flicker(levels=(1, 2, 3, 5, 6, 8, 8, 7, 6, 5, 3, 2, 1, 0, 0), ms=150, most=40)


def world(s):
    X, Y = s.grid()
    sky(s)
    before = s.rgb.copy()
    company(s)                                                               # s.who: where they stand, and do not move
    lx, ly = lamps()[0][:2]
    s.paint(s.all, rgb8("#d88c3c"), 0.62 * np.exp(-(np.hypot(X - lx, Y - ly) / 13.0) ** 1.15))
    n = one(s, 4)[3].nose
    s.glow(s.all, 0.50 * np.exp(-(np.hypot(X - n[0], Y - n[1]) / 10.0) ** 1.1), (1.0, 0.12, 0.16))
    before = s.rgb.copy()
    lights(s)
    # the sea
    sea = Sea(s)
    w, sw = sea.w, s.small(sea.w)
    x, y = sea.X, sea.Y
    way_, side, wide, f = wake(x, y)
    dist = np.maximum(np.abs(side) - 0.8, 0) * wide
    gold = 1.0 * np.exp(-(dist / (2.0 + 0.40 * wide)) ** 1.2) * np.interp(f, [0, 0.1, 0.5, 0.8, 1], [0.8, 1, 0.9, 0.7, 0.4]) * smooth(WAKE[-1][0] + 7, WAKE[-1][0] - 6, x)
    under = 0.40 * np.exp(-((x - 84) / 50) ** 2 - ((y - 187 + 0.12 * (x - 84)) / 9) ** 2)      # and what falls from the runners
    gold = np.clip(np.maximum(gold, under), 0, 1)
    ground, glow_ = land(x, y)
    out = smooth(1.0, 1.35, np.hypot((x - GAP[0]) / 66, (y - GAP[1]) / 21))
    ground = ground * (1 - out) + (0.14 - 0.10 * smooth(150, 200, y)) * out
    q = [sea.frame(k, ground, gold) for k in range(NF)]
    T, W, A = (np.stack([s.down(z[i]) for z in q]) for i in range(3))
    T = T * (1 - 0.72 * rim_shadow()[sw])
    W = np.maximum(W, s.down(glow_ * (1 - out)) * (1 - A))
    hh = np.arange(TOP, FOOT)[:, None] + 0 * np.arange(320)[None]
    base = s.down(before[w])
    free = ~s.who
    on, dust = ribbon(s, x, y)
    band = np.zeros((240, 320), bool)
    band[sw] = on & free[sw]
    m = (A.max(0) > 0.3) | (hh > 150)
    lit = W.mean(0) > 0.20
    # what stands still in the gap is painted, and its windows are a run of their own
    c = tinted(T, W)
    stirs = (c.max(0) - c.min(0)).max(-1) > 0.05
    s.paint(w, up2(np.where(m[..., None], c[0], base)))
    rng = np.random.default_rng(6)
    H = np.zeros((240, 320), bool)
    hf = np.repeat(base[None], NF, 0)
    for a, b in homes(rng):
        if b >= FOOT or b < TOP or s.who[b, a] or band[b, a]:
            continue
        ph = rng.uniform()
        for k in range(NF):
            tw = 0.80 + 0.20 * math.cos(TAU * (k / NF + ph))
            hf[k, b - TOP, a] = lerp(rgb8("#ffd468") * tw + rgb8("#281800"), c[k, b - TOP, a], min(1.0, 1.15 * A[k, b - TOP, a]))
        H[b, a] = True
    play(s, "homes", w, hf, H, 6)
    # stars of it, that ride on it
    spots = []
    p = np.array(curve(WAKE, 40))
    gy, gx = np.meshgrid(np.arange(TOP, FOOT) + 0.5, np.arange(320) + 0.5, indexing="ij")
    wy, sd, wd, ff = wake(gx, gy)
    for i in range(520):
        a, b = int(rng.uniform(10, 262)), int(rng.uniform(176, 231))
        if abs(sd[b - TOP, a]) > 1.25 or rng.uniform() < 0.25 * abs(sd[b - TOP, a]):
            continue
        spots.append((a, b, wy[b - TOP, a] / 30.0 + rng.uniform(-0.06, 0.06), (2 if rng.uniform() < 0.25 else 1) if wd[b - TOP, a] > 6 else (1 if rng.uniform() < 0.3 and wd[b - TOP, a] > 3 else 0)))
    back = np.broadcast_to(rgb8("#e09a34"), (240, 320, 3))
    taken = glints(s, band | np.pad(lit & (gy > 176), ((TOP, 240 - FOOT), (0, 0))) & ~s.who, back, "glints", spots, 12)
    # and what the hooves strike from the air
    spots, cm = [], c.mean(0)
    back = s.down(s.rgb).copy()
    back[TOP:FOOT] = np.where(m[..., None], cm, back[TOP:FOOT])
    for x0, y0, x1, y1, q in ((158, 166, 112, 184, 12), (192, 160, 150, 186, 26), (206, 148, 172, 176, 16), (240, 138, 196, 166, 26), (262, 128, 222, 158, 22), (292, 122, 246, 152, 26)):
        for i in range(q):
            u = (i + rng.uniform(0, 1)) / q
            spots.append((x0 + (x1 - x0) * u + rng.normal(0, 1.5 + 2.5 * u), y0 + (y1 - y0) * u ** 1.4 + rng.normal(0, 1.5 + 2.0 * u), u * 1.6 + rng.uniform(-0.05, 0.05), 1 if rng.uniform() > 0.35 + 0.6 * u else 0))
    hoof = glints(s, ~(s.who | s.swept | band | taken | H | s.hide), back, "hooves", spots, 9, True)
    band &= ~taken
    H |= hoof
    H |= taken
    for name, sel, n in (("far", (hh < 163) & ~lit, 15), ("mid", (hh >= 163) & (hh < 190) & ~lit, 30), ("near", (hh >= 190) & ~lit, 31), ("gold", lit, 20)):
        g = m & sel & free[sw] & ~band[sw] & ~H[sw] & stirs
        yy, xx = np.nonzero(g)
        fr = np.repeat(base[None], NF, 0)
        cc = histories(T[:, yy, xx].T, W[:, yy, xx].T, n, xx, yy)
        a = A[:, yy, xx][..., None] if name == "far" else 1.0
        fr[:, yy, xx] = cc.transpose(1, 0, 2) * a + fr[:, yy, xx] * (1 - a)
        mask = np.zeros((240, 320), bool)
        mask[sw] = g
        play(s, name, w, fr, mask, n)
    play(s, "ribbon", w, dust.astype(np.float32), band, 14)
    clear = ~(s.who | s.swept)
    clear[TOP:] &= ~np.pad(m, ((0, 240 - FOOT), (0, 0)))
    stars_ = clear.copy()
    stars(s, clear)
    stars_ &= ~clear
    stars_[TOP:FOOT] |= m | taken[TOP:FOOT] | hoof[TOP:FOOT]
    stars_ |= hoof
    veils(s, ~s.who & ~stars_)
    C, A = s.players.glass(s.all)
    a = (A * up2(s.who.astype(np.float32)))[..., None]
    s.rgb[:] = s.rgb * (1 - a) + np.clip(C / np.maximum(A, 1e-3)[..., None], 0, 1) * a


if __name__ == "__main__":
    s = K.Card("flight", art=76, runs=179)
    world(s)
    script(s)
    s.heavy[74:112, 74:106] = 5.0                                        # his face
    s.heavy[112:134, 40:66] = 6.0                                        # and the sleeper's
    s.heavy[58:90, 262:306] = 2.5
    s.heavy[60:90, 280:309] = 4.0
    s.heavy[66:82, 290:304] = 9.0                                        # the nose
    s.heavy[92:122, 130:150] = 4.0
    if sys.argv[1:2] == ["raw"]:
        q = [int(v) for v in sys.argv[3:]]
        raw(s, sys.argv[2], q[:4] or None, q[4] if len(q) > 4 else 3)
    else:
        s.oy = 0
        s.frame(LOOK)
        s.greeting("To All a Good Night", 160, 28, 21, bend=3)
        if "look" in sys.argv:
            s.thrift = 0
            d = sys.argv[2]
            s.save(d)
            s.sheet(d + "/look.png", [dict(line=0, sec=q) for q in (0.05, 0.9)], 1, 4)
            for c in s.clips_:
                q = s.small(c["win"])
                s.sheet(d + "/c-%s.png" % c["name"], [dict(crop=(q[1].start, q[0].start, q[1].stop, q[0].stop), poses={c["name"]: k}) for k in range(c["poses"])], 4, 5)
        else:
            s.save()
