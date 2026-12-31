"""The printed picture on the playfield: sky, the storm, far rain, prairie and a road, in one of the looks. 960 x 2304 (3 a world pixel, square)."""
import math, os, sys
import numpy as np
from numba import njit, prange
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud import fbm, vn, h3, ss, tone
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
K, W, H = 3, 960, 2304
HOR = 372 * 1.2 * K                                                    # the horizon
# sky top, sky at the horizon, ground tint, sun on the ground, haze, exposure
LOOK = dict(dusk=((0.035, 0.065, 0.20), (0.60, 0.30, 0.16), (0.70, 0.52, 0.38), (0.34, 0.22, 0.21), 0.74),
            day=((0.05, 0.17, 0.46), (0.42, 0.60, 0.80), (0.86, 0.86, 0.66), (0.50, 0.60, 0.70), 0.85),
            night=((0.004, 0.010, 0.045), (0.040, 0.045, 0.085), (0.075, 0.095, 0.15), (0.035, 0.040, 0.075), 1.0),
            green=((0.03, 0.085, 0.09), (0.36, 0.44, 0.30), (0.42, 0.50, 0.34), (0.20, 0.27, 0.22), 1.0))

@njit(parallel=True, cache=True, fastmath=True)
def ground(W, H, hor, K):
    """albedo grey, green share, light on it, distance"""
    o = np.zeros((H, W, 4), np.float32)
    for j in prange(H):
        if j <= hor: continue
        v = (j - hor) / (H - hor)
        d = 1.0 / (v + 0.004)                                          # distance, in tables
        for i in range(W):
            x = (i - 456.0) / W * d * 1.1
            z = d * 1.15
            n1 = fbm(x * 0.9 + 5, z * 0.55, 1.0, 3, 5)
            far = min(1.0, d / 30)
            # stalks: fine upright strokes, finer with distance
            s = vn(i * 0.50, j * 0.075 + 3 * vn(i * 0.05, j * 0.05, 1, 9), 0.0, 11) * 0.6 + vn(i * 0.95, j * 0.13, 2.0, 12) * 0.4
            heads = vn(i * 0.30 + 2 * vn(i * 0.04, j * 0.04, 3, 5), j * 0.30, 4.0, 13)
            near = ss(0.02, 0.5, v)
            tex = 0.52 + 0.75 * near * (s - 0.5) + 0.36 * near * ss(0.62, 0.9, heads) + 0.40 * (n1 - 0.5)
            rows = 0.5 + 0.5 * math.sin(x * 46)
            tex *= 1 - 0.30 * rows * (1 - near) * (1 - far)
            fieldn = vn(math.floor(x * 0.22 + 0.4) * 7.1, math.floor(math.log(z + 1) * 2.4) * 5.3, 0.0, 21) if z > 6.5 else 0.30
            green = ss(0.45, 0.72, fieldn * (0.35 + 0.65 * min(1.0, d / 4)) )
            # the road
            c = 0.0 + 0.16 * math.sin(z * 0.33) * min(1.0, z / 9)
            a = abs(x - c)
            wob = 0.03 * (vn(z * 9, 1.0, 1.0, 31) - 0.5)
            r = 1 - ss(0.215, 0.255, a + wob)
            if r > 0:
                g = 0.60 + 0.55 * (fbm(x * 30, z * 26, 1.0, 41, 4) - 0.5) + 0.22 * (vn(i * 0.9, j * 0.9, 0.0, 44) - 0.5)
                rut = math.exp(-((a - 0.115) / 0.032) ** 2)
                g += 0.16 * rut
                mid = math.exp(-(a / 0.05) ** 2)
                tex = tex * (1 - r) + r * (g * (1 - 0.5 * mid) + 0.5 * mid * tex)
                green = green * (1 - r * (1 - 0.7 * mid))
            edge = math.exp(-((a - 0.25) / 0.03) ** 2)
            tex *= 1 - 0.35 * edge
            o[j, i, 0] = max(0.03, tex); o[j, i, 1] = green; o[j, i, 2] = r; o[j, i, 3] = d
    return o

@njit(parallel=True, cache=True, fastmath=True)
def air(W, H, hor):
    """high cloud, and curtains of rain far off"""
    o = np.zeros((H, W, 3), np.float32)
    for j in prange(H):
        for i in range(W):
            t = j / hor
            u = (i - 456) / (0.35 + 0.9 * (1 - min(1.0, t))) * 0.004
            v = 2.4 / (1.15 - min(1.0, t))
            c = fbm(u * 1.4 + 3, v * 1.8 + u * 0.5, 0.0, 71, 6)
            o[j, i, 0] = ss(0.47, 0.78, c)
            w = fbm(i * 0.011 + j * 0.0016, j * 0.0012, 0.0, 77, 5)
            o[j, i, 1] = w
            o[j, i, 2] = 1.0 if h3(i // 2, j // 2, 5, 9) > 0.9988 else 0.0
    return o

_g = _a = None

PPU = 1000 / (23.2 * 0.62)                                            # the renders' pixels a unit
def place(img, ux=30.5, uy=43.5, base=357, cx=150, zb=0.95, at=3.8):
    """The storm's window laid on the table: ux, uy world pixels a unit across and (true) up; its foot at line `base`."""
    h, w = img.shape[:2]
    sx, sy = ux * K / PPU, uy * K / PPU
    x0 = cx * K - w / 2 * sx; y0 = base * 1.2 * K - (h / 2 + (at - zb) * PPU) * sy
    from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx - x0) / sx, (yy - y0) / sy
    return np.stack([map_coordinates(img[..., c], [v, u], order=1, mode='constant') for c in range(img.shape[2])], -1)

def grounds():
    global _g, _a
    if _g is None:
        _g, _a = ground(W, H, HOR, K), air(W, H, HOR)
    return _g, _a

# the suns of the field: low, high, back (the storm's own light), the sky's, and the house's windows
FIELD = dict(dusk=((1.42, 0.93, 0.56), 0, 0, (0.18, 0.20, 0.30), 3.2), day=(0, (1.25, 1.17, 1.02), 0, (0.30, 0.35, 0.44), 0.4),
             night=(0, (0.075, 0.090, 0.140), 0, (0.030, 0.038, 0.066), 1.5), green=(0, (0.10, 0.12, 0.09), (0.16, 0.20, 0.15), (0.17, 0.235, 0.19), 1.6))
TOPL = 326
_f = None
def field():
    global _f
    if _f is None:
        import OpenEXR
        _f = {}
        for k in ('low', 'high', 'back', 'sky', 'win'):
            c = OpenEXR.File(P + __import__('layout').FIELDNAME + '_%s.exr' % k).channels(); v = np.asarray(c[[x for x in c if x.startswith('RGB')][0]].pixels, np.float32)
            y0 = int(round(TOPL * 1.2 * K)); _f['y0'] = y0
            _f[k] = np.stack([np.asarray(Image.fromarray(v[..., q]).resize((W, H - y0), Image.BICUBIC)) for q in range(4)], -1)
    return _f

def art(look, fr, glow=0.0, which='ga', glow2=0.0, rain=0.0):
    """Display-referred rgb 0..1. fr: a loaded frame of turns.py. rain: 1 is a curtain from the whole of the storm's foot, and wet ground."""
    a = grounds()[1]
    top, low, gr, haze, ex = [np.array(c) if isinstance(c, tuple) else c for c in LOOK[look]]
    if rain: low, haze = low * (1 - .30 * rain), haze * (1 - .28 * rain)
    t = np.clip(np.arange(H) / HOR, 0, 1)[:, None, None]
    sky = top * (1 - t ** 1.7) + low * t ** 1.7
    cir = a[..., :1] * (0.30 if look != 'day' else 0.42) * (1 - 0.4 * t)
    lit = low * 1.05 + 0.10 * np.max(top) if look != 'night' else np.array((0.05, 0.055, 0.09))
    sky = sky * (1 - cir) + lit * cir
    if look == 'night': sky += a[..., 2:3] * np.array((0.5, 0.55, 0.7)) * (1 - t) * (1 - cir) * (1 - rain)
    st = np.concatenate([(fr[look] + glow * fr['ga'] + glow2 * fr['gb']).astype(np.float32), fr['a'][..., None].astype(np.float32)], -1)
    s = place(st); fl = glow + glow2
    sky = sky + fl * np.array((0.030, 0.030, 0.050)) * (0.5 + a[..., :1])
    rgb = sky * (1 - s[..., 3:]) + s[..., :3]
    yy = np.arange(H)[:, None] / K / 1.2; xx = np.arange(W)[None] / K
    grey = low * (0.34 if look != 'day' else 0.42) + np.array((0.02, 0.025, 0.035))
    if rain and look != 'night': grey = grey * .55 + np.array((.085, .092, .115) if look != 'day' else (.15, .165, .19))
    grey = grey + fl * np.array((.10, .10, .14))
    # the core, always there, at the right
    sh = np.exp(-(((xx - 250 + (yy - 350) * 0.5) / 60) ** 4)) * np.clip((yy - 345) / 8, 0, 1)
    w = np.clip(0.55 + 1.5 * (a[..., 1] - 0.45), 0.15, 1) * sh * 0.96
    if rain:                                                          # and, when it rains, from wall to wall: it begins inside the cloud's foot, so that nothing parts them
        c = np.clip((yy - 318) / 34, 0, 1) ** 1.3 * np.clip(0.80 + 1.3 * (a[..., 1] - 0.47), 0.55, 1.0) * (0.86 + 0.14 * np.exp(-((xx - 150) / 90) ** 2))
        w = np.maximum(w, rain * 0.93 * c)
    rgb = rgb * (1 - w[..., None]) + grey * w[..., None]
    hz = np.exp(-np.abs(yy - 372) / 5.0)[..., None] * 0.35 * (1 - .6 * rain)
    rgb = rgb * (1 - hz) + haze * 1.3 * hz
    # the field, and the house
    F = field(); y0 = F['y0']; c1, c2, c3, c4, win = FIELD[look]; win = 0 if os.environ.get('TABLE') == 'county' else win; n = lambda v: np.array(v, np.float32) if v else 0.0       # noqa: E731
    dim = 1 - .55 * rain
    q = F['low'][..., :3] * (n(c1) * dim) + F['high'][..., :3] * (n(c2) * dim) + F['back'][..., :3] * (n(c3) * dim + fl * np.array((.50, .52, .78))) + F['sky'][..., :3] * (n(c4) * (1 - .15 * rain) + fl * np.array((.05, .05, .08))) + F['win'][..., :3] * win
    al = F['sky'][..., 3:]
    v = (np.arange(y0, H) / K / 1.2 - 372)[:, None, None]
    q = q * (1 - 0.34 * np.clip(v / 180, 0, 1)) * (1 - .10 * rain)
    f = np.clip(1 - np.exp(-(3.6 * 285 / np.maximum(v * 1.2, .3)) / 1100), 0, .75) * (v > 0)
    f = np.where((xx[..., None] > 20) & (xx[..., None] < 106) & (v > 0), np.minimum(f, .06), f)            # the house stands before it
    q = q * (1 - f) + haze * 0.8 * f * al
    rgb[y0:] = rgb[y0:] * (1 - al) + q
    return tone(rgb, 1.25 * ex)

def load(f):
    z = np.load(P + 'fr2/f%02d.npz' % f)
    return {k: z[k].astype(np.float32) for k in z.files}

if __name__ == '__main__':
    fr = load(0)
    ims = [art('dusk', fr), art('day', fr), art('night', fr), art('green', fr), art('night', fr, 1.0, glow2=0.0), art('dusk', fr, 0.3, glow2=1.0)]
    ims = [np.asarray(Image.fromarray((i * 255).astype(np.uint8)).resize((320, 768), Image.LANCZOS)) for i in ims]
    Image.fromarray(np.concatenate(ims, 1)).save(P + 'art.png')
