#!/usr/bin/env python3
"""THE CAST of FIRESIDE: one Mrs. Claus and one Santa, the same people in every scene.

    import cast
    s.clip("mrs", **cast.mrs_clip(s, at=(268, 702), work="long", acts=("rock", "blink", "count", "santa", "hear")))
    cast.light(s)                      # after s.relight is yours: see there

mrs_claus(X, Y, pose, at, z)           -> (rgb, alpha): her, her rocking chair and her knitting, in one pose
mrs_clip(s, at, z, work, acts, ...)    -> the arguments of s.clip(): only the poses those acts use; whole-pixel art
MRS, ACTS                              the poses (what they are made of) and the sequences (pose, ms)
santa_claus(X, Y, pose, at, z, flip)   -> the same for him; santa_clip(s, mrs_at, acts, ...) -> the arguments of his clip in the room
SANTA, SANTA_ACTS                      his. "evening" is one sequence for him and one for her (ACTS), beat for beat: start both at once
python3 cast.py [mrs|faces|arms|hands|shead|santa|s2|duo|trial|room]       sheets to look at, in the scratch folder

`at` is the place on the floor, in units, where the near runner of her chair touches it when she sits upright.
How a figure is made: every shape keeps its own colour and which way it faces (class G), and the lamps light the lot."""
import math
import os
import sys

import firekit as F
import numpy as np
from firekit import ASPECT, SS, TAU, aa, along, box, circle, curve, ellipse, fbm, lerp, line, noise, poly, ramp, rgb8, smooth, taper

C = rgb8
SCRATCH = "/tmp/claude-0/s/731384943829/scratchpad/cast"


# ============================================================================ surfaces and lamps ==
class G:
    """What is painted in a window: colour, facing, coverage; lit afterwards. Every shape works in its own
    little rectangle, so forty of them make a figure in no time."""

    fat = 1.0                                                           # how much wider lines are drawn: a small figure's must not thin away

    def __init__(g, X, Y):
        g.X, g.Y = X, Y
        g.x0, g.y0, g.dx, g.dy = float(X[0, 0]), float(Y[0, 0]), float(X[0, 1] - X[0, 0]), float(Y[1, 0] - Y[0, 0])
        g.alb = np.zeros(X.shape + (3,), np.float32)
        g.n = np.zeros(X.shape + (3,), np.float32)
        g.n[..., 2] = 1
        g.al, g.em = np.zeros(X.shape, np.float32), np.zeros(X.shape + (3,), np.float32)
        g.ao, g.sp = np.ones(X.shape, np.float32), np.zeros(X.shape, np.float32)

    def sl(g, x0, y0, x1, y1, m=4):
        h, w = g.X.shape
        a, b = int((x0 - m - g.x0) / g.dx), int((x1 + m - g.x0) / g.dx) + 1
        c, d = int((y0 - m - g.y0) / g.dy), int((y1 + m - g.y0) / g.dy) + 1
        return slice(max(c, 0), max(min(d, h), 0)), slice(max(a, 0), max(min(b, w), 0))

    def around(g, pts, m=4):
        p = np.asarray(pts, np.float32)
        return g.sl(p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max(), m)

    def put(g, sl, d, alb, r=5.0, flat=0.0, bump=None, ol=0.8, line=None, sp=0.0, em=None, tilt=(0, 0), a=None, tone=1.0, ao=1.0):
        """d: distance field on sl. alb: a colour, or an array. r: the shoulder's radius; bump: heights added;
        ol: width of the outline, `line` its colour (default: the own colour, very dark). em: light of its own."""
        if d.size == 0:
            return
        alb = C(alb) if isinstance(alb, str) else np.asarray(alb, np.float32)
        ol = ol * g.fat
        if ol:
            o = (aa(d - ol) if a is None else aa(d - ol) * a)[..., None]
            lc = (alb if alb.ndim == 1 else alb.mean((0, 1))) * 0.16 + np.array([0.03, 0.012, 0.02]) if line is None else C(line) if isinstance(line, str) else np.asarray(line)
            g.alb[sl] = g.alb[sl] * (1 - o) + lc * o
            g.em[sl] *= 1 - o
            g.sp[sl] *= 1 - o[..., 0]
            g.ao[sl] = g.ao[sl] * (1 - o[..., 0]) + o[..., 0]
            g.al[sl] = np.maximum(g.al[sl], o[..., 0])
        h = np.sqrt(np.clip(1 - (1 + np.clip(d, -r, 0) / r) ** 2, 0, 1)) * r * (1 - flat)
        if bump is not None:
            h = h + bump
        if min(h.shape) < 2:
            return
        gy, gx = np.gradient(h, g.dy, g.dx)
        n = np.stack([-gx + tilt[0], -gy + tilt[1], np.ones_like(gx)], -1)
        n /= np.sqrt((n * n).sum(-1, keepdims=True))
        c = (aa(d) if a is None else aa(d) * a)[..., None]
        g.alb[sl] = g.alb[sl] * (1 - c) + alb * tone * c
        g.n[sl] = g.n[sl] * (1 - c) + n * c
        g.em[sl] = g.em[sl] * (1 - c) + (0 if em is None else (C(em) if isinstance(em, str) else em)) * c
        g.sp[sl] = g.sp[sl] * (1 - c[..., 0]) + sp * c[..., 0]
        g.ao[sl] = g.ao[sl] * (1 - c[..., 0]) + ao * c[..., 0]
        g.al[sl] = np.maximum(g.al[sl], c[..., 0])

    def tint(g, sl, a, alb):
        """Paint a colour on what is there; its form stays."""
        alb = C(alb) if isinstance(alb, str) else np.asarray(alb, np.float32)
        a = np.clip(a, 0, 1)[..., None]
        g.alb[sl] = g.alb[sl] * (1 - a) + alb * a

    def blob(g, pts, alb, n=6, smooth_=True, **k):
        q = curve(pts, n, closed=True) if smooth_ else pts
        sl = g.around(q)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = poly(X, Y, q)
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def limb(g, pts, rs, alb, **k):
        """A tapering tube along pts with a radius at each."""
        m = max(rs) + 3
        sl = g.around(pts, m)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = None
        for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:]):
            q = taper(X, Y, a, b, ra, rb)
            d = q if d is None else np.minimum(d, q)
        k.setdefault("r", max(rs))
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def ell(g, c, a, b, alb, turn=0, **k):
        m = max(a, b)
        sl = g.sl(c[0] - m, c[1] - m, c[0] + m, c[1] + m)
        X, Y = g.X[sl], g.Y[sl]
        if not X.size:
            return sl, X
        d = ellipse(X, Y, c, a, b, turn)
        k.setdefault("r", min(a, b))
        g.put(sl, d, alb(X, Y, d) if callable(alb) else alb, **{a: (b(X, Y, d) if callable(b) else b) for a, b in k.items()})
        return sl, d

    def stroke(g, pts, w, col, a=1.0):
        """A drawn line on what is there."""
        sl = g.around(pts, w + 2)
        X, Y = g.X[sl], g.Y[sl]
        if X.size:
            g.tint(sl, aa(line(X, Y, pts) - w * g.fat) * a, col)

    def dark(g, pts, k=0.6, soft=5.0, off=(0, 0), curve_=True):
        """Shade cast on what is there by a shape."""
        q = [(p[0] + off[0], p[1] + off[1]) for p in (curve(pts, 5, closed=True) if curve_ else pts)]
        sl = g.around(q, soft)
        X, Y = g.X[sl], g.Y[sl]
        if X.size:
            g.ao[sl] *= 1 - k * np.clip(0.5 - poly(X, Y, q) / soft, 0, 1)

    def lit(g, lamps, amb, cel=0):
        """lamps: (place (x, y, z toward us) in units, colour, reach, wrap) or, reach None, a far one by its direction."""
        t = np.zeros_like(g.alb) + np.asarray(amb, np.float32)
        spec = np.zeros_like(g.alb)
        for p, col, reach, wrap in lamps:
            col = np.asarray(col, np.float32)
            if reach is None:
                L = np.array(p, np.float32) / np.linalg.norm(p)
                L, fall = np.broadcast_to(L, g.n.shape), 1.0
            else:
                L = np.stack([p[0] - g.X, p[1] - g.Y, np.full(g.X.shape, p[2], np.float32)], -1)
                q = np.sqrt((L * L).sum(-1, keepdims=True))
                L, fall = L / q, 1 / (1 + (q[..., 0] / reach) ** 2)
            k = np.clip(((g.n * L).sum(-1) + wrap) / (1 + wrap), 0, 1) * fall
            if cel:
                k = np.round(k * cel) / cel
            t += col * k[..., None]
            H = L + np.array([0, 0, 1], np.float32)
            H = H / np.sqrt((H * H).sum(-1, keepdims=True))
            spec += col * (np.clip((g.n * H).sum(-1), 0, 1) ** 24 * fall)[..., None]
        c = g.alb * t * g.ao[..., None] + spec * g.sp[..., None] + g.em
        return shoulder(c), g.al


def shoulder(c):
    """Bright light rolls off instead of clipping."""
    c = np.maximum(c, 0)
    return np.where(c > 0.7, 0.7 + 0.3 * (1 - np.exp(-(c - 0.7) / 0.3)), c).astype(np.float32)


# ============================================================================== Mrs. Claus ==
WARM, MOON = np.array([1.62, 0.98, 0.46]), np.array([0.30, 0.52, 1.0])
FOC, EYE, HX, HY = 300.0, 130.0, 160.0, 585.0                          # the camera she was drawn by: focal length, eye height in cm, the horizon


def P3(x, y, z):
    """cm (right, up, away) -> units on the glass."""
    return HX + FOC * x / z, HY - FOC * (y - EYE) / z


CF, CW = np.array([-0.92, -0.40]), np.array([0.40, -0.92])             # the chair looks at the fire and a little at us
CB = np.array([8.4, 344.5])


def chair_pt(s_, h, w_):
    """A place on the chair: forward, up, across (-1 its far side, 1 the near one) -> the glass."""
    q = CB + CF * s_ + CW * 27.0 * w_
    return P3(q[0], h, q[1])


NEARC, FARC = chair_pt(0, 0, 1), chair_pt(0, 0, -1)
CHERRY = ["#4a1c0e", "#7c3618", "#a65426", "#c87a3c"]
SKIN, ROSE = "#ffd9c4", "#f0786c"
RED, GREEN, CREAM, FURW = "#b8181e", "#2c6a3c", "#efe4cc", "#efe8e6"
SK_LINE = "#7a3424"


class Turn:
    """The rocking: every point turns about where the runners touch, the skirt and the feet less and less."""

    def __init__(q, a):
        q.a = a

    def at(q, p, w=1.0, far=0.0):
        c = (NEARC[0] * (1 - far) + FARC[0] * far, NEARC[1] * (1 - far) + FARC[1] * far)
        r = math.radians(q.a * w)
        x, y = p[0] - c[0], p[1] - c[1]
        return c[0] + x * math.cos(r) - y * math.sin(r) + 0.35 * q.a * w, c[1] + x * math.sin(r) + y * math.cos(r)

    def pts(q, ps, w=1.0, far=0.0):
        return [q.at(p, w, far) for p in ps]

    def cloth(q, ps):
        """Points of the skirt: from the lap down they follow less."""
        return [q.at(p, float(smooth(700, 662, p[1]))) for p in ps]


def rocker(g, T, side):
    """One side of the chair's frame. side: 1 near, -1 far."""
    far = 0.0 if side > 0 else 1.0
    P = lambda s_, h: T.at(chair_pt(s_, h, side), 1.0, far)  # noqa: E731
    z = 1.0 if side > 0 else 0.86
    wd = CHERRY[2]
    # the runner: an arc of a big circle
    R = 150.0
    rp = [P(s_, R - math.sqrt(R * R - s_ * s_) + 1.8) for s_ in (-60, -48, -36, -24, -12, 0, 12, 24, 36, 48, 54)]
    g.limb(rp, [1.6 * z, 1.9 * z] + [2.4 * z] * 8 + [1.8 * z], wd, r=2.2, sp=0.25)
    for s0, s1 in ((22, 25), (-21, -27)):
        g.limb([P(s0, 44), P((s0 + s1) / 2, 26), P(s1, 6)], [2.2 * z, 2.9 * z, 1.9 * z], wd, sp=0.25)
        g.limb([P((s0 + s1) / 2 - 0.2, 27), P((s0 + s1) / 2 + 0.2, 23)], [3.4 * z, 3.4 * z], wd, ol=0.5, sp=0.3)
    g.limb([P(23, 20), P(-24, 19)], [1.4 * z, 1.4 * z], wd)
    return P, z, wd


def chair_back(g, T):
    for side in (-1,):
        rocker(g, T, side)
    P = lambda s_, h, w_: T.at(chair_pt(s_, h, w_), 1.0, (1 - w_) / 2)  # noqa: E731
    wd = CHERRY[2]
    # posts, spindles, the crest rail with its curl
    g.limb([P(-23, 44, -1), P(-32, 90, -1), P(-41, 134, -1)], [2.4, 2.4, 2.0], wd, sp=0.25)
    for w_ in (-0.6, -0.2, 0.2, 0.6):
        g.limb([P(-24, 46, w_), P(-32, 90, w_), P(-39, 128, w_)], [1.3, 1.7, 1.2], wd, ol=0.6)
    g.limb([P(-23, 44, 1), P(-32, 90, 1), P(-41, 134, 1)], [2.8, 2.8, 2.4], wd, sp=0.25)
    g.blob([P(-38, 124, -1.12), P(-38, 125, 0), P(-38, 124, 1.12), P(-42, 137, 1.2), P(-44, 146, 0.6), P(-45, 149, 0), P(-44, 146, -0.6), P(-42, 137, -1.2)], wd, r=3.0, sp=0.3)
    # a patchwork quilt hung over it
    q = [P(-46, 139, -0.75), P(-47, 146, 0), P(-46, 141, 0.95), P(-42, 118, 1.12), P(-37, 92, 1.16), P(-34, 80, 1.05), P(-36, 86, 0.2), P(-38, 96, -0.7)]

    def patch(X, Y, d):
        ax, ay = P(-46, 141, 0.0), P(-46, 141, 1.0)
        bx = P(-37, 92, 0.0)
        u = ((X - ax[0]) * (ay[0] - ax[0]) + (Y - ax[1]) * 0) / max((ay[0] - ax[0]) ** 2, 1) * 1.6
        v = (Y - ax[1]) / max(bx[1] - ax[1], 1) * 3.6
        i, j = np.floor(u), np.floor(v)
        k = np.mod(i * 2 + j * 3, 5)
        c = np.zeros(X.shape + (3,), np.float32)
        for n, h in enumerate(("#a8302c", "#e2cfa6", "#2f5f86", "#cf9434", "#3f7048")):
            c = np.where((k == n)[..., None], C(h), c)
        fu, fv = u - i, v - j
        return c * (1 - 0.45 * (np.minimum(np.minimum(fu, 1 - fu) * 9, np.minimum(fv, 1 - fv) * 9) < 0.9))[..., None]
    g.blob(q, patch, r=4.0, flat=0.5)


def chair_front(g, T):
    P, z, wd = rocker(g, T, 1)
    g.limb([P(24, 43), P(-25, 42)], [2.6, 2.6], wd, sp=0.25)


def chair_arm(g, T, side):
    P = lambda s_, h: T.at(chair_pt(s_, h, side), 1.0, (1 - side) / 2)  # noqa: E731
    wd = CHERRY[2]
    g.limb([P(20, 44), P(18, 56), P(19, 70)], [2.0, 2.7, 1.8], wd, sp=0.25)
    g.limb([P(-30, 74), P(-8, 73), P(14, 72), P(24, 70)], [2.2, 2.4, 3.0, 3.4], wd, r=3.0, sp=0.35)


def head(g, H, e):
    """Her head, about H(x, y) with (0, 0) between the eyes' height and the ear; she looks to the left and a little at us."""
    hair = lambda X, Y, d: np.array([0.90, 0.96, 1.16], np.float32) + 0 * X[..., None]  # noqa: E731
    strand = lambda cx, cy, f, ph=0.0: (lambda X, Y, d: 0.8 * np.sin(np.hypot(X - H(cx, cy)[0], Y - H(cx, cy)[1]) * f + ph))  # noqa: E731
    hl = "#4c3a52"
    B = lambda pts, *a, **k: g.blob([H(*p) for p in pts], *a, **k)  # noqa: E731
    # the bun, and holly in it
    B([(4, -18), (9, -23), (16, -22), (19, -16), (16, -10), (8, -10)], hair, r=6, line=hl, bump=strand(11, -14, 1.35))
    # the back of the hair, behind the ear
    B([(-7, -13), (1, -17), (10, -15), (16, -8), (17, 1), (13, 9), (6, 12), (2, 6), (0, -4)], hair, r=8, line=hl, bump=strand(-16, 8, 1.1))
    # face: brow, the far cheek, the chin, the jaw
    skin = lambda X, Y, d: lerp(lerp(C(SKIN), C("#e89a72"), 0.30 * smooth(-3.0, 0, d)), C(ROSE), 0.70 * np.clip(1.25 - np.hypot((X - H(-4.5, 6)[0]) / 6.2, (Y - H(-4.5, 6)[1]) / 5.0), 0, 1)  # noqa: E731
                                + 0.7 * np.clip(1.2 - np.hypot((X - H(-14.2, 5)[0]) / 2.8, (Y - H(-14.2, 5)[1]) / 4.2), 0, 1))
    B([(-13.2, -8), (-14.4, -3), (-15.4, 3), (-15.2, 8), (-12, 12.5), (-8, 15), (-3, 14.6), (3, 11), (6.5, 5), (7, -4), (4, -11), (-5, -13)], skin, r=10, line="#6a2a20", flat=0.25)
    # the double chin's crease, a dimple
    e_ = e["eyes"]
    # hair in front: swept up from the brow in two soft rolls, a curl before the ear
    B([(-14.2, -6), (-14.6, -11), (-10, -16.5), (-3, -17.5), (3, -15), (0, -10.5), (-6, -9.6), (-11, -8)], hair, r=5, line=hl, bump=strand(-8, 2, 1.1))
    B([(-1, -14), (5, -15.5), (11, -11), (13, -3), (11, 4), (7.5, 8), (5.6, 3), (6, -3), (3, -9)], hair, r=5, line=hl, bump=strand(-8, 4, 1.05, 1.0))
    # brows
    by = -6.0 - 1.6 * e["brow"]
    for x0, x1, k in ((-13.4, -9.8, 0.0), (-4.6, 0.8, 0.0)):
        m = (x0 + x1) / 2
        g.limb([H(x0, by + 0.8 + k), H(m, by - 0.5), H(x1, by + 0.7)], [0.7, 1.1, 0.65], "#eef0ff", ol=0.35, line="#8a5a4c")
    # eyes
    for x, w_, near in ((-11.6, 1.55, 0), (-2.4, 2.1, 1)):
        ey = -1.4
        if e_ in ("down", "shut", "happy"):
            s_ = -1.0 if e_ == "happy" else 1.0
            y1 = ey + dict(down=1.4, shut=0.9, happy=-1.0)[e_]
            g.stroke([H(x - w_, y1 - 0.9 * s_), H(x - w_ * 0.4, y1 + 0.15 * s_), H(x + w_ * 0.5, y1 + 0.15 * s_), H(x + w_, y1 - 0.8 * s_)], 0.75 if e_ != "happy" else 0.95, "#2c1014")
            if e_ == "down":
                g.stroke([H(x - w_, y1 - 2.2), H(x, y1 - 2.7), H(x + w_, y1 - 2.0)], 0.3, "#b0705c")
        else:
            gx, gy = dict(up=(-0.4, -1.1), us=(0.7, 0.1), fire=(-0.8, 0.5), you=(-0.85, -0.75), side=(-0.9, 0.0))[e_]
            c = H(x, ey)
            g.ell(c, (w_ + 0.35) * 1.2, 3.1, "#fffaf0", ol=0.4, line="#4a2420", r=0.5, em=np.array([0.25, 0.22, 0.2]))
            c = H(x + gx, ey + gy)
            g.ell(c, 1.55, 1.95, "#20344e", ol=0, r=0.5)
            sl = g.sl(c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2)
            q = circle(g.X[sl], g.Y[sl], (c[0] - 0.55, c[1] - 0.65), 0.55)
            g.em[sl] += aa(q)[..., None] * 0.85
            g.stroke([H(x - w_ - 0.3, ey - 1.3), H(x, ey - 2.7), H(x + w_ + 0.4, ey - 1.5)], 0.42, "#3a1a1c")
    # mouth
    mo = e["mouth"]
    if mo == "soft":
        g.stroke([H(-12.3, 8.2), H(-10.5, 9.4), H(-7.6, 9.6), H(-5.2, 8.2)], 0.5, "#8c2a28")
    elif mo == "smile":
        g.stroke([H(-13.2, 7.3), H(-11.2, 9.6), H(-7.6, 10.2), H(-4.0, 7.2)], 0.55, "#8c2a28")
        g.stroke([H(-4.4, 6.6), H(-3.4, 7.4)], 0.4, "#b05040")
    elif mo == "open":
        B([(-12.8, 7.4), (-9, 8.2), (-4.6, 7.0), (-5.6, 10.6), (-8.6, 12.2), (-11.6, 10.6)], "#7a1a1c", r=1, ol=0.5, line="#5a1416")
        g.stroke([H(-10.6, 10.9), H(-7.6, 11.2)], 0.7, "#e07060")
    elif mo == "yawn":
        B([(-12.8, 6.6), (-9.2, 5.6), (-5.4, 6.4), (-4.4, 10.0), (-6.0, 13.6), (-9.2, 14.6), (-12.2, 13.0), (-13.4, 9.8)], "#6a161a", r=1.5, ol=0.5, line="#5a1416")
        B([(-11.6, 12.0), (-9.0, 10.8), (-6.4, 11.8), (-6.8, 13.4), (-9.2, 14.2), (-11.4, 13.2)], "#d8685c", r=1, ol=0)
    elif mo == "kiss":
        g.ell(H(-11.4, 8.8), 1.5, 1.6, "#c8443c", ol=0.4, line="#8c2a28")
    elif mo == "o":
        g.ell(H(-9.2, 9.4), 1.7, 2.0, "#7a1a1c", ol=0.5, line="#5a1416")
    # nose: a small round one, it takes the light
    g.ell(H(-10.0, 3.4), 3.2, 2.8, "#f0a07c", r=2.5, ol=0, sp=0.2)
    g.stroke([H(-9.6, 5.6), H(-8.2, 5.3), H(-7.8, 4.0)], 0.35, "#a8523c")
    # spectacles: round, gold, low on the nose; the far glass is the narrower
    sy = 1.0 + 2.4 * e["spec"]
    for x, a_ in ((-12.6, 2.9), (-3.2, 4.1)):
        c = H(x, sy)
        sl = g.sl(c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6)
        d = ellipse(g.X[sl], g.Y[sl], c, a_ * 1.27, 5.2)
        g.em[sl] += (aa(d) * 0.05)[..., None] * np.array([1.0, 0.9, 0.7])
        gl = aa(np.abs(g.X[sl] - c[0] + 0.9 * (g.Y[sl] - c[1]) + 1.6) - 0.55) * aa(d + 0.9) * (g.Y[sl] < c[1] + 0.6)
        g.em[sl] += (gl * (0.34 if x > -5 and e_ in ("down", "shut", "happy") else 0.0))[..., None]
        g.tint(sl, aa(np.abs(d) - 0.55), "#6a3c10")
        g.em[sl] += (aa(np.abs(d) - 0.45) * np.clip(0.12 - (g.X[sl] - c[0]) * 0.08 - (g.Y[sl] - c[1]) * 0.05, 0, 1) * 0.8)[..., None] * np.array([1.0, 0.75, 0.3])
    g.stroke([H(-9.8, sy - 0.6), H(-8.6, sy - 1.3), H(-7.2, sy - 0.8)], 0.55, "#7a4614")
    g.stroke([H(0.9, sy - 0.6), H(6.6, -1.0)], 0.5, "#6a3c10")
    # holly
    for x, y, r_ in ((4.6, -17.6, -35), (9.6, -19.8, 30)):
        g.ell(H(x, y), 4.2, 1.9, "#2c7038", turn=r_, ol=0.5, r=1.5)
    for x, y in ((6.6, -18.0), (7.9, -17.0), (7.3, -19.4)):
        g.ell(H(x, y), 1.3, 1.3, "#d82020", ol=0.4, sp=0.6)


def fist(g, c, turn, z=1.0, skin=SKIN, point=True):
    """Her far hand, seen from the thumb's side: it holds a needle that runs through it; the forefinger lies along it to the right."""
    q = math.radians(turn)
    H = lambda x, y: (c[0] + z * (x * math.cos(q) - y * math.sin(q)), c[1] + z * (x * math.sin(q) + y * math.cos(q)))  # noqa: E731

    def finger(pts, rs, tone=1.0):
        g.limb([H(*k) for k in pts], [r * z for r in rs], C(skin) * tone, ol=0.45, line=SK_LINE, r=1.4 * z)
    for i in range(3):                                                 # the curled ones, one under the other
        finger([(3.6 - 1.5 * i, 1.0 + 1.0 * i), (0.4 - 1.2 * i, 4.0 + 0.5 * i)], [1.5, 1.4], 0.94)
    g.blob([H(-4.8, -2.6), H(-1.0, -4.4), H(3.0, -3.4), H(4.2, -0.4), H(2.4, 2.6), H(-1.6, 3.8), H(-5.0, 2.2)], skin, r=3.6 * z, ol=0.55, line=SK_LINE)
    if point:
        finger([(1.4, -2.6), (5.0, -2.6), (8.8, -0.8)], [1.5, 1.35, 1.05])
    finger([(-2.6, 0.8), (0.8, 0.4), (4.4, 0.6)], [1.7, 1.5, 1.15], 1.02)       # the thumb


def palm(g, c, turn, how="grip", z=1.0, flip=1, skin=SKIN):
    """A plump old hand, (0, 0) the middle of its back, the fingers to the left when turn is 0. how: "grip" closed round
    a needle that runs through (-3, 0), "hold" the same with the forefinger along it, "open", "point", "flat" (laid on something)."""
    q = math.radians(turn)
    H = lambda x, y: (c[0] + z * (x * math.cos(q) - flip * y * math.sin(q)), c[1] + z * (x * math.sin(q) + flip * y * math.cos(q)))  # noqa: E731
    fine = "#b0604a"

    def finger(pts, r0, r1, bias=1.0):
        g.limb([H(*p) for p in pts], [r0 * z] * (len(pts) - 1) + [r1 * z], C(skin) * bias, ol=0.42, line=SK_LINE, r=r0 * z)
    if how == "open":
        for i, (ex, ey) in enumerate(((-8.6, -4.6), (-10.4, -1.6), (-10.0, 1.6), (-8.0, 4.4))):
            finger([(-2.6, -2.7 + 1.8 * i), (ex, ey)], 1.45, 1.15)
        finger([(1.6, -3.4), (-1.2, -8.0)], 1.7, 1.25)
        g.blob([H(-3.6, -3.4), H(0.6, -4.2), H(4.2, -3.0), H(4.8, 1.0), H(2.6, 4.0), H(-2.2, 4.2), H(-4.0, 1.0)], skin, r=3.4 * z, ol=0.4, line=SK_LINE)
        g.stroke([H(-0.4, -2.4), H(1.4, 0.0), H(0.8, 2.6)], 0.28, fine, 0.7)
        return
    if how == "flat":
        for i in range(4):
            finger([(-1.4, -2.6 + 1.7 * i), (-6.6 + 0.35 * abs(i - 1.3), -2.4 + 1.65 * i)], 1.3, 1.05)
        g.blob([H(-3.0, -3.4), H(1.0, -4.0), H(4.4, -2.8), H(4.8, 1.4), H(2.0, 3.8), H(-2.4, 3.6)], skin, r=3.6 * z, ol=0.4, line=SK_LINE)
        finger([(0.8, -3.4), (-3.4, -5.0)], 1.35, 1.1)
        return
    # the back of the hand, then the fingers folded over the needle, then the thumb on top
    g.blob([H(-2.4, -3.6), H(1.4, -4.2), H(4.8, -2.8), H(5.4, 1.2), H(2.6, 4.0), H(-1.8, 3.6), H(-3.6, 0.4)], skin, r=3.8 * z, ol=0.6, line=SK_LINE)
    n = 4 if how == "grip" else 3
    for i in range(n):
        k = i + (4 - n)
        y = -2.6 + 1.75 * k
        finger([(-0.6, y - 0.2), (-3.6, y - 0.1), (-4.5, y + 0.9)], 1.15, 0.95, 1.0 - 0.03 * k)
    if how in ("hold", "point"):
        ln = -8.2 if how == "hold" else -10.6
        finger([(-0.4, -3.0), (-4.4, -4.0), (ln, -2.6 if how == "hold" else -3.6)], 1.3, 1.0)
    else:
        finger([(1.6, -3.2), (-2.4, -4.4)], 1.35, 1.1)
    g.stroke([H(0.6, -1.6), H(1.6, 0.4), H(1.2, 2.2)], 0.26, fine, 0.6)


STRIPE = 7.6


def scarf(g, path, wd=7.8, start=0.0, tassels=True, first=0, cols=("#c81e22", "#f4ece4"), stripe=STRIPE, squash=1.0):
    """Thick knitted wool along a path (points, already where they belong): stripes, ribs, soft bulging edges, a fringe at its end."""
    P = curve(path, 7)
    a_, b_ = np.array(P[-2]), np.array(P[-1])
    v = (b_ - a_) / (np.linalg.norm(b_ - a_) + 1e-6)
    if tassels:
        for i in range(6):
            o = (i - 2.5) / 2.5 * (wd - 1.2)
            q = (b_[0] - v[1] * o - v[0], b_[1] + v[0] * o - v[1])
            e = (q[0] + v[0] * 6.4 - v[1] * o * 0.12, q[1] + v[1] * 6.4 + v[0] * o * 0.12)
            g.limb([q, ((q[0] + e[0]) / 2 + 0.4 * (i % 2), (q[1] + e[1]) / 2), e], [1.0, 1.15, 0.8], cols[1] if i % 2 else "#e6d6c4", ol=0.45, line="#6a4440", r=1.1)
    sl = g.around(P, wd + 4)
    X, Y = g.X[sl], g.Y[sl]
    if not X.size:
        return
    d, s_, side = along(X, Y, P)
    n = np.floor((s_ + start) / stripe).astype(int) + first
    f = (s_ + start) / stripe - np.floor((s_ + start) / stripe)
    w = (wd + 0.7 * np.sin(np.clip(f, 0, 1) * math.pi) - 0.4) * squash
    tot = s_.max()
    end = (X - b_[0]) * v[0] + (Y - b_[1]) * v[1]                       # square at its ends, not round
    a0, b0 = np.array(P[0]), np.array(P[1])
    v0 = (b0 - a0) / (np.linalg.norm(b0 - a0) + 1e-6)
    beg = -((X - a0[0]) * v0[0] + (Y - a0[1]) * v0[1])
    e = np.maximum(d - w, np.maximum(np.where(s_ >= tot - 0.01, end, -9), np.where(s_ <= 0.01, beg, -9)))
    red = np.mod(n, 2) == 0
    c = np.where(red[..., None], C(cols[0]), C(cols[1]))
    rib = np.cos(side * TAU / 3.1)                                       # ribs along it, stitches across them
    vee = np.cos((s_ + 1.1 * np.abs(np.mod(side + 0.78, 1.55) - 0.78)) * TAU / 2.5)
    c = c * (1 + 0.07 * rib + 0.045 * vee)[..., None] * (1 - 0.20 * np.exp(-(np.minimum(f, 1 - f) * stripe / 0.7) ** 2))[..., None]
    g.put(sl, e, np.clip(c, 0, 1.2), r=3.6, bump=0.55 * rib + 0.45 * np.sin(np.clip(f, 0, 1) * math.pi), ol=0.8, line="#3c1418")


def needles(g, a, b, col="#f2d49a", knob="#d83a2c"):
    """One of them, from its knob to its tip."""
    g.limb([a, b], [0.85, 0.55], col, ol=0.6, line="#4a2410", r=0.8, sp=0.4)
    g.ell(a, 1.9, 1.9, knob, ol=0.5, sp=0.6)


def loops(g, a, b, n, col):
    """The stitches that sit on a needle from a to b."""
    for i in range(n):
        t = (i + 0.5) / n
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        g.ell(p, 1.15, 1.6, col, ol=0.35, line="#4a1418", r=1.2)


def dress(X, Y, d=None):
    """The red of her dress: brick where the fire warms it, wine on the side away from it."""
    k = smooth(134, 200, X - 0.25 * (Y - 640))
    return lerp(lerp(C("#c23a24"), C("#a81f22"), smooth(0.0, 0.5, k)), C("#741226"), smooth(0.45, 1.0, k))


def pleat(X, Y, d, f=0.42, ph=0.0):
    """Folds in a sleeve: broad ones, sharper on one side."""
    q = X * f - Y * f * 0.86 + ph
    return np.sin(q + 0.45 * np.sin(q))


def sleeve(g, pts, rs, col=None, fold=1.0, ph=0.0):
    k = lambda X, Y, d: (1 - 0.26 * np.clip(-pleat(X, Y, d, ph=ph), 0, 1) * smooth(-0.5, -3, d))[..., None]  # noqa: E731
    base = dress if col is None else (lambda X, Y, d: C(col) + 0 * X[..., None]) if not callable(col) else col
    g.limb(pts, rs, lambda X, Y, d: base(X, Y, d) * k(X, Y, d), bump=lambda X, Y, d: fold * pleat(X, Y, d, ph=ph) * smooth(0, -3, d))


def cuff(g, a, b, r=4.9):
    """White wool where the sleeve ends, from a toward b (the hand)."""
    a, b = np.array(a), np.array(b)
    v = (b - a) / (np.linalg.norm(b - a) + 1e-6)
    g.limb([tuple(a - v * 1.4), tuple(a + v * 1.6)], [r, r - 0.2], FURW, r=3, bump=lambda X, Y, d: 0.5 * noise(X, Y, 1.7, 5))


# what the needles do, a beat 0..3: (near hand, near tip, far hand, far tip), added to their places
BEATS = [((0, 0), (0, 0), (0, 0), (0, 0)), ((0.8, -1.6), (3.0, -3.6), (-0.4, 0.6), (0.6, 1.4)), ((-1.0, -0.6), (-3.4, 0.4), (0.6, -0.4), (1.2, -1.8)), ((0.4, 1.0), (-0.8, 2.6), (-0.6, -1.0), (-1.8, -0.6))]


def mrs_claus(X, Y, pose=None, at=(178.0, 707.0), z=1.0, lamps=None, amb=None):
    """Mrs. Claus in her rocking chair, knitting. pose: a dict (see MRS). Its words:
    face (eyes, mouth, brow, spec), tilt, dy (the head), beat (the needles, 0..3), arms ("knit", "count", "show", "wave", "mouth", "rest", "wind"),
    n (which of an arm's places), work ("short", "long", "done", "green", None: nothing in her hands)."""
    p = pose or {}
    X, Y = (X - at[0]) / z + NEARC[0], (Y - at[1]) / z + NEARC[1]
    g = G(X, Y)
    T = Turn(0.0)
    e = dict(eyes="down", mouth="soft", spec=0.0, brow=0.0)
    e.update(p.get("face", {}))
    arms, n, work = p.get("arms", "knit"), p.get("n", 0), p.get("work", "long")
    chair_back(g, T)
    chair_arm(g, T, -1)
    # feet: slippers, on the floor whatever the chair does
    for x, y in ((130, 701), (146, 706)):
        g.blob([(x - 8, y - 1), (x - 6.5, y - 5), (x, y - 6.5), (x + 6, y - 8), (x + 9, y - 4), (x + 9, y + 1.4), (x - 5, y + 2)], "#2c6a4a", r=4, sp=0.2)
        g.ell((x - 6.2, y - 4.6), 2.5, 2.4, FURW, ol=0.5, line="#4a3c50", bump=lambda X, Y, d: 0.4 * noise(X, Y, 1.4, 3))
        g.stroke([(x - 7, y + 1.2), (x + 8, y + 0.8)], 0.5, "#123024")

    def folds(X, Y, d):
        q = (X - 160) / (18 + 0.38 * np.clip(Y - 650, 0, 60))
        return (2.2 * np.sin(q * 8.5 + 0.5) + 0.5 * np.sin(q * 17 + 2)) * smooth(652, 684, Y)
    g.blob([(194, 650), (178, 643), (160, 645), (146, 648), (137.5, 654), (134.5, 664), (131, 680), (127, 692), (140, 698.5), (158, 700), (176, 694), (188, 682), (198, 668)], lambda X, Y, d: dress(X, Y) * (1 - 0.34 * np.clip(-folds(X, Y, d) / 2.2, 0, 1))[..., None], r=9, bump=folds)
    g.limb(curve([(127, 691), (140, 697.5), (158, 699), (176, 693)], 5), [2.7] * 16, FURW, r=2.6, bump=lambda X, Y, d: 0.5 * noise(X, Y, 1.8, 5))
    ap = [(184, 645), (164, 645.5), (149, 648.5), (141, 655), (138.5, 666), (136, 680), (147, 685.5), (160, 686.5), (165, 674), (168, 662), (179, 656)]
    g.blob([(a, b + 1.6) if b > 660 else (a, b) for a, b in ap], "#dccfb4", r=2, ol=0.6, line="#6a4a40", bump=lambda X, Y, d: 0.9 * np.sin(X * 1.5))       # its frill
    g.blob(ap, CREAM, r=7, bump=lambda X, Y, d: 0.6 * folds(X, Y, d), line="#8a6a58", ol=0.3)
    g.blob([(170, 606), (180, 603), (192, 608), (198, 624), (199, 642), (194, 654), (176, 653), (166, 642), (163, 626), (164, 613)], lambda X, Y, d: dress(X, Y) * (1 - 0.22 * np.clip(np.sin(X * 0.5 + Y * 0.33), 0, 1) * smooth(630, 645, Y))[..., None], r=11)
    show = work in ("short", "long", "done")
    # ------------------------------------------------------------- the far arm, the wool, the needles, the hands
    b = BEATS[p.get("beat", 0) % 4]
    nh, nt, fh, ft = ((b0[0] + b1[0], b0[1] + b1[1]) for b0, b1 in zip(((161.0, 633.0), (138.5, 632.5), (134.0, 629.0), (157.5, 633.0)), b))
    nk, fk = (178.0 + b[0][0] * 0.4, 618.0 + b[0][1] * 1.6), (117.0 + b[2][0] * 0.4, 620.0 + b[2][1] * 1.6)
    hang = [(148.0, 635.0), (146.0, 644), (141.0, 655), (137.0, 670)]
    tail = dict(short=[], long=[(135.5, 685), (131.0, 697), (121.5, 706), (130.0, 711.5), (142.0, 711.0)], done=[(135.5, 685), (131.0, 697), (121.5, 706), (130.0, 711.5), (142.0, 711.0)])

    def wool():
        if work == "green":
            g.blob([(140.5, 634.0), (155.0, 634.6), (153.6, 647), (139.0, 646)], lambda X, Y, d: C("#3f9a4c") * (1 + 0.10 * np.cos(X * TAU / 2.2))[..., None], r=2.5, bump=lambda X, Y, d: 0.5 * np.cos(X * TAU / 2.2), smooth_=False, line="#143018")
            g.stroke(curve([(153, 646), (152, 655), (144, 659), (146, 654)], 5), 0.5, "#3f9a4c")
            g.ell((146.0, 654.5), 6.0, 5.6, "#3f9a4c", bump=lambda X, Y, d: 0.7 * np.sin((X + Y) * 2.0) * (X < 146) + 0.7 * np.sin((X - Y) * 2.0) * (X >= 146), line="#143018")
        elif show:
            g.dark(curve([(x + 4, y + 3) for x, y in hang], 4) + [(150, 672), (164, 640)], 0.30, 6, curve_=False)
            scarf(g, hang + tail[work])

    col = {"green": "#4cb05a"}.get(work, "#d82a28")

    def far():
        sleeve(g, [(168, 614), (152, 625), (143, 628.5)], [6.2, 5.6, 4.4])
        cuff(g, (142.5, 628.8), fh, 4.4)
        wool()
        if work:
            needles(g, fk, ft)
            loops(g, (143.0, 630.6 + b[3][1] * 0.4), (154.5, 632.4 + b[3][1] * 0.3), 5, col)
        fist(g, fh, 10)

    def near():
        el = (194, 640)
        sleeve(g, [(193, 617), el, (nh[0] + 10.5, nh[1] + 3.6)], [7.4, 6.8, 4.9])
        cuff(g, (nh[0] + 9.0, nh[1] + 3.0), nh, 5.0)
        if work:
            needles(g, nk, nt)
            # the strand from her basket, over the near forefinger
            g.stroke(curve([(149, 633), (154, 627.5), (160, 628.5), (167, 640), (171, 650)], 6), 0.5, col)
        palm(g, nh, -8, "hold", 1.08)
    # places for the arms: elbow, hand
    if arms in ("knit", "rest", "count", "mouth", "one"):
        far()
    elif arms == "lap":
        sleeve(g, [(168, 614), (156, 632), (152, 641)], [6.2, 5.6, 4.6])
        cuff(g, (152, 641.6), (148, 647), 4.5)
        palm(g, (146.5, 647.5), -24, "flat", 1.05)
    elif arms == "show":                                               # she holds it up, all of it, and looks it over
        k = [(0, 0), (-1.5, -3.0)][n]
        fh_, nh_ = (117.0 + k[0], 607.0 + k[1]), (143.0 + k[0], 612.0 + k[1])
        sleeve(g, [(168, 614), (146, 624), (124 + k[0], 612 + k[1])], [6.2, 5.6, 4.4])
        cuff(g, (123.5 + k[0], 611.4 + k[1]), fh_, 4.4)
        g.dark([(110, 616), (146, 616), (140, 676), (112, 676)], 0.25, 6, (3, 3))
        x0 = 131.0 + k[0]
        scarf(g, [(x0 + 7.4, 612 + k[1]), (x0 + 6.6, 632), (x0 + 5.0, 652), (x0 + 6.0, 676)], 8.0)
        scarf(g, [(x0 - 6.6, 607 + k[1]), (x0 - 7.0, 628), (x0 - 5.6, 648), (x0 - 8.0, 690)], 8.0, first=1)
        # over the top it is one piece, folded
        g.dark([(x0 - 1.4, 612 + k[1]), (x0 + 1.4, 612 + k[1]), (x0 + 1.0, 660), (x0 - 1.0, 660)], 0.35, 3)
        fist(g, fh_, 4, 1.0, point=False)
    elif arms in ("wave",):
        a = [-10, 12][n]
        el, h_ = (143, 617), (130.0 + 0.10 * a, 594.0)
        wool()
        if work:
            needles(g, fk, ft)
            needles(g, nk, nt)
            loops(g, (143.0, 630.6), (154.5, 632.4), 5, col)
        sleeve(g, [(168, 614), el, (132.4, 602)], [6.2, 6.0, 4.5])
        cuff(g, (132.0, 600.6), h_, 4.5)
        palm(g, h_, 78 + a, "open", 1.12, 1)
    elif arms == "wind":                                               # 0 she lifts it to him, 1 it goes round, 2 a pat on it, 3 a hand on his cheek
        fe, fh_ = [((146, 620), (124, 612)), ((144, 622), (122, 616)), ((144, 622), (122, 616)), ((144, 624), (126, 622))][n]
        ne, nh_ = [((166, 641), (140, 627)), ((162, 642), (127, 634)), ((162, 642), (122, 640)), ((162, 640), (125, 626))][n]
        sleeve(g, [(168, 614), fe, (fh_[0] + 7.5, fh_[1] + 4.0)], [6.2, 5.6, 4.4])
        cuff(g, (fh_[0] + 7.0, fh_[1] + 3.4), fh_, 4.4)
        palm(g, fh_, 24, "flat", 1.0, -1)
    shawl(g)
    hc, HZ, piv = (171, 584), 1.27, (176, 599)
    q = math.radians(p.get("tilt", -10))

    def H(x, y):
        x, y = hc[0] + x * HZ - piv[0], hc[1] + y * HZ - piv[1]
        return piv[0] + x * math.cos(q) - y * math.sin(q), piv[1] + x * math.sin(q) + y * math.cos(q) + p.get("dy", 0.0)
    g.dark([H(-13, 6), H(-8, 18), H(4, 16), H(8, 6)], 0.55, 7, (1, 3))
    throat(g)
    head(g, H, e)
    chair_front(g, T)
    chair_arm(g, T, 1)
    duo = p.get("duo")
    if duo:
        back = g.lit(HOME if lamps is None else lamps, AMB if amb is None else amb, 12)
        him = santa_claus(X, Y, SANTA[duo], (NEARC[0] - 96.0 + SANTA[duo].get("dx", 0), NEARC[1] + 2.0), HIS_Z, True, SBACK)
        g = G(X, Y)
    if arms in ("knit", "rest"):
        near()
    elif arms == "one":                                                # the knitting stays in one hand
        near()
    elif arms == "count":                                              # the forefinger goes along the needle, stitch by stitch
        needles(g, nk, nt)
        h_ = (153.0 + 5.4 * n, 621.0 + 1.0 * n)
        sleeve(g, [(193, 617), (193, 638), (h_[0] + 11.4, h_[1] + 3.6)], [7.4, 6.8, 4.9])
        cuff(g, (h_[0] + 9.8, h_[1] + 2.6), h_, 5.0)
        palm(g, h_, -52, "point", 1.12)
    elif arms == "mouth":                                              # a hand before a yawn
        needles(g, nk, nt)
        h_ = [(160.0, 606.0), (157.5, 602.0)][n]
        sleeve(g, [(193, 617), (186, 640), (h_[0] + 9, h_[1] + 11)], [7.4, 7.0, 4.9])
        cuff(g, (h_[0] + 7.6, h_[1] + 9.2), h_, 5.0)
        palm(g, h_, 58, "flat", 1.12)
    elif arms == "lap":
        sleeve(g, [(193, 617), (195, 640), (174, 645)], [7.4, 6.8, 4.9])
        cuff(g, (172.6, 645.4), (164, 647), 5.0)
        palm(g, (164.0, 646.6), -6, "flat", 1.1)
    elif arms == "show":
        sleeve(g, [(193, 617), (178, 640), (nh_[0] + 9.6, nh_[1] + 7.6)], [7.4, 6.8, 4.9])
        cuff(g, (nh_[0] + 8.4, nh_[1] + 6.2), nh_, 5.0)
        palm(g, nh_, 20, "grip", 1.08)
    elif arms == "wave":
        sleeve(g, [(193, 617), (194, 640), (nh[0] + 10.5, nh[1] + 3.6)], [7.4, 6.8, 4.9])
        cuff(g, (nh[0] + 9.0, nh[1] + 3.0), nh, 5.0)
        palm(g, nh, -8, "hold", 1.08)
    elif arms == "wind":
        if n == 0:
            scarf(g, curve([(110, 622), (118, 631), (130, 632), (139, 627)], 4), 6.8, tassels=False)
            scarf(g, [(138.5, 628), (137, 644), (139, 662), (137, 678)], 7.4)
        sleeve(g, [(193, 617), ne, (nh_[0] + 9.0, nh_[1] + 6.4)], [7.4, 6.6, 4.9])
        cuff(g, (nh_[0] + 8.0, nh_[1] + 5.4), nh_, 5.0)
        palm(g, nh_, (26, 14, 6, 34)[n], "flat" if n else "grip", 1.12)
    if lamps is None:
        lamps = HOME
    rgb, a = g.lit(lamps, AMB if amb is None else amb, 12)
    if duo:
        c, al = lerp(back[0], him[0], him[1]), np.maximum(back[1], him[1])
        rgb, a = lerp(c, rgb, a), np.maximum(al, a)
    return rgb, a


# the light she sits in: the fire at her feet's side, the cold window behind, a little from the front, the tree's glow
HOME = [((64, 650, 55), WARM * 1.75, 130.0, 0.22), ((0.62, -0.62, -0.42), MOON * 1.25, None, 0.0), ((0.1, -0.5, 0.85), np.array([0.30, 0.20, 0.17]), None, 0.3)]
AMB = (0.21, 0.125, 0.145)


def throat(g, at=lambda q: q):
    """Her lace collar, scalloped, over the shawl; the brooch that shuts it. Her chin hangs over it, so the head comes after."""
    for x, y in ((157.0, 607.0), (161.0, 609.6), (165.6, 610.6), (170.2, 610.0), (174.6, 607.8)):
        g.ell(at((x, y)), 2.8, 2.3, "#f2eeee", r=2.0, line="#4a2c34", ol=0.5)
    g.blob([at(q) for q in ((157, 599), (170, 597), (178, 601), (174, 606), (167, 608.6), (161, 607.6))], "#e6dcdc", r=3, ol=0)
    g.dark([at(q) for q in ((154, 596), (178, 596), (178, 604), (167, 607), (157, 604))], 0.42, 3, curve_=False)
    g.ell(at((161.0, 610.4)), 2.0, 2.2, "#e0ac48", sp=0.8, ol=0.6)
    g.ell(at((161.0, 610.4)), 1.0, 1.1, "#2e6e94", sp=0.9, ol=0)


def shawl(g):
    """Green wool about her shoulders, a cream border, a fringe."""
    knit = lambda X, Y, d: 0.9 * np.sin((X + Y) * 0.52) + 0.25 * np.sin((X - Y) * 1.1)  # noqa: E731
    g.blob([(178, 598), (187, 600), (196, 608), (201, 622), (202, 638), (194, 646), (186, 640), (180, 634), (172, 624), (166, 614), (172, 606)],
           lambda X, Y, d: lerp(C(GREEN), C("#e9dcb8"), ((np.abs(d + 3.4) < 0.8) | (np.abs(d + 5.6) < 0.45)).astype(np.float32)), r=9, bump=knit)
    edge = curve([(166, 614), (172, 624), (180, 634), (186, 640), (194, 646)], 4)
    for q in edge[1:]:
        g.limb([q, (q[0] - 1.6, q[1] + 4.4)], [0.8, 0.5], "#e9dcb8", ol=0.35, r=1)


# ======================================================================== her poses, what she does ==
_down, _boff = dict(eyes="down", mouth="soft"), dict(brow=0.5, spec=1.0)
FACE = dict(knit=dict(face=_down), blink=dict(face=dict(eyes="shut", mouth="soft")), hum=dict(face=dict(eyes="shut", mouth="smile", brow=0.4)), smile=dict(face=dict(eyes="down", mouth="smile")),
            fire=dict(face=dict(eyes="fire", mouth="smile", **_boff)), us=dict(face=dict(eyes="us", mouth="smile", **_boff)), wink=dict(face=dict(eyes="happy", mouth="smile", **_boff)),
            laugh=dict(face=dict(eyes="happy", mouth="open", **_boff)), oh=dict(face=dict(eyes="up", mouth="o", brow=1.0, spec=1.0)),
            up=dict(face=dict(eyes="up", mouth="soft", brow=0.9, spec=1.0), tilt=6), upblink=dict(face=dict(eyes="shut", mouth="soft", brow=0.9, spec=1.0), tilt=6), upsmile=dict(face=dict(eyes="up", mouth="smile", brow=0.9, spec=1.0), tilt=6),
            santa=dict(face=dict(eyes="you", mouth="smile", brow=0.7, spec=1.0), tilt=6), santawink=dict(face=dict(eyes="happy", mouth="smile", brow=0.7, spec=1.0), tilt=6), santalaugh=dict(face=dict(eyes="happy", mouth="open", brow=0.7, spec=1.0), tilt=6),
            kiss=dict(face=dict(eyes="happy", mouth="kiss", brow=0.6, spec=1.0), tilt=6),
            doze=dict(face=dict(eyes="shut", mouth="soft", spec=1.6), tilt=-19, dy=1.6), doze2=dict(face=dict(eyes="shut", mouth="soft", spec=1.6), tilt=-19, dy=2.8))
MRS = {k: dict(v) for k, v in FACE.items()}                              # every face over the knitting, upright, the needles at rest
SWING = (5, 4, 2, 0, -2, -4, -5)                                         # the rock's places, in pixels at the height of her head; + is back
for _i, _a in enumerate(SWING):
    for _f in ("knit", "smile", "hum", "fire"):                          # the same places with four faces: the body's steps are shared
        MRS["%s%+d" % (_f, _a) if _a else _f] = dict(FACE[_f], a=_a, beat=(1, 2, 3, 0, 1, 2, 3)[_i])
for _k in range(4):
    MRS["stitch%d" % _k] = dict(FACE["knit"], beat=_k)
for _k in range(3):
    MRS["count%d" % _k] = dict(face=dict(eyes="down", mouth=("soft", "o", "soft")[_k]), arms="count", n=_k)
MRS.update(show0=dict(FACE["santa"], face=dict(eyes="side", mouth="soft", brow=0.6, spec=0.6), tilt=0, arms="show", n=0, work="done"), show1=dict(face=dict(eyes="side", mouth="smile", brow=0.6, spec=0.6), tilt=0, arms="show", n=1, work="done"),
           wave0=dict(FACE["santa"], arms="wave", n=0), wave1=dict(FACE["santa"], arms="wave", n=1),
           yawn0=dict(face=dict(eyes="shut", mouth="o", brow=0.8, spec=0.8), tilt=6, arms="mouth", n=0), yawn1=dict(face=dict(eyes="shut", mouth="yawn", brow=1.2, spec=0.8), tilt=10, arms="mouth", n=1),
           scarf0=dict(FACE["santa"], arms="wind", n=0, work=None, duo="bend"), scarf1=dict(FACE["santa"], arms="wind", n=1, work=None, duo="bendscarf"), scarf2=dict(FACE["santawink"], arms="wind", n=2, work=None, duo="bendsmile"),
           scarf3=dict(FACE["santalaugh"], arms="wind", n=3, work=None, duo="bendsmile"), kissed=dict(FACE["santawink"], arms="wind", n=2, work=None, duo="kiss"), bare=dict(FACE["santa"], work=None, arms="lap"))


def _rock(face, ms=130, swing=SWING):
    """There and back, slower at the ends."""
    n, m, last = [("%s%+d" % (face, a) if a else face) for a in swing], len(swing) // 2, max(swing)
    stand = {0: 0, 2: 10, 4: 60}
    way = list(range(m, len(swing))) + list(range(len(swing) - 2, -1, -1)) + list(range(1, m))
    q = [(n[i], ms + (300 if abs(swing[i]) == last else stand[abs(swing[i])])) for i in way]
    return [(q[0][0], ms // 2)] + q[1:] + [(q[0][0], ms - ms // 2)]      # it ends upright too: a seam between two acts is then no step of its own


ACTS = dict(                                                             # they begin and end upright at the knitting, so any may follow any; but doze and wake
    # (join them on to one another) and evening, which ends at the green
    rock=_rock("knit"), rocksmile=_rock("smile"), rockhum=_rock("hum"), rockfire=_rock("fire"),
    rock5=_rock("knit", 160, (4, 2, 0, -2, -4)), rocksmile5=_rock("smile", 160, (4, 2, 0, -2, -4)), rockhum5=_rock("hum", 160, (4, 2, 0, -2, -4)),   # cheaper: five places, not seven
    still=[("knit", 600)],
    stitch=[("stitch%d" % k, 190) for k in (0, 1, 2, 3)] * 3,
    blink=[("knit", 900), ("blink", 130), ("knit", 500)],
    smile=[("knit", 200), ("smile", 1800), ("knit", 300)],
    fire=[("knit", 200), ("fire", 2600), ("knit", 300)],
    us=[("knit", 200), ("us", 1700), ("wink", 280), ("us", 900), ("knit", 300)],
    laugh=[("knit", 150)] + [("laugh", 380), ("wink", 180)] * 3 + [("us", 700), ("knit", 300)],
    hear=[("knit", 150), ("oh", 500), ("up", 1500), ("upblink", 130), ("up", 700), ("upsmile", 1600), ("knit", 300)],
    santa=[("knit", 200), ("santa", 2200), ("santawink", 200), ("santa", 1200), ("knit", 300)],
    santalaugh=[("knit", 200), ("santa", 500)] + [("santalaugh", 380), ("santawink", 180)] * 3 + [("santa", 800), ("knit", 300)],
    count=[("knit", 200), ("count0", 420), ("count1", 420), ("count2", 520), ("count0", 420), ("count1", 420), ("count2", 700), ("smile", 700), ("knit", 300)],
    show=[("knit", 200), ("show0", 1500), ("show1", 1700), ("show0", 500), ("show1", 1200), ("knit", 300)],
    wave=[("knit", 200)] + [("wave0", 230), ("wave1", 230)] * 5 + [("santa", 700), ("knit", 300)],
    yawn=[("knit", 300), ("yawn0", 350), ("yawn1", 1500), ("yawn0", 300), ("blink", 350), ("knit", 300)],
    doze=[("blink", 500), ("doze", 1500), ("doze2", 1500), ("doze", 1500), ("doze2", 1500), ("doze", 700)],
    wake=[("doze", 200), ("oh", 700), ("upblink", 140), ("up", 700), ("smile", 700), ("knit", 300)],
    # with him, beat for beat with SANTA_ACTS["evening"], begun together: oh, his boots - the scarf - a kiss - her hands lie in her lap while he goes, then she casts on
    # the green; hold "rock5@green" after it. What of him comes into her window is painted by her clip
    evening=[("knit", 300), ("santa", 900), ("santalaugh", 1300), ("santa", 1500), ("scarf0", 1700), ("scarf1", 1400), ("scarf2", 900), ("scarf3", 2000), ("kissed", 1600), ("scarf3", 900), ("bare", 10900), ("knit@green", 300)])


def rolled(a, w, X, Y, at=(178.0, 707.0), z=1.0):
    """Where each pixel of the window comes from when the chair is rolled by a (pixels, at her head's height, + back):
    whole rows go sideways by whole pixels, so that a colour stays itself; the runners and legs also rise and fall."""
    x, y = X[SS // 2::SS, SS // 2::SS], Y[SS // 2::SS, SS // 2::SS]
    lever = np.maximum((at[1] + 3 * z - y) / (146.0 * z), 0)
    dx = np.round(a * lever * 1.0)
    dy = np.where(y > at[1] - 39 * z, np.round((x - at[0]) * a / 146.0 / z / ASPECT), 0)
    j, i = np.floor(x - dx - w[1].start / SS).astype(int), (np.floor(y / ASPECT) - dy - w[0].start / SS).astype(int)
    ok = (i >= 0) & (i < x.shape[0]) & (j >= 0) & (j < x.shape[1])
    return np.clip(i, 0, x.shape[0] - 1), np.clip(j, 0, x.shape[1] - 1), ok


def flat(s, w, fn, poses, n=48, foot=(178.0, 707.0), z=1.0):
    """The poses as pixel art: n colours of the figure's own, crisp edges, no crumbs. What moves by a pixel then costs its edges,
    not its every pixel. A pose's "a" (the rock) is made from the one that does not lean, by moving pixels."""
    X, Y = s.grid(w)
    raw, order = {}, []
    for q in poses:
        k = repr(sorted((a, b) for a, b in q.items() if a != "a"))
        order.append(k)
        if k not in raw:
            rgb, a = fn(X, Y, {a: b for a, b in q.items() if a != "a"})
            a = np.broadcast_to(a, X.shape)
            c = s.down(rgb * a[..., None]) / np.maximum(s.down(a), 1e-3)[..., None]
            raw[k] = [np.clip(c, 0, 1), s.down(a) > 0.5]
    px = np.concatenate([c[o] for c, o in raw.values()]).astype(np.float32)
    L = F.oklab(px)
    cen = F.kmeans(L, n, limit=16000)
    ix = F.assign(L, cen)
    tab = np.array([px[ix == k].mean(0) if (ix == k).any() else (0, 0, 0) for k in range(len(cen))], np.float32)
    at, done = 0, {}
    for k, (c, o) in raw.items():
        i = np.zeros(o.shape, np.int32)
        i[o] = ix[at:at + o.sum()]
        at += int(o.sum())
        done[k] = (tab[i], o)
    out = []
    for q, k in zip(poses, order):
        c, o = done[k]
        if q.get("a"):
            i, j, ok = rolled(q["a"], w, X, Y, foot, z)
            c, o = c[i, j], o[i, j] & ok
        up = lambda z: np.repeat(np.repeat(z, SS, 0), SS, 1)  # noqa: E731
        out.append((up(c), up(o.astype(np.float32))))
    return lambda X, Y, k: out[k]


def light(s, **tags):
    """After your s.maps and s.relight are made, and the clips of the cast: in a figure's window a map says how light falls on HER, not on what
    is behind her. A map that is a mask (only 0 and 1: glass, sky) is nothing to her; any other goes in quarters, so that a colour that moves
    a pixel stays itself. tags: a map's name = the one value it has for the cast (say fire=0.6)."""
    own, plain, dress = getattr(s, "lit_alone", []), s.relight, {}
    for k, v in s.maps.items():
        if k in tags:
            dress[k] = np.full(v.shape, tags[k], np.float32)
        else:
            mask = np.isin(np.unique(v[::7, ::7]), (0.0, 1.0)).all()
            dress[k] = np.zeros(v.shape, np.float32) if mask else (np.round(v * 4) / 4).astype(np.float32)

    def relight(mood, glow, rgb, win):
        if not any(win == w for w in own):
            return plain(mood, glow, rgb, win)
        was, s.maps = s.maps, dress
        try:
            return plain(mood, glow, rgb, win)
        finally:
            s.maps = was
    s.relight = relight


HOME_WIN = (100.0, 541.0, 246.0, 717.0)                                  # what she needs of the picture when at is (178, 707)


def window(at, z=1.0):
    """The rectangle she moves in, in units."""
    x0, y0, x1, y1 = HOME_WIN
    return (at[0] + (x0 - 178) * z, at[1] + (y0 - 707) * z, min(320.0, at[0] + (x1 - 178) * z), at[1] + (y1 - 707) * z)


def mrs_clip(s, at=(268.0, 702.0), z=1.0, work="long", acts=("rock", "blink", "smile"), hold="rock", colours=60, extra=None, lamps=None, amb=None):
    """What s.clip("mrs", ...) wants. acts: names in ACTS; "rock@green" is that act with other work on the needles
    ("short", "long", "done", "green"); extra: {name: [(pose, ms), ...]} of your own, poses by their names in MRS (with @ too).
    Pose 0 is upright, knitting. Only the poses that are used are made."""
    seqs = {a: ACTS[a.split("@")[0]] for a in acts}
    seqs = {a: [(p + a[a.index("@"):], ms) for p, ms in q] if "@" in a else q for a, q in seqs.items()}
    seqs.update(extra or {})
    names = ["knit"]
    for q in seqs.values():
        for p, _ in q:
            if p not in names:
                names.append(p)
    poses = []
    for p in names:
        b, _, w_ = p.partition("@")
        poses.append({"work": w_ or work, **MRS[b]} if "work" not in MRS[b] or not w_ else {**MRS[b], "work": w_})
    w = s.win(*window(at, z))
    fn = flat(s, w, lambda X, Y, p: mrs_claus(X, Y, p, at, z, lamps, amb), poses, colours + 30 * any("duo" in p for p in poses), at, z)
    s.lit_alone = getattr(s, "lit_alone", []) + [w]
    return dict(win=w, fn=fn, poses=len(poses), seqs={k: [(names.index(p), ms) for p, ms in q] for k, q in seqs.items()}, hold=hold, dither=0)


# ================================================================================ Santa Claus ==
def suit(X, Y, d=None):
    return np.zeros(X.shape + (3,), np.float32) + C("#b8262a")


def coat(x0, x1):
    """His red from brick (at x0, his front) to wine (at x1, his back)."""
    def f(X, Y, d=None):
        k = smooth(x0, x1, X)
        return lerp(lerp(C("#c4382a"), C("#ac2026"), smooth(0.0, 0.5, k)), C("#7a1428"), smooth(0.45, 1.0, k))
    return f


MITT, BOOT, WOOL = "#2f7a44", "#2a2226", np.array([0.95, 0.97, 1.06], np.float32)
FUR_LINE = "#5a4652"


def fur(g, pts, rs, **k):
    """A roll of white fur."""
    g.limb(pts, rs, WOOL, r=max(rs), line=FUR_LINE, ol=0.55, bump=lambda X, Y, d: 0.8 * noise(X, Y, 2.0, 5) + 0.4 * noise(X, Y, 1.1, 9), **k)


def lock(g, pts, r0, r1=0.5, col=None, ol=0.4):
    """One lock of beard or hair: thick at the root, thin and curled at its end, a few hairs drawn along it."""
    q = curve(pts, 5)
    n = len(q)
    rs = [r0 * math.sin(math.pi * min(1, 0.30 + 0.72 * i / (n - 1))) + r1 for i in range(n)]
    g.limb(q, rs, WOOL if col is None else col, r=r0, ol=ol, line="#8a7c98", bump=lambda X, Y, d: 0.35 * np.sin(d * 3.2))


def santa_face(g, H, e, z=1.2):
    """His head, three-quarters to the left; H(x, y) has (0, 0) where hers has it. e: eyes "us", "down", "shut", "happy", "wink", "you" (at her, below him), "up", "far", "wide";
    mouth "smile", "open", "o", "kiss", "soft", "strain"; brow; flop (the hat's tip); hat; breath."""
    B = lambda pts, *a, **k: g.blob([H(*p) for p in pts], *a, **k)  # noqa: E731
    Lk = lambda pts, r0, r1=0.5, **k: lock(g, [H(*p) for p in pts], r0 * z, r1 * z, **k)  # noqa: E731
    ey_, mo, up = e.get("eyes", "us"), e.get("mouth", "smile"), e.get("brow", 0.0)
    fl = e.get("flop", 0.0)
    # the hat's tip hangs behind
    if e.get("hat", True):
        B([(4, -22), (12, -24), (19 + fl, -19), (23 + fl, -11), (24 + fl, -3 + 0.4 * fl), (19.5 + fl, -3 + 0.4 * fl), (17, -10), (11, -14)], suit, r=5, bump=lambda X, Y, d: 0.8 * np.sin((X + Y) * 0.5))
    # hair behind the ear
    for pts, r in (([(10, -8), (15, -2), (16, 5), (13, 9)], 2.9), ([(9, -4), (13, 4), (13.5, 11), (10, 15)], 2.9), ([(8, 0), (10, 8), (9, 16), (5, 19)], 2.9)):
        Lk(pts, r)
    # the beard: its long locks first, the outer ones, then the inner over them
    ch = 0.7 if mo in ("open", "chew") else 0.0
    B([(8, -3), (11, 8), (9, 19), (3, 28 + ch), (-4, 31 + ch), (-11, 27 + ch), (-15, 18), (-15.5, 9), (-10, 7), (0, 8), (5, 2)], WOOL, r=8 * z, line="#8a7c98", ol=0.5)
    for pts, r in (([(8, 4), (11.5, 12), (10.5, 20), (6.0, 24)], 2.6), ([(6, 10), (8.5, 19), (6.5, 27), (1.5, 30 + ch)], 2.8), ([(-13, 12), (-16.5, 18), (-15.5, 25), (-11, 28)], 2.4),
                   ([(2, 12), (4, 21), (1.5, 30), (-4, 34 + ch)], 2.9), ([(-10, 14), (-12, 22), (-9.5, 30), (-4, 32 + ch)], 2.8), ([(-3, 14), (-3, 23), (-6.5, 31), (-10, 32.5 + ch)], 2.8),
                   ([(5, 5), (7, 12), (4, 19), (0, 21)], 2.4), ([(-7, 13), (-8.5, 19), (-5.5, 25), (-1, 26)], 2.4), ([(0, 11), (1.5, 17), (-1.5, 22), (-5, 23)], 2.3)):
        Lk(pts, r)
    # face
    red_ = lambda X, Y, c, r: np.clip(1.3 - np.hypot(X - H(*c)[0], Y - H(*c)[1]) / (r * z), 0, 1)  # noqa: E731
    skin = lambda X, Y, d: lerp(lerp(C("#ffcfb0"), C("#e89a72"), 0.30 * smooth(-3, 0, d)), C("#ee5e50"), np.clip(0.80 * red_(X, Y, (-3.0, 4.2), 4.6) + 0.7 * red_(X, Y, (-14.6, 4.0), 2.8), 0, 0.9))  # noqa: E731
    B([(-12.6, -9), (-14.2, -3), (-15.6, 2), (-15.0, 7), (-9, 10), (-1, 9.4), (5.4, 5), (7, -3), (5, -10), (-4, -12)], skin, r=9 * z, line="#6a2a20", flat=0.2)
    # whiskers before the ear, over the cheek's edge
    for pts, r in (([(7, -9), (8.4, -2), (6.6, 4), (2.4, 7.5)], 2.0), ([(9, -7), (11, 1), (9.4, 8), (5.0, 11)], 2.3)):
        Lk(pts, r)
    # mouth: under the moustache
    if mo in ("smile", "open", "o", "kiss", "strain"):
        w_, h_ = dict(smile=(3.4, 1.7), open=(4.2, 3.4), o=(1.8, 2.2), kiss=(1.5, 1.4), strain=(3.0, 1.1))[mo]
        cx, cy = (-9.2, 11.4) if mo != "kiss" else (-11.4, 11.0)
        B([(cx - w_, cy - 1.0), (cx, cy - 0.5), (cx + w_, cy - 1.0), (cx + w_ * 0.7, cy + h_ * 0.7), (cx, cy + h_), (cx - w_ * 0.7, cy + h_ * 0.7)], "#7a1a1c" if mo not in ("kiss",) else "#c8443c", r=1, ol=0.45, line="#6a2a30")
        if mo == "open":
            g.stroke([H(cx - 1.6, cy + 2.0), H(cx + 1.6, cy + 2.0)], 0.8 * z, "#e07060")
        if mo == "strain":
            g.stroke([H(cx - 2.2, cy + 0.1), H(cx + 2.2, cy + 0.1)], 0.45 * z, "#fff4ea")
    # moustache: two long tufts from under the nose, their ends curled up
    lift = {"smile": -0.9, "open": -1.2, "strain": -0.4, "kiss": 0.4, "o": 0.4}.get(mo, 0.0)
    for pts, r in (([(-10.4, 6.4), (-14.0, 8.4), (-18.2, 7.0 + lift), (-19.6, 3.8 + lift), (-17.8, 2.6 + lift)], 1.9), ([(-10.0, 6.4), (-5.6, 9.2), (0.0, 8.8 + lift), (4.0, 5.2 + lift), (3.0, 2.4 + lift), (0.8, 3.4 + lift)], 2.3)):
        Lk(pts, r, 0.55, ol=0.5)
    # nose
    g.ell(H(-11.6, 3.4), 3.7 * z, 3.2 * z, "#f0846a", r=3.4 * z, ol=0.35, line="#a04838", sp=0.25)
    g.stroke([H(-10.4, 5.8), H(-8.6, 5.2), H(-8.0, 3.6)], 0.32 * z, "#a8483a")
    # eyes
    for x, w_, near in ((-13.0, 1.5, 0), (-4.4, 2.0, 1)):
        ey = -2.6
        shut = ey_ in ("shut", "happy", "down") or (ey_ == "wink" and near)
        if shut:
            s_ = -1.0 if ey_ in ("happy", "wink") else 1.0
            y1 = ey + dict(down=1.2, shut=0.8, happy=-0.2, wink=-0.2)[ey_]
            g.stroke([H(x - w_, y1 - 0.9 * s_), H(x - w_ * 0.4, y1 + 0.2 * s_), H(x + w_ * 0.5, y1 + 0.2 * s_), H(x + w_, y1 - 0.8 * s_)], 0.72 * z / 1.27, "#2c1014")
            continue
        gx, gy = dict(us=(0.6, 0.1), wink=(0.6, 0.1), you=(-0.75, 0.75), up=(-0.4, -0.9), far=(-0.8, 0.0), wide=(-0.2, 0.0))[ey_]
        c = H(x, ey)
        g.ell(c, (w_ + 0.3) * z * 0.95, 2.35 * z, "#fffaf0", ol=0.4, line="#4a2420", r=0.5, em=np.array([0.20, 0.18, 0.17]))
        c = H(x + gx, ey + gy)
        g.ell(c, 1.2 * z, 1.55 * z, "#2a4c78", ol=0, r=0.5)
        g.ell(c, 0.62 * z, 0.85 * z, "#0c1420", ol=0, r=0.5)
        sl = g.sl(c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2)
        g.em[sl] += aa(circle(g.X[sl], g.Y[sl], (c[0] - 0.55, c[1] - 0.7), 0.6))[..., None] * 0.85
        g.stroke([H(x - w_ - 0.3, ey - 1.2), H(x, ey - 2.5), H(x + w_ + 0.4, ey - 1.4)], 0.40 * z, "#4a1c1c")
    # spectacles: round and gold, half way down his nose
    sy = -0.6 + 1.6 * e.get("spec", 0.5)
    for x, a_ in ((-14.0, 2.7), (-4.8, 4.0)):
        c = H(x, sy)
        sl = g.sl(c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6)
        d = ellipse(g.X[sl], g.Y[sl], c, a_ * z, 4.0 * z)
        if near_shut(ey_):
            g.em[sl] += (aa(np.abs(g.X[sl] - c[0] + 0.9 * (g.Y[sl] - c[1]) + 1.6) - 0.5) * aa(d + 0.9) * (g.Y[sl] < c[1] + 0.6) * 0.30)[..., None] * (x > -6)
        g.tint(sl, aa(np.abs(d) - 0.55), "#6a3c10")
        g.em[sl] += (aa(np.abs(d) - 0.45) * np.clip(0.16 - (g.X[sl] - c[0]) * 0.05 - (g.Y[sl] - c[1]) * 0.06, 0, 1) * 0.8)[..., None] * np.array([1.0, 0.75, 0.3])
    g.stroke([H(-11.4, sy - 0.8), H(-10.2, sy - 1.5), H(-8.8, sy - 0.9)], 0.5 * z / 1.27, "#7a4614")
    g.stroke([H(-0.8, sy - 0.7), H(6.0, sy - 2.2)], 0.5 * z / 1.27, "#6a3c10")
    # brows: bushy
    for x, k in ((-13.6, 0.8), (-4.8, 1.0)):
        y = -7.0 - 1.7 * up
        Lk([(x + 3.4 * k, y + 1.6), (x + 1.0 * k, y - 0.4), (x - 2.2 * k, y + 0.2), (x - 4.0 * k, y + 1.8)], 1.25 * k, 0.45, ol=0.35)
    if not e.get("hat", True):                                          # bald on top, a few hairs, and rather proud of it
        B([(-12.6, -9), (-13.0, -15), (-8, -21), (0, -22.6), (7, -19), (9.4, -12), (8, -7), (2, -9), (-6, -10.4)], skin, r=8 * z, line="#6a2a20", sp=0.2)
        for pts in ([(6, -20), (10, -14), (12, -7), (11, -2)], [(9, -16), (14, -10), (15, -3), (13, 1)]):
            Lk(pts, 2.6)
        return
    B([(-14.4, -11), (-13.0, -18), (-7, -24.5), (1, -27), (9, -25), (13.4, -18), (12.6, -11), (0, -13.4)], suit, r=7 * z, bump=lambda X, Y, d: 0.9 * np.sin((X * 0.8 + Y) * 0.45))
    fur(g, [H(-15.4, -10.2), H(-8, -12.2), H(0, -13.0), H(7, -12.2), H(13.4, -9.6)], [3.0 * z] * 5)
    c = H(22.4 + fl, -0.6 + 0.4 * fl)
    g.ell(c, 3.7 * z, 3.7 * z, WOOL, line=FUR_LINE, ol=0.55, bump=lambda X, Y, d: 0.7 * noise(X, Y, 1.9, 2))


def near_shut(ey_):
    return ey_ in ("shut", "happy", "down")


# the light he stands in, in his own numbers (he looks to the left there): the fire before him, the room's glow, a cold edge behind
SFIRE = [((-70, -40, 46), WARM * 1.55, 130.0, 0.22), ((0.62, -0.62, -0.42), MOON * 0.7, None, 0.0), ((-0.1, -0.5, 0.85), np.array([0.34, 0.24, 0.20]), None, 0.3)]


def mitten(g, c, turn=0.0, how="fist", z=1.0):
    """A green woollen mitten, fingers to the left when turn is 0: "fist", "flat", "open" (a wave), "point"."""
    q = math.radians(turn)
    H = lambda x, y: (c[0] + z * (x * math.cos(q) - y * math.sin(q)), c[1] + z * (x * math.sin(q) + y * math.cos(q)))  # noqa: E731
    knit = lambda X, Y, d: 0.40 * np.sin((X * math.cos(q) + Y * math.sin(q)) * 2.4)  # noqa: E731
    k = dict(line="#10301e", ol=0.7, r=4 * z)
    if how == "point":
        g.limb([H(-2, -3), H(-7, -4.6), H(-12.4, -4.4)], [2.7 * z, 2.5 * z, 2.1 * z], MITT, line="#10301e", ol=0.7, r=2.4 * z)
        g.blob([H(-5.4, -3.4), H(0, -5.4), H(5.4, -4.0), H(6.0, 2.0), H(2.0, 5.4), H(-4.0, 5.0), H(-6.6, 1.0)], MITT, bump=knit, **k)
    elif how == "open":
        g.blob([H(-13.0, -3.0), H(-11.0, -5.6), H(-4, -6.0), H(4.6, -4.6), H(5.6, 1.0), H(4.0, 5.0), H(-4, 5.6), H(-11.4, 4.0), H(-13.6, 0.6)], MITT, bump=knit, **k)
        g.limb([H(1.0, -3.6), H(-3.0, -10.6)], [2.8 * z, 2.3 * z], MITT, line="#10301e", ol=0.7)
        return
    else:
        ln = -8.4 if how == "fist" else -11.4
        g.blob([H(ln, -2.6), H(-5.6, -5.4), H(0.6, -5.8), H(5.6, -4.0), H(6.0, 2.0), H(2.0, 5.2), H(-5.0, 5.0), H(ln + 0.4, 2.8)], MITT, bump=knit, **k)
    g.limb([H(2.4, -3.0), H(-2.6, -4.6), H(-5.6, -2.8)], [2.5 * z, 2.4 * z, 1.9 * z], "#3a8a50", line="#10301e", ol=0.5)


def boot(g, a, b, toe, z=1.0, worn=True):
    """A black boot: from its top a down to the heel b; toe: which way the foot goes (a unit vector) - with fur at the top."""
    a, b, u = np.array(a, float), np.array(b, float), np.array(toe, float)
    v = (b - a) / (np.linalg.norm(b - a) + 1e-6)
    P = lambda s_, h: tuple(b + u * s_ * z - v * h * z)  # noqa: E731
    g.limb([tuple(a), tuple(b - v * 5 * z)], [7.6 * z, 6.8 * z], BOOT, r=6 * z, sp=0.35)
    g.blob([P(-6.6, 7.0), P(-6.8, 0.2), P(4, 0.0), P(13, 0.2), P(14.6, 3.4), P(12.6, 7.4), P(6.6, 9.8), P(3, 14)], BOOT, r=5 * z, sp=0.55, ol=0.8)
    g.limb([P(-6.4, 0.6), P(13.6, 0.6)], [1.2 * z, 1.2 * z], "#120c10", ol=0.4)
    g.stroke([P(4.6, 10.6), P(8.4, 9.2)], 0.4, "#5c5260", 0.8)
    n = np.array([-v[1], v[0]])
    fur(g, [tuple(a - n * 6.4 * z), tuple(a + n * 6.4 * z)], [3.9 * z, 3.9 * z])


def sock(g, a, b, toe, z=1.0, wig=0.0):
    """A thick woollen sock on a foot that stands on its heel by the fire: grey, with red heel and toe; wig: the toes are curled (-1..1). The great toe looks out."""
    a, b, u = np.array(a, float), np.array(b, float), np.array(toe, float)
    v = (b - a) / (np.linalg.norm(b - a) + 1e-6)
    wool = lambda X, Y, d: C("#d8d0c4") * (1 + 0.08 * np.sin((X * v[0] + Y * v[1]) * 2.6))[..., None]  # noqa: E731
    g.limb([tuple(a), tuple(b)], [6.8 * z, 5.6 * z], wool, r=6 * z, line="#4c3c44")
    for h in (5.0, 8.6):
        q = a + v * h * z
        n = np.array([-v[1], v[0]])
        g.stroke([tuple(q - n * 5.6 * z), tuple(q + v * 1.0 + 0 * n), tuple(q + n * 5.6 * z)], 1.0 * z, "#2c6a4a")
    w = np.array([-u[1], u[0]])
    P = lambda s_, h: tuple(b + u * s_ * z + w * h * z)  # noqa: E731
    k = 2.6 * wig
    g.ell(P(-1.6, 0.6), 5.8 * z, 5.6 * z, "#b8322e", r=5 * z, line="#4c1c20")
    g.blob([P(-3.4, -5.0), P(6, -5.4), P(12, -4.6 + k * 0.4), P(16.4, -3.0 + k), P(17.0, 1.0 + k), P(13, 4.0 + k * 0.4), P(5, 5.2), P(-3.0, 5.0)], wool, r=5 * z, line="#4c3c44")
    g.blob([P(11.4, -4.7 + k * 0.4), P(15.6, -3.8 + k), P(17.8, -0.6 + k), P(16.4, 2.6 + k), P(12.2, 4.0 + k * 0.4), P(13.0, 0)], "#b8322e", r=4 * z, line="#4c1c20", ol=0.3)
    g.ell(P(17.0, -1.4 + k), 2.3 * z, 2.1 * z, "#ffc8a8", ol=0.55, line="#7a3424", r=2)


def stool3(g, x, y, ht, w=17.0):
    """A low three-legged stool; (x, y) the floor under its middle."""
    for a_, b_ in ((-w * 0.6, -w * 0.78), (w * 0.6, w * 0.80), (0, 2)):
        g.limb([(x + a_, y - ht + 2), (x + b_, y + (2 if a_ == 0 else -1))], [2.8, 2.2], CHERRY[2])
    g.ell((x, y - ht + 1.6), w, 5.0, CHERRY[1], r=3)
    g.ell((x, y - ht), w, 4.6, CHERRY[3], r=1.5, tilt=(0, -0.7), ol=0.5)


# joints of a pose, in units from the place between his feet; he looks to the left; near = the side toward us
SPOSE = dict(
    stand=dict(hip=(0, -36), lean=0, head=(-3, -121), far=((-33, -72), (-30, -52)), near=((36, -70), (27, -50))),
    hands=dict(hip=(0, -36), lean=0, head=(-3, -121), far=((-34, -76), (-20, -62)), near=((36, -70), (6, -60))),        # folded on his belly
    bend=dict(hip=(6, -37), lean=-27, head=(-5, -120), nod=16, far=((-30, -70), (-14, -50)), near=((30, -70), (16, -48))),
    nose=dict(hip=(0, -36), lean=0, head=(-3, -121), far=((-33, -72), (-30, -52)), near=((36, -76), (-1.0, -105)), how="point", turn=48),
    sit=dict(hip=(16, -27), lean=0, head=(-3, -121), far=((-32, -74), (-26, -52)), near=((30, -66), (4, -52)), seat=True, legs="out"),
    # out of doors
    pat=dict(hip=(0, -36), lean=-3, head=(-3, -121), far=((-40, -78), (-62, -70)), near=((36, -70), (27, -50)), farhow="flat"),
    wave=dict(hip=(0, -36), lean=0, head=(-3, -121), far=((-33, -72), (-30, -52)), near=((46, -88), (47, -118)), how="open", turn=92),
    list=dict(hip=(0, -36), lean=0, head=(-3, -121), nod=-6, far=((-38, -72), (-46, -78)), near=((34, -62), (-10, -72)), paper=True),
    climb=dict(hip=(2, -40), lean=-9, head=(-3, -121), far=((-38, -82), (-56, -78)), near=((34, -66), (12, -48)), legs="climb"),
    # from the waist up, in the sleigh: at is the middle of his belt, where he sits
    reins=dict(hip=(0, 8), lean=-4, head=(-3, -121), far=((-34, -70), (-50, -66)), near=((30, -62), (-26, -60)), bust=True),
    hail=dict(hip=(0, 8), lean=-4, head=(-3, -121), far=((-40, -98), (-46, -126)), near=((30, -62), (-26, -60)), bust=True, farhow="open", farturn=84),
    give=dict(hip=(0, 8), lean=-12, head=(-3, -121), nod=-4, far=((-34, -70), (-50, -66)), near=((14, -58), (-44, -46)), bust=True, how="flat"),
    hush=dict(hip=(0, 8), lean=-26, head=(-3, -121), nod=8, far=((-42, -66), (-62, -40)), near=((30, -80), (-20, -97)), bust=True, how="point", turn=78),
    pull=dict(hip=(16, -27), lean=0, head=(-3, -121), far=((-38, -76), (-53, -58)), near=((10, -60), (-35, -52)), seat=True, legs="pull"))


def santa_claus(X, Y, pose=None, at=(100.0, 702.0), z=1.0, flip=False, lamps=None, amb=None):
    """Santa. at: the floor between his feet. flip: he looks to the right. pose: a dict (see SANTA): body (a name in SPOSE), face, scarf (0 none, 1 wound round),
    wig (his toes), boots (how many are on: sitting only), hat."""
    p = pose or {}
    if p.get("gone"):
        return np.zeros(X.shape + (3,), np.float32), np.zeros(X.shape, np.float32)
    x_, y_ = (X - at[0]) / z, (Y - at[1]) / z
    if flip:
        x_ = -x_[:, ::-1]
    g = G(x_, y_)
    g.fat = max(1.0, min(1.55, 0.86 / z))
    b = dict(SPOSE[p.get("body", "stand")])
    b.update(p.get("joints", {}))
    hx, hy = b["hip"]
    q = math.radians(b["lean"])

    def U(x, y):
        """A place on his upper half, given as he stands upright with his hips at (0, -36)."""
        x, y = x, y + 36
        return hx + x * math.cos(q) - y * math.sin(q), hy + x * math.sin(q) + y * math.cos(q)
    seat, bust, red = b.get("seat"), b.get("bust"), coat(-30, 34)
    nb = p.get("boots", 2)
    # ---- the far leg, the stool
    if seat:
        stool3(g, hx + 2, -2, 25)
        if p.get("pair", 0):
            for i in range(p["pair"]):
                boot(g, (hx + 34 + 11 * i, -24 + 2 * i), (hx + 32 + 11 * i, 0 + 2 * i), (-1, 0.06), 0.9)
        kn, an = (-22, -33), (-44, -13)
        ma = ((kn[0] + an[0]) / 2 - 5, (kn[1] + an[1]) / 2 - 6)
        f_ = (an[0] - 7, an[1] - 5)
        if nb >= 1:
            boot(g, (ma[0] - 1, ma[1] + 1), (f_[0] + 1, f_[1] + 4), (-0.42, -0.91), 0.92)
        else:
            sock(g, ma, f_, (-0.34, -0.94), 0.95, -p.get("wig", 0.0))
        g.limb([(hx - 6, hy - 6), (kn[0] - 4, kn[1] - 5), ma], [11, 9.5, 8.8], lambda X, Y, d: red(X, Y) * 0.8)
        if nb >= 1:
            fur(g, [(ma[0] - 7, ma[1] - 5), (ma[0] + 3, ma[1] + 8)], [3.4, 3.4])
    elif not bust:
        for x0, x1 in ((-10, -14),):
            g.limb([(hx * 0.5 + x0, -40), (x1, -20)], [12, 9], lambda X, Y, d: red(X, Y) * 0.8)
            boot(g, (x1, -19), (x1 - 1, -1), (-1, 0.02), 1.0)
    # ---- the far arm, behind his body
    fe, fh = U(*b["far"][0]) if not b.get("free") else b["far"][0], U(*b["far"][1]) if not b.get("free") else b["far"][1]

    def arm(sh, el, ha, tone=1.0, r=(11, 9.6, 7.2), how="fist", turn=None, mt=1.0):
        el, ha = np.array(el), np.array(ha)
        v = (ha - el) / (np.linalg.norm(ha - el) + 1e-6)
        sleeve(g, [sh, tuple(el), tuple(ha - v * 7)], list(r), lambda X, Y, d: red(X, Y) * tone, 1.1)
        n = np.array([-v[1], v[0]])
        fur(g, [tuple(ha - v * 7 - n * 5.0), tuple(ha - v * 7 + n * 5.0)], [4.0, 4.0])
        mitten(g, tuple(ha), math.degrees(math.atan2(-v[1], -v[0])) if turn is None else turn, how, mt)
    if b.get("farback", not seat):
        arm(U(-17, -88), fe, fh, 0.82, how=b.get("farhow", "fist"), turn=b.get("farturn"))
    # ---- the near leg
    if not seat and not bust and b.get("legs") != "climb":
        g.limb([(hx * 0.5 + 10, -40), (12, -20)], [13, 9.6], red)
        boot(g, (12, -19), (12, 0), (-1, 0.02), 1.08)
    # ---- the coat: belly, belt, fur
    body = [U(*k) for k in ((-17, -97), (0, -101), (19, -97), (29, -83), (32, -62), (31, -44), (28, -29), (0, -24), (-27, -29), (-35, -43), (-37, -60), (-30, -81))]
    g.blob(body, lambda X, Y, d: red(X, Y) * (1 - 0.20 * np.clip(np.sin(X * 0.32 + Y * 0.20), 0, 1) * smooth(-2, -8, d))[..., None], r=22, bump=lambda X, Y, d: 0.7 * np.sin(X * 0.30 + Y * 0.18))
    fur(g, curve([U(-31, -29), U(-14, -23.6), U(6, -23), U(29, -29)], 4), [4.6] * 13)
    fur(g, curve([U(-11, -92), U(-19, -70), U(-20.5, -48)] + ([] if seat else [U(-16, -28)]), 4), [3.6] * 13)
    belt = curve(([] if seat else [U(-36.6, -52), U(-22, -45.6)]) + [U(2, -44), U(20, -46), U(32, -51)], 4)
    g.limb(belt, [4.9] * len(belt), "#2a2024", r=4.5, sp=0.35)
    c = U(-19.6, -45.6) if not seat else (900, 900)                     # (his lap hides the buckle)
    sl = g.sl(c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9)
    u, w = (g.X[sl] - c[0]) * math.cos(q + 0.18) + (g.Y[sl] - c[1]) * math.sin(q + 0.18), -(g.X[sl] - c[0]) * math.sin(q + 0.18) + (g.Y[sl] - c[1]) * math.cos(q + 0.18)
    if u.size:
        g.put(sl, box(u, w, -6.2, -6.4, 6.2, 6.4, 1.5), C("#e8b03a"), r=2.4, sp=0.9, ol=0.8)
        g.put(sl, box(u, w, -3.2, -3.4, 3.2, 3.4, 0.6), C("#2a2024"), r=1, ol=0.4, line="#6a3c10")
    # ---- the near leg of one who sits lies over the coat's skirt
    if seat:
        pull = b["legs"] == "pull"
        kn, an = ((-18, -58), (-40, -37)) if pull else ((-22, -33), (-44, -13))
        ma = ((kn[0] + an[0]) / 2, (kn[1] + an[1]) / 2)
        if pull:                                                       # the boot is on its way: k from half off (0) to on (1)
            k = p.get("on", 0.0)
            boot(g, (ma[0] - 7 + 6 * k, ma[1] + 8 - 7 * k), (an[0] - 9 + 7 * k, an[1] + 12 - 8 * k), (-0.72, -0.69), 1.05)
        elif nb >= 2:
            boot(g, ma, (an[0], an[1] + 4), (-0.42, -0.91), 1.0)
        else:
            sock(g, (ma[0], ma[1] + 1), an, (-0.30, -0.95), 1.04, p.get("wig", 0.0))
        g.limb([(hx + 8, hy - 6), kn, ma], [13, 11.4, 10.0], red, bump=lambda X, Y, d: 0.8 * np.sin(X * 0.4 + Y * 0.3))
        if nb >= 2 and not pull:
            fur(g, [(ma[0] - 5, ma[1] - 7), (ma[0] + 6, ma[1] + 8)], [3.8, 3.8])
    if b.get("legs") == "climb":
        boot(g, (-32, -45), (-37, -27), (-1, -0.05), 1.06)
        g.limb([(hx + 8, hy + 2), (-22, -58), (-31, -46)], [13, 11, 9.6], red, bump=lambda X, Y, d: 0.8 * np.sin(X * 0.4 + Y * 0.3))
    if not b.get("farback", not seat):
        arm(U(-17, -88), fe, fh, 0.92, how=b.get("farhow", "fist"))
    # ---- the scarf, under his beard
    if p.get("scarf") in ("fly0", "fly1", "fly2"):                     # the wind has it: two ends, long, behind him
        k = int(p["scarf"][-1]) * TAU / 3
        x0, y0 = U(20, -88)
        for ln, dy, st in ((58, 7, 1), (92, -2, 0)):
            pts = [(x0 + ln * i / 7.0, y0 + dy - 0.16 * ln * i / 7.0 + (0.5 + 1.05 * i) * math.sin(k - i * 1.05 + dy * 0.3)) for i in range(8)]
            scarf(g, pts, 6.6, start=3 * st, first=st)
        scarf(g, [U(-26, -90), U(-14, -82), U(4, -80), U(20, -85), U(26, -95)], 7.2, tassels=False)
    elif p.get("scarf"):
        scarf(g, [U(7, -88), U(10, -72), U(9, -56), U(12, -38)], 7.4, start=3)
        scarf(g, [U(-26, -90), U(-14, -82), U(4, -80), U(20, -85), U(26, -95)], 7.2, tassels=False)
    hz = 1.2
    hq = q + math.radians(b.get("nod", 0.0) + p.get("tilt", 0.0))
    hc = U(*b["head"])

    def H(x, y):
        x, y = x * hz, y * hz
        return hc[0] + x * math.cos(hq) - y * math.sin(hq), hc[1] + p.get("dy", 0.0) + x * math.sin(hq) + y * math.cos(hq)
    g.dark([H(-15, 12), H(-12, 34), H(2, 36), H(12, 22), H(10, 4)], 0.42, 8, (2, 4))
    santa_face(g, H, {**dict(eyes="us", mouth="smile"), **p.get("face", {})}, hz)
    ne, nh = U(*b["near"][0]), U(*b["near"][1])
    if p.get("reins"):
        for h_, e_ in ((fh, (-96, 2)), (nh, (-96, 8))):
            v_ = (h_[0] - 4, h_[1] + 1)
            g.limb(curve([v_, ((v_[0] + hx + e_[0]) / 2, (v_[1] + hy + e_[1] - 52) / 2 + 5), (hx + e_[0], hy + e_[1] - 52)], 5), [0.9] * 11, "#5a3420", ol=0.4)
    if p.get("sack"):                                                  # it goes down on a string; sack: how far
        x_1, y_1 = fh[0] - 5, fh[1] + 2
        dn = 16 + 46 * p["sack"]
        g.limb([(x_1, y_1), (x_1 - 1, y_1 + dn)], [0.7, 0.7], "#c8a070", ol=0.4)
        g.blob([(x_1 - 3, y_1 + dn), (x_1 + 2, y_1 + dn), (x_1 + 9, y_1 + dn + 9), (x_1 + 8, y_1 + dn + 19), (x_1 - 1, y_1 + dn + 21), (x_1 - 10, y_1 + dn + 18), (x_1 - 10, y_1 + dn + 9)], "#a87c50", r=6, bump=lambda X, Y, d: 1.0 * np.sin(X * 0.9))
        g.limb([(x_1 - 4.4, y_1 + dn + 1.4), (x_1 + 3, y_1 + dn + 1.4)], [1.9, 1.9], "#c8242a", ol=0.5)
    if b.get("paper"):                                                 # the list: long, and it curls
        a_, c_ = (fh[0] + 1, fh[1] - 5), (nh[0] - 3, nh[1] - 5)
        ink = lambda X, Y, d: np.where(((np.mod(Y - a_[1], 5.2) < 1.8) & (d < -3.4) & (noise(X, np.floor((Y - a_[1]) / 5.2) * 9, 4, 3) > 0.34))[..., None], C("#8a6a5a"), C("#f4e8cc"))  # noqa: E731
        g.blob([a_, c_, (c_[0] - 1, -22), (a_[0] + 1, -22)], ink, smooth_=False, r=1.5, line="#5a4030", bump=lambda X, Y, d: 0.5 * np.sin(Y * 0.16))
        g.limb([(a_[0] - 1, -20), (c_[0] + 1, -20)], [4.2, 4.2], "#e8d8b4", r=4, line="#5a4030")
        g.limb([(a_[0] - 1.5, a_[1]), (c_[0] + 1.5, c_[1])], [2.2, 2.2], "#e8d8b4", r=2, line="#5a4030")
        mitten(g, (fh[0] + 2, fh[1]), 200, "fist", 0.9)
    arm(U(22, -87), ne, nh, 1.0, (12, 10.4, 7.6), b.get("how", "fist"), b.get("turn"), 1.06)
    if p.get("parcel"):
        q_x, q_y = nh[0] - 12, nh[1] - 9
        g.blob([(q_x - 11, q_y - 9), (q_x + 11, q_y - 9), (q_x + 11, q_y + 10), (q_x - 11, q_y + 10)], "#2c5cb0", smooth_=False, r=2)
        g.blob([(q_x - 2.2, q_y - 9), (q_x + 2.2, q_y - 9), (q_x + 2.2, q_y + 10), (q_x - 2.2, q_y + 10)], "#f0c04c", smooth_=False, r=1, ol=0.3, sp=0.3)
        g.blob([(q_x - 12.4, q_y - 13), (q_x + 12.4, q_y - 13), (q_x + 12.4, q_y - 8), (q_x - 12.4, q_y - 8)], "#3a70cc", smooth_=False, r=1.6)
        for sg in (-1, 1):
            g.ell((q_x + sg * 4.6, q_y - 16), 4.8, 3.0, "#f0c04c", turn=-24 * sg, r=2, sp=0.3)
        g.ell((q_x, q_y - 14.4), 2.0, 2.0, "#f0c04c", r=2, sp=0.4)
        mitten(g, (nh[0] - 2, nh[1] + 2), math.degrees(math.atan2(ne[1] - nh[1], ne[0] - nh[0])), "fist", 0.95)
    if p.get("only") == "near":
        pass
    rgb, a = g.lit(SFIRE if lamps is None else lamps, AMB if amb is None else amb, 12)
    return (rgb[:, ::-1], a[:, ::-1]) if flip else (rgb, a)


# he stands with the fire at his back: a hot rim, and the room's own light in front
SBACK = [((74, -52, -8), WARM * 1.5, 90.0, 0.10), ((-0.35, -0.5, 0.8), np.array([1.02, 0.78, 0.60]), None, 0.30), ((-0.8, -0.5, -0.1), np.array([0.35, 0.2, 0.12]), None, 0.0)]


HIS_Z = 0.92                                                             # his size in the room (she is 1)
SANTA = dict(
    sock=dict(body="sit", dx=-62.0, boots=0, face=dict(eyes="far", mouth="smile")), sockshut=dict(body="sit", dx=-62.0, boots=0, face=dict(eyes="shut", mouth="smile")), sockhappy=dict(body="sit", dx=-62.0, boots=0, face=dict(eyes="happy", mouth="open", brow=0.6)),
    socksher=dict(body="sit", dx=-62.0, boots=0, face=dict(eyes="us", mouth="smile", brow=0.4)), wiggle=dict(body="sit", dx=-62.0, boots=0, wig=1.0, face=dict(eyes="far", mouth="smile")), wiggle2=dict(body="sit", dx=-62.0, boots=0, wig=-0.7, face=dict(eyes="far", mouth="smile")),
    pull=dict(body="pull", dx=-62.0, boots=1, on=0.0, face=dict(eyes="shut", mouth="strain", brow=-0.3)), pull2=dict(body="pull", dx=-62.0, boots=1, on=0.45, face=dict(eyes="shut", mouth="strain", brow=-0.5)), pulled=dict(body="pull", dx=-62.0, boots=1, on=1.0, face=dict(eyes="happy", mouth="open", brow=0.8)),
    booted=dict(body="sit", dx=-62.0, boots=2, face=dict(eyes="far", mouth="smile")),
    stand=dict(body="stand", dx=-22.0, face=dict(eyes="you", mouth="smile")), standblink=dict(body="stand", dx=-22.0, face=dict(eyes="shut", mouth="smile")), standlaugh=dict(body="stand", dx=-22.0, face=dict(eyes="happy", mouth="open", brow=0.5)),
    bend=dict(body="bend", face=dict(eyes="you", mouth="soft", brow=0.5)), bendscarf=dict(body="bend", scarf=1, face=dict(eyes="you", mouth="soft", brow=0.5)), bendsmile=dict(body="bend", scarf=1, face=dict(eyes="happy", mouth="smile", brow=0.5)),
    kiss=dict(body="bend", scarf=1, face=dict(eyes="shut", mouth="kiss", brow=0.4), joints=dict(head=(-19, -115), nod=20)),
    proud=dict(body="stand", dx=-22.0, scarf=1, face=dict(eyes="us", mouth="smile", brow=0.4)), proudlaugh=dict(body="stand", dx=-22.0, scarf=1, face=dict(eyes="happy", mouth="open", brow=0.5)), proudblink=dict(body="stand", dx=-22.0, scarf=1, face=dict(eyes="shut", mouth="smile")),
    nose=dict(body="nose", dx=-22.0, scarf=1, face=dict(eyes="us", mouth="smile", brow=0.5)), nosewink=dict(body="nose", dx=-22.0, scarf=1, face=dict(eyes="wink", mouth="smile", brow=0.5)),
    gone=dict(gone=1),
    # ---- out of doors. On the roof (he looks to the left; flip him for the sleigh's side), scarf round his neck
    roof=dict(body="stand", scarf=1, face=dict(eyes="us", mouth="smile", brow=0.3)), roofblink=dict(body="stand", scarf=1, face=dict(eyes="shut", mouth="smile", brow=0.3)), rooflaugh=dict(body="stand", scarf=1, face=dict(eyes="happy", mouth="open", brow=0.5)),
    pat=dict(body="pat", scarf=1, face=dict(eyes="you", mouth="smile", brow=0.4)), pat2=dict(body="pat", scarf=1, joints=dict(far=((-40, -76), (-61, -65))), face=dict(eyes="happy", mouth="smile", brow=0.4)),
    roofwave=dict(body="wave", scarf=1, face=dict(eyes="us", mouth="smile", brow=0.4)), roofwave2=dict(body="wave", scarf=1, joints=dict(near=((46, -88), (54, -116)), turn=112), face=dict(eyes="us", mouth="open", brow=0.4)),
    list=dict(body="list", scarf=1, face=dict(eyes="you", mouth="soft", brow=0.2)), climb=dict(body="climb", scarf=1, face=dict(eyes="you", mouth="o", brow=0.4)),
    # ---- in the sleigh, from the waist up; the scarf flies behind him, to the right
    fly0=dict(body="reins", scarf="fly0", reins=1, face=dict(eyes="far", mouth="smile", brow=0.3, flop=2.0)), fly1=dict(body="reins", scarf="fly1", reins=1, face=dict(eyes="far", mouth="smile", brow=0.3, flop=3.5)), fly2=dict(body="reins", scarf="fly2", reins=1, face=dict(eyes="far", mouth="smile", brow=0.3, flop=2.8)),
    aboard=dict(body="reins", scarf=1, reins=1, face=dict(eyes="us", mouth="smile", brow=0.3)), aboardlaugh=dict(body="reins", scarf=1, reins=1, face=dict(eyes="happy", mouth="open", brow=0.5)),
    flywink=dict(body="reins", scarf="fly1", reins=1, face=dict(eyes="wink", mouth="smile", brow=0.4, flop=3.5)), flylaugh=dict(body="reins", scarf="fly2", reins=1, face=dict(eyes="happy", mouth="open", brow=0.5, flop=2.8)),
    hail0=dict(body="hail", scarf="fly0", face=dict(eyes="us", mouth="smile", brow=0.4, flop=2.0)), hail1=dict(body="hail", scarf="fly1", joints=dict(far=((-40, -98), (-54, -123)), farturn=62), face=dict(eyes="us", mouth="open", brow=0.5, flop=3.5)),
    give=dict(body="give", scarf="fly0", parcel=1, face=dict(eyes="you", mouth="smile", brow=0.4, flop=2.0)), given=dict(body="give", scarf="fly1", face=dict(eyes="you", mouth="smile", brow=0.5, flop=3.0)),
    # ---- over the oak: he leans out, a tiny sack goes down on a string, a finger to his lips
    lower0=dict(body="hush", scarf=1, sack=0.15, face=dict(eyes="us", mouth="soft", brow=0.5)), lower1=dict(body="hush", scarf=1, sack=0.55, face=dict(eyes="you", mouth="soft", brow=0.4)), lower2=dict(body="hush", scarf=1, sack=1.0, face=dict(eyes="wink", mouth="soft", brow=0.5)),
    lowered=dict(body="hush", scarf=1, face=dict(eyes="us", mouth="soft", brow=0.5)))
NIGHT = [((-0.55, -0.75, 0.55), np.array([0.86, 0.90, 1.10]) * 0.92, None, 0.2), ((0.7, 0.2, 0.5), np.array([0.34, 0.28, 0.34]), None, 0.3)]
NIGHT_AMB = (0.24, 0.24, 0.34)


def outdoors(X, Y, pose, at, z, flip=False, lamps=None, amb=None):
    """Him by moonlight. pose: a name in SANTA or a dict."""
    return santa_claus(X, Y, SANTA[pose] if isinstance(pose, str) else pose, at, z, flip, NIGHT if lamps is None else lamps, NIGHT_AMB if amb is None else amb)


SANTA_ACTS = dict(                                                       # warm and away are holds; look and laugh begin and end sitting; evening takes him from the one to the other.
    # (Every state in which some act ends is paired by the packer with every one in which some act begins: so there are two such states, no more.)
    warm=[("sock", 1500), ("wiggle", 230), ("wiggle2", 230), ("wiggle", 230), ("wiggle2", 230), ("sock", 1700), ("sockshut", 150), ("sock", 1300), ("wiggle", 300), ("sock", 900), ("sockshut", 1600), ("sock", 300)],
    look=[("sock", 200), ("socksher", 1900), ("sockshut", 150), ("socksher", 900), ("sock", 200)],
    laugh=[("sock", 200), ("socksher", 400)] + [("sockhappy", 420), ("socksher", 200)] * 3 + [("sockhappy", 600), ("sock", 200)],
    # his boots - he bends to her - the scarf - a kiss - proud of it - a finger beside his nose, and away. Beat for beat with hers
    evening=[("sock", 300), ("pull", 900), ("pulled", 1300), ("booted", 1500), ("bend", 1700), ("bendscarf", 1400), ("bendsmile", 2900), ("kiss", 1600), ("bendsmile", 900),
             ("proud", 2600), ("proudblink", 150), ("proud", 1500), ("nose", 1500), ("nosewink", 500), ("nose", 500), ("gone", 200)],
    away=[("gone", 900)])


def santa_clip(s, mrs_at=(268.0, 702.0), acts=("warm", "look", "laugh", "evening", "away"), hold="warm", home="sock", colours=60, extra=None, mrs_z=1.0, sit=SFIRE, stand=SBACK):
    """What s.clip("santa", ...) wants, for the room. He is placed from her chair (mrs_at, the same as hers), so that the scarf fits: he sits on his stool some
    160 units left of her runner, stands at 118, bends to her at 96. home: what the plate shows ("sock", "gone"...). He never touches her window: free is part of what is returned."""
    seqs = {a: SANTA_ACTS[a] for a in acts}
    seqs.update(extra or {})
    names = [home]
    for q in seqs.values():
        for p, _ in q:
            if p not in names:
                names.append(p)
    ax, ay = mrs_at[0] - 96.0 * mrs_z, mrs_at[1] + 2.0
    x1 = window(mrs_at, mrs_z)[0]
    lo = min(SANTA[n].get("dx", 0) for n in names)
    w = s.win(ax + (lo - 52) * mrs_z, ay - 160 * HIS_Z * mrs_z, x1, ay + 8)

    def fn(X, Y, p):
        return santa_claus(X, Y, p, (ax + p.get("dx", 0) * mrs_z, ay), HIS_Z * mrs_z, True, sit if p.get("body") in ("sit", "pull") else stand)
    free = np.zeros((s.h, 320), bool)
    free[:, :math.floor(x1)] = True
    s.lit_alone = getattr(s, "lit_alone", []) + [w]
    return dict(win=w, fn=flat(s, w, fn, [SANTA[n] for n in names], colours), poses=len(names), seqs={k: [(names.index(p), ms) for p, ms in q] for k, q in seqs.items()}, hold=hold, dither=0, free=free)


OUT_ACTS = dict(
    stand=[("roof", 2400), ("roofblink", 150), ("roof", 1700), ("roofblink", 150), ("roof", 900)],
    laugh=[("roof", 200)] + [("rooflaugh", 420), ("roof", 200)] * 3,
    pat=[("roof", 300)] + [("pat", 520), ("pat2", 520)] * 4 + [("roof", 300)],
    wave=[("roof", 200)] + [("roofwave", 260), ("roofwave2", 260)] * 5 + [("roof", 300)],
    list=[("roof", 300), ("list", 4200), ("roof", 300)],
    fly=[("fly0", 170), ("fly1", 170), ("fly2", 170)],                   # a hold: the scarf in the wind
    hail=[("fly0", 100)] + [("hail0", 280), ("hail1", 280)] * 5 + [("fly0", 100)],
    give=[("fly0", 100), ("give", 1600), ("given", 1300), ("fly0", 100)],
    wink=[("fly0", 100), ("flywink", 700), ("fly0", 100)], ho=[("fly0", 100), ("flylaugh", 500), ("fly1", 170), ("flylaugh", 700), ("fly0", 100)],
    lower=[("lower0", 500), ("lower1", 600), ("lower2", 1700), ("lowered", 1100)])


def out_clip(s, at, z, acts, hold, flip=False, lamps=None, amb=None, colours=40, free=None, extra=None, under=None):
    """What s.clip() wants for him out of doors, by moonlight: acts of OUT_ACTS at one place. Pose 0 is where the hold begins. under: fn(X, Y, rgb, alpha) -> (rgb, alpha),
    for what stands before him (the sleigh's near side) or hangs on him; a clip of a sleigh that moves is yours to build, from outdoors()."""
    seqs = {a: OUT_ACTS[a] for a in acts}
    seqs.update(extra or {})
    names = [seqs[hold][0][0]] if hold else []
    for q in seqs.values():
        names += [p for i, (p, _) in enumerate(q) if p not in names and p not in [k for k, _ in q[:i]]]
    x0, y0, x1, y1 = (-78, -166, 66, 9)
    if any(SPOSE[SANTA[n]["body"]].get("bust") for n in names):
        x0, y0, x1, y1 = (-104, -122, 118 if any(str(SANTA[n].get("scarf")).startswith("fly") for n in names) else 60, 122 if any("sack" in SANTA[n] for n in names) else 22)
    if flip:
        x0, x1 = -x1, -x0
    w = s.win(at[0] + x0 * z, at[1] + y0 * z, at[0] + x1 * z, at[1] + y1 * z)

    def fn(X, Y, p):
        c, a = outdoors(X, Y, p, at, z, flip, lamps, amb)
        return under(X, Y, c, a) if under else (c, a)
    s.lit_alone = getattr(s, "lit_alone", []) + [w]
    return dict(win=w, fn=flat(s, w, fn, [SANTA[n] for n in names], colours), poses=len(names), seqs={k: [(names.index(p), ms) for p, ms in q] for k, q in seqs.items()}, hold=hold, dither=0, free=free)


# ============================================================================== to look at ==
def sheet(path, fn, box_, ps, scale=5, cols=4, bg="#3a2418"):
    from PIL import Image
    s = F.Scene("x", 600)
    w = s.win(*box_)
    X, Y = s.grid(w)
    ims = []
    for q in ps:
        c, a = fn(X, Y, q)
        v = lerp(np.zeros(X.shape + (3,), np.float32) + C(bg), c, a)
        i = Image.fromarray(F.dac8(F.dac(s.down(v))))
        ims.append(i.resize((i.size[0] * scale, int(i.size[1] * scale * ASPECT)), Image.NEAREST))
    W, H = ims[0].size
    o = Image.new("RGB", (cols * W, -(-len(ims) // cols) * H))
    for k, i in enumerate(ims):
        o.paste(i, (k % cols * W, k // cols * H))
    o.save(path)


def trial(at=(268.0, 702.0), z=1.0, acts=("rock", "rocksmile", "blink", "santa", "count", "hear", "yawn"), him=None, **k):
    """She in the prototype's room (its picture, as paint): what it looks like, what it costs."""
    from PIL import Image
    s = F.Scene("casttrial", 600, split=(170, 400), art=(56, 71, 71), runs=(16, 112, 112))
    a = np.asarray(Image.open(os.path.join(F.HERE, "out", "hearth.png")).convert("RGB").resize((320, 600), Image.NEAREST), np.float32) / 255
    s.rgb[:] = np.repeat(np.repeat(a, SS, 0), SS, 1)
    s.dither = 0.0
    s.rgb[s.win(212, 556, 320, 712)] = np.array([0.20, 0.10, 0.07])     # the old figure away
    s.clip("mrs", **mrs_clip(s, at, z, acts=acts, **k))
    s.script = [("wait", 5)] + [("play", "mrs", a_) for a_ in acts]
    if him is not None:
        s.clip("santa", **santa_clip(s, at, **him))
        s.script += [("loop", "santa", a_) for a_ in s.clips_[1]["seqs"]]
    s.save(SCRATCH)
    return s


def scene_look(path, what, scale=3, crop=(60, 480, 320, 720), cols=2, mrs_at=(268, 702)):
    """Pairs of (santa pose, his at, her pose) over the prototype's room, straight from the painting."""
    from PIL import Image
    s = F.Scene("x", 600)
    a = np.asarray(Image.open(os.path.join(F.HERE, "out", "hearth.png")).convert("RGB").resize((320, 600), Image.NEAREST), np.float32) / 255
    a = np.repeat(np.repeat(a, SS, 0), SS, 1)
    w = s.win(*crop)
    X, Y = s.grid(w)
    ims = []
    for sp, sat, mp in what:
        v = a[w].copy()
        m = (X > 212) & (Y > 556) & (Y < 712)
        v[m] = np.array([0.16, 0.07, 0.05])
        def lay(c, al):
            v[:] = lerp(v, c, al)
        if sp:
            lay(*santa_claus(X, Y, sp, sat, HIS_Z, True, SFIRE if SPOSE[sp.get("body", "stand")].get("seat") else SBACK))
        if mp is not None:
            lay(*mrs_claus(X, Y, mp, mrs_at))
        i = Image.fromarray(F.dac8(F.dac(s.down(v))))
        ims.append(i.resize((i.size[0] * scale, int(i.size[1] * scale * ASPECT)), Image.NEAREST))
    W, H = ims[0].size
    o = Image.new("RGB", (cols * W, -(-len(ims) // cols) * H))
    for k, i in enumerate(ims):
        o.paste(i, (k % cols * W, k // cols * H))
    o.save(path)


if __name__ == "__main__":
    os.makedirs(SCRATCH, exist_ok=True)
    what = sys.argv[1:] or ["mrs"]
    if "hands" in what:
        sheet(os.path.join(SCRATCH, "hands.png"), mrs_claus, (108, 606, 200, 668), [dict(beat=k) for k in range(4)], 10, 2)
    box_ = HOME_WIN
    if "mrs" in what:
        names = ["knit", "blink", "smile", "fire", "us", "wink", "laugh", "oh", "up", "santa", "santalaugh", "doze", "count0", "count2", "show0", "show1", "wave0", "wave1", "yawn0", "yawn1", "scarf0", "scarf1", "scarf3", "kissed", "bare"]
        sheet(os.path.join(SCRATCH, "mrs.png"), mrs_claus, box_, [MRS[n] for n in names], 2, 8)
        sheet(os.path.join(SCRATCH, "work.png"), mrs_claus, box_, [dict(work=w) for w in ("short", "long", "done", "green")], 3, 4)
    if "faces" in what:
        sheet(os.path.join(SCRATCH, "faces.png"), mrs_claus, (134, 546, 210, 622), [FACE[k] for k in FACE], 4, 6)
    if "arms" in what:
        sheet(os.path.join(SCRATCH, "arms.png"), mrs_claus, (102, 560, 206, 690), [MRS[n] for n in ("count0", "count2", "show0", "show1", "wave0", "wave1", "yawn0", "yawn1", "scarf0", "scarf1", "scarf3", "kissed")], 4, 4)
    if "shead" in what:
        def one(X, Y, e):
            g = G(X, Y)
            santa_face(g, lambda x, y: (100 + x * 1.2, 100 + y * 1.2), e)
            return g.lit([((30, 160, 46), WARM * 1.55, 130.0, 0.22)] + SFIRE[1:], AMB, 12)
        sheet(os.path.join(SCRATCH, "shead.png"), one, (66, 58, 140, 150), [dict(), dict(eyes="you", mouth="soft"), dict(eyes="happy", mouth="open", brow=0.6), dict(eyes="wink", mouth="smile", brow=0.4),
              dict(eyes="shut", mouth="kiss"), dict(eyes="wide", mouth="o", brow=1), dict(eyes="shut", mouth="strain"), dict(eyes="down", mouth="soft", hat=False)], 6, 4)
    if "duo" in what:
        A, B, D = (110, 704), (150, 704), (172, 704)
        scene_look(os.path.join(SCRATCH, "duo.png"), [(SANTA["sock"], A, MRS["santa"]), (SANTA["pull"], A, MRS["santalaugh"]), (SANTA["pulled"], A, MRS["us"]), (SANTA["stand"], B, MRS["show1"]),
                   (SANTA["bend"], D, MRS["scarf0"]), (SANTA["bendscarf"], D, MRS["scarf1"]), (SANTA["bendsmile"], D, MRS["scarf3"]), (SANTA["kiss"], (189, 704), MRS["kissed"]), (SANTA["nosewink"], B, MRS["bare"])], 3, (60, 530, 320, 720), 3)
    if "room" in what:
        q = trial(acts=("rock5", "rock5@green", "blink", "santa", "santalaugh", "evening"), hold="rock5", him=dict())
        m, h = ([c for c in q.clips_ if c["name"] == n][0]["seqs"] for n in ("mrs", "santa"))
        a = lambda k, i: m[k][i][0]  # noqa: E731
        b = lambda k, i: h[k][i][0]  # noqa: E731
        q.sheet(os.path.join(SCRATCH, "room.png"), [dict(line=400, poses=dict(mrs=a("evening", x), santa=b("evening", y))) for x, y in ((0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (7, 6), (8, 7), (10, 9), (10, 13), (11, 15))], 4, 3)
    if "out" in what:
        z = 0.62
        sheet(os.path.join(SCRATCH, "out.png"), lambda X, Y, q: outdoors(X, Y, q, (50, 108), z), (4, 4, 92, 114), ["roof", "pat", "pat2", "roofwave", "roofwave2", "list", "climb", "rooflaugh"], 5, 4, "#2a4688")
        sheet(os.path.join(SCRATCH, "fly.png"), lambda X, Y, q: outdoors(X, Y, q, (56, 80), 0.56), (0, 0, 126, 92), ["fly0", "fly1", "fly2", "hail0", "hail1", "give", "flywink", "aboard"], 4, 4, "#2a4688")
        sheet(os.path.join(SCRATCH, "oak.png"), lambda X, Y, q: outdoors(X, Y, q, (60, 60), 0.42), (10, 0, 84, 100), ["lower0", "lower1", "lower2", "lowered"], 7, 4, "#2a4688")
    if "roof" in what:
        from PIL import Image
        s = F.Scene("casttrial", 600, split=(170, 400), art=(56, 71, 71), runs=(16, 112, 112))
        pic = lambda n, h: np.asarray(Image.open(os.path.join(F.HERE, "out", n)).convert("RGB").resize((320, h), Image.NEAREST), np.float32) / 255  # noqa: E731
        a = pic("hearth.png", 600)
        a[240:440] = pic("sleigh.png", 400)[:200]                        # the town's sky, for the sleigh's scale
        s.rgb[:] = np.repeat(np.repeat(a, SS, 0), SS, 1)
        s.dither = 0.0
        s.clip("roof", **out_clip(s, (180, 201), 0.62, ("stand", "laugh", "pat", "wave", "list"), "stand"))
        s.clip("fly", **out_clip(s, (150, 288 + 110), 0.56, ("fly", "hail", "give", "wink"), "fly"))
        s.script = [("wait", 5)] + [("play", c["name"], a_) for c in s.clips_ for a_ in c["seqs"]]
        s.save(SCRATCH)
        s.sheet(os.path.join(SCRATCH, "roof.png"), [dict(crop=(60, 80, 260, 215), poses=dict(roof=k)) for k in (0, 1, 3, 5, 7)] + [dict(crop=(60, 320, 260, 420), poses=dict(fly=k)) for k in (0, 1, 3, 5)], 3, 4)
    if "s2" in what:
        sheet(os.path.join(SCRATCH, "s2.png"), lambda X, Y, q: santa_claus(X, Y, q, (90, 170), 1.0, True, SFIRE if q["body"] in ("sit", "pull") else SBACK), (36, 20, 166, 178), [SANTA[k] for k in ("sock", "pull", "pulled", "nose")], 7, 2)
    if "santa" in what:
        ps = [dict(body="sit", boots=0), dict(body="sit", boots=0, wig=1, face=dict(eyes="happy", mouth="open")), dict(body="pull", boots=1, face=dict(eyes="shut", mouth="strain")), dict(body="stand"),
              dict(body="bend", face=dict(eyes="you")), dict(body="bend", scarf=1, face=dict(eyes="happy")), dict(body="nose", scarf=1, face=dict(eyes="wink")), dict(body="hands", scarf=1, face=dict(eyes="happy", mouth="open"))]
        sheet(os.path.join(SCRATCH, "santa.png"), lambda X, Y, q: santa_claus(X, Y, q, (90, 170), 1.0, False, SFIRE if q["body"] in ("sit", "pull") else SBACK), (14, 4, 146, 178), ps, 3, 4)
        sheet(os.path.join(SCRATCH, "santa1.png"), lambda X, Y, q: santa_claus(X, Y, q, (90, 170), 1.0, False, SFIRE if q["body"] in ("sit", "pull") else SBACK), (14, 4, 146, 178), [ps[0], ps[3]], 7, 2)
    if "trial" in what:
        q = trial()
        n = q.clips_[0]["poses"]
        q.sheet(os.path.join(SCRATCH, "trial.png"), [dict(line=400, poses=dict(mrs=k)) for k in (0, 3)] + [dict(line=400, poses=dict(mrs=n - 1)), dict(crop=(150, 540, 320, 720), poses=dict(mrs=6))], 2, 5)
    if "one" in what:
        sheet(os.path.join(SCRATCH, "one.png"), mrs_claus, (96, 545, 250, 716), [dict()], 9, 1)
