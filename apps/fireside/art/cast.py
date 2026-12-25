#!/usr/bin/env python3
"""THE CAST of FIRESIDE: one Mrs. Claus and one Santa, the same people in every scene.

    import cast
    s.clip("mrs", **cast.mrs_clip(s, at=(268, 702), work="long", acts=("rock", "blink", "count", "santa", "hear")))
    cast.light(s)                      # after s.relight is yours: see there

mrs_claus(X, Y, pose, at, z)           -> (rgb, alpha): her, her rocking chair and her knitting, in one pose
mrs_clip(s, at, z, work, acts, ...)    -> the arguments of s.clip(): only the poses those acts use; whole-pixel art
MRS, ACTS                              the poses (what they are made of) and the sequences (pose, ms)
python3 cast.py [mrs|faces|hands|santa ...]       sheets to look at, in the scratch folder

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
            g.tint(sl, aa(line(X, Y, pts) - w) * a, col)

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


def sleeve(g, pts, rs, col=RED, fold=0.7, ph=0.0):
    g.limb(pts, rs, col, bump=lambda X, Y, d: fold * np.sin(X * 0.42 - Y * 0.36 + ph) * smooth(0, -3, d))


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
    g.blob([(194, 650), (178, 643), (160, 645), (146, 648), (137.5, 654), (134.5, 664), (131, 680), (127, 692), (140, 698.5), (158, 700), (176, 694), (188, 682), (198, 668)], RED, r=9, bump=folds)
    g.limb(curve([(127, 691), (140, 697.5), (158, 699), (176, 693)], 5), [2.7] * 16, FURW, r=2.6, bump=lambda X, Y, d: 0.5 * noise(X, Y, 1.8, 5))
    ap = [(184, 645), (164, 645.5), (149, 648.5), (141, 655), (138.5, 666), (136, 680), (147, 685.5), (160, 686.5), (165, 674), (168, 662), (179, 656)]
    g.blob([(a, b + 1.6) if b > 660 else (a, b) for a, b in ap], "#dccfb4", r=2, ol=0.6, line="#6a4a40", bump=lambda X, Y, d: 0.9 * np.sin(X * 1.5))       # its frill
    g.blob(ap, CREAM, r=7, bump=lambda X, Y, d: 0.6 * folds(X, Y, d), line="#8a6a58", ol=0.3)
    g.blob([(170, 606), (180, 603), (192, 608), (198, 624), (199, 642), (194, 654), (176, 653), (166, 642), (163, 626), (164, 613)], RED, r=11)
    # her lace collar and her brooch
    g.blob([(159, 600), (170, 597), (180, 600), (178, 610), (168, 613), (160, 609)], CREAM, r=3, bump=lambda X, Y, d: 0.8 * np.sin(X * 1.5) * smooth(-4, 0, d), line="#6a4a40")
    g.ell((163.5, 609), 2.2, 2.5, "#e0ac48", sp=0.8, ol=0.6)
    g.ell((163.5, 609), 1.2, 1.4, "#2e6e94", sp=0.9, ol=0)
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
    elif arms == "wind":                                               # both arms go up and round his neck: 0 she lifts it, 1 round, 2 the end over, 3 a pat
        (fe, fh_), (ne, nh_) = [(((146, 616), (125, 604)), ((166, 634), (146, 612))), (((142, 612), (117, 596)), ((160, 626), (137, 604))),
                                (((144, 616), (122, 602)), ((160, 624), (139, 598))), (((146, 620), (124, 612)), ((160, 626), (140, 606)))][n]
        sleeve(g, [(168, 614), fe, (fh_[0] + 7.5, fh_[1] + 4.0)], [6.2, 5.6, 4.4])
        cuff(g, (fh_[0] + 7.0, fh_[1] + 3.4), fh_, 4.4)
        if n == 0:
            scarf(g, [(fh_[0] - 1, fh_[1] + 1), (fh_[0] + 5, fh_[1] + 10), (nh_[0] - 6, nh_[1] + 8), (nh_[0] - 1, nh_[1] + 1)], 6.4, tassels=False)
            scarf(g, [(fh_[0], fh_[1] + 2), (fh_[0] - 3, fh_[1] + 18), (fh_[0] - 1, fh_[1] + 36)], 7.4)
        palm(g, fh_, 24, "flat", 1.0, -1)
    shawl(g)
    hc, HZ, piv = (171, 584), 1.27, (176, 599)
    q = math.radians(p.get("tilt", -10))

    def H(x, y):
        x, y = hc[0] + x * HZ - piv[0], hc[1] + y * HZ - piv[1]
        return piv[0] + x * math.cos(q) - y * math.sin(q), piv[1] + x * math.sin(q) + y * math.cos(q) + p.get("dy", 0.0)
    g.dark([H(-13, 6), H(-8, 18), H(4, 16), H(8, 6)], 0.55, 7, (1, 3))
    head(g, H, e)
    chair_front(g, T)
    chair_arm(g, T, 1)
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
    elif arms == "show":
        sleeve(g, [(193, 617), (178, 640), (nh_[0] + 9.6, nh_[1] + 7.6)], [7.4, 6.8, 4.9])
        cuff(g, (nh_[0] + 8.4, nh_[1] + 6.2), nh_, 5.0)
        palm(g, nh_, 20, "grip", 1.08)
    elif arms == "wave":
        sleeve(g, [(193, 617), (194, 640), (nh[0] + 10.5, nh[1] + 3.6)], [7.4, 6.8, 4.9])
        cuff(g, (nh[0] + 9.0, nh[1] + 3.0), nh, 5.0)
        palm(g, nh, -8, "hold", 1.08)
    elif arms == "wind":
        sleeve(g, [(193, 617), ne, (nh_[0] + 9.0, nh_[1] + 6.4)], [7.4, 6.6, 4.9])
        cuff(g, (nh_[0] + 8.0, nh_[1] + 5.4), nh_, 5.0)
        palm(g, nh_, 26, "flat" if n else "grip", 1.08)
    if lamps is None:
        lamps = HOME
    return g.lit(lamps, AMB if amb is None else amb, 12)


# the light she sits in: the fire at her feet's side, the cold window behind, a little from the front, the tree's glow
HOME = [((64, 650, 55), WARM * 1.75, 130.0, 0.22), ((0.62, -0.62, -0.42), MOON * 1.25, None, 0.0), ((0.1, -0.5, 0.85), np.array([0.30, 0.20, 0.17]), None, 0.3)]
AMB = (0.21, 0.125, 0.145)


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
           wind0=dict(FACE["santa"], arms="wind", n=0, work=None), wind1=dict(FACE["santa"], arms="wind", n=1, work=None), wind2=dict(FACE["santawink"], arms="wind", n=2, work=None), pat=dict(FACE["santalaugh"], arms="wind", n=3, work=None))


def _rock(face, ms=130, swing=SWING):
    """There and back, slower at the ends."""
    n, m, last = [("%s%+d" % (face, a) if a else face) for a in swing], len(swing) // 2, max(swing)
    stand = {0: 0, 2: 10, 4: 60}
    way = list(range(m, len(swing))) + list(range(len(swing) - 2, -1, -1)) + list(range(1, m))
    return [(n[i], ms + (300 if abs(swing[i]) == last else stand[abs(swing[i])])) for i in way]


ACTS = dict(                                                             # they begin and end upright at the knitting, so any may follow any; but doze, wake,
    # santalaugh and wind join on to doze or santa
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
    santalaugh=[("santa", 500)] + [("santalaugh", 380), ("santawink", 180)] * 3 + [("santa", 800), ("knit", 300)],
    count=[("knit", 200), ("count0", 420), ("count1", 420), ("count2", 520), ("count0", 420), ("count1", 420), ("count2", 700), ("smile", 700), ("knit", 300)],
    show=[("knit", 200), ("show0", 1500), ("show1", 1700), ("show0", 500), ("show1", 1200), ("knit", 300)],
    wave=[("knit", 200)] + [("wave0", 230), ("wave1", 230)] * 5 + [("santa", 700), ("knit", 300)],
    yawn=[("knit", 300), ("yawn0", 350), ("yawn1", 1500), ("yawn0", 300), ("blink", 350), ("knit", 300)],
    doze=[("blink", 500), ("doze", 1500), ("doze2", 1500), ("doze", 1500), ("doze2", 1500), ("doze", 700)],
    wake=[("doze", 200), ("oh", 700), ("upblink", 140), ("up", 700), ("smile", 700), ("knit", 300)],
    wind=[("santa", 500), ("wind0", 900), ("wind1", 700), ("wind2", 800), ("pat", 500), ("wind2", 300), ("pat", 500), ("santa", 1200), ("kiss", 700), ("santa", 600)])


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
    fn = flat(s, w, lambda X, Y, p: mrs_claus(X, Y, p, at, z, lamps, amb), poses, colours, at, z)
    s.lit_alone = getattr(s, "lit_alone", []) + [w]
    return dict(win=w, fn=fn, poses=len(poses), seqs={k: [(names.index(p), ms) for p, ms in q] for k, q in seqs.items()}, hold=hold, dither=0)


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


def trial(at=(268.0, 702.0), z=1.0, acts=("rock", "rocksmile", "blink", "santa", "count", "hear", "yawn"), **k):
    """She in the prototype's room (its picture, as paint): what it looks like, what it costs."""
    from PIL import Image
    s = F.Scene("casttrial", 600, split=(170, 400), art=(56, 71, 71), runs=(16, 112, 112))
    a = np.asarray(Image.open(os.path.join(F.HERE, "out", "hearth.png")).convert("RGB").resize((320, 600), Image.NEAREST), np.float32) / 255
    s.rgb[:] = np.repeat(np.repeat(a, SS, 0), SS, 1)
    s.dither = 0.0
    s.clip("mrs", **mrs_clip(s, at, z, acts=acts, **k))
    s.script = [("wait", 5)] + [("play", "mrs", a_) for a_ in acts]
    s.save(SCRATCH)
    return s


if __name__ == "__main__":
    os.makedirs(SCRATCH, exist_ok=True)
    what = sys.argv[1:] or ["mrs"]
    if "hands" in what:
        sheet(os.path.join(SCRATCH, "hands.png"), mrs_claus, (108, 606, 200, 668), [dict(beat=k) for k in range(4)], 10, 2)
    box_ = HOME_WIN
    if "mrs" in what:
        names = ["knit", "blink", "smile", "fire", "us", "wink", "laugh", "oh", "up", "santa", "santalaugh", "doze", "count0", "count2", "show0", "show1", "wave0", "wave1", "yawn0", "yawn1", "wind0", "wind1", "wind2", "pat"]
        sheet(os.path.join(SCRATCH, "mrs.png"), mrs_claus, box_, [MRS[n] for n in names], 2, 8)
        sheet(os.path.join(SCRATCH, "work.png"), mrs_claus, box_, [dict(work=w) for w in ("short", "long", "done", "green")], 3, 4)
    if "faces" in what:
        sheet(os.path.join(SCRATCH, "faces.png"), mrs_claus, (134, 546, 210, 622), [FACE[k] for k in FACE], 4, 6)
    if "arms" in what:
        sheet(os.path.join(SCRATCH, "arms.png"), mrs_claus, (102, 560, 206, 690), [MRS[n] for n in ("count0", "count2", "show0", "show1", "wave0", "wave1", "yawn0", "yawn1", "wind0", "wind1", "wind2", "pat")], 4, 4)
    if "trial" in what:
        q = trial()
        n = q.clips_[0]["poses"]
        q.sheet(os.path.join(SCRATCH, "trial.png"), [dict(line=400, poses=dict(mrs=k)) for k in (0, 3)] + [dict(line=400, poses=dict(mrs=n - 1)), dict(crop=(150, 540, 320, 720), poses=dict(mrs=6))], 2, 5)
    if "one" in what:
        sheet(os.path.join(SCRATCH, "one.png"), mrs_claus, (96, 545, 250, 716), [dict()], 9, 1)
