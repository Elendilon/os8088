import os
import sys, math, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloud as C
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/fr2/'
LOOKS = dict(dusk=((-0.92, -0.36, 0.17), (1.9, 0.98, 0.46), (0.10, 0.125, 0.24), (0.07, 0.045, 0.05)),
             day=((-0.75, -0.55, 0.55), (1.35, 1.25, 1.12), (0.20, 0.25, 0.34), (0.05, 0.055, 0.055)),
             night=((-0.55, -0.35, 0.60), (0.085, 0.10, 0.15), (0.030, 0.040, 0.075), (0.020, 0.016, 0.012)),
             green=((0.35, 0.75, 0.55), (0.55, 0.62, 0.50), (0.085, 0.15, 0.15), (0.05, 0.075, 0.06)))
Z = (0, 0, 0)
GLOW = dict(ga=[(4.3, -0.4, 3.4, 2.2, 2.2, 3.0, 1.2), (2.9, 0.4, 4.9, 1.7, 1.6, 2.4, 1.3)],
            gb=[(-0.6, -2.0, 4.1, 1.7, 1.7, 2.5, 1.2), (-2.8, -0.6, 5.2, 1.7, 1.65, 2.3, 1.2)])
N = 16
kw = dict(W=1000, H=620, cam=(0, -23.2, 1.0), at=(0, 0, 3.8), fov=0.62)
for f in [int(a) for a in sys.argv[1:]] or range(N):
    t = time.time(); st = C.Storm(-2 * math.pi / 8 * f / N)
    out = {}
    for k, v in LOOKS.items():
        im, pos = st.shot(*v, **kw); out[k] = im[..., :3].astype(np.float16)
    for k, g in GLOW.items():
        im, pos = st.shot((0, 0, 1), Z, Z, Z, glows=g, **kw); out[k] = im[..., :3].astype(np.float16)
    np.savez(P + 'f%02d' % f, a=im[..., 3].astype(np.float16), pos=pos.astype(np.float16), **out)
    print(f, round(time.time() - t, 1), flush=True)
