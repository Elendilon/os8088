#!/usr/bin/env python3
"""THE HEARTH, a postcard: Christmas Eve by the fire. Mrs. Claus knits in her rocking chair, the cat sleeps on the rug, and the lights on the tree go
slowly from colour to colour, up and round it, each lighting the needles, the glass and the tinsel about it.

The room is that of FIRESIDE's `hearth` (its lowest 240 units: s.oy = 480), at 240 real lines, furnished from its `home` and with the Mrs. Claus of its `cast`.

    python3 apps/postcard/art/hearth.py              builds out/hearth.json and out/hearth.png
    python3 apps/postcard/art/hearth.py look DIR     fast, and stills in DIR to look at
"""
import importlib.util
import math
import os
import sys

import cardkit as K                             # first: it tells firekit that this is a card
import firekit as F
import numpy as np
from firekit import aa, box, circle, curve, ellipse, lerp, noise, poly, ramp, relief, rgb8, seg, smooth, taper

import cast

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))


def fireside(name):
    """A module of apps/fireside/art under a name of its own: there is a hearth.py there too."""
    q = importlib.util.spec_from_file_location("fs_" + name, os.path.join(F.HERE, name + ".py"))
    m = importlib.util.module_from_spec(q)
    q.loader.exec_module(m)
    return m


H = fireside("home")                            # the furniture: hearth.py's own, painted once more and better
OLDROOM = fireside("hearth")                    # the window without curtains, the stool

# ------------------------------------------------------------------------------- where things are --
FC, BED = H.FC, H.BED
TREE = (56.0, 690.0, 502.0, 46.0)               # the trunk's x, the foot of the lowest boughs, the tip, the half width
WIN = (243, 520, 299, 579)
STOOL = (113.0, 660.0)
AT = (266.0, 702.0)                             # where the near runner of her chair stands
CATAT, CATZ = (161.0, 694.0), 1.12
for m_ in (H, OLDROOM):
    m_.TREE, m_.WIN, m_.STOOL = TREE, WIN, STOOL


def strokes(p, bb, list_, cols, over=2, lit=1.0):
    """fireside's, on a card (where the picture's top is not unit 0)."""
    s = p.s
    w = s.win(*bb)
    x0, y0 = w[1].start / F.SS, w[0].start / F.SS * F.ASPECT + s.oy
    tab = [H.shade_of(cols, k / 31.0) for k in range(32)]

    def fn(d, P):
        k = F.SS * over
        for (a, b), wd, tone, _ in list_:
            d.line([P(*a), P(*b)], fill=tab[int(np.clip(tone, 0, 1) * 31)], width=max(1, int(round(wd * k * 0.92))))
    rgb, a = F.pil((w[0].stop - w[0].start, w[1].stop - w[1].start), x0, y0, fn, over)
    p.put(w, rgb, np.clip(a * 1.25, 0, 1), lit)
    if getattr(p, "cover", None) is not None:
        p.cover[s.small(w)] |= F.Scene.down(np.asarray(a)) > 0.32
    return w, a


H.strokes = OLDROOM.strokes = strokes
H.boughs = lambda *a, f=H.boughs: f(*a, tiers=14)                       # closer: at 240 lines one saw between the last two


# ------------------------------------------------------------------------------------- the still room --
def beam(p):
    """The great beam that carries the loft: hewn flat, dark with smoke. The greeting lies on it."""
    s = p.s
    y0, y1 = 489.0, 517.0
    w = s.win(0, 480, 320, 540)
    X, Y = s.grid(w)
    glass = (X > WIN[0]) & (X < WIN[2]) & (Y > WIN[1]) & (Y < WIN[3])
    s.shade(w, 0.72 * smooth(536, y1, Y) * (Y > y1 - 1) * ~glass, (0.03, 0.01, 0.02))
    wob = (noise(X, Y * 0, (57, 1), 21) - 0.5) * 2.6
    m = aa(Y - y1 - wob, 1.0)
    t = 0.30 + 0.24 * (F.grain(X, Y - 0.012 * X, 8, 1.5, 0.35) - 0.5) + 0.05 * smooth(y0 + 6, y1, Y)
    ad = noise(X, Y, (19, 9), 14)                                       # the broad axe's facets
    t = t + 0.10 * (ad - 0.5)
    rgb = ramp(["#120605", "#26100a", "#3e1c0e", "#5c2c14", "#84441c"], F.steps(t * 1.05, 8, 0.4))
    lip = np.exp(-((Y - y1 - wob + 1.4) / 1.1) ** 2)                     # its lower edge has the fire
    rgb = rgb + lip[..., None] * rgb8("#d8742c") * (0.16 + 0.50 * np.exp(-((X - FC) / 80) ** 2))[..., None]
    s.paint(w, rgb, m)
    s.paint(w, (0.03, 0.01, 0.015), m * (Y < y0 + 1.2) * 0.8)


def night(p):
    """Behind the panes: deep blue, a moon, hills, pines under snow, a hut where they are still up. Frost in the corners; the room in the glass."""
    OLDROOM.PANE = "#16245c"
    s = p.s
    OLDROOM.window(p)
    x0, y0, x1, y1 = WIN
    w = s.win(x0, y0, x1, y1)
    X, Y = s.grid(w)
    for x, y, k in ((250.5, 549.0, 1.0), (258.5, 546.0, 0.8)):           # the mantel's candles, once more, in the glass
        q = np.hypot((X - x) * 1.1, Y - y)
        s.glow(w, k * (0.34 * np.exp(-(q / 3.4) ** 1.3) + 0.75 * aa(ellipse(X, Y, (x, y), 1.0, 2.4))), rgb8("#ffa850"))
    fern, bx, by = [], [x0, x0 + 19, x0 + 38, x1], [y0, y0 + 20, y0 + 40, y1]
    for i, j, sx, sy in ((0, 0, 1, 1), (2, 0, -1, 1), (0, 1, 1, -1), (1, 0, -1, 1), (2, 1, -1, -1), (0, 2, 1, -1), (1, 1, 1, -1)):
        ax, ay = bx[i] + 1.5 if sx > 0 else bx[i + 1] - 1.5, by[j] + 2 if sy > 0 else by[j + 1] - 3
        for k in range(3):
            q = 0.20 + 0.56 * k
            ln = 8.6 - 1.4 * k + 2.0 * H.rnd(i, j, k)
            tip = (ax + sx * ln * math.cos(q), ay + sy * ln * math.sin(q))
            fern.append((((ax, ay), tip), 0.6, 0.74, 0))
            for f in (0.35, 0.6, 0.85):
                mx, my = ax + (tip[0] - ax) * f, ay + (tip[1] - ay) * f
                for sg in (-1, 1):
                    fern.append((((mx, my), (mx + sx * 2.4 * math.cos(q + 0.9 * sg), my + sy * 2.4 * math.sin(q + 0.9 * sg))), 0.5, 0.56, 0))
    old = p.L[w].copy()
    p.L[w] = 1.0
    strokes(p, (x0, y0, x1, y1), fern, H.SNOW, over=2)
    p.L[w] = old


def room(s):
    """Everything that stands still. -> the painter, with what the runs want to know."""
    p = H.Pic(s)
    w = s.all
    X, Y = s.grid(w)
    p.L[w] = H.room_light(X, Y)
    H.room_wall(p)
    night(p)
    H.room_floor(p)
    H.fireplace(p)
    p.stone = s.rgb.copy()
    logs(p)
    keep, p.before = p.before, np.zeros((s.h, 320), bool)
    H.dogs(p)
    p.dogs, p.before = p.before, keep
    H.warming_pan(p, 101, 497)
    beam(p)
    H.woodpile(p)
    M = H.MANTEL
    H.mantel(p)
    for x, h, q in ((92, 9, False), (103, 14, False), (217, 13, False), (228, 7, True)):
        H.candle(p, x, M, h, saucer=q)
    H.clock(p, FC, M - 1)
    H.garland(p, [(86, M + 4), (104, M + 10), (124, M + 3), (142, M + 9), (160, M + 3), (178, M + 9), (196, M + 3), (216, M + 10), (234, M + 4)], 0.86, 3)
    for x, y, z, c, k, i, t, q in ((113, 12, 1.10, H.RED, "stripe", 2, H.SHAWL, None), (135, 9, 0.88, H.SHAWL, "argyle", 1, H.RED, None), (181, 9, 0.88, H.BLUE, "paw", 3, None, None), (203, 12, 1.10, H.CRIM, "flake", 4, H.LINEN, None)):
        H.stocking(p, x, M + y, z, c, k, i, t, q)
    # (the rug lies a little higher than it did: the card's edge would cut it)
    keep, s.oy, was = s.oy, s.oy + 6, s.rgb.copy()
    H.rug(p)
    s.oy = keep
    p.rug = F.Scene.down(np.abs(s.rgb - was).max(-1)) > 0.03
    p.floor = s.rgb.copy()                                              # what the fire's light flows over: see pool()
    p.cover = np.zeros((s.h, 320), bool)
    tips = H.tree(p)
    p.fir, p.cover = p.cover, None
    was = s.rgb.copy()
    H.dress_tree(p, tips)
    p.things = F.Scene.down(np.abs(s.rgb - was).max(-1)) > 0.03           # what hangs on it
    for x, y in p.wicks:
        w = s.win(x - 26, y - 26, x + 26, y + 22)
        X, Y = s.grid(w)
        s.glow(w, 0.30 * np.exp(-np.hypot(X - x, Y - y + 2) / 8.0), rgb8("#ff9c38"))
    c = (TREE[0], TREE[2] - 5.0)
    w = s.win(c[0] - 34, c[1] - 14, c[0] + 34, c[1] + 34)
    X, Y = s.grid(w)
    s.glow(w, 0.46 * np.exp(-np.hypot(X - c[0], Y - c[1]) / 12.0), rgb8("#ffb440"))
    p.dressed = s.rgb.copy()
    OLDROOM.stool(p)
    gifts(p)
    H.shadow_at(p, AT[0] + 2, AT[1] + 1, 50, 5.5, 0.62)
    H.shadow_at(p, CATAT[0] + 16, CATAT[1] + 12, 27, 5.0, 0.72)
    return p


def horse(X, Y):
    """home.py's rocking horse; its dapples only on the horse (there they went on into the air behind it)."""
    P = H.rocking_horse(X, Y, 29, 711, 1.0)
    for i, (d, c, o) in enumerate(P):
        if np.isin(np.unique(d), (-1.0, 1.0)).all():
            P[i] = (np.maximum(d, P[i - 1][0] + 1.0), c, o)
    return P


def gifts(p):
    s = p.s

    def put(bb, parts, sx, sy, a, k=1.12, lit=1.0):
        H.shadow_at(p, sx - 2, sy, a, 4.2, 0.8)
        w = s.win(*bb)
        X, Y = s.grid(w)
        rgb, al = H.figure(parts(X, Y), X, Y, outline=0.9, line_=H.INKR, light=(0.6, -0.65))
        p.put(w, rgb * k, al, lit)
    put((4, 646, 44, 706), lambda X, Y: H.gift_parts(X, Y, 11, 672, 34, 700, H.SHAWL, H.RED, 7, "plain", H.FIR), 22, 700, 17, 1.5)
    put((58, 648, 104, 704), lambda X, Y: H.hatbox(X, Y, 80, 694, 11.5, 17, H.CRIM, H.LINEN, H.GOLD), 80, 697, 15, 1.05)
    put((36, 646, 70, 712), lambda X, Y: H.nutcracker(X, Y, 53, 703, 1.0), 53, 703, 10, 1.15)
    put((4, 660, 60, 716), horse, 29, 710, 22, 1.0, 0.36)
    put((60, 684, 96, 714), lambda X, Y: H.drum(X, Y, 76, 707, 10.0, 13.0), 76, 709, 13, 1.05)


# ------------------------------------------------------------------------------------ what moves by colours --
TF, TMS = 48, 140                               # the tree's loop: four colours, a breath between them
LAMPS = [rgb8("#ff2c18"), rgb8("#ffa41c"), rgb8("#30e058"), rgb8("#3c86ff")]


def lamp(th):
    """The light of a bulb at th (0..1) of its round: red, amber, green, blue; it sinks before it changes. -> (colour, how bright)"""
    q = (th % 1.0) * 4
    i, f = int(q), q - int(q)
    b = 0.22 + 0.78 * float(smooth(0.0, 0.26, f) * (1 - smooth(0.80, 1.0, f)))
    return LAMPS[i], b


PH = 6                                          # as many places in the round as the bulbs have: the light of each is a history of its own


def strings(tree):
    """Where the bulbs hang: (x, y, radius, phase). Each string goes round and up, and the colours go along it."""
    cx, foot, tip, half = tree
    out, n = [], 0
    for j, (y, sag) in enumerate(((525, 5), (551, 8), (582, 10), (614, 12), (646, 13), (675, 10))):
        c = curve(H.swag(cx, foot, tip, half, y, sag), 3)
        acc, want = 0.0, 5.0 + 3.0 * (j % 2)
        for a, b in zip(c, c[1:]):
            ln = math.dist(a, b)
            while want <= acc + ln:
                f = (want - acc) / ln
                x, y_ = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + 1.6 * (-1) ** n
                r = (2.0, 2.5, 2.0, 3.0)[n % 4] if j else 2.0
                o = 0.0 if r == 2.5 else 0.5                             # five pixels across, or four, or six
                o = 0.5 if r == 2.5 else 0.0
                out.append((math.floor(x) + o, math.floor(y_) + o, r, n % PH))
                n += 1
                want += 12.6
            acc += ln
    return out


def lit_by(s, win, bulbs, reach):
    """The picture in win, a pixel at a time, with every bulb's light on it: histories (frames, h, w, 3), and what each pixel is:
    -1 not lit, 0 lit, 1 + p a bulb of phase p, 1 + PH + p the glow round it, 99 the glint on its glass."""
    sw = s.small(win)
    b = s.down(s.rgb[win])
    X, Y = np.meshgrid(np.arange(sw[1].start, sw[1].stop) + 0.5, np.arange(sw[0].start, sw[0].stop) + 480.5)
    fall = np.zeros((PH,) + X.shape, np.float32)
    kind = np.full(X.shape, 0, np.int32)
    for x, y, r, ph in bulbs:
        d = np.hypot(X - x, Y - y)
        fall[ph] += np.exp(-(np.maximum(d - r, 0) / reach) ** 1.35) * (0.62 + 0.18 * r)
    for x, y, r, ph in bulbs:
        d = np.hypot(X - x, Y - y)
        kind = np.where((d < r + 1.25) & ((kind == 0) | (kind > PH)), 1 + PH + ph, kind)
    for x, y, r, ph in bulbs:
        kind = np.where(np.hypot(X - x, Y - y) < r + 0.12, 1 + ph, kind)
        kind = np.where((np.abs(X - x + 0.35 * r) < 0.55 + 0.4 * (r > 2.6)) & (np.abs(Y - y + 0.35 * r) < 0.55 + 0.4 * (r > 2.6)), 99, kind)
    kind = np.where((kind == 0) & (fall.max(0) < 0.05), -1, kind)
    lum = b.max(-1)
    out = []
    for k in range(TF):
        L = np.zeros(X.shape + (3,), np.float32)
        for j in range(PH):
            c, v = lamp(k / TF - j / PH)
            L += fall[j][..., None] * c * v
        L = L / (1 + 0.30 * L.max(-1, keepdims=True))
        out.append(np.clip(b * (0.88 - 0.40 * L.max(-1, keepdims=True) + 0.9 * L) + L * (0.02 + 1.05 * np.minimum(lum, 0.62) ** 0.9)[..., None], 0, 1))
    return np.array(out, np.float32), kind


def few(P, n, weight=None):
    """n histories for the rows of P (pixels, frames, 3): real ones, the nearest to each middle. -> P with only those in it"""
    L = F.oklab(P[:, ::max(1, P.shape[1] // 16)]).reshape(len(P), -1)
    cen = F.kmeans(L, n, limit=9000, weight=weight)
    a = F.assign(L, cen)
    o = P.copy()
    for k in range(len(cen)):
        m = np.flatnonzero(a == k)
        if len(m):
            o[m] = P[m[((L[m] - cen[k]) ** 2).sum(1).argmin()]]
    return o


def shares(s, group, parts, frames, ms):
    """animate(), but every part gets the colours it is worth: parts = [(how many, [(win, fn, free), ...]), ...]. (The compiler shares a group's colours
    by how many pixels ask, and a wisp of steam has few.)"""
    n, taken = sum(q for q, _ in parts), np.zeros((s.h, 320), bool)
    for q, items in parts:
        got, rows = [], []
        for win, fn, free, *over in items:
            sw = s.small(win)
            X, Y = s.grid(win)
            b, fr = s.rgb[win], []
            for k in range(frames):
                rgb, a = fn(X, Y, k)
                fr.append(s.down(np.clip(lerp(b, np.clip(rgb, 0, 1), np.clip(np.broadcast_to(a, X.shape), 0, 1)), 0, 1)))
            fr = np.array(fr, np.float32)
            mv = ((fr.max(0) - fr.min(0)).max(-1) > 0.04) & ~taken[sw]
            if free is not None:
                mv &= free[sw]
            taken[sw] |= mv
            got.append((win, fr, mv, bool(over)))
            rows.append(fr[:, mv].transpose(1, 0, 2))
        P = np.concatenate(rows)
        P = few(P, q)
        at = 0
        for win, fr, mv, over in got:
            c = int(mv.sum())
            r = fr.transpose(1, 2, 0, 3).copy()
            r[mv] = P[at:at + c]
            at += c
            big = np.repeat(np.repeat(r, 2, 0), 2, 1)
            fm = np.zeros((s.h, 320), bool)
            fm[s.small(win)] = mv
            s.animate(group, win, lambda X, Y, k, big=big: (big[:, :, k], np.ones(X.shape, np.float32)), frames, n, ms, free=fm, over=over)


def treelights(p, n=42):
    """The bulbs of the tree and of the mantel's fir. A colour each for a bulb's glass and for the glow round it, by phase; the others go to what they light."""
    s = p.s
    p.bulbs = strings(TREE)
    M = H.MANTEL
    c = curve([(88, M + 6), (104, M + 11), (124, M + 5), (142, M + 10), (160, M + 5), (178, M + 10), (196, M + 5), (216, M + 11), (232, M + 6)], 8)
    b = []
    for i in range(12):
        x, y = c[int(round((i + 0.5) / 12 * (len(c) - 1)))]
        b.append((math.floor(x), math.floor(y), 2.0, i % PH))
    tm = p.fir | p.things
    tm &= F.Scene.down(np.abs(s.rgb - p.dressed).max(-1)) < 0.02          # not what stands before it
    small = F.Scene.down(s.rgb)
    got, firs = [], []
    for w, q, reach in ((s.win(0, 500, 124, 706), p.bulbs, 8.0), (s.win(80, M - 2, 240, M + 22), b, 4.6)):
        h, kind = lit_by(s, w, q, reach)
        sw = s.small(w)
        r = small[sw]
        on = tm[sw] if q is p.bulbs else (r[..., 1] > r[..., 0] * 0.95) | (kind > 0)
        # (a thing keeps its own colour: glass and sugar take the light only close to a bulb, the tinsel everywhere)
        if q is p.bulbs:
            gold = (r[..., 0] > 0.45) & (r[..., 1] > r[..., 0] * 0.55) & (r[..., 2] < r[..., 1] * 0.80)
            th = p.things[sw] & ~gold & (kind == 0)
            close = np.minimum.reduce([np.hypot(np.arange(sw[1].start, sw[1].stop)[None] + 0.5 - x, np.arange(sw[0].start, sw[0].stop)[:, None] + 480.5 - y) - r_ for x, y, r_, _ in q])
            on = on & ~(th & (close > 2.6))
            fir = ~p.things[sw]
        else:
            fir = r[..., 1] > r[..., 0]
        got.append((w, h, np.where(on, kind, -1)))
        firs.append(fir)
    rows, kinds = [], []
    for (w, h, kind), fir in zip(got, firs):
        m = kind == 0
        r = h[:, m].transpose(1, 0, 2)
        mv = (r.max(1) - r.min(1)).max(-1) > 0.036
        kind[m] = np.where(mv, 0, -1)
        rows.append(r[mv])
        kinds.append(fir[m][mv])
    N, fir = np.concatenate(rows), np.concatenate(kinds)
    f = 20
    N[fir], N[~fir] = few(N[fir], f), few(N[~fir], n - 2 * PH - f)
    at = 0
    for w, h, kind in got:
        m = kind == 0
        r = h.transpose(1, 2, 0, 3)
        r[m] = N[at:at + m.sum()]
        at += int(m.sum())
        for ph in range(PH):
            col = [lamp(k / TF - ph / PH) for k in range(TF)]
            r[kind == 1 + ph] = [np.clip(q * (0.26 + 0.86 * v) + 0.20 * max(0.0, v - 0.45), 0, 1) for q, v in col]
            r[kind == 1 + PH + ph] = [np.clip(q * (0.07 + 0.50 * v) + np.array([0.01, 0.03, 0.02]), 0, 1) for q, v in col]
        sw = s.small(w)
        s.rgb[w] = np.where(np.repeat(np.repeat(kind == 99, 2, 0), 2, 1)[..., None], rgb8("#fff2dc"), s.rgb[w])
        s.flat[sw] |= kind == 99
        big = np.repeat(np.repeat(r, 2, 0), 2, 1)
        fm = np.zeros((s.h, 320), bool)
        fm[sw] = (kind >= 0) & (kind < 99)
        s.animate("tree", w, lambda X, Y, k, big=big: (big[:, :, k], np.ones(X.shape, np.float32)), TF, n, TMS, free=fm)


FF, FMS = 24, 80
#          x   height width phase turns lean
TONGUES = ((131, 22, 6.0, 0.10, 2, 2.0), (139, 36, 7.5, 0.62, 1, 3.0), (147, 46, 8.0, 0.30, 2, 3.5), (155, 58, 9.5, 0.86, 1, 4.0), (164, 64, 10.5, 0.42, 1, 5.0), (172, 52, 9.0, 0.08, 2, 4.0),
           (180, 42, 8.0, 0.55, 1, 3.5), (187, 28, 6.5, 0.25, 2, 2.5), (151, 30, 8.0, 0.15, 3, 2.5), (169, 31, 8.0, 0.70, 3, 2.5))


def flames(X, Y, k, tongues=TONGUES, bed=BED + 2, hot=0.90):
    """Tongues that stretch, bend and let go of their tips: flat tones, the hottest low and in the middle of each."""
    t = k / FF
    v = np.zeros(X.shape, np.float32)
    for x0, h0, wd0, ph, n, ln in tongues:
        a = TAU * (t * n + ph)
        h = h0 * (0.84 + 0.20 * math.sin(a) + 0.07 * math.sin(TAU * (t * 3 + 2 * ph)))
        f = (bed - Y) / h
        g = np.clip(f, 0, 1.2)
        cx = x0 + (ln * np.sin(a - TAU * 0.80 * f) + (FC - x0) * 0.30) * g ** 1.3
        wd = wd0 * np.clip(1 - f, 0, 1) ** 0.62 * (0.55 + 1.55 * g * np.clip(1 - g, 0, 1)) * (1 + 0.16 * np.sin(a * 2 - TAU * 1.7 * f))
        q = np.clip(1 - np.abs(X - cx) / np.maximum(wd, 0.01), 0, 1)
        z = q ** 0.72 * (1.08 - 0.62 * g) * (f > -0.2) * (f < 1)
        v = np.maximum(v, z) + 0.20 * np.minimum(v, z)
        u = (t * n + ph + 0.42) % 1.0                                    # the tip that has let go
        lx, ly, lr = x0 + (FC - x0) * 0.32 + ln * math.sin(TAU * (ph - 0.55 + 0.4 * u)), BED - h0 * (0.92 + 0.40 * u), 2.9 * (1 - u) ** 0.6
        if n < 3 and h0 > 20:
            z = np.clip(1.25 - np.hypot((X - lx) / max(lr, 0.1), (Y - ly) / max(lr * 2.0, 0.1)), 0, 1) * (0.60 - 0.25 * u)
            v = np.maximum(v, z)
    v = v * smooth(H.CROWN + 1, H.CROWN + 13, Y + 0 * X)
    tone = np.floor(np.clip(v * hot, 0, 0.999) * 7) / 6.0
    return ramp(H.FLAME, 0.05 + 0.95 * tone), np.where(v > 0.10, 1.0, 0.0) * aa(mouth(X, Y) + 1.0)


SPARKS = [(143, 0.0, 5, 0), (154, 0.4, 7, 3), (164, 0.7, 6, 5), (174, 0.2, 6, 1), (150, 0.9, 5, 6), (180, 0.55, 5, 4)]


def mouth(X, Y):
    """The fire's mouth without the seam that opening() has where the arch springs."""
    q = H.opening(X, Y)
    return np.where((np.abs(Y - H.SPRING) < 3) & (np.abs(X - FC) < H.HALF - 3), -3.0, q)


def logs(p):
    """Three split logs across the dogs, black where the fire has been, and a bed of coals under them."""
    s = p.s
    w = s.win(117, 610, 203, 664)
    X, Y = s.grid(w)
    m = aa(mouth(X, Y))
    bed = H.blob(X, Y, [(121, 657), (127, 651), (143, 648), (160, 650), (178, 648), (193, 651), (199, 657), (180, 660), (140, 660)])
    d1, d2, k = F.cells(X, Y, (5.6, 3.6), 7)
    round_ = np.clip(1 - d1 * 1.35, 0, 1)
    t = 0.16 + 0.55 * round_ + 0.16 * (k - 0.5) - 0.012 * np.abs(X - FC)
    s.paint(w, ramp(["#1a0606", "#5c1408", "#b4300a", "#f06c14", "#ffb040"], t), aa(bed) * m)
    p.coal = np.zeros((s.h, 320), bool)
    p.coal[s.small(w)] = F.Scene.down(aa(bed) * m) > 0.5
    p.before = np.zeros((s.h, 320), bool)
    for (a, b, r), n in ((((137, 634), (180, 631), 5.4), 1), (((186, 640), (141, 636), 5.4), 2), (((130, 646.5), (190, 648.5), 5.6), 3)):
        a, b = (a, b) if a[0] < b[0] else (b, a)
        d = seg(X, Y, a, b) - r
        th = math.atan2(b[1] - a[1], b[0] - a[0])
        v = (-(X - a[0]) * math.sin(th) + (Y - a[1]) * math.cos(th)) / r
        u = (X - a[0]) * math.cos(th) + (Y - a[1]) * math.sin(th)
        bark = noise(u, v * 5, (13, 1.5), 3 + n) - 0.5
        t = 0.34 - 0.18 * np.clip(v, -1, 0.6) + 0.42 * smooth(0.35, 1.0, v) + 0.34 * bark         # lit along its top by the flames, from under by the coals
        col = ramp(["#0a0406", "#24100a", "#4c200c", "#86400f", "#d8741c"], t)
        ck = np.abs(noise(u + 40 * n, v * 5, (6.5, 3.4), 9 + n) - 0.5) < 0.030                   # thin red cracks in the char
        col = np.where((ck & (np.abs(v) < 0.8))[..., None], rgb8("#f86818"), col)
        s.paint(w, (0.05, 0.01, 0.01), aa(d - 0.8) * m)
        s.paint(w, col, aa(d) * m)
        if n == 3:
            ragged = d + 2.6 * noise(X, Y * 0, (5, 1), 77) * (v < 0)             # the flames come over its edge here and there
            p.before[s.small(w)] |= s.down(aa(ragged) * m) > 0.5
            p.coal[s.small(w)] &= ~(s.down(aa(d)) > 0.4)
        rgb, al = H.endgrain(X, Y, (a[0] + 0.5, a[1]), r - 0.3, n + 4)
        s.paint(w, rgb * np.array([1.0, 0.74, 0.55], np.float32), al * m)
    s.glow(w, 0.16 * m * np.exp(-((X - FC) / 30) ** 2), rgb8("#ff7020"))


LITTLE = ((134, 9, 4.0, 0.20, 2, 1.6), (141, 13, 4.6, 0.65, 2, 2.0), (151, 9, 5.0, 0.05, 3, 1.6), (163, 12, 5.2, 0.90, 2, 2.0), (173, 15, 5.0, 0.45, 2, 2.0), (185, 9, 4.6, 0.80, 2, 1.6))    # they come up before the logs


def blaze(p):
    """All that moves in the fire's mouth: the light on the sooty bricks, the flames, the coals, the sparks that go up the flue."""
    s = p.s
    w = s.win(117, 584, 203, 662)
    X, Y = s.grid(w)
    q = mouth(X, Y)
    r = np.hypot((X - FC) / 1.15, Y - 640)
    big = lambda m: np.repeat(np.repeat(m[s.small(w)], 2, 0), 2, 1)  # noqa: E731
    coal, front = big(p.coal), big(p.before)
    d1, d2, cell = F.cells(X, Y, (5.6, 3.6), 7)

    def fn(X, Y, k):
        t = k / FF
        b = s.rgb[w]
        a = 0.62 * math.sin(TAU * t + 1.0) + 0.38 * math.sin(TAU * 3 * t)
        up = np.sin(TAU * 2 * t - (640 - Y) / 9.0 + X / 17.0)
        g = np.clip(0.30 * a + 0.34 * up, -1, 1) * np.exp(-(r / 52) ** 2) * (Y < 636)
        o = b * (1 + np.round(g * 6)[..., None] / 6 * np.array([0.9, 0.75, 0.6], np.float32))
        e = 0.5 + 0.5 * np.sin(TAU * (t + np.floor(cell * 6) / 6))
        o = np.where(coal[..., None], b * (0.62 + 0.62 * e)[..., None] + (0.12 * e ** 3)[..., None] * rgb8("#ffb050"), o)
        rgb, al = flames(X, Y, k)
        o = lerp(o, rgb, al * ~front)
        rgb, al2 = flames(X, Y, k, LITTLE, BED + 8.5, 0.72)
        o = lerp(o, rgb, al2)
        for x0, ph, sw, of in SPARKS:
            for back, col in ((1, "#d8501c"), (0, "#ffe08c")):
                j = (k - back + of) % 8
                y = 628 - 5.4 * j
                x = x0 + (FC - x0) * 0.05 * j + sw * math.sin(TAU * (ph + j / 9.0))
                m = (np.abs(X - math.floor(x) - 0.5) < 0.5) & (np.abs(Y - math.floor(y) - 0.5) < 0.5) & (al < 0.5)
                o = np.where(m[..., None], rgb8(col), o)
        return np.clip(o, 0, 1), aa(q)
    s.animate("fire", w, fn, FF, 34, FMS, free=~p.dogs)


def pool(p):
    """The fire's light on the stones and the boards: it runs out from the hearth in slow uneven waves."""
    s = p.s
    w = s.win(84, 516, 246, 712)
    gone = F.Scene.down(np.abs(s.rgb - p.floor).max(-1)) > 0.02
    X, Y = s.grid(w)
    # above the floor it is the stones that have it: no stocking, no clock, no log of the wall. (What only lies in a shadow is a stone still)
    old, now = F.Scene.down(p.stone[w]), F.Scene.down(s.rgb[w])
    k = now.sum(-1) / np.maximum(old.sum(-1), 1e-3)
    same = (np.abs(now - k[..., None] * old).max(-1) < 0.03) & (k < 1.03 + 0.3 * F.Scene.down((Y < 556).astype(np.float32)))
    sy = F.Scene.down(Y)
    gone[s.small(w)] |= (sy < 645) & ~(same & (F.Scene.down(H.body(X, Y)) < -1))
    q = H.opening(X, Y)
    r = np.hypot((X - FC) / 1.3, (Y - 652) * 1.1)
    amp = np.where(Y > 645, 0.38 * np.exp(-(np.maximum(r - 12, 0) / 58) ** 1.4), 0.50 * np.exp(-np.maximum(q, 0) / 11.0))
    ang = np.arctan2(Y - 646, X - FC)
    amp = np.where(q < 0, 0, amp)
    amp = np.where(Y < 600, np.maximum(amp, 0.21), amp)                  # and up the chimney's breast, with the candles'
    N = 24

    def fn(X, Y, k):
        t = k / N
        a = 0.6 * np.sin(TAU * t - r / 9.5 + 1.2 * np.sin(ang * 3)) + 0.4 * np.sin(TAU * 2 * t - X / 13.0 + 0.8 + r / 21)
        return np.clip(s.rgb[w] * (1 + (amp * a)[..., None] * np.array([1.0, 0.86, 0.62], np.float32)), 0, 1), np.ones(X.shape, np.float32)
    # the rug has five colours of its own: its light comes in three waves only, one behind the other
    band = np.floor(np.clip((np.hypot((X - FC) / 2.6, Y - 640) - 26) / 11.0, 0, 2.99))
    am = 0.30 * np.exp(-(np.maximum(r - 12, 0) / 70) ** 1.4)

    def wool(X, Y, k):
        a = np.sin(TAU * (k / N - band / 3.0)) * 0.72 + 0.28 * math.sin(TAU * 2 * k / N)
        return np.clip(s.rgb[w] * (1 + (am * a)[..., None] * np.array([1.0, 0.86, 0.62], np.float32)), 0, 1), np.ones(X.shape, np.float32)
    shares(s, "pool", [(12, [(w, fn, ~gone & ~p.rug)]), (14, [(w, wool, ~gone & p.rug)])], N, 110)


def snowfall(p):
    """Outside: three depths of it, the near flakes big and quick. Eight colours for what is bright, eight for what is dim."""
    s = p.s
    x0, y0, x1, y1 = WIN
    N = 8
    rng = np.random.default_rng(12)
    w = s.win(x0, y0, x1, y1)
    sw = s.small(w)
    sky = rgb8(OLDROOM.PANE)
    dark = np.abs(F.Scene.down(s.rgb[w]) - sky).max(-1) < 0.07
    lab = np.full(dark.shape, -1, np.int32)
    X, Y = np.meshgrid(np.arange(sw[1].start, sw[1].stop), np.arange(sw[0].start, sw[0].stop) + 480)
    for lay, cnt, sp in ((0, 13, 0.9), (1, 9, 1.55), (2, 4, 2.75)):
        for i in range(cnt):
            fx, z, y = x0 + (i + rng.uniform(0.1, 0.9)) * (x1 - x0) / cnt, rng.uniform(0, TAU), y0 - rng.uniform(0, sp * N)
            st = 0
            while y < y1:
                x = fx + 1.8 * math.sin(z + y / 9.0) + 0.10 * (y - y0) - 3
                a, b = math.floor(x), math.floor(y)
                if lay == 2:                                             # a big one is round: its middle, and less of its four sides
                    lab[(np.abs(X - a) + np.abs(Y - b) == 1) & dark & (lab < 0)] = N + st % N
                lab[(X == a) & (Y == b) & dark] = st % N + (N if lay == 0 else 0)
                st += 1
                y += sp
    s.rgb[w] = np.where(np.repeat(np.repeat(lab >= 0, 2, 0), 2, 1)[..., None], sky, s.rgb[w])

    def fn(X, Y, k):
        o = np.zeros(lab.shape + (3,), np.float32) + sky
        o[lab == k] = rgb8("#f4f8ff")
        o[lab == N + k] = rgb8("#7c96cc")
        return np.repeat(np.repeat(o, 2, 0), 2, 1), np.ones(X.shape, np.float32)
    fm = np.zeros((s.h, 320), bool)
    fm[sw] = lab >= 0
    s.animate("snow", w, fn, N, 16, 125, free=fm)


def air(p):
    """Small warm things of one clock: the candles and their light, the star's gleam, the cocoa's steam, the pendulum."""
    s = p.s
    N, MS, flames_, vapour, brass, gleam = 24, 120, [], [], [], []
    for i, (x, y) in enumerate(p.wicks):
        w = s.win(x - 18, y - 18, x + 18, y + 18)

        def fn(X, Y, k, x=x, y=y, i=i, w=w):
            j = (k + 7 * i) % N / N
            lean, h = 0.9 * math.sin(TAU * 2 * j), 7.4 + 0.9 * math.sin(TAU * (3 * j + 0.2))
            f = np.clip((y + 1.5 - Y) / h, 0, 1)
            d = np.abs(X - x - lean * f * f) - 1.9 * np.sqrt(np.clip(f + 0.12, 0, 1)) * (1 - f) ** 0.6 * 1.25
            d = np.where((Y > y + 1.6) | (Y < y + 1.5 - h), 2.0, d)
            q = np.hypot(X - x, Y - y + 2)
            g = (0.30 + 0.18 * math.sin(TAU * 2 * j + 1)) * np.exp(-(q / 8.0) ** 1.4)
            g = np.round(g * 14) / 14
            o = 1 - (1 - s.rgb[w]) * (1 - g[..., None] * rgb8("#ffa040"))
            return lerp(o, ramp(["#ff9a20", "#ffe060", "#fffbe0"], 0.5 - d * 0.6 + 0.2 * (f < 0.5)), aa(d, 0.8)), np.ones(X.shape, np.float32)
        flames_.append((w, fn, None))
    # the cocoa steams: two wisps that stand and curl, and puffs of white that go up in them, four places to a puff, over the stones in two tones
    x0, y0 = STOOL[0] - 10, STOOL[1] - 13
    w = s.win(x0 - 11, y0 - 40, x0 + 13, y0 + 1)
    X, Y = s.grid(w)
    h = (y0 - Y) / 38.0
    on, rise = np.zeros(X.shape, bool), np.zeros(X.shape, np.int32)
    for ph, off, tall, bend in ((0.10, -1.6, 0.98, 1.2), (0.62, 2.2, 0.66, 1.4)):
        c = x0 + off + (0.6 + 2.4 * np.clip(h, 0, 1)) * np.sin(TAU * (bend * h + ph))
        g = np.clip(h / tall, 0, 1)
        m = (np.abs(X - c) < 0.6 + 1.15 * np.sin(math.pi * g ** 0.8)) & (h > 0) & (h < tall)
        rise = np.where(m & ~on, np.floor((h * 2.1 + ph) * 4 + 0.25 * (X - c)).astype(int) % 4, rise)
        on |= m
    base = s.rgb[w].copy()
    dark = base.max(-1) < np.median(base[on].max(-1))
    for d in (True, False):
        base[on & (dark == d)] = base[on & (dark == d)].mean(0)

    def steam(X, Y, k):
        o = base.copy()
        for q in range(4):
            v = 0.44 + 0.40 * math.cos(TAU * (k / N - q / 4))
            m = on & (rise == q)
            o[m] = lerp(base[m], rgb8("#fff0e0"), v)
        return o, on.astype(np.float32)
    vapour.append((w, steam, None))
    # the pendulum behind its little door
    x, y, door, w0 = p.pend
    m = np.zeros((s.h, 320), bool)
    m[s.small(w0)] = door

    def swing(X, Y, k):
        q = 0.36 * math.sin(TAU * k / N)
        bx, by = x + 9.0 * math.sin(q), y - 2 + 9.0 * math.cos(q)
        d = np.minimum(circle(X, Y, (bx, by), 1.9), seg(X, Y, (x, y - 2), (bx, by)) - 0.4)
        return np.broadcast_to(ramp(H.GOLD, 0.68), X.shape + (3,)), 1.0 * (d < 0)
    brass.append((s.win(x - 8, y - 6, x + 8, y + 12), swing, m))
    # the star
    c = (TREE[0], TREE[2] - 5.0)
    w = s.win(c[0] - 18, c[1] - 16, c[0] + 18, c[1] + 18)

    def star(X, Y, k):
        d, th, a = H.star(X, Y, c, 10.5)
        b = 0.5 - 0.5 * math.cos(TAU * k / N)
        side = np.where(np.mod(th * 5 / TAU, 1) < 0.5, 1, -1)
        run = np.exp(-(((X - c[0]) * 0.8 + (Y - c[1]) - 26 * (k / N * 2 - 1)) / 4.0) ** 2)
        t = 0.62 + 0.18 * side + 0.45 * run
        rgb = np.where((d < 0)[..., None], ramp(H.GOLD, t), np.where((d < 0.9)[..., None], rgb8("#7a3c08"), rgb8("#ffd060")))
        ray = np.zeros(X.shape)
        for j in (0, 1, 3, 4):
            q = TAU * (j + 0.5) / 5
            ray = np.maximum(ray, seg(X, Y, (c[0] + 7.5 * math.sin(q), c[1] - 7.5 * math.cos(q)), (c[0] + 12.5 * math.sin(q), c[1] - 12.5 * math.cos(q))) < 0.6)
        return rgb, np.where(d < 0.9, 1.0, ray * round(b * 3) / 3)
    gleam.append((w, star, None, True))                                # it lies over the frame
    shares(s, "air", [(9, flames_), (8, vapour), (3, brass), (4, gleam)], N, MS)


# ------------------------------------------------------------------------------------------------ who lives here --
FUR = ["#0c080e", "#1e161e", "#382a30", "#5e4844", "#94694c", "#d89c6c"]


def cat_at(X, Y, breath=0.0, up=0.0, look=(0, 0), eyes="shut", tail=0.0, ear=0.0, nod=0.0):
    """The cat, curled on the rug with the fire at its back (after home.py's, with a head of its own). up: 0 chin on paws .. 1 head high."""
    X, Y = (X - CATAT[0]) / CATZ + 170.0, (Y - CATAT[1]) / CATZ + 701.0
    b, P, lt = breath, [], dict(light=(-0.45, -0.85))

    def add(d, c, **k):
        P.append((d, c, {**lt, **k}))
    bod = H.blob(X, Y, [(164, 707), (163, 699), (168, 692 - b * 0.5), (178, 687 - b), (190, 686.5 - b), (201, 692 - b * 0.6), (204.5, 701), (200, 709), (186, 711.5), (172, 711)])
    fur = 0.05 * np.sin((X * 0.8 + Y * 1.4) * 1.3 + 2 * np.sin(X * 0.4))
    add(bod, FUR, tone=relief(bod, 10, (-0.35, -0.9)) * 0.95 - 0.13 + fur)
    add(H.blob(X, Y, [(187, 704), (190, 696), (197, 694), (203, 700), (202, 708), (193, 711)]), FUR, r=7, bias=-0.10, outline=0.35)
    tp = [(202, 706), (196, 712.5), (184, 713.5), (176, 712.5 - tail * 2.0), (180 - tail * 1.5, 709.0 - tail * 5.0)] if tail else [(202, 706), (196, 712.5), (188, 713.6), (181, 713.4), (177, 712.6)]
    d = H.stroke_(X, Y, tp, 3.1, 2.3)
    add(d, FUR, r=3, bias=0.02)
    add(np.maximum(d, np.hypot(X - tp[-1][0], Y - tp[-1][1]) - 4.6), H.WHITE, r=3, bias=0.05, outline=0)
    hx, hy = round((170 - 1.0 * up) * CATZ) / CATZ, round((700.6 - 13.0 * up - 0.4 * b + nod) * CATZ) / CATZ
    if up > 0.05:                                                       # neck, white bib, a red collar with a bell
        nk = F.melt(taper(X, Y, (hx + 1, hy + 4), (173, 703), 5.6, 8.0), circle(X, Y, (173, 704), 7), 3)
        add(nk, FUR, r=6, bias=-0.06)
        add(H.blob(X, Y, [(hx - 3, hy + 6), (hx + 3, hy + 6), (174, 702), (171, 709), (166, 708), (165.5, 702)]), H.WHITE, r=4, bias=-0.02, outline=0)
        add(np.maximum(seg(X, Y, (hx - 5, hy + 8.2), (hx + 6, hy + 8.2)) - 1.1, nk), H.RED, r=1.4, bias=0.2, outline=0.3)
        add(circle(X, Y, (hx - 0.5, hy + 10.0), 1.5), H.GOLD, r=1.5, bias=0.2, outline=0.4)
    for px, py in ((164.6, 709.6), (173, 711)):
        add(ellipse(X, Y, (px, py), 4.6, 2.5), H.WHITE, r=2.6, bias=0.0)
        for k in (-1.2, 1.0):
            add(np.maximum(np.abs(X - px + 1.2 - k) - 0.3, np.abs(Y - py - 1.2) - 0.9), H.WHITE, tone=0.18 + 0 * X, outline=0)
    x, y = X - hx, Y - hy
    for sg in (-1, 1):
        ln = ear * (sg == 1)
        add(H.blob(x, y, [(sg * 8.0, -1.6), (sg * (8.6 + ln), -9.0 + ln * 1.5), (sg * 7.4, -10.4 + ln * 1.5), (sg * 1.8, -5.8)], 4), FUR, r=3, bias=0.06)
        add(H.blob(x, y, [(sg * 7.0, -4.6), (sg * (7.3 + ln), -8.0 + ln), (sg * 4.0, -5.8)], 3), ["#5a2c2c", "#a05c50", "#e09c8c"], tone=0.55 + 0 * x, outline=0)
    hd = H.blob(x, y, [(-9.2, -0.4), (-7.4, -5.4), (0, -7.0), (7.4, -5.4), (9.2, -0.4), (8.6, 3.6), (4.0, 6.8), (-4.0, 6.8), (-8.6, 3.6)])
    stripe = 0.16 * ((np.abs(np.abs(x) - 2.6) < 0.7) & (y < -3.0)) + 0.14 * ((np.abs(y - 1.6 - 0.12 * np.abs(x)) < 0.55) & (np.abs(x) > 6.2))      # a tabby's brow and cheeks
    add(hd, FUR, tone=relief(hd, 7, (-0.45, -0.85)) * 0.80 + 0.16 - stripe)
    add(np.maximum(H.blob(x, y, [(0, -5.4), (1.0, -1.4), (4.2, 0.9), (5.0, 3.8), (2.6, 6.2), (-2.6, 6.2), (-5.0, 3.8), (-4.2, 0.9), (-1.0, -1.4)]), hd + 0.4), H.WHITE, r=4, bias=0.08, outline=0)
    for sg in (-1, 1):
        ex, ey = sg * 4.3, -0.9
        if eyes == "shut":                                              # content: a dark bow, its ends up
            add(np.maximum(np.abs(y - ey - 0.9 + 0.20 * (x - ex) ** 2) - 0.50, np.abs(x - ex) - 2.5), FUR, tone=0 * x, outline=0)
            add(np.maximum(np.abs(y - ey + 0.7 + 0.10 * (x - ex) ** 2) - 0.6, np.abs(x - ex) - 2.2), FUR, tone=0.86 + 0 * x, outline=0)
        else:
            q = ellipse(x, y, (ex, ey), 2.7, 2.5)
            add(q, H.GOLD, tone=0.74 - 0.05 * (y - ey), outline=0.6, line=(0.03, 0.01, 0.02))
            add(np.maximum(ellipse(x, y, (ex + look[0], ey + look[1]), 1.25, 2.2), q), FUR, tone=0 * x, outline=0)
            add(circle(x, y, (ex + look[0] - 0.8, ey + look[1] - 1.1), 0.55), H.WHITE, tone=1 + 0 * x, outline=0)
    add(H.blob(x, y, [(-1.5, 1.4), (1.5, 1.4), (0, 3.0)], 2), ["#a04840", "#e8806c", "#ffb8a0"], tone=0.5 + 0 * x, outline=0)
    add(np.maximum(np.abs(y - 4.7 + 0.42 * (np.abs(x) - 1.5) ** 2) - 0.42, np.abs(x) - 3.0), FUR, tone=0.30 + 0 * x, outline=0)                       # it smiles
    rgb, a = H.figure(P, X, Y, outline=0.8, line_=(0.05, 0.02, 0.05), tones=8)
    return np.clip(rgb * np.array([1.18, 1.0, 0.84], np.float32), 0, 1), a


CAT_POSES = [dict(), dict(breath=0.6), dict(breath=1.2), dict(ear=1.4), dict(tail=0.7), dict(up=0.5), dict(up=1.0, eyes="open", look=(0.6, -0.6)), dict(up=1.0, eyes="shut"), dict(up=1.0, eyes="open", look=(0.1, 0.0))]


def ground(s):
    """From here on the card's own units, 0 at its top: the frame, the greeting and her clip know no others. What was given so far goes on thinking in the room's."""
    for j in s.jobs:
        j["items"] = [(w, (lambda X, Y, k, f=fn: f(X, Y + 480, k)), free, over) for w, fn, free, over in j["items"]]
    for c in s.clips_:
        c["fn"] = lambda X, Y, k, f=c["fn"]: f(X, Y + 480, k)
    s.oy = 0


def rocking(s, at, most=1400, far=2.2):
    """How far she leans in each step of the rocking, so that no step costs more than `most` pixels: the rows of the picture go over one band
    after another, the high ones first, as they do in a chair that rolls."""
    w = s.win(*cast.window(at))
    fn = cast.flat(s, w, lambda X, Y, q: cast.mrs_claus(X, Y, q, at), [dict(cast.FACE["knit"], a=a) for a in ANGLES], 60, at)
    px = [np.concatenate([c, o[..., None]], -1)[::2, ::2] for c, o in (fn(0, 0, k) for k in range(len(ANGLES)))]
    out, i = [0.0], ANGLES.index(0.0)
    for sg in (1, -1):
        last, j, way = i, i, []
        while 0 <= j + sg < len(ANGLES) and abs(ANGLES[j + sg]) <= far:
            if (px[j + sg] != px[last]).any(-1).sum() > most and j != last:
                way.append(ANGLES[j])
                last = j
            j += sg
        way[-1:] = [ANGLES[j]] if abs(ANGLES[j] - way[-1]) < 0.09 else [way[-1], ANGLES[j]]
        out = out + way if sg > 0 else way[::-1] + out
    return out


ANGLES = [round(k * 0.05, 2) for k in range(-60, 61)]


def who(p):
    s = p.s
    at = (AT[0], AT[1] - 480)
    way = rocking(s, at)
    o = way.index(0.0)
    names = []
    for a in way:
        names.append("knit" if a == 0 else "lean%+.2f" % a)
        cast.MRS[names[-1]] = dict(cast.FACE["knit"], a=a)
    swing = names[o:] + names[-2::-1] + names[1:o]
    n = len(names)

    def ms(q):                                                          # slow at the ends, quick through the middle
        e = abs(names.index(q) - o) / max(o, n - 1 - o)
        return int(95 + 60 * e ** 2) + (260 if q in (names[0], names[-1]) else 0)
    print("  the rock:", way)
    s.clip("mrs", **cast.mrs_clip(s, at, 1.0, acts=("still", "blink", "smile", "us"), hold="still", extra=dict(stitch=[("stitch%d" % k if k else "knit", 190) for k in (0, 1, 2, 3)] * 3 + [("knit", 200)], rock=[(q, ms(q)) for q in swing])))
    w = s.win(CATAT[0] - 16, CATAT[1] - 508, CATAT[0] + 42, CATAT[1] - 464)
    s.clip("cat", w, lambda X, Y, k: cat_at(X, Y + 480, **CAT_POSES[k]), len(CAT_POSES), dict(
        sleep=[(0, 420), (1, 320), (2, 640), (1, 320), (0, 420), (1, 320), (2, 640), (1, 320)],
        ear=[(0, 200), (3, 130), (0, 130), (3, 130), (0, 400)], tail=[(0, 200), (4, 260), (0, 200), (4, 300), (0, 300)],
        look=[(0, 200), (5, 260), (6, 1500), (7, 150), (6, 900), (8, 1300), (7, 500), (5, 400), (0, 300)]), "sleep", dither=0.0)


def light(p):
    """How the room follows the fire."""
    s = p.s
    X, Y = s.grid()
    d = np.hypot((X - FC) / 1.25, (Y - 640) * np.where(Y > 640, 1.4, 0.95))
    s.maps["fire"] = np.exp(-(d / 96) ** 1.6).astype(np.float32)

    def relight(mood, g, rgb, win):
        if not g:
            return rgb
        f = s.maps["fire"][win][..., None]
        return rgb * (1 + g * f * np.array([0.34, 0.25, 0.14], np.float32)) + g * f * 0.012
    s.relight = relight
    for bb, k in (((236, 548, 290, 606), 5.0), ((WIN[0], WIN[1], WIN[2], 552), 4.0),  ((200, 600, 290, 650), 1.6), ((140, 664, 212, 712), 1.8), ((8, 660, 96, 712), 1.6)):
        s.heavy[s.small(s.win(*bb))] = k
    s.flicker(ms=120, most=34)


def life():
    """About a hundred seconds of an evening. She begins and ends every act upright, so she is asked one thing after another; the cat does as it likes."""
    def oneof(*q):
        return [("oneof",) + tuple(len(a) for a in q)] + [c for a in q for c in a]

    def times(k, *q):
        return [("times", k, len(q))] + list(q)

    def cat(*q):
        return oneof(*[[("play", "cat", a)] for a in q], [("wait", 0.3)])
    rock, act = ("playw", "mrs", "rock"), lambda a: ("playw", "mrs", a)
    knits = times([1, 2], act("stitch"))
    return ([("wait", 1.0)] + times([2, 3], rock) + cat("ear", "tail") + knits + oneof([act("smile")], [act("blink")]) + times([1, 2], rock)
            + [act("us")] + knits + cat("tail", "ear") + times([2, 3], rock) + [("play", "cat", "look"), act("blink")] + knits + [act("smile")]
            + times([2, 3], rock) + cat("ear", "tail") + knits + [("maybe", 50, 1), act("smile")] + times([2, 3], rock) + [act("blink")] + knits + [("maybe", 60, 1), ("play", "cat", "tail"), rock])


def build(fast=False):
    s = K.Card("hearth", art=85, runs=170)
    s.oy = 480
    s.dither = 0.10
    if fast:
        s.thrift = 0.0
    p = room(s)
    if fast != "still":
        blaze(p)
        air(p)
        treelights(p)
        pool(p)
        snowfall(p)
        light(p)
        ground(s)
        who(p)
        cast.light(s)
    s.oy = 0
    s.frame(K.CRIMSON)
    s.greeting("Merry Christmas", 186, 25, 24)
    s.script = life()
    return s, p


def snap(s, path, crop=None, scale=4):
    """The painting itself, before any palette."""
    im = F.dac8(F.dac(F.Scene.down(np.clip(s.rgb, 0, 1))))
    if crop:
        im = im[crop[1]:crop[3], crop[0]:crop[2]]
    i = K.Image.fromarray(im)
    i.resize((i.size[0] * scale, i.size[1] * scale), 0).save(path)


if __name__ == "__main__":
    if sys.argv[1:2] == ["still"]:
        snap(build("still")[0], os.path.join(sys.argv[2], "still.png"))
    elif sys.argv[1:2] == ["look"]:
        s, p = build(True)
        s.save(sys.argv[2])
        s.sheet(os.path.join(sys.argv[2], "full.png"), [dict(line=0, sec=0.0)], 1, 4)
        s.sheet(os.path.join(sys.argv[2], "tree.png"), [dict(crop=(8, 20, 132, 230), sec=q) for q in (0.0, 1.7)], 2, 6)
        s.sheet(os.path.join(sys.argv[2], "cat.png"), [dict(crop=(140, 160, 210, 230), sec=0.0, poses=dict(cat=q)) for q in (0, 5, 6, 8)], 2, 8)
        s.sheet(os.path.join(sys.argv[2], "win.png"), [dict(crop=(228, 32, 312, 122), sec=q) for q in (0.0, 0.5)] + [dict(crop=(84, 122, 140, 182), sec=q) for q in (0.0, 0.5, 1.0, 1.5)], 2, 8)
        s.sheet(os.path.join(sys.argv[2], "mid.png"), [dict(crop=(84, 34, 244, 134), sec=0.9), dict(crop=(8, 150, 130, 232), sec=0.9), dict(crop=(230, 150, 320, 240), sec=0.9), dict(crop=(0, 0, 140, 60), sec=1.4)], 2, 6)
        c = s.clips_[0]
        s.sheet(os.path.join(sys.argv[2], "mrs.png"), [dict(crop=(192, 54, 312, 230), poses=dict(mrs=k)) for k in sorted({k for n, q in c["seqs"].items() if n != "rock" for k, _ in q} | {c["seqs"]["rock"][len(c["seqs"]["rock"]) * q // 4][0] for q in (1, 3)})], 5, 3)
        s.sheet(os.path.join(sys.argv[2], "faces.png"), [dict(crop=(232, 62, 296, 126), poses=dict(mrs=k)) for k in sorted({k for n in ("blink", "smile", "us") for k, _ in c["seqs"][n]})], 3, 7)
        s.sheet(os.path.join(sys.argv[2], "fire.png"), [dict(crop=(104, 98, 216, 190), sec=q) for q in (0.0, 0.4, 0.8, 1.2)], 2, 6)
    else:
        build()[0].save()
