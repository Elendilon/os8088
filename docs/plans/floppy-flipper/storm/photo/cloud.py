"""A supercell as a volume: density grid, light through it, a camera. Our own picture; reference photographs were only looked at."""
import math, os, sys, time
import numpy as np
from numba import njit, prange
from PIL import Image

Q = float(os.environ.get('CLOUDQ', '1'))
NX, NY, NZ = int(500 * Q), int(390 * Q), int(222 * Q)
X0, X1, Y0, Y1, Z0, Z1 = -8.4, 8.4, -6.5, 6.5, 0.55, 7.95
VX = (X1 - X0) / NX

@njit(cache=True, fastmath=True)
def h3(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177
    n = n & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 16777216.0

@njit(cache=True, fastmath=True)
def vn(x, y, z, s, px=0):
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - i, y - j, z - k
    fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10); fz = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    i, j, k = int(i), int(j), int(k)
    i1 = i + 1
    if px:
        i %= px; i1 %= px
    a = h3(i, j, k, s) * (1 - fx) + h3(i1, j, k, s) * fx
    b = h3(i, j + 1, k, s) * (1 - fx) + h3(i1, j + 1, k, s) * fx
    c = h3(i, j, k + 1, s) * (1 - fx) + h3(i1, j, k + 1, s) * fx
    d = h3(i, j + 1, k + 1, s) * (1 - fx) + h3(i1, j + 1, k + 1, s) * fx
    return (a * (1 - fy) + b * fy) * (1 - fz) + (c * (1 - fy) + d * fy) * fz

@njit(cache=True, fastmath=True)
def fbm(x, y, z, s, o, px=0):
    v, a, t = 0.0, 1.0, 0.0
    for q in range(o):
        v += a * vn(x, y, z, s + q, px); t += a
        x *= 2; y *= 2.03; z *= 2.01; px *= 2; a *= 0.5
    return v / t

@njit(cache=True, fastmath=True)
def cell(x, y, z, s):
    """1 at a head's middle, falling round to 0 where heads meet: cauliflower."""
    i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    best = 9.0
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                u = i + a + 0.15 + 0.7 * h3(i + a, j + b, k + c, s) - x
                v = j + b + 0.15 + 0.7 * h3(i + a, j + b, k + c, s + 1) - y
                w = k + c + 0.15 + 0.7 * h3(i + a, j + b, k + c, s + 2) - z
                d = u * u + v * v + w * w
                if d < best: best = d
    return max(0.0, 1 - best)

@njit(cache=True, fastmath=True)
def heads(x, y, z, s, o):
    v, a, t = 0.0, 1.0, 0.0
    for q in range(o):
        v += a * cell(x, y, z, s + 3 * q); t += a
        x = x * 2.1 + 3.7; y = y * 2.1 + 1.3; z = z * 2.1 + 5.1; a *= 0.48
    return v / t

@njit(cache=True, fastmath=True)
def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

@njit(cache=True, fastmath=True)
def smax(a, b, k):
    h = max(0.0, min(1.0, 0.5 + 0.5 * (a - b) / k))
    return b + (a - b) * h + k * h * (1 - h)

@njit(cache=True, fastmath=True)
def field(x, y, z, turn):
    """> 0 inside the cloud, about in kilometres; turn: how far the middle has gone round, radians."""
    # warp, so that nothing is a perfect round
    wx = (fbm(x * 0.55, y * 0.55, z * 0.55, 90, 3) - 0.5) * 0.9
    wy = (fbm(x * 0.55, y * 0.55, z * 0.55, 95, 3) - 0.5) * 0.9
    f = -9.0
    # --- the drum: laminar, drawn out along the way it turns
    lean = 0.16 * (z - 1.2) - 0.25
    cx = x - lean
    r = math.hypot(cx, (y + 0.35) * 1.05)
    th = math.atan2(y, cx)
    if z < 4.4 and r < 5.2:
        R = 2.55 + 1.15 * ss(1.15, 3.15, z) - 0.95 * ss(3.25, 4.0, z)
        R += 0.16 * ss(2.75, 3.0, z) * (1 - ss(3.02, 3.25, z)) + 0.10 * ss(1.95, 2.1, z) * (1 - ss(2.12, 2.3, z))                       # a lip
        u = (th + turn) / (2 * math.pi) * 8
        hx = u - z * 1.1
        lam = fbm(hx, r * 0.8, z * 5.5, 20, 4, 8) - 0.5
        fine = math.sin(z * 38 + 5.0 * vn(hx, r, z * 2, 31, 8) + 1.4 * math.sin(th * 2 + turn * 0)) * 0.5
        rough = fbm(hx * 3, r * 3, z * 5, 33, 3, 24) - 0.5
        d = R - r + 0.58 * lam + 0.05 * fine * (1 - ss(2.3, 2.9, z)) + 0.30 * rough
        bot = z - (1.18 + 0.10 * (r / 2.8) ** 2 + 0.24 * (fbm(x * 1.2 , y * 1.2, 3.3, 44, 3) - 0.5))
        d = min(d, bot * 1.3)
        d = min(d, (4.1 - z))
        f = max(f, d)
    # --- the flat dark base, wider than the drum, and its tail to the left
    if z < 1.9:
        bx = x + 0.5
        br = math.hypot(bx / (1.50 if bx < 0 else 1.45), (y - 0.5) * 1.25) + 1.5 * (fbm(x * 0.6, y * 0.6, 7.7, 57, 4) - 0.5)
        n = fbm(x * 0.9, y * 1.2, z * 3.0, 50, 5) - 0.5
        th_ = 0.34 * (1 - ss(1.8, 3.5, br)) + 0.03
        d = min((th_ - abs(z - 1.36 - 0.02 * br) + 0.42 * n) * 1.0, (3.35 - br) * 0.6 + 1.3 * n)
        f = smax(f, d, 0.10)
    # --- the wall cloud: a block let down from the middle
    if z < 1.4:
        wr = math.hypot((x + 0.1) / 1.9, y + 0.6)
        n = fbm(x * 2 , y * 2, z * 3, 60, 4) - 0.5
        d = min(0.78 - wr + 0.45 * n - 0.3 * (1.2 - z), z - 0.93 + 0.22 * n)
        f = smax(f, d, 0.08)
    # --- the tower that boils
    if 2.5 < z < 6.4:
        tx = x - 0.20 - 0.10 * (z - 3)
        tr = math.hypot(tx + wx * 0.9, (y + wy * 0.9) * 1.05)
        R = 2.95 + 0.16 * math.sin(z * 2.6 + 1.0) + 2.7 * ss(3.4, 5.3, z) ** 1.2
        h = heads(x * 0.95 + wx, y * 0.95 + wy, z * 0.95, 70, 5)
        d = R - tr + 1.45 * (h - 0.50)
        d = min(d, (z - 3.15) * 1.2 + 0.7 * (h - 0.5))
        d = min(d, 5.9 - z)
        f = max(f, d)
    # --- the anvil: wide, thin at the rim, blown to the right
    if 4.0 < z < 6.8:
        ax = x - 0.55
        ar = math.hypot(ax / (7.4 if ax > 0 else 7.0), y / 5.0)
        ar += 0.07 * (fbm(th * 2.2 + 9, 1.5, 0.5, 80, 3) - 0.5) + 0.10 * (fbm(x * 0.5, y * 0.5, 2.2, 85, 3) - 0.5)
        top = 6.25 - 0.70 * ar * ar
        bot = 4.25 + 1.10 * ar ** 0.8
        mam = heads(x * 1.25, y * 1.25, 4.4, 88, 2)
        bot -= 0.52 * (mam - 0.45) * (1 - 0.5 * ar)
        n = fbm(x * 0.9, y * 1.6, z * 2.5, 84, 4) - 0.5
        d = min(top - z + 0.30 * n, z - bot + 0.26 * n)
        d = min(d, (1 - ar) * 2.2 + 0.5 * n)
        f = smax(f, d, 0.12)
    # --- the overshooting top
    if z > 5.2:
        q = math.sqrt(((x - 0.2) / 1.75) ** 2 + (y / 1.5) ** 2 + ((z - 6.0) / 1.15) ** 2)
        h = heads(x * 1.7, y * 1.7, z * 1.7, 100, 3)
        f = max(f, (1 - q) * 0.9 + 0.70 * (h - 0.52))
    # --- the forward flank: the mass that rains, to the right and behind
    if x > 1.2 and 1.2 < z < 5.4:
        fx, fy = (x - 4.3 + wx * 0.8) / 2.3, (y - 1.2 + wy * 0.8) / 1.9
        rr = math.hypot(fx, fy)
        h = heads(x * 0.9 + 3, y * 0.9, z * 0.9 + 2, 120, 5)
        d = (1.05 - 0.10 * abs(z - 3) - rr) * 1.6 + 1.7 * (h - 0.5)
        d = min(d, (z - 1.40) * 1.6 + 0.35 * (h - 0.5))
        d = min(d, 5.2 - z)
        f = max(f, d)
    # --- the flanking line: smaller towers stepping up to it from the left, behind
    if x < -1.8 and z < 4.2:
        for q in range(4):
            px, py, pt, pr = -3.9 - 0.85 * q, 0.9 + 0.10 * q, 3.45 - 0.52 * q, 0.86 - 0.09 * q
            rr = math.hypot(x - px + wx * 0.4, y - py + wy * 0.4)
            if rr < 1.8:
                h = heads(x * 1.6 + 7, y * 1.6, z * 1.6, 110, 3)
                d = min(pr * (0.75 + 0.35 * ss(1.4, pt, z)) - rr, (pt - z) * 0.8) + 0.62 * (h - 0.5)
                d = min(d, (z - 1.42) * 2)
                f = max(f, d)
    return f

@njit(parallel=True, cache=True, fastmath=True)
def fill(turn, soft):
    D = np.zeros((NZ, NY, NX), np.float32)
    for k in prange(NZ):
        z = Z0 + (k + 0.5) * (Z1 - Z0) / NZ
        for j in range(NY):
            y = Y0 + (j + 0.5) * (Y1 - Y0) / NY
            for i in range(NX):
                x = X0 + (i + 0.5) * (X1 - X0) / NX
                f = field(x, y, z, turn)
                if f > 0:
                    D[k, j, i] = min(1.0, f / soft)
    return D

@njit(cache=True, fastmath=True)
def tri(D, x, y, z):
    u = (x - X0) / (X1 - X0) * NX - 0.5; v = (y - Y0) / (Y1 - Y0) * NY - 0.5; w = (z - Z0) / (Z1 - Z0) * NZ - 0.5
    if u < 0 or v < 0 or w < 0 or u >= NX - 1.001 or v >= NY - 1.001 or w >= NZ - 1.001:
        return 0.0
    i, j, k = int(u), int(v), int(w); a, b, c = u - i, v - j, w - k
    return (((D[k, j, i] * (1 - a) + D[k, j, i + 1] * a) * (1 - b) + (D[k, j + 1, i] * (1 - a) + D[k, j + 1, i + 1] * a) * b) * (1 - c)
            + ((D[k + 1, j, i] * (1 - a) + D[k + 1, j, i + 1] * a) * (1 - b) + (D[k + 1, j + 1, i] * (1 - a) + D[k + 1, j + 1, i + 1] * a) * b) * c)

@njit(parallel=True, cache=True, fastmath=True)
def depth_to(D, M, dx, dy, dz, step, n):
    """Optical depth (in density x km) toward a light."""
    T = np.zeros_like(D)
    for k in prange(NZ):
        z = Z0 + (k + 0.5) * (Z1 - Z0) / NZ
        for j in range(NY):
            y = Y0 + (j + 0.5) * (Y1 - Y0) / NY
            for i in range(NX):
                if not M[k, j, i]:
                    continue
                x = X0 + (i + 0.5) * (X1 - X0) / NX
                t, s, q = 0.0, step, step * 0.6
                for _ in range(n):
                    t += tri(D, x + dx * q, y + dy * q, z + dz * q) * s
                    s *= 1.13; q += s
                T[k, j, i] = t
    return T

@njit(cache=True, fastmath=True)
def hg(c, g):
    return (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * c) ** 1.5) * 4 * math.pi

@njit(parallel=True, cache=True, fastmath=True)
def march(D, TS, TU, TD, cam, fwd, up, fov, W, H, x0, y0, sun, csun, csky, cgnd, sig, glows):
    """Colour and opacity an image pixel. glows: rows of (x, y, z, r, g, b, reach): light inside."""
    out = np.zeros((H, W, 4), np.float32); pos = np.zeros((H, W, 3), np.float32)
    rx = np.array([fwd[1] * up[2] - fwd[2] * up[1], fwd[2] * up[0] - fwd[0] * up[2], fwd[0] * up[1] - fwd[1] * up[0]])
    uu = np.array([rx[1] * fwd[2] - rx[2] * fwd[1], rx[2] * fwd[0] - rx[0] * fwd[2], rx[0] * fwd[1] - rx[1] * fwd[0]])
    st = 0.028
    for a in prange(H):
        for b in range(W):
            u = (b + 0.5 - x0) / W * fov; v = -(a + 0.5 - y0) / W * fov
            d = fwd + rx * u + uu * v
            d /= math.sqrt((d * d).sum())
            # into the box
            t0, t1 = 0.0, 1e9
            for q, lo, hi in ((0, X0, X1), (1, Y0, Y1), (2, Z0, Z1)):
                if abs(d[q]) < 1e-9:
                    if not (lo < cam[q] < hi): t1 = -1
                    continue
                m, n = (lo - cam[q]) / d[q], (hi - cam[q]) / d[q]
                t0 = max(t0, min(m, n)); t1 = min(t1, max(m, n))
            if t1 <= t0: continue
            c = d[0] * sun[0] + d[1] * sun[1] + d[2] * sun[2]
            t = t0 + st * h3(b, a, 7, 1)
            T = 1.0; L0 = L1 = L2 = 0.0; first = True
            while t < t1 and T > 0.004:
                x, y, z = cam[0] + d[0] * t, cam[1] + d[1] * t, cam[2] + d[2] * t
                e = tri(D, x, y, z)
                if e <= 0.0:
                    t += st * 1.6; continue
                ts, tu, td = tri(TS, x, y, z) * sig, tri(TU, x, y, z) * sig, tri(TD, x, y, z) * sig
                s, w, g, k = 0.0, 1.0, 0.75, 1.0                                     # light that has bounced again and again
                for _ in range(5):
                    s += w * math.exp(-ts * k) * (0.55 * hg(c, g) + 0.45 * hg(c, -0.25 * g))
                    w *= 0.56; k *= 0.36; g *= 0.55
                s *= 0.40 * (1 - 0.55 * math.exp(-e * sig * 0.12 - ts * 0.6))              # powder: edges facing the light are not brightest
                au = 0.62 * math.exp(-tu * 0.22) + 0.30 * math.exp(-tu * 0.045) + 0.05; ad = 0.6 * math.exp(-td * 0.25) + 0.20 * math.exp(-td * 0.06)
                q0 = s * csun[0] + au * csky[0] + ad * cgnd[0]; q1 = s * csun[1] + au * csky[1] + ad * cgnd[1]; q2 = s * csun[2] + au * csky[2] + ad * cgnd[2]
                for m in range(glows.shape[0]):
                    G = glows[m]
                    dd = (x - G[0]) ** 2 + (y - G[1]) ** 2 + (z - G[2]) ** 2
                    v_ = 1 / (1 + dd / (G[6] * G[6])) ** 2
                    q0 += G[3] * v_; q1 += G[4] * v_; q2 += G[5] * v_
                al = 1 - math.exp(-e * sig * st)
                L0 += T * al * q0; L1 += T * al * q1; L2 += T * al * q2
                T *= 1 - al
                if first and T < 0.5:
                    first = False; pos[a, b, 0] = x; pos[a, b, 1] = y; pos[a, b, 2] = z
                t += st
            out[a, b, 0] = L0; out[a, b, 1] = L1; out[a, b, 2] = L2; out[a, b, 3] = 1 - T
    return out, pos

def norm(v):
    v = np.array(v, float); return v / np.linalg.norm(v)

def tone(c, ex=1.0):
    c = np.maximum(c * ex, 0)
    c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14)
    return np.clip(c, 0, 1) ** (1 / 2.2)

class Storm:
    def __init__(s, turn=0.0, soft=0.10):
        s.D = fill(turn, soft)
        from scipy.ndimage import binary_dilation, gaussian_filter
        s.M = binary_dilation(s.D > 0, iterations=3); s.soft = lambda a: gaussian_filter(a, 1.1)
        s.TU = depth_to(s.D, s.M, 0.0, 0.0, 1.0, 0.05, 22); s.TD = depth_to(s.D, s.M, 0.0, 0.0, -1.0, 0.05, 20)
        s.TU, s.TD = s.soft(s.TU), s.soft(s.TD)
    def shot(s, sun, csun, csky, cgnd, W=640, H=460, cam=(0, -24, 2.2), at=(0.15, 0, 3.55), fov=0.56, sig=30.0, glows=(), y0=None):
        sn = norm(sun)
        TS = s.soft(depth_to(s.D, s.M, *sn, 0.05, 24))
        f = norm(np.array(at, float) - np.array(cam, float))
        g = np.array(glows, float).reshape(-1, 7)
        return march(s.D, TS, s.TU, s.TD, np.array(cam, float), f, np.array([0, 0, 1.0]), fov, W, H, W / 2, H / 2 if y0 is None else y0, sn,
                     np.array(csun, float), np.array(csky, float), np.array(cgnd, float), sig, g)

if __name__ == "__main__":
    t = time.time(); st = Storm(); print("grid", time.time() - t); os.makedirs(sys.argv[1], exist_ok=True)
    looks = dict(day=((-0.75, -0.55, 0.55), (1.35, 1.25, 1.12), (0.20, 0.25, 0.34), (0.05, 0.055, 0.055), [(0.10, 0.27, 0.56), (0.36, 0.58, 0.80)]),
                 dusk=((-0.95, -0.25, 0.16), (2.6, 1.30, 0.60), (0.10, 0.125, 0.24), (0.06, 0.04, 0.045), [(0.05, 0.09, 0.24), (0.55, 0.33, 0.25)]),
                 night=((0.6, 0.5, 0.5), (0.10, 0.11, 0.16), (0.045, 0.055, 0.10), (0.03, 0.025, 0.02), [(0.006, 0.014, 0.06), (0.05, 0.05, 0.09)]))
    for n in sys.argv[2:] or looks:
        sun, a, b, c, sky = looks[n]
        gl = [(3.0, 0.6, 4.6, 3.0, 2.8, 3.8, 0.9), (1.4, -0.6, 4.4, 0.9, 0.8, 1.4, 0.9)] if n == "night" else []
        t = time.time(); im, pos = st.shot(sun, a, b, c, glows=gl); print(n, time.time() - t)
        H, W = im.shape[:2]
        g = np.linspace(0, 1, H)[:, None, None]
        bg = np.array(sky[0]) * (1 - g) + np.array(sky[1]) * g
        rgb = im[..., :3] + bg * (1 - im[..., 3:])
        Image.fromarray((tone(rgb) * 255).astype(np.uint8)).save(sys.argv[1] + "/cloud-%s.png" % n)
