#!/usr/bin/env python3
"""FLASH TO BANG, the second of the six SUPERCELL tables (a PLANNING file, no asset pipeline): ../../FLOPPY-FLIPPER-SUPERCELL.md 4.

A black night over a small town. The storm is there, turning, and one hardly sees it until it lights itself. The road that comes down
the table from the town is the count: eight lamps, each nearer and larger than the last, and the thunder is walking down it.

    python3 flashbang.py [SCRATCH]     out/flashbang.*; with SCRATCH also the pictures it was painted by
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stormkit as W  # noqa: E402

X, S, K, E, C, T, TAU = W.X, W.S, W.K, W.E, W.C, W.T, W.TAU

COMMON = [("black", [(0, 0, 0)]),
          ("wall", [(24, 24, 50), (64, 66, 110), (118, 122, 168), (178, 184, 220), (228, 234, 252), (255, 255, 255)]),
          ("night", [(5, 4, 18), (11, 9, 36), (19, 16, 58), (30, 25, 84), (45, 36, 112), (66, 52, 146)]),
          ("violet", [(56, 18, 96), (96, 40, 156), (142, 74, 218), (186, 124, 250), (226, 190, 255)]),
          ("blue", [(8, 30, 62), (14, 60, 102), (34, 108, 156), (106, 190, 222)]),
          ("pink", [(104, 14, 78), (206, 40, 128), (255, 132, 192)]),
          ("amber", [(62, 26, 24), (138, 62, 22), (226, 128, 30), (255, 196, 78), (255, 242, 184)]),
          ("red", [(62, 8, 28), (136, 16, 38), (222, 46, 52), (255, 128, 104)]),
          ("cream", [(138, 122, 132), (212, 196, 180), (252, 244, 224)]),
          ("green", [(8, 40, 48), (22, 84, 66), (96, 168, 92)]),
          ("road", [(20, 19, 38), (36, 34, 58), (62, 60, 92)])]
TOP = [("sky", [(7, 6, 26), (14, 11, 44), (23, 17, 66), (36, 25, 92), (55, 36, 122), (84, 56, 160)]),
       ("copper", [(66, 32, 30), (128, 70, 44), (200, 126, 72), (250, 200, 140)]),
       ("sign", [(6, 40, 58), (8, 78, 96), (32, 138, 146), (132, 220, 208)])]
LOW = [("grass", [(4, 20, 34), (8, 36, 48), (14, 58, 62), (34, 92, 78), (84, 140, 96)]),
       ("wet", [(28, 24, 60), (52, 42, 104), (92, 76, 160), (150, 130, 214)]),
       ("plank", [(38, 22, 34), (72, 42, 44), (118, 72, 58), (172, 116, 80)])]

NIGHT = [(5, 4, 18), (15, 12, 42), (31, 25, 74), (57, 45, 116), (98, 80, 168), (164, 142, 224)]
CX = 150


class Night(W.Storm):
    """The kit's table with a taller, asymmetrical storm, a wider flash, and fires that can be out."""

    def cell(self, name, cx, y0, y1, hw, top, stops, n=9, nl=5, ms=100, mask=None, seed=11, sun=-0.8):
        """The storm: the kit's plates, and on them a leaning tower of cauliflower up to line `top`."""
        sl = E.wwin(cx - hw - 12, top - 10, cx + hw + 12, y1 + 22)
        XX, YY = E.XW[sl], E.YW[sl] / E.ASPECT
        wob = (S.fnoise(E.XW[sl], E.YW[sl], 26, 5) - 0.5) * 5
        m = np.zeros(XX.shape, bool)
        ph, lv = np.zeros(XX.shape, np.float32), np.zeros(XX.shape, np.float32)
        rng = np.random.default_rng(seed)
        heads = []
        H_ = y0 + 8 - top
        for q in range(150):
            f = rng.uniform(0, 1) ** 0.85                             # 0 at the top, 1 on the plates
            wide = hw * (0.34 + 0.16 * math.sin(math.pi * f * 1.6) ** 2 + 0.42 * max(0, f - 0.45) ** 1.3 / 0.46)
            a = rng.uniform(-1, 1)
            mid = cx - 12 + 14 * f
            r = rng.uniform(0.45, 1) ** 1.2 * 21 * (1 - 0.35 * abs(a)) * (1.05 - 0.35 * f)
            heads.append((f * 0.8 + 0.30 * (1 - abs(a)) + rng.uniform(-0.08, 0.08), mid + wide * a, top + r / 1.2 + (H_ - r / 1.2) * f, r))
        for _, hx, hy, r in sorted(heads):
            x, y = XX - hx, (YY - hy) * E.ASPECT
            q = np.hypot(x, y) + 0.7 * wob
            z = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1))
            lit = (x * sun * 0.60 - y * 0.70) / r + 0.40 * z
            v = np.clip(0.36 + 0.56 * lit + 0.04 * wob, 0.02, 1)
            v = np.where(q > r - 1.3, np.where(lit > 0.15, np.minimum(1, v + 0.12), v * 0.35), v)     # an inked edge on its dark side
            on = q < r
            m |= on
            lv = np.where(on, v, lv)
            ph = np.where(on, np.arcsin(np.clip((XX - cx) / (hw * 0.8), -1, 1)) / TAU * 3 + 0.10 * lit + hy * 0.012, ph)
        H_ = y1 - y0
        for a, b, wa, wb, hang, p0 in reversed(self.PLATES):
            ya, yb = y0 + a * H_, y0 + b * H_
            s = np.clip((YY - ya) / (yb - ya), 0, 1)
            for _ in range(3):
                w_ = np.maximum((wa + (wb - wa) * s) * hw + wob * 0.4, 2)
                u = np.clip((XX - cx) / w_, -1, 1)
                s = np.clip((YY + wob * 0.2 - ya - hang * w_ * (np.sqrt(np.clip(1 - u * u, 0, 1)) - 0.55)) / (yb - ya), -0.5, 2)
            lip = np.sqrt(np.clip(1 - (2 * np.clip(s, 0, 1) - 1) ** 2, 0, 1))
            inside = (s > 0) & (s < 1) & (np.abs(XX - cx) < w_ * (0.90 + 0.10 * lip))
            under = (s >= 1) & (s < 1.7) & (np.abs(XX - cx) < w_) & m
            lv = np.where(under, lv * (1 - 0.75 * (1.7 - s) / 0.7), lv)
            th = np.arcsin(np.clip((XX - cx) / w_, -1, 1))
            limb = 0.40 + 0.62 * np.cos(th - sun * 1.15)
            prof = np.interp(s, [0, 0.10, 0.45, 0.66, 0.80, 0.90, 0.96, 1.0], [0.62, 0.66, 0.34, 0.60, 1.04, 0.86, 0.26, 0.0])
            lines = np.sin(TAU * (s * 3.6 + 0.5 * S.noise(XX, YY, 60, 3))) * 0.20 * (1 - s)
            f = th / TAU * 3 + p0 + s * 0.8 + 0.22 * (S.fnoise(E.XW[sl], E.YW[sl] * 2, 34, 11) - 0.5)
            v = np.clip((prof + lines) * (0.20 + 0.88 * limb), 0, 1)
            m |= inside
            ph, lv = np.where(inside, f, ph), np.where(inside, v, lv)
        if mask is not None:
            m &= mask[sl]
        return self._cell(name, sl, m, ph, lv, stops, n, nl, ms, 1)

    def inner_light(self, n=9, every=2):
        """On each stroke the whole cloud is lit from inside; between them it mutters in one place or another."""
        loop = self.th["loop"] // every
        big = [(s + 5, at) for (s, _), at in zip(self.th["strokes"], (0.15, 0.75, 0.45))]
        small = ((2, 0.1, 0.5), (24, 0.8, 0.55), (34, 0.3, 0.45), (60, 0.55, 0.6), (88, 0.9, 0.5))

        def fn(f, p, lv):
            v = 0
            for s, at in big:
                k = (f * every - s) % self.th["loop"]
                d = abs((p - at + 0.5) % 1 - 0.5)
                if k < 12:
                    v = max(v, (1.0, 0.55, 0.95, 0.45, 0.22, 0.10)[k // 2] * (0.45 + 0.55 * math.exp(-(d / 0.24) ** 2)))
            for s, at, g in small:
                k = (f * every - s) % self.th["loop"]
                d = abs((p - at + 0.5) % 1 - 0.5)
                if k < 8:
                    v = max(v, g * (1.0, 0.4, 0.8, 0.2)[k // 2] * math.exp(-(d / 0.13) ** 2))
            return v
        return fn, loop

    # -- print -------------------------------------------------------------------------------------------
    def tone(self, sl, mask, which, cols):
        """Exact flat colours, pixel by pixel at world resolution: which (ints) picks from cols (rgb 0..1)."""
        up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)              # noqa: E731
        win = (slice(sl[0].start * 2, sl[0].stop * 2), slice(sl[1].start * 2, sl[1].stop * 2))
        m = up(mask)
        self.rgb[win][m] = np.array(cols, np.float32)[up(which)][m]

    def line(self, pts, w, col, a=1.0, cover=False):
        """An inked line of half width w (true units)."""
        sl = E.bwin(pts, w + 2)
        self.paint(sl, E.aa(E.sd_pline(E.XM[sl], E.YM[sl], [E.T(p) for p in pts]) - w) * a, col, cover=cover)

    def poly(self, pts, col, ink=0.9, line=(0.01, 0.005, 0.03), cover=False, edge=None):
        """A flat printed shape with an ink line round it. edge: a light line just inside."""
        sl = E.bwin(pts, ink + 3)
        d = E.sd_poly(E.XM[sl], E.YM[sl], [E.T(p) for p in pts])
        if ink:
            self.paint(sl, E.aa(d - ink), line, cover=cover)
        self.paint(sl, E.aa(d), col, cover=cover)
        if edge is not None:
            self.paint(sl, E.aa(np.abs(d + 0.9) - 0.45), edge, cover=cover)

    def dot(self, c, r, col, ink=0.0, cover=False, squash=1.0):
        sl = E.bwin([c], r + 4)
        d = np.hypot(E.XM[sl] - c[0], (E.YM[sl] - c[1] * E.ASPECT) / squash) - r
        if ink:
            self.paint(sl, E.aa(d - ink), (0.01, 0.005, 0.03), cover=cover)
        self.paint(sl, E.aa(d), col, cover=cover)

    def figure(self, box, parts, wall=True, shadow=True):
        """A die-cut plastic: a cartoon in ink on a clear sheet, standing over the floor. parts(X, Y) as surfkit.ink's."""
        sl = E.mwin(*box)
        X_, Y_ = E.XM[sl], E.YM[sl]
        q = parts(X_, Y_)
        if shadow:
            d = np.minimum.reduce([p for p, _ in parts(X_ - 2.6, Y_ - 3.6)])
            self.paint(sl, 0.62 * np.clip(1 - d / 3.0, 0, 1), (0, 0, 0.02))
        d = np.minimum.reduce([p for p, _ in q])
        self.paint(sl, E.aa(d - 2.3), (0, 0, 0.02), cover=True, wall=wall)
        self.paint(sl, E.aa(d - 1.6), E.col("wall", 2), cover=True, wall=wall)         # the plastic's cut edge
        rgb, a = S.ink(q, X_, Y_, 0.9, (0.02, 0.01, 0.05))
        self.paint(sl, a, rgb, cover=True, wall=wall)

    # -- a fire that can be out ------------------------------------------------------------------------------
    def fire(self, name, x0, x1, base, height, n, tongues, seed, ymin=0, frames=14, ms=70):
        """Flames over finished art, numbered by what they do AND by what is there without them."""
        self.fires = getattr(self, "fires", {})
        cols = [(110, 16, 20), (206, 44, 14), (250, 112, 16), (255, 186, 44), (255, 240, 150), (255, 255, 236)]
        win = E.mwin(x0 - 6, max(ymin, base - height - 4), x1 + 6, base + 2)
        rng = np.random.default_rng(seed)
        ts = [(x0 + (x1 - x0) * (k + 0.5 + rng.uniform(-0.25, 0.25)) / tongues, rng.uniform(0.6, 1.0), rng.uniform(0, 1), int(rng.choice([1, 2])))
              for k in range(tongues)]
        wd = (x1 - x0) / tongues

        def fn(X_, Y_, k):
            if k >= frames:
                return np.zeros(X_.shape + (3,), np.float32), np.zeros(X_.shape, np.float32)
            f = k / frames
            up = (base * E.ASPECT - Y_) / (height * E.ASPECT)
            v = np.full(X_.shape, -1.0, np.float32)
            for x, h, p, r in ts:
                hh = h * (0.80 + 0.20 * math.sin(TAU * (f * r + p)))
                q = np.clip(up / hh, 0, 1.4)
                sway = 3.0 * q ** 1.4 * np.sin(TAU * (f * r + p) - q * 4.2) + 2.0 * q * np.sin(TAU * (2 * f + p) - q * 9)
                half = wd * 1.0 * np.sqrt(np.clip(1 - q, 0, 1)) * (0.75 + 0.45 * np.sin(np.clip(q, 0, 1) * math.pi))
                v = np.maximum(v, 1 - np.abs(X_ - x - sway) / np.maximum(half, 0.01) * np.where(q < 1, 1, 9))
            w = np.clip(v * (1.15 - np.clip(up, 0, 1) * 0.75) * 1.3, 0, 1)
            pos = w * (len(cols) - 1)
            i = np.clip(pos.astype(int), 0, len(cols) - 2)
            c = np.array(cols, np.float32) / 255
            return c[i] + (c[i + 1] - c[i]) * (pos - i)[..., None], (v > 0.04) * (up > -0.02) * 1.0
        self.animate(name, win, fn, frames + 5, n, ms, over=True)
        self.fires[name] = frames

    def bank_fires(self):
        """After compile(): out, unless a scene lights them."""
        for name, f in self.fires.items():
            r = self.runs[name]
            self.fires[name] = (r["frames"][:f], r["ms"])
            r["frames"], r["ms"] = [r["frames"][f]], 1000
            for k, c in enumerate(r["frames"][0]):
                (self.zpal[r["zone"]] if r["zone"] else self.pal)[r["start"] + k] = np.array(c, np.float32)
            self.floors.append(name)                                  # a flash lifts them, and a mood tints them, as art
            self.remade[name] = lambda f, _, q=r["frames"][0]: (([[f(c) for c in q]], 1000), None, None)


# --------------------------------------------------------------------------------------------- where things are --
WL, WR, PL = 14, 285, 306                                             # the side walls, the plunger lane's far side
GL, GR = 44, 257                                                      # the inner guides of the two side lanes
HZ = 317                                                              # the horizon


def road_x(y):
    """The middle of the road at a line."""
    f = np.clip((np.asarray(y, float) - HZ) / (432 - HZ), 0, 1)
    return CX + 20 * (1 - f) ** 2 * np.cos(f * 5.2) - 9 * np.sin(f * math.pi) * f


def road_w(y):
    return 1.6 + (np.asarray(y, float) - HZ) * 0.135


COUNT = [(8, 338, 4.6), (7, 356, 5.4), (6, 377, 6.4), (5, 402, 7.6), (4, 501, 8.6), (3, 522, 9.2), (2, 545, 9.8), (1, 570, 10.6)]
STARS = [(110, 334), (88, 352), (116, 372), (86, 392), (108, 414), (206, 338), (182, 358), (212, 376), (190, 402)]


def sky(t):
    """Lines 0 to the horizon: a poster's night, flat bands that go out from the storm, each with an inked rim."""
    for (y0, y1, ramp, idx) in ((0, 200, "sky", (0, 1, 2, 3, 4)), (200, HZ + 4, "night", (0, 1, 2, 3, 4))):
        sl = E.wwin(0, y0, 320, y1)
        XX, YY = E.XW[sl], E.YW[sl]
        x, y = XX - CX, YY - 238 * E.ASPECT
        th = np.arctan2(y, x)
        r = np.hypot(x * 1.0, y * 0.78)
        r = r + 5 * np.abs(np.sin(th * 4.5 + 0.6)) + 3 * np.abs(np.sin(th * 11 + 1))         # scalloped, as clouds are
        k = (r - 92) / 23.0
        b = np.floor(k)
        f = k - b
        lev = np.clip(4 - b, 0, 4).astype(int)
        dith = S.bayer(XX.shape, sl)
        lev = np.where((f > 0.55) & ((f - 0.55) / 0.45 * 0.9 > dith), np.maximum(lev - 1, 0), lev)
        t.tone(sl, np.ones(XX.shape, bool), lev, [E.col(ramp, i) for i in idx])


def land(t):
    """From the horizon to the apron: fields drawn in rows that run to one point under the storm, and the road through them."""
    ink, n = (0.012, 0.008, 0.04), "night"
    for (y0, y1, cols, lines_) in ((HZ, 424, [E.col(n, 1), E.col(n, 2), E.col(n, 3)], [E.col(n, 0), E.col("blue", 0), E.col("violet", 0)]),
                                   (424, 640, [E.col("grass", 0), E.col("grass", 1), E.col(n, 2)], [E.col(n, 0), E.col("grass", 2), E.col("wet", 0)])):
        sl = E.wwin(0, y0, 320, y1)
        XX, YY = E.XW[sl], E.YW[sl] / E.ASPECT
        dy = YY - 296
        u = (XX - CX) / dy
        depth = np.log(dy / 20.0) * 3.2 + 0.25 * np.sin(XX / 37.0)
        cell = np.floor(depth) * 7 + np.floor(u * 1.25 + 0.37 * np.floor(depth))
        kind = (S.hash2(cell, cell * 0 + 3, 5) * 3).astype(int) % 3
        across = S.hash2(cell, cell * 0 + 9, 6) > 0.62
        row = np.where(across, depth * 7.0, u * 17.0)
        g = row - np.floor(row)
        t.tone(sl, np.ones(XX.shape, bool), kind, cols)
        thin = np.where(across, 0.16, np.clip(1.15 / np.maximum(dy * 0.059, 0.1), 0.05, 0.30))
        t.tone(sl, g < thin, kind, lines_)
        fd = np.minimum(depth - np.floor(depth), 1 - (depth - np.floor(depth)))        # hedges between the fields
        t.tone(sl, fd < 0.030, kind * 0, [E.col("blue", 0)])
    sl = E.mwin(0, HZ, 320, 640)
    YL = E.YM[sl] / E.ASPECT
    d = np.abs(E.XM[sl] - road_x(YL)) - road_w(YL)
    t.paint(sl, E.aa(d - 2.4), ink)
    t.paint(sl, E.aa(d), E.col("road", 0))
    sh = np.abs(np.abs(E.XM[sl] - road_x(YL)) - road_w(YL) * 0.86) - np.clip(road_w(YL) * 0.022, 0.3, 1.1)      # its white edges
    t.paint(sl, E.aa(sh), E.col("cream", 1))


def town(t):
    """Main Street, a line of lit windows under the storm."""
    wn, wn2 = E.col("amber", 3), E.col("amber", 2)
    for w, hh, c in ((112, 25, ("violet", 0)), (92, 17, ("pink", 0)), (70, 9, ("amber", 1))):        # the glow of it on the cloud
        sl = E.mwin(CX - 125, HZ - 32, CX + 125, HZ + 1)
        q = np.hypot((E.XM[sl] - CX) / w, (E.YM[sl] / E.ASPECT - HZ) / hh)
        t.paint(sl, (q < 1) * 1.0, E.col(*c))
    hills = [(0, HZ + 2)] + [(x, HZ - 5 - 5 * math.sin(x / 31 + 1) - 3 * math.sin(x / 13)) for x in range(0, 321, 4)] + [(320, HZ + 2)]
    t.poly(hills, E.col("night", 1), 0.8, edge=E.col("violet", 1))
    b = [(84, 9, 7, 0), (95, 12, 10, 1), (109, 8, 13, 2), (119, 13, 9, 1), (134, 9, 14, 0), (145, 6, 11, 3), (170, 11, 10, 1), (183, 9, 15, 0),
         (194, 13, 8, 1), (208, 8, 11, 2)]
    for x, w, h, k in b:
        y0 = HZ + 3 - h
        t.poly([(x, HZ + 3), (x, y0), (x + w, y0), (x + w, HZ + 3)] if k != 2 else [(x, HZ + 3), (x, y0 + 3), (x + w / 2, y0 - 2), (x + w, y0 + 3), (x + w, HZ + 3)],
               E.col("night", 0), 0.6, edge=E.col("violet", 1) if k else E.col("pink", 0))
        for yy in range(int(y0) + (5 if k == 2 else 2), HZ + 1, 4):
            for xx in range(int(x) + 2, int(x + w) - 2, 3):
                if S.hash2(xx * 1.0, yy * 1.0, 3) > 0.42:
                    t.px(xx, yy, wn if S.hash2(xx * 1.0, yy * 1.0, 8) > 0.35 else wn2)
                    t.px(xx, yy + 1, wn2)
    t.poly([(154, HZ + 3), (154, 300), (157.5, 288), (161, 300), (161, HZ + 3)], E.col("night", 0), 0.6, edge=E.col("pink", 0))      # the church
    t.px(157, 304, wn), t.px(157, 305, wn), t.px(157, 310, wn2)


def figures(t):
    """The plastics: barn, water tower, radio mast, oak and golfer."""
    ell, seg, poly, box = E.sd_ell, E.sd_seg, E.sd_poly, E.sd_box
    P = E.T
    c = E.col

    def barn(X_, Y_):
        body = poly(X_, Y_, [P(q) for q in ((48, 306), (48, 276), (56, 264), (66, 258), (76, 264), (84, 276), (84, 306))])
        roof = E.sd_pline(X_, Y_, [P(q) for q in ((45, 278), (55, 262), (66, 255.5), (77, 262), (87, 278))]) - 1.9
        plank = c("red", 1) * (0.86 + 0.26 * ((X_ % 4) > 1.2))[..., None]
        return [(body, plank), (box(X_, Y_, 57, 287 * 1.2, 75, 307 * 1.2), c("red", 2)),
                (np.minimum(seg(X_, Y_, P((58, 288)), P((74, 306))), seg(X_, Y_, P((74, 288)), P((58, 306)))) - 0.7, c("cream", 1)),
                (box(X_, Y_, 62, 267 * 1.2, 70, 275 * 1.2), c("amber", 3)), (roof, c("cream", 1))]
    t.figure((40, 248, 94, 316), barn)

    def tower(X_, Y_):
        legs = np.minimum.reduce([seg(X_, Y_, P(a), P(b)) for a, b in (((228, 282), (224, 308)), ((250, 282), (254, 308)), ((239, 284), (239, 308)))]) - 1.0
        br = np.minimum.reduce([seg(X_, Y_, P(a), P(b)) for a, b in (((227, 288), (252, 299)), ((251, 288), (226, 299)), ((226, 299), (252, 299)))]) - 0.5
        tank = box(X_, Y_, 223, 262 * 1.2, 255, 280 * 1.2)
        bowl = np.maximum(ell(X_, Y_, P((239, 280)), 16, 7), P((0, 280))[1] - Y_)
        cone = poly(X_, Y_, [P((221, 263)), P((239, 249)), P((257, 263))])
        return [(br, c("wall", 1)), (legs, c("wall", 2)), (bowl, c("blue", 1)), (tank, c("blue", 2)), (cone, c("blue", 1))]
    t.figure((216, 242, 262, 316), tower)
    t.text(240, 268, "8088", (0.02, 0.02, 0.08), E.F5, centre=True)

    def mast(X_, Y_):
        a, b, top = (263, 178), (281, 178), (272, 112)
        side = np.minimum(seg(X_, Y_, P(a), P(top)), seg(X_, Y_, P(b), P(top))) - 1.1
        lat = np.full(X_.shape, 99.0)
        ys = [178, 164, 151, 140, 130, 121]
        w = lambda y: 9 * (y - 112) / 66                                                           # noqa: E731
        for p, q in zip(ys, ys[1:]):
            lat = np.minimum(lat, seg(X_, Y_, P((272 - w(p), p)), P((272 + w(q), q))))
            lat = np.minimum(lat, seg(X_, Y_, P((272 + w(p), p)), P((272 - w(q), q))))
        red = ((Y_ / 1.2 // 11) % 2 > 0)[..., None]
        return [(lat - 0.45, c("wall", 2)), (side, np.where(red, c("red", 2), c("cream", 2))), (ell(X_, Y_, P((272, 110)), 2.4, 2.4), c("red", 2)),
                (box(X_, Y_, 259, 177 * 1.2, 283, 184 * 1.2), c("wall", 1))]
    t.figure((254, 102, 288, 190), mast)

    def oak(X_, Y_):
        trunk = poly(X_, Y_, [P(q) for q in ((26, 455), (27, 470), (21, 486), (43, 486), (37, 470), (38, 455))])
        br = np.minimum(seg(X_, Y_, P((31, 462)), P((22, 448))), seg(X_, Y_, P((33, 460)), P((45, 446)))) - 1.6
        out = [(trunk, c("plank", 1)), (br, c("plank", 1))]
        n = S.fnoise(X_, Y_, 7, 4)
        for x, y, r in ((25, 442, 8), (40, 438, 10), (31, 434, 9), (22, 451, 6), (48, 448, 7), (33, 447, 10)):
            d = np.hypot(X_ - x, Y_ - y * 1.2) - r + 3.0 * (n - 0.5)
            out.append((d, np.where((n > 0.56)[..., None], c("green", 2) * 0.85, c("green", 1))))
        return out
    t.figure((8, 414, 62, 492), oak)

    def golfer(X_, Y_):
        skin, shirt, pants = c("cream", 1), c("pink", 1), c("blue", 2)
        return [(seg(X_, Y_, P((263, 398)), P((261, 414))) - 2.6, pants), (seg(X_, Y_, P((267, 398)), P((272, 414))) - 2.6, pants),
                (np.minimum(seg(X_, Y_, P((260, 415)), P((257, 415))), seg(X_, Y_, P((272, 415)), P((276, 415)))) - 1.7, c("cream", 2)),
                (seg(X_, Y_, P((265, 384)), P((265, 396))) - 5.0, shirt),
                (seg(X_, Y_, P((274, 372)), P((264, 352))) - 0.7, c("wall", 4)), (seg(X_, Y_, P((264, 352)), P((260, 353))) - 1.4, c("wall", 4)),
                (seg(X_, Y_, P((261, 382)), P((273, 373))) - 1.9, shirt), (seg(X_, Y_, P((269, 382)), P((274, 373))) - 1.9, shirt),
                (np.hypot(X_ - 274, Y_ - 372 * 1.2) - 2.2, skin), (np.hypot(X_ - 264, Y_ - 374 * 1.2) - 4.2, skin),
                (np.maximum(np.hypot(X_ - 264, Y_ - 373 * 1.2) - 4.6, Y_ - 373 * 1.2), c("cream", 2)), (seg(X_, Y_, P((260, 373)), P((256.5, 374))) - 0.9, c("cream", 2))]
    t.figure((248, 344, 284, 422), golfer)


def led_frames():
    """Six frames each for the sign and for the gantry, one for each panel."""
    F3, F5 = E.F3, E.F5
    d1, d2 = [], []
    for a, b in (("LISTEN", ""), ("FLASH", "OAK"), ("3", "MISSISSIPPI"), ("BARN", "ON FIRE"), ("HOLD", "SPACE"), ("RAIN", "FIRES OUT")):
        d = K.dots()
        K.dot_text(d, 32, 4 if b else 8, a, 15, F5, True), K.dot_text(d, 32, 15, b or " ", 9, F3, True)
        d1.append(d)
    for a, b, n in (("1,250,000", "SO DARK", 0), ("1,250,000", "GO GO GO", 8), ("1,253,000", "FOR THE OAK", 3), ("1,253,000", "2 FIRES", 0), ("1,298,000", "BALL 1", 1), ("1,310,000", "BALL 1", 0)):
        d = K.dots()
        K.dot_text(d, 32, 2, a, 15, F5, True)
        d[11, 3:61] = 5
        K.dot_text(d, 4, 14, b, 11, F3)
        for q in range(9):
            d[21:23, 4 + 6 * q:8 + 6 * q] = 15 if q < n else 3
        d2.append(d)
    return d1, d2


def hardware(t):
    c = E.col
    t.rail([(WL, 606), (WL, 66), (56, 13), (130, 13), (166, 80), (286, 82), (PL, 116), (PL, 640)], 2.4, smooth=30)
    t.rail([(WR, 104), (WR, 470)], 2.2)
    t.rail([(GL, 118), (GL, 304)], 2.0)
    t.rail([(GR, 186), (GR, 304)], 2.0)
    for x in (52, 84, 116):                                          # the two lanes' guides
        t.rail([(x, 36), (x, 58)], 2.6)
    # the first display is a motel's sign, out on the edge of town; the second a gantry over the road
    t.poly([(164, 0), (318, 0), (318, 73), (164, 73)], c("sign", 0), 1.6, cover=True, edge=c("sign", 2))
    t.text(240, 7, "FLASH TO BANG", c("pink", 2), E.F5, centre=True)
    t.poly([(82, 427), (222, 427), (222, 485), (82, 485)], c("wall", 1), 1.4, cover=True, edge=c("wall", 3))
    figures(t)
    t.plastic([(18, 96), (41, 112), (41, 117), (18, 117)], "copper", 0.5, round_=1.0)            # the rod's housing: slopes to the right
    t.bottom(None, y=520, out=(WL, WR), inn=(GL, GR - 1), piv=(104, 196), pivy=592, apron="wet", plunger=False)
    t.coil((295.5, 604), (295.5, 636), 5.5, 8)
    for p in ((GL, 118), (GL, 306), (GR, 306), (GR, 188), (52, 34), (84, 34), (116, 34), (55, 462)):
        t.post(p, 3.2, "red")
    t.flush_walls()


def build():
    t = Night("flashbang", COMMON, TOP, LOW, led=[(16, 7, 12), (255, 158, 54)])
    t.title = "FLASH TO BANG"
    c, ink = E.col, (0.012, 0.008, 0.035)
    sky(t)
    rng = np.random.default_rng(12)                                  # stars where the cloud has not got to yet
    for _ in range(90):
        x, y = int(rng.integers(16, 306)), int(rng.integers(6, 200))
        if math.hypot(x - CX, (y - 238) * 0.94) > 158:
            t.px(x, y, c("cream", 1) if rng.random() < 0.3 else c("violet", 3 if rng.random() < 0.4 else 2))
    town(t)
    land(t)
    t.anvil(CX - 4, 84, 142, 24, "sky", 0.45, 1.0)
    for x0, x1, y0, y1 in ((WL, GL, 108, 300), (GR, WR, 184, 300), (WR, PL, 100, 640)):               # the side lanes' floors
        sl = E.mwin(x0, y0, x1, y1)
        t.paint(sl, np.ones(E.XM[sl].shape), c("night", 0))
        t.paint(sl, (np.abs((E.XM[sl] - x0) / (x1 - x0) - 0.5) < 0.30) * ((E.YM[sl] / 1.2 % 10) < 1.2) * 1.0, c("night", 3))
    for r, col in ((34, c("green", 0)), (28, c("green", 1))):        # the golfer's green
        t.dot((262, 408), r, col, 1.0 if r > 30 else 0, squash=0.62)
    t.dot((234, 404), 2.6, (0, 0, 0), squash=0.6)
    t.line([(234, 404), (234, 380)], 0.6, c("cream", 2)), t.poly([(234, 380), (234, 388), (223, 384)], c("red", 2), 0.6)
    B1 = (210, 126)                                                  # the substation
    t.dot(B1, 25, c("copper", 0), 1.2), t.dot(B1, 23.4, c("night", 0))
    sl = E.mwin(250, 505, WR, 560)                                   # the magnet under the right outlane
    q = np.hypot(E.XM[sl] - 271, E.YM[sl] - 532 * 1.2)
    t.paint(sl, (q < 11) * 1.0, c("night", 0)), t.paint(sl, ((q < 11) & (q % 4 < 1.6)) * 1.0, c("violet", 3))
    hardware(t)
    # ---- lamps: one colour each, no glow of its own
    AM, VI, PK, CY, GN = (255, 190, 60), (190, 120, 255), (255, 90, 170), (100, 220, 255), (120, 255, 150)
    dark = {}

    def lamps(name, hues, pattern, ms=160, zone=None, off=0.20):
        t.zone = zone
        fr = [[tuple(K.lerp([v * off + 4 for v in h], K.lerp(h, (255, 255, 255), 0.18), p[k])) for k, h in enumerate(hues)] for p in pattern]
        i = t.run(name, len(hues), fr, ms, "lamp")
        dark[name] = ([[tuple(v * 0.07 for v in h) for h in hues]], 1000)
        t.zone = None
        return i
    seq = [[b if q == k else 0.30 if q < k else 0.0 for q in range(8)] for k in range(8) for b in (1.0, 0.75)]        # the count
    seq += [[1.0] * 8, [0.2] * 8, [0.9] * 8, [0.0] * 8]                                               # the bang, a rest
    hues = [K.grad([(120, 200, 255), (190, 130, 255), (255, 90, 170), (255, 70, 50)], k / 7) for k in range(8)]
    far = lamps("count8", hues[:4], [s[:4] for s in seq], 400)
    near = lamps("count4", hues[4:], [s[4:] for s in seq], 400, "low")
    for k, (n, y, r) in enumerate(COUNT):
        t.insert((float(road_x(y)), y), far + k if k < 4 else near + k - 4, "round", r, ring=0, word=str(n), font=E.F5 if r > 6 else E.F3)
    st = lamps("stars", [VI] * 9, [[1 if q in (0, 2, 3, 5, 8, f) else 0 for q in range(9)] for f in (1, 4, 6, 7)], 700)
    for k, p in enumerate(STARS):
        sl = E.bwin([p], 11)
        d = E.sd_circle(E.XM[sl], E.YM[sl], E.T(p), 6.6)
        t.paint(sl, E.aa(d - 1.2), ink), t.paint(sl, E.aa(d), c("night", 0)), t.paint(sl, E.aa(np.abs(d + 0.6) - 0.8), c("wall", 3))
        t.insert(p, st + k, "star", 5.4, ring=0, bezel=False)
    pl = lamps("places", [AM, CY, GN], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 600)
    t.insert((66, 319), pl, "arrow", 5, -90, ring=0), t.insert((239, 319), pl + 1, "arrow", 5, -90, ring=0), t.insert((232, 422), pl + 2, "arrow", 5, -60, ring=0)
    dr = lamps("drops", [AM, AM, AM], [[1, 1, 1], [1, 1, 0.3]], 500, "top")
    for k, y in enumerate((190, 166, 142)):
        keep = t.lab.copy()
        t.drops((18, y), (41, y), 1, lambda q, k=k: 254, depth=4.6)
        t.lab[(t.lab != keep)] = dr + k
    ln = lamps("lanes", [CY, PK], [[1, 0], [0, 1]], 900, "top")
    t.insert((68, 47), ln, "round", 6, ring=0), t.insert((100, 47), ln + 1, "round", 6, ring=0)
    t.zone = "top"
    bz = t.lampset("bump", [(210, 150, 255)], pattern=[[1], [0.35]], ms=350)
    dark["bump"] = ([[(16, 8, 24), (8, 4, 14)]], 1000)
    t.zone = None
    t.bumper(B1, bz(0), 15, "cream", "violet")
    # ---- things that burn, then the storm
    t.fire("barnfire", 52, 80, 304, 42, 8, 4, 3)
    t.zone = "low"
    t.fire("oakfire", 16, 50, 462, 38, 12, 5, 5, ymin=424)
    t.zone = None
    t.compile(False)
    t.bank_fires()
    t.thunder(gain=1.5)
    mask = np.zeros((640, 320), bool)
    mask[:, GL + 3:GR - 2] = True
    mask &= np.hypot(E.XW - B1[0], E.YW - B1[1] * 1.2) > 26.5
    t.cell("cell", CX, 186, 292, 106, 92, NIGHT, mask=mask)
    d1, d2 = led_frames()
    t.display(176, 20, d1)
    t.display(88, 432, d2)
    # ---- weather, last
    rgb = lambda q: tuple(255 * v for v in q)                         # noqa: E731
    nt, sk = [rgb(c("night", i)) for i in range(6)], [rgb(c("sky", i)) for i in range(5)]
    t.rain("rain", E.wwin(16, 200, 304, 424), tones=nt[1:4], tol=9, lanes=120)
    t.zone = "top"
    t.rain("raintop", E.wwin(16, 14, 304, 200), tones=sk[:4], tol=9, lanes=110, seed=3)
    t.zone = "low"
    t.rain("rainlow", E.wwin(16, 424, 304, 612), tones=[rgb(q) for q in (c("grass", 0), c("grass", 1), c("night", 2), c("road", 0))], tol=9, lanes=110, seed=4)
    t.zone = None
    t.bolt("bolt0", (112, 290), (48, 424), 0, 4, tones=nt[1:3], tol=30, branches=2)
    t.bolt("bolt1", (192, 288), (262, 352), 1, 9, tones=nt[1:3], tol=30, branches=2)
    t.zone = "top"
    t.bolt("bolt2", (92, 118), (32, 97), 2, 5, tones=sk[1:3], tol=30)
    t.zone = None
    # ---- the states
    lum = lambda q: 0.3 * q[0] + 0.59 * q[1] + 0.11 * q[2]            # noqa: E731
    t.scene("night", "Night", "You hear it before you see it.")
    t.mood("overhead", "Overhead", "No gap between flash and bang.", lambda q: K.lerp([1.35 * v + 10 for v in q], (150, 120, 255), 0.24),
           [(18, 12, 56), (44, 32, 110), (84, 64, 176), (132, 108, 226), (190, 170, 255), (246, 240, 255)])
    t.mood("blackout", "Blackout", "No lamps at all: the table is only there in flashes.", lambda q: [v * 0.22 for v in q],
           [(1, 1, 5), (3, 3, 10), (7, 6, 20), (13, 11, 32), (22, 18, 46), (38, 32, 66)], runs=dark)
    t.mood("fire", "On fire", "Two strikes stayed.", lambda q: K.lerp([q[0] * 1.35 + 14, q[1] * 1.0 + 3, q[2] * 0.72], (255, 120, 40), 0.06 + 0.0004 * lum(q)),
           [(18, 6, 16), (44, 18, 34), (86, 36, 48), (146, 66, 56), (214, 116, 70), (255, 196, 120)], runs=dict(t.fires))
    t.mood("dawn", "First light", "It has gone.", lambda q: K.lerp([1.1 * v + 30 for v in q], (238, 156, 150), 0.30),
           [(58, 46, 90), (92, 74, 122), (140, 106, 146), (196, 142, 152), (244, 186, 160), (255, 232, 200)])
    t.event("count", "Flash: the count begins", {n: (t.runs[n]["frames"], 120) for n in ("count8", "count4")})
    b = [[1.0 if (f + k) % 2 else 0.1 for k in range(9)] for f in range(10)]
    t.event("bang", "Bang", {"stars": ([[tuple(K.lerp((30, 20, 44), VI, v)) for v in q] for q in b], 70)})
    story(t)
    return t


def story(t):
    t.panel("You cannot see it", "Night over a small town. The storm is up there, turning. You can hear it.", 90, sec=0.1, led=0, ball=[(236, 230, 0), (226, 150, 0.6), (214, 200, 1.3), (200, 288, 2.2)])
    t.panel("Flash", "Lightning! For an instant you see all of it, and one place is lit: that is your shot.", 90, sec=0.64, layers=("lightning",), led=1, ball=[(236, 230, 0), (226, 150, 0.6), (214, 200, 1.3), (200, 288, 2.2)])
    t.panel("Count", "The thunder comes down the road, a lamp a second. Hit the oak before it gets to you.", 300, sec=2.3, led=2, up=("right",), trail=3,
            ball=[(172, 584, 2.0), (66, 452, 2.35), (110, 470, 2.7), (120, 499, 2.9)])
    t.panel("It strikes", "Too slow. What you did not reach is struck, and it burns until it rains.", 262, scene="fire", sec=0.64, layers=("lightning",), led=3, ball=[(120, 330, 0), (128, 400, 1.0), (132, 460, 1.5)])
    t.panel("Hold it", "Nine stars charge the magnet. Hold SPACE and it stops a ball going out.", 440, sec=1.2, led=4, ball=[(262, 470, 0), (271, 528, 0.5), (271, 532, 2.5)])
    t.panel("Put it out", "Rain puts the fires out. You want lightning and you want rain, but not both for long.", 250, sec=0.8, scene="fire", layers=("rain",), led=5, ball=[(150, 300, 0), (160, 380, 0.9), (170, 448, 1.5)])
    for n, y in (("Substation", 0), ("The storm", 110), ("Town and road", 240), ("Home", 440)):
        t.view(n, y)
    t.ball([(295, 590, 0), (295, 130, 0.9), (270, 93, 1.1), (180, 94, 1.4), (130, 40, 1.7), (100, 30, 1.9), (100, 80, 2.2), (150, 200, 3.0), (172, 400, 4.2), (176, 580, 5.0),
            (66, 452, 5.4), (100, 500, 5.8), (118, 583, 6.2), (271, 310, 6.9), (271, 194, 7.2), (271, 330, 8.0), (236, 440, 8.7), (230, 500, 9.1), (182, 584, 9.7),
            (30, 310, 10.5), (30, 200, 10.8), (30, 320, 11.7), (66, 420, 12.4), (74, 500, 12.9), (76, 566, 13.3), (112, 584, 13.7)])


def whole(t, idx, path):
    from PIL import Image
    ims = []
    for lay, sec in (((), 0.3), (("rain",), 0.3), (("lightning",), 0.64), (("rain", "lightning"), 0.64)):
        t.look(idx, path, lay, sec, sx=2)
        ims.append(Image.open(path).copy())
    o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, ims[0].height))
    for k, i in enumerate(ims):
        o.paste(i, (k * (i.width + 8), 0))
    o.save(path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    t = build()
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, "flashbang-story.png"))
    whole(t, idx, os.path.join(out, "flashbang-whole.png"))
