"""From the states to 256 colours. A pixel is one number for good; what it shows in each mood, at each step of the turn, with a lamp on
or a stroke inside, is the palette's. So pixels are grouped by ALL of that at once. Writes the page's json."""
import base64, json, math, os, sys, zlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, binary_opening, binary_closing, binary_dilation
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as LY
MOODS = ('dusk', 'night', 'green', 'day'); MW = np.array((1.0, 0.85, 0.25, 0.55))
NAMES = dict(dusk='Dusk', night='Night', green='Green sky', day='Afternoon')
H, W, NF = 640, 320, 16
TP = P + 't_' + LY.NAME + '/'
load = lambda m, w, f=0: np.load(TP + 'st/%s_%s_%02d.npy' % (m, w, f)).astype(np.float32)          # noqa: E731
def lab(rgb):
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((np.maximum(rgb, 0) + 0.055) / 1.055) ** 2.4)
    l = np.cbrt(c @ np.array([0.4122214708, 0.5363325363, 0.0514459929], np.float32)); m = np.cbrt(c @ np.array([0.2119034982, 0.6806995451, 0.1073969566], np.float32)); s = np.cbrt(c @ np.array([0.0883024619, 0.2817188376, 0.6299787005], np.float32))
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1).astype(np.float32)
def blue(n=64, seed=4):
    r = np.random.default_rng(seed).random((n, n)); o = r
    for _ in range(40):
        o = o - gaussian_filter(o, 1.4, mode='wrap'); o = np.argsort(np.argsort(o.ravel())).reshape(n, n) / (n * n)
    return o
BN = np.tile(blue(), (11, 6))[:H, :W].astype(np.float32)
def near(F, C):
    out = np.empty(len(F), int); f2 = (C ** 2).sum(1)
    for i in range(0, len(F), 20000):
        a = F[i:i + 20000]; out[i:i + 20000] = (f2[None] - 2 * a @ C.T).argmin(1)
    return out
def kmeans(F, n, fixed=None, w=None, it=30, seed=8088):
    rng = np.random.default_rng(seed); sub = F[rng.choice(len(F), min(len(F), 24000), p=w, replace=False)] if len(F) > 24000 else F
    k0 = 0 if fixed is None else len(fixed); C = [] if fixed is None else list(fixed)
    d = np.full(len(sub), 1e9, np.float32)
    for c in C: d = np.minimum(d, ((sub - c) ** 2).sum(1))
    for _ in range(n):
        if not C: c = sub[rng.integers(len(sub))]
        else:
            cand = rng.choice(len(sub), 8, p=d / d.sum()); e = [np.minimum(d, ((sub - sub[j]) ** 2).sum(1)).sum() for j in cand]; c = sub[cand[int(np.argmin(e))]]
        C.append(c); d = np.minimum(d, ((sub - c) ** 2).sum(1))
    C = np.array(C, np.float32)
    for _ in range(it):
        a = near(sub, C)
        for k in range(k0, len(C)):
            q = sub[a == k]
            if len(q): C[k] = q.mean(0)
    return C
def assign(F, C, bn, gain=1.0):
    """Nearest, or the one on the other side of it, by a blue noise: grain, not a pattern."""
    a = near(F, C); e = F - C[a]; b = near(F + gain * e, C); v = C[b] - C[a]
    da, db = np.sqrt((e ** 2).sum(1)), np.sqrt(((F - C[b]) ** 2).sum(1)); b = np.where(db > 2.2 * da + .035, a, b); v = C[b] - C[a]      # never a stranger
    q = (e * v).sum(1) / np.maximum((v * v).sum(1), 1e-9); q0 = 0.5 / (1 + gain)
    return np.where((b != a) & (np.clip((q - q0) / (0.5 - q0), 0, 1) * 0.5 > bn), b, a)
def means(idx, n, X):
    """The mean of X (pixels, 3) in each group."""
    c = np.bincount(idx, minlength=n).astype(np.float32); return np.stack([np.bincount(idx, X[:, k], n) for k in range(3)], -1) / np.maximum(c, 1)[:, None]

print('loading'); OFF = {m: load(m, 'off') for m in MOODS}; ON = {m: load(m, 'on') for m in MOODS}; ST = {m: (load(m, 'A'), load(m, 'B')) for m in MOODS}
_yy, _xx = np.mgrid[0:H, 0:W]
def _in(pts):
    im = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) > 100
_up = lambda p, z: [(x, y - z * math.tan(math.radians(13)) / 1.2) for x, y in p]                  # a deck's things are seen higher   # noqa: E731
for m in MOODS if LY.HOUSE else ():                                   # a window is a lamp: brighter at the foot of it
    for p_ in LY.HOUSE['windows']: k_ = _in(p_); ON[m][k_] = np.array((1.0, .74, .34), np.float32)
for m in MOODS:                                                       # a lit lens keeps its hue
    y = ON[m].mean(-1, keepdims=True); ON[m] = np.clip(y + (ON[m] - y) * 1.75, 0, 1)
    for p_, c_ in [(_up(p, q.z), c) for q in LY.PARTS for _, p, c, _ in q.INSERTS]: k_ = _in(p_); ON[m][k_] = ON[m][k_] * .10 + .90 * np.array(c_, np.float32) ** .62; OFF[m][k_] = OFF[m][k_] * .25 + .75 * np.median(OFF[m][k_], 0)
for m in MOODS:                                                       # what is cold is blue
    for n_, x_, l_, z_ in [(*s[:3], q.z) for q in LY.PARTS for s in q.STANDUPS if s[0][:3] == 'col']: k_ = (np.abs(_xx + .5 - x_) < 2.0) & (np.abs(_yy + .5 - l_ + (12 + z_) * math.tan(math.radians(13)) / 1.2) < 9); ON[m][k_] = ON[m][k_].max(-1, keepdims=True) * np.array((.30, .66, 1.0), np.float32)
WET = {m: (load(m, 'W'), load(m, 'WA'), load(m, 'WB')) for m in MOODS}
SRC = {(m, w, k): ((OFF[m],) + ST[m])[k] if not w else WET[m][k] for m in MOODS for w in (0, 1) for k in (0, 1, 2)}      # mood, raining, stroke (none, A, B)
T = {m: np.stack([load(m, 'off', f) for f in range(NF)]) for m in MOODS}                         # mood -> turn, line, x, rgb
# ---- what turns
amp = sum(w * T[m].std(0).mean(-1) for m, w in zip(MOODS, MW))
mv = binary_opening(binary_closing(gaussian_filter(amp, 1.0) > 0.020, iterations=2), iterations=2) & (amp > 0.006)
yy, xx = np.mgrid[0:H, 0:W]
mv &= (yy > 200) & (yy < 372)
from scipy.ndimage import binary_fill_holes
mv = binary_fill_holes(mv)
MEAN = {m: np.where(mv[..., None], T[m].mean(0), OFF[m]) for m in MOODS}
feat = lambda sel, src=MEAN: np.concatenate([lab(src[m][sel]) * w * np.array((1.0, 1.15, 1.15), np.float32) for m, w in zip(MOODS, MW)] + [lab(WET[m][0][sel]) * w * np.array((1.0, 1.15, 1.15), np.float32) for m, w in (('dusk', .55), ('night', .45))], -1)      # noqa: E731
idx = np.full((H, W), -1, int)
# ---- lamps
shape = np.zeros((H, W), bool); lampruns = []
def poly(pts, grow=0.0):
    im = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255); return np.asarray(im.resize((W, H), Image.BOX)) > 127
lift = lambda z: z * math.tan(math.radians(13)) / 1.2                                            # noqa: E731
inside = poly(LY.OUTER + [(LY.OUTER[-1][0], 640), (LY.OUTER[0][0], 640)])                    # the playfield, and nothing round it
if LY.LANE: inside &= xx < LY.LANE[0][0] - 1
one = lambda m: 1 if 200 <= yy[m].max() and yy[m].min() < 424 else 2                          # a colour is dear in the middle    # noqa: E731
L = [(n, poly(_up(p, q.z)), 0) for q in LY.PARTS for n, p, _, _ in q.INSERTS]
for at, n, z_ in [(b[0], b[1], q.z) for q in LY.PARTS for b in q.BUMPERS]: L.append((n, np.hypot(xx + .5 - at[0], (yy + .5 - at[1] + lift(28 + z_)) * 1.2) < 14.6, 6))
for n, x, l, z_ in [(*s[:3], q.z) for q in LY.PARTS for s in q.STANDUPS]: L.append((n, (np.abs(xx + .5 - x) < 2.0) & (np.abs(yy + .5 - l + lift(12 + z_)) < 9), 1))
if LY.HOUSE: L += [('win%d' % k, poly(p_), 1) for k, p_ in enumerate(LY.HOUSE['windows'])]
DOWN = set()
ALLBANKS = [(*b, q.z) for q in LY.PARTS for b in q.BANKS]
for bid, a_, b_, word, d, z_ in ALLBANKS:
    for k in range(len(word)):
        f0, f1 = (k + .07) / len(word), (k + .93) / len(word); p = lambda f: (a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f)      # noqa: E731
        q = [p(f0), p(f1), (p(f1)[0] - d[0] * 5.4, p(f1)[1] - d[1] * 5.4 / 1.2), (p(f0)[0] - d[0] * 5.4, p(f0)[1] - d[1] * 5.4 / 1.2)]; L.append((bid + str(k), poly([(x, y - lift(15.5 + z_)) for x, y in q]), 1)); DOWN.add(bid + str(k))
L = [(n, m_, k or one(m_)) for n, m_, k in L]
zone = lambda m: 'top' if yy[m].max() < 200 else 'low' if yy[m].min() >= 424 else None            # noqa: E731
NEXT = {None: 96, 'top': 192, 'low': 192}; LIM = {None: 192, 'top': 256, 'low': 256}
RUNS = []                                                             # runs: name, start, zone, ms, and at(mood, raining, stroke) -> its frames
def run(name, n, z, ms, at, kind='cycle', **k):
    i = NEXT[z]; NEXT[z] += n; assert NEXT[z] <= LIM[z], (name, z, NEXT[z])
    RUNS.append(dict(name=name, start=i, n=n, zone=z, ms=ms, kind=kind, at={q: at(*q) for q in SRC}, **k)); return i
LAMP = {}
PAINT = lambda n: np.array((1.0, .62, .14) if n[:3] in ('sun', 'ks0', 'ks2', 'ks4', 'lin', 'eye') else (.22, .50, 1.0) if n[:2] == 'ha' or n[:3] in ('anv', 'ice', 'col') else (1.0, .20, .15))      # noqa: E731
def lampgroup(z, members):
    base = 0; put = []
    for n, m_, k in members:
        m_ = m_ & ~shape; shape[m_] = True; dn = n in DOWN
        F = feat(m_, OFF) if dn else np.concatenate([feat(m_, OFF), feat(m_, ON) * 0.8], -1); C = kmeans(F, k); put.append((n, m_, assign(F, C, BN[m_], 0.6), len(C), dn)); LAMP[n] = [z or 'mid', base, len(C)]; base += len(C)
    def at(m, w, k):
        up = [means(a, n, SRC[m, w, k][m_]) for _, m_, a, n, _ in put]; up = [np.clip(PAINT(n_)[None] * (u.mean(-1, keepdims=True) * 1.25 + .10), 0, 1) if dn else u for u, (n_, _, _, _, dn) in zip(up, put)]      # a target has the paint it was given, not the paint and its white edge
        off = [u * .16 + .01 if dn else u if n_[0] == 'b' and n_[1:].isdigit() else u * .55 for u, (n_, _, _, _, dn) in zip(up, put)]; on = [u if dn else means(a, n, ON[m][m_]) for u, (_, m_, a, n, dn) in zip(up, put)]
        return [np.concatenate(off), np.concatenate(on)]
    i = run('lamps_' + (z or 'mid'), base, z, 1000, at, 'lamp')
    for n, m_, a, _, _ in put: idx[m_] = i + LAMP[n][1] + a
for z in (None, 'top', 'low'): lampgroup(z, [q for q in L if zone(q[1]) == z])
led = np.zeros((H, W), bool)
for x, l in LY.DISPLAYS: led[l:l + 48, x:x + 128] = True
import OpenEXR
# ---- rain, then bolts, on what is still: groups of the floor's colours by zone
rng = np.random.default_rng(3); still = (idx < 0) & ~led
house = np.zeros((H, W), bool); hz_ = OpenEXR.File(P + LY.FIELDNAME + '_sky.exr').channels(); hz_ = np.asarray(hz_[[x for x in hz_ if x.startswith('RGB')][0]].pixels)[..., 3]; hz_ = np.asarray(Image.fromarray(hz_.astype(np.float32)).resize((W, 314), Image.BOX)); house[326:372] = hz_[:46] > .2
wall = np.load(TP + 'mask.npy') < 0.97
def rain(name, z, y0, y1, tones, n, lanes, step, tol=.055, slant=0.20):
    pl = np.full((H, W), -1)
    for q in range(lanes):
        x0, off, lg = W * (q + rng.uniform(-.6, 1.6)) / lanes, rng.uniform(0, n * step), step * rng.uniform(.45, 1)
        for y in range(y0, y1):
            v = y - y0 + off
            if v % step < lg: pl[y, int(x0 - slant * y) % W] = int(v / step) % n
    s = (pl >= 0) & still & (idx < 0) & ~wall & inside; F = feat(s); C = kmeans(F, tones); a = near(F, C); d = np.sqrt(((F - C[a]) ** 2).sum(1)); ok = d < tol
    yx = np.argwhere(s)[ok]; a = a[ok]; k = pl[yx[:, 0], yx[:, 1]]
    X = lambda src: means(a, tones, src[yx[:, 0], yx[:, 1]])                                    # noqa: E731
    wet = dict(dusk=(0.80, 0.80, 0.92), night=(0.52, 0.60, 0.80), green=(0.80, 0.92, 0.90), day=(0.88, 0.93, 1.0))
    def at(m, w, k_):
        c = X(SRC[m, w, k_]); out = []
        for f_ in range(n if w else 1):
            row = np.zeros((tones * n, 3))
            for t in range(tones):
                for q in range(n): b = ({0: .50, 1: .16}.get((f_ - q) % n, 0)) if w else 0; row[t * n + q] = c[t] * (1 - b) + np.array(wet[m]) * b * (1.2 if k_ else 1)
            out.append(np.clip(row, 0, 1))
        return out
    i = run(name, tones * n, z, 52, at)
    idx[yx[:, 0], yx[:, 1]] = i + a * n + k; print(name, len(yx), 'of', s.sum())
def jag(p, q, r, dep=6, rough=.16):
    pts = [np.array(p, float), np.array(q, float)]; am = math.dist(p, q) * rough
    for _ in range(dep):
        o = [pts[0]]
        for u, v in zip(pts, pts[1:]): d = v - u; o += [(u + v) / 2 + np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6) * r.normal(0, .5) * am, v]
        pts, am = o, am * .54
    return pts
def bolt(name, z, p, q, seed, br=5, up=1, dn=2):
    """core: two lengths of it; and its glow. Drawn over what is there, still or turning."""
    r = np.random.default_rng(seed); main = jag((p[0], p[1] * 1.2), (q[0], q[1] * 1.2), r); im = Image.new('L', (W * 4, H * 4)); d = ImageDraw.Draw(im); pt = lambda v: (v[0] * 4, v[1] / 1.2 * 4)      # noqa: E731
    d.line([pt(v) for v in main], fill=255, width=6)
    for _ in range(br):
        j = int(r.integers(len(main) // 8, len(main) * 3 // 4)); dv = main[min(j + 6, len(main) - 1)] - main[max(j - 6, 0)]; an = math.atan2(dv[1], dv[0]) + r.choice([-1, 1]) * r.uniform(.3, .8); ln = math.dist(p, q) * r.uniform(.15, .4)
        d.line([pt(v) for v in jag(main[j], main[j] + ln * np.array([math.cos(an), math.sin(an)]), r, 5, .2)], fill=200, width=3)
    c = np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255; g = gaussian_filter(c, (3.2, 3.8)) * 5
    free = (idx < 0) & ~led & ~wall & ~shape & ~house & inside; core = (c > .30) & free; gl = ~core & free & (np.clip(g, 0, 1) * .75 > BN) & (g > .05)
    cut = p[1] * .45 + q[1] * .55; reg = []
    for s, k in ((core & (yy < cut), up), (core & (yy >= cut), dn), (gl, 4)):                     # tones of what is under it, so that it is not there when it is off
        F = feat(s); C = kmeans(F, k); a = near(F, C); d = np.sqrt(((F - C[a]) ** 2).sum(1)); yx = np.argwhere(s)
        for j in range(k):
            r_ = np.zeros((H, W), bool); u = yx[(a == j) & (d < (.16 if s is not gl else .07))]; r_[u[:, 0], u[:, 1]] = True; reg.append(r_)
    X = lambda src: np.stack([src[s].mean(0) if s.any() else np.zeros(3) for s in reg])          # noqa: E731
    i = run(name, 4 + up + dn, z, 1000, lambda m, w, k: [X(SRC[m, w, k])], bolt=True)
    for k, s in enumerate(reg): idx[s] = i + k
bolt('bolt0', None, (246, 306), (226, 377), 5); bolt('bolt1', None, (52, 264), (116, 377), 12, up=2, dn=3)
rain('rainmid', None, 200, 424, 8, 3, 74, 9, .10); rain('raintop', 'top', 0, 200, min(9, (256 - NEXT['top']) // 4), 4, 84, 8); rain('rainlow', 'low', 424, 640, min(9, (256 - NEXT['low']) // 4), 4, 84, 8)
# ---- the storm that turns: a history each, its mean and its first two harmonics, over every mood
mv &= idx < 0
f = np.arange(NF) * 2 * math.pi / NF; basis = np.stack([np.ones(NF), np.cos(f), np.sin(f), np.cos(2 * f), np.sin(2 * f)]); pinv = np.linalg.pinv(basis.T).astype(np.float32)
HG, OG = float(os.environ.get('HG', '7')), float(os.environ.get('OG', '1.4'))
hw = np.array((1.0, HG, HG, HG * .45, HG * .45), np.float32)
F = []
for m, w in zip(MOODS, MW):
    q = lab(T[m][:, mv]); F.append((np.einsum('hf,fpc->phc', pinv, q) * hw[None, :, None] * w).reshape(q.shape[1], -1))
F = np.concatenate(F, -1); NC = min(44, 192 - NEXT[None])
C = kmeans(F, NC, it=40); a = assign(F, C, BN[mv], 0.9)
SUB = 3                                                                                       # steps between two rendered ones
def cellframes(m, w, k_):
    H_ = np.stack([means(a, NC, T[m][k][mv]) for k in range(NF)]); co = np.einsum('hf,fpc->hpc', pinv, H_)
    co[1:] *= OG
    if w or k_: co = co * np.clip((means(a, NC, SRC[m, w, k_][mv]) + 0.01) / (means(a, NC, OFF[m][mv]) + 0.01), .3, 6)[None]
    g = np.arange(NF * SUB) * 2 * math.pi / (NF * SUB); B = np.stack([np.ones_like(g), np.cos(g), np.sin(g), np.cos(2 * g), np.sin(2 * g)])
    return [np.clip(v, 0, 1) for v in np.einsum('hg,hpc->gpc', B, co)]
i = run('storm', NC, None, 66, cellframes); idx[mv] = i + a
err = np.sqrt(np.mean([((T[m][k][mv] - means(a, NC, T[m][k][mv])[a]) ** 2).mean() for m in MOODS for k in (0, 5, 10)])); print('storm: %d px, rms error %.3f, motion %.3f' % (mv.sum(), err, amp[mv].mean()))
# ---- the small things that are drawn: what they look like in each mood, and four colours of their own
import OpenEXR
import scene
OWN = 4 if LY.ROAD else 0; NART = 47 - OWN; TH = []
def thing(name, fw):
    f_ = {k: OpenEXR.File(P + 'th_%s_%s.exr' % (name, k)).channels() for k in ('low', 'high', 'back', 'sky')}; px = {k: np.asarray(v[[x for x in v if x.startswith('RGB')][0]].pixels, np.float32) for k, v in f_.items()}; w_ = max(3, round(fw)); h_ = max(3, round(fw / 1.2))
    sz = lambda v: np.asarray(Image.fromarray(v).resize((w_, h_), Image.BOX))                    # noqa: E731
    al = sz(px['low'][..., 3]); on = al > (.34 if 'weed' in name else .42); out = {}
    for m in MOODS:
        c = sum(px[k][..., :3] * np.array(v if v else (0, 0, 0), np.float32) for k, v in zip(('low', 'high', 'back', 'sky'), scene.FIELD[m])); c = np.stack([sz(c[..., j]) for j in range(3)], -1) / np.maximum(al, .2)[..., None]; out[m] = np.clip(c * 1.15 / (1 + .35 * c), 0, 1) ** (1 / 2.2)
    TH.append((name, w_, h_, on, out)); return len(TH) - 1
if LY.ROAD:
    for n_, k_ in (('van', 34), ('cow', 28), ('can', 26)):
        for q_ in LY.ROAD['spots']: thing(n_, k_ * q_['s'])
    for k_ in range(4): thing('weed%d' % k_, 17)
    FT = np.concatenate([np.concatenate([lab(o_[m][on_]) * w * np.array((1.0, 1.15, 1.15), np.float32) for m, w in zip(MOODS, MW)], -1) for _, _, _, on_, o_ in TH])
# ---- the still picture: 48 colours for all of it, 16 for the top, 16 for the foot
s = idx < 0; s &= ~led; F = feat(s); ln = yy[s]; w = np.where((ln >= 200) & (ln < 424), 2.0, 1.0); w = w / w.sum()
C0 = kmeans(F, NART, w=w); CT = kmeans(F[ln < 200], 16, C0); CL = kmeans(F[ln >= 424], 16, C0)
bn = BN[s]; a = np.zeros(len(F), int)
for sel, C, land in ((ln < 200, CT, 0), ((ln >= 200) & (ln < 374), C0, 0), ((ln >= 374) & (ln < 424), C0, 1), (ln >= 424, CL, 1)):
    may = np.arange(len(C))
    if land: may = may[C[:, 11] / (MW[3] * 1.15) > -.045]              # the ground takes none of the afternoon's sky
    q_ = may[assign(F[sel], C[may], bn[sel], 1.8)]; a[sel] = np.where(q_ >= NART, q_ - NART + 47, q_) + 1
idx[s] = a
if LY.ROAD:
    CX_ = kmeans(FT, OWN, C0[:, :12]); at_ = near(FT, CX_); own = {m: means(at_, NART + OWN, np.concatenate([o_[m][on_] for _, _, _, on_, o_ in TH]))[NART:] for m in MOODS}; rd_ = (yy > 380) & (yy < 440) & (xx > 150) & (xx < 240) & still; j_ = 0; THINGS = []
    for n_, w_, h_, on_, _ in TH: q_ = np.zeros(on_.shape, np.uint8); q_[on_] = at_[j_:j_ + on_.sum()] + 1; j_ += on_.sum(); THINGS.append(dict(name=n_, w=w_, h=h_, px=base64.b64encode(q_.tobytes()).decode()))
    print('small things: %d pictures, %d pixels, on %d colours of the picture and %d of their own' % (len(TH), len(FT), len(set(at_[at_ < NART])), OWN))
def artof(src):
    X = src[s]; top = means(a[ln < 424], 64, X[ln < 424]); low = means(a[ln >= 424], 64, X[ln >= 424]); allm = means(a, 64, X); n = np.bincount(a, minlength=64)
    t = allm.copy(); t[48:64] = top[48:64]; l_ = low[48:64]; t[0] = 0; del n; return t, l_
ARTS = {q: artof(SRC[q]) for q in SRC}
if LY.ROAD:
    for (m, w_, k_), v in ARTS.items(): v[0][NART + 1:48] = np.clip(own[m] * np.clip(SRC[m, w_, k_][rd_].mean() / OFF[m][rd_].mean(), .5, 2.5), 0, 1)
ART = {m: ARTS[m, 0, 0] for m in MOODS}
idx[led] = 80
sys.path.insert(0, REPO); import ehart as EH                                                   # noqa: E402
light, darkk = [int(near((lab(np.array([c], np.float32) / 255)[:, None] * MW[None, :, None] * np.array((1, 1.15, 1.15)) ).reshape(1, -1).astype(np.float32), C0[:, :12])[0]) + 1 for c in ((246, 240, 224), (12, 12, 22))]
gold = int(near((lab(np.array([(255, 206, 70)], np.float32) / 255)[:, None] * MW[None, :, None] * np.array((1, 1.15, 1.15))).reshape(1, -1).astype(np.float32), C0[:, :12])[0]) + 1
for t_, x, y, big in LY.PIX:
    m_ = EH.text_mask(t_, EH.F5 if big else EH.F3); h_, w_ = m_.shape; x0, y0 = int(round(x - w_ / 2)), int(round(y - h_ / 2))
    if big != 2: v = idx[y0 - 1:y0 + h_ + 1, x0 - 1:x0 + w_ + 1]; v[binary_dilation(np.pad(m_, 1), np.ones((3, 3), bool))] = darkk
    v = idx[y0:y0 + h_, x0:x0 + w_]; v[m_] = darkk if big == 2 else light
for n_, p_, _, _ in LY.INSERTS:                                       # a windmill has its blades printed on the lens
    if n_.startswith('mill') and n_[4:].isdigit() and LY.NAME == 'wind':
        x, y = np.mean([q[0] for q in p_]), np.mean([q[1] for q in p_]); u, v_ = xx + .5 - x, (yy + .5 - y) * 1.2; q_ = np.hypot(u, v_); th = (np.arctan2(v_, u) / (2 * math.pi) * 8) % 1
        idx[((q_ > 3.2) & (q_ < 10.4) & (th < .42)) | (q_ < 1.6)] = darkk
for bid, a_, b_, word, d, z_ in ALLBANKS:                             # a letter on each target
    for k, t_ in enumerate(word):
        m_ = EH.text_mask(t_, EH.F3); f = (k + .5) / len(word); x, y = a_[0] + (b_[0] - a_[0]) * f - d[0] * 2.7, a_[1] + (b_[1] - a_[1]) * f - d[1] * 2.7 / 1.2 - lift(15.5 + z_)
        x0, y0 = int(round(x - m_.shape[1] / 2)), int(round(y - m_.shape[0] / 2)); v = idx[y0:y0 + m_.shape[0], x0:x0 + m_.shape[1]]; v[m_] = light
# ---- flippers, in the still picture's 47
import OpenEXR
def ex(p):
    c = OpenEXR.File(p).channels(); k = [x for x in c if x.startswith('RGB')][0]; v = np.asarray(c[k].pixels, np.float32); return v
import comp
fl = []
comp.groups()
RAW = {k: np.percentile(comp.stretch(comp.exr(k), 480, 1152)[comp.stretch(comp.exr('mask'), 480, 1152)[..., 0] > .99].mean(-1), 60) if k != 'gi' else 0.014683 for k in ('key', 'fill', 'gi')}
BOX = json.load(open(TP + 'box.json'))
for q, z_ in [(f, p.z) for p in LY.PARTS for f in p.FLIPPERS]:
    x0, y0, x1, y1 = BOX[q['key']]; poses = []
    for k in range(5):
        g = {n: ex(TP + 'fl_%s%d_%s.exr' % (q['key'], k, n)) for n in ('key', 'fill', 'gi')}; al = g['key'][..., 3]
        sz = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).resize((x1 - x0, y1 - y0), Image.BOX))      # noqa: E731
        A_ = sz(al); src = {}
        for m in MOODS:
            kk, ff, b, _ = comp.MOOD[m]; c = g['key'][..., :3] / RAW['key'] * .35 * np.array(kk) + g['fill'][..., :3] / RAW['fill'] * .35 * np.array(ff) + g['gi'][..., :3] / RAW['gi'] * .35 * b
            c = np.stack([sz(c[..., j]) for j in range(3)], -1) / np.maximum(A_, .2)[..., None] * 1.15; p_ = c.max(-1, keepdims=True) + 1e-6; c = np.clip(c / p_ * (p_ * (1 + p_ / 5) / (1 + p_) * 1.45), 0, 1) ** (1 / 2.2); src[m] = c * .55 + .45 * c * c * (3 - 2 * c)
        on = A_ > .5; px = np.zeros(on.shape, np.uint8); px[on] = near(np.concatenate([lab(src[m][on]) * w * np.array((1.0, 1.15, 1.15), np.float32) for m, w in zip(MOODS, MW)], -1), C0[:, :12]) + 1; poses.append(dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, px=base64.b64encode(px.tobytes()).decode()))
    fl.append(dict(key=q['key'], up=int(z_ > 0), poses=poses))
# ---- write it
dac = lambda c: np.round(np.round(np.clip(c, 0, 1) * 63) * 255 / 63).astype(np.uint8)            # noqa: E731
b6 = lambda c: base64.b64encode(dac(np.asarray(c)).tobytes()).decode()                          # noqa: E731
fr = lambda ms, f_: dict(ms=ms, frames=[b6(x) for x in f_])                                     # noqa: E731
sys.path.insert(0, REPO + 'storm'); import stormkit as SK                                       # noqa: E402
K = SK.K
pal = np.zeros((256, 3)); pal[:64] = ART['dusk'][0]; hues = ((214, 226, 240), (92, 112, 150), (255, 255, 255), (36, 42, 66))
for h, c in enumerate(hues):
    for j, g in enumerate((.38, .68, .92, 1.0)): pal[64 + h * 4 + j] = np.clip(np.array(c) * g + (60 if j == 3 else 0), 0, 255) / 255
for k in range(16): pal[80 + k] = np.array(K.lerp((14, 7, 2), (255, 168, 40), (k / 15) ** 1.2)) / 255
for r in RUNS:
    if r['zone'] != 'low': pal[r['start']:r['start'] + r['n']] = r['at']['dusk', 0, 0][0]
steel = SK.Storm('x', SK.COMMON, SK.TOP, SK.LOW)
SEQ = [None] * 120
for at, k in ((8, 'A'), (47, 'B'), (52, 'A'), (92, 'A')):
    for j, g in enumerate((.55, 1, .3, .85, .55, .35, .2, .1)): SEQ[at + j] = [k, g]
BO = {'bolt0': 8, 'bolt1': 92}
def boltframes(r, m, w):
    out = []
    for f_ in range(120):
        c = r['at'][m, w, 0][0].copy(); k = f_ - BO[r['name']]; q_ = SEQ[f_]
        if q_: c = c * (1 - q_[1]) + r['at'][m, w, 1 + 'AB'.index(q_[0])][0] * q_[1]
        if 0 <= k < 12:
            v = (.6, 1, .5, 1, .8, .55, .4, .28, .2, .12, .07, .03)[k]; hot = np.array((.97, .97, 1.0)); gw = np.array((.66, .60, 1.0)) if m != 'day' else np.array((.80, .80, 1.0))
            u = 1 if r['n'] == 7 else 2; e = r['n'] - 4; c[:u] = c[:u] * (1 - v) + hot * v; c[u:e] = c[u:e] * (1 - v) + hot * v if k else c[u:e]; c[e:] = c[e:] * (1 - v * .7) + gw * v * .7
        out.append(c)
    return out
font = lambda f_: {c: g.split('/') for c, g in f_.items()}                                     # noqa: E731
OV = np.load(TP + 'over.npy') > .45 if LY.DECKS or LY.RAILS else None                        # a ball on the floor is drawn under these
doc = dict(over=base64.b64encode(zlib.compress(np.packbits(OV).tobytes(), 9)).decode() if OV is not None else '', things=THINGS if LY.ROAD else [], name=LY.NAME, title=LY.J['title'], displays=LY.DISPLAYS, lamp=LAMP, fonts=[font(EH.F3), font(EH.F5)], w=W, h=H, idx=base64.b64encode(zlib.compress(idx.astype(np.uint8).tobytes(), 9)).decode(), pal=b6(pal), seq=SEQ, seqms=40,
           runs=[dict(name=r['name'], start=r['start'], n=r['n'], zone=r['zone'], ms=r['ms']) for r in RUNS], moods=[[m, NAMES[m]] for m in MOODS],
           # states[mood][raining 0/1]: art and art_low for (no stroke, A, B); each run's frames for the same three; the bolts' own
           states={m: [dict(art=[b6(ARTS[m, w, k][0]) for k in range(3)], low=[b6(ARTS[m, w, k][1]) for k in range(3)],
                            runs={r['name']: [[b6(x) for x in r['at'][m, w, k]] for k in range(3)] for r in RUNS}, bolts={r['name']: [b6(x) for x in boltframes(r, m, w)] for r in RUNS if 'bolt' in r}) for w in (0, 1)] for m in MOODS},
           flippers=fl, ball_map=base64.b64encode(steel.ball_map.tobytes()).decode(), ball_edge=int(1 + ART['dusk'][0][1:48].sum(-1).argmin()))
json.dump(doc, open(P + os.environ.get('OUT', LY.NAME + '.json'), 'w'), separators=(',', ':'))
np.save(TP + 'idx.npy', idx.astype(np.uint8))
print('common %d of 96, top %d of 64, low %d of 64; plate zlib-9 %d bytes; json %d KB' % (NEXT[None] - 96, NEXT['top'] - 192, NEXT['low'] - 192, len(zlib.compress(idx.astype(np.uint8).tobytes(), 9)), os.path.getsize(P + os.environ.get('OUT', LY.NAME + '.json')) // 1024))
for z in ('top', 'low'):
    on = [r for r in RUNS if r['zone'] in (None, z)]; cost = lambda w: sum(r['n'] * 1000 / r['ms'] for r in on if len(r['at']['dusk', w, 0]) > 1) / 35      # noqa: E731
    big = [np.abs(np.concatenate([ARTS['night', w, 1][0]] + [r['at']['night', w, 1][0] for r in on]) - np.concatenate([ARTS['night', w, 0][0]] + [r['at']['night', w, 0][0] for r in on])).max(-1) > .06 for w in (0, 1)]
    print('writes a 35 Hz frame, %s: %.0f dry, %.0f in the rain; a stroke changes %d colours that show, %d in the rain' % (z, cost(0), cost(1), big[0].sum(), big[1].sum()))
