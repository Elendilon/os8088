import os
import sys, math, numpy as np, OpenEXR
from PIL import Image
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import os
TP = P + 't_' + os.environ.get('TABLE', 'round') + '/'
import scene
GREY = 0.35
def exr(n):
    f = OpenEXR.File(TP + 'g_%s.exr' % n); c = f.channels(); k = [x for x in c if x.startswith('RGB')]
    a = c[k[0]].pixels if k else np.stack([c[x].pixels for x in 'RGB'], -1)
    return np.asarray(a, np.float32)[..., :3]
def stretch(a, w, h):
    return np.stack([np.asarray(Image.fromarray(a[..., k]).resize((w, h), Image.BICUBIC)) for k in range(3)], -1)
G = None
def groups(w=960, h=2304):
    global G
    if G is None:
        G = {k: np.maximum(stretch(exr(k), w, h), 0) for k in ('key', 'fill', 'gi', 'lamps', 'mask')}
        m = np.clip(G['mask'][..., :1], 0, 1); G['m'] = m
        flat = m[..., 0] > 0.99
        for k in ('key', 'fill', 'gi'):
            q = np.percentile(G[k][flat].mean(-1), 60) if k != 'gi' else 0.014747; G[k] = G[k] / q * GREY
        ins = (m[..., 0] < 0.01) & (G['lamps'].max(-1) > 0.35 * np.percentile(G['lamps'].max(-1), 99.5))
        q = G['lamps'] / np.median(G['lamps'][ins].max(-1)); p = q.max(-1, keepdims=True) + 1e-6; G['lamps'] = p * (q / p) ** 1.5
    return G
CON = 0.45
inkim = np.asarray(Image.open(TP + 'ink.png'), np.float32) / 255
# how much of each light there is in each mood: key (warm sun), fill, bulbs, lamps
MOOD = dict(dusk=((0.62, 0.54, 0.46), (0.30, 0.31, 0.36), 0.30, 1.0), day=((0.62, 0.62, 0.62), (0.52, 0.52, 0.52), 0.10, 0.8),
            night=((0.05, 0.06, 0.09), (0.16, 0.19, 0.27), 0.55, 1.15), green=((0.22, 0.27, 0.23), (0.34, 0.42, 0.36), 0.26, 1.0))
ART = dict(dusk=1.05, day=0.95, night=1.9, green=1.15)
def table(look, fr, glow=0.0, glow2=0.0, lamps=True, flash=0.0, rain=0.0):
    g = groups(); art = scene.art(look, fr, glow, glow2=glow2, rain=rain)
    a = art ** 2.2 * ART[look]
    ia = inkim[..., 3:]; a = a * (1 - ia) + (inkim[..., :3] ** 2.2 * (0.85 if look != 'night' else 1.2)) * ia
    k, f, b, l = MOOD[look]
    L = g['key'] * (np.array(k, np.float32) + flash * np.array((0.5, 0.55, 0.8))) + g['fill'] * (np.array(f, np.float32) + flash * np.array((0.6, 0.65, 0.95))) + g['gi'] * b
    lp = g['lamps'] * l if lamps else 0
    m = g['m']
    c = m * a * (L / GREY + (np.minimum(lp * 9, 2.2) if lamps else 0)) + (1 - m) * (L * 1.15 + (lp * 1.05 if lamps else 0))
    c = np.maximum(c, 0)
    p = c.max(-1, keepdims=True) + 1e-6                                # a soft shoulder that keeps the hue, and lets the very bright go a little white
    n = p * (1 + p / 5) / (1 + p) * 1.45
    c = c * (n / p); over = np.clip(n - 0.95, 0, 0.5) * 0.45
    c = c * (1 - over) + over * n
    c = np.clip(c, 0, 1) ** (1 / 2.2)
    return c * (1 - CON) + CON * c * c * (3 - 2 * c)
if __name__ == '__main__':
    fr = scene.load(0)
    ims = [table('dusk', fr), table('day', fr, lamps=False), table('night', fr), table('night', fr, 1.0, flash=0.25)]
    out = [np.asarray(Image.fromarray((i * 255).astype(np.uint8)).resize((480, 1152), Image.LANCZOS)) for i in ims]
    Image.fromarray(np.concatenate(out, 1)).save(P + 'comp.png')
