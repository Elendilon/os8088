#!/usr/bin/env python3
"""THE NIGHT TRAIN - a card of POSTCARDS (ARTISTS.md here): Christmas Eve, a mountain lake, and the last train bringing everyone home over the viaduct.

The train stands in the picture and the world goes by it. All that runs with it runs on one clock, TICK ms: a driving wheel's spoke takes the place of the
next in 8 of them, so does a sleeper, and the snow on the deck its own length in 16. The train is painted in units of its own (u along it from the
buffer beam, q down from the rail, both in pixels at its front): Track turns the glass into those, and there the line curves away to the right.

`python3 train.py` builds it. While painting: `python3 train.py raw OUT.png [x0 y0 x1 y1 zoom]` is the painting before it has its colours.
"""
import math
import os
import sys

import cardkit as K
import numpy as np
from PIL import Image

import firekit as F
from firekit import (TAU, aa, along, box, circle, curve, cut, ellipse, fbm, figure, hash2, lerp, melt, noise, poly, ramp, relief, rgb8, seg, smooth, steps,
                     taper, turned, union)
town = K.prop("town")  # noqa: E402

INK = (0.045, 0.035, 0.09)
MOON = (40.0, 60.0, 15.0)
EYE, HIGH, LOW = 100.0, 50.0, 50.0                    # the eye's line; the rail under it; the water under the rail (at scale 1)
X0 = 72.0                                            # the buffer beam
TICK = 48
SNOW = town.SNOW
R1 = 13.0                                            # a driving wheel: 8 spokes, so 10.2 units of line a spoke
STEP = TAU * R1 / 8


# ======================================================================================= the line ==
_x = np.arange(-40, 400, 0.25)
_s = 1 - 0.34 * smooth(168, 420, _x) * 1.35 - 0.03 * smooth(150, 330, _x)
_u = np.cumsum(0.25 / (_s * (1 - 0.13 * smooth(170, 330, _x))))
_u = _u - np.interp(X0, _x, _u)


class Track:
    """A window in the train's units: u along, q down from the rail, S pixels a unit there."""

    def __init__(self, s, w):
        self.w = w
        self.X, self.Y = s.grid(w)
        self.S = np.interp(self.X[0], _x, _s)[None].astype(np.float32) * np.ones_like(self.X)
        self.u = np.interp(self.X[0], _x, _u)[None].astype(np.float32) * np.ones_like(self.X)
        self.q = (self.Y - EYE) / self.S - HIGH


def at(u, q=0.0):
    """Where a place of the train is on the glass."""
    x = float(np.interp(u, _u, _x))
    S = float(np.interp(x, _x, _s))
    return x, EYE + (HIGH + q) * S, S


def tint(c, k, col):
    return lerp(c, rgb8(col), k)


# ======================================================================================== the night ==
def sky(s):
    w = s.win(0, 0, 320, 130)
    X, Y = s.grid(w)
    d = np.hypot(X - MOON[0], Y - MOON[1])
    g = np.exp(-np.maximum(d - MOON[2], 0) / 7) * 0.30 + np.exp(-np.maximum(d - MOON[2], 0) / 36) * 0.36
    n = fbm(X * 0.9 + Y * 0.8, Y * 1.3 - X * 0.4, (64, 22), 5, 3) - 0.5
    v = np.clip(0.02 + 0.60 * np.clip(Y / 122, 0, 1) ** 1.25 + g + 0.10 * n, 0, 1)
    v = np.floor(v * 12 + bayers(X, Y)[0] + 0.5) / 12
    s.paint(w, ramp(["#050820", "#0a1034", "#101b4c", "#182a64", "#223c7e", "#325298", "#4c6cb2", "#6c8cca", "#9ab4e2"], v))
    keep, town.MOON = town.MOON, MOON
    town.moon(s)
    town.MOON = keep


RIDGE = [(-0.36, 2.9, 0.50, 0.62), (0.16, 2.55, 0.86, 0.86), (0.62, 2.9, 0.94, 0.72), (1.10, 2.6, 0.86, 0.74), (-0.92, 2.8, 0.62, 0.62), (1.62, 2.9, 0.8, 0.6)]


def mountains(s):
    """A landscape in heights, seen from over the water and lit by the moon at the left (town.massif's way of doing it)."""
    nz = 460
    sx = (np.arange(s.W) + 0.5) / s.W * 2 - 1
    z = np.linspace(4.0, 1.35, nz)[:, None]
    Xw = (sx[None] * z * 0.46).astype(np.float32)
    Z = np.broadcast_to(z, Xw.shape).astype(np.float32)

    def height(X, Z):
        base = np.zeros(X.shape, np.float32)
        wob = 0.16 * (fbm(X, Z, 0.5, 23, 3) - 0.5)
        for a, b, h, w in RIDGE:
            r = np.hypot(X - a + wob, (Z - b) * 0.80 + wob * 0.7) / w
            base = np.maximum(base, h * np.clip(1 - r, 0, 1) ** 1.18 + 0.12 * h * np.exp(-(r * 6.0) ** 1.2))
        up = np.clip(base / 0.35, 0, 1)
        return base * (0.70 + 0.52 * town.ridged(X, Z, 0.46, 6, 5)) + 0.045 * up * (town.ridged(X, Z, 0.13, 9, 3) - 0.4)
    H = height(Xw, Z)
    e = 0.012
    hx, hz = (height(Xw + e, Z) - H) / e, (height(Xw, Z + e) - H) / e
    n = np.sqrt(hx * hx + hz * hz + 1)
    L = np.array([-0.86, 0.46, 0.34])
    L = L / np.sqrt((L ** 2).sum())
    lit = np.clip((-hx * L[0] + L[1] + hz * L[2] * 0.9) / n, 0, 1)
    rock = smooth(0.42, 0.33, 1 / n + 0.12 * (fbm(Xw, Z, 0.05, 31, 2) - 0.5)) * smooth(0.10, 0.25, H)
    c = ramp(["#16225a", "#24387c", "#3c56a4", "#6480c6", "#98b2e4", "#cadaf8", "#f6faff"], steps(np.clip(0.06 + 0.96 * lit ** 1.1, 0, 1), 8, 0.4))
    c = lerp(c, ramp(["#12183e", "#222a58", "#3c4676", "#66709c", "#98a2c4"], steps(np.clip(0.08 + 0.85 * lit, 0, 1), 6, 0.4)), rock * 0.9)
    c = lerp(c, rgb8("#40589e"), smooth(1.6, 4.0, Z) * 0.34 + 0.40 * smooth(0.16, 0.0, H))
    row = np.clip((EYE + 6 - H / Z * 176.0) * F.SS, 0, s.H).astype(np.int32)
    lo, hi = 0, int(124 * F.SS)
    out = np.zeros((hi - lo, s.W), np.int32) - 1
    rows = np.arange(lo, hi)[:, None]
    for k in range(nz):
        m = rows >= row[k][None]
        out[m] = np.broadcast_to(k, out.shape)[m]
    w = (slice(lo, hi), slice(0, s.W))
    cols = np.broadcast_to(np.arange(s.W)[None], out.shape)
    s.paint(w, c[np.maximum(out, 0), cols], (out >= 0).astype(np.float32))


def fir(s, *a, **k):
    """town.pine, whose brush counts 1.2 units a line."""
    keep = F.pil
    F.pil = lambda sh, x0, y0, fn: keep(sh, x0, y0 / 1.2, fn)
    try:
        town.pine(s, *a, **k)
    finally:
        F.pil = keep


def far_shore(s):
    """The lake to the foot of the mountains, a wood along it, and a village with its lights."""
    ripples(s)
    # the shore
    for y0, h, gap, seed, dim, col in ((110.0, 9, 3.3, 31, 0.62, "#3a5298"), (113.0, 12, 4.4, 32, 0.42, "#2c4488")):
        shore = lambda x: y0 + 2.4 * math.sin(x / 37.0 + seed) + 1.0 * math.sin(x / 13.0)  # noqa: E731,B023
        rng = np.random.default_rng(seed)
        x = -4.0
        while x < 324:
            q = h * rng.uniform(0.65, 1.3)
            if noise(np.float32(x), np.float32(seed), 24, seed) > 0.30:
                fir(s, math.floor(x) + 0.5, round(shore(x)), q, q * 0.27, 1000 + 7 * int(rng.integers(0, 4)), dim=dim, haze=col, snow=0.75, side=-1)
            x += gap * rng.uniform(0.6, 1.4)
        w = s.win(0, y0 - 6, 320, y0 + 8)
        X, Y = s.grid(w)
        cy = y0 + 2.4 * np.sin(X / 37.0 + seed) + 1.0 * np.sin(X / 13.0)
        s.paint(w, ramp(SNOW, 0.62 - 0.12 * (Y - cy)), aa(np.maximum(cy - 0.8 - Y, Y - cy - 1.8)))


HAMLET = [(17, 111, 5), (25, 112, 6), (34, 113, 5), (47, 113, 6), (56, 112, 5)]


def hamlet(s):
    for i, (x, y, k) in enumerate(HAMLET):
        w = s.win(x - 8, y - 14, x + 8, y + 3)
        X, Y = s.grid(w)
        s.paint(w, rgb8("#2a1c30"), aa(box(X, Y, x - k / 2, y - k * 0.7, x + k / 2, y)))
        s.paint(w, rgb8("#c4d6f8"), aa(poly(X, Y, [(x - k / 2 - 1, y - k * 0.6), (x, y - k * 1.35), (x + k / 2 + 1, y - k * 0.6)])))
        s.paint(w, rgb8("#ffc860"), aa(box(X, Y, x - 1, y - k * 0.5, x + 1, y - k * 0.5 + 2), 0.4))
    x, y = 40.5, 113                                                     # its church
    w = s.win(x - 8, y - 24, x + 8, y + 3)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#3a3048"), aa(box(X, Y, x - 1.6, y - 11, x + 1.6, y)))
    s.paint(w, rgb8("#a8c0ec"), aa(poly(X, Y, [(x - 2.4, y - 10), (x, y - 19), (x + 2.4, y - 10)])))
    s.paint(w, rgb8("#ffd070"), aa(box(X, Y, x - 0.6, y - 8, x + 0.6, y - 5), 0.4))


# ====================================================================================== the viaduct ==
SPAN, PIER = 41.0, 9.5
ARCH0 = -25.0
STONE = ("#0b1030", "#1a2148", "#2f3a68", "#4c5a8c", "#7888b4", "#a8b8dc")


def arch(u, q, shift=0.0):
    """< 0 in the opening."""
    v = np.mod(u - shift - ARCH0, SPAN) - SPAN / 2
    r = (SPAN - PIER) / 2
    spring = 20.0 + r
    return np.where(q < spring, np.hypot(v, q - spring) - r, np.abs(v) - r).astype(np.float32)


def viaduct(s, t):
    u, q, S = t.u, t.q, t.S
    wall = np.maximum(8.5 - q, q - LOW)                                 # the whole face
    hole = arch(u, q)
    side = np.where(t.X > 150, 1.0, -1.0)
    deep = 7.5 * np.clip((t.X - 150) / 60, -1, 1)
    thru = np.maximum(hole, arch(u, q, -deep))                          # what one sees through it
    # the reveal
    rev = np.maximum(hole, -thru)
    v = q / 4.2
    c = ramp(STONE, 0.10 + 0.16 * (side < 0) + 0.10 * (hash2(np.floor(v), np.floor(u / SPAN), 3)) + 0.10 * smooth(38, 50, q))
    s.paint(t.w, c, aa(rev * S) * aa(wall * S))
    # the face: courses of squared stone, each its own tone; voussoirs round the arches
    row = np.floor(q / 4.0)
    off = (row % 2) * 4.0
    col = np.floor((u + off) / 8.0)
    fu, fv = np.mod(u + off, 8.0), np.mod(q, 4.0)
    tone = 0.40 + 0.13 * (hash2(row, col, 7) - 0.5) - 0.22 * np.clip((q - 12) / 38, 0, 1)
    tone = tone + 0.10 * (fv < 0.8) + 0.08 * (fu < 0.8) - 0.20 * ((fv > 3.3) | (fu > 7.3))
    cu = np.mod(u - ARCH0, SPAN) - SPAN / 2
    sp = 20.0 + (SPAN - PIER) / 2
    ang = np.arctan2(sp - q, cu)
    ring = (hole < 4.2) & (q < sp + 0.5)
    k = ang / math.pi * 13
    tone = np.where(ring, 0.50 + 0.18 * (hash2(np.floor(k), np.floor((u - ARCH0) / SPAN), 5) - 0.5) - 0.24 * (np.abs(k - np.round(k)) < 0.07) - 0.16 * (hole > 3.6) + 0.14 * (hole < 0.7) * (np.cos(ang) > 0), tone)
    tone = tone + 0.16 * smooth(SPAN / 2 - PIER / 2 + 2.0, SPAN / 2 - PIER / 2, np.abs(cu)) * (cu > 0) * (q > sp)
    face = np.maximum(wall, -hole)
    s.paint(t.w, ramp(STONE, steps(tone, 9, 0.4)), aa(face * S))
    # a string course at the springing, with snow on it
    m = np.maximum(np.abs(q - sp + 0.5) - 1.3, SPAN / 2 - PIER / 2 - 1.2 - np.abs(cu))
    s.paint(t.w, ramp(STONE, 0.7 - 0.2 * (q - sp)), aa(m * S))
    m = np.maximum(np.abs(q - sp + 2.2) - 0.7, SPAN / 2 - PIER / 2 - 1.4 - np.abs(cu))
    s.paint(t.w, rgb8("#c8daf8"), aa(m * S))
    # snow blown into the foot of each pier
    m = np.maximum(LOW - 2.4 + 1.2 * np.sin(u * 0.9) - q, np.maximum(q - LOW - 0.8, SPAN / 2 - PIER / 2 - 2.4 - np.abs(cu)))
    s.paint(t.w, ramp(SNOW, 0.62), aa(m * S))
    # the cornice: corbels, a ledge, its snow (the edge of the deck is alive: see running())
    m = np.maximum(np.abs(q - 13.6) - 1.6, np.abs(np.mod(u, 6.0) - 3.0) - 1.7)
    s.paint(t.w, rgb8("#0b1030"), aa((np.maximum(np.abs(q - 14.6) - 2.6, 0)) * S) * 0.55)
    s.paint(t.w, ramp(STONE, 0.62 - 0.12 * (q - 13)), aa(m * S))
    s.paint(t.w, ramp(STONE, 0.78 - 0.22 * (q - 10)), aa((np.abs(q - 10.6) - 1.7) * S))
    lip = 9.4 + 1.5 * noise(u, u * 0, (5.0, 1), 41) + 1.0 * noise(u, u * 0, (2.1, 1), 42)
    s.paint(t.w, ramp(SNOW, 0.86 - 0.18 * (q - 8.0)), aa(np.maximum(q - lip, 6.5 - q) * S))
    s.under = t.w, s.rgb[t.w].copy(), np.maximum(rev, wall) * S


# ========================================================================================= the train ==
BLACK = ("#05060e", "#0f1220", "#1e2338", "#3a4464", "#7484ac", "#dce8ff")
RED = ("#24040a", "#560a12", "#96181a", "#cc3424", "#f47c4c", "#ffd0a0")
BRASS = ("#3a1808", "#884810", "#d08a28", "#ffd064", "#fff8d0")
STEEL = ("#161a2e", "#3e4868", "#8492b8", "#dce8ff")
COPPER = ("#3c140a", "#84371a", "#c8703c", "#ffc08c")
GREEN = ("#04180c", "#0c3c1c", "#1c6c30", "#58b058")


def tube(q, c, r):
    """A boiler in the moon: a cold gleam high on it, black under, and the snow's light from below."""
    n = np.clip((q - c) / r, -1, 1)
    return 0.20 + 0.72 * np.exp(-((n + 0.62) / 0.17) ** 2) + 0.18 * np.exp(-((n + 0.55) / 0.42) ** 2) - 0.14 * smooth(-0.1, 0.45, n) + 0.30 * np.exp(-((n - 0.88) / 0.16) ** 2)


def snowcap(s, t, d, seed=0, amt=1.0):
    s.paint(t.w, rgb8("#1a2450"), aa((d - 0.5) * t.S) * 0.7)
    s.paint(t.w, ramp(SNOW, steps(0.52 + 0.55 * relief(d * t.S, 3.0, (-0.5, -1)) * amt, 8, 0.4)), aa(d * t.S))


def put(s, t, parts, outline=0.8, al=1.0):
    rgb, a = figure([(p[0] * t.S,) + tuple(p[1:]) for p in parts], t.X, t.Y, outline=outline, line_=INK, light=(-0.6, -0.8))
    s.paint(t.w, rgb, a * al)


WHEELS = [(12.5, 6.5), (27.0, 6.5), (49.5, R1), (78.0, R1), (113.0, 6.5), (128.0, 6.5)]
TREEAT = 158.0
CAR = (177.0, 249.0)
CARS = [177.0, 253.0]
CARL = 72.0
for c_ in CARS:
    WHEELS += [(c_ + 9, 5.6), (c_ + 20, 5.6), (c_ + CARL - 20, 5.6), (c_ + CARL - 9, 5.6)]
WHEELS += [(147.0, 5.6), (168.0, 5.6)]


def engine(s):
    w = s.win(X0 - 26, 84, 215, 156)
    t = Track(s, w)
    u, q = t.u, t.q
    f = lambda *p, **k: put(s, t, p, **k)  # noqa: E731
    # what is dark under it
    s.paint(w, rgb8("#04040c"), aa(box(u, q, 1, -17, 133, -3)) * 0.92)
    s.shade(w, 0.75 * aa(box(u, q, -8, -4, 134, 3.5, 2), 4.0))
    # frames, red, between the wheels
    f((box(u, q, 4, -17, 104, -11.5), RED, dict(tone=0.30 - 0.05 * (q + 14), outline=0.5)))
    # cylinder
    f((box(u, q, 14, -16, 27, -7.0, 2.4), BLACK, dict(tone=tube(q, -11.5, 4.5) * 0.9 + 0.08)),
      (np.maximum(np.abs(u - 14.8) - 0.9, np.abs(q + 11.5) - 4.6), BRASS, dict(tone=0.35 + 0.5 * np.exp(-((q + 14) / 1.6) ** 2), outline=0.3)),
      (np.maximum(np.abs(u - 26.2) - 0.9, np.abs(q + 11.5) - 4.6), BRASS, dict(tone=0.30 + 0.5 * np.exp(-((q + 14) / 1.6) ** 2), outline=0.3)))
    # chimney, dome, valves (before the boiler)
    ch = poly(u, q, [(10.2, -42), (18.8, -42), (17.6, -46), (17.4, -54), (19.6, -57.6), (9.4, -57.6), (11.6, -54), (11.4, -46)])
    f((ch, BLACK, dict(tone=0.22 + 0.62 * np.exp(-((u - 12.6) / 1.2) ** 2) + 0.18 * np.exp(-((u - 17.0) / 0.9) ** 2))),
      (box(u, q, 8.9, -59.2, 20.1, -55.8, 1.2), COPPER, dict(tone=0.38 + 0.6 * np.exp(-((u - 12.0) / 1.7) ** 2))))
    dm = union(ellipse(u, q, (48, -47.5), 6.2, 6.6), box(u, q, 41.8, -47.5, 54.2, -41), box(u, q, 40.6, -43.4, 55.4, -41, 1))
    f((dm, BRASS, dict(tone=0.28 + 0.72 * np.exp(-(np.hypot((u - 45.2) / 2.6, (q + 49.4) / 3.6)) ** 2) + 0.24 * np.exp(-((u - 53.4) / 0.8) ** 2))))
    f((box(u, q, 71.5, -47.5, 77.5, -41, 1), BRASS, dict(tone=0.30 + 0.6 * np.exp(-((u - 73.2) / 0.9) ** 2))), (box(u, q, 72.6, -51, 73.9, -47), BRASS), (box(u, q, 75.1, -51, 76.4, -47), BRASS))
    f((box(u, q, 82.4, -50.5, 83.8, -42), BRASS), (circle(u, q, (83.1, -51.6), 1.5), BRASS, dict(r=1.4)))      # the whistle
    # boiler
    B = box(u, q, 24, -43.6, 88, -21.8)
    f((B, BLACK, dict(tone=tube(q, -32.7, 10.9))))
    for x in (36.0, 58.5, 69.5):
        s.paint(w, ramp(BRASS, 0.18 + 0.85 * tube(q, -32.7, 10.9)), aa((np.maximum(np.abs(u - x) - 0.62, B + 0.2)) * t.S))
    f((box(u, q, 4.5, -44.8, 25, -20.8), BLACK, dict(tone=tube(q, -32.7, 12.0) * 0.94)))                            # smokebox
    for i in range(6):
        s.paint(w, ramp(STEEL, 0.55), aa(circle(u, q, (23.4, -42.0 + 3.8 * i), 0.5) * t.S, 0.8) * 0.7)
    # handrail, and the pipe
    s.paint(w, ramp(BRASS, 0.75), aa((np.maximum(np.abs(q + 36.6) - 0.42, np.abs(u - 47) - 39)) * t.S) * 0.9)
    # running plate with its red edge; splashers over the drivers
    for x in (49.5, 78.0):
        a = np.maximum(circle(u, q, (x, -R1), R1 + 3.4), q + 17.4)
        f((a, RED, dict(tone=0.42 + 0.20 * smooth(-19, -29, q) - 0.10 * (u - x) / 16)))
        b = np.maximum(np.abs(circle(u, q, (x, -R1), R1 + 2.5)) - 0.85, q + 17.4)
        s.paint(w, ramp(BRASS, 0.62 - 0.30 * (u - x) / 16), aa(b * t.S))
        s.paint(w, ramp(BRASS, 0.80), aa(circle(u, q, (x, -21.6), 1.6) * t.S))
    f((box(u, q, 0.5, -19.4, 105, -16.4), RED, dict(tone=0.62 - 0.16 * (q + 19))))
    s.paint(w, ramp(BRASS, 0.7), aa((np.maximum(np.abs(q + 17.0) - 0.4, np.abs(u - 53) - 51)) * t.S) * 0.9)
    s.paint(w, rgb8("#e8f0ff"), aa((np.maximum(np.abs(q + 19.9) - 0.8 + 0.5 * noise(u, q * 0, 3.0, 2), np.abs(u - 19.5) - 15)) * t.S))
    # the cab
    cab = box(u, q, 86, -52, 106, -16.6)
    f((cab, RED, dict(tone=0.46 + 0.012 * (-q - 34) - 0.012 * (u - 96))))
    s.paint(w, ramp(BRASS, 0.62), aa((np.abs(box(u, q, 88.2, -30.0, 104, -18.6, 1.0)) - 0.36) * t.S))
    # number: a brass plate
    s.paint(w, rgb8("#1a0408"), aa(box(u, q, 91.4, -27.0, 100.8, -21.6, 0.8) * t.S))
    s.paint(w, ramp(BRASS, 0.8), aa((np.abs(box(u, q, 91.4, -27.0, 100.8, -21.6, 0.8)) - 0.3) * t.S))
    # what one sees through its side: the fire's room
    hole = box(u, q, 89.0, -47.4, 104.2, -32.4, 2.0)
    fire = np.exp(-(np.hypot((u - 88) / 11, (q + 30) / 10)) ** 2)
    f((hole, ramp(["#2a0a0a", "#7c2010", "#d86018", "#ffb040", "#fff0a0"], 0.14 + 0.74 * fire), dict(outline=1.0, line=rgb8("#e0a040"))))
    s.paint(w, rgb8("#1c0a0c"), aa((np.maximum(hole + 0.4, np.abs(q + 45.6) - 0.5)) * t.S) * 0.8)
    s.cab = (hole, w)
    # its roof, with snow
    rf = poly(u, q, curve([(82.5, -50.6), (90, -54.6), (97, -55.8), (104, -54.8), (110, -51.6)], 6) + [(110, -50.4), (82.5, -49.6)])
    f((rf, BLACK, dict(tone=0.30 + 0.06 * (-q - 50))))
    sn = poly(u, q, curve([(82.0, -51.6), (84, -54.4), (91, -58.0), (98, -59.6), (105, -58.4), (110, -55.0), (111, -52.0), (104, -55.0), (97, -56.4), (90, -55.0)], 5, True))
    snowcap(s, t, sn + 0.6 * (noise(u, q, 3, 5) - 0.5), 1)
    # snow on the boiler's top, between the brass
    top = -43.6
    for a, b in ((27, 40), (56.5, 70.5)):
        d = np.maximum(np.abs(u - (a + b) / 2) - (b - a) / 2 + 0.7 * np.abs(q - top), np.abs(q - top + 0.5 - 0.9 * noise(u, q * 0, 4.0, 11)) - 1.2)
        snowcap(s, t, d, 2)
    # the tender
    f((box(u, q, 108, -32, 135, -14.5, 1), BLACK, dict(tone=0.24 + 0.012 * (-q - 14))))
    f((box(u, q, 109.6, -29.0, 133.4, -18.0, 0.6), RED, dict(tone=0.42 + 0.02 * (-q - 24) + 0.10 * np.exp(-((u - 113) / 3) ** 2), outline=0.0)))
    s.paint(w, ramp(BRASS, 0.7), aa((np.abs(box(u, q, 111.0, -27.6, 132.0, -19.4, 0.8)) - 0.42) * t.S))
    f((box(u, q, 107.4, -34.0, 135.8, -31.4, 0.8), BLACK, dict(tone=0.5 - 0.1 * (q + 33))))
    f((box(u, q, 106, -15.6, 136, -12.6), RED, dict(tone=0.45 - 0.10 * (q + 14))))
    heap = q - (-34 - 6.4 * np.abs(np.sin(np.pi * np.clip((u - 109) / 25, 0, 1))) ** 0.7 - 1.6 * noise(u, u * 0, 2.6, 7))
    cd1, cd2, cid = F.cells(u, q, 3.0, 4)
    d = np.maximum(-heap, np.maximum(q + 33.4, np.abs(u - 121.5) - 12.8))
    s.paint(w, ramp(["#04050c", "#12162a", "#2c3450", "#6a789c"], 0.15 + 0.6 * cid * smooth(0.7, 0.1, cd1)), aa(d * t.S))
    s.paint(w, rgb8("#e4eeff"), aa(np.maximum(d, heap - 1.6 + 2.4 * noise(u, q, 3.0, 9)) * t.S))
    # THE FACE of it: the end of the smokebox, seen from a little ahead
    c = (4.5, -32.8)
    f((ellipse(u, q, (c[0] + 0.8, c[1]), 6.2, 12.0), BLACK, dict(tone=0.40 - 0.25 * (u - 2) / 6)),
      (ellipse(u, q, (c[0] - 0.4, c[1]), 5.2, 10.6), BLACK, dict(tone=0.30 + 0.30 * np.exp(-(np.hypot((u - 1.6) / 1.8, (q + 38) / 3.0)) ** 2) - 0.02 * (q + 33), outline=0.5)))
    # the beam and its buffers, across
    beam = poly(u, q, [(1.5, -18.8), (1.5, -11.6), (-13.0, -13.4), (-13.0, -20.2)])
    f((poly(u, q, [(1.5, -19.6), (6, -19.6), (-9, -21.4), (-13, -21.2)]), BLACK, dict(tone=0.5)), (beam, RED, dict(tone=0.62 - 0.022 * (u + 6))))
    s.paint(w, rgb8("#ffe0b0"), aa((np.abs(beam + 1.1) - 0.32) * t.S) * 0.75)
    for bx, by in ((-11.0, -16.6), (-0.8, -15.2)):
        f((box(u, q, bx - 5.0, by - 1.5, bx, by + 1.5, 0.6), BLACK, dict(tone=0.55 - 0.25 * (q - by))), (ellipse(u, q, (bx - 5.4, by), 1.9, 3.7), STEEL, dict(tone=0.55 - 0.11 * (q - by) - 0.08 * (u - bx + 5))))
    s.paint(w, rgb8("#e8f0ff"), aa((seg(u, q, (-12.6, -21.0), (1.2, -19.6)) - 0.7) * t.S))
    # coupling chain
    f((seg(u, q, (-6.2, -15), (-7.4, -9.6)) - 0.9, STEEL, dict(outline=0.4)))
    # steps/plough
    f((poly(u, q, [(1.0, -11.0), (1.8, -3.0), (-11.0, -4.6), (-12, -12.8)]), BLACK, dict(tone=0.30 + 0.5 * (np.abs(np.mod(u + 0.25 * q, 2.6) - 1.3) < 0.45))))


def wreath(s):
    """On the smokebox door, an ellipse as the door is; and the bow."""
    w = s.win(X0 - 6, 90, X0 + 16, 134)
    t = Track(s, w)
    u, q = t.u, t.q
    c = (3.6, -32.6)
    n = np.hypot((u - c[0]) / 3.9, (q - c[1]) / 7.6)
    an = np.arctan2((q - c[1]) / 7.6, (u - c[0]) / 3.9)
    ringd = (np.abs(n - 1) - 0.30 - 0.10 * np.sin(an * 11)) * 5.0
    s.paint(w, rgb8("#020a08"), aa(ringd - 0.7))
    leaf = 0.40 + 0.45 * np.sin(an * 11 + n * 7) * 0.6 - 0.35 * np.sin(an + 0.7) - 0.3 * (n - 1)
    s.paint(w, ramp(GREEN, leaf), aa(ringd))
    for k in range(6):
        a = TAU * k / 6 + 0.3
        e = circle(u, q, (c[0] + 3.9 * math.cos(a), c[1] + 7.6 * math.sin(a)), 0.75)
        s.paint(w, ramp(RED, 0.75), aa(e))
    b = (c[0], c[1] + 7.4)
    put(s, t, [(union(taper(u, q, b, (b[0] - 2.2, b[1] + 5.4), 0.7, 1.1), taper(u, q, b, (b[0] + 2.0, b[1] + 5.8), 0.7, 1.1)), RED, dict(bias=0.0, r=1.2)),
               (union(ellipse(u, q, (b[0] - 2.4, b[1] - 0.6), 2.3, 1.5, 24), ellipse(u, q, (b[0] + 2.4, b[1] - 0.6), 2.3, 1.5, -24)), RED, dict(bias=0.18, r=1.4)),
               (circle(u, q, b, 1.0), RED, dict(bias=0.3, r=1))], outline=0.45)


LAMP = (1.0, -48.2)


def lamp(s):
    """The headlamp, on a bracket over the door."""
    w = s.win(X0 - 12, 88, X0 + 14, 112)
    t = Track(s, w)
    u, q = t.u, t.q
    x, y = LAMP
    put(s, t, [(box(u, q, x - 0.6, y + 3, x + 2.2, y + 6.4), BLACK), (box(u, q, x - 1.6, y - 3.6, x + 4.8, y + 3.6, 1.0), BRASS, dict(tone=0.30 + 0.6 * np.exp(-((q - y + 1.6) / 1.2) ** 2))),
               (box(u, q, x + 0.2, y - 5.6, x + 3.2, y - 3.4, 0.4), BRASS, dict(bias=-0.1)), (ellipse(u, q, (x - 1.6, y), 1.9, 3.7), ("#ffb840", "#ffe89c", "#ffffff"), dict(tone=1.1 - np.hypot(u - x + 1.6, (q - y) * 0.5) / 2.2))], outline=0.7)


GIFTS = [("#24040a", RED, "#ffd064"), ("#0c1c4a", ("#0a1440", "#1c3a8c", "#3c74d0", "#a0d0ff"), "#ffffff"), ("#04180c", GREEN, "#ff6a50"), ("#3a1808", BRASS, "#c02028")]


def wagon(s):
    """The flat wagon: the village's tree, roped upright, and everybody's parcels."""
    w = s.win(180, 84, 262, 152)
    t = Track(s, w)
    u, q = t.u, t.q
    a, b = 139.0, 175.0
    s.paint(w, rgb8("#04040c"), aa(box(u, q, a, -12, b, -3) * t.S) * 0.92)
    s.shade(w, 0.7 * aa(box(u, q, a - 2, -4, b + 2, 3.5, 2), 4.0))
    put(s, t, [(box(u, q, a, -15.5, b, -11.0), ("#1c0c10", "#4a2818", "#8a5028", "#c88848"), dict(tone=0.62 - 0.12 * (q + 14) - 0.3 * (np.mod(u, 9) < 0.7)))])
    s.paint(w, rgb8("#e4eeff"), aa((np.maximum(np.abs(q + 16.0) - 0.9 + 0.5 * noise(u, q * 0, 3.0, 3), np.abs(u - 157) - 18)) * t.S))
    rng = np.random.default_rng(6)
    for x, h, wd, k in ((143.4, 8, 7, 1), (149.6, 5.4, 6, 0), (145.4, 5, 5.4, 3), (169.6, 9, 7.4, 0), (165.0, 5.4, 6.4, 2), (171.4, 5.6, 6, 1)):
        base = -16 - (8 if (x, k) == (145.4, 3) else 9 if x == 171.4 else 0)
        dk, col, rib = GIFTS[k]
        d = box(u, q, x - wd / 2, base - h, x + wd / 2, base, 0.3)
        put(s, t, [(d, col, dict(tone=0.55 - 0.05 * (u - x) - 0.03 * (q - base + h)))], outline=0.6)
        s.paint(w, rgb8(rib), aa(np.maximum(d, np.minimum(np.abs(u - x) - 0.6, np.abs(q - base + h * 0.55) - 0.5)) * t.S))
        s.paint(w, rgb8(rib), aa(union(ellipse(u, q, (x - 1.3, base - h - 0.9), 1.4, 0.8, 30), ellipse(u, q, (x + 1.3, base - h - 0.9), 1.4, 0.8, -30)) * t.S))
    x, y, S = at(157.5, -16)
    fir(s, round(x) + 0.5, round(y), 36 * S, 11.5 * S, 21, snow=0.16, side=-1, tiers=6, green=("#04140e", "#0b2c1c", "#17502c", "#2c7a3c", "#62a850"))


def lights_on_tree():
    """(x, y, colour) of its lamps, on whole pixels: strings that go round it."""
    x, y, S = at(157.5, -16)
    out = []
    for j, (h, wd) in enumerate(((0.14, 0.86), (0.31, 0.70), (0.48, 0.52), (0.65, 0.36), (0.80, 0.20))):
        n = (5, 4, 3, 3, 2)[j]
        for i in range(n):
            v = -1 + 2 * (i + 0.5) / n + (0.10 if j % 2 else -0.06)
            out.append((math.floor(x + v * wd * 11.5 * S) + 0.5, math.floor(y - h * 36 * S + 2.2 * (1 - v * v)) + 0.5, (i + j * 2) % 4))
    return out


def carriage(s, a, seed):
    x0, x1 = at(a - 4)[0], min(320, at(a + CARL + 4)[0])
    w = s.win(x0, 84, x1, 150)
    t = Track(s, w)
    u, q = t.u - a, t.q
    L = CARL
    s.paint(w, rgb8("#04040c"), aa(box(u, q, 2, -13, L - 2, -3) * t.S) * 0.92)
    s.shade(w, 0.7 * aa(box(u, q, -2, -4, L + 2, 3.5, 2), 4.0))
    put(s, t, [(box(u, q, 26, -11.5, L - 26, -6.0, 1), BLACK, dict(tone=0.4 - 0.05 * (q + 9))), (box(u, q, 0, -14.4, L, -11.4), BLACK, dict(tone=0.5 - 0.1 * (q + 13)))])
    # the bellows between two carriages
    put(s, t, [(box(u, q, -5, -36, 1, -13), BLACK, dict(tone=0.16 + 0.16 * np.sin(u * 3)))])
    body = box(u, q, 0, -39.5, L, -13.6, 1.0)
    low = q > -22.6
    c = lerp(ramp(("#2c1c20", "#7c5c4c", "#c8a47c", "#f4dcae", "#fff4d4"), 0.60 - 0.010 * (u - 20) + 0.02 * (-q - 30)), ramp(RED, 0.50 - 0.055 * (q + 19)), low.astype(np.float32))
    put(s, t, [(body, c)])
    for y in (-22.6, -14.8, -37.2):
        s.paint(w, ramp(BRASS, 0.62), aa((np.maximum(np.abs(q - y) - 0.36, body + 0.4)) * t.S) * 0.9)
    # doors at both ends
    for x in (6.0, L - 6.0):
        put(s, t, [(box(u, q, x - 3.2, -36.5, x + 3.2, -14.4, 0.6), RED, dict(tone=0.36 - 0.02 * (q + 25)))], outline=0.5)
        d = box(u, q, x - 2.0, -34.4, x + 2.0, -26.2, 0.6)
        s.paint(w, ramp(["#a04818", "#f0a038", "#ffe08c"], 0.75 + 0.05 * (q + 30)), aa(d * t.S))
    # five windows with the evening in them
    for i in range(5):
        x = 16.2 + 9.9 * i
        d = box(u, q, x - 3.9, -35.6, x + 3.9, -24.4, 1.0)
        put(s, t, [(d - 0.7, ("#4a1a10", "#a05a28"), dict(tone=0.35 + 0 * u))], outline=0.3)
        g = np.clip(1.05 - np.hypot((u - x) / 7.5, (q + 33.5) / 11), 0, 1)
        s.paint(w, ramp(["#b85418", "#f0982c", "#ffd060", "#fff4b8"], g), aa(d * t.S))
        travellers(s, t, u - x, q, d, (i * 3 + seed * 2 + i * i) % 7)
        s.paint(w, rgb8("#e8f2ff"), aa((np.maximum(np.abs(q + 23.8) - 0.55, np.abs(u - x) - 4.4)) * t.S))
    # the roof and what lies on it
    top = lambda v: -40.6 - 2.6 * np.abs(np.sin(np.pi * np.clip(v / L, 0, 1))) ** 0.35  # noqa: E731
    lump = 1.6 * noise(u + seed * 31, u * 0, 9, 8) + 0.8 * noise(u, u * 0, 3.4, 9)
    d = np.maximum(top(u) - 2.6 - lump - q, np.maximum(q + 38.4 - 1.5 * noise(u, u * 0, 2.6, 12 + seed), np.abs(u - L / 2) - L / 2 - 1.4))
    s.paint(w, rgb8("#0c1230"), aa((d - 0.8) * t.S))
    s.paint(w, ramp(SNOW, steps(0.98 - 0.13 * (q - (top(u) - 2.6 - lump)), 8, 0.4)), aa(d * t.S))
    for i in range(16):                                                  # icicles
        x = 1.5 + i * 4.6 + 2 * hash2(i, seed, 4)
        ln = 1.2 + 3.0 * hash2(i, seed, 5)
        s.paint(w, rgb8("#cfe0ff"), aa(taper(u, q, (x, -38.4), (x, -38.4 + ln), 0.7, 0.15) * t.S, 0.8) * 0.9)
    for x in (18, 36, 54):                                               # ventilators
        put(s, t, [(box(u, q, x - 1.8, -47.8, x + 1.8, -44.4, 0.8), BLACK, dict(bias=0.1))], outline=0.4)
        s.paint(w, rgb8("#eef4ff"), aa((ellipse(u, q, (x, -47.9), 2.4, 1.0)) * t.S))


FOLK = [((-0.6, 0.0), "#5a2a14", None, "#b83028"), ((1.0, 0.8), "#e8c070", "#c02430", "#2c5cb0"), ((-1.2, 0.2), "#2c1810", "#1c6c30", "#7a3a8c"), ((0.4, -0.3), "#d8d8e4", None, "#2c6c3c"),
        ((0.0, 1.6), "#8a4818", "#2c5cb0", "#c84020"), ((-0.4, 0.0), "#30180c", "#30303c", "#444c70"), ((1.2, 1.0), "#a85c28", "#c02430", "#d0a030")]


def travellers(s, t, u, q, d, who):
    """Somebody in the window: head, hair or a hat, a coat."""
    (dx, dy), hair, hat, coat = FOLK[who]
    h = (dx, -29.6 + dy)
    on = lambda e, c, a=1.0: s.paint(t.w, rgb8(c), aa(np.maximum(e, d + 0.2) * t.S) * a)  # noqa: E731
    on(ellipse(u, q, (h[0], h[1] + 6.2), 3.4, 3.6) - 0.4, "#5a2010", 0.8)
    on(ellipse(u, q, (h[0], h[1] + 6.2), 3.4, 3.6), coat)
    on(circle(u, q, h, 2.6), "#6a2c14", 0.8)
    on(circle(u, q, h, 2.25), "#ffd0a0")
    on(np.maximum(circle(u, q, (h[0] + 0.2, h[1] - 0.2), 2.6), q - h[1] + 0.5 - 0.7 * (u - h[0])), hair)
    if hat:
        on(np.maximum(circle(u, q, (h[0], h[1] - 0.6), 2.9), q - h[1] + 0.9), hat)


# ======================================================================================== the water ==
NW, FW = 34, 16


def mirror(s):
    """What the lake shows when it lies still, for the whole glass: the mountains' foot, the moon's road, the steam; and under the viaduct's
    feet the viaduct, and the train that is on it."""
    w = s.all
    t = Track(s, w)
    X, Y, u, q = t.X, t.Y, t.u, t.q
    c = ramp(["#4866ac", "#34529a", "#28448a", "#1f387a", "#182d6a", "#13255c"], np.clip((Y - 112) / 118, 0, 1) ** 0.72)
    # the steam goes over it as a pale cloud
    st = np.exp(-((Y - 158 - 5 * np.sin(X / 27.0)) / 17) ** 2) * smooth(88, 135, X)
    c = lerp(c, rgb8("#8ea8dc"), 0.50 * st)
    # the moon's road
    wide = 3.5 + 0.10 * np.maximum(Y - 112, 0)
    road = np.exp(-((X - MOON[0] - 1) / wide) ** 2)
    c = lerp(c, rgb8("#a8c0ec"), 0.75 * road)
    c = lerp(c, rgb8("#fff4d8"), np.exp(-((X - MOON[0] - 1) / (0.55 * wide)) ** 2) * 0.85)
    # under the feet of it
    m = LOW - (q - LOW) / 0.62
    near = aa((LOW - q) * t.S)
    r = c * 1.06
    stone = np.maximum(np.maximum(8.0 - m, m - LOW), -arch(u, m))
    r = lerp(r, ramp(["#0a1236", "#0c1640", "#101c4c"], np.clip((m - 8) / 42, 0, 1)), aa(stone * t.S) * 0.92)
    r = lerp(r, rgb8("#9db4e6"), aa((np.abs(m - 8.0) - 2.0) * t.S) * 0.80)
    body = np.maximum(np.abs(m + 26) - 13.5, 0 * m + 177 - u)
    r = lerp(r, rgb8("#141040"), aa(body * t.S) * 0.8)
    c = lerp(c, r, near)
    return np.clip(c, 0, 1).astype(np.float32)


def ripples(s):
    """Long lenses that come toward us, small far off and wide near by. Each shows the mirror a little out of its place."""
    M = mirror(s)
    w = s.win(0, 108, 320, 240)
    X, Y = s.grid(w)
    by, bz = bayers(X, Y)
    f = np.clip((Y - 111) / 120, 0.004, 1)
    lay = 21.0 * f ** 0.78                                               # which ripple: they stand closer toward the shore
    U = (X - 160) / (0.30 + 0.9 * f)
    ph = lay + 1.3 * noise(U, lay * 0.6, (64, 1.0), 5) + 0.9 * noise(U, lay * 1.1, (23, 1.0), 6)
    amp = 0.8 + 3.0 * f
    # the roads of light on it: the moon's; the windows'; the fire's, out of the cab. A place is of a road, or it is not: whole pixels,
    # and an edge as ragged as ripples make it
    t = Track(s, w)
    foot = EYE + (HIGH + LOW) * t.S
    kind, tall = np.zeros(X.shape, int), np.floor(Y / 1.0)
    rag = lambda j, a: a * (noise(X * 0 + 17.3 * j, tall, (1, 2.3), 5 + j) + noise(X * 0 + 9.1 * j, tall, (1, 1.1), 40 + j) - 1)  # noqa: E731

    def road(j, x, wd, a, on, k):
        m = (np.abs(X - x - rag(j, a)) < wd * (0.75 + 0.5 * noise(X * 0, tall, (1, 1.7), 60 + j)) + bz * 1.0) & on
        kind[:] = np.where(np.repeat(np.repeat(m[::2, ::2], 2, 0), 2, 1), k, kind)
    road(21, MOON[0] + 1, 1.6 + 9 * f, 1.0 + 3 * f, Y > 112, 2)
    road(22, MOON[0] + 1, 0.6 + 4 * f, 1.0 + 3 * f, Y > 112, 3)

    # the gold: one column a carriage and one for the fire, each a pile of lenses that the crests bring: broad and close by the pier, long,
    # thin and far apart toward us; and the whole of it sways as the swell goes down it
    GOLD = [(at(CARS[0] + 38)[0] - 1, 8.0, 8.5, 1.0, 0.0), (at(CARS[1] + 26)[0], 8.0, 8.0, 1.0, 2.0), (at(97)[0], 3.4, 7.0, 0.92, 4.0)]

    def gold(a, W, k):
        o = np.zeros_like(X)
        W = 0.82 * W + 0.62 * np.sin(TAU * (1.77 * ph + 0.9 * noise(X, Y, (9, 4), 7) - (k + by * 0.9) / FW))      # finer ripples across the great ones
        for j, (x, w0, w1, br, sd) in enumerate(GOLD):
            e = np.clip((Y - foot - 2) / 56, 0, 1)                       # 0 at the pier, 1 at the card's foot
            sw = (0.8 + 4.2 * e) * np.sin(TAU * (0.075 * (Y - foot) - k / FW) + sd) + 2.2 * (noise(X * 0 + sd, tall, (1, 3.1), 71 + j) - 0.5) * (0.4 + e)
            wd = (w0 + w1 * e) * (0.62 + 0.76 * noise(X * 0 + sd, tall, (1, 2.6), 81 + j))
            v = (X - x - sw) / wd
            tear = (noise(X + 0.6 * sw, Y, (5.0, 2.0), 91 + j) - 0.5) * (1.1 + 0.9 * e)              # and here and there it is torn
            T = -1.25 + 1.30 * np.abs(v) ** 1.6 + 1.05 * e ** 0.8 + tear + 0.9 * smooth(0.70, 1.0, e)
            o = np.maximum(o, br * np.clip((W - T + 0.22 * bz) / 1.45, 0, 1) * (Y > foot + 1.5 + 2.5 * np.abs(v)))
        return o
    lens = lambda k: (lambda a: (a, np.sin(a) + 0.25 * np.sin(2 * a + 0.8)))(TAU * (ph - (k + by * 0.9) / FW))  # noqa: E731
    G = np.stack([gold(*lens(k), k) for k in range(FW)])
    G = np.repeat(np.repeat(G[:, ::2, ::2], 2, 1), 2, 2)
    kind[:] = np.where((G.max(0) > 0.22) & ((G > 0.15).sum(0) > 1), 1, kind)

    def fn(X_, Y_, k):
        a, W = lens(k)
        yy = np.clip((Y + 0.95 * amp * W + amp * 0.35 * bz) * F.SS, w[0].start, s.H - 1).astype(int)
        xx = np.clip((X + 0.55 * amp * np.cos(a)) * F.SS, 0, s.W - 1).astype(int)
        c = M[yy, xx]
        g = smooth(0.55, 1.10, W)
        c = c * (1 + (0.26 + 0.10 * f[..., None]) * W[..., None])
        c = lerp(c, rgb8("#86a4e0"), 0.34 * g * (1 - 0.5 * f))
        g2 = smooth(-0.35, 0.95, W + 0.3 * bz)
        dark = lerp(c, rgb8("#152660"), 0.80)                              # the water between is all of one night
        c = np.where((kind == 1)[..., None], lerp(dark, ramp(["#4a3450", "#9c5832", "#e08c38", "#ffbe50", "#ffdc80", "#fff0b8"], G[k]), smooth(0.02, 0.22, G[k])), c)
        c = np.where((kind == 2)[..., None], lerp(c, ramp(["#2c4488", "#7088c0", "#c8c8cc", "#fff0c8"], g2), smooth(-0.6, 0.1, W)), c)
        c = np.where((kind == 3)[..., None], lerp(c, ramp(["#4c66a8", "#a8b0c8", "#fff0c8", "#fffbec"], g2), smooth(-0.9, 0.0, W)), c)
        return np.clip(c, 0, 1), np.ones_like(X)
    s.rip = w, fn
    s.gilt = np.zeros((s.h, 320), bool)
    s.gilt[s.small(w)] = kind[::2, ::2] > 0
    s.paint(w, fn(X, Y, 0)[0], aa(110 - Y))


def water(s, before, extra=None):
    free = s.down((np.abs(s.rgb - before).max(-1) < 2e-3).astype(np.float32)) > 0.99
    if extra is not None:
        free &= extra
    s.animate("water", s.rip[0], s.rip[1], FW, NW - 16, 130, free=free & ~s.gilt)
    left = np.arange(320)[None] < 100                                    # the moon's road, and the gold
    s.animate("moonroad", s.rip[0], s.rip[1], FW, 4, 130, free=free & s.gilt & left)
    s.animate("gilt", s.rip[0], s.rip[1], FW, 9, 130, free=free & s.gilt & ~left)
    # and what the water throws up again, under the arches near them: strands that wander over the stone
    w, face, rev = s.under
    X, Y = s.grid(w)
    ok = s.down(((rev < -0.4) & (np.abs(s.rgb[w] - face).max(-1) < 2e-3)).astype(np.float32)) > 0.99
    px, py = X[::2, ::2], Y[::2, ::2]
    near = np.exp(-((px - 266) / 42) ** 2) + 0.9 * np.exp(-((px - 186) / 26) ** 2)
    n = py / 6.0 - 0.05 * px + 2.6 * noise(px, py, (5, 7), 6)
    on = ok & (px > 176) & (np.mod(n, 1) < 0.30 + 0.35 * near * noise(px, py, (9, 6), 8) * 2) & (near > 0.30)
    lane = np.repeat(np.repeat(np.floor(np.mod(n * 0.5 + 0.13 * px, 1) * 4), 2, 0), 2, 1)
    keep = np.zeros((s.h, 320), bool)
    keep[s.small(w)] = on

    def strands(X_, Y_, k):
        g = np.maximum(np.cos(TAU * (lane / 4 - k / FW)), 0) ** 1.4
        return ramp(["#1c2048", "#6c4040", "#b86c38"], 0.16 + 0.62 * g), np.ones_like(X)
    s.animate("strands", w, strands, FW, 4, 130, free=keep)
    s.paint(w, strands(X, Y, 0)[0], np.repeat(np.repeat(on, 2, 0), 2, 1))


# ===================================================================================== small lights ==
def beam(s):
    """The headlamp's cone, in four flat steps of light; -> where it is, on the glass, and the painter of the snow that flies in it."""
    x0, y0, S = at(LAMP[0] - 3.5, LAMP[1])
    w = s.win(9, 70, x0, 150)
    X, Y = s.grid(w)
    r = x0 - X + 2
    v = (Y - y0 - 0.075 * r) / (3.0 + 0.175 * r)
    by, bz = bayers(X, Y)
    a = np.exp(-np.abs(v) ** 3 * 1.2) * np.clip(1 - r / 74, 0, 1) ** 0.9
    a = np.clip(a, 0, 1) * (np.abs(v) < 1.25)
    lvl = np.floor(np.clip(a + bz * 0.12, 0, 0.99) * 5) / 4
    s.paint(w, ramp(["#7c8cba", "#b8b4b8", "#ffe8b4", "#fff8dc"], lvl), lvl * 0.85)
    s.glow(w, np.exp(-np.hypot(X - x0, Y - y0) / 5) * 0.8, rgb8("#fff0c0"))
    on = np.zeros((s.H, s.W), np.float32)
    on[w] = np.abs(v) < 1.0
    on = s.down(on) > 0.4
    rng = np.random.default_rng(4)
    tr = [(rng.uniform(4, x0 - 4), rng.uniform(y0 - 16, y0 + 22), rng.uniform(0, 1), rng.uniform(0.7, 1.0)) for _ in range(30)]
    FB, DX, DY = 8, 3.6, 0.55
    bg = s.rgb[w].copy()

    def fn(X_, Y_, k):
        al = np.zeros_like(X)
        for x, y, p, b in tr:
            for j in range(-4, 4):
                q = k + p * FB + j * FB
                e = seg(X, Y, (math.floor(x + DX * q) + 0.5, math.floor(y + DY * q) + 0.5), (math.floor(x + DX * q) + 2.0, math.floor(y + DY * q) + 0.6)) - 0.55
                al = np.maximum(al, (e < 0) * b)
        al = al * np.clip(0.35 + lvl * 1.6, 0, 1)
        return lerp(bg, rgb8("#fffdf0"), al), (al >= 0).astype(np.float32)
    s.animate("beam", w, fn, FB, 8, 60, free=on)
    return ~on


def bulbs(s):
    """The tree's lamps: a hot core, a coloured body, a halo on the needles; and the fire in the cab, the windows of the halt."""
    N = 24
    HUE = [("#f82818", "#ffb090"), ("#ffa810", "#fff4b0"), ("#20d850", "#d0ffc0"), ("#3888ff", "#d0ecff")]
    lamps = lights_on_tree()
    x, y, S = at(157.5, -16)
    w = s.win(x - 15 * S, y - 40 * S, x + 15 * S, y + 2)
    X, Y = s.grid(w)
    bg = s.rgb[w].copy()

    def level(c, k):
        return 0.30 + 0.70 * (0.5 + 0.5 * math.cos(TAU * (k / N - c / 4.0))) ** 1.5

    px, py = np.floor(X) + 0.5, np.floor(Y) + 0.5                        # whole pixels: a core, four round it that are its colour
    sh = np.stack([np.hypot(px - a, py - b) for a, b, _ in lamps])
    hue, d0 = np.array([h for _, _, h in lamps])[sh.argmin(0)], sh.min(0)
    for h in range(4):                                                   # what each throws on the needles
        s.glow(w, (hue == h) * np.exp(-(d0 / 2.1) ** 2) * 0.50, rgb8(HUE[h][0]))
    bg = s.rgb[w].copy()
    sx, sy = math.floor(x) + 0.5, math.floor(y - 37.0 * S) + 0.5            # the star
    ds, ray = np.hypot(px - sx, py - sy), np.minimum(np.abs(px - sx), np.abs(py - sy))

    def tree(X_, Y_, k):
        c = bg.copy()
        for h in range(4):
            b, m = np.float32(level(h, k)), hue == h
            c = np.where((m & (d0 < 1.1))[..., None], rgb8(HUE[h][0]) * (0.38 + 0.62 * b), c)
            c = np.where((m & (d0 < 0.5))[..., None], lerp(rgb8(HUE[h][0]), rgb8(HUE[h][1]), b), c)
        b = np.float32(0.5 + 0.5 * math.cos(TAU * k / N * 3))
        c = np.where((ray < 0.5)[..., None] & (ds < 2.6)[..., None], rgb8("#e0a030") * (0.75 + 0.25 * b), c)
        c = np.where((ds < 1.3)[..., None], lerp(rgb8("#ffd050"), rgb8("#fff4b0"), b), c)
        return np.clip(c, 0, 1), ((d0 < 1.1) | (ray < 0.5) & (ds < 2.6) | (ds < 1.3)).astype(np.float32)
    s.paint(w, *tree(X, Y, 0))
    s.animate("tree", w, tree, N, 11, 95)
    hole, cw = s.cab
    X1, Y1 = s.grid(cw)
    t = Track(s, cw)
    cbg = s.rgb[cw].copy()
    FL = [0.5 + 0.5 * hash2(k, 3, 5) for k in range(N)]
    FL = [(FL[k - 1] + 2 * FL[k] + FL[(k + 1) % N]) / 4 for k in range(N)]

    def cab(X_, Y_, k):
        b = FL[k]
        g = np.exp(-(np.hypot((t.u - 88) / 11, (t.q + 30) / 10)) ** 2)
        return np.clip(cbg * (0.70 + 0.42 * b) + 0.12 * b * g[..., None] * np.array([1, 0.8, 0.4]), 0, 1), aa((hole + 0.8) * t.S)
    s.animate("lamps", cw, cab, N, 6, 95)
    for i, (x0, y0, x1, y1, key, _) in enumerate(s.lit + [(h[0] - 1, h[1] - h[2] * 0.5, h[0] + 1, h[1] - h[2] * 0.5 + 2, j, None) for j, h in enumerate(HAMLET)]):
        ww = s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        v = s.rgb[ww].copy()
        on = (v[..., 0] > 0.55) & (v[..., 0] > v[..., 2] + 0.12)

        def fn(X_, Y_, k, v=v, on=on, i=i):
            return v * (0.70 + 0.34 * FL[(k + 7 * i) % N]), on.astype(np.float32)
        s.animate("lamps", ww, fn, N, 6, 95)


def stars(s):
    rng = np.random.default_rng(12)
    N = 0
    while N < 46:
        x, y = math.floor(rng.uniform(12, 308)) + 0.5, math.floor(rng.uniform(11, 84)) + 0.5
        if math.hypot(x - MOON[0], y - MOON[1]) < 27 or s.rgb[int(y * 2), int(x * 2)].max() > 0.40:
            continue
        N += 1
        w = s.win(x - 2, y - 2, x + 2, y + 2)
        X, Y = s.grid(w)
        dx, dy = np.abs(X - x), np.abs(Y - y)
        core = (dx < 0.5) & (dy < 0.5)
        if N > 16:
            s.glow(w, core * rng.choice([0.3, 0.45, 0.65]), rgb8("#dfe8ff"))
            continue
        big, ph = N < 6, rng.integers(0, 12)
        ray = (((dx < 0.5) & (dy < 1.5)) | ((dy < 0.5) & (dx < 1.5))) if big else core

        def fn(X_, Y_, k, core=core, ray=ray, ph=ph):
            b = 0.35 + 0.65 * max(0.0, math.cos(TAU * (k + ph) / 12)) ** 3
            return np.broadcast_to(rgb8("#f4f8ff"), core.shape + (3,)), np.where(core, b, np.where(ray, max(0.0, b - 0.35) * 0.8, 0))
        s.animate("stars", w, fn, 12, 3, 170)


def snowfall(s):
    """Two depths of it, driven back by the way we go."""
    m = np.ones((s.h, 320), bool)
    m[:9] = m[231:] = False
    m[:, :9] = m[:, 311:] = False
    yy = np.arange(s.h)[:, None]
    c = s.down(np.clip(s.rgb, 0, 1))
    m &= (c[..., 2] > c[..., 0] + 0.03) & (c.mean(-1) < 0.46)
    s.snow("snowfar", m & (yy < 62), ((14, 1, 1.0, 0.55),), n=6, ms=75, backs=1, slant=1.1, tol=0.055, seed=5)
    s.snow("snownear", m, ((13, 2, 2.0, 0.95),), n=6, ms=60, backs=2, slant=0.8, tol=0.062, seed=8)


# ================================================================================ what runs under it ==
def waves(g, period, seed):
    """-1..1, and the same again every `period`."""
    a = TAU * g / period
    return 0.45 * np.sin(a + seed) + 0.35 * np.sin(2 * a + 2.1 * seed) + 0.30 * np.sin(3 * a + 3.7 * seed)


def deck(t, k):
    """The snow, the sleepers and the edge of the deck, going by: (rgb, alpha). k in ticks; the same again after 16."""
    u, q = t.u, t.q
    g = u - STEP * k / 8.0
    P = 2 * STEP
    lip = 9.0 + 1.1 * waves(g, P, 1.0)
    f = (q - 0.4) / 8.5
    tone = 0.62 + 0.22 * waves(g + 2.2 * q, P, 2.0) + 0.20 * np.exp(-((q - lip + 1.4) / 1.0) ** 2) - 0.18 * (1 - smooth(0.0, 0.5, f))
    m = np.mod(g, STEP) - STEP / 2
    sl = np.maximum(np.abs(m) - 2.3, np.abs(q - 2.4 - 0.25 * waves(g, P, 5)) - 1.5)
    c = ramp(SNOW, steps(tone, 8, 0.5))
    c = lerp(c, rgb8("#1a1226"), aa(sl * t.S))
    c = lerp(c, ramp(SNOW, 0.80), aa(np.maximum(np.abs(m) - 2.0, np.abs(q - 0.9) - 0.5) * t.S))
    c = golden(c, t.warm)
    return c, aa((q - lip) * t.S) * aa((0.9 - q) * t.S)


def golden(c, k):
    """Lamplight on snow: gold, as bright as what it falls on, and rose where it ends."""
    lum = np.asarray(c, np.float32).mean(-1, keepdims=True)
    g = ramp(["#7a5080", "#d08448", "#ffb850", "#ffe8a4"], k) * (0.30 + 1.00 * lum)
    return np.clip(lerp(c, g, smooth(0.04, 0.40, k)), 0, 1)


def spill(t):
    """Where the windows' light and the fire's lie on the deck."""
    u, q = t.u, t.q
    o = 0.55 * np.exp(-(np.hypot((u - 84) / 17, (q - 2) / 9)) ** 2)
    for a in CARS:
        for i in range(5):
            o = np.maximum(o, 0.50 * np.exp(-(np.hypot((u - a - 16.2 - 9.9 * i - 0.3 * (q - 2)) / 5.2, (q - 6) / 6)) ** 2.6))
    return np.maximum(o, 0.42 * np.exp(-(np.hypot((u - 157) / 14, (q - 4) / 7)) ** 2)).astype(np.float32)


def wheel(t, c, r, k):
    """One wheel after k ticks. A small one has four spokes, a driver eight: the rim's speed is the same."""
    x, y = t.u - c[0], t.q - c[1]
    big = r > 8
    n = 8 if big else 4
    d = np.hypot(x, y)
    a = np.arctan2(y, x) + TAU * k / 8.0 / n
    v = (np.abs(np.mod(a * n / TAU + 0.5, 1) - 0.5)) * TAU / n * d
    tyre, hub = r * (0.86 if big else 0.80), 3.0 if big else 1.9
    out = np.zeros(d.shape + (3,), np.float32) + rgb8("#07060e")
    lit = -(x * 0.55 + y * 0.83) / r
    sp = v - ((1.0 + 0.5 * (1 - d / r)) if big else 1.05)
    out = lerp(out, ramp(RED, 0.60 + 0.20 * lit), aa(np.maximum(sp, d - tyre + 0.5) * t.S))
    out = lerp(out, ramp(RED, 0.50 + 0.25 * lit), aa((np.abs(d - tyre + 1.0) - 0.9) * t.S))
    out = lerp(out, ramp(RED, 0.66 + 0.25 * lit), aa((d - hub) * t.S))
    out = lerp(out, ramp(BRASS, 0.7), aa((d - hub * 0.45) * t.S))
    out = lerp(out, ramp(STEEL, 0.62 + 0.40 * lit), aa((np.abs(d - (tyre + r) / 2) - (r - tyre) / 2) * t.S))
    return out, aa((d - r) * t.S)


def under(t):
    """What the wheels are seen past: nothing of plate, cylinder, plough, steps."""
    u, q = t.u, t.q
    o = np.maximum(box(u, q, 13.0, -17, 28.0, -6.2, 2.4), -99)
    o = np.minimum(o, poly(u, q, [(2.0, -13.0), (2.8, -2.0), (-14, -2), (-14, -14)]))
    o = np.minimum(o, np.maximum(q + 16.0, np.abs(u - 52) - 53))
    o = np.minimum(o, np.maximum(q + 12.2, np.abs(u - 121) - 16))
    o = np.minimum(o, np.maximum(q + 10.8, 137 - u))
    return aa((-o - 0.3) * t.S) * aa((-o) * t.S)


def rods(s):
    """The crank pins, the rod that couples the drivers, the one that drives them, and the crosshead."""
    w = s.win(X0 + 26, 122, X0 + 92, 152)
    N = 24

    def fn(X, Y, k):
        t = Track(s, w)
        u, q = t.u, t.q
        a = -TAU * k / N
        p = [(x + 5.6 * math.cos(a), -R1 + 5.6 * math.sin(a)) for x, r in WHEELS if r == R1]
        L = 46.0
        ch = (p[1][0] - math.sqrt(L * L - (p[1][1] + 11.5) ** 2), -11.5)
        P = [(box(u, q, 27, -12.1, ch[0], -10.9), STEEL, dict(tone=0.85 - 0.3 * (q + 11.5), outline=0.4)),
             (box(u, q, ch[0] - 2.2, -13.8, ch[0] + 2.2, -9.2, 0.5), STEEL, dict(tone=0.55 - 0.1 * (q + 11.5), outline=0.5)),
             (seg(u, q, *p) - 1.15, STEEL, dict(tone=0.62 - 0.35 * (q - p[0][1]), outline=0.55))]
        for c in p:
            P.append((circle(u, q, c, 2.1), STEEL, dict(tone=0.70 - 0.2 * (q - c[1]), outline=0.5)))
            P.append((circle(u, q, c, 0.8), BRASS, dict(tone=0.8 + 0 * u, outline=0)))
        P.append((taper(u, q, ch, p[1], 0.95, 1.3), STEEL, dict(tone=0.92 - 0.25 * (q - (ch[1] + p[1][1]) / 2), outline=0.55)))
        P.append((circle(u, q, p[1], 1.0), BRASS, dict(tone=0.85 + 0 * u, outline=0.3)))
        rgb, al = figure([(d * t.S,) + tuple(r) for d, *r in P], X, Y, line_=INK)
        return rgb, al * (q > -16.2) * (u > 27.2)
    s.clip("rods", w, fn, N, {"run": [(k, TICK * 64 // N) for k in range(N)]}, hold="run", dither=0.0)


def running(s):
    w = s.win(0, 108, 320, 164)
    t = Track(s, w)
    t.warm = np.clip(spill(t) + (bayers(t.X, t.Y)[1] * 0.22) * (spill(t) > 0.08), 0, 1)
    free = under(t)

    def fn(X, Y, k):
        c, a = deck(t, k)
        for x, r in WHEELS:
            if x - r > t.u.max():
                continue
            j = (slice(None), slice(*np.clip([np.searchsorted(t.u[0], x - r - 1), np.searchsorted(t.u[0], x + r + 1)], 0, t.u.shape[1])))
            z = type("T", (), dict(u=t.u[j], q=t.q[j], S=t.S[j]))
            wc, wa = wheel(z, (x, -r), r, k)
            wa = wa * free[j]
            c[j] = lerp(c[j], wc, wa)
            a[j] = 1 - (1 - a[j]) * (1 - wa)
        return c, a
    c, a = fn(None, None, 0)
    s.paint(w, c, a)
    rail = np.abs(t.q - 0.35)
    s.paint(w, ramp(STEEL, 0.80 - 0.35 * t.warm * 0), aa((rail - 0.55) * t.S))
    big = lambda m: s.down(np.pad(m.astype(np.float32), ((w[0].start, s.H - w[0].stop), (0, 0)))) > 0.5  # noqa: E731
    lit = big((t.warm > 0.10) & (t.q > 0.4))
    s.animate("run", w, fn, 16, 22, TICK, free=~big(rail < 0.35) & ~lit)
    s.animate("pools", w, fn, 16, 10, TICK, free=~big(rail < 0.35) & lit)


# ========================================================================================= the steam ==
NS, NC, NP = 14, 38, 2                                      # frames, colours
WAY = [(-6, 97.0), (0, 90.0), (6, 82.0), (15, 75.5), (30, 73.0), (60, 72.0), (110, 72.5), (170, 72.0), (260, 71.0)]
STEAM = ("#1a2658", "#2c3c78", "#46599c", "#6c82c0", "#9db2e2", "#ccdbf8", "#f4f8ff")


DK, DT = 1.2, 0.08                                   # its shading: a dither of the place in the round, and one of the tone
_h, _y = np.array(WAY).T
GLOW = ("#2a2e68", "#544c80", "#887490", "#c49a94", "#f0c09c", "#ffe8c4")


def way(h):
    """The middle of it, `h` pixels back from the chimney, and half its height."""
    p = np.maximum(h, 0)
    return np.interp(h, _h, _y), 4.8 + 1.16 * p ** 0.50 + 1.4 * np.sin(p / 19.0 + 0.6) * np.minimum(p / 40, 1)


def puffs(k):
    """Every ball of it at frame k: x, y, radius, how much it stands out, its speed. NP to a round. The lanes they go in wind about
    each other, so that no row of beads is seen."""
    out = []
    for i in range(-3, 80):
        p = (i / NP + k / NS) * NP / 4.0
        h = 21.0 * (math.exp(p / 4.3) - 1)                               # how far back it has come
        if h > 275 or h < -7:
            continue
        j = i % NP
        y, R = way(h)
        a = math.log(max(h, 0) + 14) * 4.6 + j * TAU / NP
        out.append((X0 + 15.9 + h, float(y + 0.50 * R * math.sin(a)), float(R * (0.86 + 0.18 * math.sin(a * 1.7 + 1 + j))), float(0.42 * R * math.cos(a)), (h + 21) / 4.3 * NP / 4.0 / NS))
    return out


def steam(X, Y, k, dk, bump):
    """-> the way its surface looks (across, down), how deep it lies in a fold, coverage."""
    z = np.full(X.shape, -1e3, np.float32)
    nx, ny, al, z2 = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X), z.copy()
    b1, b2 = bump
    for x, y, r, up, v in puffs(k):
        a, b = (X - x - v * dk) / r + b1, (Y - y) / r + b2
        d = a * a + b * b
        q = np.sqrt(np.maximum(1 - d, 0)) * r + up
        q = np.where(d < 1, q, -1e3)
        on = q > z
        z2 = np.where(on, z, np.maximum(z2, q))
        z, nx, ny = np.where(on, q, z), np.where(on, a, nx), np.where(on, b, ny)
        al = np.maximum(al, smooth(1.0, 0.90, np.sqrt(d)))
    return nx, ny, np.exp(-np.minimum(z - z2, 50) / 1.6), al


def bayers(X, Y):
    i, j = np.floor(X).astype(int) % 4, np.floor(Y).astype(int) % 4
    return F.BAYER4[j, i] - 0.5, F.BAYER4[(j + 1) % 4, (i + 2) % 4] - 0.5


def plume(s):
    w = s.win(X0 + 6, 40, 320, 108)
    X, Y = s.grid(w)
    b1 = (fbm(X, Y, 12, 3, 3) - 0.5) * 0.85
    b2 = (fbm(X, Y, 12, 8, 3) - 0.5) * 0.85
    dy, half = way(X - X0 - 15.9)
    low = np.clip((Y - dy) / half, -1.2, 1.2)                            # -1 at its crest, 1 at its belly
    fire = np.exp(-np.maximum(X - X0 - 14, 0) / 22) * 0.9 + 0.50 * np.exp(-((X - 171) / 18) ** 2) + 0.48 * smooth(196, 250, X)
    warm = fire * smooth(-0.35, 1.0, low)
    # behind it the air is full of what it leaves: a calm ground for its edges
    hz = smooth(1.75, 0.9, np.abs((Y - dy) / half)) * smooth(X0 + 14, X0 + 70, X)
    s.paint(w, rgb8("#30468a"), 0.60 * hz)
    by, bz = bayers(X, Y)
    bg = s.rgb[w].copy()

    def fn(X_, Y_, k):
        nx, ny, fold, al = steam(X, Y, k, by * DK, (b1, b2))
        t = 0.50 - 0.30 * nx - 0.32 * ny - 0.20 * low - 0.16 * fold + bz * DT
        c = ramp(STEAM, steps(t, 9, 0.5))
        lit = np.clip(warm * (0.45 + 0.75 * ny + 0.45 * nx - 0.3 * fold) + bz * 0.10, 0, 1)
        c = lerp(c, ramp(GLOW, np.clip(0.02 + 0.70 * t + 0.62 * lit, 0, 1)), smooth(0.02, 0.80, lit) * 0.80)
        al = np.maximum(al, smooth(1.0, 0.8, np.abs(low)) * (X > X0 + 30)) * smooth(X0 + 6, X0 + 9, X)
        return lerp(bg, c, al), (al > 0.02).astype(np.float32)
    c, a = fn(None, None, 0)
    s.animate("steam", w, fn, NS, NC, 85)
    s.paint(w, c, a)


# =================================================================================== the near bank ==
def bank(s):
    """A point of land at the left: the halt."""
    w = s.win(0, 176, 190, 240)
    X, Y = s.grid(w)
    top = 193 + 3.0 * np.sin(X / 21.0) + 0.0030 * np.maximum(X - 62, 0) ** 2.15 + 1.2 * noise(X, X * 0, 9, 3)
    d = Y - top
    roll = fbm(X + d * 0.6, Y, (46, 12), 4, 2) - 0.5
    t = 0.58 - 0.0085 * d + 0.26 * roll + 0.30 * np.exp(-np.maximum(d, 0) / 1.6)
    c = town.lamplight(ramp(SNOW, steps(t, 12, 0.5)), town.warmth(X, Y, 0.40, [(46, 211, 34, 0.95), (87, 214, 15, 0.7)]))
    s.paint(w, rgb8("#060c26"), aa(-d - 1.2) * 0.7)
    s.paint(w, c, aa(-d))


def halt(s):
    s.lit, s.smoke, s.fairy = [], [], []
    keep, town.LAMPS, town.warmth = (town.LAMPS, town.warmth), [], lambda X, Y, flat=0.42, lamps=None: np.full(X.shape, 0.30, np.float32)
    fir(s, 17.5, 206, 43, 14, 63, side=-1)
    town.cabin(s, 28, 210, 27, 22, 15, 15, seed=6, sp=2.7, wall="log", windows=((0.25, 0.32, 6.6, 7.4), (0.5, 1.22, 4.8, 5.0)), door=(0.70, 7.0, 11.5), side=(0.5,), chimney=0.55, ov=3.0, thick=4.6, ck=0.8, lamps=0)
    town.LAMPS, town.warmth = keep


def fg(s):
    """What is nearest, dark, and heavy with snow."""
    fir(s, 305.5, 252, 98, 27, 87, side=-1, dim=0.0)
    fir(s, 8.5, 246, 58, 17, 82, side=-1)


# ============================================================================================ life ==
SKIN = ("#8c4030", "#d88c60", "#ffd0a0", "#fff0d4")
CLOTH = ("#0a1030", "#1c2c5c", "#38508c", "#7090c8")
WOOL = {"red": ("#4a0818", "#a01828", "#dc3c34", "#ff8c68"), "green": ("#0a2a24", "#1c6448", "#3ca070", "#94dca0"), "gold": ("#6a3408", "#c08020", "#ffc848", "#fff0a8")}


def driver(s):
    """He leans on the sill, moustache and cap, and looks ahead; then he sees us."""
    x0, y0, S = at(97, -32)
    w = s.win(x0 - 13, y0 - 21, x0 + 11, y0 + 5)
    # look: -1 ahead (left), 0 at us; arm: the angle of the waving one (None: on the sill); eyes; smile; bob
    P = [dict(), dict(eyes=0), dict(look=0.5), dict(look=1, smile=1), dict(look=1, smile=1, arm=-50), dict(look=1, smile=1, arm=-82), dict(look=1, smile=1, arm=-112), dict(look=1, smile=1, eyes=0), dict(bob=0.8)]

    def fn(X, Y, k):
        p = P[k]
        t = Track(s, w)
        u, q = t.u - 97, t.q + 32
        lk, bob = p.get("look", 0), p.get("bob", 0)
        h = (-2.6 + 0.9 * lk, -8.6 + bob)
        L = []
        f = lambda d, c, **o: L.append((d * t.S, c, dict(dict(r=2.4, outline=0.6, light=(-0.7, -0.6)), **o)))  # noqa: E731
        sill = q - 0.3
        f(np.maximum(union(ellipse(u, q, (0.4, 0.0), 5.2, 5.4), box(u, q, -4.6, -1.5, 5.4, 4)), sill), CLOTH)
        f(taper(u, q, (-2.2, -4.6), (1.6, -4.4), 1.3, 1.2), WOOL["red"], r=1.2, outline=0.4)
        f(circle(u, q, h, 3.5), SKIN, r=3.0, bias=0.10)
        f(circle(u, q, (h[0] + 2.9 - 0.6 * lk, h[1] + 0.3), 0.9), SKIN, r=0.8, outline=0.3)
        nose = (h[0] - 3.4 + 2.5 * lk, h[1] + 0.5)
        f(circle(u, q, nose, 1.0), SKIN, r=0.9, bias=0.12, outline=0.3 if not lk else 0)
        f(ellipse(u, q, (h[0] - 1.9 + 1.6 * lk, h[1] + 1.8), 2.0, 0.85), ("#7c7488", "#e8e0e0", "#ffffff"), r=0.8, outline=0.0)
        if p.get("smile"):
            f(ellipse(u, q, (h[0] - 0.3, h[1] + 2.8), 1.1, 0.5), ("#6a1018", "#b03038"), outline=0)
        for ex in ((h[0] - 1.9,) if not lk else (h[0] - 1.5, h[0] + 0.9)):
            if p.get("eyes", 1):
                f(ellipse(u, q, (ex, h[1] - 0.3), 0.6, 0.85), ("#160c1c",) * 2, outline=0)
            else:
                f(box(u, q, ex - 0.9, h[1] - 0.3, ex + 0.7, h[1] + 0.2), ("#5c2418",) * 2, outline=0)
        f(np.maximum(ellipse(u, q, (h[0] + 0.5, h[1] - 2.3), 4.0, 2.9), q - h[1] + 2.0), CLOTH, bias=0.10, r=2.2)
        f(taper(u, q, (h[0] - 3.4 + 1.6 * lk, h[1] - 2.1), (h[0] + 1.0 + 1.2 * lk, h[1] - 2.3), 0.7, 0.7), ("#05060e", "#1c2444", "#5c74ac"), r=0.6, outline=0.4)
        f(circle(u, q, (h[0] - 0.6 + 0.9 * lk, h[1] - 3.0), 0.75), WOOL["gold"], r=0.6, outline=0)
        a = p.get("arm")
        if a is None:
            f(taper(u, q, (4.0, -2.6), (-3.4, -0.2), 1.7, 1.5), CLOTH, bias=0.12, r=1.6)
            f(circle(u, q, (-4.4, -0.2), 1.5), SKIN, r=1.3, outline=0.5)
        else:
            e = (5.6, -5.0)
            z = (e[0] + 5.6 * math.cos(math.radians(a)), e[1] + 5.6 * math.sin(math.radians(a)))
            f(union(taper(u, q, (3.4, -2.4), e, 1.7, 1.5), taper(u, q, e, z, 1.5, 1.3)), CLOTH, bias=0.12, r=1.6)
            f(union(circle(u, q, (z[0] + 0.3, z[1] - 1.1), 1.6), taper(u, q, (z[0] + 0.3, z[1] - 1.1), (z[0] + 0.8, z[1] - 3.2), 1.0, 0.7)), SKIN, r=1.4, bias=0.1, outline=0.5)
        return figure(L, X, Y, line_=INK)
    look = [(2, 140), (3, 900)]
    s.clip("driver", w, fn, len(P), {
        "ride": [(0, 700), (8, 700), (0, 700), (8, 700), (1, 130), (0, 900), (8, 700)],
        "wave": look + [(4, 160), (5, 150), (6, 220), (5, 150), (4, 220), (5, 150), (6, 220), (5, 150), (4, 200), (3, 600), (7, 130), (3, 700), (2, 160), (0, 300)],
        "nod": look + [(7, 130), (3, 800), (2, 150), (0, 300)]}, hold="ride", dither=0.0)


FOLKX, FOLKY = 84.5, 214.0


def lantern(f, U, V, h, k=1.0):
    """In a hand at h: a ring, a cage, the flame."""
    c = (h[0] + 0.2, h[1] + 4.6)
    f(seg(U, V, h, (c[0], c[1] - 2.6)) - 0.35, ("#160c1c",) * 2, outline=0)
    f(box(U, V, c[0] - 2.0, c[1] - 2.5, c[0] + 2.0, c[1] + 2.4, 0.8), ("#ffb838", "#ffe890", "#fffff0"), tone=1.15 - np.hypot(U - c[0], V - c[1]) / 2.8, outline=0.7)
    f(box(U, V, c[0] - 2.3, c[1] + 2.0, c[0] + 2.3, c[1] + 3.0, 0.3), ("#160c1c", "#4a3a58"), outline=0.2)
    f(box(U, V, c[0] - 1.7, c[1] - 3.4, c[0] + 1.7, c[1] - 2.2, 0.4), ("#160c1c", "#4a3a58"), outline=0.2)


def greeter(s):
    """She has come out with the lantern, and swings it for the train."""
    S = 1.12
    w = s.win(FOLKX - 13, FOLKY - 33, FOLKX + 20, FOLKY + 3)
    H = [(8.2, -18.0), (8.9, -20.4), (9.2, -22.6), (8.9, -24.6), (8.2, -26.4)]
    P = [(H[0], 0, 10), (H[1], 0, 12), (H[2], 0, 16), (H[3], 1, 20), (H[4], 1, 24), (H[0], 2, 10), ((8.0, -16.6), 0, 6)]

    def fn(X, Y, k):
        h, m, up = P[k]

        def before(f, U, V, h1, h2):
            lantern(f, U, V, h2)
        q = town.person(X, Y, (FOLKX, FOLKY), S, sg=1, view="side", coat=WOOL["red"], hat="knit", hatc=WOOL["green"], scarf=("#c89020", "#ffe080"), hair="#6a3a20", hem=-3.0,
                        hand2=h, hand1=(1.6, -7.6) if m < 2 else (4.4, -12.6), look=up, mouth="o" if m == 1 else None, eyes="shut" if m == 2 else "open", scarfy=0.0, before=before, light=(0.8, -0.5))
        return q
    s.clip("greeter", w, fn, len(P), {
        "stand": [(0, 900), (6, 700), (0, 800), (6, 600), (0, 500), (5, 140), (0, 700), (6, 700)],
        "swing": [(1, 110), (2, 110), (3, 120), (4, 200), (3, 120), (2, 110), (1, 110), (0, 160), (1, 110), (2, 110), (3, 120), (4, 200), (3, 120), (2, 110), (1, 110), (0, 160),
                  (1, 110), (2, 110), (3, 120), (4, 260), (3, 120), (2, 110), (1, 110), (0, 400)]}, hold="stand", dither=0.0)


def hound(s):
    x, y = 108.5, 217.0
    w = s.win(x - 14, y - 23, x + 14, y + 3)
    M = ["sit", "wag", "up", "howl"]

    def fn(X, Y, k):
        return town.dog(2 * x - X, Y, (x, y), 1.2, M[k])
    s.clip("dog", w, fn, 4, {
        "sit": [(0, 2600), (1, 140), (0, 140), (1, 140), (0, 1900)],
        "wag": [(0, 130), (1, 130)] * 7 + [(0, 300)],
        "bark": [(2, 400), (3, 170), (2, 160), (3, 170), (2, 700), (1, 130), (0, 130), (1, 130), (0, 130), (1, 130), (0, 300)]}, hold="sit", dither=0.0)


def child(s):
    """Somebody small at the second window has seen the dog."""
    a = CARS[0] + 16.2 + 9.9 * 1
    x0, x1 = at(a - 4.6)[0], at(a + 4.6)[0]
    w = s.win(x0, 100, x1, 126)

    def fn(X, Y, k):
        t = Track(s, w)
        u, q = t.u - a, t.q
        d = box(u, q, -3.9, -35.6, 3.9, -24.4, 1.0)
        g = np.clip(1.05 - np.hypot(u / 7.5, (q + 33.5) / 11), 0, 1)
        c = ramp(["#b85418", "#f0982c", "#ffd060", "#fff4b8"], g)
        dy = (0, -0.5, -0.5, 0)[k]
        h = (-0.7, -28.6 + dy)
        lay = lambda c, e, col: lerp(c, rgb8(col), aa(e * t.S))  # noqa: E731
        c = lay(c, ellipse(u, q, (-0.7, -23.4), 3.0, 3.0), "#2c5cb0")
        c = lay(c, circle(u, q, h, 2.7), "#6a2c14")
        c = lay(c, circle(u, q, h, 2.35), "#ffd8a8")
        c = lay(c, np.maximum(circle(u, q, (h[0], h[1] - 0.5), 3.0), q - h[1] + 0.8), "#c02430")
        c = lay(c, circle(u, q, (h[0], h[1] - 3.4), 0.9), "#ffffff")
        if k:
            z = (2.9, -30.4) if k == 1 else (1.9, -32.0) if k == 2 else (2.6, -27.4)
            c = lay(c, seg(u, q, (1.2, -25.0), z) - 0.7, "#2c5cb0")
            c = lay(c, circle(u, q, z, 1.05), "#ffd8a8")
        return c, aa((d + 0.15) * t.S)
    s.clip("child", w, fn, 4, {"still": [(0, 1000)], "wave": [(3, 200), (1, 190), (2, 190), (1, 190), (2, 190), (1, 190), (2, 190), (1, 190), (3, 260), (0, 200)]}, hold=None, dither=0.0)


def script(s):
    oneof, times = town.oneof, town.times
    W = lambda x: ("wait", x)  # noqa: E731
    s.script = [W(5.0)] + times(3, oneof(
        [("play", "greeter", "swing"), W(1.6), ("play", "driver", "wave"), W(5.5)],
        [("play", "dog", "wag"), W(1.2), ("play", "child", "wave"), W(5.0)],
        [("play", "dog", "bark"), W(1.4), ("play", "greeter", "swing"), W(5.0)],
        [("play", "driver", "nod"), W(6.0)]) + [W(4.0)] + [("maybe", 50, 1), ("play", "child", "wave"), W(3.5)]) + [
        ("play", "greeter", "swing"), W(1.2), ("play", "dog", "bark"), W(0.8), ("play", "driver", "wave"), W(1.0), ("play", "child", "wave"), W(9.0),
        ("play", "dog", "wag"), W(7.0), ("play", "greeter", "swing"), W(8.0), ("play", "driver", "nod"), W(7.0)]


def paint(s):
    sky(s)
    mountains(s)
    stars(s)
    far_shore(s)
    hamlet(s)
    still = s.rgb.copy()
    t = Track(s, s.win(0, 120, 320, 214))
    viaduct(s, t)
    for i, c in list(enumerate(CARS))[::-1]:
        carriage(s, c, i)
    wagon(s)
    engine(s)
    wreath(s)
    lamp(s)
    running(s)
    rods(s)
    plume(s)
    bank(s)
    halt(s)
    fg(s)
    dry = beam(s)
    water(s, still, dry)
    bulbs(s)
    driver(s)
    greeter(s)
    hound(s)
    child(s)
    snowfall(s)
    script(s)


def raw(s, path, crop=None, zoom=3):
    a = np.clip(s.down(s.rgb), 0, 1)
    if crop:
        a = a[crop[1]:crop[3], crop[0]:crop[2]]
    im = Image.fromarray((a * 255).round().astype(np.uint8))
    im.resize((im.size[0] * zoom, im.size[1] * zoom), 0).save(path)


def build():
    s = K.Card("train", art=77, runs=178)
    s.heavy[86:132, 228:311] = 4.0                                       # the windows and who sits at them
    s.heavy[84:140, 60:212] = 2.0
    s.heavy[96:112, 60:80] = 4.0
    s.heavy[184:200, 76:126] = 9.0                                       # her face, and the dog's
    s.heavy[106:119, 160:178] = 9.0                                      # and his
    s.heavy[200:222, 76:126] = 4.0
    s.heavy[42:78, 22:58] = 3.0
    paint(s)
    return s


if __name__ == "__main__":
    if sys.argv[1:2] == ["steam"]:                                       # its frames as painted, and as the card has them
        s = build()
        s.jobs = [j for j in s.jobs if j["group"] == "steam"]
        s.clips_ = []
        s.nart, s.nrun, s.bank = (90, 0, 0), (150, 0, 0), 241
        s.compile()
        q = []
        for k in range(0, 12, 3):
            wn, fn, _, _ = s.jobs[0]["items"][0]
            keep = s.rgb.copy()
            s.paint(wn, *fn(None, None, k))
            q.append(Image.fromarray((np.clip(s.down(s.rgb)[34:112, 60:320], 0, 1) * 255).astype(np.uint8)))
            s.rgb[:] = keep
            q.append(s.picture(states={"steam": k}, scale=1, crop=(60, 34, 320, 112)))
        o = Image.new("RGB", (262 * 2 * 3, 80 * 4 * 3))
        for i, im in enumerate(q):
            o.paste(im.resize((780, 234), 0), ((i % 2) * 786, i // 2 * 240))
        o.save(sys.argv[2])
        e = [np.asarray(q[i], float) - np.asarray(q[i + 1], float) for i in range(0, len(q), 2)]
        print("rms", np.sqrt(np.mean(np.square(e))))
    elif sys.argv[1:2] == ["raw"]:
        s = build()
        s.frame(K.OXBLOOD)
        s.greeting("Home for Christmas", 160, 28, 24)
        q = [int(v) for v in sys.argv[3:]]
        raw(s, sys.argv[2], q[:4] or None, q[4] if len(q) > 4 else 3)
    else:
        s = build()
        s.thrift = 0 if "fast" in sys.argv else 0.03
        s.frame(K.OXBLOOD)
        s.greeting("Home for Christmas", 160, 27, 24)
        s.save()
