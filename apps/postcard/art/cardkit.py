#!/usr/bin/env python3
"""cardkit - POSTCARDS' paint kit (docs/POSTCARD-SPEC.md): firekit.py for ONE screen of 320 x 240 SQUARE pixels
at 60 Hz, with the frame, the foil and the greeting that make a picture a card.

    import cardkit as K                         # FIRST of all: it tells firekit.py that this is a card
    from firekit import *                       # the kit itself: read its docstring and every function
    s = K.Card("town", art=110, runs=145)       # 1 + art + runs <= 256. One zone, no camera
    ... paint, animate, snow, clip ...
    s.frame(K.MIDNIGHT)                         # last of the painting: it lies over everything
    s.greeting("Season's Greetings", 160, 30, 24)
    s.script = [...]; s.save()

UNITS ARE PIXELS: a unit is a pixel each way, 0..320 by 0..240. The modules in props/ (hearth, home, town, oak, cast, cutaway: the scenes of an earlier demo, FIRESIDE) paint in units too,
1.2 to a line there and 1 here, so what they paint is as it was, only finer: import them and use their functions. s.oy = 480 makes the
card the 240 units from 480 on, the foot of a painting 720 units tall. Where a module writes `/ 1.2` or `* 1.2` to snap to a line, it snaps to nothing here: fix that in your copy.
A zone= that such a module gives is ignored.
"""
import math
import os
import sys

os.environ["FIREKIT_CARD"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = os.path.join(HERE, "props")
sys.path.append(PROPS)                          # (after the cards' own folder: there is a town.py in each)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import firekit as F  # noqa: E402

assert F.CARD, "import cardkit before firekit"
W, H = 320, 240
EDGE = 9                                        # the frame's width, about: keep what matters inside 12..308 by 12..228

# a frame: the paper, the band between the foils (dark to light), the foil (dark to light)
GOLD = ["#3a1c08", "#7a4410", "#b87a20", "#e6b44c", "#ffe8a0", "#fffbe6"]
SILVER = ["#1c2438", "#46587a", "#8298b8", "#b8cce0", "#e8f4ff", "#ffffff"]
COPPER = ["#34120a", "#74301a", "#b05c30", "#e09460", "#ffd0a0", "#fff4e0"]
CREAM = "#f6ead0"
CRIMSON = dict(paper=CREAM, band=["#3c060c", "#7c1018", "#b02028"], foil=GOLD)
MIDNIGHT = dict(paper="#e8eef6", band=["#080e28", "#142250", "#24407c"], foil=SILVER)
FOREST = dict(paper=CREAM, band=["#06200e", "#10401c", "#1f662c"], foil=GOLD)
PLUM = dict(paper="#f2e6e4", band=["#200a26", "#421a48", "#6a2f68"], foil=COPPER)
TEAL = dict(paper="#ecf2ea", band=["#042024", "#0c4248", "#1c6a6c"], foil=GOLD)
OXBLOOD = dict(paper=CREAM, band=["#26080a", "#541214", "#842420"], foil=COPPER)
FOIL_F, FOIL_N, FOIL_MS = 40, 16, 95


def around(X, Y):
    """0..1, clockwise from the top left corner, along the card's rim."""
    dx, dy = X / W, Y / H
    d = np.stack([Y, W - X, H - Y, X])          # which side is the nearest
    side = d.argmin(0)
    P = 2.0 * (W + H)
    return np.select([side == 0, side == 1, side == 2], [dx * W, W + dy * H, W + H + (1 - dx) * W], 2 * W + H + (1 - dy) * H) / P


def prop(name):
    """A module of props/ under a name of its own: some are called as cards are."""
    import importlib.util
    key = "prop_" + name
    if key not in sys.modules:
        q = importlib.util.spec_from_file_location(key, os.path.join(PROPS, name + ".py"))
        sys.modules[key] = importlib.util.module_from_spec(q)
        q.loader.exec_module(sys.modules[key])
    return sys.modules[key]


class Card(F.Scene):
    def __init__(self, name, art=110, runs=145):
        super().__init__(name, H, split=None, art=art, runs=runs)
        self.views = [("card", 0)]
        self.thrift = 0.03
        self.script = [("wait", 10)]

    # (one zone: whatever a scene's module says)
    def animate(self, group, win, fn, frames, n=16, ms=60, kind="cycle", zone=None, free=None, over=False, seq=None):
        super().animate(group, win, fn, frames, n, ms, kind, None, free, over, seq)

    def snow(self, group, mask, layers=((14, 1, 2.2, 0.9),), n=12, ms=70, zone=None, **k):
        super().snow(group, mask, layers, n, ms, None, **k)

    def frame(self, look=CRIMSON, corners=True):
        """The card's edge: paper, a foil rope, a band, a fine foil line, and its shadow on the picture. The foil gleams all the way round: 16 colours."""
        keep, self.oy = self.oy, 0
        w = self.all
        X, Y = self.grid(w)
        d = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))   # how far in
        # (round corners inside)
        q = F.box(X, Y, 0, 0, W, H, 7.0)
        d = np.minimum(d, -q)
        self.shade(w, 0.55 * np.exp(-np.maximum(d - EDGE, 0) / 2.6) * (d > EDGE - 0.5) + 0.30 * np.exp(-np.maximum(d - EDGE, 0) / 9.0) * (d > EDGE - 0.5))
        u = around(X, Y)
        fib = F.fbm(X, Y, (7, 3), 5, 3) - 0.5
        paper = np.clip(F.rgb8(look["paper"]) * (1.0 + 0.10 * fib[..., None] - 0.10 * (d < 1)[..., None]), 0, 1)
        self.paint(w, paper, d < EDGE)
        band = F.ramp(look["band"], 0.45 + 0.35 * np.sin((d - 5.2) * 1.3) + 0.4 * fib)
        self.paint(w, band, (d >= 4) & (d < 8))
        rope, fine = (d >= 2) & (d < 4), (d >= 8) & (d < EDGE)
        self.paint(w, F.rgb8(look["foil"][0]), F.aa(np.abs(d - 4.4) - 0.2, 0.8) * 0.8)
        self.paint(w, F.ramp(look["foil"], 0.45), rope | fine)
        tie = self.sprigs(look) if corners else np.zeros((H, W), bool)
        self.hide |= F.Scene.down(np.asarray(d < EDGE, np.float32)) > 0.5
        self.hide |= tie
        foil, P = look["foil"], 2.0 * (W + H)

        def gleam(X, Y, k):
            uu = around(X, Y)
            dd = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))
            dd = np.minimum(dd, -F.box(X, Y, 0, 0, W, H, 7.0))
            r = (dd >= 2) & (dd < 4)
            twist = np.mod(uu * P / 5.0 + (dd - 3) * 0.45, 1)
            t = np.where(r, 0.26 + 0.34 * np.sin(math.pi * twist), 0.46)
            g = np.zeros(X.shape, np.float32)
            for j, wide in ((0.0, 0.030), (0.5, 0.022), (0.27, 0.010), (0.79, 0.010)):
                v = np.mod(uu - k / FOIL_F - j + 0.5, 1) - 0.5
                g = np.maximum(g, np.exp(-(v / wide) ** 2))
            return F.ramp(foil, t + 0.62 * g), (r | ((dd >= 8) & (dd < EDGE))).astype(np.float32)
        self.animate("foil", w, gleam, FOIL_F, FOIL_N, FOIL_MS, over=True, free=~tie)
        self.oy = keep

    def sprigs(self, look):
        """Holly in the four corners, over the frame. -> the pixels it has."""
        on = np.zeros((H, W), bool)
        for cx, cy, sx, sy in ((8, 8, 1, 1), (W - 8, 8, -1, 1), (8, H - 8, 1, -1), (W - 8, H - 8, -1, -1)):
            w = self.win(min(cx - 8, cx + 34 * sx), min(cy - 8, cy + 28 * sy), max(cx + 8, cx + 34 * sx), max(cy + 8, cy + 28 * sy))
            X, Y = self.grid(w)
            x, y = (X - cx) * sx, (Y - cy) * sy
            rgb, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
            for ang, ln, tone in ((6, 25, 0.0), (78, 20, -0.06), (40, 18, 0.10)):
                q = math.radians(ang)
                a, b = (x * math.cos(q) + y * math.sin(q)) / ln, -x * math.sin(q) + y * math.cos(q)
                half = 5.2 * np.clip(np.sin(math.pi * np.clip(a, 0, 1)), 0, 1) ** 0.75 * (0.70 + 0.30 * np.abs(np.cos(a * math.pi * 3.5)))
                e = np.where((a > 0) & (a < 1), np.abs(b) - half, 9.0)
                m = F.aa(e - 0.9)[..., None]
                rgb, al = rgb * (1 - m) + F.rgb8("#04140a") * m, np.maximum(al, m[..., 0])
                m = F.aa(e)[..., None]
                c = F.ramp(["#0a3418", "#176030", "#3a9a48", "#90d880"], 0.42 + tone - 0.10 * b * sy + 0.25 * np.exp(-(b / 0.7) ** 2))
                rgb = rgb * (1 - m) + c * m
            for bx, by in ((2.6, 3.0), (7.8, 1.2), (2.2, 8.2)):
                e = np.hypot(x - bx, y - by) - 3.0
                m = F.aa(e - 0.8)[..., None]
                rgb, al = rgb * (1 - m) + F.rgb8("#2c0408") * m, np.maximum(al, m[..., 0])
                m = F.aa(e)[..., None]
                hi = np.hypot(X - (cx + bx * sx) + 0.9, Y - (cy + by * sy) + 1.0)
                c = F.ramp(["#5c0810", "#b01420", "#ec3838", "#ffd8c8"], 1.0 - hi / 4.0)
                rgb = rgb * (1 - m) + c * m
            self.paint(w, rgb, al)
            on[self.small(w)] |= F.Scene.down(al) > 0.4
        return on

    def words(self, text, size, bend=0.0):
        """Coverage of the words, on the master's grid, cropped: from art/words, so that nobody needs the font (Lora Bold Italic, SIL OFL)."""
        p = os.path.join(HERE, "words", "%s-%g-%g.png" % ("".join(c for c in text.lower() if c.isalnum()), size, bend))
        if not os.path.exists(p):
            f = next((os.path.join(d, "Lora-BoldItalic.ttf") for d, _, n in os.walk("/mnt/skills") if "Lora-BoldItalic.ttf" in n), None)
            assert f, "no Lora-BoldItalic.ttf here, and %s is not drawn yet" % p
            k = 4
            fo = ImageFont.truetype(f, int(size * F.SS * k))
            x0, y0, x1, y1 = fo.getbbox(text)
            pad = int(4 * F.SS * k)
            rise = int(abs(bend) * F.SS * k)
            im = Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad + rise), 0)
            ImageDraw.Draw(im).text((pad - x0, pad - y0 + (0 if bend < 0 else rise)), text, font=fo, fill=255)
            a = np.asarray(im, np.float32)
            if bend:                                                 # an arch (bend > 0: the middle higher)
                n = a.shape[1]
                b = np.zeros_like(a)
                for x in range(n):
                    up = int(round((1 - (2 * x / n - 1) ** 2) * bend * F.SS * k))
                    b[:, x] = np.roll(a[:, x], -up)
                a = b
            h, w = a.shape[0] // k * k, a.shape[1] // k * k
            Image.fromarray(np.round(a[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3))).astype(np.uint8)).save(p, optimize=True)
        return np.asarray(Image.open(p), np.float32) / 255

    def greeting(self, text, cx, cy, size=24, foil=GOLD, line="#1a0a10", bend=0.0, glint=True, shadow=0.55):
        """The card's words, centred there, in foil with a dark edge; a glint goes over them now and then: 12 colours. Units of the card (oy or not)."""
        keep, self.oy = self.oy, 0
        m = self.words(text, size, bend)
        h, w = m.shape
        y0, x0 = int(round((cy * F.SS - h / 2) / F.SS)) * F.SS, int(round((cx * F.SS - w / 2) / F.SS)) * F.SS
        a, b, c, d = max(0, -y0), max(0, -x0), min(h, self.H - y0), min(w, self.W - x0)
        m, y0, x0 = m[a:c, b:d], y0 + a, x0 + b
        m = m[:m.shape[0] // 2 * 2, :m.shape[1] // 2 * 2]
        sl = (slice(y0, y0 + m.shape[0]), slice(x0, x0 + m.shape[1]))

        def grow(q, r):
            o = q.copy()
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dy * dy + dx * dx <= r * r + 1:
                        o = np.maximum(o, np.roll(np.roll(q, dy, 0), dx, 1))
            return o
        fat = grow(m, 2)
        self.shade(sl, shadow * np.roll(np.roll(grow(m, 3), 3, 0), 2, 1))
        self.paint(sl, F.rgb8(line), fat)
        n = m.shape[0]
        t = 0.88 - 0.62 * np.arange(n)[:, None] / n + 0.10 * np.sin(np.arange(n)[:, None] / n * 9)
        t = np.broadcast_to(t, m.shape)
        self.paint(sl, F.ramp(foil, t), m)
        full = np.zeros((self.H, self.W), np.float32)
        full[sl] = m
        X0, X1 = x0 / F.SS, (x0 + m.shape[1]) / F.SS
        small = F.Scene.down(full) > 0.35
        self.hide[F.Scene.small(sl)] |= F.Scene.down(np.pad(fat, 0)) > 0.4
        if glint:
            N = 20

            def go(X, Y, k):
                T = np.zeros(X.shape, np.float32)
                T[:] = t[:X.shape[0], :X.shape[1]]
                x = X0 - 30 + (X1 - X0 + 60) * k / N
                g = np.exp(-((X + (Y - cy) * 0.5 - x) / 9.0) ** 2) if k else 0.0
                return F.ramp(foil, T + 0.7 * g), m
            self.animate("glint", sl, go, N, 12, 60, over=True, free=small, seq=list(range(N)) + [0] * 70)
        self.oy = keep

    def save(self, outdir=None):
        doc = super().save(outdir or os.path.join(HERE, "out"))
        n = np.bincount(self.plate.reshape(-1), minlength=256)
        first = 1 + self.nart[0]
        print("  %d%% of the card's pixels are moving colours" % round(100 * n[first:].sum() / n.sum()))
        return doc


if __name__ == "__main__":
    print(__doc__)
