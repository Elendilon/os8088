#!/usr/bin/env python3
"""The Christmas tables' paint kit (a PLANNING file, no asset pipeline): ../surf/surfkit.py plus

FIRELIGHT  t.firelit()    still art (wood, rug, a wall, fur) that flickers as a fire would light it. The texture is kept.
FLAMES     t.flames()     a fire drawn frame by frame; the palette compiler does the rest.
SNOW       t.snowfall()   flakes that fall, over any ground of a few flat tones.
LIGHTS     t.lights()     strings of fairy lights, each with a glow, and FUNCTIONS: the eight on the box.
GLINTS     t.glint()      a band of light that runs over still art along any phase you like: tinsel, silver, glass, gold.

THE BALL is whatever you paint on it: t.ball_map, a 32 x 64 map (pole to pole, round) of four hues; t.ball_hues.
BAUBLE, SPROUT, SNOW and FOIL are ready. It really rolls, and a point of its path may have a fourth number, its RADIUS
in true units (8 is the usual ball). A panel may have more balls (balls=[path, ...]) and things in FRONT of them (front=).

    import xmaskit as X;  S, K, E, C, T = X.S, X.K, X.E, X.C, X.T
    t = X.Yule("name", common, top, low);  t.dress("bauble")
    python3 xmaskit.py SCRATCH        xmaskit-look.png and xmaskit-strip.png: what all of it looks like
"""
import base64
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "surf"))
import surfkit as S  # noqa: E402

T, C, K, E, TAU = S.T, S.C, S.K, S.E, S.TAU
MAPH, MAPW = 32, 64


# ------------------------------------------------------------------ what the ball is made of --
def _grid():
    v, u = np.mgrid[0:MAPH, 0:MAPW]
    return (v + 0.5) / MAPH, (u + 0.5) / MAPW                         # 0..1 pole to pole, 0..1 round


def bauble():
    """Red glass, a cream band with gold diamonds, a gold cap at one pole."""
    v, u = _grid()
    m = np.zeros((MAPH, MAPW), np.uint8)
    m[np.abs(v - 0.5) < 0.17] = 1
    m[np.abs((u * 6) % 1 - 0.5) * 0.30 + np.abs(v - 0.5) < 0.105] = 2
    m[(np.abs(v - 0.5) > 0.17) & (np.abs(v - 0.5) < 0.215)] = 2
    m[v < 0.15] = 2
    m[v > 0.90] = 3
    return m, [(222, 28, 42), (255, 240, 214), (250, 184, 40), (120, 12, 40)]


def sprout():
    """Overlapping leaves with pale veins and a stalk."""
    v, u = _grid()
    m = np.zeros((MAPH, MAPW), np.uint8)
    for k in range(5):
        c = (k + 0.5) / 5
        w = np.abs((u - c + 0.5) % 1 - 0.5)
        edge = 0.105 * np.sin(np.clip(v, 0, 1) * math.pi) ** 0.5
        m[np.abs(w - edge) < 0.016] = 3
        m[(w < 0.011) & (v > 0.12)] = 1
        m[(np.abs(w - (0.86 - v) * 0.16) < 0.010) & (w < edge) & (v > 0.3)] = 1
    m[v > 0.88] = 2
    return m, [(104, 168, 44), (206, 232, 120), (238, 226, 176), (44, 96, 34)]


def snow():
    """Packed snow: lumps and blue hollows, a twig, so that one can see it turn."""
    v, u = _grid()
    n = sum(np.sin(TAU * (a * u + p)) * np.sin(math.pi * b * v + q) for a, b, p, q in
            ((3, 4, 0.1, 0.4), (5, 3, 0.6, 1.1), (2, 6, 0.3, 2.0), (7, 7, 0.8, 0.2)))
    m = np.zeros((MAPH, MAPW), np.uint8)
    m[n < -0.75] = 1
    m[n > 1.35] = 2
    m[(np.abs((u - 0.3) * 1.0 + (v - 0.5) * 0.7) < 0.022) & (np.abs(v - 0.5) < 0.16)] = 3
    return m, [(236, 244, 255), (150, 186, 232), (255, 255, 255), (96, 62, 40)]


def foil():
    """A chocolate in red and gold foil, creased."""
    v, u = _grid()
    m = np.zeros((MAPH, MAPW), np.uint8)
    s = (u * 8 + 0.35 * np.sin(v * 9)) % 2
    m[s < 1] = 1
    m[np.abs(s - 1) < 0.10] = 2
    m[v < 0.10] = 3
    return m, [(214, 24, 44), (250, 186, 44), (255, 244, 196), (120, 66, 28)]


BALLS = dict(bauble=bauble, sprout=sprout, snow=snow, foil=foil)


# ----------------------------------------------------------------- the eight functions on the box --
def functions(nh, np_, frames=24):
    """{name: (pattern(f, hue, phase) -> 0..1, ms)}: f 0..1 round the loop. The box that comes with every string."""
    rnd = S.hash2(np.arange(nh * np_ * 97).reshape(-1), np.zeros(nh * np_ * 97), 7)
    cl = lambda v: max(0.0, min(1.0, v))                                             # noqa: E731
    waves = lambda f, h, p: 0.12 + 0.88 * cl(1.3 - 3.2 * abs((f - p / np_ + 0.5) % 1 - 0.5) * 1.0)       # noqa: E731
    seq = lambda f, h, p: 1.0 if int(f * nh) == h else 0.10                          # noqa: E731
    slo = lambda f, h, p: 0.06 + 0.94 * (0.5 - 0.5 * math.cos(TAU * f))              # noqa: E731
    chase = lambda f, h, p: 1.0 if int(f * np_ * 2) % np_ == p else 0.12             # noqa: E731
    fade = lambda f, h, p: 0.08 + 0.92 * cl(1.5 - 3.0 * abs((f - h / nh + 0.5) % 1 - 0.5))                # noqa: E731
    twinkle = lambda f, h, p: 0.15 if rnd[int(f * frames) // 2 * (nh * np_) + h * np_ + p] < 0.36 else 1.0   # noqa: E731
    out = {"IN WAVES": (waves, 70), "SEQUENTIAL": (seq, 90), "SLO-GLO": (slo, 110), "CHASING": (chase, 60),
           "SLOW FADE": (fade, 120), "TWINKLE": (twinkle, 60), "STEADY ON": (lambda f, h, p: 1.0, 1000)}
    parts = [waves, chase, twinkle, slo]
    out["COMBINATION"] = (lambda f, h, p: parts[int(f * 4) % 4]((f * 4) % 1, h, p), 80)
    return out


class Yule(S.Surf):
    """Yule(name, common, top, low): ramps of up to 48, 16 and 16 colours, as in towerkit. Name one common ramp "wall"."""
    ball_edge = True
    ball_map = None

    def dress(self, kind):
        self.ball_map, self.ball_hues = BALLS[kind]()
        return self

    # -- firelight -----------------------------------------------------------
    def firelit(self, name, sl, mask, strength, n=20, frames=16, ms=90, warm=(1.30, 1.02, 0.72), low=0.80, seed=3, kind="cycle"):
        """Still art that a fire lights. sl: a WORLD window; mask, strength: sl-shaped (strength 0..1, how near the fire).
        Reads what is painted NOW, so call it after the art it lights and after flush_walls(). The art is reduced to n colours
        (textures survive: 16 to 24 is plenty for wood). Brightness wanders as a fire's does, warm when it is bright.
        Neighbouring colours are dithered. One quiet area a fire is right; a whole view flickering is not."""
        m = mask & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0)
        px = E.reduce2(self.rgb)[sl]
        g = np.concatenate([px, 0.55 * np.broadcast_to(np.asarray(strength, np.float32)[..., None], px.shape[:2] + (1,))], -1)
        pts = g[m]
        assert len(pts) > n, "%s: nothing to light" % name
        rng = np.random.default_rng(seed)
        cen = pts[rng.choice(len(pts), n, replace=False)]
        sub = pts[rng.choice(len(pts), min(len(pts), 6000), replace=False)]
        for _ in range(14):
            a = ((sub[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
            cen = np.array([sub[a == k].mean(0) if (a == k).any() else cen[k] for k in range(n)])
        cen = cen[np.lexsort((cen[:, :3] @ [0.3, 0.6, 0.1],))]
        wob = [0.5 + 0.26 * math.sin(TAU * f / frames) + 0.16 * math.sin(TAU * 3 * f / frames + 1.1) +
               0.12 * math.sin(TAU * 5 * f / frames + 2.3) for f in range(frames)]
        fr = []
        for f in range(frames):
            row = []
            for c in cen:
                s = float(np.clip(c[3] / 0.55, 0, 1))
                w = float(np.clip(wob[f], 0, 1))
                k = 1 + s * ((low - 1) + w * (1.28 - low))
                tint = [1 + s * w * (q - 1) for q in warm]
                row.append(tuple(np.clip(c[:3] * 255 * k * np.array(tint), 0, 255)))
            fr.append(row)
        i = self.run(name, n, fr, ms, kind)
        d = (S.bayer(m.shape, sl) - 0.5)[..., None] * 0.045
        q = g + np.concatenate([np.repeat(d, 3, -1), d * 2], -1)
        lab = np.zeros(m.shape, int)
        for r in range(m.shape[0]):
            lab[r] = ((q[r][:, None] - cen[None]) ** 2).sum(-1).argmin(1)
        self.label(sl, m, i + lab)
        return i

    # -- light that runs over still art ---------------------------------------
    def glint(self, name, sl, mask, phase, n=4, nphase=8, ms=70, light=(255, 246, 210), gain=0.85, width=0.16, frames=None, rest=0,
              blend=0.5):
        """A band of light crossing what is painted NOW, along phase (any real numbers; one band per 1.0, moving toward more).
        n shades of the art x nphase places = the colours it costs. rest: frames of stillness after each pass."""
        m = mask & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0)
        px = E.reduce2(self.rgb)[sl]
        lum = px @ np.array([0.3, 0.6, 0.1], np.float32)
        cut = np.quantile(lum[m], np.linspace(0, 1, n + 1)[1:-1])
        lev = np.digitize(lum + (S.bayer(m.shape, sl) - 0.5) * 0.05, cut)
        cen = np.array([px[m & (lev == k)].mean(0) if (m & (lev == k)).any() else (0, 0, 0) for k in range(n)]) * 255
        frames = frames or nphase
        fr = []
        for f in range(frames + rest):
            row = []
            for k in range(n):
                for p in range(nphase):
                    d = abs((f / frames - (p + 0.5) / nphase + 0.5) % 1 - 0.5) if f < frames else 1
                    b = gain * math.exp(-(d / width) ** 2) * (0.45 + 0.55 * k / max(1, n - 1))
                    row.append(tuple(K.lerp(cen[k], light, b)))
            fr.append(row)
        i = self.run(name, n * nphase, fr, ms)
        ph = np.floor(phase * nphase + (S.bayer(m.shape, sl) - 0.5) * blend).astype(int) % nphase
        self.label(sl, m, i + lev * nphase + ph)
        return i

    # -- snow -------------------------------------------------------------------
    def snowfall(self, name, sl, mask, tones, tone, n=12, lanes=60, ms=80, seed=5, flake=(236, 244, 255), size=0.35, drift=5.0, far=0.55):
        """Flakes that fall. tones: 1 to 4 rgb (0..255) of the ground they cross; tone: sl-shaped ints, which tone each pixel is
        (the ground is REPAINTED in those tones: pass flat, sky-like areas). lanes: how many paths. size: the share of big flakes.
        Costs n * len(tones) colours at one write a step for each. A scene may replace the run to stop, thicken or colour the snow
        (snow_frames()). Returns the first index; index = i + tone * n + place."""
        m = mask & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0)
        h, w = m.shape
        i = self.run(name, n * len(tones), self.snow_frames(tones, n, flake, far), ms)
        rng = np.random.default_rng(seed)
        place = np.full((h, w), -1)
        for q in range(lanes):
            x0, big = rng.uniform(0, w), rng.random() < size
            step = rng.uniform(2.2, 3.4) if big else rng.uniform(1.4, 2.2)
            off, a, wl = rng.integers(0, n), rng.uniform(0.4, 1) * drift, rng.uniform(40, 90)
            y = -rng.uniform(0, 30)
            k = int(off)
            while y < h:
                x = int(x0 + a * math.sin(TAU * y / wl)) % w
                yy = int(y)
                for dx, dy in (((0, 0), (1, 0), (0, 1), (1, 1)) if big else ((0, 0),)):
                    if 0 <= yy + dy < h and x + dx < w:
                        place[yy + dy, x + dx] = k % n
                y += step * (1.0 if big else 1.0)
                k += 1
        blank = (np.arange(h)[:, None] * 5 + np.arange(w)[None] * 3) % n
        self.label(sl, m & (place >= 0), i + np.asarray(tone) * n + place)
        for v, c in enumerate(tones):                                 # the ground itself is ordinary art
            up = E.up((m & (np.asarray(tone) == v)).astype(np.uint8)) > 0
            win = (slice(sl[0].start * 2, sl[0].stop * 2), slice(sl[1].start * 2, sl[1].stop * 2))
            self.rgb[win][up] = np.array(c, np.float32) / 255
        del blank
        return i

    @staticmethod
    def snow_frames(tones, n=12, flake=(236, 244, 255), far=0.55, every=1):
        """The frames of a snowfall: one place in n lit, or `every` places of them (2 or 3: a blizzard)."""
        out = []
        for f in range(n):
            out.append([tuple(K.lerp(c, flake, 1.0)) if (k - f) % (n // every) == 0 else
                        tuple(K.lerp(c, flake, far * 0.25)) if (k - f) % (n // every) == n // every - 1 and every > 1 else tuple(c)
                        for c in tones for k in range(n)])
        return out

    # -- fairy lights ------------------------------------------------------------
    def lights(self, name, bulbs, hues, nphase=4, func="IN WAVES", r=2.6, frames=24, glow=5.5, off=0.20, kind="lamp"):
        """bulbs: [(x, line, hue, phase)] or [(x, line, hue, phase, angle)] (angle: where its tip points, 90 is down). Each has a
        bright core (2 colours: glass and highlight share the hue) and a dithered glow. Costs hues x nphase x 2. Wires are yours to paint,
        first. Scenes: t.light_frames(hues, nphase, "CHASING") gives (frames, ms) for the same run."""
        nh = len(hues)
        fr, ms = self.light_frames(hues, nphase, func, frames, off)
        i = self.run(name, nh * nphase * 2, fr, ms, kind)
        cov = self.cover_w()
        for b in bulbs:
            x, y, h, p = b[:4]
            ang = math.radians(b[4] if len(b) > 4 else 90)
            sl = E.wwin(int(x - 9), int(y - 8), int(x + 10), int(y + 9))
            X, Y = E.XW[sl] - x, E.YW[sl] - y * E.ASPECT
            s = X * math.cos(ang) + Y * math.sin(ang)
            q = -X * math.sin(ang) + Y * math.cos(ang)
            d = np.hypot(np.where(s > 0, s / 1.7, s), q * np.where(s > 0, 1 + 0.10 * np.clip(s, 0, 9), 1)) - r
            k = i + (h * nphase + p % nphase) * 2
            free = (cov[sl] < 0.5) & (self.lab[sl] < 1)
            halo = (d < glow) & (np.clip(1 - d / glow, 0, 1) ** 1.6 * 0.8 > S.bayer(X.shape, sl)) & (d >= 0.4)
            self.label(sl, halo & free, k + 1)
            self.label(sl, d < 0.4, k)
        return i

    @staticmethod
    def light_frames(hues, nphase=4, func="IN WAVES", frames=24, off=0.20):
        fn, ms = functions(len(hues), nphase, frames)[func]
        if func == "STEADY ON":
            frames = 1
        elif func == "COMBINATION":
            frames *= 4
        out = []
        for f in range(frames):
            row = []
            for h, c in enumerate(hues):
                for p in range(nphase):
                    b = fn(f / frames, h, p)
                    lit = K.lerp([q * off for q in c], K.lerp(c, (255, 255, 255), 0.38), b)
                    row += [tuple(lit), tuple(K.lerp([q * 0.10 for q in c], [q * 0.62 for q in c], b))]
            out.append(row)
        return out, ms

    # -- flames -------------------------------------------------------------------
    def flames(self, group, x0, x1, base, height, n=24, frames=16, ms=70, seed=1, tongues=6, hot=1.0, over=True, cols=None, free=None):
        """A fire from line `base` up, between x0 and x1. Compiled (t.compile()); one colour is what is behind it."""
        cols = cols or [(60, 10, 8), (168, 30, 10), (240, 92, 14), (255, 168, 34), (255, 232, 120), (255, 255, 228)]
        win = E.mwin(x0 - 6, base - height - 6, x1 + 6, base + 2)
        rng = np.random.default_rng(seed)
        ts = [(x0 + (x1 - x0) * (k + 0.5 + rng.uniform(-0.25, 0.25)) / tongues, rng.uniform(0.62, 1.0), rng.uniform(0, 1), int(rng.choice([1, 2])))
              for k in range(tongues)]
        W = (x1 - x0) / tongues

        def fn(X, Y, k):
            f = k / frames
            up = (base * E.ASPECT - Y) / (height * E.ASPECT)
            v = np.full(X.shape, -1.0, np.float32)
            for x, h, p, r in ts:
                mid = 1 - abs((x - (x0 + x1) / 2) / (x1 - x0) * 1.3)
                hh = h * (0.55 + 0.45 * mid) * (0.86 + 0.14 * math.sin(TAU * (f * r + p)))
                q = np.clip(up / hh, 0, 1.4)
                sway = (3.2 * q ** 1.4) * np.sin(TAU * (f * r + p) - q * 4.2) + 2.0 * q * np.sin(TAU * (2 * f + p) - q * 9)
                half = W * 0.95 * np.sqrt(np.clip(1 - q, 0, 1)) * (0.75 + 0.45 * np.sin(np.clip(q, 0, 1) * math.pi))
                v = np.maximum(v, 1 - np.abs(X - x - sway) / np.maximum(half, 0.01) * np.where(q < 1, 1, 9))
            w = np.clip(v * (1.12 - np.clip(up, 0, 1) * 0.72) * hot * 1.25, 0, 1)
            pos = w * (len(cols) - 1)
            i = np.clip(pos.astype(int), 0, len(cols) - 2)
            c = np.array(cols, np.float32) / 255
            rgb = c[i] + (c[i + 1] - c[i]) * (pos - i)[..., None]
            return rgb, E.aa(-v * 6) * (up > -0.02)
        self.animate(group, win, fn, frames, n, ms, over=over, free=free)

    # -- the ball, any ball ----------------------------------------------------------
    def ball_px(self, R=np.eye(3), r=8.0):
        h = int(math.ceil(r / E.ASPECT))
        q_ = int(math.ceil(r))
        x, y = np.meshgrid(np.arange(-q_, q_) + 0.5, (np.arange(-h, h) + 0.5) * E.ASPECT)
        q = np.hypot(x, y)
        z = np.sqrt(np.clip(r * r - q * q, 0, None))
        n = np.stack([x, y, z], -1) / r
        m = n @ R
        lon = (np.arctan2(m[..., 0], m[..., 2]) / TAU) % 1.0
        lat = np.arccos(np.clip(m[..., 1], -1, 1)) / math.pi
        hue = self.ball_map[np.minimum((lat * MAPH).astype(int), MAPH - 1), np.minimum((lon * MAPW).astype(int), MAPW - 1)]
        lit = n @ np.array([-0.42, -0.62, 0.66])
        s = np.digitize(lit, [0.05, 0.42, 0.95])
        return [(i - q_, j - h, K.BALL0 + int(hue[j, i]) * 4 + int(s[j, i])) for j in range(2 * h) for i in range(2 * q_) if q[j, i] < r]

    def draw_ball(self, buf, x, y, r=8.0, ghost=False):
        a = 0.5 + x * 0.05
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ \
            np.array([[1, 0, 0], [0, math.cos(0.9 + y * 0.04), -math.sin(0.9 + y * 0.04)], [0, math.sin(0.9 + y * 0.04), math.cos(0.9 + y * 0.04)]])
        X0, Y0 = int(round(x)), int(round(y))
        if self.ball_edge and not ghost:
            q = int(math.ceil(r)) + 2
            for j in range(-q, q):
                for i in range(-q, q):
                    d = math.hypot(i + 0.5, (j + 0.5) * E.ASPECT)
                    if r - 0.2 <= d < r + 1.15 and 0 <= X0 + i < 320 and 0 <= Y0 + j < self.h:
                        buf[Y0 + j, X0 + i] = self.ball_dark()
        for i, j, c in self.ball_px(R, r):
            if 0 <= X0 + i < 320 and 0 <= Y0 + j < self.h and not (ghost and (i + j) % 2):
                buf[Y0 + j, X0 + i] = c

    # -- the storyboard: more balls, and things in front of them ---------------------
    def panel(self, *a, balls=(), front=(), **k):
        """As surfkit's, and: balls=[path, ...], more balls; front=[(sprite, dx, dy[, from, to])], drawn OVER the balls."""
        super().panel(*a, **k)
        p = self.panels[-1]
        p["balls"] = [[list(map(float, q)) for q in b] for b in balls]
        p["front"] = [list(c) for c in front]

    @staticmethod
    def on_path(b, u):
        """(x, y, r) at u seconds."""
        g = lambda q: (q[0], q[1], q[3] if len(q) > 3 else 8.0)                       # noqa: E731
        if len(b[0]) < 3:
            return b[0][0], b[0][1], 8.0
        u = min(max(u, b[0][2]), b[-1][2])
        for q, r in zip(b, b[1:]):
            if u <= r[2]:
                f = (u - q[2]) / max(1e-6, r[2] - q[2])
                return tuple(c + (d - c) * f for c, d in zip(g(q), g(r)))
        return g(b[-1])

    def _panel(self, idx, p, sx=2):
        buf = self.with_flippers(idx, p["up"], p["hide"])
        for d in self.leds2:
            buf[d["y"]:d["y"] + 48, d["x"]:d["x"] + 128] = K.LED0 + E.scale_mask(d["frames"][p["led"] % len(d["frames"])], 2, 2)
        b = p["ball"]
        loop = b[-1][2] if b and len(b[0]) > 2 else 2.5
        t = p["sec"] % loop if loop else 0
        cast = [(c,) if isinstance(c, str) else tuple(c) for c in self.cast]
        for c in cast:
            if c[0] not in p["hide"]:
                self.put(buf, *c)
        for c in p["cast"]:
            if len(c) < 5 or c[3] <= t < c[4]:
                self.put(buf, *c[:3])
        for q in list(p["balls"]) + ([b] if b else []):
            for g in range(p["trail"], -1, -1):
                x, y, r = self.on_path(q, t - g * 0.09)
                self.draw_ball(buf, x, y, r, bool(g))
        for c in p["front"]:
            if len(c) < 5 or c[3] <= t < c[4]:
                self.put(buf, *c[:3])
        runs, scenes = self.runs, self.scenes
        self.runs = {k: dict(r, frames=[r["frames"][p["hold"][k] % len(r["frames"])]]) if k in p["hold"] else r for k, r in runs.items()}
        self.scenes = [dict(s, runs={k: dict(r, frames=[r["frames"][p["hold"][k] % len(r["frames"])]]) if k in p["hold"] else r
                                     for k, r in s["runs"].items()}) for s in scenes]
        try:
            return self.picture(buf, p["sec"], p["scene"], p["event"] and (p["event"], p["sec"]), p["top"], sx)
        finally:
            self.runs, self.scenes = runs, scenes

    def put(self, buf, name, dx=0, dy=0):
        s = self.sprites[name]
        h, w = s["px"].shape
        x, y = s["x"] + int(round(dx)), s["y"] + int(round(dy))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(320, x + w), min(self.h, y + h)
        if x1 > x0 and y1 > y0:
            v, q = buf[y0:y1, x0:x1], s["px"][y0 - y:y1 - y, x0 - x:x1 - x]
            v[q > 0] = q[q > 0]

    def save(self, outdir):
        idx = super().save(outdir)
        p = os.path.join(outdir, self.name + ".json")
        doc = json.load(open(p))
        doc["ball_map"] = base64.b64encode(self.ball_map.tobytes()).decode()
        json.dump(doc, open(p, "w"), separators=(",", ":"))
        return idx


# ------------------------------------------------------------------------------ a look at it all --
def planks(X, Y, seed=0, w=26.0, across=False):
    """0..1: dark boards with grain, knots and a gap between them. A start: every table should have better of its own."""
    if across:
        X, Y = Y, X
    k = np.floor(X / w)
    f = X / w - k
    g = S.fnoise(X * 3.2 + k * 31, Y * 0.16 + S.hash2(k, 0 * k, seed) * 90, 7, seed) * 0.5 + 0.5 * S.noise(X * 5, Y * 0.35 + k * 17, 6, seed + 3)
    v = 0.30 + 0.34 * g + 0.16 * (S.hash2(k, 0 * k + 4, seed) - 0.5)
    v = v + 0.16 * np.exp(-((f - 0.06) / 0.03) ** 2)
    return np.where((f < 0.03) | (f > 0.97), 0.02, np.clip(v, 0, 1))


def look(out):
    common = [("black", [(0, 0, 0)]),
              ("wall", [(34, 22, 24), (86, 60, 52), (150, 112, 84), (210, 176, 132), (252, 236, 200)]),
              ("wood", [(26, 12, 10), (48, 22, 14), (74, 36, 20), (104, 54, 28), (138, 78, 40), (174, 108, 58), (208, 146, 86)]),
              ("green", [(8, 30, 22), (14, 54, 34), (26, 84, 46), (58, 124, 62), (118, 170, 88)]),
              ("red", [(70, 8, 18), (128, 14, 28), (190, 28, 38), (238, 78, 62)]),
              ("snow", [(70, 92, 140), (126, 156, 204), (188, 212, 240), (246, 250, 255)]),
              ("night", [(10, 14, 38), (18, 28, 66), (32, 48, 100)])]
    t = Yule("xmaskit", common, height=640).dress("bauble")
    X, Y = E.XM, E.YM
    t.rgb[:] = E.rc("wood", 0.75 * planks(X, Y, 2))
    # a window, a hearth, a garland
    for a, b, c, d in ((16, 14, 112, 108), (196, 96, 308, 186)):
        w = E.mwin(a, b, c, d)
        t.rgb[w] = E.rc("night", np.clip((E.YM[w] / 1.2 - b) / (d - b), 0, 1)) if a < 99 else (0.03, 0.02, 0.02)
    t.flames("fire", 214, 292, 182, 62, n=28, tongues=5)
    t.flush_walls()
    t.compile()
    sl = E.wwin(16, 14, 112, 108)
    tone = np.clip(((E.YW[sl] / 1.2 - 14) / 94 * 3 + (S.bayer(E.XW[sl].shape, sl) - 0.5) * 0.8).astype(int), 0, 2)
    t.zone = "top"
    t.snowfall("snow", sl, np.ones(tone.shape, bool), [(10, 14, 38), (18, 28, 66), (32, 48, 100)], tone, lanes=46)
    t.zone = None
    pts = [(120 + 9 * k, 20 + 14 * math.sin(k / 3.0) ** 2) for k in range(21)]
    t.lights("string", [(x, y + 3, k % 4, k % 3) for k, (x, y) in enumerate(pts)], [(255, 40, 40), (255, 180, 30), (50, 220, 90), (60, 130, 255)], 3)
    sl = E.wwin(0, 0, 320, 200)
    dd = np.hypot(E.XW[sl] - 252, E.YW[sl] - 190)
    t.zone = "top"
    t.firelit("warm", sl, dd < 150, np.clip(1.15 - dd / 150, 0, 1), n=28)
    t.zone = None
    t.panel("The kit", "x", 0, ball=[(40, 150, 0), (150, 160, 1.2)], balls=[[(150, 110, 0, 5.0), (190, 60, 1.2, 14.0)]], sec=0.7)
    idx = t.save(out)
    t._panel(idx, t.panels[0], 4).save(os.path.join(out, "xmaskit-look.png"))
    t.strip(idx, (0, 0.2, 0.4), sx=2, crop=(0, 0, 320, 200)).save(os.path.join(out, "xmaskit-strip.png"))
    from PIL import Image
    im = Image.new("RGB", (4 * 200, 200), (60, 60, 70))
    for k, q in enumerate(BALLS):
        t.dress(q)
        buf = np.zeros((640, 320), np.uint8) + 7
        for j in range(4):
            t.draw_ball(buf, 12 + 10 * (j % 2) * 2.2, 10 + (j // 2) * 16, 8.0)
        im.paste(t.picture(buf, crop=(0, 0, 46, 36), sx=4), (k * 200, 0))
    im.save(os.path.join(out, "xmaskit-balls.png"))


if __name__ == "__main__":
    look(sys.argv[1])
