#!/usr/bin/env python3
"""sclips.py - the display's clips and pages for EIGHT WAYS.

    python3 docs/plans/floppy-flipper/surf/clips/sclips.py [name ...]

Deterministic, some seconds, needs numpy and Pillow. With no names it rewrites everything beside
itself: eleven clips in the formats ../../clips/ffclips.py writes (<name>.json, .raw, .gif,
-sheet.png, mono-<name>.png), the pages of words that follow them (spages.json, spages.png,
mono-spages.png), reel.html (all of it at speed, in one file) and SCLIPS.md. With names it writes
those clips and nothing else. The drawing tools, the fonts, the sheets and the packing are
ffclips.py's, ../../esc/clips/eclips.py's, tools/ffdmd.py's and tools/ffpages.py's, imported
and not changed.

THE MEDIUM: 64 x 24 dots, four levels, 12 frames a second. A dot is a fifth taller than wide,
so what is round on the glass is AX = 1.2 dots wide for one high.

ONE FAMILY runs through the eleven:
  the ball    a beach ball: its panels go from pole to pole and turn with it.
  Ocho        a dome, two eyes under heavy lids, pupils that lie down. Three sizes.
  the pilot   one face from in front, one figure hanging by its hands, one cap.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.normpath(os.path.join(FF, "..", "..", ".."))
sys.path[:0] = [os.path.join(FF, "clips"), os.path.join(FF, "esc", "clips"), os.path.join(ROOT, "tools")]

import numpy as np                                             # noqa: E402
from PIL import Image, ImageDraw                               # noqa: E402
import ffclips as F                                            # noqa: E402
import eclips as E                                             # noqa: E402
import ffdmd                                                   # noqa: E402
import ffpages                                                 # noqa: E402
from ffclips import W, H, blank, setd, sprite                  # noqa: E402
from eclips import AX, box, frame, small, medium, line, path, at, polar, disc, ring, fillpoly, ease, rows_of  # noqa: E402

CLIPS = []


def clip(name, title, when, frames, fps=12):
    def deco(fn):
        CLIPS.append((name, fps, fn, title, when, frames))
        return fn
    return deco


def put_up(c, rows, x, y, v=None):
    """A sprite, in its own shades or (v) all in one."""
    sprite(c, rows if v is None else ["".join(ch if ch in ".0" else str(v) for ch in r) for r in rows], x, y)


# ---------------------------------------------------------------------------
# the family
# ---------------------------------------------------------------------------

def bball(c, x, y, r=4.4, turn=0):
    """The ball: a beach ball, its panels light and dark from pole to pole, and a dark dot of margin."""
    x, y = round(x * 2) / 2.0, round(y * 2) / 2.0
    d, _ = polar(x, y)
    c[d <= r + 1.2] = 0
    a, m = math.radians(turn), d <= r
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    u, v = (X - x) / AX / r, (Y - y) / r
    across, along = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    k = np.floor((across / np.sqrt(np.maximum(.02, 1 - .95 * along ** 2)) + 1) * 2.5).astype(int)
    c[m] = np.where(k % 2 == 0, 3, 1)[m]
    ring(c, x, y, r, 3)


# ---- the pilot -----------------------------------------------------------------------------------------------------
CAP = ["...3333333333333...",
       ".33333333033333333.",
       "3333333300033333333",
       ".33333333033333333.",
       "...1111111111111...",
       "...2222222222222...",
       "....22222222222...."]
HEAD = ["....22222222222....",
        "..221111111111122..",
        ".21111111111111112.",
        ".21000000100000012.",
        "2210000001000000122",
        "2210000001000000122",
        ".21000002220000012.",
        ".21111022222011112.",
        ".20000002220000002.",
        "3003333300033333003",
        "3333333333333333333",
        ".33333.00000.33333.",
        ".....211111112....."]


def pilot(c, x, y, look=(0, 0), wide=False, shut=False):
    """His face, 19 across, y the top of his bald head: eyes that look, a nose, a moustache with its ends up."""
    x, y = int(x), int(y)
    put_up(c, HEAD, x - 9, y)
    for s in (-1, 1):
        ex = x - 6 if s < 0 else x + 2
        if shut:
            box(c, ex, y + 3, 5, 3, 1), box(c, ex, y + 5, 5, 1, 3)
            continue
        box(c, ex, y + (2 if wide else 3), 5, 5 if wide else 4, 3)
        if wide:
            for q in ((ex, 2), (ex + 4, 2), (ex, 6), (ex + 4, 6)):
                setd(c, q[0], y + q[1], 0)
        else:
            box(c, ex, y + 3, 5, 1, 2)
        box(c, ex + 1 + (s < 0) + look[0], y + 4 + look[1], 2, 2, 0)


HANG = ["3.........3",
        "2..22222..2",
        "2.2111112.2",
        "22.33.33.22",
        ".2.30.03.2.",
        ".223121322.",
        "..3333333..",
        ".3..222..3.",
        "...22222...",
        "...22222...",
        "...22222..."]
LEGS = [["...22.22...", "..22...22..", "..2.....2..", ".33.....33."], ["...22222...", "...22.22...", "...2...22..", "..33....33."], ["...22222...", "...22.22...", "..22...2...", "..33....33."]]


def belly(c, doors, y=0):
    """The gondola from below and beside it, its windows cut off by the glass."""
    fillpoly(c, [(7, -6 + y), (57, -6 + y), (53, 3 + y), (46, 6 + y), (18, 6 + y), (11, 3 + y)], 1, 3)
    for x in (15, 24, 33, 42):
        box(c, x, -4 + y, 7, 5, 3)
    if doors:
        box(c, 21, 6 + y, 23, 1, 0)
        for s_, x in ((-1, 19), (1, 45)):
            line(c, x, 6 + y, *((x + s_ * 6, 8 + y) if doors == 1 else (x + s_ * 2, 12 + y)), 3)


@clip("gondola", "Come aboard", "the ball into the gondola, open only in HANG EIGHT", 36)
def gondola():
    """The airship's pilot at his window, by the lever marked OUT. The ball comes in and lands on his
    head, and comes to rest there in his cap. He looks up at it. He looks at you. He shuts his eyes a
    moment, and pulls the lever; and the floor opens under HIM. He goes, and the ball after him, and the
    cap a moment after that. From outside: he hangs from the doors by his hands, the ball drops out past
    him and off the bottom of the glass, and his cap comes down on his head."""
    out = []
    #        the ball: x, y, turn
    B = {3: (2, 14, 0), 4: (9, 8, 40), 5: (17, 4, 80), 6: (26, 3, 120)}
    for f in range(26):
        c = blank()
        q = f // 3                              # the cabin: its window, the sky going by
        for x, y, w in ((12 - q, 6, 7), (14 - q, 5, 3), (9 - q, 16, 5)):
            box(c, x, y, w, 1, 1)
        on = f >= 18                            # the lever
        small(c, "OUT", 48, 1, 3 if on else 2)
        box(c, 49, 21, 10, 3, 2)
        line(c, 54, 20, *((59, 14) if on else (50, 11)), 2)
        disc(c, *((59, 13) if on else (50, 10)), 1.6, 3)
        if f < 7:
            pilot(c, 29, 11, (0 if f < 4 else -1, 0))
            sprite(c, CAP, 20, 5)
        else:
            look = (0, -1) if f < 13 else (0, 0) if f < 16 else (1, 0) if f < 19 else (0, 0) if f < 20 else (0, 1)
            pilot(c, 29, 13 + [0, 4, 11, 20][min(3, max(0, f - 20))] + (f == 7), look, f < 11 or f >= 20, shut=f == 14)
            bball(c, 29, {7: 9.5, 8: 8.5}.get(f, 8.5) + [0, 0, 3, 9, 17, 30][min(5, max(0, f - 19))], turn=0)
            cy = {7: -1, 8: -5, 9: -7, 10: -6, 11: -4, 12: 0, 13: -1, 14: -1}.get(f, [-1, -1, 1, 7, 15][max(0, f - 21)] if f > 20 else -1)
            sprite(c, CAP, 20, cy)
        if 16 <= f < 21:                        # his hand
            hx, hy = [(46, 17), (50, 11), (59, 14), (59, 14), (59, 14)][f - 16]
            line(c, 43, 23, hx, hy + 1, 2, 2), box(c, hx - 1, hy - 2, 4, 3, 3)
        if f in B:
            bball(c, *B[f][:2], turn=B[f][2])
        out.append(c)
    for f in range(10):                         # from outside
        c = blank()
        belly(c, min(2, f), 1)
        if f:
            y = [0, 4, 8, 7, 7, 7, 7, 7, 7, 7][f]
            put_up(c, HANG, 21, y)
            put_up(c, LEGS[1 + (f // 2) % 2 if f > 2 else 0], 21, y + 11)
        if f > 3:
            bball(c, 41, [11, 12.5, 15, 18.5, 22.5, 26.5][f - 4], turn=60 * f)
        if f > 4:
            x, y = [(34, 7), (35, 8), (33, 8), (28, 7), (22, 6)][f - 5]
            sprite(c, ["..33333..", ".3333333.", "..00000..", "..22222.."], x, y)
        out.append(c)
    return out


# ---- Ocho ----------------------------------------------------------------------------------------------------------

def oeye(c, x, y, w, h, lid=0, look=(0, 0), rim=True):
    """His eye, w x h: a white with its corners off, a heavy lid down so many rows, and a pupil that lies down
    and hangs from the lid. lid = h is shut."""
    x, y = int(round(x)), int(round(y))
    if rim:
        box(c, x - 1, y, w + 2, h, 0), box(c, x, y - 1, w, h + 2, 0)
    box(c, x, y, w, h, 3)
    if lid >= h:
        box(c, x, y, w, h - 1, 2), box(c, x, y + h - 1, w, 1, 0)
        for q in (x, x + w - 1):
            setd(c, q, y + h - 1, 2), setd(c, q, y + h - 2, 0)
        return
    pw, ph = (4, 2) if w > 6 else (3, 1) if w == 5 else (2, 2)
    py = min(y + h - ph, max(y + lid, y + (h - ph + 1) // 2 + look[1]))
    box(c, x + (w - pw) // 2 + look[0], py, pw, ph, 0)
    if lid:
        box(c, x, y, w, lid, 2)
    for q in (x, x + w - 1):
        setd(c, q, y, 0 if rim else 1), setd(c, q, y + h - 1, 0 if rim else 1)


def ocho(c, x, y, lid=3, look=(0, 0), mouth="smile"):
    """His head: 26 across, 22 high, x between his eyes and y their top."""
    pts = [(-9, 14), (-12, 10), (-13, 5), (-13, 1), (-11, -3), (-8, -6), (-4, -7.6), (3, -7.6), (7, -6), (10, -3), (12, 1), (12, 5), (11, 10), (8, 14)]
    fillpoly(c, [(x + a, y + b) for a, b in pts], 1)
    path(c, [(x + a, y + b) for a, b in pts], 2)
    for a, b in ((-4, -5), (3, -4), (-1, -2)):
        setd(c, x + a, y + b, 2), setd(c, x + a + 1, y + b, 2)
    oeye(c, x - 9, y, 7, 7, lid, look), oeye(c, x + 1, y, 7, 7, lid, look)
    if mouth == "smile":
        path(c, [(x - 4, y + 9), (x - 2, y + 10), (x + 2, y + 10), (x + 4, y + 8)], 0)
    elif mouth == "grin":
        box(c, x - 6, y + 9, 11, 1, 0), box(c, x - 5, y + 9, 9, 3, 0), box(c, x - 4, y + 9, 7, 2, 3)
    elif mouth == "oh":
        box(c, x - 2, y + 9, 3, 3, 0)


def ocho2(c, x, y, lid=2, look=(0, 0), mouth="smile"):
    """The same, 18 across and 13 high."""
    for j, w in enumerate((4, 6, 7, 8, 9, 9, 9, 9, 9, 8, 8, 7, 6)):
        box(c, x - w, y + j, 2 * w, 1, 1)
        setd(c, x - w, y + j, 2), setd(c, x + w - 1, y + j, 2)
    box(c, x - 4, y, 8, 1, 2)
    setd(c, x - 3, y + 2, 2), setd(c, x + 2, y + 2, 2)
    oeye(c, x - 6, y + 4, 5, 5, lid, look, False), oeye(c, x + 1, y + 4, 5, 5, lid, look, False)
    if mouth == "smile":
        path(c, [(x - 2, y + 11), (x + 1, y + 11), (x + 3, y + 10)], 0)
    elif mouth == "grin":
        box(c, x - 4, y + 10, 8, 1, 0), box(c, x - 3, y + 10, 6, 1, 3), box(c, x - 3, y + 11, 6, 1, 0)


def arm(c, a, k, b, v=2, t=2):
    """An arm: from a to b, bent toward k."""
    q = [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * k[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * k[1] + u * u * b[1]) for u in [i / 10.0 for i in range(11)]]
    path(c, q, v, t)


@clip("hang", "Hang eight", "the eighth fin is found, and HANG EIGHT begins", 24)
def hang():
    """Ocho over his board. His feet come down on it from the outside in, one after another, each in a
    fin, and the board jolts, and he looks from side to side at them. Eight. He looks at you. Then all
    eight go over the edge together and hang, and he shuts his eyes and grins."""
    out = []
    X = [4, 12, 20, 28, 36, 44, 52, 60]
    ORDER = [0, 7, 1, 6, 2, 5, 3, 4]
    for f in range(24):
        c = blank()
        n = max(0, min(8, f - 1))
        jolt = 1 if n and f < 10 and f % 2 else 0
        over = max(0, min(3, f - 12))
        yb = 17 + jolt
        if f < 2:
            lid, look = 0, (0, 1)
        elif f < 10:
            lid, look = 0, ((-1, 1), (1, 1))[f % 2]
        elif f < 12:
            lid, look = 0, (0, 0)
        elif f < 15:
            lid, look = 1, (0, 1)
        else:
            lid, look = 5 if f in (18, 19) else 2, (0, 0)
        box(c, 0, yb, W, 3, 1 if not over else 0), box(c, 0, yb, W, 1, 3 if not over else 2), box(c, 0, yb + 2, W, 1, 2 if not over else 0)
        for k in reversed(range(n)):
            i = ORDER[k]
            x, s, j = X[i], (-1 if i < 4 else 1), (i if i < 4 else 7 - i)
            arm(c, (32 + s * (8 - j), 9 + j * .5), (x, [2, 5, 8, 11][j]), (x, yb - 3))
        ocho2(c, 32, 0, lid, look, "smile" if f < 15 else "grin")
        for k in range(n):
            i = ORDER[k]
            x = X[i]
            if not over:
                sprite(c, ["..333..", ".33333.", "3333333"], x - 3, yb - 3)
            else:
                rows = ["..333..", ".33333.", ".33333.", "3333333", "3323233", "3323233", "33.3.33"]
                h = 2 + [0, 2, 3, 5][over] - (1 if f > 15 and (f // 2 + i) % 2 else 0)
                sprite(c, rows[:h - 1] + rows[-1:], x - 3, yb - 1)
        out.append(c)
    return out


# ---- what sleeps in the pit ----------------------------------------------------------------------------------------

def whale(c, y, eye="shut", puff=0, tail=0):
    """A whale from the side, as much of him as fits: the brow, the jaw, one eye, a fluke behind."""
    t = tail
    pts = [(1, 12), (2, 8 - puff * .3), (6, 4 - puff * .8), (14, 2 - puff), (24, 2 - puff * .7), (36, 4), (46, 9), (54, 11), (58, 6 - t), (54, 3 - t), (60, 4 - t), (63, 1 - t), (64, 8 - t), (62, 14), (52, 19), (40, 23), (24, 26), (8, 25), (1, 18)]
    fillpoly(c, [(a, y + b) for a, b in pts], 1)
    path(c, [(a, y + b) for a, b in pts + pts[:1]], 2)
    path(c, [(1, y + 13), (8, y + 14), (17, y + 13), (21, y + 10)], 0)
    for k in range(5):
        path(c, [(3 + 5 * k, y + 16), (6 + 6 * k, y + 21)], 2)
    fillpoly(c, [(35, y + 10), (41, y + 10), (47, y + 14), (40, y + 14)], 2, 3)
    if eye == "shut":
        path(c, [(24, y + 7), (25, y + 8), (28, y + 8), (29, y + 7)], 3)
    elif eye == "tight":
        path(c, [(24, y + 6), (28, y + 7), (24, y + 8)], 3)
    else:
        sprite(c, [".333.", "30033", "30033", "33333", ".333."] if eye == "open" else [".....", "22222", "30033", "33333", ".333."], 24, y + 5)


@clip("spout", "Thar she blows", "the thing asleep in the pit blows, and the ball goes up with it", 18)
def spout():
    """The thing asleep in the pit is a whale, and the ball has come to rest on his blowhole. An eye
    opens and looks at it. He shuts it tight and swells, and blows, and the ball is gone out of the top
    on a column of water. He watches it go, and goes back to sleep."""
    out = []
    for f in range(18):
        c = blank()
        y = [9, 9, 9, 9, 9, 10, 10, 9][f] if f < 8 else 8 if f < 10 else 9
        eye = "shut" if f < 2 else "half" if f == 2 else "open" if f < 5 else "tight" if f < 8 else "open" if f < 14 else "half" if f == 14 else "shut"
        puff = [0, 0, 0, 0, 0, 1, 2, 3][f] if f < 8 else 0
        whale(c, y, eye, puff, 2 if f in (8, 9) else 0)
        top = y + 2
        if f < 8:
            bball(c, 15, top - puff - 5, turn=0)
        else:
            k = f - 8
            if k < 7:                           # the water
                w = [4, 4, 4, 3, 3, 2, 1][k]
                box(c, 15 - w - 1, top - 1, 2 * w + 2, 2, 0)
                for yy in range(5 if k == 0 else 0, top + 1):
                    e = max(0, 3 - yy) if 0 < k < 6 else 0
                    box(c, 15 - w - e, yy, 2 * (w + e), 1, 2)
                    for q in (15 - w - e, 15 + w + e - 1):
                        setd(c, q, yy, 3)
                    if w > 1:
                        setd(c, 15 - w + 1 + (yy + 2 * f) % (2 * w - 2), yy, 3), setd(c, 15 - w + 1 + (yy + 2 * f + 1) % (2 * w - 2), yy, 3)
                if k:
                    for q in range(3):
                        t = (k + q * .8) % 2.6 + .4
                        for s in (-1, 1):
                            box(c, 15 + s * (7 + t * (2 + q)), 1 + t * t * 1.3, 1, 2, 3)
            if k < 2:
                bball(c, 15, [2.5, -3][k], turn=45 + 45 * k)
        out.append(c)
    return out


@clip("sunset", "A Sunday Set", "all three gulls are lit, and a Sunday Set begins", 18)
def sunset():
    """Ocho with the horizon behind him, half asleep. A line comes up on it. It gets nearer, and
    there is another behind it, bigger, and he has not seen them. He looks to one side, and up. The third
    is over his head and has teeth. He thinks about that, and grins."""
    out = []
    hz = 8
    #       starts, grows for, how far down it comes, how high it gets
    SET = [(1, 8, 9, 4), (4, 8, 12, 9), (7, 9, 16, 24)]
    for f in range(18):
        c = blank()
        box(c, 0, hz, W, 1, 1)
        rise = 0
        for k, (t0, n, d, high) in enumerate(reversed(SET)):
            t = f - t0
            if t < 0:
                continue
            u = min(1.0, t / float(n))
            y = hz + d * u ** 1.7
            top = y - 1 - high * u ** 1.4
            if t > n + 1:
                continue
            for x in range(W):
                q = 1.2 * u * math.sin(x * .2 + 2 * k)
                a = int(round(max(0 if k else -1, top + q)))
                b_ = int(round(y))
                box(c, x, a - 1, 1, 1, 0), box(c, x, a, 1, max(1, b_ - a), 1 if u > .2 else 0)
                box(c, x, a, 1, 1 if u < .5 or k else 2, 3 if u > .2 else 2)
                if u > .6 and k == 0:           # the lip of the last one, coming over
                    h = [0, 1, 3, 4, 2, 1, 0, 2, 3, 1][(x + 3) % 10] * (u - .6) * 2.4
                    box(c, x, a + 2, 1, int(h + .5), 3)
        lid, look, m = (4, (0, 0), "smile")
        if f > 9:
            lid, look, m = [(4, (0, 0), "smile"), (2, (1, 0), "smile"), (1, (1, -1), "oh"), (0, (1, -2), "oh"), (0, (0, -2), "oh"), (0, (0, -2), "oh"), (3, (0, 0), "grin"), (3, (0, 0), "grin")][f - 10]
        y = 12 - (1 if f in (8, 9, 12, 13) else 0)
        q = blank() + 9                         # a dark line round him, and he is in front of it all
        ocho(q, 32, y, lid, look, m)
        m_ = q < 9
        e = m_.copy()
        e[1:] |= m_[:-1]; e[:-1] |= m_[1:]; e[:, 1:] |= m_[:, :-1]; e[:, :-1] |= m_[:, 1:]
        c[e] = 0
        c[m_] = q[m_]
        out.append(c)
    return out


@clip("ride", "Riding it", "the big wave picks the ball up", 18)
def ride():
    """The ball floats. A hump comes along the water from the left, and stands up, and goes over it; and
    the ball is in the tube, going round and round, with the lip coming down in front. It is spat out of
    the end and away."""
    out = []
    OUT_ = [(-34, 18), (-16, 15), (-2, 10), (8, 5), (18, 1.6), (28, .4), (37, 1.4), (43, 4), (46, 9)]
    IN = [(46, 9), (41, 6), (35, 4.6), (29, 6), (25, 9.5), (24, 13.5), (27, 17.5), (33, 20)]
    G = [.1, .2, .34, .5, .66, .8, .9, 1]
    X0 = [-30, -24, -18, -12, -7, -3, 0, 2]
    B = [(42, 15), (42, 15), (42, 14.5), (42, 14.5), (41, 14), (39, 13), (37, 13), (36, 13.5), (37, 14.5), (38, 14.5), (37, 14), (36, 13.5), (37, 14), (39, 14.5), (43, 13.5), (49, 11), (56, 8), (63, 4)]
    for f in range(18):
        c = blank()
        g, x0 = G[min(f, 7)], X0[min(f, 7)]
        to = lambda q: [(x0 + x, 20 - (20 - y) * g) for x, y in q]          # noqa: E731
        o, i_ = to(OUT_), to(IN)
        box(c, 0, 20, W, 4, 1)
        fillpoly(c, o + i_[1:] + [(x0 + 33, 24), (x0 - 40, 24)], 1)
        c[21:, :] = 1
        # the water goes up the wall and over
        if g > .6:
            d, ang = polar(x0 + 36, 20 - 8 * g)
            for k, rad in enumerate((16,)):
                m = (np.abs(d - rad * g) < .6) & (ang > 200) & (ang < 330) & ((ang - f // 2 * 24) % 48 < 24) & (c == 1)
                c[m] = 2
        box(c, max(0, int(x0 + 33)), 20, W, 1, 3)
        path(c, o, 3), path(c, i_, 3)
        if g > .6:                              # the lip, and what falls off it
            path(c, o[5:], 3, 2)
            for i, (a, b) in enumerate(((46, 11), (47, 14), (44, 9), (49, 12))):
                setd(c, x0 + a + (f + i) % 2, b + (f * 2 + i * 2) % 6, 3)
        for x in range(-(f // 2 * 4) % 12 - 12, W, 12):
            box(c, x, 22, 5, 1, 2)
        bx, by = B[f]
        bball(c, bx, by, turn=f * 45)
        if f > 13:                              # and out of the end of it
            for k in range(1, 4):
                setd(c, bx - 6 - 2 * k, by + 2 + k, 3), setd(c, bx - 6 - 3 * k, by - 1 + k, 2)
        out.append(c)
    return out


COIN = [[".333.", "32223", "32323", "32223", ".333."], [".33..", "3223.", "3223.", "3223.", ".33.."], ["..3..", "..3..", "..3..", "..3..", "..3.."], ["..33.", ".3223", ".3223", ".3223", "..33."]]
CROWN = ["3....3....3", "33..333..33", "33333333333", "32323232323"]


@clip("gold", "Gold", "into the hole in the wreck, and out with gold", 15)
def gold():
    """The wreck's deck and the hole in it. The ball drops in, and the deck jumps. Something glints down
    there. Coins come up out of the hole and go everywhere, and the ball comes up after them on a heap of
    the rest, wearing the crown."""
    out = []
    UP = [(-1, 1.5, 7.2), (1, 2.4, 6.2), (-1, 3.2, 6.6), (1, 1.2, 5.4), (-1, 2.4, 4.6)]
    for f in range(15):
        c = blank()
        j = 1 if f == 3 else 0
        # her deck: planks, and a hole somebody has gone through
        for k, y in enumerate((14, 17, 20, 23)):
            box(c, 0, y + j, W, 3, 1), box(c, 0, y + j, W, 1, 2)
            for x in range(3 + k * 7 % 11, W, 19):
                setd(c, x, y + 1 + j, 2), setd(c, x, y + 2 + j, 2)
        hole = [(14, 15), (18, 13), (23, 14), (28, 12), (35, 14), (40, 12), (45, 14), (49, 15), (47, 18), (42, 20), (37, 19), (31, 21), (25, 19), (20, 20), (16, 18)]
        fillpoly(c, [(x, y + j) for x, y in hole], 0, 3)
        rim = c.copy()
        hollow = blank()
        fillpoly(hollow, [(x, y + j) for x, y in hole], 1)
        if f < 3:
            bball(c, 32, [2, 8, 16][f], turn=60 * f)
        elif f == 4:                            # something in there gives
            for x, y in ((26, 16), (32, 17), (38, 16)):
                box(c, x - 1, y, 3, 1, 3), box(c, x, y - 1, 1, 3, 3)
        if f >= 7:                              # the heap
            d, _ = polar(32, 26)
            m = (d < min(11, 5 + 2 * (f - 6))) & (hollow > 0)
            c[m] = 2
            for x, y in ((22, 17), (27, 18), (36, 18), (41, 17), (32, 16)):
                if m[y, x]:
                    box(c, x - 1, y, 3, 1, 3), setd(c, x, y, 0)
        if f >= 8:                              # and up it comes
            y = [17, 11, 8, 9, 10, 10, 10][f - 8]
            bball(c, 32, y, turn=0)
            sprite(c, CROWN, 27, y - 8)
        for i, (s_, v, up) in enumerate(UP):
            t = f - 5 - (i % 3) * .7
            if t < 0:
                continue
            x, y = 32 + s_ * (2 + v * t * 1.5), 15 - up * t + t * t
            if y > 19 and t > 3:
                continue
            sprite(c, COIN[(f + i) % 4], x - 2, y - 2)
        for y in range(15, H):                  # what is in the hole is behind its near edge
            for x in range(W):
                if rim[y, x] and (y > 17 or rim[y, x] == 3) and not hollow[y, x]:
                    c[y, x] = rim[y, x]
        if f > 10:
            x, y = ((22, 3), (43, 6), (20, 8), (45, 3))[f - 11]
            box(c, x - 1, y, 3, 1, 3), box(c, x, y - 1, 1, 3, 3)
        out.append(c)
    return out


def shell(c, up, x=32, y=0, shut=False):
    """The clam. up: how far the upper half stands open, in rows."""
    def fan(top, bot, y0, y1, n=7, v=1, edge=3):
        pts = []
        for i in range(2 * n + 1):              # the edge goes in and out
            u = -1 + i / float(n)
            pts.append((x + top * u, y0 + (0 if i % 2 else 1.6) + 5 * u * u * (1 if y0 < y1 else -1)))
        lo = [(x + bot, y1), (x - bot, y1)]
        fillpoly(c, pts + lo, v)
        for i in range(1, 2 * n, 2):
            u = -1 + i / float(n)
            path(c, [(x + top * u * .96, y0 + 2 + 5 * u * u * (1 if y0 < y1 else -1)), (x + bot * u, y1)], 2)
        path(c, pts + lo + pts[:1], edge)
    if not shut:
        fan(19, 13, 16 - up + y, 17 + y, v=0)
        box(c, x - 17, 15 + y, 35, 4, 0)
    else:
        fan(19, 14, 6 + y, 15 + y)
    pts = [(x - 20, 14 + y)] + [(x - 20 + 40 * i / 14.0, (14 if i % 2 else 16.5) + y) for i in range(1, 14)] + [(x + 20, 14 + y), (x + 17, 19 + y), (x + 9, 23 + y), (x - 9, 23 + y), (x - 17, 19 + y)]
    fillpoly(c, pts, 1)
    for i in range(1, 14, 2):
        path(c, [(x - 20 + 40 * i / 14.0, 16 + y), (x + (i - 7) * 1.4, 23 + y)], 2)
    path(c, pts + pts[:1], 3)


@clip("pearl", "The clam", "the ball into the clam", 16)
def pearl():
    """The clam stands open. The ball drops in and it snaps shut. It thinks: one dot, two, three. It has
    an idea, and opens, and the idea is a pearl."""
    out = []
    for f in range(16):
        c = blank()
        if f < 3:
            shell(c, 13)
            q = c.copy()
            bball(c, 32, [1, 7, 12][f], turn=50 * f)
            c[16:] = q[16:]
        elif f < 11:
            shell(c, 0, 32, {3: 1, 10: -1}.get(f, 0), True)
            if f == 3:
                for s_ in (-1, 1):
                    for a, b in ((22, 11), (22, 15), (21, 7)):
                        line(c, 32 + s_ * a, b, 32 + s_ * (a + 5), b + (b - 11) * .6, 3)
            for k in range(3):                  # it thinks
                if 5 + k <= f < 10:
                    box(c, 25 + 6 * k, 1, 3, 2, 3)
            if f == 10:
                for s_ in (-1, 1):
                    line(c, 32 + s_ * 14, 4, 32 + s_ * 17, 1, 3), line(c, 32 + s_ * 19, 8, 32 + s_ * 24, 6, 3)
        else:
            k = f - 11
            shell(c, [8, 13, 13, 13, 13][k])
            q = c.copy()
            if k:
                d, a = polar(32, 11.5)
                c[d <= 6.2] = 0
                c[d <= 5] = 3
                c[(d <= 5) & (polar(30.6, 10)[0] > 4.9)] = 2
                x, y = ((51, 4), (12, 3), (53, 6), (10, 5))[k - 1]
                box(c, x - 3, y, 7, 1, 3), box(c, x, y - 2, 1, 5, 3)
            c[17:] = q[17:]
        out.append(c)
    return out


def pelican(c, x, y, gape=0, bag=0, look=0):
    """The pelican's head, looking right. gape opens the bill; bag is what is in the pouch."""
    path(c, [(x - 4, y + 3), (x - 9, y + 9), (x - 12, y + 16)], 2, 6)
    tip = (x + 33, y + 5 - gape * .2)
    low = (x + 31, y + 6 + gape)
    pts = [(x + 4, y + 2), (x + 8, y + 5 + gape * .5 + bag), (x + 17, y + 8 + gape * .9 + bag), (x + 26, y + 7 + gape + bag * .4), low]
    fillpoly(c, pts + [(x + 20, y + 4 + gape * .5)] if gape else pts + [tip], 1)
    path(c, pts, 2)
    if gape:
        path(c, [low, (x + 20, y + 5 + gape * .6), (x + 5, y + 2)], 2)
    fillpoly(c, [(x + 3, y - 2), (x + 12, y - gape * .4), tip, (x + 14, y + 3 - gape * .3), (x + 3, y + 2)], 3)
    disc(c, x, y, 4.6, 3)
    for k in range(3):
        setd(c, x - 5 - k, y - 4 - k % 2, 3), setd(c, x - 4 - k, y - 3, 3)
    if look == -2:                              # pleased with himself
        path(c, [(x - 2, y - 1), (x, y - 2), (x + 2, y - 1)], 0)
    else:
        box(c, x + look, y - 2, 2, 2, 0)


def urchin(c, x, y, f=0):
    for k in range(7):
        a = math.radians(-90 + (k - 3) * 27 + (4 if f % 2 else -4))
        line(c, x + 3 * math.cos(a), y + 3 * math.sin(a), x + 8.5 * math.cos(a), y + 7 * math.sin(a), 2)
    disc(c, x, y, 3.8, 1)


@clip("scoop", "Good bird", "a fed pelican has the ball off the urchins", 12)
def scoop():
    """The ball comes down on the urchins. The pelican's bill comes in from the left, open, and goes
    under it, and shuts; and there it is in the pouch, up out of their reach, and he is pleased with
    himself."""
    out = []
    P = [None, (-26, 5, 6), (-13, 6, 8), (-1, 7, 8), (6, 8, 8), (10, 8, 5), (10, 7, 0), (10, 6, 0), (10, 5, 0), (10, 6, 0), (10, 5, 0), (10, 5, 0)]
    for f in range(12):
        c = blank()
        for i, x in enumerate((20, 34, 48, 62)):
            urchin(c, x, 26, f // 3 + i)
        if f < 5:
            bball(c, 35, [7, 9, 11, 12, 12][f], turn=20 * f)
        if P[f]:
            x, y, g = P[f]
            q = blank() + 9
            pelican(q, x, y, g, bag=0 if f < 6 else [4, 5, 3, 4, 3, 3][f - 6], look=1 if f < 9 else -2)
            c[q < 9] = q[q < 9]
            if f in (3, 4, 5):
                bball(c, [35, 33, 30][f - 3], [12, 13, 14][f - 3], turn=20 * f)
            if f >= 6:
                d, _ = polar(x + 17, y + 8 + (f == 7))
                c[(d <= 3.9) & (d > 3)] = 3
        out.append(c)
    return out


CLAW = [["..333...333.", ".3333...3333", "33333...3333", "33333...3333", "33333333333.", ".3333333333.", "..33333333..", "....2222....", "....2222...."],
        ["............", "...3333333..", ".33333333333", ".33333000003", ".333333333..", "..33333333..", "...333333...", "....2222....", "....2222...."]]


@clip("hook", "A bite", "the boy's hook has the ball away from the crab", 12)
def hook():
    """The crab has the ball between his claws, and looks at nothing else. The boy's hook comes down
    behind it. The claws come together where it was. He looks up after it, and then down, and tries them
    again."""
    out = []
    for f in range(12):
        c = blank()
        shut = f in (4, 6, 7, 8, 9, 11)
        dy = [6, 3, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1][f]
        dx = [0, 0, 0, 1, 3, 3, 2, 1, 0, 0, 0, 0][f]
        fillpoly(c, [(18, 25), (20, 21), (26, 20), (38, 20), (44, 21), (46, 25)], 1, 2)       # the crab
        path(c, [(12 + dx, 14 + dy), (14, 21), (20, 23)], 2, 2), path(c, [(51 - dx, 14 + dy), (49, 21), (43, 23)], 2, 2)
        for s_, x in ((1, 26), (-1, 38)):
            box(c, x, 18, 1, 2, 2)
            sprite(c, [".333.", "33333", "33333", "33333", ".333."], x - 2, 13)
            lx, ly = (0, 0) if f < 4 else (0, -1) if f < 8 else (0, 1)
            box(c, x - 1 + lx, 15 + ly, 2, 2, 0)
            if f >= 9:
                box(c, x - 1, 13, 3, 1, 2), box(c, x - 2, 14, 5, 1, 2)
        sprite(c, CLAW[shut], 6 + dx, 5 + dy), sprite(c, [q[::-1] for q in CLAW[shut]], 46 - dx, 5 + dy)
        by = [8, 8, 8, 8, 6, 0, -7][f] if f < 7 else -20
        hy = [None, -4, -2, 0, -2, -8, -15][f] if f < 7 else None
        if by > -8:
            bball(c, 32, by, turn=0 if f < 4 else 20)
        if hy is not None:                      # the hook, and the boy's line
            box(c, 32, 0, 1, max(0, hy + 1), 2)
            q = [(32, hy), (32, hy + 4), (33, hy + 5), (34, hy + 5), (35, hy + 4), (35, hy + 3)]
            path(c, q, 0, 3), path(c, q, 3)
        elif f == 7:
            for x in (28, 32, 36):
                box(c, x, 1, 1, 4, 2)
        out.append(c)
    return out


FLAT = ["..33.........33..", ".3223.......3223.", "322223333333222.3".replace(".", "2"), ".3222222222222 3.".replace(" ", "2"), "..3333333333333.."]


def slit(c, x, y, h, look=(0, 0)):
    """One of the two eyes in the dark: h rows open."""
    if h <= 0:
        return
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    m = (np.abs(Y - y) <= h * (1 - ((X - x) / 10.5) ** 2)) & (np.abs(X - x) < 10)
    c[m] = 3
    if h > 1:
        c[m & (np.abs(X - x - look[0]) <= 2) & (np.abs(Y - y - look[1]) <= 1.5)] = 0


@clip("flat", "Out of breath", "eight seconds under water: it goes flat, and sinks to the eye", 29)
def flat():
    """The last bubble leaves the ball. Then all of it does, and the ball goes about the water like a
    let-go balloon and is a flat thing sinking from side to side. Down there two eyes open. They watch it
    down between them, and shut. A bubble comes up."""
    out = []
    Z = [(32, 6), (32, 6), (32, 6), (40, 3), (50, 8), (44, 12), (34, 6), (22, 3), (14, 8)]
    for f in range(29):
        c = blank()
        if f >= 14:                             # there is somebody down here
            h = [.4, .4, 1, 2, 3.4, 3.4, 3.4, 3.4, 3.4, 3.4, 2, 1, .4, 0, 0][f - 14]
            lk = [(-6, -1), (-6, -1), (-5, -1), (-4, -1), (-2, -1), (0, -1), (1, 0), (2, 0), (2, 1), (2, 1), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)][f - 14]
            slit(c, 14, 18, h, lk), slit(c, 49, 18, h, (lk[0] if f < 20 else -lk[0], lk[1]))
        if f > 25:                              # his compliments
            ring(c, 32 + f % 2, 20 - 6 * (f - 26), 1.6 + .5 * (f - 26), 3)
        if f < 9:
            r = 4.4 - max(0, f - 3) * .32
            x, y = Z[f]
            for k in range(1, 4):               # what is left of its breath
                if f > 3 and f - k >= 2:
                    a, b = Z[f - k]
                    ring(c, a, b, 1.6 if k < 3 else .8, 3 if k == 1 else 2)
            if f < 3:
                ring(c, 40 + f, 5 - 2 * f, 1.4, 3)
            bball(c, x, y, r, turn=f * 50 if f > 2 else 0)
        elif f < 26:
            k = f - 9
            x = 14 + min(18, k * 1.5) + 7 * math.sin(k * .75) * (1 if k < 13 else .3)
            y = 7 + k * 1.05
            tilt = math.cos(k * .75) * 1.6
            for j, row in enumerate(FLAT):
                for i, ch in enumerate(row):
                    if ch != ".":
                        yy = y + j - 2 + (i - 8) / 8.0 * tilt
                        setd(c, x + i - 8, yy, int(ch))
        out.append(c)
    return out


BOARD = ["........2222.....",
         ".......222222....",
         ".......222222....",
         ".......222222....",
         "..22..22222222.2.",
         ".2..2222.22.2222.",
         "33333333333333333",
         ".333333333333333."]
WAVING = [["222..", ".22..", "..2..", "..22.", "...2."], [".222.", "..22.", "..2..", "..22.", "...2."]]


@clip("gameover", "Goodnight", "the last ball", 22)
def gameover():
    """The sun goes down into the sea, and Ocho goes across in front of it lying on his board, black
    on the light, one arm up with its fin on, waving. The stars come out one at a time and he is still
    waving; and then he shuts his eyes."""
    out = []
    hz = 16
    for f in range(22):
        c = blank()
        sy = 10 + (f // 2) * 1.9
        d, _ = polar(27, sy)
        c[(d <= 9.4)] = 3
        c[hz:] = 0
        box(c, 0, hz, W, 1, 2)
        for j in range(1, 7):                   # the way the sun goes on the water
            w = max(0, 9 - f // 2 * .9 - j * .4)
            if w > .5 and (j + f // 3) % 2:
                box(c, 27 - w, hz + j, 2 * w, 1, 2)
            for x in ((j * 17 + f // 6) % 64, (j * 29 + 20 - f // 6) % 64):
                box(c, x, hz + j, 3, 1, 1)
        if f > 12:
            for x, y in ((6, 3), (57, 2), (36, 4), (14, 8), (22, 2))[:(f - 11) // 2]:
                setd(c, x, y, 3 if (x + f) % 5 else 1)
        x, y = int(14 + f * 1.25 + .5), hz - 7 + (1 if f % 6 > 2 else 0)
        q = blank()
        put_up(q, BOARD, x, y)
        put_up(q, WAVING[(f // 2) % 2], x + 1, y - 1)
        m = q > 0
        c[m] = np.where(c[m] == 3, 0, q[m])
        if f < 20:                              # his eyes, until he shuts them
            box(c, x + 8, y + 3, 1, 1, 3), box(c, x + 11, y + 3, 1, 1, 3)
        out.append(c)
    return out


# ---------------------------------------------------------------------------
# the pages: what a clip wants said after it. The marks and the drawing are eclips.py's; there are no pictures in them
# ---------------------------------------------------------------------------
mid, T, bar = E.mid, E.T, E.bar
PAGES = []
VALUES = ["SCORE", "POINTS", "SECS", "FINS"]
WIDEST = dict(SCORE=10, POINTS=9, SECS=2, FINS=1)


def page(name, when, until, els, note="", **ex):
    PAGES.append(dict(name=name, group="after a clip", display="either", when=when, until=until, elements=els, example=ex, note=note))


def pays(*lines, y=12):
    """Words, and what it paid, which blinks."""
    return [mid(t, 1 + 7 * i, 3 if i == 0 else 2) for i, t in enumerate(lines)] + [mid("{POINTS}", y, 3, "5x7", blink="on"), mid("{POINTS}", y, 2, "5x7", blink="off")]


page("overbord", "as `gondola` ends: the ball let go again", "2 s, then `hanging`", pays("MAN OVERBOARD", "BLIMP JACKPOT", y=16),
     "The jackpot as it stands, five times over.", POINTS="125,000")
page("hanging", "as `hang` ends, and all through HANG EIGHT", "the mode's end", E.SCORE + [mid("HANG EIGHT", 9, 3, "5x7"), T("ALL X5", 2, 17, 2), T("{SECS}", None, 17, 3, align="right"),
     bar(23, "SECS", 40)], "", SCORE="1,268,150", SECS=31)
page("blows", "as `spout` ends", "2 s", pays("THAR SHE BLOWS"), "", POINTS="25,000")
page("sunday", "as `sunset` ends, and all through a SUNDAY SET", "the set's end", E.SCORE + [mid("SUNDAY SET", 9, 3, "5x7"), T("RIDES X2", 2, 17, 2), T("{SECS}", None, 17, 3, align="right"),
     bar(23, "SECS", 30)], "", SCORE="402,300", SECS=24)
page("riding", "as `ride` ends", "1.5 s", pays("RIDING IT"), "", POINTS="30,000")
page("treasure", "as `gold` ends", "1.5 s", pays("GOLD"), "", POINTS="6,000")
page("apearl", "as `pearl` ends, the green fin already won", "1.5 s", pays("A PEARL"), "", POINTS="9,000")
page("afin", "a fin is won; as `pearl` ends when it is the clam's", "2 s", [mid("GREEN FIN", 2), mid("{FINS} OF 8", 11, 3, "5x7", blink="on"), mid("{FINS} OF 8", 11, 2, "5x7", blink="off")],
     "GREEN stands for whichever of the six it is: a page each, or a value.", FINS=6)
page("goodbird", "as `scoop` ends", "1.5 s", [mid("GOOD BIRD", 2, 3, "5x7"), mid("HUNGRY AGAIN", 14, 2)])
page("abite", "as `hook` ends", "1.5 s", [mid("A BITE", 2, 3, "5x7"), mid("IT WANTS BAIT", 14, 2)])
page("breath", "as `flat` ends", "2 s", [mid("OUT OF", 2, 3), mid("BREATH", 9, 3, "5x7"), mid("COME UP FOR AIR", 18, 2)])
page("over", "as `gameover` ends", "a key", E.SCORE + [mid("GAME OVER", 10, 3), mid("{FINS} OF 8 FINS", 17, 2)], "", SCORE="318,150", FINS=5)

AFTER = {"gondola": ["overbord"], "hang": ["hanging"], "spout": ["blows"], "sunset": ["sunday"], "ride": ["riding"], "gold": ["treasure"], "pearl": ["apearl", "afin"],
         "scoop": ["goodbird"], "hook": ["abite"], "flat": ["breath"], "gameover": ["over"]}


def write_pages():
    """spages.json, its sheet, and the pages packed by tools/ffpages.py with that file's own drawing of each held to ours."""
    data = dict(w=W, h=H, levels=4, blink_half_seconds=0.164, values=VALUES, widest=WIDEST, sprites={}, pages=PAGES)
    with open(os.path.join(HERE, "spages.json"), "w") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    code = {n: 0x80 + i for i, n in enumerate(VALUES)}
    name = {v: k for k, v in code.items()}
    blob = ffpages.pack(json.loads(json.dumps(data)), [p["name"] for p in PAGES], code, WIDEST)
    for i, p in enumerate(PAGES):
        for lit in (True, False):
            if (np.array(ffpages.draw(blob, i, lambda k: p["example"][name[k]], lit)) != E.page_dots(p, lit)).any():
                raise SystemExit("sclips: ffpages draws %s differently" % p["name"])
    pad, cap, fw, fh_ = 10, 14, W * F.CELL, H * F.CELL
    for mono, out in ((False, "spages.png"), (True, "mono-spages.png")):
        im = Image.new("RGB", (pad + 4 * (fw + pad), pad + -(-len(PAGES) // 4) * (fh_ + cap + pad)), (0, 0, 0))
        dr = ImageDraw.Draw(im)
        for i, p in enumerate(PAGES):
            x, y = pad + i % 4 * (fw + pad), pad + i // 4 * (fh_ + cap + pad)
            dr.text((x, y), "%s - %s" % (p["name"], p["when"][:66]), fill=(200, 200, 200))
            im.paste(F.render(E.page_dots(p), mono), (x, y + cap))
        im.save(os.path.join(HERE, out))
    return len(blob)


def write_reel(clips):
    """reel.html: the clips and the pages, playing, in one file. The page is eclips.py's."""
    import base64
    b64 = lambda frs: base64.b64encode(b"".join(ffdmd.pack(f.tobytes()) for f in frs)).decode()     # noqa: E731
    films = [dict(n=n, t=t, w=w, s=len(clips[n]) / 12.0, before=[], after=AFTER[n], loop=1, doc=" ".join(fn.__doc__.split()), f=b64(clips[n])) for n, fps, fn, t, w, k in CLIPS]
    pages = [dict(n=p["name"], g=p["group"], w=p["when"].replace("`", ""), d=p["display"], f=b64([E.page_dots(p, (f // 2) % 2 == 0) for f in range(4)])) for p in PAGES]
    html = E.REEL
    for a, b in (("ESCAPEMENT", "EIGHT WAYS"), ("Ten clips at 12 frames a second and fifty pages", "Eleven clips at 12 frames a second and the pages of words that follow them"),
                 ("in the order of a game, each with the pages it stands between", "one after another, each with the page that comes after it")):
        assert a in html
        html = html.replace(a, b)
    with open(os.path.join(HERE, "reel.html"), "w") as fh:
        fh.write(html.replace("@DATA@", json.dumps(dict(films=films, pages=pages)).replace("</", "<\\/")))


def write_clip(name, fps, frames, check=None):
    base = os.path.join(HERE, name)
    with open(base + ".raw", "wb") as fh:
        for f in frames:
            fh.write(f.tobytes())
    with open(base + ".json", "w") as fh:
        json.dump({"name": name, "fps": fps, "frames": len(frames), "w": W, "h": H, "levels": 4}, fh)
        fh.write("\n")
    F.write_gif(base + ".gif", frames, fps)
    F.sheet(frames).save(base + "-sheet.png")
    F.sheet(frames, mono=True).save(os.path.join(HERE, "mono-" + name + ".png"))
    return base + ".json"


NOTES = {
    "gondola": "The best of the set, and it is a story in five beats: the bump, the cap, the look, the lever, the fall. The word OUT and the lever are what make the "
               "joke: he means the ball. The eyes do the acting, and the one blink, frame 14, is the whole of his opinion. The cap that hangs in the air for three frames with nobody "
               "under it is an old joke and wants no words. Its last two frames have the ball leaving the bottom edge at dot 41, which is where the table should let it go. "
               "Weakest: his nose and moustache are close together, and in the stack his chin is off the glass. One bit: good, the ball and the cap are the boldest things in it.",
    "hang": "An octopus with eight feet in eight fins on one board, in one picture, at frame 9. They land a frame each, so the count is quick; the jolt of the board is what "
            "says it is a count. The second beat, all eight over the edge, is the name of the thing. Weakest: from frame 15 the fins cover the board's face and only its top edge is "
            "left. One bit: good.",
    "spout": "A whale at once, by the brow and the fluke. The table shows two eyes in a hole; this is the first the player sees of whose they are. The tight eye and the swelling are the "
             "breath before it. The water is the dearest thing in the set. Weakest: his mouth is on the bottom rows and is hard to find. One bit: good.",
    "sunset": "He faces us and it all happens behind him, so each line is seen before he sees it. Three lines, each bigger, and the last is over his head with its lip coming down. "
              "The grin at the end is what makes it good news. Weakest: frames 8 to 10, where two lines cross each other at the sides. One bit: the wave is all fine dots and he stands out of it well.",
    "ride": "A breaking wave with a ball in the tube, and it reads from the outline alone. The wave stands still from frame 7 and the ball turns, which is cheap and looks like speed. On the table "
            "the ball goes up the shoulder and off the top; here it is thrown out of the end. Weakest: the lines in the water are few. One bit: good.",
    "gold": "A hole, a glint, coins, a king. The crown is the joke and stays up for the last five frames. Weakest: the deck is stripes, and says wood only by its nails; frames 6 and 7, where "
            "coins overlap as they leave the hole, are lumps. One bit: good, the coins are rings.",
    "pearl": "The three dots are what everybody knows from a telephone, and a clam that is typing is funny for that reason. Nothing moves for five frames but the dots, on purpose. "
             "Weakest: open and shut are different drawings with one frame between them. One bit: good.",
    "scoop": "The bill is as long as the glass is half wide, and that is a pelican. The ball shows through the pouch. Weakest of the set with `gold`: frames 1 to 3, before the head is in, "
             "are two moving shapes. One bit: the pouch goes fine and the ball in it stays bold.",
    "hook": "The crab does it: two eyes on stalks that follow the ball out of the top and then look at the floor. The hook itself is small, and is gone behind the ball's edge for two frames. "
            "The boy is not in it; the line is his. One bit: good.",
    "flat": "Very cheap, because it is mostly dark, and the dark is what it is about. The two eyes are the pit's, from in front. The bubble at the end is rude. "
            "Weakest: the flat thing could be a boat for a frame or two, if the balloon before it were missed. One bit: good, it is all outline and solid.",
    "gameover": "The sun is the biggest bright thing in the set, and he is a hole in it. When he leaves it he is lit instead. Weakest: small as he is, he and the raised arm "
                "could be a snail to somebody who had not just played the table. One bit: as good, the sun is solid.",
}

MD = """# EIGHT WAYS: the display's clips and pages

%(n)d clips for the table's 64 x 24 displays and the %(np)d pages of words that follow them, all from `sclips.py` in this directory (run it with no
arguments; it rewrites every file here, this one included). The medium, the format and the rules of cost are `../../clips/CLIPS.md`'s and are not repeated.
A clip plays only while the table holds the ball, so **its length is the hold**.

**To watch them: `reel.html`.** One file, no network: every clip at its speed, each with the page after it.

- **The format** is the one `tools/ffdmd.py` reads: `<name>.json` beside `<name>.raw`. `<name>.gif`, `<name>-sheet.png` and `mono-<name>.png` are for looking.
- **Packed** is `tools/ffdmd.py`'s own stream, and **units** its worst frame after the first: span bytes and eight a row, which is what the guest pays to write one.
- **The bar.** Event Horizon: 200 frames, 26,372 bytes, worst units 575. 640K: 200, 21,433, 538. ESCAPEMENT: 203, 24,610, 531. These: %(nframes)d frames,
  %(blob)s bytes, worst units %(units)d. The aim was about 21 KB (21,504 bytes); they are %(over)s bytes %(side)s it. The first thing to cut is the falling drops in `spout`.
- **How they were judged:** from the sheets, frame against frame, in three to five passes each, and from the one-bit sheets. **Nobody has watched them at speed.**

%(table)s

All %(n)d: %(nframes)d frames, %(secs).1f seconds, **%(blob)s bytes packed** as one blob.

"""


def write_md(table, blob, size):
    t = W * H / 100.0
    rows = ["| clip | frames | seconds | packed | changed dots, mean | worst | changed rows, mean | worst units |", "|---|---|---|---|---|---|---|---|"]
    for st in table:
        rows.append("| `%s` | %d | %.2f | %s | %.1f%% | %.1f%% | %.1f | %d |" % (st["name"], st["n"], st["n"] / 12.0, format(st["packed"], ","), sum(st["dots"]) / len(st["dots"]) / t,
                    max(st["dots"]) / t, sum(st["rows"]) / float(len(st["rows"])), st["units"]))
    n = sum(st["n"] for st in table)
    out = [MD % dict(n=len(table), np=len(PAGES), table="\n".join(rows), nframes=n, secs=n / 12.0, blob=format(blob, ","), units=max(st["units"] for st in table),
                     over=format(abs(blob - 21504), ","), side="over" if blob > 21504 else "under")]
    for st in table:
        w = max(st["dots"])
        out += ["## %s (`%s`)\n" % (st["title"], st["name"]), "**Played when:** %s.\n" % st["when"], "**Shows:** %s\n" % st["doc"],
                "- %d frames at 12 a second, %.2f seconds; %s bytes packed; worst units %d (frame %d)" % (st["n"], st["n"] / 12.0, format(st["packed"], ","), st["units"], st["uf"]),
                "- changed dots a frame: mean %d, worst %d (frame %d)\n" % (round(sum(st["dots"]) / float(len(st["dots"]))), w, st["dots"].index(w) + 1),
                "**How it reads:** %s\n" % NOTES[st["name"]]]
    out.append("## The pages\n\nOnly what a clip wants said after it; the table's other words are not here. `spages.json` has them as data, `spages.png` with example figures. "
               "`tools/ffpages.py` packs them as it stands (**%s bytes**), and its own drawing of each is held to these pictures, both halves of the blink.\n\n"
               "| page | what it says | what brings it | until |\n|---|---|---|---|" % format(size, ","))
    for p in PAGES:
        words = []
        for e in p["elements"]:
            if e["op"] == "text" and e["s"] not in words:
                words.append(e["s"])
        out[-1] += "\n| `%s` | %s | %s | %s |" % (p["name"], " / ".join(words), p["when"], p["until"])
    out.append("\n" + "\n".join("- `%s`: %s" % (p["name"], p["note"]) for p in PAGES if p["note"]) + "\n")
    with open(os.path.join(HERE, "SCLIPS.md"), "w") as fh:
        fh.write("\n".join(out))


def main(argv):
    only = argv[1:]
    table, paths, all_ = [], [], {}
    for name, fps, fn, title, when, n in CLIPS:
        if only and name not in only:
            continue
        frames = all_[name] = fn()
        assert len(name) <= 8 and len(frames) == n, (name, len(frames))
        for f in frames:
            assert f.shape == (H, W) and f.dtype == np.uint8 and f.max() < 4
        paths.append(write_clip(name, fps, frames))
        dots, rows = F.measure(frames)
        table.append(dict(name=name, n=n, dots=dots, rows=rows, title=title, when=when, doc=" ".join(fn.__doc__.split())))
    blob, packed = ffdmd.build(paths, quiet=True)
    for st, (meta, stream, stats) in zip(table, packed):
        assert ffdmd.decode(stream, st["n"]) is not None
        u = [s["units"] for s in stats[1:]]
        st.update(packed=len(stream), units=max(u), uf=u.index(max(u)) + 1)
        print("%-9s %2d fr  packed %5d  worst units %d (f%d)" % (st["name"], st["n"], st["packed"], st["units"], st["uf"]))
    print("the blob: %d bytes" % len(blob))
    if not only:
        size = write_pages()
        write_reel(all_)
        write_md(table, len(blob), size)
        print("%d pages, %d bytes as tools/ffpages.py packs them" % (len(PAGES), size))


if __name__ == "__main__":
    main(sys.argv)
