#!/usr/bin/env python3
"""The SUPERCELL tables' paint kit (a PLANNING file, no asset pipeline): ../xmas/xmaskit.py plus

THE STORM, three ways to see it, each a two-axis canvas (place round the storm x its own light): no pixel is ever redrawn.
    t.mothership()  from the side: stacked plates that turn, wide above and narrow below      50 colours
    t.underside()   from straight below: rings, a dark vault in the middle, one bright slot      48 colours
    t.scope()       on a radar: the hook echo under a sweep that goes round                      48 or so
WEATHER. Two LAYERS that go on and off by themselves, over any scene and over each other:
    t.rain()        streaks over ordinary painted floor; off, they are the floor
    t.bolt()        lightning over ordinary painted floor; off, it is the floor. t.thunder() makes the clock they share,
                    and lights the storm from inside and the whole table for an instant
HARDWARE of a real playfield: rail, rubber, post, sling, bumper, insert, drops, star, spinner, plastic, apron, plunger, bottom().

    import stormkit as W;  X, S, K, E, C, T = W.X, W.S, W.K, W.E, W.C, W.T
MOODS. t.mood() makes a scene in another light, weather and storm with it.

    t = W.Storm("name", W.COMMON, W.TOP, W.LOW)
    python3 stormkit.py SCRATCH     stormkit-*.png: what all of it looks like
"""
import base64
import json
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "xmas"))
import xmaskit as X  # noqa: E402

S, T, C, K, E, TAU = X.S, X.T, X.C, X.K, X.E, X.TAU

# art colours to begin from: 48 common, 16 top, 16 low. Change them, keep a ramp called "wall" (rails) and one "floor".
COMMON = [("black", [(0, 0, 0)]),
          ("wall", [(26, 32, 50), (66, 78, 106), (118, 134, 162), (178, 192, 212), (226, 236, 246), (255, 255, 255)]),
          ("floor", [(8, 10, 26), (13, 17, 40), (20, 26, 58), (30, 38, 78), (44, 56, 102)]),
          ("slate", [(38, 46, 66), (60, 74, 98), (90, 108, 134), (134, 154, 178)]),
          ("violet", [(34, 18, 62), (66, 38, 110), (112, 72, 168), (176, 136, 226)]),
          ("teal", [(6, 44, 58), (12, 86, 100), (34, 140, 148), (120, 214, 206)]),
          ("amber", [(76, 34, 12), (146, 72, 18), (222, 128, 28), (255, 190, 66), (255, 236, 160)]),
          ("red", [(72, 10, 22), (142, 20, 32), (214, 44, 44), (255, 116, 92)]),
          ("green", [(10, 46, 34), (24, 96, 54), (84, 162, 78), (182, 222, 120)]),
          ("cream", [(120, 104, 88), (184, 166, 138), (232, 218, 188), (252, 246, 226)]),
          ("wood", [(44, 24, 18), (84, 48, 28), (134, 84, 48), (188, 132, 82)])]
TOP = [("sky", [(16, 18, 48), (34, 34, 78), (66, 54, 110), (118, 78, 124), (188, 110, 116), (244, 164, 108)])]
LOW = [("wheat", [(70, 46, 22), (118, 82, 30), (174, 128, 46), (226, 182, 82)])]


def midpoint(a, b, rng, rough=0.20, depth=5):
    """A jagged line from a to b (true units)."""
    pts = [np.array(a, float), np.array(b, float)]
    amp = math.dist(a, b) * rough
    for _ in range(depth):
        out = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            d = q - p
            n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
            out += [(p + q) / 2 + n * rng.normal(0, 0.5) * amp, q]
        pts, amp = out, amp * 0.52
    return pts


class Storm(X.Yule):
    """Storm(name, common, top, low): towerkit's split palette. Lines 0-199 are "top", 424-639 "low"; between only what is common."""
    ball_edge = True

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.layers = {}                                              # id -> dict(label, runs={run: (frames, ms)}, flash=(gains, ms))
        self.on = ()                                                  # the layers now shown, when LOOKING
        self.floors = []                                              # runs that carry the floor's colours: rain's and bolts'
        self.remade = {}                                              # run -> fn(colour map, storm's stops) -> (its still frames, layer, its layer's frames)
        self.steel()

    # -- the ball: polished steel, as on a real table; dress() still takes the kit's others --------------------
    def steel(self, hues=((214, 226, 240), (92, 112, 150), (255, 255, 255), (36, 42, 66))):
        """A steel ball: a bright sky, a dark horizon band, a glint, so that one can see it roll."""
        v, u = X._grid()
        m = np.zeros((X.MAPH, X.MAPW), np.uint8)
        w = 0.5 + 0.07 * np.sin(TAU * 2 * u) + 0.03 * np.sin(TAU * 5 * u)
        m[np.abs(v - w) < 0.10] = 1
        m[np.abs(v - w) < 0.045] = 3
        m[(np.hypot((u - 0.2) * 2, v - 0.25) < 0.10) | (np.hypot((u - 0.7) * 2, v - 0.78) < 0.08)] = 2
        self.ball_map, self.ball_hues = m, list(hues)
        return self

    # -- layers ----------------------------------------------------------------------------------------------
    def layer(self, lid, label=None, runs=None, flash=None):
        q = self.layers.setdefault(lid, dict(label=label or lid.capitalize(), runs={}, flash=None))
        q["runs"].update(runs or {})
        if flash:
            q["flash"] = flash
        return q

    def palettes(self, sec, scene=None, event=None):
        runs, scenes = self.runs, self.scenes
        over = {}
        for lid in self.on:
            over.update(self.layers[lid]["runs"])
            over.update(self.layers[lid].get("scenes", {}).get(scene, {}))
        fix = lambda k, r: dict(r, frames=over[k][0], ms=over[k][1]) if k in over else r               # noqa: E731
        self.runs = {k: fix(k, r) for k, r in runs.items()}
        self.scenes = [dict(s, runs={k: v for k, v in s["runs"].items() if k not in over}) for s in scenes]
        try:
            out = super().palettes(sec, scene, event)
        finally:
            self.runs, self.scenes = runs, scenes
        for lid in self.on:
            fl = self.layers[lid]["flash"]
            if fl:
                g = fl[0][int(sec * 1000 / fl[1]) % len(fl[0])]
                if g > 0:
                    out = [self.flashed(p, g, self.lifted(z)) for p, z in zip(out, ("top", "low"))]
        return out

    def mood(self, sid, label, note, fn, stops=None, runs=None):
        """A scene in another light. fn: rgb 0..255 -> rgb, for every art colour (skip a colour by its name's index if you like: fn may take
        (rgb, i)). stops: the storm's six colours there. Rain, bolts and the storm follow by themselves, so call it after all of them.
        runs: anything more, as scene()'s; frames of your own runs are yours to map."""
        two = fn.__code__.co_argcount >= 2
        f = lambda c, i=-1: tuple(float(np.clip(v, 0, 255)) for v in (fn(tuple(c), i) if two else fn(tuple(c))))    # noqa: E731
        rr = {}
        for name, make in self.remade.items():
            still, lid, lay = make(f, stops)
            if still:
                rr[name] = still
            if lay:
                self.layers[lid].setdefault("scenes", {}).setdefault(sid, {})[name] = lay
        rr.update(runs or {})
        self.scene(sid, label, note, rr, art=[f(c, i) for i, c in enumerate(E.TABLE[:64])],
                   art_low=[f(c, T.ART + i) for i, c in enumerate(self.low_art)] if self.low_art else None)

    def lifted(self, zone):
        """What a flash lights: the 64 art colours, and the floor's colours that rain and bolts carry (or they would show, dark)."""
        out = list(range(64))
        for n in self.floors:
            r = self.runs[n]
            if r["zone"] in (None, zone):
                out += range(r["start"], r["start"] + r["n"])
        return out

    @staticmethod
    def flashed(p, g, at):
        """Colours lit by a stroke: everything toward a cold white, by how light it is itself."""
        q = p.astype(np.float32).copy()
        a = q[at]
        lum = (a @ np.array([0.3, 0.59, 0.11], np.float32))[:, None] / 255
        q[at] = np.clip(a * (1 + 0.9 * g) + g * lum ** 0.5 * np.array([70, 84, 120], np.float32), 0, 255)
        q[0] = p[0]
        return np.array([E.dac(c) for c in q], np.uint8)

    # -- weather on the floor ----------------------------------------------------------------------------------
    def tones_of(self, sl, tones, tol):
        """Which of `tones` each pixel painted there is near enough to be: 0.., or -1."""
        px = E.reduce2(self.rgb)[sl] * 255
        d = ((px[:, :, None] - np.array(tones, np.float32)[None, None]) ** 2 * np.array([0.6, 1.0, 0.5], np.float32)).sum(-1)
        k = d.argmin(-1)
        return np.where(np.sqrt(d.min(-1)) < tol, k, -1)

    def common_tones(self, sl, mask, n=4, seed=1):
        """The n floor colours that would serve a window's streaks best."""
        px = (E.reduce2(self.rgb)[sl] * 255)[mask & (self.lab[sl] == 0) & (self.cover_w()[sl] < 0.5)]
        px = px[np.random.default_rng(seed).choice(len(px), min(len(px), 8000), replace=False)]
        cen = px[np.argsort(px.sum(1))][np.linspace(0, len(px) - 1, n + 2).astype(int)[1:-1]].astype(np.float32)
        for _ in range(12):
            a = ((px[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
            cen = np.array([np.median(px[a == k], 0) if (a == k).any() else cen[k] for k in range(n)])
        return [tuple(float(v) for v in c) for c in cen]

    def rain(self, name, sl, mask=None, tones=4, n=5, lanes=90, step=7.0, slant=0.22, ms=45, colour=(188, 214, 244), bright=0.55,
             tol=26, seed=2, heavy=False, layer="rain", splash=0.35):
        """Rain over ordinary floor. Off, every streak has the colour of the floor under it; on, one place in n of each streak
        lights and falls. It lands only on pixels near one of the floor's `tones` (a count, or a list of rgb), so inserts, rails and
        toys stay dry and whole. Call it LAST, after flush_walls() and compile(). Costs n x tones colours. Returns the first index."""
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        mask = np.ones((h, w), bool) if mask is None else mask
        if isinstance(tones, int):
            tones = self.common_tones(sl, mask, tones)
        tone = self.tones_of(sl, tones, tol)
        ok = mask & (tone >= 0) & (self.lab[sl] == 0) & (self.cover_w()[sl] < 0.5)
        rng = np.random.default_rng(seed)
        place = np.full((h, w), -1)
        for q in range(lanes):
            x0, off = w * (q + rng.uniform(-0.6, 1.6)) / lanes, rng.uniform(0, n * step)
            long_ = step * rng.uniform(0.45, 1.0)                     # some are nearer, and longer
            y, end = 0, rng.uniform(0.1, 1.2) * h
            while y < h:
                xx, v = int(x0 - slant * y) % w, y + off
                k = int(v / step)
                if v % step < long_:
                    place[y, xx] = k % n
                y += 1
                if y > end:                                           # it lands somewhere, and makes a splash
                    if rng.random() < splash and y < h - 2:
                        for dx, dy in ((-2, 0), (2, 0), (-1, 1), (1, 1), (0, 1), (-3, -1), (3, -1)):
                            if 0 <= xx + dx < w and 0 <= y + dy < h:
                                place[y + dy, xx + dx] = (k + (dy < 0)) % n
                    y += int(rng.uniform(10, 60))
                    end = y + rng.uniform(0.15, 0.9) * h
        still = [[tuple(c) for c in tones for _ in range(n)]]
        i = self.run(name, n * len(tones), still, 1000)
        self.label(sl, ok & (place >= 0), i + np.maximum(tone, 0) * n + place)
        self.layer(layer, runs={name: (self.rain_frames(tones, n, colour, bright, heavy), ms)})

        def again(f, _):
            q = [f(c) for c in tones]
            return ([[c for c in q for _ in range(n)]], 1000), layer, (self.rain_frames(q, n, colour, bright, heavy), ms)
        self.remade[name] = again
        self.floors.append(name)
        self.rains = getattr(self, "rains", {})
        self.rains[name] = (tones, n)
        return i

    @staticmethod
    def rain_frames(tones, n=6, colour=(188, 214, 244), bright=0.55, heavy=False):
        out = []
        for f in range(n):
            row = []
            for c in tones:
                for k in range(n):
                    d = (f - k) % n
                    b = bright if d == 0 else bright * 0.30 if d == 1 else bright * 0.8 if heavy and d == n // 2 else 0
                    row.append(tuple(K.lerp(c, colour, b)))
            out.append(row)
        return out

    def thunder(self, loop=96, ms=40, seed=3, strokes=((10, 0), (44, 1), (74, 2)), gain=0.8):
        """The clock lightning keeps: a loop of `loop` steps of `ms`. strokes: (step, which bolt). Call before bolt()."""
        self.th = dict(loop=loop, ms=ms, strokes=list(strokes))
        g = [0.0] * loop
        for s, _ in strokes:
            for k, v in enumerate((0.55, 1.0, 0.25, 0.75, 0.35, 0.12)):
                g[(s + 5 + k) % loop] = gain * v
        self.layer("lightning", flash=(g, ms))
        return self.th

    def bolt(self, name, a, b, which=0, seed=1, tones=2, tol=40, branches=4, nseg=2, sl=None, colour=(236, 240, 255), glow=(150, 140, 255), wide=1.0, pts=None):
        """A bolt from a to b (x, line) over ordinary floor: the leader feels its way down in nseg steps, the stroke goes back up it, it
        flickers and dies violet. Off it is the floor. Costs (nseg + 1) x tones: a core that comes in nseg lengths, and one glow.
        Like rain it stays off whatever is not floor: choose tones and a way that is clear. Call it LAST."""
        th = self.th
        rng = np.random.default_rng(seed)
        A, B = E.T(a), E.T(b)
        main = [np.array(p) for p in pts] if pts else midpoint(A, B, rng)
        ways = [(main, 1.0, 0.0, 1.0)]
        for _ in range(branches):
            j = int(rng.integers(len(main) // 6, len(main) * 3 // 4))
            p = main[j]
            d = main[min(j + 4, len(main) - 1)] - main[max(j - 4, 0)]
            ang = math.atan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.35, 0.9)
            ln = math.dist(A, B) * rng.uniform(0.16, 0.42)
            q = p + ln * np.array([math.cos(ang), math.sin(ang)])
            ways.append((midpoint(p, q, rng, 0.22, 4), 0.5, j / len(main), min(1.0, j / len(main) + ln / math.dist(A, B))))
        xs = [p[0] for w_, *_ in ways for p in w_]
        ys = [p[1] / E.ASPECT for w_, *_ in ways for p in w_]
        sl = sl or E.wwin(min(xs) - 9, min(ys) - 8, max(xs) + 9, max(ys) + 8)
        XX, YY = E.XW[sl], E.YW[sl]
        core, halo, seg = np.zeros(XX.shape, bool), np.full(XX.shape, 99.0), np.zeros(XX.shape, int)
        for w_, th_, s0, s1 in ways:
            d, s = E.pline_st(XX, YY, [tuple(p) for p in w_])
            L = sum(math.dist(p, q) for p, q in zip(w_, w_[1:]))
            m = d < (0.55 + 0.45 * th_ * wide)
            seg = np.where(m & ~core, np.clip((nseg * (s0 + (s1 - s0) * s / L)).astype(int), 0, nseg - 1), seg)
            core |= m
            halo = np.minimum(halo, d / (0.5 + 0.5 * th_))
        if isinstance(tones, int):
            tones = self.common_tones(sl, halo < 6, tones)
        nt = len(tones)
        tone = self.tones_of(sl, tones, tol)
        ok = (tone >= 0) & (self.lab[sl] == 0) & (self.cover_w()[sl] < 0.5)
        gl = ~core & (halo < 7) & (np.clip(1 - halo / 7, 0, 1) ** 1.5 * 0.85 > S.bayer(XX.shape, sl))
        i = self.run(name, (nseg + 1) * nt, [[tuple(c) for _ in range(nseg + 1) for c in tones]], 1000)
        self.label(sl, ok & core, i + seg * nt + np.maximum(tone, 0))
        self.label(sl, ok & gl, i + nseg * nt + np.maximum(tone, 0))
        at = [s for s, w_ in th["strokes"] if w_ == which]

        def frames(tones):
            fr = []
            for f in range(th["loop"]):
                row = []
                for q in range(nseg + 1):
                    v, c2 = 0.0, colour
                    for s in at:
                        k = (f - s) % th["loop"]
                        if q < nseg:
                            if k < 5:                                 # the leader comes down
                                v = max(v, 0.55 if q <= k * nseg // 5 else 0)
                            elif k < 11:
                                v = max(v, (1.0, 1.0, 0.45, 1.0, 0.8, 0.5)[k - 5])
                            elif k < 15:
                                v, c2 = max(v, 0.42 - 0.1 * (k - 11)), glow
                        elif 5 <= k < 13:
                            v, c2 = max(v, (0.8, 0.9, 0.3, 0.8, 0.5, 0.3, 0.2, 0.1)[k - 5]), glow
                    row += [tuple(K.lerp(c, c2, v)) for c in tones]
                fr.append(row)
            return fr
        self.floors.append(name)
        self.layer("lightning", runs={name: (frames(tones), th["ms"])})

        def again(f, _):
            q = [f(c) for c in tones]
            return ([[c for _ in range(nseg + 1) for c in q]], 1000), "lightning", (frames(q), th["ms"])
        self.remade[name] = again
        return i

    # -- the storm ------------------------------------------------------------------------------------------------
    TEX = [0.05, 0.22, 0.60, 0.95, 0.78, 0.42, 0.12, 0.30, 0.72, 0.55, 0.20, 0.0]

    def cell_frames(self, stops, n=12, nl=4, frames=12, amp=0.34, way=1, flash=None, tex=None, loop=None):
        """The storm's colours: stops (dark to light) x level, and the texture going by. flash: fn(f, place 0..1, level 0..1) -> 0..1,
        what a stroke inside it lights, over `loop` steps."""
        tex = tex or self.TEX
        fr = []
        for f in range(loop or frames):
            row = []
            for p in range(n):
                q = ((p - way * f * n / frames) % n) / n * len(tex)
                a, b = int(q) % len(tex), (int(q) + 1) % len(tex)
                v = tex[a] + (tex[b] - tex[a]) * (q - int(q))
                for j in range(nl):
                    lv = j / max(1, nl - 1)
                    c = K.grad(stops, np.clip(0.04 + lv * 0.80 + (v - 0.42) * amp * (0.45 + 0.75 * lv), 0, 1))
                    if flash:
                        g = flash(f, p / n, lv)
                        c = K.lerp(c, (222, 226, 255), g * (0.35 + 0.65 * lv))
                    row.append(tuple(c))
            fr.append(row)
        return fr

    def inner_light(self, n=12, spots=((8, 0.1, 0.8), (13, 0.55, 0.6), (30, 0.8, 1.0), (52, 0.3, 0.7), (56, 0.45, 1.0), (80, 0.0, 0.9)), every=2):
        """flash= for cell_frames: strokes inside the cloud on thunder()'s clock. `every` of its steps make one of the storm's."""
        loop = self.th["loop"] // every

        def fn(f, p, lv):
            v = 0
            for s, at, g in spots:
                k = (f * every - s) % self.th["loop"]
                d = abs((p - at + 0.5) % 1 - 0.5)
                if k < 10:
                    v = max(v, g * (1.0, 0.5, 0.9, 0.35, 0.15)[k // 2] * math.exp(-(d / 0.20) ** 2))
            return v
        return fn, loop

    NIGHT = [(8, 9, 24), (24, 28, 56), (50, 58, 96), (92, 102, 142), (150, 158, 188), (226, 214, 214)]
    DUSK = [(10, 10, 32), (26, 30, 72), (52, 62, 116), (104, 100, 150), (204, 142, 140), (255, 214, 164)]
    GREEN = [(6, 18, 22), (18, 42, 46), (40, 78, 74), (84, 124, 104), (146, 172, 128), (222, 226, 170)]

    def _cell(self, name, sl, m, ph, lv, stops, n, nl, ms, way):
        fr = self.cell_frames(stops, n, nl, way=way)
        i = self.run(name, n * nl, fr, ms)
        b = S.bayer(m.shape, sl) - 0.5
        b2 = S.bayer((m.shape[0], m.shape[1] + 2), sl)[:, 2:] - 0.5
        p = np.floor(ph * n + b2 * 0.55).astype(int) % n
        q = np.clip(np.floor(lv * (nl - 1) + 0.5 + b * 0.8), 0, nl - 1).astype(int)
        m = m & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0)
        self.label(sl, m, i + p * nl + q)
        lay = lambda q: None                                           # noqa: E731
        if hasattr(self, "th"):
            glow, loop = self.inner_light(n)
            lay = lambda q: (self.cell_frames(q, n, nl, way=way, flash=glow, loop=loop), self.th["ms"] * 2)      # noqa: E731
            self.layer("lightning", runs={name: lay(stops)})
        self.remade[name] = lambda f, q: ((self.cell_frames(q or [f(c) for c in stops], n, nl, way=way), ms), "lightning", lay(q or [f(c) for c in stops]))
        self.cells = getattr(self, "cells", {})
        self.cells[name] = dict(stops=stops, n=n, nl=nl, way=way, ms=ms)
        return i

    # plates: (line of its top, line of its foot, half width at the top, at the foot, how far its front hangs, place it starts at)
    PLATES = [(-0.02, 0.27, 0.93, 1.00, 0.07, 0.0), (0.20, 0.45, 0.86, 0.80, 0.10, 0.35), (0.38, 0.62, 0.68, 0.61, 0.12, 0.7),
              (0.55, 0.79, 0.49, 0.43, 0.14, 0.15), (0.71, 0.98, 0.32, 0.24, 0.17, 0.5)]

    def mothership(self, name, cx, y0, y1, hw, stops=None, plates=None, waves=3.0, sun=-0.75, n=10, nl=5, ms=90, way=1, mask=None, rough=1.0,
                   turn_shear=0.8, tower=58, tower_w=0.86, seed=4, stria=0.20):
        """The storm from the side. cx, half width hw; its plates lie in lines y0 to y1, and a boiling tower `tower` lines high stands on them
        (0: none), tower_w x hw wide. sun: -1 light from the left .. 1 from the right. Paint what is behind it first (sky, t.anvil()).
        Walls painted before flush_walls() cross over it. Returns (first index, the mask, its window)."""
        sl = E.wwin(cx - hw - 10, y0 - tower - 14, cx + hw + 10, y1 + 26)
        XX, YY = E.XW[sl], E.YW[sl] / E.ASPECT
        wob = (S.fnoise(E.XW[sl], E.YW[sl], 26, 5) - 0.5) * 5 * rough
        m = np.zeros(XX.shape, bool)
        ph, lv = np.zeros(XX.shape, np.float32), np.zeros(XX.shape, np.float32)
        H_ = y1 - y0
        rng = np.random.default_rng(seed)
        if tower:                                                     # cauliflower: heads of cloud, the near ones over the far
            heads = []
            for q in range(90):
                f = rng.uniform(0, 1)                                 # 0 at the top, 1 where the plates begin
                wide = hw * tower_w * (0.80 - 0.42 * math.sin(math.pi * min(1, f * 1.1)) + 0.38 * f ** 3)
                a = rng.uniform(-1, 1)
                heads.append((f + 0.25 * (1 - abs(a)) + rng.uniform(-0.1, 0.1), cx + wide * a, y0 + 9 - tower * (1 - f), rng.uniform(0.5, 1) ** 1.3 * 20 * hw / 125 * (1 - 0.35 * abs(a))))
            for _, hx, hy, r in sorted(heads):
                x, y = XX - hx, (YY - hy) * E.ASPECT
                q = np.hypot(x, y) + 1.6 * wob * 0.4
                z = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1))
                lit = (x * sun * 0.62 - y * 0.66) / r + 0.42 * z
                v = np.clip(0.42 + 0.52 * lit + 0.05 * wob, 0.03, 1)
                on = q < r
                m |= on
                lv = np.where(on, v, lv)
                ph = np.where(on, np.arcsin(np.clip((XX - cx) / (hw * 0.8), -1, 1)) / TAU * waves + 0.10 * lit + hy * 0.012, ph)
        for a, b, wa, wb, hang, p0 in reversed(plates or self.PLATES):  # the foot first: each plate overhangs the one below
            ya, yb = y0 + a * H_, y0 + b * H_
            s = np.clip((YY - ya) / (yb - ya), 0, 1)
            for _ in range(3):
                w_ = np.maximum((wa + (wb - wa) * s) * hw + wob * 0.4, 2)
                u = np.clip((XX - cx) / w_, -1, 1)
                s = np.clip((YY + wob * 0.2 - ya - hang * w_ * (np.sqrt(np.clip(1 - u * u, 0, 1)) - 0.55)) / (yb - ya), -0.5, 2)
            lip = np.sqrt(np.clip(1 - (2 * np.clip(s, 0, 1) - 1) ** 2, 0, 1))              # a plate is round at its edge
            inside = (s > 0) & (s < 1) & (np.abs(XX - cx) < w_ * (0.90 + 0.10 * lip))
            under = (s >= 1) & (s < 1.7) & (np.abs(XX - cx) < w_) & m
            lv = np.where(under, lv * (1 - 0.75 * (1.7 - s) / 0.7), lv)      # and shades the one below
            th = np.arcsin(np.clip((XX - cx) / w_, -1, 1))
            limb = 0.40 + 0.62 * np.cos(th - sun * 1.15)
            prof = np.interp(s, [0, 0.10, 0.45, 0.66, 0.80, 0.90, 0.96, 1.0], [0.62, 0.66, 0.34, 0.60, 1.04, 0.86, 0.26, 0.0])      # low light finds the lip
            lines = np.sin(TAU * (s * 3.6 + 0.5 * S.noise(XX, YY, 60, 3))) * stria * (1 - s)             # it was drawn out smooth
            f = th / TAU * waves + p0 + s * turn_shear + 0.22 * (S.fnoise(E.XW[sl], E.YW[sl] * 2, 34, 11) - 0.5)
            v = np.clip((prof + lines) * (0.20 + 0.88 * limb), 0, 1)
            m |= inside
            ph, lv = np.where(inside, f, ph), np.where(inside, v, lv)
        if mask is not None:
            m &= mask[sl]
        return self._cell(name, sl, m, ph, lv, stops or self.NIGHT, n, nl, ms, way), m, sl

    def anvil(self, cx, y, hw, thick=34, ramp="violet", lo=0.2, hi=0.9, lean=0.25, sun=-0.75):
        """The storm's anvil: ice blown out flat along the top of the sky, fibres and all. Still art; paint it before mothership()."""
        sl = E.mwin(cx - hw - 20, y - 6, cx + hw + 20, y + thick * 2 + 6)
        XX, YY = E.XM[sl], E.YM[sl] / E.ASPECT
        u = (XX - cx) / hw
        top = y + 3 * np.sin(XX * 0.05) + 5 * np.abs(u) ** 2
        th = thick * np.clip(1 - np.abs(u - lean * 0.2) ** 2.2, 0, 1) + 14 * np.exp(-(u / 0.6) ** 2)
        s = (YY - top) / np.maximum(th, 0.5)
        fib = S.fnoise(XX * 0.35, YY * 2.3 + 12 * u * u, 9, 21)
        a = np.clip(s * 6, 0, 1) * np.clip((1 - s) * 2.2 + (fib - 0.5) * 2.4, 0, 1) * np.clip((1 - np.abs(u)) * 5, 0, 1)
        v = np.interp(np.clip(s, 0, 1), [0, 0.12, 0.5, 1], [0.95, 1, 0.55, 0.12]) * (0.72 + 0.28 * np.clip(u * sun * 1.4 + 0.5, 0, 1)) + 0.35 * (fib - 0.5)
        self.paint(sl, a, E.rc(ramp, lo + (hi - lo) * np.clip(v, 0, 1)))

    def underside(self, name, cx, cy, r, stops=None, squash=1.0, rings=5, waves=2.0, arms=0.9, vault=0.22, slot=None, n=12, nl=4, ms=80, way=1, hole=None):
        """The storm from straight below: terraces going down to a dark vault. squash < 1 leans it back. slot=(angle in degrees, width):
        a clear notch, left for you to paint. hole: true units in the middle left alone. Returns (first index, mask, window)."""
        sl = E.wwin(cx - r - 4, cy - r / E.ASPECT - 4, cx + r + 4, cy + r / E.ASPECT + 4)
        x, y = E.XW[sl] - cx, (E.YW[sl] - cy * E.ASPECT) / squash
        q = np.hypot(x, y) / r
        th = np.arctan2(y, x)
        w_ = (S.fnoise(E.XW[sl], E.YW[sl], 30, 3) - 0.5)
        q2 = q + 0.035 * w_ + 0.016 * np.sin(3 * th + 7 * q)
        m = q2 < 0.985
        k = np.clip((q2 - vault) / (1 - vault), 0, 0.999) * rings
        s = k - np.floor(k)                                           # 0 at a ring's inner lip, 1 at its outer
        lit = 0.5 + 0.5 * np.cos(th + 2.25)                           # light from the upper left, on lips that face it
        prof = np.interp(s, [0, 0.10, 0.45, 0.82, 0.93, 1.0], [0.02, 0.24, 0.46, 0.74, 1.05, 0.55]) + 0.10 * np.sin(TAU * s * 3)
        v = prof * (0.30 + 0.80 * lit) * (0.60 + 0.55 * q) + 0.12 * (S.fnoise(q * 160 + 9 * w_, th * 26, 13, 5) - 0.5)
        v = np.where(q2 < vault, 0.02 + 0.16 * (q2 / vault) ** 2, v)
        ph = th / TAU * waves - arms * np.log(np.maximum(q, 0.05)) - 0.21 * np.floor(k) + 0.25 * w_
        ph = np.where(q2 < vault, th / TAU * waves - 1.6 * q, ph)
        if hole:
            m &= np.hypot(x, y) > hole
        if slot:
            m &= np.abs((th - math.radians(slot[0]) + math.pi) % TAU - math.pi) * np.hypot(x, y) > slot[1]
        return self._cell(name, sl, m, ph, np.clip(v, 0, 1), stops or self.NIGHT, n, nl, ms, way), m, sl

    DBZ = [(4, 14, 16), (18, 96, 120), (24, 168, 66), (240, 214, 40), (240, 84, 30), (232, 40, 150)]

    def scope(self, name, cx, cy, r, n=16, nl=4, ms=90, squash=1.0, seed=2, cols=None, hook=True):
        """The storm on a radar: echoes in the forecasters' colours, and a sweep that lights them as it passes and lets them fade.
        nl kinds of echo (dark to violent). Costs n x nl."""
        cols = cols or self.DBZ
        sl = E.wwin(cx - r - 2, cy - r / E.ASPECT - 2, cx + r + 2, cy + r / E.ASPECT + 2)
        x, y = (E.XW[sl] - cx) / r, (E.YW[sl] - cy * E.ASPECT) / squash / r
        q, th = np.hypot(x, y), np.arctan2(y, x)
        fr = []
        for f in range(n):
            row = []
            for p in range(n):
                d = ((f - p) % n) / n
                g = 0.26 + 0.74 * math.exp(-d * 3.4)
                for j in range(nl):
                    c = K.grad(cols, j / (nl - 1))
                    row.append(tuple(K.lerp((2, 8, 8), K.lerp(c, (230, 255, 230), 0.35 if d == 0 else 0), g)))
            fr.append(row)
        i = self.run(name, n * nl, fr, ms)
        w_ = S.fnoise(E.XW[sl], E.YW[sl], 24, seed)
        v = 1.15 - 1.5 * np.hypot((x - 0.18) / 1.25, (y + 0.16) / 0.95) + 0.5 * (w_ - 0.5)
        if hook:                                                      # the hook: a tail that curls round the lower left
            hx, hy = x + 0.20, y - 0.28
            hr, ht = np.hypot(hx, hy), np.arctan2(hy, hx)
            v = np.maximum(v, 1.05 - np.abs(hr - 0.22) * 6.5 - 1.2 * np.clip(-(ht + 1.9), 0, 1) - 0.9 * np.clip(ht - 2.4, 0, 1) + 0.3 * (w_ - 0.5))
            v = np.where((hr < 0.13), np.minimum(v, 0.05), v)
        b = S.bayer(x.shape, sl) - 0.5
        lab = np.clip(np.floor(np.clip(v, 0, 1) * (nl - 1) + 0.5 + b * 0.5), 0, nl - 1).astype(int)
        p = np.floor((th / TAU) * n + b * 0.3).astype(int) % n
        m = (q < 1) & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0)
        self.label(sl, m, i + p * nl + lab)
        return i, m, sl

    # -- lamps and inserts ------------------------------------------------------------------------------------------
    def lampset(self, name, hues, on=None, off=0.22, pattern=None, ms=160):
        """n lamps of one colour each and their glow: run of 2n. on: which are lit (indices), or pattern: frames of n brightnesses.
        Returns idx(k) -> the core's index; the ring is that + 1. Cheap way to have many: share one lamp between inserts."""
        n = len(hues)
        pattern = pattern or [[1.0 if on is None or k in on else 0.0 for k in range(n)]]
        fr = [[c2 for k in range(n) for c2 in (tuple(K.lerp([v * off for v in hues[k]], K.lerp(hues[k], (255, 255, 255), 0.18), p[k])),
                                              tuple(K.lerp([v * off * 0.7 for v in hues[k]], [v * 0.62 for v in hues[k]], p[k])))] for p in pattern]
        i = self.run(name, 2 * n, fr, ms, "lamp")
        return lambda k: i + 2 * (k % n)

    def insert(self, c, k, shape="round", r=6.0, angle=-90, ring=1.6, bezel=True, word=None, font=None):
        """A lit insert set flush in the wood at c. shape: round, arrow, star, tri, box (r may be (half w, half h)), drop (a raindrop), bolt.
        k: what lampset() gave for it. angle: where an arrow points (-90 is up the table). Call after the floor is painted."""
        rx, ry = r if isinstance(r, tuple) else (r, r)
        R_ = max(rx, ry)
        sl = E.bwin([c], R_ * 1.7 + 5, "w")
        a = math.radians(angle)
        x, y = E.XW[sl] - c[0], E.YW[sl] - c[1] * E.ASPECT
        u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        if shape == "round":
            d = np.hypot(x, y) - rx
        elif shape == "arrow":
            d = E.sd_poly(u, v, [(R_ * 1.35, 0), (0, R_ * 0.95), (0, R_ * 0.42), (-R_ * 1.15, R_ * 0.42), (-R_ * 1.15, -R_ * 0.42), (0, -R_ * 0.42), (0, -R_ * 0.95)])
        elif shape == "tri":
            d = E.sd_poly(u, v, [(R_ * 1.2, 0), (-R_ * 0.8, R_), (-R_ * 0.8, -R_)])
        elif shape == "star":
            q, th = np.hypot(x, y), np.arctan2(y, x) + math.pi / 2
            f = np.abs(((th * 5 / TAU) % 1) - 0.5) * 2
            d = q - R_ * (0.48 + 0.52 * f ** 1.3)
        elif shape == "drop":
            d = np.minimum(np.hypot(x, y - R_ * 0.25) - R_ * 0.72, E.sd_poly(x, y, [(0, -R_ * 1.25), (R_ * 0.62, -R_ * 0.05), (-R_ * 0.62, -R_ * 0.05)]))
        elif shape == "bolt":
            d = E.sd_poly(x, y, [(R_ * 0.35, -R_ * 1.3), (-R_ * 0.62, R_ * 0.15), (-R_ * 0.05, R_ * 0.15), (-R_ * 0.35, R_ * 1.3), (R_ * 0.66, -R_ * 0.25), (R_ * 0.08, -R_ * 0.25)])
        else:
            d = E.sd_box(x, y, -rx, -ry, rx, ry)
        if bezel:
            bz = (d >= ring) & (d < ring + 1.3)
            gy, gx = np.gradient(d.astype(np.float32), E.ASPECT, 1.0)
            up = (gx * 0.55 + gy * 0.83) < 0
            self.stamp(sl[1].start, sl[0].start, bz & up, E.R["wall"][3])
            self.stamp(sl[1].start, sl[0].start, bz & ~up, E.R["wall"][0])
        self.label(sl, (d < ring) & (d >= 0), k + 1)
        core = d < 0
        self.label(sl, core, k)
        if word:                                                      # lettering printed ON the lens stays dark
            m = E.text_mask(word, font or E.F3)
            x0, y0 = int(round(c[0] - m.shape[1] / 2)), int(round(c[1] - m.shape[0] / 2))
            self.lab[y0:y0 + m.shape[0], x0:x0 + m.shape[1]][m] = 0
            self.stamp(x0, y0, m, (0.02, 0.02, 0.05))

    # -- hardware --------------------------------------------------------------------------------------------------------
    def rail(self, pts, r=2.2, ramp="wall", smooth=0):
        """A chromed wire or steel rail along (x, line) points: solid. Drawn by flush_walls()."""
        p = [E.T(q) for q in pts]
        if smooth:
            p = E.fillet(p, smooth)[0]
        sl = E.bwin([(a, b / E.ASPECT) for a, b in p], r + 6)
        self.metal(sl, E.sd_pline(E.XM[sl], E.YM[sl], p) - r, ramp=ramp, bevel=max(1.2, r * 0.8), top=0.72)

    def rubber(self, pts, r=1.7, ramp="red", v=0.72):
        """A rubber ring stretched round posts."""
        p = [E.T(q) for q in pts]
        sl = E.bwin(pts, r + 5)
        d = E.sd_pline(E.XM[sl], E.YM[sl], p) - r
        self.paint(sl, 0.5 * np.clip(1 - d / 3.5, 0, 1), (0, 0, 0.02))
        self.paint(sl, E.aa(d - 0.7), (0, 0, 0.02), cover=True)
        self.paint(sl, E.aa(d), C.shade(d, r, ramp, v), cover=True, wall=True)

    def post(self, p, r=3.4, ramp="red", cap="wall"):
        """A post with a rubber round it and a steel nut on top."""
        sl = E.bwin([p], r + 6)
        XX, YY = E.XM[sl], E.YM[sl]
        c = E.T(p)
        d = E.sd_circle(XX, YY, c, r)
        self.paint(sl, 0.55 * np.clip(1 - E.sd_circle(XX, YY, (c[0] + 1.5, c[1] + 2), r) / 3, 0, 1), (0, 0, 0.02))
        self.paint(sl, E.aa(d - 0.8), (0, 0, 0.02), cover=True)
        self.paint(sl, E.aa(d), C.shade(d, 1.8, ramp, 0.62), cover=True, wall=True)
        e = E.sd_circle(XX, YY, c, r * 0.52)
        self.paint(sl, E.aa(e), C.shade(e, 1.2, cap, 0.86), cover=True)

    def plastic(self, pts, ramp="teal", v=0.5, art=None, alpha=0.93, round_=3.0, screws=(), edge=True):
        """A printed plastic: a shaped sheet on posts over the playfield, glossy, with a bright cut edge. pts: its corners. art:
        fn(X, Y, d) -> rgb for what is printed on it. It is above the floor: the ball never goes there (put rubber and posts round it)."""
        p = [E.T(q) for q in pts]
        sl = E.bwin(pts, 12)
        XX, YY = E.XM[sl], E.YM[sl]
        d = E.sd_poly(XX, YY, p) - round_ + 0
        self.paint(sl, 0.6 * np.clip(1 - (E.sd_poly(XX - 3, YY - 4.5, p) - round_) / 5, 0, 1), (0, 0, 0.02))
        g = E.rc(ramp, v + 0.10 * np.sin((XX + YY) * 0.05)) if art is None else art(XX, YY, d)
        gloss = np.clip(1 - np.abs((XX * 0.8 + YY * 0.6) % 74 - 20) / 9, 0, 1) * 0.12
        self.paint(sl, E.aa(d - 0.8), (0, 0, 0.02), cover=True, wall=True)
        self.paint(sl, E.aa(d) * alpha, np.clip(np.asarray(g) + gloss[..., None], 0, 1), cover=True, wall=True)
        if edge:
            self.paint(sl, E.aa(np.abs(d + 1.1) - 0.55) * 0.75, E.R["wall"][4], cover=True)
        for q in screws:
            self.screw(q, 2.4, "wall", 0.6, cover=True)

    def sling(self, tri, lamp=None, ramp="violet", rubber="red", v=0.45):
        """A slingshot: three posts, a rubber, a plastic; its long face is tri[0]-tri[1]. lamp: an index for the bolt in it."""
        c = [sum(q[k] for q in tri) / 3 for k in (0, 1)]
        inn = [(q[0] + (c[0] - q[0]) * 0.16, q[1] + (c[1] - q[1]) * 0.16) for q in tri]
        self.rubber(list(tri) + [tri[0]], ramp=rubber)
        self.plastic(inn, ramp, v, round_=1.0)
        for q in tri:
            self.post(q, 3.6, rubber)
        if lamp is not None:
            w = [math.dist(E.T(tri[(i + 1) % 3]), E.T(tri[(i + 2) % 3])) for i in range(3)]
            q = [sum(w[i] * tri[i][k] for i in range(3)) / sum(w) for k in (0, 1)]
            self.insert(q, lamp, "bolt", 6.5, ring=1.0, bezel=False)

    def bumper(self, c, k, r=15.0, cap="cream", ring="red", word=None, art=None):
        """A pop bumper seen from above: skirt, steel ring, a lit cap with a star on it. k: a lampset() index: its light."""
        sl = E.bwin([c], r + 9)
        XX, YY = E.XM[sl], E.YM[sl]
        p = E.T(c)
        x, y = XX - p[0], YY - p[1]
        q, th = np.hypot(x, y), np.arctan2(y, x)
        self.paint(sl, 0.6 * np.clip(1 - (np.hypot(x - 3, y - 4.5) - r) / 5, 0, 1), (0, 0, 0.02))
        self.paint(sl, E.aa(q - r - 0.8), (0, 0, 0.02), cover=True)
        self.paint(sl, E.aa(q - r), C.shade(q - r, 2.2, "wall", 0.66 + 0.16 * np.cos(2 * th + 1.4)), cover=True, wall=True)
        self.paint(sl, E.aa(q - r * 0.80), (0, 0, 0.03), cover=True)
        self.paint(sl, E.aa(q - r * 0.74), C.shade(q - r * 0.74, 2.5, ring, 0.6), cover=True)
        self.paint(sl, E.aa(q - r * 0.60), C.shade(q - r * 0.60, 1.4, cap, 0.74), cover=True)
        ws = E.bwin([c], r + 3, "w")
        X2, Y2 = E.XW[ws] - c[0], E.YW[ws] - c[1] * E.ASPECT
        q2, th2 = np.hypot(X2, Y2), np.arctan2(Y2, X2)
        f = np.abs(((th2 * 8 / TAU) % 1) - 0.5) * 2
        ray = (q2 < r * 0.72) & (q2 > r * 0.60)
        star = q2 < r * (0.24 + 0.24 * f)
        self.label(ws, ray, k + 1)
        if art is None:
            self.label(ws, star, k)
        if word:
            m = E.text_mask(word, E.F3)
            x0, y0 = int(round(c[0] - m.shape[1] / 2)), int(round(c[1] - m.shape[0] / 2))
            self.lab[y0:y0 + m.shape[0], x0:x0 + m.shape[1]][m] = 0
            self.stamp(x0, y0, m, (0.03, 0.03, 0.07))

    def drops(self, a, b, n, idx, words=None, depth=5.0, hot=None):
        """A bank of n drop targets from a to b, seen from above and in front: a face each (lamp idx(k)), a dark slot under them.
        Lit = standing. A knocked-down one is its lamp's dark. Vertical banks work too."""
        A, B = E.T(a), E.T(b)
        L = math.dist(A, B)
        ux, uy = (B[0] - A[0]) / L, (B[1] - A[1]) / L
        sl = E.bwin([a, b], depth + 6)
        s = (E.XM[sl] - A[0]) * ux + (E.YM[sl] - A[1]) * uy
        q = -(E.XM[sl] - A[0]) * uy + (E.YM[sl] - A[1]) * ux
        box = np.maximum(np.maximum(-s - 2, s - L - 2), np.abs(q) - depth)
        self.paint(sl, 0.5 * np.clip(1 - box / 4, 0, 1), (0, 0, 0.02))
        self.paint(sl, E.aa(box), C.shade(box, 1.5, "wall", 0.22), cover=False, wall=True)
        ws = E.bwin([a, b], depth + 4, "w")
        s = (E.XW[ws] - A[0]) * ux + (E.YW[ws] - A[1]) * uy
        q = -(E.XW[ws] - A[0]) * uy + (E.YW[ws] - A[1]) * ux
        w_ = L / n
        for k in range(n):
            u = s - (k + 0.5) * w_
            face = (np.abs(u) < w_ / 2 - 0.9) & (np.abs(q) < depth - 1.4)
            lip = (np.abs(u) < w_ / 2 - 0.9) & (np.abs(q) < depth - 1.4) & (q > depth - 3.2)
            self.label(ws, face & ~lip, idx(k))
            self.label(ws, lip, idx(k) + 1)
            if words:
                m = E.text_mask(words[k], E.F3)
                px, py = A[0] + ux * (k + 0.5) * w_, (A[1] + uy * (k + 0.5) * w_) / E.ASPECT
                x0, y0 = int(round(px - m.shape[1] / 2)), int(round(py - m.shape[0] / 2))
                self.lab[y0:y0 + m.shape[0], x0:x0 + m.shape[1]][m] = 0
                self.stamp(x0, y0, m, (0.03, 0.03, 0.06))

    def star(self, c, k, r=5.5):
        """A star rollover button: a steel ring, a lit star."""
        sl = E.bwin([c], r + 5)
        d = E.sd_circle(E.XM[sl], E.YM[sl], E.T(c), r)
        self.paint(sl, E.aa(d - 1.6), E.R["wall"][0])
        self.paint(sl, E.aa(np.abs(d - 0.7) - 0.8), E.R["wall"][4])
        self.insert(c, k, "star", r - 0.6, ring=0.0, bezel=False)

    def bottom(self, lamps=None, y=520, out=(16, 284), inn=(44, 256), piv=(104, 196), pivy=592, apron="slate", plunger=True, ramp="red", sling_ramp="violet",
               kick=None):
        """A classic foot: side walls, outlanes, inlanes, a pair of slings, inlane guides down to the flippers, an apron with two cards and a
        plunger lane at the right. y: where the lanes begin. Sets t.flippers. Move or replace any of it: it is a start, not a rule."""
        l, r = out
        a, b = inn
        self.rail([(l, y - 60), (l, 606), (l + 6, 616)], 2.4)
        self.rail([(r, y - 60), (r, 606), (r - 6, 616)], 2.4)
        self.rail([(a, y), (a, pivy - 30), (piv[0] - 8, pivy - 6)], 2.2, smooth=9)
        self.rail([(b, y), (b, pivy - 30), (piv[1] + 8, pivy - 6)], 2.2, smooth=9)
        d = 18
        self.sling([(a + d, y - 2), (piv[0] - 4, pivy - 38), (a + d, pivy - 50)], lamps, sling_ramp, ramp)
        self.sling([(b - d, y - 2), (piv[1] + 4, pivy - 38), (b - d, pivy - 50)], lamps, sling_ramp, ramp)
        mid = (piv[0] + piv[1]) / 2
        self.flippers = [dict(key="left", piv=(piv[0], pivy), len=38, rest=26, up=-28, r0=6.4, r1=4.0, rubber=ramp, ramp="cream"),
                         dict(key="right", piv=(piv[1], pivy), len=38, rest=154, up=208, r0=6.4, r1=4.0, rubber=ramp, ramp="cream")]
        for sx in (0, 1):                                             # the apron: two sheets of steel and the drain between them
            q = [(l + 2, 612), (mid - 26, 632), (mid - 26, 640), (l - 2, 640)] if not sx else [(r - 2, 612), (mid + 26, 632), (mid + 26, 640), (r + 2, 640)]
            sl = E.bwin(q, 6)
            dd = E.sd_poly(E.XM[sl], E.YM[sl], [E.T(p) for p in q])
            self.plate(sl, dd, apron, 0.62, 1.6, finish="grain", wall=True)
        if plunger:
            self.rail([(306, 300), (306, 640)], 2.2)
            sl = E.mwin(r + 3, 330, 304, 640)
            self.paint(sl, 0.55 * np.ones(E.XM[sl].shape), (0, 0, 0.03))
            self.coil(((r + 306) / 2, 604), ((r + 306) / 2, 636), 5.5, 8)
        return self

    # -- the storyboard, with weather ---------------------------------------------------------------------------------------
    def panel(self, *a, layers=(), **k):
        super().panel(*a, **k)
        self.panels[-1]["layers"] = list(layers)

    def _panel(self, idx, p, sx=2):
        keep, self.on = self.on, tuple(p.get("layers", ()))
        try:
            return super()._panel(idx, p, sx)
        finally:
            self.on = keep

    def look(self, idx, path, layers=(), sec=0.0, scene=None, sx=3, tops=None, event=None):
        """The whole table, flippers in, with weather on."""
        keep, self.on = self.on, tuple(layers)
        try:
            if tops:
                self.framings(idx, path, tops, sec, scene, sx, event, cols=len(tops))
            else:
                self.picture(self.with_flippers(idx), sec, scene, event and (event, sec), sx=sx).save(path)
        finally:
            self.on = keep

    def save(self, outdir):
        idx = super().save(outdir)
        p = os.path.join(outdir, self.name + ".json")
        doc = json.load(open(p))
        raw = lambda f: base64.b64encode(np.array([E.dac(c) for c in np.clip(np.array(f, np.float32), 0, 255)], np.uint8).tobytes()).decode()  # noqa: E731
        doc["floors"] = self.floors
        pack = lambda rs: {n: dict(ms=ms, frames=[raw(f) for f in fr]) for n, (fr, ms) in rs.items()}            # noqa: E731
        doc["layers"] = {k: dict(label=q["label"], flash=q["flash"] and dict(gains=[round(g, 3) for g in q["flash"][0]], ms=q["flash"][1]),
                                 runs=pack(q["runs"]),
                                 scenes={z: pack(r) for z, r in q.get("scenes", {}).items()}) for k, q in self.layers.items()}
        json.dump(doc, open(p, "w"), separators=(",", ":"))
        for z in ("top", "low"):
            r = 0
            for n, q in self.runs.items():
                if q["zone"] in (None, z):
                    fr, ms = next((lay["runs"][n] for lay in self.layers.values() if n in lay["runs"]), (q["frames"], q["ms"]))
                    r += q["n"] * 1000 / ms if len(fr) > 1 and q["kind"] != "state" else 0
            print("  with ALL its weather on, camera at the %s: %.0f writes a frame" % (z, r / 35))
        return idx


def look(out):
    for view in ("mothership", "underside", "scope"):
        t = Storm("stormkit-" + view, COMMON, TOP, LOW)
        XX, YY = E.XM, E.YM
        t.rgb[:] = E.rc("floor", np.clip(0.30 + 0.5 * (S.fnoise(XX, YY, 70, 2) - 0.5) + 0.35 * np.exp(-((YY / 1.2 - 300) / 150) ** 2), 0, 1))
        t.thunder()
        if view == "mothership":
            t.anvil(160, 164, 160, 30, "slate", 0.1, 0.95)
            t.mothership("cell", 160, 232, 366, 132, t.DUSK)
        elif view == "underside":
            t.underside("cell", 160, 290, 112)
        else:
            t.scope("cell", 160, 290, 108, n=12)
        L = t.lampset("lamps", [(255, 190, 60), (90, 220, 255), (255, 80, 70), (150, 255, 120)], pattern=[[1, 0, 1, 0], [0, 1, 1, 0], [0, 1, 0, 1], [1, 0, 0, 1]])
        t.bumper((92, 130), L(0))
        t.bumper((228, 130), L(1))
        t.bumper((160, 90), L(2))
        for k, s in enumerate(("round", "arrow", "star", "tri", "drop", "bolt")):
            t.insert((60 + 40 * k, 430), L(k), s, 7)
        t.drops((22, 210), (22, 280), 5, L)
        t.star((40, 170), L(1))
        t.bottom(L(0))
        t.rail([(16, 460), (16, 70), (60, 14), (250, 14), (306, 70), (306, 300)], 2.4, smooth=50)
        t.flush_walls()
        t.compile()
        t.rain("rain", E.wwin(0, 0, 320, 640), lanes=150)
        t.bolt("bolt0", (120, 372), (70, 470), 0, 4)
        t.bolt("bolt1", (190, 372), (236, 480), 1, 9)
        t.scene("dusk", "As it is", "")
        t.mood("green", "Green sky", "", lambda c: K.lerp(c, (40, 120, 90), 0.35), t.GREEN)
        t.panel("The kit", "x", 200, ball=[(60, 380, 0), (100, 440, 1)], sec=0.6, layers=("rain", "lightning"))
        idx = t.save(out)
        t.look(idx, os.path.join(out, t.name + "-off.png"), (), 0.3, sx=2)
        t.look(idx, os.path.join(out, t.name + "-green.png"), ("rain", "lightning"), 0.63, "green", sx=2)
        t.look(idx, os.path.join(out, t.name + "-on.png"), ("rain", "lightning"), 0.63, sx=2)


if __name__ == "__main__":
    look(sys.argv[1])
