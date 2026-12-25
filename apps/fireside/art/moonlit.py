#!/usr/bin/env python3
"""BY THE WINDOW - a FIRESIDE scene: amber fire against a big cold blue window.

How it is painted: every surface keeps its own colour and which way it faces (class G), and then ONE set of lamps
lights the lot - the fire at the left, the moonlit window behind, the tree at the right. The room itself is a
small ray cast: a floor, a log wall, a stone chimney breast standing at an angle, seen by a pinhole camera.

Others may want: mrs(), cat(), mouse(), santa() and santahead(), deer(), sleigh(), tree(), room(), valley(). Each figure takes
(X, Y, pose) and answers (rgb, alpha); flat() makes pixel art of its poses, so that a step costs edges and not every pixel.

moonlit.py                      builds it, out/moonlit.json and .png
moonlit.py shots DIR            the same into DIR, and sheets of the views, the faces and the clips to look at
moonlit.py look DIR [room]      the painting before the compiler, in seconds
moonlit.py faces|rock|cat|mouse|santa|deer DIR      a figure's poses by themselves
"""
import math
import os
import sys

import firekit as F
import numpy as np
from firekit import ASPECT, SS, TAU, aa, along, box, cells, circle, curve, ellipse, fbm, grain, hash2, lerp, line, noise, pil, poly, ramp, rgb8, seg, smooth, steps, taper, turned

C = rgb8


# ============================================================================ surfaces and lamps ==
class G:
    """What is painted in a window: colour, facing, coverage; lit afterwards. Every shape works in its own
    little rectangle, so forty of them make a figure in no time."""

    def __init__(g, X, Y):
        g.X, g.Y = X, Y
        g.x0, g.y0, g.dx, g.dy = float(X[0, 0]), float(Y[0, 0]), 1 / SS, ASPECT / SS
        g.alb = np.zeros(X.shape + (3,), np.float32)
        g.n = np.zeros(X.shape + (3,), np.float32)
        g.n[..., 2] = 1
        g.al, g.em = np.zeros(X.shape, np.float32), np.zeros(X.shape + (3,), np.float32)
        g.ao, g.sp = np.ones(X.shape, np.float32), np.zeros(X.shape, np.float32)

    def sl(g, x0, y0, x1, y1, m=4):
        h, w = g.X.shape
        a, b = int((x0 - m - g.x0) / g.dx), int((x1 + m - g.x0) / g.dx) + 1
        c, d = int((y0 - m - g.y0) / g.dy), int((y1 + m - g.y0) / g.dy) + 1
        return slice(max(c, 0), max(min(d, h), 0)), slice(max(a, 0), max(min(b, w), 0))

    def around(g, pts, m=4):
        p = np.asarray(pts, np.float32)
        return g.sl(p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max(), m)

    def put(g, sl, d, alb, r=5.0, flat=0.0, bump=None, ol=0.8, line=None, sp=0.0, em=None, tilt=(0, 0), a=None, tone=1.0, ao=1.0):
        """d: distance field on sl. alb: a colour, or an array. r: the shoulder's radius; bump: heights added;
        ol: width of the outline, `line` its colour (default: the own colour, very dark). em: light of its own."""
        if d.size == 0:
            return
        alb = C(alb) if isinstance(alb, str) else np.asarray(alb, np.float32)
        if ol:
            o = (aa(d - ol) if a is None else aa(d - ol) * a)[..., None]
            lc = (alb if alb.ndim == 1 else alb.mean((0, 1))) * 0.16 + np.array([0.03, 0.012, 0.02]) if line is None else C(line) if isinstance(line, str) else np.asarray(line)
            g.alb[sl] = g.alb[sl] * (1 - o) + lc * o
            g.em[sl] *= 1 - o
            g.sp[sl] *= 1 - o[..., 0]
            g.ao[sl] = g.ao[sl] * (1 - o[..., 0]) + o[..., 0]
            g.al[sl] = np.maximum(g.al[sl], o[..., 0])
        h = np.sqrt(np.clip(1 - (1 + np.clip(d, -r, 0) / r) ** 2, 0, 1)) * r * (1 - flat)
        if bump is not None:
            h = h + bump
        if min(h.shape) < 2:
            return
        gy, gx = np.gradient(h, g.dy, g.dx)
        n = np.stack([-gx + tilt[0], -gy + tilt[1], np.ones_like(gx)], -1)
        n /= np.sqrt((n * n).sum(-1, keepdims=True))
        c = (aa(d) if a is None else aa(d) * a)[..., None]
        g.alb[sl] = g.alb[sl] * (1 - c) + alb * tone * c
        g.n[sl] = g.n[sl] * (1 - c) + n * c
        g.em[sl] = g.em[sl] * (1 - c) + (0 if em is None else (C(em) if isinstance(em, str) else em)) * c
        g.sp[sl] = g.sp[sl] * (1 - c[..., 0]) + sp * c[..., 0]
        g.ao[sl] = g.ao[sl] * (1 - c[..., 0]) + ao * c[..., 0]
        g.al[sl] = np.maximum(g.al[sl], c[..., 0])

    def tint(g, sl, a, alb):
        """Paint a colour on what is there; its form stays."""
        alb = C(alb) if isinstance(alb, str) else np.asarray(alb, np.float32)
        a = np.clip(a, 0, 1)[..., None]
        g.alb[sl] = g.alb[sl] * (1 - a) + alb * a

    def blob(g, pts, alb, n=6, smooth_=True, **k):
        q = curve(pts, n, closed=True) if smooth_ else pts
        sl = g.around(q)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = poly(X, Y, q)
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def limb(g, pts, rs, alb, **k):
        """A tapering tube along pts with a radius at each."""
        m = max(rs) + 3
        sl = g.around(pts, m)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = None
        for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:]):
            q = taper(X, Y, a, b, ra, rb)
            d = q if d is None else np.minimum(d, q)
        k.setdefault("r", max(rs))
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def ell(g, c, a, b, alb, turn=0, **k):
        m = max(a, b)
        sl = g.sl(c[0] - m, c[1] - m, c[0] + m, c[1] + m)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = ellipse(X, Y, c, a, b, turn)
        k.setdefault("r", min(a, b))
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def stroke(g, pts, w, col, a=1.0):
        """A drawn line on what is there."""
        sl = g.around(pts, w + 2)
        X, Y = g.X[sl], g.Y[sl]
        if X.size:
            g.tint(sl, aa(line(X, Y, pts) - w) * a, col)

    def dark(g, pts, k=0.6, soft=5.0, off=(0, 0), curve_=True):
        """Shade cast on what is there by a shape."""
        q = [(p[0] + off[0], p[1] + off[1]) for p in (curve(pts, 5, closed=True) if curve_ else pts)]
        sl = g.around(q, soft)
        X, Y = g.X[sl], g.Y[sl]
        if X.size:
            g.ao[sl] *= 1 - k * np.clip(0.5 - poly(X, Y, q) / soft, 0, 1)

    def lit(g, lamps, amb, cel=0):
        """lamps: (place (x, y, z toward us) in units, colour, reach, wrap) or, reach None, a far one by its direction."""
        t = np.zeros_like(g.alb) + np.asarray(amb, np.float32)
        spec = np.zeros_like(g.alb)
        for p, col, reach, wrap in lamps:
            col = np.asarray(col, np.float32)
            if reach is None:
                L = np.array(p, np.float32) / np.linalg.norm(p)
                L, fall = np.broadcast_to(L, g.n.shape), 1.0
            else:
                L = np.stack([p[0] - g.X, p[1] - g.Y, np.full(g.X.shape, p[2], np.float32)], -1)
                q = np.sqrt((L * L).sum(-1, keepdims=True))
                L, fall = L / q, 1 / (1 + (q[..., 0] / reach) ** 2)
            k = np.clip(((g.n * L).sum(-1) + wrap) / (1 + wrap), 0, 1) * fall
            if cel:
                k = np.round(k * cel) / cel
            t += col * k[..., None]
            H = L + np.array([0, 0, 1], np.float32)
            H = H / np.sqrt((H * H).sum(-1, keepdims=True))
            spec += col * (np.clip((g.n * H).sum(-1), 0, 1) ** 24 * fall)[..., None]
        c = g.alb * t * g.ao[..., None] + spec * g.sp[..., None] + g.em
        return shoulder(c), g.al


def shoulder(c):
    """Bright light rolls off instead of clipping."""
    c = np.maximum(c, 0)
    return np.where(c > 0.7, 0.7 + 0.3 * (1 - np.exp(-(c - 0.7) / 0.3)), c).astype(np.float32)


# ================================================================================ the camera ==
FOC, EYE, HX, HY = 300.0, 130.0, 160.0, 585.0         # focal length in units, eye height in cm, the horizon


def P3(x, y, z):
    """cm (right, up, away) -> units on the glass."""
    return HX + FOC * x / z, HY - FOC * (y - EYE) / z


FA, FB = np.array([-125.0, 470.0]), np.array([-164.0, 307.0])          # the chimney breast's foot: far corner, near end (x, z)
FD = (FB - FA) / np.linalg.norm(FB - FA)
FN = np.array([-FD[1], FD[0]])
FN = FN if FN[0] > 0 else -FN                                          # it faces right, and a little to us
WS, WZ = 0.13, 560.0                                                   # the back wall: z = WZ - WS x
OPEN = (24.0, 130.0, 12.0, 100.0)                                      # the fire's mouth: u0, u1 (from the far corner), v0, v1


def onbreast(u, v, out=0.0):
    p = FA + FD * u + FN * out
    return P3(p[0], v, p[1])


SCONCE = (170.0, 204.0, WZ - WS * 170.0 - 20.0)                        # a little lamp on the wall, right of the curtain


def onwall(x, v, out=0.0):
    z = WZ - WS * x - out
    return P3(x, v, z)


WX0, WX1, WV0, WV1 = -122.0, 128.0, 94.0, 300.0                        # the window's hole in the wall (x, height)
COLS, ROWS = 4, 4

FIRE = np.array([FA[0] + FD[0] * 78 + FN[0] * 26, 46.0, FA[1] + FD[1] * 78 + FN[1] * 26])
WARM, MOON = np.array([1.62, 0.98, 0.46]), np.array([0.30, 0.52, 1.0])


def wood(U, V, cols, seed=0, scale=1.0, lo=0.0, hi=1.0, knots=0.5, n=5):
    t = grain(U, V, seed, scale, knots)
    return ramp(cols, lo + (hi - lo) * steps(t, n, 0.3))


PINE = ["#3a1c0c", "#6a3616", "#96541f", "#b8702c", "#cf8a3c"]
FLOOR = ["#30160a", "#5a2c12", "#844618", "#a05c24", "#b87030"]
OAK = ["#1c0c06", "#3c1c0c", "#5c2e12", "#7c441c", "#96582a"]


def room(s):
    """The room without anybody in it: rays from the eye, the nearest thing they meet, its colour, its facing, the light."""
    w = s.win(0, 446, 320, 720)
    X, Y = s.grid(w)
    dx, dy = (X - HX) / FOC, -(Y - HY) / FOC
    T = np.full(X.shape, 1e6, np.float32)
    alb, N = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape + (3,), np.float32)
    ao, em = np.ones(X.shape, np.float32), np.zeros(X.shape + (3,), np.float32)

    # ---- the floor: planks running to the window
    t = np.where(dy < -1e-4, -EYE / np.minimum(dy, -1e-4), 1e6)
    fx, fz = dx * t, t
    m = t < 2000
    wd = 23.0
    j = np.floor((fx + 0.13 * fz) / wd)
    u, v = fz + hash2(j, 0, 3) * 300, np.mod(fx + 0.13 * fz, wd)
    c = wood(u, v + j * 40, FLOOR, 5, 2.6, 0.36, 0.78, 0.4, 3) * (0.82 + 0.36 * hash2(j, 0, 1))[..., None]
    pix = t / FOC                                                      # one unit on the glass, in cm there
    edge = np.minimum(v, wd - v)
    end = np.abs(np.mod(u, 210.0) - 105)
    joint = np.maximum(aa(edge - 0.55 * pix - 0.3, 0.8 * pix), aa((end - 0.8) / 1.0, 1.2) * (edge > 0.5))
    lip = aa(np.abs(v - 1.6 - pix) - 0.5 * pix, pix)
    c = c * (1 - 0.72 * joint[..., None]) * (1 + 0.28 * lip[..., None])
    peg = np.hypot((np.abs(end - 9)), np.minimum(np.abs(v - 5), np.abs(v - 18)))
    c = c * (1 - 0.45 * aa(peg - 1.6, 1.5)[..., None])
    n = np.stack([(np.clip((v - wd / 2) / wd * 2, -1, 1) ** 3) * 0.35, np.ones_like(X), 0 * X], -1)
    T, alb, N = np.where(m, t, T), np.where(m[..., None], c, alb), np.where(m[..., None], n, N)

    # ---- the back wall: round logs, chinked
    t = WZ / (1 + WS * dx)
    x, vv = dx * t, EYE + dy * t
    m = (t < T) & (vv > 0)
    dia = 38.0
    j = np.floor((vv - 6) / dia)
    q = (np.mod(vv - 6, dia) / dia * 2 - 1)
    q = q + 0.07 * np.sin(x / 47.0 + j * 2.1)
    r = np.clip(np.abs(q) / 0.77, 0, 1)
    up = np.clip(q / 0.77, -0.98, 0.98)
    c = wood(x + j * 131, np.arcsin(np.clip(up, -1, 1)) * 13 + j * 53, PINE, 8, 1.9, 0.30, 0.86, 0.35) * (0.80 + 0.35 * hash2(j, 1, 4))[..., None]
    crack = aa(np.abs(q + 0.18 + 0.12 * np.sin(x / 23 + j)) - 0.05, 0.08) * (hash2(j, np.floor(x / 90.0 + hash2(j, 2, 2)), 9) > 0.45) * smooth(0.5, 0.3, np.abs(np.mod(x / 90 + hash2(j, 2, 2), 1) - 0.5))
    c = c * (1 - 0.6 * crack[..., None])
    ch = np.abs(q) > 0.77
    c = np.where(ch[..., None], C("#e2caa4") * (0.76 + 0.32 * noise(x, vv, (11, 4), 2))[..., None], c)
    wn = np.array([-WS, 0, -1.0]) / math.hypot(WS, 1)
    n = np.stack([wn[0] * np.sqrt(1 - up * up), np.where(ch, 0.0, up), wn[2] * np.sqrt(1 - up * up)], -1)
    a = np.where(ch, 0.62 * smooth(0.76, 0.90, np.abs(q)) + 0.32, (1 - 0.62 * r ** 5) * (1 + 0.22 * np.exp(-((up - 0.15) / 0.3) ** 2)))
    T, alb, N, ao = np.where(m, t, T), np.where(m[..., None], c, alb), np.where(m[..., None], n, N), np.where(m, a, ao)
    wallu, wallv = x, vv
    onw = m.copy()

    # ---- the chimney breast: river stones; its mouth, arched, with a ring of dressed ones; what is in it
    def breast(out):
        t = (FA @ FN + out) / (dx * FN[0] + FN[1])
        return t, (dx * t - FA[0]) * FD[0] + (t - FA[1]) * FD[1], EYE + dy * t
    t, u, v = breast(0.0)
    m = (t > 0) & (t < T) & (u > 0) & (v > 0)
    uc, half = (OPEN[0] + OPEN[1]) / 2, (OPEN[1] - OPEN[0]) / 2
    crown = OPEN[3] - 15 * ((u - uc) / half) ** 2
    od = np.maximum(np.abs(u - uc) - half, v - crown)
    arch = (od > 0) & (od < 15)
    d1, d2, k = cells(u + 5 * noise(u, v, 14, 4), v + 40 + 4 * noise(u, v, 12, 9), (27, 20), 12, 0.75)
    e = d2 - d1
    ang = np.arctan2(v - 40, (u - uc) * 0.62)
    seg_ = np.where(v > 62, np.floor((ang + 0.2) / 0.262), np.floor(v / 17.0) + 40 + 20 * (u > uc))
    f = np.where(v > 62, np.mod((ang + 0.2) / 0.262, 1.0), np.mod(v / 17.0, 1.0))
    ea = np.minimum(np.minimum(f, 1 - f) * 1.5, np.minimum(od, 15 - od) / 11.0)
    e, k = np.where(arch, ea * 0.9 + 0.03, np.where(od < 21, np.minimum(e, np.maximum(od - 15, 0) / 13), e)), np.where(arch, hash2(seg_, 3, 7), k)
    h = 8.0 * np.sqrt(np.clip(1 - (1 - np.clip((e - 0.06) / 0.5, 0, 1)) ** 2, 0, 1)) + 1.6 * fbm(u, v, 9, 6, 3)
    mort = e < 0.085
    hue = ramp(["#5e5260", "#94806e", "#a88e74", "#6e6876", "#9a7258", "#b89e80", "#7c7068"], k)
    c = hue * (0.80 + 0.36 * steps(fbm(u, v, 13, 6, 3), 4, 0.4))[..., None]
    c = np.where(mort[..., None], C("#46352c"), c)
    gy, gx = np.gradient(h, ASPECT / SS, 1 / SS)
    n3 = np.stack([FN[0] + FD[0] * gx * 0.9, gy * 0.9, FN[1] + FD[1] * gx * 0.9], -1)
    n3 /= np.sqrt((n3 * n3).sum(-1, keepdims=True))
    a = np.where(mort, 0.5, 1.0)
    T, alb, N, ao = np.where(m, t, T), np.where(m[..., None], c, alb), np.where(m[..., None], n3, N), np.where(m, a, ao)
    onb = m & (od > 0)
    mouth = m & (od <= 0)
    s.mouth, s.roomwin = mouth, w                                                    # master mask of the opening
    glowin = np.zeros(X.shape, np.float32)
    bricks = lambda a_, b_, sd: 0.75 + 0.5 * hash2(np.floor(a_ / 17 + 0.5 * np.mod(np.floor(b_ / 9), 2)), np.floor(b_ / 9), sd)  # noqa: E731
    t2, u2, v2 = breast(-46.0)
    for tt, a_, b_, nn, lum in ((t2, u2, v2, FN, 1.0), ((OPEN[1] + FA @ FD) / (dx * FD[0] + FD[1]), None, None, -FD, 1.0), ((OPEN[2] - EYE) / np.minimum(dy, -1e-4), None, None, None, 0.7)):
        pv = EYE + dy * tt
        pu = (dx * tt - FA[0]) * FD[0] + (tt - FA[1]) * FD[1]
        po = (dx * tt - FA[0]) * FN[0] + (tt - FA[1]) * FN[1]
        if nn is FN:
            in_ = mouth & (pu < OPEN[1]) & (pv > OPEN[2])
            tex = bricks(pu, pv, 1) * (1 - 0.5 * (np.minimum(np.mod(pv, 9), np.mod(pu + 8.5 * np.mod(np.floor(pv / 9), 2), 17)) < 1.3))
        elif nn is not None:
            in_ = mouth & (po > -46) & (pv > OPEN[2]) & (po < 0)
            tex = bricks(po, pv, 2) * (1 - 0.5 * (np.minimum(np.mod(pv, 9), np.mod(po + 8.5 * np.mod(np.floor(pv / 9), 2), 17)) < 1.3))
        else:
            in_, tex = mouth & (po > -46) & (po < 0) & (pu < OPEN[1]) & (pu > OPEN[0]), 0.6 + 0.6 * noise(pu, po, 6, 3)
        q = np.exp(-(((pu - uc) / 50) ** 2 + ((pv - 28) / 34) ** 2)) * lum
        em = np.where(in_[..., None], ramp(["#0c0404", "#2a0c06", "#6a2208", "#b84a10", "#e88a28"], 0.10 + q * (0.62 + 0.38 * tex)) * (0.55 + 0.45 * tex)[..., None], em)
    alb = np.where(mouth[..., None], 0, alb)
    # hearth stone: a raised slab
    t, u, v = breast(46.0)
    m = (t > 0) & (t < T) & (v > 0) & (v < 13) & (u > -9)
    sl_ = np.minimum(np.mod(u + 9, 46), 46 - np.mod(u + 9, 46))
    tex = (0.8 + 0.4 * fbm(u, v, 9, 21, 3)) * (1 - 0.6 * (sl_ < 1.2)) * (1 - 0.55 * smooth(3, 0, v)) * (1 + 0.5 * smooth(10.5, 12, v))
    T, N, ao = np.where(m, t, T), np.where(m[..., None], np.array([FN[0], 0.1, FN[1]], np.float32), N), np.where(m, 1, ao)
    alb, em, onb = np.where(m[..., None], C("#8a7468") * tex[..., None], alb), np.where(m[..., None], 0, em), onb & ~m
    slab = m
    t = (13 - EYE) / np.minimum(dy, -1e-4)
    u, o = (dx * t - FA[0]) * FD[0] + (t - FA[1]) * FD[1], (dx * t - FA[0]) * FN[0] + (t - FA[1]) * FN[1]
    m = (t < T + 1) & (u > -9) & (o > 0) & (o < 46) & (dy < 0)
    sl_ = np.minimum(np.mod(u + 9, 46), 46 - np.mod(u + 9, 46))
    tex = (0.78 + 0.4 * fbm(u, o, 12, 22, 3)) * (1 - 0.6 * (sl_ < 1.0))
    T, N = np.where(m, t, T), np.where(m[..., None], np.array([0, 1, 0], np.float32), N)
    alb, em, onb = np.where(m[..., None], C("#9a8474") * tex[..., None], alb), np.where(m[..., None], 0, em), onb & ~m
    ao = np.where(m, 0.55 + 0.45 * smooth(0, 7, o), ao)
    slab |= m
    # the mantel: one hewn oak beam
    t, u, v = breast(24.0)
    ev = 1.3 * (noise(u, 0 * u, 17, 3) - 0.5) * 2
    m = (t > 0) & (v > 127 + ev) & (v < 145 + ev * 0.6) & (u > -12)
    q = np.clip((v - 136) / 9, -1, 1)
    c = wood(u, v * 1.3, OAK, 31, 1.3, 0.25, 1.0)
    T, alb = np.where(m, t, T), np.where(m[..., None], c, alb)
    N = np.where(m[..., None], np.stack([FN[0] + 0 * q, 0.9 * np.sign(q) * np.abs(q) ** 3, FN[1] + 0 * q], -1), N)
    em, ao, onb = np.where(m[..., None], 0, em), np.where(m, 1, ao), onb & ~m
    beam = m
    t, u, v = breast(0.0)
    ao = np.where(onb, ao * (1 - 0.55 * smooth(108, 126, v) * (v < 135)), ao)

    # ---- light
    Px, Py, Pz = dx * T, EYE + dy * T, T
    N /= np.maximum(np.sqrt((N * N).sum(-1, keepdims=True)), 1e-6)
    t = np.array([0.150, 0.080, 0.088]) * (1 + 0.9 * np.clip(N[..., 1], -0.8, 1) * onw)[..., None]
    fireI = lamp3(N, Px, Py, Pz, FIRE, 200.0, 0.25) * (1 - 0.72 * onb * smooth(112, 165, np.maximum(Py, 0))) * (1 - 0.45 * beam)
    t += WARM * (fireI * 1.35)[..., None]
    t += np.array([1.0, 0.62, 0.30]) * (0.55 * lamp3(N, Px, Py, Pz, (170, 150, 400), 95.0, 0.3))[..., None]
    # a lamp on the wall by the tree: it grazes the logs, and one sees how round they are
    t += np.array([1.5, 0.92, 0.42]) * (1.25 * lamp3(N, Px, Py, Pz, SCONCE, 46.0, 0.22))[..., None]
    # the window's blue: soft light from all of it near the wall, and the moon's own panes on the floor
    soft = lamp3(N, Px, Py, Pz, (0, 180, WZ - 8), 150.0, 0.1) * (~onw)
    t += MOON * (0.42 * soft)[..., None]
    md = np.array([-0.42, 0.80, 1.0])
    k = (WZ - Pz - WS * Px) / (md[2] + WS * md[0])
    hx, hv = Px + md[0] * k, Py + md[1] * k
    pw, ph = (WX1 - WX0) / COLS, (WV1 - WV0) / ROWS
    lit = (hx > WX0) & (hx < WX1) & (hv > WV0) & (hv < WV1)
    bars = np.minimum(np.abs(np.mod(hx - WX0 + pw / 2, pw) - pw / 2), np.abs(np.mod(hv - WV0 + ph / 2, ph) - ph / 2))
    t += MOON * (0.34 * lit * smooth(2, 7, bars) * (Py < 2) * (~onw))[..., None]
    # corners fall away
    t *= (1 - 0.50 * smooth(120, 250, np.hypot((X - 150) * 0.9, (Y - 610) * 1.25)))[..., None]
    s.lum = t * ao[..., None]
    s.paint(w, shoulder(alb * t * ao[..., None] + em))
    s.wall = (wallu, wallv, onw)
    s.maps["fire"][w] = np.clip(fireI * 1.5, 0, 1)
    s.floor = (fx, fz, T)


def lamp3(N, x, y, z, p, reach, wrap):
    L = np.stack([p[0] - x, p[1] - y, p[2] - z], -1)
    q = np.sqrt((L * L).sum(-1, keepdims=True))
    return (np.clip(((N * (L / q)).sum(-1) + wrap) / (1 + wrap), 0, 1) / (1 + (q[..., 0] / reach) ** 2)).astype(np.float32)


# ============================================================================== the window ==
def valley(X, Y, moon=(114.5, 550.0), mr=10.8):
    """What lies outside: a frozen lake in the moonlight, a village, the hills. Units of the glass."""
    c = ramp(["#0c1540", "#162a68", "#284c94", "#4a78ba"], steps(np.clip((Y - 506) / 74, 0, 1), 4, 0.02))
    q = np.hypot(X - moon[0], Y - moon[1])
    c = c + (1 - c) * (np.array([0.50, 0.66, 0.95]) * (0.72 * steps(np.clip(1 - np.maximum(q - mr, 0) / 26, 0, 1) ** 1.5, 5, 0.05))[..., None])
    st = hash2(np.floor(X / 1.0), np.floor(Y / 1.2), 5)
    c = np.where(((st > 0.988) & (Y < 560) & (q > 22))[..., None], C("#c8dcff") * (0.55 + 0.45 * np.mod(st * 991, 1))[..., None], c)
    d = q - mr
    cr = fbm(X, Y, 8, 12, 3)
    c = lerp(c, ramp(["#c4cfe6", "#dfe5ee", "#f4f3ec", "#fffcf0"], 0.62 - 0.5 * smooth(0.5, 0.75, cr) + 0.45 * (X - moon[0] - 0.7 * (Y - moon[1])) / mr), aa(d))
    # far mountains, their snow lit on the moon's side
    def ridge(y0, amp, cell, seed, lit_, dark_, haze):
        nonlocal c
        h = y0 - amp * (np.abs(noise(X, 0 * X, cell, seed) - 0.5) * 2 + 0.35 * noise(X, 0 * X, cell / 3.7, seed + 1) + 0.12 * noise(X, 0 * X, cell / 9, seed + 2))
        # facets: each peak has a lit side and a dark one, and the line between them wanders down from the top
        wob = X + 5.0 * (fbm(X, Y, (9, 6), seed + 4, 3) - 0.5) + 0.35 * (Y - h) * (hash2(np.floor(X / cell), 0, seed + 5) - 0.3)
        g = (noise(wob + 1.0, 0 * X, cell, seed) - noise(wob - 1.0, 0 * X, cell, seed)) * np.sign(noise(wob, 0 * X, cell, seed) - 0.5) * cell
        f = np.clip(0.55 - 0.30 * g + 0.5 * (fbm(X + 0.6 * Y, Y, (6, 5), seed + 9, 3) - 0.5), 0, 1)
        col = lerp(C(dark_), C(lit_), steps(f, 4, 0.3))
        col = lerp(col, C("#5a86c4"), haze * smooth(y0 - amp, y0 + 4, Y))
        c = lerp(c, col, aa(h - Y))
    ridge(577, 26, 38, 21, "#a4c4ec", "#2c4c8c", 0.7)
    ridge(585, 13, 27, 25, "#8cb0e2", "#1e3a78", 0.5)
    # woods along the far shore: a row of tiny firs
    wx = np.mod(X, 3.4) - 1.7
    top = 586 - 4.5 * hash2(np.floor(X / 3.4), 1, 8) - 2 * noise(X, 0 * X, 20, 4)
    c = lerp(c, C("#122a56"), aa(np.maximum(top + np.abs(wx) * 2.6 - Y, Y - 590)))
    # snowy ground, the lake
    gnd = ramp(["#7ea6dc", "#a8c8f0", "#d6e6fa"], 0.5 + 0.9 * (fbm(X, Y * 3, (30, 12), 31, 3) - 0.5) + 0.25 * np.exp(-np.abs(X - moon[0]) / 25))
    c = lerp(c, gnd, aa(588.5 + 1.2 * np.sin(X / 9.0) - Y))
    lake = ellipse(X, Y, (128, 598), 44, 5.6)
    ice = ramp(["#3a62a8", "#6e9cd6", "#d8e8fc"], 0.25 + 0.75 * np.exp(-((X - moon[0] + 1.5 * np.sin(Y * 2.2)) / 7) ** 2) + 0.25 * (noise(X, Y, (22, 1.1), 6) - 0.5))
    c = lerp(c, C("#eef6ff"), aa(lake - 0.7))
    c = lerp(c, ice, aa(lake))
    # the village on the near shore
    c = lerp(c, ramp(["#5c86c8", "#88b0e6", "#c4daf6"], 0.5 + 1.0 * (fbm(X, Y, (26, 7), 33, 3) - 0.5) - 0.02 * (Y - 606)), aa(603 + 2.2 * np.sin(X / 13.0 + 1) - Y))
    warm = np.zeros(X.shape, np.float32)
    for hx, hy, wd, ht, sg in ((101, 606, 7, 6, 1), (111.5, 603.5, 6, 5, 1), (119.5, 607, 7.5, 6, 1), (140, 604, 6.5, 5.5, -1), (149, 607, 7.5, 6, 1), (158, 604, 6, 5, 1)):
        wall = box(X, Y, hx - wd / 2, hy - ht / 2, hx + wd / 2, hy + 2)
        c = lerp(c, C("#2a2c50"), aa(wall))
        roof = poly(X, Y, [(hx - wd / 2 - 1.4, hy - ht / 2 + 0.6), (hx - wd / 4, hy - ht - 0.8), (hx + wd / 4, hy - ht - 0.8), (hx + wd / 2 + 1.4, hy - ht / 2 + 0.6)])
        c = lerp(c, lerp(C("#eaf4ff"), C("#86aae0"), smooth(-2, 3, X - hx)), aa(roof))
        for wx_ in (-1.6, 1.6):
            q = box(X, Y, hx + wx_ - 0.75, hy - 1.6, hx + wx_ + 0.75, hy + 0.5)
            c = lerp(c, C("#ffcf5a"), aa(q))
        warm += np.exp(-(((X - hx) / 6) ** 2 + ((Y - hy - 2) / 3) ** 2))
    # the church
    hx, hy = 130.0, 605.0
    c = lerp(c, C("#34345c"), aa(np.minimum(box(X, Y, hx - 1.9, hy - 11, hx + 1.9, hy + 2), box(X, Y, hx - 1, hy - 4, hx + 6, hy + 2))))
    c = lerp(c, C("#dcebff"), aa(poly(X, Y, [(hx - 2.8, hy - 10.4), (hx, hy - 22), (hx + 2.8, hy - 10.4)])))
    c = lerp(c, C("#7c9cd4"), aa(poly(X, Y, [(hx + 0.4, hy - 10.4), (hx, hy - 22), (hx + 2.8, hy - 10.4)])))
    c = lerp(c, C("#eaf4ff"), aa(poly(X, Y, [(hx + 0.8, hy - 3.4), (hx + 1.6, hy - 7), (hx + 5.4, hy - 7), (hx + 7.2, hy - 3.4)])))
    for q in (box(X, Y, hx - 0.8, hy - 8.4, hx + 0.8, hy - 5.6), box(X, Y, hx + 2, hy - 2, hx + 3.2, hy + 0.6), box(X, Y, hx + 4.2, hy - 2, hx + 5.2, hy + 0.6)):
        c = lerp(c, C("#ffd868"), aa(q))
    warm += np.exp(-(((X - hx - 1) / 8) ** 2 + ((Y - hy - 2) / 4) ** 2))
    c = c + (1 - c) * np.array([1.0, 0.55, 0.15]) * np.clip(0.42 * warm, 0, 0.6)[..., None]
    # near firs, black against it all, snow on their arms
    for px, base, ht, sd in ((226, 626, 92, 1), (207, 626, 66, 2), (97, 628, 60, 3), (242, 626, 70, 5), (190, 628, 40, 7), (110, 630, 26, 9)):
        v = (base - Y) / ht
        lev = 11.0 * ht / 90 + 2
        saw = np.mod(v * lev, 1.0)
        hw = ht * 0.25 * (1 - v) * (0.62 + 0.62 * (1 - saw)) + 1.2 * (noise(X, Y, (3, 2), sd) - 0.5)
        d = np.maximum(np.abs(X - px) - hw, np.maximum(-v, v - 1) * ht) * 0.8
        k = steps(np.clip(0.75 * (1 - saw) - 0.1 + 0.55 * (px - X) / (hw + 2) * 0.6 + 0.6 * (noise(X, Y, (4, 2.4), sd + 3) - 0.5), 0, 1), 4, 0.3)
        c = lerp(c, ramp(["#06112c", "#0e2450", "#2c549a", "#a8c8f4"], k), aa(d))
    return c.astype(np.float32)


def window(s):
    w = s.win(80, 484, 252, 640)
    X, Y = s.grid(w)
    t = WZ / (1 + WS * (X - HX) / FOC)
    x, v = (X - HX) / FOC * t, EYE - (Y - HY) / FOC * t
    hole = box(x, v, WX0, WV0, WX1, WV1)
    gx = np.mod(x - WX0, (WX1 - WX0) / COLS)
    gv = np.mod(v - WV0, (WV1 - WV0) / ROWS)
    pw, ph = (WX1 - WX0) / COLS, (WV1 - WV0) / ROWS
    ex, ev = pw / 2 - np.abs(gx - pw / 2), ph / 2 - np.abs(gv - ph / 2)                   # cm to the nearest bar's middle
    ci = np.floor((x - WX0) / pw)
    big = (np.abs(x - (WX0 + WX1) / 2) < 4.2)                                             # the stout one in the middle
    bar_ = np.minimum(np.where(big, -1, ex - 2.7), ev - 2.7)
    glass = (hole < -1) & (bar_ > 0)
    out = valley(X, Y + 13)
    # reflections and frost: thick in the corners of the whole and a little in every pane's lower ones
    cx, cv = np.minimum(x - WX0, WX1 - x), np.minimum(v - WV0, (WV1 - v) * 1.6)
    th_ = np.arctan2(cv, cx) * 9 + 4 * noise(X, Y, 8, 4)
    fern = 0.75 * fbm(X, Y, (4, 3.4), 41, 3) + 0.30 * np.abs(np.sin(th_ + 1.2 * np.sin(np.hypot(cx, cv) * 0.35)))
    fr = np.clip(1.15 - np.hypot(np.maximum(cx, 0) / 62, np.maximum(cv, 0) / 58), 0, 1) + 0.55 * np.clip(1 - np.hypot(ex / 15, (gv - 1) / 13), 0, 1)
    fr = steps(np.clip((fr * 1.05 + (fern - 0.5) * 1.1 - 0.42) * 1.5, 0, 1), 4, 0.4)
    out = lerp(out, ramp(["#4a78bc", "#86b0e4", "#d8e8fc"], fr), 0.86 * fr)
    drift = (gv < 2.7 + 4.2 * np.clip(np.abs(gx / pw - 0.5) * 2, 0, 1) ** 2.2 + 1.8 * noise(x, v, 9, 5) + 1)
    out = np.where((drift & (hole < 0))[..., None], ramp(["#6a94d4", "#b0ccf2", "#f0f8ff"], np.clip((gv - 1.5) / 6, 0, 1)), out)
    s.paint(w, out, (glass | (hole < 0)))
    # the bars: thin, dark to us, a warm edge toward the fire, a cold one where the moon gets past
    g = G(X, Y)
    fire = np.array(P3(*FIRE))
    fw = 17.0
    # inside the hole: the reveal of the wall's thickness, at the right and the foot (we look a little up and left)
    wa = wood(v, x, ["#4a2410", "#7a4018", "#a05c26", "#c07c38"], 3, 1.0)
    wb = wood(x, v, ["#4a2410", "#7a4018", "#a05c26", "#c07c38"], 4, 1.0)
    upright = (np.where(big, -9, ex - 2.7) < ev - 2.7)
    d = np.where(hole < 0, bar_ * 0.54, 9)
    g.put((slice(None), slice(None)), np.maximum(d, hole * 0.54), np.where(upright[..., None], wa, wb) * 0.8, r=1.7, ol=0)
    cas = np.maximum(hole - fw, -hole) * 0.54
    side = np.abs(x - (WX0 + WX1) / 2) - (WX1 - WX0) / 2 > np.abs(v - (WV0 + WV1) / 2) - (WV1 - WV0) / 2
    side = (np.abs(x - (WX0 + WX1) / 2) > (WX1 - WX0) / 2) & (v < WV1)
    g.put((slice(None), slice(None)), cas, np.where(side[..., None], wa, wb), r=3.0, ol=0.7)
    g.tint((slice(None), slice(None)), aa(np.abs(np.where(side, 9, v - WV1 - 0.0)) - 0.7) * (hole > 0), "#1a0a06")
    for px, pv in ((WX0 - 8, WV1 + 8), (WX1 + 8, WV1 + 8), (WX0 - 8, WV1 - 14), (WX1 + 8, WV1 - 14)):
        q = np.hypot(x - px, v - pv) - 2.2
        g.tint((slice(None), slice(None)), aa(q, 1.5), "#2a120a")
    # the sill: a thick board that stands out
    sx0, sy0 = onwall(WX0 - 28, WV0 - 2, 22)
    sx1, sy1 = onwall(WX1 + 28, WV0 - 2, 22)
    ht = 6.0
    pts = [(sx0, sy0), (sx1, sy1), (sx1, sy1 + ht), (sx0, sy0 + ht)]
    bx0, by0 = onwall(WX0 - 20, WV0, 0)
    bx1, by1 = onwall(WX1 + 20, WV0, 0)
    sl = g.around(pts + [(bx0, by0)])
    d = poly(g.X[sl], g.Y[sl], [(bx0, by0), (bx1, by1), (sx1, sy1 + 0.3), (sx0, sy0 + 0.3)])
    g.put(sl, d, wood(g.X[sl], g.Y[sl] * 3, ["#7a4018", "#a05c26", "#c88844"], 6, 0.6), r=0.4, ol=0, tilt=(0, -1.2))
    d = poly(g.X[sl], g.Y[sl], pts)
    g.put(sl, d, wood(g.X[sl], g.Y[sl] * 1.5, ["#4a2410", "#7a4018", "#a05c26", "#c07c38"], 7, 0.6), r=2.2, ol=0.8)
    rgb, a = g.lit([((fire[0], fire[1], 60), WARM * 1.35, 120.0, 0.25), ((262, 580, 40), np.array([1.0, 0.62, 0.3]) * 0.8, 50, 0.3), ((-0.2, -0.9, -0.25), MOON * 0.55, None, 0.0)], (0.15, 0.085, 0.10))
    s.paint(w, rgb, a)
    # the frame stands off the wall: its shadow, away from the fire
    s.pane = np.zeros((s.H, s.W), np.float32)
    s.pane[w] = (glass & (hole < -1) & ~drift) & (a < 0.3)
    s.calm = np.zeros((s.H, s.W), np.float32)
    s.calm[w] = 1 - np.clip(fr * 3, 0, 1)


# ================================================================================== the fire ==
def noisew(X, Y, cell, per, seed=0):
    """Value noise that repeats every `per` cells down: it can be scrolled round for ever."""
    x, y = X / cell[0], Y / cell[1]
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    j0, j1 = np.mod(j, per), np.mod(j + 1, per)
    a, b, c, d = hash2(i, j0, seed), hash2(i + 1, j0, seed), hash2(i, j1, seed), hash2(i + 1, j1, seed)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


FIREAT = (50.0, 675.0)
FRAMES = 18
TONGUES = ((-16, 27, 6.5, 1, 0.1), (-8, 42, 7.5, 2, 0.5), (0, 54, 8.5, 1, 0.8), (8, 41, 8.0, 2, 0.15), (15, 30, 6.5, 1, 0.55), (-5, 26, 10, 3, 0.3), (6, 24, 10, 3, 0.9))


def flames(X, Y, k):
    cx, by = FIREAT
    p = k / FRAMES
    y = (by - Y)
    f = np.full(X.shape, -1.0, np.float32)
    for x0, ht, wd, m, ph in TONGUES:
        a = TAU * (p * m + ph)
        h = ht * (1 + 0.20 * math.sin(a) + 0.08 * math.sin(2 * a + 1))
        q = y / h
        mid = cx + x0 * (1 - 0.12 * q) + 3.2 * np.sin(q * 4.2 - a) * q
        w = wd * np.clip(1.06 - q, 0, 1.2) ** 0.72 * (0.72 + 0.6 * np.clip(q, 0, 0.4))
        f = np.maximum(f, 1 - np.abs(X - mid) / np.maximum(w, 0.3) - 0.45 * np.maximum(q, 0) ** 2)
    n = noisew(X, Y + p * 4 * 14.0, (7.0, 14.0), 4, 5) * 0.6 + noisew(X, Y + p * 8 * 7.0, (3.6, 7.0), 8, 9) * 0.4
    f = f + (n - 0.55) * 1.05 - 0.10
    f = f - 1.6 * np.clip((Y - (by + 0.5 - 0.12 * (X - cx) + 1.6 * np.sin(X * 0.9))) / 3.0, 0, 1)
    return ramp(["#7a1404", "#c83408", "#f27012", "#ffb02c", "#ffe070", "#fff8d0"], np.clip(f, 0, 1) ** 0.85 * 1.05), aa(-f * 5, 1.4)


def fire(s):
    w = s.win(20, 604, 82, 692)
    X, Y = s.grid(w)
    g = G(X, Y)
    cx, by = FIREAT
    # andirons and logs, seen a little from the side; embers under them
    bed = ellipse(X, Y, (cx, by + 3), 22, 5.0)
    n = fbm(X, Y, (3, 2.4), 3, 2)
    s.paint(w, ramp(["#3a0c04", "#a82c06", "#ff8a20", "#ffe080"], np.clip(n * 1.5 - 0.25, 0, 1)), aa(bed + 3 * (n - 0.5)) * s.mouth_of(w))
    bark = lambda X, Y, d: ramp(["#2a120a", "#5a2e16", "#84481f"], steps(fbm(X, Y, (7, 2), 5, 3), 4))  # noqa: E731
    for a_, b_, r in (((31, 675), (66, 668), 4.6), ((35, 681), (71, 672), 5.0), ((38, 664), (66, 673), 4.2)):
        g.limb([a_, b_], [r, r], bark, ol=0.7, bump=lambda X, Y, d: 1.0 * fbm(X, Y, (6, 1.6), 9, 2))
        g.ell(a_, r * 0.62, r * 0.96, lambda X, Y, d, a_=a_: ramp(["#5a2c10", "#c8803a"], 0.5 + 0.5 * np.sin(d * 3.4)), turn=0, ol=0.5, flat=0.8)
    sl = (slice(None), slice(None))
    ch = fbm(X, Y, (4, 2.2), 15, 3)
    g.em[sl] += (np.array([1.0, 0.36, 0.06]) * (smooth(0.52, 0.72, ch) * smooth(660, 676, Y) * 0.9)[..., None]) * g.al[..., None]
    rgb, a = g.lit([((cx, by - 16, 14), WARM * 1.7, 40, 0.3)], (0.10, 0.04, 0.03))
    s.paint(w, rgb, a)
    seq = [0, 1, 2, 3, 4, 5, 6, 7, 6, 7, 8, 9, 10, 11, 10, 11, 12, 13, 14, 15, 16, 17]
    win = s.win(26, 606, 74, 680)
    s.animate("fire", win, flames, FRAMES, 31, 85, zone="low", seq=seq, free=s.mouthmask)

    def embers(X, Y, k):
        a = np.zeros(X.shape, np.float32)
        for i in range(9):
            q = np.mod(k / 16 + hash2(i, 1, 3), 1.0)
            x = cx - 14 + 30 * hash2(i, 2, 3) + 3 * math.sin(q * 7 + i)
            y = by - 24 - 44 * q
            a = np.maximum(a, aa(np.maximum(np.abs(X - round(x)) - 0.5, np.abs(Y - y) - 0.7), 0.4) * (1 - q) ** 0.6)
        return C("#ffb040") + 0 * X[..., None], a
    s.animate("embers", win, embers, 16, 5, 90, zone="low", free=s.mouthmask)


# ================================================================================== the tree ==
def sprig(dr, P, a, b, rng, wd, cols, z=1.0, droop=0.25, dens=1.0):
    """One bough of fir from a to b: needles both sides, dark at the root, light where the new growth is."""
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5 * dens))
    ux, uy = (b[0] - a[0]), (b[1] - a[1])
    ln = math.hypot(ux, uy) + 1e-6
    ux, uy = ux / ln, uy / ln
    pt = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + droop * ln * (t * t - t) * 0.9 * -1)  # noqa: E731
    for pas in (0, 1):
        for i in range(n + 1):
            t = i / n
            x, y = pt(t)
            l_ = wd * (0.55 + 0.75 * math.sin(math.pi * min(1, t * 0.8 + 0.18))) * rng.uniform(0.75, 1.15)
            for sg in (-1, 1):
                q = 0.62 + 0.25 * rng.uniform(-1, 1)
                ex, ey = x + (ux * q - uy * sg * 0.85) * l_, y + (uy * q + ux * sg * 0.85) * l_ * 0.8 + 0.18 * l_
                k = min(len(cols) - 1, max(0, int((t * 0.75 + 0.42 * pas - 0.18 * (sg * ux > 0) + rng.uniform(-0.14, 0.14)) * len(cols))))
                if pas == 0:
                    k = max(0, k - 2)
                dr.line([P(x, y), P(ex, ey)], fill=cols[k] + (255,), width=int(round((5 if pas == 0 else 3) * z)))
    x, y = pt(1.0)


def fcols(hs):
    return [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in hs]


FIR_IN = fcols(["#050d08", "#0a1a0e", "#0f2814", "#17381a", "#224a20"])
FIR = fcols(["#050f09", "#0a1c0f", "#113018", "#1a441e", "#285a26", "#3e722e", "#648a38"])
FIR_FIRE = fcols(["#07120a", "#0f2410", "#1a3c18", "#2c5820", "#4c7428", "#7c8e34", "#bcac4c"])
FIR_COLD = fcols(["#050f0c", "#091c16", "#0f3026", "#17443a", "#255c52", "#407c78", "#74acb4"])

TX, TTOP, TFOOT = 300.0, 452.0, 706.0


def treewidth(y):
    q = np.clip((y - TTOP) / (TFOOT - TTOP), 0, 1)
    return 5 + 66 * q ** 0.85


def tree(s):
    w = s.win(218, 444, 320, 720)
    x0, y0 = w[1].start / SS, w[0].start / SS * ASPECT
    rng = np.random.default_rng(12)

    def draw(dr, P):
        # the dark inside
        dr.polygon([P(TX, TTOP + 6)] + [P(TX - treewidth(y) * 0.72, y) for y in range(int(TTOP) + 10, int(TFOOT) - 8, 6)] + [P(TX + treewidth(y) * 0.72, y) for y in range(int(TFOOT) - 8, int(TTOP) + 10, -6)], fill=(5, 13, 8, 255))
        L = 13
        for l_ in range(L):
            q = 1 - (l_ + 0.5) / L                                     # from the foot up: each tier hangs over the one below
            y = TTOP + 4 + (TFOOT - TTOP - 26) * q ** 0.92
            R = treewidth(y + 12)
            n = 9 if q > 0.3 else 7
            order = []
            for i in range(n):
                th = math.pi * (i + rng.uniform(-0.2, 0.2)) / (n - 1)
                order.append((math.sin(th), th))
            order.sort()
            for sn, th in order:
                cs = math.cos(th)
                r = R * rng.uniform(0.86, 1.08) * (abs(cs) + 0.55 * (1 - abs(cs)))
                ex, ey = TX + cs * r, y + 6 + (6 + 11 * sn) * (0.4 + q) + r * 0.16
                ax, ay = TX + cs * r * 0.16, y - 4
                if ex > 330:
                    continue
                cols = FIR if cs > -0.25 else FIR_FIRE if q > 0.42 else FIR_COLD
                if sn < 0.3 and cs < 0 and q < 0.75:
                    cols = FIR_COLD
                # side twigs, then the bough itself
                for tt in (0.42, 0.62, 0.8):
                    mx, my = ax + (ex - ax) * tt, ay + (ey - ay) * tt
                    for sg in (-1, 1):
                        sprig(dr, P, (mx, my), (mx + cs * 5 + sg * 6 * (0.4 + abs(sn)), my + 5 + 3 * sg * cs), rng, 3.2 + 1.5 * q, cols if tt > 0.5 else FIR_IN, 1.0, 0.1)
                sprig(dr, P, (ax, ay), (ex, ey), rng, 4.2 + 2.2 * q, cols, 1.0, 0.22)
    c, a = pil((w[0].stop - w[0].start, w[1].stop - w[1].start), x0, y0, draw, 2)
    X, Y = s.grid(w)
    # soft light on the whole: warm from the left and below, the inside dark, the far side dark
    side = (X - TX) / treewidth(Y)
    k = 1.10 - 0.42 * smooth(-0.2, 0.9, side) - 0.22 * smooth(640, 470, Y)
    c = c * k[..., None]
    s.paint(w, c, a)
    s.treemask = (w, a)


BALLS = [  # x, y, radius, colour, swings
    (249, 655, 8.2, "#c81c1c", 0), (281, 668, 9.0, "#d89a24", 0), (311, 650, 8.6, "#1c50b4", 0), (264, 622, 7.6, "#d8a030", 2), (293, 625, 8.4, "#c42020", 1),
    (274, 583, 7.0, "#2458c0", 2), (304, 590, 7.4, "#cf9628", 0), (287, 552, 6.4, "#c81e1e", 1), (311, 545, 6.2, "#1f7a4a", 0), (281, 517, 5.6, "#d8a030", 0), (302, 500, 5.4, "#2458c0", 0)]


def ball(g, c, r, col, swing=0.0):
    """A glass ball with the room in it: the window's cold panes high at the left, the fire low, itself dark at the edge."""
    sl = g.sl(c[0] - r, c[1] - r - 6, c[0] + r, c[1] + r)
    if not g.X[sl].size:
        return
    a = math.radians(swing)
    x, y = (g.X[sl] - c[0]) / r, (g.Y[sl] - c[1]) / r
    x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    q = np.hypot(x, y)
    z = np.sqrt(np.clip(1 - q * q, 0, 1))
    b = C(col)
    k = np.clip(0.42 - 0.38 * x + 0.10 * y + 0.18 * z, 0, 1)
    c_ = ramp([b * 0.16, b * 0.55, b, b * 0.55 + np.array([0.45, 0.40, 0.30])], k * 0.9)
    # the window: four panes, bent round the ball
    wx, wy = (x + 0.36) / 0.30, (y + 0.42) / 0.32
    bend = wx + 0.35 * wy * wy
    pane = (np.abs(bend) < 1) & (np.abs(wy) < 1) & (np.abs(bend) > 0.13) & (np.abs(wy) > 0.13)
    c_ = lerp(c_, C("#cfe6ff"), 0.88 * pane)
    f = np.exp(-(((x + 0.45) / 0.22) ** 2 + ((y - 0.48) / 0.16) ** 2))
    c_ = c_ + (1 - c_) * np.array([1.0, 0.62, 0.18]) * np.clip(1.1 * f, 0, 0.95)[..., None]
    c_ = c_ + (1 - c_) * (b * 0.5 + np.array([0.05, 0.10, 0.22])) * (0.9 * smooth(0.72, 0.93, q) * smooth(-0.1, 0.8, x))[..., None]
    c_ = c_ * (1 - 0.5 * smooth(0.90, 1.0, q))[..., None]
    g.put(sl, (q - 1) * r, np.zeros(3), em=c_, ol=0.8, line="#0a0806")
    cx, cy = c[0] + math.sin(a) * r * -1.0, c[1] - math.cos(a) * r
    cx, cy = c[0] + math.sin(a) * r, c[1] - math.cos(a) * r
    d2 = box(g.X[sl], g.Y[sl], cx - 1.6, cy - 2.2, cx + 1.6, cy + 0.6, 0.5)
    g.put(sl, d2, np.zeros(3), em=ramp(["#6a4a18", "#ffe49a"], 0.6 - 0.3 * (g.X[sl] - cx)), ol=0.5, line="#0a0806")


BULBS = [(243, 677, 0), (262, 684, 1), (285, 689, 2), (307, 680, 3), (240, 640, 1), (256, 641, 2), (273, 645, 3), (297, 650, 0), (315, 632, 1), (250, 612, 3), (267, 602, 0), (281, 607, 1), (300, 610, 2), (316, 604, 0),
         (258, 583, 2), (289, 577, 3), (311, 571, 0), (266, 560, 1), (277, 549, 2), (299, 556, 1), (274, 533, 0), (291, 535, 3), (309, 524, 2), (284, 500, 1), (296, 517, 0), (293, 485, 3), (306, 482, 1), (298, 468, 0)]
BULBCOL = ("#ffd060", "#ff5038", "#ffd060", "#58b0ff")


def trimmings(s):
    w = s.win(222, 444, 320, 720)
    X, Y = s.grid(w)
    # the bulbs light the needles about them, always a little
    hal = np.zeros(X.shape + (3,), np.float32)
    for x, y, k in BULBS:
        hal += C(BULBCOL[k]) * (0.30 * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / 40.0))[..., None]
    v = s.rgb[w]
    v += (1 - v) * np.clip(hal, 0, 0.6) * (0.25 + 1.3 * v)
    # a string of gold beads in three swags
    g = G(X, Y)
    for x0, y0, x1, y1, sag in ((232, 660, 322, 672, 17), (243, 606, 322, 616, 14), (259, 558, 322, 566, 10), (274, 512, 318, 518, 7)):
        n = int((x1 - x0) / 2.5)
        for i in range(n + 1):
            t = i / n
            p = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t) * (0.7 + 0.3 * math.sin(t * 9)))
            g.ell(p, 1.15, 1.2, np.zeros(3), em=ramp(["#8a5410", "#ffd868", "#fff4c0"], np.array(0.75 - 0.5 * t + 0.25 * (i % 2))), ol=0.5, line="#0a0c04")
    for x, y, r, col, sw in BALLS:
        if sw != 2:
            ball(g, (x, y), r, col)
    rgb, a = g.lit([], (1, 1, 1))
    s.paint(w, rgb, a)

    def lights(X, Y, k):
        c, a = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        for x, y, j in BULBS:
            q = np.hypot(X - x - 0.0, Y - y)
            on = 0.35 + 0.65 * (0.5 + 0.5 * math.cos(TAU * (k / 12.0 - j / 4.0))) ** 1.4
            b = C(BULBCOL[j])
            core = aa(q - 1.25)
            col = lerp(b * (0.25 + 0.75 * on), np.array([1.0, 0.97, 0.88]), core * on)
            al = np.maximum(core, 0.55 * on * np.exp(-(q / 2.6) ** 2) * (q < 4.4))
            c, a = np.where((al > a)[..., None], col, c), np.maximum(a, al)
        return c, a
    s.animate("lights", w, lights, 12, 16, 170, zone="low")


# ================================================================================== comforts ==
def rug(s):
    w = s.roomwin
    fx, fz, T = s.floor
    X, Y = s.grid(w)
    x, z = (fx - 12) / 128.0, (fz - 334) / 54.0
    r = np.hypot(x, z)
    on = (r < 1) & (T == fz) & (Y > 660)
    n = 9.0
    j = np.floor(r * n)
    th = np.arctan2(z, x)
    br = np.abs(np.sin(th * (6 + j * 5) + j * 1.7))                       # the plaits
    f = r * n - j
    cols = np.stack([C(h) for h in ("#caa468", "#8c2420", "#d8c090", "#2f5838", "#8c2420", "#d2b27a", "#36506e", "#8c2420", "#c8a060", "#5a2018")])
    c = cols[np.clip(j, 0, 9).astype(int)] * (0.62 + 0.5 * br * np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)))[..., None]
    d = (r - 1) * 60
    s.shade(w, np.clip(1 - (np.hypot(x * 0.985, (z + 0.05) * 0.96) - 1) * 22, 0, 1) * 0.5 * ((T == fz) & (Y > 660)))
    s.paint(w, shoulder(c * s.lum * 1.12), aa(d, 1.0) * on)


def cover(s, w, a):
    s.pane[w] *= 1 - np.clip(a, 0, 1)


def greens(s, win, path, rng, wd, cols, dens=1.0, every=1.7):
    """A rope of fir along a path."""
    x0, y0 = win[1].start / SS, win[0].start / SS * ASPECT

    def draw(dr, P):
        q = curve(path, 10)
        for i in range(0, len(q) - 1):
            a, b = q[i], q[min(i + 3, len(q) - 1)]
            for _ in range(max(1, int(every))):
                a_ = rng.uniform(0, TAU)
                ux, uy = b[0] - a[0], b[1] - a[1]
                ln = math.hypot(ux, uy) + 1e-6
                e = (a[0] + ux / ln * wd * 0.9 + math.cos(a_) * wd * 0.8, a[1] + uy / ln * wd * 0.9 + math.sin(a_) * wd * 0.62 + 1)
                sprig(dr, P, a, e, rng, wd * 0.55, cols, 0.9, 0.1)
    c, a = pil((win[0].stop - win[0].start, win[1].stop - win[1].start), x0, y0, draw, 2)
    s.paint(win, c, a)
    cover(s, win, a)


def bow(g, c, z, col="#c01c20"):
    P = lambda x, y: (c[0] + x * z, c[1] + y * z)  # noqa: E731
    for sg in (-1, 1):
        g.blob([P(sg * 0.6, 1), P(sg * 3.6, 6), P(sg * 4.6, 11), P(sg * 2.6, 10.4), P(sg * 1.6, 11.6), P(0, 4)], col, r=2.5 * z, bump=lambda X, Y, d: 0.4 * np.sin(X * 2), ol=0.6)
        g.blob([P(sg * 0.5, -1), P(sg * 4, -4.6), P(sg * 8.4, -4), P(sg * 9, 0), P(sg * 7, 3.2), P(sg * 3, 2.4)], col, r=3 * z, ol=0.6)
        g.blob([P(sg * 3, -0.6), P(sg * 6, -2.4), P(sg * 7.4, -0.4), P(sg * 5, 1.2)], C(col) * 0.45, r=1, ol=0)
    g.ell(c, 2.1 * z, 2.3 * z, col, ol=0.6)


ROOMLAMPS = [((50, 652, 70), WARM * 1.45, 125.0, 0.25), ((268, 600, 45), np.array([1.0, 0.64, 0.32]) * 0.75, 55, 0.3), ((0.0, -0.75, 0.65), np.array([0.13, 0.085, 0.09]), None, 0.2)]
ROOMAMB = (0.17, 0.095, 0.105)


def curtains(s):
    w = s.win(80, 480, 256, 656)
    X, Y = s.grid(w)
    g = G(X, Y)
    # their shadow on the frame and the pane
    def cloth(pts, tie, sg):
        g.dark(pts, 0.5, 5, (4, 4))

        def plaid(X, Y, d):
            q = (X - tie[0]) / (0.30 + 0.9 * np.abs(Y - tie[1]) / 100)        # it runs together at the tie
            a, b = np.mod(q, 26), np.mod(Y + 0.08 * q, 21)
            c = np.zeros(X.shape + (3,), np.float32) + C("#a81c1e")
            c = lerp(c, C("#5c1016"), 0.75 * ((a < 9) * 0.5 + (b < 8) * 0.5))
            c = np.where((np.abs(a - 17) < 1.3)[..., None] | (np.abs(b - 14.5) < 0.6)[..., None], C("#e0a848"), c)
            return np.where((np.abs(a - 4.5) < 1.5)[..., None] | (np.abs(b - 4) < 0.7)[..., None], C("#1f4a34"), c)
        fold = lambda X, Y, d: 1.7 * np.sin((X - tie[0]) / (0.30 + 0.9 * np.abs(Y - tie[1]) / 100) * 0.42)  # noqa: E731
        g.blob(pts, plaid, r=3, bump=fold, n=8)
        g.limb([(tie[0] - 6, tie[1] - 1.4 * sg), (tie[0] + 6, tie[1] + 1.4 * sg)], [2.2, 2.2], "#e0ac48", r=2, sp=0.4)
        g.limb([(tie[0] + 5 * -sg, tie[1] + 1), (tie[0] + 5.6 * -sg, tie[1] + 9)], [1.5, 2.4], "#e0ac48", r=2, bump=lambda X, Y, d: 0.5 * np.sin(X * 3))
    cloth([(82, 489), (92, 488), (106, 489), (103, 515), (99, 545), (96, 570), (93, 582), (94, 592), (97, 608), (99, 625), (91, 627), (82, 626), (83, 606), (85, 588), (83, 560)], (89.5, 585), -1)
    cloth([(219, 488), (231, 488), (243, 488), (243, 560), (243, 586), (247, 606), (248, 634), (240, 635), (229, 633), (232, 608), (236, 590), (234, 570), (227, 543), (221, 515)], (241, 588), 1)
    # the rail, with turned ends
    g.limb([(80, 487.5), (252, 483.5)], [1.9, 2.1], "#7a4a1c", r=2, sp=0.4)
    # a candle in the window, for whoever is still out
    x, y = 105.0, 606.0
    g.ell((x, y + 1), 6.2, 2.2, "#c08a34", r=2, sp=0.6, ol=0.6)
    candle(g, (x, y - 1), 11, 2.0)
    g.blob([(x - 1.5, y - 14.6), (x - 1.2, y - 16.6), (x + 0.2, y - 20.0), (x + 1.3, y - 16.4), (x + 1.3, y - 14.4), (x, y - 13.4)], np.zeros(3), r=1, ol=0, em=lambda X, Y, d: ramp(["#ff9a28", "#ffe27a", "#fffbe0"], np.clip(-d * 0.9 + 0.1, 0, 1)))
    rgb, a = g.lit(ROOMLAMPS + [((-0.1, -0.5, -0.5), MOON * 0.5, None, 0.0)], ROOMAMB)
    s.paint(w, rgb, a)
    cover(s, w, a)
    # the lamp on its bracket
    lx, ly = P3(*SCONCE)
    w2 = s.win(lx - 12, ly - 16, lx + 14, ly + 20)
    g = G(*s.grid(w2))
    g.dark([(lx + 1, ly - 9), (lx + 8, ly - 7), (lx + 8, ly + 12), (lx + 1, ly + 12)], 0.45, 4)
    g.limb(curve([(lx + 4, ly + 13), (lx + 1, ly + 14), (lx - 1, ly + 10), (lx, ly + 7)], 4), [1.1] * 13, "#3a3034", ol=0.5, sp=0.5)
    g.blob([(lx - 4.4, ly + 3.4), (lx + 4.4, ly + 3.4), (lx + 3.6, ly + 7.4), (lx, ly + 9), (lx - 3.6, ly + 7.4)], "#c08a34", r=3, sp=0.7)
    g.blob([(lx - 2.6, ly + 3), (lx - 4.0, ly - 1), (lx - 2.0, ly - 8), (lx + 2.0, ly - 8), (lx + 4.0, ly - 1), (lx + 2.6, ly + 3)], np.zeros(3), r=2, ol=0.5, em=lambda X, Y, d: ramp(["#b8641c", "#ffb84c", "#ffe9a4"], np.clip(1.15 - np.hypot(X - lx, Y - ly + 1) / 7.5, 0, 1)))
    s.wicks2.append((lx, ly - 0.6, 0.86))
    s.paint(w2, *g.lit(ROOMLAMPS, ROOMAMB))
    # a rope of fir along the head of the window
    rng = np.random.default_rng(5)
    greens(s, s.win(78, 476, 262, 520), [(80, 486), (100, 494), (124, 498), (148, 494), (164, 487), (182, 494), (206, 497), (230, 493), (250, 484)], rng, 8.5, FIR, every=2)
    g = G(X, Y)
    bow(g, (164, 490), 1.0)
    for x, y in ((84, 488), (240, 490)):
        bow(g, (x, y), 0.8)
    for x, y in ((104, 497), (108, 495.5), (105.5, 493.5), (141, 497), (145, 496), (188, 498), (191.6, 496.8), (222, 497), (225, 495)):
        g.ell((x, y), 1.7, 1.7, "#c81c20", ol=0.6, sp=0.7)
    s.paint(w, *g.lit(ROOMLAMPS, ROOMAMB))


def candle(g, c, ht, r=2.6, col="#f0e4c8"):
    g.limb([(c[0], c[1] - ht), (c[0], c[1])], [r, r], lambda X, Y, d: lerp(C(col), C("#ffcf80"), smooth(c[1] - ht + 9, c[1] - ht - 1, Y)), r=r, em=lambda X, Y, d: np.array([0.55, 0.30, 0.10]) * smooth(c[1] - ht + 9, c[1] - ht - 1, Y)[..., None])
    g.stroke([(c[0], c[1] - ht - r - 0.4), (c[0], c[1] - ht - r - 2.4)], 0.4, "#1a0c08")


WICKS = []


def hearthside(s):
    w = s.win(0, 480, 100, 720)
    X, Y = s.grid(w)
    rng = np.random.default_rng(9)
    # the wreath on the stones
    c = onbreast(62, 212, 3)
    ring = [(c[0] + 13.5 * math.cos(a), c[1] + 21 * math.sin(a)) for a in np.linspace(0, TAU, 15)]
    s.shade(w, 0.55 * np.clip(1 - (np.abs(np.hypot((X - c[0] - 3) / 13.5, (Y - c[1] - 4) / 21) - 1) * 15 - 5) / 5, 0, 1))
    greens(s, w, ring, rng, 9.0, FIR_FIRE, every=2)
    g = G(X, Y)
    for i, a in enumerate(np.linspace(0.3, TAU + 0.3, 9)[:-1]):
        q = (c[0] + 13.5 * math.cos(a), c[1] + 21 * math.sin(a))
        g.ell(q, 1.9, 1.9, ("#d02420", "#d8a030")[i % 2], sp=0.8, ol=0.6)
    bow(g, (c[0], c[1] + 21), 1.0)
    s.paint(w, *g.lit([((50, 610, 60), WARM * 1.1, 90.0, 0.3), ROOMLAMPS[2]], ROOMAMB))
    # fir along the mantel, candles, a stocking each for her and the cat
    m = [onbreast(u, 146, 14) for u in (-10, 20, 60, 100, 140, 170)]
    g = G(X, Y)
    for u, ht, r in ((14, 13, 2.2), (30, 19, 2.3), (128, 17, 3.4), (148, 25, 3.6)):
        q = onbreast(u, 145, 12)
        candle(g, q, ht, r)
        WICKS.append((q[0], q[1] - ht - r - 1.6, 0.9 + 0.25 * (u > 100)))
    s.paint(w, *g.lit([((50, 640, 60), WARM * 0.9, 90.0, 0.3), ROOMLAMPS[2]], ROOMAMB))
    greens(s, w, m, rng, 8.0, FIR_FIRE, every=2)
    g = G(X, Y)
    for u, dv, col in ((2, 0, "#d02420"), (40, -2, "#d02420"), (46, 1, "#d02420"), (43, 3, "#d02420"), (80, -2, "#d8a030"), (84, 2, "#d8a030"), (112, 0, "#d02420"), (116, 3, "#d02420"), (156, 0, "#d8a030")):
        q = onbreast(u, 145 + dv, 16)
        g.ell(q, 2.0, 2.0, col, sp=0.8, ol=0.6)

    def stocking(q, z, col, kx=1.0):
        P = lambda x, y: (q[0] + x * z * kx, q[1] + y * z)  # noqa: E731
        g.dark([P(-5, 0), P(6, 0), P(8, 30), P(-12, 34)], 0.5, 6, (3, 3))
        g.blob([P(-4.6, 2), P(4.6, 2), P(4.8, 14), P(5.4, 22), P(3.4, 28), P(-3, 30), P(-10.5, 30.6), P(-12, 26.4), P(-9, 23), P(-4.4, 19)], col, r=6 * z, bump=lambda X, Y, d: 0.45 * np.sin(Y * 1.5 / z) + 0.35 * np.sin(X * 1.7 / z))
        g.blob([P(-8.6, 22.8), P(-6.6, 29.8), P(-10.8, 30.4), P(-12, 26.4)], "#f0e4d0", r=3, ol=0.4)
        g.limb([P(-4.2, 2.4), P(4.4, 2.4)], [3.0 * z, 3.0 * z], "#f2ece6", r=3 * z, bump=lambda X, Y, d: 0.7 * noise(X, Y, 1.6, 3))
    stocking(onbreast(154, 126, 27), 1.12, "#b81c20")
    stocking(onbreast(6, 127, 27), 0.72, "#2c6a3c", 0.8)
    s.paint(w, *g.lit([((56, 640, 44), WARM * 1.5, 70.0, 0.35), ROOMLAMPS[2]], ROOMAMB))


def flamelets(s):
    """The candles' own flames: small, slow, each at its own pace."""
    pts = WICKS + [(p[0], p[1], p[2]) for p in s.wicks2]

    def fn_(x, y, z, ph):
        def fn(X, Y, k):
            a = TAU * (k / 8.0 + ph)
            h = (4.3 + 0.5 * math.sin(a)) * z
            sw = 0.6 * math.sin(a + 1) * z
            v = (y + 1.6 * z - Y) / h
            d = np.abs(X - x - sw * np.clip(v, 0, 1) ** 2) - 1.55 * z * np.sqrt(np.clip(v, 0, 1)) * np.clip(1.12 - v, 0, 1) ** 0.7 * 1.45
            d = np.maximum(d, np.maximum(-v, v - 1.0) * h)
            q = np.hypot(X - x, (Y - y + 1) * 0.9)
            hal = 0.34 * np.exp(-(q / (6.0 * z)) ** 2) * (1 + 0.2 * math.sin(a + 0.5)) * (q < 11 * z) 
            c = ramp(["#ff9a20", "#ffd860", "#fffbe0"], np.clip(-d * 0.75 + 0.25 - 0.3 * (v > 0.75), 0, 1))
            al = np.maximum(aa(d), hal)
            return np.where((aa(d) > hal)[..., None], c, C("#ff9c38")), al
        return fn
    for i, (x, y, z) in enumerate(pts):
        s.animate("candles", s.win(x - 12, y - 12, x + 12, y + 12), fn_(x, y, z, hash2(i, 3, 1)), 8, 6, 130, zone="low")


def corner(s):
    """The little table with her cocoa and the biscuits, and the parcels under the tree."""
    w = s.win(218, 620, 320, 720)
    X, Y = s.grid(w)
    before = s.rgb[w].copy()
    g = G(X, Y)
    # parcels
    def parcel(x0, y0, x1, y1, dx, dy, col, rib, stripe=None):
        """front face and top, seen from a little above."""
        top = [(x0, y0), (x0 + dx, y0 - dy), (x1 + dx, y0 - dy), (x1, y0)]
        fr = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        sd = [(x0, y0), (x0, y1), (x0 - 0.01, y1), (x0 - 0.01, y0)]
        def pat(X, Y, d):
            c = np.zeros(X.shape + (3,), np.float32) + C(col)
            if stripe:
                q = np.hypot(np.mod(X + 4 * np.mod(np.floor(Y / 8), 2), 8) - 4, np.mod(Y, 8) - 4)
                c = np.where((q < 1.5)[..., None], C(stripe), c)
            return c
        g.blob(top, lambda X, Y, d: pat(X, Y * 2.2, d), smooth_=False, r=1, tilt=(0, -0.9), ol=0.7)
        g.blob(fr, pat, smooth_=False, r=1.4, ol=0.7, tilt=(-0.15, 0))
        mx = x0 + (x1 - x0) * 0.42
        g.blob([(mx - 2.4, y0), (mx + 2.4, y0), (mx + 2.4, y1), (mx - 2.4, y1)], rib, smooth_=False, r=1, ol=0.4, sp=0.3)
        g.blob([(mx - 2.4, y0), (mx - 2.4 + dx, y0 - dy), (mx + 2.4 + dx, y0 - dy), (mx + 2.4, y0)], rib, smooth_=False, r=1, ol=0.4, tilt=(0, -0.9))
        my = (y0 + y1) / 2
        g.blob([(x0, my - 2), (x1, my - 2), (x1, my + 2), (x0, my + 2)], rib, smooth_=False, r=1, ol=0.4, sp=0.3)
        bow(g, (mx + dx * 0.4, y0 - dy * 0.4 - 1), 0.85, rib)
    parcel(288, 690, 326, 722, 9, 8, "#23508c", "#e8b848", "#c8d8f0")
    parcel(270, 704, 297, 724, 7, 6, "#2c6a3c", "#d02824")
    # the table: a round top, a turned leg, three feet
    tx, ty = 246.0, 669.0
    wd = lambda X, Y, d: wood(X * 1.2, Y * 2.6, ["#4a2410", "#8a4a20", "#b06c30", "#d08c44"], 12, 0.8)  # noqa: E731
    for a_, b_ in (((tx, 703), (tx - 17, 716)), ((tx, 703), (tx + 17, 717)), ((tx, 703), (tx + 2, 721))):
        g.limb([a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 3), b_], [2.8, 2.4, 2.2], wd)
    g.limb([(tx, 672), (tx, 706)], [2.6, 3.0], wd)
    for y, r in ((680, 3.8), (690, 4.6), (700, 4.0)):
        g.ell((tx, y), r, 3.0, wd)
    g.ell((tx, ty + 2.6), 25, 7.4, "#6a3818", r=2.5)
    g.ell((tx, ty), 25, 7.2, wd, r=1.5, tilt=(0, -0.8), sp=0.15, ol=0.6)
    g.dark([(tx - 14, ty - 1), (tx - 4, ty - 2), (tx + 2, ty + 3), (tx - 10, ty + 4)], 0.55, 4)
    g.dark([(tx + 2, ty - 3), (tx + 21, ty - 3), (tx + 22, ty + 3), (tx + 4, ty + 4)], 0.5, 4)
    # a doily's edge under the plate, the plate, the biscuits
    px, py = tx + 9.5, ty - 1.5
    g.ell((px, py), 11.5, 3.9, "#dfe4ee", r=1.6, tilt=(0, -0.6), ol=0.6)
    g.ell((px, py - 0.4), 8.6, 2.7, "#c0c8d8", r=1.0, tilt=(0, -0.4), ol=0)
    for x, y in ((px - 4.5, py - 1.6), (px + 4.4, py - 1.8), (px, py - 0.6), (px + 0.4, py - 4.6)):
        g.ell((x, y), 4.4, 2.3, "#b86c2c", r=1.6, tilt=(0, -0.5), ol=0.6)
        g.ell((x, y - 0.5), 3.0, 1.3, "#fff0dc", r=1, tilt=(0, -0.4), ol=0)
        g.ell((x + 0.5, y - 0.6), 0.8, 0.6, "#d02824", ol=0)
    # her mug: red, a snowflake, cream on top
    mx, my = tx - 10, ty - 6.5
    sl = g.sl(mx - 12, my - 9, mx + 8, my + 9)
    hd = np.abs(ellipse(g.X[sl], g.Y[sl], (mx - 6.4, my), 4.0, 4.4)) - 1.2
    g.put(sl, hd, C("#c02020"), r=1.3)
    g.blob([(mx - 6.4, my - 6.5), (mx + 6.4, my - 6.5), (mx + 6.0, my + 4), (mx + 4, my + 6.6), (mx - 4, my + 6.6), (mx - 6.0, my + 4)], "#c82424", smooth_=False, r=6, sp=0.45)
    for a_ in range(3):
        q = a_ * math.pi / 3
        g.stroke([(mx - 3.2 * math.cos(q), my + 0.6 - 3.2 * math.sin(q)), (mx + 3.2 * math.cos(q), my + 0.6 + 3.2 * math.sin(q))], 0.4, "#fff4ec")
    g.ell((mx, my - 6.5), 6.5, 2.2, "#e8dccc", r=1, ol=0.6, tilt=(0, -0.4))
    g.ell((mx, my - 6.4), 5.4, 1.6, "#4a2210", r=1, ol=0, tilt=(0, -0.4))
    for x, y in ((mx - 2, my - 6.8), (mx + 1.6, my - 7.0), (mx + 0.2, my - 6.0)):
        g.ell((x, y), 1.7, 1.1, "#fff4ea", ol=0.3, r=1)
    s.steamat = (mx, my - 9)
    rgb, a = g.lit([((60, 660, 80), WARM * 1.9, 150.0, 0.2), ((285, 640, 40), np.array([1.0, 0.66, 0.34]) * 0.9, 45, 0.3), ((0.1, -0.7, 0.6), np.array([0.30, 0.21, 0.19]), None, 0.3)], (0.19, 0.11, 0.12))
    s.paint(w, rgb, a)
    m = s.down(a) > 0.4
    s.hide[s.small(w)] |= m

    def steam(X, Y, k):
        x0, y0 = s.steamat
        v = (y0 - Y) / 24.0
        p = k / 14.0
        a = 0
        for ph, sg in ((0.0, 1), (0.45, -1)):
            mid = x0 + sg * 1.5 + (1.0 + 3.0 * np.clip(v, 0, 1)) * np.sin(v * 5.5 - TAU * (p + ph)) * sg
            a = np.maximum(a, np.clip(1 - np.abs(X - mid) / (1.0 + 2.0 * np.clip(v, 0, 1)), 0, 1) * (0.55 + 0.45 * np.sin(v * 9 - TAU * 2 * p + ph * 9)))
        a = a * smooth(0, 0.15, v) * smooth(1.0, 0.35, v)
        return C("#e8dcd8") + 0 * X[..., None], 0.85 * a
    s.animate("steam", s.win(s.steamat[0] - 9, s.steamat[1] - 25, s.steamat[0] + 9, s.steamat[1] + 1), steam, 14, 6, 110, zone="low")


# ============================================================================== Mrs. Claus ==
CF, CW = np.array([-0.92, -0.40]), np.array([0.40, -0.92])             # the chair looks at the fire and a little at us
CB = np.array([8.4, 344.5])


def chair_pt(s_, h, w_):
    """A place on the chair: forward, up, across (-1 its far side, 1 the near one) -> the glass."""
    q = CB + CF * s_ + CW * 27.0 * w_
    return P3(q[0], h, q[1])


NEARC, FARC = chair_pt(0, 0, 1), chair_pt(0, 0, -1)
CHERRY = ["#4a1c0e", "#7c3618", "#a65426", "#c87a3c"]
SKIN, ROSE = "#ffd9c4", "#f0786c"
RED, GREEN, CREAM = "#b8181e", "#2c6a3c", "#efe4cc"



class Turn:
    """The rocking: every point turns about where the runners touch, the skirt and the feet less and less."""

    def __init__(q, a):
        q.a = a

    def at(q, p, w=1.0, far=0.0):
        c = (NEARC[0] * (1 - far) + FARC[0] * far, NEARC[1] * (1 - far) + FARC[1] * far)
        r = math.radians(q.a * w)
        x, y = p[0] - c[0], p[1] - c[1]
        return c[0] + x * math.cos(r) - y * math.sin(r) + 0.35 * q.a * w, c[1] + x * math.sin(r) + y * math.cos(r)

    def pts(q, ps, w=1.0, far=0.0):
        return [q.at(p, w, far) for p in ps]

    def cloth(q, ps):
        """Points of the skirt: from the lap down they follow less."""
        return [q.at(p, float(smooth(700, 662, p[1]))) for p in ps]


CEL = 5                                                               # the light on what moves comes in this many steps


def rocker(g, T, side):
    """One side of the chair's frame. side: 1 near, -1 far."""
    far = 0.0 if side > 0 else 1.0
    P = lambda s_, h: T.at(chair_pt(s_, h, side), 1.0, far)  # noqa: E731
    z = 1.0 if side > 0 else 0.86
    wd = CHERRY[2]
    # the runner: an arc of a big circle
    R = 150.0
    rp = [P(s_, R - math.sqrt(R * R - s_ * s_) + 1.8) for s_ in (-60, -48, -36, -24, -12, 0, 12, 24, 36, 48, 54)]
    g.limb(rp, [1.6 * z, 1.9 * z] + [2.4 * z] * 8 + [1.8 * z], wd, r=2.2, sp=0.25)
    for s0, s1 in ((22, 25), (-21, -27)):
        g.limb([P(s0, 44), P((s0 + s1) / 2, 26), P(s1, 6)], [2.2 * z, 2.9 * z, 1.9 * z], wd, sp=0.25)
        g.limb([P((s0 + s1) / 2 - 0.2, 27), P((s0 + s1) / 2 + 0.2, 23)], [3.4 * z, 3.4 * z], wd, ol=0.5, sp=0.3)
    g.limb([P(23, 20), P(-24, 19)], [1.4 * z, 1.4 * z], wd)
    return P, z, wd


def chair_back(g, T):
    for side in (-1,):
        rocker(g, T, side)
    P = lambda s_, h, w_: T.at(chair_pt(s_, h, w_), 1.0, (1 - w_) / 2)  # noqa: E731
    wd = CHERRY[2]
    # posts, spindles, the crest rail with its curl
    g.limb([P(-23, 44, -1), P(-32, 90, -1), P(-41, 134, -1)], [2.4, 2.4, 2.0], wd, sp=0.25)
    for w_ in (-0.6, -0.2, 0.2, 0.6):
        g.limb([P(-24, 46, w_), P(-32, 90, w_), P(-39, 128, w_)], [1.3, 1.7, 1.2], wd, ol=0.6)
    g.limb([P(-23, 44, 1), P(-32, 90, 1), P(-41, 134, 1)], [2.8, 2.8, 2.4], wd, sp=0.25)
    g.blob([P(-38, 124, -1.12), P(-38, 125, 0), P(-38, 124, 1.12), P(-42, 137, 1.2), P(-44, 146, 0.6), P(-45, 149, 0), P(-44, 146, -0.6), P(-42, 137, -1.2)], wd, r=3.0, sp=0.3)
    # a patchwork quilt hung over it
    q = [P(-46, 139, -0.75), P(-47, 146, 0), P(-46, 141, 0.95), P(-42, 118, 1.12), P(-37, 92, 1.16), P(-34, 80, 1.05), P(-36, 86, 0.2), P(-38, 96, -0.7)]

    def patch(X, Y, d):
        ax, ay = P(-46, 141, 0.0), P(-46, 141, 1.0)
        bx = P(-37, 92, 0.0)
        u = ((X - ax[0]) * (ay[0] - ax[0]) + (Y - ax[1]) * 0) / max((ay[0] - ax[0]) ** 2, 1) * 1.6
        v = (Y - ax[1]) / max(bx[1] - ax[1], 1) * 3.6
        i, j = np.floor(u), np.floor(v)
        k = np.mod(i * 2 + j * 3, 5)
        c = np.zeros(X.shape + (3,), np.float32)
        for n, h in enumerate(("#a8302c", "#e2cfa6", "#2f5f86", "#cf9434", "#3f7048")):
            c = np.where((k == n)[..., None], C(h), c)
        fu, fv = u - i, v - j
        return c * (1 - 0.45 * (np.minimum(np.minimum(fu, 1 - fu) * 9, np.minimum(fv, 1 - fv) * 9) < 0.9))[..., None]
    g.blob(q, patch, r=4.0, flat=0.5)


def chair_front(g, T):
    P, z, wd = rocker(g, T, 1)
    g.limb([P(24, 43), P(-25, 42)], [2.6, 2.6], wd, sp=0.25)


def chair_arm(g, T, side):
    P = lambda s_, h: T.at(chair_pt(s_, h, side), 1.0, (1 - side) / 2)  # noqa: E731
    wd = CHERRY[2]
    g.limb([P(20, 44), P(18, 56), P(19, 70)], [2.0, 2.7, 1.8], wd, sp=0.25)
    g.limb([P(-30, 74), P(-8, 73), P(14, 72), P(24, 70)], [2.2, 2.4, 3.0, 3.4], wd, r=3.0, sp=0.35)


def head(g, H, e):
    """Her head, about H(x, y) with (0, 0) between the eyes' height and the ear; she looks to the left and a little at us."""
    hair = lambda X, Y, d: np.array([0.90, 0.96, 1.16], np.float32) + 0 * X[..., None]  # noqa: E731
    strand = lambda cx, cy, f, ph=0.0: (lambda X, Y, d: 0.8 * np.sin(np.hypot(X - H(cx, cy)[0], Y - H(cx, cy)[1]) * f + ph))  # noqa: E731
    hl = "#4c3a52"
    B = lambda pts, *a, **k: g.blob([H(*p) for p in pts], *a, **k)  # noqa: E731
    # the bun, and holly in it
    B([(4, -18), (9, -23), (16, -22), (19, -16), (16, -10), (8, -10)], hair, r=6, line=hl, bump=strand(11, -14, 1.35))
    # the back of the hair, behind the ear
    B([(-7, -13), (1, -17), (10, -15), (16, -8), (17, 1), (13, 9), (6, 12), (2, 6), (0, -4)], hair, r=8, line=hl, bump=strand(-16, 8, 1.1))
    # face: brow, the far cheek, the chin, the jaw
    skin = lambda X, Y, d: lerp(lerp(C(SKIN), C("#e89a72"), 0.30 * smooth(-3.0, 0, d)), C(ROSE), 0.70 * np.clip(1.25 - np.hypot((X - H(-4.5, 6)[0]) / 6.2, (Y - H(-4.5, 6)[1]) / 5.0), 0, 1)  # noqa: E731
                                + 0.7 * np.clip(1.2 - np.hypot((X - H(-14.2, 5)[0]) / 2.8, (Y - H(-14.2, 5)[1]) / 4.2), 0, 1))
    B([(-13.2, -8), (-14.4, -3), (-15.4, 3), (-15.2, 8), (-12, 12.5), (-8, 15), (-3, 14.6), (3, 11), (6.5, 5), (7, -4), (4, -11), (-5, -13)], skin, r=10, line="#6a2a20", flat=0.25)
    # the double chin's crease, a dimple
    e_ = e["eyes"]
    # hair in front: swept up from the brow in two soft rolls, a curl before the ear
    B([(-14.2, -6), (-14.6, -11), (-10, -16.5), (-3, -17.5), (3, -15), (0, -10.5), (-6, -9.6), (-11, -8)], hair, r=5, line=hl, bump=strand(-8, 2, 1.1))
    B([(-1, -14), (5, -15.5), (11, -11), (13, -3), (11, 4), (7.5, 8), (5.6, 3), (6, -3), (3, -9)], hair, r=5, line=hl, bump=strand(-8, 4, 1.05, 1.0))
    # brows
    by = -6.0 - 1.6 * e["brow"]
    for x0, x1, k in ((-13.4, -9.8, 0.0), (-4.6, 0.8, 0.0)):
        m = (x0 + x1) / 2
        g.limb([H(x0, by + 0.8 + k), H(m, by - 0.5), H(x1, by + 0.7)], [0.7, 1.1, 0.65], "#eef0ff", ol=0.35, line="#8a5a4c")
    # eyes
    for x, w_, near in ((-11.6, 1.55, 0), (-2.4, 2.1, 1)):
        ey = -1.4
        if e_ in ("down", "shut", "happy"):
            s_ = -1.0 if e_ == "happy" else 1.0
            y1 = ey + dict(down=1.4, shut=0.9, happy=-1.0)[e_]
            g.stroke([H(x - w_, y1 - 0.9 * s_), H(x - w_ * 0.4, y1 + 0.15 * s_), H(x + w_ * 0.5, y1 + 0.15 * s_), H(x + w_, y1 - 0.8 * s_)], 0.75 if e_ != "happy" else 0.95, "#2c1014")
            if e_ == "down":
                g.stroke([H(x - w_, y1 - 2.2), H(x, y1 - 2.7), H(x + w_, y1 - 2.0)], 0.3, "#b0705c")
        else:
            gx, gy = dict(up=(-0.4, -1.1), us=(0.7, 0.1), fire=(-0.8, 0.5))[e_]
            c = H(x, ey)
            g.ell(c, (w_ + 0.35) * 1.2, 3.1, "#fffaf0", ol=0.4, line="#4a2420", r=0.5, em=np.array([0.25, 0.22, 0.2]))
            c = H(x + gx, ey + gy)
            g.ell(c, 1.55, 1.95, "#20344e", ol=0, r=0.5)
            sl = g.sl(c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2)
            q = circle(g.X[sl], g.Y[sl], (c[0] - 0.55, c[1] - 0.65), 0.55)
            g.em[sl] += aa(q)[..., None] * 0.85
            g.stroke([H(x - w_ - 0.3, ey - 1.3), H(x, ey - 2.7), H(x + w_ + 0.4, ey - 1.5)], 0.42, "#3a1a1c")
    # mouth
    mo = e["mouth"]
    if mo == "soft":
        g.stroke([H(-12.3, 8.2), H(-10.5, 9.4), H(-7.6, 9.6), H(-5.2, 8.2)], 0.5, "#8c2a28")
    elif mo == "smile":
        g.stroke([H(-13.2, 7.3), H(-11.2, 9.6), H(-7.6, 10.2), H(-4.0, 7.2)], 0.55, "#8c2a28")
        g.stroke([H(-4.4, 6.6), H(-3.4, 7.4)], 0.4, "#b05040")
    elif mo == "open":
        B([(-12.8, 7.4), (-9, 8.2), (-4.6, 7.0), (-5.6, 10.6), (-8.6, 12.2), (-11.6, 10.6)], "#7a1a1c", r=1, ol=0.5, line="#5a1416")
        g.stroke([H(-10.6, 10.9), H(-7.6, 11.2)], 0.7, "#e07060")
    elif mo == "o":
        g.ell(H(-9.2, 9.4), 1.7, 2.0, "#7a1a1c", ol=0.5, line="#5a1416")
    # nose: a small round one, it takes the light
    g.ell(H(-10.0, 3.4), 3.2, 2.8, "#f0a07c", r=2.5, ol=0, sp=0.2)
    g.stroke([H(-9.6, 5.6), H(-8.2, 5.3), H(-7.8, 4.0)], 0.35, "#a8523c")
    # spectacles: round, gold, low on the nose; the far glass is the narrower
    sy = 1.0 + 2.4 * e["spec"]
    for x, a_ in ((-12.6, 2.9), (-3.2, 4.1)):
        c = H(x, sy)
        sl = g.sl(c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6)
        d = ellipse(g.X[sl], g.Y[sl], c, a_ * 1.27, 5.2)
        g.em[sl] += (aa(d) * 0.05)[..., None] * np.array([1.0, 0.9, 0.7])
        gl = aa(np.abs(g.X[sl] - c[0] + 0.9 * (g.Y[sl] - c[1]) + 1.6) - 0.55) * aa(d + 0.9) * (g.Y[sl] < c[1] + 0.6)
        g.em[sl] += (gl * (0.34 if x > -5 and e_ in ("down", "shut", "happy") else 0.0))[..., None]
        g.tint(sl, aa(np.abs(d) - 0.55), "#6a3c10")
        g.em[sl] += (aa(np.abs(d) - 0.45) * np.clip(0.12 - (g.X[sl] - c[0]) * 0.08 - (g.Y[sl] - c[1]) * 0.05, 0, 1) * 0.8)[..., None] * np.array([1.0, 0.75, 0.3])
    g.stroke([H(-9.8, sy - 0.6), H(-8.6, sy - 1.3), H(-7.2, sy - 0.8)], 0.55, "#7a4614")
    g.stroke([H(0.9, sy - 0.6), H(6.6, -1.0)], 0.5, "#6a3c10")
    # holly
    for x, y, r_ in ((4.6, -17.6, -35), (9.6, -19.8, 30)):
        g.ell(H(x, y), 4.2, 1.9, "#2c7038", turn=r_, ol=0.5, r=1.5)
    for x, y in ((6.6, -18.0), (7.9, -17.0), (7.3, -19.4)):
        g.ell(H(x, y), 1.3, 1.3, "#d82020", ol=0.4, sp=0.6)


def hand(g, c, turn, near=True):
    """A plump hand holding an edge: palm, fingers curled over, a thumb."""
    q = math.radians(turn)
    H = lambda x, y: (c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q))  # noqa: E731
    g.blob([H(-3, -2.6), H(1, -3.4), H(4.4, -2.2), H(4.8, 1.6), H(1.6, 3.4), H(-2.6, 2.6)], SKIN, r=3.5, line="#7a3424")
    for i in range(4):
        g.limb([H(-1.2, -2.0 + 1.5 * i), H(-4.6, -2.2 + 1.5 * i)], [0.95, 0.85], SKIN, ol=0.35, line="#a8543c", r=1)


def mrs(X, Y, p):
    """Mrs. Claus in her chair. p: a (the rock, degrees, + back), tilt (her head, + up), face, page (0..1 turning, None),
    reach (0..1: her near hand goes out to the fire with a cookie)."""
    g = G(X, Y)
    T = Turn(p.get("a", 0.0))
    e = dict(eyes="down", mouth="soft", spec=0.0, brow=0.0)
    e.update(p.get("face", {}))
    chair_back(g, T)
    chair_arm(g, T, -1)
    red = C(RED)  # noqa: E731
    # feet first: on the floor, whatever the chair does
    for x, y in ((130, 701), (146, 706)):
        g.blob([(x - 7, y - 1), (x - 6, y - 5), (x, y - 6.5), (x + 6, y - 8), (x + 9, y - 4), (x + 9, y + 1.4), (x - 4, y + 2)], "#3a2420", r=4, sp=0.5)
        g.stroke([(x - 6, y + 1.4), (x + 8, y + 1.0)], 0.6, "#1a0e0c")
    # the skirt: lap, knees, a long fall in folds to the hem with its white fur
    sk = T.cloth([(194, 650), (178, 643), (160, 645), (146, 648), (137.5, 654), (134.5, 664), (131, 680), (127, 692), (140, 698.5), (158, 700), (176, 694), (188, 682), (198, 668)])

    def folds(X, Y, d):
        q = (X - 160) / (18 + 0.38 * np.clip(Y - 650, 0, 60))
        return 2.4 * np.sin(q * 8.5 + 0.5) * smooth(652, 684, Y)
    g.blob(sk, red, r=9, bump=folds)
    hem = T.cloth([(127, 691), (140, 697.5), (158, 699), (176, 693)])
    g.limb(curve(hem, 5), [2.7] * 16, "#efe8e6", r=2.6)
    # apron over the lap
    ap = T.cloth([(182, 645), (164, 645.5), (149, 648.5), (141, 655), (138.5, 666), (136, 680), (147, 685), (160, 686), (164, 674), (167, 662), (178, 656)])
    g.blob(ap, CREAM, r=7, bump=lambda X, Y, d: 0.7 * folds(X, Y, d), line="#6a4a40", ol=0.6)
    # body
    bo = T.pts([(170, 606), (180, 603), (192, 608), (198, 624), (199, 642), (194, 654), (176, 653), (166, 642), (163, 626), (164, 613)])
    g.blob(bo, red, r=11, bump=lambda X, Y, d: 0.0 * X)
    # the far arm and hand, under the book
    far = T.pts([(168, 614), (157, 630), (146, 634)])
    g.limb(far, [6, 5.2, 4.0], red)
    g.limb(T.pts([(148.5, 634), (145.5, 634.5)]), [4.3, 4.1], "#efe8e6", r=3)
    if not p.get("reach"):
        hand(g, T.at((141.5, 634)), 8)
    # collar, chin's shadow
    g.blob(T.pts([(160, 599), (170, 596), (180, 600), (178, 609), (168, 612), (161, 608)]), CREAM, r=3, bump=lambda X, Y, d: 0.7 * np.sin(X * 1.6))
    g.ell(T.at((163.5, 608)), 1.9, 2.1, "#2e6e94", sp=0.8, ol=0.6)
    # the shawl: knitted, green, its edge scalloped in cream
    sh = T.pts([(178, 598), (187, 600), (196, 608), (201, 622), (202, 638), (194, 646), (186, 640), (180, 634), (172, 624), (166, 614), (172, 606)])
    knit = lambda X, Y, d: 0.9 * np.sin((X + Y) * 0.52)  # noqa: E731
    g.blob(sh, lambda X, Y, d: lerp(C(GREEN), C("#e9dcb8"), ((np.abs(d + 3.4) < 0.8) | (np.abs(d + 5.6) < 0.45)).astype(np.float32)), r=9, bump=knit)
    edge = curve(T.pts([(166, 614), (172, 624), (180, 634), (186, 640), (194, 646)]), 4)
    for i, q in enumerate(edge[1:]):
        g.limb([q, (q[0] - 1.6, q[1] + 4.4)], [0.8, 0.5], "#e9dcb8", ol=0.35, r=1)
    # head on its neck
    hc = T.at((171, 584))
    HZ = 1.27
    tl = p.get("tilt", -10) + T.a
    q = math.radians(tl)
    piv = T.at((176, 599))
    lift = p.get("lift", 0.0)

    def H(x, y):
        x, y = hc[0] + x * HZ - piv[0], hc[1] + y * HZ - piv[1]
        return piv[0] + x * math.cos(q) - y * math.sin(q), piv[1] + x * math.sin(q) + y * math.cos(q) - lift
    g.dark([H(-13, 6), H(-8, 18), H(4, 16), H(8, 6)], 0.55, 7, (1, 3))
    head(g, H, e)
    # the book: big, old, open on her knees; the near half is toward us
    if not p.get("reach"):
        book(g, T, p.get("page"))
    if p.get("reach"):                                                 # it lies shut in her lap meanwhile
        g.blob(T.pts([(150, 641), (166, 637), (180, 645), (164, 651)]), "#8a2418", smooth_=False, r=1.5, tilt=(0, -0.6), sp=0.2)
        g.blob(T.pts([(150, 641), (164, 651), (164, 654.5), (150, 644.5)]), "#e0c894", smooth_=False, r=0.6, ol=0.5)
        g.blob(T.pts([(164, 651), (180, 645), (180, 648.5), (164, 654.5)]), "#6a1810", smooth_=False, r=0.6, ol=0.5)
        g.ell(T.at((165, 644)), 3.4, 1.8, "#e0ac48", ol=0, tilt=(0, -0.5))
    chair_front(g, T)
    chair_arm(g, T, 1)
    # near arm, over the chair's
    if p.get("reach"):
        el, ha = np.array(T.at((166, 645))), np.array([129.0, 634.0])   # the elbow stays low; the forearm comes toward the fire, and us
        g.limb([T.at((190, 617)), T.at((184, 636)), tuple(el)], [7.6, 7.8, 7.0], RED, bump=lambda X, Y, d: 0.8 * np.sin(X * 0.42 - Y * 0.36))
        g.limb([tuple(el), tuple(ha + (el - ha) * 0.18)], [7.0, 5.4], RED, bump=lambda X, Y, d: 0.7 * np.sin(X * 0.5))
        c = ha + (el - ha) * 0.17
        g.limb([tuple(c), tuple(ha + (el - ha) * 0.07)], [5.6, 5.4], "#efe8e6", r=3)
        if p.get("cookie", 1):
            cookie(g, (ha[0] - 8.0, ha[1] - 2.5), 5.6)
        hand(g, tuple(ha), 4)
    else:
        a = T.pts([(193, 617), (193, 639), (176, 645)])
        g.limb(a, [7.4, 6.6, 4.8], red, bump=lambda X, Y, d: 0.7 * np.sin(X * 0.42 - Y * 0.36))
        g.limb(T.pts([(177, 645.6), (173.5, 646.8)]), [5.0, 4.8], "#efe8e6", r=3)
        lift_ = p.get("hand", (0, 0))
        hand(g, T.at((168.0 + lift_[0], 648.5 + lift_[1])), 12)
    fy = 650.0
    return g.lit([((52, fy, 55), WARM * 1.75, 130.0, 0.22), ((0.62, -0.62, -0.42), MOON * 1.25, None, 0.0), ((0.1, -0.5, 0.85), np.array([0.30, 0.20, 0.17]), None, 0.3),
                  ((262, 600, 50), np.array([1.0, 0.62, 0.3]) * 0.40, 60, 0.2)], (0.20, 0.115, 0.135), 12)


CATS = ["#23232e", "#3e3e4c", "#5c5a68"]


def cat(X, Y, p):
    """The cat, sitting with its back half to us and its nose to the fire. p: head "fire", "up", "us", "doze", "door"; tail -1..1; ear."""
    g = G(X, Y)
    bx, by = 93.0, 712.0
    P = lambda x, y: (bx + x, by + y)  # noqa: E731
    tab = lambda X, Y, d: ramp(CATS, np.clip(0.42 + 0.55 * np.sin((Y - by) * 0.95 + 1.6 * np.sin((X - bx) * 0.28)) * smooth(-1, -4, d) * 0.6, 0, 1))  # noqa: E731
    wh, ol = "#f2ebe6", "#120e18"
    tl = p.get("tail", 0.0)
    # tail: round from behind, its tip beats on the boards
    q = curve([P(11, -5), P(18, -1.5), P(23 + 1.5 * tl, -4 - 1.0 * abs(tl)), P(27 + 1.0 * tl, -9 - 4 * tl), P(25.5 + 3.5 * tl, -14 - 4 * tl)], 5)
    n = len(q)
    g.limb(q, [3.0] * (n - 5) + [2.8, 2.6, 2.3, 1.9, 1.4], lambda X, Y, d: lerp(tab(X, Y, d), C(wh), smooth(-9 - 4 * tl, -12 - 4 * tl, Y - by)), line=ol)
    # body: a pear
    g.blob([P(-4, -29), P(3, -27), P(9, -20), P(13, -10), P(13, -2), P(6, 1), P(-6, 1), P(-10, -3), P(-10, -13), P(-9, -22)], tab, r=10, line=ol)
    g.blob([P(3, -13), P(10, -13), P(14, -6), P(12, 0), P(4, 1), P(0, -5)], tab, r=6, line=ol, ol=0.5)
    # chest, front leg, paws
    g.blob([P(-9, -25), P(-5, -24), P(-5, -14), P(-7, -8), P(-10.6, -12), P(-11, -19)], wh, r=4, ol=0)
    g.limb([P(-8, -14), P(-9.5, -1.6)], [2.7, 2.1], lambda X, Y, d: lerp(tab(X, Y, d), C(wh), smooth(-6, -4, Y - by)), line=ol, ol=0.6)
    g.ell(P(-11, -0.6), 3.4, 1.9, wh, line=ol, ol=0.6)
    g.ell(P(6, 0.2), 4.4, 2.0, wh, line=ol, ol=0.6)
    h = p.get("head", "fire")
    hx, hy, tn = dict(fire=(-5, -35, 0), up=(-3.6, -36.5, 24), us=(-4, -35.5, 0), doze=(-6.6, -32.5, -14), door=(-4.5, -36, 8))[h]
    hx, hy = hx + p.get("dx", 0), hy + p.get("dy", 0)
    a = math.radians(tn)
    H = lambda x, y: P(hx + x * math.cos(a) - y * math.sin(a), hy + x * math.sin(a) + y * math.cos(a))  # noqa: E731
    ear = p.get("ear", 0.0)
    f = 0.0 if h != "us" else 3.2                                      # how far the face is turned to us
    g.dark([H(-8, 0), H(-4, 12), H(6, 10), H(8, 0)], 0.5, 5)
    for x, k in ((-5.0 + f * 0.6, 0), (5.0 + f * 0.2, 1)):
        e_ = ear if k else 0
        g.blob([H(x - 3.6, -4), H(x - 2.2 + e_, -12.5 + abs(e_) * 0.6), H(x + 0.6 + e_, -12.2 + abs(e_) * 0.6), H(x + 3.6, -4)], tab, r=3, line=ol)
        g.blob([H(x - 1.8, -5), H(x - 1.2 + e_, -10.4), H(x + 1.4, -5)], "#c8787c", r=2, ol=0)
    g.blob([H(-8.6, -2), H(-5, -7.6), H(1, -8.2), H(7, -6.4), H(9, 0), H(7, 5.6), H(1, 8), H(-5.6, 7), H(-9, 3)], tab, r=8, line=ol)
    m = -5.6 + f * 1.3
    g.blob([H(m - 3.8, 2.6), H(m, 0.4), H(m + 4.0, 2.4), H(m + 3.2, 6.0), H(m - 0.6, 7.2), H(m - 3.4, 5.6)], wh, r=3, ol=0)
    g.blob([H(m - 0.8, -7), H(m + 0.8, -7), H(m + 1.2, 1), H(m - 1.2, 1)], wh, r=2, ol=0)
    g.ell(H(m - 0.4, 1.9), 1.15, 0.85, "#e07c78", ol=0.3, r=1)
    g.stroke([H(m - 0.4, 2.8), H(m - 0.4, 4.0), H(m - 2.0, 4.8)], 0.32, "#4a2c30")
    g.stroke([H(m - 0.4, 4.0), H(m + 1.3, 4.8)], 0.32, "#4a2c30")
    for x, w_ in ((m - 3.5, 1.25 + 0.12 * f), (m + 3.6, 1.7)):
        c = H(x, -1.8)
        if h == "doze" or p.get("blink"):
            g.stroke([H(x - w_, -1.6), H(x, -1.0), H(x + w_, -1.6)], 0.45, "#120e18")
        else:
            gx, gy = dict(fire=(-0.45, 0.2), up=(-0.2, -0.9), us=(0, 0), door=(-0.6, -0.3))[h]
            g.ell(c, w_ + 0.35, 1.7, "#b8d83c", ol=0.5, line=ol, r=0.5, em=np.array([0.16, 0.30, 0.0]))
            c2 = H(x + gx, -1.8 + gy)
            g.ell(c2, 0.75, 1.5, "#0a0a10", ol=0, r=0.5)
            sl = g.sl(c2[0] - 2, c2[1] - 2, c2[0] + 2, c2[1] + 2)
            g.em[sl] += aa(circle(g.X[sl], g.Y[sl], (c2[0] - 0.5, c2[1] - 0.8), 0.45))[..., None] * 0.8
    for sg in (-1, 1):
        for k in (0, 1):
            g.stroke([H(m + sg * 2.4, 3.6 + k), H(m + sg * 8.5, 2.6 + 2.2 * k)], 0.2, "#d8d0d0", 0.55)
    # collar and bell
    g.limb([H(-6, 8.6), H(0, 10.0), H(6.4, 8.0)], [1.3, 1.4, 1.2], "#c02020", r=1.4, ol=0.5)
    g.ell(H(-3.4, 11.0), 1.7, 1.7, "#e8b03a", ol=0.5, sp=0.8)
    return g.lit([((46, 660, 26), WARM * 1.9, 75.0, 0.12), ((0.72, -0.62, -0.30), MOON * 1.1, None, 0.0), ((0.3, -0.5, 0.8), np.array([0.34, 0.24, 0.24]), None, 0.3)], (0.24, 0.15, 0.18), CEL)


CATPOSES = [dict(), dict(tail=0.5), dict(tail=1.0), dict(ear=1.6), dict(blink=1), dict(head="up"), dict(head="us"), dict(head="doze"), dict(head="door")]


def cookie(g, c, r):
    """A gingerbread star? a round one, iced: it must read at six pixels."""
    g.ell(c, r, r * 0.95, "#c87c34", r=2, ol=0.8)
    sl = g.sl(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
    X, Y = g.X[sl] - c[0], g.Y[sl] - c[1]
    q = np.hypot(X, Y)
    g.tint(sl, aa(q - r * (0.66 + 0.10 * np.sin(np.arctan2(Y, X) * 6))), "#fff4e4")
    for i in range(3):
        a = i * TAU / 3 + 0.4
        g.tint(sl, aa(np.hypot(X - math.cos(a) * r * 0.32, Y - math.sin(a) * r * 0.32) - r * 0.16), "#d02420" if i else "#2a8040")


def book(g, T, page):
    f0, n0, f1, n1 = (143, 641), (168, 653), (126, 611), (152, 622)    # bottom far, bottom near, top far, top near
    mid = lambda a, b, t=0.5: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)  # noqa: E731
    s0, s1 = mid(f0, n0, 0.48), mid(f1, n1, 0.48)
    q = lambda *ps: T.pts(ps)  # noqa: E731
    up = 3.0
    # the covers and the block of the pages
    g.blob(q((f1[0] - 1.5, f1[1] + 1), (n1[0], n1[1] + 1.5), (n0[0] + 1.6, n0[1] + 1), (n0[0] + 1.6, n0[1] + 4.6), (s0[0], s0[1] + 7), (n1[0] - 1, n1[1] + 5.4), (f1[0] - 2, f1[1] + 4.6)), "#7a2418", smooth_=False, r=2, sp=0.2)
    g.blob(q((f1[0], f1[1] + 0.5), n1, n0, (n0[0], n0[1] + 2.6), (n1[0], n1[1] + 2.8), (f1[0], f1[1] + 3)), lambda X, Y, d: C("#d8c090") * (0.8 + 0.25 * (np.mod(Y - 0.75 * X, 1.4) < 0.7))[..., None], smooth_=False, r=0.5, ol=0)

    def leaf(a0, a1, b0, b1, seed, tone=1.0, tl=(0, 0)):
        """Between the spine a0-a1 (foot, head) and the outer edge b0-b1, bulging."""
        c0, c1 = mid(a0, b0, 0.45), mid(a1, b1, 0.45)
        pts = [a0, (c0[0], c0[1] - up), b0, b1, (c1[0], c1[1] - up), a1]
        o = np.array(T.at(a1))
        ux, uy = np.array(T.at(b1)) - o, np.array(T.at(a0)) - o
        det = ux[0] * uy[1] - ux[1] * uy[0]

        def ink(X, Y, d):
            x, y = X - o[0], Y - o[1]
            u, v = (x * uy[1] - y * uy[0]) / det, (ux[0] * y - ux[1] * x) / det
            v = v + 0.10 * np.sin(np.clip(u, 0, 1) * math.pi)
            ln = np.mod(v * 9, 1.0)
            txt = (ln < 0.42) & (u > 0.16) & (u < 0.86) & (v > 0.12) & (v < 0.93) & (u < 0.62 + 0.24 * hash2(np.floor(v * 9), 1, seed))
            if seed == 2:
                pic = (u > 0.14) & (u < 0.88) & (v > 0.10) & (v < 0.52)
                txt = txt & (v > 0.58)
                c = np.where(pic[..., None], np.where((v > 0.36)[..., None], C("#dfe9f4"), np.where((np.hypot(u - 0.62, (v - 0.22) * 0.9) < 0.10)[..., None], C("#ffe89a"), C("#4a78b8"))), C("#f6ead0"))
                c = np.where((pic & (np.abs(u - 0.36) < 0.16 * np.clip((v - 0.16) / 0.24, 0, 1)) & (v < 0.42))[..., None], C("#c02a24"), c)
            else:
                c = np.zeros(X.shape + (3,), np.float32) + C("#f6ead0")
            return np.where(txt[..., None], C("#9a7c5c"), c) * (1 - 0.35 * np.exp(-np.clip(u, 0, 1) * 9))[..., None]
        g.blob(T.pts(pts), ink, smooth_=False, r=1.0, ol=0.5, line="#5a3a24", tilt=tl, tone=tone)
    leaf(s0, s1, f0, f1, 2, 1.0, (-0.35, -0.1))
    leaf(s0, s1, n0, n1, 5, 1.0, (0.1, -0.2))
    if page:                                                           # a leaf on its way over, from the near side to the far
        a = math.pi * page
        ex, ey = math.cos(a), math.sin(a)
        near, farv = np.array(n0) - np.array(s0), np.array(f0) - np.array(s0)
        v = near * max(ex, 0) + farv * max(-ex, 0) + np.array([1.5, -12.0]) * ey
        b0, b1 = (s0[0] + v[0], s0[1] + v[1]), (s1[0] + v[0], s1[1] + v[1])
        leaf(s0, s1, b0, b1, 5, 1.05, (-0.5 * ey, 0))
    g.stroke(T.pts([s0, (s0[0] + 1.5, s0[1] + 6), (s0[0] - 0.5, s0[1] + 10)]), 0.7, "#c02a24")


# =============================================================================== the outside ==
NIGHTLAMPS = [((0.50, -0.80, 0.34), np.array([0.70, 0.84, 1.08]) * 0.95, None, 0.02)]
NIGHTAMB = (0.13, 0.19, 0.40)
SNOW = "#e6eefc"
RIDGE = [(-12, 191), (20, 192), (60, 190), (100, 187.5), (150, 188.5), (200, 187), (250, 188.5), (300, 186), (334, 188)]
EAVE = [(334, 300), (322, 306), (306, 304), (292, 309), (270, 306), (252, 311), (232, 306), (214, 308), (196, 304), (176, 310), (156, 307), (140, 311), (118, 305), (98, 309), (80, 305), (62, 310), (44, 306), (26, 311), (10, 305), (-12, 309)]
MOONAT, MOONR = (214.0, 72.0), 47.0
EAVEBULBS = [(x, float(np.interp(x, [q[0] for q in EAVE[::-1]], [q[1] for q in EAVE[::-1]])) - 9 + 3 * math.sin(x * 0.21), i) for i, x in enumerate(range(12, 320, 21))]


def sky(s):
    w = s.win(0, 0, 320, 204)
    X, Y = s.grid(w)
    c = ramp(["#070b26", "#0c1640", "#16296a", "#264a94", "#4a7cbc"], np.clip(Y / 196, 0, 1) ** 1.25)
    q = np.hypot(X - MOONAT[0], Y - MOONAT[1])
    c = c + (1 - c) * np.array([0.42, 0.56, 0.86]) * (0.78 * np.exp(-np.maximum(q - MOONR, 0) / 24) + 0.10)[..., None] * smooth(330, 40, q)[..., None]
    n = fbm(X + 1.2 * Y, Y, (80, 13), 73, 4)
    c = lerp(c, C("#86a8dc"), 0.36 * smooth(0.54, 0.80, n) * smooth(10, 70, Y))
    # the moon: seas, rays, a soft edge of light
    d = q - MOONR
    mx, my = (X - MOONAT[0]) / MOONR, (Y - MOONAT[1]) / MOONR
    sea = np.zeros(X.shape, np.float32)
    for x, y, a, b in ((-0.35, -0.30, 0.34, 0.28), (0.12, -0.38, 0.24, 0.20), (0.38, -0.12, 0.22, 0.26), (-0.55, 0.10, 0.20, 0.34), (-0.18, 0.24, 0.30, 0.16), (0.58, -0.38, 0.12, 0.14)):
        sea = np.maximum(sea, smooth(1.55, 0.35, np.hypot((mx - x) / a, (my - y) / b) + 1.1 * (fbm(X, Y, 13, 61, 4) - 0.5)))
    mz = np.sqrt(np.clip(1 - (q / MOONR) ** 2, 0, 1))
    lam = np.clip(mx * 0.52 - my * 0.38 + mz * 0.77, 0, 1)
    v = 0.10 + 0.86 * lam ** 0.75 - 0.24 * sea + 0.30 * (fbm(X, Y, 15, 62, 4) - 0.5)
    for x, y, r in ((-0.05, 0.72, 0.09), (0.30, 0.46, 0.06), (-0.44, 0.60, 0.05), (0.62, 0.22, 0.05)):
        e = np.hypot(mx - x, my - y)
        v = v + 0.12 * smooth(r * 3.4, r, e) * (0.6 + 0.4 * np.sin(np.arctan2(my - y, mx - x) * 9)) - 0.12 * (e < r * 0.7)
    c = lerp(c, ramp(["#4c62a0", "#7288ba", "#a4b4d2", "#d6d8d8", "#f4ead0", "#fff8e2"], steps(v, 12, 0.5)), aa(d))
    # hills and the wood behind the ridge
    h = 160 - 20 * noise(X, 0 * X, 66, 81) - 7 * noise(X, 0 * X, 21, 82)
    k = steps(np.clip(0.55 + 0.6 * (fbm(X + Y, Y, (17, 9), 83, 3) - 0.5) + 0.25 * (X - 160) / 160, 0, 1), 4, 0.3)
    c = lerp(c, lerp(ramp(["#2a4c90", "#4470b4", "#7ea6dc", "#a8c8ee"], k), C("#4f7cc0"), 0.55 * smooth(150, 186, Y)), aa(h - Y))
    for z, cell, ht, col, sd in ((0, 5.5, 13, ("#16306a", "#2a5296"), 3), (1, 9.0, 24, ("#0b1c48", "#1e4184"), 5)):
        for o in (0, 1):
            j = np.floor(X / cell + 0.5 * o)
            wx = (X / cell + 0.5 * o - j - 0.5) * cell + 1.5 * (hash2(j, o, sd + 1) - 0.5)
            top = 188 - ht * (0.55 + 0.6 * hash2(j, o, sd)) * (1 + 0.35 * np.cos((X - 160) / 60.0) * -1)
            r = np.maximum(Y - top, 0)
            hw = r * 0.26 * (0.62 + 0.55 * (1 - np.mod(r / 3.6, 1.0)))
            d = np.maximum(np.abs(wx) - hw, top - Y)
            c = lerp(c, lerp(C(col[0]), C(col[1]), ((wx > hw * 0.15) & (np.mod(r / 3.6, 1.0) < 0.45)).astype(np.float32)), aa(d))
    s.paint(w, c)
    s.skyw = w


def nightlife(s):
    """Stars that twinkle, the northern light."""
    w = s.win(0, 0, 320, 150)
    rng = np.random.default_rng(33)
    st = []
    while len(st) < 120:
        x, y = rng.uniform(1, 319), rng.uniform(1, 150) ** 1.0
        if math.hypot(x - MOONAT[0], y - MOONAT[1]) > MOONR + 12 and rng.uniform() > y / 190:
            st.append((math.floor(x) + 0.5, (math.floor(y / ASPECT) + 0.5) * ASPECT, rng.integers(0, 6), rng.uniform(0.35, 1.0) ** 1.6))
    st += [(38.5, 30.6, 0, 1.6), (96.5, 63.0, 2, 1.5), (292.5, 25.8, 4, 1.6), (130.5, 19.8, 3, 1.4), (12.5, 82.2, 1, 1.3)]

    def stars(X, Y, k):
        a = np.zeros(X.shape, np.float32)
        for x, y, ph, b in st:
            tw = 0.62 + 0.38 * math.cos(TAU * (k / 12.0 + ph / 6.0))
            sl = (slice(max(0, int((y - 4) / ASPECT * SS)), int((y + 5) / ASPECT * SS)), slice(max(0, int((x - 4) * SS)), int((x + 4) * SS)))
            x_, y_ = X[sl], Y[sl]
            q = np.maximum(np.abs(x_ - x) - 0.5, np.abs(y_ - y) - 0.6)
            v = (q <= 0) * min(1, b) * tw
            if b > 1.2:
                v = np.maximum(v, tw * ((np.maximum(np.abs(x_ - x) - 1.5, np.abs(y_ - y) - 0.6) <= 0) | (np.maximum(np.abs(x_ - x) - 0.5, np.abs(y_ - y) - 1.8) <= 0)) * 0.6 * (tw > 0.7))
            a[sl] = np.maximum(a[sl], v)
        return C("#eaf2ff") + 0 * X[..., None], a
    s.animate("stars", w, stars, 12, 10, 160, zone="top")

    def aurora(X, Y, k):
        p = TAU * k / 16.0
        q = np.hypot(X - MOONAT[0], Y - MOONAT[1])
        o = 0
        for i, (y0, amp, ph) in enumerate(((68, 11, 0.0), (42, 13, 2.0))):
            mid = y0 + amp * np.sin(X / 58.0 + ph) + 3 * np.sin(X / 23.0 - ph) - X * 0.10
            v = mid - Y
            ray = 0.72 + 0.28 * np.sin(X / 7.3 + 1.6 * np.sin(X / 29.0 + ph))
            pulse = 0.70 + 0.30 * np.sin(p + X / 21.0 + 1.3 * np.sin(X / 37.0) + ph)
            o = o + np.where(v > 0, np.exp(-v / (16 + 13 * ray)), np.exp(v / 2.6)) * (0.5 + 0.5 * ray) * pulse
        a = np.clip(o * 0.50, 0, 0.60) * smooth(MOONR + 4, MOONR + 60, q) * smooth(300, 190, X)
        return lerp(C("#48e0a8"), C("#6c78e0"), smooth(62, 14, Y)), a
    s.animate("aurora", s.win(0, 0, 262, 118), aurora, 16, 28, 190, zone="top")


def roof(s):
    """The snow on the roof, from the ridge down to the eave, its lip and its icicles; the window in the slope; the string of lights."""
    w = s.win(0, 168, 320, 352)
    X, Y = s.grid(w)
    g = G(X, Y)
    full = (slice(None), slice(None))
    pts = curve(RIDGE, 6) + curve(EAVE, 6)
    d = poly(X, Y, pts)
    # icicles first: they hang from behind the lip
    rng = np.random.default_rng(4)
    ice = []
    for x in np.arange(3, 320, 5.2):
        x = x + rng.uniform(-1.6, 1.6)
        ln = rng.uniform(5, 13) + (16 * rng.uniform(0.4, 1) if rng.uniform() < 0.32 else 0)
        y0 = float(np.interp(x, [q[0] for q in EAVE[::-1]], [q[1] for q in EAVE[::-1]])) - 3
        ice.append((x, y0, ln))
    for x, y0, ln in ice:
        g.limb([(x, y0), (x + 0.3, y0 + ln * 0.5), (x, y0 + ln)], [1.5 + ln * 0.055, 1.0 + ln * 0.03, 0.25], lambda X, Y, d, y0=y0, ln=ln: lerp(C("#bcd6fa"), C("#ffd8a0"), 0.55 * smooth(y0 + 4, y0 + ln, Y)), r=1.6, ol=0.35, line="#1a2c58", sp=0.9,
               em=lambda X, Y, d, y0=y0, ln=ln: np.array([0.30, 0.19, 0.10]) * smooth(y0 + 6, y0 + ln, Y)[..., None])
    dune = lambda X, Y: 11.0 * fbm(X, Y, (74, 34), 45, 2, 0.35) + 0.9 * noise(X, Y, (17, 7), 46)  # noqa: E731
    g.put(full, d, C(SNOW), r=9, bump=dune(X, Y), ol=0.7, line="#1c3064")
    # where it slid away: rows of old shingles
    top = 262 + 13 * ((X - 92) / 52.0) ** 2 + 9 * (noise(X, 0 * X, 13, 48) - 0.5) + 4 * (noise(X, 0 * X, 5, 49) - 0.5)
    hole = np.maximum(top - Y, np.abs(X - 92 + 0.25 * (Y - 280)) - 44 + 9 * noise(X, Y, 7, 50) + 0.35 * np.maximum(280 - Y, 0))
    sh = np.mod(Y - 0.02 * X, 9.0) / 9.0
    row = np.floor((Y - 0.02 * X) / 9.0)
    u = X / 11.0 + 0.5 * np.mod(row, 2) + 0.25 * hash2(row, 1, 2)
    fu = u - np.floor(u)
    tone = hash2(np.floor(u), row, 4)
    c = ramp(["#4a4358", "#6e5e6c", "#8c7478"], 0.2 + 0.7 * tone) * (0.72 + 0.40 * sh)[..., None]
    c = c * (1 - 0.55 * ((np.minimum(fu, 1 - fu) * 11 < 0.6) | (sh > 0.90)))[..., None]
    # what clings: a little on every course's foot, more toward the sides and low down
    cling = smooth(0.50, 0.62, fbm(X, Y * 1.6, (15, 8), 51, 3) + 0.24 * smooth(0.62, 0.95, sh) + 0.10 * smooth(34, 47, np.abs(X - 92)) + 0.24 * smooth(284, 298, Y) - 0.13)
    c = lerp(c, C("#c4d4f4"), cling)
    g.put(full, np.maximum(hole, d + 5), c, r=1, ol=0, tilt=(0, -0.45), a=smooth(1.2, -1.6, hole))
    bank = np.clip(1 - np.abs(hole + 2.2) / 3.4, 0, 1) * (Y < top + 7)
    g.ao[full] *= 1 - 0.42 * bank
    g.tint(full, 0.6 * np.clip(1 - np.abs(hole - 1.4) / 1.6, 0, 1) * (d < -6) * (Y < top + 4), "#f6faff")
    # tracks: two runners, and small hooves
    for y0, dy in ((201, 0), (206.5, 1)):
        q = [(x, y0 + 1.5 * math.sin(x / 31.0 + dy) - 0.02 * x) for x in range(70, 332, 12)]
        g.dark(q + [(a, b + 2.2) for a, b in q[::-1]], 0.36, 1.6, curve_=False)
    for i in range(16):
        x, y = 204 + i * 7.4, 212 + 3.5 * math.sin(i * 2.4) + (i % 2) * 3
        g.dark([(x - 1.6, y - 1), (x + 1.6, y - 1.2), (x + 1.7, y + 1), (x - 1.6, y + 1.1)], 0.42, 1.2, curve_=False)
    for i in range(6):
        x, y = 72 + i * 7.0, 203 + 3.4 * (i % 2) + i * 0.4
        g.dark([(x - 2.6, y - 1.2), (x + 2, y - 1.4), (x + 2.4, y + 1), (x - 2.4, y + 1.2)], 0.45, 1.4, curve_=False)
    # a window in the slope: the loft's lantern shines up through it
    wx0, wy0, wx1, wy1 = 196, 228, 244, 268
    fr = [(wx0 + 4, wy0), (wx1 - 4, wy0), (wx1 + 1, wy1), (wx0 - 1, wy1)]
    g.dark([(a + (4 if a > 220 else -4), b + 4) for a, b in fr], 0.5, 8, (-3, 5))
    g.blob([(a + (3.6 if a > 220 else -3.6), b + (3.4 if b > 240 else -3)) for a, b in fr], lambda X, Y, d: wood(Y, X, ["#33221e", "#5e3c28", "#80543a"], 9, 0.8), smooth_=False, r=2)
    sl = g.around(fr)
    x, y = g.X[sl], g.Y[sl]
    d2 = poly(x, y, fr)
    q = np.hypot((x - 214) / 22, (y - 262) / 22)
    gl = ramp(["#b85a14", "#f09a2c", "#ffd268", "#fff0b0"], np.clip(1.15 - q * 0.8 + 0.12 * (noise(x, y, 6, 3) - 0.5), 0, 1))
    beamy = (np.abs((x - 246) + (y - 262) * 0.9) < 3.4)
    gl = np.where(beamy[..., None], gl * 0.45, gl)
    g.put(sl, d2, np.zeros(3), em=gl, ol=0)
    for a_, b_ in (((220, wy0), (220, wy1)), ((wx0, 246), (wx1, 246))):
        g.limb([a_, b_], [1.0, 1.0], "#5a3a28", ol=0)
    g.blob([(192, 228), (194, 220), (206, 216.5), (222, 218), (238, 216), (248, 221), (249, 229), (240, 231.5), (228, 229.5), (214, 232), (202, 229.5)], SNOW, r=6, line="#24386c")
    g.blob([(192, 270), (206, 267.5), (222, 269), (238, 267), (249, 270.5), (246, 276), (220, 278), (196, 276)], SNOW, r=5, line="#24386c", ol=0.4)
    lamps = NIGHTLAMPS + [((220, 256, 16), np.array([1.3, 0.72, 0.24]) * 1.1, 22.0, 0.1)]
    lamps += [((x_, y_ + 1, 7), C(BULBCOL[i % 4]) * 0.85, 9.0, 0.35) for x_, y_, i in EAVEBULBS]
    rgb, a = g.lit(lamps, NIGHTAMB)
    s.paint(w, rgb, a)
    s.shade(w, 0.62 * smooth(4, 30, Y - 296) * (d > 0) * 0)
    # the string: a dark wire that dips between its bulbs
    wire = []
    for (x0, y0, _), (x1, y1, _) in zip(EAVEBULBS, EAVEBULBS[1:]):
        wire += [(x0 + (x1 - x0) * k / 5, y0 + (y1 - y0) * k / 5 + 14 * (k / 5) * (1 - k / 5) - 2) for k in range(5)]
    s.paint(w, C("#101c2c"), aa(line(X, Y, wire) - 0.45) * 0.9)

    def string(X, Y, k):
        c, a = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
        for x, y, i in EAVEBULBS:
            on = 0.42 + 0.58 * (0.5 + 0.5 * math.cos(TAU * (k / 8.0 - (i % 4) / 4.0)))
            b = C(BULBCOL[i % 4])
            q = ellipse(X, Y, (x, y + 0.6), 2.0, 2.7)
            r = np.hypot(X - x, Y - y - 0.6)
            core = aa(q)
            col = lerp(b * (0.35 + 0.65 * on), np.array([1, 0.97, 0.9]), aa(r - 1.0) * on)
            hal = 0.42 * on * np.exp(-(r / 5.0) ** 2) * (r < 8)
            c = np.where((np.maximum(core, hal) > a)[..., None], np.where((core > hal)[..., None], col, b), c)
            a = np.maximum(a, np.maximum(core, hal))
        return c, a
    s.animate("string", s.win(0, 284, 320, 316), string, 8, 10, 260, zone=None)


CHIM = (18.0, 118.0, 60.0, 196.0)


def chimney(s):
    w = s.win(0, 96, 92, 204)
    X, Y = s.grid(w)
    g = G(X, Y)
    x0, y0, x1, y1 = CHIM

    def stones(sd, fl=1.0):
        def fn(X, Y, d):
            d1, d2, k = cells(X / fl + 3 * noise(X, Y, 7, 4), Y, (13.5, 10), sd, 0.7)
            e = d2 - d1
            fn.b = 4.0 * np.sqrt(np.clip(1 - (1 - np.clip((e - 0.07) / 0.45, 0, 1)) ** 2, 0, 1))
            c = ramp(["#54506a", "#7a7488", "#94887e", "#64647e", "#867268", "#a49890"], k) * (0.85 + 0.3 * noise(X, Y, 4, 7))[..., None]
            return np.where((e < 0.10)[..., None], C("#2a2838"), c)
        return fn
    for pts, sd, fl, tone, tl in (([(x0, y0 + 8), (x1, y0 + 8), (x1, y1 + 4), (x0, y1 + 4)], 51, 1.0, 0.80, (0, 0)), ([(x1, y0 + 8), (x1 + 12, y0 + 3), (x1 + 12, y1 - 3), (x1, y1 + 4)], 52, 0.6, 1.1, (0.9, 0))):
        f = stones(sd, fl)
        g.blob(pts, lambda X, Y, d, f=f: f(X, Y, d), smooth_=False, r=1.5, bump=lambda X, Y, d, f=f: f.b, tone=tone, tilt=tl, line="#141428")
    # the crown: a course that stands out, its mouth, snow round it
    for pts, sd, fl, tl in (([(x0 - 3, y0), (x1 + 2, y0), (x1 + 2, y0 + 9), (x0 - 3, y0 + 9)], 55, 1.3, (0, 0)), ([(x1 + 2, y0), (x1 + 15, y0 - 5), (x1 + 15, y0 + 4), (x1 + 2, y0 + 9)], 56, 0.8, (0.9, 0))):
        f = stones(sd, fl)
        g.blob(pts, lambda X, Y, d, f=f: f(X, Y, d), smooth_=False, r=1.5, bump=lambda X, Y, d, f=f: f.b * 0.7, tilt=tl, line="#141428")
    mouth = [(x0 + 3, y0 - 0.5), (x0 + 13, y0 - 4.6), (x1 + 10, y0 - 4.6), (x1 + 1, y0 - 0.5)]
    g.blob([(x0 - 4, y0 + 2), (x0 - 4, y0 - 2), (x0 + 6, y0 - 8), (x0 + 16, y0 - 9.5), (x1 + 8, y0 - 9), (x1 + 16, y0 - 7), (x1 + 16, y0 - 2), (x1 + 9, y0 + 1.6), (x1 + 2, y0 + 3.4), (x1 - 8, y0 + 2.4), (x0 + 16, y0 + 3.8), (x0 + 5, y0 + 2.6)], SNOW, r=4.5, line="#24386c")
    g.blob(mouth, "#140a10", smooth_=False, r=1, ol=0.5, em=lambda X, Y, d: np.array([0.85, 0.34, 0.08]) * (0.75 * smooth(y0 - 5.5, y0 + 0.5, Y))[..., None])
    # a drift against its foot
    g.blob([(8, 196), (16, 189), (30, 186), (44, 188.5), (58, 187), (72, 186), (84, 189), (97, 194), (108, 199), (80, 203), (48, 203), (18, 201)], SNOW, r=8, bump=lambda X, Y, d: 1.5 * noise(X, Y, 9, 3), ol=0)
    rgb, a = g.lit(NIGHTLAMPS + [((104, 166, 24), np.array([1.2, 0.7, 0.28]) * 0.55, 26.0, 0.2)], NIGHTAMB)
    s.paint(w, rgb, a)

    def smoke(X, Y, k):
        p = k / 16.0
        v = (y0 - 5 - Y) / 74.0
        n = noisew(X, Y + p * 4 * 15.0, (13.0, 15.0), 4, 5) * 0.65 + noisew(X, Y + p * 8 * 7.5, (6.0, 7.5), 8, 6) * 0.35
        mid = (x0 + x1) / 2 + 6 - 20 * np.clip(v, 0, 2) ** 1.5 + 3.5 * np.sin(v * 7 - TAU * p)
        wd = 7 + 15 * np.clip(v, 0, 1)
        a = np.clip(1.2 - np.abs(X - mid) / wd, 0, 1) * smooth(0, 0.12, v) * smooth(1.05, 0.35, v)
        a = np.clip(a * (n * 2.0 - 0.45), 0, 1)
        return ramp(["#4a5c92", "#8ea2cc", "#d8a884"], np.clip(0.55 + 0.35 * (n - 0.5) + 0.4 * smooth(0.25, 0, v), 0, 1)), steps(0.62 * a, 6, 0.6)
    s.animate("smoke", s.win(4, 40, 78, y0 - 4), smoke, 16, 14, 130, zone="top")


# ================================================================================= the loft ==
LANTERN = (186.0, 356.0)


def loft(s):
    """Under the roof, over the room: boards and rafters in a lantern's light, the chimney going through, a trunk, somebody asleep on the beam."""
    w = s.win(0, 300, 320, 452)
    X, Y = s.grid(w)
    full = (slice(None), slice(None))
    g = G(X, Y)
    # the boards of the gable
    bw = 17.0
    j = np.floor(X / bw)
    v = np.mod(X, bw)
    c = wood(Y, v + j * 31, ["#3c1e10", "#6e3e1e", "#94582a", "#ae7038"], 14, 1.7, 0.2, 0.9) * (0.78 + 0.4 * hash2(j, 3, 5))[..., None]
    c = c * (1 - 0.75 * aa(np.minimum(v, bw - v) - 0.6))[..., None]
    g.put(full, np.full(X.shape, -9.0, np.float32), c, r=1, ol=0)
    # a round window at the back, the night in it
    wc = (262.0, 372.0)
    q = np.hypot(X - wc[0], Y - wc[1])
    g.put(full, np.abs(q - 19) - 3.2, wood(np.arctan2(Y - wc[1], X - wc[0]) * 20, q, ["#4a2612", "#8a5022", "#b87434"], 15, 0.9), r=3, ol=0.8)
    nt = ramp(["#132456", "#2a4f98", "#6a98d8"], np.clip((Y - 352) / 40, 0, 1))
    nt = np.where((hash2(np.floor(X / 1.0), np.floor(Y / 1.2), 6) > 0.975)[..., None], C("#dce8ff"), nt)
    nt = lerp(nt, C("#e4eeff"), aa(382 + 2 * np.sin(X / 5) - Y))
    fir = np.maximum(np.abs(X - 270) - (Y - 362) * 0.30 * (0.7 + 0.5 * (1 - np.mod(Y / 4, 1))), 362 - Y)
    nt = lerp(nt, C("#0c1e48"), aa(fir))
    nt = lerp(nt, C("#cfe2ff"), 0.8 * steps(np.clip((q - 10) / 7 + 1.3 * (fbm(X, Y, 4, 8, 3) - 0.5), 0, 1), 3))
    g.put(full, q - 16.2, np.zeros(3), em=nt, ol=0)
    for a_, b_ in (((262, 355), (262, 389)), ((245, 372), (279, 372))):
        g.limb([a_, b_], [1.1, 1.1], "#6a3c1c", ol=0)
    # rafters and collar
    wd = lambda f, sd: (lambda X, Y, d: wood(X * math.cos(f) + Y * math.sin(f), -X * math.sin(f) + Y * math.cos(f), ["#3a1c0e", "#743e1c", "#9c5e2c", "#bc7c3e"], sd, 1.1, 0.15, 0.95))  # noqa: E731
    for a_, b_, r, sd in (((-20, 418), (118, 296), 7.5, 1), ((340, 414), (210, 296), 7.5, 2)):
        f = math.atan2(b_[1] - a_[1], b_[0] - a_[0])
        g.dark([(a_[0], a_[1]), (b_[0], b_[1]), (b_[0], b_[1] + 14), (a_[0], a_[1] + 14)], 0.55, 7, (0, 6), False)
        n = (math.sin(f) * r, -math.cos(f) * r)
        g.blob([(a_[0] - n[0], a_[1] - n[1]), (b_[0] - n[0], b_[1] - n[1]), (b_[0] + n[0], b_[1] + n[1]), (a_[0] + n[0], a_[1] + n[1])], wd(f, sd), smooth_=False, r=4.0)
    # the chimney goes up through it
    st = [(-8, 296), (66, 296), (76, 452), (-8, 452)]
    g.dark(st, 0.6, 12, (7, 0), False)

    def stone(X, Y, d):
        d1, d2, k = cells(X + 5 * noise(X, Y, 11, 4), Y + 3 * noise(X, Y, 9, 8), (21, 15), 57, 0.75)
        e = d2 - d1
        stone.b = 6.0 * np.sqrt(np.clip(1 - (1 - np.clip((e - 0.06) / 0.5, 0, 1)) ** 2, 0, 1))
        c = ramp(["#5e5260", "#94806e", "#a88e74", "#6e6876", "#9a7258", "#b89e80"], k) * (0.84 + 0.3 * steps(fbm(X, Y, 8, 6, 2), 4, 0.4))[..., None]
        return np.where((e < 0.085)[..., None], C("#3a2c28"), c)
    g.blob(st, stone, smooth_=False, r=3, bump=lambda X, Y, d: stone.b)
    # the trunk, its lid back, last year's things in it
    tr = lambda X, Y, d: wood(X, Y, ["#2c1c1c", "#5a3024", "#7c4630"], 19, 1.0)  # noqa: E731
    g.dark([(92, 392), (158, 392), (166, 430), (88, 430)], 0.6, 9, (3, 3))
    g.blob([(95, 392), (97, 368), (104, 361), (148, 361), (155, 368), (157, 392)], tr, smooth_=False, r=5)
    g.blob([(99, 391), (101, 371), (107, 366), (145, 366), (151, 371), (153, 391)], "#8c3038", smooth_=False, r=2, tone=0.7, ol=0.4)
    for x, y, r, cl in ((108, 392, 7, "#c02424"), (146, 391, 6.5, "#2c5cb0"), (120, 388, 5, "#d8a030")):
        ball(g, (x, y), r, cl)
    # a bear in it, who waits
    bear = "#a86a34"
    g.ell((132, 390), 9, 9, bear, r=8, bump=lambda X, Y, d: 0.6 * noise(X, Y, 1.6, 2))
    for x in (125.6, 139):
        g.ell((x, 371.5), 3.4, 3.4, bear, r=3)
        g.ell((x + 0.2, 371.8), 1.7, 1.7, "#d8a070", ol=0)
    g.ell((132.3, 377.5), 8.6, 7.8, bear, r=7, bump=lambda X, Y, d: 0.6 * noise(X, Y, 1.6, 2))
    g.ell((132.8, 380.4), 3.8, 2.9, "#e0b080", ol=0, r=3)
    g.ell((132.9, 379.0), 1.3, 0.9, "#1c0e0c", ol=0, sp=0.5)
    for x in (128.8, 136.4):
        g.ell((x, 376.2), 0.95, 1.1, "#140a0a", ol=0, sp=0.9)
    g.stroke([(132.9, 380), (132.9, 381.6), (131.2, 382.4)], 0.35, "#3a1c14")
    g.stroke([(132.9, 381.6), (134.8, 382.2)], 0.35, "#3a1c14")
    g.blob([(94, 392), (158, 392), (157, 428), (95, 428)], tr, smooth_=False, r=3)
    for x in (97, 126, 155):
        g.limb([(x, 393), (x, 428)], [2.0, 2.0], "#a87c34", r=2, sp=0.3, ol=0.5)
    g.limb([(94, 393.5), (158, 393.5)], [2.0, 2.0], "#a87c34", r=2, sp=0.3, ol=0.5)
    g.blob([(122, 397), (130, 397), (129.6, 406), (126, 408), (122.4, 406)], "#d8b050", r=2, sp=0.4)
    g.ell((126, 402), 1.1, 1.4, "#2a1810", ol=0)
    # hat boxes
    for x, y, r, ht, cl, rb in ((284, 424, 21, 17, "#7c8c9c", "#c89c3c"), (287, 406, 16, 14, "#a04444", "#e8d8b8")):
        g.dark([(x - r, y - 3), (x + r, y - 3), (x + r, y + 5), (x - r, y + 5)], 0.5, 5)
        g.blob([(x - r, y - ht), (x + r, y - ht), (x + r, y - 1), (x + r * 0.6, y + 1.2), (x - r * 0.6, y + 1.2), (x - r, y - 1)], lambda X, Y, d, x=x, cl=cl: C(cl) * (0.92 + 0.16 * (np.mod(X - x, 7) < 2.4))[..., None], smooth_=False, r=r * 0.6)
        g.blob([(x - r - 1.4, y - ht - 1.4), (x + r + 1.4, y - ht - 1.4), (x + r + 1.4, y - ht + 4), (x - r - 1.4, y - ht + 4)], rb, smooth_=False, r=2.6)
        g.ell((x, y - ht - 1.4), r + 1.4, 3.2, C(cl) * 1.1, r=1, tilt=(0, -0.6), ol=0.5)
    # the great beam that carries the loft
    by = 424.0
    ev = 1.6 * (noise(X, 0 * X, 26, 3) - 0.5)
    g.dark([(-5, by - 6), (325, by - 6), (325, by + 2), (-5, by + 2)], 0.35, 5, (0, 0), False)
    b_ = box(X, Y, -20, by + ev, 340, by + 22 + ev * 1.4)
    g.put(full, b_, wood(X, Y, ["#3a1a0c", "#743c18", "#a05e28", "#c48038"], 33, 1.5, 0.12, 0.95), r=5.0)
    lamps = [((LANTERN[0], LANTERN[1], 34), np.array([1.75, 1.05, 0.46]) * 1.15, 74.0, 0.22), ((160, 560, 60), WARM * 0.75, 120, 0.1),
             ((262, 372, 14), MOON * 0.8, 16, 0.1)]
    # the lantern on its hook
    lx, ly = LANTERN
    g.stroke([(lx, 296), (lx, ly - 20)], 0.55, "#1c100c")
    g.limb(curve([(lx - 6, ly - 9), (lx - 5, ly - 18), (lx, ly - 21), (lx + 5, ly - 18), (lx + 6, ly - 9)], 4), [0.7] * 17, "#8a6428", ol=0.4)
    g.blob([(lx - 7, ly - 8), (lx - 3.6, ly - 14.5), (lx + 3.6, ly - 14.5), (lx + 7, ly - 8)], "#a87830", smooth_=False, r=3, sp=0.5)
    g.blob([(lx - 6.4, ly - 8), (lx + 6.4, ly - 8), (lx + 6.8, ly + 9), (lx - 6.8, ly + 9)], np.zeros(3), smooth_=False, r=1, em=lambda X, Y, d: ramp(["#c86414", "#ffb03c", "#ffe48c", "#fffbe0"], np.clip(1.25 - np.hypot((X - lx) / 7.0, (Y - ly - 1) / 9.5), 0, 1)))
    g.blob([(lx - 8, ly + 9), (lx + 8, ly + 9), (lx + 6.6, ly + 13), (lx - 6.6, ly + 13)], "#a87830", smooth_=False, r=3, sp=0.5)
    for x in (-6.6, 0, 6.6):
        g.stroke([(lx + x, ly - 8), (lx + x * 1.05, ly + 9)], 0.45, "#5a3a14")
        g.em[g.around([(lx + x, ly - 8), (lx + x, ly + 9)], 1)] *= 1
    rgb, a = g.lit(lamps, (0.105, 0.058, 0.072))
    k = 1 - 0.55 * smooth(26, 0, Y - 300)                                # the roof's own shadow, under the eave
    s.paint(w, rgb * k[..., None], a)
    q = np.hypot(X - lx, Y - ly)
    s.glow(w, 0.34 * np.exp(-(q / 26) ** 2), np.array([1.0, 0.66, 0.26]))


def beamtop(s):
    """The room is painted up behind the beam: the beam's own shadow falls on it."""
    w = s.win(0, 440, 320, 480)
    X, Y = s.grid(w)
    s.shade(w, 0.45 * smooth(470, 444, Y) * (Y > 446))


def potrack(s):
    """What hangs from the beam: copper, oranges on a string, herbs."""
    w = s.win(0, 436, 262, 500)
    X, Y = s.grid(w)
    g = G(X, Y)
    cop = ["#5a2212", "#a84c20", "#e07c38", "#ffbe80"]

    def hook(x, y0, y1):
        g.stroke([(x, y0), (x, y1)], 0.55, "#14100e")
    # a rail of iron under the beam
    g.limb([(84, 451), (246, 451)], [1.1, 1.1], "#3a3438", sp=0.4)
    for x in (92, 164, 238):
        hook(x, 444, 451)
    for x, r, kind in ((104, 9.5, "pan"), (127, 7.5, "pan"), (197, 8.5, "pot"), (222, 6.6, "pot")):
        hook(x, 451, 455)
        if kind == "pan":
            g.limb([(x, 455), (x, 466)], [1.1, 1.3], "#6a3018", ol=0.5)
            g.ell((x, 466 + r), r, r, lambda X, Y, d, x=x, r=r: ramp(cop, 0.42 + 0.10 * np.sin(np.hypot(X - x, Y - 466 - r) * 2.4)), r=2.2, sp=0.55)
            g.ell((x, 466 + r), r - 2.4, r - 2.4, lambda X, Y, d, x=x: ramp(cop, np.clip(0.30 - (X - x) / 26, 0, 1)), r=2, flat=1, ol=0.3)
        else:
            g.limb(curve([(x - r + 1, 463), (x - r * 0.6, 457), (x, 455), (x + r * 0.6, 457), (x + r - 1, 463)], 4), [0.7] * 17, "#6a3018", ol=0.4)
            g.blob([(x - r, 463), (x + r, 463), (x + r * 1.05, 470), (x + r * 0.7, 477), (x - r * 0.7, 477), (x - r * 1.05, 470)], lambda X, Y, d: ramp(cop, np.full(X.shape, 0.6)), r=r, sp=0.7)
            g.limb([(x - r - 0.4, 463), (x + r + 0.4, 463)], [1.1, 1.1], "#d88848", ol=0.5, sp=0.5)
    # oranges, dried in slices, on a string with bay leaves; a bunch of herbs
    hook(150, 451, 453)
    pts = curve([(142, 452), (150, 462), (163, 466), (176, 462), (184, 452)], 6)
    g.stroke(pts, 0.4, "#c8a878")
    for i, q in enumerate(pts[2::3]):
        if i % 2:
            g.ell((q[0], q[1] + 2), 1.8, 3.8, "#4a7038", turn=20 * (i - 4), ol=0.5, r=2)
        else:
            c = (q[0], q[1] + 3.4)
            g.ell(c, 4.3, 4.3, lambda X, Y, d, c=c: np.where((d > -0.9)[..., None], C("#c8600c"), np.where((np.abs(np.sin(np.arctan2(Y - c[1], X - c[0]) * 4)) < 0.28)[..., None], C("#ffdc9a"), C("#f49a24"))), ol=0.6, r=1)
    s.paint(w, *g.lit([((150, 560, 70), WARM * 1.05, 130.0, 0.3), ((LANTERN[0], 420, 60), np.array([1.0, 0.66, 0.3]) * 0.55, 60, 0.3), ((0, -0.6, 0.8), np.array([0.2, 0.14, 0.13]), None, 0.2)], (0.17, 0.10, 0.11)))


def treestar(s):
    c = (TX, TTOP - 3)
    w = s.win(c[0] - 20, c[1] - 24, 320, c[1] + 20)
    X, Y = s.grid(w)
    g = G(X, Y)
    pts = []
    for i in range(10):
        a, r = -math.pi / 2 + i * math.pi / 5, (12.5, 5.2)[i % 2]
        pts.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r))
    ang = lambda X, Y: np.mod(np.arctan2(Y - c[1], X - c[0]) + math.pi / 2, TAU / 5) / (TAU / 5)  # noqa: E731
    g.blob(pts, np.zeros(3), smooth_=False, r=1, ol=1.0, line="#5a2c08", em=lambda X, Y, d: np.where((ang(X, Y) < 0.5)[..., None], C("#ffe68c"), C("#e89c24")) * (0.75 + 0.35 * np.clip(-d / 4, 0, 1))[..., None])
    s.paint(w, *g.lit([], (1, 1, 1)))

    def shine(X, Y, k):
        b = 0.5 + 0.5 * math.cos(TAU * k / 8)
        x, y = X - c[0], Y - c[1]
        q = np.hypot(x, y)
        a = 0.40 * (0.5 + 0.5 * b) * np.exp(-(q / 13) ** 2)
        ray = np.maximum(np.exp(-np.abs(x) / 0.8 - np.abs(y) / (6 + 5 * b)), np.exp(-np.abs(y) / 0.8 - np.abs(x) / (6 + 5 * b)))
        return C("#fff2b4") + 0 * X[..., None], np.clip(a + ray * (0.3 + 0.7 * b), 0, 1)
    s.animate("star", w, shine, 8, 6, 210, zone=None)


# ================================================================================ the mouse ==
BED = (214.0, 424.0)


def mouse(X, Y, p):
    """Not even a mouse: asleep in a sardine tin. p: br (the blanket's breath), st "sleep", "up" (sits bolt upright), "hide", "peek", look."""
    g = G(X, Y)
    bx, by = BED
    P = lambda x, y: (bx + x, by + y)  # noqa: E731
    st, br = p.get("st", "sleep"), p.get("br", 0.0)
    fur, inn, ol = "#8a7468", "#e0a090", "#2a1614"
    g.dark([P(-26, -3), P(26, -3), P(27, 3), P(-27, 3)], 0.6, 4)
    g.blob([P(-24, -13), P(24, -13), P(24, -2), P(21, 0.6), P(-21, 0.6), P(-24, -2)], "#8c98a8", smooth_=False, r=4, sp=0.5, tone=0.8)
    g.blob([P(9, -14), P(12, -19), P(20, -20), P(24.4, -16), P(23, -11), P(10, -11)], "#f2ead8", r=4, line="#5c4438")
    hx, hy, tl = {"sleep": (14.5, -19.5 - 0.4 * br, 16), "up": (9, -31, 0), "peek": (12, -18.5, 0), "hide": (13.5, -13.5, 0)}[st]
    a = math.radians(tl)
    H = lambda x, y: P(hx + x * math.cos(a) - y * math.sin(a), hy + x * math.sin(a) + y * math.cos(a))  # noqa: E731
    if st == "up":
        g.blob([P(3, -26), P(9, -28), P(15, -26), P(18, -12), P(1, -12)], "#5878a8", r=5)
        for x in (4.6, 13.6):
            g.ell(P(x, -20.4), 2.2, 1.9, inn, ol=0.5)
    for x in (-6.2, 5.8):
        g.ell(H(x, -6.2), 5.0, 5.2, fur, line=ol, r=3)
        g.ell(H(x + 0.3, -5.8), 3.2, 3.5, inn, ol=0, r=3, flat=0.6)
    if st != "hide":
        g.blob([H(-7, -2), H(-4, -6.4), H(3, -6.4), H(7, -2), H(6.4, 3), H(2.4, 6.4), H(-2.6, 6.4), H(-6.6, 3)], fur, r=6, line=ol)
        g.blob([H(-3.6, 1.6), H(0, 0.4), H(3.6, 1.6), H(2.6, 5.4), H(-2.6, 5.4)], "#d8c4b4", r=3, ol=0)
        g.ell(H(0, 1.6), 1.35, 1.0, "#e06a70", ol=0.35, r=1, sp=0.3)
        for x in (-3.3, 3.3):
            if st == "sleep":
                g.stroke([H(x - 1.5, -1.5), H(x, -0.8), H(x + 1.5, -1.5)], 0.45, ol)
            else:
                c = H(x, -1.6)
                g.ell(c, 1.9, 2.3, "#160e12", ol=0.3, sp=0.4)
                dx, dy = p.get("look", (0, -0.8))
                sl = g.sl(c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2)
                g.em[sl] += aa(circle(g.X[sl], g.Y[sl], (c[0] - 0.5 + dx, c[1] + dy), 0.7))[..., None]
        for sg in (-1, 1):
            g.stroke([H(sg * 2.6, 3), H(sg * 9, 2)], 0.2, "#e8dcd0", 0.6)
            g.stroke([H(sg * 2.6, 3.8), H(sg * 8.6, 4.6)], 0.2, "#e8dcd0", 0.6)
        if st == "up":
            g.ell(H(0, 5.0), 1.0, 1.2, "#5a1a20", ol=0)
        tip = {"sleep": (13, -10), "up": (10, -15), "peek": (13, -6)}[st]
        g.blob([H(-5.6, -5.0), H(-1, -9.4), H(4, -12.4), H(9, -12.6), H(*tip), H(8, -9.0), H(5.6, -4.6), H(0, -6.0)], lambda X, Y, d: np.where((np.mod(X * 0.8 + Y, 4.4) < 2.0)[..., None], C("#f0e6d4"), C("#c02c2c")), r=3)
        g.ell(H(*tip), 1.9, 1.9, "#f6f0e8", ol=0.5)
    top = {"sleep": -18.5 - 1.5 * br, "up": -14.0, "peek": -17.0, "hide": -17.5}[st]

    def quilt(X, Y, d):
        i, j = np.floor((X - bx) / 6.0), np.floor((Y - by + 1.4 * br) / 5.4)
        k = np.mod(i * 2 + j * 3, 4)
        c = np.zeros(X.shape + (3,), np.float32)
        for n, h in enumerate(("#a83430", "#e2cfa6", "#2f6050", "#d09a3c")):
            c = np.where((k == n)[..., None], C(h), c)
        fu, fv = np.mod(X - bx, 6.0), np.mod(Y - by + 1.4 * br, 5.4)
        return c * (1 - 0.4 * ((fu < 0.5) | (fv < 0.6)))[..., None]
    if st in ("hide", "peek"):
        tp = -21.5 if st == "hide" else -14.0
        g.blob([P(-22, -11), P(-20, -14.6), P(-8, -15.6), P(2, -16), P(6, tp), P(12, tp - 1.0), P(20, tp), P(25, -13), P(25, -9), P(0, -8.6), P(-22, -8.6)], quilt, r=5, bump=lambda X, Y, d: 0.7 * np.sin(X * 0.7 + Y * 0.3))
        for x in (6.8, 17.6):
            g.ell(P(x, tp + 1.2), 1.8, 1.5, inn, ol=0.5)
    else:
        e0, e1, e2 = (9, 11.4, 10) if st == "sleep" else (16, 24, 24)
        g.blob([P(-22.6, -11), P(-21, -15.4), P(-12, top), P(0, top - 0.4), P(e0, top + 2.6), P(e1, -12), P(e2, -8.6), P(0, -8), P(-22, -8.6)], quilt, r=6, bump=lambda X, Y, d: 0.5 * np.sin(X * 0.6 + Y * 0.4))
        if st == "sleep":
            g.ell(P(8.6, -13.6 - 0.6 * br), 2.0, 1.6, inn, ol=0.5)
    # the tin's front, over the blanket, with its paper label
    g.blob([P(-24.6, -9.6), P(24.6, -9.6), P(24.4, -2), P(21.6, 0.8), P(-21.6, 0.8), P(-24.4, -2)], "#a0acbc", smooth_=False, r=3.5, sp=0.6)
    g.blob([P(-15, -8.2), P(15, -8.2), P(15, -0.8), P(-15, -0.8)], "#28589a", smooth_=False, r=1, ol=0.3)
    g.blob([P(-9, -4.6), P(-3, -6.8), P(4, -5.4), P(8.6, -7.2), P(8.0, -4.4), P(8.6, -1.8), P(4, -3.4), P(-3, -2.2)], "#e8d8a8", r=1.5, ol=0)
    g.ell(P(-5.6, -4.8), 0.6, 0.7, "#28589a", ol=0)
    g.limb([P(-24.6, -10.2), P(24.6, -10.2)], [1.2, 1.2], "#c8d4e0", r=1.2, ol=0.5, sp=0.6)
    # a stocking on a pin, no bigger than a thimble
    s_ = [P(33, 6), P(37.4, 6), P(37.2, 12), P(38.4, 15.4), P(35.4, 17), P(30.4, 17), P(29.8, 14.4), P(33.2, 12.6)]
    g.dark(s_, 0.5, 3, (1.4, 1.6))
    g.blob(s_, "#c02828", r=2.6, ol=0.6)
    g.limb([P(32.8, 6), P(37.6, 6)], [1.4, 1.4], "#f2ece6", r=1.4, ol=0.5)
    return g.lit([((LANTERN[0] + 12, LANTERN[1] + 14, 60), np.array([1.75, 1.05, 0.46]) * 1.25, 74.0, 0.3), ((0.6, -0.4, 0.6), np.array([0.22, 0.2, 0.3]), None, 0.2)], (0.2, 0.13, 0.15), CEL)


MICE = [dict(), dict(br=1.0), dict(st="up", look=(0, -0.9)), dict(st="up", look=(-0.7, -0.6)), dict(st="hide"), dict(st="peek", look=(0, -0.9)), dict(st="peek", look=(0.5, 0))]


# =========================================================================== Santa and his team ==
SRED, FUR = "#c41c20", "#f4f0f2"


def santahead(g, H, z, e):
    """His head: (0, 0) between the eyes; z is H's scale. e: eyes "us", "shut", "wink", "up", "left", "wide"; mouth "smile", "o", "shh", "chew", "grin"; hat; soot 0..1."""
    B = lambda pts, *a, **k: g.blob([H(*p) for p in pts], *a, **k)  # noqa: E731
    soot = e.get("soot", 0.0)
    hl, skin = "#4a3c50", C("#ffb48c") * (1 - 0.28 * soot)
    fur = np.array([0.95, 0.97, 1.02 + 0.20 * soot], np.float32) * (1 - 0.10 * soot)
    ey_, mo = e.get("eyes", "us"), e.get("mouth", "smile")
    curl = lambda f, ph=0.0, a=0.6: (lambda X, Y, d: a * np.sin(np.hypot(X - H(0, -8)[0], Y - H(0, -8)[1]) * f / z + 1.6 * np.sin(np.arctan2(Y - H(0, -8)[1], X - H(0, -8)[0]) * 7 + ph)))  # noqa: E731
    dy = 0.9 if mo == "chew2" else 0.0
    B([(-11.5, -5), (-13, 2), (-13.6, 9), (-11, 17), (-5.5, 22 + dy), (0, 24 + dy), (5.5, 22 + dy), (11, 17), (13.6, 9), (13, 2), (11.5, -5), (0, 0)], fur, r=8 * z, line=hl, bump=curl(1.5))
    B([(-9.6, -6), (-10.6, 1), (-9, 7), (-4, 10), (4, 10), (9, 7), (10.6, 1), (9.6, -6), (0, -9)],
      lambda X, Y, d: lerp(np.zeros(X.shape + (3,), np.float32) + skin, C("#ea5c4c"), 0.80 * np.clip(1.3 - np.minimum(np.hypot(X - H(-7.0, 4.4)[0], Y - H(-7.0, 4.4)[1]), np.hypot(X - H(7.0, 4.4)[0], Y - H(7.0, 4.4)[1])) / (3.6 * z), 0, 1) * (1 - 0.5 * soot)), r=8 * z, line="#6a2a20", flat=0.2)
    if soot:
        for x, y, r in ((-6.5, 1.5, 2.2), (4.5, -4.5, 2.6), (7.4, 5, 1.8), (-2, -6, 1.6)):
            q = H(x, y)
            sl = g.sl(q[0] - r - 2, q[1] - r - 2, q[0] + r + 2, q[1] + r + 2)
            g.tint(sl, 0.95 * soot * smooth(r * z * 1.25, r * z * 0.5, np.hypot(g.X[sl] - q[0], g.Y[sl] - q[1])), "#2a1c1c")
    if mo in ("smile", "grin"):
        B([(-4.0, 9.4), (0, 10.4), (4.0, 9.4), (2.8, 13.2), (0, 14.4), (-2.8, 13.2)], "#7c1a1c", r=1, ol=0.4, line=hl)
        g.stroke([H(-1.6, 13.0), H(1.6, 13.0)], 0.7 * z, "#e87868")
    elif mo in ("o", "shh"):
        g.ell(H(0, 11.4), (1.9 if mo == "o" else 1.3) * z, (2.2 if mo == "o" else 1.4) * z, "#7c1a1c", ol=0.4, line=hl)
    for sg in (-1, 1):
        k = 1.4 if mo in ("smile", "grin") else 0.0
        B([(0, 6.2), (sg * 4, 5.4), (sg * 8.4, 7.0 - k * 0.6), (sg * 11.4, 6.4 - k), (sg * 9.4, 10.6 - k * 0.5), (sg * 5, 11.4), (sg * 0.8, 9.4)], np.minimum(fur * 1.03, 1), r=3 * z, line=hl, ol=0.5, bump=lambda X, Y, d: 0.35 * np.sin(Y * 2.1 / z))
    g.ell(H(0, 3.8), 3.1 * z, 2.7 * z, lerp(C("#ee8066"), C("#3a2422"), 0.45 * soot), r=3 * z, ol=0.35, line="#a04438", sp=0.3)
    for x in (-4.6, 4.6):
        shut = ey_ == "shut" or (ey_ == "wink" and x > 0)
        if shut:
            g.stroke([H(x - 2.4, -0.4), H(x - 1.0, -1.7), H(x + 1.0, -1.7), H(x + 2.4, -0.4)], 0.62 * z, "#2c1014")
        else:
            c = H(x, -1.2)
            g.ell(c, (2.0 if ey_ != "wide" else 2.4) * z, (2.1 if ey_ != "wide" else 2.7) * z, "#fffaf2", ol=0.3, line="#8a4c40", r=0.5, em=np.array([0.10, 0.10, 0.11]))
            gx, gy = dict(us=(0, 0.1), wink=(0, 0.1), up=(0, -1.0), left=(-0.9, 0.2), right=(0.9, 0.3), down=(-0.4, 1.0), wide=(0, 0))[ey_]
            c = H(x + gx, -1.2 + gy)
            k = 0.8 if ey_ == "wide" else 1.0
            g.ell(c, 1.45 * z * k, 1.7 * z * k, "#16305a", ol=0, r=0.5)
            sl = g.sl(c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2)
            g.em[sl] += aa(circle(g.X[sl], g.Y[sl], (c[0] - 0.5 * z, c[1] - 0.7 * z), 0.6 * z))[..., None] * 0.9
            if ey_ != "wide":
                g.stroke([H(x - 2.5, -2.2), H(x - 1, -3.7), H(x + 1, -3.7), H(x + 2.5, -2.2)], 0.5 * z, "#4a2420")
        up = 1.6 if ey_ in ("wide", "up") else 0.8 if ey_ == "wink" and x < 0 else 0.0
        B([(x - 3.6, -4.9 - up), (x - 0.6, -7.4 - up), (x + 0.6, -7.4 - up), (x + 3.6, -4.9 - up), (x + 2.8, -4.2 - up), (x, -5.4 - up), (x - 2.8, -4.2 - up)], fur, r=1.6 * z, ol=0.35, line=hl)
    if e.get("hat", True):
        t_ = e.get("flop", 0.0)
        B([(-10.4, -7), (-8.6, -14), (-3, -20.5), (4, -22), (11, -18.5), (15.4 + t_, -11), (16.6 + t_, -4 - 0.6 * t_), (13.2 + t_, -4.6 - 0.6 * t_), (10.8, -11), (9.8, -7), (0, -10)], C(SRED) * (1 - 0.3 * soot), r=6 * z, bump=lambda X, Y, d: 0.7 * np.sin((X - Y) * 0.6 / z))
        g.ell(H(15.4 + t_, -2.4 - 0.6 * t_), 3.3 * z, 3.3 * z, fur, line=hl, bump=lambda X, Y, d: 0.5 * noise(X, Y, 1.7, 2))
        g.limb([H(-10.4, -7.0), H(-5, -9.0), H(0, -9.6), H(5, -9.0), H(10.4, -7.0)], [2.9 * z] * 5, fur, line=hl, bump=lambda X, Y, d: 0.6 * noise(X, Y, 1.8, 5))
    else:
        B([(-10.6, -4), (-10, -11), (-4, -13.6), (4, -13.8), (10, -11), (10.6, -4), (6.4, -7.6), (0, -8.8), (-6.4, -7.6)], fur, r=4 * z, line=hl, bump=curl(1.4))


def mitten(g, c, z, point=False, sg=1, soot=0.0):
    col = C("#2c6a3c") * (1 - 0.35 * soot)
    if point:
        g.limb([(c[0], c[1] + 1), (c[0] - 0.4 * sg, c[1] - 9.2 * z)], [1.9 * z, 1.5 * z], C("#3c8450"), ol=0.7)
    g.ell(c, 3.9 * z, 3.7 * z, col, r=3, ol=0.7)
    g.ell((c[0] + sg * 2.6 * z, c[1] - 1.6 * z), 1.6 * z, 2.2 * z, col, turn=25 * sg, r=2, ol=0.5)


def santa(X, Y, p):
    """The whole of him, front on. p: at (feet), sq (squash, 1 none), face, L, R (elbow and hand from the feet), pt (his R hand points), cut (nothing below this y), lean."""
    g = G(X, Y)
    if p.get("gone"):
        return g.lit([], NIGHTAMB)
    ax, ay = p["at"]
    sq, ln = p.get("sq", 1.0), math.radians(p.get("lean", 0.0))

    def P(x, y):
        y = y * sq
        x = x / sq ** 0.6
        return ax + x * math.cos(ln) - y * math.sin(ln), ay + x * math.sin(ln) + y * math.cos(ln)
    so = p.get("soot", 0.0)
    red = lambda X, Y, d: C(SRED) * (1 - 0.5 * so * (noise(X - ax, Y - ay, 7, 77) > 0.60))[..., None]  # noqa: E731
    sit, white = p.get("sit", 0), np.array([0.95, 0.96, 1.0 + 0.2 * so], np.float32) * (1 - 0.18 * so)
    ay += sit
    kick = p.get("kick", 0.0)
    for sg in () if sit else (-1, 1):
        k = kick * sg
        g.limb([P(sg * 6, -20), P(sg * 7.2 + k, -9)], [6.4, 5.6], red)
        q = sg * 7.2 + k
        g.blob([P(q - 5.2, -12), P(q + 5.2, -12), P(q + 5.2 + 2.2 * (sg > 0), -3), P(q + 5.6 + 2.0 * (sg > 0), 0.8), P(q - 5.6 - 2.0 * (sg < 0), 0.8), P(q - 5.2 - 2.2 * (sg < 0), -3)], "#2c2224", r=4, sp=0.4)
        g.limb([P(q - 4.4, -11.6), P(q + 4.4, -11.6)], [2.0, 2.0], white, r=2, line="#4a3c50")
    g.blob([P(-13, -47), P(0, -51), P(13, -47), P(18, -36), P(20.4, -26), P(18.4, -17), P(9, -13.6), P(0, -13), P(-9, -13.6), P(-18.4, -17), P(-20.4, -26), P(-18, -36)], red, r=14, bump=lambda X, Y, d: 0.5 * np.sin(X * 0.5 + Y * 0.2))
    g.limb(curve([P(-18.4, -17.4), P(-9, -14.2), P(0, -13.4), P(9, -14.2), P(18.4, -17.4)], 4), [3.0] * 17, white, r=3, line="#4a3c50", bump=lambda X, Y, d: 0.6 * noise(X, Y, 1.9, 5))
    g.limb([P(0, -46), P(0, -17)], [2.3, 2.3], white, r=2.3, line="#4a3c50", ol=0.4, bump=lambda X, Y, d: 0.6 * noise(X, Y, 1.9, 5))
    g.limb(curve([P(-20, -26.6), P(-9, -23.4), P(0, -22.6), P(9, -23.4), P(20, -26.6)], 4), [2.4] * 17, "#2a2022", r=2, sp=0.4)
    q = P(0, -22.6)
    g.ell(q, 4.4, 3.7, "#e8b43c", sp=0.7, r=2)
    g.ell(q, 2.1, 1.6, "#2a2022", ol=0)
    for sg in (-1, 1) if sit else ():                                   # his soles, toward us
        x, y = P(sg * 11.5 + p.get("toe", 0) * sg, -sit - 4)
        g.ell((x, y - 3), 6.6, 5.0, "#2c2224", r=4)
        g.ell((x, y), 6.2, 7.6, "#3c3034", r=2.5, sp=0.3, turn=10 * sg)
        g.ell((x, y + 0.4), 4.2, 5.4, "#54464a", r=1, ol=0.3, turn=10 * sg)
    hz, hc = p.get("z", 1.0), p.get("head", (0, -56))

    def H(x, y):
        return P(hc[0] + x * hz, hc[1] + y * hz / max(sq, 0.8))
    L, Rr = p.get("L", ((-21, -33), (-15, -24))), p.get("R", ((21, -33), (15, -24)))
    front = p.get("front", ())

    def arm(q, sg):
        g.limb([P(sg * 13, -44), P(*q[0]), P(*q[1])], [6.4, 6.2, 5.0], red, bump=lambda X, Y, d: 0.0 * X)
        e_, h_ = np.array(P(*q[0])), np.array(P(*q[1]))
        c = h_ + (e_ - h_) * 0.10
        g.limb([tuple(c), tuple(h_)], [5.2, 5.0], white, r=3, line="#4a3c50")
        v = (h_ - e_) / (np.linalg.norm(h_ - e_) + 1e-6)
        mitten(g, tuple(h_ + v * 4.4), 1.0, point=(p.get("pt") and sg > 0), sg=-sg, soot=so)
        if p.get("cookie") and sg > 0:
            q = h_ + v * 8.5
            cookie(g, (q[0], q[1] - 1.5), 5.6 if p["cookie"] == 1 else 4.0)
    if "L" not in front:
        arm(L, -1)
    if "R" not in front:
        arm(Rr, 1)
    g.dark([H(-13, 6), H(0, 28), H(13, 6)], 0.4, 6)
    santahead(g, H, hz, p.get("face", {}))
    if "L" in front:
        arm(L, -1)
    if "R" in front:
        arm(Rr, 1)
    rgb, a = g.lit(p["lamps"], p["amb"], CEL) if "lamps" in p else g.lit([((0.62, -0.62, 0.52), np.array([0.80, 0.92, 1.12]) * 0.86, None, 0.12), ((104, 160, 30), np.array([1.3, 0.76, 0.30]) * 0.9, 34.0, 0.2), ((40, 120, 12), np.array([1.2, 0.5, 0.14]) * 0.5, 18.0, 0.2)], (0.34, 0.36, 0.52), CEL)
    cy = p.get("cut")
    if cy is not None:
        a = a * aa(Y - cy - 1.4 * np.sin(np.clip((X - 20) / 48, 0, 1) * math.pi))
    return rgb, a


def sleigh(g):
    """Red, gold and too full, its back to the chimney."""
    P = lambda x, y: (146 + x, 196 + y)  # noqa: E731
    gold = "#e0a838"
    far = [P(-34, -4), P(30, -4), P(39, -8), P(42, -15), P(38, -19)]
    g.limb(curve(far, 5), [1.1] * 21, "#8a6428", ol=0.5)
    g.blob([P(-22, -34), P(-30, -44), P(-29, -58), P(-20, -68), P(-9, -73), P(0, -68), P(9, -60), P(13, -46), P(10, -33)], lambda X, Y, d: C("#a87c50") * (0.85 + 0.25 * noise(X, Y, (3, 9), 3))[..., None], r=13, bump=lambda X, Y, d: 1.6 * np.sin(X * 0.42 + 0.5 * np.sin(Y * 0.2)))
    g.blob([P(-16, -69), P(-10, -76), P(-3, -75), P(3, -68), P(-6, -66)], "#8c6440", r=4)
    g.limb([P(-15, -69), P(-6, -67.4), P(3, -68)], [1.4, 1.4, 1.4], "#c8242a", ol=0.5)
    g.blob([P(-22, -50), P(-13, -52), P(-11, -43), P(-20, -41)], "#7c9ab0", smooth_=False, r=2, ol=0.5)

    def box_(x0, y0, x1, y1, col, rib):
        g.blob([P(x0, y0), P(x1, y0 - 1), P(x1, y1), P(x0, y1)], col, smooth_=False, r=2)
        m = (x0 + x1) / 2
        g.blob([P(m - 1.6, y0), P(m + 1.6, y0), P(m + 1.6, y1), P(m - 1.6, y1)], rib, smooth_=False, r=1, ol=0.3)
        bow(g, P(m, y0 - 1), 0.55, rib)
    box_(11, -47, 24, -28, "#2c6cb0", "#f0d060")
    box_(6, -39, 17, -26, "#3a8a48", "#e03030")
    q = curve([P(27, -26), P(27, -45), P(30, -50), P(34, -48), P(34, -43)], 5)
    g.limb(q, [1.8] * len(q), lambda X, Y, d: np.where((np.mod(X + Y * 1.2, 5) < 2.5)[..., None], C("#d42428"), C("#faf4f0")), ol=0.6)
    b = [P(-36, -47), P(-41, -52), P(-39, -40), P(-36, -26), P(-31, -14), P(-20, -11), P(10, -11), P(24, -13), P(31, -20), P(33, -30), P(38, -35), P(43, -33), P(41, -39), P(34, -41), P(27, -36), P(22, -29), P(8, -27), P(-12, -28), P(-24, -33), P(-30, -42)]
    g.dark(b, 0.4, 5, (0, -4))
    g.blob(b, lambda X, Y, d: lerp(C("#b8181e"), C("#8a1018"), smooth(-34, -14, Y - 196)), r=5, sp=0.45, n=5)
    top = curve([P(-39, -50), P(-34, -44), P(-28, -36), P(-14, -29.4), P(8, -28), P(22, -30), P(28, -37), P(35, -40.6), P(41, -37), P(39.4, -33.4)], 5)
    g.limb(top, [1.5] * len(top), gold, r=1.5, sp=0.7)
    g.stroke(curve([P(-26, -26), P(-14, -21), P(-4, -23), P(4, -19), P(14, -22), P(24, -20)], 5), 0.8, gold)
    for c, r in ((P(-20, -19), 2.8), (P(-1, -18), 2.8), (P(18, -17), 2.6)):
        g.ell(c, r, r, gold, ol=0.4, sp=0.6)
        g.ell(c, r * 0.5, r * 0.5, "#b8181e", ol=0)
    for x in (-24, 0, 20):
        g.limb([P(x, -11), P(x - 2, -1)], [1.3, 1.1], gold, sp=0.5)
    near = curve([P(-40, 0.4), P(26, 0.6), P(37, -3), P(43, -11), P(40, -17.6), P(35.4, -15.4), P(36.4, -12.4)], 5)
    g.limb(near, [1.7] * len(near), gold, r=1.7, sp=0.6)
    g.blob([P(-34, -31), P(-26, -36.6), P(-20, -32.6), P(-10, -31.4), P(-4, -29.6), P(-16, -28.4), P(-28, -30)], SNOW, r=2.6, line="#24386c", ol=0.4)


SLAMP = (184.0, 152.0)


def deer(g, at, z, p, part="body"):
    """One of the team, to the right, his face a little to us. p: coat, nod (degrees, + nose down), eyes, ear, ant (antlers: spread, tines), nose, lids."""
    ax, ay = at
    P = lambda x, y: (ax + x * z, ay + y * z)  # noqa: E731
    dk, md, lt = p.get("coat", ("#5a3622", "#8a5834", "#d8b48c"))
    coat = lambda X, Y, d: lerp(lerp(C(md), C(dk), 0.7 * smooth(ay - 40 * z, ay - 52 * z, Y)), C(lt), 0.75 * smooth(ay - 30 * z, ay - 24 * z, Y))  # noqa: E731
    leg = lambda X, Y, d: lerp(C(md), C(dk), smooth(ay - 20 * z, ay - 6 * z, Y))  # noqa: E731
    fur = lambda X, Y, d: 0.5 * noise(X, Y, (2.4, 1.4), 3)  # noqa: E731

    def foreleg(up=0.0):
        k = up * 6
        pts = [P(13, -28), P(14.5 + k, -15 - k * 0.6), P(13.6 + k * 0.4, -3.5 - k)]
        g.limb(pts, [4.4 * z, 2.7 * z, 2.0 * z], leg)
        x, y = pts[-1]
        g.blob([(x - 2.5 * z, y - 0.4), (x + 2.5 * z, y - 0.4), (x + 3.8 * z, y + 4.2 * z), (x - 2.9 * z, y + 4.2 * z)], "#241a1c", smooth_=False, r=2)
    if part == "body":
        for x, y in ((-12, -2.4), (9, -2.4)):
            g.limb([P(x, -28), P(x + (-3 if x < 0 else 2), -15), P(x + 1, y - 2)], [4.2 * z, 2.4 * z, 1.8 * z], C(dk) * 0.8)
            g.blob([P(x - 1.5, y - 2), P(x + 3.4, y - 2), P(x + 4.4, y + 1.6), P(x - 1.6, y + 1.6)], "#1c1418", smooth_=False, r=2)
        g.blob([P(-23, -44), P(-29, -47), P(-30, -41), P(-25, -37)], lt, r=3)
        g.blob([P(-24, -42), P(-17, -48), P(-4, -46.5), P(8, -48), P(17, -47), P(21, -40), P(19, -30), P(11, -25.6), P(-4, -26), P(-15, -26), P(-23, -31)], coat, r=10 * z, bump=fur)
        g.limb([P(-15, -32), P(-20, -17), P(-16.4, -4)], [6.6 * z, 2.9 * z, 2.0 * z], leg)
        g.blob([P(-19, -4.4), P(-14, -4.4), P(-12.6, 0.4), P(-19.4, 0.4)], "#241a1c", smooth_=False, r=2)
        if not p.get("stamps"):
            foreleg()
        g.blob([P(8, -46), P(14, -53), P(18, -60), P(27, -58), P(25, -48), P(23, -40), P(18, -33), P(11, -36)], lambda X, Y, d: lerp(coat(X, Y, d), C(lt), 0.8 * smooth(ax + 15 * z, ax + 22 * z, X)), r=8 * z, bump=lambda X, Y, d: 1.0 * noise(X, Y, (2.2, 4), 5))
        g.blob([P(-12, -48.6), P(5, -47.6), P(6, -36), P(-12, -36)], lambda X, Y, d: np.where((d > -1.6)[..., None], C("#e8b43c"), C("#a8181e")), smooth_=False, r=4, bump=lambda X, Y, d: 0.3 * np.sin(X))
        g.limb([P(-20, -38), P(8, -36), P(20, -37)], [1.1, 1.1, 1.1], "#a8181e", ol=0.5)
        q = curve([P(9, -49), P(13, -38), P(20, -35), P(25.6, -41)], 5)
        g.limb(q, [1.7] * len(q), "#a8181e", ol=0.5)
        for i in range(2, len(q), 4):
            g.ell(q[i], 1.7, 1.7, "#f0c04c", ol=0.45, sp=0.8)
        return
    if part == "leg":
        foreleg(p.get("up", 0.0))
        return
    a = math.radians(p.get("nod", 0.0))
    fl = p.get("flip", 1)
    ox, oy = p.get("neck", (21, -58))
    H = lambda x, y: P(ox + fl * (x * math.cos(a) - y * math.sin(a)), oy + x * math.sin(a) + y * math.cos(a))  # noqa: E731
    sp_, n = p.get("ant", (1.0, 3))
    horn = lambda X, Y, d: lerp(C("#8c6c50"), C("#e8d8bc"), 0.5 + 0.5 * smooth(oy * z + ay - 12 * z, oy * z + ay - 34 * z, Y))  # noqa: E731
    for k, sh in ((0, 0.7), (1, 1.0)):
        o = 5.0 * (1 - k)
        q = curve([H(1 + o, -8), H(-3.5 * sp_ + o, -15 * sp_), H(-9.5 * sp_ + 1.6 * o, -22 * sp_), H(-9 * sp_ + 2.0 * o, -31 * sp_)], 5)
        for i in range(n):
            b = q[min((i + 1) * (len(q) - 3) // n, len(q) - 2)]
            e_ = (b[0] + fl * (6.5 - i * 0.9) * z * sp_, b[1] - (6.5 + i * 0.7) * z * sp_)
            g.limb([b, ((b[0] + e_[0]) / 2 + fl * 1.4 * z, (b[1] + e_[1]) / 2 + 1.2 * z), e_], [1.35 * z, 1.15 * z, 0.6 * z], horn, ol=0.6, tone=sh)
        g.limb(q, [2.1 * z] * 5 + [1.7 * z] * 6 + [1.1 * z] * (len(q) - 12) + [0.7 * z], horn, ol=0.6, tone=sh)
    er = p.get("ear", 0.0)
    g.blob([H(-2, -6), H(-7 - er * 0.4, -9 - er * 2), H(-13 - er, -8.6 - er * 3), H(-9, -4.4 - er), H(-3, -2)], C(md) * 0.95, r=3)
    g.blob([H(-4, -5.6), H(-7.4 - er * 0.4, -7.6 - er * 2), H(-10.6 - er, -7.6 - er * 2.6), H(-7, -5.2 - er)], "#d89a88", r=2, ol=0)
    g.blob([H(-5, -5), H(0, -9), H(6, -9), H(10, -5), H(14, -0.6), H(20, 1.6), H(22.4, 5.4), H(20, 9.6), H(13, 10.4), H(6, 9.6), H(0, 9), H(-5, 5)], lambda X, Y, d: lerp(C(md), C(dk), 0.5 * smooth(H(0, -3)[1], H(0, -9)[1], Y)), r=7 * z, bump=fur)
    g.blob([H(9, 3), H(14, 0.8), H(20, 2.4), H(21.6, 6), H(19, 9.0), H(12, 9.4), H(7.4, 7.4)], lt, r=5 * z, ol=0)
    red_ = p.get("nose") == "red"
    g.ell(H(20.6, 3.0), 3.1 * z, 2.7 * z, "#e02020" if red_ else "#2c1c1c", r=3, sp=0.7, ol=0.5, em=np.array([0.55, 0.06, 0.03]) if red_ else None)
    mo = p.get("mouth", "calm")
    if mo == "smile":
        g.stroke([H(19.4, 7.8), H(15.4, 8.6), H(11, 6.8), H(9.6, 5.0)], 0.5, "#4a2018")
    elif mo == "open":
        g.blob([H(19, 8.0), H(13, 7.6), H(11.6, 9.4), H(15, 12.2), H(18.6, 11)], "#7c1a1c", r=1, ol=0.5)
    else:
        g.stroke([H(19.6, 7.8), H(16, 7.8), H(12.6, 7.4)], 0.45, "#4a2018")
    ey, ld = p.get("eyes", "fwd"), p.get("lids", 0.0)
    for x, y, w_ in ((10.8, -3.6, 1.5), (4.4, -2.2, 2.4)):
        if ey == "shut":
            g.stroke([H(x - w_, y + 0.4), H(x, y + 1.4), H(x + w_, y + 0.4)], 0.55 * z, "#1c0e10")
            continue
        cc = H(x, y)
        g.ell(cc, w_ * z, 2.7 * z, "#fdf8f0", ol=0.5, line="#24140f", r=0.5, em=np.array([0.08, 0.08, 0.09]))
        gx, gy = dict(fwd=(0.6, 0.2), us=(-0.1, 0.3), up=(0.3, -1.0), back=(-0.9, 0.1), down=(0.5, 1.0))[ey]
        c = H(x + gx * w_ / 2.4, y + gy)
        g.ell(c, w_ * 0.80 * z, 2.15 * z, "#24140f", ol=0, r=0.5)
        sl = g.sl(cc[0] - 5, cc[1] - 5, cc[0] + 5, cc[1] + 5)
        g.em[sl] += aa(circle(g.X[sl], g.Y[sl], (c[0] - 0.5 * z, c[1] - 0.8 * z), 0.6 * z))[..., None] * 0.9
        if ld:
            m = aa(ellipse(g.X[sl], g.Y[sl], cc, w_ * z + 0.3, 2.9 * z)) * aa(g.Y[sl] - (cc[1] - 2.7 * z + 5.4 * z * ld))
            g.tint(sl, m, C(md) * 0.9)
            g.em[sl] *= 1 - m[..., None]
            g.stroke([H(x - w_, y - 2.7 + 5.4 * ld), H(x + w_, y - 2.7 + 5.4 * ld)], 0.45 * z, "#1c0e10")
        if p.get("lash"):
            g.stroke([H(x - w_, y - 1.6), H(x - w_ - 1.6, y - 2.8)], 0.4, "#1c0e10")


DEERLAMPS = [((0.34, -0.80, 0.42), np.array([0.80, 0.92, 1.12]) * 0.98, None, 0.08), ((184, 152, 26), np.array([1.3, 0.74, 0.28]) * 0.95, 26.0, 0.2)]
DEERAMB = (0.27, 0.29, 0.45)
TEAM = dict(
    blitzen=dict(at=(241, 192), z=0.93, coat=("#4c3a30", "#7c6250", "#d8c8b4"), ant=(0.62, 2), nod=-10, eyes="up", lash=True),
    old=dict(at=(211, 197.5), z=0.98, coat=("#4a2c1c", "#74482a", "#c8a078"), ant=(1.06, 4), nod=10, lids=0.42, eyes="fwd"),
    lead=dict(at=(273, 197), z=0.95, coat=("#6a3c20", "#a06a3c", "#e8c89c"), ant=(0.84, 3), nod=2, eyes="us", nose="red", mouth="smile", stamps=True),
    nosy=dict(at=(140, 180), z=0.95, coat=("#5c3a28", "#94683c", "#e0c096"), ant=(0.78, 3), nod=34, eyes="down", flip=-1, neck=(12, -46)))


def yard(s):
    """Sleigh and team, as they stand on the ridge; the heads are clips."""
    w = s.win(92, 88, 320, 206)
    X, Y = s.grid(w)
    for x0, x1, y in ((104, 192, 199), (185, 231, 199.5), (218, 260, 194), (247, 295, 199)):
        s.shade(w, 0.55 * np.clip(0.5 - ellipse(X, Y, ((x0 + x1) / 2 - 4, y), (x1 - x0) / 2, 3.2) / 4, 0, 1), (0.05, 0.09, 0.26))
    g = G(X, Y)
    dk, md, lt = TEAM["nosy"]["coat"]
    g.blob([(166, 176), (168, 156), (164, 140), (158, 128), (146, 130), (146, 142), (150, 160), (150, 178)], lambda X, Y, d: lerp(C(md), C(lt), 0.7 * smooth(156, 146, X)), r=8, bump=lambda X, Y, d: noise(X, Y, (2.2, 4), 5))
    sleigh(g)
    for n in ("blitzen", "old", "lead"):
        deer(g, TEAM[n]["at"], TEAM[n]["z"], TEAM[n])
    for pts in ([(188, 158), (198, 156), (209, 158)], [(225, 158), (231, 153), (240, 153)], [(256, 155), (264, 158), (271, 158)]):
        g.stroke(curve(pts, 5), 0.6, "#3a1416")
    lx, ly = SLAMP
    g.limb([(lx, ly - 9), (lx + 0.4, ly + 8)], [0.8, 0.8], "#a87830", ol=0.4)
    g.blob([(lx - 3.6, ly - 4), (lx, ly - 7.4), (lx + 3.6, ly - 4)], "#c89038", smooth_=False, r=2, ol=0.5)
    g.blob([(lx - 3.2, ly - 4), (lx + 3.2, ly - 4), (lx + 3.0, ly + 4), (lx - 3.0, ly + 4)], np.zeros(3), smooth_=False, r=1, em=lambda X, Y, d: ramp(["#e88a24", "#ffd870", "#fffbe0"], np.clip(1.2 - np.hypot(X - lx, Y - ly) / 4.4, 0, 1)), ol=0.6)
    g.blob([(lx - 3.6, ly + 4), (lx + 3.6, ly + 4), (lx + 3, ly + 6), (lx - 3, ly + 6)], "#c89038", smooth_=False, r=2, ol=0.5)
    s.paint(w, *g.lit(DEERLAMPS, DEERAMB))
    s.glow(w, 0.34 * np.exp(-(np.hypot(X - lx, Y - ly) / 13) ** 2), np.array([1.0, 0.66, 0.26]))


def deerhead(name, part="head"):
    q = TEAM[name]

    def fn(X, Y, p):
        g = G(X, Y)
        r = dict(q)
        r.update(p)
        deer(g, q["at"], q["z"], r, part)
        return g.lit(DEERLAMPS, DEERAMB, CEL)
    return fn


HEADS = dict(                                                         # the head stays where it is, but for the greedy one's: an ear, a lid, a look
    blitzen=[dict(), dict(ear=0.8), dict(eyes="fwd"), dict(eyes="shut"), dict(eyes="us", mouth="smile")],
    old=[dict(), dict(ear=0.7), dict(lids=0.9), dict(eyes="shut", lids=0.0), dict(eyes="back", lids=0.25)],
    lead=[dict(), dict(ear=0.9), dict(eyes="shut"), dict(eyes="back"), dict(eyes="us", mouth="open")],
    nosy=[dict(), dict(nod=39), dict(eyes="us"), dict(eyes="us", ear=0.9), dict(eyes="shut", mouth="open")])
SATF = (84.0, 203.0)
_shh = dict(R=((21, -38), (6.0, -39.4)), pt=True, front="R")
_rim = dict(L=((-21, -36), (-21, -29)), R=((21, -36), (21, -29)), cut=115.0)
SANTAS = [
    dict(at=SATF, face=dict(eyes="right", mouth="smile")),
    dict(at=SATF, face=dict(eyes="right", mouth="smile", flop=1.0)),
    dict(at=SATF, face=dict(eyes="us", mouth="smile")),
    dict(at=SATF, face=dict(eyes="us", mouth="o"), R=((22, -35), (13, -36)), pt=True, front="R"),
    dict(at=SATF, face=dict(eyes="us", mouth="shh"), **_shh),
    dict(at=SATF, face=dict(eyes="wink", mouth="shh"), **_shh),
    dict(at=SATF, face=dict(eyes="shut", mouth="smile"), R=((21, -40), (5.5, -47)), pt=True, front="R"),                               # 6 a finger beside his nose, and a nod
    dict(at=(45, 149), face=dict(eyes="wide", mouth="o"), sq=0.94, **_rim),                                                               # 7 in, and stuck
    dict(at=(45, 149), face=dict(eyes="down", mouth="o"), sq=0.94, lean=-4, **_rim),
    dict(at=(45, 180), face=dict(eyes="shut", mouth="o"), sq=1.04, L=((-15, -56), (-11, -72)), R=((15, -56), (11, -72)), cut=115.0),       # 9 down
    dict(gone=1)]

SOOTLAMPS = [((92, 632, 50), np.array([1.34, 1.02, 0.74]) * 1.12, 90.0, 0.35), ((50, 690, 20), np.array([1.6, 0.6, 0.16]) * 0.8, 30.0, 0.2), ((0.2, -0.5, 0.8), np.array([0.22, 0.17, 0.17]), None, 0.3)]
_in = dict(at=(49, 688), sit=13, soot=0.8, lamps=SOOTLAMPS, amb=(0.27, 0.18, 0.19), sq=0.96)


def _f(**k):
    return dict(soot=0.8, **k)


_reach = dict(R=((30, -41), (48, -62)))
HEARTHS = [
    dict(),                                                            # 0 the fire as it burns
    dict(sift=0), dict(sift=1),                                        # 1 a little soot comes down
    dict(puff=0.85), dict(boots=(-2, 2)), dict(boots=(2, -2)),         # 3 it all comes down, and two boots
    dict(santa=dict(_in, face=_f(eyes="shut", mouth="o"))), dict(santa=dict(_in, face=_f(eyes="us", mouth="grin"))),   # 6 bump; 7 at us
    dict(santa=dict(_in, face=_f(eyes="wink", mouth="grin"))), dict(santa=dict(_in, face=_f(eyes="right", mouth="smile"))),   # 9 sees her
    dict(santa=dict(_in, face=_f(eyes="right", mouth="smile"), **_reach)), dict(santa=dict(_in, face=_f(eyes="right", mouth="smile"), cookie=1, **_reach)),   # 10 reaches, 11 has it
    dict(santa=dict(_in, face=_f(eyes="down", mouth="o"), R=((22, -36), (12, -40)), front="R", cookie=1)),   # 12 to his mouth
    dict(santa=dict(_in, face=_f(eyes="shut", mouth="chew"), R=((22, -36), (12, -40)), front="R", cookie=2)),
    dict(santa=dict(_in, face=_f(eyes="shut", mouth="chew2"), R=((22, -36), (12, -40)), front="R", cookie=2)),
    dict(santa=dict(_in, face=_f(eyes="wink", mouth="smile"), R=((21, -40), (5.5, -47)), pt=True, front="R")),   # 15 a finger beside his nose
    dict(spark=1.0, lit=1)]                                            # 16 up he goes; the fire is back


def hearthclip(s, w):
    base = s.rgb[w].copy()
    sm = np.repeat(np.repeat(s.mouthmask[s.small(w)], SS, 0), SS, 1).astype(np.float32)

    ps = [p["santa"] for p in HEARTHS if "santa" in p]
    f_ = flat(s, w, santa, ps, 40)
    him = {repr(p): f_(None, None, k) for k, p in enumerate(ps)}

    def fn(X, Y, p):
        if not p:
            return base, 0 * X
        rgb, a = base.copy(), 0 * X
        cx = FIREAT[0]
        if "sift" in p:
            k = p["sift"]
            n = noise(X, Y - 14 * k, (2.0, 4.6), 21 + k)
            a = sm * ((n > 0.80) & (Y > 606) & (Y < 634 + 16 * k) & (Y > 600 + 10 * k))
            return ramp(["#1c1212", "#4a342c"], n * 0 + 0.5), a.astype(np.float32)
        if not p.get("lit"):
            # the fire is out: ash on the logs, a few embers
            ash = fbm(X, Y, (5, 3), 88, 3)
            dim = rgb * np.array([0.40, 0.34, 0.36]) + 0.02
            dim = lerp(dim, C("#5a4c4c"), 0.55 * smooth(660, 684, Y) * smooth(0.45, 0.65, ash))
            dim = lerp(dim, C("#ff7420"), 0.85 * smooth(664, 676, Y) * smooth(0.70, 0.78, noise(X, Y, (2.4, 2), 8)))
            rgb, a = dim, sm.copy()

        def lay(c, k):
            nonlocal rgb, a
            rgb = lerp(rgb, c, k)
            a = np.maximum(a, k)
        if "boots" in p:
            k1, k2 = p["boots"]
            up = max(k1, 0) if k2 == 0 and k1 > 2 else 0
            g = G(X, Y)
            for x, k in ((41, k1 if not up else 0), (59, k2)):
                y = 640 - 2.6 * up + (2 if k > 0 else 0)
                q = lambda u, v, x=x, k=k, y=y: (x + u + k * (v + 40) / 40, y + v)  # noqa: E731
                g.limb([q(0, -44), q(0, -8)], [7.4, 6.4], C(SRED) * 0.8)
                g.blob([q(-6, -8), q(6, -8), q(6, 3), q(9.6 if x > 50 else 6.4, 5), q(9 if x > 50 else 6.4, 9.4), q(-6.4 if x > 50 else -9, 9.4), q(-6.4 if x > 50 else -9.6, 5), q(-6, 3)], "#322628", r=4, sp=0.4)
                g.limb([q(-5.4, -7.6), q(5.4, -7.6)], [2.8, 2.8], C(FUR) * 0.8, r=2.6, line="#4a3c50")
            c, k = g.lit(SOOTLAMPS, (0.24, 0.15, 0.16))
            lay(c, k * sm)
        if "santa" in p:
            c, k = him[repr(p["santa"])]
            lay(c, k * np.clip(sm + (Y > 672) + (X > 70), 0, 1))
        if "puff" in p:
            q, cl = p["puff"], p.get("clear", 0.0)
            f = np.full(X.shape, -1.0, np.float32)
            tone = 0 * X
            for i in range(17):
                h1, h2, h3 = hash2(i, 1, 5), hash2(i, 2, 5), hash2(i, 3, 5)
                x = cx - 4 + (h1 - 0.5) * 36 + (q - 0.3) * (34 * h1 + 6) + 10 * cl
                y = 628 + 58 * h2 * min(1, q * 1.3) - 10 * cl * (1 + h3) + 6 * (q > 0.5)
                r = (9 + 9 * h3) * (0.45 + 0.65 * q) * (1 - 0.72 * cl)
                e = 1 - np.hypot(X - x, Y - y) / r - 0.45 * (noise(X, Y, 5, i) - 0.5)
                m = e > f
                f = np.maximum(f, e)
                tone = np.where(m, 0.45 + 0.35 * ((X - x) * 0.4 - (Y - y) * 0.7) / r + 0.25 * (noise(X, Y, 6, 31) - 0.5), tone)
            k = aa(-f * 8, 1.4) * np.clip(sm + (X > 70) * (X < 84) * (Y < 664), 0, 1)
            lay(ramp(["#181014", "#342628", "#5e463e", "#94705a"], steps(tone, 5, 0.3)), k)
        if "spark" in p:
            q = p["spark"]
            k = np.zeros(X.shape, np.float32)
            for i in range(34):
                x, y = 28 + 44 * hash2(i, 4, 2), 610 + 70 * np.mod(hash2(i, 5, 2) - 0.25 * q, 1)
                d = np.minimum(np.abs(X - x) * 2.6 + np.abs(Y - y) * 0.55, np.abs(X - x) * 0.55 + np.abs(Y - y) * 2.6)
                k = np.maximum(k, np.clip((0.9 + 2.2 * hash2(i, 6, 2)) * q - d * 0.8, 0, 1))
            lay(lerp(C("#ffc850"), C("#fffbe0"), k), k * sm)
        return rgb, a
    return fn


# ============================================================================== at the window ==
def flyer(X, Y, at, sg, bob, z=1.0):
    """The sleigh, far off, as a dark shape with one spark of light: sg -1 to the left. A trail of glitter."""
    x, y = (X - at[0]) * sg / z, (Y - at[1]) / z
    d = poly(x, y, [(-15, -2.6), (-13.4, -2.0), (-11, -1.8), (-7.2, -2.2), (-6.6, -0.6), (-8, 1.2), (-13.6, 1.2), (-15, -0.4)])
    d = np.minimum(d, line(x, y, [(-15, 2.2), (-6.6, 2.2), (-5.6, 1.2)]) - 0.35)
    red = np.minimum(circle(x, y, (-10.0, -3.2), 1.7), circle(x, y, (-9.4, -5.2), 1.0))
    sack = circle(x, y, (-13, -3.6), 2.2)
    for i, (bx, ph) in enumerate(((-0.5, 0), (5.5, 1), (11.5, 0))):
        o = -0.35 * i - 0.5 + 0.5 * math.sin(bob + ph * 2.4)
        e = np.minimum(ellipse(x, y, (bx, o), 2.7, 1.25), taper(x, y, (bx + 2, o - 0.6), (bx + 3.6, o - 2.6), 0.9, 0.7))
        e = np.minimum(e, ellipse(x, y, (bx + 4.4, o - 2.7), 1.3, 0.7))
        e = np.minimum(e, line(x, y, [(bx + 3.4, o - 3.2), (bx + 2.8, o - 5.0), (bx + 3.6, o - 5.6)]) - 0.3)
        k = 1.5 * math.sin(bob + ph * 2.4)
        e = np.minimum(e, line(x, y, [(bx + 1.8, o + 0.8), (bx + 3.2 + k, o + 2.8)]) - 0.4)
        e = np.minimum(e, line(x, y, [(bx - 1.8, o + 0.8), (bx - 3.0 - k, o + 2.8)]) - 0.4)
        d = np.minimum(d, e)
    d = np.minimum(d, line(x, y, [(-7, -1.0), (12, -1.6)]) - 0.22)
    c = np.zeros(X.shape + (3,), np.float32) + C("#0a1030")
    c = np.where((red < 0.2)[..., None], C("#d02a2a"), c)
    c = np.where((sack < 0.2)[..., None], C("#5a4a4a"), c)
    nose = circle(x, y, (17.2, -3.3), 0.8)
    c = np.where((nose < 0.2)[..., None], C("#ff5040"), c)
    a = aa(np.minimum(np.minimum(d, red), np.minimum(sack, nose)) - 0.1)
    for i in range(3):                                                 # gold dust behind them
        tx, ty = round((at[0] + sg * (-18 - i * 4.5) * z) * 1.0) + 0.5, (math.floor((at[1] + (1.5 + 1.2 * math.sin(i * 2.1 + bob)) * z) / ASPECT) + 0.5) * ASPECT
        q = np.maximum(np.abs(X - tx) - 0.5, np.abs(Y - ty) - 0.6)
        c = np.where((q <= 0)[..., None], C("#ffe9a0"), c)
        a = np.maximum(a, (q <= 0) * 1.0)
    return c, a


NFLY, NFALL, NBACK = 13, 3, 10


def windowpose(k):
    if k == 0:
        return None
    k -= 1
    if k < NFLY:
        u = k / (NFLY - 1.0)
        return ("fly", (181 - 97 * u, 507 + 32 * u ** 1.2 - 3 * math.sin(u * 5)), -1, k * 1.3, 0.84 + 0.08 * u)
    k -= NFLY
    if k < NFALL:
        return ("fall", (k + 0.6) / NFALL)
    k -= NFALL
    u = k / (NBACK - 1.0)
    return ("fly", (84 + 82 * u, 551 - 47 * u ** 0.9), 1, k * 1.3, 0.92 - 0.14 * u)


def windowfn(X, Y, k):
    q = windowpose(k)
    if q is None:
        return np.zeros(X.shape + (3,), np.float32), 0 * X
    if q[0] == "fly":
        return flyer(X, Y, *q[1:])
    p = q[1]
    f = np.full(X.shape, -1.0, np.float32)
    tone = 0 * X
    for i in range(14):
        h1, h2, h3 = hash2(i, 1, 9), hash2(i, 2, 9), hash2(i, 3, 9)
        y = 470 + 190 * (p * (0.80 + 0.55 * h2) - 0.30 * h2) + 26 * h2 * p
        x = 90 + 146 * h1 + 4 * math.sin(p * 5 + i)
        r = 3.4 + 6.5 * h3 ** 2
        e = 1 - np.hypot((X - x), (Y - y) * 0.62) / r - 0.35 * (noise(X, Y, 3, i) - 0.5)
        m = e > f
        f = np.maximum(f, e)
        tone = np.where(m, 0.62 + 0.4 * ((X - x) * -0.4 - (Y - y) * 0.5) / r, tone)
    tone = steps(tone, 3, 0.05)
    dust = (hash2(np.floor(X), np.floor(Y / 1.2), 40 + k) > 0.992) & (Y < 480 + 175 * p) & (Y > 400 + 190 * p)
    return ramp(["#7ea4dc", "#c4daf6", "#ffffff"], np.where(dust, 0.8, tone)), np.maximum(aa(-f * 5, 1.2), dust * 0.9)


# ================================================================================ the poses ==
ROCK = [4, 3, 0, -3, -4]                                               # pixels at the height of her head; 1 and -1 come between
FACES = dict(read=dict(face=dict(eyes="down", mouth="soft"), tilt=-10), up=dict(face=dict(eyes="up", mouth="o", brow=1.0, spec=1.0), tilt=-1),
             know=dict(face=dict(eyes="us", mouth="smile", brow=0.5, spec=1.0), tilt=-1), wink=dict(face=dict(eyes="happy", mouth="smile", brow=0.5, spec=1.0), tilt=-1),
             laugh=dict(face=dict(eyes="happy", mouth="open", brow=0.5, spec=1.0), tilt=-1), fire=dict(face=dict(eyes="fire", mouth="smile", brow=0.5, spec=1.0), tilt=-1))
MRS = [dict(), dict(a=ROCK[1]), dict(a=ROCK[0]), dict(a=ROCK[3]), dict(a=ROCK[4])]                 # 0 upright; 1 2 back; 3 4 before
MRS += [dict(face=dict(eyes="down", mouth="open"), tilt=-10)]                                    # 5 reads aloud
MRS += [dict(page=0.35, hand=(-7, -8)), dict(page=0.7, hand=(-7, -8))]                           # 6 7 a page
MRS += [dict(**FACES[k]) for k in ("up", "know", "wink", "laugh", "fire")]                       # 8 9 10 11 12: one place of the head but for the first
MRS += [dict(FACES["fire"], reach=1.0), dict(FACES["laugh"], reach=1.0, cookie=0)]              # 13 14
MRS += [dict(a=1), dict(a=-1)]                                                                   # 15 16 between upright and leaning
# the smile over her spectacles, the head as it is when she reads: only the face is new at each place of the rock
_sm = dict(face=dict(eyes="fire", mouth="smile", brow=0.5, spec=1.0), tilt=-10)
READ = {0: 0, 1: 15, 3: 1, 4: 2, -1: 16, -3: 3, -4: 4}                                           # place -> pose
SMILE = {a: 17 + i for i, a in enumerate((0, 1, 3, 4, -1, -3, -4))}
MRS += [dict(_sm, a=a) for a in SMILE]                                                           # 17..23
THERE = [0, -1, -3, -4, -3, -1, 0, 1, 3, 4, 3, 1]                                                # and back: slower at the ends
STAND = {0: 120, 1: 140, 3: 190, 4: 400}                                                         # ms at each place


def rockseq():
    return [(READ[a], STAND[abs(a)]) for a in THERE]


def smileseq():
    """Three times there and back with a smile; now and then a glance down at the page. Each glance begins and ends while she stands
    at a place, a different one each time: so every smiling pose is a face away from a reading one, which is what the disk keeps."""
    down = {(0, 3), (0, 7), (1, 9), (2, 1), (2, 2), (2, 8)}               # (time round, step) at which her eyes change
    o, up = [(READ[0], 60), (SMILE[0], 60)], True                         # it starts with a blink
    for n in range(3):
        for i, a in enumerate(THERE):
            if (n, i) == (0, 0):
                continue
            ms = STAND[abs(a)]
            if (n, i) in down:
                o += [((SMILE if up else READ)[a], ms // 2), ((READ if up else SMILE)[a], ms - ms // 2)]
                up = not up
            else:
                o.append(((SMILE if up else READ)[a], ms))
    assert up
    return o


def rolled(a, w, X, Y):
    """Where each pixel of the window comes from when the chair is rolled by a (pixels, at her head's height, + back):
    whole rows go sideways by whole pixels, so that a colour stays itself; the runners and legs also rise and fall."""
    x, y = X[SS // 2::SS, SS // 2::SS], Y[SS // 2::SS, SS // 2::SS]
    lever = (NEARC[1] + 3 - y) / 146.0
    dx = np.round(a * lever * 1.0)
    dy = np.where(y > 668, np.round((x - NEARC[0]) * a / 146.0 / ASPECT), 0)
    j, i = np.floor(x - dx - w[1].start / SS).astype(int), (np.floor(y / ASPECT) - dy - w[0].start / SS).astype(int)
    ok = (i >= 0) & (i < x.shape[0]) & (j >= 0) & (j < x.shape[1])
    return np.clip(i, 0, x.shape[0] - 1), np.clip(j, 0, x.shape[1] - 1), ok


def flat(s, w, fn, poses, n=48):
    """The poses as pixel art: n colours of the figure's own, crisp edges, no crumbs. What moves by a pixel then costs its edges,
    not its every pixel. A pose's "a" (the rock) is made from the one that does not lean, by moving pixels."""
    X, Y = s.grid(w)
    raw, order = {}, []
    for q in poses:
        k = repr(sorted((a, b) for a, b in q.items() if a != "a"))
        order.append(k)
        if k not in raw:
            rgb, a = fn(X, Y, {a: b for a, b in q.items() if a != "a"})
            a = np.broadcast_to(a, X.shape)
            c = s.down(rgb * a[..., None]) / np.maximum(s.down(a), 1e-3)[..., None]
            raw[k] = [np.clip(c, 0, 1), s.down(a) > 0.5]
    px = np.concatenate([c[o] for c, o in raw.values()]).astype(np.float32)
    L = F.oklab(px)
    cen = F.kmeans(L, n, limit=16000)
    ix = F.assign(L, cen)
    tab = np.array([px[ix == k].mean(0) if (ix == k).any() else (0, 0, 0) for k in range(len(cen))], np.float32)
    at, done = 0, {}
    for k, (c, o) in raw.items():
        i = np.zeros(o.shape, np.int32)
        i[o] = ix[at:at + o.sum()]
        at += int(o.sum())
        done[k] = (tab[i], o)
    out = []
    for q, k in zip(poses, order):
        c, o = done[k]
        if q.get("a"):
            i, j, ok = rolled(q["a"], w, X, Y)
            c, o = c[i, j], o[i, j] & ok
        up = lambda z: np.repeat(np.repeat(z, SS, 0), SS, 1)  # noqa: E731
        out.append((up(c), up(o.astype(np.float32))))
    return lambda X, Y, k: out[k]


def cache(fn, poses):
    """fn(X, Y, params) as the kit wants it, each pose painted once."""
    got = {}

    def f(X, Y, k):
        if k not in got:
            got[k] = fn(X, Y, poses[k]) if poses else fn(X, Y, k)
        return got[k]
    return f


def union(s, w, fn, n):
    X, Y = s.grid(w)
    m = np.zeros((s.h, 320), bool)
    for k in range(n):
        m[s.small(w)] |= s.down(np.broadcast_to(fn(X, Y, k)[1], X.shape).astype(np.float32)) > 0.12
    return m


def players(s):
    """Everything that is redrawn."""
    w = s.win(102, 545, 250, 712)
    f = flat(s, w, mrs, MRS, 60)
    s.figwin = [w]
    hers = union(s, w, f, len(MRS))
    s.clip("mrs", w, f, len(MRS), {
        "rock": rockseq(),
        "smile": smileseq(),
        "page": [(0, 260), (6, 200), (7, 220), (0, 500)],
        "aloud": [(0, 120), (5, 260), (0, 180), (5, 340), (0, 240), (5, 200), (0, 420), (5, 300), (0, 300)],
        "hear": [(0, 120), (12, 260), (8, 1700), (9, 1500), (10, 260), (9, 1100), (12, 200), (0, 300)],
        # the visit, beat for beat with the hearth's: oh! - she laughs - a biscuit - she watches him eat it - goodbye
        "visit": [(0, 80), (12, 180), (8, 3250), (11, 420), (10, 200), (11, 420), (10, 200), (11, 500), (12, 2350), (13, 2300), (14, 950), (12, 2300), (9, 1300), (10, 260), (12, 1500), (0, 100)]}, "rock", dither=0)
    # the cat
    w = s.win(60, 700, 130, 720)
    s.shade(w, 0.5 * np.clip(0.6 - ellipse(*s.grid(w), (99, 712), 24, 3.5) / 5, 0, 1))
    w = s.win(70, 660, 126, 716)
    f = flat(s, w, cat, CATPOSES, 28)
    s.figwin.append(w)
    his = union(s, w, f, len(CATPOSES))
    s.clip("cat", w, f, len(CATPOSES), {
        "sit": [(0, 1700), (1, 130), (2, 260), (1, 130), (0, 1900), (4, 150), (0, 1400), (3, 120), (0, 120), (3, 120), (0, 1100), (1, 130), (2, 300), (1, 130)],
        "up": [(0, 100), (3, 120), (0, 60), (5, 2600), (0, 200)],
        "window": [(0, 100), (8, 2900), (0, 200)],
        "us": [(0, 100), (6, 2200), (0, 200)],
        "stare": [(0, 500), (8, 1900), (0, 200), (3, 140)],
        "doze": [(0, 60), (7, 5000)]}, "sit", free=~hers, dither=0)
    # the fireplace
    w = s.win(18, 598, 114, 700)
    f = cache(hearthclip(s, w), HEARTHS)
    s.clip("hearth", w, f, len(HEARTHS), {
        "sift": [(0, 60), (1, 150), (2, 150), (0, 100)],
        "visit": [(0, 60), (1, 160), (3, 760), (4, 220), (5, 180), (4, 180), (5, 180), (4, 180), (5, 180), (4, 400), (6, 1100), (7, 900), (8, 280), (7, 700), (9, 2100),   # 7.4 s
                  (7, 500), (9, 800), (10, 1200), (11, 500), (12, 380)] + [(13, 170), (14, 170)] * 7 + [(9, 1100), (7, 800), (15, 1000), (16, 260), (0, 60)]}, None, free=~(hers | his), dither=0)
    # what passes the window
    w = s.win(88, 492, 236, 612)
    pane = s.down(s.pane) > 0.5
    s.clip("window", w, cache(windowfn, None), 1 + NFLY + NFALL + NBACK, {
        "fly": [(1 + k, 240) for k in range(NFLY)] + [(0, 100)],
        "fall": [(1 + NFLY + k, 190) for k in range(NFALL)] + [(0, 100)],
        "back": [(1 + NFLY + NFALL + k, 280) for k in range(NBACK)] + [(0, 100)]}, None, free=pane & ~hers, dither=0)
    # the balls that swing
    amp = [0, 13, -13]
    sw = [b for b in BALLS if b[4] == 2]

    def swing(X, Y, k):
        g = G(X, Y)
        for i, (x, y, r, col, _) in enumerate(sw):
            a = amp[k] * (1 - 0.12 * i)
            q = math.radians(a)
            ball(g, (x - math.sin(q) * (r + 5), y - (r + 5) + math.cos(q) * (r + 5)), r, col, a)
        return g.lit([], (1, 1, 1))
    q = [(0, 40), (1, 160), (0, 70), (2, 160), (0, 70), (1, 160), (0, 80), (2, 160), (0, 90), (1, 160), (0, 110), (2, 160), (0, 200)]
    s.clip("balls", s.win(250, 540, 306, 642), swing, len(amp), {"swing": q}, None)
    s.clip("mouse", s.win(182, 380, 258, 446), flat(s, s.win(182, 380, 258, 446), mouse, MICE, 28), len(MICE), {
        "sleep": [(0, 900), (1, 1000)],
        "start": [(0, 60), (2, 700), (3, 480), (2, 700), (4, 1500), (5, 900), (6, 700), (0, 300)],
        "peek": [(0, 60), (5, 900), (6, 1100), (0, 400)]}, "sleep", dither=0)
    # the roof
    w = s.win(12, 66, 114, 210)
    s.clip("santa", w, flat(s, w, santa, SANTAS, 40), len(SANTAS), {
        "idle": [(0, 1100), (1, 500)],
        "shh": [(0, 200), (2, 700), (3, 160), (4, 1300), (5, 420), (4, 700), (2, 400), (0, 100)],
        "down": [(0, 60), (2, 600), (6, 900), (10, 450), (7, 900), (8, 170), (7, 170), (8, 170), (7, 170), (8, 170), (7, 700), (9, 200)] + [(10, 15000)] * 5 + [(0, 100)]}, "idle", dither=0)
    for n, b, seqs, hold in (
            ("old", (206, 86, 256, 160), {"rest": [(0, 2300), (2, 200), (3, 1500), (2, 200), (0, 900), (1, 120), (0, 100), (1, 120)], "look": [(0, 60), (4, 1600), (0, 100)]}, "rest"),
            ("blitzen", (236, 92, 279, 150), {"gaze": [(0, 1700), (1, 130), (0, 130), (1, 130), (0, 1300), (2, 700), (3, 140), (2, 800)], "smile": [(0, 60), (4, 1500), (0, 60)]}, "gaze"),
            ("lead", (263.5, 88, 320, 164), {"stand": [(0, 1300), (2, 130), (0, 900), (1, 130), (0, 100), (1, 130), (0, 700), (3, 900)], "laugh": [(0, 60), (4, 260), (0, 180), (4, 260), (0, 180), (4, 700), (0, 60)]}, "stand"),
            ("nosy", (100, 78, 172, 164), {"nose": [(0, 380), (1, 300), (0, 380), (1, 300), (0, 700), (4, 220), (1, 220), (4, 220), (0, 500)], "caught": [(0, 60), (2, 1300), (3, 160), (2, 1400), (0, 200)]}, "nose")):
        s.clip(n, s.win(*b), flat(s, s.win(*b), deerhead(n), HEADS[n], 18), len(HEADS[n]), seqs, hold, dither=0)
    s.clip("hoof", s.win(270, 160, 302, 204), flat(s, s.win(270, 160, 302, 204), deerhead("lead", "leg"), [dict(), dict(up=0.5), dict(up=1.0)], 8), 3, {"still": [(0, 900)], "stamp": [(1, 110), (2, 260), (1, 60), (0, 260), (1, 110), (2, 260), (1, 60), (0, 500)]}, "still", dither=0)


def light(s):
    """How the room looks with the lamps low, and what the fire does to it."""
    X, Y = s.grid()
    fire_ = np.exp(-(np.hypot((X - 50) * 0.9, Y - 655) / 92) ** 2) * (Y > 480)
    lamp = np.exp(-(np.hypot(X - LANTERN[0], Y - LANTERN[1]) / 62) ** 2) * (Y > 322) * (Y < 446)
    tree_ = np.exp(-(((X - 292) / 52) ** 2 + ((Y - 600) / 130) ** 2)) * (Y > 450)
    glass = np.repeat(np.repeat((s.down(s.pane) > 0.4), SS, 0), SS, 1).astype(np.float32)
    s.maps = dict(fire=np.clip(fire_, 0, 1), lamp=lamp, tree=tree_, night=np.maximum(glass, (Y < 322) * 1.0))
    s.moods, s.figwin = ["base", "hush"], []

    def relight(m, g, rgb, win):
        f, l_, tr, nt = (s.maps[k][win][..., None] for k in ("fire", "lamp", "tree", "night"))
        fig = any(win == q for q in s.figwin)
        if fig:
            f, l_, tr, nt = 0.30 + np.round(f * 4) / 5, 0 * l_, np.round(tr * 2) / 2, 0 * nt
        o = rgb
        if m == "hush":
            k = np.clip(0.30 + 0.75 * f + 0.62 * tr + 0.75 * l_, 0, 1)
            o = rgb * (k * (1 - nt) + nt * 1.0) * (np.array([1.10, 0.97, 0.84], np.float32) if fig else 1.0) + (rgb * np.array([0.10, 0.14, 0.34], np.float32)) * (1 - k) * (1 - nt)
        return o + g * (0.30 * f * (1 - nt) + 0.12 * l_ * (1 - nt)) * np.array([1.0, 0.62, 0.24], np.float32) * (0.10 + 0.9 * o)
    s.relight = relight
    s.flicker(most=40)
    for (x0, y0, x1, y1), k in (((188, 392, 256, 446), 5), ((70, 128, 102, 160), 3), ((78, 668, 106, 694), 4), ((34, 632, 66, 668), 3), ((102, 524, 128, 550), 6), ((95, 366, 160, 396), 3), ((262, 386, 308, 426), 3), ((96, 450, 236, 486), 2), ((150, 560, 196, 614), 2.5)):
        s.heavy[s.small(s.win(x0, y0, x1, y1))] = k


def weather(s):
    m = (s.down(s.pane) > 0.6) & (s.down(s.calm) > 0.7)
    up, lo = m.copy(), m.copy()
    up[int(551 / ASPECT):] = False                                     # near flakes against the sky, far ones against the hills
    lo[:int(551 / ASPECT)] = False
    yy, xx = np.mgrid[0:s.h, 0:320]
    up &= np.hypot(xx + 0.5 - 114.5, (yy + 0.5) * ASPECT - 537) > 39     # not in the moon's own light
    lo[int(579 / ASPECT):] = False
    s.snow("flakes", up, layers=((44, 2, 2.4, 0.95),), n=8, ms=105, zone="low", backs=4, seed=11, tol=0.03)
    s.snow("drift", lo, layers=((60, 1, 1, 0.8),), n=8, ms=120, zone="low", backs=2, seed=4, tol=0.03)
    m = np.zeros((s.h, 320), bool)
    m[:168] = True
    s.snow("far", m, layers=((12, 1, 1.2, 0.65),), n=8, ms=95, zone="top", backs=3, seed=5, slant=0.12, tol=0.022)
    m[int(28 / ASPECT):int(116 / ASPECT), int(MOONAT[0] - MOONR):int(MOONAT[0] + MOONR)] = False
    s.snow("near", m, layers=((13, 2, 2.6, 0.95),), n=8, ms=85, zone="top", backs=4, seed=8, slant=0.12, tol=0.02)


class Story:
    """The script, written by one who knows where every clip is: a sequence that is played begins when the pass now running ends."""

    def __init__(q, s):
        q.o, q.t = [], 0.0
        q.len = {c["name"]: {k: sum(ms for _, ms in v) / 1000.0 for k, v in c["seqs"].items()} for c in s.clips_}
        q.hold = {c["name"]: c["hold"] for c in s.clips_}
        q.since = {c["name"]: 0.0 for c in s.clips_}                      # when its hold last began

    def end(q, clip):
        """When the pass now running ends."""
        a = q.since[clip]
        if a > q.t or not q.hold[clip]:
            return max(a, q.t)
        n = q.len[clip][q.hold[clip]]
        return a + math.ceil((q.t - a) / n - 1e-6) * n

    def wait(q, sec):
        if sec > 0.005:
            q.o.append(("wait", round(sec, 3)))
            q.t += round(sec, 3)

    def until(q, t):
        q.wait(t - q.t)

    def play(q, clip, seq, wait=False):
        a = q.end(clip)
        q.o.append(("playw" if wait else "play", clip, seq))
        q.since[clip] = a + q.len[clip][seq]
        if wait:
            q.t = q.since[clip]
        return a

    def loop(q, clip, seq):
        q.since[clip] = q.end(clip)
        q.hold[clip] = seq
        q.o.append(("loop", clip, seq))

    def cam(q, line_, sec):
        q.o.append(("cam", line_, sec))
        q.t += sec

    def do(q, *c):
        q.o.append(c)


def story(s):
    q = Story(s)

    def her(seq):
        """She does it when next she is upright. Asked for a second before: the script's clock slips a little with every command."""
        q.until(q.end("mrs") - 1.0 if q.end("mrs") - q.t > 1.0 else q.end("mrs") - 1.0 + q.len["mrs"][q.hold["mrs"]])
        return q.play("mrs", seq)
    q.wait(5)
    q.do("sfx", "creak")
    q.wait(0.5)
    her("page")
    q.wait(3.6)
    q.play("cat", "us")
    q.do("sfx", "pop")
    q.until(her("aloud") + 2.4)
    # a sleigh crosses the moon; only the cat sees, she rocks and reads
    q.do("sfx", "bells")
    q.play("window", "fly")
    q.play("cat", "window")
    q.wait(2.6)
    q.until(her("hear"))
    # and it has landed
    q.do("sfx", "thump")
    q.play("window", "fall")
    q.play("balls", "swing")
    q.play("hearth", "sift")
    q.play("cat", "up")
    q.wait(0.8)
    q.do("sfx", "poof")
    q.wait(4.6)
    q.do("mood", "hush", 3)
    q.cam(200, 6)
    # not even a mouse
    q.wait(1.4)
    q.do("sfx", "hoof")
    q.play("mouse", "start")
    q.wait(4.4)
    q.cam(0, 6)
    q.do("sfx", "bells")
    q.wait(2.0)
    q.play("hoof", "stamp")
    q.do("sfx", "hoof")
    q.wait(1.6)
    q.play("nosy", "caught")
    q.wait(1.4)
    q.play("santa", "shh", wait=True)
    q.play("lead", "laugh")
    q.play("santa", "down")
    for sec, name in ((1.8, "chime"), (0.5, "hoho"), (2.2, "whoosh")):
        q.wait(sec)
        q.do("sfx", name)
    q.wait(0.4)
    q.play("old", "look")
    q.play("blitzen", "smile")
    q.play("mrs", "rock", wait=True)                                   # unseen: from here the script's clock and hers agree again
    q.loop("cat", "stare")
    q.cam(200, 3.6)
    q.play("mouse", "peek")
    q.wait(1.0)
    q.cam(400, 3.8)
    # down the chimney
    v = her("visit")
    q.until(v)
    q.do("sfx", "poof")
    q.play("hearth", "visit")
    q.wait(0.4)
    q.loop("mrs", "smile")
    for at, c in ((2.4, ("sfx", "thump")), (3.6, ("sfx", "hoho")), (3.7, ("mood", "base", 3)), (9.9, ("sfx", "ding")), (13.2, ("sfx", "hoho")), (15.9, ("sfx", "chime")), (16.3, ("sfx", "whoosh"))):
        q.until(v + at)
        q.do(*c)
    q.loop("cat", "sit")
    q.wait(4)
    # and away; she rocks and smiles
    q.do("sfx", "bells")
    q.play("window", "back")
    q.play("cat", "window")
    q.wait(5)
    q.do("sfx", "hoho")
    q.wait(3)
    q.loop("cat", "doze")
    q.wait(1)
    q.loop("mrs", "rock")
    q.until(q.end("mrs") + 3 * q.len["mrs"]["rock"])
    q.loop("cat", "sit")
    q.until(q.end("mrs"))
    q.do("sfx", "creak")
    q.wait(q.len["mrs"]["rock"])
    return q.o


# ================================================================================= the stage ==
class Stage(F.Scene):
    """The kit's scene, but the big picture is matched to its colours with an eye to the disk: a pixel takes its left or upper
    neighbour's colour where that is as good to the eye (`thrift`, a squared distance). Calm places come out in runs."""
    thrift = float(os.environ.get("THRIFT", "0.0035"))

    def match(self, L, z, y0, x0, gain, flat=None):
        out = super().match(L, z, y0, x0, gain, flat)
        if flat is None or not self.thrift:                            # a clip's pose: left alone, so that what only moves stays itself
            return out
        ids, cen = self.table[z]
        back = np.zeros(256, np.int32)
        back[ids] = np.arange(len(ids))
        A = L.reshape(-1, L.shape[-1])
        q = (cen ** 2).sum(1)
        E = np.concatenate([(A[i:i + 16384] ** 2).sum(1)[:, None] + q[None] - 2 * A[i:i + 16384] @ cen.T for i in range(0, len(A), 16384)]).astype(np.float32)
        h, w = out.shape
        E = E.reshape(h, w, -1)
        tol = self.thrift * self.fine[y0:y0 + h] / np.sqrt(np.maximum(self.heavy[y0:y0 + h], 1))
        ix = back[out]
        for y in range(h):
            row, e, best, lim = ix[y].tolist(), E[y], E[y].min(1).tolist(), tol[y].tolist()
            up = ix[y - 1].tolist() if y else row
            for x in range(1, w):
                m = best[x] + lim[x]
                if row[x] != row[x - 1]:
                    a, b = row[x - 1], up[x]
                    if e[x, a] <= m:
                        row[x] = a
                    elif e[x, b] <= m:
                        row[x] = b
            ix[y] = row
        return ids[ix].astype(out.dtype)


def build(only=None):
    s = Stage("moonlit", 600, split=(170, 400), art=(56, 71, 71), runs=(16, 112, 112))
    s.fine = np.ones((s.h, 320), np.float32)                           # where a slow change must stay one: the sky, the moon, the snow
    s.fine[:158] = 0.22
    s.fine[158:262] = 0.5
    s.fine[425:470, 100:130] = 0.1                                      # the moon in the window
    s.dither = float(os.environ.get("DITHER", "0.2"))
    s.maps["fire"] = np.zeros((s.H, s.W), np.float32)
    s.mouth_of = lambda w: s.mouth[w[0].start - s.roomwin[0].start:w[0].stop - s.roomwin[0].start, w[1]]
    sky(s)
    nightlife(s)
    loft(s)
    room(s)
    s.wicks2 = []
    window(s)
    rug(s)
    curtains(s)
    hearthside(s)
    s.mouthmask = np.zeros((s.h, 320), bool)
    s.mouthmask[s.small(s.roomwin)] = s.down(s.mouth.astype(np.float32)) > 0.5
    fire(s)
    tree(s)
    trimmings(s)
    corner(s)
    flamelets(s)
    beamtop(s)
    potrack(s)
    treestar(s)
    roof(s)
    chimney(s)
    yard(s)
    light(s)
    weather(s)
    players(s)
    s.script = story(s)
    s.view("roof", 0)
    s.view("loft", 200)
    s.view("room", 400)
    return s


def sheet(path, fn, box_, ps, scale=5, cols=4, bg="#30304a"):
    """Figures by themselves, over one colour: to look at."""
    from PIL import Image
    s = F.Scene("x", 600)
    w = s.win(*box_)
    X, Y = s.grid(w)
    ims = []
    for q in ps:
        c, a = fn(X, Y, q)
        v = lerp(np.zeros(X.shape + (3,), np.float32) + C(bg), c, a)
        i = Image.fromarray(F.dac8(F.dac(s.down(v))))
        ims.append(i.resize((i.size[0] * scale, int(i.size[1] * scale * ASPECT)), Image.NEAREST))
    W, H = ims[0].size
    o = Image.new("RGB", (cols * W, -(-len(ims) // cols) * H))
    for k, i in enumerate(ims):
        o.paste(i, (k % cols * W, k // cols * H))
    o.save(path)


def shots(s, d):
    s.sheet(os.path.join(d, "big.png"), [dict(line=400, sec=2.3)], 1, 6)
    s.sheet(os.path.join(d, "face.png"), [dict(crop=(60, 122, 116, 172), poses=dict(santa=k)) for k in (0, 2, 4, 5)] + [dict(crop=(12, 82, 84, 122), poses=dict(santa=k)) for k in (7, 8)] + [dict(crop=(24, 620, 112, 692), poses=dict(hearth=k)) for k in (6, 7, 9, 11, 13, 15)], 4, 7)
    s.sheet(os.path.join(d, "cats.png"), [dict(crop=(70, 660, 126, 716), poses=dict(cat=k)) for k in range(9)], 5, 7)
    s.sheet(os.path.join(d, "bigroof.png"), [dict(line=0, sec=2.3)], 1, 6)
    """After compile(): what to look at."""
    j = lambda n: os.path.join(d, n)  # noqa: E731
    s.sheet(j("views.png"), [dict(line=400, sec=1.0), dict(line=200, sec=1), dict(line=0, sec=1), dict(line=400, sec=1, mood=1), dict(line=100, sec=2), dict(line=300, sec=2)], 2, 3)
    s.sheet(j("hearth.png"), [dict(crop=(0, 560, 200, 720), poses=dict(hearth=k, mrs=m)) for k, m in ((2, 8), (3, 8), (4, 8), (5, 8), (6, 8), (7, 11), (10, 13), (11, 14), (12, 14), (14, 12), (15, 9), (16, 9))], 4, 3)
    s.sheet(j("mrs.png"), [dict(crop=(104, 545, 248, 715), poses=dict(mrs=k)) for k in (4, 0, 2, 5, 6, 8, 23, 17, 20, 13)], 5, 3)
    s.sheet(j("santas.png"), [dict(crop=(8, 90, 200, 212), poses=dict(santa=k)) for k in range(11)], 4, 3)
    s.sheet(j("glass.png"), [dict(crop=(84, 484, 244, 620), sec=t) for t in (0.0, 0.21, 0.42, 2.0)], 2, 6)
    s.sheet(j("window.png"), [dict(crop=(80, 490, 245, 620), poses=dict(window=k)) for k in (3, 7, 10, 12, 14, 15, 16, 18, 20, 23)], 4, 3)


def look(s, path, views=None, scale=4):
    from PIL import Image
    r = s.rgb.copy()
    for c in s.clips_:
        X, Y = s.grid(c["win"])
        q, a = c["fn"](X, Y, 0)
        r[c["win"]] = lerp(r[c["win"]], q, np.broadcast_to(a, X.shape))
    for j in s.jobs:
        for win, fn, free, over in j["items"]:
            X, Y = s.grid(win)
            c, a = fn(X, Y, 5)
            if free is not None:
                a = a * np.repeat(np.repeat(free[s.small(win)], SS, 0), SS, 1)
            r[win] = lerp(r[win], c, np.broadcast_to(a, X.shape))
    a = F.dac8(F.dac(np.clip(s.down(r), 0, 1)))
    out = []
    for (x0, y0, x1, y1), sc in views:
        q = a[int(y0 / ASPECT):int(math.ceil(y1 / ASPECT)), int(x0):int(x1)]
        out.append(Image.fromarray(q).resize((q.shape[1] * sc, int(q.shape[0] * sc * ASPECT)), Image.NEAREST))
    W = sum(i.size[0] + 6 for i in out)
    o = Image.new("RGB", (W, max(i.size[1] for i in out)), (70, 70, 80))
    x = 0
    for i in out:
        o.paste(i, (x, 0))
        x += i.size[0] + 6
    o.save(path)


if __name__ == "__main__":
    if sys.argv[1:2] == ["faces"]:
        sheet(os.path.join(sys.argv[2], "faces.png"), mrs, (130, 548, 212, 625), list(FACES.values()), 5)
    elif sys.argv[1:2] == ["cat"]:
        sheet(os.path.join(sys.argv[2], "cat.png"), cat, (74, 656, 126, 718), CATPOSES, 6, 7)
    elif sys.argv[1:2] == ["mouse"]:
        sheet(os.path.join(sys.argv[2], "mouse.png"), mouse, (184, 380, 258, 446), MICE, 5, 5, "#5c3420")
    elif sys.argv[1:2] == ["santa"]:
        sheet(os.path.join(sys.argv[2], "santa.png"), santa, (12, 66, 116, 210), SANTAS, 4, 6)
    elif sys.argv[1:2] == ["deer"]:
        for n, b in (("old", (212, 88, 260, 160)), ("blitzen", (238, 94, 290, 160)), ("lead", (268, 90, 320, 160)), ("nosy", (100, 84, 170, 160))):
            sheet(os.path.join(sys.argv[2], n + ".png"), deerhead(n), b, HEADS[n], 5, 6)
    elif sys.argv[1:2] == ["rock"]:
        sheet(os.path.join(sys.argv[2], "rock.png"), mrs, (100, 545, 250, 720), [dict(a=-2.4), dict(a=2.4), dict(page=0.5), dict(reach=1.0, **FACES["fire"])], 3)
    elif sys.argv[1:2] == ["look"]:
        q = build(sys.argv[3:])
        look(q, os.path.join(sys.argv[2], "look.png"), [((0, 480, 320, 720), 5)] if "room" in sys.argv else [((0, 0, 320, 240), 4), ((0, 240, 320, 480), 4)])
    elif sys.argv[1:2] == ["shots"]:
        q = build()
        q.save(sys.argv[2])
        shots(q, sys.argv[2])
    else:
        build().save()
