#!/usr/bin/env python3
"""THE TOWN - the second scene of FIRESIDE (docs/plans/FIRESIDE-PLAN.md): Christmas Eve in a small town under the northern lights.

600 lines. Lines 0-169 are the great sky and have colours of their own, 170-399 clouds and mountains in the common ones, 400-599 the
town in its own. `python3 town.py` builds it. While painting: set TOWN_TMP to a folder and add `raw` (the painting before it has its
colours), `look` or `props` (sheets) - poses are kept there between runs. sleigh.py is the prototype this grew from.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

import cast
import firekit as F
from firekit import (aa, along, box, circle, curve, cut, ellipse, fbm, figure, hash2, lerp, melt, noise, poly, ramp,
                     relief, rgb8, seg, smooth, steps, taper, turned, union, TAU)

TMP = os.environ.get("TOWN_TMP", "/tmp")
MOON = (222.0, 116.0, 58.0)
NIGHT = (0.03, 0.035, 0.10)
G = 480.0                                                                # the valley's first unit


def dirto(X, Y, c):
    d = np.hypot(X - c[0], Y - c[1]) + 1e-6
    return (c[0] - X) / d, (c[1] - Y) / d, d


# ================================================================================ the sky ==
def sky(s):
    w = s.win(0, 0, 320, 560)
    X, Y = s.grid(w)
    c = ramp(["#070a26", "#0a1034", "#0f1a48", "#182a64", "#243c80", "#30509a", "#4460ac", "#6a74b6", "#8c84bc"], np.clip(Y / 470, 0, 1) ** 1.05)
    n = fbm(X * 0.8 + Y * 0.9, Y * 1.2 - X * 0.5, (70, 26), 5)
    c = c + (n[..., None] - 0.5) * np.array([0.05, 0.030, 0.08]) * smooth(300, 60, Y)[..., None]
    d = np.hypot(X - MOON[0], Y - MOON[1])
    g = np.exp(-np.maximum(d - MOON[2], 0) / 15) * 0.52 + np.exp(-np.maximum(d - MOON[2], 0) / 62) * 0.28
    c = c + (1 - c) * g[..., None] * np.array([0.42, 0.55, 0.88])
    s.paint(w, c)


def stars(s):
    rng = np.random.default_rng(12)
    w = s.win(0, 0, 320, 240)
    X, Y = s.grid(w)
    for i in range(230):
        x, y = rng.uniform(0, 320), rng.uniform(0, 1) ** 1.2 * 230
        if math.hypot(x - MOON[0], y - MOON[1]) < MOON[2] + 14:
            continue
        x, y = math.floor(x) + 0.5, (math.floor(y / 1.2) + 0.5) * 1.2
        b = rng.choice([0.22, 0.34, 0.5, 0.75], p=[0.5, 0.28, 0.15, 0.07]) * (1 - 0.6 * y / 240)
        q = s.win(x - 0.5, y - 0.6, x + 0.5, y + 0.6)
        s.glow(q, np.full(s.grid(q)[0].shape, b, np.float32), rgb8(rng.choice(["#cfe0ff", "#ffffff", "#ffe8c8", "#d8c8ff"])))


def moon(s):
    cx, cy, R = MOON
    w = s.win(cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3)
    X, Y = s.grid(w)
    x, y = (X - cx) / R, (Y - cy) / R
    r = np.hypot(x, y)
    t = 0.80 + 0.10 * (fbm(X, Y, 15, 3) - 0.5)
    wx, wy = x + (fbm(X, Y, 14, 8) - 0.5) * 0.30, y + (fbm(X, Y, 14, 9) - 0.5) * 0.30
    sea = np.zeros_like(x)
    for mx, my, ma, mb, q in ((-0.42, -0.38, 0.30, 0.24, 1.0), (0.02, -0.42, 0.20, 0.17, 0.85), (0.30, -0.16, 0.24, 0.20, 1.0), (-0.62, 0.02, 0.24, 0.36, 0.8),
                              (0.55, 0.10, 0.17, 0.22, 0.8), (-0.24, 0.30, 0.22, 0.16, 0.75), (0.62, -0.38, 0.12, 0.09, 0.9), (0.30, 0.16, 0.13, 0.13, 0.5)):
        sea = np.maximum(sea, q * smooth(1.18, 0.72, np.hypot((wx - mx) / ma, (wy - my) / mb)))
    t = t - 0.30 * sea * (0.8 + 0.5 * (fbm(X, Y, 9, 21) - 0.3))
    # Tycho, and what it threw out
    tx, ty = x - 0.10, y - 0.68
    a, rr = np.arctan2(ty, tx), np.hypot(tx, ty)
    ray = np.clip(noise(a * 9, a * 0, 1.0, 4) * 1.7 - 0.85, 0, 1) * smooth(1.1, 0.1, rr) * smooth(0.05, 0.12, rr)
    t = t + 0.20 * ray
    rng = np.random.default_rng(3)
    cr = [(0.10, 0.68, 0.075), (-0.30, -0.02, 0.060), (-0.58, -0.10, 0.036), (0.42, 0.42, 0.085), (0.20, 0.36, 0.055), (-0.10, 0.50, 0.060), (-0.46, 0.62, 0.075), (0.72, 0.20, 0.05)]
    for _ in range(42):
        q, k = rng.uniform(0, TAU), rng.uniform(0.1, 0.93) ** 0.6
        cr.append((k * math.cos(q), k * math.sin(q), rng.uniform(0.018, 0.045)))
    for a, b, q in cr:
        sq = math.sqrt(max(0.15, 1 - a * a - b * b))
        an = math.atan2(b, a)
        u = ((x - a) * math.cos(an) + (y - b) * math.sin(an)) / sq
        v = -(x - a) * math.sin(an) + (y - b) * math.cos(an)
        d = np.hypot(u, v) / q
        side = ((x - a) * 0.6 + (y - b) * 0.8) / q
        t = t + np.where(d < 1.0, -0.17 * side - 0.07, 0) * smooth(1.05, 0.85, d) + 0.20 * np.exp(-((d - 1.08) / 0.20) ** 2) * (0.35 - 0.65 * side)
    t = t - 0.28 * smooth(0.55, 1.02, r) ** 2 - 0.10 * (x * 0.6 + y * 0.8)
    c = ramp(["#5a6694", "#8390b4", "#aab2c8", "#d0d0d2", "#ece4d2", "#fff6de", "#fffef4"], steps(np.clip((t - 0.28) / 0.72, 0, 1), 9, 0.5))
    s.paint(w, c, aa(r * R - R, 0.9))


CLOUD = ("#121a46", "#1d2a62", "#2e3f82", "#4a60a6", "#7f97d0", "#c3d3f4", "#f4f7ff")


def cumulus(s, x0, x1, base, top, seed, n=16, lift=0.0, soft=12.0, big=1.0):
    """A moonlit heap of cloud on a flat foot: big billows behind, small ones breaking over them."""
    rng = np.random.default_rng(seed)
    H, W = base - top, x1 - x0
    puffs = []
    for i in range(n):
        f = (i + rng.uniform(0, 1)) / n
        env = math.sin(math.pi * min(1, max(0, f))) ** 0.8 * (0.72 + 0.4 * math.sin(f * 7 + seed))
        lvl = rng.uniform(0.0, 1.0) ** 0.7
        r = (0.16 + 0.24 * (1 - lvl) * rng.uniform(0.6, 1.3) + 0.10 * env) * H * big
        puffs.append((x0 + W * f, base - max(0, env * H * lvl - r * 0.75) - r * 0.1, r))
    puffs.sort(key=lambda p: p[1])
    w = s.win(x0 - 0.5 * H - 4, top - 0.3 * H, x1 + 0.5 * H + 4, base + soft)
    X, Y = s.grid(w)
    wob = (fbm(X, Y, 7, seed, 3) - 0.5)
    ragged = (fbm(X, Y, (26, 4), seed + 3, 2) - 0.5) * 16
    foot = smooth(base + soft * 0.6, base - soft * 0.7, Y + ragged)
    depth = smooth(top + H * 0.35, base + 2, Y)
    for k, (cx, cy, r) in enumerate(puffs):
        d = np.hypot((X - cx) / 1.12, Y - cy) + wob * (3 + r * 0.42) - r
        ux, uy, md = dirto(cx, cy, MOON)
        facing = ((X - cx) * ux + (Y - cy) * uy) / r
        near = math.exp(-max(0, md - 60) / 95)
        t = 0.36 + lift + 0.20 * facing + (0.16 + 0.55 * near) * smooth(-0.36 * r - 1, 0.0, d) * np.clip(0.25 + facing, 0, 1) - 0.24 * depth
        s.paint(w, ramp(CLOUD, steps(t, 12, 0.35)), aa(d, 1.0) * foot * (1 - 0.35 * smooth(0.2, 1.0, depth)))


def streak(s, cx, cy, a, b, seed, k=0.5):
    """A long thin cloud, combed out by the wind."""
    w = s.win(cx - a, cy - b * 2, cx + a, cy + b * 2)
    X, Y = s.grid(w)
    e = np.clip(1 - ((X - cx) / a) ** 2 - ((Y - cy) / b) ** 2, 0, 1)
    f = fbm(X, Y + (X - cx) * 0.05, (30, 3.4), seed, 3)
    ux, uy, md = dirto(X, Y, MOON)
    m = smooth(0.42, 0.72, f * (0.55 + 0.6 * e)) * smooth(0, 0.35, e)
    s.paint(w, ramp(CLOUD[2:], steps(0.10 + 0.95 * np.exp(-np.maximum(md - 60, 0) / 60) + 0.25 * (f - 0.5), 9, 0.4)), m * k)


def clouds(s):
    streak(s, 40, 128, 62, 8, 3, 0.7)
    streak(s, 100, 160, 74, 7, 5, 0.6)
    streak(s, 300, 78, 60, 9, 8, 0.9)
    streak(s, 168, 48, 80, 7, 12, 0.5)
    cumulus(s, 92, 222, 224, 186, 24, 15, 0.02)
    cumulus(s, -40, 100, 214, 156, 21, 17, 0.0)
    cumulus(s, 208, 352, 222, 160, 28, 18, 0.04)


def ridged(X, Z, cell, seed, octaves=5):
    """Noise with a crease along its top: what frost and ice leave of a mountain."""
    out, amp, tot, w = 0, 1.0, 0, 1.0
    for o in range(octaves):
        n = 1 - np.abs(2 * noise(X * 1.0 + 7.3 * o, Z, cell / 2.0 ** o, seed + 13 * o) - 1)
        n = n * n * w
        out, tot = out + n * amp, tot + amp
        w = np.clip(n * 1.7, 0, 1)
        amp *= 0.5
    return out / tot


PEAKS = [  # across (-1..1 is the picture), depth, height, how broad
    (-0.30, 2.30, 1.30, 0.98), (-0.02, 2.62, 0.98, 0.60), (0.66, 2.10, 0.92, 0.80), (-1.10, 2.55, 0.74, 0.75), (1.22, 2.60, 0.80, 0.70)]


def massif(s):
    """The mountain over the town: one great peak and its lesser brother, broad shoulders, a glacier between them, fans of snow at the
    foot. It is a landscape in heights, seen from the valley and lit by the moon at the right, with the green of the sky on it."""
    x0, x1, nz = -0.02, 1.02, 620
    sx = (np.arange(s.W) + 0.5) / s.W * 2 - 1
    z = np.linspace(3.5, 0.75, nz)[:, None]                               # far to near
    Xw = (sx[None] * z * 0.46).astype(np.float32)
    Z = np.broadcast_to(z, Xw.shape).astype(np.float32)

    def height(X, Z):
        base = np.zeros(X.shape, np.float32)
        wob = 0.16 * (fbm(X, Z, 0.5, 3, 3) - 0.5)
        for a, b, h, w in PEAKS:
            r_ = np.hypot(X - a + wob, (Z - b) * 0.80 + wob * 0.7) / w
            base = np.maximum(base, h * np.clip(1 - r_, 0, 1) ** 1.22 + 0.13 * h * np.exp(-(r_ * 6.0) ** 1.2))
        ice_ = np.exp(-((X - 0.20 - 0.34 * (2.3 - Z) - 0.05 * np.sin(Z * 9)) / 0.085) ** 2) * smooth(1.15, 1.6, Z) * smooth(2.75, 2.3, Z)
        rough = ridged(X, Z, 0.46, 5, 5)
        fine = ridged(X, Z, 0.13, 9, 3)
        up = np.clip(base / 0.35, 0, 1)
        h = base * (0.72 + 0.50 * rough) + 0.050 * up * (fine - 0.4) * (1 - 0.8 * ice_)
        h = h - 0.05 * ice_ * up
        fan = 0.055 * smooth(1.0, 1.9, Z) * fbm(X, Z, (0.22, 0.6), 21, 3)
        return h + fan, ice_
    H, ice_ = height(Xw, Z)
    e = 0.012
    hx = (height(Xw + e, Z)[0] - H) / e
    hz = (height(Xw, Z + e)[0] - H) / e
    n = np.sqrt(hx * hx + hz * hz + 1)
    L = np.array([0.80, 0.50, 0.34])                                      # toward the moon: right, up, a little behind us
    L = L / np.sqrt((L ** 2).sum())
    lit = np.clip((-hx * L[0] + L[1] + hz * L[2] * 0.9) / n, 0, 1)
    green = np.clip((hx * 0.62 + 0.40 + hz * 0.45) / n, 0, 1)             # the aurora stands at the left
    steep = 1 / n
    rock = smooth(0.42, 0.33, steep + 0.12 * (fbm(Xw, Z, 0.05, 31, 2) - 0.5)) * smooth(0.10, 0.25, H)
    strat = 0.5 + 0.5 * np.sin(H * 52 + 5 * noise(Xw, Z, 0.2, 8))
    t = 0.10 + 0.92 * lit ** 1.1
    snow_ = ramp(["#121c50", "#213276", "#3a52a0", "#5f7cc4", "#92aee2", "#c6d8f8", "#f4f8ff"], steps(np.clip(t, 0, 1), 10, 0.4))
    stone = ramp(["#0f1238", "#1f2450", "#383c6c", "#5e5e88", "#8c88a4"], steps(np.clip(0.08 + 0.75 * lit + 0.16 * (strat - 0.5), 0, 1), 7, 0.4))
    c = lerp(snow_, stone, rock * 0.92)
    crev = ice_ * (np.abs(((Z * 26 + 2.2 * np.sin(Xw * 34)) % 1.0) - 0.5) < 0.14) * smooth(1.2, 1.5, Z)
    c = lerp(c, rgb8("#2a5a94"), crev * 0.65)
    c = c + (green ** 2 * (1 - lit) * smooth(0.25, 0.9, H))[..., None] * np.array([0.02, 0.21, 0.15]) * (1 - 0.5 * rock)[..., None]
    air = smooth(1.3, 3.4, Z) * 0.34                                      # what lies between
    c = lerp(c, rgb8("#4054a0"), air)
    # to the glass: far first, each strip covering what is behind it
    top_, eye = 452.0, 0.10
    sy = top_ - (H - eye) / Z * 338.0
    row = np.clip(((sy / F.ASPECT) * F.SS), 0, s.H).astype(np.int32)
    out = np.zeros((s.H, s.W), np.int32) - 1
    rows = np.arange(s.H)[:, None]
    lo, hi = int(225 / 1.2 * 2), int(500 / 1.2 * 2)
    for k in range(nz):
        m = rows[lo:hi] >= row[k][None]
        out[lo:hi][m] = np.broadcast_to(k, (hi - lo, s.W))[m]
    w = s.win(0, 225, 320, 500)
    k = out[w]
    cols = np.broadcast_to(np.arange(s.W)[None], k.shape)
    on = k >= 0
    pic = c[np.maximum(k, 0), cols]
    # the skyline catches the light
    edge = np.zeros(k.shape, np.float32)
    edge[2:] = ((k[2:] - k[:-2]) < -18) | (on[2:] & ~on[:-2])
    tone = lit[np.maximum(k, 0), cols]
    pic = lerp(pic, rgb8("#eef4ff"), edge * smooth(0.30, 0.65, tone) * 0.7)
    s.paint(w, pic, on.astype(np.float32))


def ridge(s, crest, y1, seed, tone, trees, h, gap, dim, bare=()):
    """A whole hill of its own: dark snow from its crest down, firs standing on it in clumps. Nothing behind shows through.
    bare: (x0, x1) stretches where no tree grows."""
    xs = np.arange(-6, 327, 3.0)
    w = s.win(0, min(crest(x) for x in xs) - 4, 320, y1)
    X, Y = s.grid(w)
    cy = np.interp(X[0], xs, [crest(x) for x in xs])[None] + (noise(X, X * 0, (7, 1), seed) - 0.5) * 1.6
    d = Y - cy
    t = tone - 0.20 * np.clip(d / 40, 0, 1) + 0.24 * (fbm(X + d, Y, (46, 11), seed + 3, 2) - 0.5) + 0.24 * np.exp(-np.maximum(d, 0) / 2.0) * (0.5 + 0.5 * X / 320)
    s.paint(w, ramp(SNOW, steps(t, 11, 0.5)), aa(-d, 1.0))
    rng = np.random.default_rng(seed)
    stand = []
    for _ in range(trees):
        x = rng.uniform(-4, 324)
        if any(a < x < b for a, b in bare) or noise(np.float32(x), np.float32(seed), 34, seed + 9) < 0.26:
            continue
        stand.append((crest(x) + rng.uniform(0, gap) ** 1.0, x))
    for y, x in sorted(stand):
        pine(s, **twin(x, y, h, seed), dim=dim, haze="#33458c", snow=0.66)


RUN = [(262, 407), (246, 413), (236, 420), (247, 428), (262, 434), (266, 442), (250, 450), (232, 455), (222, 463), (232, 471)]      # the torches' way down


def mountains(s):
    """A lesser range far off; the massif; mist in the valley at its foot; then hill before hill, each whole, down to the town."""
    for x, y, a, b, sd in ((40, 316, 1.5, 1.3, 1), (110, 330, 1.7, 1.5, 2), (214, 322, 1.4, 1.6, 3), (280, 310, 1.3, 1.4, 4), (330, 326, 1.4, 1.2, 5)):
        far_range(s, x, y, a, b, sd)
    massif(s)
    mist(s, 424, 15, 41, 0.72)
    a = lambda x: 424 + 9 * math.sin(x / 43.0 + 0.5) - 10 * math.exp(-((x - 268) / 34.0) ** 2) + 3 * math.sin(x / 13.0)  # noqa: E731
    ridge(s, a, 520, 61, 0.42, 190, 15, 14, 0.40, bare=((222, 282),))
    # the open slope: a piste, and a hut above it
    w = s.win(210, 402, 292, 478)
    X, Y = s.grid(w)
    q = curve(RUN, 7)
    d, _, sd = along(X, Y, q)
    s.paint(w, ramp(SNOW, 0.66 - 0.12 * smooth(0, 7, d) + 0.10 * (noise(X, Y, (9, 3), 4) - 0.5)), smooth(8.5, 4.0, d) * 0.80)
    s.paint(w, rgb8("#22356e"), aa(np.abs(d - 1.0) - 0.35, 0.8) * 0.45)
    s.lit, s.smoke, s.fairy = [], [], []
    cabin(s, 270, 414, 17, 15, 9, 10, seed=77, sp=2.1, windows=((0.28, 0.25, 3.8, 4.2),), door=(0.70, 3.8, 6.0), side=(0.5,), sw=(3.6, 4.0), dim=0.06, ov=2.2, thick=3.2, chimney=0.55, ck=0.62)
    cx, cy, _ = s.smoke[0]
    w = s.win(cx - 6, cy - 44, cx + 26, cy)
    X, Y = s.grid(w)
    up = np.clip((cy - Y) / 42, 0, 1)
    s.paint(w, rgb8("#94a4d6"), 0.6 * smooth(1.0, 0.2, np.abs(X - cx - 15 * up ** 1.4 - 1.8 * np.sin(up * 9)) / (1.3 + 5 * up)) * (1 - up) * (Y < cy))
    w = s.win(256, 398, 306, 424)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#ffb050"), 0.55 * np.exp(-(np.hypot((X - 279) / 11, (Y - 415.6) / 2.6)) ** 2) * (Y > 413.5))
    pine(s, 262, 416, 17, 5, 5, dim=0.2, haze="#33458c")
    pine(s, 304, 420, 20, 6, 6, dim=0.2, haze="#33458c")
    mist(s, 452, 9, 47, 0.50)
    b = lambda x: 456 + 9 * math.sin(x / 38.0 + 2.6) + 4 * math.sin(x / 15.0) + 8 * math.exp(-((x - 240) / 30.0) ** 2)  # noqa: E731
    ridge(s, b, 560, 63, 0.38, 200, 19, 16, 0.26, bare=((60, 92), (214, 246)))
    stag(s, 76, b(76) + 1.0, 0.46)
    mist(s, 484, 8, 49, 0.36)


def far_range(s, ax, ay, sl, sr, seed):
    w = s.win(ax - 170, ay - 3, ax + 170, 450)
    X, Y = s.grid(w)
    t = np.maximum(Y - ay, 0)
    e = lambda k, c: fbm(X * 0 + k * 31.0 + seed, Y, (1, c), seed + k, 4) - 0.5  # noqa: E731
    g = smooth(0, 12, t)
    xl, xr = ax - t * sl + e(1, 20) * 22 * g, ax + t * sr + e(2, 18) * 22 * g
    rx = ax + (e(3, 26) * 30 + t * 0.10) * g
    q = (X - rx) / (t * 0.5 * (sl + sr) + 5)
    sp = fbm(q * 30, t, (7, 34), seed + 9, 3) - 0.5
    v = np.where(X - rx + sp * 9 > 0, 0.58 + sp * 0.5, 0.26 + sp * 0.35)
    c = lerp(ramp(["#1c2a66", "#34488c", "#5c74b4", "#92a8d8"], steps(v, 7, 0.4)), rgb8("#3c519e"), np.clip(0.36 + 0.5 * smooth(20, 90, t), 0, 1))
    s.paint(w, c, aa(np.maximum(xl - X, X - xr), 1.0) * (Y > ay))


def stag(s, x, y, S):
    """He stands where he can see all of it."""
    w = s.win(x - 16, y - 32, x + 16, y + 3)
    X, Y = s.grid(w)
    c, a = doe(X, Y, (x, y), S, "up")
    s.paint(w, c * np.array([0.62, 0.62, 0.80]) + np.array([0.02, 0.03, 0.09]), a)
    P = 9.0 + 0 * X
    for sg in (-1, 1):
        r0 = (x + 14.2 * S + sg * 1.0, y - 39.5 * S)
        a, b = (r0[0] + sg * 1.7 - 1.0, r0[1] - 3.0), (r0[0] + sg * 1.2 - 0.6, r0[1] - 6.2)
        P = union(P, seg(X, Y, r0, a) - 0.45, seg(X, Y, a, b) - 0.4, seg(X, Y, a, (a[0] + sg * 1.9, a[1] - 1.4)) - 0.35, seg(X, Y, b, (b[0] + sg * 1.3, b[1] - 1.6)) - 0.3)
    s.paint(w, rgb8("#0c1030"), aa(P - 0.4) * 0.8)
    s.paint(w, rgb8("#c8b89c"), aa(P, 0.7))


def mist(s, y, h, seed, k):
    """A flat bank of it, lit from above, its foot lost."""
    w = s.win(0, y - h * 1.6, 320, y + h * 2.2)
    X, Y = s.grid(w)
    top = y - h * 0.9 * (fbm(X, X * 0, (52, 1), seed, 3) - 0.2) * 1.6
    d = Y - top
    a = smooth(-1.2, 3.0, d) * smooth(h * 2.0, h * 0.3, d) * (0.55 + 0.45 * fbm(X, Y, (60, 7), seed + 1, 2))
    c = ramp(["#46569c", "#6a7cba", "#a2b2dc", "#d4def6"], np.clip(0.85 - d / h * 0.8 + 0.4 * (fbm(X, Y, (30, 5), seed + 2, 2) - 0.5), 0, 1))
    s.paint(w, c, a * k)


# ============================================================================= the valley ==
SNOW = ("#0f1740", "#1b2b60", "#2c4482", "#4766aa", "#7394d4", "#acc6f4", "#eef5ff")
WARM = np.array([1.0, 0.60, 0.20], np.float32)
# what shines: x, y (on the ground, units), how far, how strong
LAMPS = [(153, G + 163, 66, 1.0), (247, G + 137, 38, 0.75), (272, G + 131, 26, 0.5), (102, G + 128, 34, 0.80), (52, G + 107, 30, 0.75), (300, G + 122, 22, 0.5), (91, G + 151, 26, 0.65)]


def warmth(X, Y, flat=0.42, lamps=LAMPS):
    o = np.zeros(X.shape, np.float32)
    for x, y, r, k in lamps:
        d = np.hypot((X - x) / r, (Y - y) / (r * flat))
        o = 1 - (1 - o) * (1 - k * np.exp(-1.5 * d * d) * 0.95)
    return o


DUSK = ["#2c3e84", "#4e4890", "#8a5a80", "#cc8250", "#f8b450", "#ffe08c"]


def lamplight(c, k, gain=0.95):
    """Lamplight falling on a colour: k 0..1. Not mixed (blue and orange make mud): it goes the way a painter's evening goes, from
    blue by violet and rose to gold, as bright as the thing it falls on."""
    k = np.clip(k, 0, 1)
    lum = np.asarray(c, np.float32).mean(-1, keepdims=True)
    warm = ramp(DUSK, k ** 0.85) * (0.42 + 1.30 * lum) * (gain / 0.95)
    return np.clip(lerp(np.asarray(c, np.float32), warm, smooth(0.02, 0.42, k)), 0, 1)


def ground(s, crest, foot, seed, tone=0.5, fall=0.35, rough=1.0, rim=0.35, lit=1.0, ink=SNOW, shadows=()):
    """A rise of deep snow: crest = points along its top edge (units), down to `foot`; the moon behind it lights the edge."""
    pts = np.array(curve(crest, 10))
    top = min(p[1] for p in crest) - 4
    w = s.win(0, top, 320, foot)
    X, Y = s.grid(w)
    cy = np.interp(X[0], pts[:, 0], pts[:, 1])[None] + (noise(X, X * 0, (9, 1), seed + 5) - 0.5) * 1.2 * rough
    d = Y - cy
    span = foot - top
    roll = fbm(X + d * 0.6, Y, (90, 20), seed, 2) - 0.5
    drift = fbm(X - d * 1.5, Y, (24, 4.2), seed + 8, 2) - 0.5
    t = tone - fall * np.clip(d / span, 0, 1) + roll * 0.26 * rough + drift * 0.10 * rough + rim * np.exp(-np.maximum(d, 0) / 1.7) * (0.55 + 0.45 * np.clip(X / 210, 0, 1.3))
    for sx, sy, a, b, k in shadows:
        t = t - k * smooth(1.15, 0.3, np.hypot((X - sx) / a, (Y - sy) / b))
    c = lamplight(ramp(ink, steps(t, 12, 0.5)), warmth(X, Y) * lit)
    s.paint(w, c, aa(-d, 1.0))


PINE = ("#050d1c", "#0a1a2a", "#122e38", "#1d4a48", "#33705c")
PSNOW = ("#2c417e", "#5170b2", "#88a5dc", "#c0d5f7", "#f3f8ff")


def pine(s, x, y, h, w, seed, tiers=None, snow=0.8, dim=0.0, haze="#33427c", side=1.0, green=PINE, white=PSNOW, most=9, tip=True):
    """A fir: tiers of boughs that droop and overlap, dark inside, snow lying on each. w: half its width at the foot.
    dim: how far it sinks into `haze`. side: which way the light is (1 right)."""
    rng = np.random.default_rng(seed)
    n = tiers or max(4, int(h / 8.5))
    win = s.win(x - w * 1.25 - 2, y - h - 3, x + w * 1.25 + 2, y + 3)
    X, Y = s.grid(win)
    hz = rgb8(haze)

    def col(r, t, k=1.0):
        c = lerp(ramp(r, np.float32(np.clip(t, 0, 1))), hz, dim) * k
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

            def edge(u, v):                                               # a place on the tier: u -1..1 across, v 0..1 down it
                hw = half * (0.10 + 0.24 * v + 0.66 * v ** 2.1)
                return x + hw * u + lean * half * v, yt + (yb - yt) * (v + (0.20 * (1 - u * u) - 0.05) * v)

            def blob(pts, c):                                             # a soft-edged patch: the corners of pts rounded
                if fat < 2.6:
                    d.polygon([P(*q) for q in pts], fill=c)
                else:
                    d.polygon([P(*q) for q in curve(pts, 4, True)], fill=c)
            teeth = []
            for j in range(m):
                a, b = -1 + 2.0 * j / m, -1 + 2.0 * (j + 1) / m
                teeth.append((a, b, (a + b) / 2 + 0.30 * (a + b) / 2 / m + rng.uniform(-0.25, 0.25) / m, rng.uniform(0.98, 1.14)))
            # the underside, then each hanging spray with its own light
            for a, b, c, v in teeth:
                t = 0.36 + 0.26 * c * side + 0.10 * f + rng.uniform(-0.09, 0.09)
                d.polygon([P(*edge(0, 0)), P(*edge(a, 0.55)), P(*edge(a * 1.02, 0.90)), P(*edge(c * 1.04, v)), P(*edge(b * 1.02, 0.90)), P(*edge(b, 0.55))], fill=col(green, t))
                d.polygon([P(*edge(c, 0.66)), P(*edge((a + c) / 2, 0.94)), P(*edge(c * 1.04, v)), P(*edge((b + c) / 2, 0.92))], fill=col(green, t + 0.26))
                if fat > 2.6:                                             # near enough to see the needles
                    for q in range(int(fat * 2.6)):
                        u0 = a + (b - a) * rng.uniform(0.02, 0.98)
                        v0 = rng.uniform(0.72, 0.98)
                        x0, y0 = edge(u0, v0)
                        d.line([P(x0, y0), P(x0 + u0 * 2.2 + rng.uniform(-0.8, 0.8), y0 + rng.uniform(1.6, 3.4))], fill=col(green, t + rng.uniform(-0.25, 0.45)), width=4)
                if rng.uniform() < 0.8:
                    d.polygon([P(*edge(a, 0.62)), P(*edge(a * 1.01, 0.93)), P(*edge(a * 0.5 + c * 0.5, 0.80))], fill=col(green, 0.02))
            for j, (a, b, c, v) in enumerate(teeth):
                if rng.uniform() > snow and 0 < j < m - 1:
                    continue
                u = c * side
                t = 0.47 + 0.36 * u + 0.12 * f + rng.uniform(-0.07, 0.07)
                lo = rng.uniform(0.74, 0.90)
                pad = lambda dn, sh: [edge(0, 0.0), edge(a, 0.40), edge(a * 1.01, lo - 0.12 + dn), edge((a + c) / 2, lo - 0.02 + dn), edge(c * 1.02, lo + 0.05 + dn), edge((b + c) / 2, lo + dn), edge(b * 1.01, lo - 0.14 + dn), edge(b, 0.40)]  # noqa: E731,B023
                if fat > 2.6:                                             # a pad of snow has a blue underside, a body and a lit crown
                    blob(pad(0.045, 0), col(white, t - 0.34))
                blob(pad(0, 0), col(white, t))
                blob([edge(c, 0.50), edge((a + c) / 2, lo - 0.10), edge(c * 1.02, lo - 0.02), edge((b + c) / 2, lo - 0.12)], col(white, t + 0.20))
                if fat > 2.6:
                    e = c + 0.22 * (b - a) * side
                    blob([edge(e, 0.46), edge(e - 0.16 * (b - a), lo - 0.17), edge(e, lo - 0.10), edge(e + 0.2 * (b - a), lo - 0.20)], col(white, t + 0.42))
        if tip:
            d.polygon([P(x - 1.0, y - h + step * 0.9), P(x, y - h - 1.8), P(x + 1.0, y - h + step * 0.9)], fill=col(white, 0.75))
    s.paint(win, *F.pil(X.shape, win[1].start / 2, win[0].start / 2 * 1.2, draw))


def twin(x, y, h, seed, kinds=4):
    """One of `kinds` trees of a wood, on whole pixels: a tree that has stood before costs the disk next to nothing."""
    k = int(hash2(np.float32(x), np.float32(y), seed) * kinds) % kinds
    q = h * (0.70, 0.88, 1.04, 1.22)[k % 4]
    return dict(x=math.floor(x) + 0.5, y=math.floor(y / 1.2) * 1.2, h=round(q / 1.2) * 1.2, w=q * (0.31, 0.28, 0.30, 0.27)[k % 4], seed=1000 + 7 * k)


def forest(s, x0, x1, crest, h, gap, seed, **k):
    """A row of firs along a curve: crest(x) -> where they stand."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        pine(s, **twin(x, crest(x) + rng.uniform(-1, 2), h, seed), **k)
        x += gap * rng.uniform(0.6, 1.4)


LOGS = ("#140c18", "#2c1a22", "#4c2c28", "#74452e", "#a06a40")


def glass(s, x0, y0, x1, y1, mull=(1, 1), tint=None, key=0, arch=False, X=None, Y=None, w=None, grp=None, sill=True):
    """A lit window, and a note of it so that it can flicker - or, with a group, go out and come on when the script says."""
    if w is None:
        w = s.win(x0 - 2, y0 - 3, x1 + 2, y1 + 3)
        X, Y = s.grid(w)
    k = min(1.0, (x1 - x0) / 5.0)
    d = box(X, Y, x0, y0, x1, y1)
    if arch:
        r = (x1 - x0) / 2
        d = union(box(X, Y, x0, y0 + r, x1, y1), circle(X, Y, ((x0 + x1) / 2, y0 + r), r))
    s.paint(w, rgb8("#1a0e14"), aa(d - 0.9 * k))
    f = np.clip(1 - np.hypot((X - (x0 + x1) / 2) / (x1 - x0), (Y - (y0 * 0.35 + y1 * 0.65)) / (y1 - y0)), 0, 1)
    c = ramp(["#b04a14", "#ee8a20", "#ffc850", "#fff0a8"], f * 1.15)
    if x1 - x0 > 5.5 and not arch:                                        # curtains, drawn back
        u = np.abs(X - (x0 + x1) / 2) / (x1 - x0) * 2
        cur = u > 0.98 - 0.42 * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 0.6 * (Y > y0) - 0.10
        c = np.where((cur & (Y < y1 - 1))[..., None], ramp(["#8a2c14", "#d0601c", "#ff9c3c"], 0.6 + 0.4 * np.sin(X * 3.1)), c)
    if tint is not None:
        c = tint(X, Y, c)
    s.paint(w, c, aa(d, 0.5))
    for q in range(mull[0]):
        z = x0 + (x1 - x0) * (q + 1) / (mull[0] + 1)
        s.paint(w, rgb8("#54281a"), aa(np.abs(X - z) - 0.36 * k, 0.5) * aa(d, 0.5) * 0.85)
    for q in range(mull[1]):
        z = y0 + (y1 - y0) * (q + 1) / (mull[1] + 1)
        s.paint(w, rgb8("#54281a"), aa(np.abs(Y - z) - 0.4 * k, 0.5) * aa(d, 0.5) * 0.85)
    if not arch and sill:
        s.paint(w, rgb8("#c8daf8"), aa(box(X, Y, x0 - 1.2 * k, y1 + 0.4 * k, x1 + 1.2 * k, y1 + 1.7 * k, 0.5)))
        if k == 1:
            s.paint(w, rgb8("#6f8cc8"), aa(box(X, Y, x0 - 1.0, y1 + 1.5, x1 + 1.0, y1 + 2.1, 0.3)) * 0.8)
    s.lit.append((x0, y0, x1, y1, key, grp))


WALLS = {
    "log": LOGS,
    "red": ("#1c0812", "#4a1420", "#7c2226", "#a8382c", "#d86848"),
    "ochre": ("#1e1210", "#553214", "#8c5a20", "#bc8834", "#e8c070"),
    "green": ("#0a1620", "#15363a", "#265850", "#3f7c66", "#7cb490"),
    "cream": ("#2a2230", "#5e4c50", "#948070", "#c8b494", "#f0e0be"),
    "blue": ("#0c1230", "#1c2e5c", "#34528c", "#5478b4", "#94b4dc"),
}


def shutters(s, x0, y0, x1, y1, col):
    w = s.win(x0 - 5, y0 - 2, x1 + 5, y1 + 3)
    X, Y = s.grid(w)
    for a, b in ((x0 - 3.6, x0 - 1.0), (x1 + 1.0, x1 + 3.6)):
        d = box(X, Y, a, y0 - 0.3, b, y1 + 0.3)
        s.paint(w, rgb8("#12101c"), aa(d - 0.5))
        s.paint(w, ramp(col, 0.52 + 0.22 * np.sin((Y - y0) * 3.6)), aa(d, 0.6))


def eaves(s, a, b, n, sag, seed):
    """A string of coloured lamps under a roof: they join the tree's."""
    for i in range(n):
        f = (i + 0.5) / n
        s.fairy.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + sag * 4 * f * (1 - f), seed, i))


def chimney_at(s, cx, cy, k=1.0, seed=0, dim=0.0, smoke=True):
    """River stones, round and each its own grey, a cap of snow with a black mouth in it."""
    w = s.win(cx - 8 * k, cy - 17 * k, cx + 8 * k, cy + 7 * k)
    X, Y = s.grid(w)
    sh = lambda c: lerp(c, rgb8("#33427c"), dim)  # noqa: E731
    e = box(X, Y, cx - 3.9 * k, cy - 10 * k, cx + 3.9 * k, cy + 5 * k)
    cell = max(2.8, 4.3 * k)
    d1, d2, idd = F.cells(X + seed * 3, Y, (cell, cell * 0.92), seed, 0.7)
    round_ = smooth(0.62, 0.05, d1)
    t = 0.10 + 0.52 * round_ * (0.65 + 0.7 * idd) + 0.20 * np.clip((X - cx) / (3.9 * k), -1, 1) + 0.12 * np.clip((0.3 - d1), 0, 1)
    s.paint(w, rgb8("#0a0a1e"), aa(e - 0.7 * k))
    s.paint(w, sh(ramp(["#1c1a30", "#4a4460", "#847a8c", "#b8aca8", "#ece2d4"], np.where(d2 - d1 < 0.13, 0.08, t + 0.06))), aa(e))
    e = box(X, Y, cx - 4.8 * k, cy - 13.4 * k, cx + 4.8 * k, cy - 9.4 * k, 1.8 * k)
    s.paint(w, rgb8("#0e1236"), aa(e - 0.6 * k))
    s.paint(w, sh(ramp(SNOW, 0.55 + 0.6 * (relief(e, 2.2 * k, (0.5, -1)) - 0.4))), aa(e))
    s.paint(w, rgb8("#140e1c"), aa(ellipse(X, Y, (cx - 0.3 * k, cy - 12.6 * k), 2.3 * k, 0.9 * k)))
    if smoke:
        s.smoke.append((cx, cy - 13 * k, k))


def cabin(s, x, y, w, d, h, r, seed=0, dy=0.24, sp=3.0, dim=0.0, windows=((0.5, 0.42, 7, 8),), door=None, side=(0.5,), chimney=0.6, ov=3.0, thick=4.6, wall="log", grp=None, shut=None,
          lamps=0, smoke=True, sw=(5.2, 6.0), porch=False, ck=1.0):
    """A house, its gable to us and its side going off to the right. x, y the near left foot of the gable. wall: logs, or boards painted
    red, ochre, green, cream (timber framed), blue. The roof carries the winter: drifts, a lip that hangs, shingles where it has slid."""
    logs = WALLS[wall]
    by = -d * dy
    win = s.win(x - ov - 4, y - h - r + by - 8, x + w + d + ov + 4, y + 5)
    X, Y = s.grid(win)
    sh = lambda c: lerp(c, rgb8("#33427c"), dim)  # noqa: E731
    big = sp >= 2.2
    rise = (X - (x + w)) * dy
    v = (y - Y - rise) / sp
    fr = v - np.floor(v)
    if wall == "log":
        t = 0.10 + 0.42 * np.sin(np.pi * np.clip(fr, 0, 1)) + 0.18 * (hash2(np.floor(v), seed) - 0.5) - 0.10 * smooth(0.4, 1.0, v * sp / h)
    else:
        t = 0.30 - 0.22 * (np.abs(fr - 0.5) > 0.40) + 0.10 * (hash2(np.floor(v), seed) - 0.5) - 0.12 * smooth(0.5, 1.0, v * sp / h)
    s.paint(win, sh(ramp(logs, t)), aa(poly(X, Y, [(x + w, y), (x + w + d, y + by), (x + w + d, y + by - h), (x + w, y - h)])))
    front = [(x, y), (x + w, y), (x + w, y - h), (x + w / 2, y - h - r), (x, y - h)]
    v = (y - Y) / sp
    fr = v - np.floor(v)
    under = np.abs(X - (x + w / 2)) / (w / 2) * r
    eave = smooth(6, 0, Y - (y - h - r + under))
    if wall == "log":
        t = 0.22 + 0.52 * np.sin(np.pi * np.clip(fr, 0, 1)) + 0.22 * (hash2(np.floor(v), seed + 1) - 0.5) + 0.10 * (noise(X, Y, (12, 1.0), seed) - 0.5)
        t = t - 0.12 * (hash2(np.floor(v), np.floor(X / 9.0 + 0.5 * np.floor(v)), 4) > 0.80)
    elif wall == "cream":
        beam = (np.abs(X - x - 0.9) < 0.9) | (np.abs(X - x - w + 0.9) < 0.9) | (np.abs(Y - y + h) < 0.8) | (np.abs(np.abs(X - x - w / 2) - (Y - (y - h - r)) * 0.32) < 0.6) & (Y < y - h) | (np.abs(Y - y + 0.6) < 0.7)
        t = np.where(beam, 0.02, 0.62 + 0.10 * (noise(X, Y, (5, 4), seed) - 0.5))
    else:
        u = (X - x) / max(1.7, sp * 0.8)
        t = 0.55 - 0.30 * (np.abs(u - np.round(u)) < 0.12) + 0.16 * (hash2(np.round(u + 0.5), seed) - 0.5)
        t = np.where((np.abs(X - x - 0.6) < 0.7) | (np.abs(X - x - w + 0.6) < 0.7), 0.92, t)
    t = t - 0.34 * eave
    s.paint(win, sh(ramp(logs, t)), aa(poly(X, Y, front)))
    if wall == "log":
        for k in range(int(h / sp)):                                      # the crossed ends of the logs, with their rings
            cy = y - (k + 0.5) * sp
            for cx in (x - 0.6, x + w + 0.4):
                e = circle(X, Y, (cx, cy), sp * 0.52)
                s.paint(win, sh(rgb8("#1a0e16")), aa(e - 0.35))
                q = np.hypot(X - cx, Y - cy) / (sp * 0.52)
                s.paint(win, sh(ramp(["#5a3626", "#a87444", "#dca868"], np.clip(0.92 - 0.55 * q + 0.22 * (np.abs(q - 0.55) < 0.16) - 0.2 * ((k + (cx > x)) % 2), 0, 1))), aa(e))
    if big:                                                               # stones it stands on, snow blown against them
        e = box(X, Y, x - 1.2, y - 1.6, x + w + 1.2, y + 1.2, 0.8)
        d1, d2, idd = F.cells(X, Y * 1.3, (3.6, 3.0), seed + 3)
        s.paint(win, sh(ramp(["#1a1830", "#4a4660", "#8c869a"], 0.2 + 0.7 * idd - 0.6 * (d2 - d1 < 0.16))), aa(e))
        b = y + 0.4 - 1.9 * noise(X, X * 0, (6.5, 1), seed + 5)
        s.paint(win, sh(lamplight(ramp(SNOW, np.full(X.shape, 0.66)), warmth(X, Y))), aa(b - Y) * (X > x - 3) * (X < x + w + 2) * (Y < y + 2.2))
    if door:
        dx, dw, dh = door
        cx = x + w * dx
        e = box(X, Y, cx - dw / 2, y - dh, cx + dw / 2, y + 1, 1.0 if big else 0.3)
        s.paint(win, rgb8("#1a0c12"), aa(e - (1.0 if big else 0.5)))
        dc = ["#4a1414", "#8c2a1e", "#b84a2c"] if wall in ("log", "cream", "green", "blue") else ["#0c2c2c", "#1c5c4c", "#3c8c6c"]
        s.paint(win, sh(ramp(dc, 0.55 + 0.4 * np.sin((X - cx) * 2.4) - 0.3 * (Y < y - dh + 1.5))), aa(e))
        if big:
            q = np.hypot(X - cx, Y - y + dh * 0.66)
            leaf = np.abs(q - dw * 0.23) - 0.95
            s.paint(win, rgb8("#0c2a1c"), aa(leaf - 0.4))
            s.paint(win, ramp(["#165c34", "#2c9850", "#7cd070"], noise(X, Y, 1.1, 3)), aa(leaf))
            s.paint(win, rgb8("#ff4838"), aa(union(circle(X, Y, (cx - 0.9, y - dh * 0.66 + dw * 0.25), 0.8), circle(X, Y, (cx + 0.9, y - dh * 0.66 + dw * 0.25), 0.8))))
            s.paint(win, rgb8("#ffd868"), aa(circle(X, Y, (cx + dw * 0.32, y - dh * 0.36), 0.55)))
            s.paint(win, rgb8("#c8b0a0"), aa(box(X, Y, cx - dw / 2 - 1, y + 0.3, cx + dw / 2 + 1, y + 1.8, 0.3)) * 0.8)   # the step
    # the roof: a slab of snow
    ax, ay = x + w / 2, y - h - r
    ex, ey = x + w + ov, y - h + r * ov / (w / 2)
    lx, ly = x - ov, ey
    plane = [(ax, ay), (ax + d + 2, ay + by - 0.5), (ex + d + 2, ey + by - 0.5), (ex, ey)]
    s.paint(win, rgb8("#0e0a1c"), aa(poly(X, Y, [(ex - ov, ey), (ex + d, ey + by), (ex + d, ey + by + 3.0), (ex - ov, ey + 3.0)])) * 0.6)
    q = poly(X, Y, plane) - 1.0
    up = [(px, py - thick) for px, py in plane]
    slab = np.minimum(q, poly(X, Y, up) - 1.0)
    slab = np.minimum(slab, poly(X, Y, [plane[3], plane[2], up[2], up[3]]))
    f = np.clip((Y - (ay - thick)) / (ey - ay), 0, 1)
    lump = fbm(X, Y, (16, 7), seed + 4, 2) - 0.5
    t = 0.78 - 0.34 * f + 0.40 * lump
    lip = Y + (X - ex) * dy - (ey - thick) + 1.4 * (noise(X, X * 0, (7, 1), seed + 6) - 0.5) * min(1, thick / 4)
    t = np.where((lip > 0) & (X > ex - 1), 0.26 + 0.28 * smooth(thick, 0, lip), t + 0.16 * np.exp(-(lip / 1.6) ** 2) * (X > ex - 1))
    ridge = np.abs((Y - ay + thick) + (X - ax) * dy) < 1.2
    t = t + 0.16 * ridge * (X > ax)
    s.paint(win, rgb8("#0e1236"), aa(slab - 0.5) * 0.8)
    s.paint(win, sh(ramp(SNOW, steps(t, 10, 0.4))), aa(slab))
    if big:                                                               # where it has slid off: shingles, in rows
        bare = (fbm(X * 0.8 + Y * 0.5, Y, (15, 9), seed + 21, 2) > 0.655) & (lip < -2.5) & (f > 0.16)
        vv = (Y + (X - ax) * dy) / 2.5
        uu = X / 3.0 + 0.5 * (np.floor(vv) % 2)
        t = 0.55 - 0.45 * (vv - np.floor(vv) > 0.74) - 0.28 * (np.abs(uu - np.round(uu)) < 0.12) + 0.2 * (hash2(np.floor(uu + 0.5), np.floor(vv), 2) - 0.5)
        m = s.down(np.repeat(np.repeat(s.down(bare.astype(np.float32)), 2, 0), 2, 1)) if False else bare
        s.paint(win, sh(ramp(["#17142c", "#3a2c40", "#6a4c4c", "#94705c"], t)), aa(slab + 1.2) * m)
    for k in range(int(d / 4.5)):
        ix = ex + 2 + k * 4.5 + 1.6 * hash2(k, seed + 7)
        iy = ey - (ix - ex) * dy
        ln = (2.0 + 3.6 * hash2(k, seed + 8)) * min(1, thick / 4)
        s.paint(win, sh(rgb8("#b8d4ff")), aa(taper(X, Y, (ix, iy), (ix, iy + ln), 0.8 * min(1, thick / 4), 0.1), 0.7))
    for a, b, tone in (((ax, ay), (lx, ly), 0.60), ((ax, ay), (ex, ey), 0.84)):
        bump = 0.5 * (noise(X, Y, (5, 5), seed + 2) - 0.5) * thick * 0.35
        e = seg(X, Y, (a[0], a[1] - thick * 0.5), (b[0], b[1] - thick * 0.5)) - thick * 0.62 + bump
        s.paint(win, rgb8("#0e1236"), aa(e - 0.6) * 0.8)
        s.paint(win, sh(ramp(SNOW, steps(np.clip(tone + 0.30 * (relief(e, thick * 0.6, (0.3, -1)) - 0.5) * 2 + lump * 0.2, 0, 1), 9, 0.4))), aa(e))
        s.paint(win, sh(rgb8("#6c4030")), aa(seg(X, Y, (a[0], a[1] + thick * 0.22), (b[0], b[1] + thick * 0.22)) - 0.75 * min(1, thick / 4)) * aa(-e, 0.6) * (Y > y - h - r))
    for k, (fx, fy, ww, wh) in enumerate(windows):
        cx, cy = x + w * fx, y - h * fy
        if shut and fy < 1 and big:
            shutters(s, cx - ww / 2, cy - wh, cx + ww / 2, cy, shut)
        glass(s, cx - ww / 2, cy - wh, cx + ww / 2, cy, key=seed + k, grp=grp[k % len(grp)] if grp else None, mull=(1, 1) if ww > 3 else (0, 0))
    for k, fx in enumerate(side):
        cx = x + w + d * fx
        cy = y + by * fx - h * 0.34
        glass(s, cx - sw[0] / 2, cy - sw[1], cx + sw[0] / 2, cy, key=seed + 5 + k, grp=grp[(k + 1) % len(grp)] if grp else None, mull=(1, 1) if sw[0] > 3 else (0, 0))
    if lamps:
        eaves(s, (ax, ay + thick * 0.9), (lx + 1, ly + 1.2), lamps, 0.8, seed)
        eaves(s, (ax, ay + thick * 0.9), (ex - 1, ey + 1.2), lamps, 0.8, seed + 1)
        eaves(s, (ex + 1, ey + 1.0), (ex + d, ey + by + 1.0), lamps, 0.6, seed + 2)
    if chimney is not None:
        chimney_at(s, ax + d * chimney + w * 0.10, ay + by * chimney - 1, ck, seed, dim, smoke)


def bakery(s, x, y):
    """The baker's: a bow window full of loaves and gingerbread, a striped awning under its snow, a pretzel that swings."""
    cabin(s, x, y, 31, 25, 18, 15, seed=5, sp=2.7, wall="cream", windows=((0.5, 1.16, 7.0, 6.4),), door=(0.84, 7, 12.5), side=(0.55,), ov=2.8, thick=4.2, chimney=0.62, grp=("bed1", "bed2"))
    w = s.win(x - 5, y - 22, x + 36, y + 4)
    X, Y = s.grid(w)
    a, b = x + 2.5, x + 21.5
    d = box(X, Y, a, y - 11.6, b, y - 2.6, 1.0)
    s.paint(w, rgb8("#1a0c12"), aa(d - 1.5))
    s.paint(w, ramp(["#7a3c1c", "#b87038", "#e8b068"], 0.5 + 0.3 * np.sin(X * 0.9)), aa(d - 0.9) * aa(-d - 0.2))
    f = np.clip(1.1 - np.hypot((X - x - 12) / 13, (Y - y + 9) / 10), 0, 1)
    s.paint(w, ramp(["#c86018", "#ffa830", "#ffd468", "#fff2b4"], f * 1.2), aa(d))
    for yy in (y - 7.2, y - 3.2):                                         # two shelves
        s.paint(w, rgb8("#7a3c18"), aa(np.abs(Y - yy) - 0.45) * aa(d))
    for k in range(5):                                                    # loaves above, gingerbread below
        cx = a + 2.2 + k * 3.7
        e = ellipse(X, Y, (cx, y - 8.6), 1.65, 1.1)
        s.paint(w, rgb8("#5a260c"), aa(e - 0.4) * aa(d))
        s.paint(w, ramp(["#a8541c", "#e09040", "#ffd088"], relief(e, 1.2)), aa(e) * aa(d))
        if k % 2 == 0:
            e = union(circle(X, Y, (cx, y - 5.9), 0.75), box(X, Y, cx - 1.2, y - 5.2, cx + 1.2, y - 4.6, 0.2), box(X, Y, cx - 0.6, y - 5.2, cx + 0.6, y - 3.4, 0.2))
            s.paint(w, rgb8("#8c4218"), aa(e, 0.6) * aa(d))
        else:
            e = poly(X, Y, [(cx, y - 6.6), (cx + 1.5, y - 3.6), (cx - 1.5, y - 3.6)])
            s.paint(w, rgb8("#2c8a4c"), aa(e, 0.6) * aa(d))
    for k in (1, 2):
        s.paint(w, rgb8("#5a2a18"), aa(np.abs(X - a - (b - a) * k / 3) - 0.38) * aa(d))
    # the awning
    q = np.clip((Y - (y - 17)) / 5.2, 0, 1.3)
    in_ = (X > a - 1.6 - 1.6 * q) & (X < b + 1.6 + 1.6 * q)
    hem = y - 11.4 + 0.9 * np.abs(np.sin((X - a) * math.pi / 3.0))
    d2 = np.maximum(np.where(in_, -1.0, 1.0), np.maximum(y - 16.6 - Y, Y - hem))
    st = np.floor((X - (a + b) / 2) / (3.0 * (1 + 0.06 * q))) % 2 == 0
    s.paint(w, rgb8("#1c0a14"), aa(np.maximum(np.where((X > a - 4.4) & (X < b + 4.4), -1, 1), np.maximum(y - 17.2 - Y, Y - hem - 0.7))))
    s.paint(w, np.where(st[..., None], ramp(["#7a101c", "#c8282c", "#f05a44"], 0.9 - 0.5 * q), ramp(["#a89aa8", "#e4d8d4", "#fff8ec"], 0.95 - 0.5 * q)), aa(d2))
    e = np.maximum(np.where((X > a - 2.6) & (X < b + 2.6), -1, 1), np.maximum(y - 18.4 + 0.6 * noise(X, X * 0, (4, 1), 3) - Y, Y - y + 14.8 - 1.0 * noise(X, X * 0, (3.4, 1), 9)))
    s.paint(w, ramp(SNOW, 0.95 - 0.30 * smooth(y - 17.5, y - 14.4, Y)), aa(e))
    s.lit.append((a, y - 11, b, y - 3, 3, "shop"))
    # the pretzel on its iron
    px, py = x + 34.5, y - 14.5
    w = s.win(px - 7, py - 8, px + 6, py + 6)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#120c18"), aa(union(seg(X, Y, (px - 5, py - 4.2), (px + 1.5, py - 4.2)) - 0.45, seg(X, Y, (px, py - 4.2), (px, py - 2.4)) - 0.3)))
    z = union(np.abs(circle(X, Y, (px - 1.35, py - 0.6), 1.7)) - 0.62, np.abs(circle(X, Y, (px + 1.35, py - 0.6), 1.7)) - 0.62, np.abs(ellipse(X, Y, (px, py + 0.8), 2.0, 1.8)) - 0.55)
    s.paint(w, rgb8("#2a1008"), aa(z - 0.5))
    s.paint(w, ramp(["#a05a18", "#f0a840", "#ffe09c"], relief(z, 0.8)), aa(z, 0.7))


CLOCK = (51.5, G + 71.0, 4.7)


def church(s, x, y):
    """The town's church: a long nave, a tower with a bell and a clock, a shingled spire, a star."""
    cabin(s, x, y, 27, 30, 18, 19, seed=31, sp=2.7, windows=(), side=(0.20, 0.52, 0.84), chimney=None, thick=4.0, sw=(4.0, 7.6), grp=("nave",))
    cx = x + 13.5
    w = s.win(cx - 14, y - 100, cx + 16, y + 3)
    X, Y = s.grid(w)
    top = y - 56
    e = box(X, Y, cx - 7.4, top, cx + 7.4, y)
    v = (y - Y) / 2.7
    t = 0.30 + 0.45 * np.sin(np.pi * (v - np.floor(v))) + 0.25 * np.clip((X - cx) / 7, -1, 1) + 0.2 * (hash2(np.floor(v), 3) - 0.5) - 0.3 * smooth(5, 0, Y - top)
    s.paint(w, rgb8("#0e0a18"), aa(e - 0.8))
    s.paint(w, ramp(LOGS, t), aa(e))
    for sg in (-1, 1):                                                    # corner posts
        q = box(X, Y, cx + sg * 6.6 - 1.1, top, cx + sg * 6.6 + 1.1, y)
        s.paint(w, ramp(LOGS, 0.62 + 0.2 * sg - 0.3 * (np.abs(((y - Y) % 9.0) - 0.4) < 0.5)), aa(q))
    for yy in (y - 27.5, top + 17.2):                                     # string courses with snow on them
        q = box(X, Y, cx - 8.4, yy - 0.8, cx + 8.4, yy + 0.9, 0.3)
        s.paint(w, rgb8("#0e0a18"), aa(q - 0.5))
        s.paint(w, ramp(LOGS, np.full(X.shape, 0.8)), aa(q))
        s.paint(w, ramp(SNOW, np.full(X.shape, 0.86)), aa(box(X, Y, cx - 8.6, yy - 2.0, cx + 8.6, yy - 0.6, 0.6)))
    # the belfry
    b = union(box(X, Y, cx - 4.4, top + 6.4, cx + 4.4, top + 15), circle(X, Y, (cx, top + 6.4), 4.4))
    s.paint(w, rgb8("#0e0a18"), aa(b - 1.0))
    s.paint(w, ramp(["#4a1c10", "#a8541c", "#f09a38"], np.clip(1.1 - np.hypot(X - cx, Y - top - 13) / 10, 0, 1)), aa(b))
    s.paint(w, rgb8("#1c0c10"), aa(seg(X, Y, (cx - 4, top + 5.2), (cx + 4, top + 5.2)) - 0.6))
    q = poly(X, Y, curve([(cx - 0.8, top + 5.4), (cx + 0.8, top + 5.4), (cx + 2.0, top + 9.0), (cx + 3.3, top + 11.8), (cx - 3.3, top + 11.8), (cx - 2.0, top + 9.0)], 5, True))
    s.paint(w, rgb8("#1c0c10"), aa(q - 0.5))
    s.paint(w, ramp(["#7a480c", "#d8a030", "#fff0a0"], relief(q, 3, (0.6, -0.8)) + 0.05), aa(q))
    s.paint(w, rgb8("#3a1c08"), aa(circle(X, Y, (cx, top + 12.8), 0.9)))
    # the spire
    tall = 34.0
    e = poly(X, Y, [(cx, top - tall), (cx + 6.6, top - 9), (cx + 10.4, top + 1), (cx - 10.4, top + 1), (cx - 6.6, top - 9)]) - 0.8
    s.paint(w, rgb8("#0e1236"), aa(e - 0.7))
    u = (X - cx) / np.maximum((Y - top + tall) * 0.29, 0.8)
    row = np.floor((Y - top + 0.10 * np.abs(X - cx)) / 2.6)
    fr = (Y - top + 0.10 * np.abs(X - cx)) / 2.6 - row
    uu = X / 2.6 + 0.5 * (row % 2)
    sl = np.where(u > 0.05, 0.62, 0.30) - 0.30 * (fr > 0.72) - 0.18 * (np.abs(uu - np.round(uu)) < 0.13) + 0.14 * (hash2(np.round(uu), row, 7) - 0.5)
    c = ramp(["#10122e", "#24305c", "#465a8c", "#7c90b8", "#b4c4dc"], sl)
    sn = noise(X * 1.4, Y * 0.7 + X * 0.4, (5.5, 6.5), 13) + 0.10 * (u > 0.05) - 0.16 * (Y > top - 5) * -1
    c = np.where((sn > 0.56)[..., None], ramp(SNOW, np.where(u > 0.05, 0.90, 0.56) - 0.1 * fr), c)
    s.paint(w, c, aa(e))
    s.paint(w, rgb8("#e4eeff"), aa(np.abs(X - cx - 0.4) - 0.4) * aa(e) * (Y < top - 4) * 0.8)
    e = box(X, Y, cx - 11.4, top - 0.8, cx + 11.4, top + 3.0, 1.8)
    s.paint(w, rgb8("#0e1236"), aa(e - 0.6))
    s.paint(w, ramp(SNOW, 0.60 + 0.3 * (relief(e, 2, (0.6, -1)) - 0.5) + 0.02 * (X - cx)), aa(e))
    for k in range(4):
        s.paint(w, rgb8("#b8d4ff"), aa(taper(X, Y, (cx - 9 + k * 5.6, top + 3), (cx - 9 + k * 5.6, top + 5.5 + 1.6 * hash2(k, 5)), 0.7, 0.1), 0.7))
    star(s, cx, top - tall - 3.6, 4.4)
    clockface(s)
    glass(s, cx - 3.4, y - 24.6, cx + 3.4, y - 16.4, mull=(1, 1), arch=True, key=40, tint=stained)
    # the doors stand open, and light lies on the step
    glass(s, cx - 3.8, y - 14, cx + 3.8, y + 0.5, mull=(1, 0), arch=True, key=41)
    for sg in (-1, 1):
        q = poly(X, Y, [(cx + sg * 4.2, y - 12), (cx + sg * 7.4, y - 10.6), (cx + sg * 7.4, y + 1.4), (cx + sg * 4.2, y + 0.4)])
        s.paint(w, rgb8("#14080e"), aa(q - 0.5))
        s.paint(w, ramp(["#4a1414", "#8c2a1e", "#c45a34"], 0.5 + 0.35 * np.sin(X * 3)), aa(q))
    s.paint(w, rgb8("#ffb850"), aa(ellipse(X, Y, (cx, y + 1.6), 9, 1.6), 1.5) * 0.7)


def stained(X, Y, c):
    k = (np.floor(X / 1.75) + 2 * np.floor(Y / 2.0)).astype(int) % 5
    q = np.stack([rgb8("#ff5a48"), rgb8("#ffc048"), rgb8("#58c8ff"), rgb8("#ffe48a"), rgb8("#6ce08c")])[k]
    return lerp(c, q, 0.82)


def clockface(s, at=None):
    """The dial, lit from behind. Its hands are a clip's."""
    x, y, r = CLOCK
    w = s.win(x - r - 3, y - r - 3, x + r + 3, y + r + 3)
    X, Y = s.grid(w)
    d = circle(X, Y, (x, y), r)
    s.paint(w, rgb8("#0e0a18"), aa(d - 1.7))
    s.paint(w, ramp(["#8a5414", "#e0a838", "#fff0a8"], 0.5 - 0.09 * (Y - y) + 0.03 * (X - x)), aa(d - 1.0) * aa(-d + 0.1))
    s.paint(w, ramp(["#ffd888", "#fff6d4"], np.clip(1.1 - np.hypot(X - x, Y - y) / r, 0, 1)), aa(d))
    for k in range(12):
        a = TAU * k / 12
        q = seg(X, Y, (x + 0.74 * r * math.sin(a), y - 0.74 * r * math.cos(a)), (x + 0.90 * r * math.sin(a), y - 0.90 * r * math.cos(a))) - (0.36 if k % 3 == 0 else 0.10)
        s.paint(w, rgb8("#4a2410"), aa(q, 0.8))


def hands(X, Y, hour, minute):
    x, y, r = CLOCK
    a, b = TAU * (hour + minute / 60.0) / 12, TAU * minute / 60.0
    d = union(taper(X, Y, (x, y), (x + 0.48 * r * math.sin(a), y - 0.48 * r * math.cos(a)), 0.75, 0.5), taper(X, Y, (x, y), (x + 0.78 * r * math.sin(b), y - 0.78 * r * math.cos(b)), 0.55, 0.35), circle(X, Y, (x, y), 0.8))
    return np.broadcast_to(rgb8("#2c1410"), X.shape + (3,)) * 1.0, aa(d, 0.7)


def star(s, x, y, r, turn=-90.0):
    w = s.win(x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.6)
    X, Y = s.grid(w)
    d = np.hypot(X - x, Y - y)
    s.glow(w, np.exp(-(d / r) ** 1.4 * 1.1) * 0.75, rgb8("#ffc860"))
    pts = [(x + r * (1.0 if k % 2 == 0 else 0.42) * math.cos(math.radians(turn + 36 * k)), y + r * (1.0 if k % 2 == 0 else 0.42) * math.sin(math.radians(turn + 36 * k))) for k in range(10)]
    e = poly(X, Y, pts)
    s.paint(w, ramp(["#ffd860", "#fff2b0", "#ffffff"], np.clip(-e / r * 2.2, 0, 1)), aa(e, 0.8))


TIERS = [  # x, base, size, wall, group, chimney: the town that climbs the hill behind; far ones first
    (128, 61, 0.40, "log", "far1", 1), (146, 57, 0.42, "cream", "far2", 0), (178, 53, 0.42, "red", "far1", 1), (197, 50, 0.44, "log", "far2", 1), (217, 50, 0.42, "ochre", "far1", 0), (237, 52, 0.44, "cream", "far2", 1),
    (257, 56, 0.42, "green", "far1", 0), (277, 60, 0.42, "log", "far2", 1), (297, 64, 0.44, "red", "far1", 0),
    (114, 78, 0.54, "red", "far2", 1), (178, 72, 0.56, "ochre", "far2", 0), (203, 69, 0.58, "cream", "far1", 1), (229, 71, 0.56, "red", "far2", 0), (254, 75, 0.58, "log", "far1", 1), (281, 80, 0.60, "blue", "far2", 1),
    (196, 93, 0.72, "green", "far1", 1), (214, 95, 0.0, "", "", 0), (296, 100, 0.0, "", "", 0)]


def village(s):
    s.lit, s.smoke, s.fairy = [], [], []
    w = s.win(0, G + 10, 320, G + 90)
    X, Y = s.grid(w)
    s.paint(w, rgb8("#4a589e"), smooth(G + 12, G + 44, Y) * 0.60)
    hill = lambda x: G + 53 - 14 * math.exp(-((x - 215) / 70.0) ** 2) + 3 * math.sin(x / 19.0)  # noqa: E731
    forest(s, -4, 326, lambda x: hill(x) - 8, 17, 5.0, 3, dim=0.56, haze="#4a5a9e", snow=0.6)
    forest(s, -4, 326, hill, 21, 6.2, 4, dim=0.34, haze="#36468a", snow=0.7)
    ground(s, [(-5, G + 60), (40, G + 60), (90, G + 58), (140, G + 48), (190, G + 41), (235, G + 42), (285, G + 50), (325, G + 56)], G + 150, 11, tone=0.44, fall=0.35)
    for x, y, k, wall, g, ch in TIERS:
        if not k:
            continue
        y += G
        W = 23 * k
        cabin(s, x - W / 2, y, W, 17 * k, 13 * k, 15 * k, seed=int(x), sp=2.7 * k, wall=wall, windows=((0.27, 0.30, 5.6 * k, 6.4 * k), (0.73, 0.30, 5.6 * k, 6.4 * k), (0.5, 1.22, 4.6 * k, 5.0 * k)), side=(0.5,), sw=(5.0 * k, 5.8 * k),
              ov=2.6 * k, thick=4.6 * k, chimney=0.55 if ch else None, ck=0.92 * k, dim=0.20 * (0.75 - k) / 0.35, grp=(g,), smoke=ch and k > 0.5)
    for x, y, h, wd, sd in ((112, 62, 22, 6, 81), (163, 60, 24, 7, 82), (247, 60, 21, 6, 83), (268, 68, 24, 7, 84), (190, 80, 26, 8, 85), (242, 84, 28, 8, 86), (310, 80, 32, 9, 87), (128, 84, 26, 8, 88), (101, 74, 24, 7, 89)):
        pine(s, x, G + y, h, wd, sd, dim=0.12)
    ground(s, [(-5, G + 76), (40, G + 74), (90, G + 84), (150, G + 82), (210, G + 88), (270, G + 90), (325, G + 84)], G + 140, 12, tone=0.45, fall=0.3)
    church(s, 38, G + 104)
    pine(s, 24, G + 108, 46, 13, 63)
    pine(s, 97, G + 100, 30, 9, 64)
    pine(s, 219, G + 108, 40, 11, 61)
    ground(s, [(-5, G + 104), (30, G + 107), (70, G + 105), (120, G + 110), (180, G + 106), (230, G + 111), (280, G + 106), (325, G + 110)], G + 242, 13, tone=0.45, fall=0.10)
    bakery(s, 84, G + 125)
    cabin(s, 286, G + 121, 25, 24, 14, 15, seed=6, sp=2.8, wall="red", windows=((0.5, 0.30, 7, 7),), side=(0.5,), thick=4.2, chimney=0.4, grp=("bed2",), shut=("#0c2c2c", "#2c6c58", "#5ca880"))
    pine(s, 279, G + 125, 46, 13, 65)
    cabin(s, 222, G + 134, 36, 30, 18, 19, seed=7, windows=((0.23, 0.34, 7, 7.5), (0.5, 1.20, 5.4, 5.4)), door=(0.68, 8, 12.8), side=(0.30, 0.72), chimney=0.55, grp=("down", "up"), shut=("#4a1018", "#a02828", "#d85c40"), lamps=6)


def path(s, pts, w0, w1, tread=1.0):
    """A trodden way through the snow, narrower as it goes off: two soft shoulders, and the prints of everyone who came."""
    q = curve(pts, 8)
    w = s.win(min(p[0] for p in q) - 12, min(p[1] for p in q) - 6, max(p[0] for p in q) + 12, max(p[1] for p in q) + 8)
    X, Y = s.grid(w)
    flat = 2.1
    d, u, side = along(X, (Y - G) * flat, [(a, (b - G) * flat) for a, b in q])
    L = u.max()
    k = u / L
    half = w0 + (w1 - w0) * k + (fbm(X, Y, (9, 4), 5, 2) - 0.5) * 3.0
    c = lamplight(ramp(SNOW, steps(0.33 + 0.16 * (fbm(X, Y, (12, 4), 9, 2) - 0.5), 9, 0.5)), warmth(X, Y))
    s.paint(w, c, smooth(1.2, -1.8, d - half) * 0.85)
    for sg in (-1, 1):                                                    # what the feet have pushed aside, lit on its moon side
        up = np.exp(-((d - half - 1.0) / 1.5) ** 2) * (np.sign(side) == sg) * (0.45 + 0.4 * noise(X, Y, (7, 5), 21))
        s.paint(w, lamplight(ramp(SNOW, np.full(X.shape, 0.74 if sg > 0 else 0.60)), warmth(X, Y)), up * 0.8)
    step = 5.4
    for lane in (-0.45, 0.40):                                            # footprints, left and right
        sz = half * 0.16 + 0.7
        j = np.round(u / step + (0.5 if lane > 0 else 0))
        du = u - (j - (0.5 if lane > 0 else 0)) * step
        dv = np.where(np.sign(side) >= 0, d, -d) - lane * half + 1.2 * (hash2(j, lane * 10) - 0.5) * sz
        e = np.hypot(du / 1.7, dv / sz) - 1
        on = aa(e, 0.8) * (hash2(j, 3 + lane * 7) > 0.18)
        s.paint(w, lamplight(ramp(SNOW, np.full(X.shape, 0.17)), warmth(X, Y) * 0.7), on * 0.75 * tread)


def icefield(X, Y):
    pond = ellipse(X, Y, (74, G + 171), 56, 14.5)
    st = np.array(curve([(104, G + 177), (128, G + 186), (143, G + 200), (146, G + 216), (140, G + 244)], 8))
    d = np.full(X.shape, 1e9, np.float32)
    for k, (a, b) in enumerate(zip(st, st[1:])):
        f = k / (len(st) - 1.0)
        d = np.minimum(d, taper(X, Y, a, b, 9 + 10 * f, 9 + 10 * (f + 1.0 / len(st))))
    return melt(pond, d, 8) + (noise(X, Y, (13, 5), 3) - 0.5) * 2.6


def ice(s):
    w = s.win(8, G + 146, 186, G + 240)
    X, Y = s.grid(w)
    d = icefield(X, Y)
    far = icefield(X, Y - 3.4)
    drift = 1.6 * (noise(X, X * 0, (9, 1), 14) - 0.5)
    s.paint(w, lamplight(ramp(SNOW, 0.86 - 0.25 * smooth(0, 5, d)), warmth(X, Y) * 0.8), aa(d - 3.4 - drift, 2.0))      # the bank: snow, thick, its lip lit
    s.paint(w, rgb8("#131c4a"), aa(d - 0.6))
    # a sky lies in it: the moon's path, the lights' green, and dark where the wood stands over it
    n = fbm(X + 0.6 * Y, Y, (46, 6), 6, 3)
    t = 0.60 - 0.42 * smooth(G + 158, G + 190, Y) + 0.30 * (n - 0.5) - 0.20 * smooth(52, 22, X)
    c = ramp(["#04203a", "#083c5c", "#146484", "#3494ac", "#7ccad4", "#d8f6f6"], steps(t, 11, 0.5))
    c = lerp(c, rgb8("#4ce0a0"), 0.34 * np.exp(-((X - 66 - 0.5 * (Y - G - 170)) / 13) ** 2) * (0.5 + 0.8 * noise(X, Y, (30, 2.2), 8)))
    for x, k, a, col in ((150, 0.60, 14, "#ffb040"), (99, 0.42, 7, "#ffb850"), (91, 0.55, 4, "#ffc860"), (52, 0.34, 5, "#ffc060")):
        z = np.exp(-((X - x + (noise(X * 0, Y, (1, 2.2), int(x)) - 0.5) * 8) / a) ** 2) * k * np.clip(0.25 + 1.1 * noise(X, Y, (40, 1.8), int(x) + 1), 0, 1) * smooth(G + 192, G + 180, Y)
        c = c + (1 - c) * np.clip(z, 0, 1)[..., None] * rgb8(col)
    # cracks: long, bent, one side of each lit; and snow that the wind has left in combs
    for pts in ([(30, 172), (52, 168), (70, 174), (92, 170), (112, 176)], [(60, 160), (70, 174), (66, 184)], [(92, 170), (100, 162), (118, 164)]):
        q = curve([(a, G + b) for a, b in pts], 5)
        e, _, sd = along(X, Y, [(a + 1.2 * (hash2(k, 3) - 0.5), b + 0.9 * (hash2(k, 5) - 0.5)) for k, (a, b) in enumerate(q)])
        s_ = 0.5 + 0.5 * noise(X, Y, (12, 6), 4)
        c = lerp(c, rgb8("#c4f0f4"), aa(e - 0.25, 0.7) * 0.55 * s_)
        c = lerp(c, rgb8("#063050"), aa(np.abs(e - 0.9) - 0.3, 0.7) * (sd > 0) * 0.35 * s_)
    snow_ = smooth(0.60, 0.72, fbm(X + 1.5 * Y, Y, (22, 3.0), 61, 3) + 0.10 * smooth(-7, -1, d))
    c = lerp(c, ramp(["#7ea6d8", "#c8e0f8", "#f4faff"], 0.5 + 0.5 * (n - 0.3)), snow_ * 0.70)
    rng = np.random.default_rng(5)
    cut_ = np.zeros(X.shape, np.float32)
    for _ in range(11):                                                   # what the skates have written
        cx, cy, a, b = rng.uniform(45, 112), G + rng.uniform(163, 180), rng.uniform(8, 26), rng.uniform(2, 6)
        an = np.arctan2((Y - cy) / b, (X - cx) / a)
        q0 = rng.uniform(-3, 3)
        on = np.cos(an - q0) > rng.uniform(-0.3, 0.6)
        cut_ = np.maximum(cut_, aa(np.abs(ellipse(X, Y, (cx, cy), a, b)) - 0.22, 0.6) * on)
    c = lerp(c, rgb8("#d4f4fa"), cut_ * 0.50)
    down = smooth(G + 190, G + 204, Y)[..., None]                         # under the bridge it is night, and the lamps lie in it
    deep = ramp(["#071c3a", "#0c3454", "#1b5a78", "#3f8ea2"], steps(0.50 - 0.34 * smooth(G + 214, G + 240, Y) + 0.30 * (noise(X, Y, (34, 3.0), 77) - 0.5) + 0.22 * np.exp(-((Y - G - 222) / 5) ** 2), 7, 0.4))
    deep = lerp(deep, rgb8("#9cd4e4"), 0.5 * aa(np.abs(Y - G - 226 - 2.5 * np.sin(X / 6.0) - 0.12 * (X - 146)) - 0.3, 0.8) * noise(X, Y, (9, 9), 6))
    c = c * (1 - down) + deep * down
    s.paint(w, c, aa(d))
    s.paint(w, rgb8("#0b1536"), aa(d) * aa(-far) * 0.72)                                    # the far bank's shadow on it
    # stones at the edge, each with its cap, and dead reeds
    for x, y, a in ((34, 184, 4.2), (41, 187, 2.8), (122, 183.5, 3.2), (127, 187, 4.4), (104, 158.5, 2.6), (22, 166, 3.0), (164, 205, 3.6), (126, 206, 3.0)):
        y += G
        e = ellipse(X, Y, (x, y), a, a * 0.66) + (noise(X, Y, (2.4, 2), int(x)) - 0.5) * 0.9
        s.paint(w, rgb8("#0a0e28"), aa(e - 0.7))
        s.paint(w, ramp(["#1a1c3a", "#3c4268", "#7a80a4", "#b0b0c4"], relief(e, a, (0.5, -0.9))), aa(e))
        q = np.maximum(e - 0.2, Y - y + a * 0.18 + 0.5 * np.sin(X * 1.3))
        s.paint(w, lamplight(ramp(SNOW, 0.62 + 0.5 * (relief(q, a * 0.6, (0.4, -1)) - 0.4)), warmth(X, Y) * 0.6), aa(q))
    for x, y, n_ in ((30, 183, 5), (46, 187, 4), (119, 184, 5), (18, 170, 4), (167, 204, 4)):
        for k in range(n_):
            x0, y0 = x + 1.7 * k - n_ * 0.8, G + y + 0.8 * hash2(k, x)
            tipx, tipy = x0 + 3.4 * (hash2(k, x, 2) - 0.4), y0 - 7 - 5.5 * hash2(k, x, 3)
            s.paint(w, ramp(["#2a1a1c", "#8a6038"], 0.4 + 0.5 * hash2(k, x, 4)), aa(taper(X, Y, (x0, y0), (tipx, tipy), 0.55, 0.3), 0.8))
            if k % 2 == 0:
                s.paint(w, rgb8("#5a3420"), aa(taper(X, Y, (tipx, tipy - 1), (tipx, tipy + 1.6), 0.9, 0.9), 0.7))
                s.paint(w, rgb8("#e8f0ff"), aa(circle(X, Y, (tipx, tipy - 1.6), 0.75), 0.7))
    s.ice = (w, d)


def lamp_iron(X, Y, x, y, h, big, on, wreath=True):
    """A street lamp: cast iron, four panes, a hat of snow. on 0..1: its light. -> (rgb, alpha)"""
    k = big
    cy = y - h
    P = []
    IRON = ("#0a0a18", "#242440", "#56587c", "#a4a8c8")
    f = lambda d, cols, **o: P.append((d, cols, dict(dict(r=1.6 * k, light=(0.7, -0.6), outline=0.45 * k + 0.15), **o)))  # noqa: E731
    f(poly(X, Y, [(x - 2.9 * k, y + 0.4), (x + 2.9 * k, y + 0.4), (x + 1.7 * k, y - 4.4 * k), (x - 1.7 * k, y - 4.4 * k)]), IRON, r=2.4 * k)
    f(taper(X, Y, (x, y - 4 * k), (x, cy + 4.2 * k), 1.05 * k, 0.8 * k), IRON)
    for yy in (y - 5.0 * k, y - 0.55 * h, cy + 5.0 * k):
        f(box(X, Y, x - 1.7 * k, yy - 0.6 * k, x + 1.7 * k, yy + 0.6 * k, 0.5 * k), IRON)
    f(seg(X, Y, (x - 3.4 * k, cy + 6.2 * k), (x + 3.4 * k, cy + 6.2 * k)) - 0.5 * k, IRON)
    pane = poly(X, Y, [(x - 3.1 * k, cy - 3.4 * k), (x + 3.1 * k, cy - 3.4 * k), (x + 2.1 * k, cy + 3.6 * k), (x - 2.1 * k, cy + 3.6 * k)])
    d = np.hypot(X - x, (Y - cy - 0.4 * k) * 0.8) / (3.2 * k)
    lit = ramp(["#ff8c1c", "#ffc848", "#fff2b0", "#ffffff"], 1.15 - d)
    dark = ramp(["#101838", "#24386c", "#5a78b0"], 0.35 + 0.3 * (X - x) / k / 3 - 0.2 * (Y - cy) / k / 3)
    f(pane, lerp(dark, lit, on), outline=0.8 * k)
    if on < 0.5:
        f(np.maximum(np.abs(X - x) - 0.34 * k, pane), (IRON[0],) * 2, outline=0)
    f(np.maximum(np.abs(np.abs(X - x) - 2.55 * k + 0.14 * (Y - cy + 3.4 * k)) - (0.40 - 0.22 * on) * k, pane), (IRON[0], IRON[1]), outline=0)
    f(poly(X, Y, [(x - 4.0 * k, cy - 3.2 * k), (x + 4.0 * k, cy - 3.2 * k), (x + 1.2 * k, cy - 6.4 * k), (x - 1.2 * k, cy - 6.4 * k)]), IRON)
    e = union(ellipse(X, Y, (x, cy - 5.2 * k), 4.0 * k, 1.9 * k), ellipse(X, Y, (x, cy - 6.9 * k), 1.9 * k, 1.2 * k))
    f(np.maximum(e, Y - cy + 3.9 * k), SNOW[2:], tone=0.45 + 0.6 * (relief(e, 2 * k, (0.5, -1)) - 0.35), outline=0.5)
    f(circle(X, Y, (x, cy - 8.4 * k), 0.8 * k), ("#8a5414", "#ffe088"))
    if wreath:
        yy = y - 0.55 * h
        q = np.hypot(X - x, Y - yy)
        f(np.abs(q - 2.6 * k) - 1.05 * k, ramp(["#0c3a24", "#207a44", "#6cc870"], noise(X, Y, 1.2, 5) + 0.10 * (X - x)), outline=0.4)
        f(union(ellipse(X, Y, (x - 1.3 * k, yy + 2.7 * k), 1.4 * k, 0.9 * k, 25), ellipse(X, Y, (x + 1.3 * k, yy + 2.7 * k), 1.4 * k, 0.9 * k, -25), taper(X, Y, (x, yy + 2.8 * k), (x + 1.2 * k, yy + 5.0 * k), 0.6 * k, 0.4 * k)), ("#8a101c", "#e83830", "#ff8a70"), outline=0.35)
    return figure(P, X, Y, line_=(0.045, 0.04, 0.09))


def lamp_glow(X, Y, x, y, h, big):
    d = np.hypot(X - x, Y - y + h)
    return 0.50 * np.exp(-(d / (8.0 * big)) ** 1.25) + 0.22 * np.exp(-(d / (18 * big)) ** 2)


def lantern(s, x, y, h, big=1.0, run=None):
    """run: the name of the state run that lights it (0 dark, 1 catching, 2 lit): the lamplighter has this one to do."""
    w = s.win(x - 30 * big, y - h - 24 * big, x + 30 * big, y + 5)
    X, Y = s.grid(w)
    if run is None:
        s.glow(w, lamp_glow(X, Y, x, y, h, big), rgb8("#ffac48"))
    e = ellipse(X, Y, (x + 0.6, y + 0.2), 5.0 * big, 1.8 * big)
    s.paint(w, lamplight(ramp(SNOW, np.full(X.shape, 0.75)), warmth(X, Y)), aa(e))
    s.paint(w, *lamp_iron(X, Y, x, y, h, big, 1.0 if run is None else 0.0))
    if run is None:
        s.lit.append((x - 2.6 * big, y - h - 3.2 * big, x + 2.6 * big, y - h + 3.4 * big, int(x), None))
    else:
        s.lampjobs.append((run, x, y, h, big))


def bridge(s, c=146.0, y=G + 212, half=37.0, rise=13.0):
    w = s.win(c - half - 8, y - rise - 22, c + half + 8, y + 24)
    X, Y = s.grid(w)
    arch = lambda x, k=1.0: y - rise * k * (1 - ((x - c) / half) ** 2)  # noqa: E731
    inside = aa(np.abs(X - c) - half - 2)
    wood = ("#160c16", "#33201f", "#5f3a28", "#95613a", "#cf945a")
    warm = np.clip(np.exp(-np.abs(X - (c - 33)) / 22) + np.exp(-np.abs(X - (c + 33)) / 22), 0, 1)
    # its shadow and its picture in the ice
    ref = np.abs(Y - (2 * (y + 1.5) - arch(X)) + 2) - 4.0
    s.paint(w, rgb8("#0a1230"), aa(ref, 3.0) * inside * aa(icefield(X, Y)) * 0.62)

    def rail(dx, dy, dim, hgt):
        def posts():
          for k in range(-3, 4):
            px = c + k * half / 3.25 + dx
            py = arch(px - dx) + dy
            e = box(X, Y, px - 1.5, py - hgt, px + 1.5, py + 2)
            s.paint(w, rgb8("#0c0814"), aa(e - 0.7))
            s.paint(w, ramp(wood, np.clip(0.42 + 0.22 * (X - px) + 0.35 * warm, 0, 1) * dim), aa(e))
            e = ellipse(X, Y, (px, py - hgt - 0.6), 2.5, 1.7)
            s.paint(w, rgb8("#101538"), aa(e - 0.5))
            s.paint(w, lamplight(ramp(SNOW, 0.62 * dim + 0.5 * (relief(e, 1.6, (0.4, -1)) - 0.4)), warm * 0.5), aa(e))
        for q, th in ((hgt - 3.0, 1.25), (hgt * 0.45, 0.95)):
            e = np.abs(Y - (arch(X - dx) + dy - q)) - th
            s.paint(w, rgb8("#0c0814"), aa(e - 0.6) * inside)
            s.paint(w, ramp(wood, np.clip(0.52 + 0.40 * warm - 0.22 * (Y - (arch(X - dx) + dy - q)), 0, 1) * dim), aa(e) * inside)
            if th > 1:
                e = np.abs(Y - (arch(X - dx) + dy - q - th - 0.7) + 0.5 * noise(X, X * 0, (4, 1), 3)) - 0.85
                s.paint(w, lamplight(ramp(SNOW, np.full(X.shape, 0.82 * dim)), warm * 0.45), aa(e) * inside)
        if dim == 1.0:
            posts()
    rail(2.5, -4.6, 0.62, 10)
    # the deck: snow above, the beam and the plank ends below
    e = np.maximum(arch(X) - 5.0 - Y, Y - arch(X))
    s.paint(w, lamplight(ramp(SNOW, steps(0.66 + 0.25 * (noise(X, Y, (8, 2), 3) - 0.5) - 0.05 * (Y - arch(X) + 5), 9, 0.4)), warm * 0.85), aa(e) * inside)
    e = np.maximum(arch(X) - Y, Y - (arch(X, 0.86) + 6.4))
    s.paint(w, rgb8("#0c0814"), aa(e - 0.8) * inside)
    f = (X - c) / 3.4
    fr = np.abs(f - np.round(f))
    v = Y - arch(X)
    t = np.where(v < 2.6, 0.46 + 0.5 * warm - 0.4 * (fr > 0.40), 0.30 + 0.34 * warm + 0.12 * np.sin(v * 1.4 + noise(X, Y, (20, 2), 1) * 3))
    s.paint(w, ramp(wood, np.clip(t, 0, 1)), aa(e) * inside)
    s.paint(w, rgb8("#0c0814"), aa(np.abs(v - 2.7) - 0.3) * aa(e) * inside)
    rail(0.0, 0.6, 1.0, 12)


def gift(s, x, y, w_, h_, col, rib, seed=0):
    """A parcel in the snow under the tree."""
    w = s.win(x - w_ - 4, y - h_ - 7, x + w_ + 4, y + 3)
    X, Y = s.grid(w)
    P = [(box(X, Y, x - w_ / 2, y - h_, x + w_ / 2, y, 0.4), col, dict(r=2.4)), (np.maximum(np.abs(X - x) - 0.8, box(X, Y, x - w_ / 2, y - h_, x + w_ / 2, y) + 0.1), rib, dict(r=1, outline=0)),
         (np.maximum(np.abs(Y - y + h_ * 0.45) - 0.6, box(X, Y, x - w_ / 2, y - h_, x + w_ / 2, y) + 0.1), rib, dict(r=1, outline=0)),
         (box(X, Y, x - w_ / 2 - 0.6, y - h_ - 0.9, x + w_ / 2 + 0.6, y - h_ + 1.1, 0.4), col, dict(r=1.2, bias=0.15)),
         (union(ellipse(X, Y, (x - 1.7, y - h_ - 2.2), 1.8, 1.1, 28), ellipse(X, Y, (x + 1.7, y - h_ - 2.2), 1.8, 1.1, -28)), rib, dict(r=1.2, outline=0.4))]
    s.paint(w, *figure(P, X, Y, outline=0.65, line_=INK))
    s.paint(w, lamplight(ramp(SNOW, np.full(X.shape, 0.8)), np.full(X.shape, 0.5, np.float32)), aa(Y * 0 + np.maximum(y - 0.9 + 0.9 * np.sin(X * 1.1 + seed) - Y, np.abs(X - x) - w_ / 2 - 1.6)) * (Y < y + 1.2))


def bigfir(s, x=153.0, y=G + 161, h=106.0, w=35.0):
    """The town's tree: snow, garlands of gold beads, glass balls, sugar canes, and the star. Its lights are s.bulbs, and move."""
    q = s.win(x - 70, y - h - 14, x + 70, y + 12)
    X, Y = s.grid(q)
    d = np.hypot((X - x) / 1.0, (Y - (y - h * 0.36)) / 1.5)
    s.glow(q, 0.40 * np.exp(-(d / 30) ** 2), rgb8("#ff7a28"))
    e = np.hypot((X - x - 1) / (w * 1.12), (Y - y + 1) / 7.5)
    s.shade(q, 0.62 * smooth(1.05, 0.55, e), (0.10, 0.06, 0.16))
    e = box(X, Y, x - 5, y - 4, x + 5, y + 3.4, 1.5)                      # the tub it stands in
    s.paint(q, rgb8("#1a0c12"), aa(e - 0.8))
    s.paint(q, ramp(["#4a2414", "#9a5a2c", "#e0a05c"], 0.55 + 0.3 * np.sin(X * 2.6) - 0.35 * (np.abs(Y - y - 0.8) < 0.7)), aa(e))
    before = s.rgb[q].copy()
    pine(s, x, y, h * 0.985, w, 90, tiers=9, snow=0.74, most=13, tip=False, green=("#04100f", "#0a2620", "#14463a", "#26705a", "#4c9c74"), white=("#4a5c96", "#8094c4", "#bccbea", "#ecf0fa", "#fffdf2"))
    on = np.abs(s.rgb[q] - before).max(-1) > 0.01
    s.paint(q, s.rgb[q] * np.array([1.12, 0.98, 0.78]) + np.array([0.075, 0.030, 0.0]), on * 0.62)
    # dark between the tiers, so that each hangs clear of the next
    rng = np.random.default_rng(2)
    s.bulbs = []
    rows = 7
    for k in range(rows):
        f = (k + 0.62) / rows
        yy = y - h * 0.93 + h * 0.90 * f
        half = w * (f ** 0.95) * 0.90
        a, b = (x - half, yy - 1.5), (x + half, yy - 3.5)
        sag = 3.0 + half * 0.20
        pts = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, 25)]
        dd, ss, _ = along(X, Y, pts)
        ln = ss.max()
        bead = np.abs(ss / 2.2 - np.round(ss / 2.2)) * 2.2
        s.paint(q, rgb8("#3a1c08"), aa(dd - 1.0) * 0.55)
        s.paint(q, ramp(["#b06a18", "#ffc848", "#fff4b0"], np.clip(1 - np.hypot(dd, bead) / 1.3, 0, 1)), aa(np.hypot(dd, bead) - 0.85))
        m = max(2, int(ln / 8.6) + 1)
        for j in range(m):
            u = (j + 0.5) / m
            px = a[0] + (b[0] - a[0]) * u
            py = a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)
            s.bulbs.append((px, py + 1.8, k, j))
        for j in range(max(1, m - 1)):
            u = (j + 1.0) / m + rng.uniform(-0.03, 0.03)
            px, py = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u) + 6.4
            if py > y - 4 or k == 0:
                continue
            rr = 1.9 + 1.05 * f
            z = (j + 2 * k) % 6
            if z == 3 and k > 1:                                          # a sugar cane
                cn = along(X, Y, [(px + 1.2, py + 3.4), (px + 1.2, py - 1.0)] + [(px - 0.2 + 1.4 * math.cos(math.radians(g)), py - 1.2 + 1.5 * math.sin(math.radians(g))) for g in range(0, -181, -45)])
                s.paint(q, rgb8("#0a0a18"), aa(cn[0] - 1.35) * 0.8)
                s.paint(q, np.where((np.floor(cn[1] / 1.5) % 2 == 0)[..., None], rgb8("#ff4038"), rgb8("#fffaf0")), aa(cn[0] - 0.85, 0.8))
                continue
            if z == 5 and k > 1:                                          # a gingerbread heart
                e = union(circle(X, Y, (px - 1.1, py - 0.6), 1.5), circle(X, Y, (px + 1.1, py - 0.6), 1.5), poly(X, Y, [(px - 2.4, py), (px + 2.4, py), (px, py + 3.0)]))
                s.paint(q, rgb8("#1a0a08"), aa(e - 0.5))
                s.paint(q, ramp(["#7a3c14", "#c47830", "#f0b060"], relief(e, 2)), aa(e))
                s.paint(q, rgb8("#fff4e0"), aa(np.abs(e + 0.9) - 0.25, 0.7) * 0.8)
                continue
            e = circle(X, Y, (px, py), rr)
            col = [("#4a0818", "#c01828", "#ff5848", "#ffe0d8"), ("#5a3408", "#d08a1c", "#ffd050", "#fffbe0"), ("#101448", "#3448c0", "#7ca0ff", "#f0f6ff"), ("#3c0a40", "#9a2c94", "#e878d0", "#fff0ff")][(j + k) % 4]
            s.paint(q, rgb8("#0a0a18"), aa(e - 0.55) * 0.85)
            tt = 0.90 - np.hypot(X - px - rr * 0.30, Y - py + rr * 0.32) / (rr * 1.65) + 0.18 * np.exp(-(np.hypot(X - px + rr * 0.5, Y - py - rr * 0.55) / (rr * 0.35)) ** 2)
            s.paint(q, ramp(col, tt), aa(e))
            s.paint(q, rgb8("#c89030"), aa(box(X, Y, px - 0.6, py - rr - 0.8, px + 0.6, py - rr + 0.3), 0.7))
    for gx, gy, a, b, c, rb in ((131, 5.0, 8, 6, ("#5a0c1c", "#c02430", "#ff6a58"), ("#c08018", "#fff0a0")), (141.5, 7.0, 7, 8.5, ("#0c3a30", "#1f8058", "#78d8a0"), ("#a01828", "#ff6a60")),
                                (166, 6.6, 9, 5.5, ("#14246c", "#3458cc", "#8cb4ff"), ("#d0d8f0", "#ffffff")), (175.5, 4.6, 6, 6.5, ("#6a3a08", "#e0a030", "#fff0a0"), ("#a01828", "#ff6a60"))):
        gift(s, gx, y + gy, a, b, c, rb, int(gx))
    bigstar(s, x, y - h - 1.0, 8.4)


def bigstar(s, x, y, r):
    """The star on the tree: ten facets, a gold rim, a socket under it."""
    w = s.win(x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.4)
    X, Y = s.grid(w)
    d = np.hypot(X - x, Y - y)
    s.glow(w, np.exp(-(d / r) ** 1.4 * 1.15) * 0.80, rgb8("#ffc860"))
    s.paint(w, rgb8("#5a3408"), aa(taper(X, Y, (x, y + r * 0.4), (x, y + r * 0.95), 1.2, 1.9) - 0.5))
    s.paint(w, ramp(["#9a5c10", "#f0b840", "#fff0a0"], 0.5 + (X - x) / 4), aa(taper(X, Y, (x, y + r * 0.4), (x, y + r * 0.95), 1.2, 1.9)))
    pts = [(x + r * (1.0 if k % 2 == 0 else 0.44) * math.cos(math.radians(-90 + 36 * k)), y + r * (1.0 if k % 2 == 0 else 0.44) * math.sin(math.radians(-90 + 36 * k))) for k in range(10)]
    e = poly(X, Y, pts)
    s.paint(w, rgb8("#8a4a08"), aa(e - 0.8))
    a = (np.degrees(np.arctan2(Y - y, X - x)) + 90) % 72
    facet = np.where(a < 36, 0.95, 0.42) + 0.25 * np.clip(-(X - x) * 0.05 - (Y - y) * 0.05, -1, 1)
    s.paint(w, ramp(["#e89820", "#ffc83c", "#ffe880", "#fffbe0", "#ffffff"], facet + 0.35 * np.exp(-(d / (0.4 * r)) ** 2)), aa(e, 0.8))


def bench(s, x, y):
    """A split log to sit on, and the boots of whoever is skating."""
    w = s.win(x - 14, y - 10, x + 14, y + 3)
    X, Y = s.grid(w)
    P = []
    for sx in (-8, 7):
        P.append((box(X, Y, x + sx - 1.4, y - 5, x + sx + 1.4, y, 0.4), LOGS[1:], dict(r=1.5)))
    P.append((box(X, Y, x - 11, y - 7, x + 11, y - 4.2, 1.2), LOGS[1:], dict(r=2)))
    P.append((np.maximum(box(X, Y, x - 11, y - 8.6 + 0 * X, x + 4, y - 6.4, 1.0), -9 + 0 * X), SNOW[3:], dict(r=1.2, light=(0.4, -1), outline=0.4)))
    for sx in (6.0, 9.4):
        P.append((union(box(X, Y, x + sx - 1.1, y - 11.2 + 1, x + sx + 1.1, y - 7, 0.4), box(X, Y, x + sx - 1.1, y - 8.4, x + sx + 2.2, y - 6.8, 0.6)), ("#1c0c10", "#5a2c1c", "#a86038"), dict(r=1.2, outline=0.5)))
    s.paint(w, *figure(P, X, Y, outline=0.6, line_=INK))


def woodpile(s, x, y, n=5):
    w = s.win(x - 2, y - 14, x + n * 3.6 + 4, y + 2)
    X, Y = s.grid(w)
    P = []
    for r_ in range(3):
        for k in range(n - r_):
            c = (x + 2 + (k + r_ * 0.5) * 3.6, y - 1.7 - r_ * 3.1 - 0.0 * k)
            q = np.hypot(X - c[0], Y - c[1]) / 1.8
            P.append((circle(X, Y, c, 1.75), ramp(["#5a3222", "#a8703c", "#e4b070"], 0.95 - 0.5 * q - 0.25 * (np.abs(q - 0.5) < 0.16)), dict(outline=0.45)))
    top = y - 1.7 - 3 * 3.1
    P.append((ellipse(X, Y, (x + n * 1.8 + 0.3, top + 1.2), n * 1.25, 1.7), SNOW[3:], dict(r=1.6, light=(0.4, -1), outline=0.45)))
    s.paint(w, *figure(P, X, Y, outline=0.5, line_=INK))


def village2(s):
    s.lampjobs = []
    path(s, [(181, G + 209), (184, G + 197), (187, G + 184), (184, G + 172), (176, G + 164)], 7, 6)
    path(s, [(188, G + 188), (218, G + 175), (244, G + 159), (247, G + 147), (247, G + 137)], 6, 3.4)
    path(s, [(128, G + 160), (116, G + 150), (113, G + 140), (111, G + 128)], 5, 3.2)
    path(s, [(116, G + 149), (90, G + 137), (66, G + 123), (52, G + 107)], 4.6, 3.0)
    ice(s)
    bench(s, 76, G + 158)
    woodpile(s, 272, G + 128, 5)
    bigfir(s)
    lantern(s, 191, G + 176, 25, 1.0, run="lamp1")
    lantern(s, 91, G + 151, 21, 0.85)
    bridge(s)
    lantern(s, 109, G + 212, 29, 1.12, run="lamp3")
    lantern(s, 183, G + 211, 29, 1.12, run="lamp2")
    ground(s, [(-5, G + 194), (30, G + 201), (66, G + 211), (94, G + 224), (106, G + 238), (112, G + 252), (168, G + 252), (178, G + 236), (200, G + 225), (240, G + 217), (290, G + 213), (325, G + 208)], G + 240, 14,
           tone=0.50, fall=0.60, rim=0.42)
    big = dict(most=8, snow=0.92, haze="#0a1030", green=("#040a18", "#081626", "#0f2832", "#1a4444", "#2e6858"), white=("#1c2c62", "#3c5698", "#7090cc", "#aac2ee", "#e8f0ff"))
    pine(s, 0, G + 232, 168, 40, 101, tiers=9, dim=0.14, **big)
    pine(s, 322, G + 232, 156, 34, 102, tiers=9, dim=0.12, **big)
    pine(s, 24, G + 216, 84, 23, 103, tiers=7, dim=0.04, most=7, snow=0.9)


# =============================================================================== the friends ==
INK = (0.075, 0.055, 0.13)
SX, SY = 250.0, G + 234                                                  # the snowman's foot
COAL = ("#0a0a1a", "#22223a", "#5a5e86")
WHITE = ("#2e4286", "#5672b8", "#8ea8e0", "#c2d4f6", "#ecf2fe", "#ffffff")


def over(a, b):
    """b over a, both (rgb, alpha)."""
    q = b[1][..., None]
    return a[0] * (1 - q) + b[0] * q, np.maximum(a[1], b[1])


def snowball(X, Y, c, a, b, seed=1):
    """(distance, picture): packed snow; the lamps are at its left and below, the moon behind it at the right."""
    d = ellipse(X, Y, c, a, b) + (noise(X, Y, (5, 4), seed) - 0.5) * 0.9
    x, y = (X - c[0]) / a, (Y - c[1]) / b
    r = np.clip(np.hypot(x, y), 0, 1)
    z = np.sqrt(np.clip(1 - r * r, 0, 1))
    pat = fbm(X + 0.4 * Y, Y, (7.5, 5), seed + 2, 2) - 0.5
    d1, d2, _ = F.cells(X, Y, (6.2, 4.6), seed + 6)
    t = 0.47 * z + 0.17 - 0.19 * y - 0.36 * x + 0.34 * pat - 0.10 * smooth(0.34, 0.12, d1) + 0.05 * smooth(0.10, 0.0, d2 - d1)
    c0 = ramp(WHITE, steps(np.clip(t, 0, 1), 8, 0.35))
    w = np.clip(-0.72 * x + 0.42 * y - 0.22, 0, 1) * smooth(0.25, 1.0, r)
    c0 = lerp(c0, c0 * np.array([1.06, 0.84, 0.52]) + np.array([0.16, 0.05, 0.0]), np.clip(steps(w * 1.5, 5, 0.4), 0, 1))
    rim = smooth(0.80, 0.97, r) * np.clip(0.8 * x - 0.65 * y - 0.25, 0, 1)
    return d, lerp(c0, rgb8("#e2ecff"), np.clip(rim * 1.5, 0, 1))


MOUTHS = {                                                               # pebbles: x, y, from the middle of the mouth
    "smile": [(-6.2, -1.6), (-4.0, 1.0), (-1.2, 2.3), (1.8, 2.3), (4.6, 1.0), (6.8, -1.6)],
    "grin": [(-6.8, -2.6), (-5.0, 0.6), (-2.2, 2.9), (1.2, 3.4), (4.6, 2.4), (6.6, -0.2), (7.8, -3.0)],
    "flat": [(-5.4, 0.8), (-3.0, 0.4), (-0.6, 0.2), (1.8, 0.2), (4.2, 0.4)],
    "sad": [(-5.4, 3.4), (-3.4, 1.4), (-0.8, 0.4), (1.8, 0.4), (4.4, 1.4), (6.4, 3.4)],
    "oh": [(-2.0, 0.4), (0.4, -1.4), (2.8, 0.4), (2.2, 3.0), (-1.4, 3.0)],
}


def snowman(X, Y, gaze=(0, 0), lid=0.0, brow=0.0, mouth="smile", nose="carrot", tilt=0.0, up=0.0, arm=0.0, arm2=0.0, tail=0.0, blush=0.0, hat=0.0, shine=0.0, bite=0.0, look=0.0):
    """gaze: where the eyes go (units). lid 0..1. brow > 0 worried, < 0 bold. nose: carrot, none, red. tilt: the head, degrees.
    up: the head lifted. look: how far the face has turned up. arm, arm2: his left on the glass, and his right, degrees. shine: how the red nose glows."""
    P = []
    # twigs behind him
    ax, ay = SX + 13, SY - 43
    q = math.radians(-34 - arm2)
    e1 = (ax + 13 * math.cos(q), ay + 13 * math.sin(q))
    e2 = (e1[0] + 8 * math.cos(q - 0.35), e1[1] + 8 * math.sin(q - 0.35))
    wood = ["#1e1016", "#4c2c22", "#8a5636"]
    tw = union(taper(X, Y, (ax, ay), e1, 1.6, 1.2), taper(X, Y, e1, e2, 1.2, 0.7), taper(X, Y, e1, (e1[0] + 6 * math.cos(q + 0.5), e1[1] + 6 * math.sin(q + 0.5)), 1.0, 0.5),
               taper(X, Y, e1, (e1[0] + 5.5 * math.cos(q - 1.2), e1[1] + 5.5 * math.sin(q - 1.2)), 0.9, 0.5))
    P.append((tw, wood, dict(r=1.5)))
    base = snowball(X, Y, (SX, SY - 16), 21.5, 17.5, 3)
    P.append((np.maximum(base[0], Y - SY - 0.6 + 0.6 * noise(X, Y, (3, 3), 4)), base[1]))
    mid = snowball(X, Y, (SX, SY - 41), 15.6, 13.6, 5)
    P.append((mid[0], mid[1]))
    # the shadow of ball on ball
    for yy, rr in ((SY - 45.5, 0), (SY - 38, 1), (SY - 20, 2)):
        b = ellipse(X, Y, (SX - 3.5 + 0.8 * rr, yy + rr), 2.0, 2.1)
        P.append((b, COAL, dict(r=2.0, outline=0.4)))
    # the other arm, in front, a red mitten on it
    ax, ay = SX - 12.5, SY - 44
    q = math.radians(200 + arm)
    e1 = (ax + 13 * math.cos(q), ay + 13 * math.sin(q))
    e2 = (e1[0] + 6 * math.cos(q + 0.4), e1[1] + 6 * math.sin(q + 0.4))
    P.append((union(taper(X, Y, (ax, ay), e1, 1.7, 1.3), taper(X, Y, e1, e2, 1.3, 1.0)), wood, dict(r=1.6)))
    m = union(ellipse(X, Y, (e2[0], e2[1]), 4.0, 3.5, math.degrees(q)), ellipse(X, Y, (e2[0] + 2.2 * math.cos(q + 1.7), e2[1] + 2.6 * math.sin(q + 1.7)), 2.3, 1.5, math.degrees(q + 1.2)))
    P.append((m, ["#5a0c1c", "#b81c28", "#f04a3c", "#ff9a78"], dict(r=3.5)))
    # the scarf's tail blows
    c = [(SX - 7, SY - 54), (SX - 13, SY - 49), (SX - 17 - tail, SY - 41 - tail * 0.6), (SX - 18 - tail * 2.2, SY - 32 - tail * 1.6)]
    d, u, side = along(X, Y, curve(c, 6))
    stripe = np.floor(u / 3.0) % 3
    RED, GRN = ramp(["#6a0e1e", "#c42430", "#ff6a50"], 0.5 - side / 9 + 0.10 * np.sin(u * 4)), ramp(["#0c3a34", "#1c7a58", "#6cd090"], 0.5 - side / 9 + 0.10 * np.sin(u * 4))
    P.append((np.maximum(d - 3.4, u - 24.5), np.where((stripe == 2)[..., None], GRN, RED)))
    # ---- the head
    hx, hy = SX - 1.0, SY - 67.5 - up
    HXg, HYg = turned(X, Y, (hx, hy + 11), tilt)
    X0, Y0 = X, Y
    X, Y = HXg, HYg
    H = snowball(X, Y, (hx, hy), 16.6, 15.4, 9)
    P.append((H[0], H[1]))
    fx, fy = hx - 3.2, hy + 0.2 - 1.0 * look
    if blush:
        col = H[1]
        for sx in (-8.0, 9.0):
            k = np.exp(-(np.hypot((X - fx - sx) / 3.4, (Y - fy - 3.4) / 2.4)) ** 2) * blush * 0.62
            col = lerp(col, rgb8("#ff7a78"), k)
        P[-1] = (H[0], col)
    if shine:
        col = P[-1][1]
        k = np.exp(-(np.hypot(X - fx, Y - fy - 1.5) / 9.5) ** 2) * shine
        P[-1] = (H[0], lerp(col, col * np.array([1.0, 0.42, 0.34]) + np.array([0.12, 0.0, 0.0]), k * 0.85))
    for sx, w in ((-5.9, 1.0), (6.3, 1.0)):
        ex, ey = fx + sx, fy - 3.0
        if lid >= 0.95:
            arc = np.abs(ellipse(X, Y, (ex, ey - 1.2), 2.8, 2.4)) - 0.55
            P.append((np.maximum(arc, ey - 0.4 - Y), COAL, dict(r=1, outline=0)))
        else:
            e = ellipse(X, Y, (ex, ey), 2.6 * w, 3.6)
            P.append((e, COAL, dict(r=2.6, outline=0.35, bias=-0.15)))
            g = ellipse(X, Y, (ex + gaze[0] * 0.55 - 0.5, ey + gaze[1] * 0.75 - 1.1), 0.95, 1.1)
            P.append((np.maximum(g, e + 0.3), ["#ffffff"] * 2, dict(outline=0)))
            if lid > 0:
                P.append((np.maximum(e - 0.8, Y - (ey - 3.9 + 7.0 * lid)), WHITE[2:5], dict(outline=0, r=2)))
        bx, by = ex + 0.3, ey - 5.6 - (0.8 if brow < 0 else 0)
        s_ = 1 if sx < 0 else -1
        P.append((taper(X, Y, (bx - 2.7, by + s_ * brow), (bx + 2.7, by - s_ * brow), 0.75, 0.75), wood, dict(r=1, outline=0.25)))
    if mouth == "oh":
        P.append((ellipse(X, Y, (fx + 0.8, fy + 8.4), 2.5, 2.9), COAL, dict(r=2, outline=0.3, bias=-0.2)))
    for px, py in () if mouth == "oh" else MOUTHS[mouth]:
        P.append((ellipse(X, Y, (fx + 0.4 + px, fy + 7.0 + py), 1.15, 1.1), COAL, dict(r=1.2, outline=0, bias=-0.1)))
    if nose == "carrot":
        a, b = (fx + 0.6, fy + 1.4), (fx - 11.5, fy + 4.2 - 5.5 * look)
        d = taper(X, Y, a, b, 2.5, 0.6)
        ring = np.abs(((X - a[0]) * -0.97 + (Y - a[1]) * 0.24) % 3.6 - 1.8) < 0.45
        P.append((d, ramp(["#8a3008", "#ee6c10", "#ffa030", "#ffd880"], 0.95 * relief(d, 2.6, (-0.5, -0.8)) + 0.1 - 0.22 * ring)))
    elif nose == "none":
        P.append((ellipse(X, Y, (fx + 0.4, fy + 1.4), 1.4, 1.3), ["#30427e", "#5a72b4"], dict(r=1, outline=0)))
    elif nose == "red":
        d = circle(X, Y, (fx, fy + 1.4), 3.5)
        t = np.clip(1.0 - np.hypot(X - fx + 1.0, Y - fy - 0.2) / 4.6, 0, 1)
        P.append((d, ramp(["#7a0a1c", "#d81c28", "#ff4a3c", "#ffc0a0", "#ffffff"], t * (0.80 + 0.35 * shine) + 0.10 + 0.12 * shine), dict(line=(0.30, 0.02, 0.06))))
    # the scarf round his neck, over the chin's shadow
    X, Y = X0, Y0
    c = curve([(SX - 12, SY - 54.0), (SX - 5, SY - 50.6), (SX + 3, SY - 50.4), (SX + 11.5, SY - 53.6)], 6)
    d, u, side = along(X, Y, c)
    stripe = np.floor(u / 3.4) % 3
    tn = 0.56 - side / 8 + 0.10 * np.sin(u * 3.6)
    P.append((d - 3.3, np.where((stripe == 2)[..., None], ramp(["#0c3a34", "#1c7a58", "#6cd090"], tn), ramp(["#6a0e1e", "#c42430", "#ff6a50"], tn))))
    P.append((ellipse(X, Y, (SX - 8.5, SY - 51.8), 3.6, 3.2), ["#6a0e1e", "#c42430", "#ff6a50"], dict(r=3)))
    # the hat
    X, Y = turned(X0, Y0, (hx, hy + 11), tilt + 7 + hat * 0.6)
    hy2 = hy - 11.6 - hat
    felt = ["#0b0a1c", "#1c1a38", "#3a3a68", "#7884bc"]
    lite = (0.9, -0.5)
    P.append((poly(X, Y, curve([(hx - 8.6, hy2 + 1), (hx - 9.0, hy2 - 9), (hx - 9.8, hy2 - 16.5), (hx, hy2 - 18), (hx + 9.8, hy2 - 16.5), (hx + 9.0, hy2 - 9), (hx + 8.6, hy2 + 1)], 5, True)), felt, dict(r=5, light=lite)))
    P.append((np.maximum(np.abs(Y - hy2 + 3.4 - 0.012 * (X - hx) ** 2) - 2.0, np.abs(X - hx) - 8.9), ["#5a0c1c", "#b01c2a", "#e84438"], dict(tone=0.42 + (X - hx) / 24, outline=0.3)))
    P.append((ellipse(X, Y, (hx, hy2 + 0.6), 15.6, 2.9), felt, dict(r=2.4, light=(0.6, -1))))
    top = ellipse(X, Y, (hx + 0.5, hy2 - 17.6), 9.6, 2.3) + (noise(X, X * 0, (4, 1), 2) - 0.5) * 1.2
    P.append((top, WHITE[1:], dict(r=2.0, light=(0.6, -1), bias=0.1)))
    for q, c in ((25, 0), (-25, 1)):
        P.append((ellipse(X, Y, (hx - 5.6 + (3 if c else -3), hy2 - 4.6), 3.5, 1.7, q), ["#0a3a2c", "#24885a", "#80e0a0"], dict(r=1.6, outline=0.4)))
    for px, py in ((-6.8, -3.6), (-4.6, -3.4), (-5.8, -5.6)):
        P.append((circle(X, Y, (hx + px, hy2 + py), 1.15), ["#8a0c1c", "#ff4038", "#ffd0c0"], dict(r=1.2, outline=0.3)))
    return figure(P, X0, Y0, outline=0.8, line_=INK, tones=None)


FUR = ("#2c1a1e", "#5a3a30", "#8e6448", "#c0966a", "#ecd2a4")
CREAM = ("#7c7488", "#b8aeb8", "#e6dcd4", "#fffaf0")


def hare(X, Y, hip=(0, -8), chest=(5, -17), head=(9, -26), nod=0.0, ears=(-26, -4), paws=((10, -9), (12, -10)), feet=((4, 0), (7, 0)), eye="open", gaze=(0, 0), tail=(-8, -7), holds=None, munch=0,
         squash=1.0, plump=9.2, at=(0, 0), bitten=0):
    """A winter hare, looking right; everything in units from `at`, the ground under it. ears: two angles, 0 up, + forward."""
    ox, oy = at
    q = lambda p: (ox + p[0], oy + p[1])  # noqa: E731
    P = []
    hip, chest, head, tail = q(hip), q(chest), q(head), q(tail)
    # the far limbs, the scut
    P.append((ellipse(X, Y, (q(feet[1])[0], q(feet[1])[1] - 1.6), 5.6, 2.0), FUR[:4], dict(r=2.4, bias=-0.15)))
    P.append((taper(X, Y, (chest[0] + 1, chest[1] + 2), q(paws[1]), 2.8, 1.8), FUR[:4], dict(r=2.4, bias=-0.15)))
    P.append((circle(X, Y, tail, 3.6) + (noise(X, Y, 1.6, 2) - 0.5) * 1.4, CREAM, dict(r=3)))
    # the ears, behind the head
    nx, ny = turned(np.float32(head[0] - 3.4), np.float32(head[1] - 3.6), head, nod)
    for k, a in enumerate(ears):
        s_ = math.radians(a - 90)
        for ln, ra, rb, cols, o in ((14.0, 1.9, 2.7, FUR, {}), (11.4, 0.7, 1.35, ("#a04848", "#e88880", "#ffc0a8"), dict(outline=0))):
            root = (float(nx) + 2.4 * (k == 1), float(ny))
            tip = (root[0] + ln * math.cos(s_), root[1] + ln * math.sin(s_))
            m = ((root[0] + tip[0]) / 2 - 0.6, (root[1] + tip[1]) / 2)
            P.append((union(taper(X, Y, root, m, ra, rb), taper(X, Y, m, tip, rb, ra * 0.45)), cols, dict(r=2.6, bias=-0.12 * (k == 0), **o)))
    body = melt(ellipse(X, Y, hip, plump, plump * 0.92 * squash), melt(taper(X, Y, hip, chest, plump * 0.80, 6.0), circle(X, Y, chest, 5.8), 3), 4)
    P.append((body, FUR, dict(r=8, tones=6)))
    bel = taper(X, Y, (hip[0] + 5.4, hip[1] + 2), (chest[0] + 3.4, chest[1] + 1.0), 3.4, 3.0)
    P.append((np.maximum(bel, body + 0.4), CREAM, dict(r=4, outline=0)))
    P.append((ellipse(X, Y, (hip[0] - 0.6, hip[1] + 1.6), plump * 0.66, plump * 0.60, 20), FUR, dict(r=5, outline=0.35, tones=6)))
    P.append((ellipse(X, Y, (q(feet[0])[0], q(feet[0])[1] - 1.8), 6.2, 2.2), FUR, dict(r=2.4, bias=0.08)))
    P.append((taper(X, Y, (chest[0] + 0.5, chest[1] + 3), q(paws[0]), 3.0, 2.0), FUR, dict(r=2.6, bias=0.05)))
    if holds is not None:
        a, b = q(holds[0]), q(holds[1])
        d = taper(X, Y, a, b, 3.0, 0.7)
        if bitten:
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            d = np.maximum(d, (X - a[0]) * ux + (Y - a[1]) * uy - L * (1 - bitten))
        P.append((d, ["#8a3008", "#ee6c10", "#ffa030", "#ffd880"], dict(r=2.6, bias=0.05)))
    # the head
    HX, HY = turned(X, Y, head, nod)
    h = melt(ellipse(HX, HY, head, 7.2, 6.4), ellipse(HX, HY, (head[0] + 4.8, head[1] + 1.9 + 0.3 * munch), 4.0, 3.3), 2)
    P.append((h, FUR, dict(r=6, tones=6, bias=0.05)))
    P.append((np.maximum(ellipse(HX, HY, (head[0] + 4.6, head[1] + 3.4 + 0.5 * munch), 3.8, 2.5), h + 0.35), CREAM, dict(r=3, outline=0)))
    P.append((ellipse(HX, HY, (head[0] - 0.8, head[1] + 2.6), 2.3, 1.6), ("#e08878", "#f0a890"), dict(outline=0, r=1)))
    P.append((ellipse(HX, HY, (head[0] + 8.3, head[1] + 0.7), 1.2, 0.9), ("#c04858", "#ff9098"), dict(outline=0.3, r=1)))
    if munch:
        P.append((ellipse(HX, HY, (head[0] + 6.6, head[1] + 4.4), 1.4, 0.7 * munch), ("#40141c",) * 2, dict(outline=0)))
    ex, ey = head[0] + 2.0, head[1] - 1.4
    if eye == "shut":
        P.append((np.maximum(np.abs(ellipse(HX, HY, (ex, ey - 0.8), 2.3, 2.0)) - 0.5, ey - 0.3 - HY), ("#1a0c14",) * 2, dict(outline=0)))
    else:
        r = 2.9 if eye == "wide" else 2.35
        e = ellipse(HX, HY, (ex, ey), r * 0.92, r * 1.12)
        P.append((e - 0.7, ("#f6dcb0",) * 2, dict(outline=0)))
        P.append((e, ("#140a14", "#2a1620"), dict(outline=0, r=2)))
        P.append((circle(HX, HY, (ex + 0.65 + gaze[0] * 0.5, ey - 0.9 + gaze[1] * 0.6), 0.85), ("#ffffff",) * 2, dict(outline=0)))
    return figure(P, X, Y, outline=0.75, line_=(0.12, 0.06, 0.09), light=(-0.75, -0.62))


# ================================================================================ the team ==
def crop(X, Y, x0, y0, x1, y1):
    """Slices of a grid that hold a box: fields need not be asked where nothing is."""
    a, b = np.searchsorted(X[0], (x0, x1))
    c, d = np.searchsorted(Y[:, 0], (y0, y1))
    return slice(c, max(d, c + 1)), slice(a, max(b, a + 1))


COATS = {                                                                # back to light
    "rudolph": ("#2e1614", "#6a3420", "#a45c30", "#d49450", "#ffdc98"),
    "bruno": ("#1e1216", "#422822", "#6c4632", "#9c7048", "#dcb880"),
    "flora": ("#301c1c", "#6e4630", "#a87a50", "#d8b07c", "#ffeccc"),
    "gus": ("#22161c", "#4e3630", "#7c5c48", "#ac8a68", "#e8d2a8"),
    "minna": ("#2a1a22", "#5e443e", "#957460", "#c8aa8c", "#f8ead0"),
}


def reindeer(X, Y, at, S=1.0, turn=0.0, ph=0.0, who="rudolph", far=0.0, look=0.0, eye="open", tongue=0, glow=1.0):
    """A reindeer at a gallop, going left. at: the middle of its body. turn: degrees, nose up. ph: where in the stride, 0..1.
    far: how much the night takes of it. look: its head turned up (degrees)."""
    w = crop(X, Y, at[0] - 34 * S, at[1] - 44 * S, at[0] + 26 * S, at[1] + 30 * S)
    X0, Y0 = X[w], Y[w]
    if not X0.size or min(X0.shape) < 2:
        return None
    A, B = turned(X0, Y0, at, turn)
    U, V = -(A - at[0]) / S, (B - at[1]) / S                                # U forward, V down
    coat = [tuple(255 * v for v in lerp(rgb8(c), rgb8("#1a2456"), far)) for c in COATS[who]]
    pale = [tuple(255 * v for v in lerp(rgb8(c), rgb8("#1a2456"), far)) for c in ("#6c5c6c", "#b8a498", "#ece0cc", "#fffaf0")]
    horn = [tuple(255 * v for v in lerp(rgb8(c), rgb8("#1a2456"), far)) for c in ("#4a2c20", "#9c7044", "#e0bc80", "#fff0c8")]
    hoof = ("#0c080e", "#2a1e26", "#5e4a50")
    red = [tuple(255 * v for v in lerp(rgb8(c), rgb8("#1a2456"), far)) for c in ("#5a0a18", "#b81824", "#f4503c")]
    gold = ("#7a4208", "#e8a020", "#fff0a0")
    P = []
    f = lambda d, cols, **o: P.append((d * S, cols, dict(dict(r=5 * S, light=(-0.25, -1.0)), **o)))  # noqa: E731
    a = TAU * ph

    def leg(hx, hy, front, q, dim, big):
        sw = math.sin(a + q)
        lift = max(0.0, math.cos(a + q))
        if front:
            th = 12 + 46 * sw
            kn = th - (18 + 88 * lift)
        else:
            th = -8 + 40 * sw
            kn = th - (30 + 46 * lift)
        th, kn = math.radians(th), math.radians(kn)
        k = (hx + 8.2 * math.sin(th), hy + 8.2 * math.cos(th))
        e = (k[0] + 8.0 * math.sin(kn), k[1] + 8.0 * math.cos(kn))
        g = (e[0] + 2.4 * math.sin(kn + 0.35), e[1] + 2.4 * math.cos(kn + 0.35))
        f(melt(taper(U, V, (hx, hy), k, big, 1.9), taper(U, V, k, e, 1.75, 1.35), 1.0), coat, r=2.6 * S, bias=-dim)
        f(taper(U, V, e, g, 1.5, 1.9), hoof, r=1.8 * S, outline=0.5)
    leg(6.5, 2.0, True, 0.9, 0.24, 3.2)
    leg(-9.0, 0.5, False, 3.9, 0.24, 4.0)
    # the far antler
    ha = 0
    hx, hy = 15.5, -14.5
    q = math.radians(look)
    rot = lambda u, v: (hx + (u - hx) * math.cos(q) - (v - hy) * -math.sin(q), hy + (v - hy) * math.cos(q) - (u - hx) * math.sin(q))  # noqa: E731

    def antler(dx, bias, k):
        b = [rot(*p) for p in ((13.6 + dx, -18.0), (11.0 + dx, -23.0), (8.2 + dx, -27.5 * k - 1), (9.8 + dx, -34.0 * k))]
        d = union(*[taper(U, V, b[i], b[i + 1], 1.25 - 0.22 * i, 1.05 - 0.25 * i) for i in range(3)])
        for (u0, v0), (u1, v1) in (((11.6, -22.0), (15.8, -26.0)), ((8.6, -27.0 * k - 1), (4.6, -30.5 * k)), ((9.0, -30.0 * k - 1), (13.0, -32.4 * k))):
            d = np.minimum(d, taper(U, V, rot(u0 + dx, v0), rot(u1 + dx, v1), 0.95, 0.45))
        f(d, horn, r=1.2 * S, bias=bias, outline=0.55)
    k = {"rudolph": 0.86, "bruno": 1.06, "flora": 0.92, "gus": 1.0, "minna": 0.95}[who]
    antler(2.8, -0.30, k)
    # tail, body
    f(melt(ellipse(U, V, (-13.5, -4.5), 3.4, 1.9, -30), circle(U, V, (-12, -3), 1.8), 1), pale, r=2 * S)
    body = poly(U, V, curve([(9.5, -5.0), (11.6, 0.0), (8.6, 5.6), (2, 5.8), (-5, 3.6), (-10, 4.6), (-13.2, 0.4), (-11.4, -5.0), (-4.5, -5.4), (3, -5.2)], 5, True))
    neck = taper(U, V, (7.5, -1.5), rot(14.4, -12.6), 5.6, 3.5)
    trunk = melt(body, neck, 3)
    f(trunk, coat, r=7 * S, bias=0.02)
    f(np.maximum(ellipse(U, V, (1, 5.2), 11, 2.6), trunk + 0.4), pale, outline=0, r=3 * S, bias=-0.25)
    ruff = ellipse(U, V, (11.0, -3.4), 3.8, 6.6, 28) + (noise(U, V, 1.7, 3) - 0.5) * 1.6
    f(np.maximum(ruff, trunk - 0.5), pale, r=4 * S, outline=0)
    leg(8.0, 3.0, True, 0.0, 0.0, 3.6)
    leg(-9.6, 0.6, False, 3.1, 0.0, 4.6)
    # the harness: a red girth and collar, gold bells
    g = np.maximum(np.abs(U - 1.5 - 0.3 * V) - 1.3, trunk)
    f(g, red, tone=np.clip(0.72 - V / 14, 0, 1), outline=0.25)
    c0, c1 = (6.0, -8.6), (11.6, 2.2)
    f(np.maximum(seg(U, V, c0, c1) - 1.5, trunk - 0.4), red, tone=np.clip(0.55 - V / 16, 0, 1), outline=0.3)
    for i in range(3):
        z = 0.30 + 0.34 * i
        f(circle(U, V, (c0[0] + (c1[0] - c0[0]) * z + 0.7, c0[1] + (c1[1] - c0[1]) * z + 0.5), 1.35), gold, r=1.4 * S, outline=0.35)
    # the head
    ear = melt(taper(U, V, rot(12.8, -16.6), rot(7.6, -18.0 + 1.5 * math.sin(a)), 1.6, 0.6), circle(U, V, rot(10.4, -17.4), 1.7), 1)
    head = melt(ellipse(U, V, rot(15.6, -14.6), 4.7, 4.3), taper(U, V, rot(17, -13.8), rot(22.4, -11.0), 3.3, 2.7), 1.5)
    f(head, coat, r=4.2 * S, bias=0.10)
    f(np.maximum(ellipse(U, V, rot(22.0, -10.2), 3.6, 2.5, 0), head + 0.3), pale, r=3 * S, outline=0)
    f(ear, coat, r=1.8 * S, bias=0.05, outline=0.5)
    antler(0.0, 0.08, k)
    m0, m1 = rot(19.6, -8.9), rot(23.6, -8.7)
    f(np.maximum(taper(U, V, m0, m1, 0.45, 0.45), 0 * U), (INK_, INK_, INK_), outline=0)
    if tongue:
        f(ellipse(U, V, rot(21.0, -7.4 + 0.5 * math.sin(a * 2)), 1.7, 2.0), ("#a82840", "#ff7a88", "#ffb0b0"), r=1.5 * S, outline=0.35)
    e = rot(17.0, -15.6)
    if eye == "shut":
        f(np.maximum(np.abs(circle(U, V, (e[0], e[1] - 0.7), 1.6)) - 0.45, e[1] - 0.6 - V), (INK_, INK_, INK_), outline=0)
    else:
        big = 1.18 if eye == "wide" else 1.0
        f(ellipse(U, V, e, 1.9 * big, 2.35 * big), ("#fff6e4",) * 2, outline=0.35)
        f(ellipse(U, V, (e[0] + 0.55, e[1] + (0.2 if eye != "up" else -0.7)), 1.15, 1.6), ("#0c0610",) * 2, outline=0)
        if eye == "calm":
            f(np.maximum(ellipse(U, V, e, 2.2, 2.6), V - e[1] + 0.5), coat, outline=0, bias=0.1)
        if who in ("flora", "minna"):
            f(taper(U, V, (e[0] - 1.6, e[1] - 1.8), (e[0] - 3.2, e[1] - 3.0), 0.55, 0.3), (INK_, INK_, INK_), outline=0)
    n = rot(24.6, -11.8)
    if who == "rudolph":
        d = circle(U, V, n, 2.5)
        t_ = np.clip(1.05 - np.hypot(U - n[0] - 0.5, V - n[1] + 0.8) / 3.4, 0, 1)
        f(d, ramp(["#c01020", "#ff2c28", "#ff9070", "#ffffff"], t_), outline=0.35, line=(0.45, 0.02, 0.05))
    else:
        f(ellipse(U, V, n, 1.7, 1.4), ("#0e080e", "#2c1c22", "#8a7078"), r=1.4 * S, outline=0.3)
    if who == "minna":                                                       # she wears a flower
        for i in range(5):
            f(circle(U, V, (rot(12.6, -18.8)[0] + 1.5 * math.cos(i * TAU / 5), rot(12.6, -18.8)[1] + 1.5 * math.sin(i * TAU / 5)), 0.95), ("#c02840", "#ff6a70"), outline=0, r=1 * S)
        f(circle(U, V, rot(12.6, -18.8), 0.8), ("#ffd040",) * 2, outline=0)
    if who == "bruno":                                                       # he feels the cold
        d = np.maximum(np.abs((V + 8.6) + (U - 11.4) * 0.72) - 2.2, neck - 0.6)
        f(d, ("#0c3a34", "#1c8060", "#80e0a0"), tone=0.55 + 0.25 * np.sin((U - V) * 1.9), outline=0.4)
    if who == "gus":
        f(np.maximum(ellipse(U, V, rot(14.4, -19.4), 4.6, 2.6, 0), 0 * U - 9), ("#1c2c7a", "#4460c8", "#a0c0ff"), r=2.4 * S, outline=0.4)
        f(circle(U, V, rot(13.4, -22.2), 1.7), WHITE[2:], r=1.6 * S, outline=0.35)
    rgb, al = figure(P, X0, Y0, outline=max(0.45, 0.8 * min(1, S)), line_=INK)
    # the moon runs along every back
    gy, gx = np.gradient(np.minimum(trunk, head) * S, 0.6, 0.5)
    rim = np.clip(1 - np.abs(np.minimum(trunk, head) * S + 0.7) / 0.9, 0, 1) * np.clip(-gy * 1.2 - 0.25, 0, 1)
    rgb = lerp(rgb, rgb8("#fff0d0"), rim * 0.62 * (1 - 0.6 * far))
    return w, rgb, al


INK_ = "#160c1c"


def scroll(c, r0, r1, a0, a1, n=22):
    """A spiral: from radius r0 at angle a0 to r1 at a1 (degrees)."""
    return [(c[0] + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def sleigh(X, Y, at, S=1.0, turn=0.0, santa="fly0", fall=None):
    """His sleigh, going left; `at` is the middle of its floor. santa: a pose of the show's own Santa (cast.py), who sits in it to the
    belt. Behind him the sack and who looks out of it; before him the near side, red and gold."""
    w = crop(X, Y, at[0] - 58 * S, at[1] - 84 * S, at[0] + 74 * S, at[1] + 18 * S)
    X0, Y0 = X[w], Y[w]
    if not X0.size or min(X0.shape) < 2:
        return None
    A, B = turned(X0, Y0, at, turn)
    U, V = (A - at[0]) / S, (B - at[1]) / S                                 # U to the right, V down
    P = []
    f = lambda d, cols, **o: P.append((d * S, cols, dict(dict(r=5 * S, light=(-0.35, -0.95)), **o)))  # noqa: E731
    RED = ("#3c0614", "#7c0e1c", "#bc1c24", "#ea4030", "#ff9a6c")
    GOLD = ("#6a3a08", "#c07c18", "#ffcc48", "#fff6bc")
    ol = max(0.45, 0.8 * min(1, S))
    # the sack, full: a sugar cane, a bear, a drum, a doll's house for all we know
    cane = along(U, V, [(36.0, -34)] + [(40.0 + 3.6 * math.cos(math.radians(q)), -47.0 + 3.8 * math.sin(math.radians(q))) for q in range(-180, 20, 20)])
    f(cane[0] - 1.7, np.where((np.floor((cane[1] + 0.8 * cane[2]) / 2.6) % 2 == 0)[..., None], ramp(["#a01420", "#ff4a44", "#ff9a88"], 0.55 - cane[2] / 4), ramp(["#a8a0b8", "#fff8f0", "#ffffff"], 0.55 - cane[2] / 4)), outline=0.6)
    tx, ty = 36.5, -51.0
    bear = ("#3c2018", "#80502c", "#bc8448", "#ecc080", "#fff0c8")
    f(union(circle(U, V, (tx - 4.2, ty - 4.4), 2.5), circle(U, V, (tx + 4.2, ty - 4.4), 2.5)), bear, r=2 * S)
    f(union(circle(U, V, (tx - 4.1, ty - 4.2), 1.2), circle(U, V, (tx + 4.1, ty - 4.2), 1.2)), ("#b06850", "#f0b090"), r=1 * S, outline=0)
    f(circle(U, V, (tx, ty), 5.7), bear, r=4.5 * S)
    f(ellipse(U, V, (tx - 0.8, ty + 2.0), 2.7, 2.1), ("#c89868", "#ffe8c0", "#fff8e4"), r=2 * S, outline=0)
    f(union(circle(U, V, (tx - 2.6, ty - 0.8), 0.8), circle(U, V, (tx + 1.6, ty - 0.8), 0.8), ellipse(U, V, (tx - 0.9, ty + 1.1), 1.0, 0.7)), (INK_,) * 2, outline=0)
    f(poly(U, V, [(tx - 3.4, ty + 6.0), (tx, ty + 4.4), (tx + 3.4, ty + 6.0), (tx + 3.0, ty + 8.0), (tx, ty + 6.6), (tx - 3.0, ty + 8.0)]), ("#0c3a5c", "#2c80c8", "#90d0ff"), r=1.4 * S, outline=0.4)
    q = poly(U, V, curve([(14, -10), (13, -24), (17, -34), (24, -37.5), (34, -37.5), (40.5, -31), (43, -21), (39, -8)], 6, True))
    folds = 0.13 * np.sin((U - 28) * 0.66 + (V + 36) * 0.012 * (U - 28)) * smooth(-38, -26, V) + 0.05 * (noise(U, V, (2.2, 2.2), 7) - 0.5)
    f(q, ("#2c1a1c", "#5c3a2a", "#96683c", "#cc9c5c", "#f4d294"), tone=np.clip(relief(q * S, 9 * S, (-0.35, -0.95)) + folds, 0, 1))
    f(np.maximum(np.abs(V + 34.0 - 0.018 * (U - 29) ** 2) - 1.0, q + 0.5), GOLD, r=1 * S, outline=0.3)
    f(poly(U, V, [(32, -23), (37.4, -24), (38.0, -18.4), (32.6, -17.4)]), ("#8a1828", "#e04040", "#ff9078"), r=2 * S, outline=0.4)                         # a patch, sewn on
    f(np.maximum(np.abs(poly(U, V, [(32, -23), (37.4, -24), (38.0, -18.4), (32.6, -17.4)]) + 0.9) - 0.25, (np.floor(U + V) % 2) * 9.0 - 1), ("#ffe8d0",) * 2, outline=0)
    # the far side of the sleigh
    f(poly(U, V, curve([(-20, -8), (-17, -15), (4, -14), (22, -20), (24, -8)], 5, True)), ("#2c0610", "#5a0c1a"), r=5 * S)
    c, a = figure(P, X0, Y0, outline=ol, line_=INK)
    q = math.radians(turn)
    bx, by = 3.0 * S, -13.0 * S
    c, a = over((c, a), cast.outdoors(X0, Y0, santa, (at[0] + bx * math.cos(q) - by * math.sin(q), at[1] + bx * math.sin(q) + by * math.cos(q)), 0.56 * S))
    P.clear()
    # the near side: a long red curve, gold on its lip
    side = [(-27.5, -20), (-24.0, -15), (-20.5, -9.4), (-12, -7.6), (0, -9.0), (12, -13.0), (20, -20.0), (25.5, -29.5), (31.0, -28.5), (30.5, -18), (27.5, -5), (22, 2.6), (4, 4.6), (-14, 3.6), (-24, -2.0), (-28.5, -10)]
    hull = poly(U, V, curve(side, 5, True))
    f(hull, RED, r=8 * S, bias=0.02)
    f(np.abs(hull + 3.6) - 0.45, GOLD[1:], outline=0, r=1 * S)
    for c_, r0, a0, a1 in (((-13, -2.4), 4.2, 200, 620), ((4, -2.6), 4.6, -20, -440), ((18.6, -7.6), 5.2, 150, 600)):
        f(line_(U, V, scroll(c_, r0, 0.6, a0, a1)) - 0.55, GOLD[1:], outline=0, r=1 * S)
    lip = [(-27.5, -20.5), (-24.0, -15), (-20.5, -9.6), (-12, -7.9), (0, -9.3), (12, -13.3), (20, -20.3), (25.5, -29.8)]
    f(union(line_(U, V, curve(lip, 6)) - 1.35, line_(U, V, scroll((-30.4, -20.4), 3.2, 0.8, 0, -400)) - 1.15, line_(U, V, scroll((28.6, -30.6), 3.2, 0.8, 170, 560)) - 1.15), GOLD, r=1.4 * S, outline=0.5)
    # holly on its flank
    for hx, hy, q_ in ((-5.2, -4.8, 30), (-1.6, -4.8, -30)):
        f(ellipse(U, V, (hx, hy), 2.4, 1.1, q_), ("#0c3a28", "#208050", "#78d890"), r=1.2 * S, outline=0.4)
    f(union(circle(U, V, (-3.4, -4.0), 0.9), circle(U, V, (-2.4, -5.4), 0.9)), ("#ff3830", "#ffc0a8"), r=1 * S, outline=0.3)
    run = curve([(-36.5, -6.0), (-39.5, -2.0), (-38, 5.0), (-31, 9.6), (-20, 10.6), (0, 10.8), (18, 10.4), (29, 7.6), (33.5, 3.6)], 6)
    for a_, b_ in (((-19, 2.0), (-22, 10.0)), ((0, 4.0), (0, 10.4)), ((18, 3.0), (20, 10.0))):
        f(taper(U, V, a_, b_, 1.1, 1.1), GOLD, r=1.2 * S, outline=0.45)
    f(union(line_(U, V, run) - 1.25, circle(U, V, (-35.6, -5.6), 1.9)), GOLD, r=1.4 * S, outline=0.5)
    f(box(U, V, -34.6, -15.8, -30.6, -10.2, 0.8), ("#ff9820", "#ffe070", "#fffce0"), r=3 * S, tone=np.clip(1.15 - np.hypot(U + 32.6, V + 13) / 3.6, 0, 1), outline=0.6)
    f(ellipse(U, V, (-32.6, -16.4), 2.8, 1.2), GOLD, r=1 * S, outline=0.4)
    c, a = over((c, a), figure(P, X0, Y0, outline=ol, line_=INK))
    return w, c, a


def present(f, U, V, at, k=1.0, lid=0.0, open_=False):
    """A blue box with stars on it and a gold ribbon, standing on `at`. f: a painter as sleigh()'s."""
    x, y = at
    bx = box(U, V, x - 5 * k, y - 8.4 * k, x + 5 * k, y, 0.6)
    t = 0.62 - 0.045 * (U - x) / k * 1.0 - 0.03 * (V - y + 4 * k) / k
    c = ramp(("#101c5c", "#2446b4", "#5080f0", "#a8c8ff"), t)
    if k > 0.6:
        for sx, sy in ((-3.4, -6.4), (3.2, -5.4), (-2.9, -2.2), (3.6, -1.9)):
            c = np.where((np.abs(U - x - sx * k) + np.abs(V - y - sy * k) < 0.95 * k)[..., None], rgb8("#d8e8ff"), c)
    f(bx, c, r=3.5)
    f(np.maximum(np.abs(U - x) - 1.25 * k, bx + 0.2), ramp(("#a86a14", "#ffc83c", "#fff2b0"), 0.6 - 0.25 * (U - x) / k), r=1.4, outline=0)
    if open_:
        f(box(U, V, x - 4.4 * k, y - 8.4 * k, x + 4.4 * k, y - 7.0 * k), ("#0c1034", "#1c2860"), outline=0, r=1)
        return
    y1 = y - 8.4 * k - lid
    f(box(U, V, x - 5.9 * k, y1 - 2.3 * k, x + 5.9 * k, y1 + 0.6 * k, 0.6), ("#1c3080", "#4470dc", "#9cc0ff"), r=1.6)
    f(np.maximum(np.abs(U - x) - 1.25 * k, box(U, V, x - 5.9 * k, y1 - 2.3 * k, x + 5.9 * k, y1 + 0.6 * k) + 0.1), ("#a86a14", "#ffc83c", "#fff2b0"), r=1.4, outline=0)
    loops = union(np.abs(ellipse(U, V, (x - 3.0 * k, y1 - 4.2 * k), 2.7 * k, 1.7 * k, 25)) - 0.75 * k, np.abs(ellipse(U, V, (x + 3.0 * k, y1 - 4.2 * k), 2.7 * k, 1.7 * k, -25)) - 0.75 * k)
    f(union(loops, circle(U, V, (x, y1 - 3.0 * k), 1.2 * k), taper(U, V, (x - 0.5 * k, y1 - 2.8 * k), (x - 3.2 * k, y1 - 0.6 * k), 0.8 * k, 0.6 * k), taper(U, V, (x + 0.5 * k, y1 - 2.8 * k), (x + 3.4 * k, y1 - 0.8 * k), 0.8 * k, 0.6 * k)),
      ("#a86a14", "#ffc83c", "#fff2b0"), r=1.0 * k, outline=0.4)


def line_(X, Y, pts):
    return F.line(X, Y, pts)


TEAM = [("rudolph", -139, -20, 0.0), ("bruno", -113, -47, 0.16), ("minna", -97, -11, 0.34), ("gus", -76, -36, 0.50), ("flora", -59, 1, 0.66)]


def team(X, Y, at, S=1.0, beat=0.0, tilt=0.0, spread=1.0, mirror=False, lead=None, **san):
    """The whole turnout. at: the sleigh's floor. beat: 0, 1, 2 ...: the stride, six to one (only legs, ears and tails go with it: what does not
    change costs nothing). tilt: how it climbs. lead: (at, S, tilt) of the reindeer when they are a step ahead."""
    AT, SZ, TL = at, S, tilt
    if mirror:
        X = 2 * at[0] - X[:, ::-1]
        X = np.ascontiguousarray(X)
    out = np.zeros(X.shape + (3,), np.float32)
    al = np.zeros(X.shape, np.float32)

    def put(q):
        if q is None:
            return
        w, c, a = q
        k = a[..., None]
        out[w] = out[w] * (1 - k) + c * k
        al[w] = np.maximum(al[w], a)

    def place(dx, dy, w=(AT, SZ, TL)):
        ct, st = math.cos(math.radians(w[2])), math.sin(math.radians(w[2]))
        dx, dy = dx * w[1] * spread, dy * w[1]
        return w[0][0] + dx * ct - dy * st, w[0][1] + dx * st + dy * ct
    at, S, tilt = lead or (AT, SZ, TL)
    bob = lambda k: 0.0  # noqa: E731  (a line up and a line down for each would be another 20 KB of disk)
    order = [1, 3, 0, 2, 4]
    pos = {}
    for i, (who, dx, dy, ph) in enumerate(TEAM):
        a = TAU * ph
        x, y = place(dx + 1.0 * math.cos(a), dy - 8 + 1.7 * math.sin(a), (at, S, tilt))
        pos[i] = ((x, y + bob((0, 5, 3, 3, 2)[i])), ((beat + (0, 1, 1, 0, 0)[i]) // 2) / 3.0 + ph, tilt + 9 - 0.03 * dx + 5.0 * math.cos(a + 0.6), who)
    hand = place(-28.5, -29.0)                                            # where the reins he holds end
    AT = (AT[0], AT[1] + bob(4))
    hand = (hand[0], hand[1] + bob(4))

    def rein(i, dy0):
        p = pos[i][0]
        q = (p[0] - 7.5 * S, p[1] - 5.0 * S)
        m = ((q[0] + hand[0]) / 2, (q[1] + hand[1]) / 2 + dy0 * S)
        d = F.line(X, Y, curve([hand, m, q], 8)) - 0.42 * max(0.6, S)
        a = aa(d, 0.7) * 0.95
        k = a[..., None]
        out[:] = out * (1 - k) + rgb8("#8a4a28") * k
        np.maximum(al, a, out=al)
    eyes = {"rudolph": dict(eye="wide"), "bruno": dict(tongue=1), "minna": dict(eye="open"), "gus": dict(eye="calm"), "flora": dict(eye="open")}
    for i in order:
        p, ph, tn, who = pos[i]
        if S > 0.35:
            rein(i, 5 if i in (1, 3) else 7)
        put(reindeer(X, Y, p, S * (0.96 if i in (1, 3) else 1.0), tn, ph, who, far=0.16 if i in (1, 3) else 0.0, **eyes[who]))
    put(sleigh(X, Y, AT, SZ, TL, **san))
    if mirror:
        out, al = out[:, ::-1], al[:, ::-1]
    return out, al


def sparkles(X, Y, out, al, pts):
    """pts: (x, y, brightness 0..1): the dust that falls behind the sleigh."""
    for x, y, b in pts:
        if b <= 0.08:
            continue
        x, y = math.floor(x) + 0.5, (math.floor(y / 1.2) + 0.5) * 1.2
        w = crop(X, Y, x - 3.5, y - 4, x + 3.5, y + 4)
        if not X[w].size:
            continue
        dx, dy = np.abs(X[w] - x), np.abs(Y[w] - y) / 1.2
        r = 0.5 + (b > 0.45) + (b > 0.85)
        a = (((dx < 0.5) & (dy < r)) | ((dy < 0.5) & (dx < r))).astype(np.float32)
        c = np.where(((dx < 0.5) & (dy < 0.5))[..., None], rgb8("#ffffff"), rgb8("#ffd868" if b > 0.4 else "#c89048"))
        out[w] = np.where(a[..., None] > 0, c, out[w])
        al[w] = np.maximum(al[w], a)


HERO = (244.0, 152.0)
BEATS = 6


GLIDE_IN = (216, 104)                                                   # how far from his place, at the right, a step at a time. Every step
GLIDE_OUT = (112, 270)                                                  # writes him anew, a small one as many pixels as a large one: these fit video memory


def hero_poses():
    """The whole flight, ONE sequence. Small and far he goes by from the left; then, near, he glides in from the right, ONE picture that
    slides by whole pixels (it costs the disk a few bytes a step), brakes before the moon, and gallops there; a hand up; a parcel; and he
    draws away to the left. Every part begins and ends with pose 1, all legs out: so the loader need never keep more than four
    poses at once, and three hands of Santa are three hands and no more. What rocks him up and down is the camera (`story`), for
    nothing. -> [dict], {name: seq}, {name: when, s}"""
    hang = lambda k, **m: dict(dict(at=HERO, S=1.0, tilt=7.0, beat=(k + 2) % BEATS, dust=k // 2 * 2), **m)  # noqa: E731
    q, fly, mark, now = [None], [], {}, 0

    def go(ms, k):
        fly.append((k, ms))
        nonlocal now
        now += ms

    def new(ms, **k):
        q.append(k)
        go(ms, len(q) - 1)
    q += [hang(k, santa="fly%d" % (k // 3)) for k in range(BEATS)]
    n = 9
    for i in range(n):
        f = i / (n - 1.0)
        new(330, at=(64 + 276 * f, 190 - 112 * f ** 0.8), S=0.15 + 0.07 * f, tilt=16 - 8 * f, beat=i * 2, santa="fly%d" % (i % 2), mirror=True)
    go(1700, 0)
    mark["enter"] = now
    for i, d in enumerate(GLIDE_IN):
        q.append(dict(slide=(1, d, 0)))
        go((240, 280)[i], len(q) - 1)

    def beats(n, ms=160):
        """n times round the gallop, and all legs out."""
        for _ in range(n):
            for k in range(BEATS):
                go(ms, 1 + k)
        go(ms, 1)
    mark["near"] = now
    beats(8)
    mark["hail"] = now
    h = len(q)
    q += [hang(k, santa="hail%d" % k) for k in (0, 1)]
    for _ in range(8):
        go(420, h)
        go(420, h + 1)
    go(300, h)
    beats(7)
    mark["give"] = now
    for ms, m in ((2400, dict(santa="give")), (450, dict(santa="given", fall=8)), (380, dict(santa="given", fall=24)), (300, dict(santa="given", fall=41)), (1000, dict(santa="given")), (1100, dict(santa="flywink"))):
        if m.get("fall") == 8:
            mark["drop"] = now
        new(ms, **hang(0, **m))
    beats(6)
    mark["leave"] = now
    for i, d in enumerate(GLIDE_OUT):
        q.append(dict(slide=(1, -d, 0)))
        go((280, 240)[i], len(q) - 1)
    go(520, 0)
    mark["gone"] = now
    return q, {"fly": fly}, {k: v / 1000.0 for k, v in mark.items()}


def solid(X, q):
    """A figure whose every pixel is its own or the sky's, none mixed: then its picture is the same wherever it has slid to."""
    rgb, a = q
    h, w = a.shape
    d = lambda v: v.reshape((h // 2, 2, w // 2, 2) + v.shape[2:]).mean((1, 3))  # noqa: E731
    m = d(a)
    c = d(rgb * a[..., None]) / np.maximum(m, 1e-3)[..., None]
    up = lambda v: np.repeat(np.repeat(v, 2, 0), 2, 1)  # noqa: E731
    return up(c), up((m > 0.5).astype(np.float32))


def hero(poses):
    rng = np.random.default_rng(4)
    dust = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.5, 1)) for _ in range(13)]

    def fn(X, Y, k):
        p = poses[k]
        if p is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        if "slide" in p:                                                  # (Town.compile lays the picture there)
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        p = dict(p)
        at, S, tilt, beat = p.pop("at"), p.pop("S"), p.pop("tilt"), p.pop("beat")
        lead = p.pop("lead", None)
        n, fall = p.pop("dust", None), p.pop("fall", None)
        out, al = team(X, Y, at, S, beat, tilt, lead=lead, **p)
        dst = []
        if n is not None:                                                # the dust streams back past his runners
            for u, v, z in dust:
                f = (u + n / float(BEATS)) % 1.0
                dst.append((at[0] + 26 + 70 * f, at[1] + 6 + v * (4 + 11 * f) - 6 * f, z * (1 - f) ** 0.8 if (int(u * 40) + n) % 3 else 0.2))
        else:
            for i, (u, v, z) in enumerate(dust[:14]):
                f = i / 14.0
                sgn = -1 if p.get("mirror") else 1
                dst.append((at[0] + sgn * (30 * S + 26 * f), at[1] + v * 3 * (0.3 + S) + (12 if tilt > 5 else -7) * f, z * (1 - f)))
        o2, a2 = np.zeros_like(out), np.zeros_like(al)
        sparkles(X, Y, o2, a2, dst)
        k_ = (a2 * (al < 0.2))[..., None]
        out, al = out * (1 - k_) + o2 * k_, np.maximum(al, k_[..., 0])
        if fall is not None:
            P = []
            f = lambda d, cols, **o: P.append((d, cols, dict(dict(r=5, light=(-0.35, -0.95)), **o)))  # noqa: E731
            present(f, X, Y, (at[0] - 31, at[1] - 7 + fall), 1.0)
            c, a = figure(P, X, Y, outline=0.75, line_=INK)
            a = a * (Y < 199.0 + 2.5 * np.sin(X / 3.0))                   # the cloud below takes it
            out, al = over((out, al), (c, a))
        return solid(X, (out, al)) if S > 0.9 else (out, al)
    return fn


# the far pass, over the mountains: as big as a sparrow
def small_pass():
    """In from the left over the church, and out at the top: the camera goes after it."""
    q = [None]
    n = 8
    for k in range(n):
        f = k / (n - 1.0)
        q.append(dict(at=(-6 + 236 * f, G + 33 - 44 * f ** 1.7), S=0.19, tilt=4 + 14 * f, beat=k * 2))
    return q, {"cross": [(k + 1, 230) for k in range(n)] + [(0, 60)]}


def small(poses):
    rng = np.random.default_rng(9)
    dust = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.6, 1)) for _ in range(8)]

    def fn(X, Y, k):
        p = poses[k]
        z = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        if p is None:
            return z
        out, al = team(X, Y, p["at"], p["S"], p["beat"], tilt=p["tilt"], mirror=True)
        dst = []
        for i, (u, v, b) in enumerate(dust):
            g = (i + 0.3) / len(dust)
            f = (k - 1) / 7.0 - 0.02 - 0.17 * g
            if f > -0.05:
                dst.append((-14 + 236 * f, G + 33 - 44 * max(0, f) ** 1.7 + v * (1 + 3 * g) + 6 * g * g, b * (1 - g) if (i + k) % 3 else 0.12))
        o2, a2 = np.zeros_like(out), np.zeros_like(al)
        sparkles(X, Y, o2, a2, dst)
        return over((out, al), (o2, a2 * (al < 0.2)))
    return fn


# ---------------------------------------------------------------- the snowman's evening --
CARROT = (SX - 15.7, SY - 63.0)                                          # its tip


BOX = 61.36                                                              # when the parcel is down, on the snowman's clock (s)


FLIGHT = 15.0                                                            # from the bells to the first of the sleigh, s
NAMES = []


def evening():
    """The snowman and the hare share a clip, because they share pixels. -> poses [(snowman, hare or None, extra)], seqs."""
    g = G + 233
    sit = lambda x=206, **k: dict(dict(at=(x, g)), **k)  # noqa: E731
    low = lambda x, y=g, **k: dict(dict(at=(x, y), hip=(-2, -7), chest=(7, -10), head=(14, -16), ears=(-62, -48), paws=((13, -1), (15, -1)), squash=0.86), **k)  # noqa: E731
    leap = lambda x, y, **k: dict(dict(at=(x, y), hip=(-6, -11), chest=(6, -16), head=(14, -22), nod=-12, ears=(-86, -70), paws=((18, -11), (16, -8)), feet=((-15, -5), (-18, -8)), tail=(-14, -13), squash=0.80), **k)  # noqa: E731
    tall = lambda x=206, **k: dict(dict(at=(x, g), hip=(0, -9), chest=(3, -22), head=(7, -32), paws=((12, -20), (13, -22)), ears=(-20, 0)), **k)  # noqa: E731

    def hang(dx=0.0, sw=0.0, **k):
        x, y = CARROT[0] + dx, CARROT[1] + 1.0
        return dict(dict(at=(x, y), hip=(-6 + sw, 27), chest=(-4 + sw * 0.5, 14), head=(-8.0 + sw * 0.3, 6), nod=-38, ears=(-104, -88), paws=((1.5, 1.0), (-1.0, 0.6)), feet=((-1 + sw * 1.6, 41), (-7 + sw * 1.5, 40)),
                         tail=(-14 + sw, 27), squash=1.05, plump=8.0, eye="wide", gaze=(0, -1)), **k)
    rump = lambda x=204, **k: dict(dict(at=(x, g), hip=(0, -8), chest=(2, -17), head=(6, -26), paws=((16.5, -16.5), (15, -15)), feet=((12, -1), (14, -2)), ears=(-34, -14)), **k)  # noqa: E731
    bite = lambda b, m, x=204: rump(x, holds=((22.0, -15.0), (12.5, -23.5)), munch=m, bitten=b, eye="shut" if m else "open", nod=6)  # noqa: E731
    R = dict(nose="red", blush=1.0)
    N = dict(nose="none")
    P, names = [], {}

    def add(name, sn, ha=None, fly=None):
        names[name] = len(P)
        P.append((sn, ha, fly))
    add("home", dict())
    add("blink", dict(lid=1.0))
    add("right", dict(gaze=(2.2, 0.4)))
    add("in1", dict(gaze=(-1.6, 2.6)), leap(178, G + 249))
    add("in4", dict(gaze=(-1.6, 2.6)), low(207))
    add("sit", dict(gaze=(-1.8, 2.4)), sit())
    add("sniff", dict(gaze=(-1.8, 2.4)), sit(nod=-26, gaze=(1, -1.6), ears=(-34, -12)))
    add("sniffb", dict(gaze=(-1.8, 2.4), lid=1.0), sit(nod=-26, gaze=(1, -1.6), ears=(-34, -12)))
    add("sly", dict(), sit(gaze=(-1.8, 0.6)))
    add("spring", dict(gaze=(-1.8, 1.4), brow=1.4, mouth="oh"), leap(216, G + 200, nod=-30, hip=(-10, -4), feet=((-17, 7), (-20, 5)), paws=((17, -22), (14, -22)), head=(10, -23), chest=(3, -15), tail=(-18, -6)))
    T = dict(gaze=(-1.8, 2.4), brow=2.0, mouth="oh")
    add("hang1", dict(T, tilt=-8), hang(0, -3))
    add("hang2", dict(T, tilt=-8), hang(0, -3, eye="shut", feet=((3, 40), (-4, 42))))
    add("pop", dict(N, gaze=(0, 1), brow=1.0, mouth="oh"), leap(202, G + 214, nod=14, ears=(-20, -4), hip=(-4, -9), feet=((14, -2), (16, -6)), eye="wide", holds=((26, -17), (17, -27)), paws=((20, -18), (19, -16))))
    add("cross", dict(N, gaze=(0.6, 2.8), mouth="flat", brow=1.0), bite(0, 0))
    add("bite1", dict(N, gaze=(0.6, 2.8), mouth="flat", brow=1.6), bite(0.20, 1))
    M = dict(N, gaze=(-1.8, 2.4), mouth="sad", brow=2.2, lid=0.30)
    add("bite2", M, bite(0.34, 0))
    add("bite3", M, bite(0.34, 1))
    add("bite4", M, bite(0.52, 0))
    add("sigh", dict(M, lid=1.0), bite(0.52, 1))
    K = dict(nod=-34, eye="wide", holds=((22.0, -15.0), (12.5, -23.5)), bitten=0.55)
    add("up1", dict(N, gaze=(-1.4, -1.5), mouth="oh", look=1.0), rump(ears=(-48, -26), gaze=(0, -1), **K))
    add("up2", dict(N, gaze=(0.4, -1.6), mouth="oh", look=1.0), rump(ears=(-48, -26), gaze=(0.6, -1), **K))
    add("up3", dict(N, gaze=(2.2, -1.2), mouth="smile", look=1.0), rump(ears=(-34, -44), gaze=(1.6, -1), **K))
    W = dict(K, ears=(-34, -44), gaze=(1.6, -1))
    add("box", dict(N, gaze=(2.4, 1.6), mouth="oh"), rump(**W))
    add("fly1", dict(N, gaze=(2.4, -0.6), mouth="oh"), rump(**W), (274, G + 158))
    add("fly2", dict(N, gaze=(1.6, 1.0), mouth="oh"), rump(**W), (259, G + 160))
    add("land", dict(nose="red", gaze=(0.5, 2.6), mouth="oh"), rump(**W))
    add("glow1", dict(nose="red", gaze=(0.5, 2.6), mouth="flat"), rump(**W))
    Z = dict(nose="red", shine=1.0, blush=1.0, brow=-0.8, mouth="grin")
    add("glow2", dict(Z), rump(**W))
    add("joy1", dict(Z, lid=1.0, arm=26), rump(**W))
    L = dict(nose="red", shine=0.5, blush=1.0, mouth="smile")
    add("reach", dict(L, gaze=(-1.8, 2.4)), leap(212, G + 203, nod=-30, hip=(-10, -4), feet=((-17, 7), (-20, 5)), paws=((17, -22), (14, -22)), head=(10, -23), chest=(3, -15), tail=(-18, -6)))
    add("flash", dict(Z, gaze=(-1.8, 1.6)), leap(206, G + 212, nod=-8, ears=(-22, 16), eye="wide", paws=((12, -26), (9, -28)), feet=((8, 2), (12, -2)), hip=(-3, -8), chest=(0, -18), head=(3, -28), tail=(-12, -8)))
    add("tumble", dict(Z, lid=1.0), rump(202, ears=(-66, 40), eye="wide"))
    add("laugh", dict(Z, lid=1.0, arm=26), rump(202, ears=(-66, 40), eye="wide"))
    lean = lambda **k: dict(dict(at=(213, g), hip=(0, -8), chest=(6, -16), head=(12, -24), nod=14, ears=(-60, -46), paws=((10, -9), (12, -10))), **k)  # noqa: E731
    add("lean", dict(L, gaze=(-1.8, 2.4)), lean())
    add("hush1", dict(L, lid=1.0), lean(eye="shut"))
    add("hush2", dict(L, lid=1.0, shine=0.0), lean(eye="shut"))
    # the hare goes home, looking back once
    fl = lambda q: dict(q, flip=True)  # noqa: E731
    Q = dict(nose="red", shine=0.5, blush=1.0, mouth="smile")
    add("bye1", dict(Q, gaze=(-1.8, 2.4)), fl(sit(200, ears=(-20, 2))))
    add("bye3", dict(Q, gaze=(-1.8, 2.4), arm=26), fl(leap(166, G + 247)))
    add("alone", dict(Q, gaze=(-1.6, 1.0)))
    add("doze", dict(Q, lid=1.0))
    S = {"idle": [("home", 700)], "blink": [("home", 300), ("blink", 130), ("home", 900), ("right", 1300), ("blink", 120), ("home", 100), ("blink", 120), ("home", 500)],
         # a hare, and a carrot
         "theft": [("home", 200), ("in1", 900), ("in4", 260), ("sit", 1100), ("sniff", 260), ("sniffb", 220), ("sniff", 260), ("sniffb", 200), ("sniff", 900), ("sly", 1500), ("sit", 700), ("in4", 500), ("spring", 100),
                   ("hang1", 260), ("hang2", 230), ("hang1", 230), ("hang2", 200), ("hang1", 160), ("pop", 180), ("bite1", 480), ("cross", 1100), ("bite1", 170), ("cross", 150), ("bite1", 170), ("bite2", 700), ("bite3", 180), ("bite2", 160), ("bite3", 200), ("bite4", 900)],
         "munch": [("bite4", 900)], "chew": [("bite4", 200), ("bite3", 170), ("bite4", 150), ("bite3", 170), ("bite4", 150), ("bite3", 170), ("bite4", 900)], "sigh": [("bite4", 200), ("sigh", 1100), ("bite4", 900)],
         # bells; and what was in the box
         "bells": [("bite4", 200), ("up1", 2200), ("up2", 1200), ("up3", 1400), ("up2", 700)] + [("up3", 9000)] * 5 + [("up3", int(BOX * 1000) - 5700 - 45000), ("box", 2760), ("fly1", 110), ("fly2", 110), ("land", 700), ("glow1", 1100), ("glow2", 1300),
                   ("joy1", 260), ("glow2", 200), ("joy1", 260), ("glow2", 200), ("joy1", 1200), ("glow2", 1500), ("glow1", 1300),
                   # this one stays where it is
                   ("reach", 130), ("flash", 220), ("tumble", 600)] + [("laugh", 190), ("tumble", 190)] * 5 + [("tumble", 1400), ("lean", 1500)],
         "lean": [("lean", 1400)], "purr": [("lean", 300), ("hush1", 1900), ("hush2", 1200), ("hush1", 1900), ("hush2", 1200), ("lean", 700)],
         "bye": [("lean", 500), ("bye1", 1500), ("bye3", 420), ("alone", 1500)], "alone": [("alone", 1200)], "doze": [("alone", 300), ("doze", 6000), ("alone", 500)]}
    NAMES[:] = sorted(names, key=names.get)
    return P, {k: [(names[a], ms) for a, ms in v] for k, v in S.items()}


def folk(poses):
    def fn(X, Y, k):
        sn, ha, fly = poses[k]
        q = snowman(X, Y, **sn)
        if ha:
            ha = dict(ha)
            flip = ha.pop("flip", False)
            ax = ha["at"][0]
            gy = min(G + 234, max(G + 232, ha["at"][1] if ha["at"][1] > G + 230 else 0))
            hgt = max(0.0, G + 233 - ha["at"][1]) if ha["at"][1] > CARROT[1] + 5 else 60
            sh = np.exp(-(np.hypot((X - ax - 2) / 13, (Y - gy) / 2.6)) ** 4) * 0.62 * max(0.0, 1 - hgt / 45)
            q = over((np.broadcast_to(rgb8("#0c1236"), X.shape + (3,)) * 1.0, sh), q)
            h_ = hare(np.ascontiguousarray(2 * ax - X[:, ::-1]), Y, **ha) if flip else hare(X, Y, **ha)
            q = over(q, (h_[0][:, ::-1], h_[1][:, ::-1]) if flip else h_)
        if fly:
            d = circle(X, Y, fly, 3.5)
            t = np.clip(1.0 - np.hypot(X - fly[0] + 1.0, Y - fly[1] + 1.0) / 4.6, 0, 1)
            q = over(q, figure([(d, ramp(["#7a0a1c", "#d81c28", "#ff4a3c", "#ffc0a0", "#ffffff"], t + 0.15))], X, Y, line_=(0.3, 0.02, 0.06)))
            a, b = np.zeros_like(q[0]), np.zeros_like(q[1])
            sparkles(X, Y, a, b, [(fly[0] + 7, fly[1] + 3, 1.0), (fly[0] + 12, fly[1] + 9, 0.6), (fly[0] + 5, fly[1] - 5, 0.5)])
            q = over(q, (a, b))
        return q
    return fn


# ------------------------------------------------------------------------- the parcel --
LAND = (295.0, G + 233)


def parcel_poses():
    q = [None]
    n = 27
    y0, y1 = 228.0, LAND[1]
    for k in range(n):
        f = 0.62 * (k + 1) / n + 0.38 * ((k + 1) / n) ** 2
        x = LAND[0] - 82 * max(0.0, 1 - (k + 1) / 9.0) ** 1.6
        q.append(dict(size=(0.36, 0.50, 0.74, 1.0)[(k > 12) + (k > 17) + (k > 21)], at=(float(math.floor(x)) + 0.0, float(math.floor((y0 + (y1 - y0) * f) / 1.2) * 1.2)), sway=0, chute=min(1.0, 0.6 + k * 0.4)))
    a = len(q)
    q += [dict(at=LAND, flop=1), dict(at=LAND, flop=2), dict(at=LAND, flop=3), dict(at=LAND, flop=3, shake=1), dict(at=LAND, flop=3, lid=7), dict(at=LAND, flop=3, lid=14, nose=(294, G + 212)),
          dict(at=LAND, flop=3, open_=True, nose=(288, G + 180)), dict(at=LAND, flop=3, open_=True)]
    fall = [(k + 1, 322) for k in range(n)] + [(a, 90), (a + 1, 110), (a + 2, 1300)]
    box_ = [(a + 3, 70), (a + 2, 70)] * 2 + [(a + 2, 300)] + [(a + 3, 60), (a + 2, 60)] * 3 + [(a + 4, 90), (a + 5, 110), (a + 6, 110)]
    return q, {"fall": fall + box_ + [(a + 7, 300)], "done": [(a + 7, 3000)]}


def same_size(q, y0, y1):
    """{pose: (the first of its size that is whole between the heights y0 and y1, right, down)}: one picture a size, on whole pixels."""
    o, first = {}, {}
    for k, p in enumerate(q):
        if p and "size" in p and p["chute"] >= 1 and p["at"][1] <= y1 and p["at"][1] - 36 * p["size"] >= y0:
            first.setdefault(p["size"], k)
    for k, p in enumerate(q):
        if p and "size" in p and p["chute"] >= 1 and first.get(p["size"], k) != k and p["at"][1] + 2 >= y0 and p["at"][1] - 36 * p["size"] <= y1:
            b = first[p["size"]]
            o[k] = (b, int(round(p["at"][0] - q[b]["at"][0])), int(round((p["at"][1] - q[b]["at"][1]) / 1.2)))
    return o


def parcel(poses):
    CHUTE = ("#7c1020", "#cc2430", "#ff6a58"), ("#8890c0", "#dce4f8", "#ffffff")

    def fn(X, Y, k):
        p = poses[k]
        if p is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        P = []
        f = lambda d, cols, **o: P.append((d, cols, dict(dict(r=5, light=(0.3, -0.95)), **o)))  # noqa: E731
        x, y = p["at"]
        x += p.get("shake", 0)
        A, B = X, Y
        if "flop" not in p:
            z = p["size"]
            o, sw = p["chute"] * z, p["sway"] * (z > 0.6)
            r, h = 11.5 * o + 1, 9.0 * o + 2
            top = y - 24 * z
            for u in (-0.94, -0.48, 0.0, 0.48, 0.94) if z > 0.55 else (-0.92, 0.92):
                f(seg(A, B, (x + u * r, top + 0.6 * z), (x + sw + u * 1.6 * z, y - 12.5 * z)) - (0.32 if z < 0.7 else 0.26), ("#c8d0ec",) * 2, outline=0)
            q = (A - x) / r
            hem = top + 1.5 * z * (1 - np.abs(np.cos(q * math.pi * 2.5)))
            d = np.maximum(ellipse(A, B, (x, top), r, h), B - hem)
            up = np.clip((top - B) / h, 0, 1)
            gore = q / np.maximum(np.sqrt(np.clip(1 - up * up, 0.02, 1)), 0.15)      # the panels run together at the crown
            pan = np.floor(gore * 2.5 + 0.5)
            fr = np.abs(gore * 2.5 + 0.5 - pan - 0.5) * 2
            tone = np.clip(0.60 + 0.34 * q * (A > x) + 0.10 * q - 0.26 * fr ** 3 + 0.16 * np.exp(-((up - 0.62) / 0.2) ** 2) * (q > 0) - 0.10 * (up < 0.12), 0, 1)
            c = np.where((pan % 2 == 0)[..., None], ramp(CHUTE[0], tone), ramp(CHUTE[1], tone))
            f(d, c, outline=0.35 + 0.35 * z)
            if z > 0.5:
                f(circle(A, B, (x, top - h), 0.9 * z), ("#a86a14", "#ffd860"), outline=0.3)
            present(f, A, B, (x + sw, y), z)
        else:
            k_ = p["flop"]
            s_ = np.exp(-(np.hypot((X - x - 2) / 14, (Y - y + 0.5) / 2.6)) ** 4) * 0.6
            present(f, A, B, (x, y), 1.0, lid=p.get("lid", 0), open_=p.get("open_", False))
            # the silk comes down beside it and lies
            pts = {1: [(4, -28), (-9, -26), (-12, -17), (-6, -19), (2, -18), (10, -14), (15, -19)], 2: [(8, -18), (-3, -17), (0, -10), (8, -4), (15, 0), (20, -5), (15, -13)],
                   3: [(8, -6), (6, 0), (12, 1.6), (20, 1.2), (22, -3), (17, -7), (12, -5)]}[k_]
            d = poly(X, Y, curve([(x + a, y + b) for a, b in pts], 5, True))
            c = np.where((np.floor((X - x + 0.6 * (Y - y)) / 4.0) % 2 == 0)[..., None], ramp(CHUTE[0], relief(d, 4) + 0.05), ramp(CHUTE[1], relief(d, 4) + 0.05))
            f(d, c)
            if "nose" in p:
                f(circle(X, Y, p["nose"], 3.5), ("#a01020", "#ff3a30", "#ffc0a0", "#ffffff"), r=4, light=(-0.5, -0.8))
            r = figure(P, X, Y, outline=0.75, line_=INK)
            q = over((np.broadcast_to(rgb8("#0c1236"), X.shape + (3,)) * 1.0, s_), r)
            if "nose" in p or p.get("open_") or p.get("lid"):
                a, b = np.zeros_like(q[0]), np.zeros_like(q[1])
                nx, ny = p.get("nose", (x, y - 14))
                sparkles(X, Y, a, b, [(nx + 5, ny + 8, 1.0), (nx - 4, ny + 14, 0.6), (nx + 2, ny + 20, 0.6), (nx + 9, ny - 2, 0.5)] if "nose" in p or p.get("lid") else [])
                q = over(q, (a, b))
            return q
        return figure(P, X, Y, outline=0.75, line_=INK)
    return fn


# ------------------------------------------------------------------------------- people --
RED_ = ("#4a0818", "#a01828", "#dc3c34", "#ff8c68")
NAVY = ("#0e1238", "#24347c", "#4c68c0", "#94b4f0")
GRN_ = ("#0a2a24", "#1c6448", "#3ca070", "#94dca0")
PLUM = ("#200a38", "#54287c", "#8c58b8", "#d0a0f0")
RUST = ("#3c140c", "#94401c", "#d87830", "#ffc070")
TAN_ = ("#2c1a14", "#6c4428", "#ac7c48", "#ecc48c")
GREY = ("#1c1c30", "#484c68", "#808aa8", "#c4d0e4")
SKINS = ("#a85444", "#e8a07c", "#ffd4b0")


def person(X, Y, at, S=1.0, sg=1, view="side", coat=RED_, hem=-4.0, hat="knit", hatc=GRN_, scarf=("#c89020", "#ffe080"), step=0.0, hand1=None, hand2=None, look=0.0, mouth=None, hair="#6a3a20", beard=None, trous=("#12122a", "#34345c"),
           eyes="open", lean=0.0, bend=0.0, sit=None, scarfy=0.0, shadow=0.5, boots=("#140c10", "#4c342c"), before=None, after=None, light=(-0.55, -0.75)):
    """One of the town. at: the ground between the feet; S 1 = twenty units tall. sg 1 looks right. view: side, front, back.
    step -1..1: the stride. hand1 the near hand, hand2 the far one (local units, up is minus). look: head turned up, degrees.
    before, after: painters of what is held, fn(f, U, V, P-of-near-hand)."""
    U, V = (X - at[0]) / S * sg, (Y - at[1]) / S
    P = []
    f = lambda d, cols, **o: P.append((d * S, cols, dict(dict(r=2.6 * S, light=(light[0] * sg, light[1]), outline=0.62), **o)))  # noqa: E731
    hip = (-lean * 0.2, -8.4) if sit is None else (0, -sit)
    neck = (lean, hip[1] - 6.6)
    head = (neck[0] + lean * 0.35 + bend, neck[1] - 3.3)
    side_ = view == "side"
    w0 = 3.1 if side_ else 3.7
    hand2 = hand2 or ((neck[0] + 1.6, hip[1] + 0.6) if side_ else (3.9, hip[1] + 0.4))
    hand1 = hand1 or ((neck[0] - 0.6, hip[1] + 0.8) if side_ else (-3.9, hip[1] + 0.4))
    # legs
    feet = ((hip[0] + 3.4 * step, -0.4), (hip[0] - 3.4 * step, -0.4 - 1.5 * abs(step) * (step > 0))) if side_ else ((-1.6, -0.3), (1.6, -0.3 - 0.8 * abs(step)))
    if sit is not None:
        feet = ((5.6, -0.8), (4.8, 0.2))
    for k, a in enumerate(feet[::-1]):
        kn = ((hip[0] + a[0]) / 2 + (0.8 if side_ else 0), (hip[1] + a[1]) / 2)
        f(union(taper(U, V, hip if side_ else (a[0], hip[1]), kn, 1.7, 1.4), taper(U, V, kn, a, 1.4, 1.2)), trous, bias=-0.1 * (k == 0))
        f(melt(circle(U, V, (a[0], a[1] - 0.4), 1.25), ellipse(U, V, (a[0] + (1.2 if side_ else 0), a[1] + 0.0), 1.7, 0.95), 0.6), boots, r=1.2 * S)
    sho = (neck[0], neck[1] + 1.3)

    def arm(h, b, o):
        el = ((sho[0] + o + h[0]) / 2 - (0.9 if side_ else np.sign(h[0]) * -0.7), (sho[1] + h[1]) / 2 + 0.9)
        f(union(taper(U, V, (sho[0] + o, sho[1]), el, 1.75, 1.5), taper(U, V, el, h, 1.5, 1.2)), coat, bias=b, r=1.8 * S)
        f(circle(U, V, h, 1.25), scarf if view != "back" else hatc, r=1.1 * S, outline=0.4)
    if view != "back" or hand2[1] < -11:
        arm(hand2, -0.16, 0.4 if side_ else 2.6)
    if before:
        before(f, U, V, hand1, hand2)
    # the coat: shoulders, waist, a skirt that swings
    h = hem
    body = poly(U, V, curve([(neck[0] - 2.1, neck[1] + 0.2), (neck[0] + 2.1, neck[1] + 0.2), (hip[0] + w0 * 0.86, hip[1] - 1.5), (hip[0] + w0 + 0.9 + 0.5 * step, h if sit is None else -0.8), (hip[0] - w0 - 0.9 + 0.5 * step, h if sit is None else -0.8), (hip[0] - w0 * 0.86, hip[1] - 1.5)], 5, True))
    f(body, coat, r=3.2 * S)
    f(np.maximum(np.abs(V - hip[1] - 0.2) - 0.55, body + 0.2), boots, outline=0)                               # belt
    if view != "back":
        f(np.maximum(np.abs(U - neck[0] - (1.0 if side_ else 0) - 0.06 * (V - neck[1])) - 0.28, np.maximum(body + 0.3, neck[1] + 1.5 - V)), (coat[0],) * 2, outline=0)
    f(np.maximum(np.abs(V - (h if sit is None else -0.8) + 0.9) - 0.7, body), WHITE[2:5] if hat in ("hood", "bonnet") else (coat[1], coat[3]), outline=0)
    # the head
    HU, HV = turned(U, V, head, -look if side_ else 0)
    hy = -0.9 * look / 30.0 if not side_ else 0.0                          # seen from front or back, a head thrown back shows by its hat
    f(circle(HU, HV, head, 3.0), SKINS if view != "back" else (hair, hair, "#c08a58"), r=2.8 * S, bias=0.06)
    if view == "side":
        f(ellipse(HU, HV, (head[0] + 2.9, head[1] + 0.5), 0.9, 0.7), SKINS, r=0.8 * S, outline=0.35)
        f(union(ellipse(HU, HV, (head[0] - 1.9, head[1] + 0.4), 1.5, 2.3), ellipse(HU, HV, (head[0] - 0.6, head[1] - 1.8), 2.6, 1.2)), (hair, hair, "#d8a070"), r=1.2 * S, outline=0)
        ex = ((head[0] + 1.55, head[1] - 0.25),)
        f(circle(HU, HV, (head[0] + 0.8, head[1] + 1.1), 0.85), ("#f07868",) * 2, outline=0)
    elif view == "front":
        for sx in (-1.3, 1.3):
            f(circle(HU, HV, (head[0] + sx * 1.35, head[1] + 1.0 + hy), 0.8), ("#f07868",) * 2, outline=0)
        ex = ((head[0] - 1.15, head[1] - 0.2 + hy), (head[0] + 1.15, head[1] - 0.2 + hy))
    else:
        ex = ()
    for e in ex:
        if eyes == "shut":
            f(taper(HU, HV, (e[0] - 0.6, e[1] + 0.1), (e[0] + 0.6, e[1] + 0.1), 0.28, 0.28), (INK_,) * 2, outline=0)
        else:
            f(ellipse(HU, HV, e, 0.5, 0.7), (INK_,) * 2, outline=0)
    if beard and view != "back":
        f(np.maximum(ellipse(HU, HV, (head[0] + (0.9 if side_ else 0), head[1] + 2.1), 2.5, 2.3), head[1] + 0.7 - HV), beard, r=1.8 * S, outline=0.4)
    if mouth and view != "back":
        m = (head[0] + (1.9 if side_ else 0), head[1] + 1.55 + hy)
        f(ellipse(HU, HV, m, 0.6 if mouth == "o" else 0.8, 0.7 if mouth == "o" else 0.3), ("#5a1018", "#8a2028"), outline=0)
    # scarf
    f(taper(U, V, (neck[0] - 1.9, neck[1] + 0.2), (neck[0] + 1.9, neck[1] + 0.2), 1.05, 1.05), scarf, r=1.0 * S, outline=0.45)
    if side_:
        c = curve([(neck[0] - 1.6, neck[1] + 0.3), (neck[0] - 4.2, neck[1] + 0.8 - scarfy), (neck[0] - 7.0, neck[1] + 1.0 + scarfy)], 4) if scarfy else curve([(neck[0] - 1.5, neck[1] + 0.4), (neck[0] - 2.5, neck[1] + 2.6), (neck[0] - 2.7, neck[1] + 4.8)], 4)
        f(F.line(U, V, c) - 0.95, scarf, r=0.9 * S, outline=0.45)
    # hat
    hx, hh = head[0], head[1] - 1.35 + (hy * 0.9 if view != "back" else -hy)
    if hat == "knit":
        cap = np.maximum(ellipse(HU, HV, (hx - (0.3 if side_ else 0), hh - 0.3), 3.4, 3.5), HV - hh + 0.4)
        f(cap, hatc, r=2.4 * S)
        f(taper(HU, HV, (hx - 2.9, hh - 0.5), (hx + 2.7, hh - 0.5), 0.85, 0.85), WHITE[2:], r=0.8 * S, outline=0.4)
        f(circle(HU, HV, (hx - 0.4, hh - 4.2), 1.25), WHITE[2:], r=1.1 * S, outline=0.4)
    elif hat == "top":
        f(box(HU, HV, hx - 2.3, hh - 6.4, hx + 2.3, hh - 0.8, 0.4), hatc, r=2.2 * S)
        f(box(HU, HV, hx - 2.3, hh - 2.4, hx + 2.3, hh - 1.4, 0.1), scarf, r=1 * S, outline=0)
        f(ellipse(HU, HV, (hx, hh - 0.7), 3.9, 0.85), hatc, r=0.8 * S)
        f(ellipse(HU, HV, (hx, hh - 6.5), 2.2, 0.6), WHITE[2:], r=0.6 * S, outline=0)
    elif hat == "flat":
        f(melt(np.maximum(ellipse(HU, HV, (hx - 0.4, hh - 0.6), 3.7, 2.3), HV - hh - 0.1), taper(HU, HV, (hx + 1.0, hh - 0.2), (hx + 4.2, hh + 0.1), 0.7, 0.45), 0.6), hatc, r=1.8 * S)
    elif hat in ("bonnet", "hood"):
        f(cut(ellipse(HU, HV, (hx - (0.9 if side_ else 0), hh + 0.4), 3.9, 4.0), circle(HU, HV, (hx + (1.6 if side_ else 0), hh + 1.3), 2.5 if view != "back" else 0.0) if view != "back" else np.full(HU.shape, 9.0)), hatc, r=2.8 * S)
        if view == "side":
            f(np.maximum(np.abs(circle(HU, HV, (hx + 1.6, hh + 1.3), 2.8)) - 0.55, HU - hx - 1.6), WHITE[2:], r=0.6 * S, outline=0.3)
        elif view == "front":
            f(np.abs(circle(HU, HV, (hx, hh + 1.2), 2.9)) - 0.55, WHITE[2:], r=0.6 * S, outline=0.3)
    arm(hand1, 0.08, -0.4 if side_ else -2.6)
    if after:
        after(f, U, V, hand1, hand2)
    q = figure(P, X, Y, line_=INK)
    sh = np.exp(-(np.hypot((X - at[0]) / (5.8 * S), (Y - at[1] - 0.4) / (1.5 * S))) ** 4) * shadow
    return over((np.broadcast_to(rgb8("#0c1236"), X.shape + (3,)) * 1.0, sh), q)


KID = [dict(coat=RED_, hatc=GRN_, scarf=("#c89020", "#ffe080"), trous=("#10142c", "#4a5a94"), hair="#a85c28"), dict(coat=("#10306c", "#2c68b8", "#64b0f0", "#c0e8ff"), hatc=("#8a4408", "#f0a828", "#fff0a0"), scarf=("#b02028", "#ff7a60"), trous=("#241018", "#7a4a3c"), hair="#4a2818")]


def blades(f, U, V, a, b):
    return None


def skater(X, Y, at, kid, turn=1.0, stride=0.0, mood="glide", S=1.0):
    """turn: -1..1, which way it goes (cos of the heading). stride -1..1. mood: glide, fall, sit, point, spin."""
    sg = 1 if turn >= 0 else -1
    front = abs(turn) < 0.42 and mood == "glide"
    c = KID[kid]
    ice_ = dict(boots=("#5a6a90", "#f0f6ff"), shadow=0.42, S=S)
    if mood == "glide":
        if front:
            return person(X, Y, at, view="front", hand1=(-6.2, -12.4 + stride), hand2=(6.2, -12.0 - stride), step=stride * 0.6, mouth="smile", **ice_, **c)
        return person(X, Y, at, sg=sg, lean=2.0, step=0.35 + 0.65 * stride, hand1=(-4.8, -11.6 + 1.4 * stride), hand2=(6.6, -11.4 - 1.4 * stride), scarfy=1.3 + 0.8 * stride, mouth="smile", **ice_, **c)
    if mood == "fall":
        return person(X, Y, at, sg=sg, sit=4.6, lean=-3.6, hand1=(-7.4, -12.0), hand2=(3.4, -15.0), mouth="o", look=18, scarfy=2.0, **ice_, **c)
    return person(X, Y, at, sg=sg, sit=3.0, lean=-1.2, hand1=(-4.8, -1.6), hand2=(5.2, -15.6) if mood == "point" else (2.8, -5.0), mouth="o" if mood == "point" else None, look=30 if mood == "point" else 14, **ice_, **c)


def pond():
    """One goes round; one stands, and tries a turn now and then; a tumble; a look at the sky. -> poses, seqs"""
    n = 8
    q = []
    B = (60, G + 168)
    still = (B, 1.0, 0.0, "glide")

    def round_(k):
        a = TAU * k / n
        return (80 + 25 * math.cos(a), G + 173.6 + 4.6 * math.sin(a)), -math.sin(a)
    for k in range(n):
        q.append([round_(k) + (math.sin(TAU * k / 4), "glide"), still])
    a = q[0][0]
    at = (a[0][0] - 3, a[0][1] + 1)
    q += [[(at, -1.0, 0, "fall"), still], [(at, -1.0, 0, "sit"), still], [(at, -1.0, 0, "point"), still]]
    e = len(q)
    F1 = (82, G + 175)
    q += [[(F1, -1.0, 0, "fall"), still], [(F1, -1.0, 0, "sit"), still], [(F1, -1.0, 0, "sit"), ((65, G + 171), 1.0, 0.6, "glide")], [(F1, -1.0, 0, "sit"), ((70, G + 173), 1.0, -0.4, "glide")],
          [((82, G + 174), -1.0, 0.3, "glide"), ((70, G + 173), 1.0, 0.2, "glide")], [((82, G + 174), -1.0, 0.3, "glide"), ((64, G + 170), -1.0, 0.4, "glide")]]
    turn_ = len(q)
    q += [[a, (B, 0.0, 0.5, "glide")], [a, (B, -1.0, 0.0, "glide")]]
    r_ = [(k, 280) for k in range(n)]
    return q, {"round": r_, "slow": [(0, 700)], "oops": [(n, 140), (n + 1, 900), (n + 2, 1100), (n + 1, 700), (n + 2, 1600), (n + 1, 600), (n, 160), (0, 400)], "tumble": [(n, 140), (n + 1, 2200), (n, 160), (0, 500)],
               "turn": [(turn_, 180), (turn_ + 1, 200), (turn_, 180), (0, 220), (turn_, 160), (turn_ + 1, 180), (turn_, 160), (0, 700)],
               "help": r_[:2] + [(e, 200), (e + 1, 1900), (e + 2, 260), (e + 3, 900), (e + 4, 1500), (e + 5, 300)] + r_[4:] + [(0, 200)]}


def skaters(poses):
    def fn(X, Y, k):
        o = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        for i, (at, turn, st, mood) in sorted(enumerate(poses[k]), key=lambda e: e[1][0][1]):
            o = over(o, skater(X, Y, at, i, turn, st, mood, 0.98 + (at[1] - G - 171) * 0.010))
        return o
    return fn


def singers(X, Y, k):
    """Four and a dog by the lamp before the baker's: a book, a lantern on a pole, and one who cannot sing. k: 0, 1 the sway of it;
    2 all look up; 3 quiet, books down; 4 the dog joins in."""
    y = G + 145.5
    a, b, up = [("o", None, 0), (None, "o", 0), ("smile", "smile", 26), (None, None, 0), ("o", "o", 0)][k]

    def book(f, U, V, h1, h2):
        z = (h1[0] + h2[0]) / 2, (h1[1] + h2[1]) / 2 - 0.9
        f(poly(U, V, [(z[0] - 3.0, z[1] - 1.7), (z[0], z[1] - 0.9), (z[0] + 3.0, z[1] - 1.7), (z[0] + 2.8, z[1] + 1.4), (z[0], z[1] + 2.0), (z[0] - 2.8, z[1] + 1.4)]), ("#6a1420", "#c03c38"), r=1.2, outline=0.5)
        f(poly(U, V, [(z[0] - 2.7, z[1] - 2.2), (z[0], z[1] - 1.4), (z[0] + 2.7, z[1] - 2.2), (z[0] + 2.4, z[1] - 1.1), (z[0], z[1] - 0.4), (z[0] - 2.4, z[1] - 1.1)]), ("#e8dcc8", "#fffaf0"), r=1, outline=0)

    def pole(f, U, V, h1, h2):
        f(seg(U, V, (h1[0], -0.5), (h1[0] + 0.5, -23.5)) - 0.55, ("#2a1810", "#8a5a34"), outline=0.4)
        f(seg(U, V, (h1[0] + 0.5, -23.0), (h1[0] + 3.4, -23.4)) - 0.4, ("#2a1810", "#8a5a34"), outline=0.4)
        f(box(U, V, h1[0] + 1.6, -22.4, h1[0] + 5.0, -17.6, 0.6), ("#ff9820", "#ffe070", "#fffce0"), tone=np.clip(1.15 - np.hypot(U - h1[0] - 3.3, V + 20) / 3.4, 0, 1), outline=0.6)
        f(ellipse(U, V, (h1[0] + 3.3, -22.7), 2.4, 0.9), SNOW[3:], outline=0.4)
    o = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    s_ = 0.5 if k == 1 else 0.0
    bk = dict(hand1=(-1.7, -9.2), hand2=(1.7, -9.2)) if k != 3 else dict(hand1=(-1.9, -7.4), hand2=(1.9, -7.4))
    for q in (dict(at=(103, y - 3.4), view="front", coat=NAVY, hem=-2.6, hat="top", hatc=("#0a0a18", "#2c2c48", "#6a6e90"), scarf=("#a02028", "#ff6a58"), beard=("#8a8494", "#e8e4e8", "#ffffff"), mouth=a, look=up, bend=s_, **bk, after=book),
              dict(at=(112.5, y - 3.8), view="front", coat=RED_, hem=-1.6, hat="bonnet", hatc=GRN_, scarf=("#c89020", "#ffe080"), mouth=b, look=up, bend=-s_, **bk, after=book),
              dict(at=(121, y - 1.8), S=0.80, view="front", coat=RUST, hat="knit", hatc=NAVY, scarf=("#1c6448", "#78d8a0"), mouth=a if k != 4 else "o", look=up, eyes="shut" if k in (0, 4) else "open", bend=s_, hand1=(-2.4, -9.6), hand2=(2.4, -9.6)),
              dict(at=(96.5, y - 1.0), S=0.92, view="front", coat=PLUM, hem=-2.4, hat="hood", hatc=PLUM, scarf=("#b0b8d0", "#ffffff"), mouth=b, look=up, bend=-s_ * 0.6, hand1=(-3.4, -10.6), after=pole)):
        if "S" not in q:
            q["S"] = 1.0
        o = over(o, person(X, Y, **q))
    return over(o, dog(X, Y, (129.5, y + 0.6), 0.92, {0: "sit", 1: "wag", 2: "up", 3: "wag", 4: "howl"}[k]))


def dog(X, Y, at, S=1.0, mood="sit"):
    """Somebody's: brown and white, one ear that will not stand. Looks left at the singers."""
    U, V = -(X - at[0]) / S, (Y - at[1]) / S
    P = []
    f = lambda d, cols, **o: P.append((d * S, cols, dict(dict(r=2.4 * S, light=(0.6, -0.8), outline=0.6), **o)))  # noqa: E731
    fur, pale = ("#2c1810", "#70421c", "#b07434", "#e8b46c"), ("#7c7488", "#d8d0d0", "#fffaf4")
    up = mood in ("up", "howl")
    tl = (-7.6, -6.2) if mood in ("wag", "howl") else (-8.0, -2.4)
    f(union(taper(U, V, (-3.8, -2.4), ((-3.8 + tl[0]) / 2 - 0.8, (tl[1] - 2.4) / 2 + 0.6), 1.3, 1.1), taper(U, V, ((-3.8 + tl[0]) / 2 - 0.8, (tl[1] - 2.4) / 2 + 0.6), tl, 1.1, 0.6)), fur, r=1.2 * S)
    f(taper(U, V, (3.0, -6), (3.6, -0.6), 1.2, 1.0), pale, bias=-0.2, r=1.1 * S)
    f(melt(ellipse(U, V, (-1.8, -3.0), 3.4, 3.1), taper(U, V, (-0.8, -4.2), (1.8, -8.2), 3.2, 2.3), 1.5), fur, r=3 * S)
    f(taper(U, V, (2.0, -7.4), (2.4, -4.2), 1.6, 1.2), pale, outline=0, r=1.4 * S)
    f(ellipse(U, V, (-1.4, -0.8), 2.8, 1.0), fur, r=1 * S)
    f(taper(U, V, (2.0, -5.4), (2.6, -0.6), 1.25, 1.05), fur, bias=0.08, r=1.1 * S)
    f(taper(U, V, (0.4, -8.0), (3.4, -7.4), 0.8, 0.8), ("#a01828", "#ff6a58"), outline=0.35, r=0.7 * S)
    h = (2.2, -10.8)
    A, B = turned(U, V, h, {"up": -28, "howl": -58}.get(mood, 0))
    f(melt(ellipse(A, B, h, 2.8, 2.5), taper(A, B, (h[0] + 1.6, h[1] + 0.6), (h[0] + 4.6, h[1] + 1.0), 1.5, 1.1), 1.0), fur, r=2.2 * S)
    f(np.maximum(taper(A, B, (h[0] + 2.4, h[1] + 1.1), (h[0] + 4.8, h[1] + 1.4), 1.0, 0.7), -9 + 0 * A), pale, outline=0, r=0.8 * S)
    f(circle(A, B, (h[0] + 5.4, h[1] + 0.5), 0.75), (INK_, "#4a3a48"), outline=0.2)
    if mood == "howl":
        f(ellipse(A, B, (h[0] + 4.0, h[1] + 2.4), 1.3, 0.7), ("#5a1018", "#b04048"), outline=0.35)
        f(taper(A, B, (h[0] + 0.6, h[1] - 0.5), (h[0] + 1.9, h[1] - 0.3), 0.3, 0.3), (INK_,) * 2, outline=0)
    else:
        f(circle(A, B, (h[0] + 1.3, h[1] - 0.5), 0.6), (INK_,) * 2, outline=0)
    f(union(taper(A, B, (h[0] - 1.3, h[1] - 1.6), (h[0] - 1.9, h[1] - 4.4), 1.1, 0.5), 9 + 0 * A), fur, r=1 * S, outline=0.5)
    f(taper(A, B, (h[0] - 1.0, h[1] - 1.4), (h[0] - 2.6, h[1] + 1.6), 1.0, 0.9), fur, bias=-0.15, r=1 * S, outline=0.45)
    q = figure(P, X, Y, line_=INK)
    sh = np.exp(-(np.hypot((X - at[0]) / (6.5 * S), (Y - at[1] - 0.2) / (1.4 * S))) ** 4) * 0.5
    return over((np.broadcast_to(rgb8("#1a1030"), X.shape + (3,)) * 1.0, sh), q)


# the lamplighter: from behind the tree to the square's lamp, to the bridge's two, and there he stays
ROUND = [(176, 158), (180, 164.5), (182, 172), (182, 180), (179, 189.5), (176, 199), (173, 208), (160, 202), (146, 199.4), (132, 202), (120, 208.5)]


def lamplighter():
    """-> poses [(x, y, step, facing, mood)], seqs"""
    q = [None]
    walk = []
    for i, (x, y) in enumerate(ROUND):
        dx = (ROUND[min(i + 1, len(ROUND) - 1)][0] - ROUND[max(i - 1, 0)][0])
        q.append((x, y, (0.9, -0.2, -0.9, 0.2)[i % 4], 1 if dx > 0 else -1, "walk"))
        walk.append(len(q) - 1)
    add = lambda *a: (q.append(a), len(q) - 1)[1]  # noqa: E731
    l1, l1b = add(182, 180, 0, 1, "reach"), add(182, 180, 0, 1, "done")
    l2, l2b = add(173, 208, 0, 1, "reach"), add(173, 208, 0, 1, "done")
    l3, l3b = add(120, 208.5, 0, -1, "reach"), add(120, 208.5, 0, -1, "done")
    back = [add(x, y, st, 1, "walk") for (x, y), st in zip(((133, 202),), (0.9,))]
    rest = add(146, 199.4, 0, 1, "lean")
    puff = add(146, 199.4, 0, 1, "puff")
    sky = add(146, 199.4, 0, 1, "sky")
    s = 430
    return q, {"round": [(k, s) for k in walk[:4]] + [(l1b, 500), (l1, 1700), (l1b, 900)] + [(k, s) for k in walk[4:7]] + [(l2b, 500), (l2, 1700), (l2b, 900)] + [(k, s) for k in walk[7:]] + [(l3b, 500), (l3, 1700), (l3b, 1100)] + [(k, s) for k in back] + [(rest, 900)],
               "rest": [(rest, 900)], "puff": [(puff, 900), (rest, 600), (puff, 700), (rest, 300)], "sky": [(sky, 2600), (rest, 200)]}


def lampman(poses):
    def fn(X, Y, k):
        p = poses[k]
        if p is None:
            return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        x, y, st, sg, mood = p

        def staff(f, U, V, h1, h2):
            if mood == "reach":
                a, b = (h1[0] - 1.6, h1[1] + 5), (h1[0] + 5.2, h1[1] - 15.5)
            elif mood in ("lean", "puff", "sky"):
                a, b = (-6.0, 0.5), (-4.0, -22)
            else:
                a, b = (h1[0] - 7, h1[1] + 6.5), (h1[0] + 7.5, h1[1] - 11.5)
            f(seg(U, V, a, b) - 0.45, ("#2a1810", "#a87040"), outline=0.4)
            f(circle(U, V, b, 1.15), ("#c08018", "#ffe070", "#ffffff"), outline=0.4, r=1)
        hands_ = {"reach": dict(hand1=(3.6, -17.0), hand2=(2.0, -12.0), look=24), "done": dict(hand1=(2.2, -9.0)), "walk": dict(hand1=(1.2 - 1.6 * st, -9.4), hand2=(1.4 + 2.4 * st, -8.6)), "lean": dict(hand1=(4.4, -9.4), hand2=(5.0, -9.6), lean=1.6),
                  "puff": dict(hand1=(4.2, -12.8), hand2=(5.0, -9.6), lean=1.6), "sky": dict(hand1=(2.4, -21.0), hand2=(5.0, -9.6), lean=0.4, look=32)}[mood]
        q = person(X, Y, (x, G + y), 1.06, sg=sg, coat=("#1c1410", "#5a3c24", "#987040", "#dcb478"), hem=-2.8, hat="top" if mood != "sky" else None, hatc=("#120c18", "#3c2c3c", "#8a7080"), scarf=("#1c6448", "#78d8a0"), step=st, beard=("#6a4a34", "#b88c60", "#e8c898"),
                   mouth="o" if mood == "sky" else None, after=staff, **{k_: v for k_, v in hands_.items()})
        if mood == "sky":                                                 # his hat is off to them
            P = []
            z = (x + 2.4 * 1.06, G + y - 23.0)
            P.append((box(X, Y, z[0] - 2.4, z[1] - 5.6, z[0] + 2.4, z[1], 0.4), ("#120c18", "#3c2c3c", "#8a7080"), dict(r=2.2)))
            P.append((ellipse(X, Y, (z[0], z[1]), 4.0, 0.9), ("#120c18", "#3c2c3c", "#8a7080"), dict(r=0.8)))
            q = over(q, figure(P, X, Y, outline=0.6, line_=INK))
        if mood in ("lean", "puff"):                                      # a pipe, and what comes out of it
            P = [(taper(X, Y, (x + 5.6, G + y - 17.6), (x + 8.4, G + y - 17.0), 0.35, 0.4), ("#3a1c10", "#9a5a30"), dict(outline=0.3)), (circle(X, Y, (x + 8.8, G + y - 17.9), 0.9), ("#3a1c10", "#ff9040") if mood == "puff" else ("#3a1c10", "#9a5a30"), dict(outline=0.3))]
            if mood == "puff":
                P += [(circle(X, Y, (x + 10.6, G + y - 21.5), 1.3), ("#8a94b8", "#d4dcf0"), dict(outline=0)), (circle(X, Y, (x + 12.8, G + y - 24.8), 1.7), ("#7a86b0", "#c0cce8"), dict(outline=0))]
            q = over(q, figure(P, X, Y, line_=INK))
        # he is behind the bridge's rail while he is on it
        if 118 < x < 172 and y < 208:
            rail = G + 212 - 13 * (1 - ((X - 146.0) / 37) ** 2) - 11.5
            q = q[0], q[1] * np.where(Y < rail, 1, 0)
        return q
    return fn


# the child with the sledge, on the slope under the church
SLOPE = [(62, 120), (60, 124.5), (56, 131), (50.5, 138), (43.5, 144.6), (36, 148)]


def sledger():
    """Down like the wind, up again step by step. -> poses, seqs"""
    q = [("wait", SLOPE[0], 0)]
    down = []
    for i, p in enumerate(SLOPE):
        q.append(("ride", p, i))
        down.append(len(q) - 1)
    q.append(("spill", (33, 148.6), 0))
    sp = len(q) - 1
    up = []
    way = [(38.5, 146.6), (45, 141.8), (51, 136.0), (56, 130.0), (60, 124.0)]
    for i, p in enumerate(way):
        q.append(("pull", p, (0.9, -0.9)[i % 2]))
        up.append(len(q) - 1)
    q.append(("sky", SLOPE[0], 0))
    return q, {"wait": [(0, 700)], "ride": [(down[0], 420)] + [(k, 140) for k in down[1:-1]] + [(down[-1], 300), (sp, 1700)] + [(k, 820) for k in up] + [(0, 900)], "sky": [(len(q) - 1, 6000), (0, 300)]}


def sledge(poses):
    kid = dict(coat=("#4a1048", "#a02c84", "#e868b8", "#ffc0e8"), hatc=("#7a5a08", "#f0c030", "#fff4a8"), scarf=("#1c6448", "#78d8a0"), hair="#c08030", S=0.86)

    def toboggan(P, X, Y, x, y, tilt, S=0.86):
        A, B = turned(X, Y, (x, y), tilt)
        U, V = (A - x) / S, (B - y) / S
        wood = ("#3a1810", "#9a5428", "#e0985c", "#ffd8a0")
        P.append((union(line_(U, V, [(-8.6, -4.6), (-9.4, -2.4), (-8.0, -0.4), (7.4, -0.4)])) * S - 0.55, ("#5a6a90", "#c8d8f4"), dict(outline=0.4)))
        for q in (-5, 0, 5):
            P.append((seg(U, V, (q, -0.6), (q, -2.6)) * S - 0.5, wood, dict(outline=0.35)))
        P.append((box(U, V, -8.0, -3.8, 7.6, -2.3, 0.6) * S, wood, dict(r=1.2, outline=0.5)))

    def fn(X, Y, k):
        m, (x, y), i = poses[k]
        y += G
        P = []
        if m in ("wait", "sky"):
            toboggan(P, X, Y, x - 9, y + 1.5, -14)
            q = figure(P, X, Y, line_=INK)
            return over(q, person(X, Y, (x + 1.5, y), sg=-1, look=30 if m == "sky" else 0, hand1=(3.0, -7.6), hand2=(4.4, -15.6) if m == "sky" else (2.4, -7.0), mouth="o" if m == "sky" else "smile", **kid))
        if m == "ride":
            tl = (-20, -34, -40, -36, -26, -8)[i]
            toboggan(P, X, Y, x, y + 1.6, tl)
            q = figure(P, X, Y, line_=INK)
            q = over(q, person(X, Y, (x + 1.8, y - 1.8), sg=-1, sit=3.2, lean=-1.2 - 0.3 * (i > 1), hand1=(4.8, -6.4), hand2=(5.4, -6.0) if i < 2 else (1.6, -17.0), mouth="o" if i > 1 else "smile", scarfy=2.0 if i > 1 else 0.5, shadow=0.0, **kid))
            a, b = np.zeros_like(q[0]), np.zeros_like(q[1])
            if i > 1:
                for j in range(5):                                        # the snow it throws
                    e = circle(X, Y, (x + 6 + 2.6 * j + 1.5 * hash2(j, i), y - 1.5 - 4.0 * hash2(j, i, 2) - 0.5 * j), 0.9)
                    q = over(q, (np.broadcast_to(rgb8("#e8f0ff"), X.shape + (3,)) * 1.0, aa(e, 0.7)))
            return q
        if m == "spill":
            toboggan(P, X, Y, x + 10, y - 1.0, 40)
            q = figure(P, X, Y, line_=INK)
            return over(q, person(X, Y, (x, y), sg=1, sit=2.6, lean=-1.6, hand1=(-5.6, -11.0), hand2=(5.0, -13.6), mouth="o", eyes="shut", look=10, **kid))
        toboggan(P, X, Y, x - 13, y + 3.4, -32)
        P.append((seg(X, Y, (x - 6.0, y + 0.8 - 4.2), (x + 0.4, y - 7.0)) - 0.3, ("#6a4a30", "#c8a070"), dict(outline=0.25)))
        q = figure(P, X, Y, line_=INK)
        return over(q, person(X, Y, (x, y), sg=1, lean=2.0, step=i, hand1=(0.4, -8.2), hand2=(1.4, -7.8), **kid))
    return fn


SHADE = (226.9, 233.7, G + 127.8)                                        # the big house's window by the door: its two sides and its sill
N_FALL = 27


def clockhands(X, Y, k):
    h, m = ((9, 40), (10, 5), (10, 30), (11, 0), (11, 30), (11, 55), (12, 0))[k]
    return hands(X, Y, h, m)


def doe(X, Y, at, S=1.0, head="graze", ear=0.0, fawn=False, tail=0.0):
    """A deer at the wood's edge, looking right. head: graze, up, sky, back."""
    U, V = (X - at[0]) / S, (Y - at[1]) / S
    P = []
    f = lambda d, cols, **o: P.append((d * S, cols, dict(dict(r=5 * S, light=(0.8, -0.6), outline=0.7), **o)))  # noqa: E731
    coat = ("#2a1620", "#5c3428", "#9a5e38", "#d09458", "#f4cc94", "#fff0cc")
    pale = ("#5c5270", "#a498a8", "#e4d8cc", "#fffaf0")

    def leg(x, y, x1, b):
        kx = x1 - 2.8 if x < 0 else x1 + 0.7
        f(union(melt(taper(U, V, (x, y), (kx, -8.6), 3.9 if x < 0 else 2.7, 1.2), circle(U, V, (kx, -8.4), 1.25), 0.6), taper(U, V, (kx, -8.4), (x1, -1.6), 1.0, 0.8), circle(U, V, (x1, -1.8), 0.95)), coat, bias=b, r=2.6 * S)
        f(poly(U, V, [(x1 - 0.9, -1.4), (x1 + 0.8, -1.4), (x1 + 1.7, 0.2), (x1 - 0.8, 0.2)]), ("#0c080e", "#3a2a30"), outline=0.35, r=1 * S)
    leg(-8.6, -16.5, -10.8, -0.24)
    leg(7.4, -15, 9.6, -0.24)
    f(ellipse(U, V, (-13.6, -20.4 - tail), 1.9, 3.2 + tail * 0.5, 20), pale, r=2 * S)
    f(ellipse(U, V, (-14.0, -21.4 - tail), 1.1, 2.4, 20), coat, r=1.4 * S, outline=0)
    # a deep chest, a tucked belly, the back falling a little to the rump
    body = poly(U, V, curve([(-12.0, -23.4), (-13.8, -19.5), (-12.4, -14.6), (-7, -13.6), (-1, -13.2), (5, -11.4), (10.6, -13.6), (12.0, -19), (9.6, -24.4), (3, -23.4), (-5, -23.8)], 5, True))
    H = {"graze": ((18.4, -4.6), 56), "up": ((15.8, -36.6), 8), "sky": ((14.6, -37), -28), "back": ((15.0, -36.2), 4)}[head]
    (hx, hy), nod = H
    if head == "graze":
        neck = union(taper(U, V, (8.0, -20.5), (14.6, -14.0), 4.8, 3.3), taper(U, V, (14.6, -14.0), (hx - 1.4, hy - 1.0), 3.3, 2.5))
    else:
        neck = union(taper(U, V, (7.8, -19.5), (12.4, -28.5), 5.4, 3.3), taper(U, V, (12.4, -28.5), (hx - 1.2, hy + 1.6), 3.3, 2.5))
    trunk = melt(body, neck, 3.5)
    tone = relief(trunk * S, 8 * S, (0.8, -0.6)) + 0.10 * np.exp(-(np.hypot((U + 8) / 5, (V + 18.5) / 4)) ** 2) - 0.10 * np.exp(-(np.hypot((U + 2) / 5, (V + 15) / 3)) ** 2) + 0.06 * (noise(U, V * 2.0, (2.6, 2.2), 4) - 0.5)
    f(trunk, coat, tone=tone)
    f(np.maximum(ellipse(U, V, (-1, -12.6), 9, 1.9, -6), trunk + 0.4), pale, outline=0, r=2 * S, bias=-0.22)
    if head != "graze":                                                   # a white bib under the chin
        f(np.maximum(ellipse(U, V, (14.2, -30.0), 1.7, 3.4, 22), neck + 0.3), pale, outline=0, r=2 * S)
    if fawn:
        for x, y in ((-10, -20), (-7.6, -22), (-6.0, -18.6), (-3.8, -21.4), (-1.2, -19), (1.0, -21.6), (3.4, -18.8), (5.8, -21.4), (-8.8, -16.4), (-3.4, -16.4), (1.4, -16.2)):
            f(ellipse(U, V, (x, y), 0.95, 0.75), ("#fff4e0",) * 2, outline=0)
    else:
        f(np.maximum(np.abs(V + 23.1 - 0.02 * (U + 1) ** 2) - 0.5, np.maximum(trunk + 0.3, np.abs(U + 2) - 9)), (coat[1],) * 2, outline=0)      # the dark stripe of her back
    leg(-10.0, -16.8, -7.4, 0.02)
    leg(8.4, -15, 6.0, 0.02)
    A, B = turned(U, V, (hx, hy), nod)
    for d in (-1, 1):
        q = math.radians((-66 if d > 0 else -134) + ear * d * 14)
        root = (hx - 2.0 + 0.6 * d, hy - 2.4)
        tip = (root[0] + 7.0 * math.cos(q), root[1] + 7.0 * math.sin(q))
        m = ((root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2)
        f(union(taper(A, B, root, m, 0.9, 2.0), taper(A, B, m, tip, 2.0, 0.3)), coat, r=2 * S, outline=0.5, bias=0.02 * d)
        f(taper(A, B, (root[0] * 0.6 + m[0] * 0.4, root[1] * 0.6 + m[1] * 0.4), (m[0] * 0.4 + tip[0] * 0.6, m[1] * 0.4 + tip[1] * 0.6), 0.9, 0.4), ("#b86a60", "#ffc4b0"), outline=0, r=1 * S)
    h = melt(ellipse(A, B, (hx, hy), 4.0, 3.5), taper(A, B, (hx + 2, hy + 0.7), (hx + 7.4, hy + 2.7), 2.6, 1.5), 1.6)
    f(h, coat, r=4 * S, bias=0.08)
    f(np.maximum(ellipse(A, B, (hx + 6.4, hy + 3.7), 3.0, 1.5, 18), h + 0.3), pale, outline=0, r=2 * S)
    f(np.maximum(ellipse(A, B, (hx + 0.4, hy + 3.0), 2.4, 1.0, 12), h + 0.3), pale, outline=0, r=2 * S, bias=-0.1)
    f(ellipse(A, B, (hx + 8.6, hy + 2.3), 1.1, 0.95), ("#100810", "#4a3a44"), outline=0.2, r=1 * S)
    f(ellipse(A, B, (hx + 2.0, hy - 0.4), 1.35, 1.6), ("#0c0610",) * 2, outline=0.4, line=(0.96, 0.86, 0.68))
    f(circle(A, B, (hx + 2.4, hy - 1.0), 0.55), ("#ffffff",) * 2, outline=0)
    f(taper(A, B, (hx + 0.6, hy - 1.7), (hx - 0.6, hy - 2.5), 0.4, 0.25), (INK_,) * 2, outline=0)
    q = figure(P, X, Y, line_=INK)
    sh = np.exp(-(np.hypot((X - at[0]) / (15 * S), (Y - at[1]) / (2.4 * S))) ** 4) * 0.55
    return over((np.broadcast_to(rgb8("#0a1030"), X.shape + (3,)) * 1.0, sh), q)


DOE, FAWN = (41.0, G + 220), (71.0, G + 227)


def deer_poses():
    q = [("graze", 0, "graze", 0, 0), ("graze", 1, "graze", 0, 0), ("up", 0, "graze", 0, 0), ("up", 1, "graze", 1, 0), ("up", 0, "back", 0, 0), ("up", 0, "graze", 0, 2), ("sky", 0, "back", 1, 0), ("sky", 1, "sky", 0, 0), ("sky", 0, "sky", 1, 1.5)]
    return q, {"idle": [(0, 1700)], "flick": [(1, 120), (0, 600), (1, 110), (0, 90), (1, 110), (0, 900)], "watch": [(2, 900), (3, 130), (2, 2600), (3, 130), (2, 1400), (0, 400)],
               
               "sky": [(2, 250), (7, 900), (8, 160), (7, 160), (8, 160), (7, 6000), (2, 900), (0, 300)]}


def deer(poses):
    def fn(X, Y, k):
        h, e, h2, e2, tl = poses[k]
        return over(doe(X, Y, DOE, 1.0, h, e), doe(X, Y, FAWN, 0.70, h2, e2, True, tl))
    return fn


def family(X, Y, k):
    """A mother and two, before the tree: one points; bells, and they all look up."""
    up, arm = [(0, 0), (30, 0), (30, 1), (0, 1)][k]
    q = person(X, Y, (139, G + 172), 1.04, view="back", coat=PLUM, hem=-1.4, hat="bonnet", hatc=("#5a0c1c", "#b82434", "#f07060"), scarf=("#c89020", "#ffe080"), look=up)
    q = over(q, person(X, Y, (149, G + 174), 0.78, view="back", coat=RUST, hem=-3.6, hatc=("#10307a", "#3a78d8", "#a0d0ff"), scarf=("#b0b8d0", "#ffffff"), look=up, hand2=(6.6, -17.6) if arm else None))
    return over(q, person(X, Y, (130, G + 175), 0.66, view="back", coat=GRN_, hem=-2.4, hat="knit", hatc=("#7a3a08", "#f0a020", "#fff0a0"), scarf=("#a01828", "#ff6a58"), look=up, hand2=(4.6, -11.0)))


def finish(s):
    """The valley's own dusk: the corners sink, the middle keeps its lamps."""
    w = s.win(0, G - 45, 320, G + 240)
    X, Y = s.grid(w)
    lampy = warmth(X, Y, 1.0, [(150, G + 120, 90, 1.0)])
    v = smooth(0.55, 1.35, np.hypot((X - 160) / 190, (Y - G - 125) / 165))
    k = (0.62 * v + 0.10) * (1 - 0.75 * lampy) * smooth(G + 20, G + 90, Y)
    for x0, y0, x1, y1, *_ in s.lit:
        k = k * (1 - aa(box(X, Y, x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5), 1.0))
    for x, y, q in ((51.5, G + 11, 9), (153, G + 54, 18), (51.5, G + 71, 6)):
        k = k * (1 - np.exp(-(np.hypot(X - x, Y - y) / q) ** 2))
    k = k * (1 - 0.5 * aa(icefield(X, Y)))
    s.shade(w, k, (0.02, 0.022, 0.10))
    m = warmth(X, Y, 0.42)[..., None]                                     # and the pools are gold
    s.rgb[w] = np.clip(s.rgb[w] * (1 + 0.26 * m) + 0.045 * m * WARM, 0, 1)


# ============================================================================= what moves by palette ==
def bayer(X, Y):
    """The kit's 4 x 4 threshold at a master sample's own world pixel."""
    return F.BAYER4[np.floor(Y / F.ASPECT).astype(np.int32) % 4, np.floor(X).astype(np.int32) % 4]


def far_from_moon(X, Y):
    return np.hypot(X - MOON[0], Y - MOON[1]) - MOON[2]


def falling(X, Y, k):
    """A shooting star, eight pieces of a line one after another: frame 0 is none."""
    (x0, y0), (x1, y1) = (134.5, 5.4), (62.5, 37.8)
    L = math.hypot(x1 - x0, y1 - y0)
    u = ((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / L
    v = np.abs((X - x0) * (y1 - y0) - (Y - y0) * (x1 - x0)) / L
    j = np.floor(u / L * 8)
    on = (v < 0.62) & (j >= 0) & (j < 8)
    b = np.zeros_like(X)
    for d, q in ((1, 1.0), (2, 0.55), (3, 0.26)):
        b = np.where(j == k - d, q, b)
    return rgb8("#f4f8ff"), np.where(on, b, 0.0)


def alive(s):
    rng = np.random.default_rng(77)
    tw = []
    while len(tw) < 56:
        x, y = rng.uniform(4, 316), rng.uniform(3, 186)
        if far_from_moon(x, y) > 12 and all(math.hypot(x - a, y - b) > 13 for a, b, *_ in tw):
            big = len(tw) < 9
            tw.append((math.floor(x) + 0.5, (math.floor(y / 1.2) + 0.5) * 1.2, big, rng.integers(0, 12), rng.integers(1, 3)))

    def twinkle(at):
        x, y, big, ph, sp = at

        def fn(X, Y, k):
            b = 0.30 + 0.70 * max(0.0, math.cos(TAU * (k * sp + ph) / 12)) ** 3
            dx, dy = np.abs(X - x), np.abs(Y - y) / 1.2
            core = (dx < 0.5) & (dy < 0.5)
            ray = (((dx < 0.5) & (dy < 1.5)) | ((dy < 0.5) & (dx < 1.5))) if big else core
            a = np.where(core, b, np.where(ray, max(0.0, b - 0.35) * 0.9, 0))
            return np.broadcast_to(rgb8("#f4f8ff"), X.shape + (3,)), a
        return fn
    for at in tw:
        s.animate("stars", s.win(at[0] - 2, at[1] - 2.4, at[0] + 2, at[1] + 2.4), twinkle(at), 12, 8, 160, zone="top")

    # the northern lights: three curtains, each folded, the folds going along them slowly and the rays with them. Every pixel
    # breathes once a round, so its place in the round, its colour and its brightness are all there is to know of it
    def curtain(X, Y, k, base, tall, wave, fold, turn, bright, tints, soft, lo, hi):
        u = X + wave * np.sin(Y / 27.0 + base[0] * 0.01)
        foot = base[0] + base[1] * (X - 160) / 160 + base[2] * np.sin(X / base[3] + base[4]) + base[5] * np.sin(X / 13.0 + base[4] * 2)
        up = foot - Y
        ray = 0.60 + 0.40 * np.sin(u * 0.92 + 2.2 * np.sin(u / 7.3)) * np.sin(u * 0.31 + 1.1)
        h = tall * (0.62 + 0.38 * np.sin(u / 21.0 + base[4])) * (0.80 + 0.20 * ray)
        env = smooth(-soft, 2.5, up) * np.clip(1 - np.maximum(up, 0) / h, 0, 1) ** 0.90 * smooth(lo - 30, lo + 20, X) * smooth(hi + 30, hi - 20, X)
        ph = 0.5 + 0.5 * np.cos(TAU * (u / fold - turn * k / FA))
        a = env * (0.26 + 0.74 * ph ** 1.6) * (0.55 + 0.45 * ray) * bright
        return ramp(tints, np.clip(up / h, 0, 1) ** 0.66), a
    FA = 16
    GREEN = ["#c8ffb0", "#5cf89c", "#24d09c", "#2c90bc", "#5c5cd4", "#9c4cd0", "#c848b0"]
    ROSE = ["#7cf0c0", "#44c4c0", "#6488dc", "#9c68e0", "#d05cc8", "#f06098", "#e05078"]
    TEAL = ["#64e8c4", "#2cb8b8", "#3078c0", "#5a54c4", "#9048c0", "#b04898"]

    def aurora(X, Y, k):
        b1 = bayer(X, Y)
        b2 = bayer(X + 2, Y + 3 * 1.2)
        q = k + (b1 - 0.5) * 1.6                                          # the round is shaded into the next step by a dither, not a line
        YY = Y + (b2 - 0.5) * 3.5
        out, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        for c, a in (curtain(X, YY, q, (66, -14, 9, 47, 0.4, 2.5), 70, 6, 88, 1, 0.90, TEAL, 5, -40, 330), curtain(X, YY, q, (118, -40, 15, 38, 2.0, 3.5), 104, 5, 62, 1, 1.12, GREEN, 3.5, -40, 196),
                     curtain(X, YY, q, (112, 26, 13, 33, 4.2, 3.0), 84, 7, 74, -1, 1.05, ROSE, 5, 120, 350)):
            out = out + c * a[..., None] * (1 - 0.55 * al[..., None])
            al = 1 - (1 - al) * (1 - np.clip(a, 0, 1))
        c = out / np.maximum(al, 1e-3)[..., None]
        return np.clip(c, 0, 1), np.clip(al * 1.05, 0, 0.94)
    s.animate("falling", s.win(50, 0, 150, 60), falling, 11, 8, 0, kind="state", zone="top")
    s.animate("aurora", s.win(0, 0, 320, 190), aurora, FA, 70, 360, zone="top", free=s.open_sky & s.off_moon)

    # wisps that sail across: streaming fast when the sleigh does
    def wisps(X, Y, k):
        band = 0
        bend = 16 * noise(X * 0, Y, (1, 5.0), 3) + 34 * noise(X * 0, Y, (1, 2.4), 13) + 6 * np.sin(X / 33.0 + Y / 9)
        p = 1 - ((X + bend) / 53.4 - k / 12.0) % 1.0                        # they go right: he goes left
        p = p - np.floor(p)
        puff = smooth(0.0, 0.30, p) * smooth(0.96, 0.50, p)
        for y0, a, amp in ((158, 8.5, 1.0), (178, 6.5, 1.0), (78, 6.5, 0.75), (124, 5.5, 0.62), (194, 5.5, 0.9)):
            yy = y0 + 5 * np.sin(X / 41.0 + y0)
            band = np.maximum(band, amp * smooth(1.0, 0.25, np.abs(Y - yy) / a * (1 + 0.7 * noise(X, Y, (24, 2.2), int(y0)))))
        d = far_from_moon(X, Y)
        near = np.exp(-np.maximum(d, 0) / 70)
        over = np.where(d < 0, 0.62, 0.0)
        c = ramp(CLOUD, np.clip(0.44 + 0.42 * near - over * 0.25, 0, 1))
        return c, np.clip(puff * band * 0.80, 0, 1) * np.where(d < 0, 0.80, 1)
    s.animate("wisps", s.win(0, 64, 320, 203), wisps, 12, 22, 210, zone="top")

    # windows and lamps: each with a fire of its own behind it
    def lit(x0, y0, x1, y1, key):
        q = [0.55 + 0.45 * hash2(k % 12, key % 3, 9) for k in range(12)]
        q = [(q[k] * 2 + q[k - 1] + q[(k + 1) % 12]) / 4 for k in range(12)]

        def fn(X, Y, k):
            b = q[k]
            d = box(X, Y, x0, y0, x1, y1)
            v = s.rgb[s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1)]
            on = (v[..., 0] > 0.55) & (v[..., 0] > v[..., 2] + 0.12)
            return v * (0.62 + 0.42 * b) + np.array([0.05, 0.03, 0.0]) * b, aa(d, 0.5) * on
        s.animate("windows", s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1), fn, 12, 8, 140, zone="low")
    groups = {}
    for q in s.lit:
        if q[5] is None:
            lit(*q[:5])
        else:
            groups.setdefault(q[5], []).append(q)

    def out(x0, y0, x1, y1):
        def fn(X, Y, k):
            v = s.rgb[s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1)]
            on = (v[..., 0] > 0.55) & (v[..., 0] > v[..., 2] + 0.12)
            lum = v.mean(-1, keepdims=True)
            dark = rgb8("#16224e") * (0.65 + 0.7 * lum) + 0.10 * (lum - 0.5)
            return (v, lerp(dark, v * np.array([0.80, 0.55, 0.42]), 0.62), dark)[k], aa(box(X, Y, x0, y0, x1, y1), 0.5) * on
        return fn
    for g, q in sorted(groups.items()):
        for z in q:
            s.animate("win-" + g, s.win(z[0] - 1, z[1] - 1, z[2] + 1, z[3] + 1), out(*z[:4]), 3, 3, 0, kind="state", zone="low")

    def burn(x, y, h, big):
        def fn(X, Y, k):
            w = s.win(x - 26, y - h - 16, x + 26, y + 11)
            b = (0.0, 0.5, 1.0)[k]
            v = s.rgb[w]
            pool = np.maximum(np.exp(-1.6 * (np.hypot((X - x) / 23, (Y - y - 1) / 9)) ** 2) - 0.12, 0) / 0.88
            soft = (bayer(X, Y) - 0.5) * 0.30
            pool = np.where(pool > 0, np.clip(pool + soft, 0, 1), 0)
            c = lamplight(v, pool * 0.85 * b)
            ir, ia = lamp_iron(X, Y, x, y, h, big, b)
            c = lerp(c, ir, ia)
            return c, np.ones(X.shape, np.float32)
        return fn
    def fire(x, y, h, big):
        def fn(X, Y, k):
            a, ia = lamp_iron(X, Y, x, y, h, big, (0.0, 0.55, 1.0)[k])
            z, _ = lamp_iron(X, Y, x, y, h, big, 1.0)
            o_, _ = lamp_iron(X, Y, x, y, h, big, 0.0)
            return a, (np.abs(z - o_).max(-1) > 0.05).astype(np.float32)
        return fn
    for name, x, y, h, big in s.lampjobs:
        s.animate(name.replace("lamp", "fire"), s.win(x - 5, y - h - 5, x + 5, y - h + 6), fire(x, y, h, big), 3, 3, 0, kind="state", zone="low")
    for name, x, y, h, big in s.lampjobs:
        s.animate(name, s.win(x - 26, y - h - 16, x + 26, y + 11), burn(x, y, h, big), 3, 6, 0, kind="state", zone="low")

    # the tree's lights: they run, they climb, they all come on
    HUE = [rgb8(h) for h in ("#ff4838", "#ffc030", "#48e070", "#58a8ff")]

    def level(k, hue, row):
        if k < 8:                                                         # they run round, a colour after a colour
            return (1.0, 0.55, 0.16, 0.16)[(k - hue * 2) % 8 // 2]
        if k < 11:                                                        # they climb
            return 1.0 if (6 - row) // 2 <= k - 8 else 0.16
        return 1.0


    def bulb(x, y, row, j):
        hue = (j + row) % 4

        def fn(X, Y, k):
            b = level(k, hue, row)
            d = np.hypot(X - x, Y - y)
            c = lerp(HUE[hue], rgb8("#ffffff"), np.clip(1.25 - d / 1.0, 0, 1) * 0.75 * b)
            return c * (0.30 + 0.70 * b), np.maximum(aa(d - 1.35), 0.55 * b * np.exp(-(d / 2.6) ** 2))
        s.animate("lights", s.win(x - 4, y - 4, x + 4, y + 4), fn, 12, 16, 210, zone="low")
    for b in s.bulbs:
        bulb(*b)

    def fairy(x, y, seed, i):
        hue = (i + seed) % 4

        def fn(X, Y, k):
            b = level(k, hue, (i + seed) % 7)
            d = np.hypot(X - x, Y - y)
            return lerp(HUE[hue], rgb8("#ffffff"), 0.6 * b) * (0.30 + 0.70 * b), d < 0.95
        s.animate("lights", s.win(x - 2, y - 2, x + 2, y + 2), fn, 12, 16, 210, zone="low")
    for f in s.fairy:
        fairy(*f)

    # torches coming down the piste, a string of them with gaps
    q_ = curve(RUN, 12)
    way, acc = [], 0.0
    for a, b in zip(q_, q_[1:]):
        L = math.dist(a, b)
        while acc < L:
            way.append((a[0] + (b[0] - a[0]) * acc / L, a[1] + (b[1] - a[1]) * acc / L))
            acc += 3.4
        acc -= L

    def torch(x, y, i):
        def fn(X, Y, k):
            b = float((k - i) % 4 == 0)
            near = (np.abs(X - x) < 0.5) & (np.abs(Y - y) < 0.6)
            ring = (np.abs(X - x) < 0.5) & (np.abs(Y - y + 1.2) < 0.6) | (np.abs(X - x) < 1.5) & (np.abs(Y - y) < 0.6)
            return np.where(near[..., None], rgb8("#fff0a0"), rgb8("#ff8420")), np.where(near, b, np.where(ring, 0.72 * b, 0.0))
        s.animate("torches", s.win(x - 4, y - 4, x + 4, y + 4), fn, 4, 6, 420)
    for i, (x, y) in enumerate(way):
        torch(math.floor(x) + 0.5, (math.floor(y / 1.2) + 0.5) * 1.2, i)

    # smoke
    def smoke(cx, cy, size, seed):
        z = size / 58.0

        def fn(X, Y, k):
            up = cy - Y
            f = np.clip(up / size, 0, 1)
            mx = cx + 5 * z * f * np.sin(up / 13.0 + seed) + 13 * z * f ** 1.6
            r = (1.8 + 7.5 * f ** 0.9) * (0.35 + 0.65 * z)
            p = up / 13.0 - k / 12.0 + 0.4 * noise(X, Y, (7, 7), seed)
            p = p - np.floor(p)
            lump = 0.45 + 0.55 * np.sin(math.pi * p)
            d = np.abs(X - mx) / (r * (0.62 + 0.45 * lump))
            a = smooth(1.05, 0.35, d) * smooth(-1.0, 3.0, up) * (1 - f) ** 0.8 * (0.40 + 0.60 * lump)
            return ramp(["#8e9ad0", "#dce4fc"], np.clip(0.5 + (X - mx) / r * 0.5, 0, 1)), a * 0.95
        s.animate("smoke", s.win(cx - 10, cy - size, cx + 26, cy + 1), fn, 12, 6, 150, zone="low")
    for k, (cx, cy, z) in enumerate(s.smoke):
        smoke(cx, cy, 14 + 44 * z ** 1.5, k)


def light(s):
    """The two moods, and the lamps' breath."""
    X, Y = s.grid()
    m = warmth(X, Y, 0.42)
    m = np.maximum(m, 0.8 * np.exp(-(np.hypot(X - 153, (Y - (G + 118)) / 1.6) / 30) ** 2))
    s.maps["warm"] = m.astype(np.float32)
    s.maps["valley"] = smooth(G - 60, G + 40, Y).astype(np.float32)
    lit = np.zeros(X.shape, np.float32)
    for x0, y0, x1, y1, *_ in s.lit:
        w = s.win(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        lit[w] = np.maximum(lit[w], aa(box(X[w], Y[w], x0, y0, x1, y1)))
    for x, y, _, _ in s.bulbs:
        w = s.win(x - 4, y - 4, x + 4, y + 4)
        lit[w] = np.maximum(lit[w], np.exp(-(np.hypot(X[w] - x, Y[w] - y) / 2.6) ** 2))
    for x, y, q in ((51.5, G + 11, 8), (153, G + 54, 14), (51.5, G + 71, 6)):
        w = s.win(x - 2 * q, y - 2 * q, x + 2 * q, y + 2 * q)
        lit[w] = np.maximum(lit[w], np.exp(-(np.hypot(X[w] - x, Y[w] - y) / q) ** 2))
    s.maps["lit"] = lit
    s.moods = ["evening", "hush"]

    def relight(mood, g, rgb, win):
        f = s.maps["warm"][win][..., None]
        v = s.maps["valley"][win][..., None]
        o = rgb
        if mood == "hush":                                                 # the night comes closer; what burns, burns on
            k = np.maximum(0.72 * f, s.maps["lit"][win][..., None])
            o = o * (1 - v * (1 - k) * np.array([0.50, 0.42, 0.28], np.float32))
        return o + g * 0.16 * f * np.array([1.0, 0.60, 0.18], np.float32) * (0.25 + rgb)
    s.relight = relight
    s.flicker(ms=130, most=30)


def kept(name, fn, *srcs):
    """While painting (TOWN_TMP is set) a pose is drawn once for each version of the code that draws it."""
    if not os.environ.get("TOWN_TMP"):
        return fn
    import hashlib
    import inspect
    h = hashlib.md5("".join(inspect.getsource(q) if callable(q) else repr(q) for q in srcs).encode())

    def g(X, Y, k):
        p = "%s/keep-%s-%d-%s.npz" % (TMP, name, k, hashlib.md5(h.digest() + X.tobytes() + Y.tobytes()).hexdigest()[:12])
        if os.path.exists(p):
            z = np.load(p)
            return z["c"], z["a"]
        c, a_ = fn(X, Y, k)
        np.savez(p, c=np.asarray(c, np.float32), a=np.asarray(a_, np.float32))
        return c, a_
    return g


def players(s):
    q, sq, _ = hero_poses()
    s.clip("team", s.win(0, 28, 320, 205), kept("team", hero(q), hero, hero_poses, team, sleigh, reindeer, present, sparkles, TEAM, COATS, HERO, cast.santa_claus, cast.SANTA, cast.outdoors), len(q), sq, dither=0, slides={k: p["slide"] for k, p in enumerate(q) if p and "slide" in p}, near={k: (1, 0, 0) for k in range(2, len(q)) if q[k].get("S") == 1.0})
    town_ = np.zeros((s.h, 320), bool)
    town_[400:] = True
    q, sq = small_pass()
    s.clip("far", s.win(0, G, 320, G + 36), kept("far", small(q), small, small_pass, team, sleigh, reindeer, TEAM, COATS, cast.santa_claus, cast.SANTA), len(q), sq, dither=0, free=town_)
    q, sq = evening()
    s.clip("snowman", s.win(146, G + 124, 282, G + 240), kept("folk", folk(q), folk, evening, snowman, hare, snowball, MOUTHS, SX, SY, BOX), len(q), sq, hold="idle", dither=0)
    q, sq = pond()
    s.clip("pond", s.win(40, G + 141, 126, G + 184), kept("pond", skaters(q), skaters, pond, skater, person, KID), len(q), sq, hold="round", dither=0)
    q, sq = deer_poses()
    s.clip("deer", s.win(18, G + 184, 94, G + 233), kept("deer", deer(q), deer, deer_poses, doe, DOE, FAWN), len(q), sq, hold="idle", dither=0)
    s.clip("family", s.win(118, G + 144, 160, G + 180), kept("family", family, family, person), 4, {"look": [(0, 900)], "sky": [(1, 900), (2, 5200), (1, 700), (0, 200)], "point": [(3, 1700), (0, 300)]}, hold="look", dither=0)
    s.clip("singers", s.win(86, G + 114, 139, G + 150), kept("singers", singers, singers, dog, person), 5,
           {"sing": [(0, 640), (1, 640)], "howl": [(0, 300), (4, 1700), (0, 400), (4, 900), (0, 300)], "sky": [(2, 6000), (0, 300)], "quiet": [(3, 1500)], "yawn": [(3, 2600), (0, 300)]}, hold="sing", dither=0)
    q, sq = lamplighter()
    s.clip("lamplighter", s.win(108, G + 134, 206, G + 216), kept("lampman", lampman(q), lampman, lamplighter, person, ROUND), len(q), sq, dither=0)
    q, sq = sledger()
    s.clip("sledge", s.win(10, G + 94, 74, G + 153), kept("sledge", sledge(q), sledge, sledger, person, SLOPE), len(q), sq, hold="wait", dither=0)
    s.clip("clock", s.win(CLOCK[0] - 6, CLOCK[1] - 6, CLOCK[0] + 6, CLOCK[1] + 6), clockhands, 7, {"t%d" % k: [(k, 3000)] for k in range(7)}, hold="t0", dither=0)
    # the parcel falls through two clips, one above the other: neither may be taller than a view. Both are started at once
    q, sq = parcel_poses()
    fn = kept("parcel", parcel(q), parcel, parcel_poses, present, LAND)
    s.clip("parcel-sky", s.win(196, 190, 320, G), fn, len(q), {"fall": [(k if q[k] and "flop" not in q[k] and q[k]["at"][1] < G + 40 else 0, ms) for k, ms in sq["fall"]][:N_FALL]}, dither=0, free=~town_, slides=same_size(q, 0, G - 1))
    s.clip("parcel", s.win(240, G, 320, G + 238), fn, len(q), {"fall": [(k if "flop" in q[k] or q[k]["at"][1] > G else 0, ms) for k, ms in sq["fall"]], "done": sq["done"]}, dither=0, free=town_, slides=same_size(q, G + 1, 999))
    right = np.zeros((s.h, 320), bool)
    right[:, 266:282] = True                                                # (behind the snowman's hat)
    # a slab of snow lets go of the big house's roof
    s.clip("slide", s.win(256, G + 98, 285, G + 142), slide, 7, {"slide": [(1, 260), (2, 160), (3, 110), (4, 100), (5, 160), (6, 260), (0, 300)]}, dither=0, free=right)
    s.clip("curtain", s.win(224, G + 117, 237, G + 130), shade_, 6, {"pass": [(1, 260), (2, 300), (3, 1600), (4, 300), (5, 260), (0, 200)]}, dither=0)
    s.clip("baker", s.win(66, G + 100, 96, G + 134), baker, 5, {"out": [(1, 2200), (2, 900), (1, 700), (3, 2600), (1, 900), (0, 300)], "sky": [(4, 6000), (0, 300)]}, dither=0)


WINDOWS = ["far2", "bed2", "far1", "shop", "up", "bed1", "nave", "down"]     # who goes to bed when


def act(cue, end):
    """[(seconds from now, command...)] as commands with waits between, `end` seconds in all."""
    out_, now = [], 0.0
    for q in sorted(cue, key=lambda q: q[0]):
        if q[0] - now > 0.02:
            out_.append(("wait", round(q[0] - now, 3)))
            now = q[0]
        out_.append(tuple(q[1:]))
    return out_ + ([("wait", round(end - now, 3))] if end - now > 0.02 else [])


def oneof(*blocks):
    return [("oneof", *[len(b) for b in blocks])] + [c for b in blocks for c in b]


def times(k, block):
    return [("times", k, len(block))] + block


def slide(X, Y, k):
    """It hangs over, it goes, it is a heap and a cloud of white."""
    if not k:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    x, y = 273.5, G + 115.0
    P = []
    if k < 5:
        dy = (0, 1.4, 5.0, 11.0, 17.5)[k]
        e = poly(X, Y, curve([(x - 8.5, y + 1.0 + dy), (x - 2, y - 2.6 + dy), (x + 7, y - 4.6 + dy), (x + 9.5, y - 1.8 + dy), (x + 3, y + 1.6 + dy), (x - 5, y + 3.6 + dy)], 5, True))
        P.append((e, SNOW[2:], dict(r=2.4, light=(0.4, -1))))
        if k > 1:
            for j in range(6):
                P.append((circle(X, Y, (x - 9 + 3.6 * j, y + dy - 5.0 - 3.0 * hash2(j, k)), 0.9 + 0.5 * hash2(j, k, 2)), SNOW[4:], dict(outline=0)))
    else:
        g_ = 21.0
        P.append((np.maximum(ellipse(X, Y, (x, y + g_ + 1.5), 9.5 - 2 * (k == 6), 4.2 - 1.2 * (k == 6)), Y - y - g_ - 2.2), SNOW[3:], dict(r=2.6, light=(0.2, -1))))
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            q = (7.5 + 3 * hash2(j, 3)) * (1 if k == 5 else 1.08)
            P.append((circle(X, Y, (x - q * math.cos(a), y + g_ - q * 0.8 * math.sin(a)), (1.6 if k == 5 else 1.0) * (0.7 + 0.6 * hash2(j, 7))), SNOW[4:], dict(outline=0)))
    return figure(P, X, Y, outline=0.5, line_=(0.10, 0.15, 0.38))


def shade_(X, Y, k):
    """Somebody goes by behind the curtain, and stops to look out."""
    if not k:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    x0, x1, y1 = SHADE
    x = (0, x0 - 0.4, x0 + 1.6, (x0 + x1) / 2, x1 - 1.6, x1 + 0.4)[k]
    d = union(circle(X, Y, (x, y1 - 4.6), 1.5), poly(X, Y, curve([(x - 2.0, y1 + 1), (x - 1.6, y1 - 2.2), (x, y1 - 3.0), (x + 1.6, y1 - 2.2), (x + 2.0, y1 + 1)], 4, True)))
    d = np.maximum(d, box(X, Y, x0, y1 - 7.4, x1, y1))
    return np.broadcast_to(rgb8("#8c3c14"), X.shape + (3,)) * 1.0, aa(d, 0.6)


def baker(X, Y, k):
    """He comes round the corner of his shop in his apron with a tray of what is warm, and looks at the night."""
    if not k:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)

    def tray(f, U, V, h1, h2):
        y = max(h1[1], h2[1]) - 0.6
        f(box(U, V, 0.6, y - 0.2, 8.4, y + 0.8, 0.2), ("#5a3018", "#b87a44"), outline=0.45)
        for j in range(3):
            f(ellipse(U, V, (2.0 + 2.5 * j, y - 1.1), 1.3, 1.0), ("#a8541c", "#e8a050", "#ffdca0"), r=1, outline=0.4)

    def apron(f, U, V, h1, h2):
        f(poly(U, V, [(0.2, -13.2), (2.6, -13.0), (3.8, -3.4), (0.4, -3.2)]), ("#a8a0b0", "#ece4e0", "#ffffff"), r=2, outline=0.3)
        tray(f, U, V, h1, h2)
    pose = {1: dict(hand1=(3.0, -9.4), hand2=(6.2, -9.6)), 2: dict(hand1=(3.0, -8.8), hand2=(6.2, -9.0), eyes="shut", mouth="smile"), 3: dict(hand1=(3.4, -10.4), hand2=(6.6, -10.6), mouth="smile", look=-6), 4: dict(hand1=(3.0, -9.4), hand2=(6.2, -9.6), look=30, mouth="o")}[k]
    return person(X, Y, (78, G + 128.5), 1.0, sg=1, coat=("#6c6480", "#b8b0c0", "#f0eae8", "#ffffff"), hem=-5.0, hat="flat", hatc=("#8c849c", "#dcd4dc", "#ffffff"), scarf=("#b02028", "#ff7a60"), beard=("#5a3018", "#9a5c30", "#d09858"), after=apron, **pose)


def when(poses, seqs, name):
    """{pose: seconds into the sequence it is first shown}"""
    o, at = {}, 0.0
    for k, ms in seqs[name]:
        o.setdefault(k, at)
        at += ms / 1000.0
    return o, at


def story(s):
    """Christmas Eve, about five minutes and a half. The northern lights, then slowly down past the mountains to the square. The lamps
    are lit. A hare takes the snowman's nose. A look up the slope, where they come down with torches. Bells: the whole town looks up,
    and the camera goes after them; he comes, he waves, he has seen, and lets a parcel go. It has a better nose in it. One by one the
    windows go dark, the hare goes home to the oak, and the camera goes up to the lights again and stays."""
    candle_ = lambda g, k: [("state", "win-" + g, 1), ("wait", 0.25), ("state", "win-" + g, k)]  # noqa: E731
    both = [("play", "parcel-sky", "fall"), ("play", "parcel", "fall")]  # noqa: F841
    pieces = [
        [("play", "sledge", "ride"), ("wait", 0.7), ("sfx", "whoosh"), ("wait", 1.0), ("sfx", "poof"), ("wait", 5.0), ("play", "family", "point"), ("wait", 4.0)],
        [("play", "singers", "howl"), ("wait", 4.0), ("play", "curtain", "pass"), ("wait", 4.0)],
        [("play", "pond", "turn"), ("wait", 3.5), ("play", "deer", "flick"), ("wait", 4.5)],
        [("play", "pond", "help"), ("wait", 1.4), ("sfx", "thump"), ("wait", 8.5)],
        [("play", "pond", "tumble"), ("wait", 2.4), ("sfx", "thump"), ("wait", 5.5)],
        [("play", "lamplighter", "puff"), ("wait", 3.5), ("play", "singers", "yawn"), ("wait", 5.0)],
        [("play", "deer", "watch"), ("wait", 3.0), ("play", "slide", "slide"), ("wait", 0.6), ("sfx", "poof"), ("wait", 5.0)],
        [("play", "baker", "out"), ("wait", 9.0)],
        candle_("far1", 2) + [("wait", 4.0), ("play", "family", "point"), ("wait", 4.0)] + candle_("far1", 0) + [("wait", 1.5)],
        candle_("up", 2) + [("wait", 3.0), ("play", "curtain", "pass"), ("wait", 4.0)] + candle_("up", 0) + [("wait", 1.5)]]

    def life(lo, hi, *more):
        """Plain life, a piece at a time and never the same: about nine seconds each."""
        return times([lo, hi], oneof(*pieces, *more))
    script = [("cam", 0, 0), ("mood", "evening", 0)]
    script += [("state", "win-" + g, 0) for g in WINDOWS] + [("state", q % k, 0) for k in (1, 2, 3) for q in ("lamp%d", "fire%d")] + [("rate", "wisps", 260)]
    script += [("loop", "snowman", "idle"), ("loop", "pond", "round"), ("loop", "deer", "idle"), ("loop", "singers", "sing"), ("loop", "sledge", "wait"), ("loop", "clock", "t0"), ("loop", "lamplighter", None), ("loop", "parcel", None)]
    # the sky, for as long as one looks at a sky; and down, slowly
    star = [x for k in range(1, 11) for x in (("state", "falling", k), ("wait", 0.06))] + [("state", "falling", 0)]
    script += [("state", "falling", 0), ("wait", 8.0)] + star + [("wait", 4.0), ("rate", "aurora", 200), ("rate", "wisps", 110), ("wait", 10.0), ("rate", "aurora", 360), ("rate", "wisps", 260), ("wait", 5.0)] + star + [("wait", 8.5)]
    script += [("cam", 210, 14.0), ("wait", 3.0), ("cam", 400, 12.0), ("rate", "wisps", 210)]
    # evening: the lamps
    Q, S = lamplighter()
    T, L = when(Q, S, "round")
    n = len(ROUND)
    script += act([(0.5, "play", "snowman", "blink"), (1.5, "play", "lamplighter", "round"), (1.6, "loop", "lamplighter", "rest"), (4.0, "play", "baker", "out"), (12.0, "play", "sledge", "ride"), (12.7, "sfx", "whoosh")]
                  + [x for k in (1, 2, 3) for x in ((1.5 + T[n + 2 * k - 1] + 0.8, "state", "fire%d" % k, 1), (1.5 + T[n + 2 * k - 1] + 0.95, "state", "lamp%d" % k, 1), (1.5 + T[n + 2 * k - 1] + 1.10, "state", "fire%d" % k, 2),
                                                    (1.5 + T[n + 2 * k - 1] + 1.15, "state", "lamp%d" % k, 2), (1.5 + T[n + 2 * k - 1] + 1.15, "sfx", "ding"))], 1.5 + L + 2.0)
    script += life(1, 2) + [("loop", "clock", "t1"), ("song",), ("wait", 2.0)]
    # a hare, and a carrot
    P, E = evening()
    T, L = when(P, E, "theft")
    ix = {k: v for v, k in enumerate(NAMES)}
    script += act([(0, "play", "snowman", "theft"), (0.1, "loop", "snowman", "munch"), (0.5 + T[ix["pop"]], "sfx", "pop"), (0.75 + T[ix["pop"]], "sfx", "thump")], L + 2.0)
    chew, sigh = [("play", "snowman", "chew"), ("wait", 6.0)], [("play", "snowman", "sigh"), ("wait", 6.0)]
    script += life(1, 1, chew) + sigh + [("loop", "clock", "t2")]
    # a look up the slope: the hut, the stag, and the string of torches
    script += [("cam", 214, 9.0), ("wait", 11.0), ("play", "snowman", "chew"), ("cam", 400, 8.0)] + life(1, 1, chew, sigh) + candle_("far2", 2) + [("loop", "clock", "t3")]
    # bells
    T, L = when(P, E, "bells")
    Z = lambda k, d=0.0: 0.45 + T[ix[k]] + d  # noqa: E731
    fly, M = FLIGHT, hero_poses()[2]
    down = fly + M["gone"] - 1.6
    script += act([
        (0.0, "sfx", "bells"), (0.2, "play", "snowman", "bells"), (0.3, "loop", "snowman", "lean"), (0.4, "play", "deer", "sky"), (0.6, "play", "singers", "sky"), (0.8, "play", "family", "sky"), (1.0, "play", "pond", "oops"),
        (1.1, "play", "baker", "sky"), (1.2, "play", "lamplighter", "sky"), (1.4, "play", "sledge", "sky"), (1.8, "play", "far", "cross"), (2.0, "sfx", "bells"), (3.4, "pan", 0, fly - 4.4), (5.5, "sfx", "bells"), (9.0, "sfx", "bells"), (fly - 3.0, "rate", "wisps", 120),
        # there he is; and he has seen
        (fly, "play", "team", "fly"), (fly + 1.0, "sfx", "bells"), (fly + 2.4, "rate", "wisps", 60), (fly + 5.0, "sfx", "bells"), (fly + M["hail"] + 0.4, "sfx", "hoho"), (fly + M["hail"] + 3.4, "sfx", "bells"), (fly + M["give"] - 2.0, "sfx", "bells"), (fly + M["drop"], "sfx", "whoosh"),
        (fly + M["drop"] + 2.6, "sfx", "hoho"), (fly + M["leave"], "sfx", "whoosh"), (fly + M["leave"] + 0.6, "sfx", "bells"), (fly + M["gone"] - 0.8, "sfx", "chime"),
        # he rides up and down in the wind: the camera does it
        *[(fly + M["near"] + 0.8 + 3.2 * k, "pan", 0 if k % 2 else 7, 3.0) for k in range(2 * int((M["leave"] - M["near"] - 1.6) / 6.4))],
        # and there it goes
        (down, "play", "parcel-sky", "fall"), (down, "play", "parcel", "fall"), (down + 1.7, "pan", 400, 7.0), (down + 2.0, "rate", "wisps", 210), (down + 8.90, "sfx", "thump"), (down + 10.35, "sfx", "knock"),
        (Z("fly1", -0.3), "sfx", "poof"), (Z("land"), "sfx", "ding"), (Z("glow2"), "sfx", "chime"), (Z("joy1"), "sfx", "bells"),
        # this one stays where it is
        (Z("flash"), "sfx", "ding"), (Z("tumble"), "sfx", "thump")], L + 1.0)
    purr = [("play", "snowman", "purr"), ("wait", 7.0)]
    script += [("loop", "parcel", "done"), ("loop", "clock", "t4"), ("song",), ("wait", 1.0)] + life(1, 1, purr, purr)
    # hush: one window after another
    script += [("mood", "hush", 8), ("wait", 2.0), ("loop", "pond", "slow"), ("loop", "singers", "quiet")]
    for k, g in enumerate(WINDOWS[1:-1]):
        script += candle_(g, 2) + [("wait", (3.0, 4.0, 3.0, 3.6, 3.0, 3.0)[k])]
        if k == 1:
            script += [("loop", "clock", "t5"), ("play", "snowman", "purr")]
        if k == 3:
            script += [("play", "curtain", "pass"), ("play", "lamplighter", "puff")]
    script += [("loop", "clock", "t6"), ("sfx", "ding"), ("wait", 2.2), ("sfx", "ding"), ("wait", 2.4)]
    # and the hare goes home; the lights in the north are left
    script += [("play", "snowman", "bye"), ("loop", "snowman", "alone"), ("wait", 5.5), ("play", "deer", "watch"), ("wait", 1.5)] + candle_("down", 2) + [("wait", 1.0), ("sfx", "bells"), ("play", "far", "cross"), ("wait", 2.0), ("play", "snowman", "doze"), ("wait", 1.0),
               ("rate", "wisps", 260), ("cam", 0, 24.0), ("wait", 6.0)] + star + [("wait", 2.0), ("rate", "aurora", 240), ("song",), ("rate", "aurora", 360)]
    script += [("fade", "out", 2.5), ("loop", "snowman", "idle"), ("loop", "pond", "round"), ("loop", "singers", "sing"), ("loop", "clock", "t0"), ("loop", "lamplighter", None), ("loop", "parcel", None), ("mood", "evening", 0.1)]
    script += [("state", "win-" + g, 0) for g in WINDOWS] + [("state", q % k, 0) for k in (1, 2, 3) for q in ("lamp%d", "fire%d")] + [("scene", "oak")]
    s.script = script
    want = down + 8.90 - 0.45
    assert abs(want - BOX) < 0.06, "BOX should be %.2f" % want


def footing(s):
    """What the snowman does to the snow he stands in: a long blue shadow away from the lamps, a drift at his foot."""
    w = s.win(SX - 40, SY - 14, 320, G + 240)
    X, Y = s.grid(w)
    d = ellipse(X, Y, (SX + 18, SY + 1.0), 40, 5.6, 4)
    s.paint(w, rgb8("#0a1236"), np.clip(aa(d, 7.0) * 0.62, 0, 1))
    d = ellipse(X, Y, (SX + 1, SY + 0.6), 23.5, 3.6)
    s.paint(w, rgb8("#070d2a"), aa(d, 2.4) * 0.75)


def world(s):
    sky(s)
    stars(s)
    moon(s)
    X, Y = s.grid()
    s.off_moon = s.down((np.hypot(X - MOON[0], Y - MOON[1]) > MOON[2] + 1).astype(np.float32)) > 0.9
    before = s.rgb.copy()
    clouds(s)
    mountains(s)
    s.open_sky = s.down((np.abs(s.rgb - before).max(-1) < 0.02).astype(np.float32)) > 0.9
    village(s)
    village2(s)
    finish(s)
    footing(s)


class Poses(int):
    """How many poses. The kit weighs a clip's colours by 2 / sqrt(poses) a pixel and pose, so forty poses of a snowman would take the
    whole palette from the picture he stands in: here a clip counts once, however long it is."""

    def __pow__(self, _):
        return float(self) * 0.75


def thrift(idx, tgt, pal, art, may, tol, lit=6.5, copy=12.0, reach=64, lam=3.0):
    """The kit's, with a measure for every pixel: tol (h, w)."""
    h, w = idx.shape
    v, t, m, t2, n = idx.reshape(-1), tgt.reshape(h * w, -1), may.reshape(-1), (tol * tol).reshape(-1).astype(np.float32), h * w
    e0 = ((t - pal[v]) ** 2).sum(1)
    offs = np.array([1, 2, 3, 4, 8] + [w * k + j for k in range(1, 7) for j in range(-4, 5)], np.int64)
    steps_ = np.arange(reach)
    back = -offs[:, None] + steps_[None] % offs[:, None]
    at = 0
    while at < n:
        r = min(reach, n - at)
        src = v[at + back[offs <= at][:, :r]]
        s = slice(at, at + r)
        same = src == v[s]
        d = ((t[s][None] - pal[src]) ** 2).sum(2)
        run = np.logical_and.accumulate(same | (m[s] & art[src] & ((d <= t2[s]) | (d <= e0[s] * 1.02))), 1)
        sc = np.cumsum(np.where(run, lit - np.where(same, 0, lam * np.maximum(d - e0[s], 0) / t2[s]), -1e9), 1) - copy
        b = int(sc.argmax()) if sc.size else 0
        if sc.size and sc.flat[b] > 0:
            o, ln = divmod(b, r)
            v[at:at + ln + 1] = src[o, :ln + 1]
            at += ln + 1
        else:
            at += 1
    return idx


class Town(F.Scene):
    """The kit's scene with an eye to the disk: a pixel takes the colour above it or beside it where that is very nearly as good
    as its own best (`calm`, oklab), less where the eye rests (`heavy`). After hearth.py's Calm."""
    calm, clipcalm = 0.045, 0.070

    def clip(self, name, win, fn, poses, *a, slides=None, near=None, **k):
        """slides: {pose: (another, pixels right, lines down)}: it is that one's figure, moved. near: {pose: the same}, which pose to
        look at for what may stay as it was (if not the one before)."""
        super().clip(name, win, fn, Poses(poses), *a, **k)
        self.clips_[-1].update(slides=slides or {}, near=near or {})

    def match(self, L, z, y0, x0, gain, flat=None):
        idx = super().match(L, z, y0, x0, gain, flat).astype(np.int32)
        ids, cen = self.table[z]
        look = np.zeros(256, np.int32) - 1
        look[ids] = np.arange(len(ids))
        h, w = L.shape[:2]
        plate = flat is not None
        k = (self.calm if plate else self.clipcalm) / np.sqrt(self.heavy[y0:y0 + h, x0:x0 + w])
        cur = look[idx]
        lim = np.sqrt(((L - cen[cur]) ** 2).sum(-1)) + k

        def better(A, a, b, m):
            return np.where(((A - cen[b]) ** 2).sum(-1) < m * m, b, a)
        for y in range(1, h):
            cur[y] = better(L[y], cur[y], cur[y - 1], lim[y])
        for x in range(1, w):
            cur[:, x] = better(L[:, x], cur[:, x], cur[:, x - 1], lim[:, x] * 0.8)
        return ids[cur]

    still = 0.045                                                         # how nearly right a figure's pixel may be left as the pose before had it
    lights = 0.050                                                        # the same, for the lights in the sky: along a line and down a column

    rough = 0.060                         # and for the rock and the woods (`wild`)
    wild = None

    def compile(self, verbose=True):
        """The kit's, and then two savings it has not: a figure's pixel that was nearly right in the pose before stays; and
        the northern lights repeat themselves where nobody can see that they do."""
        fine, self.thrift = self.thrift, 0.0                              # (its thrift() has one measure for all; ours one a pixel, and once is enough)
        super().compile(verbose)
        self.thrift = fine
        old = self.plate.copy()
        if fine:
            for q in self.runs:
                if q["name"] in ("aurora", "wisps"):
                    f = np.asarray(q["frames"], np.float32)[:, :, :3]
                    L = F.oklab(f).transpose(1, 0, 2).reshape(q["n"], -1) / math.sqrt(len(f))
                    L = L - L.mean(0)
                    L = L @ np.linalg.svd(L, full_matrices=False)[2][:7].T   # (what tells them apart is in a few numbers: quicker)
                    pal, art = np.zeros((256, L.shape[1]), np.float32), np.zeros(256, bool)
                    pal[q["start"]:q["start"] + q["n"]], art[q["start"]:q["start"] + q["n"]] = L, True
                    rows = np.flatnonzero(art[self.plate].any(1))
                    a, b = rows[0], rows[-1] + 1
                    p = self.plate[a:b].copy()
                    self.plate[a:b] = F.thrift(p, pal[p], pal, art, art[p], self.lights)
            lab, may = self.lab_(self.full), np.ones((self.h, 320), bool)
            for c in self.clips_:                                         # (who stands there is not in `full`)
                may[self.small(c["win"])] &= ~c["A"][0]
            tol = np.where(self.wild, self.rough, fine)                   # rock and needles hide what a wall or a face would show
            for z, y0, y1 in self.zone_rows():
                ids, cen = self.table[z]
                pal, art = np.zeros((256, cen.shape[1]), np.float32), np.zeros(256, bool)
                pal[ids], art[ids] = cen, True
                p = self.plate[y0:y1].copy()
                self.plate[y0:y1] = thrift(p, lab[y0:y1], pal, art, art[p] & may[y0:y1], tol[y0:y1])
        for c in self.clips_:
            sw = self.small(c["win"])
            was, now = old[sw], self.plate[sw]
            px = c["px"]
            home = px[0] == was
            for k in range(len(px)):
                px[k] = np.where((px[k] == was) & home, now, px[k])
            for z, y0, y1 in self.zone_rows():
                r0, r1 = max(y0, sw[0].start) - sw[0].start, min(y1, sw[0].stop) - sw[0].start
                if r1 <= r0:
                    continue
                ids, cen = self.table[z]
                pal, art = np.zeros((256, cen.shape[1]), np.float32), np.zeros(256, bool)
                pal[ids], art[ids] = cen, True
                hv = self.still / np.sqrt(np.maximum(1.0, self.heavy[sw][r0:r1] / 2.0))
                for k in range(1, len(px)):
                    L = self.lab_(c["F"][k])[r0:r1]
                    b, dx, dy = c["near"].get(k, (k - 1, 0, 0))
                    a = np.roll(px[b], (dy, dx), (0, 1))[r0:r1]
                    ok = c["A"][k][r0:r1] & art[a] & (((L - pal[a]) ** 2).sum(-1) < hv * hv)
                    px[k][r0:r1] = np.where(ok, a, px[k][r0:r1])
            h, w = px[0].shape
            for k, (b, dx, dy) in c["slides"].items():
                ys, xs = np.nonzero(c["A"][b])
                y, x = ys + dy, xs + dx
                m = (y >= 0) & (y < h) & (x >= 0) & (x < w)
                if c["free"] is not None:
                    m[m] = c["free"][sw][y[m], x[m]]
                px[k] = px[0]
                px[k][y[m], x[m]] = px[b][ys[m], xs[m]]


def raw(s, path, line=None, scale=3, crop=None):
    """The painting before it is given its colours: quick."""
    a = np.clip(s.down(s.rgb), 0, 1)
    if crop:
        a = a[int(crop[1] / 1.2):int(crop[3] / 1.2), int(crop[0]):int(crop[2])]
    elif line is not None:
        a = a[line:line + 200]
    im = Image.fromarray((a * 255).astype(np.uint8))
    im.resize((im.size[0] * scale, int(im.size[1] * scale * 1.2)), Image.NEAREST).save(path)


def scene():
    return Town("town", 600, split=(170, 400), art=(50, 78, 96), runs=(18, 109, 90))


def build():
    s = scene()
    world(s)
    light(s)
    X, Y = s.grid()
    # where the eye rests its colours come first: the tree, the pond, the faces; and red, gold and white for what falls past the mountains
    s.heavy = 1.0 + 1.4 * s.down(aa(icefield(X, Y)) + np.exp(-(np.hypot((X - 153) / 32, (Y - G - 118) / 50)) ** 4)) + 0.9 * s.down(np.clip(warmth(X, Y), 0, 1))
    s.heavy[s.small(s.win(222, G + 150, 266, G + 186))] = 4.0
    s.heavy[s.small(s.win(226, 92, 262, 132))] = 4.0
    s.heavy[s.small(s.win(44, G + 40, 60, G + 108))] = 3.0
    s.heavy[s.small(s.win(84, G + 104, 124, G + 126))] = 3.0
    s.heavy[170:400] = 0.7
    s.heavy[:170] = np.maximum(s.heavy[:170], 1.8)
    s.heavy[180:330] = np.maximum(s.heavy[180:330], 1.4 * (s.down(s.rgb)[180:330].std(-1) < 0.17))
    s.heavy[s.small(s.win(264, 384, 304, 420))] = 7.0                      # the hut's windows, up there
    s.heavy[s.small(s.win(204, 232, 306, G))] = np.maximum(s.heavy[s.small(s.win(204, 232, 306, G))], 1.0)
    s.heavy[s.small(s.win(206, G + 204, 232, G + 224))] = 6.0            # a carrot
    s.dither = 0.0
    s.thrift = 0.035
    s.flat[s.small(s.win(150, G + 150, 320, G + 240))] = True              # where things pass: calm, and cheap to put back
    s.flat |= s.down((np.hypot(X - MOON[0], Y - MOON[1]) < MOON[2]).astype(np.float32)) > 0.5
    s.wild = np.zeros((600, 320), bool)
    s.wild[200:400] = True
    s.wild[400:452] = True
    s.wild[s.small(s.win(262, 380, 308, 424))] = False                    # the hut
    s.wild[s.small(s.win(66, 408, 92, 446))] = False                      # the stag
    s.wild[s.small(s.win(36, G - 2, 64, G + 62))] = False                 # the steeple
    s.wild[s.small(s.win(120, G + 24, 320, G + 62))] = False              # the upper village
    s.wild[s.small(s.win(0, G + 66, 44, G + 240))] = True
    s.wild[s.small(s.win(288, G + 128, 320, G + 240))] = True
    alive(s)
    m = np.zeros((600, 320), bool)
    m[256:596] = True
    m &= s.down((noise(X, Y, (9, 46), 31) > 0.40).astype(np.float32)) > 0.5  # no flake falls the whole way down one string
    s.snow("snow", m, layers=((70, 1, 2, 0.72),), n=6, ms=95, backs=2, slant=0.10, tol=0.022)
    m = m.copy()
    m[:408] = False
    s.snow("big", m, layers=((14.0, 2, 3, 0.95),), n=5, ms=80, backs=2, slant=0.16, tol=0.04, seed=5, zone="low")
    s.view("sky", 0)
    s.view("mountains", 200)
    s.view("town", 400)
    if "plate" in sys.argv:
        return s
    players(s)
    story(s)
    return s


def stats(s):
    import zlib
    for c in s.clips_:
        px = c["px"]
        z = len(zlib.compress(np.concatenate([(px[k] ^ px[k - 1]) for k in range(len(px))]).tobytes(), 9))
        sw = s.small(c["win"])
        spr, cols = 0, []
        for k in range(len(px)):                                         # the same as sprites: what is not the home picture, column by column
            m = px[k] != px[0]
            cols.append(np.where(m, px[k], 0).astype(np.uint8)[m.any(1)][:, m.any(0)].tobytes() if m.any() else b"")
        spr = len(zlib.compress(b"".join(cols), 9))
        print("  %-8s %6d bytes by xor, %6d as sprites over the home picture, %d px" % (c["name"], z, spr, sum(int((px[k] != px[k - 1]).sum()) for k in range(1, len(px)))))
        for nm, q in c["seqs"].items():
            st = [int((px[a[0]] != px[b[0]]).sum()) for a, b in zip([(0, 0)] + q[:-1], q)]
            print("      %-8s %5.1f s  %s" % (nm, sum(b for _, b in q) / 1000.0, " ".join(str(v) for v in st)))
    print("  plate %d" % len(zlib.compress(s.plate.tobytes(), 9)))


if __name__ == "__main__":
    if "raw" in sys.argv:
        s = scene()
        world(s)
        for k in (0, 200, 400):
            raw(s, TMP + "/raw%d.png" % k, k)
    elif "plate" in sys.argv:
        import zlib
        s = build()
        s.compile(False)
        z = lambda a: len(zlib.compress(a.tobytes(), 9))  # noqa: E731
        print(s.calm, s.dither, z(s.plate), z(s.plate[:170]), z(s.plate[170:400]), z(s.plate[400:]))
        for k in (0, 200, 400):
            s.sheet(TMP + "/plate%d.png" % k, [dict(line=k, sec=1)], 1)
    elif "look" in sys.argv:
        s = build()
        s.compile()
        import json
        json.dump(s.bake(), open(TMP + "/town.json", "w"))
        stats(s)
        LIT = {q % k: 2 for k in (1, 2, 3) for q in ("lamp%d", "fire%d")}
        for k in (0, 100, 200, 300, 400):
            s.sheet(TMP + "/look%d.png" % k, [dict(line=k, sec=1, states=LIT)], 1)
        s.sheet(TMP + "/moods.png", [dict(line=400, sec=1), dict(line=400, sec=2, mood=1, states=dict(LIT, **{"win-" + g: 2 for g in WINDOWS[:6]}))], 2, 2)
        N = {c["name"]: c for c in s.clips_}
        for c in s.clips_:
            w = s.small(c["win"])
            y0, y1, x0, x1 = w[0].start * 1.2, w[0].stop * 1.2, w[1].start, w[1].stop
            k = c["poses"]
            z = 1 if k > 30 or x1 - x0 > 200 else 2
            s.sheet(TMP + "/clip-%s.png" % c["name"], [dict(crop=(x0, y0, x1, y1), poses={c["name"]: q}, states=LIT) for q in range(k)], max(1, int(1900 // ((x1 - x0) * z + 6))), z)
    else:
        build().save()
