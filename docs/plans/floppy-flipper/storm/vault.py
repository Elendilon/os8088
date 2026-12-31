#!/usr/bin/env python3
"""THE VAULT (../../FLOPPY-FLIPPER-SUPERCELL.md, section 8): a quiet, wide table with a storm printed on it, and another table inside the storm.

    python3 vault.py            out/vault.json, .png, -story.png, -whole.png
    python3 vault.py SCRATCH    the same, into a folder of your own

TWO PICTURES IN ONE CIRCLE. twin() draws the storm from below (outside) and the round radar table (inside), each over its own frames, and
groups the circle's pixels by BOTH histories at once: a colour is a pair (what it does outside, what it does inside). Every other state
(lightning, collapse, a coat off) is drawn too, and a colour is then the mean of what its pixels show there."""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stormkit as W  # noqa: E402

X, S, K, E, C, T, TAU = W.X, W.S, W.K, W.E, W.C, W.T, W.TAU
CX, CY, RV = 152, 290, 98.0                                           # the storm: centre (x, line), radius in true units
NF, NG = 12, 12                                                       # frames of the storm's turn, and of the radar's
WAVES = 3


def ramp(stops, v):
    """v (any array) along stops (0..255) -> rgb 0..1"""
    c = np.array(stops, np.float32) / 255
    p = np.clip(v, 0, 1) * (len(c) - 1)
    i = np.minimum(p.astype(int), len(c) - 2)
    return c[i] + (c[i + 1] - c[i]) * (p - i)[..., None]


def disc_grid(s=2):
    """The circle's window at s samples a pixel: x, y in true units from the centre."""
    h = int(math.ceil(RV / E.ASPECT)) + 1
    w = int(RV) + 1
    x = (np.arange(-w * s, w * s) + 0.5) / s
    y = (np.arange(-h * s, h * s) + 0.5) / s * E.ASPECT
    x, y = np.meshgrid(x.astype(np.float32), y.astype(np.float32))
    return x, y, (slice(CY - h, CY + h), slice(CX - w, CX + w))


def small(a, s=2):
    h, w = a.shape[0] // s, a.shape[1] // s
    return a.reshape((h, s, w, s) + a.shape[2:]).mean((1, 3))


# ------------------------------------------------------------------------------------------------- the storm, from below --
# plates, outermost first: (centre x, y, radius, how far it hangs, spiral lines on its lip)
PLATES = [(0, 0, 95, 9), (3, 3, 77, 9), (7, 7, 59, 9), (11, 11, 42, 9)]
KNOB = (17, 17, 23)
COOL = [(10, 12, 32), (22, 28, 58), (42, 54, 92), (74, 92, 132), (120, 140, 176), (176, 192, 214)]
WARM = [(0, 0, 0), (74, 22, 40), (168, 62, 78), (240, 128, 112), (255, 196, 150)]
GLOW = [(150, 56, 84), (226, 112, 110), (255, 176, 136), (255, 222, 178)]


def phase_field(x, y):
    q, th = np.hypot(x, y) / RV, np.arctan2(y, x)
    w_ = S.fnoise(x + 200, y + 200, 34, 3) - 0.5
    return th / TAU * WAVES + 0.95 * np.log(np.maximum(q, 0.10)) + 0.30 * w_


def storm(f, x, y, cool=COOL, warm=WARM, glow=GLOW, flash=None, frames=NF):
    """The storm at frame f: a relief of hanging plates, lit low from the lower right; the lumps on it go round."""
    ph = phase_field(x, y) - f / frames
    lump = 0.5 + 0.5 * np.cos(TAU * ph)
    lump = lump ** 1.5
    puff = S.fnoise(x + 300, y + 300, 13, 8) - 0.5
    h = np.zeros(x.shape, np.float32)
    ao = np.ones(x.shape, np.float32)
    top = np.zeros(x.shape, np.float32)                               # which plate one sees
    lines = np.zeros(x.shape, np.float32)
    for k, (cx, cy, r, hang) in enumerate(PLATES):
        q, th = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
        rim = r + 1.6 * np.sin(5 * th + k * 2) + 1.2 * np.sin(8 * th - k) + 2.6 * (S.fnoise(np.cos(th) * 60 + 90 * k, np.sin(th) * 60 + 200, 22, 6 + k) - 0.5) * 2
        e = rim - q                                                   # into the plate from its edge
        w = 13.0
        lip = np.sqrt(np.clip(1 - (1 - np.clip(e / w, 0, 1)) ** 2, 0, 1))
        h = np.where(e > 0, h * 0 + k * hang + hang * lip, h)
        ao = np.where(e > 0, 1.0, ao * (1 - 0.62 * np.exp(-np.clip(-e, 0, 99) / 6.5)))
        lines = np.where(e > 0, np.sin(TAU * (e / 4.6 + 0.6 * puff)) * np.exp(-e / 15), lines)
        top = np.where(e > 0, k + 1, top)
    # the wall cloud, lowest of all, and its tail
    kx, ky, kr = KNOB
    q, th = np.hypot(x - kx, y - ky), np.arctan2(y - ky, x - kx)
    rag = kr + 3.0 * np.sin(4 * th + 1) + 6 * puff + 2.0 * np.cos(TAU * ph)
    e = rag - q
    dome = np.sqrt(np.clip(1 - np.clip(q / np.maximum(rag, 1), 0, 1) ** 2, 0, 1))
    ao = np.where(e > 0, 1.0, ao * (1 - 0.6 * np.exp(-np.clip(-e, 0, 99) / 6)))
    h = np.where(e > 0, 38 + 15 * dome, h)
    top = np.where(e > 0, 5, top)
    lines = np.where(e > 0, 0, lines)
    h = h + 2.2 * lump * (top > 0) + 5.0 * puff + 0.45 * lines
    gy, gx = np.gradient(h, E.ASPECT / 2, 0.5)
    n = 1 / np.sqrt(1 + gx * gx + gy * gy)
    L = np.array([0.66, 0.60, 0.45])                                  # toward the light: lower right, low
    lit = (-gx * L[0] - gy * L[1] + L[2]) * n                         # h grows toward us
    sky = 0.42 + 0.30 * n + 0.30 * (gx * 0.6 + gy * 0.6) * n          # cool light from the other side
    d = np.clip((lit - 0.30) / 0.72, 0, 1) ** 1.25
    amb = np.clip(sky * 0.62 + 0.16 * (lump - 0.45) + 0.07 * top / 5, 0, 1) * (0.25 + 0.75 * ao)
    c = ramp(cool, amb)
    wv = d * (0.35 + 0.65 * ao) * (0.72 + 0.5 * lump)
    a = ramp(warm, wv)
    c = 1 - (1 - c * (1 - 0.55 * wv[..., None])) * (1 - a)
    if flash is not None:
        g = np.clip(flash * (0.25 + 0.9 * lump) * (0.4 + 0.6 * ao), 0, 1)[..., None]
        c = c + (np.array([0.88, 0.88, 1.0], np.float32) - c) * g
    # the light under the rim: clear sky, low down, seen past the edge
    q = np.hypot(x, y)
    g = ramp(glow, np.clip((q - 84) / 14 + 0.12 * np.cos(TAU * (ph * 1.0)), 0, 1))
    c = np.where((top > 0)[..., None], c, g)
    return np.clip(c, 0, 1).astype(np.float32)


# ------------------------------------------------------------------------------------------------- the table inside --
GREEN = [(2, 10, 12), (4, 24, 22), (8, 58, 40), (28, 128, 62), (120, 224, 96)]
COATS = [(48, 214, 84), (252, 222, 56), (246, 60, 44), (244, 60, 196)]
LAMPS = [(90, 240, 255)] * 6
R_CORE, R_WALL = 34.0, 90.0
LAMP_AT = [math.radians(a) for a in (-90, -30, 30, 90, 150, 210)]


def radar(f, x, y, coats=4, lamps=None, strike=None, frames=NG, floor=GREEN, dim=1.0):
    """The round table at frame f. coats: how many the core still wears. strike: (which lamp, 0..1)."""
    q, th = np.hypot(x, y), np.arctan2(y, x)
    ph = phase_field(x, y) - f / frames
    p = ph % 1
    arm = np.clip(1 - np.abs(p - 0.5) * 3.6, 0, 1)                    # echoes in arms that go round and outward
    fall = np.clip((q - 30) / 60, 0, 1)
    v = 0.10 + 0.62 * arm * (0.55 + 0.45 * fall) + 0.05 * np.sin(q * 0.6)
    c = ramp(floor, v)
    lamps = [0.25 + 0.75 * (int(f * 6 / frames) == k) for k in range(6)] if lamps is None else lamps
    if strike:
        k, g = strike
        lamps = [g if j == k else 0.15 for j in range(6)]
        d = np.abs((th - LAMP_AT[k] + math.pi) % TAU - math.pi) * q
        z = 3.2 * np.sin(q * 0.35 + k) + 2.0 * np.sin(q * 0.9)
        m = np.abs(d - z) < 1.1
        c = np.where((m & (q > R_CORE))[..., None], c + (1 - c) * g, c)
    for k, a in enumerate(LAMP_AT):
        d = np.hypot(x - 74 * math.cos(a), y - 74 * math.sin(a))
        lc = np.array(LAMPS[k], np.float32) / 255
        c = np.where((d < 9.0)[..., None], 0.02, c)
        c = np.where((d < 7.4)[..., None], lc * (0.18 + 0.82 * lamps[k]), c)
    # the core: rings of the forecasters' colours
    edge = [34, 27, 19.5, 11.5]
    c = np.where((q < R_CORE + 2.5)[..., None], 0.02, c)
    for k in range(4):
        if k < 4 - coats:
            col = np.array((10, 30, 26), np.float32) / 255
        else:
            col = np.array(COATS[k], np.float32) / 255
        hi = np.clip(0.72 - 0.34 * (np.cos(th + 2.25) < -0.1) + 0.28 * (np.cos(th + 2.25) > 0.35), 0, 1)
        c = np.where((q < edge[k])[..., None], np.clip(col * hi[..., None], 0, 1), c)
        c = np.where((np.abs(q - edge[k]) < 0.9)[..., None], 0.03, c)
    # the wall, with a gap at the foot: the way out
    lit = 0.5 - 0.5 * np.cos(th + 2.25)
    wall = ramp([(60, 70, 100), (150, 164, 190), (236, 244, 252)], np.clip(1.15 - np.abs(q - 93.5) / 4.5 * 0.8 - 0.25 * lit, 0, 1))
    c = np.where((q > R_WALL - 1.2)[..., None], 0.02, c)
    c = np.where((q > R_WALL)[..., None], wall, c)
    gap = (np.abs(x) < 15) & (y > 0) & (q > R_WALL - 1.2)
    c = np.where(gap[..., None], np.array([1.0, 0.75, 0.3]) * (0.35 + 0.5 * ((q - 88) / 10 - 0.5 > np.abs(x) / 15 - 0.4))[..., None], c)
    return np.clip(c * dim, 0, 1).astype(np.float32)


def cluster(P, w, n, seed=8088, iters=40):
    """k-means over features P (pixels, dims), greedy ++ start. Returns centres."""
    rng = np.random.default_rng(seed)
    sub = P if len(P) <= 9000 else P[rng.choice(len(P), 9000, False)]
    cen = [sub[rng.integers(len(sub))]]
    d = ((sub - cen[0]) ** 2).sum(1)
    for _ in range(1, n):
        cand = rng.choice(len(sub), 8, p=d / d.sum())
        opts = [np.minimum(d, ((sub - sub[c]) ** 2).sum(1)) for c in cand]
        b = int(np.argmin([o.sum() for o in opts]))
        cen.append(sub[cand[b]])
        d = opts[b]
    cen = np.array(cen)
    for _ in range(iters):
        a = ((sub ** 2).sum(1)[:, None] - 2 * sub @ cen.T + (cen ** 2).sum(1)[None]).argmin(1)
        cen = np.array([sub[a == k].mean(0) if (a == k).any() else cen[k] for k in range(n)])
    return cen


def twin(n=58, wo=1.0, wi=1.0, near=6):
    """(label of each pixel of the circle's window, -1 outside it; n; the window)"""
    x, y, sl = disc_grid()
    m = small((np.hypot(x, y) < RV).astype(np.float32)) > 0.5
    A = np.stack([small(storm(f, x, y))[m] for f in range(NF)], 1)
    B = np.stack([small(radar(f, x, y))[m] for f in range(NG)], 1)
    lab = lambda q, w: E.oklab(q.reshape(-1, 3)).reshape(len(q), -1) * (w / math.sqrt(q.shape[1]))      # noqa: E731
    P = np.concatenate([lab(A, wo), lab(B, wi)], 1).astype(np.float32)
    cen = cluster(P, None, n)
    # ordered dither: of the nearest few, the pair whose line passes nearest, and the threshold says which of the two
    D = (P ** 2).sum(1)[:, None] - 2 * P @ cen.T + (cen ** 2).sum(1)[None]
    o = np.argsort(D, 1)[:, :near]
    G = ((cen[:, None] - cen[None]) ** 2).sum(-1)
    a = o[:, 0]
    da = np.take_along_axis(D, a[:, None], 1)[:, 0]
    best, bk, bt = da.copy(), a.copy(), np.zeros(len(P), np.float32)
    for j in range(1, near):
        b = o[:, j]
        g = G[a, b]
        t_ = np.clip((da - np.take_along_axis(D, b[:, None], 1)[:, 0] + g) / (2 * g + 1e-9), 0, 0.5)
        e = da - 2 * t_ * (da - np.take_along_axis(D, b[:, None], 1)[:, 0] + g) / 2 + t_ * t_ * g + 0.10 * g * t_
        up = e < best
        best, bk, bt = np.where(up, e, best), np.where(up, b, bk), np.where(up, t_, bt)
    thr = S.bayer(m.shape, sl)[m]
    pick = np.where(bt > thr, bk, a)
    out = np.full(m.shape, -1)
    out[m] = pick
    return out, n, sl


def shades(out, n, fr):
    """fr: pictures of the circle (each at 2 samples a pixel) -> a run's frames: each colour the mean of its pixels."""
    m = out >= 0
    k = out[m]
    cnt = np.maximum(np.bincount(k, minlength=n), 1)[:, None]
    rows = []
    for im in fr:
        px = small(im)[m]
        rows.append([tuple(255 * c) for c in np.stack([np.bincount(k, px[:, j], n) for j in range(3)], 1) / cnt])
    return rows


# ----------------------------------------------------------------------------------------------------- the table --
COMMON = [("black", [(0, 0, 0)]),
          ("wall", [(30, 28, 46), (78, 78, 104), (134, 138, 164), (188, 194, 212), (232, 234, 244), (255, 255, 255)]),
          ("slate", [(14, 16, 34), (26, 32, 56), (44, 54, 84), (72, 86, 118), (112, 128, 158), (158, 172, 196)]),
          ("rose", [(44, 14, 40), (84, 24, 58), (132, 42, 76), (184, 70, 94), (226, 112, 118), (248, 164, 150), (255, 212, 190)]),
          ("violet", [(28, 18, 52), (52, 34, 84), (88, 60, 124), (136, 100, 168)]),
          ("cream", [(126, 100, 98), (188, 156, 140), (234, 210, 184), (255, 244, 222)]),
          ("amber", [(92, 46, 20), (168, 94, 28), (236, 160, 48), (255, 220, 120)]),
          ("red", [(96, 10, 30), (176, 22, 44), (236, 58, 64), (255, 130, 110)]),
          ("teal", [(8, 38, 52), (16, 82, 94), (44, 146, 148), (142, 222, 208)]),
          ("green", [(14, 60, 40), (40, 132, 70), (130, 210, 110)])]
TOP = [("dusk", [(18, 18, 44), (34, 30, 70), (62, 46, 96), (104, 66, 118), (156, 92, 128), (210, 126, 130)])]
LOW = [("field", [(34, 26, 40), (62, 40, 46), (100, 62, 50), (146, 96, 58), (194, 142, 78), (232, 192, 120)])]
INK = (0.04, 0.03, 0.09)
FOOT = 412                                                            # the print's horizon, in lines, on the axis


def floor(t):
    """The print: inflow in bands that bend into the storm, the fields under it."""
    XX, YY = E.XM, E.YM
    x, y = XX - CX, YY - CY * E.ASPECT
    q, th = np.hypot(x, y), np.arctan2(y, x)
    b = th * 11 / TAU + 2.1 * np.log(np.maximum(q, 20) / 98) + 0.10 * np.sin(q / 23)
    k, u = np.floor(b).astype(int) % 11, b % 1
    tone = np.array([0.30, 0.72, 0.42, 0.18, 0.60, 0.34, 0.80, 0.24, 0.50, 0.36, 0.66])[k]
    far = np.clip((q - 98) / 190, 0, 1)
    c = E.rc("slate", (0.16 + 0.42 * tone) * (1 - 0.35 * far))
    ro = E.rc("rose", (0.18 + 0.50 * tone) * (1 - 0.45 * far))
    c = np.where((k % 3 == 1)[..., None], ro, c)
    c = c * (1 - 0.22 * np.clip(u * 1.2, 0, 1)[..., None])
    edge = np.minimum(u, 1 - u) * q * TAU / 11 * 0.45
    c = np.where((edge < 0.9)[..., None], np.array(INK), c)
    c = np.where(((u > 0.0) & (u * q * TAU / 11 * 0.45 > 0.9) & (u * q * TAU / 11 * 0.45 < 2.1))[..., None], np.clip(c * 1.5 + 0.03, 0, 1), c)
    halo = np.exp(-np.clip(q - 98, 0, 999) / 9)[..., None] * 0.75
    c = c + (E.R["rose"][5] - c) * halo
    line = (FOOT + 14 * (x / 160) ** 2) * E.ASPECT                    # the fields run to a point on the axis
    f = np.arctan2(x, np.maximum(YY - line + 26, 1)) * 9
    w = np.floor(f).astype(int) % 4
    ld = np.clip(0.25 + 0.20 * np.array([0, 1, 2.2, 0.6])[w] + 0.25 * np.exp(-(YY - line) / 60), 0, 1)
    g = np.where((YY > LOWY)[..., None], E.rc("field", ld), E.rc("amber", ld * 0.45))
    g = np.where((np.abs(f - np.round(f)) * np.maximum(YY - line, 8) / 9 < 0.8)[..., None], np.array(INK), g)
    land = YY > line
    c = np.where(land[..., None], g, c)
    c = np.where((np.abs(YY - line) < 1.2)[..., None], np.array(INK), c)
    t.rgb[:] = np.clip(c, 0, 1)


LOWY = 424 * 1.2


def dots1():
    out = []
    for f in range(4):
        d = K.dots()
        yy, xx = np.mgrid[0:24, 0:64]
        q, th = np.hypot(xx - 13, yy - 11.5), np.arctan2(yy - 11.5, xx - 13)
        sw = ((th / TAU - f / 4) % 1)
        d[(q < 11)] = 2
        d[(q < 11) & (sw > 0.72)] = 5
        d[(np.abs(q - 5 - 0.5 * th) < 1.3) & (th > -1.6)] = 13
        d[np.abs(q - 11) < 0.6] = 9
        K.dot_text(d, 45, 4, ("SUPER", "THE", "SUPER", "IT IS")[f], 15, E.F5, True)
        K.dot_text(d, 45, 14, ("CELL", "VAULT", "CELL", "OPEN")[f], 11, E.F5, True)
        out.append(d)
    return out


def dots2():
    out = []
    for a, b in (("1,250,000", "BALL 2  9 SEC"), ("V A U L T", "SHOOT THE SLOT"), ("KICK IT IN", "THREE COATS LEFT"), ("COLLAPSE", "ALL SHOTS LIT")):
        d = K.dots()
        K.dot_text(d, 32, 4, a, 15, E.F5, True)
        d[14, 3:61] = 5
        K.dot_text(d, 32, 17, b, 10, E.F3, True)
        out.append(d)
    return out


def bezel(t, x, y, ramp_="slate", roof=0):
    pts = [(x - 5, y - 4), (x + 133, y - 4), (x + 133, y + 52), (x - 5, y + 52)]
    if roof:
        pts = [(x - 5, y - 4), (x + 64, y - 4 - roof), (x + 133, y - 4), (x + 133, y + 52), (x - 5, y + 52)]
    sl = E.bwin(pts, 8)
    d = E.sd_poly(E.XM[sl], E.YM[sl], [E.T(p) for p in pts]) - 1.5
    t.plate(sl, d, ramp_, 0.55, 2.0, wall=bool(roof))
    t.paint(sl, E.aa(np.abs(d + 2.6) - 0.6), E.R["rose"][4], cover=True)
    for q in (pts[0], pts[-1], pts[-2], pts[2] if roof else pts[1]):
        t.screw((q[0] + (2 if q[0] < 150 else -2), q[1] + (2 if q[1] < y else -2)), 2.0, "wall", cover=True)


def build(out):
    t = W.Storm("vault", COMMON, TOP, LOW)
    t.title = "THE VAULT"
    t.thunder()
    floor(t)
    # lamps
    pulse = [[0.5 + 0.5 * math.cos(TAU * (f / 8 - k / 3)) for k in range(3)] + [1.0, 0.0, 1.0] for f in range(8)]
    mid = t.lampset("mid", [(255, 190, 70)] * 3 + [(255, 110, 120), (120, 230, 220)], pattern=[p[:5] for p in pulse], ms=110)
    t.zone = "top"
    word = t.lampset("word", [(255, 226, 180)] * 5, on=(0, 1, 2, 3))
    tl = t.lampset("lanes", [(120, 230, 220)] * 3 + [(255, 190, 70), (255, 110, 120)], pattern=[[1, 0, 1, 1, .3], [1, 0, 1, .3, 1]], ms=300)
    t.zone = "low"
    lo = t.lampset("low", [(150, 210, 255), (255, 240, 170), (255, 110, 120)] + [(255, 190, 70)] * 4 + [(130, 230, 140)], on=(3, 4, 7))
    t.zone = None
    # the frame, and the lanes
    t.rail([(12, 616), (12, 78), (12, 8), (315, 8), (315, 78), (315, 640)], 2.4, smooth=92)
    t.rail([(292, 616), (292, 100)], 2.2)
    for x in (110, 138, 166, 194):
        t.rail([(x, 36), (x, 58)], 2.4)
    for k in range(3):
        t.star((124 + 28 * k, 48), tl(k))
        t.text(125 + 28 * k, 60, "SKY"[k], E.R["cream"][3], E.F5, centre=True)
    bezel(t, 88, 88, roof=13)
    for k, x in enumerate((54, 250)):
        t.bumper((x, 164), tl(3 + k), 16, "cream", "rose")
    for k in range(5):                                                # V A U L T, an arc over the storm, all above line 200
        a = math.radians(-90 + 11.5 * (k - 2))
        p = (CX + 128 * math.cos(a), CY + 128 * math.sin(a) / E.ASPECT)
        t.insert(p, word(k), "box", (10, 6.0), ring=1.2, word="VAULT"[k], font=E.F5)
    # left: a rollunder and its lane, and the post that kicks
    t.rail([(41, 246), (41, 338)], 2.2)
    t.insert((27, 318), mid(3), "arrow", 6)
    t.rail([(14, 288), (39, 288)], 0.9)
    t.post((24, 404), 6, "red")
    # right: the hook
    t.rail([(292, 252), (292, 232), (286, 214), (272, 206), (256, 208), (242, 222), (239, 236)], 2.4, smooth=12)
    t.plastic([(265, 246), (263, 338), (266, 340), (268, 246)], "teal", 0.6)
    t.insert((280, 356), mid(4), "arrow", 6)
    # the slot, at the storm's foot, and the way to it
    t.disc((CX, 386), 11, "wall", 0.6)
    t.disc((CX, 386), 8.6, "slate", 0.05, face="flat", shadow=False)
    for k in range(3):
        t.insert((CX, 402 + 8 * k), mid(k), "tri", 4, -90, ring=1.0, bezel=False)
    bezel(t, 88, 432)
    # the foot
    t.rail([(39, 508), (39, 560), (98, 588)], 2.2, smooth=9)
    t.rail([(265, 508), (265, 560), (206, 588)], 2.2, smooth=9)
    t.sling([(69, 506), (100, 556), (69, 540)], lo(1), "violet", "red")
    t.sling([(235, 506), (204, 556), (235, 540)], lo(1), "violet", "red")
    t.insert((CX - 24, 512), lo(0), "drop", 9)
    t.insert((CX + 24, 512), lo(1), "bolt", 9)
    t.insert((CX, 512), lo(2), "star", 9)
    for k in range(4):
        t.insert((CX - 33 + 22 * k, 540), lo(3 + k), "round", 8, word="%dX" % (k + 2))
    t.insert((CX, 616), lo(7), "round", 5)
    t.flippers = [dict(key="left", piv=(106, 592), len=38, rest=26, up=-28, r0=6.4, r1=4.0, rubber="red", ramp="cream"),
                  dict(key="right", piv=(198, 592), len=38, rest=154, up=208, r0=6.4, r1=4.0, rubber="red", ramp="cream")]
    for key, a, rest, up in (("zl", 150, 52, -8), ("zr", 30, 128, 188)):      # set in the vault's wall at 8 and 4 o'clock
        t.flippers.append(dict(key=key, piv=(CX + 88 * math.cos(math.radians(a)), CY + 88 * math.sin(math.radians(a)) / E.ASPECT), len=30, rest=rest, up=up,
                               r0=4.6, r1=3.2, rubber="red", ramp="cream"))
    for s in (-1, 1):
        x0 = 12 if s < 0 else 292
        q = [(x0, 612), (CX + 26 * s, 632), (CX + 26 * s, 640), (x0, 640)]
        sl = E.bwin(q, 6)
        t.plate(sl, E.sd_poly(E.XM[sl], E.YM[sl], [E.T(p) for p in q]), "slate", 0.45, 1.6, finish="grain", wall=True)
    t.text(48, 628, "SUPERCELL", E.R["cream"][3], centre=True)
    t.text(262, 628, "OS8088", E.R["cream"][3], centre=True)
    t.coil((303.5, 604), (303.5, 636), 5.5, 8)
    t.flush_walls()
    t.display(88, 88, dots1())
    t.display(88, 432, dots2())
    t.compile()

    # two pictures in one circle
    n = 58
    lab, n, sl = twin(n)
    x, y, _ = disc_grid()
    pic = lambda fn, k: shades(lab, n, [fn(f, x, y) for f in range(k)])      # noqa: E731
    outside = pic(storm, NF)
    ms = 2 * t.th["ms"]
    i = t.run("cell", n, outside, ms)
    t.label(sl, (lab >= 0) & (t.cover_w()[sl] < 0.5) & (t.lab[sl] == 0), i + np.maximum(lab, 0))
    loop = t.th["loop"] // 2
    spots = [(5, 40, 30, 0.9), (15, -45, 10, 0.6), (22, -20, -50, 1.0), (24, 10, 20, 0.7), (37, 50, -20, 0.9)]

    def lit_storm(f, x, y):
        v = np.zeros(x.shape, np.float32)
        for s, a, b, g in spots:
            if 0 <= f - s < 5:
                v = np.maximum(v, g * (1.0, 0.5, 0.9, 0.35, 0.15)[f - s] * np.exp(-((x - a) ** 2 + (y - b) ** 2) / 45 ** 2))
        return storm(f, x, y, flash=v) if v.max() > 0 else storm(f, x, y)

    def struck(f, x, y, coats=3):
        for (s, *_), k in zip(spots, (4, 1, 0, 3, 5)):
            if 0 <= f - s < 5:
                return radar(f, x, y, coats, strike=(k, (1.0, 0.5, 0.9, 0.35, 0.15)[f - s]))
        return radar(f, x, y, coats)
    t.layer("lightning", runs={"cell": (pic(lit_storm, loop), ms)})
    inside, inside3 = pic(radar, NG), pic(lambda f, x, y: radar(f, x, y, 3), NG)
    fast = dict(warm=[(0, 0, 0), (150, 60, 60), (240, 130, 90), (255, 210, 130), (255, 250, 220)])
    burst = pic(lambda f, x, y: storm(f, x, y, **fast), NF)

    # weather, last
    t.zone = "top"
    t.rain("rain-top", E.wwin(0, 0, 320, 200), tones=6, n=5, lanes=130, tol=34, seed=2)
    t.zone = "low"
    t.rain("rain-low", E.wwin(0, 424, 320, 640), tones=6, n=5, lanes=130, tol=34, seed=4)
    t.zone = None
    t.rain("rain-mid", E.wwin(0, 200, 320, 424), tones=4, n=4, lanes=130, tol=36, seed=3)
    t.bolt("bolt-a", (72, 346), (24, 398), 0, 5, tol=60)
    t.bolt("bolt-b", (236, 338), (262, 420), 1, 9, tol=60)

    # states
    t.scene("out", "Outside", "A quiet table, and a storm on it.")
    dim = lambda c: tuple(np.array(c) * 0.34 + np.array([0, 5, 12]))           # noqa: E731
    lay = t.layers["lightning"].setdefault("scenes", {})
    for sid, name, note, fr, coats in (("in", "Inside", "The circle is a table of its own. Down is out.", inside, 4), ("in3", "A coat off", "Green is gone.", inside3, 3)):
        t.mood(sid, name, note, dim, runs={"cell": (fr, 80)})
        lay.setdefault(sid, {})["cell"] = (pic(lambda f, x, y, c=coats: struck(f, x, y, c), loop), ms)
    t.mood("collapse", "Collapse", "It falls down the table as wind. Everything is lit.", lambda c: K.lerp(np.array(c) * 1.25, (255, 206, 150), 0.24), runs={"cell": (burst, 50)})
    lay.setdefault("collapse", {})["cell"] = (burst, ms)
    open_ = [[tuple(np.array(a) * (1 - f) + np.array((235, 240, 255)) * f) for a in outside[k % NF]] for k, f in enumerate((0.2, 0.6, 1.0))]
    open_ += [[tuple(np.array((235, 240, 255)) * (1 - f) + np.array(b) * f) for b in inside[k % NG]] for k, f in enumerate((0.2, 0.45, 0.7, 0.9, 1.0))]
    t.event("open", "It opens", {"cell": (open_, 90)}, "The storm's circle turns into the table inside.")
    t.event("word", "V A U L T", {"word": ([[c for k in range(5) for c in ((255, 244, 214), (255, 190, 110))] if f % 2 else t.runs["word"]["frames"][0] for f in range(8)], 90)}, "The last letter.")
    t.view("The lanes", 0), t.view("The storm", 190), t.view("The slot", 300), t.view("The foot", 440)

    shut = ["zl", "zr"]
    t.panel("A quiet table", "A wide, open table with a storm printed on it. The ball rolls over it, and it leans the ball the way it turns.", 190,
            ball=[(140, 388, 0), (118, 320, 0.2), (98, 262, 0.42), (74, 214, 0.65), (66, 200, 0.9), (72, 232, 1.4), (96, 290, 1.9), (120, 370, 2.4)], sec=0.5, hide=shut)
    t.panel("V A U L T", "Five targets over the storm spell VAULT. The last letter opens the slot at its foot.", 150, event="word",
            ball=[(150, 345, 0), (190, 212, 0.35), (206, 260, 0.7), (214, 344, 1.3)], sec=0.45, hide=shut, led=1)
    t.panel("In at the slot", "Shoot the slot, and the storm's circle becomes another table, in the same place.", 200, event="open",
            ball=[(146, 398, 0), (152, 386, 0.12), (152, 386, 2.4)], sec=0.5, hide=shut, led=1)
    t.panel("Down is out", "In here the ball falls outward, to the wall, and is carried round it. The gap at the foot is the way out.", 200, scene="in",
            ball=[(CX + 80 * math.cos(a), CY + 80 * math.sin(a) / 1.2, k * 0.12) for k, a in enumerate(np.linspace(-3.0, 1.2, 18))], sec=1.0, trail=4, led=2)
    t.panel("Kick it in", "The same two keys work two flippers in the wall. Kick the ball at the core and take off its four coats.", 200, scene="in3",
            ball=[(96, 334, 0), (122, 304, 0.10), (108, 280, 0.3), (76, 262, 0.6)], sec=0.09, up=("zl",), led=2)
    t.panel("Both weathers", "Rain sweeps round the storm and pays you to roll with it. Lightning strikes what it lights.", 200, layers=("rain", "lightning"),
            ball=[(66, 380, 0), (76, 330, 0.3), (120, 250, 0.7), (190, 240, 1.1), (232, 300, 1.6), (226, 380, 2.2)], sec=0.62, hide=shut)
    t.ball([(303, 590, 0), (303, 90, 1.0), (240, 20, 1.3), (124, 24, 1.7), (124, 70, 2.1), (70, 120, 2.6), (90, 200, 3.2), (118, 330, 4.0), (128, 560, 5.2), (136, 584, 5.4),
            (152, 386, 5.9), (152, 386, 6.6), (74, 290, 7.4), (152, 222, 8.2), (228, 290, 9.0), (152, 386, 9.8), (150, 580, 11.0), (152, 636, 11.5)])
    idx = t.save(out)
    # the whole table under each weather
    from PIL import Image
    ims = []
    for lay_ in ((), ("rain",), ("lightning",), ("rain", "lightning")):
        t.on = lay_
        ims.append(t.picture(t.with_flippers(idx, (), shut), 0.62, "out", sx=2))
    t.on = ()
    ims += [t.picture(t.with_flippers(idx, (), () if s == "in3" else shut), 0.62, s, sx=2) for s in ("in3", "collapse")]
    o = Image.new("RGB", (sum(m.width + 8 for m in ims) - 8, ims[0].height))
    at = 0
    for m in ims:
        o.paste(m, (at, 0))
        at += m.width + 8
    o.save(os.path.join(out, "vault-whole.png"))
    t.storyboard(idx, os.path.join(out, "vault-story.png"))
    return t, idx


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out"))
