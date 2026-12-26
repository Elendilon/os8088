#!/usr/bin/env python3
"""THE TOYSHOP WINDOW - a card of POSTCARDS (docs/POSTCARD-SPEC.md; ARTISTS.md here).

    python3 toyshop.py          paints, compiles, writes out/toyshop.json and out/toyshop.png

An old bow window on a snowy evening. What moves in it by palette:
  turn       the carousel's top, its boards, its drum and glass, the lamps of its fringe: FR frames, one horse's place in the round
  light      what its glasses throw, going round the shop's walls, with the same clock
  snowlight  the window's light on the snow outside, the horses' shadows going through it, with the same clock
  wheel      the big wheel's spokes and lamps, and the spinning top
  bulbs      a slow wave through the lights in the garland, which light the needles, the wood and the snow about them
  snow       three depths of it, one run
The near horses, the train, the toys, the children and the dog with the robin are clips.
WHAT KEEPS IT CRISP: things that turn are drawn at whole pixels (snap) in few flat tones (facing), so that there are few histories.
"""
import math
import os

import cardkit as K
import numpy as np
import firekit as F
from firekit import aa, box, circle, curve, cut, ellipse, fbm, lerp, line, melt, noise, poly, ramp, relief, rgb8, seg, smooth, steps, taper, turned, union
import home as HM
from home import blob, figure, stroke_

TAU = 2 * math.pi
FR = 24                                          # frames of the clockwork: one horse gives way to the next
MS = 90

# ------------------------------------------------------------------------------------------- colours, dark to light --
GREEN = ["#020c10", "#06201f", "#0c3a34", "#185a4a", "#3a8a68", "#8cccA0"]
NIGHT = ["#070a24", "#121c4c", "#24387c", "#466ab0", "#86a8dc", "#c8dcf6", "#f4faff"]
AMBER = ["#240808", "#5a1e0a", "#9a4410", "#d47e1c", "#f8b840", "#ffe48c", "#fffbe0"]
RED = ["#2a0410", "#66081a", "#a81824", "#dc3a30", "#fa7a50", "#ffc090"]
CREAM = ["#5a2c24", "#a0683c", "#dca464", "#f8d898", "#fff2cc", "#fffdf2"]
GOLD = ["#301006", "#743a08", "#b87414", "#eaac2c", "#ffdc68", "#fffad0"]
BLUE = ["#080c2c", "#142a62", "#2450a0", "#4888d4", "#90c4f4", "#dcf2ff"]
TEAL = ["#041a24", "#0a4048", "#18706c", "#40a890", "#98dcb4", "#e4ffe0"]
PINK = ["#4a1028", "#8e2c48", "#cc5870", "#f294a0", "#ffccc8", "#fff0ea"]
BROWN = ["#1c0a08", "#44200e", "#7a4218", "#b06c2c", "#dca054", "#f8d494"]
SKIN = ["#5c1c1c", "#a84a34", "#e0805a", "#fab484", "#ffdcac", "#fff2d4"]
FIR = ["#020e10", "#08261c", "#10422a", "#226a38", "#4c9a48", "#a4d070"]
IRON = ["#04060e", "#0e1220", "#222a3e", "#46526c", "#8494ac", "#ccd8e8"]
INK = (0.055, 0.02, 0.055)

# --------------------------------------------------------------------------------------------- the place of things --
CX = 140.0
POSTS = [23, 50, 94, 186, 230, 257]              # the bow's lights lie between these
HALF = 117.0


def bow(X):
    """How near the bow comes to us there: 1 in its middle, 0 at its ends."""
    return np.sqrt(np.clip(1 - ((X - CX) / (HALF + 6)) ** 2, 0, 1))


def top(X):
    return 56.0 - 6.0 * bow(X)


def bar(X):
    return 74.0 - 3.6 * bow(X)


def sill(X):
    return 163.0 + 6.0 * bow(X)


class Shop(K.Card):
    """A Card that remembers what lay under a thing that moves, and what came to lie over it."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.wait = []
        self.veil = None                         # what the panes do to everything behind them: (times, plus)

    def fig(self, bb, parts, light=None, a=1.0, **k):
        """parts(X, Y) -> figure()'s list, painted in the window bb, times light(X, Y) if there is one."""
        w = self.win(*bb)
        X, Y = self.grid(w)
        rgb, al = figure(parts(X, Y), X, Y, **{**dict(outline=0.7, line_=INK), **k})
        self.paint(w, rgb if light is None else tint(rgb, light(X, Y)), al * a)

    def alive(self, group, bb, fn, n=16, frames=FR, ms=MS, **k):
        """fn(X, Y, f) -> (rgb, alpha), painted now as it is in frame 0, and animated - where nothing comes to lie over it later."""
        w = self.win(*bb)
        X, Y = self.grid(w)
        under = self.rgb[w].copy()
        rgb, al = fn(X, Y, 0)
        self.paint(w, rgb, al)
        now = self.rgb[w].copy()
        for q in self.wait:                      # what it covers is still, though it should have the same colour
            q[-1][w] |= np.broadcast_to(al, X.shape) > 0.3

        def over(X, Y, f):
            rgb, al = fn(X, Y, f)
            al = np.clip(np.broadcast_to(np.asarray(al, np.float32), X.shape), 0, 1)[..., None]
            return under * (1 - al) + np.asarray(rgb, np.float32) * al, np.ones(X.shape, np.float32)
        self.wait.append((group, w, over, now, n, frames, ms, k, np.zeros((self.H, self.W), bool)))

    def through(self, rgb, w):
        return rgb if self.veil is None else rgb * self.veil[0][w] + self.veil[1][w]

    def wake(self, order, also=None):
        """Everything is painted: hand the kit what moves, group by group."""
        for g in order:
            for group, w, fn, now, n, frames, ms, k, under in self.wait:
                if group == g:
                    free = np.zeros((self.h, 320), bool)
                    free[self.small(w)] = self.down(np.abs(self.rgb[w] - self.through(now, w)).max(-1)) < 0.012
                    free &= self.down(under) < 0.3
                    if also is not None:
                        free &= also

                    def seen(X, Y, f, fn=fn, w=w):
                        rgb, al = fn(X, Y, f)
                        return self.through(rgb, w), al
                    self.animate(group, w, seen, frames, n, ms, free=free, **k)


def snap(X, Y):
    """The middle of the pixel a sample is in: what is drawn from these has no half tones at its edges, so few histories."""
    return np.floor(X) + 0.5, np.floor(Y) + 0.5


def whole(rgb, al):
    """(rgb, alpha) as whole pixels: each all there or not at all, so a thing that is redrawn looks the same wherever it goes."""
    h, w = al.shape
    a = al.reshape(h // 2, 2, w // 2, 2)
    c = (rgb.reshape(h // 2, 2, w // 2, 2, 3) * a[..., None]).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1e-6)[..., None]
    return c.repeat(2, 0).repeat(2, 1), (a.mean((1, 3)) > 0.5).astype(np.float32).repeat(2, 0).repeat(2, 1)


def tint(rgb, k):
    """Light k (0 dark .. 1 as painted .. 1.4) of a warm lamp: the dark goes to red-brown, never to grey."""
    k = np.asarray(k, np.float32)[..., None]
    lo = rgb * np.array([0.62, 0.40, 0.42], np.float32) + np.array([0.035, 0.008, 0.02], np.float32)
    q = lo + (rgb - lo) * k
    return np.clip(q / (1 + 0.25 * np.maximum(q - 0.8, 0)), 0, 1)


def inside(X, Y):
    """The lamps' light in the window: the carousel is where it comes from."""
    return np.clip(0.22 + 0.90 * np.exp(-((X - CX) / 74.0) ** 2 - ((Y - 108) / 52.0) ** 2), 0, 1.15)


# ------------------------------------------------------------------------------------------------- the street --
STREET = ["#0a1040", "#182868", "#2c4694", "#6086cc"]             # the street is of four blues and what lies between them is dithered: snow can fall before all of it


def blues(X, Y, t):
    """t 0..3 through STREET, by the ordered dither."""
    X, Y = snap(X, Y)
    return np.stack([rgb8(c) for c in STREET])[np.clip(np.floor(t + 0.5 + 0.98 * bayer(X, Y)), 0, 3).astype(int)]


def street(s):
    w = s.win(262, 0, 320, 240)
    X, Y = s.grid(w)
    P = snap(X, Y)
    s.paint(w, blues(X, Y, np.clip((P[1] - 24) / 62.0, 0, 2) + 0.12 * np.sin(P[0] * 0.10 + P[1] * 0.05)))
    # far roofs, one blue
    d = Y * 0 + np.minimum(np.abs(np.mod(X - 262, 13) - 6.5) * 0.8 + 101, 104)
    s.paint(w, ramp(NIGHT, 0.36), aa(d - Y))
    s.paint(w, ramp(NIGHT, 0.52), aa(np.abs(Y - d) - 0.8))
    # over the way: a gabled house, its snow, somebody at home
    house_over(s, 279, 124, 24, 24, 17, ((-5.5, 10), (3.5, 10), (-1, -2)), 0.0)
    house_over(s, 309, 122, 20, 18, 14, ((-3.5, 9), (4.5, 9)), 0.05)
    y0 = 121 + 1.4 * np.sin(X * 0.12)
    t = 2.62 + 0.42 * smooth(122, 140, P[1]) - 0.18 * smooth(165, 215, P[1]) + 0.24 * np.sin(P[1] * 0.24 + P[0] * 0.05)
    s.paint(w, blues(X, Y, t), (y0 < P[1]).astype(np.float32))
    for a, b in ((281, 264), (299, 318)):                            # sleigh tracks
        q = np.abs(X - (a + (b - a) * (np.maximum(Y - 122, 0) / 110.0) ** 1.1)) - 0.4 - 0.012 * (Y - 122)
        s.paint(w, rgb8(STREET[2]), aa(q) * (Y > 124))
    q = np.hypot((X - 279) / 11.0, (Y - 126) / 4.0)                   # the light from its door
    s.paint(w, ramp(["#c898b8", "#ffcc88"], np.exp(-q * q)), 0.75 * np.exp(-q * q) * (Y > y0))
    fir(s, 307, 128, 21)


def house_over(s, x, y, wd, h, g, wins, tone):
    w = s.win(x - wd, y - h - g - 14, x + wd, y + 4)
    X, Y = s.grid(w)
    r = y - h - g + np.abs(X - x) * g / (wd / 2.0 + 1)
    ch = box(X, Y, x + wd * 0.2, y - h - g - 4, x + wd * 0.2 + 5, y - h)
    s.paint(w, ramp(["#1c1230", "#3a2448", "#5c3c5c"], 0.45 - 0.2 * (X > x + wd * 0.2 + 2.5)), aa(ch))
    s.paint(w, ramp(NIGHT, 0.80), aa(box(X, Y, x + wd * 0.2 - 1, y - h - g - 6.4, x + wd * 0.2 + 6, y - h - g - 3.6, 1)))
    body = np.maximum(np.abs(X - x) - wd / 2.0, np.maximum(r - Y, Y - y))
    s.paint(w, ramp(["#181036", "#30205c", "#48347c"], 0.55 + tone * 3 - 0.08 * (np.mod(Y, 4) < 1)), aa(body))
    s.paint(w, ramp(NIGHT, 0.82 + tone - 0.20 * (X > x)), aa(np.maximum(np.abs(Y - r + 0.4) - 2.1, np.abs(X - x) - wd / 2.0 - 2)))
    for a, b in wins:
        q = box(X, Y, x + a - 2.0, y - h + b - 2.6, x + a + 2.0, y - h + b + 2.6)
        s.paint(w, ramp(NIGHT, 0.12), aa(q - 0.8))
        s.paint(w, ramp(AMBER, 0.80 - 0.05 * np.abs(Y - (y - h + b + 1))), aa(q))
        s.paint(w, ramp(BROWN, 0.2), aa(np.maximum(np.minimum(np.abs(X - x - a), np.abs(Y - (y - h + b))) - 0.3, q)) * 0.8)


def fir(s, x, y, h):
    w = s.win(x - h, y - h - 3, x + h, y + 3)
    X, Y = s.grid(w)
    for j in range(4):
        b = y - 1 - j * h * 0.21
        d = np.maximum(np.maximum(np.abs(X - x) - (h * 0.34 - j * h * 0.065) * (Y - (b - h * 0.36)) / (h * 0.36), Y - b - 0.8 * np.sin(X * 1.9 + j)), b - h * 0.36 - Y)
        s.paint(w, ramp(["#08182c", "#123048", "#24507a"], 0.4 + 0.2 * (X < x)), aa(d))
        s.paint(w, ramp(NIGHT, 0.72 - 0.18 * (X > x)), aa(np.maximum(d, Y - b + h * 0.17 + 0.9 * np.sin(X * 1.3 + j * 2))))


LAMP = (295.0, 88.0)


def lamp(s):
    x, y = LAMP
    w = s.win(262, 30, 320, 232)
    X, Y = s.grid(w)
    q = np.hypot(X - x, Y - y)
    s.glow(w, 0.26 * np.exp(-(q / 20.0) ** 2), rgb8("#8078ff"))
    I = np.exp(-(q / 12.5) ** 1.5)                                   # (through plum and rose: gold on blue would be grey)
    s.paint(w, ramp(["#38307c", "#7c4478", "#d87858", "#ffc068", "#ffe8a0"], I), 0.95 * smooth(0.04, 0.45, I))
    g = np.hypot((X - x) / 20.0, (Y - 208) / 8.0)
    s.glow(w, 0.34 * np.exp(-g ** 2) * (Y > 150), rgb8("#ff9c70"))
    s.shade(w, 0.5 * np.exp(-(np.hypot((X - x - 3) / 9, (Y - 209) / 2.4)) ** 2), (0.03, 0.04, 0.16))

    def parts(X, Y):
        P = []
        a = lambda d, c, **o: P.append((d, c, dict(dict(light=(-0.7, -0.6)), **o)))  # noqa: E731
        a(np.maximum(np.abs(X - x) - 1.7, np.maximum(y + 8 - Y, Y - 200)), IRON, tone=0.42 - 0.16 * (X - x))
        for yy, r in ((118, 2.7), (150, 2.6), (186, 3.0)):
            a(box(X, Y, x - r, yy - 1.4, x + r, yy + 1.4, 0.8), IRON, tone=0.46 - 0.12 * (X - x))
        a(poly(X, Y, [(x - 3, 190), (x + 3, 190), (x + 4.6, 205), (x - 4.6, 205)]), IRON, tone=0.40 - 0.08 * (X - x))
        a(box(X, Y, x - 6, 204, x + 6, 208, 0.8), IRON, tone=0.44 - 0.06 * (X - x))
        a(poly(X, Y, [(x - 5.6, y - 7), (x + 5.6, y - 7), (x + 3.4, y + 8), (x - 3.4, y + 8)]), ramp(AMBER, 1.06 - 0.055 * np.hypot(X - x, (Y - y) * 0.7)))
        a(np.maximum(np.minimum(np.abs(X - x) - 0.35, np.abs(np.abs(X - x) - (4.6 - 0.147 * (Y - y + 7) + 0.6)) - 0.5), np.abs(Y - y - 0.5) - 7.6), IRON, tone=0.12 + 0 * X, outline=0)
        a(box(X, Y, x - 4, y + 7, x + 4, y + 9.4, 0.5), IRON, tone=0.40 - 0.08 * (X - x))
        a(poly(X, Y, [(x - 7.4, y - 7), (x + 7.4, y - 7), (x + 3.4, y - 12), (x - 3.4, y - 12)]), IRON, tone=0.36 - 0.05 * (X - x))
        a(circle(X, Y, (x, y - 16), 1.5), IRON, r=1.5)
        a(blob(X, Y, [(x - 8, y - 8.0), (x - 5, y - 12.4), (x, y - 15.4), (x + 5, y - 12.6), (x + 8, y - 8.0), (x + 4, y - 9.6), (x - 2, y - 8.6)], 4), NIGHT[2:], r=3, bias=0.12)
        for sg in (-1, 1):                                            # a little wreath under the lamp
            a(np.abs(circle(X, Y, (x, y + 21), 4.6)) - 1.7, FIR, tone=0.40 + 0.22 * np.sin(X * 2.4 + Y * 1.7) - 0.03 * (Y - y - 21)) if sg > 0 else None
        P.extend(ribbon(X, Y, (x, y + 25.6), 0.42))
        return P
    s.fig((262, 50, 320, 214), parts)


def ribbon(X, Y, c, z=1.0, cols=RED):
    x, y = (X - c[0]) / z, (Y - c[1]) / z
    out = []
    for sg in (-1, 1):
        out.append((blob(x, y, [(0, 0), (sg * 4, 5), (sg * 7, 12), (sg * 4.4, 11), (sg * 2.6, 13), (sg * 0.6, 5)], 4) * z, cols, dict(r=2.5 * z, bias=-0.08, outline=0.55)))
    for sg in (-1, 1):
        out.append((blob(x, y, [(0, 0), (sg * 3.5, -4.6), (sg * 8.5, -5.2), (sg * 9.6, -0.6), (sg * 7, 3.2), (sg * 3, 2.2)], 4) * z, cols, dict(r=3 * z, bias=0.12, outline=0.55)))
        out.append((ellipse(x, y, (sg * 6.0, -1.0), 2.2, 1.4) * z, cols, dict(tone=0.16 * np.ones(X.shape), outline=0)))
    out.append((ellipse(x, y, (0, -0.4), 2.2, 2.4) * z, cols, dict(r=2 * z, bias=0.2, outline=0.4)))
    return out


# ------------------------------------------------------------------------------------------ inside the window --
def patches(X, Y, f, pitch=46.0, way=-1.0):
    """What the carousel's mirrors throw: soft lozenges of light that go round the room, an eighth of a round in FR frames."""
    x = X - CX + way * pitch * f / FR
    out = 0.0
    for dy, dx, k, a, b in ((80, 0, 1.0, 9.0, 5.5), (62, 23, 0.8, 7.0, 4.5), (98, 23, 0.85, 7.5, 5.0), (113, 6, 0.8, 8.0, 5.0), (56, 0, 0.7, 6.0, 4.0), (130, 20, 0.7, 8.0, 5.0)):
        u = np.mod(x - dx + pitch / 2, pitch) - pitch / 2
        out = out + k * np.exp(-np.hypot(u / a, (Y - dy - 0.16 * u) / b) ** 3)
    return out


def wall(s):
    w = s.win(20, 44, 260, 176)
    X, Y = s.grid(w)
    L = inside(X, Y)
    t = 0.07 + 0.56 * L + 0.030 * np.sign(np.sin((X - CX) * TAU / 11.5)) - 0.12 * smooth(66, 46, Y)
    base = ramp(AMBER, steps(t, 14, 0.35))

    def light(X, Y, f):
        return np.clip(base * (1 + 0.62 * patches(X, Y, f)[..., None] * np.array([1.0, 1.10, 1.30])) + 0.06 * patches(X, Y, f)[..., None] * np.array([1.0, 0.7, 0.3]), 0, 1), 1.0
    s.alive("light", (20, 44, 260, 176), light, n=LN)


def shelf(s, x0, x1, y):
    w = s.win(x0, y - 2, x1, y + 16)
    X, Y = s.grid(w)
    s.shade(w, 0.62 * np.exp(-(Y - y - 3) / 5.0) * (Y > y + 3), (0.10, 0.02, 0.02))
    s.paint(w, tint(ramp(BROWN, 0.52 + 0.3 * (Y < y + 1.2) - 0.25 * (Y > y + 2.4)), inside(X, Y) + 0.1), aa(np.maximum(np.abs(Y - y - 1.6) - 1.7, np.maximum(x0 - X, X - x1))))


def deck(s):
    """The window's floor: cotton snow, a village in it, the railway."""
    w = s.win(20, 130, 260, 176)
    X, Y = s.grid(w)
    crest = 143 + 2.4 * np.sin(X * 0.083 + 1) + 1.6 * np.sin(X * 0.19) - 5 * np.exp(-((X - 193) / 13.0) ** 2) - 5 * np.exp(-((X - 88) / 13.0) ** 2)
    t = 0.60 + 0.20 * inside(X, Y) + 0.18 * np.exp(-(Y - crest) / 1.6) - 0.012 * (Y - crest) + 0.04 * np.sin(X * 0.21 + Y * 0.5)
    s.paint(w, tint(ramp(["#6a3020", "#bc6c34", "#eeb060", "#ffe0a0", "#fff8dc"], steps(t, 9, 0.4)), 0.48 + 0.66 * inside(X, Y)), aa(crest - Y))
    # the rails, on their sleepers
    U, V = snap(X, Y)
    a, b, c, e = RAIL
    mid = np.floor(b + e * np.sqrt(np.clip(1 - ((U - a) / c) ** 2, 0, 1))) + 0.5
    on = np.abs(U - a) < c - 1
    s.shade(w, 0.30 * on * (np.abs(V - mid - 0.5) < 3.2), (0.30, 0.10, 0.05))
    s.paint(w, ramp(BROWN, 0.26), on * (np.abs(V - mid) < 2.2) * (np.mod(U + 0.5, 4) < 1.5))
    s.paint(w, ramp(GOLD, 0.74), on * (np.abs(np.abs(V - mid) - 1) < 0.2))


RAIL = (CX, 149.0, 62.0, 14.0)


def house(s, x, y, wd, h, cols, k=1.0, snowy=True):
    """A house of the little village, its windows lit; y: its foot."""
    def parts(X, Y):
        P = []
        f = np.maximum(np.abs(X - x) - wd / 2, np.maximum(Y - y, y - h - Y))
        g = np.maximum(np.abs(X - x) - wd / 2, np.maximum(Y - y + h - 1, y - h - wd * 0.55 + np.abs(X - x) * 1.1 - Y))
        P.append((np.minimum(f, g), cols, dict(tone=0.52 - 0.02 * (X - x))))
        P.append((np.maximum(np.abs(Y - (y - h - wd * 0.62 + np.abs(X - x) * 1.1)) - 1.5, np.abs(X - x) - wd / 2 - 1.4), CREAM, dict(tone=0.86 - 0.16 * (X > x), outline=0.5)))
        P.append((box(X, Y, x - 0.9, y - 3.6, x + 0.9, y), BROWN, dict(tone=0.2 + 0 * X, outline=0)))
        for a in (-wd * 0.28, wd * 0.28):
            P.append((box(X, Y, x + a - 0.9, y - h + 1, x + a + 0.9, y - h + 3.2), AMBER, dict(tone=0.93 + 0 * X, outline=0.4)))
        P.append((circle(X, Y, (x, y - h - 0.4), 0.9), AMBER, dict(tone=0.9 + 0 * X, outline=0)))
        return P
    s.fig((x - wd, y - h * 2.4, x + wd, y + 2), parts, lambda X, Y: inside(X, Y) + 0.15, outline=0.55)


def hill(s, x, y, wd, h, mouth):
    """The hill the train goes into. mouth: where its tunnel opens."""
    def parts(X, Y):
        P = [(blob(X, Y, [(x - wd, y), (x - wd * 0.7, y - h * 0.62), (x - wd * 0.1, y - h), (x + wd * 0.6, y - h * 0.72), (x + wd, y), (x, y + 2.5)], 6), ["#8a4428", "#d48c4c", "#f8cc80", "#fff0c4", "#fffdf0"], dict(r=7, bias=0.12, light=((CX - x) / 60.0, -0.8)))]
        d = np.maximum(union(circle(X, Y, (mouth[0], mouth[1] - 6), 6.0), box(X, Y, mouth[0] - 6, mouth[1] - 6, mouth[0] + 6, mouth[1] + 1)), Y - mouth[1] - 0.6)
        th = np.arctan2(Y - mouth[1] + 6, X - mouth[0])
        P.append((d - 1.7, BROWN, dict(tone=0.56 + 0.16 * np.sign(np.sin(th * 9)), outline=0.5)))
        P.append((d, ["#120608", "#2a0e0a"], dict(tone=0.4 + 0 * X, outline=0)))
        return P
    s.fig((x - wd - 3, y - h - 4, x + wd + 3, y + 5), parts, lambda X, Y: inside(X, Y) + 0.2)


def tinytree(s, x, y, h):
    def parts(X, Y):
        P = [(box(X, Y, x - 0.6, y - 1.5, x + 0.6, y), BROWN, dict(tone=0.3 + 0 * X))]
        for j in range(3):
            b = y - 1 - j * h * 0.26
            P.append((np.maximum(np.maximum(np.abs(X - x) - (h * 0.36 - j * h * 0.08) * (Y - b + h * 0.42) / (h * 0.42), Y - b), b - h * 0.42 - Y), FIR, dict(tone=0.62 + 0.10 * (b - Y) / h * 3 - 0.06 * (X - x), outline=0.5)))
        P.append((circle(X, Y, (x, y - h * 0.98), 0.9), GOLD, dict(tone=0.95 + 0 * X, outline=0)))
        return P
    s.fig((x - h, y - h - 3, x + h, y + 2), parts, lambda X, Y: inside(X, Y) + 0.2, outline=0.5)


# the carousel: its middle, how wide its top and its round are
CR, EAVE, TIP = 45.0, 97.0, 78.0
PLAT, RP = 146.0, 43.0
GALLOPERS = 6                                    # horses in the round
COGS = 12                                        # stripes, light and dark together, in a round


def stripe(u, f, n=COGS):
    """At u = -1..1 across a drum that turns: which of n pairs of stripes faces us (0..1 through a pair), and how much it faces us."""
    th = np.arcsin(np.clip(u, -1, 1))
    return np.mod((th / TAU - f / FR / GALLOPERS) * n, 1), np.cos(th)


def facing(c, hi, lo):
    """Three tones for how much a part of a drum faces us: every shade more is as many histories again."""
    return np.where(c > 0.84, hi, np.where(c > 0.52, (hi + lo) / 2, lo))


def cloth(s_, c):
    """Red and cream, by turns."""
    return np.where((s_ < 0.5)[..., None], ramp(RED, facing(c, 0.58, 0.30)), ramp(CREAM, facing(c, 0.86, 0.46)))


def carousel(X, Y, f):
    """All of it that turns by palette: the drum in the middle, the platform, the top. The near horses are a clip."""
    X, Y = snap(X, Y)
    rgb = np.zeros(X.shape + (3,), np.float32)
    al = np.zeros(X.shape, np.float32)

    def put(c, d, k=None):
        nonlocal rgb, al
        a = ((d < 0).astype(np.float32) if k is None else k)[..., None]
        rgb, al = rgb * (1 - a) + np.asarray(c, np.float32) * a, np.maximum(al, a[..., 0])
    x = X - CX
    # the room behind the horses, under the top: warm shade
    put(ramp(AMBER, np.clip(0.13 + 0.30 * np.exp(-(x / 24) ** 2) + 0.10 * smooth(106, 142, Y), 0, 1)), np.maximum(np.abs(x) - 42, np.maximum(102 - Y, Y - 146)))
    # the platform: its top, its edge
    u = x / RP
    e = ellipse(X, Y, (CX, PLAT), RP, 7.0)
    rim = np.sqrt(np.clip(1 - u * u, 0, 1))
    front = PLAT + 7.0 * rim
    edge = np.maximum(np.maximum(PLAT - Y, Y - front - 6.5), np.abs(x) - RP)
    s1, c1 = stripe(u, f)
    pane = cloth(s1, c1)
    put(ramp(BROWN, np.array([0.10]))[0], edge - 1.05)
    put(pane, edge)
    put(ramp(GOLD, 0.36 + 0.46 * c1), np.maximum(np.abs(Y - front - 5.9) - 0.9, np.abs(x) - RP))
    put(ramp(BROWN, 0.60 + 0.010 * (Y - PLAT) + 0.12 * np.exp(-(x / 26) ** 2)), e)
    put(ramp(GOLD, 0.48 + 0.40 * c1), np.maximum(np.abs(e + 0.2) - 0.7, PLAT - Y))
    # the drum of mirrors in the middle, on its red step
    u = x / 14.0
    s2, c2 = stripe(u, f, 12)
    low = 2.6 * np.sqrt(np.clip(1 - u * u, 0, 1))
    d = np.maximum(np.abs(x) - 14.0, np.maximum(102 - Y, Y - 144 - low))
    put(ramp(BROWN, np.array([0.10]))[0], d - 1.05)
    put(cloth(s2, c2), d)
    m = np.hypot(x / 6.5, (Y - 121) / 11.5)                       # a glass on it, that stands, and what goes round is seen in it
    put(ramp(GOLD, 0.62 - 0.02 * x), (m - 1.24) * 6)
    put(np.where((s1 < 0.5)[..., None], ramp(AMBER, 0.93), ramp(AMBER, 0.72)), (m - 1) * 6)
    put(ramp(GOLD, 0.40 + 0.46 * c2), np.maximum(np.abs(Y - 105.0) - 1.2, np.abs(x) - 14))
    put(ramp(RED, 0.30 + 0.34 * c2), np.maximum(np.maximum(140.4 + low - Y, d), -99))
    put(ramp(GOLD, 0.40 + 0.46 * c2), np.maximum(np.abs(Y - 139.6 - low) - 0.9, np.abs(x) - 14))
    # the top: a striped tent
    eave = EAVE + 3.0 * np.sqrt(np.clip(1 - (x / CR) ** 2, 0, 1))
    y_ = TIP + (Y - TIP) * (EAVE - TIP) / np.maximum(eave - TIP, 1)
    t = np.clip((y_ - TIP) / (EAVE - TIP), 0, 1.05)
    r = CR * (0.07 + 0.93 * t ** 1.22)
    u = x / r
    s3, c3 = stripe(u, f)
    d = np.maximum(np.abs(x) - r, np.maximum(TIP - Y, Y - eave))
    put(ramp(BROWN, np.array([0.10]))[0], d - 1.05)
    put(cloth(s3, c3), d)
    # its valance: boards that turn between two gold mouldings; the fringe and the lamps under them stand
    u = x / (CR + 1)
    s4, c4 = stripe(u, f, 24)
    v = Y - (EAVE + 3.0 * np.sqrt(np.clip(1 - u * u, 0, 1)))
    lobe = np.arcsin(np.clip(u, -1, 1)) / math.pi * 15
    k = np.abs(np.mod(lobe, 1) - 0.5) * 2                         # 0 in the middle of a lobe
    low = 8.8 - 2.6 * k ** 2
    wide = np.abs(x) - CR - 1
    d = np.maximum(np.maximum(-v, v - low), wide)
    put(ramp(BROWN, np.array([0.10]))[0], d - 1.05)
    put(ramp(RED, 0.20 + 0.38 * c4), d)
    put(np.where((s4 < 0.5)[..., None], ramp(BLUE, facing(c4, 0.50, 0.30)), ramp(CREAM, facing(c4, 0.78, 0.46))), np.maximum(d, v - 5.0))
    put(ramp(GOLD, 0.34 + 0.50 * c4), np.maximum(np.abs(v - 0.4) - 1.0, wide - 0.4))
    put(ramp(GOLD, 0.30 + 0.46 * c4), np.maximum(np.abs(v - 5.2) - 0.7, wide))
    for j in range(15):
        a = (j - 7) / 15 * math.pi
        bx, by = CX + round((CR + 1) * math.sin(a)) + 0.5, round(EAVE + 3.0 * math.cos(a) + 7.4) + 0.5
        on = 0.5 + 0.5 * math.cos(TAU * (j / 4.0 - f / FR * 2))
        q = np.hypot(X - bx, Y - by)
        put(ramp(AMBER, np.clip(0.50 + 0.52 * on - 0.12 * (q > 0.5), 0, 1)), None, (q < 1.62).astype(np.float32))
    return rgb, al


def horse(u, v):
    """A galloper, facing right, about 28 x 24, (0, 0) under the middle of him. -> rgb, alpha."""
    W_ = ["#8a5844", "#d8a878", "#ffe6b8", "#fffaea", "#ffffff"]
    P = []
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=(0.35, -0.9), outline=0.6), **o)))  # noqa: E731
    add(blob(u, v, [(-9, -14.6), (-13, -15), (-16.4, -10.4), (-15.6, -4.6), (-13.4, -8), (-11.4, -11.4)], 5), GOLD, tone=0.60 + 0.12 * np.sin(u * 1.6 + v))
    for a, k, b in (((-6.4, -10), (-10.4, -6.2), (-13.6, -7.4)), ((6.6, -10.6), (11.6, -10.0), (12.6, -5.4))):
        add(union(taper(u, v, a, k, 2.2, 1.3), taper(u, v, k, b, 1.3, 1.1)), W_, tone=0.22 + 0 * u, outline=0.5)
    for a, k, b in (((-6, -9.6), (-7.6, -4.4), (-11.6, -1.4)), ((5.6, -9.6), (9.2, -5.2), (14, -3.4))):
        add(union(taper(u, v, a, k, 2.7, 1.5), taper(u, v, k, b, 1.4, 1.1)), W_, tone=0.60 - 0.03 * (v + 6) * (v > -6))
        add(circle(u, v, b, 1.2), GOLD, tone=0.5 + 0 * u, outline=0)
    body = blob(u, v, [(-9.6, -13.6), (-5, -15.6), (1, -14.6), (5, -17), (9.4, -13), (7.6, -8.2), (1, -6.8), (-5, -7.2), (-9.4, -9)], 5)
    neck = blob(u, v, [(3.0, -14.6), (5.6, -20), (9.2, -23.4), (11.6, -20), (10.6, -14.6), (7, -11.0)], 5)
    add(body, W_, tone=np.clip(0.84 - 0.075 * (v + 15.5) + 0.02 * u, 0.30, 1))
    add(neck, W_, tone=np.clip(0.72 + 0.05 * (u - 7), 0.4, 1), outline=0)
    add(blob(u, v, [(7.4, -21.6), (10.4, -25.4), (13.6, -23.2), (17.2, -18.4), (15.4, -16.2), (11.4, -17.8)], 5), W_, tone=np.clip(0.86 - 0.05 * (v + 23), 0, 1))
    add(poly(u, v, [(9.4, -24), (10.0, -28), (12.0, -24.8)]), W_, tone=0.75 + 0 * u, outline=0.4)
    add(stroke_(u, v, [(9.6, -25.0), (5.6, -22.4), (2.4, -16.6)], 1.7, 1.7), GOLD, tone=0.62 + 0.14 * np.sin(v * 1.7 - u))
    add(circle(u, v, (12.8, -20.9), 0.95), BROWN, tone=0 * u, outline=0)
    pad = blob(u, v, [(-5.4, -16.4), (2.4, -15.8), (3.4, -9.8), (-1, -7.8), (-6.0, -9.8)], 4)
    add(pad, RED, tone=0.56 - 0.03 * (v + 12), outline=0.4)
    add(np.abs(pad + 1.0) - 0.55, GOLD, tone=0.86 + 0 * u, outline=0)
    add(stroke_(u, v, [(-4.4, -17.2), (-1.4, -16.2), (2.0, -17.6)], 1.2), BROWN, tone=0.55 + 0 * u, outline=0.4)
    add(stroke_(u, v, [(15.0, -18.4), (10.8, -18.0), (8, -13.4)], 0.6), RED, tone=0.62 + 0 * u, outline=0)
    return figure(P, u, v, line_=(0.24, 0.07, 0.05))


NH = 16                                          # poses of the near horses: together FR frames of the clockwork


def horses(X, Y, k):
    rgb = np.zeros(X.shape + (3,), np.float32)
    al = np.zeros(X.shape, np.float32)

    def put(c, a):
        nonlocal rgb, al
        a = np.asarray(a, np.float32)[..., None]
        rgb, al = rgb * (1 - a) + c * a, np.maximum(al, a[..., 0])
    U, V = snap(X, Y)
    for a in sorted((TAU / GALLOPERS * (j + k / NH) for j in range(-3, 4)), key=math.cos):
        c, x = math.cos(a), math.sin(a)
        if c < 0.12:
            continue
        hx, up = float(round(CX + 36 * x)), 2.0 * math.sin(3 * a)
        fy = float(round(143.0 + 4.0 * c + up))
        pole = np.maximum(np.abs(U - hx) - 1.0, np.maximum(105.5 + 2.6 * c - V, V - PLAT - 5.0 * c))
        put(np.array([0.30, 0.12, 0.05]), aa(ellipse(U, V, (hx, round(PLAT + 4.6 * c) + 0.5), 9 * max(0.5, c), 1.3), 0.01))
        put(np.array([0.30, 0.10, 0.03]), (pole < 1.0) & (U > hx))
        put(ramp(GOLD, 0.50 + 0.30 * round(c * 2) / 2 - 0.22 * (U - hx)), pole < 0)
        z, lit = (1.0, 1.0) if c > 0.80 else (0.88, 0.88) if c > 0.60 else (0.70, 0.74) if c > 0.34 else (0.46, 0.60)       # (few sorts of him: the disk's friend)
        r, q = whole(*horse((X - hx) / z, Y - fy))
        put(r * lit * np.array([1, 0.84 + 0.16 * lit, 0.74 + 0.26 * lit]), q)
    return rgb, al


def finial(s):
    s.fig((CX - 10, 66, CX + 16, 84), lambda X, Y: [(np.maximum(np.abs(X - CX) - 0.7, np.abs(Y - 75) - 5), GOLD, dict(tone=0.7 + 0 * X)),
          (blob(X, Y, [(CX + 0.6, 69.6), (CX + 5, 69.0), (CX + 10, 70.6), (CX + 6.6, 72.2), (CX + 10, 74.0), (CX + 5, 74.0), (CX + 0.6, 74.2)], 3), RED, dict(r=2, bias=0.15)),
          (circle(X, Y, (CX, 79), 1.8), GOLD, dict(r=1.8, bias=0.2))])


# the big wheel, before a painted night sky: its spokes turn, and its lamps run round
WC, WR, WF, WN_ = (208.0, 98.0), 20.0, 8, 8


def hard(P, X, Y):
    """figure(), but every pixel all of a thing or none."""
    rgb, al = np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    for d, c, o in P:
        c = c if isinstance(c, np.ndarray) and c.ndim == 3 else ramp(c, np.broadcast_to(o["tone"], X.shape))
        if o.get("outline"):
            rgb = np.where((d < o["outline"])[..., None], np.array([0.16, 0.05, 0.04], np.float32), rgb)
            al = np.maximum(al, d < o["outline"])
        rgb = np.where((d < 0)[..., None], c, rgb)
        al = np.maximum(al, d < 0)
    return rgb, al


def wheel(X, Y, f):
    X, Y = snap(X, Y)
    x, y = X - WC[0], Y - WC[1]
    r, th = np.hypot(x, y), np.arctan2(y, x)
    sky = np.zeros(X.shape + (3,), np.float32) + ramp(BLUE, np.array([0.17]))[0]
    P = [(r - WR - 2.4, GOLD, dict(tone=0.62 - 0.018 * (y + x * 0.5), outline=0.9)), (r - WR - 0.6, sky, dict(outline=0))]
    v = np.abs(np.mod((th / TAU - f / WF / WN_) * WN_ + 0.5, 1) - 0.5) * TAU / WN_ * r
    P.append((np.maximum(v - 0.72, r - 11), GOLD, dict(tone=0.66 + 0 * X)))
    P.append((np.abs(r - 11.4) - 0.8, GOLD, dict(tone=0.72 - 0.02 * y)))
    P.append((np.abs(r - 18.6) - 0.6, GOLD, dict(tone=0.48 - 0.01 * y)))
    P.append((circle(X, Y, WC, 3.4), RED, dict(tone=0.62 - 0.06 * (x + y))))
    P.append((circle(X, Y, WC, 1.4), GOLD, dict(tone=0.95 + 0 * X)))
    for j in range(WN_):
        a = TAU / WN_ * (j + 0.5)
        c = (round(WC[0] + 15.2 * math.cos(a)) + 0.5, round(WC[1] + 15.2 * math.sin(a)) + 0.5)
        on = 0.5 + 0.5 * math.cos(TAU * (j / 4.0 - f / WF))
        u, w = X - c[0], Y - c[1]
        P.append((np.maximum(np.abs(u) - 3.2, np.maximum(-1.2 - w, w - 3.4 + 0.18 * u * u)), RED, dict(tone=0.42 + 0.22 * on - 0.04 * u)))
        P.append((np.maximum(np.abs(u) - 2.2, np.maximum(-1.2 - w, w - 1.2)), AMBER, dict(tone=0.24 + 0.72 * on - 0.03 * np.abs(u))))
        P.append((np.maximum(np.abs(u) - 1.6 - 1.0 * (w + 3.6), np.maximum(-3.7 - w, w + 1.2)), GOLD if j % 2 else CREAM, dict(tone=0.72 - 0.06 * u)))
    return hard(P, X, Y)


def wheel_stand(s):
    x, y = WC
    s.fig((x - 24, y + 14, x + 24, 128), lambda X, Y: [(taper(X, Y, (x - 9, y + 18), (x - 14, 125), 1.3, 1.6), GOLD, dict(tone=0.45 + 0 * X)), (taper(X, Y, (x + 9, y + 18), (x + 14, 125), 1.3, 1.6), GOLD, dict(tone=0.40 + 0 * X)),
          (box(X, Y, x - 18, 122.0, x + 18, 126, 0.6), RED, dict(tone=0.5 + 0.008 * (x - X)))], inside)


# the spinning top
TOPC = (243.5, 110.0)


def spinner(X, Y, f):
    X, Y = snap(X, Y)
    x, y = X - TOPC[0], Y - TOPC[1]
    prof = np.interp(y, [-8, -6, -4, -1, 2, 6, 7.5], [0.9, 2.0, 6.0, 9.6, 8.4, 1.6, 0.5])
    u = np.clip(x / prof, -1, 1)
    s1 = np.mod(np.arcsin(u) / TAU * 8 + f / WF + y * 0.09, 1)
    d = np.maximum(np.abs(x) - prof, np.maximum(-8 - y, y - 7.5))
    lit = 0.12 * (np.abs(u + 0.3) < 0.25) - 0.18 * (np.abs(u) > 0.72)
    band = np.where((y < -1.2)[..., None], ramp(BLUE, 0.52 + lit), np.where((s1 < 0.5)[..., None], ramp(RED, 0.58 + lit), ramp(CREAM, 0.80 + lit)))
    st = np.maximum(np.abs(x) - 0.8, np.abs(y + 10) - 3)
    k = np.maximum(np.abs(x) - 2.6, np.abs(y + 13) - 1.0)
    return hard([(union(st, k), BROWN, dict(tone=0.62 - 0.12 * x, outline=0.8)), (d, band, dict(outline=0.9)), (np.maximum(np.abs(y + 1.2) - 0.8, d), GOLD, dict(tone=0.72 - 0.25 * u * u, outline=0))], X, Y)


def dollhouse(s):
    x0, x1, y0, y1, xm, ym = 54.0, 90.0, 92.0, 118.0, 72.0, 105.0

    def parts(X, Y):
        P = []
        roof = poly(X, Y, [(x0 - 3, y0 + 1), (xm, y0 - 16), (x1 + 3, y0 + 1)])
        P.append((box(X, Y, 80.5, 76.5, 84.5, 88), RED, dict(tone=0.44 + 0 * X)))
        P.append((box(X, Y, 79.8, 75, 85.2, 77.4, 0.4), CREAM, dict(tone=0.8 + 0 * X)))
        P.append((box(X, Y, x0, y0 - 1, x1, y1), CREAM, dict(tone=0.62 + 0 * X)))
        sc = np.mod(X + 2.2 * np.mod(np.floor(Y / 2.8), 2), 4.4) - 2.2
        P.append((roof, BLUE, dict(tone=0.42 + 0.10 * (np.mod(Y, 2.8) < 1.6) - 0.10 * (np.abs(sc) < 0.5))))
        P.append((np.maximum(np.abs(Y - (y0 - 15.4 + np.abs(X - xm) * 17 / 21.0)) - 1.3, np.abs(X - xm) - 21.5), CREAM, dict(tone=0.86 - 0.18 * (X < xm), outline=0.4)))
        P.append((circle(X, Y, (xm, y0 - 5.6), 3.2), CREAM, dict(tone=0.8 + 0 * X, outline=0.5)))
        P.append((circle(X, Y, (xm, y0 - 5.6), 2.2), AMBER, dict(tone=0.93 + 0 * X, outline=0)))
        P.append((np.maximum(np.minimum(np.abs(X - xm), np.abs(Y - y0 + 5.6)) - 0.3, circle(X, Y, (xm, y0 - 5.6), 2.2)), CREAM, dict(tone=0.5 + 0 * X, outline=0)))
        for (a, b, c, e), cols in (((x0 + 1.8, y0 + 1.4, xm - 1, ym - 1), 0.80), ((xm + 1, y0 + 1.4, x1 - 1.8, ym - 1), 0.90), ((x0 + 1.8, ym + 1, xm - 1, y1 - 1.6), 0.92), ((xm + 1, ym + 1, x1 - 1.8, y1 - 1.6), 0.76)):
            r = box(X, Y, a, b, c, e)
            P.append((r, AMBER, dict(tone=cols - 0.022 * np.hypot(X - (a + c) / 2, (Y - b) * 1.2) + 0.03 * (np.mod(X, 3) < 1.5), outline=0.6)))
            P.append((np.maximum(r, e - 1.4 - Y), BROWN, dict(tone=0.5 + 0 * X, outline=0)))
        g = lambda d, c, t, o=0.4: P.append((d, c, dict(tone=t + 0 * X, outline=o)))  # noqa: E731
        # upstairs: somebody in bed; a cot and a lamp
        g(box(X, Y, 57, 99.4, 66, 102.2), BLUE, 0.6)
        g(box(X, Y, 56.4, 96.4, 57.6, 103), BROWN, 0.35)
        g(circle(X, Y, (59.4, 98.4), 1.4), SKIN, 0.75)
        g(box(X, Y, 81, 99, 86.4, 103, 0.5), RED, 0.55)
        g(np.maximum(np.abs(X - 77) - 0.4, np.abs(Y - 99.6) - 3.2), BROWN, 0.3, 0)
        g(poly(X, Y, [(75, 98.4), (76.2, 95.4), (77.8, 95.4), (79, 98.4)]), CREAM, 0.95)
        # downstairs: the tree; a table, somebody at it
        for j in range(3):
            g(poly(X, Y, [(60.4 - 3.4 + j * 0.8, 115.6 - j * 2.3), (60.4, 110.8 - j * 1.8), (60.4 + 3.4 - j * 0.8, 115.6 - j * 2.3)]), FIR, 0.62)
        g(circle(X, Y, (60.4, 107.6), 0.7), GOLD, 1.0, 0)
        g(circle(X, Y, (67, 111), 1.4), SKIN, 0.75)
        g(poly(X, Y, [(66, 112.4), (68, 112.4), (69.2, 116.4), (64.8, 116.4)]), RED, 0.6)
        g(box(X, Y, 78, 112, 86, 113.2), BROWN, 0.55)
        g(np.minimum(box(X, Y, 78.8, 113, 79.6, 116.4), box(X, Y, 84.4, 113, 85.2, 116.4)), BROWN, 0.35, 0)
        g(circle(X, Y, (75.8, 110.2), 1.4), SKIN, 0.75)
        g(box(X, Y, 74.6, 111.6, 77, 116.4, 0.6), TEAL, 0.6)
        g(circle(X, Y, (82, 110.8), 1.1), RED, 0.7)
        return P
    s.fig((48, 70, 96, 122), parts, lambda X, Y: 0.45 + 0.6 * inside(X, Y), outline=0.6)


def teddy(X, Y, blink=0, tilt=0.0):
    x0, y0 = 211.0, 167.0
    P = []
    B = ["#3c1808", "#7c400e", "#bc7420", "#e8a840", "#ffd880"]
    lt = (-0.75, -0.6)
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=lt, outline=0.75), **o)))  # noqa: E731
    x, y = X - x0, Y - y0
    for sg in (-1, 1):
        add(taper(x, y, (sg * 6.5, -16), (sg * 10.6, -8.6), 3.4, 3.0), B, r=3, bias=-0.02)
    add(ellipse(x, y, (0, -10), 9.4, 10), B, r=7, bias=-0.04)
    add(ellipse(x, y, (0, -8.6), 5.6, 6.4), B, r=6, bias=0.16, outline=0)
    for sg in (-1, 1):
        add(ellipse(x, y, (sg * 7.8, -3.4), 4.9, 4.4), B, r=4, bias=0.02)
        add(ellipse(x, y, (sg * 8.0, -3.0), 2.7, 2.6), CREAM, tone=0.50 + 0.02 * x, outline=0)
    hx, hy = 0.0, -24.0
    U, V = turned(x, y, (0, -17), tilt)
    for sg in (-1, 1):
        add(circle(U, V, (sg * 7.4, hy - 7.2), 3.5), B, r=3, bias=0.0)
        add(circle(U, V, (sg * 7.1, hy - 6.6), 1.9), PINK, tone=0.45 + 0 * x, outline=0)
    add(ellipse(U, V, (hx, hy), 10.2, 9.0), B, r=8, bias=0.05)
    add(ellipse(U, V, (hx, hy + 3.4), 4.9, 3.9), CREAM, r=4, bias=0.12, outline=0)
    add(ellipse(U, V, (hx, hy + 1.5), 1.9, 1.3), BROWN, tone=0.10 + 0.25 * (V < hy + 1.0), outline=0)
    add(np.maximum(np.minimum(np.abs(U - hx) - 0.35, 9 + 0 * U), np.abs(V - hy - 3.2) - 1.1), BROWN, tone=0.2 + 0 * x, outline=0)
    add(np.maximum(np.abs(np.hypot(np.abs(U - hx) - 1.5, V - hy - 4.0) - 1.4) - 0.35, hy + 4.0 - V), BROWN, tone=0.2 + 0 * x, outline=0)
    for sg in (-1, 1):
        if blink:
            add(np.maximum(np.abs(np.hypot(U - sg * 4.2, V - hy + 1.6) - 1.5) - 0.4, hy - 1.4 - V), BROWN, tone=0.05 + 0 * x, outline=0)
        else:
            add(circle(U, V, (sg * 4.2, hy - 0.9), 1.45), BROWN, tone=0.0 + 0 * x, outline=0)
            add(circle(U, V, (sg * 4.2 - 0.5, hy - 1.5), 0.55), CREAM, tone=1.0 + 0 * x, outline=0)
        add(ellipse(U, V, (sg * 7.0, hy + 2.6), 1.5, 1.0), RED, tone=0.72 + 0 * x, outline=0)
    P.extend(ribbon(x, y, (0, -15.4), 0.62))
    rgb, al = figure(P, X, Y, outline=0.75, line_=INK)
    return tint(rgb, 0.86 + 0 * X), al


def jack(X, Y, k=0):
    """Jack, out of his box: nodding, k -2..2."""
    x0, y0 = 243.0, 166.0
    x, y = X - x0, Y - y0
    P = []
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=(-0.8, -0.5), outline=0.7), **o)))  # noqa: E731
    dx = k * 1.1
    add(poly(x, y, [(-8, -14), (8, -14), (11.4, -21), (-4.6, -21)]), RED, tone=0.34 + 0 * x)
    for j in range(5):
        c = (dx * (j / 4.0) ** 1.6, -15 - j * 1.7)
        add(ellipse(x, y, c, 3.2, 1.1), IRON[1:], tone=0.62 - 0.07 * (x - c[0]), outline=0.4)
    U, V = turned(x, y, (dx, -23), k * 6.0)
    h = (dx, -28.0)
    for sg, cc in ((-1, RED), (1, TEAL)):
        add(blob(U, V, [(h[0], h[1] - 2), (h[0] + sg * 4.4, h[1] - 4.6), (h[0] + sg * 6.4, h[1] - 9), (h[0] + sg * 10.0, h[1] - 7.4), (h[0] + sg * 8.6, h[1] - 9.4), (h[0] + sg * 5.4, h[1] - 12), (h[0], h[1] - 8.6)], 5), cc, r=2.6, bias=0.12)
        add(circle(U, V, (h[0] + sg * 9.6, h[1] - 6.4), 1.4), GOLD, r=1.4, bias=0.2, outline=0.5)
    add(ellipse(U, V, h, 5.2, 5.4), SKIN, r=4.5, bias=0.14)
    add(np.maximum(ellipse(U, V, (h[0], h[1] - 1.6), 5.6, 5.2), V - h[1] + 2.6), np.where((U < h[0])[..., None], ramp(RED, 0.62), ramp(TEAL, 0.60)), outline=0.4)
    for sg in (-1, 1):
        add(circle(U, V, (h[0] + sg * 2.0 - 0.3, h[1] - 0.6), 0.75), BROWN, tone=0 * x, outline=0)
        add(circle(U, V, (h[0] + sg * 3.3, h[1] + 1.4), 1.1), RED, tone=0.74 + 0 * x, outline=0)
    add(circle(U, V, (h[0] - 0.4, h[1] + 0.8), 1.0), RED, tone=0.60 + 0 * x, outline=0)
    add(np.maximum(np.abs(np.hypot(U - h[0], V - h[1] - 0.6) - 2.8) - 0.4, h[1] + 2.0 - V), RED, tone=0.2 + 0 * x, outline=0)
    for j in range(5):
        a = (h[0] - 5.2 + j * 2.6, h[1] + 5.6 + 0.5 * (j % 2))
        add(poly(U, V, [(a[0] - 1.9, a[1] - 1.4), (a[0] + 1.9, a[1] - 1.4), (a[0], a[1] + 2.2)]), GOLD if j % 2 else CREAM, tone=0.75 + 0 * x, outline=0.4)
    b = box(x, y, -8, -14, 8, 0, 0.5)
    q, th = np.hypot(x, y + 7), np.arctan2(y + 7, x)
    star = q - 3.4 - 1.5 * np.cos(5 * th + math.pi / 2)
    add(b, np.where((np.abs(np.abs(x) - 7) < 1.0)[..., None] | (np.abs(np.abs(y + 7) - 6.2) < 0.9)[..., None], ramp(GOLD, 0.62 - 0.03 * x), ramp(BLUE, 0.50 - 0.025 * x)))
    add(star, GOLD, tone=0.86 - 0.03 * x, outline=0.4)
    rgb, al = figure(P, X, Y, line_=INK)
    return tint(rgb, 0.72 + 0 * X), al


def hangings(s):
    """Stars and a paper moon on threads, an aeroplane, in the upper lights."""
    for x, y, r, cols in ((37, 77, 5.4, GOLD), (61, 63, 4.6, GOLD), (82, 70, 5.6, GOLD), (104, 63, 5.0, GOLD), (122, 66, 4.2, GOLD), (160, 63, 4.6, GOLD), (176, 72, 5.8, GOLD), (197, 62, 4.6, GOLD), (220, 65, 5.2, GOLD), (244, 80, 5.2, GOLD)):
        def parts(X, Y, x=x, y=y, r=r, cols=cols):
            q, th = np.hypot(X - x, Y - y), np.arctan2(Y - y, X - x) + math.pi / 2
            a = np.abs(np.mod(th * 5 / TAU + 0.5, 1) - 0.5) * TAU / 5
            d = (q * np.cos(a) - r * 0.46) * 0.8 + (q * np.sin(a)) * 0.95 - r * 0.22
            return [(np.maximum(np.abs(X - x) - 0.3, np.maximum(46 - Y, Y - y)), CREAM, dict(tone=0.35 + 0 * X, outline=0)),
                    (d, cols, dict(tone=0.72 + 0.2 * np.where(np.mod(th * 5 / TAU, 1) < 0.5, 1, -1), outline=0.6))]
        s.fig((x - 8, 44, x + 8, y + 8), parts, lambda X, Y: inside(X, Y) + 0.25)


def crowd(s):
    """The shelves at the sides and what is on them."""
    lit = lambda X, Y: 0.25 + 0.8 * inside(X, Y)  # noqa: E731
    shelf(s, 22, 50, 128)
    shelf(s, 50, 94, 118)
    shelf(s, 186, 230, 126)
    shelf(s, 230, 259, 118)
    s.fig((22, 80, 52, 132), lambda X, Y: HM.nutcracker(X, Y, 37.0, 127.6, 0.92), lambda X, Y: 0.62 + 0 * X)
    dollhouse(s)


def below(s):
    lit = lambda X, Y: 0.25 + 0.8 * inside(X, Y)  # noqa: E731
    # under the left shelves: a drum, a ball, blocks, boxes
    s.fig((22, 134, 52, 168), lambda X, Y: HM.drum(X, Y, 34.0, 164.0, 8.6, 13.0), lit)

    def ball(X, Y):
        x, y, r = 60.0, 157.0, 8.0
        q, th = np.hypot(X - x, Y - y), np.arctan2(Y - y + 3, X - x + 3)
        sh = 0.70 - 0.45 * (q / r) ** 2.5 + 0.05 * ((X - x) - (Y - y)) / r
        c = np.where((np.mod(th * 6 / TAU, 1) < 0.5)[..., None], ramp(RED, sh), ramp(CREAM, sh + 0.12))
        return [(q - r, c, {})]
    s.fig((50, 140, 72, 168), ball, lit)
    s.fig((46, 134, 72, 152), lambda X, Y: HM.gift_parts(X, Y, 52, 141, 68, 152, HM.CRIM, HM.GOLD, top=2.6, kind="dots", accent=HM.WHITE, tie=False), lit)

    def globe(X, Y):
        x, y = X - 60, Y - 129.0
        q = np.hypot(x, y)
        P = [(q - 7.6, BLUE, dict(tone=0.46 - 0.05 * y - 0.02 * x)), (np.maximum(q - 7.2, 2.4 + 0.10 * x * x * 0.4 - y), CREAM, dict(tone=0.80 - 0.02 * x, outline=0))]
        for j in range(3):
            P.append((poly(x, y, [(-3.8 + j * 0.9, 4.0 - j * 2.4), (0, -1.0 - j * 2.0), (3.8 - j * 0.9, 4.0 - j * 2.4)]), FIR, dict(tone=0.56 + 0.12 * (x < 0), outline=0)))
        P.append((circle(x, y, (0, -5.0), 0.8), GOLD, dict(tone=1 + 0 * x, outline=0)))
        P.append((np.maximum(np.abs(q - 5.8) - 0.55, np.maximum(x + 1.5, y + 1.5)), CREAM, dict(tone=1 + 0 * x, outline=0)))
        P.append((poly(x, y, [(-6.4, 5.4), (6.4, 5.4), (7.8, 9.4), (-7.8, 9.4)]), GOLD, dict(tone=0.56 - 0.03 * x)))
        return P
    s.fig((48, 116, 72, 142), globe, lambda X, Y: 0.86 + 0 * X)


NT = 36


def train(X, Y, k):
    """The engine and two trucks along the near side of the oval, right to left; pose 0: none of it to be seen."""
    P = []
    a, b, c, e = RAIL
    X0, X1 = 74.0, 187.0

    def at(d):
        """A place d units along the rails from the right hill's mouth."""
        x = X1 - d
        return x, b + e * math.sqrt(max(0, 1 - ((x - a) / c) ** 2))
    add = lambda d, cl, **o: P.append((d, cl, dict(dict(outline=0.65), **o)))  # noqa: E731
    d0 = k * 4.0 - 3.0
    if k == 0:
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    for j, (off, cols) in enumerate(((24, BLUE), (12.5, RED), (0, TEAL))):
        x, y = at(d0 - off)
        if x > X1 + 8 or x < X0 - 10:
            continue
        x, y = round(x), round(y) + 0.5
        for q in (-3, 3):
            add(circle(X, Y, (x + q, y - 1.4), 1.6), GOLD, tone=0.45 + 0 * X, outline=0.5)
        if off:
            add(box(X, Y, x - 5, y - 7, x + 5, y - 2.2, 0.4), cols, tone=0.62 + 0.05 * (y - 4 - Y))
            add(box(X, Y, x - 5.4, y - 7.8, x + 5.4, y - 6.4), GOLD, tone=0.8 + 0 * X, outline=0.4)
            for q, cc in ((-2.6, RED if j == 0 else GOLD), (0.4, CREAM), (3, TEAL if j == 0 else BLUE)):
                add(circle(X, Y, (x + q, y - 8.6), 1.7), cc, tone=0.66 + 0 * X, outline=0.4)
        else:
            add(box(X, Y, x + 0.6, y - 11, x + 5.4, y - 2, 0.4), cols, tone=0.52 + 0 * X)
            add(box(X, Y, x + 1.8, y - 9.4, x + 4.2, y - 6.6), AMBER, tone=0.95 + 0 * X, outline=0)
            add(box(X, Y, x - 0.2, y - 12, x + 6.2, y - 10.4, 0.3), RED, tone=0.6 + 0 * X, outline=0.5)
            add(box(X, Y, x - 6.4, y - 7.4, x + 1.4, y - 2.2, 1.6), cols, tone=0.70 - 0.08 * (Y - y + 7))
            add(np.maximum(np.abs(X - x + 1.4) - 0.4, np.abs(Y - y + 4.8) - 2.6), GOLD, tone=0.85 + 0 * X, outline=0)
            add(union(box(X, Y, x - 5.4, y - 11, x - 3.8, y - 7), box(X, Y, x - 6.2, y - 12, x - 3.0, y - 10.6)), RED, tone=0.55 + 0 * X, outline=0.5)
            add(circle(X, Y, (x - 6.6, y - 4.8), 1.1), CREAM, tone=1.0 + 0 * X, outline=0.4)
            for i, (dx, dy, r) in enumerate(((3.4, -0.6, 1.5), (7.4, -1.6, 1.9), (12.0, -1.4, 1.5))):
                add(circle(X, Y, (x - 4.6 + dx + (k + i) % 2 * 0.5, y - 11.4 + dy), r), CREAM, tone=0.92 - 0.10 * i + 0 * X, outline=0)
    # nothing shows past the mouths
    P = [(np.maximum(d, np.maximum(X0 - X, X - X1)), c_, o) for d, c_, o in P]
    rgb, al = figure(P, X, Y, line_=(0.16, 0.05, 0.05))
    return rgb, al


# ------------------------------------------------------------------------------------------------ the shop front --
def openings(X, Y):
    """Distance into the glass: negative where one looks in."""
    d = np.full(X.shape, 9.0, np.float32)
    for (a, b), n in zip(zip(POSTS, POSTS[1:]), (2, 3, 6, 3, 2)):
        side = np.maximum(a + 2.2 - X, X - b + 2.2)
        lo = np.maximum(side, np.maximum(bar(X) + 1.6 - Y, Y - sill(X)))
        # round upper corners
        q = np.maximum(np.minimum(X - a - 2.2, b - 2.2 - X), 0)
        lo = np.maximum(lo, bar(X) + 1.6 + 4.0 * (1 - np.sqrt(np.clip(1 - (1 - np.minimum(q / 5.0, 1)) ** 2, 0, 1))) - Y)
        up = np.maximum(side, np.maximum(top(X) - Y, Y - bar(X) + 1.6))
        u = np.mod((X - a - 2.2) / (b - a - 4.4) * n + 0.5, 1) - 0.5
        up = np.maximum(up, 0.75 - np.abs(u) * (b - a - 4.4) / n) if n > 1 else up
        d = np.minimum(d, np.minimum(lo, up))
    return d


def front(s):
    w = s.win(0, 0, 272, 200)
    X, Y = s.grid(w)
    g = openings(X, Y)
    body = np.maximum(X - 270.0, Y - 196)
    lampy = np.exp(-((X - 285) / 45.0) ** 2)                     # the street lamp's light from the right
    gr = 0.05 * (noise(X, Y, (40, 1.6), 3) - 0.5)
    # reveal, frame: a rounded moulding round every pane
    t = 0.36 + 0.42 * (relief(-g, 2.4, (-0.3, -0.9)) - 0.5) + gr + 0.08 * lampy
    rgb = ramp(GREEN, t)
    # posts: slim turned columns with gold rings
    for x in POSTS:
        u = (X - x) / 2.6
        k = aa(np.abs(X - x) - 2.4) * (Y > top(X) - 3) * (Y < sill(X) + 1)
        rgb = lerp(rgb, ramp(GREEN, 0.44 - 0.20 * u - 0.10 * u * u + gr), k)
        for y0 in (bar(np.float32(x)) - 0.2, sill(np.float32(x)) - 3):
            rgb = lerp(rgb, ramp(GOLD, 0.62 - 0.2 * u), aa(np.maximum(np.abs(X - x) - 3.0, np.abs(Y - y0) - 1.4)))
    # the bar between small panes and large
    k = aa(np.abs(Y - bar(X)) - 1.7) * (g > 0)
    rgb = lerp(rgb, ramp(GREEN, 0.50 - 0.16 * (Y - bar(X)) + gr), k)
    # the fascia: a long panel for the name, a gold line round it, a cornice over it
    f = box(X, Y, 15, 19.5, 264, 44, 3)
    t = 0.26 + gr + 0.05 * lampy
    q = ramp(GREEN, t)
    k = Y < 48
    rgb = np.where(k[..., None], ramp(GREEN, 0.40 + 0.35 * (relief(-f, 3.0, (-0.3, -0.9)) - 0.5) + gr), rgb)
    rgb = lerp(rgb, q, aa(f))
    rgb = lerp(rgb, ramp(GOLD, 0.52 - 0.012 * (Y - 30)), aa(np.abs(f + 2.0) - 0.55))
    rgb = lerp(rgb, ramp(GREEN, 0.56 - 0.09 * (Y - 43.5)), aa(np.abs(Y - 46.6) - 1.6))
    rgb = lerp(rgb, ramp(GOLD, 0.55), aa(np.abs(Y - 48.8) - 0.6))
    rgb = lerp(rgb, ramp(GREEN, 0.58 - 0.09 * (Y - 14)), aa(Y - 17.4))
    # pilasters
    for a, b in ((6, 20), (260, 270)):
        q = box(X, Y, a, 47, b, 196)
        t = 0.42 + gr + 0.16 * lampy + 0.4 * (relief(q, 2.2) - 0.5)
        rgb = lerp(rgb, ramp(GREEN, t), aa(q))
        q = box(X, Y, a + 2.8, 62, b - 2.8, 170, 2)
        rgb = lerp(rgb, ramp(GREEN, 0.28 + gr + 0.4 * (relief(-q, 1.6) - 0.5) + 0.12 * lampy), aa(q))
    # the sill, and the panels under it
    y1 = sill(X) + 8
    k = aa(np.maximum(sill(X) + 1.0 - Y, Y - y1))
    rgb = lerp(rgb, ramp(GREEN, 0.60 - 0.05 * (Y - sill(X))), k * (np.abs(X - CX) < 124))
    k = aa(y1 - Y)
    low = ramp(GREEN, 0.27 + gr + 0.10 * lampy - 0.16 * np.exp(-(Y - y1) / 3.0))
    rgb = lerp(rgb, low, k)
    for a, b in zip(POSTS, POSTS[1:]):
        q = np.maximum(np.maximum(a + 4 - X, X - b + 4), np.maximum(sill(X) + 11.5 - Y, Y - 189.9))
        rgb = lerp(rgb, ramp(GREEN, 0.34 + gr + 0.55 * (relief(q, 2.4) - 0.5) + 0.10 * lampy), aa(q))
        rgb = lerp(rgb, ramp(GOLD, 0.38), aa(np.abs(q + 3.4) - 0.4) * 0.8)
    # stone at the foot
    k = aa(192 + 2.5 * (bow(X) - 0.5) - Y)
    rgb = lerp(rgb, ramp(IRON, 0.36 + 0.10 * noise(X, Y, (9, 3), 4) - 0.2 * (np.mod(X + 3, 24) < 1)), k)
    # what of the window's light spills over the edges of the wood
    a = aa(body) * (1 - aa(g))
    s.paint(w, rgb, a)
    s.glow(w, 0.40 * np.exp(-np.maximum(g, 0) / 1.3) * a * (Y > 48), rgb8("#ffb040") * 1.0)
    # the pilaster's shadow on the street side
    w2 = s.win(269, 40, 282, 212)
    X, Y = s.grid(w2)
    s.shade(w2, 0.55 * np.exp(-(X - 270) / 3.4) * (X > 270) * (Y < 200), (0.02, 0.02, 0.10))
    return


def panes(s):
    """The glass itself: a little of the blue street in the lights that turn away from us, a streak or two; then the snow in the corners."""
    w = s.all
    X, Y = s.grid(w)
    g = openings(X, Y)
    a = aa(g)
    away = smooth(0.60, 1.10, np.abs(X - CX) / HALF)
    st = smooth(0.80, 1.0, np.sin((X * 1.0 + Y * 0.62) * TAU / 74.0 + 0.4)) * (Y > bar(X))
    k = (0.30 * away * a)[..., None]
    plus = (0.09 * st * a)[..., None] * rgb8("#ffe8c0") + k * np.array([0.05, 0.06, 0.22], np.float32)
    s.veil = (1 - k, plus)
    s.rgb[w] = s.through(s.rgb[w], w)
    for x0, x1 in zip(POSTS, POSTS[1:]):                            # snow driven into the corners
        for x, sg, r in ((x0 + 2.2, 1, 7.0), (x1 - 2.2, -1, 5.4)):
            dx, dy = (X - x) * sg, sill(X) - Y
            d = r * (1 + 0.10 * np.sin(dx * 1.7)) - np.hypot(np.maximum(r * 1.25 - dx, 0), np.maximum(r - dy, 0))
            k = (dx > 0) & (dy > 0) & (dx < r * 1.3) & (dy < r)
            s.paint(w, ramp(["#6a6cae", "#b0b8e4", "#f0ecf4", "#fffaf0"], 0.45 + 0.09 * dy + 0.05 * dx), aa(d + 0.0) * k * a)


def lumps(s, pts, seed=1, thick=4.0, drip=True, cols=NIGHT[2:], glow=0.0):
    """Snow lying along a line (left to right): lit crest, blue body, a few icicles."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    w = s.win(min(xs) - 2, min(ys) - thick - 5, max(xs) + 2, max(ys) + 11)
    X, Y = s.grid(w)
    base = np.interp(X, xs, ys)
    e = np.clip(np.minimum(X - min(xs), max(xs) - X) / 4.0, 0, 1) ** 0.5
    t_ = base - (thick * (0.62 + 0.38 * np.sin(X * 0.155 + seed) * np.sin(X * 0.071 + seed * 2.1)) + 0.7 * np.sin(X * 0.43 + seed)) * e
    b_ = base + (0.8 + 0.9 * np.sin(X * 0.37 + seed * 3) + 0.6 * np.sin(X * 0.83 + seed)) * e
    if drip:
        for i in range(int((max(xs) - min(xs)) / 9.0)):
            x = min(xs) + 5 + 9 * i + 6 * HM.rnd(i, seed)
            ln = 2 + 6 * HM.rnd(i, seed, 2) ** 2
            q = np.maximum(np.abs(X - x) - 0.9 * (1 - (Y - base) / (ln + 1)), np.maximum(base - Y, Y - base - ln - 1))
            s.paint(w, ramp(["#4a70b8", "#a8c8f0", "#f4fbff"], 0.55 + 0.4 * np.sign(x - X)), aa(q, 0.7) * 0.9)
    d = np.maximum(t_ - Y, Y - b_)
    s.shade(w, 0.45 * np.exp(-np.maximum(Y - b_, 0) / 1.6) * (Y > b_) * (X > min(xs)) * (X < max(xs)), (0.01, 0.02, 0.08))
    t = 0.52 + 0.46 * np.exp(-(Y - t_) / 2.2) - 0.22 * smooth(-2.0, 0.5, Y - b_) + 0.05 * np.sin(X * 0.155 + seed)
    s.paint(w, ramp(cols, t), aa(d))


def twig(s, pts, fat=0.8, seed=2, light=(0, -1), per=1.3):
    """A garland of fir along a line."""
    rng = np.random.default_rng(seed)
    c = curve(pts, 8)
    n = int(sum(math.dist(a, b) for a, b in zip(c, c[1:])) / (per * fat))
    L = []
    for i in range(n):
        j = min(len(c) - 2, int(i * (len(c) - 1) / n))
        x, y = c[j]
        th = math.atan2(c[j + 1][1] - y, c[j + 1][0] - x)
        for m in range(5):
            q = th + rng.uniform(-1.6, 1.6) + (math.pi if rng.random() < 0.4 else 0)
            ln = 5.0 * fat * rng.uniform(0.7, 1.25)
            L.append(((x, y + 0.6 * fat), (x + ln * math.cos(q), y + ln * math.sin(q) + 1.0 * fat), 0.14 + 0.11 * m - 0.22 * math.sin(q) + rng.uniform(-0.08, 0.08)))
    xs, ys = [q[0] for q in c], [q[1] for q in c]
    w = s.win(min(xs) - 8, min(ys) - 8, max(xs) + 8, max(ys) + 8)
    tab = [HM.shade_of(FIR, k / 31.0) for k in range(32)]

    def fn(d, P):
        for a, b, tone in L:
            d.line([P(*a), P(*b)], fill=tab[int(np.clip(tone, 0, 1) * 31)], width=max(1, int(round(1.1 * fat * F.SS * 2))))
    rgb, a = F.pil((w[0].stop - w[0].start, w[1].stop - w[1].start), w[1].start / F.SS, w[0].start / F.SS + s.oy, fn, 2)
    sh = np.roll(a, 5, 0)
    s.shade(w, 0.5 * sh, (0.01, 0.02, 0.05))
    s.paint(w, rgb, np.clip(a * 1.25, 0, 1))
    return c


def swags():
    out = []
    for a, b in zip([12] + POSTS + [266], POSTS + [266]):
        ya, yb = top(np.float32(a)) - 5.0, top(np.float32(b)) - 5.0
        sag = min(7.0, 2.0 + (b - a) * 0.075)
        out.append([(a + (b - a) * t, ya + (yb - ya) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)])
    return out


def dress(s):
    """Garlands, ribbons, glass balls; the snow on top of everything."""
    lumps(s, [(9, 16.5), (140, 16.0), (272, 16.5)], 2, 6.2, True, cols=["#7c9cdc", "#b8d0f8", "#f4faff", "#ffffff"])
    for i, p in enumerate(swags()):
        twig(s, p, 0.78, 11 + i)
    twig(s, [(13, 52), (12.4, 90), (13.4, 130), (13, 176)], 0.80, 31)
    twig(s, [(265.4, 52), (265, 90), (265.8, 130), (265.4, 176)], 0.80, 32)
    for i, x in enumerate(POSTS):
        y = float(top(np.float32(x))) - 5
        s.fig((x - 10, y - 8, x + 10, y + 14), lambda X, Y: ribbon(X, Y, (x, y), 0.62))
    n = 0
    for p in swags():
        c = curve(p, 6)
        if p[-1][0] - p[0][0] > 40:
            for f, cols in ((0.5, RED), (0.28, BLUE), (0.72, GOLD)) if p[-1][0] - p[0][0] > 60 else ((0.5, GOLD),):
                x, y = c[int(f * (len(c) - 1))]
                y += 5.4
                s.fig((x - 6, y - 7, x + 6, y + 6), lambda X, Y: [(box(X, Y, x - 0.8, y - 4.6, x + 0.8, y - 3), GOLD, dict(tone=0.7 + 0 * X)), (circle(X, Y, (x, y), 3.3), cols, dict(tone=np.maximum(0.62 - 0.045 * np.hypot(X - x + 1, Y - y + 1) ** 2, 1.05 - 0.55 * np.hypot(X - x + 1.1, Y - y + 1.2))))])
        n += 1
    xs = np.linspace(18, 262, 40)
    lumps(s, [(x, float(sill(np.float32(x))) + 1.6) for x in xs], 5, 3.2, True, cols=["#4a4a90", "#8a90d0", "#d8d0ec", "#fff0dc", "#fffaf0"])


# ----------------------------------------------------------------------------------------------- the pavement --
def bayer(X, Y):
    """-0.5..0.5, the ordered dither's threshold of the pixel."""
    return F.BAYER4[np.floor(Y).astype(int) % 4, np.floor(X).astype(int) % 4] - 0.5


LEVELS = 5
GLOW = ["#4264ae", "#7078c4", "#c89cb0", "#f0b87c", "#ffd878", "#fff2b8", "#fffce4"]


def warm(X, Y):
    """The window's light on the snow, 0 .. 1: the shape of the panes, drawn out toward us; the snow's small waves catch it."""
    k = (Y - 193) / 47.0
    x = CX + (X - CX) / (1 + 0.34 * k)
    a = 0.0
    for p, q in zip(POSTS, POSTS[1:]):
        a = np.maximum(a, 0.62 + 0.38 * smooth(-1.5 - 2 * k, 2.4 + 3 * k, np.minimum(x - p - 3, q - 3 - x)))
    a = a * smooth(195, 202, Y) * (1 - 0.72 * smooth(203, 238, Y)) * np.exp(-((X - CX) / 118.0) ** 4) * smooth(9, 24, X) * smooth(231, 219, Y)
    wave = np.sin((Y + 0.13 * X + 3 * np.sin(X * 0.036)) * 0.62)
    return a * (1 + 0.13 * wave)


def turning(X, Y, f):
    """-1 .. 1: what the horses' shadows do to it as they go by, in eight steps that melt into each other."""
    k = (Y - 193) / 47.0
    u = (CX - X) / (1 + 0.34 * k) / 46.0
    u = np.round(u * 8 + bayer(X, Y)) / 8 + f / FR
    return np.cos(TAU * u)


def snowlight(X, Y, f):
    """(colour, where) of the lit snow. Its histories are few: LEVELS of light, eight places in the round."""
    X, Y = snap(X, Y)
    lv = np.round(np.clip(warm(X, Y), 0, 1) * LEVELS + bayer(np.floor(X / 1) + 2, Y))
    c = np.clip(lv + (0.62 + 0.10 * lv) * turning(X, Y, f), 0, LEVELS + 1) / (LEVELS + 1)
    return ramp(GLOW, c), (lv > 0.5).astype(np.float32)


def pavement(s):
    w = s.win(0, 186, 320, 240)
    X, Y = s.grid(w)
    crest = 195 - 2.2 * np.sin(X * 0.045 + 0.5) - 1.2 * np.sin(X * 0.13) + 2.5 * (bow(X) - 0.6) + 5 * smooth(268, 290, X)
    t = 0.47 + 0.07 * np.sin((Y + 0.13 * X + 3 * np.sin(X * 0.036)) * 0.31) + 0.30 * np.exp(-(Y - crest) / 1.8) - 0.12 * smooth(208, 240, Y)
    # the pavement's soft shadow under the wall
    s.shade(w, 0.5 * np.exp(-np.maximum(crest - Y, 0) / 3.0) * (Y < crest) * (X < 270), (0.01, 0.02, 0.07))
    s.paint(w, ramp(NIGHT, steps(t, 12, 0.4)), aa(crest - Y))
    s.alive("snowlight", (0, 186, 320, 240), lambda X, Y, f: (lambda c, a: (c, a * (Y > 199)))(*snowlight(X, Y, f)), n=GN)


def sill_light(s):
    """The same light goes along the snow on the sill."""
    w = s.win(16, 160, 262, 176)
    b = s.rgb[w].copy()
    X, Y = s.grid(w)
    white = (b.min(-1) > 0.50) & (Y > sill(X) - 3.5) & (openings(X, Y) > -1)

    def go(X, Y, f):
        X, Y = snap(X, Y)
        c = np.where((b[..., :1] > 0.80), 4.6, 3.0)[..., 0] + 1.1 * np.cos(TAU * (np.round((CX - X) / 46.0 * 8 + bayer(X, Y)) / 8 + f / FR))
        return ramp(GLOW, c / (LEVELS + 1)), white.astype(np.float32)
    s.alive("snowlight", (16, 160, 262, 176), go, n=GN)


LN, GN, BN = 20, 27, 34


def trodden(s, x, y, a, b, k=0.5):
    """A footprint."""
    w = s.win(x - a * 2, y - b * 2, x + a * 2, y + b * 2 + 1)
    X, Y = s.grid(w)
    s.shade(w, k * aa(ellipse(X, Y, (x, y), a, b), 1.2), (0.05, 0.07, 0.30))


KIDS = dict(girl=(83.0, 218.0), boy=(52.0, 221.0))


def cast_shadow(s, x, y, wd, ln, lean):
    w = s.win(x - 40, y - 4, x + 40, 240)
    X, Y = s.grid(w)
    t = np.clip((Y - y) / ln, 0, 1.5)
    d = np.abs(X - x - lean * (Y - y)) - wd * (1 - 0.25 * t)
    s.shade(w, 0.62 * aa(d, 3.0) * smooth(-2, 1, Y - y) * (1 - smooth(0.6, 1.2, t)), (0.05, 0.08, 0.28))
    s.shade(w, 0.5 * np.exp(-np.hypot((X - x) / (wd * 1.4), (Y - y) / 2.6) ** 2), (0.03, 0.03, 0.14))


KRED = ["#22041a", "#5a0c24", "#981c2c", "#d43c30", "#ff8a4c", "#ffd890"]
KBLUE = ["#080a2c", "#16245c", "#284890", "#4a78c4", "#a8b8d8", "#ffe4a8"]
KGOLD = ["#3a1810", "#80440e", "#c47c18", "#f0b43c", "#ffe07c", "#fff8d0"]
KCREAM = ["#4a4270", "#8a84ac", "#ccc0cc", "#f4e4d0", "#fff6dc", "#ffffff"]
KGREEN = ["#041c1c", "#0c4030", "#1c6c44", "#48a058", "#a8d470", "#f0ffb8"]
KDARK = ["#0a0618", "#1c1228", "#382440", "#6a4650", "#b88058", "#ffd080"]
HAIR = ["#280c0c", "#5c2010", "#a04818", "#dc802c", "#ffc060", "#ffeca0"]


def girl(X, Y, look="up", arm="sill", eye="open", dy=0.0):
    """The elder: three quarters from behind, her face turned to the carousel, and gold on it."""
    x0, y0 = KIDS["girl"]
    x, y = X - x0, Y - y0
    P = []
    lt = (0.85, -0.5)
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=lt, outline=0.8), **o)))  # noqa: E731
    # boots and stockings
    for bx, by, sh in ((6.0, -1.6, -0.10), (-4.6, -0.4, 0.0)):
        add(taper(x, y, (bx - 0.6, by - 18), (bx, by - 8), 3.2, 2.8), KCREAM, tone=0.28 + sh + 0.10 * np.sign(np.sin(y * 2.0)) + 0.04 * (x - bx))
        add(melt(taper(x, y, (bx, by - 10), (bx, by - 2.4), 3.5, 3.2), ellipse(x, y, (bx + 2.4, by - 1.4), 4.6, 2.3), 1.0), KDARK, r=3, bias=sh - 0.04)
        add(box(x, y, bx - 3.8, by - 12, bx + 3.8, by - 9.4, 1.0), KCREAM, r=1.4, bias=sh - 0.05, outline=0.6)
    # the far arm, that leans on the sill
    if arm == "sill":
        el, ha = (15.0, -42.0), (14.5, -50.5)
    elif arm == "point":
        el, ha = (15.6, -47.0), (22.0, -56.0)
    else:
        el, ha = (15.6, -45.5), (19.0, -53.5)
    add(union(taper(x, y, (6, -48), el, 4.2, 3.5), taper(x, y, el, ha, 3.5, 2.8)), KRED, r=3.4, bias=-0.10)
    add(taper(x, y, (ha[0] - 1.0, ha[1] + 1.6), (ha[0] + 0.6, ha[1] - 0.4), 3.4, 3.2), KCREAM, r=2, bias=-0.08, outline=0.6)
    add(union(circle(x, y, (ha[0] + 1.0, ha[1] - 2.6), 3.1), taper(x, y, (ha[0] + 1.6, ha[1] - 3.6), (ha[0] + (5.6 if arm == "point" else 2.2), ha[1] - (6.4 if arm == "point" else 6.0)), 1.7, 1.3)), KGREEN, r=2.4, bias=0.02)
    # the coat, its skirt full
    coat = blob(x, y, [(-7.6, -52), (0, -55), (7.4, -53), (9.0, -44), (9.6, -36), (14.6, -19), (6, -16.4), (-5, -16.0), (-15, -18.4), (-10.6, -34), (-10.4, -45)], 6)
    fold = 0.10 * np.sin((x + (y + 36) * 0.10 * np.sign(x)) * 0.95 + 0.6) * smooth(-36, -24, y)
    add(coat, KRED, tone=np.clip(relief(coat, 8, lt) * 0.95 - 0.10 + fold + 0.02 * x, 0, 1))
    add(np.maximum(np.abs(y + 35.4 - 0.02 * x * x * 0.4) - 1.5, coat + 0.6), KRED, tone=0.16 + 0.03 * x, outline=0)
    add(circle(x, y, (-3.6, -35.2), 1.0), GOLD, tone=0.7 + 0 * x, outline=0.3)
    add(circle(x, y, (2.6, -35.4), 1.0), GOLD, tone=0.8 + 0 * x, outline=0.3)
    hem = np.maximum(coat - 0.9, -20.8 - y + 0.012 * x * x)
    add(hem, KCREAM, tone=0.34 + 0.028 * x + 0.10 * np.sin(x * 1.3 + 1), outline=0.6)
    # the near arm hangs, a mitten at its end
    add(union(taper(x, y, (-7.4, -48), (-12.0, -38), 4.3, 3.7), taper(x, y, (-12.0, -38), (-11.4, -29.5), 3.7, 3.0)), KRED, r=3.6, bias=-0.06)
    add(taper(x, y, (-11.6, -29.6), (-11.4, -27.8), 3.5, 3.4), KCREAM, r=2, bias=-0.12, outline=0.6)
    add(union(ellipse(x, y, (-11.4, -24.4), 2.9, 3.5), taper(x, y, (-9.8, -25.6), (-8.2, -23.4), 1.3, 1.1)), KGREEN, r=2.4, bias=-0.08)
    # head
    hy = -65.0 + dy
    turn = {"up": 0.0, "level": 10.0, "boy": 0.0}[look]
    U, V = turned(x, y, (0, hy + 6), turn)
    v = V - hy
    if look != "boy":
        face = blob(U, v, [(2, -9), (8.2, -7.6), (9.4, -3.6), (9.6, -1.8), (12.6, 0.8), (11.6, 2.2), (10.0, 2.4), (10.7, 4.0), (9.9, 5.0), (10.0, 6.8), (7.6, 9.2), (3, 9.4), (-1, 6), (-2, -4)], 5)
        add(blob(U, v, [(-9.8, -4), (-5, -10), (4, -9), (5, 0), (3, 8), (-4, 10.4), (-9.4, 7)], 6), HAIR, tone=0.36 + 0.022 * U + 0.12 * np.sin(U * 1.1 + v * 0.55))
        add(face, SKIN, tone=np.clip(0.30 + 0.030 * U - 0.012 * v, 0, 0.66))
        add(ellipse(U, v, (6.4, 3.6), 2.5, 1.9), RED, tone=0.74 + 0 * x, outline=0)
        if eye == "open":
            add(ellipse(U, v, (7.8, -1.0), 0.95, 1.55), KDARK, tone=0 * x, outline=0)
            add(circle(U, v, (8.2, -1.7), 0.5), KCREAM, tone=1 + 0 * x, outline=0)
            add(stroke_(U, v, [(6.4, -4.6), (7.8, -5.2), (9.2, -4.8)], 0.4), HAIR, tone=0.2 + 0 * x, outline=0)
        else:
            add(stroke_(U, v, [(6.6, -0.6), (7.8, 0.0), (9.0, -0.6)], 0.45), KDARK, tone=0 * x, outline=0)
        add(stroke_(U, v, [(7.4, 5.2), (8.8, 5.2), (10.2, 4.2)], 0.5), RED, tone=0.15 + 0 * x, outline=0)
        add(blob(U, v, [(3.6, -8), (5.6, -4), (4.4, 0.6), (4.6, 6.0), (1.6, 6.4), (0, -2)], 5), HAIR, tone=0.50 + 0.10 * np.sin(v * 0.9 + U * 1.4) + 0.03 * U, outline=0.4)
    # braid down her back
    for j in range(5):
        c = (-6.6 - 0.8 * j + 0.10 * j * j, hy + 10.5 + 4.2 * j)
        add(ellipse(x, y, c, 2.9 - 0.18 * j, 2.8, 24 * (1 if j % 2 else -1)), HAIR, tone=0.44 + 0.05 * (x - c[0]) - 0.05 * (y - c[1]))
    add(circle(x, y, (-7.9, hy + 30), 1.7), KGREEN, tone=0.5 + 0.08 * (x + 8))
    add(taper(x, y, (-7.9, hy + 31.6), (-7.4, hy + 35), 1.6, 0.8), HAIR, tone=0.42 + 0 * x)
    # scarf
    add(blob(x, y, [(-7.4, -57.6), (0, -56.0), (7.8, -58.4), (8.6, -54.6), (4, -51.6), (-4, -51.0), (-8.4, -53.4)], 5), np.where((np.mod(x * 0.95 + y * 0.35, 5.0) < 2.3)[..., None], ramp(KCREAM, 0.52 + 0.035 * x), ramp(KGREEN, 0.44 + 0.03 * x)))
    # hat: cream wool, a red band of stars, and its pompom
    hat = blob(U, v, [(-10.2, -4.6), (-9.6, -10), (-4.6, -15.4), (1.6, -16.2), (7.4, -12.8), (9.4, -6.8), (0, -6.4)], 6)
    rib = 0.05 * np.sin(U * 2.1)
    add(hat, KGREEN, tone=np.clip(relief(hat, 7, lt) * 0.8 + 0.06 + rib * (v > -99), 0, 1))
    add(np.maximum(np.abs(v + 11.0 - 0.02 * U * U) - 1.0, hat + 0.4), KCREAM, tone=0.62 + 0.03 * U, outline=0)
    add(np.maximum(blob(U, v, [(-11, -3.0), (-10.6, -7.6), (0, -9.4), (9.8, -9.6), (10.6, -5.6), (0, -5.0)], 5), 0 * U - 9), KCREAM, tone=np.clip(0.46 + 0.032 * U + 1.6 * rib, 0, 1))
    add(circle(U, v, (-1.6, -18.4), 3.7) + 0.4 * np.sin(np.arctan2(v + 18.4, U + 1.6) * 9), KCREAM, r=3.4, bias=0.0)
    return figure(P, X, Y, line_=(0.05, 0.03, 0.10))


def boy(X, Y, up=0.0, foot=0.0, turn=0.0):
    """The little one, from behind, as tall as his toes make him: his nose is just over the sill."""
    x0, y0 = KIDS["boy"]
    x, y = X - x0, Y - y0
    P = []
    lt = (0.75, -0.7)
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=lt, outline=0.8), **o)))  # noqa: E731
    for sg in (-1, 1):
        b = (sg * 4.0, -1.4 - foot)
        add(taper(x, y, (sg * 3.6, -20 - up), (sg * 4.0, -8 - foot), 3.9, 3.2), KDARK, r=3, bias=-0.04)
        heel = 1.8 if up > 0.5 and foot < 0.5 else 0.0
        add(melt(taper(x, y, (b[0], b[1] - 7), (b[0], b[1] - 1.8 - heel), 3.5, 3.1), ellipse(x, y, (b[0] + 0.5, b[1] - 0.4), 3.7, 2.0), 1.0), BROWN, r=3, bias=-0.12)
        add(box(x, y, b[0] - 3.8, b[1] - 9.4, b[0] + 3.8, b[1] - 7.2, 1), KCREAM, r=1.4, bias=-0.14, outline=0.6)
    Y1 = y + up
    coat = blob(x, Y1, [(-7.4, -40), (0, -42), (7.4, -40), (9.6, -32), (10.4, -17), (0, -14.6), (-10.4, -17), (-9.6, -32)], 6)
    add(coat, KBLUE, tone=np.clip(relief(coat, 8, lt) * 0.9 - 0.08 + 0.012 * x, 0, 1))
    add(np.maximum(np.abs(x - 0.3) - 0.35, np.maximum(coat + 1, -26 - Y1)), KBLUE, tone=0.05 + 0 * x, outline=0)
    add(np.maximum(np.abs(Y1 + 27) - 1.4, np.maximum(coat + 0.4, np.abs(x) - 7)), KBLUE, tone=0.14 + 0.02 * x, outline=0)
    for sg in (-1, 1):                                               # arms up, hands on the sill
        el, ha = (sg * 13.0, -38.0), (sg * 10.4, -48.2 + up)
        add(union(taper(x, Y1, (sg * 6.8, -37), el, 4.0, 3.5), taper(x, Y1, el, ha, 3.5, 2.8)), KBLUE, r=3.4, bias=0.02 * sg - 0.03)
        add(taper(x, Y1, (ha[0], ha[1] + 1.2), (ha[0], ha[1] - 0.6), 3.1, 3.0), KRED, r=2, bias=-0.04, outline=0.6)
        add(union(ellipse(x, Y1, (ha[0], ha[1] - 3.2), 2.9, 2.6)), KRED, r=2.4, bias=0.10)
    h = -50.0
    U = x - turn
    v = Y1 - h
    add(ellipse(U, v, (0, 0), 8.6, 9.0), HAIR, tone=0.30 + 0.02 * U + 0.08 * np.sin(U * 1.5))
    for sg in (-1, 1):
        add(ellipse(U, v, (sg * 8.6 + turn * 0.4, 1.4), 1.9, 2.6), SKIN, tone=0.50 + 0.05 * U * (sg > 0) + 0.10 * (sg > 0), outline=0.6)
    add(blob(x, Y1, [(-8.2, -44), (0, -43), (8.2, -44), (8.8, -39.6), (3, -37.4), (-3, -37.4), (-8.8, -39.6)], 5), KRED, tone=0.40 + 0.03 * x + 0.12 * np.sign(np.sin(x * 1.1)))
    add(taper(x, Y1, (-3.2, -40), (-4.6, -29.4), 2.6, 2.9), KRED, tone=0.38 + 0.05 * (x + 4) + 0.12 * np.sign(np.sin(Y1 * 1.3)))
    hat = blob(U, v, [(-9.8, 0.6), (-9.6, -6), (-5.4, -11.4), (0, -12.8), (5.4, -11.4), (9.6, -6), (9.8, 0.6), (0, 1.8)], 6)
    add(hat, KGOLD, tone=np.clip(relief(hat, 7, lt) * 0.8 + 0.03 + 0.06 * np.sin(U * 1.9), 0, 1))
    zig = np.abs(v + 5.6 - (np.abs(np.mod(U, 4.4) - 2.2) - 1.1) * 1.3) - 0.8
    add(np.maximum(zig, hat + 0.5), KRED, tone=0.44 + 0.03 * U, outline=0)
    add(np.maximum(np.abs(v - 0.2 + 0.012 * U * U) - 2.0, np.abs(U) - 10.4), KGOLD, tone=np.clip(0.50 + 0.03 * U + 0.10 * np.sin(U * 2.1), 0, 1))
    add(circle(U, v, (0.4, -14.6), 3.4) + 0.4 * np.sin(np.arctan2(v + 14.6, U - 0.4) * 9), KRED, r=3.2, bias=0.06)
    return figure(P, X, Y, line_=(0.05, 0.03, 0.10))


DOG = (222.0, 217.0)


def dog(X, Y, tail=0.0, head=0.0, ear=0.0):
    """A small rough dog, white and brown, sitting; he looks up at the teddy bear, and has his own opinion."""
    x, y = X - DOG[0], Y - DOG[1]
    P = []
    lt = (-0.35, -0.95)
    FU = ["#3a3460", "#78729c", "#b8b0c4", "#ecdcd0", "#fff2d8", "#ffffff"]
    BR = ["#1c0a14", "#4a2018", "#864420", "#c07838", "#f0b468", "#ffe0a0"]
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=lt, outline=0.8), **o)))  # noqa: E731
    tx, ty = 14.5 + 2.0 * tail, -11.5 + 2.6 * abs(tail) - 3.0
    add(stroke_(x, y, [(8, -4), (13 + tail, -5.6), (tx, ty)], 2.3, 1.0), BR, r=1.8, bias=0.06)
    body = blob(x, y, [(-5, -20), (1.6, -21), (7.4, -14), (11, -6), (10, -0.4), (0, 0.4), (-6, -1), (-7, -10)], 6)
    add(body, FU, r=7, bias=-0.06)
    add(np.maximum(blob(x, y, [(0.6, -20), (6, -17), (10, -9), (8.0, -6), (3, -9), (0, -14)], 5), body + 0.4), BR, tone=0.50 - 0.03 * (y + 14), outline=0)
    add(ellipse(x, y, (6.4, -4.4), 5.2, 4.6), FU, r=4, bias=-0.06, outline=0.5)
    add(ellipse(x, y, (4.6, -0.9), 4.8, 1.6), FU, r=1.6, bias=-0.02)
    for a, sh in ((-1.2, -0.14), (-4.8, 0.03)):
        add(union(taper(x, y, (a + 0.6, -12), (a, -2), 2.3, 1.7), ellipse(x, y, (a - 0.8, -0.9), 2.5, 1.5)), FU, r=2, bias=sh)
    add(taper(x, y, (-5.4, -19.2), (3.6, -17.8), 1.7, 1.7), RED, r=1.5, bias=0.1, outline=0.6)
    add(circle(x, y, (-2.4, -16.2), 1.5), GOLD, r=1.4, bias=0.2, outline=0.5)
    U, V = turned(x, y, (0, -21), head)
    for sg, c, b in ((1, BR, -0.06),):
        add(blob(U, V, [(4.0, -31), (8.4, -32.6 + ear), (10.4, -26 + ear), (7.0, -25)], 4), c, r=2, bias=b)
    hd = melt(ellipse(U, V, (0.4, -26.4), 7.4, 6.6), ellipse(U, V, (-6.2, -24.2), 4.4, 3.4), 2.0)
    add(hd, FU, r=5.5, bias=0.02)
    add(np.maximum(ellipse(U, V, (2.6, -29.0), 6.6, 6.6), hd + 0.4), BR, tone=0.60 - 0.035 * (V + 30) - 0.01 * U, outline=0)
    add(np.maximum(np.abs(U + 1.6 + 0.35 * (V + 28)) - 1.2, hd + 0.4), FU, tone=0.72 + 0 * x, outline=0)
    add(blob(U, V, [(-3.4, -31.4), (-3.0, -36.4), (0.6, -36.6 + ear), (3.6, -31.6)], 4), BR, r=2, bias=0.08)
    add(ellipse(U, V, (-9.0, -25.0), 1.7, 1.4), KDARK, tone=0.02 + 0 * x, outline=0)
    add(stroke_(U, V, [(-9.0, -23.0), (-6.8, -21.9), (-4.4, -22.6)], 0.4), KDARK, tone=0.1 + 0 * x, outline=0)
    add(ellipse(U, V, (-3.0, -27.4), 1.5, 1.7), KDARK, tone=0 * x, outline=0)
    add(circle(U, V, (-3.5, -28.5), 0.55), KCREAM, tone=1 + 0 * x, outline=0)
    return figure(P, X, Y, line_=(0.05, 0.03, 0.10))


# ------------------------------------------------------------------------------------------------------ lights --
def bulb_places():
    out = []
    path = [(13, 176 - 11.5 * j) for j in range(10)]
    c = []
    for p in swags():
        c += curve(p, 8)
    acc, want = 0.0, 5.0
    for a, b in zip(c, c[1:]):
        ln = math.dist(a, b)
        while want <= acc + ln and ln > 0:
            f = (want - acc) / ln
            path.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + 1.0))
            want += 11.0
        acc += ln
    path += [(265.4, 72 + 11.5 * j) for j in range(10)]
    for i, (x, y) in enumerate(path):
        out.append((round(x) + 0.5, round(y) + 0.5, i))
    return out


BULB = [["#4a0810", "#d01820", "#ff6a40", "#fff0c0"], ["#5a2c04", "#f09010", "#ffd84c", "#fffde0"], ["#083c18", "#18a838", "#7cf070", "#f4ffd0"], ["#0a1c60", "#2468e0", "#74c0ff", "#f0fcff"]]
HALO = [np.array(q, np.float32) for q in ((1.0, 0.22, 0.12), (1.0, 0.62, 0.16), (0.25, 0.95, 0.30), (0.25, 0.50, 1.0))]


def lights(s, kids):
    """The bulbs in the garland: a slow wave goes round, and each lights the wood, the needles and the snow round it."""
    B = bulb_places()
    w = s.win(0, 8, 276, 192)
    b = s.rgb[w].copy()
    X, Y = s.grid(w)
    n = len(B)
    near = []
    for x, y, i in B:
        q = np.hypot(X - x, Y - y)
        near.append((q, i))

    def on(i, f):
        return 0.5 + 0.5 * math.cos(TAU * (i / 8.0 - f / LF))
    XS, YS = snap(X, Y)

    def go(X, Y, f):
        g = np.zeros(X.shape + (3,), np.float32)
        for q, i in near:
            k = 0.10 + 0.90 * on(i, f)
            g += (k * (0.95 / (1 + (q / 5.0) ** 2) ** 1.7 + 0.16 / (1 + (q / 13.0) ** 2) ** 2))[..., None] * HALO[i % 4]
        rgb = b * (1 + 1.7 * g) + 0.20 * g
        for x, y, i in B:
            k = 0.16 + 0.84 * on(i, f)
            dx, dy = XS - x, YS - y
            q = np.hypot(dx, dy)
            body = np.clip((1.0 - 0.52 * (q > 1.2) - 0.22 * (q > 2.1) * ((dx + dy) > 0)) * (0.42 + 0.64 * k), 0, 1)
            rgb = np.where((q < 2.3)[..., None], ramp(BULB[i % 4], body), rgb)
        return np.clip(rgb, 0, 1), 1.0
    s.paint(w, go(X, Y, 0)[0], (openings(X, Y) > 0) | (np.min([q for q, _ in near], 0) < 3.0))
    glass = s.down(openings(X, Y)) < 0.5
    free = np.ones((240, 320), bool)
    free[s.small(w)] = ~glass | (s.down(np.min([q for q, _ in near], 0)) < 2.4)
    free[:, 270:] = False
    snowfall(s, kids)                                                # (first: a flake falls in front of the lights)
    s.animate("bulbs", w, go, LF, BN, 110, free=free & ~kids)


LF = 24


# ---------------------------------------------------------------------------------------------------- all together --
def build():
    s = Shop("toyshop", art=72, runs=183)
    s.dither = 0.35
    s.thrift = 0.03
    street(s)
    lamp(s)
    wall(s)
    crowd(s)
    wheel_stand(s)
    s.alive("wheel", (WC[0] - 24, WC[1] - 24, WC[0] + 24, WC[1] + 24), wheel, n=WN, frames=WF, ms=230)
    s.alive("wheel", (TOPC[0] - 12, TOPC[1] - 15, TOPC[0] + 12, TOPC[1] + 10), spinner, n=WN, frames=WF, ms=230)
    hangings(s)
    deck(s)
    below(s)
    house(s, 180, 146, 11, 7, RED)
    house(s, 105, 146, 10, 7, TEAL)
    tinytree(s, 172, 146, 10)
    tinytree(s, 98, 148, 11)
    hill(s, 194, 163, 11, 19, (189, 158.8))
    s.alive("turn", (CX - 50, 74, CX + 50, 162), carousel, n=TN)
    finial(s)
    w = s.win(195, 128, 228, 170)
    front(s)
    panes(s)
    pavement(s)
    dress(s)
    for x, y in ((100, 226), (108, 221), (117, 226), (126, 220), (136, 225), (147, 219), (160, 224), (172, 219), (184, 223)):
        trodden(s, x, y, 3.0, 1.5, 0.35)
    gx, gy = KIDS["girl"]
    bx, by = KIDS["boy"]
    cast_shadow(s, gx, gy, 9, 24, -0.35)
    cast_shadow(s, bx, by, 8, 20, -0.5)
    cast_shadow(s, DOG[0] + 1, DOG[1], 9, 14, 0.5)
    sill_light(s)
    # the clips
    glass = lambda X, Y: aa(openings(X, Y))  # noqa: E731
    clip(s, "horses", (CX - 50, 100, CX + 50, 158), horses, NH, {"go": [(k, FR * MS // NH) for k in range(NH)]}, "go")
    clip(s, "train", (70, 140, 190, 168), lambda X, Y, k: train(X, Y, k), NT, {"go": [(k, 110) for k in range(NT)]}, None)
    TOYS = [((0, 0), 0), ((1, 0), 0), ((0, 5), 0), ((0, -5), 0), ((0, 0), 1), ((0, 0), 2), ((0, 0), -1), ((0, 0), -2)]         # (the bear, Jack)
    clip(s, "toys", (195, 124, 257, 169), lambda X, Y, k: cutout(both(teddy(X, Y, *TOYS[k][0]), jack(X, Y, TOYS[k][1])), openings(X, Y)), len(TOYS),
         {"blink": [(1, 140), (0, 100)], "tilt": [(2, 900), (0, 200), (1, 140), (0, 100)], "tilt2": [(3, 1100), (0, 100)],
          "nod": [(4, 120), (5, 160), (4, 110), (0, 110), (6, 120), (7, 160), (6, 120), (0, 120)] * 2}, None)
    clip(s, "girl", (gx - 20, gy - 88, gx + 32, gy + 4), lambda X, Y, k: girl(X, Y, **GP[k]), len(GP), {"blink": [(1, 130), (0, 100)], "point": [(2, 120), (3, 900), (2, 140), (3, 1200), (2, 120), (0, 100)], "level": [(4, 1600), (0, 100)]}, None)
    BP = [(0, 0, 0), (1.5, 0, 0), (4, 2.5, 0), (6, 4.5, 0), (0, 0, 2)]
    clip(s, "boy", (bx - 20, by - 80, bx + 20, by + 4), lambda X, Y, k: boy(X, Y, *BP[k]), len(BP), {"hop": [(1, 120), (2, 80), (3, 110), (2, 80), (1, 90), (0, 140), (1, 120), (2, 80), (3, 110), (2, 80), (1, 100), (0, 100)], "toes": [(1, 1400), (0, 100)], "look": [(4, 1500), (0, 100)]}, None)
    DP = [(0, 0, 0, 0), (1, 0, 0, 0), (-1, 0, 0, 0), (0, -15, 0, 0), (0, 0, -1.6, 0), (0, 0, 0, 1), (0, -15, 0, 2), (0, -15, 0, 1), (0, 0, 0, 3)]       # tail, head, ear; the robin
    clip(s, "dog", (ROBIN[0] - 10, DOG[1] - 42, DOG[0] + 22, ROBIN[1] + 2), lambda X, Y, k: both(dog(X, Y, *DP[k][:3]), robin(X, Y, DP[k][3])), len(DP),
         {"wag": [(1, 110), (0, 90), (2, 110), (0, 90)] * 5, "head": [(3, 1300), (0, 100)], "ear": [(4, 160), (0, 120), (4, 160), (0, 100)],
          "bird": [(5, 700), (0, 300), (8, 130), (0, 180), (8, 130), (0, 500), (3, 500), (7, 900), (6, 110), (7, 160), (6, 110), (3, 900), (0, 200), (1, 110), (0, 90), (2, 110), (0, 90), (1, 110), (0, 100)]}, None)
    kids = np.zeros((240, 320), bool)
    for c in s.clips_:
        if c["name"] in ("girl", "boy", "dog", "toys"):
            X, Y = s.grid(c["win"])
            kids[s.small(c["win"])] |= s.down(c["fn"](X, Y, 0)[1]) > 0.35
    lights(s, kids)
    s.wake(["turn", "wheel", "snowlight", "light"], ~kids)
    s.frame(K.PLUM)
    w = s.win(ROBIN[0] - 10, ROBIN[1] - 16, ROBIN[0] + 9, ROBIN[1] + 2)              # the robin sits on it
    s.hide[s.small(w)] = False
    s.greeting("Happy Holidays", 140, 30, 24, bend=0)
    for x0, y0, x1, y1 in ((82, 142, 98, 164), (208, 184, 228, 200), (199, 132, 224, 152), (236, 128, 251, 146)):    # faces
        s.heavy[y0:y1, x0:x1] = 5
    s.script = story()
    return s


TN, WN = 28, 16


def one(*q):
    """oneof: each of q is a list of commands."""
    return [("oneof",) + tuple(len(a) for a in q)] + [c for a in q for c in a]


def story():
    """A while at the window. The horses never stop; the train comes when it comes."""
    small = one([("play", "girl", "blink")], [("play", "dog", "wag")], [("play", "toys", "blink")], [("play", "boy", "toes")], [("play", "dog", "ear")], [("play", "girl", "blink"), ("wait", 0.5), ("play", "toys", "nod")])
    body = small + [("wait", 2.5)] + small + [("wait", 3)]
    return ([("loop", "horses", "go"), ("wait", 4), ("play", "girl", "blink"), ("wait", 3), ("play", "train", "go"), ("wait", 1.2), ("play", "dog", "head"), ("wait", 0.6), ("play", "boy", "hop"), ("wait", 5)]
            + [("times", 2, len(body))] + body
            + [("play", "girl", "point"), ("wait", 0.9), ("play", "boy", "hop"), ("wait", 1.0), ("play", "dog", "wag"), ("wait", 4)] + small
            + [("wait", 2), ("play", "train", "go"), ("wait", 3), ("maybe", 60, 1), ("play", "girl", "level"), ("wait", 1.5), ("play", "dog", "bird"), ("wait", 6)]
            + [("play", "toys", "tilt"), ("wait", 3), ("play", "dog", "head"), ("wait", 0.8), ("play", "toys", "tilt2"), ("wait", 4)]
            + [("times", 2, len(body))] + body
            + [("play", "toys", "nod"), ("wait", 1), ("play", "boy", "look"), ("wait", 4), ("play", "train", "go"), ("wait", 0.8), ("play", "girl", "point"), ("wait", 0.5), ("play", "dog", "wag"), ("wait", 6)])


GP = [dict(), dict(eye="shut"), dict(arm="lift"), dict(arm="point"), dict(look="level")]


FLAKES = 5                                       # frames of the snow: a flake falls five steps and the next on its track goes on
TONES = 6                                        # grounds it is seen against


def snowfall(s, kids):
    """Snow in three depths, near ones big and quick, all of one run: FLAKES x TONES colours. A flake is there only where the picture
    under all of it is very nearly one of TONES colours, so that nothing is seen of it while it is dark."""
    px = np.clip(s.down(s.rgb), 0, 1)
    L = F.oklab(px)
    X, Y = np.meshgrid(np.arange(320) + 0.5, np.arange(240) + 0.5)
    m = ~kids & (openings(X, Y) > 0.6) & (X > 11) & (X < 309) & (Y > 17) & (Y < 229)
    m &= ~((X > 48) & (X < 232) & (Y > 17) & (Y < 46))               # (the name)
    m &= ~((Y > 187) & (X < 268)) | ((Y > 201) & (X < 20))
    cen = np.concatenate([F.oklab(np.stack([rgb8(c) for c in STREET])), F.kmeans(L[m & (X < 271) & (L[..., 0] < 0.45)], TONES - 4, limit=9000)])
    d = ((L[..., None, :] - cen) ** 2).sum(-1)
    tone = d.argmin(-1)
    ok = m & (np.sqrt(d.min(-1)) < np.where(X > 271, 0.050, 0.042))
    col = np.array([px[ok & (tone == k)].mean(0) for k in range(TONES)], np.float32)
    ph = np.full((240, 320), -1, np.int32)
    rng = np.random.default_rng(12)
    big = [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)]
    for shape, speed, tracks, sway in ((big, 4.0, 26, 2.4), ([(0, 0), (0, 1), (1, 0), (1, 1)], 2.8, 56, 1.8), ([(0, 0)], 1.6, 64, 1.0)):
        for i in range(tracks):
            x0 = rng.uniform(10, 308) if len(shape) > 1 or i % 2 else rng.uniform(270, 308)
            y, w1, st = 10 - rng.uniform(0, FLAKES * speed), rng.uniform(0, TAU), 0
            while y < 230:
                x = x0 + 0.10 * y + sway * math.sin(w1 + y / 17.0)
                q = [(int(y) + a, int(x) + b) for a, b in shape]
                if all(0 <= a < 240 and 0 <= b < 320 and ok[a, b] and ph[a, b] < 0 for a, b in q) and len({tone[a, b] for a, b in q}) == 1:
                    if not ((17 < y < 46 or x > 270 and len(shape) > 1) and (i + st // FLAKES) % 3):        # (few before the name, and no more in the street than its width bears)
                        for a, b in q:
                            ph[a, b] = st % FLAKES
                y += speed
                st += 1

    def go(X, Y, f):
        rgb = np.where((ph == f)[..., None], np.array([0.94, 0.97, 1.0], np.float32), col[tone])
        return rgb.repeat(2, 0).repeat(2, 1), 1.0
    s.animate("snow", s.all, go, FLAKES, FLAKES * TONES, 100, free=ph >= 0)


def both(a, b):
    k = b[1][..., None]
    return a[0] * (1 - k) + b[0] * k, np.maximum(a[1], b[1])


ROBIN = (188.0, 232.6)


def robin(X, Y, k=0):
    """A robin on the card's own edge. k 1: he looks round; 2: he hops; 3: he bows."""
    x, y = X - ROBIN[0], Y - ROBIN[1] + (3.0 if k == 2 else 0)
    P = []
    BR = ["#1c0c10", "#4a2818", "#7c4c28", "#b47c48", "#e8bc80"]
    add = lambda d, c, **o: P.append((d, c, dict(dict(light=(-0.2, -0.95), outline=0.6), **o)))  # noqa: E731
    U, V = turned(x, y, (0, -4), 14 if k == 3 else 0)
    for a in (-0.9, 1.3):
        add(taper(x, y, (a, -2.6), (a + 0.3, 0), 0.45, 0.45), BR, tone=0.1 + 0 * x, outline=0)
    add(poly(U, V, [(-3, -5.6), (-8.6, -3.6), (-7.8, -2.2), (-2.6, -3.4)]), BR, tone=0.36 + 0 * x)
    add(ellipse(U, V, (0, -5.2), 4.4, 3.5, 14), BR, r=3, bias=0.0)
    add(ellipse(U, V, (1.6, -3.7), 2.6, 1.9), KCREAM, tone=0.78 + 0 * x, outline=0)
    sg = -1 if k == 1 else 1
    h = (1.8, -8.8)
    add(circle(U, V, h, 2.9), BR, r=2.6, bias=0.06)
    add(blob(U, V, [(h[0] + sg * 2.8, h[1] - 0.6), (h[0] + sg * 1.0, h[1] - 0.4), (h[0] - 0.6, h[1] + 2.4), (1.2, -4.0), (4.2, -4.2), (5.2, -6.4)], 4), RED, tone=0.62 - 0.03 * y * 0 + 0 * x, outline=0)
    add(poly(U, V, [(h[0] + sg * 2.5, h[1] - 0.9), (h[0] + sg * 4.8, h[1] + 0.1), (h[0] + sg * 2.5, h[1] + 0.6)]), GOLD, tone=0.45 + 0 * x, outline=0.3)
    add(circle(U, V, (h[0] + sg * 1.2, h[1] - 0.9), 0.75), KDARK, tone=0 * x, outline=0)
    add(poly(U, V, [(-2.6, -7.2), (1.4, -5.8), (-1.6, -2.8), (-5.4, -3.6)] if k != 2 else [(-1.6, -6.0), (1.4, -6.6), (-3.0, -11.6), (-5.4, -10.4)]), BR, tone=0.30 + 0 * x, outline=0.3)
    return figure(P, X, Y, line_=(0.08, 0.03, 0.08))


def cutout(q, d):
    return q[0], q[1] * aa(d)


def clip(s, name, bb, fn, poses, seqs, hold):
    """A clip that keeps behind what the shop front has over it: whatever is wood is not free."""
    w = s.win(*bb)
    free = None
    if name in ("horses", "train"):
        X, Y = s.grid(s.all)
        free = s.down(openings(X, Y)) < 0.4
        yy = (np.arange(240) >= 152)[:, None]
        free = free & (yy if name == "train" else ~yy)
        g = s.win(60, 130, 120, 222)
        X, Y = s.grid(g)
        for q in GP:
            free[s.small(g)] &= s.down(girl(X, Y, **q)[1]) < 0.05
    s.clip(name, w, fn, poses, seqs, hold=hold, free=free, dither=0)


if __name__ == "__main__":
    build().save()
