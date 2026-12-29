#!/usr/bin/env python3
"""TOUCHDOWN, one of the six SUPERCELL tables (a PLANNING file, no asset pipeline): the Great Plains at sunset, printed on a playfield, and
a funnel that walks.

    python3 touchdown.py [DIR]          out/touchdown.json, .png, -story.png, -whole.png

THE FUNNEL is one patch of field, numbered by hand and by clustering: every pixel's history over (nothing, two stages of pointing, five places) x
(how far it has turned) is worked out, and pixels are grouped by history, each tone of the field by itself, so that with no funnel the field is
exactly the printed field. 40 odd colours are all of it: five places, turning, the walk, the wrapping in rain.
THE STORM keeps to lines 0-199, so its 50 colours are the "top" zone's and cost the middle nothing.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import stormkit as W  # noqa: E402

X, S, K, E, C, T, TAU = W.X, W.S, W.K, W.E, W.C, W.T, W.TAU
HERE = os.path.dirname(os.path.abspath(__file__))

COMMON = [("black", [(0, 0, 0)]),
          ("wall", [(28, 28, 44), (74, 80, 104), (126, 136, 160), (184, 194, 210), (230, 238, 246), (255, 255, 255)]),
          ("wheat", [(56, 28, 22), (104, 56, 26), (152, 92, 32), (202, 138, 44), (234, 178, 70), (250, 214, 120), (255, 242, 188)]),
          ("red", [(70, 12, 26), (136, 24, 34), (204, 44, 40), (250, 108, 76)]),
          ("cream", [(150, 126, 106), (214, 190, 154), (250, 236, 204)]),
          ("green", [(12, 34, 38), (20, 62, 54), (44, 98, 62), (96, 142, 70), (164, 190, 96)]),
          ("teal", [(10, 50, 74), (22, 98, 122), (60, 162, 172), (150, 226, 216)]),
          ("violet", [(24, 16, 44), (46, 32, 78), (84, 58, 118), (134, 94, 152), (190, 146, 186)]),
          ("amber", [(120, 50, 20), (214, 96, 28), (255, 156, 44), (255, 214, 96)]),
          ("wood", [(38, 20, 20), (74, 40, 30), (118, 68, 44), (166, 106, 68)]),
          ("slate", [(44, 52, 78), (88, 98, 128)]),
          ("pink", [(176, 92, 96), (244, 166, 152)])]
TOP = [("sky", [(30, 22, 66), (56, 36, 96), (96, 52, 118), (146, 72, 122), (196, 92, 108), (232, 122, 88), (248, 158, 84), (255, 192, 104), (255, 224, 146)])]
LOW = [("dusk", [(10, 22, 40), (14, 36, 52), (20, 54, 64), (32, 76, 74), (56, 104, 80)]),
       ("stone", [(54, 50, 66), (92, 86, 102), (138, 130, 140), (190, 180, 178)]),
       ("glow", [(86, 50, 42), (148, 88, 48), (212, 146, 72), (252, 208, 128)])]
STORM = [(18, 14, 42), (44, 34, 80), (84, 66, 118), (142, 104, 142), (226, 146, 124), (255, 214, 160)]

HORIZON = 190
ROOT = (154, 170)                                                     # where the funnel hangs from
FEET = [80, 117, 154, 191, 228]
GROUND = 380
A_, B_, INK, STRIP = (234, 178, 70), (202, 138, 44), (104, 56, 26), (255, 192, 104)


def rgb(c):
    return np.array(c, np.float32) / 255


class Table(W.Storm):
    # -- flat, inked shapes: the printer's hand ---------------------------------------------------------------------------
    def box(self, x0, y0, x1, y1, c, a=1.0, cover=False):
        sl = E.mwin(x0, y0, x1, y1)
        self.paint(sl, np.full(E.XM[sl].shape, a, np.float32), np.asarray(c, np.float32), cover=cover)

    def shape(self, pts, c, ink=None, w=0.9, a=1.0, cover=False, smooth=0):
        """A flat polygon with an ink line round it. pts (x, line)."""
        p = [E.T(q) for q in pts]
        if smooth:
            p = E.fillet(p + [p[0]], smooth)[0]
        sl = E.bwin(pts, 4)
        d = E.sd_poly(E.XM[sl], E.YM[sl], p)
        if ink is not None:
            self.paint(sl, E.aa(d - w) * a, ink, cover=cover)
        self.paint(sl, E.aa(d) * a, c, cover=cover)

    def line(self, pts, c, w=0.7, a=1.0, cover=False):
        p = [E.T(q) for q in pts]
        sl = E.bwin(pts, w + 3)
        self.paint(sl, E.aa(E.sd_pline(E.XM[sl], E.YM[sl], p) - w) * a, c, cover=cover)

    def oval(self, c, rx, ry, col, ink=None, w=0.9, a=1.0, cover=False):
        """rx, ry in true units."""
        sl = E.bwin([c], max(rx, ry) + 4)
        d = E.sd_ell(E.XM[sl], E.YM[sl], E.T(c), rx, ry)
        if ink is not None:
            self.paint(sl, E.aa(d - w) * a, ink, cover=cover)
        self.paint(sl, E.aa(d) * a, col, cover=cover)


# ------------------------------------------------------------------------------------------------------ the printed picture --
def sky(t):
    """Bands of light round a low sun: a poster's sunset."""
    sl = E.mwin(0, 0, 320, HORIZON + 2)
    XX, YY = E.XM[sl], E.YM[sl]
    sx, sy = 62, 168 * 1.2
    q = np.hypot((XX - sx) * 0.62, (YY - sy) * 1.12)
    v = 1.0 - q / 190 + 0.10 * np.exp(-((YY - HORIZON * 1.2) / 26) ** 2)
    v += 0.05 * (S.fnoise(XX * 0.35, YY * 1.6, 26, 4) - 0.5)
    k = np.clip(np.floor(np.clip(v, 0, 0.999) * 9), 0, 8).astype(int)
    t.rgb[sl] = E.R["sky"][k]


HILLS = [(248, 6, 0.013, 0.6, (150, 178), 0.16), (322, 9, 0.011, 2.4, (190, 230), 0.14), (640, 0, 0.01, 0, (112, 262), 0.13)]


def crest(k, x):
    y, a, f, p, _, _ = HILLS[k]
    return y + a * np.sin(x * f * TAU / 2 + p)


def field_tones(XX, YY):
    """0 light row, 1 dark row, 2 ink, for true-unit grids: rolling wheat, a hill before a hill, each with rows of its own."""
    L = YY / 1.2
    tone = np.zeros(XX.shape, np.uint8)
    top = np.full(XX.shape, HORIZON, np.float32)
    for k, (y, a, f, p, v, step) in enumerate(HILLS):
        foot = crest(k, XX)
        m = (L >= top) & (L < foot)
        dy = np.maximum((L - v[1]) * 1.2, 4)
        q = (XX - v[0] + 10 * np.sin(L * 0.021 + k * 2)) / dy / step
        u = q - np.floor(q)
        wid = dy * step                                               # a pair of rows, in px
        tn = np.where(u < 0.5, 0, 1)
        ln = np.minimum(np.abs(u - 0.5), np.minimum(u, 1 - u)) * wid
        tn = np.where((ln < 0.45) & (wid > 9), 2, tn)
        tone = np.where(m, tn, tone)
        if k:
            c = L - top
            tone = np.where(m & (c < 1.0), 2, tone)
        top = foot
    return tone


def field(t):
    sl = E.mwin(0, HORIZON, 320, 470)
    tn = field_tones(E.XM[sl], E.YM[sl])
    t.rgb[sl] = np.array([A_, B_, INK], np.float32)[tn] / 255


# ------------------------------------------------------------------------------------------------------------ the funnel --
TURN = 4
FUN = [(16, 10, 30), (40, 28, 58), (82, 60, 90), (150, 104, 110), (240, 176, 134)]


def funnel_at(XX, YY, state, ph):
    """(rgb, alpha) of the funnel. state: ("point", how far down 0..1) or ("ground", foot x). ph 0..1: its turning."""
    kind, val = state
    L = YY / 1.2
    H_ = GROUND - ROOT[1]
    s = (L - ROOT[1]) / H_
    if kind == "point":
        end, xf = val, ROOT[0] + 10
    else:
        end, xf = 1.0, val
    q = np.clip(s / end, 0, 1.3)
    far = (xf - ROOT[0]) / 74
    cx = ROOT[0] + (xf - ROOT[0]) * np.clip(s, 0, 1.05) ** 1.35 + (7 * np.sin(s * 5.2 + 0.6 * far) - 7 * math.sin(0.6 * far) * (1 - s)) * np.clip(s * 1.5, 0, 1)
    if kind == "point":
        w = 30 * np.clip(1 - q, 0, 1) ** 1.05 * (0.82 + 0.18 * (1 - q))
    else:
        w = 7.0 + 25 * np.clip(1 - s, 0, 1) ** 2.1
    w = w * (1 + 0.05 * np.sin(s * 40))
    u = (XX - cx) / np.maximum(w, 0.4)
    m = (np.abs(u) < 1) & (s >= -0.02) & (q <= 1.0)
    uc = np.clip(u, -1, 1)
    th = np.arcsin(uc)
    lit = 0.40 - 0.42 * uc - 0.35 * uc ** 2 + 0.30 * (uc < -0.55)
    f = (s * H_ * 1.2) / (13 + 12 * np.clip(1 - s, 0, 1)) + th / TAU * 1.7 - ph          # bands that wind down it
    band = 0.5 + 0.5 * np.cos(TAU * f)
    v = np.clip(lit * (0.55 + 0.75 * band) + 0.02, 0, 1)
    col = np.array([K.grad(FUN, z / 63) for z in range(64)], np.float32)[(v * 63).astype(int)] / 255
    a = m.astype(np.float32)
    edge = m & (np.abs(u) * w > w - 1.0)
    col = np.where((edge & (u > 0))[..., None], rgb(FUN[0]), col)
    if kind == "ground":                                              # what it has picked up
        dx, dy = XX - xf, YY - (GROUND - 3) * 1.2
        n = S.fnoise(XX, YY, 11, 9) - 0.5
        an = np.arctan2(dy, dx)
        r = np.hypot(dx / 25, dy / np.where(dy < 0, 16, 9)) + 0.30 * n
        d = r < 0.92
        g = 0.5 + 0.5 * np.cos(TAU * (dx / 21 + dy / 30 + 1.2 * n - ph))
        v2 = np.clip(0.30 + 0.38 * g - dx / 80 - dy / 50, 0, 1)
        dust = np.array([K.grad([(44, 26, 32), (98, 62, 46), (168, 114, 70), (238, 196, 128)], z / 63) for z in range(64)], np.float32)[(v2 * 63).astype(int)] / 255
        front = d & (dy > -9 + 8 * n) | d & ~m
        col = np.where(front[..., None], dust, col)
        a = np.maximum(a, d)
    return col, a


STATES = [None] + [("point", 0.24), ("point", 0.62)] + [("ground", x) for x in FEET]


def funnel(t, n=44, share=(0.46, 0.38, 0.16)):
    sl = E.wwin(40, ROOT[1], 270, GROUND + 14)
    ms = (slice(sl[0].start * 2, sl[0].stop * 2), slice(sl[1].start * 2, sl[1].stop * 2))
    XX, YY = E.XM[ms], E.YM[ms]
    h, w = E.XW[sl].shape
    red = lambda a: a.reshape((h, 2, w, 2) + a.shape[2:]).mean((1, 3))                      # noqa: E731
    base = red(t.rgb[ms])
    hist = [base]
    for st in STATES[1:]:
        for k in range(TURN):
            col, a = funnel_at(XX, YY, st, k / TURN)
            # crisp: a pixel is the funnel's or it is not
            aw = red(a)
            c = red(col * a[..., None]) / np.maximum(aw, 1e-3)[..., None]
            hist.append(np.where((aw > 0.5)[..., None], c, base))
    H = np.stack(hist, 2)                                             # h, w, frames, rgb
    free = (t.lab[sl] == 0) & (t.cover_w()[sl] < 0.5)
    mv = free & ((np.abs(H - H[:, :, :1]).max((2, 3))) > 0.04)
    pal = np.array([A_, B_, INK, STRIP], np.float32) / 255
    tone = ((base[:, :, None] - pal[None, None]) ** 2).sum(-1).argmin(-1)
    counts = [int((mv & (tone == k)).sum()) for k in range(4)]
    print("  funnel patch: %d px; tones %s" % (mv.sum(), counts))
    ns = [18, 15, 6, 5]
    t.zone = None
    allc, lab = [], np.full((h, w), -1)
    for k in range(4):
        m = mv & (tone == k)
        if not m.any():
            continue
        P = H[m].copy()
        P[:, 0] = pal[k]
        a, cen = T.crisp(P, ns[k])
        cen[:, 0] = pal[k]
        lab[m] = sum(len(c) for c in allc) + a
        allc.append(cen)
    cen = np.concatenate(allc) * 255                                  # colours, frames, rgb
    t.fun = cen
    N = len(cen)
    at = lambda st, k: [tuple(c) for c in cen[:, 0 if st == 0 else 1 + (st - 1) * TURN + k % TURN]]     # noqa: E731
    t.fun_at = at
    seq = []
    for st, turns in ((0, 2), (1, 4), (2, 4), (5, 5), (6, 5), (7, 5), (6, 3), (5, 3), (4, 5), (3, 5), (4, 3), (5, 3), (2, 2), (1, 2)):
        for q in range(turns * TURN):
            seq.append(at(st, q))
    i = t.run("funnel", N, seq, 85)
    t.label(sl, lab >= 0, i + np.maximum(lab, 0))
    t.floors.append("funnel")
    print("  funnel: %d colours, %d frames" % (N, len(seq)))


def funnel_frames(t, f=lambda c: c, wrap=0.0):
    """The walk in another light; wrap: how far the rain hides it (0..1)."""
    none = t.fun[:, 0]
    out = []
    for fr in t.runs["funnel"]["frames"]:
        out.append([tuple(f(tuple(K.lerp(c, none[k], wrap)))) for k, c in enumerate(fr)])
    return out


def holding(t, st, n, f=lambda c: c, wrap=0.0):
    none = t.fun[:, 0]
    return [[tuple(f(tuple(K.lerp(c, none[k], wrap)))) for k, c in enumerate(t.fun_at(st, q))] for q in range(n)]


# ---------------------------------------------------------------------------------------------------------- the hardware --
SIDE = [("barn", 0, 228), ("church", 0, 282), ("silo", 0, 336), ("school", 1, 228), ("diner", 1, 282), ("gas", 1, 336)]
HUES = [(255, 214, 96), (255, 255, 255)]


def building(t, name, right, y, win, target):
    """A printed plastic on the wall, 34 x 46, and the drop target before it. win, target: lamp indices."""
    x = 251 if right else 18
    cx = x + 17
    ink, R_ = E.R["black"][0], E.R
    body, roof = {"barn": (R_["red"][2], R_["slate"][0]), "church": (R_["cream"][2], R_["slate"][1]), "silo": (R_["wall"][3], R_["red"][1]),
                  "school": (R_["red"][1], R_["cream"][1]), "diner": (R_["teal"][2], R_["cream"][2]), "gas": (R_["cream"][1], R_["teal"][1])}[name]
    t.shape([(x, y), (x + 34, y), (x + 34, y + 48), (x, y + 48)], R_["green"][1], ink, cover=True)
    t.shape([(x + 1, y + 38), (x + 33, y + 38), (x + 33, y + 47), (x + 1, y + 47)], R_["green"][2], cover=True)
    top = {"barn": [(x + 3, y + 22), (x + 7, y + 11), (cx, y + 5), (x + 27, y + 11), (x + 31, y + 22)], "church": [(x + 4, y + 24), (cx, y + 13), (x + 30, y + 24)],
           "silo": [(x + 14, y + 25), (x + 24, y + 17), (x + 32, y + 25)], "school": [(x + 2, y + 22), (x + 8, y + 14), (x + 26, y + 14), (x + 32, y + 22)],
           "diner": [(x + 2, y + 24), (x + 2, y + 20), (x + 32, y + 20), (x + 32, y + 24)], "gas": [(x + 1, y + 20), (x + 1, y + 15), (x + 33, y + 15), (x + 33, y + 20)]}[name]
    left = x + (15 if name == "silo" else 4)
    t.shape([(left, y + 20), (x + 30, y + 20), (x + 30, y + 42), (left, y + 42)], body, ink, cover=True)
    t.shape(top, roof, ink, cover=True)
    if name == "church":
        t.shape([(cx - 3, y + 16), (cx, y + 3), (cx + 3, y + 16)], roof, ink, cover=True)
    if name == "silo":
        t.shape([(x + 3, y + 42), (x + 3, y + 12), (x + 8, y + 7), (x + 13, y + 12), (x + 13, y + 42)], body, ink, cover=True)
        t.shape([(x + 3, y + 12), (x + 8, y + 7), (x + 13, y + 12)], roof, ink, cover=True)
    if name == "school":
        t.shape([(cx - 4, y + 15), (cx - 4, y + 7), (cx, y + 4), (cx + 4, y + 7), (cx + 4, y + 15)], R_["cream"][2], ink, cover=True)
    t.box(cx - 2, y + 33, cx + 3, y + 42, R_["wood"][0], cover=True)
    for wx in (left + 3, x + 24):
        t.box(wx - 1, y + 26, wx + 5, y + 34, ink, cover=True)
        sl = E.wwin(wx, y + 27, wx + 4, y + 33)
        t.label(sl, np.ones(E.XW[sl].shape, bool), win)
    tx = 246 if right else 57
    t.drops((tx, y + 10), (tx, y + 40), 1, lambda k: target, depth=4.4)
    for q in (y + 6, y + 44):
        t.post((tx, q), 2.8)


def hardware(t):
    ink = E.R["black"][0]
    for x0, x1 in ((0, 14), (308, 320)):                              # the cabinet's painted sides
        t.box(x0, 0, x1, 640, E.R["wood"][1], cover=True)
        t.box(x0 + 4, 0, x0 + 6, 640, E.R["amber"][1], cover=True)
    t.shape([(0, 0), (170, 0), (170, 8), (60, 8), (28, 28), (15, 70), (0, 90)], E.R["wood"][1], ink, cover=True)
    t.shape([(170, 0), (320, 0), (320, 100), (307, 100), (294, 74), (170, 70)], E.R["red"][1], ink, cover=True)      # the drive-in's screen
    t.shape([(171, 4), (309, 4), (309, 64), (171, 64)], E.R["cream"][2], ink, cover=True)
    t.rail([(16, 616), (16, 70), (30, 28), (62, 8), (168, 8), (168, 70), (292, 74), (306, 100), (306, 640)], 2.2, smooth=22)
    t.rail([(288, 208), (288, 616)], 2.2)                             # the plunger's lane
    t.rail([(46, 172), (46, 214)], 2.0)                               # the two orbits
    t.rail([(262, 172), (262, 214)], 2.0)
    for q in ((46, 172), (46, 214), (262, 172), (262, 214), (288, 208)):
        t.post(q, 3.2)
    t.shape([(18, 392), (46, 392), (46, 418), (18, 418)], E.R["slate"][0], ink, cover=True)       # the siren
    t.shape([(24, 398), (40, 394), (40, 416), (24, 410)], E.R["amber"][3], ink, cover=True)
    t.shape([(250, 392), (286, 392), (286, 418), (250, 418)], E.R["slate"][0], ink, cover=True)   # the chasers' van
    t.shape([(254, 414), (254, 402), (262, 397), (282, 397), (282, 414)], E.R["cream"][2], ink, cover=True)
    t.box(256, 402, 264, 407, E.R["teal"][2], cover=True)
    for x in (260, 276):
        t.oval((x, 414), 4, 4, E.R["wall"][0], ink, cover=True)
    t.oval((260, 440), 11, 11, E.R["wall"][3], ink)                   # its saucer
    t.oval((260, 440), 9, 9, ink)
    t.post((48, 422), 3.2)
    t.post((48, 452), 3.2)


def ground(t):
    """The foot of the table: dusk, and the light out of the cellar."""
    sl = E.mwin(0, 424, 320, 640)
    XX, L = E.XM[sl], E.YM[sl] / 1.2
    edge = 434 + 5 * np.sin(XX * 0.05) + 3 * np.sin(XX * 0.9)
    k = np.clip(1 + np.floor(3.5 * (1 - np.hypot((XX - 150) / 150, (L - 520) / 90))), 0, 4).astype(int)
    a = np.arctan2(XX - 150, 640 - L)
    fan = (L > 512) & (np.abs(a) < 0.62) & (np.floor((a + 0.62) / 0.155) % 2 == 0)
    col = E.R["dusk"][k]
    g = np.clip(3 - np.floor(np.hypot(XX - 150, 640 - L) / 36), 0, 3).astype(int)
    col = np.where(fan[..., None], E.R["glow"][g], col)
    m = L > edge
    t.rgb[sl][m] = col[m]
    t.shape([(84, 424), (238, 424), (238, 490), (84, 490)], E.R["wood"][2], E.R["black"][0], cover=True)     # a wooden weather radio
    t.shape([(89, 429), (228, 429), (228, 483), (89, 483)], E.R["black"][0], cover=True)
    for y in (440, 456, 472):
        t.oval((233, y), 3, 3, E.R["cream"][2], E.R["black"][0], cover=True)


def cow(t):
    def fn(XX, YY):
        x, y = XX - 150, YY - 520 * 1.2
        d = lambda cx, cy, a, b: E.sd_ell(x, y, (cx, cy), a, b)                                    # noqa: E731
        leg = np.minimum.reduce([E.sd_seg(x, y, a, b) - 1.6 for a, b in (((-8, 3), (-12, 10)), ((-4, 4), (-5, 12)), ((6, 4), (8, 12)), ((9, 3), (14, 9)))])
        white, dark, pink = E.R["cream"][2], E.R["wood"][0], E.R["pink"][1]
        body = np.where((np.hypot(x + 4, y + 2) < 4)[..., None] | (np.hypot(x - 7, y) < 3.4)[..., None], dark, white)
        return S.ink([(leg, white), (d(0, 0, 13, 7), body), (d(-15, -5, 5, 4.5), white), (d(-18.5, -3.5, 2.6, 2.6), pink)], XX, YY, 1.0)
    t.sprite("cow", E.bwin([(150, 520)], 24), fn)


def dots1(k):
    d = K.dots()
    v, u = np.mgrid[0:24, 0:64]
    if k < 2:                                                         # the film: a twister, and what it took
        cx = 46 + 3 * np.sin(v * 0.5 + k * 2)
        w = np.clip(9 - v * 0.42, 1, 9)
        d[np.abs(u - cx) < w] = 7
        d[(np.abs(u - cx) < w) & ((v + u // 3 + 2 * k) % 4 == 0)] = 15
        d[22:] = 5
        K.dot_text(d, 2, 3, "IT IS ON", 11)
        K.dot_text(d, 2, 9, "THE", 11)
        K.dot_text(d, 2, 16, "GROUND", 15)
    elif k == 2:
        K.dot_text(d, 32, 4, "GET THEM", 11, centre=True)
        K.dot_text(d, 32, 12, "INDOORS", 15, E.F5, True)
    else:
        K.dot_text(d, 32, 4, "SHUT THE", 11, centre=True)
        K.dot_text(d, 32, 12, "DOORS", 15, E.F5, True)
    return d


def dots2(k):
    d = K.dots()
    K.dot_text(d, 32, 2, ("1,250,000", "1,310,000", "1,475,000", "1,480,000")[k], 15, E.F5, True)
    d[11, 2:62] = 5
    K.dot_text(d, 32, 15, ("BALL 1", "SAFE 3 OF 6", "UP THE RIGHT", "SIREN")[k], 11, centre=True)
    return d


def build():
    t = Table("touchdown", COMMON, TOP, LOW)
    t.title = "TOUCHDOWN"
    t.thunder()
    sky(t)
    field(t)
    ground(t)
    hardware(t)
    # lamps: common for the six buildings, low for the foot
    win = t.run("windows", 6, [[(255, 214, 96)] * 6] + [[(255, 214, 96) if k > f else (40, 28, 48) for k in range(6)] for f in range(6)], 900, "state")
    tgt = t.run("targets", 6, [[(250, 108, 76)] * 6] + [[(250, 108, 76) if k > f else (44, 98, 62) for k in range(6)] for f in range(6)], 900, "state")
    for k, (name, right, y) in enumerate(SIDE):
        building(t, name, right, y, win + k, tgt + k)
    t.zone = "low"
    L = t.lampset("bonus", [(255, 190, 60)] * 5 + [(90, 220, 255), (255, 90, 70)], pattern=[[float(k <= f) for k in range(5)] + [f % 2, 1 - f % 2] for f in range(5)], ms=240)
    t.zone = None
    t.bottom(L(6), y=520, out=(16, 288), inn=(44, 256), piv=(104, 196), plunger=False, sling_ramp="violet")
    t.coil((297, 604), (297, 636), 5.5, 8)
    for k in range(5):
        a = math.radians(-150 + 30 * k)
        t.insert((150 + 46 * math.cos(a), 542 + 38 * math.sin(a)), L(k), "round", 6)
    t.insert((30, 548), L(5), "arrow", 6)
    t.insert((270, 548), L(5), "arrow", 6)
    t.zone = "top"
    t.flush_walls()
    t.mothership("cell", 154, 66, 176, 134, STORM)
    t.zone = None
    funnel(t)
    t.display(176, 10, [dots1(k) for k in range(4)], 700)
    t.display(96, 432, [dots2(k) for k in range(4)], 900)
    cow(t)
    # weather
    t.rain("rain", E.wwin(0, 190, 320, 440), tones=[A_, B_], lanes=150, tol=22)
    t.zone = "low"
    t.rain("rainlow", E.wwin(0, 432, 320, 640), tones=[tuple(255 * c) for c in E.R['dusk'][:4]], lanes=120, seed=5, tol=7)
    t.zone = "top"
    t.rain("raintop", E.wwin(0, 0, 320, 190), tones=[tuple(255 * c) for c in E.R['sky'][:2]], lanes=120, seed=7, tol=9)
    t.zone = None
    t.bolt("bolt0", (104, 158), (62, 226), 0, 4, tones=[A_, (248, 158, 84)], tol=60)
    t.bolt("bolt1", (204, 158), (240, 228), 1, 9, tones=[A_, (146, 72, 122)], tol=60)

    def wrapped(f, _):
        return (funnel_frames(t, f), 85), "rain", (funnel_frames(t, f, 0.55), 85)
    t.layer("rain", runs={"funnel": (funnel_frames(t, wrap=0.55), 85)})
    t.remade["funnel"] = wrapped
    t.scene("sunset", "Sunset", "Wheat, a low sun, and a storm that has started to point")
    t.mood("green", "The green sky", "The light goes green before it lands", lambda c: K.lerp([c[0] * 0.62, c[1] * 0.92, c[2] * 0.66], (24, 92, 70), 0.28), W.Storm.GREEN)
    dark = lambda c: K.lerp([v * 0.55 for v in c], (52, 62, 92), 0.42)                             # noqa: E731
    t.mood("wrapped", "Rain-wrapped", "You can hardly see it, until the lightning", dark, W.Storm.NIGHT)
    lo = holding(t, 6, 96, dark, 0.82)
    hi = [[tuple(dark(tuple(c))) if np.abs(np.array(c) - t.fun[k, 0]).max() < 30 else (4, 4, 14) for k, c in enumerate(fr)] for fr in holding(t, 6, 96)]
    g = t.layers["lightning"]["flash"][0]
    t.layers["rain"]["scenes"]["wrapped"]["funnel"] = (lo, 85)
    lit = [hi[f // 2] if g[f] > 0.4 else lo[f // 2] for f in range(96)]
    t.layers["lightning"].setdefault("scenes", {}).setdefault("wrapped", {})["funnel"] = (lit, 40)
    t.mood("clear", "All clear", "Everybody is out of the cellar", lambda c: K.lerp([v * 1.06 for v in c], (150, 200, 240), 0.20),
           [(70, 96, 150), (120, 146, 190), (176, 190, 216), (222, 222, 232), (255, 238, 224), (255, 255, 250)], runs={"funnel": ([t.fun_at(0, 0)], 1000)})
    # one-shots; the panels use them to hold it in a place and still turn
    t.event("point", "It starts to point", {"funnel": (holding(t, 1, 28), 90)})
    t.event("right", "On the ground, right", {"funnel": (holding(t, 6, 28), 90)})
    t.event("left", "On the ground, left", {"funnel": (holding(t, 4, 28), 90)})
    t.event("land", "Touchdown", {"funnel": (holding(t, 1, 8) + holding(t, 2, 8) + holding(t, 5, 16), 85)})
    main = [dict(q) for q in t.flippers]
    t.flippers = main + [dict(main[0], key="zl", piv=(113, 592)), dict(main[1], key="zr", piv=(187, 592))]
    story(t)
    return t


def story(t):
    z = ("zl", "zr")
    t.panel("It is starting to point", "The storm turns over the wheat. Feed it and a funnel comes down in three stages.", 24, event="point", sec=0.7,
            ball=[(276, 214, 0), (284, 130, 0.25), (240, 88, 0.45), (120, 90, 0.8), (40, 130, 1.15), (31, 214, 1.5)], hide=z, layers=())
    t.panel("It walks", "On the ground it is a bumper that will not stay put: it wanders between five places in the field.", 200, sec=5.4, hide=z,
            ball=[(110, 398, 0), (100, 300, 0.4), (104, 260, 0.7), (112, 300, 1.0), (118, 398, 1.45)], led=1)
    t.panel("Up one side", "It turns against the clock. Hit its right side and it throws you up the table; its left side throws you down.", 212, event="right", sec=1.0,
            ball=[(262, 408, 0), (212, 378, 0.35), (222, 290, 0.6), (232, 214, 0.9), (236, 260, 1.3), (238, 330, 1.7)], hide=z, led=2, trail=3)
    t.panel("Get them indoors", "Six buildings, six targets. Hit one and its people are in the cellar before the funnel gets there.", 220, event="left", sec=0.8, layers=("rain",),
            ball=[(150, 416, 0), (70, 306, 0.3), (110, 340, 0.7), (140, 416, 1.2)], hide=z, hold={"windows": 3, "targets": 3}, led=1)
    t.panel("Shut the doors", "Hold both keys and the flippers slide together like cellar doors. Nothing gets out for two seconds.", 440, sec=0.8,
            ball=[(150, 500, 0), (150, 583, 0.6), (150, 560, 0.8), (150, 583, 1.0), (150, 583, 1.8)], hide=("left", "right"), led=3)
    t.panel("Rain-wrapped", "Rain hides the funnel. Lightning shows it for an instant, black on white.", 200, scene="wrapped", sec=0.64, layers=("rain", "lightning"),
            ball=[(110, 398, 0), (140, 300, 0.45), (170, 260, 0.8), (180, 330, 1.3)], hide=z)
    for name, top in (("STORM", 24), ("FIELD", 200), ("TOWN", 240), ("CELLAR", 440)):
        t.view(name, top)
    t.ball([(297, 590, 0), (297, 214, 0.8), (270, 90, 1.1), (120, 90, 1.6), (31, 140, 2.1), (31, 214, 2.4), (90, 400, 3.2), (124, 578, 4.0), (124, 578, 4.6), (212, 378, 5.1),
            (232, 210, 5.6), (238, 340, 6.4), (178, 578, 7.4), (178, 578, 8.0), (70, 306, 8.6), (100, 400, 9.4), (98, 378, 9.6), (120, 480, 10.0), (124, 578, 10.4), (124, 578, 11.0),
            (260, 440, 11.5), (260, 440, 12.5), (180, 578, 13.2), (150, 583, 13.6), (150, 583, 15.0)])


def whole(t, idx, path):
    from PIL import Image
    buf = t.with_flippers(idx, (), ("zl", "zr"))
    ims = []
    for on in ((), ("rain",), ("lightning",), ("rain", "lightning")):
        t.on = on
        ims.append(t.picture(buf, 0.64 + 3.84, sx=2))
    t.on = ()
    o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, ims[0].height), (90, 90, 90))
    for k, im in enumerate(ims):
        o.paste(im, (k * (im.width + 8), 0))
    o.save(path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t = build()
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, "touchdown-story.png"))
    whole(t, idx, os.path.join(out, "touchdown-whole.png"))
