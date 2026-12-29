#!/usr/bin/env python3
"""MOTHERSHIP: SUPERCELL's first design (FLOPPY-FLIPPER-SUPERCELL.md, 3), a PLANNING picture, no asset pipeline.

    python3 docs/plans/floppy-flipper/storm/mothership.py [outdir]     # out/mothership{,-story,-whole}.png and .json

The storm breathes in. A classic fan of a table, its floor one printed picture: the plains at dusk with a road that runs from the
flippers to the horizon, and over the end of the road the storm, five plates and a tower, with the last sun on its left.
HOW IT IS PAINTED. The floor is pixel art laid straight in palette colours at the table's own resolution (Print), so that rain
and lightning can carry the EXACT colours they lie on (weather()): off, not a pixel differs. The hardware is the kit's or drawn as the
kit draws. The storm is painted here (cloud()): a pixel's place round it, and how much sun it has.
Places are (world x, world line).
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stormkit as W  # noqa: E402

X, S, K, E, C, T, TAU = W.X, W.S, W.K, W.E, W.C, W.T, W.TAU
NAME = "mothership"

CX = 152                                                              # the middle of the playfield
HZ = 352                                                              # the horizon
SUN = (84, 344)
L_, R_ = 16, 288                                                      # the outer walls
OL, OR = 46, 258                                                      # the orbits' inner rails

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(20, 12, 40)]),
          ("wall", [(34, 36, 62), (80, 88, 122), (134, 144, 176), (190, 198, 218), (232, 238, 248), (255, 255, 255)]),
          ("dusk", [(28, 24, 66), (46, 38, 94), (74, 52, 120), (112, 66, 138), (160, 82, 142), (208, 102, 126), (244, 138, 100), (255, 186, 96),
                    (255, 228, 154)]),
          ("wheat", [(58, 34, 44), (98, 58, 46), (146, 92, 46), (194, 138, 54), (234, 186, 84)]),
          ("grass", [(24, 38, 58), (34, 62, 68), (58, 96, 72), (112, 140, 76)]),
          ("slate", [(36, 40, 76), (54, 60, 104), (84, 92, 140)]),
          ("red", [(78, 10, 34), (150, 22, 42), (222, 48, 50), (255, 126, 96)]),
          ("teal", [(12, 56, 84), (22, 108, 136), (74, 184, 194), (176, 240, 230)]),
          ("cream", [(150, 126, 116), (208, 186, 156), (250, 234, 200)]),
          ("gold", [(250, 168, 32), (255, 220, 84)])]
TOP = [("sky", [(12, 12, 40), (18, 20, 58), (28, 30, 80), (40, 42, 104)]),
       ("anvil", [(48, 46, 112), (74, 66, 138), (108, 90, 162), (152, 118, 182), (204, 152, 188), (246, 194, 186), (255, 230, 206)]),
       ("sky2", [(56, 74, 150), (96, 128, 200)]),
       ("cap", [(96, 8, 24), (178, 24, 30), (236, 70, 38)])]
LOW = [("wheatl", [(76, 44, 40), (122, 74, 44), (170, 114, 48), (216, 162, 66), (250, 208, 112), (255, 238, 168)]),
       ("apron", [(16, 34, 74), (28, 62, 118), (52, 104, 168)])]


def lines(a):
    return a / E.ASPECT


# ============================================================================ the print: pixel art in exact colours ==
class Print:
    def __init__(self):
        self.X, self.Y = E.XW, lines(E.YW)                            # world pixels, LINES
        self.px = np.zeros((640, 320, 3), np.float32)
        self.B = S.bayer((640, 320)) - 0.5

    def fill(self, m, ramp, v=0.5, dith=0.0, at=None):
        """v: 0..1 up the ramp (number or whole-table array); at: an exact step instead."""
        r = E.R[ramp]
        if at is not None:
            self.px[m] = r[at]
            return self
        v = np.broadcast_to(np.asarray(v, np.float32), m.shape)
        q = np.clip(np.floor(v * (len(r) - 1) + 0.5 + self.B * dith), 0, len(r) - 1).astype(int)
        self.px[m] = r[q][m]
        return self

    def d(self, pts):
        return E.sd_poly(E.XW, E.YW, [E.T(p) for p in pts])

    def poly(self, pts, ramp, v=0.5, dith=0.0, at=None, out=None, line="ink", k=0):
        d = self.d(pts)
        if out:
            self.fill(d < out, line, at=k)
        return self.fill(d < 0, ramp, v, dith, at)

    def ell(self, x, y, a, b=None, ramp="ink", v=0.5, dith=0.0, at=None, out=None):
        d = E.sd_ell(E.XW, E.YW, E.T((x, y)), a, b or a)
        if out:
            self.fill(d < out, "ink", at=0)
        return self.fill(d < 0, ramp, v, dith, at)

    def line(self, pts, ramp, k=0, r=0.55, m=None):
        q = E.sd_pline(E.XW, E.YW, [E.T(p) for p in pts]) < r
        return self.fill(q if m is None else q & m, ramp, at=k)

    def text(self, x, y, s, ramp, k, font=None, sx=1, sy=1, centre=True, out=None):
        m = E.scale_mask(E.text_mask(s, font or E.F3), sx, sy)
        x = int(round(x - (m.shape[1] / 2 if centre else 0)))
        y = int(round(y))
        if out is not None:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    self.px[y + dy:y + dy + m.shape[0], x + dx:x + dx + m.shape[1]][m] = E.R[out[0]][out[1]]
        self.px[y:y + m.shape[0], x:x + m.shape[1]][m] = E.R[ramp][k]


# ==================================================================================================== the sky ==
def paint_sky(P):
    x, y = P.X, P.Y
    sx, sy = SUN
    dx, dy = x - sx, (y - sy) * E.ASPECT
    r, th = np.hypot(dx, dy), np.arctan2(-dy, dx)
    ray = np.sin(th * 15 + 0.7) + 0.5 * np.sin(th * 26 + 2.0)          # the last light comes in shafts
    ray = np.clip(ray * 3, -1, 1)
    up = np.clip((HZ - y) / 350, 0, 1)
    warm = np.exp(-r / 118) * 0.95 + 0.60 * np.exp(-((HZ - y) / 38.0)) - 0.10 * np.clip((x - 150) / 150, -1, 1)
    v = 0.04 + 0.86 * np.clip(warm, 0, 1.05) + 0.17 * (1 - up) + 0.055 * ray * np.clip(1.3 - r / 420, 0.25, 1)
    v += 0.05 * (S.fnoise(E.XW, E.YW * 2.6, 80, 5) - 0.5)
    P.fill(y < HZ + 2, "dusk", v, 0.95)
    t = np.clip((200 - y) / 175 + 0.10 * ray * 0.8, 0, 1)              # the top of it goes to night
    m = (y < 200) & (v < 0.27 + 0 * t) & (y < 168 + 8 * ray)
    P.fill(m, "sky", 1.10 - 1.15 * t, 0.95)
    for k, (px, py) in enumerate([(30, 122), (66, 78), (92, 70), (236, 82), (252, 104), (268, 150), (24, 176), (222, 74), (300, 30), (180, 22), (212, 26),
                                  (244, 24), (270, 38), (122, 74), (36, 96), (276, 78), (30, 148), (302, 120), (298, 90), (304, 160)]):
        P.px[py, px] = E.R["wall"][5 if k % 3 == 0 else 3]
        if k % 5 == 0:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                P.px[py + b, px + a] = E.R["sky2"][0]
    # the sun, half down
    d = np.hypot(dx, dy)
    P.fill((d < 25) & (y < HZ), "dusk", at=7)
    P.fill((d < 21) & (y < HZ), "dusk", at=8)
    P.fill((d < 16.5) & (y < HZ), "cream", at=2)


def paint_anvil(P):
    """Ice blown out flat along the top of the sky, lit from under by a sun that has gone from everything else."""
    x, y = P.X, P.Y
    u = (x - CX) / 150.0
    top = 92 + 3 * np.sin(x * 0.045) + 8 * u ** 2
    foot = 112 + 34 * np.exp(-(u / 0.5) ** 2) + 5 * np.sin(x * 0.09 + 1) - 4 * np.abs(u)
    s = (y - top) / (foot - top)
    fib = S.fnoise(x * 0.22, y * 1.9 - 10 * u * u, 8, 21)
    m = (s > 0) & (s + 0.5 * (fib - 0.5) < 1.0) & (y < 199) & (np.abs(u) + 0.25 * (fib - 0.5) < 1.03)
    v = np.interp(s, [0, 0.10, 0.35, 0.7, 1.0], [0.35, 0.12, 0.26, 0.55, 0.80]) + 0.75 * (fib - 0.5) - 0.24 * np.clip(u, -1, 1)
    P.fill(m, "anvil", v, 0.8)


# ================================================================================================ the ground ==
def paint_ground(P):
    x, y = P.X, P.Y
    g = y >= HZ
    d = np.maximum(y - HZ, 0.5)
    k = (x - CX) / (d + 6)
    left, lo = x < CX, y >= 424
    h = 7 + 0.36 * d                                                  # half the road
    out = np.abs(x - CX) - h                                          # how far off it
    f = np.abs(((k * 2.4 + 0.30) % 1) - 0.5) * 2                      # furrows to the end of the road: 0 on a ridge, 1 between
    row = 0.5 + (0.42 - 0.84 * f) * np.clip(((d + 6) / 2.4 - 4) / 6, 0, 1)
    P.fill(g & left & ~lo, "wheat", row * 0.55 + 0.38, 0.5)
    P.fill(g & left & lo, "wheatl", row * 0.55 + 0.22, 0.5)
    P.fill(g & ~left, "grass", row * 0.8 + 0.10, 0.5)
    for a, b, lr, rr in ((0, 7, ("dusk", 0.36), ("dusk", 0.12)), (7, 15, ("grass", 0.95), ("dusk", 0.12)),
                         (15, 27, ("wheat", 0.98), ("dusk", 0.12)), (27, 44, ("red", 0.05), ("dusk", 0.12))):
        q = g & (d >= a) & (d < b)
        P.fill(q & left, lr[0], lr[1], 0.6)
        P.fill(q & ~left, rr[0], rr[1], 0.6)
        P.fill(g & (np.floor(d) == a), "ink", at=0)
    P.fill(g & (np.floor(d) == 44), "ink", at=0)
    road = g & (out < 0)                                              # with what is left of the light on it
    P.fill(road, "dusk", 0.12 + 0.72 * np.exp(-d / 26.0) + 0.07 * np.clip(-(x - CX) / h, -1, 1), 0.7)
    e = np.maximum(1.0, 0.018 * d)
    P.fill(g & (np.abs(out) < e * 0.8), "ink", at=0)
    P.fill(g & (np.abs(np.abs(x - CX) - h * 0.88) < e * 0.55) & (d > 14), "cream", at=2)


# ==================================================================================================== the storm ==
STOPS = [(16, 12, 44), (40, 38, 88), (74, 66, 128), (128, 94, 152), (214, 128, 132), (255, 196, 134), (255, 240, 200)]
TEX = [0.10, 0.25, 0.62, 0.92, 0.80, 0.45, 0.18, 0.34, 0.66, 0.52, 0.22, 0.05]
# plates: line of the top, line of the lip's foot, half width at the lip, how far its front hangs (lines), where its texture starts
PLATES = [(200, 244, 124, 13, 0.00), (232, 270, 101, 12, 0.35), (258, 295, 79, 11, 0.70), (283, 319, 58, 9, 0.15), (306, 344, 39, 7, 0.50)]


def cloud(t, n=8, nl=6):
    """(first index, {plate: mask}): the storm, laid over the finished floor."""
    sl = E.wwin(10, 100, 294, 356)
    x, y = E.XW[sl], lines(E.YW[sl])
    fx = S.fnoise(E.XW[sl], E.YW[sl], 24, 5) - 0.5
    m = np.zeros(x.shape, bool)
    ph, lv = np.zeros(x.shape, np.float32), np.zeros(x.shape, np.float32)
    ink = np.zeros(x.shape, bool)
    rng = np.random.default_rng(11)
    # the tower: heads of cloud boiling up out of the first plate and going into the anvil
    top, base = 116, 214
    heads = []
    for q in range(150):
        f = rng.uniform(0, 1)
        wide = 54 + 16 * (1 - f) ** 2 + 46 * f ** 2.5
        a = rng.uniform(-1, 1)
        r = rng.uniform(8, 17) * (1 - 0.3 * abs(a)) * (0.85 + 0.3 * f)
        heads.append((f * 1.0 + 0.35 * (1 - abs(a)) + rng.uniform(-0.15, 0.15), CX + wide * a, top + 8 + (base - top) * f, r, wide))
    for _, hx, hy, r, wide in sorted(heads):
        dx, dy = x - hx, (y - hy) * E.ASPECT
        q = np.hypot(dx, dy) + 5 * fx
        on = q < r
        z = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1))
        loc = (-dx * 0.72 - dy * 0.62) / r + 0.35 * z
        u = np.clip((x - CX) / (wide + 14), -1, 1)
        glob = 0.52 - 0.42 * u
        v = 0.55 * glob + 0.40 * (0.5 + 0.55 * loc) - 0.02
        v = np.where(z < 0.33, v - 0.14, v)
        m |= on
        lv = np.where(on, v, lv)
        ph = np.where(on, np.arcsin(u) / TAU * 2.4 + 0.004 * y + 0.12 * loc, ph)
    parts = {}
    for i in range(len(PLATES) - 1, -1, -1):
        ya, yb, wm, hang, p0 = PLATES[i]
        w0 = wm + 5 * fx
        s = np.clip((y - ya) / (yb - ya), 0, 1)
        for _ in range(4):
            w_ = w0 * np.interp(s, [0, 0.45, 0.72, 0.86, 1], [0.80, 0.90, 1.0, 0.985, 0.86])
            u = np.clip((x - CX) / np.maximum(w_, 1), -1, 1)
            sag = hang * (np.sqrt(np.clip(1 - u * u, 0, 1)) - 0.45)
            s = np.clip((y + 2.0 * fx - ya - sag) / (yb - ya - hang), -0.5, 2)
        inside = (s > 0) & (s < 1) & (np.abs(x - CX) < w_)
        th = np.arcsin(u)
        sun = 0.26 + 0.80 * np.clip(np.cos(th + 0.95), 0, 1)
        prof = np.interp(s, [0, 0.14, 0.40, 0.58, 0.70, 0.82, 0.90, 1.0], [0.16, 0.34, 0.50, 0.66, 1.00, 0.92, 0.40, 0.10])
        stria = 0.5 + 0.5 * np.sin(TAU * (s * 3.4 + 0.55 * th / TAU * 4 + 0.6 * S.noise(E.XW[sl], E.YW[sl], 50, 3 + i)))
        v = np.clip((prof + 0.22 * (stria - 0.5) * (1 - s * 0.6)) * sun, 0, 1)
        shade = (s >= 1) & (s < 1.45) & (np.abs(x - CX) < w_ * 0.97) & m
        lv = np.where(shade, lv * (0.30 + 0.70 * (s - 1) / 0.45), lv)
        ink = np.where(inside, False, ink)
        ink |= (s >= 0.985) & (s < 1.04) & (np.abs(x - CX) < w_ + 0.5) & m
        ph = np.where(inside, th / TAU * 2.6 + p0 + 0.55 * s + 0.25 * fx, ph)
        lv = np.where(inside, v, lv)
        m |= inside
        parts[i] = inside
    fr = storm_frames(STOPS, n, nl)
    i0 = t.run("cell", n * nl, fr, 110)
    b = S.bayer(x.shape, sl) - 0.5
    b2 = S.bayer((x.shape[0], x.shape[1] + 2), sl)[:, 2:] - 0.5
    p = np.floor(ph * n + b2 * 0.6).astype(int) % n
    q = np.clip(np.floor(lv * (nl - 1) + 0.5 + b * 0.62), 0, nl - 1).astype(int)
    ok = m & (t.cover_w()[sl] < 0.5) & (t.lab[sl] == 0)
    t.label(sl, ok & ~ink, i0 + p * nl + q)
    t.stamp(sl[1].start, sl[0].start, ok & ink, E.R["ink"][0])
    return i0, m, parts, sl


def storm_frames(stops, n=8, nl=6, frames=8, amp=0.30, glow=None):
    out = []
    for f in range(frames):
        row = []
        for p in range(n):
            q = ((p - f) % n) / n * len(TEX)
            a = int(q)
            v = TEX[a] + (TEX[(a + 1) % len(TEX)] - TEX[a]) * (q - a)
            for j in range(nl):
                lev = j / (nl - 1)
                c = K.grad(stops, np.clip(0.03 + 0.86 * lev + (v - 0.45) * amp * (0.45 + 0.75 * lev), 0, 1))
                if glow:
                    g = glow(f, p / n, lev)
                    c = K.lerp(c, (226, 230, 255), g * (0.35 + 0.65 * lev))
                row.append(tuple(c))
        out.append(row)
    return out


# ================================================================================================= the hardware ==
FIELD = [(312, 640), (312, 66), (309, 44), (300, 27), (284, 14), (262, 8), (148, 8), (148, 64), (64, 64), (40, 72), (23, 88), (16, 108), (16, 640)]
BUMP = [(152, 96), (102, 126), (202, 126)]


def frame(P):
    """Everything outside the playfield: lacquered wood, as the sides of the box are."""
    d = P.d(FIELD)
    g = S.fnoise(E.XW * 3.0, E.YW * 0.10, 6, 4) * 0.6 + 0.4 * S.noise(E.XW * 6, E.YW * 0.25, 7, 8)
    P.fill(d > 0, "wheat", 0.02 + 0.62 * g, 0.5)


def mono(t, name, hues, pattern, ms=120, off=0.24, zone=None):
    """Lamps of ONE colour each: index of the k-th."""
    t.zone, n = zone, len(hues)
    i = t.run(name, n, [[tuple(K.lerp([v * off for v in hues[k]], hues[k], p[k])) for k in range(n)] for p in pattern], ms, "lamp")
    t.zone = None
    return lambda k: i + k % n


def lens(t, mask, sl, index):
    """A lens of one colour in a dark ring."""
    up = np.zeros(mask.shape, bool)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        up |= np.roll(np.roll(mask, a, 1), b, 0)
    t.stamp(sl[1].start, sl[0].start, up & ~mask, E.R["ink"][0])
    t.label(sl, mask, index)


def chevron(t, c, r, index):
    sl = E.bwin([c], r + 4, "w")
    x, y = E.XW[sl] - c[0], E.YW[sl] - c[1] * E.ASPECT
    lens(t, np.maximum(np.abs(y + r * 0.42 - np.abs(x) * 0.62) - r * 0.30, np.abs(x) - r) < 0, sl, index)


def bank(t, x, y0, n, step, idx, word):
    """Drop targets that face left, one over another."""
    sl = E.mwin(x - 12, y0 - 6, x + 12, y0 + n * step + 6)
    d = E.sd_box(E.XM[sl], E.YM[sl], x - 5, (y0 - 1) * 1.2, x + 6, (y0 + n * step) * 1.2)
    t.plate(sl, d, "wall", 0.2, 1.5, wall=True)
    for k in range(n):
        y = y0 + k * step
        ws = (slice(int(y), int(y + step - 1.6)), slice(int(x - 5), int(x + 4)))
        t.lab[ws] = idx(k)
        m = E.text_mask(word[k], E.F5)
        yy, xx = ws[0].start + (ws[0].stop - ws[0].start - 7) // 2, ws[1].start + 2
        t.lab[yy:yy + 7, xx:xx + 5][m] = 0
        t.stamp(xx, yy, m, E.R["ink"][0])


def hardware(t):
    t.rail([(312, 646), (312, 60), (292, 16), (250, 8), (148, 8), (148, 64), (60, 64), (16, 96), (16, 646)], 2.4, smooth=40)
    t.rail([(R_, 646), (R_, 96)], 2.2)
    for x in (OL, OR):
        t.rail([(x, 146), (x, 336)], 2.0)
    for k in range(1, 5):                                             # C A P E
        t.rail([(150 + 31.5 * k, 38), (150 + 31.5 * k, 60)], 3.0)
    t.zone = "top"
    cape = t.lampset("cape", [(255, 196, 60)] * 4, pattern=[[1, 0, 0, 1], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1]], ms=420)
    for k, ch in enumerate("CAPE"):
        t.insert((166 + 31.5 * k, 50), cape(k), "round", 7.2, word=ch, font=E.F5)
    caps = t.lampset("caps", [(255, 84, 40)] * 3, pattern=[[1, .2, .2], [.2, 1, .2], [.2, .2, 1], [.2, 1, .2]], ms=150)
    for k, c in enumerate(BUMP):
        t.bumper(c, caps(k), 16)
    t.zone = None
    for q in ([(49, 148), (68, 154), (49, 202)], [(255, 148), (236, 154), (255, 202)]):      # plastics at the heads of the orbits' rails
        t.plastic(q, "teal", 0.45, round_=1.5)
        t.rubber(q, 1.5)
        for p in q:
            t.post(p, 3.2)
    o = mono(t, "orbit", [(120, 230, 255)] * 4, [[1, .5, .2, 0], [0, 1, .5, .2], [.2, 0, 1, .5], [.5, .2, 0, 1]], 110, zone="top")
    for x in (31, 273):
        for k in range(4):
            chevron(t, (x, 172 - 15 * k), 8, o(k))
    wind = mono(t, "wind", [(120, 255, 140), (190, 250, 90), (255, 226, 70), (255, 150, 50), (255, 80, 70)], [[1, 1, 1, 0, 0]], 1000)
    shear = mono(t, "shear", [(255, 214, 90)] * 5, [[1, 1, 0, 1, 1]], 1000)
    flow = mono(t, "flow", [(255, 170, 60)] * 3, [[1, .1, .3], [.3, 1, .1], [.1, .3, 1]], 130)
    sl = E.mwin(50, 244, 92, 330)                                     # the vari-target: a slot, a lever, five places
    d = E.sd_seg(E.XM[sl], E.YM[sl], E.T((66, 254)), E.T((66, 312))) - 2.6
    t.paint(sl, E.aa(d - 1.2), E.R["wall"][3])
    t.paint(sl, E.aa(d), (0, 0, 0.02))
    ws = E.wwin(48, 240, 64, 330)
    for k in range(5):
        lens(t, np.hypot(E.XW[ws] - 56, E.YW[ws] - (306 - 12.5 * k) * E.ASPECT) < 3.7, ws, wind(k))
    sl = E.mwin(46, 300, 90, 326)
    t.plate(sl, E.sd_box(E.XM[sl], E.YM[sl], 54, 311 * 1.2, 78, 317 * 1.2) - 1, "red", 0.7, 1.5, wall=True)
    bank(t, 250.5, 252, 5, 15.6, shear, "SHEAR")
    sl = E.mwin(CX - 34, 350, CX + 34, 386)                           # the inflow
    d = E.sd_ell(E.XM[sl], E.YM[sl], E.T((CX, 367)), 20, 12)
    t.paint(sl, E.aa(d - 3.6), (0, 0, 0.02))
    t.paint(sl, E.aa(d - 2.8), C.shade(d - 2.8, 1.6, "wall", 0.8))
    t.paint(sl, E.aa(d), (0, 0, 0.02))
    for k in range(3):
        chevron(t, (CX, 414 - 13 * k), 13 - 2.2 * k, flow(k))
    t.rail([(R_, 374), (266, 402)], 2.2)
    foot(t)


def foot(t):
    y, pivy, pl, pr = 510, 592, 104, 200
    t.rail([(45, y - 4), (45, 560), (pl - 9, pivy - 6)], 2.2, smooth=9)
    t.rail([(259, y - 4), (259, 560), (pr + 9, pivy - 6)], 2.2, smooth=9)
    t.zone = "low"
    sl = t.lampset("sling", [(255, 210, 70)], pattern=[[1], [.3]], ms=500)
    hail = t.lampset("hail", [(150, 225, 255)] * 4, pattern=[[1, 0, 1, 0]])
    t.sling([(75, y), (pl - 3, pivy - 38), (75, pivy - 50)], sl(0), "teal")
    t.sling([(229, y), (pr + 3, pivy - 38), (229, pivy - 50)], sl(0), "teal")
    for k, (x, ch) in enumerate(zip((31, 60, 244, 273), "HAIL")):
        t.insert((x, 530), hail(k), "round", 7, word=ch, font=E.F5)
    t.zone = None
    for q in ([(14, 590), (47, 590), (120, 627), (120, 644), (14, 644)], [(290, 590), (257, 590), (184, 627), (184, 644), (290, 644)]):
        w = E.bwin(q, 6)
        t.plate(w, E.sd_poly(E.XM[w], E.YM[w], [E.T(p) for p in q]), "apron", 0.5, 1.8, wall=True)
    t.coil((300, 604), (300, 636), 5.5, 8)
    f = dict(len=38, r0=6.4, r1=4.0, rubber="red", ramp="cream")
    t.flippers = [dict(f, key="left", piv=(pl, pivy), rest=26, up=-28), dict(f, key="right", piv=(pr, pivy), rest=154, up=208),
                  dict(f, key="right", piv=(260, 410), rest=152, up=212, len=32, r0=5.6, r1=3.6)]


# ================================================================================================== the weather ==
def exact(t, sl, n):
    """The n colours that the finished floor in a window has most of, that floor made exactly them, and where they are."""
    ix = t.index()[sl]
    cols, cnt = np.unique(ix[(t.lab[sl] == 0) & (t.cover_w()[sl] < 0.5)], return_counts=True)
    cols = cols[np.argsort(-cnt)][:n]
    pal, want = t.palettes(0)[1 if sl[0].start >= 424 else 0], np.isin(ix, cols)
    m = tuple(slice(q.start * 2, q.stop * 2) for q in sl)
    t.rgb[m] = np.where(E.up(want)[..., None], pal[E.up(ix)] / 255.0, t.rgb[m])
    return [tuple(float(v) for v in pal[c]) for c in cols], want


def weather(t, name, zone, y0, y1, tones, lanes, n=5, seed=2):
    """The kit's rain, on the exact colours the finished floor has there: off, not a pixel differs."""
    sl = E.wwin(17, y0, 311, y1)
    top, want = exact(t, sl, tones)
    t.zone = zone
    t.rain(name, sl, want, top, n, lanes, tol=2, seed=seed, layer="rain")
    t.zone = None


def displays():
    a, b, c = K.dots(), K.dots(), K.dots()
    K.dot_text(a, 32, 4, "SUPERCELL", font=E.F5, centre=True)
    K.dot_text(a, 32, 15, "IT BREATHES IN", 9, centre=True)
    K.dot_text(b, 32, 3, "HAIL 5", font=E.F5, centre=True)
    K.dot_text(b, 32, 15, "SPEND IT FAST", 9, centre=True)
    K.dot_text(c, 32, 3, "1,250,000", font=E.F5, centre=True)
    K.dot_text(c, 32, 15, "BALL 1  WIND 3", 9, centre=True)
    return a, b, c


def build(out):
    t = W.Storm(NAME, COMMON, TOP, LOW)
    t.title = "SUPERCELL: MOTHERSHIP"
    P = Print()
    paint_sky(P)
    paint_anvil(P)
    paint_ground(P)
    frame(P)
    t.rgb[:] = np.repeat(np.repeat(P.px, 2, 0), 2, 1)
    t.thunder(strokes=((10, 0), (44, 0), (74, 0)))
    hardware(t)
    t.flush_walls()
    t.compile()
    a, b, c = displays()
    for x, y, d in ((8, 8, [a, b]), (88, 432, [c, b])):
        sl = E.mwin(x - 8, y - 8, x + 136, y + 56)
        t.plate(sl, E.sd_box(E.XM[sl], E.YM[sl], x - 3, (y - 3) * 1.2, x + 131, (y + 51) * 1.2) - 1.5, "wall", 0.5, 2)
        t.display(x, y, d)
    cloud(t)
    glow, loop = t.inner_light(8)
    t.layer("lightning", runs={"cell": (storm_frames(STOPS, frames=loop, glow=glow), 80)})
    t.remade["cell"] = lambda f, q: ((storm_frames(q or [f(v) for v in STOPS]), 110), "lightning",
                                     (storm_frames(q or [f(v) for v in STOPS], frames=loop, glow=glow), 80))
    sl = E.wwin(186, 320, 254, 397)                                    # one bolt with four tones of floor, not two with two: they showed when off
    t.bolt("bolt0", (194, 326), (228, 394), 0, 5, tones=exact(t, sl, 4)[0], tol=2, sl=sl)
    weather(t, "rain-top", "top", 0, 200, 6, 110, seed=3)
    weather(t, "rain-mid", None, 200, 424, 4, 110, seed=4)
    weather(t, "rain-low", "low", 424, 640, 6, 110, seed=5)
    t.scene("dusk", "Dusk", "As it is")
    t.mood("green", "Green sky", "Hail is near", lambda q: K.lerp(q, (40, 130, 92), 0.42),
           [(6, 18, 24), (18, 44, 50), (38, 78, 76), (76, 118, 100), (132, 164, 118), (190, 208, 150), (236, 240, 190)])
    t.mood("night", "Night", "", lambda q: K.lerp([v * 0.42 for v in q], (14, 24, 78), 0.35),
           [(4, 5, 18), (12, 15, 40), (24, 30, 66), (46, 56, 98), (78, 90, 134), (120, 132, 170), (176, 186, 212)])
    t.mood("clear", "All clear", "", lambda q: K.lerp([min(255, v * 1.15) for v in q], (140, 196, 240), 0.35),
           [(84, 104, 150), (116, 138, 180), (152, 172, 206), (186, 202, 226), (214, 224, 240), (238, 242, 250), (255, 255, 255)])
    panels(t)
    return t


def panels(t):
    t.panel("It breathes in", "Shoot up the road. A ball that rolls in under the lowest plate is taken up into the storm.", 240,
            ball=[(150, 424, 0), (152, 368, 0.4)], sec=0.2)
    t.panel("Round and up", "It goes round the outside, a turn a plate. How high depends on how strong you have made the storm.", 150,
            ball=[(96, 318, 0), (150, 326, 0.3), (212, 300, 0.6)], sec=0.45, trail=3)
    t.panel("Out of the anvil", "A strong storm throws it out of the top into the bumpers, and they make the storm stronger.", 0,
            ball=[(152, 140, 0), (128, 104, 0.25), (180, 74, 0.6)], sec=0.4, trail=2)
    t.panel("Hail", "Each turn puts a coat of ice on the ball. It is worth more white, and every flipper hit knocks a coat off.", 424, led=1,
            ball=[(80, 436, 0), (112, 560, 0.7)], sec=0.5, layers=("rain",), scene="green")
    t.panel("Shear", "Five targets bring the lightning. A trip while a plate is lit from inside pays double.", 200, sec=0.63, layers=("lightning",),
            ball=[(180, 400, 0), (238, 290, 0.9)])
    t.panel("Mothership", "All five plates, rain and lightning together: the storm keeps the ball, and gives them all back at once.", 190, sec=0.63,
            layers=("rain", "lightning"), scene="night", ball=[(100, 322, 0), (152, 330, 0.8)])
    for name, top in (("Lanes", 0), ("Storm", 150), ("Inflow", 240), ("Flippers", 440)):
        t.view(name, top)
    t.ball([(300, 600, 0), (300, 60, 0.9), (180, 24, 1.3), (152, 74, 1.8), (120, 104, 2.2), (72, 250, 3.2), (100, 420, 4.2), (112, 580, 5.0),
            (152, 368, 5.6), (96, 322, 6.0), (152, 332, 6.3), (212, 300, 6.7), (92, 276, 7.2), (152, 284, 7.5), (226, 250, 7.9), (152, 140, 8.8),
            (190, 100, 9.2), (240, 220, 10.2), (190, 470, 11.6), (180, 584, 12.4)])


def whole(t, idx, path):
    """The table four ways: no weather, rain, lightning at a stroke, both."""
    from PIL import Image
    ims = []
    for lay in ((), ("rain",), ("lightning",), ("rain", "lightning")):
        t.on = lay
        ims.append(t.picture(t.with_flippers(idx), 0.63, sx=2))
    t.on = ()
    o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, ims[0].height))
    for k, i in enumerate(ims):
        o.paste(i, (k * (i.width + 8), 0))
    o.save(path)




if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t = build(out)
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, NAME + "-story.png"))
    whole(t, idx, os.path.join(out, NAME + "-whole.png"))
